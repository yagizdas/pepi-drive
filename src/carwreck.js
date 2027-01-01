// How cars come apart. Used by mods/vehicles.js only. Three ideas:
//   1. Outer parts have their own colliders on the car body, so whatever sticks out touches first. core's `impact` gives force and place; energy = J * closing speed / 2.
//   2. The energy crushes inward from the contact. Everything within that depth is strained; strain makes it loose, then it hangs on what is left of its bolts (bonds.js), then it is off.
//   3. Hard blows bend the whole car: softcar.js. Light ones leave dents, a short list of dents in state, [x, y, z, dir x, y, z, depth, reach, width] in cm, % and mm. Meshes are bent from that list, so guests and saves see the same car.
import * as T from 'three';
import { cracks, teeth, samples, Splinters } from './art/shatter.js';
import { G, STEP, LAYER, layers, system, on, emit, touch, unmount, shapeDesc, is, get } from './core.js';
import { hang, unhang, swing } from './bonds.js';
import { stand } from './player.js';
import { clamp, damp, lerp, smooth, vnoise, hash, PI } from './lib.js';
import { CARS } from './cardata.js';
import { see, scar, sheet, scarShow, SLIT, SCUFF, GRAZE, PIT } from './holes.js';
import { cageOf, flow, flowAll, bentOf, imprint, ease, sink, groove, crashStep, crashAfter } from './softcar.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), rand = Math.random, eu = new T.Euler(), a = V(), b = V(), c3 = V(), f3 = V(), qa = Q(), qb = Q();
export const K = {};                                                   // filled by vehicles.js: worldOf, fit, limbo, spark, puff, setFault, blow, die, kindOf
const sfx = (n, p, v, k) => G.sfx.play(n, p, v, k), kindOf = s => s.startsWith('wheel') ? 'wheel' : s.startsWith('door') ? 'door' : s.replace(/[A-Z].*$/, '');

/* ================= strength: joules per kilo of car that use a part up completely ================= */
export const TOUGH = { bumper: 72, lamp: 62, mirror: 45, hood: 150, trunk: 150, door: 125, exhaust: 70, radiator: 175, alternator: 260, battery: 260, seat: 420, gearbox: 520, engine: 190, wheel: 150, turret: 900 };
const WOBBLY = { mirror: 3, lamp: 1.4, bumper: 1.3, hood: 1.2, trunk: 1.2, door: 1.35, exhaust: 1.5, wheel: 0, engine: 0, gearbox: 0, radiator: .6 };       // how much the general jolt of a crash shakes it
const LIDS = new Set(['hood', 'trunk']);                                 // they stay on the car: potholes only make them rattle, a knock springs the latch, and it takes a real crash to rip one off
export const LIMITS = { loose: .17, hang: .62, off: 1.15 };
const HANGS = new Set(['bumper', 'hood', 'trunk', 'door', 'lamp', 'mirror', 'exhaust']), PANELS = new Set(['bumper', 'hood', 'trunk', 'door']);
const BOND = { bumper: 1500, hood: 9000, trunk: 9000, door: 2500, lamp: 300, mirror: 220, exhaust: 1200 };
export const depthOf = (en, stiff) => stiff * (1 - Math.exp(-en / 230));     // metres of crushed car

/* ================= dents ================= */
const MAX = 24, S1 = v => v <= 0 ? 0 : v >= 1 ? 1 : v * v * (3 - 2 * v);
// moves o by what the dents do to the point x, y, z
export function field(D, x, y, z, o) {
  for (const d of D) { const px = x - d[0] / 100, py = y - d[1] / 100, pz = z - d[2] / 100, dx = d[3] / 100, dy = d[4] / 100, dz = d[5] / 100, t = px * dx + py * dy + pz * dz, r = d[7] / 100, w = d[8] / 100; if (t >= r) continue; const lat = Math.sqrt(Math.max(0, px * px + py * py + pz * pz - t * t)); if (lat >= w * 1.3) continue;
    const f = d[6] / 1000 * (t <= 0 ? 1 : 1 - S1(t / r)) * (1 - S1((lat / w - .45) / .85)) * (.8 + .4 * vnoise(x * 8 + z * 3, y * 8 + z * 7, d[0] & 15)); o.x += dx * f; o.y += dy * f; o.z += dz * f; }
  return o;
}
const touch1 = (d, x, y, z, m) => { const px = x - d[0] / 100, py = y - d[1] / 100, pz = z - d[2] / 100, t = (px * d[3] + py * d[4] + pz * d[5]) / 100; return t < d[7] / 100 + m && px * px + py * py + pz * pz - t * t < (d[8] / 77 + m) ** 2; };
const needs = (D, x, y, z, m) => { let n = 9; for (const d of D) if (touch1(d, x, y, z, m)) n = Math.min(n, d.length > 9 ? .03 : clamp(d[8] * .004, .03, .13)); return n; };       // how small the triangles have to be there: a bullet's pit wants finer ones than a dented wing
// a new dent; close ones pointing the same way melt together, the oldest shallow one makes room
export function dent(st, p, d, depth, w, r = Math.max(.16, depth * 2.1), rip = 0) {               // rip: radius of the hole torn in the middle of it
  if (depth < .008) return; const L = st.dents ||= [], n = [p.x * 100, p.y * 100, p.z * 100, d.x * 100, d.y * 100, d.z * 100, Math.min(depth, .85) * 1000, r * 100, w * 100].map(Math.round); if (rip > .02) n[9] = Math.round(rip * 100); const far = k => Math.hypot(k[0] - n[0], k[1] - n[1], k[2] - n[2]), same = k => k[3] * n[3] + k[4] * n[4] + k[5] * n[5] > 7500; let twin = L.find(k => far(k) < Math.max(Math.min(14, n[8] * .8), Math.min(k[8], n[8]) * .6) && same(k)); if (!twin && L.length >= MAX) { let bd = 90; for (const k of L) if (far(k) < bd && same(k)) { bd = far(k); twin = k; } }
  if (twin) { const m = Math.min(850, Math.hypot(twin[6], n[6])); twin[6] = Math.round(m); twin[7] = Math.max(twin[7], n[7], Math.round(m * .21)); twin[8] = Math.max(twin[8], n[8]); if (n[9]) { if (!twin[9]) { twin[0] = n[0]; twin[1] = n[1]; twin[2] = n[2]; } twin[9] = Math.min(20, Math.round(Math.hypot(twin[9] || 0, n[9]))); } } else { L.push(n); if (L.length > MAX) L.splice(L.reduce((b, k, i) => k[6] < L[b][6] ? i : b, 0), 1); } st.dentN = (st.dentN || 0) + 1;
}
// hands and hammers take depth out again, the nearest first
export function undent(e, p, m) { const st = e.state, C = ease(e, p, m); if (C) st.dentN = (st.dentN || 0) + 1; let best = null, bd = 1.1; for (const k of st.dents || []) { const d = Math.hypot(k[0] / 100 - p.x, k[1] / 100 - p.y, k[2] / 100 - p.z) / Math.max(.5, k[8] / 60); if (d < bd) { bd = d; best = k; } } if (!best) return C; for (const k of st.dents) if (k === best || k[8] < 30 && Math.hypot(k[0] - best[0], k[1] - best[1], k[2] - best[2]) < 30) k[6] = Math.round(k[6] - m * 1000); for (const k of st.dents) if (k[9]) k[6] = Math.max(k[6], 14);          // a hole stays a hole until somebody welds it
  if (st.scars) { const q = st.scars.filter(k => !((k[6] === SCUFF || k[6] === GRAZE || k[6] === PIT) && Math.hypot(k[0] / 10 - best[0], k[1] / 10 - best[1], k[2] / 10 - best[2]) < 30)); if (q.length < st.scars.length) { st.scars = q; st.scarN = (st.scarN || 0) + 1; } } st.dents = st.dents.filter(k => k[6] >= 12 || k !== best && k[6] > 0); st.dentN = (st.dentN || 0) + 1; return true; }

