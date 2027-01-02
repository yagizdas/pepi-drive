// Small places beside the road, modelled anew: strange things and what fell from the sky. They take the place of the plain ones in buildings.js; how often they come and how much room they need is written there.
import * as T from 'three';
import { C } from '../buildings.js';
import { again } from '../roadside.js';
import { bones } from '../bones.js';
import { dim } from '../homes.js';
import { PI, TAU, lerp, clamp, smooth, hash } from '../../lib.js';

const H2 = PI / 2, WEAR = { steel: .5, sheet: .5, bare: .4, wood: .5, concrete: .6, plastic: .4, plain: .4 };
const puts = (b, name, x, y, z, fr, o = {}) => b.mould('sideodd/' + name, x, y, z, { ...o, wear: typeof o.wear === 'number' ? o.wear : { ...WEAR, ...o.wear }, fr });
// d metres from the middle of the road, turned along it
const follow = (b, x, d, f) => { const z = b.ctx.road(x) - d, z2 = b.ctx.road(x + 1) - d; return b.group(x, b.ctx.ground(x, z), z, -Math.atan2(z2 - z, 1), f); };
// a part that is one metre high, stretched from a to c
const along = (b, name, a, c, fr, o = {}) => { const d = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], L = Math.hypot(...d); puts(b, name, ...a, fr, { rx: Math.acos(clamp(d[1] / L, -1, 1)), ry: Math.atan2(d[0], d[2]), s: [1, L, 1], ...o }); };
// earth: a net of points, at(i, j) -> [x, z, height over the ground, how dark, how much of it there is]. thick: earth that is heaped up, else a thin layer that fades
const earth = (b, n, m, at, c, { thick, fr = -1, round } = {}) => {
  const P = [], K = [], A = [], I = [], col = new T.Color(c), q = new T.Color(); for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const [x, z, h, k = 1, a = 1] = at(i, j); P.push(x, b.ctx.ground(x, z) + h, z); q.copy(col).multiplyScalar(k); K.push(q.r, q.g, q.b); A.push(a); }
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const p = i * (m + 1) + j, o = p + m + 1; I.push(p, p + 1, o, o, p + 1, o + 1); }
  let g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(K, 3)); g.setIndex(I); g.computeVertexNormals(); const N = g.attributes.normal; if (N.getY(Math.floor(N.count / 2)) < 0) { for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; g.setIndex(I); g.computeVertexNormals(); }
  if (round) for (let j = 0; j <= m; j++) { const e = n * (m + 1) + j, v = [0, 1, 2].map(k => N.getComponent(j, k) + N.getComponent(e, k)), l = Math.hypot(...v) || 1; for (const i of [j, e]) g.attributes.normal.setXYZ(i, ...v.map(a => a / l)); }
  if (thick) return b.raw(g, 0, 0, 0, { surf: 'concrete', wear: .2, fr }); const a = new Float32Array(A.length * 4); for (let i = 0; i < A.length; i++) a.set([K[i * 3], K[i * 3 + 1], K[i * 3 + 2], A[i]], i * 4); g.setAttribute('color', new T.BufferAttribute(a, 4)); return b.raw(g.toNonIndexed(), 0, 0, 0, { m: 'sand', fr });
};

// the sand of this place as the ground shows it, k: how bright
const soil = (b, k) => new T.Color(b.ctx.sand).multiply(new T.Color().setRGB(1.04, .80, .52)).multiplyScalar(k);

