// The old silo (YARDS in art/services.js) and the rocket engine out of it. At the bottom is a button: the platform takes the engine, and whoever stands on it, up to the ground. A car that stops next to it is asked whether it wants it.
//   'silolift'  state { left: the engine is still on it, ready: 0 below | 1 above, t0: when it set off, woke: its creatures have been let out }. left, ready and woke are kept with the place
//   'rocket'    state { c: the car it was made to fit, gas: 1 full .. 0, rocket: burning }. Mounted like a welded part ('weld:<id>'), so rig.js gives it its weight, its box and the key (Shift). Its fuel is its own, nothing fills it up again
// Small cars stand on top of it: vehicles.js asks G.rocket.under(car) how much longer their legs are.
import * as T from 'three';
import { G, LAYER, STEP, define, spawn, remove, mount, unmount, place, emit, touch, system, on, act, get, is } from '../core.js';
import { clamp, damp, smooth } from '../lib.js';
import { CARS } from '../cardata.js';
import * as A from '../art/rocket.js';
import { mist } from './breaks.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c1 = V(), c1q = new T.Quaternion(), box = new T.Box3(), Y = V(0, 1), Z = V(0, 0, 1), BACK = [-Math.SQRT1_2, 0, 0, Math.SQRT1_2], rand = Math.random, snd = (n, p, vol = .8, k = 1) => G.sfx.play(n, p, vol, k);
export const LASTS = 42, RISE = { wait: 1.8, t: 17 }, REACH = 12.5;     // seconds of fire in a full one; how long the platform takes; how close a car has to stop
const PUSH = 12, FAST = [52, 80];                                        // metres per second gained each second, and the speeds between which it runs out of breath

/* ---------- the engine ---------- */
define('rocket', { mass: 300, tags: ['nograb'], snd: 'metal', state: { c: '', gas: 1, rocket: 0 }, lasts: LASTS, model: e => A.rocket(e.state.c), shape: e => { const h = A.hull(e.state.c); return [{ t: 'box', w: h.size[0], h: h.size[1], d: h.size[2], at: h.mid, friction: .7 }]; },
  hull: e => { const h = A.hull(e.state.c); return box.setFromCenterAndSize(a.set(...h.mid), b.set(...h.size)); },
  // in the middle of the step of its car: straight on through its centre of weight, or it would stand on its nose; and the faster, the harder onto the road
  burn(car, e, push, lin, com) { if (!e.state.rocket || !(e.state.gas > 0)) return; const M = car.rt.M || 1500, v = Math.max(0, lin.dot(a.copy(Z).applyQuaternion(car.q))); car.rt.burnT = G.time + .15; push(a.multiplyScalar(M * PUSH * (1 - smooth(...FAST, v)) * Math.min(1, e.state.gas * 25 + .3)), com); if (car.rt.ground > 1) push(b.copy(Y).applyQuaternion(car.q).multiplyScalar(-M * Math.min(9, v * v * .0022)), com); } });
const engineOn = c => { if (!c?.rt?.slots) return null; for (const j of G.rig.of(c).jets) if (j.e.def.burn) return j.e; return null; };
const stale = c => { if (c?.rt) { c.rt.springs = null; c.rt.axles = null; c.rt.dirty = c.rt.undressed = true; } };
on('mount', (e, to) => e.kind === 'rocket' && stale(to)); on('unmount', (e, to) => e.kind === 'rocket' && stale(to)); on('spawn', e => e.kind === 'rocket' && e.mount && stale(get(e.mount.to))); on('remove', e => { if (e.kind !== 'rocket') return; e.roar?.stop(); if (e.mount) stale(get(e.mount.to)); });

