// The places where people do something for the traveller: a casino, a garage that sells parts, a small hospital, and an ambulance that was left by the road.
// Built with the same builder as every other house (buildings.js), furnished with realistic pieces (models.js). The machines in them are entities: b.serve(kind, …), made by mods/places.js.
// These are not in BUILDINGS: the road of a trip is drawn from that bag, and trips that are already under way would get another road.
import * as T from 'three';
import { C, F, apron, mast, hail, settleIn } from './buildings.js';
import { PI, TAU } from '../lib.js';

export const SERVICES = {};
const place = (id, o, build) => { SERVICES[id] = { id, r: 16, off: 18, w: 1, ...o, build: b => { if (o.skin) b.skin = o.skin; build(b); hail(b, id); settleIn(b); return b; } }; };
const tube = (b, x, y, z, w, c = '#fff3d6') => { b.box(w, .05, .12, '#6f6a60', x, y - .05, z); b.box(w - .1, .035, .07, c, x, y - .085, z, { m: 'glow' }); };      // a strip light under the ceiling
const bulbs = (b, pts, c = ['#ffce73', '#ff8a5c']) => pts.forEach(([x, y, z], i) => b.ball(.05, c[i % c.length], x, y, z, { m: 'glow', seg: 8, rows: 6 }));
const cross = (b, x, y, z, s, c, o = {}) => b.group(x, y, z, o.ry || 0, () => { b.box(s * .32, s, .05, c, 0, 0, 0, { m: o.m || 'glow' }); b.box(s, s * .32, .05, c, 0, s * .34, .001, { m: o.m || 'glow' }); });

