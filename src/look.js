// How the game looks: photographs laid over every model from three sides (they have no uv), rust and dust in the paint, one last pass over the finished picture, riveted instruments.
// The pictures in src/tex are cut from CC0 materials (docs/CREDITS.md). Turn GRIT off to see the plain colours underneath.
import './texset.js'; import * as T from 'three';
import { smooth, lean, upright, settle, between, forget } from './aa.js'; import earth from './tex/earth.jpg'; import pebble from './tex/pebble.jpg'; import ripple from './tex/ripple.jpg'; import road from './tex/road.jpg'; import stain from './tex/stain.jpg'; import weave from './tex/weave.jpg'; import skin from './tex/skin.jpg'; import steel from './tex/steel.jpg'; import chips from './tex/chips.jpg'; import rusty from './tex/rusty.jpg'; import rust from './tex/rust.jpg'; import hide from './tex/hide.jpg'; import rug from './tex/rug.jpg'; import stone from './tex/stone.jpg'; import grain from './tex/grain.jpg'; import masonry from './tex/masonry.jpg';
export const GRIT = true;
// This file imports nothing of the game, ever: lib.js dresses its materials with it while loading, and with a ring of imports they all stay bare (clean hands, clean things)
// The game keeps a dozen lamps (headlights, torches, muzzle flash) in every shader, because adding one later would mean building all shaders again. Unlit ones are skipped whole (a fifth of the graphics time), those out of reach nearly so.
T.ShaderChunk.lights_fragment_begin = T.ShaderChunk.lights_fragment_begin.replace(/(get(?:Point|Spot)LightInfo\( (\w+),[\s\S]*?)(RE_Direct\( directLight[^;]*;)/g, 'if ( $2.color != vec3( 0.0 ) ) { $1if ( directLight.visible ) $3 }')
  .replace(/(getDirectionalLightInfo\([^;]*;)([\s\S]*?RE_Direct\( directLight[^;]*;)/, '$1 if ( dot( geometryNormal, directLight.direction ) > 0.0 ) {$2 }');            // turned away from the sun: neither its light nor its shadow is worked out, both would come to nothing
const src = { earth, pebble, ripple, road, stain, weave, skin, steel, chips, rusty, rust, hide, rug, stone, grain, masonry }, tx = {};
export const tex = n => { if (!tx[n]) { const t = tx[n] = new T.TextureLoader().load(src[n]); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; } return tx[n]; };       // raw numbers: the shaders below decide what they mean
export const texU = (...l) => Object.fromEntries(l.map(n => ['t_' + n, { value: tex(n) }]));
const decl = l => l.map(n => `uniform sampler2D t_${n};`).join('');
// dt(): a photo turned into "lighter or darker than its own average"; c(): the photo's colours
export const GL = 'vec3 dt(vec3 a){return mix(vec3(1.),pow(max(a*2.,0.),vec3(2.)),.8);}vec3 cl(vec3 a){return pow(a,vec3(2.2));}float lm(vec3 a){return dot(a,vec3(.3,.59,.11));}\n';
const TRI = 'varying vec3 vOP,vON;vec3 tw;vec3 tri(sampler2D t,float s){return texture2D(t,vOP.zy*s).rgb*tw.x+texture2D(t,vOP.xz*s+.37).rgb*tw.y+texture2D(t,vOP.xy*s+.71).rgb*tw.z;}\n';
// lacquer shines, rust, chips and dust do not: gR is the roughness each spot gets, times that of the material
const SHEEN = { head: 'float gR=1.;\n', rough: 'roughnessFactor=clamp(roughnessFactor*gR,.05,1.);' };
// glass: clear from the front, a mirror from the side; what shines on it is not thinned out with the rest of the pane
const PANE = { head: 'float gR=1.,gA=0.;\n', rough: 'roughnessFactor=clamp(roughnessFactor*gR,.04,1.);', last: `{vec3 vn=normalize(vViewPosition);float fr=pow(1.-abs(dot(normal,vn)),4.);vec3 sp=reflectedLight.directSpecular*1.4+reflectedLight.indirectSpecular*(1.2+4.5*fr);float al=clamp(diffuseColor.a*.62+gA,0.,1.),A=clamp(al+max(sp.r,max(sp.g,sp.b))*.9,al,.94);outgoingLight=((reflectedLight.directDiffuse+reflectedLight.indirectDiffuse)*al+sp)/max(A,.02);diffuseColor.a=A;}` };
const KIND = {
  paint: [['chips', 'rusty', 'rust', 'stain'], `vec3 ch=tri(t_chips,.72),pc=diffuse*mix(vec3(1.),vec3(lm(vColor.rgb)/.75),.35);float bare=smoothstep(.62,.40,lm(ch))+smoothstep(.52,.30,lm(vColor.rgb)/max(lm(vec3(1.)),.01))*.55;float wash=lm(tri(t_stain,.55)),low=smoothstep(.75,.25,vOP.y);
    bare=clamp(max(bare,smoothstep(.62,.95,lm(tri(t_rusty,.31).rgb*vec3(2.2,.6,.2))*1.6+low*.35)),0.,1.);vec3 ru=cl(tri(t_rusty,1.1))*.9;ru=mix(ru,cl(tri(t_rust,.8))*.7,.5);
    vec3 p=pc*mix(vec3(1.),dt(vec3(wash)),.45)*mix(.90,1.06,lm(ch));p=mix(p,vec3(.30,.215,.125)*dt(vec3(wash)),low*.45+.05);diffuseColor.rgb=mix(p,ru,bare);gR=mix(.80+low*.7,2.2,bare);`, SHEEN],
  // bright work of the cars: a mirror with pits of rust in it and haze round them
  chrome: [['steel', 'rusty', 'stain'], `vec3 s=tri(t_steel,2.3),rr=cl(tri(t_rusty,1.7));float w=lm(tri(t_stain,.9)),k=smoothstep(.17,.40,rr.r-rr.b)*smoothstep(.40,.62,w+.06),hz=smoothstep(.40,.70,w);diffuseColor.rgb=mix(diffuseColor.rgb*mix(1.,lm(dt(s)),.16),rr*.7,k*.8);gR=mix(mix(.75,1.9,hz*hz),6.,k);`, { ...SHEEN, last: 'outgoingLight=mix(vec3(lm(outgoingLight)),outgoingLight,.55)*.94;' }],
  glass: [['stain', 'skin'], `float w=lm(tri(t_stain,.8)),sc=smoothstep(.60,.74,lm(tri(t_skin,2.2)));gA=.05*smoothstep(.45,.75,w)+.03*sc;gR=1.+1.6*smoothstep(.5,.75,w);`, PANE],
  // painted sheet metal that keeps its own colour (paint is for cars: there the colour is the material's)
  enamel: [['chips', 'rusty', 'stain'], `vec3 ch=tri(t_chips,.72);float wash=lm(tri(t_stain,.55)),low=smoothstep(.5,.0,vOP.y),bare=clamp(smoothstep(.50,.34,lm(ch))+low*smoothstep(.3,.6,wash)*.5,0.,1.);
    vec3 p=diffuseColor.rgb*dt(vec3(wash))*mix(.82,1.12,lm(ch));p=mix(p,vec3(.24,.18,.115)*dt(vec3(wash)),low*.4+.05);diffuseColor.rgb=mix(p,cl(tri(t_rusty,1.1))*.8,bare);`],
  metal: [['steel', 'rusty'], `vec3 s=tri(t_steel,1.6);vec3 rr=cl(tri(t_rusty,1.3));float k=smoothstep(.10,.34,rr.r-rr.b);diffuseColor.rgb=mix(diffuseColor.rgb*dt(s)*.62,rr*.8,k*.62);`],
  scrap: [['steel', 'rusty', 'rust'], `vec3 rr=cl(tri(t_rusty,1.05)),q=mix(rr*1.5,cl(tri(t_rust,.9))*1.3,.35)*1.6;float pa=smoothstep(.40,.62,tri(t_rust,.31).g*1.6);q=mix(vec3(lm(q)),q,.62)*mix(vec3(.92,.90,.86),vec3(1.02,.90,.76),pa);diffuseColor.rgb*=q;`],
  matte: [['stain', 'weave'], `vec3 g=dt(tri(t_stain,1.3));float f=lm(dt(tri(t_weave,3.)));diffuseColor.rgb*=mix(vec3(1.),g,.9)*mix(1.,f,.35)*.86;`],
  skin: [['skin', 'weave', 'stain'], `float w=lm(tri(t_skin,5.)),g=lm(tri(t_stain,4.3)),g2=lm(tri(t_stain,11.));vec3 sk=diffuseColor.rgb*vec3(.80,.66,.56)*mix(vec3(1.),dt(vec3(w)),.75);
    if(vSk>.5){float dirt=smoothstep(.50,.62,g+(g2-.5)*.6)*mix(1.,.45,smoothstep(-.05,-.062,vOP.z));sk=mix(sk,sk*vec3(.42,.34,.27),dirt*.75);sk*=mix(1.,.55,smoothstep(.045,.10,vOP.z));
    float band=smoothstep(.0035,.0,abs(fract(vOP.z*62.+vOP.x*9.)-.5)/62.-.0058);float wrap=step(-.036,vOP.z)*step(vOP.z,-.008+(g2-.5)*.012);
    float sz=vOP.z+.074+(g2-.5)*.010+(g-.5)*.030+vOP.x*.03;          // the mark round both wrists: where the cuffs of the last machine close (art/hands.js SCAR)
    float bm=g*.62+g2*.38,bz=abs(sz)+(bm-.5)*.022,b0=smoothstep(.026,.008,bz)*smoothstep(.30,.55,bm+.08),b1=smoothstep(.0175,.003,bz)*smoothstep(.40,.60,bm+.02);                             // a bruise: yellow and green where it is old, violet where the edge pressed, never a clean line
    float hx=abs(vOP.x+.013),k1=length(vec2(hx,(vOP.z-.030)*.8))+(bm-.5)*.016,k2=length(vec2(vOP.x-.021,(vOP.z+.030)*1.1))+(g2-.5)*.012,up=smoothstep(.1,.6,vON.y);b0=max(b0,up*max(smoothstep(.026,.008,k1),smoothstep(.021,.006,k2))*.9);b1=max(b1,up*max(smoothstep(.0165,.003,k1),smoothstep(.012,.001,k2))*.9);
    sk=mix(sk,vec3(lm(sk))*vec3(1.16,1.04,.60),b0*.55);sk=mix(sk,vec3(lm(sk))*vec3(.98,.60,.80),b1*.80);sk*=1.-b1*(.30+.16*smoothstep(.45,.65,g2));
    vec3 cl2=vec3(.36,.29,.20)*dt(tri(t_weave,14.))*mix(.45,1.,band)*mix(1.,.45,smoothstep(.45,.7,g));sk=mix(sk,cl2,wrap);
    vec3 sl=vec3(.105,.083,.062)*dt(tri(t_weave,7.))*dt(vec3(g));sk=mix(sk,sl,step(1.5,vSk));}
    diffuseColor.rgb=sk;`],
  rubber: [['stain'], `vec3 g=tri(t_stain,2.);diffuseColor.rgb=mix(diffuseColor.rgb*dt(g),vec3(.21,.15,.09),.30*smoothstep(.4,.7,lm(g)));`],
};
// walls: flaking paint, long rust and rain streaks, sand up to the knees
KIND.wall = [['chips', 'rusty', 'stain', 'steel'], `vec3 st=dt(tri(t_stain,.33)),ch=tri(t_chips,.27),rr=cl(tri(t_rusty,.45));float side=1.-tw.y,fl=smoothstep(.60,.42,lm(ch))*side;vec2 sq=vec2((abs(vON.x)>abs(vON.z)?vOP.z:vOP.x)*1.7,vOP.y*.10);float run=smoothstep(.50,.72,texture2D(t_stain,sq).g)*side;
    vec3 b=diffuseColor.rgb;b=mix(vec3(lm(b)),b,.80)*vec3(.90,.84,.75)*mix(vec3(1.),st,.85);b=mix(b,vec3(.27,.235,.20)*dt(tri(t_steel,.6)),fl*.75);b*=mix(vec3(1.),vec3(.62,.50,.40),run*.75);b=mix(b,rr*.8,smoothstep(.16,.34,rr.r-rr.b)*side*.20);b=mix(b,vec3(.42,.30,.18)*st,side*smoothstep(.75,.0,vOP.y)*.40);diffuseColor.rgb=b;`];
KIND.pave = [['stain', 'road', 'earth'], `vec3 st=dt(tri(t_stain,.21)),gr=dt(tri(t_road,.6)),cr=dt(tri(t_earth,.17));diffuseColor.rgb*=vec3(.80,.76,.70)*st*mix(vec3(1.),gr,.6)*mix(vec3(1.),cr,.55);
  float n=lm(texture2D(t_stain,vOP.xz*.23).rgb)*1.1+lm(texture2D(t_road,vOP.zx*.37).rgb)*.35-.28,big=lm(texture2D(t_stain,vOP.zx*.061+.3).rgb);diffuseColor.a=smoothstep(0.,.30,diffuseColor.a-n*.62)*(1.-.6*smoothstep(.54,.72,big+n*.18));`];
// rooms: plaster that comes off, water that ran down, floors walked grey with sand in the corners
KIND.room = [['chips', 'stain', 'steel', 'skin'], `vec3 st=dt(tri(t_stain,.31)),ch=tri(t_chips,.42),b=diffuseColor.rgb;float side=1.-tw.y,up=tw.y*step(0.,vON.y),fl=smoothstep(.56,.40,lm(ch))*side,wood=smoothstep(.03,.12,b.r-b.g)*step(b.r,.5);vec2 sq=vec2((abs(vON.x)>abs(vON.z)?vOP.z:vOP.x)*1.3,vOP.y*.12);float run=smoothstep(.52,.74,texture2D(t_stain,sq).g)*side;
    b=mix(vec3(lm(b)),b,.86)*mix(vec3(1.),st,.62);b=mix(b,vec3(.33,.29,.25)*dt(tri(t_steel,.8)),fl*.6*(1.-wood));b*=mix(vec3(1.),vec3(.66,.56,.45),run*.6);b*=mix(vec3(1.),dt(vec3(texture2D(t_skin,vec2(vOP.x*.9+vOP.y,vOP.z*5.5)).g)),wood*.55);
    float walk=lm(dt(tri(t_stain,.9)));b=mix(b,b*vec3(.80,.72,.62)*mix(1.,walk,.7),up);b=mix(b,vec3(.40,.31,.21)*walk,up*smoothstep(.55,.85,lm(tri(t_stain,.17))*1.5)*.45);b*=mix(1.,smoothstep(-.1,.55,vOP.y-.12)*.35+.65,side);diffuseColor.rgb=b;`];
// drifted sand against walls and over slabs, as near to the ground around it as it gets. Colour alpha: how deep
KIND.sand = [['earth', 'ripple', 'stain', 'pebble'], `vec3 g=vec3(texture2D(t_ripple,vOP.xz/3.1).rgb),e=dt(texture2D(t_earth,vOP.zx/17.3+.4).rgb);float n=lm(texture2D(t_stain,vOP.xz*.41).rgb)*1.25+lm(texture2D(t_pebble,vOP.zx*.9).rgb)*.3-.35;vec3 b=diffuseColor.rgb;b=mix(vec3(lm(b)),b,.78)*vec3(.98,.90,.82)*dt(g)*mix(vec3(1.),dt(texture2D(t_pebble,vOP.xz/5.1+.2).rgb),.4)*mix(vec3(1.),e,.45);diffuseColor.rgb=b;diffuseColor.a=smoothstep(0.,.30,diffuseColor.a-n*.55);`];
// something as big as a street (art/colossus.js): plates of three metres with seams and rivets, rust at three sizes, long runs of water. Pure cyan is no colour there, it means hazard stripes
KIND.hulk = [['chips', 'rusty', 'rust', 'stain', 'steel'], `float hz=step(.9,vColor.b)*step(vColor.r,.1),side=1.-tw.y,far=smoothstep(60.,420.,length(vViewPosition));vec3 big=dt(tri(t_stain,.021)),mid=dt(tri(t_stain,.11)),fin=dt(tri(t_steel,.55)),ch=tri(t_chips,.13);vec2 sq=vec2((abs(vON.x)>abs(vON.z)?vOP.z:vOP.x),vOP.y);
    float run=smoothstep(.44,.70,texture2D(t_stain,vec2(sq.x*.31,sq.y*.018)).g)*side,fl=smoothstep(.60,.40,lm(ch));vec3 rr=mix(cl(tri(t_rusty,.23)),cl(tri(t_rust,.09))*1.2,.5);
    vec3 b=diffuseColor.rgb;if(hz>.5){float d=fract((sq.x+sq.y)*.21);b=mix(vec3(.025,.022,.02),vec3(.78,.47,.05),smoothstep(.0,.015+far*.03,abs(d-.5)-.25));b*=mix(1.,.62,run);b=mix(b,rr*.7,fl*.75);}
    b*=mix(vec3(1.),big,.75)*mix(vec3(1.),mid,.8)*mix(mix(vec3(1.),fin,.6),vec3(.9),far);b=mix(b,mix(vec3(lm(rr)),rr,.66)*vec3(1.0,.93,.84),(1.-hz)*smoothstep(.12,.34,rr.r-rr.b)*.5);b=mix(b,b*vec3(.42,.34,.30),run*.8);
    vec2 pq=vec2(sq.x/3.7,sq.y/2.6)+vec2(floor(sq.y/2.6)*.5,0.),pf=abs(fract(pq)-.5);float w=fwidth(sq.y)*.5+.012,seam=max(smoothstep(.5-w/3.7*2.,.5,pf.x),smoothstep(.5-w/2.6*2.,.5,pf.y))*side*(1.-far);b*=1.-seam*.45;vec2 rv=abs(fract(sq*2.2)-.5);float riv=smoothstep(.13,.07,length(rv))*max(step(.455,pf.x),step(.45,pf.y))*side*(1.-smoothstep(8.,40.,length(vViewPosition)));b=mix(b,b*1.9,riv*.6);
    float cell=fract(sin(dot(floor(pq+.5),vec2(12.99,78.23)))*43758.5);b*=mix(.90,1.09,cell)*side+tw.y;b=mix(b,vec3(.40,.29,.19)*mid,tw.y*step(0.,vON.y)*.30);diffuseColor.rgb=b;`];
// painted boards and beams (train, parachute box): brown means wood here
KIND.board = [['stain', 'skin', 'steel'], `vec3 b=diffuseColor.rgb,st=dt(tri(t_stain,3.1)),gr=dt(vec3(texture2D(t_skin,vec2(vOP.x*9.+vOP.y*7.,vOP.z*1.1)).g)),me=dt(tri(t_steel,2.6));float wood=smoothstep(.02,.10,b.r-b.g)*smoothstep(.0,.05,b.g-b.b)*step(b.r,.62);b=mix(vec3(lm(b)),b,.84)*.92;diffuseColor.rgb=b*mix(vec3(1.),st,.75)*mix(mix(vec3(1.),me,.45),gr*gr*vec3(.80,.74,.70),wood);`];
/* small things (art/props.js): every piece says what it is made of, colour never decides. The finish is the swatch of the atlas its corners point at; prints have none (-1).
   A new finish: a name here (32 at most), roughness and metalness in FIN of props.js, a line below. gR: times roughness, gK: how deep the bumps are, gS: bumps per metre, gT: which picture they come from */
export const FINISH = ['matte', 'paint', 'metal', 'chrome', 'rubber', 'cloth', 'glowR', 'glowG', 'glowA', 'glowW', 'glowB', 'glowP', 'wood', 'plastic', 'crust', 'peel', 'husk', 'flesh', 'stone', 'paper', 'leather', 'china', 'gold', 'wet', 'foam'];
const is = (...l) => l.map(n => 'f==' + FINISH.indexOf(n)).join('||');
KIND.prop = [['stain', 'skin', 'steel', 'road', 'weave'], `int f=vMapUv.y>.96875?int(vMapUv.x*32.):-1;gR=1.;gK=0.;gS=6.;gT=0;vec3 b=diffuseColor.rgb,s0=tri(t_stain,3.1);float L=lm(b),st=lm(dt(s0)),fn=lm(tri(t_road,7.)),up=smoothstep(.35,1.,normalize(vON).y),gr=smoothstep(1.02,.45,st);
  if(f<0){float sc=smoothstep(.58,.74,lm(tri(t_skin,4.)));b=mix(vec3(L),b,.82)*.79*mix(1.,st,.74);b=mix(b,mix(vec3(lm(b)),b,.55)*1.25+.008,sc*.45);b=mix(b,vec3(.10,.078,.052),.12*up+.32*gr);gR=mix(1.,1.6,clamp(sc*.7+gr*.6,0.,1.));}
  else if(${is('wood')}){float ax=(1.-vMapUv.y)*32.;vec3 q=ax<.375?vOP.yzx:ax<.625?vOP.zxy:vOP,w=ax<.375?tw.yzx:ax<.625?tw.zxy:tw;q.xy+=(s0.g-.5)*.012;
    float g=lm(texture2D(t_road,vec2(q.x*15.,q.z*.7)).rgb)*w.y+lm(texture2D(t_road,vec2(q.y*15.+.3,q.z*.7)).rgb)*w.x,band=texture2D(t_stain,vec2(q.x*10.,q.z*.8)).g*w.y+texture2D(t_stain,vec2(q.y*10.+.4,q.z*.8)).g*w.x,ring=.5+.18*sin(length(q.xy)*520.+s0.g*9.);g+=ring*w.z;band+=.42*w.z;
    float k=clamp((g-.5)*4.2+(band-.5)*3.4,-1.,1.);b=mix(vec3(L),b,.86)*mix(vec3(1.),k>0.?vec3(1.30,1.24,1.14):vec3(.40,.32,.27),abs(k))*mix(1.,st,.45);gR=mix(1.12,.88,g);}
  else if(${is('cloth')}){b=mix(vec3(L),b,.84)*mix(1.,lm(dt(tri(t_weave,9.))),.45)*mix(1.,st,.6);gK=1.6;gS=9.;gT=1;}
  else if(${is('plastic')}){float sc=smoothstep(.54,.70,lm(tri(t_skin,5.)));b=mix(vec3(L),b,.84)*.80*mix(1.,st,.62)*mix(.86,1.05,fn);b=mix(b,mix(vec3(lm(b)),b,.55)*1.25+.008,.18*up+.45*sc);b=mix(b,vec3(.085,.066,.045),.42*gr);gR=mix(.85,1.75,clamp(sc*.7+gr*.8,0.,1.));gK=.3;gS=3.;}
  else if(${is('crust')}){float n=clamp(smoothstep(.40,.62,tri(t_stain,6.).g)*.55+up*.40+(.5-fn)*1.5,0.,1.);b*=mix(vec3(1.22,1.12,.92),vec3(.50,.32,.20),n)*mix(.86,1.14,fn);gR=mix(1.1,.75,n);gK=2.6;gS=6.;}
  else if(${is('peel', 'husk')}){float a=atan(vOP.x,vOP.z)*.159,sp=smoothstep(.60,.70,lm(tri(t_road,5.)));float r=lm(texture2D(t_road,vec2(a*2.,vOP.y*.7)).rgb),r2=texture2D(t_stain,vec2(a*3.,vOP.y*1.4)).g;
    if(${is('husk')}){b*=mix(vec3(.58,.42,.32),vec3(1.22,1.14,1.02),smoothstep(.30,.68,r*.6+r2*.4));b*=mix(1.,st,.3);gR=mix(1.25,.7,r2);}
    else{b=mix(vec3(L),b,.84)*.94;b*=mix(vec3(.72,.62,.55),vec3(1.12,1.10,1.04),smoothstep(.32,.66,r*.45+r2*.55));b=mix(b,b*1.25+vec3(.05,.045,.02),sp*.45);b*=mix(1.,st,.2);gR=mix(.8,1.3,smoothstep(.45,.6,s0.g));}gK=.4;gS=8.;}
  else if(${is('flesh')}){float n=lm(tri(t_stain,8.)),fat=smoothstep(.58,.70,lm(tri(t_road,3.)));b*=mix(vec3(.74,.62,.54),vec3(1.14,1.10,1.04),smoothstep(.38,.62,n));b=mix(b,mix(b,vec3(.80,.62,.46),.5),fat*.35);gR=mix(.75,1.3,n);gK=.9;gS=6.;}
  else if(${is('stone')}){b=mix(vec3(L),b,.84)*mix(.62,1.32,smoothstep(.32,.68,fn))*mix(1.,st,.75);b=mix(b,b*1.3+.02,smoothstep(.62,.74,lm(tri(t_road,2.6)))*.6);gK=3.6;gS=5.;}
  else if(${is('paper')}){b=mix(vec3(L),b,.9)*mix(.93,1.05,fn)*mix(1.,st,.32);gK=.35;gS=8.;}
  else if(${is('leather')}){float cr=lm(tri(t_skin,7.));b=mix(vec3(L),b,.9)*mix(1.18,.62,smoothstep(.42,.66,cr))*mix(1.,st,.65);b=mix(b,b*1.5+.015,up*.25);gR=mix(.8,1.25,cr);gK=2.2;gS=7.;gT=2;}
  else if(${is('china')}){b*=mix(1.,st,.16);b=mix(b,vec3(.30,.24,.17),.16*smoothstep(1.,.45,st));gR=mix(1.,1.6,smoothstep(.9,1.6,st));}
  else if(${is('gold')}){float m=lm(dt(tri(t_steel,2.2)));b=mix(vec3(L),b,.86)*mix(1.,m,.5);b=mix(b,b*vec3(.40,.34,.29),smoothstep(1.15,.45,st)*.75);gR=mix(1.7,.85,clamp(m*.7,0.,1.));}
  else if(${is('wet')}){b*=mix(vec3(.86,.80,.78),vec3(1.10),smoothstep(.40,.60,lm(tri(t_stain,5.))));gR=mix(.8,1.5,fn);gK=.35;gS=2.5;}
  else if(${is('foam')}){float po=smoothstep(.40,.30,lm(tri(t_road,2.2)))+smoothstep(.40,.32,lm(tri(t_road,4.1)))*.6;b=b*mix(1.,st,.3)*mix(vec3(1.),vec3(.46,.36,.28),clamp(po,0.,1.)*.85);gK=3.4;gS=2.6;}
  else if(${is('metal')}){vec3 m=tri(t_steel,2.6);float ru=smoothstep(.06,.24,m.r-m.b);b=mix(vec3(L),b,.9)*mix(1.,lm(dt(m)),.60)*mix(1.,st,.45);b=mix(b,cl(m)*.75,ru*.55);gR=mix(1.15,.8,lm(m))+ru*.6;}
  else if(${is('chrome')}){vec3 t=tri(t_steel,1.9);float m=lm(dt(t));b*=mix(1.,m,.50);b=mix(b,cl(t)*.7,.45*smoothstep(.08,.26,t.r-t.b));b=mix(b,vec3(.15,.12,.09),.34*gr);gR=mix(1.9,.8,clamp(m*.75-gr*.4,0.,1.));}
  else if(${is('rubber')}){b=mix(b*mix(1.,st,.6),vec3(.17,.14,.10),.16*smoothstep(1.2,.6,st)+.10*up);gK=.5;}
  else if(${is('paint')}){vec3 m=tri(t_steel,2.2);float ch=smoothstep(.07,.20,m.r-m.b),sc=smoothstep(.58,.74,lm(tri(t_skin,4.)));b=mix(vec3(L),b,.82)*.84*mix(1.,st,.74);b=mix(b,mix(vec3(lm(b)),b,.55)*1.25+.008,sc*.45);b=mix(b,cl(m)*vec3(.62,.46,.34),ch*.82);b=mix(b,vec3(.10,.078,.052),.12*up+.32*gr);gR=mix(.85,1.8,clamp(sc*.7+gr*.6+ch,0.,1.));gK=.35;gS=4.;}
  else if(${is('matte')}){b=mix(vec3(L),b,.80)*.94*mix(1.,st,.72)*mix(.88,1.05,fn);b=mix(b,vec3(.17,.13,.09),.20*gr);gK=.4;}
  if(f>=0&&!(f>=6&&f<=11))b*=.94;diffuseColor.rgb=b;`, {
  head: 'float gR,gK,gS;int gT;uniform mat3 normalMatrix;float gH(vec2 u){return gT==1?texture2D(t_weave,u).g:gT==2?1.-texture2D(t_skin,u).g:texture2D(t_road,u).g;}\n',
  rough: 'roughnessFactor=clamp(roughnessFactor*gR,.06,1.);',
  normal: 'if(gK>0.&&dot(vViewPosition,vViewPosition)<20.){const vec2 e=vec2(.004,0.);vec3 n=normalize(vON),a=vOP*gS,g=vec3(0.);if(tw.x>.02){float h=gH(a.zy);g+=tw.x*vec3(0.,gH(a.zy+e.yx)-h,gH(a.zy+e)-h);}if(tw.y>.02){float h=gH(a.xz);g+=tw.y*vec3(gH(a.xz+e)-h,0.,gH(a.xz+e.yx)-h);}if(tw.z>.02){float h=gH(a.xy);g+=tw.z*vec3(gH(a.xy+e)-h,gH(a.xy+e.yx)-h,0.);}normal=normalize(normalMatrix*(n-gK*(g-n*dot(g,n))))*(gl_FrontFacing?1.:-1.);}',
}];
const RG = { head: 'float gR=1.;\n', rough: 'roughnessFactor=clamp(roughnessFactor*gR,.06,1.);' };
// plastic without an atlas (batteries, cans of the cars): scuffs, dirt in the hollows, no weave
KIND.plastic = [['stain', 'skin'], 'vec3 b=diffuseColor.rgb;float st=lm(dt(tri(t_stain,2.4))),sc=smoothstep(.54,.70,lm(tri(t_skin,3.5))),gr=smoothstep(1.02,.45,st);b=mix(vec3(lm(b)),b,.84)*.80*mix(1.,st,.64);b=mix(b,mix(vec3(lm(b)),b,.55)*1.25+.008,.45*sc);b=mix(b,vec3(.085,.066,.045),.42*gr);gR=mix(.85,1.7,clamp(sc*.7+gr*.8,0.,1.));diffuseColor.rgb=b;', RG];
// the inside of cars. Two pictures hold three grey surfaces each (tools/forge/fabrics.py): hide = grain of leather, wear and cracks, walnut; rug = carpet, herringbone wool, corduroy.
// inside(which picture, which of its colours, tiles a metre, relief, code): h = the surface here (.5 in the middle), w = wear, st = stains; the relief is felt from the same picture
const inside = (pic, c, scale, deep, code) => [['stain', 'hide', 'rug'], `gR=1.;vec3 b=diffuseColor.rgb;float L=lm(b),st=lm(dt(tri(t_stain,1.7))),h=tri(t_${pic},${scale}).${c},w=tri(t_hide,1.3).g,up=smoothstep(.35,1.,normalize(vON).y);${code}diffuseColor.rgb=b;`, { head: `float gR=1.;uniform mat3 normalMatrix;float gH(vec2 u){return texture2D(t_${pic},u).${c};}\n`, rough: 'roughnessFactor=clamp(roughnessFactor*gR,.06,1.);',
  normal: `{float far=dot(vViewPosition,vViewPosition);if(far<16.){const vec2 e=vec2(.0016,0.);vec3 n=normalize(vON),a=vOP*${scale},g=vec3(0.);vec2 q;if(tw.x>.05){q=a.zy;float o=gH(q);g+=tw.x*vec3(0.,gH(q+e.yx)-o,gH(q+e)-o);}if(tw.y>.05){q=a.xz+.37;float o=gH(q);g+=tw.y*vec3(gH(q+e)-o,0.,gH(q+e.yx)-o);}if(tw.z>.05){q=a.xy+.71;float o=gH(q);g+=tw.z*vec3(gH(q+e)-o,gH(q+e.yx)-o,0.);}normal=normalize(normalMatrix*(n-${deep}*smoothstep(16.,4.,far)*(g-n*dot(g,n))))*(gl_FrontFacing?1.:-1.);}}` }];
KIND.leather = inside('hide', 'r', '3.', '1.5', 'float wo=smoothstep(.50,.80,w),cr=smoothstep(.62,.86,w)*smoothstep(.35,.60,h);b=mix(vec3(L),b,1.06)*mix(.66,1.12,h)*mix(1.,st,.26);b=mix(b,mix(vec3(lm(b)),b,.70)*1.55+.010,wo*.42);b=mix(b,mix(b,vec3(.42,.34,.25)*(.3+lm(b)*1.6),.5),cr*.6);gR=mix(.74,1.25,clamp(wo*.8+(1.-h)*.35,0.,1.));');
KIND.cloth = inside('rug', 'g', '3.4', '2.2', 'b=mix(vec3(L),b,.98)*mix(.48,1.34,h)*mix(1.,st,.34);b=mix(b,b*1.30+.008,up*.12+.25*smoothstep(.6,.85,w));');
KIND.cord = inside('rug', 'b', '2.6', '2.6', 'b=mix(vec3(L),b,1.02)*mix(.40,1.42,h)*mix(1.,st,.30);vec3 vn=normalize(vViewPosition);b*=1.+.7*pow(1.-abs(dot(normalize(normalMatrix*vON),vn)),3.);');      // ribbed velvet: lighter where one looks along it
KIND.carpet = inside('rug', 'r', '2.', '3.2', 'b=mix(vec3(L),b,.96)*mix(.30,1.55,h)*mix(1.,st,.45);b=mix(b,vec3(.30,.23,.15)*mix(.5,1.3,h),up*.30*smoothstep(.95,.45,st)+up*.06);');      // loops, sand trodden into them
KIND.plaid = inside('rug', 'g', '3.4', '2.', 'vec3 q=tw.x>.5?vOP.zyx:tw.y>.5?vOP.xzy:vOP;vec2 a=abs(fract(q.xy*15.)-.5),c=abs(fract(q.xy*15.+.5)-.5);float k=step(.27,a.x)*.5+step(.27,a.y)*.5,l=max(step(c.x,.035),step(c.y,.035));b=mix(b*.50,b*1.18,k);b=mix(b,vec3(lm(b)*1.9+.05),l*.55);b*=mix(.52,1.30,h)*mix(1.,st,.34);');
// veneer under lacquer: the grain runs across the car, on doors along it
KIND.wood = [['stain', 'hide', 'rug'], 'gR=1.;vec3 b=diffuseColor.rgb;float st=lm(dt(tri(t_stain,1.7))),g=texture2D(t_hide,vOP.xy*vec2(1.5,2.4)).b*tw.z+texture2D(t_hide,vOP.xz*vec2(1.5,2.4)).b*tw.y+texture2D(t_hide,vOP.zy*vec2(1.5,2.4)).b*tw.x,w=tri(t_hide,1.3).g;b*=mix(vec3(.24,.17,.13),vec3(1.62,1.48,1.28),smoothstep(.18,.84,g))*mix(1.,st,.20);gR=mix(.55,1.5,smoothstep(.62,.85,w));diffuseColor.rgb=b;', RG];
// castings of engines and parts: old paint, oil in the hollows, rust where the paint has gone. No weave: that is for cloth
KIND.part = [['stain', 'steel', 'skin'], 'vec3 b=diffuseColor.rgb,m=tri(t_steel,1.7);float L=lm(b),st=lm(dt(tri(t_stain,1.9)))*mix(1.,lm(dt(tri(t_stain,.6))),.5),ch=smoothstep(.06,.20,m.r-m.b),sc=smoothstep(.58,.74,lm(tri(t_skin,2.6))),oil=smoothstep(1.0,.40,st);b=mix(vec3(L),b,.82)*.80*mix(1.,st,.66)*mix(1.,lm(dt(m)),.35);b=mix(b,mix(vec3(lm(b)),b,.55)*1.25+.008,sc*.35);b=mix(b,cl(m)*vec3(.60,.42,.30),ch*.72);b=mix(b,vec3(.045,.036,.028),oil*.50+.18*smoothstep(-.2,-.9,normalize(vON).y));gR=mix(mix(1.,1.35,ch),.55,oil);diffuseColor.rgb=b;', RG];
// a sponge: holes
KIND.foam = [['stain', 'road'], 'vec3 b=diffuseColor.rgb;float po=clamp(smoothstep(.42,.30,lm(tri(t_road,2.)))+smoothstep(.40,.31,lm(tri(t_road,3.9)))*.6,0.,1.);b*=.84*mix(1.,lm(dt(tri(t_stain,1.9))),.6);diffuseColor.rgb=b*mix(vec3(1.),vec3(.40,.31,.24),po*.9);'];
KIND.flat = KIND.matte;
export function dress(m, kind) {
  if (!GRIT || !KIND[kind] || m.userData.look) return m; m.userData.look = kind; const [names, code, more] = KIND[kind], u = texU(...names), was = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); Object.assign(s.uniforms, u); s.vertexShader = 'varying vec3 vOP,vON;varying float vSk;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position;vON=normal;vSk=0.;\n#ifdef USE_SKINNING\nvSk=skinIndex.x>15.5?2.:1.;\n#endif'); s.fragmentShader = 'varying float vSk;' + decl(names) + GL + TRI + (more?.head || '') + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n{tw=pow(abs(normalize(vON)),vec3(5.));tw/=tw.x+tw.y+tw.z;${code}}`); if (more) s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + more.rough).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (more.normal || '')).replace('#include <opaque_fragment>', (more.last || '') + '\n#include <opaque_fragment>'); };
  m.customProgramCacheKey = function () { return 'grit' + kind + (was === T.Material.prototype.onBeforeCompile ? '' : key.call(this)); };
  m.clone = function () { const c = T.Material.prototype.clone.call(this); delete c.userData.look; return dress(c, kind); }; return m;
}
export const herdGLSL = `float isSkin=step(.5,vMtl);vec3 cw=dt(tri(t_weave,5.5)),sw=dt(tri(t_skin,2.4)),st2=dt(tri(t_stain,1.7));vec3 cc=diffuseColor.rgb*cw*st2,ss=diffuseColor.rgb*mix(vec3(1.),sw,1.)*st2*dt(tri(t_stain,4.6));diffuseColor.rgb=vMtl>2.5?diffuseColor.rgb*st2*1.1:vMtl>1.5?diffuseColor.rgb*mix(cl(tri(t_rusty,1.3))*2.6,vec3(lm(cl(tri(t_rusty,1.3))))*2.4,.25):mix(cc,ss,isSkin);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.21,.12)*st2,.45*smoothstep(.75,.0,vOP.y));`;
export function dressHerd(s) { if (!GRIT) return; Object.assign(s.uniforms, texU('weave', 'skin', 'stain', 'rusty')); s.vertexShader = 'attribute float mtl;varying float vMtl;varying vec3 vOP,vON;\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\nvOP=position;vON=normal;vMtl=mtl;'); s.fragmentShader = 'varying float vMtl;' + decl(['weave', 'skin', 'stain', 'rusty']) + GL + TRI + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n{tw=pow(abs(normalize(vON)),vec3(5.));tw/=tw.x+tw.y+tw.z;if(vLum<.1){${herdGLSL}}}`); }

