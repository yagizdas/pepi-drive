// Two looks for the same game, switched by ?look=grit or ?look=toon. Nothing here runs without it.
import * as T from 'three';
import earth from './tex/earth.jpg'; import pebble from './tex/pebble.jpg'; import ripple from './tex/ripple.jpg'; import road from './tex/road.jpg'; import stain from './tex/stain.jpg'; import weave from './tex/weave.jpg'; import skin from './tex/skin.jpg'; import steel from './tex/steel.jpg'; import chips from './tex/chips.jpg'; import rusty from './tex/rusty.jpg'; import rust from './tex/rust.jpg';
export const LOOK = new URLSearchParams(location.search).get('look') || '', GRIT = LOOK === 'grit', TOON = LOOK === 'toon';
const src = { earth, pebble, ripple, road, stain, weave, skin, steel, chips, rusty, rust }, tx = {};
export const tex = n => { if (!tx[n]) { const t = tx[n] = new T.TextureLoader().load(src[n]); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; } return tx[n]; };       // raw numbers: the shaders below decide what they mean
export const texU = (...l) => Object.fromEntries(l.map(n => ['t_' + n, { value: tex(n) }]));
const decl = l => l.map(n => `uniform sampler2D t_${n};`).join('');
// d(): a photo turned into "lighter or darker than its own average"; c(): the photo's colours
export const GL = 'vec3 dt(vec3 a){return pow(max(a*2.,0.),vec3(2.));}vec3 cl(vec3 a){return pow(a,vec3(2.2));}float lm(vec3 a){return dot(a,vec3(.3,.59,.11));}\n';
const TRI = 'varying vec3 vOP,vON;vec3 tw;vec3 tri(sampler2D t,float s){return texture2D(t,vOP.zy*s).rgb*tw.x+texture2D(t,vOP.xz*s+.37).rgb*tw.y+texture2D(t,vOP.xy*s+.71).rgb*tw.z;}\n';
const KIND = {
  paint: [['chips', 'rusty', 'rust', 'stain'], `vec3 ch=tri(t_chips,.72),pc=diffuse*mix(vec3(1.),vec3(lm(vColor.rgb)/.75),.35);float bare=smoothstep(.62,.40,lm(ch))+smoothstep(.52,.30,lm(vColor.rgb)/max(lm(vec3(1.)),.01))*.55;float wash=lm(tri(t_stain,.55)),low=smoothstep(.75,.25,vOP.y);
    bare=clamp(max(bare,smoothstep(.62,.95,lm(tri(t_rusty,.31).rgb*vec3(2.2,.6,.2))*1.6+low*.35)),0.,1.);vec3 ru=cl(tri(t_rusty,1.1))*.9;ru=mix(ru,cl(tri(t_rust,.8))*.7,.5);
    vec3 p=pc*dt(vec3(wash))*mix(.72,1.12,lm(ch));p=mix(p,vec3(.30,.215,.125)*dt(vec3(wash)),low*.62+.10);diffuseColor.rgb=mix(p,ru,bare);`],
  metal: [['steel', 'rusty'], `vec3 s=tri(t_steel,1.6);vec3 rr=cl(tri(t_rusty,1.3));float k=smoothstep(.10,.34,rr.r-rr.b);diffuseColor.rgb=mix(diffuseColor.rgb*dt(s)*.62,rr*.8,k*.62);`],
  scrap: [['steel', 'rusty', 'rust'], `vec3 rr=cl(tri(t_rusty,1.05));diffuseColor.rgb*=mix(rr*1.5,cl(tri(t_rust,.9))*1.3,.35)*1.6;`],
  matte: [['stain', 'weave'], `vec3 g=dt(tri(t_stain,1.3));float f=lm(dt(tri(t_weave,3.)));diffuseColor.rgb*=mix(vec3(1.),g,.9)*mix(1.,f,.35)*.86;`],
  skin: [['skin', 'weave', 'stain'], `float w=lm(tri(t_skin,5.)),g=lm(tri(t_stain,4.3)),g2=lm(tri(t_stain,11.));vec3 sk=diffuseColor.rgb*vec3(.80,.66,.56)*mix(vec3(1.),dt(vec3(w)),.75);
    if(vSk>.5){float dirt=smoothstep(.50,.62,g+(g2-.5)*.6);sk=mix(sk,sk*vec3(.42,.34,.27),dirt*.75);sk*=mix(1.,.55,smoothstep(.045,.10,vOP.z));
    float band=smoothstep(.0035,.0,abs(fract(vOP.z*62.+vOP.x*9.)-.5)/62.-.0058);float wrap=step(-.066,vOP.z)*step(vOP.z,-.012+(g2-.5)*.012);
    vec3 cl2=vec3(.36,.29,.20)*dt(tri(t_weave,14.))*mix(.45,1.,band)*mix(1.,.45,smoothstep(.45,.7,g));sk=mix(sk,cl2,wrap);
    vec3 sl=vec3(.105,.083,.062)*dt(tri(t_weave,7.))*dt(vec3(g));sk=mix(sk,sl,step(vOP.z,-.066));}
    diffuseColor.rgb=sk;`],
  rubber: [['stain'], `vec3 g=tri(t_stain,2.);diffuseColor.rgb=mix(diffuseColor.rgb*dt(g),vec3(.21,.15,.09),.30*smoothstep(.4,.7,lm(g)));`],
};
KIND.flat = KIND.matte;
export function dress(m, kind) {
  if (TOON && kind === 'paint') return flatPaint(m); if (!GRIT || !KIND[kind] || m.userData.look) return m; m.userData.look = kind; const [names, code] = KIND[kind], u = texU(...names), was = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); Object.assign(s.uniforms, u); s.vertexShader = 'varying vec3 vOP,vON;varying float vSk;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position;vON=normal;vSk=0.;\n#ifdef USE_SKINNING\nvSk=1.;\n#endif'); s.fragmentShader = 'varying float vSk;' + decl(names) + GL + TRI + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n{tw=pow(abs(normalize(vON)),vec3(5.));tw/=tw.x+tw.y+tw.z;${code}}`); };
  m.customProgramCacheKey = function () { return 'grit' + kind + (was === T.Material.prototype.onBeforeCompile ? '' : key.call(this)); };
  m.clone = function () { const c = T.Material.prototype.clone.call(this); delete c.userData.look; return dress(c, kind); }; return m;
}
export const herdGLSL = `float isSkin=step(.5,vMtl);vec3 cw=dt(tri(t_weave,5.5)),sw=dt(tri(t_skin,2.4)),st2=dt(tri(t_stain,1.7));vec3 cc=diffuseColor.rgb*cw*st2,ss=diffuseColor.rgb*mix(vec3(1.),sw,1.)*st2*dt(tri(t_stain,4.6));diffuseColor.rgb=mix(cc,ss,isSkin);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.21,.12)*st2,.45*smoothstep(.75,.0,vOP.y));`;
export function dressHerd(s) { if (!GRIT) return; Object.assign(s.uniforms, texU('weave', 'skin', 'stain')); s.vertexShader = 'attribute float mtl;varying float vMtl;varying vec3 vOP,vON;\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\nvOP=position;vON=normal;vMtl=mtl;'); s.fragmentShader = 'varying float vMtl;' + decl(['weave', 'skin', 'stain']) + GL + TRI + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>\n{tw=pow(abs(normalize(vON)),vec3(5.));tw/=tw.x+tw.y+tw.z;if(vLum<.1){${herdGLSL}}}`); }

