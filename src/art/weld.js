// Scrap welded onto a car: nose, tail and both sides, three layers each. Everything is built from the car's own measurements and baked into one piece per material at
// the origin of the car, so carwreck.js bends it together with the bodywork.
import * as T from 'three';
import { kit } from '../lib.js';
import { dress } from '../look.js';
import { CARS } from '../cardata.js';

const W = '#ffffff', D = '#8a8078', ST = '#8d8983', PI = Math.PI, UP = new T.Vector3(0, 1, 0); let plate = null;
const seeded = s => () => (s = s * 16807 % 2147483647) / 2147483647;
export function weldMesh(body, lv, id) {
  const c = CARS[body], r = seeded(id * 7919 + 13), X = plate ||= dress(new T.MeshStandardMaterial({ vertexColors: true, roughness: .8, metalness: .35 }), 'scrap'), K = kit(), M = kit(), R = kit(), C = kit(), g = new T.Group();
  const hw = c.W / 2, zf = c.L / 2, k = Math.min(1.15, c.W / 1.84), lo = c.clear + .03, by = c.bumperY, ax = f => c.axles.find(a => a[0][0] === f)?.[1] ?? (f === 'F' ? zf * .6 : -zf * .6), j = n => (r() - .5) * n;
  const rod = (o, p, q, w, col, n = 8) => { const a = new T.Vector3(...p), d = new T.Vector3(...q).sub(a), l = d.length(), e = new T.Euler().setFromQuaternion(new T.Quaternion().setFromUnitVectors(UP, d.normalize())); o.cyl(w, w, l, col, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, e.x, e.y, e.z, n); };
  const spike = (p, q, w) => { const a = new T.Vector3(...p), d = new T.Vector3(...q).sub(a), l = d.length(), e = new T.Euler().setFromQuaternion(new T.Quaternion().setFromUnitVectors(UP, d.normalize())); M.cyl(w * .12, w, l, ST, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, e.x, e.y, e.z, 6); };
  const bolts = (x, y, z, w, h, face) => { for (const a of [-1, 1]) for (const b of [-1, 1]) face === 'x' ? M.cyl(.015, .015, .022, ST, x, y + b * (h / 2 - .045), z + a * (w / 2 - .05), 0, 0, PI / 2, 6) : M.cyl(.015, .015, .022, ST, x + a * (w / 2 - .05), y + b * (h / 2 - .045), z, PI / 2, 0, 0, 6); };

  if (lv.n) {                                                          // a pipe frame, then a wedge of road plate, then teeth
    const z = zf + .10 * k, w = hw * .84, t = by + .20 * k; for (const y of [by - .12 * k, t]) rod(M, [-w, y, z], [w, y, z], .028, D); for (const s of [-1, 1]) { rod(M, [s * w * .62, by - .14 * k, z], [s * w * .62, t + .02, z], .024, D); rod(M, [s * w * .62, by, z], [s * w * .60, by + .02, zf - .30], .030, D); rod(M, [s * w, by - .12 * k, z], [s * hw * .97, by - .10 * k, zf - .32], .022, D); rod(M, [s * w, t, z], [s * hw * .97, t - .02, zf - .30], .020, D); }
    K.box(w * .92, .27 * k, .016, W, j(.05), by + .03, z + .035, -.05, 0, j(.05)); bolts(0, by + .03, z + .05, w * .86, .25 * k, 'z');
    if (lv.n > 1) for (const s of [-1, 1]) { K.add(new T.BoxGeometry(hw * 1.12, .42 * k, .022, 4, 1, 1), W, s * hw * .50, by - .02, z + .20 * k, -.16, s * .42, j(.03)); K.box(hw * 1.06, .045, .045, D, s * hw * .50, by + .19 * k, z + .19 * k, 0, s * .42, 0); rod(M, [s * hw * .62, by, z + .14 * k], [s * hw * .62, by, z - .05], .028, D); }
    if (lv.n > 2) { for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const x = s * hw * (.12 + i * .27), q = z + (.40 - i * .105) * k, y = by - .10 * k + (i % 2) * .17 * k; spike([x, y, q - .06], [x + s * .03, y + .02, q + (.26 + (i % 3) * .05) * k], .021); } K.box(.34 * k, .16 * k, .02, W, j(.1), by + .30 * k, z + .06, -.3, 0, j(.2)); K.box(.22 * k, .22 * k, .018, W, hw * .5, by + .02, z + .30 * k, -.16, .42, .5); }
  }
  for (const [s, n] of [[1, lv.l], [-1, lv.r]]) if (n) {               // +x is the left side of a car
    const z0 = ax('B') + c.wheelR + .10, z1 = ax('F') - c.wheelR - .10, l = z1 - z0, h = Math.min(.34, (c.belt - lo) * .62) * k, x = s * (hw + .025), y = lo + h / 2; for (const q of [z0 + .08, z1 - .08]) rod(M, [x, y, q], [s * (hw - c.tuck * .9 - .05), y + .04, q], .020, D, 6);
    K.box(.018, h, l * .58, W, x, y + j(.02), z0 + l * .30, j(.05), 0, 0); K.box(.018, h * .86, l * .50, W, x + s * .010, y - .01, z1 - l * .25, j(.09), 0, 0); bolts(x + s * .012, y, z0 + l * .30, l * .56, h, 'x'); bolts(x + s * .022, y - .01, z1 - l * .25, l * .48, h * .84, 'x');
    if (n > 1) { const N = Math.max(3, Math.round(l / .27)); for (let i = 0; i < N; i++) { const q = z0 + l * (i + .5) / N; spike([x, y + .04 + j(.05), q], [x + s * (.20 + r() * .07), y + .03 + j(.05), q + j(.10)], .017); } rod(M, [x + s * .02, y + h / 2, z0], [x + s * .02, y + h / 2, z1], .017, D, 6); }
    if (n > 2) { const q = c.cabin[0] - .10; for (let i = 0; i < 2; i++) { const zz = Math.max(-zf + .22, q - i * .14), top = c.H * (.95 - i * .07); rod(M, [s * (hw - .04), c.belt * .66, zz], [s * (hw + .075), c.belt * .74, zz], .030, D); rod(M, [s * (hw + .075), c.belt * .74, zz], [s * (hw + .085), top, zz - .05], .032, D, 10); rod(M, [s * (hw + .085), top, zz - .05], [s * (hw + .14), top + .10, zz - .11], .034, '#3c332d', 10); } K.box(.016, h * .8, l * .3, W, x + s * .03, y + .03, z0 + l * .52, .3, 0, 0); }
  }
  if (lv.t) {                                                          // a second bumper, a rack with what you need, a rag on a mast
    const z = -zf - .11, w = hw * .86; for (const y of [by - .10, by + .10]) rod(M, [-w, y, z], [w, y, z], .026, D); for (const s of [-1, 1]) { rod(M, [s * w * .8, by - .12, z], [s * w * .8, by + .12, z], .022, D); rod(M, [s * w * .8, by, z], [s * w * .8, by, -zf + .28], .028, D); } K.box(w * .84, .24, .016, W, -w * .42, by, z - .032, .04, 0, j(.04)); K.box(w * .92, .20, .016, W, w * .46, by - .01, z - .040, -.03, 0, j(.06)); bolts(0, by, z - .045, w * 1.7, .2, 'z');
    if (lv.t > 1) { const y = by - .02, q = z - .17; for (const s of [-1, 1]) { rod(M, [s * w * .78, y, z], [s * w * .78, y, q - .14], .017, D, 6); rod(M, [s * w * .78, y, q - .14], [s * w * .78, y + .16, q - .14], .013, D, 6); } for (const d of [0, .10, .20, .30]) rod(M, [-w * .78, y, z - d], [w * .78, y, z - d], .011, D, 6); rod(M, [-w * .78, y + .16, q - .14], [w * .78, y + .16, q - .14], .013, D, 6); for (const [x, col] of [[w * .58, '#5b2a1c'], [w * .58 - .21, '#4a4f33']]) { C.box(.17, .32, .20, col, x, y + .18, q, 0, j(.2), 0); C.box(.03, .03, .13, col, x, y + .36, q, 0, 0, 0); } R.add(new T.TorusGeometry(.20 * k, .085 * k, 10, 24), '#25211e', -w * .32, y + .10, q, PI / 2 + .06, 0, 0); }
    if (lv.t > 2) { for (let i = 0; i < 5; i++) spike([w * (-.8 + i * .4), by - .10, z - .02], [w * (-.8 + i * .4) + j(.06), by - .12, z - .44], .018); const mx = -hw + .06, top = c.H + .85; rod(M, [mx, by, z], [mx - .04, top, z - .10], .012, D, 6);
      const f = new T.PlaneGeometry(.62, .30, 18, 9), p = f.attributes.position, I = [...f.index.array], J = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + .31; p.setZ(i, Math.sin(x * 11 + p.getY(i) * 5) * .05 * (x + .2)); p.setY(i, p.getY(i) * (1 - x * .35) - x * x * .25); } for (let i = 0; i < I.length; i += 3) { const x = (p.getX(I[i]) + p.getX(I[i + 1]) + p.getX(I[i + 2])) / 3; if (x < .16 + .15 * Math.abs(Math.sin(p.getY(I[i]) * 37))) { J.push(I[i], I[i + 1], I[i + 2]); J.push(I[i], I[i + 2], I[i + 1]); } } f.setIndex(J); f.computeVertexNormals(); C.add(f, '#7c2a1d', mx - .04, top - .20, z - .40, 0, PI / 2, 0); }
  }
  for (const [o, m] of [[K, X], [M, 'metal'], [R, 'rubber'], [C, 'matte']]) if (!o.empty?.()) { const q = o.mesh(m); if (q.geometry?.attributes.position?.count) { q.castShadow = q.receiveShadow = true; g.add(q); } }
  return g;
}
