// The water tower of a town called Plenty: a riveted tank on four laced legs, somebody's home in it, and the pump house below. First the skeleton: solids, dice, furniture, lamps, in an order that saved trips count by (add at the end only). Then draw(): how it looks (modelled in tools/forge/make/site_tankhouse.py), no solids and no dice in there.
import * as T from 'three'; import { hash, lerp, PI, TAU } from '../lib.js'; import { C, F, apron } from './buildings.js'; import { bones } from './bones.js'; import { weave } from './fabric.js'; import { has } from './moulds.js';
import { dim, real, aj, rich, current, light, lightswitch, wallLamp, board, lit } from './homes.js'; import * as MOTEL from './motel/fittings.js';
const R = 2.7, Y = 7.6, H2 = PI / 2, DEG = PI / 180, LEG = 8 / .7;      // the tank: its radius, the height of the walkway. LEG: how steep a leg stands
const TILT = Math.atan(.3057);                                           // the roof of the pump house
export const tankhouse = b => {
  const [c1] = b.pick([['#5f7f78', '#6f8d84'], ['#8a7a5a', '#9a8a68'], ['#7a8488', '#8a9498']]), rust = '#7a4a34', { put, quiet, walls } = bones(b), P = { c: c1, seed: Math.floor(b.seed || 0) % 9973 }; b.near = true;
  apron(b, 5, -2, '#7a6a55'); b.kits.pave.length = 1;                    // without the loose slabs in it
  P.legs = quiet(() => { for (const i of [-1, 1]) for (const j of [-1, 1]) { b.beam([i * 2.6, -.4, j * 2.6 - 2], [i * 1.9, Y, j * 1.9 - 2], .26, rust, { solid: true }); b.block(1, .42, 1, C.concrete, i * 2.6, 0, j * 2.6 - 2); } });
  b.group(0, 0, -2, 0, () => {
    P.deck = quiet(() => { for (const a of [0, PI / 4, PI / 2, PI * .75]) b.solid(2.9, .14, 7, 0, Y - .14, 0, { ry: a }); });
    P.rail = quiet(() => { for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; if (Math.abs(Math.sin(a / 2)) < .15) continue; b.group(0, Y, 0, a, () => b.solid(.95, .95, .05, .4, 0, 3.38, { ry: PI / 24 })); } });
    P.tank = quiet(() => b.ring(R, 12, 2.7, c1, Y, { skip: [0], gap: (a, w) => { b.solid(w, .5, .2, 0, Y + 2.2, R); b.opens.push([...b.spot(0, Y + 1.1, R).p, 2.2]); b.gate(0, Y, R, w); } })); b.opens.push([...b.spot(0, Y + 3.1, 0).p, 2.4]);      // number 0 is what is left over the way in
    P.roof = put(3.6, .8, 3.6, 0, Y + 2.7, 0); [P.ladder] = quiet(() => b.ladder(0, 0, 3.56, Y, { c: rust }));
    b.in(() => { P.cloth = b.pick(['#8a5a48', '#6c7a5c', '#5a6a78']);
      real(b, 'mattress', -1.35, -.75, .9, { y: Y + .02 }); real(b, 'blanket', -1.3, -.6, 1.2, { y: Y + .22 }); b.prop('pillow', -1.85, Y + .28, -1.05, { ry: .9 }); real(b, 'ArmChair_01', 1.35, -.55, -1.1, { y: Y + .02 }); real(b, 'wooden_crate_01', .42, -1.5, .1, { y: Y + .02, loot: ['book', 'bedside'], k: .9 }); real(b, 'wooden_crate_01', 1.2, -1.8, .3, { y: Y + .02, loot: ['food', 'drink'], k: rich(b) + .3 }); real(b, 'barrel_stove', -.35, -1.95, 0, { y: Y + .02 }); real(b, 'vintage_suitcase', 1.6, .75, 1.9, { y: Y + .02, loot: 'luggage', k: rich(b) + .3, ajar: aj(b) }); b.put('lantern', .95, Y + .05, -1.1); b.put('book', -.25, Y + .05, .15, {}, { ry: 1 }); b.prop('duck', 1.1, Y + .1, .9); b.loot('rare', -1.7, Y + .02, .75, .75); b.loot('food', -1.2, Y + .02, 1.1, rich(b) + .2); for (let i = 0; i < 3; i++) b.put('emptytin', -.6 + b.jit(.3), Y + .03, -1.3 + b.jit(.2)); b.prop(b.pick(['shirt', 'towel']), .3, Y + .1, 1.1, { ry: 2 });
      // how many days: scratched into the wall over the bed
      b.group(0, Y + 1.32, 0, 207 * DEG, () => b.sign((g, w, h) => { g.strokeStyle = 'rgba(38,34,30,.85)'; g.lineWidth = Math.max(1.5, h / 34); for (let i = 0; i < 6; i++) for (let j = 0; j < 5 + (b.seed + i * 7) % 4; j++) { const x = w * (.06 + j * .11 + Math.floor(j / 5) * .04), y = h * (.06 + i * .155); g.beginPath(); if (j === 4) { g.moveTo(x - w * .42, y + h * .09); g.lineTo(x - w * .04, y + h * .03); } else { g.moveTo(x, y); g.lineTo(x + 1, y + h * .11); } g.stroke(); } }, .62, .42, 0, 0, 2.648, { ry: PI, bg: null }));
      b.model('modern_ceiling_lamp_01', 0, Y + 2.05, 0, { solid: false, s: .65 }); b.lamp(0, Y + 2.12, 0, { sw: 'tank', flip: lit(b) || b.chance(.4), color: '#ffc37a', power: 9, far: 8, bulb: .035 }); b.group(0, 0, 0, 19 * DEG, () => b.thing('switch', 0, Y + 1.32, 2.632, { z: 'tank', flip: 0 }, { ry: PI })); }); });
  b.lamp(0, Y + 2.01, 1.245, { mode: 'dusk', color: '#ffca8a', power: 10, far: 12, bulb: .04 });      // the one of the string over the ladder that still burns
  // the pump house
  const X = P.X = 6, zf = P.zf = -1.6, W = P.W = 3.8, D = P.D = 3.6, H = P.H = 2.45, zc = P.zc = zf - D / 2, zb = P.zb = zf - D; b.surf = { out: 'wood', in: 'wood', floor: 'concrete', wear: .5, wi: .5, wf: .55, frame: MOTEL.frame }; b.accent = '#5d2f28';
  P.walls = walls(() => b.room({ x: X, z: zc, w: W, d: D, h: H, c: '#7d3f34', ci: '#8f7f66', base: '#8a8378', fl: '#8a8276', roof: false, holes: { f: [{ x: -.9, door: 'metal', c: '#8d8a78' }, { x: .85, w: .9, h: .7, y: 1.2, glass: true, nx: 1 }], r: [{ x: .4, w: .7, h: .5, y: 1.5, glass: true, nx: 1 }] } })); roof(b, P, put); wallLamp(b, X + .05, F + 1.75, zf + .02); b.model('security_light', X - W / 2 - .05, F + 1.9, zc, { ry: -H2, solid: false });
  b.in(() => { current(b, X + 1.05, zb + .72, 0); real(b, 'worn_metal_rack', X - 1.38, zb + 1.13, H2, { loot: ['tools', 'fluids', 'electric'], k: rich(b) * .85 }); real(b, 'steel_locker', X + 1.45, zf - .7, -H2, { loot: ['clothes', 'weapon', 'tools'], k: rich(b) + .1, ajar: aj(b) }); real(b, 'metal_stool_02', X + .4, zf - 1.2, 0, {});
    P.pump = put(1.24, 1.3, .72, X - .30, F, zb + .57, { k: 'steel', c: '#5f7f78' }); b.loot('tools', X + .3, F, zf - .8, rich(b)); b.loot('fluids', X - .7, F, zb + 1.25, rich(b)); board(b, X - 1.69, 1.45, zf - .8, H2); light(b, X, zc, 'pump', { h: 2.43, tube: 1, flip: lit(b) }); lightswitch(b, X - .25, zf - .21, PI, 'pump', lit(b)); });
  b.thing('pump', 1.2, 0, .6, { style: 'tap', tank: { cap: 200, mix: { water: 120 } } }); b.rig('valve', 1.2, 1.35, -.02, { link: 'f' + (b.things.length - 1), look: 1 }); real(b, 'plastic_monobloc_chair_01', -1.4, .9, .5, { y: .03 }); real(b, 'Barrel_01', -3.4, -3.6, 0, { y: .02 }); real(b, 'propane_tank', X + 2.3, zf - 1, 0, { y: .02 });
  b.table = [X + .4, zf - 1.2, F + .46]; b.inn = [[X, zf - 1.4], [X - .6, zf - 1.8], [1.1, -3.3], [-1.3, -1.1]]; b.hide = [[X + 2.3, zf - .3], [-3.2, -.6], [3.75, 1.1]]; b.back = [-9, -7, 0]; b.siren0 = [X - 1.69, F + 1.85, zf - 1.9, H2]; b.front = [-3.4, 3]; if (b.ctx.sit !== 'raiders' && b.chance(.35)) b.car(-5.6, 1.6, b.jit(.6), .55 + b.r() * .4);
  // new solids, here at the end: the thick pipe in the middle, the railing right of the ladder, the beam that carries the lamp of the pump house
  P.riser = put(.46, 6.2, .46, 0, 0, -2, { k: 'steel' }); b.group(0, 0, -2, 0, () => b.group(0, Y, 0, TAU / 24, () => { P.rail1 = put(.95, .95, .05, .4, 0, 3.38, { ry: PI / 24 }); })); P.beam = put(3.42, .09, .09, X, F + H, zc, { k: 'post' });
  for (const d of b.doors) d.look = 'workshop'; for (const t of b.things) if (t.t === 'switch') t.state.look = 'workshop';
  draw(b, P); b.surf = null;
};
// two sides that meet over the middle. In 'fallen' the right one lies in the room
function roof(b, P, put) {
  const { X, W, D, H, zc } = P, c = '#6d675c', s = W / 2; P.sides = []; P.rims = [];
  for (const i of [0, 1]) { const e = i * 2 - 1; if (i && b.ctx.sit === 'fallen') { P.gone = 1; continue; } P.sides.push({ ...put(4.1, .1, 2.196, X + e * 1.05, F + H + .32, zc, { ry: e * H2, rx: TILT, c: dim(c, .92 + .14 * b.r()), k: 'deck' }), e }); }
  for (const e of [-1, 1]) P.rims.push({ ...put(2.4, .4, .14, X, F + H + .1, zc + e * (D / 2 - .07), { c: dim(c, .75), k: 'board' }), e });
  b.opens.push([...b.spot(X, F + H, zc).p, 1.4]); if (!P.gone) return; const x = X + s / 2, L = D * .56, o = { k: 'deck', big: true, surf: 'sheet', wear: .7 }, old = '#7d4a38'; b.block(s - .1, .07, L, old, x, F + H * .42, zc - D * .19, { rx: .42 + .1 * b.r(), rz: b.jit(.08), ...o }); b.block(s - .2, .06, D * .34, old, x + b.jit(.2), F + .06, zc + D * .28, { rx: b.jit(.12), ry: b.jit(.3), ...o, k: 'box' });
  b.opens.push([...b.spot(x, F + H, zc).p, 5]); for (let j = 0; j < 7; j++) b.box(.1 + b.r() * .35, .03 + b.r() * .06, .1 + b.r() * .6, j % 3 ? '#8d8371' : C.wood, x + b.jit(s * .5), F + .01, zc + b.jit(D * .4), { ry: b.r() * 3, rx: b.jit(.2), m: 'in', surf: 'wood' }); for (const e of [-1, 1]) b.beam([x + e * .5, F + .1, zc + b.jit(1)], [x + e * (.2 + b.r()), F + H * .9, zc + b.jit(1.6)], .09, C.wood, { solid: true, k: 'post', surf: 'wood' });
}

