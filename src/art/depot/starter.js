// The cabinet that starts a depot without power (kind 'starter' in mods/haven.js)
import * as T from 'three'; import { kit, group, PI } from '../../lib.js';
import { worn, quad, text, sheetMesh } from '../robots.js'; import { dim } from '../homes.js';
/* ---------- the cabinet that starts a depot: a battery goes on its shelf ---------- */
export const CELL = [0, .74, .02];
export function starter() {
  const k = kit(), c = worn('#7a7f74', .6, 1.5), d = '#4a4d47'; for (const e of [-1, 1]) k.box(.06, .3, .4, d, e * .36, .15, 0).box(.05, 1.25, .46, c, e * .4, .9, 0); k.box(.85, .05, .46, c, 0, .3, 0).box(.85, .05, .5, c, 0, 1.54, .01).box(.8, 1.24, .03, dim2(c), 0, .92, -.21).box(.8, .04, .42, d, 0, .68, 0).box(.76, .36, .04, c, 0, 1.34, .2).box(.76, .3, .04, c, 0, .47, .2);
  const leaf = kit().box(.8, 1.2, .03, c, .4, 0, 0).mesh('metal'), lid = group(leaf); lid.position.set(-.41, .92, .25); for (const y of [.5, 1.35]) k.cyl(.018, .018, .1, d, -.42, y, .24, 0, 0, 0, 8);                    // its door, open
  const cab = kit(); for (const [e, col] of [[-1, '#8d2a1e'], [1, '#23211f']]) cab.tube([[e * .3, 1.16, -.1], [e * .3, 1.02, .08], [e * .2, .99, .1], [e * .13, .96, .05]], .013, col, 10, 8).box(.05, .05, .08, col, e * .13, .95, .05);
  const s = [quad(text('EMERGENCY START', '#a8842c', '#1f1c1a', 256, 64), .7, .17, 0, 1.415, .222), quad(text('CONNECT 12 V BATTERY', '#d9d2ba', '#3a3632', 256, 64), .7, .15, 0, 1.25, .222)];
  const lamp = new T.Mesh(new T.SphereGeometry(.045, 14, 10), new T.MeshBasicMaterial({ color: '#ff4a30', toneMapped: false })); lamp.position.set(.3, 1.6, .06); k.cyl(.06, .06, .05, d, .3, 1.58, .06, 0, 0, 0, 14); const o = group(lid, k.mesh('metal'), cab.mesh('rubber'), sheetMesh(s), lamp); o.userData = { lamp, lid, wide: -1.9 }; return o;
}
const dim2 = f => p => dim(typeof f === 'function' ? f(p, p) : f, .7);
