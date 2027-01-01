// The scrap box of depots and garages (kind 'sellbox' in mods/cargo.js runs it: userData A and B are its rollers). Modelled in tools/forge/make/site_depotmach2.py
import { group, PI } from '../../lib.js'; import { still } from './belt.js';
import { C, text, quad, sheetMesh, drums, BANK } from '../robots.js';
// what the depots and the garage have: a funnel with two toothed rollers in it, and a counter
export function box() {
  const S = 'depotmach2/', g = group(still([[S + 'scrap']]), sheetMesh([quad(text('SCRAP ONLY\nTHROW IT IN, GET PAID', C.cream, '#7d3a24', 384, 128), 1.32, .39, 0, 1.995, -.742), quad(text('MIND YOUR\nFINGERS', C.yellow, C.black, 256, 128), .25, .125, -.19, .37, .451)]), drums(BANK.c, 0, 1.68, -.742));
  const [A, B] = [-1, 1].map(s => { const r = group(still([[S + 'teeth', 0, 0, 0, { ry: s > 0 ? PI : 0 }]])), h = group(r); r.rotation.set(0, PI / 2, 0); h.position.set(0, .66, s * .15); g.add(h); return r; });      // the second one lies the other way round, so that its teeth go between those of the first
  g.userData = { A, B }; return g;
}