/* ---------- the ground, rocks and plants ---------- */
export const groundDecl = GRIT ? '\n' + decl(['earth', 'pebble', 'ripple', 'road', 'stain']) + GL : '';
export const groundU = GRIT ? texU('earth', 'pebble', 'ripple', 'road', 'stain') : {};
export const rockGLSL = GRIT ? '{vec3 q=pow(abs(normalize(vWn)),vec3(4.));q/=q.x+q.y+q.z;vec3 e=texture2D(t_earth,vWp.zy*.55).rgb*q.x+texture2D(t_earth,vWp.xz*.55).rgb*q.y+texture2D(t_earth,vWp.xy*.55).rgb*q.z;diffuseColor.rgb=mix(vec3(lm(diffuseColor.rgb)),diffuseColor.rgb,.62)*dt(e)*.85;}' : '';
// dead cars (art/hulks.js): photographs from three sides by the car's own metres. vColor.a says how much paint there was; rust eats it from the edges of its flakes, runs down, and where it is worst the sheet has holes
export const hulkU = GRIT ? texU('rusty', 'rust', 'chips', 'steel') : {}, hulkDecl = GRIT ? decl(['rusty', 'rust', 'chips', 'steel']) + 'varying vec3 vHn;\n#define HT(t,s) (texture2D(t,vLp.zy*(s)).rgb*hq.x+texture2D(t,vLp.xz*(s)+.37).rgb*hq.y+texture2D(t,vLp.xy*(s)+.71).rgb*hq.z)\n' : '';
export const hulkGLSL = GRIT ? `{vec3 hq=pow(abs(normalize(vHn)),vec3(5.));hq/=hq.x+hq.y+hq.z;vec3 b=diffuseColor.rgb,ch=HT(t_chips,.55),r1=cl(HT(t_rusty,1.05)),r2=cl(HT(t_rust,.62)),st=HT(t_stain,.41);float big=lm(HT(t_stain,.17)),sheet=step(.2,vColor.a),paint=clamp(vColor.a,0.,1.)*sheet;
  float flake=lm(ch)*.55+big*.55+(paint-.5)*.62,keep=smoothstep(.50,.60,flake)*step(.52,vColor.a+.2),edge=smoothstep(.40,.50,flake)*(1.-keep);
  vec3 ru=mix(r1,r2,.45);ru=mix(vec3(lm(ru)),ru,.80)*vec3(1.05,.86,.74)*1.35*dt(st);ru=mix(ru,ru*vec3(.42,.36,.34),smoothstep(.55,.30,big));vec3 pa=b*dt(st)*mix(.75,1.1,lm(ch));pa=mix(pa,pa*vec3(.72,.55,.42),smoothstep(.62,.45,lm(HT(t_rusty,.4))*1.6));
  vec3 inn=b*dt(HT(t_steel,1.3))*mix(vec3(1.),ru*3.,.45);vec3 o=mix(ru,pa,keep);o=mix(o,ru*.55,edge*.7);o=mix(inn,o,smoothstep(.55,.62,vColor.a+.0));if(vColor.a>.4&&vColor.a<.51)o=mix(inn,ru*.62,.55);
  float hole=lm(HT(t_stain,.93))*.6+lm(HT(t_rust,1.7))*.5+smoothstep(.75,.1,vLp.y)*.10;if(sheet>.5&&hole>.80)discard;o*=1.-.65*smoothstep(.70,.80,hole)*sheet;
  o=mix(o,vec3(.31,.24,.165)*dt(st),smoothstep(.35,.95,normalize(vWn).y)*.42*smoothstep(.35,.6,big)+.38*smoothstep(.45,.0,vLp.y)*smoothstep(.3,.6,lm(st)));diffuseColor.rgb=o;}` : '';

