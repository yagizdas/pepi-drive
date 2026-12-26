// How the game looks: photographs laid over every model from three sides (they have no uv), rust and dust in the paint, one last pass over the finished picture, riveted instruments.
// The pictures in src/tex are cut from CC0 materials (docs/CREDITS.md). Turn GRIT off to see the plain colours underneath.
import * as T from 'three';
import earth from './tex/earth.jpg'; import pebble from './tex/pebble.jpg'; import ripple from './tex/ripple.jpg'; import road from './tex/road.jpg'; import stain from './tex/stain.jpg'; import weave from './tex/weave.jpg'; import skin from './tex/skin.jpg'; import steel from './tex/steel.jpg'; import chips from './tex/chips.jpg'; import rusty from './tex/rusty.jpg'; import rust from './tex/rust.jpg'; import peel from './tex/peel.jpg'; import burnt from './tex/burnt.jpg'; import corru from './tex/corru.jpg';
export const GRIT = true;
// The game keeps a dozen lamps (headlights, torches, muzzle flash) in every shader, because adding one later would mean building all shaders again. Unlit ones are skipped whole (a fifth of the graphics time), those out of reach nearly so.
T.ShaderChunk.lights_fragment_begin = T.ShaderChunk.lights_fragment_begin.replace(/(get(?:Point|Spot)LightInfo\( (\w+),[\s\S]*?)(RE_Direct\( directLight[^;]*;)/g, 'if ( $2.color != vec3( 0.0 ) ) { $1if ( directLight.visible ) $3 }')
  .replace(/(getDirectionalLightInfo\([^;]*;)([\s\S]*?RE_Direct\( directLight[^;]*;)/, '$1 if ( dot( geometryNormal, directLight.direction ) > 0.0 ) {$2 }');            // turned away from the sun: neither its light nor its shadow is worked out, both would come to nothing
const src = { earth, pebble, ripple, road, stain, weave, skin, steel, chips, rusty, rust, peel, burnt, corru }, tx = {};
export const tex = n => { if (!tx[n]) { const t = tx[n] = new T.TextureLoader().load(src[n]); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; } return tx[n]; };       // raw numbers: the shaders below decide what they mean
export const texU = (...l) => Object.fromEntries(l.map(n => ['t_' + n, { value: tex(n) }]));
const decl = l => l.map(n => `uniform sampler2D t_${n};`).join('');
// dt(): a photo turned into "lighter or darker than its own average"; c(): the photo's colours
export const GL = 'vec3 dt(vec3 a){return mix(vec3(1.),pow(max(a*2.,0.),vec3(2.)),.8);}vec3 cl(vec3 a){return pow(a,vec3(2.2));}float lm(vec3 a){return dot(a,vec3(.3,.59,.11));}\n';
const TRI = 'varying vec3 vOP,vON;vec3 tw;vec3 tri(sampler2D t,float s){return texture2D(t,vOP.zy*s).rgb*tw.x+texture2D(t,vOP.xz*s+.37).rgb*tw.y+texture2D(t,vOP.xy*s+.71).rgb*tw.z;}\n';
const KIND = {
  paint: [['chips', 'rusty', 'rust', 'stain'], `vec3 ch=tri(t_chips,.72),pc=diffuse*mix(vec3(1.),vec3(lm(vColor.rgb)/.75),.35);float bare=smoothstep(.62,.40,lm(ch))+smoothstep(.52,.30,lm(vColor.rgb)/max(lm(vec3(1.)),.01))*.55;float wash=lm(tri(t_stain,.55)),low=smoothstep(.75,.25,vOP.y);
    bare=clamp(max(bare,smoothstep(.62,.95,lm(tri(t_rusty,.31).rgb*vec3(2.2,.6,.2))*1.6+low*.35)),0.,1.);vec3 ru=cl(tri(t_rusty,1.1))*.9;ru=mix(ru,cl(tri(t_rust,.8))*.7,.5);
    vec3 p=pc*dt(vec3(wash))*mix(.72,1.12,lm(ch));p=mix(p,vec3(.30,.215,.125)*dt(vec3(wash)),low*.62+.10);diffuseColor.rgb=mix(p,ru,bare);`],
  // painted sheet metal that keeps its own colour (paint is for cars: there the colour is the material's)
  enamel: [['chips', 'rusty', 'stain'], `vec3 ch=tri(t_chips,.72);float wash=lm(tri(t_stain,.55)),low=smoothstep(.5,.0,vOP.y),bare=clamp(smoothstep(.50,.34,lm(ch))+low*smoothstep(.3,.6,wash)*.5,0.,1.);
    vec3 p=diffuseColor.rgb*dt(vec3(wash))*mix(.82,1.12,lm(ch));p=mix(p,vec3(.24,.18,.115)*dt(vec3(wash)),low*.4+.05);diffuseColor.rgb=mix(p,cl(tri(t_rusty,1.1))*.8,bare);`],
  metal: [['steel', 'rusty'], `vec3 s=tri(t_steel,1.6);vec3 rr=cl(tri(t_rusty,1.3));float k=smoothstep(.10,.34,rr.r-rr.b);diffuseColor.rgb=mix(diffuseColor.rgb*dt(s)*.62,rr*.8,k*.62);`],
  scrap: [['steel', 'rusty', 'rust'], `vec3 rr=cl(tri(t_rusty,1.05)),q=mix(rr*1.5,cl(tri(t_rust,.9))*1.3,.35)*1.6;float pa=smoothstep(.40,.62,tri(t_rust,.31).g*1.6);q=mix(vec3(lm(q)),q,.62)*mix(vec3(.92,.90,.86),vec3(1.02,.90,.76),pa);diffuseColor.rgb*=q;`],
  matte: [['stain', 'weave'], `vec3 g=dt(tri(t_stain,1.3));float f=lm(dt(tri(t_weave,3.)));diffuseColor.rgb*=mix(vec3(1.),g,.9)*mix(1.,f,.35)*.86;`],
  skin: [['skin', 'weave', 'stain'], `float w=lm(tri(t_skin,5.)),g=lm(tri(t_stain,4.3)),g2=lm(tri(t_stain,11.));vec3 sk=diffuseColor.rgb*vec3(.80,.66,.56)*mix(vec3(1.),dt(vec3(w)),.75);
    if(vSk>.5){float dirt=smoothstep(.50,.62,g+(g2-.5)*.6)*mix(1.,.45,smoothstep(-.05,-.062,vOP.z));sk=mix(sk,sk*vec3(.42,.34,.27),dirt*.75);sk*=mix(1.,.55,smoothstep(.045,.10,vOP.z));
    float band=smoothstep(.0035,.0,abs(fract(vOP.z*62.+vOP.x*9.)-.5)/62.-.0058);float wrap=step(-.036,vOP.z)*step(vOP.z,-.008+(g2-.5)*.012);
    float sz=vOP.z+.078+(g2-.5)*.004+vOP.x*.03,ring=smoothstep(.0062,.0030,abs(sz)),lip=smoothstep(.0022,.0,abs(abs(sz)-.0052))*smoothstep(.35,.6,g);          // the mark round both wrists: where the cuffs of the last machine close (art/hands.js SCAR)
    sk=mix(sk,mix(vec3(lm(sk)),sk,.80)*1.16,ring*(.12+.45*g));sk=mix(sk,sk*vec3(.80,.60,.54),lip*.42);
    vec3 cl2=vec3(.36,.29,.20)*dt(tri(t_weave,14.))*mix(.45,1.,band)*mix(1.,.45,smoothstep(.45,.7,g));sk=mix(sk,cl2,wrap);
    vec3 sl=vec3(.105,.083,.062)*dt(tri(t_weave,7.))*dt(vec3(g));sk=mix(sk,sl,step(1.5,vSk));}
    diffuseColor.rgb=sk;`],
  rubber: [['stain'], `vec3 g=tri(t_stain,2.);diffuseColor.rgb=mix(diffuseColor.rgb*dt(g),vec3(.21,.15,.09),.30*smoothstep(.4,.7,lm(g)));`],
};
// walls: flaking paint, long rust and rain streaks, sand up to the knees
KIND.wall = [['chips', 'rusty', 'stain', 'steel'], `vec3 st=dt(tri(t_stain,.33)),ch=tri(t_chips,.27),rr=cl(tri(t_rusty,.45));float side=1.-tw.y,fl=smoothstep(.60,.42,lm(ch))*side;vec2 sq=vec2((abs(vON.x)>abs(vON.z)?vOP.z:vOP.x)*1.7,vOP.y*.10);float run=smoothstep(.50,.72,texture2D(t_stain,sq).g)*side;
    vec3 b=diffuseColor.rgb;b=mix(vec3(lm(b)),b,.80)*vec3(.90,.84,.75)*mix(vec3(1.),st,.85);b=mix(b,vec3(.27,.235,.20)*dt(tri(t_steel,.6)),fl*.75);b*=mix(vec3(1.),vec3(.62,.50,.40),run*.75);b=mix(b,rr*.8,smoothstep(.16,.34,rr.r-rr.b)*side*.20);b=mix(b,vec3(.42,.30,.18)*st,side*smoothstep(.75,.0,vOP.y)*.40);diffuseColor.rgb=b;`];
KIND.pave = [['stain', 'road', 'earth'], `vec3 st=dt(tri(t_stain,.21)),gr=dt(tri(t_road,.6)),cr=dt(tri(t_earth,.17));diffuseColor.rgb*=vec3(.80,.76,.70)*st*mix(vec3(1.),gr,.6)*mix(vec3(1.),cr,.55);`];
// small things: the same dirt, finer, and wood that looks like it was once a tree
KIND.prop = [['stain', 'skin', 'steel'], `vec3 b=diffuseColor.rgb,st=dt(tri(t_stain,3.1)),gr=dt(vec3(texture2D(t_skin,vec2(vOP.x*9.+vOP.y*7.,vOP.z*1.1)).g)),me=dt(tri(t_steel,2.6));float wood=smoothstep(.02,.10,b.r-b.g)*smoothstep(.0,.05,b.g-b.b)*step(b.r,.62);b=mix(vec3(lm(b)),b,.84)*.92;diffuseColor.rgb=b*mix(vec3(1.),st,.75)*mix(mix(vec3(1.),me,.45),gr*gr*vec3(.80,.74,.70),wood);`];
KIND.flat = KIND.matte;
// something as big as a house block, black and cold: plates with seams and rivets, bare worn metal, frost on what lies flat, water that ran down for years. Pure yellow (no blue at all) becomes a worn pale slant. hullN: how polished it is here
KIND.hull = [['peel', 'burnt', 'corru', 'stain'], `float sd=1.-tw.y,u=abs(vON.x)>abs(vON.z)?vOP.z:vOP.x;vec3 b=diffuseColor.rgb;float hz=step(vColor.b,.002)*step(.3,vColor.r);b=mix(b,vec3(.020,.022,.025),hz);hz*=sd;
    b=mix(b,mix(vec3(.010,.011,.013),vec3(.20,.195,.17),smoothstep(.47,.53,fract((u+vOP.y)*.36))),hz);
    vec2 pc=vec2(u/3.1,vOP.y/7.4);pc.y+=.37*fract(sin(floor(pc.x*.5)*41.3)*97.);vec2 pf=abs(fract(pc)-.5),pw=vec2(3.1,7.4);float hh=fract(sin(dot(floor(pc),vec2(12.99,78.23)))*43758.5),seam=max(smoothstep(.07,.02,(.5-pf.x)*pw.x),smoothstep(.07,.02,(.5-pf.y)*pw.y))*sd,rib=step(.80,hh)*(1.-hz)*sd;vec2 rv=fract(vec2(u,vOP.y)/.42)-.5;float fw=fwidth(vOP.y)+fwidth(u),riv=smoothstep(.15,.10,length(rv))*max(step((.5-pf.x)*pw.x,.24),step((.5-pf.y)*pw.y,.24))*sd*(1.-hz)*smoothstep(.10,.03,fw);
    float big=lm(tri(t_stain,.031)),mid=lm(tri(t_stain,.12)),run=smoothstep(.40,.74,texture2D(t_stain,vec2(u*.21,vOP.y*.022)).g)*sd,pe=mix(lm(tri(t_peel,.23)),lm(tri(t_peel,.057)),.45),bu=lm(tri(t_burnt,.24)),co=texture2D(t_corru,vec2(u*.30,vOP.y*.10)).g;
    b*=(.72+.5*hh)*mix(1.,.45+1.1*co,rib);float bare=smoothstep(.34,.20,pe*.75+.08+(big-.5)*.35);b=mix(b,mix(vec3(.060,.066,.074),vec3(.070,.061,.054),smoothstep(.55,.8,mid))*(.5+bu),bare*.7*(1.-hz*.4));
    b=mix(b,vec3(.008,.009,.011),run*.6);b*=mix(1.,.30,seam*smoothstep(.5,.06,fw));b*=1.+riv*.6;float fr=smoothstep(.35,.9,vON.y)*smoothstep(.35,.6,mid+big*.4);b=mix(b,vec3(.17,.19,.21),fr*.55);
    hullN=clamp((1.-bare*.45)*(.30+.70*hh)*(1.-run*.4)*(1.-fr*.7),0.,1.)*mix(1.,.3,seam*smoothstep(.5,.06,fw));diffuseColor.rgb=b*mix(.65,1.05,big)*mix(.40,1.,smoothstep(-.7,.25,vON.y));`];
export function dress(m, kind) {
  if (!GRIT || !KIND[kind] || m.userData.look) return m; m.userData.look = kind; const [names, code] = KIND[kind], u = texU(...names), was = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); Object.assign(s.uniforms, u); s.vertexShader = 'varying vec3 vOP,vON;varying float vSk;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position;vON=normal;vSk=0.;\n#ifdef USE_SKINNING\nvSk=skinIndex.x>15.5?2.:1.;\n#endif'); s.fragmentShader = 'varying float vSk;float hullN=.5;' + decl(names) + GL + TRI + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n{tw=pow(abs(normalize(vON)),vec3(5.));tw/=tw.x+tw.y+tw.z;${code}}`); };
  m.customProgramCacheKey = function () { return 'grit' + kind + (was === T.Material.prototype.onBeforeCompile ? '' : key.call(this)); };
  m.clone = function () { const c = T.Material.prototype.clone.call(this); delete c.userData.look; return dress(c, kind); }; return m;
}
export const hull = m => dress(m, 'hull');
export const herdGLSL = `float isSkin=step(.5,vMtl);vec3 cw=dt(tri(t_weave,5.5)),sw=dt(tri(t_skin,2.4)),st2=dt(tri(t_stain,1.7));vec3 cc=diffuseColor.rgb*cw*st2,ss=diffuseColor.rgb*mix(vec3(1.),sw,1.)*st2*dt(tri(t_stain,4.6));diffuseColor.rgb=vMtl>2.5?diffuseColor.rgb*st2*1.1:vMtl>1.5?diffuseColor.rgb*mix(cl(tri(t_rusty,1.3))*2.6,vec3(lm(cl(tri(t_rusty,1.3))))*2.4,.25):mix(cc,ss,isSkin);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.21,.12)*st2,.45*smoothstep(.75,.0,vOP.y));`;
export function dressHerd(s) { if (!GRIT) return; Object.assign(s.uniforms, texU('weave', 'skin', 'stain', 'rusty')); s.vertexShader = 'attribute float mtl;varying float vMtl;varying vec3 vOP,vON;\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\nvOP=position;vON=normal;vMtl=mtl;'); s.fragmentShader = 'varying float vMtl;' + decl(['weave', 'skin', 'stain', 'rusty']) + GL + TRI + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n{tw=pow(abs(normalize(vON)),vec3(5.));tw/=tw.x+tw.y+tw.z;if(vLum<.1){${herdGLSL}}}`); }