/* ---------- the casino: warm, red and a little worn. Front door in the middle, machines on the left, the table on the right, the bar at the back ---------- */
place('casino', { r: 18, off: 19 }, b => {
  const W = 15, D = 9.6, zf = -2.6, zc = zf - D / 2, H = 3.7, red = '#8e2f2a', gold = '#d7a24a'; apron(b, 21, zf, '#4d4745'); b.base = .3;
  b.room({ z: zc, w: W, d: D, h: H, c: '#a8493a', ci: '#7d3a33', fl: '#7a2f2c', fl2: '#5d2624', cl: '#6b4a3a', top: '#4a3b38', lip: .75, lipC: red, holes: { f: [{ x: -.62, w: 1.16, h: 2.35, door: 'glass', c: gold }, { x: .62, w: 1.16, h: 2.35, door: 'glass', c: gold, side: -1 }, { x: -4.6, w: 2.6, h: 1.5, y: .9, glass: true }, { x: 4.6, w: 2.6, h: 1.5, y: .9, glass: true }], b: [{ x: 6.3, door: 'metal', c: C.steel }] } });
  // porch, red carpet and the big sign
  b.block(4.6, .28, 2.5, red, 0, F + 2.75, zf + 1.2, { big: true }); for (const s of [-1, 1]) { b.drum(.13, 2.85, gold, s * 1.95, 0, zf + 2.1); b.furnish.plant(s * 1.95, 0, zf + .5, 1.3, '#5f7a3c', '#7a3b30'); } b.pave(2.1, 5.2, '#8f2b28', 0, zf + 2.6);
  bulbs(b, Array.from({ length: 23 }, (_, i) => [-2.2 + i * .2, F + 2.89, zf + 2.48])); b.sign('CASINO', 5.4, 1.35, 0, F + H + .95, zf + .32, { bg: '#2a1a1c', fg: '#ffcf6a', lit: true, board: red }); for (const y of [F + H + .86, F + H + 2.4]) bulbs(b, Array.from({ length: 20 }, (_, i) => [-2.75 + i * .29, y, zf + .42])); for (const s of [-1, 1]) b.block(.12, 1.5, .12, C.steel, s * 2.4, F + H + .9, zf + .16);
  mast(b, -9.1, 5.6, 5.6, 'CASINO', 3, .95, { box: red, bg: '#2a1a1c', fg: '#ffcf6a', lit: true, legs: 0 }); b.lamp(-7.9, 5.6, 5.6, { mode: 'dusk', color: '#ffbf66', power: 24, far: 15 }); b.lamp(0, F + 2.6, zf + 1.4, { mode: 'dusk', color: '#ffcf86', power: 22, far: 12 });
  b.lamp(-3.8, F + 2.9, zc + .6, { color: '#ffc27a', power: 26, far: 11 }); b.lamp(3.9, F + 2.35, zc + .4, { color: '#ffd9a0', power: 26, far: 11 });
  b.in(() => {
    // four slot machines in a row, backs to the left wall
    b.box(.06, 1, D - .5, '#4a221f', -W / 2 + .24, F, zc); b.box(.1, .07, D - .5, gold, -W / 2 + .26, F + 1, zc); for (let i = 0; i < 4; i++) { const z = zf - 1.75 - i * 1.65; b.serve('slots', -W / 2 + .72, F, z, {}, { ry: PI / 2 }); b.model('bar_chair_round_01', -W / 2 + 1.95, F, z + .5, { ry: PI / 2 }); }
    // the table, under its own lamps
    b.serve('roulette', 3.7, F, zc + .55, {}, { ry: 0 }); b.box(5, .008, 3.6, '#54201f', 3.7, F + .012, zc + .55); for (const x of [2.8, 4.6]) b.model('hanging_industrial_lamp', x, F + H - .03 - 1.42, zc + .55, { solid: false, s: 1 });
    // the bar along the back wall
    const zb = zf - D; b.furnish.counter(-.2, zb + 1.75, 0, { w: 5.6, d: .62, h: 1.06, c: '#5a2f24', top: '#c08a4a' }); b.model('CashRegister_01', 1.9, F + 1.06, zb + 1.72, { ry: PI, solid: false }); for (const x of [-2.2, -1.1, 0, 1.1]) b.model('bar_chair_round_01', x, F, zb + 2.55, { ry: x * 2 });
    b.block(5, 1.02, .34, '#4b281f', -.2, F, zb + .4); b.box(5.1, .05, .4, '#c08a4a', -.2, F + 1.02, zb + .4); b.model('wine_bottles_01', -1.6, F + 1.07, zb + .4, { solid: false }); b.model('wine_bottles_01', .9, F + 1.07, zb + .4, { solid: false, ry: PI }); b.box(4.6, 1.75, .03, '#3a1d18', -.2, F + 1.35, zb + .215); for (const y of [1.62, 2.1]) { b.box(4.4, .035, .22, '#c08a4a', -.2, F + y, zb + .32); for (let i = 0; i < 4; i++) b.model('wine_bottles_01', -1.75 + i * 1.04, F + y + .035, zb + .33, { solid: false, ry: (i + (y > 2 ? 1 : 0)) % 2 * PI }); } b.box(4.4, .02, .03, '#ffc27a', -.2, F + 2.52, zb + .3, { m: 'glow' }); b.sign('BAR', 1.1, .42, -.2, F + 2.62, zb + .22, { bg: '#2a1a1c', fg: '#ffcf6a', lit: true, board: gold }); for (let i = 0; i < 4; i++) b.loot('drink', -1.6 + i * .8, F + 1.09, zb + 1.72, .7);
    b.model('round_wooden_table_02', 2.6, F, zf - 1.1, {}); for (const [x, z, a] of [[1.8, -1, PI / 2], [3.4, -1.3, -PI / 2]]) b.model('plastic_monobloc_chair_01', x, F, zf + z, { ry: a }); b.loot('drink', 2.5, F + .8, zf - 1.1, .8); b.model('fancy_picture_frame_01', W / 2 - .24, F + 1.6, zc - 1.6, { ry: -PI / 2, solid: false }); b.model('dartboard', W / 2 - .25, F + 1.5, zb + 2.6, { ry: -PI / 2, solid: false }); b.model('round_wooden_table_02', 5.8, F, zb + 2, {}); b.model('bar_chair_round_01', 5, F, zb + 1.5, { ry: 1 }); b.model('bar_chair_round_01', 6.3, F, zb + 2.75, { ry: 3 }); b.model('sofa_03', W / 2 - .75, F, zc + .55, { ry: -PI / 2 }); b.model('lantern_chandelier_01', -3.4, F + H - .03 - 1.1, zc + .4, { solid: false }); b.furnish.plant(W / 2 - .7, F, zf - .7, 1.2, '#5f7a3c', '#7a3b30'); b.loot('food', 5.8, F + .8, zb + 2, .8); b.loot('rare', 5.5, F + .8, zb + 2.1, .35);
  });
});

