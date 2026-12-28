// Afterwards: the wreckage round the hole the big machine leaves (G.edge.pit: goal.js, world.js), its smoke, and the weather that calms down. What flies out of the blast: rubble.js. The blast itself: sos.js. Shapes: src/art/collapse.js.
import * as T from 'three';
import { G, LAYER, define, spawn, remove, on, system } from '../core.js';
import { smooth, hash, TAU } from '../lib.js';
import { blaze } from '../art/blaze.js';
import * as A from '../art/collapse.js';
import { hullMat } from '../art/exhaust.js';

const q = new T.Quaternion(), rnd = Math.random, floorAt = (x, z) => G.height(x + G.origin.x, z + G.origin.z); let lost = 0;

/* ---------- afterwards ---------- */
define('ruin', { nosave: true, fixed: true, beyond: true, layer: LAYER.CAR, tags: ['nograb', 'notug'], state: { k: 0, s: 1 }, model(e) { const m = A.ruin(e.state.k).mesh, g = new T.Group(); if (e.state.n) m.material = hullMat(); g.add(m); m.scale.setScalar(e.state.s); return g; }, shape(e) { return A.ruin(e.state.k).boxes.map(([w, h, d, x, y, z]) => { const s = e.state.s; return { t: 'box', w: w * s, h: h * s, d: d * s, at: [x * s, y * s, z * s], friction: .7 }; }); } });
const RING = [[0, .5, 24, 1.1], [1, 1.5, 47, 1.3], [2, 2.3, 30, .9], [3, 3.5, 52, 1], [4, 4.2, 26, 1], [1, 5.2, 34, .8], [4, 5.9, 50, 1.2], [2, 4.7, 58, .7]];
function wreckage(P) { for (const [k, a, r, s] of RING) { const x = P.x + Math.sin(a) * r, z = P.z + Math.cos(a) * r; if (Math.abs(x - G.roadX(z)) < 11) continue; q.setFromEuler(new T.Euler((hash(k, a) - .5) * .7, a * 3, (hash(a, k) - .5) * .7)); spawn('ruin', { pos: [x - G.origin.x, G.height(x, z) - .5, z - G.origin.z], rot: q.toArray(), state: { k, s } }); } }
const KEEP = ['ruin', 'sos', 'soscrate', 'colossus2', 'paver', 'roadbook', 'ledger', 'loco', 'wagon'];
on('machineGone', () => {
  G.setWeather('clear', 0, 900); lost = G.time; const P = G.edge.pit; if (!P?.r) return; const x = P.x - G.origin.x, z = P.z - G.origin.z; for (const e of [...G.ents.values()]) { if (e.gone || e.holder || e.mount || e.def.parts || KEEP.includes(e.kind) || e.p.y < -150) continue; if (Math.hypot(e.p.x - x, e.p.z - z) < P.r * 1.12 || typeof e.state.id === 'string' && e.kind === 'dropspot' && P.gone?.includes(e.state.id)) remove(e); }      // cars stay: somebody may want theirs back
});
let looked = 0, embers = null, pillar = 0; function after(dt) {
  const P = G.edge?.pit; if (!P) { if (G.host && looked) { looked = 0; for (const e of [...G.ents.values()]) if (e.kind === 'ruin') remove(e); } embers?.removeFromParent(); embers = null; return; } const x = P.x - G.origin.x, z = P.z - G.origin.z, d = Math.hypot(x - G.camera.position.x, z - G.camera.position.z);
  if (G.host && !looked && d < 900) { looked = 1; wreckage(P); } if (!lost || G.time - lost > 260 || d > 900) { if (embers) { embers.removeFromParent(); embers = null; } return; }
  if (!embers) { embers = new T.Group(); for (let i = 0; i < 6; i++) { const f = blaze(10, .9), a = i * 1.1 + .4, r = 7 + i * 5.2; f.at = [Math.sin(a) * r, Math.cos(a) * r]; { const X = P.x + f.at[0] - G.roadX(P.z + f.at[1]); if (Math.abs(X) < 7) f.at[0] += (X < 0 ? -7 : 7) - X; }      // the way through stays free
      f.scale.setScalar(1.5 + hash(i, 8) * 1.8); embers.add(f); } G.scene.add(embers); }
  const F = G.colossus.fx, k = smooth(260, 150, G.time - lost) * smooth(3, 9, G.time - lost); if ((pillar -= dt) < 0 && k > .05) { pillar = .34; const a = rnd() * TAU, r = rnd() * 9; F.puff(x + Math.cos(a) * r, floorAt(x, z) + 2, z + Math.sin(a) * r, (G.weather.wind?.x || 0) * .4 + rnd() - .5, 9 + rnd() * 3, (G.weather.wind?.z || 0) * .4 + rnd() - .5, 13, 5, 34, '#1f1a17', .5 * k); } for (const f of embers.children) { f.position.set(x + f.at[0], floorAt(x + f.at[0], z + f.at[1]) - .1, z + f.at[1]); f.userData.k.value = k; if ((f.sm = (f.sm || rnd()) - dt) < 0) { f.sm = .3; F.puff(f.position.x, f.position.y + 1.5, f.position.z, G.weather.wind?.x * .3 || 0, 4, G.weather.wind?.z * .3 || 0, 7, 1.6, 10, '#2a2420', .34 * k); } }
}

system({ name: 'collapse', order: 60.5, frame(dt) {
  if (!G.me || !G.colossus?.fx) return; after(dt);
} });