/* ---------- the ground, rocks and plants ---------- */
export const groundDecl = GRIT ? '\n' + decl(['earth', 'pebble', 'ripple', 'road', 'stain']) + GL : '';
export const groundU = GRIT ? texU('earth', 'pebble', 'ripple', 'road', 'stain') : {};
export function groundGLSL(c) {
  if (GRIT) return c.replace('float u=vRoad.x,au=abs(u)', `
    {vec3 b2=mix(vec3(lm(base)),base,.78)*vec3(.98,.90,.82);vec3 e1=mix(vec3(1.),dt(texture2D(t_earth,P/3.7).rgb),.72),e2=dt(texture2D(t_earth,P.yx/17.3+.4).rgb),pb=dt(texture2D(t_pebble,P/5.1+.2).rgb),rr=dt(texture2D(t_ripple,P/6.3).rgb);
    float big=dt(texture2D(t_stain,P/61.).rgb).g;float hard=smoothstep(.34,.60,n0.r*.6+n1.r*.4+smoothstep(22.,6.,abs(vRoad.x))*.22);
    vec3 sand=b2*rr*mix(vec3(1.),pb,.45),clay=b2*vec3(.86,.80,.76)*mix(e1,vec3(1.),smoothstep(40.,160.,ds))*mix(vec3(1.),pb,.35);vec3 so=mix(sand,clay,hard)*mix(vec3(1.),e2,.55)*mix(.8,1.1,clamp(big,0.,1.5)/1.2);
    float steep=clamp(vDet.w,0.,1.)*smoothstep(.97,.72,nW.y);c=mix(so,rock*vec3(.9,.84,.8)*e1,steep);gH=0.;vec2 e=vec2(.012,0.);if(ds<70.&&hard>.001){float h0=(lm(e1)-.28)/.72;gE=vec2(lm(dt(texture2D(t_earth,(P+e.xy)/3.7).rgb))-h0,lm(dt(texture2D(t_earth,(P+e.yx)/3.7).rgb))-h0)/e.x*.013*hard;}}
    float u=vRoad.x,au=abs(u)`).replace('c=mix(c,as,rd*(1.-cov));', `
      vec3 r1=dt(texture2D(t_road,P/1.9).rgb),r2=dt(texture2D(t_stain,P/9.7+.1).rgb),r3=dt(texture2D(t_earth,P/4.3+.6).rgb);as=mix(as,vec3(lm(as)),.3)*vec3(.98,.90,.80)*mix(vec3(1.),r1,mix(.5,.25,smoothstep(8.,45.,ds)))*mix(vec3(1.),r2,.8)*mix(vec3(1.),r3,.25+.45*wear);
      as=mix(as,base*.50*r1,.30*smoothstep(1.3,3.4,au)*smoothstep(.35,.65,n1.r));c=mix(c,as,rd*(1.-cov));`).replace('(.82+.25*n3.g),max(', '(.5+.25*n3.g)*dt(texture2D(t_stain,P/1.3).rgb),max(');
  return c;
}
export const rockGLSL = GRIT ? '{vec3 q=pow(abs(normalize(vWn)),vec3(4.));q/=q.x+q.y+q.z;vec3 e=texture2D(t_earth,vWp.zy*.55).rgb*q.x+texture2D(t_earth,vWp.xz*.55).rgb*q.y+texture2D(t_earth,vWp.xy*.55).rgb*q.z;diffuseColor.rgb=mix(vec3(lm(diffuseColor.rgb)),diffuseColor.rgb,.62)*dt(e)*.85;}' : '';

