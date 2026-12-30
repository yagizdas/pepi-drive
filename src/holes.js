// What the eye points at on a car, and the marks that shots and clubs leave there.
//   see(from, dir, far, { skip, only })   the first thing drawn along a line: { t, p, n (towards the eye), own (car or part), car, p0, n0 (in own's axes, as it was before any dent), panes: [{ own, name, at, t, p }] on the way, under: a door or lid right behind a strip of trim }.
//     Colliders are boxes and stand up to 30 cm away from the metal, so bullets, clubs and thrown things ask this and not physics.
//   scar(own, hit, kind, size, dir)       one mark in own.state.scars: [x, y, z mm, normal %, kind, size mm, turn in degrees]. Everybody draws it from there, on the dented metal.
//   A big hole torn by a load of shot is a dent with a tenth number, its radius in cm: carwreck.js leaves the triangles out.
import * as T from 'three';
import { G, touch, is, get, system } from './core.js';
import { clamp, rng, MAT } from './lib.js';
import { panes, isDown, field, shapeOfCar } from './carwreck.js';
import { flow, bentOf } from './softcar.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), n = V(), A = V(), B = V(), C = V(), bary = V(), m4 = new T.Matrix4(), i4 = new T.Matrix4(), rc = new T.Raycaster(), sph = new T.Sphere(), ray = new T.Ray(), LID = new Set(['bumper', 'hood', 'trunk', 'door']);
export const round = e => e.kind.startsWith('wheel');
export const HOLE = 0, OUT = 1, PIT = 2, GRAZE = 3, SCUFF = 4, SLIT = 5, PATCH = 6;
export const skinned = e => !!e?.mesh && !e.mount && !e.gone && (!!e.rt?.cols && !e.state.bare || is(e, 'part') && LID.has(e.kind));
const owner = o => { while (o && o.userData.ent === undefined) o = o.parent; return o && get(o.userData.ent); };
const solid = m => { const k = Array.isArray(m) ? m[0] : m; return k.depthWrite !== false && k.visible !== false; };
function sheets(root) { const l = [], walk = o => { if (!o.visible || o.userData.ghost || /^beam/.test(o.name)) return; if (o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && o.geometry.attributes.position && (o.userData.glass || solid(o.material))) l.push(o); for (const k of o.children) walk(k); }; walk(root); return l; }
// where the metal under this hit was before anything bent it
function unbent(h, root, q) {
  const m = h.object, f = m.userData.fine; i4.copy(root.matrixWorld).invert().multiply(m.matrixWorld);
  if (f?.pos && m.geometry === f.g) { const P = m.geometry.attributes.position, i = h.faceIndex * 3; A.fromBufferAttribute(P, i); B.fromBufferAttribute(P, i + 1); C.fromBufferAttribute(P, i + 2); a.copy(h.point).applyMatrix4(m4.copy(m.matrixWorld).invert()); T.Triangle.getBarycoord(a, A, B, C, bary) || bary.set(1, 0, 0); A.fromArray(f.pos, i * 3); B.fromArray(f.pos, i * 3 + 3); C.fromArray(f.pos, i * 3 + 6); q.p0 = V().addScaledVector(A, bary.x).addScaledVector(B, bary.y).addScaledVector(C, bary.z); q.n0 = T.Triangle.getNormal(A, B, C, V()); }
  else { q.p0 = V().copy(h.point).applyMatrix4(m4.copy(m.matrixWorld).invert()); q.n0 = h.face.normal.clone(); }
  q.p0.applyMatrix4(i4); q.n0.transformDirection(i4);
}
function crackAt(m, p) { const g = m.geometry; g.boundingBox || g.computeBoundingBox(); const X = g.boundingBox, w = X.max.z - X.min.z > X.max.x - X.min.x ? 'z' : 'x'; a.copy(p).applyMatrix4(m4.copy(m.matrixWorld).invert()); return [clamp((a[w] - X.min[w]) / (X.max[w] - X.min[w] || 1), .02, .98), clamp((a.y - X.min.y) / (X.max.y - X.min.y || 1), .02, .98)].map(k => +k.toFixed(2)); }
export function see(from, dir, far = 160, { skip, only } = {}) {
  let best = null; ray.origin.copy(from); ray.direction.copy(dir); rc.set(from, dir); rc.near = 0; const panesOn = [];
  for (const e of only ? [only] : G.ents.values()) {
    if (e.id === skip || !skinned(e)) continue; sph.center.copy(e.mesh.position); sph.radius = e.rt ? (e.rt.reach || 3) + 1.2 : 2; if (sph.center.distanceToSquared(from) > (far + sph.radius) ** 2 || !ray.intersectsSphere(sph)) continue;
    e.mesh.updateWorldMatrix(true, true); rc.far = best ? best.t : far; const hits = rc.intersectObjects(sheets(e.mesh), false);
    let mine = null; for (const h of hits) {
      const own = owner(h.object); if (!own) continue; const m = h.object; if (mine) { if (h.distance > mine.t + .08) break; if (own !== mine.own && LID.has(own.kind) && !m.userData.glass) { unbent(h, own.mesh, mine.under = { own }); break; } continue; }
      if (m.userData.glass && m.name !== 'lens') { if ((own.state.glass?.[m.name]?.[0] || 0) < 2 && !isDown(m) && !panesOn.some(x => x.own === own && x.name === m.name)) panesOn.push({ own, name: m.name, at: crackAt(m, h.point), t: h.distance, p: h.point.clone() }); continue; }
      const N = n.copy(h.face.normal).transformDirection(m.matrixWorld), flip = N.dot(dir) > 0; if (flip) N.negate(); best = mine = { t: h.distance, p: h.point.clone(), n: N.clone(), own, car: e.rt?.cols ? e : null, mesh: m, panes: [] }; unbent(h, own.mesh, best); if (flip) best.n0.negate();
    }
  }
  panesOn.sort((x, y) => x.t - y.t); if (best) best.panes = panesOn.filter(x => x.t < best.t); else if (panesOn.length) best = { t: Infinity, own: null, car: null, panes: panesOn }; return best;
}
// sheet metal, which a bullet goes through; everything else only gets a pit
export const sheet = o => !!o.own && (o.own === o.car || LID.has(o.own.kind) && o.own.kind !== 'bumper');