/* ---------- the ground, rocks and plants ---------- */
export const groundDecl = GRIT ? '\n' + decl(['earth', 'pebble', 'ripple', 'road', 'stain']) + GL : '';
export const groundU = GRIT ? texU('earth', 'pebble', 'ripple', 'road', 'stain') : {};
export function groundGLSL(c) {
  if (GRIT) return c.replace('float u=vRoad.x,au=abs(u)', `
    {vec3 b2=mix(vec3(lm(base)),base,.78)*vec3(.98,.90,.82);vec3 e1=dt(texture2D(t_earth,P/3.7).rgb),e2=dt(texture2D(t_earth,P.yx/17.3+.4).rgb),pb=dt(texture2D(t_pebble,P/5.1+.2).rgb),rr=dt(texture2D(t_ripple,P/6.3).rgb);
    float big=dt(texture2D(t_stain,P/61.).rgb).g;float hard=smoothstep(.34,.60,n0.r*.6+n1.r*.4+smoothstep(22.,6.,abs(vRoad.x))*.22);
    vec3 sand=b2*rr*mix(vec3(1.),pb,.45),clay=b2*vec3(.86,.80,.76)*mix(e1,vec3(1.),smoothstep(40.,160.,ds))*mix(vec3(1.),pb,.35);vec3 so=mix(sand,clay,hard)*mix(vec3(1.),e2,.55)*mix(.8,1.1,clamp(big,0.,1.5)/1.2);
    float steep=clamp(vDet.w,0.,1.)*smoothstep(.97,.72,nW.y);c=mix(so,rock*vec3(.9,.84,.8)*e1,steep);gH=lm(e1)*.018*hard;}
    float u=vRoad.x,au=abs(u)`).replace('c=mix(c,as,rd*(1.-cov));', `
      vec3 r1=dt(texture2D(t_road,P/1.9).rgb),r2=dt(texture2D(t_stain,P/9.7+.1).rgb),r3=dt(texture2D(t_earth,P/4.3+.6).rgb);as=mix(as,vec3(lm(as)),.3)*vec3(.98,.90,.80)*mix(vec3(1.),r1,mix(.75,.35,smoothstep(8.,45.,ds)))*mix(vec3(1.),r2,.8)*mix(vec3(1.),r3,.25+.45*wear);
      as=mix(as,base*.50*r1,.30*smoothstep(1.3,3.4,au)*smoothstep(.35,.65,n1.r));c=mix(c,as,rd*(1.-cov));`).replace('(.82+.25*n3.g),max(', '(.5+.25*n3.g)*dt(texture2D(t_stain,P/1.3).rgb),max(');
  if (TOON) return c.replace('float u=vRoad.x,au=abs(u)', 'c=base*(n0.r+.10*n1.r>.56?.90:1.05);{float du=sin((P.x*.32+P.y*.95)*.55+n0.r*9.);c*=du>.93?.93:1.;}gH=0.;float u=vRoad.x,au=abs(u)').replace('c=mix(c,as,rd*(1.-cov));', 'as=n0.r*.6+n1.r*.4>.55?vec3(.115,.105,.115):vec3(.140,.128,.138);float ed=step(au,3.5+(n1.r-.5)*.25)*step(vWp.z,uEnd);as=mix(as,vec3(.05,.046,.055),pat*.6);c=mix(base*.80,c,step(4.1+(n1.r-.5)*.8,au));cov=step(.5,cov);rd=ed;c=mix(c,as,rd*(1.-cov));').replace(/amt=max\(smoothstep/, 'amt=1.2*max(smoothstep').replace('diffuseColor.rgb=c;', 'gH=0.;gSpec=0.;diffuseColor.rgb=c;');
  return c;
}
export const groundFlat = TOON ? 'gH=0.;' : '';
export const rockGLSL = GRIT ? '{vec3 q=pow(abs(normalize(vWn)),vec3(4.));q/=q.x+q.y+q.z;vec3 e=texture2D(t_earth,vWp.zy*.55).rgb*q.x+texture2D(t_earth,vWp.xz*.55).rgb*q.y+texture2D(t_earth,vWp.xy*.55).rgb*q.z;diffuseColor.rgb=mix(vec3(lm(diffuseColor.rgb)),diffuseColor.rgb,.62)*dt(e)*.85;}' : '';

// the washable, scratchable skin of car panels (mods/work.js): photo rust and flaking paint where it had noise, or one flat colour with cut-out rust
export const panelU = GRIT ? texU('chips', 'rusty', 'rust', 'stain') : {};
export const panelDecl = GRIT ? '\n' + decl(['chips', 'rusty', 'rust', 'stain']) + GL + 'vec3 tw;vec3 tri(sampler2D t,float s){return texture2D(t,kP.zy*s).rgb*tw.x+texture2D(t,kP.xz*s+.37).rgb*tw.y+texture2D(t,kP.xy*s+.71).rgb*tw.z;}\n' : '';
export function panelGLSL(c) {
  if (GRIT) return c.replace('col=mix(col,rc*1.25,stain);col=mix(col,rc,ru);', `tw=pow(abs(normalize(kNo)),vec3(5.));tw/=tw.x+tw.y+tw.z;vec3 ch=tri(t_chips,.62),rp=tri(t_rusty,.85),st=dt(tri(t_stain,.7));float flake=smoothstep(.66,.44,lm(ch)),big=smoothstep(.50,.64,rp.r*1.1-rp.b*.50+(1.-kH)*.20+a.g*.30);
    rc=mix(cl(tri(t_rust,.9))*.62,cl(rp)*.85,.55);col=mix(vec3(lm(col)),col,1.12)*mix(vec3(1.),st,.8)*mix(.80,1.06,lm(ch));col=mix(col,vec3(.30,.27,.24)*lm(ch)*1.3,smoothstep(.35,.0,abs(flake-.5))*.6);ru=max(ru,max(flake*.9,big*.95));col=mix(col,rc*1.3,stain);col=mix(col,rc,ru);d*=1.;`.replace('d*=1.;', ''));
  if (TOON) return '#include <color_fragment>\n{float n=sin(kP.z*3.1+sin(kP.y*5.+kP.x*2.)*1.6)+sin(kP.x*4.3+kP.y*6.1+sin(kP.z*4.7)*1.3)*.8+sin(kP.z*11.+kP.x*9.+kP.y*7.)*.25;vec3 p=mix(vec3(dot(diffuse,vec3(.333))),diffuse,1.6);p=mix(p*.30/max(dot(p,vec3(.333)),.02),vec3(.50,.27,.05),.35);float r=n-smoothstep(.55,.1,kH)*1.0;diffuseColor.rgb=r<-1.5?vec3(.34,.115,.045):r<-1.34?p*1.4:kH<.28?p*.70:p;kRo=.7;kMe=0.;kGl=0.;}';
  return c;
}

/* ---------- drawn light: three flat steps instead of a soft ramp ---------- */
if (TOON) {
  const C = T.ShaderChunk; C.lights_fragment_end += `
  { vec3 al=max(diffuseColor.rgb,vec3(.004)); vec3 dl=reflectedLight.directDiffuse/al*3.14159*.3183; float k=dot(dl,vec3(.3333)); float q=k<.16?.0:k<.5?.55:1.05; reflectedLight.directDiffuse*=k>.001?min(q/max(k,.02),6.):0.;
    float sp=dot(reflectedLight.directSpecular,vec3(.333)); reflectedLight.directSpecular=vec3(step(1.4,sp)*.5); reflectedLight.indirectDiffuse=al*vec3(.62,.66,.86)*dot(reflectedLight.indirectDiffuse/al,vec3(.3333))*1.15; reflectedLight.indirectSpecular*=.0; }\n`;
  C.color_fragment += `\n#ifdef USE_COLOR\n{ float a=max(max(diffuseColor.r,diffuseColor.g),diffuseColor.b); vec3 h=diffuseColor.rgb/max(a,.001); a=pow(a,1./2.2); a=pow((floor(a*9.)+.5)/9.,2.2); h=mix(vec3(dot(h,vec3(.333))),h,1.08); diffuseColor.rgb=max(h,0.)*a; }\n#endif\n`;
}

/* ---------- the finished picture goes through one more pass ---------- */
const QUAD = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const HEAD = 'uniform sampler2D tC,tD;uniform vec2 uPx;uniform float uNear,uFar,uTan,uAsp,uT;varying vec2 vUv;float zz(vec2 u){float d=texture2D(tD,u).r;return uNear*uFar/(uFar-d*(uFar-uNear));}vec3 pos(vec2 u){float z=zz(u);return vec3((u*2.-1.)*vec2(uTan*uAsp,uTan)*z,-z);}float lm(vec3 a){return dot(a,vec3(.3,.59,.11));}float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}\n';
const GRITF = HEAD + `
  void main(){vec2 uv=vUv;vec3 c=texture2D(tC,uv).rgb;float z=zz(uv);bool sky=z>uFar*.9;
    if(z<60.){vec3 p=pos(uv),n=normalize(cross(dFdx(p),dFdy(p)));float o=0.,R=clamp(.38/(z*uTan),.004,.10),a=hh(gl_FragCoord.xy)*6.283;for(int i=0;i<12;i++){float t=(float(i)+.5)/12.,an=a+float(i)*2.4;vec2 q=uv+vec2(cos(an)/uAsp,sin(an))*R*t;vec3 d=pos(q)-p;float l=length(d);o+=max(dot(d,n)/(l+.001)-.12,0.)*smoothstep(.75,.15,l);}c*=1.-clamp(o/12.*2.1,0.,.72)*smoothstep(60.,25.,z);}
    vec3 bl=textureLod(tC,uv,3.).rgb*.45+textureLod(tC,uv,4.).rgb*.35+textureLod(tC,uv,5.).rgb*.3;float bk=smoothstep(.50,.95,lm(bl));
    float far=sky?0.:smoothstep(60.,900.,z);vec3 dust=vec3(.80,.68,.50);c=mix(c,dust*(.35+.75*lm(bl)),far*.45);
    if(sky){float h=uv.y;c=mix(c,vec3(lm(c))*vec3(1.08,1.0,.86),.55);c=mix(c,dust*1.04,smoothstep(.95,.52,h)*.45);}
    c+=bl*bk*.20;
    float l=lm(c);c=mix(vec3(l),c,.80);c.b=min(c.b,mix(c.b,max(c.r,c.g)*1.02,.8));c=mix(c,c*c*(3.-2.*c),.55);l=lm(c);
    c*=mix(vec3(1.0,.985,.93),vec3(1.05,1.0,.90),smoothstep(.10,.62,l));c+=vec3(.018,.020,.016)*(1.-l);
    vec2 v=(uv-.5)*vec2(1.,.9);c*=1.-dot(v,v)*.95;
    c+=(hh(gl_FragCoord.xy+fract(uT)*91.)-.5)*.045;
    vec2 g=mod(gl_FragCoord.xy,4.);float b=mod(g.x+mod(g.y,2.)*2.+floor(g.y/2.),4.)/4.+mod(floor(g.x/2.)+floor(g.y/2.)*2.,4.)/16.;c=floor(c*40.+b)/40.;gl_FragColor=vec4(c,1.);}`;
const TOONF = HEAD + `
  vec3 nr(vec2 u){vec3 p=pos(u),a=pos(u+vec2(uPx.x,0.))-p,b=p-pos(u-vec2(uPx.x,0.)),c=pos(u+vec2(0.,uPx.y))-p,d=p-pos(u-vec2(0.,uPx.y));return normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));}
  void main(){vec2 uv=vUv;vec3 c=texture2D(tC,uv).rgb;float z=zz(uv);
    float w=mix(1.9,1.,smoothstep(4.,40.,z));vec2 x=vec2(uPx.x*w,0.),y=vec2(0.,uPx.y*w);float a=zz(uv+x),b=zz(uv-x),d=zz(uv+y),e=zz(uv-y);
    float nz=min(z,min(min(a,b),min(d,e)));float ed=smoothstep(.012,.03,max(abs(a+b-2.*z),abs(d+e-2.*z))/nz*clamp(abs(dot(nr(uv),normalize(pos(uv))))*2.6,.0,1.));
    vec3 n=nr(uv);float cr=max(1.-dot(n,nr(uv+x)),1.-dot(n,nr(uv+y)));cr=max(cr,max(1.-dot(n,nr(uv-x)),1.-dot(n,nr(uv-y))));cr=smoothstep(.22,.45,cr)*smoothstep(45.,18.,z);
    float line=max(ed*smoothstep(700.,120.,nz),cr*.8);
    float l=lm(c);c=mix(vec3(l),c,1.18);c=mix(c,c*c*(3.-2.*c),.25);if(z>uFar*.9){float k=uv.y;c=mix(c,mix(vec3(.99,.80,.55),vec3(.32,.66,.76),smoothstep(.48,.95,k)),.85);}else c=mix(c,vec3(.97,.80,.58),smoothstep(120.,900.,z)*.4);
    c=mix(c,vec3(.13,.07,.09),line);gl_FragColor=vec4(c,1.);}`;
let rt = null, quad, qs, qc, u;
export function sizeFor(renderer, w, h) { if (!GRIT) return false; const H = h * devicePixelRatio, f = Math.max(1, Math.round(H / 620)); renderer.setPixelRatio(devicePixelRatio / f); renderer.domElement.style.imageRendering = 'pixelated'; return true; }
const sz = new T.Vector2();
export function present(r, scene, camera) {
  if (!LOOK) return r.render(scene, camera); r.getDrawingBufferSize(sz);
  if (!rt) { u = { tC: { value: null }, tD: { value: null }, uPx: { value: new T.Vector2() }, uNear: { value: 1 }, uFar: { value: 1 }, uTan: { value: 1 }, uAsp: { value: 1 }, uT: { value: 0 } }; quad = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: u, vertexShader: QUAD, fragmentShader: GRIT ? GRITF : TOONF, depthTest: false, depthWrite: false, toneMapped: false })); quad.frustumCulled = false; qs = new T.Scene(); qs.add(quad); qc = new T.Camera(); }
  if (!rt || rt.width !== sz.x || rt.height !== sz.y) { rt?.dispose(); rt = new T.WebGLRenderTarget(sz.x, sz.y, { samples: 4, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, depthTexture: new T.DepthTexture(sz.x, sz.y, T.UnsignedIntType) }); rt.isXRRenderTarget = true; rt.texture.colorSpace = T.SRGBColorSpace; rt.texture.internalFormat = 'RGBA8'; u.tC.value = rt.texture; u.tD.value = rt.depthTexture; u.uPx.value.set(1 / sz.x, 1 / sz.y); }
  r.setRenderTarget(rt); r.render(scene, camera); r.setRenderTarget(null); u.uNear.value = camera.near; u.uFar.value = camera.far; u.uTan.value = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1); u.uAsp.value = camera.aspect; u.uT.value = performance.now() / 1000; r.render(qs, qc);
}