// Bend one mesh by the dents D and the crushed shape C (softcar.js). Its triangles are cut small once; after that only positions and normals are written, so a crash can be drawn while it happens.
const EDGE = .03, COARSE = .19, o1 = V(), o2 = V(), P0 = V(), m4 = new T.Matrix4(), i4 = new T.Matrix4();
const unbend = m => { const b = m.userData.unbent; if (b && m.geometry !== b) { m.geometry.dispose(); m.geometry = b; } m.userData.fine = null; };
const fine = (...a) => { const g = cutting(...a); let r; do r = g.next(); while (!r.done); return r.value; };
function* cutting(mesh, D, C, M, key) {                              // stops now and then, so that it can be done a little at a time
 
  const base = mesh.userData.unbent ||= mesh.geometry, names = Object.keys(base.attributes).filter(k => base.attributes[k].itemSize < 5), A = names.map(k => base.attributes[k]), sizes = A.map(x => x.itemSize), ip = names.indexOf('position'), off = []; let S = 0; for (const s of sizes) { off.push(S); S += s; } const op = off[ip], ix = base.index?.array, n = ix ? ix.length : A[ip].count, out = [];
  const read = i => { const v = new Array(S); A.forEach((x, k) => { for (let j = 0; j < sizes[k]; j++) v[off[k] + j] = x.array[i * sizes[k] + j]; }); return v; }, mid = (p, q) => { const v = new Array(S); for (let i = 0; i < S; i++) v[i] = (p[i] + q[i]) / 2; return v; };
  const cut = (p, q) => { const l = Math.hypot(p[op] - q[op], p[op + 1] - q[op + 1], p[op + 2] - q[op + 2]); if (l < EDGE) return false; if (C && l > COARSE) return true; if (!D?.length) return false; P0.set((p[op] + q[op]) / 2, (p[op + 1] + q[op + 1]) / 2, (p[op + 2] + q[op + 2]) / 2); if (M) P0.applyMatrix4(M); return l > needs(D, P0.x, P0.y, P0.z, l * .5); };     // depends on the edge alone, so no gaps open between neighbours
  const tri = (p, q, r, k) => { if (k < 6) { const x = cut(p, q), y = cut(q, r), z = cut(r, p), m = x ? mid(p, q) : null, o = y ? mid(q, r) : null, s = z ? mid(r, p) : null; k++;
    if (x && y && z) { tri(p, m, s, k); tri(m, q, o, k); tri(s, o, r, k); tri(m, o, s, k); return; } if (x && y) { tri(m, q, o, k); tri(p, m, o, k); tri(p, o, r, k); return; } if (y && z) { tri(o, r, s, k); tri(q, o, s, k); tri(q, s, p, k); return; } if (z && x) { tri(s, p, m, k); tri(r, s, m, k); tri(r, m, q, k); return; } if (x) { tri(p, m, r, k); tri(m, q, r, k); return; } if (y) { tri(q, o, p, k); tri(o, r, p, k); return; } if (z) { tri(r, s, q, k); tri(s, p, q, k); return; } } out.push(p, q, r); };
  for (let i = 0; i < n; i += 3) { tri(read(ix ? ix[i] : i), read(ix ? ix[i + 1] : i + 1), read(ix ? ix[i + 2] : i + 2), 0); if (i % 192 === 0) yield; }
  const g = new T.BufferGeometry(), seen = new Map(), to = new Uint32Array(out.length), at = []; let pos, nor; for (const [t, k] of names.entries()) { const s = sizes[t], B = new Float32Array(out.length * s); out.forEach((v, i) => { for (let j = 0; j < s; j++) B[i * s + j] = v[off[t] + j]; }); g.setAttribute(k, new T.BufferAttribute(B, s)); if (k === 'position') pos = B.slice(); if (k === 'normal') nor = B.slice(); yield; }
  for (const [i, v] of out.entries()) { if (i % 256 === 0) yield; const k = Math.round(v[op] * 2000) + ',' + Math.round(v[op + 1] * 2000) + ',' + Math.round(v[op + 2] * 2000); let u = seen.get(k); if (u === undefined) { seen.set(k, u = at.length / 3); P0.set(v[op], v[op + 1], v[op + 2]); if (M) P0.applyMatrix4(M); at.push(P0.x, P0.y, P0.z); } to[i] = u; } if (mesh.geometry !== base) mesh.geometry.dispose(); mesh.geometry = g; return mesh.userData.fine = { key, g, pos, nor, to, at: new Float32Array(at), moved: new Float32Array(at.length) };
}
// Shot tears the sheet open: triangles in the hole shrink to nothing, the edge is ragged and bare
const ragged = (d, px, py, pz) => d[9] / 100 * (.72 + .56 * vnoise(px * 21 + d[0], py * 21 + d[1], pz * 21 + d[2]));
function tear1(D, F, P) {
  const H = D?.filter(d => d[9]), { at, to, g } = F, K = g.attributes.color; if (F.ripped && K) { K.array.set(F.ripped); K.needsUpdate = true; } if (!H?.length) return; if (K) F.ripped ||= K.array.slice(); const out = (d, i) => { const x = at[i] - d[0] / 100, y = at[i + 1] - d[1] / 100, z = at[i + 2] - d[2] / 100, t = (x * d[3] + y * d[4] + z * d[5]) / 100; return Math.abs(t) > .09 ? 9 : Math.sqrt(Math.max(0, x * x + y * y + z * z - t * t)) / ragged(d, x, y, z); };
  for (let i = 0; i < to.length; i += 3) for (const d of H) { const q = [0, 1, 2].map(k => out(d, to[i + k] * 3)); if (q[0] + q[1] + q[2] < 3) { for (let k = 3; k < 9; k++) P[i * 3 + k] = P[i * 3 + k % 3]; break; } if (K) for (let k = 0; k < 3; k++) if (q[k] < 1.55) { const j = (i + k) * K.itemSize, f = q[k] < 1.25 ? .85 : .5, m = q[k] < 1.12 ? .42 : .08; for (let c = 0; c < 3; c++) K.array[j + c] += (m - K.array[j + c]) * f; } } if (K) K.needsUpdate = true;
}
// A window that is down is bent as if it were up: rolled down it has no height, and there is no way back from that
function bend(mesh, D, C, rel, root) {
  const base = mesh.userData.unbent ||= mesh.geometry; if (!D?.length && !C) return unbend(mesh); if (!base.attributes.position) return;
  let M = null; if (mesh !== root) { m4.identity(); for (let o = mesh; o && o !== root; o = o.parent) { o.updateMatrix(); if (o.userData.y0 !== undefined) { P0.copy(o.position).setY(o.userData.y0); m4.premultiply(i4.compose(P0, o.quaternion, o1.set(1, 1, 1))); } else m4.premultiply(o.matrix); } if (!m4.determinant()) return; M = m4; i4.copy(m4).invert(); }
  const r0 = V(); if (rel) { if (D) field(D, 0, 0, 0, r0); if (C) flow(C, 0, 0, 0, r0); }
  if (D?.length) { base.boundingSphere || base.computeBoundingSphere(); const bs = base.boundingSphere; P0.copy(bs.center); if (M) P0.applyMatrix4(M); D = D.filter(d => touch1(d, P0.x, P0.y, P0.z, bs.radius)); } if (!D?.length && !C) return unbend(mesh);        // only the dents that reach this sheet: a shot at the door leaves the bonnet alone
  const cuts = (C ? D?.filter(d => d[8] < 30) : D) || [], key = (C ? 'c' : '') + cuts.map(d => [d[0], d[1], d[2], d[7], d[8], d[9] || 0].join()).join('|'), old = mesh.userData.fine, F = old?.key === key && mesh.geometry === old.g ? old : fine(mesh, cuts, C, M, key), { at, moved, to, pos, nor, g } = F;
  if (!C) { const same = JSON.stringify([D, r0.x, r0.y, r0.z]); if (F.same === same) return; F.same = same; } else F.same = null;
  const n = at.length; if (OFF.length < n) OFF = new Float64Array(n * 2); const O = OFF.subarray(0, n).fill(0); if (D) for (let i = 0; i < n; i += 3) { field(D, at[i], at[i + 1], at[i + 2], o1.set(0, 0, 0)); O[i] = o1.x; O[i + 1] = o1.y; O[i + 2] = o1.z; } if (C) flowAll(C, at, O, F.keep ||= {});
  let far = F.drawn ? 0 : 9; const E = M && i4.elements, holes = D?.some(d => d[9]); for (let i = 0; i < n; i += 3) { let x = at[i] + O[i] - r0.x, y = at[i + 1] + O[i + 1] - r0.y, z = at[i + 2] + O[i + 2] - r0.z; if (E) { const a = x, b = y, c = z; x = E[0] * a + E[4] * b + E[8] * c + E[12]; y = E[1] * a + E[5] * b + E[9] * c + E[13]; z = E[2] * a + E[6] * b + E[10] * c + E[14]; } O[i] = x; O[i + 1] = y; O[i + 2] = z; far = Math.max(far, Math.abs(x - moved[i]), Math.abs(y - moved[i + 1]), Math.abs(z - moved[i + 2])); }
  if (far < SAME && !holes && !F.ripped) return; moved.set(O); F.drawn = true;                  // nothing to see: this sheet is where it was
  const P = g.attributes.position.array, N = g.attributes.normal?.array; for (let i = 0, k = 0; i < to.length; i++, k += 3) { const u = to[i] * 3; P[k] = moved[u]; P[k + 1] = moved[u + 1]; P[k + 2] = moved[u + 2]; }
  tear1(D, F, P);
  if (N) { const flat = F.flat ||= facing(pos, new Float32Array(P.length / 3)); for (let i = 0; i < P.length; i += 9) {                      // every normal turns the way its triangle turned: sharp creases, and smooth where nothing happened
    face(P, i); const dx = f3.x - flat[i / 3], dy = f3.y - flat[i / 3 + 1], dz = f3.z - flat[i / 3 + 2]; for (let k = i; k < i + 9; k += 3) { const x = nor[k] + dx, y = nor[k + 1] + dy, z = nor[k + 2] + dz, l = Math.sqrt(x * x + y * y + z * z); if (l < .2) { N[k] = f3.x; N[k + 1] = f3.y; N[k + 2] = f3.z; } else { N[k] = x / l; N[k + 1] = y / l; N[k + 2] = z / l; } } } }
  g.attributes.position.needsUpdate = true; if (N) g.attributes.normal.needsUpdate = true; g.boundingBox = null; ballOf(moved, g.boundingSphere ||= new T.Sphere());
}
const SAME = .0004; let OFF = new Float64Array(6000);                  // metres nobody sees
function face(Q, i) { const ax = Q[i + 3] - Q[i], ay = Q[i + 4] - Q[i + 1], az = Q[i + 5] - Q[i + 2], bx = Q[i + 6] - Q[i], by = Q[i + 7] - Q[i + 1], bz = Q[i + 8] - Q[i + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.sqrt(x * x + y * y + z * z), k = l > 1e-9 ? 1 / l : 1; f3.x = x * k; f3.y = y * k; f3.z = z * k; }
function facing(Q, o) { for (let i = 0; i < Q.length; i += 9) { face(Q, i); o[i / 3] = f3.x; o[i / 3 + 1] = f3.y; o[i / 3 + 2] = f3.z; } return o; }
function ballOf(A, s) { let a = 1e9, b = 1e9, c = 1e9, d = -1e9, e = -1e9, f = -1e9, r = 0; for (let i = 0; i < A.length; i += 3) { const x = A[i], y = A[i + 1], z = A[i + 2]; if (x < a) a = x; if (x > d) d = x; if (y < b) b = y; if (y > e) e = y; if (z < c) c = z; if (z > f) f = z; } const x = (a + d) / 2, y = (b + e) / 2, z = (c + f) / 2; for (let i = 0; i < A.length; i += 3) r = Math.max(r, (A[i] - x) ** 2 + (A[i + 1] - y) ** 2 + (A[i + 2] - z) ** 2); s.center.set(x, y, z); s.radius = Math.sqrt(r); }
const SKIP = /^(steer|tread|gear|key|needle|lamp:|pedal|beam|hubs)/;
/* Drawing bent metal is the dear part of a crash, not the physics: so it has a purse, a quarter of every picture: 4.5 ms at 60 a second, 1.6 at 165. A car is bent sheet by sheet, and goes on
   where it stopped in the next picture. The nearest crash is served first, what is far off or behind it catches up when there is time. */
let PURSE = 4.5, beat = 17, drawnAt = 0, spent = 0, queueN = [], turn = 0;
export function bendFrame() { spent = 0; const t = performance.now(), d = clamp(t - drawnAt, 4, 17); drawnAt = t; beat += (d - beat) * (d < beat ? .2 : .01); PURSE = clamp(beat * .27, 1.2, 4.5); if (!queueN.length) return; const eye = G.me?.eye || G.camera.position, l = queueN.filter(x => !x.e.gone && x.e.bending === x); for (const x of l) x.rank = x.e.p.distanceToSquared(eye) / (1 + (turn - x.since) * .25); l.sort((x, y) => x.rank - y.rank); queueN = l; turn++;
  for (const x of l) { while (x.i < x.list.length) { if (spent > PURSE) return; const t0 = performance.now(), m = x.list[x.i++]; if (m.parent) bend(m, x.e.state.dents, x.isCar ? shapeOfCar(x.e) : bentOf(x.e), !x.isCar, x.e.mesh); spent += performance.now() - t0; } x.e.bending = null; } queueN = queueN.filter(x => x.e.bending === x);
}
// where a point of the car has gone to, without the fine creases
export function shift(e, x, y, z, o) { const D = e.state.dents, C = shapeOfCar(e); if (D?.length) field(D, x, y, z, o); if (C) flow(C, x, y, z, o); return o; }
export const shapeOfCar = e => e.rt?.crumple?.C || bentOf(e), hurtN = e => (e.state.dentN || 0) + (e.rt?.crumple ? '~' + e.rt.cageLive : '') + (e.state.cage ? 'c' + e.state.cageN : '');
export function show(e, isCar) {                                       // called when drawn; cheap unless the shape changed
  const s = e.state, live = !!e.rt?.crumple, n = s.dentN || 0, t = live ? e.rt.cageLive : s.cage || s.bend?.[6] || 0; if ((e.dentShown || 0) === n && (e.bendShown || 0) === t) return; if (e.bending && !e.bending.e.gone) return; e.dentShown = n; e.bendShown = t; const root = e.mesh, list = [], D = s.dents, C = isCar ? shapeOfCar(e) : bentOf(e);
  const walk = o => { for (const k of o.children) { if (k.userData.ent !== undefined || k.userData.ghost || SKIP.test(k.name)) continue; if (isCar && k.position.lengthSq() > .0004) { const p = k.userData.home ||= k.position.clone(); k.position.copy(p); if (D) field(D, p.x, p.y, p.z, k.position); if (C) flow(C, p.x, p.y, p.z, k.position); continue; } if (k.isMesh && !k.userData.crack) list.push(k); walk(k); } }; walk(root); if (list.length) queueN.push(e.bending = { e, isCar, list, i: 0, since: turn, rank: 0 }); e.crackN = -1;
}
// The first bend of a mesh cuts it up, which takes a moment. Cars near somebody get that done ahead, one mesh at a time.
let job = null;                                                        // one mesh of one car at a time, two milliseconds of a picture
export function ready(e) { if (!e.caged) { e.caged = true; cageOf(e.state.body); return; } /* not in the middle of the first crash */ if (e.readyN === 1e9 || spent > PURSE * .5) return; if (job && (job.e.gone || job.m.userData.fine || !job.m.parent)) job = null; if (job) { if (job.e === e || performance.now() - job.t > 500) { const t0 = job.t = performance.now(); while (performance.now() - t0 < 2) if (job.g.next().done) { job = null; break; } spent += performance.now() - t0; } return; } const l = [], walk = o => { for (const k of o.children) { if (k.userData.ghost || SKIP.test(k.name)) continue; if (k.isMesh && !k.userData.crack && k.position.lengthSq() < .0004 && !k.userData.fine) l.push(k); walk(k); } }; walk(e.mesh); const m = l[0]; if (!m) { e.readyN = 1e9; return; } let root = m; while (root.parent && root.userData.ent === undefined && root !== e.mesh) root = root.parent; let M = null; if (m !== root) { m4.identity(); for (let o = m; o && o !== root; o = o.parent) { o.updateMatrix(); m4.premultiply(o.matrix); } M = m4.clone(); } if (!m.geometry.attributes.position || m.isSkinnedMesh) { m.userData.fine = {}; return; } job = { e, m, t: performance.now(), g: cutting(m, null, true, M, 'c') }; }

/* ================= glass: 0 whole, 1 cracked, 2 gone ================= */
export const bits = new Splinters(); const ground = p => G.height ? G.height(p.x + G.origin.x, p.z + G.origin.z) : 0; on('rebase', (dx, dz, k) => k?.me || bits.move(dx, dz)); system({ name: 'splinters', order: 60.6, frame(dt) { if (bits.l.length) { if (!bits.mesh.parent) G.scene.add(bits.mesh); looks = 0; bits.frame(dt, ground, land, holds); } else bits.mesh.visible = false; } }); on('ready', () => { if (G.rehearse) for (const o of samples()) G.rehearse(o); });
// pieces out of a pane: from all over it when it goes, a few from the middle of the web when it only cracks. Everybody sees their own
function splinter(e, m, out, at) {
  const eye = G.camera?.position, g = m.geometry, p = g.attributes.position, ix = g.index, n = (ix ? ix.count : p.count) / 3; e.mesh.updateWorldMatrix(true, true); m.localToWorld(c3.fromBufferAttribute(p, 0)); const far = eye ? c3.distanceToSquared(eye) : 0; if (far > 8100) return; const l = (e.body || get(e.mount?.to)?.body)?.linvel() || { x: 0, y: 0, z: 0 }, v = V(), q = V(), k = out ? Math.round((far > 900 ? 34 : 110) * clamp(.6 + n / 200, .6, 1.2)) : 7; g.boundingBox || g.computeBoundingBox(); const B = g.boundingBox, w = B.max.z - B.min.z > B.max.x - B.min.x ? 'z' : 'x';
  for (let i = 0; i < k; i++) { const t = Math.floor(rand() * n) * 3; let r = rand(), s = rand(); if (r + s > 1) { r = 1 - r; s = 1 - s; } [1 - r - s, r, s].forEach((f, h) => { const j = ix ? ix.getX(t + h) : t + h; if (!h) q.set(0, 0, 0); q.x += p.getX(j) * f; q.y += p.getY(j) * f; q.z += p.getZ(j) * f; }); if (!out && at) { q[w] = lerp(B.min[w], B.max[w], at[0]) + (rand() - .5) * .08; q.y = lerp(B.min.y, B.max.y, at[1]) + (rand() - .5) * .08; } m.localToWorld(q);
    const o = out ? 2.6 : 1.4; v.set(l.x * .8 + (rand() - .5) * o, l.y + rand() * o * .7, l.z * .8 + (rand() - .5) * o); bits.add(q, v, out ? .018 + rand() ** 3 * .11 : .010 + rand() * .012, 9 + rand() * 7, e.rt?.slots ? e : get(e.mount?.to)?.rt?.slots ? get(e.mount.to) : null); }
}
// What a piece of glass will fall on: one look along its way, a few pieces per picture. It lies on that part from then on and goes with it; when the part comes off, is opened or bent, it falls again
let looks = 0; const ld = V(), lieKey = (e, own) => `${e.state.dentN || 0}/${e.state.cageN || 0}/${own.state.dentN || 0}/${own === e ? '' : own.mount ? own.mount.slot : 'hung'}`;
function land(o) {
  const e = o.car; if (looks >= 14) return undefined; const u = e.body?.linvel(); ld.set(o.v.x - (u?.x || 0), o.v.y - (u?.y || 0), o.v.z - (u?.z || 0)); if (ld.y > -.5) return undefined; looks++; ld.y -= 1.2; ld.normalize(); const h = see(o.p, ld, 2.8, { only: e }); if (!h?.own) return null;
  i4.copy(h.own.mesh.matrixWorld).invert(); return { own: h.own, t: h.t, p: h.p.applyMatrix4(i4), n: h.n.transformDirection(i4).normalize(), key: lieKey(e, h.own) };
}
const holds = o => { const e = o.car, w = o.on.own; return !e.gone && !w.gone && !!w.mesh && (w === e || w.mount?.to === e.id || w.hang?.to === e) && o.key === lieKey(e, w) && c3.copy(o.on.p).add(ld.set(0, 0, 1).applyQuaternion(o.on.q)).applyMatrix4(w.mesh.matrixWorld).y - ld.copy(o.on.p).applyMatrix4(w.mesh.matrixWorld).y > .4; };
const isPane = o => o.isMesh && o.userData.glass && !o.userData.crack;
export function panes(e) { if (e.panes) return e.panes; const l = []; const walk = o => { for (const k of o.children) { if (k.userData.ent !== undefined) continue; if (isPane(k) && k.name !== 'lens') l.push(k); walk(k); } }; walk(e.mesh); return e.panes = l; }
export function glassShow(e) {
  const S = e.state.glass, key = S ? JSON.stringify(S) : ''; if ((e.glassKey ?? '') === key && e.crackN === e.dentShown) return; const was = e.glassKey, had = e.glassHad; e.glassKey = key; e.crackN = e.dentShown; e.glassHad = S ? Object.fromEntries(Object.entries(S).map(([n, g]) => [n, g[0]])) : {}; if (!S && !was) return;
  for (const m of panes(e)) { const g = S?.[m.name], k = g ? g[0] : 0; m.visible = k < 2; if (m.userData.web) { m.userData.web.geometry.dispose(); m.userData.web.removeFromParent(); m.userData.web = null; } if (k > (had ? had[m.name] || 0 : 9)) splinter(e, m, k > 1, g.slice(1)); /* not for what was broken when it came into view */ if (k) { const o = m.userData.web = k === 1 ? cracks(m, g.slice(1)) : teeth(m, hash(e.id, m.name.length + (m.name.charCodeAt(6) || 0), Math.round((g[1] || 0) * 100))); if (o) m.parent.add(o); } }
}
export function smashGlass(e, name, k, at) {                           // k: 1 crack, 2 out
  if (CARS[(e.rt ? e : get(e.mount?.to))?.state.body]?.armour && rand() < .85) return; const m = panes(e).find(o => o.name === name); if (!m) return; const S = e.state.glass ||= {}, was = S[name]?.[0] || 0; if (was >= k) return; e.paneT = G.time; S[name] = [k, ...(at || (was ? S[name].slice(1) : [+(.3 + rand() * .4).toFixed(2), +(.3 + rand() * .4).toFixed(2)]))]; touch(e); if (k > 1 && e.rt?.cols) e.rt.undressed = true; m.geometry.boundingSphere || m.geometry.computeBoundingSphere(); e.mesh.updateWorldMatrix(true, true); const p = m.localToWorld(a.copy(m.geometry.boundingSphere.center)).clone();
  sfx(k > 1 ? 'glass_break' : 'glass_crack', p, k > 1 ? 1 : .7, .9 + rand() * .2); if (k > 1) { emit('noise', p, .6, null); const l = (e.body || G.phys && null)?.linvel?.() || { x: 0, y: 0, z: 0 }; for (let i = 0; i < 9; i++) K.puff(b.set(p.x + (rand() - .5) * .9, p.y + (rand() - .5) * .4, p.z + (rand() - .5) * .3), l.x * .7 + (rand() - .5) * 3, l.y + rand() * 2.4, l.z * .7 + (rand() - .5) * 3, rand() < .5 ? '#d6ecea' : '#a9c9c6', .02 + rand() * .025, 1.1 + rand(), 0, .95, 9.8); }
}
// anything hard that lands on a pane: a swung bar, a thrown brick, a crate that got loose. Only the first moments of a touch count, so nothing leaning on a window breaks it.
const bb = new T.Box3(), touchy = new Map(); on('drop', (p, e) => { if (G.host && e?.body) { e.body.enableCcd(true); e.follow = G.time + 4; } });   // a window is thin: thrown things are followed between steps
on('impact', (e, f, o, hit) => {
  if (!G.host || !o?.body || o.rt || o.eye || o.holder || !(o.def.mass < 90) || !(e.rt?.cols || e.kind === 'door' || e.kind === 'trunk') || e.mount || o.hang || is(o, 'mob') || G.lash?.ownLoad(o, e.rt ? e : get(e.mount?.to))) return; const J = f * STEP; if (J < 2) return; const id = e.id * 1e5 + o.id, was = touchy.get(id), now = G.time; if (was && now - was.last < .09) { was.last = now; if (now - was.from > .07) return; } else { if (touchy.size > 60) touchy.clear(); touchy.set(id, { from: now, last: now }); }
  const P = V(); let n = 0; try { G.phys.contactPair(hit.col, hit.otherCol, m => { for (let i = 0; i < m.numSolverContacts(); i++) { const q = m.solverContactPoint(i); if (q) { P.add(q); n++; } } }); } catch {} if (n) P.multiplyScalar(1 / n); else P.copy(o.p);
  let best = null, bd = .16; for (const own of [e, ...Object.values(e.rt?.slots || {})]) for (const m of panes(own)) { if ((own.state.glass?.[m.name]?.[0] || 0) > 1 || isDown(m)) continue; bb.setFromObject(m); const d = bb.distanceToPoint(P); if (d < bd) { bd = d; best = [own, m, bb.clone()]; } } if (!best) return;
  const [own, m, B] = best, h = own.paneHurt ||= {}, all = h[m.name] = (h[m.name] || 0) + J; if (all < 4) return; const s = B.getSize(c3), k = s.x > s.z ? 'x' : 'z', at = [+clamp((P[k] - B.min[k]) / s[k], .05, .95).toFixed(2), +clamp((P.y - B.min.y) / s.y, .05, .95).toFixed(2)]; if (all > 17) h[m.name] = 0; smashGlass(own, m.name, all > 17 ? 2 : 1, at);
});
// a side window wound down (state.down on the door, vehicles.js) is out of the way of everything
export const isDown = m => (m.userData.at || 0) > .6;
export const glassOf = (e, name) => e.state.glass?.[name]?.[0] || 0;

/* ================= colliders: the shell plus whatever is bolted to it right now ================= */
const CAR_HITS = LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB | LAYER.WALK, SOLO = { bumper: 1, lamp: 1, mirror: 1, exhaust: 1, hood: 1, trunk: 1 };
const cham = (w, h, d, c) => { const o = [], x = w / 2, y = h / 2; c = Math.min(c, x * .9, y * .9); for (const z of [-d / 2, d / 2]) for (const [i, j] of [[x - c, y], [x, y - c], [x, -y + c], [x - c, -y]]) o.push([i, j, z], [-i, j, z]); return o; };
const walkers = b => layers(LAYER.CAR, b?.walk ? LAYER.WALK : CAR_HITS), shapeOf = b => ({ ...(b.r ? { t: 'cyl', r: b.r, h: b.size[0], rot: [0, 0, PI / 2] } : b.cut ? { t: 'hull', pts: cham(...b.size, b.cut) } : { t: 'box', w: b.size[0], h: b.size[1], d: b.size[2] }), at: b.at, friction: b.r ? 0 : .38, bounce: .06 });
export const shellShape = body => CARS[body].boxes.filter(b => !b.slot).map(b => ({ ...shapeOf(b), mass: 0 }));
// the same for the crushed shape: every face goes where the metal went, the outer one a little further in, and it never gets thinner than a sheet
function crushed(C, box) { const lo = [0, 1, 2].map(i => box.at[i] - box.size[i] / 2), hi = [0, 1, 2].map(i => box.at[i] + box.size[i] / 2), ax = ['x', 'y', 'z'], nl = [...lo], nh = [...hi]; for (let i = 0; i < 3; i++) { const u = (i + 1) % 3, v = (i + 2) % 3; for (const s of [0, 1]) { let sum = 0, inn = 0; for (const [f, g] of [[.5, .5], [.12, .12], [.88, .12], [.12, .88], [.88, .88]]) { const p = [0, 0, 0]; p[i] = (s ? hi : lo)[i]; p[u] = lerp(lo[u], hi[u], f); p[v] = lerp(lo[v], hi[v], g); flow(C, ...p, o1.set(0, 0, 0)); const d = o1[ax[i]]; sum += d / 5; inn = s ? Math.min(inn, d) : Math.max(inn, d); } const d = (sum + inn) / 2; if (s) nh[i] = hi[i] + Math.min(d, .06); else nl[i] = lo[i] + Math.max(d, -.06); } if (nh[i] - nl[i] < .05) { const m = box.at[i] > 0 ? nh[i] - .025 : nl[i] + .025; nl[i] = m - .025; nh[i] = m + .025; } } return { ...box, size: nl.map((l, i) => nh[i] - l), at: nl.map((l, i) => (l + nh[i]) / 2) }; }
// a box with its faces pushed in by the dents
function squash(D, box, C) { if (C && !box.r) box = crushed(C, box); if (!D?.length || box.r) return box; const lo = [0, 1, 2].map(i => box.at[i] - box.size[i] / 2), hi = [0, 1, 2].map(i => box.at[i] + box.size[i] / 2), ax = ['x', 'y', 'z']; for (let i = 0; i < 3; i++) { const p = [...box.at]; p[i] = lo[i]; field(D, ...p, o1.set(0, 0, 0)); const l = Math.max(0, o1[ax[i]]); p[i] = hi[i]; field(D, ...p, o1.set(0, 0, 0)); const h = Math.min(0, o1[ax[i]]); if (hi[i] + h - lo[i] - l > .04) { lo[i] += l; hi[i] += h; } } return { ...box, size: lo.map((l, i) => hi[i] - l), at: lo.map((l, i) => (l + hi[i]) / 2) }; }
export function adopt(e) { const m = e.rt.cols = new Map(), base = CARS[e.state.body].boxes.map((b, i) => [b, i]).filter(([b]) => !b.slot); e.rt.colKeys = {}; if (e.body) base.forEach(([b, i], k) => { const c = e.body.collider(k); c.setCollisionGroups(walkers(b)); c.setActiveHooks(1); m.set(c.handle, { c, slot: null, key: 'b' + i, sig: sig(b) }); e.rt.colKeys['b' + i] = c.handle; }); }
const sig = b => [b.r || 0, ...b.size, ...b.at].map(v => Math.round(v * 200)).join();
function panePts(e, m) { if (m.userData.hull) return m.userData.hull; const l = [], M = new T.Matrix4(); m.updateWorldMatrix(true, false); e.mesh.updateWorldMatrix(true, false); M.copy(e.mesh.matrixWorld).invert().multiply(m.matrixWorld); const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { a.fromBufferAttribute(p, i).applyMatrix4(M); l.push([a.x, a.y, a.z], [a.x, a.y - .02, a.z - .035 * Math.sign(a.z)]); } return m.userData.hull = l; }
export function dress(e) {
  const r = e.rt, c = CARS[e.state.body], D = e.state.dents, C = shapeOfCar(e), want = {}; r.undressed = false; if (!e.body || !r.cols) return; const has = s => { const P = r.slots[s]; return P && !P.state.open; }, boxed = new Set();
  if (e.state.bare) want.bare = { slot: null, box: c.bare }; else c.boxes.forEach((b, i) => { if (b.slot) { boxed.add(b.slot); if (!has(b.slot)) return; } want['b' + i] = { slot: b.slot || null, box: squash(D, b, C) }; });
  for (const s in r.slots) { const S = c.slots[s], k = kindOf(s); if (!S || boxed.has(s) || !has(s)) continue; if (k === 'wheel') { const R = r.slots[s].def.round; if (R) want[s] = { slot: s, box: { r: R.r * ((e.state.hubs?.[s] || 0) >= FOLD ? .42 : .52), size: [R.w > .5 ? R.w - .08 : Math.min(R.w, .24), 0, 0], at: S.at } }; } else if (SOLO[k]) { shift(e, ...S.at, o1.set(0, 0, 0)); const z = k === 'exhaust' && c.stack ? [S.size[0], S.size[2], S.size[1]] : S.size; want[s] = { slot: s, box: { size: z, at: [S.at[0] + o1.x, S.at[1] + o1.y, S.at[2] + o1.z] } }; } }
  for (const b of e.state.bare ? [] : G.rig?.boxes(e) || []) want[b.key] = { slot: null, box: b };      // what people welded on
  if (e.mesh) for (const m of panes(e)) if ((m.name === 'windscreen' || m.name === 'rearwindow') && glassOf(e, m.name) < 2) want['g' + m.name] = { slot: null, sig: 'glass', pts: panePts(e, m) };   // things bounce off a window, or go through it once it is out
  r.hull = Object.values(want).flatMap(({ slot, box }) => !box || box.r || box.walk || slot && SOLO[kindOf(slot)] ? [] : [-.5, .5].flatMap(x => [-.5, .5].flatMap(y => [-.5, .5].map(z => [box.at[0] + box.size[0] * x * .96, box.at[1] + box.size[1] * y, box.at[2] + box.size[2] * z * .96])))); r.reach = Math.max(1, ...r.hull.map(p => Math.hypot(...p)));      // corners, for rise() in vehicles.js
  for (const [h, o] of [...r.cols]) { const w = want[o.key], g = w && (w.sig || sig(w.box)); if (w && g === o.sig) { o.slot = w.slot; delete want[o.key]; } else { r.cols.delete(h); delete r.colKeys[o.key]; G.phys.removeCollider(o.c, false); } }
  const feel = Math.max(1200, (r.M || 1000) * 9.81 * 1.3); for (const key in want) { const { slot, pts, box = {} } = want[key], d = shapeDesc(pts ? { t: 'hull', pts, friction: .2, bounce: .1 } : shapeOf(box)); if (!d) continue; d.setCollisionGroups(walkers(box)).setMass(0); if (box.r) d.setFrictionCombineRule(G.R.CoefficientCombineRule.Min); if (G.host) d.setActiveEvents(G.R.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(feel); d.setActiveHooks(1); const k = G.phys.createCollider(d, e.body); r.cols.set(k.handle, { c: k, slot, key, sig: want[key].sig || sig(box) }); r.colKeys[key] = k.handle; }
  for (const o of r.cols.values()) if (o.feel !== feel) { o.feel = feel; o.c.setContactForceEventThreshold(feel); }
}

/* ================= feeling a crash ================= */
// Something light that is stuck between the car and the ground presses with tons, step after step, and none of it is a blow: it counts for what it can weigh in at a throw's speed, and only when it arrives
const RUB = .25, slight = o => o?.body && !o.def.fixed && !o.def.parts && (o.body.mass() < 140 || o.felled);
const rubs = (r, o) => { const l = r.rub ||= new Map(), was = l.get(o.id), t = G.time; if (was && t - was[1] < .09 && t >= was[1]) { was[1] = t; return t - was[0] > RUB; } if (l.size > 40) l.clear(); l.set(o.id, [t, t]); return false; };
on('impact', (e, f, other, hit) => {
  const r = e.rt; if (!r?.cols || !G.host || e.mount || hit.post) return; let J = f * STEP; if (slight(other)) { if (rubs(r, other)) return; J = Math.min(J, other.body.mass() * Math.max(30, 1.3 * r.pv.length())); } if (J / r.M < .12 || G.lash?.ownLoad(other, e)) return; const o = r.cols.get(hit.col.handle); if (!o) return; /* what is tied on leans and rubs, that is no crash: a friend tied to the bumper used to grind the whole car down */ const P = V(); let n = 0, lo = V(1e9, 1e9, 1e9), hi = V(-1e9, -1e9, -1e9);
  G.phys.contactPair(hit.col, hit.otherCol, m => { for (let i = 0; i < m.numSolverContacts(); i++) { const q = m.solverContactPoint(i); if (!q) continue; P.add(q); lo.min(q); hi.max(q); n++; } }); if (hit.at) P.copy(hit.at); else if (n) P.multiplyScalar(1 / n); else P.copy(hit.col.translation());
  const l = e.body.linvel(), d = V(...hit.dir).normalize(); a.set(l.x - r.pv.x, l.y - r.pv.y, l.z - r.pv.z); if (!hit.at && d.dot(a) < 0 && a.lengthSq() > .01) d.negate(); /* giveway.js knows which way and where, and says so before the car feels it */ const w = r.w0; b.copy(P).sub(e.p); c3.crossVectors(w, b).add(r.pv); if (other?.body && !other.def.fixed) { const m = Math.max(.5, other.def.parts ? other.rt?.M || 1000 : other.body.mass()), u = other.body.velocityAtPoint(P); c3.x -= u.x + d.x * J / m; c3.y -= u.y + d.y * J / m; c3.z -= u.z + d.z * J / m; }
  const tip = 1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z), vn = Math.max(0, -c3.dot(d)); let en = .5 * J * vn / r.M * (other?.body && !other.def.fixed ? .5 : 1) * (other || tip > .7 ? 1 : 3.2);                 // roof and sides are thin: a tumbling car suffers more
  if (CARS[e.state.body].trailer) en *= slight(other) ? .06 : .45;      // it is a tenth of a car and made to be loaded: what is thrown on it or slides about does not fold it up
  if (en < .02) return; qa.copy(e.q).invert(); const W = r.crash ||= { t: 0, en: 0, list: [], v0: r.pv.clone(), w0: w.clone(), other: null }; W.en += en; if (other) W.other = other; W.list.push({ slot: o.slot, en, J, p: P.sub(e.p).applyQuaternion(qa), d: d.applyQuaternion(qa), w: n ? hi.sub(lo).length() / 2 : .1 });
});
// after(): blows of three steps belong together
export function feelStep(e) { const r = e.rt, W = r.crash; if (!W || ++W.t < 3) return; r.crash = null; if (W.en > .8) wreck(e, W); }

function wreck(e, W) {
  if (e.state.bare) return;                                            // seats on two rails: nothing left to break
  { const A = CARS[e.state.body].armour; if (A) { W.en *= A; for (const h of W.list) h.en *= A; } }
  const r = e.rt, s = e.state, c = CARS[s.body], l = e.body.linvel(), dV = V(l.x - W.v0.x, l.y - W.v0.y, l.z - W.v0.z), dv = dV.length(), groups = [];
  for (const h of W.list) { let g = groups.find(g => g.d.dot(h.d) > .55 * g.d.length() && g.p.distanceTo(h.p) < 1.6); if (!g) groups.push(g = { p: V(), d: V(), en: 0, hits: {}, lo: V(9, 9, 9), hi: V(-9, -9, -9), w: 0 }); g.p.multiplyScalar(g.en).addScaledVector(h.p, h.en).multiplyScalar(1 / (g.en + h.en)); g.d.addScaledVector(h.d, h.en); g.en += h.en; g.lo.min(h.p); g.hi.max(h.p); g.w = Math.max(g.w, h.w); if (h.slot) g.hits[h.slot] = (g.hits[h.slot] || 0) + h.en; }
  const at = groups.reduce((x, g) => g.en > x.en ? g : x), p = K.worldOf(e, [at.p.x, at.p.y, at.p.z]).clone(); if (dv > 2.5) e.rt.hitAt = G.time; if (dv > 1.2) { emit('crash', e, dv, p, W.other); emit('noise', p, clamp(dv / 12, .15, 1), null); sfx(dv > 8 ? 'crash_big' : dv > 4 ? 'crash' : 'bump', p, clamp(dv / 9, .25, 1), 1.15 - Math.min(.4, r.M / 6000)); } for (let i = 0; i < Math.min(30, W.en * .7); i++) K.spark(p, W.v0.x * .3, 2, W.v0.z * .3);
  if (W.en > 8 && s.strap) { s.strap = false; r.cmd.gas = 0; } if (W.en > 5) r.abuse = Math.min(1, r.abuse + W.en * .003); if (!(r.last?.en > W.en && G.time - r.last.t < 5)) r.last = { en: W.en, dv, t: G.time };
  // coming down on the wheels: springs and floor are made for that. A jump costs nothing much, a fall from a roof still does
  const flat = !W.other && 1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z) > .75, soft = flat ? lerp(.06, 1, smooth(7, 15, -W.v0.y)) : 1, under = g => g.d.y > .6 * g.d.length() ? soft : 1, eased = flat && under(at) < 1 ? Math.hypot(dV.x, dV.z, dV.y * lerp(.45, 1, soft)) : dv;
  for (const g of groups) { g.en *= (G.weld?.blow(e, g) ?? 1) * under(g); crush(e, g, W); } people(e, W, dV, eased, flat && under(at) < .5); if (W.en > 100 && s.on && rand() < W.en / 560) K.die(e); touch(e);
}
// metres a part may be carried along before it has to let go, compared to how far the metal under it went
const BRITTLE = .74, GEO = { bumper: .19, lamp: .15, mirror: .22, hood: .72, trunk: .72, door: .5, exhaust: .46, radiator: .42, alternator: 1, battery: 1, seat: 1, gearbox: 1.6, engine: 1.4, wheel: .5 }, SHEET = new Set(['bumper', 'hood', 'trunk', 'door']);
const moved = (W, at) => { flow({ K: W.K, u: W.u, c: W.c0 }, ...at, a.set(0, 0, 0)); flow({ K: W.K, u: W.u0, c: W.c0 }, ...at, b.set(0, 0, 0)); return a.sub(b).length(); };
/* what softcar.js found out about a crash, put the way wreck() likes it */
function report(e, X) {
  const W = { soft: true, t: 3, en: X.en, v0: X.v0, w0: X.w0, other: X.other, list: [], u: X.u, u0: X.u0, c0: new Float64Array(X.u.length / 3), K: X.K || e.rt.crumple.K }, r = e.rt; let left = X.en; for (const n in X.slots) if (r.slots[n]) { const en = X.en * X.slots[n] / X.hit; if (!(en > .001)) continue; left -= en; W.list.push({ slot: n, en, p: X.at.clone(), d: X.dir.clone(), w: X.w }); } W.list.push({ slot: null, en: Math.max(.01, left), p: X.at.clone(), d: X.dir.clone(), w: X.w });
  sfx('metal_crunch', K.worldOf(e, X.at.toArray()), clamp(X.en / 60, .25, 1), 1.2 - clamp(X.en / 400) * .5); wreck(e, W); if (e.gone) return; const c = CARS[e.state.body];
  for (const p of [...G.players.values()]) if (p.seat?.to === e.id) { const at = c.sit[p.seat.i], d = at ? moved(W, at) : 0; if (d > .16) emit('hurt', p, Math.min(120, (d - .1) * 190), 'crash'); }                 // the cabin came to them
}
/* A pole or a lamp that the car snapped off (giveway.js): at, dir in the world, dir = the way the metal goes. J newton seconds, v how fast it came in, w half the width, v0, w0 the car before the blow. false: this car has no shell to press in */
export function post(e, at, dir, { J, v, w, v0, w0 }) {
  const r = e.rt, s = e.state, c = CARS[s.body]; if (!G.host || !r?.cols || s.bare || c.trailer) return false; qa.copy(e.q).invert(); const p = V().copy(at).sub(e.p).applyQuaternion(qa), d = V().copy(dir).setY(0).normalize().applyQuaternion(qa), up = V(0, 1, 0).applyQuaternion(qa), en = .5 * J * v / r.M, k = (c.armour || 1) * (G.weld?.blow(e, { p, d, en }) ?? 1), deep = Math.min(.42, .019 * v) * k, X = groove(e, p, d, up, deep, w); if (!X) return false;
  const q = V().copy(p); if (Math.abs(d.z) > .6) q.y = lerp(c.clear, c.hoodY || c.belt, .6); dent(s, q, d, deep * .35, w * .8, .3); s.cageN = (s.cageN || 0) + 1; s.dentN = (s.dentN || 0) + 1; r.springs = null; r.undressed = true; report(e, { ...X, en, at: p, dir: d, w, v0, w0, other: null }); return true;
}
function reshape(e, done) {
  const r = e.rt; r.springs = null; const S = r.crumple, c = CARS[e.state.body]; if (!done) return; r.undressed = true; e.state.cageN = (e.state.cageN || 0) + 1; e.state.dentN = (e.state.dentN || 0) + 1; touch(e);
}
export const crash = cars => crashStep(cars), crashed = () => crashAfter(report, reshape);
/* What rests on the roof, or the roof on: read off the contacts of the last step, and off the wheels that stand on it (r.bears, from carStep). See sink() in softcar.js */
const ROOF = [], qr = Q();
export function bear(e, cars) {
  const r = e.rt, s = e.state, c = CARS[s.body], bears = r.bears; r.bears = null; if (!G.host || s.bare || c.trailer || c.roof === false || c.H - c.belt < .15 || !r.cols || (r.clock + e.id) % 3) return; const up = 1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z); if (up > .3 && !bears && !r.sink) { let near = false; for (const o of cars) if (o !== e && o.body && !o.mount && o.p.distanceToSquared(e.p) < 36 && o.p.y > e.p.y + .3) { near = true; break; } if (!near) return; }
  ROOF.length = 0; qr.copy(e.q).invert(); const add = (x, y, z, f) => { a.set(x, y, z).sub(e.p).applyQuaternion(qr); if (a.y > c.belt + .02 && a.z > c.cabin[0] - .15 && a.z < c.cabin[1] + .15) ROOF.push([a.x, a.z, f]); };
  for (const o of r.cols.values()) { if (!o.c.isEnabled() || o.slot && !/^door/.test(o.slot)) continue; G.phys.contactPairsWith(o.c, k => { const ent = k.parent()?.userData; if (slight(ent)) return; G.phys.contactPair(o.c, k, m => { const n = m.normal(); b.set(n.x, n.y, n.z).applyQuaternion(qr); if (Math.abs(b.y) < .5) return; for (let i = 0, l = m.numSolverContacts(); i < l; i++) { const p = m.solverContactPoint(i), J = m.contactImpulse(i); if (p && J > 0) add(p.x, p.y, p.z, J / STEP * Math.abs(b.y)); } }); }); }
  if (bears && up > 0) for (const w of bears) add(w[0], w[1], w[2], w[3]);
  const D = sink(e, ROOF, STEP * 3); if (!D) return; s.cageN = (s.cageN || 0) + 1; s.dentN = (s.dentN || 0) + 1; r.springs = null; r.undressed = true; wakeAll(e, cars); for (const n in r.slots) if (SHEET.has(kindOf(n)) && c.slots[n].at[1] + c.slots[n].size[1] / 2 > c.belt) { imprint(r.slots[n], c.slots[n], D.K, D.u0, D.u); touch(r.slots[n]); }
  const at = K.worldOf(e, [0, c.H * .8, (c.cabin[0] + c.cabin[1]) / 2]); if (!(G.time - (r.groan || 0) < .28)) { r.groan = G.time; sfx(D.h < .12 || rand() < .35 ? 'metal_crunch' : 'part_loose', at, .5 + rand() * .3, .7 + rand() * .3); emit('noise', at.clone(), .5, null); }
  const g = D.h > .22 ? 2 : D.h > .06 ? 1 : 0; if (g) { for (const n of ['windscreen', 'rearwindow', 'windowL', 'windowR']) if (rand() < .4) smashGlass(e, n, g); for (const n in r.slots) if (kindOf(n) === 'door' && rand() < .4) smashGlass(r.slots[n], 'window', g); }
  for (const p of [...G.players.values()]) if (p.seat?.to === e.id) { const q = c.sit[p.seat.i]; if (!q) continue; const y = c.H + shift(e, q[0], c.H, q[2], o1.set(0, 0, 0)).y; if (y < q[1] - .02) emit('hurt', p, Math.min(30, 6 + D.d * 160), 'crash'); }                 // no room left for the head
  touch(e);
}
const wakeAll = (e, cars) => { e.body.wakeUp(); for (const o of cars) if (o !== e && o.body && o.p.distanceToSquared(e.p) < 36) { o.body.wakeUp(); if (o.rt) o.rt.idle = 0; } };
const half = (S, x, y, z) => (Math.abs(x) * S[0] + Math.abs(y) * S[1] + Math.abs(z) * S[2]) / 2;
function crush(e, g, W) {
  const r = e.rt, s = e.state, c = CARS[s.body], d = g.d.normalize(), en = g.en, stiff = Math.abs(d.z) > .6 ? .88 : Math.abs(d.x) > .6 ? .55 : d.y < 0 ? .5 : .1, deep = depthOf(en, stiff), reach = deep + .05, spread = Math.max(g.w, g.hi.distanceTo(g.lo) / 2), shake = en * .1; let taken = 0;
  for (const n of Object.keys(r.slots)) {
    const P = r.slots[n], k = kindOf(n), Tk = TOUGH[k] * (c.shut ? 2.4 : 1), S = c.slots[n]; if (!Tk || !P) continue; const direct = g.hits[n], geo = W.soft ? moved(W, S.at) / GEO[k] : 0, sz = k === 'wheel' ? [P.def.round?.w || .2, (P.def.round?.r || .3) * 1.6, (P.def.round?.r || .3) * 1.6] : S.size; a.set(...S.at).sub(g.p); const al = a.dot(d), t = direct ? 0 : Math.max(0, al - half(sz, d.x, d.y, d.z)); a.addScaledVector(d, -al); a.set(Math.max(0, Math.abs(a.x) - sz[0] / 2), Math.max(0, Math.abs(a.y) - sz[1] / 2), Math.max(0, Math.abs(a.z) - sz[2] / 2)); const x = direct ? 1 : 1 - smooth(.1 + spread * .6, .75 + spread, a.length()), behind = al < -.3 && !direct;
    const sev = behind || d.y > .6 && (k === 'seat' || k === 'battery') ? 0 : en * x * clamp(1 - t / reach), q = Math.max((sev + shake * (WOBBLY[k] ?? .5)) / Tk / BRITTLE, geo) * (.85 + rand() * .3); if (W.soft && SHEET.has(k)) imprint(P, S, W.K, W.u0, W.u); if (q < .03) continue; if (k === 'engine' && geo > .5) K.die(e); if (direct) taken += Tk * .3 * (P.state.hp ?? 1); if (k === 'wheel') { hurtWheel(e, n, q); continue; } strain(e, P, n, k, q, g, W, sev > shake && !W.soft ? deep * x * clamp(1 - t / reach) : 0);
  }
  // the shell takes what the parts in front of it did not
  const left = Math.max(0, en - taken), c1 = depthOf(left, stiff); if (c1 > .012 && !W.soft) { dent(s, g.p, d, c1, spread + .28 + c1 * .5); r.undressed = true; sfx('metal_crunch', K.worldOf(e, g.p.toArray()), clamp(c1 * 3, .2, 1), 1.2 - c1); }
  if (d.y > .6 && en > 9 && s.oil && rand() < en / 160) K.setFault(e, 'oilLeak', .5);
  const cy = (c.belt + c.H) / 2, [z0, z1] = c.cabin, PANE = { windscreen: [0, cy, z1 - (c.rake?.[1] || .3) / 2], rearwindow: [0, cy, z0 + (c.rake?.[0] || .1) / 2], windowL: [c.W / 2, cy, z0 + .4], windowR: [-c.W / 2, cy, z0 + .4] };
  for (const n in PANE) { const dist = a.set(...PANE[n]).distanceTo(g.p), k = (shake * 3.2 + en * 1.4 * clamp(1.15 - dist / 1.5) * (d.y < -.5 ? 3 : 1)) / 100; if (k > 1) smashGlass(e, n, 2); else if (k > .4) smashGlass(e, n, 1); }
  for (const n in r.slots) if (kindOf(n) === 'door') { const P = r.slots[n], k = (shake * 2 + en * 1.5 * clamp(1.1 - a.set(...c.slots[n].at).distanceTo(g.p) / 1.2)) / 100; if (k > .8) smashGlass(P, 'window', 2); else if (k > .4) smashGlass(P, 'window', 1); }
}
/* what a strain does to one part */
function strain(e, P, n, k, q, g, W, bentBy) {
  const s = P.state, hp = s.hp ?? 1, load = q + (1 - hp) * .3 + (s.loose || 0) * .3; s.hp = clamp(hp - q * .32, .04, 1); touch(P); const c = CARS[e.state.body];
  if (bentBy > .015 && PANELS.has(k)) { const S = c.slots[n], R = qb.setFromEuler(eu.set(...S.rot)).invert(), lp = V().copy(g.p).sub(a.set(...S.at)).applyQuaternion(R), ld = V().copy(g.d).applyQuaternion(R); dent(s, lp, ld, Math.min(bentBy, k === 'bumper' ? .16 : .4), .3 + bentBy); if ((k === 'hood' || k === 'trunk') && Math.abs(g.d.z) > .6 && S.size[1] < .2) dent(s, V(0, 0, S.size[2] * (g.d.z < 0 ? .12 : -.12)), V(0, 1, 0), Math.min(.34, bentBy * .8), S.size[2] * .42, 9); }
  if (k === 'radiator') { const RV = P.def.variant; if (q > (RV?.thin ? .12 : .2) && !RV?.tough) K.setFault(e, 'radiatorLeak', clamp(q * (RV?.thin ? 1.5 : 1), .3, 1)); } if (k === 'engine') { s.wear = Math.min(1, (s.wear || 0) + q * .25); } if (k === 'lamp' && s.hp < .55 && !s.dead) { s.dead = 1; sfx('glass_break', K.worldOf(e, c.slots[n].at), .4, 1.5); }
  if (load > LIMITS.off * (LIDS.has(k) ? 1.7 : 1)) return tear(e, P, n, W, load, !!g.hits[n]); if (load > LIMITS.hang && HANGS.has(k)) return dangle(e, P, n); if (q > LIMITS.loose * .5 && load > LIMITS.loose) { s.loose = clamp((s.loose || 0) + q * .9, .15, .95); sfx('part_loose', K.worldOf(e, c.slots[n].at), .5); }
}
// unmount() reads the drawn car, which can be several steps behind the real one: bring it up to date before a part leaves
export const snap = e => { e.mesh.position.copy(e.p); e.mesh.quaternion.copy(e.q); };
/* off, with the momentum it really had: touched parts were stopped by the wall, the ones behind them were not */
export function tear(e, P, n, W, load = 1.2, direct = false) {
  const now = e.body.velocityAtPoint(K.worldOf(e, CARS[e.state.body].slots[n].at)), at = K.worldOf(e, CARS[e.state.body].slots[n].at).clone(), v = V(now.x, now.y, now.z); if (W) { const was = a.copy(at).sub(e.p); was.crossVectors(W.w0, was.clone()).add(W.v0); v.lerp(was, direct ? .06 : clamp((load - .9) * .55, .1, .7)); } P.state.loose = 0; snap(e); unmount(P); K.limbo(P, e); if (P.body) { P.body.enableCcd(true); P.body.setLinvel(v, true); const w = e.body.angvel(); P.body.setAngvel({ x: w.x, y: w.y, z: w.z }, true); } sfx('part_rip', at, .9, 1.2 - P.def.mass / 80); emit('noise', at, .5, null);
}

