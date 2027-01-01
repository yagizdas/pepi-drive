// The yard of the grinder: a ramp up from the road, a roof on riveted posts over the machine (crusher.js), a hut whose window looks at it, pressed cars in stacks and the crane that put them there.
// First the skeleton: solids, dice, things, lamps, in an order that saved trips count by (add at the end only). Then how it looks (modelled in tools/forge/make/site_grinder.py), without solids and dice.
import * as T from 'three'; import { PI, hash, clamp, lerp } from '../lib.js'; import { F, alpha, apron, mast } from './buildings.js'; import { bones } from './bones.js'; import { dim, real, aj, light, lightswitch } from './homes.js';
import * as FILL from './filling/fittings.js';
const S = 'grinder/', H2 = PI / 2, ORANGE = '#a5772c', MUSTARD = '#bd8529', OXIDE = '#7a4632', NIGHT = '#2c3233', CREAM = '#d6c9a8', WALL = { '#7a7466': '#8c9a86', '#6d7870': '#7f979a', '#80705c': '#b09a72' };
const PAINT = { '#7d3f34': '#8f4a3e', '#4f6a78': '#6a858e', '#97803e': '#b0924f', '#6d7468': '#7c8060', '#8e897e': '#bfb598', '#5f4a3c': '#9a6a55' };      // the paint of a pressed car by the colour its solid has
const H = 6.2, mx = -3, mz = -3.4, hx = 5.6, hz = -7, W = 4, D = 3.2;      // top of the posts; the machine; the hut and its size

