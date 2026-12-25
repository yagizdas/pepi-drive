// The new dawdler: somebody who walked this road until long after they should have stopped. Built from cross-sections, not balls.
import * as T from 'three';
import { kit, PI, TAU, clamp, lerp, smooth, fbm, vnoise, hash } from '../lib.js';
const v = new T.Vector3(), cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
const cache = {}, col = h => cache[h] ||= new T.Color(h), out = new T.Color();
// rings: [x, y, z, half width, half depth]; push(p, angle, t) moves a point; keep(p) false tears it out
export function loft(rings, { n = 14, m = 4, push, keep, cap = true } = {}) {
  const R = rings.length - 1, rows = R * m, P = [], I = [], at = i => rings[clamp(i, 0, R)];
  for (let i = 0; i <= rows; i++) { const j = Math.min(R - 1, Math.floor(i / m)), t = i / m - j, q = k => cr(at(j - 1)[k], at(j)[k], at(j + 1)[k], at(j + 2)[k], t), [x, y, z, w, d] = [q(0), q(1), q(2), q(3), q(4)]; for (let a = 0; a < n; a++) { const A = a / n * TAU; v.set(x + Math.sin(A) * w, y, z + Math.cos(A) * d); push?.(v, A, i / rows, w, d); P.push(v.x, v.y, v.z); } }
  const up = rings[0][1] < rings[R][1], tri = (a, b, c) => { if (keep) { v.set((P[a * 3] + P[b * 3] + P[c * 3]) / 3, (P[a * 3 + 1] + P[b * 3 + 1] + P[c * 3 + 1]) / 3, (P[a * 3 + 2] + P[b * 3 + 2] + P[c * 3 + 2]) / 3); if (!keep(v)) return; } up ? I.push(a, b, c) : I.push(a, c, b); };
  for (let i = 0; i < rows; i++) for (let a = 0; a < n; a++) { const b = (a + 1) % n, p = i * n + a, q = i * n + b; tri(p, q, p + n); tri(q, q + n, p + n); }
  if (cap && !keep) for (const i of [0, rows]) { const c = P.length / 3; let x = 0, y = 0, z = 0; for (let a = 0; a < n; a++) { x += P[(i * n + a) * 3]; y += P[(i * n + a) * 3 + 1]; z += P[(i * n + a) * 3 + 2]; } P.push(x / n, y / n, z / n); for (let a = 0; a < n; a++) { const b = (a + 1) % n; i ? tri(i * n + a, i * n + b, c) : tri(b, a, c); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
export const bell = (x, s) => Math.exp(-x * x / (s * s));
// a skull with very little left on it; u = direction from the middle of the head
function face(p) {
  const { x, y, z } = p, ax = Math.abs(x), f = smooth(-.1, .5, z); let w = 1 - .30 * smooth(-.05, -.95, y), d = 1 - .08 * smooth(0, -1, y), r = 0;
  r -= .30 * bell(ax - .36, .19) * bell(y - .05, .17) * f; r += .10 * bell(y - .27, .09) * smooth(.75, .5, ax) * f; r += .10 * bell(ax - .52, .16) * bell(y + .20, .12) * f; r -= .15 * bell(ax - .50, .17) * bell(y + .50, .17) * smooth(-.3, .3, z); r -= .07 * bell(ax - .85, .2) * bell(y - .25, .22);
  r += .21 * bell(x, .10) * bell(y + .12, .17) * f; r -= .16 * bell(ax - .055, .055) * bell(y + .30, .06) * f; r += .05 * bell(y + .62, .12) * bell(x, .3) * f;
  p.multiplyScalar(1 + r); p.x *= .083 * w; p.y *= .124; p.z *= .104 * d; return p;
}
const pal = { skin: '#9c8168', dark: '#4d3528', raw: '#4a1812', shirt: '#6e6250', shirt2: '#3a3026', jean: '#42434a', jean2: '#25241f', scarf: '#7c2a1d', boot: '#2f241c', rub: '#24211f', strap: '#4a2e1c', hair: '#1f1814', tarp: '#4d5344', jute: '#80684a', coat: '#3b342d', bone: '#93794c' };
const mix = (a, b, k) => out.copy(col(a)).lerp(col(b), clamp(k)), blot = (p, f, s) => fbm(p.x * f + p.z * f * .7 + 30, p.y * f - p.z * f * .4 + 30, s, 3);
const fleshOf = (skin = pal.skin, f = 1) => p => { const b = blot(p, 9 * f, 7), r = blot(p, 16 * f, 21); mix(skin, pal.dark, smooth(.36, .60, b) * .95); return r > .56 ? out.lerp(col(pal.raw), smooth(.56, .64, r) * .8) : out; }, flesh = fleshOf();
const rag = (a, b, s) => p => mix(a, b, smooth(.36, .64, blot(p, 7, s))), shirt = rag(pal.shirt, pal.shirt2, 3), jean = rag(pal.jean, pal.jean2, 5), scarf = rag(pal.scarf, pal.shirt2, 9), toothy = p => mix(pal.bone, '#3a2214', smooth(-.001, .006, p.y) * .8 + smooth(.45, .7, blot(p, 60, 2)) * .5);
const folds = (k, f, s) => (p, a) => { const h = (Math.sin(p.y * f + Math.sin(a * 2 + s) * 1.7 + a) * .5 + vnoise(Math.cos(a) * 2 + 9, p.y * 13 + Math.sin(a) * 2, s) - .5) * k; p.x += Math.sin(a) * h; p.z += Math.cos(a) * h; };
const n = k => k, m = k => k, S = 1, SKIN = 1, RUST = 2, RUBBER = 3, both = f => { f(1); f(-1); };
export const seat = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(s, s, s));
// a limb that may run in any direction: points [x, y, z, radius]; push(p, angle, t) and keep as above
const _t = new T.Vector3(), _u = new T.Vector3(), _w = new T.Vector3(), _o = new T.Vector3();
export function stick(pts, { n = 12, seg = 4, push, keep, flat = 1 } = {}) {
  const cv = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], p[1], p[2]))), R = pts.length - 1, rows = R * seg, P = [], I = []; _u.set(0, 0, 1);
  for (let i = 0; i <= rows; i++) { const t = i / rows, j = Math.min(R - 1, Math.floor(t * R)), f = t * R - j, r = Math.max(.001, cr(pts[Math.max(0, j - 1)][3], pts[j][3], pts[j + 1][3], pts[Math.min(R, j + 2)][3], f)); cv.getPoint(t, _o); cv.getTangent(t, _t); if (Math.abs(_u.dot(_t)) > .95) _u.set(1, 0, 0); _u.addScaledVector(_t, -_u.dot(_t)).normalize(); _w.crossVectors(_t, _u); for (let a = 0; a < n; a++) { const A = a / n * TAU, q = r + (push?.(A, t, _o) || 0); v.copy(_o).addScaledVector(_w, Math.sin(A) * q * flat).addScaledVector(_u, Math.cos(A) * q); P.push(v.x, v.y, v.z); } }
  const tri = (a, b, c) => { if (keep) { v.set((P[a * 3] + P[b * 3] + P[c * 3]) / 3, (P[a * 3 + 1] + P[b * 3 + 1] + P[c * 3 + 1]) / 3, (P[a * 3 + 2] + P[b * 3 + 2] + P[c * 3 + 2]) / 3); if (!keep(v)) return; } I.push(a, b, c); };
  for (let i = 0; i < rows; i++) for (let a = 0; a < n; a++) { const b = (a + 1) % n, p = i * n + a, q = i * n + b; tri(p, q, p + n); tri(q, q + n, p + n); }
  if (!keep) for (const i of [0, rows]) { const c = P.length / 3, e = pts[i ? R : 0]; P.push(e[0], e[1], e[2]); for (let a = 0; a < n; a++) { const b = (a + 1) % n; i ? tri(i * n + a, i * n + b, c) : tri(b, a, c); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const meat = (k, s) => (A, t, o) => (vnoise(Math.cos(A) * 2 + 9, t * 7 + Math.sin(A) * 2, s) - .5) * k, wrapped = (k, f) => (A, t) => Math.sin(t * f + A) * k;
const put = (part, bone, M, fn, lum, shine, mtl) => part(bone, k => { const h = kit(); fn(h); const g = h.geo(); g.applyMatrix4(M); k.raw(g); }, lum, shine, mtl);
const tyre = (k, R, t, ...at) => { const g = new T.TorusGeometry(R, t, 10, 34), p = g.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const h = Math.hypot(v.x, v.y), a = Math.atan2(v.y, v.x), o = h - R; if (o > t * .55) { const q = Math.sin(a * 17) > 0 ? 1 : .94; p.setXY(i, v.x * q, v.y * q); } p.setZ(i, v.z * 1.12); } g.computeVertexNormals(); return k.add(g, q => { const h = Math.hypot(q.x, q.y); return h > R + t * .5 ? (Math.sin(Math.atan2(q.y, q.x) * 17) > 0 ? '#2b2825' : '#141211') : mix('#2a2725', '#5b4a36', smooth(.4, .7, blot(q, 8, 4))); }, ...at); };
const chain = (k, pts, c = '#6d635a') => { const cv = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))), N = Math.max(2, Math.round(cv.getLength() / .042)); for (let i = 0; i <= N; i++) { const p = cv.getPoint(i / N), t = cv.getTangent(i / N); k.torus(.022, .0065, c, p.x, p.y, p.z, Math.atan2(t.y, Math.hypot(t.x, t.z)) + (i % 2) * PI / 2, Math.atan2(t.x, t.z) + PI / 2, 0, 9); } };