/* ---------- the marks ---------- */
const MAX = 44, basis = (n, u, v) => { u.set(0, 1, 0); if (Math.abs(n.y) > .9) u.set(1, 0, 0); u.cross(n).normalize(); v.crossVectors(n, u); };
function entry(o, kind, size, dir) { const N = o.n0, u = V(), v = V(); basis(N, u, v); let turn = Math.random() * 360; if (dir) { a.copy(dir).transformDirection(m4.copy(o.own.mesh.matrixWorld).invert()); turn = Math.atan2(a.dot(v), a.dot(u)) * 57.3; } return [o.p0.x * 1000, o.p0.y * 1000, o.p0.z * 1000, N.x * 100, N.y * 100, N.z * 100, kind, size * 1000, turn].map(Math.round); }
export function scar(o, kind, size, dir) {
  if (!o?.own || !(o.own.rt || is(o.own, 'part')) || round(o.own)) return; const s = o.own.state, k = entry(o, kind, size, dir), L = s.scars ||= [], soft = kind === SCUFF || kind === GRAZE;
  if (soft) { const i = L.findIndex(q => q[6] === kind && Math.hypot(q[0] - k[0], q[1] - k[1], q[2] - k[2]) < k[7] * .7); if (i >= 0) L.splice(i, 1); } L.push(k); if (L.length > MAX) { const i = L.findIndex(q => q[6] === SCUFF || q[6] === GRAZE || q[6] === PIT); L.splice(Math.max(0, i), 1); } s.scarN = (s.scarN || 0) + 1; touch(o.own);
}
// a guest draws his own mark at once; it goes when the host's arrives
export function guess(o, kind, size, dir) { if (G.host || !o?.own?.mesh || round(o.own) || !(o.own.rt || is(o.own, 'part'))) return; const e = o.own; (e.guesses ||= []).push({ k: entry(o, kind, size, dir), t: G.time }); if (e.guesses.length > 16) e.guesses.shift(); e.guessN = (e.guessN || 0) + 1; }