/* ================= hanging ================= */
const HANG_HITS = layers(LAYER.ITEM, LAYER.GROUND | LAYER.CAR | LAYER.MOB), hinge = S => S.hinge && !S.hinge.slide ? S.hinge : null, zero = S => S.hinge.axis === 'x' ? S.rot[0] : 0;
function follow(e, P) { const v = e.body.velocityAtPoint(P.p), w = e.body.angvel(); P.body.setLinvel(v, true); P.body.setAngvel(w, true); for (let i = 0; i < P.body.numColliders(); i++) P.body.collider(i).setCollisionGroups(HANG_HITS); }   // starts out exactly as fast as the car it was part of
const flippedDoor = (P, n) => P.state.slot && /R$/.test(P.state.slot) !== /R$/.test(n);
export function dangle(e, P, n, end) {                                 // one bolt left
  const c = CARS[e.state.body], S = c.slots[n], k = kindOf(n); P.state.loose = 0; if ((k === 'hood' || k === 'trunk' || k === 'door') && hinge(S)) { ajar(e, P, n, true); sfx('latch_break', P.p, .8); return; } if (k === 'door') return tear(e, P, n);
  const sd = end || (rand() < .5 ? 1 : -1), D = S.size, at = k === 'bumper' ? [S.at[0] + sd * D[0] * .43, S.at[1], S.at[2]] : k === 'exhaust' ? c.stack ? [S.at[0], S.at[1] - D[2] * .45, S.at[2]] : [S.at[0], S.at[1] + .03, S.at[2] + D[2] * .46] : k === 'mirror' ? [S.at[0] - .1, S.at[1] - .04, S.at[2]] : [S.at[0], S.at[1] + .05, S.at[2] - .05];
  P.state.how = { slot: n, sd }; snap(e); hang(P, e, { at, strength: BOND[k], slot: n }); follow(e, P); P.body.setAngularDamping(1.2); sfx('part_loose', P.p, .8); return P.hang;
}
// a door, bonnet or lid that is no longer latched: a hinge with stops
export function ajar(e, P, n, bust = false) {
  const c = CARS[e.state.body], S = c.slots[n], H = hinge(S); if (!H) return null; const at = V(...H.at).applyQuaternion(qa.setFromEuler(eu.set(...S.rot))).add(a.set(...S.at)).toArray(), z = zero(S), far = H.angle * (bust && H.axis === 'x' && S.size[1] < .2 ? 2.1 : 1.08), lim = flippedDoor(P, n) ? {} : { min: Math.min(-.03, far) + z, max: Math.max(.03, far) + z };
  if (bust) P.state.bust = 1; P.state.open = 0; P.state.how = { slot: n }; snap(e); hang(P, e, { at, axis: H.axis === 'x' ? [1, 0, 0] : [0, 1, 0], ...lim, strength: BOND[kindOf(n)] * (bust ? .8 : 1.6), slot: n }); follow(e, P); drive(P, S, 0, 0, bust ? .25 : .7); P.went = false; P.prop = false; P.shove = null; return P.hang;
}
// hinge motors are force based here: scale by the panel's own inertia, so a tailgate and a mirror flap answer alike. A short lid has little of it but still weighs something: never less than it takes to lift it.
// A door of the other side stands turned round on its hinge: nought is half a turn away for it, or it opened into the car
const drive = (P, S, rest, k, c) => { if (P.hang?.slot && S.fits === 'door' && flippedDoor(P, P.hang.slot)) rest += rest > 0 ? -PI : PI; const H = S.hinge, L = Math.hypot(...H.at) + .05, I = P.def.mass * Math.max(L * L * 1.33, H.axis === 'x' ? 2.8 * L / Math.abs(H.angle) : 0); swing(P, rest, k * I, c * I); };
export function openness(e, P, n) { const S = CARS[e.state.body].slots[n], H = hinge(S); if (!H) return 0; qa.copy(e.q).invert().multiply(P.q); if (flippedDoor(P, n)) qa.multiply(qb.setFromAxisAngle(b.set(0, 1, 0), PI)); let w = 2 * Math.atan2(H.axis === 'x' ? qa.x : qa.y, qa.w); if (w > PI) w -= 2 * PI; if (w < -PI) w += 2 * PI; return (w - zero(S)) / H.angle; }
export function shove(e, P, n, open) { const S = CARS[e.state.body].slots[n], H = hinge(S); if (!H || !P.hang) return; P.prop = false; P.shove = { t: open ? .7 : .8, open }; drive(P, S, zero(S) + (open ? H.angle * 1.02 : -H.angle * .12), open ? 30 : 46, open ? 6 : 5); }
function latch(e, P, n, hard) { P.state.open = 0; if (!K.fit(P, e, n)) return; delete P.state.how; sfx(kindOf(n) + '_shut', K.worldOf(e, CARS[e.state.body].slots[n].at), hard ? 1 : .55, .9 + rand() * .15); if (hard) emit('noise', P.p, .3, null); K.habit(e, 'shut'); }

