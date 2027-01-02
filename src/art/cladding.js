// What the things of the landscape are made of (shapes: nature.js). Every corner carries aS: where it lies on its picture (along the grain, round the trunk) and what it is, AS, with how far that has gone behind the point:
//   rock, sand (layered)  how much moss     bark  how much whitewash     wood  how much tar     cactus  how much cork     iron, paint  how much rust     fir  how much snow
// One shader for all of it, so a crate of five materials is still one draw call. A picture is only read where it shows: textureGrad may stand in a branch, texture2D there would read everything everywhere.
//   const k = clad(); k.as('wood', .3).box(...)     like kit() of lib.js, but everything after as() is made of that. Pictures: src/tex/stone.jpg and grain.jpg, packed by tools/forge/wilds.py.
import * as T from 'three'; import { texU, GRIT } from '../look.js'; import { TAU, clamp, hash, kit, dye } from '../lib.js'; import { pieces } from './moulds.js';
const { abs, max, min, round, hypot } = Math;
export const AS = {}; ['rock', 'sand', 'bark', 'wood', 'cactus', 'leaf', 'grass', 'iron', 'paint', 'concrete', 'salt', 'glaze', 'snow', 'plain', 'cell', 'ring', 'fir', 'wicker'].forEach((n, i) => { AS[n] = i; });