// the washable, scratchable skin of car panels (mods/work.js): photo rust and flaking paint where it had noise, or one flat colour with cut-out rust
export const panelU = GRIT ? texU('chips', 'rusty', 'rust', 'stain') : {};
export const panelDecl = GRIT ? '\n' + decl(['chips', 'rusty', 'rust', 'stain']) + GL + 'vec3 tw;vec3 tri(sampler2D t,float s){return texture2D(t,kP.zy*s).rgb*tw.x+texture2D(t,kP.xz*s+.37).rgb*tw.y+texture2D(t,kP.xy*s+.71).rgb*tw.z;}\n' : '';
export function panelGLSL(c) {
  if (GRIT) return c.replace('col=mix(col,rc*1.25,stain);col=mix(col,rc,ru);', `tw=pow(abs(normalize(kNo)),vec3(5.));tw/=tw.x+tw.y+tw.z;vec3 ch=tri(t_chips,.62),rp=tri(t_rusty,.85),st=dt(tri(t_stain,.7));float flake=smoothstep(.66,.44,lm(ch)),big=smoothstep(.50,.64,rp.r*1.1-rp.b*.50+(1.-kH)*.20+a.g*.30);
    rc=mix(cl(tri(t_rust,.9))*.62,cl(rp)*.85,.55);col=mix(vec3(lm(col)),col,1.14)*mix(vec3(1.),st,.34)*mix(.92,1.05,lm(ch));col=mix(col,vec3(.30,.27,.24)*lm(ch)*1.3,smoothstep(.35,.0,abs(flake-.5))*.6);ru=max(ru,max(flake*.9,big*.95));col=mix(col,rc*1.3,stain);col=mix(col,rc,ru);kHt=(1.-ru)*.0011+ru*lm(rp)*.0016;`);
  return c;
}

