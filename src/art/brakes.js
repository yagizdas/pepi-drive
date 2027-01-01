// Brakes one can fit (BRAKES in cardata.js): one unit for a wheel, and the pair as it lies on the ground or in the hands. Measures of the unit: the face the wheel is bolted to is at x 0, the car is towards -x, the disc is .153 high.
import * as T from 'three';
import { kit, group, PI, TAU } from '../lib.js';

const IRON = '#7a736a', DARK = '#37342f', STEEL = '#c4bfb4';
const LOOK = {
  brakesDrum: { drum: 1, c: '#8d8479' }, brakesTruck: { drum: 1, big: 1, c: '#7c8570' },
  brakesDisc: { c: '#a8a399', cal: '#57534c', w: .012 }, brakesVented: { c: '#b4b0a7', cal: '#3d6a8c', w: .024, vent: 1, slots: 8 }, brakesRace: { c: '#77787b', cal: '#c9962c', w: .026, vent: 1, slots: 12, pots: 1 },
};
const rust = c => { const A = new T.Color(c), B = new T.Color('#5b3a26'); return p => { const n = Math.sin(p.x * 91 + p.y * 33) * Math.sin(p.z * 67 - p.y * 51) * .5 + .5; return A.clone().lerp(B, n * n * .45); }; };
function pieces(kind) {                                                 // [what turns with the wheel, what stands still]
  const L = LOOK[kind], r = kit(), s = kit(), R = .153, X = PI / 2;
  if (L.drum) { const W = L.big ? .092 : .060; r.cyl(R * .94, R * .97, W, rust(L.c), -W / 2, 0, 0, 0, 0, X, 28); r.cyl(R * .99, R * .99, .010, rust(IRON), -W + .004, 0, 0, 0, 0, X, 28); for (let i = 0; i < (L.big ? 16 : 10); i++) { const a = i / (L.big ? 16 : 10) * TAU; r.box(W * .8, .012, .010, L.c, -W * .5, Math.cos(a) * R * .97, Math.sin(a) * R * .97, a); } r.cyl(.055, .060, .012, IRON, .002, 0, 0, 0, 0, X, 16);
    s.cyl(R * .97, R * .97, .006, DARK, -W - .004, 0, 0, 0, 0, X, 24); s.cyl(.016, .016, .05, STEEL, -W - .024, R * .55, .03, X, 0, 0, 10); if (L.big) { s.cyl(.045, .045, .07, '#8a3a2c', -W - .05, .03, -.10, 0, 0, X, 16); s.tube([[-W - .08, .03, -.10], [-W - .12, .06, -.06], [-W - .16, .11, .02]], .008, DARK, 10, 6); } return [r, s]; }
  const x0 = -.050, w = L.w; for (const k of L.vent ? [-1, 1] : [0]) r.cyl(R, R, L.vent ? .007 : w, L.c, x0 + k * (w / 2 - .0035), 0, 0, 0, 0, X, 36); if (L.vent) for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; r.box(w - .008, .050, .005, IRON, x0, Math.cos(a) * R * .80, Math.sin(a) * R * .80, a + .35); }
  r.cyl(.074, .080, .044, rust(IRON), x0 / 2 - .002, 0, 0, 0, 0, X, 22); for (let i = 0; i < (L.slots || 0); i++) { const a = i / L.slots * TAU; for (const k of [-1, 1]) r.box(.0012, .050, .004, DARK, x0 + k * (w / 2 + .0004), Math.cos(a) * R * .76, Math.sin(a) * R * .76, a + .5); }
  const big = L.pots ? 1.35 : 1; for (const k of [-1, 1]) for (let i = -2; i <= 2; i++) { const a = PI / 2 + i * .15 * big; s.box(.022, .052, .030 * big, L.cal, x0 + k * (w / 2 + .013), Math.cos(a) * R * .84, Math.sin(a) * R * .84, a); } for (let i = -1; i <= 1; i++) { const a = PI / 2 + i * .28 * big; s.box(w + .05, .014, .034, L.cal, x0, Math.cos(a) * R * 1.05, Math.sin(a) * R * 1.05, a); }
  for (let i = 0; i < (L.pots ? 3 : 1); i++) { const a = PI / 2 + (L.pots ? (i - 1) * .24 : 0); s.cyl(.020, .020, .016, STEEL, x0 - w / 2 - .030, Math.cos(a) * R * .84, Math.sin(a) * R * .84, 0, 0, X, 12); } s.tube([[x0 - .03, .02, R * .8], [x0 - .09, .04, R * .6], [x0 - .15, .10, R * .2]], .006, DARK, 10, 6); return [r, s];
}
export function brakeUnit(kind) { const [r, s] = pieces(kind), g = new T.Group(), turns = new T.Group(), m = r.mesh('enamel'), n = s.mesh('enamel'); turns.add(m); g.add(turns, n); g.userData.turns = turns; g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.userData.zone = 'brakes'; } }); return g; }
export function brakePair(kind) { const g = new T.Group(), W = LOOK[kind].drum ? LOOK[kind].big ? .092 : .060 : .074; for (const k of [0, 1]) { const u = brakeUnit(kind), h = new T.Group(); u.rotation.z = PI / 2; h.rotation.set(0, k * 1.9, k * .12); h.position.set(k ? .10 : -.07, W * (1 + k) + k * .012, k ? .05 : -.03); h.add(u); g.add(h); } /* one on the other, faces up */ g.position.y = -.085; g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.zone = 'brakes'; } }); return group(g); }
