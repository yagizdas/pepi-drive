// Trailers (TRAILERS in cardata.js): a welded frame, loose old planks, sides of ribbed tin or stakes, mudguards, a drawbar with a coupling head and a jockey leg. Numbers come from cardata.js.
import * as T from 'three';
import { kit, group, PI, lerp, smooth, fbm, vnoise, hash } from '../lib.js';
import { CARS } from '../cardata.js';

const IRON = '#4b4542', RUST = '#7c4526', STEEL = '#a9a49b', RUB = '#1f1d1b';
const worn = (c, amt = .4, to = RUST, sc = 6, seed = 1) => { const a = new T.Color(c), b = new T.Color(to), o = new T.Color(); return p => { const n = fbm(p.x * sc + p.z * sc * .7, p.y * sc - p.z * sc * .3, seed, 3); return o.copy(a).lerp(b, smooth(1 - amt, 1.05 - amt * .5, n + .18)).multiplyScalar(.86 + .26 * vnoise(p.x * 9, p.z * 9 + p.y * 7, seed + 4)); }; };
const plank = (c, seed) => { const a = new T.Color(c), b = new T.Color('#4a3a2b'), o = new T.Color(); return p => o.copy(a).lerp(b, smooth(.35, .8, fbm(p.x * 26 + seed, p.z * 1.6 + p.y * 9, seed, 3))).multiplyScalar(.8 + .3 * vnoise(p.x * 60, p.z * 3, seed)); };
const TAG = (m, name) => { m.name = name; return m; };
// a mudguard: a strip of tin bent over the wheel, with a rolled edge
function guard(P, K, x, z, y, r, w, n = 12) {
  const a0 = -.12, a1 = PI + .12; for (let i = 0; i < n; i++) { const a = lerp(a0, a1, (i + .5) / n), l = r * (a1 - a0) / n * 1.06; P.box(w, .007, l, '#ffffff', x, y + Math.sin(a) * r, z + Math.cos(a) * r, -(a - PI / 2)); for (const s of [1, -1]) K.box(.009, .02, l, worn(IRON, .5), x + s * w / 2, y + Math.sin(a) * (r - .006), z + Math.cos(a) * (r - .006), -(a - PI / 2)); }
  for (const a of [.5, PI - .5]) K.box(.02, .012, r * .55, worn(IRON, .5), x - Math.sign(x) * w * .3, y + Math.sin(a) * r * .74, z + Math.cos(a) * r * .74, -a);
}
function build(e, more) {
  const c = CARS[e.state.body], K = kit(), M = kit(), P = kit(), tail = kit(), stop = kit(), b = c.bed, g = new T.Group(), W = b.w, zf = b.z1, zb = b.z0, L = zf - zb, fy = b.y - .085, frame = worn('#57514a', .5, RUST, 7, 3), [, ty, tz] = c.tow;
  for (const s of [1, -1]) { K.box(.055, .085, L, frame, s * (W / 2 - .05), fy, (zf + zb) / 2); K.box(.012, .10, .05, IRON, s * (W / 2 - .016), fy, zb + .12); } const cross = Math.round(L / .55); for (let i = 0; i <= cross; i++) K.box(W - .1, .055, .045, frame, 0, fy - .005, lerp(zb + .03, zf - .03, i / cross));
  // planks: none quite like its neighbour, one of them short
  const N = Math.round(W / .145), pw = W / N; for (let i = 0; i < N; i++) { const h = hash(i, 7, 13), l = L - (h > .82 ? .22 : h * .025), x = -W / 2 + (i + .5) * pw; K.box(pw - .009, .026, l, plank(['#8b7a62', '#7a6a55', '#97856a', '#6f6252'][i % 4], i + 2), x, b.y - .016 + (hash(i, 3, 5) - .5) * .006, (zf + zb) / 2 - (L - l) / 2, 0, (hash(i, 9, 2) - .5) * .006); for (const z of [zb + .05, (zf + zb) / 2, zf - .06]) for (const q of [-.25, .25]) if (hash(i, z * 9, q) > .12) M.cyl(.006, .006, .006, '#6d6459', x + q * pw, b.y, z, 0, 0, 0, 6); }
  // axles, their springs and arms
  const xs = c.track / 2 - .17; for (const [, z] of c.axles) { K.cyl(.03, .03, c.track - .1, worn('#46403a', .5), 0, c.wheelR, z, 0, 0, PI / 2, 10); for (const s of [1, -1]) { for (let i = 0; i < 4; i++) K.box(.045, .008, .52 - i * .11, worn('#3f3934', .6), s * Math.min(xs, W / 2 - .05), c.wheelR + .045 + i * .009, z); for (const f of [1, -1]) K.box(.04, fy - c.wheelR - .05, .02, frame, s * Math.min(xs, W / 2 - .05), (fy + c.wheelR + .02) / 2, z + f * .25); } }
  more({ c, K, M, P, W, zf, zb, L, fy, frame });
  // drawbar: two rails that meet, the head with its handle, a chain, the lamp cable
  const y = ty - .01, z0 = zf - .42, x0 = W / 2 - .06, zn = tz - .16; for (const s of [1, -1]) { const dx = -s * (x0 - .03), dz = zn - z0, l = Math.hypot(dx, dz, y - fy + .06); const m = new T.BoxGeometry(.05, .075, l); m.applyMatrix4(new T.Matrix4().lookAt(new T.Vector3(s * .03, y, zn), new T.Vector3(s * x0, fy - .06, z0), new T.Vector3(0, 1, 0)).setPosition((s * .03 + s * x0) / 2, (y + fy - .06) / 2, (zn + z0) / 2)); K.add(m, frame); }
  K.box(.13, .1, .1, frame, 0, y, zn - .05); K.box(.10, .012, .2, worn(IRON, .4), 0, y + .052, zn - .02); M.box(.055, .05, .15, worn('#8b8478', .35), 0, y + .01, zn + .06); M.ball(.042, worn('#8b8478', .3), 0, y + .012, tz, [1, .85, 1.15], 14); M.box(.018, .016, .17, worn('#a23a2c', .5), 0, y + .075, tz - .09, -.32); M.cyl(.009, .009, .05, STEEL, 0, y + .06, tz - .02, 0, 0, PI / 2, 8);
  for (let i = 0; i < 9; i++) { const k = i / 8; M.torus(.013, .0034, '#77716a', .06 + Math.sin(k * PI) * .05, y - .05 - Math.sin(k * PI) * .13, zn - .2 + k * .3, 0, i % 2 ? PI / 2 : 0, 0, 8); } K.tube([[-.05, fy, zf], [-.07, y - .02, zf + .25], [-.06, y + .04, zn - .15], [-.09, y + .02, zn + .02]], .008, RUB, 20, 5); K.cyl(.02, .02, .05, RUB, -.09, y + .02, zn + .04, PI / 2, 0, 0, 10);
  // the leg it stands on alone: folds up when it is coupled (mods/tow.js)
  const leg = kit(), lz = tz - .22; leg.cyl(.019, .019, y - .02, worn('#6a635b', .4), 0, -(y - .02) / 2, 0, 0, 0, 0, 10); leg.cyl(.05, .058, .014, worn(IRON, .5), 0, -y + .012, 0, 0, 0, 0, 14); leg.cyl(.028, .028, .07, worn(IRON, .5), 0, 0, 0, 0, 0, 0, 12); const lm = TAG(leg.mesh('matte'), 'leg'); lm.position.set(.075, y, lz); g.add(lm);
  // behind: lamps, plate, the ball for the next one
  for (const s of [1, -1]) { const x = s * (W / 2 - .13), yy = fy - .01, z = zb - .012; K.box(.17, .085, .035, RUB, x, yy, z); K.box(.075, .055, .012, '#5c1d18', x + s * .036, yy, z - .02); K.box(.06, .055, .012, '#6d4a22', x - s * .036, yy, z - .02); tail.box(.075, .055, .006, '#ff4a30', x + s * .036, yy, z - .029); stop.box(.075, .055, .007, '#ff6a50', x + s * .036, yy, z - .031); }
  K.box(.30, .085, .008, worn('#c9bfa6', .3, '#6b5a40', 14), .02, fy - .015, zb - .03); K.box(.06, .06, .12, frame, 0, ty - .05, zb - .06); M.cyl(.014, .018, .04, STEEL, 0, ty - .02, zb - .12, 0, 0, 0, 10); M.ball(.026, STEEL, 0, ty + .008, zb - .12, 1, 12);
  const p = P.mesh('paint'); p.userData.paint = true; g.add(K.mesh('matte'), M.mesh('metal'), p); for (const [k, n] of [[tail, 'glow:tail'], [stop, 'glow:stop']]) { const m = TAG(k.mesh('glow', false), n); m.visible = false; g.add(m); } for (const m of g.children) m.userData.zone ??= m.name === 'leg' ? 'towbar' : 'paint'; return g;
}
const MAKE = {
  // tin sides that somebody bent himself, open at the back but for a low board
  tagalong: e => build(e, ({ c, K, M, P, W, zf, zb, L }) => {
    const h = c.bed.wall, y = c.bed.y; for (const s of [1, -1]) { P.box(.012, h, L, '#ffffff', s * W / 2, y + h / 2, (zf + zb) / 2); for (let i = 0; i < 6; i++) K.box(.03, h + .02, .03, worn('#4e4943', .5), s * (W / 2 + .018), y + h / 2 - .02, lerp(zb + .03, zf - .03, i / 5)); for (const q of [.1, .2]) P.box(.02, .018, L - .02, '#e6e6e6', s * (W / 2 + .006), y + q, (zf + zb) / 2); K.box(.035, .02, L + .03, worn('#5a544c', .5), s * W / 2, y + h, (zf + zb) / 2); guard(P, K, s * c.track / 2, c.axles[0][1], c.wheelR, c.wheelR + .085, .20); }
    for (const [z, hh] of [[zf, h + .1], [zb, h]]) { P.box(W, hh, .012, '#ffffff', 0, y + hh / 2, z); K.box(W + .03, .02, .035, worn('#5a544c', .5), 0, y + hh, z); for (const q of [-.3, 0, .3]) P.box(.02, hh - .04, .02, '#e6e6e6', q * W, y + hh / 2, z + Math.sign(z) * .006); } for (const s of [1, -1]) { M.cyl(.008, .008, .09, STEEL, s * (W / 2 + .02), y + h * .7, zb + .01, 0, 0, 0, 8); M.torus(.03, .006, '#8b8478', s * (W / 2 + .035), y + .07, .55, 0, PI / 2, 0, 12); M.torus(.03, .006, '#8b8478', s * (W / 2 + .035), y + .07, -.75, 0, PI / 2, 0, 12); }
    K.cyl(.13, .13, .05, worn('#6b5f55', .4), .33, y + .22, zf + .05, PI / 2, 0, 0, 16);
  }),
  // a long flat bed with a low edge, a headboard of tube and ramps under the tail
  longhaul: e => build(e, ({ c, K, M, P, W, zf, zb, L, fy, frame }) => {
    const h = c.bed.wall, y = c.bed.y; for (const s of [1, -1]) { P.box(.014, h, L, '#ffffff', s * W / 2, y + h / 2 - .01, (zf + zb) / 2); K.box(.04, .022, L + .03, worn('#5a544c', .5), s * W / 2, y + h - .01, (zf + zb) / 2); for (let i = 0; i < 8; i++) K.box(.034, h + .05, .034, frame, s * (W / 2 + .02), y + h / 2 - .03, lerp(zb + .05, zf - .05, i / 7)); for (const [, z] of c.axles) guard(P, K, s * c.track / 2, z, c.wheelR, c.wheelR + .055, .22); for (let i = 0; i < 5; i++) M.torus(.032, .0065, '#8b8478', s * (W / 2 + .045), y + .03, lerp(zb + .4, zf - .4, i / 4), 0, PI / 2, 0, 12); }
    for (const z of [zf, zb]) { P.box(W, h, .014, '#ffffff', 0, y + h / 2 - .01, z); K.box(W + .03, .022, .04, worn('#5a544c', .5), 0, y + h - .01, z); } for (const s of [1, -1]) K.cyl(.02, .02, .62, frame, s * (W / 2 - .04), y + .31, zf - .02, 0, 0, 0, 10); for (const q of [.36, .60]) K.cyl(.018, .018, W - .08, frame, 0, y + q, zf - .02, 0, 0, PI / 2, 10); for (const q of [-.25, 0, .25]) K.cyl(.012, .012, .44, frame, q * W, y + .38, zf - .02, 0, 0, 0, 8);
    for (const s of [1, -1]) for (let i = 0; i < 2; i++) K.box(.045, .03, 1.5, worn('#6b5f55', .55), s * (.32 + i * .14), fy - .10, zb + .8); K.box(.02, .10, .03, frame, .39, fy - .06, zb + .2); K.box(.02, .10, .03, frame, -.39, fy - .06, zb + .2);
  }),
};
export const trailerArt = MAKE;

