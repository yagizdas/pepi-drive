// The wreckage round the hole the big machine leaves. Shapes only; where they lie: src/mods/collapse.js.
//   ruin(kind)        → { mesh, boxes }: one piece of the machine, half in the ground
import * as T from 'three';
import { PI, TAU, clamp, lerp, hash, kit, group } from '../lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), RUST = '#6b3a26', DARK = '#2b2522', IRON = '#4a4039', HAZ = '#c99a24';
const beam = (k, len, c = RUST, s = 1) => { k.box(len, .09 * s, .56 * s, c, 0, .26 * s, 0).box(len, .09 * s, .56 * s, c, 0, -.26 * s, 0).box(len, .5 * s, .08 * s, DARK, 0, 0, 0); for (let x = -len / 2 + .4; x < len / 2; x += .95) k.box(.07 * s, .46 * s, .5 * s, IRON, x, 0, 0); };

/* ---------- what is left of it ---------- */
export const RUINS = 5;
export function ruin(i) {
  const k = kit(), h = j => hash(i * 7 + j, 5); let boxes; if (i === 0) { for (const s of [-1, 1]) for (let y = -2; y < 9; y += .1) if (Math.round(y * 10) % 24 === 0) { k.box(3.2, .24, .24, RUST, 0, y, s * 1.5).box(.24, .24, 3.2, RUST, s * 1.5, y, 0); } for (const a of [-1.5, 1.5]) for (const b of [-1.5, 1.5]) k.box(.34, 12, .34, DARK, a, 3.4, b); k.box(3.6, .5, 3.6, IRON, 0, 9.2, 0); boxes = [[3.4, 12, 3.4, 0, 3.4, 0]]; }
  else if (i === 1) { k.slab([[-4, -2], [-4.6, 3.8], [-1.5, 6.6], [1.2, 5.2], [3.8, 5.8], [4.4, -2]], .9, RUST, 0, 0, 0, .1); for (let z = -3; z < 4; z += 1.5) k.box(.5, 6.6, .3, IRON, .6, 1.4, z); k.box(.4, .7, 7.4, HAZ, .7, 1.2, 0); boxes = [[1.4, 8, 8.4, 0, 1.6, 0]]; }
  else if (i === 2) { k.torus(3.4, 1.0, '#171412', 0, 1.6, 0, 0, .3, 0, 30).cyl(2.6, 2.6, 1.3, RUST, 0, 1.6, 0, PI / 2, 0, .3, 20).cyl(.8, .8, 2.2, IRON, 0, 1.6, 0, PI / 2, 0, .3, 14); boxes = [[8, 7.6, 2.2, 0, 1.6, 0]]; }
  else if (i === 3) { k.box(2.9, 2.9, 8.4, '#2c5450', 0, 1.1, 0); for (let z = -4; z < 4.2; z += .7) for (const s of [-1, 1]) k.box(.12, 2.7, .3, '#23433f', s * 1.48, 1.1, z); k.box(3, .3, 8.6, RUST, 0, 2.5, 0); boxes = [[3, 3, 8.5, 0, 1.1, 0]]; }
  else { for (let j = 0; j < 4; j++) { const q = kit(); beam(q, 6 + h(j) * 3, [RUST, IRON][j % 2], 1.1); k.raw(q.geo().applyMatrix4(new T.Matrix4().compose(V((h(j + 9) - .5) * 2, .5 + j * .5, (h(j + 4) - .5) * 2), new T.Quaternion().setFromEuler(new T.Euler(0, h(j + 2) * 3, (h(j + 6) - .5) * .7)), V(1, 1, 1)))); } boxes = [[5, 2, 2.4, 0, .9, 0]]; }
  return { mesh: k.mesh('matte'), boxes };
}
