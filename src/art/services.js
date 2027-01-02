// The places where people do something for the traveller: a casino, a garage that sells parts, a small hospital, and an ambulance that was left by the road.
// Built and furnished like the houses (buildings.js, homes.js): what looks loose is loose, doors and cupboards open, switches switch. The machines in them are entities: b.serve(kind, …), made by mods/places.js.
// These are not in BUILDINGS: the road of a trip is drawn from that bag, and trips that are already under way would get another road.
import * as T from 'three';
import { F, apron, mast, hail, settleIn } from './buildings.js';
import { dim, tiles, real, aj, rich, bed, books, washroom, current, light, lightswitch, wallLamp, litter, board, part, cable, curtain } from './homes.js';
import { PI, clamp, lerp } from '../lib.js';
import { SILO } from './rocket.js';
import { PIT } from './limo.js';
import { carparts } from './carparts.js';
import { clinic } from './clinic.js';
import { grinder } from './grinder.js';
import { silo } from './silo.js';
import { lockup } from './lockup.js';
import { crushring } from './crushring.js';
import { casino } from './casino.js'; import { dugout, roadblock } from './dugout.js'; import * as LIGHT from './light.js';

export const SERVICES = {}, YARDS = {};      // YARDS: places with a list of their own in places.js, for the four services take turns
const place = (id, o, build) => { const d = (o.yard ? YARDS : SERVICES)[id] = { id, r: 16, off: 18, w: 1, ...o, inner: build, build: b => { if (o.skin) b.skin = o.skin; d.inner(b); hail(b, id); settleIn(b); return b; } }; };
const bulbs = (b, pts, c = ['#ffce73', '#ff8a5c']) => pts.forEach(([x, y, z], i) => { if (b.r() < .12) b.ball(.045, '#4a3f36', x, y, z, { seg: 8, rows: 6 }); else b.ball(.05, c[i % c.length], x, y, z, { m: 'glow', seg: 8, rows: 6 }); });      // one in eight has burnt out
const cross = (b, x, y, z, s, c, o = {}) => b.group(x, y, z, o.ry || 0, () => { b.box(s * .32, s, .05, c, 0, 0, 0, { m: o.m || 'glow' }); b.box(s, s * .32, .05, c, 0, s * .34, .001, { m: o.m || 'glow' }); });
// a strip light under the ceiling, or a lamp on a cord. Both belong to a switch
export const strip = (b, x, y, z, zone, o = {}) => { b.model('mounted_fluorescent_lights', x, y - .04, z, { solid: false, s: 1.9, ry: o.ry }); b.lamp(x, y - .14, z, { sw: zone, flip: true, mode: o.mode || 'on', color: o.c || '#eaf0df', power: o.p || 20, far: 12, bulb: .03 }); };

