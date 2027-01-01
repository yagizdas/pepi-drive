// Ending B: when the bomb goes off the machine comes apart, and not a second before. Its pieces fly out of the fire, trail smoke, come down all over the desert and stay where they fell.
// Where each one lands, when, and how it lies is worked out from the hole (G.edge.pit, `rain`), so everybody sees the same and a saved trip finds them again; nothing is sent. The host makes a piece solid (`ruin`, collapse.js) once it is down and nobody stands there. They hurt nobody.
import * as T from 'three';
import { G, spawn, on, system } from '../core.js';
import { TAU, PI, clamp, lerp, smooth, hash } from '../lib.js';
import { ruin, makeDebris, RUINS, SHARDS } from '../art/collapse.js';
import { hullMat } from '../art/exhaust.js';
import { makePuffs } from '../art/goal.js';

const V = () => new T.Vector3(), v = V(), w = V(), u = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), rnd = Math.random, N = 150, SOLID = .82, PULL = 13, START = .35;      // PULL: how fast they come down, a little more than real, because they are far away and huge
let list = null, key = '', root = null, small = null, smoke = null, shake = 0, boom = null, look = 0; const bombs = new Set(), abs = p => [p.x + G.origin.x, p.z + G.origin.z], floorAt = (x, z) => G.height(x + G.origin.x, z + G.origin.z);
on('spawn', e => { if (e.kind === 'sos') bombs.add(e); }); on('remove', e => bombs.delete(e));
/* metres from the hole: some close to it, most of them wide out, and more of them back along the road, where people have run to. None in front, where nothing has been made yet */
function plan(P) {
  const s = Math.round(P.x * 7 + P.z * 3), h = (i, j) => hash(s + i * 31, j), out = []; for (let i = 0; i < N; i++) {
    const t = i / N, r = t < .25 ? lerp(75, 150, h(i, 1)) : t < .7 ? lerp(150, 430, h(i, 1)) : lerp(430, 780, h(i, 1)), a = h(i, 2) < .45 ? PI + (h(i, 3) - .5) * 1.1 : h(i, 3) * TAU, size = lerp(.4, 1.05, h(i, 4) ** 1.7) * (i % 11 === 0 ? 1.7 : 1); let x = P.x + Math.sin(a) * r; const dz = Math.cos(a) * r, z = P.z + (dz > 4 ? -dz : dz), X = G.roadX(z), side = x < X ? -1 : 1, free = 9 + 5 * size; if (Math.abs(x - X) < free) x = X + side * (free + h(i, 5) * 14);
    if (G.road.feature(z)?.t === 'bridge' && Math.abs(x - X) < 60 || G.road.trailGap?.(x, z) < 9 + 4 * size) continue; const air = 5.5 + r / 95 + h(i, 6) * 3.5, to = [x, G.height(x, z) - .12 * size, z], from = [P.x + (h(i, 7) - .5) * 40, 12 + h(i, 8) * 55, P.z + (h(i, 9) - .5) * 70]; from[1] += P.d ? G.height(P.x + 90, P.z) : 0;
    out.push({ k: RUINS + i % SHARDS, s: +size.toFixed(2), air, from, to, rot: new T.Quaternion().setFromEuler(new T.Euler((h(i, 10) - .5) * .9, h(i, 11) * TAU, (h(i, 12) - .5) * .9)), axis: V().set(h(i, 13) - .5, h(i, 14) - .5, h(i, 15) - .5).normalize(), spin: lerp(1.8, 7.5, h(i, 16) ** 1.4) * (h(i, 17) < .5 ? -1 : 1), hot: h(i, 18) < .3, mesh: null, down: false, solid: null, sm: 0 });
  } for (const o of out) settle(o); return out;
}
// the height at which a tenth of its corners is in the ground. By its middle alone it hung over every slope
const corners = new Map(); function settle(o) {
  let C = corners.get(o.k); if (!C) { const p = ruin(o.k).mesh.geometry.attributes.position, n = Math.max(1, Math.floor(p.count / 40)); C = []; for (let i = 0; i < p.count; i += n) C.push(V().fromBufferAttribute(p, i)); corners.set(o.k, C); }
  const gap = C.map(c => { v.copy(c).multiplyScalar(o.s).applyQuaternion(o.rot); return G.height(o.to[0] + v.x, o.to[2] + v.z) - v.y; }).sort((a, b) => b - a); o.to[1] = gap[Math.floor(gap.length * .1)];
}
const at = (o, t, p) => { const k = clamp(t / o.air), up = (o.to[1] - o.from[1] + PULL * o.air ** 2 / 2) / o.air; return p.set(lerp(o.from[0], o.to[0], k) - G.origin.x, o.from[1] + up * t - PULL * t * t / 2, lerp(o.from[2], o.to[2], k) - G.origin.z); };
function land(o, F) {
  const p = v.set(o.to[0] - G.origin.x, o.to[1] + .5, o.to[2] - G.origin.z), d = p.distanceTo(G.camera.position), k = o.s; for (let i = 0; i < 9; i++) { const a = rnd() * TAU, s = (4 + rnd() * 9) * k; F.puff(p.x, p.y, p.z, Math.cos(a) * s, 1.5 + rnd() * 5, Math.sin(a) * s, 3 + rnd() * 2.4, 1.6 * k, 11 * k, '#b99a72', .55); }
  if (d < 420) { for (let i = 0; i < 14; i++) { const a = rnd() * TAU, s = 4 + rnd() * 15; F.spark(p.x, p.y, p.z, Math.cos(a) * s, 2 + rnd() * 11, Math.sin(a) * s, .8 + rnd() * 1.4, p.y - 1); } for (let i = 0; i < 2; i++) small.drop(w.copy(p).add({ x: 0, y: 1, z: 0 }), u.set((rnd() - .5) * 18, 7 + rnd() * 9, (rnd() - .5) * 18), .5 + rnd() * .8, floorAt); }
  if (d < 700) { const s = p.clone(); setTimeout(() => { G.sfx.play('crash_big', s, clamp(1.15 - d / 700), .36 + rnd() * .12); if (d < 260) G.sfx.play('colossus_settle', s, .8, .6 + rnd() * .2); }, d * 2.9); } shake = Math.max(shake, .9 * k * smooth(150, 12, d));
}
const nobody = (o, r) => { for (const p of G.players.values()) { const [x, z] = abs(p.pos); if (Math.hypot(x - o.to[0], z - o.to[2]) < r + 1.5) return false; } for (const e of G.ents.values()) if (e.body && !e.mount && (e.def.parts || e.def.ride)) { const [x, z] = abs(e.p); if (Math.hypot(x - o.to[0], z - o.to[2]) < r + 3) return false; } return true; };
function clear() { for (const o of list || []) { o.mesh?.removeFromParent(); } list = null; key = ''; }
system({ name: 'rubble', order: 60.6, frame(dt) {
  const P = G.edge?.pit, F = G.colossus?.fx; if (!P?.rain || !F) { if (list) clear(); return; } const n = P.x + ' ' + P.z; if (key !== n) { clear(); key = n; list = plan(P); boom = null; } if (!root) { root = new T.Group(); small = makeDebris(90); smoke = makePuffs(1500); G.scene.add(root, small.mesh, smoke.mesh); }
  if (boom === null) for (const e of bombs) if (e.state.m === 'end' && e.state.hit) boom = e.state.hit; const t = boom === null ? 1e6 : G.time - boom - START;
  smoke.mesh.visible = t > 0 && t < 40; if (smoke.mesh.visible) { smoke.tick(dt, G.weather.wind?.x || 0, G.weather.wind?.z || 0); smoke.mat.uniforms.px.value = G.renderer.domElement.height * G.camera.projectionMatrix.elements[5] / 2; smoke.mat.uniforms.lit.value = lerp(1.05, .1, clamp(G.weather.night ?? 0)); } if (t < 0) return;
  for (const o of list) {
    if (o.solid && (o.solid.gone || !G.host)) { if (o.solid.gone) o.solid = null; } if (!o.mesh && !o.solid) { o.mesh = new T.Group(); const m = ruin(o.k).mesh; m.material = hullMat(); o.mesh.add(m); o.mesh.scale.setScalar(o.s); root.add(o.mesh); if (t > o.air + 1) o.down = true; }
    if (t < o.air && o.mesh) { at(o, t, o.mesh.position); o.mesh.quaternion.copy(o.rot).multiply(q2.setFromAxisAngle(o.axis, o.spin * (o.air - t))); if ((o.sm -= dt) < 0) { if (!o.hot) o.sm = 9; else { o.sm = .034; const p = o.mesh.position, k = smooth(o.air, o.air * .4, t); smoke.puff(p.x, p.y, p.z, (rnd() - .5) * 2, 1, (rnd() - .5) * 2, 2.6, 2.6 * o.s, 9 * o.s, '#231d1a', .5); smoke.puff(p.x, p.y, p.z, 0, 0, 0, .32, 4 * o.s, 1.4 * o.s, '#ff8a2c', .5 + .4 * k); } } continue; }
    if (!o.down) { o.down = true; land(o, F); } if (o.mesh) { o.mesh.position.set(o.to[0] - G.origin.x, o.to[1], o.to[2] - G.origin.z); o.mesh.quaternion.copy(o.rot); }
    if (o.hot && t < 150 && (o.sm -= dt) < 0) { o.sm = .5; v.set(o.to[0] - G.origin.x, o.to[1] + 2 * o.s, o.to[2] - G.origin.z); if (v.distanceToSquared(G.camera.position) < 9e4) F.puff(v.x, v.y, v.z, (G.weather.wind?.x || 0) * .3, 2.6, (G.weather.wind?.z || 0) * .3, 5, 1.2 * o.s, 7 * o.s, '#2a2420', .3 * smooth(150, 90, t)); }
    /* solid: the host's own piece takes the place of the picture. A friend keeps the picture until theirs has arrived */
    if (G.host && !o.solid && o.s > SOLID && nobody(o, 3 * o.s)) { o.solid = spawn('ruin', { pos: [o.to[0] - G.origin.x, o.to[1], o.to[2] - G.origin.z], rot: o.rot.toArray(), state: { k: o.k, s: o.s, n: 1 } }); o.mesh.removeFromParent(); o.mesh = null; }
  }
  if (!G.host && (look -= dt) < 0) { look = .5; for (const e of G.ents.values()) if (e.kind === 'ruin' && e.state.n) { const [x, z] = abs(e.p), o = list.find(o => Math.hypot(o.to[0] - x, o.to[2] - z) < .5); if (o?.down && !o.solid) { o.solid = e; o.mesh?.removeFromParent(); o.mesh = null; } } }
  small.tick(dt, (p, s, o, hit) => { if (hit) F.puff(p.x, p.y, p.z, 0, 1.4, 0, 1.6, .5, 2.4 * o.s, '#b99a72', .35); });
  if (shake > .01) { shake *= Math.exp(-2.6 * dt); if (!G.view) { const k = shake * .02; G.camera.rotateX((rnd() - .5) * k); G.camera.rotateZ((rnd() - .5) * k * 1.5); } }
} });
on('rebase', (dx, dz, k) => { if (k?.me) return; small?.shift(dx, dz); smoke?.shift(dx, dz); });