/* ---------- the kit ---------- */
const m4 = new T.Matrix4(), q4 = new T.Quaternion(), eu = new T.Euler(), p3 = new T.Vector3(), s3 = new T.Vector3(), n3 = new T.Vector3();
export const around = (r, dense = 1) => max(1, round(TAU * r * dense));     // how often a picture goes round a trunk: a whole number, or there is a seam
export function clad() {
  const k = kit(); let kind = 'plain', wear = 0, parts = 0; k.as = (n, w = 0) => { if (!(n in AS)) throw new Error('made of ' + n); kind = n; wear = w; return k; };
  k.add = (g, c, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) => {
    const type = g.type, o = g.parameters || {}; if (g.index) g = g.toNonIndexed(); if (!g.attributes.normal) g.computeVertexNormals(); const P = g.attributes.position, N = g.attributes.normal, uv = g.attributes.uv, tx = g.attributes.tx, n = P.count, S = new Float32Array(n * 3), id = ++parts, off = hash(id, 7), off2 = hash(id, 8);
    // boards: the grain runs along the longest side
    let ax = 1; if (!tx && kind === 'wood') { g.computeBoundingBox(); const b = g.boundingBox.getSize(p3); ax = b.x >= b.y && b.x >= b.z ? 0 : b.y >= b.z ? 1 : 2; }
    for (let i = 0; i < n; i++) {
      p3.fromBufferAttribute(P, i); n3.fromBufferAttribute(N, i); let u = 0, v = 0, a = AS[kind]; const w = typeof wear === 'function' ? wear(p3, n3) : wear;
      if (tx) { u = tx.getX(i); v = tx.getY(i); }
      else if (type === 'CylinderGeometry' && uv && kind !== 'fir') { const r = max(o.radiusTop, o.radiusBottom); if (abs(n3.y) > .99 && (kind === 'wood' || kind === 'bark')) { a = AS.ring; u = p3.x / r; v = p3.z / r; } else { const t = kind === 'wicker' ? 16 : around(r); u = uv.getX(i) * t; v = kind === 'wicker' ? p3.y * 28 : p3.y * clamp(t / (TAU * r), .6, 3) + off2; } }
      else if (kind === 'wood') { const l = ax === 0 ? p3.x : ax === 1 ? p3.y : p3.z, e = ax === 0 ? n3.x : ax === 1 ? n3.y : n3.z, [c1, c2, m1] = ax === 0 ? [p3.y, p3.z, n3.y] : ax === 1 ? [p3.x, p3.z, n3.x] : [p3.x, p3.y, n3.x]; if (abs(e) > .8) { a = AS.ring; u = c1 * 5 + off * .8 + .5; v = c2 * 5 + .3; } else { u = (abs(m1) > .7 ? c2 + .3 : c1) * 1.1 + off; v = l * .8 + off2; } }
      else if (uv) { u = uv.getX(i); v = uv.getY(i); }
      S[i * 3] = u; S[i * 3 + 1] = v; S[i * 3 + 2] = a + .05 + clamp(w) * .85;
    }
    for (const t of Object.keys(g.attributes)) if (t !== 'position' && t !== 'normal') g.deleteAttribute(t); g.clearGroups(); g = dye(g, c); g.setAttribute('aS', new T.BufferAttribute(S, 3)); g.applyMatrix4(m4.compose(p3.set(x, y, z), q4.setFromEuler(eu.set(rx, ry, rz)), typeof s === 'number' ? s3.setScalar(s) : s3.set(...s))); return k.raw(g);
  }; return k;
}
// The normals of something broken: faces that meet at less than `deg` run into each other, the others keep their edge. Wants shared corners, gives separate triangles
export function crease(g, deg = 34) {
  const ix = g.index.array, P = g.attributes.position, F = [], at = Array.from({ length: P.count }, () => []), a = new T.Vector3(), b = new T.Vector3(), c = new T.Vector3(), lim = Math.cos(deg * Math.PI / 180);
  for (let i = 0; i < ix.length; i += 3) { a.fromBufferAttribute(P, ix[i]); b.fromBufferAttribute(P, ix[i + 1]).sub(a); c.fromBufferAttribute(P, ix[i + 2]).sub(a); const f = b.clone().cross(c), l = f.length(); F.push([f, l > 1e-12 ? f.clone().divideScalar(l) : new T.Vector3(0, 1, 0)]); for (let j = 0; j < 3; j++) at[ix[i + j]].push(i / 3); }
  const o = g.toNonIndexed(), N = new Float32Array(ix.length * 3); for (let i = 0; i < ix.length; i++) { const me = F[i / 3 | 0][1]; a.set(0, 0, 0); for (const f of at[ix[i]]) if (F[f][1].dot(me) > lim) a.add(F[f][0]); if (a.lengthSq() < 1e-20) a.copy(me); a.normalize(); N[i * 3] = a.x; N[i * 3 + 1] = a.y; N[i * 3 + 2] = a.z; } o.setAttribute('normal', new T.BufferAttribute(N, 3)); return o;
}
// A thing that has been knocked over is a mesh of its own (world.js, giveway.js): it remembers where it stood, or its grain would jump the moment it falls
export function felled(geo, mat, tint = 1) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone(), P = g.attributes.position, n = P.count, tp = new Float32Array(n * 4), e = mat.elements, s = hypot(e[0], e[1], e[2]); for (let i = 0; i < n; i++) { const x = P.getX(i) * s, y = P.getY(i) * s, z = P.getZ(i) * s; tp[i * 4] = x + e[12] * .371; tp[i * 4 + 1] = y + e[13] * .371; tp[i * 4 + 2] = z + e[14] * .371; tp[i * 4 + 3] = y; }
  g.setAttribute('aTp', new T.BufferAttribute(tp, 4)); g.setAttribute('aTn', g.attributes.normal.clone()); g.applyMatrix4(mat); const c = g.attributes.color; if (tint !== 1) for (let i = 0; i < n; i++) c.setXYZ(i, c.getX(i) * tint, c.getY(i) * tint, c.getZ(i) * tint); return g;
}