/* ---------- the finished picture goes through one more pass ---------- */
const QUAD = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const HEAD = 'uniform sampler2D tC,tD;uniform vec2 uPx;uniform float uNear,uFar,uTan,uAsp,uT;varying vec2 vUv;float zz(vec2 u){float d=texture2D(tD,u).r;return uNear*uFar/(uFar-d*(uFar-uNear));}vec3 pos(vec2 u){float z=zz(u);return vec3((u*2.-1.)*vec2(uTan*uAsp,uTan)*z,-z);}float lm(vec3 a){return dot(a,vec3(.3,.59,.11));}float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}\n';
// Shadows where things touch, at half size: how dark (r) and how far away (g). Each of 4 x 4 neighbours looks in other directions; GRITF averages exactly those 16 (only at the same distance), so no speckle is left.
const TOUCHF = HEAD + `
  vec2 mid(vec2 u){return (floor(u/uPx)+.5)*uPx;}                    // the middle of a full-size pixel: between two of them the distance jumps from row to row
  void main(){vec2 uv=mid(vUv);float z=zz(uv),k=0.;
    if(z<60.){vec3 p=pos(uv),n=normalize(cross(dFdx(p),dFdy(p)));vec2 g=mod(floor(gl_FragCoord.xy),4.);float o=0.,R=clamp(.38/(z*uTan),.004,.10),a=(g.x+g.y*4.)/16.*6.283;for(int i=0;i<12;i++){float t=(float(i)+.5)/12.,an=a+float(i)*2.4;vec2 q=mid(uv+vec2(cos(an)/uAsp,sin(an))*R*t);vec3 d=pos(q)-p;float l=length(d);o+=max(dot(d,n)/(l+.001)-.12,0.)*smoothstep(.75,.15,l);}k=clamp(o/12.*1.6,0.,.55)*smoothstep(60.,25.,z);}
    gl_FragColor=vec4(k,z,0.,1.);}`;
