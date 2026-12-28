// The look of the wasteland: one noise tile, a few shared materials, the sky, falling weather, plants, rocks, junk and the sign shop.
// Shapes and pictures only. Where things stand, what the ground does and what the weather is up to: src/mods/world.js.
import * as T from 'three'; import { groundDecl, groundU, groundGLSL, rockGLSL } from '../look.js';
import { mergeGeometries, mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { PI, TAU, clamp, lerp, smooth, rng, hash, vnoise, kit } from '../lib.js'; import { weld } from '../quick.js';

const { sin, cos, abs, hypot, floor, min, max } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), C = c => new T.Color(c);
export const raw = h => new T.Color().setHex(parseInt(h.slice(1), 16), T.LinearSRGBColorSpace);      // sky and fog are mixed as the eye sees them, after tone mapping
const val = v => ({ value: v });

/* ---------- uniforms every material here shares ---------- */
export const U = {
  uTime: val(0), uTop: val(C('#4a82a8')), uMid: val(C('#9fbccb')), uHor: val(C('#e6c79a')), uGlow: val(C('#000')), uSun: val(V(0, 1, 0)), uMoon: val(V(0, -1, 0)), uDisc: val(1), uNight: val(0),
  uCloud: val(.3), uCloudLit: val(C('#fff')), uCloudDark: val(C('#99a')), uFlash: val(0), uFar: val(new T.Vector4(.05, 0, 1, 0)), uFarCol: val(C('#776655')), uGround: val(C('#b98a55')), uLin: val(0),
  uWet: val(0), uRain: val(0), uSnow: val(0), uFreeze: val(0), uHeat: val(0), uGust: val(new T.Vector3(1, 0, .3)), uBack: val(-1e5), uEnd: val(1e9), uSkew: val(0), uLag: val(0), uLine: val(C('#efe6d0')), uFair: val(0), uShade: val(0), uDrift: val(new T.Vector2()), uN: val(null), uTilt: val(0),
  // the made world ends somewhere ahead: uOn 1 while that is in sight, uBeat local z the work has reached (moves in thumps), uHit 1 at a thump, uSkyOn how much of it the sky shows, uWho the players, uDab where the line changes colour
  uOn: val(0), uShip: val(new T.Matrix4()), uInn: val(0), uBeat: val(1e6), uHit: val(0), uSkyOn: val(0), uWho: val(Array.from({ length: 6 }, () => V(0, -1e4, 0))), uDab: val(1e9), uLine2: val(C('#efe6d0')), uVoid: val(C('#000')), uLattice: val(C('#fff')), uChalk: val(C('#fff')), uHaze: val(C('#e6c79a')), uFogD: val(new T.Vector2(90, 870)), uMurk: val(0), uLit: val(1),
  // something far heavier than the land (art/hole.js): where it is, how long it pulls already (0..1). What it has swallowed (all within 200 m) stays away: world.js makes that land bare
  uSuck: val(new T.Vector4(0, 0, 0, 0)) /* the last number of a new Vector4 is 1, not 0 */,
};
U.uVoid.value.copy(raw('#080a12')); U.uLattice.value.copy(raw('#ff6a35')); U.uChalk.value.copy(raw('#f3e6c8'));

/* ---------- the noise tile: r soft clouds, g grit, b pebbles, a distance to a crack; JS reads the same numbers as the shaders ---------- */
const TN = 512; let tileData = null;
function makeTile() {
  const d = new Uint8Array(TN * TN * 4), wrap = (i, p) => ((i % p) + p) % p, K = 24, pts = [];
  const vn = (x, y, p, s) => { const i = floor(x), j = floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const x0 = wrap(i, p), x1 = wrap(i + 1, p), y0 = wrap(j, p), y1 = wrap(j + 1, p); return lerp(lerp(hash(x0, y0, s), hash(x1, y0, s), a), lerp(hash(x0, y1, s), hash(x1, y1, s), a), b); };
  for (let i = 0; i < K * K; i++) pts.push((i % K) + .15 + hash(i, 5) * .7, floor(i / K) + .15 + hash(i, 9) * .7);
  for (let y = 0, k = 0; y < TN; y++) for (let x = 0; x < TN; x++, k += 4) {
    const u = x / TN, v = y / TN; let a = 0, b = 0, s = .5; for (let o = 0, f = 4; o < 5; o++, f *= 2, s /= 2) a += s * vn(u * f, v * f, f, o); s = .55; for (let o = 0, f = 64; o < 3; o++, f *= 2, s /= 2) b += s * vn(u * f, v * f, f, 20 + o);
    const wx = u * K + (vn(u * 32, v * 32, 32, 40) - .5) * .5, wy = v * K + (vn(u * 32, v * 32, 32, 41) - .5) * .5, cx = floor(wx), cy = floor(wy); let m = 9, m2 = 9;
    for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const q = (wrap(cy + j, K) * K + wrap(cx + i, K)) * 2, h = hypot(pts[q] - wrap(cx + i, K) + cx + i - wx, pts[q + 1] - wrap(cy + j, K) + cy + j - wy); if (h < m) { m2 = m; m = h; } else if (h < m2) m2 = h; }
    d[k] = clamp((a - .24) * 1.9) * 255; d[k + 1] = clamp((b - .2) * 1.65) * 255; d[k + 2] = clamp(1 - m * 1.25) * 255; d[k + 3] = clamp((m2 - m) * 1.5) * 255;
  }
  tileData = d; const t = new T.DataTexture(d, TN, TN); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; U.uN.value = t;
}
export function tile(u, v, ch) {                                       // same bilinear lookup the graphics card does
  if (!tileData) makeTile(); u = u * TN - .5; v = v * TN - .5; const i = floor(u), j = floor(v), a = u - i, b = v - j, g = (x, y) => tileData[(((y & 511) << 9) + (x & 511)) * 4 + ch]; return lerp(lerp(g(i, j), g(i + 1, j), a), lerp(g(i, j + 1), g(i + 1, j + 1), a), b) / 255;
}
export const puddle = (x, z) => tile(x / 32, z / 32, 0) * .72 + tile(x / 8, z / 8, 0) * .28;                              // compare with 1 - wet * .45, like the shader does

/* ---------- materials ---------- */
/* ---------- the world while it is being made. s = metres the work is past a spot (negative: not there yet). Bands, in metres of s:
   Ending A (src/ending.js, uLag 0):
   ground   ..-160 nothing, survey points   -160 flat lattice   -112 heaves, one octave per 9.5 m   -52 flat colour blocks   -24 noise   -13 real colour
   things   -14 wire   0 plaster   11 dipped in paint           road, line: right behind the machine (uEnd)
   Ending B (uLag = LAG, uEx 1):
   ground   the same up to -52 flat colour blocks   LAG-62 the real ground without its colour   LAG-52 done, long before it comes out behind the machine
   things   -10 wire, on ground that is not real either   LAG-62 themselves, in one step and with their colour, up to 7 m later: no plaster, nothing that grows or is dipped (user: whatever the machine has gone past is finished). Under the hull: hidden           road: from the roller on (uEnd)   lines: 5.1 m behind it, where the brush is (ROLL in art/exhaust.js)
   LAG: the machine is 80 m long, so the last steps happen just behind its back, where people drive
   Everything jumps with uBeat and every cell has its own small delay, so it arrives piece by piece. Around players the true shape always shows as lattice. ---------- */
export const LAG = 82;
const BAND = '\n#define uEx (uLag/82.)\nuniform float uLag,uOn,uBeat,uHit,uLit;uniform vec3 uVoid,uLattice,uChalk,uHaze,uWho[6];uniform vec2 uFogD;float h21(vec2 p){p=fract(p*vec2(.12334,.45621));p+=dot(p,p+45.32);return fract(p.x*p.y);}float nearWho(vec3 p){float d=1e9;for(int i=0;i<6;i++)d=min(d,distance(p.xz,uWho[i].xz));return smoothstep(44.,20.,d);}\n';
const NET = f => `vec2 q=vec2(vLp.y,(vLp.x-vLp.z)*.71)*${f}+.31;vec2 fw=fwidth(q);vec2 a=abs(fract(q-.5)-.5)/max(fw,1e-4);float l=max(1.-min(min(a.x,a.y)/1.3,1.),.25*step(.4,max(fw.x,fw.y)));gl_FragColor.rgb=mix(uVoid*1.6,mix(uLattice,uChalk,.45),l*(.75+.4*uHit));`;
const POPV = 'varying float vPs;varying vec3 vLp;uniform mat4 uShip;uniform float uInn;', POP = `vLp=position;vPs=1e3;if(uOn>.5){vec4 ap=vec4(0.,0.,0.,1.);
  #ifdef USE_INSTANCING
  ap=instanceMatrix*ap;
  #endif
  ap=modelMatrix*ap;vPs=uBeat-uLag*(20./82.)-ap.z-h21(floor(mod(ap.xz,1024.)*3.))*(14.-7.*uEx);float pp=clamp((vPs+14.)/4.,0.,1.)-1.;transformed*=uEx>.5?max(step(-30.,vPs),nearWho(ap.xyz)):max(1.+2.7*pp*pp*pp+1.7*pp*pp,vPs<-10.?nearWho(ap.xyz):0.);if(uInn>.5){vec3 si=abs((uShip*ap).xyz-vec3(0.,0.,-34.));transformed*=uEx>.5?max(step(25.,si.x),step(44.,si.z)):max(smoothstep(24.,26.,si.x),smoothstep(46.,50.,si.z));}}
`, POPF = f => `if(vPs<40.){vec3 pn=normalize(vWn);float sh=(.62+.38*max(dot(pn,uSun),0.)+.12*pn.y)*uLit,dip=uEx>.5?-1.:11.+max(vLp.y,0.)*1.5;if(vPs<0.){${NET(f)}}else if(vPs<dip)gl_FragColor.rgb=mix(uChalk*sh,uLattice,.55*smoothstep(1.2,0.,abs(vPs-dip+.6)));}`;
const SUCK = `#include <project_vertex>
  if(uSuck.w>0.){vec4 sp=vec4(0.,0.,0.,1.);
  #ifdef USE_INSTANCING
  sp=instanceMatrix*sp;
  #endif
  sp=modelMatrix*sp;vec3 to=uSuck.xyz-sp.xyz;float dd=length(to.xz),k=dd<200.?clamp((uSuck.w-dd*.0025-h21(floor(mod(sp.xz,1024.)*3.))*.17)*3.6,0.,1.):0.;k*=k;if(k>0.){float a=k*7.,ca=cos(a),sa=sin(a);vec3 mid=(viewMatrix*sp).xyz,rel=(mvPosition.xyz-mid)*(1.-k*k);rel.xy=mat2(ca,sa,-sa,ca)*rel.xy;mvPosition.xyz=mid+rel+(viewMatrix*vec4(to*k+vec3(-to.z,0.,to.x)*k*(1.-k)*1.1,0.)).xyz;gl_Position=projectionMatrix*mvPosition;}}
`;
const FOGV = '\nvarying vec3 vWp;varying vec3 vWn;uniform float uTime,uHeat;\n', WP = m => `\nvWp=(modelMatrix*${m}vec4(transformed,1.)).xyz;vWn=normalize(mat3(modelMatrix)*${m ? 'mat3(instanceMatrix)*' : ''}objectNormal);\n`;
// Fair weather clouds: one map of them, 900 m up, that drifts with the wind. The sky draws it from below and the ground gets its shade from the same place.
const PUFF = 'float puff(vec2 q,float up,float l){float b=textureLod(uN,q/6.,l).r*.70-(.90-uFair*.52+up);return b<-.30?0.:smoothstep(0.,.20,b+textureLod(uN,q/1.5,l+2.).r*.30);}\n', SHADE = 'if(uShade>.01){float cs=1.-uShade*smoothstep(-.04,.24,textureLod(uN,((vWp.xz+uSun.xz/max(uSun.y,.25)*900.)/900.+uDrift)/6.,3.).r*.70+.15-(.90-uFair*.52));reflectedLight.directDiffuse*=cs;reflectedLight.directSpecular*=cs;}\n';
const FOGF = '\nvarying vec3 vWp;varying vec3 vWn;uniform sampler2D uN;uniform float uTime,uWet,uRain,uSnow,uFreeze,uHeat,uBack,uEnd,uSkew,uFlash,uNight,uFair,uShade;uniform vec2 uDrift;uniform vec3 uSun,uGlow,uHor,uMid,uLine;\n' + PUFF;
const FOG = (mirage = '', stage = '') => `
  #ifdef USE_FOG
  vec3 fd=vWp-cameraPosition;float fl=length(fd);fd/=fl;float ff=smoothstep(uFogD.x,uFogD.y,fl);
  if(uOn>.5){float ee=uBeat-60.,dz=vWp.z-cameraPosition.z,t=clamp((ee-cameraPosition.z)/(abs(dz)<.01?.01:dz),0.,1.);float way=fl*(cameraPosition.z<ee?(vWp.z<ee?1.:t):(vWp.z<ee?1.-t:0.));ff=min(smoothstep(uFogD.x,uFogD.y,way),vWp.z<ee?1.:.5+.4*smoothstep(900.,7000.,way));${stage}}
  ff=max(ff,smoothstep(110.,0.,vWp.z-uBack));
  vec3 fc=uHaze+uGlow*pow(max(dot(fd,uSun),0.),6.);${mirage}
  gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,ff);
  #endif`;
