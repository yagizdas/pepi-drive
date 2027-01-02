// Dead cars by the road. The same bodies, doors and lids as the ones that still drive (cars.js), stripped, bent, eaten by rust, sunk into the ground, and baked into one piece each.
//   HULKS                their names: scenery (nature.js SHAPES, placed by world.js) and place_wreck (places.js)
//   hulk(name)        → { geo, lo, boxes }: geometry with colours (alpha: how much paint is left, 0 none), y = 0 is the ground; lo: the same for far away; boxes [{ w, h, d, p, q }] to stand against
// What is drawn lies in moulds/wildhulks.json: tools/forge/hulks.mjs puts each car together as LIST says, takes away what nobody can see and thins out the rest. After a change of LIST it has to run again.
// The surface itself, rust, flaking paint and the holes in the sheet, is painted by the shader (look.js hulkGLSL).
import * as T from 'three';
import { PI, clamp, smooth, fbm } from '../lib.js';
import { CARS } from '../cardata.js';
import { pieces } from './moulds.js';

// on: what is still there, and how far it stands open (0 shut); wheels: which are left; lies: what came off and lies beside it, [x, z, turn]
// pose: [pitch, turn, roll], down: how deep it has sunk; lift: how high the middle hangs then (tools/forge/hulks.mjs says it); dents as in carwreck.js [x, y, z cm, direction * 100, depth mm, reach cm, width cm]; cave: how far the roof has come down
export const LIST = {
  hulk0: { body: 'mallow', paint: '#8fa79c', on: { doorL: .85, doorBL: 0, doorBR: .1, trunk: .12, bumperB: 0, seatR: 1, seatBL: 1, seatBR: 1 }, wheels: ['wheelBR'], lies: { hood: [2.1, 2.5, .6] }, pose: [.012, 0, -.035], down: .27, lift: 0.4229, cave: .10, dents: [[-92, 70, 120, 100, -10, 0, 210, 60, 60], [20, 60, 255, -10, 0, -100, 300, 90, 70], [90, 60, -170, -100, 0, 20, 120, 50, 50]] },
  hulk1: { body: 'muckle', paint: '#a86a4a', on: { hood: .8, doorR: .6, bumperF: 0, seatL: 1, lampL: 0 }, wheels: ['wheelFL', 'wheelBR'], lies: { doorL: [2.2, -.4, 1.9] }, pose: [.055, 0, .05], down: .20, lift: 0.7489, cave: .05, dents: [[96, 75, 130, -100, 0, 0, 160, 60, 55], [-60, 140, -40, 20, -100, 0, 180, 50, 70]] },
  hulk2: { body: 'wattle', paint: '#b9a27a', on: { bumperB: 0, trunk: .6, doorR: 0, doorBR: 0, doorBL: .25, seatL: 1, seatBR: 1, exhaust: 0 }, wheels: ['wheelFR', 'wheelBL'], lies: { hood: [-2.3, 1.9, .8] }, pose: [.03, .1, 1.36], down: .22, lift: 0.8151, cave: .12, dents: [[88, 80, -40, -100, 0, 0, 200, 80, 80], [-30, 60, 190, 0, 0, -100, 260, 70, 80]] },
  hulk3: { body: 'shiv', paint: '#9a8f45', on: { trunk: .05, bumperB: 0, exhaust: 0, doorL: .3 }, wheels: ['wheelBL', 'wheelFR'], lies: { hood: [-2.0, 1.2, -.9] }, pose: [-.03, 0, PI + .07], down: .42, lift: 0.0174, cave: .30, dents: [[-85, 60, 60, 100, 0, 0, 180, 60, 60]] },
  hulk4: { body: 'nettle', paint: '#6f8791', on: { trunk: .9, doorR: 0, seatL: 1, bumperB: 0, hood: 0 }, wheels: ['wheelBL'], lies: { doorL: [2.0, -1.7, .4] }, pose: [.16, 0, -.07], down: .36, lift: 0.4492, cave: .07, dents: [[0, 60, 220, 0, 0, -100, 380, 110, 110], [86, 65, -60, -100, 0, 0, 170, 60, 60]] },
};
export const HULKS = Object.keys(LIST), STANDING = ['hulk0', 'hulk1', 'hulk4'];

// The sun has bleached the paint, unevenly; close to the ground there is less of it. What a surface was called says how much paint it had: k100 all of it
function read(part) {
  const l = pieces(part), N = l.reduce((t, g) => t + g.I.length, 0), pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), cs = new Float32Array(N * 4); let i = 0;
  for (const g of l) { const k = +g.tint.slice(1) / 100; for (const v of g.I) { const x = g.P[v * 3], y = g.P[v * 3 + 1], z = g.P[v * 3 + 2]; pos.set([x, y, z], i * 3); nor.set([g.N[v * 3], g.N[v * 3 + 1], g.N[v * 3 + 2]], i * 3); cs.set([g.C[v * 3], g.C[v * 3 + 1], g.C[v * 3 + 2], k === 1 ? clamp(.35 + .75 * fbm(x * 1.7 + 4, z * 1.5 + y * 1.9, 11) + .25 * smooth(.1, .8, y)) : k], i * 4); i++; } }
  const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('normal', new T.BufferAttribute(nor, 3)); geo.setAttribute('color', new T.BufferAttribute(cs, 4)); geo.computeBoundingSphere(); return geo;
}
const made = {};
export function hulk(name) {
  if (made[name]) return made[name]; const S = LIST[name], X = CARS[S.body], a = new T.Vector3(), mid = new T.Vector3(0, X.H / 2, 0), Q = new T.Quaternion().setFromEuler(new T.Euler(S.pose[0], S.pose[1], S.pose[2], 'YXZ'));
  const M = new T.Matrix4().compose(mid.negate().applyQuaternion(Q).add(new T.Vector3(0, S.lift, 0)), Q, new T.Vector3(1, 1, 1));      // turned about the middle of the car, then down into the ground
  const boxes = X.boxes.filter(k => (!k.slot || S.on[k.slot] === 0)).map(k => { const roof = k.at[1] > X.belt + .1; return { w: k.size[0], h: k.size[1], d: k.size[2], p: a.set(k.at[0], k.at[1] - (roof ? S.cave * .8 : 0), k.at[2]).applyMatrix4(M).toArray(), q: Q.toArray() }; }).filter(k => k.p[1] > -.6);
  return made[name] = { geo: read('wildhulks/' + name), get lo() { return read('wildhulks/' + name + '_lo'); }, boxes };
}