const plate = S => { const [x, y, z] = S.size; return x < y && x < z ? [1, 0, 0, y * z] : y < z ? [0, 1, 0, x * z] : [0, 0, 1, x * y]; };
export function hungStep(e, dt) {                                      // once per step for every car that has something hanging
  const r = e.rt, c = CARS[e.state.body], v = r.v; for (const n in r.hung) { const P = r.hung[n], S = c.slots[n], h = P.hang; if (!h || !P.body) continue; const H = hinge(S), k = kindOf(n);
    if (P.lift) lift(e, P, n, S, dt); if (P.gone || P.hang !== h) continue;
    // caught between the road and a rolling car: the hinge gives before the solver has to choose, and the panel keeps the speed the car had there
    { const u = P.body.linvel(), w = e.body.velocityAtPoint(P.body.translation()); a.set(u.x - w.x, u.y - w.y, u.z - w.z); const s = a.length(), under = 1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z) < .4 && r.vs > 3; if (h.t > .03 && (s > 13 || under && s > 6)) { a.multiplyScalar(Math.min(1, 4 / s)); unhang(P, true); P.body.setLinvel({ x: w.x + a.x, y: w.y + a.y, z: w.z + a.z }, true); const g = P.body.angvel(), q = Math.hypot(g.x, g.y, g.z), k2 = Math.min(1, 9 / (q || 1)); P.body.setAngvel({ x: g.x * k2, y: g.y * k2, z: g.z * k2 }, true); continue; } }
    // wind on the panel
    const [x, y, z, A] = plate(S), l = P.body.linvel(), wi = G.weather?.wind; a.set(x, y, z).applyQuaternion(P.q); b.set(l.x - (wi?.x || 0), l.y, l.z - (wi?.z || 0)); const vn = b.dot(a); if (b.lengthSq() > 6 && !P.body.isSleeping()) { f3.copy(a).multiplyScalar(-.62 * A * vn * Math.abs(vn)); if (H && H.axis === 'x' && y && H.angle < 0 && v > 5) f3.addScaledVector(c3.set(0, 1, 0).applyQuaternion(e.q), .22 * A * v * v * clamp(1 - Math.abs(openness(e, P, n)))); P.body.applyImpulse({ x: f3.x * dt, y: f3.y * dt, z: f3.z * dt }, true); }
    // metal on tarmac
    P.scr = Math.max(0, (P.scr || 0) - dt); if (r.vs > 2.5 && (k === 'bumper' || k === 'exhaust' || k === 'trunk')) { const s2 = S.size, L = s2[0] > s2[2] ? [s2[0] / 2, 0, 0] : [0, 0, s2[2] / 2]; for (const m of [-1, 1]) { b.set(L[0] * m, -s2[1] / 2, L[2] * m).applyQuaternion(P.q).add(P.p); if (b.y - G.height(b.x + G.origin.x, b.z + G.origin.z) < .05) { P.scr = .12; r.drag1 = .2; if (rand() < Math.min(.9, r.vs * .06)) K.spark(b, l.x * .5, 1, l.z * .5); } } }
    if (!H) continue; const o = openness(e, P, n), rate = (o - (P.o1 ?? o)) / dt * Math.abs(H.angle); P.o1 = o; if (o > .14) P.went = true;
    if (P.shove && (P.shove.t -= dt) <= 0) { const op = P.shove.open; P.shove = null; if (op && H.axis === 'x' && !P.state.bust && o > .5) P.prop = true; else drive(P, S, 0, 0, P.state.bust ? .25 : .7); }
    if (P.prop && r.vs > 9) { P.prop = false; drive(P, S, 0, 0, .7); sfx('stay_slip', P.p, .6); }                 // the bonnet stay gives up
    const held = holding(P); if (!P.state.bust && h.t > .3 && o < .06 && (P.went ? rate < -.5 || P.shove || held : !held && !P.shove && h.t > .7)) { latch(e, P, n, rate < -2.5); continue; }
    // a flapping bonnet ends up in the windscreen
    if (k === 'hood' && H.angle < 0 && o > 1.75 && !P.slapped) { P.slapped = true; smashGlass(e, 'windscreen', Math.abs(rate) > 7 || glassOf(e, 'windscreen') ? 2 : 1, [.5, .3]); sfx('panel_slap', P.p, 1); emit('noise', P.p, .6, null); } else if (o < 1.3) P.slapped = false;
  }
}
const holding = P => { for (const p of G.players.values()) if (p.tug?.e === P) return p; return null; };
// Holding E on a dangling part: arms lift it back to its place and the bolts go in. 520 N, no more.
function lift(e, P, n, S, dt) {
  const L = P.lift, B = P.body; if (G.time - L.at > .4) { P.lift = null; return; } const v = B.linvel(), q0 = K.slotRot(S, n, P); a.set(...S.at).applyQuaternion(e.q).add(e.p).sub(P.p); const far = a.length(), u = e.body.velocityAtPoint(P.p), m = P.def.mass; f3.copy(a).multiplyScalar(m * 60).add(b.set(u.x - v.x, u.y - v.y + 9.81 / 14, u.z - v.z).multiplyScalar(m * 14)).clampLength(0, 520); B.applyImpulse({ x: f3.x * dt, y: f3.y * dt, z: f3.z * dt }, true);
  qa.copy(e.q).multiply(q0).multiply(qb.copy(P.q).invert()); if (qa.w < 0) qa.set(-qa.x, -qa.y, -qa.z, -qa.w); const ang = 2 * Math.acos(clamp(qa.w, -1, 1)), w = B.angvel(), [X, Y, Z] = S.size.map(v => v * v * m / 12), t = b.set(qa.x, qa.y, qa.z).multiplyScalar(2 * 70).sub(c3.set(w.x, w.y, w.z).multiplyScalar(13)).applyQuaternion(qb.copy(P.q).invert()); t.set(t.x * (Y + Z), t.y * (X + Z), t.z * (X + Y)).clampLength(0, 160).applyQuaternion(P.q); B.applyTorqueImpulse({ x: t.x * dt, y: t.y * dt, z: t.z * dt }, true);
  L.ok = far < .16 && ang < .45 ? (L.ok || 0) + dt : 0; if ((L.tick = (L.tick || 0) + dt) > .3) { L.tick = 0; if (L.ok) sfx('ratchet', P.p, .5, .9 + rand() * .2); } if (L.ok > .6) { P.lift = null; delete P.state.how; P.state.bust = 0; P.state.loose = 0; P.state.open = 0; K.fit(P, e, n); sfx('bolt_on', P.p, .9); }
}
// something held only by a save file or a scene change: hang it up again
export function rehang(e, P) { const h = P.state.how; if (!h || e.rt.slots[h.slot] || e.rt.hung[h.slot] || P.p.distanceTo(K.worldOf(e, CARS[e.state.body].slots[h.slot].at)) > 2.6) { delete P.state.hang; delete P.state.how; touch(P); return; } hinge(CARS[e.state.body].slots[h.slot]) ? ajar(e, P, h.slot, !!P.state.bust) : dangle(e, P, h.slot, h.sd); }

