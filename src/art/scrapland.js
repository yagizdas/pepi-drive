// What stands about in the scrapland, hundreds of times along every stretch: heap, carstack, drums, tyres, bale, coil, sheets, crane. Shapes only; how many, where and how solid: src/terrain.js.
//   Each one is drawn hundreds of times, so every triangle counts: what nobody sees (undersides, what lies against something else) is left out, colours change from face to face instead of more corners.
//   All of them reach a little below the ground, because the land tilts them and the ground is not flat.
import * as T from 'three';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { PI, TAU, clamp, lerp, smooth, rng, hash, vnoise } from '../lib.js'; import { clad, crease } from './cladding.js';

const { sin, cos, abs, hypot, floor, max, min, sign } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const v3 = (x, y, z, s = 0) => { const k = floor(z); let c = z - k; c = c * c * (3 - 2 * c); return lerp(vnoise(x + k * 37, y + k * 17, s), vnoise(x + k * 37 + 37, y + k * 17 + 17, s), c) * 2 - 1; };
const A = new T.Color(), B = new T.Color(), O = new T.Color(), mixc = (a, b, k) => { A.set(a); B.set(b); return O.copy(A).lerp(B, clamp(k)); };
const earth = (lo, hi) => (p, n) => mixc(lo, hi, .35 + n.y * .2 + v3(p.x * 2, p.y * 2, p.z * 2, 3) * .6);

// carstack, drums and sheets count as 'bare' for the land (where they may stand, how deep: world.js), but are painted iron: M.solid, which wants aS
export const clothed = f => ['bare', k => { const c = clad(); f(c); k.raw(c.geo()); }, 'solid'];