/* a head round the origin, looking along +z. o: hair, goggles, noEyes, skin */
function headOn(part, B, M, o = {}) {
  const { HEAD, JAW } = B, H = [0, 0, 0], flesh = fleshOf(o.skin);
  const sk = (yes, up) => { const g = new T.SphereGeometry(1, n(46), n(38)), p = g.attributes.position, I = g.index.array, J = [], u = []; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); u.push(v.clone()); face(v); p.setXYZ(i, v.x, v.y, v.z); } for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [u[I[i]], u[I[i + 1]], u[I[i + 2]]]; if (yes((a.y + b.y + c.y) / 3, (a.z + b.z + c.z) / 3)) J.push(I[i], I[i + 1], I[i + 2]); } g.setIndex(J); g.computeVertexNormals(); return g; };
  const cut = z => z > .05 ? -.47 : -.47 + (z - .05) * .55;
  const skull = p => { flesh(p); const x = Math.abs(p.x) / .083, y = p.y / .124, z = p.z / .104, f = z > .2 ? 1 : 0; const sock = f * bell(x - .36, .22) * bell(y - .05, .19); out.lerp(col('#120b09'), clamp(sock * 1.35)); out.lerp(col('#160c0a'), clamp(f * bell(x - .05, .07) * bell(y + .30, .07) * 1.2)); out.lerp(col(pal.raw), f * .8 * bell(y + .50, .10) * smooth(.75, .3, x)); out.lerp(col(pal.dark), .55 * f * bell(x - .5, .16) * bell(y + .45, .16)); if (y > .52 + .25 * fbm(p.x * 40 + 9, p.z * 40 + 9, 4, 2) - (z < 0 ? .75 : 0)) out.lerp(col(pal.hair), .85); return out; };
  put(part, HEAD, M, k => { k.add(sk((y, z) => y > cut(z)), skull, ...H); for (const s of [-1, 1]) k.add(loft([[s * .080, -.045, -.004, .007, .012], [s * .090, -.01, -.010, .010, .020], [s * .092, .025, -.016, .008, .018]], { n: 7, m: 2 }), flesh, ...H); }, 0, 0, SKIN);
  put(part, HEAD, M, k => {
    k.ball(.052, '#0d0706', H[0], H[1] - .070, H[2] + .030, [1, .7, 1.05], 10);                 // the hole behind the teeth
    for (let i = -4; i < 5; i++) if (i !== 2) { const a = i * .165; k.box(.0072, .010 + hash(i + 9, 3) * .006, .006, toothy, Math.sin(a) * .050, H[1] - .064 - hash(i + 9, 3) * .002, H[2] + .026 + Math.cos(a) * .056, 0, a, (hash(i + 9, 1) - .5) * .35); }
    if (!o.bald) for (let i = 0; i < 17; i++) { const a = PI * (.50 + i * .062), r = .078; k.add(loft([[Math.sin(a) * r, H[1] + .07, H[2] + Math.cos(a) * .09, .008, .006], [Math.sin(a) * (r + .006), H[1] + .0, H[2] + Math.cos(a) * .104, .007, .004], [Math.sin(a) * (r + .004 + hash(i, 8) * .010), H[1] - .04 - hash(i, 5) * .06, H[2] + Math.cos(a) * .112, .004, .003]], { n: 5, m: m(3) }), pal.hair); }
  }, 0, 0, SKIN);
  if (o.goggles) put(part, HEAD, M, k => {
    // goggles pushed up on the forehead
    k.add(loft([[0, H[1] + .040, H[2] - .004, .090, .112], [0, H[1] + .066, H[2] - .004, .084, .106]], { n: n(24), m: 1 }), pal.strap); for (const s of [-1, 1]) { k.cyl(.030, .034, .028, '#5a5148', s * .037, H[1] + .060, H[2] + .100, PI / 2 - .28, s * .30, 0, n(14)); k.cyl(.024, .024, .006, '#1d2320', s * .041, H[1] + .064, H[2] + .115, PI / 2 - .28, s * .30, 0, n(12)); }
  });
  if (!o.noEyes) for (const s of [-1, 1]) put(part, HEAD, M, k => k.ball(s > 0 ? .0105 : .0085, '#b9a877', H[0] + s * .030, H[1] + .004, H[2] + .0665, 1, 8), .35);
  put(part, JAW, M, k => k.add(sk((y, z) => y <= cut(z) && z > -.55), skull, ...H), 0, 0, SKIN);
  put(part, JAW, M, k => { for (let i = -3; i < 4; i++) if (i !== -1) { const a = i * .19; k.box(.0066, .009 + hash(i + 9, 7) * .006, .006, toothy, Math.sin(a) * .043, H[1] - .084, H[2] + .027 + Math.cos(a) * .050, 0, a, (hash(i + 9, 2) - .5) * .4); } }, 0, 0, SKIN);
}

