// What lies past the machine: a sky of other people's lamps and the Roll, the immense coil of asphalt every road was ever unwound from. Shapes and shaders only; what happens there: src/mods/beyond.js.
// The coil is wound like tape that slipped sideways: each turn is wider than the one inside it, so from within you see the edges of all of them, and every edge carries a stretch of the trip you drove.
import * as T from 'three';
import { U } from './nature.js';
import { PI, TAU, clamp, smooth, lerp, rng, kit, MAT, group } from '../lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), val = value => ({ value }), { sin, cos, abs, floor, min, max } = Math;
const hush = m => { m.userData.ghost = true; m.frustumCulled = false; m.raycast = () => {}; return m; };

/* ---------- shared by every shader here ---------- */
export const TURNS = 8, W0 = 18, SHELF = 24, GAP = 10, SCALE = 3, FIRST = 1200;       // turns of the coil, half width of the innermost, how far each next one sticks out, metres between them; trip metres per metre of roll, where kilometre 0 lies
export const CURVE = { n: 256, step: 8 };                              // the real road near the player: sideways offset and height, one sample every 8 m
export const B = {
  uT: val(0), uK: val(0), uTint: val(new T.Color('#fff')), uBack: val(new T.Color('#caa27a')), uRoll: val(0), uStare: val(0),
  uCurl: val(0), uR: val(420), uQ: val(0), uMid: val(V()), uCurve: val(null), uCurveAt: val(0), uTrip: val(null), uTripN: val(1), uWave: val(-1), uGlow: val(0), uDark: val(0), uOpen: val(0), uDawn: val(0), uWide: val(0),
};

/* ---------- the sky: every star is a pair of lamps, a long way off. White ones are coming, red ones are going ---------- */
export function makeSky() {
  const m = new T.Mesh(new T.SphereGeometry(880, 32, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, transparent: true, fog: false, toneMapped: false, uniforms: { ...B, uN: U.uN, uGo: val(0) },
    vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `uniform float uT,uK,uGo,uStare,uRoll,uDawn;uniform vec3 uTint,uBack;uniform sampler2D uN;varying vec3 vD;
    float h1(vec3 p){p=fract(p*vec3(.1031,.1130,.1377));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
    vec3 pairs(vec3 v,float K,float px,float seed){vec3 p=v*K,c=floor(p);float a=h1(c+seed);if(a<.80)return vec3(0.);vec3 q=c+vec3(.3)+.4*vec3(h1(c+seed+3.),h1(c+seed+7.),h1(c+seed+11.));float L=length(q);if(abs(L-K)>.40)return vec3(0.);q/=L;
      vec3 t=normalize(cross(q,vec3(0.,1.,.02)));float sep=mix(.0022,.0062,h1(c+seed+17.))*(22./K);float s=px*mix(.75,1.5,h1(c+seed+5.)*h1(c+seed+6.));float b=0.;
      for(int i=-1;i<2;i+=2){float d=length(v-q-t*sep*float(i));b+=smoothstep(s*1.7,s*.35,d)+.07*max(0.,exp(-d*d/(s*s*7.))-.02);}
      float tw=.6+.4*sin(uT*(.15+.3*h1(c+seed+9.))+a*60.);float go=smoothstep(-.35,.55,q.z);go=mix(go,0.,uStare);vec3 col=mix(vec3(1.,.95,.84),vec3(1.,.20,.11),step(h1(c+seed+21.),go*.86));
      return col*b*mix(tw,1.,uStare)*(a-.80)*6.;}
    void main(){vec3 v=normalize(vD);float an=uT*.0032+uGo,c=cos(an),s=sin(an);vec3 w=vec3(v.x,v.y*c-v.z*s,v.y*s+v.z*c);float px=max(length(fwidth(v))*1.1,.0009);
      vec3 col=vec3(.0035,.0042,.0095);float n=texture2D(uN,vec2(dot(w,vec3(.6,.3,.5)),dot(w,vec3(-.3,.7,.2)))*.55).r,n2=texture2D(uN,vec2(dot(w,vec3(.1,.8,-.4)),dot(w,vec3(.7,.1,.5)))*1.3+.3).r;
      float band=exp(-pow(dot(w,normalize(vec3(.75,.35,-.2)))*2.6,2.));col+=vec3(.017,.022,.040)*band*smoothstep(.35,.85,n*.65+n2*.35);col+=vec3(.030,.014,.012)*band*smoothstep(.55,.95,n2)*.6;
      vec3 st=pairs(w,17.,px*1.15,0.)*1.2+pairs(w.yzx,29.,px*.9,37.)*.75+pairs(w.zxy,47.,px*.7,74.)*.45;
      col+=st*(1.-uRoll*.35);
      float back=smoothstep(.15,1.,-v.z);col+=uBack*uBack*back*exp(-abs(v.y+.004)*(46.+60.*uK))*(.55*(1.-uRoll));
      col*=1.-uDawn*.8;col+=uDawn*(vec3(1.,.52,.26)*exp(-max(v.y,0.)*5.)*(.35+.65*smoothstep(-.4,1.,v.z))*.55+vec3(.10,.16,.30)*smoothstep(-.1,.8,v.y)*.55);
      float face=v.z*.5+.5;float a=smoothstep(0.,1.,clamp(uK*2.3-1.25*(1.-face)*(1.-uK),0.,1.));
      gl_FragColor=vec4(sqrt(max(col,0.)),a);}` }));
  hush(m); m.renderOrder = -9; return m;
}


