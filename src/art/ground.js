// What the ground is made of: fourteen kinds of it in one stack of pictures (tools/forge/lands.py), which land wears which, how one runs into the next, and the asphalt on top.
// Everything that needs a place in the world is counted in whole tiles per 1024 m: that is how far the world slides back under the player, and nothing may jump when it does.
import * as T from 'three';
import dune from '../tex/land-dune.jpg'; import snow from '../tex/land-snow.jpg'; import dirt from '../tex/land-dirt.jpg'; import rust from '../tex/land-rust.jpg'; import grass from '../tex/land-grass.jpg'; import moss from '../tex/land-moss.jpg'; import leaves from '../tex/land-leaves.jpg'; import mud from '../tex/land-mud.jpg'; import cracked from '../tex/land-cracked.jpg'; import rock from '../tex/land-rock.jpg'; import clinker from '../tex/land-clinker.jpg'; import burnt from '../tex/land-burnt.jpg'; import asphalt from '../tex/land-asphalt.jpg'; import grit from '../tex/land-grit.jpg';

const val = v => ({ value: v }), SIZE = 768;
// picture, tiles per 1024 m, how deep it is (m), contrast, the two ends of its palette, and the turn of its second copy (whole numbers again; ripples hardly turn)
const LAYERS = {
  dune: [dune, 384, .045, .95, [1.02, 1, .94], [1.02, 1, .94], [377, 41]], snow: [snow, 230, .055, .62, [.985, 1, 1.05], [.985, 1, 1.05], [203, 88]], dirt: [dirt, 420, .045, .95, [1.43, .89, .42], [1.65, .81, .25]], rust: [rust, 420, .030, 1, [1.95, .65, .32], [1.85, .68, .37]],
  grass: [grass, 420, .035, 1.05, [1.05, 1.08, .42], [1.32, .91, .60]], moss: [moss, 400, .035, 1.05, [1, 1.14, .27], [1.55, .82, .45]], leaves: [leaves, 440, .040, 1.2, [1.4, .92, .35], [1.86, .73, .12]], mud: [mud, 430, .045, 1, [1.22, .96, .64], [1.29, .94, .51]],
  cracked: [cracked, 400, .06, 1.05, [1.35, .91, .55], [1.49, .86, .4]], rock: [rock, 230, .16, 1.15, [1.31, .92, .58], [1.55, .83, .41]], clinker: [clinker, 330, .11, 1.15, [1.6, .8, .46], [1.6, .8, .46]], burnt: [burnt, 520, .030, 1.1, [1.2, .95, .69], [1.36, .89, .58]], asphalt: [asphalt, 480, .010, .9, [1, 1, 1], [1, 1, 1]], grit: [grit, 390, .040, .95, [1.43, .88, .47], [1.69, .79, .27]],
}, LN = Object.keys(LAYERS);
/* soft: how deep the loose layer is that feet and wheels sink into (metres), how dark it is where it is pressed, how wet it shines there (mods/ruts.js)
   a, b, d: [picture, colour, second colour]; a lies everywhere, b in patches (bw: how much of the land, 0..1), d in others (dw). c: where it is steep (from, to: how upright), n: how much of the photograph's own play of colours stays */
