// What sticks to a windscreen: a grainy film of dust, drops that catch the light, splashes of mud. And the blades that take it off.
// Everything is measured in metres on the glass, so a grain is as big on a small car as on a bus. Two blades turn about the lower edge: what they reach is a fan, the corners stay dirty.
//   makeFilm()          a mesh; it borrows the geometry of the pane. m.dirt: how much there is at every angle of the fans, u: the numbers of the shader
//   fans(W, H, right)   where the blades of a pane of that size sit and how far they reach. right: the driver sits at the end where u is 1
//   blade()             a blade that lies on bent glass: lay(points, normals)
import * as T from 'three'; import { clamp, hash } from '../lib.js';

export const ANGLES = 64; const NS = 128; let noise = null;
// four kinds of unevenness, all without a seam: clouds, blotches, grain, flecks
function noisy() {
  if (noise) return noise; const at = (x, y, n, s) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const h = (a, b) => hash((i + a) % n, (j + b) % n, s), p = h(0, 0), q = h(0, 1); return (p + (h(1, 0) - p) * f) * (1 - g) + (q + (h(1, 1) - q) * f) * g; };
  const D = new Uint8Array(NS * NS * 4), sum = (x, y, l, s) => l.reduce((a, [n, w], k) => a + at(x * n, y * n, n, s + k) * w, 0); for (let j = 0; j < NS; j++) for (let i = 0; i < NS; i++) { const x = i / NS, y = j / NS, k = (j * NS + i) * 4; D[k] = 255 * sum(x, y, [[4, .5], [8, .3], [16, .2]], 1); D[k + 1] = 255 * sum(x, y, [[13, .45], [29, .33], [61, .22]], 7); D[k + 2] = 255 * sum(x, y, [[64, .6], [128, .4]], 13); D[k + 3] = 255 * hash(i, j, 17); }
  noise = new T.DataTexture(D, NS, NS); noise.wrapS = noise.wrapT = T.RepeatWrapping; noise.magFilter = T.LinearFilter; noise.minFilter = T.LinearMipmapLinearFilter; noise.generateMipmaps = true; noise.anisotropy = 4; noise.needsUpdate = true; return noise;
}

