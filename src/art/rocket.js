// The rocket engine out of the old silo: the one on its stand, the one behind a van or under a small car, and what lifts it out of the hole (mods/rocket.js, the place itself is in services.js)
import * as T from 'three';
import { kit, group, clamp, PI, TAU } from '../lib.js';
import { CARS } from '../cardata.js';
import { C, worn, hazard, text, quad, sheetMesh, zone } from './robots.js';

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

/* ---------- the bell with everything around it. r: radius of its mouth, l: how long, y: where the throat's top begins ---------- */
const COPPER = '#a8643a', STEEL = '#8f8d86', DARK = '#3b3936';
function bell(k, m, r, l, y) {
  const n = 9, P = [], q = i => { const u = i / n; return [r * (.27 + .73 * Math.pow(u, .62)), y + l * u]; }; for (let i = 0; i <= n; i++) P.push(q(i)); for (let i = n; i >= 0; i--) { const [a, b] = q(i); P.push([a - .025 * r, b]); } k.lathe(P, worn('#7b746b', .8, 3), 0, 0, 0, 0, 0, 0, 30);
  for (let i = 1; i <= 7; i++) { const [a, b] = q(i * 9 / 7.3); k.torus(a + .006, .016 * r + .004, i % 2 ? COPPER : STEEL, 0, b, 0, PI / 2, 0, 0, 30); } k.torus(q(9)[0], .035 * r, STEEL, 0, y + l, 0, PI / 2, 0, 0, 30).torus(r * .42, .07 * r, COPPER, 0, y + l * .06, 0, PI / 2, 0, 0, 24);
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, pt = u => { const [R, Y] = q(u); return [Math.cos(a) * (R + .012), Y, Math.sin(a) * (R + .012)]; }; k.tube([pt(.6), pt(3), pt(6), pt(8.8)], .009 * r + .004, '#8a5b3c', 8, 4); }
  m.lathe([[.001, y + .02], [r * .24, y + .02], ...[1, 3, 5, 7, 9].map(i => { const [a, b] = q(i); return [a - .03 * r, b - .01]; })].reverse(), '#1d1916', 0, 0, 0, 0, 0, 0, 24);
}
// chamber, pumps and pipes between the tanks and the bell; s: size
function heart(k, r, y0, l) {
  k.cyl(r * .3, r * .34, l * .5, worn(STEEL, .8, 3), 0, y0 + l * .72, 0, 0, 0, 0, 20).ball(r * .34, worn(STEEL, .7, 3), 0, y0 + l * .46, 0, [1, .6, 1]).cyl(r * .13, r * .13, l * .5, DARK, 0, y0 + l * .2, 0); for (let i = 0; i < 5; i++) k.torus(r * .335, r * .022, COPPER, 0, y0 + l * (.52 + i * .1), 0, PI / 2, 0, 0, 20);
  for (const s of [-1, 1]) {      // a turbopump on each side with its fat pipes
    k.cyl(r * .17, r * .17, l * .55, worn('#6f7f86', .8, 2), s * r * .62, y0 + l * .42, s * r * .12, 0, 0, 0, 16).cyl(r * .23, r * .23, l * .1, DARK, s * r * .62, y0 + l * .42, s * r * .12, 0, 0, 0, 16).ball(r * .17, STEEL, s * r * .62, y0 + l * .7, s * r * .12, [1, .8, 1]);
    k.tube([[s * r * .62, y0 + l * .7, s * r * .12], [s * r * .74, y0 + l * .98, s * r * .1], [s * r * .6, y0 + l * 1.16, 0], [s * r * .4, y0 + l * 1.12, 0]], r * .062, COPPER, 16, 8); k.tube([[s * r * .3, y0, -s * r * .3], [s * r * .66, y0 + l * .06, -s * r * .2], [s * r * .62, y0 + l * .18, s * r * .1]], r * .08, '#9a9184', 14, 8);
    k.tube([[s * r * .2, y0, s * r * .5], [s * r * .3, y0 + l * .4, s * r * .62], [s * r * .1, y0 + l * .8, s * r * .5], [0, y0 + l, s * r * .3]], r * .04, '#b0803a', 16, 6); for (let i = 0; i < 6; i++) k.box(r * .05, r * .05, r * .03, '#c9c2b2', s * r * .62 + Math.cos(i / 6 * TAU) * r * .2, y0 + l * .48, s * r * .12 + Math.sin(i / 6 * TAU) * r * .2);
    k.cyl(r * .03, r * .03, l * 1.1, '#c2bdb0', s * r * .42, y0 + l * .75, -s * r * .45, .3 * s, 0, .22 * s, 8);
  }
  k.tube([[-r * .5, y0 + l * .3, r * .3], [0, y0 + l * .25, r * .62], [r * .5, y0 + l * .3, r * .3]], r * .035, C.black, 14, 6).box(r * .34, r * .3, r * .14, worn('#c08a2a', .8, 2), 0, y0 + l * .36, r * .66).box(r * .24, r * .1, r * .02, '#26231f', 0, y0 + l * .39, r * .74);
}
// the fire: three cones in each other, scaled by mods/rocket.js. They do not light the desert, that is the job of the picture
const FIRE = [['#ff6a1a', .35, 1, 1], ['#ffb040', .5, .72, .72], ['#fff3d0', .85, .42, .5]].map(([c, o, w, l]) => [new T.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false }), w, l]);
export function fire(r, y) { const g = new T.Group(); for (const [m, w, l] of FIRE) { const o = new T.Mesh(new T.LatheGeometry([[r * .9 * w, 0], [r * 1.05 * w, .12 * l], [r * .8 * w, .45 * l], [r * .35 * w, .8 * l], [.001, l]].map(p => new T.Vector2(...p)), 18), m); o.renderOrder = 3; o.userData.ghost = true; g.add(o); } g.position.y = y; g.visible = false; return g; }

