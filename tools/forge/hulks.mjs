// The dead cars beside the road (src/art/hulks.js), lighter: node tools/forge/hulks.mjs       writes src/art/moulds/wildhulks.json, parts hulk0 .. hulk4 and hulk0_lo .. (from some 140 m on)
//   1. hulkraw.js draws each of them in full, with everything the living car has
//   2. what nobody can see from outside, from knee height to a roof, goes
//   3. corners that lie in the same place and look about the same way become one, then meshoptimizer takes the corners nobody misses until NEAR are left
// Run it again after a change of LIST in src/art/hulks.js, of hulkraw.js or of the bodies. Prints `lift`: how high the middle hangs, belongs into LIST.
import { build } from 'esbuild'; import { writeFileSync, mkdtempSync, rmSync } from 'fs'; import { tmpdir } from 'os'; import { join } from 'path'; import { fileURLToPath, pathToFileURL } from 'url'; import { deflateRawSync } from 'zlib'; import { MeshoptSimplifier as S } from 'meshoptimizer';
import { page } from '../../test/fast/page.mjs';
const NEAR = +process.env.NEAR || 14000, FAR = +process.env.FAR || 700, root = fileURLToPath(new URL('../..', import.meta.url)), Q = .0005, { hypot, round, min, max, abs, sqrt, cos, sin, PI } = Math;
page({ query: '', seed: 7 }); const dir = mkdtempSync(join(tmpdir(), 'pepi-hulks-')), file = join(dir, 'raw.mjs');
await build({ entryPoints: [join(root, 'tools/forge/hulkraw.js')], outfile: file, bundle: true, format: 'esm', target: 'es2024', logLevel: 'error', loader: { '.jpg': 'empty' }, define: { __TEST__: 'true', __VERSION__: '1' }, plugins: [{ name: 'packed', setup(b) { b.onResolve({ filter: /^packed:/ }, a => ({ path: a.path, namespace: 'packed' })); b.onLoad({ filter: /.*/, namespace: 'packed' }, () => ({ contents: '', loader: 'text' })); } }] });
const { whole } = await import(pathToFileURL(file).href); rmSync(dir, { recursive: true, force: true }); await S.ready;

