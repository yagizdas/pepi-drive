// The Park of Doors: a municipal garden that takes doors seriously. Three rows of them, each in the frame it deserves, one with its room still on it, a kiosk for whoever looks after them, and a gate that is a door frame too.
// First the skeleton: solids, dice, furniture, lamps, in an order that saved trips count by (add at the end only; quiet() in bones.js leaves out how the old one looked). Then draw(): what one sees, without solids and dice. The shapes: tools/forge/make/site_doorpark.py
import * as T from 'three'; import { hash, PI } from '../lib.js'; import { F, FIT, apron, mast } from './buildings.js'; import { bones } from './bones.js'; import { model } from './moulds.js';
import { real, aj, rich, current, light, lightswitch, wallLamp, board, lit } from './homes.js';

// what a frame is: how wide and deep a post (its inner edge is .48 from the middle), half the width, top and depth of the head
const KIND = {
  front: [.24, .25, .80, 3.02, .2], red: [.18, .2, .70, 2.68, .2], church: [.30, .28, .79, 3.48, .25], garden: [.14, .16, .86, 2.84, 1],
  hotel: [.38, .14, .88, 2.55, .2], large: [.1, .16, .58, 2.33, .17], privy: [.36, .12, .88, 2.66, .6], hatch: [.24, .16, .735, 2.5, .17],
  cell: [.34, .28, .90, 2.52, .3], saloon: [.18, .18, .98, 2.96, .15], shop: [.28, .15, .78, 2.8, .17], room: [.1, .16, .58, 2.33, .17],
};
const PAINT = { '#5a7a74': '#1d6b60', '#8a4a3a': '#a8331f', '#a07a38': '#cf8f1f', '#6a8290': '#2a5f8c', '#96706a': '#b05468', '#7f8a72': '#5c8a3c', '#6a5240': '#74431f' }, OWN = { red: '#96180f', church: '#7a4f2c', hotel: '#6b3f28', privy: '#9a8568', hatch: '#6b7d80', cell: '#77807a' };      // the colours of the old doors as they were once; some kinds have their own
const WEAR = { wood: .3, steel: .36, bare: .18, plastic: .25, concrete: .3, plaster: .5, plain: .25, sheet: .5, tile: .2 }, GREEN = '#2c5a40', BOARDS = '#356b4b';
for (const k of [...Object.keys(KIND), 'small']) FIT['park_' + k] = { lightswitch: FIT.motel.lightswitch, door: s => { const shop = k === 'shop', small = k === 'small', g = model(shop ? 'motelfit/door_glass' : 'doorpark/leaf_' + (k === 'room' || k === 'large' ? 'front' : k), { tint: { door: s.c }, wear: WEAR, mirror: s.side < 0 }); g.scale.set(s.w / (shop ? .9 : small ? .42 : .92), s.h / (shop ? 2.02 : small ? .84 : 2.1), 1); return g; } };

