// The old show ring: a row of cars somebody drove over, a ramp of earth at both ends of it, a small stand, a string of lamps, and the truck that did it still standing at the start of its run. First the skeleton: solids, dice, loot, lamps, in an order that saved trips count by (add at the end only). Then draw(): how it looks (tools/forge/make/site_crushring.py), no solids and no dice in there.
import * as T from 'three'; import { PI, hash, clamp, smooth } from '../lib.js'; import { alpha } from './buildings.js'; import { bones } from './bones.js'; import { real } from './homes.js'; import { cast } from './moulds.js';
const H2 = PI / 2, Z0 = -2.5, TILT = .1355, PAINT = ['#4d7f76', '#b8642c', '#41597f', '#b39a55', '#8f3426'], ROW = ['saloon', 'pickup', 'estate', 'saloon', 'estate'];
const POLES = [[-14, 6.5], [-5, 10.6], [5, 10.6], [14, 6.5]];
export const crushring = (b, flatcar) => {
  const Gd = (x, z) => b.ctx.ground(x, z), { put, quiet } = bones(b), P = { Gd }; b.near = true;
  P.cars = PAINT.map((c, i) => quiet(() => flatcar(b, -3.9 + i * 1.95, Z0 + b.jit(.25), b.jit(.07) * .35 + (i % 2 ? PI : 0), c))[0]);
  P.ramps = [-1, 1].map(s => { let q; b.group(s * 5.0, Gd(s * 7, Z0), Z0, s * H2, () => { for (let i = 0; i < 12; i++) b.r(); q = put(4.4, .5, 4.72, 0, -.172, 2.33, { k: 'sand', c: '#75603f', rx: TILT }); }); return q; });      // its upper side is the earth one sees
  b.car(-13.2, Z0, H2, .35, { body: 'gulper', whole: 1 });
  // where people sat
  b.group(1, Gd(1, -13), -13, 0, () => { P.seats = []; for (let i = 0; i < 4; i++) { b.r(); P.seats.push(put(11.4, .05, .34, 0, .42 + i * .40, -i * .72, { k: 'wood', c: '#8d6d48' })); b.r(); } b.loot('food', -3.1, .50, 0, .7); b.loot('clothes', 2.2, .90, -.72, .6); b.loot('junk', 4.2, .50, 0, .7); });
  // posts, and which of the lamps between them have burnt out
  P.posts = POLES.map(([x, z]) => put(.14, 4.4, .14, x, Gd(x, z), z, { k: 'wood', c: '#6b5237', rz: b.jit(.02) })); P.out = Array.from({ length: 24 }, () => b.r() < .12);
  b.lamp(0, 3.6, 9.6, { mode: 'dusk', color: '#ffc98a', power: 26, far: 17 }); b.lamp(1, 3.0, -12.5, { mode: 'dusk', color: '#ffc98a', power: 16, far: 11, bulb: .06 });
  // the way in, and where one paid
  P.gate = [-1, 1].map(s => put(.18, 4.9, .18, s * 3.1, Gd(s * 3.1, 13.4), 13.4, { k: 'wood', c: '#6b5237' }));
  b.group(5.1, Gd(5.1, 12.2), 12.2, 0, () => { P.box = put(1.5, 1.0, 1.1, 0, 0, 0, { k: 'wood', c: '#c8702c' }); P.lid = put(1.9, .06, 1.6, 0, 2.2, 0, { k: 'deck', c: '#3f7a74', rx: .08 }); b.loot('coins', -.3, 1.08, .1, .8); });
  for (const [x, z] of [[-15.5, 2.2], [-16.2, 2.7], [-15.3, 3.1]]) real(b, 'Barrel_01', x, z, b.r() * 6, { y: Gd(x, z) }); for (const [x, z] of [[-14.2, 2.4], [-13.7, 2.9], [-14.6, 3.2]]) b.put('fuelCan', x, Gd(x, z) + .3, z); real(b, 'wooden_military_crate', -16.6, .9, .2, { y: Gd(-16.6, .9), loot: ['tools', 'parts', 'tools'], k: .8 }); b.loot('parts', -11.6, Gd(-11.6, 2.6), 2.6, .8); b.loot('junk', 8.8, Gd(8.8, 2.2), 2.2, .8);
  // new solids, here at the end: the four frames under the seats, the four posts of the pay box
  b.group(1, Gd(1, -13), -13, 0, () => { P.frames = [-5.4, -1.8, 1.8, 5.4].map(x => put(.06, .2, 3.1, x, .66, -1.25, { k: 'steel', c: '#4f6460', rx: .507 })); });
  b.group(5.1, Gd(5.1, 12.2), 12.2, 0, () => { P.props = [[-.69, -.48], [.69, -.48], [-.69, .48], [.69, .48]].map(([x, z]) => ({ ...put(.07, 2.2 - z * .08, .07, x, 0, z, { k: 'post', c: '#6b5237' }), at: [x, z] })); });
  draw(b, P);
};

