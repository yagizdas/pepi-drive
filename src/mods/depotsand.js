// A depot stands on a rectangle of concrete. The desert has long since crossed its edges: sand over the rim and across the slabs, banked against the walls, worn asphalt from the road to the yard.
// Seen only, and made by every player for themselves from the ground that is really there (drifts in art/buildings.js does the same for houses).
import * as T from 'three';
import { G, system, on } from '../core.js';
import { clamp, vnoise } from '../lib.js';
import { drifts, SAND, PAVE } from '../art/buildings.js';
import { PAD, HALL, BACK, WING } from '../art/robots.js';

const todo = [], v = new T.Vector3(), up = .062, inPad = (x, z, o = 0) => x > PAD.x0 - o && x < PAD.x1 + o && Math.abs(z) < PAD.z + o, sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const sheet = (x0, x1, z0, z1, s, colour, y, a) => { const g = new T.PlaneGeometry(x1 - x0, z1 - z0, Math.round((x1 - x0) / s), Math.round((z1 - z0) / s)).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, 0, (z0 + z1) / 2), p = g.attributes.position, c = new T.Color(colour), col = new Float32Array(p.count * 4); for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, y(x, z)); col.set([c.r, c.g, c.b, a(x, z)], i * 4); } g.setAttribute('color', new T.BufferAttribute(col, 4)); g.computeVertexNormals(); return g; };
function settle(e) {
  const z0 = e.state.z || e.p.z + G.origin.z, sand = '#' + new T.Color(G.earth?.(z0) || '#b98d5c').multiplyScalar(.93).getHexString(), sd = e.state.n * 13, q = e.q.clone(), o = e.p.clone(), g0 = (x, z) => { v.set(x, 0, z).applyQuaternion(q).add(o); return G.height(v.x + G.origin.x, v.z + G.origin.z) - o.y; }, ground = (x, z) => inPad(x, z) ? up - .03 : g0(x, z), add = (g, m, r) => { const k = new T.Mesh(g, m); k.receiveShadow = true; k.renderOrder = r; k.userData.ghost = true; k.raycast = () => {}; e.mesh.add(k); };
  const m = (x, z) => new T.Matrix4().makeTranslation(x, 0, z), lane = z => Math.abs(Math.abs(z) - (PAD.z - 5)) < 3.4 ? .15 : 1, cx = (PAD.x0 + PAD.x1) / 2, bx = (BACK + HALL.x1) / 2;
  const slabs = [{ m: m(cx, 0), w: PAD.x1 - PAD.x0, d: PAD.z * 2, top: up, k: (x, z) => x < -(PAD.x1 - PAD.x0) / 2 + .2 ? lane(z) : 1 }, { m: m(bx, 0), w: HALL.x1 - BACK + .16, d: WING.z1 * 2 + .16, top: .42, wall: true, k: x => x < 0 ? 0 : 1 }];
  for (const g of drifts(slabs, { ground, sand, seed: sd })) add(g, SAND, -1);
  // sand that lies on the slabs: thick at the rim, thin where one walks and drives, none under the roof
  add(sheet(PAD.x0, BACK, -PAD.z, PAD.z, .8, sand, () => up + .004, (x, z) => { const rim = Math.min(PAD.z - Math.abs(z), (x - PAD.x0) * 1.4), roof = x > HALL.x0 && Math.abs(z) < HALL.z ? .25 : 1, n = vnoise(x * .23 + sd, z * .23, 5); return clamp(sm(5, 0, rim) * .75 * (x < PAD.x0 + 2 ? lane(z) : 1) + sm(.45, .85, n) * .62 * roof); }), SAND, -1);
  // from the road to the yard
  add(sheet(-9.4, PAD.x0 + .5, -PAD.z - 3, PAD.z + 3, .8, new T.Color('#3b3835').lerp(new T.Color(sand), .24), (x, z) => Math.max(g0(x, z) + .045, x > PAD.x0 - .4 || Math.abs(Math.abs(z) - (PAD.z - 5)) < 4.2 ? up + .002 : -9), (x, z) => clamp(Math.min((PAD.z + 3 - Math.abs(z)) / 3.4, (PAD.x0 + .5 - x) / .9)) * (.62 + .38 * lane(z) + (1 - lane(z)) * .4)), PAVE, -2);
}
on('spawn', e => { if (e.kind === 'depot') todo.push([e, G.time + .3]); });
system({ name: 'depotsand', order: 90, frame() { if (!todo.length) return; const i = todo.findIndex(([e, t]) => e.gone || e.mesh && G.time > t); if (i < 0) return; const [[e]] = todo.splice(i, 1); if (!e.gone) settle(e); } });