export const LANDS = {
  scrub: { soft: [0.022, 0.8, 0], a: ['grit', '#ab7a4a', '#9a6d42'], b: ['dune', '#c08f54', '#b2834b'], bw: .45, d: ['dirt', '#a27547'], dw: .26, c: ['rock', '#97704c'], s: [.93, .80], n: .5 },
  salt: { a: ['snow', '#dcd5cd', '#cfc5be'], b: ['cracked', '#d6cac1', '#cabbb1'], bw: .30, d: ['dune', '#dad2ca'], dw: .18, c: ['rock', '#a08c80'], s: [.95, .85], n: .25 },
  scrap: { a: ['rust', '#74503b', '#5c4133'], b: ['mud', '#3b3129', '#2b2522'], bw: .42, d: ['clinker', '#6b3f29'], dw: .24, c: ['rust', '#6b4431'], s: [.90, .76], n: .7 },
  orchard: { a: ['dirt', '#86694a', '#70553a'], b: ['grass', '#97834f', '#7f6d42'], bw: .50, d: ['leaves', '#7a5630'], dw: .30, c: ['dirt', '#7d6a4e'], s: [.90, .78], n: .7 },
  canyon: { a: ['grit', '#c26c43', '#b05d39'], b: ['dune', '#dc9561', '#d0834f'], bw: .46, d: ['cracked', '#cd7d50'], dw: .22, c: ['rock', '#b9603a'], s: [.93, .80], n: .3 },
  marsh: { soft: [0.06, 0.55, 0.5], a: ['mud', '#4d4632', '#3a3626'], b: ['moss', '#59612c', '#47521f'], bw: .50, d: ['leaves', '#3f3a22'], dw: .26, c: ['mud', '#3b3828'], s: [.92, .80], n: .7 },
  solar: { a: ['grass', '#8d7f52', '#786c46'], b: ['dirt', '#96886a', '#877a5e'], bw: .34, d: ['grass', '#71713f'], dw: .24, c: ['dirt', '#7c745e'], s: [.90, .78], n: .6 },
  snow: { soft: [0.105, 0.60, 0.05], a: ['snow', '#cfd6dd', '#c0ccd8'], b: ['snow', '#c8d2dc', '#b9c8d7'], bw: .4, d: ['snow', '#d2dae1'], dw: .0, c: ['rock', '#5a5f69'], s: [.80, .66], n: .1 },
  glass: { soft: [0.05, 0.8, 0], a: ['dune', '#cfa25e', '#c0914e'], b: ['dune', '#c4965a', '#b58648'], bw: .4, d: ['grit', '#b89458'], dw: .10, c: ['dune', '#d9b06a'], s: [.7, .5], n: .4 },
  lava: { soft: [0.04, 0.66, 0], a: ['clinker', '#4a423d', '#352f2c'], b: ['burnt', '#6e6761', '#5a534e'], bw: .46, d: ['mud', '#453d39'], dw: .22, c: ['rock', '#443c38'], s: [.90, .74], n: .16 },
  seabed: { soft: [0.028, 0.8, 0], a: ['cracked', '#a2967f', '#8c806a'], b: ['dune', '#b1a48d', '#a0937c'], bw: .40, d: ['mud', '#85775c'], dw: .20, c: ['rock', '#988a6f'], s: [.92, .78], n: .4 },
  burnt: { soft: [0.045, 0.62, 0], a: ['burnt', '#55504b', '#433e3a'], b: ['mud', '#726d69', '#625d59'], bw: .40, d: ['leaves', '#2d2825'], dw: .26, blot: [.60, .84], c: ['rock', '#4b4541'], s: [.90, .76], n: .35 },
  forest: { a: ['leaves', '#54432b', '#423521'], b: ['moss', '#414c22', '#343f1b'], bw: .50, d: ['dirt', '#57442e'], dw: .22, c: ['rock', '#565a48'], s: [.88, .74], n: .85 },
};
export const PRESS = 1024 / 12;                                        // metres the map of footprints spans before it begins again: 12 of them are 1024 m, the step in which the world slides back
const MAXB = 16, V4 = () => Array.from({ length: MAXB }, () => new T.Vector4()), lin = h => new T.Color(h), put = (v, c, w) => v.set(c.r, c.g, c.b, w);
const stack = new T.DataArrayTexture(new Uint8Array(SIZE * SIZE * 4 * LN.length).fill(128), SIZE, SIZE, LN.length); stack.format = T.RGBAFormat; stack.wrapS = stack.wrapT = T.RepeatWrapping; stack.minFilter = T.LinearMipmapLinearFilter; stack.magFilter = T.LinearFilter; stack.generateMipmaps = true; stack.anisotropy = 8; stack.needsUpdate = true;
export const landU = { t_land: val(stack), uLA: val(V4()), uLA2: val(V4()), uLB: val(V4()), uLB2: val(V4()), uLC: val(V4()), uLD: val(V4()), uLP: val(V4()), uLay: val(V4()), uLo: val(V4()), uHi: val(V4()),
  t_press: val(null), t_soil: val(null), uPress: val(new T.Vector4()), uSoilAt: val(new T.Vector4()), uSoft: val(V4()) };      // uPress: middle of the map, how far it reaches (0: nothing is soft here), depth here
// ids: the lands in the order the ground names them by number
export function dressLands(ids) {
  ids.forEach((id, i) => { const L = LANDS[id], n = k => LN.indexOf(L[k][0]); put(landU.uLA.value[i], lin(L.a[1]), n('a')); put(landU.uLA2.value[i], lin(L.a[2]), L.n); put(landU.uLB.value[i], lin(L.b[1]), n('b')); put(landU.uLB2.value[i], lin(L.b[2]), L.s[0]); put(landU.uLC.value[i], lin(L.c[1]), n('c')); put(landU.uLD.value[i], lin(L.d[1]), n('d')); landU.uLP.value[i].set(1 - L.bw, L.blot ? L.blot[0] : 1 - L.dw, L.s[1], L.blot ? L.blot[1] : 0); landU.uSoft.value[i].set(...(L.soft || [0, 1, 0]), 0); });
  LN.forEach((n, i) => { const [, k, deep, con, lo, hi, turn] = LAYERS[n], t = turn || [Math.round(k * .62), Math.round(k * .70)]; landU.uLay.value[i].set(k, deep, t[0], t[1]); const mid = lo.map((v, q) => (v + hi[q]) / 2); landU.uLo.value[i].set(...lo.map((v, q) => v / mid[q]), con); landU.uHi.value[i].set(...hi.map((v, q) => v / mid[q]), 0); });
}
// the pictures go up to the graphics chip one by one, each in a moment of its own
export async function loadLands(renderer) {
  const at = new T.Vector3(); for (const [i, n] of LN.entries()) { const im = new Image(); im.src = LAYERS[n][0]; await im.decode(); const t = new T.Texture(im); at.z = i; stack.generateMipmaps = i === LN.length - 1; renderer.copyTextureToTexture(t, stack, null, at); await new Promise(r => setTimeout(r)); } landU.ready = true; stack.image = { width: SIZE, height: SIZE, depth: LN.length, data: null };
}