export const doorpark = b => {
  const nx = 6, nz = 3, dx = 3.1, dz = 4.6, s = b.ctx.sit, lucky = Math.floor(b.r() * nx), key = 'k' + b.seed, X = i => (i - (nx - 1) / 2) * dx, Z = j => 4 - j * dz, { put, quiet } = bones(b), P = { doors: [], lent: [], fence: [], Z }; let k = 0; apron(b, 6, 8); b.kits.pave.length -= 5;
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = X(i), z = Z(j), back = j === nz - 1 && i === lucky, n = j * nx + i + 1; if (!back && b.r() < .14) { b.prop('newspaper', x, .08, z, { ry: b.r() * 6 }); k++; P.lent.push({ x, z, n }); continue; }      // that one was fetched
    const c = b.pick(Object.keys(PAINT)), st = back ? 'wood' : b.pick(['wood', 'wood', 'wood', 'metal', 'glass']), fr = quiet(() => { for (const e of [-1, 1]) b.block(.1, 2.2, .16, '#c4bca8', x + e * .53, .04, z, { k: 'post' }); b.block(1.16, .12, .16, '#c4bca8', x, 2.2, z, { k: 'board' }); }).map(q => q.fr); P.doors.push({ x, z, j, n, back, st, c, fr, d: b.doors.length });
    b.door(x, .05, z, { w: .92, h: 2.1, c, spring: back ? 0 : 1, style: st, lock: back ? key : 0, hp: 120, trick: back ? 0 : k++ === 7 ? 'applause' : k === 12 ? 'knock' : undefined }); if (i % 3 === 0 && !back) b.gate(x, .05, z);
    if (back) { const A = { y: .04, c: '#a4573a', ci: '#8c9a78', t: .12, surf: 'brick', si: 'plaster', wear: .4, wi: .22 }; b.wall(2.6, 2.4, { ...A, x, z, c: '#d9b184', surf: 'plaster', wear: .3, holes: [{ x: 0, w: 1.0, h: 2.2, open: true, trim: false, dark: true }] }); b.gates.pop(); for (const e of [-1, 1]) b.wall(3, 2.4, { ...A, x: x + e * 1.3, z: z - 1.5, ry: e * PI / 2 }); b.wall(2.6, 2.4, { ...A, x, z: z - 3, ry: PI }); P.room = { x, z, roof: put(2.9, .1, 3.4, x, 2.44, z - 1.5, { c: '#8f897d' }) };
      b.in(() => { real(b, 'steel_frame_shelves_01', x - .6, z - 2.62, 0, { y: .06, loot: ['parts', 'rare', 'parts'], k: .62 }); real(b, 'ArmChair_01', x + .6, z - 2.32, -.4, { y: .06 }); real(b, 'side_table_01', x + .9, z - 1.3, -PI / 2, { y: .06, loot: ['bedside', 'food'], k: 1 }); b.put('lantern', x + .9, .64, z - 1.3); b.model('hanging_picture_frame_01', x + 1.23, 1.25, z - 1.2, { ry: -PI / 2, solid: false }); }); b.lamp(x, 2.2, z - 1.3, { mode: 'battery', color: '#ffc37a', power: 6, far: 5, bulb: .04 }); b.loot('rare', x - .7, .08, z - .8, 1); } }
  // the kiosk. It stood with one wall in the last door of the first row: a step to the right
  const hx = P.hx = 11.1, zf = P.zf = 5.6, W = 3, D = 3.2, H = 2.35, zc = zf - D / 2, zb = zf - D, base = b.solids.length; b.surf = { out: 'wood', in: 'wood', floor: 'wood', wear: .24, wi: .16, wf: .45, frame }; b.skin = 'wood'; b.room({ x: hx, z: zc, w: W, d: D, h: H, c: BOARDS, ci: '#c9bd97', base: '#77726a', fl: '#8a6a4a', roof: false, holes: { l: [{ x: .7, w: 1.1, h: .9, y: 1, glass: true }, { x: -.8, door: 'wood', c: '#a8331f', lock: s === 'alarm' ? key + 'h' : 0 }], f: [{ x: 0, w: 1.4, h: .9, y: 1, glass: true }] } }); b.skin = b.surf = null; delete b.kits.out;
  P.hut = { W, D, H, zc, base, last: b.solids.length, door: b.doors.length - 1, roof: put(W + .5, .2, D + .5, hx, F + H, zc, { c: '#5c564e' }) }; wallLamp(b, hx - W / 2 - .02, F + 1.8, zc - .08, -PI / 2);
  b.in(() => { real(b, 'wooden_table_02', hx + .2, zf - .62, PI, {}); b.table = [hx + .2, zf - .62, F + .81]; real(b, 'SchoolChair_01', hx + .1, zf - 1.35, 0, {}); real(b, 'steel_locker', hx + 1.02, zc - .1, -PI / 2, { loot: ['clothes', 'weapon', 'tools'], k: rich(b) + .1, ajar: aj(b) }); current(b, hx + .7, zb + .7, 0, { gen: false }); real(b, 'painted_wooden_nightstand', hx - .3, zb + .5, 0, { loot: ['bedside', 'till'], k: rich(b) }); b.put('place_key', b.chance(.5) ? hx + .1 : hx - .15, F + .82, zf - .6, { of: key }); b.loot('food', hx + .5, F + .81, zf - .6, rich(b)); light(b, hx, zc, 'hut', { h: 2.33, flip: lit(b) }); lightswitch(b, hx - 1.29, zc + .05, PI / 2, 'hut', lit(b)); board(b, hx + 1.29, 1.35, zf - .8, -PI / 2); });
  if (s === 'alarm') { const [x, z] = [hx + 2, zf - 2]; b.spots.push({ table: '=place_key', state: { of: key + 'h' }, seed: 1, p: b.spot(x, b.ctx.ground(x, z) + .1, z).p, ry: 1 }); }
  b.thing('tickets', 7.4, 0, 7.6, { style: 'park' }); P.mast = quiet(() => mast(b, -10.6, 7.4, 3.6, 'P', 1.1, 1.1, { ry: .5 })); b.lamp(0, 4.66, -.6, { mode: 'dusk', bulb: .085, power: 40, far: 20, color: '#ffe0a0' }); P.lamp = put(.16, 5.2, .16, 0, 0, -.6, { c: GREEN, m: 'metal', k: 'steel' }); b.loot('junk', X(1) + 1.3, .05, Z(1) - .8, .8); b.loot('luggage', X(4) + 1.3, .05, Z(0) - .8, .7); b.group(hx - 1.14, F + 1.05, zf + .04, 0, () => b.thing('phone', 0, 0, .1, { calls: 2 }));
  b.inn = [[hx - .2, zc], [X(2), Z(1) - 1.4], [X(3) + .6, Z(0) - 1.6], [X(1), Z(2) + 1.8]]; b.hide = [[hx + 2, zf - .6], [-10.6, 5.6], [hx - 2.2, zb - .5]]; b.back = [-14, -6, 0]; b.siren0 = [hx + 1.29, F + 2.02, zf - 1.7, -PI / 2]; b.front = [2.4, 8.4];
  // which door has which frame: every kind once before any comes again. The large one never in the first row
  const deck = { wood: ['front', 'red', 'church', 'garden', 'hotel', 'privy'], metal: ['hatch', 'cell'], glass: ['saloon', 'shop'] }, at = { wood: 0, metal: Math.floor(hash(b.seed % 997, 3) * 2), glass: Math.floor(hash(b.seed % 997, 5) * 2) }, far = d => Math.abs(d.x) + 3 * d.j, big = P.big = P.doors.filter(d => d.st === 'wood' && !d.back && d.j && !(d.j === 1 && Math.abs(d.x) < 2)).sort((p, q) => far(p) - far(q))[0];
  for (const d of P.doors) { const l = deck[d.st]; d.kind = d.back ? 'room' : d === big ? 'large' : l[at[d.st]++ % l.length]; const [w, t, hw, top, hd] = KIND[d.kind], [p, q, h] = d.fr.map(i => b.solids[i]), o = b.doors[d.d]; d.paint = OWN[d.kind] || PAINT[d.c]; o.look = 'park_' + d.kind; o.c = d.paint;
    for (const [m, e] of [[p, -1], [q, 1]]) { m.w = w; m.d = t; m.p[0] = d.x + e * (.48 + w / 2); } h.w = hw * 2; h.h = top - 2.2; h.d = hd; h.p[1] = 2.2 + h.h / 2; }      // the solids are as thick as what one sees
  b.doors[P.hut.door].look = 'park_room'; for (const t of b.things) if (t.t === 'switch') t.state.look = 'motel';
  // new: the gate, the chain beside it, the very large frame, a very small door, a bench
  P.gate = [...[-1, 1].map(e => put(.46, 2.93, .44, e * 1.34, 0, 9, { c: GREEN, k: 'post' })), put(3.1, 1.1, .1, 0, 2.93, 9, { c: '#2f3532', k: 'steel' })]; for (const [x0, n, l] of [[-1.56, 4, -1.95], [1.56, 2, 2.2]]) for (let i = 0; i < n; i++) P.fence.push({ ...put(Math.abs(l) - .02, .5, .08, x0 + (i + .5) * l, 0, 9, { c: '#4a4d49', k: 'steel' }), l, at: x0 + i * l });
  if (big) P.large = [...[-1, 1].map(e => put(.34, 3.72, .40, big.x + e * 1.21, 0, big.z, { c: '#efe8d6', k: 'post' })), put(2.8, .4, .42, big.x, 3.72, big.z, { c: '#efe8d6', k: 'board' })];
  P.small = { x: -9.72, z: 4, fr: [...[-1, 1].map(e => put(.07, .67, .12, -9.72 + e * .256, 0, 4, { c: '#efe8d6', k: 'post' })), put(.58, .34, .12, -9.72, .67, 4, { c: '#efe8d6', k: 'board' })].map(q => q.fr) }; b.door(-9.72, .02, 4, { w: .42, h: .84, c: '#c2452c', spring: 1, style: 'wood', hp: 60, look: 'park_small' }); b.seat('bench', 0, .03, -8.1);
  draw(b, P);
};

