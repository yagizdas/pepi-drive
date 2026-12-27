// Fog with a body: banks that drift, lean and light up, instead of a colour that things fade into. Drawn at half size and laid over the picture between solid things and glass.
//   makeAir() → { mesh, u, before(renderer, rt, camera, edge), after() }      look.js calls before and after around the big picture; everybody else (mirrors, menus) never sees it
// How it works: once everything solid is drawn, the mesh takes the depth so far, walks along the line of sight of every second pixel through two cloud patterns, and paints what it found. Glass, rain and sparks near the eye come later and stay in front.
import * as T from 'three';

const N = 48, REP = 480;                                                // the pattern: N³ values that fit together at the edges; the largest copy is REP metres wide
function pattern() {
  const d = new Uint8Array(N * N * N), f = new Float32Array(N * N * N), w = (i, p) => ((i % p) + p) % p, r = (x, y, z, s) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177) ^ Math.imul(s, 144269); h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const cells = 6, pts = []; for (let z = 0; z < cells; z++) for (let y = 0; y < cells; y++) for (let x = 0; x < cells; x++) pts.push([r(x, y, z, 1), r(x, y, z, 2), r(x, y, z, 3)]);
  const soft = (x, y, z, p, s) => { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), e = t => t * t * (3 - 2 * t), a = e(x - X), b = e(y - Y), c = e(z - Z), g = (i, j, k) => r(w(X + i, p), w(Y + j, p), w(Z + k, p), s), l = (m, n, t) => m + (n - m) * t; return l(l(l(g(0, 0, 0), g(1, 0, 0), a), l(g(0, 1, 0), g(1, 1, 0), a), b), l(l(g(0, 0, 1), g(1, 0, 1), a), l(g(0, 1, 1), g(1, 1, 1), a), b), c); };
  let lo = 9, hi = -9, i = 0; for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++, i++) {
    const a = x / N, b = y / N, c = z / N, px = a * cells, py = b * cells, pz = c * cells, X = Math.floor(px), Y = Math.floor(py), Z = Math.floor(pz); let m = 9; for (let k = -1; k < 2; k++) for (let j = -1; j < 2; j++) for (let h = -1; h < 2; h++) { const p = pts[w(X + h, cells) + cells * (w(Y + j, cells) + cells * w(Z + k, cells))], q = (X + h + p[0] - px) ** 2 + (Y + j + p[1] - py) ** 2 + (Z + k + p[2] - pz) ** 2; if (q < m) m = q; }
    const v = (1 - Math.sqrt(m)) * .55 + soft(a * 4, b * 4, c * 4, 4, 7) * .5 + soft(a * 9, b * 9, c * 9, 9, 8) * .24 + soft(a * 18, b * 18, c * 18, 18, 9) * .12; f[i] = v; if (v < lo) lo = v; if (v > hi) hi = v; }
  for (i = 0; i < f.length; i++) d[i] = Math.round((f[i] - lo) / (hi - lo) * 255); const t = new T.Data3DTexture(d, N, N, N); t.format = T.RedFormat; t.type = T.UnsignedByteType; t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
const QUAD = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', DEEP = 'uniform sampler2D tD;uniform float uNear,uFar;float zz(vec2 u){float d=texture2D(tD,u).r;return uNear*uFar/(uFar-d*(uFar-uNear));}';
// uWay: strength of the fog that is weather. uBank: strength of the bank around uC (x, z from the eye), open inside uR metres, ending uOut metres out
const WALK = `precision highp sampler3D;${DEEP}
  uniform sampler3D tN;uniform mat3 uRot;uniform vec2 uSpan;uniform vec3 uAt,uD1,uD2,uD3,uLamp,uAim,uCol,uDeep,uGlow,uSun;uniform vec2 uC;uniform float uH,uWay,uBank,uR,uOut,uPush,uFlash,uBeamK,uIn;varying vec2 vUv;
  float n1(vec3 p){return texture(tN,p/${REP}.+uD1).r;}float n2(vec3 p){return texture(tN,p/${REP / 4}.+uD2).r;}float n3(vec3 p){return texture(tN,p/${REP / 16}.+uD3).r;}
  vec2 ring(vec2 d,float r){float a=dot(d,d),b=-dot(d,uC),c=dot(uC,uC)-r*r,q=b*b-a*c;if(q<0.||a<1e-6)return vec2(-1.);q=sqrt(q);return vec2(-b-q,-b+q)/a;}
  void main(){
    vec3 v=vec3((vUv*2.-1.)*uSpan,-1.);float len=length(v),z=zz(vUv);vec3 dir=uRot*(v/len);float end=z>uFar*.9?4000.:z*len,s=uIn,far=length(uC),R=uR-85.,O=uOut+20.;
    if(uWay<.002){if(far<R)s=max(s,ring(dir.xz,R).y);else if(far>O){float a=ring(dir.xz,O).x;s=a<0.?1e5:max(s,a);}}
    if(end<=s||uWay+uBank<.002){gl_FragColor=vec4(0.);return;}
    float a=s>30.?1.6:4.2,L=min(end-s,uWay>.002?min(420.,11./(uWay+uBank*.3)+40.):s>30.?460.:420.),ea=exp(a)-1.;
    vec2 g=mod(floor(gl_FragCoord.xy),4.);float jit=(mod(g.x+mod(g.y,2.)*2.+floor(g.y/2.),4.)/4.+mod(floor(g.x/2.)+floor(g.y/2.)*2.,4.)/16.),was=0.,through=1.;vec3 c=vec3(0.);
    for(int i=0;i<STEPS;i++){
      float to=L*(exp(a*(float(i)+1.)/float(STEPS))-1.)/ea,t=s+mix(was,to,jit),dt=to-was;was=to;vec3 r=dir*t,p=r+uAt;float h=r.y+uH,big=n1(p),mid=n2(p),n=big*.45+mid*.55;if(t<70.)n=mix(n*.72+n3(p)*.28,n,smoothstep(35.,70.,t));
      float lump=smoothstep(.26,.70,n),way=uWay*(.16+1.75*lump*lump)*exp(-max(h-4.,0.)/55.),d=length(r.xz-uC),edge=d-uR-(big-.5)*170.-(mid-.5)*46.;
      float bank=uBank*smoothstep(-8.,85.,edge)*(1.-smoothstep(uOut-450.,uOut,d))*(1.-smoothstep(60.,175.+(big-.5)*230.,h))*(.14+1.8*lump*lump)*(1.+uPush*2.2*exp(-edge*edge/9000.));
      float sig=way+bank;if(sig<2e-4)continue;
      float lit=clamp(.60+(mid-n2(p+uSun*17.))*1.9+(n-.5)*.35+(big-.5)*.95,.12,1.5);vec3 q=r-uLamp;float l=length(q),cone=uBeamK*smoothstep(.80,.985,dot(q,uAim)/max(l,.01))/(1.+l*l*.010);
      vec3 k=mix(uCol,uDeep*(1.+.35*smoothstep(20.,140.,h)),bank/sig)*(.50+.74*lit)+vec3(.72,.82,1.)*uFlash*lit*.55+vec3(1.,.87,.64)*cone*(.55+.6*lit)+uGlow*exp(-d/95.)*lit;
      float e=exp(-sig*dt);c+=through*(1.-e)*k;through*=e;if(through<.012){through=0.;break;}
    }
    gl_FragColor=vec4(c,1.-through);}`;
