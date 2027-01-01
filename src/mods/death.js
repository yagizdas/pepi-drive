// When a body stops listening: ragdolls for the dead and for the briefly airborne, carrying, strapping in, tying down, the needle, and the end of the trip.
// The host owns every doll: one entity `body` (the pelvis, state.of = player id) and ten `limb1..10`, held together by real joints. They are ordinary things, so hands, nets and the sliding origin already know them.
//   G.death = { body(p), mode, setMode('eyes'|'limbo'), limp(p, { vel, spin, why }), tune }     p.limp: alive but tumbling     events: limp(p) getup(p) gameover(km) knock(p, dv)
import * as T from 'three';
import { G, STEP, LAYER, layers, system, define, spawn, remove, mount, get, on, emit, touch, act, is, ray, place } from '../core.js';
import * as P from '../player.js';
import { input } from '../input.js';
import { addIcon } from '../hud.js';
import { clamp, damp, lerp, smooth, PI } from '../lib.js';
import * as A from '../art/death.js';
import { seatRoot } from '../art/people.js'; import { load, figure } from '../art/cast.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), n = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), e3 = new T.Euler(0, 0, 0, 'YXZ'), UP = V(0, 1, 0);
const SOLID = LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB | LAYER.PART, FREE = layers(LAYER.ITEM, SOLID), THIN = layers(LAYER.ITEM, LAYER.GROUND), SAT = layers(LAYER.ITEM, LAYER.SENSOR), snd = (name, p, vol = .7, pitch = 1) => G.sfx.play(name, p, vol, pitch), qa = o => [o.x, o.y, o.z, o.w], still = { x: 0, y: 0, z: 0 };
// hurt from pushes, in kg m/s: `soft` costs nothing, then `per` points for each more. Blunt things concentrate it, a falling body spreads it.
const TUNE = { fall: { soft: 85, per: .09 }, item: { soft: 4, per: .62 }, ko: 34, belt: 15000, rope: 11000, last: 8, wake: 2.6, born: 1.1, hp: 25, linger: 5, climb: 330 };
const D = G.death = { mode: 'eyes', tune: TUNE, body, setMode, limp, over: 0, hold: false };
G.deathOwner = 'death'; const slotOf = p => p.slot ?? (+p.id.slice(1) || 0), living = p => !p.dead, others = p => [...G.players.values()].filter(o => o !== p && !o.dead);

/* ================= the doll ================= */
const dolls = D.dolls = new Map(), main = e => e.kind === 'body' ? e : get(e.state.b), parts = e => [e, ...(e.state.limbs || []).map(get)];
const mains = new Set(); on('spawn', e => { if (e.kind === 'body') mains.add(e); }); on('remove', e => { mains.delete(e); });
function body(p) { for (const e of mains) if (e.state.of === p?.id && !e.gone) return e; return null; }
const ways = { actions: (e, p, held, L) => choices(main(e), p, held, L), act: (e, id, p, arg) => handle(main(e), id, p, arg) };
A.RIG.forEach((b, i) => define(i ? 'limb' + i : 'body', { ...ways, mass: b.m, tags: [i ? 'limb' : 'body', 'nograb', 'flesh'], layer: LAYER.ITEM, hits: LAYER.GROUND, drag: .1, spin: 1.2, feel: 350, shape: e => A.shapeOf(i, e.state.who), model: e => A.limbModel(e.state.who, i), state: i ? { b: 0, who: 0 } : { of: '', slot: 0, who: 0, limbs: [], limp: 0, why: '', on: null, last: 0 }, ...(i ? {} : { removed(e) { dolls.delete(e.id); for (const l of e.state.limbs || []) { const o = get(l); if (o) remove(o); } for (const s of [...G.ents.values()]) if (s.kind === 'strap' && s.state.b === e.id) remove(s); } }) }));
define('strap', { mass: 1, tags: ['body', 'strap', 'nograb'], state: { b: 0, of: '' }, model: () => A.belt(), actions: (e, p, held, L) => { const m = get(e.state.b); return m ? choices(m, p, held, L) : []; }, act: (e, id, p, arg) => { const m = get(e.state.b); if (m) handle(m, id, p, arg); } });

const turn = (x, y = 0, z = 0) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z)), SIT = { 1: turn(.05), 3: turn(-.55, 0, .1), 4: turn(-.8), 5: turn(-.55, 0, -.1), 6: turn(-.8), 7: turn(-1.42), 8: turn(1.15), 9: turn(-1.42), 10: turn(1.15) }, STAND = { 4: turn(-.25), 6: turn(-.25), 8: turn(.08), 10: turn(.08) }, DUCK = { 1: turn(.5), 4: turn(-.9), 6: turn(-.9), 7: turn(-1.1), 8: turn(1.5), 9: turn(-1.1), 10: turn(1.5) };
function kin(at, rot, bend, who) {                                         // where every piece is for a pose: at = feet, rot = facing
  const out = [], rig = A.rigOf(who); rig.forEach((b, i) => { const Q = rot.clone(), C = V(); if (!i) { C.set(...b.c).applyQuaternion(rot).add(at); } else { const p = out[b.p], pc = rig[b.p].c; C.set(b.j[0] - pc[0], b.j[1] - pc[1], b.j[2] - pc[2]).applyQuaternion(p.Q).add(p.C); Q.copy(p.Q); if (bend[i]) Q.multiply(bend[i]); C.add(v.set(b.c[0] - b.j[0], b.c[1] - b.j[1], b.c[2] - b.j[2]).applyQuaternion(Q)); } out.push({ C, Q }); }); return out;
}
const footOf = (s, who) => seatRoot(s.at, 1, who), hipOf = who => A.rigOf(who)[0].c, seatHip = (s, who) => { const at = footOf(s, who); at[1] += hipOf(who)[1]; return at; }, whoIs = p => G.whoOf?.(p) ?? G.who ?? 0;
function make(p, { car, i, vel = still, spin, limp = 0, why = '' }) {
  const who = whoIs(p), s = car && car.def.seats(car)[i], low = !car && (p.duck || 0) > .25, at = car ? V(...footOf(s, who)).applyQuaternion(car.q).add(car.p) : V(p.pos.x, p.pos.y - .81 - (low ? .3 : 0), p.pos.z), rot = car ? car.q.clone() : new T.Quaternion().setFromAxisAngle(UP, p.yaw), pose = kin(at, rot, car ? SIT : low ? DUCK : STAND, who), slot = slotOf(p), c0 = pose[0].C, ids = []; let e = null;
  pose.forEach(({ C, Q }, k) => { const l = V(vel.x, vel.y, vel.z); if (spin) l.add(u.copy(C).sub(c0).cross(spin).negate()); const o = spawn(k ? 'limb' + k : 'body', { pos: C.toArray(), rot: qa(Q), vel: l.toArray(), state: k ? { b: e.id, who } : { of: p.id, slot, who, limp, why } }); o.body.setAngvel(u.set(spin?.x || 0, spin?.y || 0, spin?.z || 0).addScaledVector(n.set(Math.random() - .5, Math.random() - .5, Math.random() - .5), limp && k > 1 ? 9 : 2), true); o.nosave = !!limp; if (k) ids.push(o.id); else e = o; });
  e.state.limbs = ids; touch(e); wire(e); return e;
}
function wire(e) {                                                    // joints exist on the host only
  const list = parts(e); if (list.some(o => !o?.body)) return null; const d = { e, list, joints: [], raw: [], wait: new Set(list), t: 0, J: 0, quiet: 0 }; dolls.set(e.id, d); for (const o of list) o.body.setAdditionalSolverIterations(3); for (let i = 1; i < list.length; i++) d.joints.push(A.join(G.R, G.phys, list.map(o => o.body), i, e.state.who)); return d;
}
const groups = (o, g) => { for (let i = 0; i < o.body.numColliders(); i++) o.body.collider(i).setCollisionGroups(g); };
function keen(d) {                                                    // continuous collision only in free flight: on a moving car it makes a body lag one step behind, and tears every belt
  if (d.list.some(o => !o.body)) return; const b = d.e.body, l = b.linvel(); let on = !d.e.state.on && Math.hypot(l.x, l.y, l.z) > 7; if (on) for (const c of G.ents.values()) if (c.def.layer === LAYER.CAR && c.body && !c.mount && c.p.distanceToSquared(d.e.p) < 25) { const k = c.body.linvel(); if (Math.hypot(k.x - l.x, k.y - l.y, k.z - l.z) < 7) { on = false; break; } } if (on !== !!d.ccd) { d.ccd = on; for (const o of d.list) o.body.enableCcd(on); }
}
function clear(d) {                                                   // a limb starts to push things only once it is not inside of any
  if (d.e.state.on?.seat !== undefined || d.e.state.on?.by) return; for (const o of d.wait) { let inside = false; for (let i = 0; i < o.body.numColliders() && !inside; i++) { const c = o.body.collider(i); G.phys.intersectionsWithShape(c.translation(), c.rotation(), c.shape, x => { inside = true; return false; }, undefined, layers(0xffff, SOLID & ~LAYER.GROUND), undefined, o.body, x => { const k = x.parent()?.userData; return !x.isSensor() && !(k && k.def && is(k, 'flesh')); }); } if (!inside) { groups(o, FREE); d.wait.delete(o); } }
}