export const hush = { value: 0 };                                       // 1: no desert dust in the air and on the horizon. The unmade world is black
export const plain = { value: 0 };                                      // 1: thick fog of the plain kind, nothing may shine through from behind
// In two halves for the picture that is mixed out of many (aa.js): what depends on how far things are belongs to each single one, the rest to the mixture. ONE and TWO say which halves are in.
const GRITF = 'uniform sampler2D tA,tF,tS;uniform float uHush,uPlain;' + HEAD + `
  float veil(vec2 u){vec2 s=vec2(textureSize(tF,0)),c=floor(u*s+.5);return .25*(texture2D(tF,(c+vec2(-1.,-1.))/s).a+texture2D(tF,(c+vec2(1.,-1.))/s).a+texture2D(tF,(c+vec2(-1.,1.))/s).a+texture2D(tF,(c+vec2(1.,1.))/s).a);}      // the 16 neighbours together, or their grain shows
  void main(){vec2 uv=vUv;vec3 c=textureLod(tS,uv,0.).rgb,bl=textureLod(tC,uv,3.).rgb*.45+textureLod(tC,uv,4.).rgb*.35+textureLod(tC,uv,5.).rgb*.3;
    #ifdef ONE
    float z=zz(uv);bool sky=z>uFar*.9;float open=(1.-veil(uv))*(1.-uPlain);                  // open: how much of what stands there is not hidden by fog
    if(z<60.){vec2 s=vec2(textureSize(tA,0)),a=floor(uv*s-1.5)+.5;float o=0.,k=0.;for(int i=0;i<16;i++){vec2 t=texture2D(tA,(a+vec2(float(i%4),float(i/4)))/s).rg;float w=max(1.-abs(t.g-z)/(z*.06),0.)+1e-4;o+=t.r*w;k+=w;}c*=1.-o/k*open;}
    float far=sky?0.:smoothstep(60.,900.,z);vec3 dust=vec3(.82,.73,.59);c=mix(c,dust*(.35+.75*lm(bl)),far*.24*(1.-uHush)*open);
    if(sky){float h=uv.y;c=mix(c,vec3(lm(c))*vec3(1.03,1.0,.94),.24*open);c=mix(c,mix(dust*1.05,vec3(.12,.17,.27),uHush),smoothstep(.85,.42,h)*.30*open);}
    #endif
    #ifdef TWO
    float bk=smoothstep(.50,.95,lm(bl));c+=bl*bk*.10;
    float l=lm(c);c=mix(vec3(l),c,.92);c.b=min(c.b,mix(c.b,max(c.r,c.g)*1.02,.8));c=mix(c,c*c*(3.-2.*c),.38);l=lm(c);
    c*=mix(vec3(1.0,.985,.93),vec3(1.03,1.0,.94),smoothstep(.10,.62,l));c+=vec3(.018,.020,.016)*(1.-l);
    vec2 v=(uv-.5)*vec2(1.,.9);c*=1.-dot(v,v)*.55;
    #ifdef ONE
    c+=(hh(gl_FragCoord.xy+fract(uT)*91.)-.5)*.008;      // a picture that has come to rest is not made to crawl again
    #endif
    vec2 g=mod(gl_FragCoord.xy,4.);float b=mod(g.x+mod(g.y,2.)*2.+floor(g.y/2.),4.)/4.+mod(floor(g.x/2.)+floor(g.y/2.)*2.,4.)/16.;c=floor(c*220.+b)/220.;
    #endif
    gl_FragColor=vec4(c,1.);
    #ifndef TWO
    gl_FragColor.a=textureLod(tS,uv,0.).a;      // under 1 where rain or snow falls, see aa.js
    #endif
    }`;
