// Takes the triangles out of a car that nobody would miss. run.mjs calls it for every car car.py has written; by hand: node tools/forge/lighter.mjs <in.json> <out.json> <car> [strength]
//   1. what no eye can ever reach goes: backs against the shell, the inside of closed hollows
//   2. every triangle learns from how near it can be looked at: from outside, from the seats, through open doors, under open lids, or only on a part that lies about. So errors are counted in pixels of a 1080 high picture, not in millimetres
//   3. corners are pulled into a neighbour, cheapest first, as long as nothing that was there before has moved, turned or changed colour by more than that place allows. The original is kept as samples, so errors never add up unseen
// Corners only ever move onto other corners: colours, normals and prints stay those that were baked. Names and order of the meshes stay. Panes are left alone.
import { readFileSync, writeFileSync, renameSync } from 'fs'; import { inflateRawSync, deflateRawSync } from 'zlib'; import { pathToFileURL } from 'url'; import { CARS } from '../../src/cardata.js';
export const LEAVE = new Set(['rocket', 'longhaul', 'tagalong', 'sixteen', 'gulper']);      // these keep every corner they were given
const AIM = 62000, STEPS = [1.2, 1.7, 2.3, 3, 3.8], BRIGHT = 2.2, SHADE = 2.4;                     // it stops at the first strength that brings a car (with two of every seat, as they are drawn) under AIM. 1: half a pixel, 3 to 9 degrees. Whatever mirrors the sky (paint, chrome, glass) shows it first and never gets more than BRIGHT; colours and shade never more than SHADE
const PX = 703;                                                         // pixels a radian: 1080 lines, 75 degrees
const TURN = { paint: 3, chrome: 6, metal: 6, glass: 4, wood: 6, plastic: 7, glow: 30, leather: 7, cloth: 8, plaid: 8, cord: 8, carpet: 10, matte: 8, part: 9, rubber: 9 };      // degrees a surface may seem to turn
const { hypot, sqrt, min, max, abs, PI, cos, sin, acos, floor, ceil, round } = Math, clamp = (x, a, b) => x < a ? a : x > b ? b : x;

// ------------------------------------------------------------------ reading and writing, the same columns as write() in car.py
function read(m) {
  const raw = inflateRawSync(Buffer.from(m.d, 'base64')), n = m.v, A = Array.from({ length: m.u ? 11 : 9 }, () => new Int32Array(n)), I = new Uint32Array(m.i); let o = 0;
  A.forEach((c, k) => { const two = k < 3 || k > 8; let v = 0; for (let i = 0; i < n; i++) { const z = two ? raw[o + i] | raw[o + n + i] << 8 : raw[o + i]; v += z >>> 1 ^ -(z & 1); c[i] = v; } o += two ? n * 2 : n; });
  let top = 0; for (let i = 0; i < m.i; i++) { const v = top - (raw[o + i] | raw[o + m.i + i] << 8); I[i] = v; if (v >= top) top = v + 1; } return { A, I };
}
function pack(m, A, I) {                                                // corners in the order they are first used, equal ones once
  const K = A.length, seen = new Map(), rows = [], J = []; for (const i of I) { let k = ''; for (let c = 0; c < K; c++) k += A[c][i] + ','; let r = seen.get(k); if (r === undefined) { seen.set(k, r = rows.length); rows.push(i); } J.push(r); }
  const n = rows.length, out = []; for (let c = 0; c < K; c++) { const two = c < 3 || c > 8, b = Buffer.alloc(two ? n * 2 : n); let p = 0; for (let i = 0; i < n; i++) { const v = A[c][rows[i]], d = v - p, z = d << 1 ^ d >> 31; p = v; b[i] = z & 255; if (two) b[n + i] = z >> 8 & 255; } out.push(b); }
  const b = Buffer.alloc(J.length * 2); let top = 0; J.forEach((v, i) => { const d = top - v; b[i] = d & 255; b[J.length + i] = d >> 8 & 255; if (v >= top) top = v + 1; }); out.push(b); return { ...m, v: n, i: J.length, d: deflateRawSync(Buffer.concat(out), { level: 9 }).toString('base64') };
}

