// The body you live in: walking, looking, sitting, and hands that carry things by pulling on them.
import * as T from 'three';
import { G, STEP, LAYER, layers, system, define, get, mounted, unmount, act, on, emit, ray, touch, is } from './core.js';
import { input } from './input.js';
import { clamp, damp } from './lib.js';

const V = () => new T.Vector3(), HALF = .55, RAD = .28, EYE = .72, REACH = 2.7, LIFT = 60;
const up = new T.Vector3(0, 1, 0), v = V(), w = V(), q = new T.Quaternion(), e3 = new T.Euler(0, 0, 0, 'YXZ'), caster = new T.Raycaster(), OVER = new T.Quaternion(0, 0, 1, 0);
let kcc;

export function makePlayer(id, name = '') {
  const p = { id, name, pos: V().set(3, 2, 0), vel: V(), yaw: 0, pitch: 0, lean: 0, held: null, grip: { dist: 1.4, q: new T.Quaternion() }, seat: null, grounded: false, crouch: false, hp: 100, needs: { food: 100, water: 100, pee: 0, poop: 0, rest: 100 }, eye: V(), dir: V(), body: null, col: null };
  p.body = G.phys.createRigidBody(G.R.RigidBodyDesc.kinematicPositionBased().setTranslation(p.pos.x, p.pos.y, p.pos.z)); p.body.userData = null;
  p.col = G.phys.createCollider(G.R.ColliderDesc.capsule(HALF, RAD).setCollisionGroups(layers(LAYER.PLAYER, LAYER.GROUND | LAYER.CAR | LAYER.MOB)), p.body); p.body.player = p; G.players.set(id, p); emit('player', p); return p;
}

/* ---------- seats: a thing with def.seats(e) => [{ at: [x, y, z], drive: true, out: [x, y, z] }] can be sat in. at: where the eyes are. rest: how high the seat itself is, for the legs. round: the body turns with the head, as on a stool. flip: the thing stands on its head ---------- */
export const seated = (to, i) => { for (const p of G.players.values()) if (p.seat?.to === to.id && (i === undefined || p.seat.i === i)) return p; return null; };
// A seat can also be taken by something strapped into it: mount it on slot 'seat:<i>'.
export const taken = (to, i) => seated(to, i) || mounted(to, 'seat:' + i);
const loose = e => !e.def.parts && !e.def.ride, upright = e => !loose(e) || e.def.fixed || Math.abs(1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z)) > .8;      // a chair that lies on its side is no seat
export function sit(p, e, i) { if (p.dead || taken(e, i) || !upright(e)) return false; if (p.seat) stand(p); p.rise = loose(e) ? p.pos.clone().sub(e.p) : null; if (!G.stash?.(p)) drop(p); letGo(p); p.seat = { to: e.id, i }; p.col.setEnabled(false); if (e.def.seats(e)[i]?.round) { e3.setFromQuaternion(q.copy(e.q)); if (e.def.seats(e)[i].flip) q.multiply(OVER); w.copy(p.dir).applyQuaternion(q.invert()); p.yaw = Math.atan2(w.x, w.z); } else p.yaw = 0; p.pitch = 0; emit('sit', p, e, i); return true; }
export function stand(p) {
  const e = p.seat && get(p.seat.to), s = e?.def.seats(e)[p.seat.i] || { at: [1.2, 1, 0] }; if (e) { v.set(...(s.out || [s.at[0] + Math.sign(s.at[0] || 1) * 1.3, .6, s.at[2]])); e.mesh.localToWorld(v); const gy = G.height(v.x + G.origin.x, v.z + G.origin.z); p.pos.copy(v); p.pos.y = Math.max(p.pos.y, gy + HALF + RAD + .05); p.vel.set(0, 0, 0); if (e.body) { const l = e.body.linvel(); p.vel.set(l.x, l.y, l.z); } if (loose(e)) { p.yaw = Math.atan2(p.dir.x, p.dir.z); rise(p, e, s); } else { e3.setFromQuaternion(e.mesh.quaternion); p.yaw += e3.y; } }
  const was = p.seat; p.seat = null; p.body?.setTranslation(p.pos, true); p.body?.setNextKinematicTranslation(p.pos); p.col.setEnabled(true);      /* at once: a body that slides there from the seat throws the chair away */ if (e) emit('stand', p, e, was.i);
}

