// The chamber of the reactor inside the big machine: a parked car holds on to the machine and the button in its roof turns green. Pressed, it always goes off: RUN seconds later the machine is gone, and the car with it. What people get away in stands there already: the Foreman (CARS.escape), in front of the duct with the running fan (exhaust.js).
//   state.dock   [x, y, z, qx, qy, qz, qw] in the machine's own metres: whatever has it (a parked car, the marble) goes where the machine goes. The host decides, everybody draws it from the machine itself, so nothing trembles
//   G.bay        { RUN, docked(car), ready(car), arm(car), left }      left: seconds to the blast, null before the button is pressed (null < 3 is true: ask with ?? 99). colossus2.state.slot = when that was
// The place itself: src/art/exhaust.js (room, stern), the fans at both ends: exhaust.js. What the blast does to the Foreman: escape.js. The blast: sos.js.
import * as T from 'three';
import { G, STEP, LAYER, layers, define, spawn, remove, touch, get, on, is, place, system } from '../core.js';
import { clamp, lerp, smooth } from '../lib.js';
import { CARS } from '../cardata.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), q = new T.Quaternion(), r4 = new T.Quaternion(), UP = V(0, 1, 0), big = () => G.colossus?.e, snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch), say = (t, s) => G.tell?.(t, s);
const RUN = 45, at = (a, o) => o.set(a[0], a[1], a[2]).applyQuaternion(big().mesh.quaternion).add(big().mesh.position);

/* ---------- holding on ---------- */
const docked = c => !!c?.state.dock && !!big(), holds = new Set(), armed = () => !!big()?.state.slot;
const dock = e => { const m = big(); v.copy(e.p).sub(m.p).applyQuaternion(q.copy(m.q).invert()); r4.copy(q).multiply(e.q).normalize(); e.state.dock = [v.x, v.y, v.z, r4.x, r4.y, r4.z, r4.w].map(n => +n.toFixed(4)); holds.add(e); touch(e); }, free = e => { delete e.state.dock; e.dockT = 0; e.freed = G.time; holds.delete(e); touch(e); };
function watch() {                                                     // the host: who may hold on, who lets go. Once the button is pressed nobody does
  const m = big(); for (const e of G.ents.values()) {
    if (e.kind === 'marble' && e.state.dock) { if (e.holder || e.mount) free(e); else if (m) holds.add(e); continue; }
    if (!is(e, 'car') || !e.def.parts || !e.body || e.mount) continue; const has = e.state.dock; if (!m) { if (has && G.time - (e.lost ||= G.time) > 8) { e.lost = 0; free(e); } continue; } e.lost = 0;
    if (e.state.bombed === 2 && !armed()) { delete e.state.bombed; touch(e); }      // the trip was closed while the clock ran: the button works again
    const R = G.colossus.ROOM, own = CARS[e.state.body]?.escape; if (has && !(has[0] > R.x0 && has[0] < R.x1 && has[2] > R.z0)) { e.state.dock = [...SPOT, 0, 0, 0, 1]; touch(e); G.colossus.hurt(); }      // from an older trip: the chamber was somewhere else
    const K = e.rt?.cmd, go = [...G.players.values()].some(p => p.seat?.to === e.id && p.seat.i === 0) && (K?.gas > .1 || K?.brake > .1) && e.state.on || e.rt?.push?.size > 0; if (has) { holds.add(e); if (go && (own || !armed())) free(e); continue; } if (go || G.time - (e.freed ?? -9) < .8 || e.p.distanceToSquared(m.p) > 22000) { e.dockT = 0; continue; }
    G.colossus.local(e.p, w); const l0 = Math.min(2.2, (CARS[e.state.body]?.L || 5) / 2 - .4); if (!G.colossus.inRoom(e.p) || w.z < R.z0 + l0 || w.x > R.x1 - l0) { e.dockT = 0; continue; }
    const l = e.body.linvel(), d = v.copy(m.body.linvel()).sub(l).length(); u.copy(UP).applyQuaternion(e.q); e.dockT = d < 1.1 && u.y > .85 ? (e.dockT || 0) + STEP : 0; if (e.dockT > .7) { dock(e); snd('clank', e.p, 1, .55); snd('steamPuff', e.p, .6, .8); }
  }
}
function pin() { const m = big(); if (!m) return; for (const e of holds) { if (e.gone || !e.state.dock || !e.body || e.mount) { holds.delete(e); continue; } const [x, y, z, a, b, c, d] = e.state.dock; v.set(x, y, z).applyQuaternion(m.q0).add(m.p0); e.p.set(x, y, z).applyQuaternion(m.q).add(m.p); e.q.set(a, b, c, d).premultiply(m.q); e.body.setTranslation(e.p, true); e.body.setRotation(e.q, true); w.copy(e.p).sub(v).divideScalar(STEP).clampLength(0, 20); e.body.setLinvel(w, true); e.body.setAngvel({ x: 0, y: 0, z: 0 }, true); } }
system({ name: 'bayHold', order: 5.2, frame(dt, a) { const m = big(); for (const e of G.ents.values()) { const d = m && e.state.dock; if (!d || e.mount || e.holder) continue; e.mesh.position.set(d[0], d[1], d[2]).applyQuaternion(m.mesh.quaternion).add(m.mesh.position); e.mesh.quaternion.set(d[3], d[4], d[5], d[6]).premultiply(m.mesh.quaternion); } } });