// ------------------------------------------------------------------ a tree of boxes round triangles. T: nine numbers each
class Tree {
  constructor(T, own) {
    const n = T.length / 9; this.own = own; const id = new Uint32Array(n).map((_, i) => i), C = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) C[i * 3 + k] = (T[i * 9 + k] + T[i * 9 + 3 + k] + T[i * 9 + 6 + k]) / 3;
    const B = [], L = []; const make = (a, b) => {
      const me = B.length / 6, lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9], cl = [9e9, 9e9, 9e9], ch = [-9e9, -9e9, -9e9]; for (let i = a; i < b; i++) for (let k = 0; k < 3; k++) { const t = id[i] * 9 + k; for (let j = 0; j < 9; j += 3) { const v = T[t + j]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } const c = C[id[i] * 3 + k]; if (c < cl[k]) cl[k] = c; if (c > ch[k]) ch[k] = c; }
      B.push(...lo.map(v => v - 1e-6), ...hi.map(v => v + 1e-6)); L.push(0, 0); const s = ch.map((v, k) => v - cl[k]), ax = s.indexOf(max(...s));
      if (b - a <= 4 || s[ax] < 1e-9) { L[me * 2] = -a - 1; L[me * 2 + 1] = b; return me; }
      let m = a + b >> 1; if (b - a < 24) id.subarray(a, b).sort((p, q) => C[p * 3 + ax] - C[q * 3 + ax]); else { const h = (cl[ax] + ch[ax]) / 2; let i = a, j = b - 1; while (i <= j) { if (C[id[i] * 3 + ax] < h) i++; else { const t = id[i]; id[i] = id[j]; id[j--] = t; } } m = i > a && i < b ? i : m; }
      make(a, m); L[me * 2] = me + 1; L[me * 2 + 1] = make(m, b); return me; };
    if (n) make(0, n); this.n = n; this.B = new Float32Array(B); this.L = new Int32Array(L); this.id = id; this.S = new Int32Array(256); const E = this.E = new Float32Array(n * 12); for (let j = 0; j < n; j++) { const i = id[j] * 9, o = j * 12; for (let k = 0; k < 3; k++) { E[o + k] = T[i + k]; E[o + 3 + k] = T[i + 3 + k] - T[i + k]; E[o + 6 + k] = T[i + 6 + k] - T[i + k]; } const [ax, ay, az, bx, by, bz] = E.subarray(o + 3, o + 9); E[o + 9] = ay * bz - az * by; E[o + 10] = az * bx - ax * bz; E[o + 11] = ax * by - ay * bx; }
  }
  /** the nearest thing along p + t d, 0 < t < far, whichever way it looks: [t, cosine] */
  ray(px, py, pz, dx, dy, dz, far) {
    if (!this.n) return null; const { B, L, S, E } = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let sp = 1, best = null; S[0] = 0;
    while (sp) {
      const q = S[--sp], b = q * 6; let a0 = (B[b] - px) * ix, a1 = (B[b + 3] - px) * ix, lo = a0 < a1 ? a0 : a1, hi = a0 < a1 ? a1 : a0; a0 = (B[b + 1] - py) * iy; a1 = (B[b + 4] - py) * iy; if (a0 > a1) { const t = a0; a0 = a1; a1 = t; } if (a0 > lo) lo = a0; if (a1 < hi) hi = a1; a0 = (B[b + 2] - pz) * iz; a1 = (B[b + 5] - pz) * iz; if (a0 > a1) { const t = a0; a0 = a1; a1 = t; } if (a0 > lo) lo = a0; if (a1 < hi) hi = a1;
      if (hi < 0 || lo > hi || lo > far) continue; const l = L[q * 2]; if (l >= 0) { S[sp++] = l; S[sp++] = L[q * 2 + 1]; continue; }
      for (let j = -l - 1; j < L[q * 2 + 1]; j++) {
        const o = j * 12, nx = E[o + 9], ny = E[o + 10], nz = E[o + 11], de = -(dx * nx + dy * ny + dz * nz); if (abs(de) < 1e-14) continue; const f = 1 / de, x = px - E[o], y = py - E[o + 1], z = pz - E[o + 2], t = (x * nx + y * ny + z * nz) * f; if (t <= 0 || t >= far) continue;
        const cx = y * dz - z * dy, cy = z * dx - x * dz, cz = x * dy - y * dx, u = (E[o + 6] * cx + E[o + 7] * cy + E[o + 8] * cz) * f; if (u < 0 || u > 1) continue; const v = -(E[o + 3] * cx + E[o + 4] * cy + E[o + 5] * cz) * f; if (v < 0 || u + v > 1) continue; far = t; best = [t, -de / hypot(nx, ny, nz)];
      }
    } return best;
  }
  /** from the point p on a surface to an eye, d = eye - p: does something stand between that shows the eye its front? */
  veiled(px, py, pz, dx, dy, dz) {
    if (!this.n) return false; const { B, L, S, E } = this, ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12); let sp = 1; S[0] = 0;
    const enter = b => { let a = (B[b] - px) * ix, c = (B[b + 3] - px) * ix, lo = a < c ? a : c, hi = a < c ? c : a; a = (B[b + 1] - py) * iy; c = (B[b + 4] - py) * iy; if (a > c) { const t = a; a = c; c = t; } if (a > lo) lo = a; if (c < hi) hi = c; a = (B[b + 2] - pz) * iz; c = (B[b + 5] - pz) * iz; if (a > c) { const t = a; a = c; c = t; } if (a > lo) lo = a; if (c < hi) hi = c; return hi < 0 || lo > hi || lo > 1 ? 9 : lo; };
    while (sp) { const q = S[--sp], l = L[q * 2], r = L[q * 2 + 1]; if (l >= 0) { const a = enter(l * 6), b = enter(r * 6); if (a <= b) { if (b < 9) S[sp++] = r; if (a < 9) S[sp++] = l; } else { if (a < 9) S[sp++] = l; if (b < 9) S[sp++] = r; } continue; }
      for (let j = -l - 1; j < r; j++) { const o = j * 12, nx = E[o + 9], ny = E[o + 10], nz = E[o + 11], de = dx * nx + dy * ny + dz * nz; if (de <= 1e-14) continue; const f = 1 / de, x = E[o] - px, y = E[o + 1] - py, z = E[o + 2] - pz, t = (x * nx + y * ny + z * nz) * f; if (t <= 0 || t >= 1) continue;
        const cx = y * dz - z * dy, cy = z * dx - x * dz, cz = x * dy - y * dx, u = (E[o + 6] * cx + E[o + 7] * cy + E[o + 8] * cz) * f; if (u < 0 || u > 1) continue; const v = -(E[o + 3] * cx + E[o + 4] * cy + E[o + 5] * cz) * f; if (v < 0 || u + v > 1) continue; return true; }
    } return false;
  }
  /** is anything nearer to p than r? */
  close(px, py, pz, r) {
    if (!this.n) return false; const { B, L, S, E } = this, r2 = r * r; let sp = 1; S[0] = 0;
    while (sp) { const q = S[--sp], b = q * 6, x = max(B[b] - px, 0, px - B[b + 3]), y = max(B[b + 1] - py, 0, py - B[b + 4]), z = max(B[b + 2] - pz, 0, pz - B[b + 5]); if (x * x + y * y + z * z > r2) continue; const l = L[q * 2]; if (l >= 0) { S[sp++] = l; S[sp++] = L[q * 2 + 1]; continue; } for (let j = -l - 1; j < L[q * 2 + 1]; j++) { const o = j * 12; if (touch(px, py, pz, E[o], E[o + 1], E[o + 2], E[o + 3], E[o + 4], E[o + 5], E[o + 6], E[o + 7], E[o + 8]) < r2) return true; } } return false;
  }
}
let U = 0, V = 0;                                                       // where on the triangle touch() came out
/** squared distance from p to the triangle a, a + b, a + c */
function touch(px, py, pz, ax, ay, az, bx, by, bz, cx, cy, cz) {
  const x = px - ax, y = py - ay, z = pz - az, bb = bx * bx + by * by + bz * bz, bc = bx * cx + by * cy + bz * cz, cc = cx * cx + cy * cy + cz * cz, pb = x * bx + y * by + z * bz, pc = x * cx + y * cy + z * cz, d = bb * cc - bc * bc; let u = 0, v = 0;
  if (d > 1e-20 && (u = (cc * pb - bc * pc) / d, v = (bb * pc - bc * pb) / d, u >= 0 && v >= 0 && u + v <= 1)); else {
    let e = 9e9; const on = (s, t) => { const X = x - s * bx - t * cx, Y = y - s * by - t * cy, Z = z - s * bz - t * cz, q = X * X + Y * Y + Z * Z; if (q < e) { e = q; u = s; v = t; } }; on(bb ? clamp(pb / bb, 0, 1) : 0, 0); on(0, cc ? clamp(pc / cc, 0, 1) : 0); const ex = cx - bx, ey = cy - by, ez = cz - bz, ee = ex * ex + ey * ey + ez * ez, t = ee ? clamp(((x - bx) * ex + (y - by) * ey + (z - bz) * ez) / ee, 0, 1) : 0; on(1 - t, t);
  }
  U = u; V = v; const X = x - u * bx - v * cx, Y = y - u * by - v * cy, Z = z - u * bz - v * cz; return X * X + Y * Y + Z * Z;
}

