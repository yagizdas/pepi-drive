// Walls, roof, porch, rooms, mast and the ground of the motel: how they look (modelled in tools/forge/make/site_motelshell.py). What one bumps into: art/motel.js. No solids and no dice in here.
import * as T from 'three'; import { hash, vnoise, clamp, lerp, PI, TAU } from '../../lib.js';
export const SURF = { out: 'plaster', in: 'plaster', floor: 'wood', wear: .27, wi: .2, wf: .5 };
const H2 = PI / 2, dim = (c, k) => new T.Color(c).multiplyScalar(k), mix = (a, b, k) => new T.Color(a).lerp(new T.Color(b), k), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export function draw(b, P) {
  const { F, H, W, D, zf, zb, zc, c: wall, trim, x0: rx } = P, seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), COOL = new T.Color(1, 1.08, 1.18), CREAM = '#ddd2b6', GREY = '#85877f';
  const ACC = new T.Color(trim).lerp(new T.Color({ '#7a4030': '#b8452c', '#3f5f5c': '#3c968b', '#4d4a5a': '#7267a8' }[trim] || trim), .85), TWO = '#c99a3a', THREE = trim === '#3f5f5c' ? '#a3482e' : '#4f8a84';      // the accent, as bright as it once was; two more for the mast
  // every piece belongs to a solid s and leaves with it; it is put up in the measures of that solid: x 0 its middle, y 0 its foot, z 0 its middle
  const on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould((n.includes('/') ? '' : 'motelshell/') + n, x, y, z, { ...o, fr: s.fr }), still = (n, x, y, z, o) => b.mould('motelshell/' + n, x, y, z, { ...o, fr: -1 });
  b.solids[P.walk.fr].bare = true;      // no drift of sand over the slab and the asphalt before it: the sand of the ground is in its picture
  walls(); roof(); porch(); rooms(); floors(); tower(); b.earth('motel', { zf, W, mast: [P.mast.x, P.mast.z] }); far();

  /* ---------- walls: what part of one is free, in its own measures and over the floor ---------- */
  // rows of [x0, x1, y0, y1, open on the left, open on the right] between lo and hi: beside an opening a little short of it, under its frame; proud: what stands out further than that frame ends where it begins
  function rows(s, l, lo, hi, proud) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), y0 = s.y - F, y1 = y0 + s.h, over = y0 > .1, under = !over && l.some(q => q !== s && q.y > F + .1 && Math.hypot(q.x - s.x, q.z - s.z) < .03), e = .05; if (over || under) { const a = Math.max(lo, over ? y0 + e : 0), d = Math.min(hi, under ? y1 - e : y1); return d - a > .02 ? [[-s.w / 2, s.w / 2, a, d, 0, 0]] : []; }
    const at = (q, k) => [q.x + k * q.w / 2 * c, q.z + k * q.w / 2 * n], gap = [-1, 1].map(k => { const [X, Z] = at(s, k), q = l.find(q => q.y > F + .1 && [-1, 1].some(j => { const p = at(q, j); return Math.hypot(p[0] - X, p[1] - Z) < .03; })); if (!q) return null; const u = l.find(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03); return [u ? u.h - e : -1, q.y - F + e, !proud ? e : u ? .094 : .074]; });
    const ys = [lo, hi, ...gap.flat().filter(y => y !== null && y > lo && y < hi)].sort((a, d) => a - d), r = []; for (let i = 1; i < ys.length; i++) { const m = (ys[i] + ys[i - 1]) / 2, [a, d] = gap.map(g => g && m > g[0] && m < g[1] ? g[2] : 0); if (ys[i] - ys[i - 1] > .01) r.push([-s.w / 2 + a, s.w / 2 - d, ys[i - 1], Math.min(ys[i], y1), a, d]); } return r;
  }
  function solid(l) { return l.filter(s => s.k !== 'glass'); }
  // render in the colour of the house over a foot of slump block, a painted band under the roof. Pillars of block at the corners, and where the walls between the rooms meet the long back
  function walls() {
    const l = solid(P.walls), wear = { plaster: .3, block: .4, concrete: .5, sheet: .4, steel: .5 }, block = mix(wall, '#cfbf9f', .62).multiplyScalar(.98), cap = mix(CREAM, '#8d8371', .25), LOW = { tint: { low: block, cap }, wear }, BAND = { tint: { band: ACC, line: CREAM }, wear }, K = { wear };
    l.forEach(s => b.group(s.x, F, s.z, s.ry, () => {
      const z = s.d / 2, co = Math.cos(s.ry), foot = s.y < F + .1, X = s.x, front = co > .9, back = co < -.9;
      for (const [a, e, y0, y1, o0, o1] of foot ? rows(s, l, .05, .07, true) : []) { piece(s, 'wains', (a + e) / 2, 0, z, { ...LOW, s: [e - a, 1, 1] }); if (!front) piece(s, 'kick', (a + e) / 2, 0, z, { ...K, s: [e - a, 1, 1] }); if (o0) piece(s, 'wainsend', a, 0, z, { ...LOW, mirror: true }); if (o1) piece(s, 'wainsend', e, 0, z, LOW); }
      if (s.y + s.h > F + 2.5) piece(s, 'course', 0, 0, z, { ...BAND, s: [s.w, 1, 1] });
      if (foot && Math.abs(co) > .9) for (const k of [-1, 1]) if (Math.abs(X + k * co * s.w / 2) > W / 2 - .02) { const o = { ...LOW, mirror: k > 0 }; piece(s, 'corner', k * s.w / 2, .735, z, { ...o, s: [1, 1.965, 1] }); piece(s, 'corner', k * s.w / 2, 0, z, { ...o, s: [1.25, .672, 1.25] }); piece(s, 'cornercap', k * s.w / 2, 0, z, o); piece(s, 'cornerkick', k * s.w / 2, 0, z, o); }
      if (back && foot) {
        for (const q of [-5.6, -1.2, 3.2, 7.6]) { const x = X - q; if (Math.abs(x) < s.w / 2) piece(s, 'pilaster', clamp(x, -s.w / 2 + .2, s.w / 2 - .2), .735, z, { ...LOW, s: [1, 1.56, 1] }); }
        for (const q of P.rooms) { const x = X - q.X; if (Math.abs(x) < s.w / 2) piece(s, 'wastepipe', clamp(x, -s.w / 2 + .1, s.w / 2 - .1), 0, z + .03, { tint: { steel: '#8a7f70' }, wear }); }
      }
      if (back && Math.abs(X + 8) < s.w / 2) piece(s, 'downpipe', X + 8, 0, z + .05, { tint: { steel: dim(CREAM, .72) }, wear });
    }));
    // a field of ornamental block at the back of the right wall. The left one has the big advert (decor.js)
    const mid = (f, d) => l.filter(s => f(s) && s.w > 1.2 && s.h > 2.5).sort((a, c) => d(a) - d(c))[0], orn = { tint: { line: mix(CREAM, wall, .25), cap, wall }, wear }, put = (s, y = .86) => s && b.group(s.x, F, s.z, s.ry, () => piece(s, 'breeze', 0, y, s.d / 2, { ...orn, s: [1, .86, 1] }));
    put(mid(s => Math.sin(s.ry) > .9, s => Math.abs(s.z + 7.4)));
    const v = mid(s => Math.cos(s.ry) < -.9 && s.x < -5.9, s => Math.abs(s.x + 6.6)); if (v) b.group(v.x, F, v.z, v.ry, () => piece(v, 'louvre', 0, 1.75, v.d / 2, { tint: { line: CREAM }, wear }));
    const r = l.filter(s => s.y < F + .1 && Math.sin(s.ry) > .9).sort((a, c) => c.z - a.z)[0]; if (r) b.group(r.x, F, r.z, r.ry, () => piece(r, 'downpipe', -(zf - .24 - r.z), 0, r.d / 2 + .052, { tint: { steel: dim(CREAM, .78) }, wear }));
  }
  /* ---------- the roof: every plate with its gravel, its boards and its piece of the edge ---------- */
  function roof() {
    const e0 = { tint: { trim: ACC, line: CREAM, edge: '#cfcabb' }, wear: { sheet: .36, bare: .3 } };
    for (const s of P.plates) { const i = Math.round(s.x * 10); on(s, () => {
      piece(s, 'plate', 0, 0, 0, { s: [s.w + .006, 1, 1], tint: { slab: '#8d7f69', gravel: dim('#8a7f70', .84 + .2 * rnd(i, 5)) }, wear: { wood: .6, concrete: .5, plastic: .5 } }); if (rnd(i, 6) > .45) piece(s, 'patch', s.w * (rnd(i, 7) - .5) * .4, .186, 5 * (rnd(i, 8) - .5), { ry: .2 * (rnd(i, 9) - .5), s: [.7 + .6 * rnd(i, 10), 1, .8 + .9 * rnd(i, 11)], wear: .6 });
      for (const k of [0, PI]) b.group(0, 0, 0, k, () => piece(s, 'eave', 0, 0, 0, { ...e0, tint: { trim: dim(CREAM, .95) }, s: [s.w + .008, 1, 1] })); b.group(0, .035, -3.975, PI, () => { piece(s, 'gutter', 0, 0, 0, { s: [s.w + .008, 1, 1], wear: .4 }); for (const e of [-1, 1]) if (Math.abs(s.x - e * s.w / 2) > W / 2 - .05) piece(s, 'fillshell/gutterend', e * (s.w / 2 + .004), 0, 0, { mirror: e < 0, wear: .4 }); });
      for (const e of [-1, 1]) if (Math.abs(s.x + e * s.w / 2) > W / 2 - .05) piece(s, 'verge', e * s.w / 2, 0, 0, { ...e0, ry: e * H2, s: [s.d - .02, 1, 1] });
      for (const q of P.rooms) if (Math.abs(q.X - .9 - s.x) < s.w / 2) piece(s, 'ventpipe', clamp(q.X - .9 - s.x, -s.w / 2 + .25, s.w / 2 - .25), .185, zb + 1 - zc, { wear: .4 });
      b.in(() => piece(s, 'ceil', 0, -.008, 0, { s: [s.w + .008, 1, 1], tint: { board: new T.Color('#e4e4dc').multiply(new T.Color(1.3, 1.55, 2.3)).multiplyScalar(.97 + .08 * rnd(i, 12)) }, wear: { wood: .1, plain: .3 } }));
    }); }
    for (const s of P.rims) on(s, () => { const o = { ...e0, ry: s.z > zc ? 0 : PI }; piece(s, 'rim', 0, 0, 0, { ...o, s: [W + .17, 1, 1] }); for (const e of [-1, 1]) piece(s, 'rimend', e * (W / 2 + .082), 0, 0, { ...o, mirror: (e < 0) === (s.z > zc) }); });
  }
  /* ---------- the porch ---------- */
  function porch() {
    const s = P.porch, o = { tint: { trim: ACC, line: CREAM, edge: '#cfcabb', board: new T.Color('#c9d2d2').multiply(new T.Color(.92, 1, 1.3)), wood: mix(CREAM, '#a89c84', .4), gravel: '#7f7466' }, wear: { sheet: .3, bare: .25, wood: .14, concrete: .5, plain: 0 }, grain: 0 }, w = s.w / 6, q = P.walk, c = { tint: { slab: new T.Color('#aaa290') }, wear: { concrete: .5 } };
    on(s, () => { for (let i = 0; i < 6; i++) piece(s, 'porch', (i - 2.5) * w, 0, 0, o); for (const e of [-1, 1]) piece(s, 'porchend', e * s.w / 2, 0, 0, { ...o, mirror: e < 0 }); });
    on(q, () => { for (let i = 0; i < 6; i++) piece(q, 'walk', (i - 2.5) * q.w / 6, 0, 0, { ...c, tint: { slab: dim('#b3aa96', .92 + .14 * rnd(i, 21)) }, mirror: rnd(i, 22) > .5 }); for (const e of [-1, 1]) piece(q, 'walkend', e * q.w / 2, 0, 0, { ...c, mirror: e < 0 }); piece(q, 'step', -9.35 - q.x, 0, q.d / 2, { ...c, s: [1.5, 1, 1] }); });
    for (const p of P.posts) on(p, () => piece(p, 'post', 0, 0, 0, { tint: { line: CREAM, trim: ACC, steel: GREY }, wear: { steel: .4, sheet: .36 } }));
  }
  /* ---------- in the rooms: paper, panels, paint and tiles on the walls ---------- */
  // flat faces on one side of a wall. l: [[corners [x, y], colour or a list of them, how far before the wall], ...]
  function skin(s, l, z, surf, wear, grain) {
    if (!l.length) return; const p = [], n = [], c = []; for (const [q, k, h = 0] of l) for (let i = 1; i < q.length - 1; i++) for (const j of [0, i, i + 1]) { const a = Array.isArray(k) ? k[j] : k; p.push(q[j][0], q[j][1], h); n.push(0, 0, 1); c.push(a.r, a.g, a.b); }
    const g = new T.BufferGeometry(); for (const [k, v] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new T.Float32BufferAttribute(v, 3)); b.raw(g, 0, 0, z, { surf, wear, grain, fr: s.fr });
  }
  function rooms() {
    const e = .2, x0 = -W / 2 + e, x1 = W / 2 - e, z1 = zf - e, z0 = zb + e, zm = zb + 2.75, za = zm + .06, zd = zm - .06, xm = x => x - .07, xn = x => x + .07, wear = { wood: .2, tile: .3 }, C = k => new T.Color(k), box = (a, c, y0, y1, k, h) => [[[a, y0], [c, y0], [c, y1], [a, y1]], k, h];
    const vivid = (c, k) => { const q = C(c), g = (q.r + q.g + q.b) / 3; q.r = Math.max(0, g + (q.r - g) * k); q.g = Math.max(0, g + (q.g - g) * k); q.b = Math.max(0, g + (q.b - g) * k); return q; }, PAPER = P.rooms.map(q => ({ base: mix(vivid(q.paint, 1.7), '#efe6d0', .55), line: mix(vivid(q.paint, 2), '#f4ecd8', .16), dark: mix(q.paint, '#8a7a62', .2), wood: mix(q.paint, '#a5784a', .72) })), TILE = ['#b0e0d0', '#f0b8ac', '#aed0ea', '#f2dc9a', '#dfe6d4'], t0 = Math.floor(rnd(1, 41) * 5), style = i => (i + Math.floor(rnd(2, 42) * 3)) % 3, white = C('#d9d1bd');
    const R = [{ k: 'desk', b: [x0, xm(-5.6), za, z1] }, { k: 'office', b: [x0, xm(-5.6), z0, zd] }]; P.rooms.forEach((q, i) => { const r = [xn(q.x0), xm(q.x0 + 4.4)]; R.push({ k: 'bed', i, b: [...r, za, z1] }, { k: 'bath', i, b: [...r, z0, zd] }); });
    b.in(() => { for (const [l, sides] of [[solid(P.walls), [1]], [solid(P.inner), [0, 1]]]) for (const s of l) for (const side of sides) for (const { k: kind, i: no, b: B } of R) {
      const ry = s.ry + side * PI, co = Math.cos(ry), si = Math.sin(ry), along = Math.abs(co) > .5, fx = s.x + si * (s.d / 2 + .1), fz = s.z + co * (s.d / 2 + .1); if (along ? fz < B[2] || fz > B[3] : fx < B[0] || fx > B[1]) continue;      // it looks into another room
      const k = along ? co : -si, [r0, r1] = along ? B : [B[2], B[3]], o = along ? s.x : s.z, m = [(r0 - o) / k, (r1 - o) / k].sort((p, q) => p - q), foot = s.y < F + .1, z = s.d / 2;
      const put = (lo, hi, f, proud) => { for (const [a, c, y0, y1] of rows(s, l, lo, hi, proud)) { const [l0, l1] = side ? [-c, -a] : [a, c], p0 = Math.max(l0, m[0]), p1 = Math.min(l1, m[1]); if (p1 - p0 > .04) f(p0, p1, y0, y1); } };
      // f(a, c, number) for every strip `pitch` wide, counted along the whole wall: it goes on over the joints
      const strips = (a, c, pitch, f) => { const u = [o + k * a, o + k * c].sort((p, q) => p - q); for (let n = Math.floor(u[0] / pitch); n * pitch < u[1]; n++) { const v = [Math.max(u[0], n * pitch), Math.min(u[1], (n + 1) * pitch)].map(t => (t - o) / k).sort((p, q) => p - q); if (v[1] - v[0] > .004) f(v[0], v[1], n); } };
      const run = (n, tint, y = 0) => foot && put(y + .01, y + .05, (a, c) => piece(s, n, (a + c) / 2, y, z, { tint, wear, grain: 0, s: [c - a, 1, 1] }), true), crown = t => { if (s.y + s.h > F + 2.6) put(2.5, 2.52, (a, c) => piece(s, 'cove', (a + c) / 2, 0, z, { tint: { cove: t }, wear, s: [c - a, 1, 1] })); };
      const boards = (lo, hi, pitch, tint, back) => put(lo, hi, (a, c, y0, y1) => { const q = [box(a, c, y0, y1, back, .006)]; skin(s, q, z, 'plain', .2); const w = []; strips(a, c, pitch, (p, r, n) => r - p > .012 && w.push(box(p + .005, r - .005, y0, y1, tint.clone().multiplyScalar(.84 + .26 * rnd(n, 51 + (along ? 1 : 0))), .013))); skin(s, w, z, 'wood', .13, 1); });
      const plain = (lo, hi, t, w = .18) => put(lo, hi, (a, c, y0, y1) => skin(s, [box(a, c, y0, y1, t, .010)], z, 'plaster', w));
      b.group(s.x, F, s.z, ry, () => {
        if (kind === 'office') { run('skirt', { skirt: '#8a7a60' }); plain(.1, 1.15, mix('#bccbb6', trim, .05)); plain(1.15, 1.20, C('#5f5a4c')); plain(1.20, 2.69, C('#eae3cc')); return; }
        if (kind === 'bath') { const t = C(TILE[(t0 + no * 2) % 5]), y = 1.38; put(0, y, (a, c, y0, y1) => skin(s, [box(a, c, y0, y1, t, .012)], z, 'tile', .3)); put(y + .01, y + .03, (a, c) => piece(s, 'cap', (a + c) / 2, y, z, { tint: { cap: t.clone().multiplyScalar(.26) }, wear, s: [c - a, 1, 1] }), true); plain(y + .078, 2.69, mix(t, '#f6f0e0', .72), .13); return; }
        if (kind === 'desk') {
          run('skirt', { skirt: '#6d4d30' }); crown(C('#8a6240')); if (along && co > 0) { boards(.1, 2.26, .27, C('#a5713f'), C('#22160d')); put(2.27, 2.29, (a, c) => piece(s, 'dado', (a + c) / 2, 2.25, z, { tint: { skirt: '#8a5c34' }, wear, s: [c - a, 1, 1] })); plain(2.30, 2.69, C('#d8cba8')); return; }
          boards(.1, .885, .27, C('#a5713f'), C('#22160d')); run('dado', { skirt: '#8a5c34' }, .88); return plain(.93, 2.69, C('#d8cba8')); }
        const q = PAPER[no], st = style(no), cream = mix(q.base, '#efe8d8', .5); run('skirt', { skirt: st === 2 ? q.wood.clone().multiplyScalar(.7) : cream }); crown(st === 2 ? q.wood : cream);
        if (st === 2) { boards(.1, 2.30, .33, q.wood, q.wood.clone().multiplyScalar(.16)); return plain(2.30, 2.69, white); }      // panelled, as they liked it then
        if (st) boards(.1, .885, .26, mix(q.base, '#e6ddc8', .35), q.dark.clone().multiplyScalar(.4)); else plain(.1, .885, mix(q.paint, '#c9b894', .25).multiplyScalar(.62)); run('dado', { skirt: cream }, .88);
        put(.935, 2.66, (a, c, y0, y1) => { const fade = y => .90 + .10 * sm(2.7, 2.1, y), g = (k, h, x0, x1, a0, a1) => box(x0, x1, a0, a1, [k.clone().multiplyScalar(fade(a0)), k.clone().multiplyScalar(fade(a0)), k.clone().multiplyScalar(fade(a1)), k.clone().multiplyScalar(fade(a1))], h), q1 = [];
          if (st) { q1.push(g(q.base, .010, a, c, y0, y1)); const p = .44, v = .34; strips(a, c, p / 2, (l0, l1, n) => { const u = n * p / 2; q1.push(g(q.line, .0165, (u - o) / k - .006, (u - o) / k + .006, y0, y1)); }); for (let j = Math.floor(y0 / v); j * v < y1 + .1; j++) strips(a, c, p, (l0, l1, n) => { const u = ((n + .5 + (j % 2 ? .5 : 0)) * p - o) / k, y = j * v, r = .042; if (u - r < a || u + r > c || y - r * 1.5 < y0 || y + r * 1.5 > y1) return; q1.push([[[u - r, y], [u, y - r * 1.5], [u + r, y], [u, y + r * 1.5]], q.line, .0165]); }); }
          else strips(a, c, .19, (l0, l1, n) => q1.push(g(n % 2 ? q.base : q.line, .010, l0, l1, y0, y1)));
          skin(s, q1, z, 'plain', .3);
          // where it has come off: what was under it, and the end that hangs down
          if (y1 - y0 > 1.5 && c - a > .7 && Math.abs(Math.cos(s.ry)) < .5 && rnd(s.fr, 61 + side) > .58) { const w = .34 + .3 * rnd(s.fr, 62), u = lerp(a + .05, c - w - .05, rnd(s.fr, 63)), y = y1 - .5 - .6 * rnd(s.fr, 64), t = C('#ab9d80'), yy = f => y + (y1 - y) * f; skin(s, [[[[u + w * .5, yy(.5)], [u + .02, y], [u + w * .45, y + .05], [u + w - .03, y + .01], [u + w + .05, yy(.3)], [u + w - .05, yy(.55)], [u + w + .02, yy(.8)], [u + w - .06, y1], [u - .03, y1], [u + .05, yy(.62)], [u - .02, yy(.35)], [u + .02, y]], t, 0]], z + .0185, 'plaster', .36); piece(s, 'flap', u + w / 2, y + .01, z + .008, { tint: { back: '#b9a883' }, s: [w, 1.3, 1] }); } });
      });
    } });
  }
  /* ---------- floors: boards, linoleum, tiles, the rugs ---------- */
  function floors() {
    const x0 = -W / 2 + .2, x1 = W / 2 - .2, z0 = zb + .2, z1 = zf - .2, zm = zb + 2.75, za = zm + .06, zd = zm - .06, y = F + .022, L = {}, kit = k => L[k] ||= [[], [], []], C = k => new T.Color(k);
    const tri = ([p, n, c], y) => (...v) => { const [a, e, d] = v, up = (e[1] - a[1]) * (d[0] - a[0]) - (e[0] - a[0]) * (d[1] - a[1]); for (const q of up > 0 ? v : [a, d, e]) { p.push(q[0], y, q[1]); n.push(0, 1, 0); c.push(q[2].r, q[2].g, q[2].b); } }, poly = (t, l) => { for (let i = 1; i < l.length - 1; i++) t(l[0], l[i], l[i + 1]); }, rect = (t, a, c, e, d, k) => poly(t, [[a, c], [e, c], [e, d], [a, d]].map(([x, z]) => [x, z, typeof k === 'function' ? k(x, z) : k]));
    const planks = (k, xa, xb, zo, zu, n, base) => { const t = tri(kit(k), y); rect(tri(kit('plain'), y - .006), xa, zo, xb, zu, C('#17110b')); for (let i = 0; i < n; i++) { const u = lerp(xa, xb, i / n), j = lerp(zo, zu, .2 + .6 * rnd(i, 71 + Math.round(xa * 3))); for (const [a, e, q] of [[zo, j - .003, 1], [j + .003, zu, 2]]) rect(t, u + .004, a, u + (xb - xa) / n, e, dim(base, .80 + .32 * rnd(i + Math.round(xa * 7), 72 + q))); } };
    planks('wood', x0, -5.67, za, z1, 14, '#b98a58');
    { const t = tri(kit('plastic'), y), a = C('#8b9a86'), c = C('#b5ab90'), n = 7, m = 4, w = (-5.67 - x0) / n, d = (zd - z0) / m; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) rect(t, x0 + w * i, z0 + d * j, x0 + w * (i + 1), z0 + d * (j + 1), ((i + j) % 2 ? a : c).clone().multiplyScalar(.82 + .3 * rnd(i * 5 + j, 73))); }      // the office: linoleum
    { const t = tri(kit('concrete'), y), c = C('#a09681'); rect(t, 7.67, z0, x1, z1, (x, z) => c.clone().multiplyScalar(.9 + .1 * rnd(Math.round(x), Math.round(z)))); rect(tri(kit('plain'), y + .008), 7.67, -5.20, x1, -5.186, C('#1a1510')); }
    P.rooms.forEach((q, no) => {
      const a = q.x0 + .07, e = q.x0 + 4.33; planks('wood', a, e, za, z1, 14, ['#bd8d58', '#a87646', '#c49a66'][Math.floor(rnd(no, 74) * 3)]);
      // the bath: small white tiles, a dark one here and there, a dark edge all round
      const TL = .15, w0 = C('#cdc8b8'), dk = C(['#2f3d3c', '#4a2a26', '#2c3242'][Math.floor(rnd(no, 75) * 3)]), t = tri(kit('tile'), y), t1 = tri(kit('tile'), y + .006), X = v => Math.round(v / TL) * TL; rect(t, a, z0, e, zd, w0); for (let i = Math.ceil((a + .2) / TL); (i + 1) * TL < e - .1; i++) for (let j = Math.ceil((z0 + .2) / TL); (j + 1) * TL < zd - .1; j++) if (((i % 4) + 4) % 4 === (((j % 4) + 4) % 4 > 1 ? 2 : 0) && ((j % 2) + 2) % 2 === 0) rect(t1, i * TL, j * TL, (i + 1) * TL, (j + 1) * TL, dk); rect(t1, a, z0, e, X(z0 + .16), dk); rect(t1, a, X(zd - .16), e, zd, dk);
      // its rug: frames, one in the other, a row of lozenges in the middle, fringes at the short ends. Threadbare where one walks
      const r = tri(kit('plain'), 0), K = C(q.rug), G = mix(q.rug, '#d9c39a', .62), B2 = mix(q.rug, '#1d1712', .5), M = K.clone().lerp(C('#8d7b60'), .12), cx = q.X + .4, cz = q.z - .4, cs = Math.cos(q.turn), sn = Math.sin(q.turn), at = (x, z) => [cx + x * cs + z * sn, cz - x * sn + z * cs], put = (h, l, k) => poly(tri(kit('plain'), F + h), l.map(([x, z]) => [...at(x, z), typeof k === 'function' ? k(x, z) : k])), fade = k => (x, z) => k.clone().lerp(C('#a8977a'), .05 + .25 * rnd(Math.round(x * 5) + 40, Math.round(z * 5) + 60 + no)).multiplyScalar(1.18);
      const ring = (w, d, t, k) => { for (const s of [-1, 1]) { put(.033, [[-w, s * d], [w, s * d], [w - t, s * (d - t)], [-w + t, s * (d - t)]], fade(k)); put(.033, [[s * w, -d], [s * w, d], [s * (w - t), d - t], [s * (w - t), -d + t]], fade(k)); } }; ring(1.44, 1.10, .09, B2); ring(1.35, 1.01, .05, G); ring(1.30, .96, .22, K); ring(1.08, .74, .04, G); put(.033, [[-1.04, -.70], [1.04, -.70], [1.04, .70], [-1.04, .70]], fade(M));
      for (const u of [-.68, 0, .68]) { const l = (s, t) => [[u - .30 * s, 0], [u, -.46 * s], [u + .30 * s, 0], [u, .46 * s]]; put(.040, l(1), fade(G)); put(.047, l(.72), fade(B2)); put(.054, l(.34), fade(G)); } for (const s of [-1, 1]) for (let i = 0; i < 8; i++) { const z = -1.08 + i * .274; put(.030, [[s * 1.44, z], [s * 1.44, z + .21], [s * (1.50 + .03 * rnd(i, 76 + s)), z + .17], [s * 1.50, z + .03]], mix(G, '#cbbd9d', .5)); }
    });
    b.in(() => { for (const [surf, [p, nn, c]] of Object.entries(L)) { const q = new T.BufferGeometry(); for (const [k, l] of [['position', p], ['normal', nn], ['color', c]]) q.setAttribute(k, new T.Float32BufferAttribute(l, 3)); b.raw(q, 0, 0, 0, { surf, wear: { wood: .3, tile: .5, concrete: .6 }[surf] ?? .4, grain: 2, fr: -1 }); } for (const x of [-9.35, 9, ...P.rooms.map(q => q.x0 + .85)]) still('sill', x, F, zf - .1, { wear: .35, s: [.9, 1, 1] }); });
  }
  /* ---------- the mast of the board: turned like it ---------- */
  function tower() { const s = P.mast; b.group(s.x, s.y, s.z, P.board.ry, () => piece(s, 'mast', 0, 0, 0, { tint: { steel: GREY, line: CREAM, trim: ACC, two: TWO, three: THREE }, wear: { steel: .42, sheet: .36, bare: .3 } })); b.mould('fillshell/pad', s.x, s.y, s.z, { ry: P.board.ry, wear: .6, fr: -1 }); }
  /* ---------- hundreds of metres away: plain boxes (the walls are there already) ---------- */
  function far() {
    for (const s of P.plates) b.far(s.w, .2, s.d, '#a99d88', s.x, s.y, s.z); const q = P.porch, m = P.mast; b.far(q.w, .26, q.d, ACC, q.x, q.y - .05, q.z); b.far(q.w - .2, .12, 1.8, '#9a9180', 0, 0, P.walk.z); for (const r of P.rims) b.far(r.w, .2, r.d, ACC, r.x, r.y, r.z);
    b.far(.24, 5.2, .1, CREAM, m.x, 0, m.z); // the board: decor.js
  }
}
/* ---------- the ground: one skin from the slab to the road. What it looks like: filling/court.js ---------- */
export function ground(b, { zf, W, mast: [mx, mz] }) {
  const seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed);
  const X = 11.6, z0 = zf + 1.7, { road, off, roadW } = b.ctx, end = x => { const r = road(x); return (Math.abs(r - off) < 5 ? r : off) - roadW / 2 + .6; }, NX = 19, NZ = 15, pos = [], col = [], Y = [], I = [], C = new T.Color('#5d574e');
  const cars = [[-4.9, .9], [-2.2, .6], [.4, 1], [3.1, .5], [5.6, .85]].map(([x, k], i) => [x + .3 * (rnd(i, 81) - .5), 3.0 + .8 * rnd(i, 82), .55 + .3 * rnd(i, 83), k]);      // where they stood and dripped
  for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
    const x = -X + 2 * X * i / NX, ze = end(x), z = lerp(z0, ze, Math.pow(j / NZ, 1.12)), ax = Math.abs(x), n1 = vnoise(x * .31 + seed, z * .31, 5), n2 = vnoise(x * .9 + seed, z * .9, 8), zr = ze - z;
    let rim = Math.max(0, X - ax - 2.2 * vnoise(z * .34 + seed, Math.sign(x), 3)); if (ax > W / 2 + .1) rim = Math.min(rim, (z - z0 + .3) * .9 - .8 * n1 * sm(0, 1.5, z - z0));
    let sand = sm(2.3, .6, rim) * (.75 + .5 * n1); sand = Math.max(sand, sm(2.4, .4, zr) * (.35 + .45 * n1), sm(.74, 1, n1) * .6, sm(.7, 0, z - z0) * (.15 + .42 * n2), sm(1.2, .35, Math.hypot(x - mx, z - mz)) * (.45 + .35 * n2)); sand *= 1 - .5 * sm(2.5, 1, Math.abs(z - 8.2)) * sm(1.5, 3, rim);
    let oil = 0; for (const [a, c, r, k] of cars) oil = Math.max(oil, k * .74 * sm(r * 1.5, 0, Math.hypot(x - a, z - c)));
    pos.push(x, Math.max(-.6, b.ctx.ground(x, z)) + .045, z); col.push(C.r, C.g, C.b, sm(0, 2.2, rim)); Y.push(sand, oil, clamp(sm(6, 0, z - z0) * .35 + n2 * .35), seed % 97); if (i && j) { const o = pos.length / 3 - 1, u = o - NX - 1; I.push(u - 1, o - 1, o, u - 1, o, u); }
  }
  const g = new T.BufferGeometry(); for (const [k, l, n] of [['position', pos, 3], ['color', col, 4], ['aY', Y, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, n)); g.setIndex(I); g.computeVertexNormals(); b.raw(g, 0, 0, 0, { m: 'carpark' });
}