/* ---------- hands ---------- */
export const inBoot = e => !!e.mount?.slot?.startsWith('boot:');              // laid in a car's boot or bed (boot.js): bolted down for the drive, still free to take
export const kept = e => !!e.mount?.slot?.startsWith('keep:');              // put somewhere on a car by hand (keepsakes.js)
export const inBox = e => !!e.mount?.slot?.startsWith('in:');                // lies in a chest that is being carried or is laid in a boot itself (cabinets.js)
export const canGrab = e => e && G.host !== undefined && !e.def.fixed && (!e.mount || inBoot(e) || kept(e) || inBox(e)) && !e.holder && e.def.mass <= LIFT && !is(e, 'nograb') && !e.state?.offer;      // what is for sale is bought first
export function grab(p, e) { if (p.dead || p.held || !canGrab(e)) return false; if (e.mount) { const c = inBoot(e) && get(e.mount.to); unmount(e); if (c) G.boot?.lift(p, e, c); } p.held = e.id; p.grip.at = null; e.holder = p.id; p.grip.dist = e.def.hold ?? 1.25; p.grip.q.copy(p.camq || q.identity()).invert().multiply(e.q); if (e.def.pose) p.grip.q.setFromEuler(new T.Euler(...e.def.pose)); touch(e); emit('grab', p, e); return true; }
export function drop(p, vel = 0) { const e = get(p.held); p.held = null; if (!e) return null; e.holder = null; if (vel && e.body) { const l = e.body.linvel(), k = vel / Math.max(1, Math.sqrt(e.def.mass)); e.body.setLinvel({ x: l.x + p.dir.x * k, y: l.y + p.dir.y * k + k * .12, z: l.z + p.dir.z * k }, true); e.thrown = p.id; } touch(e); emit(vel ? 'throw' : 'drop', p, e); return e; }
// What is held belongs to the hand and to nobody else (user): it touches nothing, pushes nothing and gets stuck nowhere, flies and rides along with whoever holds it. So that it never ends up in a wall, the hand
// comes nearer when something is in the way: the shape of the thing is sent along the look, and it stays where it would touch. A weapon in the middle of a blow is solid, and so is an open box for what lies in it.
const CV = V(), CW = V(), HV = V(), HP = V(), twist = m => 14 + m * 5, SOLID = LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB, airy = new Map();
const airyNow = (e, box) => { const m = airy.get(e) || airy.set(e, { g: new Map() }).get(e), want = layers(e.def.layer || LAYER.ITEM, box ? LAYER.ITEM : 0); for (let i = 0; i < e.body.numColliders(); i++) { const c = e.body.collider(i), g = c.collisionGroups(); if (g === want) continue; m.g.set(c.handle, g); c.setCollisionGroups(want); } m.want = want; };
function solidAgain(e) { const m = airy.get(e); airy.delete(e); if (!m || e.gone || !e.body) return; for (let i = 0; i < e.body.numColliders(); i++) { const c = e.body.collider(i), g = m.g.get(c.handle); if (g !== undefined && c.collisionGroups() === m.want) c.setCollisionGroups(g); } }
const spotFree = (e, p, hits) => { const r = e.body.rotation(); q.set(r.x, r.y, r.z, r.w); for (let i = 0; i < Math.min(6, e.body.numColliders()); i++) { const c = e.body.collider(i), o = c.translationWrtParent(), k = c.rotationWrtParent(); if (!o || c.isSensor()) continue; HV.set(o.x, o.y, o.z).applyQuaternion(q).add(p); const a = q.clone().multiply(new T.Quaternion(k.x, k.y, k.z, k.w)); if (G.phys.intersectionWithShape(HV, a, c.shape, undefined, layers(0xffff, hits), undefined, e.body)) return false; } return true; };
function letLoose() {                                                  // out of the hand, whoever took it: solid again, and if it stands in something, up out of it
  for (const e of [...airy.keys()]) { const p = !e.gone && !e.mount && G.players.get(e.holder); if (p && p.held === e.id) continue; if (!e.gone && e.body && !e.mount) { const t = e.body.translation(); HP.set(t.x, t.y, t.z); if (!spotFree(e, HP, LAYER.GROUND | LAYER.CAR)) for (let n = 1; n <= 12; n++) { HP.y = t.y + n * .1; if (spotFree(e, HP, LAYER.GROUND | LAYER.CAR)) { e.body.setTranslation(HP, true); break; } } } solidAgain(e); }
}
function within(p, e, w) {                                             // how far along the look the thing fits: w comes nearer
  const hits = layers(0xffff, SOLID); CV.copy(w).sub(p.eye); const L = CV.length(); if (L < .05) return; CV.divideScalar(L); const h = ray(p.eye, CV, L, SOLID, e), r = e.body.rotation(); q.set(r.x, r.y, r.z, r.w); let far = h ? h.d : L;
  for (const s of [0, .3, .6]) { const from = s * L; if (from >= far) break; HP.copy(p.eye).addScaledVector(CV, from); if (!spotFree(e, HP, SOLID)) continue; let t = L - from; for (let i = 0; i < Math.min(6, e.body.numColliders()); i++) { const c = e.body.collider(i), o = c.translationWrtParent(), k = c.rotationWrtParent(); if (!o || c.isSensor()) continue; HV.set(o.x, o.y, o.z).applyQuaternion(q).add(HP); const x = G.phys.castShape(HV, q.clone().multiply(new T.Quaternion(k.x, k.y, k.z, k.w)), CV, c.shape, .012, t, true, undefined, hits, undefined, e.body); if (x) t = Math.min(t, x.time_of_impact); } w.copy(p.eye).addScaledVector(CV, from + t); return; }
  if (h) w.copy(p.eye).addScaledVector(CV, Math.max(Math.min(.4, L), h.d - .12));
}
function pull(p) {
  const e = get(p.held); if (!e) { p.held = null; return; } if (!e.body || e.mount) { e.holder = null; p.held = null; return; }
  const b = e.body, t = b.translation(), l = b.linvel(), a = b.angvel(), M = e.def.mass, free = p.swing || p.wind, full = e.def.dims && e.state.open, car = p.seat && get(p.seat.to)?.body, base = HV; if (p.swing) solidAgain(e); else airyNow(e, full);
  // how fast the hand itself moves: with the seat, or with the feet and whatever carries them
  const was = p.was; if (car) base.copy(car.velocityAtPoint(p.eye)); else if (p === G.me && was && p.pos.distanceToSquared(was) < 4) base.copy(p.pos).sub(was).divideScalar(STEP); else base.copy(p.rung?.e.body?.linvel() || p.vel); (p.was ||= V()).copy(p.pos); const bx = base.x, by = base.y, bz = base.z;
  w.copy(p.eye).addScaledVector(p.dir, p.grip.dist); if (!p.camq) return; if (p.grip.at) w.copy(p.grip.at); else if (e.def.grip) { v.set(...e.def.grip); if (p.aimK > .01 && e.def.gun) { v.x *= 1 - p.aimK; v.y += (-e.def.gun.muzzle[1] - .035 - v.y) * p.aimK; } v.applyQuaternion(p.camq); w.add(v); }
  if (!free && !p.grip.at) within(p, e, w); v.set(w.x - t.x, w.y - t.y, w.z - t.z); const d = v.length();
  if (d > (e.def.burden ? 4.5 : 2.6)) { if (b.jointed) return drop(p); b.setTranslation(w, true); b.setLinvel({ x: bx, y: by, z: bz }, true); return; }      // on a rope or a hose it is torn out of the hand, anything else simply comes along
  q.copy(p.camq).multiply(p.grip.q); const r = b.rotation(), dq = q.multiply(new T.Quaternion(-r.x, -r.y, -r.z, r.w)); if (dq.w < 0) dq.set(-dq.x, -dq.y, -dq.z, -dq.w); CW.set(dq.x, dq.y, dq.z).multiplyScalar(2 * 12 / (1 + M / 18));
  if (free) { v.multiplyScalar(16 / (1 + M / 22)); v.x += bx; v.y += by; v.z += bz; const lim = 1 - Math.exp(-28 * STEP / (1 + M / 30)); b.setLinvel({ x: l.x + (v.x - l.x) * lim, y: l.y + (v.y - l.y) * lim, z: l.z + (v.z - l.z) * lim }, true); b.setAngvel({ x: CW.x, y: CW.y, z: CW.z }, true); return; }   // swinging a weapon is handled by items.js
  const m = b.mass(), sp = full ? Math.min(2.6, d * 9, Math.sqrt(12 * d)) : Math.min(9 + d * 5, d * 18 / (1 + m / 45));    // open boxes are moved gently: what lies in them stays in them
  CV.copy(v).multiplyScalar(d > 1e-4 ? sp / d : 0); CV.x += bx - l.x; CV.y += by + 9.81 * STEP - l.y; CV.z += bz - l.z; if (full) CV.multiplyScalar(.35).clampLength(0, .3); else if (b.jointed) CV.multiplyScalar(.55).clampLength(0, Math.min(1100, 240 + m * 24) / m * STEP); b.setLinvel({ x: l.x + CV.x, y: l.y + CV.y, z: l.z + CV.z }, true);
  const I = b.principalInertia(), i = Math.max(.002, (I.x + I.y + I.z) / 3); CW.clampLength(0, full ? 3 : 11); CW.x -= a.x; CW.y -= a.y; CW.z -= a.z; CW.multiplyScalar(.7).clampLength(0, twist(m) / i * STEP); b.setAngvel({ x: a.x + CW.x, y: a.y + CW.y, z: a.z + CW.z }, true);
}
on('rebase', (dx, dz, k) => { for (const p of G.players.values()) if (p.was && !k?.has(p)) { p.was.x -= dx; p.was.z -= dz; } });

