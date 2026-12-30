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
// uWay: strength of the fog that is weather. uBank: strength of the bank around uC (x, z from the eye), open inside uR metres, ending uOut metres out. uBack 1: it stands only on the side uDir. uMist: the thin layer round uC
const WALK = `precision highp sampler3D;${DEEP}
  uniform sampler3D tN;uniform mat3 uRot;uniform vec2 uSpan;uniform vec3 uAt,uD1,uD2,uD3,uLamp,uAim,uCol,uDeep,uGlow,uSun;uniform vec2 uC,uDir;uniform vec2 uF1,uF2,uF3;uniform float uH,uWay,uBank,uR,uBack,uMist,uSpin,uOut,uPush,uFlash,uBeamK,uIn;varying vec2 vUv;
  float n1(vec3 p){return texture(tN,p/${REP}.+uD1).r;}float n2(vec3 p){return texture(tN,p/${REP / 4}.+uD2).r;}float n3(vec3 p){return texture(tN,p/${REP / 16}.+uD3).r;}
  vec2 ring(vec2 d,float r){float a=dot(d,d),b=-dot(d,uC),c=dot(uC,uC)-r*r,q=b*b-a*c;if(q<0.||a<1e-6)return vec2(-1.);q=sqrt(q);return vec2(-b-q,-b+q)/a;}
  void main(){
    vec3 v=vec3((vUv*2.-1.)*uSpan,-1.);float len=length(v),z=zz(vUv);vec3 dir=uRot*(v/len);float end=z>uFar*.9?4000.:z*len,s=uIn,far=length(uC),R=uR-150.,O=uOut+20.;
    vec2 g=mod(floor(gl_FragCoord.xy),4.);float jit=(mod(g.x+mod(g.y,2.)*2.+floor(g.y/2.),4.)/4.+mod(floor(g.x/2.)+floor(g.y/2.)*2.,4.)/16.);vec4 low=vec4(0.);
    if(uMist>.0002){                                                    /* the thin layer: only what lies in a flat dish round the machine, in a few steps of its own */
      vec2 o=ring(dir.xz,290.);float a=max(s,o.x),b=min(end,o.y);if(far<290.&&o.y<=0.)b=end;float y0=(24.-uH)/dir.y;if(dir.y>1e-4)b=min(b,y0);else if(uH>24.)a=max(a,y0);
      if(b>a){float th=1.;vec3 q=vec3(0.);for(int i=0;i<7;i++){float t0=float(i)/7.,t=a+(b-a)*pow((float(i)+jit)/7.,1.6),dt=(b-a)*(pow((float(i)+1.)/7.,1.6)-pow(t0,1.6));vec3 r=dir*t,p=r+uAt;float up=max(r.y+uH,0.),n=n1(p)*.3+n2(p)*.7;float sg=uMist*smoothstep(290.,90.,length(r.xz-uC))*(.25+2.2*smoothstep(.34,.72,n))*exp(-up/(3.5+7.*n)),e=exp(-sg*dt);q+=th*(1.-e)*uDeep*(.75+.7*n);th*=e;}low=vec4(q,1.-th);}
    }
    if(uWay<.002){if(far<R)s=max(s,ring(dir.xz,R).y);else if(far>O){float a=ring(dir.xz,O).x;s=a<0.?1e5:max(s,a);}}
    if(end<=s||uWay+uBank<.002){gl_FragColor=low;return;}
    float a=s>30.?1.5:4.2,L=min(end-s,uWay>.002?min(420.,11./(uWay+uBank*.3)+40.):s>30.?700.:420.),ea=exp(a)-1.;
    float was=0.,through=1.;vec3 c=vec3(0.);
    for(int i=0;i<STEPS;i++){
      float to=L*(exp(a*(float(i)+1.)/float(STEPS))-1.)/ea,t=s+mix(was,to,jit),dt=to-was;was=to;vec3 r=dir*t;float h=r.y+uH,up=max(h,0.),d=length(r.xz-uC),way=0.,bank=0.,lit=.8;vec3 k=vec3(0.);if(h>340.&&dir.y>0.)break;
      if(uWay>.002){                                                    /* weather: banks that drift across the road. Never quite empty between them, or dark things far away stand in the holes */
        vec3 p=r+uAt;float big=n1(p),mid=n2(p),n=big*.45+mid*.55;if(t<70.)n=mix(n*.72+n3(p)*.28,n,smoothstep(35.,70.,t));float lump=smoothstep(.26,.70,n);
        way=uWay*(.50+1.25*lump*lump)*exp(-max(h-4.,0.)/55.)*(1.+.8*exp(-up/2.2));lit=clamp(.60+(mid-n2(p+uSun*17.))*1.9+(n-.5)*.35+(big-.5)*.95,.12,1.5);k=uCol*(.50+.74*lit);
      }
      float raw=d-uR;
      if(uBank>.0005&&raw>-120.&&d<uOut){                         /* the bank: its pattern is wound round the machine and travels with the front, so it rolls in like water instead of being uncovered */
        vec2 q=r.xz-uC;float an=atan(q.y,q.x)*.1591549+uSpin,huge=texture(tN,vec3(an*4.,h/1021.+uF1.x,raw/1021.+uF1.y)).r;vec3 bp=vec3(an*10.+huge*.15,h/408.+uF2.x,raw/408.+uF2.y);float big=texture(tN,bp).r,mid=texture(tN,vec3(an*28.+big*.4,h/146.+uF3.x,raw/146.+uF3.y)).r;
        float edge=(raw+up*.45-(huge-.5)*200.-(big-.5)*100.-(mid-.5)*30.)*(1.+uPush*1.8),top=185.+(huge-.5)*260.+(big-.5)*120.;
        bank=uBank*(.10*smoothstep(-10.,95.,edge)+.90*smoothstep(80.,270.,edge))*(1.-smoothstep(top-80.,top+60.,h))*(.70+.6*smoothstep(.3,.7,big))*(1.+uPush*2.4*exp(-(edge-120.)*(edge-120.)/9000.))*mix(1.,smoothstep(-.15,.5,dot(q,uDir)/max(d,1.)+(huge-.5)*.5),uBack);
        bank*=1.-smoothstep(uOut-450.,uOut,d);
        float lb=clamp(.66+.42*smoothstep(0.,230.,h)+(big-texture(tN,bp+vec3(0.,.11,-.07)).r)*.75+(huge-.5)*.5+(mid-.5)*.16,.3,1.5);
        k=mix(k,uDeep*lb*mix(.5,1.,smoothstep(50.,330.,t))+vec3(.72,.82,1.)*uFlash*(.10+.95*smoothstep(.42,.72,huge))*lb,bank/(way+bank+1e-6));lit=mix(lit,lb,bank/(way+bank+1e-6));
      }
      float sig=way+bank;if(sig<1e-4)continue;
      vec3 b=r-uLamp;float l=length(b),cone=uBeamK*smoothstep(.80,.985,dot(b,uAim)/max(l,.01))/(1.+l*l*.010);
      k+=vec3(.72,.82,1.)*uFlash*lit*.4*way/sig+vec3(1.,.87,.64)*cone*(.55+.6*lit)+uGlow*exp(-d/95.)*lit;
      float e=exp(-sig*dt);c+=through*(1.-e)*k;through*=e;if(through<.012){through=0.;break;}
    }
    vec4 hi=vec4(c,1.-through);gl_FragColor=far<uR?low+hi*(1.-low.a):hi+low*(1.-hi.a);}`;
