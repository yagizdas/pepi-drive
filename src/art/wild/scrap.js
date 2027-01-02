// Scrap land. How this works: index.js. The pieces come from Blender, tools/forge/make/site_wildscrap.py; the dead cars (art/hulks.js) are not in here
import { clad } from '../cladding.js';
const SET = 'wildscrap/';
export default (S, t) => {
  // rust: more of it near the ground and in patches, so that no two sides are alike
  const eaten = (paint, iron = .6, seed = 0) => { const w = k => (p, n) => k + t.v3(p.x * 1.3 + seed * 7, p.y * 1.7, p.z * 1.2, 4) * .24 + Math.max(0, .35 - p.y) * .35 + Math.max(0, n.y) * .05; return { paint: w(paint), iron: w(iron) }; };
  const put = (k, name, wear, o) => t.mould(k, SET + name, { wear, ...o });
  // carstack, drums, tyres and sheets count as 'bare' for the land (where they may stand, how deep: world.js) but have the skin of 'solid', which wants a kit that knows what things are made of
  const made = f => k => { const c = clad(); f(c); k.raw(c.geo()); }, plain = f => () => { const c = clad(); f(c); return c.geo(); };
  const bare = (name, f, lo, bits) => { S[name] = ['bare', made(f), 'solid']; S[name].lo = plain(lo); if (bits) S[name].bits = bits.map(plain); };
  const solid = (name, f, lo, group = 'solid') => { S[name] = [group, f]; S[name].lo = lo; };

  solid('heap', k => put(k, 'heap', eaten(.50, .62)), k => put(k, 'heap_lo', { paint: .55, iron: .8 }));
  solid('bale', k => put(k, 'bale', eaten(.44, .40, 2)), k => put(k, 'bale_lo', { paint: .5 }));
  bare('carstack', k => put(k, 'carstack', eaten(.44, .45, 1)), k => put(k, 'carstack_lo', { paint: .5 }));
  const DRUM = [.50, .50, .48, .60].map((w, i) => k => put(k, 'drum' + i, eaten(w, .6, i))); bare('drums', k => DRUM.forEach(f => f(k)), k => put(k, 'drums_lo', { paint: .55 }), DRUM);
  bare('tyres', k => { for (let i = 0; i < 6; i++) put(k, 'tyre' + i); put(k, 'tyres_foot'); }, k => put(k, 'tyres_lo'), [0, 1, 2, 3, 4, 5].map(i => k => put(k, 'tyrebit' + i)));
  bare('sheets', k => put(k, 'sheets', eaten(.44, .40, 3)), k => put(k, 'sheets_lo', { paint: .5, iron: .5 }));
  solid('coil', k => put(k, 'coil', { iron: .85 }), k => put(k, 'coil_lo', { iron: .9 }), 'small');
  // the crane: four lengths of mast, the turning part on top with the jib in two pieces, cab and magnet
  const crane = far => k => { const e = far ? '_lo' : '', w = far ? { paint: .5, iron: .7 } : eaten(.42, .6, 5); if (far) for (const y of [0, 8.2]) put(k, 'mast_lo', w, { y, s: [1, 2, 1] }); else { for (let i = 0; i < 4; i++) put(k, 'mast', w, { y: i * 4.1, ry: i % 2 * Math.PI }); put(k, 'feet', w); put(k, 'cab', w, { y: 16 }); }
    put(k, 'head' + e, w, { y: 16 }); put(k, 'jib' + e, w, { y: 17, z: .9 }); put(k, 'tip' + e, w, { y: 17, z: .9 + 12.4 * 8 / 12 }); put(k, 'hook' + e, w, { y: 17.38, z: 8.9 }); };
  solid('crane', crane(false), crane(true));
};
export const hit = {
  heap: { solid: [[{ cyl: [2.0, .9], y: .1 }, { cyl: [1.3, 1.5], y: .55 }]] },
  bale: { solid: [[{ box: [1.34, 1.44, 1.28], y: .48 }]] },
  carstack: { solid: [[{ box: [1.84, 2.62, 4.3], y: 1.28 }]] },
  crane: { solid: [[{ box: [2.2, 17, 2.2], y: 8 }, { box: [2.84, 1.24, 2.84], y: -.38 }]] },
  // drums and tyres stand there by their own weight: each flies off by itself
  drums: { gives: { k: 'box', F: 9e4, kg: 62, snd: 'clang' }, solid: [[{ cyl: [.56, 1.1], y: .32, x: .30, z: -.18 }, { box: [.56, .6, .88], y: .22, x: -.66, z: 0 }]] },
  tyres: { gives: { k: 'box', F: 7e4, kg: 56, snd: 'thud' }, solid: [[{ cyl: [.39, 1.1], y: .36 }, { box: [.34, .66, .62], y: .30, x: .60, z: .09 }]] },
};
