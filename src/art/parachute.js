// A parachute: a striped canopy on eight lines while something hangs on it. When that has landed the air goes out: the cloth drifts over it downwind and comes to lie beside it, in folds, on whatever the ground is like there. Nothing of it is solid.
import * as T from 'three';
import { TAU, PI, clamp, lerp, hash } from '../lib.js';

const RINGS = 8, SEG = 56, LINES = 8, STEPS = 6, TIME = 2.7, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), { sin, cos, abs, min } = Math;
const silk = new T.MeshStandardMaterial({ vertexColors: true, roughness: .95, side: T.DoubleSide }), wave = (a, s) => sin(a * 3 + s) * .5 + sin(a * 5 + s * 2.3) * .3 + sin(a * 2 - s * 1.7) * .4;
// where a point of the canopy is (ring 0 = the middle, 1 = the rim; angle), hanging in the air and lying on the ground (beside it, towards +x, y above the ground)
const air = (k, a) => { const t = k * PI * .44, r = 2.6 * sin(t) * (1 - .06 * k * abs(cos(a * 7))); return [cos(a) * r, 2.6 * cos(t) * .72 + 3 - .24 * k * abs(cos(a * 7)), sin(a) * r]; };
const lies = (k, a, s) => { const w = wave(a, s), A = a + .22 * k * sin(a * 2 + s) + .16 * sin(a * 5 - s) * k, r = k ** .8 * (1.5 + .42 * w + .1 * sin(a * 11 + s)), X = cos(A) * r * 1.22, Z = sin(A) * r * .82, edge = min(1, (1 - k) * 4.5), fold = (.5 + .5 * sin(a * 11 + 3.2 * sin(k * 5 + s))) * edge * min(1, k * 3), air0 = (.5 + .5 * sin(X * 2.1 + Z * 1.3 + s)) * (.5 + .5 * sin(Z * 2.9 - X * .8 + s * 2)) * edge; return [3.1 + X + .5 * (1 - k) * sin(s), .03 + .16 * fold + .42 * air0, Z + .4 * (1 - k) * cos(s * 2)]; };
function points(at, line, out) {
  let n = 0; const put = (x, y, z) => { out[n++] = x; out[n++] = y; out[n++] = z; }; for (let j = 0; j <= RINGS; j++) for (let i = 0; i <= SEG; i++) put(...at(j / RINGS, i % SEG / SEG * TAU));
  for (let l = 0; l < LINES; l++) for (let i = 0; i <= STEPS; i++) { const [x, y, z] = line(l, i / STEPS); for (let c = 0; c < 3; c++) put(x + cos(c * TAU / 3) * .011, y + sin(c * TAU / 3) * .011, z + sin(c * TAU / 3 + 1) * .011); } return out;
}
const COUNT = (RINGS + 1) * (SEG + 1) + LINES * (STEPS + 1) * 3; let faces = null; const shapes = new Map();
function index() {
  if (faces) return faces; const I = []; for (let j = 0; j < RINGS; j++) for (let i = 0; i < SEG; i++) { const a = j * (SEG + 1) + i, b = a + SEG + 1; I.push(a, a + 1, b, a + 1, b + 1, b); } const o = (RINGS + 1) * (SEG + 1);
  for (let l = 0; l < LINES; l++) for (let i = 0; i < STEPS; i++) for (let c = 0; c < 3; c++) { const a = o + (l * (STEPS + 1) + i) * 3, b = a + 3, d = (c + 1) % 3; I.push(a + c, a + d, b + c, a + d, b + d, b + c); } return faces = I;
}
const corner = l => { const a = (l + .5) / LINES * TAU; return [clamp(cos(a) * .8, -.45, .45), .4, clamp(sin(a) * .8, -.36, .36)]; }, rim = l => (l + .5) / LINES * TAU;
export function parachute(c1 = '#c4562e', c2 = '#d9c8a4') {
  const key = c1 + c2; let g = shapes.get(key); if (!g) {
    g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(points(air, (l, t) => { const p = corner(l), q = air(1, rim(l)); return p.map((v, i) => lerp(v, q[i], t)); }, new Float32Array(COUNT * 3)), 3)); g.setIndex(index()); const C = new Float32Array(COUNT * 3), a = new T.Color(c1), b = new T.Color(c2), w = new T.Color('#c8bda0'); let n = 0;
    for (let j = 0; j <= RINGS; j++) for (let i = 0; i <= SEG; i++) (Math.floor(i / 4) % 2 ? a : b).toArray(C, n++ * 3); while (n < COUNT) w.toArray(C, n++ * 3); g.setAttribute('color', new T.BufferAttribute(C, 3)); g.computeVertexNormals(); g.computeBoundingSphere(); shapes.set(key, g); }
  const m = new T.Mesh(g, silk); m.name = 'chute'; m.castShadow = true; m.receiveShadow = true; return m;
}
// Called for every picture once the load is down. o: the load (its mesh, not turned or scaled by a parent). height(x, z): the ground, in the scene's metres; wind: where it blows to; org: the middle of the world, which moves; done: it lay there already
const q = new T.Quaternion(), p = V();
export function collapse(m, o, dt, height, wind, org, done) {
  let f = m.userData.fall; if (!f) {
    const s = hash(o.id || o.parent?.id || 1, 41, 7) * 9, d = wind && Math.hypot(wind.x, wind.z) > .5 ? Math.atan2(-wind.z, wind.x) : s, dx = cos(d), dz = -sin(d), P = o.position, a = m.geometry.attributes.position, from = new Float32Array(COUNT * 3), to = new Float32Array(COUNT * 3), flat = (x, y, z) => { const X = x * dx - z * dz, Z = x * dz + z * dx; return [X, height(P.x + X, P.z + Z) - P.y + y, Z]; };
    m.updateMatrix(); for (let i = 0; i < COUNT; i++) p.fromBufferAttribute(a, i).applyMatrix4(m.matrix).applyQuaternion(o.quaternion).toArray(from, i * 3);
    points((k, b) => flat(...lies(k, b, s)), (l, t) => { const b = PI + (l - 3.5) * .32, e = lies(1, b, s), c = corner(l), y0 = .25; const x = lerp(.52, e[0], t), z = lerp(c[2] * .8, e[2], t) + sin(t * PI) * sin(l * 2.1 + s) * .3, r = flat(x, .03, z); r[1] = lerp(lerp(y0, r[1], min(1, t * 2.6)), r[1], t); return r; }, to);
    const g = m.geometry.clone(); m.geometry = g; f = m.userData.fall = { t: done ? TIME : 0, from, to, dx, dz, at: V(P.x + org.x, P.y, P.z + org.z), end: false };
  }
  // it stays where it came down, however the load is pushed about later
  q.copy(o.quaternion).invert(); m.quaternion.copy(q); m.position.set(f.at.x - org.x, f.at.y, f.at.z - org.z).sub(o.position).applyQuaternion(q); if (f.end) return;
  f.t += dt; const A = m.geometry.attributes.position, X = A.array, { from: F, to: E } = f; for (let i = 0; i < COUNT; i++) { const n = i * 3, late = clamp(.5 - (F[n] * f.dx + F[n + 2] * f.dz) * .16) * .3, k0 = clamp((f.t / TIME - late) / .7), k = k0 * k0 * (3 - 2 * k0), u = 1 - k, mx = F[n] + f.dx * 2.3, my = F[n + 1] - .2, mz = F[n + 2] + f.dz * 2.3; X[n] = u * u * F[n] + 2 * u * k * mx + k * k * E[n]; X[n + 1] = u * u * F[n + 1] + 2 * u * k * my + k * k * E[n + 1]; X[n + 2] = u * u * F[n + 2] + 2 * u * k * mz + k * k * E[n + 2]; }
  A.needsUpdate = true; m.geometry.computeVertexNormals(); m.geometry.computeBoundingSphere(); if (f.t >= TIME) f.end = true;
}
