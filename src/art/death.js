// The worker when the strings are cut: eleven bodies, ten joints that bend the way people do. Also the belt, the wake-up needle marks and the kilometre post of the last page.
import * as T from 'three';
import { kit, PI } from '../lib.js';
import { piece, SLOTS } from './people.js';
import { JOINT, S, jointsOf } from './cast.js';

const at = (x, y, z = 0) => [x * S, y * S, z * S], j = n => JOINT[n].map(v => v * S);
// n name, c centre when standing (feet at 0, looking along +z, +x is the left side), p parent, j joint, m kg, lim [x, y, z] radians, hinge: only x bends. Lengths in the units of the character files, times S.
const arm = (s, d) => [
  { n: 'upper' + s, p: 1, j: j('upper' + s), c: at(d * .545, 1.46), m: 2.8, r: .15 * S, l: .2 * S, lim: [[-2.7, .9], [-.8, .8], d > 0 ? [-.12, 2.1] : [-2.1, .12]] },
  { n: 'fore' + s, p: 0, j: j('fore' + s), c: at(d * .545, .98), m: 2.2, r: .12 * S, l: .36 * S, hinge: [-2.3, -.05] }];
const leg = (s, d) => [
  { n: 'thigh' + s, p: 0, j: j('thigh' + s), c: at(d * .26, .56), m: 8.5, r: .18 * S, l: .08 * S, lim: [[-1.9, .35], [-.5, .5], d > 0 ? [-.12, .7] : [-.7, .12]] },
  { n: 'shin' + s, p: 0, j: j('shin' + s), c: at(d * .26, .22), m: 5, r: .12 * S, l: .06 * S, hinge: [.03, 2.2], foot: at(0, -.14, .08) }];
export const RIG = [
  { n: 'pelvis', c: at(0, .76), m: 12, box: at(.84, .36, .6) },
  { n: 'chest', p: 0, j: at(0, .95), c: at(0, 1.5), m: 21, box: at(.8, .98, .64), lim: [[-.3, .8], [-.4, .4], [-.3, .3]] },
  { n: 'head', p: 1, j: j('head'), c: at(0, 2.48, .02), m: 5, ball: .44 * S, lim: [[-.55, .7], [-.8, .8], [-.45, .45]] },
  ...arm('L', 1), ...arm('R', -1), ...leg('L', 1), ...leg('R', -1)];
