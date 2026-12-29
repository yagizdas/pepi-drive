// A toilet on four wheels for one. It burns droppings: put some in by hand (E), or stay seated and make some (X, needs.js, def.loo). Up to 100 km/h and nothing that holds anybody: a knock throws the rider off, a hard bend tips it over.
//   state { load: 0..CAP portions, on, down: lies on its side, live: [speed, steer, skid] for guests }     The host works it out, like motorbike.js. Model: src/art/throne.js
//   def.ride as for the motorbike (a seat in the open), but it is not in G.rides: that list has slots, a tank and lamps
import * as T from 'three';
import { G, LAYER, layers, define, get, touch, on, emit, act, system, place, spawn, remove } from '../core.js';
import { clamp, lerp, damp, smooth, PI } from '../lib.js';
import { input } from '../input.js';
import { seated, stand } from '../player.js';
import * as W from '../carwreck.js';
import { throne, WHEEL, AT, PIPES } from '../art/throne.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), X = V(1), Y = V(0, 1), Z = V(0, 0, 1), all = new Set(), snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch), G0 = 9.81;
const M = 105, SAG = .03, K = M * G0 / 4 / SAG, C = 2 * .45 * Math.sqrt(K * M / 4), TRAVEL = .09, TOP = 27.9, PULL = 5.2, POWER = 66, BASE = .84, THROW = 8.2;
export const CAP = 6, KM = 2.2;                                          // portions it holds, kilometres on one
const SEATS = [{ at: [0, 1.40, .0], drive: true, out: [.95, .35, -.05], ride: .02 }], dung = e => !!e && /poo|turd|dropping/i.test(e.kind);

define('throne', {
  ride: true, loo: true, layer: LAYER.CAR, mass: M, drag: 0, spin: .4, snd: 'metal', tags: ['nograb'], state: { load: 0, on: false, down: 0, km: 0, live: [0, 0, 0] }, model: () => throne(), seats: () => SEATS,
  shape: [{ t: 'box', w: .46, h: .12, d: 1.0, at: [0, .24, -.02], mass: M * .62, friction: .3 }, { t: 'box', w: .42, h: .66, d: .56, at: [0, .62, -.16], mass: M * .33, friction: .3 }, { t: 'box', w: .5, h: .08, d: .08, at: [0, 1.0, .40], mass: M * .05, friction: .3 }],
  bars(e, s, at, axis) { const g = e.mesh.userData.grips[s]; g.updateWorldMatrix(true, false); at.setFromMatrixPosition(g.matrixWorld); axis.set(s * .8, -.24, -.56).normalize().transformDirection(g.matrixWorld); },
  tame(q) { f1.copy(Z).applyQuaternion(q); l1.crossVectors(Y, f1); if (l1.lengthSq() < 1e-4) return; l1.normalize(); v1.copy(Y).applyQuaternion(q); q.premultiply(q1.setFromAxisAngle(f1, Math.atan2(v1.dot(l1), v1.y) * .5)); },
  spawned(e) { e.keep = true; e.r = { v: 0, vs: 0, st: 0, gas: 0, skid: 0, up: [0, 0, 0, 0], n: 0, hit: 0, still: 0, fresh: 6, push: new Map(), pv: V(), was: V(), loops: {}, next: 0 }; all.add(e); }, removed(e) { all.delete(e); for (const k in e.r.loops) e.r.loops[k].h.stop(); },
  actions(e, p, held) { if (p.seat) return []; if (dung(held)) return [e.state.load > CAP - .5 ? { id: 'full', icon: 'drop', text: 'The tank is full', run() {} } : { id: 'feed', icon: 'drop', text: 'Put it in the tank' }]; return held ? [] : [{ id: 'pushing', icon: 'turn', run() {} }]; },
  act(e, id, p, arg) {
    const s = e.state, mine = p?.seat?.to === e.id; e.body?.wakeUp();
    if (id === 'push' && !mine && p) { if (arg) { const o = e.r.push.get(p.id); e.r.push.set(p.id, { t: o?.t || 0, d: arg, at: G.time }); } else e.r.push.delete(p.id); }
    if (id === 'feed') { const h = get(p?.held); if (!dung(h) || s.load > CAP - .5) return; p.held = null; h.holder = null; remove(h); feed(e, 1); } if (!mine) return;
    if (id === 'start' && !s.on) { if (s.load < .01) return void snd('starter', e.p, .5, 1.3); s.on = true; snd('fart', e.p, 1, .55); snd('engine_catch', e.p, .5, 1.5); emit('noise', e.p, .5, null); touch(e); } if (id === 'stop' && s.on) { s.on = false; snd('switch', e.p, .4); touch(e); } if (id === 'horn') { snd('fart', e.p, 1, .42 + Math.random() * .16); snd('splash', e.p, .5, 1.2); emit('noise', e.p, .6, p); }
  },
});
const feed = (e, n) => { e.state.load = Math.min(CAP, e.state.load + n); snd('plop', e.p, 1, .8); snd('squish', e.p, .7); touch(e); };
on('pooped', p => { const e = G.host && p?.seat && get(p.seat.to); if (e?.kind === 'throne') feed(e, 2); });

