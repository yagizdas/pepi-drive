// Who can go on the trip: first the ten Pepis, then the people of crowd.js. tools/cast.mjs packs the finished character files into cast.json; here they are unpacked the first time somebody needs them.
//   CAST          [{ name, tone, shirt, pepi }]    who = place in this list; the two colours are for the hands in your own view
//   figure(who)   => { mesh, bones, say(k) } say: the mouth, 0 shut .. 1 wide open. One skinned body; every bone is set in the space of its parent object, arms and legs hang down along -y at rest
//   chunk(who, names, c)                     => Group with only the triangles of those bones, seen from the point c of the rest pose: a loose piece for the doll
// Both are there at once and fill themselves in a moment later.
import * as T from 'three';
import { slices } from './wristbox.js'; import { MAT, lerp } from '../lib.js';
import data from './cast.json';
import { PEOPLE, SEES, read } from './crowd.js';
import { kinds, real, hairs, talks } from './flesh.js';

export const S = .54, BONES = ['hips', 'chest', 'head', 'upperL', 'foreL', 'upperR', 'foreR', 'thighL', 'shinL', 'thighR', 'shinR', 'handL', 'handR', 'footL', 'footR'], KNEE = .36;
// joints of the rest pose, in the units of the files (feet at 0, 3 high); the same for every Pepi. Everybody: jointsOf(who), in metres
export const JOINT = { hips: [0, .72, 0], chest: [0, .8, 0], head: [0, 2.08, .01], upperL: [.545, 1.665, 0], foreL: [.545, 1.245, 0], handL: [.545, .785, 0], thighL: [.26, .72, 0], shinL: [.26, KNEE, 0], footL: [.26, .1, 0], upperR: [-.545, 1.665, 0], foreR: [-.545, 1.245, 0], handR: [-.545, .785, 0], thighR: [-.26, .72, 0], shinR: [-.26, KNEE, 0], footR: [-.26, .1, 0] };
// where everybody has the mouth: see talks() in flesh.js. Measured on the finished faces, in metres. No width: that mouth is open as it is and only gets longer
const LIPS = [[1.198, 0, .039, 1, '#a8463c'], [1.198, 0, .039, 1, '#a8463c'], [1.199, 0, .001, 1, '#000'], [1.198, .006, .039, 1, '#a5443c'], [1.198, .006, .039, 1, '#a8463c'], [1.186, 0, .046, 1, '#d8485e'], [1.194, .010, .039, 1, '#b04a40'], [1.196, .009, .039, 1, '#a04038'], [1.200, 0, .001, 1, '#000'], [1.187, .019, .047, 1, '#b8605a'],
  [1.4833, 0, .029, 0], [1.4750, 0, .027, 0], [1.4817, 0, .029, 0], [1.4730, 0, .027, 0], [1.4797, 0, .027, 0], [1.4805, -.001, .031, 0], [1.4770, 0, .029, 0], [1.4700, 0, .026, 0]], JAW = BONES.length, HEAD = 2;
const linear = c => new T.Color().setRGB(...c, T.LinearSRGBColorSpace);
export const CAST = data.map(d => ({ name: d.name, tone: linear(d.mats[d.name === 'Berkay' ? 12 : 1]), shirt: linear(d.shirt), pepi: true })), PEPIS = CAST.length, okWho = w => Number.isInteger(w) && w >= 0 && w < CAST.length;
CAST.push(...PEOPLE); const PEPI = Object.fromEntries(BONES.map(n => [n, JOINT[n].map(v => v * S)])); export const jointsOf = who => CAST[who]?.joint || PEPI, eyesOf = who => CAST[who]?.joint ? SEES : 2.44 * S;
const blade = new T.MeshStandardMaterial({ vertexColors: true, roughness: .5, side: T.DoubleSide }), gloss = new T.MeshStandardMaterial({ vertexColors: true, roughness: .4, metalness: .05 }), cache = [];

