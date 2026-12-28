// The black marble: a crumb of what is deep inside the machine (art/flue.js), stuck in the grate of the chamber in ending B. Nothing points at it and nothing explains it. Small loose things near it are drawn to it: what is round rolls, what lies flat stays.
// bay.js puts it there and holds it on the machine (state.dock) until somebody takes it. Once per trip: G.save.marble.
import * as T from 'three';
import { G, STEP, define, is, system } from '../core.js';
import { marble } from '../art/flue.js';

const FAR = 3.2, PULL = 6.5, HEAVY = 25, all = new Set(), d = new T.Vector3();
define('marble', { beyond: true, mass: 3, tags: ['small'], snd: 'metal', drag: .3, spin: 5, shape: [{ t: 'ball', r: .055, friction: .7 }], model: () => marble(), spawned(e) { all.add(e); e.near = []; }, removed(e) { all.delete(e); } });
const loose = o => o.body && !o.gone && !o.mount && !o.holder && !o.def.fixed && !o.def.parts && !o.def.ride && !o.state?.dock && !is(o, 'mob') && !is(o, 'flesh') && !is(o, 'player') && o.kind !== 'marble' && o.def.mass <= HEAVY && o.body.isDynamic?.();
system({ name: 'marble', order: 41, fixed() {
  if (!G.host) return; for (const e of all) {
    if (e.gone || e.mount || !e.body || e.state.dock) { e.near.length = 0; continue; }
    /* who is near. What does not come closer for three seconds is held by something: it may sleep until the marble is moved */
    if ((e.look = (e.look || 0) - 1) < 0) { e.look = 12; if (!e.was || e.was.distanceToSquared(e.p) > .06) { (e.was ||= new T.Vector3()).copy(e.p); e.held = new Map(); } e.near = []; for (const o of G.ents.values()) { if (o === e || !loose(o)) continue; const l = o.p.distanceTo(e.p); if (l > FAR) continue; let h = e.held.get(o.id); const w = o.body.linvel(); if (!h || l < h.l - .04 || Math.hypot(w.x, w.z) > .15) e.held.set(o.id, h = { l, t: G.time }); if (G.time - h.t > 3) continue; e.near.push(o); if (o.body.isSleeping()) o.body.wakeUp(); } }
    for (const o of e.near) { if (!loose(o)) continue; d.copy(e.p).sub(o.p); const l = d.length(); if (l < .14 || l > FAR) continue; const m = o.body.mass() * STEP, k = PULL * (1 - l / FAR) * m / l, w = o.body.linvel(), r = l < 1.5 ? .7 * m : 0; o.body.applyImpulse({ x: d.x * k - w.x * r, y: Math.max(0, d.y) * k * .5, z: d.z * k - w.z * r }, true); }
  } }, frame() { for (const e of all) if (!e.mount && e.mesh.position.distanceToSquared(G.camera.position) < 900) e.mesh.userData.set?.(G.time); } });
