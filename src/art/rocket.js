// The rocket engine out of the old silo: the one on its stand, the one behind a van or under a small car, and what lifts it out of the hole (mods/rocket.js, the place itself is in services.js)
import * as T from 'three';
import { kit, group, clamp, PI, TAU } from '../lib.js';
import { CARS } from '../cardata.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { C, worn, hazard, text, quad, sheetMesh, zone } from './robots.js'; import { build } from './bodies.js';

/* the hole: d deep, s half its width inside, step: how wide the stairs along its walls are, lift: width of the platform, top: how far above the ground the platform stops */
export const SILO = { d: 16, s: 5.2, step: 1.35, lift: 6.2, top: .25, deck: 24 };

/* ---------- how it sits on which car. small: the car stands on top of it, on long legs. Everything in the axes of the car ---------- */
export const small = c => !CARS[c].bed && CARS[c].H < 1.8;
const fits = {}; export function fit(c) {
  if (fits[c]) return fits[c]; const K = CARS[c], back = Math.min(...K.boxes.map(b => b.at[2] - b.size[2] / 2));
  if (small(c)) { const r = clamp(K.track * .3, .33, .48), lift = +(2 * r + .27 - K.clear).toFixed(3), bell = r * 1.75; return fits[c] = { under: 1, r, lift, wide: .2, bell, len: K.L * .74, at: [0, K.clear - r - .05, back - .5 + bell], mass: Math.round(150 + r * 260) }; }
  const s = clamp(Math.min(K.W / 1.9, (K.H - K.clear) / 1.95), .8, 1.3); return fits[c] = { under: 0, s, lift: 0, wide: 0, at: [0, K.clear + .2 + .95 * s, back - .03], mass: Math.round(330 * s) };
}
// the box around it, in its own axes: +y is where the fire comes out, +z is up on the car
export const hull = c => { const F = fit(c || 'pantry'); return F.under ? { size: [F.r * 2, F.len + F.bell * .8, F.r * 2], mid: [0, (F.bell * .8 - F.len) / 2, 0] } : { size: [1.8 * F.s, 2.15 * F.s, 1.8 * F.s], mid: [0, 1.08 * F.s, 0] }; };

/* ---------- the pieces come out of Blender (tools/forge/make/car_rocket.py): core, frame, plate, nose, seg, joint, tail, saddle, strut, eye, shoe. Here they are only put in their places ---------- */
const STEEL = '#8f8d86', DARK = '#3b3936', _m = new T.Matrix4(), _q = new T.Quaternion(), _s = new T.Vector3(), _a = new T.Vector3(), _b = new T.Vector3(), _e = new T.Euler(), UP = new T.Vector3(0, 1, 0);
// list: [part, place, size (number or [x, y, z]), turn (quaternion)]. One mesh for every surface, whatever it is made of
function pack(list) {
  const by = new Map(); for (const [part, at, size = 1, turn] of list) { _m.compose(_a.set(...at), turn || _q.identity(), Array.isArray(size) ? _s.set(...size) : _s.setScalar(size)); for (const o of build('rocket', part).children) { const g = o.geometry.clone().applyMatrix4(_m); if (g.index.array instanceof Uint16Array) g.setIndex(new T.BufferAttribute(new Uint32Array(g.index.array), 1)); (by.get(o.material) || by.set(o.material, []).get(o.material)).push(g); } }
  return [...by].map(([m, l]) => { const o = new T.Mesh(l.length > 1 ? mergeGeometries(l) : l[0], m); if (l.length > 1) l.forEach(g => g.dispose()); o.castShadow = o.receiveShadow = true; return o; });
}
// from a to b: a strut with a fork at both ends
function strut(l, a, b, w = 1, eyes = 1) { const d = new T.Vector3(...b).sub(_b.set(...a)), n = d.length(), q = new T.Quaternion().setFromUnitVectors(UP, d.normalize()), e = eyes ? .09 * w : 0; l.push(['strut', _b.set(...a).addScaledVector(d, e).toArray(), [w, n - 2 * e, w], q]); if (eyes) l.push(['eye', a, w, q], ['eye', b, w, new T.Quaternion().setFromUnitVectors(UP, d.negate())]); }
// the fire: three cones in each other, scaled by mods/rocket.js. They do not light the desert, that is the job of the picture. Drawn after the tyre marks (3), which would lie over them
const FIRE = [['#ff6a1a', .35, 1, 1], ['#ffb040', .5, .72, .72], ['#fff3d0', .85, .42, .5]].map(([c, o, w, l]) => [new T.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false }), w, l]);
export function fire(r, y) { const g = new T.Group(); for (const [m, w, l] of FIRE) { const o = new T.Mesh(new T.LatheGeometry([[r * .9 * w, 0], [r * 1.05 * w, .12 * l], [r * .8 * w, .45 * l], [r * .35 * w, .8 * l], [.001, l]].map(p => new T.Vector2(...p)), 18), m); o.renderOrder = 4; o.userData.ghost = true; g.add(o); } g.position.y = y; g.visible = false; return g; }

