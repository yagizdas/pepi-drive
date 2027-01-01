// What works in the yard of a depot and belongs to it: the platform with the goods for sale, the round plate, the belt to the hatch, the rubber strips, the scanner hoop.
import * as T from 'three'; import { kit, group, damp, PI } from '../../lib.js';
import { C, worn, hazard, quad, text, sheetMesh, BELT, PLATE, SHELF_Y, BACK } from '../robots.js';
const hb = -PI / 2;
export function draw(g, { n, seed }) {
  const k = kit(), L = kit(), sg = [], X = BACK, hz = BELT.z;
  k.box(3.1, .1, 5.4, C.wood2, 5.1, SHELF_Y - .05, -3.85); for (let i = 0; i < 8; i++) k.box(3.2, .03, .5, i % 2 ? C.wood : '#9a7446', 5.1, SHELF_Y - .015, -6.2 + i * .67); for (const x of [3.8, 5.1, 6.4]) k.box(.14, .24, 5.2, '#6d5230', x, .14, -3.85);
  k.cyl(.75, .9, .3, C.dark, PLATE[0], .2, PLATE[2], 0, 0, 0, 24).box(.5, .22, BELT.x1 - BELT.x0 + .2, C.teal, (BELT.x0 + BELT.x1) / 2, .3, BELT.z, 0, PI / 2).box(.08, .16, BELT.x1 - BELT.x0, hazard(), (BELT.x0 + BELT.x1) / 2, .5, BELT.z - .56, 0, PI / 2).box(.08, .16, BELT.x1 - BELT.x0, hazard(), (BELT.x0 + BELT.x1) / 2, .5, BELT.z + .56, 0, PI / 2);
  for (let i = 0; i < 4; i++) k.box(.1, .3, 1, C.dark, BELT.x0 + .3 + i * 1.4, .15, BELT.z);
  const st = k.mesh('matte'); st.castShadow = true; g.add(st); L.box(.06, .1, 1.7, C.glow, X - .08, 2.25, hz); g.add(L.mesh('glow', false));
  sg.push(quad(text('DELIVERED', C.dark, C.yellow, 256, 64), 1.9, .42, X - .09, 2.5, hz, 0, hb), quad(text('CARGO FOR SALE', C.wood2, C.cream, 256, 64), 1.5, .3, 3.47, .16, -3.85, 0, hb), quad(text('DELIVERIES', C.dark, C.yellow, 256, 96), .7, .25, PLATE[0] - .9, .17, PLATE[2], -.2, hb)); g.add(sheetMesh(sg));
  const hk = kit().box(.16, 3.7, .3, worn(C.blue, .4, 3), -2.15, 1.85, 0).box(.16, 3.7, .3, worn(C.blue, .4, 3), 2.15, 1.85, 0).box(4.46, .24, .34, worn(C.blue, .3, 9), 0, 3.75, 0).box(.4, .16, .5, C.dark, -2.15, .13, 0).box(.4, .16, .5, C.dark, 2.15, .13, 0).box(.9, .2, .36, hazard(), 0, 3.95, 0).mesh('enamel'), beam = kit().box(.04, 3.2, .05, '#7ff0d0', -2.05, 1.9, 0).box(.04, 3.2, .05, '#7ff0d0', 2.05, 1.9, 0).box(4, .04, .05, '#7ff0d0', 0, 3.6, 0).mesh('glow', false), sheetL = new T.Mesh(new T.PlaneGeometry(4.1, 3.4), new T.MeshBasicMaterial({ color: '#58e0bd', transparent: true, opacity: .13, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending })); sheetL.position.y = 1.85; sheetL.userData.ghost = true; const hoop = group(hk, beam, sheetL); g.add(hoop);
  const bk = kit(); for (let i = 0; i < 16; i++) bk.box(.27, .03, 1, i % 2 ? '#3a3633' : '#46413c', BELT.x0 + (i + .5) * .3, BELT.y - .03, BELT.z); const belt = bk.mesh('rubber'); g.add(belt); const strips = Array.from({ length: 7 }, (_, i) => { const s = kit().box(.02, 1.8, .24, i % 2 ? '#4c4238' : '#5a4e41', 0, -.9, 0).mesh('rubber', false); s.position.set(X - .07, 1.98, hz - .78 + i * .26); g.add(s); return s; });
  const plate = kit().cyl(.72, .72, .05, C.steel, 0, 0, 0, 0, 0, 0, 24).torus(.7, .03, C.yellow, 0, .02, 0, PI / 2, 0, 0, 26).mesh('metal'); plate.position.set(PLATE[0], PLATE[1] - .03, PLATE[2]); g.add(plate);
  return { hoop, beam, sheetL, belt, strips, plate };
}
// every frame. u: what draw() gave back, s: state of the depot (belt: 0 stands, 1 runs, 2 runs and something is going through the strips)
export function run(u, s, dt, time) {
  if (s.belt) { u.belt.position.x = (u.belt.position.x + dt * .9) % .6; } const pushed = s.belt === 2; u.strips.forEach((q, i) => { q.rotation.z = damp(q.rotation.z, pushed ? .95 + Math.sin(i * 2 + time * 9) * .12 : Math.sin(time * 1.3 + i) * .04, 9, dt); });
}