/* ---------- a bag of triangles. Every one has its colour, or [kind, wear, colour] for k.as(); corners in the same place become one, so edges below `deg` are round and the others stay sharp ---------- */
function bag() {
  const P = [], C = [], S = {
    tri(a, b, c, col) { P.push(...a, ...b, ...c); C.push(col); return S; }, quad(a, b, c, d, col) { return S.tri(a, b, c, col).tri(a, c, d, col); },      // against the clock, seen from outside
    fan(l, col) { for (let i = 1; i < l.length - 1; i++) S.tri(l[0], l[i], l[i + 1], col); return S; },
    // a skin between two lines of as many points
    lace(a, b, col, shut = false) { const n = a.length; for (let i = 0; i < n - (shut ? 0 : 1); i++) { const j = (i + 1) % n; S.quad(a[i], a[j], b[j], b[i], col); } return S; },
    back() { const n = C.length; for (let i = 0; i < n; i++) { const o = i * 9; P.push(...P.slice(o, o + 3), ...P.slice(o + 6, o + 9), ...P.slice(o + 3, o + 6)); C.push(C[i]); } return S; },      // seen from behind too
    // a flat bar, seen from both sides; a rod of n sides without ends
    bar(a, b, w, col, out = [0, 0, 1]) { const u = V(...a), v = V(...b), s = V().subVectors(v, u).cross(V(...out)).normalize().multiplyScalar(w / 2), q = [u.clone().add(s), v.clone().add(s), v.clone().sub(s), u.clone().sub(s)].map(p => p.toArray()); S.quad(...q, col); return S.quad(q[0], q[3], q[2], q[1], col); },
    rod(a, b, r, col, n = 3, r1 = r) { const u = V(...a), v = V(...b), d = V().subVectors(v, u).normalize(), s = V(d.y, d.z, -d.x).cross(d).normalize(), t = V().crossVectors(d, s), loop = (c, q) => Array.from({ length: n }, (_, i) => { const w = i / n * TAU; return [c.x + (s.x * cos(w) + t.x * sin(w)) * q, c.y + (s.y * cos(w) + t.y * sin(w)) * q, c.z + (s.z * cos(w) + t.z * sin(w)) * q]; }); return S.lace(loop(u, r), loop(v, r1), col, true); },
    box(x0, x1, y0, y1, z0, z1, col, no = '') { const p = (i, j, l) => [i ? x1 : x0, j ? y1 : y0, l ? z1 : z0]; for (const [f, ...q] of [['x', [1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]], ['-x', [0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]], ['y', [0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]], ['-y', [0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], ['z', [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], ['-z', [1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]]]) if (!no.split(' ').includes(f)) S.quad(...q.map(c => p(...c)), col); return S; },
    to(k, deg = 0, warp = null, ...at) {
      const made = new Map(); if (C.some(Array.isArray)) { C.forEach((c, i) => { const q = c[0] + '|' + (typeof c[1] === 'function' ? 'f' : c[1]); let m = made.get(q); if (!m) made.set(q, m = [c, bag()]); const p = P.slice(i * 9, i * 9 + 9); m[1].tri(p.slice(0, 3), p.slice(3, 6), p.slice(6), c[2]); }); for (const [c, b] of made.values()) { k.as(c[0], c[1]); b.to(k, deg, warp, ...at); } return k; }
      const g = new T.BufferGeometry(), q = new Float32Array(P); if (warp) for (let i = 0; i < q.length; i += 3) { const w = warp(q[i], q[i + 1], q[i + 2]); q[i] = w[0]; q[i + 1] = w[1]; q[i + 2] = w[2]; } g.setAttribute('position', new T.BufferAttribute(q, 3)); let n = 0; return k.add(crease(mergeVertices(g, 1e-4), deg), (p, m) => { const c = C[floor(n++ / 3)]; return typeof c === 'function' ? c(p, m) : c; }, ...at); },
  }; return S;
}
const ring = (n, r, y, f = null, a0 = 0) => Array.from({ length: n }, (_, j) => { const a = a0 - j / n * TAU, q = f ? f(a, y, r) : r; return [cos(a) * q, y, sin(a) * q]; });      // lace(lower, upper) looks outwards
// a wheel lying flat, its hole along y. prof: [radius, height] from the lower lip outwards and back to the upper one
function rolled(S, prof, n, col) { const R = prof.map(([r, y]) => ring(n, r, y)); for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < n; j++) { const q = (j + 1) % n; S.quad(R[i][j], R[i][q], R[i + 1][q], R[i + 1][j], col(i, j)); } }
const LUG = ['#48423c', '#37322d'], GREY = '#4b453f', CREAM = '#a59b86', SAND = '#9a6a48', SANDLO = '#6f4630';

// The land stands these things upright on slopes. A cone of earth, its point inside the thing: on flat ground nobody sees it, on a slope it holds up the lower side
const mound = (k, n, x, z, top, rx, rz, foot) => { const S = bag(), a = ring(n, 1, -foot).map(([u, y, w], i) => [x + u * rx * (1 + hash(i, 3) * .2), y, z + w * rz * (1 + hash(i, 4) * .2)]), c = (p, m) => mixc('#40261b', '#653f2b', .4 + m.y * .3 + hash(floor(p.x * 9), floor(p.z * 9), 2) * .25); for (let i = 0; i < n; i++) S.tri([x, top, z], a[i], a[(i + 1) % n], c); k.as('concrete'); S.to(k, 75); };

/* ---------- cars that went through the press: bonnet, cabin, boot, arches, grille and lamps are all still there, only the roof has come down ---------- */
function wreck(k, o, ...at) {
  const S = bag(), eaten = (p, n) => o.rust + v3(p.x * 1.3 + o.seed * 7, p.y * 1.6, p.z * 1.1) * .22 + max(0, .42 - p.y) * .9 + max(0, n.y) * .10, c = ['paint', eaten, o.c], low = c, dark = ['plain', 0, p => mixc('#1b1817', '#4a3d34', (p.y - .66) * 1.7)], chrome = ['iron', .42, '#a59d8d'], black = ['plain', 0, '#191514'], W = .86, w = .80;
  const F = 2.16, E = -2.16, [cowl, back, rf, rb] = o.cabin, hood = .71, belt = .75, tail = o.tail, sh = .46, sill = .14;
  for (const s of [-1, 1]) {
    const q = (a, b, d, e, l) => s > 0 ? S.quad(a, b, d, e, l) : S.quad(e, d, b, a, l), t = (a, b, d, l) => s > 0 ? S.tri(a, b, d, l) : S.tri(d, b, a, l), X = (y, z, x = W) => [s * x, y, z], Z = [F, 1.68, 1.0, -.98, -1.66, E];
    const mid = Z.map((z, i) => X(sh, z, i % 5 ? W + .035 : W - .035)), foot = Z.map((z, i) => X(i % 5 ? sill : .26, z, W - .03));
    for (const i of [0, 2, 4]) q(foot[i], foot[i + 1], mid[i + 1], mid[i], low);
    for (const [i, z0, z1] of [[1, 1.55, 1.13], [3, -1.11, -1.53]]) { const a = X(.41, z0), b = X(.41, z1); t(foot[i], a, mid[i], low); q(a, b, mid[i + 1], mid[i], low); t(b, foot[i + 1], mid[i + 1], low); }      // the arches
    const up = [X(hood, F, W - .04), X(belt, cowl), X(belt, back), X(tail, E, W - .04)]; t(mid[0], mid[1], up[0], c); t(mid[1], up[1], up[0], c); t(mid[1], mid[2], up[1], c); t(mid[2], mid[3], up[1], c); t(mid[3], up[2], up[1], c); t(mid[3], mid[4], up[2], c); t(mid[4], up[3], up[2], c); t(mid[4], mid[5], up[3], c);
    q(up[1], up[2], X(belt, back, w), X(belt, cowl, w), c);      // the ledge below the windows
    const a = X(belt, cowl, w), b = X(belt, back, w), e = X(o.roof[1], rb, .64), d = X(o.roof[0], rf, .64), g = (u, v, f) => [lerp(u[0], v[0], f) + s * .012, lerp(u[1], v[1], f), lerp(u[2], v[2], f)]; q(a, b, e, d, dark);
    const post = (f0, f1, g0, g1) => q(g(a, b, f0), g(a, b, f1), g(d, e, g1), g(d, e, g0), c); post(0, .05, 0, .07); post(.44, .50, .46, .54); post(.90 - o.wide, 1, .86 - o.wide, 1);
    q(X(.1, F - .2, W - .2), X(.1, E + .2, W - .2), X(.6, E + .2, W - .2), X(.6, F - .2, W - .2), dark);      // dark behind the arches
    for (const z of o.wheels[s > 0 ? 1 : 0]) { const l = Array.from({ length: 8 }, (_, i) => { const u = i / 8 * TAU * -s; return X(.25 + sin(u) * .245, z + cos(u) * .27, W - .07); }), m = X(.25, z, W - .05); for (let i = 0; i < 8; i++) S.tri(m, l[i], l[(i + 1) % 8], ['plain', 0, p => abs(p.y - .25) + abs(p.z - z) < .1 ? '#8b7a66' : '#35312d']); }
    // lamps in front, lights behind
    S.fan(Array.from({ length: 6 }, (_, i) => { const u = i / 6 * TAU; return [s * .655 + cos(u) * .115, .48 + sin(u) * .105, F + .025]; }), o.blind === s ? black : ['glaze', 0, '#b9b3a2']); S.quad(...[[.06, .3], [-.06, .3], [-.06, .56], [.06, .56]].map(([x, y]) => [s * .68 + x, y + (tail - .7) * .5, E - .02]), ['glaze', 0, '#6d2f26']);
  }
  // bonnet, face with the grille, boot, tail
  const f = [-W + .04, -.48, .48, W - .04].map(x => [x, hood + (abs(x) < .5 ? .03 : 0), F]), g = [-W + .03, -.48, .48, W - .03].map(x => [x, .26, F]), m = [0, belt + .03 + o.hump, cowl]; S.tri(f[0], f[1], [-W, belt, cowl], c).tri(f[1], m, [-W, belt, cowl], c).tri(f[1], f[2], m, c).tri(f[2], [W, belt, cowl], m, c).tri(f[2], f[3], [W, belt, cowl], c);
  S.quad(g[0], g[1], f[1], f[0], c).quad(g[2], g[3], f[3], f[2], c).quad(g[1], g[2], f[2], f[1], black); for (const y of [.40, .53]) S.quad([-.47, y, F + .025], [.47, y, F + .025], [.47, y + .035, F + .025], [-.47, y + .035, F + .025], chrome);
  S.quad([-.9, .2, F + .09], [.9, .2, F + .09], [.9, .33, F + .1], [-.9, .33, F + .1], chrome).quad([-.9, .33, F + .1], [.9, .33, F + .1], [.9, .33, F - .02], [-.9, .33, F - .02], chrome);
  S.quad([-W, belt, back], [W, belt, back], [W - .04, tail, E], [-W + .04, tail, E], c).quad([W - .03, .26, E], [-W + .03, .26, E], [-W + .04, tail, E], [W - .04, tail, E], c).quad([.9, .2, E - .08], [-.9, .2, E - .08], [-.9, .34, E - .05], [.9, .34, E - .05], chrome);
  const r = [[-.67, o.roof[0], rf], [.67, o.roof[0], rf], [.67, o.roof[1], rb], [-.67, o.roof[1], rb]], sag = [o.sag[0], o.sag[1], (rf + rb) / 2]; for (let i = 0; i < 4; i++) S.tri(r[i], r[(i + 1) % 4], sag, c);
  S.quad([-w, belt, cowl], [w, belt, cowl], [.64, o.roof[0], rf], [-.64, o.roof[0], rf], dark).quad([w, belt, back], [-w, belt, back], [-.64, o.roof[1], rb], [.64, o.roof[1], rb], dark); const u = W - .03, under = ['iron', .95, '#5b3a29'], keel = [[.26, E], [sill, -1.66], [sill, 1.68], [.26, F]]; S.lace(keel.map(([y, z]) => [u, y, z]), keel.map(([y, z]) => [-u, y, z]), under);
  const e = o.seed * 3.7; S.to(k, 24, (x, y, z) => { const h = lerp(y, .46, smooth(1.7, 2.1, abs(z))); return [x + v3(h * 1.3 + e, z * .9, e) * .09 * (h > .2 ? 1 : .3) + v3(z * 2.1 + e, h, 3, 4) * .035, y + (v3(x * 1.1 + e, z * .8, e, 2) * .10 + v3(x * 2.3, z * 2.1 + e, 1, 5) * .035) * clamp(y * 1.6), z + v3(x * 1.4 + e, h * 1.6, sign(z) * 3.1, 7) * .11]; }, ...at);      // at both ends straight edges stay straight, or a gap opens beside the lamps
}
export function carstack(k) {
  mound(k, 9, 0, 0, .6, 1.9, 2.5, 2.2);
  wreck(k, { c: '#99896b', rust: .55, seed: 1, cabin: [.92, -1.2, .42, -.8], roof: [.94, 1.0], sag: [.12, .86], wheels: [[1.34], []], hump: .05, blind: 1, tail: .76, wide: 0 }, .02, -.03, .06, 0, .06, .02);
  wreck(k, { c: '#65777a', rust: .46, seed: 2, cabin: [.8, -1.95, .36, -1.8], roof: [1.0, .92], sag: [-.15, .84], wheels: [[], [-1.32]], hump: 0, blind: 0, tail: .75, wide: 0 }, -.06, .835, .1, .03, PI - .11, -.02);      // an estate car, the other way round
  wreck(k, { c: '#83503f', rust: .48, seed: 3, cabin: [.55, -1.0, .05, -.75], roof: [1.02, .96], sag: [.1, .9], wheels: [[1.34], [-1.32]], hump: -.03, blind: -1, tail: .83, wide: .08 }, .07, 1.695, -.02, -.03, .15, .03);
}

/* ---------- drums: two rolled ribs, a rim, a lid lower than the rim with its plugs, dents; one open and rusted through, one on its side ---------- */
function drum(k, o, ...at) {
  const S = bag(), n = 12, R = .285, dent = (a, y, r) => { let q = r; for (const [b, h, d, w] of o.dents) { const u = Math.atan2(sin(a - b), cos(a - b)); q -= d * Math.exp(-(u * u) / (w * w) - ((y - h) / .17) ** 2); } return q + sin(a * 2) * .006; }, L = (r, y) => ring(n, r, y, dent, o.a || 0);
  const eaten = (p, n) => o.rust + v3(p.x * 3 + o.seed * 7, p.y * 2.6, p.z * 3) * .25 + (o.lie ? 0 : max(0, .22 - p.y) * 1.6) + max(0, hypot(p.x, p.z) - R - .006) * 16 + max(0, n.y) * .06, paint = ['paint', eaten, o.c], wall = paint, rim = paint, hole = ['plain', 0, '#150e0b'];
  const rows = [[R, o.lie ? 0 : -.34], [R, .265, wall], [R + .018, .285, rim], [R, .305, rim], [R, .555, o.band ? ['paint', eaten, o.band] : wall], [R + .018, .575, rim], [R, .595, rim], [R, .835, wall], [R + .012, .852, rim], [R - .012, .862, rim]];
  for (let i = 1; i < rows.length; i++) S.lace(L(rows[i - 1][0], rows[i - 1][1]), L(rows[i][0], rows[i][1]), rows[i][2], true); const top = L(R - .012, .862);
  if (o.open) { const l = L(R - .02, o.open); S.lace(top, l, ['plain', 0, '#2a1a14'], true); for (let j = 0; j < n; j++) S.tri([.02, o.open + .07, 0], l[j], l[(j + 1) % n], ['concrete', 0, '#8a5a3c']); }
  else { const l = L(R - .018, .836); S.lace(top, l, rim, true); for (let j = 0; j < n; j++) S.tri([.02, .836 - o.sink, .02], l[j], l[(j + 1) % n], paint); for (const [x, z, r] of [[.17, .05, .034], [-.15, -.09, .022]]) { const u = ring(6, r, .856).map(p => [p[0] + x, p[1], p[2] + z]), v = ring(6, r, .80).map(p => [p[0] + x, p[1], p[2] + z]); S.lace(v, u, ['iron', .8, '#6a5a4c'], true).fan(u, ['iron', .4, '#9d9078']); } }
  if (o.lie) S.fan(L(R, 0).reverse(), wall);
  for (const [a, y, r] of o.holes || []) { const q = dent(a, y, R) + .007, d = r / R; S.fan([[-1, -.3], [-.35, -1], [.7, -.8], [1, .25], [.2, 1], [-.8, .7]].map(([u, v]) => [cos(a - u * d) * q, y + v * r, sin(a - u * d) * q]), hole); }
  S.to(k, 42, null, ...at);
}
export function drums(k) {
  drum(k, { c: '#7d4a3a', seed: 1, dents: [[.9, .44, .07, .5], [3.9, .7, .05, .4]], sink: .02, rust: .50 }, 0, 0, 0, .015, .4, 0);
  drum(k, { c: '#586a6a', seed: 2, a: .2, dents: [[-.4, .6, .06, .6], [2.2, .2, .05, .4]], open: .5, rust: .52, holes: [[.5, .16, .06], [1.0, .42, .035], [3.6, .2, .05]] }, .62, 0, .12, 0, 1.2, -.03);
  drum(k, { c: '#8a7a55', seed: 3, a: .1, dents: [[1.9, .42, .05, .4], [4.9, .44, .10, .6]], sink: 0, rust: .50, band: '#7f7967' }, .25, 0, -.6, -.02, 2.6, .02);
  drum(k, { c: '#7d6a52', seed: 4, lie: 1, dents: [[0, .43, .08, .7], [2, .7, .05, .5]], sink: .035, rust: .6, holes: [[3.9, .44, .055]] }, -.75, .19, -.08, PI / 2, 0, 0);
}

/* ---------- tyres: blocks on the tread, a pale wall on one of them, and the sand of many years ---------- */
function tyre(k, R, w, o, ...at) {
  const S = bag(), n = 14, rb = R * .56, P = [[rb, .10 * w], [R - .025, .06 * w], [R, .5 * w], [R - .025, .94 * w], [rb, .88 * w]], kind = ['side', 'tread', 'tread', 'side']; if (o.first) { P.shift(); kind.shift(); } if (o.white) { P.splice(P.length - 1, 0, [R * .80, w * 1.01]); kind.push('white'); } if (o.both) { P.unshift([rb + .05, .28 * w]); kind.unshift('in'); P.push([rb + .05, .72 * w]); kind.push('in'); }
  const dusty = (a, b) => (p, m) => mixc(a, SAND, max(0, m.y) * b * (.5 + v3(p.x * 6, p.y * 6, p.z * 6, 2) * .5)), skin = { side: dusty(GREY, o.both ? .08 : .34), white: dusty(CREAM, .4), in: '#1b1917' }; rolled(S, P, n, (i, j) => kind[i] === 'tread' ? LUG[(j + i) % 2] : skin[kind[i]]);
  if (o.sand) { const l = ring(n, rb + .012, .80 * w); for (let j = 0; j < n; j++) S.tri([.03, w, -.02], l[j], l[(j + 1) % n], earth(SANDLO, SAND)); } S.to(k, 36, null, ...at);
}
export function tyres(k) {
  const r = rng(16); let y = -.03; for (const [R, w, o] of [[.375, .20, { first: 1 }], [.36, .185, {}], [.375, .20, {}], [.335, .17, {}], [.36, .19, { white: 1, sand: 1 }]]) { tyre(k, R, w, o, (r() - .5) * .10, y, (r() - .5) * .10, (r() - .5) * .03, r() * 6, (r() - .5) * .03); y += w - .012; }
  tyre(k, .345, .17, { both: 1 }, .545, .27, .09, 0, 0, -1.2);      // one leans on the pile
  mound(k, 6, 0, 0, .28, .92, .92, .5); const S = bag(), a = ring(6, .30, -.12).map(([x, q, z]) => [x * .7 + .70, q, z * 1.1 + .08]); for (let j = 0; j < 6; j++) S.tri([.66, .06, .09], a[j], a[(j + 1) % 6], earth(SANDLO, '#7f563d')); S.to(k, 70);
}

/* ---------- a bale: cars and cans pressed to a block. Folded sheets lie in layers, each has a little of its paint; two bands hold it, and there it is drawn in ---------- */
export function bale(k) {
  const S = bag(), n = 4, m = 6, PAL = ['#7d4a33', '#6b4030', '#8c6242', '#7b7d78', '#5f6c6e', '#a59a80', '#7a3f34', '#84714c', '#5b4537', '#6f5a48'], X = .645, Z = .615, r = rng(23), H = 1.2;
  // round the block in 16 columns: side 0 looks to +z, 1 to +x, 2 to -z, 3 to -x. The bands run over 0, the top and 2
  const at = (i, j) => { i = (i + 16) % 16; const s = floor(i / 4), u = i % 4, c = (u - 2) / 2, held = u % 2 && s % 2 === 0, h = q => hash(i * 7 + q, j, 21), e = held ? .004 : u === 0 ? (h(1) - .7) * .07 : (j % 2 ? .05 : -.035) * (.3 + h(1)) + (h(2) - .5) * .05, f = held ? c * .66 : c + (u ? (h(3) - .5) * .26 : 0), g = u ? 0 : -e, y = j === 0 ? -.24 : j === m ? H - (held ? 0 : h(4) * .05) : j / m * H + sin(i * .9 + j * 1.7) * .035 + (held ? 0 : (h(4) - .5) * .15); return s === 0 ? [f * X + g, y, Z + e] : s === 1 ? [X + e, y, -f * Z - g] : s === 2 ? [-f * X - g, y, -Z - e] : [-X - e, y, f * Z + g]; };
  let col = PAL[0], left = 0; const next = () => { if (left-- <= 0) { let c = PAL[r() * 10 | 0]; if (c === col) c = PAL[r() * 10 | 0]; col = c; left = 2 + r() * 3.4 | 0; } return '#' + new T.Color(col).multiplyScalar(.74 + r() * .36).getHexString(); };
  for (let j = 0; j < m; j++) for (let i = 0; i < 16; i++) { const a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1), q = next(); if ((i + j) % 2) S.quad(a, b, c, d, q); else S.quad(b, c, d, a, q); }
  const G = (i, j) => j === 0 ? at(i, m) : j === n ? at(12 - i, m) : i === 0 ? at(16 - j, m) : i === n ? at(4 + j, m) : [lerp(at(i, m)[0], at(12 - i, m)[0], j / n) + (i % 2 ? 0 : (hash(i, j, 5) - .5) * .12), H + (i % 2 ? 0 : (hash(i, j, 6) - .35) * .10), Z - j / n * 2 * Z + (hash(i, j, 7) - .5) * .1];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) S.quad(G(i, j), G(i + 1, j), G(i + 1, j + 1), G(i, j + 1), next());
  // loose ends that the press did not catch
  for (const [s, u, y, l, w] of [[0, .05, .84, .14, .2], [1, .2, .42, .13, .26], [2, -.1, .62, .15, .22], [3, .25, .95, .12, .18], [1, -.35, .86, .1, .16]]) { const p = (a, y1, o) => s === 0 ? [a, y1, Z + o] : s === 1 ? [X + o, y1, -a] : s === 2 ? [-a, y1, -Z - o] : [-X - o, y1, a], c = next(), a = p(u - w, y, -.03), b = p(u + w, y + .03, -.03), d = p(u + w * .6, y - .07, l), e = p(u - w * .7, y + .06, l * .8); S.quad(a, b, d, e, c).quad(a, e, d, b, c); }
  k.as('paint', p => .50 + v3(p.x * 2.3, p.y * 3.3, p.z * 2.3, 4) * .45); S.to(k, 14);
  const Q = bag(), iron = '#8b8073', e = .016; for (const x of [-.33 * X, .33 * X]) { const a = x - .024, b = x + .024; Q.quad([a, -.2, Z + e], [b, -.2, Z + e], [b, H + e, Z + e], [a, H + e, Z + e], iron).quad([a, H + e, Z + e], [b, H + e, Z + e], [b, H + e, -Z - e], [a, H + e, -Z - e], iron).quad([b, -.2, -Z - e], [a, -.2, -Z - e], [a, H + e, -Z - e], [b, H + e, -Z - e], iron); } k.as('iron', .5); Q.to(k);
}