/* ---------- the satellite: it came from the left, tore a furrow and came to lie on its side, one wing in the air ---------- */
again('satellite', b => {
  const g = (x, z) => b.ctx.ground(x, z), rnd = (i, j = 0) => hash(i, j, 31), { quiet } = bones(b), A = .46, S = [2, .5], fw = [Math.cos(A), Math.sin(A)], put = (n, x, y, z, fr, o) => puts(b, n, x, y, z, fr, o);
  const on = (s, w) => [S[0] + fw[0] * s - fw[1] * w, S[1] + fw[1] * s + fw[0] * w];      // s along the way it came, w to the side of it (towards the road)
  for (let i = 0; i < 12; i++) if (Math.abs(i / 12 * TAU - 3.6) > .5) b.r();
  const q = { x: S[0], y: g(...S) - .22, z: S[1], ry: H2 - A, rx: -.5, rz: .1 }; let body, wings = [];
  quiet(() => b.group(q.x, q.y, q.z, q.ry, () => { body = b.solids.length; b.solid(1.5, 2, 1.5, 0, 0, 0); for (const s of [1, -1]) b.group(s * .9, 1, 0, 0, () => { const n = s > 0 ? 3 : 2; wings[s > 0 ? 0 : 1] = b.solids.length; b.solid(n * 1.1, .1, 1.3, s * n * .55, 0, 0); }, s > 0 ? { rx: .3, rz: .46 } : { rx: .5, rz: .02 }); b.thing('blinker', 0, 3, 0); }, { rx: q.rx, rz: q.rz }));
  const at = (t, w, x, z) => b.loot(t, x, g(x, z), z, w); at('electric', 1, 6.2, 3.4); at('electric', .7, -.7, 3.5); at('rare', .6, 5.4, -1.6); at('parts', .5, -1.2, -3.6);
  /* what one sees */
  b.group(q.x, q.y, q.z, q.ry, () => {
    put('sat_body', 0, 0, 0, body, { wear: 0 }); put('sat_dish', 0, 2.18, 0, body, { ry: .8, rx: .12, wear: .15 });
    b.group(.9, 1, 0, 0, () => { put('sat_arm', 0, 0, 0, wings[0], { wear: .1 }); [[.66, 0, 0, 0], [1.70, .06, -.30, 1], [2.57, -.46, -.35, 0]].forEach(([x, y, r, k]) => put(k ? 'sat_panel_b' : 'sat_panel', x, y, 0, wings[0], { rz: r, wear: .1 })); }, { rx: .3, rz: .46 });
    b.group(-.9, 1, 0, PI, () => { put('sat_arm', 0, 0, 0, wings[1], { wear: .1 }); put('sat_panel', .66, 0, 0, wings[1], { wear: .1 }); put('sat_panel', 1.735, -.06, 0, wings[1], { rz: -.13, wear: .1 }); }, { rx: -.5, rz: -.02 });
  }, { rx: q.rx, rz: q.rz });
  // the earth: a long wall on either side that runs together before its nose
  const n = 46, path = t => { const a = Math.abs(t) * 2, e = Math.sign(t) || 1, turn = .36; if (a < turn) { const k = a / turn * H2; return [Math.cos(k) * 2.35, e * Math.sin(k) * 2.0, Math.cos(k), e * Math.sin(k)]; } const k = (a - turn) / (1 - turn); return [-k * 12, e * lerp(2.0, .95, smooth(0, .45, k)), 0, e]; };
  earth(b, n, 6, (i, j) => { const t = i / n - .5, [s, w, ns, nw] = path(t), k = clamp((Math.abs(t) * 2 - .36) / .64), end = smooth(1, .8, k), big = lerp(.52, .17, smooth(0, .9, k)) + .36 * smooth(.30, .0, Math.abs(t) * 2), lump = .72 + .5 * rnd(i, 1), wide = lerp(1.05, .6, k) * (.9 + .25 * rnd(i, 2)), o = [-.72, -.42, -.15, .08, .38, .75, 1.1][j] * wide + .1 * (rnd(i, 10 + j) - .5), h = [-.09, .42, .92, 1, .62, .24, -.06][j] * big * lump * end; const [x, z] = on(s + ns * o, w + nw * o); return [x, z, (j % 6 ? h + .06 * (rnd(i, 20 + j) - .5) * end : -.09) - .05 * (1 - end), .84 + .34 * rnd(i, 30 + j) - (j < 3 ? .24 : 0)]; }, soil(b, .74), { thick: true });
  // burnt ground between them, and thin dust thrown over the rest
  earth(b, 22, 6, (i, j) => { const s = lerp(-13.2, 2.4, i / 22), w = (j / 3 - 1) * lerp(.9, 2.1, smooth(-6, -1, s)); const [x, z] = on(s, w); return [x, z, .03, .8 + .5 * rnd(i, j), (j % 6 ? [0, .28, .55, .72][Math.min(j, 6 - j)] + .25 * rnd(i, j + 9) : 0) * smooth(-13.2, -8, s) * (j === 3 ? 1 : .85)]; }, dim(b.ctx.sand, .17));
  earth(b, 20, 2, (i, j) => { const a = i / 20 * TAU, r = [1.4, 3.1, 4.4 + 1.5 * rnd(i % 20, 5)][j]; const [x, z] = on(Math.cos(a) * r * 1.1 + .4, Math.sin(a) * r); return [x, z, .025, 1, [.8, .55, 0][j]]; }, dim(b.ctx.sand, .42));
  // what came off on the way
  const lie = (n, s, w, o = {}) => { const [x, z] = on(s, w); put(n, x, g(x, z) + (o.y || 0), z, -1, { wear: .1, ...o }); return [x, z]; }; lie('sat_rag_a', -5.3, .05, { ry: .5, y: .03 }); lie('sat_rag_b', -9.2, -.1, { ry: 2, y: .03 }); lie('sat_rag_b', .9, 4.1, { ry: 1, y: .0 }); lie('sat_rag_a', 4.9, .9, { ry: 2.6 });
  { const [x, z] = on(-6.8, 2.5), y = g(x, z), fr = b.solids.length; b.group(x, y + .30, z, .5, () => { b.solid(1, .07, 1.3, 0, -.035, 0, { k: 'tin', c: '#8fa9c9' }); put('sat_panel_b', 0, 0, 0, fr, { wear: .2 }); }, { rx: .1, rz: 1.05 }); const [X, Z] = on(-3.6, 2.7); b.solid(.6, .34, .6, X, g(X, Z), Z); put('sat_tank', X, g(X, Z), Z, fr + 1, { rz: .2, rx: -.15 }); }
  { const [x, z] = on(-3.4, -2.9), [X, Z] = on(-10.4, 1.7); b.put('scrapplate', x, g(x, z), z); b.put('scrapplate', X, g(X, Z), Z, {}, { ry: 2 }); }
});

