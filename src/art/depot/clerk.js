// What draws CLAUSE, the clerk of a depot. How it moves: mods/cargo.js (bot_clause)
import * as T from 'three'; import { kit, group, PI, TAU } from '../../lib.js';
import { C, worn, cell, quad, text, pic, sheetMesh, gauge, drums, BANK, sheet } from '../robots.js';
const at = (o, x, y, z, rx = 0, ry = 0, rz = 0) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; }, till = (k, x, y, z) => { k.box(.46, .18, .06, C.dark, x, y, z - .02); return drums(BANK.c, x, y, z + .016); };
/* ---------- CLAUSE, the clerk. A filing cabinet that grew a tannoy and a rubber stamp. The horn points at whatever it is judging. ---------- */
export function clause() {
  const k = kit(), c = worn(C.teal, .5, 1.3); k.box(1, .12, .72, C.dark, 0, .06, 0).slab([[-.3, .12], [.3, .12], [.3, .98], [.2, 1.22], [-.3, 1.3]], .88, c, 0, 0, 0, .035);
  for (let i = 0; i < 2; i++) k.box(.5, .05, .02, C.dark, -.12, .24 + i * .0, .335); k.box(.42, .34, .05, C.dark, -.16, .42, .33).box(.5, .04, .24, C.steel, -.16, .27, .43).box(.04, .12, .24, C.steel, -.4, .32, .43).box(.04, .12, .24, C.steel, .08, .32, .43);   // payout tray
  k.box(.44, .07, .05, C.black, -.16, .93, .335).cyl(.13, .13, .5, '#e9e0c8', -.12, 1.4, -.05, 0, 0, PI / 2, 18).box(.04, .22, .2, C.steel, -.4, 1.36, -.05).box(.04, .22, .2, C.steel, .16, 1.36, -.05);
  const bank = till(k, -.16, .73, .352), body = k.mesh('enamel'), signs = sheetMesh([quad(text('CLAUSE\nPAYS HERE', C.cream, C.red, 256, 96), .4, .15, -.16, 1.06, .318, -.36), quad(pic('no'), .15, .15, .29, .55, .337), quad(text('NO REFUNDS', C.yellow, C.black, 128, 96), .2, .15, .29, .33, .337)]);
  const g = at(gauge(.11), .29, .82, .352), tongue = new T.Mesh(quad(cell('paper', 64, 256, (x, w, h) => { x.fillStyle = '#efe8d2'; x.fillRect(0, 0, w, h); x.fillStyle = '#6b625599'; for (let i = 0; i < 20; i++) x.fillRect(8, 10 + i * 12, 14 + (i * 7) % 30, 3); }), .34, 1, 0, -.5, 0), sheet().mat); tongue.position.set(-.16, .94, .372); tongue.scale.y = .1; tongue.rotation.x = -.12;
  // gooseneck
  const neck = []; let parent = new T.Group(); at(parent, -.24, 1.24, -.12); const root = parent; for (let i = 0; i < 6; i++) { const s = group(kit().cyl(.052, .06, .17, i % 2 ? C.steel : C.dark, 0, .085, 0, 0, 0, 0, 12).mesh('metal')); s.position.y = i ? .16 : 0; parent.add(s); neck.push(s); parent = s; }
  const horn = group(kit().lathe([[.05, 0], [.07, .1], [.09, .2], [.15, .34], [.27, .46], [.36, .5], [.34, .47], [.13, .3], [.03, .24]], worn(C.red, .35, 9), 0, 0, 0, PI / 2, 0, 0, 22).cyl(.11, .13, .2, C.dark, 0, 0, -.06, PI / 2, 0, 0, 14).box(.06, .16, .3, C.dark, 0, -.1, .06).mesh('enamel')); horn.position.y = .2; parent.add(horn);
  // the stamp swings out over the plate on a long arm
  const post = kit().cyl(.075, .1, 2.2, worn(C.yellow, .5, 2.4), 0, 1.1, 0, 0, 0, 0, 14).cyl(.13, .13, .16, C.dark, 0, 2.18, 0).mesh('enamel'), arm = group(kit().box(.13, .16, 1.9, worn(C.yellow, .4, 9), 0, 0, .9).cyl(.12, .12, .34, C.dark, 0, 0, 1.8).box(.2, .24, .36, C.dark, 0, 0, -.2).mesh('enamel')), stamp = group(kit().cyl(.035, .035, 1.5, C.steel, 0, .7, 0).cyl(.11, .06, .16, C.wood2, 0, -.02, 0, 0, 0, 0, 14).box(.36, .1, .28, C.wood, 0, -.12, 0).box(.34, .05, .26, C.red, 0, -.185, 0).mesh('matte')); stamp.position.set(0, -.2, 1.8); arm.add(stamp); arm.position.y = 2.3; const tower = group(post, arm); tower.position.set(.68, 0, 0);
  return Object.assign(group(body, bank, signs, g, tongue, root, tower), { userData: { neck, horn, arm, stamp, tongue, gauges: [g] } });
}
