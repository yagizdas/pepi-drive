// Trailers and what pulls them. Every car (and every trailer) has a ball under its tail, a trailer has an eye at the end of its drawbar: bring the two together, hold E at the drawbar. state.tow = id of what pulls it.
// A drawbar (TOWS in cardata.js) bolted to the nose of a car makes a trailer of that car: anything on wheels can be pulled, built on, and pulled again.
// Two bodies and a ball joint, nothing else: it swings, pushes, folds up when you back badly, and gets away when it is torn off. Its brakes and lamps follow the car. Trailers can pull trailers.
import * as T from 'three';
import { G, STEP, define, spawn, system, on, emit, get, is, touch, act, mount, unmount } from '../core.js';
import { clamp, damp } from '../lib.js';
import { CARS, TRAILERS, ballOf } from '../cardata.js';
import { K } from '../carwreck.js';
import { CAR } from './vehicles.js';
import { drop } from '../player.js';
import { hitch } from '../art/trailers.js';

const V = (...a) => new T.Vector3(...a), a = V(), b = V(), d = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), set = new Set(), snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k), REACH = 1.7, NOSE = .49, BAR = 1.05;
const C = e => CARS[e.state.body], barY = c => Math.min(.46, Math.max(.36, c.bumperY - .06)), barOf = e => e.rt?.slots?.drawbar || (e.bar1 && !e.bar1.gone && e.bar1.mount?.to === e.id ? e.bar1 : null), towAt = e => C(e).tow || (barOf(e) ? [0, barY(C(e)), C(e).L / 2 + BAR - .02] : null);
const eye = (e, o) => o.set(...towAt(e)).applyQuaternion(e.q).add(e.p), ball = (e, o) => o.set(...ballOf(C(e))).applyQuaternion(e.q).add(e.p), PHANTOM = [{ at: [0, -40, 0], drive: false, out: [1.6, .9, 0] }];
const isTrailer = e => e?.kind === 'trailer', behind = e => { for (const t of set) if (t.state.tow === e.id) return t; return null; };
define('trailer', { ...CAR, tags: ['trailer', 'nograb'], seats: () => PHANTOM, mass: 300, spawned(e) { CAR.spawned(e); e.state.park = !e.state.tow; }, removed(e) { cut(e); CAR.removed(e); },
  actions: (e, p, held, L) => held ? [] : [...(CAR.actions(e, p, held, L) || [])].filter(k => p.seat ? k.id === 'belt' : !['key', 'belt'].includes(k.id)),
  act(e, id, p, arg) { if (['key', 'horn', 'lights', 'wipe', 'dome', 'shift', 'auto', 'drain', 'cap'].includes(id)) return; CAR.act(e, id, p, arg); } });
on('spawn', e => { if (e.def.parts) set.add(e); if (e.kind === 'drawbar' && e.mount) note(e, get(e.mount.to)); }); on('mount', (e, to) => { if (e.kind === 'drawbar') note(e, to); }); on('unmount', (e, to) => { if (e.kind === 'drawbar' && to) { if (to.bar1 === e) to.bar1 = null; if (G.host && to.state?.tow) free(to, true); } });
const note = (e, to) => { if (to) to.bar1 = e; };
on('remove', e => { set.delete(e); if (e.def.parts) cut(e); if (G.host) for (const t of set) if (t.state.tow === e.id) free(t); });

G.spawnTrailer = (body, { pos, yaw = 0, wear = .3, missing = [], rng = Math.random, paint } = {}) => {
  const c = TRAILERS[body], e = spawn('trailer', { pos: [pos[0], pos[1] + .04, pos[2]], rot: [0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2)], state: { body, paint: paint || c.paint, dirt: clamp(.1 + wear * .8), rust: clamp(wear * .8), tank: { cap: 0, mix: {} }, oil: { cap: 0, mix: {} }, cool: { cap: 0, mix: {} } } });
  for (const s in c.slots) if (s.startsWith('wheel') && !missing.includes(s)) { const w = spawn(c.wheel, { pos: e.p.toArray(), state: { hp: clamp(1 - wear * (.2 + rng() * .5), .1, 1), dirt: wear, rust: wear * .6 } }); K.fit(w, e, s); e.rt.wheels[s].grow = 1; } return e;
};