/* ================= knocked over, but alive ================= */
function limp(p, { vel, spin, why = '' } = {}) {
  if (!G.host || p.dead || G.dev?.god) return null; if (p.limp) { const e = body(p); if (e && vel) shove(e, w.set(vel.x, vel.y, vel.z).sub(e.body.linvel())); return e; } if (!p.col) return null;
  const car = p.seat && get(p.seat.to), i = p.seat?.i; const seat = car ? { car, i } : {}, l = vel || (car?.body ? car.body.velocityAtPoint(p.pos) : p.vel), e0 = l && { x: l.x, y: l.y, z: l.z }; P.drop(p); P.letGo(p); const e = make(p, { ...seat, vel: e0, spin, limp: 1, why }); if (p.seat) P.stand(p); p.col.setEnabled(false); p.vel.set(0, 0, 0); p.limp = { t: 0, still: 0 }; p.runT = 1e9; emit('limp', p); snd('oof', p.eye, .8, .9 + Math.random() * .2); return e;
}
const shove = (e, dv) => { for (const o of parts(e)) if (o?.body) { const m = o.body.mass(); o.body.applyImpulse({ x: dv.x * m, y: dv.y * m, z: dv.z * m }, true); } };
// from lying to standing: with the feet on what is below, beside whatever is in the way
function upright(p, at) {
  const h = ray(v.set(at.x, at.y + .25, at.z), { x: 0, y: -1, z: 0 }, 2.5, LAYER.GROUND | LAYER.CAR), y = Math.max(h ? h.p.y : -1e9, G.height(at.x + G.origin.x, at.z + G.origin.z)); p.on = 0; p.pos.set(at.x, y + .86, at.z);
  const R = G.R, cap = new R.Capsule(.5, .26); for (let k = 0; k < 24; k++) { const a = k * 2.4, r = k * .11; v.set(at.x + Math.sin(a) * r, p.pos.y + (k ? .1 : 0), at.z + Math.cos(a) * r); if (!G.phys.intersectionWithShape(v, { x: 0, y: 0, z: 0, w: 1 }, cap, undefined, layers(0xffff, LAYER.CAR | LAYER.GROUND), p.col, undefined, c => c.shape.type !== R.ShapeType.TriMesh && c.shape.type !== R.ShapeType.HeightField)) { p.pos.copy(v); break; } }
  p.grounded = true; p.duck = .55; p.col.setEnabled(true); p.body.setTranslation(p.pos, true);
}
function getup(p, e) { const at = e.p.clone(), l = e.body.linvel(); remove(e); p.limp = null; upright(p, at); p.vel.set(l.x * .4, 0, l.z * .4); p.runT = G.time + .8; emit('getup', p); }
// Everybody walks in their own game, so a guest stands up there as well: with the place of the lying body they would stand in the ground up to the knees, and never get out
for (const ev of ['getup', 'revive']) on(ev, p => { if (!G.host && p === G.me) { upright(p, p.pos.clone()); p.vel.set(0, 0, 0); } });
// carwreck.js: a car brushed somebody that cars() below did not see coming. The pain is counted there, so the tumble only hurts where it is worse
on('runOver', (p, car, speed) => { if (!G.host || !p?.eye || p.dead || p.limp || p.seat || !(speed > 0)) return; const e = limp(p, { vel: p.vel.clone(), why: 'runover' }), d = e && dolls.get(e.id); if (d) { d.by = car || null; d.peak = Math.min(100, (speed - 2.6) * 7.5); } });
on('thrown', (p, ...a) => {                                           // vehicles.js: somebody leaves through the windscreen
  if (!G.host || !p?.eye) return; const vel = a.find(x => x && Number.isFinite(x.x) && !x.def) || (Array.isArray(a[0]) ? { x: a[0][0], y: a[0][1], z: a[0][2] } : null), k = Math.random, e = limp(p, { vel, spin: V(2 + k() * 3, k() * 2 - 1, k() * 2 - 1), why: 'thrown' }), d = e && dolls.get(e.id); if (d) { d.from = a.find(x => x?.def) || null; d.clear = G.time + 2.5; }   // they start inside their own car: being pushed out of it is not being run over
});

/* ================= measured pushes ================= */
on('impact', (e, f, other) => { if (!is(e, 'flesh')) return; const m = main(e), d = m && dolls.get(m.id); if (!d || other && (is(other, 'flesh') && main(other) === m || other === d.from && G.time < d.clear)) return; d.J += f * STEP * (e.kind === 'limb2' ? 1.5 : 1); d.by = other || d.by; });
const pain = (j, k) => Math.max(0, j - k.soft) * k.per;
function felt(d) {                                                     // one blow is one blow, however often it rattles: only what tops the last one counts
  const j = d.J; d.J = 0; d.peak = (d.peak || 0) * .99; d.quiet -= STEP; if (j < 25) return; const p = G.players.get(d.e.state.of); if (d.quiet <= 0) { snd('bodyThud', d.e.p, clamp(j / 500, .12, 1), clamp(1.25 - j / 1600, .7, 1.25)); d.quiet = .1; if (j > 150) emit('noise', d.e.p.clone(), clamp(j / 900), p || null); }
  const by = d.by; d.by = null; if (!p?.limp || p.dead || d.t < STEP * 2) return; const full = 100 * (1 - Math.exp(-pain(j, TUNE.fall) / 100)), k = Math.max(0, full - (d.peak || 0)); d.peak = Math.max(full, d.peak || 0); D.sum = (D.sum || 0) + k; if (k > .5) emit('hurt', p, k, by && is(by, 'car') ? 'runover' : 'fall');
}
/* one door for everything players do to each other: swings, throws, doors. j is the push in kg m/s */
const lately = new Map();
function strike(p, j, dir, by, thing) {
  if (!G.host || p.dead || D.over) return; const dmg = pain(j, TUNE.item); blow = j; emit('hit', p, dmg, dir.clone(), by || null, thing || null); blow = 0;
} let blow = 0;
on('hit', (t, dmg, dir, by, thing) => {
  if (!G.host || !t?.eye || t.dead || t === by && !blow || !(dmg >= 0)) return;      // what you threw yourself hurts, too, when it comes down on you
  const key = (by?.id || thing?.id || '') + '>' + t.id; if (G.time - (lately.get(key) ?? -9) < .28) return; lately.set(key, G.time); if (lately.size > 60) lately.clear();
  const mine = by?.eye && by !== t, rule = mine ? G.rules?.friendlyDamage ?? 1 : 1, push = (mine ? G.rules?.friendlyShove ?? 1 : 1) * clamp((blow || dmg * 1.6 + 6) / 75, 0, 9), d = w.set(dir?.x || 0, 0, dir?.z || 0); if (d.lengthSq() > 1e-4) d.normalize(); const top = dir?.y < -.7, dv = V(d.x * push, top ? .1 : .8 + push * .35, d.z * push); snd('punch', t.eye, clamp(.35 + push * .2), 1.1 - push * .06);
  if (dmg * rule > .4) emit('hurt', t, dmg * rule, mine ? 'friend' : 'hit'); if (t.dead) { const e = body(t); if (e) shove(e, dv); return; } if (t.limp) return void limp(t, { vel: dv.add(body(t)?.body.linvel() || still) }); if (!t.seat && (dmg * rule > TUNE.ko || push > 3.2)) limp(t, { vel: dv.add(t.vel), why: 'hit' }); else if (!t.seat && push > .15) emit('knock', t, dv);
});
on('hurt', (p, n, why) => { if (p === G.me && !p.dead && (why === 'hit' || why === 'friend')) { const k = clamp(n * .007, .02, .28); p.pitch = clamp(p.pitch + k, -1.5, 1.5); p.yaw += (Math.random() - .5) * k; } });      // the head jerks
on('knock', (p, dv) => { if (p === G.me && !p.dead && !p.seat && dv) { p.vel.add(dv); p.pos.y += .03; p.grounded = false; } });