// The last picture, small: what a drop on a windscreen shows upside down (art/screenfilm.js). Only made while somebody asks for it: want counts the pictures.
export const lens = { tex: { value: null }, on: { value: 0 }, size: { value: new T.Vector2(1, 1) }, want: 0 }; let small = null, copy;
let rt = null, at = null, quad, touch, grit, grit1, grit2, qs, qc, u;
export const air = { on: null };                                              // the fog with a body (mods/fog.js): { scene, before(renderer, target, camera), after() }
let edge = 2;                                                                    // how often edges are sampled: 4 costs 5 ms a picture on an M4, 2 next to nothing
export function sizeFor(renderer, h, lines = 1200, ease = 1) { edge = lines > 1200 && ease > .9 ? 4 : 2; renderer.setPixelRatio(Math.min(devicePixelRatio, lines / h) * ease); }                  // lines: how many the picture is drawn with (menu: Picture); the screen stretches it to fit
const sz = new T.Vector2();
// What f prepares is meant for the big picture: shaders depend on what they are drawn into.
export function asPicture(r, f) { if (GRIT && !rt) return false; const w = r.getRenderTarget(); if (GRIT) r.setRenderTarget(rt); try { f(); } finally { r.setRenderTarget(w); } return true; }
// ctx: { aa: 0..3 (aa.js), origin: how far the world has slid, steady: what moves by itself }
export function present(r, scene, camera, ctx) {
  if (!GRIT) return r.render(scene, camera); r.getDrawingBufferSize(sz);
  if (!rt) { u = { tF: { value: null }, none: { value: new T.DataTexture(new Uint8Array(4), 1, 1) }, tA: { value: null }, tC: { value: null }, tS: { value: null }, tD: { value: null }, uPx: { value: new T.Vector2() }, uNear: { value: 1 }, uFar: { value: 1 }, uTan: { value: 1 }, uAsp: { value: 1 }, uT: { value: 0 }, uHush: hush, uPlain: plain }; [touch, grit, grit1, grit2] = [[TOUCHF, {}], [GRITF, { ONE: 1, TWO: 1 }], [GRITF, { ONE: 1 }], [GRITF, { TWO: 1 }]].map(([f, defines]) => new T.ShaderMaterial({ defines, uniforms: u, vertexShader: QUAD, fragmentShader: f, depthTest: false, depthWrite: false, toneMapped: false })); quad = new T.Mesh(new T.PlaneGeometry(2, 2), grit); quad.frustumCulled = false; qs = new T.Scene(); qs.add(quad); qc = new T.Camera(); }
  if (!rt || rt.width !== sz.x || rt.height !== sz.y || rt.samples !== edge) { rt?.dispose(); at?.dispose(); at = new T.WebGLRenderTarget(Math.ceil(sz.x / 2), Math.ceil(sz.y / 2), { type: T.HalfFloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false }); rt = new T.WebGLRenderTarget(sz.x, sz.y, { samples: edge, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, depthTexture: new T.DepthTexture(sz.x, sz.y, T.UnsignedIntType) }); rt.isXRRenderTarget = true; rt.texture.colorSpace = T.SRGBColorSpace; rt.texture.internalFormat = 'RGBA8'; u.tC.value = rt.texture; u.tD.value = rt.depthTexture; u.tA.value = at.texture; u.uPx.value.set(1 / sz.x, 1 / sz.y); }
  const fog = air.on?.scene === scene ? air.on : null, aa = ctx?.aa | 0; fog?.before(r, rt, camera); if (aa === 3) lean(camera, sz.x, sz.y); else forget(); r.setRenderTarget(rt); r.render(scene, camera); if (aa === 3) upright(camera); fog?.after(); u.none.value.needsUpdate = !u.tF.value; u.tF.value = fog?.small || u.none.value; u.uNear.value = camera.near; u.uFar.value = camera.far; u.uTan.value = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); u.uAsp.value = camera.aspect; u.uT.value = performance.now() / 1000; const draw = (m, to) => { quad.material = m; r.setRenderTarget(to); r.render(qs, qc); }; if (lens.want > 0) { lens.want--; if (!small) { small = new T.WebGLRenderTarget(384, 216, { depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }); copy = new T.ShaderMaterial({ uniforms: { tC: u.tC }, vertexShader: QUAD, fragmentShader: 'varying vec2 vUv;uniform sampler2D tC;void main(){gl_FragColor=vec4(texture2D(tC,vUv).rgb,1.);}', depthTest: false, depthWrite: false, toneMapped: false }); lens.tex.value = small.texture; } draw(copy, small); lens.on.value = 1; lens.size.value.copy(sz); } else lens.on.value = 0; draw(touch, at); u.tS.value = aa === 1 || aa === 2 ? smooth(r, rt, aa) : rt.texture; if (aa !== 3) return draw(grit, null);
  const one = between(sz.x, sz.y); draw(grit1, one); u.tS.value = settle(r, one, rt.depthTexture, camera, { origin: ctx.origin, scene, ...ctx.steady?.() }); draw(grit2, null);
}