const patch = (mat, { vs = '', vbegin = '', color = '', norm = '', spec = '', emis = '', mirage = '', stage = '', inst = true, pop = '1.7', decl = '', key = '' }) => {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, groundU); const im = inst ? '\n#ifdef USE_INSTANCING\n' + WP('instanceMatrix*') + '\n#else\n' + WP('') + '\n#endif\n' : WP('');
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + FOGV + BAND + (inst ? POPV : '') + vs).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vbegin + (inst ? POP : '') + im); if (inst) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 uSuck;').replace('#include <project_vertex>', SUCK);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + groundDecl + FOGF + BAND + (inst ? POPV : '') + decl).replace('#include <color_fragment>', '#include <color_fragment>\n' + color).replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + SHADE).replace('#include <fog_fragment>', FOG(mirage, inst ? POPF(pop) : stage));
    if (spec) s.fragmentShader = s.fragmentShader.replace('#include <specularmap_fragment>', 'float specularStrength=' + spec + ';'); if (norm) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', norm); if (emis) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', emis);
  }; mat.customProgramCacheKey = () => 'world' + key; return mat;
};

// The ground. aRoad: metres from the centre line, sand on top, wear, glitter. aDet: pebbles, cracks, ripples, rock layers. aLine: paint, wet paint, new asphalt, hole.
const groundMat = () => patch(new T.MeshPhongMaterial({ vertexColors: true, specular: '#ffffff', shininess: 55 }), { key: 'ground', inst: false,
  vs: `attribute vec4 aRoad,aDet,aLine;attribute vec2 aGen;varying vec4 vRoad,vDet,vLine;varying float vCol;flat out vec3 vFlat;
    float level(float i,float dy,float a,vec2 id){if(i<.5)return 0.;if(i>5.5)return dy;float q=48.*exp2(-i);return floor(dy/q+.5)*q+(h21(id+i*7.31)*2.-1.)*a*pow(.62,i-1.);}`,
  vbegin: `vRoad=aRoad;vDet=aDet;vLine=aLine;vCol=aGen.y;vFlat=color.rgb;
    if(uOn>.5){vec3 wg=(modelMatrix*vec4(position,1.)).xyz;float s=uBeat-wg.z;if(s<-35.){vec2 id=vec2(aGen.y*3.1+40.,floor(mod(wg.z,1024.)/8.+.5));float L=clamp((s-h21(id)*8.+112.)/9.5,0.,6.),i=floor(L),f=1.-L+i;f=1.-f*f*f;float dy=position.y-aGen.x,a=min(max(abs(aRoad.x)-9.,0.)*.3,44.);transformed.y=mix(aGen.x+mix(level(i,dy,a,id),level(i+1.,dy,a,id),f),position.y,nearWho(wg));}}
    {vec3 w0=(modelMatrix*vec4(position,1.)).xyz;float hd=distance(w0.xz,cameraPosition.xz);transformed.y+=uHeat*smoothstep(150.,600.,hd)*(sin(uTime*6.+w0.z*.13+w0.x*.05)+sin(uTime*9.7-w0.z*.21))*.22;}`,
  decl: `varying vec4 vRoad,vDet,vLine;varying float vCol;flat in vec3 vFlat;uniform float uDab;uniform vec3 uLine2;float gSpec,gPud,gRd;vec3 gRef;
    vec3 bump(vec3 n,vec3 p,float h,float k){vec3 a=dFdx(p),b=dFdy(p),r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-k*g);} float gH;vec2 gE=vec2(0.);`,
  color: groundGLSL(`
    vec2 P=vWp.xz;float ds=distance(vWp,cameraPosition),nr=1.-smoothstep(18.,75.,ds);vec3 nW=normalize(vWn);float flt=smoothstep(.80,.97,nW.y);
    vec4 n0=texture2D(uN,P/64.),n1=texture2D(uN,P/16.),n2=texture2D(uN,P/4.),n3=texture2D(uN,P);
    vec3 c=vColor.rgb,base=vColor.rgb;c*=.74+.34*n0.r+.18*n1.r;c*=1.+(n2.g-.5)*.34+(n3.g-.5)*.22*nr;gH=n2.g*.05+n3.g*.012;
    vec3 rock=c;if(vDet.w>.001){float st=vWp.y*.42+(n0.r-.5)*1.6,lay=texture2D(uN,vec2(.31,st*.09)).r;rock=mix(c*.62,c*1.28,smoothstep(.3,.7,lay));rock=mix(rock,c*vec3(1.35,1.18,.98),step(.8,fract(st*.37))*.5);
    c=mix(c,rock,clamp(vDet.w,0.,1.)*smoothstep(.97,.72,nW.y));}
    float peb=vDet.x>.001?smoothstep(.55,.8,texture2D(uN,P/9.+.37).b)*vDet.x:0.;c=mix(c,c*(.62+1.*n2.r),peb*.8);gH+=peb*.05;
    float cr=vDet.y>.001?1.-smoothstep(.02,.16,texture2D(uN,P/22.+n1.r*.02).a):0.;c*=1.+cr*vDet.y*.42;gH+=cr*vDet.y*.03;
    float rp=sin((P.x*.32+P.y*.95)*5.6+n0.r*22.+n1.r*5.);c*=1.+rp*.085*vDet.z*(1.-smoothstep(25.,110.,ds));gH+=rp*.02*vDet.z*nr;
    float u=vRoad.x,au=abs(u),old=uEnd-vWp.z-uSkew*u,neu=1.-smoothstep(120.,650.,old),wear=vRoad.z*(1.-neu),fresh=max(vLine.z,neu),wetp=.45*smoothstep(900.,700.,old)+.55*smoothstep(330.,250.,old);
    float edge=3.52-(n2.r*.55+n1.r*.5)*(.08+wear*.75)*(1.-fresh);float rd=smoothstep(edge+.05,edge-.05,au)*step(0.,old);
    if(au<9.){
      vec3 as=mix(vec3(.118,.108,.098),vec3(.245,.222,.196),n0.r*.6+n2.r*.25+wear*.25);as*=.8+.45*n3.g;as*=1.-.13*smoothstep(.5,.0,abs(abs(au-1.75)-.78));
      vec2 cell=floor(vec2((u+3.5)/1.75,vWp.z/6.));float pat=step(.9,fract(sin(dot(cell,vec2(12.98,78.23)))*43758.5));as=mix(as,vec3(.052,.05,.05)*(1.+n3.g),pat*.75);
      float ck=1.-smoothstep(.0,.045+wear*.06,texture2D(uN,P/13.+n2.r*.015).a);ck*=smoothstep(.75-wear*.5,.85-wear*.4,n1.r+.12);as=mix(as,as*.3,ck);gH=mix(gH,n3.g*.008-ck*.03,rd);
      as=mix(as,vec3(.036,.036,.04)*(.8+.5*n3.g),fresh);
      float cov=smoothstep(.42,.58,vRoad.y+(n1.r-.5)*.42+(n2.g-.5)*.16)*smoothstep(15.,420.,old);cov=max(cov,smoothstep(1.35,1.65,vRoad.y+(n1.r-.5)*.3));float hole=clamp(vLine.w,0.,1.),gone=smoothstep(1.3,1.5,vRoad.y);
      vec3 dirt=base*(.55+.5*n2.g);as=mix(as,dirt*.62,smoothstep(.12,.5,hole));
      float gr=smoothstep(4.9,3.6,au)*(1.-rd);c=mix(c,base*(.6+.5*n2.g),gr*.55);float past=step(old,0.)*smoothstep(4.6,3.4,au);c=mix(c,base*vec3(.72,.68,.64)*(.75+.5*n2.g)*(1.-.25*smoothstep(.45,.1,abs(abs(au-1.75)-.78))),past);
      c=mix(c,as,rd*(1.-cov));
      float op=max(vLine.x,neu),ln=smoothstep(.095,.065,au)*step(fract(vWp.z/8.),.5)*rd*step(5.1,old),pn=n3.g*.35+n2.r*.4+n1.g*.25,amt=max(smoothstep(.95-op,1.15-op,pn+.18)*(.45+.55*op),.10+.3*op);
      float side=smoothstep(.07,.045,abs(au-3.12))*rd*smoothstep(.55-op*.6,.8-op*.5,pn)*step(5.1*uEx,old);amt*=1.-cov*.55*(1.-op);
      c=mix(c,(vWp.z<uDab?uLine:uLine2)*(.82+.25*n3.g),max(ln*amt,side*.5*(1.-cov)*(.3+op))*(1.-gone));gRd=rd*(1.-cov);gSpec=max(ln*amt,.35*gRd)*wetp;
    }else{gRd=0.;gSpec=0.;}
    gPud=0.;if(uWet>=.12){float pn2=texture2D(uN,P/32.).r*.72+texture2D(uN,P/8.).r*.28;gPud=smoothstep(1.-uWet*.45,1.04-uWet*.45,pn2+clamp(vLine.w,0.,1.)*.4*uWet)*flt*step(.12,uWet);if(au<5.)gPud*=1.-.6*fresh;}
    float soak=uWet*(1.-uFreeze);c*=mix(1.,mix(.62,.42,gRd),soak);c=mix(c,mix(vec3(.03,.032,.03)+c*.25,vec3(.42,.55,.62),uFreeze),gPud*mix(.85,.7,uFreeze));gH*=1.-gPud*.95;
    float sn=uSnow*smoothstep(.55,.9,nW.y)*smoothstep(1.-uSnow*1.1,1.25-uSnow*1.1,n0.r*.5+n1.r*.5+.42);sn*=1.-gRd*.55*smoothstep(.55,.0,abs(abs(au-1.75)-.78));c=mix(c,vec3(.80,.85,.92)*(.9+.15*n2.g),sn);
    diffuseColor.rgb=c;`),
  spec: 'clamp(gSpec*.8+gPud*1.2+uWet*(.12+.4*gRd)*(1.-uFreeze),0.,1.6)',
  norm: `{float k=(1.-smoothstep(12.,70.,ds));normal=bump(normal,-vViewPosition,gH*(1.-gPud),k*(1.-gRd*mix(.45,.93,uWet)));normal=normalize(normal-(viewMatrix*vec4(gE.x,0.,gE.y,0.)).xyz*k*(1.-gPud)*(1.-gRd));if(uRain>.02&&gPud>.1&&ds<40.){vec2 rq=P*3.;vec2 ic=floor(rq),fc2=fract(rq)-.5;float hs=fract(sin(dot(ic,vec2(41.3,289.1)))*43758.5),rt=fract(uTime*1.3+hs),rr=length(fc2);normal=normalize(normal+vec3(fc2.x,0.,fc2.y)/(rr+.01)*sin(rr*60.-rt*26.)*smoothstep(rt*.5+.05,rt*.5,rr)*(1.-rt)*.25*uRain);}}`,
  emis: `{vec3 vd=normalize(cameraPosition-vWp);float fr=pow(1.-clamp(dot(vd,nW),0.,1.),4.);vec3 sk=mix(uHor,uMid,.35);sk*=sk;totalEmissiveRadiance+=sk*fr*(gPud*.8+gSpec*.5+uWet*gRd*.32*(1.-uFreeze));
    if(vRoad.w>.01&&ds<60.){float tw=fract(texture2D(uN,P*1.7).g*9.+dot(vd,vec3(3.1,2.3,4.7)));float gl=smoothstep(.93,1.,tw)*smoothstep(.62,.8,texture2D(uN,P*2.3+.2).g)*vRoad.w*(1.-ds/60.);totalEmissiveRadiance+=gl*(1.-uNight*.8)*vec3(1.,.96,.85)*(1.-gRd)*.9;}}`,
  mirage: 'gl_FragColor.rgb=mix(gl_FragColor.rgb,fc*1.03,uHeat*smoothstep(70.,190.,fl)*smoothstep(.075,.02,abs(fd.y))*smoothstep(.42,.55,texture2D(uN,vec2(vWp.x/90.,vWp.z/210.+sin(uTime*1.7+vWp.z*.05)*.004)).r+gRd*.12)*.85*flt);',
  stage: `{float s=uBeat-vWp.z;if(s<uLag+8.&&!(uEx>.5&&abs(vRoad.x)<3.75&&vWp.z+uSkew*vRoad.x<uEnd)){float au=abs(vRoad.x),cz=au<14.?4.:au<36.?8.:au<106.?16.:32.,zz=mod(vWp.z,1024.);vec2 g=vec2(vCol,zz/cz),id=floor(g+1e-3);float h=h21(id+vec2(40.,0.)),sc=uBeat-(floor(vWp.z/cz)+.5)*cz-h*9.;
    if(sc<mix(-13.,30.,uEx)){vec3 V=uVoid,o;vec2 fw=max(fwidth(g),1e-4),a=abs(fract(g-.5)-.5)/fw;vec2 l2=(1.-min(a/1.25,1.))*(1.-smoothstep(.25,.6,fw))+smoothstep(.25,.6,fw)*.22;float l=max(l2.x,l2.y),nw=nearWho(vWp);
      if(sc<-52.){vec2 p=vWp.xz/16.,pw=max(fwidth(p),1e-5),q=abs(fract(p-.5)-.5),px=q/pw;float dt=(step(q.x,.04)*step(px.y,1.)+step(q.y,.04)*step(px.x,1.)+step(max(px.x,px.y),1.1))*(1.-smoothstep(.12,.45,max(pw.x,pw.y)));float tw=.35+.65*step(.45,fract(h21(floor(mod(vWp.xz,1024.)/16.+.5))+uTime*.13));o=V+uChalk*min(dt,1.)*.42*tw;
        float lit=step(-160.,sc),on=max(lit,nw*.55),hot=smoothstep(-150.,-160.,sc)*lit,rise=smoothstep(-112.,-60.,sc);o=mix(o,mix(uLattice,uChalk,hot*.8+rise*.25),l*on*(.62+.38*uHit));o+=uLattice*on*(.035+.10*hot+.05*uHit*rise);if(sc<-160.)o=mix(o,V+uLattice*.55*l,on);}
      else{vec3 fn=normalize(cross(dFdx(vWp),dFdy(vWp)));fn*=sign(fn.y);float sh=(.5+.6*max(dot(fn,uSun),0.))*uLit;vec3 bl=sqrt(vFlat)*sh*(.8+.4*h);if(uEx>.5){if(sc>uLag-62.)bl=mix(bl,vec3(dot(gl_FragColor.rgb,vec3(.3,.59,.11)))*vec3(1.05,1.,.93),.85);}else if(sc>-24.){float n=texture2D(uN,vWp.xz/16.).r*.55+texture2D(uN,vWp.xz/2.5).g*.45;bl=mix(bl,vec3(n*n*2.1)*sh,.7);}o=mix(bl,uChalk*uLit,l*.35);o=mix(o,uChalk,smoothstep(-49.,-52.,sc)*.7);}
      gl_FragColor.rgb=o;}
    }}`,
});