/* ---------- tugging: whatever is too heavy, bolted on or hinged is pulled at the very point the hand took hold of ----------
   p.tug = { e, root, at (local to root), d, f }. Emits tug(e, p, force N, dir) every step, so owners can open, bend or tear what is pulled. */
let used = null; export const spent = key => used === key;      // this press of the key has done its work: nothing else starts from it until it is let go, or the end of bolting something on already pushes the car away
export const brisk = s => Math.max(Math.min(s, .3), s * 2 / 3);      // how long a key really has to be held for what is written at an action (user, 31 December: two thirds, or it takes the fun out)
export const MIGHT = 1800; const tp = V(), tv = V(), rootOf = e => { let o = e; while (o?.mount) o = get(o.mount.to); return o; };
export const canTug = e => { const r = e && rootOf(e); return !!(r?.body && !r.def.fixed && !is(e, 'notug') && !r.holder && !e.state?.offer); };
export function tug(p, e, point) { const r = e && rootOf(e); if (p.dead || p.held || !canTug(e) || p.seat?.to === r.id && e === r) return false; const b = r.body, t = b.translation(), o = b.rotation(); v.set(point.x - t.x, point.y - t.y, point.z - t.z).applyQuaternion(q.set(-o.x, -o.y, -o.z, o.w)); if (p.eye.distanceTo(point) > REACH + 1) return false; p.tug = { e, root: r, at: v.toArray(), d: Math.max(.5, p.eye.distanceTo(point)), f: 0 }; b.wakeUp(); emit('tugged', p, e); return true; }
export function letGo(p) { if (p.tug) { const e = p.tug.e; p.tug = null; emit('letgo', p, e); } }
function haul(p) {
  const g = p.tug, e = g.e; if (p.dead || e.gone || g.root.gone || !g.root.body || p.held) return letGo(p); if (rootOf(e) !== g.root) { const was = tp.set(...g.at).applyQuaternion(g.root.q).add(g.root.p).clone(); g.root = rootOf(e); g.at = was.sub(g.root.p).applyQuaternion(q.copy(g.root.q).invert()).toArray(); }
  const b = g.root.body, o = b.rotation(), t = b.translation(), m = Math.max(.5, b.mass()); tp.set(...g.at).applyQuaternion(q.set(o.x, o.y, o.z, o.w)); tp.x += t.x; tp.y += t.y; tp.z += t.z; const u = b.velocityAtPoint(tp), base = p.seat ? get(p.seat.to)?.body?.linvel() : p.vel; w.copy(p.eye).addScaledVector(p.dir, g.d).sub(tp); if (w.length() > 1.7) return letGo(p);
  const M = Math.min(m, 90), k = M * 130, c = M * 20; tv.set(w.x * k + ((base?.x || 0) - u.x) * c, w.y * k + ((base?.y || 0) - u.y) * c + Math.min(m, 40) * 9.81 * .6, w.z * k + ((base?.z || 0) - u.z) * c); const f = tv.length(); if (f > MIGHT) tv.multiplyScalar(MIGHT / f); g.f = Math.min(f, MIGHT); g.strain = w.length() > .45 ? g.f : 0; g.p = [tp.x, tp.y, tp.z]; if (p.seat?.to !== g.root.id) b.applyImpulseAtPoint({ x: tv.x * STEP, y: tv.y * STEP, z: tv.z * STEP }, tp, true); emit('tug', e, p, g.f, tv);
  if (!p.seat && p === G.me) { const d = Math.hypot(w.x, w.z); if (d > .25) { p.vel.x -= w.x / d * Math.min(6, (d - .25) * 9) * STEP * 8; p.vel.z -= w.z / d * Math.min(6, (d - .25) * 9) * STEP * 8; } }
}