// Torn sheet metal of a blast (slabs.js) goes past people, and who got away from the machine is not killed by the car coming apart around them
const hot = new Map(), heat = (e, by = null) => { if (G.host && e?.body && e.kind !== 'slab' && !is(e, 'flesh') && e.def.layer !== LAYER.MOB && !e.def.parts) hot.set(e.id, { e, by, t: 0 }); };
on('throw', (p, e) => heat(e, p)); on('unmount', e => heat(e)); on('hang', e => heat(e)); on('tear', e => heat(e)); on('letgo', (p, e) => heat(e, p)); on('drop', (p, e) => heat(e, p));
let sweepN = 0; function sweep() {                                        // nobody has to throw it: whatever moves fast near somebody counts, from a shelf, a wall or a crash
  if (++sweepN % 3) return; for (const e of G.ents.values()) { if (!e.body || e.mount || e.holder || e.def.fixed || e.kind === 'slab' || hot.has(e.id) || e.body.isSleeping()) continue; let near = false; for (const p of G.players.values()) if (!p.dead && p.pos.distanceToSquared(e.p) < 30) near = true; if (!near) continue; const l = e.body.linvel(); if (l.x * l.x + l.y * l.y + l.z * l.z > 4) heat(e); }
}
const calmCar = c => { const l = c.body?.linvel(); return !l || l.x * l.x + l.y * l.y + l.z * l.z < 12; };      // doors, bonnets and boot lids of a car that stands or rolls slowly push nobody over: people open those by hand
function flying() {                                                   // things in the air and doors on their hinges against people
  for (const [id, h] of hot) {
    const { e } = h, b = e.body; h.t += STEP; if (e.gone || !b || e.mount || e.holder || !e.hang && h.t > 6) { hot.delete(id); continue; } if (b.isSleeping()) continue; if (e.hang?.to?.def.parts && calmCar(e.hang.to)) continue; const l = b.linvel(), a = b.angvel(), sp = Math.hypot(l.x, l.y, l.z) + (e.hang ? Math.hypot(a.x, a.y, a.z) : 0); if (sp < 2) continue;
    for (const p of G.players.values()) {
      if (p.dead || p.limp || G.edge?.dead && G.escape?.safe(p) || p === h.by && h.t < .35 || p.pos.distanceToSquared(e.p) > 9 || e.hang && p.seat?.to === e.hang.to.id) continue; let hit = null; if (p.seat) { if (p.eye.distanceTo(e.p) < .42) hit = { p: p.eye, n: n.copy(p.eye).sub(e.p).normalize() }; }
      else for (let i = 0; i < b.numColliders() && !hit; i++) { const c = b.collider(i).contactCollider(p.col, .04 + sp * STEP); if (c) hit = { p: c.point1, n: n.set(c.normal1.x, c.normal1.y, c.normal1.z) }; } if (!hit) continue;
      const at = b.velocityAtPoint(hit.p), base = p.seat && get(p.seat.to)?.body?.linvel() || p.vel; u.set(at.x - base.x, at.y - base.y, at.z - base.z); const go = u.dot(hit.n); if (!p.seat && at.x * hit.n.x + at.y * hit.n.y + at.z * hit.n.z < 1.5) continue; if (go < 2.2 || G.time - (lately.get(id + '/' + p.id) ?? -9) < .5) continue; lately.set(id + '/' + p.id, G.time);
      const m = Math.min(b.mass() * (e.hang ? .4 : 1), 90), j = 1.25 * go / (1 / Math.max(m, .05) + 1 / 75), dir = u.clone().normalize(); b.applyImpulseAtPoint({ x: -hit.n.x * j, y: -hit.n.y * j, z: -hit.n.z * j }, hit.p, true); strike(p, j, dir, h.by, e);
    }
  }
}
const near2 = (p0, p1, a, b) => {                                     // nearest gap between two short lines, by a few looks
  let best = 9, k = 0; for (let i = 0; i <= 6; i++) { v.lerpVectors(p0, p1, i / 6); const t = clamp((v.y - a.y) / Math.max(.01, b.y - a.y)); u.lerpVectors(a, b, t); const d = v.distanceTo(u); if (d < best) { best = d; k = i / 6; } } return [best, k];
}, lo = V(), hi = V(), tip = V();
function swings() {
  for (const p of G.players.values()) {
    const s = p.swing, e = s && get(p.held); if (!s || !s.was || !e?.body || p.dead) { p.tipWas = null; continue; } tip.copy(s.tip); const was = p.tipWas, fast = was ? was.distanceTo(tip) / STEP : 0; (p.tipWas ||= V()).copy(tip); if (!was || fast < 2.5) continue; s.hurtSeen ||= new Set();
    for (const o of G.players.values()) {
      if (o === p || o.dead || s.hurtSeen.has(o.id) || o.pos.distanceToSquared(p.pos) > 25) continue; if (o.seat) { lo.copy(o.eye); lo.y -= .5; hi.copy(o.eye); } else { lo.copy(o.pos); lo.y -= .55; hi.copy(o.eye); } const [d] = near2(p.eye, tip, lo, hi); if (d > .36) continue; u.copy(o.eye).sub(p.eye); const far = u.length(); if (ray(p.eye, u.normalize(), far - .3, LAYER.GROUND)) continue;
      s.hurtSeen.add(o.id); const j = (Math.min(e.def.mass, 9) + 1.4) * Math.min(fast, 16) * .8, dir = w.set(p.dir.x, 0, p.dir.z).normalize().clone(); strike(o, j, dir, p, e);
    }
  }
}
const cap = { s: null };
function cars() {                                                     // a car never meets a standing pillar: whoever is about to be hit goes loose first, and the real contact does the rest
  cap.s ||= new G.R.Capsule(.5, .24); for (const p of G.players.values()) {
    if (p.dead || p.limp || p.seat) continue; for (const e of G.ents.values()) {
      if (!e.body || e.mount || e.def.layer !== LAYER.CAR || e.def.fixed || e.id === p.on || e.def.mass < 90) continue; const d2 = e.p.distanceToSquared(p.pos); if (d2 > 64) continue; const c = e.body.velocityAtPoint(p.pos); u.set(p.vel.x - c.x, 0, p.vel.z - c.z); const sp = u.length(); if (sp < 2.4) continue;
      const h = G.phys.castShape(p.pos, { x: 0, y: 0, z: 0, w: 1 }, u, cap.s, .02, .07, false, undefined, layers(0xffff, LAYER.CAR | LAYER.ITEM), p.col, undefined, x => x.parent() === e.body); if (!h) continue; const N = h.normal1, close = Math.abs(u.x * N.x + u.z * N.z); if (Math.abs(N.y) > .75 || close < 2.4) continue; const own = Math.hypot(c.x, c.z); if (own < 2) continue; limp(p, { why: 'runover' }); break;
    }
  }
}

