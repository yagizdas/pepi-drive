// The last machine. Something very large that lies on the road, black against the night. It has no light of its own: you know it by what it covers. At its foot hangs one lamp over an empty seat.
// It comes in several looks (LOOKS), all with the same seat, the same solid parts and the same ride up; `wear` in the rig changes from one to another at once. The developer page (mods/dev.js) has buttons for them, and one that turns the green picture (green.js) on and off.
//   M2                where the seat, the cuffs and the solid parts are       machineModel()   group with userData.rig, moved by mods/beyond.js
//   run(rig, t, dt)   everything that moves by itself. t: seconds since somebody sat down (0: asleep); true at the moment it breathes out
//   rib(), hoop() ..  the long body that moves like a snake        spine.js: the short one, that grows out of both ends
import * as T from 'three';
import { kit, clamp, lerp, smooth, hash, PI, TAU } from '../lib.js';
import { B, halo, palmDecal, softTex } from './beyond.js';
import { U } from './nature.js';
import { makeGreen } from './green.js';
import { closed } from './spine.js';

const { abs, sin, cos, min, max, sign, pow, sqrt, exp } = Math, val = v => ({ value: v }), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const box = (w, h, d, x, y, z) => ({ t: 'box', w, h, d, at: [x, y, z] });
const EDGE = 17.65, DRUM = [15, 61], LAMP = [0, 7.6, -20.2];              // the white lines of the road, on which its feet stand; the rolled up road at its front: height, z; the lamp over the seat
export const M2 = { seat: [0, 2.95, -21.2], out: [2.2, 2.6, -23], horn: [0, 2.8, -20], hand: [.33, 2.78, -20.02], rest: [.175, 2.56, -20.72],
  shape: [box(6, 1.6, 5, 0, .8, -21.5), ...[0, 1, 2, 3].map(i => box(3, .4 * (i + 1), .55, 0, .2 * (i + 1), -26.05 + i * .55)), box(42, 40, 44, 0, 20, 8.5), ...[-1, 1].map(s => box(6, 20, 50, s * 21, 10, 8)), { t: 'cyl', r: 14.6, h: 36, at: [0, DRUM[0], DRUM[1]], rot: [0, 0, PI / 2] }, box(.9, 1.1, .5, 0, 2.15, -19.9)] };

/* ---------- the looks. rim: how much light runs along its edges, sharp: how thin that line is, sun: where the light behind it is, haze: how much blue-black there is instead of the old warm dust on the horizon
   hole: another night inside it. car: somebody drives in there. spine: bones out of both ends (spine.js). close: they close into a ring in the sky. body 'press': two rollers and nothing else. body 'sleeper': with the head. ribs: the long snake ---------- */
const NIGHT = { rim: .5, sharp: 13, tint: '#b9cbe0', sun: [0, 60, 140], hole: 1, haze: 1 };
export const LOOKS = [
  { name: 'The Hole', body: 'bare', ...NIGHT },
  { name: 'The Spine', body: 'bare', rim: .22, sharp: 6, tint: '#a9a49a', sun: [0, 70, 150], haze: .6, spine: 1, fog: .4 },
  { name: 'The Spine and the Hole', body: 'bare', ...NIGHT, spine: 1 },
  { name: 'The Closed Spine', body: 'bare', ...NIGHT, spine: 1, close: 1 },
  { name: 'The Drum', body: 'press', rim: .30, sharp: 7, tint: '#a9a49a', sun: [0, 90, 150], haze: .7, print: 1 },
  { name: 'The Other Driver', body: 'bare', ...NIGHT, car: 1 },
  { name: 'The Whole Loop', body: 'bare', ...NIGHT, spine: 1, close: 1, car: 1 },
  { name: 'The Long Body, with a head', body: 'sleeper', rim: .2, sharp: 5, tint: '#a9a49a', sun: [0, 70, 150], fog: .5, ribs: 1, haze: .5, eyes: 1 }];
const MEMO = 'pepi-drive.machine3', kept = k => { try { return localStorage.getItem(k); } catch { return null; } }, store = (k, x) => { try { localStorage.setItem(k, x); } catch { /* private window */ } };
export const look = { n: LOOKS[kept(MEMO)] ? +kept(MEMO) : 6, green: kept(MEMO + '.green') !== '0' };
export const choose = n => { look.n = n; store(MEMO, n); }, showGreen = on => { look.green = on; store(MEMO + '.green', on ? 1 : 0); };