/* =====================================================================================================================
   THE ROLL
   ===================================================================================================================== */
// (a metres along, turn i, u metres sideways, lift) -> place. Near the player it lies on the real road, from 60 m on it follows the coil.
const BEND = `uniform float uCurl,uR,uQ,uCurveAt,uOpen;uniform vec3 uMid;uniform sampler2D uCurve;
  float turnOf(float a,float i){return i+a/(6.2831853*uR)*uCurl;}
  float halfW(float t){return max(2.,${W0.toFixed(1)}+${SHELF.toFixed(1)}*t);}
  vec3 bend(float a,float i,float u,float lift,out vec3 n){float k=max(uCurl,.0002)/uR,th=a*k,off=${GAP.toFixed(1)}*turnOf(a,i)-lift,r=1./k+off,w=smoothstep(60.,240.,abs(a));vec2 c=texture2D(uCurve,vec2((uMid.z+a-uCurveAt)/${(CURVE.n * CURVE.step).toFixed(1)}+.5/${CURVE.n.toFixed(1)},.5)).rg;
    float near=step(i,.5)*(1.-w);n=normalize(mix(vec3(0.,1.,0.),vec3(0.,cos(th),-sin(th)),w));return vec3(uMid.x+u+(c.x-uMid.x)*(1.-smoothstep(60.,420.,abs(a))),mix(uMid.y,c.y,near)+w*(1.-cos(th))/k-off*cos(th)*max(w,step(.5,i))+lift*near,uMid.z+mix(a,r*sin(th),w));}`;
