// A depot stands on a rectangle of concrete. The desert has long since crossed its edges: sand banked against the rim and the walls, and between the road and the yard the ground that wheels have pressed.
// Seen only, and made by every player for themselves from the ground that is really there (drifts in art/buildings.js does the same for houses). What lies ON the concrete is in the surface of the floor itself (art/depot/yard.js): same sand, so one goes over into the other.
import * as T from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { G, system, on } from '../core.js';
import { clamp, vnoise } from '../lib.js';
import { cloths, drifts } from '../art/buildings.js'; import { thaw } from '../art/moulds.js';
import { PAD, HALL, BACK, WING } from '../art/robots.js';
import { dune, floor, lane } from '../art/depot/yard.js'; import { court } from '../art/filling/court.js';

const todo = [], v = new T.Vector3(), up = .06, sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, inPad = (x, z) => x > PAD.x0 && x < PAD.x1 && Math.abs(z) < PAD.z;
// colour: [how far pressed into gravel, 0, 0, how much]
const sheet = (X, Z, y, a) => { const P = [], C = [], I = [], w = X.length; Z.forEach((z, j) => X.forEach((x, i) => { P.push(x, y(x, z), z); C.push(...a(x, z)); const o = j * w + i; if (i && j) I.push(o - w - 1, o - 1, o, o - w - 1, o, o - w); })); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 4)); g.setIndex(I); g.computeVertexNormals(); return g; }, steps = (a, b, s) => { const n = Math.round((b - a) / s); return Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n); };
function settle(e) {
  const sd = e.state.n * 13, q = e.q.clone(), o = e.p.clone(), g0 = (x, z) => { v.set(x, 0, z).applyQuaternion(q).add(o); return G.height(v.x + G.origin.x, v.z + G.origin.z) - o.y; }, ground = (x, z) => inPad(x, z) ? up - .03 : g0(x, z), m = (x, z) => new T.Matrix4().makeTranslation(x, 0, z), W = PAD.x1 - PAD.x0, bx = (BACK + HALL.x1) / 2;
  // the ground is a little higher than a way in here and there: that is where one drives then, so that is how it looks
  const f = e.mesh.getObjectByName('floor')?.geometry, fp = f?.attributes.position; if (fp) { for (const [a, b] of f.userData.tops) for (let i = a; i < b; i++) { const x = fp.getX(i), h = g0(x, fp.getZ(i)) + .045; if (x < PAD.x0 && h > fp.getY(i)) fp.setY(i, Math.min(h, fp.getY(i) + .12)); } fp.needsUpdate = true; }
  // against the rim of the slab, not where one drives in, and against the walls behind it, not before the back door (z -5.6)
  const l = drifts([{ m: m((PAD.x0 + PAD.x1) / 2, 0), w: W, d: PAD.z * 2, top: up, k: (x, z) => x < -W / 2 + .2 ? sm(3.1, 4.4, lane(z)) : 1 }, { m: m(bx, 0), w: HALL.x1 - BACK + .16, d: WING.z1 * 2 + .16, top: .30, wall: true, k: (x, z) => x < 0 ? 0 : .9 * sm(.45, 1.7, Math.abs(z + 5.6)) }], { ground, sand: '#000000', seed: sd });
  // from the road to the yard. Beside the ways in it climbs up to them, on them lies only what the floor itself shows
  const rim = e.state.rim, edge = z => { if (!rim) return PAD.x0 - e.state.apron; const s = z < 0 ? 0 : 2, [a, b] = [rim[s], rim[s + 1]], za = z < 0 ? -PAD.z + 1.5 : PAD.z - 8.5; return a[0] + (b[0] - a[0]) * clamp((z - za) / 7, -.6, 1.6); }, out = PAD.x0 - .1;
  l.push(sheet([0, .07, .16, .3, .48, .66, .84, 1], [...steps(-PAD.z - 2.6, PAD.z + 2.6, .7).filter(z => Math.abs(lane(z) - 3.5) > .35), ...[-1, 1].flatMap(s => [13.4, 13.6, 20.4, 20.6].map(z => s * z))].sort((a, b) => a - b), (t, z) => 0, () => [0, 0, 0, 0])); const g = l.at(-1), p = g.attributes.position, c = g.attributes.color; for (let i = 0; i < p.count; i++) {
    const t = p.getX(i), z = p.getZ(i), x0 = edge(z) - .35, x = x0 + (out - x0) * t, by = lane(z), h = g0(x, z), n = vnoise(x * .5 + sd, z * .5, 4), on = sm(3.41, 3.59, by), end = sm(PAD.z + 2.6, PAD.z + .4, Math.abs(z)), lie = sm(3.3, 4.3, by);
    p.setXYZ(i, x, Math.max(h + .035, by < 4 && t > .1 ? Math.min(up, h + (up - h) * t) - .02 + .03 * on : -9), z); c.setXYZW(i, clamp((1 - lie) * .8 + (n - .5) * .5) * (1 - t * .5), 0, 0, on * end * (t < .1 ? .15 + .55 * n : t > .95 ? .9 : .62 + .4 * n)); }
  g.computeVertexNormals(); const k = new T.Mesh(mergeGeometries(l.map(g => { for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(a)) g.deleteAttribute(a); return g.index ? g.toNonIndexed() : g; })), dune()); k.receiveShadow = true; k.renderOrder = -1; k.userData.ghost = true; k.raycast = () => {}; e.mesh.add(k); G.newcomer?.(k);
}
// its two surfaces, the grounds of a filling station, a garage and a motel and what houses are made of are made ready behind the loading screen, not when the first of them comes into view
on('ready', () => { if (!G.renderer || !G.rehearse) return; thaw(); const o = new T.Group(); for (const m of [floor(), dune(), court(), court('garage'), court('motel'), court('casino'), ...cloths()]) { const g = new T.PlaneGeometry(1, 1), n = g.attributes.position.count, k = m.transparent ? 4 : 3; g.setAttribute('color', new T.BufferAttribute(new Float32Array(n * k).fill(.5), k)); g.setAttribute('aY', new T.BufferAttribute(new Float32Array(n * 4).fill(1), 4)); const q = new T.Mesh(g, m); q.receiveShadow = true; o.add(q); } G.rehearse(o); });
on('spawn', e => { if (e.kind === 'depot') todo.push([e, G.time + .3]); });
system({ name: 'depotsand', order: 90, frame() { if (!todo.length) return; const i = todo.findIndex(([e, t]) => e.gone || e.mesh && G.time > t); if (i < 0) return; const [[e]] = todo.splice(i, 1); if (!e.gone) settle(e); } });
