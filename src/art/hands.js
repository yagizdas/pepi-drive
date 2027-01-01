// Bare hands: one smooth skin grown around sixteen joints, nails on top, a plain work sleeve behind the wrist. Every hand in the game comes from here:
// glove(side) is the moving pair in your own view (ownlimbs.js puts the skin and the sleeve of the chosen character on its bones), posed(...) freezes one in a pose (tools, repairs, passengers, other people).
// Hand space: palm looks down -y, fingers point +z, the thumb of the right hand is at +x (the left one is a mirror). Origin: middle of the palm.
import * as T from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { kit, MAT, clamp, lerp, smooth, vnoise } from '../lib.js'; import { weld } from '../quick.js';

// SCAR: how far behind the middle of the palm the old mark runs round the wrist; the cuffs of the last machine (beyond.js) close exactly there
export const SCAR = .078, SEG = [.036, .028, .023], ARMB = 16, WRIST = 17, TONE = '#c98d68';      // finger bones: 1..12 four fingers of three, 13..15 the thumb, 16 the sleeve, 17 the wrist
const FIN = [[.034, .95, 1], [.0115, 1.06, 1.03], [-.0115, 1, .98], [-.034, .82, .86]], THUMB = [.036, .031, .024], T0 = [.04, -.008, -.024], CLOTH = '#5f5b47', RIB = '#4a4738', CUFF = .1;
const RF = [.0112, .0102, .0094, .0079], RT = [.0152, .0122, .0114, .0092];

/* ---------- the skeleton at rest ---------- */
function skeleton(s) {
  const rest = [{ x: 0, y: 0, z: 0, ry: 0 }], up = [-1], bone = (parent, x, y, z, ry = 0) => { rest.push({ x: x * s, y, z, ry: ry * s }); up.push(parent); };
  FIN.forEach(([x, k], i) => { bone(0, x, .001, .044 - Math.abs(i - 1.2) * .003); bone(i * 3 + 1, 0, 0, SEG[0] * k); bone(i * 3 + 2, 0, 0, SEG[1] * k); });
  bone(0, ...T0, .85); bone(13, 0, 0, THUMB[0]); bone(14, 0, 0, THUMB[1]); bone(0, 0, 0, -.052); bone(0, 0, 0, -.052);
  const bones = rest.map(r => { const b = new T.Bone(); b.position.set(r.x, r.y, r.z); b.rotation.set(0, r.ry, 0, 'YXZ'); return b; }); bones.forEach((b, i) => { if (up[i] >= 0) bones[up[i]].add(b); }); bones[0].updateMatrixWorld(true); return bones;
}