RIG[4].p = 3; RIG[6].p = 5; RIG[8].p = 7; RIG[10].p = 9; export const PARTS = RIG.length, HEAD = 2, CHEST = 1, HANDS = [4, 6], FEET = [8, 10];
// The people who are not Pepi are built like people: the same eleven pieces round their own joints. rigOf(who) is what everything below asks.
const rigs = new Map();
export const rigOf = who => {
  const J = jointsOf(who); if (Math.abs(J.head[1] - JOINT.head[1] * S) < .01) return RIG; let R = rigs.get(J); if (R) return R;
  const mid = (a, b, k = .5) => J[a].map((v, i) => v + (J[b][i] - v) * k), far = (a, b) => Math.hypot(...J[a].map((v, i) => v - J[b][i])), H = J.hips, y = J.upperL[1];
  const limb = (b, a, c, r) => ({ ...b, j: J[a], c: mid(a, c), r, l: Math.max(.04, far(a, c) - r * 1.7) });
  R = RIG.map(b => {
    const s = b.n.slice(-1), n = b.n.slice(0, -1); if (b.n === 'pelvis') return { ...b, c: [0, H[1] + .035, H[2]], box: [.34, .19, .23] }; if (b.n === 'chest') return { ...b, j: J.chest, c: [0, (J.chest[1] + y) / 2 + .045, H[2] + .01], box: [.33, y - J.chest[1] + .04, .23] }; if (b.n === 'head') return { ...b, j: J.head, c: [0, J.head[1] + .085, J.head[2] + .015], ball: .125 };
    if (n === 'upper') return limb(b, b.n, 'fore' + s, .05); if (n === 'fore') { const L = limb(b, b.n, 'hand' + s, .042); return { ...L, l: L.l + .10, c: [L.c[0], L.c[1] - .05, L.c[2]] }; } if (n === 'thigh') return limb(b, b.n, 'shin' + s, .075); const L = limb(b, b.n, 'foot' + s, .055), f = J['foot' + s]; return { ...L, foot: [f[0] - L.c[0], .045 - L.c[1], f[2] + .05 - L.c[2]], sole: [.10, .08, .26] };
  }); rigs.set(J, R); return R;
};
export const shapeOf = (i, who) => { const b = rigOf(who)[i], o = b.sole || [.27 * S, .15 * S, .45 * S], f = { friction: .8, bounce: .02 }; return b.box ? [{ t: 'box', w: b.box[0], h: b.box[1], d: b.box[2], ...f }] : b.ball ? [{ t: 'ball', r: b.ball, ...f }] : b.foot ? [{ t: 'cap', r: b.r, h: b.l, mass: b.m - 1, ...f }, { t: 'box', w: o[0], h: o[1], d: o[2], at: b.foot, mass: 1, ...f }] : [{ t: 'cap', r: b.r, h: b.l, ...f }]; };
const xyz = (a, b = [0, 0, 0]) => ({ x: a[0] - b[0], y: a[1] - b[1], z: a[2] - b[2] });
// Joins part i to its parent. `stiff` is the rub in every joint: a tired body, not a rope.
export function join(R, phys, bodies, i, who, stiff = 1) {
  const rig = rigOf(who), b = rig[i], J = R.JointData, a = xyz(b.j, rig[b.p].c), c = xyz(b.j, b.c), j = phys.createImpulseJoint(b.hinge ? J.revolute(a, c, { x: 1, y: 0, z: 0 }) : J.spherical(a, c), bodies[b.p], bodies[i], true), rub = b.m * .045 * stiff; j.setContactsEnabled(false);
  if (b.hinge) { j.setLimits(...b.hinge); j.configureMotorModel(R.MotorModel.ForceBased); j.configureMotorVelocity(0, rub); } else for (let k = 0; k < 3; k++) { j.rawSet.jointSetLimits(j.handle, 3 + k, ...b.lim[k]); j.rawSet.jointConfigureMotorModel(j.handle, 3 + k, R.MotorModel.ForceBased); j.rawSet.jointConfigureMotorVelocity(j.handle, 3 + k, 0, rub); } return j;
}
export const limbModel = (who, i) => piece(who, RIG[i].n, rigOf(who)[i].c);

/* ---------- a belt that has done this before ---------- */
export function belt() { const k = kit(); k.box(.44, .05, .012, '#3a3129', 0, .02, .16).box(.012, .05, .3, '#3a3129', .22, .02, .01).box(.012, .05, .3, '#3a3129', -.22, .02, .01).box(.07, .07, .022, '#b9a24e', .05, .02, .165).box(.03, .03, .026, '#a3352a', .05, .02, .167); const m = k.mesh('matte'); m.scale.set(1.42, 1.3, 1.45); return m; }
/* ---------- the last page: a kilometre post, a lamp made from a jar, and the helmet nobody will need ---------- */
export function lastPost(slot, km) {
  const g = new T.Group(), k = kit(); k.box(.2, 1.02, .16, '#d9d2bf', 0, .51, 0).cyl(.1, .1, .16, '#d9d2bf', 0, 1.02, 0, PI / 2, 0, 0, 18).box(.206, .12, .166, SLOTS[slot % SLOTS.length], 0, .2, 0).box(.3, .05, .26, '#8d8272', 0, .02, 0); g.add(k.mesh('matte'));
  const c = document.createElement('canvas'); c.width = 128; c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#d9d2bf'; x.fillRect(0, 0, 128, 128); x.fillStyle = '#2a201b'; x.textAlign = 'center'; x.font = '800 30px ui-monospace,Menlo,monospace'; x.fillText('KM', 64, 44); x.font = `800 ${km >= 100 ? 40 : 50}px ui-monospace,Menlo,monospace`; x.fillText(km.toFixed(km < 100 ? 1 : 0), 64, 96); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace;
  const f = new T.Mesh(new T.PlaneGeometry(.18, .18), new T.MeshStandardMaterial({ map: t, roughness: .9 })); f.position.set(0, .84, -.082); f.rotation.y = PI; g.add(f); const jar = kit().cyl(.045, .05, .11, '#ffd27a', 0, 1.2, 0).cyl(.03, .045, .03, '#5b4632', 0, 1.27, 0).mesh('glow', false); g.add(jar); g.userData.jar = jar; return g;
}
