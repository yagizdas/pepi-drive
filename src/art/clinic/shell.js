// The hospital: how it looks (pieces modelled in tools/forge/make/site_clinic.py). What one bumps into: art/clinic.js. No solids and no dice in here. This file must not import buildings.js, homes.js or clinic.js (they import it).
import * as T from 'three'; import { weave } from '../fabric.js'; import { hash, vnoise, clamp, lerp, PI } from '../../lib.js';
export const SURF = { out: 'plaster', in: 'plaster', floor: 'plain', wear: .30, wi: .16, wf: .3 };
const S = 'clinic/', H2 = PI / 2, R = .62, RO = .87, C = k => new T.Color(k), dim = (c, k) => C(c).multiplyScalar(k), mix = (a, b, k) => C(a).lerp(C(b), k), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, solid = l => l.filter(s => s.k !== 'glass');
const WHITE = '#e9e3d2', RED = '#b5352a', accent = g => { const q = C(g), m = (q.r + q.g + q.b) / 3; for (const k of 'rgb') q[k] = Math.max(.01, m + (q[k] - m) * 1.45); return q; };

// what looks down gets its light from the sand and would be orange
const up_ = c => { const q = C(c); q.g *= 1.16; q.b *= 1.45; return q; };

/* ---------- round an opening. Walls break, so every side is a piece of its own that leaves with the wall it is fixed to (the numbers as in filling/fittings.js) ---------- */
export const frame = g => (b, q) => {
  const { x, y, w, h, t, glass, door } = q, L = b.solids.length, over = L - 1, left = L - (y > 0 ? 3 : 2), right = L + (glass ? 1 : 0), k = t / .2, acc = accent(g), wing = door === 'wood', wear = { steel: .36, bare: .2, wood: .3, concrete: .4 }, both = t < .15;
  const put = (n, X, Y, s, fr, o) => b.mould(n, X, Y, 0, { s, fr, wear, tint: { iron: WHITE, trim: door ? acc : WHITE }, ...o }), two = (n, ...a) => { both ? b.in(() => put(n + '_o', ...a)) : put(n + '_o', ...a); b.in(() => put(n + '_i', ...a)); };
  if (glass) {
    for (const s of [-1, 1]) two('workfit/win_post', x + s * w / 2, y, [1, h + .022, k], s < 0 ? left : right, { mirror: s < 0 }); two('workfit/win_head', x, y + h, [w - .06, 1, k], over); two('workfit/win_sill', x, y, [w + .10, 1, k], L - 2);
    const [n, a, c] = both ? w > 2 ? ['part', 2.4, 1.15] : ['part1', 1.2, 1.15] : w > 4 ? ['ward', 4.2, 1.15] : w > 2.2 ? ['wait', 2.6, 1.4] : w > 1 ? ['room', 2, 1.15] : ['bath', .9, .6], sash = () => b.mould(S + 'sash_' + n, x, y, 0, { s: [w / a, h / c, 1], tint: { sash: WHITE }, wear: { steel: .34, bare: .3 }, fr: L }); both ? b.in(sash) : sash(); return;      // goes with the glass
  }
  if (wing) {                                                          // that door stands in two walls back to back, both its sides are in rooms
    const o = { tint: { trim: dim(acc, 1.1) } }; for (const [e, n] of [['o', 'casinofit/deep_'], ['i', 'casinofit/door_']]) b.in(() => { for (const s of [-1, 1]) put(n + 'post_' + e, x + s * w / 2, y, [1, h, k], s < 0 ? left : right, { ...o, mirror: s < 0 }); put(n + 'head_' + e, x, y + h, [w - .092, 1, k], over, o); });
    b.in(() => put('casinofit/threshold', x, y, [w - .088, 1, k], -1)); return;
  }
  for (const s of [-1, 1]) two('fillfit/door_post', x + s * w / 2, y, [1, h + .04, k], s < 0 ? left : right, { mirror: s < 0 }); two('fillfit/door_head', x, y + h, [w - .092, 1, k], over); put('fillfit/step', x, y, [w - .088, 1, k], -1);
};

