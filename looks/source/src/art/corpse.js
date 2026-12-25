// The new dawdler: somebody who walked this road until long after they should have stopped. Built from cross-sections, not balls.
import * as T from 'three';
import { PI, TAU, clamp, lerp, smooth, fbm, vnoise, hash } from '../lib.js';
const v = new T.Vector3(), cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
const cache = {}, col = h => cache[h] ||= new T.Color(h), out = new T.Color();
// rings: [x, y, z, half width, half depth]; push(p, angle, t) moves a point; keep(p) false tears it out
function loft(rings, { n = 14, m = 4, push, keep, cap = true } = {}) {
  const R = rings.length - 1, rows = R * m, P = [], I = [], at = i => rings[clamp(i, 0, R)];
  for (let i = 0; i <= rows; i++) { const j = Math.min(R - 1, Math.floor(i / m)), t = i / m - j, q = k => cr(at(j - 1)[k], at(j)[k], at(j + 1)[k], at(j + 2)[k], t), [x, y, z, w, d] = [q(0), q(1), q(2), q(3), q(4)]; for (let a = 0; a < n; a++) { const A = a / n * TAU; v.set(x + Math.sin(A) * w, y, z + Math.cos(A) * d); push?.(v, A, i / rows, w, d); P.push(v.x, v.y, v.z); } }
  const up = rings[0][1] < rings[R][1], tri = (a, b, c) => { if (keep) { v.set((P[a * 3] + P[b * 3] + P[c * 3]) / 3, (P[a * 3 + 1] + P[b * 3 + 1] + P[c * 3 + 1]) / 3, (P[a * 3 + 2] + P[b * 3 + 2] + P[c * 3 + 2]) / 3); if (!keep(v)) return; } up ? I.push(a, b, c) : I.push(a, c, b); };
  for (let i = 0; i < rows; i++) for (let a = 0; a < n; a++) { const b = (a + 1) % n, p = i * n + a, q = i * n + b; tri(p, q, p + n); tri(q, q + n, p + n); }
  if (cap && !keep) for (const i of [0, rows]) { const c = P.length / 3; let x = 0, y = 0, z = 0; for (let a = 0; a < n; a++) { x += P[(i * n + a) * 3]; y += P[(i * n + a) * 3 + 1]; z += P[(i * n + a) * 3 + 2]; } P.push(x / n, y / n, z / n); for (let a = 0; a < n; a++) { const b = (a + 1) % n; i ? tri(i * n + a, i * n + b, c) : tri(b, a, c); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const bell = (x, s) => Math.exp(-x * x / (s * s));
// a skull with very little left on it; u = direction from the middle of the head
function face(p) {
  const { x, y, z } = p, ax = Math.abs(x), f = smooth(-.1, .5, z); let w = 1 - .30 * smooth(-.05, -.95, y), d = 1 - .08 * smooth(0, -1, y), r = 0;
  r -= .30 * bell(ax - .36, .19) * bell(y - .05, .17) * f; r += .10 * bell(y - .27, .09) * smooth(.75, .5, ax) * f; r += .10 * bell(ax - .52, .16) * bell(y + .20, .12) * f; r -= .15 * bell(ax - .50, .17) * bell(y + .50, .17) * smooth(-.3, .3, z); r -= .07 * bell(ax - .85, .2) * bell(y - .25, .22);
  r += .21 * bell(x, .10) * bell(y + .12, .17) * f; r -= .16 * bell(ax - .055, .055) * bell(y + .30, .06) * f; r += .05 * bell(y + .62, .12) * bell(x, .3) * f;
  p.multiplyScalar(1 + r); p.x *= .083 * w; p.y *= .124; p.z *= .104 * d; return p;
}
export function corpse(part, eye, B, toon) {
  const { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR } = B, S = 1, N = 0, q = toon ? .55 : 1, n = k => Math.max(5, Math.round(k * q)), m = k => Math.max(1, Math.round(k * q));
  const pal = toon ? { skin: '#b9b08a', dark: '#8a6f55', raw: '#7c2f28', shirt: '#8d7a5c', shirt2: '#5d4d3c', jean: '#3f4552', jean2: '#2e323d', scarf: '#b5482f', boot: '#33251f', rub: '#26222a', strap: '#5a3520', hair: '#2b211e' } : { skin: '#9c8168', dark: '#4d3528', raw: '#4a1812', shirt: '#6e6250', shirt2: '#3a3026', jean: '#42434a', jean2: '#25241f', scarf: '#7c2a1d', boot: '#2f241c', rub: '#24211f', strap: '#4a2e1c', hair: '#1f1814' };
  const mix = (a, b, k) => out.copy(col(a)).lerp(col(b), clamp(k)), blot = (p, f, s) => fbm(p.x * f + p.z * f * .7 + 30, p.y * f - p.z * f * .4 + 30, s, 3);
  const flesh = p => { const b = blot(p, 9, 7), r = blot(p, 16, 21); mix(pal.skin, pal.dark, toon ? (b > .60 ? .45 : 0) : smooth(.36, .60, b) * .95); return r > .56 && !toon ? out.lerp(col(pal.raw), smooth(.56, .64, r) * .8) : out; };
  const rag = (a, b, s) => p => mix(a, b, toon ? (blot(p, 5, s) > .56 ? .8 : 0) : smooth(.36, .64, blot(p, 7, s)));
  const shirt = rag(pal.shirt, pal.shirt2, 3), jean = rag(pal.jean, pal.jean2, 5), scarf = rag(pal.scarf, pal.shirt2, 9);
  const folds = (k, f, s) => (p, a, t) => { const h = (Math.sin(p.y * f + Math.sin(a * 2 + s) * 1.7 + a) * .5 + vnoise(Math.cos(a) * 2 + 9, p.y * 13 + Math.sin(a) * 2, s) - .5) * k; p.x += Math.sin(a) * h; p.z += Math.cos(a) * h; };

  /* trunk */
  part(CHEST, k => {
    k.add(loft([[0, .96, .0, .118, .082], [0, 1.06, .005, .112, .074], [0, 1.16, .0, .140, .096], [0, 1.27, -.008, .168, .114], [0, 1.37, -.012, .170, .104], [0, 1.43, -.004, .125, .078], [0, 1.47, .012, .062, .058]], { n: n(30), m: m(5), push: (p, a) => { const f = Math.cos(a), s = Math.abs(Math.sin(a)); if (p.y > 1.12 && p.y < 1.40) { const r = Math.sin((p.y + s * .05) * 128) * .0065 * smooth(1.12, 1.18, p.y) * smooth(1.40, 1.36, p.y) * smooth(.05, .5, s + .25); p.x += Math.sin(a) * r; p.z += f * r; } if (f > 0) p.z -= .02 * bell(p.x, .03) * smooth(1.08, 1.2, p.y) * smooth(1.42, 1.3, p.y) * f; p.z += f > .2 ? .012 * bell(p.y - 1.415 - s * .02, .012) : 0; } }), p => { flesh(p); const r = Math.sin((p.y + .04) * 128); return p.y > 1.13 && p.y < 1.39 && r < -.2 ? out.multiplyScalar(toon ? .8 : .62) : out; });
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

  const toothy = p => mix(toon ? '#e2d3a4' : '#93794c', '#3a2214', smooth(-.001, .006, p.y) * .8 + smooth(.45, .7, blot(p, 60, 2)) * .5);
  /* head */
  const sk = (yes, up) => { const g = new T.SphereGeometry(1, n(46), n(38)), p = g.attributes.position, I = g.index.array, J = [], u = []; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); u.push(v.clone()); face(v); p.setXYZ(i, v.x, v.y, v.z); } for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [u[I[i]], u[I[i + 1]], u[I[i + 2]]]; if (yes((a.y + b.y + c.y) / 3, (a.z + b.z + c.z) / 3)) J.push(I[i], I[i + 1], I[i + 2]); } g.setIndex(J); g.computeVertexNormals(); return g; };
  const cut = z => z > .05 ? -.47 : -.47 + (z - .05) * .55, H = [0, 1.665, .115];
  const skull = p => { flesh(p); const x = Math.abs(p.x) / .083, y = p.y / .124, z = p.z / .104, f = z > .2 ? 1 : 0; const sock = f * bell(x - .36, .22) * bell(y - .05, .19); out.lerp(col('#120b09'), clamp(sock * 1.35)); out.lerp(col('#160c0a'), clamp(f * bell(x - .05, .07) * bell(y + .30, .07) * 1.2)); out.lerp(col(pal.raw), f * .8 * bell(y + .50, .10) * smooth(.75, .3, x)); out.lerp(col(pal.dark), .55 * f * bell(x - .5, .16) * bell(y + .45, .16)); if (y > .52 + .25 * fbm(p.x * 40 + 9, p.z * 40 + 9, 4, 2) - (z < 0 ? .75 : 0)) out.lerp(col(pal.hair), .85); return out; };
  part(HEAD, k => { k.add(sk((y, z) => y > cut(z)), skull, ...H); for (const s of [-1, 1]) k.add(loft([[s * .080, -.045, -.004, .007, .012], [s * .090, -.01, -.010, .010, .020], [s * .092, .025, -.016, .008, .018]], { n: 7, m: 2 }), flesh, ...H); }, 0, 0, S);
  part(HEAD, k => {
    k.ball(.052, '#0d0706', H[0], H[1] - .070, H[2] + .030, [1, .7, 1.05], 10);                 // the hole behind the teeth
    for (let i = -4; i < 5; i++) if (i !== 2) { const a = i * .165; k.box(.0072, .010 + hash(i + 9, 3) * .006, .006, toothy, Math.sin(a) * .050, H[1] - .064 - hash(i + 9, 3) * .002, H[2] + .026 + Math.cos(a) * .056, 0, a, (hash(i + 9, 1) - .5) * .35); }
    for (let i = 0; i < 17; i++) { const a = PI * (.50 + i * .062), r = .078; k.add(loft([[Math.sin(a) * r, H[1] + .07, H[2] + Math.cos(a) * .09, .008, .006], [Math.sin(a) * (r + .006), H[1] + .0, H[2] + Math.cos(a) * .104, .007, .004], [Math.sin(a) * (r + .004 + hash(i, 8) * .010), H[1] - .04 - hash(i, 5) * .06, H[2] + Math.cos(a) * .112, .004, .003]], { n: 5, m: m(3) }), pal.hair); }
  }, 0, 0, S);
  part(HEAD, k => {
    // goggles pushed up on the forehead
    k.add(loft([[0, H[1] + .040, H[2] - .004, .090, .112], [0, H[1] + .066, H[2] - .004, .084, .106]], { n: n(24), m: 1 }), pal.strap); for (const s of [-1, 1]) { k.cyl(.030, .034, .028, '#5a5148', s * .037, H[1] + .060, H[2] + .100, PI / 2 - .28, s * .30, 0, n(14)); k.cyl(.024, .024, .006, '#1d2320', s * .041, H[1] + .064, H[2] + .115, PI / 2 - .28, s * .30, 0, n(12)); }
  });
  for (const s of [-1, 1]) part(HEAD, k => k.ball(s > 0 ? .0105 : .0085, '#b9a877', H[0] + s * .030, H[1] + .004, H[2] + .0665, 1, 8), .35);
  part(JAW, k => k.add(sk((y, z) => y <= cut(z) && z > -.55), skull, ...H), 0, 0, S);
  part(JAW, k => { for (let i = -3; i < 4; i++) if (i !== -1) { const a = i * .19; k.box(.0066, .009 + hash(i + 9, 7) * .006, .006, toothy, Math.sin(a) * .043, H[1] - .084, H[2] + .027 + Math.cos(a) * .050, 0, a, (hash(i + 9, 2) - .5) * .4); } }, 0, 0, S);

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
    if (!L) part(F, k => k.add(loft([[s * .252, 1.02, .010, .042, .039], [s * .255, .96, .020, .034, .032], [s * .258, .885, .031, .029, .027]], { n: n(14), m: m(6), push: folds(.006, 160, 5) }), rag(toon ? '#d8c39a' : '#7d6d52', pal.shirt2, 12)));
    part(G, k => k.add(loft([[s * .078, .90, .0, .086, .098], [s * .094, .78, .004, .082, .090], [s * .104, .64, .008, .068, .074], [s * .110, .50, .014, .062, .066], [s * .112, .455, .014, .060, .064]], { n: n(20), m: m(5), push: folds(.013, 34, 7 + s) }), jean));
    part(K, k => k.add(loft([[s * .112, .52, .014, .062, .066], [s * .114, .40, -.004, .070, .074], [s * .116, .27, -.012, .072, .074], [s * .118, .12, -.010, .076, .080]], { n: n(24), m: m(6), push: folds(.015, 40, 9 + s), keep: p => p.y > (L ? .14 : .22) + .13 * vnoise(Math.atan2(p.x - s * .115, p.z) * 3.4 + 9, 1, 12 + s) }), jean));
    part(K, k => k.add(loft([[s * .112, .48, .012, .046, .048], [s * .114, .36, -.010, .044, .050], [s * .116, .20, -.014, .030, .034], [s * .117, .08, -.012, .034, .040]], { n: n(14), m: m(3) }), flesh), 0, 0, S);
    if (L) part(K, k => { k.add(loft([[s * .117, .0, .045, .052, .125], [s * .117, .030, .043, .054, .124], [s * .117, .062, .030, .047, .104], [s * .117, .095, .000, .044, .064], [s * .117, .20, -.012, .050, .052], [s * .117, .235, -.012, .052, .054]], { n: n(20), m: m(4), push: folds(.004, 50, 3) }), pal.boot); k.add(loft([[s * .117, -.004, .045, .056, .130], [s * .117, .018, .045, .056, .130]], { n: n(20), m: 1 }), '#171311'); });
    else part(K, k => { k.add(loft([[s * .117, .0, .045, .042, .118], [s * .117, .026, .040, .042, .112], [s * .117, .055, .020, .036, .078], [s * .117, .10, -.010, .034, .042]], { n: n(18), m: m(4) }), flesh); for (let i = 0; i < 5; i++) k.ball(.0125 - i * .001, '#3a2820', s * (.092 + i * .013), .012, .158 - i * .010, [1, .9, 1.6], 6); }, 0, 0, S);
  }
}
export const CORPSE_RIG = { c: .9, pivot: [[0, .92, 0], [0, 1.0, 0], [0, 1.50, .035], [0, 1.655, .075], [.19, 1.40, -.005], [.246, 1.115, -.006], [-.19, 1.40, -.005], [-.246, 1.115, -.006], [.09, .88, 0], [.112, .49, .014], [-.09, .88, 0], [-.112, .49, .014], [0, 1.4, 0], [0, 0, 0]], head: [[0, 1.67, .12], [.27, .33, .30], [0, 0, .04]], chest: [[0, 1.22, 0], [.44, .48, .34], [.04, 0, 0]], foot: [[.117, .12, .03], [.17, .26, .32]] };
