// The ground of a depot: the slab, the ways in, paint on it, the signs with its number. The sand round it: mods/depotsand.js. What one bumps into: depotShapes in art/robots.js
// The floor is ONE skin with one surface: joints, cracks, oil, paint and the sand that lies on it are worked out for every spot of it, so nothing lies on top of anything and nothing can flicker.
//   Its corners only say where there is much of what: aY = [sand, oil, dirt, mirror of the plan x 1.0 to 1.8, which makes every depot its own]. Where the sand really ends is up to its grain, so its edge is sharp and broken up, not a fog.
import * as T from 'three'; import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { hash, vnoise, clamp, lerp, PI } from '../../lib.js'; import { GL, GRIT, texU } from '../../look.js'; import { cast, model } from '../moulds.js'; import { DUST } from '../buildings.js';
import { C, PAD, quad, cell, layoutOf, sheetMesh } from '../robots.js';      // those two import this file: nothing of theirs may be used while loading
const sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

/* ---------- the two surfaces: floor, and sand that lies beside it (depotsand.js). The sand is the same in both, one goes over into the other ---------- */
// sandOf(): its colour. It starts from the dust on houses (DUST), the colour of the ground there, so it is snow in the snow.  ragged(): what its edge follows
const SANDY = `uniform vec3 uDust;uniform sampler2D t_ripple,t_pebble,t_stain,t_road,t_chips;varying vec3 vPl;
  vec3 TG(sampler2D t,vec2 q,float s){return textureGrad(t,q*s,dFdx(vPl.xz)*s,dFdy(vPl.xz)*s).rgb;}
  float SN(vec2 q,float s){return .5+(lm(TG(t_stain,q,s))-.5)*5.;}      // that picture is nearly grey: what it says, five times as loud, 0 to 1
  float SB(vec2 q,float s,float w){w=max(w,length(vec2(dFdx(vPl.x),dFdy(vPl.x))))*s;return (lm(textureGrad(t_stain,q*s,vec2(w,0.),vec2(0.,w)).rgb)-.5)*9.;}      // the same without what is finer than w metres, round 0
  float ragged(vec2 q){return .5+(SN(q,.37)-.5)*.62+(SN(q+3.7,1.31)-.5)*.34+(lm(TG(t_road,q,3.1))-.5)*.55;}
  vec3 sandOf(vec2 q,float deep){vec3 b=uDust*.86;b=mix(vec3(lm(b)),b,.92)*vec3(1.,.94,.85);return b*mix(vec3(1.),dt(TG(t_ripple,q,.32)),.85*deep)*mix(vec3(1.),dt(TG(t_pebble,q+.2,.9)),.30)*mix(vec3(1.),dt(vec3(lm(TG(t_stain,q,.13)))),.6);}
`;
const FLOOR = `{vec2 q=vPl.xz,fw=vec2(length(vec2(dFdx(q.x),dFdy(q.x))),length(vec2(dFdx(q.y),dFdy(q.y))))+1e-4;float px=max(fw.x,fw.y),me=sign(vY.w),own=floor(abs(vY.w)*10.+.5),near=smoothstep(16.,5.,length(vViewPosition)),flatUp=step(.7,vNo.y);
  vec2 S=vec2(3.7333,4.8889),g=(q-vec2(-5.4,-22.))/S,id=floor(g),f=fract(g)*S,h2=min(f,S-f);
  vec4 H=fract(sin(vec4(dot(id,vec2(12.99,78.23)),dot(id,vec2(39.35,11.13)),dot(id,vec2(73.16,52.24)),dot(id,vec2(27.17,91.7)))+own*vec4(3.1,5.7,1.3,8.9))*43758.5);
  float B=SN(q,.11),M=SN(q+1.7,.57),F=lm(TG(t_road,q,1.25)),ch=clamp((.87-lm(TG(t_chips,q,.55)))*3.,0.,1.);
  // the concrete: every bay was poured on another day
  vec3 base=diffuseColor.rgb,c=base*mix(.80,1.13,H.x)*mix(vec3(1.045,1.,.94),vec3(.985,1.,1.02),H.y)*mix(.84,1.14,B)*mix(.90,1.09,M)*mix(vec3(1.),dt(vec3(F)),.50);float ro=.93;c=mix(c,uDust*(.55+.5*B),.13);
  c*=1.-.45*smoothstep(.22,.06,SN(q,2.3))*near;
  // a corner that broke out and was poured again
  vec2 pc=mix(f,S-f,step(vec2(.5),fract(H.zw*7.)))-vec2(1.05+H.z*.8,.75+H.w*.9);float pd=max(pc.x,pc.y)+(M-.5)*.05,has=step(.83,H.y),patchy=has*smoothstep(px,-px,pd),seam=has*(1.-smoothstep(.006,.012+px,abs(pd)))*min(1.,.016/px);
  c=mix(c,base*vec3(.66,.66,.67)*mix(vec3(1.),dt(vec3(F)),.75)*mix(.93,1.07,M),patchy);
  // cracks: across some of the bays, as thin as they are
  float a=H.w*6.283,w0=dot(f-S*(.35+.3*H.zx),vec2(cos(a),sin(a)))+SB(q,.11,.22)*.75+SB(q+5.,.43,.035)*.07,cw=.0025+.006*smoothstep(.35,.6,M),cd=abs(w0)/max(.35,length(vec2(dFdx(w0),dFdy(w0)))/px),crack=step(.52,H.z)*(1.-patchy)*(1.-smoothstep(cw,cw+px*1.1,cd))*min(1.,cw*2.6/px)*smoothstep(.34,.46,SN(q+9.,.19));
  // joints, a finger wide, their edges chipped
  float dj=min(h2.x,h2.y),jw=.006+.020*ch,j=(1.-smoothstep(jw,jw+px*1.1,dj))*min(1.,jw*2.4/px);
  c*=1.-.20*smoothstep(.40,.0,dj)*smoothstep(.25,.6,M)-.10*smoothstep(.05,.0,dj);
  // dirt of feet, and the wheels that come round from either way in and stop in the bay
  float s=abs(q.y),r=s<9.?q.x:length(vec2(q.x+8.,s-9.))-8.;if(q.x<-8.)r=s-17.;float t=abs(abs(r)-.74),tread=mix(.78,mix(.55,1.,step(.5,fract((s<9.?s:atan(s-9.,q.x+8.)*8.)*9.))),near),tyre=smoothstep(.15,.07,t)*smoothstep(.30,.62,M*.6+B*.5)*mix(.55,1.,smoothstep(3.,11.,s))*tread;
  c*=1.-.30*vY.z*smoothstep(.2,.7,B);c=mix(c,c*vec3(.50,.48,.47),tyre*.62);
  float oi=vY.y+(M-.5)*.45+(B-.5)*.45+(F-.5)*.15,oil=smoothstep(.50,.62,oi);c*=1.-.28*smoothstep(.22,.62,oi);c=mix(c,c*vec3(.30,.27,.25),oil*.85);ro=mix(ro,.48,oil);
  // paint: a frame round the bay, slanted bars beside it, arrows, PARK HERE, and lines for those who stay
  vec2 e=abs(q);float pa=smoothstep(px,-px,abs(max(e.x-1.84,e.y-3.80)+.07)-.07);pa=max(pa,smoothstep(px,-px,abs(e.x-2.23)-.21)*smoothstep(px,-px,e.y-3.80)*smoothstep(px,-px,abs(fract((e.x+q.y*sign(q.x))/.62)-.5)*.438-.10));
  float ay=e.y-7.5;pa=max(pa,smoothstep(px,-px,min(max(e.x-ay*.62,ay-.95),max(e.x-.11,abs(ay-1.72)-.80))));
  vec2 wq=vec2(q.x*sign(q.y),e.y-2.35);if(abs(wq.x)<1.28&&abs(wq.y)<.65)pa=max(pa,1.35*smoothstep(.35,.65,textureGrad(t_words,vec2(.5+wq.x/2.6,.5-wq.y/1.32),dFdx(q)/vec2(2.6,1.32),dFdy(q)/vec2(2.6,1.32)).r));
  float white=0.;for(float i=0.;i<3.;i++)white=max(white,smoothstep(px,-px,max(abs(q.y*me-13.72-i*3.1)-.055,abs(q.x-3.9)-2.7)));
  float gone=smoothstep(.46,.64,ch*.5+M*.42+F*.38-.05+.16*tyre+vY.z*.04-max(0.,pa-1.)*.3);pa=min(pa,1.);vec3 col=mix(vec3(.56,.36,.065),vec3(.50,.47,.40),step(pa,white))*mix(vec3(1.),dt(vec3(F)),.35)*mix(.82,1.12,B);c=mix(c,col,max(pa,white)*(1.-gone)*flatUp*.90*(1.-oil*.6));
  c=mix(c,vec3(.050,.043,.036),max(max(j,seam*.8),crack*.85));
  // sand
  float d=vY.x*1.12+(.06+.26*vY.x)*smoothstep(.20,.0,dj)+.10*crack-ragged(q)+.02,sa=smoothstep(-.015,.035+px*.8,d)*flatUp,film=smoothstep(-.34,.05,d)*flatUp;
  c=mix(c,sandOf(q,1.),film*.34);c*=1.-.25*smoothstep(-.05,.0,d)*(1.-sa)*near;c=mix(c,sandOf(q,smoothstep(.0,.25,d))*mix(.90,1.,smoothstep(.0,.10,d)),sa);gRo=mix(ro,1.,max(sa,film*.6));
  diffuseColor.rgb=mix(c,c*vec3(.62,.55,.47),(1.-flatUp)*.7);
  if(near>0.){float hh=F*.0045*(1.-sa)-max(j,crack)*.006+sa*(.006+.010*lm(TG(t_ripple,q,.32)));gH=vec2(dFdx(hh),dFdy(hh))*near;}}`;
