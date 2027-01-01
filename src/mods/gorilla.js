// The gorilla. Sits by the road and minds its own business until you come close: it warns once, then it comes. Outruns people, jumps on roofs, takes cars apart, throws rocks and doors.
// Anything edible on the ground stops it, bananas best. Host decides; everybody draws it from state { m mode, n counter, hp, on: car it rides, z: where on the roof }.
import * as T from 'three';
import { G, STEP, LAYER, define, spawn, remove, system, on, emit, get, is, touch, near } from '../core.js';
import { PI, TAU, clamp, lerp, damp, smooth, hash, vnoise, kit } from '../lib.js';
import { CARS } from '../cardata.js';
import { makeApe, SIZE } from '../art/ape.js';
import { dress } from '../look.js';

const MID = 1.0, HP = 560, RUN = 11.5, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), q = new T.Quaternion(), UP = V(0, 1, 0), rand = Math.random, apes = new Set();
const LONG = { beat: 2.7, roar: 1.7, crouch: .42, lift: .95, throw: .55, swipe: .75, stagger: 1.5, rip: .95, eat: 7 };
const snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch * (.94 + rand() * .12)), flat = (p, o) => Math.hypot(p.x - o.x, p.z - o.z), ground = p => G.height(p.x + G.origin.x, p.z + G.origin.z), alive = p => p && !p.dead && !p.limp;
const roar = (p, k = 1) => { snd('zombie_scream', p, 1, .40 * k); snd('zombie_growl', p, 1, .34 * k); emit('noise', p.clone(), 1, null); };
const carOf = p => { const e = p.seat && get(p.seat.to); return e?.def.parts && e.body ? e : null; };
const rock = dress(new T.MeshStandardMaterial({ vertexColors: true, roughness: 1 }), 'pave'); let stone = null;

define('gorilla', { mass: 820, tags: ['mob', 'nograb', 'notug'], nosave: true, layer: LAYER.MOB, hits: LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB | LAYER.PLAYER, drag: .1, feel: 9000, shape: [{ t: 'cap', r: .92, h: .9, rot: [PI / 2, 0, 0], friction: .2 }], state: { m: 'sit', n: 0, hp: HP, on: 0, z: 0, yaw: 0 },
  model: e => { const g = new T.Group(), ape = e.look = makeApe(); ape.root.position.y = -MID; g.add(ape.root); return g; },
  spawned: e => { e.ape = { t: 0, yaw: e.state.yaw || 0, home: e.p.clone(), cool: 0, calm: 0, anger: 0, tired: 0, seen: -1, sp: 0, last: e.p.clone(), hurt: 0, grip: 1, step: 0 }; e.body?.setEnabledRotations(false, false, false, true); apes.add(e); }, removed: e => apes.delete(e) });
define('boulder', { mass: 42, tags: ['junk'], nosave: true, shape: [{ t: 'ball', r: .30, friction: .9 }], model: () => { stone ||= (() => { const g = new T.IcosahedronGeometry(.33, 3), p = g.attributes.position; for (let i = 0; i < p.count; i++) { a.fromBufferAttribute(p, i); a.multiplyScalar(.82 + .42 * vnoise(a.x * 5 + 9, a.y * 5 + a.z * 4 + 9, 3)); p.setXYZ(i, a.x, a.y, a.z); } g.computeVertexNormals(); const k = kit(); k.add(g, '#8d7a62'); return k.geo(); })(); const m = new T.Mesh(stone, rock); m.castShadow = m.receiveShadow = true; const g = new T.Group(); g.add(m); return g; }, spawned: e => { e.till = G.time + 90; } });

