// The show pit and what comes out of it. A rare place by the road (YARDS.tvpit in art/services.js): a hole with a board over it that says FOR SHOW. Five televisions in the hole, and the board changes its mind, the lids fall open and a long black car comes up on a platform.
//   'showpit'   state { ready: open, t0: when it opened, left: 0 once the car has been set free, n: televisions in it now }. ready and left are kept with the place
//   'showlift'  the platform. It looks at its pit for everything; until it is up it only carries a picture of the car
//   car 'limo'  (cardata.js) armour: a fifth of every blow gets through. missile: its bomb button (sos.js asks G.limo) counts three, throws everybody out and
//   'longhalf'  takes its place: state { t: when, parts, paint, to: 'm' the big machine | [x, z] metres on the road's own scale, out: who sat in it, done }. Two halves roll apart, the missile stands up, flies and hits. The halves stay where they are and never drive again
// The hit at the machine is the same blast as the bomb's (sos.js, m: 'end'); one that went nowhere is that blast without a machine (free).
import * as T from 'three';
import { G, STEP, LAYER, define, spawn, remove, unmount, place, emit, touch, system, on, get } from '../core.js';
import { clamp, lerp, smooth } from '../lib.js';
import { stand } from '../player.js';
import { CARS } from '../cardata.js';
import * as A from '../art/limo.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c1 = V(), c1q = new T.Quaternion(), UP = V(0, 1, 0), P = A.PIT, D = A.SHOW, snd = (n, p, vol = .8, k = 1) => G.sfx.play(n, p, vol, k), say = (t, s) => G.tell?.(t, s), rnd = (x, y) => x + Math.random() * (y - x), ground = (x, z) => G.height(x + G.origin.x, z + G.origin.z), eased = k => k * k * (3 - 2 * k);

