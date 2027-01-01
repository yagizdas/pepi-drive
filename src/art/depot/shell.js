// Walls, steel and roofs of a depot: how they look. What one bumps into: art/station.js. No solids and no dice in here.
import * as T from 'three'; import { hash, PI } from '../../lib.js';
export const SURF = { out: 'plaster', in: 'plaster', floor: 'concrete', wear: .32, wi: .25, wf: .5 };
const dim = (c, k) => new T.Color(c).multiplyScalar(k), H2 = PI / 2;
export function draw(b, q, P) {
  const { F, f1, zb, w0, w1, H: RH } = P, put = (n, x, y, z, o) => b.mould('depotshell/' + n, x, y, z, o), zm = (f1 + zb) / 2, D = f1 - zb, tin = new T.Color(q.wall).lerp(new T.Color(q.low), .45), steel = { tint: { steel: q.steel, yellow: q.yellow, rust: q.rust }, wear: .42 }, S = (s, ry = 0, o = {}) => ({ ...steel, s, ry, ...o }), edge = { tint: { band: q.band, trim: dim(q.trim, .8) }, wear: .3 }, E = (s, ry = 0, o = {}) => ({ ...edge, s, ry, ...o });
  // the shade of one sheet: some are newer, a few came from another roof
  const shade = (i, j) => { const h = hash(i, j, P.n); return h > .94 ? .66 : .86 + .22 * (h / .94); };
  /* ---------- walls. All of it on a wall: x along it, z = 0 its face ---------- */
  const W = { tint: { low: q.low, wall: q.wall, band: q.band }, wear: { plaster: .34, sheet: .3 } }, wall = (x, z, ry, f) => b.group(x, 0, z, ry, f);
  const between = (a, e, holes, f) => { let c = a; for (const h of [...holes].filter(h => !(h.y > .8)).sort((m, n) => m.x - n.x)) { const g = h.trim === false ? 0 : .03; if (h.x - h.w / 2 - g - c > .05) f(c, h.x - h.w / 2 - g); c = h.x + h.w / 2 + g; } if (e - c > .05) f(c, e); };      // what is left of a wall between its doorways
  const plinth = (a, e, holes = []) => between(a, e, holes, (l, r) => put('plinth', (l + r) / 2, F, 0, { ...W, s: [r - l, 1, 1] })), band = (a, e, y) => put('band', (a + e) / 2, y, 0, { ...W, s: [e - a, 1, 1] }), pier = (x, y0, y1, w = 1, foot = true) => { put('pier', x, y0, 0, { ...W, s: [w, y1 - y0, w] }); if (foot) put('pierfoot', x, F, 0, W); };
  const clad = (a, e, y, h, id) => { const n = Math.round((e - a) / 1.08), w = (e - a) / n; for (let i = 0; i < n; i++) put('clad', a + (i + .5) * w, y, .003, { s: [w, h, 1], tint: { wall: dim(tin, shade(i, id)) }, wear: .2 + .18 * hash(i, id, 5) }); };
  const C0 = F + 3.3, C1 = 5.8, B0 = F + 3.16;
  for (const w of P.wings) {
    const s = w.s, l = w.L / 2, own = w.holes, shop = w.list.indexOf('shop'), sx = shop < 0 ? null : w.X[shop] - w.cx;
    wall(w.cx, f1, 0, () => { plinth(-l, l, own); clad(-l, l, C0, C1 - C0, 1 + s); if (sx === null) band(-l, l, B0); else { band(-l, sx - .8, B0); band(sx + .8, l, B0); } });      // the painted board of the shop hangs in the gap
    wall(w.cx, zb, PI, () => { plinth(-l, l); band(-l, l, B0); clad(-l, l, C0, C1 - C0, 4 + s); for (const x of [13.05, 17.35]) pier(w.cx - s * x, F, B0); });
    wall(s * w1, zm, s * H2, () => { plinth(-D / 2, D / 2); band(-D / 2, D / 2, B0); clad(-D / 2, D / 2, C0, C1 - C0, 7 + s); });
    for (const e of [0, 1]) { const o = { ry: [[0, H2], [-H2, PI]][+(s < 0)][e] }; put('quoin', s * w1, F, e ? zb : f1, { ...W, ...o, s: [1, 3.06, 1] }); put('quoinfoot', s * w1, F, e ? zb : f1, { ...W, ...o }); put('quoinband', s * w1, B0, e ? zb : f1, { ...W, ...o }); put('edge', s * w1, C0, e ? zb : f1, E([1, C1 - C0, 1], o.ry)); }
    // the edge of its roof: a slab from y 5.84 to 6.04, .2 over the walls in front and behind, .15 at the end
    const y = F + 5.72, xe = s * (w1 + .15), xm = (s * w0 + xe) / 2, L = Math.abs(xe) - w0; put('eaves', xm, y, zm + 3.1, E([L, 1, 1])); put('eaves', xm, y, zm - 3.1, E([L, 1, 1], PI)); put('eaves', xe, y, zm, E([6.2, 1, 1], s * H2)); for (const e of [0, 1]) put('eavescorner', xe, y, zm + (e ? -3.1 : 3.1), E(1, [[0, H2], [-H2, PI]][+(s < 0)][e]));
  }
  {
    const { low } = P.hall, yb = F + 4.5, gaps = [-8.4, -6, -3.6, -1.2, 1.2, 3.6, 6, 8.4];
    wall(0, f1, 0, () => { plinth(-w0, w0, low); band(-w0, w0, yb); for (const x of [-8.4, -1.2, 3.6, 6, 8.4]) pier(x, F, yb); for (const x of gaps) pier(x, yb + .1, 6.52, .66, false); });
    wall(0, zb, PI, () => { plinth(-w0, w0, [{ x: 5.6, w: .98 }]); band(-w0, w0, yb); for (const x of [-8.4, -2.4, 2.4, 8.4]) pier(x, F, yb); for (const x of [-8.4, -2.4, 2.4, 8.4]) pier(x, yb + .1, 7.5, .66, false); });
    for (const s of [-1, 1]) wall(s * w0, zm, s * H2, () => { const y = 6.06; clad(-D / 2, D / 2, y, 7.5 - y, 10 + s); for (const e of [-1, 1]) put('jamb', e * (D / 2 - .03), y, 0, E([1, 7.5 - y, 1])); });
  }
  /* ---------- the high hall ---------- */
  for (const x of P.posts) { put('post', x, 0, 4.9, steel); put('truss', x, 0, 0, steel); put('trussback', x, 0, -7, steel); }
  for (let i = 1; i < 12; i++) put('purlin', 0, 7.425, 4.9 - i * 1.325, S([17.5, 1, 1], i < 6 ? 0 : PI));
  put('gunarm', 3.5, 0, 0, steel);      // carries the gun that looks over the road: SPOTS in mods/haven.js
  put('girt', 0, 6.5, f1, S([w0 * 2, 1, 1]));
  // sheets in pieces of a metre, ribs along z (high) or x (low), some of them patched half way
  const roof = (x0, x1, z0, z1, y, c, id, turn) => { const A = turn ? z0 : x0, B = turn ? z1 : x1, l0 = turn ? x0 : z0, l1 = turn ? x1 : z1, n = Math.max(1, Math.round((B - A) / 1.06)), w = (B - A) / n; for (let i = 0; i < n; i++) { const cut = hash(i, id, P.n + 9) < .22 ? .3 + .4 * hash(i, id, 3) : 0; for (const [a, e, j] of cut ? [[0, cut, 1], [cut, 1, 2]] : [[0, 1, 0]]) { const t = A + (i + .5) * w, l = (l1 - l0) * (e - a), m = l0 + (l1 - l0) * (a + e) / 2; put('roof', turn ? m : t, y + (j === 2 ? .003 : 0), turn ? t : m, { ry: turn ? H2 : 0, s: [w, 1, l], tint: { sheet: dim(c, shade(i * 3 + j, id) * 1.1) }, wear: .2 + .34 * hash(i, id, j + 20) }); } } };
  P.sheets.forEach((s, i) => roof(s.x0, s.x1, s.z0, s.z1, s.y + .002, s.c, 30 + i, s.y < 6));
  for (const g of P.glass) { const w = g.x1 - g.x0, l = g.z1 - g.z0; put(g.c ? 'pane' : 'shards', (g.x0 + g.x1) / 2, g.y, (g.z0 + g.z1) / 2, { s: [w, 1, l], tint: { glass: g.c || '#c4cfc6' }, ry: 0 }); }
  for (const x of new Set(P.glass.flatMap(g => [g.x0, g.x1]))) put('tbar', x, 7.535, P.cz, S([P.len, 1, 1], H2));
  put('flash', 0, F + 7.42, zm + 3.1, E([17.5, 1, 1]));
  /* ---------- the boards round the roofs, and the same sheet on round the hall behind ---------- */
  const signs = (L, h) => h > .6 ? L > 17 ? [[0, 5], [-5.9, 2.6], [5.9, 2.6]] : null : [[0, 2.6]];      // where station.js paints a name: no seams there
  const board = (L, x, y, z, ry, h, no = []) => b.group(x, y, z, ry, () => { const k = h > .6 ? '' : 'low'; put('fascia' + k, 0, 0, 0, E([L, 1, 1])); const n = Math.round(L / 2.2); for (let i = 1; i < n; i++) { const p = -L / 2 + i * L / n; if (!no.some(([c, w]) => Math.abs(p - c) < w / 2 + .06)) put('seam' + k, p, 0, 0, edge); } });
  for (const o of P.boards) { const side = Math.abs(Math.sin(o.ry)) > .5, no = signs(o.L, o.h) || [[-Math.sign(o.x) * (1.8 - o.z), 4.6]]; board(o.L, o.x, o.y, o.z, o.ry, o.h, side && o.h < .6 ? [[-Math.sign(o.x) * (-.6 - o.z), 2.6]] : no); }
  const hx = 8.8, hz = zm - 3.13; for (const s of [-1, 1]) { board(-10.925 - hz, s * hx, 7.02, (hz - 10.925) / 2, s * H2, .78); put('corner', s * hx, 7.02, 5.06, edge); put('corner', s * hx, 7.02, hz, edge); } board(hx * 2, 0, 7.02, hz, PI, .78);
  /* ---------- the low roofs on both sides ---------- */
  for (const c of P.canopies) {
    for (const [x, z] of c.posts) put('prop', x, 0, z, steel); const a = c.s * (w0 + .26);
    for (const z of c.beams) { put('beam', c.cx, 5.118, z, S([c.L, 1, 1])); put('beamend', a, 5.118, z, S(1, c.s > 0 ? PI : 0)); }
    for (let i = 1; i < 6; i++) put('purlin', c.x0 + c.L * i / 6, 5.35, -3.75, S([14.5, 1, 1], H2));
    put('lip', a, 5.46, -3.75, E([14.5, 1, 1], -c.s * H2)); put('cornerlow', c.s * (w1 + .06), 5.2, 3.57, edge); put('cornerlow', a, 5.2, 3.57, edge);
  }
  /* ---------- under the ceiling of the hall ---------- */
  b.in(() => { const o = { tint: { steel: dim(q.steel, .8) }, wear: .5 }; for (const x of [-5.4, 5.4]) put('beam', x, F + 7.0, zm, { ...o, s: [5.5, 1, 1], ry: H2 }); for (let i = 0; i < 4; i++) put('purlin', 0, F + 7.305, -11.9 - i * 1.3, { ...o, s: [16.9, 1, 1] }); for (const [z, ry] of [[f1 - .2, PI], [zb + .2, 0]]) put('band', 0, F + 4.5, z, { s: [w0 * 2 - .4, 1, 1], ry, tint: { band: dim(q.steel, .8) }, wear: .5 }); });      // the last two: a rail where the upper wall stands on the lower one
  /* ---------- hundreds of metres away ---------- */
  b.far(17.6, .06, 16, '#8a8b84', 0, 7.54, -2.95); for (const o of P.boards) b.far(o.L, o.h, .06, q.band, o.x, o.y, o.z, { ry: o.ry }); for (const x of P.posts) b.far(.28, 6.9, .28, q.steel, x, .5, 4.9);
  for (const c of P.canopies) { b.far(c.L, .06, 14.5, '#a19c8e', c.cx, 5.46, -3.75); for (const [x, z] of c.posts) b.far(.22, 4.6, .22, q.steel, x, .5, z); }
}