// geometry: rings of points around a middle, each { r, z, colour }. Everything is a little larger than life, or nobody would see it from two metres
// The material differs from the car's own in nothing that needs a new shader: the first shot must not stutter
let mat = null; const steel = () => mat ||= Object.assign(MAT.metal.clone(), { roughness: .6, metalness: .45, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), col = new T.Color(), hue = {}, H = s => hue[s] ||= col.set(s).toArray();
const BLACK = '#060505', EDGE = '#a9a59c', BARE = '#7d7a73', PRIMER = '#46413c', DARK = '#1b1816';
function rings(out, R, segs, list, sx = 1) {                          // list: [radius, height, colour, how ragged]
  const pts = list.map(([r, z, , jag], i) => Array.from({ length: segs }, (_, k) => { const t = k / segs * 6.2832, l = r * (1 + (R() - .5) * jag); return [Math.cos(t) * l * sx, Math.sin(t) * l, z * (1 + (R() - .5) * jag * .8)]; }));
  for (let k = 0; k < segs; k++) { const j = (k + 1) % segs; out.push([[0, 0, list[0][1]], pts[0][k], pts[0][j], list[0][2], list[0][2]]); for (let i = 1; i < pts.length; i++) { out.push([pts[i - 1][k], pts[i][k], pts[i][j], list[i - 1][2], list[i][2], list[i][2]]); out.push([pts[i - 1][k], pts[i][j], pts[i - 1][j], list[i - 1][2], list[i][2], list[i - 1][2]]); } }
}
function streaks(out, R, s, count, long, wide, colour) { for (let i = 0; i < count; i++) { const y = (i - (count - 1) / 2) * wide * 2.4 * (.8 + R() * .4), x = (R() - .5) * long * .35, l = long * (.5 + R() * .5), w = wide * (.6 + R() * .7); out.push([[x - l, y, .0009], [x + l * .2, y - w, .0009], [x + l * .2, y + w, .0009], colour, colour]); out.push([[x + l * .2, y - w, .0009], [x + l, y + w * .3, .0009], [x + l * .2, y + w, .0009], colour, colour]); } }
function shape(k) {                                                    // triangles in the plane of the metal, x along the turn, z out of it
  const o = [], R = rng(k[0] * 31 + k[1] * 17 + k[2] * 7 + 5), s = k[7] / 1000, i = k[6];
  if (i === HOLE) rings(o, R, 11, [[s * .92, .0008, BLACK, .3], [s * 1.12, .0012, DARK, .3], [s * 1.35, s * .16 + .001, EDGE, .28], [s * 1.75, .0008, BARE, .35], [s * 2.15, .0005, PRIMER, .5]]);
  else if (i === OUT) { rings(o, R, 11, [[s * 1.05, .001, BLACK, .35], [s * 1.5, .0014, BARE, .4], [s * 2, .0006, PRIMER, .5]]); for (let t = 0; t < 7; t++) { const q = t / 7 * 6.2832 + R() * .4, r = s * 1.02, l = s * (1.25 + R() * .5), z = s * (.55 + R() * .5), f = .34 + R() * .12; o.push([[Math.cos(q - f) * r, Math.sin(q - f) * r, .001], [Math.cos(q + f) * r, Math.sin(q + f) * r, .001], [Math.cos(q) * l, Math.sin(q) * l, z], BARE, BARE, EDGE]); } }
  else if (i === PIT) rings(o, R, 9, [[s * .5, .0009, DARK, .3], [s, .0012, EDGE, .25], [s * 1.5, .0006, PRIMER, .5]]);
  else if (i === GRAZE) { rings(o, R, 12, [[s * .35, .0011, DARK, .3], [s * .6, .0012, EDGE, .3], [s * .95, .0006, BARE, .5]], 4.2); }
  else if (i === SCUFF) { streaks(o, R, s, 4, s * 1.15, s * .13, BARE); streaks(o, R, s, 3, s * .75, s * .07, EDGE); }
  else if (i === SLIT) rings(o, R, 14, [[s * .07, .001, BLACK, .35], [s * .10, .0045, EDGE, .3], [s * .17, .0008, BARE, .4]], 5);
  else if (i === PATCH) { rings(o, R, 10, [[s * .8, .0045, '#aaa398', .07], [s, .004, '#958e84', .07], [s * 1.05, .0006, '#3a332d', .1], [s * 1.16, .0005, '#3a332d', .12]]); for (let t = 0; t < 16; t++) { const q = t / 16 * 6.2832, x = Math.cos(q) * s, y = Math.sin(q) * s, r = .006 + R() * .003, g = t % 2 ? '#c9c2b4' : '#b0a99c'; for (let j = 0; j < 5; j++) { const u = j / 5 * 6.2832, w = (j + 1) / 5 * 6.2832; o.push([[x, y, .0085], [x + Math.cos(u) * r, y + Math.sin(u) * r, .002], [x + Math.cos(w) * r, y + Math.sin(w) * r, .002], g, g]); } } }
  return o;
}
const D0 = V(), E0 = V(), F0 = V(), U = V(), W = V(), N0 = V();
function draw(e, isCar) {                                              // all marks of one sheet are one mesh
  const s = e.state, L = [...(s.scars || []), ...(e.guesses || []).map(g => g.k)], old = e.scarMesh; if (old) { old.geometry.dispose(); old.removeFromParent(); e.scarMesh = null; } if (!L.length) return; const D = s.dents, K = isCar ? shapeOfCar(e) : bentOf(e), r0 = V(); if (!isCar) { if (D) field(D, 0, 0, 0, r0); if (K) flow(K, 0, 0, 0, r0); }
  const move = (p, o) => { o.copy(p); if (D) field(D, p.x, p.y, p.z, o); if (K) flow(K, p.x, p.y, p.z, o, true); return o.sub(r0); }, pos = [], nor = [], colr = [];
  for (const k of L) {
    N0.set(k[3], k[4], k[5]).normalize(); basis(N0, a, b); const t = k[8] / 57.3, cs = Math.cos(t), sn = Math.sin(t); U.copy(a).multiplyScalar(cs).addScaledVector(b, sn); W.crossVectors(N0, U); c.set(k[0] / 1000, k[1] / 1000, k[2] / 1000); const e1 = Math.max(.015, k[7] / 1000);
    move(c, D0); move(A.copy(c).addScaledVector(U, e1), E0).sub(D0).normalize(); move(B.copy(c).addScaledVector(W, e1), F0).sub(D0); N0.crossVectors(E0, F0).normalize(); if (!N0.lengthSq()) continue; F0.crossVectors(N0, E0); const wide = k[7] > 30 || k[6] === GRAZE, lay = wide ? (x, y, z) => { const q = move(A.copy(c).addScaledVector(U, x).addScaledVector(W, y), V()); return q.addScaledVector(N0, z + .002); } : (x, y, z) => V().copy(D0).addScaledVector(E0, x).addScaledVector(F0, y).addScaledVector(N0, z + .0012);      // a long mark follows the dent it lies in
    for (const [p, q, r, c0, c1, c2 = c1] of shape(k)) { const w = [p, q, r].map(q => lay(...q)); a.subVectors(w[1], w[0]).cross(b.subVectors(w[2], w[0])).normalize(); const turn = a.dot(N0) < 0, hs = [c0, c1, c2]; if (turn) a.negate(); for (const i of turn ? [0, 2, 1] : [0, 1, 2]) { const v = w[i]; pos.push(v.x, v.y, v.z); nor.push(a.x, a.y, a.z); colr.push(...H(hs[i])); } }
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(nor), 3)); g.setAttribute('color', new T.BufferAttribute(new Float32Array(colr), 3)); const m = e.scarMesh = new T.Mesh(g, steel()); m.name = 'scars'; m.userData.ghost = true; m.raycast = () => {}; m.receiveShadow = true; m.renderOrder = 1; e.mesh.add(m);
}
export function scarShow(e, isCar) {
  const s = e.state; if (e.guesses?.length && (e.guessOf !== (s.scarN || 0) || G.time - e.guesses[0].t > 1.6)) { if (e.guessOf !== undefined && e.guessOf !== (s.scarN || 0)) e.guesses = []; else e.guesses = e.guesses.filter(g => G.time - g.t < 1.6); e.guessN = (e.guessN || 0) + 1; } e.guessOf = s.scarN || 0;
  if (!s.scars?.length && !e.scarMesh && !e.guesses?.length) return; const key = (s.scarN || 0) + '/' + (e.guessN || 0) + '/' + (e.dentShown || 0) + '/' + (e.bendShown || 0); if (e.scarKey === key && (!e.scarMesh || e.scarMesh.parent === e.mesh)) return; e.scarKey = key; draw(e, isCar);
}

