// What a car runs down goes under it. A limp body or a bumper that was squeezed between the floor and the road threw a whole car metres into the air: the solver pushed them apart with everything it had.
// So as long as something small lies under the floor, it and the car do not feel each other. It comes out behind and is as solid as before.
import * as T from 'three';
import { G, LAYER, STEP, layers, system, on, get } from '../core.js';

const gone = new Map(), half = { x: 0, y: 0, z: 0 }, a = new T.Vector3(), near = [];      // collider handle -> { c, was, car }
const CAR = LAYER.CAR, hits = g => g & 0xffff;
const hooked = (o, e) => (o?.kind === 'sagbit' ? get(o.state.of) : o)?.sag?.snag?.car === e;      // hangs on the bumper by a joint (hook() in mobs.js): joint and contact pulled against each other, and the car paid for it
const spanOf = r => { if (r.spanH === r.hull) return r.span; const l = r.hull, s = { x: 0, y: 9, z0: 9, z1: -9 }; for (const [x, y, z] of l) { s.x = Math.max(s.x, Math.abs(x)); s.y = Math.min(s.y, y); s.z0 = Math.min(s.z0, z); s.z1 = Math.max(s.z1, z); } r.spanH = r.hull; return r.span = s; };
const local = (e, c) => { const t = c.translation(); a.set(t.x - e.p.x, t.y - e.p.y, t.z - e.p.z); const q = e.q; return a.applyQuaternion({ x: -q.x, y: -q.y, z: -q.z, w: q.w }); };
const back = (h, o) => { gone.delete(h); if (G.phys.getCollider(h) === o.c && o.c.collisionGroups() === o.set) o.c.setCollisionGroups(o.was); };
function sink(e) {
  const r = e.rt, s = spanOf(r), m = (r.M || 1000) * .12, R = Math.max(s.x, -s.z0, s.z1) + .4; half.x = half.z = R; half.y = .7; near.length = 0;
  G.phys.collidersWithAabbIntersectingAabb(e.p, half, k => { const B = k.parent(); if (B && B.isDynamic() && !k.isSensor() && hits(k.collisionGroups()) & CAR && B.userData !== e && B.mass() < m) near.push(k); return true; });
  for (const k of near) {
    const o = k.parent().userData; if (!o || o.hang?.to === e || o.holder || o.eye) continue; const limp = o.kind === 'sagbit' || o.sag?.mode === 'flop' || o.sag?.mode === 'dead' || /^limb/.test(o.kind), p = local(e, k); if (!hooked(o, e) && (p.y > s.y + (limp ? .42 : .06) || Math.abs(p.x) > s.x || p.z < s.z0 || p.z > s.z1 + Math.min(.3, r.vs * STEP * 2))) continue;
    const was = k.collisionGroups(), set = layers(was >>> 16, hits(was) & ~CAR); k.setCollisionGroups(set); gone.set(k.handle, { c: k, was, set, car: e });
  }
}
on('remove', e => { for (const [h, o] of gone) if (o.car === e) back(h, o); });
system({ name: 'overrun', order: 89, fixed() {
  if (!G.host) return; for (const [h, o] of gone) { if (G.phys.getCollider(h) !== o.c || !o.c.parent()) { gone.delete(h); continue; } const e = o.car; if (e.gone || !e.body) { back(h, o); continue; } const s = spanOf(e.rt), p = local(e, o.c); if (hooked(o.c.parent().userData, e)) continue; if (Math.abs(p.x) > s.x + .3 || p.z < s.z0 - .3 || p.z > s.z1 + .4 || p.y < s.y - 1.2 || p.y > s.y + 2.4) back(h, o); }
  for (const e of G.ents.values()) { const r = e.rt; if (r?.hull?.length && e.body && !r.asleep && r.vs > .5 && 1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z) > .5) sink(e); }
} });
