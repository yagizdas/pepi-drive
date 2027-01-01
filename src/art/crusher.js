// The machine of the grinder: a shredder that a car falls into (modelled in tools/forge/make/site_crusher.py, works in mods/scrap.js). Only what moves is a mesh of its own: two rollers, flywheel, lever, lamp, counter.
import * as T from 'three'; import { kit } from '../lib.js'; import { C, text, quad, sheetMesh, zone, counter, drums } from './robots.js'; import { still } from './depot/belt.js';
/* Origin on the ground in the middle of the trough, +z is where the ramp comes up. TROUGH: what is inside */
export const TROUGH = { w: 1.75, d: 3.3, edge: 1.5, floor: .55, out: [2.6, .95, -.9], lever: [2.55, 0, 4.3] };
const S = 'crusher/', WEAR = { steel: .46, bare: .28, plastic: .5, plain: .3 }, hub = (m, x, y, z) => { m.position.set(x, y, z); return m; }, one = (n, o) => still([[S + n, 0, 0, 0, { wear: WEAR, ...o }]]);
export function crusher() {
  const g = new T.Group(), { d, lever: [lx, , lz] } = TROUGH, pot = counter(3, .09), show = drums(pot, lx, 1.42, lz + .148);
  const A = hub(one('roller'), -.44, .46, 0), B = hub(one('roller', { mirror: true }), .44, .46, .25), fly = hub(one('fly'), .55, 1, -d - .98);      // the teeth of one run between those of the other
  const lever = zone(hub(one('lever'), lx + .27, 1.22, lz), 'lever'), hit = zone(hub(new T.Mesh(new T.BoxGeometry(.6, .9, .5), new T.MeshBasicMaterial({ visible: false })), lx, 1.32, lz), 'lever'), lamp = hub(kit().ball(.07, '#ff5a3c', 0, 0, 0).mesh('glow', false), lx, 1.68, lz);
  const dark = C.black, yellow = '#d9a63a', H = Math.PI / 2;
  g.add(one('body'), fly, A, B, lever, hit, lamp, show, sheetMesh([
    quad(text('GRINDER\nKEEP OUT WHEN IT RUNS', yellow, dark, 384, 128), 1.5, .5, 0, 2.34, -d + .065), quad(text('PULL', C.cream, C.dark, 128, 64), .16, .08, lx - .1, 1.17, lz + .135),
    quad(text('CAR CRUSHER NO. 3\n40 TONS, NO FEELINGS', dark, yellow, 320, 110), .80, .275, 1.913, 1.90, 1.65, 0, H), quad(text('CUBES COME OUT HERE', yellow, dark, 320, 64), .84, .168, 1.913, 1.98, -.55, 0, H)])); g.userData = { A, B, fly, lever, lamp, pot }; return g;
}