/* ================= the pit ================= */
const OPEN = { wait: 1.6, lids: 1.5, from: 3.4, t: 9 }, since = e => !e?.state.ready ? -1 : e.state.t0 === undefined ? 1e3 : G.time - e.state.t0, risen = e => { const t = since(e); return t < 0 ? 0 : clamp((t - OPEN.from) / OPEN.t); };
const local = (e, p, o) => o.copy(p).sub(e.p).applyQuaternion(c1q.copy(e.q).invert()), isTV = o => o.kind === 'tv' || o.kind === 'furn' && o.state.f === 'real' && o.state.a?.[0] === 'Television_01' || o.kind === 'furn' && o.state.f === 'Television_01', inHole = (e, p) => { local(e, p, a); return Math.abs(a.x) < P.w + .1 && Math.abs(a.z) < P.l + .1 && a.y < .1 && a.y > -P.lid - .6; };
// The real ground is a hollow under the slab. Who was there before the slab stood (a loaded trip) has fallen into it: the height they belong at, or null
function under(e, p) { local(e, p, b); const X = Math.abs(b.x), Z = Math.abs(b.z); if (X > P.deck || Z > P.deck) return null; const hole = X < P.w && Z < P.l || b.x > 0 && b.x < P.step.x && Z < P.step.z, g = !hole ? 0 : e.state.ready && since(e) > OPEN.from ? lerp(-P.d, 0, eased(risen(e))) : -P.lid; return b.y < (hole ? g - .35 : -1.3) ? e.p.y + g : null; }
define('showpit', { fixed: true, nosave: true, layer: LAYER.GROUND, tags: ['nograb', 'notug'], state: { ready: 0, left: 1, n: 0 }, model: () => A.showpit(), shape: [{ t: 'box', w: P.w * 2, h: .12, d: P.l * 2, at: [0, -P.lid - .06, 0], friction: .9 }],
  step(e) {
    const s = e.state, shut = !s.ready || since(e) < OPEN.wait; if (e.body.numColliders() && e.solid !== shut) e.body.collider(0).setEnabled(e.solid = shut); if ((e.look = (e.look || 0) - STEP) > 0) return; e.look = .4;
    const near = [...G.players.values()].some(p => p.pos.distanceToSquared(e.p) < 90 * 90); if (!near) return; const tvs = [];
    for (const o of G.ents.values()) { if (!o.body || o.mount || o.holder || o.def.fixed || o === e || o.hang || Math.abs(o.p.x - e.p.x) + Math.abs(o.p.z - e.p.z) > P.deck * 2) continue; const h = under(e, o.p); if (h !== null && o.kind !== 'showlift') { place(o, a.copy(o.p).setY(h + (o.def.parts ? .9 : .5)).clone()); o.body.setLinvel({ x: 0, y: 0, z: 0 }, true); } if (!s.ready && isTV(o) && inHole(e, o.p)) tvs.push(o); }
    if (s.ready) return; if (tvs.length !== s.n) { s.n = tvs.length; touch(e); } if (tvs.length < P.need) { e.full = 0; return; } if ((e.full = (e.full || 0) + .4) < 1.2) return;
    s.ready = 1; s.t0 = +G.time.toFixed(2); s.n = P.need; touch(e); for (const o of tvs) remove(o); emit('noise', e.p, 1, null);
  },
  view(e, dt) {
    const s = e.state, t = since(e), u = e.mesh.userData, m = G.me, open = t > 1.1; if (e.n0 !== s.n) { if (e.n0 !== undefined && s.n > e.n0) { snd('switch', e.p, 1, .7 + s.n * .12); snd('neon', e.p, .5, 1); } e.n0 = s.n; } u.bulbs.forEach((l, i) => { const lit = t < 0 ? i < s.n : t < 4 ? Math.sin(G.time * 22 + i) > 0 : t < 14 ? Math.sin(G.time * 7 - i * 1.2) > 0 : true; l.on.visible = lit; l.off.visible = !lit; });
    const other = t > 0 && t < 1.4 ? Math.sin(t * 34) + t * 1.4 > .9 : open; u.A.visible = !other; u.B.visible = other; const k = t < 0 ? 0 : eased(clamp((t - OPEN.wait) / OPEN.lids)); u.lids[0].rotation.z = -k * 1.55; u.lids[1].rotation.z = k * 1.55;
    if (t >= 0 && t < 30) { const once = (n, at, f) => { if (t > at && !(e.did ||= {})[n]) { e.did[n] = 1; if (t < at + 2) f(); } }; once('a', 0, () => { snd('robot_alarm', e.p, 1, .6); snd('alarm', e.p, .8, .7); }); once('b', OPEN.wait, () => { snd('steamPuff', e.p, 1, .6); snd('crash_big', e.p, .8, .5); for (let i = -4; i <= 4; i += 2) G.cargo?.puff(b.set(0, -P.lid, i).applyQuaternion(e.q).add(e.p).clone(), 7, { c: ['#cdbf9f', '#a99a7d', '#dcd2ba'], size: .30, up: 1.2, speed: 1.4, wide: .9, life: 2.4, grow: 1.6 }); }); once('c', OPEN.from, () => snd('winch', e.p, 1, .6)); once('d', OPEN.from + OPEN.t, () => { snd('crash_big', e.p, .6, .5); snd('steamPuff', e.p, 1, .8); }); }
    if (!m || m.dead) return; if (!m.seat) { let h = under(e, m.pos); if (h === null && t > OPEN.wait - .5 && t < OPEN.from + OPEN.t) { local(e, m.pos, b); if (Math.abs(b.x) < P.w + .05 && Math.abs(b.z) < P.l + .05 && b.y < 1) { a.set(-P.w - .9, 0, b.z).applyQuaternion(e.q).add(e.p); m.pos.x = a.x; m.pos.z = a.z; h = e.p.y + .05; } } if (h !== null) { m.pos.y = h + 1; m.vel.set(0, 0, 0); m.body?.setNextKinematicTranslation(m.pos); } }
  } });