/* ---------- the skin of a box made with b.room: the same four sides and the same holes ---------- */
const sides = (x, z, w, d, holes, fn) => b => { for (const [k, len, gx, gz, ry] of [['f', w, 0, d / 2, 0], ['b', w, 0, -d / 2, PI], ['r', d, w / 2, 0, PI / 2], ['l', d, -w / 2, 0, -PI / 2]]) b.group(x + gx, 0, z + gz, ry, () => fn(len, holes[k] || [], k)); };
// a stripe along a wall that leaves doors and windows free
const stripe = (b, len, y, h, c, z, holes, t = .02) => { let a = -len / 2; for (const q of holes.filter(o => (o.y || 0) < y - F + h - .001 && (o.y || 0) + (o.h || 2.1) > y - F + .001).sort((p, r) => p.x - r.x)) { const e = q.x - (q.w || .98) / 2 - .05; if (e > a) b.box(e - a, h, t, c, (a + e) / 2, y, z, { big: false }); a = q.x + (q.w || .98) / 2 + .05; } if (len / 2 > a) b.box(len / 2 - a, h, t, c, (a + len / 2) / 2, y, z, { big: false }); };
// tin or boards standing upright from y0 to y1, cut round the openings
const upright = (b, len, y0, y1, c, holes, o = {}) => { const { s = .3, t = .05, m = 'metal', k = .5 } = o, n = Math.round(len / s), w = len / n; for (let i = 0; i < n; i++) { const x = -len / 2 + (i + .5) * w, q = holes.find(h => Math.abs(h.x - x) < (h.w || .98) / 2 + w * k / 2 + .06), col = dim(c, .9 + .18 * b.r()), put = (a, e) => { if (e - a > .05) b.box(w * k, e - a, t, col, x, a, t / 2, { m, big: false }); }; if (!q) put(y0, y1); else { put(y0, Math.min(y1, F + (q.y || 0) - .06)); put(Math.max(y0, F + (q.y || 0) + (q.h || 2.1) + .06), y1); } } };
export const skin = (b, x, z, w, d, holes, o) => sides(x, z, w, d, holes, (len, hs, k) => { if (o.skip?.includes(k)) return; if (o.tin) upright(b, len, F + (o.lowH ?? .9), F + o.H, o.tin, hs, o.rib); if (o.low) { stripe(b, len + .03, F - .02, o.lowH ?? .9, o.low, .02, hs, .06); stripe(b, len + .05, F + (o.lowH ?? .9), .05, dim(o.low, .7), .03, hs, .08); } if (o.band) stripe(b, len + .04, F + o.bandY, .15, o.band, .035, hs, .08); })(b);
// the lower half of the walls inside
const lining = (b, x, z, w, d, holes, c, h, o = {}) => b.in(() => sides(x, z, w, d, holes, (len, hs, k) => { if (o.skip?.includes(k)) return; stripe(b, len - .4, F, h, c, -.212, hs, .022); stripe(b, len - .4, F + h, .045, dim(c, .7), -.222, hs, .045); stripe(b, len - .4, F, .1, dim(c, .55), -.226, hs, .03); if (o.n) for (let i = 1, n = Math.round(len / o.n); i < n; i++) { const X = -len / 2 + i * len / n; if (!hs.some(q => Math.abs(q.x - X) < (q.w || .98) / 2 + .08 && (q.y || 0) < h)) b.box(.05, h - .1, .02, dim(c, .8), X, F + .1, -.23); } })(b));
// a counter that belongs to the house: panels, a worn top, a rail for the feet
export const counter = (b, x, z, ry, w, o = {}) => b.group(x, F, z, ry, () => { const { h = 1.06, d = .58, c = '#4a2c20', top = '#7d4c2c', rail } = o; b.block(w, h - .05, d, c, 0, 0, 0); b.block(w + .16, .06, d + .2, top, 0, h - .05, .02); b.box(w + .18, .025, d + .22, dim(top, .7), 0, h - .075, .02); b.box(w + .02, .12, d + .03, dim(c, .55), 0, 0, 0); const n = Math.max(2, Math.round(w / .7)); for (let i = 0; i < n; i++) { const X = -w / 2 + w * (i + .5) / n, W = w / n - .14; for (const [a, e, u, v] of [[W, .035, 0, .2], [W, .035, 0, h - .22], [.035, h - .4, -W / 2, .2], [.035, h - .4, W / 2, .2]]) b.box(a, e, .025, dim(c, 1.35), X + u, v, d / 2 + .008); } if (rail) { b.pipe([[-w / 2, .2, d / 2 + .16], [w / 2, .2, d / 2 + .16]], .022, rail, { m: 'metal' }); for (let i = 0; i <= 3; i++) b.box(.03, .03, .17, rail, -w / 2 + .1 + (w - .2) * i / 3, .185, d / 2 + .08, { m: 'metal' }); } });
const gutter = (b, x, z, y, out = 1) => b.pipe([[x, y, z], [x, .5, z], [x + out * .1, .22, z + .22]], .05, '#7d7f78', { m: 'metal', k: .03 });
export const stains = (b, x, z, r, n) => { for (let i = 0; i < n; i++) b.pave(.3 + b.r() * .7, .25 + b.r() * .5, '#2b2824', x + b.jit(r), z + b.jit(r), { y: F + .013, ry: b.r() * 3, m: 'in' }); };

/* ---------- the casino: warm, red and a little worn. Front door in the middle, machines on the left, the table on the right, the bar at the back. A small wing: toilet, and the room where the money is counted ---------- */
place('casino', { r: 22, off: 19 }, b => casino(b));      // art/casino.js. First in this list, always: trips under way count by it

/* ---------- the garage: a bay to fix the car in, a shop with two walls of parts, an office and a toilet, a wash outside, a bin for scrap ---------- */
place('garage', { skin: 'tin', r: 20, off: 21 }, b => carparts(b));      // art/carparts.js

/* ---------- the hospital: small, clean once. Waiting room and reception in front, two beds behind glass, a doctor's room and a toilet in the wing ---------- */
place('clinic', { r: 16, off: 18 }, b => clinic(b));      // art/clinic.js

/* ---------- an ambulance that was on its way to somebody. Its back is open, its lights still turn ---------- */
/* ---------- the grinder: a ramp, a machine that eats cars, a hut, a crane and pressed cubes. Its plan and its looks: grinder.js ---------- */
place('grinder', { yard: 1, skin: 'tin', r: 19, off: 21 }, b => grinder(b));