/* ---------- the engine as it stands in the silo and as it hangs behind a van. Plate at y 0, mouth of the bell at y 2.1 ---------- */
function engine(s, van) {
  const k = kit(), m = kit(), p = kit(), c = worn('#c9c4b6', .9, 3), y = worn('#c79a2c', .9, 3); 
  k.box(1.76 * s, .1 * s, .16 * s, DARK, 0, .05 * s, .8 * s).box(1.76 * s, .1 * s, .16 * s, DARK, 0, .05 * s, -.8 * s).box(.16 * s, .1 * s, 1.5 * s, DARK, .8 * s, .05 * s, 0).box(.16 * s, .1 * s, 1.5 * s, DARK, -.8 * s, .05 * s, 0).box(2.1 * s, .09 * s, .12 * s, DARK, 0, .05 * s, 0, 0, .78, 0).box(2.1 * s, .09 * s, .12 * s, DARK, 0, .05 * s, 0, 0, -.78, 0);
  if (van) p.box(1.72 * s, .05 * s, 1.7 * s, worn('#5a5a54', .9, 3), 0, .01, 0);
  for (const a of [-1, 1]) for (const b of [-1, 1]) {      // four round tanks in the corners: its own fuel
    p.cyl(.25 * s, .25 * s, .62 * s, a * b > 0 ? c : y, a * .6 * s, .46 * s, b * .6 * s, 0, 0, 0, 18).ball(.25 * s, a * b > 0 ? c : y, a * .6 * s, .77 * s, b * .6 * s, [1, .55, 1], 18).ball(.25 * s, a * b > 0 ? c : y, a * .6 * s, .15 * s, b * .6 * s, [1, .5, 1], 18); for (const h of [.24, .68]) k.torus(.255 * s, .014 * s, STEEL, a * .6 * s, h * s, b * .6 * s, PI / 2, 0, 0, 20);
    k.tube([[a * .6 * s, .9 * s, b * .6 * s], [a * .56 * s, 1.04 * s, b * .52 * s], [a * .34 * s, .98 * s, b * .34 * s], [a * .24 * s, .8 * s, b * .22 * s]], .034 * s, a * b > 0 ? '#b5b0a4' : COPPER, 14, 7).cyl(.03 * s, .03 * s, .98 * s, STEEL, a * .46 * s, .58 * s, b * .46 * s, b * .28, 0, -a * .28, 8);
  }
  k.torus(.62 * s, .035 * s, STEEL, 0, 1.06 * s, 0, PI / 2, 0, 0, 28); heart(k, .82 * s, .1 * s, .88 * s); bell(k, m, .82 * s, 1.16 * s, .96 * s);
  const g = group(k.mesh('metal'), m.mesh('matte'), p.mesh('enamel'), sheetMesh([quad(text('DANGER', C.cream, '#a5301f', 256, 64), .4 * s, .1 * s, 0, .3 * s, .885 * s)])), f = fire(.8 * s, 2.06 * s); g.add(f); g.userData.fire = f; return g;
}
// the long one: a small car stands on it
function cigar(c) {
  const F = fit(c), K = CARS[c], { r, len } = F, k = kit(), m = kit(), p = kit(), w = worn('#cfc9ba', .9, 3), y = worn('#c79a2c', .9, 3), [, py, pz] = F.at, at = (X, Y, Z) => [X, pz - Z, Y - py];
  const a = -len, b = -F.bell * .75; p.cyl(r, r, b - a - r * .9, w, 0, (a + b + r * .9) / 2, 0, 0, 0, 0, 26).lathe([[.001, a], [r * .35, a + r * .06], [r * .7, a + r * .3], [r * .93, a + r * .65], [r, a + r * .95]], y, 0, 0, 0, 0, 0, 0, 26).cyl(r * 1.004, r * 1.004, .16, y, 0, (a + b) / 2 + len * .12, 0, 0, 0, 0, 26); for (const u of [.12, .38, .64, .9]) k.torus(r + .004, .014, STEEL, 0, a + r + (b - a - r) * u, 0, PI / 2, 0, 0, 26);
  k.lathe([[r, b], [r * .82, b + .12], [r * .5, b + .16]], DARK, 0, 0, 0, 0, 0, 0, 22); heart(k, F.bell * .72, b, F.bell * .72); bell(k, m, r * 1.12, F.bell * .8, 0);
  // two rails the car rests on, and a leg to every wheel
  const half = K.track * .3; for (const s of [-1, 1]) { k.box(.08, K.L * .72, .07, DARK, s * half, pz, r + .04); for (const q of [-.28, 0, .28]) k.box(.05, .08, r * .7, DARK, s * half * .98, pz - K.L * q, r * .8, 0, -s * .25, 0); }
  for (const n in K.slots) if (n.startsWith('wheel')) { const [x, h, z] = K.slots[n].at, s = Math.sign(x), hub = at(x ? x + s * (F.wide - .14) : .0, h - F.lift, z); for (const d of [-.26, .26]) { const f = [s * half, hub[1] + d, r + .04]; beam(k, f, hub, .032, y); } beam(k, [s * half, hub[1], r + .06], hub, .045, STEEL); k.cyl(.07, .07, .2, DARK, hub[0], hub[1], hub[2], 0, 0, PI / 2, 12); }
  const g = group(k.mesh('metal'), m.mesh('matte'), p.mesh('enamel')), f = fire(r * 1.1, F.bell * .76); g.add(f); g.userData.fire = f; return g;
}
const _a = new T.Vector3(), _b = new T.Vector3(), _e = new T.Euler(), _q = new T.Quaternion(), UP = new T.Vector3(0, 1, 0);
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
