// Ropes: they hold a load or another car, and let go when they are asked for too much. One rope per load; untied it lies there again, torn it is gone. Only imported by mods/vehicles.js.
import * as T from 'three';
import { G, STEP, on, emit, get, touch, mount, unmount, spawn, remove, act } from './core.js';
import { strapGeo } from './art/robots.js';
import { drop, inBoot } from './player.js';
import { hang, unhang } from './bonds.js';
import { clamp } from './lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), d = V(), q = new T.Quaternion(), lashed = new Set(), ropes = new Set(), queue = new Set(), UP = V(0, 1, 0);
export const isLash = slot => typeof slot === 'string' && slot.startsWith('load');
const inCar = (e, p) => a.copy(p).sub(e.p).applyQuaternion(q.copy(e.q).invert()).toArray().map(n => +n.toFixed(3)), out = (e, l, o) => o.set(...l).applyQuaternion(e.q).add(e.p);
const vel = (e, p, o) => { const l = e.body.linvel(), w = e.body.angvel(), m = e.body.worldCom(); c.set(p.x - m.x, p.y - m.y, p.z - m.z); return o.set(w.x, w.y, w.z).cross(c).add(d.set(l.x, l.y, l.z)); };

// (the colliders are switched off and on, so that the contact it was resting on is forgotten: joint and contact would push against each other)
/* ---------- a load tied down: a stiff joint, not glue. It rides with its own weight and goes flying when the strap snaps ---------- */
const HOLD = { strap: 1, rope: .8, tape: .5 };
/* the rope somebody has: in the hand or in a pocket */
export const isRope = e => !!e && (e.kind === 'towrope' || e.kind === 'strapRoll') && !e.state.tie;
export const ropeOf = p => { const h = p && get(p.held); return isRope(h) ? h : G.pockets?.bag(p)?.items.find(isRope) || null; };
export function useRope(p) { const r = ropeOf(p); if (!r) return false; if (p.held === r.id) drop(p); else if (r.mount) unmount(r); remove(r); return true; }
export const freeRope = at => spawn('towrope', { pos: [at.x, at.y + .5, at.z] });
export function lash(e, to, kind) { if (e.holder) { const p = G.players.get(e.holder); if (p) drop(p); } if (!hang(e, to, { axis: 'fixed', slot: 'load' + e.id, strength: 1e9 })) return false; e.body.enableCcd(false); e.tied = clamp(e.def.mass * 58, 1000, 30000) * HOLD[kind]; for (let i = 0; i < e.body.numColliders(); i++) { const k = e.body.collider(i); k.setEnabled(false); k.setEnabled(true); } if (kind !== 'strap') e.state.lash = kind; lashed.add(e); touch(e); return true; }
export function unlash(e, torn) { lashed.delete(e); const k = e.state.lash || 'strap', had = e.state.lash || e.state.strap; if (e.state.lash) e.state.lash = 0; if (e.state.strap) e.state.strap = 0; if (e.hang) unhang(e); if (e.gone || !had) return; touch(e); if (torn) { e.state.tore = +G.time.toFixed(1); G.sfx.play(k === 'tape' ? 'tape_rip' : 'rope_snap', e.p, 1); emit('noise', e.p, .5, null); } else if (k !== 'tape') { G.sfx.play('rope_tie', e.p, .5, .85); freeRope(e.p); } }
on('mount', (e, to, slot) => { if (G.host && isLash(slot) && e.state.strap && to.rt) queue.add(e); });
on('tear', (e, to, slot) => { if (isLash(slot)) unlash(e, true); });
on('crash', (c, dv) => { if (!G.host || !c?.rt || !(dv > 3)) return; for (const e of [...lashed]) if (e.hang?.to === c) { if (dv <= 6) e.hang.hp -= (dv - 3) / 4; if (dv > 6 || e.hang.hp <= 0) unhang(e, true); } });      // dv: metres a second lost in one blow. From about 30 km/h into a wall every rope breaks
on('grab', (p, e) => { if (G.host && e.hang && e.state.lash) unlash(e); });
on('remove', e => { lashed.delete(e); ropes.delete(e); queue.delete(e); if (e.kind === 'towrope') cut(e); else if (e.rt) for (const r of [...ropes]) if (r.state.tie && (r.state.tie.a[0] === e.id || r.state.tie.b?.[0] === e.id)) untie(r); });
on('spawn', e => { if (e.kind === 'towrope') ropes.add(e); if (e.state.hang && isLash(e.state.hang.slot)) queue.add(e); });