/* ---------- walking ---------- */
// up from a chair: where one came from if there is still room, else in front of it, beside it, or on top of it
function rise(p, e, s) {
  const cap = new G.R.Capsule(HALF - .03, RAD - .03), low = e.p.y - .1, set = (x, y, z) => { v.set(x, y, z); v.y = Math.max(v.y, G.height(v.x + G.origin.x, v.z + G.origin.z) + HALF + RAD + .03); return !G.phys.intersectionWithShape(v, level, cap, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), p.col); }, fx = Math.sin(p.yaw), fz = Math.cos(p.yaw), r = p.rise; p.rise = null;
  const at = p.eye, tries = [...(r && r.lengthSq() < 9 ? [[e.p.x + r.x, e.p.y + r.y + .02, e.p.z + r.z]] : []), ...[.62, .85].flatMap(d => [[1, 0], [0, 1], [0, -1], [-1, 0], [.7, .7], [.7, -.7]].map(([f, k]) => [at.x + (fx * f + fz * k) * d, low + HALF + RAD + .06, at.z + (fz * f - fx * k) * d])), [at.x, at.y + .3, at.z]];
  for (const t of tries) { if (!set(...t)) continue; w.copy(v).sub(at); w.y = 0; const l = w.length(); if (l > .1 && ray(at, w.divideScalar(l), l, LAYER.GROUND | LAYER.CAR, e)) continue; p.pos.copy(v); return; }
}
function loosen(p) {                                                   // something came to be where they are (a ramp, a load): out to the nearest free spot. With room around them they are not stuck
  const cap = new G.R.Capsule(HALF - .03, RAD - .03), free = () => !G.phys.intersectionWithShape(v, { x: 0, y: 0, z: 0, w: 1 }, cap, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), p.col); v.copy(p.pos); if (free()) return;
  for (let r = .15; r < 3.2; r += .15) for (const y of [0, r * .5, r]) for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; v.set(p.pos.x + Math.sin(a) * r, p.pos.y + y, p.pos.z + Math.cos(a) * r); if (v.y > G.height(v.x + G.origin.x, v.z + G.origin.z) + HALF + RAD - .1 && free()) { p.pos.copy(v); p.vel.set(0, 0, 0); return true; } }
}
// One step across something that is moved itself (a train, on a guest's screen every car), reckoned as if it stood still: along walls, up steps, down onto the floor. The controller below only now and then carries along what walks on such a thing
const level = { x: 0, y: 0, z: 0, w: 1 }, at = V(), go = V(), nn = V(); let slim = null, foot = null;
function glide(p, x, z) {
  slim ||= new G.R.Capsule(HALF, RAD - .01); foot ||= new G.R.Capsule(HALF + .04, RAD - .05); const hits = layers(0xffff, LAYER.GROUND | LAYER.CAR), cast = (d, gap, far, shape = slim) => G.phys.castShape(at, level, d, shape, gap, far, false, undefined, hits, p.col), wish = x * x + z * z;
  const hop = h => {
    at.copy(p.pos); const top = cast(up, .01, h); at.y += top ? Math.max(0, top.time_of_impact) : h; const y0 = at.y; go.set(x, 0, z);
    for (let n = 0; n < 4 && go.lengthSq() > 1e-9; n++) { const c = cast(go, .012, 1); if (!c) { at.add(go); break; } const t = Math.max(0, c.time_of_impact); at.addScaledVector(go, t); go.multiplyScalar(1 - t); nn.copy(c.normal1); if (nn.y < .55) nn.setY(0); if (nn.lengthSq() < 1e-6) break; nn.normalize(); const into = go.dot(nn); if (into < 0) go.addScaledVector(nn, .0005 - into); }
    const f = cast({ x: 0, y: -1, z: 0 }, .02, at.y - p.pos.y + .35, foot), on = !!f && f.normal1.y > .4; at.y = on ? at.y - Math.max(0, f.time_of_impact) : at.y - y0 + p.pos.y; return { x: at.x - p.pos.x, y: at.y - p.pos.y, z: at.z - p.pos.z, on, got: wish > 1e-9 ? ((at.x - p.pos.x) * x + (at.z - p.pos.z) * z) / wish : 1 };
  };
  const low = hop(.05); if (low.got > .6) return low; const high = hop(.42); return high.on && high.got > low.got + .2 ? high : low;
}
const hard = c => !c.parent()?.userData?.yields;                       // what hangs on a rope is no wall: one walks into it and it swings away
// How level is what the feet stand on? 1 flat, 0 a wall. Steeper than .5 one slides down, and is meant to
const footing = p => { slim ||= new G.R.Capsule(HALF, RAD - .01); const c = G.phys.castShape(p.pos, level, { x: 0, y: -1, z: 0 }, slim, .002, .3, false, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), p.col); return c ? c.normal1.y : 1; };
function walk(p, i) {
  if (G.climb?.(p, i)) return;                                         // on a ladder of the big machine: mods/colossus.js moves you
  const run = i.run && !i.crouch && p.needs.rest > 3, sp = (i.crouch ? 1.6 : run ? 6.2 : 3.6) / (1 + (p.held ? (get(p.held)?.def.burden ?? get(p.held)?.def.mass ?? 0) / 70 : 0) + (p.tug ? .35 : 0) + (p.load ? .3 : 0)), s = Math.sin(p.yaw), c = Math.cos(p.yaw), n = Math.max(1, Math.hypot(i.f, i.s)) /* keys: 1 or more; a stick can be halfway */, tx = (s * i.f - c * i.s) / n * sp, tz = (c * i.f + s * i.s) / n * sp; let gx = 0, gz = 0;
  const under = p.grounded && ray(p.pos, { x: 0, y: -1, z: 0 }, HALF + RAD + .5, LAYER.CAR), deck = under?.e?.def.deck, car = !deck && under?.e?.body; if (under) p.deck = deck ? under.e : null; else if (p.grounded) p.deck = null; if (car) { const u = car.velocityAtPoint(under.p); gx = u.x; gz = u.z; p.pos.y += Math.max(0, u.y) * STEP; }   // riding on a roof
  const k = p.grounded ? 14 : 2.2; p.vel.x = damp(p.vel.x, tx + gx, k, STEP); p.vel.z = damp(p.vel.z, tz + gz, k, STEP); p.vel.y -= 16 * STEP; if (p.vel.y < -3.4 && get(p.held)?.kind === 'parasol') p.vel.y = damp(p.vel.y, -3.4, 30, STEP); if (p.grounded && p.vel.y < 0) p.vel.y = -1; if (p.grounded && i.jump) { p.vel.y = 5.6; p.grounded = false; }
  const rail = car && p.grounded && car.isKinematic(), was = p.grounded, fall = p.vel.y; let m;
  if (rail) { m = glide(p, (p.vel.x - gx) * STEP, (p.vel.z - gz) * STEP); m.x += gx * STEP; m.z += gz * STEP; p.grounded = m.on; if (m.got > .1) p.jam = 0; else if ((p.jam = (p.jam || 0) + 1) > 15) { p.jam = 0; if (loosen(p)) return p.body.setNextKinematicTranslation(p.pos); } }
  else {
    const wx = p.vel.x * STEP, wz = p.vel.z * STEP, wish = wx * wx + wz * wz, hits = layers(LAYER.PLAYER | LAYER.WALK, LAYER.GROUND | LAYER.CAR), move = y => { kcc.computeColliderMovement(p.col, { x: wx, y, z: wz }, undefined, hits, hard); const r = kcc.computedMovement(); p.grounded = kcc.computedGrounded(); return { x: r.x, y: r.y, z: r.z }; }; m = move(fall * STEP);
    // pressed down onto a perfectly flat floor the controller now and then runs in circles and answers "not a step": then the same step again without the pressing. A wall stays a wall, that gives nothing either
    if (was && fall <= 0 && wish > 1e-6) { const got = () => (m.x * wx + m.z * wz) / wish; for (const y of [0, .003]) if (got() < .5) { const old = m, g = got(), stood = p.grounded; m = move(y); if (got() < g + .05) { m = old; p.grounded = stood; } } }
  }
  // Whoever stands still stays where they are. The controller presses them down every step, and on anything that is not flat that pressing turned into a slow, trembling slide (user, 1 January 2027)
  let still = !i.f && !i.s && !i.jump && p.grounded && !p.tug && Math.hypot(p.vel.x - gx, p.vel.z - gz) < .3; if (still && !rail) { const sx = m.x - gx * STEP, sz = m.z - gz * STEP, slip = Math.hypot(sx, sz); still = was && !deck && slip < .03 && (slip < 1e-5 || footing(p) > .5); if (still) { m.x = gx * STEP; m.z = gz * STEP; if (Math.abs(m.y) < .003) m.y *= .2; } }
  if (car && still) { const t = car.translation(), o = car.rotation(); q.set(o.x, o.y, o.z, o.w); if (p.stand?.e !== under.e) p.stand = { e: under.e, l: p.pos.clone().sub(t).applyQuaternion(q.clone().invert()) }; else { w.copy(p.stand.l).applyQuaternion(q).add(t); m.x = w.x + gx * STEP - p.pos.x; m.z = w.z + gz * STEP - p.pos.z; } } else p.stand = null;      // whoever stands still on it keeps their place on it
  // held up in the air by something is not falling: else the speed of a fall that never happened kills whoever comes loose
  if (!p.grounded && fall < -1 && m.y > fall * STEP * .6) { if ((p.hung = (p.hung || 0) + 1) > 3) p.vel.y = Math.min(-1, m.y / STEP); if (p.hung > 12 && Math.hypot(m.x, m.y, m.z) < 1e-4) { p.hung = 4; loosen(p); } } else p.hung = 0;
  p.pos.x += m.x; p.pos.y += m.y; p.pos.z += m.z; const gy = G.height(p.pos.x + G.origin.x, p.pos.z + G.origin.z) + HALF + RAD; if (p.pos.y < gy - .6) { p.pos.y = gy; p.vel.y = 0; p.grounded = true; }
  if (p.grounded && !was && fall < -9 && !p.deck && !ray(p.pos, { x: 0, y: -1, z: 0 }, HALF + RAD + .5, LAYER.CAR)?.e?.def.deck) emit('hurt', p, (-fall - 9) * 7, 'fall'); if (p.grounded && Math.hypot(tx, tz) > .5) { p.stride = (p.stride || 0) + Math.hypot(p.vel.x - gx, p.vel.z - gz) * STEP; if (p.stride > (run ? 2.1 : 1.5)) { p.stride = 0; emit('step', p, run); } }
  p.body.setNextKinematicTranslation(p.pos);
}
/* Between two steps everything is drawn on its way from the last one to this one (loop in core.js), so the eyes have to be on that way too: else, on a screen with more than 60 pictures a second, the world and above all
   what is in the hand glides forward and snaps back sixty times a second. Only for the picture: every step starts from the true place again. a: how far between the steps; no a: the true place. */