const mirrored = T => { const o = new Float32Array(T.length); for (let i = 0; i < T.length; i += 9) for (let k = 0; k < 3; k++) { const s = k * 3, d = (k ? 3 - k : 0) * 3; o[i + d] = -T[i + s]; o[i + d + 1] = T[i + s + 1]; o[i + d + 2] = T[i + s + 2]; } return o; }, moved = (T, d) => T.map((v, i) => v + d[i % 3]);
const join = l => { const o = new Float32Array(l.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of l) { o.set(x, i); i += x.length; } return o; };
const boxOf = T => { const lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; for (let i = 0; i < T.length; i++) { const k = i % 3; if (T[i] < lo[k]) lo[k] = T[i]; if (T[i] > hi[k]) hi[k] = T[i]; } return [lo, hi]; };
let seed = 5; const rnd = () => { seed = seed * 1664525 + 1013904223 >>> 0; return seed / 4294967296; };
const LIDS = /^(door|hood|trunk)/, solid = m => m.k !== 'glass' && m.k !== 'glow' && m.n !== 'cover';

// ------------------------------------------------------------------ which triangles nobody can see: unseen() of make/oldies.py, for every car. tris: [{ T, mesh }], eye: radius of a ball that has to fit
function hidden(all, list, known, eye = .055, h = .04, far = 1.3) {
  const tree = new Tree(all), [lo, hi] = boxOf(all), l = lo.map(v => v - .22), dim = hi.map((v, k) => ceil((v + .22 - l[k]) / h) + 1), [X, Y, Z] = dim, at = (x, y, z) => (x * Y + y) * Z + z, air = new Uint8Array(X * Y * Z), todo = [];
  const enter = (x, y, z) => { if (x < 0 || y < 0 || z < 0 || x >= X || y >= Y || z >= Z) return; const i = at(x, y, z); if (air[i]) return; if (tree.close(l[0] + x * h, l[1] + y * h, l[2] + z * h, eye)) { air[i] = 2; return; } air[i] = 1; todo.push(x, y, z); };
  for (let y = 0; y < Y; y++) for (let z = 0; z < Z; z++) { enter(0, y, z); enter(X - 1, y, z); } for (let x = 0; x < X; x++) for (let y = 0; y < Y; y++) { enter(x, y, 0); enter(x, y, Z - 1); } for (let x = 0; x < X; x++) for (let z = 0; z < Z; z++) enter(x, Y - 1, z);
  while (todo.length) { const z = todo.pop(), y = todo.pop(), x = todo.pop(); enter(x + 1, y, z); enter(x - 1, y, z); enter(x, y + 1, z); enter(x, y - 1, z); enter(x, y, z + 1); enter(x, y, z - 1); }
  const W = [[1 / 3, 1 / 3], [.9, .05], [.05, .9], [.05, .05], [.48, .48], [.04, .48], [.48, .04]];
  return list.map((T, m) => { const n = T.length / 9, gone = new Uint8Array(n); for (let i = 0; i < n; i++) { if (known[m][i]) continue; const o = i * 9, e = [0, 1, 2].map(k => T[o + 3 + k] - T[o + k]), f = [0, 1, 2].map(k => T[o + 6 + k] - T[o + k]); let N = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; const L = hypot(...N); if (L < 1e-9) { gone[i] = 1; continue; } N = N.map(v => v / L); let ok = false;
    // big ones get more looks, and at any place of theirs: some are seen only through a gap
    const tries = min(1000 + L / 2 * 60000, 12000); for (let r = 0; r < tries && !ok; r++) { let w = W[r < 60 ? 0 : r % 7]; if (r > 200) { const u = sqrt(rnd()), v = rnd(); w = [u * (1 - v) * .98 + .006, u * v * .98 + .006]; } const p = [0, 1, 2].map(k => T[o + k] + e[k] * w[0] + f[k] * w[1] + N[k] * .0012); let y = rnd() * 2 - 1, a = rnd() * 2 * PI, s = sqrt(1 - y * y), d = [s * cos(a), y, s * sin(a)]; if (d[0] * N[0] + d[1] * N[1] + d[2] * N[2] < 0) d = d.map(v => -v);
      for (let t = .032; t < far; t += .032) { const x = round((p[0] + d[0] * t - l[0]) / h), y = round((p[1] + d[1] * t - l[1]) / h), z = round((p[2] + d[2] * t - l[2]) / h), out = x < 0 || y < 0 || z < 0 || x >= X || y >= Y || z >= Z; if (!out && air[at(x, y, z)] !== 1) continue; const q = p.map((v, k) => v + d[k] * t); ok = !tree.veiled(p[0], p[1], p[2], d[0] * t, d[1] * t, d[2] * t); break; } }
    if (!ok) gone[i] = 1; } return gone; });
}

