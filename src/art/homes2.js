// More houses made the way of homes.js: the diner, the radio house, the water tower, the greenhouse, the bus stop.
import { lerp, PI, TAU } from '../lib.js';
import { C, F, apron, mast } from './buildings.js';
import { diner } from './diner.js';
import { home, dim, shuffle, curtain, roof, tiles, wain, cable, real, open, aj, rich, bed, bedside, books, cans, washroom, current, light, lightswitch, wallLamp, litter, board, part, lit } from './homes.js'; import * as L from './light.js';
import { tankhouse } from './tankhouse.js';
import { greenhouse } from './greenhouse.js';
import { radiohouse } from './radiohouse.js';

/* ================= THE DINER ================= */
home('kitchen', { skin: 'tin', r: 16, off: 17 }, ['quiet', 'dark', 'locked', 'robbed', 'light', 'barred', 'phone', 'nest', 'alarm', 'stand', 'raiders', 'bait', 'burning', 'fallen'], diner);

/* ================= THE RADIO HOUSE ================= */
home('radio', { skin: 'wood', r: 14, off: 16 }, ['quiet', 'dark', 'locked', 'robbed', 'light', 'barred', 'phone', 'nest', 'alarm', 'stand', 'raiders', 'bait', 'burning', 'fallen'], radiohouse);      // radiohouse.js

/* ================= THE WATER TOWER ================= the pump house below, and somebody's home in the empty tank */
home('watertower', { skin: 'tin', r: 13, off: 17 }, ['quiet', 'dark', 'locked', 'robbed', 'light', 'barred', 'nest', 'alarm', 'stand', 'raiders', 'bait', 'fallen'], tankhouse);

/* ================= THE GREENHOUSE ================= still watered by somebody */
home('greenhouse', { r: 14, off: 17 }, ['quiet', 'dark', 'locked', 'robbed', 'light', 'nest', 'raiders', 'bait', 'stand', 'alarm', 'burning'], greenhouse);      // greenhouse.js