const TOPS = rockGLSL + 'float up=smoothstep(.35,.8,normalize(vWn).y);diffuseColor.rgb*=1.-.35*uWet*(1.-uFreeze);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.85,.92),up*smoothstep(.25,.7,uSnow)*.9);';
const SWAY = 'vec4 rp=vec4(0.,0.,0.,1.);\n#ifdef USE_INSTANCING\nrp=instanceMatrix*rp;\n#endif\nvec3 ro=(modelMatrix*rp).xyz;float cdist=distance(ro.xz,cameraPosition.xz);';
export const M = {
  ground: groundMat(),
  solid: patch(new T.MeshLambertMaterial({ vertexColors: true }), { key: 'solid', color: TOPS, pop: '1.3' }),
  small: patch(new T.MeshLambertMaterial({ vertexColors: true }), { key: 'small', color: TOPS, pop: '4.', vbegin: SWAY + 'transformed*=smoothstep(170.,130.,cdist);' }),
  leaf: patch(new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide }), { key: 'leaf', color: TOPS, pop: '4.', vs: 'uniform vec3 uGust;', vbegin: SWAY + 'transformed*=smoothstep(170.,130.,cdist);float hh=max(position.y,0.);transformed.xz+=min(hh*hh,hh)*uGust.xz*(.10+.07*sin(uTime*(1.4+uGust.y*2.)+ro.x*.35+ro.z*.27)+.035*sin(uTime*5.3+ro.x*1.9));' }),
  // sun-followers: everything above the hinge at y 2.1 turns about the z axis with the sun
  panel: patch(new T.MeshPhongMaterial({ vertexColors: true, specular: '#8899bb', shininess: 40 }), { key: 'panel', color: TOPS, vs: 'uniform float uTilt;', vbegin: 'if(position.y>1.9){float ta=uTilt+sin((modelMatrix*vec4(instanceMatrix[3].xyz,1.)).z*.7)*.05,tc=cos(ta),ts=sin(ta);vec2 q=transformed.xy-vec2(0.,2.1);transformed.xy=vec2(q.x*tc+q.y*ts,q.y*tc-q.x*ts)+vec2(0.,2.1);}' }),
  shard: patch(new T.MeshPhongMaterial({ vertexColors: true, specular: '#d8fff0', shininess: 70, transparent: true, opacity: .74, side: T.DoubleSide }), { key: 'shard', color: 'diffuseColor.rgb*=1.;', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*pow(1.-abs(dot(normalize(vWn),normalize(cameraPosition-vWp))),2.)*uHor*.55;' }),
  water: patch(new T.MeshPhongMaterial({ color: '#1f2b22', specular: '#ffffff', shininess: 90, transparent: true, opacity: .9 }), { key: 'water', inst: false, stage: 'if(uBeat-vWp.z<-10.)gl_FragColor.a=0.;',
    color: 'vec2 P=vWp.xz;float w1=texture2D(uN,P/16.+uTime*.006).r,w2=texture2D(uN,P/4.-uTime*.013).r;diffuseColor.rgb*=.7+.7*w1;float alg=smoothstep(.55,.72,texture2D(uN,P/32.).r+.12*w2);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.13,.035),alg*.8);',
    norm: 'normal=normalize(normal+vec3(w1-.5,0.,w2-.5)*(.18+.3*uRain));', spec: '(1.-alg)',
    emis: '{vec3 vd=normalize(cameraPosition-vWp);float fr=.08+.92*pow(1.-clamp(vd.y+(w2-.5)*.22,0.,1.),4.);vec3 sk=mix(uHor,uMid,.4+.5*vd.y);totalEmissiveRadiance+=sk*sk*fr*.85*(1.-alg*.8);}' }),
  lamp: new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
  wire: patch(new T.LineBasicMaterial({ color: '#211c1a' }), { key: 'wire', inst: false, decl: 'uniform vec4 uSuck;', color: 'if(uSuck.w>0.&&length(vWp.xz-uSuck.xz)<200.*smoothstep(0.,.6,uSuck.w))discard;', stage: 'if(uBeat-vWp.z<26.)discard;', vbegin: 'vec3 objectNormal=vec3(0.,1.,0.);' }),
  // a gravel track: two wheel marks, a rough middle, edges that fade into whatever lies beside it
  track: patch(new T.MeshLambertMaterial({ vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, map: (() => {
    const w = 128, h = 256, c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), d = x.createImageData(w, h), n = (a, b, s) => vnoise(a, b, s); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const u = i / (w - 1) * 2 - 1, tj = j / h, wrap = f => { const k = tj; return f(j) * (1 - k) + f(j - h) * k; }, big = wrap(q => n(i / 19, q / 23, 1)), fine = wrap(q => n(i / 2.3, q / 2.3, 2)), rut = Math.exp(-(((Math.abs(u) - .47 + (big - .5) * .06) / .15) ** 2)), stone = fine > .74 ? .28 : 0, v = .92 + (big - .5) * .22 + (fine - .5) * .3 - rut * .24 + stone * (1 - rut), a = Math.min(1, Math.max(0, (1 - Math.abs(u) - .02 - big * .24) / .16)), k = (j * w + i) * 4; d.data[k] = Math.min(255, v * 255); d.data[k + 1] = Math.min(255, v * 243); d.data[k + 2] = Math.min(255, v * 226); d.data[k + 3] = a * 235; }
    x.putImageData(d, 0, 0); const t = new T.CanvasTexture(c); t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; })() }), { key: 'track', inst: false, color: 'diffuseColor.rgb*=1.-.35*uWet*(1.-uFreeze);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.85,.92),smoothstep(.3,.8,uSnow)*.7);', stage: 'if(uBeat-vWp.z<0.)discard;' }),
  board: null,
  // what a building or a sign is before it is itself: a drawing in the air, then plaster (goal.js swaps them in and out)
  draft: patch(new T.MeshLambertMaterial({ color: '#fff' }), { key: 'draft', inst: false, vs: 'varying vec3 vLp;', vbegin: 'vLp=position;', decl: 'varying vec3 vLp;', stage: `{${NET('1.7')}}` }),
  plaster: patch(new T.MeshLambertMaterial({ color: '#fff' }), { key: 'plaster', inst: false, stage: '{vec3 pn=normalize(vWn);gl_FragColor.rgb=uChalk*(.62+.38*max(dot(pn,uSun),0.)+.12*pn.y)*uLit;}' }),
};
// shadows of things that are not there yet must not be there either
export const popDepth = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }); popDepth.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + BAND + POPV).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + POP); }; popDepth.customProgramCacheKey = () => 'worlddepth';