const pitOf = e => { if (e.pit && !e.pit.gone) return e.pit; for (const o of G.ents.values()) if (o.kind === 'showpit' && Math.hypot(o.p.x - e.p.x, o.p.z - e.p.z) < 3) return e.pit = o; return null; };
define('showlift', { nosave: true, layer: LAYER.GROUND, mass: 6000, tags: ['nograb', 'notug'], state: {}, model: () => A.showlift(), shape: [{ t: 'box', w: P.w * 2 + .1, h: .24, d: P.l * 2 + .1, at: [0, -.12, 0], friction: .9 }, { t: 'box', w: 1.9, h: 1.3, d: 7.4, at: [0, .9, 0] }],
  spawned(e) { e.low = e.p.y; if (!G.host) return; e.body.setBodyType(G.R.RigidBodyType.KinematicPositionBased, true); const s = pitOf(e); if (s?.state.ready) place(e, a.copy(e.p).setY(e.low + P.d).clone()); },
  step(e) {
    const s = pitOf(e); if (!s) return; const k = risen(s), y = s.p.y - P.d + P.d * eased(k), here = !!s.state.left; if (e.body.numColliders() > 1 && e.solid !== here) e.body.collider(1).setEnabled(e.solid = here); if (Math.abs(y - e.p.y) > 1e-4) e.body.setNextKinematicTranslation({ x: e.p.x, y, z: e.p.z });
    if (k < 1 || !here || since(s) < OPEN.from + OPEN.t + .4) return; s.state.left = 0; touch(s); e.body.collider(1)?.setEnabled(e.solid = false); b.set(0, 0, 1).applyQuaternion(e.q); const c = CARS.limo; G.spawnCar('limo', { pos: [e.p.x, s.p.y + .05, e.p.z], yaw: Math.atan2(b.x, b.z), wear: 0, fuel: c.tank * .95, charge: 1 });
  },
  view(e, dt) { const s = pitOf(e); if (!s) return; const k = risen(s), here = !!s.state.left, go = k > 0 && k < 1; for (const l of e.mesh.userData.legs) l.scale.y = Math.max(.05, P.d * eased(k)); if (here && !e.car && s.state.ready) { e.car = A.whole(); e.mesh.add(e.car); } if (e.car) e.car.visible = here; if (go && !e.hum) e.hum = G.sfx.loop('machine', () => e.p); if (e.hum) { if (go) { e.hum.set({ vol: 1, pitch: .55 }); if (Math.random() < .25) G.cargo?.puff(b.set(rnd(-1, 1) > 0 ? 1.7 : -1.7, .1, rnd(-4, 4)).applyQuaternion(e.q).add(e.p).clone(), 1, { c: '#e9e4d6', size: .16, up: 1, speed: .3, life: 1.4, grow: 1.6 }); } else { e.hum.stop(); e.hum = null; } } },
  removed(e) { e.hum?.stop(); } });

/* ================= its button ================= */
const REACH = 560, COUNT = 3, OPENS = { part: [.4, 3.1], up: [3.2, 5.6], fire: 6.0, go: 6.9, fly: 6.6 }, HIT = OPENS.go + OPENS.fly;
const boss = () => G.edge?.dead ? null : G.colossus?.e || G.goal?.paver, far = c => { const m = boss(); return m ? m.p.distanceTo(c.p) : 1e9; }, has = c => !!CARS[c?.state.body]?.missile && !c.state.show, slow = c => { const l = c.body?.linvel(); return !l || Math.hypot(l.x, l.y, l.z) < 2.5; };
let sure = 0; const LABEL = 'Press the bomb button';
// what sos.js puts under the hand instead of its own
function hint(p, c) { if (c.state.show) return null; if (!slow(c)) return { key: 'KeyE', icon: 'hand', text: LABEL, id: 'show0', e: c, hold: .5, run() { snd('robot_no', c.p, .4); say('Stop first.', 3); } }; if (far(c) > REACH && G.time > sure) return { key: 'KeyE', icon: 'hand', hold: 1.1, text: LABEL, id: 'show1', e: c, run() { sure = G.time + 12; snd('robot_no', c.p, .4); say('Nothing worth it within 500 metres.<br>It works only once. Press again to do it anyway.', 8); } }; return { key: 'KeyE', icon: 'hand', hold: 1.1, text: LABEL, e: c, id: 'show' }; }
function fire(c) { if (!G.host || !has(c) || !slow(c)) return false; c.state.show = +G.time.toFixed(2); c.state.on = false; c.state.park = true; touch(c); emit('noise', c.p, 1, null); return true; }
function apart(c) {                                                    // the host: the car goes, its halves come
  const out = [], parts = Object.entries(c.rt.slots).filter(([s]) => c.def && CARS.limo.slots[s]).map(([s, e]) => [s, e.kind]); for (const p of [...G.players.values()]) if (p.seat?.to === c.id || get(p.seat?.to)?.mount?.to === c.id) { out.push(p.id); stand(p); }
  const F = V(0, 0, 1).applyQuaternion(c.q), to = far(c) <= REACH ? 'm' : [c.p.x + F.x * 900 + G.origin.x, c.p.z + F.z * 900 + G.origin.z].map(n => +n.toFixed(1)), at = c.p.toArray(), q = c.q.toArray(), paint = c.state.paint;
  for (const k of [...G.ents.values()]) if (k.mount?.to === c.id) { if (Object.values(c.rt.slots).includes(k)) remove(k); else unmount(k, [rnd(-2, 2), 3, rnd(-2, 2)]); } remove(c); spawn('longhalf', { pos: at, rot: q, state: { t: +G.time.toFixed(2), parts, paint, to, out } });
}
G.limo = { has, hint, fire, far, REACH, HIT };

