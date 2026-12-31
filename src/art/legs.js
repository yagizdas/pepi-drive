// The running gear of a car that stands high above its wheels (part 'axle' and what belongs to it in art/bodies/<car>.json, so far only the gulper): two stiff axles, two springs round their
// dampers at every wheel, long rods to the frame, a shaft from the gearbox in the middle. Such a car gets this instead of the pieces of running.js, which are cut for legs a third as long.
// Same promise as running(): { mesh, rig, tris, set(slot, x, y, z, ...), clear(axle, off), draw() }. All pieces are joined to one skinned mesh for each surface, two draw calls a car, no shadow.
import * as T from 'three'; import { MAT } from '../lib.js'; import * as Made from './bodies.js'; import { Rig } from './running.js';

const V = (...a) => new T.Vector3(...a), Y = V(0, 1, 0), BACK = new T.Quaternion(0, 1, 0, 0), ONE = V(1, 1, 1), a = V(), b = V(), d = V(), o = V(), S = V(), q = new T.Quaternion(), t = new T.Quaternion(), M = new T.Matrix4();
// where things are bolted on. On the axle: x outwards, z towards the middle of the car (its nose looks there). In the car: x, y, and z from the middle of the car
const DAMPER = [[.765, .118, .17], [.715, 1.945, .21]], LOW = [[.56, -.06, .105], [.36, 1.10, .55]], TOP = [[.15, .205, .06], [.30, 1.44, .55]], NOSE = [0, 0, .312], BOX = [0, 1.12, .185];
const PARTS = [['axle', 2], ['coil', 8], ['ram', 8], ['rod', 8], ['link', 8], ['shaft', 2]], FIRST = {}, BONES = PARTS.reduce((n, [k, m]) => (FIRST[k] = n, n + m), 0), made = new Map();
export const has = id => Made.has(id, 'axle');
function join(c) {                                                      // [{ geo, kind }]: every copy of a piece hangs on a bone of its own
  if (made.has(c.id)) return made.get(c.id); const L = {}; for (const [part, n] of PARTS) for (const m of Made.build(c.id, part).children) {
    const g = m.geometry, k = m.material === MAT.metal || m.material === MAT.chrome ? 'metal' : 'part', B = L[k] ||= { P: [], N: [], C: [], J: [], I: [] }, A = g.attributes;
    for (let i = 0; i < n; i++) { const at = B.P.length / 3; for (const [l, x] of [[B.P, A.position], [B.N, A.normal], [B.C, A.color]]) for (const v of x.array) l.push(v); for (let j = 0; j < A.position.count; j++) B.J.push(FIRST[part] + i, 0, 0, 0); for (const v of g.index.array) B.I.push(v + at); }
  }
  const l = Object.entries(L).map(([kind, B]) => { const g = new T.BufferGeometry(), n = B.P.length / 3, w = new Uint8Array(n * 4); for (let i = 0; i < n; i++) w[i * 4] = 255; for (const [k, x] of [['position', B.P], ['normal', B.N], ['color', B.C]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(x), 3)); g.setAttribute('skinIndex', new T.BufferAttribute(new Uint8Array(B.J), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(w, 4, true)); g.setIndex(new T.BufferAttribute(n > 65535 ? new Uint32Array(B.I) : new Uint16Array(B.I), 1)); g.userData.shared = true; g.boundingSphere = new T.Sphere(V(0, 1.1, 0), c.L * .62); g.boundingBox = new T.Box3(V(-c.W, 0, -c.L / 2), V(c.W, 2.2, c.L / 2)); return { g, kind }; });
  made.set(c.id, l); return l;
}
export function legs(c) {
  const g = new T.Group(), rig = new Rig(BONES), l = join(c), W = {}, off = {}, last = []; let fresh = true; g.name = 'hubs'; g.userData.ghost = true;
  for (const { g: geo, kind } of l) { const m = new T.SkinnedMesh(geo, MAT[kind]); m.bindMode = T.DetachedBindMode; m.bind(rig, new T.Matrix4()); m.name = 'hubs'; m.userData.ghost = true; m.receiveShadow = true; m.raycast = () => {}; m.boundingSphere = geo.boundingSphere; m.boundingBox = geo.boundingBox; g.add(m); }
  for (const s in c.slots) if (/^wheel/.test(s)) W[s] = c.slots[s].at[1]; const put = (part, i) => M.toArray(rig.boneMatrices, (FIRST[part] + i) * 16);
  const between = (part, i, p, r) => { d.subVectors(r, p); const n = Math.max(.01, d.length()); q.setFromUnitVectors(Y, d.multiplyScalar(1 / n)); M.compose(p, q, S.set(1, n, 1)); put(part, i); };
  const out = { mesh: g, rig, tris: l.reduce((n, x) => n + x.g.index.count / 3, 0), set(slot, x, y) { W[slot] = y; }, clear(axle, k) { if (off[axle] !== k) { off[axle] = k; fresh = true; } },      // clear: somebody has fitted other springs there (mods/under.js)
    draw() {
      let moved = fresh, i = 0; for (const s in W) { if (Math.abs((last[i] ?? 9) - W[s]) > 2e-4) { moved = true; last[i] = W[s]; } i++; } if (!moved) return false; fresh = false;
      c.axles.forEach(([ax, z], n) => {
        const s = Math.sign(z), l = W['wheel' + ax + 'L'], r = W['wheel' + ax + 'R'], y = (l + r) / 2; t.setFromAxisAngle(d.set(0, 0, 1), Math.atan2(l - r, c.track)); o.set(0, y, z); const at = (v, k, w) => v.set(k * w[0], w[1], -s * w[2]).applyQuaternion(t).add(o), car = (v, k, w) => v.set(k * w[0], w[1], s * w[2]);
        M.compose(o, s > 0 ? t : q.copy(t).multiply(BACK), ONE); put('axle', n); between('shaft', n, car(a, 1, BOX), at(b, 1, NOSE));
        [1, -1].forEach((k, i) => {
          [1, -1].forEach((e, j) => { const m = n * 4 + i * 2 + j; if (off[ax]) { M.makeScale(0, 0, 0); for (const p of ['coil', 'ram', 'rod']) put(p, m); return; } at(a, k, [DAMPER[0][0], DAMPER[0][1], e * DAMPER[0][2]]); b.set(k * DAMPER[1][0], DAMPER[1][1], z - s * e * DAMPER[1][2]); d.subVectors(b, a); const h = d.length(); q.setFromUnitVectors(Y, d.multiplyScalar(1 / h)); M.compose(a, q, ONE); put('ram', m); M.compose(b, q, ONE); put('rod', m); M.compose(a.addScaledVector(d, .036), q, S.set(1, Math.max(.1, h - .080), 1)); put('coil', m); });
          between('link', n * 4 + i * 2, car(a, k, LOW[1]), at(b, k, LOW[0])); between('link', n * 4 + i * 2 + 1, car(a, k, TOP[1]), at(b, k, TOP[0]));
        });
      });
      rig.boneTexture.needsUpdate = true; return true;
    } };
  out.draw(); return out;
}
