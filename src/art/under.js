// What stands between a car and its wheels (SPRINGS in cardata.js): a pair on the arm, and the same pair fitted at an axle, where mods/under.js moves it every frame.
import * as T from 'three';
import { kit, group, PI, lerp } from '../lib.js';

const V = (...a) => new T.Vector3(...a), STEEL = '#9a9790', IRON = '#4a4540', RUB = '#1f1d1b';
const LOOK = {
  springsLow: { c: '#a23a2c', wire: .011, r: .052, turns: 6, h: .24, rod: '#b9b4a8' },
  springsTruck: { c: '#2c2a28', wire: .017, r: .068, turns: 5, h: .34, rod: '#6a635b', twin: 1 },
  springsLong: { c: '#c9962c', wire: .0125, r: .056, turns: 9, h: .46, rod: '#b9b4a8', flask: '#7f8a90' },
  springsRams: { ram: 1, h: .34, r: .036, rod: '#d8d8d4' },
  springsStilts: { c: '#6d7f3a', wire: .015, r: .062, turns: 6, h: .74, rod: '#5a554e', cage: 1 },
};
const wear = c => { const A = new T.Color(c), B = new T.Color('#5b3a26'); return p => { const n = Math.sin(p.x * 71 + p.y * 23) * Math.sin(p.z * 57 - p.y * 41) * .5 + .5; return A.clone().lerp(B, n * n * .55).multiplyScalar(.82 + .18 * Math.sin(p.y * 31 + p.x * 17)); }; };
// one unit, foot at y 0, head at y h: what stretches with the wheel ('coil') and what does not
function unit(kind) {
  const L = LOOK[kind], h = L.h, body = kit(), dark = kit(), coil = kit(), g = new T.Group();
  if (L.ram) {                                                          // a cylinder with a bright rod that slides out of it
    dark.cyl(L.r, L.r, h * .52, wear('#7a2f2a'), 0, h * .74, 0, 0, 0, 0, 16); dark.cyl(L.r * 1.18, L.r * 1.18, .03, IRON, 0, h * .49, 0, 0, 0, 0, 16); dark.cyl(L.r * 1.18, L.r * 1.18, .024, IRON, 0, h * .99, 0, 0, 0, 0, 16);
    for (const [y, z] of [[h * .56, 1], [h * .92, -1]]) { body.cyl(.011, .011, .03, '#a8803a', 0, y, z * (L.r + .012), PI / 2, 0, 0, 8); dark.tube([[0, y, z * (L.r + .02)], [.02, y + .03, z * (L.r + .06)], [.05, h + .02, z * (L.r + .03)], [.06, h + .09, 0]], .0085, RUB, 12, 6); }
    coil.cyl(L.r * .5, L.r * .5, h, L.rod, 0, h / 2, 0, 0, 0, 0, 12);
  } else {
    const pts = [], N = L.turns * 12, r = L.r; for (let i = 0; i <= N; i++) { const k = i / N, a = k * L.turns * PI * 2, e = Math.min(1, k * L.turns, (1 - k) * L.turns); pts.push(V(Math.cos(a) * r, L.wire + (h - L.wire * 2) * lerp(k < .5 ? 0 : 1, k, e), Math.sin(a) * r)); }
    coil.add(new T.TubeGeometry(new T.CatmullRomCurve3(pts), N, L.wire, 6), wear(L.c)); if (L.twin) { const q = pts.map(p => V(-p.x * .62, p.y, p.z * .62)); coil.add(new T.TubeGeometry(new T.CatmullRomCurve3(q), N, L.wire * .7, 5), wear('#6b4a34')); }
    body.cyl(.013, .013, h * .6, L.rod, 0, h * .66, 0, 0, 0, 0, 10); dark.cyl(.024, .024, h * .5, wear(L.cage ? '#4b4a44' : '#3b3f42'), 0, h * .26, 0, 0, 0, 0, 12);
    for (const y of [L.wire * .4, h - L.wire * .4]) { dark.cyl(r + L.wire * 1.3, r + L.wire * 1.5, .012, wear(IRON), 0, y, 0, 0, 0, 0, 18); }
    if (L.flask) { body.cyl(.021, .021, .16, L.flask, r + .05, h * .72, 0, 0, 0, 0, 12); body.cyl(.017, .017, .176, '#b9b4a8', r + .05, h * .72, 0, 0, 0, 0, 10); dark.tube([[r + .05, h * .8, 0], [r + .05, h * .95, .01], [.02, h * .98, 0]], .006, RUB, 8, 5); }
  }
  for (const y of [0, h]) { dark.cyl(.024, .024, .05, wear('#5d564e'), 0, y + (y ? .012 : -.012), 0, 0, 0, PI / 2, 12); body.cyl(.009, .009, .074, STEEL, 0, y + (y ? .012 : -.012), 0, 0, 0, PI / 2, 8); }
  const c = coil.mesh(L.ram ? 'metal' : 'matte'); c.name = 'coil'; g.add(c); for (const [k, m] of [[body, 'metal'], [dark, 'matte']]) if (!k.empty()) g.add(k.mesh(m)); return g;
}
const zone = g => { g.traverse(o => { if (o.isMesh) o.userData.zone = 'springs'; }); return g; };
/* the pair, lying crosswise, held together with two turns of wire */
export function springPair(kind) {
  const L = LOOK[kind], g = new T.Group(), s = L.h > .5 ? .74 : 1, gap = (L.r + .03) * 1.15; for (const x of [-1, 1]) { const u = unit(kind); u.rotation.z = PI / 2; u.position.set(L.h * s / 2, 0, x * gap * s); u.scale.setScalar(s); g.add(u); }
  const k = kit(); for (const x of [-.28, .28]) for (let i = 0; i < 2; i++) k.torus(1, .035, '#8b8478', x * L.h * s + i * .009, 0, 0, 0, PI / 2, 0, 22); const w = k.mesh('metal'); w.scale.set(1, (L.r + .02) * s, (L.r + gap + .012) * s); g.add(w); g.position.y = 0; return zone(group(g));
}
export const pairBox = kind => { const L = LOOK[kind], s = L.h > .5 ? .74 : 1; return [(L.h + .05) * s, (L.r + .02) * 2 * s, ((L.r + .03) * 1.15 + L.r + .02) * 2 * s]; };
/* fitted: x = [left, right] or one, reach = how far the arms run forward to the chassis. Every child is moved by mods/under.js */
export function springAxle(kind, xs, reach) {
  const L = LOOK[kind], g = new T.Group(), W = Math.abs(xs[0]) * 2, B = kit(); g.userData = { units: [], arms: [], h: L.h };
  if (xs.length > 1) { B.cyl(.034, .034, W + .22, wear('#4a433c'), 0, 0, 0, 0, 0, PI / 2, 12); B.ball(.085, wear('#544c44'), 0, 0, 0, [1, .92, .8], 12); B.cyl(.05, .062, .05, wear('#6d655b'), 0, 0, -.06, PI / 2, 0, 0, 12); for (const x of xs) { B.box(.09, .03, .1, wear(IRON), x, .035, 0); B.cyl(.07, .085, .07, wear('#6b5f55'), x + Math.sign(x) * .1, 0, 0, 0, 0, PI / 2, 14); } }
  else B.cyl(.03, .03, .26, wear('#4a433c'), xs[0] - Math.sign(xs[0] || 1) * .06, 0, 0, 0, 0, PI / 2, 12); const beam = B.mesh('matte'); beam.name = 'beam:axle'; g.add(beam); g.userData.beam = beam;
  for (const x of xs) { const u = unit(kind), a = kit(); u.position.x = x; g.add(u); g.userData.units.push(u); u.userData.coil = u.getObjectByName('coil'); u.userData.x = x; a.cyl(.019, .019, 1, wear(L.cage ? '#6d7f3a' : '#57504a'), 0, .5, 0, 0, 0, 0, 9); for (const y of [.02, .98]) a.cyl(.03, .03, .012, IRON, 0, y, 0, PI / 2, 0, 0, 10); const m = a.mesh('matte'); m.userData.x = x - Math.sign(x || 1) * .05; m.userData.to = reach; g.add(m); g.userData.arms.push(m);
    if (L.cage) { const m2 = m.clone(); m2.userData = { x: m.userData.x, to: -reach * .8 }; g.add(m2); g.userData.arms.push(m2); } }
  return zone(g);
}
