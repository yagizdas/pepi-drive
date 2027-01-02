// Small places beside the road, modelled anew: boards and roads. They take the place of the plain ones in buildings.js; how often they come and how much room they need is written there.
// As in wrecks.js the old one says where everything stands, and what is seen comes out of moulds/sidewrecks.json.
import * as T from 'three';
import { C, MODEL, label } from '../buildings.js';
import { again } from '../roadside.js'; import { model } from '../moulds.js'; import { old, put, follow, along, spread } from './wrecks.js'; import { hash, lerp, clamp, PI } from '../../lib.js';

const H2 = PI / 2;
// where the paint has come off a sign: rust shows, most at the edges and along the seams of the sheets. One more sign just before the other, with nothing else on it
const chips = {}, worn = (seed, n, c = '#6a3a22') => chips[seed + c] ||= (g, w, h) => { const r = (i, k) => hash(i, k, seed * 31 + 7), u = Math.min(w, h * 2.4); g.fillStyle = c;
  for (let i = 0; i < n; i++) { const at = r(i, 0), edge = i % 3, x = edge === 0 ? at * w : edge === 1 ? (r(i, 1) < .5 ? 0 : w) : (Math.floor(at * 6) + .5) / 6 * w + (r(i, 2) - .5) * w * .03, y = edge === 0 ? (r(i, 1) < .6 ? h : 0) : r(i, 3) * h, s = u * (.005 + .019 * r(i, 4) ** 4); g.beginPath(); for (let k = 0; k < 9; k++) { const a = k / 9 * 2 * PI, q = s * (.45 + .9 * r(i, 10 + k)); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q * .8); } g.fill(); if (r(i, 5) < .3) g.fillRect(x - s * .12, y, Math.max(1, s * .2), s * (2 + 5 * r(i, 6))); } };
const words = (b, t, w, h, y, z, o, seed, n = 40) => { b.sign(t, w, h, 0, y, z, o); b.sign(worn(seed, n), w, h, 0, y, z + .012, { bg: null }); };
// a big board on two legs in the group of its place: k what it is called in the moulds, y its lower edge
const big = (b, all, k, w, h, y, steel, o = {}) => {
  const low = (x, z) => { const p = b.spot(x, 0, z).p; return b.ctx.ground(p[0], p[2]) - p[1]; }, X = w * .32;
  for (const [i, s] of [[0, -1], [1, 1]]) { put(b, 'leg_' + k, s * X, 0, -.25, all[i].fr, { wear: { steel: .6, wood: .6 } }); put(b, 'pier', s * X, low(s * X, -.25) - (k === 'fork' ? .1 : 0), -.25, all[i].fr); along(b, steel ? 'brace_steel' : 'brace', [s * X, y + h * .5, -.40], [s * X, low(s * X, -2.3) - .2, -2.3], all[i].fr); b.far(.24, y + .2, .24, '#6b5f54', s * X, 0, -.25); }
  put(b, 'face_' + (o.face || k), 0, y, 0, all[2].fr, { s: o.s, wear: { wood: .6, sheet: .55 } }); b.far(w, h, .1, o.far || '#8f8672', 0, y, 0);
};
const lampAt = (b, i, x, y, z, fr, c) => { put(b, 'lamp_arm', x, y, z, fr, { tint: { shade: c } }); b.lamps[i].p = b.spot(x, y - .25, z + .9).p; };

again('billboard', b => {
  const { all, got: [[t, o]] } = old(b, 'billboard'), none = t.startsWith('YOUR AD'); b.group(0, 0, 0, b.ctx.flow * -.45, () => {
    big(b, all, 'billboard', 9, 4, 3.2, 1, { face: none && 'worn', far: none ? '#a89c84' : o.bg }); if (!none) words(b, t, 8.84, 3.84, 3.28, .04, { ...o, border: true }, 3, 80);
    put(b, 'walk', 0, 3.12, .08, all[3].fr, { wear: { wood: .7, steel: .6 } }); for (const s of [-2.88, 2.88]) put(b, 'console', s, 3.10, -.12, all[3].fr, { s: [1, 1, 1.1], wear: { steel: .6 } }); b.far(9, .1, 1.1, C.wood, 0, 3.02, .62);
    put(b, 'rungs', 3.4, 0, 1.25, all[4].fr, { wear: { steel: .45 } }); [-3, 3].forEach((x, i) => lampAt(b, i, x, 3.1, 1.18, all[3].fr, C.teal)); });
});