/* ---------- its skin: black. What there is to see is light from behind on its edges, broken where it is worn, and the little the lamp reaches ---------- */
export const now = { uBreath: val(0), uWake: val(0), uSun: val(V()), uLampAt: val(V()), uCar: val(V()), uCarK: val(0), uFloor: val(0), uFace: val(new T.Vector2(0, 1)), uMidst: val(V()) }, share = () => Object.assign(now, { uT: B.uT, uN: U.uN });      // B is not there yet while the files load
const skins = LOOKS.map(() => null); export function skin(n) {
  const L = LOOKS[n]; return skins[n] ||= new T.ShaderMaterial({ side: T.DoubleSide, toneMapped: false, fog: false, uniforms: { ...share(), uTint: val(new T.Color(L.tint)), uRim: val(L.rim), uSharp: val(L.sharp) },
    vertexShader: `attribute float soft;uniform float uBreath;varying vec3 vP,vN,vW;void main(){vec3 p=position+normal*soft*uBreath;vP=position;vN=mat3(modelMatrix)*normal;vec4 w=modelMatrix*vec4(p,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `uniform float uT,uBreath,uWake,uRim,uSharp,uCarK,uFloor;uniform vec2 uFace;uniform vec3 uCar,uMidst;uniform vec3 uSun,uLampAt,uTint;uniform sampler2D uN;varying vec3 vP,vN,vW;
      float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      ${L.hole ? HOLE : ''}${L.car ? CAR : ''}
      void main(){vec3 N=normalize(vN),E=normalize(cameraPosition-vW);vec2 a=abs(N.x)>.6?vP.zy:abs(N.y)>.6?vP.xz:vP.xy;vec4 n1=texture2D(uN,a*.021),n2=texture2D(uN,a*.13+.4);
      N=normalize(N+(vec3(n1.r,n2.g,n2.r)-.5)*.22);if(dot(N,E)<0.)N=-N;vec3 L=normalize(uSun-vW);
      float f=1.-max(dot(N,E),0.),behind=smoothstep(-.35,.75,-dot(L,E)),worn=smoothstep(.25,.75,n1.r*.6+n2.g*.5);
      vec3 c=vec3(.0011,.0012,.0015)+uTint*uTint*pow(f,uSharp)*behind*(.25+.75*smoothstep(-.4,.6,dot(N,L)))*(.25+1.1*worn)*uRim*(1.+.35*uBreath+.8*uWake);
      ${L.hole ? 'c+=other(-E);' : ''}${L.car ? 'c+=driver(-E);' : ''}${L.print ? PRINT : ''}
      vec3 d=uLampAt-vW;float l=length(d),k=clamp(1.-l/15.,0.,1.);c+=vec3(1.,.60,.28)*k*k*max(dot(N,d/max(l,.01)),0.)*(.012+.045*n2.g*n1.r);
      gl_FragColor=vec4(sqrt(c),1.);}` });
}
// inside the hole: another night, slower than yours, all of it falling. When it wakes a day begins in there, over an empty road
const HOLE = `float sp(vec2 p,float s){vec2 g=p*s,i=floor(g),f=fract(g)-.5;float h=h2(i);vec2 o=(vec2(h2(i+7.),h2(i+13.))-.5)*.7;float r=length(f-o);return step(.74,h)*smoothstep(.035+.10*h2(i+5.)*h2(i+9.),.0,r)*(.25+.75*pow(h2(i+3.),2.))*(.7+.3*sin(uT*(.4+h)+h*40.));}
  vec3 other(vec3 d){float y=asin(clamp(d.y,-1.,1.)),x=atan(d.x,d.z);vec2 p=vec2(x,y);vec3 c=vec3(0.);for(int i=0;i<4;i++){float k=float(i);c+=mix(vec3(.62,.78,1.),vec3(1.,.86,.66),step(2.5,k))*sp(p+vec2(k*3.1,uT*(.006+.007*k)),26.-k*5.)*(.42+.10*k);}
    c+=vec3(.42,.50,.60)*.035*exp(-abs(y-.035)*14.)+vec3(1.,.70,.42)*.03*exp(-abs(y-.035)*70.);
    c+=vec3(.0016,.0026,.0045);
    if(uWake>.01){float g=y-.02,s=1./max(.015,-g),z=s*1.6+uT*3.;vec3 sky=mix(vec3(.62,.36,.17),vec3(.030,.050,.075),1.-exp(-max(g,0.)*7.)),land=vec3(.16,.105,.06)*(.7+.5*h2(floor(vec2(x*s*4.,z*2.))));float w=abs(x)*s;land=mix(land,vec3(.03),smoothstep(3.3,3.1,w));land=mix(land,vec3(.5,.45,.35),smoothstep(.14,.08,w)*step(.5,fract(z*.12)));
      c=mix(c,(g>0.?sky:mix(land*.35,vec3(.62,.36,.17)*.7,exp(min(g,0.)*22.)))*.5,uWake*.85);}
    return c;}`;

// somebody drives in there. The road you stand on goes on inside, and far away on it are two small lamps
const CAR = `vec3 driver(vec3 d){if(uCarK<.001)return vec3(0.);vec2 f=uFace,r=vec2(f.y,-f.x);vec3 L=uCar-cameraPosition;float D=length(L),near=smoothstep(130.,9.,D);vec3 c=vec3(0.);
    if(d.y<-.002){float s=(uFloor-cameraPosition.y)/d.y;vec2 p=cameraPosition.xz+d.xz*s-uMidst.xz;float x=dot(p,r),z=dot(p,f),zc=dot(uCar.xz-uMidst.xz,f),xc=dot(uCar.xz-uMidst.xz,r),e=fwidth(x)+.01,n=texture2D(uN,vec2(x,z)*.043).g,n2=texture2D(uN,vec2(x,z)*.31).b;float ahead=zc-z,beam=smoothstep(-2.,8.,ahead)*exp(-max(ahead,0.)/34.)*exp(-pow((x-xc)/(3.+max(ahead,0.)*.24),2.));
      vec3 g=mix(vec3(.10,.075,.045),vec3(.055),smoothstep(3.9+e,3.7,abs(x)))*(.5+.8*n+.3*n2);g=mix(g,vec3(.55,.50,.40),(smoothstep(.09+e,.07,abs(abs(x)-3.45))+smoothstep(.08+e,.06,abs(x))*step(.5,fract(z*.1)))*.8*min(1.,.15/e));c+=g*vec3(1.,.86,.62)*beam*2.4*exp(-s*.004);}
    float cap2=.0011;for(int i=-1;i<2;i+=2){vec3 l=normalize(L+vec3(r.x,0.,r.y)*.62*float(i));float a=length(d-l),z0=max(.10/D,cap2);c+=vec3(1.,.90,.70)*(1.6*smoothstep(z0*1.4,z0*.5,a)+.34*exp(-a*a/(z0*z0*16.))+.055*exp(-a/(.012+.5/D))*(1.+5.*near)+.50*near*near*exp(-a*1.7));}
    return c*uCarK*(1.+1.6*near);}`;
// the drums have rolled over every road there is, and a little of the paint has stayed on them
const PRINT = `{float x=abs(vP.x),e=fwidth(vP.x)+.02,ang=atan(vP.y,vP.z)*3.2,wear=smoothstep(.35,.75,n1.g*.6+n2.r*.5);float l=smoothstep(.16+e,.12,abs(x-17.1))+smoothstep(.10+e,.07,abs(x-3.55))*.7+smoothstep(.10+e,.07,x)*step(.5,fract(ang*.62));c+=vec3(.9,.84,.68)*l*wear*.030*(1.+1.2*uWake);}`;

/* ---------- shapes: a grid pulled into any form. f(u 0..1, v 0..1 all the way round) gives a point, soft(u, v) how much it moves when it breathes ---------- */
export function form(nu, nv, f, soft = 0) {
  const P = new Float32Array((nu + 1) * nv * 3), S = new Float32Array((nu + 1) * nv), I = []; for (let i = 0; i <= nu; i++) for (let j = 0; j < nv; j++) { const o = i * nv + j; P.set(f(i / nu, j / nv), o * 3); S[o] = typeof soft === 'number' ? soft : soft(i / nu, j / nv); if (i < nu) { const b = i * nv + (j + 1) % nv; I.push(o, o + nv, b, b, o + nv, b + nv); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('soft', new T.BufferAttribute(S, 1)); g.setIndex(I); g.computeVertexNormals(); return g;
}
export function limb(pts, r, nu = 60, nv = 16, flat = 1) {                      // along a curve, as thick as r(u) says
  const c = new T.CatmullRomCurve3(pts.map(p => V(...p))), fr = c.computeFrenetFrames(nu), p = V(); return form(nu, nv, (u, v) => { const i = Math.round(u * nu), a = v * TAU, k = r(u, v); c.getPointAt(u, p); p.addScaledVector(fr.normals[i], cos(a) * k).addScaledVector(fr.binormals[i], sin(a) * k * flat); return p.toArray(); });
}
/* a limb that moves: its middle line is given anew for every picture. draw(points, r): r(i, a) is how thick it is at ring i, a the angle round it (PI / 2: up). It lies more or less along z */
export function rope(nu, nv, m) {
  const N = (nu + 1) * nv, P = new Float32Array(N * 3), R = new Float32Array(N * 3), I = []; for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const o = i * nv + j, b = i * nv + (j + 1) % nv; I.push(o, o + nv, b, b, o + nv, b + nv); }
  const g = new T.BufferGeometry(), t = V(), s = V(), u = V(), p = new T.BufferAttribute(P, 3).setUsage(T.DynamicDrawUsage), n = new T.BufferAttribute(R, 3).setUsage(T.DynamicDrawUsage); g.setAttribute('position', p); g.setAttribute('normal', n); g.setAttribute('soft', new T.BufferAttribute(new Float32Array(N), 1)); g.setIndex(I); const o = new T.Mesh(g, m); o.frustumCulled = false; o.raycast = () => {};
  const A = Array.from({ length: nv }, (_, j) => [cos(j / nv * TAU), sin(j / nv * TAU), j / nv * TAU]); return { m: o, draw(L, r) { let k = 0; for (let i = 0; i <= nu; i++) { const c = L[i]; t.subVectors(L[min(nu, i + 1)], L[max(0, i - 1)]).normalize(); s.set(1, 0, 0).addScaledVector(t, -t.x).normalize(); u.crossVectors(t, s); for (const [x, y, a] of A) { const q = r(i, a); for (const e of ['x', 'y', 'z']) { const d = s[e] * x + u[e] * y; R[k] = d; P[k++] = c[e] + d * q; } } } p.needsUpdate = n.needsUpdate = true; } };
}
export const ridge = (x, w = .5) => pow(abs(cos(x * PI)), 1 / w), se = (c, e) => sign(c) * pow(abs(c), e), cap = u => sqrt(max(0, 1 - (1 - min(1, u)) ** 2));      // ridge: one soft rib at every whole number

// the foot: it stands on both lines and the road goes in underneath. A thick lip round the opening, pleats down the sides
const foot = (z0, len, W, H) => form(90, 72, (u, v) => {
  const z = z0 + u * len, e = min(cap(u / .07), cap((1 - u) / .12)), out = v < .5, a = (out ? v * 2 : 2 - v * 2) * PI, pl = out ? 1 + .022 * ridge(z / 3.3) - .05 * u : 1; let x = se(cos(a), out ? .72 : .5) * (out ? W * pl : EDGE), y = pow(sin(a), out ? .74 : .5) * (out ? H * pl : 14); if (out) x += sign(x) * 3.4 * exp(-y / 2.6);
  const mx = se(cos(a), .6) * (W + EDGE) / 2, my = pow(sin(a), .6) * (H + 14) / 2; return [lerp(mx, x, .25 + .75 * e), lerp(my, y, .25 + .75 * e) - 1.4, z - .10 * y * (1 - u)]; }, (u, v) => v < .5 ? .25 * sin(v * TAU) : 0);
const dark = (z, w, h) => { const s = new T.Shape(); for (let i = 0; i <= 24; i++) { const a = i / 24 * PI, x = se(cos(a), .55) * w, y = pow(sin(a), .55) * h - 1.4; i ? s.lineTo(x, y) : s.moveTo(x, y); } return new T.Mesh(new T.ShapeGeometry(s).translate(0, 0, z), new T.MeshBasicMaterial({ color: '#000000', side: T.DoubleSide, fog: false, toneMapped: false })); };      // where the road goes, nobody sees

const ear = (s, x, y, z) => form(24, 16, (u, v) => { const a = v * TAU, k = pow(1 - u, .62) * (1 + .25 * sin(u * PI)), h = s > 0 ? 8.4 : 7.7; return [s * (x + (s > 0 ? .5 : 1.3) * u) + cos(a) * 2.9 * k, y + u * h, z + sin(a) * 1.8 * k - 1.6 * u]; });

/* the sleeper: a shell wound like the road it lies on, two arms folded with the elbows up over its back, a head laid down on the rolled up road */
function sleeper(m, headed = true) {
  const g = new T.Group(), put = (geo, to = g) => { const o = new T.Mesh(geo, m); to.add(o); return o; }, turns = 2.35, K = .085, C = [22, 10.5];
  const shell = put(form(420, 48, (u, v) => { const ph = (u - 1) * turns * TAU, s = exp(K * ph), b = v * TAU, rib = 1 + .045 * ridge(ph / TAU * 34, .7) + .012 * sin(ph * 3.1 + 1), h = 11.4 * s * rib, w = 21.6 * pow(s, .8) * rib * (u > .97 ? cap((1 - u) / .03) * .4 + .6 : 1), rho = 17.2 * s, r = rho + se(cos(b), .86) * h, a = ph - 1.05; return [se(sin(b), .92) * w, C[0] + r * sin(-a + PI) , C[1] + r * cos(-a + PI) * -1]; }, u => .9 * smooth(.3, .8, u)));
  put(foot(-16.5, 60, 23.2, 17)); if (!headed) return { g, shell, arms: [-1, 1].map(s => {      // without a head it is a roller, and what was arms is the yoke that holds the drum
    const a = new T.Group(); a.position.set(s * 17.5, 22, -3); put(limb([[s * 1.5, -20, 2], [s * 4.6, -9, 3], [s * 6.8, 0, 9], [s * 7.2, 3.5, 21], [s * 6, 2, 36], [s * 4.2, -4, 52], [s * 2.6, -7, 64]], u => 2.5 - .7 * u + .20 * ridge(u * 26, .6), 130, 14), a); const hub = put(new T.CylinderGeometry(3.1, 3.9, 2.6, 28).rotateZ(-s * PI / 2), a); hub.position.set(s * 2.2, -7, 64); g.add(a); return a; }) };
  const neck = rope(60, 24, m); neck.pts = [V(0, 20, 30), V(0, 31, 42), V(0, 37, 54), V(0, 35, 64)]; neck.way = new T.CatmullRomCurve3(neck.pts); neck.line = Array.from({ length: 61 }, () => V()); g.add(neck.m);
  const head = new T.Group(); put(form(40, 32, (u, v) => { const a = v * TAU, k = pow(sin(PI * clamp(u * .97 + .015)), .55), z = -9 + u * 21; return [cos(a) * k * (10.4 - 2.6 * u), sin(a) * k * (sin(a) > 0 ? 6.6 : 4.2) - 2.2 * u, z]; }), head);
  const ears = [-1, 1].map(s => { const e = put(ear(s, 5.6, 3.2, -3).translate(-s * 5.6, -3.2, 3), head); e.position.set(s * 5.6, 3.2, -3); return e; }); head.position.set(0, 36, 66); head.rotation.order = 'YXZ'; g.add(head);
  const lids = [-1, 1].map(s => { const e = new T.Mesh(new T.PlaneGeometry(3.6, 2.5), new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, uniforms: { uO: val(0), uS: val(.1) }, vertexShader: 'varying vec2 p;void main(){p=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uO,uS;varying vec2 p;void main(){float h=(1.-p.x*p.x)*(p.y>0.?.40:.52)*uO,a=smoothstep(h,h*.72,abs(p.y))*step(.001,uO),r=length(p*vec2(1.,.8));vec3 c=mix(vec3(.95,.72,.36),vec3(.34,.13,.03),smoothstep(.05,.8,r))*(1.-.94*smoothstep(uS*1.25,uS*.8,abs(p.x)*(1.+p.y*p.y)));gl_FragColor=vec4(c*a*.5,1.);}' })); e.position.set(s * 4.5, 1.3, 9.9); e.rotation.set(-.18, s * .42, s * .20, 'YXZ'); e.renderOrder = 7; e.raycast = () => {}; head.add(e); return e; });      // only when it looks at you, a few seconds, do you see its eyes
  const arms = [-1, 1].map(s => { const a = new T.Group(), bone = u => lerp(3.1, 1.05, pow(u, .6)) * (1 + .55 * exp(-(((u - .37) / .05) ** 2))) + .22 * ridge(u * 22, .6); a.position.set(s * 17.5, 22, -3); put(limb([[0, 0, 0], [s * 5.4, 12, -3], [s * 8.4, 24, -1.5], [s * 7.6, 31, 4], [s * 6.4, 28, 13], [s * 6, 13, 37], [s * 2, 2.6, 56]], bone, 130, 14), a); for (let f = 0; f < 4; f++) put(limb([[s * 2, 2.6, 56], [s * (.5 - f * 2.1), 5.2 - f * .3, 61 + f], [s * (-1 - f * 2.4), 3.4, 68 + f]], u => lerp(.95, .28, u), 16, 8), a); g.add(a); return a; });
  const eyes = new T.Group(); for (const s of [-1, 1]) { const len = 260, c = new T.Mesh(new T.ConeGeometry(34, len, 32, 1, true).translate(0, -len / 2, 0), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, toneMapped: false, uniforms: { uO: val(0) }, vertexShader: `varying float h;varying vec3 n,e;void main(){h=-position.y/${len}.;vec4 p=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-p.xyz;gl_Position=projectionMatrix*p;}`, fragmentShader: 'uniform float uO;varying float h;varying vec3 n,e;void main(){float a=pow(abs(dot(normalize(n),normalize(e))),1.8)*pow(1.-h,1.5)*smoothstep(0.,.05,h)*uO;gl_FragColor=vec4(vec3(1.,.86,.62)*a,1.);}' })); c.rotation.x = -PI / 2; c.rotation.z = s * .05; c.position.set(s * 3.4, 0, 10); c.renderOrder = 6; eyes.add(c); } head.add(eyes);      // what its eyes throw on the roads. The eyes themselves you never see
  return { g, head, arms, neck, eyes, shell, ears, lids };
}
/* the press: one drum as high as a house and the small one in front of it. Nothing else. What it lets out are roads */
function press(m) {
  const R = 20.5, g = new T.Group(), big = new T.Mesh(new T.CylinderGeometry(R, R, 37, 120, 1).rotateZ(PI / 2), m), hubs = [-1, 1].map(s => { const h = new T.Mesh(new T.CylinderGeometry(4.2, 5, 1.6, 32).rotateZ(PI / 2), m); h.position.set(s * 19, R + .3, 7.4); g.add(h); return h; }); big.position.set(0, R + .3, 7.4); g.add(big); const f = fan(); g.add(f); if (look.green) g.add(new T.Mesh(foot(-15.6, 4.4, 20.4, 15.6), m)); return { g, arms: [], big, hubs, fan: f };
}
// the roads it has let out: they lie on the ground in front, side by side and further and further apart. Asleep there is only the beginning of them
const INKS = ['#a9603c', '#d99a52', '#93ad4c', '#cf5a3b', '#efe6d6', '#4c8a70', '#e0b040', '#a9603c', '#cf5a3b', '#93ad4c'];
function fan() {
  const P = [], A = [], I = [], C = [], c = new T.Color(); let o = 0; INKS.forEach((ink, k) => { const s = k % 2 ? 1 : -1, j = (k >> 1) + 1, n = 60; c.set(ink); for (let i = 0; i <= n; i++) { const u = i / n, d = 1150 * u * u, x = s * (j * 3.1 - 1 + d * (.10 + .24 * j + .035 * sin(j * 2.3))), w = lerp(1.4, 13, smooth(0, 300, d)); for (const e of [-1, 1]) { P.push(x + e * w, .10 + j * .012, 68 + d); A.push(e, d, w); C.push(c.r, c.g, c.b); } if (i < n) { I.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); o += 2; } else o += 2; } });
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('aA', new T.Float32BufferAttribute(A, 3)); g.setAttribute('aC', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, fog: false, toneMapped: false, uniforms: { ...share(), uOut: val(70) }, vertexShader: 'attribute vec3 aA,aC;varying vec3 vA,vC;void main(){vA=aA;vC=aC;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z-=.0003*gl_Position.w;}',
    fragmentShader: 'uniform float uOut,uT;uniform sampler2D uN;varying vec3 vA,vC;void main(){if(vA.y>uOut)discard;float x=vA.x*vA.z,e=fwidth(x)*.8,n=texture2D(uN,vec2(x*.03,vA.y*.006)).r,n2=texture2D(uN,vec2(x*.17,vA.y*.05)).g,far=smoothstep(820.,260.,vA.y);vec3 c=vC*.95*(.35+.9*n)*smoothstep(1.,.86,abs(vA.x)+(n2-.5)*.25)*smoothstep(.30,.42,abs(vA.x)+(n-.5)*.1)+vec3(.012);c+=vec3(1.,.84,.6)*(smoothstep(.22+e,.12,abs(abs(x)-vA.z+.3))*.5+smoothstep(.12+e,.06,abs(x))*step(.5,fract(vA.y*.05-uT*.25))*.35)*min(1.,.3/e);c*=far*(.6+.5*smoothstep(uOut-60.,uOut,vA.y));gl_FragColor=vec4(sqrt(c),1.);}' })); m.renderOrder = -6; return m;
}

/* the light behind it: brightest right at the edge, long uneven streamers, and one bead of real light when it wakes */
// Drawn twice: over the roads right after them, faintly, before anything that stands in front; and on the sky, where nothing else is
export function corona(L) {
  const [x, y, z, R, r0] = L.ring, S = R * (L.free ? 6 : 9), g = new T.Group(), all = []; for (const sky of [0, 1]) { const m = new T.Mesh(new T.PlaneGeometry(S, S), new T.ShaderMaterial({ depthTest: !!sky, transparent: !!sky, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, toneMapped: false, fog: false, uniforms: { ...share(), uO: val(L.glow * (sky ? 1 : .16)) }, vertexShader: 'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);' + (sky ? 'gl_Position.z=gl_Position.w*.999999;' : '') + '}',
    fragmentShader: `uniform float uT,uO,uBreath,uWake;uniform sampler2D uN;varying vec2 p;void main(){float r=length(p),a=atan(p.y,p.x),n=texture2D(uN,vec2(a*.318,uT*.0021)).r,n2=texture2D(uN,vec2(a*1.273+.3,.5-uT*.003)).r,R=${R.toFixed(1)};float d=${r0 ? `r>R?r-R:max(0.,${r0.toFixed(1)}-r)*1.5+3.` : 'r*.8'};float in0=step(r,R);float st=(1.-in0*${r0 ? '1.' : '0.'})*.35+(1.-in0*${r0 ? '1.' : '0.'})*1.5*smoothstep(.30,.75,n)*(.6+.8*n2);
      float k=${r0 ? '.8*exp(-d/1.1)+.20*exp(-d/(6.+5.*n))' : '.55*exp(-d*d/(R*R*.5))'}+.13*st*exp(-d/(R*(.55+.5*n)));vec3 c=mix(vec3(1.,.90,.74),vec3(.52,.62,.80),smoothstep(0.,R*1.2,d))*k;vec2 q=(p-R*vec2(${L.bead[0].toFixed(3)},${L.bead[1].toFixed(3)}))*${(47 / R).toFixed(3)};float bead=exp(-dot(q,q)/9.)*2.+.5*exp(-length(q)/9.);c+=vec3(1.,.95,.86)*bead*uO;
      c*=uO*(.80+.20*uBreath)*smoothstep(${(S / 2).toFixed(0)}.,${(S * .22).toFixed(0)}.,r)*smoothstep(-2.,${r0 ? '26.' : '14.'},p.y+${y.toFixed(1)});gl_FragColor=vec4(sqrt(c+1e-6)*smoothstep(0.,.02,max(c.r,c.b)),1.);}` })); all.push([m, L.glow * (sky ? 1 : .16)]); m.position.set(x, y, z); m.renderOrder = sky ? -8 : -5; m.raycast = () => {}; g.add(m); } g.userData.set = k => { for (const [m, o] of all) m.material.uniforms.uO.value = o * k; }; return g;
}

/* the long body: ribs over the road, small and thin at the far end, a house high where the shell begins. One spine and two sinews hold them together, all the way from the tip of the tail. n: 0 the first rib, 1 the last, below 0 the tail. mods/beyond.js moves it */
export const tall = n => n < 0 ? 9 * pow(1 + n, 1.3) + .2 : lerp(9, 37, pow(n, 1.25)), thick = n => n < 0 ? .55 * pow(1 + n, .7) + .1 : lerp(.55, 1.75, n);
export const hoop = (n, a, o) => { const H = tall(n), W = n < 0 ? 21.5 * pow(1 + n, 1.6) : lerp(21.5, 25, n); return o.set(se(cos(a), .8) * W * (1 + .06 * sin(a * 2)), pow(max(0, sin(a)), .8) * H - (sin(a) < 0 ? 1.5 : 0), sin(a) * H * -.16); };
export function rib(n, j) {
  const g = new T.Group(), H = tall(n), th = thick(n), lean = (hash(j, 3) - .5) * .08, p = V(); g.add(new T.Mesh(limb(Array.from({ length: 11 }, (_, i) => { const a = lerp(-.05, 1.05, i / 10) * PI; hoop(n, a, p); p.z += cos(a) * H * lean; return p.toArray(); }), u => th * (.45 + .75 * sin(u * PI) + .5 * exp(-(((u - .5) / .05) ** 2))) + .1 * ridge(u * 26), 80, 10), skin(look.n))); return g;
}
export const cord = (nu, nv) => rope(nu, nv, skin(look.n));

/* ---------- all of it ---------- */
const IRON = '#23262a', DARKC = '#17191c', matte = k => { const m = k.mesh('matte'), c = m.material = m.material.clone(); c.fog = false; return m; };
export function machineModel() {
  const g = new T.Group(), rig = { root: g, phase: 0, was: 0 }, k = kit(); k.box(6, 1.6, 5, DARKC, 0, .8, -21.5); for (let i = 0; i < 4; i++) k.box(3, .4 * (i + 1), .55, i % 2 ? IRON : DARKC, 0, .2 * (i + 1), -26.05 + i * .55); for (const s of [-1, 1]) k.tube([[s * 2.8, 1.6, -23.8], [s * 2.8, 2.6, -23.8], [s * 2.8, 2.6, -19.2]], .045, IRON, 10, 6); k.tube([[2.6, 1.6, -19.3], [2.5, 7.4, -19], [1.6, 9, -19.4], [.2, 8.7, -20.2], [0, 8.2, -20.2]], .07, DARKC, 24, 6); g.add(matte(k));      // steps, two rails, and a bent pole for the lamp
  const canopy = new T.Group(); g.add(canopy);
  const lift = new T.Group(); g.add(lift); { const p = kit(); p.box(1.9, .12, 2.6, DARKC, 0, 1.62, -20.6); for (const x of [-.9, .9]) p.tube([[x, 1.7, -21.8], [x, 2.35, -21.8], [x, 2.35, -19.6]], .03, IRON, 10, 6); p.cyl(.2, .34, 60, DARKC, 0, -28.4, -20.6, 0, 0, 0, 12); for (let i = 0; i < 20; i++) p.cyl(.42, .42, .22, IRON, 0, .5 - i * 3, -20.6, 0, 0, 0, 12); lift.add(matte(p)); }      // seat, desk, horn and mirror ride up a mast when it wakes
  seat(lift); Object.assign(rig, { lift, canopy }, lift.userData.parts);
  const drum = new T.Group(), roll = new T.Mesh(new T.CylinderGeometry(14.6, 14.6, 35.4, 72).rotateZ(PI / 2), skin(0)), d = kit(); for (let i = 0; i < 27; i++) d.box(.32, .05, 1.7, '#57524a', 0, cos(i / 27 * TAU) * 14.62, sin(i / 27 * TAU) * 14.62, i / 27 * TAU, 0, 0); drum.add(roll, matte(d)); drum.position.set(0, ...DRUM); g.add(drum); rig.drum = drum;      // the road, rolled up, at its front
  const warm = halo('#f0a45c', 4.2, .5); warm.position.set(...LAMP); g.add(warm); rig.warm = warm; const bulb = kit(); bulb.cyl(.10, .40, .34, '#1c1b1a', 0, 8.02, -20.2).ball(.15, '#f3c088', 0, 7.76, -20.2); g.add(bulb.mesh('glow', false));
  const worn = new T.Group(); g.add(worn); rig.wear = () => {
    const n = look.n, L = LOOKS[n], m = skin(n); worn.traverse(o => { if (o.isMesh) o.geometry.dispose(); }); worn.clear(); const b = rig.body = L.body === 'press' ? press(m) : sleeper(m, L.body === 'sleeper'); worn.add(b.g); roll.material = m; rig.ring = L.close ? closed(L) : null; if (rig.ring) worn.add(rig.ring);
    const mouth = dark(-13.6, 18.6, 15), low = L.body === 'press' && !look.green; if (L.hole) mouth.material = m; if (!low) worn.add(mouth); rig.green = look.green ? makeGreen(dark(-13.75, 18.6, 15).geometry) : null; if (rig.green) worn.add(rig.green);
    rig.fog = Array.from({ length: L.fog ? 22 : 0 }, (_, i) => { const m = new T.Sprite(new T.SpriteMaterial({ map: softTex(), color: '#56616c', transparent: true, opacity: 0, depthWrite: false, fog: false })); m.raycast = () => {}; m.userData = { i, k: L.fog }; m.renderOrder = 4; worn.add(m); return m; });
    worn.traverse(o => { o.frustumCulled = false; }); rig.look = n; rig.lit = look.green; }; rig.wear();
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = false; }); g.userData = { rig }; return g;
}

/* ---------- it breathes. Slowly, a long time in and a longer time out; faster once somebody sits ---------- */
export const BREATH = 9.5, LOOKS_AT = { to: [12.5, 19], back: [25.5, 32] };      // seconds since it woke: the head comes round, and goes back
export const run = (rig, clock, t, dt) => {
  if (rig.look !== look.n || rig.lit !== look.green) rig.wear(); const w = smooth(0, 12, t), b = rig.body, L = LOOKS[rig.look], was = rig.phase; rig.phase = (rig.phase + dt * (1 + w * .8) / BREATH) % 1; const p = rig.phase, air = p < .38 ? smooth(0, .38, p) : 1 - smooth(.42, .95, p), out = was < .42 && p >= .42;
  rig.air = air; now.uBreath.value = air; now.uWake.value = smooth(8, 24, t); rig.root.updateWorldMatrix(true, false); now.uSun.value.set(...L.sun).applyMatrix4(rig.root.matrixWorld); now.uLampAt.value.set(...LAMP).applyMatrix4(rig.root.matrixWorld); inside(rig, clock, t);
  const up = smooth(9, 19, t), twitch = (i, s) => pow(max(0, sin(clock * .31 + i * 2.1)), 40) * sin(clock * 11) * .02 * s; b.arms.forEach((a, i) => { a.rotation.z = (i ? 1 : -1) * (-.012 * air - .05 * up) + twitch(i, 1); a.rotation.x = -.008 * air; });
  if (b.eyes) {
    /* awake it turns its head, looks at whoever sits up there for some seconds, tilts it, and turns back to the road. The neck follows the head, never the other way round */
    const see = smooth(...LOOKS_AT.to, t) * (1 - smooth(...LOOKS_AT.back, t)), sw = sin(PI * see), live = lerp(.45, 1, w), ix = (.9 * sin(clock * .13) + .45 * sin(clock * .31 + 1)) * live, hx = lerp(ix, 8, see) + 14 * sw, hy = lerp(36 + air * .7 + up * 15 + .35 * sin(clock * .19) * live, 62 + air * .6, see) + 4 * sw, hz = lerp(66, 37, see) + .5 * sin(clock * .17) * live, H = b.head;
    const sx = -hx, sy = M2.seat[1] + .7 + rig.lift.position.y - hy, sz = M2.seat[2] - hz, aim = (Math.atan2(sx, sz) + TAU) % TAU, yaw = lerp(.16 * up * sin(clock * .23) + .035 * sin(clock * .11), aim, clamp(see * 1.06)), pitch = lerp(-.05 * air - .12 * up, -Math.atan2(sy, Math.hypot(sx, sz)), see), tilt = see * .07 * smooth(LOOKS_AT.to[1] + .8, LOOKS_AT.to[1] + 3, t);
    H.position.set(hx, hy, hz); H.rotation.set(pitch, yaw, tilt + (.03 * sin(clock * .21) * live - .10 * sw)); const fx = sin(yaw), fz = cos(yaw), [, p1, p2, p3] = b.neck.pts; p1.set(ix * .3 + see + 5 * sw, lerp(31 + 6 * up, 44, see) + 3 * sw, lerp(42, 53, see)); p2.set(hx - fx * 12, hy + 1, hz - fz * 12); p3.set(hx - fx * 2.5, hy - 1, hz - fz * 2.5); b.neck.line.forEach((o, i) => b.neck.way.getPoint(i / 60, o)); b.neck.draw(b.neck.line, (i, a) => (9.5 - 3.4 * i / 60 + .35 * ridge(i / 60 * 9 - clock * .02)) * (1 - .2 * abs(sin(a))));
    b.shell.rotation.set(0, .014 * sin(clock * .165), .012 * sin(clock * .127 + 1)); b.arms.forEach((a, i) => { a.rotation.x += .010 * sin(clock * .21 + i * 1.9); a.rotation.y = .008 * sin(clock * .16 + i * 2.6); }); b.ears.forEach((e, i) => { e.rotation.x = -1.25 * see + .05 * sin(clock * .27 + i); e.rotation.z = (i ? -1 : 1) * (.45 * see + .22 * (1 - see) * pow(max(0, sin(clock * .43 + i * 1.7)), 60)); e.scale.y = 1 - .45 * see; });
    const blink = 1 - exp(-(((t - LOOKS_AT.to[1] - 4.1) / .16) ** 2)), open = smooth(LOOKS_AT.to[1] - 2.6, LOOKS_AT.to[1] + .6, t) * (1 - smooth(LOOKS_AT.back[0] + 1, LOOKS_AT.back[0] + 3, t)) * blink; b.lids.forEach(e => { e.visible = open > .01; e.material.uniforms.uO.value = open; e.material.uniforms.uS.value = lerp(.30, .10, smooth(LOOKS_AT.to[1] - 1, LOOKS_AT.to[1] + 2.5, t)); });
    const lit = .34 * smooth(LOOKS_AT.back[0] + 3, LOOKS_AT.back[1] + 2, t); b.eyes.visible = L.eyes && lit > .001; if (b.eyes.visible) b.eyes.children.forEach(c => { c.material.uniforms.uO.value = lit; });
  } else if (b.big) { const v = dt * (.022 + .16 * smooth(5, 16, t)); b.big.rotation.x -= v; b.hubs.forEach(h => { h.rotation.x -= v; }); rig.drum.rotation.x += dt * .04; b.fan.material.uniforms.uOut.value = 62 + 1150 * smooth(7, 30, t); }
  else { b.shell.rotation.set(0, .014 * sin(clock * .165), .012 * sin(clock * .127 + 1)); b.arms.forEach((a, i) => { a.rotation.x += .002 * sin(clock * .21 + i * 1.9); }); }
  if (rig.ring) rig.ring.userData.run(smooth(18, 31, t), smooth(29.5, 35, t));
  for (const m of rig.fog) { const i = m.userData.i, a = (clock * .006 + hash(i, 1)) % 1, s = i % 2 ? 1 : -1, x = s * lerp(30, 74, hash(i, 2)) + (a - .5) * 34, z = -34 + hash(i, 4) * 66; m.position.set(x, 1.5 + 3.2 * hash(i, 5), z); m.scale.set(46 + 30 * hash(i, 6), 9 + 8 * hash(i, 7), 1); m.material.opacity = sin(a * PI) * .30 * m.userData.k * (.8 + .2 * air); } return out;
};

/* ---------- what goes on inside: the picture in its mouth, and the other driver, who comes when it wakes, goes by underneath you, and is behind you from then on ---------- */
export const PASS = 8.7; const eye = V(); function inside(rig, clock, t) {
  const W = rig.root.matrixWorld, L = LOOKS[rig.look]; if (rig.green) rig.green.userData.run(eye.copy(rig.eye || eye.set(0, 3, -30)), t, clock, -13.75, L.car); if (!L.car) { rig.car = null; return; }
  const z = t > 0 ? lerp(640, -34, clamp(t / PASS) ** 1.25) : 640 + 60 * sin(clock * .05), x = (2.2 * sin(z * .013) + 1.6) * smooth(-20, 90, z); now.uCar.value.set(x, .75, z).applyMatrix4(W); now.uCarK.value = 1 - smooth(PASS, PASS + 1.4, t); rig.car = { p: now.uCar.value, k: now.uCarK.value }; now.uFloor.value = rig.root.position.y; now.uMidst.value.setFromMatrixPosition(W); const e = W.elements, h = Math.hypot(e[8], e[10]); now.uFace.value.set(e[8] / h, e[10] / h);
}

/* ---------- the seat, and what holds you in it ---------- */
function seat(lift) {
  // the seat: somebody's. A blanket, a dent, a cup ring on the desk
  const q = kit(); q.box(.62, .16, .6, '#8a4a34', 0, 2.06, -21.2); q.box(.62, .5, .14, '#8a4a34', 0, 2.33, -21.5, -.12); q.box(.5, .05, .46, '#a8634a', 0, 2.15, -21.17); q.box(.64, .07, .22, '#c8b48c', 0, 2.57, -21.55, -.12); q.cyl(.05, .09, .46, '#3a3a40', 0, 1.8, -21.2); q.box(.30, 1.1, .3, '#3b3934', 0, 2.12, -19.9); for (const s of [-1, 1]) q.box(.035, 1.1, .34, '#4c4437', s * .16, 2.12, -19.9); for (const [y, r] of [[2.5, .062], [2.34, .062]]) q.cyl(r, r, .03, '#5f5b50', 0, y, -20.06, PI / 2, 0, 0, 18).cyl(r * .8, r * .8, .034, '#b9ae92', 0, y, -20.062, PI / 2, 0, 0, 18).box(.006, r * .7, .006, '#2a2420', .012, y + .012, -20.082, 0, 0, -.7); q.tube([[.1, 2.02, -20.06], [.14, 1.9, -20.12], [.1, 1.7, -20.1]], .014, '#1d1c1b', 8, 6); q.box(.96, .05, .56, '#5e4f40', 0, 2.72, -19.95, .25).box(.98, .058, .02, '#45403a', 0, 2.79, -20.225, .25); lift.add(q.mesh('matte'));
  const horn = kit(); horn.cyl(.13, .15, .07, '#c4622b', 0, 0, 0); horn.cyl(.09, .09, .05, '#e9dfc8', 0, .05, 0); const hm = horn.mesh('paint'); hm.position.set(0, 2.80, -20.0); hm.rotation.x = -.25; hm.userData.zone = 'horn'; lift.add(hm);
  /* what holds you: two rests with a cuff each, a strap over the lap, and the glasses, that swing over your head from behind the seat. All of it hangs open until somebody sits down */
  const steel = p => p.mesh('metal'), rest = kit(); for (const s of [-1, 1]) { rest.box(.17, .035, .62, '#2b2a28', s * M2.rest[0], M2.rest[1] - .046, -20.8); rest.box(.13, .012, .5, '#7d5a44', s * M2.rest[0], M2.rest[1] - .026, -20.78); rest.box(.05, .5, .05, '#33322f', s * M2.rest[0], M2.rest[1] - .3, -20.95); rest.box(.05, .5, .05, '#33322f', s * M2.rest[0], M2.rest[1] - .3, -20.55); } lift.add(rest.mesh('matte'));
  const cuffs = [-1, 1].map(s => {
    const c = new T.Group(), low = kit(), up = kit(), half = new T.LatheGeometry([[.0335, -.0125], [.040, -.0125], [.0412, -.009], [.0412, .009], [.040, .0125], [.0335, .0125], [.0335, -.0125]].map(p => new T.Vector2(...p)), 18, 0, PI).rotateX(PI / 2);
    low.add(half.clone(), '#77756f', 0, 0, 0, 0, 0, -PI / 2); low.cyl(.0065, .0065, .03, '#4a4038', s * .043, 0, 0, PI / 2, 0, 0, 10); low.box(.014, .02, .02, '#4a4038', -s * .045, -.006, 0); c.add(steel(low)); const jaw = new T.Group(); up.add(half, '#8d8a82', -s * .043, 0, 0, 0, 0, PI / 2); up.box(.013, .016, .018, '#45423b', -s * .088, .007, 0); up.box(.008, .012, .012, '#c4622b', -s * .0935, .008, 0); jaw.add(steel(up)); jaw.position.x = s * .043; c.add(jaw); c.position.set(s * M2.rest[0], M2.rest[1], M2.rest[2]); jaw.rotation.z = -s * 2.1; lift.add(c); return { c, jaw, s }; });
  const lap = new T.Group(); { const b = kit(), m = kit(), pts = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * 2 - 1; pts.push([a * .33, .13 - a * a * .13 - (abs(a) > .9 ? .03 : 0), .04 - a * a * .14]); } for (let i = 0; i < 12; i++) { const [x0, y0, z0] = pts[i], [x1, y1, z1] = pts[i + 1]; b.box(Math.hypot(x1 - x0, y1 - y0) + .006, .006, .055, i % 2 ? '#2b2a28' : '#312f2c', (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0, -Math.atan2(z1 - z0, x1 - x0), Math.atan2(y1 - y0, x1 - x0)); } m.box(.085, .02, .07, '#8d8a82', 0, .136, .04).box(.03, .008, .03, '#c4622b', 0, .149, .04); lap.add(b.mesh('matte'), steel(m)); lap.position.set(0, 2.22, -20.98); lap.visible = false; lift.add(lap); }
  const visor = new T.Group(), lens = new T.ShaderMaterial({ toneMapped: false, fog: false, uniforms: { uO: val(0), uMeet: val(0), uT: B.uT }, vertexShader: 'varying vec2 vU;void main(){vU=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform float uO,uT,uMeet;varying vec2 vU;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}
      void main(){vec2 p=vU*2.;float r=length(p);p*=1.+.18*r*r;float y=p.y+.04,s=1./max(.02,-y),z=s*.55+uT*3.2;vec3 sky=mix(vec3(.93,.80,.58),vec3(.42,.55,.56),smoothstep(0.,.75,y)),sand=vec3(.70,.53,.31)*(.9+.16*h(floor(vec2(p.x*s*3.,z*2.))));float w=abs(p.x)*s;
      vec3 c=y>0.?mix(sky,vec3(.62,.46,.29),smoothstep(.012,.0,y-.05*max(0.,sin(p.x*3.+1.7))-.02*sin(p.x*7.))):mix(mix(sand,vec3(.25,.235,.22),smoothstep(.62,.58,w)),vec3(.80,.74,.60),smoothstep(.035,.02,w)*step(.45,fract(z*.35)));c=mix(c,vec3(.93,.80,.58),smoothstep(.16,.0,abs(y))*.5);
      if(uMeet>0.){float z0=pow(1.-uMeet,1.6)+.012,k=.02/z0;vec2 q=vec2(p.x-.10/z0*.12,p.y+.04+.030/z0*.35);for(int i=-1;i<2;i+=2){float l=length(q-vec2(float(i)*k*.75,0.));c+=vec3(1.,.93,.76)*(1.4*smoothstep(k*.42,k*.18,l)+.55*exp(-l*l/(k*k*1.6)));}c+=vec3(1.,.95,.84)*2.6*smoothstep(.80,1.,uMeet);}      // and somebody comes the other way
      float fl=.93+.07*sin(uT*91.)*sin(uT*37.);c*=uO*fl*smoothstep(1.,.80,r)*(.92+.08*step(.5,fract(vU.y*90.)));gl_FragColor=vec4(sqrt(c)+vec3(.012,.012,.014),1.);}` });
  { const p = kit(), m = kit(), D = '#1b1c20', F = '#2a2826'; p.box(.216, .012, .085, D, 0, .062, .112).box(.216, .012, .085, D, 0, -.062, .112).box(.012, .13, .085, D, .106, 0, .112).box(.012, .13, .085, D, -.106, 0, .112).box(.226, .14, .035, '#3a3c44', 0, 0, .17).box(.012, .118, .06, F, 0, 0, .122).box(.20, .118, .004, '#0c0c0e', 0, 0, .150);
    p.box(.23, .022, .022, F, 0, .066, .068).box(.23, .022, .022, F, 0, -.066, .068).box(.022, .13, .022, F, .111, 0, .068).box(.022, .13, .022, F, -.111, 0, .068); for (const s of [-1, 1]) { m.torus(.0445, .004, '#77756f', s * .052, 0, .143, 0, 0, 0, 30); m.box(.012, .03, .40, '#8d8a82', s * .128, .04, -.03).cyl(.026, .026, .03, '#4a4038', s * .14, .06, -.22, 0, 0, PI / 2, 14); } m.box(.10, .02, .012, '#c4622b', 0, .045, .19); p.tube([[.06, .07, .15], [.10, .17, .02], [.09, .16, -.2], [.12, .06, -.30]], .009, '#17181d', 14, 6);
    visor.add(p.mesh('matte'), steel(m)); for (const s of [-1, 1]) { const l = new T.Mesh(new T.CircleGeometry(.0425, 36), lens); l.position.set(s * .052, 0, .1435); l.rotation.y = PI; visor.add(l); } }
  const swing = new T.Group(); visor.position.set(0, -.06, .22); swing.add(visor); swing.position.set(M2.seat[0], M2.seat[1] + .06, M2.seat[2] - .22); swing.rotation.x = -2.5; lift.add(swing); { const p = kit(); for (const s of [-1, 1]) p.box(.04, .95, .04, '#33322f', s * .165, 2.55, M2.seat[2] - .24); p.box(.37, .04, .04, '#33322f', 0, 2.45, M2.seat[2] - .24); lift.add(p.mesh('matte')); }
  const palm = palmDecal(); palm.material.opacity = .9; palm.position.set(...M2.hand); palm.rotation.set(-PI / 2 - .25, 0, PI + .3); lift.add(palm);
  // the mirror. Two small lamps in it, sometimes
  const mir = new T.Mesh(new T.CircleGeometry(.19, 32), new T.ShaderMaterial({ side: T.DoubleSide, toneMapped: false, uniforms: { uO: val(0), uT: B.uT }, vertexShader: 'varying vec2 vU;void main(){vU=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uO,uT;varying vec2 vU;void main(){vec2 p=vU+vec2(.02*sin(uT*.7),0.);vec3 c=mix(vec3(.03,.035,.05),vec3(.10,.08,.07),smoothstep(.12,-.1,p.y));float s=.016+.07*uO;for(int i=-1;i<2;i+=2){float d=length(p-vec2(float(i)*s*1.3,-.04));c+=vec3(1.,.88,.62)*uO*(smoothstep(s*.5,s*.25,d)+.5*exp(-d*d/(s*s*5.)));}c*=smoothstep(.5,.46,length(vU));gl_FragColor=vec4(sqrt(c),1.);}' })); mir.position.set(-.62, 3.05, -20.1); mir.rotation.y = PI + .35; lift.add(mir); const mk = kit(); mk.torus(.19, .018, '#8d8a82', -.62, 3.05, -20.09, 0, .35); mk.cyl(.015, .015, .5, '#8d8a82', -.55, 2.82, -20.02, 0, 0, .3); lift.add(mk.mesh('metal'));
  { const p = kit(), b = kit(); p.tube([[-.38, 2.72, -19.86], [-.39, 3.0, -19.84], [-.36, 3.09, -19.92], [-.32, 3.08, -19.99]], .009, '#2c2a27', 14, 6).cyl(.02, .05, .06, '#33312c', -.31, 3.05, -20.01, .5, 0, 0, 14); b.ball(.022, '#f3b878', -.31, 3.022, -20.02); lift.add(p.mesh('matte'), b.mesh('glow', false)); const l = halo('#f0a860', .34, .5); l.position.set(-.31, 3.02, -20.03); lift.add(l); }      // somebody left the reading lamp on
  lift.userData.parts = { horn: hm, mirror: mir, palm, cuffs, lap, swing, lens };
}