export function corpse(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR } = B;

  /* trunk */
  part(CHEST, k => {
    k.add(loft([[0, .96, .0, .118, .082], [0, 1.06, .005, .112, .074], [0, 1.16, .0, .140, .096], [0, 1.27, -.008, .168, .114], [0, 1.37, -.012, .170, .104], [0, 1.43, -.004, .125, .078], [0, 1.47, .012, .062, .058]], { n: n(30), m: m(5), push: (p, a) => { const f = Math.cos(a), s = Math.abs(Math.sin(a)); if (p.y > 1.12 && p.y < 1.40) { const r = Math.sin((p.y + s * .05) * 128) * .0065 * smooth(1.12, 1.18, p.y) * smooth(1.40, 1.36, p.y) * smooth(.05, .5, s + .25); p.x += Math.sin(a) * r; p.z += f * r; } if (f > 0) p.z -= .02 * bell(p.x, .03) * smooth(1.08, 1.2, p.y) * smooth(1.42, 1.3, p.y) * f; p.z += f > .2 ? .012 * bell(p.y - 1.415 - s * .02, .012) : 0; } }), p => { flesh(p); const r = Math.sin((p.y + .04) * 128); return p.y > 1.13 && p.y < 1.39 && r < -.2 ? out.multiplyScalar(.62) : out; });
    k.add(loft([[0, 1.42, .005, .064, .060], [0, 1.50, .035, .047, .048], [0, 1.57, .068, .046, .050]], { n: n(14), m: m(4), push: (p, a) => { const t = .006 * (bell(Math.abs(a - PI) - 2.5, .22)); p.x += Math.sin(a) * t; p.z += Math.cos(a) * t; } }), flesh);
  }, 0, 0, S);
  part(CHEST, k => {
    k.add(loft([[0, .985, 0, .146, .108], [0, 1.08, .002, .146, .104], [0, 1.18, -.002, .162, .114], [0, 1.29, -.01, .184, .128], [0, 1.385, -.014, .190, .116], [0, 1.44, -.008, .146, .090]], { n: n(34), m: m(6), push: folds(.013, 38, 4), keep: p => blot(p, 8.5, 13) < .60 - (p.x < -.02 && p.z > 0 ? .115 : 0) && !(p.z > .04 && Math.abs(p.x) < .022 + (1.44 - p.y) * .05) }), shirt);
    // scarf round the neck, one end hanging
    k.add(loft([[0, 1.425, .012, .092, .088], [0, 1.445, .016, .116, .110], [.003, 1.475, .022, .108, .104], [0, 1.50, .032, .080, .080]], { n: n(22), m: m(4), push: folds(.018, 70, 2) }), scarf);
    k.add(loft([[.05, 1.45, .115, .034, .012], [.062, 1.36, .135, .040, .009], [.055, 1.27, .138, .036, .008], [.066, 1.19, .132, .030, .006]], { n: n(8), m: m(4), push: folds(.008, 45, 6) }), scarf);
    k.add(loft([[-.16, 1.40, .07, .02, .008], [-.05, 1.28, .128, .022, .008], [.06, 1.15, .118, .022, .008], [.13, 1.03, .085, .02, .008]], { n: 6, m: m(5) }), pal.strap); k.box(.034, .044, .012, pal.shirt, .0, 1.222, .14, -.1, 0, .7);
  });
  // half a tyre as a shoulder guard
  part(ARML, k => { const g = new T.TorusGeometry(.098, .036, 7, n(18), PI * 1.15), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) * 1.7); g.computeVertexNormals(); k.add(g, q => Math.sin(Math.atan2(q.y, q.x) * 26) > .3 ? '#151312' : pal.rub, .225, 1.375, -.005, 0, .12, -.75); k.add(loft([[.20, 1.44, .03, .05, .014], [.255, 1.38, .06, .05, .012]], { n: 6, m: 2 }), pal.strap); });
  part(HIPS, k => {
    k.add(loft([[0, .83, .0, .150, .100], [0, .90, .0, .158, .112], [0, .98, .0, .140, .100], [0, 1.02, .0, .128, .092]], { n: n(26), m: m(4), push: folds(.008, 40, 8) }), jean);
    k.add(loft([[0, .985, .0, .149, .108], [0, 1.02, .0, .146, .104]], { n: n(24), m: 1 }), pal.strap); k.box(.06, .046, .014, '#9a8a66', .02, 1.0, .110, 0, .1, .1);
    // what is left of a long coat
    k.add(loft([[0, 1.03, .0, .150, .112], [0, .90, -.004, .178, .130], [0, .74, -.012, .196, .146], [0, .52, -.03, .206, .160]], { n: n(40), m: m(7), push: folds(.026, 9, 11), keep: p => { const a = Math.atan2(p.x, p.z); return Math.abs(a) > .75 && p.y > .54 + .34 * vnoise(a * 4.2 + 20, 3, 17) && blot(p, 8, 31) < .60; } }), shirt);
    k.ball(.045, pal.boot, -.165, .93, .03, [.8, 1.1, .9], 8);
  });

  headOn(part, B, seat(0, 1.665, .115), { goggles: 1 });

  /* arms and legs */
  for (const s of [1, -1]) {
    const L = s > 0, A = L ? ARML : ARMR, F = L ? HANDL : HANDR, G = L ? LEGL : LEGR, K = L ? FOOTL : FOOTR;
    part(A, k => k.add(loft([[s * .165, 1.415, -.005, .035, .045], [s * .200, 1.39, -.006, .048, .052], [s * .222, 1.30, -.008, .040, .042], [s * .236, 1.20, -.010, .034, .036], [s * .246, 1.11, -.006, .034, .035]], { n: n(14), m: m(4) }), flesh), 0, 0, S);
    part(A, k => k.add(loft([[s * .160, 1.425, -.005, .046, .056], [s * .204, 1.40, -.006, .064, .068], [s * .226, 1.31, -.008, .058, .060], [s * .240, 1.21, -.010, .056, .056], [s * .250, 1.13, -.006, .060, .058]], { n: n(18), m: m(5), push: folds(.012, 60, 3 + s), keep: p => p.y > (L ? 1.13 : 1.27) + .07 * vnoise(Math.atan2(p.x - s * .23, p.z) * 3 + 9, 2, 6 + s) }), shirt));
    part(F, k => {
      k.add(loft([[s * .246, 1.12, -.006, .034, .035], [s * .251, 1.04, .006, .036, .033], [s * .256, .95, .022, .025, .024], [s * .258, .865, .034, .021, .018]], { n: n(14), m: m(4), push: (p, a) => { p.x += Math.sin(a) * .003 * Math.sin(a * 3 + p.y * 20); } }), flesh);
      k.add(loft([[s * .258, .872, .034, .021, .018], [s * .260, .835, .040, .024, .038], [s * .260, .790, .046, .020, .046], [s * .259, .765, .050, .014, .042]], { n: n(14), m: m(3) }), flesh);
      for (let i = 0; i < 4; i++) { const z = .084 - i * .024, c = .8 + hash(i, s + 5) * .5, l = [1, 1.1, 1.05, .85][i]; const p1 = [s * .260, .772, z], p2 = [s * (.264 - .004 * c), .772 - .040 * l, z + .006], p3 = [s * (.255 - .014 * c), .772 - .074 * l, z + .010], p4 = [s * (.240 - .018 * c), .772 - .098 * l, z + .012]; k.add(loft([[...p1, .0105, .0105], [...p2, .0092, .0095], [...p3, .0088, .0088], [...p4, .0045, .0055]], { n: n(8), m: m(3) }), q => { flesh(q); return q.y < .772 - .083 * l ? out.set('#1d1410') : out; }); }
      k.add(loft([[s * .252, .835, .070, .012, .012], [s * .240, .800, .098, .011, .011], [s * .230, .768, .108, .008, .008], [s * .224, .748, .110, .004, .005]], { n: n(8), m: m(3) }), flesh);
    }, 0, 0, S);
    if (!L) part(F, k => k.add(loft([[s * .252, 1.02, .010, .042, .039], [s * .255, .96, .020, .034, .032], [s * .258, .885, .031, .029, .027]], { n: n(14), m: m(6), push: folds(.006, 160, 5) }), rag('#7d6d52', pal.shirt2, 12)));
    part(G, k => k.add(loft([[s * .078, .90, .0, .086, .098], [s * .094, .78, .004, .082, .090], [s * .104, .64, .008, .068, .074], [s * .110, .50, .014, .062, .066], [s * .112, .455, .014, .060, .064]], { n: n(20), m: m(5), push: folds(.013, 34, 7 + s) }), jean));
    part(K, k => k.add(loft([[s * .112, .52, .014, .062, .066], [s * .114, .40, -.004, .070, .074], [s * .116, .27, -.012, .072, .074], [s * .118, .12, -.010, .076, .080]], { n: n(24), m: m(6), push: folds(.015, 40, 9 + s), keep: p => p.y > (L ? .14 : .22) + .13 * vnoise(Math.atan2(p.x - s * .115, p.z) * 3.4 + 9, 1, 12 + s) }), jean));
    part(K, k => k.add(loft([[s * .112, .48, .012, .046, .048], [s * .114, .36, -.010, .044, .050], [s * .116, .20, -.014, .030, .034], [s * .117, .08, -.012, .034, .040]], { n: n(14), m: m(3) }), flesh), 0, 0, S);
    if (L) part(K, k => { k.add(loft([[s * .117, .0, .045, .052, .125], [s * .117, .030, .043, .054, .124], [s * .117, .062, .030, .047, .104], [s * .117, .095, .000, .044, .064], [s * .117, .20, -.012, .050, .052], [s * .117, .235, -.012, .052, .054]], { n: n(20), m: m(4), push: folds(.004, 50, 3) }), pal.boot); k.add(loft([[s * .117, -.004, .045, .056, .130], [s * .117, .018, .045, .056, .130]], { n: n(20), m: 1 }), '#171311'); });
    else part(K, k => { k.add(loft([[s * .117, .0, .045, .042, .118], [s * .117, .026, .040, .042, .112], [s * .117, .055, .020, .036, .078], [s * .117, .10, -.010, .034, .042]], { n: n(18), m: m(4) }), flesh); for (let i = 0; i < 5; i++) k.ball(.0125 - i * .001, '#3a2820', s * (.092 + i * .013), .012, .158 - i * .010, [1, .9, 1.6], 6); }, 0, 0, S);
  }
}
export const CORPSE_RIG = { c: .9, pivot: [[0, .92, 0], [0, 1.0, 0], [0, 1.50, .035], [0, 1.655, .075], [.19, 1.40, -.005], [.246, 1.115, -.006], [-.19, 1.40, -.005], [-.246, 1.115, -.006], [.09, .88, 0], [.112, .49, .014], [-.09, .88, 0], [-.112, .49, .014], [0, 1.4, 0], [0, 0, 0]], head: [[0, 1.67, .12], [.27, .33, .30], [0, 0, .04]], chest: [[0, 1.22, 0], [.44, .48, .34], [.04, 0, 0]], foot: [[.117, .12, .03], [.17, .26, .32]] };