again('nothing', b => {
  const { all } = old(b, 'nothing'), f = b.ctx.flow; b.group(0, b.ctx.ground(0, 0), 0, f * -.7, () => { big(b, all, 'next', 7.4, 3.2, 1.5, 1, { far: '#1f1c1a' }); words(b, `NEXT SERVICES\n${b.ctx.next} KM`, 7.24, 3.04, 1.58, .04, { bg: '#1f1c1a', fg: '#ffb347', border: true }, 5, 60); [-2.6, 2.6].forEach((x, i) => lampAt(b, i, x, 1.57, .12, all[2].fr, '#3f4a46')); });
  for (let i = 0; i < 13; i++) follow(b, f * (6 + i * 3.1), 7.2, () => put(b, i === 4 || i === 9 ? 'marker_broken' : 'marker', 0, i === 4 || i === 9 ? -.05 : -.27, 0, all[3 + i].fr, { ry: -f * H2 + (hash(i, 3, 4) - .5) * .5, rz: (hash(i, 1, 4) - .5) * .14, rx: (hash(i, 2, 4) - .5) * .12, wear: { wood: .5, tile: .1 } }));
  follow(b, f * 60, 7.6, () => b.group(0, 0, 0, -f * H2, () => { put(b, 'handsign', 0, 0, 0, all[16].fr, { wear: { wood: .55 } }); b.sign('NO SERVICES\nAHEAD', 1.76, .58, 0, 1.11, .05, { font: 'hand', bg: null, fg: C.dark }); }));
});

again('ended', b => {
  const { all } = old(b, 'ended'); b.group(0, b.ctx.ground(0, 0), 0, b.ctx.flow * -.9, () => { big(b, all, 'ended', 3.6, 1.3, 1.3, 0, { far: '#1f1c1a' }); words(b, 'SERVICES', 3.44, 1.14, 1.38, .04, { bg: '#1f1c1a', fg: '#ffb347' }, 9, 46); });
  const s = all[3]; put(b, 'cabinet', s.x, s.y, s.z, s.fr);
});

again('signs', b => {
  const { all } = old(b, 'signs'), f = b.ctx.flow; ['SLOW DOWN', '50', '30', 'CHECKPOINT', 'STOP'].forEach((t, i) => follow(b, (i - 2) * 34 * f, 7.4, () => b.group(0, 0, 0, -f * H2, () => { put(b, 'roadsign', 0, 0, 0, all[i].fr, { tint: { plate: '#2e5d73', rim: '#cfc9b8' }, wear: { sheet: .4 } }); words(b, t, 1.88, .78, 1.41, .035, { bg: '#2e5d73', fg: C.white }, 11, 30); b.far(1.9, .8, .05, '#2e5d73', 0, 1.4, .05); })));
  const [top, ...legs] = all.slice(5); put(b, 'desktop', top.x, legs[0].y, top.z, top.fr, { ry: top.ry }); for (const s of legs) put(b, 'deskleg', s.x, s.y, s.z, s.fr, { ry: s.ry });
});

