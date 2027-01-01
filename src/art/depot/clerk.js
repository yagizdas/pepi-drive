// What draws CLAUSE, the clerk of a depot (modelled in tools/forge/make/site_depotmach.py). How it moves: mods/cargo.js (bot_clause)
import * as T from 'three'; import { group, PI } from '../../lib.js'; import { still } from './belt.js';
import { C, cell, quad, text, pic, sheetMesh, gauge, drums, BANK, sheet } from '../robots.js';
const at = (o, x, y, z, rx = 0, ry = 0, rz = 0) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; }, only = n => still([['depotmach/' + n]]);
/* ---------- CLAUSE, the clerk. A filing cabinet that grew a tannoy and a rubber stamp. The horn points at whatever it is judging. ---------- */
export function clause() {
  const body = only('clause'), bank = drums(BANK.c, -.16, .73, .344), signs = sheetMesh([quad(text('CLAUSE\nPAYS HERE', C.cream, C.red, 256, 96), .44, .165, -.14, 1.095, .2705, -.4636), quad(pic('no'), .144, .14, .285, .550, .3445), quad(text('NO REFUNDS', C.yellow, C.black, 128, 96), .2, .15, .285, .297, .3445)]);
  const g = at(gauge(.11), .29, .82, .352), tongue = new T.Mesh(quad(cell('paper', 64, 256, (x, w, h) => { x.fillStyle = '#efe8d2'; x.fillRect(0, 0, w, h); x.fillStyle = '#6b625599'; for (let i = 0; i < 20; i++) x.fillRect(8, 10 + i * 12, 14 + (i * 7) % 30, 3); }), .34, 1, 0, -.5, 0), sheet().mat); tongue.position.set(-.16, .93, .366); tongue.scale.y = .1; tongue.rotation.x = -.12;
  // gooseneck
  const neck = []; let parent = new T.Group(); at(parent, -.24, 1.24, -.12); const root = parent; for (let i = 0; i < 6; i++) { const s = group(only('ring')); s.position.y = i ? .16 : 0; parent.add(s); neck.push(s); parent = s; }
  const horn = group(only('horn')); horn.position.y = .2; parent.add(horn);
  // the stamp swings out over the plate on a long arm. One can read from below what it says
  const arm = group(only('arm')), face = sheetMesh([quad(text('PAID', '#a5281e', '#5a1510', 128, 96), .33, .25, 0, -.2185, 0, PI / 2)]), stamp = group(only('stamp'), face); face.castShadow = false; stamp.position.set(0, -.2, 1.8); arm.add(stamp); arm.position.set(.68, 2.3, 0);
  return Object.assign(group(body, bank, signs, g, tongue, root, arm), { userData: { neck, horn, arm, stamp, tongue, gauges: [g] } });
}