/* ================= seats and ropes ================= */
const hall = e => G.cars?.[e.state?.body], sitsIn = e => e.def.seats && e.def.layer === LAYER.CAR;
function spots(p, L) {                                                // where whoever lies on your shoulder could go: the car you look at, or the nearest one
  let best = null, bd = 2.2; for (const c of G.ents.values()) { if (c.mount || !c.body || !sitsIn(c) || c.p.distanceToSquared(p.pos) > 49) continue; const C = hall(c); q.copy(c.q).invert(); v.copy(p.pos).sub(c.p).applyQuaternion(q); const d = L?.e && (L.e === c || L.e.mount?.to === c.id) ? -1 : Math.hypot(Math.max(0, Math.abs(v.x) - (C?.W || 1.7) / 2), Math.max(0, Math.abs(v.z) - (C?.L || 4) / 2)); if (d < bd) { bd = d; best = { c, at: v.clone() }; } } if (!best) return {};
  const { c, at: l } = best, C = hall(c); let seat = null, bs = 9; c.def.seats(c).forEach((s, i) => { if (s.roof || P.taken(c, i)) return; const d = Math.hypot(l.x - s.at[0], l.z - s.at[2]) + (i ? 0 : 2.5); if (d < bs) { bs = d; seat = [c.id, i]; } });
  const free = k => ![...mains].some(m => m.state.on?.car === c.id && m.state.on.place === k); return { seat, lay: C?.bed && free('bed') ? [c.id, 'bed'] : C?.slots.roof && C.roof !== false && free('roof') ? [c.id, 'roof'] : null };
}
const anchor = (c, k) => { const C = hall(c); if (k === 'bed') return [0, C.bed.y + .2, (C.bed.z0 + C.bed.z1) / 2]; const r = C.slots.roof?.at || [0, C.H, 0]; return [r[0], Math.max(r[1], C.H || 0) + .16, r[2]]; };
function choices(e, p, held) {
  if (!e || e.state.limp || p.dead || e.state.waking) return []; if (held?.kind === 'serum' && !held.state.used) return [{ id: 'inject', key: 'Mouse0', icon: 'serum', run: () => needle(e) }]; if (held || p.load || e.state.on?.by) return [];
  const out = [{ id: 'lift', key: 'Mouse0', icon: 'hand', text: 'Pick up' }]; if (pocket(p)) out.push({ id: 'unpocket', key: 'KeyH', icon: 'serum' }); return out;
}
function handle(e, id, p, arg) {
  if (!e || !G.host) return; const s = e.state, d = dolls.get(e.id); if (id === 'self') { if (s.of === p.id && p.dead && s.last > 0) { s.last = 0; if (G.save.pocket) delete G.save.pocket[p.id]; rouse(e); } return; } if (p.dead || p.limp || !d || s.limp) return;
  if (id === 'unpocket') return void unpocket(p); if (id === 'inject') { const h = get(p.held); if (h?.kind === 'serum' && !h.state.used && h.p.distanceTo(e.p) < 3.2) { h.state.used = 1; touch(h); rouse(e); } return; }
  if (id === 'lift') { if (!p.seat && !p.held && !p.load && !s.on?.by && !s.waking && parts(e).some(o => o && o.p.distanceTo(p.eye) < 3.4)) shoulder(e, p); return; } if (s.on?.by !== p.id) return;
  if (id === 'putdown') return void unload(e, p, 1.1); if (id === 'toss') return void unload(e, p, 4.6);
  if (id === 'load' && Array.isArray(arg)) { const o = spots(p, p.look), c = get(arg[0]), k = arg[1]; if (!c?.body || c.p.distanceToSquared(p.pos) > 49) return; if (Number.isInteger(k) ? !c.def.seats?.(c)[k] || P.taken(c, k) : k !== o.lay?.[1]) return; if (k === 'roof') { if (!G.lash.useRope(p)) return; e.state.rope = 1; } stow(e, c, k); }
}

/* ================= over the shoulder: hips and chest go where the carrier goes, arms, legs and head dangle ================= */
const SACK = { 1: turn(.5), 2: turn(.25), 3: turn(-1.7, 0, .15), 4: turn(-.2), 5: turn(-1.7, 0, -.15), 6: turn(-.2), 7: turn(-1.35), 8: turn(.55), 9: turn(-1.3), 10: turn(.6) }, FLOP = new T.Quaternion().setFromEuler(new T.Euler(PI / 2, PI, 0, 'YXZ')), HIPS = V(-.36, .46, .17), yawQ = new T.Quaternion();
const slung = (at, yaw, Q, C) => { yawQ.setFromAxisAngle(UP, yaw); C.copy(HIPS).applyQuaternion(yawQ).add(at); Q.copy(yawQ).multiply(FLOP); };
const bearer = e => e.state.on?.by && G.players.get(e.state.on.by), sackQ = new T.Quaternion(), sackC = V(), c0 = V(), hip0 = who => c0.set(...hipOf(who));
const sack = (p, who) => { slung(p.pos, p.yaw, sackQ, sackC); sackC.y -= (p.duck || 0) * .8; return kin(v.copy(hip0(who)).applyQuaternion(sackQ).negate().add(sackC).clone(), sackQ, SACK, who); };
const kine = (d, on) => { for (const i of [0, 1]) d.list[i].body.setBodyType(on ? G.R.RigidBodyType.KinematicPositionBased : G.R.RigidBodyType.Dynamic, true); };
const pose = (d, list, vel) => list.forEach(({ C, Q }, i) => { const o = d.list[i]; place(o, C, Q); o.body.setLinvel(vel || still, true); o.body.setAngvel(still, true); });
function shoulder(e, p) { const d = dolls.get(e.id); if (!d) return; P.letGo(p); if (e.state.on) untie(e); e.state.on = { by: p.id }; p.load = e.id; for (const o of d.list) { groups(o, SAT); o.body.enableCcd(false); } d.ccd = false; d.wait = new Set(d.list); pose(d, sack(p, e.state.who), p.vel); kine(d, true); snd('strain', p.eye, .7); touch(e); }
function bear(d) {
  const e = d.e, p = bearer(e); if (!p || p.dead || p.limp || p.seat) return void unload(e, p, 0); const to = sack(p, e.state.who); if (to[0].C.distanceToSquared(e.p) > 2.5) return pose(d, to, p.vel); for (const i of [0, 1]) { d.list[i].body.setNextKinematicTranslation(to[i].C); d.list[i].body.setNextKinematicRotation(to[i].Q); }
}
function unload(e, p, push) { const d = dolls.get(e.id); if (!e.state.on?.by) return; e.state.on = null; if (p) p.load = 0; touch(e); if (!d) return; kine(d, false); for (const o of d.list) { groups(o, THIN); d.wait.add(o); const m = o.kind === 'body' || o.kind === 'limb1' ? 1 : .9; if (p) o.body.setLinvel({ x: p.vel.x + p.dir.x * push * m, y: (push > 2 ? 1.6 + p.dir.y * push : 0) * m, z: p.vel.z + p.dir.z * push * m }, true); } if (p) snd(push > 2 ? 'swing' : 'cloth', p.eye, .6); }
const LIE = new T.Quaternion().setFromEuler(new T.Euler(-PI / 2, 0, 0));
function stow(e, c, k) {                                               // from the shoulder straight into place, belt and all
  const d = dolls.get(e.id), seat = Number.isInteger(k), p = bearer(e); if (!d) return; kine(d, false); e.state.on = null; if (p) p.load = 0; let at, list; const rot = seat ? c.q.clone() : c.q.clone().multiply(LIE); if (seat) { at = seatHip(c.def.seats(c)[k], e.state.who); } else at = anchor(c, k);
  v.set(...at).applyQuaternion(c.q).add(c.p); list = kin(v.clone().sub(u.copy(hip0(e.state.who)).applyQuaternion(rot)), rot, seat ? SIT : FLAT, e.state.who); pose(d, list, c.body.linvel()); strap(e, c, seat ? { seat: k, at } : { place: k, at }); if (p) snd('strain', p.eye, .5);
}
const FLAT = { 3: turn(-.1, 0, .25), 4: turn(-.2), 5: turn(-.1, 0, -.25), 6: turn(-.2), 7: turn(-.2), 8: turn(.5), 9: turn(-.1), 10: turn(.35) };
const NAMES = (c, k) => { const s = c.def.seats(c)[k], z = c.def.seats(c)[0].at[2]; return k === 0 ? 'behind the wheel' : s.at[2] < z - .4 ? 'on the back seat' : 'in the front seat'; };
G.shoulder = (p, L) => { const e = p.load && get(p.load); if (!e) return null; const o = spots(p, L), out = []; if (o.seat) out.push({ e, id: 'load', key: 'KeyE', icon: 'seat', arg: o.seat, text: 'Put ' + NAMES(get(o.seat[0]), o.seat[1]) }); if (o.lay) out.push({ e, id: 'load', key: 'KeyT', icon: 'rope', arg: o.lay, ...(o.lay[1] === 'roof' && !G.lash.ropeOf(p) ? { run: () => G.tell?.('You need a rope for that.', 3) } : {}), text: o.lay[1] === 'bed' ? 'Lay in the back' : 'Tie on the roof' }); out.push({ e, id: 'putdown', key: 'KeyG', icon: 'hand', text: 'Put down' }, { e, id: 'toss', key: 'Mouse2', icon: 'turn', text: 'Throw' }); return out; };
const loads = () => { for (const p of G.players.values()) p.load = 0; for (const e of mains) { const p = bearer(e); if (p) p.load = e.id; } };
// everybody sees the load exactly on the shoulder it lies on, however late the news of it arrives
const aQ = new T.Quaternion(), aP = V(), tP = V(), tQ = new T.Quaternion();
system({ name: 'shoulder', order: 10.7, fixed: loads, frame() { for (const e of mains) { const p = bearer(e); if (!p || e.gone) continue; const me = p === G.me; if (!me && !p.crew) continue; tP.copy(me ? p.pos : p.crew.root.position); if (!me) tP.y += .83; slung(tP, me ? p.yaw : p.crew.face, tQ, aP); aP.y -= (p.duck || 0) * .8; aQ.copy(e.mesh.quaternion).invert().premultiply(tQ); tP.copy(e.mesh.position); for (const o of parts(e)) if (o) { o.mesh.position.sub(tP).applyQuaternion(aQ).add(aP); o.mesh.quaternion.premultiply(aQ); } } } });
const spring = (d, part, car, at, k = 260, c = 34, rest = 0, own = [0, 0, 0]) => { const j = G.phys.createImpulseJoint(G.R.JointData.spring(rest, k, c, { x: at[0], y: at[1], z: at[2] }, { x: own[0], y: own[1], z: own[2] }), car.body, part.body, true); d.raw.push(j); };
function strap(e, c, { seat, place: spot, at }) {
  const d = dolls.get(e.id); if (!d || !c.body) return; if (e.hang) G.bonds.unhang(e); loose(d); const s = e.state, slot = seat !== undefined ? 'seat:' + seat : 'tied:' + (spot === 'bed' ? 1 : 0); s.on = seat !== undefined ? { car: c.id, seat, at, slot } : { car: c.id, place: spot, at, slot }; if (seat !== undefined) for (const o of d.list) { groups(o, SAT); d.wait.add(o); }                  // a foot through a rusty floor must not meet the road
  G.bonds.hang(e, c, { at, own: [0, 0, 0], strength: 1e9 });                 // no slot name: vehicles.js takes everything with one for a car part
  d.holds = seat !== undefined ? TUNE.belt : TUNE.rope; d.worn = 0; d.cv = null; d.ca = V(); let tag = P.taken(c, seat); if (tag?.kind !== 'strap') { tag = spawn('strap', { pos: e.p.toArray(), state: { b: e.id, of: s.of } }); mount(tag, c, slot, at); } else { tag.state.b = e.id; touch(tag); }
  for (const o of d.list) { o.body.setAdditionalSolverIterations(6); o.body.enableCcd(false); } d.ccd = false;
  if (seat !== undefined) { const pose = kin(V(at[0], at[1] - hipOf(e.state.who)[1], at[2]), new T.Quaternion(), SIT, e.state.who); spring(d, d.list[1], c, pose[1].C.toArray(), 7000, 420, 0); spring(d, d.list[2], c, pose[2].C.toArray(), 420, 34, 0); for (const i of A.FEET) spring(d, d.list[i], c, pose[i].C.toArray(), 260, 26); } else { const flat = kin(V(...at).sub(u.copy(hip0(e.state.who)).applyQuaternion(LIE)), LIE, FLAT, e.state.who); for (const i of [1, ...A.FEET]) { const C = flat[i].C; d.raw.push(G.phys.createImpulseJoint(G.R.JointData.rope(i === 1 ? .08 : .16, { x: C.x, y: C.y, z: C.z }, still), c.body, d.list[i].body, true)); } }
  snd('buckle', e.p, .8); touch(e);
}
const loose = d => { for (const j of d.raw) try { G.phys.removeImpulseJoint(j, true); } catch {} d.raw.length = 0; };
function untie(e) { if (e.state.rope) { e.state.rope = 0; G.lash.freeRope(e.p); } const d = dolls.get(e.id); if (e.hang) G.bonds.unhang(e); if (e.state.on?.by) return unload(e, bearer(e), 0); if (d) { loose(d); for (const o of d.list) { groups(o, THIN); d.wait.add(o); o.body?.wakeUp(); } } for (const s of [...G.ents.values()]) if (s.kind === 'strap' && s.state.b === e.id) remove(s); if (e.state.on) { e.state.on = null; touch(e); snd('buckle', e.p, .7, .8); } }
on('tug', (e, p, f) => {                                               // a hand alone weighs two kilos: the arm that pulls it feels the whole body behind it, up to the same 750 N
  if (!G.host || !e.body || !is(e, 'flesh') || !p.tug?.p || !p.dir) return; const g = p.tug, m = e.body.mass(); if (m >= 10) return; w.copy(p.eye).addScaledVector(p.dir, g.d); w.x -= g.p[0]; w.y -= g.p[1]; w.z -= g.p[2]; const F = Math.min((10 - m) * 70 * w.length(), 750 - Math.min(750, f)); if (F <= 0 || w.lengthSq() < 1e-6) return; w.setLength(F * STEP); e.body.applyImpulse({ x: w.x, y: w.y, z: w.z }, true);
});
on('tear', e => { if (G.host && e.kind === 'body') { snd('rope_snap', e.p, 1); e.state.rope = 0; untie(e); } }); on('remove', c => { if (G.host && c.def.seats) for (const m of [...mains]) if (m.state.on?.car === c.id) untie(m); });

