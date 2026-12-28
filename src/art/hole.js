// A black hole, big and small, and the world drawn in bare white lines while the big one is open.
//   smallHole(r)  → mesh of radius r with a tiny one in it; userData.set(t, k): k 0..1.. how greedy it is
//   warp          → the big one, a pass over the finished picture (look.js asks for it): { p: middle, in the world, rs: its radius in metres (0: none), wire 0..1: everything is lines on black, disc 0..1 }. `warp.scene` is the scene it belongs to
//   makePulled()  → { mesh, start(p, height), at(t, fall), stop() }: pieces of the land that it lifts and swings round itself, and that lie on the ground again afterwards
// Light is really bent: every ray is walked step by step round the middle (rs = 1), and where it ends up, the picture is read. The disc is hot gas that runs round it, brighter on the side that comes towards you.
import * as T from 'three';
import { TAU, clamp, hash, kit } from '../lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), val = value => ({ value });
const GAS = `
  float hN(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
  float nN(vec2 p,float wrap){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=mod(i.y,wrap),b=mod(i.y+1.,wrap);return mix(mix(hN(vec2(i.x,a)),hN(vec2(i.x+1.,a)),f.x),mix(hN(vec2(i.x,b)),hN(vec2(i.x+1.,b)),f.x),f.y);}
  /* the disc where a ray goes through it: colour, how dense. r in rs, out: its outer edge */
  vec4 gas(vec3 q,vec3 d,vec3 n,vec3 X,vec3 Z,float t,float out1){float r=length(q);if(r<2.2||r>out1)return vec4(0.);float a=atan(dot(q,Z),dot(q,X))/6.2832,w=t*1.9/pow(r,1.5);
    float s=nN(vec2(r*3.1,(a-w)*14.),14.)*.55+nN(vec2(r*8.7+7.,(a-w*1.02)*30.),30.)*.30+nN(vec2(r*21.,(a-w)*52.),52.)*.15;
    float body=smoothstep(2.35,3.1,r)*pow(smoothstep(out1,out1*.42,r),1.3),den=body*clamp(.30+1.35*s*s+.35*smoothstep(4.6,2.9,r),0.,1.);
    vec3 v=normalize(cross(n,q));float be=1.+.30*dot(v,-d)*sqrt(3./r);be=be*be*be;
    vec3 c=mix(vec3(1.,.42,.12),vec3(1.,.90,.74),smoothstep(out1*.85,2.9,r)*.85+.25*s);return vec4(c*(.55+1.25*s)*(1.7*smoothstep(out1,2.6,r)+.45)*be,den);}
  /* walks a ray (from p along d, both measured from the middle). gives the light of the disc and how much of it is covered; d leaves as the bent direction. fall: 1 when it never comes out again */
  vec4 walk(vec3 p,inout vec3 d,vec3 n,float t,float out1,float far,float jit,out float fall){vec3 X=normalize(abs(n.x)<.9?cross(n,vec3(1.,0.,0.)):cross(n,vec3(0.,1.,0.))),Z=cross(X,n),h=cross(p,d),col=vec3(0.);float h2=dot(h,h),cov=0.;fall=0.;float s0=dot(p,n);
    for(int i=0;i<84;i++){float r=length(p);if(r<1.02){fall=1.;break;}if(r>far&&dot(p,d)>0.)break;float st=max(.045,min(r*.105,abs(r-1.)*.22+.03))*(i==0?.4+.6*jit:1.);d+=-1.5*h2*p/(r*r*r*r*r)*st;vec3 q=p+d*st;float s1=dot(q,n);
      if(s0*s1<0.){vec4 g=gas(mix(p,q,s0/(s0-s1)),normalize(d),n,X,Z,t,out1);col+=g.rgb*g.a*(1.-cov);cov+=g.a*(1.-cov);}
      col+=vec3(1.,.55,.22)*exp(-abs(s1)*7.)*smoothstep(out1,3.,r)*smoothstep(2.2,3.2,r)*st*.055*(1.-cov);if(cov>.985)break;p=q;s0=s1;}
    d=normalize(d);return vec4(col,cov);}`;

