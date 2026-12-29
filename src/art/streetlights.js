// Four worn street lights for the side of the road. One maintenance department put them up and stopped coming decades ago; the fourth was made by somebody passing through.
//   STREET[name]  { build(k), lens(k), at, bulbs, post }   k = kit(). Origin: foot of the pole on the ground (it goes on .6 m below). The road is on the -x side.
//     build: everything with the lamp off   lens: only the glass that glows, a hair in front of the dark glass, for an unlit material   at: where the light comes from   bulbs: every head   post: box of the pole [w, h, d] round x = z = 0
// Colours here have four numbers. The fourth tells the shader (streetGLSL, M.street in nature.js) what a thing is made of, KIND, and behind the point how far it has rusted, .05 to .9 (DULL: above .6 it is glass).
// This file asks nothing of nature.js, which reads it while loading.
import * as T from 'three'; import { texU, GRIT } from '../look.js';
import { PI, TAU, clamp, lerp, smooth, rng, hash, vnoise, kit } from '../lib.js';
const { sin, cos, abs, hypot, min, max } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const PAINT = 1, STEEL = 2, WOOD = 3, STONE = 4, DULL = 5;

/* ---------- building: parts of one material each, coloured by where they end up, so dirt runs over all of them alike ---------- */
const _a = new T.Color(), _b = new T.Color(), _o = new T.Color(), mix = (a, b, k) => _o.copy(_a.set(a)).lerp(_b.set(b), clamp(k)), _p = V(), _n = V();
const n3 = (x, y, z, s = 0) => (vnoise(x + z * .7, y, s) + vnoise(z + y * .6, x * .8, s + 9)) / 2;       // soft noise 0..1
// col(p, n) → colour, worn(p, n) or a number → rust, warp(p) moves the corners first (a pole that has bent takes its bolts along)
function part(k, kind, col, worn, draw, warp) {
  const q = kit(); draw(q); const g = lean(q.geo()), P = g.attributes.position, N = g.attributes.normal, a = new Float32Array(P.count * 4);
  for (let i = 0; i < P.count; i++) { _p.fromBufferAttribute(P, i); if (warp) { warp(_p); P.setXYZ(i, _p.x, _p.y, _p.z); } _n.fromBufferAttribute(N, i); const c = typeof col === 'function' ? _o.set(col(_p, _n)) : _o.set(col); a[i * 4] = c.r; a[i * 4 + 1] = c.g; a[i * 4 + 2] = c.b; a[i * 4 + 3] = kind + clamp(typeof worn === 'function' ? worn(_p, _n) : worn, .05, .9); }
  g.setAttribute('color', new T.BufferAttribute(a, 4)); return k.raw(g);
}
// a lathe that touches its axis makes triangles without area
function lean(g) { const P = g.attributes.position.array, N = g.attributes.normal.array, p = [], n = []; for (let i = 0; i < P.length; i += 9) { let z = false; for (const [a, b] of [[0, 3], [3, 6], [6, 0]]) z ||= abs(P[i + a] - P[i + b]) + abs(P[i + a + 1] - P[i + b + 1]) + abs(P[i + a + 2] - P[i + b + 2]) < 1e-6; if (z) continue; for (let j = i; j < i + 9; j++) { p.push(P[j]); n.push(N[j]); } } const o = new T.BufferGeometry(); o.setAttribute('position', new T.Float32BufferAttribute(p, 3)); o.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); return o; }
/* a skin over rings of points [[x, y, z], ...], each ring round the way ahead. Normals are weighed by area: a narrow bevel shades like a rounded edge */
function loft(rings, cap = 3) {
  const n = rings[0].length, P = rings.flat(2), I = [], mid = r => { const m = [0, 0, 0]; for (const p of r) for (let i = 0; i < 3; i++) m[i] += p[i] / n; P.push(...m); return P.length / 3 - 1; };
  for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < n; j++) { const a = i * n + j, b = i * n + (j + 1) % n; I.push(a, b, b + n, a, b + n, a + n); }
  if (cap & 1) { const m = mid(rings[0]); for (let j = 0; j < n; j++) I.push(m, (j + 1) % n, j); } if (cap & 2) { const o = (rings.length - 1) * n, m = mid(rings.at(-1)); for (let j = 0; j < n; j++) I.push(m, o + j, o + (j + 1) % n); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const round = (r, n = 8, f) => Array.from({ length: n }, (_, i) => { const a = i / n * TAU, q = f ? r * f(i, a) : r; return [cos(a) * q, sin(a) * q]; });
const rect = (w, d, c) => { w /= 2; d /= 2; return [[d, w - c], [d - c, w], [c - d, w], [-d, w - c], [-d, c - w], [c - d, -w], [d - c, -w], [d, c - w]]; };        // a: along z, b: along x, corners cut by c
// a profile (points, or t => points) led along a curve. hint: a direction the curve never takes, it keeps the profile from turning
function lead(pts, shape, seg = 8, { cap = 3, hint = [0, 0, 1], soft = true } = {}) {
  const cv = new T.CatmullRomCurve3(pts.map(p => V(...p)), false, 'centripetal'), h = V(...hint), a = V(), b = V(), t = V(), o = V();
  return loft(Array.from({ length: seg + 1 }, (_, i) => { const u = i / seg; if (soft) { cv.getPointAt(u, o); cv.getTangentAt(u, t); } else { cv.getPoint(u, o); cv.getTangent(u, t); } a.copy(h).addScaledVector(t, -h.dot(t)).normalize(); b.crossVectors(t, a); return (typeof shape === 'function' ? shape(u) : shape).map(([x, y]) => [o.x + a.x * x + b.x * y, o.y + a.y * x + b.y * y, o.z + a.z * x + b.z * y]); }), cap);
}
const W = '#fff', pipe = (q, pts, r, seg = 8, n = 7, o) => q.add(lead(pts, typeof r === 'function' ? u => round(r(u), n) : round(r, n), seg, o), W);
const flat = g => { g = g.toNonIndexed(); g.computeVertexNormals(); return g; }, bar = (q, a, b, w, d, c, o) => q.add(flat(lead([a, b], [[d / 2, w / 2], [-d / 2, w / 2], [-d / 2, -w / 2], [d / 2, -w / 2]], 1, o)), W);                                                          // flat iron from here to there: d along the hint, w across it
const block = (q, w, h, d, x, y, z, rx = 0, ry = 0, rz = 0, c = min(w, h, d) * .16) => { if (max(w, h, d) < .13 || c < .0035) return q.box(w, h, d, W, x, y, z, rx, ry, rz); const s = rect(w, d, c), t = rect(w - c * 1.4, d - c * 1.4, c * .7), at = (l, y) => l.map(([a, b]) => [b, y, a]); return q.add(loft([at(t, -h / 2), at(s, c - h / 2), at(s, h / 2 - c), at(t, h / 2)]), W, x, y, z, rx, ry, rz); };
const bolt = (q, x, y, z, rx = 0, ry = 0, rz = 0, r = .014, l = .02) => { const six = (s, y) => Array.from({ length: 6 }, (_, i) => [sin(i / 6 * TAU) * s, y, cos(i / 6 * TAU) * s]); if (r > .0115) q.add(new T.CylinderGeometry(r * 1.6, r * 1.8, l * .25, 8, 1, true), W, x, y, z, rx, ry, rz); q.add(flat(loft([six(r * 1.05, 0), six(r, l)], 2)), W, x, y, z, rx, ry, rz); };       // washer and six-sided head, its axis y
const band = (q, r, h, y, x = 0, z = 0, n = 10) => q.lathe([[r - .004, -h / 2], [r + .006, -h / 2 + .002], [r + .006, h / 2 - .002], [r - .004, h / 2]], W, x, y, z, 0, 0, 0, n);
/* colours that come from standing outside: sand at the foot, sun at the top, streaks */
const DUST = '#8d7455', aged = (lo, hi, H, amt = .5) => (p, n) => { const s = n3(p.x * 9, p.y * 1.4, p.z * 9), c = mix(lo, hi, p.y / H * .75 + s * .5 - .12), d = smooth(.75, 0, p.y + (s - .5) * .5) * amt + max(0, n.y) * .16; return c.lerp(_b.set(DUST), d); };
const IRON = aged('#4b3f37', '#6d6258', 8, .4), RUBBER = (p, n) => mix('#1c1a18', '#4a433b', n3(p.x * 5, p.y * 3, p.z * 5) * .6 + max(0, n.y) * .4);

/* ---------- 1: a tarred trunk with a gooseneck and an enamelled dish ---------- */
const woodBend = p => { const y = max(p.y, 0); p.x += .085 * sin(y / 7.4 * PI * .9) - .012 * y; p.z += .05 * sin(y / 7.4 * PI * 1.35); return p; };
const at1 = p => { const v = woodBend(V(...p)); return [v.x, v.y, v.z]; }, DISH = [-2.02, 6.42, 0], dishTilt = .10;
const woodR = y => lerp(.152, .104, clamp(y / 7.4)) + .03 * smooth(.35, -.1, y);
const SPLIT = 9;                                                       // the corner of the trunk where the long check runs
function lampwood(k) {
  const N = 15, gap = y => smooth(1.0, 2.1, y) * smooth(5.4, 4.2, y) * (.75 + .25 * sin(y * 5)) + .7 * smooth(6.3, 7.1, y);
  const ys = [-.6, 0, .25, .8, 1.6, 2.4, 3.3, 4.2, 5.2, 6.2, 7.05, 7.4], ring = y => round(woodR(y), N, (i, a) => (1 + .05 * sin(a * 3 + 1) + .035 * (hash(i, 3) - .5) + .05 * (n3(cos(a) * 2, y * .8, sin(a) * 2) - .5)) * (i === SPLIT ? 1 - .5 * gap(y) : i === 3 ? 1 - .13 * smooth(5, 6.8, y) : 1)).map(([a, b]) => [b, y + (y > 7.3 ? a * .5 + b * .25 : 0), a]);
  part(k, WOOD, (p, n) => { const y = p.y, s = n3(p.x * 14, y * .7, p.z * 14), c = mix('#3b3028', '#7d6f60', smooth(.6, 6.4, y + (s - .5) * 3.4) * .95); c.lerp(_b.set('#8f8474'), smooth(6, 7.4, y) * .55); c.lerp(_b.set(DUST), smooth(.8, 0, y + (s - .5) * .7) * .5); return c; }, .3, q => q.add(loft(ys.map(ring)), W), woodBend);
  // the check: a dark strip down in the crack
  part(k, DULL, '#0d0a08', .1, q => { const a = SPLIT / N * TAU, dx = sin(a), dz = cos(a); q.add(lead([1.5, 2.3, 3.1, 3.9, 4.9].map(y => { const r = woodR(y) * (1 - .5 * gap(y)) + .012; return [dx * r, y, dz * r]; }), rect(.014, .006, .002), 6, { hint: [dx, 0, dz] }), W); }, woodBend);
  // arm, strut, bands, plate
  const arm = [at1([-.09, 6.18, .0]), [-.36, 6.36, 0], [-.86, 6.79, 0], [-1.36, 6.98, 0], [-1.72, 6.95, 0], [-1.93, 6.83, 0], [-2.012, 6.68, 0], [-2.02, 6.56, 0]];
  part(k, PAINT, aged('#50544c', '#6b6f65', 8), p => .34 + .4 * smooth(.6, 0, abs(p.x + .1)) + .25 * smooth(6.8, 6.55, p.y) * smooth(-1.7, -2, p.x), q => pipe(q, arm, .027, 18, 6));
  part(k, STEEL, IRON, .72, q => {
    bar(q, at1([-.12, 5.42, 0]), [-.98, 6.83, 0], .008, .038); block(q, .05, .05, .056, -.98, 6.845, 0, 0, 0, .55); bolt(q, -.985, 6.875, .0, 0, 0, .35, .011, .02);
    for (const y of [5.44, 6.05, 6.28]) { const [x, , z] = at1([0, y, 0]); band(q, woodR(y) * 1.05, .042, y, x, z); block(q, .055, .036, .012, x + woodR(y) * 1.05 + .02, y, z - .012); block(q, .055, .036, .012, x + woodR(y) * 1.05 + .02, y, z + .012); bolt(q, x + woodR(y) * 1.05 + .027, y, z + .018, PI / 2, 0, 0, .009, .02); }
    const [x, , z] = at1([0, 6.17, 0]); block(q, .012, .34, .1, x - .125, 6.17, z, 0, 0, 0, .003); for (const y of [6.04, 6.3]) bolt(q, x - .131, y, z + .03, 0, 0, PI / 2, .011, .018); band(q, .034, .05, 0, 0, 0, 10);
  });
  // step irons for whoever used to climb it
  part(k, STEEL, IRON, .8, q => { for (let i = 0; i < 6; i++) { const y = 2.75 + i * .42, s = i % 2 ? 1 : -1, r = woodR(y); pipe(q, [[0, y, s * (r - .02)], [0, y + .004, s * (r + .09)], [.004, y - (i === 3 ? .05 : 0), s * (r + .135)], [.004, y + (i === 3 ? -.02 : .035), s * (r + .15)]], .0085, 4, 3, { hint: [1, 0, 0] }); } }, woodBend);
  // two insulators and what is left of the line
  part(k, STEEL, IRON, .75, q => { for (const [s, y] of [[1, 6.98], [-1, 6.72]]) pipe(q, [[.02, y, s * .08], [.02, y, s * .2], [.02, y + .04, s * .235], [.02, y + .1, s * .235]], .008, 5, 4, { hint: [1, 0, 0] }); }, woodBend);
  part(k, DULL, (p, n) => mix('#5b5148', '#a59d8c', .55 + n.y * .3), .1, q => { for (const [s, y] of [[1, 6.98], [-1, 6.72]]) q.lathe([[.012, 0], [.034, .004], [.036, .03], [.022, .042], [.034, .058], [.026, .09], [0, .1]], W, .02, y + .07, s * .235, 0, 0, 0, 8); }, woodBend);
  part(k, DULL, RUBBER, .1, q => {
    const c = i => 1.9 + i * .52, f = (i, y) => { const a = -.72 + .1 * sin(i * 2.3), r = woodR(y) * 1.045 + .008; return [sin(a) * r * 1, y, cos(a) * r]; };
    q.add(lead([...Array.from({ length: 9 }, (_, i) => at1(f(i, c(i)))), at1([-.13, 6.3, .09]), [-.34, 6.27, .05], [-.52, 6.42, .032], [-.8, 6.7, .03]], round(.0105, 3), 20, { hint: [.7, .1, .7] }), W);
    pipe(q, [at1([.02, 7.13, .235]), [.1, 6.9, .25], [.15, 6.45, .27], [.13, 6.05, .3], [.2, 5.92, .31]], .006, 8, 4, { hint: [1, 0, 0] });
    pipe(q, [[-.8, 6.7, .03], [-.84, 6.76, .034], [-.9, 6.81, .03]], .013, 2, 4);
  });
  part(k, STEEL, '#7d766a', .5, q => { for (let i = 1; i < 9; i++) { const y = 1.95 + i * .5, a = -.72, r = woodR(y) * 1.045 + .012; block(q, .05, .012, .016, sin(a) * r, y, cos(a) * r, 0, a, 0, .003); } }, woodBend);
  // fuse box: a door that no longer shuts, a conduit into the ground
  const fa = -.72, fr = .21, fx = sin(fa) * fr, fz = cos(fa) * fr, F = (x, y, z) => [fx + cos(fa) * x + sin(fa) * z, y, fz - sin(fa) * x + cos(fa) * z];
  part(k, PAINT, aged('#585a52', '#74776c', 3, .6), p => .42 + .3 * smooth(1.6, 1.35, p.y), q => { block(q, .25, .36, .1, ...F(0, 1.55, -.01), 0, fa, 0, .012); block(q, .262, .016, .15, ...F(0, 1.742, .01), .12, fa, 0, .003); });
  part(k, DULL, '#12100e', .1, q => block(q, .215, .32, .01, ...F(0, 1.55, .042), 0, fa, 0, .002));
  part(k, PAINT, aged('#5a5d55', '#787a6e', 3, .5), p => .36 + .3 * hash(p.y * 40), q => { const o = .33, s = cos(o), t = sin(o); block(q, .25, .35, .012, ...F(-.125 + .125 * s, 1.55, .054 + .125 * t), 0, fa - o, 0, .003); });
  part(k, STEEL, IRON, .7, q => { for (const y of [1.44, 1.66]) q.cyl(.007, .007, .05, W, ...F(-.128, y, .05), 0, 0, 0, 6); block(q, .012, .06, .02, ...F(.1, 1.55, .15), 0, fa - .33, 0, .003); pipe(q, [F(.03, 1.38, -.034), F(.032, .9, -.03), F(.02, .35, -.022), F(.02, .05, .004), F(.02, -.5, .01)], .016, 6, 6, { hint: [1, 0, 0] }); for (const y of [.55, 1.15]) block(q, .07, .022, .012, ...F(.03, y, -.012), 0, fa, 0, .002); q.box(.2, .02, .2, W, fx * .62, 1.68, fz * .62, 0, fa); q.box(.2, .02, .2, W, fx * .62, 1.43, fz * .62, 0, fa); });
  part(k, PAINT, '#a49a80', .5, q => { const y = 2.05, [x, , z] = at1([0, y, 0]), r = woodR(y) * 1.06; for (let i = 0; i < 3; i++) block(q, .055, .075, .004, x + sin(-2.0) * r, y + .09 * i, z + cos(-2.0) * r, 0, -2.0, (hash(i, 7) - .5) * .25, .001); });
  // the dish. Its rim took stones: dents, and the enamel is off
  const [dx, dy, dz] = DISH, tilt = (q, f) => { const h = kit(); f(h); const g = h.geo(); q.add(g, W, dx, dy, dz, 0, 0, dishTilt); }, dent = p => { const x = p.x - dx, z = p.z, r = hypot(x, z), e = smooth(.12, .27, r); p.y += e * .016 * (n3(x * 4, 0, z * 4) * 2 - 1) + .02 * smooth(.2, 0, hypot(x + .2, z - .17)); p.multiplyScalar(1); return p; };
  part(k, PAINT, (p, n) => { const x = p.x - dx, r = hypot(x, p.z), up = n.y > -.15; return up ? mix('#2c3b36', '#4a5a50', .3 + n3(p.x * 8, p.z * 8, 1) * .5).lerp(_b.set(DUST), smooth(.12, .2, r) * .28) : mix('#b7b09c', '#8c8069', smooth(.1, .28, r) * .8 + n3(p.x * 14, p.z * 14, 3) * .4); }, (p, n) => { const r = hypot(p.x - dx, p.z); return .22 + .62 * smooth(.215, .275, r + (n3(p.x * 16, p.z * 16, 5) - .5) * .06) + .3 * smooth(.09, .04, r); },
    q => tilt(q, h => h.lathe([[.036, .02], [.13, -.012], [.2, -.052], [.25, -.098], [.271, -.13], [.279, -.126], [.258, -.084], [.2, -.03], [.06, .036], [.05, .1], [.03, .12]], W, 0, 0, 0, 0, 0, 0, 24)), dent);
  part(k, STEEL, IRON, .55, q => tilt(q, h => { band(h, .031, .05, .15, 0, 0, 10); h.lathe([[0, -.055], [.026, -.055], [.028, -.02], [.034, .0], [.036, .021]], W, 0, 0, 0, 0, 0, 0, 10); for (const a of [.4, 2.5, 4.6]) bolt(h, cos(a) * .05, .075, sin(a) * .05, 0, -a, -PI / 2, .006, .012); }));
  part(k, DULL, '#4b463c', .8, q => tilt(q, h => h.lathe(BULB, W, 0, -.055, 0, 0, 0, 0, 10)));
}
const BULB = [[0, -.118], [.022, -.114], [.04, -.098], [.047, -.074], [.043, -.05], [.03, -.028], [.022, -.01], [.021, 0]], grown = (l, d) => l.map(([r, y], i) => [r && r + d, i ? y : y - d]);

/* ---------- 2: an eight-sided mast that turns into a long arm, and a flat head with a glass belly ---------- */
const MAST = [[0, -.6, 0], [0, 1, 0], [.006, 3, 0], [-.004, 5.2, 0], [-.04, 6.7, 0]], HEAD = [-2.32, 7.93, 0], headTilt = -.09;      // the tip points up a little
const oct = r => { const o = []; for (let i = 0; i < 8; i++) for (const s of [-.42, .42]) { const a = (i + .5) / 8 * TAU, b = a + PI / 8 * s * 2, m = r * cos(PI / 8) / cos(PI / 8 * s * 2); o.push([cos(b) * m, sin(b) * m]); } return o; };       // flats with a narrow rounding between them
const leanS = p => { const y = max(0, p.y); p.x += .012 * y; p.z += .009 * y; const d = hypot(p.y - .62, (p.z - .09) * 1.6); p.z -= .035 * smooth(.3, .02, d) * smooth(-.02, .06, p.z); return p; };
const at2 = (x, y, z = 0) => { const v = leanS(V(x, y, z)); return [v.x, v.y, v.z]; };
function headProfile(x) {                                              // x 0 at the neck, 1 at the tip: half width, top, bottom
  const w = lerp(.046, .155, smooth(.06, .5, x)) * (1 - .42 * smooth(.72, 1, x) ** 2), t = lerp(.045, .088, smooth(0, .45, x)) * (1 - .55 * smooth(.6, 1, x)), b = lerp(.045, .03, smooth(.05, .4, x)); return [w, t, b];
}
function lampsteel(k) {
  const paint = (p, n) => { const s = n3(p.x * 8, p.y * .9, p.z * 8), c = mix('#5a5f57', '#747a70', p.y / 8 * .7 + s * .55 - .1); if (p.y < 1.92 + s * .1) c.lerp(_b.set('#42443e'), .62); return c.lerp(_b.set(DUST), smooth(.7, 0, p.y + (s - .5) * .5) * .5); };
  part(k, PAINT, paint, (p, n) => .2 + .45 * smooth(.55, .05, p.y) + .28 * smooth(.18, .0, abs(p.y - 6.72)) + .3 * smooth(.45, .1, hypot(p.y - .62, p.z - .1)) + .16 * smooth(.35, .1, abs(p.y - 1.9)), q => q.add(lead(MAST, u => oct(lerp(.112, .066, u)), 9), W), leanS);
  // foundation, plate, bolts, gussets
  part(k, STONE, (p, n) => mix('#7d7568', '#a0988a', n3(p.x * 6, p.y * 6, p.z * 6)).lerp(_b.set(DUST), .35 + smooth(.08, 0, p.y) * .4), .2, q => { const s = (w, y) => rect(w, w, .05).map(([a, b], i) => [b + (hash(i, 4) - .5) * .02, y + (hash(i, 6) - .5) * .012, a + (hash(i, 5) - .5) * .02]); q.add(loft([s(.7, -.6), s(.66, .045), s(.61, .075)]), W); });
  part(k, STEEL, IRON, .74, q => { block(q, .4, .026, .4, .004, .093, 0, 0, .0, 0, .008); for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { q.cyl(.013, .013, .1, W, x * .15, .14, z * .15, 0, 0, 0, 7); if (x !== 1 || z !== 1) q.cyl(.026, .026, .022, W, x * .15, .118, z * .15, 0, x + z * .4, 0, 6); q.cyl(.032, .032, .006, W, x * .15, .109, z * .15, 0, 0, 0, 9); }
    for (let i = 0; i < 4; i++) { const a = i * PI / 2, c = cos(a), s = sin(a), g = loft([[[0, 0, -.005], [.075, 0, -.005], [.075, .02, -.005], [0, .13, -.005]], [[0, 0, .005], [.075, 0, .005], [.075, .02, .005], [0, .13, .005]]]); q.add(g, W, c * .098, .105, -s * .098, 0, a, 0); } });
  // hatch on the side away from the road: the cover hangs on one screw, wires look out
  part(k, STEEL, IRON, .62, q => { const x = .1; for (const s of [-1, 1]) block(q, .012, .37, .012, x + .006, .95, s * .056, 0, 0, 0, .003); for (const s of [-1, 1]) block(q, .012, .012, .12, x + .006, .95 + s * .18, 0, 0, 0, 0, .003); bolt(q, x + .02, 1.09, .02, 0, 0, -PI / 2, .007, .01); }, leanS);
  part(k, DULL, '#0c0b0a', .1, q => block(q, .006, .35, .1, .101, .95, 0, 0, 0, 0, .001), leanS);
  part(k, PAINT, paint, p => .4 + .2 * hash(p.z * 50), q => block(q, .006, .37, .125, .122, .925, .028, .3, 0, .05, .002), leanS);
  part(k, DULL, (p) => p.z > -.012 ? mix('#6a2f22', '#3a2a22', .5) : RUBBER(p, _n), .1, q => { pipe(q, [[.1, .9, -.03], [.135, .86, -.045], [.142, .77, -.05], [.12, .74, -.062]], .006, 6, 4); pipe(q, [[.1, .88, -.01], [.128, .85, -.022], [.13, .8, -.018]], .005, 5, 4); }, leanS);
  // arm: slipped over the mast, held by a collar with set screws
  const A = [at2(-.036, 6.45), at2(-.05, 6.8), [-.03, 7.18, .06], [-.2, 7.55, .055], [-.55, 7.81, .045], [-1.05, 7.93, .03], [-1.6, 7.93, .012], [-2.0, 7.895, 0]];
  part(k, PAINT, paint, p => .22 + .35 * smooth(.3, .02, abs(p.y - 6.75)) + .3 * smooth(-1.8, -2, p.x) + .2 * smooth(.2, 0, abs(p.x + .55)), q => q.add(lead(A, u => round(lerp(.061, .029, smooth(.08, .55, u)), 9), 16), W));
  part(k, STEEL, IRON, .66, q => { const [x, , z] = at2(-.04, 6.76); band(q, .069, .09, 6.76, x, z, 16); for (const [a, y] of [[.3, 6.78], [2.4, 6.78], [4.5, 6.74]]) bolt(q, x + cos(a) * .073, y, z - sin(a) * .073, 0, a, -PI / 2, .009, .018); });
  // head: a cast lower half, a lid that closes over it, the belly
  const [hx, hy, hz] = HEAD, L = .72, X = x => .34 - x * L, set = (q, f) => { const h = kit(); f(h); q.add(h.geo(), W, hx, hy, hz, 0, 0, headTilt); };
  const shell = (d, lo, hi) => loft([0, .07, .18, .32, .5, .7, .86, .955, 1].map(x => { const [w, t, b] = headProfile(x), e = x > .95 ? .8 : 1; return Array.from({ length: 12 }, (_, i) => { const a = i / 12 * TAU, c = cos(a), s = sin(a), sq = (v, m) => Math.sign(v) * abs(v) ** m; return [X(x), s > 0 ? lo + sq(s, .75) * (t * e) * hi : lo + sq(s, .5) * b * d, sq(c, .72) * (w + (d ? .004 : 0)) * e]; }); }));
  const hood = (p, n) => mix('#61645b', '#7c7d72', n3(p.x * 7, p.z * 7, p.y * 5) * .8 + n.y * .2).lerp(_b.set('#a89f8a'), max(0, n.y) * .30 * n3(p.x * 20, p.z * 20, 2));
  part(k, PAINT, hood, (p, n) => .2 + .3 * smooth(-2.05, -1.95, p.x) + .3 * smooth(.02, -.3, n.y) + .3 * smooth(-2.62, -2.7, p.x), q => set(q, h => { h.add(shell(0, .006, 1), W); }));
  part(k, STEEL, aged('#66645d', '#7f7c72', 9), .4, q => set(q, h => { h.add(shell(1, .001, .12), W); block(h, .05, .03, .04, -.375, -.008, 0, 0, 0, .1); band(h, .047, .03, 0, 0, 0, 12); for (const z of [-.03, .03]) bolt(h, .27, -.046, z, PI, 0, 0, .008, .014); block(h, .06, .02, .13, .27, -.043, 0, 0, 0, 0, .005); }));
  part(k, DULL, (p, n) => mix('#4a463c', '#857b66', .3 + n3(p.x * 9, p.z * 9, 7) * .7), .8, q => set(q, h => { h.cyl(.034, .036, .055, W, -.02, .105, 0, 0, 0, 0, 10); h.ball(.034, W, -.02, .13, 0, [1, .5, 1], 9); }));
  part(k, STEEL, IRON, .5, q => set(q, h => h.lathe([[.126, -.038], [.137, -.041], [.143, -.032], [.138, -.018]], W, BELLY, 0, 0, 0, 0, 0, 16)), null);
  part(k, DULL, (p, n) => mix('#35332c', '#6f6856', .15 + .55 * n3(p.x * 9, p.z * 9, 3) + max(0, n.x) * .2), .8, q => set(q, h => h.add(new T.SphereGeometry(1, 16, 5, 0, TAU, PI / 2, PI / 2), W, BELLY, -.032, 0, 0, 0, 0, [.128, .078, .128])));
}
const BELLY = -.13;

/* ---------- 3: a concrete pole with a corner knocked off, two tube lamps, one of them hanging ---------- */
const STONEH = 6.5, sw = y => lerp(.262, .165, clamp(y / STONEH)), stoneLean = p => { const y = max(0, p.y); p.x -= .010 * y; p.z -= .012 * y - .0009 * y * y; return p; }, at3 = (x, y, z = 0) => { const v = stoneLean(V(x, y, z)); return [v.x, v.y, v.z]; };
const broken = y => smooth(2.28, 2.52, y + .05 * sin(y * 40)) * smooth(3.42, 3.02, y) * (.8 + .2 * sin(y * 9 + 1)), chip2 = y => smooth(.42, .3, y) * smooth(-.1, .1, y) * .55, chip3 = y => smooth(6.2, 6.42, y) * .55;
function lampstone(k) {
  // four corners of the pole, three points each; the broken one (road side, towards the traffic) gives way
  const ring = y => { const h = sw(y) / 2, c = .022, d = broken(y) * .1, e = chip2(y) * .05, f = chip3(y) * .07, j = (i, s) => (hash(i, Math.round(y * 97), 5) - .5) * s;
    return [[h, 0], [h, h - c - e], [h - c * .4 - e * .5, h - c * .4 - e * .5], [h - c - e, h], [0, h], [-h + c, h], [-h + c * .4, h - c * .4], [-h, h - c], [-h, 0], [-h, -h + c + d + j(1, d * .5)], [-h + c * .4 + d * .8 + j(2, d * .45), -h + c * .4 + d * .8 + j(3, d * .45)], [-h + c + d + j(4, d * .5), -h], [0, -h], [h - c - f, -h], [h - c * .4 - f * .6, -h + c * .4 + f * .6], [h, -h + c + f]].map(([a, b]) => [b, y, a]); };
  const ys = [-.6, 0, .12, .3, .46, 1.1, 1.8, 2.22, 2.34, 2.44, 2.54, 2.66, 2.78, 2.92, 3.04, 3.16, 3.3, 3.46, 4.2, 5, 5.8, 6.18, 6.34, STONEH];
  const crumbled = g => { g = g.toNonIndexed(); const P = g.attributes.position, N = g.attributes.normal, a = V(), b = V(), c = V(), n = V(); for (let i = 0; i < P.count; i += 3) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); c.fromBufferAttribute(P, i + 2); const x = (a.x + b.x + c.x) / 3, y = (a.y + b.y + c.y) / 3, z = (a.z + b.z + c.z) / 3; if (!(broken(y) > .1 && x < -.02 && z < -.02) && !(chip2(y) > .2 && x > .06 && z > .06)) continue; n.crossVectors(b.sub(a), c.sub(a)).normalize(); for (let j = i; j < i + 3; j++) N.setXYZ(j, n.x, n.y, n.z); } return g; };          // broken concrete has faces, not curves
  const inBreak = p => { const h = sw(p.y) / 2, x = p.x + .010 * p.y, z = p.z + .012 * p.y; return smooth(.012, .035, h * 2 - .03 - (-x - z)) * (x < 0 && z < 0 ? 1 : 0) * broken(p.y); };
  part(k, STONE, (p, n) => { const s = n3(p.x * 7, p.y * .8, p.z * 7), c = mix('#6f695f', '#a59d8e', p.y / STONEH * .55 + s * .7 - .08); c.lerp(_b.set('#4f4a43'), smooth(.55, .8, n3(p.x * 16, p.y * .5, p.z * 16, 6)) * .5 + smooth(6.0, 6.5, p.y) * .25); const b = inBreak(p); if (b > .2) c.lerp(_b.set(s > .52 ? '#8f8270' : '#6e4a34'), b * .75); if (p.x < 0 && p.z < .05) c.lerp(_b.set('#6d4229'), smooth(2.6, 2.35, p.y) * smooth(.9, 2.3, p.y) * (.25 + .5 * s)); return c.lerp(_b.set(DUST), smooth(.9, 0, p.y + (s - .5) * .6) * .5); }, p => .15 + .7 * inBreak(p) + .5 * smooth(.8, .1, p.y), q => { q.add(crumbled(loft(ys.map(ring))), W); }, stoneLean);
  // the bars inside: two along the corner, stirrups across, one end bent out
  part(k, STEEL, p => mix('#4a2f20', '#6e472f', n3(p.x * 30, p.y * 4, p.z * 30)), .9, q => { const c = y => sw(y) / 2 - .036; pipe(q, [2.2, 2.6, 2.85, 3.1, 3.5].map((y, i) => [-c(y) - (i === 2 ? .02 : 0), y, -c(y) - (i === 2 ? .012 : 0)]), .0085, 7, 5); pipe(q, [[-c(3.5) + .075, 3.5, -c(3.4)], [-c(3.1) + .066, 3.1, -c(3.1) - .012], [-c(2.9) + .05, 2.9, -c(3) - .06], [-c(2.86) + .03, 2.86, -c(3) - .13]], .007, 7, 5);
    for (const y of [2.5, 2.72, 2.96]) { const h = c(y) + .006; pipe(q, [[.05, y, -h + .01], [-h + .02, y, -h], [-h, y + .004, -h + .02], [-h + .01, y + .006, .05]], .0045, 6, 3, { hint: [0, 1, 0] }); } }, stoneLean);
  // holes for climbing pins, a stamped number plate
  part(k, DULL, '#17130f', .1, q => { for (let i = 0; i < 6; i++) for (const s of [-1, 1]) q.cyl(.014, .014, .004, W, .004, 1.55 + i * .62 + (i > 1 && s < 0 ? .06 : 0), s * (sw(1.55 + i * .62) / 2 + .0002), PI / 2, 0, 0, 5); }, stoneLean);
  part(k, PAINT, '#8f8873', .62, q => block(q, .004, .11, .16, -sw(1.85) / 2 - .002, 1.85, .008, 0, 0, 0, .001), stoneLean);
  // steel cap, two channels as cross arm, a brace on each side
  const Y = 6.36, [cx, , cz] = at3(0, Y); part(k, STEEL, IRON, .6, q => {
    for (const s of [-1, 1]) { block(q, .23, .17, .008, cx, Y, cz + s * .098, 0, 0, 0, .002); for (const x of [-.09, .09]) bolt(q, cx + x, Y - .05, cz + s * .103, s * PI / 2, 0, 0, .012, .022); } for (const s of [-1, 1]) block(q, .008, .05, .2, cx + s * .108, Y + .03, cz, 0, 0, 0, .002);
    bar(q, [cx - .11, Y - .4, cz + .085], [cx - .62, Y + .07, cz + .035], .008, .03); bar(q, [cx + .11, Y - .4, cz + .085], [cx + .56, Y + .07, cz + .035], .008, .03); block(q, .25, .04, .2, cx, Y - .4, cz, 0, 0, 0, .006); bolt(q, cx, Y - .4, cz + .1, PI / 2, 0, 0, .012, .02);
  });
  part(k, PAINT, aged('#54584f', '#6f7268', 8), p => .4 + .35 * smooth(.3, .1, abs(p.x)) + .2 * n3(p.x * 6, 1, 2), q => { const u = [[.028, -.03], [.028, .026], [.024, .03], [-.024, .03], [-.028, .026], [-.028, -.03], [-.022, -.03], [-.022, .022], [.022, .022], [.022, -.03]].map(([a, b]) => [a, -b]); q.add(lead([[1.02, Y + .115, cz], [0, Y + .115, cz], [-1.04, Y + .162, cz], [-1.78, Y + .228, cz]], u, 6), W); });
  tubeLamp(k, LEFT, 0); tubeLamp(k, RIGHT, 1);
  // what still holds the broken one: its cable; and the lead that comes out of the pole
  part(k, DULL, RUBBER, .1, q => { pipe(q, [[cx + .02, Y + .14, cz + .11], [cx + .1, Y + .02, cz + .14], [.3, Y + .03, cz + .06], [.62, Y + .08, cz + .034], [.98, Y + .07, cz + .03], [1.1, Y + .02, cz + .02], [1.14, Y - .08, cz + .01], spot(RIGHT, -.02, .14, 0), spot(RIGHT, -.1, .06, 0)], .009, 16, 3); pipe(q, [[cx - .02, Y + .14, cz + .11], [-.3, Y + .08, cz + .055], [-.62, Y + .06, cz + .06], [-.82, Y + .11, cz + .03]], .009, 7, 4); });
}
// a tube lamp: [x, y, z] of its middle, turn about z and x
const LEFT = { p: [-1.42, 6.44, .005], rz: -.075, rx: .02 }, RIGHT = { p: [1.16, 5.98, .0], rz: -.62, rx: .1 }, TL = 1.12, seat = (q, o, f) => { const h = kit(); f(h); q.add(h.geo(), W, ...o.p, o.rx, 0, o.rz); };
const spot = (o, x, y, z) => V(x, y, z).applyEuler(new T.Euler(o.rx, 0, o.rz)).add(V(...o.p)).toArray();
function tubeLamp(k, o, b) {
  // a bent tray, white inside once; end boxes; two tubes, one of them long gone
  const sec = [[.03, .062], [.082, .03], [.1, -.02], [.097, -.022], [.078, .022], [.028, .05], [-.028, .05], [-.078, .022], [-.097, -.022], [-.1, -.02], [-.082, .03], [-.03, .062]];
  const g = () => { const n = 4, r = Array.from({ length: n + 1 }, (_, i) => { const u = i / n, x = (u - .5) * TL, d = b ? .02 * smooth(.6, 1, u) : 0; return sec.map(([z, y]) => [x, y + .004 * sin(u * 9 + b), z * (1 + d * 6 * (z > 0 ? 1 : 0))]); }); return loft(r, 0); };
  const cap = (h, x) => { const s = x > 0 ? 1 : -1; h.add(loft([[-.004, 1], [.028, 1], [.034, .86]].map(([d, m]) => [[.034, .066], [.086, .032], [.104, -.034], [.08, -.042], [-.08, -.042], [-.104, -.034], [-.086, .032], [-.034, .066]].map(([z, y]) => [x + s * d, y * m, z * m * s]))), W); };
  part(k, PAINT, (p, n) => { const s = n3(p.x * 9, p.z * 12, p.y * 7), i = V(p.x, p.y, p.z).sub(V(...o.p)).applyEuler(new T.Euler(-o.rx, 0, -o.rz, 'ZYX')); return n.y < -.05 && abs(i.z) < .098 && i.y < .06 ? mix('#a9a390', '#756a55', s * 1.1) : mix('#585d56', '#73766d', s * .9 + n.y * .2).lerp(_b.set(DUST), max(0, n.y) * .2); }, (p) => .3 + (b ? .2 : 0) + .4 * smooth(.45, .75, n3(p.x * 5, p.y * 5, p.z * 9, 4)), q => seat(q, o, h => h.add(g(), W)));
  part(k, PAINT, aged('#555a52', '#6e7168', 8), .46, q => seat(q, o, h => { cap(h, TL / 2); if (!b) cap(h, -TL / 2); block(h, TL * .92, .02, .05, 0, .045, 0, 0, 0, 0, .004); }));
  part(k, STEEL, IRON, .6, q => seat(q, o, h => { for (const x of b ? [-.42, .1] : [-.3, .38]) { block(h, .03, .05, .1, x, .085, 0, 0, 0, 0, .004); bolt(h, x, .11, 0, 0, 0, 0, .009, .016); } for (const s of [-1, 1]) for (const z of [-.036, .036]) if (!(b && s < 0 && z > 0)) block(h, .018, .045, .03, s * (TL / 2 - .035), .008, z, 0, 0, 0, .003); }));
  // the inner strap of the broken one still holds, the outer one let go
  part(k, STEEL, IRON, .7, q => { if (!b) return block(q, .012, .1, .07, -1.02, 6.49, .006, 0, 0, 0, .003); const h = spot(o, -.42, .1, 0); for (const z of [-.034, .034]) bar(q, [h[0], h[1] - .03, h[2] + z], [h[0] + .012, 6.5, h[2] * .3 + z], .028, .005, 0, { hint: [0, 0, 1] }); bolt(q, h[0] + .012, 6.475, h[2] * .3 + .037, PI / 2, 0, 0, .009, .014); });
  part(k, DULL, (p, n) => mix('#57544c', '#8f897a', .4 + n.y * .3 + n3(p.x * 8, 1, 1) * .3), .8, q => seat(q, o, h => h.cyl(.0165, .0165, TL - .09, W, 0, -.004, -.036, 0, 0, PI / 2, 8)));
}