/* ---------- the garage: an open bay to fix the car in, two walls of parts, a wash outside, a bin for scrap ---------- */
place('garage', { skin: 'tin', r: 20, off: 21 }, b => {
  const W = 14.6, D = 8.6, zf = -4.2, zc = zf - D / 2, H = 4.1, c = '#5d7f86', dk = '#2f3a40', o = '#d2893a'; apron(b, 25, zf, '#54504d'); b.base = .22;
  b.room({ z: zc, w: W, d: D, h: H, c, ci: '#8d9490', fl: '#7a746c', fl2: '#716b63', top: dk, lip: .55, lipC: o, holes: { f: [{ x: -4.4, w: 4.1, h: 3.4, open: true }, { x: 2.7, w: 7.4, h: 3, open: true }], l: [{ x: -.6, w: 2.6, h: .9, y: 2.3, glass: true, nx: 4 }], b: [{ x: -6.1, door: 'metal', c: o }] } });
  b.sign('CAR PARTS', 6.4, 1.05, 2.4, F + H - .92 + 1.15, zf + .3, { bg: dk, fg: '#ffb45a', lit: true, board: o }); b.sign('REPAIRS', 3.4, .5, -4.4, F + 3.52, zf + .06, { bg: o, fg: dk }); mast(b, 11.2, 7.6, 5.8, 'CAR PARTS\nWASH', 2.8, 1.5, { box: o, bg: dk, fg: '#ffb45a', lit: true });
  b.lamp(11.2, 5.8, 6.4, { mode: 'dusk', color: '#ffc98a', power: 24, far: 15 }); b.lamp(-4.4, F + 3.4, zc, { color: '#fff0cf', power: 26, far: 11 }); b.lamp(2.7, F + 3.3, zc + 1.6, { color: '#fff0cf', power: 28, far: 12 }); b.lamp(2.4, 4.2, zf + 2, { mode: 'dusk', color: '#ffc98a', power: 22, far: 13 });
  b.in(() => {
    for (const [x, w] of [[-4.4, 2.6], [.8, 2.6], [4.4, 2.6]]) tube(b, x, F + H - .06, zc + .4, w);
    // the shop: two walls of goods
    b.serve('vend', .85, F, zf - D + 1, { shop: 'parts' }); b.serve('vend', W / 2 - .85, F, zc + .35, { shop: 'tools' }, { ry: -PI / 2 }); b.model('spray_paint_bottles', 3.6, F + .92, zf - D + .62, { solid: false }); b.furnish.table(3.6, zf - D + .66, 0, { w: 1.5, d: .6, h: .92, c: '#6e5a45' }); b.model('metal_stool_02', 4.7, F, zf - D + 1.1); b.sign('PAINT', .9, .26, 3.6, F + 1.62, zf - D + .22, { bg: o, fg: dk });
    // the bay
    for (const s of [-1, 1]) { b.box(.12, .012, 6.4, '#d8b34a', -4.4 + s * 1.75, F + .012, zc + .7); b.box(.5, .05, 5, '#4a4a48', -4.4 + s * .82, F + .01, zc + .6); } b.serve('fixer', -1.95, F, zf - 1.5, {}, { ry: -PI / 2 });
    b.furnish.table(-6.7, zc - 1.9, PI / 2, { w: 1.7, d: .72, h: .8, c: '#6e5a45' }); b.model('metal_tool_chest', -6.7, F + .8, zc - 2.1, { ry: PI / 2 }); b.loot('tools', -6.7, F + .82, zc - 1.35, .8); b.model('tool_cart', -6.5, F, zc + .3, { ry: PI / 2 }); b.model('portable_welding_cart', -6.6, F, zc + 1.9, { ry: PI / 2 }); b.furnish.table(-2.7, zf - D + .68, 0, { w: 1.5, d: .72, h: .8, c: '#6e5a45' }); b.model('drill_press_01', -2.4, F + .8, zf - D + .68, { s: .9 }); b.box(3, .9, .04, '#6b4a30', -4.1, F + 1.35, zf - D + .23); for (const [x, y, w, h, a] of [[-1.25, .2, .06, .5, 0], [-1.25, .64, .2, .1, 0], [-.9, .22, .05, .46, .1], [-.62, .22, .05, .4, .1], [-.36, .22, .05, .34, .1], [0, .2, .05, .5, 0], [.02, .62, .28, .07, 0], [.4, .25, .3, .05, .5], [.4, .5, .3, .05, .5], [.85, .2, .07, .3, -.2], [1.1, .2, .04, .5, 0], [1.28, .2, .04, .5, 0]]) b.box(w, h, .025, C.steel, -4.1 + x, F + 1.35 + y, zf - D + .27, { rz: a, m: 'metal' }); b.model('rusted_wheel_rim_01', -5.6, F + .3, zf - D + .42, { rx: -.25, solid: false }); b.box(1.6, .28, .4, '#6e5a45', -5.4, F, zf - D + .45); b.model('wall_clock', -1.7, F + 2.75, zf - D + .24, { solid: false }); b.furnish.shelf(2.2, zc + .9, 0, { w: 2, h: 1.5, n: 3, table: 'parts', k: .5, c: dk, back: false }); for (let i = 0; i < 4; i++) b.model('old_tyre', 5.6, F + .09 + i * .175 - .3, zf - .9, { rx: PI / 2, solid: false }); b.solid(.6, .7, .6, 5.6, F, zf - .9, { k: 'steel' });
    b.loot('tools', -6.5, F + 1.02, zc + .3, .6);
  });
  // outside: the wash you drive through along the road side, wheels, the bin
  b.serve('wash', -1.5, .06, 5.3, {}, { ry: PI / 2 }); b.pave(8, 4.2, '#6b6f6e', -1.5, 5.3); b.serve('tyreomat', 9.3, .03, -1.4, {}, { ry: -.35 }); b.serve('sellbox', -9, .03, -2.6, {}, { ry: .25 }); b.sign('SCRAP', 1.3, .36, -9, 2, -3.12, { ry: .25, bg: o, fg: dk, two: true });
  for (const [x, z, n] of [[-8.6, -6.2, 5], [-9.4, -6.7, 3]]) { for (let i = 0; i < n; i++) b.model('old_tyre', x + b.jit(.04), .09 + i * .175 - .3, z + b.jit(.04), { rx: PI / 2, solid: false }); b.solid(.6, n * .175, .6, x, 0, z, { k: 'steel' }); } b.model('exterior_aircon_unit', 0, F + 1.6, zf - D - .22, { ry: PI, solid: false }); b.furnish.barrel(8.4, 0, -4.6, '#3f6f8a'); b.furnish.barrel(9.1, 0, -5, C.rust); if (b.chance(.5)) b.car(9.6, -9.6, .4, .9);
});