/* ================= the two halves and the missile ================= */
const half = (z0, z1) => ({ t: 'box', w: 1.9, h: 1.2, d: z1 - z0, at: [0, .86, (z0 + z1) / 2] }), Z0 = CARS.limo.seam, hl = CARS.limo.L / 2, tail = V(), T0 = V(), T1 = V(), M0 = V(), M1 = V(), Q1 = new T.Quaternion();
const clock = e => e.state.done ? 1e3 : Math.max(0, G.time - e.state.t);
function aimAt(e, o) { const to = e.state.to; if (to === 'm') { const m = boss(); if (m) e.last = [m.p.x + G.origin.x, m.p.y + 9, m.p.z + G.origin.z]; const l = e.last || [e.p.x + G.origin.x, e.p.y, e.p.z + 500 + G.origin.z]; return o.set(l[0] - G.origin.x, l[1], l[2] - G.origin.z); } const x = to[0] - G.origin.x, z = to[1] - G.origin.z; return o.set(x, ground(x, z) + 1, z); }
// where it is k (0..1) of the way: straight up, over, and down steeply on what it was meant for
function path(e, k, o) { const u = lerp(k * k, k, .25), w = 1 - u; T0.copy(e.start); aimAt(e, T1); const d = T0.distanceTo(T1), h = 90 + d * .42; M0.copy(T0); M0.y += h; M1.copy(T1); M1.y += h * .95; return o.set(0, 0, 0).addScaledVector(T0, w * w * w).addScaledVector(M0, 3 * w * w * u).addScaledVector(M1, 3 * w * u * u).addScaledVector(T1, u * u * u); }
define('longhalf', { fixed: true, layer: LAYER.CAR, far: 1500, mass: 3000, tags: ['nograb', 'notug'], state: { t: 0, parts: null, paint: '#0d0d10', to: 'm', out: [], done: 0 }, shape: [half(Z0 + D.gap, hl + D.gap), half(-hl - D.gap, Z0 - D.gap)],
  model: e => A.halves(e.state.parts?.length ? e.state.parts : undefined, e.state.paint),
  step(e) { const s = e.state; if (s.done) return; const t = G.time - s.t; if (t < -1 || t > HIT + 20) { s.done = 1; touch(e); return; } if (t < HIT) return; s.done = 1; touch(e); aimAt(e, a); const m = s.to === 'm' && boss(); spawn('sos', { pos: a.toArray(), state: { m: 'end', slot: 1, car: 0, t0: G.time - G.sos.TIME.think, run: .02, a: 0, ...(m ? {} : { free: 1 }) } }); },
  view(e, dt) {
    const t = clock(e), u = e.mesh.userData, k = (l, h) => eased(clamp((t - l) / (h - l))), gone = t >= OPENS.go, F = u.missile.userData.fire, once = (n, at, f) => { if (t > at && !(e.did ||= {})[n]) { e.did[n] = 1; if (t < at + 1.5) f(); } }, W = (x, y, z) => c1.set(x, y, z).applyQuaternion(e.q).add(e.p).clone(); u.pose(k(...OPENS.part), k(...OPENS.up), gone);
    if (t > 60) { F.visible = false; end(e); return; } once('me', 0, () => { const m = G.me; if (!m || !e.state.out?.includes(m.id) || m.dead) return; const s = local(e, m.pos, b).x < 0 ? -1 : 1, p = W(s * 9, 0, 1.5); p.y = Math.max(ground(p.x, p.z), e.p.y - 1.5) + 1; m.pos.copy(p); m.vel.set(0, 0, 0); m.body?.setTranslation(m.pos, true); m.yaw = Math.atan2(e.p.x - p.x, e.p.z - p.z); m.pitch = .12; });
    once('a', .1, () => { snd('part_off', W(0, .8, Z0), 1, .5); snd('steamPuff', W(0, .8, Z0), 1, .7); snd('machine', e.p, .8, .6); for (const s of [-1, 1]) G.cargo?.puff(W(s, .7, Z0), 9, { c: ['#eee9dc', '#cfc9ba'], size: .2, up: .8, speed: 1.6, life: 1.8, grow: 1.7 }); }); once('b', OPENS.part[1], () => { snd('crash_small', e.p, 1, .5); snd('winch', e.p, 1, .8); }); once('c', OPENS.up[1], () => { snd('clank', e.p, 1, .5); snd('robot_alarm', e.p, 1, .8); });
    if (t > OPENS.fire && t < HIT) {
      if (!gone) { F.visible = true; const g = smooth(OPENS.fire, OPENS.go, t); F.scale.set(.6 + g * .4, (.25 + g) * (.9 + Math.random() * .2), .6 + g * .4); u.missile.getWorldPosition(tail); }
      if (gone && !e.bird) { e.mesh.updateWorldMatrix(true, true); u.arm.updateWorldMatrix(true, true); e.start = u.missile.getWorldPosition(V()); e.q0 = u.missile.getWorldQuaternion(new T.Quaternion()); e.bird = A.missile(); e.bird.userData.fire.visible = true; G.scene.add(e.bird); }
      if (e.bird) { const f = (t - OPENS.go) / OPENS.fly; path(e, clamp(f), e.bird.position); path(e, clamp(f + .012), b).sub(e.bird.position); if (b.lengthSq() > 1e-6) e.bird.quaternion.setFromUnitVectors(UP, b.normalize()); e.bird.quaternion.slerp(e.q0, 1 - smooth(0, .08, f)); const l = e.bird.userData.fire; l.scale.set(1, 1.5 + Math.random() * .4, 1); tail.copy(e.bird.position); if ((e.trail = (e.trail || 0) - dt) < 0) { e.trail = .025; G.cargo?.puff(tail, 2, { c: ['#f0ebe0', '#cfc8bb', '#b8b0a2'], size: .55, up: .1, speed: .5, wide: .25, life: 4.2, grow: 2.2 }); } }
      if (t < OPENS.go + .8 && Math.random() < .9) G.cargo?.puff(W(rnd(-.4, .4), .25, Z0 - D.hinge), 3, { c: ['#f0ebe0', '#cfc8bb', '#a79f92'], size: .5, up: .5, speed: 5.5, life: 2.6, grow: 2.4 });
      if (!e.roar) { e.roar = G.sfx.loop('gas_jet', () => tail); snd('explosion', tail, .8, .8); } e.roar.set({ vol: 1.7, pitch: gone ? .5 : .36 });
    } else { F.visible = false; end(e); }
  }, removed(e) { end(e); } });
function end(e) { e.roar?.stop(); e.roar = null; if (e.bird) { e.bird.removeFromParent(); e.bird = null; } }
on('rebase', (dx, dz, k) => { for (const e of G.ents.values()) if (e.kind === 'longhalf' && e.start && !k?.has(e)) { e.start.x -= dx; e.start.z -= dz; } });
let beep = 0; system({ name: 'limo', order: 42.2,
  fixed() { if (!G.host) return; for (const c of [...G.vehicles.cars]) if (c.state.show && CARS[c.state.body]?.missile && !c.gone) { const t = G.time - c.state.show; if (t < -1 || t > 30) { delete c.state.show; touch(c); } else if (t > COUNT) apart(c); } },
  frame(dt) { for (const c of G.vehicles.cars) { if (!c.state.show || !CARS[c.state.body]?.missile) continue; if (!c.showing) { c.showing = 1; if (G.me?.pos.distanceTo(c.p) < 60) say('Three seconds. Stand back.', 4); } if ((beep -= dt) < 0) { beep = .12 + .35 * clamp(1 - (G.time - c.state.show) / COUNT); snd('alarm', c.p, 1); } } } });