/* ================= WHAT IT LOOKS LIKE ================= */
// a box with only those sides that one can see. L R x, B T y, K F z; y: its foot
const SIDES = { L: [-1, 0, 0], R: [1, 0, 0], B: [0, -1, 0], T: [0, 1, 0], K: [0, 0, -1], F: [0, 0, 1] };
function cut(b, w, h, d, c, x, y, z, { sides = 'LRTFK', ...o }) {
  const P = [], N = [], C = []; for (const k of sides) { const n = SIDES[k], u = n[1] ? [1, 0, 0] : [n[2], 0, -n[0]], v = n[1] ? [0, 0, -n[1]] : [0, 1, 0]; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { const p = n.map((q, a) => q + u[a] * i + v[a] * j); P.push(p[0] * w / 2, (p[1] + 1) * h / 2, p[2] * d / 2); N.push(...n); C.push(c.r, c.g, c.b); } }
  const g = new T.BufferGeometry(); for (const [k, a] of [['position', P], ['normal', N], ['color', C]]) g.setAttribute(k, new T.Float32BufferAttribute(a, 3)); return b.raw(g, x, y, z, o);
}
// round an opening of the kiosk: boards outside, flatter ones inside, a sash with one bar. Every side leaves with its piece of wall
function frame(b, q) {
  const { x, y, w, h, t, glass } = q, L = b.solids.length, left = L - (y > 0 ? 3 : 2), right = L + (glass ? 1 : 0), over = L - 1, C = new T.Color('#e6dcc0'), D = new T.Color('#c9bd9c'), s = (W, H, X, Y, fr, sides) => { cut(b, W, H, .15, C, X, Y, .05, { surf: 'wood', wear: .28, fr, sides: sides + 'F' }); b.in(() => cut(b, W, H, .14, C, X, Y, -.045, { surf: 'wood', wear: .2, fr, sides: sides + 'K' })); };
  for (const e of [-1, 1]) s(.11, h, x + e * (w / 2 + .025), y, e < 0 ? left : right, 'LR'); s(w + .22, .11, x, y + h - .03, over, 'LRBT'); if (!glass) return cut(b, w - .04, .02, t + .06, new T.Color('#8a6f50'), x, y, 0, { surf: 'wood', wear: .5, fr: -1, sides: 'TF' }); s(w + .22, .07, x, y - .045, L - 2, 'LRBT');
  for (const [W, H, X, Y] of [[w - .06, .045, x, y + .025], [w - .06, .045, x, y + h - .075], [.045, h - .1, x - w / 2 + .05, y + .05], [.045, h - .1, x + w / 2 - .05, y + .05], [.035, h - .1, x, y + .05]]) cut(b, W, H, .05, D, X, Y, 0, { surf: 'wood', wear: .25, fr: L, sides: 'FK' });
}
function draw(b, P) {
  const { Z, hx, zf, hut } = P, seed = Math.floor(b.seed || 0) % 9973, col = c => new T.Color(c), sh = (c, t) => col(c).multiplyScalar(t), M = (n, x, y, z, o) => b.mould('doorpark/' + n, x, y, z, { wear: WEAR, fr: -1, ...o }), slab = (w, h, d, c, x, y, z, surf, o) => cut(b, w, h, d, c, x, y, z, { surf, wear: .35, fr: -1, ...o });
  // the solid that something leaves with: the same answer as belong() in buildings.js gives for the writing on it
  const hold = (x, y, z) => { let best = -1, bd = 1e9; b.solids.forEach((s, i) => { if (Math.hypot(x - s.p[0], z - s.p[2]) > 4) return; const q = new T.Quaternion(...s.q).invert(), l = new T.Vector3(x - s.p[0], y - s.p[1], z - s.p[2]).applyQuaternion(q), d = Math.hypot(Math.max(0, Math.abs(l.x) - s.w / 2), Math.max(0, Math.abs(l.y) - s.h / 2), Math.max(0, Math.abs(l.z) - s.d / 2)), k = d + Math.min(.2, s.w * s.h * s.d * .02); if (d <= .4 && k < bd) { bd = k; best = i; } }); return best; };
  const sign = (f, w, h, x, y, z, k, o = {}) => b.group(x, y, z, o.ry || 0, () => { b.sign(f, w * k, h * k, 0, -h / 2, -.032 / k, { bg: null, ...o, rx: 0, ry: 0 }); b.signs.at(-1).m.scale(new T.Vector3(1 / k, 1 / k, 1 / k)); }, { rx: o.rx });      // painted k times as fine as others; x, y, z: its middle, exactly there
  ground(); frames(); house(); gate(); kiosk(); iron();

  /* ---------- gravel, three walks and one across them, bricks on edge between the beds ---------- */
  function ground() {
    const w = 22.4, d = 19, g = new T.PlaneGeometry(w, d, 7, 6).rotateX(-PI / 2).toNonIndexed(), p = g.attributes.position, c = new Float32Array(p.count * 4), G = col('#8a7458'), L = col('#a08a68'), m = new T.Color(); g.deleteAttribute('uv');
    for (let i = 0; i < p.count; i++) { let x = p.getX(i), z = p.getZ(i); if (Math.abs(Math.abs(x) - w / 2 + w / 7) < .1) p.setX(i, x = Math.sign(x) * (w / 2 - 1.3)); if (Math.abs(Math.abs(z) - d / 2 + d / 6) < .1) p.setZ(i, z = Math.sign(z) * (d / 2 - 1.1)); const e = Math.min(w / 2 - Math.abs(x), d / 2 - Math.abs(z)), q = hash(Math.round(x * 3), Math.round(z * 3), seed); m.copy(G).lerp(L, q); c.set([m.r, m.g, m.b, e < .1 ? 0 : e < 1.7 ? .75 + .25 * q : 1], i * 4); } g.setAttribute('color', new T.BufferAttribute(c, 4)); b.raw(g, 0, .022, 0, { m: 'pave' });
    const stone = col('#b7a68b'), kerb = col('#8e4a33'), walk = (x0, x1, z0, z1, sides = 'TFK') => slab(x1 - x0, .045, z1 - z0, stone, (x0 + x1) / 2, 0, (z0 + z1) / 2, 'block', { sides }), edge = (x0, x1, z0, z1, h = .09) => slab(x1 - x0, h, z1 - z0, kerb, (x0 + x1) / 2, 0, (z0 + z1) / 2, 'brick', { sides: x1 - x0 > z1 - z0 ? 'TFK' : 'TLR' });
    walk(-.8, .8, -8.6, 8.75); for (const j of [0, 1, 2]) { const z = Z(j) + 1.55; for (const [a, e] of [[-9.2, -.8], [.8, 9.2]]) { walk(a, e, z - .5, z + .5, 'T'); for (const q of [-1, 1]) edge(a, e, z + q * .55 - .05, z + q * .55 + .05, .075); } }
    walk(8.85, 9.5, 2.5, 4.95); walk(9.2, 12.6, 5.75, 6.6); M('step', 9.06, 0, 3.2, { s: [.42, 1, .78] });
    for (const s of [-1, 1]) { edge(s < 0 ? -10.4 : 1.6, s < 0 ? -1.6 : 8.4, 8.72, 8.82); edge(s < 0 ? -10.4 : 1.1, s < 0 ? -1.1 : 9.4, -8.75, -8.65); } edge(-10.4, -10.3, -8.65, 8.72); slab(.7, .05, .6, col('#a79d8d'), 7.4, 0, 7.6, 'concrete');
  }

  /* ---------- a frame round every door ---------- */
  function frames() {
    const PARTS = { large: 'plain', room: 'plain' }, TINT = { garden: () => ({ paint: GREEN }), shop: d => ({ paint: d.paint }), hatch: () => ({ steel: '#54686d' }) }; let said = 0;
    for (const d of P.doors) { const { x, z, kind, fr } = d, n = PARTS[kind] || kind, o = { tint: TINT[kind]?.(d) }, large = kind === 'large';
      b.group(x, 0, z, 0, () => { M(n + '_post', 0, 0, 0, { ...o, fr: fr[0] }); M(n + '_post', 0, 0, 0, { ...o, fr: fr[1], mirror: true }); M(n + '_head', 0, 0, 0, { ...o, fr: fr[2] }); if (kind === 'hotel') for (const k of [0, 1]) M('hotel_lamp', 0, 0, 0, { fr: fr[k], mirror: !!k }); });
      if (kind === 'room') M('step', x, 0, z + .46, { s: [.9, 1, .54] }); else M('step', x, 0, z, { s: [large ? 1.72 : 1, 1, 1] });
      if (kind === 'saloon' && !said++) sign('SALOON', 1.14, .30, x, 2.50, z + .038, 1.6, { fg: '#ead9a8', font: 'script' }); }
    for (const d of P.lent) { M('step', d.x, 0, d.z, {}); }
    if (P.large) { const [l, r, t] = P.large.map(s => s.fr); b.group(P.big.x, 0, P.big.z, 0, () => { M('large_post', 0, 0, 0, { fr: l }); M('large_post', 0, 0, 0, { fr: r, mirror: true }); M('large_head', 0, 0, 0, { fr: t }); M('large_hinges', 0, 0, 0, { fr: l }); M('large_strike', 0, 0, 0, { fr: r }); }); }
    const { x, z, fr } = P.small; M('small_post', x, 0, z, { fr: fr[0] }); M('small_post', x, 0, z, { fr: fr[1], mirror: true }); M('small_head', x, 0, z, { fr: fr[2] }); M('step', x, -.03, z, { s: [.52, 1, .6] });
  }

  /* ---------- the room that came with its door: one good side, and three that stood between other rooms ---------- */
  function house() {
    const { x, z, roof } = P.room, fr = roof.fr, CREAM = col('#e6dcc4'), BRICK = col('#a4573a'); slab(2.9, .1, 3.4, col('#6a5f54'), x, 2.44, z - 1.5, 'sheet', { fr, big: true, sides: 'LRBTFK' }); slab(3, .16, .12, CREAM, x, 2.50, z + .22, 'wood', { fr, sides: 'LRBTFK' }); slab(2.96, .05, .2, col('#8a5138'), x, 2.66, z + .19, 'sheet', { fr, sides: 'LRBTFK' }); slab(.46, .62, .4, BRICK, x + .8, 2.54, z - 2.4, 'brick', { fr }); slab(.56, .07, .5, col('#c9bda4'), x + .8, 3.16, z - 2.4, 'concrete', { fr }); b.cyl(.09, .11, .3, () => col('#a85a3c'), x + .8, 3.23, z - 2.4, { surf: 'plaster', wear: .1, seg: 6, fr });
    b.in(() => { slab(2.46, .012, 2.86, col('#8a6242'), x, .05, z - 1.5, 'wood', { sides: 'T' }); slab(1.5, .008, 1.3, col('#7d2f2c'), x - .1, .064, z - 1.1, 'plain', { sides: 'T' }); slab(1.3, .003, 1.1, col('#c9a86a'), x - .1, .072, z - 1.1, 'plain', { sides: 'T' }); slab(1.22, .003, 1.02, col('#7d2f2c'), x - .1, .075, z - 1.1, 'plain', { sides: 'T' }); });
    for (const e of [-1, 1]) slab(.16, 2.38, .03, CREAM, x + e * 1.21, .04, z + .075, 'wood', { fr: hold(x + e * 1.0, 1.2, z) });
  }

  /* ---------- the gate: a door frame for the whole park ---------- */
  function gate() {
    const [l, r, t] = P.gate.map(s => s.fr), o = { tint: { green: GREEN } }; b.group(0, 0, 9, 0, () => { M('gate_post', 0, 0, 0, { ...o, fr: l }); M('gate_post', 0, 0, 0, { ...o, fr: r, mirror: true }); M('gate_arch', 0, 0, 0, { fr: t }); M('gate_hinges', 0, 0, 0, { fr: l }); M('gate_strike', 0, 0, 0, { fr: r }); });
    // letters of iron in a bow, between the two hoops
    const name = (g, w, h) => { const m = w / 3.4, R = 1.525 * m, cy = h + .83 * m; g.fillStyle = '#1f2624'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = `900 ${.40 * m}px Georgia,"Times New Roman",serif`; const s = [...'PARK OF DOORS'], W = s.map(c => (c === ' ' ? .15 * m : g.measureText(c).width) + .035 * m), all = W.reduce((a, c) => a + c, 0), k = Math.min(1, 1.52 * R / all); let a = -all * k / R / 2; s.forEach((c, i) => { const d = W[i] * k / R; a += d / 2; g.save(); g.translate(w / 2 + Math.sin(a) * R, cy - Math.cos(a) * R); g.rotate(a); g.scale(k, 1); g.fillText(c, 0, 0); g.restore(); a += d / 2; }); };
    for (const s of [1, -1]) sign(name, 3.4, 1.05, 0, 3.475, 9 + s * .004, 1.7, { ry: s < 0 ? PI : 0 }); slab(2.15, .06, .5, col('#a79d8d'), 0, 0, 9, 'concrete');
    for (const f of P.fence) { const s = Math.sign(f.l); M('chain', f.at, 0, 9, { s: [Math.abs(f.l) - .03, 1, 1], fr: f.fr, mirror: s < 0 }); M('bollard', f.at + f.l - s * .04, 0, 9, { fr: f.fr }); }
  }

  /* ---------- the kiosk ---------- */
  function kiosk() {
    const { W, D, H, zc, base, last, roof } = hut, CREAM = col('#e6dcc0'); slab(W + .12, F, D + .12, col('#8f877a'), hx, 0, zc, 'block', { fr: base, sides: 'LRTFK' }); M('roof', hx, F + H - .02, zc, { fr: roof.fr, tint: { roof: '#8fae9c' } }); M('vane', hx, F + H - .02, zc, { fr: roof.fr }); b.in(() => slab(W - .1, .03, D - .1, col('#d8cdaa'), hx, F + H - .03, zc, 'wood', { fr: roof.fr, sides: 'B' }));
    for (let i = base + 1; i < last; i++) { const s = b.solids[i]; if (s.k === 'glass') continue; const y = s.p[1] - s.h / 2, low = y < F + .1; b.group(s.p[0], y, s.p[2], 2 * Math.atan2(s.q[1], s.q[3]), () => { const n = Math.max(1, Math.round(s.w / .40)); for (let j = 0; j < n && s.h > .5; j++) slab(.016, s.h - (low ? .30 : .02), .02, sh(BOARDS, .28), -s.w / 2 + s.w * (j + .5) / n, low ? .27 : 0, s.d / 2, 'wood', { fr: i, wear: .1, sides: 'F' }); if (low) slab(s.w, .26, .03, sh(BOARDS, .6), 0, .01, s.d / 2 + .015, 'wood', { fr: i, wear: .3, sides: 'TF' }); }); }
    for (const [x, z] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) { const X0 = hx + x * W / 2, Z0 = zc + z * D / 2; slab(.11, H + .05, .11, CREAM, X0, F, Z0, 'wood', { fr: hold(X0 - x * .15, 1.2, Z0 - z * .05), wear: .28, sides: 'LRFK' }); }
    M('counter', hx, F + .98, zf + .045, { fr: hold(hx, .7, zf - .1), tint: { green: CREAM } }); slab(1.24, .24, .025, col('#21466a'), hx, F + 2.02, zf + .035, 'steel', { fr: hold(hx, F + 2.1, zf - .1) }); sign('TICKETS', 1.1, .19, hx, F + 2.14, zf + .050, 2, { fg: '#efe8d4' });
  }

  /* ---------- lamp, the P, and what one sees of it all from far away ---------- */
  function iron() {
    const o = { tint: { green: GREEN, blue: '#21466a' } }, [post, box] = P.mast; M('lamp', 0, 0, -.6, { ...o, fr: P.lamp.fr }); b.cyl(.60, .64, .10, () => col('#b9b0a0'), 0, 0, -.6, { surf: 'concrete', wear: .4, seg: 8, fr: -1, big: false });
    M('psign', post.x, 0, post.z, { ...o, fr: post.fr }); b.group(box.x, 4.25, box.z, .5, () => { M('pplate', 0, 0, 0, { ...o, fr: box.fr }); for (const s of [1, -1]) sign('P', .9, .95, 0, 0, s * .0525, 1, { lit: true, fg: '#efe8d4', ry: s < 0 ? PI : 0 }); });
    b.far(.14, 5.2, .14, GREEN, 0, 0, -.6); b.far(1.3, 1.3, .14, '#21466a', -10.6, 3.6, 7.4, { ry: .5 }); for (const s of [-1, 1]) b.far(.44, 2.9, .4, GREEN, s * 1.34, 0, 9); b.far(3, .5, .1, '#2f3532', 0, 3.2, 9); b.far(3.4, 1, 3.6, '#8fae9c', hx, F + 2.4, zf - 1.6); for (const d of P.doors) { const l = d.kind === 'large'; b.far(l ? 2.7 : 1.3, l ? 4 : 2.5, .15, d.paint, d.x, 0, d.z); }
  }
}
