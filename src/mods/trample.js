// Bushes, grass, reeds: no wall, but whoever drives through them presses them flat, hears it and is held back a little. What is soft and how much: hit in src/art/wild.
// Everybody draws it from the cars they see moving, like the ruts: nothing is sent, nothing is saved. Only the host's cars lose speed
import * as T from 'three';
import { G, system } from '../core.js';
import { clamp, hash } from '../lib.js';

const CELL = 4, m4 = new T.Matrix4(), q = new T.Quaternion(), q2 = new T.Quaternion(), p = new T.Vector3(), s = new T.Vector3(), ax = new T.Vector3(), v = new T.Vector3(), falling = new Set();
// how far its sides are from its middle, asked of its own colliders
const wide = e => { const B = e.body, n = B.numColliders(); if (e.wideN === n) return e.wide; let w = .5; q.copy(e.q).invert(); for (let i = 0; i < n; i++) { const C = B.collider(i), a = C.translation(), h = C.halfExtents?.(); p.set(a.x - e.p.x, a.y - e.p.y, a.z - e.p.z).applyQuaternion(q); w = Math.max(w, Math.abs(p.x) + (h ? Math.min(h.x, .3) : .1)); } e.wideN = n; return e.wide = Math.min(w, 1.8); };
const grid = c => c.treadGrid ||= (() => { const g = new Map(); for (const t of c.tread) { const k = Math.floor(t.x / CELL) * 4096 + Math.floor(t.z / CELL); if (!g.has(k)) g.set(k, []); g.get(k).push(t); } return g; })();
function press(c, t, dx, dz, k) {                                       // it lies down the way the car went, flatter the faster that was
  t.down = 1; m4.fromArray(t.im.instanceMatrix.array, t.n * 16); m4.decompose(p, q, s); if (s.x < 1e-4) return; t.q0 = q.clone(); t.s0 = s.clone(); t.p0 = p.clone(); t.t = 0; ax.set(dz, 0, -dx).normalize(); t.q1 = q2.setFromAxisAngle(ax, t.H.lean ?? 1.05 + .3 * k).clone().multiply(q); falling.add(t);
}
system({ name: 'trample', order: 89,
  fixed() {
    for (const e of G.ents.values()) { if (!e.rt?.cols || !e.body) continue; const l = e.body.linvel(), sp = Math.hypot(l.x, l.z); if (sp < .8) continue;
      const S = e.girth || 2.4, half = wide(e), dx = l.x / sp, dz = l.z / sp; v.set(0, 0, 1).applyQuaternion(e.q); const fx = v.x, fz = v.z; let loss = 0;
      G.tread((c, at) => { const x = e.p.x - at.x, z = e.p.z - at.z; if (z < -S - 2 || z > 130 + S) return; const g = grid(c), r = S + 1; for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) for (const t of g.get(i * 4096 + j) || []) { if (t.down) continue;
        const a = t.x - x, b = t.z - z, along = Math.abs(a * fx + b * fz), side = Math.abs(a * fz - b * fx); if (along > S * .92 + t.r || side > half + t.r * .7) continue; if (Math.abs(e.p.y - at.y - (t.im.instanceMatrix.array[t.n * 16 + 13])) > 3) continue;
        const k = clamp(sp / 16); press(c, t, dx, dz, k); loss += (t.H.drag || 0) * t.s * t.s; if (t.H.puff && sp > 3) { p.set(t.x + at.x, t.im.instanceMatrix.array[t.n * 16 + 13] + at.y + (t.H.h || .5) * t.s * .5, t.z + at.z); G.breaks?.mist(p, t.H.puff, 2 + Math.round(4 * k), 1.5 + 2 * k, .05 + .03 * t.s, null, .8, 2); } if (t.H.snd && G.time > (e.rustled || 0)) { e.rustled = G.time + .12; G.sfx.play(t.H.snd, e.p, .15 + .4 * k * Math.min(1, t.s), .8 + hash(t.n, 3) * .4); } } });
      if (loss && G.host) { const J = Math.min(loss * clamp(sp / 8, .2, 1.5), e.body.mass() * sp * .12); e.body.applyImpulse({ x: -dx * J, y: 0, z: -dz * J }, true); } }
  },
  frame(dt) {
    for (const t of falling) { t.t = Math.min(1, t.t + dt * 7); const k = t.t * (2 - t.t); q.slerpQuaternions(t.q0, t.q1, k); s.copy(t.s0); s.y *= 1 - .35 * k; m4.compose(t.p0, q, s).toArray(t.im.instanceMatrix.array, t.n * 16); t.im.instanceMatrix.needsUpdate = true; if (t.t >= 1) falling.delete(t); }
  } });