/* ---------- a car under the sand: roof, windows and the back of it still look out, somebody tied a rope to it and now waits in the shade ---------- */
again('buried', b => {
  const s = b.ctx.sand, { quiet } = bones(b), rnd = (i, j = 0) => hash(i, j, 53), R = .5, g = b.ctx.ground(0, 0) + .12, lean = { rx: .045, rz: -.035 }, c = '#b8664a', put = (n, x, y, z, fr, o) => puts(b, n, x, y, z, fr, o), N = {};
  b.group(0, g, 0, R, () => { N.car = b.solids.length; b.solid(1.5, .80, 1.3, .22, 0, 0); b.furnish.crate(.3, .80, .05, .34, .2); b.loot('rare', .3, 1.15, .05); }, lean);
  for (let i = 0; i < 9; i++) b.r();
  b.group(3, b.ctx.ground(3, .4), .4, 0, () => { N.pole = b.solids.length; b.solid(.06, 2.3, .06, .52, -.3, -.62, { rz: .12, c: C.white }); put('parasol', .52, 0, -.62, N.pole, { rz: .12, ry: .3 }); b.seat('deck', -.2, 0, -.3, { ry: .2 }); b.loot('drink', .8, 0, .2); });
  const q = [-2.96, 1.42]; b.group(q[0], b.ctx.ground(...q), q[1], .2, () => { N.stake = b.solids.length; b.solid(.1, 1.3, .08, 0, -.3, 0, { c: C.wood }); put('stake', 0, 0, 0, N.stake, { rz: .06 }); });
  /* what one sees */
  b.group(0, g, 0, R, () => { put('car', 0, 0, 0, N.car, { tint: { paint: c, sand: s }, wear: { steel: .62 } }); put('rack', .3, .80, .02, N.car); put('aerial', .98, .26, -.68, N.car, { ry: .4 }); const fr = b.solids.length; b.solid(1.28, .28, 1.5, -1.45, 0, 0); b.solid(.95, .28, 1.5, 1.55, 0, 0); }, lean);
  // sand all round it, high where the wind comes from
  const n = 30, X = (u, v) => [u * Math.cos(R) + v * Math.sin(R), -u * Math.sin(R) + v * Math.cos(R)], rim = a => { const x = Math.cos(a), z = Math.sin(a), k = 1 / (Math.abs(x / 2.2) ** 5 + Math.abs(z / .86) ** 5) ** .2; return [x * k, z * k, x, z]; }, high = (a, i) => .15 + .33 * smooth(-.2, -1, Math.sin(a)) * (.75 + .4 * rnd(i % n, 1)) + .16 * smooth(.3, 1, Math.cos(a)) - .10 * smooth(-.8, -1, Math.cos(a)) + .05 * rnd(i % n, 2);
  const wide = (a, i, h) => lerp(1.1, 2.3, clamp(h * 2)) * (.85 + .3 * rnd(i % n, 3)) * (1 - .5 * smooth(.2, .7, Math.cos(a)) * smooth(-.5, 0, Math.sin(a)));
  earth(b, n, 5, (i, j) => { const a = i / n * TAU, [x, z, dx, dz] = rim(a), h = high(a, i), w = wide(a, i, h), o = [-.10, .06, .28, .55, .85, 1.1][j], k = [1, .97, .74, .36, .09, -.12][j], l = j < 2 ? o : o * w; const [px, pz] = X(x + dx * l, z + dz * l); return [px, pz, j === 5 ? -.07 : h * k + .02, .97 + .1 * rnd(i % n, 20 + j)]; }, soil(b, 1), { thick: true, round: true });
  earth(b, n, 2, (i, j) => { const a = i / n * TAU, [x, z, dx, dz] = rim(a), h = high(a, i), w = wide(a, i, h), o = [.84, 1.02, 1.45 + .3 * rnd(i % n, 4)][j] * w; const [px, pz] = X(x + dx * o, z + dz * o); return [px, pz, j ? .025 : h * .09 + .045, 1, [.34, .26, 0][j]]; }, soil(b, 1).multiply(new T.Color().setRGB(1, 1.06, .72)));
  // the rope, slack on the ground
  const [x0, z0] = X(-2.27, .3), P = [[x0, g + .06, z0]]; for (const [t, o] of [[.35, .18], [.7, -.10]]) { const x = lerp(x0, q[0], t) + o * .6, z = lerp(z0, q[1], t) + o; P.push([x, b.ctx.ground(x, z) + .16 * (1 - t), z]); } P.push([q[0] + .07, b.ctx.ground(...q) + .23, q[1] - .03]); b.pipe(P, .013, '#b59a6a', { surf: 'plain', seg: 12, fr: N.stake });
});