/* ================= dying ================= */
on('death', (p, why) => {
  if (!G.host) return; let e = body(p); const pocketed = !!pocket(p); if (e && p.limp) { e.state.limp = 0; e.state.why = why || ''; for (const o of parts(e)) if (o) o.nosave = false; p.limp = null; }
  else { if (e) remove(e); const car = p.lastSeat && get(p.lastSeat.to), i = p.lastSeat?.i; if (car?.def.seats && car.def.seats(car)[i] && !car.def.seats(car)[i].roof && !P.taken(car, i)) { e = make(p, { car, i, vel: car.body?.linvel() || still, why }); const at = seatHip(car.def.seats(car)[i], e.state.who); if (car.body && sitsIn(car)) strap(e, car, { seat: i, at }); } else e = make(p, { vel: p.vel, why }); }
  p.vel.set(0, 0, 0); p.on = 0; e.state.last = 0; if (pocketed) { if (others(p).length) { const at = parts(e)[1].p; delete G.save.pocket[p.id]; if (G.defs.serum) spawn('serum', { pos: [at.x, at.y + .3, at.z], vel: [e.body.linvel().x, 1.5, e.body.linvel().z] }); } else e.state.last = TUNE.last; } touch(e); D.since = G.time; snd('lifeOut', e.p, .7);
});
// Out of the body at once (respawn.js): it goes, together with its ropes and belts. Gives the place where it lay
D.free = p => { const e = body(p); if (!e) return null; const at = e.p.clone(); e.state.waking = 0; if (e.state.on || e.state.rope || e.hang) untie(e); remove(e); return at; };
function rouse(e, sec = TUNE.wake) { const d = dolls.get(e.id), p = G.players.get(e.state.of); if (!d || !p?.dead || d.wake) return; d.wake = G.time + sec; e.state.waking = 1; touch(e); snd('serum', e.p, 1); }
/* Nobody left on their feet: everyone may climb out of the well (limbo.js), three times a trip. hope(p): is it still going on? Not after the bomb, and not for ever */
const fell = new Set(); on('death', p => fell.delete(p.id)); on('limboFell', p => { if (G.host && p?.dead && !others(p).length) fell.add(p.id); });
const hope = p => !!G.limbo && !fell.has(p.id) && body(p)?.state.why !== 'bomb' && G.time - (D.dark ?? G.time) < TUNE.climb;
// On the stretcher of an ambulance, wherever the body was: it lies there for a moment, then stands beside it. at = middle of the stretcher, foot = the free floor, both in the world
D.raise = (p, at, foot, yaw) => {
  if (!G.host || !p?.dead) return; let e = body(p); if (e?.state.waking) return; if (e?.state.on) untie(e); if (!e) e = make(p, { why: 'lost' }); const d = dolls.get(e.id); if (!d) return void P.revive(p, foot.clone().setY(foot.y + .86), 100);
  const rot = new T.Quaternion().setFromAxisAngle(UP, yaw).multiply(LIE); pose(d, kin(at.clone().sub(u.copy(hip0(e.state.who)).applyQuaternion(rot)), rot, FLAT, e.state.who)); d.foot = [foot.clone(), yaw]; rouse(e);
};
function alive(d) {                                                   // the heart argues for a moment, then agrees
  const e = d.e, p = G.players.get(e.state.of), left = d.wake - G.time; if ((d.beat = (d.beat || 0) - STEP) <= 0) { d.beat = lerp(.13, .4, clamp(left / TUNE.wake)); const k = 1.6 * (1.2 - clamp(left / TUNE.wake) * .7); for (const [i, up] of [[1, 1], [4, .8], [6, .8], [8, .6], [10, .6]]) { const o = d.list[i], m = o.body.mass(); o.body.applyImpulse({ x: (Math.random() - .5) * m * k, y: m * k * up, z: (Math.random() - .5) * m * k }, true); } snd('heartKick', e.p, .8, 1.3 - clamp(left / TUNE.wake) * .4); }
  if (d.foot && left < .4) { pose(d, kin(d.foot[0], new T.Quaternion().setFromAxisAngle(UP, d.foot[1]), STAND, e.state.who)); d.foot = null; d.whole = 1; }
  if (left > 0) return; if (!p?.dead) { d.wake = 0; e.state.waking = 0; return; } if (e.state.on?.by) untie(e); const on = e.state.on, car = on?.seat !== undefined && get(on.car); if (car) { const at = V(...on.at).applyQuaternion(car.q).add(car.p); untie(e); remove(e); P.revive(p, at, TUNE.hp); P.sit(p, car, on.seat); } else { if (on) untie(e); const from = e; p.limp = null; P.revive(p, from.p.clone(), d.whole ? 100 : TUNE.hp); getup(p, from); } snd('gasp', p.eye, 1); emit('noise', p.pos.clone(), .4, p);
}
/* a serum fits in the chest pocket: one last chance for whoever travels alone */
const pocket = p => G.save?.pocket?.[p.id];
function unpocket(p) { if (!pocket(p) || p.held || p.dead) return; delete G.save.pocket[p.id]; const e = spawn('serum', { pos: p.eye.clone().addScaledVector(p.dir, .6).toArray() }); P.grab(p, e); snd('pocket', p.eye, .6, 1.1); }
// a body that goes limp is eleven pieces nobody has seen before, and a crash is the worst moment to wait for them (up to eleven seconds on Windows): cut out and made known while the game starts
on('ready', () => { const who = G.who ?? 0, g = new T.Group(); A.RIG.forEach((b, i) => g.add(A.limbModel(who, i))); load(who).then(() => (G.rehearse || G.newcomer)?.(g)); if (G.rehearse) { const f = figure(who); f.ready.then(() => G.rehearse(f.root)); } });      // and the whole body, for whoever sits down in front of a mirror
on('ready', () => {
  if (G.rescue) G.rescue.owner = 'death'; G.rules = { friendlyShove: 1, ...G.rules, friendlyDamage: 1 }; G.net?.share?.('knock', 'ad'); G.net?.share?.('gameover', 'n'); for (const n of ['limboWon', 'limboFell']) G.net?.share?.(n, 'a', { up: (g, a) => a[0] === g.p && g.p.dead });
  const s = G.defs.serum; if (s) { const uses = s.uses, deed = s.act; s.uses = (e, p, L) => [...(uses?.(e, p, L) || []), ...(!e.state.used && !pocket(p) ? [{ id: 'pocket', key: 'KeyH', icon: 'pocket' }] : [])]; s.act = (e, id, p, arg) => { if (id !== 'pocket') return deed?.(e, id, p, arg); if (e.state.used || pocket(p) || p.held !== e.id) return; (G.save.pocket ||= {})[p.id] = 1; P.drop(p); remove(e); snd('pocket', p.eye, .7); }; }
});
on('limboWon', p => { if (!G.host || !p?.dead) return; const e = body(p); if (e) rouse(e, TUNE.born); else P.revive(p, others(p)[0]?.pos.clone(), TUNE.hp); });
on('leave', p => { if (!G.host) return; if (p.limp) { const e = body(p); if (e) remove(e); } D.since = G.time + 25; });          // whoever dropped out may be back in a moment
on('restored', () => {                                                // joints are not saved, only where everything lay
  for (const e of [...mains]) { if (e.state.limp) { remove(e); continue; } const on = e.state.on; if (!wire(e)) { remove(e); continue; } if (on) { const c = get(on.car); e.state.on = null; if (c) strap(e, c, on); else touch(e); } } const p = G.me; if (p.dead && !body(p)) make(p, { why: 'cold' }); D.since = G.time + (Object.keys(G.roster || {}).length ? 40 : 0);
});