export const grinder = b => {
  const { put, quiet } = bones(b), rust = '#74482c', P = { posts: [], pads: [], stacks: [] }, tin = P.tin = b.pick(['#7a7466', '#6d7870', '#80705c']), stains = (r, n) => { for (let i = 0; i < n; i++) { b.r(); b.r(); b.jit(r); b.jit(r); b.r(); } };
  b.surf = { out: 'wood', in: 'wood', floor: 'wood', wear: .5, wi: .34, wf: .6, frame: (b, q) => FILL.frame(b, { trim: CREAM, ...q }) }; b.near = true; quiet(() => { apron(b, 22, 1.1); stains(7, 16); });
  // the ramp: a wedge of concrete
  const L = 9.6, rise = 1.46, a = Math.atan2(rise, L), len = Math.hypot(rise, L); P.ramp = put(3.5, .24, len, mx, rise / 2 - .26, L / 2 - .02, { rx: a, c: '#8a8377' }); for (const s of [-1, 1]) b.furnish.cone(mx + s * 2.2, L + .5, 0);
  b.serve('crusher', mx, 0, mz, {});
  // the roof on six posts, sheets at the back
  for (const x of [mx - 2.9, mx + 2.9]) for (const z of [.2, mz, -8.6]) { P.posts.push(put(.2, H, .2, x, 0, z, { m: 'metal', k: 'steel', c: rust })); P.pads.push(put(.5, .12, .5, x, 0, z, { c: '#7d766a' })); }
  b.group(mx, H + .16, -4.2, 0, () => { P.roof = put(7.6, .08, 10.6, 0, 0, 0, { rz: .05, m: 'metal', c: dim(tin, .8) }); }); quiet(() => { for (let i = 0; i < 18; i++) if (!b.chance(.08)) { b.r(); b.r(); b.r(); } }); P.back = put(5.9, 3.4, .1, mx, .1, -8.75, { k: 'tin', c: tin });
  [P.mast, P.board] = quiet(() => mast(b, 8.6, 9.2, 5.4, 'GRINDER', 2.8, 1)); for (const z of [-1.2, -6]) { b.model('hanging_industrial_lamp', mx, H - 1.45, z, { solid: false }); b.lamp(mx, H - 1.4, z, { mode: 'dusk', color: '#ffcf86', power: 34, far: 14, bulb: .05 }); } b.lamp(8.6, 5, 9.8, { mode: 'dusk', color: '#ffc98a', power: 22, far: 14 });
  // the hut. Its foot and its roof are drawn below
  const holes = { f: [{ x: -.9, door: 'metal', c: '#8b3a26' }, { x: .85, w: 1.4, h: 1, y: 1, glass: true, nx: 2 }], l: [{ x: 0, w: 1.3, h: .9, y: 1.1, glass: true, nx: 2 }] }, n0 = b.solids.length; b.room({ x: hx, z: hz, w: W, d: D, h: 2.6, c: WALL[tin], ci: '#a39d8a', fl: '#8a7558', cl: '#a3967e', top: NIGHT, base: '#77726a', holes });
  P.hut = b.solids.slice(n0).map((s, i) => ({ ...s, fr: n0 + i })); { const gone = b.kits.out.filter(g => g.fr === n0 || g.fr === b.solids.length - 1); b.kits.out = b.kits.out.filter(g => !gone.includes(g)); if (!b.kits.out.length) delete b.kits.out; delete b.kits.in; b.big.splice(0, b.big.length, ...b.big.filter(g => !gone.includes(g))); }
  quiet(() => { for (const [l, k] of [[W, 'f'], [W, ''], [D, ''], [D, 'l']]) for (let i = 0, n = Math.round(l / .3); i < n; i++) b.r(); });      // the dice of the strips that were on it
  b.in(() => { real(b, 'metal_office_desk', hx + 1.3, hz - .4, -PI / 2, { loot: ['office', 'tools', 'coins', 'electric'], k: .5, ajar: aj(b) }); real(b, 'SchoolChair_01', hx + .5, hz - .3, PI / 2 + .4, {}); real(b, 'steel_locker', hx - 1.5, hz - 1.1, 0, { loot: ['tools', 'clothes', 'weapon'], k: .5, ajar: aj(b) }); real(b, 'worn_metal_rack', hx + .1, hz - 1.08, 0, { loot: ['tools', 'parts', 'fluids'], k: .45 }); b.loot('food', hx + 1.2, F + .82, hz - .9, .6); light(b, hx, hz, 'hut', { h: 2.58, tube: 1, flip: true }); lightswitch(b, hx - .2, hz + D / 2 - .21, PI, 'hut', true); });
  // cubes nobody came back for, tyres, and what is waiting for its turn
  const paints = ['#7d3f34', '#4f6a78', '#97803e', '#6d7468', '#8e897e', '#5f4a3c'], stack = (x, z, n, ry) => { const l = []; P.stacks.push(l); for (let i = 0; i < n; i++) b.group(x + b.jit(.08), i * .94, z + b.jit(.08), ry + b.jit(.1), () => { const c = b.pick(paints), w = 1.5 + b.r() * .3; l.push({ c, w, ...put(w, .92, 1.15, 0, 0, 0, { m: 'metal', k: 'steel', c: dim(c, .8) }), paint: PAINT[c] }); for (let j = 0; j < 9; j++) { b.r(); b.r(); b.r(); b.r(); b.chance(.6); b.r(); b.r(); b.r(); } for (let j = 0; j < 4; j++) for (let i = 0; i < 6; i++) b.r(); }); };
  stack(8.6, -3.4, 3, .1); stack(8.7, -2, 2, -.05); stack(-9.3, -4.8, 3, 1.5); stack(-9.4, -6.9, 4, 1.55); stack(-9.2, -2.9, 1, 1.4); for (const [x, z, n] of [[2.4, -8.2, 5], [3, -8.6, 3], [2.1, -7.4, 2]]) for (let i = 0; i < n; i++) b.furnish.tyre(x + b.jit(.03), .03 + i * .2, z + b.jit(.03)); real(b, 'Barrel_01', -6.7, -8.2, 0, { y: .03 }); real(b, 'Barrel_01', -7.3, -7.9, 0, { y: .03 }); for (const [x, z] of [[1.6, -5.6], [2.6, .6], [6.4, -3.4], [-7.2, -1.2]]) b.loot('junk', x, .03, z, .75); b.loot('parts', 4.2, .03, -4.4, .8); b.loot('parts', -7.4, .03, 1.2, .6);
  b.put('scrap', 1.9, .03, -3.2, { v: 3 }); b.car(6.6, 2.6, .5 + b.jit(.3), .95); if (b.chance(.5)) b.car(-9, 3.4, PI - .3, .95);
  // new solids, behind all the others: the crane, and the desk with the dials under the window
  P.foot = put(1.3, .5, 1.3, -7.7, 0, -10.2, { c: '#8a8377', k: 'stone' }); P.tower = put(.62, 5.6, .62, -7.7, .55, -10.2, { c: OXIDE, k: 'steel' }); P.desk = put(.3, .27, 1.2, hx - W / 2 + .35, F + .78, hz + .24, { c: '#5b6f63', k: 'box' });
  for (const d of b.doors) d.look = 'workshop'; for (const t of b.things) if (t.t === 'switch') t.state.look = 'workshop';
  draw(b, P, stains); b.surf = null;
};