/* ---------- the tower: a ladder, 13 m of it, to a few boards in the sky ---------- */
again('ladder', b => {
  const H = 13, { quiet } = bones(b), g = (x, z) => b.ctx.ground(x, z), W = { wood: '#8f6a47', paint: C.mustard }, put = (n, x, y, z, fr, o = {}) => puts(b, n, x, y, z, fr, { tint: W, ...o }), L = [], o = { solid: true, big: true }; let lad, top, back, post;
  quiet(() => { lad = b.solids.length; b.ladder(0, 0, 1.05, H, { c: C.mustard });
    for (const s of [-1, 1]) for (const [x, z, Z] of [[2.2, -3, -.9], [1.4, 1, .9]]) { const y = Math.min(-.3, g(s * x, z) - .3); L.push({ fr: b.solids.length, a: [s * x, y, z], c: [s * .8, H, Z] }); b.beam(L.at(-1).c, L.at(-1).a, .14, C.wood, o); }
    top = b.solids.length; b.block(2, .12, 2, C.wood, 0, H - .12, 0); back = b.solids.length; b.block(.05, .6, .05, C.wood, 0, H, -.84); });
  b.loot('rare', .5, H, -.3); b.loot('light', -.6, H, -.4, .6);
  b.group(2.9, g(2.9, 2.2), 2.2, .15, () => { post = b.solids.length; b.solid(.1, 1.6, .08, 0, -.3, 0, { c: C.wood }); put('signpost', 0, 0, 0, post); b.sign('DO NOT CLIMB', 1.36, .28, 0, 1.01, .0685, { bg: '#d9cfb4', fg: '#7c2a1e' }); });
  /* what one sees: every leg with its own half of the boards between two legs */
  const on = (l, y) => { const k = (y - l.a[1]) / (l.c[1] - l.a[1]); return [0, 1, 2].map(i => lerp(l.a[i], l.c[i], k)); }, mid = (p, q) => p.map((v, i) => (v + q[i]) / 2), out = (p, v) => [p[0] + v[0], p[1], p[2] + v[1]];
  for (const l of L) { along(b, 'log', l.a, on(l, H - .125), l.fr, { tint: W }); const y = g(l.a[0], l.a[2]), p = on(l, y); put('footing', p[0], y, p[2], l.fr); }
  const Y = [.55, 3.4, 6.8, 10, 12.55], [lb, lf, rb, rf] = L; for (const [p, q, v, open] of [[lb, rb, [0, -.09]], [lb, lf, [-.09, 0]], [rb, rf, [.09, 0]], [lf, rf, [0, -.09], 1]]) Y.forEach((y, i) => {
    const half = (a, c, A, B, d) => { const m = mid(a, c); along(b, 'lath', out(a, d), out(m, d), A.fr, { tint: W }); along(b, 'lath', out(c, d), out(m, d), B.fr, { tint: W }); }, flat = open ? [v[0], v[1]] : v; if (i && i < 4) half(on(p, y), on(q, y), p, q, flat); if (!open && i < 4 && !(i % 2 && p === lb && q === rb)) { const a = on(p, y), c = on(q, Y[i + 1]), w = v.map(n => n * 1.45); half(a, c, p, q, w); } });
  put('deck', 0, H, 0, top); put('railing', 0, H, -.93, back); for (const s of [-1, 1]) put('railing_s', s * .93, H, .035, top, { ry: -H2 });
  for (let i = 0; i < 4; i++) put('ladder', 0, i * 3.2, 1.05, lad); put('ladderfoot', 0, 0, 1.05, lad); put('laddertop', 0, 12.8, 1.05, lad);
  for (const s of [-1, 1]) b.solid(.06, 1.05, 1.9, s * .96, H, .035, { k: 'board', c: C.wood }); b.solid(1.9, 1.05, .06, 0, H, -.93, { k: 'board', c: C.wood });
});

