// Calmer edges, chosen in the menu (Settings, Edge smoothing). Works on the finished picture, before look.js grades it. Imports nothing of the game.
//   1 FXAA   one cheap look at the neighbours, softens a little of everything
//   2 SMAA   finds the shape of an edge and smooths only that
//   3 TAA    every picture is drawn a fraction of a pixel beside the last one and mixed into it: what flickers from picture to picture comes to rest
// For the third one has to know where each spot was a picture ago. Three answers: the land stands still, a car takes everything inside its box along, and what is close to the eye on foot goes with the nearer hand, or with the thing in it (mods/steady.js says how each of them has moved, seen from the eye). Hands that only went with the eye shook for a second after every run and jump.
// Whatever fits none of them (grass in the wind, zombies) is held in check by the colours around it, so it may blur for a moment but leaves no trail.
// Rain and snow are somewhere else in every picture and would be taken for flicker: they lower the alpha of the picture where they fall (makeFall in art/nature.js), and there the new picture counts alone.
import * as T from 'three';
import { FXAAShader } from 'three/addons/shaders/FXAAShader.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
export const SMOOTH = ['Off', 'FXAA', 'SMAA', 'TAA'], CARS = 4;
const VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', flat = { depthTest: false, depthWrite: false, toneMapped: false };
const target = (w, h, type = T.UnsignedByteType) => new T.WebGLRenderTarget(w, h, { type, depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter });
const scene = new T.Scene(), eye = new T.Camera(); let quad = null; const pass = (r, m, to) => { if (!quad) { quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quad.frustumCulled = false; scene.add(quad); } quad.material = m; r.setRenderTarget(to); r.render(scene, eye); };

/* ---------- one picture is enough ---------- */
let out = null, fx = null, sm = null;
export function smooth(r, rt, how) {
  if (!out || out.width !== rt.width || out.height !== rt.height) { out?.dispose(); out = target(rt.width, rt.height); sm?.setSize(rt.width, rt.height); }
  if (how === 1) { fx ||= new T.ShaderMaterial({ ...flat, uniforms: { tDiffuse: { value: null }, resolution: { value: new T.Vector2() } }, vertexShader: VS, fragmentShader: FXAAShader.fragmentShader }); fx.uniforms.tDiffuse.value = rt.texture; fx.uniforms.resolution.value.set(1 / rt.width, 1 / rt.height); pass(r, fx, out); }
  else { if (!sm) { sm = new SMAAPass(); sm.setSize(rt.width, rt.height); } sm.render(r, out, rt); }
  return out.texture;
}

/* ---------- many pictures ---------- */
const halton = (i, b) => { let f = 1, r = 0; while (i) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }, SPOTS = Array.from({ length: 8 }, (_, i) => [halton(i + 1, 2) - .5, halton(i + 1, 3) - .5]);
const TAAF = `uniform sampler2D tN,tH,tD;uniform vec2 uPx;uniform float uNear,uFar,uTan,uAsp,uNew,uHand;uniform mat4 uMine[2];uniform vec3 uGrip[2];uniform mat4 uWas,uProj,uCar[${CARS}],uIn[${CARS}];uniform vec3 uHalf[${CARS}],uMid[${CARS}];varying vec2 vUv;
  float zz(vec2 u){float d=textureLod(tD,u,0.).r;return uNear*uFar/(uFar-d*(uFar-uNear));}
  vec3 yc(vec3 c){return vec3(dot(c,vec3(.25,.5,.25)),dot(c,vec3(.5,0.,-.5)),dot(c,vec3(-.25,.5,-.25)));}vec3 rgb(vec3 c){float t=c.x-c.z;return vec3(t+c.y,c.x+c.z,t-c.y);}
  vec3 old(vec2 u){vec2 s=1./uPx,p=u*s,a=floor(p-.5)+.5,f=p-a,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w12=w1+w2,m=(a+w2/w12)*uPx,l=(a-1.)*uPx,h=(a+2.)*uPx;      // sharp also between two pixels, or the picture gets softer with every step
    vec4 c=vec4(textureLod(tH,vec2(m.x,l.y),0.).rgb,1.)*(w12.x*w0.y)+vec4(textureLod(tH,vec2(l.x,m.y),0.).rgb,1.)*(w0.x*w12.y)+vec4(textureLod(tH,m,0.).rgb,1.)*(w12.x*w12.y)+vec4(textureLod(tH,vec2(h.x,m.y),0.).rgb,1.)*(w3.x*w12.y)+vec4(textureLod(tH,vec2(m.x,h.y),0.).rgb,1.)*(w12.x*w3.y);return max(c.rgb/c.a,0.);}
  void main(){vec4 c4=textureLod(tN,vUv,0.);vec3 c=c4.rgb;if(uNew>.5){gl_FragColor=vec4(c,1.);return;}
    vec3 y=yc(c),m=y,q=y*y;for(int i=0;i<9;i++)if(i!=4){vec3 k=yc(textureLod(tN,vUv+vec2(float(i%3)-1.,float(i/3)-1.)*uPx,0.).rgb);m+=k;q+=k*k;}m/=9.;vec3 s=sqrt(max(q/9.-m*m,0.));
    vec2 at=vUv;float z=zz(vUv);for(int i=0;i<4;i++){vec2 u=vUv+vec2(i<2?-1.:1.,i%2==0?-1.:1.)*uPx;float d=zz(u);if(d<z){z=d;at=u;}}      // the nearest thing around leads: the smooth edge of a pole belongs to the pole
    vec4 p=vec4((at*2.-1.)*vec2(uTan*uAsp,uTan)*z,-z,1.),w=uWas*p;if(z<uHand){vec3 r=p.xyz-uGrip[0],l=p.xyz-uGrip[1];w=(dot(l,l)<dot(r,r)?uMine[1]:uMine[0])*p;}else for(int i=0;i<${CARS};i++){vec3 b=abs((uIn[i]*p).xyz-uMid[i])-uHalf[i];if(max(b.x,max(b.y,b.z))<0.){w=uCar[i]*p;break;}}
    vec4 k=uProj*w;vec2 u=k.xy/k.w*.5+.5+(vUv-at);if(k.w<=0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.){gl_FragColor=vec4(c,1.);return;}
    vec3 h=yc(old(u)),e=s*1.25+.002,d=h-m;vec3 r=abs(d)/e;float o=max(r.x,max(r.y,r.z));if(o>1.)h=m+d/o;
    float a=.09,l1=1./(1.+y.x),l0=1./(1.+h.x);a=a*l1/(a*l1+(1.-a)*l0);a=max(a,smoothstep(.05,.2,1.-c4.a));gl_FragColor=vec4(max(rgb(mix(h,y,a)),0.),1.);}`;