const lin = V(), ang = V(), com = V(), fwd = V(), up = V(), lef = V(), hub = V(), n = V(), f0 = V(), s0 = V(), F = V(), Tq = V(), cp = V(), gv = V(), v1 = V(), v2 = V(), f1 = V(), l1 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), RO = { x: 0, y: 0, z: 0 }, RD = { x: 0, y: -1, z: 0 }; let beam = null;
const cast = (far, b) => { beam ||= new G.R.Ray(RO, RD); beam.origin = RO; beam.dir = RD; return G.phys.castRayAndGetNormal(beam, far, true, undefined, layers(LAYER.CAR, LAYER.GROUND | LAYER.CAR), undefined, b); };
const stood = h => { const p = h.collider.parent(), u = p?.userData; return !p ? null : !p.isFixed() ? p : u?.body && !u.body.isFixed() ? u.body : null; };
function step(e, dt) {
  const s = e.state, r = e.r, b = e.body, d = G.driver?.(e), who = d?.player, steer = clamp(+d?.steer || 0, -1, 1), gas = s.on ? clamp(+d?.gas || 0) : 0, stop = clamp(+d?.brake || 0), hand = d?.hand ? 1 : 0, arm = shoved(e, who, dt); r.n++; if (s.on && s.load < .004) { s.on = false; s.load = 0; snd('engine_stall', e.p, .8, 1.4); snd('fart', e.p, .9, 1.4); touch(e); }
  if (b.isSleeping()) { if (!who && !arm) return; b.wakeUp(); } { const l = b.linvel(), a = b.angvel(), w = b.worldCom(); lin.set(l.x, l.y, l.z); ang.set(a.x, a.y, a.z); com.set(w.x, w.y, w.z); }
  fwd.copy(Z).applyQuaternion(e.q); up.copy(Y).applyQuaternion(e.q); lef.copy(X).applyQuaternion(e.q);
  if (!s.down && up.y < .42) { off(e, Math.max(r.vs, 3)); s.down = 1; s.on = false; snd('crash_small', e.p, .7, 1.3); touch(e); } if (s.down) { r.v = r.skid = 0; r.vs = lin.length(); if (arm && r.vs < 2 && r.shove > .6) { r.push.clear(); upright(e); } r.was.copy(lin); r.fresh = 4; if (lin.lengthSq() < .02 && ang.lengthSq() < .05) { if ((r.still += dt) > 1.5) b.sleep(); } else r.still = 0; return; }
  let N = 0, on1 = 0, surf = 'road'; n.set(0, 0, 0); F.set(0, 0, 0); Tq.set(0, 0, 0); gv.set(0, 0, 0); const dir = Math.abs(r.v) > 1 ? Math.sign(r.v) : 0;
  AT.forEach(([x, z], i) => {
    hub.set(x, WHEEL, z).applyQuaternion(e.q).add(e.p); RD.x = -up.x; RD.y = -up.y; RD.z = -up.z; const look = o => { RO.x = hub.x + up.x * .4 + fwd.x * o; RO.y = hub.y + up.y * .4 + fwd.y * o; RO.z = hub.z + up.z * .4 + fwd.z * o; return cast(.4 + WHEEL + SAG + .04, b); }, h = look(0); let c = h && h.timeOfImpact > .02 ? .4 + WHEEL - h.timeOfImpact : -9; const o = h && stood(h); v2.copy(h ? h.normal : Y);
    const g = (G.height(hub.x + G.origin.x, hub.z + G.origin.z) - hub.y) / up.y + WHEEL; if (g > c + .15 && g < .4) { c = g; v2.copy(Y); } if (dir) { const a = look(dir * .10); if (a && a.timeOfImpact > .02) { const k = .4 + WHEEL - a.timeOfImpact - .03; if (k > c) c = Math.min(k, c + .07); } }
    const on2 = c > -SAG - .04 && v2.dot(up) > .3; r.up[i] = damp(r.up[i], on2 ? clamp(c, -SAG, TRAVEL) : -SAG, 30, dt); if (!on2) return; on1++; cp.copy(hub).addScaledVector(up, c - WHEEL).sub(com); v1.crossVectors(ang, cp).add(lin); if (o) { const q = o.velocityAtPoint(hub); gv.x += q.x; gv.y += q.y; gv.z += q.z; v1.x -= q.x; v1.y -= q.y; v1.z -= q.z; }
    const vn = -v1.dot(v2), y = c + SAG, f = clamp(K * Math.min(y, TRAVEL + SAG) + K * 5 * Math.max(0, y - TRAVEL - SAG) + C * clamp(vn, -4, 4), 0, M * G0 * 2); N += f; n.addScaledVector(v2, f + 1); F.addScaledVector(v2, f); Tq.add(v1.copy(v2).multiplyScalar(f).crossVectors(cp, v1)); if (!i) surf = o || !G.surface || G.grit?.(hub.x + G.origin.x, hub.z + G.origin.z) ? 'road' : G.surface(hub.x + G.origin.x, hub.z + G.origin.z);
  });
  if (on1) { gv.divideScalar(on1); n.normalize(); } else n.copy(Y); r.ground = on1; r.surf = surf; f0.copy(fwd).addScaledVector(n, -fwd.dot(n)).normalize(); s0.crossVectors(n, f0); v1.copy(lin).sub(gv); const v = v1.dot(f0), vy = v1.dot(s0), sp = Math.abs(v), grip = (G.grip?.[surf] ?? .8) * .98, gf = -G0 * f0.y; r.v = v; r.vs = Math.hypot(v, vy);
  r.st += clamp(steer - r.st, -1, 1) * Math.min(1, (steer ? lerp(8, 4, smooth(4, 25, sp)) : 9) * dt); r.gas = damp(r.gas, gas, 9, dt); const yaw0 = ang.dot(n);
  if (on1 > 1) {
    const loose = surf === 'road' || surf === 'bridge' ? 1 : 2.4; let a = r.gas * Math.min(PULL, POWER / Math.max(1, sp)) * clamp((TOP - v) * .8) - .0009 * v * sp - clamp(v / .5, -1, 1) * (G.drag?.[surf] ?? .04) * loose * G0; const back = stop > .1 && gas < .1 && v < .6; let want = (stop > .1 && !back ? 6.4 * grip : 0) + (hand ? 5 * grip : 0) + (!who ? 2.4 : gas < .05 ? .5 : 0);
    if (arm) { a = clamp((1.8 * arm.along - v) * 6, -4, 4) - gf; want = 0; } if (back && who) { a = clamp((-1.8 - v) * 4, -3, 3); want = 0; } if (want) a += clamp(-(v + (a + gf) * dt) / dt, -want, want); if (!back && !arm && gas < .05 && sp < .4) a = clamp(-v / dt * .5, -6, 6) - gf;
    const load = Math.min(1.2, N / (M * G0)), lim = grip * G0 * (hand && sp > 4 ? .5 : 1) * load, side = clamp(-vy / dt * .4 + G0 * s0.y, -lim, lim); F.addScaledVector(f0, a * M * Math.min(1, load)).addScaledVector(s0, side * M); Tq.addScaledVector(fwd, side * M * .33).addScaledVector(lef, -clamp(a, -7, 5) * M * .13);
    r.skid = damp(r.skid, (Math.abs(vy) > 1.2 ? clamp(Math.abs(vy) / 5) : 0) + (hand && sp > 3 ? .5 : 0), 12, dt); const wob = sp > 18 ? Math.sin(G.time * 17) * (sp - 18) * .012 : 0, hold = grip * G0 * .92 / Math.max(sp, .5), turn = arm ? clamp(arm.across * 2, -1.5, 1.5) : clamp(v * Math.tan(r.st * lerp(.62, .10, smooth(2, 26, sp))) / BASE, -hold, hold) + wob, dy = clamp(turn - yaw0, -40 * dt, 40 * dt); b.setAngvel(v2.copy(ang).addScaledVector(n, dy), true);
  } else r.skid = damp(r.skid, 0, 10, dt);
  if (Number.isFinite(F.x + F.y + F.z + Tq.x + Tq.y + Tq.z)) { b.applyImpulse(v1.copy(F).multiplyScalar(dt), true); b.applyTorqueImpulse(v2.copy(Tq).multiplyScalar(dt), true); }
  if (s.on) { const use = (sp / 1000 / KM * (.6 + .5 * r.gas) + .0004) * dt; s.load = Math.max(0, s.load - use); } s.km += sp * dt / 1000; r.was.copy(lin).sub(gv); r.pv.copy(lin).addScaledVector(F, dt / M); r.pv.y -= G0 * dt; if (r.fresh > 0) r.fresh--; b.setSoftCcdPrediction?.(sp > 8 ? sp * dt * 1.2 : 0);
  const quiet = !who && !arm && !s.on && on1 > 2 && r.vs < .05 && Math.abs(lin.y) < .1; r.still = quiet ? r.still + dt : 0; if (r.still > .8) { b.setLinvel(v1.set(0, 0, 0), false); b.setAngvel(v1, false); b.sleep(); r.v = 0; }
}
function shoved(e, who, dt) { const r = e.r; let x = 0, z = 0, k = 0; for (const [id, o] of r.push) { const p = G.players.get(id); if (G.time - o.at > .4 || !p || p.dead || p.seat || p.pos.distanceToSquared(e.p) > 9) { r.push.delete(id); continue; } o.t += dt; x += o.d[0]; z += o.d[2]; k = Math.max(k, o.t); } if (!k || who) return null; r.shove = k; f1.copy(Z).applyQuaternion(e.q).setY(0).normalize(); const l = Math.hypot(x, z) || 1; x /= l; z /= l; const along = f1.x * x + f1.z * z; return { along: Math.abs(along) < .2 ? 0 : along, across: (f1.z * x - f1.x * z) * (along < 0 ? -1 : 1) }; }
function off(e, sp) { const p = seated(e, 0); if (!p) return; if (sp > 3) { emit('thrown', p, e, V(e.r.was.x * .8, 1.6 + sp * .06, e.r.was.z * .8)); if (!p.dead) emit('hurt', p, clamp((sp - 2) * 2.1, 3, 60), 'fall'); } if (p.seat?.to === e.id) stand(p); }
function upright(e) { const f = v1.copy(Z).applyQuaternion(e.q).setY(0); if (f.lengthSq() < .01) f.set(0, 0, 1); q2.setFromAxisAngle(Y, Math.atan2(f.x, f.z)); RO.x = e.p.x; RO.y = e.p.y + 1; RO.z = e.p.z; RD.x = RD.z = 0; RD.y = -1; const h = cast(3, e.body), y = Math.max(h ? RO.y - h.timeOfImpact : -1e9, G.height(e.p.x + G.origin.x, e.p.z + G.origin.z)); e.state.down = 0; place(e, v2.set(e.p.x, y + .03, e.p.z), q2.clone()); e.body.setAngvel({ x: 0, y: 0, z: 0 }, true); e.body.setLinvel({ x: 0, y: 0, z: 0 }, true); e.r.fresh = 5; snd('clank', e.p, .4, 1.4); touch(e); }
on('sit', (p, e) => { if (e.kind !== 'throne') return; if (p === G.me) p.pitch = .06; if (G.host) { e.body?.wakeUp(); if (e.state.down) upright(e); } }); on('stand', (p, e) => { if (G.host && e?.kind === 'throne' && p) p.body?.setTranslation(p.pos, true); });
// right after the solver: what it lost in this step that nothing here asked for
function felt(e) { const r = e.r, b = e.body; if (e.state.down || b.isSleeping() || !b.isEnabled() || r.fresh > 0) { r.hit = 0; return; } const l = b.linvel(), d = Math.hypot(l.x - r.pv.x, l.z - r.pv.z); r.hit = r.hit * .72 + d; if (r.hit < 1.6) { r.told = false; return; } if (!r.told && r.hit > 2.2) { r.told = true; emit('crash', e, r.hit, e.p.clone(), r.foe && G.time - r.foe.t < .1 ? r.foe.e : null); } if (r.hit < THROW) return; const k = r.hit; r.hit = 0; off(e, k + 3); if (e.state.on) { e.state.on = false; snd('engine_stall', e.p, .7, 1.4); } emit('noise', e.p, .9, null); touch(e); }
on('impact', (e, f, other) => { if (e.kind !== 'throne') return; if (other?.kind) e.r.foe = { e: other, t: G.time }; if (other?.sag && G.host && e.r.vs > 3.5 && G.time > (e.r.ran || 0)) { e.r.ran = G.time + .25; emit('crash', e, e.r.vs, other.p.clone(), other); } });
function brush(e) { const r = e.r; if (!(r.vs > 4)) return; for (const p of G.players.values()) if (!p.seat && !p.dead && !p.limp && !p.rung && (p.runT || 0) < G.time && p.pos.distanceToSquared(e.p) < 2) { v1.copy(p.pos).sub(e.p); if (v1.dot(r.was) < 0 || Math.abs(v1.y - .8) > 1) continue; p.runT = G.time + .8; emit('runOver', p, e, r.vs); } }