// ------------------------------------------------------------------ from how near can one look at it? metres for every triangle
function nearness(T, scenes) {
  const n = T.length / 9, R = new Float32Array(n).fill(9), known = new Uint8Array(n), E = scenes.flatMap(s => s.eyes.map(e => ({ x: e[0], y: e[1], z: e[2], k: s.k || 1, tree: s.tree }))), D = new Float32Array(E.length), p = new Float64Array(12);
  for (let i = 0; i < n; i++) {
    const o = i * 9, ax = T[o], ay = T[o + 1], az = T[o + 2], ex = T[o + 3] - ax, ey = T[o + 4] - ay, ez = T[o + 5] - az, fx = T[o + 6] - ax, fy = T[o + 7] - ay, fz = T[o + 8] - az; let nx = ey * fz - ez * fy, ny = ez * fx - ex * fz, nz = ex * fy - ey * fx; const l = sqrt(nx * nx + ny * ny + nz * nz) || 1; nx /= l; ny /= l; nz /= l;
    for (let j = 0; j < 4; j++) { const u = j === 0 ? .333 : j === 1 ? .9 : .05, v = j === 0 ? .333 : j === 2 ? .9 : .05; p[j * 3] = ax + ex * u + fx * v + nx * .0006; p[j * 3 + 1] = ay + ey * u + fy * v + ny * .0006; p[j * 3 + 2] = az + ez * u + fz * v + nz * .0006; }
    const todo = []; for (let j = 0; j < E.length; j++) { const e = E[j], x = e.x - p[0], y = e.y - p[1], z = e.z - p[2]; if (x * nx + y * ny + z * nz <= 0) continue; const d = max(.35, sqrt(x * x + y * y + z * z)) * e.k; if (d < 9) { D[j] = d; todo.push(j); } } todo.sort((a, b) => D[a] - D[b]);
    let left = 40; look: for (const j of todo) { const e = E[j], many = left-- > 0 ? 12 : 3; for (let m = 0; m < many; m += 3) if (!e.tree.veiled(p[m], p[m + 1], p[m + 2], e.x - p[m], e.y - p[m + 1], e.z - p[m + 2])) { R[i] = D[j]; known[i] = 1; break look; } }
  } return [R, known];
}

