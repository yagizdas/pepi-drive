// Springs for one axle (SPRINGS in cardata.js, models in art/under.js). Carry a pair to a wheel, hold E: they go in there, slot 'axle:<F|M|B>' on the car, whatever sat there falls out.
// vehicles.js asks G.under.kit(car, axle) when it works out its springs. Hydraulic rams: R at the wheel, state.hyd 0 | 1; how far they are out is r.hyd[axle], worked out on every computer by itself.
import * as T from 'three';
import { G, system, on, emit, get, is, mount, unmount, touch, act } from '../core.js';
import { drop } from '../player.js';

import { CARS, SPRINGS } from '../cardata.js';
import { K } from '../carwreck.js';
import { springAxle } from '../art/under.js';

const step = (x, to, n) => x < to ? Math.min(to, x + n) : Math.max(to, x - n), V = (...a) => new T.Vector3(...a), a = V(), b = V(), d = V(), q = new T.Quaternion(), Y = V(0, 1, 0), cars = new Set(), snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k);
const carOf = e => { while (e?.mount) e = get(e.mount.to); return e?.def.parts && e.rt?.slots ? e : null; }, slotOf = ax => 'axle:' + ax, inAxle = e => !!e?.mount?.slot?.startsWith('axle:');
const fitted = (car, ax) => { const l = car.rt.axles ||= read(car); return l[ax] || null; };
function read(car) { const o = {}; for (const e of G.ents.values()) if (e.mount?.to === car.id && inAxle(e)) o[e.mount.slot.slice(5)] = e; return o; }
const stale = car => { if (!car?.rt?.slots) return; car.rt.axles = null; car.rt.springs = null; car.rt.dirty = true; };
on('mount', (e, to) => { if (inAxle(e)) stale(to); }); on('spawn', e => { if (e.def.parts) cars.add(e); if (inAxle(e)) stale(get(e.mount.to)); });
on('unmount', (e, to, slot) => { if (slot?.startsWith('axle:')) { stale(to); undress(e); } }); on('remove', e => { cars.delete(e); if (inAxle(e)) stale(get(e.mount.to)); });

/* ---------- which axle somebody means, with a pair of springs in the hands ---------- */
const NAMES = { F: 'Fit at the front', B: 'Fit at the back', M: 'Fit in the middle' };
function near(p, L) {
  const car = L?.e && L.p && !p.seat && L.d < 2.8 ? carOf(L.e) : null, C = car && CARS[car.state.body]; if (!C || car.mount || car.state.bare || car.state.body === 'foreman' || (car.rt.vs || 0) > 1 || !(L.e === car || L.e.mount?.to === car.id)) return null;
  a.copy(L.p).sub(car.p).applyQuaternion(q.copy(car.q).invert()); if (a.y > C.belt + .1) return null; let best = null, bd = .8; for (const [n, z] of C.axles) { const k = Math.abs(a.z - z); if (k < bd) { bd = k; best = n; } } return best && { car, ax: best };
}
(G.handy ||= []).push((p, L, held, list) => {
  if (held && is(held, 'springs')) { const s = near(p, L); if (!s) return; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1); const has = fitted(s.car, s.ax); if (has?.kind === held.kind) return; list.push({ key: 'KeyE', icon: 'wrench', text: NAMES[s.ax] || 'Fit here', hold: 1.6, id: 'springs', e: held, run: () => act(G.pockets.bag(p), 'springs', { to: s.car.id, ax: s.ax }) }); return; }
  const car = p.seat?.i === 0 && get(p.seat.to); if (car?.rt?.slots && rams(car) && !held && !list.some(k => k.key === 'KeyR')) list.push({ key: 'KeyR', icon: 'turn', text: car.state.hyd ? 'Lower' : 'Raise', id: 'rams', e: car, run: () => act(G.pockets.bag(p), 'rams') });
});
const rams = car => CARS[car.state.body].axles.some(([n]) => fitted(car, n)?.def.variant.up);
on('ready', () => {
  G.bagActs.springs = (p, k) => { const e = get(p.held), car = Number.isInteger(k?.to) && get(k.to); if (!e || !is(e, 'springs') || p.dead || p.seat || !car?.rt?.slots || car.p.distanceTo(p.eye) > 8 || (car.rt.vs || 0) > 1.5 || !CARS[car.state.body].axles.some(([n]) => n === k.ax)) return; put(car, k.ax, e, p); };
  G.bagActs.rams = p => { const car = p.seat?.i === 0 && get(p.seat.to); if (!car?.rt?.slots || !rams(car)) return; const bat = car.rt.slots.battery; if (!(bat?.state.charge > .02) && !car.state.on) { snd('switch', car.p, .5, .7); return; } if (bat) bat.state.charge = Math.max(0, bat.state.charge - .02 / bat.def.battery.cap); car.state.hyd = car.state.hyd ? 0 : 1; car.rt.idle = 0; car.body?.wakeUp(); snd('valvePop', car.p, .55, car.state.hyd ? 1.25 : .85); touch(car); };
});
function put(car, ax, e, p) {
  const C = CARS[car.state.body], old = fitted(car, ax), z = C.axles.find(([n]) => n === ax)[1]; if (p) drop(p); if (old) { unmount(old, [0, 0, 0]); K.limbo?.(old, car); touch(old); }
  mount(e, car, slotOf(ax), [0, C.wheelR, z], [0, 0, 0, 1]); K.wake?.(car); if (p) { snd('ratchet', p.eye, .7, .8); snd('part_on', p.eye, .8, .8); emit('noise', p.eye, .25, p); }
}
G.under = { kit: (car, ax) => ax ? fitted(car, ax)?.def.variant : null, fitted, put, rams, near };

