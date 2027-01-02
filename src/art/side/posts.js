// Small places beside the road, modelled anew: booths, shelters and machines. They take the place of the plain ones in buildings.js; how often they come and how much room they need is written there.
// Each has its skeleton first (solids, dice, things, in the order saved trips count by: add at the end only), what one sees is drawn from tools/forge/make/site_sideposts.py.
import * as T from 'three';
import { C, F } from '../buildings.js';
import { again } from '../roadside.js';
import { bones } from '../bones.js';
import { real, aj, dim, litter, lightswitch } from '../homes.js';
import { weave } from '../fabric.js';
import { PI, TAU, hash } from '../../lib.js';

const H2 = PI / 2, WEAR = { steel: .42, sheet: .42, bare: .3, wood: .42, concrete: .55, plastic: .35, plain: .3, tile: .3 }, hex = (c, k) => '#' + dim(c, k).getHexString();
// fr: the solid it leaves with; undefined: the nearest one
const puts = (b, n, x, y, z, fr, o = {}) => b.mould(n.includes('/') ? n : 'sideposts/' + n, x, y, z, { ...o, wear: typeof o.wear === 'number' ? o.wear : { ...WEAR, ...o.wear }, fr });
const begin = b => { b.near = true; return bones(b); };
// boxes that were put up plainly (drawers, small boards) get the same coat as all the rest: no kit of their own
const coat = b => { b.bands = []; for (const [k, to, s] of [['in', 'fabin', 'wood'], ['out', 'fab', 'wood'], ['metal', 'fab', 'steel']]) { for (const g of b.kits[k] || []) { const i = b.big.indexOf(g); if (i >= 0) b.big[i] = g.clone(); weave(g, s, .35); (b.kits[to] ||= []).push(g); } delete b.kits[k]; } b.surf = null; };
// a wire that hangs through by `sag`
const wire = (b, a, c, sag, fr, rad = .011, n = 8) => b.pipe(Array.from({ length: n + 1 }, (_, i) => { const t = i / n; return [a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (c[2] - a[2]) * t]; }), rad, '#26231f', { surf: 'plastic', fr, seg: n });
// sand that has gathered round a foot
const heap = (b, x, z, r, h, s) => {
  const P = [], K = [], I = [], n = 8, c = new T.Color(b.ctx.sand); for (let j = 0; j < 3; j++) for (let i = 0; i < n; i++) { const a = i / n * TAU, l = j ? r * [0, .45, 1][j] * (.8 + .5 * hash(i, j, s)) : 0, X = x + Math.cos(a) * l, Z = z + Math.sin(a) * l; P.push(X, b.ctx.ground(X, Z) + [h, h * .62, -.03][j], Z); K.push(c.r, c.g, c.b, [1, .9, 0][j]); }
  for (let i = 0; i < n; i++) { const e = (i + 1) % n; I.push(i, n + e, n + i, n + i, n + e, 2 * n + i, n + e, 2 * n + e, 2 * n + i); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); g.setAttribute('color', new T.Float32BufferAttribute(K, 4)); b.raw(g.toNonIndexed(), 0, 0, 0, { m: 'sand', fr: -1 });
};