/* ---------- the old silo: a hole of sixteen metres with stairs along its walls, two concrete lids that never closed again, a platform with an engine on it, and a button at the very bottom. deep: the ground is taken away here (mods/places.js); the slab around it covers what is taken away too much ---------- */
place('silo', { yard: 1, r: 30, off: 37, deep: { r: 6.4, sink: SILO.d + 2.6 } }, b => silo(b));      // art/silo.js

place('ambulance', { r: 0, off: 8.2, w: 1.5 }, b => {
  const z = b.ctx.road(0) - b.ctx.roadW / 2 - 2.2, q = b.jit(.08); b.serve('rescuevan', 0, b.ctx.ground(0, z), z, {}, { ry: PI / 2 + q }); for (const [x, k] of [[-4.6, .2], [-5.6, .9], [-6.8, 1.7]]) b.furnish.cone(x, z + 1.2 - k * .2, b.ctx.ground(x, z + 1)); b.lamp(0, 2.9, z, { mode: 'blink', color: '#7dffa0', power: 16, far: 14 });
});

/* ---------- a car show nobody came to: a slab, rows of chairs, and a hole with a board over it (mods/limo.js) ---------- */
place('tvpit', { yard: 1, r: 30, off: 37, deep: { r: 8, sink: 9 } }, b => {
  const { w: W, l: L, d: D, lid, deck: R, step: N } = PIT, con = '#8d877c', dk = '#4b4a46', yel = '#b8922f', rust = '#74482c'; LIGHT.clad(b, {});
  const plate = (x0, x1, z0, z1) => { const w = x1 - x0, d = z1 - z0, x = (x0 + x1) / 2, z = (z0 + z1) / 2; b.solid(w, 1.3, d, x, .02 - 1.3, z, { k: 'stone', c: con }); const n = Math.max(1, Math.round(w / 5)), m = Math.max(1, Math.round(d / 5)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) b.box(w / n - .02, .05, d / m - .02, dim(con, .84 + b.r() * .24), x - w / 2 + w * (i + .5) / n, .04 - .05 + b.jit(.004), z - d / 2 + d * (j + .5) / m, { m: 'pave' }); b.box(w, .2, d, '#5d584f', x, .012 - .2, z, { k: 'stone', big: false }); };
  plate(-R, R, L, R); plate(-R, R, -R, -L); plate(-R, -W, -L, L); plate(W, R, N.z, L); plate(W, R, -L, -N.z); plate(N.x, R, -N.z, N.z); apron(b, 12, R - .3, '#57524a'); stains(b, 0, 13, 7, 9);
  // the walls of the shaft, three steps down to the lids
  const wall = (w, d, x, z, y = 0) => { b.block(w, D + y - .02, d, dim(con, .78), x, -D, z, { k: 'stone' }); }; for (const s of [-1, 1]) wall(W * 2 + 1, .5, 0, s * (L + .25), -.31); wall(.5, L * 2, -W - .25, 0, -.31); for (const s of [-1, 1]) wall(.5, L - N.z, W + .25, s * (L + N.z) / 2, -.31); wall(.5, N.z * 2, W + .25, 0, -lid - .02); b.block(W * 2 + 1, .5, L * 2 + 1, dim(con, .55), 0, -D - .62, 0, { k: 'stone' });
  const n = 4, run = (N.x - W) / n; for (let i = 0; i < n; i++) b.block(run, lid * (i + 1) / n + .3, N.z * 2 - .02, dim(con, .74 + (i % 2) * .08), W + run * (i + .5), -lid - .3, 0, { k: 'stone' }); for (const s of [-1, 1]) b.box(N.x - W, lid, .03, dim(con, .7), (W + N.x) / 2, -lid, s * (N.z - .01));
  for (const s of [-1, 1]) for (const z of [-3.4, 0, 3.4]) if (s < 0 || z) { b.box(.05, D - 1.3, .16, rust, s * (W - .02), -D, z, { m: 'metal' }); } for (const s of [-1, 1]) for (let i = 0; i < 3; i++) b.box(.012, .3 + b.r() * .5, .1 + b.r() * .2, dim(rust, .8), s * (W - .008), -.75, b.jit(L * .8));
  // a painted line round the edge, broken off at the steps
  const line = (w, d, x, z) => b.box(w, .012, d, yel, x, .042, z, { m: 'pave' }); for (const s of [-1, 1]) line(W * 2 + .9, .22, 0, s * (L + .34)); line(.22, L * 2 + .46, -W - .34, 0); for (const s of [-1, 1]) line(.22, L - N.z + .2, W + .34, s * (L + N.z + .24) / 2);
  b.serve('showpit', 0, 0, 0, { left: 1 }); b.serve('showlift', 0, -D, 0, {});
  // two legs for the board, and a lamp that looks at it
  for (const x of [-8.2, -4.2]) { b.block(.24, 3.58, .24, dk, x, 0, 6.4, { m: 'metal', k: 'steel' }); b.box(.6, .06, .6, dk, x, .045, 6.4, { m: 'metal' }); b.box(.5, .03, .24, dk, x, 3.565, 6.4, { m: 'metal' }); } b.pipe([[-6.2, 5.8, 6.4], [-6.2, 6.6, 6.5], [-6.2, 6.72, 7.2], [-6.2, 6.62, 7.58]], .025, dk, { m: 'metal', seg: 8 }); b.cyl(.2, .07, .16, rust, -6.2, 6.5, 7.6, { m: 'metal', seg: 10, open: true }); b.beam([-8.2, .4, 6.4], [-4.2, 3.4, 6.4], .07, rust, { m: 'metal' }); b.lamp(-6.2, 6.5, 7.6, { color: '#ffe2a8', power: 26, far: 13, bulb: .08 });
  // the rows, most of the seats still on their bolts; a rope on posts in front of them
  for (let j = 0; j < 3; j++) for (let i = 0; i < 6; i++) if (b.r() < .62) { const x = 6.4 + j * 1.5 + b.jit(.12), z = -4.2 + i * 1.5 + b.jit(.12); b.group(x, 0, z, -PI / 2 + b.jit(.25), () => { const c = b.pick(['#8e3b2c', '#4f6d62', '#c0a267']); b.mould('light/seat', 0, 0, 0, { tint: { paint: c }, wear: .5, fr: b.solids.length }); b.solid(.46, .05, .44, 0, .42, 0, { k: 'board', c }); }); }
  for (let i = 0; i < 5; i++) { const z = -4.8 + i * 2.4; if (Math.abs(z) < 1.3) continue; b.cyl(.16, .2, .05, dk, 4.6, 0, z, { m: 'metal', seg: 14 }); b.cyl(.025, .025, .95, '#b8922f', 4.6, .04, z, { m: 'metal', seg: 8 }); b.ball(.05, '#b8922f', 4.6, 1.02, z, { m: 'metal', seg: 8, rows: 6 }); } for (const s of [-1, 1]) b.pipe([[4.6, .93, s * 2.4], [4.6, .66, s * 3.6], [4.6, .93, s * 4.8]], .022, '#7e2f26', { seg: 8, k: .5, surf: 'plastic' });
  // coloured bulbs on a cable all round
  const poles = [[-R + 2, R - 2], [R - 2, R - 2], [R - 2, -R + 2], [-R + 2, -R + 2]]; for (const [x, z] of poles) b.block(.14, 5, .14, rust, x, 0, z, { m: 'metal', k: 'steel' }); poles.forEach(([x, z], i) => { const [X, Z] = poles[(i + 1) % 4], pts = Array.from({ length: 13 }, (_, k) => { const u = k / 12; return [x + (X - x) * u, 4.9 - Math.sin(u * PI) * 1.1, z + (Z - z) * u]; }); if (!i) return; b.pipe(pts, .014, '#2a2724', { m: 'metal', k: .02 }); bulbs(b, pts.slice(1, -1).map(p => [p[0], p[1] - .07, p[2]])); });
  b.loot('junk', -9, .05, -3, .8); b.loot('junk', 9.5, .05, 6.5, .8); b.loot('drink', 7, .05, 6.6, .8);
});