/* ---------- wire, thrown down as it came off the drum: turn upon turn, the ends sprung loose ---------- */
export function coil(k) {
  const r = rng(40), n = 15, turns = 8, L = [], T0 = Array.from({ length: turns + 1 }, () => [r() * TAU, r() * .05, (r() - .5) * .06, (r() - .5) * .06, r()]);
  const wire = (l, rad, col) => { const S = bag(), R = l.map((p, i) => { const a = V(...l[max(0, i - 1)]), d = V(...l[min(l.length - 1, i + 1)]).sub(a).normalize(), s = V(0, 1, 0).cross(d).normalize(), t = V().crossVectors(d, s); return [0, 1, 2].map(j => { const w = j / 3 * TAU + .5; return V(...p).addScaledVector(s, cos(w) * rad).addScaledVector(t, sin(w) * rad).toArray(); }); }); for (let i = 0; i < R.length - 1; i++) S.lace(R[i], R[i + 1], col, true); S.to(k, 130); };
  k.as('iron', .9); for (let i = 0; i <= turns * n; i++) { const f = i / n, q = min(turns - 1, floor(f)), e = f - q, a = f * TAU, g = m => lerp(T0[q][m], T0[q + 1][m], e), R = .36 + g(4) * .12 + sin(a * 2 + 1) * .02; L.push([cos(a) * R + g(2), .012 + f * .0145 + max(0, sin(a + q * 1.9)) * g(1), sin(a) * R * .92 + g(3)]); }
  for (let t = 0; t < turns; t++) wire(L.slice(t * n, (t + 1) * n + 1), .0125, ['#a4552c', '#6b341f', '#8c4626', '#5a3a2c', '#b0672f', '#7a3d22', '#94502c', '#6b5a4c'][t]);
  const loose = (l, c) => wire(new T.CatmullRomCurve3(l.map(p => V(...p))).getPoints(7).map(p => p.toArray()), .0125, c), a = L[0], b = L[turns * n]; loose([a, [a[0] + .03, .03, a[2] - .14], [a[0] + .1, .012, a[2] - .30], [a[0] + .06, .05, a[2] - .46], [a[0] - .08, .008, a[2] - .55]], '#a4552c'); loose([b, [b[0] + .02, b[1] + .03, b[2] + .13], [b[0] - .08, .12, b[2] + .30], [b[0] - .24, .03, b[2] + .44], [b[0] - .44, .006, b[2] + .47]], '#6b5a4c');
  for (const i of [2, 7, 12]) { const l = Array.from({ length: turns }, (_, t) => L[i + t * n]), q = l.map(p => hypot(p[0], p[2])), m = floor(turns / 2), u = [l[m][0] / q[m], l[m][2] / q[m]], r0 = min(...q) - .022, r1 = max(...q) + .022, h = max(...l.map(p => p[1])) + .018, c = bag(), o = (r, y, s) => [u[0] * r - u[1] * s, y, u[1] * r + u[0] * s], k0 = [[r1, .004], [r1 - .012, h], [r0 + .012, h], [r0, .004]]; for (let j = 0; j < 3; j++) c.quad(o(...k0[j], .018), o(...k0[j], -.018), o(...k0[j + 1], -.018), o(...k0[j + 1], .018), '#8b8073'); c.to(k); }      // three ties
}

