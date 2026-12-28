// A small black hole: behind the grate in the big machine (art/flue.js).
//   smallHole(r)  → mesh of radius r with a tiny one in it; userData.set(t, k): k 0..1.. how greedy it is
// Light is really bent: every ray is walked step by step round the middle (rs = 1), and where it ends up, the picture is read. The disc is hot gas that runs round it, brighter on the side that comes towards you.
import * as T from 'three';

const val = value => ({ value });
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