function draw(b, P) {
  const seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould(n.includes('/') ? n : S + n, x, y, z, { ...o, fr: s ? s.fr : -1 }), iron = { tint: { iron: OXIDE }, wear: { steel: .52, bare: .4 } };
  yard(); piece(P.ramp, 'ramp', mx, 0, .07, { wear: { concrete: .7, steel: .6, bare: .35 } });
  for (const s of P.pads) piece(s, 'pad', s.x, 0, s.z, { wear: .6 }); for (const s of P.posts) { const e = s.x < mx ? 1 : -1; piece(s, 'post', s.x, .145, s.z, iron); piece(s, 'brace', s.x + e * .1, H - 1.22, s.z, { ...iron, mirror: e < 0 }); }
  roof(); crane(); cubes(); hut(); road(); far();

  /* ---------- concrete, poured in fields, older and dirtier towards the machine. Sand lies on its rim ---------- */
  function yard() {
    const Q = [[], [], []], y = .028, base = new T.Color('#6f675b'), nx = 6, nz = 4, x0 = -10.2, x1 = 10.1, z0 = -11.6, z1 = 2.1, X = i => lerp(x0, x1, i / nx), Z = j => lerp(z0, z1, j / nz), oil = [[-1.1, .8, 1.5, .5], [1.2, -4.4, 1.5, .55], [-3, -8, 1.6, .45], [-7.4, -4, 1.7, .6], [4.6, -3.2, 1.3, .6], [7.2, .6, 1.7, .5]];
    const at = (i, j) => { const out = i === 0 || i === nx || j === 0 || j === nz; return [X(i) + (out ? .5 * (rnd(i, j + 70) - .5) : 0), Z(j) + (out ? .5 * (rnd(i + 70, j) - .5) : 0)]; }, col = (x, z, k) => { let d = 1; for (const [a, c, r, q] of oil) d = Math.min(d, lerp(q, 1, clamp(Math.hypot(x - a, z - c) / r))); return base.clone().multiplyScalar(k * d); }, sand = new T.Color(b.ctx.sand).multiplyScalar(.9);
    const tri = (...v) => { const [a, e, d] = v, up = (e[2] - a[2]) * (d[0] - a[0]) - (e[0] - a[0]) * (d[2] - a[2]); for (const q of up > 0 ? v : [a, d, e]) { Q[0].push(q[0], q[1], q[2]); Q[1].push(0, 1, 0); Q[2].push(q[3].r, q[3].g, q[3].b); } }, black = new T.Color('#37312a');
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {      // every field: its four corners, drawn in by the joint, and 2 x 2 points between; one in six has lost a corner
      const c = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], k = .86 + .24 * rnd(i, j), n = 3, g = .012, p = (u, v) => { const x = lerp(lerp(c[0][0], c[1][0], u), lerp(c[3][0], c[2][0], u), v), z = lerp(lerp(c[0][1], c[3][1], v), lerp(c[1][1], c[2][1], v), u), rim = (i === 0 && !u) || (i === nx - 1 && u === 1) || (j === 0 && !v) || (j === nz - 1 && v === 1); if (rim) { const o = .9 * (rnd(Math.round(x * 3), Math.round(z * 3)) - .4); return [x + (i || u ? i === nx - 1 && u === 1 ? o : 0 : -o), -.03, z + (j || v ? j === nz - 1 && v === 1 ? o : 0 : -o), sand]; } return [x + g * (u ? u === 1 ? -1 : 0 : 1), y, z + g * (v ? v === 1 ? -1 : 0 : 1), col(x, z, k * (.9 + .2 * rnd(i * 9 + u * 3, j * 9 + v * 3)))]; };
      const U = [0, .1, .5, .9, 1].filter(u => (u !== .1 || i === 0) && (u !== .9 || i === nx - 1)), V = [0, .1, .5, .9, 1].filter(u => (u !== .1 || j === 0) && (u !== .9 || j === nz - 1)), lost = rnd(i, j + 40) < .2; for (let u = 1; u < U.length; u++) for (let v = 1; v < V.length; v++) { const A = p(U[u - 1], V[v - 1]), B = p(U[u], V[v - 1]), C = p(U[u], V[v]), E = p(U[u - 1], V[v]); tri(A, B, C); if (!(lost && u === 1 && v === V.length - 1)) tri(A, C, E); else { const M = [(A[0] + C[0]) / 2, y, (A[2] + C[2]) / 2, A[3]], k2 = [E[0] * .5 + A[0] * .5, y, E[2] * .5 + A[2] * .5, E[3]], k3 = [E[0] * .5 + C[0] * .5, y, E[2] * .5 + C[2] * .5, E[3]]; tri(A, C, k3); tri(A, k3, k2); } }
    }
    const strip = (xa, za, xb, zb) => { const o = [[xa, za], [xb, za], [xb, zb], [xa, zb]].map(([x, z]) => [x, y - .012, z, black]); tri(o[0], o[1], o[2]); tri(o[0], o[2], o[3]); }; for (let i = 1; i < nx; i++) strip(X(i) - .03, z0 + .8, X(i) + .03, z1 - .8); for (let j = 1; j < nz; j++) strip(x0 + .8, Z(j) - .03, x1 - .8, Z(j) + .03);
    // what ran out of the machine, out of cubes and cars: its edge has the colour of the concrete
    [[-.4, -4.5, .8, .30], [-3.2, -8.0, .9, .25], [1.3, .9, .55, .42], [-7.9, -4.3, .7, .4], [6.9, -2.9, .6, .42]].forEach(([x, z, r0, k], no) => { const n = 11, P0 = [], P1 = [], h = y + .010, c = [x, h, z, col(x, z, k * .8)]; for (let i = 0; i < n; i++) { const a = i / n * PI * 2, R = r0 * (.8 + .5 * rnd(no * 13 + i, 31) + .18 * Math.sin(a * 2 + no)), q = f => [x + Math.cos(a) * R * f, z + Math.sin(a) * R * f * .8]; P0.push([q(1)[0], h, q(1)[1], col(...q(1), .98)]); P1.push([q(.72)[0], h, q(.72)[1], col(...q(.72), k * (.9 + .5 * rnd(no + i, 7)))]); } for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri(c, P1[i], P1[j]); tri(P1[i], P0[i], P0[j]); tri(P1[i], P0[j], P1[j]); } });
    const q = new T.BufferGeometry(); ['position', 'normal', 'color'].forEach((k, i) => q.setAttribute(k, new T.Float32BufferAttribute(Q[i], 3))); b.raw(q, 0, 0, 0, { surf: 'concrete', wear: .8, fr: -1 });
    // out to the road: rolled earth, thinner at its sides
    const { off, roadW, ground } = b.ctx, ze = off - roadW / 2 + .6, zs = 1.0, w = 22, e = new T.PlaneGeometry(w, ze - zs, 11, 9).rotateX(-PI / 2).translate(0, 0, (zs + ze) / 2), p = e.attributes.position, l = new Float32Array(p.count * 3), c = new T.Color('#57524a').lerp(new T.Color(b.ctx.sand), .5); for (let i = 0; i < p.count; i++) { p.setY(i, Math.max(-.6, ground(p.getX(i), p.getZ(i))) + .045); c.toArray(l, i * 3); } e.computeVertexNormals(); e.setAttribute('color', new T.BufferAttribute(l, 3)); const g = e.toNonIndexed(); g.deleteAttribute('uv');
    alpha(g, (x, z) => clamp((Math.min(w / 2 - Math.abs(x), z - zs) - .9 + .9 * Math.sin(z * .9 + b.seed) * Math.sin(z * .37 + x * .5 + 1)) / 1.7)); b.raw(g, 0, 0, 0, { m: 'pave', fr: -1 });
  }

  /* ---------- the roof: trusses, purlins, ten sheets, a board round them, and on top the name ---------- */
  function roof() {
    const s = P.roof, sheet = i => { const k = rnd(i, 3); return { tint: { tin: i === 3 || i === 7 ? '#b9bf9c' : dim(k < .25 ? '#8a5a3e' : P.tin, .95 + .4 * rnd(i, 4)) }, wear: { sheet: i === 3 || i === 7 ? .2 : .35 + .45 * rnd(i, 5) } }; }, bd = { tint: { band: NIGHT, trim: MUSTARD }, wear: .46 };
    for (const z of [.2, mz, -8.6]) piece(s, 'truss', mx, H, z, iron);
    b.group(mx, H + .16, -4.2, 0, () => {
      for (const x of [-3.5, -1.75, 0, 1.75, 3.5]) piece(s, 'purlin', x, .075, 0, { ...iron, s: [1, 1, 10.5] });
      for (let i = 0; i < 10; i++) b.group(0, .078 + i % 2 * .006, -4.77 + i * 1.06, H2, () => piece(s, 'sheet1', 0, 0, 0, { ...sheet(i), s: [1, 1, 7.66] }));
      for (const [x, z, ry, l] of [[0, 5.3, 0, 7.66], [0, -5.3, PI, 7.66], [3.81, 0, H2, 10.66], [-3.81, 0, -H2, 10.66]]) piece(s, 'fascia', x, .08, z, { ...bd, ry, s: [l, 1, 1] });
      b.sign('ANYTHING BECOMES SCRAP.   DEPOTS BUY IT.', 5.6, .25, 0, -.115 + .005, 5.338, { bg: null, fg: '#e8b65c', fr: s.fr });
    }, { rz: .05 });
    // the letters stand on the front edge, before a wheel with teeth
    b.group(mx, H + .98, .72, 0, () => { piece(s, 'scaffold', 0, 0, -.1, iron); piece(s, 'wheel', 0, .52, -.06, { tint: { wheel: '#4c4a45', edge: '#b3391f', rim: MUSTARD }, wear: { steel: .5 } }); let x = -3.02; for (const c of 'GRINDER') { const w = { I: .27, N: .82, E: .72 }[c] || .78; piece(s, 'l_' + c, x, 0, .16, { tint: { rim: '#8f3320', edge: '#3a2a22' }, wear: { steel: .4 } }); x += w + .175; } });
    for (let i = 0; i < 4; i++) piece(s, 'swag', mx - 2.82 + i * 1.88, H - .07 + .05 * (-2.82 + i * 1.88), 1.19, { s: [.94, 1, 1], rz: .05, wear: .4 });
    for (let i = 0; i < 5; i++) { b.group(mx - 2.38 + i * 1.19, .12, -8.72, PI, () => piece(P.back, 'back', 0, 0, 0, { s: [1, 3.32 + .16 * rnd(i, 30), 1], rz: .012 * (rnd(i, 31) - .5), tint: { tin: dim(rnd(i, 32) < .3 ? '#8a5a3e' : P.tin, .8 + .5 * rnd(i, 33)) }, wear: .4 + .4 * rnd(i, 34) })); } for (const y of [.75, 2.65]) piece(P.back, 'rail', mx, y, -8.66, { ...iron, s: [5.78, 1, 1] });
    b.sign('CARS IN.\nCUBES OUT.', 3.6, 1.5, mx, 1.35, -8.84 + .012, { ry: PI, bg: null, fg: CREAM, fr: P.back.fr });
  }

  /* ---------- the crane. It holds its magnet over the stack on the left ---------- */
  function crane() {
    const s = P.tower, o = { tint: { crane: MUSTARD, cab: '#8b3a26', magnet: '#8b3a26' }, wear: { steel: .5, sheet: .5, bare: .4 } }; piece(P.foot, 'cranefoot', P.foot.x, 0, P.foot.z, { wear: .6 }); piece(s, 'tower', s.x, .55, s.z, o); const q = P.stacks[2][0]; b.group(s.x, 6.15, s.z, Math.atan2(q.x - s.x, q.z - s.z), () => piece(s, 'crane', 0, 0, 0, o));
  }

  /* ---------- pressed cars ---------- */
  function cubes() {
    // every cube is one car of one faded paint
    let n = 0; for (const l of P.stacks) l.forEach((s, i) => { const k = n++, o = { s: [s.w / 1.6, 1, 1], tint: { paint: dim(s.paint, .94 + .12 * rnd(k, 54)) }, wear: { steel: .42 + .22 * rnd(k, 52), bare: .5 } }; on(s, () => { piece(s, 'bale' + (rnd(k, 50) < .5 ? 'B' : 'A'), 0, 0, 0, { ...o, ry: rnd(k, 51) < .5 ? PI : 0 }); piece(s, 'face' + 'ABC'[(k + Math.floor(seed)) % 3], 0, 0, 0, { ...o, ry: rnd(k, 53) < .5 ? PI : 0 }); }); });
  }

  /* ---------- the hut: boards on tin, a window in front and one that looks at the machine ---------- */
  function hut() {
    const l = P.hut, c = WALL[P.tin], base = l[0], roof = l.at(-1), walls = l.slice(1, -1).filter(s => s.k !== 'glass'), trim = { tint: { trim: CREAM }, wear: .5 }; b.box(W + .12, F + .7, D + .12, '#8a8275', hx, -.7, hz, { surf: 'concrete', wear: .7, fr: base.fr, big: false });
    for (const s of walls) { const ry = 2 * Math.atan2(s.q[1], s.q[3]), n = Math.max(1, Math.round(s.h / .26)), y0 = s.p[1] - s.h / 2, side = Math.abs(Math.sin(ry)) > .5, e = v => side && Math.abs(Math.abs(v - hz) - D / 2 + .2) < .02 ? hz + Math.sign(v - hz) * D / 2 : v, za = e(s.p[2] - s.w / 2), zb = e(s.p[2] + s.w / 2), w = side ? zb - za : s.w; b.group(s.p[0], 0, side ? (za + zb) / 2 : s.p[2], ry, () => { for (let i = 0; i < n; i++) { const y = y0 + s.h * i / n, row = Math.round((y - F) / .26); piece(s, 'clap', 0, y, s.d / 2, { s: [w, s.h / n / .2, 1], tint: { wall: dim(row < 3 ? '#6f5a46' : c, .88 + .26 * rnd(row, Math.round(s.p[0] * 3 + s.p[2] * 5))) }, wear: { wood: .42 + .3 * rnd(row, 60) } }); } }); }
    { const n = new Set(walls.map(s => s.fr)); b.kits.fab = b.kits.fab.filter(g => g.name || !n.has(g.fr)); }
    for (const [x, z, ry] of [[1, 1, 0], [-1, 1, -H2], [1, -1, H2], [-1, -1, PI]]) { const X = hx + x * W / 2, Z = hz + z * D / 2, s = walls.filter(w => w.h > 2.5).sort((p, q) => Math.hypot(p.p[0] - X, p.p[2] - Z) - Math.hypot(q.p[0] - X, q.p[2] - Z))[0]; piece(s, 'corner', X, F, Z, { ...trim, ry, s: [1, 2.6, 1] }); }
    b.group(hx, F + 2.6, hz, 0, () => { piece(roof, 'hutroof', 0, 0, 0, { ...trim, tint: { trim: '#4a3c30' } }); piece(roof, 'hutsheet', 0, 0, 0, { tint: { tin: dim(P.tin, .95) }, wear: .55 }); }); b.sign('OPERATOR', 1.3, .24, hx + .85, F + 2.285, hz + D / 2 + .05, { bg: '#3a2a22', fg: CREAM });
    b.in(() => { b.box(W - .1, .03, D - .1, '#a3967e', hx, F + 2.57, hz, { surf: 'wood', wear: .5, big: false, fr: roof.fr }); const s = P.desk; b.group(hx - W / 2 + .2, F + .78, hz + .24, H2, () => piece(s, 'console', 0, 0, 0, { wear: { steel: .4, bare: .3 } })); b.sign('FULL AT 25.\nDO NOT LEAN OUT.', .62, .26, hx - W / 2 + .206, F + 2.28, hz, { ry: H2, bg: CREAM, fg: '#8f2a20' }); b.sign('PRICES\nCAR 12\nDOOR 4\nFRIDGE 2\nMOTHER IN LAW  ASK', .62, .8, hx + W / 2 - .206, F + 1.25, hz + .72, { ry: -H2, bg: '#d8cdb0', fg: '#3a2f26' }); });
  }

  /* ---------- the sign by the road ---------- */
  function road() {
    const m = P.mast, s = P.board; piece(m, 'mast', m.x, 0, m.z, iron); b.mould('fillshell/pad', m.x, -.01, m.z, { wear: .6, fr: -1 });
    b.group(s.x, s.y, s.z, s.ry, () => { piece(s, 'board', 0, 0, 0, { tint: { band: NIGHT, trim: '#8f3320' }, wear: .42 }); piece(s, 'wheel2', 0, 1.2, 0, { tint: { wheel: '#5a5750', edge: MUSTARD }, wear: .5 }); for (const e of [0, PI]) b.group(0, 0, 0, e, () => b.sign('GRINDER', 2.66, .92, 0, .14, .112, { bg: null, fg: '#f0ad48', lit: true, fr: s.fr })); });
  }

  /* ---------- from hundreds of metres away: plain boxes ---------- */
  function far() {
    const t = dim(P.tin, .8); b.group(mx, H + .16, -4.2, 0, () => b.far(7.7, .3, 10.7, t, 0, -.15, 0), { rz: .05 }); b.far(6.1, 1.2, .3, '#c98a34', mx, H + .98, .8); b.far(2.8, 2.3, .1, '#4c4a45', mx, H + .6, .6); for (const s of P.posts) b.far(.22, H, .22, OXIDE, s.x, 0, s.z); b.far(5.9, 3.4, .1, t, mx, .1, -8.75); b.far(3.5, .9, 5.5, '#8a8377', mx, 0, 2.75);
    b.far(W + .5, .4, D + .5, '#4a3c30', hx, F + 2.6, hz); const s = P.tower, q = P.stacks[2][0]; b.far(.6, 5.6, .6, MUSTARD, s.x, .5, s.z); b.group(s.x, 6.15, s.z, Math.atan2(q.x - s.x, q.z - s.z), () => { b.far(.35, 7.1, .35, MUSTARD, 0, .3, .42, { rx: .825 }); b.far(1, 1, 1.6, '#8b3a26', 0, .1, -1.2); });
    for (const l of P.stacks) for (const c of l) b.group(c.x, c.y, c.z, c.ry, () => b.far(c.w, .92, 1.15, c.paint, 0, 0, 0)); const m = P.mast, a = P.board; b.far(.28, 5.4, .24, OXIDE, m.x, 0, m.z); b.group(a.x, a.y, a.z, a.ry, () => b.far(3, 1.2, .3, '#8f3320', 0, 0, 0));
  }
}
