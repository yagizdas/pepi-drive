// The grinder by the road, the box in the depots that takes what comes out of it, and the cube itself (mods/scrap.js)
import * as T from 'three';
import { kit, group as grouped, hash, PI, TAU } from '../lib.js';
import { worn, text, quad, sheetMesh, counter, drums } from './robots.js'; import { still } from './depot/belt.js';
const group = (...l) => l.length ? grouped(...l) : new T.Group(), hub = (m, x, y, z) => { m.position.set(x, y, z); return m; };
export const side = v => .16 * Math.cbrt(Math.max(1, v)) + .02;       // how big a pressed cube is that is worth v
const PAINTS = ['#8a4034', '#4f6a78', '#a8893f', '#6d7468', '#9a968a', '#5f4a3c'];
export function cube(v, seed = 1) {
  const k = kit(), s = side(v), h = i => hash(seed, i, 71); k.box(s * .94, s * .94, s * .94, worn('#5d5a55', .9, .4), 0, 0, 0);
  // folded sheets pressed flat on every side, some with their old paint still on
  for (let f = 0; f < 6; f++) for (let i = 0; i < 5; i++) { const n = f * 9 + i, a = (h(n) - .5) * s * .5, b = (h(n + 200) - .5) * s * .5, w = s * (.3 + h(n + 400) * .4), d = s * (.18 + h(n + 600) * .3), o = s * .47 + i * .0015, c = worn(h(n + 800) < .55 ? PAINTS[Math.floor(h(n + 900) * 6)] : '#77736b', .9, .3), r = (h(n + 500) - .5) * .9, t = s * .03; if (f < 2) k.box(w, t, d, c, a, (f ? -1 : 1) * o, b, 0, r, 0); else if (f < 4) k.box(w, d, t, c, a, b, (f === 2 ? 1 : -1) * o, 0, 0, r); else k.box(t, d, w, c, (f === 4 ? 1 : -1) * o, a, b, r, 0, 0); }
  for (let i = 0; i < 3; i++) k.cyl(s * .02, s * .02, s * .5, '#3a3734', (h(i + 40) - .5) * s * .6, s * .42, (h(i + 50) - .5) * s * .6, 1.2 + h(i) * .6, h(i + 9) * 3, 0, 6);
  return k.mesh('metal');
}
export { box } from './depot/scrapbox.js';
export { crusher, TROUGH } from './crusher.js';      // the big one
// The casino takes parts as well: a brass mouth in the wall, a red hood over it, and a cup where the money lands
export function mouth() {      // modelled in tools/forge/make/site_casinomach.py
  const S = 'casinomach/', g = group(), lamps = kit(), pay = counter(2, .1); for (let i = 0; i < 14; i++) { const a = (i + .5) / 14 * TAU; lamps.add(new T.ConeGeometry(.021, .020, 8, 1, true), p => p.y > 0 ? '#fff0c4' : i % 2 ? '#ffb84e' : '#ff6a3c', Math.cos(a) * .455, 1.06 + Math.sin(a) * .455, .367, PI / 2); }
  const teeth = [0, 1, 2, 3, 4, 5].map(i => { const t = still([[S + 'blade', 0, 0, 0, { wear: { steel: .4, bare: .2 } }]]), h = group(t); h.position.set(0, 1.06, .2665); h.rotation.z = i / 6 * TAU; g.add(h); return t; });      // six leaves behind the plate: they move outwards
  g.add(still([[S + 'mouth', 0, 0, 0, { wear: { wood: .2, bare: .16, steel: .3 } }]]), lamps.mesh('glow', false), drums(pay, .3, 1.663, .310), sheetMesh([quad(text('CASH FOR PARTS\nFAST MONEY, BAD PRICE', '#e9b95c', '#2a1a1c', 384, 110), .98, .262, 0, 1.875, .3085), quad(text('LAST PAID', '#2a1a1c', '#e9b95c', 160, 48), .32, .096, -.06, 1.663, .3035)])); g.userData = { teeth, pay }; return g;
}