const HEAD = `varying vec2 vG;uniform sampler2D tN,tD;uniform vec2 uSize;uniform vec4 uFan,uArc;uniform float uRest,uRun,uOdd,uSplat;uniform vec3 uDust,uMud,uKind;
vec3 rnd(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yzz)*q.zyx);}
// how deep a point lies inside a fan (metres, below 0: outside), at which angle (0..1), how far from the pivot
vec3 fan(vec2 p,float x){vec2 d=vec2(p.x-x,p.y-uFan.z);float r=length(d),a=atan(d.y,d.x);return vec3(min(min(a-uArc.x,uArc.y-a)*r,min(r-uArc.z,uFan.w-r)),(a-uArc.x)/(uArc.y-uArc.x),r);}
float left(float s){return texture2D(tD,vec2(.5/${ANGLES}.+clamp(s,0.,1.)*${ANGLES - 1}./${ANGLES}.,.5)).r;}
// beads: xy leans, z how much of one covers this point
vec3 beads(vec2 m,float c,float d,float s){vec2 g=m/c,i=floor(g),f=g-i;vec3 h=rnd(i+s),k=rnd(i*1.7+s+9.);float r=(.13+.30*h.z*h.z)*smoothstep(k.x*.85,k.x*.85+.2,d);if(r<.02)return vec3(0.);
  vec2 q=f-.5-(h.xy-.5)*(1.-2.*r);q.y*=.80+.2*k.y;q.x+=(q.y*q.y)*(k.z-.5)*1.6;q/=r;float l=length(q);return vec3(q*step(l,1.),smoothstep(1.,.86,l));}
// drops that run, each in a lane of its own, with a wet trail that breaks into beads
vec3 runs(vec2 m,float d){float w=.042,x=m.x/w,i=floor(x);vec3 h=rnd(vec2(i,uOdd+3.));float wig=(texture2D(tN,vec2(i*.37,m.y*.9)).g-.5)*.9,y=m.y/.34+uRun*(.6+.8*h.x)+h.y*7.,j=floor(y),fy=y-j;vec3 k=rnd(vec2(i,j)+21.);if(k.x>d*.75)return vec3(0.);
  vec2 q=vec2((x-i-.5-wig*.5-(k.y-.5)*.2)*w,(fy-.16)*.34);float r=.0045+.004*k.z;vec2 b=q/vec2(r,r*1.35);float l=length(b);if(l<1.)return vec3(b,smoothstep(1.,.86,l));
  float t=(fy-.16)/.7;if(t<0.||t>1.)return vec3(0.);float n=texture2D(tN,vec2(i*.21,m.y*7.)).b,u=r*.55*(1.-t)*smoothstep(.36,.6,n);float s=q.x/max(u,1e-5);return abs(s)<1.?vec3(s,0.,.8*(1.-s*s)):vec3(0.);}
float splat(vec2 m,float c,float d,float s,float n){vec2 g=m/c,i=floor(g);float o=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 e=vec2(float(x),float(y));vec3 h=rnd(i+e+s);float k=rnd(i+e+s+5.).x;if(k>d)continue;vec2 q=g-i-e-h.xy;q.y*=q.y<0.?.62:1.;float r=(.14+.44*h.z*h.z)*(.75+.7*n)*smoothstep(0.,.18,d-k);o=max(o,smoothstep(r,r*.72,length(q)));}return o;}
`, BODY = `
  vec2 m=vG*uSize,p=vec2(uArc.w>0.?m.x:uSize.x-m.x,m.y),o=m+uOdd;float c1=texture2D(tN,o*.8).r,c2=texture2D(tN,o*2.7).g,c3=texture2D(tN,o*9.).b,c4=texture2D(tN,o*vec2(17.,1.3)).g;
  vec3 A=fan(p,uFan.x),B=fan(p,uFan.y);float ragged=(c2-.5)*.012,inA=smoothstep(-.002,.004,A.x+ragged),inB=smoothstep(-.002,.004,B.x+ragged),dA=left(A.y),dB=left(B.y),d=mix(uRest,dA,inA);d=mix(d,min(d,dB),inB);
  float in1=max(inA,inB),was=max(0.,uRest-d),e=max(A.x,B.x)+ragged;vec3 C=A.x>B.x?A:B;
  float ridge=max(0.,uRest-(A.x>B.x?dA:dB))*exp(-abs(e+.003)/.0045)*(.35+c2);                       // what the blade pushed together where it turns round
  float smear=in1*max(0.,uRest-d)*(smoothstep(.56,.74,texture2D(tN,vec2(C.z*7.3,C.y*.22)).g)*.32+smoothstep(.62,.8,texture2D(tN,vec2(C.z*23.,C.y*.5+.4)).g)*.20)*(.4+.9*c1);
  float rim=min(min(m.x,uSize.x-m.x),min(m.y*.8,uSize.y-m.y)),gather=exp(-max(rim,0.)/.055);float left0=1.;vec3 sum=vec3(0.);float all=0.;vec3 lean=vec3(0.);float wet=0.;
  if(uKind.y>.01){float t=d*(.30+1.25*smoothstep(.22,.78,c1*.62+c2*.38))*(.35+.65*d)+d*gather*.85+d*.35*smoothstep(.52,.75,c4)+ridge*1.5+smear;float k=(1.-exp(-2.5*t))*(.80+.28*c3);k=max(k,step(.86,c3)*min(1.,d*1.6)*.55);k=min(k,.95)*uKind.y;
    vec3 col=uDust*(.70+.42*c1+.24*(c3-.5)-.16*smoothstep(.55,.8,c4));sum+=col*k;all+=k;left0*=1.-k;}
  if(uKind.x>.01){vec3 b=runs(m,d);if(b.z<.05)b=beads(m,.026,d*.8,uOdd);if(b.z<.05)b=beads(m+.31,.0125,d,uOdd+40.);if(b.z<.05)b=beads(m+.77,.0062,d*.9,uOdd+80.);float l=length(b.xy);
    float up=smoothstep(-.85,.75,b.y),sh=mix(1.5,.16,up)*(1.-.45*smoothstep(.72,1.,l));sh+=2.4*smoothstep(.30,.08,length(b.xy-vec2(-.32,.42)));                    // a drop shows the world upside down: bright below, dark above, and one glint
    float k=max(b.z*mix(.42,.86,l*l),(d*.10+gather*d*.12+smear*.35)*(.6+c1))*uKind.x;sum+=vec3(.78,.86,.90)*mix(.9,sh,b.z)*k;all+=k;left0*=1.-k;lean=b*uKind.x;wet=b.z*uKind.x;}
  if(uKind.z>.01){d*=uSplat;gather*=uSplat;ridge*=uSplat;smear*=uSplat;float f=max(max(splat(o,.17,d*.75,1.,c2),splat(o,.075,d*.85,31.,c2)),splat(o,.026,d*.8,61.,c2)),fill=smoothstep(.30,.0,(c1*.6+c2*.4)-(d-.52)*1.25);f=max(f,fill*smoothstep(.45,.8,d));float t=d*(.25+.6*c1)+d*gather*.7+ridge*1.4+smear;float k=max(f*.985,(1.-exp(-1.5*t))*(.75+.3*c3))*uKind.z;
    vec3 col=uMud*mix(1.35,.62+.75*c2+.3*(c3-.5),f);float over=1.-f*uKind.z;sum*=over;all*=over;sum+=col*k;all+=k;left0*=1.-k;wet=max(wet,f*.55*uKind.z);}
  if(left0>.996)discard;diffuseColor.rgb=sum/max(all,.001);diffuseColor.a=1.-left0;
`;
export function makeFilm() {
  const D = new Uint8Array(ANGLES), tex = new T.DataTexture(D, ANGLES, 1, T.RedFormat); tex.minFilter = tex.magFilter = T.LinearFilter; tex.needsUpdate = true;
  const u = { tN: { value: noisy() }, tD: { value: tex }, uSize: { value: new T.Vector2(1.3, .6) }, uFan: { value: new T.Vector4(.1, .7, 0, .5) }, uArc: { value: new T.Vector4(.06, 1.66, .08, 1) }, uRest: { value: 0 }, uRun: { value: 0 }, uSplat: { value: 1 }, uOdd: { value: 0 }, uDust: { value: new T.Color('#c39a62') }, uMud: { value: new T.Color('#4d331f') }, uKind: { value: new T.Vector3(0, 1, 0) } };
  const mat = new T.MeshStandardMaterial({ transparent: true, depthWrite: false, roughness: .95, side: T.DoubleSide, forceSinglePass: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  mat.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = 'varying vec2 vG;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=uv;').replace('void main() {', '#ifndef USE_UV\n#define PEPI_UV\n#endif\nvoid main() {'); s.fragmentShader = HEAD + s.fragmentShader.replace('#include <map_fragment>', BODY).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.22,wet);')
    // the light falls on it from outside, and from inside one sees it shine through: the normal looks outwards on both sides
    .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n#ifdef DOUBLE_SIDED\nnormal*=faceDirection;\n#endif\nif(lean.z>.05){vec3 a1=dFdx(-vViewPosition),a2=dFdy(-vViewPosition);vec2 b1=dFdx(m),b2=dFdy(m);float w=sign(b1.x*b2.y-b2.x*b1.y);normal=normalize(normal+(normalize(a1*b2.y-a2*b1.y)*lean.x+normalize(a2*b1.x-a1*b2.x)*lean.y)*w*.8);}'); }; mat.customProgramCacheKey = () => 'screenfilm';
  const o = new T.Mesh(new T.BufferGeometry(), mat); o.renderOrder = 6; o.userData.ghost = true; o.raycast = () => {}; return Object.assign(o, { u, tex, bytes: D, dirt: new Float32Array(ANGLES), rest: 0 });
}
export const fans = (W, H, right) => { const R = Math.min(H * .95, W * .485), a = .045, x0 = Math.min(W * .06 + R * .1, .2), x1 = Math.max(x0 + R * .8, Math.min(x0 + R * 1.12, W - .025 - R)); return { W, H, R, r0: R * .13, y: -.012, x: [x0, x1], a0: a, a1: Math.PI / 2 + Math.min(.16, (x0 - .02) / R), side: right ? -1 : 1 }; };