function draw(b, P) {
  const { Gd } = P, rnd = (i, j = 0) => hash(i, j, 77), IRON = '#57706b', POLE = '#7a6045', TINT = { iron: IRON, pole: POLE, board: '#a48a66', rim: '#c8702c', boards: '#c0713a', roof: '#4b7f79' }, WEAR = { steel: .5, sheet: .5, bare: .5, wood: .6, concrete: .6, plastic: .5, plain: .4 };
  const put = (n, fr, x, y, z, o = {}) => b.mould('crushring/' + n, x, y, z, { ...o, tint: { ...TINT, ...o.tint }, wear: { ...WEAR, ...o.wear }, fr });
  P.cars.forEach((s, i) => put(ROW[i], s.fr, s.x, Gd(s.x, s.z), s.z, { ry: s.ry, tint: { paint: PAINT[i] }, wear: { steel: .58 } }));
  // the ramps, and the run of the truck before and behind them: the earth of this place, driven hard, thin at its edges
  const soil = new T.Color(b.ctx.sand).multiply(new T.Color().setRGB(1.06, .80, .50)), lay = (g, x, z, ry, f, fr) => { for (const k of ['aM', 'aG', 'uv']) g.deleteAttribute(k); b.raw(alpha(g, f), x, 0, z, { m: 'sand', ry, fr }); }, out = (v, a, c) => 1 - smooth(a, c, Math.abs(v));
  P.ramps.forEach((s, i) => { const e = i * 2 - 1, g = cast('crushring/ramp', { tint: { earth: soil.clone().multiplyScalar(.95) } }).fab, p = g.attributes.position; for (let j = 0; j < p.count; j++) { const X = p.getX(j), Z = p.getZ(j), k = Math.max(smooth(1.7, 2.9, Math.abs(X)), smooth(3.4, 4.9, Z)); p.setY(j, p.getY(j) + Gd(e * 7, Z0) * (1 - k) + Gd(e * (5 + Z), Z0 - e * X) * k); } g.computeVertexNormals(); g.name = 'crushring/ramp'; lay(g, e * 5, Z0, e * H2, (x, z) => out(x, 2.75, 3.45) * out(Math.max(0, z), 4.9, 5.85), s.fr); });
  for (const e of [-1, 1]) { const g = new T.PlaneGeometry(6, 6.8, 10, 9).rotateX(-H2), p = g.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { p.setY(i, Gd(e * 12.6 + p.getX(i), Z0 + p.getZ(i)) + .035); soil.clone().multiplyScalar(.72).toArray(c, i * 3); } g.computeVertexNormals(); g.setAttribute('color', new T.BufferAttribute(c, 3)); lay(g, e * 12.6, Z0, 0, (x, z) => out(x, 1.8, 3.3) * (.25 + .75 * clamp(1.4 - Math.abs(Math.abs(z) - 1.2) * 1.5)) * out(z, 1.7, 2.9) * .85, -1); }
  // the stand
  b.group(1, Gd(1, -13), -13, 0, () => {
    P.seats.forEach((s, i) => { for (const e of [-1, 1]) { put('seat', s.fr, e * 2.85, .423 + i * .40, -i * .72, { mirror: e < 0 }); put('foot', s.fr, e * 2.85, .202 + i * .40, -.38 - i * .72, { mirror: e > 0 }); } });
    P.frames.forEach((s, i) => { put('frame', s.fr, -5.4 + i * 3.6, 0, 0); put('backpost', s.fr, -5.4 + i * 3.6, 0, -2.46); if (i < 3) put('handrail', s.fr, -3.6 + i * 3.6, 0, -2.46); });
  });
  for (let i = 0; i < 15; i++) { if (i === 7) continue; const a = -.95 + i * 1.9 / 14, x = Math.sin(a) * 17, z = -3 + Math.cos(a) * 13; put('tyre', -1, x, Gd(x, z) - .03 - .05 * rnd(i), z, { ry: a + .2 * (rnd(i, 1) - .5), rz: .1 * (rnd(i, 2) - .5), tint: { tyre: i % 2 ? '#c9c0ab' : '#2b2825' } }); }
  // lamps on a string: each half of it leaves with its own post
  P.posts.forEach((s, i) => put('post', s.fr, s.x, s.y, s.z, { ry: [0, .4, -.4, 0][i] }));
  const hang = POLES.map(([x, z]) => [x, Gd(x, z) + 4.3, z]); for (let i = 0; i < 3; i++) {
    const [p, q] = [hang[i], hang[i + 1]], at = t => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - 2.8 * t * (1 - t), p[2] + (q[2] - p[2]) * t]; for (const h of [0, 1]) b.pipe(Array.from({ length: 5 }, (_, k) => at((h + k / 4) / 2)), .009, '#1f1d1b', { surf: 'plain', seg: 7, fr: P.posts[i + h].fr });
    for (let k = 0; k < 8; k++) put(P.out[i * 8 + k] ? 'bulbout' : 'bulb', P.posts[i + (k > 3)].fr, ...at((k + .5) / 8), { tint: { glow: ['#ffce73', '#ff8a5c'][k % 2] } }); }
  // the gate with the name of the place
  const [l, r] = P.gate, top = (l.y + r.y) / 2; put('gatepost', l.fr, l.x, l.y, l.z); put('gatepost', r.fr, r.x, r.y, r.z, { mirror: true }); put('beam', l.fr, 0, top + 3.62, 13.4 - .02, {}); put('board', l.fr, 0, top + 3.75, 13.515);
  b.sign(name, 6.6, .95, 0, top + 3.75, 13.505, { lit: true }); b.signs.at(-1).fr = l.fr;
  for (const s of P.props) put('boxpost', s.fr, s.x, P.box.y, s.z, { s: [1, (2.195 - s.at[1] * .08) / 2.2, 1] }); put('paybox', P.box.fr, P.box.x, P.box.y, P.box.z); put('payroof', P.lid.fr, P.box.x, P.box.y + 2.2, P.box.z, { rx: .08 });
}
// painted by hand: cream letters with a shade of orange
const name = (g, w, h) => {
  g.fillStyle = '#24736e'; g.fillRect(0, 0, w, h); g.strokeStyle = '#e9dcbc'; g.lineWidth = h * .035; g.strokeRect(h * .09, h * .09, w - h * .18, h * .82); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 ${h * .74}px "Arial Narrow",Impact,sans-serif`; const k = Math.min(1, w * .88 / g.measureText('CAR CRUSHING').width); g.save(); g.translate(w / 2, h * .54); g.scale(k, 1);
  for (const [c, d] of [['#d9742c', .035], ['#f0e4c6', 0]]) { g.fillStyle = c; g.fillText('CAR CRUSHING', d * h / k, d * h); } g.restore();
  for (let i = 0; i < 46; i++) { g.fillStyle = i % 3 ? 'rgba(92,66,40,.20)' : 'rgba(70,44,28,.45)'; const x = hash(i, 3, 5) * w, y = hash(i, 4, 5) * h, s = h * (.01 + .03 * hash(i, 5, 5)); g.fillRect(x, y, i % 3 ? s * .5 : s * 1.3, i % 3 ? h * .3 * hash(i, 6, 5) : s); }
};
