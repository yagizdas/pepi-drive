// A motorbike that can be ridden, by one or by two. Not a car: no parts, no bomb, nothing to repair. The host works everything out here, guests see it (state.live). Model: src/art/motorbike.js
//   state   { i: which paint, on, lights, horn, down: lies on its side, gear, tank, km, live, dock }      dock is written by bay.js: then the bike hangs on the big machine and nothing here moves it
//   e.cmd   { gas, brake, steer, hand }      what the rider wants in this step. No gas with the engine off
//   G.rides all of them      def.ride: "a seat in the open". Other modules ask for that where a bike is something like a car (chase.js, save.js, tell.js, mobs.js, vehicles.js for its lamps and its filler)
// How it stays up: the wheels only carry it and tip it forwards and back. Leaning and turning are not forces but set straight, every step: it turns as far as speed and ground allow, and leans as much as that turn needs.
import * as T from 'three';
import { G, STEP, LAYER, layers, define, spawn, place, touch, on, emit, get, act, system, is } from '../core.js';
import { clamp, lerp, damp, smooth, rng, hash, PI, TAU } from '../lib.js';
import { input } from '../input.js';
import { seated } from '../player.js';
import * as W from '../carwreck.js';
import { motorbike, FILLER, PIPE } from '../art/motorbike.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), X = V(1), Y = V(0, 1), Z = V(0, 0, 1), rides = G.rides = new Set(), snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch);
const M = 160, R = .31, AXLE = [.68, -.66], SAG = .05, K = M * 9.81 / 2 / SAG, C = 2 * .52 * Math.sqrt(K * M / 2), DROOP = SAG + .02, TRAVEL = .15, G0 = 9.81;
const TOP = [8.6, 14.2, 20.4, 27, 35], IDLE = 1100, MAX = 7400, PULL = 5.6, POWER = 72, AIR = .0021;                                  // metres per second of each gear at MAX; the hardest pull (m/s2); power per kilo; the wind: about 110 km/h in the end
const SIP = .12, CAP = 9, BURNS = { fuel: { petrol: 1, bio: .7, oilThin: .3 }, oil: null, oilCap: 0 };                                  // litres a kilometre, so a full tank is some 75 km
const THROW = 11.4, STAND = .19, HOLD = .45;                                                                                              // m/s lost at once that throws the rider; how far it leans on its stand; seconds of E
const SEATS = [{ at: [0, 1.5, -.2], drive: true, out: [1.05, .35, -.1], ride: .15 }, { at: [0, 1.58, -.6], out: [1.05, .35, -.7], ride: .13, see: [.42, .2, .14] }];
const total = t => Object.values(t?.mix || {}).reduce((a, b) => a + b, 0), hull = [[.10, .36, .5], [.10, .36, -.5], [.13, .62, .97], [.13, .62, -.98], [.13, .95, .45], [.12, .90, -.72]].flatMap(([x, y, z]) => [[x, y, z], [-x, y, z]]);

define('motorbike', {
  ride: true, layer: LAYER.CAR, mass: M, drag: 0, spin: .6, snd: 'metal', tags: ['nograb', 'notug'], state: { i: 0, on: false, lights: false, horn: false, down: 0, gear: 1, km: 0, tank: { cap: CAP, mix: {} }, live: [0, 0, 0, 0] },
  model: e => motorbike(e.state.i), shape: [{ t: 'hull', pts: hull, mass: M - 12, friction: .25 }, { t: 'box', w: .56, h: .07, d: .1, at: [0, 1.08, .32], mass: 12, friction: .3 }], seats: () => SEATS, filler: FILLER, burns: BURNS,
  // the picture leans with the bike, but only half as far
  tame(q) { f1.copy(Z).applyQuaternion(q); q.premultiply(q1.setFromAxisAngle(f1, leanOf(q) * .6)); },
  bars(e, s, at, axis) { const g = e.mesh.userData.grips[s]; g.updateWorldMatrix(true, false); at.setFromMatrixPosition(g.matrixWorld); axis.set(s * .84, -.03, -.54).transformDirection(g.matrixWorld); },
  spawned(e) { e.keep = true; e.cmd = { gas: 0, brake: 0, steer: 0, hand: 0 }; e.r = { v: 0, st: 0, steer: 0, rpm: 0, gearT: 0, gas: 0, brk: 0, skid: 0, hit: 0, still: 0, front: 0, rear: 0, n: 0, loops: {}, pv: V(), was: V(), at: null }; rides.add(e); },
  removed(e) { rides.delete(e); for (const k in e.r.loops) e.r.loops[k].h.stop(); },
  act(e, id, p) {
    const s = e.state, on1 = p?.seat?.to === e.id, driver = on1 && p.seat.i === 0; if (!on1) return; e.body?.wakeUp();
    if (id === 'start' && driver && !s.on) { if (total(s.tank) < .02) { snd('starter', e.p, .5, 1.2); return; } s.on = true; e.r.rpm = IDLE * 1.6; snd('engine_catch', e.p, .85, 1.35); emit('noise', e.p, .5, null); touch(e); }
    if (id === 'stop' && driver && s.on) { s.on = false; snd('switch', e.p, .4); touch(e); }
    if (id === 'lights') { s.lights = !s.lights; snd('switch', e.p, .4); touch(e); } if (id === 'horn' || id === 'hush') { s.horn = id === 'horn'; touch(e); }
  },
});

