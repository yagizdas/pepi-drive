// The diner: how it looks (pieces modelled in tools/forge/make/site_diner.py). What one bumps into: art/diner.js. No solids and no dice in here. This file must not import buildings.js, homes.js or diner.js (they import it).
import * as T from 'three'; import { weave } from '../fabric.js'; import { frame as shopFrame } from '../filling/fittings.js'; import { hash, vnoise, clamp, lerp, PI } from '../../lib.js';
export const SURF = { out: 'sheet', in: 'plaster', floor: 'plain', wear: .34, wi: .15, wf: .3 };
const S = 'diner/', H2 = PI / 2, R = .62, C = k => new T.Color(k), dim = (c, k) => C(c).multiplyScalar(k), mix = (a, b, k) => C(a).lerp(C(b), k), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, hex = c => '#' + C(c).getHexString(), solid = l => l.filter(s => s.k !== 'glass');
// the colours of the seed as bright as they once were: [enamel, the second colour of the signs, neon]
const PAINT = { '#8a3230': ['#a82a24', '#e0a637', '#ff6a4a'], '#3f5f5c': ['#1f7f7a', '#dd6a3c', '#62f0dc'], '#a0642c': ['#cc7a1c', '#2c7f86', '#ffb43c'] }, CREAM = '#ecdfbc', CHROME = C('#d3dfe6').multiplyScalar(1.22), up_ = c => { const q = C(c); q.r *= .84; q.g *= 1.14; q.b *= 1.95; return q; };      // up_: what looks down gets its light from the sand and would be orange
const colours = trim => PAINT[trim] || [trim, '#e0a637', '#ff8a5a'], WEAR = { sheet: .36, bare: .02, steel: .4, plain: .3, plastic: .3, tile: .3, concrete: .5, wood: .3 };
export const enamel = c => hex(mix(c, '#efdca6', .62));

/* ---------- round an opening. Walls break, so every side is a piece of its own that leaves with the wall it is fixed to ---------- */
export const frame = trim => (b, q) => {
  const { x, y, w, h, t, glass, door } = q, L = b.solids.length, n = w > 1.9 && b.solids[L - 1].w < w - .01 ? Math.ceil(w / 1.7) : 1, left = L - 2 * n - 1, k = t / .2, [acc] = colours(trim);
  if (door) return shopFrame(b, { ...q, trim: door === 'glass' ? acc : CREAM }); const wear = { bare: .02, steel: .3, concrete: .3, wood: .2 }, tint = { chrome: CHROME, steel: '#8f918c' };
  if (!glass) { for (const s of [-1, 1]) b.mould(S + 'pass_post', x + s * w / 2, y, 0, { s: [1, h, 1], tint, wear, mirror: s > 0, fr: s < 0 ? left : L }); for (let i = 0; i < n; i++) { const X = x - w / 2 + w * (i + .5) / n, o = { tint, wear, s: [w / n, 1, 1] }; b.mould(S + 'pass_sill', X, y, 0, { ...o, fr: L - 2 * n + i }); b.mould(S + 'pass_head', X, y + h, 0, { ...o, fr: L - n + i }); } return; }      // the hole to the kitchen
  const put = (n, X, Y, s, fr, o) => { b.mould('fillfit/' + n + '_o', X, Y, 0, { s, fr, wear, ...o }); b.in(() => b.mould('fillfit/' + n + '_i', X, Y, 0, { s, fr, wear, ...o })); };
  for (const s of [-1, 1]) put('win_post', x + s * w / 2, y, [1, h + .024, k], s < 0 ? left : L + 1, { mirror: s < 0 }); for (let i = 0; i < n; i++) { const a = i ? -w / 2 + w * i / n : .05 - w / 2, e = i < n - 1 ? -w / 2 + w * (i + 1) / n : w / 2 - .05; put('win_head', x + (a + e) / 2, y + h, [e - a, 1, k], L - n + i); put('win_sill', x + (a + e) / 2, y, [e - a + (i ? 0 : .05) + (i < n - 1 ? 0 : .05), 1, k], L - 2 * n + i); }
  const nx = Math.round(w / 1.48) || 1, o = { tint, wear, fr: L }, m = w > 3 ? nx : 2; b.mould(S + 'bars', x, y, 0, { ...o, s: [w, h / 1.3, 1] }); for (let i = 0; i <= m; i++) b.mould(S + 'post_', x - w / 2 + clamp(w * i / m, .02, w - .02), y, 0, { ...o, s: [1, h, 1] });      // goes with the glass
};