/* ---------- what is left of a war nobody remembers: a post with the small scout car under its net, and a roadblock where its turret lies (cardata.js: weevil, TURRETS). How both look: dugout.js ---------- */
const SAND = '#a78c5e', RUST = '#74482c', POLE = '#6b5237';
export const bags = (b, x0, z0, x1, z1, n = 4, gap = 0) => { const L = Math.hypot(x1 - x0, z1 - z0), ry = Math.atan2(-(z1 - z0), x1 - x0), y = b.ctx.ground((x0 + x1) / 2, (z0 + z1) / 2); b.group(x0, y, z0, ry, () => { for (let j = 0; j < n; j++) for (let i = 0, m = Math.round(L / .56); i < m; i++) if (j < n - 1 || b.r() > gap) b.ball(.30, dim(SAND, .78 + b.r() * .3), (i + .5 + (j % 2) * .5) * L / m - (j % 2) * .1, .11 + j * .195, b.jit(.03), { s: [1.06, .40, .66], ry: b.jit(.1), rz: b.jit(.05), seg: 8, rows: 6 }); b.solid(L, n * .195 + .02, .36, L / 2, 0, 0, { k: 'stone', c: SAND }); }); };
export const hedgehog = (b, x, z, s = 1) => { const y = b.ctx.ground(x, z) + .62 * s, a = b.r() * 3; b.group(x, y, z, a, () => { for (const [rx, ry, rz] of [[.96, 0, 0], [-.48, 1.05, .83], [-.48, -1.05, -.83]]) b.group(0, 0, 0, 0, () => { b.box(.13, 1.9 * s, .025, RUST, 0, -.95 * s, 0, { m: 'metal' }); b.box(.025, 1.9 * s, .13, dim(RUST, .85), .055, -.95 * s, 0, { m: 'metal' }); b.box(.025, 1.9 * s, .13, dim(RUST, .85), -.055, -.95 * s, 0, { m: 'metal' }); }, { rx, ry, rz }); b.solid(.8 * s, 1.1 * s, .8 * s, 0, -.6 * s, 0, { k: 'steel', c: RUST }); }); };
place('dugout', { yard: 1, r: 13, off: 19 }, b => dugout(b));
// called warfield because there was a battlefield before it, and saved trips and the road ask for that name. Its ground (r, off) has to stay as it was: the railway keeps clear of it
place('warfield', { yard: 1, r: 30, off: 36 }, b => roadblock(b));