const DUNE = `{vec2 q=vPl.xz;float px=max(length(dFdx(q)),length(dFdy(q))),d=vColor.a*1.2-ragged(q)+.06,near=smoothstep(16.,5.,length(vViewPosition));vec3 c=sandOf(q,smoothstep(.0,.3,d)*(1.-vColor.r*.7));c=mix(c,c*vec3(.66,.63,.61)*mix(vec3(1.),dt(TG(t_pebble,q,.45)),.8),vColor.r);
  diffuseColor.rgb=c;diffuseColor.a=smoothstep(.0,.10+px,d);if(near>0.){float hh=.010*lm(TG(t_ripple,q,.32))+diffuseColor.a*.008;gH=vec2(dFdx(hh),dFdy(hh))*near;}}`;
const BUMP = '#include <normal_fragment_maps>\nif(gH!=vec2(0.)){vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float d1=dot(sx,r1);normal=normalize(abs(d1)*normal-sign(d1)*(gH.x*r1+gH.y*r2));}', HEAD = 'float gRo=.95;vec2 gH=vec2(0.);';
// PARK HERE, sprayed through a stencil: a bridge through every letter
let words = null; const sprayed = () => { if (words) return words; const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 512, 256); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '900 128px "Arial Narrow", "Helvetica Neue", Arial, sans-serif'; ['PARK', 'HERE'].forEach((t, j) => [...t].forEach((l, i) => { const X = 88 + i * 112, y = 68 + j * 128; x.fillStyle = '#fff'; x.fillText(l, X, y, 92); x.fillStyle = '#000'; x.fillRect(X - ({ K: 24, E: 8 }[l] ?? 2), y - 64, 6, 128); })); words = new T.CanvasTexture(c); words.anisotropy = 8; return words; };
const surface = (name, head, code, slab, o) => { let m = null; return () => { if (m) return m; m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0, ...o }); if (!GRIT) return m; m.userData.look = name;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, texU('ripple', 'pebble', 'stain', 'road', 'chips'), { uDust: DUST }, slab ? { t_words: { value: sprayed() } } : {}); s.vertexShader = (slab ? 'attribute vec4 aY;varying vec4 vY;varying vec3 vNo;' : '') + 'varying vec3 vPl;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPl=position;' + (slab ? 'vY=aY;vNo=normal;' : '')); s.fragmentShader = GL + head + SANDY + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + code).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRo;').replace('#include <normal_fragment_maps>', BUMP); };
  m.customProgramCacheKey = () => name; return m; }; };