/* ---------- a heap of tyres as high as a man, and who sells them ---------- */
again('tyres', b => {
  const rnd = (i, j = 0) => hash(i, j, 71), fr = b.solids.length, M = []; let n = 6, no = 0; for (let l = 0; l < 6; l++, n--) for (let i = 0; i < n; i++) for (let j = 0; j < Math.min(3, n); j++) { const k = .8 + .4 * b.r(), m = Math.min(3, n); no++; if (l < 3 && m === 3 && j === 1 && i && i < n - 1) continue; M.push([l, (i - (n - 1) / 2) * .76, (j - (m - 1) / 2) * .76 - 1, k, no]); }
  b.solid(4.4, .4, 2.3, 0, 0, -1); b.solid(3, .8, 2.3, 0, 0, -1); b.solid(1.5, 1.2, 1.5, 0, 0, -1);
  for (const x of [-4, 3.6]) { const h = 4 + Math.floor(b.r() * 6); b.furnish.tyres(x, -1.6, h); } b.furnish.tyres(-3, .8, 2);
  b.loot('round', 2.4, 0, 1.2); b.loot('round', -1.6, 0, 1.6, .7); b.loot('round', 0, 0, 2.3, .4); b.loot('tools', -3, .42, .8, .7);
  // what stands in the middle leaves with the middle, the ends with the long box
  for (const [l, x, z, k, i] of M) { const white = rnd(i, 1) < .13, e = Math.abs(x); puts(b, white ? 'tyre_w' : 'tyre', x + .015 * (rnd(i, 2) - .5), l * .2, z + .015 * (rnd(i, 3) - .5), fr + (e > 1.45 ? 0 : e > .74 ? 1 : 2), { ry: rnd(i, 4) * TAU, tint: { rubber: dim('#34312f', k) }, wear: .3 }); }
  const s = b.solids.length; b.solid(1.5, 2.3, .09, 0, 0, -2.42, { k: 'post', c: C.wood }); puts(b, 'tyresign', 0, 0, -2.42, s, { tint: { board: C.mustard } }); b.sign('TYRES', 1.5, .5, 0, 1.70, -2.3565, { bg: C.mustard });
});