/* ---------- one step ---------- */
const lin = V(), ang = V(), com = V(), fwd = V(), up = V(), lef = V(), up0 = V(), hub = V(), n = V(), n1 = V(), f0 = V(), s0 = V(), cp = V(), F = V(), gv = V(), v1 = V(), v2 = V(), f1 = V(), l1 = V(), q1 = Q(), q2 = Q(), RO = { x: 0, y: 0, z: 0 }, RD = { x: 0, y: 0, z: 0 }; let beam = null;
// how far it leans to its left, in radians
const leanOf = q => { f1.copy(Z).applyQuaternion(q); l1.crossVectors(Y, f1); if (l1.lengthSq() < 1e-4) return 0; l1.normalize(); v1.copy(Y).applyQuaternion(q); return Math.atan2(v1.dot(l1), v1.dot(v2.crossVectors(f1, l1))); };
const cast = (far, b) => { beam ||= new G.R.Ray(RO, RD); beam.origin = RO; beam.dir = RD; return G.phys.castRayAndGetNormal(beam, far, true, undefined, layers(LAYER.CAR, LAYER.GROUND | LAYER.CAR), undefined, b); };
const under = h => { const p = h.collider.parent(), u = p?.userData; return !p ? null : !p.isFixed() ? p : u?.body && !u.body.isFixed() ? u.body : null; };      // what the wheel stands on, if that can move
const ABOVE = .45, tyre = { x: 0, on: false, n: V(), body: null, p: V() };
function feel(e, z, dir) {                                             // one wheel: how far it is pushed in, on what, and where
  hub.set(0, R, z).applyQuaternion(e.q).add(e.p); RD.x = -up.x; RD.y = -up.y; RD.z = -up.z; const far = ABOVE + R + DROOP, look = o => { RO.x = hub.x + up.x * ABOVE + fwd.x * o; RO.y = hub.y + up.y * ABOVE + fwd.y * o; RO.z = hub.z + up.z * ABOVE + fwd.z * o; return cast(far, e.body); };
  const h = look(0); let c = h && h.timeOfImpact > .02 ? ABOVE + R - h.timeOfImpact : -9; tyre.body = h ? under(h) : null; if (h) tyre.n.set(h.normal.x, h.normal.y, h.normal.z); else tyre.n.copy(Y);
  const g = (G.height(hub.x + G.origin.x, hub.z + G.origin.z) - hub.y) / up.y + R; if (g > c + .2 && g < .5) { c = g; tyre.body = null; tyre.n.copy(Y); }      // the ground is a sheet: found again when it was missed
  if (dir) { const a = look(dir * .17); if (a && a.timeOfImpact > .02) { const k = ABOVE + R - a.timeOfImpact - .045; if (k > c) c = Math.min(k, c + .10); } }                                   // the front of the tyre feels a step before its middle does
  tyre.x = c + SAG; tyre.on = tyre.x > SAG - DROOP && c < R + .12 && tyre.n.dot(up) > .3; tyre.p.copy(hub).addScaledVector(up, c - R); return tyre;
}
function ridden(e) { const d = G.driver?.(e), c = e.cmd; if (d) { c.steer = clamp(+d.steer || 0, -1, 1); c.gas = e.state.on ? clamp(+d.gas || 0) : 0; c.brake = clamp(+d.brake || 0); c.hand = d.hand ? 1 : 0; } else c.steer = c.gas = c.brake = c.hand = 0; return d?.player || null; }
function step(e, dt) {
  const s = e.state, r = e.r, b = e.body, c = e.cmd, who = ridden(e), pair = !!seated(e, 1), any = who || pair; r.n++; if (s.on && total(s.tank) < .005) { s.on = false; s.tank.mix = {}; snd('engine_stall', e.p, .8, 1.3); touch(e); }
  if (s.dock) { r.v = 0; r.hit = 0; r.skid = 0; r.front = r.rear = 0; r.was.set(0, 0, 0); r.pv.set(0, 0, 0); r.fresh = 3; r.st = damp(r.st, c.steer, 8, dt); r.steer = any ? r.st * .55 : r.st * .55 + .28 * (1 - Math.abs(r.st)); engine(e, dt, 0, c.gas); return; }
  if (b.isSleeping()) { if (!any && !s.on) return; b.wakeUp(); } { const l = b.linvel(), a = b.angvel(), w = b.worldCom(); lin.set(l.x, l.y, l.z); ang.set(a.x, a.y, a.z); com.set(w.x, w.y, w.z); }
  fwd.copy(Z).applyQuaternion(e.q); up.copy(Y).applyQuaternion(e.q); lef.crossVectors(Y, fwd); if (s.down) return lying(e, dt); if (lef.lengthSq() < .02) lef.copy(X).applyQuaternion(e.q); lef.normalize(); up0.crossVectors(fwd, lef); if (up.dot(up0) < .2 && !any) { s.down = 1; touch(e); return; }
  /* wheels */ let N = 0, on1 = 0, tip = 0, spin = 0, surf = 'road', rail = false; n.set(0, 0, 0); gv.set(0, 0, 0); F.set(0, 0, 0); const dir = Math.abs(r.v) > 1 ? Math.sign(r.v) : 0;
  AXLE.forEach((z, i) => {
    const w = feel(e, z, dir); if (!w.on) { r[i ? 'rear' : 'front'] = -DROOP; return; } on1++; cp.copy(w.p).sub(com); v1.crossVectors(ang, cp).add(lin); if (w.body) { const o = w.body.velocityAtPoint(w.p); gv.x += o.x; gv.y += o.y; gv.z += o.z; v1.x -= o.x; v1.y -= o.y; v1.z -= o.z; spin += w.body.angvel().y; if (w.body.isKinematic()) rail = true; }
    const vn = -v1.dot(w.n), x = Math.min(w.x, TRAVEL + .1), hard = Math.max(0, x - TRAVEL); let f = K * x + K * 6 * hard + C * clamp(vn, -5, 5) * (vn < 0 ? 1.3 : 1); f = clamp(f, 0, M * G0 * 3.4) * clamp(w.n.dot(up0) + .15); N += f; n.addScaledVector(w.n, f + 1); F.addScaledVector(w.n, f); tip += v2.crossVectors(cp, v1.copy(w.n).multiplyScalar(f)).dot(lef); r[i ? 'rear' : 'front'] = Math.min(w.x, TRAVEL) - SAG; if (vn > 3 && !r.ground) snd('suspension_thump', w.p, clamp(vn / 8), 1.35);
    if (i) { surf = w.body || !G.surface ? 'road' : G.surface(w.p.x + G.origin.x, w.p.z + G.origin.z); r.at = (r.at || V()).copy(w.p); }
  });
  if (on1) { gv.divideScalar(on1); spin /= on1; n.normalize(); } else n.copy(Y); r.surf = surf; r.ground = on1; r.rail = rail;
  /* along and across the way it points */ f0.copy(fwd).addScaledVector(n, -fwd.dot(n)).normalize(); s0.crossVectors(n, f0); v1.copy(lin).sub(gv); const v = v1.dot(f0), vy = v1.dot(s0), sp = Math.abs(v), grip = (G.grip?.[surf] ?? .8) * 1.06, gf = -G0 * f0.y, gs = -G0 * s0.y; r.v = v; r.vs = Math.hypot(v, vy);
  r.st += clamp(c.steer - r.st, -1, 1) * Math.min(1, (c.steer ? lerp(7.5, 4.6, smooth(3, 28, sp)) : 9) * dt); r.gas = damp(r.gas, c.gas, 10, dt); let want = 0, limit = 1e9; const load = pair ? .84 : 1;
  const back = c.brake > .1 && c.gas < .1 && v < .7; r.brk = c.brake > .1 && !back || c.hand ? 1 : 0; const drive = engine(e, dt, v, r.gas);
  if (on1) {
    const drag = AIR * v * Math.abs(v) + clamp(v / .6, -1, 1) * (G.drag?.[surf] ?? .04) * (surf === 'road' || surf === 'bridge' ? 1.6 : 3.1) * G0; let a = drive * load * Math.min(1, grip * 1.5) - drag; a = Math.min(a, grip * G0 * .82);
    if (c.brake > .1 && !back) want += 9.2 * grip; if (c.hand) want += 4.6 * grip; if (!who) want += 3.2; else if (c.gas < .05 && s.on) want += .55; if (back && who) { a = clamp((-1.5 - v) * 4, -2.4, 2.4); want = 0; }
    if (want) { const stop = -(v + (a + gf) * dt) / dt; a += clamp(stop, -want, want); } if (!back && c.gas < .05 && sp < .45) a = clamp(-v / dt * .5, -6, 6) - gf;      // feet on the ground
    F.addScaledVector(f0, a * M); tip -= clamp(a + gf * .4, -9, 6) * M * .16;
    limit = grip * G0 * (c.hand && sp > 4 ? .5 : 1.12) * Math.min(1.3, N / (M * G0)); const need = -vy / dt * .42 - gs, side = clamp(need, -limit, limit); F.addScaledVector(s0, side * M); r.skid = damp(r.skid, (Math.abs(vy) > 1.1 ? clamp(Math.abs(vy) / 5) : 0) + (c.hand && sp > 3 ? .55 : 0) + (c.brake > .1 && !back && sp > 14 ? .12 : 0), 12, dt);
  } else r.skid = damp(r.skid, 0, 12, dt);
  /* turning and leaning */ const least = Math.max(sp, .4), hold = (7.4 * Math.min(1, grip * 1.05)) * (c.hand ? 1.25 : 1); let turn = Math.sign(v || 1) * r.st * Math.min(sp * .46, hold / least), yaw = ang.dot(up0); if (!on1) turn = yaw; r.yaw = yaw = damp(yaw, turn + spin, on1 ? 10 : .3, dt); if (sp < .3 && !c.steer) yaw = spin;
  const T1 = any ? clamp(Math.atan(v * (yaw - spin) / G0), -.72, .72) : sp > 1.5 ? 0 : STAND, lean = leanOf(e.q), roll = -clamp((T1 - lean) * 9.5, -4.5, 4.5); let nod = ang.dot(lef); nod *= Math.exp(-(on1 ? 1.2 : 1.6) * dt); if (!on1) nod += (fwd.y + clamp(-lin.y / (sp + 6), -.3, .5)) * 2.2 * dt; nod = clamp(nod, -5, 5);
  r.lean = lean; r.steer = damp(r.steer, any || sp > 1.5 ? r.st * lerp(.55, .05, smooth(1, 20, sp)) + clamp((yaw - spin) * .1, -.1, .1) : .3, 9, dt);
  ang.copy(fwd).multiplyScalar(roll).addScaledVector(up0, yaw).addScaledVector(lef, nod); b.setAngvel(ang, true); if (Number.isFinite(F.x + F.y + F.z + tip)) { b.applyImpulse(v1.copy(F).multiplyScalar(dt), true); b.applyTorqueImpulse(v2.copy(lef).multiplyScalar(tip * dt), true); }
  r.was.copy(lin).sub(gv); r.pv.copy(lin).addScaledVector(F, dt / M); r.pv.y -= G0 * dt; if (r.fresh > 0) r.fresh--;
  /* the way ahead: only with something in front it is followed between two steps */ if (r.n % 2 === 0) { let near = false; if (sp > 6) { RO.x = com.x; RO.y = com.y; RO.z = com.z; const k = 1 / lin.length(); RD.x = lin.x * k; RD.y = lin.y * k; RD.z = lin.z * k; near = !!cast(1.4 + sp * dt * 8, b); } if (near || r.soft) b.setSoftCcdPrediction(near ? sp * dt * 1.25 : 0); r.soft = near; }
  s.km += sp * dt / 1000; const quiet = !any && !s.on && !rail && on1 === 2 && r.vs < .05 && Math.abs(lin.y) < .14 && Math.abs(T1 - lean) < .02; r.still = quiet ? r.still + dt : 0; if (r.still > .8) { b.setLinvel(v1.set(0, 0, 0), false); b.setAngvel(v1, false); b.sleep(); r.v = 0; }
}
// gears by themselves: how hard it pulls now (m/s2)
function engine(e, dt, v, gas) {
  const s = e.state, r = e.r; if (!s.on) { r.rpm = damp(r.rpm, 0, 6, dt); s.gear = 1; return 0; } const sp = Math.abs(v), t = TOP[s.gear - 1] || TOP[0]; r.gearT -= dt; if ((r.fed ??= -1) < G.time) { r.fed = G.time + .5; const d = G.vehicles?.digest(BURNS, s.tank); r.power = d ? clamp(d.power * (1 - .5 * d.stutter), .25, 1.15) : 1; r.low = total(s.tank) < 1.2; }
  const change = d => { s.gear += d; r.gearT = .17; r.upT = G.time; snd('gear', e.p, .35, 1.15 + s.gear * .06); }; if (r.gearT < -.25 && r.ground) { if (sp > t * lerp(.56, .94, gas) && s.gear < TOP.length) change(1); else if (s.gear > 1 && sp < TOP[s.gear - 2] * lerp(.36, .70, gas) && G.time - (r.upT ?? -9) > .5) change(-1); }
  const free = lerp(IDLE, r.ground ? 4300 : 6900, gas), to = r.gearT > 0 ? Math.max(IDLE, MAX * sp / t * .8) : Math.max(sp < 5 || !r.ground ? free : IDLE, MAX * sp / t); r.rpm = damp(r.rpm, Math.min(to, MAX * 1.02), r.gearT > 0 ? 16 : 11, dt); const ls = SIP * (sp * dt / 1000) * (.55 + .6 * gas) + (.25 / 3600) * dt, all = total(s.tank); if (all > 0) for (const k in s.tank.mix) s.tank.mix[k] *= Math.max(0, 1 - ls * (G.fuelScale ?? 1) / all);
  if (r.gearT > 0) return 0; const k = sp / t; return gas * Math.min(PULL, POWER / Math.max(1, sp)) * (r.power ?? 1) * (k > 1 ? Math.max(0, 1 - (k - 1) * 8) : 1) * (.94 + .1 * smooth(.45, .8, k));
}
function lying(e, dt) {                                                // after a crash: just a heavy thing that slides and stays there
  const r = e.r, b = e.body, lean = leanOf(e.q); e.state.on && (e.state.on = false, touch(e)); engine(e, dt, 0, 0); r.v = 0; r.skid = r.brk = 0; r.vs = lin.length(); if (Math.abs(lean) < 1.2) { v1.copy(fwd).multiplyScalar(-(Math.sign(lean) || 1) * 2.6 - ang.dot(fwd)).multiplyScalar(.2); b.setAngvel(ang.add(v1), true); }
  const g = G.height(e.p.x + G.origin.x, e.p.z + G.origin.z); if (e.p.y < g - .25 && e.p.y > g - 6) { b.setTranslation({ x: e.p.x, y: g + .15, z: e.p.z }, true); b.setLinvel({ x: lin.x * .8, y: Math.max(0, lin.y), z: lin.z * .8 }, true); }
  if (lin.lengthSq() < .02 && ang.lengthSq() < .05) { if ((r.still += dt) > 1.5) b.sleep(); } else { r.still = 0; if (r.vs > 3 && Math.random() < .3) W.K.spark?.(e.p, lin.x * .4, 1, lin.z * .4); }
}
function upright(e) {                                                  // whoever sits down has picked it up first
  const f = v1.copy(Z).applyQuaternion(e.q).setY(0); if (f.lengthSq() < .01) f.set(0, 0, 1); q2.setFromAxisAngle(Y, Math.atan2(f.x, f.z)); const b = e.body, l = b.linvel(); RO.x = e.p.x; RO.y = e.p.y + 1; RO.z = e.p.z; RD.x = RD.z = 0; RD.y = -1; const h = cast(3, b), y = Math.max(h ? RO.y - h.timeOfImpact : -1e9, G.height(e.p.x + G.origin.x, e.p.z + G.origin.z)); e.state.down = 0; place(e, v2.set(e.p.x, y + .03, e.p.z), q2.clone()); b.setAngvel({ x: 0, y: 0, z: 0 }, true); b.setLinvel(l, true); e.r.pv.set(l.x, l.y, l.z); e.r.fresh = 4; snd('clank', e.p, .4, 1.3); touch(e);
}
on('sit', (p, e) => { if (e.kind !== 'motorbike') return; if (p === G.me) p.pitch = .10; if (G.host) { e.body?.wakeUp(); if (e.state.down) upright(e); } });
on('stand', (p, e) => { if (!G.host || e?.kind !== 'motorbike' || !p) return; p.body?.setTranslation(p.pos, true); if (e.state.horn) { e.state.horn = false; touch(e); } });      // put beside it at once: a body that travels there from the saddle in one step hits the bike at 60 m/s