/* ---------- 4: made on the spot ---------- */
const DRUM = .285, rigLean = p => { const y = max(0, p.y - .8); p.x += .010 * y; p.z -= .016 * y - .001 * y * y; return p; }, at4 = (x, y, z = 0) => { const v = rigLean(V(x, y, z)); return [v.x, v.y, v.z]; };
const RL = { p: [-1.72, 5.66, .03], rz: -.42, rx: .06 }, RS = { p: [-1.2, 5.6, .02], rz: -.2, rx: -.12 }, ARM = u => { const a = at4(.42, 5.62, .06), b = [-1.95, 5.93, .06]; return a.map((v, i) => lerp(v, b[i], u)); };
const RIM = [[0, -.004], [.05, -.007], [.09, -.018], [.108, -.03]];
function lamprig(k) {
  const drumWarp = p => { const a = Math.atan2(p.z, p.x), r = hypot(p.x, p.z); if (r > .2) { const d = 1 - .10 * smooth(.55, 0, abs(a - 2.3)) * smooth(.32, .02, abs(p.y - .42)) - .06 * smooth(.6, 0, abs(a + .7)) * smooth(.2, .0, abs(p.y - .78)) + .015 * sin(a * 3 + p.y * 4); p.x *= d; p.z *= d; } const y = p.y; p.x += y * .028; p.y -= p.x * .03; return p; };
  part(k, PAINT, (p, n) => { const s = n3(p.x * 6, p.y * 2.5, p.z * 6), hoop = p.y > .28 && p.y < .57; return mix(hoop ? '#6f6957' : '#424b46', hoop ? '#8b836e' : '#5c645b', s).lerp(_b.set(DUST), smooth(.5, 0, p.y + (s - .5) * .4) * .55 + max(0, n.y) * .15); }, (p) => .5 + .3 * smooth(.3, 0, p.y) + .2 * smooth(.8, .87, p.y), q => {
    const R = DRUM, h = (y, d = .010) => [[R, y - .024], [R + d, y - .004], [R + d, y + .004], [R, y + .024]]; q.lathe([[R, -.1], ...h(.28), ...h(.57), [R, .835], [R + .010, .852], [R + .002, .868], [R - .008, .855], [R - .008, .77]], W, 0, 0, 0, 0, 0, 0, 17); }, drumWarp);
  part(k, STONE, (p, n) => mix('#6f675a', '#968c7b', n3(p.x * 9, p.z * 9, 1)).lerp(_b.set(DUST), .3), .3, q => { const l = [[.0, .83], [.07, .84], [.15, .812], [.23, .8], [.276, .79]]; q.lathe(l.slice().reverse(), W, 0, 0, 0, 0, 0, 0, 10); }, p => { p.y += (n3(p.x * 13, p.z * 13, 5) - .5) * .035; return drumWarp(p); });
  // drill pipe with its thick joints, a thinner tube stuck in the top
  const pr = [[-.5, .038], [1.55, .038], [1.6, .05], [1.86, .05], [1.91, .038], [3.86, .038], [3.9, .049], [4.12, .049], [4.15, .04], [4.17, .027], [6.16, .026]];
  part(k, STEEL, aged('#5a4a3f', '#7a6e62', 7, .3), p => .62 + .25 * smooth(.35, .05, abs(p.y - 4)) - .28 * smooth(4.2, 4.5, p.y) + .15 * smooth(1.4, .8, p.y), q => q.add(loft(pr.map(([y, r]) => round(r, 9).map(([a, b]) => [b, y, a]))), W), rigLean);
  part(k, STEEL, aged('#6c675e', '#8d887c', 7, .2), p => .36 + .3 * smooth(.3, 0, abs(p.x - .06)) + .25 * smooth(-1.75, -1.95, p.x), q => { q.add(lead([ARM(0), ARM(.5).map((v, i) => i === 1 ? v + .02 : v), ARM(1)], round(.0242, 9), 5), W); });
  part(k, DULL, '#0f0d0b', .1, q => { const a = ARM(1); q.cyl(.019, .019, .004, W, a[0] - .002, a[1], a[2], 0, 0, PI / 2, 8); const b = at4(0, 6.16, 0); q.cyl(.02, .02, .004, W, b[0], 6.162, b[2], 0, 0, 0, 8); });
  // scaffold couplers: two half shells, a flap with a nut
  const clampAt = (q, x, y, z, ry, rx = 0) => { const h = kit(); h.lathe([[.026, -.026], [.037, -.022], [.037, .022], [.026, .026]], W, 0, 0, 0, 0, 0, 0, 7); block(h, .034, .05, .02, .047, 0, .009); block(h, .034, .05, .02, .047, 0, -.014); h.add(new T.CylinderGeometry(.007, .007, .075, 5, 1, true), W, .052, 0, .008, PI / 2); bolt(h, .052, 0, .02, PI / 2, 0, 0, .0135, .015); q.add(h.geo(), W, x, y, z, rx, ry, 0); };
  part(k, STEEL, IRON, .7, q => {
    const [x, , z] = at4(0, 5.66); clampAt(q, x, 5.66, z, 2.4); const a = ARM(.165); { const h = kit(); clampAt(h, 0, 0, 0, .8); q.add(h.geo(), W, a[0], a[1], a[2], 0, 0, PI / 2 - .13); } block(q, .06, .06, .03, x + .002, 5.665, (z + a[2]) / 2, 0, 0, 0, .008);
    const s = at4(0, 4.72); clampAt(q, s[0], 4.72, s[2], .5); for (const [i, t] of GUYS.entries()) q.add(new T.TorusGeometry(.018, .005, 3, 6), W, s[0] + sin(t) * .055, 4.735, s[2] + cos(t) * .055, 0, t + PI / 2);
    const c = at4(0, 3.32); clampAt(q, c[0], 3.32, c[2], -1.2); band(q, .043, .03, 3.02, c[0] - .0, c[2] + .004, 9);
  });
  // stay wire from the top to the end of the arm, three guys with pegs and tightening screws
  part(k, STEEL, '#5d564d', .55, q => {
    const t = at4(0, 6.1), a = ARM(.93); pipe(q, [t, [(t[0] + a[0]) / 2, (t[1] + a[1]) / 2 - .012, .04], a], .004, 3, 4); band(q, .029, .02, 6.1, t[0], t[2], 9);
    const s = at4(0, 4.735); for (const g of GUYS) { const o = [s[0] + sin(g) * .06, 4.735, s[2] + cos(g) * .06], e = [sin(g) * GUYR, .13, cos(g) * GUYR], m = u => o.map((v, i) => lerp(v, e[i], u) - (i === 1 ? .045 * sin(u * PI) : 0)); pipe(q, [o, m(.33), m(.66), m(.88)], .0045, 3, 3, { hint: [cos(g), 0, -sin(g)] }); pipe(q, [m(.965), e], .0045, 1, 3, { hint: [cos(g), 0, -sin(g)] }); }
  });
  part(k, STEEL, IRON, .82, q => { const s = at4(0, 4.735); for (const [i, g] of GUYS.entries()) { const o = [s[0] + sin(g) * .06, 4.735, s[2] + cos(g) * .06], e = [sin(g) * GUYR, .13, cos(g) * GUYR], m = u => o.map((v, i) => lerp(v, e[i], u) - (i === 1 ? .045 * sin(u * PI) : 0)), c = cos(g), d = sin(g); for (const w of [-.011, .011]) bar(q, m(.875).map((v, i) => v + [c, 0, -d][i] * w), m(.968).map((v, i) => v + [c, 0, -d][i] * w), .007, .006, .001, { hint: [c, 0, -d] });
    const f = .28, L = [[.02, .02], [-.025, .02], [-.025, .014], [.014, .014], [.014, -.025], [.02, -.025]].map(([a, b]) => [a, b]); q.add(lead([[e[0] - d * .16, -.34, e[2] - c * .16], [e[0] + d * .025, .19, e[2] + c * .025]], L, 1, { hint: [c, 0, -d] }), W); } });
  // solar panel on two bent straps, turned to where the sun is most of the day
  const PC = at4(.22, 3.42, .02), turn = [0, PI / 2 - .5, 0]; const plate = (q, f) => { const h = kit(); f(h); const g = h.geo(); g.rotateX(-.72); q.add(g, W, ...PC, 0, turn[1], 0); };       // face +z of the plate leans back, then turns
  part(k, STEEL, aged('#6c6a62', '#85827a', 7, .1), .2, q => plate(q, h => { for (const s of [-1, 1]) { block(h, .6, .022, .03, 0, s * .2, 0, 0, 0, 0, .003); block(h, .022, .4, .03, s * .29, 0, 0, 0, 0, 0, .003); } block(h, .57, .39, .006, 0, 0, -.008, 0, 0, 0, .001); }));
  part(k, DULL, (p, n) => mix('#121a28', '#3d3f3c', .06 + n3(p.x * 5, p.y * 5, p.z * 5, 3) * .75 * smooth(3.6, 3.2, p.y) + n3(p.x * 13, p.y * 13, p.z * 13) * .25), .8, q => plate(q, h => { for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) h.add(new T.PlaneGeometry(.134, .119), W, (i - 1.5) * .139, (j - 1) * .124, .0065); }));
  part(k, STEEL, IRON, .6, q => { const c = at4(0, 3.32), d = at4(0, 3.02), f = V(sin(turn[1]), 0, cos(turn[1])); bar(q, [c[0] + f.x * .02, 3.32, c[2] + f.z * .02], [PC[0] + f.x * -.02, PC[1] + .035, PC[2] - f.z * .02], .03, .006, .001, { hint: [0, 1, .2] }); bar(q, [d[0] + f.x * .02, 3.02, d[2] + f.z * .02], [PC[0] + f.x * .09, PC[1] - .085, PC[2] + f.z * .09], .03, .006, .001, { hint: [0, 1, .2] }); });
  // the battery stands on the drum, strapped to the pipe
  const bx = [.155, .905, .035]; part(k, DULL, (p, n) => mix('#1b1a19', '#4b443b', n3(p.x * 9, p.y * 9, p.z * 9) * .5 + max(0, n.y) * .45), .1, q => { block(q, .165, .165, .245, ...bx, .03, .12, .0, .012); block(q, .172, .03, .252, bx[0], bx[1] + .094, bx[2], .03, .12, 0, .008); for (let i = 0; i < 5; i++) q.add(new T.ConeGeometry(.016, .014, 6, 1, true), W, bx[0] + .01, bx[1] + .115, bx[2] - .08 + i * .04); });
  part(k, STEEL, '#7a766c', .5, q => { for (const z of [-.09, .09]) { q.cyl(.009, .01, .03, W, bx[0] - .05, bx[1] + .122, bx[2] + z, 0, 0, 0, 7); block(q, .03, .012, .02, bx[0] - .05, bx[1] + .127, bx[2] + z); } });
  part(k, DULL, (p) => mix('#6b5a38', '#8d7f5e', n3(p.x * 20, p.y * 20, p.z * 20)), .1, q => { const y = .935, c = [[-.043, -.004], [-.03, -.03], [.052, -.084], [.226, -.104], [.260, .151], [.084, .175], [-.022, .034], [-.043, -.004]]; q.add(flat(loft(c.map(([x, z], i) => { const f = [x - .11, z - .035], l = hypot(...f) / .004, h = i === 1 ? .004 : 0; return [[x, y - .014 + h, z], [x + f[0] / l, y - .014 + h, z + f[1] / l], [x + f[0] / l, y + .014 + h, z + f[1] / l], [x, y + .014 + h, z]]; }), 0)), W); block(q, .014, .042, .055, .251, y, .06, 0, .12, 0, .003); });
  // cables: battery to panel, up the pole in loose turns, along the arm to both lamps
  part(k, DULL, RUBBER, .1, q => {
    const w = []; for (let i = 0; i <= 18; i++) { const y = lerp(1.15, 5.5, i / 18), a = y * 2.1, r = (y < 4.1 ? .046 : .034) + (i % 3 === 1 ? .012 : 0) + ([1, 11].includes(i) ? .01 : 0); w.push(at4(sin(a) * r, y, cos(a) * r)); }
    const e = [ARM(.3), ARM(.5), ARM(.64)].map(([x, y, z], i) => [x, y - .034 - (i === 1 ? .035 : 0), z]); q.add(lead([[bx[0] - .05, bx[1] + .135, bx[2] + .09], [.1, 1.13, .1], [.07, 1.12, .06], ...w, at4(-.05, 5.56, .05), ...e], round(.0075, 3), 34, { hint: [.31, .05, .95] }), W);
    pipe(q, [e[2], [-1.13, 5.745, .055], [-1.178, 5.695, .03]], .006, 3, 3); pipe(q, [e[2], ARM(.78).map((v, i) => i === 1 ? v - .05 : v), [-1.57, 5.80, .055], [-1.66, 5.775, .035]], .006, 7, 3); pipe(q, [[PC[0], PC[1] - .06, PC[2]], [.14, 3.18, .02], at4(.05, 3.1, .03), at4(.045, 2.85, .02)], .005, 5, 3);
  });
  part(k, DULL, (p) => mix('#3a3a38', '#6d6a60', n3(p.x * 30, p.y * 12, p.z * 30)), .1, q => { for (const [y, r] of [[1.35, .049], [2.35, .049], [3.55, .049], [4.95, .037]]) { const [x, , z] = at4(0, y); q.lathe([[r, -.025], [r + .008, -.018], [r, .026]], W, x, y, z, .05, 0, .04, 8); } for (const u of [.42, .8]) { const a = ARM(u); q.cyl(.031, .031, .045, W, a[0], a[1] - .006, a[2], 0, 0, PI / 2 - .13, 9); } });
  headlamp(k, RL, 1, '#4c4f4a'); headlamp(k, RS, .74, '#5b4a35');
  for (const [o, s] of [[RL, 1], [RS, .74]]) part(k, STEEL, IRON, .75, q => { const u = clamp((ARM(0)[0] - o.p[0]) / (ARM(0)[0] - ARM(1)[0])), a = ARM(u), r = .128 * s, y = o.p[1] + .035 * s; q.add(lead([[o.p[0], y, o.p[2] - r], [o.p[0] + .004, y + .06 * s, o.p[2] - r - .002], [a[0], a[1] - .05, a[2] - .09 * s], [a[0], a[1] - .034, a[2]], [a[0], a[1] - .05, a[2] + .06 * s], [o.p[0] + .004, y + .06 * s, o.p[2] + r + .002], [o.p[0], y, o.p[2] + r]], [[.0025, .015], [-.0025, .015], [-.0025, -.015], [.0025, -.015]], 10, { hint: [1, 0, 0], cap: 3 }), W); for (const m of [-1, 1]) bolt(q, o.p[0], y, o.p[2] + m * (r + .003), m * PI / 2, 0, 0, .009, .018);  });
}
const GUYS = [PI / 2 + .12, PI / 2 + 2.2, PI / 2 - 2.05], GUYR = 1.3;
function headlamp(k, o, s, paint) {                                     // looks down along its own -y. A steel bowl, a chromed ring gone dull, a ribbed glass
  part(k, PAINT, (p, n) => mix(paint, '#7d796d', n3(p.x * 12, p.y * 12, p.z * 12) * .55).lerp(_b.set(DUST), max(0, n.y) * .3), .52, q => seat(q, o, h => { h.lathe([[.112, -.012], [.112, .02], [.092, .068], [.05, .1], [.028, .108], [0, .124]].map(([r, y]) => [r * s, y * s]), W, 0, 0, 0, 0, 0, 0, 16); }));
  part(k, STEEL, '#8d897d', .3, q => seat(q, o, h => { h.lathe([[.1, -.026], [.11, -.031], [.122, -.014], [.112, .008]].map(([r, y]) => [r * s, y * s]), W, 0, 0, 0, 0, 0, 0, 16); block(h, .018 * s, .02 * s, .03 * s, -.122 * s, -.012 * s, 0); }));
  part(k, DULL, (p, n) => mix('#3b3a34', '#7a7464', .2 + n3(p.x * 14, p.z * 14, 2) * .6), .8, q => seat(q, o, h => h.lathe(eye(s, 0), W, 0, 0, 0, 0, 0, 0, 16)));
}
const eye = (s, d) => [[0, -.047], [.04, -.043], [.078, -.034], [.104, -.02]].map(([r, y]) => [r * s, y * s - d]);