/* ---------- on and off ---------- */
const slow = c => { const l = c.body?.linvel(); return !l || Math.hypot(l.x, l.y, l.z) < 3; }, fitsOn = c => !!c?.rt?.slots && c.def.parts && !CARS[c.state.body]?.trailer && !c.state.bare && !c.state.strap;
const free = e => e.kind === 'rocket' ? !e.mount && e.state.gas > 0 : e.kind === 'silolift' && !!e.state.left && up(e) === 1;
function near(c) { let best = null, bd = REACH * REACH; for (const e of G.ents.values()) { if (e.kind !== 'rocket' && e.kind !== 'silolift' || !free(e)) continue; const d = (e.p.x - c.p.x) ** 2 + (e.p.z - c.p.z) ** 2; if (d < bd && Math.abs(e.p.y - c.p.y) < 4) { bd = d; best = e; } } return best; }
function bolt(car, from) {
  if (!fitsOn(car) || !free(from) || engineOn(car) || !slow(car) || Math.hypot(from.p.x - car.p.x, from.p.z - car.p.z) > REACH + 1.5) return; const c = car.state.body, F = A.fit(c), gas = from.kind === 'rocket' ? from.state.gas : 1; if (from.kind === 'rocket') remove(from); else { from.state.left = 0; touch(from); }
  if (F.lift) { place(car, a.copy(car.p).addScaledVector(b.set(0, 1, 0), F.lift + .05).clone(), car.q.clone()); car.body.setLinvel({ x: 0, y: 0, z: 0 }, true); }
  const e = spawn('rocket', { pos: car.p.toArray(), state: { c, gas, rocket: 0 } }); e.state.wl = { n: [0, 0, 1], h: 0, flat: 1, q: 9 }; mount(e, car, 'weld:' + e.id, F.at, BACK); stale(car); car.body.wakeUp(); touch(car);
  a.set(...F.at).applyQuaternion(car.q).add(car.p); for (const [n, v, k] of [['crash_small', 1, .6], ['ratchet', 1, .7], ['weld', .9, .8]]) snd(n, a.clone(), v, k); G.cargo?.puff(a.clone(), 22, { c: ['#ffd27a', '#fff1c4', '#c9b79a'], size: .05, up: 1.5, speed: 2.4, wide: .8, g: 5, life: .8, grow: 0 }); emit('noise', car.p, .6, null);
}
function letGo(e) {
  const car = get(e.mount?.to); if (!car?.rt?.slots || !slow(car)) return; const F = A.fit(car.state.body), H = A.hull(e.state.c), back = F.at[2] - (F.under ? F.len + 1.2 : .9); car.mesh.position.copy(car.p); car.mesh.quaternion.copy(car.q); unmount(e, [0, 0, 0]); delete e.state.wl; e.state.rocket = 0; touch(e);
  a.set(0, 0, back).applyQuaternion(car.q).add(car.p); a.y = Math.max(car.p.y - F.lift + H.size[2] / 2 + .1, G.height(a.x + G.origin.x, a.z + G.origin.z) + H.size[2] / 2 + .1); place(e, a.clone(), car.q.clone().multiply(new T.Quaternion(...BACK))); stale(car); car.body.wakeUp(); snd('part_off', e.p, 1, .6); snd('crash_small', e.p, .8, .6);
}
on('ready', () => { G.bagActs.rocket = (p, k) => { if (!k || p.dead) return; const e = get(k.e), car = get(k.car); if (!e || (p.seat ? get(p.seat.to) !== (k.off ? get(e.mount?.to) : car) || p.seat.i : e.p.distanceTo(p.eye) > 9 && !(car && car.p.distanceTo(p.eye) < 9))) return; if (k.off) { if (e.kind === 'rocket') letGo(e); } else if (car) bolt(car, e); }; });
const send = (p, k) => act(G.pockets.bag(p), 'rocket', k);
(G.handy ||= []).push((p, L, held, list) => {
  const c = p.seat?.i === 0 && get(p.seat.to); if (c) { if (!c.rt?.slots || list.some(k => k.key === 'KeyR') || !slow(c)) return; const R = engineOn(c); if (R) { if (!(R.state.gas > 0)) list.push({ key: 'KeyR', icon: 'wrench', text: 'It is empty. Drop the rocket', hold: .8, id: 'rocketoff', run: () => send(p, { off: 1, e: R.id }) }); return; } const e = fitsOn(c) && near(c); if (e) list.push({ key: 'KeyR', icon: 'wrench', text: 'Bolt the rocket on', hold: .8, id: 'rocketon', run: () => send(p, { e: e.id, car: c.id }) }); return; }
  const e = !p.seat && !held && L?.e; if (e?.kind !== 'rocket' && e?.kind !== 'silolift' || list.some(k => (k.key || 'KeyE') === 'KeyE')) return; if (e.mount) { list.push({ key: 'KeyE', icon: 'wrench', text: 'Take the rocket off', hold: 1.4, id: 'rocketoff', e, run: () => send(p, { off: 1, e: e.id }) }); return; }
  if (!free(e)) return; let car = null, bd = REACH * REACH; for (const o of G.ents.values()) if (o.def.parts && fitsOn(o) && !engineOn(o)) { const d = o.p.distanceToSquared(e.p); if (d < bd) { bd = d; car = o; } } list.push(car ? { key: 'KeyE', icon: 'wrench', text: 'Bolt it to the car', hold: 1.4, id: 'rocketon', e, run: () => send(p, { e: e.id, car: car.id }) } : { key: 'KeyE', icon: 'wrench', text: 'Bring a car next to it', shown: true, id: 'rocketno' });
});