/* ---------- hitting something ---------- */
function felt(e) {                                                     // right after the solver: what it lost in this step that nothing here asked for
  const r = e.r, s = e.state, b = e.body; if (s.dock || s.down || b.isSleeping() || !b.isEnabled()) { r.hit = 0; return; } if (r.fresh > 0) { r.hit = 0; return; } const l = b.linvel(), dx = l.x - r.pv.x, dz = l.z - r.pv.z, d = Math.hypot(dx, dz) + Math.max(0, l.y - r.pv.y - 9); r.hit = r.hit * .72 + d; if (d > .8 && r.hit === d) r.before = (r.before || V()).copy(r.was); if (r.hit < 1.6) { r.told = false; return; }
  if (!r.told && r.hit > 2.2) { r.told = true; emit('crash', e, r.hit, r.at ? r.at.clone() : e.p.clone(), r.foe && G.time - r.foe.t < .1 ? r.foe.e : null); } const on1 = [...G.players.values()].filter(p => p.seat?.to === e.id); if (r.hit < THROW) { if (r.hit > 7 && G.time > (r.sore || 0)) { r.sore = G.time + .8; for (const p of on1) emit('hurt', p, (r.hit - 6) * 2.5, 'fall'); } return; }
  const out = r.before || r.was, hard = r.hit; r.hit = 0; for (const p of on1) { emit('thrown', p, e, V(out.x * .45, 2 + hard * .08, out.z * .45)); if (!p.dead) emit('hurt', p, clamp((hard - 7) * 1.4, 6, 50), 'fall'); } if (on1.some(p => p.seat?.to === e.id)) return;      // nobody can be thrown: developer mode
  s.on = false; s.horn = false; s.down = Math.random() < .5 ? 1 : -1; v1.copy(Z).applyQuaternion(e.q).multiplyScalar(-s.down * 3.5); v1.y += (Math.random() - .5) * 3; b.setAngvel(v1, true); snd('engine_stall', e.p, .7, 1.3); emit('noise', e.p, .9, null); touch(e);
}
on('impact', (e, f, other) => { if (e.kind !== 'motorbike') return; if (other?.kind) e.r.foe = { e: other, t: G.time }; if (other?.sag && G.host && e.r.vs > 3.5 && G.time > (e.r.ran || 0)) { e.r.ran = G.time + .25; emit('crash', e, e.r.vs, other.p.clone(), other); } });
function brush(e) { const r = e.r; if (!(r.vs > 4)) return; for (const p of G.players.values()) if (!p.seat && !p.dead && !p.limp && !p.rung && (p.runT || 0) < G.time && p.pos.distanceToSquared(e.p) < 2.4) { v1.copy(p.pos).sub(e.p); if (v1.dot(r.was) < 0 || Math.abs(v1.y - .8) > 1) continue; p.runT = G.time + .8; emit('runOver', p, e, r.vs); } }