/* ---------- sheets off a roof: two with waves, one of bare zinc and one that was painted blue; a cream one whose end has been bent up, a folded one that is all rust, a pipe ---------- */
export function sheets(k) {
  const blotch = (w, q) => p => w + v3(p.x * 2.1 + q, 1, p.z * 2.1, q) * .3;
  const waves = (n, w, l, h, mat, bend, ...at) => { const S = bag(), a = [], b = [], [kind, wear, c] = mat, dim = '#' + new T.Color(c).multiplyScalar(.42).getHexString(); for (let i = 0; i <= n; i++) { const x = (i / n - .5) * w, y = i % 2 ? h : 0, d = bend(i / n); a.push([x, y + d, l / 2 + (hash(i, 7) - .5) * .05]); b.push([x, y + d * .7, -l / 2 + (hash(i, 8) - .5) * .05]); } S.lace(a, b, [kind, wear, (p, m) => m.x > 0 ? c : dim]).to(k, 0, null, ...at); };
  waves(12, 1.25, .92, .052, ['iron', blotch(.42, 3), '#8d9290'], t => .015 - 4 * (t - .5) ** 2 * .05, -.24, .03, .10, .03, -.72, .02);
  waves(8, .8, .74, .050, ['paint', blotch(.50, 5), '#587885'], t => .10 * sin(t * PI) - .05, .48, .05, -.20, -.02, 2.50, -.03);
  const S = bag(), e = [[-.45, -.03], [-.16, .03], [.16, .045], [.40, .20]]; S.lace(e.map(([x, y]) => [x, y, .30 - y * .4]), e.map(([x, y]) => [x, y * .8, -.30 + y * .3]), ['paint', blotch(.56, 8), '#978a6e']).back().to(k, 20, null, .40, .035, .60, 0, .70, 0);
  const Q = bag(), d = [[-.42, -.04], [-.05, .05], [.42, -.03]]; Q.lace(d.map(([x, y]) => [x, y, .26]), d.map(([x, y]) => [x, y + .01, -.24]), ['iron', .8, '#7d6a5c']).to(k, 0, null, -.50, .035, -.60, 0, .86, 0);
  const R = bag(), u = [-.62, .08, .62], v = [.66, .10, -.16]; R.rod(u, v, .045, ['iron', .7, '#7d6a5c'], 6).to(k, 65); lid(bag(), u, v, .044, 6, ['plain', 0, '#1b1411']).to(k);
}
// the dark end of a pipe at b
function lid(S, a, b, r, n, col) { const d = V(...b).sub(V(...a)).normalize(), s = V(d.y, d.z, -d.x).cross(d).normalize(), t = V().crossVectors(d, s); return S.fan(Array.from({ length: n }, (_, i) => { const u = i / n * TAU; return V(...b).addScaledVector(s, cos(u) * r).addScaledVector(t, sin(u) * r).addScaledVector(d, -.012).toArray(); }), col); }

