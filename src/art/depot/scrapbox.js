// The scrap box of depots and garages (kind 'sellbox' in mods/cargo.js runs it: userData A and B are its rollers)
import * as T from 'three'; import { kit, group as grouped, PI } from '../../lib.js';
import { C, worn, hazard, text, quad, sheetMesh, drums, BANK } from '../robots.js'; import { roller } from '../scrap.js';
const group = (...l) => l.length ? grouped(...l) : new T.Group();
// what the depots and the garage have: a funnel with two toothed rollers in it, and a counter
export function box() {
  const k = kit(), g = group(), c = worn('#6f6a3e', .8, 2.2), d = worn('#4b4a46', .8, 2); k.box(1.4, .14, 1, C.dark, 0, .07, 0).box(1.2, .46, .86, d, 0, .37, 0); for (const s of [-1, 1]) { k.box(1.44, .05, .56, c, 0, .84, s * .5, s * -.82).box(.05, .52, 1.14, c, s * .72, .83, 0, 0, 0, s * -.22).box(1.62, .07, .07, hazard(), 0, 1.06, s * .69).box(.07, .07, 1.4, hazard(), s * .79, 1.08, 0); for (const z of [-1, 1]) k.box(.08, .62, .08, d, s * .62, .4, z * .44); }
  k.box(.34, .4, .5, c, .82, .42, 0).cyl(.17, .17, .1, d, 1.02, .46, 0, 0, 0, PI / 2, 16); for (const s of [-1, 1]) k.box(.07, 2.1, .07, C.steel, s * .64, 1.05, -.76); k.box(1.5, .74, .05, C.dark, 0, 1.86, -.76); k.tube([[.82, .62, -.1], [.86, 1, -.5], [.66, 1.5, -.72]], .018, C.black, 16, 6);
  const A = roller(.16, 1.02, 6, 4, C.dark), B = roller(.16, 1.02, 6, 4, C.dark); for (const [r, z] of [[A, -.15], [B, .15]]) { r.rotation.set(0, PI / 2, 0); const h = group(r); h.position.set(0, .66, z); g.add(h); r.userData.turn = 1; }
  const n = drums(BANK.c, 0, 1.68, -.728); g.add(k.mesh('enamel'), sheetMesh([quad(text('SCRAP ONLY\nTHROW IT IN, GET PAID', C.cream, '#7d3a24', 384, 128), 1.36, .4, 0, 1.98, -.73)]), n); g.userData = { A, B }; return g;
}