/* ---------- keys: turned into act() before player.js clears them ---------- */
const mine = () => { const p = G.me, e = p?.seat && get(p.seat.to); return e?.def.ride ? e : null; }; let horn = null;
system({ name: 'motorbike.keys', order: 5, frame() { const e = mine(), ok = e && G.me.seat.i === 0 && !input.owner; if (ok) { if (input.pressed('KeyB')) act(e, 'lights'); if (input.pressed('KeyN')) { act(e, 'horn'); horn = e; } } if (horn && (!ok || !input.held('KeyN'))) { if (!horn.gone) act(horn, 'hush'); horn = null; } } });
(G.handy ||= []).push((p, L, held, list) => { const e = mine(); if (!e || p.seat.i !== 0 || list.some(a => a.key === 'KeyE')) return; if (!e.state.on) list.push(total(e.state.tank) < .02 ? { id: 'dry', key: 'KeyE', icon: 'drop', text: 'The tank is empty', e, run() {} } : { id: 'start', key: 'KeyE', icon: 'turn', text: 'Start engine', hold: HOLD, e }); else if (Math.abs(e.r.v) < .4 && e.cmd.gas < .1 && G.time - (e.onAt || 0) > 6) list.push({ id: 'stop', key: 'KeyE', icon: 'turn', text: 'Stop engine', hold: HOLD, e }); });

