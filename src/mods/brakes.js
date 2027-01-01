// Brakes for one axle (BRAKES in cardata.js, models in art/brakes.js). Carry a pair to a wheel, hold E: they go in there, slot 'brake:<F|M|B>' on the car, whatever sat there falls out.
// Every brake gets hot: braking puts warmth in, driving blows it away. Too hot and it takes hold less and less (fade), which the driver smells and sees as smoke. One stop is nothing, a long steep road or a race is.
//   vehicles.js, carStep: G.brakes.pull(car, axle, w, dt) → how hard this wheel brakes against the ones it was built with;  w.hold = what is left once it locks;  G.brakes.warm(car, w, joules, dt)
//   w.hot (0 cold, 1 too hot) lives on the host and is not saved; state.hotBrakes tells everybody.
import * as T from 'three';
import { G, system, on, emit, get, is, mount, unmount, touch, act } from '../core.js';
import { drop } from '../player.js';
import { CARS, BRAKES, BRAKES0 } from '../cardata.js';
import { K } from '../carwreck.js';
import { clamp, damp, lerp, smooth } from '../lib.js';
import { brakeUnit } from '../art/brakes.js'; import { plan } from '../art/running.js';

const slotOf = ax => 'brake:' + ax, inAxle = e => !!e?.mount?.slot?.startsWith('brake:'), snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k), cars = new Set(), a = new T.Vector3(), m1 = new T.Matrix4(), m2 = new T.Matrix4();
function read(car) { const o = {}; for (const e of G.ents.values()) if (e.mount?.to === car.id && inAxle(e)) o[e.mount.slot.slice(6)] = e; return o; }
const fitted = (car, ax) => (car.rt.brakes ||= read(car))[ax] || null, stale = car => { if (car?.rt?.slots) { car.rt.brakes = null; car.rt.dirty = true; } };
on('mount', (e, to) => { if (inAxle(e)) stale(to); }); on('spawn', e => { if (e.def.parts) cars.add(e); if (inAxle(e)) stale(get(e.mount.to)); });
on('unmount', (e, to, slot) => { if (slot?.startsWith('brake:')) { stale(to); bare(e); } }); on('remove', e => { cars.delete(e); if (inAxle(e)) stale(get(e.mount.to)); });
// the ones a car was built with
const own = new Map(), stock = (body, ax) => { const k = body + ax; let o = own.get(k); if (!o) { const c = CARS[body]; own.set(k, o = BRAKES[c.brakes] || BRAKES0[plan(c)[ax]?.[1]] || BRAKES0.drum); } return o; };
const kitOf = (car, ax) => fitted(car, ax)?.def.variant || stock(car.state.body, ax);

/* ---------- in the hands ---------- */
const NAMES = { F: 'Fit at the front', B: 'Fit at the back', M: 'Fit in the middle' };
(G.handy ||= []).push((p, L, held, list) => {
  if (!held || !is(held, 'brakes')) return; const s = G.under.near(p, L); if (!s || CARS[s.car.state.body].trailer) return; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1); if (fitted(s.car, s.ax)?.kind === held.kind) return;
  list.push({ key: 'KeyE', icon: 'wrench', text: NAMES[s.ax] || 'Fit here', hold: 1.6, id: 'brakes', e: held, run: () => act(G.pockets.bag(p), 'brakes', { to: s.car.id, ax: s.ax }) });
});
on('ready', () => { G.bagActs.brakes = (p, k) => { const e = get(p.held), car = Number.isInteger(k?.to) && get(k.to); if (!e || !is(e, 'brakes') || p.dead || p.seat || !car?.rt?.slots || car.p.distanceTo(p.eye) > 8 || (car.rt.vs || 0) > 1.5 || CARS[car.state.body].trailer || !CARS[car.state.body].axles.some(([n]) => n === k.ax)) return; put(car, k.ax, e, p); }; });
function put(car, ax, e, p) {
  const C = CARS[car.state.body], old = fitted(car, ax), z = C.axles.find(([n]) => n === ax)[1]; if (p) drop(p); if (old) { unmount(old, [0, 0, 0]); K.limbo?.(old, car); touch(old); }
  mount(e, car, slotOf(ax), [0, C.wheelR, z], [0, 0, 0, 1]); for (const n in car.rt.wheels) if (n[5] === ax) car.rt.wheels[n].hot = 0; K.wake?.(car); if (p) { snd('ratchet', p.eye, .7, .8); snd('part_on', p.eye, .8, .9); emit('noise', p.eye, .25, p); }
}