/* ================= every step ================= */
system({ name: 'death', order: 14,
  fixed() {
    const me = G.me; if (me && (me.limp || me.dead)) me.vel.set(0, 0, 0); if (!G.host) { if (me?.limp) { const e = body(me); if (e) me.pos.copy(e.p); } if (me?.dead) stray(me); return; } swings(); cars(); sweep(); flying();
    for (const p of G.players.values()) if (p.limp) { const e = body(p); if (!e) { p.limp = null; p.col.setEnabled(true); continue; } const l = e.body.linvel(), sp = Math.hypot(l.x, l.y, l.z), t = p.limp.t += STEP; p.limp.still = sp < .9 ? p.limp.still + STEP : 0; p.pos.copy(e.p); p.on = 0; if (t > 1 && p.limp.still > .3 || t > 3 && sp < 2.5 || t > 6) getup(p, e); } else if (p.dead) stray(p);
    for (const d of dolls.values()) { d.t += STEP; if (d.wait.size) clear(d); if (d.ccd || (d.n = (d.n || 0) + 1) % 6 === 1) keen(d); if (d.e.state.on?.by) bear(d); if (d.wake) alive(d); if (d.e.state.last > 0) { const s = d.e.state, was = Math.ceil(s.last); s.last = Math.max(0, s.last - STEP); if (Math.ceil(s.last) !== was) { touch(d.e); D.since = G.time; } } }
    if ([...G.players.values()].some(p => !p.dead)) { D.dark = undefined; fell.clear(); } else D.dark ??= G.time;
    if (!D.over && G.players.size && G.time - (D.since || 0) > TUNE.linger) { let all = true; for (const p of G.players.values()) if (!p.dead || body(p)?.state.waking || body(p)?.state.last > 0 || hope(p)) all = false; if (all) { D.over = 1; emit('gameover', Math.max(0, G.me.pos.z + G.origin.z) / 1000); } }
  },
  after() { if (G.host) for (const d of [...dolls.values()]) felt(d); const p = G.me; if (p && (p.limp || p.dead) && cam.live) { p.eye.copy(cam.p); p.dir.set(0, 0, -1).applyQuaternion(cam.q); } } });
// bonds.js counts a stretched joint as damage. A fast car sometimes arrives one step late (its continuous collision), which looks like a stretch and is none: only a gap that lasts is real.
// What the belt has to hold is 75 kg times how hard the car itself is stopped.
system({ name: 'death-belts', order: 94, after() { if (G.host) for (const d of dolls.values()) { const h = d.e.hang; d.at = null; if (!h || !h.to.body || !d.e.state.on) continue; const l = h.to.body.velocityAtPoint(d.e.p); if (d.cv) { u.set(l.x - d.cv.x, l.y - d.cv.y, l.z - d.cv.z).divideScalar(STEP); d.ca.lerp(u, .22); const pull = 75 * d.ca.length(); d.pull = Math.max(pull, (d.pull || 0) * .99); if (h.t > .4 && pull > d.holds && (d.worn += ((pull / d.holds - 1) * .6 + .15) * .4) >= 1) { G.bonds.unhang(d.e, true); continue; } } d.cv = l; v.set(...h.at).applyQuaternion(h.to.q).add(h.to.p); const gap = v.distanceTo(d.e.p); d.late = gap > .05 + Math.hypot(l.x, l.y, l.z) * STEP * 1.2 ? (d.late || 0) + 1 : 0; if (gap > .05 && d.late < 8) { d.at = h.at; h.at = v.copy(d.e.p).sub(h.to.p).applyQuaternion(q.copy(h.to.q).invert()).toArray(); } } } });
system({ name: 'death-belts-back', order: 96, after() { if (G.host) for (const d of dolls.values()) if (d.at) { if (d.e.hang) d.e.hang.at = d.at; d.at = null; } } });
function stray(p) { const e = body(p); if (e) p.pos.copy(e.p); p.on = 0; p.body?.setNextKinematicTranslation(p.pos); }       // the dead stay with their body, wherever it is carried