/* ---------- the engine as it stands in the silo and as it hangs behind a van. Plate at y 0, mouth of the bell at y 2.1 ---------- */
function engine(s, van) { const g = group(...pack([['core', [0, 0, 0], s], ['frame', [0, 0, 0], s], ...(van ? [['plate', [0, 0, 0], s]] : [])])), f = fire(.8 * s, 2.06 * s); g.add(f); g.userData.fire = f; return g; }
// the long one: a small car stands on it
function cigar(c) {
  const F = fit(c), K = CARS[c], { r, len } = F, k = kit(), l = [], [, py, pz] = F.at, at = (X, Y, Z) => [X, pz - Z, Y - py], a = -len + r * .95, b = -r * 1.3125, n = Math.max(2, Math.round((b - a) / r)), h = (b - a) / n;
  l.push(['nose', [0, -len, 0], r], ['tail', [0, 0, 0], r], ['core', [0, r * -1.4686, 0], r * 1.366]); for (let i = 0; i < n; i++) l.push(['seg', [0, a + i * h, 0], [r, h, r]]); for (let i = 0; i <= n; i++) l.push(['joint', [0, a + i * h, 0], r]);
  // two rails the car rests on, feet from them to the rings of the tank, and a leg to every wheel
  const half = K.track * .3, y0 = pz - K.L * .36, y1 = pz + K.L * .36, z = r + .04, side = Math.sqrt(Math.max(.02, r * r - half * half)); for (const s of [-1, 1]) {
    for (const [w, d, e] of [[.085, .012, .032], [.085, .012, -.032], [.014, .06, 0]]) k.box(w, y1 - y0, d, worn(DARK, .5, 3), s * half, (y0 + y1) / 2, z + e); for (const y of [y0, y1]) k.box(.09, .014, .082, STEEL, s * half, y, z); for (let y = y0 + .12; y < y1; y += .22) for (const e of [-1, 1]) k.cyl(.008, .008, .006, '#b5afa2', s * half + e * .027, y, z + .041, PI / 2, 0, 0, 6);
    for (let i = 0; i < n; i++) { const y = a + (i + .5) * h; if (y < y0 + .06 || y > y1 - .06) continue; if (s > 0) l.push(['saddle', [0, y, 0], r]); k.cyl(.020, .030, z - .036 - side, worn('#6d675d', .6, 3), s * half, y, (z - .036 + side) / 2, PI / 2, 0, 0, 14).box(.10, .12, .012, STEEL, s * half, y, z - .042).cyl(.034, .042, .022, STEEL, s * half, y, side + .012, PI / 2, 0, 0, 16); for (const p of [-1, 1]) k.cyl(.008, .008, .012, '#c3bdae', s * half + p * .036, y + .045, z - .032, PI / 2, 0, 0, 6).cyl(.008, .008, .012, '#c3bdae', s * half + p * .036, y - .045, z - .032, PI / 2, 0, 0, 6); }
  }
  for (const w in K.slots) if (w.startsWith('wheel')) { const [x, hh, zz] = K.slots[w].at, s = Math.sign(x) || 1, hub = at(x ? x + s * (F.wide - .14) : 0, hh - F.lift, zz); l.push(['shoe', hub, 1, x < 0 ? new T.Quaternion().setFromAxisAngle(UP, PI) : null]); const inn = [hub[0] - s * .075, hub[1], hub[2]]; for (const d of [-.26, .26]) strut(l, [s * half, hub[1] + d, z], [inn[0], hub[1] + d * .12, hub[2]], 1.05); strut(l, [s * r * .96, hub[1], hub[2] * .25], [inn[0], hub[1], hub[2] - .01], .9, 1); }
  const g = group(k.mesh('metal'), ...pack(l)), f = fire(r * 1.1, F.bell * .76); g.add(f); g.userData.fire = f; return g;
}
function beam(k, a, b, r, c) { _a.set(...a); _b.set(...b).sub(_a); const l = _b.length(); _e.setFromQuaternion(_q.setFromUnitVectors(UP, _b.normalize())); _a.addScaledVector(_b, l / 2); k.cyl(r, r, l, c, _a.x, _a.y, _a.z, _e.x, _e.y, _e.z, 8); }
export const rocket = c => c && small(c) ? cigar(c) : engine(fit(c || 'pantry').s, true);