/* ---------- the shader ---------- */
const OWN = ['stone', 'grain', 'rusty', 'steel']; export const cladU = GRIT ? texU(...OWN) : {};      // stain and road come with the ground's own
export const cladVS = { vs: 'attribute vec3 aS;varying vec3 vS,vTn;varying vec4 vTp;', vbegin: 'vS=aS;vTn=normal;\n#ifdef USE_INSTANCING\n{float sc=length(instanceMatrix[0].xyz);vTp=vec4(position*sc+instanceMatrix[3].xyz*.371,position.y*sc);}\n#else\nvTp=vec4(position,position.y);\n#endif\n' };
export const felledVS = { vs: 'attribute vec3 aS,aTn;attribute vec4 aTp;varying vec3 vS,vTn;varying vec4 vTp;', vbegin: 'vS=aS;vTn=aTn;vTp=aTp;' };
// CT: a picture from three sides. TB, UB: how much its relief rises from one pixel to the next, by the thing's own metres or by its aS
export const cladDecl = 'varying vec3 vS,vTn;varying vec4 vTp;vec2 gDH=vec2(0.);vec3 gEm=vec3(0.);\n' + (GRIT ? OWN.map(n => `uniform sampler2D t_${n};`).join('') + `vec3 tw,dX,dY;vec2 uX,uY;
  vec3 CT(sampler2D t,float s){vec3 o=vec3(0.);if(tw.x>.02)o+=textureGrad(t,vTp.zy*s,dX.zy*s,dY.zy*s).rgb*tw.x;if(tw.y>.02)o+=textureGrad(t,vTp.xz*s+.37,dX.xz*s,dY.xz*s).rgb*tw.y;if(tw.z>.02)o+=textureGrad(t,vTp.xy*s+.71,dX.xy*s,dY.xy*s).rgb*tw.z;return o;}
  vec2 RB(sampler2D t,vec2 q,vec2 a,vec2 b,vec3 m){const float e=.0026;float h=dot(textureGrad(t,q,a,b).rgb,m);vec2 g=vec2(dot(textureGrad(t,q+vec2(e,0.),a,b).rgb,m)-h,dot(textureGrad(t,q+vec2(0.,e),a,b).rgb,m)-h)/e;return vec2(dot(g,a),dot(g,b));}
  vec2 TB(sampler2D t,float s,vec3 m){vec2 o=vec2(0.);if(tw.x>.08)o+=tw.x*RB(t,vTp.zy*s,dX.zy*s,dY.zy*s,m);if(tw.y>.08)o+=tw.y*RB(t,vTp.xz*s+.37,dX.xz*s,dY.xz*s,m);if(tw.z>.08)o+=tw.z*RB(t,vTp.xy*s+.71,dX.xy*s,dY.xy*s,m);return o;}
  vec2 UB(sampler2D t,vec3 m){return RB(t,vS.xy,uX,uY,m);}
  vec3 rusty(vec3 st){vec3 r=cl(CT(t_rusty,1.7));return mix(vec3(.205,.092,.044),vec3(.095,.043,.027),smoothstep(.40,.62,lm(st)))*(.45+3.2*lm(r));}\n` : '');
