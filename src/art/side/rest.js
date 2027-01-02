// Small places beside the road, modelled anew: where somebody sat, ate, slept or played. They take the place of the plain ones in buildings.js; how often they come and how much room they need is written there.
// The old one still says where everything stands and throws its dice (saved trips count on that): bare() runs it and keeps all but its looks. What is seen is drawn here, out of moulds/siderest.json.
import * as T from 'three';
import { C, EVENTS, PROP, alpha } from '../buildings.js';
import { again } from '../roadside.js'; import { model } from '../moulds.js'; import { dye, hash, PI, TAU } from '../../lib.js';

const OLD = Object.fromEntries(['picnic', 'lounge', 'piano', 'camp', 'court', 'bigchair'].map(k => [k, EVENTS[k].build])), S = 'siderest/';
// gives back what the old one picked. The big boxes stay: they are what one sees from far away
function bare(b, k) { const pick = b.pick, got = []; b.pick = l => { const v = pick(l); got.push(v); return v; }; OLD[k](b); b.pick = pick; for (const m in b.kits) delete b.kits[m]; b.signs.length = b.bands.length = 0; return got; }
const at = (b, d, x, y, z, o = {}) => Object.assign(d, b.spot(x, y, z, o)), block = (b, i, w, h, d, x, y, z) => { const s = b.solids[i]; Object.assign(s, { w, h, d, p: b.spot(x, y + h / 2, z).p }); return s; };
// furniture somewhere else, with what is in it
const haul = (b, i, x, y, z, o = {}) => { const d = b.furn[i], m = (e, s = new T.Vector3(1, 1, 1)) => new T.Matrix4().compose(new T.Vector3(...e.p), new T.Quaternion(...e.q), s), M = m(d).invert(); at(b, d, x, y, z, o); M.premultiply(m(d)); for (const s of b.zones) if (s.inside === i + 1) s.p = new T.Vector3(...s.p).applyMatrix4(M).toArray(); };
// a piece where the solid stands, which leaves with it. up: where its foot is, over the foot of the solid
const on = (b, i, part, up = 0, o = {}) => { const s = b.solids[i], v = new T.Vector3(0, up - s.h / 2, 0).applyQuaternion(new T.Quaternion(...s.q)), e = new T.Euler().setFromQuaternion(new T.Quaternion(...s.q), 'YXZ'); return b.mould(S + part, s.p[0] + v.x, s.p[1] + v.y, s.p[2] + v.z, { rx: e.x, ry: e.y, rz: e.z, fr: i, wear: .4, ...o }); };

// presents nobody has opened
const GIFT = [[.44, .30, .36, 2.4], [.28, .34, .28, 1.6], [.26, .13, .20, .6]], PAPER = [[C.teal, C.cream], [C.mustard, C.red], [C.red, C.cream]];
GIFT.forEach(([w, h, d, mass], i) => { PROP['present' + i] = { mass, shape: [{ w, h, d, at: [0, h / 2, 0], friction: .8 }], model: () => model(S + 'gift' + i, { wear: .25, tint: { paper: PAPER[i][0], ribbon: PAPER[i][1] } }) }; });

again('picnic', b => {
  bare(b, 'picnic'); const h = .76, y = .03; b.solid(6.4, .08, 3.6, 0, y - .08, 0, { c: '#a8483a', bare: 1 }); b.solid(.2, .14, .2, 0, h, 0, { c: '#a9cfc0' }); block(b, 3, 4.4, .056, 1.1, 0, h - .05, 0);      // the cloth is 6 mm thick
  // they got up all at once: one chair lies on its back, the others stand as they were left
  [[-1.68, -.95, .06], [-1.5, 1.14, PI - .5], [-.58, -.93, -.05], [-.53, .95, PI + .06], [.5, -1.06, .3], [.55, .93, PI - .04], [2.62, -1.0, -.6, 1], [1.72, 1.08, PI + .34]].forEach(([x, z, ry, fell], i) => { const d = b.furn[i]; at(b, d, x, fell ? y + .215 : y, z, { ry, rx: fell ? -PI / 2 : 0 }); d.a[3].c = [C.wood, C.teal, C.cream, C.wood, C.mustard, C.cream, C.red, C.wood][i]; });
  [[1.1, h, 0], [-1.1, h, 0], [2.04, h, 0], [-2.78, y, .2]].forEach(([x, Y, z], i) => { b.zones[i].p = b.spot(x, Y + .06, z).p; });      // what lies about, where no plate is
  b.mould(S + 'picnicrug', 0, 0, 0, { wear: .5 }); b.mould(S + 'cloth', 0, h, 0, { fr: 3, wear: .3 }); for (let i = 4; i < 8; i++) on(b, i, 'tableleg');
  const col = [C.teal, C.mustard, C.pink, C.red]; for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const x = -1.65 + i * 1.1, n = i * 2 + (s > 0); b.group(x, h + .006, s * .36, s > 0 ? 0 : PI, () => { b.mould(S + 'setting', 0, 0, 0, { fr: 3, wear: .2, tint: { cup: col[n % 4] } }); if (n % 3 !== 1) b.mould(S + 'partyhat', 0, 0, 0, { fr: 3, wear: .1, ry: n, tint: { hat: col[(n + 2) % 4] } }); }); }
  b.mould(S + 'cakestand', 0, h + .006, 0, { fr: 3, wear: .1 }); b.put('birthdaycake', 0, h + .15, 0);
  for (const s of [-1, 1]) { const i = s < 0 ? 8 : 9; b.mould(S + 'candypole', s * 3.4, 0, -2, { fr: i, wear: .4 }); b.mould(S + 'bunting', 0, 1.96, -2, { fr: i, mirror: s < 0, wear: .3 }); b.mould(S + 'balloons', s * 3.4, 2.46, -2, { fr: i, wear: .1, mirror: s < 0, tint: s < 0 ? { a: C.red, b: C.mustard, c: C.teal } : { a: C.pink, b: C.teal, c: C.red } }); }
  on(b, 0, 'plinth', .05); for (const i of [1, 2]) on(b, i, 'cheek', -.04, { ry: .5 + (i === 1 ? PI : 0) });
  b.prop('present0', 2.72, y + .01, .42, { ry: .25 }); b.prop('present1', 2.66, y + .01, -.12, { ry: -.3 }); b.prop('present2', 3.0, y + .01, .06, { ry: .5 });
});