export function draw(b, P) {
  const { F, H, W, D, zf, zb, zc, zx, zk } = P, seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), [acc, two, neon] = colours(P.trim), ACC = C(acc), DEEP = dim(acc, .55);
  const tint = { chrome: CHROME, trim: ACC, two, neon, line: CREAM, wall: enamel(P.c), steel: '#8b8d88', soff: up_('#c9c3b2'), felt: '#8c8477', word: '#fff1cf', deep: mix(ACC, '#151a1a', .62), dark: DEEP, top: '#45423d' }, O = { tint, wear: WEAR };
  // every piece belongs to a solid s and leaves with it
  const on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould(n.includes('/') ? n : S + n, x, y, z, { ...O, ...o, fr: s.fr });
  b.slabs[0].k = (x, z) => clamp((z > 0 ? 3.0 - z : 1) / 1.6);      // no drift of sand against the front: the sand there is in the picture of the ground
  corners(); walls(); roof(); awning(); signs(); rooms(); ceilings(); floors(); inside(); ground(); far(); gather();

  /* ---------- faces: l: [[corners [x, y] or [x, y, z], colour or a list of them, how far out, normal], ...], turned the right way round ---------- */
  function skin(fr, l, z, surf, wear = .3, grain) {
    if (!l.length) return; const p = [], n = [], c = []; for (const [q, k, h = 0, N = [0, 0, 1]] of l) {
      const u = q.map(v => [v[0], v[1], v[2] ?? h]), e = i => u[i].map((v, m) => v - u[0][m]), a = e(1), d = e(2), up = (a[1] * d[2] - a[2] * d[1]) * N[0] + (a[2] * d[0] - a[0] * d[2]) * N[1] + (a[0] * d[1] - a[1] * d[0]) * N[2] > 0, L = Math.hypot(...N);
      for (let i = 1; i < u.length - 1; i++) for (const j of up ? [0, i, i + 1] : [0, i + 1, i]) { const t = Array.isArray(k) ? k[j] : k; p.push(...u[j]); n.push(...N.map(v => v / L)); c.push(t.r, t.g, t.b); } }
    const g = new T.BufferGeometry(); for (const [k, v] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new T.Float32BufferAttribute(v, 3)); b.raw(g, 0, 0, z, { surf, wear, grain, fr });
  }
  /* ---------- walls: what part of one is free, in its own measures and over the floor ---------- */
  // rows of [x0, x1, y0, y1] between lo and hi: beside an opening e short of it
  function rows(s, l, lo, hi, e = .05) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), y0 = s.y - F, y1 = y0 + s.h, over = y0 > .1, under = !over && l.some(q => q !== s && q.y > F + .1 && Math.hypot(q.x - s.x, q.z - s.z) < .03), g = .05; if (over || under) { const a = Math.max(lo, over ? y0 + g : 0), d = Math.min(hi, under ? y1 - g : y1); return d - a > .02 ? [[-s.w / 2, s.w / 2, a, d]] : []; }
    const at = (q, k) => [q.x + k * q.w / 2 * c, q.z + k * q.w / 2 * n], gap = [-1, 1].map(k => { const [X, Z] = at(s, k), q = l.find(q => q.y > F + .1 && [-1, 1].some(j => { const p = at(q, j); return Math.hypot(p[0] - X, p[1] - Z) < .03; })); if (!q) return null; const u = l.find(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03); return [u ? u.h - g : -1, q.y - F + g, e]; });
    const ys = [lo, hi, ...gap.flatMap(q => q ? [q[0], q[1]] : []).filter(y => y > lo && y < hi)].sort((a, d) => a - d), r = []; for (let i = 1; i < ys.length; i++) { const m = (ys[i] + ys[i - 1]) / 2, [a, d] = gap.map(q => q && m > q[0] && m < q[1] ? q[2] : 0); if (ys[i] - ys[i - 1] > .01) r.push([-s.w / 2 + a, s.w / 2 - d, ys[i - 1], Math.min(ys[i], y1)]); } return r;
  }
  // the ends of the house are round: the boxes of the walls stop where the bend begins, inside they stay square. So does the slab it stands on
  function corners() {
    for (const k of ['fab', 'fabin']) for (const g of b.kits[k] || []) { const s = b.solids[g.fr]; if (!s || s.k === 'glass' || g.name || !P.walls.some(q => q.fr === g.fr)) continue; const p = g.attributes.position, along = Math.abs(s.q[1]) < .01 || Math.abs(s.q[1]) > .99; for (let i = 0; i < p.count; i++) {
      const sx = Math.sign(p.getX(i)), sz = Math.sign(p.getZ(i) - zc), X = W / 2 - p.getX(i) * sx, Z = D / 2 - (p.getZ(i) - zc) * sz; if (X > .25 || Z > .25) continue; if (along) { if (X < .01) p.setX(i, sx * (W / 2 - (k === 'fab' ? R : Z > .15 ? .2 : .30))); } else if (Z < .21) p.setZ(i, zc + sz * (D / 2 - (k === 'fab' ? R : X > .15 ? .2 : .30))); } }
    for (const g of b.kits.fabin || []) { if (b.solids[g.fr]) continue; const p = g.attributes.position; for (let i = 0; i < p.count; i++) { p.setX(i, clamp(p.getX(i), .19 - W / 2, W / 2 - .19)); p.setZ(i, clamp(p.getZ(i), zb + .19, zf - .19)); } }      // the floor that b.room laid under the walls
    for (const k in b.kits) b.kits[k] = b.kits[k].filter(g => g.fr !== P.slab); const r = R + .06, x = W / 2 + .06, z = D / 2 + .06, o = []; for (const [a, sx, sz] of [[0, 1, 1], [1, -1, 1], [2, -1, -1], [3, 1, -1]]) for (let i = 0; i < 5; i++) { const t = a * H2 + H2 * i / 4; o.push([sx * (x - r) + r * Math.cos(t), zc + sz * (z - r) + r * Math.sin(t)]); }
    const c = C('#8f897d'), l = [[o.map(([x, z]) => [x, F - .004, z]), c, 0, [0, 1, 0]]]; o.forEach((p, i) => { const q = o[(i + 1) % o.length]; l.push([[[p[0], -.58, p[1]], [q[0], -.58, q[1]], [q[0], F - .004, q[1]], [p[0], F - .004, p[1]]], c, 0, [q[1] - p[1], 0, p[0] - q[0]]]); }); skin(P.slab, l, 0, 'concrete', .55);
  }
  // outside: ribs of steel at the foot, a band of enamel, plates of enamel with a strip of steel between them
  function walls() {
    const L = solid(P.walls); let dents = 0; for (const s of L) {
      const co = Math.cos(s.ry), si = Math.sin(s.ry), lie = Math.abs(co) > .5, half = lie ? W / 2 : D / 2, u = lie ? s.x * co : -(s.z - zc) * si, back = co < -.9, front = co > .9, z = s.d / 2, foot = s.y < F + .1, lim = [-half + R - u, half - R - u], cut = (a, c, f) => { a = Math.max(a, lim[0]); c = Math.min(c, lim[1]); if (c - a > .03) f(a, c); };
      b.group(s.x, F, s.z, s.ry, () => {
        if (foot) for (const [a, c] of rows(s, L, .05, .07, .052)) cut(a, c, (a, c) => { const bent = !back && c - a > 1.1 && rnd(s.fr, 3) > .62 && dents++ < 2; piece(s, back ? 'low_b' : bent ? 'dent' : 'low', (a + c) / 2, 0, z, { s: [c - a, 1, 1], ...(bent && rnd(s.fr, 4) > .5 ? { mirror: true } : {}) }); });
        if (s.y + s.h > F + 2.6 && !front) cut(-s.w / 2, s.w / 2, (a, c) => piece(s, 'bead', (a + c) / 2, 0, z, { s: [c - a, 1, 1] }));
        for (const [a, , y0, y1] of rows(s, L, .925, front ? 2.62 : 2.345)) if (Math.abs(a + s.w / 2) < .001 && a > lim[0] + .1 && y1 - y0 > .2) piece(s, 'batten', a, y0, z, { s: [1, y1 - y0, 1] });
        for (const e of [-1, 1]) if (lie && Math.abs(u + e * s.w / 2) > half - .02) { const o = { mirror: e < 0 }, X = e * s.w / 2; piece(s, 'low_r', X, 0, z, o); piece(s, 'corner', X, .92, z, { ...o, s: [1, 1.84, 1] }); if (!front) piece(s, 'bead_r', X, 0, z, o); }
      });
      if (back && Math.abs(s.x - 1.2) < s.w / 2) on(s, () => { const X = -(1.2 - s.x), t = { steel: dim(CREAM, .72) }; piece(s, 'motelshell/downpipe', X, 0, z + .05, { tint: t, s: [1, 1.02, 1] }); });
    }
    const s = L.find(s => Math.cos(s.ry) < -.9 && Math.abs(s.x + 4.3) < s.w / 2); if (s) on(s, () => piece(s, 'motelshell/louvre', -(-4.3 - s.x), 1.9, s.d / 2, { s: [1.3, 1.3, 1], tint: { line: CREAM } }));
  }
  /* ---------- the roof, its edge in steel and enamel with a line of neon in it, all round ---------- */
  function roof() {
    const xs = W / 2 + .12, zF = zf + .39, zB = zb - .27, x0 = W / 2 - R, ell = (cx, cz, rx, rz, a) => Array.from({ length: 6 }, (_, i) => { const t = a + H2 * i / 5; return [cx + rx * Math.cos(t), cz + rz * Math.sin(t)]; }), last = P.plates.length - 1;
    for (const [i, s] of P.plates.entries()) {
      const e = s.x < -W / 2 + s.w ? -1 : s.x > W / 2 - s.w ? 1 : 0, a = s.x - s.w / 2 - .003, c = s.x + s.w / 2 + .003, y = F + H + .186, zo = zF - .13, zi = zB + .13; let o = [[a, zi], [c, zi], [c, zo], [a, zo]];
      if (e) { const f = ell(x0, zf - R, .61, 1.01 - .13, 0), k = ell(x0, zb + R, .61, .89 - .13, -H2); o = [[c, zi], ...k, ...f, [c, zo]]; if (e > 0) o = [[a, zi], ...k, ...f, [a, zo]]; else o = [[a * -1, zi], ...k, ...f, [a * -1, zo]].map(([x, z], j, l) => [j === 0 || j === l.length - 1 ? c : -x, z]); }
      skin(s.fr, [[o.map(([x, z]) => [x, y, z]), mix('#8c8477', '#a2937a', rnd(i, 5)), 0, [0, 1, 0]], ...[a, c].map((x, j) => [x, j]).filter(([, j]) => (j ? 1 : -1) !== e).map(([x, j]) => [[[x, y, zi], [x, y, zo], [x, y - .186, zo], [x, y - .186, zi]], C('#6f675b'), 0, [j ? 1 : -1, 0, 0]])], 0, 'concrete', .6);
      if (e) { const len = D - 2 * R; b.group(e * xs, F - .12 - (F - .12) + F, zc, e * H2, () => piece(s, 'eave', 0, 0, 0, { s: [len, 1, 1] })); }
      if (rnd(i, 6) > .4) piece(s, 'motelshell/patch', s.x + (rnd(i, 7) - .5) * .5, y, zc + 3 * (rnd(i, 8) - .5), { ry: .2 * (rnd(i, 9) - .5), s: [.7 + .6 * rnd(i, 10), 1, .8 + 1.1 * rnd(i, 11)], wear: .6 }); if (Math.abs(s.x + 1.42) < s.w / 2) piece(s, 'filldecor/cowl', -1.42, y, zk + .5, { s: 1.4 }); if (Math.abs(s.x - 2.9) < s.w / 2) piece(s, 'motelshell/ventpipe', 2.9, y, zb + 2);
    }
    const q = P.eave, [r0, r1] = P.rims, back = r0.z < r1.z ? r0 : r1; b.group(0, F, zF, 0, () => { piece(q, 'eave', 0, 0, 0, { s: [2 * x0, 1, 1] }); piece(q, 'neon', 0, 0, 0, { s: [2 * x0, 1, 1] }); for (const e of [-1, 1]) for (const n of ['eave_f', 'neon_f']) piece(q, n, e * xs, 0, 0, { mirror: e < 0 }); });
    b.group(0, F, zB, PI, () => { piece(back, 'eave', 0, 0, 0, { s: [2 * x0, 1, 1] }); for (const e of [-1, 1]) piece(back, 'eave_b', e * xs, 0, 0, { mirror: e < 0 }); });
  }
  /* ---------- the awning along the whole front and round its ends: stripes, each on the wall behind it ---------- */
  function awning() {
    const L = solid(P.walls).filter(s => Math.cos(s.ry) > .9 && s.y + s.h > F + 2.8).sort((a, c) => a.x - c.x), x0 = W / 2 - R, n = 27, w = 2 * x0 / n, t = i => ({ ...tint, one: i % 2 ? CREAM : ACC }), wear = { ...WEAR, sheet: .3 }; for (let i = 0; i < n; i++) { const x = -x0 + w * (i + .5), s = L.find(s => Math.abs(s.x - x) <= s.w / 2 + .001); piece(s, 'stripe', x, F, zf, { s: [w, 1, 1], tint: t(i + 1), wear }); }
    for (const e of [-1, 1]) for (let i = 0; i < 5; i++) piece(e < 0 ? L[0] : L.at(-1), 'stripe_' + i, e * W / 2, F, zf, { mirror: e < 0, tint: t(i), wear });
  }
  /* ---------- the sign on the roof, the one at the road, what is written on the edge ---------- */
  function signs() {
    const s = P.sign; on(s, () => { piece(s, 'sign', 0, 0, 0); piece(s, 'cup', 0, 0, 0); const [n, y] = { DINER: ['w_diner', .36], EAT: ['w_eat', .24], 'HOT SOUP': ['w_soup', .48] }[P.name]; piece(s, n, .34, y, .044); });
    on(P.mast, () => piece(P.mast, 'mast', 0, 0, 0)); b.mould('fillshell/pad', P.mast.x, P.mast.y, P.mast.z, { wear: .6, fr: -1 }); on(P.board, () => { piece(P.board, 'board', 0, 0, 0); for (const r of [0, PI]) b.group(0, 0, 0, r, () => b.sign('FOOD', 1.9, .86, 0, .12, .074, { bg: null, fg: '#fff1cf', lit: true })); });
    b.sign('BREAKFAST AT ANY TIME OF DAY', 2.7, .155, -3.2, F + 3.13, zf + .368, { bg: null, fg: CREAM }); b.sign('OPEN UNTIL THE PIE IS GONE', 2.45, .155, 3.3, F + 3.13, zf + .368, { bg: null, fg: CREAM });
  }
  /* ---------- in the rooms ---------- */
  function rooms() {
    const e = .2, B = [{ k: 'hall', b: [-W / 2 + e, W / 2 - e, zx + .06, zf - e] }, { k: 'wc', b: [-W / 2 + e, -3.26, zk, zx - .06] }, { k: 'cook', b: [-3.14, 2.69, zk, zx - .06] }, { k: 'store', b: [2.81, W / 2 - e, zk, zx - .06] }], WHITE = C('#ddd8c8'), PALE = mix(ACC, '#e6ecdf', .62);
    b.in(() => { for (const [l, sides] of [[solid(P.walls), [1]], [solid(P.inner), [0, 1]]]) for (const s of l) for (const side of sides) for (const { k: kind, b: Q } of B) {
      const ry = s.ry + side * PI, co = Math.cos(ry), si = Math.sin(ry), lie = Math.abs(co) > .5, fx = s.x + si * (s.d / 2 + .1), fz = s.z + co * (s.d / 2 + .1); if (lie ? fz < Q[2] || fz > Q[3] : fx < Q[0] || fx > Q[1] || s.z < Q[2] - .3 || s.z > Q[3] + .3) continue;      // it looks into another room
      const k = lie ? co : -si, [r0, r1] = lie ? Q : [Q[2], Q[3]], o = lie ? s.x : s.z, m = [(r0 - o) / k, (r1 - o) / k].sort((p, q) => p - q), z = s.d / 2;
      const put = (lo, hi, f, gap) => { for (const [a, c, y0, y1] of rows(s, l, lo, hi, gap)) { const [l0, l1] = side ? [-c, -a] : [a, c], p0 = Math.max(l0, m[0]), p1 = Math.min(l1, m[1]); if (p1 - p0 > .04) f(p0, p1, y0, y1); } }, box = (a, c, y0, y1, k, h) => [[[a, y0], [c, y0], [c, y1], [a, y1]], k, h], bar = (n, lo, y = 0, gap = .06) => put(lo, lo + .02, (a, c) => piece(s, n, (a + c) / 2, y, z, { s: [c - a, 1, 1] }), gap);
      b.group(s.x, F, s.z, ry, () => {
        const foot = s.y < F + .1, high = s.y + s.h > F + 2.7;
        if (kind === 'hall') {
          put(.1, .76, (a, c, y0, y1) => skin(s.fr, [box(a, c, y0, y1, ACC, .010)], z, 'sheet', .22)); if (foot) { bar('skirt', .05); bar('dado', .79); } if (high) bar('cove', 2.7, 0, 0);
          if (lie && co > .5) put(.90, 2.62, (a, c, y0, y1) => { a = Math.max(a, -3.14 - s.x); c = Math.min(c, 1.44 - s.x); if (c - a < .1) return; const g = CHROME.clone().multiplyScalar(.62), q = [box(a, c, y0, y1, g, .008)], n = Math.max(1, Math.round((c - a) / .30)), w = (c - a) / n, v = Math.max(1, Math.round((y1 - y0) / .30)), h = (y1 - y0) / v, shine = [1, .78, .74, .88].map((t, i) => (i > 1 ? up_(CHROME) : CHROME.clone()).multiplyScalar(t * .92));      // behind the bar: steel, quilted
            const pad = (X, Y) => { const p = [[X - w * .47, Y, .010], [X, Y - h * .47, .010], [X + w * .47, Y, .010], [X, Y + h * .47, .010]]; for (const [i, j, t, N] of [[2, 3, 0, [.28, .28, 1]], [3, 0, 1, [-.28, .28, 1]], [0, 1, 2, [-.28, -.28, 1]], [1, 2, 3, [.28, -.28, 1]]]) q.push([[p[i], p[j], [X, Y, .026]], shine[t], 0, N]); }; if (v > 1) { for (let i = 0; i < n; i++) for (let j = 0; j < v; j++) pad(a + w * (i + .5), y0 + h * (j + .5)); for (let i = 1; i < n; i++) for (let j = 1; j < v; j++) pad(a + w * i, y0 + h * j); } skin(s.fr, q, z, 'bare', .02); });
          return;
        }
        if (kind === 'store') return; const t = kind === 'wc' ? PALE : WHITE, top = kind === 'wc' ? 1.38 : 1.68;
        put(0, top - .15, (a, c, y0, y1) => skin(s.fr, [box(a, c, y0, y1, t, .010)], z, 'tile', .3)); put(top - .15, top, (a, c, y0, y1) => skin(s.fr, [box(a, c, y0, y1, ACC, .010)], z, 'tile', .3)); bar('cap', top + .002, top); if (foot) bar('skirt', .05);
      });
    } });
  }
  /* ---------- ceilings: plates of enamel, strips of steel where they meet ---------- */
  function ceilings() {
    b.in(() => { for (const [i, s] of P.plates.entries()) { const a = Math.max(-W / 2 + .2, s.x - s.w / 2 - .004), c = Math.min(W / 2 - .2, s.x + s.w / 2 + .004), y = F + H - .012, q = (a, c, e, d, k, h) => [[[a, h, c], [e, h, c], [e, h, d], [a, h, d]], k, 0, [0, -1, 0]], l = [], m = []; for (let j = 0; j < 6; j++) { const z0 = lerp(zk, zf - .2, j / 6), z1 = lerp(zk, zf - .2, (j + 1) / 6); l.push(q(a, z0, c, z1, up_('#efe8d6').multiplyScalar(.93 + .1 * rnd(i, j + 22)), y)); if (j) m.push(q(a, z0 - .018, c, z0 + .018, up_('#a9a69b'), y - .008)); } for (const x of [s.x - s.w / 2 + .02, s.x + s.w / 2 - .02]) m.push(q(x - .02, zk, x + .02, zf - .2, up_('#a9a69b'), y - .012)); skin(s.fr, l, 0, 'plain', .22); skin(s.fr, m, 0, 'bare', .15); } });
  }
  /* ---------- floors: black and cream where one eats, red clay in the kitchen ---------- */
  function floors() {
    const y = F + .022, L = {}, rect = (k, a, c, e, d, t, h = 0) => (L[k] ||= []).push([[[a, y + h, c], [e, y + h, c], [e, y + h, d], [a, y + h, d]], t, 0, [0, 1, 0]]), x0 = -W / 2 + .2, x1 = W / 2 - .2, z1 = zf - .2, za = zx + .06, zd = zx - .06, BLACK = C('#24252a'), PALE = C('#dcd3bc'), sure = (i, j, s) => hash(i, j, seed + s);
    rect('plastic', x0, za, x1, z1, DEEP); rect('plastic', -5.4, -6.75, 5.4, -2.70, PALE, .004); for (let i = 0; i < 24; i++) for (let j = 0; j < 9; j++) { const a = -5.4 + i * .45, c = -6.75 + j * .45, n = vnoise(i * .8 + seed % 70, j * .8, 17); if ((i + j) % 2) rect('plastic', a + .002, c + .002, a + .448, c + .448, BLACK.clone().multiplyScalar(.85 + .5 * sure(i, j, 1)), .009); else if (n > .62) rect('plastic', a + .002, c + .002, a + .448, c + .448, PALE.clone().multiplyScalar(.80 + .1 * sure(i, j, 2)), .009); if (n > .86) rect('concrete', a + .004, c + .004, a + .446, c + .446, C('#8d8371').multiplyScalar(.9 + .2 * sure(i, j, 3)), .014); }      // some have gone
    rect('tile', -3.14, zk, 2.69, zd, C('#a5553a')); for (let i = 0; i < 16; i++) { const a = Math.floor(lerp(-20, 16, sure(i, 1, 4))), c = Math.floor(lerp(-65, -48, sure(i, 2, 4))); rect('tile', a * .15, c * .15, a * .15 + .15, c * .15 + .15, C('#a5553a').multiplyScalar(.62 + .8 * sure(i, 3, 4)), .005); } rect('plain', -.75, -8.55, -.15, -8.25, C('#1c1a18'), .006); for (let i = 0; i < 7; i++) rect('bare', -.73 + i * .084, -8.53, -.73 + i * .084 + .045, -8.27, CHROME.clone().multiplyScalar(.6), .012);
    rect('tile', x0, zk, -3.26, zd, C('#d9d4c4')); for (let i = -35; i < -22; i++) for (let j = -65; j < -47; j++) if (((i % 4) + 4) % 4 === (((j % 4) + 4) % 4 > 1 ? 2 : 0) && j % 2 === 0) rect('tile', i * .15, j * .15, i * .15 + .15, j * .15 + .15, ACC, .006);
    rect('concrete', 2.81, zk, x1, zd, C('#a09681')); rect('plain', 2.81, -8.6, x1, -8.586, C('#1a1510'), .006);
    for (const [x, w] of [[-4.3, .98], [1.95, .98]]) rect('bare', x - w / 2, zx - .09, x + w / 2, zx + .09, CHROME.clone().multiplyScalar(.7), .012); rect('bare', 2.66, -9.14, 2.84, -8.16, CHROME.clone().multiplyScalar(.7), .012); b.in(() => { for (const k in L) skin(-1, L[k], 0, k, { plastic: .5, tile: .5, concrete: .6, plain: .5, bare: .3 }[k]); });
  }
  /* ---------- the bar, the hood, what hangs on the walls ---------- */
  function inside() {
    const paper = { bg: CREAM, fg: '#3a3b34' };
    P.clock = solid(P.inner).find(s => Math.cos(s.ry) > .9 && Math.abs(s.z - zx) < .1 && Math.abs(s.x + 2.75) < s.w / 2);
    b.in(() => {
      on(P.bar, () => piece(P.bar, 'bar', 0, 0, 0, { s: [1, 1.185 / 1.12, 1] })); on(P.clock, () => piece(P.clock, 'clock', -2.75 - P.clock.x, F + 2.30 - P.clock.y, P.clock.d / 2 + .03, { tint: { ...tint, line: '#f4ecd6' } })); on(P.top, () => piece(P.top, 'bartop', 0, 0, 0)); on(P.hood, () => piece(P.hood, 'hood', 0, 0, 0));
      const over = solid(P.inner).filter(s => s.y > F + 1.5 && Math.abs(s.z - zx) < .1 && Math.abs(s.x + .9) < 1.35).sort((a, c) => a.x - c.x), M = [['COFFEE', '.50'], ['EGGS', '.90'], ['BEANS', '1.40'], ['SOUP', '1.20'], ['PIE', '1.10'], ['SEE COOK', '-']];
      over.forEach((s, i) => { b.box(s.w, .56, .035, hex(CHROME.clone().multiplyScalar(.55)), s.x, F + 2.155, zx + .078, { fr: s.fr, surf: 'bare', wear: .1 }); b.sign((g, w, h) => { g.fillStyle = '#f3ead0'; g.fillRect(0, 0, w, h); g.fillStyle = acc; g.fillRect(0, 0, w, h * .16); g.textBaseline = 'middle'; M.slice(i * 3, i * 3 + 3).forEach(([t, p], j) => { const y = h * (.32 + j * .25), gone = (b.seed + j + i) % 5 === 0; g.font = `900 ${h * .19}px "Arial Narrow",Impact,sans-serif`; g.fillStyle = '#2b2a28'; g.textAlign = 'left'; g.fillText(t, w * .06, y, w * .6); g.textAlign = 'right'; g.fillStyle = acc; g.fillText(p, w * .94, y, w * .25); if (gone) { g.fillStyle = '#2b2a28'; g.fillRect(w * .04, y - h * .012, w * .62, h * .024); } }); }, s.w - .05, .50, s.x, F + 2.185, zx + .066, {}); });
      b.sign((g, w, h) => { g.fillStyle = CREAM; g.fillRect(0, 0, w, h); g.fillStyle = acc; g.fillRect(w * .05, h * .04, w * .9, h * .60); g.fillStyle = '#d8a04e'; g.beginPath(); g.moveTo(w * .14, h * .50); g.quadraticCurveTo(w * .5, h * .12, w * .86, h * .36); g.lineTo(w * .86, h * .50); g.fill(); g.fillStyle = '#6a2b2a'; g.fillRect(w * .14, h * .46, w * .72, h * .07); g.fillStyle = '#b87f38'; g.fillRect(w * .14, h * .52, w * .72, h * .03); g.fillStyle = '#2b2a28'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `italic 700 ${h * .125}px Georgia,serif`; g.fillText('Pie of the day', w / 2, h * .75, w * .88); g.font = `900 ${h * .075}px "Arial Narrow",Arial,sans-serif`; g.fillText('THE DAY WAS IN MARCH', w / 2, h * .89, w * .86); }, .74, .96, 4.25, F + 1.34, zx + .050, { ...paper });
      b.sign('PLEASE DO NOT\nFEED THE COOK', .60, .34, -5.478, F + 1.55, zf - 3.6, { ry: H2, ...paper }); b.sign('EMPLOYEES WASH THEIR HANDS\nGUESTS WASH THE DISHES', .60, .28, -2.78, F + 1.80, zk - .016, { ...paper }); b.sign('WASHROOM', .62, .15, -4.3, F + 2.22, zx + .046, { bg: null, fg: hex(DEEP) });
    });
  }
  /* ---------- the ground: one skin from the house to the road. What it looks like: filling/court.js, kind 'motel' (lanes, places to park) ---------- */
  function ground() {
    const X = 11, z0 = zf - .02, { road, off, roadW } = b.ctx, end = x => { const r = road(x); return (Math.abs(r - off) < 5 ? r : off) - roadW / 2 + .6; }, NX = 18, NZ = 14, pos = [], col = [], Y = [], I = [], k = C('#625c53');
    const cars = [[-4.9, .6], [-2.2, .5], [.4, .9], [3.1, .5], [5.6, .7]].map(([x, k], i) => [x + .3 * (rnd(i, 81) - .5), 3.0 + .8 * rnd(i, 82), .55 + .3 * rnd(i, 83), k]);      // where they stood and dripped
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
      const x = -X + 2 * X * i / NX, ze = end(x), z = lerp(z0, ze, Math.pow(j / NZ, 1.12)), ax = Math.abs(x), n1 = vnoise(x * .31 + seed, z * .31, 5), n2 = vnoise(x * .9 + seed, z * .9, 8), zr = ze - z, before = sm(3, 1.6, Math.abs(x - 4.5)) * sm(5, 2.5, z);      // before: where the door is, somebody sweeps
      let rim = Math.max(0, X - ax - 2.2 * vnoise(z * .34 + seed, Math.sign(x), 3)); if (ax > W / 2 - .3) rim = Math.min(rim, Math.max(0, (z - z0 - .1) * .9 - .8 * n1 * sm(0, 1.5, z - z0)));
      let sand = sm(2.3, .6, rim) * (.75 + .5 * n1); sand = Math.max(sand, sm(2.4, .4, zr) * (.35 + .45 * n1), sm(.74, 1, n1) * .6, sm(1.1, 0, z - z0) * (.25 + .45 * n2), sm(1.2, .35, Math.hypot(x - P.mast.x, z - P.mast.z)) * (.45 + .35 * n2)) * (1 - .6 * before); sand *= 1 - .5 * sm(2.5, 1, Math.abs(z - 8.2)) * sm(1.5, 3, rim);
      let oil = 0; for (const [a, c, r, q] of cars) oil = Math.max(oil, q * .74 * sm(r * 1.5, 0, Math.hypot(x - a, z - c)));
      pos.push(x, Math.max(-.6, P.ground(x, z)) + .045, z); col.push(k.r, k.g, k.b, sm(0, 2.2, rim)); Y.push(Math.max(0, sand), oil, clamp(sm(6, 0, z - z0) * .35 + n2 * .35), seed % 97); if (i && j) { const o = pos.length / 3 - 1, u = o - NX - 1; I.push(u - 1, o - 1, o, u - 1, o, u); }
    }
    const g = new T.BufferGeometry(); for (const [k, l, n] of [['position', pos, 3], ['color', col, 4], ['aY', Y, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, n)); g.setIndex(I); g.computeVertexNormals(); b.raw(g, 0, 0, 0, { m: 'carpark' });
  }
  // what the helpers made with a surface of the old kind would be calls of their own
  function gather() { for (const [a, c] of [['in', 'fabin'], ['out', 'fab'], ['metal', 'fab']]) { for (const g of b.kits[a] || []) (b.kits[c] ||= []).push(weave(g, a === 'metal' ? 'bare' : 'steel', .3)); delete b.kits[a]; } }
  /* ---------- hundreds of metres away: plain boxes (the walls are there already) ---------- */
  function far() {
    for (const s of P.plates) b.far(s.w, .2, s.d, '#a49b8b', s.x, s.y, s.z); b.far(W + .24, .3, .1, ACC, 0, F + 3.02, zf + .34); b.far(W + .24, .2, .1, '#b9bdbb', 0, F + 3.28, zf + .34); b.far(W, .18, .7, ACC, 0, F + 2.45, zf + .36); const s = P.sign, q = P.board; b.far(4, 1.2, .12, mix(ACC, '#151a1a', .5), s.x, s.y + .1, s.z); b.far(2.3, .5, .1, '#fff1cf', s.x + .3, s.y + .4, s.z + .08); b.far(.8, .7, .12, CREAM, s.x - 1.9, s.y + .2, s.z + .1);
    b.far(.15, 5, .15, CREAM, P.mast.x, 0, P.mast.z); b.far(2.4, 1.1, .24, mix(ACC, '#151a1a', .4), q.x, q.y, q.z, { ry: q.ry });
  }
}