const CODE = {
  rock: `vec3 s=CT(t_stone,.58);float big=textureLod(uN,vTp.xz*.11+vTp.y*.07,1.).r,t=s.r;b=mix(vec3(lm(b)),b,.70)*mix(vec3(1.),dt(vec3(t)),.62)*mix(.66,1.06,smoothstep(.22,.60,s.b));b=mix(b,b*vec3(1.12,.96,.78),smoothstep(.47,.66,big)*.7);b=mix(b,mix(b,vec3(.56,.54,.43),.55),smoothstep(.62,.76,t)*smoothstep(.54,.42,big)*.6);
    if(wr>.02){float mo=smoothstep(.44,.58,wr*.42+up*.34+(s.b-.5)*.55+(big-.5)*.5);b=mix(b,mix(vec3(.050,.066,.020),vec3(.155,.165,.055),smoothstep(.3,.75,t))*(.7+.6*big),mo);}if(nr>0.)gDH=TB(t_stone,.58,vec3(.40,0.,.60))*.050*nr;`,
  sand: `vec3 s=CT(t_stone,.36);float side=1.-tw.y,g=mix(s.r,s.g,side),y=vTp.y+(s.g-.5)*.16+textureLod(uN,vTp.xz*.03,1.).r*.8,l=textureLod(uN,vec2(.31,y*.071),1.).r;b*=mix(vec3(.62,.47,.42),vec3(1.16,1.12,1.02),smoothstep(.36,.60,l));b=mix(b,b*vec3(1.35,1.42,1.45),smoothstep(.80,.88,fract(y*.63))*smoothstep(1.,.95,fract(y*.63))*.6*side);
    b=mix(vec3(lm(b)),b,.88)*mix(vec3(1.),dt(vec3(g)),.68)*mix(.86,1.12,smoothstep(.3,.6,s.r));b=mix(b,b*vec3(.46,.36,.34),smoothstep(.52,.74,textureLod(uN,vec2((vTp.x+vTp.z)*.11,vTp.y*.012),1.).r)*side*.38);if(nr>0.)gDH=TB(t_stone,.36,tw.y>.6?vec3(.4,0.,.6):vec3(0.,1.,0.))*.075*nr;`,
  bark: `float h=textureGrad(t_grain,vS.xy,uX,uY).r,big=textureLod(uN,vec2(vTp.x+vTp.z,vTp.y*.6)*.22,1.).r;if(wr>.02){float k=smoothstep(.40,.54,h*.62+wr*.52+(big-.5)*.75);b=mix(vec3(.105,.078,.056)*(.35+1.5*h),b*mix(.62,1.06,smoothstep(.2,.7,h))*mix(.80,1.04,big),k);}else{b*=mix(.26,1.62,smoothstep(.20,.80,h));b=mix(vec3(lm(b)),b,mix(.55,1.2,big))*mix(.80,1.2,big);}if(nr>0.)gDH=UB(t_grain,vec3(1.,0.,0.))*.024*nr;`,
  wood: `float h=textureGrad(t_grain,vS.xy,uX,uY).g,big=textureLod(uN,vec2(vTp.x+vTp.z,vTp.y)*.31,1.).r;b=mix(vec3(lm(b)),b,.62)*mix(.30,1.45,smoothstep(.14,.82,h));b*=1.-.65*smoothstep(.27,.12,h);b=mix(b,vec3(lm(b))*vec3(1.06,1.03,.98),.45*smoothstep(.35,.65,big));b=mix(b,b*vec3(.30,.26,.24)+vec3(.004),wr*smoothstep(.15,.5,wr*.6+big*.5));if(nr>0.)gDH=UB(t_grain,vec3(0.,1.,0.))*.012*nr;`,
  ring: `vec2 q=vS.xy;float n=textureLod(uN,q*.13+.2,1.).r,r=length(q)*(1.+(n-.5)*.35),px=length(uX)+length(uY),a=atan(q.y,q.x),rg=sin(r*58.);b*=mix(1.,.72+.42*rg,smoothstep(.12,.03,px))*mix(.75,1.2,n);float c=abs(fract(a*.7958+n*1.2)-.5)*r;b*=mix(.25,1.,smoothstep(.0,.035+px,c+smoothstep(.55,1.05,r)*.05));b*=mix(1.,.55,smoothstep(.86,1.,length(q)));`,
  cactus: `b=mix(vec3(lm(b)),b,.72);float fx=fract(vS.x)-.5,c=cos(fx*6.2832),p=textureGrad(t_grain,vS.xy*vec2(.13,1.5),uX*vec2(.13,1.5),uY*vec2(.13,1.5)).b;b*=mix(.34,1.14,smoothstep(-1.,.55,c))*mix(.66,1.34,p);b=mix(b,b*vec3(1.30,1.16,.86),smoothstep(.35,1.,c)*.5);float co=smoothstep(.44,.58,wr*.9+(p-.5)*1.1+.06*c);b=mix(b,vec3(.215,.150,.085)*(.35+1.25*p),co*step(.02,wr));
    float fa=smoothstep(8.,3.5,ds);vec2 q=vec2(fx*.105,(fract(vS.y/.062+floor(vS.x)*.5)-.5)*.062);float rr=length(q),px=ds*.0009;if(fa>0.){float k=atan(q.y,q.x)*1.4324+.4,da=abs(fract(k+.5)-.5)/1.4324,sp=smoothstep(.0008+px,.0002,rr*da)*smoothstep(.034,.026,rr),wo=smoothstep(.0072+px,.0048,rr);b=mix(b,b*.55,smoothstep(.013,.006,rr)*fa*.6);b=mix(b,mix(vec3(.66,.52,.30),vec3(.30,.19,.10),rr*26.),sp*fa*.9);b=mix(b,vec3(.55,.47,.33),wo*fa*.9);}b=mix(b,vec3(.46,.40,.25),smoothstep(.72,1.,c)*.30*(1.-fa));
    gEm+=uHor*uHor*pow(1.-abs(dot(nw,vd)),3.)*.05*(1.-co);`,
  leaf: `float u=vS.x,v=vS.y;b*=(.62+.55*v)*(.9+.35*smoothstep(.30,.05,abs(u)));b*=.72+.62*textureLod(uN,vTp.xz*1.7+vTp.y,1.).r;b*=1.+.9*back;`,
  grass: `float u=vS.x,v=vS.y;b*=mix(.40,1.18,smoothstep(0.,.6,v))*(.86+.26*sin(u*6.+v*2.))*(.76+.5*textureLod(uN,vTp.xz*2.3,1.).r);b=mix(b,b*vec3(1.2,1.06,.8),smoothstep(.6,1.,v)*.6);b*=1.+1.1*back;`,
  iron: `vec3 st=CT(t_stain,.9),sp=CT(t_steel,1.8);float run=smoothstep(.50,.68,textureLod(uN,vec2((vTp.x+vTp.z)*.9,vTp.y*.05),1.).r)*(1.-tw.y),m=smoothstep(.46,.60,lm(st)*.75+smoothstep(.03,.25,sp.r-sp.b)*.12+wr*.62+run*.10-.12);b=mix(mix(vec3(lm(b)),b,.75)*dt(sp)*mix(.50,.72,lm(dt(st))),rusty(st),m);b=mix(b,b*vec3(.72,.55,.42),run*.45*(1.-m));gEm+=uHor*uHor*pow(1.-abs(dot(nw,vd)),4.)*.09*(1.-m);`,
  paint: `vec3 st=CT(t_stain,.8);float t=CT(t_stone,1.3).r,f=lm(st)*.75+t*.34,th=mix(.30,.72,wr),ch=smoothstep(th+.018,th-.018,f),rim=smoothstep(th+.09,th,f)*(1.-ch);b=mix(vec3(lm(b)),b,.88)*mix(vec3(1.),dt(st),.6)*mix(.88,1.06,t);b=mix(b,b*vec3(.62,.44,.32),rim*.7);b=mix(b,rusty(st),ch);`,
  concrete: `vec3 st=dt(CT(t_stain,.43)),gr=dt(CT(t_road,1.5));float run=smoothstep(.46,.70,textureLod(uN,vec2((vTp.x+vTp.z)*.45,vTp.y*.03),1.).r)*(1.-tw.y),pit=smoothstep(.34,.26,lm(CT(t_stain,2.9)));b*=mix(vec3(1.),st,.8)*mix(vec3(1.),gr,.55)*mix(vec3(1.),vec3(.60,.55,.50),run*.7)*(1.-pit*.45);if(nr>0.)gDH=TB(t_road,1.5,vec3(0.,1.,0.))*.005*nr;`,
  salt: `vec3 s=CT(t_stone,.9);float fr=1.-abs(dot(nw,vd));b*=mix(.60,.98,smoothstep(.28,.62,s.b))*mix(.84,1.,s.r);b=mix(b,b*vec3(1.02,.90,.86),smoothstep(.62,.36,s.r)*.4);b=mix(b,vec3(.80,.84,.90),fr*fr*.30);gEm+=uHor*uHor*(pow(fr,3.)*.14+smoothstep(.965,1.,fract(s.g*23.+dot(vd,vec3(3.1,2.3,4.7))*2.))*nr*.35*(1.-uNight));if(nr>0.)gDH=TB(t_stone,.9,vec3(.3,0.,.7))*.022*nr;`,
  glaze: `float fr=1.-abs(dot(nw,vd));vec3 rf=reflect(-vd,nw);b*=.80+.35*lm(dt(CT(t_stain,2.4)));gEm+=mix(uHor,uMid,clamp(rf.y,0.,1.))*mix(uHor,uMid,clamp(rf.y,0.,1.))*(.02+.30*fr*fr*fr)+pow(max(dot(rf,uSun),0.),90.)*vec3(1.4,1.3,1.1)*(1.-uNight);`,
  snow: `vec3 s=CT(t_stone,.33);b*=mix(.90,1.03,smoothstep(.3,.65,s.b));b=mix(b,b*vec3(.86,.92,1.),smoothstep(.55,.30,s.r)*.5+.3*(1.-max(nw.y,0.)));if(nr>0.){gEm+=vec3(.5)*smoothstep(.975,1.,fract(textureLod(uN,vTp.xz*3.1+vTp.y,0.).g*9.+dot(vd,vec3(3.1,2.3,4.7))))*nr*(1.-uNight);gDH=TB(t_stone,.33,vec3(.1,0.,.9))*.05*nr;}`,
  plain: `b*=mix(vec3(1.),dt(CT(t_stain,1.6)),.55)*.94;b=mix(b,vec3(.30,.235,.16)*.9,max(up,0.)*.16);`,
  // solar cells: squares of 156 mm, thin silver lines, dust that rain has pushed to the edges
  cell: `vec2 q=vTp.xz/.1575,w=(abs(dX.xz)+abs(dY.xz))/.1575+.012,a=abs(fract(q)-.5),f=abs(fract(q.yx*vec2(3.,0.)+vec2(0.,.5))-.5);float far=smoothstep(.9,.25,max(w.x,w.y)),ln=smoothstep(.5-w.x*1.4,.5-w.x*.3,a.x)+smoothstep(.5-w.y*1.4,.5-w.y*.3,a.y),bus=smoothstep(.055+w.y*2.,.02,f.x)*.45;vec2 id=floor(q);float hh=h21(id+7.);vec3 st=CT(t_stain,.5);b*=(.52+.40*hh)*mix(.8,1.1,lm(st));b=mix(b,vec3(.24,.26,.29),clamp(ln*.55+bus*.4,0.,1.)*far);b=mix(b,vec3(.24,.205,.15),smoothstep(.62,.95,lm(dt(st))*.55+wr*.55)*.7);gEm+=uMid*uMid*pow(1.-abs(dot(nw,vd)),3.)*.10*(1.-wr);`,
  // a branch of needles: a flat fan out of which the gaps between the needles are cut
  fir: `float u=vS.x,v=vS.y,au=abs(u),nd=fract(v*27.-au*7.),wd=(1.-v*v*.86)*(.78+.22*h21(floor(vec2(v*27.-au*7.,u*.5+3.))));if(ds<45.?au>wd||au>.10&&nd>.74:au>wd*.92)discard;float up2=nw.y*(gl_FrontFacing?1.:-1.),n=textureLod(uN,vTp.xz*.9+vTp.y*.3,1.).r;b*=mix(.42,1.25,smoothstep(0.,.8,au))*(.75+.5*n)*mix(.72,1.,smoothstep(.70,.30,nd));if(au<.07&&v<.8)b=vec3(.075,.052,.036);float sn=smoothstep(.50,.62,wr*.78+(1.-au)*.22+(n-.5)*.7-(nd>.45?.10:0.));b=mix(b,vec3(.76,.82,.90)*(.86+.2*n),sn*step(0.,up2)+sn*.12*step(up2,0.));`,
  wicker: `vec2 c=floor(vS.xy),f=fract(vS.xy);float o=mod(c.x+c.y,2.),e=o>.5?f.y:f.x,l=o>.5?f.x:f.y;b*=(.30+.95*sin(e*3.1416))*mix(.62,1.,sin(l*3.1416))*(.75+.5*h21(o>.5?vec2(c.y,floor(c.x*.5)):c.xy));`,
};
// the kinds a material may meet, or all: fewer make a smaller program
export const cladGLSL = kinds => GRIT ? `{float kd=floor(vS.z),wr=clamp((vS.z-kd-.05)/.85,0.,1.),ds=length(vViewPosition),nr=smoothstep(17.,5.,ds);vec3 b=diffuseColor.rgb,nw=normalize(vWn),vd=normalize(cameraPosition-vWp);float up=nw.y,back=pow(max(dot(-vd,uSun),0.),3.)*(1.-uNight);
  dX=dFdx(vTp.xyz);dY=dFdy(vTp.xyz);uX=dFdx(vS.xy);uY=dFdy(vS.xy);tw=pow(abs(normalize(vTn)),vec3(5.));tw/=tw.x+tw.y+tw.z;
  ${(kinds || Object.keys(CODE)).map(n => `if(kd==${AS[n]}.){${CODE[n]}}`).join('\n  else ')}\n  diffuseColor.rgb=b;}` : '';