/* ---------- wooden walls of the two booths ---------- */
// boards on the outside of a piece of wall, standing or one over the other. c(y): their colour
const boards = (b, s, c, { lie, pitch = .16, seed = 1 } = {}) => {
  const P = [], N = [], K = [], I = [], X = s.w / 2, y0 = s.y, y1 = s.y + s.h, q = (p, n, c) => { const o = P.length / 3; for (const v of p) { P.push(...v); N.push(...n); K.push(c.r, c.g, c.b); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }, z0 = .103, z1 = .117;
  if (lie) for (let k = Math.floor((y0 - F) / pitch + .001); F + k * pitch < y1 - .004; k++) { const a = Math.max(y0, F + k * pitch), e = Math.min(y1, F + (k + 1) * pitch), at = y => z1 - (z1 - z0) * (y - F - k * pitch) / pitch, t = dim(c(a), .9 + .2 * hash(k, Math.round(s.x * 9 + s.z * 5), seed)); q([[-X, a, at(a)], [X, a, at(a)], [X, e, at(e)], [-X, e, at(e)]], [0, .1, .995], t); q([[-X, a, .1], [X, a, .1], [X, a, at(a)], [-X, a, at(a)]], [0, -1, 0], t); }
  else for (let k = 0, n = Math.max(1, Math.round(s.w / pitch)), w = s.w / n; k < n; k++) { const a = -X + w * k, e = a + w, g = .009, t = dim(c(y0 + s.h / 2), .88 + .22 * hash(k, Math.round(s.x * 9 + s.z * 5), seed)); q([[a + g, y0, z1], [e - g, y0, z1], [e - g, y1, z1], [a + g, y1, z1]], [0, 0, 1], t); q([[a, y0, .101], [a + g, y0, z1], [a + g, y1, z1], [a, y1, .101]], [-.8, 0, .6], dim(t, .8)); q([[e - g, y0, z1], [e, y0, .101], [e, y1, .101], [e - g, y1, z1]], [.8, 0, .6], dim(t, .8)); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('color', new T.Float32BufferAttribute(K, 3)); g.setIndex(I); b.group(s.x, 0, s.z, s.ry, () => b.raw(g, 0, 0, 0, { surf: 'wood', wear: .4, grain: lie ? 0 : 1, fr: s.fr }));
};
// round an opening: the parts of the motel, in other colours. Each side leaves with the wall it is fixed to
const frame = (out, ins, sash) => (b, q) => {
  const { x, y, w, h, glass, door } = q, n = b.solids.length, left = n - (y > 0 ? 3 : 2), right = n + (glass ? 1 : 0), kind = door ? 'door' : 'win', slim = door ? .046 : .034;
  const two = (name, X, Y, sx, sy, fr, o) => { puts(b, 'motelfit/' + name + '_o', X, Y, 0, fr, { s: [sx, sy, 1], tint: { trim: out }, ...o }); b.in(() => puts(b, 'motelfit/' + name + '_i', X, Y, 0, fr, { s: [sx, sy, 1], tint: { trim: ins }, ...o })); };
  for (const s of [-1, 1]) two(kind + '_post', x + s * w / 2, y, 1, h, s < 0 ? left : right, { mirror: s < 0 }); two(kind + '_head', x, y + h, w - slim * 2, 1, n - 1); two('cap', x, y + h, w + .196, 1, n - 1); if (!door) two('win_sill', x, y, w + .18, 1, n - 2);
  if (door) puts(b, 'motelfit/threshold', x, y, 0, -1, { s: [w - .088, 1, 1] }); else if (glass) puts(b, 'motelfit/' + (w > 1 ? 'sash_room' : 'sash_bath'), x, y, 0, n, { s: w > 1 ? [w / 1.7, h / 1.2, 1] : [w / .5, h / .4, 1], tint: { sash } });
};
const corners = (b, x, z, w, d, y, h, trim) => { for (const [i, j, r] of [[1, 1, 0], [1, -1, H2], [-1, -1, PI], [-1, 1, -H2]]) puts(b, 'corner', x + i * w / 2, y, z + j * d / 2, undefined, { ry: r, s: [1, h, 1], tint: { trim } }); };

/* ---------- a ticket window in the desert, and those who wait before it ---------- */
again('queue', b => {
  const { quiet, walls } = begin(b), X = 3.4, Z = -1, W = 2.4, D = 2, H = 2.4, [wall, trim, roof, cloth] = [['#6f9184', '#dccfa8', '#8a4a3a', '#a5452f'], ['#8f4f3c', '#dfd2ae', '#58706a', '#4f7f7a'], ['#c2a65e', '#e2d8ba', '#7c4534', '#a5452f']][Math.floor(hash(b.seed, 3) * 3)], n0 = b.solids.length;
  b.surf = { out: 'wood', in: 'wood', floor: 'wood', wear: .4, wi: .25, wf: .5, frame: frame(trim, '#b9ab88', trim) };
  const L = walls(() => b.room({ x: X, z: Z, w: W, d: D, h: H, c: wall, ci: '#b5aa8c', fl: '#8a6a4a', top: roof, base: '#77726a', holes: { f: [{ x: 0, w: 1.5, h: 1, y: 1, glass: true }], b: [{ x: 0, door: 'wood', c: hex(roof, .95) }] } })), top = b.solids.length - 1, pane = L.find(s => s.k === 'glass').fr, over = pane - 1; delete b.kits.out;
  b.thing('tickets', 1.7, 0, .7, { style: 'queue' }); b.sign('ENQUIRIES', 1.86, .32, X, F + H + .175, .295, { bg: null, fg: '#3b332b' }); b.sign('CLOSED', .7, .32, X + .12, 1.35, -.155, { font: 'hand', bg: null });
  const c = ['#c99a3c', '#8fb0b8', '#b8614a', '#ddd6c2', '#9fb99b', '#c99384'], bots = [], look = ['robot_a', 'robot_b', 'robot_a', 'robot_a', 'robot_c', 'robot_c'];
  for (let i = 0; i < 6; i++) { const x = .8 - i * .95, z = .75 + b.jit(.1), ry = H2 + b.jit(.12), y = b.ctx.ground(x, z); bots.push([x, y, z, ry, b.solids.length]); b.group(x, y, z, ry, () => b.solid(.4, 1.1, .36, 0, 0, 0)); }
  const counter = b.solids.length; quiet(() => b.block(1.5, .05, .3, '#7c5f41', X, F + .9, .12, { k: 'board' }));
  b.in(() => { b.furnish.real('bar_chair_round_01', 3.7, -.7, .6, {}); b.furnish.dresser(2.75, -.7, H2, { w: .6, h: .8, d: .4, table: 'office', k: .6 }); b.model('wall_clock', 2.6, F + 1.8, -1.78, { solid: false, s: .8 }); b.lamp(X, F + 2.2, -1, { mode: 'dusk', color: '#ffd09a', power: 6, far: 6, bulb: .05 }); });
  b.loot('electric', 3, F, -1.5); b.loot('parts', 4, F, -1.3, .8); coat(b);
  /* new: posts with a rope between them */
  const px = i => .4 - i * 1.6, ground = b.ctx.ground, rod = []; for (let i = 0; i < 4; i++) { rod.push(b.solids.length); b.solid(.06, .95, .06, px(i), ground(px(i), 1.4), 1.4, { k: 'steel', c: '#b08a48' }); }
  /* what one sees */
  for (const s of L) if (s.k !== 'glass') boards(b, s, () => wall, { seed: 3, pitch: .2 }); corners(b, X, Z, W, D, F, H, trim); b.box(W + .1, F + .698, D + .1, '#8d877a', X, -.7, Z, { surf: 'concrete', wear: .6, fr: n0, big: false });
  puts(b, 'q_roof', X, F + H, Z, top, { tint: { roof, trim } }); puts(b, 'signboard', X, F + H + .155, .285, top, { s: [.97, .92, 1], tint: { board: '#d9ceb0', edge: trim } }); puts(b, 'awning', X, F + H - .03, .02, over, { tint: { cloth } });
  puts(b, 'shelf', X, F + .95, .172, counter, { s: [1.6, 1, 1], tint: { plank: '#9a7a54', trim } }); puts(b, 'grille', X - .48, F + 1.5, -.09, pane); puts(b, 'card', X + .12, 1.35, -.126, pane); b.in(() => puts(b, 'van_lamp', X, F + H - .032, -1, top));
  bots.forEach(([x, y, z, ry, fr], i) => { puts(b, look[i], x, y - .012, z, fr, { ry, mirror: i === 3, tint: { body: c[i], head: hex(c[i], i % 2 ? 1.12 : .86) }, wear: { sheet: .36 + .1 * hash(i, 7), plastic: .2 } }); heap(b, x - .03, z, .34, .075, i); });
  rod.forEach((fr, i) => { const y = ground(px(i), 1.4); puts(b, 'stanchion', px(i), y, 1.4, fr, { tint: { brass: '#b08a48' }, wear: { bare: .2 } }); if (i) { const e = ground(px(i - 1), 1.4); puts(b, 'rope', px(i), y + .87, 1.4, fr, { rz: Math.atan2(e - y, 1.6), tint: { rope: '#8f2f28' } }); } });
});

/* ---------- a booth that wants a thing before it lets anybody pass ---------- */
again('toll', b => {
  const { quiet, walls } = begin(b), e = b.ctx.roadW / 2, z = -e - 1.35, cream = '#d8c9a0', red = '#8f3b2e', trim = '#e2d8ba', W = 2.1, D = 1.9, H = 2.3, n0 = b.solids.length; b.pave(3.4, 2.9, '#8a857b', 0, z - .15);
  b.surf = { out: 'wood', in: 'wood', floor: 'wood', wear: .4, wi: .25, wf: .5, frame: frame(trim, '#b9ab88', trim) };
  const side = { x: 0, w: .8, h: .8, y: 1.05, glass: true }, L = walls(() => b.room({ x: 0, z, w: W, d: D, h: H, c: cream, ci: '#b5aa8c', top: '#8a857b', over: .3, fl: '#7b6450', base: '#77726a', holes: { f: [{ x: 0, w: 1.3, h: .95, y: .98, open: false }], b: [{ x: 0, door: 'wood', c: red }], l: [side], r: [side] } })), top = b.solids.length - 1; delete b.kits.out;
  for (let i = 0; i < 18; i++) b.r(); const sill = b.solids.length; quiet(() => b.block(1.4, .05, .34, '#7c5f41', 0, F + .93, z + 1.08, { k: 'board' }));
  b.sign('TOLL: 1 THING', 1.96, .3, 0, F + H + .25, z + 1.13, { bg: null, fg: trim }); b.thing('toll', -2.1, 0, -e - .5, {}, {});
  b.in(() => { b.block(1.7, .04, .42, '#a5825a', 0, F + .86, z + .52, { k: 'board', surf: 'wood' }); b.furnish.dresser(-.55, z + .52, PI, { w: .5, h: .8, d: .4, n: 3, c: '#8d7a5c', table: 'coins', k: .5 }); real(b, 'bar_chair_round_01', .2, z - .05, b.r() * 6, {}); b.loot('junk', .5, F + .91, z + .5, .8); b.loot('coins', -.2, F + .91, z + .5, .7); b.model('wall_clock', -.6, F + 1.85, z - .73, { solid: false, s: .8 }); b.lamp(0, F + 2.2, z, { sw: 'booth', flip: true, color: '#ffd09a', power: 6, far: 6, bulb: .05 }); lightswitch(b, .72, z - .74, 0, 'booth', true); });
  // what others have paid
  real(b, 'wooden_crate_01', -2.5, z - 1.3, .3, { y: .02, loot: ['junk', 'electric'], k: .7 }); real(b, 'Television_01', -3.27, z - 1.1, .8, { y: .02 }); real(b, 'plastic_crate_01', -2.7, z - 2, 1, { y: .02, loot: 'parts', k: .5 }); real(b, 'old_tyre', -1.95, z - 1.85, .4, { y: .02, rx: -.3 }); if (b.chance(.5)) real(b, 'painted_wooden_chair_01', -3.4, z - 2, 2, { y: .02 }); coat(b);
  /* what one sees */
  for (const s of L) if (s.k !== 'glass') { boards(b, s, y => y < F + .8 ? red : cream, { lie: 1, pitch: .145, seed: 5 }); if (s.y < F + .05) b.group(s.x, F + .87, s.z, s.ry, () => puts(b, 'rail', 0, 0, .104, s.fr, { s: [s.w, 1, 1], tint: { trim } })); }
  corners(b, 0, z, W, D, F, H, trim); b.box(W + .1, F + .698, D + .1, '#8d877a', 0, -.7, z, { surf: 'concrete', wear: .6, fr: n0, big: false }); puts(b, 't_roof', 0, F + H, z, top, { tint: { trim, board: red } }); puts(b, 'signboard', 0, F + H + .222, z + 1.12, top, { tint: { board: red, edge: trim }, s: [1.03, .9, 1] });
  puts(b, 'shelf', 0, F + .955, z + 1.125, sill, { s: [1.4, 1, .8], tint: { plank: '#9a7a54', trim } }); b.in(() => puts(b, 'van_lamp', 0, F + H - .032, z, top)); b.group(W / 2 + .018, 0, z - .67, H2, () => puts(b, 'meter', 0, 0, 0));
});

/* ---------- a telephone that rings ---------- */
again('phone', b => {
  const { quiet } = begin(b), red = '#a03a2c', tint = { paint: red }, ground = b.ctx.ground, S = (f, n) => { const k = b.solids.length; quiet(f); return k; }, base = S(() => b.block(1.5, .16, 1.5, C.concrete, 0, -.06, 0)), post = []; puts(b, 'p_slab', 0, 0, 0, base);
  for (const i of [-1, 1]) for (const j of [-1, 1]) { const fr = S(() => b.block(.09, 2.3, .09, red, i * .54, .1, j * .54)); post.push(fr); puts(b, 'p_post', i * .54, 0, j * .54, fr, { ry: i > 0 ? j > 0 ? 0 : H2 : j > 0 ? -H2 : PI, tint }); }
  let back; for (const [x, z, r] of [[0, -.54, 0], [-.54, 0, H2], [.54, 0, H2]]) { const g = S(() => b.pane(1, 1.5, x, .7, z, { ry: r })), p = S(() => b.block(1, .6, .05, red, x, .1, z, { ry: r })); back ??= p; b.box(.98, 1.5, .012, '#bcd3cf', x, .7, z, { ry: r, m: 'glass', fr: g }); puts(b, 'p_bars', x, .7, z, g, { ry: r, tint }); puts(b, 'p_panel', x, .1, z, p, { ry: r, tint }); }
  const roof = S(() => b.block(1.3, .3, 1.3, red, 0, 2.35, 0)); b.far(1.2, 2.5, 1.2, red, 0, .1, 0); b.sign('CALLS (IN)', 1, .2, 0, 2.4, .63, { bg: '#efe3c2', lit: true }); b.thing('phone', 0, 1.2, -.348, { calls: 3, line: b.pick([0, 1, 2]) }); b.gate(0, .1, .6, 1); b.lamp(0, 2.268, 0, { bulb: .06, mode: 'dusk', color: '#fff0c8', power: 6, far: 7 });
  const px = 6, pz = -3.4, py = ground(px, pz), ry = -1.07, pole = S(() => b.block(.18, 6.4, .18, C.wood, px, py - .4, pz)), at = (x, y, z) => [px + x * Math.cos(ry) + z * Math.sin(ry), py + y, pz - x * Math.sin(ry) + z * Math.cos(ry)]; b.loot('junk', 1.2, 0, .6, .6);
  puts(b, 'p_roof', 0, 2.35, 0, roof, { tint }); puts(b, 'p_board', 0, .7, -.506, back, { tint }); puts(b, 'p_pole', px, py, pz, pole, { ry, wear: { wood: .6 } }); puts(b, 'tuft', px - .22, py, pz + .16, -1);
  // one wire comes down to the box, the one that went on has been cut
  wire(b, [.28, 2.72, -.28], at(-.25, 5.72, .12), .5, pole); const a = at(.6, 5.72, .12), d = (x, z, h = .015) => [x, ground(x, z) + h, z]; b.pipe([a, [a[0] + .1, py + 5.3, a[2] - .1], [a[0] + .16, py + 3, a[2] - .2], [a[0] + .24, py + .7, a[2] - .34], d(a[0] + .42, a[2] - .55, .03), d(a[0] + 1, a[2] - .4), d(a[0] + 1.3, a[2] - .9)], .011, '#26231f', { surf: 'plastic', fr: pole, seg: 10 });
});

/* ---------- a bus shelter ---------- */
again('shelter', b => {
  const { quiet } = begin(b), c = b.pick(['#5f726c', '#83543f', '#8f7a48']), paint = hex(c, 1.35), steel = '#8a8d85', X = 1.72, S = f => { const k = b.solids.length; quiet(f); return k; }, tint = { paint, steel, roof: hex(c, 1.2) }, up = (n, x, y, z, fr, o) => puts(b, n, x, y, z, fr, { tint, ...o }), Y = .04;
  const post = (x, z, h, k) => { const fr = S(() => b.block(.07, h, .07, steel, x, 0, z, { m: 'metal', k: 'steel' })); up('s_post', x, 0, z, fr, { s: [1, k, 1] }); up('s_foot', x, Y, z, fr); return fr; }; const mid = [-X, 0, X].map(x => post(x, -.95, 2.2, 2.2))[1]; for (const x of [-X, X]) post(x, .42, 2.3, 2.335);
  // tin below, glass above, one pane is gone
  const low = [S(() => b.block(X * 2, .92, .03, c, 0, .08, -.95, { m: 'metal', k: 'steel' }))]; for (let i = 0; i < 17; i++) b.r(); const out = Math.floor(b.r() * 5), sides = [[-.86, -.95, 0, 1.62], [.86, -.95, 0, 1.62], [-X, -.27, H2, 1.24], [X, -.27, H2, 1.24]], glass = sides.map(([x, z, ry, w], i) => i === out ? null : S(() => b.pane(w, 1, x, 1.06, z, { ry, c: '#a9bab4' }))); for (const x of [-X, X]) low.push(S(() => b.block(1.24, .92, .03, c, x, .08, -.27, { ry: H2, m: 'metal', k: 'steel' })));
  const roof = S(() => b.group(0, 2.24, -.2, 0, () => b.block(3.9, .04, 1.95, c, 0, .06, 0, { rx: -.1, m: 'metal', k: 'steel' }))); b.far(3.9, .1, 1.95, paint, 0, 2.28, -.2); b.far(3.44, .92, .06, paint, 0, .08, -.95); b.seat('bench', -.5, Y, -.5);
  b.sign((q, w, h) => { q.fillStyle = '#c6bc9f'; q.fillRect(0, 0, w, h); q.fillStyle = '#4a4238'; q.fillRect(w * .1, h * .06, w * .8, h * .1); for (let i = 0; i < 13; i++) for (let j = 0; j < 4; j++) if ((b.seed >> (i + j)) % 5) q.fillRect(w * (.12 + j * .2), h * (.23 + i * .055), w * .13, h * .018); }, .5, .72, .34, 1.2, -.925);
  const px = 2.6, pz = .7, py = b.ctx.ground(px, pz), stop = S(() => b.block(.06, 2.7, .06, steel, px, py - .1, pz, { m: 'metal', k: 'steel' })), nums = ['1  2  3', '5  8', '2  7'][b.r() * 3 | 0]; for (const s of [1, -1]) { b.sign('BUS', .6, .42, px, py + 2.30, pz - .385, { bg: null, fg: '#e6dcc0', ry: s * H2 }); b.sign(nums, .36, .22, px - s * .008, py + 1.87, pz - .25, { bg: '#c6bc9f', font: 'mono', ry: s * H2 }); }
  real(b, 'metal_trash_can', 1.25, -.5, .7, { y: Y, loot: 'junk', k: .6 }); if (b.chance(.35)) real(b, 'vintage_suitcase', .62, -.5, H2, { y: Y, loot: ['clothes', 'bedside'], k: .7, ajar: aj(b) }); litter(b, .3, .2, .9, 2); b.loot('junk', .8, .04, .1, .4); b.loot('drink', -1.3, .04, .2, .25); b.lamp(.5, 2.235, -.3, { mode: 'dusk', bulb: .05, color: '#e6f2d0', power: 8, far: 8 });
  /* what one sees */
  b.box(4.6, .3, 2.8, '#a29b8c', 0, Y - .3, .1, { surf: 'concrete', wear: .55, big: false, fr: -1 }); for (const s of [-1, 1]) { up('s_back', s * .86, .06, -.95, low[0]); up('s_side', s * X, .06, -.265, low[s < 0 ? 1 : 2], { ry: s * H2 }); }
  sides.forEach(([x, z, ry, w], i) => { const fr = glass[i] ?? low[i < 2 ? 0 : i - 1]; if (glass[i] === null) up('s_shards', x, 1.06, z, fr, { ry, s: [w / 1.6, 1, 1] }); else b.box(w, 1, .012, '#a9bab4', x, 1.06, z, { ry, m: 'glass', fr }); for (const [y, k] of [[1.01, 2.27], [2.082, 1]]) up('s_rail', x, y, z, fr, { ry, s: [w + .03, k, 1] }); });
  b.group(0, 2.30, -.2, 0, () => { up('s_roof', 0, 0, 0, roof); for (const x of [-X, 0, X]) up('s_rafter', x, -.006, 0, roof); }, { rx: -.1 }); up('van_lamp', .5, 2.283, -.3, roof, { rx: -.1 }); up('s_case', .34, 1.2, -.925, mid); up('s_stop', px, py, pz, stop, { ry: H2, tint: { ...tint, paint: '#4a5f5b' } });
});

/* ---------- a machine that sells something cold, with nothing round it ---------- */
again('vending', b => {
  const { quiet } = begin(b), ground = b.ctx.ground; quiet(() => b.block(2.6, .14, 1.8, C.concrete, 0, -.05, 0)); const c = b.pick([C.red, C.teal, C.mustard]), tint = { paint: '#8b8d84', roof: hex(c, .82) }; b.thing('vending', 0, .09, -.2, { n: 3, c }); b.seat('bench', -2.6, ground(-2.6, .1), .1, { ry: .3 }); b.loot('junk', 1.1, .1, .3, .5); quiet(() => b.furnish.plant(1.6, 0, -.8, .8, '#8b7a3c', null)); b.lamp(0, 1.5, .9, { color: '#bfe8ff', power: 9, far: 8, mode: 'dusk' });
  /* new: a roof on two posts, and where its current comes from */
  const P = [-1, 1].map(s => { const fr = b.solids.length; b.solid(.07, 2.28, .07, s * .74, .09, -.74, { k: 'steel', c: '#8b8d84' }); return fr; }), roof = b.solids.length; b.solid(1.72, .05, 1.3, 0, 2.42, -.12, { k: 'deck', c: hex(c, .82) }); b.far(1, 1.9, .74, c, 0, .09, -.2);
  puts(b, 'v_slab', 0, 0, 0, -1); puts(b, 'v_lump', 1.24, ground(1.24, .92), .92, -1, { ry: .6 }); P.forEach((fr, i) => puts(b, 'v_post', (i * 2 - 1) * .74, .09, -.74, fr, { tint })); puts(b, 'v_roof', 0, 2.44, -.77, roof, { rx: -.06, tint });
  b.group(.74, 0, -.772, PI, () => puts(b, 'meter', 0, 0, 0, P[1])); wire(b, [.62, 1.2, -.83], [.3, .42, -.56], .16, P[1], .012, 4); puts(b, 'tuft', 1.48, ground(1.48, -.72), -.72, -1); puts(b, 'tuft', -1.42, ground(-1.42, -.3), -.3, -1, { ry: 1.3, s: .75 });
});

/* ---------- a caravan somebody lived in: one goes in, sleeps, cooks ---------- */
again('caravan', b => {
  const { quiet } = begin(b), c = b.pick(['#b3a98f', '#8fa196', '#93a3a8']), d = b.pick(['#8a4f38', '#4a6a66', '#a07c3a']), L = 4.9, W = 2.16, y = .55, H = 2.12, wood = '#6f5138', dx = .55, dw = .78, dh = 1.74, ci = '#b5a88c', ground = b.ctx.ground;
  const tint = { body: hex(c, 1.35), band: hex(d, 1.2), inner: '#d2c6a6', panel: '#a58560', wood: '#8a6646', front: '#c0a374', cloth: hex(d, 1.15), lens: '#8f2a20' }, S = f => { const k = b.solids.length; quiet(f); return k; }, up = (n, x, Y, z, fr, o = {}) => puts(b, n, x, Y, z, fr, { ...o, tint: { ...tint, ...o.tint } }); let lampAt;
  const put = b.loot; b.loot = (t, x, y, z, k = 1, f) => put(t, x, y, z, k * (t === 'food' || t === 'drink' ? .2 : .55), f);      // caravans are common
  b.group(0, 0, -.7, b.jit(.12), () => {
    b.far(L - .2, H - .1, W - .1, tint.body, 0, y + .05, 0); const wins = [[-1.45, 1.5, .7, 1.25, '15'], [1.72, .8, .7, 1.25, '8']], back = [[-.15, 1.2, .6, 1.35, '12'], [-1.7, .8, .6, 1.35, '6']], zf = W / 2 - .03, l = dx - dw / 2, r = dx + dw / 2;
    for (const [s, hs] of [[1, wins], [-1, back]]) for (const [x, w, h, Y, n] of hs) { const fr = S(() => b.pane(w, h, x, Y, s * (W / 2 - .02), { c: '#8aa0a0' })); b.box(w, h, .008, '#9fb5b3', x, Y, s * (W / 2 - .02), { m: 'glass', fr }); up('van_sash' + n, x, Y, s * W / 2, fr, { ry: s > 0 ? 0 : PI }); }
    // what one bumps into. Every solid has its sheet outside and its lining inside
    const sheets = [], wall = (n, x0, x1, h, Y, z) => { sheets.push([n, b.solids.length]); b.solid(x1 - x0, h, .06, (x0 + x1) / 2, Y, z, { k: 'steel', c, ci }); };
    [[-L / 2, l, .72, y], [-L / 2, l, .72, y + 1.4], [-L / 2, -2.2, .7, y + .7], [-.7, l, .7, y + .7], [l, r, H - dh - .1, y + dh + .1], [r, L / 2, .72, y], [r, L / 2, .72, y + 1.4], [r, 1.32, .7, y + .7], [2.12, L / 2, .7, y + .7]].forEach((a, i) => wall('van_f' + i, ...a, zf)); [[-L / 2, L / 2, .8, y], [-L / 2, L / 2, .72, y + 1.4], [-L / 2, -2.1, .6, y + .8], [-1.3, -.75, .6, y + .8], [.45, L / 2, .6, y + .8]].forEach((a, i) => wall('van_b' + i, ...a, -zf));
    for (const s of [-1, 1]) { sheets.push([s < 0 ? 'van_end_l' : 'van_end_r', b.solids.length]); b.solid(.06, H, W, s * (L / 2 - .03), y, 0, { k: 'steel', c, ci }); } const roof = b.solids.length; sheets.push(['van_roof', roof]); b.solid(L - .5, .06, W, 0, y + H - .06, 0, { k: 'steel', c, ci }); const floor = b.solids.length; b.solid(L, .1, W, 0, y, 0, { k: 'steel', c });
    for (const [n, fr] of sheets) { up(n + '_o', 0, 0, 0, fr, { wear: { sheet: .34 } }); b.in(() => up(n + '_i', 0, 0, 0, fr, { wear: { wood: .2 } })); } up('van_under_o', 0, 0, 0, floor); for (let i = 0; i < 12; i++) b.r(); b.in(() => { for (let i = 0; i < 6; i++) b.box(L - .1, .012, .345, dim('#8d6a4a', .88 + .24 * hash(i, 9)), 0, y + .095, -.865 + i * .346, { surf: 'wood', wear: .4, fr: floor }); });
    b.door(dx, y + .1, W / 2 - .03, { w: dw - .04, h: dh - .04, style: 'metal', c: d }); up('van_doorway', dx, y + .1, W / 2, sheets[4][1]); b.gate(dx, y + .1, W / 2, dw); b.holes.push({ x: dx, y: y + .1, w: dw, h: dh, t: .06, m: b.spot && new T.Matrix4().compose(new T.Vector3(...b.spot(0, 0, W / 2).p), new T.Quaternion(...b.spot(0, 0, W / 2).q), new T.Vector3(1, 1, 1)), door: b.doors.length - 1, glass: false, out: true }); b.opens.push([...b.spot(dx, 1.6, W / 2).p, .9], [...b.spot(-1.45, 1.6, W / 2).p, .8], [...b.spot(-.1, 1.6, -W / 2).p, .5]);
    // lamps, the lid for the gas, hatch and chimney on the roof
    for (const s of [-1, 1]) for (const x of [-2.25, 2.25]) up('van_light', x, y + .15, s * W / 2, sheets[s < 0 ? 9 : x < 0 ? 0 : 5][1], { ry: s > 0 ? 0 : PI, tint: { lens: x < 0 ? '#9c2a20' : '#c08430' } }); up('van_flap', 1.72, y + .035, W / 2, sheets[5][1], { s: [1, .58, 1] }); const hatch = S(() => b.block(.7, .14, .5, c, -1.1, y + H, 0, { m: 'metal' })); up('van_hatch', -1.1, y + H, 0, hatch); up('van_flue', .62, y + H, -.72, roof);
    // wheels, the drawbar, feet that were wound down long ago
    const under = b.solids.length; b.solid(L - .6, .5, W - .3, 0, .02, 0, { k: 'steel', c }); up('van_chassis', 0, 0, 0, under); up('van_drawbar', 0, 0, 0, under); for (const s of [-1, 1]) { up('van_wheel', -.25, .29, s * (W / 2 - .12), under, { ry: s > 0 ? 0 : PI }); up('van_arch', -.25, .29, s * W / 2, sheets[s > 0 ? 0 : 9][1], { ry: s > 0 ? 0 : PI }); for (const x of [-2.1, 2.1]) { const p = b.spot(x, 0, s * .8).p, g = ground(p[0], p[2]); up('van_leg', x, g, s * .8, under, { s: [1, (y - g) / .5, 1], ry: s > 0 ? 0 : PI }); } }
    const jack = S(() => b.block(.09, .5, .09, C.steel, L / 2 + 1.05, -.05, 0, { m: 'metal' })); up('van_prop', L / 2 + 1.05, 0, 0, jack); const chock = S(() => b.block(.35, .14, .4, wood, L / 2 + 1.05, -.05, 0, { k: 'board' })); up('van_chock', L / 2 + 1.05, 0, 0, chock); const s1 = S(() => b.block(.8, .2, .3, wood, dx, 0, W / 2 + .5, { k: 'board' })), s2 = S(() => b.block(.8, .42, .3, wood, dx, 0, W / 2 + .19, { k: 'board' })); up('van_step', dx, 0, W / 2 + .5, s1); up('van_step2', dx, 0, W / 2 + .19, s2);
    // a cloth on two poles, one of them shorter
    b.group(-1.45, y + 1.62, W / 2 + .014, 0, () => up('van_awning', 0, 0, 0, sheets[1][1]), { rz: .03 }); for (const [x, h, k] of [[-2.68, y + 1.36, 1.905], [-.22, y + 1.43, 1.979]]) { const fr = S(() => b.block(.035, h, .035, '#a9aba4', x, 0, W / 2 + 1.7, { m: 'metal', k: 'steel' })); up('van_pole', x, 0, W / 2 + 1.7, fr, { s: [1, k, 1] }); up('van_peg', x, 0, W / 2 + 1.7, fr); }
    up('van_lamp', -.02, 2.36, W / 2 + .001, sheets[1][1], { rx: -H2, s: .5 }); lampAt = b.spot(-.02, 2.36, W / 2 + .05).p;
    /* inside: a bed across the back, a kitchen along the wall, a corner to sit in */
    const f = y + .107; b.in(() => {
      const bed = S(() => b.block(.98, .34, W - .16, wood, -1.86, f, 0, { k: 'board' })); up('van_bed', -1.86, f, 0, bed); real(b, 'mattress', -1.86, 0, 0, { y: f + .345 }); real(b, 'blanket', -1.84, .3, b.jit(.4), { y: f + .56 }); b.prop('pillow', -1.86, f + .64, -.68, { ry: b.jit(.3) });
      for (const [x, w, z, Y, n] of [[-2.05, .45, 1, 1.18, 1], [-.85, .42, 1, 1.18, 1], [-2, .3, -1, 1.26, 11], [-1.42, .3, -1, 1.26, 12], [.36, .34, -1, 1.26, 10]]) { const fr = sheets[n][1]; puts(b, 'motelfit/curtain', x, Y, z * (W / 2 - .09), fr, { ry: z > 0 ? PI : 0, s: [w / .52, .8 / 1.45, .9], tint: { cloth: tint.cloth } }); b.cyl(.009, .009, w + .12, C.steel, x - w / 2 - .06, Y + .795, z * (W / 2 - .09), { rz: -H2, seg: 5, surf: 'bare', fr }); }
      b.furnish.dresser(-.62, -W / 2 + .33, 0, { y: f, w: .6, h: .86, d: .46, n: 3, c: '#a08868', dc: '#b9a47e', table: b.pick(['kitchen', 'food', 'bedside']), k: .65 }); b.furnish.dresser(.02, -W / 2 + .33, 0, { y: f, w: .6, h: .86, d: .46, n: 3, c: '#a08868', dc: '#b9a47e', table: b.pick(['food', 'medical', 'clothes']), k: .55 }); const stove = S(() => b.block(.5, .86, .46, '#c9c2ad', .62, f, -W / 2 + .33, { k: 'steel' })); up('van_stove', .62, f, -W / 2 + .33, stove); real(b, 'vintage_electric_kettle', .52, -W / 2 + .33, .6, { y: f + .892 }); b.put('teaglass', -.05, f + .87, -W / 2 + .35); b.loot('food', -.6, f + .87, -W / 2 + .36, .6);
      const cup = S(() => b.block(1.9, .3, .3, '#8d7a5c', -.35, y + 1.62, -W / 2 + .22, { k: 'board' })); up('van_cupboard', -.35, y + 1.62, -W / 2 + .22, cup);
      const seat = S(() => { b.block(1.1, .38, .5, wood, 1.75, f, -(W / 2 - .34), { k: 'board' }); b.block(1.06, .1, .48, d, 1.75, f + .38, -(W / 2 - .34), { k: 'cloth' }); }), seat2 = S(() => { b.block(.5, .38, 1.1, wood, 2.1, f, .22, { k: 'board' }); b.block(.48, .1, 1.08, d, 2.1, f + .38, .22, { k: 'cloth' }); }), table = S(() => b.block(.75, .035, .55, '#8d7a5c', 1.45, f + .68, -.22, { k: 'board' })); up('van_bench', 1.75, f, -(W / 2 - .34), seat); up('van_bench2', 2.1, f, .22, seat2); up('van_table', 1.45, f, -.22, table);
      b.loot('book', 1.3, f + .72, -.2, .6); b.loot('drink', 1.6, f + .72, -.25, .7); b.loot('junk', 2, f + .5, .4, .6); b.model('hanging_picture_frame_01', 2.38, f + .95, 0, { ry: -H2, solid: false, s: .7 }); b.prop('newspaper', -.6, f + .04, .3, { ry: b.r() * 6 });
      up('van_lamp', -.3, y + H - .052, 0, roof); b.lamp(-.3, y + H - .13, 0, { sw: 'van', flip: true, color: '#ffcf8a', power: 7, far: 6, bulb: .05 }); b.thing('switch', r + .12, f + 1.15, W / 2 - .042, { z: 'van', flip: 1 }, { ry: PI });
    });
    if (b.up()) b.slabs.push({ m: new T.Matrix4().compose(new T.Vector3(...b.spot(0, 0, 0).p), new T.Quaternion(...b.spot(0, 0, 0).q), new T.Vector3(1, 1, 1)), w: .3, d: .3, top: .02 });
  });
  b.seat('deck', -1.9, 0, 1.6, { ry: .3 }); real(b, 'side_table_01', -.9, 1.45, .1, { y: .02, loot: ['food', 'junk'], k: .5 }); b.loot('drink', -.9, .58, 1.45, .6); real(b, 'plastic_crate_01', 1.6, 1.1, .4, { y: .02, loot: 'junk', k: .6 }); real(b, 'propane_tank', 2.1, .75, 0, { y: .02 }); real(b, 'metal_trash_can', -3.2, .1, .5, { y: .02, loot: ['junk', 'food'], k: .6 }); real(b, 'plastic_monobloc_chair_01', -3.2, 3.05, 2.3, { y: .02 }); quiet(() => b.furnish.plant(1.3, 0, 1.7, .8, '#6f8a4a')); b.lamp(...lampAt, { bulb: .05, mode: 'dusk', color: '#ffcf8a', power: 11, far: 9 }); b.furnish.cone(3.9, 1.6);
  b.put('cactuspot', 1.35, .02, 1.75); coat(b);      // new: the plant beside the steps is one that can be taken along
}, { r: 7 });