// How high one sits in a car: arrow up and down, remembered for every body on this computer. Only one's own eyes: friends see everybody where the seat is. A low car starts a little higher (`head` in cardata.js). The roof is the limit.
const HEADS = 'pepi-drive.heads', heads = (() => { try { return JSON.parse(localStorage.getItem(HEADS)) || {}; } catch { return {}; } })(), room = (e, s) => { const c = e?.def.parts && !s.turret && !s.flip && G.cars?.[e.state.body]; return c && c.H ? c : null; };
export const headUp = (e, s) => { const c = room(e, s); if (!c) return 0; const h = heads[e.state.body]; return clamp(Number.isFinite(h) ? h : c.head || 0, -.14, Math.max(0, Math.min(.4, c.H - .125 - s.at[1]))); };
let headT = 0; function headMove(p, dt) { const e = p.seat && get(p.seat.to), s = e?.def.seats(e)[p.seat.i], d = input.axis('ArrowDown', 'ArrowUp'); if (headT && !d && (headT -= dt) <= 0) { headT = 0; try { localStorage.setItem(HEADS, JSON.stringify(heads)); } catch { /* private window */ } } if (!d || !s || G.chase || input.owner || !room(e, s)) return; const was = headUp(e, s); heads[e.state.body] = was + d * dt * .16; heads[e.state.body] = +headUp(e, s).toFixed(4); headT = .5; }
const from = V(); system({ name: 'player.from', order: -900, fixed() { const p = G.me; if (!p) return; from.copy(p.pos); if (!p.seat) { p.eye.copy(p.pos); p.eye.y += EYE - (p.duck || 0); } } }); on('rebase', (dx, dz, k) => { if (k?.me) return; from.x -= dx; from.z -= dz; });
function eyes(p, crouch, a = 1) {
  const e = p.seat && get(p.seat.to), s = e?.def.seats(e)[p.seat.i]; p.camq ||= new T.Quaternion(); e3.set(-p.pitch, p.yaw + Math.PI, 0); p.camq.setFromEuler(e3);
  if (s) { v.set(...s.at); if (s.see) { v.x += s.see[0]; v.y += s.see[1]; v.z += s.see[2]; } v.y += headUp(e, s); v.x += p.lean * .62; v.y += Math.abs(p.lean) * .06; e.mesh.updateWorldMatrix(true, false); p.eye.copy(e.mesh.localToWorld(v)); e.mesh.getWorldQuaternion(q); if (s.flip) q.multiply(OVER); e.def.tame?.(q); p.camq.premultiply(q); p.pos.copy(p.eye); p.body.setNextKinematicTranslation(p.pos); }
  else { p.duck = damp(p.duck || 0, crouch ? .55 : 0, 12, STEP); p.eye.copy(p.pos); if (a < 1 && from.distanceToSquared(p.pos) < 4) p.eye.lerpVectors(from, p.pos, a); p.eye.y += EYE - p.duck; }
  p.dir.set(0, 0, -1).applyQuaternion(p.camq);
}