/* ---------- the welder closes them: everything within reach, one rod ---------- */
const NEAR = 260, open = k => k[6] === HOLE || k[6] === OUT || k[6] === SLIT;
const where = (e, p) => { e.mesh.updateWorldMatrix(true, false); return a.copy(p).applyMatrix4(m4.copy(e.mesh.matrixWorld).invert()).clone(); };
const holed = (e, p) => { const s = e?.state; if (!s?.scars?.length && !s?.dents?.some(d => d[9])) return false; const l = where(e, p); return (s.scars || []).some(k => open(k) && Math.hypot(k[0] - l.x * 1000, k[1] - l.y * 1000, k[2] - l.z * 1000) < NEAR) || (s.dents || []).some(d => d[9] && Math.hypot(d[0] - l.x * 100, d[1] - l.y * 100, d[2] - l.z * 100) < NEAR / 10 + d[6] / 10); };
const about = (e, p) => { const car = e?.rt?.cols ? e : e?.mount && get(e.mount.to); return [...new Set([e, car?.rt?.cols ? car : null])].filter(x => x && p && holed(x, p)); };
export const leaky = (e, p) => about(e, p).length > 0;
export function weldShut(e, p) {
  let n = 0; for (const o of about(e, p)) { const l = where(o, p), s = o.state; for (const k of s.scars || []) if (open(k) && Math.hypot(k[0] - l.x * 1000, k[1] - l.y * 1000, k[2] - l.z * 1000) < NEAR) { k[7] = Math.round(k[6] === SLIT ? k[7] * .9 : Math.max(22, k[7] * 1.9)); k[6] = PATCH; n++; }
    for (const d of s.dents || []) if (d[9] && Math.hypot(d[0] - l.x * 100, d[1] - l.y * 100, d[2] - l.z * 100) < NEAR / 10 + d[6] / 10) { const r = d[9]; d.length = 9; (s.scars ||= []).push([d[0] * 10, d[1] * 10, d[2] * 10, -d[3], -d[4], -d[5], PATCH, r * 13, 0].map(Math.round)); n++; s.dentN = (s.dentN || 0) + 1; }
    s.scars = s.scars?.map(k => [...k]); s.scarN = (s.scarN || 0) + 1; touch(o); } return n;
}