// the bar on its own: two eyes to bolt it on with, a head at the other end. z = 0 is where the car's nose is
const head = (K, M, y, z) => { K.box(.10, .10, .10, worn('#57514a', .5, RUST, 7, 3), 0, y, z - .17); M.box(.055, .05, .15, worn('#8b8478', .35), 0, y + .01, z - .07); M.ball(.042, worn('#8b8478', .3), 0, y + .012, z, [1, .85, 1.15], 14); M.box(.018, .016, .17, worn('#a23a2c', .5), 0, y + .075, z - .09, -.32); };
export function drawbar() {
  const K = kit(), M = kit(), f = worn('#5f5348', .55, RUST, 9, 6); for (const s of [1, -1]) { const x0 = .24, z1 = .86, l = Math.hypot(x0 - .03, z1); K.box(.045, .06, l, f, s * (x0 + .03) / 2, 0, z1 / 2, 0, -s * Math.atan2(x0 - .03, z1)); K.box(.07, .11, .05, f, s * x0, 0, -.02); M.cyl(.016, .016, .12, '#8b8478', s * x0, 0, .012, 0, 0, PI / 2, 8); M.cyl(.024, .024, .02, '#8b8478', s * (x0 + .055), 0, .012, 0, 0, PI / 2, 6); }
  K.box(.34, .04, .05, f, 0, 0, .32); K.box(.62, .07, .04, f, 0, 0, -.05); head(K, M, 0, 1.05); const g = new T.Group(); g.add(K.mesh('matte'), M.mesh('metal')); for (const m of g.children) { m.userData.zone = 'drawbar'; m.position.z = -.49; } return g;
}
// under the tail of every car: a flat bar out of the dark, a ball on it. at = where the ball is
export function hitch([x, y, z]) { const K = kit(), f = worn('#4b4542', .5, RUST, 9, 2); K.box(.07, .016, .42, f, x, y - .058, z + .19); K.box(.07, .10, .016, f, x, y - .10, z + .39); K.cyl(.015, .019, .045, '#8b8478', x, y - .03, z, 0, 0, 0, 10); K.ball(.026, '#a9a49b', x, y, z, 1, 12); K.cyl(.02, .02, .02, '#77716a', x, y - .074, z, 0, 0, 0, 6); const m = K.mesh('metal'); m.name = 'hitch'; m.userData.ghost = true; return m; }
