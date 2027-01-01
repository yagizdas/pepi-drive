// The Pepis keep their silly bodies and get a surface that is far too real for them: pores, wrinkles, sweat, veins in the eyes, weave, leather, and actual hairs.
//   kinds(...)      what every corner of the model is: 0 cloth, 1 skin, 2 hair, 3 eyes and other pictures on the head, 4 leather
//   real(base, o)   the material: base with all of that worked out in the shader, in the space of the rest pose (attribute `rest`: place and kind)
//   hairs(d, o)     thin blades that grow out of the skin and out of the hair, as one more part of the figure
import * as T from 'three';

const near = (c, t) => { const l = v => v[0] + v[1] + v[2] + 1e-4, a = l(c), b = l(t); return a / b > .5 && a / b < 1.5 && Math.abs(c[0] / a - t[0] / b) + Math.abs(c[1] / a - t[1] / b) + Math.abs(c[2] / a - t[2] / b) < .13; };
export function kinds({ P, C, B, W, X, parts }, tone, HEAD, S, plain) {
  const n = P.length / 3, K = new Float32Array(n * 4), t = tone.toArray();
  for (let i = 0; i < n; i++) { const c = [C[i * 3], C[i * 3 + 1], C[i * 3 + 2]], b = W[i * 4] >= W[i * 4 + 1] ? B[i * 4] : B[i * 4 + 1], l = c[0] * .3 + c[1] * .6 + c[2] * .1; for (let k = 0; k < 3; k++) K[i * 4 + k] = P[i * 3 + k]; K[i * 4 + 3] = near(c, t) ? 1 : b === HEAD && l < .2 && Math.max(...c) - Math.min(...c) < .2 && P[i * 3 + 1] > 1.9 * S ? 2 : 0; }
  for (const [cls, start, count] of parts) if (cls.startsWith('tex') || cls === 'gloss') for (let i = start; i < start + count; i++) { const v = X[i], b = B[v * 4]; K[v * 4 + 3] = cls === 'gloss' ? (b === HEAD ? 5 : 4) : b === HEAD && !plain ? 3 : 5; }
  return K;
}