/* ---------- a fence made of doors, a hundred and more metres from the next house ---------- */
again('doorfence', b => {
  const { quiet } = bones(b), rnd = (i, j = 0) => hash(i, j, 97), D = ['d_four', 'd_plank', 'd_six', 'd_pane', 'd_round', 'd_four', 'd_iron', 'd_six'], K = [C.teal, '#a8492d', C.mustard, C.sky, C.pink, C.mint, C.wood, C.cream, '#5f7a4c', '#8c3a30']; let was = -1, tone = -1;
  const pick = (n, i, j, old) => { let k = Math.floor(rnd(i, j) * n); return k === old ? (k + 1) % n : k; }, put = (n, x, y, z, fr, o) => puts(b, n, x, y, z, fr, o);
  for (let i = -13; i <= 13; i++) follow(b, i * 1.9, 13, () => {
    const p = b.solids.length; quiet(() => b.block(.12, 2.35, .14, C.wood, -.93, -.3, 0)); put('fencepost', -.93, 0, 0, p, { wear: .6 });
    if (i === 4) { b.door(0, .02, 0, { w: 1.62, h: 1.96, c: C.red, style: 'wood' }); b.gate(0, 0, 0, 1.7); put('lintel', .01, 2.07, 0, p); return; }
    b.group(b.jit(.05) / 2, 0, 0, 0, () => { const fr = b.solids.length; b.solid(1.7, 1.94, .06, 0, .02, 0, { c: C.wood });
      for (const s of [-1, 1]) { const a = i * 2 + (s > 0); was = pick(D.length, a, 1, was); tone = pick(K.length, a, 2, tone); const turn = rnd(a, 3) < .5; put(D[was], .02 + s * .423, .02 + .03 * rnd(a, 4), 0, fr, { ry: turn ? PI : 0, tint: { paint: new T.Color(K[tone]).lerp(new T.Color('#8a7a66'), .22 + .2 * rnd(a, 7)).multiplyScalar(.9 + .2 * rnd(a, 5)) }, wear: { wood: .3 + .45 * rnd(a, 6), sheet: .6, steel: .6, bare: .5 } }); } }, { rz: b.jit(.02) / 2 });
    put('fencerail', .01, 2.04, 0, p, { wear: .6 });
  });
  follow(b, 9.5, 15.5, () => { b.furnish.sofa(0, 0, 0, { y: 0, c: C.teal }); b.loot('rare', .4, .55, .1, .8); b.loot('food', -1.4, 0, .4, .6); const fr = b.solids.length; b.solid(.05, 1.2, .04, 1.35, 0, -.25, { c: C.wood }); put('hook', 1.35, 0, -.25, fr); });
  follow(b, 13 * 1.9, 13, () => { const fr = b.solids.length; b.solid(.12, 2.35, .14, .97, -.3, 0, { c: C.wood }); put('fencepost', .97, 0, 0, fr, { wear: .6 }); });
});