/* ================= wheels: bent, folded, gone. state.hubs[slot]: 0 straight .. .9 folds .. 1.5 leaves ================= */
export const FOLD = .9;
export function hurtWheel(e, n, q) {
  q *= CARS[e.state.body].armour || 1; const s = e.state, P = e.rt.slots[n]; if (!P || !(q >= 0)) return; const H = s.hubs ||= {}, was = H[n] || 0, now = H[n] = +Math.min(2, was + Math.max(0, q - .1) * .75).toFixed(3); if (now === was) return; const p = K.worldOf(e, CARS[s.body].slots[n].at).clone(); if (now - was > .06) sfx('rim_bend', p, clamp((now - was) * 2, .3, 1)); if (q > .35 && P.def.round) K.blow(e, n); if (now >= FOLD && was < FOLD) { e.rt.undressed = true; sfx('axle_crack', p, 1); emit('noise', p, .6, null); } if (now > 1.5) { H[n] = .35; tear(e, P, n); } touch(e);
}

/* ================= loose things work themselves looser ================= */
export function jolt(e, k) { for (const n in e.rt.slots) { const P = e.rt.slots[n], l = P.state.loose; if (!l) continue; P.state.loose = Math.min(LIDS.has(kindOf(n)) ? .85 : 9, l + k * .012 * (.4 + l) * (.5 + rand())); if (P.state.loose >= 1) { P.state.loose = 0; HANGS.has(kindOf(n)) ? dangle(e, P, n) : tear(e, P, n); } touch(P); } }