/* ---------- who can be seen ---------- */
function tree(T) {                                                      // boxes in boxes, four triangles in the smallest
  const n = T.length, B = new Float32Array(n * 6), ids = Uint32Array.from({ length: n }, (_, i) => i), nodes = []; T.forEach((t, i) => { for (let j = 0; j < 3; j++) { B[i * 6 + j] = min(t[0][j], t[1][j], t[2][j]); B[i * 6 + 3 + j] = max(t[0][j], t[1][j], t[2][j]); } });
  const make = (a, b) => { const q = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = a; i < b; i++) for (let j = 0; j < 3; j++) { q[j] = min(q[j], B[ids[i] * 6 + j]); q[3 + j] = max(q[3 + j], B[ids[i] * 6 + 3 + j]); } const me = nodes.push({ q, a, b, l: 0, r: 0 }) - 1; if (b - a > 4) { const d = [0, 1, 2].map(j => q[3 + j] - q[j]), x = d.indexOf(max(...d)), s = ids.subarray(a, b); s.sort((u, v) => B[u * 6 + x] + B[u * 6 + 3 + x] - B[v * 6 + x] - B[v * 6 + 3 + x]); const m = a + b >> 1; nodes[me].l = make(a, m); nodes[me].r = make(m, b); } return me; }; make(0, n);
  const E = T.map(t => { const [a, b, c] = t; return [a[0], a[1], a[2], b[0] - a[0], b[1] - a[1], b[2] - a[2], c[0] - a[0], c[1] - a[1], c[2] - a[2]]; }), st = new Int32Array(99);
  return (ox, oy, oz, dx, dy, dz, me, far = 1e9) => { let k = 0; st[k++] = 0; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz; while (k) { const o = nodes[st[--k]], q = o.q; let t0 = 0, t1 = far, a = (q[0] - ox) * ix, b = (q[3] - ox) * ix; t0 = max(t0, min(a, b)); t1 = min(t1, max(a, b)); a = (q[1] - oy) * iy; b = (q[4] - oy) * iy; t0 = max(t0, min(a, b)); t1 = min(t1, max(a, b)); a = (q[2] - oz) * iz; b = (q[5] - oz) * iz; t0 = max(t0, min(a, b)); t1 = min(t1, max(a, b)); if (t0 > t1) continue; if (o.l) { st[k++] = o.l; st[k++] = o.r; continue; }
    for (let i = o.a; i < o.b; i++) { if (ids[i] === me) continue; const e = E[ids[i]], px = dy * e[8] - dz * e[7], py = dz * e[6] - dx * e[8], pz = dx * e[7] - dy * e[6], d = e[3] * px + e[4] * py + e[5] * pz; if (abs(d) < 1e-12) continue; const f = 1 / d, sx = ox - e[0], sy = oy - e[1], sz = oz - e[2], u = (sx * px + sy * py + sz * pz) * f; if (u < 0 || u > 1) continue; const qx = sy * e[5] - sz * e[4], qy = sz * e[3] - sx * e[5], qz = sx * e[4] - sy * e[3], v = (dx * qx + dy * qy + dz * qz) * f; if (v < 0 || u + v > 1) continue; const h = (e[6] * qx + e[7] * qy + e[8] * qz) * f; if (h > 1e-4 && h < far) return true; } } return false; };
}
const N = 64, RAYS = Array.from({ length: N }, (_, i) => { const y = -.12 + 1.1 * (i + .5) / N, r = sqrt(max(0, 1 - y * y)), a = i * 2.39996; return [cos(a) * r + 1e-5, y, sin(a) * r + 1e-5]; });
const SPOTS = [[1 / 3, 1 / 3], [.8, .1], [.1, .8], [.1, .1]];
function seen(T) { const hit = tree(T); let last = 0; return T.filter((t, me) => { const [a, b, c] = t; for (const [u, v] of SPOTS) { const w = 1 - u - v, p = [0, 1, 2].map(j => a[j] * w + b[j] * u + c[j] * v); if (p[1] < -.06) continue; for (let q = 0; q < RAYS.length; q++) { const i = (last + q) % RAYS.length, d = RAYS[i]; if (!hit(p[0] + d[0] * .002, p[1] + d[1] * .002, p[2] + d[2] * .002, d[0], d[1], d[2], me)) { last = i; return true; } } } return false; }); }

// linings and the backs of painted sheets: from far away they would only come through the paint
function outer(T) { const P = T.filter(t => t[0][9] === 1), hit = tree(P); return T.filter(t => { if (t[0][9] === 1) return true; const p = [0, 1, 2].map(j => (t[0][j] + t[1][j] + t[2][j]) / 3), n = [t[0][3], t[0][4], t[0][5]].map(x => x + 1e-5); return !hit(...p, ...n, -1, .09) && !hit(...p, ...n.map(x => -x), -1, .09); }); }