const go = (e, m) => { const s = e.state; s.m = m; s.n++; e.ape.t = 0; e.ape.done = 0; touch(e); if (m === 'roar') roar(e.p); if (m === 'watch') snd('mob_snort', e.p, .9, .55); };
const turn = (e, to, k = 5) => { let d = Math.atan2(to.x - e.p.x, to.z - e.p.z) - e.ape.yaw; d = ((d + PI) % TAU + TAU) % TAU - PI; e.ape.yaw += clamp(d, -k * STEP, k * STEP); return Math.abs(d); };
const drive = (e, sp, acc = 26) => { const l = e.body.linvel(), y = e.ape.yaw, dx = Math.sin(y) * sp - l.x, dz = Math.cos(y) * sp - l.z, n = Math.hypot(dx, dz) || 1, k = Math.min(1, acc * STEP / n); e.body.setLinvel({ x: l.x + dx * k, y: l.y, z: l.z + dz * k }, true); };
const nearest = e => { let best = null, bd = 1e9; for (const p of G.players.values()) if (alive(p)) { const d = flat(p.seat ? carOf(p)?.p || p.pos : p.pos, e.p); if (d < bd) { bd = d; best = p; } } return best && { p: best, car: carOf(best), at: carOf(best)?.p || best.pos, d: bd }; };
const food = e => { let best = null, bd = 16; for (const o of near(e.p, 16, o => is(o, 'food') && o.offer && !o.holder && o.body)) { const d = flat(o.p, e.p) * (o.kind === 'bananas' ? .4 : 1); if (d < bd) { bd = d; best = o; } } return best; };

/* ---------- on a roof ---------- */
const body = (e, free) => { e.body.setBodyType(free ? G.R.RigidBodyType.Dynamic : G.R.RigidBodyType.KinematicPositionBased, true); for (let i = 0; i < e.body.numColliders(); i++) e.body.collider(i).setSensor(!free); };
function board(e, car) { const s = e.state, m = e.ape; s.on = car.id; q.copy(car.q).invert(); a.copy(e.p).sub(car.p).applyQuaternion(q); const C = CARS[car.state.body]; s.z = +clamp(a.z, -C.L * .22, C.L * .16).toFixed(2); body(e, false); m.grip = 1; m.pv = null; m.ripN = 0; m.rode = 0; go(e, 'ride'); snd('mob_thump_car', e.p, 1, .6); snd('crash_big', e.p, .7, .8); smash(e, car, 1.6); }
function off(e, vel) { const s = e.state, car = get(s.on); s.on = 0; body(e, true); const l = vel || car?.body?.linvel() || a.set(0, 0, 0); e.body.setLinvel(l, true); e.ape.cool = 3; }
function smash(e, car, k = 1) {                                          // both fists on the roof
  const C = CARS[car.state.body], at = a.set(0, C.H, e.state.z + .55).applyQuaternion(car.q).add(car.p).clone(); car.body.applyImpulseAtPoint({ x: 0, y: -1500 * k, z: 0 }, at, true); G.wreck?.dent(car.state, b.set((rand() - .5) * C.W * .5, C.H - .04, e.state.z + .3 + rand() * .5), c.set(0, -1, 0), .07 * k * (C.armour ?? 1), .42); if (car.rt) car.rt.undressed = true; touch(car); snd('mob_thump_car', at, 1, .7); snd('crash_small', at, .8, .7); emit('noise', at, .8, null);
  for (const p of G.players.values()) if (alive(p) && p.seat?.to === car.id && !car.def.seats(car)[p.seat.i]?.shut) emit('hurt', p, 3.5 * k, 'gorilla');
}
const ORDER = ['roof', 'doorL', 'doorR', 'hood', 'trunk', 'doorBL', 'doorBR', 'bumperF', 'bumperB', 'lampL', 'lampR', 'mirror'];
function rip(e, car) {                                                  // the next thing that can come off does, and is thrown away over the shoulder
  const n = !CARS[car.state.body].shut && ORDER.find(k => car.rt?.slots[k]); if (!n) return smash(e, car, 1.5); const P = car.rt.slots[n]; G.wreck.tear(car, P, n); const l = car.body.linvel(); P.body?.setLinvel({ x: l.x * .5 + (rand() - .5) * 9, y: 6.5 + rand() * 2, z: l.z * .5 + (rand() - .5) * 7 }, true); P.body?.setAngvel({ x: rand() * 9, y: rand() * 9, z: rand() * 9 }, true); snd('metal_tear', e.p, 1, .8); touch(car);
}
function riding(e) {
  const s = e.state, m = e.ape, car = get(s.on); if (!car?.body || car.mount) return void (off(e), go(e, 'stagger')); const C = CARS[car.state.body], l = car.body.linvel(); m.rode += STEP; const v = m.pv ||= { x: l.x, y: l.y, z: l.z }, g = Math.hypot(l.x - v.x, l.y - v.y, l.z - v.z) / STEP; m.pv = { x: l.x, y: l.y, z: l.z }; m.g = damp(m.g || 0, g, 9, STEP);
  a.set(0, C.H + MID - .06, s.z).applyQuaternion(car.q).add(car.p); e.body.setNextKinematicTranslation(a); m.yaw = Math.atan2(b.set(0, 0, 1).applyQuaternion(car.q).x, b.z); q.setFromAxisAngle(UP, m.yaw); e.body.setNextKinematicRotation(q); car.body.applyImpulseAtPoint({ x: 0, y: -520 * 9.81 * STEP, z: 0 }, a.setY(car.p.y + C.H), true);
  const top = b.set(0, 1, 0).applyQuaternion(car.q).y; m.grip = clamp(m.grip + (.10 - Math.max(0, m.g - 6.2) * .24 - (top < .4 ? 3 : 0)) * STEP, 0, 1);
  if (m.grip <= 0) { off(e, { x: l.x * .75 + (rand() - .5) * 3, y: 3.2, z: l.z * .75 }); m.anger += 1; go(e, 'stagger'); snd('mob_yelp', e.p, 1, .5); return; }
  const cyc = m.t % 1.15; if (s.m === 'ride') { const n = Math.floor(m.t / 1.15 + .5); if (n !== m.done && cyc > .56) { m.done = n; smash(e, car); m.blows = (m.blows || 0) + 1; if (m.blows % 3 === 0) return void (m.next = 1); } if (m.next && cyc > 1.0) { m.next = 0; go(e, 'rip'); } } else if (s.m === 'rip') { if (!m.done && m.t > .36) { m.done = 1; rip(e, car); m.ripN++; } if (m.t > LONG.rip) go(e, 'ride'); }
  if (m.rode > 17 || m.ripN > 4) { a.set(rand() < .5 ? -6 : 6, 5.5, 0).applyQuaternion(car.q); off(e, { x: l.x * .5 + a.x, y: 5.5, z: l.z * .5 + a.z }); m.bored = 1; go(e, 'leap'); }
}