// ------------------------------------------------------------------ one mesh
function thin(g, kind, near, gap, shared, q, k0) {
  const { A, I } = g, K = A.length, nv = A[0].length, uv = K > 9, base = TURN[kind] ?? 7, pid = new Uint32Array(nv), byP = new Map(), P = []; for (let i = 0; i < nv; i++) { const k = A[0][i] + ',' + A[1][i] + ',' + A[2][i]; let p = byP.get(k); if (p === undefined) { byP.set(k, p = P.length / 3); P.push(A[0][i] * q, A[1][i] * q, A[2][i] * q); } pid[i] = p; }
  const np = P.length / 3, WP = Array.from(pid), WA = Array.from({ length: nv }, (_, i) => i), nt = I.length / 3, C = Array.from(I), alive = new Uint8Array(nt).fill(1), own = Array.from({ length: np }, () => []), att = Array.from({ length: nt }, () => []); let left = nt;      // C: the corners of every triangle; WP, WA: place and look of a corner
  const X = new Float32Array(nv * 8); for (let i = 0; i < nv; i++) { const l = hypot(A[3][i], A[4][i], A[5][i]) || 1; for (let k = 0; k < 3; k++) { X[i * 8 + k] = A[3 + k][i] / l; X[i * 8 + 3 + k] = A[6 + k][i] / 127; } if (uv) { X[i * 8 + 6] = A[9][i] / 1023; X[i * 8 + 7] = A[10][i] / 1023; } }
  for (let t = 0; t < nt; t++) { const [a, b, c] = [0, 1, 2].map(k => WP[C[t * 3 + k]]); if (a === b || b === c || a === c) { alive[t] = 0; left--; continue; } own[a].push(t); own[b].push(t); own[c].push(t); }
  // the original, as samples: place, normal, colour, what it may stray
  const S = [], add = (t, w, tp, tn, tc) => { const o = [0, 1, 2].map(k => C[t * 3 + k]), s = []; for (let k = 0; k < 3; k++) s.push(w[0] * P[WP[o[0]] * 3 + k] + w[1] * P[WP[o[1]] * 3 + k] + w[2] * P[WP[o[2]] * 3 + k]); for (let k = 0; k < 8; k++) s.push(w[0] * X[o[0] * 8 + k] + w[1] * X[o[1] * 8 + k] + w[2] * X[o[2] * 8 + k]); const l = hypot(s[3], s[4], s[5]) || 1; s[3] /= l; s[4] /= l; s[5] /= l; s.push(tp, tn, tc); att[t].push(S.length / 14); S.push(...s); };
  const slack = new Float32Array(np).fill(9), sheetish = kind === 'paint', maxEdge = new Float32Array(np), G = []; const len = (a, b) => hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]), px = new Float32Array(nt);
  for (let t = 0; t < nt; t++) if (alive[t]) {
    const [a, b, c] = [0, 1, 2].map(k => WP[C[t * 3 + k]]), l = max(len(a, b), len(b, c), len(c, a)), n = normal(a, b, c), h = n[3] / l, d = near[t], one = d / PX, hp = h / one, w = clamp((hp - .7) / 2.5, .1, 1), far = clamp(d / 1.1, .8, 3), k = (/paint|chrome|metal|glass/.test(kind) && hp > 2 ? min(k0, BRIGHT) : k0) * (sheetish ? .75 : 1), tp = max(.00012, min(one * .5 * k, gap[t] * .35)), tn = min(1.4, base * PI / 180 * far * k / w), tc = .035 * far * min(k, SHADE) / w; px[t] = hp;
    for (const p of [a, b, c]) { slack[p] = min(slack[p], tp); maxEdge[p] = max(maxEdge[p], l); } add(t, [1 / 3, 1 / 3, 1 / 3], tp, tn, tc); for (const w of [[.8, .1, .1], [.1, .8, .1], [.1, .1, .8]]) add(t, w, tp, tn, tc);
  }
  function normal(a, b, c) { const x = P[b * 3] - P[a * 3], y = P[b * 3 + 1] - P[a * 3 + 1], z = P[b * 3 + 2] - P[a * 3 + 2], u = P[c * 3] - P[a * 3], v = P[c * 3 + 1] - P[a * 3 + 1], w = P[c * 3 + 2] - P[a * 3 + 2], i = y * w - z * v, j = z * u - x * w, k = x * v - y * u, l = hypot(i, j, k) || 1e-20; return [i / l, j / l, k / l, l]; }
  // borders, corners that may not move
  const lock = new Uint8Array(np), ek = (a, b) => a < b ? a * np + b : b * np + a, edges = new Map(), chain = new Map(); for (let t = 0; t < nt; t++) if (alive[t]) for (let k = 0; k < 3; k++) { const e = ek(WP[C[t * 3 + k]], WP[C[t * 3 + (k + 1) % 3]]); edges.set(e, (edges.get(e) || 0) + 1); }
  const rim = new Uint8Array(np); for (const [e, n] of edges) if (n !== 2) { const a = floor(e / np), b = e % np; if (n > 2) lock[a] = lock[b] = 1; else { rim[a]++; rim[b]++; } }
  for (const [k, p] of byP) if (shared.get(k) > 1) lock[p] = 1; for (let k = 0; k < 3; k++) for (const s of [1, -1]) { let b = 0; for (let i = 1; i < np; i++) if (P[i * 3 + k] * s > P[b * 3 + k] * s) b = i; lock[b] = 1; }
  for (let i = 0; i < np; i++) if (rim[i] && rim[i] !== 2) lock[i] = 1;
  const around = a => { const s = new Set(); for (const t of own[a]) for (let k = 0; k < 3; k++) s.add(WP[C[t * 3 + k]]); s.delete(a); return s; };
  const NC = new Float64Array(3 * 36 * 3); let last = null;
  /** what it costs to pull a into b, 9 if it may not be. keep: every corner keeps its own look (a small bevel becomes an edge) */
  function cost(a, b, keep, full) {
    const Ta = own[a], gone = [], stay = []; for (const t of Ta) (WP[C[t * 3]] === b || WP[C[t * 3 + 1]] === b || WP[C[t * 3 + 2]] === b ? gone : stay).push(t); if (!gone.length || gone.length > 2 || !stay.length || stay.length > 34) return 9;
    if (rim[a] ? gone.length !== 1 : gone.length !== 2) return 9; const nb = around(b); let both = 0; for (const v of around(a)) if (nb.has(v)) both++; if (both !== gone.length) return 9;
    let c0 = -1, pts = null; if (rim[a]) { for (const v of around(a)) if (v !== b && Ta.filter(t => [0, 1, 2].some(k => WP[C[t * 3 + k]] === v)).length === 1) c0 = v; if (c0 < 0) return 9; pts = [a, ...(chain.get(ek(a, b)) || []), ...(chain.get(ek(a, c0)) || [])]; const x = P[c0 * 3] - P[b * 3], y = P[c0 * 3 + 1] - P[b * 3 + 1], z = P[c0 * 3 + 2] - P[b * 3 + 2], l = x * x + y * y + z * z; for (const p of pts) { const u = P[p * 3] - P[b * 3], v = P[p * 3 + 1] - P[b * 3 + 1], w = P[p * 3 + 2] - P[b * 3 + 2], s = l ? clamp((u * x + v * y + w * z) / l, 0, 1) : 0; if (hypot(u - s * x, v - s * y, w - s * z) > slack[p] * .6) return 9; } }
    const map = new Map(); if (!keep) for (const t of gone) { let wa, wb; for (let k = 0; k < 3; k++) { const w = C[t * 3 + k]; if (WP[w] === a) wa = w; else if (WP[w] === b) wb = w; } if (!map.has(wa)) map.set(wa, wb); }
    // the new triangles. Together they may not be larger than the old ones: a thin rib must not spread into a sheet
    const ns = stay.length, geo = [], cor = []; let long = 0, more = -2e-8; for (const t of gone) more -= normal(WP[C[t * 3]], WP[C[t * 3 + 1]], WP[C[t * 3 + 2]])[3] * 1.05;
    for (let i = 0; i < ns; i++) { const t = stay[i], w = [C[t * 3], C[t * 3 + 1], C[t * 3 + 2]], o = w.map(v => WP[v]), at = o.indexOf(a), old = normal(o[0], o[1], o[2]), look = w.map(v => WA[v]); o[at] = b; if (map.has(w[at])) look[at] = WA[map.get(w[at])]; const n = normal(o[0], o[1], o[2]); if (n[3] < 1e-9) return 9; more += n[3] - old[3] * 1.05;
      let mx = 0, my = 0, mz = 0; for (const v of look) { mx += X[v * 8]; my += X[v * 8 + 1]; mz += X[v * 8 + 2]; } const ml = hypot(mx, my, mz) || 1; if ((n[0] * mx + n[1] * my + n[2] * mz) / ml < .35 || n[0] * old[0] + n[1] * old[1] + n[2] * old[2] < .3) return 9;
      const e = max(len(o[0], o[1]), len(o[1], o[2]), len(o[2], o[0])); if (sheetish && (e > .19 && e > maxEdge[a] || n[3] / e < .02 * e && n[3] / e < old[3] / max(len(WP[w[0]], WP[w[1]]), len(WP[w[1]], WP[w[2]]), len(WP[w[2]], WP[w[0]])))) return 9; long = max(long, e);
      const j = o[0] * 3, k = o[1] * 3, l = o[2] * 3; geo.push([P[j], P[j + 1], P[j + 2], P[k] - P[j], P[k + 1] - P[j + 1], P[k + 2] - P[j + 2], P[l] - P[j], P[l + 1] - P[j + 1], P[l + 2] - P[j + 2]]); cor.push(look); }
    if (more > 0) return 9;
    // every sample looks for the new triangle that is most like it
    let worst = 0, sum = 0, cnt = 0; const to = full ? [] : null;
    for (const t of Ta) for (const s of att[t]) { const o = s * 14, x = S[o], y = S[o + 1], z = S[o + 2], tp = S[o + 11], tn = S[o + 12], tc = S[o + 13]; let best = 1.0001, bi = -1;
      for (let i = 0; i < ns; i++) { const g = geo[i], d = sqrt(touch(x, y, z, g[0], g[1], g[2], g[3], g[4], g[5], g[6], g[7], g[8])) / tp; if (d >= best) continue; const u = U, v = V, w = 1 - u - v, [A0, B0, C0] = cor[i], a0 = A0 * 8, b0 = B0 * 8, c1 = C0 * 8, i0 = w * X[a0] + u * X[b0] + v * X[c1], i1 = w * X[a0 + 1] + u * X[b0 + 1] + v * X[c1 + 1], i2 = w * X[a0 + 2] + u * X[b0 + 2] + v * X[c1 + 2], il = hypot(i0, i1, i2) || 1, ang = acos(clamp((i0 * S[o + 3] + i1 * S[o + 4] + i2 * S[o + 5]) / il, -1, 1)) / tn; if (ang >= best) continue;
        const col = max(abs(w * X[a0 + 3] + u * X[b0 + 3] + v * X[c1 + 3] - S[o + 6]), abs(w * X[a0 + 4] + u * X[b0 + 4] + v * X[c1 + 4] - S[o + 7]), abs(w * X[a0 + 5] + u * X[b0 + 5] + v * X[c1 + 5] - S[o + 8])) / tc; if (col >= best) continue; let e = max(d, ang, col); if (uv) { e = max(e, max(abs(w * X[a0 + 6] + u * X[b0 + 6] + v * X[c1 + 6] - S[o + 9]), abs(w * X[a0 + 7] + u * X[b0 + 7] + v * X[c1 + 7] - S[o + 10])) / .006); if (e >= best) continue; } best = e; bi = i; }
      if (bi < 0) return 9; if (best > worst) worst = best; sum += best; cnt++; to?.push(s, stay[bi]); }
    if (full) last = { gone, stay, map, to, c0, pts }; return worst * .7 + sum / cnt * .3 + min(.1, long * .1);
  }
  const small = (a, b) => own[a].some(t => px[t] < 1.6 && (WP[C[t * 3]] === b || WP[C[t * 3 + 1]] === b || WP[C[t * 3 + 2]] === b));
  const best = a => { let c = 1, r = null; if (lock[a] || !own[a].length) return null; for (const b of around(a)) { let x = cost(a, b, false); if (x < c) { c = x; r = [x, a, b, false]; } if (small(a, b) && (x = cost(a, b, true) + .12) < c) { c = x; r = [x, a, b, true]; } } return r; };
  const heap = [], up = r => { let i = heap.push(r) - 1; while (i) { const p = i - 1 >> 1; if (heap[p][0] <= r[0]) break; heap[i] = heap[p]; i = p; } heap[i] = r; }, down = () => { const r = heap[0], l = heap.pop(); if (heap.length) { let i = 0; for (;;) { let c = i * 2 + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= l[0]) break; heap[i] = heap[c]; i = c; } heap[i] = l; } return r; };
  const age = new Uint32Array(np); let turns = 0;
  for (let round_ = 0; round_ < 6; round_++) { const before = left; for (let a = 0; a < np; a++) { const r = best(a); if (r) { r.push(age[a]); up(r); } }
    while (heap.length) { const [, a, b, keep, when] = down(); if (!own[a].length) continue; if (when !== age[a]) { const r = best(a); if (r) { r.push(age[a]); up(r); } continue; } if (cost(a, b, keep, true) > 1.2) continue; turns++;
      const { gone, stay, map, to, c0, pts } = last; for (const t of [...gone, ...stay]) att[t] = []; for (let i = 0; i < to.length; i += 2) att[to[i + 1]].push(to[i]);
      if (c0 >= 0) { chain.set(ek(b, c0), pts); } for (const t of gone) { alive[t] = 0; left--; for (let k = 0; k < 3; k++) { const p = WP[C[t * 3 + k]]; own[p] = own[p].filter(x => x !== t); } }
      const mine = new Map(); for (const t of stay) for (let k = 0; k < 3; k++) { const w = C[t * 3 + k]; if (WP[w] !== a) continue; let v = map.get(w); if (v === undefined) { v = mine.get(w); if (v === undefined) { mine.set(w, v = WP.length); WP.push(b); WA.push(WA[w]); } } C[t * 3 + k] = v; }
      own[b].push(...stay); own[a] = []; age[b]++; for (const v of around(b)) age[v]++; }
    if (before - left < before * .004) break; }
  // a new corner: the look of one, the place of another
  const M = Array.from({ length: K }, () => []), J = []; for (let t = 0; t < nt; t++) if (alive[t]) for (let k = 0; k < 3; k++) { const w = C[t * 3 + k], i = J.length; J.push(i); for (let c = 0; c < K; c++) M[c].push(c < 3 ? round(P[WP[w] * 3 + c] / q) : A[c][WA[w]]); }
  return { A: M, I: J };
}