/* ---------- a garage that stands all by itself. Somebody shut it well and never came back: the Sixteen (cardata.js), and the only place where it stands ---------- */
place('lockup', { yard: 1, r: 13, off: 19 }, b => lockup(b));      // art/lockup.js
/* ---------- the old show ring: earth ramps and a row of cars somebody drove over every Saturday, seats for forty, a string of lamps, and the truck that did it still standing at the start of its run ---------- */
const slope = (b, side, w, c, x, y, z, o = {}) => { const g = new T.ExtrudeGeometry(new T.Shape(side.map(p => new T.Vector2(...p))), { depth: w, bevelEnabled: false }); g.translate(0, 0, -w / 2).rotateY(-PI / 2); return b.add(g, c, x, y, z, { m: 'metal', ...o }); };      // a body seen from its side: [z, y]
const flatcar = (b, x, z, ry, paint) => b.group(x, b.ctx.ground(x, z), z, ry, () => {
  const c = p => new T.Color(paint).lerp(new T.Color(RUST), clamp(.30 + .5 * Math.sin(p.x * 4.1 + p.y * 6) * Math.sin(p.z * 2.7 + x))), dk = '#14110f', k = b.jit(.06);
  slope(b, [[-2.02, .20], [-2.06, .55], [-1.05, .66], [-.72, .60 + k], [.30, .56], [.78, .64], [1.92, .50], [2.04, .22]], 1.66, c, 0, 0, 0); b.group(0, 0, -.18, b.jit(.05), () => { slope(b, [[-.86, .56], [-.60, .80 + k], [-.05, .69], [.52, .78 - k], [.92, .54]], 1.40, c, 0, 0, 0); b.box(1.42, .05, 1.0, dk, 0, .62, 0); }, { rz: b.jit(.05) });
  b.box(1.70, .05, .05, '#8f8a7c', 0, .40, 2.03, { m: 'metal', rz: b.jit(.08) }); b.box(1.70, .05, .05, '#8f8a7c', 0, .38, -2.05, { m: 'metal', rz: b.jit(.08) }); for (const s of [-1, 1]) for (const Z of [-1.28, 1.26]) { b.cyl(.30, .30, .19, '#1b1a19', s * .84, .19, Z + b.jit(.05), { rz: s * (PI / 2 - .55), seg: 14 }); b.cyl(.15, .15, .20, '#7c776c', s * .85, .195, Z, { rz: s * (PI / 2 - .55), m: 'metal', seg: 10 }); }
  for (let i = 0; i < 4; i++) b.box(.2 + b.r() * .4, .015, .1 + b.r() * .3, c({ x: i, y: 1, z: i }), b.jit(1.1), .02, b.jit(2.4), { ry: b.r() * 6, rx: b.jit(.2), m: 'metal' }); b.solid(1.64, .60, 4.0, 0, .02, 0, { k: 'steel', c: paint }); b.solid(1.36, .16, 1.4, 0, .62, -.18, { k: 'steel', c: paint });
});
place('crushring', { yard: 1, r: 24, off: 30 }, b => crushring(b, flatcar));      // art/crushring.js