/* ================= seeing it from inside ================= */
const cam = { p: V(), q: new T.Quaternion(), live: false, t: 0, from: V(), fq: new T.Quaternion(), back: 0, lid: 0, dead: 0 }, m4 = new T.Matrix4(), at = V(), f1 = V(), u1 = V(), r1 = V();
function inside(e, dt, first) {                                       // the camera sits in the head but refuses to roll all the way with it
  const h = parts(e)[A.HEAD]; if (!h) return false; h.mesh.updateWorldMatrix(true, false); const Q = h.mesh.quaternion; at.set(0, .02, .1).applyQuaternion(Q).add(h.mesh.position); at.y = Math.max(at.y, G.height(at.x + G.origin.x, at.z + G.origin.z) + .12); f1.set(0, 0, 1).applyQuaternion(Q); f1.y *= .55; if (f1.lengthSq() < .05) f1.set(0, 0, 1).applyQuaternion(cam.q).negate(); f1.normalize().negate(); u1.set(0, 1, 0).applyQuaternion(Q).multiplyScalar(.3).add(UP); r1.crossVectors(u1, f1).normalize(); u1.crossVectors(f1, r1); q.setFromRotationMatrix(m4.makeBasis(r1, u1, f1));
  if (first) { cam.p.copy(at); } else { const k = 1 - Math.exp(-16 * dt); if (cam.p.distanceToSquared(at) > 9) cam.p.copy(at); else cam.p.lerp(at, k); cam.q.slerp(q, 1 - Math.exp(-5.5 * dt)); } return true;
}
function setMode(m) { if (m === D.mode || !G.me?.dead) return; if (m === 'limbo') { if (!G.limbo?.start || D.over || body(G.me)?.state.why === 'bomb' || body(G.me)?.state.waking) return; if (G.limbo.start(G.me)) { D.mode = m; cam.lid = 1; } } else if (!others(G.me).length && G.limbo?.active) return; else { D.mode = 'eyes'; cam.lid = 1; G.limbo?.stop?.(); } }
const outOf = (e, from, r = .62) => { const h = !e.gone && parts(e)[A.HEAD]; return !h || h.mesh.getWorldPosition(u).distanceTo(from) > r; };      // is the eye clear of its own head? Until then glasses, hats and hoods would stand in the picture as a frame
const unhide = from => { const out = outOf(hid, from); if (!hid.gone) showHead(hid, out); if (out) hid = null; };                       // every frame: what hides far things would switch the head on again
const showHead = (e, yes) => { const h = e && parts(e)[A.HEAD]; if (h) h.mesh.visible = yes; };
on('death', p => { if (p === G.me) { cam.dead = 0; cam.tried = 0; D.mode = 'eyes'; } }); on('revive', p => { if (p !== G.me) return; const e = body(p); if (e && !G.host) p.pos.copy(e.p); D.mode = 'eyes'; cam.lid = G.limbo?.white > .5 ? 0 : 1; p.duck = .5; }); on('revive', p => { p.safe = G.time + 3; });      // whatever killed them may still be standing there
const ui = document.createElement('div'); ui.id = 'after'; const lid = document.createElement('div'); lid.id = 'lid'; document.head.append(Object.assign(document.createElement('style'), { textContent: `
#lid{position:fixed;inset:0;background:#0b0807;opacity:0;pointer-events:none}#after{position:fixed;right:4vw;bottom:5vh;display:none;align-items:center;gap:7px;color:#f6e6c8;pointer-events:none;filter:drop-shadow(0 1px 2px #000a)}#after.on{display:flex}#after svg{opacity:.35;transition:opacity .2s}#after svg.now{opacity:1}body.callers #after svg:first-of-type{opacity:1;animation:last .45s infinite alternate}#after.last{right:50%;transform:translateX(50%);bottom:14vh;animation:last .5s infinite alternate}#after.last svg{opacity:1;width:34px;height:34px}@keyframes last{to{opacity:.35}}@media(prefers-reduced-motion:reduce){#after{animation:none!important}}.over #dot,.over #hints,.over #after{display:none!important}` }));
document.body.append(lid, ui); addIcon('serum', 'M4 20l4-4M7 13l4 4 7-7-4-4zM15 4l5 5M12 8l4 4'); addIcon('pocket', 'M5 4h14v10a7 7 0 01-14 0zM5 8h14M12 8v3'); addIcon('rope', 'M4 8c4-5 12-5 16 0M4 16c4 5 12 5 16 0M9 5v14M15 5v14'); addIcon('unbelt', 'M3 12h6M15 12h6M9 8v8M15 8v8'); addIcon('eye', 'M2 12c5-8 15-8 20 0-5 8-15 8-20 0zM12 9a3 3 0 100 6 3 3 0 000-6z'); addIcon('lantern', 'M9 3h6M8 7h8l1 12H7zM12 3v4M12 11v4M6 21h12'); let shown = '';
function badge(kind) { if (kind === shown) return; shown = kind; ui.className = kind ? kind.startsWith('last') ? 'on last' : 'on' : ''; if (!kind) return; const I = (n, on) => G.hud.icon(n, 22).replace('<svg', `<svg class="${on ? 'now' : ''}"`); ui.innerHTML = kind.startsWith('last') ? `<kbd>H</kbd>${I('serum', 1)}` : `<kbd>Tab</kbd>${I('eye', kind === 'eyes')}${I('lantern', kind === 'limbo')}`; }

/* the needle: keep the button down and lean on it with the mouse. The hand pushes the real thing against the chest */
let jab = null; const needle = e => { if (jab || !input.capture('serum')) return; jab = { e, k: 0, t: 0, d: G.me.grip.dist, tick: 0 }; snd('serumCap', G.me.eye, .6); };
function press(p, dt) {
  const j = jab, h = get(p.held), done = why => { input.release('serum'); if (get(p.held)) p.grip.dist = j.d; jab = null; G.hud.hint([], 0, false); }; j.t += dt; if (!h || h.kind !== 'serum' || p.dead || p.limp || j.e.gone || !input.held('Mouse0') || j.t > 15) return done();
  const c = parts(j.e)[1], far = c ? c.p.distanceTo(p.eye) : 9; if (far > 3.2) return done(); j.k = clamp(j.k + Math.max(0, input.dy) * .008 - dt * .06); p.grip.dist = lerp(.62, Math.max(.7, far - .16), smooth(0, .55, j.k)); if ((j.tick += Math.max(0, input.dy)) > 40) { j.tick = 0; snd('plunger', p.eye, .5, .8 + j.k * .8); } G.hud.hint([{ key: 'Mouse0', icon: 'serum' }], j.k, false); if (j.k >= 1) { act(j.e, 'inject'); done(); }
}

let selfT = 0, veilT = 0, hid = null;
system({ name: 'death-keys', order: 9.5, frame(dt) {                  // before player.js empties the input
  const p = G.me; if (!p) return; if (jab) press(p, dt); if (p.limp && !D.over) { if (input.owner !== 'limp' && input.capture('limp')) G.hud.hint([], 0, false); } else input.release('limp'); if (!p.dead || D.over) { selfT = 0; return; } const e = body(p);
  if (e?.state.last > 0) { selfT = input.held('KeyH') ? selfT + dt : 0; if (selfT > .7) { selfT = 0; if (G.host) act(e, 'self'); else emit('ask', { e: e.id, id: 'self' }); } return; }
  if (input.pressed('Tab')) setMode(D.mode === 'eyes' ? 'limbo' : 'eyes');
} });
system({ name: 'death-view', order: 11, frame(dt) {
  const p = G.me; if (!p) return; if (scene.on) return ending(dt); const e = body(p), out = p.limp || p.dead; let live = false, first = !cam.live; veilT = 0; G.noHands = !!p.limp || (G.noHands && p.limp); if (first && out) { cam.p.copy(G.camera.position); cam.q.copy(G.camera.quaternion); first = false; }
  if (p.limp && e) { live = inside(e, dt, first); showHead(e, false); hid = e; }
  else if (p.dead) {
    cam.dead += dt; const l = others(p), last = e?.state.last > 0; if (e) { live = inside(e, dt, first); showHead(e, false); hid = e; } veilT = last ? .45 : smooth(.4, 2.4, cam.dead) * .22;                  // your own eyes, half shut, wherever your friends take you
    if (D.mode === 'limbo' && !G.limbo?.active) { D.mode = 'eyes'; cam.lid = 1; } badge(last ? 'last' : l.length && G.limbo?.open && cam.dead > 2.6 ? D.mode : ''); if (l.length) cam.tried = 0; else if (D.mode === 'eyes' && !cam.tried && !D.over && cam.dead > 2.4 && !last && !e?.state.waking) { cam.tried = 1; setMode('limbo'); }                  // nobody can come for you: climb
  } if (!p.dead) { badge(''); }
  if (live) { G.camera.position.copy(cam.p); G.camera.quaternion.copy(cam.q); cam.back = .8; } else if (cam.back > 0) { if (hid) unhide(cam.p); cam.back -= dt; const k = smooth(0, 1, 1 - cam.back / .8); if (cam.p.distanceToSquared(p.eye) < 16) { cam.p.lerp(p.eye, k); cam.q.slerp(p.camq, k); G.camera.position.copy(cam.p); G.camera.quaternion.copy(cam.q); } else cam.back = 0; }
  cam.live = live; cam.lid = Math.max(0, cam.lid - dt * 1.4); const o = Math.max(cam.lid, veilT); if (o !== cam.shown) { cam.shown = o; lid.style.opacity = o; }
} });
on('rebase', (dx, dz, k) => { if (k?.me) return; cam.p.x -= dx; cam.p.z -= dz; for (const o of [scene.at, scene.p]) { o.x -= dx; o.z -= dz; } });