/* ================= how it looks ================= */
function draw(b, P) {
  const { X, W, D, H, zf, zc, zb } = P, rnd = (i, j = 0) => hash(i, j, P.seed), IRON = '#7c4636', CREAM = '#d8cdae', BARN = '#8a4034', TRIM = '#cfc4a6', put = (n, fr, x, y, z, o) => b.mould('tankhouse/' + n, x, y, z, { ...o, fr }), iron = { tint: { iron: IRON }, wear: { steel: .5, bare: .5, sheet: .6, concrete: .5 } }, HULL = new T.Color(P.c).lerp(new T.Color('#d9d4c2'), .2), hull = { tint: { wall: HULL, name: CREAM, iron: IRON }, wear: { sheet: .46, steel: .5, plain: .5, wood: .55 } };
  const k = y => 2.6 - (y + .4) / LEG, leg = (i, j) => P.legs[((i > 0) * 2 + (j > 0)) * 2].fr;      // how far from the middle a leg is at that height; its number
  b.group(0, 0, -2, 0, () => { legs(); tank(); home(); }); house(); pipes(); far(); cloth();

  function legs() {
    for (const i of [-1, 1]) for (const j of [-1, 1]) {
      const fr = leg(i, j); put('leg', fr, i * 2.6, -.4, j * 2.6, { ...iron, rz: Math.asin(i * .7 / 8.061), rx: Math.atan2(-j * .7, 8) }); put('foot', fr + 1, i * 2.6, 0, j * 2.6, iron); for (const y of [2.4, 5]) put('gusset', fr, i * k(y), y, j * k(y), iron);
    }
    // what joins two legs is cut in the middle: each half leaves with its own leg
    for (const [n, ry] of [[0, 0], [1, H2]]) for (const s of [-1, 1]) {
      const who = e => n ? leg(s, -e) : leg(e, s), at = (u, y, d = 0) => n ? [s * (k(y) + d), y, -u] : [u, y, s * (k(y) + d)];
      for (const y of [2.4, 5]) for (const e of [-1, 1]) put('strut', who(e), ...at(0, y), { ...iron, ry, mirror: e < 0, s: [k(y) - .12, 1, 1] });
      for (const [y0, y1] of [[2.55, 4.85], [5.15, 7.25]]) for (const e of [-1, 1]) {      // from e at the bottom to -e at the top
        const a = at(e * (k(y0) - .13), y0, e * .025), c = at(-e * (k(y1) - .13), y1, e * .025), m = a.map((v, i) => (v + c[i]) / 2), d = c.map((v, i) => v - a[i]), L = Math.hypot(...d), r = { ry: Math.atan2(d[0], d[2]), rx: Math.acos(d[1] / L) };
        put('tie', who(e), ...a, { ...iron, ...r, s: [1, L / 2, 1] }); put('tie', who(-e), ...m, { ...iron, ...r, s: [1, L / 2, 1] }); put('buckle', who(e), ...a.map((v, i) => lerp(v, c[i], .24)), { ...iron, ...r }); }
    }
    put('riser', P.riser.fr, 0, 0, 0, hull); put('ladder', P.ladder.fr, 0, 0, 3.56, iron);
  }

  function tank() {
    const wood = { ...iron, tint: { iron: IRON, board: '#8d7a62' }, wear: { ...iron.wear, wood: .7 }, grain: 2 };
    for (let i = 0; i < 24; i++) { const a = (i + .5) * 15, fr = P.deck[Math.round(a / 45) % 4].fr; b.group(0, Y, 0, a * DEG, () => { put('deck', fr, 0, 0, 0, wood); if (i % 2) put('bracket', fr, 0, 0, 0, iron); }); }
    put('belly', P.deck[0].fr, 0, Y, 0, hull); [...P.rail, P.rail1].forEach((s, n) => b.group(0, Y, 0, (n < P.rail.length ? n + 2 : 1) * 15 * DEG, () => put('rail', s.fr, 0, 0, 0, iron)));
    // a string of bulbs over the top of the ladder, each half from a post of its own
    for (const [e, s] of [[-1, P.rail.at(-1)], [1, P.rail1]]) { b.group(0, Y, 0, e * 15 * DEG, () => { if (e < 0) put('railpost', s.fr, 0, 0, 3.42, iron); put('bulbpost', s.fr, 0, 0, 3.365, iron); }); put('bulbs', s.fr, e * .871, Y + 2.225, 3.25, { mirror: e > 0, s: [.968, 1, 1], wear: .3 }); }
    for (let i = 1; i < 12; i++) b.group(0, Y, 0, i * 30 * DEG, () => { const fr = P.tank[i].fr; put('shell' + 'ABC'[(i * 7 + P.seed) % 3], fr, 0, 0, 0, hull); for (const n of ['nameR', 'nameL']) if (has('tankhouse/' + n + i)) put(n + i, fr, 0, 0, 0, { ...hull, wear: { sheet: .66 } }); });
    const door = P.tank[0].fr; put('lintel', door, 0, Y, 0, hull); for (const e of [-1, 1]) put('jamb', P.tank[e > 0 ? 1 : 11].fr, 0, Y, 0, { ...hull, mirror: e < 0 });
    b.group(0, Y, 0, 20 * DEG, () => put('gauge', P.tank[1].fr, 0, 0, 2.825, { wear: { steel: .4, wood: .5 } })); put('chimney', P.tank[6].fr, -.35, Y, 0, { wear: .55 }); put('roof', P.roof.fr, 0, Y, 0, { tint: { roof: '#84503e' }, wear: { sheet: .55, bare: .5, steel: .5 } });
    b.group(0, Y, 0, -33 * DEG, () => b.sign((g, w, h) => { g.fillStyle = '#d8cdae'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 ${h * .5}px "Arial Narrow",Impact,sans-serif`; g.fillText('POP. 1204', w * .42, h * .5); g.fillStyle = '#a8382a'; g.fillRect(w * .36, h * .46, w * .38, h * .09); g.font = `700 ${h * .74}px "Marker Felt","Comic Sans MS",cursive`; g.fillText('1', w * .88, h * .5); }, .74, .27, 0, .58, 2.805, { bg: null }));
  }

  function home() {
    const col = ['#8fa694', '#c0a468', '#93a7ac', '#b58a72'][P.seed % 4], o = { tint: { paint: col, bare: '#b3a797', cloth: P.cloth, rug: dim(P.cloth, .9), board: '#a08560' }, wear: { sheet: .34, steel: .40, wood: .5, plain: .4, bare: .3 }, grain: 2 };
    b.in(() => { for (let i = 1; i < 12; i++) b.group(0, Y, 0, i * 30 * DEG, () => put(i % 2 ? 'innerA' : 'innerB', P.tank[i].fr, 0, 0, 0, o)); put('floor', P.deck[0].fr, 0, Y - .005, 0, o); put('rug', P.deck[0].fr, .2, Y - .005, .2, o); put('sill', P.deck[0].fr, 0, Y, 0, { wear: .7 }); put('rafters', P.roof.fr, 0, Y, 0, o); put('curtain', P.tank[0].fr, -.38, Y + 2.14, 2.46, { ...o, grain: undefined }); });
  }

  // rows of [x0, x1, y0, y1] of a wall that are free, in its own measures and over the floor: short of an opening there stands its frame (as in workshop/shell.js)
  function rows(s, l, lo, hi) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), y0 = s.y - F, y1 = y0 + s.h, over = y0 > .1, under = !over && l.some(q => q !== s && q.y > F + .1 && Math.hypot(q.x - s.x, q.z - s.z) < .03), e = .05; if (over || under) { const a = Math.max(lo, over ? y0 + e : 0), d = Math.min(hi, under ? y1 - e : y1); return d - a > .02 ? [[-s.w / 2, s.w / 2, a, d]] : []; }
    const at = (q, k) => [q.x + k * q.w / 2 * c, q.z + k * q.w / 2 * n], gap = [-1, 1].map(k => { const [x, z] = at(s, k), q = l.find(q => q.y > F + .1 && [-1, 1].some(j => { const p = at(q, j); return Math.hypot(p[0] - x, p[1] - z) < .03; })); if (!q) return null; const u = l.find(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03); return [u ? u.h - e : -1, q.y - F + e]; });
    const ys = [lo, hi, ...gap.flat().filter(y => y !== null && y > lo && y < hi)].sort((a, d) => a - d), r = []; for (let i = 1; i < ys.length; i++) { const m = (ys[i] + ys[i - 1]) / 2, [a, d] = gap.map(g => g && m > g[0] && m < g[1] ? e : 0); if (ys[i] - ys[i - 1] > .01) r.push([-s.w / 2 + a, s.w / 2 - d, ys[i - 1], Math.min(ys[i], y1)]); } return r;
  }
  function house() {
    const l = P.walls.filter(s => s.k !== 'glass'), o = { tint: { barn: BARN, trim: TRIM, tin: '#8a8378' }, wear: { wood: .62, sheet: .66, plain: .5, steel: .5 }, grain: 1 };
    l.forEach((s, no) => b.group(s.x, F, s.z, s.ry, () => {
      const z = s.d / 2, front = Math.cos(s.ry) > .9, tin = { tint: { tin: dim(BARN, .9 + .25 * rnd(no, 3)) }, wear: { sheet: .48 + .24 * rnd(no, 4) } };
      for (const [x0, x1, y0, y1] of rows(s, l, 0, 2.53)) {
        const m = (x0 + x1) / 2, w = x1 - x0, h = y1 - y0; if (!front) { b.mould('workshell/' + (w < 1.15 ? 'tin3' : 'tin4'), m, y0, z, { ...tin, s: [w, h, 1], fr: s.fr }); continue; }
        put('board1', s.fr, m, y0, z, { ...o, s: [w, h, 1], tint: { ...o.tint, barn: dim(BARN, .9 + .2 * rnd(no, 5)) } }); for (let i = -6; i <= 6; i++) { const x = X + i * .3 - s.x; if (x > x0 + .05 && x < x1 - .05) put('batten', s.fr, x, y0, z, { ...o, s: [1, h, 1] }); }
      } }));
    for (const [e, g, ry] of [[1, 1, 0], [1, -1, H2], [-1, -1, PI], [-1, 1, -H2]]) { const s = l.find(s => Math.abs(s.z - zc - g * (D / 2 - .1)) < .05 && Math.abs(s.x + e * s.w / 2 - X - e * W / 2) < .03 && s.y < F + .1); put('corner', s.fr, X + e * W / 2, F, zc + g * D / 2, { ...o, ry, s: [1, H + .06, 1] }); }
    for (const s of P.sides) { const at = { ry: s.e * H2, rx: TILT }, x = X + s.e * 1.05, y = F + H + .32; put('tinroof', s.fr, x, y, zc, { ...o, ...at, tint: { ...o.tint, tin: '#a39788' } }); b.in(() => put('underroof', s.fr, x, y, zc, { ...o, ...at, grain: 0 })); }
    put('ridge', P.sides[0].fr, X, F + H + .745, zc, { ...o, ry: H2, tint: { tin: '#8d7c6c' } });
    for (const r of P.rims) { b.group(X, F + H + .06, zc + r.e * (D / 2 + .012), r.e > 0 ? 0 : PI, () => put(r.e > 0 ? 'gable' : 'gableback', r.fr, 0, 0, 0, o)); b.in(() => b.group(X, F + H + .06, zc + r.e * (D / 2 + .012), r.e > 0 ? 0 : PI, () => put('gablein', r.fr, 0, 0, 0, o))); if (r.e > 0) put('vent', r.fr, X, F + H + .17, zf + .012, { ...o, grain: undefined }); }
    b.in(() => { put('tiebeam', P.beam.fr, X, F + H, zc, o); const s = P.pump, t = { tint: { cast: '#6f8f82', wheel: '#a8402f', pipe: '#7b7468' }, wear: { steel: .42, bare: .3, concrete: .5, plain: .3 } }; for (const n of ['plinth', 'engine']) put(n, s.fr, s.x, F, s.z, t); put('pipe', s.fr, s.x - 1.40, F + .44, s.z - .02, { ...t, s: [.79, 1, 1] }); put('gate', s.fr, s.x - .78, F + .44, s.z - .02, t); });
  }
  // along the ground from the pump to the thick pipe, and to the wheel over the tap
  function pipes() {
    const o = { tint: { pipe: '#77705f', cast: '#6f8f82' }, wear: { steel: .55, concrete: .6, bare: .5, plain: .3 } }, y = .14, zp = zb + .55, xo = X - W / 2 - .30, run = (x, yy, z, l, at) => put('pipe', -1, x, yy, z, { ...o, ...at, s: [l, 1, 1] }), el = (x, yy, z, at) => put('elbow', -1, x, yy, z, { ...o, ...at }), S = (x, z) => put('saddle', -1, x, 0, z, { ...o, s: [1.3, 1.9, 1.3] }), up = { rz: H2 }, back = { ry: -H2 };      // back: along +z
    run(xo + .09, F + .44, zp, .30); el(xo, F + .44, zp, { rz: PI }); run(xo, y + .09, zp, F + .44 - y - .18, up); el(xo, y, zp, { ry: -H2 + PI }); run(xo, y, zp + .09, -2 - zp - .09, back); S(xo, -2); run(.24, y, -2, xo - .24, {}); put('saddle', -1, 2.1, 0, -2, o);
    S(.92, -2); run(.92, y, -2, 1.69, back); el(.92, y, -.22, { ry: -H2 }); run(.92, y + .09, -.22, 1.03, up); el(.92, 1.35, -.22, { rz: PI }); put('valvebody', -1, 1.2, 1.35, -.22, o); el(1.48, 1.35, -.22, { rx: PI }); run(1.48, y + .09, -.22, 1.03, up); el(1.48, y, -.22, { ry: H2 }); run(1.48, y, -.13, .73, back); S(1.48, .6); run(1.2, y, .6, .28, {}); put('slab', -1, 1.2, 0, 1.35, o);
  }
  // hundreds of metres away: the shape against the sky
  function far() {
    const round = (r0, r1, h, c, y, x = 0) => { b.cyl(r0, r1, h, c, x, y, -2, { seg: 14, big: true, m: 'farcyl' }); delete b.kits.farcyl; }; round(2.83, 2.83, 2.66, HULL, Y); round(.3, 3, 1.3, '#6e4434', Y + 2.6); round(3.5, 3.5, .14, IRON, Y - .14); round(2.5, .9, 1.1, dim(P.c, .7), Y - 1.25); round(.25, .25, 6.4, dim(P.c, .9), 0);
    for (const i of [-1, 1]) for (const j of [-1, 1]) b.far(.22, 8, .22, IRON, i * 2.6, -.4, j * 2.6 - 2, { rz: Math.asin(i * .7 / 8.061), rx: Math.atan2(-j * .7, 8) }); for (const y of [2.4, 5]) for (const s of [-1, 1]) { b.far(2 * k(y), .16, .07, IRON, 0, y - .08, s * k(y) - 2); b.far(.07, .16, 2 * k(y), IRON, s * k(y), y - .08, -2); }
    for (const s of P.sides) b.far(4.1, .1, 2.2, '#8d7c6c', X + s.e * 1.05, F + H + .32, zc, { ry: s.e * H2, rx: TILT });
  }
  // the last plain boxes wear the same cloth as everything else: no kits of their own, so fewer draw calls
  function cloth() { for (const [a, c, w] of [['in', 'fabin', .3], ['out', 'fab', .5], ['metal', 'fab', .4]]) { for (const g of b.kits[a] || []) { if (!g.attributes.aM) weave(g, a === 'out' ? 'concrete' : 'plain', w); (b.kits[c] ||= []).push(g); } delete b.kits[a]; } b.bands = []; }
}
