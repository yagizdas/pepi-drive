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
  float tb=abs(q.x-1.62-.05*(M-.5))-.31,tr=smoothstep(px,-px,tb);c=mix(c,vec3(.074,.069,.063)*mix(vec3(1.),dt(vec3(F)),.9)*mix(.75,1.3,M)*mix(.8,1.25,B),tr*(.92-.35*smoothstep(.55,.85,ch*M+.2*B)));c*=1.-.55*(1.-smoothstep(.008,.02+px,abs(tb)))*min(1.,.03/px);ro=mix(ro,.84,tr);` }, motel: {
  // old asphalt, laid in lanes along the road. Cars come in on the left and on the right, go along before the house and into the slanting places before the rooms
  slab: `vec2(46.,4.4),g=(q-vec2(-23.,.9))`, drip: `+.30*smoothstep(.5,.1,abs(bay))*smoothstep(1.4,2.2,q.y)*smoothstep(5.6,4.4,q.y)*inn*smoothstep(.5,.8,M)`,
  fn: `
  float way(vec2 q,float z0,float h,float a,float b){float s=abs(q.x),t=clamp((s-a)/(b-a),0.,1.),k=h*6.*t*(1.-t)/(b-a);return (q.y-z0-h*t*t*(3.-2.*t))/sqrt(1.+k*k);}`, wheels: `
  float bu=(q.x+(q.y-1.)*.34+5.6)/2.64,bay=(fract(bu)-.5)*2.5,inn=step(0.,bu)*step(bu,5.),w1=way(q,8.1,9.,2.5,12.5),t=min(abs(abs(w1)-.72),abs(abs(w1+1.5)-.70)+.05),t2=abs(abs(bay)-.68)+smoothstep(6.8,8.2,q.y)+smoothstep(2.1,1.3,q.y)+1.-inn;
  float tyre=max(smoothstep(.20,.06,t)*smoothstep(.22,.55,M*.6+B*.5),.8*smoothstep(.17,.05,t2)*smoothstep(.40,.62,M*.7+B*.4));`, paint: `
  // patches, younger than the rest: under the paint of one, over that of the others
  vec2 p1=abs(q-vec2(-2.6,7.0))-vec2(1.9,.85),p2=abs(q-vec2(5.3,10.4))-vec2(1.0,1.6),p3=abs(q-vec2(-8.3,4.6))-vec2(.8,1.1);float pz=min(max(p1.x,p1.y),min(max(p2.x,p2.y),max(p3.x,p3.y)))+(M-.5)*.10+(F-.5)*.03,fresh=smoothstep(px,-px,pz);c=mix(c,vec3(.060,.056,.052)*mix(vec3(1.),dt(vec3(F)),.9)*mix(.8,1.2,M),fresh*.85);
  // one place to park for a room and two more: lines that slant, a bar before the slab. An arrow where one turns in
  float pa=0.,wh=smoothstep(px,-px,max(abs(fract(bu+.5)-.5)*2.5-.065,max(abs(q.y-3.45)-2.35,abs(bu-2.5)-2.55)));vec2 aq=vec2(-q.x-7.,q.y-11.3);aq=vec2(aq.x*.74+aq.y*.67,aq.y*.74-aq.x*.67);wh=max(wh,smoothstep(px,-px,min(max(abs(aq.y)-(.75-aq.x)*.5,.0-aq.x),max(abs(aq.y)-.09,abs(aq.x+.6)-.62))));
  pa=smoothstep(px,-px,max(abs(q.y-.62)-.06,abs(q.x-1.)-6.5));if(own>99.5)pa=wh=0.;      // from 100 on: bare, that place paints its own lines (testcentre.js)`, last: `
  // what the sun does to tar: a net of fine cracks, and long ones that somebody filled
  float n0=SB(o+2.,.24,.10),n1=SB(o+6.,.62,.05),g0=length(vec2(dFdx(n0),dFdy(n0)))/px,g1=length(vec2(dFdx(n1),dFdy(n1)))/px,zone=smoothstep(.50,.68,SN(o+11.,.16)),net=max(1.-smoothstep(.004,.006+px*1.1,abs(n0)/max(.5,g0)),.8*(1.-smoothstep(.003,.004+px*1.1,abs(n1)/max(1.,g1))))*zone*min(1.,.016/px);c*=1.-.36*net;
  float sn=1e3;for(float i=0.;i<4.;i++){float u=i<2.?q.y:q.x,v=i<2.?q.x:q.y,w=u*1.1+i*2.4+own;sn=min(sn,abs(v-(i<1.?-7.1:i<2.?3.2:i<3.?6.35:12.3)-.34*sin(w*.55)-.12*sin(w*1.7+1.)-.045*sin(w*4.3))+.05*step(.5,fract(u*.13+i*.37))*(M+.4));}
  float snake=smoothstep(.040+px,.032-px*.5,sn+(M-.5)*.02)*min(1.,.05/px);c=mix(c,vec3(.026,.023,.021)*mix(.8,1.5,B),snake*.9);ro=mix(ro,.55,snake);` }, casino: {
  // Two things in one surface. Before the house: old asphalt in lanes, places to park left and right of the porch, a lane past the door, terrazzo under the porch and a red strip from the door to a round sign of the house. In the hall: its carpet (the corners say so with aY.x = -3), which is lit like a room
  slab: `vec2(46.,4.7),g=(q-vec2(-23.,1.35))`, drip: `+.28*smoothstep(.5,.1,abs(bay))*inn*smoothstep(3.0,2.2,q.y)*smoothstep(-.9,.2,q.y)*smoothstep(.5,.8,M)`,
  fn: `
  float way(vec2 q,float z0,float h,float a,float b){float s=abs(q.x),t=clamp((s-a)/(b-a),0.,1.),k=h*6.*t*(1.-t)/(b-a);return (q.y-z0-h*t*t*(3.-2.*t))/sqrt(1.+k*k);}
  float seg(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}
  vec2 turned(vec2 q,float a){float s=sin(a),c=cos(a);return vec2(q.x*c-q.y*s,q.x*s+q.y*c);}
  // the signs of the cards, 2 high: how far from the edge. 0 heart, 1 spade, 2 diamond, 3 club
  float heart(vec2 p){p.x=abs(p.x);return min(length(p-vec2(.42,.36))-.45,max(.8*p.x-.6*(p.y+.95),p.y-.36));}
  float stem(vec2 p){return max(abs(p.x)-.07-.28*clamp(-p.y-.35,0.,1.),abs(p.y+.55)-.40);}
  float card(vec2 p,float k){return k<.5?heart(p):k<1.5?min(heart(vec2(p.x,.14-p.y)),stem(p)):k<2.5?(abs(p.x)/.66+abs(p.y)/.95-1.)*.54:min(min(length(p-vec2(0.,.46))-.40,length(vec2(abs(p.x),p.y)-vec2(.44,-.20))-.40),stem(p));}
  // where daylight comes into the hall: middle and how much (as buildings.js works it out for the walls: b.opens, the eight biggest)
  const vec4 DOOR[8]=vec4[8](vec4(-4.7,1.82,-2.7,3.57),vec4(4.7,1.82,-2.7,3.57),vec4(-8.4,1.82,-2.7,2.55),vec4(8.4,1.82,-2.7,2.55),vec4(-.62,1.295,-2.7,1.5),vec4(.62,1.295,-2.7,1.5),vec4(-7.6,1.17,-15.5,1.13),vec4(10.4,1.17,-10.2,1.13));`, wheels: `
  float bu=(abs(q.x)-4.65)/2.5,bay=(fract(bu)-.5)*2.5,inn=step(0.,bu)*step(bu,4.),w1=way(q,4.4,8.,3.5,12.5),t=min(abs(abs(w1)-.72),abs(abs(w1+.9)-.70)+.06),t2=abs(abs(bay)-.68)+smoothstep(3.6,5.2,q.y)+smoothstep(.3,-.5,q.y)+1.-inn;
  float tyre=max(smoothstep(.20,.06,t)*smoothstep(.22,.55,M*.6+B*.5),.8*smoothstep(.17,.05,t2)*smoothstep(.40,.62,M*.7+B*.4));`, paint: `
  vec2 p1=abs(q-vec2(-7.4,6.9))-vec2(1.7,.95),p2=abs(q-vec2(5.9,8.6))-vec2(1.1,1.5);float pz=min(max(p1.x,p1.y),max(p2.x,p2.y))+(M-.5)*.10+(F-.5)*.03,fresh=smoothstep(px,-px,pz);c=mix(c,vec3(.058,.052,.046)*mix(vec3(1.),dt(vec3(F)),.9)*mix(.8,1.2,M),fresh*.85);
  float pa=0.,wh=smoothstep(px,-px,max(abs(fract(bu+.5)-.5)*2.5-.055,max(abs(q.y-.95)-2.15,abs(bu-2.)-2.03)));vec2 aq=vec2(-q.x-9.2,q.y-9.6);aq=vec2(aq.x*.70+aq.y*.71,aq.y*.70-aq.x*.71);wh=max(wh,smoothstep(px,-px,min(max(abs(aq.y)-(.75-aq.x)*.5,.0-aq.x),max(abs(aq.y)-.09,abs(aq.x+.6)-.62))));
  pa=smoothstep(px,-px,max(abs(q.y+1.22)-.07,abs(bu-2.)-1.96));`, last: `
  if(vY.x<-1.){
    // the carpet. Knots a finger's breadth apart near the eye, a lattice of gold with a card sign in every field, a border along the walls
    vec2 kq=px<.0042?(floor(q/.0095)+.5)*.0095:q;float e=max(px,.003),thin=min(1.,.012/px),n0=SN(turned(q,.7)+o,.083),n1=SN(turned(q,2.1)+o,.21),n2=SN(turned(q,1.3)+o,.47);
    vec2 r=vec2(10.3,6.3)-abs(kq-vec2(0.,-9.1));float wall=min(r.x,r.y);
    vec3 red=vec3(.245,.029,.021),deep=vec3(.178,.019,.017),gold=vec3(.385,.235,.072),ink=vec3(.060,.030,.022);const float S=.60;
    vec2 k=vec2(kq.x+kq.y,kq.x-kq.y)*.70711/S,i=floor(k),f2=fract(k)-.5,m=vec2(i.x+i.y+1.,i.x-i.y)*.70711*S,l=(kq-m)*vec2(1.,-1.)/.118;float kind=mod(i.x+2.*i.y,4.),near1=.5-max(abs(f2.x),abs(f2.y)),line=near1*S,cs=card(l,kind)*.118;
    vec3 w=mix(red,deep,step(.5,mod(i.x+i.y,2.)));w=mix(w,deep*.7,smoothstep(e,-e,cs-.022));w=mix(w,mix(gold,kind<.5?vec3(.40,.062,.036):gold,1.),smoothstep(e,-e,cs)*(kind<.5||kind>1.5&&kind<2.5?1.:0.));w=mix(w,ink,smoothstep(e,-e,cs)*(kind<.5||kind>1.5&&kind<2.5?0.:1.));w=mix(w,gold,smoothstep(e,-e,abs(cs-.016)-.0035)*thin*.8);
    w=mix(w,gold,smoothstep(e,-e,abs(line-.024)-.008)*max(thin,.6));w=mix(w,ink,smoothstep(e,-e,line-.010)*.7);vec2 kn=abs(fract(k+.5)-.5)*S;float knot=kn.x+kn.y-.070;w=mix(w,gold,smoothstep(e,-e,knot));w=mix(w,deep,smoothstep(e,-e,knot+.034));
    // the border: gold lines, dark green between them with lozenges, red to the wall
    float u=r.x<r.y?kq.y:kq.x,lz=abs(fract(u/.42)-.5)*.42*.62+abs(wall-.36)-.085;vec3 bo=mix(red,vec3(.036,.060,.040),smoothstep(-e,e,.145-abs(wall-.36)));bo=mix(bo,gold,smoothstep(e,-e,lz));bo=mix(bo,red,smoothstep(e,-e,lz+.040));bo=mix(bo,gold,smoothstep(e,-e,min(abs(wall-.52),abs(wall-.20))-.014));w=mix(w,bo,smoothstep(e,-e,wall-.56));
    // worn to the threads where people walk: door to bar, along the bar and the machines, to the doors at the back, where one stands at the tables
    float d0=min(seg(q,vec2(0.,-2.6),vec2(0.,-12.4)),min(seg(q,vec2(-4.,-12.55),vec2(4.2,-12.55)),seg(q,vec2(-8.15,-4.2),vec2(-8.15,-13.)))),d1=min(min(seg(q,vec2(-8.15,-13.),vec2(-7.6,-15.5)),seg(q,vec2(4.2,-12.5),vec2(10.4,-10.3))),min(seg(q,vec2(-8.15,-4.4),vec2(0.,-3.6)),min(seg(q,vec2(1.4,-9.4),vec2(8.9,-7.9)),seg(q,vec2(8.3,-10.9),vec2(10.4,-13.9))))),d2=min(seg(q,vec2(-4.6,-5.55),vec2(-2.3,-5.55)),seg(q,vec2(2.,-5.5),vec2(5.,-5.5)));
    float wo=max(max(smoothstep(1.15,.1,d0),.80*smoothstep(.95,.1,d1)),.74*smoothstep(.8,.1,d2))*.86+(n1-.5)*.44+(n2-.5)*.26+(n0-.5)*.24,bald=smoothstep(.66,.92,wo+(F-.5)*.10),pale=smoothstep(.10,.80,wo);
    vec2 th=q/vec2(.0095,.019);float rib=px<.006?.5+.5*sin(th.x*6.2832)*sin(th.y*3.1416):.5,nr=smoothstep(.006,.002,px);
    w*=mix(.80,1.14,n0)*mix(.90,1.08,n2)*mix(vec3(1.),dt(vec3(F)),.45);w=mix(w,mix(vec3(lm(w)),w,.72)*1.10+vec3(.030,.019,.010),.16+pale*.55);vec3 warp=vec3(.285,.190,.108)*mix(.80,1.12,n1)*mix(1.,mix(.66,1.22,rib),nr);w=mix(w,mix(w,warp,.86),bald);w*=mix(1.,mix(.74,1.18,rib),nr*(1.-bald));
    float spill=smoothstep(.70,.80,SN(turned(q,.3)+o*1.7+4.,.17)*.72+.28*n2);w*=1.-.30*spill;w=mix(w,uDust*.55,.34*smoothstep(1.6,.0,length((q-vec2(0.,-2.6))*vec2(.8,1.)))*(.5+.5*n1));
    // behind the bar: small black and white squares
    float bb=max(abs(q.x)-3.72,q.y+13.5);if(bb<0.){vec2 c2=q/.24;float ch2=mod(floor(c2.x)+floor(c2.y),2.);vec2 j2=(.5-abs(fract(c2)-.5))*.24;w=mix(vec3(.46,.40,.29),vec3(.040,.034,.030),ch2)*mix(.74,1.10,n1)*mix(.85,1.08,n2)*mix(vec3(1.),dt(vec3(F)),.35);w*=1.-.45*smoothstep(.004+px,.001,min(j2.x,j2.y))*min(1.,.01/px);ro=.55;}else ro=.97;w=mix(w,gold*.85,smoothstep(e,-e,abs(bb)-.012));
    c=w;j=0.;crack=0.;seam=0.;gRo=ro;
    // the light of a room instead of that of the sky
    float day=.08;for(int n=0;n<8;n++){vec3 v=vPl-DOOR[n].xyz;day+=DOOR[n].w/(2.4+dot(v,v)*1.5);}day=min(day,1.);vec3 nv=normalize(vNormal),sky=ambientLightColor;
#if NUM_HEMI_LIGHTS > 0
    sky+=getHemisphereLightIrradiance(hemisphereLights[0],nv);
#endif
#ifdef USE_ENVMAP
    sky+=getIBLIrradiance(nv);
#endif
    reflectedLight.indirectDiffuse+=c*(sky*.3183*.94*(day-1.)+vec3(1.,.86,.68)*.0405);reflectedLight.indirectSpecular-=sky*.3183*.038*(1.-day);
  }else{
    // terrazzo under the porch: pale squares with chips in them, strips of brass between, a dark red edge
    float tm=max(abs(q.x)-3.95,q.y-1.38),tz=smoothstep(px,-px,tm);vec2 tq=abs(fract(vec2(q.x,q.y-1.13)/1.2333+vec2(.5,0.))-.5)*1.2333,tb=vec2(.61665)-tq;float chip=dt(vec3(lm(TG(t_pebble,q,1.9)))).x,sq=mod(floor(q.x/1.2333+.5)+floor((q.y-1.13)/1.2333),2.);
    vec3 te=mix(vec3(.40,.325,.235),vec3(.30,.215,.150),sq)*mix(1.,chip,.55)*mix(.78,1.12,M)*mix(.90,1.08,B);te=mix(te,vec3(.155,.040,.030)*mix(1.,chip,.5),smoothstep(px,-px,-tm-.25));te=mix(te,vec3(.30,.20,.075),smoothstep(px,-px,min(min(tb.x,tb.y),abs(tm+.25))-.006)*min(1.,.012/px));te*=1.-.55*crack;c=mix(c,te,tz);c*=1.-.7*(1.-smoothstep(.012,.022+px,abs(tm)))*min(1.,.03/px);ro=mix(ro,.62,tz);
    // the red strip with its gold lines, out to a round sign with rays and a spade. Wheels have taken most of it where they cross it
    vec2 rq=q-vec2(0.,6.15);float rr=length(rq),st=max(abs(q.x)-1.15,q.y-5.),rd=rr-1.75,an=atan(rq.y,rq.x),ray=abs(fract(an*2.5465)-.5)/2.5465*rr,body=min(st,rd),in2=-body;
    vec3 rc=vec3(.235,.026,.019)*mix(vec3(1.),dt(vec3(F)),.55)*mix(.80,1.15,B),gc=vec3(.44,.29,.085)*mix(.85,1.1,M);rc=mix(rc,gc,smoothstep(px,-px,abs(in2-.13)-.030));float inside=smoothstep(px,-px,rd+.30);rc=mix(rc,gc,inside*smoothstep(px,-px,ray-.16*(1.-rr/1.6))*smoothstep(px,-px,.74-rr));rc=mix(rc,gc,smoothstep(px,-px,abs(rr-.66)-.03));rc=mix(rc,vec3(.45,.40,.30),smoothstep(px,-px,card(rq*vec2(1.,-1.)/.46,1.)*.46));
    float off2=smoothstep(.40,.66,ch*.42+M*.46+F*.34-.10+.34*tyre+.10*smoothstep(.9,.2,abs(q.x))-.16*tz);c=mix(c,rc,smoothstep(px,-px,body)*(1.-off2)*mix(.94,.88,tz)*(1.-oil*.6));
    // what the sun does to tar
    float n0=SB(o+2.,.24,.10),g0=length(vec2(dFdx(n0),dFdy(n0)))/px,zone=smoothstep(.50,.68,SN(o+11.,.16)),net=(1.-smoothstep(.004,.006+px*1.1,abs(n0)/max(.5,g0)))*zone*min(1.,.016/px)*(1.-tz);c*=1.-.36*net;
    float sn=1e3;for(float i=0.;i<3.;i++){float u=i<1.?q.y:q.x,v=i<1.?q.x:q.y,w=u*1.1+i*2.4+own;sn=min(sn,abs(v-(i<1.?-6.6:i<2.?4.1:10.8)-.34*sin(w*.55)-.12*sin(w*1.7+1.)-.045*sin(w*4.3))+.05*step(.5,fract(u*.13+i*.37))*(M+.4));}
    float snake=smoothstep(.040+px,.032-px*.5,sn+(M-.5)*.02)*min(1.,.05/px)*(1.-tz);c=mix(c,vec3(.026,.023,.021)*mix(.8,1.5,B),snake*.9);ro=mix(ro,.55,snake);
  }` } };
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