export function draw(b, P) {
  const { F, H, W, D, zf, zb, zc, X2, z2, W2, D2, H2: HW } = P, seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), zw = z2 + D2 / 2, xl = X2 - W2 / 2;
  const ACC = accent(P.g), LEAF = mix(ACC, '#e0ecdc', .36), ICE = mix(ACC, '#e9f6f0', .80), WALL = C(P.w), CREAM = C(WHITE);
  const wear = { plaster: .30, tile: .3, concrete: .4, sheet: .36, steel: .4, plain: .3, bare: .25, plastic: .3, wood: .3 }, tint = { trim: ACC, line: CREAM, red: RED, steel: CREAM, wall: WALL, tile: ACC, cap: '#cfc4aa', slab: '#b9b0a0', ice: ICE, dark: dim(ACC, .62), cove: '#e6dfca', top: dim(ACC, .8), cloth: '#a9cdb9', soff: up_('#efe7d4') }, O = { tint, wear };
  // every piece belongs to a solid s and leaves with it
  const on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould(n.includes('/') ? n : S + n, x, y, z, { ...O, ...o, fr: s.fr });
  b.slabs[0].k = b.slabs[1].k = (x, z) => clamp((z > 0 ? 3.0 - z : 1) / 1.6);      // no drift of sand against the front: the sand there is in the picture of the ground
  corners(); walls(); roofs(); porch(); signs(); rooms(); ceilings(); floors(); inside(); ground(); far(); gather();

  /* ---------- faces: l: [[corners [x, y] or [x, y, z], colour or a list of them, how far out, normal], ...], turned the right way round ---------- */
  function skin(fr, l, z, surf, wear = .3, grain) {
    if (!l.length) return; const p = [], n = [], c = []; for (const [q, k, h = 0, N = [0, 0, 1]] of l) {
      const u = q.map(v => [v[0], v[1], v[2] ?? h]), e = i => u[i].map((v, m) => v - u[0][m]), a = e(1), d = e(2), up = (a[1] * d[2] - a[2] * d[1]) * N[0] + (a[2] * d[0] - a[0] * d[2]) * N[1] + (a[0] * d[1] - a[1] * d[0]) * N[2] > 0;
      for (let i = 1; i < u.length - 1; i++) for (const j of up ? [0, i, i + 1] : [0, i + 1, i]) { const t = Array.isArray(k) ? k[j] : k; p.push(...u[j]); n.push(...N); c.push(t.r, t.g, t.b); } }
    const g = new T.BufferGeometry(); for (const [k, v] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new T.Float32BufferAttribute(v, 3)); b.raw(g, 0, 0, z, { surf, wear, grain, fr });
  }
  /* ---------- walls: what part of one is free, in its own measures and over the floor ---------- */
  // rows of [x0, x1, y0, y1] between lo and hi: beside an opening e short of it
  function rows(s, l, lo, hi, e = .05) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), y0 = s.y - F, y1 = y0 + s.h, over = y0 > .1, under = !over && l.some(q => q !== s && q.y > F + .1 && Math.hypot(q.x - s.x, q.z - s.z) < .03), g = .05; if (over || under) { const a = Math.max(lo, over ? y0 + g : 0), d = Math.min(hi, under ? y1 - g : y1); return d - a > .02 ? [[-s.w / 2, s.w / 2, a, d]] : []; }
    const at = (q, k) => [q.x + k * q.w / 2 * c, q.z + k * q.w / 2 * n], gap = [-1, 1].map(k => { const [X, Z] = at(s, k), q = l.find(q => q.y > F + .1 && [-1, 1].some(j => { const p = at(q, j); return Math.hypot(p[0] - X, p[1] - Z) < .03; })); if (!q) return null; const u = l.find(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03); return [u ? u.h - g : -1, q.y - F + g, e]; });
    const ys = [lo, hi, ...gap.flatMap(q => q ? [q[0], q[1]] : []).filter(y => y > lo && y < hi)].sort((a, d) => a - d), r = []; for (let i = 1; i < ys.length; i++) { const m = (ys[i] + ys[i - 1]) / 2, [a, d] = gap.map(q => q && m > q[0] && m < q[1] ? q[2] : 0); if (ys[i] - ys[i - 1] > .01) r.push([-s.w / 2 + a, s.w / 2 - d, ys[i - 1], Math.min(ys[i], y1)]); } return r;
  }
  // the corners are round: the boxes of the walls end where the bend begins, inside they stay square
  function corners() {
    const cut = (x, z, side) => { for (const k of ['fab', 'fabin']) for (const g of b.kits[k] || []) { const s = b.solids[g.fr]; if (!s || s.k === 'glass' || g.name) continue; const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const X = (x - p.getX(i)) * side, Z = z - p.getZ(i); if (X > .25 || Z > .25) continue; if (Math.abs(s.q[1]) < .01 && s.p[2] > z - .15 && Math.abs(s.p[2] - z + .1) < .02) { if (X < .01) p.setX(i, x - side * (k === 'fab' ? R : Z > .15 ? .2 : .30)); } else if (Math.abs(s.p[0] - x + side * .1) < .02 && Z < .21) p.setZ(i, z - (k === 'fab' ? R : X > .15 ? .2 : .30)); } } };
    cut(W / 2, zf, 1); cut(-W / 2, zf, -1); cut(xl, zw, -1);
  }
  // outside: glazed tiles at the foot, a ledge over the windows, three lines
  function walls() {
    for (const [L, h, big] of [[solid(P.walls), H, 1], [solid(P.walls2), HW, 0]]) for (const s of L) {
      const co = Math.cos(s.ry), si = Math.sin(s.ry), side = co > .9 ? 'f' : co < -.9 ? 'b' : si > 0 ? 'r' : 'l'; if (!big && side === 'r') continue; const along = side === 'f' || side === 'b', at = along ? s.x : s.z, k = along ? co : -si, x0 = big ? -W / 2 : xl, x1 = big ? W / 2 : -W / 2, z1 = big ? zf : zw, foot = s.y < F + .1, top = s.y + s.h > F + h;
      const run = (n, lo, hi, out, e, no) => { const lim = { f: big ? [x0 + R, x1 - R] : [x0 + R, x1], b: big ? [x0, x1 + out] : [x0 - out, x1], r: [zb, z1 - R], l: [big ? zw : zb, z1 - R] }[side]; for (const [a, c] of rows(s, L, lo, hi, e)) { let u = [at + k * a, at + k * c].sort((p, q) => p - q); if (Math.abs(u[0] - lim[0]) < .25) u[0] = lim[0]; if (Math.abs(u[1] - lim[1]) < .25) u[1] = lim[1]; u = [Math.max(u[0], lim[0]), Math.min(u[1], lim[1])]; for (const [p, q] of no ? [[u[0], Math.min(u[1], no[0])], [Math.max(u[0], no[1]), u[1]]] : [u]) if (q - p > .03) piece(s, n, ((p + q) / 2 - at) / k, 0, s.d / 2, { s: [q - p, 1, 1] });
        if (side === 'b' && n !== 'lines') for (const e of [0, 1]) if (big ? e : !e) if (Math.abs(u[e] - lim[e]) < .01) piece(s, n + '_end', (lim[e] - at) / k, 0, s.d / 2, { mirror: (e ? 1 : -1) * k < 0 }); } };
      b.group(s.x, F, s.z, s.ry, () => {
        if (foot) run('base', .05, .07, .052, .045); if (top) { run('brow', 2.45, 2.54, .225, 0); run('lines', 2.64, 2.80, .018, 0, big && side === 'f' ? [-3.1, .9] : null); }
        if (side !== 'f') return; for (const e of [-1, 1]) if (Math.abs(s.x + e * s.w / 2 - (e < 0 ? x0 : x1)) < .02 && (big || e < 0)) { const o = { mirror: e < 0 }, X = e * s.w / 2, z = s.d / 2; piece(s, 'wall_r', X, 0, z, { ...o, s: [1, h + .09, 1] }); for (const n of ['base_r', 'brow_r', 'lines_r']) piece(s, n, X, 0, z, o); if (big && e > 0) piece(s, 'blocks_r', X, 0, z, o); }
      });
      if (big && side === 'r' && s.w > 2 && s.z < zc) on(s, () => piece(s, 'motelshell/downpipe', s.z - zb - .55, 0, s.d / 2, { s: [1, 1.14, 1], tint: { steel: dim(CREAM, .8) } })); if (!big && side === 'l') on(s, () => piece(s, 'motelshell/downpipe', -s.w / 2 + .5, 0, s.d / 2, { s: [1, 1.05, 1], tint: { steel: dim(CREAM, .8) } }));
    }
  }
  /* ---------- roofs, and the low walls round them ---------- */
  function roofs() {
    const arc = (x, z, r, a) => Array.from({ length: 7 }, (_, i) => { const t = a + H2 * i / 6; return [x + r * Math.cos(t), z + r * Math.sin(t)]; }), FELT = C('#8c8477'), SOFF = up_('#efe7d4');
    for (const [Q, big, h] of [[P.roof, 1, H], [P.roof2, 0, HW]]) {
      const x0 = (big ? -W / 2 : xl) - .25, x1 = big ? W / 2 + .25 : -W / 2, z0 = zb - .25, z1 = (big ? zf : zw) + .25, y = F + h, s = Q.slab, [back, left, front, right] = Q.lips, n = big ? 'lip' : 'liplow', xe = big ? x1 : -W / 2 - .25;
      const o = [[x0, z0], ...arc(x0 + RO, z1 - RO, RO, PI).map(([x, z]) => [x, 2 * (z1 - RO) - z]), ...(big ? arc(x1 - RO, z1 - RO, RO, H2).map(([x, z]) => [2 * (x1 - RO) - x, z]) : [[x1, z1]]), [x1, z0]];
      skin(s.fr, [[o.map(([x, z]) => [x, y + .198, z]), FELT, 0, [0, 1, 0]]], 0, 'concrete', .6); skin(s.fr, [[o.map(([x, z]) => [x, y, z]), SOFF, 0, [0, -1, 0]]], 0, 'plain', .3);
      const side = (ry, x, z, len, lip, l2 = len, mid = 0) => b.group(x, y, z, ry, () => { piece(s, 'edge', mid, 0, 0, { s: [len, 1, 1] }); piece(lip, n, 0, .2, 0, { s: [l2, 1, 1] }); });
      const a = x0 + RO, e = big ? x1 - RO : xe; side(0, (a + e) / 2, z1, (big ? e : x1) - a, front, e - a, big ? 0 : .125); side(-H2, x0, (z0 + z1 - RO) / 2, z1 - RO - z0, left); if (big) side(H2, x1, (z0 + z1 - RO) / 2, z1 - RO - z0, right);
      { const a = x0 - .055, e = big ? x1 + .055 : xe; side(PI, (a + e) / 2, z0, e - a, back); b.group((a + e) / 2, y, z0, PI, () => { if (big) for (const k of [-1, 1]) piece(back, 'lip_end', k * (e - a) / 2, .2, 0, { mirror: k < 0 }); }); }
      for (const k of big ? [-1, 1] : [-1]) b.group(k < 0 ? x0 : x1, y, z1, 0, () => { piece(s, 'edge_r', 0, 0, 0, { mirror: k < 0 }); piece(front, n + '_r', 0, .2, 0, { mirror: k < 0 }); });
      for (let i = 0; i < (big ? 4 : 2); i++) piece(s, 'motelshell/patch', lerp(x0 + 1.2, x1 - 1.2, rnd(i, 7 + big)), y + .199 + i * .013, lerp(z0 + 1, z1 - 1.6, rnd(i, 8 + big)), { ry: .2 * (rnd(i, 9) - .5), s: [.8 + 1.2 * rnd(i, 10), 1, .9 + 1.2 * rnd(i, 11)], wear: .6 });
    }
    piece(P.roof.slab, 'filldecor/cowl', 3.6, F + H + .2, zc, { s: 1.5 }); piece(P.roof2.slab, 'motelshell/ventpipe', X2 - .8, F + HW + .2, zb + 1.2);
  }
  /* ---------- the way in ---------- */
  function porch() {
    on(P.canopy, () => piece(P.canopy, 'canopy', 0, 0, 0)); for (const s of P.legs) on(s, () => piece(s, 'leg', 0, .02, 0)); for (const s of P.rails) on(s, () => piece(s, 'rail', 0, 0, 0)); b.group(P.ramp.x, 0, zf + .06, 0, () => piece(P.ramp, 'ramp', 0, 0, 0));
  }
  /* ---------- the fin with the cross, the long sign, the tall one at the road ---------- */
  function signs() {
    on(P.fin, () => { piece(P.fin, 'fin', 0, 0, 0, { tint: { ...tint, wall: '#fff8e6' }, wear: { ...wear, plaster: .18 } }); piece(P.fin, 'cross', 0, 1.30, .12); }); for (const s of P.posts) on(s, () => piece(s, 'prop_', 0, 0, 0)); on(P.board, () => {
      piece(P.board, 'board', 0, 0, 0); const k = 1.12, wide = { H: .40, O: .50, S: .38, P: .40, I: .105, T: .40, A: .45, L: .34 }, word = 'HOSPITAL', gap = .115; let x = -.16 - ([...word].reduce((a, c) => a + wide[c], 0) + gap * 7) * k / 2; for (const c of word) { piece(P.board, 'l_' + c, x, .118, .060, { s: [k, k, 1] }); x += (wide[c] + gap) * k; } });
    on(P.mast, () => { piece(P.mast, 'mast', 0, 0, 0); b.group(0, 4.78, 0, H2, () => { piece(P.mast, 'tag', 0, 0, 0); for (const s of [0, PI]) b.group(0, .02, 0, s, () => b.sign('DAY AND NIGHT', 1.34, .26, 0, 0, .089, { bg: null, fg: '#f3ecd8' })); }); }); on(P.round, () => piece(P.round, 'round_sign', 0, 0, 0)); b.mould('fillshell/pad', P.mast.x, 0, P.mast.z, { wear: .6, fr: -1 });
    b.sign('OPEN DAY AND NIGHT\nPLEASE COME IN ALIVE', .78, .30, .42, F + 1.42, zf + .034, { bg: '#ece5d0', fg: '#' + dim(ACC, .8).getHexString(), board: '#' + ACC.getHexString() });
  }
  /* ---------- in the rooms: tiles to the height of the chest, cream above, no corner for dust under the ceiling ---------- */
  function rooms() {
    const e = .2, zm = z2 - .55, Rm = [{ k: 'hall', b: [-W / 2 + e, W / 2 - e, zb + e, zf - e] }, { k: 'doc', b: [xl + e, -W / 2 - e, zm + .06, zw - e] }, { k: 'wc', b: [xl + e, -W / 2 - e, zb + e, zm - .06] }], PAINT = C('#ece4cd'), UNDER = C('#a59a86'), TL = .15;
    b.in(() => {
      for (const [l, sides] of [[solid(P.walls), [1]], [solid(P.walls2), [1]], [solid(P.inner), [0, 1]], [solid(P.inner2), [0, 1]]]) for (const s of l) for (const side of sides) for (const { k: kind, b: B } of Rm) {
        const ry = s.ry + side * PI, co = Math.cos(ry), si = Math.sin(ry), along = Math.abs(co) > .5, fx = s.x + si * (s.d / 2 + .1), fz = s.z + co * (s.d / 2 + .1); if ((along ? fz < B[2] || fz > B[3] : fx < B[0] || fx > B[1]) || (kind === 'hall') !== (l.some(q => P.walls.includes(q)) || P.inner.includes(s))) continue;      // it looks into another room
        const k = along ? co : -si, [r0, r1] = along ? B : [B[2], B[3]], o = along ? s.x : s.z, m = [(r0 - o) / k, (r1 - o) / k].sort((p, q) => p - q), z = s.d / 2, glassy = P.inner.includes(s), hi = kind === 'hall' ? H : HW, t = kind === 'hall' ? LEAF : kind === 'wc' ? C('#e8e4d4') : mix(LEAF, '#e6dfc9', .35), dk = kind === 'wc' ? dim(ACC, 1.1) : ACC, yt = glassy ? .93 : kind === 'doc' ? 1.08 : 1.38;
        const put = (lo, hi, f, gap) => { for (const [a, c, y0, y1] of rows(s, l, lo, hi, gap)) { const [l0, l1] = side ? [-c, -a] : [a, c], p0 = Math.max(l0, m[0]), p1 = Math.min(l1, m[1]); if (p1 - p0 > .04) f(p0, p1, y0, y1); } }, box = (a, c, y0, y1, k, h) => [[[a, y0], [c, y0], [c, y1], [a, y1]], k, h], bar = (n, lo, y = 0, gap = .06) => put(lo, lo + .02, (a, c) => piece(s, n, (a + c) / 2, y, z, { s: [c - a, 1, 1], tint: { ...tint, dark: dim(ACC, .55) } }), gap);
        b.group(s.x, F, s.z, ry, () => {
          put(0, yt - TL, (a, c, y0, y1) => { skin(s.fr, [box(a, c, y0, y1, t, .010)], z, 'tile', .28);
            // some have been put back in another green, some have gone
            const odd = [], gone = [], u0 = Math.min(o + k * a, o + k * c), u1 = Math.max(o + k * a, o + k * c); for (let i = Math.ceil(u0 / TL); (i + 1) * TL <= u1; i++) for (let j = Math.ceil((y0 + F) / TL); (j + 1) * TL <= y1 + F + .001; j++) { const r = hash(i * 3 + (along ? 0 : 500) + Math.round(fx + fz), j, seed), n = vnoise(i * .30 + (along ? 9 : 40) + seed % 50, j * .36 + kind.length, 11), q = [i * TL, (i + 1) * TL].map(v => (v - o) / k).sort((p, q) => p - q), f = box(q[0] + .004, q[1] - .004, j * TL - F + .004, (j + 1) * TL - F - .004); if (n > .80 && !glassy) { f[1] = UNDER.clone().multiplyScalar(.85 + .25 * r); f[2] = .0165; gone.push(f); } else if (r > .972) { f[1] = t.clone().multiplyScalar(r > .986 ? .72 : 1.22); f[2] = .0165; odd.push(f); } }
            skin(s.fr, odd, z, 'tile', .3); skin(s.fr, gone, z, 'concrete', .5); });
          put(yt - TL, yt, (a, c, y0, y1) => skin(s.fr, [box(a, c, y0, y1, dk, .010)], z, 'tile', .28)); bar('tilecap', yt + .002, yt); if (s.y < F + .1) bar('skirt', .05, 0, .06);
          put(yt + .04, hi - .01, (a, c, y0, y1) => skin(s.fr, [box(a, c, y0, y1, PAINT, .009)], z, 'plaster', .16)); if (s.y + s.h > F + hi - .2) bar('cove', hi - .15, hi - H, 0);
        });
      }
      const s = P.inner.find(q => Math.abs(q.z + q.w / 2 - (zc + 1.2)) < .03 && q.h > 2); b.box(.20, H, .05, '#' + CREAM.getHexString(), s.x, F, zc + 1.2 + .024, { fr: s.fr, surf: 'steel', wear: .3 });      // the end of the wall between the two halves
      const q = P.aid; on(q, () => piece(q, 'aid', 0, 0, -.08));
    });
  }
  /* ---------- ceilings: plates with a dark gap between them, one has come down ---------- */
  function ceilings() {
    b.in(() => { for (const [s, x0, x1, z0, z1, y, nx, nz, no] of [[P.roof.slab, -W / 2 + .2, W / 2 - .2, zb + .2, zf - .2, F + H, 11, 7, 1], [P.roof2.slab, xl + .2, -W / 2 - .2, zb + .2, zw - .2, F + HW, 4, 5, 0]]) {
      const q = (a, c, e, d, k, h) => [[[a, h, c], [e, h, c], [e, h, d], [a, h, d]], k, 0, [0, -1, 0]], l = [], dx = (x1 - x0) / nx, dz = (z1 - z0) / nz, gone = Math.floor(rnd(1, 21) * 4) * nx + 1 + Math.floor(rnd(2, 21) * 3); skin(s.fr, [q(x0, z0, x1, z1, up_('#6f6758'), y - .006)], 0, 'plain', .5);
      for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { if (no && j * nx + i === gone + nx) continue; const stain = vnoise(i * .7 + seed, j * .7, 31); l.push(q(x0 + i * dx + .007, z0 + j * dz + .007, x0 + (i + 1) * dx - .007, z0 + (j + 1) * dz - .007, up_('#f2ecdc').lerp(up_('#c9b48c'), sm(.66, .9, stain) * .7).multiplyScalar(.95 + .06 * rnd(i, j + 22)), y - .018)); } skin(s.fr, l, 0, 'plain', .20);
    } });
  }
  /* ---------- floors ---------- */
  function floors() {
    const y = F + .022, L = {}, kit = k => L[k] ||= [], up = [0, 1, 0], rect = (k, a, c, e, d, t, h = 0) => kit(k).push([[[a, y + h, c], [e, y + h, c], [e, y + h, d], [a, y + h, d]], t, 0, up]), poly = (k, p, t, h) => kit(k).push([p.map(([x, z]) => [x, y + h, z]), t, 0, up]), edge = (k, a, c, e, d, i, t) => { rect(k, a, c, e, i[1], t); rect(k, a, i[3], e, d, t); rect(k, a, i[1], i[0], i[3], t); rect(k, i[2], i[1], e, i[3], t); };
    const DK = dim(ACC, .62), PALE = C('#d6cdb4'), SAGE = mix(ACC, '#c6d8c6', .30), x0 = -W / 2 + .2, x1 = W / 2 - .2, z0 = zb + .2, z1 = zf - .2, I = [-6.3, -10.65, 6.3, -3.45];
    edge('tile', x0, z0, x1, z1, I, DK); rect('tile', ...I, PALE); for (let i = 0; i < 28; i++) for (let j = 0; j < 16; j++) if ((i + j) % 2) { const a = I[0] + i * .45, c = I[1] + j * .45; rect('tile', a, c, a + .45, c + .45, SAGE.clone().multiplyScalar(.90 + .16 * rnd(i, j + 60)), .005); }
    for (let i = -43; i < 43; i++) for (let j = -73; j < -22; j++) { const n = vnoise(i * .34 + seed % 70, j * .34, 17); if (n > .88 && hash(i, j, seed) > .25) rect('concrete', i * .15 + .004, j * .15 + .004, i * .15 + .146, j * .15 + .146, C('#9a8f7c').multiplyScalar(.8 + .3 * hash(j, i, seed)), .010); }      // gone
    // what one walks over first
    const ring = (r, n = 24) => Array.from({ length: n }, (_, i) => [-1.1 + r * Math.cos(i / n * 2 * PI), -4.8 + r * Math.sin(i / n * 2 * PI)]), bar = (a, c) => [[-1.1 - a, -4.8 - c], [-1.1 + a, -4.8 - c], [-1.1 + a, -4.8 + c], [-1.1 - a, -4.8 + c]]; poly('plain', ring(.86), DK, .012); poly('plain', ring(.76), C('#e6dec8'), .018); poly('plain', bar(.155, .52), C('#a83a2e'), .024); for (const s of [-1, 1]) poly('plain', bar(.1825, .155).map(([x, z]) => [x + s * .3375, z]), C('#a83a2e'), .024);
    const a0 = xl + .2, a1 = -W / 2 - .2, zm = z2 - .55; { const c = zm + .06, d = zw - .2, i = [a0 + .22, c + .22, a1 - .22, d - .22]; edge('plastic', a0, c, a1, d, i, DK); rect('plastic', ...i, C('#b9a67f')); for (let k = 1; k < 4; k++) rect('plain', i[0], lerp(i[1], i[3], k / 4) - .004, i[2], lerp(i[1], i[3], k / 4) + .004, C('#6d6048'), .004); }
    { const c = zb + .2, d = zm - .06; rect('tile', a0, c, a1, d, C('#dcd6c4')); const X = v => Math.round(v / .15); for (let i = X(a0) + 1; i < X(a1) - 1; i++) for (let j = X(c) + 1; j < X(d) - 1; j++) if ((i % 4 + 4) % 4 === ((j % 4 + 4) % 4 > 1 ? 2 : 0) && (j % 2) === 0) rect('tile', i * .15, j * .15, (i + 1) * .15, (j + 1) * .15, ACC, .006); }
    for (const q of P.holes.l) rect('plain', -W / 2 - .2, zc + q.x - .5, -W / 2 + .2, zc + q.x + .5, DK, -.003);
    b.in(() => { for (const k in L) skin(-1, L[k], 0, k, { tile: .55, plastic: .5, plain: .5 }[k]); });
  }
  /* ---------- the desk, the curtain between the beds, what hangs on the walls ---------- */
  function inside() {
    const paper = { bg: '#ece5d0', fg: '#3a3b34', board: '#' + dim(ACC, .8).getHexString() }, green = '#' + dim(ACC, .75).getHexString();
    b.in(() => {
      const [q, t] = P.desk; on(q, () => piece(q, 'desk', 0, 0, 0)); on(t, () => piece(t, 'desktop', 0, 0, -.02)); const s = P.roof.slab; b.group(3.08, F + 2.2, zb + .22, -H2, () => piece(s, 'track', 0, 0, 0)); for (const [z, w] of [[zb + .78, 1], [zb + 1.72, .8], [zb + 2.42, .5]]) piece(s, 'curtain', 3.08, F + .35, z, { ry: H2, s: [w, 1, 1] });
      const back = P.walls.filter(s => Math.cos(s.ry) < -.9 && s.h > 3), wall = x => back.find(s => Math.abs(s.x - x) < s.w / 2); for (const x of [1.95, 4.2]) b.group(x, F + 1.62, zb + .209, 0, () => { piece(wall(x), 'reading', 0, 0, 0); b.sign(x < 3 ? '1' : '2', .18, .24, 0, .44, .006, { bg: null, fg: green }); });
      b.sign('RECEPTION', 2.3, .30, -3.5, F + 2.46, zb + .222, { bg: null, fg: green }); for (const [t, z] of [['TOILET', zc - 2.7], ['DOCTOR', zc + .5]]) b.sign(t, .66, .17, -W / 2 + .222, F + 2.25, z, { ry: H2, bg: null, fg: green });
      b.sign('QUIET PLEASE\nTHE DOCTOR IS READING\nWHAT YOU HAVE', .62, .46, .472, F + 2.48, zc + .95, { ry: -H2, ...paper }); b.sign('WASH YOUR HANDS\nTHEN WASH THEM AGAIN', .56, .30, 6.478, F + 2.48, zc - 1.35, { ry: -H2, ...paper }); b.sign('COUGH\nINTO THE DESERT', .5, .44, .06, F + 1.56, zf - .222, { ry: PI, ...paper });
      const sheet = (w, h, x, y, z, ry, f) => b.sign((q, W, H) => { const u = W / w; q.fillStyle = '#ece3c8'; q.fillRect(0, 0, W, H); q.textAlign = 'center'; q.textBaseline = 'middle'; f(q, u, W, H, (t, y, s, c = '#33362f') => { q.fillStyle = c; q.font = `bold ${s * u}px Arial`; q.fillText(t, W / 2, y * u, W * .9); }); }, w, h, x, F + y, z, { ry, board: '#8a7a5c' }), rnd_ = (q, x, y, r, c) => { q.fillStyle = c; q.beginPath(); q.arc(x, y, r, 0, 7); q.fill(); };
      sheet(.72, 1.0, -W / 2 + .222, 1.58, zc - .98, H2, (q, u, W, H, say) => { q.fillStyle = '#e3a94a'; q.fillRect(u * .05, u * .05, W - u * .1, u * .62); rnd_(q, W / 2, u * .30, u * .17, '#c8452f'); q.fillStyle = '#b9743a'; q.fillRect(u * .05, u * .50, W - u * .1, u * .17); q.fillStyle = '#e9f0ea'; q.beginPath(); q.moveTo(W / 2 - u * .09, u * .26); q.lineTo(W / 2 + u * .09, u * .26); q.lineTo(W / 2 + u * .07, u * .58); q.lineTo(W / 2 - u * .07, u * .58); q.fill(); q.fillStyle = '#5f9fae'; q.fillRect(W / 2 - u * .075, u * .36, u * .15, u * .21); say('DRINK WATER', .76, .085, '#b5352a'); say('THE DESERT DOES NOT', .88, .05); });
      sheet(.72, 1.0, -.2, 1.58, zb + .222, 0, (q, u, W, H, say) => { q.fillStyle = '#7fae9c'; q.fillRect(u * .05, u * .05, W - u * .1, u * .62); rnd_(q, W / 2 - u * .09, u * .30, u * .115, '#c8452f'); rnd_(q, W / 2 + u * .09, u * .30, u * .115, '#c8452f'); q.fillStyle = '#c8452f'; q.beginPath(); q.moveTo(W / 2 - u * .197, u * .345); q.lineTo(W / 2 + u * .197, u * .345); q.lineTo(W / 2, u * .57); q.fill(); q.strokeStyle = '#f1e8d0'; q.lineWidth = u * .018; q.beginPath(); [[-.30, .36], [-.12, .36], [-.07, .26], [0, .48], [.05, .33], [.08, .36], [.30, .36]].forEach(([x, y], i) => q[i ? 'lineTo' : 'moveTo'](W / 2 + x * u, y * u)); q.stroke(); say('IS IT STILL GOING?', .76, .068, '#b5352a'); say('THEN YOU ARE FINE', .88, .05); });
      sheet(.9, .62, -W / 2 + .222, 1.62, zc + 2.55, H2, (q, u, W, H) => { q.fillStyle = '#a3794c'; q.fillRect(0, 0, W, H); for (let i = 0; i < 8; i++) { q.save(); q.translate(W * (.14 + .24 * (i % 4)), H * (.27 + .46 * (i >> 2))); q.rotate((rnd(i, 91) - .5) * .2); q.fillStyle = ['#ece3c8', '#d9dfd0', '#e7d3a8'][i % 3]; q.fillRect(-W * .095, -H * .18, W * .19, H * .35); q.fillStyle = i === 2 ? '#b5352a' : 'rgba(40,44,38,.6)'; for (let k = 0; k < 6; k++) q.fillRect(-W * .075, -H * .13 + k * H * .045, W * (.07 + .08 * rnd(i, 92 + k)), H * .016); q.restore(); } });
      b.box(.58, .83, .03, '#8a7a5c', xl + .215, F + 1.31, z2 + 1.75, { ry: H2, surf: 'wood', wear: .2 });
      if (P.shower) { const s = P.walls2.find(q => Math.sin(q.ry) < -.5); b.group(X2, 0, z2 - 1.75, H2, () => { const e = -1.14 + .01, w = { tint: { cloth: '#b9d2c4' }, wear: { bare: .2, plastic: .4 }, s: 1 }; piece(s, 'motelfit/rail_shower', e, F + 2.04, -2.2, w); piece(s, 'motelfit/curtain_shower', e + .25, F + .22, -2.2 + .95, w); }); }
    });
  }
  /* ---------- the ground: one skin from the house to the road. What it looks like: filling/court.js, kind 'motel' (lanes, places to park) ---------- */
  function ground() {
    const X = 13, z0 = zf - .02, { road, off, roadW } = b.ctx, end = x => { const r = road(x); return (Math.abs(r - off) < 5 ? r : off) - roadW / 2 + .6; }, NX = 20, NZ = 15, pos = [], col = [], Y = [], I = [], k = C('#625c53');
    const cars = [[-4.9, .6], [-2.2, .5], [.4, .9], [3.1, .5], [5.6, .7]].map(([x, k], i) => [x + .3 * (rnd(i, 81) - .5), 3.0 + .8 * rnd(i, 82), .55 + .3 * rnd(i, 83), k]);      // where they stood and dripped
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
      const x = -X + 2 * X * i / NX, ze = end(x), z = lerp(z0, ze, Math.pow(j / NZ, 1.12)), ax = Math.abs(x), n1 = vnoise(x * .31 + seed, z * .31, 5), n2 = vnoise(x * .9 + seed, z * .9, 8), zr = ze - z, before = sm(3.4, 2, Math.abs(x + 1.1)) * sm(5, 2.5, z);      // before: where the door is, somebody sweeps
      let rim = Math.max(0, X - ax - 2.2 * vnoise(z * .34 + seed, Math.sign(x), 3)); if (ax > W / 2 - .3) rim = Math.min(rim, Math.max(0, (z - z0 - .1) * .9 - .8 * n1 * sm(0, 1.5, z - z0)));
      let sand = sm(2.3, .6, rim) * (.75 + .5 * n1); sand = Math.max(sand, sm(2.4, .4, zr) * (.35 + .45 * n1), sm(.74, 1, n1) * .6, sm(1.1, 0, z - z0) * (.25 + .45 * n2), sm(1.2, .35, Math.hypot(x - P.mast.x, z - P.mast.z)) * (.45 + .35 * n2)) * (1 - .6 * before); sand *= 1 - .5 * sm(2.5, 1, Math.abs(z - 8.2)) * sm(1.5, 3, rim);
      let oil = 0; for (const [a, c, r, q] of cars) oil = Math.max(oil, q * .74 * sm(r * 1.5, 0, Math.hypot(x - a, z - c)));
      pos.push(x, Math.max(-.6, P.ground(x, z)) + .045, z); col.push(k.r, k.g, k.b, sm(0, 2.2, rim)); Y.push(Math.max(0, sand), oil, clamp(sm(6, 0, z - z0) * .35 + n2 * .35), seed % 97); if (i && j) { const o = pos.length / 3 - 1, u = o - NX - 1; I.push(u - 1, o - 1, o, u - 1, o, u); }
    }
    const g = new T.BufferGeometry(); for (const [k, l, n] of [['position', pos, 3], ['color', col, 4], ['aY', Y, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, n)); g.setIndex(I); g.computeVertexNormals(); b.raw(g, 0, 0, 0, { m: 'carpark' });
  }
  // the boards behind the signs would be a call of their own
  function gather() { for (const [a, c] of [['in', 'fabin'], ['out', 'fab']]) { for (const g of b.kits[a] || []) b.kits[c].push(weave(g, a === 'in' ? 'steel' : 'concrete', .3)); delete b.kits[a]; } }
  /* ---------- hundreds of metres away: plain boxes (the walls are there already) ---------- */
  function far() {
    for (const s of [...P.roof.lips, ...P.roof2.lips, P.canopy, P.board]) b.far(s.w, s.h, s.d, ACC, s.x, s.y, s.z); for (const s of [P.roof.slab, P.roof2.slab]) b.far(s.w, s.h, s.d, '#a49b8b', s.x, s.y, s.z); b.far(1.5, 2.62, .24, WALL, P.fin.x, P.fin.y, P.fin.z); b.far(.4, 1.2, .06, RED, P.fin.x, P.fin.y + .7, P.fin.z + .14); b.far(1.2, .4, .06, RED, P.fin.x, P.fin.y + 1.1, P.fin.z + .15);
    b.far(.16, 5.2, .16, CREAM, P.mast.x, 0, P.mast.z); b.far(.2, 1.7, 1.7, CREAM, P.round.x, P.round.y + .1, P.round.z);
  }
}