// the washable, scratchable skin of car panels (mods/work.js): photo rust and flaking paint where it had noise, or one flat colour with cut-out rust
export const panelU = GRIT ? texU('chips', 'rusty', 'rust', 'stain') : {};
export const panelDecl = GRIT ? '\n' + decl(['chips', 'rusty', 'rust', 'stain']) + GL + 'vec3 tw;vec3 tri(sampler2D t,float s){return texture2D(t,kP.zy*s).rgb*tw.x+texture2D(t,kP.xz*s+.37).rgb*tw.y+texture2D(t,kP.xy*s+.71).rgb*tw.z;}\n' : '';
export function panelGLSL(c) {
  if (GRIT) return c.replace('col=mix(col,rc*1.25,stain);col=mix(col,rc,ru);', `tw=pow(abs(normalize(kNo)),vec3(5.));tw/=tw.x+tw.y+tw.z;vec3 ch=tri(t_chips,.62),rp=tri(t_rusty,.85),st=dt(tri(t_stain,.7));float flake=smoothstep(.66,.44,lm(ch)),big=smoothstep(.50,.64,rp.r*1.1-rp.b*.50+(1.-kH)*.20+a.g*.30);
    rc=mix(cl(tri(t_rust,.9))*.62,cl(rp)*.85,.55);col=mix(vec3(lm(col)),col,1.12)*mix(vec3(1.),st,.8)*mix(.80,1.06,lm(ch));col=mix(col,vec3(.30,.27,.24)*lm(ch)*1.3,smoothstep(.35,.0,abs(flake-.5))*.6);ru=max(ru,max(flake*.9,big*.95));col=mix(col,rc*1.3,stain);col=mix(col,rc,ru);d*=1.;`.replace('d*=1.;', ''));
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
const GRITF = 'uniform sampler2D tA;uniform float uHush;' + HEAD + `
  void main(){vec2 uv=vUv;vec3 c=texture2D(tC,uv).rgb;float z=zz(uv);bool sky=z>uFar*.9;
    if(z<60.){vec2 s=vec2(textureSize(tA,0)),a=floor(uv*s-1.5)+.5;float o=0.,k=0.;for(int i=0;i<16;i++){vec2 t=texture2D(tA,(a+vec2(float(i%4),float(i/4)))/s).rg;float w=max(1.-abs(t.g-z)/(z*.06),0.)+1e-4;o+=t.r*w;k+=w;}c*=1.-o/k;}
    vec3 bl=textureLod(tC,uv,3.).rgb*.45+textureLod(tC,uv,4.).rgb*.35+textureLod(tC,uv,5.).rgb*.3;float bk=smoothstep(.50,.95,lm(bl));
    float far=sky?0.:smoothstep(60.,900.,z);vec3 dust=vec3(.82,.73,.59);c=mix(c,dust*(.35+.75*lm(bl)),far*.24*(1.-uHush));
    if(sky){float h=uv.y;c=mix(c,vec3(lm(c))*vec3(1.03,1.0,.94),.24);c=mix(c,mix(dust*1.05,vec3(.12,.17,.27),uHush),smoothstep(.85,.42,h)*.30);}
    c+=bl*bk*.10;
    float l=lm(c);c=mix(vec3(l),c,.92);c.b=min(c.b,mix(c.b,max(c.r,c.g)*1.02,.8));c=mix(c,c*c*(3.-2.*c),.38);l=lm(c);
    c*=mix(vec3(1.0,.985,.93),vec3(1.03,1.0,.94),smoothstep(.10,.62,l));c+=vec3(.018,.020,.016)*(1.-l);
    vec2 v=(uv-.5)*vec2(1.,.9);c*=1.-dot(v,v)*.55;
    c+=(hh(gl_FragCoord.xy+fract(uT)*91.)-.5)*.008;
    vec2 g=mod(gl_FragCoord.xy,4.);float b=mod(g.x+mod(g.y,2.)*2.+floor(g.y/2.),4.)/4.+mod(floor(g.x/2.)+floor(g.y/2.)*2.,4.)/16.;c=floor(c*220.+b)/220.;gl_FragColor=vec4(c,1.);}`;
let rt = null, at = null, quad, touch, grit, qs, qc, u;
let edge = 2;                                                                    // how often edges are sampled: 4 costs 5 ms a picture on an M4, 2 next to nothing
export function sizeFor(renderer, h, lines = 1200) { edge = lines > 1200 ? 4 : 2; renderer.setPixelRatio(Math.min(devicePixelRatio, lines / h)); }                  // lines: how many the picture is drawn with (menu: Picture); the screen stretches it to fit
const sz = new T.Vector2();
export function present(r, scene, camera) {
  if (!GRIT) return r.render(scene, camera); r.getDrawingBufferSize(sz);
  if (!rt) { u = { tA: { value: null }, tC: { value: null }, tD: { value: null }, uPx: { value: new T.Vector2() }, uNear: { value: 1 }, uFar: { value: 1 }, uTan: { value: 1 }, uAsp: { value: 1 }, uT: { value: 0 }, uHush: hush }; [touch, grit] = [TOUCHF, GRITF].map(f => new T.ShaderMaterial({ uniforms: u, vertexShader: QUAD, fragmentShader: f, depthTest: false, depthWrite: false, toneMapped: false })); quad = new T.Mesh(new T.PlaneGeometry(2, 2), grit); quad.frustumCulled = false; qs = new T.Scene(); qs.add(quad); qc = new T.Camera(); }
  if (!rt || rt.width !== sz.x || rt.height !== sz.y || rt.samples !== edge) { rt?.dispose(); at?.dispose(); at = new T.WebGLRenderTarget(Math.ceil(sz.x / 2), Math.ceil(sz.y / 2), { type: T.HalfFloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false }); rt = new T.WebGLRenderTarget(sz.x, sz.y, { samples: edge, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, depthTexture: new T.DepthTexture(sz.x, sz.y, T.UnsignedIntType) }); rt.isXRRenderTarget = true; rt.texture.colorSpace = T.SRGBColorSpace; rt.texture.internalFormat = 'RGBA8'; u.tC.value = rt.texture; u.tD.value = rt.depthTexture; u.tA.value = at.texture; u.uPx.value.set(1 / sz.x, 1 / sz.y); }
  r.setRenderTarget(rt); r.render(scene, camera); u.uNear.value = camera.near; u.uFar.value = camera.far; u.uTan.value = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); u.uAsp.value = camera.aspect; u.uT.value = performance.now() / 1000; quad.material = touch; r.setRenderTarget(at); r.render(qs, qc); quad.material = grit; r.setRenderTarget(null); r.render(qs, qc);
}

