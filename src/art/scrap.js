// The grinder by the road, the box in the depots that takes what comes out of it, and the cube itself (mods/scrap.js)
import * as T from 'three';
import { kit, group as grouped, hash, PI, TAU } from '../lib.js';
import { C, worn, hazard, text, quad, sheetMesh, zone, counter, drums, BANK } from './robots.js';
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
const roller = (r, L, n, m, c) => { const k = kit(), g = group(); k.cyl(r * .72, r * .72, L, c, 0, 0, 0, PI / 2, 0, 0, 14); for (let i = 0; i < n; i++) { const z = -L / 2 + L * (i + .5) / n; k.cyl(r * .84, r * .84, L / n * .52, worn('#6b665e', .9, 9), 0, 0, z, PI / 2, 0, 0, 14); for (let j = 0; j < m; j++) { const a = j / m * TAU + i * .55; k.box(r * .34, r * .3, L / n * .5, '#8b877e', Math.cos(a) * r * .9, Math.sin(a) * r * .9, z, 0, 0, a + .5); } } g.add(k.mesh('metal')); return g; };
// what the depots and the garage have: a funnel with two toothed rollers in it, and a counter
export function box() {
  const k = kit(), g = group(), c = worn('#6f6a3e', .8, 2.2), d = worn('#4b4a46', .8, 2); k.box(1.4, .14, 1, C.dark, 0, .07, 0).box(1.2, .46, .86, d, 0, .37, 0); for (const s of [-1, 1]) { k.box(1.44, .05, .56, c, 0, .84, s * .5, s * -.82).box(.05, .52, 1.14, c, s * .72, .83, 0, 0, 0, s * -.22).box(1.62, .07, .07, hazard(), 0, 1.06, s * .69).box(.07, .07, 1.4, hazard(), s * .79, 1.08, 0); for (const z of [-1, 1]) k.box(.08, .62, .08, d, s * .62, .4, z * .44); }
  k.box(.34, .4, .5, c, .82, .42, 0).cyl(.17, .17, .1, d, 1.02, .46, 0, 0, 0, PI / 2, 16); for (const s of [-1, 1]) k.box(.07, 2.1, .07, C.steel, s * .64, 1.05, -.76); k.box(1.5, .74, .05, C.dark, 0, 1.86, -.76); k.tube([[.82, .62, -.1], [.86, 1, -.5], [.66, 1.5, -.72]], .018, C.black, 16, 6);
  const A = roller(.16, 1.02, 6, 4, C.dark), B = roller(.16, 1.02, 6, 4, C.dark); for (const [r, z] of [[A, -.15], [B, .15]]) { r.rotation.set(0, PI / 2, 0); const h = group(r); h.position.set(0, .66, z); g.add(h); r.userData.turn = 1; }
  const n = drums(BANK.c, 0, 1.68, -.728); g.add(k.mesh('enamel'), sheetMesh([quad(text('SCRAP ONLY\nTHROW IT IN, GET PAID', C.cream, '#7d3a24', 384, 128), 1.36, .4, 0, 1.98, -.73)]), n); g.userData = { A, B }; return g;
}
/* The big one. Origin on the ground in the middle of the trough, +z is where the ramp comes up. TROUGH: what is inside */
export const TROUGH = { w: 1.75, d: 3.3, edge: 1.5, floor: .55, out: [2.6, .95, -.9], lever: [2.55, 0, 4.3] };
export function crusher() {
  const k = kit(), m = kit(), g = group(), { w, d, edge, lever: [lx, , lz] } = TROUGH, c = worn('#a5772c', .9, 3.4), dk = worn('#4a4844', .9, 3), rust = worn('#74482c', .9, 3);
  for (const s of [-1, 1]) { k.box(.14, 2.5, d * 2 + .3, c, s * (w + .1), 1.25, 0).box(.24, .12, d * 2 + .4, hazard(), s * (w + .1), 2.55, 0); for (let i = 0; i < 6; i++) k.box(.16, 2.44, .12, dk, s * (w + .23), 1.22, -d + .15 + i * (d * 2 - .3) / 5); k.box(1.42, .08, d * 2, dk, s * (w - .62), .93, 0, 0, 0, s * .42); for (let i = 0; i < 4; i++) k.box(1.3, .03, .1, '#8b877e', s * (w - .62), .985, -2.4 + i * 1.6, 0, 0, s * .42); }
  k.box(w * 2 + .3, edge - .06, .14, c, 0, (edge - .06) / 2, d + .02).box(w * 2 + .3, 2.8, .14, c, 0, 1.4, -d - .02).box(w * 2 + .5, .12, .24, hazard(), 0, 2.85, -d - .02);
  // the drive at the back: a gearbox, a motor, a flywheel with a belt
  k.box(2.6, 1.3, .7, dk, 0, .65, -d - .5).cyl(.42, .42, 1.1, rust, -.9, 1.72, -d - .55, 0, 0, PI / 2, 18); for (let i = 0; i < 7; i++) k.cyl(.46, .46, .03, dk, -1.3 + i * .13, 1.72, -d - .55, 0, 0, PI / 2, 18); k.box(.5, .34, .5, rust, .6, 1.47, -d - .5).cyl(.07, .09, 2.4, dk, 1.05, 2.4, -d - .6).cyl(.1, .07, .16, rust, 1.05, 3.66, -d - .6);
  const wheel = kit(); wheel.lathe([[.62, -.07], [.78, -.07], [.78, .07], [.62, .07], [.62, -.07]], rust, 0, 0, 0, PI / 2, 0, 0, 28).cyl(.12, .12, .2, dk, 0, 0, 0, PI / 2, 0, 0, 12); for (let i = 0; i < 5; i++) wheel.box(.09, .6, .06, rust, Math.sin(i / 5 * TAU) * .36, Math.cos(i / 5 * TAU) * .36, 0, 0, 0, -i / 5 * TAU); const fly = hub(wheel.mesh('metal'), .55, 1.0, -d - .98); m.box(.02, .75, .1, '#26221f', -.2, 1.42, -d - .98, 0, 0, -1.05);
  // where it comes out: a door in the right side and a slide
  k.box(.9, .06, 1.1, dk, w + .72, .62, -.9, 0, 0, -.5); for (const s of [-1, 1]) k.box(1, .3, .05, c, w + .7, .76, -.9 + s * .55, 0, 0, -.5); k.box(.3, .8, 1.2, '#1c1a18', w + .1, 1.12, -.9).box(.12, .1, 1.3, hazard(), w + .24, 1.56, -.9); for (let i = 0; i < 6; i++) k.box(.02, .62, .16, '#2b2724', w + .28, 1.2, -1.36 + i * .185, 0, 0, .06);
  // the post with the lever, its lamp, and how much is in the machine
  k.box(.3, .06, .3, C.dark, lx, .03, lz).box(.12, 1.1, .12, rust, lx, .55, lz).box(.44, .56, .26, c, lx, 1.28, lz).box(.4, .13, .03, C.black, lx, 1.42, lz + .13).box(.16, .16, .03, C.black, lx + .1, 1.17, lz + .13); const pot = counter(3, .09), show = drums(pot, lx, 1.42, lz + .148);
  const lever = zone(group(m2(q => q.cyl(.02, .024, .34, '#b9b5aa', 0, .17, 0, 0, 0, 0, 10).ball(.05, '#b8322a', 0, .36, 0))), 'lever'), hit = zone(new T.Mesh(new T.BoxGeometry(.6, .9, .5), new T.MeshBasicMaterial({ visible: false })), 'lever'); lever.position.set(lx + .27, 1.22, lz); hit.position.set(lx, 1.32, lz);
  const lamp = hub(kit().ball(.07, '#ff5a3c', 0, 0, 0).mesh('glow', false), lx, 1.64, lz); k.cyl(.075, .085, .05, C.dark, lx, 1.585, lz);
  const A = roller(.42, d * 2 - .2, 13, 5, C.dark), B = roller(.42, d * 2 - .2, 13, 5, C.dark); A.position.set(-.44, .46, 0); B.position.set(.44, .46, 0);
  g.add(k.mesh('enamel'), m.mesh('matte'), fly, A, B, lever, hit, lamp, show, sheetMesh([quad(text('GRINDER\nKEEP OUT WHEN IT RUNS', '#d9a63a', C.black, 384, 128), 1.5, .5, 0, 2.2, -d + .07), quad(text('PULL', C.cream, C.dark, 128, 64), .16, .08, lx - .1, 1.17, lz + .135)])); g.userData = { A, B, fly, lever, lamp, pot }; return g;
}
const m2 = f => { const q = kit(); f(q); return q.mesh('metal'); };
// The casino takes parts as well: a brass mouth in the wall, a red hood over it, and a cup where the money lands
export function mouth() {
  const k = kit(), b = kit(), g = group(), red = worn('#6f2a26', .5, 3), gold = '#b58a43'; k.box(1.3, 2.1, .62, red, 0, 1.05, 0).box(1.42, .12, .74, '#2a1a1c', 0, .06, 0).box(1.42, .1, .74, '#2a1a1c', 0, 2.12, 0); for (const s of [-1, 1]) b.box(.05, 1.96, .05, gold, s * .63, 1.06, .31); b.box(1.24, .05, .05, gold, 0, 1.58, .31).box(1.24, .05, .05, gold, 0, .46, .31);
  b.lathe([[.4, -.02], [.48, 0], [.5, .06], [.44, .1], [.38, .06], [.36, -.02]], gold, 0, 1.06, .3, PI / 2, 0, 0, 36); k.cyl(.39, .39, .03, '#0c0909', 0, 1.06, .305, PI / 2, 0, 0, 32); k.box(.5, .16, .16, '#2a1a1c', 0, .33, .36).box(.44, .02, .13, gold, 0, .41, .36);
  const teeth = [0, 1, 2, 3, 4, 5].map(i => { const a = i / 6 * TAU, q = kit(); q.box(.2, .3, .02, '#8f6a34', 0, .2, 0); const t = q.mesh('metal'), h = group(t); h.position.set(0, 1.06, .33); h.rotation.z = a; t.position.y = 0; g.add(h); return t; }), pay = counter(2, .1), lamps = kit(); for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; lamps.ball(.022, i % 2 ? '#ffce73' : '#ff8a5c', Math.cos(a) * .56, 1.06 + Math.sin(a) * .56 * .96, .32, 1, 6); }
  g.add(k.mesh('enamel'), b.mesh('metal'), lamps.mesh('glow', false), drums(pay, .3, 1.7, .33), sheetMesh([quad(text('CASH FOR PARTS\nFAST MONEY, BAD PRICE', '#e9b95c', '#2a1a1c', 384, 110), 1.16, .33, 0, 1.87, .318), quad(text('LAST PAID', '#2a1a1c', '#e9b95c', 160, 48), .4, .11, -.16, 1.68, .318)])); g.userData = { teeth, pay }; return g;
}