again('lounge', b => {
  bare(b, 'lounge'); const y = .04; b.solid(3.6, .08, 3.25, 0, y - .08, -.225, { c: '#8e2f28', bare: 1 }); block(b, 0, .82, .75, .5, 0, y, 1.14);      // the television stands on its own feet now, the table is between it and the sofa
  at(b, b.furn[0], 0, y, .06); b.mould(S + 'carpet', 0, 0, -.225, { wear: .5 }); b.mould(S + 'console', 0, y, 1.14, { ry: PI, fr: 0, wear: .3 }); b.mould(S + 'flex', 0, 0, 0, { fr: 0 });
  b.mould(S + 'streetlamp', 2, 0, -1.5, { fr: 1, wear: .5 }); b.put('floorlamp', -1.36, y, -1.4); b.put('cactuspot', .3, y + .5, .06);
});

again('piano', b => {
  bare(b, 'piano'); const y = .14, up = y - .05; b.solid(4, .3, 3, 0, y - .3, 0, { c: '#6b4a34', bare: 1 }); for (const d of [b.things[0], b.seats[0], b.lamps[0]]) d.p[1] += up;
  b.mould(S + 'stage', 0, 0, 0, { wear: .6, grain: 0 }); b.mould(S + 'candles', 1.6, y, .5, { ry: -.4 }); at(b, b.lamps[0], 1.6, y + .385, .5); on(b, 0, 'billboard', .3, { wear: .5 }); b.sign('CONCERT\nTONIGHT', 1.6, .5, -3, .9, -.6 + .038, { font: 'script', bg: null, fg: '#3a2a22' });
});

again('camp', b => {
  const [c] = bare(b, 'camp'), t = { tint: { canvas: c }, wear: .5 };
  b.group(-1.6, 0, -1.3, .25, () => b.group(0, 0, 0, 0, () => { const k = { s: [1, 1.03, .806] }, p = (n, o) => b.mould('dugout/' + n, 0, 0, 0, { ...k, ...o }); p('tentleft', { ...t, fr: 0 }); p('tentright', { ...t, fr: 1 }); for (const s of [0, 1]) { p('tentflap', { ...t, mirror: !!s, fr: s }); p('tentrope', { fr: 2 + (s ? 0 : 1), ry: s * PI }); } p('tentpoles', { fr: 3, wear: .5 }); p('tentback', { ...t, fr: 2 }); p('groundsheet', { wear: .6 }); b.furnish.real('mattress', .05, -.15, 0, { y: .03 }); b.prop('pillow', .05, .32, -.85, { ry: .1 }); }));
  b.lamps[0].p[1] += .25; b.mould(S + 'firepit', 1.5, 0, .5, { fr: 4, wear: .4 }); on(b, 5, 'logseat', 0, { wear: .6 });
  haul(b, 0, .4, .02, -1.12, { ry: .35 }); haul(b, 2, -3.1, .02, .55, { ry: 1.1 }); haul(b, 3, 3.4, .11, -.9, { rx: -PI / 2 });      // crate and suitcase stood in the tent
});