/* ---------- on and off ---------- */
const whole = t => Object.keys(C(t).slots).filter(s => s.startsWith('wheel')).every(s => t.rt.slots[s]);
const loop = (t, e) => { for (let k = e, n = 0; k && n++ < 9; k = get(k.state.tow)) if (k === t) return true; return false; };      // nobody pulls himself
// Would the two stand in each other once the eye is on the ball? Seen from above, as two boxes. Hooked on all the same, they blast each other apart: a truck facing the wrong way went 20 m up
const ax = [V(), V(), V(), V()], mid = V(), bodyIn = (t, e) => { const A = C(t), B = C(e); ax[0].set(0, 0, 1).applyQuaternion(t.q); ax[1].set(1, 0, 0).applyQuaternion(t.q); ax[2].set(0, 0, 1).applyQuaternion(e.q); ax[3].set(1, 0, 0).applyQuaternion(e.q); for (const v of ax) v.setY(0).normalize(); ball(e, mid).sub(eye(t, d)).add(t.p).sub(e.p); for (const v of ax) { const r = Math.abs(v.dot(ax[0])) * A.L / 2 + Math.abs(v.dot(ax[1])) * A.W / 2 + Math.abs(v.dot(ax[2])) * B.L / 2 + Math.abs(v.dot(ax[3])) * B.W / 2; if (Math.abs(v.dot(mid)) > r + .06) return false; } return true; };
const stands = e => 1 - 2 * (e.q.x ** 2 + e.q.z ** 2) > .6;                 // on its wheels. One that lies on its side is pushed up first: hooked on like that it digs in and throws the car
function match(t, far = REACH) { let best = null, bd = far; eye(t, a); if (!towAt(t) || !stands(t)) return null; for (const e of set) { if (e === t || !e.body || e.mount || e.state.bare || C(e).escape || e.state.body === 'foreman' || !stands(e) || e.p.distanceToSquared(t.p) > 144 || behind(e) || loop(t, e)) continue; const l = ball(e, b).distanceTo(a); if (l < bd && Math.abs(b.y - a.y) < .6 && !bodyIn(t, e)) { bd = l; best = e; } } return best; }
function hook(t, e) {
  ball(e, b).sub(eye(t, a)); t.p.add(b); t.p0?.copy(t.p); t.body.setTranslation({ x: t.p.x, y: t.p.y, z: t.p.z }, true); const l = e.body.linvel(); t.body.setLinvel(l, true); t.state.tow = e.id; t.state.park = false; if (!isTrailer(t)) { t.state.gear = 0; if (t.rt) t.rt.gear = 0; } awake(t); awake(e); touch(t); snd('latch', eye(t, a), 1, .7); snd('clank', a, .6, 1.1); emit('noise', a, .3, null); emit('hooked', t, e);
}
const awake = e => { K.wake(e); e.rt.nap = 0; };
function cut(t) { const j = t.joint; t.joint = null; t.jointTo = 0; if (j) try { if (j.isValid()) G.phys.removeImpulseJoint(j, true); } catch {} }
function free(t, torn) { cut(t); if (!t.state.tow) return; t.state.tow = 0; t.state.park = !torn; t.drags = torn ? .01 : 0; if (isTrailer(t)) t.state.lights = false; if (t.body) awake(t); touch(t); snd(torn ? 'part_rip' : 'latch', t.p, 1, torn ? .8 : .85); if (torn) emit('noise', t.p, .7, null); }
const atBar = (p, L) => { if (!L?.e || p.seat || !L.p || !(L.d < 2.9)) return null; const t = L.e.kind === 'drawbar' ? get(L.e.mount?.to) : L.e; return t?.def.parts && t.rt?.slots && !t.mount && towAt(t) && (t !== L.e || isTrailer(t) && a.copy(L.p).sub(t.p).applyQuaternion(q.copy(t.q).invert()).z > C(t).L / 2 - .1) ? t : null; };
const nose = (p, L) => { const c = !p.seat && L?.e && L.p && L.d < 2.8 ? L.e.def.parts ? L.e : get(L.e.mount?.to) : null, k = c?.rt?.slots && !c.mount && C(c); return k && !k.trailer && !k.escape && !c.state.bare && !barOf(c) && (c.rt.vs || 0) < 1 && a.copy(L.p).sub(c.p).applyQuaternion(q.copy(c.q).invert()).z > k.L / 2 - .55 ? c : null; };
(G.handy ||= []).push((p, L, held, list) => {
  if (held?.kind === 'drawbar') { const c = nose(p, L); if (!c) return; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1); list.push({ key: 'KeyE', icon: 'wrench', text: 'Bolt it on', hold: 1.2, id: 'tow.bar', e: held, run: () => act(G.pockets.bag(p), 'tow.bar', { to: c.id }) }); return; }
  const t = held ? null : atBar(p, L); if (!t || t.gone) return; const on1 = !!t.state.tow, e = on1 ? get(t.state.tow) : match(t); if (!e) return; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1);
  list.push({ key: 'KeyE', icon: 'wrench', text: on1 ? 'Unhook' : 'Hook it on', hold: on1 ? .8 : 1, id: 'tow', e: t, run: () => act(G.pockets.bag(p), 'tow', { t: t.id }) });
});
const bolt = (c, e) => { mount(e, c, 'drawbar', [0, barY(C(c)), C(c).L / 2 + NOSE], [0, 0, 0, 1]); note(e, c); K.wake?.(c); };
on('ready', () => { G.bagActs['tow.bar'] = (p, k) => { const e = get(p.held), c = Number.isInteger(k?.to) && get(k.to); if (e?.kind !== 'drawbar' || p.dead || p.seat || !c?.rt?.slots || !C(c) || C(c).trailer || C(c).escape || barOf(c) || c.p.distanceTo(p.eye) > 8) return; drop(p); bolt(c, e); snd('ratchet', p.eye, .7, .8); snd('part_on', p.eye, .8, .8); emit('noise', p.eye, .25, p); };
  G.bagActs.tow = (p, k) => { const t = Number.isInteger(k?.t) && get(k.t); if (!t?.def.parts || !t.rt?.slots || !towAt(t) || !t.body || p.dead || p.seat || (t.rt.vs || 0) > 3 || eye(t, a).distanceTo(p.eye) > 5.5) return; if (t.state.tow) return free(t); const e = match(t); if (e) hook(t, e); }; });