/* ---------- a blade: rubber below, a steel back above, bent along the glass ---------- */
const RINGS = 11, SHAPE = [[-.002, 0], [-.0035, .008], [-.0085, .010], [-.0085, .016], [.0085, .016], [.0085, .010], [.0035, .008], [.002, 0]], INK = new T.Color('#141211'), BACK = new T.Color('#2a2725');
export function blade(mat) {
  const S = SHAPE.length - 1, n = RINGS * S * 2, P = new Float32Array(n * 3), N = new Float32Array(n * 3), K = new Float32Array(n * 3), I = []; for (let r = 0; r < RINGS; r++) for (let s = 0; s < S; s++) for (let e = 0; e < 2; e++) (s > 1 && s < 5 ? BACK : INK).toArray(K, (r * S * 2 + s * 2 + e) * 3); for (let r = 0; r < RINGS - 1; r++) for (let s = 0; s < S; s++) { const a = r * S * 2 + s * 2, b = a + S * 2; I.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('color', new T.BufferAttribute(K, 3)); g.setIndex(I); const m = new T.Mesh(g, mat); m.frustumCulled = false; m.castShadow = false; m.userData.ghost = true; m.raycast = () => {}; const t = new T.Vector3(), x = new T.Vector3();
  m.rings = RINGS; m.lay = (at, nor) => { for (let r = 0; r < RINGS; r++) { const w = r === 0 || r === RINGS - 1 ? .55 : 1; t.copy(at[Math.min(RINGS - 1, r + 1)]).sub(at[Math.max(0, r - 1)]).normalize(); x.crossVectors(t, nor[r]).normalize(); for (let s = 0; s < S; s++) { const [x0, y0] = SHAPE[s], [x1, y1] = SHAPE[s + 1], l = Math.hypot(x1 - x0, y1 - y0), nx = -(y1 - y0) / l, ny = (x1 - x0) / l; for (let e = 0; e < 2; e++) { const i = (r * S * 2 + s * 2 + e) * 3, u = (e ? x1 : x0) * w, v = (e ? y1 : y0) + .002; for (const [j, q] of ['x', 'y', 'z'].entries()) { P[i + j] = at[r][q] + x[q] * u + nor[r][q] * v; N[i + j] = x[q] * nx + nor[r][q] * ny; } } } } g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true; }; return m;
}