/* a hand round the wrist: fingers hang down -y, thumb towards +z, palm faces the body (-s x) */
function hand(part, bone, M, s, k0 = 1, fl = flesh) {
  put(part, bone, M, k => {
    k.add(loft([[0, .012, 0, .021, .020], [s * .002, -.030, .006, .024, .038], [s * .002, -.075, .012, .020, .046], [s * .001, -.100, .016, .014, .042]], { n: 12, m: 3 }), fl);
    for (let i = 0; i < 4; i++) { const z = .050 - i * .024, c = k0 * (.8 + hash(i, s + 5) * .5), l = [1, 1.1, 1.05, .85][i], g = loft([[s * .002, -.093, z, .0110, .0110], [s * (.006 - .004 * c), -.093 - .040 * l, z + .006, .0098, .0100], [s * (-.003 - .014 * c), -.093 - .074 * l, z + .010, .0092, .0092], [s * (-.018 - .018 * c), -.093 - .098 * l, z + .012, .0046, .0056]], { n: 8, m: 3 }); k.add(g, q => { fl(q); return q.y < -.093 - .083 * l ? out.set('#1d1410') : out; }); }
    k.add(loft([[s * -.006, -.030, .036, .012, .012], [s * -.018, -.065, .064, .011, .011], [s * -.028, -.097, .074, .008, .008], [s * -.034, -.117, .076, .004, .005]], { n: 8, m: 3 }), fl);
  }, 0, 0, SKIN);
}
const bare = (part, bone, s, x, z, k = 1) => put(part, bone, seat(x, 0, z, 0, s * .12, 0, k), h => { h.add(loft([[0, .0, .055, .042, .118], [0, .026, .050, .042, .112], [0, .055, .030, .036, .078], [0, .11, 0, .034, .042]], { n: 16, m: 4 }), flesh); for (let i = 0; i < 5; i++) h.ball(.0125 - i * .001, '#3a2820', s * (-.025 + i * .013), .012, .168 - i * .010, [1, .9, 1.6], 6); }, 0, 0, SKIN);
const boot = (part, bone, s, x, z, k = 1) => put(part, bone, seat(x, 0, z, 0, s * .12, 0, k), h => { h.add(loft([[0, .0, .055, .052, .125], [0, .030, .053, .054, .124], [0, .062, .040, .047, .104], [0, .095, .010, .044, .064], [0, .20, 0, .050, .052], [0, .235, 0, .052, .054]], { n: 18, m: 4, push: folds(.004, 50, 3) }), pal.boot); h.add(loft([[0, -.004, .055, .056, .130], [0, .018, .055, .056, .130]], { n: 18, m: 1 }), '#171311'); });
const tarp = rag(pal.tarp, '#2b2d25', 14), jute = rag(pal.jute, '#4b3a26', 15), coat = rag(pal.coat, '#1c1815', 16), pale = fleshOf('#a99077', .8), apron = rag('#4b3526', '#1e1410', 18);

/* crawls on all fours with everything bent the wrong way */
export function skitter(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR, EXTRA } = B, fl = fleshOf('#b09a86', .9), ribbed = p => { fl(p); return Math.sin(p.z * 118 + Math.abs(p.x) * 14) < -.25 && p.y < .60 ? out.multiplyScalar(.6) : out; };
  part(HIPS, k => { k.add(stick([[0, .43, -.56, .055], [0, .455, -.44, .105], [0, .475, -.30, .100], [0, .505, -.14, .070], [0, .52, -.02, .078]], { n: 18, seg: 4, flat: 1.15, push: meat(.02, 3) }), fl); for (let i = 0; i < 6; i++) k.ball(.017, '#b79f88', 0, .555 + Math.sin(i * .5) * .025, -.44 + i * .085, [1, .8, 1.3], 7); }, 0, 0, SKIN);
  part(HIPS, k => { k.add(stick([[0, .435, -.55, .075], [0, .455, -.45, .124], [0, .475, -.32, .118], [0, .50, -.22, .098]], { n: 24, seg: 5, flat: 1.15, push: wrapped(.006, 30), keep: p => p.z < -.26 + .10 * vnoise(p.x * 22 + 9, p.y * 22 + 9, 3) }), jean); k.add(stick([[.02, .45, -.52, .05], [.03, .33, -.66, .045], [.07, .16, -.76, .04], [.05, .02, -.90, .012]], { n: 6, seg: 5, flat: .25, push: wrapped(.01, 40) }), jean); });
  part(CHEST, k => { k.add(stick([[0, .515, -.06, .074], [0, .52, .04, .112], [0, .52, .16, .142], [0, .525, .27, .138], [0, .53, .35, .080]], { n: 26, seg: 6, flat: 1.2, push: (A, t, o) => Math.sin(o.z * 118) * .005 + (vnoise(Math.cos(A) * 2 + 9, t * 6, 3) - .5) * .012 }), ribbed); for (let i = 0; i < 6; i++) k.ball(.018, '#b79f88', 0, .612 + Math.sin(i * .55 + .6) * .045, .02 + i * .058, [1, .8, 1.3], 7); both(s => k.add(stick([[s * .05, .63, .22, .012], [s * .13, .625, .26, .022], [s * .155, .57, .25, .02]], { n: 7, seg: 3 }), fl)); k.add(stick([[0, .53, .33, .062], [0, .545, .40, .047], [0, .555, .45, .046]], { n: 12, seg: 3 }), fl); }, 0, 0, SKIN);
  part(CHEST, k => { chain(k, [[.10, .56, .33], [0, .46, .37], [-.10, .56, .33], [-.02, .62, .30], [.09, .59, .31]]); chain(k, [[0, .47, .37], [.02, .30, .38], [.04, .16, .36]]); }, 0, .5, RUST);
  headOn(part, B, seat(0, .565, .535, -.12, 0, .42, 1.06), { skin: '#b09a86' });
  part(HEAD, k => { for (let i = 0; i < 13; i++) { const a = -1.9 + i * .32, x = Math.sin(a) * .085, z = .50 - Math.cos(a) * .05, l = .18 + hash(i, 4) * .16; k.add(stick([[x * .7, .655, z, .012], [x * 1.25, .60, z, .011], [x * 1.4, .60 - l * .6, z + .01, .008], [x * 1.35, .60 - l, z + .02, .002]], { n: 5, seg: 3, flat: .5 }), pal.hair); } });
  part(EXTRA, k => k.box(.001, .001, .001, pal.dark, 0, .45, -.5));
  both(s => {
    const U = s > 0 ? ARML : ARMR, F = s > 0 ? HANDL : HANDR, G = s > 0 ? LEGL : LEGR, K = s > 0 ? FOOTL : FOOTR;
    part(U, k => k.add(stick([[s * .12, .52, .24, .050], [s * .20, .63, .245, .048], [s * .32, .79, .25, .034], [s * .42, .93, .26, .040]], { n: 12, push: meat(.014, 5) }), fl), 0, 0, SKIN);
    part(F, k => k.add(stick([[s * .42, .93, .26, .040], [s * .445, .78, .29, .042], [s * .48, .45, .37, .026], [s * .50, .105, .43, .021]], { n: 12, push: meat(.012, 6) }), fl), 0, 0, SKIN); hand(part, F, seat(s * .50, .085, .435, -1.35, 0, 0, 1.25), s, -.3, fl);
    part(G, k => k.add(stick([[s * .09, .47, -.36, .074], [s * .20, .64, -.42, .064], [s * .31, .84, -.50, .044], [s * .40, 1.0, -.56, .050]], { n: 12, push: meat(.016, 7) }), fl), 0, 0, SKIN);
    part(K, k => k.add(stick([[s * .40, 1.0, -.56, .048], [s * .43, .80, -.58, .050], [s * .475, .42, -.58, .028], [s * .50, .06, -.55, .026]], { n: 12, push: meat(.014, 8) }), fl), 0, 0, SKIN); bare(part, K, s, s * .50, -.55, 1.05);
    if (s > 0) part(K, k => k.add(stick([[.462, .52, -.58, .044], [.475, .42, -.58, .040], [.485, .30, -.572, .036]], { n: 12, seg: 7, push: wrapped(.004, 44) }), rag('#7d6d52', pal.shirt2, 12)));
  });
}

