// Two places the army left: its post with the small armoured car under a net, and a roadblock where the turret of that car lies (cardata.js: weevil, TURRETS; mods/gunseat.js). Modelled in tools/forge/make/site_dugout.py.
// The post: first the skeleton (solids, dice, things, in an order that saved trips count by; add at its end only), then the looks, without dice and solids.
import { PI, hash } from '../lib.js'; import { bones } from './bones.js'; import { real } from './homes.js'; import { bags, hedgehog } from './services.js';      // services.js imports this file too: nothing of it may be used while loading
const SACK = '#a68d62', IRON = '#5c4b41', CANVAS = '#7b7454', FLAG = '#9c5a3c';

// a wall of sandbags along +x from 0, L long; fr: the solid it is
const course = (b, part, L, fr, o = {}) => b.mould('dugout/' + part, 0, 0, 0, { fr, tint: { sack: SACK }, wear: .5, s: [L / (+part.slice(4) / 10), 1, 1], ...o });
const cross = (b, s, y, ry) => b.mould('dugout/hedgehog', s.x, y, s.z, { ry, fr: s.fr, tint: { iron: IRON }, wear: .85 });

export const dugout = b => {
  const { quiet } = bones(b), G = b.ctx.ground, P = {};
  // three walls of bags, open to the road; the net over them; the car
  const W = [[-2.6, -6.4, 2.7, -6.4, .3], [-2.8, 1.4, -2.8, -6.3, .25], [2.8, -6.3, 2.8, .4, .25]]; P.bags = quiet(() => { for (const [x0, z0, x1, z1, gap] of W) bags(b, x0, z0, x1, z1, 5, gap); });
  const posts = [[-3.3, -6.6], [3.3, -6.6], [-3.3, 1.6], [3.3, 1.6], [-3.3, -2.5], [3.3, -2.5]]; P.posts = quiet(() => { for (const [x, z] of posts) b.block(.11, 3.15, .11, SACK, x, G(x, z), z, { k: 'wood', rz: b.jit(.03) }); for (let i = 0; i < 420; i++) { b.r(); b.r(); b.r(); b.r(); b.pick([0]); b.r(); b.r(); b.r(); b.jit(); b.jit(); } });
  b.car(0, -2.4, b.jit(.05), .5, { body: 'weevil', whole: 1 });
  // where they slept, and what they left
  const tent = f => b.group(6.2, 0, -3.6, -.35, f); P.tent = quiet(() => tent(() => { for (const s of [-1, 1]) b.solid(1.7, .06, 3, s * .535, .70, 0, { k: 'board', c: CANVAS, rz: s * -.92 }); })); tent(() => { b.loot('bedside', 0, .05, .5, .9); b.loot('clothes', 0, .05, -.6, .7); });
  real(b, 'wooden_military_crate', -4.6, -1.2, .4, { y: 0, loot: ['weapon', 'tools', 'junk'], k: .8 }); real(b, 'wooden_military_crate', -4.7, -3.0, -.15, { y: 0, loot: ['tools', 'junk', 'food'], k: .7 }); real(b, 'Barrel_01', 4.3, .9, .4, { y: 0 }); real(b, 'Barrel_01', 4.9, .5, 2, { y: 0 }); b.put('fuelCan', -4.2, G(-4.2, .3), .3); b.put('ammobox_rifle', -4.55, .5, -1.2); b.put('wrench', 3.9, .05, -.6); b.furnish.tyres(4.6, -6.3, 3, 0);
  quiet(() => { b.block(.09, 1.7, .09, SACK, 4.6, 0, 3.4, { k: 'wood', ry: .2 }); }); b.solids.at(-1).cut = true;      // a board with words stood here. It keeps its number, nothing else
  [P.cross] = quiet(() => hedgehog(b, -5.6, 3.6)); [P.pole] = quiet(() => b.block(.12, 4.4, .12, SACK, -6.6, 0, -5.6, { k: 'wood' }));
  b.lamp(0, 2.35, -4.6, { mode: 'dusk', color: '#ffcf8a', power: 9, far: 8, bulb: .05 });
  // new since 2 January 2027: the back of the tent is shut
  const back = b.solids.length; tent(() => b.solid(1.1, 1.1, .05, 0, .02, -1.52, { k: 'board', c: CANVAS }));

  /* ---------- how it looks ---------- */
  W.forEach(([x0, z0, x1, z1], i) => b.group(x0, G((x0 + x1) / 2, (z0 + z1) / 2), z0, Math.atan2(z0 - z1, x1 - x0), () => { const L = Math.hypot(x1 - x0, z1 - z0); b.group(i === 2 ? L : 0, 0, 0, i === 2 ? PI : 0, () => course(b, i ? 'bags77' : 'bags53', L, P.bags[i].fr)); }));
  posts.forEach(([x, z], i) => { const s = Math.sign(x), fr = P.posts[i].fr; b.mould('dugout/netpost', x, G(x, z), z, { fr, mirror: z > 0 ? s < 0 : s > 0, ry: z > 0 ? PI : z > -3 ? s * -.64 : 0, wear: .6 }); });
  for (const s of [-1, 1]) for (const [part, end, i] of [['netend', -1, 0], ['netnext', -1, 4], ['netmiddle', s, 4], ['netnext', 1, 4], ['netend', 1, 2]]) net(b, part, 0, 0, -2.5, s, end, P.posts[i + (s > 0 ? 1 : 0)].fr);
  b.mould('dugout/hanglamp', 0, 2.35, -4.6, { fr: P.posts[4].fr, wear: .5 });
  const t = { tint: { canvas: CANVAS }, wear: .5 }; tent(() => { b.mould('dugout/tentleft', 0, 0, 0, { ...t, fr: P.tent[0].fr }); b.mould('dugout/tentright', 0, 0, 0, { ...t, fr: P.tent[1].fr }); for (const s of [0, 1]) { b.mould('dugout/tentflap', 0, 0, 0, { ...t, mirror: !!s, fr: P.tent[s].fr }); b.mould('dugout/tentrope', 0, 0, 0, { fr: P.tent[1].fr, ry: s * PI }); } b.mould('dugout/tentpoles', 0, 0, 0, { fr: P.tent[1].fr, wear: .5 }); b.mould('dugout/tentback', 0, 0, 0, { ...t, fr: back }); b.mould('dugout/groundsheet', 0, 0, 0, { wear: .6 }); });
  cross(b, P.cross, G(-5.6, 3.6), P.cross.ry); b.mould('dugout/flagpole', -6.6, 0, -5.6, { fr: P.pole.fr, wear: .5 }); b.mould('dugout/flag', -6.6, 0, -5.6, { fr: P.pole.fr, tint: { flag: FLAG }, wear: .5, ry: .35 });
};
// one strip of the net, half as wide as it. x, y, z: the middle of the whole net. s: which side, end: which way it runs on. It belongs to the pole that holds it
const net = (b, part, x, y, z, s, end, fr) => b.mould('dugout/' + part + (part === 'netend' && s * end > 0 ? '2' : ''), x, y, z, { fr, ry: end > 0 ? PI : 0, mirror: end > 0 ? s < 0 : s > 0, wear: .5 });