const NOISE = `
float rh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
float rn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(rh(i),rh(i+vec3(1,0,0)),f.x),mix(rh(i+vec3(0,1,0)),rh(i+vec3(1,1,0)),f.x),f.y),mix(mix(rh(i+vec3(0,0,1)),rh(i+vec3(1,0,1)),f.x),mix(rh(i+vec3(0,1,1)),rh(i+vec3(1,1,1)),f.x),f.y),f.z);}
float rf(vec3 p){return rn(p)*.5+rn(p*2.03+7.)*.3+rn(p*4.1+3.)*.2;}
vec2 rw(vec3 p){vec3 i=floor(p),f=fract(p);float a=9.,b=9.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 g=vec3(x,y,z);vec3 q=g+vec3(rh(i+g),rh(i+g+31.),rh(i+g+67.))-f;float d=dot(q,q);if(d<a){b=a;a=d;}else if(d<b)b=d;}return sqrt(vec2(a,b));}
float ridge(float v){return 1.-abs(v*2.-1.);}
`;
const made = new WeakMap();
export function real(base, { S, tone, head = 2.48, calm = false }) {      // calm: your own arms, a hand's width from the eye. No sweat, folds, moles or veins that stand out: there they look like holes
  let m = made.get(base); if (m) return m; m = base.clone(); made.set(base, m); const was = base.onBeforeCompile, key = base.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) {
    was.call(this, s, r); s.uniforms.uSkin = { value: tone };
    s.vertexShader = 'attribute vec4 rest;varying vec4 vR;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvR=rest;');
    s.fragmentShader = 'varying vec4 vR;uniform vec3 uSkin;float rBump=0.;float rSheen=0.;float rRough=-1.;vec3 rGlow=vec3(0.);\n' + NOISE + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 p=vR.xyz,q=p*1000.;float k=vR.w,px=length(fwidth(p))*1000.;float near1=smoothstep(2.6,.5,px),near2=smoothstep(9.,2.,px);vec3 c=diffuseColor.rgb;float hy=(p.y-${(head * S).toFixed(4)})*1000.;float fineB=smoothstep(1.3,.35,px);
 if(k>2.5&&k<3.5||k>4.5&&k<5.5){float a=dot(c,vec3(1.))+1e-4,b=dot(uSkin,vec3(1.));vec3 e=abs(c/a-uSkin/b);float t=e.r+e.g+e.b;if(t<(k>4.5?.10:.17)&&a/b>.42&&a/b<1.7)k=1.;else if(k>4.5)k=0.;}      // pictures hold skin, eyes and cloth: the colour says which
 if(k>.5&&k<1.5){
  float blot=rf(q*.018),fine=rf(q*.09);vec2 w=rw(q*vec3(.30)+rn(q*.05)*1.5);float pore=smoothstep(.42,.10,w.x)*near1;
  c*=mix(vec3(1.),vec3(1.10,.80,.74),smoothstep(.46,.74,blot)*.75);c*=.90+.2*fine;                                   // red patches
  float vein=smoothstep(.93,.995,ridge(rf(q*.013+40.)))*smoothstep(.45,.65,rn(q*.011+9.));c=mix(c,c*vec3(.74,.86,1.),vein*.40*near2);
  float mole=smoothstep(.10,.05,rw(q*.018+5.).x);c=mix(c,c*vec3(.36,.22,.17),mole*${calm ? '.0' : '.75'});float frek=smoothstep(.30,.16,rw(q*.11+11.).x)*smoothstep(.52,.68,rn(q*.02+50.));c=mix(c,c*vec3(.72,.52,.40),frek*${calm ? '.12' : '.6'});
  c*=1.-pore*.34;float lines=0.;
  if(p.y>${(2.06 * S).toFixed(4)}&&p.z>0.){float wob=(rn(vec3(q.x*.03,1.,2.))-.5)*9.+(rn(q*.09)-.5)*3.;float brow=smoothstep(62.,78.,hy)*smoothstep(150.,120.,hy)*smoothstep(150.,90.,abs(q.x));lines+=brow*pow(ridge(fract((hy+wob)/17.)),7.);   // forehead
   vec2 e=vec2(abs(q.x)-150.,hy-12.);float a=atan(e.y,e.x),l=length(e);lines+=.8*smoothstep(58.,40.,l)*smoothstep(14.,24.,l)*smoothstep(1.1,.5,abs(a))*pow(ridge(fract(a*2.6+(rn(q*.06)-.5)*.35)),6.);                                                  // crow's feet
   vec2 b=vec2(abs(q.x)-68.,hy+26.);lines+=.7*smoothstep(3.2,.4,abs(length(b*vec2(.8,1.5))-46.+rn(q*.08)*4.))*step(b.y,-4.);c=mix(c,c*vec3(.80,.62,.66),smoothstep(44.,20.,length(b*vec2(.8,1.7)))*.45); }                                              // bags under the eyes
  else {float fold=pow(ridge(fract(q.y/23.+rn(q*vec3(.02,.05,.02))*1.6)),12.)*smoothstep(.45,.7,rn(q*.014+3.));lines+=fold*.7;}
  ${calm ? 'lines*=.2;' : ''}float net=smoothstep(.16,.0,w.y-w.x)*.35*near1;c*=1.-lines*.38;c*=mix(vec3(1.),vec3(.96,.80,.76),lines*.6);
  float oil=smoothstep(.40,.72,rf(q*.024+21.));if(p.y>${(2.06 * S).toFixed(4)})oil=max(oil,smoothstep(80.,20.,abs(q.x))*.8);vec2 dr=rw(q*.075+77.);float drop=smoothstep(.27,.20,dr.x)*step(.52,rn(q*.02+5.))*near2;
  ${calm ? 'drop=0.;lines=0.;mole=0.;vein=0.;' : ''}
  rBump=-pore*.6*fineB-lines*2.6-net*.35*fineB+fine*1.1*near2+blot*2.2+mole*1.4+vein*.7+drop*2.2*sqrt(max(0.,1.-dr.x*dr.x/.075));rRough=mix(mix(.62,.34,oil),.06,drop)+pore*.15;rSheen=1.;
 } else if(k>1.5&&k<2.5){
  vec3 u=q+vec3(rn(q*.02)*26.,0.,rn(q*.02+9.)*26.);float st=rn(u*vec3(.62,.022,.62)),s2=rn(u*vec3(.30,.010,.30)+5.);s2=smoothstep(.15,.85,s2);float f=mix(.5,st,smoothstep(2.4,.7,px));
  c*=.30+.55*s2+.75*f*(.35+s2);c+=vec3(.055,.034,.018)*pow(f,3.);c=mix(c,vec3(.40,.37,.33),step(.90,rn(u*vec3(.5,.008,.5)+31.))*.40*near2);rBump=(f*1.2*fineB+s2*3.4*smoothstep(3.,.9,px));rRough=mix(.70,.34,s2);rSheen=.25;      // strands, a few grey ones
 } else if(k>2.5&&k<3.5){
  float l=dot(c,vec3(.33)),sat=max(max(c.r,c.g),c.b)-min(min(c.r,c.g),c.b),white=smoothstep(.45,.70,l)*smoothstep(.22,.08,sat);vec3 u=q+vec3(rn(q*.09),rn(q*.09+3.),0.)*9.;float v=smoothstep(.86,.99,ridge(rf(u*.055)))+.7*smoothstep(.90,.99,ridge(rf(u*.12+9.)));
  c=mix(c,mix(c*vec3(1.,.94,.86),vec3(.72,.10,.07),clamp(v*.62,0.,.75)),white);rRough=mix(.55,.05,max(white,smoothstep(.12,.02,l)*smoothstep(34.,26.,abs(hy-12.))));      // bloodshot and wet
 } else if(k>3.5&&k<4.5){
  vec2 w=rw(q*.16+rn(q*.04)*2.);float cr=smoothstep(.20,.02,w.y-w.x)*smoothstep(3.,1.,px),cs=pow(ridge(rf(q*.016)),9.);c*=1.-cr*.35;c=mix(c,c*2.2+vec3(.02,.015,.010),cs*.5);rBump=-cr*.9*fineB+rn(q*.02)*6.-cs*1.2*fineB;rRough=mix(.36,.72,cs)+cr*.2;     // cracked leather
 } else if(k<.5){
  float a=sin(q.x*2.2)*sin(q.y*2.2),b=sin(q.x*2.2+q.z*2.2+1.57)*sin(q.y*2.2+1.57);float knit=(a+b)*.5*near1;float wr=rf(vec3(q.x*.012,q.y*.030,q.z*.012)),fold=pow(ridge(wr),4.);float pill=smoothstep(.17,.08,rw(q*.09+3.).x)*step(.6,rn(q*.03));
  c*=1.+knit*.20;c*=.80+.32*wr+fold*.06;c+=pill*.045*near2;
  float pit=smoothstep(95.,30.,length((vec3(abs(q.x)-232.,q.y-${(1.36 * S * 1000).toFixed(1)},q.z)+(rn(q*.05)-.5)*30.)*vec3(1.,.75,.8)));float bib=smoothstep(80.,20.,length((vec2(q.x,q.y-${(1.72 * S * 1000).toFixed(1)})+(rn(q*.04+8.)-.5)*36.)*vec2(.9,.6)))*step(0.,q.z);float wet=max(pit,bib*.8)*step(${(.9 * S).toFixed(3)},p.y)*step(p.y,${(2.02 * S).toFixed(3)});float ring=smoothstep(.10,.30,wet)*smoothstep(.55,.32,wet);
  c*=1.-wet*.42;c+=ring*.10*(.02+c);float dust=smoothstep(${(.5 * S * 1000).toFixed(1)},0.,q.y)*rn(q*.03);c=mix(c,vec3(.42,.30,.17),dust*.45);
  rBump=knit*.32*fineB+wr*7.+fold*3.2+pill*.6*fineB;rRough=mix(.93,.66,wet);rSheen=.35;
 }
 diffuseColor.rgb=c; }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nif(rRough>=0.)roughnessFactor=clamp(rRough,.04,1.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ float h=rBump*.001;vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition);vec3 a=cross(dy,normal),b=cross(normal,dx);float det=dot(dx,a);vec3 g=sign(det)*(dFdx(h)*a+dFdy(h)*b);normal=normalize(max(abs(det),1e-9)*normal-g*1.0*float(abs(det)>1e-12)); }`)
      .replace('#include <opaque_fragment>', `{float f=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);float l=dot(outgoingLight,vec3(.33));outgoingLight+=rSheen*f*l*(vR.w>.5&&vR.w<1.5?vec3(.55,.24,.16):vec3(.35));}\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = function () { return key.call(this) + 'real' + head + calm; }; return m;
}