const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
async function picture(b64) { const b = await createImageBitmap(new Blob([bytes(b64)], { type: 'image/webp' }), { colorSpaceConversion: 'none' }), t = new T.Texture(b); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; t.needsUpdate = true; return t; }
async function unpack(who) {
  const d = data[who], raw = await new Response(new Blob([bytes(d.d)]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer(); let o = 0; const n = d.n;
  const join = (A, count, k) => { const a = new A(raw.slice(o, o += count * k * A.BYTES_PER_ELEMENT)), r = new A(count * k); for (let c = 0; c < k; c++) { r[c] = a[c * count]; for (let i = 1; i < count; i++) r[i * k + c] = r[(i - 1) * k + c] + a[c * count + i]; } return r; };      // differences, one axis after the other; whole numbers wrap round by themselves
  const P = join(Int16Array, n, 3), U = join(Uint16Array, n, 2), X = join(Uint16Array, d.i, 1), N = join(Int8Array, n, 3), B = join(Uint8Array, n, 3), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), uv = new Float32Array(n * 2), si = new Uint8Array(n * 4), sw = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) { const c = d.mats[B[i * 3]], b = B[i * 3 + 1], w = B[i * 3 + 2]; for (let k = 0; k < 3; k++) { pos[i * 3 + k] = P[i * 3 + k] * d.q * S; nor[i * 3 + k] = N[i * 3 + k] / 127; col[i * 3 + k] = c[k]; } uv[i * 2] = U[i * 2] / 65535; uv[i * 2 + 1] = U[i * 2 + 1] / 65535; si[i * 4] = b; si[i * 4 + 1] = b + (b === 7 || b === 9 ? 1 : 0); sw[i * 4] = 255 - w; sw[i * 4 + 1] = w; }
  const maps = await Promise.all(d.tex.map(picture)), mats = { matte: MAT.matte, gloss, metal: MAT.metal, glow: MAT.glow, glass: MAT.glass, propL: MAT.matte, propR: MAT.matte }; maps.forEach((map, i) => { mats['tex' + i] = new T.MeshStandardMaterial({ map, roughness: .72, vertexColors: true, alphaTest: .4 }); });
  const all = { P: pos, N: nor, C: col, U: uv, B: si, W: sw, X, parts: d.parts, mats }, I = n => BONES.indexOf(n); all.K = kinds(all, CAST[who].tone, I('head'), S, d.name === 'Bora'); for (const k in mats) if (k !== 'metal' && k !== 'glow' && k !== 'glass') mats[k] = real(k === 'matte' ? scarred(who) : mats[k], { S, tone: CAST[who].tone });
  const H = hairs(all, { K: all.K, S, HEAD: I('head'), CHEST: I('chest'), LIMBS: ['foreL', 'foreR', 'shinL', 'shinR', 'thighL', 'thighR'].map(I), seed: who + 1 }); if (H) { const glue = (A, a, b) => { const r = new A(a.length + b.length); r.set(a); r.set(b, a.length); return r; }, at = X.length, Y = glue(Uint32Array, X, H.X.map(v => v + n)); for (const k of ['P', 'N', 'C', 'U', 'B', 'W', 'K']) all[k] = glue(all[k].constructor, all[k], H[k]); all.X = Y; all.parts = [...d.parts, ['hairs', at, H.X.length]]; mats.hairs = blade; }
  return all;
}
export const load = who => cache[who] ||= who < PEPIS ? unpack(who) : read(who - PEPIS);
/* the old mark round both wrists, on whatever bare skin there is: the same one as on your own hands (hands.js SCAR) */
const marked = [], scarred = who => marked[who] ||= (() => {
  const m = MAT.matte.clone(), was = m.onBeforeCompile, key = m.customProgramCacheKey, tone = { value: CAST[who].tone };
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); s.uniforms.uTone = tone; s.vertexShader = 'varying vec3 vRest;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest=position;'); s.fragmentShader = 'varying vec3 vRest;uniform vec3 uTone;\n' + s.fragmentShader.replace('#include <color_fragment>', `float bare=step(distance(vColor.rgb,uTone),.12)*step(${(.36 * S).toFixed(3)},abs(vRest.x));\n#include <color_fragment>\n{float u=abs(vRest.y-${(.832 * S).toFixed(4)});float w=.0035*sin(vRest.z*310.+vRest.x*170.)+.0025*sin(vRest.z*720.);vec3 y=vec3(dot(diffuseColor.rgb,vec3(.3,.59,.11)));diffuseColor.rgb=mix(diffuseColor.rgb,y*vec3(1.16,1.04,.60),bare*smoothstep(.024,.008,u+w)*.5);diffuseColor.rgb=mix(diffuseColor.rgb,y*vec3(.74,.46,.62),bare*smoothstep(.013,.001,u+w)*.7);}`); };
  m.customProgramCacheKey = function () { return key.call(this) + 'scar'; }; return m;
})();
const attr = (g, d) => { g.setAttribute('position', new T.BufferAttribute(d.P, 3)); g.setAttribute('normal', new T.BufferAttribute(d.N, 3)); g.setAttribute('color', new T.BufferAttribute(d.C, 3)); g.setAttribute('uv', new T.BufferAttribute(d.U, 2)); if (d.K) g.setAttribute('rest', new T.BufferAttribute(d.K, 4)); return g; };