/* ---------- what am I looking at ---------- */
const owner = o => { while (o && o.userData.ent === undefined) o = o.parent; return o && get(o.userData.ent); };
export function findLook(p) {                                          // hoses and wires of the car itself do not hide the machine right behind them
  const h = ray(p.eye, p.dir, REACH, 0xffff & ~LAYER.PLAYER & ~LAYER.SENSOR, get(p.held)); let best = null, wires = 0; const roots = new Set(); if (h?.e) roots.add(h.e); if (p.seat) roots.add(get(p.seat.to));
  for (const e of G.ents.values()) if (e.def.parts && !e.mount && e.p.distanceToSquared(p.eye) < 64) roots.add(e);
  caster.set(p.eye, p.dir); caster.far = Math.min(REACH, h && !h.e?.def.parts ? h.d + (h.e?.def.deep || .05) : REACH); caster.camera = G.camera;
  for (const r of roots) if (r && !(wires = 0)) for (const x of caster.intersectObject(r.mesh, true)) { if (x.object.userData.ghost || !x.object.visible) continue; if (wires) { if (x.distance > wires + .22) break; const e = owner(x.object); if (!e || !/^(engine|battery|radiator|alternator)/.test(e.kind)) continue; } if (!best || x.distance < best.d || wires) { let o = x.object, zone = o.userData.zone; while (o && o.userData.ent === undefined) { o = o.parent; zone ??= o?.userData.zone; } const e = o && get(o.userData.ent); if (e && e.id !== p.held) best = { e, d: x.distance, p: x.point, n: x.face ? x.face.normal.clone().transformDirection(x.object.matrixWorld) : null, mesh: x.object, uv: x.uv, zone }; if (!wires && e === r && r.def.parts && !zone) { wires = x.distance; continue; } } break; }
  if ((best?.zone === 'gearbox' || best?.zone === 'gear' && best.e.state.noCover) && best.e.def.parts) best.e = best.e.rt?.slots.gearbox || best.e;      // its hood stands for it
  if (!best && h) best = { e: h.e, d: h.d, p: h.p, n: h.n, mesh: null, zone: undefined }; return best;
}