/* ---------- what stands behind it gets burnt; the picture and the noise ---------- */
let t1 = 0; system({ name: 'rocket', order: 60.6,
  fixed(dt) {
    if (!G.host || (t1 += dt) < .2) return; t1 = 0; for (const e of G.ents.values()) {
      if (e.kind !== 'rocket' || !e.state.rocket || !e.mount) continue; const car = get(e.mount.to); if (!car) continue; const F = A.fit(car.state.body); a.set(...F.at).applyQuaternion(car.q).add(car.p); b.copy(Z).applyQuaternion(car.q).negate(); const behind = (p, l = 8) => { c1.copy(p).sub(a); const d = c1.dot(b); return d > 1 && d < l && c1.addScaledVector(b, -d).length() < .7 + d * .16; };
      for (const m of G.mobs?.list || []) if (m.mode !== 'dead' && behind(m.e.p)) emit('hit', m.e, 70, b.clone().setY(.3), null, null); for (const p of G.players.values()) if (!p.dead && !p.seat && behind(p.pos)) emit('hurt', p, 9, 'fire'); emit('noise', car.p, 1, null);
    }
  },
  frame(dt) {
    for (const e of G.ents.values()) {
      if (e.kind !== 'rocket') continue; const f = e.mesh.userData.fire, on1 = e.mount && e.state.rocket && e.state.gas > 0 ? 1 : 0; e.k = damp(e.k || 0, on1, on1 ? 7 : 11, dt); if (f) { f.visible = e.k > .03; if (f.visible) { const s = e.k * (.92 + rand() * .16), F = A.fit(e.state.c || 'pantry'), l = (F.under ? F.r * 7.5 : 4.4 * F.s); f.scale.set(.7 + .3 * s, l * s, .7 + .3 * s); f.children.forEach((o, i) => { o.scale.y = 1 + (rand() - .5) * .16 * (i + 1); }); } }
      if (e.k > .3) { e.mesh.updateWorldMatrix(true, false); f.getWorldPosition(a); b.set(0, 1, 0).transformDirection(e.mesh.matrixWorld); a.addScaledVector(b, 2.2 + rand()); mist(a, rand() < .5 ? '#cfc8bd' : '#a79f94', 2, 7, .26, b, 1.5, -.4); if (rand() < .5) mist(a, '#ff9a3a', 1, 12, .13, b, .35); }
      if (e.k > .05 && !e.roar) { e.roar = [G.sfx.loop('gas_jet', () => e.mesh.getWorldPosition(c1)), G.sfx.loop('machine', () => e.mesh.getWorldPosition(c1))]; e.roar.stop = () => e.roar.forEach(l => l.stop()); snd('explosion', e.mesh.getWorldPosition(V()), .5, 1.3); } if (e.roar) { if (e.k > .05) { e.roar[0].set({ vol: 1.5 * e.k, pitch: .38 + .1 * e.k }); e.roar[1].set({ vol: .8 * e.k, pitch: .45 + .5 * e.k }); } else { e.roar.stop(); e.roar = null; } }
    }
  } });
G.rocket = { under: c => { for (const e of G.ents.values()) if (e.kind === 'rocket' && e.mount?.to === c.id) { const F = A.fit(c.state.body); return F.lift ? F : null; } return null; }, on: engineOn, bolt, letGo, near, fit: A.fit, art: A };

/* ---------- the platform. k: 0 at the bottom, 1 at the top ---------- */
function up(e) { const s = e.state, k = s.t0 === undefined ? 1 : clamp((G.time - s.t0 - RISE.wait) / RISE.t); return s.ready ? k : 1 - k; }
const eased = k => k * k * (3 - 2 * k), N = A.SILO.lift, stand = { t: 'box', w: 2.7, h: 3.6, d: 2.7, at: [0, 1.8, 0] };
define('silolift', { nosave: true, layer: LAYER.CAR, mass: 4000, tags: ['nograb', 'notug'], state: { left: 1, ready: 0 }, model: () => A.hoist(), shape: [{ t: 'box', w: N, h: .24, d: N, at: [0, -.12, 0], friction: .9 }, stand],
  spawned(e) { if (!G.host) return; e.body.setBodyType(G.R.RigidBodyType.KinematicPositionBased, true); e.low = e.p.y; if (e.state.ready) { a.copy(e.p).setY(e.low + A.SILO.d); place(e, a.clone()); } },
  step(e) {
    const s = e.state, k = up(e), y = e.low + A.SILO.d * eased(k); if (e.body.numColliders() > 1 && e.solid !== !!s.left) e.body.collider(1).setEnabled(e.solid = !!s.left); if (Math.abs(y - e.p.y) > 1e-4) e.body.setNextKinematicTranslation({ x: e.p.x, y, z: e.p.z });
    if ((e.look = (e.look || 0) - STEP) > 0) return; e.look = .5; for (const o of G.ents.values()) if (o.body && !o.mount && !o.holder && !o.def.fixed && o !== e && !o.hang) { const h = under(e, o.p); if (h !== null) { place(o, a.copy(o.p).setY(h + (o.def.parts ? .9 : .5)).clone()); o.body.setLinvel({ x: 0, y: 0, z: 0 }, true); } } if (!s.woke && G.mobs?.auto) for (const p of G.players.values()) if (!p.dead && Math.hypot(p.pos.x - e.p.x, p.pos.z - e.p.z) < 9 && p.pos.y < e.low + A.SILO.d + 3) { s.woke = 1; touch(e); wake(e); break; }
  },
  view(e, dt) { const m = G.me; if (m && !m.seat && !m.dead) { const h = under(e, m.pos); if (h !== null) { m.pos.y = h + 1; m.vel.set(0, 0, 0); m.body?.setNextKinematicTranslation(m.pos); } } e.mesh.userData.stand.visible = !!e.state.left; const k = up(e), go = k > 0 && k < 1; if (go && !e.hum) { e.hum = G.sfx.loop('machine', () => e.p); snd('winch', e.p, 1, .6); } if (e.hum) { if (go) e.hum.set({ vol: 1, pitch: .5 }); else { e.hum.stop(); e.hum = null; snd('crash_big', e.p, .5, .5); } } },
  removed(e) { e.hum?.stop(); } });