/* ---------- everything else it does ---------- */
function throwAt(e, t) {                                                // a rock to where you are going to be
  const from = a.copy(e.p); from.y += 2.1; const v = t.car?.body.linvel() || t.p.vel, d = from.distanceTo(t.at), T1 = clamp(d / 21, .5, 1.7), to = b.copy(t.at); to.y += .5; to.x += (v.x * .85) * T1 + (rand() - .5) * d * .05; to.z += (v.z * .85) * T1 + (rand() - .5) * d * .05; const o = spawn('boulder', { pos: from.toArray(), vel: [(to.x - from.x) / T1, (to.y - from.y) / T1 + 4.9 * T1, (to.z - from.z) / T1] }); o.body.enableCcd(true); emit('throw', null, o); snd('mob_heave', e.p, 1, .6); snd('swing', e.p, .9, .6);
}
function swipe(e) { for (const p of G.players.values()) { if (!alive(p) || p.seat) continue; const d = flat(p.pos, e.p); if (d > 3.3) continue; a.copy(p.pos).sub(e.p).setY(0).normalize(); if (a.x * Math.sin(e.ape.yaw) + a.z * Math.cos(e.ape.yaw) < .2) continue; emit('hurt', p, 34, 'gorilla'); snd('punch', p.pos, 1, .6); if (!p.dead) G.death?.limp(p, { vel: { x: a.x * 9, y: 5, z: a.z * 9 }, spin: V(rand() * 5, rand() * 3, rand() * 5), why: 'gorilla' }); } for (const o of near(e.p, 3.2, o => o.body && !o.def.fixed && o !== e && o.def.mass < 200)) o.body.applyImpulse({ x: Math.sin(e.ape.yaw) * o.def.mass * 5, y: o.def.mass * 2.5, z: Math.cos(e.ape.yaw) * o.def.mass * 5 }, true); }
function think(e) {
  const s = e.state, m = e.ape, B = e.body; m.t += STEP; m.cool -= STEP; m.calm -= STEP; if (s.on) return riding(e); const t = nearest(e), md = s.m, air = e.p.y - ground(e.p) > MID + .5;
  if (md === 'dead') return; q.setFromAxisAngle(UP, m.yaw); B.setRotation(q, true);
  if (md === 'leap') { if (m.bored) { if (!air && m.t > .5) go(e, 'flee'); return; } const car = get(m.prey); if (car?.body && m.t > .22) { const C = CARS[car.state.body]; q.copy(car.q).invert(); a.copy(e.p).sub(car.p).applyQuaternion(q); if (Math.abs(a.x) < C.W / 2 + .75 && Math.abs(a.z) < C.L / 2 + .8 && a.y > C.H - .5 && a.y < C.H + 2.6 && B.linvel().y < 2) return board(e, car); } if (m.t > .45 && !air || m.t > 2.5) go(e, 'charge'); return; }
  if (md === 'flee') { a.copy(e.p); a.x += e.p.x + G.origin.x > G.roadX(e.p.z + G.origin.z) ? 20 : -20; a.z -= 8; turn(e, a, 3); drive(e, 8.5); if (!t || t.d > 150) remove(e); return; }
  if (LONG[md] && m.t < LONG[md]) {
    if (md === 'swipe' && !m.done && m.t > .36) { m.done = 1; swipe(e); snd('mob_swipe', e.p, 1, .6); } if (md === 'throw' && !m.done && m.t > .07) { m.done = 1; if (t) throwAt(e, t); } if (md === 'beat') { const n = Math.floor(m.t / .15); if (n !== m.done && m.t > .35 && m.t < 2.3) { m.done = n; snd('body_thud', e.p, 1, n % 2 ? .75 : .62); } }
    if (t && md !== 'eat' && md !== 'stagger') turn(e, t.at, md === 'crouch' || md === 'lift' ? 8 : 2.5); return void (md !== 'stagger' && drive(e, 0, 30));
  }
  if (md === 'eat') { m.calm = Math.max(m.calm, m.sweet ? 100 : 35); m.anger = 0; return go(e, 'sit'); } if (md === 'beat') return go(e, m.anger > 0 || t && t.d < 28 ? 'roar' : 'watch'); if (md === 'lift') return go(e, 'throw'); if (md === 'crouch') { const car = t?.car; if (!car) return go(e, 'charge'); const T1 = .82, l = car.body.linvel(), C = CARS[car.state.body]; m.prey = car.id; B.setLinvel({ x: (car.p.x + l.x * T1 - e.p.x) / T1, y: (C.H + 1.2 + car.p.y - e.p.y) / T1 + 4.9 * T1, z: (car.p.z + l.z * T1 - e.p.z) / T1 }, true); snd('mob_heave', e.p, 1, .5); return go(e, 'leap'); } if (LONG[md]) return go(e, 'charge');
  const f = m.calm < 0 || md === 'fetch' ? food(e) : null; if (f) { if (md !== 'fetch') { go(e, 'fetch'); snd('mob_snort', e.p, .8, .7); } turn(e, f.p, 5); const d = flat(f.p, e.p); drive(e, d > 6 ? 7 : 2.6); if (d < 1.9) { m.sweet = f.kind === 'bananas'; snd('grab', f.p, .8, .6); remove(f); go(e, 'eat'); snd('crunch', e.p, .9, .6); } return; } if (md === 'fetch') return go(e, 'watch');
  if (!t) return void drive(e, 0, 20);
  if (m.calm > 0) { if (md !== 'sit') { drive(e, 0, 30); go(e, 'sit'); } else drive(e, 0, 30); if (t.d < 30) m.look = t.p; return; }
  if (md === 'sit') { drive(e, 0, 30); if (t.d < 36 || m.anger > 0) go(e, 'watch'); }
  else if (md === 'watch') { drive(e, 0, 30); turn(e, t.at, 2.2); if (m.anger > 0) return go(e, 'roar'); if (m.t > 1.2 && t.d < 30) return go(e, m.warned ? 'roar' : (m.warned = 1, 'beat')); if (m.t > 9 && t.d > 40) go(e, 'sit'); }
  else if (md === 'charge') {
    m.chase = (m.chase || 0) + STEP; const sp = RUN * lerp(1, .55, smooth(11, 24, m.chase)), miss = turn(e, a.copy(t.at).addScaledVector(b.copy(t.car?.body.linvel() || t.p.vel), clamp(t.d / 16, 0, 1.2)), 4.2); drive(e, sp * clamp(1.3 - miss, .25, 1), 22); if (Math.random() < .004) snd('zombie_growl', e.p, .9, .42);
    if (m.chase > 22 && t.d > 28 || t.d > 95) { m.chase = 0; m.anger = 0; m.warned = 0; m.home.copy(e.p); return go(e, 'watch'); }
    if (t.car) { if (t.d < 6.8 && m.cool < 0 && miss < .7) { m.cool = 2; return go(e, 'crouch'); } } else if (t.d < 2.7) return go(e, 'swipe'); if (t.d > 13 && t.d < 48 && m.cool < 0 && miss < .4 && m.chase > 2.5) { m.cool = 5.5; snd('stone', e.p, 1, .6); return go(e, 'lift'); }
  } else go(e, 'watch');
}
function die(e, dir) { const m = e.ape; if (e.state.on) off(e); go(e, 'dead'); roar(e.p, 1.15); e.body.setAngularDamping(3); e.till = G.time + 240; m.calm = 0; setTimeout(() => !e.gone && snd('mob_run_over', e.p, 1, .5), 600); emit('apedown', e); }
function harm(e, n, dir) { const s = e.state, m = e.ape; if (s.m === 'dead') return; s.hp -= n; m.hurt = 1; m.calm = 0; m.anger = Math.max(m.anger, 1); if (s.on) m.grip -= n * .006; touch(e); if (s.hp <= 0) return die(e, dir); if (n > 14) snd('mob_yelp', e.p, .9, .45); if (s.hp < HP * .22 && !s.on && s.m !== 'flee' && rand() < .4) { roar(e.p, 1.2); go(e, 'flee'); } else if (['sit', 'watch', 'eat', 'fetch'].includes(s.m)) go(e, 'roar'); }
on('hit', (e, n, dir) => { if (G.host && e?.ape && !e.gone) harm(e, n, dir); });
on('impact', (e, f, o) => { if (!G.host || !e?.ape || !o?.def?.parts || e.state.on || e.state.m === 'dead') return; const m = e.ape, l = o.body?.linvel(); if (!l || G.time < (m.hitT || 0)) return; a.copy(e.p).sub(o.p).setY(0).normalize(); const sp = (m.cars?.get(o.id) ?? 0) || l.x * a.x + l.z * a.z; if (sp < 4) return; m.hitT = G.time + .8; snd('mob_run_over', e.p, 1, .55); const iron = G.weld?.toward(o, a) || 0; harm(e, (sp - 3) * 13 * (1 + iron * .3), a); if (e.state.m !== 'dead' && sp > 6) go(e, 'stagger'); });
for (const ev of ['drop', 'throw']) on(ev, (p, o) => { if (p && o && is(o, 'food')) o.offer = 1; });          // it eats what it is given, not what lies about
on('rebase', (dx, dz, k) => { for (const e of apes) if (!k?.has(e)) for (const v of [e.ape.home, e.ape.last]) { v.x -= dx; v.z -= dz; } });