/* ---------- the shape: tapered bones melted into each other (right hand) ---------- */
const capsule = (a, b, r0, r1, sy = 1) => { const x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2]; return { a, x, y, z, l: 1 / (x * x + y * y + z * z), r0, dr: r1 - r0, sy }; };
const far = (c, x, y, z) => { x -= c.a[0]; y -= c.a[1]; z -= c.a[2]; const t = clamp((x * c.x + y * c.y + z * c.z) * c.l); x -= c.x * t; y = (y - c.y * t) * c.sy; z -= c.z * t; return Math.sqrt(x * x + y * y + z * z) - c.r0 - c.dr * t; };
const melt = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
const lerpZ = (ax, az, bx, bz, t) => [lerp(ax, bx, t), 0, lerp(az, bz, t)];
const digits = [], palmar = [], ridges = [];
FIN.forEach(([x, k, w], i) => {
  let z = .044 - Math.abs(i - 1.2) * .003; const c = []; for (let j = 0; j < 3; j++) { const l = SEG[j] * k - (j === 2 ? .004 : 0); c.push(capsule([x, .001, z], [x, j === 2 ? -.0005 : .001, z + l], RF[j] * w, RF[j + 1] * w)); z += SEG[j] * k; } digits.push(c);
  palmar.push(capsule([x * .56, -.0015, -.046], [x, -.0015, .038 - Math.abs(i - 1.2) * .003], .0142, .0122 * (.5 + w / 2))); const kz = .040 - Math.abs(i - 1.2) * .003; ridges.push(capsule([x * .4, .0118, -.042], [x, .0118, kz], .0008, .0022), capsule([x, .0062, kz + .001], [x, .0062, kz + .004], .0078 * w, .0066 * w));
});
{ let p = T0; const S = Math.sin(.85), C = Math.cos(.85), c = []; THUMB.forEach((l, j) => { const q = [p[0] + S * (l - (j === 2 ? .004 : 0)), p[1], p[2] + C * (l - (j === 2 ? .004 : 0))]; c.push(capsule(p, q, RT[j], RT[j + 1])); p = [p[0] + S * l, p[1], p[2] + C * l]; }); digits.push(c); }
palmar.push(capsule([.014, -.007, -.044], [.036, -.008, -.012], .0145, .0138), capsule([.03, -.004, -.02], [.034, -.003, .026], .0095, .0098), capsule([-.017, -.007, -.042], [-.027, -.0055, .016], .0142, .0112));
const wrist = capsule([.0, -.001, -.05], [.0, -.001, -.185], .0268, .031, 1.36);
const palmAt = (x, y, z) => { let d = far(wrist, x, y, z); for (const c of palmar) d = melt(d, far(c, x, y, z), .012); for (const c of ridges) d = melt(d, far(c, x, y, z), .006); return d; };
const digitAt = (i, x, y, z) => { const c = digits[i]; return melt(melt(far(c[0], x, y, z), far(c[1], x, y, z), .003), far(c[2], x, y, z), .003); };
const shape = (x, y, z) => { let f = 9; for (let i = 0; i < 4; i++) f = Math.min(f, digitAt(i, x, y, z)); const p = palmAt(x, y, z); return melt(melt(p, f, .009), digitAt(4, x, y, z), .016); };

const tint = (list, x, y, z, n) => {                                  // redder where the blood is close, paler inside, a line where it folds
  const C = tint.c ||= { base: new T.Color(TONE), pale: new T.Color('#dba585'), red: new T.Color('#b8694c'), line: new T.Color('#94583d'), scar: new T.Color('#9a6f74'), o: new T.Color() }, o = C.o.copy(C.base), under = smooth(.1, -.7, n[1]); o.lerp(C.pale, under * .8).lerp(C.red, .16 * vnoise(x * 90 + 7, z * 90 + y * 60, 4));
  let near = 0, d = 1e9; for (let i = 0; i < 5; i++) { const v = digitAt(i, x, y, z); if (v < d) { d = v; near = i; } }
  if (d < .004) { const c = digits[near], along = ((x - c[0].a[0]) * c[0].x + (z - c[0].a[2]) * c[0].z) * Math.sqrt(c[0].l), k = near === 4 ? 1 : FIN[near][1], S = near === 4 ? THUMB : SEG, j1 = S[0] * k, j2 = j1 + S[1] * k, end = j2 + S[2] * k; o.lerp(C.red, smooth(j2 + .006, end, along) * .42);
    for (const j of [j1, j2]) { const u = along - j; if (n[1] > .1) o.lerp(C.red, Math.exp(-u * u / 4e-5) * .4 * n[1]); const s = n[1] > 0 ? Math.abs(Math.abs(u) - .0022) : Math.abs(u); o.lerp(C.line, clamp(1 - s / .0016) * .34); } if (near < 4 && n[1] < 0) o.lerp(C.line, clamp(1 - Math.abs(along - .012) / .0018) * .3); }
  else if (n[1] > .2) for (const [i, f] of FIN.entries()) { const u = x - f[0], v = z - .043 + Math.abs(i - 1.2) * .003; o.lerp(C.red, Math.exp(-(u * u + v * v) / 5e-5) * .42); }
  if (z < -.05) { const u = Math.abs(z + SCAR + x * .03); o.lerp(C.scar, smooth(.0065, .003, u) * .16).lerp(C.red, clamp(1 - Math.abs(u - .006) / .0025) * .16); }
  if (d > .003 && n[1] < -.45) for (const [ax, az, bx, bz, b] of [[.03, .012, -.03, .002, .004], [.036, .021, -.02, .026, .005], [.03, .012, .002, -.044, -.012]]) { const px = bx - ax, pz = bz - az, l = px * px + pz * pz, t = clamp(((x - ax) * px + (z - az) * pz) / l), w = Math.sqrt(l), q = lerpZ(ax, az, bx, bz, t), e = Math.hypot(x - q[0] - (pz / w) * b * Math.sin(t * Math.PI), z - q[2] + (px / w) * b * Math.sin(t * Math.PI)); o.lerp(C.line, clamp(1 - e / .0019) * .42); }
  o.toArray(list, list.length);
};