/* ---------- one skin instead of loose triangles ---------- */
function skin(T, deg = 32) {
  const at = new Map(), lim = cos(deg * PI / 180), V = [], I = []; for (const t of T) { const u = [0, 1, 2].map(j => t[1][j] - t[0][j]), v = [0, 1, 2].map(j => t[2][j] - t[0][j]), A = hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); if (A < 1e-9) continue;
    const c = t.map(p => { const key = p.slice(0, 3).map(x => round(x / 2e-4)).join(); let l = at.get(key); if (!l) at.set(key, l = []); let w = l.find(w => w.k === p[9] && abs(w.c[0] - p[6]) + abs(w.c[1] - p[7]) + abs(w.c[2] - p[8]) < .05 && (w.n[0] * p[3] + w.n[1] * p[4] + w.n[2] * p[5]) / (hypot(...w.n) || 1) > lim); if (!w) { w = { i: V.length, p: (l[0]?.p || p.slice(0, 3)), n: [0, 0, 0], c: p.slice(6, 9), k: p[9] }; V.push(w); l.push(w); } for (let j = 0; j < 3; j++) w.n[j] += p[3 + j] * (A + 1e-7); return w.i; });
    if (c[0] !== c[1] && c[1] !== c[2] && c[0] !== c[2]) I.push(...c); }
  for (const w of V) { const l = hypot(...w.n) || 1; w.n = w.n.map(x => x / l); } return { V, I: Uint32Array.from(I) };
}
function fewer({ V, I }, tris, wn, wc, flags = ['Permissive', 'Prune', 'ErrorAbsolute']) {
  const P = Float32Array.from(V.flatMap(v => v.p)), A = Float32Array.from(V.flatMap(v => [...v.n, ...v.c.map(x => sqrt(max(0, x))), v.k])), [J, err] = S.simplifyWithAttributes(I, P, 3, A, 7, [wn, wn, wn, wc, wc, wc, wc], null, tris * 3, .5, flags); return { V, I: J, err };
}
// normals of the thinned skin: the old ones, unless the triangle now looks another way than they do
function whoLooks({ V, I }) {
  const out = []; for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [0, 1, 2].map(j => V[I[i + j]]), u = [0, 1, 2].map(j => b.p[j] - a.p[j]), v = [0, 1, 2].map(j => c.p[j] - a.p[j]), f = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = hypot(...f); if (l < 1e-9) continue; for (let j = 0; j < 3; j++) f[j] /= l; out.push([a, b, c].map(w => { const d = w.n[0] * f[0] + w.n[1] * f[1] + w.n[2] * f[2]; let n = w.n; if (d < .55) { n = w.n.map((x, j) => x + f[j] * (d < 0 ? 1.4 : .9)); const q = hypot(...n) || 1; n = n.map(x => x / q); } return [...w.p, ...n, ...w.c, w.k]; })); } return out;
}
/* ---------- as art/moulds.js reads it ---------- */
function mould(part, T) {
  const by = new Map(); for (const t of T) { const k = 'k' + round(t[0][9] * 100); if (!by.has(k)) by.set(k, []); by.get(k).push(t); } return [...by].sort().map(([n, L]) => {
    const rows = [], id = new Map(), J = []; for (const t of L) { const c = t.map(p => { const g = .3 * p[6] + .59 * p[7] + .11 * p[8], f = p[9] === 1 ? .35 : 0, r = [...p.slice(0, 3).map(x => round(x / Q)), ...p.slice(3, 6).map(x => round(x * 63)), ...p.slice(6, 9).map(x => round(sqrt(max(0, x + (g - x) * f)) * 127))], key = r.join(); if (!id.has(key)) { id.set(key, rows.length); rows.push(r); } return id.get(key); }); if (c[0] !== c[1] && c[1] !== c[2] && c[0] !== c[2]) J.push(...c); }
    const out = [], zz = (c, two) => { const b = Buffer.alloc(rows.length * (two ? 2 : 1)); let was = 0; rows.forEach((r, i) => { const d = r[c] - was; was = r[c]; const z = d << 1 ^ d >> 31; b[i] = z & 255; if (two) b[rows.length + i] = z >> 8 & 255; }); out.push(b); }; for (let c = 0; c < 9; c++) zz(c, c < 3);
    const b = Buffer.alloc(J.length * 2); let top = 0; J.forEach((v, i) => { const d = top - v; b[i] = d & 255; b[J.length + i] = d >> 8 & 255; if (v >= top) top = v + 1; }); out.push(b); return { p: part, n, k: 'plain', v: rows.length, i: J.length, d: deflateRawSync(Buffer.concat(out), { level: 9 }).toString('base64') }; });
}
const m = []; for (const name of process.env.ONLY?.split(',') || ['hulk0', 'hulk1', 'hulk2', 'hulk3', 'hulk4']) {
  const { tris, lift } = whole(name), T = seen(tris), s = skin(T), a = fewer(s, NEAR, .12, .06), b = fewer(skin(outer(T), 50), FAR, .03, .02);
  m.push(...mould(name, whoLooks(a)), ...mould(name + '_lo', whoLooks(b))); console.log(name, 'whole', tris.length, 'seen', T.length, 'corners', s.V.length, 'near', a.I.length / 3, 'off by', a.err.toFixed(4), 'lo', b.I.length / 3, 'off by', b.err.toFixed(3), 'lift', lift.toFixed(4));
}
const text = JSON.stringify({ q: Q, m }); writeFileSync(join(root, 'src/art/moulds/wildhulks.json'), text); console.log(text.length >> 10, 'KB'); process.exit(0);
