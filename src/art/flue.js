// What is behind the boiler front of the chamber (art/exhaust.js, ending B): a flue that leads some 12 units into the hull, a dark hall, and in it, far away and out of reach, a black hole between two cups with three rings round it. One sees it through the grate or not at all.
//   MOUTH            [x, y, z, radius] of the opening in the front, in the units of art/exhaust.js; HALL the box the hull has to leave free: [x0, x1, y0, y1, z1]
//   flue()           → group; userData.set(t, dt). Drawn without the lights of the world: every point knows how much of the glow it gets
//   marble()         → the thing that came loose; userData.set(t)
import * as T from 'three';
import { TAU, PI, clamp, lerp, hash, kit, group } from '../lib.js';
import { smallHole } from './hole.js';

export const MOUTH = [6.9, 9.5, -40.1, 1.15], HALL = [2.7, 11.1, 5.2, 13.7, -12.4];
const [MX, MY, MZ, MR] = MOUTH, Z1 = -28, HZ = -19.5, HY = MY - .15, HR = 4.1, HOLE = 2.15, FLOOR = 7.45, v = new T.Vector3(), n = new T.Vector3();
/* the glow of the disc, worked out once for every corner: dark iron that only shows an edge */
function lit(g, far = 5, floor = .02) {
  const P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color; for (let i = 0; i < P.count; i++) { v.set(MX - P.getX(i), HY - P.getY(i), HZ - P.getZ(i)); const d = v.length() || 1; n.fromBufferAttribute(N, i); const k = floor + 1.5 * Math.max(.06, n.dot(v) / d) / (1 + (d / far) ** 2); C.setXYZ(i, C.getX(i) * k * 1.25, C.getY(i) * k * .74, C.getZ(i) * k * .46); } return g;
}
const mote = () => { const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d'), r = x.createRadialGradient(16, 16, 0, 16, 16, 16); r.addColorStop(0, '#fff'); r.addColorStop(1, '#ffffff00'); x.fillStyle = r; x.fillRect(0, 0, 32, 32); return new T.CanvasTexture(c); };
export function flue() {
  const g = group(), k = kit(), mat = new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, fog: false, toneMapped: false }), dark = '#6f6660', iron = '#8b8078', add = geo => { const m = new T.Mesh(lit(geo), mat); m.raycast = () => {}; g.add(m); return m; };
  /* the flue: rings of riveted plate, sooty */ const L = Z1 - MZ; k.add(new T.CylinderGeometry(MR + .05, MR + .05, L, 40, 14, true), dark, MX, MY, MZ + L / 2, PI / 2); for (let i = 0; i < 8; i++) k.torus(MR, .07, iron, MX, MY, MZ + .7 + i * 1.55, 0, 0, 0, 40);
  /* the hall: a drum lying on its side, ribs, an end wall one hardly makes out */ k.add(new T.CylinderGeometry(HR, HR, HALL[4] - Z1 - .3, 40, 16, true), '#5c5450', MX, MY, (HALL[4] - .3 + Z1) / 2, PI / 2); k.add(new T.CircleGeometry(HR, 40), '#4a4340', MX, MY, HALL[4] - .4, 0, PI); k.add(new T.RingGeometry(MR, HR, 40), '#4a4340', MX, MY, Z1 + .02); for (let i = 0; i < 6; i++) k.torus(HR - .12, .2, dark, MX, MY, Z1 + 1.6 + i * 2.5, 0, 0, 0, 44); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU; k.box(.3, .5, 14.6, dark, MX + Math.cos(a) * (HR - .2), MY + Math.sin(a) * (HR - .2), (HALL[4] + Z1) / 2, 0, 0, a + PI / 2); }
  /* its floor: plates on beams, a hand above any ground the machine can stand over (ground shows through nothing here) */ k.box(8.2, .2, HALL[4] - Z1 - .4, '#57504c', MX, FLOOR - .1, (HALL[4] + Z1) / 2); for (let i = 0; i < 7; i++) k.box(8, .05, .14, dark, MX, FLOOR + .02, Z1 + 1 + i * 2.35); for (const x of [-2, 0, 2]) k.box(.08, .04, HALL[4] - Z1 - .6, dark, MX + x, FLOOR + .02, (HALL[4] + Z1) / 2);
  /* what holds it: a cup from below, one from above, four coils beside it */ for (const s of [-1, 1]) { k.lathe([[0, 1.5], [.3, 1.52], [.4, 1.66], [.9, 1.8], [1, 2], [1, 2.2], [1.3, 2.4], [1.3, 2.7], [1.7, 3], [1.7, 4.2]], iron, MX, HY, HZ, s < 0 ? PI : 0, 0, 0, 36); for (const [r, y] of [[1.02, 2.1], [1.34, 2.55]]) k.torus(r, .07, '#b06a34', MX, HY + s * y, HZ, PI / 2, 0, 0, 36); for (const z of [-1.7, 1.7]) { k.cyl(.24, .3, 4.6, dark, MX + s * 2.55, HY - .6, HZ + z, 0, 0, 0, 14); for (let j = 0; j < 9; j++) k.torus(.36, .08, '#b06a34', MX + s * 2.55, HY - 1.1 + j * .26, HZ + z, PI / 2, 0, 0, 20); } }
  for (let i = 0; i < 5; i++) { const a = -.5 + i * .7; k.tube([[MX + Math.cos(a) * 1.4, HY + 3, HZ + Math.sin(a) * 1.4], [MX + Math.cos(a) * 2.2, HY + 3.6, HZ + 1.6 + i * .4], [MX + Math.cos(a) * 3.6, HY + 2.6, HZ + 4 + i * .5]], .12, dark, 12, 6); }
  add(k.geo());
  const rings = [2.26, 2.44, 2.62].map((r, i) => { const q = kit().torus(r, .05, iron, 0, 0, 0, 0, 0, 0, 72); for (let j = 0; j < 6; j++) { const a = j / 6 * TAU; q.box(.22, .16, .18, dark, Math.cos(a) * r, Math.sin(a) * r, 0, 0, 0, a); } const geo = q.geo(), c = geo.attributes.color; for (let j = 0; j < c.count; j++) c.setXYZ(j, c.getX(j) * .62, c.getY(j) * .36, c.getZ(j) * .22); const o = new T.Mesh(geo, mat); o.raycast = () => {}; o.position.set(MX, HY, HZ); g.add(o); return o; });
  const hole = smallHole(HOLE); hole.position.set(MX, HY, HZ); g.add(hole);
  /* the draft: dust that drifts out of the chamber, through the grate and away down there */
  const N = 90, P = new Float32Array(N * 3), dust = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(P, 3)), new T.PointsMaterial({ color: '#d8b48c', size: .04, map: mote(), transparent: true, opacity: .55, depthWrite: false, fog: false })); dust.frustumCulled = false; dust.raycast = () => {}; g.add(dust);
  let turn = 0; Object.assign(g.userData, { set(t, dt) {
    turn += dt * .34; rings[0].rotation.set(turn, turn * .6, 0); rings[1].rotation.set(.9 + turn * .5, 0, -turn * .8); rings[2].rotation.set(turn * -.35, turn * .9, .5); hole.userData.set(t, 1.7);
    for (let i = 0; i < N; i++) { const u = (hash(i, 1) + t * (.05 + .03 * hash(i, 2))) % 1, a = hash(i, 3) * TAU, w = clamp(u / .62), far = 1 - w ** 1.7, r = lerp(MR * .8, 3.6, far) * Math.sqrt(hash(i, 4)); P[i * 3] = MX + Math.cos(a) * r + (1 - far) * Math.sin(t + i) * .05 + far * .8; P[i * 3 + 1] = Math.max(7.7, MY + Math.sin(a) * r * .8 + far * .5 + Math.sin(t * .7 + i * 2) * .08 * far); P[i * 3 + 2] = u < .62 ? lerp(-48.6, MZ, w ** 1.4) : lerp(MZ, Z1 + 2, ((u - .62) / .38) ** 1.6); }
    dust.geometry.attributes.position.needsUpdate = true;
  } }); return g;
}
/* the front of the boiler with the mouth in it: the round plate and the wall behind it, each with a hole; g: the drawing, d: how thick */
export function holed(outline, d) { const s = new T.Shape(outline.map(p => new T.Vector2(...p))); s.holes.push(new T.Path(Array.from({ length: 41 }, (_, i) => new T.Vector2(MX - Math.cos(i / 40 * TAU) * MR, MY + Math.sin(i / 40 * TAU) * MR)))); return new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 1 }); }
export const disc = (x, y, r, seg = 56) => Array.from({ length: seg }, (_, i) => [x + Math.cos(i / seg * TAU) * r, y + Math.sin(i / seg * TAU) * r]);
/* the grate: a heavy ring, four upright bars, two across, and a sill where things that came down the flue stay lying */
export function grate(k, C) {
  const z = MZ - .75; k.torus(MR + .12, .15, C.iron, MX, MY, z + .1, 0, 0, 0, 44); k.torus(MR + .12, .06, C.brown, MX, MY, z - .06, 0, 0, 0, 44); for (let i = 0; i < 12; i++) { const a = (i + .5) / 12 * TAU; k.cyl(.07, .07, .14, C.grey, MX + Math.cos(a) * (MR + .3), MY + Math.sin(a) * (MR + .3), z + .02, PI / 2, 0, 0, 6); }
  for (const x of [-.66, -.22, .22, .66]) { const h = Math.sqrt(MR * MR - x * x); k.cyl(.05, .05, h * 2, C.iron, MX + x, MY, z + .1, 0, 0, 0, 10); } for (const y of [-.45, .45]) { const h = Math.sqrt(MR * MR - y * y); k.box(h * 2, .09, .07, C.iron, MX, MY + y, z + .1); } k.box(1.5, .08, .42, C.iron, MX, MY - MR + .1, z - .2); k.box(1.5, .07, .05, C.brown, MX, MY - MR + .115, z - .4);
}
export const SILL = [MX + .44, MY - MR + .14 + .045, MZ - .98];         // where the marble lies

export function marble() {
  const g = group(), b = new T.Mesh(new T.SphereGeometry(.034, 24, 16), new T.MeshBasicMaterial({ color: '#000', fog: false })), h = smallHole(.2); g.add(b, h); g.userData.set = t => h.userData.set(t, .35); return g;
}
