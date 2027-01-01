// The robot's shop of a depot (kind 'vend' in mods/cargo.js runs it). Modelled in tools/forge/make/site_depotmach2.py
import * as T from 'three'; import { kit, group, clamp, PI } from '../../lib.js'; import { still } from './belt.js';
import { C, zone, counter, drums, BANK, text, quad, sheetMesh } from '../robots.js';
const at = (o, x, y, z, rx = 0, ry = 0, rz = 0) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; }, S = 'depotmach2/';
export const VEND = { cols: 4, rows: 3, x: i => -1.02 + i * .68, y: j => 1.95 - j * .52, w: .58, h: .42, z: -.14, tray: [-.35, .985, .84], rail: 2.27, arm: .7, run: 2.3 };      // run: seconds from the money to the thing on the counter
// The robot's own shop: open racks behind a counter, nothing in front of the goods, and nobody gets behind it. One rusty arm on a rail fetches what was paid for and lays it on the counter
export function vend(prices) {
  const g = group(), l = [[S + 'shop']], LEAN = -.12;
  prices.forEach((p, i) => { if (p === null) return; const x = VEND.x(i % VEND.cols), y = VEND.y(Math.floor(i / VEND.cols)), d = counter(3, .066); d.set(p); l.push([S + 'tag', x, y - .262, .106, { rx: LEAN }]); g.add(at(drums(d, x, y - .262, .1185), x, y - .2605, .1185, LEAN)); const hit = zone(new T.Mesh(new T.BoxGeometry(VEND.w + .08, VEND.h + .1, .34), new T.MeshBasicMaterial({ visible: false })), 'b' + i); hit.position.set(x, y - .02, -.08); g.add(hit); });
  const bulb = kit().ball(.036, '#ffdc9a', -1.38, 2.03, .5, 1, 8).mesh('glow', false), sign = sheetMesh([quad(text('PAY FIRST\nTHE ARM FETCHES', C.cream, C.red, 384, 128), .66, .22, 0, .54, .992)]);
  // the arm. Hinges in the middle of round joints; the hand always hangs straight down
  const L = VEND.arm, [cart, upper, fore, hand] = ['cart', 'upper', 'fore', 'hand'].map(n => group(still([[S + n]]))), eye = kit().ball(.026, '#ffb347', 0, -.07, .060, 1, 8).mesh('glow', false);
  const claws = [-1, 1].map(sd => { const c = group(still([[S + 'claw', 0, 0, 0, { mirror: sd < 0 }]])); c.position.set(sd * .06, -.13, 0); hand.add(c); return c; }); hand.add(eye); fore.add(hand); upper.add(fore); cart.add(upper); hand.position.y = fore.position.y = -L; cart.position.set(1.05, VEND.rail, .12);
  g.add(still(l), drums(BANK.c, 1.18, 1.124, .963), bulb, sign, cart); g.userData = { cart, upper, fore, hand, claws, eye }; return g;
}
// lays the arm so that its hand is at (x, y, z) in the measures of the shop
export function armTo(u, x, y, z) {
  const L = VEND.arm, dy = VEND.rail - y, dz = z - .12, d = clamp(Math.hypot(dy, dz), .12, L * 1.995), a = Math.atan2(dz, dy), i = Math.acos(d / 2 / L); u.cart.position.x = x; u.upper.rotation.x = -(a + i); u.fore.rotation.x = 2 * i; u.hand.rotation.x = a - i;
}
