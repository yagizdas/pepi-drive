// Walls, roofs, porch, floors, ceiling, mast and the ground of the casino: how they look (modelled in tools/forge/make/site_casinoshell.py). What one bumps into: art/casino.js. No solids and no dice in here.
import * as T from 'three'; import { hash, vnoise, clamp, lerp, PI } from '../../lib.js';
export const SURF = { out: 'plaster', in: 'plaster', floor: 'wood', wear: .24, wi: .2, wf: .3 };
const H2 = PI / 2, C = k => new T.Color(k), dim = (c, k) => C(c).multiplyScalar(k), mix = (a, b, k) => C(a).lerp(C(b), k), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// the four signs of the cards as fans of corners, 2 high
const HEART = [[0, -.95], [.80, .05], [.90, .58], [.44, .88], [0, .44], [-.44, .88], [-.90, .58], [-.80, .05]], STEM = [[0, -.15], [-.30, -.95], [.30, -.95]], disc = (x, y, r) => Array.from({ length: 6 }, (_, i) => [x + r * Math.cos(i * PI / 3 + .52), y + r * Math.sin(i * PI / 3 + .52)]);
const SUIT = [[HEART], [HEART.map(([x, y]) => [-x, -y * .88 + .12]), STEM], [[[0, -.98], [.68, 0], [0, .98], [-.68, 0]]], [disc(0, .46, .45), disc(-.46, -.2, .45), disc(.46, -.2, .45), STEM]], SUITS = ['heart', 'spade', 'diamond', 'club'];
export function draw(b, P) {
  const { F, H, W, D, zf, zb, zc, c: wall, X2, z2, W2, D2, H2: HW } = P, seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed);
  const RED = mix(P.trim, '#9c2a22', .6), GOLD = C('#c2923f'), CREAM = mix(P.cream, '#e3d4ae', .4), LIGHT = mix(CREAM, wall, .18), OX = C('#64211c'), WOOD = C('#96582f'), DARK = C('#70401f'), GILT = C('#b57c34');
  // every piece belongs to a solid s and leaves with it
  const on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould((n.includes('/') ? '' : 'casinoshell/') + n, x, y, z, { ...o, fr: s.fr }), still = (n, x, y, z, o) => b.mould('casinoshell/' + n, x, y, z, { ...o, fr: -1 }), solid = l => l.filter(s => s.k !== 'glass');
  b.slabs[0].k = (x, z) => clamp((D / 2 - z) / 1.6); b.solids[P.stage.fr].bare = true;      // no drift of sand against the front: the sand there is in the picture of the ground
  walls(); roofs(); porch(); rooms(); ceiling(); floors(); ground(); far();

  /* ---------- walls: what part of one is free, in its own measures and over the floor ---------- */
  // rows of [x0, x1, y0, y1, open on the left, open on the right] between lo and hi: beside an opening e short of it
  function rows(s, l, lo, hi, e = .05) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), y0 = s.y - F, y1 = y0 + s.h, over = y0 > .1, under = !over && l.some(q => q !== s && q.y > F + .1 && Math.hypot(q.x - s.x, q.z - s.z) < .03), g = .05; if (over || under) { const a = Math.max(lo, over ? y0 + g : 0), d = Math.min(hi, under ? y1 - g : y1); return d - a > .02 ? [[-s.w / 2, s.w / 2, a, d, 0, 0]] : []; }
    const at = (q, k) => [q.x + k * q.w / 2 * c, q.z + k * q.w / 2 * n], gap = [-1, 1].map(k => { const [X, Z] = at(s, k), q = l.find(q => q.y > F + .1 && [-1, 1].some(j => { const p = at(q, j); return Math.hypot(p[0] - X, p[1] - Z) < .03; })); if (!q) return null; const u = l.find(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03); return [u ? u.h - g : -1, q.y - F + g, e]; });
    const ys = [lo, hi, ...gap.flatMap(q => q ? [q[0], q[1]] : []).filter(y => y > lo && y < hi)].sort((a, d) => a - d), r = []; for (let i = 1; i < ys.length; i++) { const m = (ys[i] + ys[i - 1]) / 2, [a, d] = gap.map(q => q && m > q[0] && m < q[1] ? q[2] : 0); if (ys[i] - ys[i - 1] > .01) r.push([-s.w / 2 + a, s.w / 2 - d, ys[i - 1], Math.min(ys[i], y1), a, d]); } return r;
  }
  // outside: glazed tiles at the foot, a course on them, flat pillars, a line at the height of the porch, the signs of the cards in the plaster, a cornice
  function walls() {
    const wear = { plaster: .26, tile: .35, concrete: .4, sheet: .42, steel: .5 }, base = { tint: { tile: OX, cap: mix(CREAM, '#8d8371', .25) }, wear }, K = { tint: { line: LIGHT, gold: GOLD, wall: mix(wall, CREAM, .12) }, wear };
    for (const [L, h, big] of [[solid(P.walls), H, 1], [solid(P.walls2), HW, 0]]) for (const s of L) {
      const co = Math.cos(s.ry), si = Math.sin(s.ry), along = Math.abs(co) > .5, foot = s.y < F + .1, top = s.y + s.h > F + h - .05, z = s.d / 2, lo = big ? 0 : 1.3; if (!big && si < -.5) continue;      // the wing's wall against the hall: nobody sees it
      const end = big && si > .5 ? y => Math.min(s.w / 2, s.z - (y < 1 ? z2 + D2 / 2 : z2 + D2 / 2 + .27)) : () => s.w / 2;      // the right wall of the hall stops where the wing begins
      const run = (n, a, e, y, o) => e - a > .03 && piece(s, n, (a + e) / 2, y, z, { ...o, s: [e - a, 1, 1] }), corner = k => along && Math.abs(Math.abs(s.x + k * co * s.w / 2 - (big ? 0 : X2)) - (big ? W : W2) / 2) < .02, here = k => corner(k) && (big || s.x + k * co * s.w / 2 > X2), wing = k => big && co < -.5 && s.x + k * co * s.w / 2 > 0;
      b.group(s.x, F, s.z, s.ry, () => {
        if (foot) for (const [a, e] of rows(s, L, .05, .07, .095)) run('plinth', a, Math.min(e, end(0)), 0, base);
        if (top) { run('cornice', -s.w / 2, s.w / 2, -lo, K); if (big && !(co < -.5 && s.x > 9)) run('band', -s.w / 2, end(3), 0, K); }
        for (const k of [-1, 1]) if (here(k)) {
          const X = k * s.w / 2, o = { mirror: k > 0 }; if (top) piece(s, 'corniceturn', X, -lo, z, { ...K, ...o }); if (!foot || wing(k)) continue; piece(s, 'plinthturn', X, 0, z, { ...base, ...o }); if (big) piece(s, 'bandturn', X, 0, z, { ...K, ...o }); const y1 = 3.90 - lo; piece(s, 'pier', X, .77, z, { ...K, ...o, s: [1, y1 - .77, 1] }); piece(s, 'pierhead', X, y1, z, { ...K, ...o });
        }
        if (!foot || !top) return; const pil = (x, w) => { piece(s, 'pilaster', x, .77, z, { ...K, s: [w, 3.90 - lo - .77, 1] }); piece(s, 'pilhead', x, 3.90 - lo, z, { ...K, s: [w, 1, 1] }); };
        if (big && co > .9 && Math.abs(s.w - 1.3) < .02) for (const x of [-.43, .43]) pil(x, .2);      // a pair with the lamp between them
        if (big && !along && s.w > 5) for (let i = 1; i < Math.round(s.w / 3.15); i++) { const x = -s.w / 2 + s.w * i / Math.round(s.w / 3.15); if (x < end(0) - .3) pil(x, .46); }
        if (big && co < -.9 && s.w > 9) for (const X of [9.3, 5.6, 1.9, -1.8, -5.3]) pil(s.x - X, .46);
        if (!big && s.w > 4 && along) pil(0, .40);
        if (big && co < -.9 && s.w > 9) piece(s, 'downpipe', s.x - 3.7, 0, z + .03, { tint: { steel: dim(CREAM, .7) }, wear });
      });
    }
  }
  /* ---------- roofs, and the low walls round them ---------- */
  function roofs() {
    const wear = { sheet: .34, plaster: .2, concrete: .5 }, o = { tint: { gold: GOLD, trim: RED, line: CREAM }, wear }, e = { tint: { line: LIGHT }, wear };
    for (const [R, big] of [[P.roof, 1], [P.roof2, 0]]) {
      for (const s of R.plates) { b.box(s.w, s.h - .01, s.d, dim('#5e5344', .9 + .16 * rnd(Math.round(s.x), 5)), s.x, s.y, s.z, { fr: s.fr, surf: 'concrete', wear: .5 }); on(s, () => {
        const R0 = s.x + s.w / 2 > (big ? 10 : 16), L0 = s.x - s.w / 2 < -10; for (const q of [0, PI]) b.group(0, 0, 0, q, () => { piece(s, 'eave', 0, 0, s.d / 2, { ...e, s: [s.w, 1, 1] }); const l = q ? R0 : L0, r = q ? L0 : R0; if (l) piece(s, 'eaveturn', -s.w / 2, 0, s.d / 2, e); if (r) piece(s, 'eaveturn', s.w / 2, 0, s.d / 2, { ...e, mirror: true }); });
        for (const [k, t] of [[1, R0], [-1, L0]]) if (t) b.group(k * s.w / 2, 0, 0, k * H2, () => piece(s, 'eave', 0, 0, 0, { ...e, s: [s.d - .6, 1, 1] }));
        for (let i = 0; i < 2; i++) if (rnd(Math.round(s.x) + i * 3, 6) > .35) piece(s, 'motelshell/patch', s.w * .6 * (rnd(i, 7 + s.fr) - .5), .195 + i * .014, s.d * .7 * (rnd(i, 8 + s.fr) - .5), { ry: .2 * (rnd(i, 9) - .5), s: [.8 + .9 * rnd(i, 10), 1, .9 + 1.4 * rnd(i, 11)], wear: .6 });
      }); }
      R.lips.forEach((s, i) => { const len = i < 2 ? s.w : s.d, n = big ? 'lip' : 'liplow'; b.group(s.x, s.y, s.z, [0, PI, H2, -H2][i], () => {
        piece(s, n, 0, 0, 0, { ...o, s: [i < 2 ? len : len - .055, 1, 1] }); if (i < 2) for (const k of [-1, 1]) if (big || (k > 0) === (i === 0)) piece(s, n + 'end', k * len / 2, 0, .072, { ...o, mirror: k > 0 });
        if (big) { const m = [12, 4, 7, 7][i]; for (let j = 0; j < m; j++) piece(s, 'fin', len * ((j + .5) / m - .5), 0, 0, o); }
      }); });
    }
  }
  /* ---------- the porch, the step before the door, the post of the tall sign ---------- */
  function porch() {
    const wear = { sheet: .3, concrete: .5, wood: .2, tile: .3, steel: .4 }, o = { tint: { gold: GOLD, trim: RED, line: CREAM, gravel: '#7d7160', soffit: '#d9c79c', dark: DARK, tile: OX, cap: '#b9ab90', steel: '#8f8a7e' }, wear }; on(P.porch, () => piece(P.porch, 'porch', 0, 0, 0, o));
    for (const s of P.legs) on(s, () => piece(s, 'leg', 0, 0, 0, { ...o, tint: { ...o.tint, line: RED } })); for (const s of P.feet) on(s, () => piece(s, 'foot', 0, 0, 0, o)); for (const k of [-1, 1]) { const s = P.legs.find(q => Math.abs(q.x - k * 3.1) < .01); piece(s, 'legs', k * 3.25, 0, s.z, o); }
    still('doorstep', 0, 0, zf, o); on(P.mast, () => piece(P.mast, 'mast', 0, 0, 0, o));
  }
  /* ---------- in the rooms ---------- */
  // flat faces. l: [[corners [x, y] or [x, y, z], colour or a list of them, how far out, normal], ...], turned the right way round
  function skin(s, l, z, surf, wear, grain) {
    if (!l.length) return; const p = [], n = [], c = []; for (const [q, k, h = 0, N = [0, 0, 1]] of l) {
      const u = q.map(v => [v[0], v[1], v[2] ?? h]), e = i => u[i].map((v, m) => v - u[0][m]), a = e(1), d = e(2), up = (a[1] * d[2] - a[2] * d[1]) * N[0] + (a[2] * d[0] - a[0] * d[2]) * N[1] + (a[0] * d[1] - a[1] * d[0]) * N[2] > 0;
      for (let i = 1; i < u.length - 1; i++) for (const j of up ? [0, i, i + 1] : [0, i + 1, i]) { const t = Array.isArray(k) ? k[j] : k; p.push(...u[j]); n.push(...N); c.push(t.r, t.g, t.b); } }
    const g = new T.BufferGeometry(); for (const [k, v] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new T.Float32BufferAttribute(v, 3)); b.raw(g, 0, 0, z, { surf, wear, grain, fr: s.fr });
  }
  function rooms() {
    const wear = { wood: .1, tile: .3, plain: .3 }, box = (a, c, y0, y1, k, h) => [[[a, y0], [c, y0], [c, y1], [a, y1]], k, h], e = .2, zm = z2 + .35, x0 = W / 2 + e, x1 = X2 + W2 / 2 - e, R = [{ k: 'hall', b: [-W / 2 + e, W / 2 - e, zb + e, zf - e] }, { k: 'wc', b: [x0, x1, zm + .06, z2 + D2 / 2 - e] }, { k: 'count', b: [x0, x1, zb + e, zm - .06] }];
    const PAPER = C('#b0433a'), PAPER2 = C('#95322e'), FRIEZE = C('#cfae74'), TL = ['#b9d3bd', '#d9b9a6', '#c4cdb4'][Math.floor(rnd(1, 41) * 3)], W_ = k => WOOD.clone().multiplyScalar(k);
    b.in(() => {
      for (const [l, sides] of [[solid(P.walls), [1]], [solid(P.walls2), [1]], [solid(P.inner), [0, 1]]]) for (const s of l) for (const side of sides) for (const { k: kind, b: B } of R) {
        const ry = s.ry + side * PI, co = Math.cos(ry), si = Math.sin(ry), along = Math.abs(co) > .5, fx = s.x + si * (s.d / 2 + .1), fz = s.z + co * (s.d / 2 + .1); if ((along ? fz < B[2] || fz > B[3] : fx < B[0] || fx > B[1]) || (kind === 'hall') !== P.walls.includes(s)) continue;      // it looks into another room
        const k = along ? co : -si, [r0, r1] = along ? B : [B[2], B[3]], o = along ? s.x : s.z, m = [(r0 - o) / k, (r1 - o) / k].sort((p, q) => p - q), foot = s.y < F + .1, z = s.d / 2;
        const put = (lo, hi, f, gap) => { for (const [a, c, y0, y1, g0, g1] of rows(s, l, lo, hi, gap)) { const [l0, l1] = side ? [-c, -a] : [a, c], p0 = Math.max(l0, m[0]), p1 = Math.min(l1, m[1]); if (p1 - p0 > .04) f(p0, p1, y0, y1, side ? g1 : g0, side ? g0 : g1); } };
        // f(a, c, number) for every strip `pitch` wide, counted along the whole wall: it goes on over the joints
        const strips = (a, c, pitch, f) => { const u = [o + k * a, o + k * c].sort((p, q) => p - q); for (let n = Math.floor(u[0] / pitch); n * pitch < u[1]; n++) { const v = [Math.max(u[0], n * pitch), Math.min(u[1], (n + 1) * pitch)].map(t => (t - o) / k).sort((p, q) => p - q); if (v[1] - v[0] > .004) f(v[0], v[1], n); } };
        const bar = (n, lo, tint, gap = .10, y = 0) => put(lo, lo + .02, (a, c) => piece(s, n, (a + c) / 2, y, z, { tint, wear, grain: 0, s: [c - a, 1, 1] }), gap), plain = (lo, hi, t, w = .18) => put(lo, hi, (a, c, y0, y1) => skin(s, [box(a, c, y0, y1, t, .010)], z, 'plaster', w));
        b.group(s.x, F, s.z, ry, () => {
          if (kind === 'wc') { const t = C(TL), y = 1.52; put(0, y, (a, c, y0, y1) => skin(s, [box(a, c, y0, y1, t, .012)], z, 'tile', .3)); bar('tilecap', y + .01, { cap: '#4a1f1b' }, .095, y); plain(y + .078, 2.89, C('#d8c9a2'), .16); return; }
          if (kind === 'count') { if (foot) bar('skirt', .05, { wood: '#5a4632' }, .095); plain(.1, 1.22, C('#82906f')); plain(1.22, 1.26, C('#8a6a34')); plain(1.26, 2.89, C('#d3bb8a')); return; }
          if (foot) panels(s, put, z, box, W_, bar);
          put(1.09, 3.39, (a, c, y0, y1) => { const q = [box(a, c, y0, y1, PAPER, .009)], p = .80; strips(a, c, p / 2, (l0, l1, n) => { if (n % 2) return; q.push(box(l0, l1, y0, y1, PAPER2, .013)); const u = ((n + .5) * p / 2 - o) / k, r = .040; for (let j = 0; j < 6; j++) { const y = 1.42 + j * .36, d = j % 2 ? .6 : 1; if (u - r < a || u + r > c || y - .07 < y0 || y + .07 > y1) continue; q.push([[[u - r * d, y], [u, y - .066 * d], [u + r * d, y], [u, y + .066 * d]], GILT, .018]); } }); skin(s, q, z, 'plain', .35); });
          if (s.y + s.h < F + H) return; bar('picrail', 3.40, { gold: GILT }, 0); bar('cove', 3.98, { gold: GILT, wood: DARK }, 0); const low = dim(FRIEZE, .78);
          put(3.41, 3.88, (a, c, y0, y1) => { const q = [box(a, c, y0, y1, [FRIEZE, FRIEZE, low, low], .009)]; strips(a, c, .98, (l0, l1, n) => { const u = ((n + .5) * .98 - o) / k, h = ((n % 4) + 4) % 4, r = .125; if (u - r < a || u + r > c) return; for (const p of SUIT[h]) q.push([p.map(([x, y]) => [u + x * r, 3.645 + y * r]), C(h % 2 ? '#3a2419' : '#8e2a22'), .016]); }); skin(s, q, z, 'plain', .35); }, 0);
        });
      }
      for (const s of P.cols) on(s, () => piece(s, 'column', 0, 0, 0, { tint: { wood: C('#a5633a'), dark: DARK, gold: GILT }, wear }));
      const s = P.stage, o = { tint: { board: '#b07a48', gold: GILT, dark: WOOD }, wear: { wood: .3, plain: .3 } }; on(s, () => { piece(s, 'stage', 0, 0, 0, { ...o, grain: 0 }); for (const [x, z, ry] of [[-1, 0, -H2], [0, -1, PI]]) piece(s, 'stageside', x * s.w / 2, 0, z * s.d / 2, { ...o, ry, s: [s.w, 1, 1] }); });
    });
  }
  // the panelling of the hall, 3 cm deep: what lies back is one face, before it a frame with sloped edges
  function panels(s, put, z, box, W_, bar) {
    const ya = .135, tall = s.h > 1, yb = tall ? 1.045 : s.h - .05, low = [], hor = [], ver = [], z0 = .010, z1 = .030, w = .020, t = W_(.86), u = W_(.52); put(0, yb, (a, c, y0, y1) => low.push(box(a, c, y0, y1, [t, t, u, u], z0)), .05);
    put(yb - .02, yb, (a, c, y0, y1, g0, g1) => {
      const n = Math.max(1, Math.round((c - a) / .95)), p = (c - a) / n, st = .050, ed = .07, r0 = ya + .09, r1 = yb - .085, mid = (r0 + r1) / 2, face = (x, y, u, v, k, l) => l.push(box(x, u, y, v, W_(k), z1)); face(a, ya, c, r0, .98, hor); face(a, r1, c, yb, .90, hor);
      if (g0) ver.push([[[a, ya, z0], [a, ya, z1], [a, yb, z1], [a, yb, z0]], WOOD, 0, [-1, 0, 0]]); if (g1) ver.push([[[c, ya, z0], [c, ya, z1], [c, yb, z1], [c, yb, z0]], WOOD, 0, [1, 0, 0]]);
      for (let i = 0; i <= n; i++) { const x = a + p * i; face(i ? x - (i < n ? st : g1 ? ed : st) : a, r0, i < n ? x + (i ? st : g0 ? ed : st) : c, r1, .92 + .14 * rnd(i, s.fr), ver); }
      for (let i = 0; i < n; i++) { const x = a + p * i + (i || !g0 ? st : ed), v = a + p * (i + 1) - (i < n - 1 || !g1 ? st : ed), cx = (x + v) / 2, inn = ([X, Y]) => [X + (X > cx ? -w : w), Y + (Y > mid ? -w : w), z0], edge = (k, A, B, N) => ver.push([[[...A, z1], [...B, z1], inn(B), inn(A)], W_(k), 0, N]); edge(1.35, [x, r0], [v, r0], [0, .7, .7]); edge(.50, [x, r1], [v, r1], [0, -.7, .7]); edge(.8, [x, r0], [x, r1], [.7, 0, .7]); edge(.8, [v, r0], [v, r1], [-.7, 0, .7]); }
    }, .10);
    skin(s, low, z, 'wood', .07, 1); skin(s, hor, z, 'wood', .09, 0); skin(s, ver, z, 'wood', .09, 1); bar('skirt', .05, { wood: DARK }); if (tall) bar('rail', 1.06, { wood: DARK });
  }
  /* ---------- the ceiling of the hall: beams along and across, in every field between them a plain one of plaster with a moulding. A piece for every plate of the roof ---------- */
  function ceiling() {
    const y = F + H, X = [-9.24, -6.6, -3.96, -1.32, 1.32, 3.96, 6.6, 9.24], Z = [-14.14, -11.5, -8.86, -6.22, -3.58], x0 = -W / 2 + .2, x1 = -x0, z0 = zb + .2, z1 = zf - .2, hx = .10, hz = .08, y1 = y - .012, top = C('#dcc08a'), edge = top.clone().multiplyScalar(.58), G = GILT.clone().multiplyScalar(.9);
    const xs = [x0, ...X.flatMap(x => [x - hx, x + hx]), x1], zs = [z0, ...Z.flatMap(z => [z - hz, z + hz]), z1];
    for (const s of P.roof.plates) {
      const a0 = s.x - s.w / 2 - .004, a1 = s.x + s.w / 2 + .004, L = { plain: [], along: [], across: [] };
      // a face, cut off where this plate ends
      const face = (kind, p, n, c) => { let q = p.map((v, i) => [...v, ...(Array.isArray(c) ? c[i] : c).toArray()]); for (const [k, at] of [[1, a0], [-1, a1]]) q = q.flatMap((v, i) => { const w = q[(i + 1) % q.length], iv = k * (v[0] - at) >= 0, iw = k * (w[0] - at) >= 0, r = iv ? [v] : []; if (iv !== iw) { const t = (at - v[0]) / (w[0] - v[0]); r.push(v.map((m, j) => lerp(m, w[j], t))); } return r; }); if (q.length > 2) L[kind].push([q, n]); };
      for (let i = 0; i < xs.length; i += 2) for (let j = 0; j < zs.length; j += 2) {
        const [l, r, f, h] = [xs[i], xs[i + 1], zs[j], zs[j + 1]]; if (r < a0 || l > a1) continue; const w = .075, d = Math.min(.45, (r - l) * .3, (h - f) * .3), c = (k, Y) => [[l + k, Y, f + k], [r - k, Y, f + k], [r - k, Y, h - k], [l + k, Y, h - k]], A = c(0, y - .085), B = c(w, y1), E = c(w + d, y1), small = Math.min(r - l, h - f) < 1.3, t = top.clone().multiplyScalar((small ? .74 : .90) + .16 * rnd(i, j + 50)); face('plain', small ? B : E, [0, -1, 0], t);
        for (let q = 0; q < 4; q++) { const u = (q + 1) % 4, n = [[0, -.6, .8], [-.8, -.6, 0], [0, -.6, -.8], [.8, -.6, 0]][q]; face('plain', [A[q], A[u], B[u], B[q]], n, G); if (!small) face('plain', [B[q], B[u], E[u], E[q]], [0, -1, 0], [edge, edge, t, t]); }
      }
      const beam = (kind, p, n, k) => face(kind, p, n, DARK.clone().multiplyScalar(k));
      for (const x of X) if (x > a0 && x < a1) { const d = y - .20; beam('along', [[x - hx, d, z0], [x + hx, d, z0], [x + hx, d, z1], [x - hx, d, z1]], [0, -1, 0], 1.15); for (const k of [-1, 1]) beam('along', [[x + k * hx, d, z0], [x + k * hx, d, z1], [x + k * hx, y, z1], [x + k * hx, y, z0]], [k, 0, 0], .8); }
      for (const z of Z) { const d = y - .16; beam('across', [[x0, d, z - hz], [x1, d, z - hz], [x1, d, z + hz], [x0, d, z + hz]], [0, -1, 0], 1.05); for (const k of [-1, 1]) beam('across', [[x0, d, z + k * hz], [x1, d, z + k * hz], [x1, y, z + k * hz], [x0, y, z + k * hz]], [0, 0, k], .75); }
      b.in(() => {
        for (const [kind, l] of Object.entries(L)) skin3(s, l, kind === 'plain' ? 'plain' : 'wood', kind === 'plain' ? .5 : .1, kind === 'along' ? 2 : 0);
        const o = { tint: { gold: GILT } }; if (Math.abs(s.x) < 1) for (const z of [-4.9, -10.4]) piece(s, 'rose', 0, y1, z, o); for (const x of [-4.4, -2.6, 2.6, 4.4]) if (x > a0 && x < a1) piece(s, 'canopy', x, y1, -7.1, o);
      });
    }
    const s = P.roof2.plates[0]; b.in(() => { for (const k of [-1, 1]) piece(s, 'motelshell/ceil', X2 + k * (W2 - .4) / 4, F + HW - .010, z2, { s: [(W2 - .4) / 2, 1, (D2 - .4) / 7], tint: { board: '#e2d2ac' }, wear: { wood: .12, plain: .3 } }); });
  }
  // the same as skin() for corners [x, y, z, r, g, b]
  function skin3(s, l, surf, wear, grain) { skin(s, l.map(([q, N]) => [q, q.map(v => ({ r: v[3], g: v[4], b: v[5] })), 0, N]), 0, surf, wear, grain); }
  /* ---------- floors: tiles in the toilet, worn boards where the money is counted. The carpet of the hall is a part of the ground (filling/court.js) ---------- */
  function floors() {
    const x0 = W / 2 + .2, x1 = X2 + W2 / 2 - .2, zm = z2 + .35, y = F + .022, L = {}, kit = k => L[k] ||= [[], [], []]; const rect = (k, a, c, e, d, t, h = 0) => { const [p, n, q] = kit(k); for (const [x, z] of [[a, c], [a, d], [e, d], [a, c], [e, d], [e, c]]) { p.push(x, y + h, z); n.push(0, 1, 0); q.push(t.r, t.g, t.b); } };
    { const TL = .15, z0 = zm + .06, z1 = z2 + D2 / 2 - .2, dk = C('#5c1f1b'), X = v => Math.round(v / TL) * TL; rect('tile', x0, z0, x1, z1, C('#cbc0a6')); for (let i = Math.ceil((x0 + .2) / TL); (i + 1) * TL < x1 - .1; i++) for (let j = Math.ceil((z0 + .2) / TL); (j + 1) * TL < z1 - .1; j++) { const u = ((i % 4) + 4) % 4, v = ((j % 4) + 4) % 4; if (v === 0 && u === 0 || v === 2 && u === 2) rect('tile', i * TL, j * TL, (i + 1) * TL, (j + 1) * TL, dk, .006); } rect('tile', x0, z0, x1, X(z0 + .16), dk, .006); rect('tile', x0, X(z1 - .16), x1, z1, dk, .006); }
    { const z0 = zb + .2, z1 = zm - .06, n = 13; rect('plain', x0, z0, x1, z1, C('#17110b'), -.006); for (let i = 0; i < n; i++) { const a = lerp(z0, z1, i / n), j = lerp(x0, x1, .2 + .6 * rnd(i, 71)); for (const [u, v, q] of [[x0, j - .003, 1], [j + .003, x1, 2]]) rect('wood', u, a + .004, v, a + (z1 - z0) / n, dim('#9a7450', .78 + .32 * rnd(i, 72 + q))); } }
    for (const z of [-10.2, -13.9]) rect('wood', W / 2 - .2, z - .46, W / 2 + .2, z + .46, C('#7a5233'));
    b.in(() => { for (const [surf, [p, nn, c]] of Object.entries(L)) { const q = new T.BufferGeometry(); for (const [k, l] of [['position', p], ['normal', nn], ['color', c]]) q.setAttribute(k, new T.Float32BufferAttribute(l, 3)); b.raw(q, 0, 0, 0, { surf, wear: { wood: .46, tile: .5 }[surf] ?? .4, grain: 0, fr: -1 }); } for (const z of [-10.2, -13.9]) still('strip', W / 2 - .2, F, z, { ry: H2, wear: .35, s: [.9, 1, .6] }); });
  }
  /* ---------- the ground: one skin from the house to the road, and the carpet in the hall. What they look like: filling/court.js, kind 'casino' ---------- */
  function ground() {
    const X = 15, z0 = zf - .02, { road, off, roadW } = b.ctx, end = x => { const r = road(x); return (Math.abs(r - off) < 5 ? r : off) - roadW / 2 + .6; }, NX = 21, NZ = 15, pos = [], col = [], Y = [], I = [], k = C('#565049');
    const cars = [[-13, .8], [-10.6, .5], [-8.2, .9], [-5.9, .4], [6, .7], [8.4, 1], [13.1, .6]].map(([x, k], i) => [x + .3 * (rnd(i, 81) - .5), .6 + .8 * rnd(i, 82), .55 + .3 * rnd(i, 83), k]);      // where they stood and dripped
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
      const x = -X + 2 * X * i / NX, ze = end(x), z = lerp(z0, ze, Math.pow(j / NZ, 1.12)), ax = Math.abs(x), n1 = vnoise(x * .31 + seed, z * .31, 5), n2 = vnoise(x * .9 + seed, z * .9, 8), zr = ze - z, before = sm(5, 3.6, ax) * sm(6.5, 4, z);      // before: where the door is, somebody sweeps
      let rim = Math.max(0, X - ax - 2.2 * vnoise(z * .34 + seed, Math.sign(x), 3)); if (ax > W / 2 + .1) rim = Math.min(rim, (z - z0 + .3) * .9 - .8 * n1 * sm(0, 1.5, z - z0));
      let sand = sm(2.3, .6, rim) * (.75 + .5 * n1); sand = Math.max(sand, sm(2.4, .4, zr) * (.35 + .45 * n1), sm(.72, 1, n1) * .6, sm(1.1, 0, z - z0) * (.30 + .45 * n2), sm(1.4, .4, Math.hypot(x - P.mast.x, z - P.mast.z)) * (.45 + .35 * n2)) * (1 - .55 * before); sand *= 1 - .5 * sm(2.5, 1, Math.abs(z - 4.6)) * sm(1.5, 3, rim);
      let oil = 0; for (const [a, c, r, q] of cars) oil = Math.max(oil, q * .74 * sm(r * 1.5, 0, Math.hypot(x - a, z - c)));
      pos.push(x, Math.max(-.6, P.ground(x, z)) + .045, z); col.push(k.r, k.g, k.b, sm(0, 2.2, rim)); Y.push(Math.max(0, sand), oil, clamp(sm(6, 0, z - z0) * .35 + n2 * .35), seed % 97); if (i && j) { const o = pos.length / 3 - 1, u = o - NX - 1; I.push(u - 1, o - 1, o, u - 1, o, u); }
    }
    const lay = (pos, col, Y, I) => { const g = new T.BufferGeometry(); for (const [k, l, n] of [['position', pos, 3], ['color', col, 4], ['aY', Y, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, n)); g.setIndex(I); g.computeVertexNormals(); b.raw(g, 0, 0, 0, { m: 'casinoyard' }); }; lay(pos, col, Y, I);
    // the carpet: aY.x = -3 says so
    const a = W / 2 - .2, z1 = zb + .2, z3 = zf - .2, r = C('#5e1c19'), p = [], c = [], y = [], q = []; for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { p.push(lerp(-a, a, i / 3), F + .019, lerp(z1, z3, j / 2)); c.push(r.r, r.g, r.b, 1); y.push(-3, 0, 0, seed % 97); if (i && j) { const o = j * 4 + i, u = o - 4; q.push(u - 1, o - 1, o, u - 1, o, u); } } lay(p, c, y, q);
  }
  /* ---------- hundreds of metres away: plain boxes (the walls and the plates are there already) ---------- */
  function far() {
    for (const s of [...P.roof.lips, ...P.roof2.lips, P.porch]) b.far(s.w, s.h, s.d, RED, s.x, s.y, s.z); for (const k of [-1, 1]) b.far(.36, 3, .1, CREAM, k * 3.25, 0, P.legs[0].z); b.far(.28, 6, .28, RED, P.mast.x, 0, P.mast.z);      // signs: decor.js
  }
}