// ------------------------------------------------------------------ one car
/** what a car has to say before anything is touched: how near every triangle can be seen, which never, how close the next sheet lies */
export function study(d, id) {
  const c = CARS[id], S = c?.slots || {}, G = d.m.map(read), q = d.q, parts = [...new Set(d.m.map(m => m.p))], tri = g => { const T = new Float32Array(g.I.length * 3); g.I.forEach((v, i) => { for (let j = 0; j < 3; j++) T[i * 3 + j] = g.A[j][v] * q; }); return T; }, W = G.map(tri); seed = 5;
  const whole = (p, all) => join(d.m.flatMap((m, i) => m.p === p && (all || solid(m)) ? m.h ? [W[i], mirrored(W[i])] : [W[i]] : []));
  // the car put together, shut and with everything open
  const shut = [], open = [], own = new Set(parts); for (const p of parts) { if (p === 'link') continue; const T = whole(p), to = LIDS.test(p) ? [shut] : [shut, open]; for (const l of to) l.push(T); if (/L\d*$/.test(p) && !p.startsWith('seat') && !p.startsWith('piece') && !own.has(p.replace(/L(\d*)$/, 'R$1'))) for (const l of to) l.push(mirrored(T)); if (p === 'seatL' && S.seatL) for (const n in S) if (n.startsWith('seat') && !own.has(n)) for (const l of to) l.push(moved(T, S[n].at.map((v, i) => v - S.seatL.at[i]))); }
  const A = join(shut), B = join(open), [lo, hi] = boxOf(A), tA = new Tree(A), tB = new Tree(B), out = [], in_ = [], at = []; const wide = (hi[0] - lo[0]) / 2, L0 = lo[2], L1 = hi[2];
  for (const y of [.45, 1.05, 1.6, hi[1] + .7]) { for (let z = L0 - .6; z <= L1 + .61; z += (L1 - L0 + 1.2) / 10) for (const s of [1, -1]) out.push([s * (wide + (z < L0 || z > L1 ? .6 : .9)), y, z]); for (const x of [-.75, -.25, .25, .75]) out.push([x * wide, y, L1 + .9], [x * wide, y, L0 - .9]); } for (let z = L0; z <= L1; z += .6) out.push([0, hi[1] + .9, z]);
  for (const s of c?.sit || []) for (const [x, y, z] of [[0, 0, 0], [.14, 0, .05], [-.14, 0, .05], [0, -.06, .22], [0, .05, -.1], [.1, -.18, .12], [-.1, -.18, .12]]) in_.push([s[0] + x, s[1] + y, s[2] + z]);
  for (const dr of c?.doors || []) for (const z of [0, .33, .67, 1].map(t => dr[0] + (dr[1] - dr[0]) * t)) for (const s of [1, -1]) for (const [x, y] of [[.45, 1.55], [.30, 1.15], [.6, .9]]) at.push([s * (wide + x), y, z]);
  for (const n of ['hood', 'trunk']) if (S[n]) { const a = S[n].at, e = S[n].size[2] / 2; for (const x of [-.6, 0, .6]) for (const z of [-e, 0, e]) at.push([x, a[1] + .65, a[2] + z]); for (const s of [1, -1]) at.push([s * (wide + .3), a[1] + .6, a[2]]); }
  const keep = G.map(() => null), near = [], gaps = [], shared = new Map();
  for (const p of parts) {
    const ix = d.m.map((m, i) => m.p === p ? i : -1).filter(i => i >= 0), T = whole(p), tree = new Tree(T), every = new Tree(whole(p, true)), [a, b] = boxOf(T.length ? T : whole(p, true)), mid = a.map((v, k) => (v + b[k]) / 2), alone = []; for (const x of [-1, 0, 1]) for (const y of [-1, 0, 1]) for (const z of [-1, 0, 1]) if (x || y || z) { const l = hypot(x, y, z); alone.push([x, y, z].map((v, k) => mid[k] + v * ((b[k] - a[k]) / 2 + 1 / l))); }
    const scenes = p === 'link' ? [{ tree, eyes: alone }] : [{ tree: tA, eyes: [...out, ...in_] }, ...(LIDS.test(p) ? [] : [{ tree: tB, eyes: at }]), { tree, eyes: alone, k: p === 'shell' ? 2.2 : 2 }];
    if (p.startsWith('turret:')) scenes[0].eyes.push([mid[0], mid[1] + .3, mid[2] - .2]); const known = []; for (const i of ix) { const [r, k] = nearness(W[i], scenes); near[i] = r; known.push(k); }
    const not = hidden(T, ix.map(i => W[i]), known.map((k, j) => solid(d.m[ix[j]]) ? k : k.fill(1))); ix.forEach((i, j) => { keep[i] = not[j]; });
    // how near lies another sheet above or below that looks the same way? A print a millimetre over the paint must stay over it. What looks the other way is never drawn from this side
    for (const i of ix) { const t = W[i], n = t.length / 9, r = gaps[i] = new Float32Array(n).fill(9); for (let j = 0; j < n; j++) { const o = j * 9, e = [0, 1, 2].map(k => t[o + 3 + k] - t[o + k]), f = [0, 1, 2].map(k => t[o + 6 + k] - t[o + k]), N = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = hypot(...N); if (l < 1e-12) continue; for (const [u, v] of [[.333, .333], [.8, .1], [.1, .8], [.1, .1]]) for (const s of [1, -1]) { const [x, y, z] = N.map(v => v / l * s), p = [0, 1, 2].map(k => t[o + k] + e[k] * u + f[k] * v); for (let g = 1e-5, n = 0; g < .005 && n < 6; n++) { const h = every.ray(p[0] + x * g, p[1] + y * g, p[2] + z * g, x, y, z, .005 - g); if (!h) break; g += h[0]; if (h[1] * s > .75) { r[j] = min(r[j], g); break; } g += 1e-5; }} } }
    for (const i of ix) { const s = new Set(); for (let v = 0; v < d.m[i].v; v++) s.add(G[i].A[0][v] + ',' + G[i].A[1][v] + ',' + G[i].A[2][v]); for (const v of s) { const x = p + v; shared.set(x, (shared.get(x) || 0) + 1); } }
  }
  return { near, keep, gaps, shared };
}
export function lighter(d, id, k = 1, { near, keep, gaps, shared } = study(d, id)) {
  const G = d.m.map(read), q = d.q, R = d.m.map((m, i) => {
    const g = G[i], ok = [], N = [], H = []; for (let t = 0; t < g.I.length / 3; t++) if (!keep[i][t]) { ok.push(g.I[t * 3], g.I[t * 3 + 1], g.I[t * 3 + 2]); N.push(near[i][t]); H.push(gaps[i][t]); } if (!ok.length) return { A: g.A, I: Array.from(g.I.slice(0, 3)) };      // a mesh never disappears: the game counts on its name
    if (m.k === 'glass' && (m.u || /window|windscreen|roof/.test(m.n)) || ok.length < 24) return { A: g.A, I: ok };
    const at = new Map(); for (let v = 0; v < m.v; v++) { const x = g.A[0][v] + ',' + g.A[1][v] + ',' + g.A[2][v]; at.set(x, shared.get(m.p + x)); } return thin({ A: g.A, I: ok }, m.k, N, H, at, q, k);
  });
  return { ...d, light: 1, m: d.m.map((m, i) => pack(m, R[i].A, R[i].I)) };
}
/** triangles as they are drawn: a part of the left side is there twice */
const drawn = d => d.m.reduce((n, m) => n + m.i / 3 * (/L$/.test(m.p) && !d.m.some(q => q.p === m.p.replace(/L$/, 'R')) ? 2 : 1), 0);
export function lighten(from, to, id, k) {
  const s = readFileSync(from, 'utf8'), d = JSON.parse(s); if (LEAVE.has(id) || d.light || !CARS[id]) return false; const t0 = Date.now(), S = study(d, id); let r, at;
  for (at of k ? [k] : STEPS) { r = lighter(d, id, at, S); if (drawn(r) <= AIM) break; } const t = JSON.stringify(r), nobody = S.keep.reduce((n, l, i) => n + l.reduce((a, b) => a + b, 0) * (d.m[i].h ? 2 : 1), 0); writeFileSync(to + '.tmp', t); renameSync(to + '.tmp', to);
  console.log(`LIGHT ${id}: ${drawn(d)} triangles drawn, now ${drawn(r)} (${nobody} nobody can see, strength ${at}), ${s.length >> 10} KB, now ${t.length >> 10} KB, ${round((Date.now() - t0) / 1000)} s`); return true;
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { const [from, to, id, k] = process.argv.slice(2); if (!lighten(from, to, id, +k)) console.log(id, 'stays as it is'); }