/* ---------- every step ---------- */
function step1(t) {
  const e = get(t.state.tow); if (!e?.body || e.mount || !t.body || !towAt(t)) { t.lost = (t.lost || 0) + STEP; if (t.lost > 3) free(t); return; } t.lost = 0; if (t.jointTo !== e.id || !t.joint?.isValid()) { cut(t); const [x, y, z] = ballOf(C(e)), [X, Y, Z] = towAt(t); t.joint = G.phys.createImpulseJoint(G.R.JointData.spherical({ x, y, z }, { x: X, y: Y, z: Z }), e.body, t.body, true); t.joint.setContactsEnabled(false); t.jointTo = e.id; t.gapT = 0; }      // the two never hit each other: folded up they used to crush one another and jump
  fold(e, t);
  const gap = ball(e, b).distanceTo(eye(t, a)); if (gap > 2.5) {                                   // the car was put somewhere else: the trailer goes along, straight behind it
    t.q.copy(e.q); b.set(...ballOf(C(e))).sub(d.set(...towAt(t))).applyQuaternion(e.q).add(e.p); t.p.copy(b); t.q0?.copy(t.q); t.p0?.copy(t.p); t.body.setTranslation({ x: b.x, y: b.y + .02, z: b.z }, true); t.body.setRotation({ x: e.q.x, y: e.q.y, z: e.q.z, w: e.q.w }, true); t.body.setLinvel(e.body.linvel(), true); t.body.setAngvel({ x: 0, y: 0, z: 0 }, true); t.rt.pv.copy(e.rt.pv); touch(t);
  } else if (gap > .35) { t.gapT += STEP; if (t.gapT > .25) return free(t, true); } else t.gapT = 0;
  const s1 = e.body.isSleeping(), s2 = t.body.isSleeping(); if (s1 !== s2 && !(t.snooze > G.time)) { if (e.rt.vs > .1 || t.rt.vs > .1 || !s1 && (e.state.on || K.seated?.(e))) { awake(t); awake(e); t.snooze = G.time + .5; } }
  if (isTrailer(t)) { const lit = !!(e.state.lights && (e.rt.power ?? 1) > .05); if (t.state.lights !== lit) { t.state.lights = lit; touch(t); } }
}
on('crash', (c, dv) => { if (!G.host || !(dv > 9)) return; for (const t of set) if (t.state.tow && (t === c || t.state.tow === c.id) && Math.random() < (dv - 8) / 14) t.tornT = 1; });
// How far the drawbar swings sideways. Past that it leans on the stop, softly, and both turn together
const FOLD = 1.05, fa = V(), fb = V(), tw = { x: 0, y: 0, z: 0 };
function fold(e, t) {
  fa.set(0, 0, 1).applyQuaternion(e.q); fb.set(0, 0, 1).applyQuaternion(t.q); const ang = Math.atan2(fa.z * fb.x - fa.x * fb.z, fa.x * fb.x + fa.z * fb.z), over = Math.abs(ang) - FOLD; if (over <= 0 || !stands(e) || !stands(t)) return; const s = Math.sign(ang), w1 = t.body.angvel().y, w2 = e.body.angvel().y, m1 = t.rt.M || 300, L1 = C(t).L, I1 = m1 * L1 * L1 / 5, acc = Math.max(-90, Math.min(90, -s * over * 130 - (w1 - w2) * 14)); if (acc * s > 0) return;
  tw.y = acc * I1 * STEP; t.body.applyTorqueImpulse(tw, true); tw.y = -tw.y; e.body.applyTorqueImpulse(tw, true);
}
const cmd = { bot: 1, steer: 0, gas: 0, brake: 0, hand: 0 };
G.tow = { of: behind, hook, free, match, eye, ball, leave, bolt, towAt, driver: t => {
  cmd.steer = 0; if (!t.state.tow) { if (!t.drags || !isTrailer(t)) return null; t.drags = t.rt.vs < .4 ? t.drags + STEP : .01; if (t.drags > .6) { t.drags = 0; t.state.park = true; touch(t); return null; } cmd.brake = .35; return cmd; }      // torn off, its drawbar ploughs along the ground until it stands
  const e = get(t.state.tow), r = e?.rt; if (!isTrailer(t) && K.seated?.(t, 0)) return null; const own = isTrailer(t) ? 1 : .5; cmd.brake = r ? Math.max(clamp(r.brk * own), r.cmd.hand && r.vs > 1.2 ? own : 0) : 0;      // foot or handbrake: what hangs behind brakes along
  if (!isTrailer(t) && e?.body && t.body) { ball(e, a); const v = e.body.velocityAtPoint(a); d.set(v.x, 0, v.z).applyQuaternion(q.copy(t.q).invert()); if (Math.hypot(d.x, d.z) > .4) cmd.steer = clamp(Math.atan2(d.x * Math.sign(d.z || 1), Math.abs(d.z)) / (C(t).steer || .5), -1, 1); }      // whoever is pulled by the nose points his front wheels where the nose goes
  return cmd; } };