/* ---------- places that more than the picture has to know: molten rock, pools of glass, brine. The same sums in the shader and for whoever steps there ---------- */
// each: whole tiles per 1024 m and weight of three layers of the soft noise (nature.js tile); d: metres from the middle of the road
const ZONES = { lava: [[7, 3, .62], [23, -11, .28], [61, 37, .10]], pool: [[5, -9, .62], [21, 13, .28], [57, -41, .10]], veil: [[3, 7, .6], [11, -4, .4]] };
export const zoneOf = (tile, n, x, z) => { let s = 0; for (const [a, b, w] of ZONES[n]) s += tile((a * x + b * z) / 1024, (a * z - b * x) / 1024, 0) * w; return s; };
const zoneGLSL = n => `float ${n}N(vec2 P){return ${ZONES[n].map(([a, b, w]) => `textureLod(uN,vec2(dot(P,vec2(${a}.,${b}.)),dot(P,vec2(${-b}.,${a}.)))/1024.,0.).r*${w}`).join('+')};}`;
export const LAVA = { mid: .5, w: .044, near: 13, full: 30 }, BRINE = [.55, .61], FUSED = [.60, .62], VEIL = [.47, .5, -.12, .02];      // lava lies along the line where the noise is .5, never closer to the road than `near`
// The pools of glass come back every 99 m, and the heights of saved trips hang on where they are. So they stay, but sand lies over some and over the rim of others: how much is added to the noise of a pool before it is compared with FUSED. The same sum is in the shader
export const poolAt = (tile, x, z) => zoneOf(tile, 'pool', x, z) + Math.min(VEIL[3], Math.max(VEIL[2], (zoneOf(tile, 'veil', x, z) - VEIL[0]) * VEIL[1]));

