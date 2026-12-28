// The two fans at the back of the big machine (art/exhaust.js). The left one is stuck, with a girder in its blades, and comes down as a ramp. The right one runs until somebody drives through it from the inside.
// Drawn upright: x = 0 the middle of the duct, y = 0 its floor, -z outside. In the units of art/exhaust.js.
//   FAN                { r, y }: how long a blade is, how high the axle sits
//   housing(k, plate, C, HAZ)   the plate with the round hole, its rim, bolts and struts; plate(R, d): the outline of the duct, d thick, floor at y = 0
//   rotor(C)           → geometry round (0, 0, 0), turns about z;   blade(C) → one of its blades, lying loose;   torn(k, C)   what is left in the mouth once it is gone
import * as T from 'three';
import { PI, TAU, lerp, hash, kit } from '../lib.js';

export const FAN = { r: 1.95, y: 2.08 }; const N = 7;
function vane(bend = 0, r0 = .38, r1 = FAN.r - .05) {                  // a broad cast blade: x along its length, twisted, a little thicker at the root
  const g = new T.BoxGeometry(1, 1, 1, 7, 5, 1), P = g.attributes.position; for (let i = 0; i < P.count; i++) {
    const t = P.getX(i) + .5, c = P.getY(i) * lerp(.62, 1.42, t ** .8), a = lerp(.95, .42, t), th = P.getZ(i) * lerp(.11, .05, t), r = lerp(r0, r1, t), camber = .1 * (1 - (P.getY(i) * 2) ** 2) * t; P.setXYZ(i, Math.sqrt(Math.max(.01, r * r - (c * Math.cos(a)) ** 2 * t)), c * Math.cos(a) - th * Math.sin(a), -c * Math.sin(a) * .8 + th * Math.cos(a) + camber - bend * t * t); }
  g.computeVertexNormals(); return g;
}
const worn = (a, b, s) => p => '#' + new T.Color(a).lerp(new T.Color(b), hash(Math.round(p.x * 5), Math.round(p.y * 5), s)).getHexString();
export function rotor(C, stuck) {
  const k = kit(); for (let i = 0; i < N; i++) { const g = vane(stuck && i === 1 ? .55 : stuck && i === 2 ? .22 : 0); k.add(g, worn(i % 3 === 1 ? '#6b625a' : '#5a5048', '#38302c', i), 0, 0, 0, 0, 0, i / N * TAU); }
  k.cyl(.46, .5, .42, C.iron, 0, 0, 0, PI / 2, 0, 0, 24); k.cyl(.3, .44, .16, C.brown, 0, 0, -.28, PI / 2, 0, 0, 24); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; k.cyl(.045, .045, .08, C.grey, Math.cos(a) * .37, Math.sin(a) * .37, -.24, PI / 2, 0, 0, 6); } return k.geo();
}
export const blade = C => { const k = kit(); k.add(vane(.2), worn('#6b625a', '#38302c', 4), -FAN.r / 2); return k.geo(); };
export function housing(k, plate, C, HAZ, stuck) {
  const { r, y } = FAN; k.add(plate(r + .03, .16), worn('#4a3a33', '#2b2423', 3), 0, 0, -.08); k.torus(r + .06, .1, C.iron, 0, y, -.1, 0, 0, 0, 48); k.torus(r + .24, .035, C.brown, 0, y, -.09, 0, 0, 0, 48);
  for (let i = 0; i < 18; i++) { const a = (i + .5) / 18 * TAU; k.cyl(.055, .055, .1, C.grey, Math.cos(a) * (r + .24), y + Math.sin(a) * (r + .24), -.12, PI / 2, 0, 0, 6); }
  /* the motor stands outside on three struts, with a guard of rings; on the stuck one half of it is torn open */
  for (const a of [PI / 2, PI * 7 / 6, -PI / 6]) k.box(r - .1, .13, .12, C.iron, Math.cos(a) * (r / 2 + .1), y + Math.sin(a) * (r / 2 + .1), -.62, 0, 0, a); k.cyl(.34, .4, .5, '#3f4a44', 0, y, -.72, PI / 2, 0, 0, 22); k.cyl(.16, .16, .16, C.grey, 0, y, -1, PI / 2, 0, 0, 14); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; k.box(.05, .1, .42, C.dark, Math.cos(a) * .4, y + Math.sin(a) * .4, -.72, 0, 0, a + PI / 2); }
  for (const [q, gap] of [[.78, 0], [1.16, stuck ? 1.5 : 0], [1.54, stuck ? 2.1 : 0], [1.9, 0]]) k.torus(q, .028, C.grey, 0, y, -.6, 0, 0, .35, 44, TAU - gap); for (const a of [PI / 2, PI * 7 / 6, -PI / 6]) k.cyl(.07, .07, .5, C.iron, Math.cos(a) * (r + .02), y + Math.sin(a) * (r + .02), -.38, PI / 2, 0, 0, 8);
  for (const s of [-1, 1]) k.box(.5, .2, .05, HAZ, s * 1.75, 3.72, -.17, 0, 0, s * -.72);
  if (stuck) { /* what stopped it: a girder, right through */ for (const z of [-.13, .13]) k.box(3.5, .3, .07, C.ox, .55, 2.95, -.32 + z, .1, .3, .62); k.box(3.5, .07, .3, '#5c3020', .55, 2.95, -.32, .1, .3, .62); k.tube([[1.5, 3.4, -.5], [1.75, 2.8, -.9], [1.55, 2.1, -.75], [1.8, 1.4, -1]], .035, C.black, 12, 5); k.tube([[1.4, 3.5, -.5], [1.3, 2.9, -.95], [1.05, 2.6, -.8]], .03, C.ox, 10, 5); }
}
/* bent teeth all round the hole */
export function torn(k, plate, C) {
  for (let i = 0; i < 26; i++) { const a = i / 26 * TAU, h = hash(i, 8), l = .2 + h * .62, R = 2.42, x = Math.cos(a) * R, y = 1.95 + Math.sin(a) * R; if (y < .25 || y > 4 || Math.abs(x) > 2.4) continue; k.box(l, .28 + h * .3, .06, i % 3 ? '#3a2f2a' : C.brown, Math.cos(a) * (R - l / 2), 1.95 + Math.sin(a) * (R - l / 2), -.12 - h * .22, 0, (h - .2) * 1.1, a); }
  for (const a of [PI / 2, -PI / 6]) k.box(.7, .12, .12, C.iron, Math.cos(a) * 2.15, 1.95 + Math.sin(a) * 2.15, -.5, 0, .5, a);
}
