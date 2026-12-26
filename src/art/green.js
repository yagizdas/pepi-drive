// What the last machine shows whoever stands in front of it: a green valley without a single road. Nobody can go in, it is only a picture on a very large screen, and that is the bait.
// Sit down for it and the machine wakes, runs a road through the valley, lets it get dark there and switches the picture off. It can be on or off with every look of the machine (`look.green` in sleeper.js).
//   makeGreen(z, w, h)   the screen: mesh, with userData.run(eye, t). eye: where the camera is, seen from the machine; t: seconds since it woke (0: asleep)
import * as T from 'three';
import { smooth, clamp } from '../lib.js';
import { U } from './nature.js';
import photo from '../tex/freedom.jpg';

const val = v => ({ value: v }), { max, min } = Math; let tex = null;
const picture = () => { if (tex) return tex; tex = new T.TextureLoader().load(photo); tex.colorSpace = T.NoColorSpace; tex.anisotropy = 8; tex.minFilter = T.LinearMipmapLinearFilter; return tex; };
export const GREEN = { road: [.2, 2.5], night: [2.3, 3.5], off: [4.1, 4.75] };      // seconds after it woke: the road comes, the light goes, the picture goes
/* the photograph covers 62 degrees to each side, 37 up and 27 down (Poly Haven, hilly_terrain_01, CC0). Close to the glass it opens like a window; from far away you still see all of it, as on a screen */
const FRAG = `uniform sampler2D uPic,uN;uniform vec3 uEye;uniform float uT,uRoad,uNight,uOff,uSlip,uFar,uCar;varying vec2 p;
  float h1(float x){return fract(sin(x*127.1)*43758.5453);}
  vec3 look(vec2 a){vec2 g=vec2(a.x/124.+.5,(27.+a.y)/64.);float low=smoothstep(-6.,-27.,a.y),n=texture2D(uN,vec2(a.x*.011-uT*.010,a.y*.03)).r-.5;g.x+=n*.0026*low;vec3 c=texture2D(uPic,clamp(g,.002,.998)).rgb;c*=c;float sh=smoothstep(.40,.72,texture2D(uN,vec2(a.x*.0032-uT*.0016,a.y*.006+.2)).r)*smoothstep(1.,-3.,a.y);return c*(1.-.42*sh);}
  void main(){vec2 q=p;q.x+=uSlip*(.9*(step(.5,fract(p.y*.37+uT*3.1))-.5)+.5*sin(p.y*9.+uT*70.))*step(.6,h1(floor(p.y*2.3)+floor(uT*24.)));q.y=mod(q.y+uSlip*2.5*step(.8,h1(floor(uT*11.))),14.);
    vec3 d=vec3(q.x-uEye.x,q.y-uEye.y,uEye.z);vec2 a=vec2(atan(d.x,d.z),atan(d.y,length(d.xz)))*57.29578;vec3 c=look(a);
    // the grass right behind the glass: blades in rows, a little apart, so that they move against the valley when you do
    float px=uFar*.0016;for(int i=0;i<13;i++){float k=1.-float(i)/12.,z=.8+20.*k*k*k,s=(uEye.z+z)/uEye.z;vec2 g=uEye.xy+(q-uEye.xy)*s;float gy=-1.15-.06*z+.35*sin(g.x*.13+float(i)*1.7)+max(abs(g.x)-9.,0.)*.055;if(g.y>gy+1.15||g.y<gy-2.)continue;
      float hit=0.,tip=0.,hue=0.;for(int l=0;l<2;l++){float w=.105+.035*float(l),o=float(l)*37.+float(i)*11.,id=floor(g.x/w)+o,r=h1(id),hh=(.42+.62*r*r)*(1.-.35*float(l)),y=(g.y-gy)/hh;if(y<0.){hit=max(hit,.55);continue;}if(y>1.)continue;
        float wind=texture2D(uN,vec2(g.x*.013-uT*.045,float(i)*.07)).r-.35,x=fract(g.x/w)-.5-((r-.5)*.5+wind*1.3+.10*sin(uT*2.1+id))*y*y*1.4,m=smoothstep(.34*(1.-y)+px*2.,.34*(1.-y)-px*2.,abs(x))*(1.-uRoad*0.);if(m>hit){hit=m;tip=y;hue=h1(id+3.);}}
      vec3 blade=mix(vec3(.016,.050,.007),mix(vec3(.20,.36,.045),vec3(.42,.46,.12),hue*hue),tip*tip)*(.55+.5*(1.-k));c=mix(c,blade,hit*(1.-smoothstep(.0,.25,uRoad*1.25-.95)*step(abs(g.x),9.)));}
    // the road: it begins at the horizon and comes for you, through whatever stands there
    float y=-a.y-1.1;if(y>0.&&uRoad>0.){float far=1./y,to=.4+31.*uRoad*uRoad,hw=.66*y+.10,x=(a.x-5.*sin(y*.34+.4)*smoothstep(24.,9.,y)*min(1.,y*.4))/hw,on=smoothstep(to+.25,to-.25,y),n=texture2D(uN,vec2(x*.4,far*9.)).r,e=fwidth(x)*1.2;
      float bank=on*smoothstep(1.75,1.12,abs(x)+(n-.5)*.7);c=mix(c,vec3(.055,.038,.022)*(.6+n),bank);vec3 tar=vec3(.030,.030,.034)*(.6+.8*n);float line=smoothstep(.030+e,.030,abs(abs(x)-.90))+smoothstep(.026+e,.026,abs(x))*step(.5,fract(far*21.+uT*2.2));tar=mix(tar,vec3(.62,.58,.47),min(1.,line)*.8);c=mix(c,tar,on*smoothstep(1.+e,1.-e,abs(x)));}
    float gr=dot(c,vec3(.3,.6,.1));vec3 dark=mix(vec3(gr),c,.35)*vec3(.13,.17,.27)*(1.-.86*smoothstep(-1.,2.5,a.y));if(uCar>.0){float L=.55+.5*uCar;for(int i=-1;i<2;i+=2){float l=length(a-vec2(.8+float(i)*.34*L,-1.7));dark+=vec3(1.,.9,.7)*(1.6*smoothstep(.17*L,.07*L,l)+.30*exp(-l*l/(.5*L))+.03*exp(-l*.35));}}dark+=vec3(.5)*step(.9985,h1(floor(a.x*5.)*7.1+floor(a.y*5.)*3.7))*step(3.,a.y)*.25;float land=smoothstep(1.5,-1.5,a.y);c=mix(c*vec3(.80,.82,.84),mix(vec3(gr),c,1.22)*vec3(1.22,1.42,1.05),land);c=mix(c,dark,uNight);c*=mix(vec3(1.),vec3(1.5,.62,.30),smoothstep(0.,.5,uNight)*smoothstep(1.,.5,uNight)*.8);
    // it is glass, after all: rows of light, darker towards the rim, never quite still
    float near=smoothstep(.030,.008,uFar*.0016);c*=1.-.10*near*(.5+.5*cos(p.y*6.2831853*11.));vec2 v=vec2(p.x/18.,(p.y-6.)/7.4);c*=smoothstep(1.12,.72,max(abs(v.x),abs(v.y)))*.35+.65;c*=.97+.03*sin(uT*47.)*sin(uT*13.);c=c*.62+uSlip*.05*h1(p.x*91.+p.y*57.+uT);
    if(uOff>0.){float k=1.-uOff,yy=abs(p.y-6.2),xx=abs(p.x),h=.05+9.*pow(max(0.,k*1.9-.9),2.),w=19.*smoothstep(0.,.45,k)+.05;c=mix(c,vec3(1.,.98,.92)*1.3,smoothstep(.75,.35,k)*.8)*smoothstep(h+.06,h,yy)*smoothstep(w+.4,w,xx)*smoothstep(0.,.08,k);}
    gl_FragColor=vec4(sqrt(max(c,0.)),1.);}`;
