// Lava and the dry sea. How this works: index.js. The pieces: tools/forge/make/site_wildsea.py
import * as T from 'three';
import { clad, AS } from '../cladding.js';
const P = 'wildsea/', V = (...p) => new T.Vector3(...p);
// the ship and the whale are longer than one piece may be: [part, x, y, z, how much larger than it was baked]
const SHIP = [['ship_a', 0, 2, -8], ['ship_b', 0, 2, 0], ['ship_c', 0, 2.5, 8], ['ship_h', 0, 4, -7], ['ship_fa', 0, 2, -8], ['ship_fb', 0, 2, 0], ['ship_fc', 0, 2.5, 8], ['ship_m', -1.6, 6, 3]], SHIPLO = [['ship_lo', 0, 0, 0, 2.5]];
const WHALE = [['whale_t', 0, 0, -6], ['whale_m', 0, 1, 1.5], ['whale_s', 0, .5, 9]], WHALELO = [['whale_lo', 0, 0, 2, 2]];
// Boards that run along the ship: a curved plank has no straight middle for the grain to go round, so it is laid flat on it here
const along = g => { const p = g.attributes.position.array, n = g.attributes.normal.array, s = g.attributes.aS.array; for (let i = 0; i < p.length; i += 9) { if (Math.floor(s[i + 2]) !== AS.wood) continue; const [x, y, z] = [0, 1, 2].map(j => Math.abs(n[i + j] + n[i + 3 + j] + n[i + 6 + j])); for (let j = i; j < i + 9; j += 3) { s[j] = (y > x && y > z ? p[j] : p[j + 1]) * 1.1; s[j + 1] = (z > x && z > y ? p[j] : p[j + 2]) * .8; } } return g; };
// The furrows of a brain coral are the year rings of a log, far out from its heart: one ring for every .108 of a field that winds over the dome. They fade by themselves from afar
const furrows = g => { const p = g.attributes.position.array, s = g.attributes.aS.array; for (let i = 0; i < p.length; i += 3) { const x = p[i], y = p[i + 1], z = p[i + 2]; s[i] = 4.6 + .33 * (5 * (x + .5 * Math.sin(z * 4.2 + y * 3)) + 4 * y + 2.6 * Math.sin(z * 3.6 - x * 3.1 + 1) * Math.sin(x * 2.2 + y * 2.5)); s[i + 1] = z * .8; s[i + 2] = AS.ring; } return g; };
export default (S, t) => {
  const draw = (l, wear) => k => { const c = k.plain ? clad() : k; for (const [n, x = 0, y = 0, z = 0, s = 1] of l) { const fix = /^ship_[abch]$/.test(n) ? along : n === 'braincoral' ? furrows : null, q = fix ? clad() : c; t.mould(q, P + n, { x, y, z, s, wear }); if (fix) c.raw(fix(q.geo())); } if (c !== k) k.raw(c.geo()); };
  // kind, drawn from, from afar. `mat`: what the bare ones of before are drawn with now
  const put = (name, kind, l, lo, mat, wear) => { S[name] = [kind, draw(l, wear), ...(mat ? [mat] : [])]; if (lo) S[name].lo = draw(lo, wear); }, one = (name, kind, mat, wear, lo = true) => put(name, kind, [[name]], lo && [[name + '_lo']], mat, wear);
  one('basalt', 'solid'); one('clinkers', 'small'); one('vent', 'solid'); one('blackrock', 'solid'); one('palerock', 'solid');
  put('ship', 'bare', SHIP, SHIPLO, 'solid', { iron: .55, wood: .1 }); put('whale', 'bare', WHALE, WHALELO, 'solid'); one('anchor', 'bare', 'solid', .5);
  one('coral', 'bare', 'small'); one('braincoral', 'bare', 'solid'); one('shell', 'bare', 'small', 0, false);
  // kelp that dried where it stood, and some that lies on the sand
  S.kelp = ['card', null, () => { const q = t.cards(); [[0, .05, .02, 1, .95, .9, .3], [.12, -.1, .25, 1, .7, .85, 1.5], [-.2, .12, -.3, .9, .75, .8, 2.5], [.1, .2, .9, .12, .85, .9, 1.57]].forEach(([x, z, lx, up, h, w, a], i) => q.leaf(V(x, -.06 + (i > 2 ? .1 : 0), z), V(lx, up, .1).normalize(), h, w, 'kelp', ['#6b4f2e', '#86683c', '#574026', '#93764a'][i], V(0, -2.5, 0), a)); return q.done(); }];
};
const post = (x, z, r, h) => [{ cyl: [r, h], x, y: h / 2 - .2, z }], block = (w, h, d, x, y, z, ry = 0) => [{ box: [w, h, d], x, y, z, ry }];
// Every rib that stands is a post; where three are missing on each side a car fits through, under the spine
const RIBS = [[-1.9, 1.35], [-1.06, 1.72], [2.3, 2.16], [3.14, 2.02], [3.98, 1.78], [4.82, 1.42]].flatMap(([z, w]) => [-1, 1].map(s => post(s * w, z - .36, .14, 2.1)));
export const hit = {
  basalt: { solid: [[{ cyl: [1.25, 1.7], y: .45 }], [{ cyl: [.72, 3.4], x: .1, y: 1.5, z: -.05 }]] },
  vent: { solid: [[{ cyl: [1.35, .9], y: .1 }], [{ cyl: [.78, 1.5], y: .6 }]] },
  blackrock: { solid: [[{ cyl: [.86, 1.9], x: -.12, y: .3 }], [{ box: [.5, 1.2, 1.2], x: .88, y: .1, z: .2, ry: .42 }]] },
  palerock: { solid: [[{ box: [2.3, 1.5, 1.8], y: 0 }]] },
  // along the hull, not into it: amidships, towards the bow, towards the stern; then the wheelhouse and the mast
  ship: { solid: [block(6, 4, 11, -.38, 1.1, -.5), block(4.7, 4.6, 3.4, -.5, 1.3, 6.6), block(2.6, 5, 2.6, -.6, 1.6, 9.5), block(5, 4.4, 3, -.45, 1.2, -7.4), block(3.9, 4.4, 1.8, -.6, 1.4, -9.8), block(2.9, 3, 4.1, -.75, 4, -6.5), [{ cyl: [.28, 2], x: -.95, y: 3.6, z: 3.95 }]] },
  // skull, snout, the two jaws, the tail as it comes down, the spine, the ribs
  whale: { solid: [block(2.2, 1.7, 1.5, 0, .75, 6.85), block(1.05, 1.1, 3.5, 0, .45, 9.3), block(.34, .7, 1.8, 1.58, .05, 7.4, .37), block(.34, .6, 3.2, 1.28, 0, 9.7, -.41), block(.34, .7, 1.8, -1.9, .05, 7.5, -.37), block(.34, .6, 3.2, -1.72, 0, 9.8, .41), block(.4, .6, 2.9, 0, .1, -6.5), block(.5, 1, 1.5, 0, .95, -4.2), block(.5, .9, 1.6, 0, 1.75, -2.65), block(.5, .55, 7.4, 0, 2.58, 1.85), block(.5, .8, .8, 0, 1.6, 5.9), ...RIBS] },
  // crown and shank, the arm that stands up, the stock
  anchor: { solid: [block(.3, .9, 1.3, 0, .2, -.35), block(.3, .6, 1.4, 0, .85, .95), [{ cyl: [.22, 1.1], x: -1, y: .45, z: -.45 }], [{ cyl: [.12, 1.9], x: .1, y: 1, z: 1.3 }], [{ cyl: [.2, .6], x: 1, y: .1, z: -.2 }]] },
  braincoral: { solid: [[{ cyl: [.84, 1.5], y: .12 }]] },
  coral: { soft: { r: .45, h: .6, drag: 120, snd: 'snap', puff: '#efdcc8' } },
  kelp: { soft: { r: .4, h: .8, drag: 30, snd: 'swing' } },
};