// Some of the old cars by the road were on their way with something behind them (places.js). Now and then a wheel of it went to somebody else
function leave(car, r, km) {
  if (r() > .17 || C(car).L < 3 || behind(car)) return null; const list = Object.keys(TRAILERS).filter(k => TRAILERS[k].from <= km), k = list[Math.floor(r() * list.length)], c = TRAILERS[k]; if (!k) return null; const far = c.tow[2] + C(car).L / 2 + .3, f = d.set(0, 0, 1).applyQuaternion(car.q).setY(0).normalize(), x = car.p.x - f.x * far, z = car.p.z - f.z * far, G0 = (x, z) => G.height(x + G.origin.x, z + G.origin.z), y = G0(x, z), wheels = Object.keys(c.slots).filter(s => s.startsWith('wheel'));
  for (const e of G.ents.values()) if (e !== car && (e.def.parts || e.def.fixed) && !e.mount && Math.hypot(e.p.x - x, e.p.z - z) < c.L / 2 + 1.6) return null; const hit = G.phys.castShape({ x, y: y + 6, z }, { x: 0, y: 0, z: 0, w: 1 }, { x: 0, y: -1, z: 0 }, new G.R.Cuboid(c.W / 2, .3, c.W / 2), 0, 5, true, undefined, undefined, undefined, car.body); if (hit || Math.abs(y - car.p.y) > .8) return null;
  const off = r() < .4 ? [wheels[Math.floor(r() * wheels.length)]] : [], t = G.spawnTrailer(k, { pos: [x, y, z], yaw: Math.atan2(f.x, f.z), wear: .35 + r() * .5, missing: off, rng: r, paint: r() < .5 ? c.paint : car.state.paint }); if (r() < .6) t.state.tow = car.id; if (t.state.tow) t.state.park = false; return t;
}
system({ name: 'tow', order: 39.6, fixed() { if (!G.host) return; for (const t of set) { if (t.gone) { set.delete(t); continue; } if (!t.state.tow && !isTrailer(t)) continue; if (t.tornT) { t.tornT = 0; free(t, true); } if (t.state.tow) step1(t); const on1 = !t.state.tow, h = isTrailer(t) ? t.rt?.colKeys?.['b' + C(t).leg] : undefined, c = h !== undefined && t.rt.cols.get(h); if (c && c.c.isEnabled() !== on1) c.c.setEnabled(on1); } } });
system({ name: 'tow.view', order: 60.6, frame(dt) { const eye1 = G.me?.eye; if (!eye1) return; for (const t of set) { if (!t.mesh) continue; const D = t.p.distanceToSquared(eye1); if (!isTrailer(t)) { const on2 = D < 1600 && !t.state.bare && !C(t)?.escape; if (on2 && (!t.hitch || t.hitch.parent !== t.mesh)) { t.hitch = hitch(ballOf(C(t))); t.mesh.add(t.hitch); } if (t.hitch) t.hitch.visible = on2; continue; } if (D > 14400) continue; if (t.legOf !== t.mesh) { t.legOf = t.mesh; t.leg = t.mesh.getObjectByName('leg') || null; t.fold = t.state.tow ? 1 : 0; } const on1 = !!t.state.tow, e = on1 && get(t.state.tow); t.fold = damp(t.fold, on1 ? 1 : 0, 7, dt); if (t.leg) t.leg.rotation.x = t.fold * 1.45; const u = t.ui; if (u?.tail) u.tail.visible = !!t.state.lights; if (u?.stop) u.stop.visible = !!(e && e.rt && (G.host ? e.rt.brk > .08 : e.state.live?.[5]) && (e.rt.slots.battery || e.state.on)); } } });