/* ---------- the button. It is green because this time there is nothing to guess: it is the bomb ---------- */
// Ready from the moment it is in the chamber, not only once it stands still and is held: a button that turned green late looked as if opening its glass had done it (user)
const at0 = c => { const m = big(), R = G.colossus.ROOM; if (!m || c.p.distanceToSquared(m.p) > 22000) return false; G.colossus.local(c.p, w); return G.colossus.inRoom(c.p) && w.z > R.z0 + 1 && w.x < R.x1 - 1 && u.copy(UP).applyQuaternion(c.q).y > .85; };
const ready = c => !!big() && !CARS[c.state.body]?.escape && !armed() && !c.state.bombed && (docked(c) || at0(c));
function arm(c) { const m = big(); if (!G.host || !ready(c)) return false; if (!docked(c)) dock(c); c.state.bombed = 2; c.state.votes = null; touch(c); m.state.slot = +G.time.toFixed(2); touch(m); spawn('sos', { pos: m.p.toArray(), state: { m: 'end', slot: 1, car: c.id, t0: G.time - G.sos.TIME.think, run: RUN, a: 0 } }); return true; }
G.bay = { RUN, docked, ready, arm, get left() { return armed() ? Math.max(0, big().state.slot + RUN - G.time) : null; } };

/* ---------- the way out: a Foreman, with room for six, its nose to the running fan. One in every trip ---------- */
const SPOT = [-4.5, .65, -47.7], STALL = [-10.25, .7, -55.4];
function ride() {
  const m = big(); if (!G.host || !m || !G.me || G.save?.ride || G.time - (m.rideAt || 0) < 1) return; m.rideAt = G.time; if (m.p.distanceToSquared(G.me.pos) > 1e6) return; (G.save ||= {}).ride = 1;
  for (const e of [...G.ents.values()]) if (e.kind === 'motorbike' && e.state.dock) remove(e);      // from an older trip
  const id = Object.keys(CARS).find(k => CARS[k].escape), d = [...STALL, 0, 1, 0, 0]; v.set(...STALL).applyQuaternion(m.q).add(m.p); const e = G.spawnCar(id, { pos: v.toArray(), yaw: Math.PI, wear: .12, fuel: CARS[id].tank * .9, charge: 1, state: { dock: d, dome: true } }); if (e) { place(e, v, q.set(0, 1, 0, 0).premultiply(m.q)); holds.add(e); }
}
/* and what came loose from the thing at the end of the flue: marble.js */
function crumb() { const m = big(); if (!m || !G.me || G.save?.marble || m.p.distanceToSquared(G.me.pos) > 1e6) return; (G.save ||= {}).marble = 1; const L = G.colossus.LEDGE; spawn('marble', { pos: at(L, v).toArray(), state: { dock: [L[0], L[1], L[2], 0, 0, 0, 1].map(n => +n.toFixed(4)) } }); }
/* ---------- what everybody sees and hears ---------- */
const glows = G.glows ||= [], lamps = { bay: { p: V(), color: '#ffcf96', power: 0, far: 24 }, hall: { p: V(), color: '#ffd9a8', power: 0, far: 20 }, way: { p: V(), color: '#ff7a34', power: 0, far: 14 }, fire: { p: V(), color: '#ff7a30', power: 0, far: 15 }, duct: { p: V(), color: '#ffc88a', power: 0, far: 13 }, roll: { p: V(), color: '#ffd2a0', power: 0, far: 22 }, hot: { p: V(), color: '#ff7426', power: 0, far: 20 }, alarm: { p: V(), color: '#ff2a14', power: 0, far: 13 } }; glows.push(...Object.values(lamps)); let hum = 0, beep = 0, lit = -9, last = 0, told = 0;
function show(dt) {
  const m = big(), c = G.camera.position; for (const k in lamps) lamps[k].power = 0;
  if (!m) { last = 0; return; } const B = G.colossus.BAY, R = G.colossus.ROLL, left = G.bay.left; const M = G.colossus.ROOM, thump = Math.exp(-(G.goal?.beat?.since ?? 9) * 2.4); at([-5.6, M.y1 - 2, -50], lamps.bay.p); const dr = lamps.bay.p.distanceTo(c), inn = G.colossus.inside(c);
  if (dr < 45) { lamps.bay.power = 52; at([B.cx - .8, M.y1 - 2, -54], lamps.hall.p); lamps.hall.power = 40; at([-B.cx, B.y1 - 1, B.z0 + 8], lamps.way.p); lamps.way.power = 12 + 10 * thump; at([-6.5, 4.4, M.z1 - 2.8], lamps.fire.p); lamps.fire.power = 14 + 28 * thump; } at([B.cx, B.y1 - .7, B.z0 + 5], lamps.duct.p); if (dr < 90) lamps.duct.power = 13; at([0, 6.4, R.z - 3.4], lamps.roll.p); if (!inn && lamps.roll.p.distanceTo(c) < 130) lamps.roll.power = 42; at([G.colossus.HOT[0], 2.4, G.colossus.HOT[2] - 1.2], lamps.hot.p); if (!inn && lamps.hot.p.distanceTo(c) < 130) lamps.hot.power = 26 + 10 * thump;
  if (dr < 26 && (hum -= dt) < 0) { hum = 1.7; snd('core_reactor', at(G.colossus.MOUTH, u), .32, .8); }
  if (left === null) { last = 0; return; } const car = [...holds].find(e => e.state.bombed) || [...G.ents.values()].find(e => e.def.parts && e.state.dock && e.state.bombed), p = car ? car.mesh.position : lamps.bay.p, near = p.distanceTo(c);
  if (last !== m.state.slot) { last = m.state.slot; if (left > RUN - 3 && near < 500) { say(`${RUN} seconds.<br>Get into the Foreman and drive out through the fan.`, 7); G.sfx.grand('colossus_horn', near < 400 ? .7 : .4, { tone: 5000, wide: .012, pitch: .94 }); } beep = 0; }
  if ((beep -= dt) < 0) { beep = lerp(.085, 1.05, smooth(0, RUN, left) ** .8); lit = G.time; if (near < 260) snd('alarm', p, lerp(1, .5, clamp(near / 260)), lerp(1.5, .85, clamp(left / RUN))); }
  lamps.alarm.p.copy(p).y += 1.7; lamps.alarm.power = near < 90 && G.time - lit < .09 ? 46 : 0;
}
system({ name: 'bay', order: 60, fixed() { if (G.host) { ride(); crumb(); watch(); } }, after() { if (G.host) pin(); }, frame(dt) { if (!G.me) return; show(dt); const c = G.me.seat && get(G.me.seat.to); if (c && told !== c.id && CARS[c.state.body]?.escape && docked(c)) { told = c.id; if (!big().state.fan) say('The Foreman. Room for six.<br>Drive right through the fan in front of you.', 7); } else if (c && told !== c.id && ready(c)) { told = c.id; say('Parked. The machine holds on to the car.<br>The button in the roof is green now.', 9); } else if (c && told !== c.id && docked(c) && c.state.bombed && !armed()) { told = c.id; say('Parked, but this car has no bomb any more.<br>Come back with another one.', 9); } else if (told && !big()) told = 0; } });
on('remove', e => { holds.delete(e); });
on('machineGone', () => { if (G.host) for (const e of [...G.ents.values()]) if (e.kind === 'marble' && e.state.dock) remove(e); });      // the ones that still stood in there