/* ---------- the sky: gradient, sun, moon, stars, clouds, far silhouettes ---------- */
const SKYF = `uniform vec3 uTop,uMid,uHor,uGlow,uSun,uMoon,uCloudLit,uCloudDark,uFarCol,uGround;uniform vec4 uFar;uniform float uTime,uDisc,uNight,uCloud,uFlash,uLin,uSkyOn,uBeat,uHit,uMurk,uFair;uniform vec2 uDrift;uniform vec3 uVoid,uLattice,uChalk,uHaze;uniform vec2 uFogD;uniform sampler2D uN;varying vec3 vD;
  ${PUFF}
  float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float ridge(float a,float row,float f){float n=textureLod(uN,vec2(a*f,row),0.).r*.7+textureLod(uN,vec2(a*f*4.,row+.3),0.).r*.3;float q=floor(n*5.)/5.+smoothstep(.75,1.,fract(n*5.))*.2;float j=1.-abs(n*2.-1.);return mix(mix(n,j,uFar.z),q,uFar.y);}
  void main(){vec3 v=normalize(vD);float y=v.y,h=max(y,0.);
    vec3 c=mix(uHor,uMid,smoothstep(0.,.2,h));c=mix(c,uTop,smoothstep(.08,.7,h));float sd=max(dot(v,uSun),0.);
    float az=atan(v.x,v.z)/6.2831853;
    vec2 g=vec2(az*420.,y*190.);float s=h21(floor(g)),st=step(.982,s)*smoothstep(.42,0.,length(fract(g)-.5));c+=st*uNight*smoothstep(.03,.25,y)*vec3(.8,.87,1.)*(.45+.55*sin(uTime*2.+s*900.))*(.4+fract(s*77.));
    c+=uNight*smoothstep(.0,.4,y)*vec3(.045,.04,.07)*smoothstep(.45,.8,texture2D(uN,vec2(dot(v,vec3(.7,.2,.7))*.5,dot(v,vec3(-.5,.8,.3))*.5)).r)*smoothstep(.45,.0,abs(dot(v,normalize(vec3(-.6,.45,.4)))));
    float md=dot(v,uMoon);if(md>.99){vec3 mt=normalize(cross(vec3(0.,1.,0.),uMoon)),mb=cross(uMoon,mt);vec2 q=vec2(dot(v,mt),dot(v,mb))/.036;float r=length(q);float dk=smoothstep(.45,.62,texture2D(uN,q*.13+.4).r);float lit=smoothstep(-.25,.35,q.x*.55+sqrt(max(0.,1.-r*r))*.8);c=mix(c,vec3(.96,.95,.88)*(1.-.28*dk)*(.12+.88*lit),smoothstep(1.,.93,r)*uNight);}c+=uNight*vec3(.16,.19,.26)*pow(max(md,0.),90.);
    c+=uGlow*pow(sd,6.);c+=uDisc*(vec3(1.,.93,.78)*smoothstep(.99955,.9998,sd)*1.4+vec3(.5,.4,.25)*pow(sd,260.));
    if(uFair>.01&&y>.0){float hz=smoothstep(.012,.13,y);vec2 a=v.xz/(h+.07),o=cameraPosition.xz/900.+uDrift,sx=uSun.xz/max(length(uSun.xz),.01);
      vec2 w=a*.55+uTime*vec2(.002,.0008);float ci=smoothstep(.50,.95,texture2D(uN,vec2(dot(w,vec2(.8,.6))*.035,dot(w,vec2(-.6,.8))*.15)).r*.75+texture2D(uN,w*.21).r*.3)*smoothstep(.02,.25,y);c=mix(c,uCloudLit+uGlow*pow(sd,4.)*.5,ci*.42);       // high thin streaks
      float left=1.,tk=min(.22,.62/length(a)),jit=h21(mod(gl_FragCoord.xy,97.))-.5,l=max(0.,log2(.11/pow(h+.07,1.5)));vec3 sum=vec3(0.);for(int i=0;i<6;i++){float t=max(0.,(float(i)+jit)*.19);vec2 g=a*(1.+t*tk)+o;float d=puff(g,t*t*.16,l);if(d<.004)continue;if(left<.06)break;       // six slices, flat dark bottom first, round lit top last; the jitter turns their edges into grain
        float li=clamp(.25+.75*t+(d-puff(g+sx*.16,t*t*.16,l+1.))*.55,0.,1.);vec3 k=mix(uCloudDark,uCloudLit,li)+uGlow*pow(sd,4.)*(1.-d*.6)*.9;sum+=left*d*.56*k;left*=1.-d*.56;}
      c=mix(c,sum+c*left,hz);}
    vec2 q=v.xz/(h+.13);float n=texture2D(uN,q*.031+vec2(uTime*.0011,uTime*.0004)).r*.62+texture2D(uN,q*.11+vec2(uTime*.0019,0.)).r*.38;
    float cl=smoothstep(.86-uCloud*.8,1.12-uCloud*.72,n)*smoothstep(.015,.16,h);vec3 cc=mix(uCloudLit,uCloudDark,smoothstep(.45,1.,n*.6+uCloud*.45));cc+=uGlow*pow(sd,3.)*.8;cc+=uFlash*vec3(.55,.6,.8)*smoothstep(.3,.7,texture2D(uN,q*.05+.3).r);c=mix(c,cc,cl*.92);
    c+=uFlash*.12*vec3(.8,.85,1.);
    if(y<.24){float r2=ridge(az+.13,.21,1.)*uFar.x*1.25-.004,r1=ridge(az,.67,2.)*uFar.x*.72-.006;vec3 hz=uHor+uGlow*pow(sd,6.);c=mix(c,mix(hz,uFarCol,.24),smoothstep(r2+.0022,r2-.0006,y));c=mix(c,mix(hz,uFarCol,mix(.10,.44,smoothstep(0.,.03,y))),smoothstep(r1+.0022,r1-.0006,y));}
    if(uLin<.5&&uMurk>.001)c=mix(c,uHaze,uMurk*smoothstep(.46+.12*n,.04,y));      // a bank of dark mist on the horizon, the same colour as the fog on the land
    // the sky is a ceiling of tiles 150 m up, and the machine is still putting them in, 200 m ahead of the ground
    if(uSkyOn>.001&&uLin<.5){float t=y>0.?min(150./max(y,1e-4),14000.):900.;vec2 hit=v.xz*t+cameraPosition.xz;float E=uBeat+200.,far=smoothstep(1100.,700.,t)*step(0.,y);vec2 g=hit/40.,id=floor(g);float hh=h21(mod(id,25.6)*1.37+3.),sc=mix(E-hit.y,E-(id.y+.5)*40.-hh*70.,step(.5,far));
      if(sc<70.){vec2 fw=max(fwidth(g),1e-4),a=abs(fract(g-.5)-.5)/fw;float l=(1.-min(min(a.x,a.y)/1.2,1.))*(1.-smoothstep(.2,.5,max(fw.x,fw.y)))*far;float ee=uBeat-60.,way=cameraPosition.z<ee?(v.z>1e-4?(ee-cameraPosition.z)/v.z:1e5):0.;
        vec3 hz=uHaze+uGlow*pow(sd,6.),vo=mix(uVoid,hz,min(smoothstep(uFogD.x,uFogD.y,way),.5+.4*smoothstep(900.,7000.,way))*smoothstep(.55,.0,y)),o;
        if(sc<0.){float k=smoothstep(-90.,-20.,sc);o=mix(vo,mix(uLattice,uChalk,.3),l*k*(.35+.5*uHit));o+=uChalk*step(max(a.x,a.y),1.4)*far*.4*smoothstep(-420.,-60.,sc)*(1.-smoothstep(.1,.3,max(fw.x,fw.y)));o=mix(c,o,max(far,smoothstep(0.,-1600.,sc)));}
        else{vec3 fl=mix(uTop,uHor,.35+.3*hh)*(.82+.3*hh);o=mix(mix(fl,uChalk,smoothstep(8.,0.,sc)*.6),uChalk,l*.35);if(sc>45.)o=mix(o,c,.6);if(far<.5)o=c;}
        c=mix(c,o,uSkyOn);}}
    if(uLin>.5){c=mix(c,uGround*mix(.25,1.,smoothstep(0.,-.4,y)),smoothstep(0.,-.06,y));c=c*c;}
    gl_FragColor=vec4(c,1.);}`;
export function makeSky() {
  if (!tileData) makeTile();
  const mat = lin => new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: !lin, fog: false, toneMapped: false, uniforms: { ...U, uLin: val(lin) }, vertexShader: `varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=${lin ? 'p' : 'p.xyww'};}`, fragmentShader: SKYF });
  const m = new T.Mesh(new T.SphereGeometry(900, 48, 32), mat(0)); m.frustumCulled = false; m.renderOrder = -10; m.userData.ghost = true; const e = new T.Scene(); e.add(new T.Mesh(new T.SphereGeometry(50, 24, 16), mat(1))); return { mesh: m, env: e };
}