/* ---------- instruments ---------- */
if (GRIT) document.head.append(Object.assign(document.createElement('style'), { textContent: `
body{font-family:"DIN Condensed","Bahnschrift","Arial Narrow",Impact,sans-serif!important;text-transform:uppercase;letter-spacing:.06em;font-stretch:condensed}
#gauges .body,#gauges .far,#gear,#errands,#purse,#coach,#held,#step,#bugnote,#slots>div,#dances{background:linear-gradient(#0000,#0005),url(${rusty}) center/260px,#443!important;background-blend-mode:multiply,luminosity!important;border-radius:1px!important;box-shadow:inset 0 0 0 1px #0009,inset 0 1px 0 1px #ffffff2e,0 2px 7px #000a!important;color:#e9dcc0!important;text-shadow:0 1px 1px #000!important}
#gauges .body::before,#gauges .far::before,#held::before{content:"";position:absolute;inset:4px;pointer-events:none;background:radial-gradient(circle at 3px 3px,#c9bda3 0 1px,#1a1512 1.6px 3px,#0000 3.4px) 0 0/calc(100% - 6px) calc(100% - 6px)}
#slots{background:none!important;gap:3px!important}#slots>div.lit{box-shadow:inset 0 0 0 2px #d8a13a,0 2px 7px #000a!important}#slots small{font:700 13px/1 "DIN Condensed","Arial Narrow",sans-serif!important;color:#d8c8a4!important}#slots b{font:700 18px/1 "DIN Condensed","Arial Narrow",sans-serif!important}
#gauges u{border-radius:0!important;background:#0c0a08!important;box-shadow:0 0 0 1px #0008}#gauges i{border-radius:0!important;background:#c8b48a}#gauges .far i{background:#a8432a!important}#gauges .far b{border-radius:0!important;width:5px!important;height:18px!important;border:0!important;margin-left:-2px!important;top:-5px!important;background:#e2572e!important}#gauges .far s{border-radius:0!important}
#gauges .far strong,#held strong{font-size:21px!important;font-weight:700!important}#gauges .far small{font-size:16px!important}#toast{font-size:25px!important;font-weight:700!important;line-height:1.15!important;color:#f0e2c2}
kbd{border-radius:1px!important;background:#d9c79c!important;color:#1b1511!important;font:700 15px/19px "DIN Condensed","Arial Narrow",sans-serif!important}#dot{width:4px!important;height:4px!important;margin:-2px!important}` }));