const _h = V(), _d = V();
system({ name: 'gorilla', order: 41,
  fixed() { if (!G.host) return; for (const e of [...apes]) { if (e.gone || !e.body) continue; const M = e.ape.cars ||= new Map(); think(e); if (e.gone) continue; for (const p of G.players.values()) { const k = carOf(p); if (k) { const l = k.body.linvel(); a.copy(e.p).sub(k.p).setY(0).normalize(); M.set(k.id, l.x * a.x + l.z * a.z); } } if (e.till && G.time > e.till) remove(e); } if (Math.floor(G.time * 60) % 120 === 0) for (const e of [...G.ents.values()]) if (e.kind === 'boulder' && G.time > e.till && !e.holder) remove(e); },
  frame(dt) {
    for (const e of apes) {
      const s = e.state, m = e.ape, far = e.mesh.position.distanceTo(G.camera.position); if (m.seen !== s.n) { m.seen = s.n; m.vt = 0; if (!G.host && s.m === 'roar') roar(e.p); } m.vt = (m.vt || 0) + dt; m.hurt = Math.max(0, m.hurt - dt * 3); const car = s.on && get(s.on);
      if (car) { const C = CARS[car.state.body]; _h.set(0, C.H + MID - .06, s.z).applyQuaternion(car.mesh.quaternion).add(car.mesh.position); e.mesh.position.copy(_h); e.mesh.quaternion.copy(car.mesh.quaternion); m.sp = 0; m.last.copy(_h); } else { const v = Math.hypot(e.mesh.position.x - m.last.x, e.mesh.position.z - m.last.z) / Math.max(dt, .004); m.last.copy(e.mesh.position); if (v < 30) m.sp = damp(m.sp, v, 8, dt); }
      if (far > 260) continue; let look = null; const p = G.camera.position; if (['sit', 'watch', 'eat'].includes(s.m) && far < 40) { _d.copy(p).sub(e.mesh.position).applyQuaternion(q.copy(e.mesh.quaternion).invert()); const y = Math.atan2(_d.x, _d.z); if (Math.abs(y) < 1.5) look = [y, 0]; }
      const md = s.m === 'fetch' || s.m === 'flee' ? 'idle' : s.m, onFoot = ['charge', 'fetch', 'flee', 'watch', 'idle'].includes(s.m); e.look.pose({ mode: md, t: m.vt, sp: onFoot ? m.sp : 0, look, hurt: m.hurt }, Math.min(dt, .05)); e.look.root.userData.far(far > 75);
      if (onFoot && m.sp > 3) { m.step += dt * m.sp; if (m.step > 3.1) { m.step = 0; snd('body_thud', e.mesh.position, clamp(m.sp / 12) * .9, .5); if (far < 60) G.breaks?.mist(_h.copy(e.mesh.position).setY(e.mesh.position.y - MID + .1), '#c9ab7c', 4, 1.6, .1); } }
    }
  } });
// where it sits: a heap of what it took from other people, and its lunch
function place(pos) {
  const e = spawn('gorilla', { pos: [pos.x, ground(pos) + MID + .05, pos.z], state: { yaw: pos.x + G.origin.x > G.roadX(pos.z + G.origin.z) ? -PI / 2 : PI / 2 } }), put = (f, an, l, y = .2) => { a.set(pos.x + Math.sin(an) * l, 0, pos.z + Math.cos(an) * l); a.y = ground(a) + y; return f(a.clone()); };
  for (let i = 0; i < 4; i++) put(p => { const o = spawn('bananas', { pos: p.toArray(), rot: [0, Math.sin(i), 0, Math.cos(i)] }); return o; }, i * 1.7 + .4, 17.5 + i * 1.2, .12); for (const [t, an, l] of [['rare', 2.6, 3.4], ['weapon', 3.3, 3.8], ['workshop', 4.1, 3.6], ['garage', 1.9, 3.9]]) put(p => G.loot?.(t, p, rand, { exact: 1 }), an, l, .1); return e;
}
G.ape = { make: makeApe, place, list: apes, go };