/* ================= the last page: nobody left, one post more beside the road ================= */
const scene = { on: false, t: 0, at: V(), p: V(), q: new T.Quaternion(), post: null, side: 1 };
// somebody pressed Respawn on the last page: the trip was not over after all
on('revive', () => { D.over = 0; D.since = G.time; if (!scene.on) return; const s = scene; G.scene.remove(s.post); s.roll?.box.remove(); Object.assign(s, { on: false, t: 0, post: null, roll: null, up: 0, lit: 0, still: false, quick: false, done: false, go: undefined }); document.body.classList.remove('over'); lid.style.opacity = 0; cam.shown = 0; });
on('gameover', km => {
  if (scene.on) return; D.over = 1; if (G.limbo?.active) G.limbo.stop?.(); if (jab) { input.release('serum'); jab = null; } badge(''); const p = G.me, e = body(p) || [...mains][0]; scene.on = true; scene.t = 0; scene.at.copy(e ? e.p : p.pos); scene.p.copy(G.camera.position); scene.q.copy(G.camera.quaternion); document.body.classList.add('over'); snd('tripEnd', scene.at, .8);
  const X = scene.at.x + G.origin.x, Z = scene.at.z + G.origin.z, road = G.roadX(Z); scene.side = X >= road ? 1 : -1; const x = scene.at.x + .95 * scene.side, z = scene.at.z + .5; scene.post = A.lastPost(e?.state.slot || 0, km || 0); scene.y = G.height(x + G.origin.x, z + G.origin.z); scene.post.position.set(x, scene.y - 1.4, z); scene.post.rotation.set(0, .35 * scene.side, .05); scene.post.userData.jar.visible = false; G.scene.add(scene.post); scene.roll = credits(G.save?.far || km || 0);
});
/* what the trip was made of, rolling up over the last picture like the names after a film */
const ROLL = 27, STILL = 7.5 + ROLL;      // STILL: the lines have arrived in the middle of the picture. There they stay until Enter
 document.head.append(Object.assign(document.createElement('style'), { textContent: `body.over :is(#gauges,#slots,#purse,#gear,#errands,#coach,#held,#step,#toast,#hints,#dot,#stats){opacity:0!important;transition:opacity 1s}#roll{position:fixed;inset:0;overflow:hidden;z-index:4;pointer-events:none;color:#f0e2c2;text-align:center;text-shadow:0 2px 6px #000}#roll>div{position:absolute;left:50%;top:100%;transform-origin:50% 0;width:min(720px,88vw);will-change:transform}#roll h2{font-size:clamp(34px,6vh,64px);line-height:1;margin:0 0 7vh}#roll dl{display:grid;grid-template-columns:1fr 1fr;gap:2.1vh 28px;margin:0;font-size:clamp(18px,3vh,30px);line-height:1.15}#roll dt{text-align:right;opacity:.72}#roll dd{margin:0;text-align:left;font-weight:800;color:#ffb469;font-variant-numeric:tabular-nums}#roll figure{position:absolute;margin:0;--w:min(20.5vh,calc((100vw - 640px)/2 - 5vw));width:var(--w);padding:calc(var(--w)*.075) calc(var(--w)*.075) calc(var(--w)*.24);background:#d9d1bd;box-shadow:0 6px 22px #000a;transform:translateY(-50%) rotate(var(--a))}#roll figure.l{left:calc(3vw + var(--x))}#roll figure.r{right:calc(3vw + var(--x))}#roll figure img{display:block;width:100%;aspect-ratio:1}@media(max-width:900px){#roll figure{display:none}}#roll p{position:absolute;right:4vw;bottom:3vh;margin:0;font-size:16px;opacity:.6}` }));
addEventListener('keydown', e => { if (scene.on && e.code === 'Space') scene.quick = true; if (scene.on && scene.still && G.host && !e.repeat && (e.code === 'Enter' || e.code === 'NumpadEnter')) scene.go ??= scene.t; }); addEventListener('keyup', e => { if (e.code === 'Space') scene.quick = false; });
/* photos of the trip (photos.js), stuck left and right of the lines: up to six, from the whole way, the last one always */
function stuck(box) { const l = G.photos?.trip() || [], n = Math.min(6, l.length), out = []; for (let i = 0; i < n; i++) { const k = l[n < 2 ? l.length - 1 : Math.round(i * (l.length - 1) / (n - 1))], f = document.createElement('figure'), m = new Image(); m.src = G.photos.src(k); f.append(m); f.className = i % 2 ? 'r' : 'l'; const rows = Math.ceil((n - i % 2) / 2), row = i >> 1; f.style.top = `${50 + (row - (rows - 1) / 2) * 29 - (i % 2 ? 3 : 1)}%`; f.style.setProperty('--a', [-4, 3, 2.5, -3, -2, 4][i] + 'deg'); f.style.setProperty('--x', [0, 1.4, 2, 0, .4, 1.8][i] + 'vw'); f.style.opacity = 0; box.append(f); out.push(f); } return out; }
function credits(km) { const box = document.createElement('div'), in1 = document.createElement('div'), dl = document.createElement('dl'), h = document.createElement('h2'), tip = document.createElement('p'); box.id = 'roll'; h.textContent = 'The trip ends here'; tip.textContent = 'Space: faster'; for (const [a, b] of G.tally?.lines(km) || []) dl.append(Object.assign(document.createElement('dt'), { textContent: a }), Object.assign(document.createElement('dd'), { textContent: b })); in1.append(h, dl); box.append(in1, tip); const pics = stuck(box); box.style.opacity = 0; document.body.append(box); return { box, in1, tip, pics }; }
function ending(dt) {
  if (hid) unhide(scene.p);
  const s = scene, t = s.t += dt * (s.quick && s.t > 1 && !s.still ? 7 : 1), k = smooth(.4, 16, t), a = k * .9 * s.side + 2.6, r = lerp(2.6, 15, k * k), h = lerp(1.1, 17, k * k * k); at.set(s.at.x - Math.sin(a) * r * s.side, Math.max(s.at.y, s.y) + h, s.at.z - Math.abs(Math.cos(a)) * r); at.y = Math.max(at.y, G.height(at.x + G.origin.x, at.z + G.origin.z) + .5); s.p.lerp(at, 1 - Math.exp(-1.3 * dt)); f1.copy(s.at); f1.y += .35 + k * .3; m4.lookAt(s.p, f1, UP); s.q.slerp(q.setFromRotationMatrix(m4), 1 - Math.exp(-1.8 * dt)); G.camera.position.copy(s.p); G.camera.quaternion.copy(s.q);
  const rise = smooth(2.6, 4.6, t); s.post.position.y = s.y - 1.4 * (1 - rise) + (rise > 0 && rise < 1 ? Math.sin(t * 60) * .006 : 0); if (rise > 0 && !s.up) { s.up = 1; snd('postRise', s.post.position, .7); } if (t > 5.4 && !s.lit) { s.lit = 1; s.post.userData.jar.visible = true; snd('jarLight', s.post.position, .6); } lid.style.opacity = Math.max(smooth(.8, 0, t) * .6, smooth(7, 11, t) * .82, s.go !== undefined ? smooth(0, 1.4, t - s.go) : 0); { const r = s.roll, u = clamp((t - 7.5) / ROLL); r.box.style.opacity = smooth(6, 7.5, t) * (s.go !== undefined ? smooth(1, 0, t - s.go) : 1); r.pics.forEach((f, i) => { f.style.opacity = smooth(0, 1.6, t - 9 - i * 3.2); }); if (u > 0) { const h = r.in1.offsetHeight, H = innerHeight, k = Math.min(1, H * .86 / h); r.in1.style.transform = `translate(-50%,${(-(1 - (1 - u) ** 1.35) * (H + h * k) / 2).toFixed(1)}px) scale(${k.toFixed(3)})`; } if (t > STILL && !s.still) { s.still = true; r.tip.textContent = G.host ? 'Enter: new trip' : 'The host starts the next trip'; } }
  if (s.go !== undefined && t - s.go > 1.5 && !s.done) { s.done = true; if (!D.hold && G.host) { emit('newtrip'); if (G.keep) G.keep.forget(); else location.reload(); } }
}