// which part of the head goes down with the jaw: the lower lip, the chin and what grows on it, less and less towards the ears and the neck. A tuft moves in one piece, and one that starts above the mouth (a moustache) stays where it is
const slope = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
function jawed(d, [y, up, w, drawn]) {
  const B = d.B.slice(), W = d.W.slice(), P = d.P, n = P.length / 3, tuft = new Map(), at = drawn ? null : Array.from({ length: n }, (_, i) => i), root = i => { while (at[i] !== i) i = at[i] = at[at[i]]; return i; };
  if (at) { for (let i = 0; i < d.X.length; i += 3) { at[root(d.X[i])] = root(d.X[i + 1]); at[root(d.X[i + 1])] = root(d.X[i + 2]); } const same = new Map(); for (let i = 0; i < n; i++) { const k = P[i * 3] + ',' + P[i * 3 + 1] + ',' + P[i * 3 + 2], j = same.get(k); if (j === undefined) same.set(k, i); else at[root(i)] = root(j); }
    for (let i = 0; i < n; i++) { const r = root(i), t = tuft.get(r); if (!t) tuft.set(r, { n: 1, top: i }); else { t.n++; if (P[i * 3 + 1] > P[t.top * 3 + 1]) t.top = i; } } }
  for (let i = 0; i < n; i++) { const t = at && tuft.get(root(i)), from = t && t.n < 120 ? t.top : i; if (from !== i || t && t.n < 120) B[i * 4 + 3] = 1; const h = B[i * 4] === HEAD ? 0 : B[i * 4 + 1] === HEAD && W[i * 4 + 1] ? 1 : -1; if (h < 0 || W[i * 4 + 2]) continue; const x = Math.abs(P[from * 3]), u = Math.min(x / w, 1.3), k = slope(0, drawn ? .014 : lerp(.003, .02, slope(.7, 1.2, u)), y + up * u * u - P[from * 3 + 1]) * (drawn ? slope(.135, .055, x) * slope(.04, .12, P[from * 3 + 2]) : slope(.075, .045, x) * slope(.045, .10, P[from * 3 + 2])); if (k < .01) continue; const all = W[i * 4 + h], j = Math.round(all * k); W[i * 4 + h] = all - j; B[i * 4 + 2] = JAW; W[i * 4 + 2] = j; }
  return { B, W };
}
const whole = [];
// where a cigarette goes, seen from the head bone: the corner of the mouth, on the skin
export const mouthOf = async who => { const d = await load(who), y = LIPS[who][0], J = jointsOf(who).head; let z = -9; for (let i = 0; i < d.P.length; i += 3) if (Math.abs(d.P[i] - .015) < .025 && Math.abs(d.P[i + 1] - y) < .02) z = Math.max(z, d.P[i + 2]); return [.015, y - J[1], (z > -9 ? z : .12) - J[2]]; };
// the left forearm, for what is taped to it (wristbox.js): up, how high above the hand's joint, and its outline there, [to the back, outwards] from the line between the joints. A watch somebody already wears stays free
export const armOf = async who => {
  const d = await load(who), J = jointsOf(who), h = J.handL, f = J.foreL, mine = [BONES.indexOf('handL'), BONES.indexOf('foreL')], ok = i => [0, 1, 2, 3].reduce((s, k) => s + (mine.includes(d.B[i * 4 + k]) ? d.W[i * 4 + k] : 0), 0) > 120; let up = CAST[who].joint ? .05 : .075, near = up > .06 ? .016 : .006; const I = [], J2 = [];
  for (const [cls, start, n] of d.parts) { if (cls === 'glow') for (let i = start; i < start + n; i++) if (ok(d.X[i])) { up = Math.max(up, d.P[d.X[i] * 3 + 1] - h[1] + .05); near = 0; } if (cls === 'metal' || cls === 'glow') for (let i = start; i < start + n; i++) J2.push(d.X[i]); else if (!(cls === 'hairs' || cls === 'glass' || cls.startsWith('prop'))) for (let i = start; i < start + n; i++) I.push(d.X[i]); }
  // no hair grows through it: what stands under case and strap goes
  const shave = at => { const y0 = h[1] + up - at; let n = 0; for (const [cls, start, count] of d.parts) if (cls === 'hairs') for (let i = start; i < start + count; i += 3) if ([0, 1, 2].some(k => ok(d.X[i + k]) && Math.abs(d.P[d.X[i + k] * 3 + 1] - y0) < .036)) { d.X[i + 1] = d.X[i + 2] = d.X[i]; n++; } if (n && whole[who]) whole[who].list[0][1].index.needsUpdate = true; };
  const all = [...I, ...J2]; const off = at => { const t = 1 - (up - at) / (f[1] - h[1]); return [(h[0] - f[0]) * t, (h[2] - f[2]) * t]; };      // the arm of the eight travellers leans a little forward at rest: how far its middle is from under the elbow there
  return { up, near, shave, off, slice: (to, worn) => { const y = h[1] + up - to, t = (y - h[1]) / (f[1] - h[1]), x0 = lerp(h[0], f[0], t), z0 = lerp(h[2], f[2], t); return slices(d.P, worn ? all : I, ok, 1, y).map(p => [z0 - p[2], p[0] - x0]); } };
};
export function figure(who) {
  const J = jointsOf(who), root = new T.Group(), bones = BONES.map(n => { const b = new T.Bone(); b.name = n; b.position.fromArray(J[n]); return b; }), f = { root, bones, mesh: null, props: [] }, lip = LIPS[who], drawn = lip[3], jaw = new T.Bone(), hinge = [0, lip[0] + (drawn ? .05 : .03), drawn ? 0 : .03]; root.add(...bones); jaw.name = 'jaw'; jaw.position.fromArray(hinge).sub(bones[HEAD].position); bones[HEAD].add(jaw); f.say = k => { jaw.rotation.x = k * (drawn ? .16 : .17); };
  const inv = [...BONES.map(n => J[n]), hinge].map(a => new T.Matrix4().makeTranslation(...a.map(v => -v)));
  f.ready = load(who).then(d => {
    let W = whole[who]; if (!W) { const g = attr(new T.BufferGeometry(), d), q = jawed(d, lip); g.setAttribute('skinIndex', new T.BufferAttribute(q.B, 4)); g.setAttribute('skinWeight', new T.BufferAttribute(q.W, 4, true)); g.setIndex(new T.BufferAttribute(d.X, 1)); W = whole[who] = { mats: Object.fromEntries(Object.entries(d.mats).map(([k, m]) => [k, k === 'skin' || k === 'matte' || k.startsWith('tex') ? talks(m, lip, JAW, HEAD) : m])), list: d.parts.map(([cls, start, count]) => { const p = new T.BufferGeometry(); for (const k in g.attributes) p.setAttribute(k, g.attributes[k]); p.setIndex(g.index); p.setDrawRange(start, count); return [cls, p]; }) }; }
    const sk = new T.Skeleton([...bones, jaw], inv); for (const [cls, g] of W.list) { const m = new T.SkinnedMesh(g, W.mats[cls]); m.bind(sk, new T.Matrix4()); m.frustumCulled = false; m.castShadow = cls !== 'glass' && cls !== 'hairs'; m.receiveShadow = cls !== 'glass' && cls !== 'glow'; m.userData.ghost = true; m.raycast = () => {}; if (cls === 'glass') m.renderOrder = 1; root.add(m); if (cls === 'propL') f.props[0] = m; if (cls === 'propR') f.props[1] = m; } return f;
  }); return f;
}

