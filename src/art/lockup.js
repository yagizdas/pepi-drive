// The lone garage in which the fast car stands. First the skeleton: solids, dice, furniture, lamps, in an order that saved trips count by (add at the end only). Then draw(): how it looks (tools/forge/make/site_lockup.py), no solids and no dice in there.
import { PI, hash } from '../lib.js'; import { F, apron } from './buildings.js'; import { bones } from './bones.js'; import { real, aj, light, lightswitch, wallLamp } from './homes.js'; import { skin, stains } from './services.js'; import * as WORKSHOP from './workshop/fittings.js';
const W = 5.8, D = 7.4, zf = -1.2, zc = zf - D / 2, zb = zf - D, H = 2.85, H2 = PI / 2, UP = F + H + .09, SLOPE = PI / 15, TOP = UP + .034 + 2.9 * Math.tan(SLOPE);      // UP: top of the walls, TOP: line of the ridge
const GREEN = '#5f7f74', WALL = '#cdbb95', IN = '#c9c2b0', IRON = '#4d5450';
export const lockup = b => {
  const { put, quiet, walls } = bones(b), P = {}; b.near = true; b.skin = 'tin'; apron(b, 8.4, zf, '#54504d'); b.kits.pave.length = 1; b.base = .08;      // without the loose slabs in it
  b.surf = { out: 'plaster', in: 'brick', floor: 'concrete', wear: .27, wi: .34, wf: .5, frame: (b, q) => { if (!q.open) WORKSHOP.frame(b, q); } };
  const holes = { f: [{ x: 0, w: 3.7, h: 2.42, open: true }], r: [{ x: -1.9, w: 1.5, h: .62, y: 1.75, glass: true, nx: 2, boards: 2 }], l: [{ x: 2.1, door: 'metal', c: GREEN, trim: IRON }] };
  P.walls = walls(() => b.room({ z: zc, w: W, d: D, h: H, c: WALL, ci: IN, fl: '#9a948a', fl2: '#8f8a80', roof: false, holes }));
  // the roof: the ridge, then back gable, left half, front gable, right half
  P.ridge = put(.44, .06, D + .5, 0, TOP, zc, { k: 'deck', c: '#8d8a80' });
  for (const [e, i] of [[-1, 0], [1, 1]]) { P[i ? 'front' : 'back'] = put(3.4, .5, .2, 0, UP, zc + e * (D / 2 - .1), { c: WALL }); P[i ? 'right' : 'left'] = put(3.26, .07, D + .5, e * 1.6, TOP - 1.6 * Math.tan(SLOPE) - .05, zc, { rz: -e * SLOPE, k: 'deck', c: '#8d8a80' }); }
  quiet(() => { skin(b, 0, zc, W, D, holes, { low: '#4a4b48', lowH: .5, tin: '#6d7772', H: H + .03 }); }); wallLamp(b, 0, UP + .08, zf + .01);
  P.stones = []; for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { b.r(); b.r(); P.stones.push([s * (2.5 + i * .22), zf + 1.8 + i * 1.6]); } quiet(() => { for (let i = 0; i < 4; i++) { b.r(); b.furnish.plant(0, 0, 0, 1, '#7d7a48', null); } });
  real(b, 'Barrel_01', 3.5, zf - .7, .4, { y: .03 }); real(b, 'Barrel_01', 3.55, zf - 1.4, 2, { y: .03 }); b.furnish.tyres(-3.55, zf - 5.1, 4, 0); real(b, 'plastic_crate_01', 3.5, zf - 2.4, .3, { y: .03, loot: 'drink', k: .5 });
  // the car, nose to the road
  b.car(0, zc + .15, 0, .06, { body: 'sixteen', whole: 1 }); quiet(() => stains(b, 0, zc, 1.6, 4));
  b.in(() => {
    quiet(() => { for (let i = 0; i < 14; i++) b.r(); });                // the folds of the sheet
    real(b, 'steel_frame_shelves_01', 1.1, zb + .48, 0, { loot: ['tools', 'electric', 'tools', 'junk', 'electric', 'tools'], k: .7 }); real(b, 'metal_tool_chest', 2.42, zf - 5.3, -H2, { loot: ['tools', 'tools', 'electric'], k: .8, ajar: aj(b) }); b.put('fuelCan', 2.4, F + .02, zf - 3.4); b.put('fuelCan', 2.42, F + .02, zf - 3.9); b.put('wrench', -2.4, F + .02, zf - 2.9); b.loot('tools', -2.4, F + .05, zf - 4.4, .8); b.loot('rare', 1.1, F + 1.0, zb + .5, .6);
    light(b, 0, zc, 'hall', { h: H, tube: 1, flip: true }); lightswitch(b, W / 2 - .21, zf - .55, -H2, 'hall', true);
  });
  for (const d of b.doors) d.look = 'workshop'; for (const t of b.things) if (t.t === 'switch') t.state.look = 'workshop';
  for (const k of ['out', 'in', 'metal']) delete b.kits[k]; b.big.length = 0; b.bands = []; draw(b, P); b.surf = null;
};