const mine = () => { const p = G.me, e = p?.seat && get(p.seat.to); return e?.kind === 'throne' ? e : null; };
system({ name: 'throne.keys', order: 5, frame() { const e = mine(); if (e && !input.owner && input.pressed('KeyN')) act(e, 'horn'); } });
(G.handy ||= []).push((p, L, held, list) => { const e = mine(); if (!e || list.some(a => a.key === 'KeyE')) return; const s = e.state; if (s.load < CAP - 1 && p.needs?.poop > 12 && !list.some(a => a.key === 'KeyX')) list.push({ id: 'dry', key: 'KeyX', icon: 'drop', text: 'Fill the tank yourself', e, run() {} }); if (!s.on) list.push(s.load < .01 ? { id: 'dry', key: 'KeyE', icon: 'drop', text: 'The tank is empty. It runs on droppings', e, run() {} } : { id: 'start', key: 'KeyE', icon: 'turn', text: 'Start engine', hold: .45, e }); else if (Math.abs(e.r.v) < .4 && G.time - (e.onAt || 0) > 6) list.push({ id: 'stop', key: 'KeyE', icon: 'turn', text: 'Stop engine', hold: .45, e }); });

function hum(e, key, name, vol, pitch) { const L0 = e.r.loops, L = L0[key]; if (!(vol > .012)) { if (L && (L.h.set({ vol: 0 }), ++L.q > 90)) { L.h.stop(); delete L0[key]; } return; } const l = L0[key] ||= { q: 0, h: G.sfx.loop(name, () => e.mesh.position) }; l.q = 0; l.h.set({ vol, pitch, load: e.r.gas }); }
function view(e, dt) {
  const s = e.state, r = e.r, far = e.mesh.position.distanceTo(G.camera.position); if (!G.host) { r.v = damp(r.v, s.live[0], 8, dt); r.st = damp(r.st, s.live[1], 10, dt); r.skid = s.live[2]; r.vs = Math.abs(r.v); r.ground = 4; r.gas = s.on && r.v > 1 ? .7 : 0; } if (s.on && !r.wasOn) e.onAt = G.time; r.wasOn = s.on; if (far > 160) { for (const k in r.loops) { r.loops[k].h.stop(); delete r.loops[k]; } return; }
  const sp = Math.abs(r.v), k = clamp(sp / TOP); if (far < 90) { e.mesh.userData.pose(dt, r.v, s.on, { steer: r.st * lerp(.5, .1, smooth(2, 26, sp)), load: s.load / CAP, up: r.up, shake: smooth(.6, 1, k) }); e.mesh.updateMatrixWorld(); }
  hum(e, 'engine', 'engine_mower', s.on ? .34 + r.gas * .3 : 0, .7 + k * 1.1 + r.gas * .15); hum(e, 'roll', 'tyres_road', r.ground ? k * .6 : 0, .9 + k); hum(e, 'skid', 'skid', r.skid * .5, 1.35);
  if (!s.on || far > 70) return; if ((r.next -= dt * (.5 + r.gas + k)) < 0) { r.next = .5 + Math.random() * 1.6; snd('fart', e.mesh.position, .35 + r.gas * .4, .6 + k * .9 + Math.random() * .35); r.puff = .18; } r.puff = (r.puff || 0) - dt; if ((r.fume = (r.fume || 0) - dt) < 0) { r.fume = r.puff > 0 ? .03 : lerp(.16, .06, r.gas); f1.copy(Z).applyQuaternion(e.mesh.quaternion); for (const o of PIPES) { v1.set(...o).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); W.K.puff?.(v1, -f1.x * 1.1, 1.1, -f1.z * 1.1, r.puff > 0 ? '#6f5a2c' : '#8a7c58', .05, 1.2, .9, .16 + r.gas * .1); } }
}
system({ name: 'throne', order: 41,
  fixed(dt) { if (!G.host) return; for (const e of all) { if (!e.body || e.mount || !e.body.isEnabled()) continue; if (!seated(e)) { let near = 1e9; for (const p of G.players.values()) near = Math.min(near, e.p.distanceToSquared(p.pos)); if (near > 67600) { if (!e.body.isSleeping()) e.body.sleep(); continue; } } step(e, dt); } },
  after() { if (!G.host) return; for (const e of all) { if (!e.body || e.mount) continue; felt(e); brush(e); const r = e.r, s = e.state; if (s.on && r.n % 30 === 0) emit('noise', e.p, .3 + r.gas * .3, e); if (r.n % 6 === 0) { const l = [+r.v.toFixed(1), +r.st.toFixed(1), +r.skid.toFixed(1)]; if (l.some((v, i) => v !== s.live[i]) || s.on && r.n % 60 === 0) { s.live = l; touch(e); } } } } });
system({ name: 'throne.view', order: 61, frame(dt) { for (const e of all) view(e, dt); } });
// where it stands: like the motorbike, further apart and never beside one
G.motorbike.also({ key: 'thrones', every: 14000, first: 5400, spread: 5000, salt: 6203, make: (at, rot, r) => spawn('throne', { pos: at, rot, state: { load: +lerp(1, 2.5, r()).toFixed(2) } }) });