/* ---------- what the world asks for ---------- */
const GLOW = '#ffe2ae', PALE = '#f3f1d6', AMBER = '#ffd08a', down = (o, y) => spot(o, 0, y, 0), r3 = l => l.map(v => Math.round(v * 1000) / 1000);
const wb = r3(V(0, -.13, 0).applyEuler(new T.Euler(0, 0, dishTilt)).add(V(...DISH)).toArray()), sb = r3(V(BELLY, -.12, 0).applyEuler(new T.Euler(0, 0, headTilt)).add(V(...HEAD)).toArray()), tb = [LEFT, RIGHT].map(o => r3(spot(o, 0, -.04, -.036))), rb = [RL, RS].map(o => r3(down(o, -.06)));
export const STREET = {
  lampwood: { build: lampwood, at: wb, bulbs: [wb], post: [.32, 7.3, .32], lens(k) { const h = kit(); h.lathe(grown(BULB, .0025), GLOW, 0, -.055, 0, 0, 0, 0, 12); k.add(h.geo(), GLOW, ...DISH, 0, 0, dishTilt); } },
  lampsteel: { build: lampsteel, at: sb, bulbs: [sb], post: [.24, 7.2, .24], lens(k) { const h = kit(); h.add(new T.SphereGeometry(1, 16, 6, 0, TAU, PI / 2, PI / 2), AMBER, BELLY, -.033, 0, 0, 0, 0, [.1295, .0795, .1295]); k.add(h.geo(), AMBER, ...HEAD, 0, 0, headTilt); } },
  lampstone: { build: lampstone, at: tb[0], bulbs: tb, post: [.28, 6.5, .28], lens(k) { for (const o of [LEFT, RIGHT]) { const h = kit(); h.cyl(.0185, .0185, TL - .094, PALE, 0, -.004, -.036, 0, 0, PI / 2, 9); k.add(h.geo(), PALE, ...o.p, o.rx, 0, o.rz); } } },
  lamprig: { build: lamprig, at: rb[0], bulbs: rb, post: [.6, .87, .6], lens(k) { for (const [o, s] of [[RL, 1], [RS, .74]]) { const h = kit(); h.lathe(eye(s, .0025), GLOW, 0, 0, 0, 0, 0, 0, 16); k.add(h.geo(), GLOW, ...o.p, o.rx, 0, o.rz); } } },
};

