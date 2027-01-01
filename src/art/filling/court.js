// The ground of a filling station and that of a garage: one skin from the wall of the house to the road (shell.js of each makes its corners). Joints, cracks, patches, oil, paint, the lids of the tanks and the sand on it are worked out for every spot, so nothing lies on top of anything.
//   Its corners say where there is much of what: aY = [sand, oil, dirt, which station]; fourth colour: how much of the whole there is, 0 at its rim: there it is sand already and ends ragged in the desert.
import * as T from 'three'; import { GL, GRIT, texU } from '../../look.js'; import { DUST } from '../buildings.js';
// What only one kind of place has on its ground: slab (size of a slab, a corner of one), fn (functions), wheels (sets tyre: 0..1 where tyres went), drip (more oil, added to that of the corners), paint (sets pa yellow and wh white), last (on top of it, under the sand)
const KINDS = { filling: {
  slab: `vec2(3.6667,3.60),g=(q-vec2(-5.5,-4.2))`, drip: '',
  fn: `
  // how far a spot is from the middle of a way in: along the lane at z0, then from a to b out to the road, h further. On the left it turns earlier: there stands the mast
  float way(vec2 q,float z0,float h,float a,float b){float s=abs(q.x)+(q.x<0.?.9:0.),t=clamp((s-a)/(b-a),0.,1.),k=h*6.*t*(1.-t)/(b-a);return (q.y-z0-h*t*t*(3.-2.*t))/sqrt(1.+k*k);}`, wheels: `
  // wheels: round from the road into the lanes on both sides of the island, and out again
  float w1=way(q,3.72,11.,5.,12.),w2=way(q,-.60,15.,4.6,11.6),t=min(abs(abs(w1)-.72),abs(abs(w2)-.72)),tyre=smoothstep(.17,.06,t)*smoothstep(.28,.60,M*.6+B*.5);`, paint: `
  // paint: a line round island and posts, bars between posts and the ends of the island, the outer edge of both lanes, arrows
  vec2 ip=q-vec2(0.,1.6),e=abs(ip)-vec2(3.95,.45);float sd=length(max(e,0.))+min(max(e.x,e.y),0.)-.5,pa=smoothstep(px,-px,abs(sd)-.05);
  pa=max(pa,smoothstep(px,-px,sd+.14)*smoothstep(-px,px,abs(ip.x)-2.86)*smoothstep(px,-px,abs(fract((abs(ip.x)+ip.y)/.52)-.5)*.368-.085));
  float wh=smoothstep(px,-px,max(min(abs(q.y-5.02),abs(q.y+1.92))-.05,abs(q.x)-5.3));
  for(float i=0.;i<2.;i++){vec2 r=vec2(6.9-q.x,q.y-mix(3.72,-.60,i));wh=max(wh,smoothstep(px,-px,min(max(abs(r.y)-(.95-r.x)*.55,.10-r.x),max(abs(r.y)-.085,abs(r.x+.45)-.60))));}`, last: `
  // where the tanks are filled: three iron lids in a strip of younger concrete
  vec2 tq=q-vec2(7.0,7.75);float tb=max(abs(tq.x)-1.55,abs(tq.y)-.48)+(M-.5)*.02;c=mix(c,base*vec3(.74,.73,.71)*mix(vec3(1.),dt(vec3(F)),.6)*mix(.93,1.07,M),smoothstep(px,-px,tb)*.85);c*=1.-.6*(1.-smoothstep(.006,.014+px,abs(tb)))*min(1.,.02/px);
  float n=clamp(floor(tq.x/.95+.5),-1.,1.),ld=length(tq-vec2(n*.95,0.)),lid=smoothstep(px,-px,ld-.235);vec3 iron=vec3(.085,.066,.050)*mix(.6,1.7,M)*(1.-.45*near*step(.5,fract((tq.x+tq.y)*14.))*step(.5,fract((tq.x-tq.y)*14.)));
  c=mix(c,mix(n<0.?vec3(.38,.07,.04):n>0.?vec3(.05,.17,.10):vec3(.50,.33,.06),c,gone*.9),smoothstep(px,-px,abs(ld-.325)-.055)*.8);c=mix(c,iron,lid);c*=1.-.75*(1.-smoothstep(.008,.016+px,abs(ld-.242)))*min(1.,.022/px);ro=mix(ro,.62,lid);` }, garage: {
  // from the big door (its middle x -2.2) straight on and then to the right and to the left out to the road; cars drip where they stand and where they go
  slab: `vec2(3.05,3.20),g=(q-vec2(-6.77,-3.0))`, drip: `+.38*smoothstep(.42,.05,min(abs(w1),abs(w2)))*smoothstep(.42,.75,M)+.10*B`,
  fn: `
  float way(vec2 q,float h,float a,float b){float t=clamp((q.y-a)/(b-a),0.,1.),k=h*6.*t*(1.-t)/(b-a);return (q.x+2.2-h*t*t*(3.-2.*t))/sqrt(1.+k*k);}`, wheels: `
  float w1=way(q,6.6,.5,14.),w2=way(q,-3.7,2.5,14.5),w3=way(q-vec2(6.2,.0),1.5,4.,13.),t=min(abs(abs(w1)-.72),min(abs(abs(w2)-.70),abs(abs(w3)-.66)+.05)),tyre=smoothstep(.19,.06,t)*smoothstep(.22,.55,M*.6+B*.5);`, paint: `
  // keep clear: a hatched field before the big door. Two places to park before the office
  vec2 kq=q-vec2(-2.2,-.55),e=abs(kq)-vec2(2.4,1.55);float sd=max(e.x,e.y),pa=max(smoothstep(px,-px,abs(sd)-.05),smoothstep(px,-px,sd+.05)*smoothstep(px,-px,abs(fract((kq.x+kq.y)/1.05)-.5)*.742-.055));
  vec2 pq=q-vec2(5.05,3.2);float wh=smoothstep(px,-px,max(abs(abs(abs(pq.x)-1.35)-1.35)-.045,abs(pq.y)-2.4));wh=max(wh,smoothstep(px,-px,max(abs(pq.y+2.4)-.045,abs(pq.x)-2.745)));`, last: `
  // where a pipe went in: a trench, filled with tar that has sunk a little
  float tb=abs(q.x-1.62-.05*(M-.5))-.31,tr=smoothstep(px,-px,tb);c=mix(c,vec3(.074,.069,.063)*mix(vec3(1.),dt(vec3(F)),.9)*mix(.75,1.3,M)*mix(.8,1.25,B),tr*(.92-.35*smoothstep(.55,.85,ch*M+.2*B)));c*=1.-.55*(1.-smoothstep(.008,.02+px,abs(tb)))*min(1.,.03/px);ro=mix(ro,.84,tr);` } };
