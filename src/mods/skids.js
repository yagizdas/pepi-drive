// Rubber on the road: dark streaks where a tyre really slides (locked, spun or pushed sideways), on asphalt and bridges only. Rolling leaves nothing, and nothing ever sticks to the tyre.
// The host knows how each wheel slides (w.rub in vehicles.js); a guest only knows the whole car's skid and guesses which wheels.
import * as T from 'three';
import { G, system, on } from '../core.js';
import { smooth, clamp } from '../lib.js';
import { makeSkids } from '../art/goal.js';

const V = () => new T.Vector3(), MIN = .22, LONG = .12, FAR = 120 * 120, DARK = '#0b0a09', a = V(), b = V(), c = V(), d = V();
let marks = null; const last = new Map();                             // entity id + wheel: where its mark ended
// k: how black, 0 for a wheel that rolls. A mark begins and ends at nothing, and a tyre that only chirps (a bump, a gear) leaves none: it has to slide for LONG.
function lay(key, p, w, k, on, dt) {
  let t = last.get(key); if (!t) last.set(key, t = { x: p.x, y: p.y, z: p.z, sx: 0, sz: 0, k: 0, v: 0, t: 0 }); t.seen = G.time; t.t = k > .04 ? t.t + dt : 0; if (t.t < LONG) k = 0;
  const dx = p.x - t.x, dz = p.z - t.z, l = Math.hypot(dx, dz), jump = l > 5 || !on; if (jump || k < .04 && t.k < .04) { t.x = p.x; t.y = p.y; t.z = p.z; t.k = 0; return; } if (l < MIN) return;
  const sx = dz / l * w / 2, sz = -dx / l * w / 2, turned = t.k < .04 || sx * t.sx + sz * t.sz < 0, ox = turned ? sx : t.sx, oz = turned ? sz : t.sz, y0 = t.y + .012, y1 = p.y + .012, v1 = t.v + l;
  marks.quad(a.set(t.x + ox, y0, t.z + oz), b.set(t.x - ox, y0, t.z - oz), c.set(p.x + sx, y1, p.z + sz), d.set(p.x - sx, y1, p.z - sz), DARK, t.k, k, t.v, v1);
  t.x = p.x; t.y = p.y; t.z = p.z; t.sx = sx; t.sz = sz; t.k = k; t.v = v1 % 16;
}
system({ name: 'skids', order: 61,
  init() { marks = makeSkids(3000); marks.mesh.name = 'skids'; G.scene.add(marks.mesh); G.skids = { marks, last }; },
  frame(dt) {
    const dry = .72 * (1 - .75 * clamp(G.weather?.wet || 0)), hard = s => ['road', 'bridge'].includes(s);
    for (const e of G.ents.values()) {
      if (e.mount || e.gone || e.p.distanceToSquared(G.camera.position) > FAR) continue;
      if (e.kind === 'motorbike') { const r = e.r; if (r?.at) lay(e.id + 'r', r.at, .1, hard(r.surf) && r.vs > 1.5 && !e.state.down ? smooth(.35, .6, r.skid) * dry : 0, G.host ? r.ground > 0 : true, dt); continue; }
      const r = e.rt; if (!r?.wheels) continue; const all = G.host ? 0 : smooth(.45, .9, r.vSkid || 0) * dry;
      for (const n in r.wheels) { const w = r.wheels[n], R = r.slots[n]?.def.round; if (!R) continue; lay(e.id + n, w.p, Math.min(.34, R.w * .85), G.host ? (w.rub || 0) * dry : hard(w.surf) && (n[5] !== 'F' || r.vBrk) ? all : 0, w.on, dt); }
    }
    if (last.size > 60) for (const [k, t] of last) if (G.time - t.seen > 5) last.delete(k);
    marks.flush();
  } });
on('rebase', (dx, dz, k) => { if (k?.me) return; marks?.shift(dx, dz); for (const t of last.values()) { t.x -= dx; t.z -= dz; } });