/* ---------- a heap: rusty earth, and in it what was worth too little to fetch. Everything lies on the slope or sticks in it ---------- */
export function heap(k) {
  const H = (x, z) => { const q = hypot(x / 2.42, z / 2.2), e = max(0, 1 - q * q); return 1.34 * e ** .8 * (1 + v3(x * .9, 2, z * .9, 6) * .28) - max(0, q - 1) * 3; }, n = 14, soil = (p, n) => mixc('#3f2a20', '#94664b', .42 + n.y * .12 + v3(p.x * 2.6, p.y * 2, p.z * 2.6, 3) * .9);
  { const S = bag(), R = [.34, .68, .95, 1.16].map((f, i) => Array.from({ length: n }, (_, j) => { const a = -j / n * TAU, q = f * (1 + (hash(i, j, 3) - .5) * .12), x = cos(a) * 2.42 * q, z = sin(a) * 2.2 * q; return [x, i === 3 ? -1.25 : H(x, z), z]; })); for (let i = 3; i > 0; i--) S.lace(R[i], R[i - 1], soil, true); for (let j = 0; j < n; j++) S.tri([.05, H(.05, 0), 0], R[0][j], R[0][(j + 1) % n], soil); k.as('concrete'); S.to(k, 55); }
  // flat on the slope at x, z: yaw turns it, tip lifts its far end, lift in metres
  const on = (x, z, yaw, tip = 0, lift = 0, roll = 0) => { const e = .25, N = V(H(x - e, z) - H(x + e, z), 2 * e, H(x, z - e) - H(x, z + e)).normalize(), q = new T.Quaternion().setFromUnitVectors(V(0, 1, 0), N).multiply(new T.Quaternion().setFromEuler(new T.Euler(0, yaw, 0))).multiply(new T.Quaternion().setFromEuler(new T.Euler(tip, 0, roll))), a = new T.Euler().setFromQuaternion(q); return [x + N.x * lift, H(x, z) + N.y * lift, z + N.z * lift, a.x, a.y, a.z]; };
  const waves = (w, l, m, c, wear, at) => { const Q = bag(), row = t => Array.from({ length: m + 1 }, (_, i) => [(i / m - .5) * w, (i % 2 ? .05 : 0) + sin(t * 2.6) * .16 + (i / m - .5) ** 2 * -.25, (.5 - t) * l]); Q.lace(row(0), row(.55), c).lace(row(.55), row(1), c).back(); k.as('paint', wear); Q.to(k, 10, null, ...at); };
  waves(1.75, 1.55, 10, '#858c8a', .66, on(1.15, 1.05, .7, -.10, .05)); waves(1.35, 1.6, 8, '#687f81', .60, on(-1.05, -1.05, 2.6, .10, .05));
  const torn = (w, l, s, c, wear, kind, at) => { const Q = bag(), row = z => [0, 1, 2, 3].map(i => [(i / 3 - .5) * w + (hash(i, z, s) - .5) * .12, v3(i * .9 + s, z * 1.3, s) * .2 * w, (.5 - z / 2) * l + (hash(i, z, s + 1) - .5) * .14]); Q.lace(row(0), row(1), c).lace(row(1), row(2), c).back(); k.as(kind, wear); Q.to(k, 16, null, ...at); };
  for (const [w, l, s, c, wear, kind, ...at] of [[1.35, 1.1, 3, '#8f4c37', .56, 'paint', -.45, 1.5, .3, -.05, .07], [1.25, 1.1, 5, '#aa9d7f', .6, 'paint', -1.75, .35, 1.4, -.10, .06], [1.3, 1.25, 9, '#6d4430', .85, 'iron', .35, -1.45, 2.9, -.06, .06], [1.15, 1.2, 12, '#85704a', .66, 'paint', 1.75, -.55, .2, .10, .07], [1.0, .9, 15, '#62412f', .9, 'iron', .45, .45, 1.9, -.2, .10], [1.1, .8, 21, '#77787a', .8, 'iron', -.55, .1, 2.4, -.12, .08], [1.0, .75, 27, '#5f6b60', .62, 'paint', -1.15, 1.55, 4.0, .05, .03], [1.2, .8, 33, '#7d4a36', .7, 'paint', -2.0, -.55, 1.2, .1, .02]]) torn(w, l, s, c, wear, kind, on(...at));
  // a door: skin, the frame of its window, a handle
  { const Q = bag(), c = '#56757a', w = .52, d = .045; Q.box(-w, w, -.36, .30, -d, d, c, '-y').rod([-w + .03, .28, 0], [-.18, .74, 0], .035, c, 4).rod([-.20, .73, 0], [w - .05, .72, 0], .035, c, 4).rod([w - .05, .74, 0], [w - .03, .28, 0], .035, c, 4).box(.26, .44, .16, .20, d, d + .03, '#a59d8d', '-z'); k.as('paint', .42); Q.to(k, 20, null, 1.72, .78, .62, -.48, 1.0, .22); }
  // a fender: the arch, the rounded top, a hole where the lamp was
  { const Q = bag(), c = '#8d4a3a', a = [[-.72, -.14], [-.40, -.14], [-.30, .12], [-.08, .24], [.16, .12], [.27, -.14], [.66, -.14]].map(([x, y]) => [x, y, .16]), top = [[-.72, .24], [-.45, .34], [-.25, .385], [0, .40], [.25, .40], [.48, .36], [.66, .26]], b = top.map(([x, y]) => [x, y, .16]), e = top.map(([x, y]) => [x * .98, y + .05, 0]), f = top.map(([x, y]) => [x * .96, y + .02, -.2]); Q.lace(a, b, c).lace(b, e, c).lace(e, f, c).back(); Q.fan(Array.from({ length: 6 }, (_, i) => [.685, .06 + sin(i / 6 * TAU) * .12, .02 - cos(i / 6 * TAU) * .12]), '#1a1513'); k.as('paint', .45); Q.to(k, 45, null, ...on(-.55, .85, .5, -.95, .10, .05)); }
  // a rim, a tyre, pipes, beams
  { const Q = bag(), c = '#a19a8a', d = '#6d5a4c'; rolled(Q, [[.235, 0], [.195, .03], [.195, .10], [.235, .135], [.16, .07], [.10, .10]], 9, i => i > 2 ? c : d); Q.fan(ring(9, .10, .10), '#5a4638'); k.as('iron', .5); Q.to(k, 40, null, ...on(.1, 1.95, 0, .55, .05)); }
  { const Q = bag(); rolled(Q, [[.20, .02], [.33, 0], [.355, .09], [.33, .18], [.20, .17], [.24, .05]], 11, (i, j) => i === 1 || i === 2 ? LUG[(i + j) % 2] : '#3b3733'); k.as('plain'); Q.to(k, 36, null, ...on(-1.95, .75, .9, -.25, .06, .1)); }
  const pipe = (a, b, r, c, wear) => { k.as('iron', wear); bag().rod(a, b, r, c, 6).to(k, 65); k.as('plain'); lid(bag(), a, b, r * .98, 6, '#17110f').to(k); };
  pipe([.3, .8, .2], [-.95, 1.72, -.35], .06, '#8a5a3c', .8); pipe([-.4, 1.1, -.4], [.95, 1.42, -1.25], .085, '#77706a', .6); pipe([1.2, .15, 1.0], [2.3, .30, 1.45], .055, '#9a5a32', .9); pipe([-1.1, .45, 1.1], [-2.0, .22, 1.75], .07, '#6f6a62', .7);
  { const Q = bag(), girder = (a, b, h, w, c) => { const u = V(...a), v = V(...b), d = V().subVectors(v, u).normalize(), s = V(0, 1, 0).cross(d).normalize(), t = V().crossVectors(d, s), P = (p, x) => V().copy(p).addScaledVector(t, x).toArray(); Q.bar(P(u, h), P(v, h), w, c, t.toArray()).bar(P(u, -h), P(v, -h), w, c, t.toArray()).bar(a, b, h * 2, c, s.toArray()); }; girder([-.2, .8, .6], [1.15, 1.75, -.45], .08, .15, '#7c4028'); girder([.5, .5, -1.0], [-.9, .62, -2.25], .07, .13, '#8a5230'); k.as('iron', .9); Q.to(k); }
  // a flattened drum, a cooker with its round window, lumps that rolled down
  { const Q = bag(), c = '#9c8753', L = (r, y) => ring(10, r, y).map(([x, q, z]) => [x * 1.22, q, z * .62 + sin(y * 5) * .04]); Q.lace(L(.28, 0), L(.28, .28), c, true).lace(L(.28, .28), L(.30, .31), '#7a5a30', true).lace(L(.30, .31), L(.28, .34), '#7a5a30', true).lace(L(.28, .34), L(.27, .82), c, true); Q.fan(L(.27, .82), '#5a3420').fan(L(.28, 0).reverse(), '#6a4428'); k.as('paint', .55); Q.to(k, 42, null, ...on(-.35, -.75, 2.2, 1.28, -.02)); }
  { const Q = bag(); Q.box(-.28, .28, -.34, .34, -.24, .24, '#c9c2ae', '-y').fan(Array.from({ length: 7 }, (_, i) => [cos(i / 7 * TAU) * .16, sin(i / 7 * TAU) * .16, .252]), '#2a2624'); k.as('paint', .34); Q.to(k, 0, (x, y, z) => [x + v3(x * 3, y * 3, z * 3, 8) * .1, y + v3(x * 3 + 5, y * 3, z * 3, 8) * .08, z], .75, .98, 1.02, -.35, .5, .3); }
  { const Q = bag(), r = rng(31); for (const [x, z, s] of [[2.25, .2, .2], [-2.2, -.9, .17], [.9, -2.0, .22], [-1.0, 2.05, .15], [1.5, 1.75, .13]]) { const a = r() * 6, y = max(0, H(x, z)) - .06, l = [0, 1, 2, 3].map(i => { const q = a - i * 1.57, e = s * (.7 + r() * .6); return [x + cos(q) * e, y, z + sin(q) * e]; }), t = [x + (r() - .5) * s, y + s * 1.1, z + (r() - .5) * s]; for (let i = 0; i < 4; i++) Q.tri(t, l[i], l[(i + 1) % 4], i % 2 ? '#7d4128' : '#99552f'); } k.as('iron', .9); Q.to(k); }
}