/* ================= hands ================= */
const HANGS_OPEN = new Set(['door', 'hood', 'trunk']), hungCar = P => P.hang?.to?.rt?.hung;
const creak = (P, p) => { if ((P.creak || 0) < G.time) { P.creak = G.time + .35 + rand() * .3; sfx('metal_creak', p, .5, .8 + rand() * .4); } };
on('tug', (P, p, f, dir) => {
  if (!G.host) return; if (P.hang && f > 110 && hungCar(P) && (P.state.bust || !HANGS_OPEN.has(P.kind))) { P.hang.hp -= f / P.hang.strength * STEP * .55; creak(P, P.p); if (P.hang.hp <= 0) { unhang(P, true); return; } } const car = P.rt?.cols ? P : P.mount && G.ents.get(P.mount.to)?.rt?.cols ? G.ents.get(P.mount.to) : null, at = p.tug?.p; if (!car || !at) return; const n = P === car ? null : P.mount.slot, k = n && kindOf(n), S = n && CARS[car.state.body].slots[n]; a.set(...at);
  if (n && S) {
    if (S.hinge?.slide) { b.set(...S.hinge.slide).applyQuaternion(car.q).normalize(); P.state.open = clamp((P.state.open || 0) + dir.dot(b) / 750 * STEP * 2.6); if (P.state.open < .03) P.state.open = 0; car.rt.undressed = true; touch(P); return; }
    if (hinge(S)) { P.pull = (P.pullT > G.time - .1 ? P.pull || 0 : 0) + STEP * f / 160; P.pullT = G.time; if (P.pull > .16) { P.pull = 0; ajar(car, P, n); sfx(k + '_open', P.p, .7, .9 + rand() * .2); } return; }
    if (P.state.loose > 0 && k !== 'wheel') { P.state.loose += f / 750 * STEP * .7 * (.4 + P.state.loose); creak(P, a); touch(P); if (P.state.loose >= 1) { P.state.loose = 0; HANGS.has(k) ? dangle(car, P, n) : tear(car, P, n); } return; }
    if (k === 'wheel' && f > 250) { const H = car.state.hubs; if (H?.[n] > .02 && H[n] < FOLD) { H[n] = Math.max(0, H[n] - STEP * .07 * f / 750); creak(P, a); touch(car); } return; }
  }
  if (f > 260 && (P.state.dents?.length || P.state.cage || P.state.bend)) { b.copy(a).sub(P.mount ? K.worldOf(car, S?.at || P.mount.pos) : P.p); qa.copy(car.q); if (S) qa.multiply(qb.setFromEuler(eu.set(...S.rot))); b.applyQuaternion(qa.invert()); if (undent(P, b, STEP * .05 * f / 750)) { creak(P, a); touch(P); if (P === car) car.rt.undressed = true; } }
});
/* the repair hammer: every blow takes a good piece of the nearest dent out, and whatever part it lands on works a little better again */
const dented = s => s.dents?.some(k => !k[9] || k[6] > 20);
export const bruised = (car, P) => { const s = P?.state, c = car?.state; return !!(s && ((s.hp ?? 1) < .88 || s.bend || dented(s) || s.loose > .02) || c && (c.cage || dented(c) || P && c.hubs?.[P.mount?.slot] > .02)); };
export function mend(P, at) {
  if (!G.host || !P) return false; const car = P.rt?.cols ? P : P.mount ? get(P.mount.to) : null, part = P === car ? null : P; if (!bruised(car?.rt?.cols ? car : null, part)) return false;
  for (const o of [part, car]) if (o && (o.rt?.cols || PANELS.has(o.kind))) { o.mesh.updateWorldMatrix(true, false); undent(o, o.mesh.worldToLocal(a.copy(at)).clone(), o === car ? .085 : .1); if (o.rt?.cols) o.rt.undressed = true; touch(o); }
  if (part) { const s = part.state; if (s.hp !== undefined) s.hp = Math.max(s.hp, Math.min(.9, s.hp + .09)); if (s.wear > .3) s.wear = Math.max(.3, s.wear - .05); if (s.loose) s.loose = s.loose < .2 ? 0 : s.loose - .2; touch(part); const H = car?.state.hubs, n = part.mount?.slot; if (H?.[n]) { H[n] = Math.max(0, H[n] - .12); touch(car); } } return true;
}
/* ================= being hit: clubs, bullets, thrown things =================
   batter(car, at, dir, o): one blow in the world. o = { deep: metres, w: half its width, en: joules per kilo for the part it lands on (TOUGH), rip: radius of the hole torn, on: what see() of holes.js found, shot }.
   It lands on the metal that is drawn there, never on the box around it. The part comes loose, hangs or flies off like in a crash; a deep dent goes into the body behind it too. */