/* ---------- the small one in its cage ---------- */
export function smallHole(r = 2.3) {
  const u = { uT: val(0), uK: val(1), uR: val(r), uInv: val(new T.Matrix4()) }, OUT = 5.4, m = new T.Mesh(new T.SphereGeometry(r, 40, 28), new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, toneMapped: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor,
    vertexShader: 'varying vec3 vL;void main(){vL=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 vL;uniform float uT,uK,uR;uniform mat4 uInv;${GAS}
    void main(){float rs=uR/5.7;vec3 e=(uInv*vec4(cameraPosition,1.)).xyz,d=normalize(vL-e),p=vL/rs;float b=length(cross(p,d)),fall;if(length(e)<uR)p=e/rs;vec3 n=normalize(vec3(sin(uT*.31)*.16,1.,.20+cos(uT*.23)*.10));vec4 g=walk(p,d,n,uT*(1.6+uK*1.6),5.4,5.75,hN(gl_FragCoord.xy),fall);
    float rim=exp(-abs(b-2.62)*9.)*.9*(1.-fall);vec3 c=g.rgb*vec3(1.,.80,.62)*(.36+.22*uK)+vec3(1.,.70,.42)*rim*(1.-g.a)*.45;float a=max(max(g.a,fall),0.),edge=smoothstep(5.7,5.0,b);gl_FragColor=vec4(c*edge,a*edge);}` }));
  m.raycast = () => {}; m.renderOrder = 6; m.userData.ghost = true; m.onBeforeRender = () => u.uInv.value.copy(m.matrixWorld).invert(); m.userData.set = (t, k) => { u.uT.value = t % 500; u.uK.value = k; }; return m;
}

/* ---------- the big one ---------- */
const uW = { tC: val(null), tD: val(null), uPx: val(new T.Vector2()), uNear: val(1), uFar: val(1), uTan: val(1), uAsp: val(1), uCam: val(new T.Matrix3()), uH: val(V()), uN: val(V(0, 1, 0)), uOrg: val(V()), uRs: val(0), uDisc: val(1), uWire: val(0), uT: val(0) };
const FRAG = `uniform sampler2D tC,tD;uniform vec2 uPx;uniform float uNear,uFar,uTan,uAsp,uRs,uDisc,uWire,uT;uniform mat3 uCam;uniform vec3 uH,uN,uOrg;varying vec2 vUv;${GAS}
  float zz(vec2 u){float d=textureLod(tD,u,0.).r;return uNear*uFar/(uFar-d*(uFar-uNear));}
  vec3 ray(vec2 u){return vec3((u*2.-1.)*vec2(uTan*uAsp,uTan),-1.);}
  float ln(float s,float f){float d=abs(fract(s-.5)-.5);return (1.-smoothstep(f*.55,f*1.6,d))*(1.-smoothstep(.16,.42,f));}
  /* nothing but a grid out there, and a few points */
  vec3 empty(vec3 d){float la=asin(clamp(d.y,-1.,1.))*7.64,lo=atan(d.x,d.z)*3.82,px=uPx.y*uTan*2.;float g=max(ln(la,px*7.64),ln(lo,px*3.82/max(.05,sqrt(1.-d.y*d.y))))*.10*smoothstep(-.05,.10,d.y);vec3 a=abs(d);vec2 q=(a.x>a.y&&a.x>a.z?d.yz/a.x:a.y>a.z?d.xz/a.y:d.xy/a.z)*46.+dot(sign(d),vec3(7.,19.,31.));vec2 c=floor(q),f=fract(q)-.5;float h=hN(c+91.);
    float s=step(.90,h)*smoothstep(.16*fract(h*77.)+px*46.,.0,length(f-vec2(fract(h*33.)-.5,fract(h*57.)-.5)*.6));return vec3(g+s*.95);}
  /* the same thing as lines: squares and one diagonal on every face, bigger ones farther away, and the outline */
  vec3 lines(vec2 u,vec3 was){float z=zz(u);vec3 r=ray(u);if(z>uFar*.9)return empty(normalize(uCam*r))+was*.03;vec3 p=r*z;vec2 e=uPx;float zl=zz(u-vec2(e.x,0.)),zr=zz(u+vec2(e.x,0.)),zd=zz(u-vec2(0.,e.y)),zu=zz(u+vec2(0.,e.y));
    vec3 ax=abs(zr-z)<abs(z-zl)?ray(u+vec2(e.x,0.))*zr-p:p-ray(u-vec2(e.x,0.))*zl,ay=abs(zu-z)<abs(z-zd)?ray(u+vec2(0.,e.y))*zu-p:p-ray(u-vec2(0.,e.y))*zd;vec3 n=normalize(uCam*cross(ax,ay)),w=uCam*p+uOrg,a=abs(n);
    vec2 q=a.y>a.x&&a.y>a.z?w.xz:a.x>a.z?w.zy:w.xy;float L=length(p),px=z*uTan*2.*uPx.y/max(.12,abs(dot(n,normalize(uCam*p)))),lod=max(0.,log2(px*26.)),b=floor(lod),k=fract(lod),g=0.;if(L<1.4){b-=2.;}      /* what one holds in the hand gets finer ones */
    for(int i=0;i<2;i++){float c=exp2(b+float(i))*.5;vec2 s=q/c;float f=px/c,l=max(max(ln(s.x,f),ln(s.y,f)),ln(s.x+s.y,f*1.41)*.65);g=max(g,l*(i==0?1.-k:1.));}
    float jump=max(abs(zl+zr-2.*z),abs(zu+zd-2.*z))/z,o=smoothstep(.012,.04,jump);float fade=mix(1.,.30,smoothstep(60.,900.,L));return vec3(.012)+was*.035+vec3(max(g*.80*fade,o*.95));}
  vec3 see(vec2 u){vec3 c=textureLod(tC,u,0.).rgb;return uWire>.001?mix(c,lines(u,vec3(dot(c,vec3(.3,.59,.11)))),uWire):c;}
  void main(){vec2 uv=vUv;vec3 r=ray(uv);float z=zz(uv);bool sky=z>uFar*.9;vec3 d=normalize(uCam*r);float L=sky?1e6:length(r)*z,D=length(uH),along=dot(uH,d),b=length(uH-d*along);if(uRs<.02){gl_FragColor=vec4(see(uv),1.);return;}
    vec3 P=-uH/uRs;float B=b/uRs,near=D/uRs,O=9.5*uDisc+2.4;if(L<D-uRs*4.||along<0.&&near>16.||B>70.){gl_FragColor=vec4(see(uv),1.);return;}
    float fall=0.;vec4 g=vec4(0.);vec3 u0=normalize(uH-d*along),far=normalize(d+u0*(2./max(B,1.))*smoothstep(70.,14.,B)),o=far;
    if(B<14.){vec3 p=P;float to=dot(-P,d);if(near>16.)p+=d*(to-sqrt(max(0.,256.-B*B)));vec3 dd=d;g=walk(p,dd,uN,uT,O,16.5,hN(gl_FragCoord.xy+fract(uT)*17.),fall);o=normalize(mix(dd,far,smoothstep(9.,14.,B)));}
    vec3 q=o*uCam,c;if(fall>.5)c=vec3(0.);else{vec2 s=q.xy/max(.0001,-q.z)/vec2(uTan*uAsp,uTan)*.5+.5;if(q.z<-.02&&s.x>.001&&s.x<.999&&s.y>.001&&s.y<.999){float zs=zz(s);c=zs<uFar*.9&&zs*length(ray(s))<D-uRs*4.?mix(empty(o),see(s),.35):see(s);}else c=mix(vec3(.02),empty(o),uWire);}
    c=c*(1.-g.a)+g.rgb;c+=vec3(1.,.74,.46)*exp(-abs(B-2.62)*5.)*.55*(1.-fall)*(1.-g.a);c+=vec3(1.,.50,.20)*.20*exp(-B*.22)*uDisc*(1.-fall);gl_FragColor=vec4(c,1.);}`;
let rt = null, mat = null; const h = V(), n = V(), side = V();
export const warp = { p: V(), rs: 0, wire: 0, disc: 1, scene: null, origin: { x: 0, z: 0 }, get on() { return this.rs > .02 || this.wire > .001; },
  draw(r, src, camera, quad, qs, qc) {
    mat ||= new T.ShaderMaterial({ uniforms: uW, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: FRAG, depthTest: false, depthWrite: false, toneMapped: false }); if (!rt || rt.width !== src.width || rt.height !== src.height) { rt?.dispose(); rt = new T.WebGLRenderTarget(src.width, src.height, { generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, depthBuffer: false }); }
    const c = camera.matrixWorld.elements, C = camera.position; uW.tC.value = src.texture; uW.tD.value = src.depthTexture; uW.uPx.value.set(1 / src.width, 1 / src.height); uW.uNear.value = camera.near; uW.uFar.value = camera.far; uW.uTan.value = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); uW.uAsp.value = camera.aspect; uW.uCam.value.setFromMatrix4(camera.matrixWorld); h.set(this.p.x - c[12], this.p.y - c[13], this.p.z - c[14]); uW.uH.value.copy(h);
    /* the disc is seen from a little above, whoever looks: like that it folds up over the top and under the bottom */ h.normalize(); side.crossVectors(h, n.set(0, 1, 0)).normalize(); n.crossVectors(side, h).normalize(); uW.uN.value.copy(n).multiplyScalar(Math.cos(.13)).addScaledVector(h, -Math.sin(.13)).applyAxisAngle(h, .20).normalize();
    uW.uOrg.value.set((c[12] + this.origin.x) % 1024, c[13], (c[14] + this.origin.z) % 1024); uW.uRs.value = this.rs; uW.uDisc.value = this.disc; uW.uWire.value = this.wire; uW.uT.value = performance.now() / 1000 % 600; const was = quad.material; quad.material = mat; r.setRenderTarget(rt); r.render(qs, qc); quad.material = was; return rt.texture;
  } };

/* ---------- what it pulls out of the ground ---------- */
export function makePulled(N = 420) {
  const k = kit().box(1, .16, .62, '#8c8072').box(.5, .3, .4, '#6b5a48', .1, .1, .05), m = new T.InstancedMesh(k.geo(), new T.MeshStandardMaterial({ vertexColors: true, roughness: .9 }), N), M = new T.Matrix4(), P = V(), S = V(), Q = new T.Quaternion(), E = new T.Euler(), to = V(), d = V(), up = V(0, 1, 0), D = Array.from({ length: N }, () => ({ p: V() })); m.frustumCulled = false; m.raycast = () => {}; m.castShadow = false; m.visible = false;
  return { mesh: m, start(p, height) { to.copy(p); D.forEach((o, i) => { const a = hash(i, 1) * TAU, r = 40 + hash(i, 2) ** 1.2 * 250; o.p.set(p.x + Math.sin(a) * r, 0, p.z + Math.cos(a) * r); o.p.y = height(o.p.x, o.p.z) + .1; o.t = r / 300 * .8 + hash(i, 3) * .5; o.l = 1.1 + hash(i, 4) * 1.1; o.k = .45 + hash(i, 6) * .43; o.s = .5 + hash(i, 5) ** 3 * 5; }); m.visible = true; },
    /* t: seconds since the pull began. fall: 1 while it holds them, then down to 0 on the ground; size: 0 when they are to go */ at(t, fall = 1, size = 1) { D.forEach((o, i) => { const u = clamp((t - o.t) / o.l), k = u * u * (3 - 2 * u) * o.k * fall; if (u <= 0 || size <= 0) { M.makeScale(0, 0, 0); m.setMatrixAt(i, M); return; } d.copy(to).sub(o.p); P.copy(o.p).addScaledVector(d, k); d.cross(up).multiplyScalar(Math.sin(Math.min(t, 6) * 1.1 + i) * .28 * k); P.add(d); const spin = k * 9; Q.setFromEuler(E.set(spin * (1 + i % 3), i, spin * (1 + i % 2))); S.setScalar(o.s * Math.min(1, u * 9) * size); m.setMatrixAt(i, M.compose(P, Q, S)); }); m.instanceMatrix.needsUpdate = true; },
    shift(x, z) { to.x -= x; to.z -= z; for (const o of D) { o.p.x -= x; o.p.z -= z; } }, stop() { m.visible = false; } };
}