/* ---------- the roadblock: one half of the road shut by bags, sixteen metres on the other half by concrete. Between the two a straight way of 2.9 m stays open along the middle for cars that nobody steers round anything (mods/rivals.js). On the free half there are 4.9 m ----------
   It was a battlefield before, with the same key, the same ground (r, off) and the turret as the first thing put down. Trips that had been there keep what lay there where it lay, the turret too, forty metres off the road; all others find it here. Its solids have other numbers now: what was broken there counts for the one with that number, and the rest does no harm (giveway.js). */
export const roadblock = b => {
  const { put } = bones(b), { ground: G, road, off } = b.ctx, mid = x => { const r = road(x); return Math.abs(r - off) < 6 ? r : off; }, at = (x, v) => [x, G(x, mid(x) + v), mid(x) + v];      // v: metres from the middle of the road, minus is our side
  const low = (x, z, ry, h) => Math.min(...[-h, 0, h].map(d => G(x + Math.cos(ry) * d, z - Math.sin(ry) * d)));      // nothing long hangs in the air where the ground falls away
  const wall = (x, z, ry, part) => { const L = +part.slice(4) / 10, X = x + Math.cos(ry) * L / 2, Z = z - Math.sin(ry) * L / 2, y = low(X, Z, ry, L / 2) - .02; b.group(x, y, z, ry, () => { const s = put(L, .78, .38, L / 2, 0, 0, { k: 'stone', c: SACK }); course(b, part, L, s.fr); }); };
  const pole = (x, v, ry) => { const [X, y, Z] = at(x, v), s = put(.13, 3, .13, X, y, Z, { k: 'wood', c: '#6f573b', ry }); b.mould('dugout/lamppost', X, y, Z, { ry, fr: s.fr, wear: .5 }); b.lamp(X + Math.sin(ry) * .62, y + 2.68, Z + Math.cos(ry) * .62, { mode: 'dusk', color: '#ffc06a', power: 60, far: 20, bulb: .08 }); };
  const steel = (x, v, ry) => { const [X, y, Z] = at(x, v), s = put(.8, 1.1, .8, X, y, Z, { k: 'steel', c: IRON, ry }); cross(b, s, y - .02, ry); };
  const beam = (x, v, ry) => { const [X, , Z] = at(x, v), y = low(X, Z, ry, .8), s = put(2.4, 1.02, .2, X, y, Z, { k: 'board', c: '#b9ae97', ry }); b.mould('dugout/trestle', X, y, Z, { ry, fr: s.fr, wear: .6 }); };
  // the turret, on two timbers beside the road
  const [tx, ty, tz] = at(1.2, -5.9); b.put('turret', tx, ty + .30, tz, {}, { ry: .5 }); for (const s of [-1, 1]) { const q = put(1.7, .16, .2, tx, ty, tz + s * .36, { k: 'stone', c: '#6f573b', ry: s * .04 }); b.mould('dugout/timber', tx, ty, tz + s * .36, { ry: s * .04, fr: q.fr, wear: .6 }); }
  // our half: a beam, bags, steel on the shoulder
  { const [x, , z] = at(-8, -1.5); wall(x, z, PI / 2, 'bags39'); } beam(-12.2, -2.9, PI / 2 + .1); steel(-8.3, -7.3, .4); steel(-5.6, -3.0, 1.3); pole(-8, -5.75, 0);
  // the other half: two blocks, steel behind them
  for (const [v, a] of [[2.18, .03], [3.72, -.05]]) { const [x, y, z] = at(8 + a * 2, v), s = put(1.4, .88, .5, x, y - .02, z, { k: 'stone', c: '#a29b8e', ry: PI / 2 + a }); b.mould('dugout/block', x, y - .02, z, { ry: PI / 2 + a, fr: s.fr, wear: .6 }); } beam(12.2, 2.9, PI / 2 - .12); steel(5.5, 3.1, .2); pole(8, 4.8, PI);
  // the post: bags on three sides, open to the road, a net over them
  const px = 5.4, pz = off - 10.5; wall(px - 2.85, pz - 2.3, 0, 'bags57'); wall(px - 2.85, pz + .1, PI / 2, 'bags21'); wall(px + 2.85, pz - 2, -PI / 2, 'bags21');
  const posts = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([x, z]) => { const X = px + x * 3.3, Z = pz - .2 + z * 2.22, y = G(X, Z), s = put(.11, 2.95, .11, X, y, Z, { k: 'wood', c: '#6f573b' }); b.mould('dugout/netpost', X, y, Z, { fr: s.fr, mirror: z > 0 ? x < 0 : x > 0, ry: z > 0 ? PI : 0, wear: .6 }); return s.fr; }), y0 = G(px, pz);
  for (const s of [0, 1]) for (const [part, end, i] of [['netend', -1, 0], ['netmiddle', s * 2 - 1, 0], ['netend', 1, 2]]) { const o = part === 'netend' ? 1.88 * end : 0; net(b, part, px, y0, pz - .2 - o, s * 2 - 1, end, posts[i + s]); }
  real(b, 'wooden_military_crate', px - 1.5, pz - 1.75, .06, { y: G(px - 1.5, pz - 1.75), loot: ['weapon', 'weapon', 'tools'], k: .85 }); real(b, 'wooden_military_crate', px + 1.2, pz - 1.72, -.08, { y: G(px + 1.2, pz - 1.72), loot: ['weapon', 'food', 'junk'], k: .8 });
  for (const [x, z, y] of [[px + 1.1, pz - 1.72, .5], [px - .1, pz - 1.75, .02], [px - 2.2, pz - .6, .02]]) b.put('ammobox_rifle', x, G(x, z) + y, z); b.loot('weapon', px + 2.2, G(px + 2.2, pz - .6) + .03, pz - .6, .7); b.loot('tools', px, G(px, pz - .5) + .03, pz - .5, .6);
};