// the sand is that of a depot (depot/yard.js): it starts from the colour of the ground there
const SANDY = k => `uniform vec3 uDust;uniform sampler2D t_ripple,t_pebble,t_stain,t_road,t_chips;varying vec3 vPl;varying vec4 vY;float gRo=.95;vec2 gH=vec2(0.);
  vec3 TG(sampler2D t,vec2 q,float s){return textureGrad(t,q*s,dFdx(vPl.xz)*s,dFdy(vPl.xz)*s).rgb;}
  float SN(vec2 q,float s){return .5+(lm(TG(t_stain,q,s))-.5)*5.;}
  float SB(vec2 q,float s,float w){w=max(w,length(vec2(dFdx(vPl.x),dFdy(vPl.x))))*s;return (lm(textureGrad(t_stain,q*s,vec2(w,0.),vec2(0.,w)).rgb)-.5)*9.;}
  float ragged(vec2 q){return .5+(SN(q,.37)-.5)*.62+(SN(q+3.7,1.31)-.5)*.34+(lm(TG(t_road,q,1.9))-.5)*.30;}
  vec3 sandOf(vec2 q,float deep){vec3 b=uDust*.86;b=mix(vec3(lm(b)),b,.92)*vec3(1.,.94,.85);return b*mix(vec3(1.),dt(TG(t_ripple,q,.32)),.85*deep)*mix(vec3(1.),dt(TG(t_pebble,q+.2,.9)),.30)*mix(vec3(1.),dt(vec3(lm(TG(t_stain,q,.13)))),.6);}${k.fn}
`;
const CODE = k => `{vec2 q=vPl.xz,fw=vec2(length(vec2(dFdx(q.x),dFdy(q.x))),length(vec2(dFdx(q.y),dFdy(q.y))))+1e-4;float px=max(fw.x,fw.y),own=floor(vY.w+.5),near=smoothstep(16.,5.,length(vViewPosition));
  vec2 S=${k.slab}/S,id=floor(g),f=fract(g)*S,h2=min(f,S-f);
  vec4 H=fract(sin(vec4(dot(id,vec2(12.99,78.23)),dot(id,vec2(39.35,11.13)),dot(id,vec2(73.16,52.24)),dot(id,vec2(27.17,91.7)))+own*vec4(3.1,5.7,1.3,8.9))*43758.5);
  vec2 o=q+vec2(fract(own*.618),fract(own*.377))*9.;float B=SN(o,.11),M=SN(o+1.7,.57),F=lm(TG(t_road,q,1.25)),ch=clamp((.87-lm(TG(t_chips,o,.55)))*3.,0.,1.);
  // every bay was poured on another day (own is rounded: what comes from the corners is never quite the same number twice, and H would turn into noise)
  float pit=smoothstep(.34,-.05,SN(o,1.1));vec3 base=diffuseColor.rgb*(1.-.3*pit),c=base*mix(.82,1.12,H.x)*mix(vec3(1.045,1.,.94),vec3(.985,1.,1.02),H.y)*mix(.84,1.14,B)*mix(.90,1.09,M)*mix(vec3(1.),dt(vec3(F)),.50);float ro=.93;c=mix(c,uDust*(.55+.5*B),.15);
  // a corner that broke out and was poured again
  vec2 pc=mix(f,S-f,step(vec2(.5),fract(H.zw*7.)))-vec2(1.05+H.z*.8,.75+H.w*.9);float pd=max(pc.x,pc.y)+(M-.5)*.05,has=step(.80,H.y),patchy=has*smoothstep(px,-px,pd),seam=has*(1.-smoothstep(.006,.012+px,abs(pd)))*min(1.,.016/px);
  c=mix(c,base*vec3(.66,.66,.67)*mix(vec3(1.),dt(vec3(F)),.75)*mix(.93,1.07,M),patchy);
  // cracks
  float a=H.w*6.283,w0=dot(f-S*(.35+.3*H.zx),vec2(cos(a),sin(a)))+SB(o,.11,.22)*.75+SB(o+5.,.43,.035)*.07,cw=.0025+.006*smoothstep(.35,.6,M),cd=abs(w0)/max(.35,length(vec2(dFdx(w0),dFdy(w0)))/px),crack=step(.45,H.z)*(1.-patchy)*(1.-smoothstep(cw,cw+px*1.1,cd))*min(1.,cw*2.6/px)*smoothstep(.34,.46,SN(o+9.,.19));
  // joints, a finger wide
  float dj=min(h2.x,h2.y),jw=.006+.020*ch,j=(1.-smoothstep(jw,jw+px*1.1,dj))*min(1.,jw*2.4/px);
  c*=1.-.20*smoothstep(.40,.0,dj)*smoothstep(.25,.6,M)-.10*smoothstep(.05,.0,dj);${k.wheels}
  c*=1.-.28*vY.z*smoothstep(.15,.7,B);c=mix(c,c*vec3(.52,.50,.48),tyre*.55);
  float oi=vY.y+((M-.5)*.45+(B-.5)*.40+(F-.5)*.15)*min(1.,vY.y*5.)${k.drip},oil=smoothstep(.50,.62,oi);c*=1.-.30*smoothstep(.20,.62,oi);c=mix(c,c*vec3(.30,.27,.25),oil*.85);ro=mix(ro,.46,oil);${k.paint}
  float gone=smoothstep(.44,.62,ch*.5+M*.42+F*.38-.05+.20*tyre+vY.z*.04);vec3 col=mix(vec3(.56,.36,.065),vec3(.52,.49,.42),step(pa,wh))*mix(vec3(1.),dt(vec3(F)),.35)*mix(.82,1.12,B);c=mix(c,col,max(pa,wh)*(1.-gone)*.90*(1.-oil*.6));
  c=mix(c,vec3(.050,.043,.036),max(max(j,seam*.8),crack*.85));${k.last}
  // sand
  float d=vY.x*1.16+(.06+.26*vY.x)*smoothstep(.20,.0,dj)+.10*crack-ragged(o)+.02,sa=smoothstep(-.05,.10+px*.8,d),film=smoothstep(-.34,.05,d);
  c=mix(c,sandOf(q,1.),film*.34);c*=1.-.25*smoothstep(-.05,.0,d)*(1.-sa)*near;c=mix(c,sandOf(q,smoothstep(.0,.25,d))*mix(.90,1.,smoothstep(.0,.10,d)),sa);gRo=mix(ro,1.,max(sa,film*.6));
  float rim=vColor.a,paler=smoothstep(.75,.15,rim);c=mix(c,mix(vec3(lm(c)),c,1.45)*vec3(1.,.95,.88),paler);diffuseColor=vec4(c,smoothstep(.0,.12+px,rim*1.7-ragged(o+21.))*smoothstep(.0,.06,rim));
  if(near>0.){float hh=F*.0045*(1.-sa)-max(j,crack)*.006+sa*(.006+.010*lm(TG(t_ripple,q,.32)));gH=vec2(dFdx(hh),dFdy(hh))*near;}}`;
const BUMP = '#include <normal_fragment_maps>\nif(gH!=vec2(0.)){vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float d1=dot(sx,r1);normal=normalize(abs(d1)*normal-sign(d1)*(gH.x*r1+gH.y*r2));}';
export function court(kind = 'filling') {
  const m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .95, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 }); if (!GRIT) return m; m.userData.look = 'court'; const k = KINDS[kind];
  m.onBeforeCompile = s => { Object.assign(s.uniforms, texU('ripple', 'pebble', 'stain', 'road', 'chips'), { uDust: DUST }); s.vertexShader = 'attribute vec4 aY;varying vec4 vY;varying vec3 vPl;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPl=position;vY=aY;'); s.fragmentShader = GL + SANDY(k) + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n' + CODE(k)).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRo;').replace('#include <normal_fragment_maps>', BUMP); };
  m.customProgramCacheKey = () => 'court' + kind; return m;
}