system({ name: 'player', order: 10,
  init() { kcc = G.phys.createCharacterController(.02); kcc.enableAutostep(.42, .15, true); kcc.enableSnapToGround(.35); kcc.setMaxSlopeClimbAngle(.95); kcc.setMinSlopeSlideAngle(1.05); kcc.setApplyImpulsesToDynamicBodies(false); G.me = makePlayer('me'); G.me.pos.y = G.height(3, 0) + 1.2; },
  fixed() {
    const p = G.me; if (!p) return; const free = !input.owner; if (p.seat && !get(p.seat.to)) { p.seat = null; p.col.setEnabled(true); }
    if (!p.seat && !p.dead && G.dev?.fly && !p.limp) G.dev.move(p); else if (!p.seat && !p.dead) walk(p, free ? { f: input.axis('KeyS', 'KeyW'), s: input.axis('KeyA', 'KeyD'), run: input.held('ShiftLeft'), jump: input.held('Space'), crouch: input.held('ControlLeft') || input.held('KeyC') } : { f: 0, s: 0 });
    if (G.host) { for (const o of G.players.values()) { if (o.held) pull(o); else o.was = null; if (o.tug) haul(o); } if (airy.size) letLoose(); }
    else { for (const o of G.players.values()) { const e = get(o.held); if (e?.body && !e.mount && !o.swing) airyNow(e, false); } for (const e of [...airy.keys()]) { const p = !e.gone && G.players.get(e.holder); if (!p || p.held !== e.id || e.mount || p.swing) solidAgain(e); } }      // a guest: the same rule, or one stumbles over the chair in one's own hands
  },
  after() { if (G.me) eyes(G.me, input.held('ControlLeft') || input.held('KeyC')); },
  frame(dt, a) {
    const p = G.me; if (!p) return; const look = !input.owner && !G.adjust?.(p, input.dx, input.dy);      // adjust: the mouse is turning a mirror (mirrors.js)
    if (look) { if (input.held('KeyR') && p.held && !get(p.held)?.def.gun) { const a = new T.Quaternion().setFromEuler(new T.Euler(input.dy * .008, input.dx * .008, 0)); p.grip.q.premultiply(a); } else { const k = .0022 / (G.camera.zoom || 1) ** .85; p.yaw -= input.dx * k; p.pitch = clamp(p.pitch + input.dy * k, -1.5, 1.5); } if (p.seat) p.yaw = G.chase || p.back ? Math.atan2(Math.sin(p.yaw), Math.cos(p.yaw)) : clamp(p.yaw, -2.7, 2.7); }
    if (p.held && input.wheel) p.grip.dist = clamp(p.grip.dist - input.wheel * .12, .6, 2.1); const in0 = p.seat && get(p.seat.to)?.def.seats(get(p.seat.to))[p.seat.i]; p.lean = damp(p.lean, in0 && !in0.shut && !in0.turret ? G.guns?.out(p) || input.axis('KeyQ', 'KeyZ') * -Math.sign(get(p.seat.to)?.def.seats(get(p.seat.to))[p.seat.i].at[0] || 1) : 0, 9, dt);
    headMove(p, dt); eyes(p, input.held('ControlLeft') || input.held('KeyC'), a); G.camera.position.copy(p.eye); G.camera.quaternion.copy(p.camq); p.look = p.dead || G.dancing ? null : G.chase && p.seat ? { e: get(p.seat.to), d: 0, p: p.eye, n: null, mesh: null } : findLook(p); if (look && !p.dead) hands(p); else if (p.dead) G.hud.hint([], 0, false); input.clear();
  } });

/* Which seat F means: the one you look at, also when you look at the seat itself or at the door in front of it. On the bodywork, where no seat is in line, the nearest free one. */
const S1 = new T.Vector3(), S2 = new T.Vector3();
function seatAt(p, L) {
  if (!L?.e) { for (const e of G.ents.values()) if (e.def.parts && !e.mount && e.p.distanceToSquared(p.eye) < 36) { const S = pick(p, e, false); if (S) return S; } return null; }      // through an open door the eye slips past the cushion
  const up = L.e.mount && get(L.e.mount.to), inCar = up?.def.seats && /^(seat|door)/.test(L.e.kind), e = inCar ? up : L.e; if (!e.def.seats || e.hang || !upright(e)) return null;
  if (inCar && L.e.kind === 'seat') { const i = e.def.seats(e).findIndex(c => c.name === L.e.mount.slot); if (i >= 0) return taken(e, i) ? null : [e, i]; } return pick(p, e, !inCar);
}
function pick(p, e, any) {
  let aim = -1, ad = .42, near = -1, nd = 9; e.mesh.updateWorldMatrix(true, false); e.def.seats(e).forEach((c, i) => { if (taken(e, i)) return; e.mesh.localToWorld(S1.set(c.at[0], c.at[1] - .5, c.at[2])).sub(p.eye); const l = S1.length(), t = S1.dot(p.dir), off = t > 0 ? S2.copy(S1).addScaledVector(p.dir, -t).length() : 9; if (off < ad && l < 3.2) { ad = off; aim = i; } if (l < nd) { nd = l; near = i; } });
  const i = any && G.cars?.[e.state.body]?.escape && !e.state.bare && !taken(e, 0) ? 0 : aim >= 0 ? aim : any ? near : -1; /* the clock runs and nobody sees in: the first one drives */ return i < 0 ? null : [e, i];
}