const TRIP = `uniform sampler2D uTrip;uniform float uTripN;vec4 tripA(float s){return texture2D(uTrip,vec2(s/100./uTripN,.25));}vec4 tripB(float s){return texture2D(uTrip,vec2(s/100./uTripN,.75));}`;
// the same for things that stand on the road: moves a mesh from where it really is to where the eye expects it. Nothing within 60 m is touched, so what you can reach is always where it looks.
const _q = new T.Quaternion(), _X = V(1, 0, 0);
export function bendMesh(m, x, y, z, rot, road = x) {
  const M = B.uMid.value, a = z - M.z, w = smooth(60, 240, abs(a)); if (w <= 0) { if (m.userData.bent) { m.userData.bent = false; m.position.set(x, y, z); m.quaternion.copy(rot); } return; } const k = max(B.uCurl.value, .0002) / B.uR.value, th = a * k, up = y - M.y; x += (M.x - road) * smooth(60, 420, abs(a)); const t = a / (TAU * B.uR.value) * B.uCurl.value, r = 1 / k + GAP * t - up; if (abs(th) > 3.3) { m.position.set(x, -4000, z); m.userData.bent = true; return; }
  m.userData.bent = true; m.position.set(x, M.y + w * (1 - cos(th)) / k - (GAP * t - up) * cos(th) * w + up * (1 - w), M.z + lerp(a, r * sin(th), w)); m.quaternion.setFromAxisAngle(_X, -th * w).multiply(rot);
}
export function makeRoll() {
  const A = []; for (let j = -110; j <= 110; j++) { const t = j / 110; A.push(t * (.18 + .82 * t * t)); } const us = [-1, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, 1], P = [], N = [], I = [], nu = us.length; let base = 0;
  for (let i = 0; i < TURNS; i++) { for (const a of A) for (const u of us) { P.push(u, i, a); N.push(0, 1, 0); } for (let j = 0; j < A.length - 1; j++) for (let q = 0; q < nu - 1; q++) { const a = base + j * nu + q; I.push(a, a + nu, a + 1, a + 1, a + nu, a + nu + 1); } base += A.length * nu; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setIndex(I);
  const mat = new T.MeshStandardMaterial({ color: '#fff', roughness: .93, metalness: 0, side: T.DoubleSide, fog: false }); mat.onBeforeCompile = s => { Object.assign(s.uniforms, B, { uN: U.uN });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${BEND}uniform float uWide;varying vec4 vS;varying vec3 vRw;varying float vHw;`).replace('#include <beginnormal_vertex>', 'float C=6.2831853*uR,aa=position.z*C*.5;vec3 rn;float tt=turnOf(aa,position.y),hw=halfW(tt)+uWide*620.*step(position.y,.5)*smoothstep(-34.,-420.,aa),uu=position.x*hw;vec3 rp=bend(aa,position.y,uu,.05,rn);vec3 objectNormal=rn;vS=vec4((aa+position.y*C+uQ-' + `${FIRST}.)*${SCALE}.,uu,position.y,aa);vRw=rp;vHw=hw;`).replace('#include <project_vertex>', '#include <project_vertex>\ngl_Position.z-=uWide*step(position.y,.5)*step(60.,-aa)*.0006*gl_Position.w;').replace('#include <begin_vertex>', 'vec3 transformed=rp;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nuniform sampler2D uN;uniform float uT,uCurl,uR,uQ,uRoll,uWave,uGlow,uDark,uOpen,uWide;uniform vec3 uMid;varying vec4 vS;varying vec3 vRw;varying float vHw;${TRIP}
      float ln(float d,float w){float f=fwidth(d);float W=max(w,f*.75);return smoothstep(W+f,W,abs(d))*min(1.,(w+f*.35)/W);}vec3 rollGlow;`).replace('#include <color_fragment>', `
      { float s=vS.x,u=vS.y,i=vS.z,a=vS.w,C=6.2831853*uR,hw=vHw,q=uQ+a;
      float lay=i<.5?mix(step(-20.,q),1.,smoothstep(.9,1.,uCurl)):step(a+C*.5,(uCurl-.45-.045*i)*C*3.);if(lay<.5||uRoll<.004)discard;
      float lat=i<.5?u:abs(u)-(hw-${(SHELF / 2).toFixed(1)}),big=i<.5?1.:3.2,d=distance(vRw,cameraPosition),near=smoothstep(260.,20.,d);
      vec4 A=tripA(s),D=tripB(s);float have=step(0.,s)*step(s,uTripN*100.);vec2 g=vec2(u,s/${SCALE}.+i*77.);float n1=texture2D(uN,g/190.).r,n2=texture2D(uN,g/41.).r,pb=texture2D(uN,g/5.).b,cr=1.-smoothstep(0.,.07,texture2D(uN,g/60.+n2*.03).a),gr=texture2D(uN,g/2.3).g;
      vec3 tar=vec3(.034,.034,.040)*(.7+.7*n1)*(1.+(gr-.5)*1.1*near+pb*.45*near);tar*=1.-.55*cr;float inn=i<.5?1.:smoothstep(-.5,6.5,abs(u)-hw+${SHELF.toFixed(1)});
      float off=(D.g-.5)*24.*(i<.5?.12:1.),x=lat-off,day=D.r;vec3 land=A.rgb*A.rgb;land=mix(land*vec3(.16,.22,.44),land,day);                // the country it lay in, pressed into the tar
      float edge=lat+(n2-.5)*7.+(n1-.5)*5.,bed=i<.5?smoothstep(4.4,7.5,abs(edge))*smoothstep(17.5,13.5,abs(edge)):smoothstep(10.8,8.6,abs(edge));bed*=have*(.72+.5*n1)*(1.-.35*cr);
      vec3 base=mix(tar,land*.5,bed*(i<.5?.42:.84)),em=land*bed*(i<.5?.05:.27+.10*sin(uT*.21+s*.0011+i*1.7));
      if(i<.5&&uWide>.001){float wd=smoothstep(10.,30.,abs(u))*uWide,cl=texture2D(uN,g/420.+.3).r;vec3 nw=land*.35+mix(vec3(.50,.29,.13),vec3(.27,.31,.13),smoothstep(.42,.62,cl))*.6;base=mix(base,nw*(.35+.75*n1)*(.7+.5*cl),wd);em=mix(em,nw*(.16+.22*cl)+vec3(1.,.62,.34)*.10*smoothstep(200.,1100.,d),wd);}
      float road=i<.5?0.:ln(lat,3.3);base=mix(base,tar*1.1,road);em*=1.-.93*road;
      float rut=(ln(x-.85*big*.7,.16*big)+ln(x+.85*big*.7,.16*big))*have,rim=(ln(x-.85*big*.7-.22*big,.05*big)+ln(x+.85*big*.7-.22*big,.05*big))*have;base*=1.-.6*rut;em+=vec3(1.,.70,.40)*rim*(i<.5?.10:.34)*(.7+.3*sin(s*.02-uT*2.));           // the ruts really driven
      float dash=step(fract(s/(i<.5?36.:90.)),.45);em+=vec3(1.,.93,.78)*(ln(lat,i<.5?.09:.42)*dash)*(i<.5?.10:.13);base=mix(base,vec3(.85,.80,.68),ln(lat,i<.5?.09:.36)*dash*(i<.5?.8:.42));if(i<.5){float el=ln(abs(u)-3.55,.07);base=mix(base,vec3(.8,.76,.66),el*.7);em+=vec3(1.,.93,.78)*el*.05;}
      em+=vec3(1.,.66,.32)*D.b*exp(-x*x/(i<.5?14.:46.))*(i<.5?.16:.55);                                                                      // where you stopped, a warmth stays
      float km=ln(fract(s/1000.+.5)*1000.-500.,i<.5?1.2:5.)*have;base=mix(base,vec3(.6),km*.4);em+=vec3(.9,.95,1.)*km*(i<.5?.03:.16);
      float rm=hw-abs(u);em+=vec3(1.,.80,.55)*(ln(rm-.35,.35)*.55+.10*exp(-rm/1.8));base*=smoothstep(-.2,.6,rm);                             // the cut edge of the tape
      float under=i<.5?1.:smoothstep(uMid.y-.5,uMid.y+22.,vRw.y);float haze=smoothstep(260.,1500.,d);em=mix(em,em*.72+vec3(.010,.013,.022),haze);
      if(uWave>0.){float f=exp(-pow((abs(a)-uWave)/60.,2.));em+=vec3(1.,.76,.46)*f*.22+land*.07*smoothstep(uWave,uWave-120.,abs(a))*have;}
      base*=.22+.78*inn;em*=.35+.65*inn;em*=(1.+uGlow*.7)*under*(1.-uDark);base*=under*(1.-uDark);diffuseColor=vec4(base,1.);rollGlow=em*uRoll; }`).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=rollGlow;'); };
  const m = hush(new T.Mesh(g, mat)); m.receiveShadow = true; m.renderOrder = -6; return m;
}
// pictures lying in the layers: numbers, foundations, somebody. Seen from below, so they are the wrong way round.
export const CELLS = { fig: 10, palm: 11, slab: 12, ring: 13, hole: 14 };
let sheet = null; export function marks() {
  if (sheet) return sheet; const S = 256, cv = document.createElement('canvas'); cv.width = cv.height = S * 4; const c = cv.getContext('2d'); c.strokeStyle = c.fillStyle = '#fff'; c.lineCap = c.lineJoin = 'round';
  const at = (i, f) => { c.save(); c.translate(i % 4 * S + S / 2, floor(i / 4) * S + S / 2); f(); c.restore(); };
  // numerals cut like road paint: bars, and gaps where the stencil held together
  const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abfgcd' }, L = { a: [-42, -100, 42, -100], b: [56, -88, 56, -10], c: [56, 10, 56, 88], d: [-42, 100, 42, 100], e: [-56, 10, -56, 88], f: [-56, -88, -56, -10], g: [-38, 0, 38, 0] };
  for (let d = 0; d < 10; d++) at(d, () => { c.lineWidth = 26; c.lineCap = 'butt'; for (const s of SEG[d]) { const [a, b, e, f] = L[s]; c.beginPath(); c.moveTo(a, b); c.lineTo(e, f); c.stroke(); } });
  at(CELLS.fig, () => { c.lineWidth = 9; c.setLineDash([26, 12]); c.beginPath(); c.arc(4, -82, 24, 0, TAU); c.stroke(); c.beginPath(); c.moveTo(-22, -52); c.bezierCurveTo(-60, -30, -88, 10, -96, 34); c.moveTo(26, -52); c.bezierCurveTo(62, -40, 70, -70, 92, -96); c.moveTo(-22, -50); c.bezierCurveTo(-34, 6, -26, 30, -30, 40); c.bezierCurveTo(-44, 70, -70, 84, -62, 112); c.moveTo(26, -50); c.bezierCurveTo(30, 10, 24, 30, 30, 42); c.bezierCurveTo(34, 76, 22, 96, 34, 116); c.stroke(); });
  at(CELLS.palm, () => drawPalm(c, 86)); at(CELLS.slab, () => { c.lineWidth = 8; c.strokeRect(-112, -112, 224, 224); c.lineWidth = 3; c.beginPath(); c.moveTo(-112, -112); c.lineTo(112, 112); c.moveTo(112, -112); c.lineTo(-112, 112); c.stroke(); c.globalAlpha = .16; c.fillRect(-112, -112, 224, 224); });
  at(CELLS.ring, () => { for (let i = 0; i < 4; i++) { c.lineWidth = 11 - i * 2.4; c.globalAlpha = 1 - i * .2; c.beginPath(); c.arc(0, 0, 22 + i * 29, 0, TAU); c.stroke(); } }); at(CELLS.hole, () => { const g = c.createRadialGradient(0, 0, 40, 0, 0, 120); g.addColorStop(0, '#fff0'); g.addColorStop(.35, '#ffff'); g.addColorStop(.5, '#fff6'); g.addColorStop(1, '#fff0'); c.fillStyle = g; c.fillRect(-128, -128, 256, 256); });
  sheet = new T.CanvasTexture(cv); sheet.anisotropy = 8; return sheet;
}
export function drawPalm(c, s) {                                       // a hand somebody leaned on wet glass with: pads and gaps, a little of it running down
  c.save(); c.scale(s / 86, s / 86); const pad = (x, y, w, h, r) => { c.beginPath(); c.ellipse(x, y, w, h, r, 0, TAU); c.fill(); }; pad(-6, 44, 44, 40, .15); pad(26, 24, 26, 30, -.4); [[-44, -8, -.28, 1], [-19, -28, -.09, 1.16], [9, -31, .06, 1.2], [36, -18, .24, 1.04]].forEach(([x, y, r, l]) => { c.save(); c.translate(x, y); c.rotate(r); pad(0, 0, 11, 15, 0); pad(0, -29 * l, 10, 13, 0); pad(0, -55 * l, 9.5, 12, 0); c.restore(); }); c.save(); c.translate(62, 30); c.rotate(.95); pad(0, 0, 12, 20, 0); pad(0, -34, 11, 14, 0); c.restore();
  c.globalAlpha *= .5; for (const [x, y, l] of [[-22, 70, 34], [10, 78, 22]]) c.fillRect(x, y, 3.4, l); c.restore();
}
// Marks pressed into the turns: rings where you stopped, craters where you crashed, somebody lying where somebody died.
export function makeMarks(maxN = 400) {
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, -.5, .5, 0, .5, .5, 0], 3)); g.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2)); g.setIndex([0, 1, 2, 1, 3, 2]); const S = new T.InstancedBufferAttribute(new Float32Array(maxN * 4), 4), D = new T.InstancedBufferAttribute(new Float32Array(maxN * 4), 4); g.setAttribute('aS', S); g.setAttribute('aD', D); g.instanceCount = 0;
  const m = hush(new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, toneMapped: false, uniforms: { ...B, uSheet: val(marks()) },
    // aS: metre of the trip, which side (-1, 1), size, turn of the picture; aD: picture, strength, warmth
    vertexShader: `attribute vec4 aS,aD;${BEND}varying vec2 vU,vO;varying vec3 vD2;varying float vShow;void main(){float C=6.2831853*uR,at=aS.x/${SCALE}.+${FIRST}.-uQ,i=floor(at/C+.5),c=cos(aS.w),s=sin(aS.w),z=aS.z*(i<.5?.5:1.);vec2 l=position.xy*z;l=vec2(l.x*c-l.y*s,l.x*s+l.y*c);float a=at-i*C+l.y;vec3 n;float hw=halfW(turnOf(a,i));
      float u=i<.5?aS.y*9.5:aS.y*(hw-${(SHELF / 2).toFixed(1)});vec3 p=bend(a,i,u+l.x,.12,n);float lay=i<.5?step(-20.,uQ+a):step(a+C*.5,(uCurl-.45-.045*i)*C*3.);vShow=lay*step(-.5,i)*(1.-aD.w*step(i,.5))*step(i,${TURNS - 1}.5)*(i<.5?1.:smoothstep(uMid.y,uMid.y+22.,p.y));
      vU=(vec2(mod(aD.x,4.),3.-floor(aD.x/4.))+uv)/4.;vO=vec2(.006*c,.006*s);vD2=aD.yzw;gl_Position=vShow<.01?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.);gl_Position.z-=.0004*gl_Position.w;}`,
    fragmentShader: 'uniform sampler2D uSheet;uniform float uRoll,uDark,uT;varying vec2 vU,vO;varying vec3 vD2;varying float vShow;void main(){float a=texture2D(uSheet,vU).a,h=texture2D(uSheet,vU+vO).a-texture2D(uSheet,vU-vO).a;vec3 w=mix(vec3(.62,.78,1.),vec3(1.,.62,.28),vD2.y);vec3 c=w*(a*.5+max(h,0.)*1.2);float al=max(a*.62,abs(h));gl_FragColor=vec4(sqrt(c*vD2.x),al*vShow*uRoll*(1.-uDark));}' }))); m.renderOrder = -5;
  return { mesh: m, set(list) { const n = g.instanceCount = min(maxN, list.length); for (let i = 0; i < n; i++) { S.array.set(list[i].slice(0, 4), i * 4); D.array.set(list[i].slice(4, 8), i * 4); } S.needsUpdate = D.needsUpdate = true; } };
}