export const landDecl = `precision highp sampler2DArray;uniform sampler2DArray t_land;uniform vec4 uLA[${MAXB}],uLA2[${MAXB}],uLB[${MAXB}],uLB2[${MAXB}],uLC[${MAXB}],uLD[${MAXB}],uLP[${MAXB}],uLay[${MAXB}],uLo[${MAXB}],uHi[${MAXB}],uSoft[${MAXB}],uPress;uniform sampler2D t_press;flat in vec2 vBio;
  ${zoneGLSL('lava')}${zoneGLSL('pool')}${zoneGLSL('veil')}
  vec2 wp=vec2(0.);     // how many metres the pictures and patches are pushed aside here, slowly changing over the land
  float gV=0.;     // a slow noise over the land, counted in steps: from step to step the pictures lie in another place and turned another way, and run into each other in between. So nothing comes back every two metres, nothing has an edge, and nothing changes with where one stands
  vec2 rt(vec2 p,vec2 k){return vec2(dot(p,k),dot(p,vec2(-k.y,k.x)))/1024.;}
  vec4 cell4(vec2 P,vec2 k){return textureGrad(uN,rt(P,k),rt(pX.xz,k),rt(pY.xz,k));}
  // the soft noise alone puts the same patch in the same place every 19 (or 175) metres, rows of spots from the air. So there are two of them, half a right angle apart and not the same size, stretched so that there is as much light and dark as in one; and wp pushes both about by some metres (a fixed blur: it must not change with the distance), or the spots still stand in rows
  float both(float a,float b){return clamp((a+b-.928)*.707+.464,0.,1.);}
  // one kind of ground: colour in rgb, height 0..1 in a. t: its colour and which picture, own: how much of the photograph's play of colours, s: sets it apart from another one of the same kind, side: a cliff, seen from the side, so nothing is stretched. g: its slope (metres a metre) where near is not 0
  vec4 lay1(int l,float n,vec4 a,vec2 p,vec2 x,vec2 y,float s,float side,float near,out vec2 g){vec2 k=mod(n,2.)<.5?vec2(a.x,0.):a.zw;if(side>.5)k=floor(k*.55+.5);vec2 q=rt(p,k)+sin(vec2(3.,7.)*n+s*5.3),qx=rt(x,k),qy=rt(y,k);vec4 c=vec4(textureGrad(t_land,vec3(q,float(l)),qx,qy).rgb,0.);g=vec2(0.);
    if(near>.01){const vec2 e=vec2(.0035,0.);vec2 d=vec2(textureGrad(t_land,vec3(q+e,float(l)),qx,qy).g,textureGrad(t_land,vec3(q+e.yx,float(l)),qx,qy).g)-c.g;g=vec2(d.x*k.x-d.y*k.y,d.x*k.y+d.y*k.x)/(1024.*e.x)*a.y*near;}return c;}
  vec4 lay(vec4 t,float own,float s,float side,float near,inout vec2 g){int l=int(t.w+.5);vec4 a=uLay[l],lo=uLo[l];vec2 p=vWp.xz+wp*.35,x=pX.xz,y=pY.xz;if(side>.5){bool q=abs(vWn.x)>abs(vWn.z);p=q?vWp.zy:vWp.xy;x=q?pX.zy:pX.xy;y=q?pY.zy:pY.xy;near=0.;}
    float n=floor(gV),f=gV-n;vec2 g1,g2;vec4 c;if(f<.30)c=lay1(l,n,a,p,x,y,s,side,near,g1);else if(f>.70)c=lay1(l,n+1.,a,p,x,y,s,side,near,g1);else{c=lay1(l,n,a,p,x,y,s,side,near,g1);vec4 d=lay1(l,n+1.,a,p,x,y,s,side,near,g2);float v=smoothstep(0.,1.,clamp((f-.5)*2.5+.5+(d.g-c.g)*4.*(f-.3)*(.7-f)*5.,0.,1.));c=mix(c,d,v);g1=mix(g1,g2,v);}g+=g1;
    return vec4(t.rgb*pow(max(c.r*2.,.02),lo.w*(1.25-.65*smoothstep(20.,150.,distance(vWp,cameraPosition))))*mix(vec3(1.),mix(lo.rgb,uHi[l].rgb,c.b),own),c.g);}
  float gBl=0.;     // how much of the third kind lies here, in a land with blot: [from where in the noise a large patch begins, a small one]. Such a land has few large patches and a small one now and then, the others many of some metres
  // which two kinds lie here, and how much of the second. Never more than two: every one is read from pictures. z: 1 for a cliff
  void pick(int b,float big,float mid,float fin,float up,out vec4 t1,out vec4 t2,out float w,out vec2 z){vec4 K=uLP[b],A2=uLA2[b],B2=uLB2[b];float v=clamp(mid*1.4-.2,0.,1.);z=vec2(0.);t1=vec4(mix(uLA[b].rgb,A2.rgb,v),uLA[b].w);t2=vec4(mix(uLB[b].rgb,B2.rgb,v),uLB[b].w);
    w=clamp((big+(mid-.5)*.30+(fin-.5)*.16-K.x*.62-.16)*5.+.5,0.,1.);float d;if(K.w>0.){vec2 P=vWp.xz;float bl=both(cell4(P+wp,vec2(15.,-8.)).r,cell4(P-wp.yx,vec2(13.,5.)).r);d=gBl=clamp(max((bl+(mid-.5)*.20+(fin-.5)*.10-K.y)*9.,(mid+(fin-.5)*.16-K.w)*9.)+.5,0.,1.);}else d=clamp((mid*.7+big*.3+(fin-.5)*.2-K.y*.55-.22)*6.+.5,0.,1.);if(d>0.){if(w>.5)t1=t2;t2=uLD[b];w=d;}
    float st=smoothstep(B2.w,K.z,up+(fin-.5)*.07+(mid-.5)*.05);if(st>0.){if(w>.5)t1=t2;t2=uLC[b];w=st;z.y=1.;}}
`;

/* ---------- the whole surface, from the picture to the paint on the road ----------
   aDet: which two lands meet here and how far one has got (0..1), what a fire did. aRoad: metres from the middle of the road, sand on top, wear, glitter. aLine: paint, trodden, new asphalt, hole.
   gH: small bumps, gE: slope of the ground in metres a metre, gPud: standing water, gMir: anything else that mirrors the sky, gGlow: light of its own, gRd: how much asphalt shows */