function draw(b, P) {
  const rnd = (i, j = 0) => hash(i, j, 41), WEAR = { steel: .42, sheet: .42, wood: .5, plaster: .27, brick: .34, concrete: .5, bare: .35, plain: .2 }, TINT = { wall: WALL, low: '#8d5a42', inside: IN, brick: '#a8674c', zinc: '#a3a198', zinc2: '#98958a', rusty: '#9b6a4c', inner: '#a29c8e', beam: '#8d7254', trim: '#7d4a38', iron: IRON, pipe: '#7f857c', slat: GREEN, hood: '#56706a', plank: '#a58a68', dark: '#2c3130', cloth: '#8e9a9c', stone: '#bdb4a0' };
  const put = (n, fr, x, y, z, o = {}) => b.mould(n.includes('/') ? n : 'lockup/' + n, x, y, z, { tint: TINT, wear: WEAR, ...o, fr });
  const W4 = P.walls.filter(s => s.k !== 'glass'), FR = W4.filter(s => Math.abs(s.z - zf) < .15), foot = s => s.y < F + .05, side = e => W4.filter(s => Math.abs(s.x - e * (W / 2 - .1)) < .02 && Math.abs(Math.sin(s.ry)) > .5), at = (l, v, k = 'z', high) => l.filter(s => high ? s.y > F + 1 : foot(s)).sort((a, c) => Math.abs(a[k] - v) - Math.abs(c[k] - v))[0].fr;
  // roof
  for (const [s, e] of [[P.left, -1], [P.right, 1]]) { const o = { mirror: e < 0 }; put('roof_o', s.fr, 0, TOP, zc, o); put('gutter', s.fr, 0, TOP, zc, o); b.in(() => put('roof_i', s.fr, 0, TOP, zc, o)); } put('ridge', P.ridge.fr, 0, TOP, zc); b.in(() => { for (const i of [-1, 0, 1]) put('truss', P.ridge.fr, 0, TOP, zc + i * 2.4); });
  for (const [s, e] of [[P.back, -1], [P.front, 1]]) b.group(0, UP, zc + e * D / 2, e > 0 ? 0 : PI, () => { put('gable_o', s.fr, 0, 0, 0); b.in(() => put('gable_i', s.fr, 0, 0, 0)); if (e < 0) put('motelshell/louvre', s.fr, 0, .24, 0); });
  // walls: corners of bare brick, a painted foot, the concrete they stand on
  const low = s => { if (!foot(s)) return; b.group(s.x, F, s.z, s.ry, () => put('low', s.fr, 0, 0, .1, { s: [s.w, 1, 1] })); }; W4.forEach(low);
  const back = W4.filter(s => Math.abs(s.z - zb) < .15); for (const [x, z, ry, l] of [[1, zf, 0, FR], [1, zb, H2, back], [-1, zb, PI, back], [-1, zf, -H2, FR]]) b.group(x * W / 2, F, z, ry, () => put('quoin', at(l, x * W / 2, 'x'), 0, 0, 0, { s: [1, H + .08, 1] }));
  const con = { surf: 'concrete', wear: .6, big: false, fr: -1 }; for (const [w, d, x, z] of [[W + .1, .09, 0, zf + .005], [W + .1, .09, 0, zb - .005], [.09, D - .08, W / 2 + .005, zc], [.09, D - .08, -W / 2 - .005, zc]]) b.box(w, .55, d, '#8f897c', x, -.445, z, con); put('workshell/ramp', -1, 0, F, zf + .03, { s: [3.72, 1, 1] });
  for (const e of [-1, 1]) b.group(e * W / 2, F - .12, zf - .78, e * H2, () => put('downpipe', at(side(e), zf - .78), 0, 0, 0)); b.group(W / 2, F + 1.75, zc + 1.9, H2, () => { for (const [y, rz] of [[.17, .056], [.43, -.079]]) put('board', at(side(1), zc + 1.9, 'z', 1), 0, y, .03, { rz }); });
  // the shutter: its box over the opening, and what still hangs out of it, lower on the right. Both are fixed to the middle of the wall over it
  const over = at(FR.filter(s => !foot(s)), 0, 'x', 1); put('hood', over, 0, F + 2.40, zf); put('curtain', over, 0, F + 2.13, zf + .058, { rz: -.045 });
  for (const e of [-1, 1]) put('rail', at(FR, e * 2.3, 'x'), e * 1.885, F - .01, zf, { mirror: e < 0 });
  put('number', at(FR, 2.2, 'x'), 2.22, F + 1.62, zf); b.sign('16', .40, .40, 2.22, F + 1.42, zf - .006, { bg: '#2c3130', fg: '#e2d3a6' });
  // inside
  b.in(() => {
    for (const s of [-1, 1]) b.box(.06, .004, D - 1.2, '#b9a470', s * 1.35, F + .012, zc, { surf: 'concrete', wear: .8, big: false, fr: -1 }); [[.25, -1.3, 1, .4], [-.5, 1.1, .7, 2], [1.9, 2.1, .5, 4]].forEach(([x, z, k, ry]) => put('oil', -1, x, F + .017, zc + z, { s: [k, 1, k], ry, tint: {} }));
    for (const s of [-1, 1]) put('workshell/grate', -1, s * .45, F + .010, zf - .42); put('cloth', -1, -1.9, F + .012, zb + .98, { ry: .5, s: .85 });
  });
  P.stones.forEach(([x, z], i) => put('stone', -1, x, b.ctx.ground(x, z) + .02, z, { ry: i * 2.1, s: [.85 + rnd(i) * .35, .8 + rnd(i, 1) * .4, .85 + rnd(i, 2) * .35] }));
  b.far(W, H + .35, D, WALL, 0, 0, zc); b.far(W + .6, .4, D + .5, '#8d8377', 0, H + .3, zc);
}