/* ---------- on the road ---------- */
const FULL = 772;                                                      // joules for every kilo of car in one stop from 100 km/h: twice that
G.brakes = {
  fitted, put, kitOf,
  pull(car, ax, w, dt) { const k = kitOf(car, ax), h = w.hot || 0; w.hold = k.hold; w.press = k.lag ? damp(w.press || 0, car.rt.brk, 1 / k.lag, dt) : car.rt.brk; const c = k.cold ? smooth(.02, .16, h) : 1; w.bite = 1 + ((k.bite || 1) * lerp(.72, 1, c) - 1) * w.press; return k.force * (1 - k.fade * smooth(.75, 1.3, h)) * (k.cold ? lerp(k.cold, 1, c) : 1); },
  warm(car, ax, w, J, dt) { const k = kitOf(car, ax); w.hot = Math.min(1.6, (w.hot || 0) + J / (FULL * (car.rt.M || 1000) * k.room)) * (1 - dt * (.018 + car.rt.vs * .0022) * (k.air || 1)); },
};
let t = 0;
system({ name: 'brakes', order: 39.55, fixed(dt) {
  if (!G.host || (t += dt) < .25) return; t = 0;
  for (const c of cars) { if (c.gone) { cars.delete(c); continue; } if (!c.rt?.slots || c.mount) continue; let top = 0; for (const n in c.rt.wheels) top = Math.max(top, c.rt.wheels[n].hot || 0); const was = !!c.state.hotBrakes, now = top > (was ? .7 : .95); if (was !== now) { if (now) c.state.hotBrakes = 1; else delete c.state.hotBrakes; touch(c); } }
} });

/* ---------- what is seen: the pair stands where the old one was (art/running.js leaves that out), smoke when it is too hot ---------- */
function bare(e) { if (!e.units) { for (const o of e.mesh?.children || []) o.visible = true; return; } for (const u of e.units) { u.traverse(o => o.geometry?.dispose()); u.removeFromParent(); } e.units = null; for (const o of e.mesh.userData.loose || []) o.visible = true; }
let puff = 0;
system({ name: 'brakes.view', order: 60.55, frame(dt) {
  const eye = G.me?.eye; if (!eye) return; puff -= dt; const now = puff < 0; if (now) puff = .12;
  for (const c of cars) {
    if (c.gone || !c.rt?.slots || !c.under) continue; const d = c.p.distanceToSquared(eye), l = c.rt.brakes ||= read(c);
    if (now && c.state.hotBrakes && d < 3600 && c.mesh) for (const n in c.rt.wheels) if (Math.random() < .35 && c.rt.slots[n]) { c.rt.slots[n].mesh.getWorldPosition(a); K.puff(a, (Math.random() - .5) * .3, .5 + Math.random() * .4, (Math.random() - .5) * .3, '#b9b4ab', .14, 1.3, 3.2, .16); }
    for (const [ax] of CARS[c.state.body].axles) { const e = l[ax]; c.under.kit?.(ax, !!e); if (!e?.mesh) continue; if (!c.under.at) { for (const o of e.mesh.children) o.visible = false; continue; } /* a car that brings its own axles (art/legs.js): nothing to be seen */ const near = d < 2500; if (!e.units) { if (!near) continue; dress(e, c, ax); } for (const u of e.units) { u.visible = near; if (near) pose(u, c, ax); } }
  }
} });
function dress(e, c, ax) { e.mesh.userData.loose ||= [...e.mesh.children]; for (const o of e.mesh.userData.loose) o.visible = false; e.units = []; for (const n in c.rt.wheels) if (n[5] === ax) { const u = brakeUnit(e.kind); u.userData.slot = n; u.matrixAutoUpdate = false; e.units.push(u); e.mesh.add(u); } }
function pose(u, c, ax) { const s = c.under.at(u.userData.slot); if (!s) return void (u.visible = false); const C = CARS[c.state.body], z = C.axles.find(([n]) => n === ax)[1]; u.matrix.makeTranslation(0, -C.wheelR, -z).multiply(s.body).multiply(m1.makeScale(s.kx, s.kr, s.kr)); if (s.s < 0) u.matrix.multiply(m2.makeRotationY(Math.PI)); u.matrixWorldNeedsUpdate = true; u.userData.turns.rotation.x = s.th * s.s; }