// 16 neighbours, each of which began its walk at another distance: together they are smooth. Only those equally far away count, or a car would wear a rim of the fog behind it
const LAY = `${DEEP}uniform sampler2D tA;varying vec2 vUv;void main(){vec2 s=vec2(textureSize(tA,0)),a=floor(vUv*s-1.5)+.5;float z=zz(vUv),k=0.;vec4 o=vec4(0.);for(int i=0;i<16;i++){vec2 t=(a+vec2(float(i%4),float(i/4)))/s;float w=max(1.-abs(zz(t)-z)/(z*.12+.4),0.)+1e-3;o+=texture2D(tA,t)*w;k+=w;}o/=k;if(o.a<.003)discard;gl_FragColor=o;}`;

export function makeAir() {
  const val = value => ({ value }), V = () => new T.Vector3(), u = { tN: val(pattern()), tD: val(null), tA: val(null), uNear: val(.05), uFar: val(2400), uRot: val(new T.Matrix3()), uSpan: val(new T.Vector2()), uAt: val(V()), uD1: val(V()), uD2: val(V()), uD3: val(V()), uLamp: val(V()), uAim: val(new T.Vector3(0, 0, 1)), uCol: val(V()), uDeep: val(V()), uGlow: val(V()), uSun: val(new T.Vector3(0, 1, 0)), uC: val(new T.Vector2(1e5, 1e5)), uH: val(1.6), uWay: val(0), uBank: val(0), uR: val(0), uOut: val(1700), uPush: val(0), uFlash: val(0), uBeamK: val(0), uIn: val(.5) };
  const o = { uniforms: u, vertexShader: QUAD, depthTest: false, depthWrite: false, toneMapped: false }, walks = [16, 24, 30].map(n => new T.ShaderMaterial({ ...o, fragmentShader: `#define STEPS ${n}\n` + WALK })), quad = new T.Mesh(new T.PlaneGeometry(2, 2), walks[1]), qs = new T.Scene(), qc = new T.Camera(); quad.frustumCulled = false; qs.add(quad);
  const mesh = new T.Mesh(quad.geometry, new T.ShaderMaterial({ ...o, fragmentShader: LAY, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendEquation: T.AddEquation })); mesh.frustumCulled = false; mesh.visible = false; mesh.userData.ghost = true; mesh.raycast = () => {}; mesh.renderOrder = 0;
  let small = null, into = null, level = 1; const m4 = new T.Matrix4();
  mesh.onBeforeRender = r => {
    if (!into) return; const gl = r.getContext(), pr = r.properties.get(into), w = into.width, h = into.height; if (pr.__webglMultisampledFramebuffer) { r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, pr.__webglMultisampledFramebuffer); r.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, pr.__webglFramebuffer); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.DEPTH_BUFFER_BIT, gl.NEAREST); r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null); }
    quad.material = walks[level]; r.setRenderTarget(small); r.render(qs, qc); r.setRenderTarget(into);
  };
  return { mesh, u, get small() { return small; },
    before(r, rt, camera, q = 1) {                                      // the mesh stands 14 m in front of the eye: see-through things behind that are painted first and vanish in the fog, nearer ones stay clear
      level = q; const k = q ? 2 : 3, w = Math.ceil(rt.width / k), h = Math.ceil(rt.height / k); if (!small || small.width !== w || small.height !== h) { small?.dispose(); small = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }); u.tA.value = small.texture; }
      into = rt; u.tD.value = rt.depthTexture; u.uNear.value = camera.near; u.uFar.value = camera.far; const t = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); u.uSpan.value.set(t * camera.aspect, t); camera.updateMatrixWorld(); u.uRot.value.setFromMatrix4(m4.extractRotation(camera.matrixWorld)); mesh.position.set(0, 0, -14).applyMatrix4(camera.matrixWorld); mesh.updateMatrixWorld(); mesh.visible = true;
    }, after() { mesh.visible = false; into = null; } };
}
export const REPEAT = REP;