let hist = null, turn = 0, n = 0, taa = null, fresh = true, last = 0; const was = { V: new T.Matrix4(), P: new T.Matrix4(), at: new T.Vector3(), cam: null, scene: null, cars: new Map() }, P0 = new T.Matrix4(), I0 = new T.Matrix4(), P1 = new T.Matrix4(), m1 = new T.Matrix4(), v1 = new T.Vector3(), v2 = new T.Vector3();
export const forget = () => { fresh = true; was.cars.clear(); };
// a fraction of a pixel to the side, only for as long as the picture is drawn
export function lean(camera, w, h) { P0.copy(camera.projectionMatrix); I0.copy(camera.projectionMatrixInverse); const [x, y] = SPOTS[n++ % SPOTS.length], e = camera.projectionMatrix.elements; e[8] += 2 * x / w; e[9] += 2 * y / h; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert(); }
export function upright(camera) { camera.projectionMatrix.copy(P0); camera.projectionMatrixInverse.copy(I0); }
// now: the new picture, depth: how far everything in it is, o: { origin, scene, hand, cars: [{ m, mid, half }] }
export function settle(r, now, depth, camera, o) {
  const w = now.width, h = now.height; if (!hist || hist[0].width !== w || hist[0].height !== h) { hist?.forEach(t => t.dispose()); hist = [0, 1].map(() => target(w, h, T.HalfFloatType)); fresh = true; }
  if (!taa) { const f = (n, C) => Array.from({ length: n }, () => new C()); taa = new T.ShaderMaterial({ ...flat, vertexShader: VS, fragmentShader: TAAF, uniforms: { tN: { value: null }, tH: { value: null }, tD: { value: null }, uPx: { value: new T.Vector2() }, uNear: { value: 1 }, uFar: { value: 1 }, uTan: { value: 1 }, uAsp: { value: 1 }, uNew: { value: 1 }, uHand: { value: 0 }, uMine: { value: f(2, T.Matrix4) }, uGrip: { value: f(2, T.Vector3) }, uWas: { value: new T.Matrix4() }, uProj: { value: new T.Matrix4() }, uCar: { value: f(CARS, T.Matrix4) }, uIn: { value: f(CARS, T.Matrix4) }, uHalf: { value: f(CARS, T.Vector3) }, uMid: { value: f(CARS, T.Vector3) } } }); }
  const u = taa.uniforms, C = camera.matrixWorld, t = performance.now(), og = o.origin || v2.set(0, 0, 0), ox = og.x - (og.turn || 0), dx = ox - was.at.x, dz = og.z - was.at.z; v1.setFromMatrixPosition(C);      // the world may have slid back since
  m1.makeTranslation(dx, 0, dz).multiply(C).premultiply(was.V); const jump = Math.hypot(m1.elements[12], m1.elements[13], m1.elements[14]); if (was.cam !== camera || was.scene !== o.scene || jump > 25 || t - last > 400) forget(); last = t;
  u.tN.value = now.texture; u.tH.value = hist[turn].texture; u.tD.value = depth; u.uPx.value.set(1 / w, 1 / h); u.uNear.value = camera.near; u.uFar.value = camera.far; u.uTan.value = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); u.uAsp.value = camera.aspect; u.uNew.value = fresh ? 1 : 0; u.uHand.value = o.hand || 0; for (let j = 0; j < 2; j++) { const h = o.mine?.[j]; if (h) { u.uMine.value[j].copy(h.back); u.uGrip.value[j].copy(h.at); } else { u.uMine.value[j].identity(); u.uGrip.value[j].set(0, 0, 0); } } u.uWas.value.copy(m1); u.uProj.value.copy(was.P);
  const seen = new Map(); let i = 0; for (const c of o.cars || []) { if (i >= CARS) break; const old = was.cars.get(c.m) || null, inv = u.uIn.value[i].copy(c.m).invert().multiply(C); seen.set(c.m, c.m.clone()); if (!old) continue; u.uCar.value[i].copy(was.V).multiply(old).multiply(inv); u.uHalf.value[i].copy(c.half); u.uMid.value[i].copy(c.mid); i++; } for (; i < CARS; i++) u.uHalf.value[i].set(-1, -1, -1);
  turn = 1 - turn; pass(r, taa, hist[turn]); was.V.copy(C).invert(); was.P.copy(camera.projectionMatrix); was.at.set(ox, 0, og.z); was.cam = camera; was.scene = o.scene; was.cars = seen; fresh = false; return hist[turn].texture;
}
let half = null; export const between = (w, h) => { if (!half || half.width !== w || half.height !== h) { half?.dispose(); half = target(w, h, T.HalfFloatType); } return half; };