/* ---------- what everybody sees and hears ---------- */
function hum(e, key, name, vol, pitch, load) { const L0 = e.r.loops, L = L0[key]; if (!(vol > .012)) { if (L && (L.h.set({ vol: 0 }), ++L.q > 90)) { L.h.stop(); delete L0[key]; } return; } if (L && L.name !== name) { L.h.stop(); delete L0[key]; } const l = L0[key] ||= { name, q: 0, h: G.sfx.loop(name, () => e.mesh.position) }; l.q = 0; l.h.set({ vol, pitch, load }); }
function view(e, dt) {
  const s = e.state, r = e.r, far = e.mesh.position.distanceTo(G.camera.position); if (!G.host) { const L = s.live, x = r.px || e.p; f1.copy(Z).applyQuaternion(e.q); r.v = damp(r.v, clamp(v1.copy(e.p).sub(x).dot(f1), -1, 1) / Math.max(dt, .004), 8, dt); r.px = (r.px || V()).copy(e.p); r.vs = Math.abs(r.v); r.rpm = damp(r.rpm, s.on ? L[0] : 0, 9, dt); r.steer = damp(r.steer, L[1], 10, dt); r.skid = L[2]; r.brk = L[3]; r.low = total(s.tank) < 1.2; r.ground = 2; if (s.dock) r.v = 0; r.at = (r.at || V()).set(0, 0, AXLE[1]).applyQuaternion(e.q).add(e.p); if (!s.on) r.gas = 0; }
  if (s.on && !r.wasOn) e.onAt = G.time; r.wasOn = s.on; if (far > 180) { for (const k in r.loops) { r.loops[k].h.stop(); delete r.loops[k]; } return; } const any = seated(e, 0) || seated(e, 1), kmh = Math.abs(r.v) * 3.6;
  r.pose ||= {}; Object.assign(r.pose, { steer: r.steer, front: damp(r.pose.front || 0, r.front, 25, dt), rear: damp(r.pose.rear || 0, r.rear, 25, dt), kmh, light: !!s.lights, brake: r.brk > 0, stand: any || s.down || kmh > 5 ? 0 : 1, low: r.low }); if (far < 90) e.mesh.userData.pose(dt, r.v, s.on, r.pose);
  const road = clamp(kmh / 110), rev = clamp((r.rpm - IDLE) / (MAX - IDLE), 0, 1.05), loose = r.surf && !['road', 'bridge', 'salt'].includes(r.surf); if (!G.host && e.r.at && (r.look = (r.look || 0) - dt) < 0) { r.look = .3; r.surf = G.surface?.(e.p.x + G.origin.x, e.p.z + G.origin.z); }
  hum(e, 'engine', 'engine_twostroke', s.on ? .42 + r.gas * .28 + rev * .1 : 0, .52 + 1.25 * rev, r.gas); hum(e, 'roll', loose ? 'tyres_loose' : 'tyres_road', r.ground ? road * .5 : 0, .75 + road, road); hum(e, 'skid', 'skid', r.skid * (loose ? .2 : .55), 1.15, 1); hum(e, 'horn', 'horn', s.horn ? .6 : 0, 1.55, 1);
  const puff = W.K.puff; if (!puff || far > 70) return; f1.copy(Z).applyQuaternion(e.mesh.quaternion); if (s.on && (r.fume = (r.fume || 0) - dt) < 0) { r.fume = lerp(.2, .07, r.gas); v1.set(...PIPE).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); puff(v1, -f1.x * 1.2, .4, -f1.z * 1.2, '#aeb2b8', .05, 1.1, .8, .10 + r.gas * .10); }
  if (r.ground && r.at && (loose && r.vs > 2.5 || r.skid > .3) && Math.random() < dt * Math.min(24, 4 + r.vs)) puff(r.at, (Math.random() - .5) * 1.2, .4 + Math.random() * .7, (Math.random() - .5) * 1.2, !loose ? '#d2cec6' : r.surf === 'snow' ? '#f0f3f5' : r.surf === 'mud' ? '#5d4a36' : '#c9ab7c', .22, 1.3, 1.3, .24);
}
system({ name: 'motorbike', order: 41,
  fixed(dt) { if (!G.host) return; for (const e of rides) { if (!e.body || e.mount || !e.body.isEnabled()) continue; if (!e.state.dock && !seated(e)) { let near = 1e9; for (const p of G.players.values()) near = Math.min(near, e.p.distanceToSquared(p.pos)); if (near > 260 * 260) { if (!e.body.isSleeping()) e.body.sleep(); continue; } } step(e, dt); } },
  after() { if (!G.host) return; for (const e of rides) { if (!e.body || e.mount) continue; felt(e); brush(e); const r = e.r, s = e.state; if (s.on && r.n % 30 === 0) emit('noise', e.p, .3 + r.gas * .3, e); if (r.n % 6 === 0) { const l = [Math.round(r.rpm / 20) * 20, +r.steer.toFixed(2), +r.skid.toFixed(1), r.brk]; if (l.some((v, i) => v !== s.live[i]) || s.on && r.n % 60 === 0) { s.live = l; touch(e); } } } },
});
system({ name: 'motorbike.view', order: 61, frame(dt) { for (const e of rides) view(e, dt); } });