/* paint on the ground: flat pieces, worn away here and there. f(x, z): how much of it is left */
const paint = (b, g, c, f, y) => b.raw(alpha(dye(g, c), f), 0, y, 0, { m: 'pave' }), flat = (w, d, x, z) => new T.PlaneGeometry(w, d, Math.max(1, Math.round(w / .8)), Math.max(1, Math.round(d / .8))).rotateX(-PI / 2).translate(x, 0, z), arc = (r, w, x, z, a0, l, n) => new T.RingGeometry(r - w / 2, r + w / 2, n, 1, a0, l).rotateX(-PI / 2).translate(x, 0, z);
again('court', b => {
  const [k0, floor] = bare(b, 'court'), key = { '#7a3322': '#70170b', '#28544f': '#0c433f', '#7d5a1c': '#8a4a06' }[k0], W = 15, D = 8.6, X = W / 2 - .7, white = '#f4ecd8', g = b.seed | 0, w = W / 6, d = D / 4, left = (lo, n) => (x, z) => { const v = hash(Math.round(x * 50) + n, Math.round(z * 50), g); return v < .22 ? lo : .62 + .38 * v; };
  const shade = k => new T.Color(floor).multiplyScalar(k); b.box(W - .04, .2, D - .04, '#4b443b', 0, -.19, 0, { surf: 'concrete' }); for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) { const v = hash(i, j, g), n = v > .84 ? 2 : v > .62 ? 1 : 0; b.mould(S + 'slab' + n, (i - 2.5) * w, .058 - .012 * hash(i, j, g + 5), (j - 1.5) * d, { wear: .5, ry: hash(i, j, g + 9) > .5 ? PI : 0, tint: { floor: shade(.9 + .18 * hash(j, i, g + 2)) } }); }
  const y = .062, l = (ww, dd, x, z, n = 0) => paint(b, flat(ww, dd, x, z), white, left(.1, n), y); for (const s of [-1, 1]) { const x = s * (X - 2.1); paint(b, flat(4.2, 2.76, x, 0), key, left(.35, 7), y - .002); for (const e of [-1, 1]) l(4.3, .07, x, e * 1.42, e); l(.07, 2.84, s * (X - 4.25), 0, 3); paint(b, arc(1.36, .07, s * (X - 4.25), 0, s > 0 ? PI / 2 : -PI / 2, PI, 14), white, left(.1, 4), y); l(.07, D - .57, s * (W / 2 - .22), 0, 5); }
  l(.07, D - .57, 0, 0, 6); for (const s of [-1, 1]) l(W - .44, .07, 0, s * (D / 2 - .25), 8); paint(b, arc(1.1, .07, 0, 0, 0, TAU, 22), white, left(.1, 9), y);
  // the fence. Its last post leans a little
  const posts = [], nets = [], masts = []; b.solids.forEach((s, i) => { if (!i) return; (s.w === .07 ? posts : s.w === 2.5 ? nets : s.w === .13 ? masts : []).push(i); }); const bent = nets.some(i => Math.abs(b.solids[i].p[0] - 3.75) < .1) ? -1 : 1, tilt = (s, k) => s.q = new T.Quaternion().setFromEuler(new T.Euler(k, 0, 0)).toArray();
  for (const i of posts) { const s = b.solids[i]; if (Math.abs(s.q[0]) > .01) tilt(s, -.05); on(b, i, 'fencepost', .4, { wear: .6 }); } for (const i of nets) on(b, i, 'netting', 0, { wear: .5 });
  for (const i of masts) { const s = b.solids[i], lit = Math.sign(s.p[0]) === bent, y = s.p[1] - s.h / 2 + .3; on(b, i, 'mast', .3, { wear: .5 }); if (lit) { b.mould(S + 'floodlit', s.p[0], y + 5.1, s.p[2] - .22, { ry: PI, rx: .6, fr: i }); b.lamps[0].p = [s.p[0], y + 4.8, s.p[2] - 1.1]; } else b.mould(S + 'flooddead', s.p[0] - .1, y + 4.86, s.p[2] - .2, { ry: PI - .3, rx: 1.25, rz: .35, fr: i }); }
  on(b, b.solids.length - 1, 'oildrum', 0, { wear: .75, tint: { drum: '#8d4a30' } });
});

again('bigchair', b => {
  bare(b, 'bigchair'); b.solids[11].cut = true; /* a board with words stood here: it keeps its number, nothing else */ const o = { wear: .5, tint: { paint: '#b0603a' } }, s4 = b.solids[6];
  for (const i of [0, 3]) on(b, i, 'frontleg', .2, o); for (const i of [1, 4]) on(b, i, 'backleg', .2, o); for (const i of [2, 5]) { const s = b.solids[i]; b.mould(S + 'rung', s.p[0], s.p[1], s.p[2], { ...o, rx: PI / 2, fr: i }); }
  b.mould(S + 'seat', 0, 4.4, 0, { ...o, fr: 6 }); for (const i of [7, 8]) on(b, i, 'slat0', 0, o); on(b, 9, 'slat1', .05, o); b.mould(S + 'steps', 1, 0, 2.66, { fr: 10, wear: .6 });
});
