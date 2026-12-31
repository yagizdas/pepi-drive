// The running gear of a car that stands high above its wheels (part 'axle' and what belongs to it in art/bodies/<car>.json, so far only the gulper): two solid axles, two springs with
// a damper at every wheel, arms to the frame and a shaft from the gearbox in the middle. All of it is seen, so mods/legs.js puts it where the wheels are, every frame.
import * as T from 'three';
import * as Made from './bodies.js';

const V = (...a) => new T.Vector3(...a), Y = V(0, 1, 0), HALF = new T.Quaternion(0, 1, 0, 0), ONE = V(1, 1, 1), a = V(), b = V(), d = V(), q = new T.Quaternion(), t = new T.Quaternion(), M = new T.Matrix4(), S = V();
// where things are bolted on. On the axle: x outwards, z from the middle of the car (its nose looks there). In the car: x, y and z of the middle of the car
const DAMPER = [[.765, .118, .17], [.715, 1.945, .21]], LOW = [[.56, -.06, .105], [.36, 1.10, .55]], TOP = [[.15, .205, .06], [.30, 1.44, .55]], NOSE = [0, 0, .312], BOX = [0, 1.12, .185];
export const has = id => Made.has(id, 'axle');
const many = (id, part, n) => Made.build(id, part).children.map(o => { const m = new T.InstancedMesh(o.geometry, o.material, n); m.castShadow = m.receiveShadow = true; m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.boundingSphere = new T.Sphere(V(0, 1.1, 0), 3); m.raycast = () => {}; return m; });
/* everything at once, one draw call for each kind of surface. pose() moves it */
export function legs(id) {
  const g = new T.Group(), P = { axle: many(id, 'axle', 2), coil: many(id, 'coil', 8), ram: many(id, 'ram', 8), rod: many(id, 'rod', 8), link: many(id, 'link', 8), shaft: many(id, 'shaft', 2) }; g.name = 'legs'; g.userData = { P, ghost: true }; for (const k in P) for (const m of P[k]) g.add(m); return g;
}
const set = (l, i) => { for (const m of l) m.setMatrixAt(i, M); };
function between(l, i, p, r, long) { d.subVectors(r, p); const n = Math.max(.01, d.length()); q.setFromUnitVectors(Y, d.multiplyScalar(1 / n)); set(l, i, M.compose(p, q, S.set(1, long ? n : 1, 1))); }
/* lift: [[left, right] of the front axle, the same of the rear one], how far each hub stands above its place. springs: false = somebody has fitted other ones there (mods/under.js) */
export function pose(g, C, lift, springs) {
  const P = g.userData.P;
  C.axles.forEach(([, z], n) => {
    const s = Math.sign(z), [l, r] = lift[n], roll = Math.atan2(l - r, C.track), y = C.wheelR + (l + r) / 2; t.setFromAxisAngle(d.set(0, 0, 1), roll); const at = (o, k, w) => o.set(k * w[0], w[1], -s * w[2]).applyQuaternion(t).add(S.set(0, y, z)), car = (o, k, w, z0 = 0) => o.set(k * w[0], w[1], z0 + s * w[2]);
    M.compose(a.set(0, y, z), s > 0 ? t : q.copy(t).multiply(HALF), ONE); set(P.axle, n); between(P.shaft, n, car(a, 1, BOX), at(b, 1, NOSE), true);
    [1, -1].forEach((k, i) => {
      [1, -1].forEach((e, j) => { const c = n * 4 + i * 2 + j; if (!springs[n]) { M.makeScale(0, 0, 0); for (const m of [P.coil, P.ram, P.rod]) set(m, c); return; } a.set(k * DAMPER[0][0], DAMPER[0][1], e * DAMPER[0][2]).applyQuaternion(t).add(S.set(0, y, z)); b.set(k * DAMPER[1][0], DAMPER[1][1], z + e * DAMPER[1][2]); d.subVectors(b, a); const len = d.length(); q.setFromUnitVectors(Y, d.multiplyScalar(1 / len)); M.compose(a, q, ONE); set(P.ram, c); M.compose(b, q, ONE); set(P.rod, c);
        a.addScaledVector(d, .036); M.compose(a, q, S.set(1, Math.max(.1, len - .080), 1)); set(P.coil, c); });
      between(P.link, n * 4 + i * 2, car(a, k, LOW[1]), at(b, k, LOW[0]), true); between(P.link, n * 4 + i * 2 + 1, car(a, k, TOP[1]), at(b, k, TOP[0]), true);
    });
  });
  for (const k in P) for (const m of P[k]) m.instanceMatrix.needsUpdate = true;
}