/* ---------- a tow rope between two cars. state.tie = { a: [car, x, y, z], b, len } ---------- */
function cut(r) { const j = r.joint; r.joint = null; if (j) try { if (j.isValid()) G.phys.removeImpulseJoint(j, true); } catch {} }
export function untie(r, snapped) { cut(r); const t = r.state.tie; if (!t) return; r.state.tie = null; const A = get(t.a[0]); if (r.mount) unmount(r); if (snapped) { G.sfx.play('rope_snap', r.p, 1); emit('noise', r.p, .8, null); } else G.sfx.play('rope_tie', r.p, .5); if (A?.body) A.body.wakeUp(); touch(r); }
// does this belong to what is tied to the car? The arm of a tied friend does, whichever part of them the rope holds
export const ownLoad = (o, car) => { if (!o) return false; if (o.hang?.to === car) return true; if (!o.def?.tags.includes('flesh')) return false; const m = o.kind === 'body' ? o : get(o.state.b); if (!m) return false; if (m.hang?.to === car) return true; for (const id of m.state.limbs || []) if (get(id)?.hang?.to === car) return true; return false; };
const near = (car, p) => { for (const r of ropes) { const t = r.state.tie; if (!t?.b) continue; for (const s of [t.a, t.b]) if (s[0] === car.id && out(car, s.slice(1), b).distanceTo(p) < .55) return r; } return null; };
export const ropeAct = (car, L) => { const r = L?.p && near(car, L.p); return r ? [{ id: 'untie', arg: r.id, icon: 'open', hold: .6 }] : []; };
export const ropeDo = id => { const r = get(id); if (r) untie(r); };
// what the held thing can do while you look at something: tie a load down, or hook up a car
const canLash = (e, h, boardOf) => e && e !== h && (e.body && !e.mount || inBoot(e)) && !e.hang && !isRope(e) && !e.holder && !e.def.parts && !e.def.fixed && !e.def.tags.includes('mob') && e.def.mass < 700 && (inBoot(e) ? get(e.mount.to) : boardOf(e));
const held = e => inBoot(e) && G.boot.room(get(e.mount.to)?.state.body)?.load?.solid;                               // nothing falls out of there, and there is no room for a rope
let loadOf = () => null;                                               // the car a loose thing lies on
// what the eye means: the thing itself, or, when it only hits the car around it, the load closest to where one looks
function aimed(p, L) {
  const e = L?.e; if (e && !e.def.parts && !(e.mount && !inBoot(e)) && (tied(e) || loadOf(e))) return e; const c = e?.def.parts ? e : e?.mount && get(e.mount.to); if (!c?.def.parts) return null; let best = null, bd = .55;
  for (const o of G.ents.values()) { if (o === e || !o.body && !inBoot(o) || o.p.distanceToSquared(c.p) > 25) continue; o.mesh.getWorldPosition(a).sub(p.eye); const t = a.dot(p.dir); if (t < .2 || t > 3.6) continue; const off = a.addScaledVector(p.dir, -t).length(); if (off < bd && (tied(o) || loadOf(o))) { bd = off; best = o; } } return best;
}
const tied = e => !!(e.state.lash || e.state.strap);
(G.handy ||= []).push((p, L, held, list) => {
  if (p.seat || p.dead || list.some(a => a.key === 'KeyT') || held && !isRope(held)) return; const e = aimed(p, L); if (!e) return; if (tied(e)) return void list.push({ key: 'KeyT', icon: 'rope', text: 'Untie', hold: .5, id: 'untieLoad', e, run: () => act(G.pockets.bag(p), 'untieLoad', e.id) });
  if (!ropeOf(p)) { if (!e.mount) list.push({ key: 'KeyT', icon: 'rope', text: 'Tie down (needs a rope)', id: 'noRope', e, run: () => G.tell?.('You need a rope for that.', 3) }); return; } list.push({ key: 'KeyT', icon: 'rope', text: 'Tie down', hold: .7, id: 'tieLoad', e, run: () => act(G.pockets.bag(p), 'tieLoad', e.id) });
});
on('ready', () => {
  const near = (p, id) => { const e = Number.isInteger(id) && get(id); return e && !p.dead && e.p.distanceTo(p.eye) < 5 ? e : null; };
  G.bagActs.tieLoad = (p, id) => { const e = near(p, id), to = e && e !== ropeOf(p) && loadOf(e); if (!to || !ropeOf(p)) return; if (e.mount) unmount(e, [0, 0, 0]); if (!lash(e, to, 'rope')) return; delete e.state.tore; useRope(p); G.sfx.play('rope_tie', e.p, .8); };
  G.bagActs.untieLoad = (p, id) => { const e = near(p, id); if (e && (e.state.lash || e.state.strap)) unlash(e); };
});
export function teachRope(def, boardOf) {
  loadOf = e => !held(e) && canLash(e, null, boardOf); const uses = def.uses, act = def.act;
  def.uses = (h, p, L) => { const l = uses ? [...(uses(h, p, L) || [])] : [], e = L?.e; const A = get(h.state.tie?.a[0]); if ((e?.rt || e?.def.ropable?.(e, L.p) && !A?.def.ropable) && L.p && e.id !== h.state.tie?.a[0]) l.push({ id: 'hook', arg: [e.id, ...inCar(e, L.p)], icon: 'turn', hold: .5 }); return l; };
  def.act = (h, id, p, arg) => {
    if (id === 'hook') { const e = get(arg?.[0]); if (!e?.rt && !e?.def.ropable?.(e)) return; const t = h.state.tie; G.sfx.play('rope_tie', e.p, .7); if (!t) { h.state.tie = { a: arg }; touch(h); return; } const A = get(t.a[0]); if (!A || A === e) return; const len = clamp(out(A, t.a.slice(1), a).distanceTo(out(e, arg.slice(1), b)) + .25, 3, 9); h.state.tie = { a: t.a, b: arg, len }; if (p?.held === h.id) drop(p); mount(h, A, 'rope' + h.id, t.a.slice(1)); touch(h); return; }
    act?.(h, id, p, arg);
  };
}
export function lashStep() {
  for (const e of queue) { queue.delete(e); if (e.gone) continue; const to = get(e.mount?.to ?? e.state.hang?.to); if (e.mount) unmount(e); delete e.state.hang; if (to?.body && !e.hang) lash(e, to, e.state.lash || 'strap'); else { e.state.lash = 0; e.state.strap = 0; } }
  for (const e of lashed) { const c = e.hang?.to; if (c?.body && e.body && c.body.isSleeping() !== e.body.isSleeping()) { if (c.rt) c.rt.idle = 0; c.body.wakeUp(); e.body.wakeUp(); } }      // the joint holds only while both ends are awake, or both at rest: whoever stirs wakes the other
  for (const e of [...lashed]) if (e.gone || !e.hang) lashed.delete(e); else if (!e.state.strap && !e.state.lash) unlash(e); else if (e.hang.t > .3 && e.hang.load > e.tied) { e.hang.hp -= ((e.hang.load / e.tied - 1) * .6 + .15) * .4; if (e.hang.hp <= 0) unhang(e, true); }   // own count: two crates strapped side by side lean on each other, and that is not a crash
  for (const r of ropes) { const t = r.state.tie; if (!t) { if (r.joint) cut(r); continue; } const A = get(t.a[0]), B = t.b && get(t.b[0]); if (!A?.body || t.b && !B?.body) { untie(r); continue; }
    if (!t.b) { if (out(A, t.a.slice(1), a).distanceTo(r.p) > 9) { r.state.tie = null; touch(r); } continue; }
    if (!r.joint) { const [, x, y, z] = t.a, [, X, Y, Z] = t.b; r.joint = G.phys.createImpulseJoint(G.R.JointData.rope(t.len, { x, y, z }, { x: X, y: Y, z: Z }), A.body, B.body, true); r.hp = 1; r.pull = 0; }
    // the other end is bolted to a building: a car that keeps pulling works it loose, a few seconds of it are enough
    const wall = A.def.fixed ? A : B.def.fixed ? B : null, car = wall && (wall === A ? B : A);
    out(A, t.a.slice(1), a); out(B, t.b.slice(1), b); const gap = a.distanceTo(b), n = b.clone().sub(a).multiplyScalar(1 / Math.max(gap, .01)), va = vel(A, a, V()), vb = vel(B, b, V()), part = vb.sub(va).dot(n), jerk = gap > t.len - .1 ? Math.max(0, (r.part || 0) - part) : 0; r.part = part;
    if (jerk > .6 && !(r.quiet > G.time)) { r.quiet = G.time + .4; G.sfx.play('rope_taut', a.lerp(b, .5), clamp(jerk / 4)); } if (wall && gap > t.len - .12 && Math.abs(car.rt?.gas || 0) > .25) { r.work = (r.work || 0) + STEP * clamp(car.body.mass() / 1100, .5, 1.6) + jerk * .12; if (r.work > (r.groan || .5)) { r.groan = r.work + .7; G.sfx.play(r.work > 2 ? 'clank' : 'metal', wall.p, .9, .5 + Math.random() * .2); emit('noise', wall.p, .5, null); } if (r.work > 3.6 && wall.def.pulled) { wall.def.pulled(wall); untie(r); continue; } if (r.work > 3.6 && wall.def.bolts) { G.giveway.loosen(wall, wall.def.heft(wall)); emit('loosened', wall, 1, null, wall.p); wall.state.lock = 0; touch(wall); r.work = 0; } }
    if (jerk > (wall ? 5 : 3.2)) r.hp -= (jerk - (wall ? 5 : 3.2)) * .45; if (gap > t.len + .8 || r.hp <= 0) untie(r, true); }     // a run-up snaps it, a gentle take-up does not
}
/* ---------- drawing the rope: ten short pieces with whatever slack there is ---------- */
const MAT = new T.MeshStandardMaterial({ color: '#c98a3a', roughness: .95 }), GEO = new T.CylinderGeometry(.016, .016, 1, 6);
/* a tied load shows its rope: two loops around it. Cargo of the depots has its own strap (cargo.js: dress) */
const LOOP = new T.MeshStandardMaterial({ color: '#c98a3a', roughness: .95 }); let look = 0; const looped = new Set();
function loops() {
  if (G.time < look && G.time > look - 1) return; look = G.time + .25; for (const e of looped) if (e.gone || !e.state.lash) { e.loop?.removeFromParent(); e.loop?.geometry.dispose(); e.loop = null; looped.delete(e); }
  for (const e of G.ents.values()) { if (e.state.tore && G.time - e.state.tore < 3 && e.state.tore <= G.time + 1 && e.said !== e.state.tore) { e.said = e.state.tore; if (G.me?.pos.distanceTo(e.p) < 25) G.tell?.('The rope broke.', 4); }
    if (!e.state.lash || e.loop || !e.mesh || e.def.goods) continue; const b = G.hands?.boxOf(e); if (!b) continue; const s = b.getSize(V()); e.loop = new T.Mesh(strapGeo([s.x + .01, s.y + .01, s.z + .01]), LOOP); b.getCenter(e.loop.position); e.loop.userData.ghost = true; e.loop.castShadow = true; e.mesh.add(e.loop); looped.add(e); }
}
export function ropeFrame() {
  loops();
  for (const r of ropes) { const t = r.state.tie, A = t && get(t.a[0]), B = t?.b ? get(t.b[0]) : null, on1 = A?.mesh && (!t.b || B?.mesh); if (r.line) r.line.visible = !!on1; if (!on1) continue; if (!r.line) { r.line = new T.InstancedMesh(GEO, MAT, 10); r.line.frustumCulled = false; r.line.userData.ghost = true; r.line.castShadow = true; G.scene.add(r.line); }
    a.set(...t.a.slice(1)); A.mesh.localToWorld(a); if (B) { b.set(...t.b.slice(1)); B.mesh.localToWorld(b); } else r.mesh.getWorldPosition(b); const D = a.distanceTo(b), L = t.len || D + .4, sag = Math.sqrt(Math.max(0, L * L - D * D)) * .5, m = new T.Matrix4(), p = a.clone(), n = V(), s = V(1, 1, 1);
    for (let i = 1; i <= 10; i++) { const k = i / 10; n.lerpVectors(a, b, k); n.y -= sag * 4 * k * (1 - k) * .6; const gy = G.height ? G.height(n.x + G.origin.x, n.z + G.origin.z) + .02 : 0; if (n.y < gy) n.y = gy; d.copy(n).sub(p); s.y = d.length() || .001; q.setFromUnitVectors(UP, d.normalize()); m.compose(c.copy(p).add(n).multiplyScalar(.5), q, s); r.line.setMatrixAt(i - 1, m); p.copy(n); } r.line.instanceMatrix.needsUpdate = true; }
}
on('remove', e => { if (e.line) { e.line.removeFromParent(); e.line.dispose(); e.line = null; } });
G.lash = { ownLoad, aims: (p, L) => isRope(get(p.held)) && !!aimed(p, L), lash, unlash, untie, ropes, lashed, ropeOf, useRope, freeRope };