// 16 neighbours, each of which began its walk at another distance: together they are smooth. Only those equally far away count, or a car would wear a rim of the fog behind it
const LAY = `${DEEP}uniform sampler2D tA;varying vec2 vUv;void main(){vec2 s=vec2(textureSize(tA,0)),a=floor(vUv*s-1.5)+.5;float z=zz(vUv),k=0.;vec4 o=vec4(0.);for(int i=0;i<16;i++){vec2 t=(a+vec2(float(i%4),float(i/4)))/s;float w=max(1.-abs(zz(t)-z)/(z*.12+.4),0.)+1e-3;o+=texture2D(tA,t)*w;k+=w;}o/=k;if(o.a<.003)discard;gl_FragColor=o;}`;

export function makeAir() {
  const val = value => ({ value }), V = () => new T.Vector3(), u = { tN: val(pattern()), tD: val(null), tA: val(null), uNear: val(.05), uFar: val(2400), uRot: val(new T.Matrix3()), uSpan: val(new T.Vector2()), uAt: val(V()), uD1: val(V()), uD2: val(V()), uD3: val(V()), uLamp: val(V()), uAim: val(new T.Vector3(0, 0, 1)), uCol: val(V()), uDeep: val(V()), uGlow: val(V()), uSun: val(new T.Vector3(0, 1, 0)), uC: val(new T.Vector2(1e5, 1e5)), uF1: val(new T.Vector2()), uF2: val(new T.Vector2()), uF3: val(new T.Vector2()), uSpin: val(0), uBack: val(0), uMist: val(0), uDir: val(new T.Vector2(0, -1)), uH: val(1.6), uWay: val(0), uBank: val(0), uR: val(0), uOut: val(1700), uPush: val(0), uFlash: val(0), uBeamK: val(0), uIn: val(.5) };
  const o = { uniforms: u, vertexShader: QUAD, depthTest: false, depthWrite: false, toneMapped: false }, walks = [16, 24, 30].map(n => new T.ShaderMaterial({ ...o, fragmentShader: `#define STEPS ${n}\n` + WALK })), quad = new T.Mesh(new T.PlaneGeometry(2, 2), walks[1]), qs = new T.Scene(), qc = new T.Camera(); quad.frustumCulled = false; qs.add(quad);
  const mesh = new T.Mesh(quad.geometry, new T.ShaderMaterial({ ...o, fragmentShader: LAY, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendEquation: T.AddEquation })); mesh.frustumCulled = false; mesh.visible = false; mesh.userData.ghost = true; mesh.raycast = () => {}; mesh.renderOrder = 0;
  // userData.land: lies flat on the ground and is long (a lake, the side track, tyre marks), so its middle says nothing about where it is: always before the fog, or it glows on top of it.
  // Glass, lamps and smoke say with their renderOrder that they come late. What stands behind the fog comes before it all the same, or the windows of far cars would float in it
  let limit = 0, sorted = null; const p4 = new T.Vector4(), rank = i => { const o = i.object, e = o.matrixWorld.elements; return o === mesh ? 2 : i.renderOrder < 0 ? 0 : o.userData.land /* a lake is as wide as the land: the middle of the piece one stands on is near, its far shore is not */ ? 1 : o.userData.behind && u.uWay.value > .02 || i.z > limit && (i.renderOrder === 0 || i.renderOrder < 4 && (e[12] || e[14])) ? 1 : 3; }, sort = (a, b) => a.groupOrder - b.groupOrder || rank(a) - rank(b) || a.renderOrder - b.renderOrder || b.z - a.z || a.id - b.id;
  let small = null, into = null, level = 1; const m4 = new T.Matrix4();
  mesh.onBeforeRender = r => {
    if (!into) return; const gl = r.getContext(), pr = r.properties.get(into), w = into.width, h = into.height; if (pr.__webglMultisampledFramebuffer) { r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, pr.__webglMultisampledFramebuffer); r.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, pr.__webglFramebuffer); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.DEPTH_BUFFER_BIT, gl.NEAREST); r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null); }
    quad.material = walks[level]; r.setRenderTarget(small); r.render(qs, qc); r.setRenderTarget(into);
  };
  return { mesh, u, get small() { return small; },
    before(r, rt, camera, q = 1) {                                      // the mesh stands 14 m in front of the eye: see-through things behind that are painted first and vanish in the fog, nearer ones stay clear
      level = q; const k = q ? 2 : 3, w = Math.ceil(rt.width / k), h = Math.ceil(rt.height / k); if (!small || small.width !== w || small.height !== h) { small?.dispose(); small = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }); u.tA.value = small.texture; }
      into = rt; u.tD.value = rt.depthTexture; u.uNear.value = camera.near; u.uFar.value = camera.far; const t = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); u.uSpan.value.set(t * camera.aspect, t); camera.updateMatrixWorld(); u.uRot.value.setFromMatrix4(m4.extractRotation(camera.matrixWorld)); mesh.position.set(0, 0, -14).applyMatrix4(camera.matrixWorld); mesh.updateMatrixWorld(); mesh.visible = true; limit = p4.set(0, 0, -14, 1).applyMatrix4(camera.projectionMatrix).z; r.setTransparentSort(sort); sorted = r;
    }, after() { mesh.visible = false; sorted?.setTransparentSort(null); into = null; } };
}
export const REPEAT = REP;
