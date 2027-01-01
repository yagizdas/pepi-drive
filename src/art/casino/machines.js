// What works in and before the casino: the blackjack table with its dealer (modelled in tools/forge/make/site_casinomach.py). How it moves: mods/blackjack.js.
// No faces, as with all robots here: a machine shows its mood with the needle of a gauge and with the part it works with.
import * as T from 'three'; import { kit, group, clamp, PI } from '../../lib.js'; import { gauge, zone, shade } from '../robots.js'; import * as BAND from '../depot/belt.js'; import { deck, felt } from './cards.js';
const S = 'casinomach/', WEAR = { wood: .2, bare: .14, steel: .28, plastic: .3 }, still = l => BAND.still(l.map(([n, x = 0, y = 0, z = 0, o]) => [n, x, y, z, { wear: WEAR, ...o }])), at = (o, x, y, z, rx = 0, ry = 0, rz = 0) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; };
/* ---------- an arm of two parts. Both point along +z from their joint; the hand sits at the end of the second ---------- */
export const ARM = [.40, .42];
export function arm(upper, lower) { const g = new T.Group(), f = group(lower); f.position.z = ARM[0]; g.add(upper, f); g.rotation.order = 'YXZ'; g.userData.f = f; return g; }
// the hand goes to x, y, z (in the frame the arm hangs in), the elbow stays above
export function reach(a, x, y, z) {
  const dx = x - a.position.x, dy = y - a.position.y, dz = z - a.position.z, [A, B] = ARM, far = Math.hypot(dx, dy, dz) || .01, L = clamp(far, .1, A + B - .004);
  const s = Math.acos(clamp((A * A + L * L - B * B) / (2 * A * L), -1, 1)), e = Math.acos(clamp((A * A + B * B - L * L) / (2 * A * B), -1, 1)); a.rotation.set(-Math.asin(clamp(dy / far, -1, 1)) - s, Math.atan2(dx, dz), 0); a.userData.f.rotation.x = PI - e;
}

/* ---------- blackjack: three places at the long side (+z), the dealer behind it. All measures the game needs ---------- */
export const BJ = { w: 2.5, d: 1.3, y: .872, x: [-.74, 0, .74], bet: .44, hand: .14, dealer: -.33, shoe: [.92, .95, -.38], rest: [[-.30, .93, -.42], [.34, .95, -.42]] };
// a plan with round corners: half as wide and deep as X and Z, radius r at the players' side and q at the dealer's
const plan = (X, Z, r, q, n = 6) => [[1, 1, 0, r], [-1, 1, 1, r], [-1, -1, 2, q], [1, -1, 3, q]].flatMap(([x, z, k, R]) => Array.from({ length: n + 1 }, (_, i) => { const a = (k + i / n) * PI / 2; return [x * (X - R) + R * Math.cos(a), z * (Z - R) + R * Math.sin(a)]; }));
export function blackjack() {
  const g = group(), leg = (x, z) => [S + 'leg', x, 0, z], table = still([[S + 'table'], leg(-.98, -.42), leg(.98, -.42), leg(-.90, .36), leg(.90, .36), [S + 'shoe', ...BJ.shoe], [S + 'discard', -.99, .867, -.40]]), cloth = at(felt(plan(1.205, .605, .36, .08)), 0, .8675, 0);
  const pads = {}, chips = BJ.x.map((x, i) => {                         // what one aims at: a round piece of the same cloth, and the place behind it
    const m = zone(at(felt(Array.from({ length: 20 }, (_, k) => [x + Math.cos(k / 10 * PI) * .104, BJ.bet + Math.sin(k / 10 * PI) * .104])), 0, .8715, 0), 'p' + i), hit = zone(at(new T.Mesh(new T.BoxGeometry(.6, .05, .62), new T.MeshBasicMaterial({ visible: false })), x, .86, .26), 'p' + i); pads['p' + i] = m;
    const c = still([[S + 'chips5', 0, 0, 0, { tint: { chip: ['#a5402c', '#2f5f86', '#d9b04a'][i] } }]]); c.position.set(x, .875, BJ.bet); c.visible = false; g.add(m, hit, c); return c;
  });
  // the dealer: a lamp with a green shade bends over the table, a bow tie below it
  const head = at(group(still([[S + 'shade']]), kit().ball(.045, '#ffe2a0', 0, .2, .07, 1, 10).mesh('glow', false)), 0, 1.25, 0), dial = at(gauge(.055), -.13, 1.07, .14), arms = [-1, 1].map(s => at(arm(still([[S + 'arm_up']]), still([[S + 'arm_lo', 0, 0, 0, { mirror: s > 0 }]])), s * .27, 1.18, .04)), dealer = at(group(still([[S + 'dealer']]), head, dial, ...arms), 0, 0, -.98);
  const cards = deck(40); g.add(table, cloth, dealer, cards); g.userData = { pads, chips, cards, dealer: { g: dealer, head, dial, arms } }; return shade(g);
}