/* ================= THE BUS STOP ================= a waiting hall, a ticket window, and the luggage of people who are not here */
home('busstop', { skin: 'wood', r: 10, off: 10.5 }, ['quiet', 'dark', 'locked', 'robbed', 'light', 'phone', 'nest', 'alarm', 'stand', 'raiders', 'fallen'], b => {
  const [c, trim] = b.pick([['#b09a68', '#7a4030'], ['#9fb0a2', '#4a5a4a'], ['#b8a593', '#4a5a6a']]), W = 8.6, D = 3.8, H = 2.6, zf = -.6, zc = zf - D / 2, zb = zf - D, xs = 1.6, X = 2.95, P = { W, D, H, zf, zc, zb }; L.clad(b, { look: 'filling', out: 'brick', floor: 'concrete', trim: '#8f9a90', wain: 'wood' }); b.pave(12, 4.6, '#7a746a', 0, 1.6); apron(b, 9, zf, '#6f6a62');
  const shell = L.outer(b, () => b.room({ z: zc, w: W, d: D, h: H, c, ci: '#a99c84', base: '#77726a', fl: '#7a756b', roof: false, holes: { f: [{ x: -1.5, w: 4.4, h: 2.3, open: true }, { x: 2.95, w: 1.4, h: 1, y: 1, glass: true, nx: 2 }], l: [{ x: 0, w: 1.6, h: 1, y: 1.1, glass: true }], r: [{ x: .2, door: 'metal', c: trim }] } })); L.roof(b, P, '#6d5f55', [.05, .5], { trim, few: true }); L.trim(b, shell, { W, H, few: true }); b.block(W + .8, .12, 1.5, '#6d5f55', 0, F + H - .1, zf + .85, { k: 'deck' }); for (const x of [-4.2, .9, 4.2]) b.block(.12, H, .12, trim, x, .02, zf + 1.45, { k: 'post' }); b.block(W + .8, .36, .08, trim, 0, F + H - .12, zf + 1.62, { k: 'tin' }); L.lips(b, { fr: b.solids.length - 1, x: 0, y: F + H - .12, z: zf + 1.62, w: W + .8, h: .36, d: .08, ry: 0 }, '#d8d0ba'); b.mould('light/coach', 2.95, F + H + .5, zf + 1.588, { tint: { paint: dim(trim, 1.5) }, wear: { sheet: .35, steel: .5 }, fr: b.solids.length - 1 }); b.sign('COACH STATION', 3.4, .3, -1.4, F + H - .09, zf + 1.67, { bg: null, fg: '#efe4c8', lit: true }); b.sign('TICKETS', .9, .18, X, F + 2.15, zf + .012, { bg: null, fg: '#4a3f36' });
  b.in(() => { part(b, D - .4, H, xs, zc, PI / 2, [], '#a39a86', '#a99c84'); b.seat('bench', -3, F, zb + .55); b.seat('bench', -.9, F, zb + .55);
    b.sign((g, w, h) => { g.fillStyle = '#d5cdb6'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b2622'; g.textAlign = 'left'; g.font = `900 ${h * .075}px "Arial Narrow",sans-serif`; g.fillText('DEPARTURES', w * .08, h * .11); g.font = `700 ${h * .048}px "Courier New",monospace`; ['06:10  COAST', '08:45  NORTH', '11:20  COAST', '14:05  MINES', '17:30  NORTH', '21:15  COAST'].forEach((t, i) => { const y = h * (.24 + i * .115); g.fillText(t, w * .08, y); g.fillRect(w * .07, y - h * .018, w * .62, h * .01); }); g.fillStyle = '#8a2a1e'; g.save(); g.translate(w * .5, h * .62); g.rotate(-.25); g.font = `900 ${h * .1}px "Arial Narrow",sans-serif`; g.textAlign = 'center'; g.fillText('NO SERVICE', 0, 0); g.restore(); }, .8, 1.05, -2, F + 1.25, zb + .21, { board: '#4a3826' }); b.model('wall_clock', 0.2, F + 2, zb + .21, { solid: false });
    const L = shuffle(b, [[-3.62, zf - .86], [-2.7, zf - 1.2], [-.2, zf - 1.3], [.8, zf - .9], [-1.9, zf - 2.1], [1, zf - 2.4]]).slice(0, 3 + Math.floor(b.r() * 3)); for (const [x, z] of L) real(b, 'vintage_suitcase', x, z, b.jit(1.4), { loot: ['luggage', 'clothes'], k: rich(b) * .8 + .1, ajar: aj(b, open(b) + .1) }); litter(b, -1.4, zf - 1.7, 1.6, 5); real(b, 'metal_trash_can', 1.1, zf - .46, 0, { loot: ['junk', 'food'], k: .7 }); b.loot('medical', -3.9, F, zb + 1.3, .4); b.loot('food', -1.9, F + .5, zb + .55, rich(b) * .7);
    light(b, -1.4, zc, 'hall', { h: 2.58, tube: 1, flip: true, mode: 'flicker' }); lightswitch(b, 1.49, zf - 2.6, -PI / 2, 'hall', true);
    // behind the window
    real(b, 'metal_office_desk', X, zf - .72, PI, { loot: ['till', 'office', 'till', 'bedside', 'coins', 'medical'], k: rich(b) * .8, ajar: aj(b) }); b.table = [X, zf - .7, F + .8]; real(b, 'CashRegister_01', X - .5, zf - .75, 0, { y: F + .8 }); real(b, 'SchoolChair_01', X - .2, zf - 1.5, 0, {}); real(b, 'steel_locker', 1.95, zb + 1.15, PI / 2, { loot: ['clothes', 'weapon', 'luggage'], k: rich(b) + .1, ajar: aj(b) }); real(b, 'vintage_suitcase', 2.13, zb + .54, .06, { loot: 'luggage', k: rich(b) + .2 }); real(b, 'vintage_suitcase', -3.1, zb + .62, .05, { y: F + .5, loot: 'luggage', k: rich(b) + .1 }); current(b, 3.7, zb + .7, 0, { gen: false }); board(b, X - .5, 1.4, zb + .21); light(b, X, zc, 'desk', { h: 2.58, flip: lit(b) }); lightswitch(b, 4.09, zf - 1.1, -PI / 2, 'desk', lit(b)); });
  b.group(1.5, F + 1.05, zf + .02, 0, () => b.thing('phone', 0, 0, .1, { calls: 2 })); b.thing('vending', -4.95, .04, zf + .2, { n: 1, c: b.pick(['#5f7f88', '#8a3a2c']) }); b.block(.08, 2.8, .08, C.steel, 5.4, 0, zf + 1.9, { m: 'metal' }); b.group(5.4, 2.3, zf + 1.9, PI / 2, () => b.sign('BUS', .5, .5, 0, 0, 0, { bg: '#3f5f6a', fg: '#e8e0c8', two: true, board: '#3f5f6a' }));
  b.inn = [[-1.4, zf - 1.4], [-3.4, zf - 1.8], [X, zf - 2.1]]; b.hide = [[5, zf - 2.6], [-4.8, zf - 1.4], [-4.7, zb + .3]]; b.back = [-8.5, zb - 1, 0]; b.siren0 = [1.72, F + 1.9, zc, PI / 2]; b.front = [2.4, 3]; L.done(b, P);
});