/* a slaughterhouse worker the size of a car, a door of rusted plate on the back, a welded mask */
export function heaver(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR } = B, fl = fleshOf('#96765f', .55), trews = rag('#3c3b3a', '#1d1c1a', 5);
  part(HIPS, k => { k.add(loft([[0, .66, 0, .32, .24], [0, .80, 0, .38, .30], [0, .95, .02, .38, .32], [0, 1.02, .03, .36, .31]], { n: 26, m: 4, push: folds(.02, 18, 3) }), trews); k.add(loft([[0, .955, .02, .395, .335], [0, 1.02, .025, .385, .335]], { n: 26, m: 1 }), pal.strap); });
  part(HIPS, k => { k.box(.17, .12, .03, '#a89070', 0, .985, .365); chain(k, [[-.36, .97, .16], [-.30, .80, .30], [-.08, .74, .38], [.12, .92, .37]]); }, 0, .5, RUST);
  part(HIPS, k => k.add(loft([[0, 1.02, .03, .375, .345], [0, .80, .04, .40, .36], [0, .50, .06, .38, .37], [0, .28, .07, .36, .36]], { n: 40, m: 6, push: folds(.03, 7, 21), keep: p => { const a = Math.atan2(p.x, p.z); return Math.abs(a) < .95 && p.y > .30 + .22 * vnoise(a * 5 + 9, 2, 6); } }), apron));
  part(CHEST, k => k.add(loft([[0, .96, .03, .35, .29], [0, 1.12, .06, .40, .35], [0, 1.30, .05, .46, .36], [0, 1.50, .03, .60, .39], [0, 1.70, .0, .68, .38], [0, 1.86, .0, .60, .32], [0, 1.97, .08, .36, .24], [0, 2.02, .16, .17, .16]], { n: 40, m: 5, push: (p, a) => { const f = Math.max(0, Math.cos(a)), x = Math.abs(p.x); p.z += f * (.05 * bell(x - .24, .17) * bell(p.y - 1.62, .15) - .035 * bell(p.x, .05) * bell(p.y - 1.55, .3) - .03 * bell(p.y - 1.43, .05) * smooth(.6, .3, x)); const q = (vnoise(Math.cos(a) * 3 + 9, p.y * 6 + Math.sin(a) * 3, 8) - .5) * .05; p.x += Math.sin(a) * q; p.z += Math.cos(a) * q; } }), p => { fl(p); const d = Math.abs(p.y - 1.42 - p.x * .55); return p.z > .1 && d < .014 && Math.abs(p.x) < .34 ? out.lerp(col(pal.raw), .85) : out; }), 0, 0, SKIN);
  part(CHEST, k => { k.add(loft([[0, 1.03, .05, .385, .345], [0, 1.18, .07, .42, .37], [0, 1.36, .06, .49, .38], [0, 1.50, .04, .60, .42]], { n: 40, m: 5, push: folds(.012, 14, 22), keep: p => { const a = Math.atan2(p.x, p.z); return Math.abs(a) < 1.0 - (p.y - 1.03) * 1.2 && p.y < 1.47; } }), apron); both(s => { k.add(stick([[s * .22, 1.46, .43, .035], [s * .34, 1.72, .38, .035], [s * .38, 1.93, .14, .035], [s * .40, 1.86, -.24, .035], [s * .42, 1.5, -.42, .035]], { n: 6, seg: 5, flat: .4 }), pal.strap); }); });
  // the plate: a bonnet, bent over the shoulders
  put(part, CHEST, seat(0, 1.60, -.50, -.10, 0, .05), k => { const g = new T.BoxGeometry(1.34, 1.22, .035, 14, 12, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, p.getZ(i) + x * x * .30 + (vnoise(x * 4 + 9, y * 4 + 9, 5) - .5) * .09); if (Math.abs(x) > .6 && y > .5) p.setY(i, y - .09); } g.computeVertexNormals(); k.add(g, q => mix('#c9bfae', '#8a6a50', smooth(.4, .6, blot(q, 3, 4)))); for (const y of [-.32, .30]) k.box(1.18, .07, .05, '#8d8378', 0, y, .06); both(s => { for (let i = 0; i < 4; i++) k.cyl(.02, .02, .05, '#b8ab98', s * .5, -.42 + i * .28, -.01 + .075, PI / 2, 0, 0, 7); }); for (let i = 0; i < 5; i++) k.cyl(.010, .014, .34 + hash(i, 3) * .22, '#6b625a', -.46 + i * .23, .66, -.0, -.14, 0, (hash(i, 7) - .5) * .5, 6); }, 0, .3, RUST);
  // the mask
  headOn(part, B, seat(0, 1.86, .47, .06, 0, 0, 1.55), { skin: '#96765f', bald: 1 });
  part(HEAD, k => k.add(stick([[0, 1.74, .10, .20], [0, 1.80, .28, .17], [0, 1.83, .42, .14]], { n: 16, seg: 3, push: meat(.03, 4) }), fl), 0, 0, SKIN);
  part(HEAD, k => { const g = loft([[0, 1.70, .53, .150, .150], [0, 1.80, .50, .170, .185], [0, 1.93, .49, .172, .195], [0, 2.06, .46, .140, .165], [0, 2.09, .45, .06, .08]], { n: 34, m: 6, keep: p => { const a = Math.atan2(p.x, p.z - .48); return Math.abs(a) < 1.75 && !(p.y > 1.865 && p.y < 1.905 && Math.abs(p.x) < .115 && p.z > .5); } }); k.add(g, '#b3a593'); for (let i = 0; i < 9; i++) { const a = -1.4 + i * .35; k.ball(.011, '#c9bda9', Math.sin(a) * .176, 2.00, .49 + Math.cos(a) * .185, 1, 6); } for (let i = 0; i < 5; i++) k.box(.012, .06, .012, '#2a2420', -.05 + i * .025, 1.775, .69); both(s => k.box(.016, .30, .02, '#7c7166', s * .125, 1.90, .62, 0, s * .6, s * .06)); k.box(.27, .018, .03, '#8a7d70', 0, 1.918, .675); k.box(.27, .018, .03, '#8a7d70', 0, 1.852, .685); }, 0, .3, RUST);
  both(s => {
    const U = s > 0 ? ARML : ARMR, F = s > 0 ? HANDL : HANDR, G = s > 0 ? LEGL : LEGR, K = s > 0 ? FOOTL : FOOTR;
    part(U, k => k.add(stick([[s * .56, 1.80, .0, .20], [s * .74, 1.74, .02, .215], [s * .90, 1.46, .05, .175], [s * 1.02, 1.12, .10, .135]], { n: 18, seg: 5, push: meat(.05, 5) }), fl), 0, 0, SKIN);
    part(F, k => k.add(stick([[s * 1.02, 1.12, .10, .135], [s * 1.06, .93, .14, .165], [s * 1.05, .72, .21, .115], [s * 1.02, .52, .29, .085]], { n: 18, seg: 5, push: meat(.04, 6) }), fl), 0, 0, SKIN); hand(part, F, seat(s * 1.02, .50, .30, -.35, 0, 0, 2.75), s, 1.5, fl);
    if (s > 0) { part(U, k => tyre(k, .215, .075, .70, 1.78, .01, .1, PI / 2 - .45, 0), 0, 0, RUBBER); part(F, k => { chain(k, [[1.18, .82, .17], [1.05, .80, .36], [.90, .74, .20], [1.04, .70, .06], [1.17, .68, .22], [1.04, .64, .36], [.92, .60, .25], [1.06, .30, .22], [1.08, .12, .24]]); }, 0, .5, RUST); }
    else part(F, k => k.add(stick([[-1.055, .98, .13, .178], [-1.06, .86, .165, .172], [-1.05, .70, .215, .130]], { n: 18, seg: 8, push: wrapped(.008, 40) }), rag('#7d6d52', pal.shirt2, 12)));
    part(G, k => k.add(loft([[s * .22, .84, 0, .20, .24], [s * .27, .66, .01, .185, .20], [s * .31, .46, .02, .155, .165], [s * .31, .36, .02, .15, .16]], { n: 20, m: 4, push: folds(.025, 22, 7 + s) }), trews));
    part(K, k => k.add(loft([[s * .31, .44, .02, .152, .162], [s * .32, .28, .0, .15, .165], [s * .325, .12, .0, .155, .17]], { n: 22, m: 5, push: folds(.028, 26, 9 + s) }), trews)); boot(part, K, s, s * .33, .02, 2.0);
  });
}