/* ---------- the platform with the engine on its stand: origin at the top of the plate ---------- */
export function hoist() {
  const k = kit(), e = kit(), n = SILO.lift, h = n / 2, g = new T.Group(), st = new T.Group(), c = worn('#6e6a60', .9, 2), rust = worn('#74482c', .9, 3); k.box(n, .1, n, c, 0, -.05, 0).box(n - .3, .16, n - .3, DARK, 0, -.17, 0); for (let i = 0; i < 9; i++) k.box(n - .5, .012, .05, '#8b877c', 0, .003, -h + .55 + i * (n - 1.1) / 8); for (const s of [-1, 1]) { e.box(n, .014, .26, hazard(), 0, .006, s * (h - .13)); e.box(.26, .014, n - .52, hazard(), s * (h - .13), .006, 0); for (const z of [-1, 1]) { k.box(.3, .5, .3, rust, s * (h - .1), -.1, z * (h - .1)); k.cyl(.11, .11, .1, STEEL, s * (h + .04), .06, z * (h - .1), PI / 2, 0, 0, 14); } }
  const q = kit(), S = 1.2, T0 = 2.75; for (const a of [-1, 1]) for (const b of [-1, 1]) { beam(q, [a * 1.35, 0, b * 1.35], [a * .92, T0, b * .92], .07, rust); q.box(.34, .05, .34, rust, a * 1.35, .025, b * 1.35); } for (const s of [-1, 1]) { beam(q, [-1.28, .5, s * 1.28], [1.28, .5, s * 1.28], .045, rust); beam(q, [s * 1.28, .5, -1.28], [s * 1.28, .5, 1.28], .045, rust); beam(q, [-1.28, .5, s * 1.28], [.98, 2.3, s * 1.0], .03, rust); beam(q, [s * 1.28, .5, 1.28], [s * 1.0, 2.3, -.98], .03, rust); q.box(2.3, .16, .16, rust, 0, T0, s * .96).box(.16, .16, 2.1, rust, s * .96, T0, 0); }
  const r = engine(S, false); r.rotation.x = PI; r.position.y = T0 + .1; st.add(q.mesh('metal'), r); g.add(k.mesh('metal'), e.mesh('enamel'), st); g.userData = { stand: st }; return g;
}
// what one presses at the very bottom
export function desk() {
  const k = kit(), g = new T.Group(), c = worn('#5f6b5a', .9, 2); k.box(.9, .86, .5, c, 0, .43, 0).box(.9, .05, .56, DARK, 0, .9, .03, .35, 0, 0).box(.9, .5, .1, c, 0, 1.3, -.2); for (let i = 0; i < 5; i++) k.cyl(.028, .028, .03, i % 2 ? '#c4482f' : '#c9a545', -.3 + i * .09, 1.42, -.14, PI / 2, 0, 0, 12); for (const s of [-1, 1]) k.cyl(.075, .075, .02, C.cream, s * .22, 1.24, -.145, PI / 2, 0, 0, 18).box(.008, .055, .01, '#26231f', s * .22 + .01, 1.255, -.13, 0, 0, s * .6); k.cyl(.17, .19, .05, hazard(), 0, .95, .06, .35, 0, 0, 22);
  const b = zone(group(kit().cyl(.115, .115, .08, '#c42a1c', 0, .04, 0, 0, 0, 0, 22).ball(.115, '#d8382a', 0, .075, 0, [1, .35, 1], 18).mesh('enamel')), 'button'), hit = zone(new T.Mesh(new T.BoxGeometry(.8, .5, .6), new T.MeshBasicMaterial({ visible: false })), 'button'); b.position.set(0, .965, .065); b.rotation.x = .35; hit.position.set(0, 1.05, .05);
  const lamp = kit().ball(.06, '#ff5a3c', 0, 0, 0).mesh('glow', false); lamp.position.set(.34, 1.62, -.2); g.add(k.mesh('enamel'), b, hit, lamp, sheetMesh([quad(text('LIFT', C.cream, C.dark, 128, 48), .26, .1, -.28, 1.6, -.145)])); g.userData = { b, lamp }; return g;
}