const cuts = new Map();
export function chunk(who, names, c) {
  const out = new T.Group(), key = who + names.join(); load(who).then(d => {
    let L = cuts.get(key); if (!L) { const want = new Set(names.map(n => BONES.indexOf(n))), has = i => want.has(d.B[i * 4]) && d.W[i * 4] > 20 || want.has(d.B[i * 4 + 1]) && d.W[i * 4 + 1] > 20; L = [];
      for (const [cls, start, count] of d.parts) { if (cls.startsWith('prop')) continue; const X = d.X, ix = [], map = new Map(), P = [], N = [], C = [], U = [], K = []; for (let i = start; i < start + count; i += 3) if (has(X[i]) || has(X[i + 1]) || has(X[i + 2])) for (let k = 0; k < 3; k++) { const v = X[i + k]; let w = map.get(v); if (w === undefined) { w = map.size; map.set(v, w); P.push(d.P[v * 3] - c[0], d.P[v * 3 + 1] - c[1], d.P[v * 3 + 2] - c[2]); N.push(d.N[v * 3], d.N[v * 3 + 1], d.N[v * 3 + 2]); C.push(d.C[v * 3], d.C[v * 3 + 1], d.C[v * 3 + 2]); U.push(d.U[v * 2], d.U[v * 2 + 1]); if (d.K) K.push(d.K[v * 4], d.K[v * 4 + 1], d.K[v * 4 + 2], d.K[v * 4 + 3]); } ix.push(w); }
        if (ix.length) { const g = attr(new T.BufferGeometry(), { P: new Float32Array(P), N: new Float32Array(N), C: new Float32Array(C), U: new Float32Array(U), K: d.K && new Float32Array(K) }); g.setIndex(ix); L.push([cls, g]); } } cuts.set(key, L); }
    for (const [cls, g] of L) { const m = new T.Mesh(g, d.mats[cls]); m.castShadow = m.receiveShadow = cls !== 'glass'; out.add(m); }
  }); return out;
}