/* four arms' worth of crawling under a wheel */
export function limpet(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR, EXTRA } = B, fl = fleshOf('#8f7f6c', .9);
  part(CHEST, k => k.add(stick([[0, .30, -.36, .09], [0, .32, -.18, .19], [0, .33, .06, .20], [0, .34, .22, .11], [0, .35, .31, .052]], { n: 18, seg: 4, flat: 1.2, push: meat(.03, 3) }), fl), 0, 0, SKIN);
  part(CHEST, k => tyre(k, .315, .115, 0, .405, -.06, PI / 2 + .05, 0, 0), 0, 0, RUBBER);
  part(CHEST, k => { k.lathe([[.27, .43], [.24, .50], [.15, .535], [.10, .52], [.07, .56], [.0, .575]], q => mix('#c4b7a4', '#7d6552', smooth(.4, .62, blot(q, 7, 6))), 0, 0, -.06, .05, 0, 0, 26); for (let i = 0; i < 6; i++) k.ball(.018, '#d0c4b0', Math.sin(i / 6 * TAU) * .115, .535, -.06 + Math.cos(i / 6 * TAU) * .115, 1, 6); for (let i = 0; i < 7; i++) { const a = i / 7 * TAU + .3; k.cyl(.002, .017, .17, '#8d8073', Math.sin(a) * .42, .47, -.06 + Math.cos(a) * .42, Math.cos(a) * .9, 0, -Math.sin(a) * .9, 6); } both(s => chain(k, [[s * .20, .50, .12], [s * .19, .40, .32], [s * .10, .24, .28]])); }, 0, .4, RUST);
  part(EXTRA, k => { k.cyl(.006, .008, .36, '#5a534c', .02, .75, -.12, -.16, 0, -.06, 5); k.add(stick([[.03, .92, -.15, .03], [.05, .88, -.24, .034], [.03, .84, -.33, .018]], { n: 6, seg: 4, flat: .2, push: wrapped(.01, 30) }), scarf); });
  headOn(part, B, seat(0, .375, .415, -.20, 0, -.10, 1.05), { skin: '#8f7f6c' });
  both(s => { for (const [U, F, d] of [[s > 0 ? ARML : ARMR, s > 0 ? HANDL : HANDR, 1], [s > 0 ? LEGL : LEGR, s > 0 ? FOOTL : FOOTR, -1]]) {
    part(U, k => k.add(stick([[s * .16, .31, d * .16, .058], [s * .30, .37, d * .26, .050], [s * .44, .45, d * .38, .038], [s * .54, .48, d * .46, .042]], { n: 11, push: meat(.014, 5 + d) }), fl), 0, 0, SKIN);
    part(U, k => k.add(stick([[s * .18, .32, d * .17, .074], [s * .30, .37, d * .26, .066], [s * .42, .44, d * .36, .058]], { n: 14, seg: 6, push: wrapped(.006, 26), keep: p => Math.abs(p.x) < .30 + .14 * vnoise(p.y * 30 + 9, p.z * 30 + 9, 4) }), shirt));
    part(F, k => k.add(stick([[s * .54, .48, d * .46, .041], [s * .64, .37, d * .53, .038], [s * .73, .20, d * .60, .025], [s * .76, .10, d * .63, .022]], { n: 11, push: meat(.012, 7 + d) }), fl), 0, 0, SKIN); hand(part, F, seat(s * .76, .08, d * .63, -1.4, s * (d > 0 ? .7 : 2.2), 0, 1.3), s, -.3, fl);
  } });
}