export const groundHead = `vec3 pX,pY;` + landDecl + `const int ${Object.keys(LANDS).map((n, i) => n.toUpperCase() + '=' + i).join()};
  varying vec4 vRoad,vDet,vLine;varying float vCol;flat in vec3 vFlat;uniform float uDab;uniform vec3 uLine2;float gSpec,gPud,gRd,gFy=1.,gMir=0.,gH;vec2 gE=vec2(0.);vec3 gGlow=vec3(0.);
  vec3 bump(vec3 n,vec3 p,float h,float k){vec3 a=dFdx(p),b=dFdy(p),r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-k*g);}
`;
export const groundColor = pud => `
  pX=dFdx(vWp);pY=dFdy(vWp);vec2 P=vWp.xz;float ds=distance(vWp,cameraPosition),nr=1.-smoothstep(18.,75.,ds),near=1.-smoothstep(14.,30.,ds);vec3 nW=normalize(vWn);float flt=smoothstep(.80,.97,nW.y),u=vRoad.x,au=abs(u);
  wp=vec2(textureLod(uN,rt(P,vec2(7.,-2.)),4.5).r,textureLod(uN,rt(P,vec2(3.,8.)),4.5).r)*18.-8.4;float far=both(cell4(P,vec2(5.,-3.)).r,cell4(P,vec2(4.,1.)).r);vec4 n0=cell4(P,vec2(13.,8.)),n1=cell4(P+wp,vec2(47.,-26.));n1.r=both(n1.r,cell4(P-wp.yx,vec2(45.,13.)).r);vec4 n2=cell4(P,vec2(210.,150.)),n3=cell4(P,vec2(1024.,0.));float big=far*.62+n0.r*.38;
  int ia=int(vBio.x+.5),ib=int(vBio.y+.5);float ks=0.;if(ia!=ib){float kk=smoothstep(.12,.88,vDet.z+(far-.5)*.5+(n0.r-.5)*.2);ks=clamp((kk+((n1.r-.5)*1.1+(n2.r-.5)*.5)*4.*kk*(1.-kk)-.5)*2.6+.5,0.,1.);}
  #define ON(i) ((ia==i?1.-ks:0.)+(ib==i?ks:0.))
  gV=textureLod(uN,rt(P,vec2(16.,9.)),3.).r*7.;const float cp=0.;float w,o1,o2;vec4 t1,t2,m=vec4(0.);vec2 g=vec2(0.),g2=vec2(0.),z;{int b=ks>.5?ib:ia;pick(b,big,n1.r,n2.r,nW.y,t1,t2,w,z);o1=o2=uLA2[b].w;}
  if(ks>.001&&ks<.999){vec4 q1,q2;float v;vec2 y;int b=ks>.5?ia:ib;pick(b,big,n1.r,n2.r,nW.y,q1,q2,v,y);if(w>.5){t1=t2;z.x=z.y;}t2=v>.5?q2:q1;z.y=v>.5?y.y:y.x;o2=uLA2[b].w;w=ks>.5?1.-ks:ks;}        // where two lands meet: the main ground of each
  if(w<.999)m=lay(t1,o1,cp,z.x,near,g);if(w>.001){vec4 q=lay(t2,o2,1.,z.y,near,g2);w=w>.999?1.:clamp((w-.5+(q.a-m.a)*.5)*3.+.5,0.,1.);m=mix(m,q,w);g=mix(g,g2,w);}
  vec3 c=m.rgb;gE=g;gH=0.;c*=mix(.80,1.16,far*.55+n0.r*.45)*mix(.90,1.08,n1.r);float wild=smoothstep(4.6,8.,au);{float s=mix(z.x,z.y,w);if(s>.01&&(ia==CANYON||ib==CANYON||ia==SEABED||ib==SEABED)){float y=vWp.y*.42+(n0.r-.5)*1.3+(n2.r-.5)*.22,la=textureLod(uN,vec2(.31,y*.09),0.).r,fl=fract(y*.37),hz=dot(P,vec2(.7,.7));vec3 r=c*mix(.62,1.30,smoothstep(.3,.7,la))*mix(vec3(1.),vec3(1.36,1.24,1.08),smoothstep(.76,.80,fl)*smoothstep(1.,.97,fl));r*=mix(vec3(1.),vec3(.50,.42,.40),smoothstep(.55,.75,textureLod(uN,vec2(hz/29.,vWp.y/210.),1.).r)*.7);c=mix(c,r,s);}}
  {float w=ON(SALT);if(w>.001){vec2 k=vec2(23.,9.);const vec2 e=vec2(.0012,0.);vec2 q=rt(P,k)+(vec2(n1.r,n2.r)-.5)*.004;vec2 qx=rt(pX.xz,k),qy=rt(pY.xz,k);float a=textureGrad(uN,q,qx,qy).a,fd=1.-smoothstep(90.,320.,ds),rim=(1.-smoothstep(.03,.30,a))*fd*smoothstep(3.8,6.,au);if(near>.01){vec2 d=(1.-smoothstep(.03,.30,vec2(textureGrad(uN,q+e,qx,qy).a,textureGrad(uN,q+e.yx,qx,qy).a)))-(1.-smoothstep(.03,.30,a));gE+=vec2(d.x*k.x-d.y*k.y,d.x*k.y+d.y*k.x)/(1024.*e.x)*.13*near*w*smoothstep(3.8,6.,au);}
    c=mix(c,c*mix(vec3(.80,.785,.78),vec3(1.14),rim)*(1.-.35*smoothstep(.10,.0,abs(a-.30))),w*fd);float br=smoothstep(${BRINE.join()},poolN(P)+(n1.r-.5)*.03)*wild*w*flt,film=br*(1.-.8*smoothstep(.45,.9,rim)*(1.-smoothstep(.0,.8,br*br)*.5));c=mix(c,c*vec3(.62,.74,.78),film*.75);gMir+=film;gE*=1.-film*.96;}}
  {float w=ON(ORCHARD)*smoothstep(12.5,15.,au)*smoothstep(.34,.52,far*.5+n0.r*.5+.06);if(w>.001){float f=u*5.712,fd=1.-smoothstep(45.,150.,ds);c*=mix(1.,1.+.26*sin(f+.7),w*fd);c=mix(c,c*vec3(.86,.80,.74),w*.5*smoothstep(.0,-.8,sin(f)));gE.x+=cos(f)*.42*w*nr;}}
  {float w=ON(SOLAR);if(w>.001){float q=abs(mod(au-16.2+12.8,25.6)-12.8),t=smoothstep(1.7,1.25,q+(n1.g-.5)*.5)*w*step(9.,au)*step(au,200.);if(t>.001){vec2 g=vec2(0.);vec4 r=lay(vec4(vec3(.215,.190,.150),2.),.45,cp,0.,near,g);c=mix(c,r.rgb*mix(.78,1.08,smoothstep(.10,.32,abs(q-.72))),t);gE=mix(gE,g,t);}}}
  {float w=ON(SCRAP);if(w>.001){vec4 a=cell4(P+wp,vec2(97.,-71.)),b=cell4(P-wp.yx,vec2(-61.,140.));float oil=smoothstep(.62,.74,both(a.r,b.r)+(n2.r-.5)*.18)*flt,ru=smoothstep(.60,.80,both(.928-a.r,b.r)+(n2.g-.5)*.3);c=mix(c,mix(vec3(dot(c,vec3(.3,.59,.11))),c,.4)*2.1*vec3(1.35,.62,.26),ru*.62*w);c=mix(c,c*.16+vec3(.006,.006,.008),oil*.85*w);gMir+=oil*.30*w;gE*=1.-.6*oil*w;float bit=smoothstep(.78,.86,cell4(P,vec2(640.,0.)).b)*smoothstep(.50,.62,n1.g)*nr*w*smoothstep(3.7,5.,au);c=mix(c,mix(vec3(.125,.115,.105),vec3(.22,.085,.035),smoothstep(.42,.58,n2.r)),bit*.6);gSpec=0.;}}
  {float w=ON(MARSH);if(w>.001){float lo=smoothstep(-13.9,-14.75,vWp.y+(n2.r-.5)*.25),sh=clamp(lo+smoothstep(.34,.10,m.a)*.10*nr,0.,1.);c*=mix(1.,.46,lo*w);gMir+=w*sh*.34*wild;}}
  {float w=ON(GLASS);if(w>.001){float f=smoothstep(${FUSED.join()},poolN(P)+clamp((veilN(P)-${VEIL[0]})*${VEIL[1]},${VEIL[2]},${VEIL[3]})+(n1.r-.5)*.012)*wild*w;if(f>.001){float a=cell4(P,vec2(31.,17.)).a,v=1.-smoothstep(.0,.05,a);c=mix(c,mix(vec3(.010,.032,.022),vec3(.05,.16,.11),pow(both(n2.r,cell4(P+wp,vec2(88.,-37.)).r),2.))+v*vec3(.10,.16,.12),f);gMir+=f*.85;gE=mix(gE,(vec2(n1.g,n2.r)-.5)*.10,f);}float ed=f*(1.-f)*4.;c*=1.-.45*ed;}}
  {float w=ON(LAVA);if(w>.001){float wd=${LAVA.w}*smoothstep(${LAVA.near}.,${LAVA.full}.,au)*w*(1.-smoothstep(0.,.35,vLine.y)),d0=abs(lavaN(P)-${LAVA.mid});if(wd>.0005&&d0<wd*3.2){vec4 a=cell4(P+vec2(uTime*.05,uTime*.03),vec2(41.,-18.)),b=cell4(P,vec2(29.,51.));float core=1.-smoothstep(wd*.62,wd,d0+(n2.r-.5)*.006),slow=.5+.5*sin(uTime*.6+n1.r*9.),pl=smoothstep(.06,.34,a.a+(n2.g-.5)*.10),hot=core*(1.-pl*.93),out1=smoothstep(wd*3.2,wd,d0)*(1.-core)*(1.-smoothstep(.015,.09,b.a));float h=max(hot,out1*.6);
      c=mix(c,vec3(.020,.016,.015)*(1.+n2.g),core);gGlow+=(vec3(1.25,.11,.012)*h+vec3(1.7,1.1,.24)*h*h*h)*(1.1+.35*slow)*w;gE*=1.-.5*core;gE+=core*(vec2(n2.r,n1.g)-.5)*.5*pl;}
    float cr=1.-smoothstep(.0,.035,cell4(P,vec2(17.,-29.)).a);c*=1.-.45*cr*w*nr;}}
  {float w=ON(BURNT);if(w>.001){float e=smoothstep(.72,.90,cell4(P,vec2(512.,0.)).b)*smoothstep(.55,1.,gBl)*smoothstep(.35,.60,n1.r)*wild*w;c=mix(c,vec3(.02),e*.7);gGlow+=e*vec3(1.4,.26,.03)*(.35+.65*uNight)*(.55+.45*sin(uTime*2.1+n1.r*40.))*.8;}}
  {float w=ON(SNOW);if(w>.001)c*=mix(vec3(1.),mix(vec3(.90,.95,1.03),vec3(1.03),smoothstep(.3,.62,m.a)),.7*w);}
  // trodden: only where the ground is soft at all
  float pr=0.;if(uPress.z>0.){vec2 pd=abs(P-uPress.xy);float pf=smoothstep(uPress.z,uPress.z-3.,max(pd.x,pd.y))*(1.-vLine.y);if(pf>0.){vec2 pq=P/${PRESS};const float pe=.045;vec2 p0=textureLod(t_press,pq,0.).rg*pf;vec4 so=mix(uSoft[ia],uSoft[ib],ks);pr=p0.r*smoothstep(4.1,5.2,au);if(so.x>.001){vec2 px=textureLod(t_press,pq+vec2(pe/${PRESS},0.),0.).rg*pf,pz=textureLod(t_press,pq+vec2(0.,pe/${PRESS}),0.).rg*pf;vec2 gp=(vec2(px.g,pz.g)-p0.g)*.45-(vec2(px.r,pz.r)-p0.r);
    gE=mix(gE,gE*.35,pr)+gp*so.x/pe*.75*smoothstep(4.1,5.2,au);c*=mix(1.,so.y,pr);gMir+=so.z*pr*.5;c*=1.+.10*p0.g*(1.-pr);}pr=p0.r;}}
  if(vDet.w>.001){vec3 k=vColor.rgb*(.55+.9*m.a)*(.75+.5*n2.g);c=mix(c,k,vDet.w);gMir*=1.-vDet.w;gGlow*=1.-vDet.w;}
  c*=1.-.18*vLine.y;vec3 base=c;
  float old=uEnd-vWp.z-uSkew*u,neu=1.-smoothstep(120.,650.,old),wear=vRoad.z*(1.-neu),fresh=max(vLine.z,neu),wetp=.45*smoothstep(900.,700.,old)+.55*smoothstep(330.,250.,old);
  float edge=3.52-(n2.r*.55+n1.r*.5)*(.08+wear*.75)*(1.-fresh);float rd=smoothstep(edge+.05,edge-.05,au)*step(0.,old);
  if(au<9.){
    vec2 ga=vec2(0.);vec4 ap=lay(vec4(vec3(1.),12.),0.,0.,0.,near,ga);float tk=smoothstep(.52,.0,abs(abs(au-1.75)-.78)),mz=mod(vWp.z,1024.),sec=floor((mz+n1.r*.0)/64.),hs=fract(sin(sec*91.7)*4375.5);
    // sun has bleached it, wheels have polished two tracks into it, oil dripped between them
    vec3 as=mix(vec3(.105,.100,.094),vec3(.235,.222,.204),clamp(n0.r*.35+n0.r*.25+hs*.30+wear*.28,0.,1.));as=mix(as*mix(.55,1.5,clamp(ap.r*.5,0.,1.)),as*.92,.35*tk);as*=1.-.20*tk*(1.-.5*wear);as*=1.-.22*smoothstep(.42,.05,abs(au-1.75)+(n2.r-.5)*.3)*smoothstep(.35,.7,n1.r);float rough=ap.a;
    // patches: rectangles somebody cut out and filled, darker or lighter, with a bead of tar round them
    float tar=0.,lift=0.;{vec2 q=vec2((u+3.5)/1.75,mz/7.),id=floor(q),f=fract(q);float r1=fract(sin(dot(id,vec2(12.98,78.23)))*43758.5),r2=fract(r1*57.3),r3=fract(r1*913.7);if(r1>.972-.032*wear){vec2 h=vec2(.36+.14*r2,.14+.34*r3),d=abs(f-.5)-h;float o=max(d.x*1.75,d.y*7.)+(n3.g-.5)*.05,in1=smoothstep(.02,-.02,o)*step(au,3.4);as=mix(as,mix(vec3(.050,.049,.050),vec3(.20,.19,.178),step(.66,r2))*(.6+.55*ap.r),in1*.88);tar=max(tar,smoothstep(.055,.02,abs(o))*step(au,3.45)*.9);lift=in1*.003;}}
    // cracks: a net where it is worn out, and the long ones that somebody has poured shut
    float ck=1.-smoothstep(.0,.028+wear*.05,cell4(P+n2.r*.19,vec2(80.,0.)).a);ck*=smoothstep(.78-wear*.55,.90-wear*.42,n1.r+.12);
    float wz=(textureLod(uN,vec2(u/19.,mz/128.),0.).r-.5)*2.6,sl=abs(u-wz*.45-.12),zq=mz/16.+.5+(textureLod(uN,vec2(mz/512.,u/13.),0.).r-.5)*.22,cq=abs(fract(zq)-.5)*16.,rq=fract(sin(floor(zq)*37.7)*917.3);float seam=max(smoothstep(.050,.028,sl)*smoothstep(.30,.42,n0.r+.2*n1.r-.05),smoothstep(.055,.03,cq)*step(.45,rq));float open1=smoothstep(.022,.008,cq)*step(rq,.45)*smoothstep(.2,.5,wear+.2);ck=max(ck,open1);tar=max(tar,seam*.92);tar*=1.-fresh;
    as=mix(as,vec3(.016,.016,.018)*(1.+.6*n3.g),tar*.86);as=mix(as,as*.16,ck*(1.-fresh)*.92);as=mix(as,vec3(.036,.036,.04)*(.7+.6*ap.r),fresh);
    // what the land throws over it: a film of dust first, then the stuff itself, last of all where wheels run
    float ut=vRoad.y-pr*.55+(n1.r-.5)*.42+(n2.g-.5)*.16+(m.a-ap.a)*.30-tk*.07,cov=smoothstep(.44,.56,ut)*smoothstep(15.,420.,old);cov=max(cov,smoothstep(1.35,1.65,vRoad.y+(n1.r-.5)*.3));float film=clamp(smoothstep(.0,.62,ut)*.42+smoothstep(1.7,3.5,au)*.30*n1.r,0.,.7)*smoothstep(15.,420.,old),hole=clamp(vLine.w,0.,1.),gone=smoothstep(1.3,1.5,vRoad.y);
    as=mix(as,base*mix(.55,.95,ap.r*.5),film*(1.-.75*fresh)*mix(1.,.45,uWet));as=mix(as,base*.42*(.7+.6*n2.g),smoothstep(.10,.45,hole));
    // the edge: broken off in crumbs, a dark lip, gravel and dirt behind it
    float lip=smoothstep(.16,.0,abs(au-edge-.05))*(1.-cov);vec2 gv=vec2(0.);float gr=smoothstep(5.1,3.7,au+(n1.g-.5)*.9)*(1.-.8*max(ON(SNOW),ON(SALT)))*(1.-gone);if(gr>.01){vec4 v=lay(vec4(mix(vec3(.150,.134,.114),mix(vec3(dot(base,vec3(.3,.59,.11))),base,.6)*.62,.60),13.),.35,1.,0.,near,gv);float crumb=step(.62,cell4(P,vec2(320.,0.)).b)*smoothstep(4.3,3.5,au);v.rgb=mix(v.rgb,vec3(.11,.105,.10),crumb*.8);gr*=smoothstep(.15,.45,m.a*.0+v.a+gr*.4);c=mix(c,v.rgb,gr*.9);gE=mix(gE,gv,gr*.8);}c*=1.-.45*lip*(1.-rd)*step(0.,old);
    float past=step(old,0.)*smoothstep(4.6,3.4,au)*(1.-gone);c=mix(c,base*vec3(.72,.68,.64)*(.75+.5*n2.g)*(1.-.25*smoothstep(.45,.1,abs(abs(au-1.75)-.78))),past);
    float on=rd*(1.-cov);c=mix(c,as,on);gH=mix(gH,(ap.a*.0-ck*.02+tar*.0012+lift-smoothstep(edge-.12,edge,au)*.02)*nr,on);gE=mix(gE,ga*(1.-.45*tk)*(1.-tar),on);gMir=mix(gMir,0.,on);
    float op=max(vLine.x,neu),ln=smoothstep(.095,.065,au)*step(fract(vWp.z/8.),.5)*rd*step(5.1,old),pn=n3.g*.25+n2.r*.35+n1.g*.2+(1.-rough)*.2,amt=max(smoothstep(.95-op,1.15-op,pn+.18)*(.45+.55*op),.10+.3*op);amt*=1.-.75*max(ck,tar)*(1.-fresh);
    float side=smoothstep(.07,.045,abs(au-3.12))*rd*smoothstep(.55-op*.6,.8-op*.5,pn)*step(5.1*uEx,old);amt*=1.-cov*.55*(1.-op);
    float pt=max(ln*amt,side*.5*(1.-cov)*(.3+op))*(1.-gone);c=mix(c,(vWp.z<uDab?uLine:uLine2)*(.72+.35*n3.g)*mix(.62,1.,fresh),pt);gRd=on;gSpec=max(max(ln*amt,.35*gRd)*wetp,tar*on*.12);
  }else{gRd=0.;gSpec=0.;}
  float fy=gFy=smoothstep(.70,.90,abs(normalize(cross(pX,pY)).y));gMir*=(.12+.88*flt)*fy;gPud=0.;if(uWet>=.12){float pn2=${pud};gPud=smoothstep(1.-uWet*.45,1.04-uWet*.45,pn2+clamp(vLine.w,0.,1.)*.4*uWet)*flt*fy*step(.12,uWet);if(au<5.)gPud*=1.-.6*fresh;else gPud*=max(uFreeze,smoothstep(.965,.992,nW.y));}
  float soak=uWet*(1.-uFreeze);c*=mix(1.,mix(.62,.42,gRd),soak);c=mix(c,mix(vec3(.03,.032,.03)+c*.25,vec3(.42,.55,.62),uFreeze),gPud*mix(.85,.7,uFreeze));gH*=1.-gPud*.95;gE*=1.-gPud;gGlow*=1.-gPud*.6;
  float sn=uSnow*smoothstep(.55,.9,nW.y)*smoothstep(1.-uSnow*1.1,1.25-uSnow*1.1,n0.r*.5+n1.r*.5+.42);sn*=1.-gRd*.55*smoothstep(.55,.0,abs(abs(au-1.75)-.78));c=mix(c,vec3(.80,.85,.92)*(.9+.15*n2.g),sn);gE*=1.-.6*sn;gMir*=1.-sn;
  diffuseColor.rgb=c;`;