export function makeGreen(shape) {
  const m = new T.Mesh(shape, new T.ShaderMaterial({ side: T.DoubleSide, fog: false, toneMapped: false, uniforms: { uPic: val(picture()), uN: U.uN, uEye: val(new T.Vector3(0, 3, 13)), uT: val(0), uRoad: val(0), uNight: val(0), uOff: val(0), uSlip: val(0), uFar: val(20), uCar: val(0) }, vertexShader: 'varying vec2 p;void main(){p=vec2(-position.x,position.y);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: FRAG })), u = m.material.uniforms; m.raycast = () => {};
  // the light it throws on the road in front of it
  const spill = new T.Mesh(new T.PlaneGeometry(58, 46).rotateX(-Math.PI / 2).translate(0, .16, -23), new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, fog: false, toneMapped: false, uniforms: { uO: val(0), uN: U.uN }, vertexShader: 'varying vec2 p;void main(){p=vec2(position.x,-position.z);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform float uO;uniform sampler2D uN;varying vec2 p;void main(){float w=16.+p.y*.42,a=smoothstep(w+9.,w-7.,abs(p.x))*exp(-p.y/13.)*smoothstep(46.,30.,p.y),n=texture2D(uN,p*.11).g;gl_FragColor=vec4(vec3(.30,.40,.22)*a*(.55+.7*n)*uO,1.);}' })); spill.renderOrder = 3; spill.raycast = () => {}; m.add(spill);
  m.userData.power = 1; m.userData.run = (eye, t, clock, z, car) => {
    const d = max(.5, z - eye.z), k = clamp(d, 14, 21) / d; u.uFar.value = d; u.uEye.value.set(-eye.x * k, 6 + (eye.y - 3) * k, d * k); u.uT.value = clock % 3600; u.uRoad.value = smooth(...GREEN.road, t); u.uNight.value = smooth(...GREEN.night, t);
    const off = clamp((t - GREEN.off[0]) / (GREEN.off[1] - GREEN.off[0])); u.uOff.value = off; u.uCar.value = car ? smooth(2.6, 4.6, t) : 0; u.uSlip.value = t > 0 ? max(smooth(.35, 0, Math.abs(t - .15)), .5 * smooth(.2, 0, Math.abs(t - 2.5)), smooth(.3, 0, Math.abs(t - 3.95))) : .0; const p = (1 - .93 * u.uNight.value) * (1 - off); spill.material.uniforms.uO.value = p; spill.visible = p > .01; m.visible = off < 1; return m.userData.power = p; }; return m;
}