export const floor = surface('yardfloor', HEAD + 'varying vec4 vY;varying vec3 vNo;uniform sampler2D t_words;', FLOOR, true);
// beside the slab. Its fourth colour is how much of it there is, its first how far wheels have pressed it into gravel
export const dune = surface('yardsand', HEAD, DUNE, false, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -10 });

/* ---------- where there is much of what. x, z in the measures of robots.js ---------- */
const POSTS = [[-4.9, 2.9], [-4.9, 8.3], [-4.9, -2.9], [-4.9, -8.3]], FUEL = [[-2.9, 10.75], [-2.9, 18.9], [3.6, 10.75], [3.6, 18.9]], PARKED = [[-2.9, 12.75], [-2.9, 20.4], [4, 12.75], [4, 20.4]];      // feet of the roofs (station.js)
export const lane = z => Math.abs(Math.abs(z) - (PAD.z - 5));             // how far from the middle of a way in
function field(n, m) {
  const sd = n * 13.7, feet = [...POSTS, ...FUEL.map(([x, z]) => [x, -m * z]), ...PARKED.map(([x, z]) => [x, m * z])], path = (x, z) => { const s = Math.abs(z); return x < -8 ? Math.abs(s - 17) : s < 9 ? Math.abs(x) : Math.abs(Math.hypot(x + 8, s - 9) - 8); };
  const oils = [[.2, 1.5, 1.1, 1], [-.3, -1.3, .9, .9], [4.4, m * 15.2, 1.3, 1], [1.4, -m * 13.2, 1, .8], [1.5, -m * 16.6, 1.1, .9], [7.2, m * 18.4, .8, .8], [8.9, -m * 9.6, .7, .7]];
  return (x, z) => {
    const rim = Math.min(PAD.z - Math.abs(z), (x - PAD.x0) * 1.25), way = sm(2.2, 4.2, lane(z)), road = sm(-1.5, -4.5, x), n1 = vnoise(x * .31 + sd, z * .31, 5), n2 = vnoise(x * .9 + sd, z * .9, 8), busy = sm(2.1, 1, path(x, z));
    let sand = sm(2.9, -.1, rim) * (.72 + .5 * n1) * lerp(1, .45 + .55 * way, road), oil = 0; sand = Math.max(sand, sm(10.05, 11, x) * (.42 + .48 * n1), sm(.60, .92, n1) * .74 * (Math.abs(z) < 8.6 && x > -4 ? .6 : 1)); for (const [a, b] of feet) sand = Math.max(sand, sm(1.15, .3, Math.hypot(x - a + .12, z - b - .16)) * (.55 + .3 * n2)); sand *= 1 - .55 * busy; if (Math.abs(x) < 2.6 && Math.abs(z) < 4.3) sand *= .25;
    for (const [a, b, rad, k] of oils) oil = Math.max(oil, k * .62 * sm(rad * 1.5, 0, Math.hypot(x - a, z - b))); return [sand, oil, clamp(busy * .9 + sm(7, 9, x) * sm(11.2, 9.5, x) * .5 + n2 * .25), m * (1 + (n * 7 % 9) / 10)];
  };
}
function skin(n, ways) {
  const { x0, x1, z: Z } = PAD, m = layoutOf(n, {}).mirror, at = field(n, m), P = [], N = [], Y = [], I = [], tops = [], top = .06, corner = (p, u, a) => { P.push(...p); N.push(...u); Y.push(...a); return P.length / 3 - 1; }, face = (a, b, c, d) => I.push(a, b, c, a, c, d), UP_ = [0, 1, 0];
  const X = [x0, -5, -4.5, -3.85, -3.1, -2.3, -1.5, -.75, 0, .75, 1.5, 2.3, 3.1, 3.85, 4.6, 5.4, 6.2, 7, 7.8, 8.6, 9.3, 9.9, 10.4, 10.8, 11.1], w = X.length, E = [0, .35, .8, 1.4, 2.1, 2.8], W = [...E, ...Array.from({ length: 51 }, (_, i) => 3.55 + i * (Z * 2 - 7.1) / 50), ...E.map(v => Z * 2 - v).reverse()];
  W.forEach((v, j) => X.forEach((x, i) => { const o = corner([x, top, v - Z], UP_, at(x, v - Z)); if (i && j) face(o - w - 1, o - 1, o, o - w); }));
  for (const [a, b, c, d] of [[11.1, x1, -Z, -21.8], [11.1, x1, 21.8, Z], [16.7, x1, -21.8, 21.8]]) face(...[[a, c], [a, d], [b, d], [b, c]].map(([x, z]) => corner([x, top, z], UP_, at(x, z))));      // what looks out from under the house
  for (const [a, b, c, d, u, v] of [[x0, Z, x1, Z, 0, 1], [x1, -Z, x0, -Z, 0, -1], [x0, -Z, x0, Z, -1, 0], [x1, Z, x1, -Z, 1, 0]]) face(...[[a, b, -.3], [c, d, -.3], [c, d, top], [a, b, top]].map(([x, z, y]) => corner([x, y, z], [u, 0, v], [0, 0, .5, at(x, z)[3]])));
  // the two ways in, in the pieces they are solid in (`ways`: the top of each comes first), cut finer so that sand may end somewhere
  for (const g of ways) {
    const p = g.attributes.position.array, q = g.attributes.normal.array, c = (A, i) => [A[i * 3], A[i * 3 + 1], A[i * 3 + 2]], [A, B, D, E4] = [0, 1, 2, 5].map(i => c(p, i)), K = 4, L = 2, first = P.length / 3;
    for (let i = 0; i <= K; i++) for (let j = 0; j <= L; j++) { const u = i / K, v = j / L, r = [0, 1, 2].map(k => lerp(lerp(A[k], B[k], v), lerp(E4[k], D[k], v), u)), side = lane(r[2]), y = at(Math.max(r[0], x0 + .1), r[2]); y[0] = Math.max(sm(2.4, 3.5, side) * (.72 + .6 * vnoise(r[0] * .9 + n, r[2] * .9, 3)), .55 * sm(.35, 0, u) * sm(1.2, 2.2, side), y[0] * .8 * u); y[1] = 0; const o = corner(r, UP_, y), t = L + 1; if (i && j) face(o - t - 1, o - t, o, o - 1); } tops.push([first, P.length / 3]);
    for (let t = 6; t < p.length / 3; t += 3) I.push(...[0, 1, 2].map(k => corner(c(p, t + k), c(q, t + k), [0, 0, .5, at(0, 0)[3]])));
  }
  const g = new T.BufferGeometry(), c = new T.Color('#907d6a'), col = new Float32Array(P.length); for (let i = 0; i < col.length; i += 3) col.set([c.r, c.g, c.b], i); for (const [k, a, s] of [['position', P, 3], ['normal', N, 3], ['color', col, 3], ['aY', Y, 4]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(a), s)); g.setIndex(I); g.userData.tops = tops;      // tops: corners of the ways in, depotsand.js lifts them where the ground is higher
  const s = new T.Mesh(g, floor()); s.receiveShadow = true; s.name = 'floor'; return s;
}