// a grid of samples, a point in every cell the surface crosses, pulled exactly onto it
function grow(cell) {
  const lo = [-.062, -.036, -.155], N = [Math.ceil(.172 / cell), Math.ceil(.066 / cell), Math.ceil(.3 / cell)].map(n => Math.ceil(n / 4) * 4 + 1), [A, B, D] = N, F = new Float32Array(A * B * D), at = (i, j, k) => (k * B + j) * A + i, X = i => lo[0] + i * cell, Y = i => lo[1] + i * cell, Z = i => lo[2] + i * cell, skip = cell * 5.2;
  F.fill(1); for (let k = 0; k < D; k += 4) for (let j = 0; j < B; j += 4) for (let i = 0; i < A; i += 4) { const d = shape(X(i + 1.5), Y(j + 1.5), Z(k + 1.5)), out = Math.abs(d) > skip; for (let c = k; c < Math.min(D, k + 4); c++) for (let b = j; b < Math.min(B, j + 4); b++) for (let a = i; a < Math.min(A, i + 4); a++) F[at(a, b, c)] = out ? d : shape(X(a), Y(b), Z(c)); }
  const pos = [], nor = [], col = [], idx = [], id = new Int32Array(A * B * D).fill(-1), h = 4e-4, grad = (x, y, z) => { const n = [shape(x + h, y, z) - shape(x - h, y, z), shape(x, y + h, z) - shape(x, y - h, z), shape(x, y, z + h) - shape(x, y, z - h)], l = Math.hypot(...n) || 1; return [n[0] / l, n[1] / l, n[2] / l, l / (2 * h)]; };
  for (let k = 0; k < D - 1; k++) for (let j = 0; j < B - 1; j++) for (let i = 0; i < A - 1; i++) {
    let inside = 0; for (let c = 0; c < 8; c++) if (F[at(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2))] < 0) inside++; if (!inside || inside === 8) continue; let n = 0, x = 0, y = 0, z = 0;
    for (let c = 0; c < 8; c++) for (let b = 1; b < 8; b <<= 1) { if (c & b) continue; const e = c | b, u = F[at(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2))], v = F[at(i + (e & 1), j + (e >> 1 & 1), k + (e >> 2))]; if (u < 0 === v < 0) continue; const t = u / (u - v); x += lerp(c & 1, e & 1, t); y += lerp(c >> 1 & 1, e >> 1 & 1, t); z += lerp(c >> 2, e >> 2, t); n++; }
    x = X(i + x / n); y = Y(j + y / n); z = Z(k + z / n); let g; for (let r = 0; r < 2; r++) { g = grad(x, y, z); const d = clamp(shape(x, y, z) / Math.max(.5, g[3]), -cell * .6, cell * .6); x -= g[0] * d; y -= g[1] * d; z -= g[2] * d; } g = grad(x, y, z); id[at(i, j, k)] = pos.length / 3; pos.push(x, y, z); nor.push(g[0], g[1], g[2]); tint(col, x, y, z, g);
  }
  const quad = (a, b, c, d, f) => { if (Math.min(a, b, c, d) < 0) return; f ? idx.push(a, b, c, a, c, d) : idx.push(a, c, b, a, d, c); };
  for (let k = 1; k < D - 1; k++) for (let j = 1; j < B - 1; j++) for (let i = 1; i < A - 1; i++) { const s = F[at(i, j, k)] < 0; if (s !== F[at(i + 1, j, k)] < 0) quad(id[at(i, j - 1, k - 1)], id[at(i, j, k - 1)], id[at(i, j, k)], id[at(i, j - 1, k)], s); if (s !== F[at(i, j + 1, k)] < 0) quad(id[at(i - 1, j, k - 1)], id[at(i - 1, j, k)], id[at(i, j, k)], id[at(i, j, k - 1)], s); if (s !== F[at(i, j, k + 1)] < 0) quad(id[at(i - 1, j - 1, k)], id[at(i, j - 1, k)], id[at(i, j, k)], id[at(i - 1, j, k)], s); }
  const n = pos.length / 3, si = new Uint16Array(n * 4), sw = new Float32Array(n * 4);
  for (let v = 0; v < n; v++) {                                       // every point follows the bones it lies next to: its own finger's and the palm's
    const x = pos[v * 3], y = pos[v * 3 + 1], z = pos[v * 3 + 2]; let f = 0, fd = 1e9; for (let i = 0; i < 5; i++) { const d = digitAt(i, x, y, z); if (d < fd) { fd = d; f = i; } } const W = [[0, palmAt(x, y, z)], ...digits[f].map((c, j) => [f * 3 + 1 + j, far(c, x, y, z)])], m = Math.min(...W.map(w => w[1])), tau = f === 4 ? .0034 : .0021; let sum = 0;
    if (z < -.04) { const w = smooth(-.042, -.066, z); W.splice(1, 3, [WRIST, 0]); W[0][1] = 1 - w; W[1][1] = w; W.length = 2; } else for (const w of W) w[1] = Math.exp(-(w[1] - m) / tau); for (const w of W) sum += w[1]; W.forEach(([b, w], i) => { si[v * 4 + i] = b; sw[v * 4 + i] = w / sum; });
  }
  return { pos: new Float32Array(pos), nor: new Float32Array(nor), col: new Float32Array(col), si, sw, idx };
}
const grown = new Map(), skinOf = cell => { let g = grown.get(cell); if (!g) grown.set(cell, g = grow(cell)); return g; };

