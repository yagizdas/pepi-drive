// Sitting on loose things (chairs, stools, the paint drum) lasts as long as the thing stands. Tipped over, or knocked away under them, and whoever sat on it is on the ground. Leaning out far (Q, E... the keys of player.js) tips a light one by itself.
import * as T from 'three';
import { G, STEP, system, get, on } from '../core.js';
import { stand } from '../player.js';

const v = new T.Vector3(), was = new Map(), BODY = 70, G0 = 9.81;
on('sit', (p, e) => { was.delete(p.id); }); on('rebase', () => was.clear());
const off = (p, e, hard) => { const l = e.body.linvel(); v.set(l.x, l.y, l.z); was.delete(p.id); if (hard && G.death?.limp(p, { vel: { x: l.x, y: l.y + 1, z: l.z } })) return; stand(p); p.vel.copy(v); };
system({ name: 'sitting', order: 14, fixed() {
  if (!G.host) return; for (const p of G.players.values()) {
    const e = p.seat && get(p.seat.to); if (!e || e.def.parts || e.def.ride || e.def.fixed || e.mount || !e.body || e.holder) { was.delete(p.id); if (e?.holder) stand(p); continue; }
    const b = e.body, l = b.linvel(), u = Math.abs(1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z)), sp = Math.hypot(l.x, l.y, l.z), o = was.get(p.id);
    if (u < .72) { off(p, e, true); continue; } if (o && Math.hypot(l.x - o.x, l.y - o.y, l.z - o.z) > 2.2 && sp > 1.6) { off(p, e, true); continue; }      // it lies down, or something ran into it
    if (o) { o.x = l.x; o.y = l.y; o.z = l.z; } else was.set(p.id, { x: l.x, y: l.y, z: l.z });
    // the weight of somebody who leans out hangs beside the seat: something narrow goes over, a sofa does not notice
    if (Math.abs(p.lean) > .5) { const s = e.def.seats(e)[p.seat.i], F = BODY * G0 * .5; if (s?.rest === undefined) continue; v.copy(p.eye); v.y -= .5; b.applyImpulseAtPoint({ x: 0, y: -F * STEP, z: 0 }, v, true); }
  } } });
