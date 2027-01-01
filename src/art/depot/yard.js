// The ground of a depot: the slab, the ways in, paint on it, the signs with its number. The sand over it: mods/depotsand.js. What one bumps into: depotShapes in art/robots.js
import { kit, hash, rng, vnoise, PI } from '../../lib.js';
import { C, mix, PAD, quad, text, digit, sheetMesh } from '../robots.js';
const hb = -PI / 2;
// g: the group of the depot. n its number, ways: the geometry of the two ramps
export function draw(g, { n, seed, ways }) {
  const k = kit(), sg = [], num = String(n), { x0, x1, z: Z } = PAD, slab = p => mix(C.conc, '#6d655a', vnoise(p.x * .7, p.z * .7, seed) * .8);
  for (let i = 0; i < 6; i++) for (let j = 0; j < 9; j++) { const w = (x1 - x0) / 6, d = Z * 2 / 9; k.box(w - .03, .3, d - .03, slab, x0 + (i + .5) * w, -.09 - hash(i, j, seed) * .012, -Z + (j + .5) * d); } k.box(x1 - x0 - .1, .2, Z * 2 - .1, '#4d463d', (x0 + x1) / 2, -.1, 0);
  for (const w of ways) k.add(w, slab);
  const P = '#d8b34a', t = .064, line = (w, d, x, z, ry = 0, c = P) => k.box(w, .008, d, c, x, t, z, 0, ry, 0); line(.14, 7.4, -1.75, 0); line(.14, 7.4, 1.75, 0); for (const z of [-3.7, 3.7]) line(3.6, .14, 0, z); for (let i = -4; i < 5; i++) for (const s of [-1, 1]) line(.12, .7, s * 2.1, i * .85, .7); for (const z of [-9.5, 9.5]) { line(.16, 1.6, 0, z); line(.16, .8, .24, z + .6, .7); line(.16, .8, -.24, z + .6, -.7); line(.16, .8, .24, z - .6, -.7); line(.16, .8, -.24, z - .6, .7); }
  const st = k.mesh('matte'); st.castShadow = true; g.add(st);
  sg.push(quad(text('PARK\nHERE', '#8d8578', P, 256, 96), 1.7, .62, 0, .069, -2.6, hb, 0, PI), quad(text('PARK\nHERE', '#8d8578', P, 256, 96), 1.7, .62, 0, .069, 2.6, hb, 0, 0));
  const roadSign = (x, z, ry) => { const c = Math.cos(ry), s = Math.sin(ry), o = (u, w = .06) => [x + c * u + s * w, z - s * u + c * w]; sg.push(quad(text('DEPOT', C.dark, C.yellow, 256, 64), 1.7, .44, ...((p) => [p[0], 3.75, p[1]])(o(0)), 0, ry)); [...num].forEach((d, i) => sg.push(quad(digit(d), .66, 1, ...((p) => [p[0], 2.95, p[1]])(o((i - (num.length - 1) / 2) * .7)), 0, ry))); };
  const sk = kit(); for (const [z, ry] of [[-Z + .4, PI], [Z - .4, 0]]) { sk.box(2.1, 1.75, .08, C.dark, x0 + .9, 3.25, z).cyl(.06, .08, 3.2, C.steel, x0 + .1, 1.6, z).cyl(.06, .08, 3.2, C.steel, x0 + 1.7, 1.6, z); roadSign(x0 + .9, z, ry); } g.add(sk.mesh('metal')); g.add(sheetMesh(sg));
}