/* ---------- the rams: fast up, slower down. The wheel is pushed, so a quick push throws the car into the air ---------- */
function pump(car, dt) {
  const r = car.rt, S = K.springs?.(car); if (!S) return; const h = r.hyd ||= {}; let run = 0; for (const s in S) { const k = S[s]; if (!k.up) continue; const n = k.axle, to = car.state.hyd ? 1 : 0; if (h[n + 't'] !== r.pumpT) { h[n + 't'] = r.pumpT; const was = h[n] ?? to; h[n] = step(was, to, dt * (to > was ? 8.5 : 3.2)); if (h[n] !== was) run = 1; } k.lift0 ??= k.lift; k.lift = k.lift0 + h[n] * k.up; } if (run && !r.pumping) snd('cylinder' in (G.sfx.names || {}) ? 'cylinder' : 'suspension_thump', car.p, .5, 1.3); r.pumping = run;
}
let tick = 0;
/* ---------- what is seen of them ---------- */
function dress(e, car, ax) {
  const C = CARS[car.state.body], one = !C.slots['wheel' + ax + 'L'], R = C.wheelR, w = e.def.variant.wide || 0, X0 = C.over ? .765 : C.track / 2 - .2, xs = one ? [.13] : [X0 + w, -(X0 + w)], g = springAxle(e.kind, xs, .55); e.mesh.userData.loose ||= [...e.mesh.children]; for (const o of e.mesh.userData.loose) o.visible = false; e.mesh.add(g); e.strut = g; e.strutOf = car.id + ax; g.userData.R = R; g.userData.names = one ? ['wheel' + ax] : ['wheel' + ax + 'L', 'wheel' + ax + 'R'];
  const h = car.mesh.getObjectByName('hubs:' + ax); if (h) h.visible = false; e.hubs = h || null;
}
function undress(e) { if (!e.strut) return; e.strut.traverse(o => o.geometry?.dispose()); e.strut.removeFromParent(); e.strut = null; for (const o of e.mesh.userData.loose || []) o.visible = true; if (e.hubs) e.hubs.visible = true; e.hubs = null; }
const between = (m, x0, y0, z0, x1, y1, z1) => { d.set(x1 - x0, y1 - y0, z1 - z0); const l = d.length(); m.position.set(x0, y0, z0); m.scale.set(1, l, 1); m.quaternion.setFromUnitVectors(Y, d.multiplyScalar(1 / Math.max(l, 1e-4))); };
function pose(e, car) {
  const g = e.strut, U = g.userData, S = K.springs(car), r = car.rt, C = CARS[car.state.body], top = C.over ? 1.1 : U.R + .03, ys = U.names.map(n => (r.wheels[n]?.vis || 0) - (S[n]?.lift || 0)), yL = ys[0], yR = ys[1] ?? ys[0], X = U.units[0].userData.x;
  U.beam.position.y = (yL + yR) / 2; U.beam.rotation.z = ys.length > 1 ? Math.atan2(yL - yR, X * 2) : 0; U.units.forEach((u, i) => { const y = ys[i] + .04, l = Math.max(.06, top - y); u.position.y = y; const w = e.def.variant.wide || 0; u.rotation.z = Math.sign(X) && w ? Math.atan2(w, l) * Math.sign(u.userData.x) : 0; const k = Math.hypot(l, w) / U.h, c = u.userData.coil; u.scale.set(1, k, 1); if (c) c.scale.set(1, 1, 1); }); U.arms.forEach(m => { const y = m.userData.x > 0 ? yL : yR; between(m, m.userData.x, y, 0, m.userData.x * (C.track / 2 - .2) / X * .8, U.R * .75, m.userData.to); });
}
system({ name: 'under', order: 39.5, fixed(dt) { if (!G.host) return; tick++; for (const c of cars) { if (c.gone) { cars.delete(c); continue; } if (!c.rt?.slots || c.mount || !(c.rt.axles ||= read(c)) || c.rt.asleep && !c.rt.pumping) continue; for (const k in c.rt.axles) if (c.rt.axles[k].def.variant.up) { c.rt.pumpT = tick; pump(c, dt); break; } } } });
system({ name: 'under.view', order: 60.2, frame(dt) {
  const eye = G.me?.eye; if (!eye) return; tick++;
  for (const c of cars) { if (c.gone || !c.rt?.slots) continue; const l = c.rt.axles ||= read(c); if (!G.host) for (const k in l) if (l[k].def.variant.up) { c.rt.pumpT = tick; pump(c, dt); break; }
    for (const ax in l) { const e = l[ax]; if (!e.mesh) continue; if (e.strut && (e.strutOf !== c.id + ax || e.strut.parent !== e.mesh)) undress(e); if (c.p.distanceToSquared(eye) > 6400) continue; if (!e.strut) dress(e, c, ax); pose(e, c); } }
} });