/* ---------- instruments ---------- */
export function flatPaint(m) { m.onBeforeCompile = s => { s.vertexShader = 'varying vec3 vOP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP=position;'); s.fragmentShader = 'varying vec3 vOP;\n' + s.fragmentShader.replace('#include <color_fragment>', `{vec3 q=vOP;float n=sin(q.z*3.1+sin(q.y*5.+q.x*2.)*1.6)+sin(q.x*4.3+q.y*6.1+sin(q.z*4.7)*1.3)*.8+sin(q.z*11.+q.x*9.+q.y*7.)*.25;vec3 p=mix(vec3(dot(diffuse,vec3(.333))),diffuse,1.3)*1.25;float r=n-smoothstep(.75,.3,q.y)*1.1;diffuseColor.rgb=r<-1.35?vec3(.30,.105,.045):r<-1.18?p*1.35:q.y<.42?p*.72:p;}`); }; m.customProgramCacheKey = () => 'toonpaint'; m.clone = function () { return flatPaint(T.Material.prototype.clone.call(this)); }; return m; }
if (LOOK) document.head.append(Object.assign(document.createElement('style'), { textContent: GRIT ? `
body{font-family:"DIN Condensed","Bahnschrift","Arial Narrow",Impact,sans-serif!important;text-transform:uppercase;letter-spacing:.06em}
#gauges .body,#gauges .far,#coach,#held,#step,#slots>div{background:linear-gradient(#0000,#0005),url(${rusty}) center/260px,#443!important;background-blend-mode:multiply,luminosity!important;border-radius:1px!important;box-shadow:inset 0 0 0 1px #0009,inset 0 1px 0 1px #ffffff2e,0 2px 7px #000a!important;color:#e9dcc0!important;text-shadow:0 1px 1px #000!important}
#gauges .body::before,#gauges .far::before,#held::before{content:"";position:absolute;inset:4px;pointer-events:none;background:radial-gradient(circle at 3px 3px,#c9bda3 0 1px,#1a1512 1.6px 3px,#0000 3.4px) 0 0/calc(100% - 6px) calc(100% - 6px)}
#slots{background:none!important;gap:3px!important}#slots>div.lit{box-shadow:inset 0 0 0 2px #d8a13a,0 2px 7px #000a!important}#slots small{font:700 13px/1 "DIN Condensed","Arial Narrow",sans-serif!important;color:#d8c8a4!important}#slots b{font:700 18px/1 "DIN Condensed","Arial Narrow",sans-serif!important}
#gauges u{border-radius:0!important;background:#0c0a08!important;box-shadow:0 0 0 1px #0008}#gauges i{border-radius:0!important;background:#c8b48a}#gauges .far i{background:#a8432a!important}#gauges .far b{border-radius:0!important;width:5px!important;height:18px!important;border:0!important;margin-left:-2px!important;top:-5px!important;background:#e2572e!important}#gauges .far s{border-radius:0!important}
#gauges .far strong,#held strong{font-size:21px!important;font-weight:700!important}#gauges .far small{font-size:16px!important}#toast{font-size:25px!important;font-weight:700!important;line-height:1.15!important;color:#f0e2c2}
kbd{border-radius:1px!important;background:#d9c79c!important;color:#1b1511!important;font:700 15px/19px "DIN Condensed","Arial Narrow",sans-serif!important}#dot{width:4px!important;height:4px!important;margin:-2px!important}`
: `
#gauges .body,#gauges .far,#coach,#held,#step,#slots>div{background:#fbe7c0!important;color:#2a1720!important;border:3px solid #2a1720!important;border-radius:4px!important;box-shadow:4px 4px 0 #2a172066!important;text-shadow:none!important}
#gauges .row span{color:#2a1720!important}#gauges u{background:#2a172030!important;border-radius:0!important}#gauges i{background:#2a9d8f!important;border-radius:0!important}#gauges .far i{background:#e2572e!important}#gauges .far small{color:#7a4a3a!important}#gauges .far b{border-color:#2a1720!important;background:#e2572e!important}#gauges .far s{background:#2a1720!important}
#slots{background:none!important;gap:6px!important}#slots>div.lit{background:#ffc145!important}#slots small{color:#2a1720!important}#slots b{color:#2a1720!important;text-shadow:none!important}#slots b i{color:#b3431f!important}#held strong{color:#2a1720}kbd{background:#2a1720!important;color:#fbe7c0!important;border-radius:3px!important}#toast{color:#fff6e0;text-shadow:0 0 0 #000,2px 2px 0 #2a1720,-1px -1px 0 #2a1720,1px -1px 0 #2a1720,-1px 1px 0 #2a1720!important}` }));
