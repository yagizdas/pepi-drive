// A car torn into pieces: its own drawing, cut by slanting planes. Every cut through a closed sheet or slab is filled again, so nothing is hollow.
//   chunks(body, paint) → [{ name, mesh(), at: [x, y, z] middle in the car, hull: [[x, y, z]…], size: [x, y, z] }]     made once per body, kept
// The Foreman comes apart along its slabs ('piece:…'), and those break again. Any other car is cut across, and its roof off its floor.
import * as T from 'three';
import { clamp, hash, group } from '../lib.js';
import { carArt } from './cars.js';
import { CARS } from '../cardata.js';

const NAMES = ['position', 'normal', 'color'], ink = new T.Color(), SOOT = new T.Color('#241d19');
/* triangles as plain numbers: 9 to a corner (place, which way it looks, colour). Keeps what lies in front of the plane n·p = d and closes the holes */
function cut(tri, n, d, keepBelow, out) {
  const s = keepBelow ? -1 : 1, ends = []; for (let i = 0; i < tri.length; i += 27) {
    const h = [0, 9, 18].map(o => s * (tri[i + o] * n.x + tri[i + o + 1] * n.y + tri[i + o + 2] * n.z - d)); if (h[0] >= 0 && h[1] >= 0 && h[2] >= 0) { for (let j = 0; j < 27; j++) out.push(tri[i + j]); continue; } if (h[0] < 0 && h[1] < 0 && h[2] < 0) continue;
    const poly = [], seam = []; for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, A = i + a * 9, B = i + b * 9; if (h[a] >= 0) poly.push(tri.slice(A, A + 9)); if (h[a] >= 0 !== h[b] >= 0) { const k = h[a] / (h[a] - h[b]), c = new Array(9); for (let j = 0; j < 9; j++) c[j] = tri[A + j] + (tri[B + j] - tri[A + j]) * k; poly.push(c); seam.push(c); } }
    for (let j = 2; j < poly.length; j++) out.push(...poly[0], ...poly[j - 1], ...poly[j]); if (seam.length === 2) ends.push(seam);
  }
  // the edges of the cut, joined to rings. Everything here is built of boxes, pipes and sheets, so a ring is nearly round: filled from its middle
  const key = p => Math.round(p[0] * 2000) + ',' + Math.round(p[1] * 2000) + ',' + Math.round(p[2] * 2000), at = new Map(); for (const e of ends) for (const k of [0, 1]) { const q = key(e[k]); (at.get(q) || at.set(q, []).get(q)).push(e); } const used = new Set(), N = [-s * n.x, -s * n.y, -s * n.z];
  for (const e0 of ends) {
    if (used.has(e0)) continue; const ring = [e0[0], e0[1]]; used.add(e0); let end = key(e0[1]), closed = false; const start = key(e0[0]); while (ring.length < 90) { if (end === start) { closed = true; break; } const e = at.get(end)?.find(x => !used.has(x)); if (!e) break; used.add(e); const o = key(e[0]) === end ? e[1] : e[0]; ring.push(o); end = key(o); } if (!closed || ring.length < 4) continue;
    const m = new Array(9).fill(0); for (const p of ring) for (let j = 0; j < 9; j++) m[j] += p[j] / ring.length; const c = p => [p[0], p[1], p[2], ...N, p[6] * .8, p[7] * .8, p[8] * .8]; for (let i = 1; i < ring.length; i++) { const A = ring[i - 1], B = ring[i], x = (A[1] - m[1]) * (B[2] - m[2]) - (A[2] - m[2]) * (B[1] - m[1]), y = (A[2] - m[2]) * (B[0] - m[0]) - (A[0] - m[0]) * (B[2] - m[2]), z = (A[0] - m[0]) * (B[1] - m[1]) - (A[1] - m[1]) * (B[0] - m[0]); out.push(...c(m), ...(x * N[0] + y * N[1] + z * N[2] > 0 ? [...c(A), ...c(B)] : [...c(B), ...c(A)])); }
  }
  return out;
}
/* everything one can see of o, by surface: Map(material → numbers) */
function flat(o, root, paint, black) {
  root.updateMatrixWorld(true); const by = new Map(), back = root.matrixWorld.clone().invert(), M = new T.Matrix4(), I = new T.Matrix4(), N = new T.Matrix3(), p = new T.Vector3(), q = new T.Vector3(); ink.set(paint);
  const walk = m => { if (!m.visible || m.name === 'keep' || m.name === 'steer') return; m.children.forEach(walk); if (!m.isMesh || !m.geometry?.attributes.normal || !m.material || Array.isArray(m.material) || m.material.transparent || m.material.visible === false) return;
    const g = m.geometry, A = NAMES.map(k => g.attributes[k]), ix = g.index, len = ix ? ix.count : A[0].count, list = by.get(m.material) || by.set(m.material, []).get(m.material), own = m.userData.paint ? ink : null;
    for (let c = 0; c < (m.isInstancedMesh ? m.count : 1); c++) { M.multiplyMatrices(back, m.matrixWorld); if (m.isInstancedMesh) { m.getMatrixAt(c, I); M.multiply(I); } N.getNormalMatrix(M); const flip = M.determinant() < 0; for (let i = 0; i < len; i++) { const j0 = flip ? i - i % 3 + [0, 2, 1][i % 3] : i, j = ix ? ix.getX(j0) : j0; p.fromBufferAttribute(A[0], j).applyMatrix4(M); q.fromBufferAttribute(A[1], j).applyMatrix3(N).normalize(); let r = A[2] ? A[2].getX(j) : 1, h = A[2] ? A[2].getY(j) : 1, b = A[2] ? A[2].getZ(j) : 1; if (own) { r *= own.r; h *= own.g; b *= own.b; } if (black) { const k = clamp(.12 + .85 * hash(Math.round(p.x * 1.6), Math.round(p.y * 2) + Math.round(p.z * 1.4) * 7, 5) ** 1.6); r += (SOOT.r - r) * k; h += (SOOT.g - h) * k; b += (SOOT.b - b) * k; } list.push(p.x, p.y, p.z, q.x, q.y, q.z, r, h, b); } }
  }; walk(o); return by;
}
const DIR = []; for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++) for (let z = -1; z < 2; z++) if (x || y || z) DIR.push([x, y, z]);
const boxOf = by => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const l of by.values()) for (let i = 0; i < l.length; i += 9) for (let k = 0; k < 3; k++) { if (l[i + k] < lo[k]) lo[k] = l[i + k]; if (l[i + k] > hi[k]) hi[k] = l[i + k]; } return [lo, hi]; };
function finish(name, by, plain) {
  const [lo, hi] = boxOf(by), at = lo.map((v, i) => (v + hi[i]) / 2), size = lo.map((v, i) => hi[i] - v); if (!(size[0] > 0) || Math.max(...size) < .12) return null; const best = DIR.map(() => [-1e9, null]), parts = [];
  for (const [mat, l] of by) { if (!l.length) continue; const n = l.length / 9, A = [0, 1, 2].map(() => new Float32Array(n * 3)); for (let i = 0; i < n; i++) { for (let k = 0; k < 9; k++) A[k / 3 | 0][i * 3 + k % 3] = l[i * 9 + k] - (k < 3 ? at[k] : 0); const x = A[0][i * 3], y = A[0][i * 3 + 1], z = A[0][i * 3 + 2]; DIR.forEach((d, j) => { const v = x * d[0] + y * d[1] + z * d[2]; if (v > best[j][0]) best[j] = [v, [x, y, z]]; }); }
    const g = new T.BufferGeometry(); NAMES.forEach((k, i) => g.setAttribute(k, new T.BufferAttribute(A[i], 3))); parts.push([g, plain.get(mat) || mat]); }
  if (!parts.length) return null; const hull = [...new Set(best.map(b => b[1]))]; return { name, at, size, hull, mesh: () => group(...parts.map(([g, m]) => { const o = new T.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; })) };
}
function split(by, axis, n, seed, lean) {                               // into n along an axis, the planes a little askew
  if (n < 2) return [by]; const [lo, hi] = boxOf(by), out = []; let rest = by; for (let i = 1; i < n; i++) { const t = lo[axis] + (hi[axis] - lo[axis]) * (i + (hash(seed, i, 1) - .5) * .4) / n, N = new T.Vector3().setComponent(axis, 1).add(new T.Vector3((hash(seed, i, 2) - .5) * lean, (hash(seed, i, 3) - .5) * lean, (hash(seed, i, 4) - .5) * lean)).normalize(), c = lo.map((v, k) => k === axis ? t : (v + hi[k]) / 2), d = N.x * c[0] + N.y * c[1] + N.z * c[2], a = new Map(), b = new Map(); for (const [m, l] of rest) { a.set(m, cut(l, N, d, true, [])); b.set(m, cut(l, N, d, false, [])); } out.push(a); rest = b; } out.push(rest); return out;
}
const cache = new Map();
export function chunks(body, paint = CARS[body].paint) {
  const key = CARS[body].escape ? body : body + paint; if (cache.has(key)) return cache.get(key); if (cache.size > 5) cache.delete(cache.keys().next().value); const c = CARS[body], root = carArt[body]({ id: body, state: { body, paint } }), plain = new Map(), out = []; let s = 7;
  const both = by => { for (const m of by.keys()) if (!plain.has(m)) { const k = m.clone(); k.onBeforeCompile = m.onBeforeCompile; k.customProgramCacheKey = m.customProgramCacheKey; k.color?.set('#fff'); k.side = T.DoubleSide; plain.set(m, k); } };
  const crumble = (name, by, axes) => { let l = [by]; for (const [a, n, lean] of axes) l = l.flatMap(x => split(x, a, n, ++s, lean)); for (const x of l) { const f = finish(name, x, plain); if (f) out.push(f); } };
  if (c.escape) for (const o of root.children) { if (!o.name.startsWith('piece:')) continue; const by = flat(o, root, paint, false); both(by); const [lo, hi] = boxOf(by), z = lo.map((v, i) => hi[i] - v), axes = [0, 1, 2].filter(i => z[i] > 1.15).sort((a, b) => z[b] - z[a]).slice(0, 2).map((i, j) => [i, clamp(Math.round(z[i] / (j ? 1.3 : 1.15)), j ? 1 : 2, 3), .5]); crumble(o.name.slice(6), by, axes); }
  else { const by = flat(root, root, paint, true); both(by); crumble('body', by, [[2, clamp(Math.round(c.L / 1.35), 2, 5), .45], [1, 2, .35], ...(c.W > 1.9 ? [[0, 2, .5]] : [])]); }
  cache.set(key, out); return out;
}