/* ---------- the hospital: small, clean once. Reception in front, two beds behind a half wall ---------- */
place('clinic', { r: 16, off: 18 }, b => {
  const W = 13.4, D = 8.2, zf = -3, zc = zf - D / 2, H = 3.1, g = '#4f8f73', w = '#e4e0d2'; apron(b, 18, zf, '#55514d'); b.base = .34;
  b.room({ z: zc, w: W, d: D, h: H, c: w, ci: '#c9d3c6', fl: '#b9c0b4', fl2: '#8fa598', cl: '#d5d6cb', top: '#6b716c', lip: .5, lipC: g, holes: { f: [{ x: -1.1, w: 1.1, h: 2.3, door: 'glass', c: g }, { x: -4.2, w: 2.6, h: 1.4, y: .95, glass: true }, { x: 3.4, w: 4.2, h: 1.2, y: 1.15, glass: true }], r: [{ x: -.5, w: 2, h: 1, y: 1.3, glass: true }], b: [{ x: -5.5, door: 'metal', c: g }] } });
  for (const [l, r] of [[-W / 2 - .02, -1.1 - .64], [-1.1 + .64, W / 2 + .02]]) b.box(r - l, .34, .03, g, (l + r) / 2, F + .5, zf + .01);      // the band leaves the door free
   b.block(2.8, .16, 1.7, g, -1.1, F + 2.6, zf + .85, { big: true }); for (const s of [-1, 1]) b.block(.1, 2.7, .1, w, -1.1 + s * 1.25, 0, zf + 1.6);
  b.sign('HOSPITAL', 4.6, .92, 2.6, F + H + .5, zf + .32, { bg: g, fg: '#f4f1e4', lit: true, board: w }); cross(b, -1.1, F + H + .42, zf + .42, 1.15, '#ff6b5a'); mast(b, 8, 6.2, 5.2, (q, W, H) => { q.fillStyle = '#f1eee0'; q.fillRect(0, 0, W, H); q.fillStyle = '#c4342b'; q.fillRect(W * .41, H * .12, W * .18, H * .76); q.fillRect(W * .12, H * .41, W * .76, H * .18); }, 1.7, 1.7, { box: g, lit: true });
  b.lamp(8, 5.4, 5, { mode: 'dusk', color: '#ffe9d6', power: 22, far: 15 }); b.lamp(-1.1, F + 2.4, zf + 1, { mode: 'dusk', color: '#eaffea', power: 18, far: 11 }); b.lamp(3.6, F + 2.7, zc - .4, { color: '#f1fff0', power: 28, far: 11 }); b.lamp(-3.6, F + 2.7, zc, { color: '#f6fff0', power: 20, far: 10 });
  b.in(() => {
    for (const [x, z] of [[-3.8, zc + 1.4], [-3.8, zc - 1.8], [2.4, zc + .3], [5, zc + .3]]) tube(b, x, F + H - .05, z, 1.7, '#f2fff4');
    b.wall(D - 3.1, 1.25, { y: F, x: .55, z: zc - 1.4, ry: PI / 2, t: .14, both: true, c: '#c9d3c6', ci: '#c9d3c6' }); b.box(.2, .05, D - 3.1, g, .55, F + 1.25, zc - 1.4);
    // reception and the chairs
    b.furnish.counter(-3.6, zc - 1.5, 0, { w: 3, c: g, top: '#e9e2cf' }); b.thing('bell', -2.7, F + .98, zc - 1.42); b.model('metal_stool_02', -3.6, F, zc - 2.5); b.model('drawer_cabinet', -4.9, F, zf - D + .52, {}); b.model('wall_clock', -2.6, F + 2.1, zf - D + .24, { solid: false }); for (let i = 0; i < 3; i++) b.model('plastic_monobloc_chair_01', -6.05, F, zf - 1.1 - i * .85, { ry: PI / 2 }); b.furnish.plant(-6.1, F, zf - 3.9, 1.1, '#5f7f3f', '#8d9a90'); b.loot('office', -4.6, F + 1, zc - 1.5, .7);
    // the beds, heads against the back wall. The machine with the serum between the door and the beds
    for (const x of [2, 4.2]) b.serve('medbed', x, F, zf - D + 1.35, { foot: [0, -1.75] }, { ry: PI }); b.serve('dose', 1.35, F, zf - 1.1, {}, { ry: -PI / 2 });
    for (const x of [3.1]) { b.box(.03, .03, 2.4, C.steel, x, F + 2.15, zf - D + 1.4, { m: 'metal' }); for (let i = 0; i < 9; i++) b.box(.05, 1.75, .17, i % 2 ? '#8fb8a4' : '#9cc4b0', x + (i % 2 ? .02 : -.02), F + .38, zf - D + .4 + i * .17); }
    b.model('wheelchair_01', 5.7, F, zf - 1.3, { ry: -2.2 }); b.model('WetFloorSign_01', -.6, F, zf - 2.2, { ry: .4 }); b.model('vintage_crutches_01', 6.42, F, zc - .9, { ry: -PI / 2, solid: false }); b.furnish.table(6.1, zc + .6, PI / 2, { w: 1.1, d: .5, h: .85, c: '#c9c4b4' }); b.model('medical_box', 6.1, F + .85, zc + .6, { ry: -PI / 2, solid: false }); b.loot('medical', 6.05, F + .87, zc + .25, .8); b.furnish.shelf(3.1, zf - .45, PI, { table: 'medical', k: .4, w: 1.6, h: 1.05, n: 3 });
  });
});

/* ---------- an ambulance that was on its way to somebody. Its back is open, its lights still turn ---------- */
place('ambulance', { r: 0, off: 8.2, w: 1.5 }, b => {
  const z = b.ctx.road(0) - b.ctx.roadW / 2 - 2.2, q = b.jit(.08); b.serve('rescuevan', 0, b.ctx.ground(0, z), z, {}, { ry: PI / 2 + q }); for (const [x, k] of [[-4.6, .2], [-5.6, .9], [-6.8, 1.7]]) b.furnish.cone(x, z + 1.2 - k * .2, b.ctx.ground(x, z + 1)); b.lamp(0, 2.9, z, { mode: 'blink', color: '#7dffa0', power: 16, far: 14 });
});