const arrow = (c, w, h) => { c.fillStyle = '#2e5d73'; c.fillRect(0, 0, w, h); c.strokeStyle = c.fillStyle = C.white; c.lineWidth = h * .07; c.beginPath(); c.moveTo(w / 2, h * .9); c.lineTo(w / 2, h * .6); c.lineTo(w * .25, h * .3); c.moveTo(w / 2, h * .6); c.lineTo(w * .75, h * .3); c.stroke(); for (const [x, s] of [[.25, -1], [.75, 1]]) { c.beginPath(); c.moveTo(w * x + s * w * .08, h * .14); c.lineTo(w * x - s * w * .06, h * .24); c.lineTo(w * x + s * w * .06, h * .4); c.fill(); } };
// a road that somebody finished with a brush: paint on the sand up to a picture of the rest of it
again('fork', b => {
  const view = { f: 0 }, sign = b.sign; b.sign = (t, w, ...a) => { if (w > 5) view.f = t; return sign(t, w, ...a); }; const { all } = old(b, 'fork'); b.sign = sign; const f = b.ctx.flow, g = (x, z) => b.ctx.ground(x, z), edge = x => b.ctx.road(x) - 3.75;
  const P = t => t < .8 ? (q => [lerp(-22, 2.6, q), lerp(b.ctx.road(-22) - 3.2, -.4, q * q * (3 - 2 * q) * (.55 + .45 * q))])(t / .8) : [lerp(2.6, 6.2, (t - .8) / .2), lerp(-.4, -1.68, (t - .8) / .2)], across = (t, o) => { const [x0, z0] = P(Math.max(0, t - .02)), [x1, z1] = P(Math.min(1, t + .02)), [x, z] = P(t), L = Math.hypot(x1 - x0, z1 - z0); return [x - (z1 - z0) / L * o, z + (x1 - x0) / L * o]; };
  const W = 2.7, strip = (o, w, c, h, t0, t1, n) => spread(b, n, 1, (i, j) => { const t = lerp(t0, t1, i / n), [x, z] = across(t, o + (j - .5) * w); return [x, Math.min(z, edge(x)), z > edge(x) + .1 ? 0 : .58]; }, c, h);
  spread(b, 40, 8, (i, j) => { const t = i / 40, [x, z] = across(t, lerp(-W, W, j / 8)), e = edge(x); return [x, Math.min(z, e), (j % 8 ? 1 : .2) * clamp(t * 12 + .3) * (t > .97 ? .8 : 1)]; }, C.asphalt, .03);
  for (const s of [-1, 1]) strip(s * 2.35, .13, C.cream, .04, .12, .99, 36); for (let i = 1; i < 14; i++) strip(0, .15, C.cream, .04, i / 14, i / 14 + .034, 2);
  b.group(6.4, g(6.4, -2), -1.8, -H2 + .32, () => { big(b, all, 'fork', 10, 5, .02, 0, { s: [10 / 9.6, 5 / 4.8, 1], far: '#8fa7a4' }); words(b, view.f, 9.84, 4.84, .10, .04, {}, 13, 90); });
  Object.assign(b.cars[0], b.spot(2.6, 0, -.55, { ry: H2 + .24 }));
  const X = -7, Z = b.ctx.road(X) - 6.6, s = b.solids[all[3].fr]; b.group(X, g(X, Z), Z, -H2 * f, () => { Object.assign(s, b.spot(0, 1.2, 0)); put(b, 'forksign', 0, 0, 0, all[3].fr, { tint: { plate: '#2e5d73', rim: '#cfc9b8' }, wear: { sheet: .4 } }); words(b, arrow, 1.48, 1.28, 1.51, .035, {}, 15, 30); });
});

again('flash', b => {
  const { all } = old(b, 'flash'), f = b.ctx.flow; follow(b, -46 * f, 7.4, () => b.group(0, 0, 0, -f * H2, () => { put(b, 'camsign', 0, 0, 0, all[0].fr, { tint: { plate: C.mustard, rim: '#4b4744' }, wear: { sheet: .4 } }); words(b, 'CAMERA', 1.08, .68, 1.36, .035, { bg: C.mustard }, 17, 26); }));
});
// the camera itself. f is what lights up when somebody was too fast (mods/places.js)
const WHITE = new T.MeshBasicMaterial({ color: '#fff', toneMapped: false });
MODEL.flash = s => { const g = new T.Group(), h = model('sidewrecks/cam_head', { wear: .3 }), f = new T.Mesh(new T.PlaneGeometry(.3, .2), WHITE), l = label('TODAY\'S FASTEST:', .8, .12, {}); h.position.y = 1.99; h.rotation.y = -(s.flow || 1) * H2; f.position.set(0, .435, .234); h.add(f); l.position.set(0, 1.5, .145); g.add(model('sidewrecks/cam_post', { wear: .4 }), h, l); g.userData.f = f; return g; };
