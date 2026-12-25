// What holds things together. A part is bolted on (core.mount), hanging (hang: a real joint with its own body) or free.
// Bonds take damage from measured contact forces and from hands, work loose, dangle, and finally tear.
import * as T from 'three';
import { G, STEP, system, on, emit, get, touch, unmount } from './core.js';

const v = new T.Vector3(), w = new T.Vector3(), q = new T.Quaternion(), q2 = new T.Quaternion(), hung = new Set();
const xyz = a => ({ x: a[0], y: a[1], z: a[2] }), wxyz = o => ({ x: o.x, y: o.y, z: o.z, w: o.w });
/* hang(part, to, { at, own, axis, min, max, spring, rest, damp, strength, slot })
   at: joint position in `to` space, own: the same point in part space (both default to where the part is now), axis: hinge axis in `to` space, or none
   for a ball joint (dangling from one bolt), 'fixed' for a stiff one. strength: newtons it survives. Host only; guests just see it move. */
export function hang(e, to, o = {}) {
  if (!G.host || !e.body || !to.body) return null; if (e.mount) unmount(e); unhang(e); const J = G.R.JointData;
  q.copy(to.q).invert(); const at = o.at || v.copy(e.p).sub(to.p).applyQuaternion(q).toArray(); w.set(...at).applyQuaternion(to.q).add(to.p); const own = o.own || w.sub(e.p).applyQuaternion(q2.copy(e.q).invert()).toArray(); let d;
  if (o.axis === 'fixed') { const f = q.clone().multiply(e.q); d = J.fixed(xyz(at), wxyz(f), xyz(own), { x: 0, y: 0, z: 0, w: 1 }); }
  else if (o.axis) { const a = v.set(...o.axis).normalize().toArray(), b = v.set(...a).applyQuaternion(to.q).applyQuaternion(q2.copy(e.q).invert()).toArray(); d = J.revoluteWithAxes(xyz(at), xyz(own), xyz(a), xyz(b)); }
  else d = J.spherical(xyz(at), xyz(own));
  const j = G.phys.createImpulseJoint(d, to.body, e.body, true); j.setContactsEnabled(false); if (o.axis && o.axis !== 'fixed') { if (o.min !== undefined) j.setLimits(o.min, o.max); if (o.spring) j.configureMotorPosition(o.rest || 0, o.spring, o.damp ?? o.spring * .2); }
  e.hang = { to, j, at, own, slot: o.slot ?? null, strength: o.strength ?? 2500, hp: 1, t: 0, ax: 0, ay: 9.81, az: 0, load: 0 }; e.state.hang = { to: to.id, slot: e.hang.slot }; hung.add(e); touch(e); emit('hang', e, to, e.hang.slot); return e.hang;
}
export function unhang(e, torn = false) { const h = e.hang; if (!h) return; e.hang = null; delete e.state.hang; hung.delete(e); if (h.j.isValid?.() !== false && !h.to.gone && !e.gone) try { G.phys.removeImpulseJoint(h.j, true); } catch {} if (!e.gone) touch(e); emit(torn ? 'tear' : 'unhang', e, h.to, h.slot); }
export const hanging = (to, slot) => { for (const e of hung) if (e.hang.to === to && (slot === undefined || e.hang.slot === slot)) return e; return null; };
export const swing = (e, rest, spring = 60, damp = 8) => { e.hang?.j.configureMotorPosition?.(rest, spring, damp); e.body?.wakeUp(); };        // push a hinge towards an angle
const wear = (e, force, k = 1) => { const h = e.hang; if (!h || h.t < .15) return; if (force > h.strength) h.hp -= ((force / h.strength - 1) * .6 + .15) * k; if (h.hp <= 0) unhang(e, true); };
G.bonds = { hang, unhang, hanging, swing, hung };

// two parts dangling from the same car only clatter against each other
on('impact', (e, force, other) => { if (e.hang && !(other && (other === e.hang.to || other.hang?.to === e.hang.to))) wear(e, force); });
// only a pull that gets stuck strains the bond: swinging a door open is free, hanging off it with all your weight is not
on('tug', (e, p) => { const force = p.tug?.strain || 0; if (e.hang && force > e.hang.strength * .4) { e.hang.hp -= force / e.hang.strength * STEP * .35; if (e.hang.hp <= 0) unhang(e, true); } });
on('remove', e => { if (e.hang) unhang(e); for (const k of [...hung]) if (k.hang.to === e) unhang(k); });
on('mount', e => { if (e.hang) unhang(e); });
// The engine does not report joint loads. Two measurements stand in: how hard the part is being jerked along (m x a), and whether the joint stretches.
// (a stretch counts when it lasts two steps: at speed the solver now and then puts one body a hand's width off for a single step)
system({ name: 'bonds', order: 95, after() {
  for (const e of [...hung]) { const h = e.hang; h.t += STEP; if (h.to.gone || !h.to.body) { unhang(e); continue; } v.set(...h.at).applyQuaternion(h.to.q).add(h.to.p); w.set(...h.own).applyQuaternion(e.q).add(e.p); const far = v.distanceTo(w), gap = Math.min(far, h.far ?? 0), l = e.body.linvel(), m = e.def.mass; if (h.v) { const k = .2; h.ax += ((l.x - h.v.x) / STEP - h.ax) * k; h.ay += ((l.y - h.v.y) / STEP + 9.81 - h.ay) * k; h.az += ((l.z - h.v.z) / STEP - h.az) * k; h.load = m * Math.hypot(h.ax, h.ay, h.az); if (h.t > .3) wear(e, h.load, .4); } h.v = l;   // averaged over about five steps, or a lid falling shut would count as a crash
    h.far = far; if (!e.hang) continue; if (h.t > .3 && gap > .05) h.hp -= (gap - .05) * 6; if (h.hp <= 0 || gap > .6) unhang(e, true); }
} });