/* A mouth that opens. The lower lip and the chin hang on the bone after the last of BONES (cast.js); how far that one has come down is how far the mouth is open, and the opening is drawn where the skin is now, not where it was: coarse triangles do not show. So everybody with the same face still talks for themselves.
   lip: [height of the line between the lips in the middle, how much higher it is in the corners, half its width, painted on or modelled, colour of the lip] */
export function talks(base, lip, jaw, head) {
  const m = base.clone(), was = base.onBeforeCompile, key = base.customProgramCacheKey, n = v => v.toFixed(5), [y, up, w, drawn, colour] = lip;
  m.onBeforeCompile = function (s, r) {
    was.call(this, s, r); s.uniforms.uLip = { value: new T.Vector4(y, up, w, drawn) }; s.uniforms.uLipC = { value: new T.Color(colour) };
    s.vertexShader = 'varying vec4 vLip;uniform vec4 uLip;\n' + s.vertexShader.replace('#include <project_vertex>', `vLip=vec4(position,0.);
#ifdef USE_SKINNING
{mat4 d=inverse(getBoneMatrix(${n(head)}))*getBoneMatrix(${n(jaw)});vec4 q=vec4(0.,uLip.x,uLip.w>.5?.2:.13,1.),r=vec4(position,1.);vLip.w=skinIndex.w>.5?0.:length((d*q-q).xyz);/* 1 in the fourth place: a tuft of hair, no mouth on that */if(int(skinIndex.z)==${jaw})vLip.xyz=mix(r.xyz,(d*r).xyz,skinWeight.z/max(skinWeight.x+skinWeight.y+skinWeight.z,1e-4));}
#endif
#include <project_vertex>`);
    s.fragmentShader = 'varying vec4 vLip;uniform vec4 uLip;uniform vec3 uLipC;\n' + s.fragmentShader.replace('#include <roughnessmap_fragment>', `{ float o=vLip.w,u=vLip.x/uLip.z,c=max(o*.5,1e-5),v=uLip.x+uLip.y*u*u-vLip.y-c,lipH=.0075*smoothstep(0.,.006,o),e=u*u+v*v/(c*c),e2=u*u/1.17+v*v/((c+lipH)*(c+lipH)),a=fwidth(e),a2=fwidth(e2),on=step(.0008,o)*step(.04,vLip.z)*step(.005,uLip.z);
 float rim=(1.-smoothstep(1.-a2,1.+a2,e2))*smoothstep(-.2*c,.2*c,v)*uLip.w,hole=1.-smoothstep(1.-a,1.+a,e);vec3 inside=vec3(.030,.008,.008);inside=mix(inside,vec3(.22,.040,.038),smoothstep(.15*c,.75*c,v)*smoothstep(.75,.45,abs(u)));inside=mix(inside,mix(vec3(.40,.36,.29),vec3(.62,.57,.46),uLip.w),smoothstep(-.34*c,-.42*c,v)*smoothstep(.80,.74,abs(u))*smoothstep(.003,.007,o));
 diffuseColor.rgb=mix(mix(diffuseColor.rgb,uLipC*(.8+.35*smoothstep(c+lipH,c,v)),rim*on),inside,hole*on); }
#include <roughnessmap_fragment>`);
  };
  m.customProgramCacheKey = function () { return key.call(this) + 'talks'; }; return m;
}