/* ---------- the skin. nature.js makes M.street with it, inside the same wet, snow and rising as everything else ---------- */
const OWN = ['rusty', 'chips', 'steel', 'skin'];                       // stain, road and earth come with the ground's own
export const streetU = GRIT ? texU(...OWN) : {}, streetDecl = 'varying vec3 vSn;' + (GRIT ? OWN.map(n => `uniform sampler2D t_${n};`).join('') + '\n#define ST(t,s) (texture2D(t,vLp.zy*(s)).rgb*hq.x+texture2D(t,vLp.xz*(s)+.37).rgb*hq.y+texture2D(t,vLp.xy*(s)+.71).rgb*hq.z)\n' : '');
export const streetGLSL = GRIT ? `{vec3 hq=pow(abs(normalize(vSn)),vec3(5.));hq/=hq.x+hq.y+hq.z;float kd=floor(vColor.a),wr=fract(vColor.a),side=1.-hq.y,ac=abs(vSn.x)>abs(vSn.z)?vLp.z:vLp.x;vec3 b=diffuseColor.rgb,st=dt(ST(t_stain,.83));float big=lm(ST(t_stain,.31)),run=smoothstep(.47,.66,texture2D(t_stain,vec2(ac*2.6+.2,vLp.y*.13)).g)*side;
  if(kd<1.5){vec3 ch=ST(t_chips,1.3);float f=lm(ch)*.8+(big-.5)*.9+(lm(ST(t_steel,2.1))-.5)*.35,th=mix(.12,.88,wr),bare=smoothstep(th+.035,th-.035,f),rim=smoothstep(th+.13,th+.03,f)*(1.-bare);vec3 rr=cl(ST(t_rusty,1.7));
    vec3 p=mix(vec3(lm(b)),b,.9)*mix(vec3(1.),st,.8)*mix(.78,1.08,lm(ch));p*=mix(vec3(1.),vec3(.60,.50,.42),run*.7);p=mix(p,p*vec3(.62,.44,.32),rim*.75);b=mix(p,mix(vec3(lm(rr)),rr,.72)*vec3(.98,.90,.84)*1.05,bare);}
  else if(kd<2.5){vec3 s=dt(ST(t_steel,2.3)),rr=cl(ST(t_rusty,2.1));float k=smoothstep(.10,.30,rr.r-rr.b+(wr-.5)*.42);vec3 ru=mix(vec3(lm(rr)),rr,.74)*vec3(.95,.86,.80);b=mix(b*s*.86,ru*(.75+.5*lm(st)),k*.86);b*=mix(1.,.72,run*.6);}
  else if(kd<3.5){float g=texture2D(t_skin,vec2(ac*2.9,vLp.y*.17)).g,g2=texture2D(t_stain,vec2(ac*7.3+.4,vLp.y*.33)).g,cr=smoothstep(.40,.30,texture2D(t_stain,vec2(ac*4.1,vLp.y*.09+.6)).g);b*=dt(vec3(g)).r*mix(1.,dt(vec3(g2)).r,.8)*mix(vec3(1.),st,.35);b=mix(b,b*.30,cr*side);b=mix(b,b*.55,run*.35);}
  else if(kd<4.5){vec3 gr=dt(ST(t_road,1.9)),e=dt(ST(t_earth,.9));b*=mix(vec3(1.),st,.85)*mix(vec3(1.),gr,mix(.30,.85,smoothstep(.2,.7,wr)))*mix(vec3(1.),e,smoothstep(.2,.7,wr)*.8);b*=mix(vec3(1.),vec3(.56,.51,.46),run*.8);float pit=smoothstep(.36,.28,lm(ST(t_stain,3.7)));b*=1.-pit*.5;b*=mix(.70,1.06,smoothstep(.36,.60,big));}
  else{b*=mix(vec3(1.),st,.6);if(wr>.6)b=mix(b,vec3(.52,.55,.52),pow(1.-abs(dot(normalize(vWn),normalize(cameraPosition-vWp))),3.)*.6);}
  float dust=smoothstep(.55,.95,normalize(vWn).y)*.40*smoothstep(.35,.6,big)+.42*smoothstep(.55,.0,vLp.y+(big-.5)*1.2);b=mix(b,vec3(.30,.235,.16)*st,dust*step(kd,4.9)+dust*.4*step(4.9,kd));diffuseColor.rgb=b;}` : '';