/* a gas mask, a coat to the ground and somebody else's things */
export function pilfer(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR, EXTRA } = B, black = p => mix('#2c2a28', '#4d4236', smooth(.42, .7, blot(p, 18, 5)) * .8);
  part(HIPS, k => { k.add(loft([[0, .96, 0, .125, .10], [0, 1.06, 0, .135, .105], [0, 1.16, 0, .125, .10]], { n: 18, m: 3 }), coat); k.add(loft([[0, 1.18, 0, .140, .115], [0, 1.02, -.01, .175, .150], [0, .78, -.03, .215, .195], [0, .48, -.05, .250, .235]], { n: 44, m: 8, push: folds(.034, 7, 12), keep: p => { const a = Math.atan2(p.x, p.z); return Math.abs(a) > .30 && p.y > .50 + .30 * vnoise(a * 4.5 + 20, 3, 19) && blot(p, 7, 32) < .64; } }), coat); k.add(loft([[0, 1.10, 0, .150, .122], [0, 1.145, 0, .148, .120]], { n: 22, m: 1 }), pal.strap); both(s => k.box(.07, .09, .045, pal.boot, s * .11, 1.08, .10, 0, s * .6, 0)); });
  part(CHEST, k => { k.add(loft([[0, 1.10, 0, .142, .112], [0, 1.24, 0, .158, .120], [0, 1.40, -.005, .182, .124], [0, 1.50, -.005, .172, .108], [0, 1.56, .01, .10, .085]], { n: 26, m: 5, push: folds(.018, 26, 5) }), coat); both(s => k.add(stick([[s * .15, 1.53, .06, .022], [s * .135, 1.36, .135, .022], [s * .14, 1.18, .06, .022], [s * .15, 1.2, -.1, .022]], { n: 6, seg: 4, flat: .4 }), pal.strap)); k.add(loft([[0, 1.50, .012, .115, .105], [0, 1.545, .016, .135, .125], [0, 1.60, .02, .105, .105]], { n: 20, m: 3, push: folds(.02, 60, 2) }), rag('#5b4a33', pal.shirt2, 9)); });
  // the mask: glass, rubber, a hose to a tin on the chest
  put(part, HEAD, seat(0, 1.775, .085, .06, 0, 0, 1.02), k => { const g = new T.SphereGeometry(1, 30, 24), p = g.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const f = smooth(.0, .5, v.z); v.multiplyScalar(1 + .16 * bell(v.y + .45, .3) * bell(v.x, .4) * f); p.setXYZ(i, v.x * .094, v.y * .132, v.z * .112); } g.computeVertexNormals(); k.add(g, black); k.cyl(.040, .046, .065, '#35312d', 0, -.058, .135, PI / 2 + .35, 0, 0, 16); both(s => { k.cyl(.036, .040, .026, '#5b534a', s * .043, .026, .098, PI / 2, s * .32, 0, 18); }); }, 0, .1, RUBBER);
  for (const s of [-1, 1]) put(part, HEAD, seat(0, 1.775, .085, .06, 0, 0, 1.02), k => { k.cyl(.030, .030, .008, '#8a8f5c', s * .047, .026, .110, PI / 2, s * .32, 0, 16); }, .22, .8, SKIN);
  part(JAW, k => { k.cyl(.030, .030, .03, '#4b443d', 0, 1.700, .245, PI / 2 + .35, 0, 0, 14); k.add(stick([[0, 1.695, .25, .021], [.01, 1.60, .32, .021], [.03, 1.48, .30, .021], [.05, 1.40, .20, .021]], { n: 10, seg: 16, push: (A, t) => Math.sin(t * 200) * .003 }), '#3a352f'); }, 0, 0, RUBBER);
  part(CHEST, k => { k.cyl(.052, .052, .10, '#6c705a', .055, 1.36, .15, 0, 0, .2, 16); k.cyl(.054, .054, .012, '#93866f', .055, 1.40, .15, 0, 0, .2, 16); }, 0, .3, RUST);
  part(HEAD, k => k.add(loft([[0, 1.55, .0, .150, .135], [0, 1.65, .0, .150, .145], [0, 1.80, .02, .140, .152], [0, 1.93, .02, .100, .115], [0, 1.965, -.02, .03, .04]], { n: 34, m: 6, push: folds(.018, 30, 6), keep: p => { const a = Math.atan2(p.x, p.z - .01); return Math.abs(a) > .85 + (p.y - 1.8) * -.6 || p.y > 1.90; } }), coat));
  // the sack
  part(EXTRA, k => { const g = loft([[0, 1.06, -.40, .16, .13], [0, 1.18, -.46, .33, .28], [0, 1.42, -.50, .42, .35], [0, 1.68, -.50, .38, .33], [0, 1.90, -.46, .22, .21], [.01, 2.0, -.44, .09, .09], [.02, 2.10, -.45, .14, .13]], { n: 34, m: 5, push: (p, a) => { const h = (vnoise(Math.cos(a) * 3 + 9, p.y * 7 + Math.sin(a) * 3, 4) - .5) * .15 + Math.sin(a * 9 + p.y * 14) * .010; p.x += Math.sin(a) * h; p.z += (Math.cos(a) - .55) * h; } }); k.add(g, jute); k.torus(.095, .014, pal.strap, .01, 2.0, -.44, PI / 2, 0, 0, 14); both(s => k.add(stick([[s * .16, 1.54, -.10, .02], [s * .19, 1.72, -.24, .02], [s * .20, 1.80, -.36, .02]], { n: 6, seg: 4, flat: .4 }), pal.strap)); });
  part(EXTRA, k => { k.cyl(.035, .035, .62, '#a39786', .20, 2.02, -.52, .2, 0, -.45, 12); k.box(.05, .03, .55, '#8f8272', -.24, 1.95, -.45, .95, .5, 0); k.cyl(.11, .11, .03, '#b5a894', -.40, 1.50, -.40, 0, .4, PI / 2, 18); k.torus(.10, .012, '#776b5e', .43, 1.38, -.36, 0, PI / 2, 0, 16); chain(k, [[-.30, 1.86, -.34], [-.40, 1.62, -.26], [-.38, 1.40, -.24], [-.42, 1.20, -.30]]); }, 0, .4, RUST);
  both(s => {
    const U = s > 0 ? ARML : ARMR, F = s > 0 ? HANDL : HANDR, G = s > 0 ? LEGL : LEGR, K = s > 0 ? FOOTL : FOOTR;
    part(U, k => k.add(stick([[s * .14, 1.50, -.005, .064], [s * .21, 1.40, -.015, .066], [s * .29, 1.25, -.03, .052], [s * .34, 1.10, -.02, .050]], { n: 14, seg: 6, push: (A, t) => Math.sin(t * 26 + A * 2) * .005 }), coat));
    part(F, k => k.add(stick([[s * .34, 1.12, -.02, .052], [s * .345, 1.0, .02, .055], [s * .345, .90, .06, .060]], { n: 16, seg: 7, push: (A, t) => Math.sin(t * 20 + A * 2) * .005, keep: p => p.y > .905 + .06 * vnoise(p.x * 40, p.z * 40 + 9, 5) }), coat)); part(F, k => k.add(stick([[s * .342, 1.02, .01, .030], [s * .345, .88, .08, .024], [s * .34, .755, .145, .019]], { n: 10, push: meat(.008, 6) }), flesh), 0, 0, SKIN); hand(part, F, seat(s * .34, .75, .148, -.45, 0, 0, 1.45), s, .9);
    part(G, k => k.add(loft([[s * .070, 1.02, 0, .078, .085], [s * .10, .82, .03, .062, .066], [s * .128, .60, .05, .050, .054], [s * .13, .52, .05, .048, .052]], { n: 14, m: 4, push: folds(.012, 34, 7 + s) }), jean));
    part(K, k => k.add(loft([[s * .13, .56, .05, .048, .052], [s * .13, .40, .025, .046, .054], [s * .13, .22, .0, .040, .044]], { n: 14, m: 5, push: folds(.010, 60, 9 + s) }), rag('#6d5f48', pal.shirt2, 12))); boot(part, K, s, s * .13, 0, 1);
  });
}

/* swollen by the sun, sleeps under a tarp by the road */
export function napper(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR, EXTRA, ALT } = B, fl = fleshOf('#8d8069', .6), vest = rag('#8b8168', '#4d4432', 3), pants = rag('#4a4436', '#26221b', 5);
  part(HIPS, k => { k.add(loft([[0, .40, 0, .25, .21], [0, .52, .01, .31, .27], [0, .64, .02, .335, .30], [0, .72, .02, .33, .30]], { n: 26, m: 4, push: folds(.016, 26, 4) }), pants); });
  part(CHEST, k => k.add(loft([[0, .60, .03, .32, .30], [0, .74, .06, .37, .36], [0, .90, .05, .355, .34], [0, 1.03, .01, .33, .25], [0, 1.12, -.01, .24, .18], [0, 1.18, .02, .11, .11], [0, 1.24, .05, .09, .09]], { n: 32, m: 5, push: (p, a) => { const f = Math.max(0, Math.cos(a)); p.z += f * (.035 * bell(Math.abs(p.x) - .16, .1) * bell(p.y - .98, .06) - .03 * bell(p.x, .025) * bell(p.y - .75, .03)); const q = (vnoise(Math.cos(a) * 3 + 9, p.y * 8 + Math.sin(a) * 3, 8) - .5) * .03; p.x += Math.sin(a) * q; p.z += Math.cos(a) * q; } }), p => { fl(p); const w = vnoise(p.x * 26 + 9, p.y * 26 + p.z * 9 + 9, 4); return Math.abs(w - .5) < .035 ? out.lerp(col('#4c3a44'), .55) : out; }), 0, 0, SKIN);
  part(CHEST, k => k.add(loft([[0, .70, .06, .375, .365], [0, .80, .065, .388, .372], [0, .92, .05, .366, .350], [0, 1.04, .01, .340, .265], [0, 1.13, -.01, .250, .190]], { n: 44, m: 6, push: folds(.010, 34, 5), keep: p => p.y > .74 + .13 * vnoise(Math.atan2(p.x, p.z) * 4 + 9, 2, 7) && blot(p, 7, 13) < .60 && !(p.y > 1.02 && Math.abs(p.x) < .13 && p.z > 0) }), vest));
  headOn(part, B, seat(0, 1.335, .11, -.02, 0, 0, 1.18), { skin: '#8d8069' });
  // a sack against the sun, tied round the neck
  const hood = () => loft([[0, 1.20, .03, .150, .140], [0, 1.30, .045, .128, .135], [0, 1.40, .055, .122, .138], [0, 1.475, .045, .100, .116], [.01, 1.52, -.01, .062, .070], [.04, 1.51, -.11, .03, .03]], { n: 32, m: 6, push: folds(.010, 36, 6), keep: p => { const a = Math.atan2(p.x, p.z - .06); return Math.abs(a) > .72 || p.y > 1.425; } });
  part(EXTRA, k => { k.add(hood(), jute); const g = hood(), x = g.index; if (x) for (let i = 0; i < x.count; i += 3) { const t = x.getX(i); x.setX(i, x.getX(i + 1)); x.setX(i + 1, t); } else for (const q of Object.values(g.attributes)) for (let i = 0; i < q.count; i += 3) for (let c = 0; c < q.itemSize; c++) { const t = q.getComponent(i, c); q.setComponent(i, c, q.getComponent(i + 1, c)); q.setComponent(i + 1, c, t); } g.computeVertexNormals(); k.add(g, '#1d1812'); });
  both(s => {
    const U = s > 0 ? ARML : ARMR, F = s > 0 ? HANDL : HANDR, G = s > 0 ? LEGL : LEGR, K = s > 0 ? FOOTL : FOOTR;
    part(U, k => k.add(stick([[s * .13, 1.03, 0, .06], [s * .23, 1.045, 0, .098], [s * .35, 1.005, .02, .114], [s * .46, .89, .06, .100], [s * .52, .76, .10, .080]], { n: 15, push: meat(.03, 5) }), fl), 0, 0, SKIN);
    part(F, k => k.add(stick([[s * .52, .76, .10, .080], [s * .535, .66, .14, .078], [s * .53, .55, .185, .048], [s * .53, .50, .20, .040]], { n: 14, push: meat(.022, 6) }), fl), 0, 0, SKIN); hand(part, F, seat(s * .53, .50, .205, -.35, 0, 0, 1.75), s, .9, fl);
    part(G, k => k.add(loft([[s * .14, .58, .01, .165, .185], [s * .17, .42, .01, .150, .165], [s * .18, .24, .0, .135, .145]], { n: 20, m: 4, push: folds(.02, 32, 7 + s) }), pants));
    part(K, k => k.add(loft([[s * .18, .30, 0, .134, .144], [s * .182, .20, 0, .130, .142], [s * .184, .10, 0, .132, .145]], { n: 22, m: 5, push: folds(.02, 40, 9 + s), keep: p => p.y > .11 + .10 * vnoise(Math.atan2(p.x - s * .18, p.z) * 3 + 9, 1, 12 + s) }), pants)); part(K, k => k.add(loft([[s * .18, .26, 0, .09, .10], [s * .182, .08, 0, .06, .07]], { n: 14, m: 3 }), fl), 0, 0, SKIN); (s > 0 ? boot : bare)(part, K, s, s * .185, .02, 1.45);
  });
  // asleep: a tarp gone the colour of the road side, two feet and a hand that forgot to hide
  part(ALT, k => { const g = new T.SphereGeometry(1, 40, 16, 0, TAU, 0, PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(x, z), e = 1 - y, h = (.30 + .16 * bell(z - .05, .4) * bell(x, .5) + .10 * bell(z - .62, .2) * bell(x, .28)) * Math.pow(y, .75) + (vnoise(x * 4 + 9, z * 4 + 9, 3) - .5) * .10 * y + Math.sin(a * 13 + y * 5) * .02 * e, q = 1 + (vnoise(Math.cos(a) * 4 + 9, Math.sin(a) * 4 + 9, 6) - .5) * .25 * e; p.setXYZ(i, x * .62 * q, Math.max(-.02, h), z * 1.02 * q); } g.computeVertexNormals(); k.add(g, q => mix('#4d5344', '#a5824f', smooth(.42, .62, blot(q, 4, 8) + smooth(.18, .02, q.y) * .3))); chain(k, [[-.5, .10, .2], [-.2, .42, .22], [.2, .43, .18], [.5, .10, .16]], '#5a4a34'); });
  both(s => put(part, ALT, seat(s * .16, .10, -.92, -PI / 2 - .2, 0, s * -.25, 1.4), h => { if (s > 0) { h.add(loft([[0, .0, .055, .052, .125], [0, .030, .053, .054, .124], [0, .062, .040, .047, .104], [0, .095, .010, .044, .064], [0, .24, 0, .050, .052]], { n: 18, m: 4 }), pal.boot); h.add(loft([[0, -.004, .055, .056, .130], [0, .018, .055, .056, .130]], { n: 18, m: 1 }), '#171311'); } else { h.add(loft([[0, .0, .055, .042, .118], [0, .026, .050, .042, .112], [0, .055, .030, .036, .078], [0, .20, 0, .034, .042]], { n: 16, m: 4 }), fl); for (let i = 0; i < 5; i++) h.ball(.0125, '#3a2820', s * (-.025 + i * .013), .012, .168 - i * .010, [1, .9, 1.6], 6); } }));
  hand(part, ALT, seat(-.56, .055, .35, -1.45, -1.2, 0, 1.5), -1, -.2, fl);
}