/* ---------- pieces from the forge, joined: [[name, [x, y, z], ry, { tint, wear, mirror }], ...] => one mesh per surface (tools/forge/make/site_depotyard.py) ---------- */
const m4 = new T.Matrix4(), q4 = new T.Quaternion(), UP = new T.Vector3(0, 1, 0), ONE = new T.Vector3(1, 1, 1);
export function joined(list) {
  const o = {}, g = model('depotyard/' + list[0][0], list[0][3]); for (const [n, p, ry = 0, how] of list) { const c = cast('depotyard/' + n, how); for (const k in c) (o[k] ||= []).push(c[k].applyMatrix4(m4.compose(new T.Vector3(...p), q4.setFromAxisAngle(UP, ry), ONE))); }
  for (const k of g.children) { k.geometry.dispose(); k.geometry = o[k.name].length > 1 ? mergeGeometries(o[k.name]) : o[k.name][0]; } return g;
}

/* ---------- the number, at both ends ---------- */
const FONT = 'px "Arial Narrow", "Helvetica Neue", Arial, sans-serif', scratched = (x, w, h) => { x.globalCompositeOperation = 'source-atop'; for (let i = 0; i < 30; i++) { x.globalAlpha = .05 + hash(i, w) * .16; x.fillStyle = hash(i, h, 2) < .7 ? '#5b4631' : '#fff3d6'; x.fillRect(hash(i, 1) * w, hash(i, 2) * h, 4 + hash(i, 3) * 40, 1 + hash(i, 4) * 3); } x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; };
const word = () => cell('yard word', 420, 96, (x, w, h) => { x.fillStyle = C.yellow; x.fillRect(0, 0, w, h); x.fillStyle = C.dark; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '900 82' + FONT; x.fillText('DEPOT', w / 2, h / 2 + 6, w - 40); scratched(x, w, h); }), figure = d => cell('yard ' + d, 92, 136, (x, w, h) => { x.clearRect(0, 0, w, h); x.fillStyle = '#e6d9b8'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '900 148' + FONT; x.fillText(d, w / 2, h / 2 + 8, w - 6); scratched(x, w, h); });

// g: the group of the depot. n its number, ways: the geometry of the two ramps
export function draw(g, { n, ways }) {
  g.add(skin(n, ways)); const num = String(n), { x0, z: Z } = PAD, sg = [], l = [];
  for (const s of [-1, 1]) {                                            // posts where they are solid (x0 + .1 and x0 + 1.7), the board on rails in front of them
    const z = s * (Z - .4), ry = s < 0 ? PI : 0, f = z + s * .128, w = Math.min(.68, 1.8 / num.length); for (const x of [.1, 1.7]) l.push(['post', [x0 + x, .06, z], ry, { wear: { bare: .4, steel: .5 } }]); l.push(['plate', [x0 + .9, 3.25, z], ry, { tint: { board: C.dark }, wear: { sheet: .22, steel: .4, bare: .4 } }]);
    sg.push(quad(word(), 1.72, .393, x0 + .9, 3.78, f, 0, ry)); [...num].forEach((d, i) => sg.push(quad(figure(d), w, 1.02, x0 + .9 + (i - (num.length - 1) / 2) * w * .96 * s, 2.97, f, 0, ry)));
  }
  g.add(joined(l), sheetMesh(sg));
}