/* Hairs: on arms and legs (more of them on a bare chest), short ones on the head's outline, wild ones out of the hair. Every blade is two thin crossed strips of three corners that hang on the bone of the skin below */
export function hairs(d, { K, S, HEAD, LIMBS, CHEST, seed = 1, tint }) {
  let h = seed * 7919 + 17; const r = () => (h = (h * 16807) % 2147483647) / 2147483647; const { P, N, C, X, B, W } = d, spots = [], area = []; let sum = 0; const matte = d.parts.filter(p => p[0] === 'matte');
  const dark = [0, 0, 0]; let nd = 0; for (let i = 0; i < K.length / 4; i++) if (K[i * 4 + 3] === 2) { for (let k = 0; k < 3; k++) dark[k] += C[i * 3 + k]; nd++; } if (nd) for (let k = 0; k < 3; k++) dark[k] = dark[k] / nd * .8; else dark.fill(.03);
  for (const [, s, c] of matte) for (let i = s; i < s + c; i += 3) {
    const a = X[i], b = X[i + 1], e = X[i + 2], kind = K[a * 4 + 3], bone = B[a * 4]; let w = 0; if (kind === 2) w = 3.4; else if (kind === 1) w = LIMBS.includes(bone) ? 2.6 : bone === CHEST ? 2.4 : bone === HEAD && P[a * 3 + 1] < 2.3 * S && Math.abs(P[a * 3]) > .37 * S ? 2 : 0; if (!w) continue;
    const u = [0, 1, 2].map(k => P[b * 3 + k] - P[a * 3 + k]), v = [0, 1, 2].map(k => P[e * 3 + k] - P[a * 3 + k]), A = Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) * w; if (A > 0) { sum += A; spots.push([a, b, e, kind]); area.push(sum); }
  }
  if (!spots.length) return null; const n = 3400, vp = [], vn = [], vc = [], vu = [], vb = [], vw = [], vk = [], ix = [];
  for (let i = 0; i < n; i++) {
    const t = r() * sum; let lo = 0, hi = area.length - 1; while (lo < hi) { const m = lo + hi >> 1; if (area[m] < t) lo = m + 1; else hi = m; } const [a, b, e, kind] = spots[lo]; let x = r(), y = r(); if (x + y > 1) { x = 1 - x; y = 1 - y; } const z = 1 - x - y, at = (Q, k) => Q[a * 3 + k] * z + Q[b * 3 + k] * x + Q[e * 3 + k] * y, p = [0, 1, 2].map(k => at(P, k)), o = [0, 1, 2].map(k => at(N, k));
    const wild = kind === 2, len = wild ? .016 + r() ** 3 * .055 : .007 + r() * .013, wide = wild ? .00055 : .00050, g = wild ? -.2 : -.55, dir = [o[0] * .8 + (r() - .5) * 1.1, o[1] * .8 + g + (r() - .5) * .9, o[2] * .8 + (r() - .5) * 1.1], l = Math.hypot(...dir) || 1, c = wild ? dark.map(v => v * (.7 + r() * 1.1) + .004) : dark.map(v => v * .8 + .012), w0 = vp.length / 3; let sx = dir[2], sz = -dir[0]; const sl = Math.hypot(sx, sz) || 1; sx /= sl; sz /= sl;
    for (const [q, wd] of [[0, 1], [.55, .75], [1, 0]]) for (const s of wd ? [-1, 1] : [0]) { vp.push(p[0] + dir[0] / l * len * q + sx * s * wide * wd, p[1] + dir[1] / l * len * q - len * q * q * (wild ? .55 : .35), p[2] + dir[2] / l * len * q + sz * s * wide * wd); vn.push(...o); vc.push(...c); vu.push(0, 0); vk.push(0, 0, 0, 6); for (let k = 0; k < 4; k++) { vb.push(B[a * 4 + k]); vw.push(W[a * 4 + k]); } }
    ix.push(w0, w0 + 1, w0 + 2, w0 + 1, w0 + 3, w0 + 2, w0 + 2, w0 + 3, w0 + 4);
  }
  return { P: new Float32Array(vp), N: new Float32Array(vn), C: new Float32Array(vc), U: new Float32Array(vu), B: new Uint8Array(vb), W: new Uint8Array(vw), K: new Float32Array(vk), X: ix };
}