// The real ground is a pit under the slab and under the floor. Who was there before these stood (a loaded trip) has fallen into it: the height they belong at, or null
function under(e, p) { const x = p.x - e.p.x, z = p.z - e.p.z; if (Math.abs(x) + Math.abs(z) > 40) return null; const g = e.p.y - A.SILO.top - A.SILO.d * eased(up(e)); b.set(x, 0, z).applyQuaternion(c1q.copy(e.q).invert()); const X = Math.abs(b.x), Z1 = Math.abs(b.z), S = A.SILO.s; return X < S && Z1 < S ? p.y < g - .2 ? g : null : X < A.SILO.deck && Z1 < A.SILO.deck && p.y < g + A.SILO.d - 1.25 ? g + A.SILO.d + .02 : null; }
// what lives down there: a few asleep on the floor, one or two on the stairs. It is asked once in the life of the silo
function wake(e) { const n = Math.min(G.mobs.some(7), Math.max(2, G.mobs.room())), h = A.SILO.s - .75; for (let i = 0; i < n; i++) { const s = [[h, h], [h, -h], [-h, -h], [h, 0], [0, -h], [-h, -2.6], [2.6, -h]][i % 7]; a.set(s[0], 0, s[1]).applyQuaternion(e.q).add(e.p); a.y = e.low - A.SILO.top + .1; G.mobs.spawn(i === 3 ? 'skitter' : 'dawdler', a.clone(), { armour: null, ...(i > 1 && { mode: 'sleep', lie: 1 }) }); } }

define('silodesk', { fixed: true, nosave: true, layer: LAYER.GROUND, tags: ['nograb'], model: () => A.desk(), shape: [{ t: 'box', w: .9, h: .9, d: .5, at: [0, .45, 0] }],
  actions: (e, p, h, L) => { const l = L?.zone === 'button' && liftOf(e), k = l ? up(l) : .5; return k === 0 || k === 1 ? [{ id: 'press', icon: 'turn', text: k ? 'Bring the platform down' : 'Send the platform up' }] : []; },
  act(e, id) { const l = id === 'press' && liftOf(e), k = l ? up(l) : .5; if (k !== 0 && k !== 1) return; l.state.ready = k ? 0 : 1; l.state.t0 = Math.round(G.time * 10) / 10; touch(l); e.state.n = (e.state.n || 0) + 1; touch(e); snd('lever', e.p, 1, .8); snd('robot_alarm', e.p, 1, .6); emit('noise', e.p, 1, null); },
  view(e, dt) { const u = e.mesh.userData, l = liftOf(e), k = l ? up(l) : 0, go = k > 0 && k < 1; if (e.state.n !== e.n0) { if (e.n0 !== undefined) e.down = 1; e.n0 = e.state.n; } e.down = damp(e.down || 0, 0, 3, dt); u.b.position.y = .965 - .035 * e.down; u.lamp.scale.setScalar(go ? 1 + Math.max(0, Math.sin(G.time * 9)) * .7 : .6); } });
const liftOf = e => { if (e.lift && !e.lift.gone) return e.lift; for (const o of G.ents.values()) if (o.kind === 'silolift' && Math.hypot(o.p.x - e.p.x, o.p.z - e.p.z) < 9) return e.lift = o; return null; };