const l0 = V(), d0 = V(), n4 = new T.Matrix4();
export function batter(e, at, dir, { deep = 0, w = .1, en = 0, rip = 0, shot = false, on: o }) {
  const r = e.rt, s = e.state, c = CARS[s.body]; if (!G.host || !r?.cols || s.bare) return null; o ||= see(a.copy(at).addScaledVector(dir, -.5).clone(), dir, 1.5, { only: e }); if (!o?.own) return null;
  const own = o.own, slot = own === e ? null : own.mount?.to === e.id && c.slots[own.mount.slot] ? own.mount.slot : null, P = slot && own, k = P && kindOf(slot), hitAt = o.p, arm = c.armour || 1; if (own !== e && !P) { sfx('metal_dent', hitAt, .5, 1.3); return o; } en *= arm;
  const inv = qa.setFromRotationMatrix(m4.copy(own.mesh.matrixWorld)).invert(), di = V().copy(dir).applyQuaternion(inv).normalize(), n = V().copy(o.n).applyQuaternion(inv), d = V().copy(di).multiplyScalar(.4).sub(n).normalize(); deep *= arm * clamp(Math.abs(di.dot(n)), .35, 1);
  const inCar = i4.copy(e.mesh.matrixWorld).invert(), pc = V().copy(hitAt).applyMatrix4(inCar), dc = V().copy(o.n).negate().transformDirection(inCar); { const f = G.weld?.blow(e, { p: pc, d: dc, en }) ?? 1; en *= f; deep *= f; if (f < .7) rip = 0; }
  if (k === 'wheel') { if (!shot) hurtWheel(e, slot, en / 42); return o; }
  if (!P) { dent(s, o.p0, d, deep, w, Math.max(.3, deep * 2.1), rip); const u = o.under, U = u?.own.mount?.to === e.id && !u.own.state.open && u.own; if (U && deep > .008) { dent(U.state, u.p0, l0.copy(dc).transformDirection(n4.copy(U.mesh.matrixWorld).invert().multiply(e.mesh.matrixWorld)).clone(), deep, w, Math.max(.3, deep * 2.1), rip); touch(U); const q = U.mount.slot; strain(e, U, q, kindOf(q), en / TOUGH[kindOf(q)] / BRITTLE, { hits: { [q]: 1 } }, null, 0); } } else if (PANELS.has(k)) { dent(P.state, o.p0, d, k === 'bumper' ? deep * .7 : deep, w, Math.max(.3, deep * 2.1), k === 'bumper' ? 0 : rip); touch(P); if (deep > .04) { const C = shapeOfCar(e); if (C) { flow(C, pc.x, pc.y, pc.z, o1.set(0, 0, 0)); pc.sub(o1); } dent(s, pc, dc, deep * .45, w * 1.25, Math.max(.3, deep * 2.1)); } }
  if (deep > .03) r.undressed = true; if (deep > .008) sfx(deep > .07 ? 'metal_crunch' : 'metal_dent', hitAt, clamp(.35 + deep * 7, .35, 1), clamp(1.4 - deep * 5, .7, 1.4));
  for (let i = 0; i < (shot ? 5 : 3); i++) K.spark(hitAt, o.n.x * 1.5, 1.4, o.n.z * 1.5); touch(e);
  if (P) { if (k === 'lamp' && (shot || en > 5)) P.state.hp = Math.min(P.state.hp ?? 1, .5); if (k === 'mirror') en *= 3; strain(e, P, slot, k, en / (TOUGH[k] || 200) / BRITTLE * (.85 + rand() * .3), { hits: { [slot]: 1 } }, null, 0); if (P.body && !P.mount) { const J = Math.min(P.def.mass * 5, en * 1.4); P.body.applyImpulseAtPoint({ x: dir.x * J, y: dir.y * J + J * .2, z: dir.z * J }, hitAt, true); } }
  return o;
}
// what a bullet finds behind the sheet metal, far metres in: the name of what stopped it, or null
export function inside(e, from, dir, far, en) {
  if (!G.host || !e.rt?.cols) return null; const c = CARS[e.state.body], r = e.rt; i4.copy(e.mesh.matrixWorld).invert(); const p = V().copy(from).applyMatrix4(i4), d = V().copy(dir).transformDirection(i4); let first = null, bt = 1e9;
  for (const n of ['radiator', 'battery', 'engine', 'gearbox']) { const P = r.slots[n], S = c.slots[n]; if (!P || !S) continue; let t0 = 0, t1 = far; for (const [x, i] of [['x', 0], ['y', 1], ['z', 2]]) { const lo = S.at[i] - S.size[i] / 2 - p[x], hi = S.at[i] + S.size[i] / 2 - p[x], v = Math.abs(d[x]) < 1e-5 ? 1e-5 : d[x]; t0 = Math.max(t0, Math.min(lo / v, hi / v)); t1 = Math.min(t1, Math.max(lo / v, hi / v)); } if (t0 <= t1 && t0 < bt) { bt = t0; first = n; } }
  if (!first) return null; const n = first, P = r.slots[n]; P.state.hp = clamp((P.state.hp ?? 1) - en * .006, .04, 1); if (n === 'radiator' && !P.def.variant?.tough && rand() < .25 + en * .02) K.setFault(e, 'radiatorLeak', .4); if (n === 'engine') { P.state.wear = Math.min(1, (P.state.wear || 0) + en * .003); if (en > 8 && e.state.oil && rand() < en * .015) K.setFault(e, 'oilLeak', .4); } sfx('clang', K.worldOf(e, c.slots[n].at), .5, 1.2); touch(P); touch(e); return n;
}
const SOFTLY = { whip: .4, cloth: .4, pop: .15, slap: .15, soft: .15 }, BLADE = new Set(['fireaxe', 'bumpaxe', 'hedgeblade']);     // what gives way itself leaves little behind; what has an edge cuts
// The one who swings decides with his eyes where it lands (weapon.hitOn, items.js). Only a thing that flew, or a club that brushed past, is asked where it touched
on('hit', (t, dmg, dir, by, weapon) => {
  if (!G.host || !t || !(dmg > 0)) return; const car = t.rt?.cols ? t : t.mount && get(t.mount.to)?.rt?.cols ? get(t.mount.to) : null; if (!car && !(is(t, 'part') && PANELS.has(t.kind))) return;
  const L = by?.look, near = L?.e && (L.e === t || L.e.mount?.to === t.id) && L.p?.distanceTo?.(by.eye) < 3 ? L.p : null, at = weapon?.hitOn?.p || weapon?.hitAt || near || weapon?.p; if (!at) return; const M = weapon?.def?.melee, soft = SOFTLY[M?.snd || weapon?.def?.snd] || 1, held = !!weapon?.holder, m = weapon?.def?.mass || 1; dir = V().copy(dir).normalize(); if (M && held) { dmg = Math.max(dmg, M.dmg); if (by?.eye) dir = V().copy(at).sub(by.eye).normalize().addScaledVector(dir, .5).normalize(); }               // away from whoever swings: what the contact says can point back
  const blade = held && BLADE.has(weapon.kind), w = held ? (.075 + .065 * (M?.heavy || 0)) * (blade ? .8 : 1) : clamp(.08 + .036 * Math.sqrt(m), .09, .34), deep = Math.min(.12, (held ? .0018 : .0011) * Math.max(0, dmg - (held ? 6 : 4)) * soft), en = dmg * .5 * soft, only = car || t;
  let o = weapon?.hitOn; if (!o) { o = see(a.copy(at).addScaledVector(dir, -.6).clone(), dir, 1.6, { only }); if (!o?.own && by?.eye && held) { b.copy(at).sub(by.eye).normalize(); o = see(by.eye, b.clone(), at.distanceTo(by.eye) + .5, { only }); } } if (!o) return;
  const G1 = o.panes?.[0]; if (G1) { if (held && soft === 1 && G.time - (G1.own.paneT || -9) > .25) smashGlass(G1.own, G1.name, dmg > 34 || G1.own.state.glass?.[G1.name]?.[0] ? 2 : 1, G1.at); return; }                        // thrown things break glass by themselves, above
  if (!o.own) return; if (car) batter(car, o.p, dir, { deep, w, en, on: o });
  else { if (t.hang && t.hang.hp > 0) { t.hang.hp -= en / 70; if (t.hang.hp <= 0) unhang(t, true); } if (deep > .008) { dent(t.state, o.p0, d0.copy(dir).applyQuaternion(qa.setFromRotationMatrix(m4.copy(t.mesh.matrixWorld)).invert()).normalize(), deep, w, .3); sfx('metal_dent', at, .7); touch(t); } }
  if (soft < .3) return; if (blade && sheet(o)) scar(o, SLIT, .16 + rand() * .06, d0.set(dir.x * .4, -1, dir.z * .4).normalize()); else if (dmg > 5) scar(o, SCUFF, held ? .04 + .035 * (M?.heavy || 0) : clamp(.02 + .012 * Math.sqrt(m), .02, .07), d0.crossVectors(dir, o.n).lengthSq() > .02 ? d0.normalize() : null);
});