export const cladNorm = GRIT ? '#include <normal_fragment_maps>\nif(gDH!=vec2(0.)){vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float dt1=dot(sx,r1);normal=normalize(abs(dt1)*normal-sign(dt1)*(gDH.x*r1+gDH.y*r2));}' : '#include <normal_fragment_maps>';
// blades and leaves: light from above whichever side one sees
export const leafNorm = GRIT ? 'if(vS.z>5.&&vS.z<7.)normal=normalize(vNormal);' : '';
export const cladEmis = 'totalEmissiveRadiance+=gEm;';

// A piece from Blender (art/moulds) in a kit of this kind: what its surface was called says what it is made of. Wood, bark and cactus need to know which way their grain runs: along the longest side of every loose piece
export function mould(k, name, o = {}) {
  const { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1, wear = 0, tint = {} } = o, m = new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), typeof s === 'number' ? new T.Vector3(s, s, s) : new T.Vector3(...s)), c = new T.Color();
  for (const g of pieces(name)) {
    const kind = g.tint in AS ? g.tint : g.surf in AS ? g.surf : 'plain', n = g.I.length, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n * 3), t = tint[kind] !== undefined ? c.set(tint[kind]) : null, w = typeof wear === 'number' ? wear : wear[kind] ?? 0;
    for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const q = g.I[i] * 3 + j; P[i * 3 + j] = g.P[q]; N[i * 3 + j] = g.N[q]; C[i * 3 + j] = g.C[q] * (t ? [t.r, t.g, t.b][j] : 1); }
    if (['wood', 'bark', 'cactus', 'wicker'].includes(kind)) grain(P, S, kind);
    for (let i = 0; i < n; i++) S[i * 3 + 2] = AS[kind] + .05 + clamp(typeof w === 'function' ? w(p3.fromArray(P, i * 3), n3.fromArray(N, i * 3)) : w) * .85;
    const b = new T.BufferGeometry(); for (const [a, v] of [['position', P], ['normal', N], ['color', C]]) b.setAttribute(a, new T.BufferAttribute(v, 3)); if (!k.plain) b.setAttribute('aS', new T.BufferAttribute(S, 3)); k.raw(b.applyMatrix4(m));
  } return k;
}
function grain(P, S, kind) {
  const n = P.length / 3, key = i => Math.round(P[i * 3] * 2000) + ',' + Math.round(P[i * 3 + 1] * 2000) + ',' + Math.round(P[i * 3 + 2] * 2000), up = new Map(), find = a => { let r = a; while (up.get(r) !== r) r = up.get(r); while (up.get(a) !== r) { const q = up.get(a); up.set(a, r); a = q; } return r; };
  for (let i = 0; i < n; i += 3) { const a = [key(i), key(i + 1), key(i + 2)]; for (const q of a) if (!up.has(q)) up.set(q, q); up.set(find(a[1]), find(a[0])); up.set(find(a[2]), find(a[0])); } const L = new Map(); for (let i = 0; i < n; i += 3) { const r = find(key(i)); if (!L.has(r)) L.set(r, []); L.get(r).push(i); }
  for (const l of L.values()) {                                         // the longest way through it, found by walking from the far end to the far end
    const v = [0, 0, 0]; for (const i of l) for (let j = 0; j < 9; j++) v[j % 3] += P[i * 3 + j] / l.length / 3; const mid = new T.Vector3(...v), far = q => { let b = null, d = -1; for (const i of l) for (let j = 0; j < 3; j++) { p3.fromArray(P, (i + j) * 3); const e = p3.distanceToSquared(q); if (e > d) { d = e; b = p3.clone(); } } return b; }, A = far(mid), B = far(A), ax = B.clone().sub(A), len = ax.length() || 1; ax.divideScalar(len); if (ax.y < 0) ax.negate();
    const u = new T.Vector3(abs(ax.y) > .9 ? 1 : 0, abs(ax.y) > .9 ? 0 : 1, 0).cross(ax).normalize(), w = u.clone().cross(ax); let r = 0, m = 0; for (const i of l) for (let j = 0; j < 3; j++) { p3.fromArray(P, (i + j) * 3).sub(mid); r += hypot(p3.dot(u), p3.dot(w)); m++; } r = max(.01, r / m); const t = kind === 'wicker' ? 16 : around(r), dense = clamp(t / (TAU * r), .6, 3), at = len * 7.13 % 1;
    for (const i of l) { const a = [0, 1, 2].map(j => { p3.fromArray(P, (i + j) * 3).sub(mid); return [Math.atan2(p3.dot(w), p3.dot(u)) / TAU, p3.dot(ax)]; }); for (const q of a.slice(1)) q[0] -= Math.round(q[0] - a[0][0]); a.forEach(([x, y], j) => { S[(i + j) * 3] = x * t; S[(i + j) * 3 + 1] = y * dense + at; }); } }
}