/* =====================================================================================================================
   THINGS
   ===================================================================================================================== */
const shared = new Map(), once = (k, f) => { if (!shared.has(k)) shared.set(k, f()); return shared.get(k); };
export const softTex = () => once('soft', () => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.25, '#fff8'); g.addColorStop(1, '#fff0'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); });
export const halo = (c, s, o = 1) => { const m = new T.Sprite(new T.SpriteMaterial({ map: softTex(), color: c, transparent: true, opacity: o, blending: T.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false })); m.scale.setScalar(s); m.raycast = () => {}; return m; };
export function palmDecal() { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.translate(128, 138); x.fillStyle = '#2c4450'; x.globalAlpha = .75; for (const [i, j] of [[-3, 0], [3, 0], [0, -3], [0, 4], [2, 3], [-2, 3]]) { x.save(); x.translate(i, j); drawPalm(x, 93); x.restore(); } x.globalAlpha = 1; x.fillStyle = '#f2fbff'; drawPalm(x, 86); const m = new T.Mesh(new T.PlaneGeometry(.25, .25), new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), color: '#ffffff', transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4 })); m.renderOrder = 9; return hush(m); }

/* ---------- the three odd moments, seen from the other side: a warm patch in the road with a picture in it, and a thread of light going up ---------- */
export function momentModel(m) {
  const w = [7, 5, 3.4][m], g = new T.Group(), cell = [CELLS.ring, CELLS.hole, CELLS.palm][m], geo = new T.PlaneGeometry(w, w).rotateX(-PI / 2).rotateY(PI), uv = geo.attributes.uv; for (let i = 0; i < 4; i++) uv.setXY(i, (cell % 4 + uv.getX(i)) / 4, (3 - floor(cell / 4) + uv.getY(i)) / 4);
  const mat = new T.MeshBasicMaterial({ map: marks(), color: '#ff9a3c', transparent: true, depthWrite: false, fog: false, toneMapped: false, side: T.DoubleSide }), p = new T.Mesh(geo, mat); p.position.y = .14; p.renderOrder = 6; g.add(hush(p));
  const c = hush(new T.Mesh(new T.CylinderGeometry(m === 1 ? 1.9 : .5, m === 1 ? 1.9 : .5, 90, 24, 1, true).translate(0, 45, 0), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, toneMapped: false, uniforms: { uO: val(1), uT: B.uT }, vertexShader: 'varying vec2 vU;varying float vF;void main(){vU=uv;vec4 p=modelViewMatrix*vec4(position,1.);vF=abs(dot(normalize(normalMatrix*normal),normalize(p.xyz)));gl_Position=projectionMatrix*p;}', fragmentShader: 'uniform float uO,uT;varying vec2 vU;varying float vF;void main(){gl_FragColor=vec4(vec3(1.,.72,.38)*pow(1.-vU.y,2.)*.24*vF*vF*uO*(.8+.2*sin(uT*1.7+vU.y*30.)),1.);}' }))); c.renderOrder = 6; g.add(c);
  if (m === 1) { const h = hush(new T.Mesh(new T.CircleGeometry(1.75, 40).rotateX(-PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: B.uT, uN: U.uN }, vertexShader: 'varying vec2 l;void main(){l=position.xz/1.75;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uT;uniform sampler2D uN;varying vec2 l;void main(){float r=length(l),n=texture2D(uN,l*.35+vec2(uT*.02,0.)).r;vec3 c=mix(vec3(.30,.56,.78),vec3(.93,.90,.80),smoothstep(.45,.75,n));c*=1.+.5*smoothstep(.6,1.,r);gl_FragColor=vec4(c,smoothstep(1.,.9,r));}' }))); h.position.y = .13; h.renderOrder = 5; g.add(h); }       // through the hole: a noon sky, from above
  g.userData = { mat, column: c }; return g;
}

export { M2, machineModel, run, rib, hoop, tall, thick, cord, LOOKS_AT, PASS, LOOKS, look, choose, showGreen, skin } from './sleeper.js'; export { bones, bone, spines, high, FRONT, BACK } from './spine.js';                  // the last machine
export function smallCar() { const g = new T.Group(), k = kit(); k.box(1.5, .5, 3.2, '#2a2a30', 0, .6, 0); k.box(1.3, .5, 1.6, '#c4622b', 0, 1.05, -.2); g.add(k.mesh('matte')); for (const x of [-.55, .55]) { const h = halo('#ffe6b4', 7, 1); h.position.set(x, .7, 1.7); g.add(h); } g.traverse(o => { if (o.material) { o.material = o.material.clone(); Object.assign(o.material, { fog: false, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: -14000 }); } }); return g; }