/* ================= people outside: nobody is a concrete post, so players never stop a car, they are thrown by it ================= */
export function runOver(e) {
  const r = e.rt, c = CARS[e.state.body]; for (const p of G.players.values()) { if (p.seat || p.dead || p.pos.distanceToSquared(e.p) > 30) continue; a.copy(p.pos).sub(e.p).applyQuaternion(qa.copy(e.q).invert()); const x = c.W / 2 + .24 - Math.abs(a.x), z = c.L / 2 + .24 - Math.abs(a.z); if (x < 0 || z < 0 || a.y > c.H * .95 + .5 || a.y < -.3) continue;
    const u = e.body.velocityAtPoint(p.pos), n = x < z ? b.set(Math.sign(a.x), 0, 0) : b.set(0, 0, Math.sign(a.z)); n.applyQuaternion(e.q).setY(0).normalize(); const vn = (u.x - p.vel.x) * n.x + (u.z - p.vel.z) * n.z; if (vn < .3) continue;
    if (vn < 2.6) { p.vel.x += n.x * vn * 1.1; p.vel.z += n.z * vn * 1.1; continue; } if ((p.runT || 0) > G.time) continue; p.runT = G.time + .6; p.vel.x += n.x * vn * 1.15; p.vel.z += n.z * vn * 1.15; p.vel.y = Math.min(6.5, 1.4 + vn * .3); p.grounded = false; p.pos.y += .06; emit('hurt', p, Math.min(130, (vn - 2.6) * 7.5), 'car'); sfx('body_hit', p.pos, clamp(vn / 9, .4, 1)); emit('noise', p.pos, .5, null); e.body.applyImpulseAtPoint({ x: -n.x * vn * 70, y: 0, z: -n.z * vn * 70 }, p.pos, true); emit('runOver', p, e, vn);
  }
}

/* ================= people inside ================= */
const FLY = 5;      // m/s lost at once. The nose of the car folds and takes the rest, so this is a crash at about 30 km/h: whoever wears no belt goes through the windscreen
function people(e, W, dV, dv, landed) {
  const s = e.state, c = CARS[s.body]; a.copy(dV).applyQuaternion(qa.copy(e.q).invert()); const stop = -a.z; for (const p of [...G.players.values()]) if (p.seat?.to === e.id) {
    const held = !!s.buckled?.[p.id] || !!c.escape || !!c.shut, at = c.sit[p.seat.i]; if (dv > 6.5) emit('hurt', p, Math.min(120, (dv - 6.5) * 4.2 * (held ? .5 : 1)), 'crash'); if (held || stop < FLY || !at || landed) continue;
    const front = at[2] > c.cabin[1] - 1.5; if (!front) { emit('hurt', p, stop * 1.2, 'crash'); continue; } if (glassOf(e, 'windscreen') < 2) smashGlass(e, 'windscreen', 2); if (panes(e).some(m => m.name === 'windscreen') && glassOf(e, 'windscreen') < 2) continue;
    const v = W.v0.clone().multiplyScalar(.82); v.y += 1.6; emit('thrown', p, e, v); if (p.seat?.to === e.id) { stand(p); K.worldOf(e, [at[0], c.H * .85, c.cabin[1] + .5]); p.pos.copy(K.v3); p.vel.copy(v); p.grounded = false; }                 // death.js may do better; without it you simply fly
  }
}
on('stand', (p, e) => { if (e?.state?.buckled?.[p.id]) { delete e.state.buckled[p.id]; touch(e); } });
export const depthLoss = (s, e) => { let n = 0; for (const d of s.dents || []) n += d[6] * Math.min(1, (d[8] / 40) ** 2); const C = bentOf(e); if (C) { let k = 0; for (const v of C.u) k += Math.abs(v); n += k / C.u.length * 4000; } return n * .00035; };                                    // crumpled cars push more air