/* ---------- instruments ---------- */
if (GRIT) document.head.append(Object.assign(document.createElement('style'), { textContent: `
body{font-family:"DIN Condensed","Bahnschrift","Arial Narrow",Impact,sans-serif!important;text-transform:uppercase;letter-spacing:.06em;font-stretch:condensed}
#gauges .body,#gauges .far,#gear,#errands,#purse,#coach,#held,#step,#slots>div{background:linear-gradient(#0000,#0005),url(${rusty}) center/260px,#443!important;background-blend-mode:multiply,luminosity!important;border-radius:1px!important;box-shadow:inset 0 0 0 1px #0009,inset 0 1px 0 1px #ffffff2e,0 2px 7px #000a!important;color:#e9dcc0!important;text-shadow:0 1px 1px #000!important}
#gauges .body::before,#gauges .far::before,#held::before{content:"";position:absolute;inset:4px;pointer-events:none;background:radial-gradient(circle at 3px 3px,#c9bda3 0 1px,#1a1512 1.6px 3px,#0000 3.4px) 0 0/calc(100% - 6px) calc(100% - 6px)}
#slots{background:none!important;gap:3px!important}#slots>div.lit{box-shadow:inset 0 0 0 2px #d8a13a,0 2px 7px #000a!important}#slots small{font:700 13px/1 "DIN Condensed","Arial Narrow",sans-serif!important;color:#d8c8a4!important}#slots b{font:700 18px/1 "DIN Condensed","Arial Narrow",sans-serif!important}
#gauges u{border-radius:0!important;background:#0c0a08!important;box-shadow:0 0 0 1px #0008}#gauges i{border-radius:0!important;background:#c8b48a}#gauges .far i{background:#a8432a!important}#gauges .far b{border-radius:0!important;width:5px!important;height:18px!important;border:0!important;margin-left:-2px!important;top:-5px!important;background:#e2572e!important}#gauges .far s{border-radius:0!important}
#gauges .far strong,#held strong{font-size:21px!important;font-weight:700!important}#gauges .far small{font-size:16px!important}#toast{font-size:25px!important;font-weight:700!important;line-height:1.15!important;color:#f0e2c2}
kbd{border-radius:1px!important;background:#d9c79c!important;color:#1b1511!important;font:700 15px/19px "DIN Condensed","Arial Narrow",sans-serif!important}#dot{width:4px!important;height:4px!important;margin:-2px!important}` }));