/* ---------- found along the road: about one in eight kilometres, beside a house or a depot, never in the first two ----------
   Which place, is settled by the seed. It is put there when somebody comes near and the walls stand, once (G.save.rides) */
const EVERY = 8000, FIRST = 3200, SPREAD = 1900; let look = 0;
const whereabouts = i => { const r = rng(Math.floor(hash(i, G.seed, 7411) * 4294967295)); return { i, z: FIRST + i * EVERY + r() * SPREAD, r }; };
function found(i) { const w = whereabouts(i), l = (G.places?.plan(w.z, w.z + 2600) || []).filter(p => (p.kind === 'building' || p.kind === 'depot') && !p.on).sort((a, b) => a.z - b.z); return l[0] ? { ...w, p: l[0] } : null; }
function clear(x, z, yaw) {                                            // absolute; level ground, nothing in the way, nothing above it that it would stick in
  const at = V(x - G.origin.x, 0, z - G.origin.z), s = Math.sin(yaw), c = Math.cos(yaw); let y0 = 1e9, y1 = -1e9; for (const d of [0, .75, -.75]) { RO.x = at.x + s * d; RO.z = at.z + c * d; RO.y = G.height(x + s * d, z + c * d) + 2.4; RD.x = RD.z = 0; RD.y = -1; const h = cast(4, null); if (!h || h.normal.y < .96) return null; const y = RO.y - h.timeOfImpact; if (y > RO.y - 1.9) return null; y0 = Math.min(y0, y); y1 = Math.max(y1, y); } if (y1 - y0 > .16) return null; let free = true; at.y = y1;
  G.phys.intersectionsWithShape({ x: at.x, y: at.y + .85, z: at.z }, q1.setFromAxisAngle(Y, yaw), new G.R.Cuboid(.75, .7, 1.3), o => { if (!o.isSensor()) free = false; return free; }); return free ? at : null;
}
function park(w) {
  const { p, r } = w, side = Math.sign(p.x - G.roadX(p.z)) || 1; for (let k = 0; k < 60; k++) { const z = p.z + (r() - .5) * (14 + k * .5), rx = G.roadX(z), far = p.kind === 'depot' ? 7 + r() * 14 : lerp(5.4, Math.max(6.5, Math.abs(p.x - rx) - 2), r()), x = rx + side * far, yaw = side * PI / 2 + (r() - .5) * 1.6 + (r() < .5 ? PI : 0), at = Math.abs(G.road?.off?.(x, z) ?? far) > 4.9 && clear(x, z, yaw); if (at) { spawn('motorbike', { pos: [at.x, at.y + .02, at.z], rot: q1.setFromAxisAngle(Y, yaw).toArray(), state: { i: r() < .5 ? 0 : 1, km: 0, tank: { cap: CAP, mix: { petrol: +lerp(.9, 3.8, r()).toFixed(1) } } } }); return true; } } return false;
}
G.motorbike = { found, park, every: EVERY };
system({ name: 'motorbike.found', order: 70, fixed(dt) {
  if (!G.host || !G.places?.plan || !G.me || (look -= dt) > 0) return; look = 1; for (const p of G.players.values()) { const z = p.pos.z + G.origin.z; if (z < FIRST - 400) continue; for (let i = Math.max(0, Math.floor((z - FIRST - SPREAD - 3000) / EVERY)); i <= (z + 400 - FIRST) / EVERY; i++) {
    const done = (G.save ||= {}).rides ||= {}; if (done[i]) continue; const w = found(i), d = w ? Math.abs(w.p.z - z) : 1e9; if (!w || d > 135) continue; const live = G.places.live?.get(w.p.id), built = w.p.kind === 'depot' ? (G.depots?.values ? [...G.depots.values()] : G.depots || []).some(o => Math.abs((o.state?.z ?? o.p?.z + G.origin.z) - w.p.z) < 40) : (live?.stage || 0) >= 2 && !live.job && !live.grow; if (!built && d > 60) continue; done[i] = 1; park(w); } }
} });