/* ---------- one hand: skin, nails, sleeve ---------- */
const attr = (g, name, a, n) => g.setAttribute(name, new T.BufferAttribute(a, n));
function body(s, bones, cell, sleeve = true, raw = false) {
  const S = skinOf(cell), g = new T.BufferGeometry(), pos = S.pos.slice(), nor = S.nor.slice(), idx = S.idx.slice(); if (s < 0) { for (let i = 0; i < pos.length; i += 3) { pos[i] *= -1; nor[i] *= -1; } for (let i = 0; i < idx.length; i += 3) { const t = idx[i]; idx[i] = idx[i + 1]; idx[i + 1] = t; } }
  attr(g, 'position', pos, 3); attr(g, 'normal', nor, 3); attr(g, 'color', S.col.slice(), 3); attr(g, 'skinIndex', S.si.slice(), 4); attr(g, 'skinWeight', S.sw.slice(), 4); g.setIndex(idx); const list = [g];
  const put = (i, f) => { const k = kit(); f(k); const g = k.geo(), n = g.attributes.position.count, a = new Uint16Array(n * 4), w = new Float32Array(n * 4); g.applyMatrix4(bones[i].matrixWorld); for (let j = 0; j < n; j++) { a[j * 4] = i; w[j * 4] = 1; } attr(g, 'skinIndex', a, 4); attr(g, 'skinWeight', w, 4); g.setIndex([...Array(n).keys()]); list.push(g); };
  const nail = (i, l, r, turn) => put(i, k => { const seg = cell > .003 ? 8 : 14, m = new T.Matrix4().makeRotationZ(turn), put = (sx, sy, sz, y, z, c) => k.add(new T.SphereGeometry(1, seg, seg).scale(sx, sy, sz).translate(0, y, z).applyMatrix4(m), c); put(r * .74, r * .3, r * 1.02, r * .8, l - r * .32, p => p.z > l + r * .38 ? '#e9d0bb' : p.z < l - r * .98 ? '#dcae97' : '#d2967c'); });
  FIN.forEach(([, k, w], f) => nail(f * 3 + 3, SEG[2] * k - .003, RF[3] * w, 0)); nail(15, THUMB[2] - .003, RT[3], 0);
  if (sleeve) put(ARMB, k => { const seg = cell > .003 ? 12 : 26; const g = new T.CylinderGeometry(.052, .041, 1, seg, 40, true), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), a = Math.atan2(x, z), e = smooth(.5, .42, y), f = 1 + e * (Math.sin(y * 46 + Math.sin(a) * 2.2 + Math.cos(a * 2) * 1.3) * .045 + (vnoise(Math.cos(a) * 3 + 9, y * 11 + Math.sin(a) * 3, 6) - .5) * .12); P.setX(i, x * f); P.setZ(i, z * f); } g.computeVertexNormals(); k.add(g, p => { const f = vnoise(Math.atan2(p.x, p.z) * 5, p.y * 14, 3); return f > .62 ? '#69654f' : f < .3 ? '#565240' : CLOTH; }, 0, 0, -.5, -Math.PI / 2); });
  if (sleeve) put(WRIST, k => { const seg = cell > .003 ? 12 : 30, z = -CUFF; k.add(new T.CylinderGeometry(.0405, .0385, .03, seg, 1, true), p => Math.sin(Math.atan2(p.x, p.z) * 30) > .2 ? RIB : CLOTH, 0, 0, z - .008, -Math.PI / 2); k.torus(.0375, .0032, RIB, 0, 0, z + .007, 0, 0, 0, seg); });
  if (raw) { const g = mergeGeometries([list[0], weld(mergeGeometries(list.slice(1)))]); g.userData.skin = S.pos.length / 3; return g; }
  return weld(mergeGeometries(list));
}
const inv = new T.Quaternion(), dir = new T.Vector3(), Z = new T.Vector3(0, 0, -1);
const bendTo = (B, s, bend) => { for (let i = 0; i < 12; i++) B[i + 1].rotation.x = bend[i]; for (let f = 0; f < 4; f++) B[f * 3 + 1].rotation.y = (1.2 - f) * bend[15] * s; B[13].rotation.set(bend[12] * .55, .85 * s - bend[12] * .7 * s, bend[12] * -.9 * s, 'YXZ'); B[14].rotation.y = -bend[13] * s; B[15].rotation.y = -bend[14] * s; };
const armTo = (B, to, long = 1) => { dir.copy(to); dir.z += .052; const l = dir.length(); B[WRIST].quaternion.setFromUnitVectors(Z, dir.divideScalar(l || 1)); const A = B[ARMB]; A.quaternion.copy(B[WRIST].quaternion); A.position.copy(dir).multiplyScalar(CUFF); A.position.z -= .052; A.scale.set(1, 1, clamp(l - CUFF, .2, 3) / long); };