/* ---------- the crane: a lattice mast, the jib on its stays, cab, ballast. Seen from a kilometre away only its outline is left ---------- */
export function crane(k) {
  const c = p => mixc('#8f5c26', '#c79a45', .25 + p.y / 30 + v3(p.x, p.y * .6, p.z * .5) * .5), S = bag(), M = 16.4, n = 9, d = M / n;
  for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) for (const [u, v] of [[-x, 0], [0, -z]]) { const w = .2, a = [x, -.1, z], f = [x, M, z], g = [x + u * w, M, z + v * w], h = [x + u * w, -.1, z + v * w]; S.quad(a, h, g, f, c).quad(a, f, g, h, c); }
  for (let i = 0; i < n; i++) for (const s of [-1, 1]) { const y = i * d + .12, t = y + d, u = i % 2 ? 1 : -1; S.bar([s, y, -u], [s, t, u], .11, c, [s, 0, 0]).bar([-u, y, s], [u, t, s], .11, c, [0, 0, s]); if (i) S.bar([s, y, -1], [s, y, 1], .11, c, [s, 0, 0]).bar([-1, y, s], [1, y, s], .11, c, [0, 0, s]); }
  // the jib: two rails below, one above, both sides laced. It hangs a little at its end
  const J = 11, z0 = .9, z1 = 13.3, zj = i => lerp(z0, z1, i / J), yj = z => 17.75 - ((z - z0) / 12) ** 2 * .55, hj = z => lerp(1.0, .55, (z - z0) / 12), end = p => p.z > 11 ? O.set('#9a3f2a') : c(p), P = (s, z) => [s * .45, yj(z), z], Q = z => [0, yj(z) + hj(z), z], zm = zj(5), wire = '#3d332c';
  for (const s of [-1, 1]) for (const [a, b] of [[z0, zm], [zm, z1]]) S.rod(P(s, a), P(s, b), .075, end); for (const [a, b] of [[z0, zj(5.5)], [zj(5.5), z1 - .5]]) S.rod(Q(a), Q(b), .085, end);
  for (let i = 0; i < J; i++) { const a = zj(i), b = zj(i + 1), m = min((a + b) / 2, z1 - .5); for (const s of [-1, 1]) S.bar(P(s, a), Q(m), .075, end, [1, 0, 0]).bar(Q(m), P(s, b), .075, end, [1, 0, 0]); S.bar(P(i % 2 ? -1 : 1, a), P(i % 2 ? 1 : -1, b), .075, end, [0, 1, 0]); }
  // behind: the short arm with the ballast; above: the peak and the stays
  for (const s of [-1, 1]) S.rod([s * .5, 17.7, .9], [s * .5, 17.85, -4.7], .09, c).rod([s * .5, 17.8, .75], [0, 20.4, -.1], .075, c).rod([s * .5, 17.8, -.95], [0, 20.4, -.1], .075, c).rod([0, 20.35, -.1], [s * .5, 17.85, -4.1], .03, wire);
  S.bar([-.27, 19.1, .33], [.27, 19.1, .33], .1, c).rod([0, 20.35, -.1], Q(zj(4.5)), .03, wire).rod([0, 20.35, -.1], Q(zj(8.5)), .03, wire); for (const z of [-1.9, -3.0]) S.bar([-.5, 17.8, z], [.5, 17.8, z], .2, c, [0, 1, 0]); k.as('paint', p => .58 - p.y * .008); S.to(k);
  { const Q = bag(); for (const s of [-1, 1]) { for (const z of [-1.4, -2.2, -3.1]) Q.bar([s * .56, 17.75, z], [s * .56, 18.75, z], .05, '#a87f3a', [s, 0, 0]); for (const y of [18.3, 18.74]) Q.bar([s * .56, y, -1.35], [s * .56, y, -3.15], .05, '#a87f3a', [s, 0, 0]); } k.as('paint', .5); Q.to(k); }
  const I = bag(); I.box(-1.1, 1.1, 16.4, 16.62, -1.1, 1.1, '#6d5644').lace(ring(10, .8, 16.62), ring(10, .8, 17.0), '#4c4038', true); I.box(-.62, .62, 17.0, 17.72, -1.15, 1.05, '#8a5a30').box(-.4, .4, 17.9, 18.55, -2.9, -2.0, '#5d4a3c'); k.as('iron', .6); I.to(k, 40);      // ring, turntable, winch
  { const W = bag(), x0 = .66, x1 = 1.72, G = bag(), g = '#20282a'; W.box(x0, x1, 16.75, 18.2, .05, 1.75, '#a2492e'); k.as('paint', .38); W.to(k, 0, (x, y, z) => [x, y, z > 1 && y < 17 ? z - .35 : z]); k.as('paint', .5).box(1.2, .07, 1.9, '#7c3a26', 1.19, 18.23, .92, .04);
    G.quad([x0 + .1, 17.3, 1.64], [x1 - .1, 17.3, 1.64], [x1 - .1, 18.08, 1.765], [x0 + .1, 18.08, 1.765], g).quad([x1 + .015, 17.35, 1.5], [x1 + .015, 17.35, .25], [x1 + .015, 18.05, .25], [x1 + .015, 18.05, 1.6], g).quad([x1 - .1, 17.35, .035], [x0 + .1, 17.35, .035], [x0 + .1, 18.05, .035], [x1 - .1, 18.05, .035], g); k.as('glaze'); G.to(k); }
  { const W = bag(); for (const [a, b, h] of [[-4.75, -4.28, 1.75], [-4.22, -3.75, 1.75], [-3.69, -3.24, 1.35]]) W.box(-.62, .62, 17.95 - h, 18.1, a, b, (p, m) => mixc('#6d675e', '#9d968a', .5 + m.y * .3 + (p.y - 17) * .2)); for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) W.box(x - .42, x + .42, -1.0, .24, z - .42, z + .42, '#8f877a', '-y'); k.as('concrete'); W.to(k); }
  // trolley, rope and hook
  const W = bag(), G = bag(), zt = zj(7), yt = yj(zt) - .1, y = yt - 5.4, l = [[0, -.5], [0, -.74], [.2, -.92], [.17, -1.2], [-.05, -1.3], [-.24, -1.12]], r = [.05, .055, .075, .08, .065, .02]; W.box(-.5, .5, yt - .16, yt, zt - .4, zt + .4, '#5d4a3c'); for (const s of [-1, 1]) W.rod([s * .14, yt - .1, zt], [s * .10, y, zt + .12], .018, '#2f2825'); W.box(-.17, .17, y - .5, y, zt + .02, zt + .24, '#a87a34'); k.as('iron', .7); W.to(k);
  const R = l.map((p, i) => { const a = l[max(0, i - 1)], b = l[min(5, i + 1)], q = hypot(b[0] - a[0], b[1] - a[1]), tx = (b[0] - a[0]) / q, ty = (b[1] - a[1]) / q; return Array.from({ length: 4 }, (_, j) => { const w = j / 4 * TAU, e = cos(w) * r[i], f = sin(w) * r[i]; return [p[0] - ty * e, y + p[1] + tx * e, zt + .13 + f]; }); }); for (let i = 0; i < 5; i++) G.lace(R[i], R[i + 1], '#5d4636', true); G.to(k, 50);
}