/* ---------- weather you can see coming: a curtain around the horizon ---------- */
export function makeFront() {                                              // measured in metres, so it grows the way a real one does while it comes closer. Its foot melts into the haze, its top into the clouds
  const g = new T.CylinderGeometry(1, 1, 1, 64, 1, true, -1.5, 3).translate(0, .5, 0), u = { ...U, uA: val(0), uCol: val(C('#a87a4a')), uKind: val(new T.Vector4()), uD: val(1000), uH: val(230), uFoot: val(0) };      // uKind: billow, shafts, flicker, seed. uH: how high the clouds hang. uFoot: where the ground is
  const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, transparent: true, depthWrite: false, fog: false, toneMapped: false, uniforms: u, vertexShader: 'varying vec2 vU;varying vec3 vP;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: `uniform float uA,uTime,uD,uFlash,uH,uFoot;uniform vec3 uCol,uHor,uGlow,uSun,uCloudLit;uniform vec4 uKind;uniform sampler2D uN;varying vec2 vU;varying vec3 vP;
    void main(){float hm=vP.y-uFoot,y=hm/uH;vec2 p=vec2((vU.x-.5)*3.*uD,hm)/(.32+.68*uD/1500.);p.x+=uKind.w*900.;
      float n=texture2D(uN,vec2(p.x+uTime*3.,p.y*1.5-uTime*2.*uKind.x)/1500.).r,m=texture2D(uN,vec2(p.x-uTime*4.,p.y*1.4-uTime*7.*uKind.x)/420.).r,b=n*.65+m*.35;
      float e=smoothstep(0.,.30,vU.x+(n-.5)*.16)*smoothstep(1.,.70,vU.x+(n-.5)*.16);
      // dust: a wall that rolls, thick at the foot and torn at the top
      float wall=smoothstep(1.55,.75,y-(b-.5)*1.7),roll=smoothstep(.25,.8,m*.6+n*.4);
      // rain: a dark ceiling, and wide soft veils that hang out of it, a little slanted
      float x=p.x+p.y*.22,veil=texture2D(uN,vec2(x/1300.,.37+p.y/9000.)).r*.62+texture2D(uN,vec2(x/330.,.11+p.y/5000.)).r*.38,fine=texture2D(uN,vec2(x/210.,p.y/2600.)).g;
      float roof=smoothstep(.55,1.15,y+(b-.5)*.9)*smoothstep(2.9,1.3,y-(b-.5)*2.2),rain=(.34+.66*smoothstep(.25,.72,veil))*(.90+.10*fine)*smoothstep(1.35,.9,y);
      float a=mix(wall*.96,max(roof*.94,rain*.86),uKind.y);
      vec3 d=(vP-cameraPosition);float sd=max(dot(normalize(d),uSun),0.);vec3 haze=uHor+uGlow*pow(sd,6.);
      vec3 c=uCol*mix(.80+.42*roll+.18*y,.86+.30*(b-.4),uKind.y);c=mix(c,uCloudLit,smoothstep(1.2,2.6,y+(b-.5)*1.6)*.7*uKind.y);
      c+=uKind.z*uFlash*vec3(.8,.85,1.)*smoothstep(.35,.7,n);
      float far=smoothstep(150.,1500.,uD);c=mix(c,haze,clamp(far*.40+smoothstep(.50,.0,y)*mix(.28,.42,far),0.,.92));
      gl_FragColor=vec4(c,a*e*uA*smoothstep(-2.,mix(9.,30.,far),hm));}` })); m.frustumCulled = false; m.renderOrder = 5; m.userData.ghost = true; m.visible = false; return m;
}
/* ---------- things that fall or blow: one mesh for drops and flakes, one for dust and mist ---------- */
// uDry: where no rain gets in, as boxes of the size 1 (world.js fills them: rooms nearby, the big machine)
export const ROOFS = { value: Array.from({ length: 6 }, () => new T.Matrix4()) }, ROOFN = { value: 0 };
export function makeFall(max, soft) {
  const g = new T.InstancedBufferGeometry(), r = rng(soft ? 5 : 6), b = new Float32Array(max * 4); for (let i = 0; i < b.length; i++) b[i] = r(); g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aB', new T.InstancedBufferAttribute(b, 4)); g.instanceCount = 0;
  const box = soft ? [64, 14, 64] : [32, 16, 32], u = { uN: U.uN, uOff: val(V()), uCam: val(V()), uStreak: val(V(0, -.4, 0)), uSize: val(.006), uCol: val(C('#fff')), uAl: val(.5), uIn: val(0), uFl: val(0), uTime: U.uTime, uDry: ROOFS, uDryN: ROOFN };
  const m = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, toneMapped: false, side: T.DoubleSide, uniforms: u,
    vertexShader: `attribute vec4 aB;uniform mat4 uDry[6];uniform int uDryN;uniform vec3 uOff,uCam,uStreak;uniform float uSize,uIn,uFl,uTime;varying vec2 vU;varying float vA;void main(){vec3 bx=vec3(${box.map(v => v.toFixed(1)).join()});vec3 p=aB.xyz*bx+uOff;p.xz+=uFl*vec2(sin(uTime*1.3+aB.w*40.),cos(uTime*1.1+aB.w*70.))*.5;p=mod(p-uCam+bx*.5,bx)-bx*.5;
      float d=length(p);vec3 vd=p/max(d,.001);vec3 ax=uStreak*(.7+.6*aB.w);vec3 up=${soft ? 'vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1])*uSize*(1.+aB.w)' : 'ax'};vec3 rt=normalize(cross(${soft ? 'up' : 'length(ax)<uSize*3.?vec3(0.,1.,0.):ax'},vd));${soft ? '' : 'if(length(ax)<uSize*3.)up=normalize(cross(vd,rt))*uSize*2.;'}
      float k=uSize*(${soft ? '1.+aB.w' : '.6+.8*aB.w'});vec3 q=p+rt*position.x*k+up*(position.y-.5)*${soft ? '2.' : '1.'};if(uIn>.01&&length(p.xz)<uIn&&p.y<uIn*1.2)q=vec3(0.,-500.,0.);for(int i=0;i<6;i++){if(i>=uDryN)break;vec3 b=abs((uDry[i]*vec4(uCam+p,1.)).xyz);if(max(b.x,max(b.y,b.z))<1.){q=vec3(0.,-500.,0.);break;}}vU=vec2(position.x,position.y*2.-1.);vA=smoothstep(${soft ? '30.,16.' : '16.,9.'},d)*smoothstep(${soft ? '1.,5.' : '.25,1.2'},d);gl_Position=projectionMatrix*viewMatrix*vec4(uCam+q,1.);}`,
    fragmentShader: `uniform vec3 uCol;uniform float uAl;varying vec2 vU;varying float vA;void main(){float r=${soft ? 'length(vU)' : 'max(abs(vU.x),abs(vU.y)*.9)'};float a=${soft ? 'smoothstep(1.,.0,r)' : 'smoothstep(1.,.3,length(vU))'};gl_FragColor=vec4(uCol,a*uAl*vA);}` })); m.frustumCulled = false; m.renderOrder = 6; m.userData.ghost = true; m.visible = false; return m;
}
export function makeBolt(r, H = 260) {                                  // a crooked ribbon from the clouds to the ground
  const p = [], arm = (x, y, z, n, w, dx) => { for (let i = 0; i < n; i++) { const X = x + (r() - .5) * 26 + dx, Y = y - H / 14, Z = z + (r() - .5) * 12; p.push(x - w, y, z, x + w, y, z, X + w * .85, Y, Z, x - w, y, z, X + w * .85, Y, Z, X - w * .85, Y, Z); if (w > .6 && r() < .3) arm(X, Y, Z, 3 + r() * 4 | 0, w * .4, (r() - .5) * 26); x = X; y = Y; z = Z; w *= .97; } }; arm(0, H, 0, 14, 1.3, 0);
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: '#eef2ff', side: T.DoubleSide, transparent: true, fog: false, toneMapped: false })); m.frustumCulled = false; m.userData.ghost = true; return m;
}

/* ---------- shape helpers: every one returns a coloured geometry without uv ---------- */
const v3 = (x, y, z, s = 0) => { const k = floor(z); let c = z - k; c = c * c * (3 - 2 * c); return lerp(vnoise(x + k * 37, y + k * 17, s), vnoise(x + k * 37 + 37, y + k * 17 + 17, s), c) * 2 - 1; };
const _a = C(), _b = C(), _o = C(), mixc = (a, b, k) => _o.copy(_a.set(a)).lerp(_b.set(b), clamp(k));
const rise = (a, b, H, y0 = 0) => p => mixc(a, b, (p.y - y0) / H);      // dark at the foot, pale at the top: cheap ambient shadow
const ball = d => { const g = new T.IcosahedronGeometry(1, d); g.deleteAttribute('uv'); g.deleteAttribute('normal'); const m = mergeVertices(g, 1e-4); m.computeVertexNormals(); return m; };
function rock(k, seed, sx, sy, sz, dark, light, o = {}) {              // adapted from the owner's earlier boulder
  let g = ball(o.d ?? 1); const p = g.attributes.position, v = V(), s = seed * 7.3; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v3(v.x * 1.5 + s, v.y * 1.5, v.z * 1.5) * .34 + v3(v.x * 4 + s, v.y * 4, v.z * 4) * .1; v.multiplyScalar(1 + n); if (o.flat) v.y = min(v.y, o.flat + n * .3); p.setXYZ(i, v.x * sx, v.y * sy, v.z * sz); }
  if (o.facet ?? true) g = g.toNonIndexed(); g.computeVertexNormals(); return k.add(g, (q, n) => mixc(dark, light, .3 + q.y / sy * .35 + n.y * .3 + v3(q.x * 2 / sx + s, q.y * 2 / sy, q.z * 2 / sz) * .25), o.x || 0, o.y || 0, o.z || 0, o.rx || 0, o.ry || 0, o.rz || 0);
}
function limb(k, pts, r0, r1, seg, n, c) {
  const cv = new T.CatmullRomCurve3(pts.map(p => p.isVector3 ? p : V(...p))), g = new T.TubeGeometry(cv, seg, 1, n, false), p = g.attributes.position, o = V(), v = V();
  for (let i = 0; i <= seg; i++) { cv.getPointAt(i / seg, o); const r = lerp(r0, r1, (i / seg) ** .8); for (let j = 0; j <= n; j++) { const q = i * (n + 1) + j; v.fromBufferAttribute(p, q).sub(o).multiplyScalar(r * (n > 4 ? 1 + .13 * sin(j / n * TAU * 3 + i * .5) : 1)).add(o); p.setXYZ(q, v.x, v.y, v.z); } } g.computeVertexNormals(); return k.add(g, c);
}
function snag(k, seed, H, R, bark, limbs = 6, deep = 1) {              // a dead tree, adapted from the owner's earlier one
  const r = rng(seed), lean = (r() - .5) * 1.1; limb(k, [[0, -.4, 0], [lean * .1, H * .28, .1], [lean * .45, H * .6, 0], [lean, H, -.1]], R * 1.3, R * .35, 6, 7, bark);
  const grow = (o, dir, len, rad, d) => { const pts = [o.clone()], q = o.clone(), v = dir.clone(); for (let i = 0; i < 3; i++) { v.add(V((r() - .5) * .9, (r() - .2) * .6, (r() - .5) * .8)).normalize(); q.addScaledVector(v, len / 3); pts.push(q.clone()); } limb(k, pts, rad, rad * .25, d ? 3 : 2, d ? 4 : 3, bark); if (d) for (let i = 0; i < 3; i++) grow(pts[1 + (r() * 2.9 | 0)], V((r() - .5) * 2 + v.x, r(), (r() - .5) * 2 + v.z), len * (.4 + r() * .25), rad * .5, d - 1); };
  for (let i = 0; i < limbs; i++) { const a = i / limbs * TAU + r(), y = H * (.45 + .5 * r()); grow(V(lean * y / H, y, 0), V(cos(a), .3 + r() * .5, sin(a)), H * (.3 + r() * .25), R * .36, deep); } return k;
}
function blades(k, seed, n, h, w, spread, lo, hi) {                    // grass, reeds, wire: bent strips
  const r = rng(seed), P = [], c = []; for (let i = 0; i < n; i++) { const a = r() * TAU, d = r() * spread, H = h * (.55 + r() * .6), ln = (.15 + r() * .7) * H, x = cos(a) * d, z = sin(a) * d, dx = cos(a), dz = sin(a), px = -dz * w, pz = dx * w, m = [x + dx * ln * .35, H * .62, z + dz * ln * .35], t = [x + dx * ln, H, z + dz * ln]; P.push(x - px, -.05, z - pz, x + px, -.05, z + pz, m[0] + px * .7, m[1], m[2] + pz * .7, x - px, -.05, z - pz, m[0] + px * .7, m[1], m[2] + pz * .7, m[0] - px * .7, m[1], m[2] - pz * .7, m[0] - px * .7, m[1], m[2] - pz * .7, m[0] + px * .7, m[1], m[2] + pz * .7, ...t); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); const N = new Float32Array(P.length); for (let i = 1; i < N.length; i += 3) N[i] = 1; g.setAttribute('normal', new T.BufferAttribute(N, 3)); return k.add(g, rise(lo, hi, h * .9));
}
const jag = (k, seed, r0, h, n, lo, hi, x = 0, z = 0, rx = 0, rz = 0) => { const g = new T.CylinderGeometry(r0 * .28, r0, h, n, 1).toNonIndexed(); const p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setY(i, p.getY(i) + (hash(Math.round(p.getX(i) * 50), Math.round(p.getZ(i) * 50), seed) - .5) * h * .5); g.translate(0, h / 2 - .15 * h, 0); g.computeVertexNormals(); return k.add(g, rise(lo, hi, h), x, 0, z, rx, 0, rz); };

/* ---------- everything that grows, lies or was left behind ---------- */
const BARK = { grey: rise('#2c241e', '#8a7a68', 5), pale: p => p.y < 1.5 ? mixc('#cfc8b6', '#efe9d8', p.y) : mixc('#4a3b30', '#92806c', (p.y - 1.5) / 3), wet: rise('#15160f', '#4d4a38', 6) };
export const SHAPES = {
  // anywhere
  pebbles: ['small', k => { const r = rng(3); for (let i = 0; i < 6; i++) { const s = .06 + r() * .16; k.add(new T.OctahedronGeometry(s), i % 2 ? '#8d7a62' : '#a8957a', (r() - .5) * 1.8, s * .3, (r() - .5) * 1.8, r() * 3, r() * 3, 0, [1.3, .7, 1]); } }],
  boulder: ['solid', k => rock(k, 1, 1, .8, .9, '#6a5442', '#b89c7c', { d: 2, y: .3 })], slab: ['solid', k => rock(k, 4, 1.5, .55, 1, '#64503f', '#b79a78', { d: 2, flat: .7, y: .18 })],
  tuft: ['leaf', k => blades(k, 11, 11, .55, .014, .16, '#6b5733', '#d3b878')], greytuft: ['leaf', k => blades(k, 15, 12, .5, .016, .2, '#3f4334', '#9aa07c')], twig: ['small', k => { snag(k, 9, .8, .03, rise('#3c3027', '#9b8a74', .9), 5, 0); }],
  // scrub: drip-fed plants, each with its own little pipe
sage: ['leaf', k => { const r = rng(21); for (let i = 0; i < 15; i++) { const a = r() * TAU, e = .25 + r() * 1.0, R = .42 + r() * .30, x = cos(a) * cos(e) * R, y = sin(e) * R, z = sin(a) * cos(e) * R, bend = (r() - .5) * .2; limb(k, [[x * .08, -.02, z * .08], [x * .5 + bend, y * .62, z * .5], [x, y, z]], .013, .004, 4, 4, '#5e4c38'); for (let j = 0; j < 7; j++) { const f = .45 + j * .09, s = .02 + r() * .024, g = new T.CircleGeometry(s, 4).scale(1, 1.9, 1), n = g.attributes.normal; for (let q = 0; q < n.count; q++) n.setXYZ(q, x * .8, .8, z * .8); k.add(g, mixc('#4d5038', '#9c9670', y * 1.1 + r() * .5).clone(), x * f + (r() - .5) * .13, y * f + (r() - .5) * .10, z * f + (r() - .5) * .13, r() * 3, r() * 6, r() * 3); } } }],
flask: ['solid', k => {
    const rib = (pts, n = 11) => { const cv = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], p[1], p[2]))), R = pts.length - 1, seg = R * 5, m = n * 4, P = [], I = [], C = [], u = new T.Vector3(0, 0, 1), t = new T.Vector3(), w = new T.Vector3(), o = new T.Vector3(), q = new T.Vector3(); for (let i = 0; i <= seg; i++) { const f = i / seg, x = f * R, a = Math.min(R - 1, floor(x)), r = lerp(pts[a][3], pts[a + 1][3], smooth(0, 1, x - a)) * (f > .999 ? .05 : f > .93 ? Math.sqrt(1 - ((f - .93) / .07) ** 2 * .94) : 1); cv.getPoint(f, o); cv.getTangent(f, t); u.addScaledVector(t, -u.dot(t)).normalize(); w.crossVectors(t, u); for (let b = 0; b < m; b++) { const A = b / m * TAU, h = r * (.86 + .16 * Math.abs(cos(A * n / 2))) * (1 + (v3(o.x * 2 + b * .02, o.y * 2.3, 4) - .5) * .14); q.copy(o).addScaledVector(w, sin(A) * h).addScaledVector(u, cos(A) * h); P.push(q.x, q.y, q.z); C.push(Math.abs(cos(A * n / 2))); } } for (let i = 0; i < seg; i++) for (let b = 0; b < m; b++) { const c = (b + 1) % m, a = i * m + b, d = i * m + c; I.push(a, d, a + m, d, d + m, a + m); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return [g, C]; };
    const add = pts => { const [g, C] = rib(pts), at = g.index.array; let i = 0; k.add(g, p => { const e = C[at[i++]], scar = v3(p.x * 9 + 3, p.y * 5, p.z * 9 + 7); return mixc(p.y < .45 + scar * .3 ? '#4a4230' : '#2f3a26', p.y < .35 ? '#7d6d50' : '#79825a', e * .8 + scar * .35 - .15); }); };
    add([[0, -.1, 0, .21], [.01, .9, .01, .235], [-.01, 1.9, 0, .225], [.02, 2.75, .02, .15], [.02, 2.95, .02, .10]]); add([[.12, 1.05, 0, .09], [.42, 1.08, .03, .125], [.56, 1.35, .04, .135], [.57, 1.85, .03, .12], [.57, 2.12, .03, .08]]); add([[-.10, 1.45, 0, .08], [-.36, 1.46, -.05, .11], [-.47, 1.68, -.06, .12], [-.47, 2.02, -.06, .10], [-.47, 2.18, -.06, .07]]);
    for (let i = 0; i < 9; i++) k.cyl(.002, .012, .16, '#5b4a34', cos(i * 2.4) * .2, .06 + (i % 3) * .05, sin(i * 2.4) * .2, sin(i * 2.4) * 1.1, 0, -cos(i * 2.4) * 1.1, 4);
  }],
  dripper: ['small', k => { limb(k, [[-.9, .03, .2], [-.5, .05, 0], [-.42, .8, 0], [-.2, 1.02, 0], [0, .84, 0]], .022, .02, 12, 5, '#8f8a80'); k.cyl(.07, .03, .09, '#c56f3c', 0, .82, 0, 0, 0, 0, 7); k.box(.22, .3, .16, '#c9b98d', -.52, .16, 0); k.box(.05, .05, .02, '#d9482f', -.52, .22, .09); }],
  // salt: raked into cones by something with a lot of time
  cone: ['solid', k => k.lathe([[1.25, -.1], [1.1, .1], [.6, .72], [.16, 1.28], [0, 1.36]], (p, n) => mixc('#cbb6ae', '#fbf6ee', .3 + p.y * .5 + v3(p.x * 3, p.y * 3, p.z * 3) * .2), 0, 0, 0, 0, 0, 0, 11)],
  crystal: ['solid', k => { const r = rng(5); for (let i = 0; i < 9; i++) { const s = .12 + r() * .34; k.box(s, s * (.8 + r()), s, (p, n) => mixc('#d9b7b0', '#fffaf5', .45 + n.y * .5), (r() - .5) * 1.1, s * .3, (r() - .5) * 1.1, r() * .9, r() * 3, r() * .9); } }],
  comb: ['solid', k => { k.box(5.2, .16, .16, '#8d4f2f', 0, 1.1, 0, 0, 0, .1); for (let i = 0; i < 14; i++) k.cyl(.02, .03, .9, '#6c5a4c', -2.4 + i * .37, .66 + (-2.4 + i * .37) * .1, 0, .15, 0, 0, 5); k.box(1.1, .7, 1, p => mixc('#7a4a30', '#c4ab7a', p.y), .3, .55, -1.2, 0, .2, .08); k.cyl(.45, .45, .2, '#3a322d', .95, .4, -1.5, 0, 0, PI / 2, 12); k.cyl(.45, .45, .2, '#3a322d', -.35, .3, -1, .3, 0, PI / 2, 12); limb(k, [[.2, .8, -.8], [.1, 1.5, -.3], [0, 1.12, 0]], .05, .05, 5, 5, '#6c5a4c'); k.cyl(.02, .02, 1.6, '#6c5a4c', .6, 1.6, -1.4, 0, 0, .2, 4); k.ball(.07, '#d9482f', .45, 2.4, -1.4, 1, 6); }],
  // scrap: sorted by colour, for nobody
  bale: ['solid', k => { const r = rng(8), P = ['#8a3f28', '#b06a35', '#6f7470', '#56646b', '#a89a7c', '#7c2f28']; for (let y = 0; y < 5; y++) for (let i = 0; i < 3; i++) k.box(1.12 + r() * .16, .27, .42 + r() * .06, P[r() * 6 | 0], (r() - .5) * .06, .1 + y * .245, (i - 1) * .4, (r() - .5) * .08, (r() - .5) * .1, (r() - .5) * .08); for (const z of [-.35, .35]) k.box(1.32, 1.3, .05, '#2f2926', 0, .6, z); }],
  heap: ['solid', k => { rock(k, 12, 2.6, 1.5, 2.3, '#3c2c25', '#7d5440', { d: 2, y: .2 }); const r = rng(31), P = ['#9a4a2b', '#c0793c', '#77807f', '#46545b', '#c5b48d', '#8b2f2a', '#3b6e70']; for (let i = 0; i < 22; i++) { const a = r() * TAU, e = r() * 1.3, x = cos(a) * cos(e) * 2.4, z = sin(a) * cos(e) * 2.1, y = .25 + sin(e) * 1.45, c = P[r() * 7 | 0]; i % 3 === 0 ? k.cyl(.05, .05, .8 + r() * 1.3, c, x, y, z, r() * 3, r() * 3, 0, 6) : i % 3 === 1 ? k.box(.3 + r() * .7, .05, .3 + r() * .7, c, x, y, z, r() * 2, r() * 3, r() * 2) : k.cyl(.2 + r() * .2, .2 + r() * .2, .12, c, x, y, z, r() * 3, r() * 3, 0, 10); } }],
  coil: ['small', k => { for (let j = 0; j < 4; j++) { const p = [], r = rng(j + 40); for (let i = 0; i < 9; i++) { const a = i * 1.1 + j * 1.6; p.push([cos(a) * (.16 + i * .035), .02 + i * .1 * (1 + r() * .4), sin(a) * (.16 + i * .035)]); } limb(k, p, .022, .012, 18, 4, ['#a83f2b', '#3a3532', '#c08a3a', '#3f6d6c'][j]); } }],
  crane: ['solid', k => { const c = (p, n) => mixc('#59311f', '#b5703a', p.y / 20 + v3(p.x, p.y * .5, p.z) * .3); for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) k.box(.22, 17, .22, c, x, 8.5, z); for (let i = 0; i < 8; i++) for (const s of [-1, 1]) { k.box(.1, 2.8, .1, c, s, 1.2 + i * 2.1, 0, .78 * (i % 2 ? 1 : -1)); k.box(.1, 2.8, .1, c, 0, 1.2 + i * 2.1, s, 0, 0, .78 * (i % 2 ? 1 : -1)); } k.box(2.6, 2, 2.6, '#7b3c24', 0, 17.8, 0); k.box(.7, .8, 17, c, 0, 19, 5, -.12); k.box(1.2, 1.4, 1.6, '#4c4744', 0, 18.6, -4); for (let i = 0; i < 6; i++) k.box(.08, 1.4, .08, c, 0, 18.4 + i * .3, 1.5 + i * 2); k.cyl(.03, .03, 8, '#2c2623', 0, 16.4, 12.8, 0, 0, .06, 4); limb(k, [[.2, 12.4, 12.8], [.7, 11.7, 12.8], [.1, 11.2, 12.8], [-.3, 11.6, 12.8]], .12, .08, 8, 5, '#3a322e'); }],
  // orchard: dead in perfect rows, still whitewashed and propped up every spring
  fruit: ['solid', k => { snag(k, 7, 3.1, .17, BARK.pale, 6, 1); limb(k, [[1.2, -.1, .3], [.75, 1.15, .1], [.32, 2.2, 0]], .05, .04, 3, 5, '#a98a5a'); k.box(.4, .06, .08, '#a98a5a', .3, 2.22, 0); k.box(.16, .22, .02, '#d98a35', .02, 1.15, .24); }], fruit2: ['solid', k => { snag(k, 18, 2.7, .19, BARK.pale, 5, 1); k.box(.16, .22, .02, '#d98a35', 0, 1.1, .26); }],
  stump: ['solid', k => { k.cyl(.24, .32, .5, (p, n) => n.y > .8 ? mixc('#b08d5e', '#7b5a38', (hypot(p.x, p.z) * 14) % 1) : mixc('#3a2d23', '#8d7a63', p.y + .5), 0, .2, 0, 0, 0, 0, 10); limb(k, [[.2, .1, 0], [.5, .02, .1], [.8, -.1, .1]], .1, .03, 3, 5, '#4a3a2e'); }],
  basket: ['small', k => { k.cyl(.34, .26, .4, p => mixc('#6b4a2b', '#b98c52', (p.y * 14) % 1), 0, .2, 0, 0, 0, 0, 10); const r = rng(4); for (let i = 0; i < 7; i++) k.ball(.09, i % 3 ? '#4c4038' : '#c2622f', (r() - .5) * .35, .42, (r() - .5) * .35, 1, 6); }], ladder: ['solid', k => { for (const s of [-1, 1]) k.box(.06, 3.1, .06, '#a3814f', s * (.24), 1.5, 0, -.25); for (let i = 0; i < 8; i++) k.box(.5, .04, .05, '#8b6b40', 0, .3 + i * .36, .32 - i * .092); }],
  // canyon
  hoodoo: ['solid', k => { const r = rng(14); let y = -.6; for (let i = 0; i < 7; i++) { const s = i === 6 ? 2.3 : 1.75 - i * .15 + r() * .35, h = i === 6 ? 1 : 1.15; rock(k, 20 + i, s, h, s * .92, i % 2 ? '#8b3f26' : '#a85631', i % 2 ? '#c9764a' : '#e0a06c', { d: 2, y: y + h * .7, x: (r() - .5) * .35, z: (r() - .5) * .35 }); y += h * 1.28; } }],
  redrock: ['solid', k => rock(k, 6, 1.5, 1.2, 1.3, '#7d3621', '#d98a5a', { d: 2, y: .35 })], redslab: ['solid', k => { rock(k, 9, 2.2, .5, 1.5, '#7d3621', '#d08555', { d: 2, flat: .6, y: .1 }); rock(k, 10, 1.6, .45, 1.2, '#93452a', '#e3a274', { d: 1, flat: .6, y: .75, x: .3 }); }],
  arch: ['solid', k => { const n = 15; for (let i = 0; i <= n; i++) { const a = i / n * PI, x = -cos(a) * 13.5, y = sin(a) * 12.5, s = 2.5 + abs(cos(a)) * 1.9; rock(k, 50 + i, s, s * .95, s * 1.1, i % 2 ? '#7d3621' : '#97472b', i % 2 ? '#d07f50' : '#e2a070', { d: 2, x, y: y - .8 }); } }],
  // marsh
  reeds: ['leaf', k => blades(k, 31, 16, 1.7, .02, .34, '#2a2c18', '#a79a5a')], drowned: ['solid', k => { snag(k, 27, 6.2, .3, BARK.wet, 7, 1); for (let i = 0; i < 5; i++) { const a = i * 1.26; limb(k, [[cos(a) * .15, .8, sin(a) * .15], [cos(a) * .6, .3, sin(a) * .6], [cos(a) * 1.2, -.4, sin(a) * 1.2]], .11, .04, 3, 5, '#25241a'); } }],
  lily: ['small', k => { k.cyl(.85, .85, .05, (p, n) => n.y > .8 ? (abs((p.x * 3.3) % 1) < .1 || abs((p.z * 3.3) % 1) < .1 ? _o.set('#8b97a0') : _o.set('#1f3350')) : _o.set('#5d6c3c'), 0, .06, 0, 0, 0, 0, 14); k.torus(.86, .06, '#5f7038', 0, .06, 0, PI / 2, 0, 0, 14); k.ball(.05, '#ffcf6b', 0, .13, .7, 1, 6); }],
  mossrock: ['solid', k => rock(k, 17, 1, .75, .9, '#33372a', '#7d8a4e', { d: 2, y: .15 })], pipe: ['solid', k => { k.torus(1.1, .32, p => mixc('#4c3426', '#8d6a45', p.y), 0, .1, 0, 0, 0, 0, 18); k.cyl(.4, .4, .18, '#5d4630', 1.1, .25, 0, 0, 0, 0, 12); k.cyl(.4, .4, .18, '#5d4630', -1.1, .25, 0, 0, 0, 0, 12); }],
  // solar sea
  panel: ['panel', k => { k.cyl(.09, .12, 2.2, '#8f8b82', 0, 1, -2.4, 0, 0, 0, 7); k.cyl(.09, .12, 2.2, '#8f8b82', 0, 1, 2.4, 0, 0, 0, 7); k.box(.12, .12, 7.4, '#a7a297', 0, 2.1, 0); for (let i = 0; i < 6; i++) k.box(3.5, .05, 1.16, (p, n) => n.y > .5 ? _o.set(i % 2 ? '#16305a' : '#1b3868') : _o.set('#a9a69c'), 0, 2.22, -3.05 + i * 1.22); for (const x of [-.6, .6]) k.box(.03, .02, 7.3, '#8ea3b8', x, 2.26, 0); }],
  deadpanel: ['solid', k => { k.box(3.4, .05, 1.16, (p, n) => n.y > .5 ? mixc('#1a2c48', '#6d6a5e', v3(p.x, 1, p.z) + .3) : _o.set('#8d8a80'), 0, .35, 0, .2, 0, .24); k.cyl(.08, .08, 1.4, '#8f8b82', -.8, .2, .4, 1.2, 0, .2, 6); }], crate: ['solid', k => { k.box(.7, 1, .5, p => mixc('#7e7a6d', '#d8d2bd', p.y), 0, .45, 0); k.box(.5, .7, .02, '#a9a18a', 0, .5, .26); k.box(.08, .08, .03, '#d9482f', .15, .72, .28); limb(k, [[.2, .1, .2], [.5, .02, .5], [.9, -.05, .9]], .04, .04, 4, 5, '#2f2a27'); }],
  tower: ['solid', k => { k.cyl(1.7, 3.4, 58, p => mixc('#97907f', '#d9d0b8', p.y / 58), 0, 28, 0, 0, 0, 0, 14); k.cyl(3, 2.2, 7, '#5b564e', 0, 60, 0, 0, 0, 0, 14); k.cyl(2.7, 2.7, 4.4, '#fff3cf', 0, 60, 0, 0, 0, 0, 14); k.box(.4, 9, .4, '#5b564e', 0, 67, 0); }],
  // snow: pines and what the plough robot stacked
  pine: ['solid', k => { k.cyl(.12, .2, 1.2, '#3b2c24', 0, .5, 0, 0, 0, 0, 6); for (let i = 0; i < 5; i++) { const g = new T.ConeGeometry(1.5 - i * .25, 1.7 - i * .12, 8, 1, true).toNonIndexed(), p = g.attributes.position; for (let j = 0; j < p.count; j++) if (p.getY(j) < 0) { const a = Math.atan2(p.getZ(j), p.getX(j)), w = 1 + .16 * sin(a * 4 + i * 2); p.setXYZ(j, p.getX(j) * w, p.getY(j) - .12 * sin(a * 4 + i), p.getZ(j) * w); } g.computeVertexNormals(); k.add(g, (q, n) => mixc('#24352f', '#e6edf2', q.y < -.25 ? .05 + hash(i, q.x * 9, q.z * 9) * .3 : .85), 0, 1.35 + i * .92, 0, 0, i * .7, 0); } }],
  deadpine: ['solid', k => { limb(k, [[0, -.3, 0], [.05, 3, 0], [.12, 7, .05]], .2, .04, 6, 6, rise('#2e2722', '#84796d', 7)); const r = rng(6); for (let i = 0; i < 16; i++) { const a = r() * TAU, y = 1.3 + i * .33, l = 1.5 - i * .075; limb(k, [[0, y, 0], [cos(a) * l * .6, y - .05, sin(a) * l * .6], [cos(a) * l, y - .32, sin(a) * l]], .04, .015, 2, 3, '#5b5048'); } }],
  bricks: ['solid', k => { const r = rng(9); for (const [x, y, z] of [[0, 0, 0], [1.05, 0, .1], [2.1, 0, 0], [.5, 1, .05], [1.6, 1, 0], [1.1, 2, 0], [0, 0, 1.1], [1, 0, 1.15]]) k.box(1, .98, 1, (p, n) => mixc('#aec3d4', '#ffffff', .4 + n.y * .5), x - 1, y + .4, z - .4, 0, (r() - .5) * .14, 0); }],
  snowrock: ['solid', k => { let g = 0; rock(k, 23, 1.2, 1, 1.1, '#33363c', '#83899a', { d: 2, y: .3 }); rock(k, 23, 1.12, .55, 1.02, '#c9d6e2', '#ffffff', { d: 2, y: .82, facet: false }); }], stake: ['small', k => { for (let i = 0; i < 6; i++) k.cyl(.035, .035, .4, i % 2 ? '#e8e2d2' : '#d1452b', 0, .2 + i * .4, 0, 0, 0, 0, 6); k.box(.2, .12, .03, '#f0b23a', 0, 2.35, 0); }], fence: ['solid', k => { for (const x of [-2, 0, 2]) k.box(.1, 1.9, .1, '#5a4636', x, .8, 0, .12); for (let i = 0; i < 4; i++) k.box(4.4, .16, .04, '#7c634a', 0, .45 + i * .38, .1 + i * .04, .12, 0, (i % 2 - .5) * .03); }],
  // glass dunes: where lightning found sand
  shards: ['shard', k => { const r = rng(2); for (let i = 0; i < 7; i++) { const a = i / 7 * TAU + r(), d = i ? .35 + r() * .5 : 0; jag(k, i, .16 + r() * .22, 1.1 + r() * 2.3 * (i ? .7 : 1.3), 5, '#2f6a58', i % 3 ? '#9ff0cf' : '#ffe2a0', cos(a) * d, sin(a) * d, sin(a) * .35 * (i ? 1 : 0), -cos(a) * .35 * (i ? 1 : 0)); } }],
  strike: ['shard', k => { snag(k, 77, 3.4, .13, rise('#2c5b4d', '#d8fff0', 4), 6, 1); for (let i = 0; i < 5; i++) { const a = i * 1.26; limb(k, [[0, .2, 0], [cos(a) * .7, .08, sin(a) * .7], [cos(a + .3) * 1.7, -.08, sin(a + .3) * 1.7]], .1, .03, 4, 5, '#4d9a80'); } }],
  puddleglass: ['shard', k => { k.add(new T.CircleGeometry(1.5, 11), (p) => mixc('#4fae8f', '#d6ffe9', hypot(p.x, p.y) / 1.6), 0, .07, 0, -PI / 2); jag(k, 3, .3, .5, 5, '#2f6a58', '#b8ffe2', .9, .4); }], goldrock: ['solid', k => rock(k, 33, 1.1, .7, .9, '#8a6a3a', '#e6c987', { d: 2, y: .2 })],
  // along the road
  pole: ['solid', k => { limb(k, [[0, -.6, 0], [.05, 3.5, 0], [.1, 7.4, 0]], .14, .09, 4, 7, rise('#2f241d', '#7d6a57', 7)); k.box(2.3, .13, .12, '#5d4c3e', .1, 6.8, .08); k.box(1.5, .11, .1, '#5d4c3e', .1, 6.2, .08); for (const x of [-.95, .15, 1.1]) k.cyl(.05, .07, .16, '#7fa59b', x, 6.95, .08, 0, 0, 0, 7); }],
  pylon: ['solid', k => { const c = p => mixc('#4a4440', '#a19a8d', p.y / 26 + v3(p.x, p.y, p.z) * .15), H = 24; for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) limb(k, [[x * 2.6, -1, z * 2.6], [x * 1.3, H * .5, z * 1.3], [x * .45, H, z * .45]], .13, .09, 4, 4, c); for (let i = 0; i < 7; i++) { const y = 1 + i * 3.3, w = lerp(2.5, .5, i / 7), w2 = lerp(2.5, .5, (i + 1) / 7), l = hypot(w + w2, 3.3), a = Math.atan2(w + w2, 3.3); for (const s of [-1, 1]) { k.box(.07, l, .07, c, 0, y + 1.65, s * (w + w2) / 2, 0, 0, a * (i % 2 ? 1 : -1)); k.box(.07, l, .07, c, s * (w + w2) / 2, y + 1.65, 0, a * (i % 2 ? 1 : -1)); } } for (const [y, w] of [[16.5, 5.6], [20.5, 4.2]]) { k.box(w * 2, .2, .2, c, 0, y, 0); k.box(w * 2, .1, .1, c, 0, y + .7, 0, 0, 0, 0); for (const s of [-1, 1]) k.cyl(.09, .12, 1.1, '#8c5a3f', s * w * .94, y - .6, 0, 0, 0, 0, 6); } }],
  rail: ['solid', k => { for (const z of [-1.9, 1.9]) k.box(.12, .95, .14, '#6b5c50', .06, .36, z); k.slab([[-2, .5], [2, .5], [2, .56], [-2, .56]], .05, '#a49c8f', -.03, 0, 0, 0); k.box(.05, .1, 4.02, '#b1a898', -.04, .72, 0); k.box(.05, .1, 4.02, '#b1a898', -.04, .5, 0); k.box(.03, .14, 4.02, '#847a6e', -.02, .61, 0); k.box(.02, .08, .12, '#e08a32', -.075, .62, 0); }],
  // wrecks: nobody's in particular
  hauler: ['solid', k => { const c = (p, n) => mixc('#5a2f1f', '#a8643c', v3(p.x * 1.3, p.y * 1.3, p.z * 1.3) * .5 + .5 - n.y * .1); k.slab([[-2.6, .3], [2.4, .3], [2.6, .9], [2.3, 1.2], [1.6, 1.3], [1.3, 2.3], [-.2, 2.35], [-.35, 1.25], [-2.6, 1.2]], 2, c, 0, -.12, 0, .05); k.box(1.7, .7, .06, '#17120f', 0, 1.6, 1.52, -.28); for (const s of [-1, 1]) k.box(.05, .65, 1.05, '#17120f', s * 1, 1.62, .6); for (const [x, z] of [[-1, 1.7], [1, 1.7], [1, -1.7]]) k.cyl(.42, .42, .26, '#2a2320', x, .14, z, 0, 0, PI / 2, 12); k.box(1.8, .5, 2, '#33241d', 0, 1.15, -1.5); k.box(1.2, .04, 1.4, '#8b5135', 1.7, .1, 2, .1, .5, .1); }],
  bubble: ['solid', k => { const c = (p, n) => mixc('#6c4a35', '#b9a27c', v3(p.x * 1.6, p.y * 1.6, p.z * 1.6) * .6 + .45); k.ball(1, c, 0, .55, 0, [1, .85, 1.75], 16); k.ball(.8, '#1b1512', 0, 1.05, .25, [1, .75, 1.15], 14); for (const s of [-1, 1]) { k.torus(.42, .12, '#241d1a', s * .86, .22, 1, 0, PI / 2, 0, 12); k.cyl(.13, .13, .08, '#d8c89a', s * .5, .75, 1.52, PI / 2 - .4, 0, 0, 10); } k.box(1.5, .1, .1, '#8f8778', 0, .4, 1.72); }],
  walker: ['solid', k => { k.box(1.5, 1.1, 1.9, p => mixc('#4b4a46', '#b6a57f', p.y * .7 + .4), 0, .75, 0, .25, 0, .35); k.box(1.1, .3, .05, '#121518', -.1, 1, 1, .25, 0, .35); k.cyl(.16, .16, .08, '#6a2a20', .3, .95, 1.03, PI / 2 + .25, 0, 0, 10); for (const [x, z, a] of [[-1, .8, .9], [1.1, .7, -.6], [-1, -.8, 1.2], [1.2, -.7, -1]]) { limb(k, [[x * .6, .8, z], [x * 1.3, 1.3 - abs(a) * .3, z * 1.3], [x * 1.9, .05, z * 1.5]], .12, .08, 6, 6, '#6f665a'); k.cyl(.2, .26, .14, '#3b3632', x * 1.9, .05, z * 1.5, 0, 0, 0, 9); } k.cyl(.02, .02, 1.2, '#6f665a', -.6, 1.9, -.5, 0, 0, .5, 4); }],
  billboard: ['solid', k => { for (const x of [-2.9, 2.9]) { k.box(.24, 5.4, .24, rise('#3e342d', '#8a7a68', 5), x, 2.2, .1); k.box(.12, 4.2, .12, '#5f5247', x, 1.9, .9, .42); } k.box(7.6, .1, .7, '#5f5247', 0, 2.55, -.3); k.box(7.7, 3.95, .1, '#6a5c4f', 0, 4.65, .1); for (const x of [-2.4, 0, 2.4]) { limb(k, [[x, 2.6, -.5], [x, 2.75, -1.1], [x, 2.95, -1.25]], .03, .03, 4, 4, '#3a332e'); k.box(.5, .12, .2, '#3a332e', x, 2.95, -1.25, .6); } }],
  // bridge parts: a 3.96 m plank of the deck, a trestle and a kerb
  plank: ['solid', k => k.box(7, .32, 3.94, (p, n) => mixc('#6d665c', '#a39a8a', .35 + n.y * .3 + v3(p.x * 2, p.y, p.z * 2) * .3), 0, -.16, 0)], halfplank: ['solid', k => { k.box(3.4, .32, 3.94, (p, n) => mixc('#6d665c', '#a39a8a', .35 + n.y * .3 + v3(p.x * 2, p.y, p.z * 2) * .3), 0, -.16, 0); for (const z of [-1.2, -.3, .7, 1.4]) k.cyl(.02, .02, .7, '#8a4a2c', 1.9, -.15, z, 0, 0, PI / 2 + z * .2, 4); }],
  trestle: ['solid', k => { for (const x of [-2.8, 2.8]) k.box(.5, 9, .5, rise('#4c453d', '#968c7c', 9, -9), x, -4.8, 0); k.box(7, .5, .7, '#7f7668', 0, -.62, 0); k.box(.2, 7.6, .2, '#6a4a36', 0, -4.6, 0, 0, 0, .75); }], kerb: ['solid', k => { k.box(.2, .3, 3.9, '#8f8574', 0, .13, 0); for (const z of [-1.6, 1.6]) k.box(.1, .9, .1, '#6a4a36', 0, .5, z); k.box(.07, .07, 3.96, '#8a5a3e', 0, .92, 0); }],
};
const made = {}; export const shape = n => made[n] ||= (() => { const k = kit(), [mat, f] = SHAPES[n]; f(k); const g = weld(k.geo()); g.computeBoundingSphere(); return { geo: g, mat: M[mat], name: n }; })();

/* ---------- the sign shop: one sheet with every board in it ---------- */
const SIGNS = {
  yes: ['SPEED', 'LIMIT: YES'], scenery: ['CAUTION', 'SCENERY'], still: ['ROAD', 'CONTINUES'], here: ['YOU ARE', 'SOMEWHERE'], wetwhen: ['WET WHEN', 'WET'], good: ['GOOD SO', 'FAR'], work: ['WORK ZONE', '1 ROBOT 40 YRS'], quiet: ['QUIET', 'PLEASE. OR NOT'], park: ['NO PARKING', 'NO REASON'], lane: ['OTHER LANE', 'IS THE SAME'], deer: ['DEER', '(RETIRED)'], rest: ['REST AREA', 'EVERYWHERE'],
  bendL: ['<', 'OR DON’T'], bendR: ['>', 'OR DON’T'], crest: ['^', 'HOLD LUNCH'], dip: ['v', 'NO CHIPS'], bridge: ['BRIDGE', 'MOSTLY'], rough: ['ROAD', 'ALLEGED'], back: ['NOTHING', 'THIS WAY'], drift: ['SAND', 'YOU’LL SEE'], lost: ['LOST?', 'US TOO'], honk: ['HONK IF', 'YOU EXIST'], sorry: ['BUMP', '(SORRY)'], count: ['CARS TODAY', '0 0 0 1'],
};
const ADS = {
  bolts: ['BREAKFAST BOLTS', 'now 10% less rust', '#c9502e', '#f6e3b4'], view: ['DUNE VIEW FLATS', 'all rooms are outside', '#2f6f73', '#f3ead2'], coolant: ['DRINK COOLANT', 'please do not drink coolant', '#2c4a86', '#e9f0f0'], thumbs: ['SPARE THUMBS', 'left ones half price', '#e0a63a', '#33251c'], beige: ['BEIGE', 'it is back', '#cdb893', '#6b5638'], nap: ['PAID NAPS', 'you lie down, we do the rest', '#5b3f6e', '#f4d9a0'], dust: ['DUST', 'locally sourced', '#8a5a35', '#f1dcb2'], hull: ['GLOSSO HULL WAX', 'for the shine nobody sees', '#1f5c4a', '#f6e7c1'],
};
const HELLO = { scrub: ['DRIP COUNTY', 'one drop each'], salt: ['THE BIG PAN', 'bring chips'], scrap: ['SORTING HILLS', 'please do not mix'], orchard: ['ROW 1 TO 9000', 'harvest: soon'], canyon: ['RED STAIRS', 'mind the walls'], marsh: ['SOFT GROUND', 'it is not ground'], solar: ['THE BLUE SEA', '4 000 000 plates, 1 customer'], snow: ['COLD DEPT.', 'close the door'], glass: ['GLASS DUNES', 'no throwing stones'] };
export const names = { signs: Object.keys(SIGNS), ads: Object.keys(ADS), hello: Object.keys(HELLO) };
const cells = {}; const S = 2048;
export function makeBoards() {
  const cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d'), r = rng(99), F = (n, w = 900) => `${w} ${n}px "Arial Narrow","Helvetica Neue",Arial,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const text = (s, x, y, size, wide, col, w = 900) => { g.font = F(size, w); const m = g.measureText(s).width; g.save(); g.translate(x, y); if (m > wide) g.scale(wide / m, 1); g.fillStyle = col; g.fillText(s, 0, 0); g.restore(); };
  const age = (x, y, w, h, rust) => { for (let i = 0; i < w * h / 900; i++) { const e = r(), a = x + (e < .5 ? (r() ** 2.4) * w * (r() < .5 ? 1 : 0) + (r() < .5 ? 0 : (1 - r() ** 2.4 * .2) * w) * 0 : r() * w), b = y + r() * h, q = .6 + r() * r() * 5; g.fillStyle = `rgba(${rust},${.15 + r() * .5})`; g.beginPath(); g.ellipse(clamp(a, x + q, x + w - q), clamp(b, y + q, y + h - q), q, q * (.6 + r()), 0, 0, 7); g.fill(); } for (let i = 0; i < 5; i++) { const a = x + r() * w, b = y + r() * h * .5, gr = g.createLinearGradient(0, b, 0, y + h); gr.addColorStop(0, `rgba(${rust},.4)`); gr.addColorStop(1, `rgba(${rust},0)`); g.fillStyle = gr; g.fillRect(a, b, 2 + r() * 5, y + h - b); } };
  const cell = (n, x, y, w, h, f) => { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); f(x, y, w, h); g.restore(); cells[n] = [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]; };
  let i = 0; for (const [n, [a, b, bg, fg]] of Object.entries(ADS)) { cell('ad:' + n, (i % 4) * 512, floor(i / 4) * 256, 512, 256, (x, y, w, h) => { const q = i; g.fillStyle = bg; g.fillRect(x, y, w, h); g.globalAlpha = .22; g.fillStyle = fg; for (let j = 0; j < 9; j++) { g.beginPath(); const s = q % 3; if (s === 0) g.arc(x + w * .82, y + h * .5, 20 + j * 26, 0, 7), g.lineWidth = 7, g.strokeStyle = fg, g.stroke(); else if (s === 1) g.fillRect(x + j * 62 - 20, y, 22, h); else { g.moveTo(x, y + h); g.lineTo(x + j * 70, y); g.lineTo(x + j * 70 + 26, y); g.fill(); } } g.globalAlpha = 1; text(a, x + w / 2, y + 108, 104, w - 44, fg); text(b, x + w / 2, y + 196, 40, w - 60, fg, 600); age(x, y, w, h, '70,40,25'); }); i++; }
  i = 0; for (const [n, [a, b]] of Object.entries(SIGNS)) { cell('sign:' + n, (i % 8) * 256, 512 + floor(i / 8) * 192, 256, 192, (x, y, w, h) => { const t = i % 3; const [bg, fg] = t === 0 ? ['#e2a02e', '#2a211b'] : t === 1 ? ['#e6dcc2', '#7e2c1f'] : ['#2f6660', '#efe4c6']; g.fillStyle = bg; g.fillRect(x, y, w, h); g.strokeStyle = fg; g.lineWidth = 7; g.strokeRect(x + 12, y + 12, w - 24, h - 24); if ('<>^v'.includes(a)) { g.save(); g.translate(x + w / 2, y + 74); if (a === '<') g.scale(-1, 1); g.lineWidth = 17; g.lineJoin = 'round'; g.beginPath(); if (a === '<' || a === '>') { g.moveTo(-34, 44); g.lineTo(-34, 2); g.quadraticCurveTo(-34, -28, 2, -28); g.lineTo(34, -28); g.moveTo(14, -48); g.lineTo(38, -28); g.lineTo(14, -8); } else { const s = a === '^' ? -1 : 1; g.moveTo(-80, -s * 24); g.quadraticCurveTo(-34, -s * 24, -26, 0); g.quadraticCurveTo(0, s * 56, 26, 0); g.quadraticCurveTo(34, -s * 24, 80, -s * 24); } g.stroke(); g.restore(); text(b, x + w / 2, y + 150, 38, w - 56, fg); } else { text(a, x + w / 2, y + 74, 62, w - 52, fg); text(b, x + w / 2, y + 132, 42, w - 52, fg, 700); } age(x, y, w, h, '96,48,24'); }); i++; }
  i = 0; for (const [n, [a, b]] of Object.entries(HELLO)) { cell('hello:' + n, (i % 4) * 512, 1088 + floor(i / 4) * 176, 512, 176, (x, y, w, h) => { g.fillStyle = '#5a4030'; g.fillRect(x, y, w, h); g.fillStyle = 'rgba(0,0,0,.18)'; for (let j = 0; j < 4; j++) g.fillRect(x, y + j * 44 + 41, w, 4); g.strokeStyle = '#e9d9ae'; g.lineWidth = 5; g.strokeRect(x + 12, y + 12, w - 24, h - 24); text(a, x + w / 2, y + 74, 78, w - 60, '#f1e2b8'); text(b, x + w / 2, y + 136, 34, w - 70, '#e0a45c', 600); age(x, y, w, h, '40,25,18'); }); i++; }
  for (let d = 0; d < 10; d++) cell('d' + d, d * 96, 1640, 96, 144, (x, y, w, h) => { g.fillStyle = '#e9e0c8'; g.fillRect(x, y, w, h); text(String(d), x + w / 2, y + h / 2 + 6, 140, w - 14, '#2a211c'); g.fillStyle = '#e9e0c8'; g.fillRect(x + w / 2 - 3, y, 6, h); age(x, y, w, h, '150,120,90'); });
  const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; M.board = patch(new T.MeshLambertMaterial({ map: t }), { key: 'board', color: 'diffuseColor.rgb*=1.-.25*uWet*(1.-uFreeze);' }); return t;
}
// a flat board with a picture from the sheet, facing -z (towards whoever drives up the road)
export function face(name, w, h, x = 0, y = 0, z = 0, bend = 0) {
  const g = new T.PlaneGeometry(w, h, bend ? 6 : 1, 1), c = cells[name], uv = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < uv.count; i++) { uv.setXY(i, lerp(c[0], c[2], uv.getX(i)), lerp(c[1], c[3], uv.getY(i))); if (bend) p.setZ(i, bend * (p.getX(i) / w * 2) ** 2 * (.5 + p.getY(i) / h)); } g.rotateY(PI).translate(x, y, z); g.computeVertexNormals(); return g;
}
export const digits = (n, w, h, x, y, z) => { const s = String(n), W = w / max(3, s.length); return mergeGeometries([...s].map((c, i) => face('d' + c, W, h, x - (i - (s.length - 1) / 2) * W, y, z))); };
export const shadowless = m => { m.castShadow = false; return m; };