/* somebody who worked at a tyre dump, and still does */
export function trundle(part, eye, B) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR, ALT } = B, fl = fleshOf('#94795f', .9);
  part(HIPS, k => tyre(k, .245, .105, 0, .47, .0, PI / 2 + .06, 0, 0), 0, 0, RUBBER); part(HIPS, k => k.add(loft([[0, .34, .02, .17, .15], [0, .46, .0, .2, .18], [0, .60, .0, .2, .18]], { n: 18, m: 3, push: folds(.012, 40, 3) }), jean));
  part(CHEST, k => { tyre(k, .285, .115, 0, .665, .005, PI / 2 - .05, 0, 0); tyre(k, .240, .100, .01, .855, .02, PI / 2 + .12, .06, 0); }, 0, 0, RUBBER);
  part(CHEST, k => { k.add(loft([[0, .60, .0, .19, .17], [0, .85, .01, .17, .15], [0, .95, .04, .10, .09]], { n: 18, m: 3 }), shirt); k.add(loft([[0, .90, .04, .125, .120], [0, .935, .05, .145, .135], [0, .985, .07, .105, .105]], { n: 18, m: 3, push: folds(.018, 70, 2) }), rag('#7a6235', pal.shirt2, 9)); }); part(CHEST, k => { both(s => chain(k, [[s * .16, .97, .10], [s * .26, .86, .28], [s * .22, .66, .40], [s * .10, .50, .34]])); k.box(.12, .09, .03, '#b9ab97', 0, .76, .40, -.1, 0, .1); }, 0, .5, RUST);
  headOn(part, B, seat(0, 1.115, .155, -.02, 0, .06, 1.08), { goggles: 1, skin: '#94795f' });
  part(HEAD, k => { k.add(stick([[0, .95, .07, .050], [0, 1.03, .11, .046], [0, 1.08, .13, .046]], { n: 12, seg: 3 }), fl); }, 0, 0, SKIN);
  both(s => {
    const U = s > 0 ? ARML : ARMR, F = s > 0 ? HANDL : HANDR, G = s > 0 ? LEGL : LEGR, K = s > 0 ? FOOTL : FOOTR;
    part(U, k => k.add(stick([[s * .20, .93, .06, .046], [s * .30, .90, .09, .044], [s * .40, .78, .16, .034]], { n: 11, seg: 5, push: meat(.012, 5) }), fl), 0, 0, SKIN); part(U, k => tyre(k, .072, .028, s * .285, .905, .085, 0, PI / 2 - s * .3, 0), 0, 0, RUBBER);
    part(F, k => k.add(stick([[s * .40, .78, .16, .034], [s * .43, .70, .21, .036], [s * .445, .60, .26, .023]], { n: 11, seg: 5, push: meat(.010, 6) }), fl), 0, 0, SKIN); hand(part, F, seat(s * .445, .59, .265, -.4, 0, 0, 1.25), s, .9, fl);
    part(G, k => k.add(loft([[s * .13, .42, .03, .095, .10], [s * .17, .32, .04, .085, .09], [s * .19, .20, .05, .078, .084]], { n: 16, m: 4, push: folds(.012, 44, 7 + s) }), jean)); part(K, k => k.add(loft([[s * .19, .26, .05, .077, .083], [s * .195, .17, .05, .075, .083], [s * .20, .08, .05, .078, .088]], { n: 16, m: 4, push: folds(.012, 50, 9 + s) }), jean)); boot(part, K, s, s * .20, .05, .98);
  });
  // rolled up: the tyres close over the rest
  part(ALT, k => { tyre(k, .40, .115, 0, .56, 0, 0, PI / 2, 0); both(s => { tyre(k, .345, .110, s * .185, .56, 0, 0, PI / 2 + s * .10, 0); tyre(k, .235, .085, s * .33, .56, 0, 0, PI / 2 + s * .12, 0); }); }, 0, 0, RUBBER);
  part(ALT, k => { k.cyl(.27, .27, .56, pal.shirt2, 0, .56, 0, 0, 0, PI / 2, 18); }); part(ALT, k => both(s => { k.cyl(.17, .19, .03, '#c0b29e', s * .36, .56, 0, 0, 0, PI / 2, 18); for (let i = 0; i < 5; i++) k.ball(.02, '#d8ccb8', s * .378, .56 + Math.sin(i * 1.257) * .11, Math.cos(i * 1.257) * .11, 1, 6); chain(k, [0, 1, 2, 3, 4, 5, 6].map(i => [s * .10, .56 + Math.sin(i * 1.047 + .4) * .53, Math.cos(i * 1.047 + .4) * .53])); }), 0, .4, RUST);
  hand(part, ALT, seat(.24, .92, .30, 2.4, 0, -.3, 1.25), 1, .4, fl);
}