// Actions: def.actions(e, player, held) => [{ id, key: 'KeyE', icon: 'hand', hold: seconds, tap: { id, t: how long still counts as a tap }, shown: only a line of help, what it says is done by the next one with the same key }]; carried out by def.act on the host.
let holding = null;
function hands(p) {
  const L = p.look, held = get(p.held), list = []; const add = (e, src) => { for (const a of src || []) if (!list.some(b => b.key === (a.key || 'KeyE') && !(b.shown && b.e === e))) list.push({ key: 'KeyE', ...a, e }); };
  if (held?.def.uses) add(held, held.def.uses(held, p, L)); if (L?.e) add(L.e, L.e.def.actions?.(L.e, p, held, L));
  if (!p.seat && !p.load && !list.some(a => a.key === 'KeyF')) { const Z = G.perchAt?.(p, L), S = !Z && seatAt(p, L); if (Z) list.push(Z); if (S) list.push({ key: 'KeyF', icon: 'seat', e: S[0], id: 'sit', arg: S[1] }); }
  for (const f of G.handy || []) f(p, L, held, list);                                            // pockets, boots, fists: [{ key, icon, text, run or e + id }]
  const full = G.shoulder?.(p, L); if (full) list.splice(0, 99, ...full);                       // somebody lies over your shoulder: no hands for anything else
  const fire = a => { if (a.id === 'sit') { if (G.host) sit(p, a.e, a.arg); else emit('ask', { e: a.e.id, id: 'sit', arg: a.arg }); } else if (a.run) a.run(); else act(a.e, a.id, a.arg); };
  if (holding && !input.held(holding.key) && !list.some(a => a.hold && a.id === holding.id && a.key === holding.key)) holding = null;      // it was done and is gone from the list: the next time starts afresh
  if (used && !input.held(used)) used = null;
  let bar = 0; for (const a of list) { if (a.shown) continue; if (a.hold) { if (input.held(a.key)) { if (used === a.key && !(holding?.id === a.id && holding.e === a.e)) continue; if (holding?.id !== a.id || holding.e !== a.e || holding.key !== a.key) holding = { id: a.id, e: a.e, key: a.key, t: G.time }; bar = clamp((G.time - holding.t) / brisk(a.hold)); if (bar >= 1 && !holding.done) { holding.done = true; used = a.key; fire(a); } } else if (holding?.id === a.id && holding.key === a.key) { const t = a.tap && !holding.done && G.time - holding.t < (a.tap.t || .3); holding = null; if (t) fire({ e: a.e, ...a.tap }); } } else if (input.pressed(a.key)) fire(a); }      // tap: what the same key does when it is let go at once
  const lmb = list.some(a => a.key === 'Mouse0'), rmb = list.some(a => a.key === 'Mouse2');
  if (full) return G.hud.hint(list, bar, false);
  if (p.held) { if (input.pressed('Mouse2') && !rmb) G.host ? drop(p, 14) : emit('ask', { id: 'throw' }); else if (input.pressed('KeyG') && !held?.def.melee && !list.some(a => a.key === 'KeyG') || (input.pressed('Mouse0') && !lmb && !held?.def.uses)) G.host ? drop(p) : emit('ask', { id: 'drop' }); }
  else if (input.pressed('Mouse0') && !lmb && canGrab(L?.e)) G.host ? grab(p, L.e) : emit('ask', { e: L.e.id, id: 'grab' });
  else if (input.pressed('Mouse0') && !lmb && L?.p && canTug(L.e)) { p.tugging = true; G.host ? tug(p, L.e, L.p) : emit('ask', { e: L.e.id, id: 'tug', arg: [L.p.x + G.origin.x, L.p.y, L.p.z + G.origin.z] }); }
  if (p.tugging && !input.held('Mouse0')) { p.tugging = false; G.host ? letGo(p) : emit('ask', { id: 'letgo' }); }
  if (p.seat && input.pressed('KeyF') && !list.some(a => a.key === 'KeyF')) G.host ? stand(p) : emit('ask', { id: 'stand' });
  G.hud.hint(list, bar, !p.held && (canGrab(L?.e) || canTug(L?.e)));
}
on('hurt', (p, n, why) => { if (p.dead || G.dev?.god || p.safe > G.time && why !== 'bomb') return; p.hp = clamp(p.hp - n, 0, 100); if (p === G.me) G.hud.flash('hurt', n / 40); if (p.hp <= 0 && G.host) die(p, why); });
// Dead means: no walking, no hands, no seat, until emit('revive', p). What is left lying there is made by death.js.
export function die(p, why = '') { if (p.dead) return; p.lastSeat = p.seat && { ...p.seat }; drop(p); letGo(p); if (p.seat) stand(p); p.hp = 0; p.dead = true; p.col.setEnabled(false); emit('death', p, why); }
export function revive(p, pos, hp = 45) { if (!p.dead) return; p.dead = false; p.lastSeat = null; p.hp = hp; if (pos) p.pos.copy(pos); p.vel.set(0, 0, 0); p.col.setEnabled(true); p.body.setTranslation(p.pos, true); emit('revive', p); }