/* glove(1).set(position, quaternion, bend, elbow, size)   bend: 15 angles (three for each finger from the index on, then the thumb: across, bend, bend) + spread; elbow: world position of the sleeve's far end */
export function glove(s) {
  const bones = skeleton(s), m = new T.SkinnedMesh(body(s, bones, .0023), MAT.skin); m.add(bones[0]); m.bind(new T.Skeleton(bones), new T.Matrix4()); m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false; m.userData.ghost = true; m.raycast = () => {}; m.updateMatrixWorld(true);
  return { mesh: m, bones, side: s, long: 1, set(pos, q, bend, elbow, size = 1) { bones[0].position.copy(pos); bones[0].quaternion.copy(q); bones[0].scale.setScalar(size); bendTo(bones, s, bend); armTo(bones, dir.copy(elbow).sub(pos).applyQuaternion(inv.copy(q).invert()).divideScalar(size), this.long); } };
}
// skin and nails alone, at rest; userData.skin: how many of its corners are skin, the rest are nails
export const bare = s => body(s, skeleton(s), .0023, false, true);
/* posed(side, bend, { elbow: in hand space, tip: 'index' | 'pinch' moves that point to the origin, cell }) => geometry in hand space, metres, for MAT.skin */
export function posed(s, bend, o = {}) {
  const B = skeleton(s), g = body(s, B, o.cell || .0032, o.sleeve), off = B.map(b => b.matrixWorld.clone().invert()); bendTo(B, s, bend); armTo(B, new T.Vector3(...(o.elbow || [0, 0, -.4]))); B[0].updateMatrixWorld(true); const M = B.map((b, i) => b.matrixWorld.clone().multiply(off[i])), P = g.attributes.position, N = g.attributes.normal, I = g.attributes.skinIndex, W = g.attributes.skinWeight, p = new T.Vector3(), n = new T.Vector3(), a = new T.Vector3(), b = new T.Vector3(), t = new T.Vector3();
  for (let i = 0; i < P.count; i++) { p.fromBufferAttribute(P, i); n.fromBufferAttribute(N, i); a.set(0, 0, 0); b.set(0, 0, 0); for (let k = 0; k < 4; k++) { const w = W.getComponent(i, k); if (!w) continue; const m = M[I.getComponent(i, k)]; a.addScaledVector(t.copy(p).applyMatrix4(m), w); b.addScaledVector(t.copy(n).transformDirection(m), w); } P.setXYZ(i, a.x, a.y, a.z); b.normalize(); N.setXYZ(i, b.x, b.y, b.z); }
  g.deleteAttribute('skinIndex'); g.deleteAttribute('skinWeight'); const tip = (i, l) => new T.Vector3(0, -.006, l).applyMatrix4(B[i].matrixWorld); if (o.tip === 'index') g.translate(...tip(3, SEG[2] * .95).negate()); if (o.tip === 'pinch') g.translate(...tip(3, SEG[2] * .85).add(tip(15, THUMB[2] * .8)).multiplyScalar(-.5)); return g;
}
export const POSE = { point: [.12, .1, .06, 1.0, 1.25, .8, 1.1, 1.3, .85, 1.15, 1.3, .85, .75, .5, .4, .02], pinch: [.75, .75, .35, .7, .7, .4, .6, .65, .4, .5, .6, .4, .62, .28, .22, .05], relax: [.3, .35, .25, .38, .42, .3, .45, .5, .35, .5, .55, .4, .3, .25, .2, .04], open: [.08, .12, .1, .05, .12, .1, .08, .14, .1, .14, .18, .12, .08, .1, .1, .16], grip: [1.05, 1.2, .7, 1.1, 1.25, .75, 1.15, 1.25, .75, 1.2, 1.25, .75, .85, .55, .5, .02], fist: [1.4, 1.5, .95, 1.42, 1.5, .95, 1.45, 1.5, .95, 1.45, 1.5, .95, 1, .75, .65, .01] };
// how far each joint bends to wrap something of radius r (big radius: flat hand)
export function wrap(r, out = new Float32Array(16), tight = 1) { const R = Math.max(.012, r) + .0115; for (let f = 0; f < 4; f++) for (let j = 0; j < 3; j++) out[f * 3 + j] = Math.min(1.5, SEG[j] / R * (j ? 1.05 : .95) * tight + (r > .2 ? .06 : 0)); const c = clamp(1.25 - r * 7, .05, 1); out[12] = c * .95; out[13] = c * .55; out[14] = c * .5; out[15] = r > .05 ? .13 : .02; return out; }
