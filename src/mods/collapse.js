// The way out: from the moment the bomb is in the heart until the machine is gone it falls apart around you. Nothing here ever hurts anybody.
//   GIRDERS  come down on the same second for everybody and stay: things to jump over or to walk round. One gets its collider only once nobody stands there
//   fires, bangs, scrap   pictures only, more of them the less time is left
//   crane    once everybody is FAR metres away (or time is nearly up) the crane on the right goes over, at FAR2 the one on the left: state.crane, state.crane2 of the machine, told by the host
//   streams  in the last seconds thick ropes of current reach out of its back, bend down to the ground close by and run away over it, some of them half a kilometre, burning a line, until they let go: never within CLEAR metres of anybody
//   the hole G.edge.pit (goal.js) and world.js; here only the wreckage round it, its smoke, and the weather that calms down
// Shapes: src/art/collapse.js. The clock: G.heart.left (heart.js). The blast itself: sos.js.
import * as T from 'three';
import { G, LAYER, layers, shapeDesc, define, spawn, remove, on, touch, system } from '../core.js';
import { clamp, lerp, smooth, damp, hash, PI, TAU } from '../lib.js';
import { blaze } from '../art/blaze.js';
import * as A from '../art/collapse.js';
import * as C from '../art/colossus.js';
import { hullMat } from '../art/exhaust.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), q = new T.Quaternion(), UP = V(0, 1, 0), rnd = Math.random, big = () => G.colossus?.e, snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p.clone(), vol, pitch), say = (t, s) => G.tell?.(t, s);
const at = (x, y, z, o) => o.set(x, y, z).applyQuaternion(big().mesh.quaternion).add(big().mesh.position), floorAt = (x, z) => G.height(x + G.origin.x, z + G.origin.z);
/* seconds after the clock starts, then x, y (the floor it lands on), z in the machine's metres, length, turned by, burning */
const GIRDERS = [[3, -1.6, 68.75, -31.6, 5, .22, 1], [11, 11.4, 53.75, -34.6, 5.4, .2, 0], [18, 8.2, 53.75, -40.4, 3.6, 1.3, 1], [25, 8.6, 38.75, -47.4, 4, 1.7, 1], [32, 15.6, 16.25, -54, 5, .25, 0], [38, 6, 16.25, -57.5, 5, 1.3, 1], [44, -3.9, 1.25, -66.5, 3.6, .5, 1], [58, 4, 1.25, -41, 3.6, -.45, 1], [70, -4.1, 1.25, -36, 3, .3, 1]].map(([t, x, y, z, len, yaw, hot], i) => ({ i, t, x, y: y + .3, z, len, yaw, hot, k: 0, mesh: null, cols: null }));
const FIRES = [[5, -7.6, 68.75, -21, 1.5], [9, 6.6, 68.75, -35.4, 1.3], [16, -11, 53.75, -19.5, 2], [22, -12, 38.75, -46, 2.4], [28, 11, 38.75, -12, 3], [34, -21, 16.25, -52, 3.4], [40, 20, 16.25, -34, 3], [48, 0, 83.75, -36, 3.4], [56, -11.7, 46, -30, 3.6], [62, -4.7, 1.25, -52, 1.6], [74, 4.8, 1.25, -68, 1.6], [84, 13, 46.5, -40, 4], [94, 0, 90, -30, 5]];
const CLEAR = 9, LATE = 34, FAR = 200, FAR2 = 300; let fires = null, debris = null, arcs = null, streams = null, scars = null,  bangT = 0, inT = 0, shake = 0, arcT = 0, buzz = 0, lost = 0, root = null; const live = [], glows = G.glows ||= [], lamps = [0, 1].map(() => ({ p: V(), color: '#ff7a2a', power: 0, far: 26 })), arcLamp = { p: V(), color: '#7dff5a', power: 0, far: 46 }; glows.push(...lamps, arcLamp);
const ran = () => { const l = G.heart?.left; return l === null || l === undefined || l > G.heart.RUN ? -1 : G.heart.RUN - l; };

/* ---------- girders ---------- */
const span = (g, o, s) => o.set(g.x + Math.cos(g.yaw) * s, g.y, g.z - Math.sin(g.yaw) * s);
function free(g) { for (const o of [G.me, ...G.ents.values()]) { if (!o || o !== G.me && !o.def?.parts || o.dead) continue; const p = o.pos || o.p, r = o === G.me ? 1.1 : 3.4; G.colossus.local(p, u); if (Math.abs(u.y - g.y) > 4) continue; const c = Math.cos(g.yaw), s = -Math.sin(g.yaw), dx = u.x - g.x, dz = u.z - g.z, along = clamp(dx * c + dz * s, -g.len / 2, g.len / 2); if (Math.hypot(dx - along * c, dz - along * s) < r) return false; } return true; }
function girders(dt, t, m) {
  for (const g of GIRDERS) {
    if (t < g.t) { if (g.mesh) clear(g); continue; } if (g.of && g.of !== m) clear(g); if (!g.mesh) { if (!free(g)) continue; g.of = m; g.mesh = A.girder(g.len); g.mesh.rotation.y = g.yaw; if (g.hot) { g.mesh.add(g.fire = blaze(9, .8)); g.fire.position.set(g.len * .28, .15, 0); } root.add(g.mesh); g.k = t - g.t > 3 ? 1 : 0; at(g.x, g.y + 5, g.z, v); if (!g.k && v.distanceTo(G.camera.position) < 60) snd('colossus_creak', v, .9, 1.25); }
    if (g.k < 1) { g.k = Math.min(1, g.k + dt * 2.5); const h = 1 - g.k ** 2; g.mesh.position.set(g.x, g.y + h * 7.5, g.z); g.mesh.rotation.z = h * .9; if (g.k >= 1) { at(g.x, g.y, g.z, v); const d = v.distanceTo(G.camera.position); if (d < 70) { snd('crash_big', v, 1, .8 + rnd() * .15); shake = Math.max(shake, smooth(30, 3, d)); } if (d < 90) for (let i = 0; i < 26; i++) { span(g, w, (rnd() - .5) * g.len); at(w.x, w.y, w.z, w); G.colossus.fx.spark(w.x, w.y, w.z, (rnd() - .5) * 9, 2 + rnd() * 5, (rnd() - .5) * 9, .6 + rnd(), w.y - .3); if (i % 3 === 0) G.colossus.fx.puff(w.x, w.y, w.z, (rnd() - .5) * 4, .6, (rnd() - .5) * 4, 1.6, .6, 2.6, '#8a7866', .4); } } }
    else g.mesh.position.set(g.x, g.y, g.z);
    if (g.k >= 1 && !g.cols && m.floor && free(g)) { q.setFromAxisAngle(UP, g.yaw); g.cols = [[m.floor, LAYER.PLAYER], [m.body, LAYER.CAR | LAYER.ITEM | LAYER.MOB]].map(([b, hits]) => { const c = G.phys.createCollider(shapeDesc({ t: 'box', w: g.len, h: .6, d: .6, at: [g.x, g.y, g.z], friction: .6 }).setCollisionGroups(layers(LAYER.CAR, hits)), b); c.setRotationWrtParent(q); return c; }); }
    if (g.fire) g.fire.userData.k.value = .9 * smooth(0, 4, t - g.t);
  }
}
function clear(g) { g.mesh?.removeFromParent(); if (g.cols && g.of === big()) for (const c of g.cols) try { G.phys.removeCollider(c, false); } catch { /* went with the machine */ } g.mesh = g.fire = g.cols = g.of = null; g.k = 0; }

/* ---------- fire, bangs, scrap ---------- */
const spots = [[0, 40, -78], [18, 25, -58], [-18, 25, -40], [12, 60, -28], [-12, 60, -28], [0, 85, -30], [20, 55, -10], [-20, 48, -40], [17, 30, -18], [-17, 20, -20], [0, 28, 4]], smokes = (p, d) => { const F = G.colossus.fx; if (d < 900) F.puff(p.x + (rnd() - .5) * 2, p.y + 1, p.z + (rnd() - .5) * 2, (rnd() - .5) * 2, 6 + rnd() * 4, (rnd() - .5) * 2, 6, 2, 13, '#1d1815', .5); };
function bang(p, k, d) {
  const F = G.colossus.fx; for (let i = 0; i < 15; i++) F.puff(p.x, p.y, p.z, (rnd() - .5) * 20 * k, rnd() * 14 * k, (rnd() - .5) * 20 * k, .5 + rnd() * .7, 1.5 * k, 7 * k, i % 3 ? '#ff8a2c' : '#ffd98a', .85); for (let i = 0; i < 9; i++) F.puff(p.x, p.y, p.z, (rnd() - .5) * 11 * k, 3 + rnd() * 9, (rnd() - .5) * 11 * k, 4 + rnd() * 3, 3 * k, 15 * k, '#211b17', .6);
  F.flash = { p: p.clone(), t: G.time, k }; const n = Math.round(lerp(46, 14, clamp(d / 500))); for (let i = 0; i < n; i++) { const a = rnd() * TAU, s = (4 + rnd() * 18) * k; F.spark(p.x, p.y, p.z, Math.cos(a) * s, rnd() * 14 * k, Math.sin(a) * s, 1 + rnd() * 1.8, d < 200 ? floorAt(p.x, p.z) + .05 : p.y - 30); }
  setTimeout(() => { if (big()) snd('crash_big', p, 1, .45 + rnd() * .2); }, Math.min(1500, d * 2.6)); shake = Math.max(shake, .8 * k * smooth(260, 20, d));
}
function fall(t, d, m) {                                                 // something breaks off the outside. The later, the bigger, and some of it is torn off in whole slabs
  const s = spots[Math.floor(rnd() * spots.length)], late = clamp(t / 105), slab = rnd() < .25 + .35 * late, k = .7 + rnd() * .6 + (slab ? .5 : 0); at(s[0], s[1], s[2], v); bang(v, k, d); const n = 3 + Math.floor(rnd() * 4 + late * 4), out = w.set(s[0], 0, s[2] + 35).applyQuaternion(m.mesh.quaternion).normalize().clone();
  for (let i = 0; i < n; i++) { const big = slab && i < 1 + late * 1.6; u.copy(out).multiplyScalar(big ? 3 + rnd() * 5 : 6 + rnd() * 20).add({ x: (rnd() - .5) * 15, y: big ? -2 : rnd() * 13 - 3, z: (rnd() - .5) * 15 }); w.copy(v).add({ x: (rnd() - .5) * 6, y: (rnd() - .5) * 6, z: (rnd() - .5) * 6 }); debris.drop(w, u, big ? 3.4 + rnd() * 2.4 : 1 + rnd() * rnd() * 2.8, floorAt).hot = big || rnd() < .6; }
  if (slab) snd('colossus_creak', v, 1, 1.15 + rnd() * .3);
}
/* a crane: leans, tears off, lands across the desert beside the machine */
function cranes(m, d) {
  const s = m.state, left = G.heart.left; if (G.host && left !== null && left < G.heart.RUN && !(s.crane && s.crane2)) { let n = 1e9; for (const p of G.players.values()) if (!p.dead) n = Math.min(n, G.colossus.near(p.pos)); for (const [k, far, late] of [['crane', FAR, 12], ['crane2', FAR2, 7]]) if (!s[k] && (n > far && n < 1e8 || left < late)) { s[k] = +G.time.toFixed(2); touch(m); break; } }
  m.fallen ||= [{}, {}]; crane(m, d, 0, s.crane); crane(m, d, 1, s.crane2);
}
function crane(m, d, i, since) {
  const t = since ? G.time - since : -1, o = m.fallen[i]; if (t < 0) { C.cranePose(m.mesh, i, -1); o.step = 0; return; } const { at: P, load: L, tip, side } = C.CRANES[i], tipY = (x, z) => { at(x, 0, z, u); const y = u.y; return floorAt(u.x, u.z) - y; }; if (!o.step) { o.step = 1; o.y = [tipY(P[0] + side * tip * .9, P[2]), tipY(L[0] + side * 3, L[2])]; at(P[0], P[1] + 6, P[2], v); if (t < 3) { bang(v, 1.5, d); snd('colossus_creak', v, 1, .7); snd('metal_groan', v, 1, .5); } }
  const [k, load, down] = C.cranePose(m.mesh, i, t, ...o.y), F = G.colossus.fx; if (t > 12) return; if (k < 1 && rnd() < .8) { at(P[0], P[1] + 1, P[2], v); for (let j = 0; j < 5; j++) F.spark(v.x, v.y, v.z, (rnd() - .5) * 14, rnd() * 9, (rnd() - .5) * 14, 1 + rnd(), v.y - 16); }
  if (t < 11) for (let j = 0; j < 9; j++) { const q = j / 8, arm = j > 5; C.craneSpot(m.mesh, i, arm ? .9 : .15 + q, arm ? -(j - 5) / 3 : 0, v); const f = (.55 + .5 * hash(Math.floor(G.time * 17), j)) * smooth(11, 8, t); F.flare(v.x, v.y, v.z, '#ff8a2c', f, 13, 6); if (rnd() < .5) F.puff(v.x, v.y, v.z, (rnd() - .5) * 3, 3, (rnd() - .5) * 3, .7, 1.6, 4.5, '#ff8a2c', .8); if (rnd() < .22) F.puff(v.x, v.y, v.z, 0, 4, 0, 4, 2, 9, '#2a221d', .5); }      // it burns, so one sees it go from far away
  if (load && o.step === 1) { o.step = 2; at(L[0] + side * 3, o.y[1] + 1, L[2], v); if (t < 8) thump(v, i ? .8 : 1.2, d); }
  if (down && o.step < 3) { o.step = 3; if (t < 9) for (let j = 0; j < 7; j++) { at(P[0] + side * tip * (j + 1.2) / 7.6, o.y[0] * (j + 1) / 7 + 1, P[2] + (rnd() - .5) * 30, v); thump(v, j === 6 ? 2 : 1, d, j > 4); if (j === 2 || j === 6) bang(v.clone(), 1.5, d); } }
}
function thump(p, k, d, loud = true) {                                   // something very heavy lands
  const F = G.colossus.fx; for (let i = 0; i < 16; i++) { const a = rnd() * TAU, s = (5 + rnd() * 13) * k; F.puff(p.x, p.y, p.z, Math.cos(a) * s, 1.5 + rnd() * 5, Math.sin(a) * s, 3 + rnd() * 2.4, 2 * k, 13 * k, '#b99a72', .55); } for (let i = 0; i < 24; i++) { const a = rnd() * TAU, s = 4 + rnd() * 17; F.spark(p.x, p.y, p.z, Math.cos(a) * s, 2 + rnd() * 12, Math.sin(a) * s, .8 + rnd() * 1.4, p.y - 1); }
  for (let i = 0; i < 3; i++) debris.drop(w.copy(p).add({ x: 0, y: 1, z: 0 }), u.set((rnd() - .5) * 22, 9 + rnd() * 10, (rnd() - .5) * 22), .8 + rnd() * 1.3, floorAt).hot = rnd() < .5; if (loud) { const q = p.clone(); setTimeout(() => { snd('crash_big', q, 1, .4); snd('colossus_settle', q, 1, .6); }, Math.min(900, d * 2.6)); } shake = Math.max(shake, 1.1 * k * smooth(420, 30, d));
}
function burning(p, t, o, hit) { const F = G.colossus?.fx; if (!F) return; if (hit) { if (p.distanceToSquared(G.camera.position) < 19600) snd(o.s > 1.7 ? 'crash_big' : 'crash_small', p, 1, .6 + rnd() * .2); for (let i = 0; i < 6; i++) F.puff(p.x, p.y, p.z, (rnd() - .5) * 7, 1 + rnd() * 3, (rnd() - .5) * 7, 2.4, 1, 5 * o.s, '#c9a273', .45); return; } if (!o.hot || (o.e = (o.e || 0) + 1) % 3) return; const k = clamp((9 - t) / 5); F.puff(p.x, p.y + .2, p.z, 0, o.down ? 2.6 : .5, 0, .45, .9 * o.s * k, .2, '#ff8a2c', .8); if (rnd() < .5) F.puff(p.x, p.y + .6, p.z, 0, 2.4, 0, 2.4, .6 * o.s, 2.8 * o.s, '#2a221d', .36 * k); }
/* inside: sparks out of the ceiling, dust, steam, never on anybody's head */
function indoors(t, m) {
  const p = G.me.pos, a = rnd() * TAU, r = 2.2 + rnd() * 5, F = G.colossus.fx; v.set(p.x + Math.sin(a) * r, p.y + 3 + rnd() * 1.4, p.z + Math.cos(a) * r); const z = rnd(); if (z < .55) { for (let i = 0; i < 22; i++) F.spark(v.x, v.y, v.z, (rnd() - .5) * 4, rnd() * 1.5, (rnd() - .5) * 4, .7 + rnd() * .8, p.y - .8); snd('zap', v, .7, .8 + rnd() * .5); F.flash = { p: v.clone(), t: G.time, k: .16 }; }
  else if (z < .8) { for (let i = 0; i < 9; i++) F.puff(v.x, v.y, v.z, (rnd() - .5), -2 - rnd() * 2, (rnd() - .5), 1.6, .3, 2, '#8a7866', .4); snd('stone', v, .8, .7); } else { for (let i = 0; i < 10; i++) F.puff(v.x, p.y - .4, v.z, (rnd() - .5) * 2, 4 + rnd() * 3, (rnd() - .5) * 2, 1.1, .3, 2.4, '#efe9df', .5); snd('steamPuff', v, .8, .7 + rnd() * .3); }
  if (rnd() < .4) shake = Math.max(shake, .25 + t / 400);
}
function burn(dt, t, m, d) {
  if (!fires) fires = FIRES.map(([when, x, y, z, s]) => { const f = blaze(12, .9); f.position.set(x, y, z); f.scale.set(s * .8, s, s * .8); f.when = when; f.big = s; return f; }); let near = [1e9, 1e9]; for (const l of lamps) l.power = 0;
  for (const f of fires) { if (f.parent !== root) root.add(f); const k = smooth(0, 8, t - f.when); f.visible = k > .01 && d < 900; if (!f.visible) continue; f.userData.k.value = k * (.85 + .3 * t / 120); f.getWorldPosition(v); if ((f.sm = (f.sm || rnd()) - dt) < 0) { f.sm = .22; if (f.when > 14) smokes(v, d); } const n = v.distanceTo(G.camera.position); for (let i = 0; i < 2; i++) if (n < near[i]) { if (!i) { near[1] = near[0]; lamps[1].p.copy(lamps[0].p); lamps[1].power = lamps[0].power; } near[i] = n; lamps[i].p.copy(v).y += 1.2; lamps[i].power = n < 40 ? 17 * k * (.8 + .3 * hash(Math.floor(G.time * 11), i)) : 0; break; } }
  if ((bangT -= dt) < 0) { bangT = lerp(3.4, .5, clamp(t / 108) ** .8) * (.6 + rnd() * .8); if (d < 1600) fall(t, d, m); } const p = G.me, inn = p.deck === m || p.rung?.e === m || G.colossus.inside(p.pos); if (inn && (inT -= dt) < 0) { inT = lerp(2.6, .5, clamp(t / 110)) * (.6 + rnd()); indoors(t, m); }
  if (inn && !G.view) { const k = .0012 + .0035 * clamp(t / 120); G.camera.rotateZ(Math.sin(G.time * 1.3) * k * 3); G.camera.rotateX((rnd() - .5) * k); G.camera.rotateY((rnd() - .5) * k); }
}

/* ---------- current ---------- */
const HUB = [-1.75, 74, -41], hub = V();                                 // where it comes out: high on its back, right behind the heart
const people = f => { for (const p of G.players.values()) if (!p.dead && f(p.pos)) return true; return false; };
function reach(left) {                                                  // a new rope. It comes down close to the machine and runs away from it, or past somebody at a good distance
  const M = big().mesh.position, all = [...G.players.values()].filter(p => !p.dead), k = clamp(1 - left / LATE), b = V(); for (let i = 0; i < 9; i++) {
    const ang = PI + (rnd() + rnd() - 1) * 1.7, r = 28 + rnd() * 75; b.set(M.x + Math.sin(ang) * r, 0, M.z - 45 + Math.cos(ang) * r); if (b.z + G.origin.z > G.edge.z - 8 || people(p => Math.hypot(p.x - b.x, p.z - b.z) < CLEAR + 14)) continue; b.y = floorAt(b.x, b.z) + .06;
    let yaw = Math.atan2(b.x - M.x, b.z - M.z + 20) + (rnd() - .5) * 1.1; const p = all.length && rnd() < .5 ? all[Math.floor(rnd() * all.length)].pos : null; if (p) { const a = Math.atan2(p.x - b.x, p.z - b.z), s = (rnd() < .5 ? -1 : 1) * (CLEAR + 16 + rnd() * 45); yaw = Math.atan2(p.x + Math.cos(a) * s - b.x, p.z - Math.sin(a) * s - b.z); }
    const far = 110 + rnd() ** .8 * 410, sp = lerp(36, 112, rnd()), o = { b, yaw, turn: 0, sp, far, t: 0, hit: 0, grow: .3 + rnd() * .35, life: Math.min(11, Math.max(60, far - r) / sp + .8 + rnd() * 1.4), w: lerp(2.6, 5.2, rnd() * (.5 + .5 * k)), seed: rnd() * 1e3 | 0, side: rnd() - .5, high: rnd(), last: b.clone(), pts: Array.from({ length: A.POINTS }, () => V()), snd: 0 }; bend(o); if (people(p => close(o, p) < CLEAR + 4)) continue; live.push(o); return; }
}
const nz = (x, s) => A.hash2(x + s * 17.3) - .5, X = V(), Z = V(), c0 = V(), c1 = V(), c2 = V();
/* the rope: out of the back level with the ground, over a shoulder, then down. It sways slowly, and small kinks run along it */
function bend(o) {
  const b = o.b, h = hub.y - b.y; X.set(b.x - hub.x, 0, b.z - hub.z); const R = Math.max(1, X.length()); X.divideScalar(R); Z.set(-X.z, 0, X.x); const amp = Math.min(24, 3 + R * .07); c0.copy(hub).addScaledVector(X, R * .34).addScaledVector(Z, o.side * R * .5).y += lerp(-4, 20, o.high); c1.copy(b).addScaledVector(X, -Math.min(30, R * .10)).addScaledVector(Z, o.side * R * .22).y = b.y + h * lerp(.75, 1.15, o.high); c2.copy(b).addScaledVector(X, R * .015).y = b.y + h * .30;
  for (let i = 0; i < A.POINTS; i++) { const s = i / (A.POINTS - 1), r = 1 - s, a = r ** 4, e = 4 * r ** 3 * s, f = 6 * r * r * s * s, g = 4 * r * s ** 3, j = s ** 4, p = o.pts[i], env = Math.min(1, s * 5) * Math.min(1, r * 4.5), T1 = G.time; p.set(0, 0, 0).addScaledVector(hub, a).addScaledVector(c0, e).addScaledVector(c1, f).addScaledVector(c2, g).addScaledVector(b, j);
    p.addScaledVector(Z, env * amp * (nz(s * 5.2 + T1 * .55, o.seed) * 1.9 + nz(s * 15 - T1 * 2.4, o.seed + 1) * .55 + nz(s * 34 + T1 * 7, o.seed + 2) * .16)); p.y += env * amp * (nz(s * 5.8 - T1 * .5, o.seed + 3) * 1.5 + nz(s * 14 + T1 * 2.7, o.seed + 4) * .5); p.addScaledVector(X, env * amp * (nz(s * 6.5 + T1 * .7, o.seed + 5) * 1.1 + nz(s * 17 - T1 * 3, o.seed + 6) * .4)); if (s > .6) p.y = Math.max(p.y, b.y + r * 6); }
}
const ab = V(), ap = V(), close = (o, p) => { let d = 1e9; for (let i = 1; i < o.pts.length; i++) { const a = o.pts[i - 1]; ab.subVectors(o.pts[i], a); ap.subVectors(p, a); d = Math.min(d, ap.addScaledVector(ab, -clamp(ap.dot(ab) / (ab.lengthSq() || 1))).length()); } return d; };
const nor = (x, z) => u.set(floorAt(x - .7, z) - floorAt(x + .7, z), 1.4, floorAt(x, z - .7) - floorAt(x, z + .7)).normalize();
function current(dt, t, m, d) {
  const left = G.heart.RUN - t, F = G.colossus.fx, cam = G.camera.position; arcLamp.power = 0; const hue = arcLamp.color = A.tintBolts(m.state.bolt || 0); arcs.begin(); streams.begin(G.time); at(...HUB, hub); const on = left < LATE && d < 1500, k = clamp(1 - left / LATE); if (on && (arcT -= dt) < 0) { arcT = lerp(1.7, .22, k ** .7) * (.6 + rnd() * .8); if (live.length < Math.round(lerp(2, 9, k))) reach(left); }
  if (on) { const f = .7 + .5 * hash(Math.floor(G.time * 31), 6), big = lerp(.5, 1.3, k) * f; F.flare(hub.x, hub.y, hub.z, '#f6f8f4', big, lerp(8, 17, k), 14); F.flare(hub.x, hub.y, hub.z, hue, big * .31, lerp(26, 60, k), 18);      // the knot they all come from, with small lightning crawling over the hull round it
    for (let i = 0; i < 2 + 3 * k; i++) { const s = Math.floor(G.time * 14) * 31 + i * 7, q = Math.floor(G.time * 26) * 9 + i; if (hash(s, 1) < .3) continue; const a = hash(s, 2) * TAU, r = 9 + hash(s, 3) * 26; at(HUB[0] + Math.cos(a) * r, HUB[1] + Math.sin(a) * r, HUB[2] - 1 + hash(s, 4) * 5, v); let j = q; arcs.arc(hub, v, .11, .8, cam, () => hash(j++, 3)); } }
  let near = 1e9; for (let i = live.length; i--;) { const o = live[i]; o.t += dt; const off = o.t - o.life; if (off > .55) { live.splice(i, 1); continue; } bend(o); if (off < 0 && people(p => close(o, p) < CLEAR)) o.life = Math.min(o.life, o.t);      // too near to somebody: it lets go
    const go = clamp(o.t / o.grow), n = o.b.distanceTo(cam), blink = .82 + .3 * hash(Math.floor(G.time * 34), o.seed), pw = off > 0 ? 1 - off / .55 : 1; streams.put(o.pts, o.w * (off > 0 ? .35 + .65 * pw : 1) * (.9 + .2 * hash(Math.floor(G.time * 22), o.seed)), blink * pw ** .6, o.seed, cam, off > 0 ? 0 : 0, off > 0 ? 1 - .9 * (off / .55) ** 1.4 : go ** .8);
    if (rnd() < dt * 9) { const a = o.pts[8 + Math.floor(rnd() * 32 * go)]; let j = Math.floor(rnd() * 1e4); o.fork = { a, to: V(rnd() - .5, rnd() * .7 - .5, rnd() - .5).multiplyScalar(26), j, t: .12 }; } if (o.fork && (o.fork.t -= dt) > 0) { let j = o.fork.j; arcs.arc(o.fork.a, w.copy(o.fork.a).add(o.fork.to), .10, .9, cam, () => hash(j++, 3)); }
    if (go < 1 || off > 0) continue; if (!o.hit) { o.hit = 1; if (n < 420) snd('arc', o.b, lerp(1, .55, n / 420), .7 + rnd() * .3); if (n < 90) shake = Math.max(shake, .45 * (1 - n / 90)); burst(o.b, 1.4); o.snd = .8; }
    /* along the ground: like a finger drawing, never towards anybody */
    const run = o.sp * smooth(0, .5, o.t - o.grow) * (.75 + .5 * A.hash2(o.t * 1.6 + o.seed)); o.turn = clamp(o.turn + (rnd() - .5) * 9 * dt, -.55, .55); o.yaw += o.turn * dt; for (const p of G.players.values()) { if (p.dead) continue; const px = p.pos.x - o.b.x, pz = p.pos.z - o.b.z, s = Math.sin(o.yaw), c = Math.cos(o.yaw), on = px * s + pz * c, off = px * c - pz * s; if (on > -4 && on < run * .8 + CLEAR + 8 && Math.abs(off) < CLEAR + 9) { o.yaw -= (off >= 0 ? 1 : -1) * dt * 3.4; if (on < run * .12 + CLEAR + 3 && Math.abs(off) < CLEAR + 3) o.life = Math.min(o.life, o.t); } }      // off: how far to its left somebody will be when it goes by
    v.copy(o.b); v.x += Math.sin(o.yaw) * run * dt; v.z += Math.cos(o.yaw) * run * dt; if (v.z + G.origin.z > G.edge.z - 5) o.yaw = PI; if (o.life < o.t) continue; v.y = floorAt(v.x, v.z) + .06; o.b.copy(v); if (o.b.distanceTo(hub) > o.far) o.life = Math.min(o.life, o.t);
    const step = o.b.distanceTo(o.last); if (step > Math.max(.8, o.sp * .03)) { w.copy(o.b).add(o.last).multiplyScalar(.5); const c = o.b.clone().sub(o.last).normalize(), n2 = nor(w.x, w.z).clone(); w.y = floorAt(w.x, w.z) + .05; scars.lay(w, c, n2, step * 1.35 + .4, o.w * (.58 + rnd() * .2)); o.last.copy(o.b); }
    F.flare(o.b.x, o.b.y + .5, o.b.z, '#f8faf6', 1.1 * blink, 5 * o.w / 3.5, 8); F.flare(o.b.x, o.b.y + 1, o.b.z, hue, .31 * blink, 16, 9); if (n < 300) { for (let j = 0; j < 3; j++) F.spark(o.b.x, o.b.y + .1, o.b.z, (rnd() - .5) * 17, 4 + rnd() * 13, (rnd() - .5) * 17, .4 + rnd() * .8, o.b.y); if (rnd() < .35) F.puff(o.b.x, o.b.y, o.b.z, (rnd() - .5) * 3, 3 + rnd() * 3, (rnd() - .5) * 3, 2.2, 1, 5, '#4a4038', .4); if (rnd() < .3) F.puff(o.b.x, o.b.y + .3, o.b.z, (rnd() - .5) * 5, 2 + rnd() * 5, (rnd() - .5) * 5, .5, .7, 2.6, '#ff9a3a', .8); }
    if ((o.snd -= dt) < 0) { o.snd = .75 + rnd() * .4; if (n < 200) snd('arc', o.b, .6 * (1 - n / 240), .8 + rnd() * .5); } if (n < near) { near = n; arcLamp.p.copy(o.b).y += 2.5; arcLamp.power = n < 130 ? 37 * blink : 0; } }
  arcs.end(); streams.end();
}
function burst(p, k) { const F = G.colossus.fx; for (let i = 0; i < 9; i++) F.puff(p.x, p.y + .4, p.z, (rnd() - .5) * 13 * k, 2 + rnd() * 8, (rnd() - .5) * 13 * k, 1.4 + rnd(), 1, 6 * k, i % 3 ? '#8a7866' : '#ffb050', .6); for (let i = 0; i < 16; i++) F.spark(p.x, p.y + .2, p.z, (rnd() - .5) * 24, 5 + rnd() * 14, (rnd() - .5) * 24, .6 + rnd(), p.y); }

/* ---------- afterwards ---------- */
define('ruin', { nosave: true, fixed: true, beyond: true, layer: LAYER.CAR, tags: ['nograb', 'notug'], state: { k: 0, s: 1 }, model(e) { const r = A.ruin(e.state.k), g = new T.Group(); if (e.state.n) r.mesh.material = hullMat(); g.add(r.mesh); r.mesh.scale.setScalar(e.state.s); return g; }, shape(e) { return A.ruin(e.state.k).boxes.map(([w, h, d, x, y, z]) => { const s = e.state.s; return { t: 'box', w: w * s, h: h * s, d: d * s, at: [x * s, y * s, z * s], friction: .7 }; }); } });
const RING = [[0, .5, 24, 1.1], [1, 1.5, 47, 1.3], [2, 2.3, 30, .9], [3, 3.5, 52, 1], [4, 4.2, 26, 1], [1, 5.2, 34, .8], [4, 5.9, 50, 1.2], [2, 4.7, 58, .7]];
function wreckage(P) { for (const [k, a, r, s] of RING) { const x = P.x + Math.sin(a) * r, z = P.z + Math.cos(a) * r; if (Math.abs(x - G.roadX(z)) < 11) continue; q.setFromEuler(new T.Euler((hash(k, a) - .5) * .7, a * 3, (hash(a, k) - .5) * .7)); spawn('ruin', { pos: [x - G.origin.x, G.height(x, z) - .5, z - G.origin.z], rot: q.toArray(), state: { k, s } }); } }
const KEEP = ['ruin', 'sos', 'soscrate', 'colossus', 'colossus2', 'paver', 'roadbook', 'ledger', 'loco', 'wagon'];
on('machineGone', () => {
  G.setWeather('clear', 0, 900); lost = G.time; const P = G.edge.pit; if (!P?.r) return; const x = P.x - G.origin.x, z = P.z - G.origin.z; for (const e of [...G.ents.values()]) { if (e.gone || e.holder || e.mount || e.def.parts || KEEP.includes(e.kind) || e.p.y < -150) continue; if (Math.hypot(e.p.x - x, e.p.z - z) < P.r * 1.12 || typeof e.state.id === 'string' && e.kind === 'dropspot' && P.gone?.includes(e.state.id)) remove(e); }      // cars stay: somebody may want theirs back
});
on('pit', P => { if (P) scars?.wipe(P.x - G.origin.x, P.z - G.origin.z, P.r * 1.6); });
let looked = 0, embers = null, pillar = 0; function after(dt) {
  const P = G.edge?.pit; if (!P) { if (G.host && looked) { looked = 0; for (const e of [...G.ents.values()]) if (e.kind === 'ruin') remove(e); } embers?.removeFromParent(); embers = null; return; } const x = P.x - G.origin.x, z = P.z - G.origin.z, d = Math.hypot(x - G.camera.position.x, z - G.camera.position.z);
  if (G.host && !looked && d < 900) { looked = 1; wreckage(P); } if (!lost || G.time - lost > 260 || d > 900) { if (embers) { embers.removeFromParent(); embers = null; } return; }
  if (!embers) { embers = new T.Group(); for (let i = 0; i < 6; i++) { const f = blaze(10, .9), a = i * 1.1 + .4, r = 7 + i * 5.2; f.at = [Math.sin(a) * r, Math.cos(a) * r]; { const X = P.x + f.at[0] - G.roadX(P.z + f.at[1]); if (Math.abs(X) < 7) f.at[0] += (X < 0 ? -7 : 7) - X; }      // the way through stays free
      f.scale.setScalar(1.5 + hash(i, 8) * 1.8); embers.add(f); } G.scene.add(embers); }
  const F = G.colossus.fx, k = smooth(260, 150, G.time - lost) * smooth(3, 9, G.time - lost); if ((pillar -= dt) < 0 && k > .05) { pillar = .34; const a = rnd() * TAU, r = rnd() * 9; F.puff(x + Math.cos(a) * r, floorAt(x, z) + 2, z + Math.sin(a) * r, (G.weather.wind?.x || 0) * .4 + rnd() - .5, 9 + rnd() * 3, (G.weather.wind?.z || 0) * .4 + rnd() - .5, 13, 5, 34, '#1f1a17', .5 * k); } for (const f of embers.children) { f.position.set(x + f.at[0], floorAt(x + f.at[0], z + f.at[1]) - .1, z + f.at[1]); f.userData.k.value = k; if ((f.sm = (f.sm || rnd()) - dt) < 0) { f.sm = .3; F.puff(f.position.x, f.position.y + 1.5, f.position.z, G.weather.wind?.x * .3 || 0, 4, G.weather.wind?.z * .3 || 0, 7, 1.6, 10, '#2a2420', .34 * k); } }
}

on('rebase', (dx, dz) => { debris?.shift(dx, dz); scars?.shift(dx, dz); for (const o of live) if (o) for (const p of [o.b, o.last, ...o.pts]) { p.x -= dx; p.z -= dz; } });
system({ name: 'collapse', order: 60.5, frame(dt) {
  if (!G.me || !G.colossus?.fx) return; if (!debris) { debris = A.makeDebris(); arcs = A.makeArcs(); streams = A.makeStreams(); scars = A.makeScars(); G.scene.add(debris.mesh, arcs.mesh, streams.mesh, scars.mesh); root = new T.Group(); }
  const m = big(), t = m ? ran() : -1, F = G.colossus.fx; for (const l of lamps) l.power = 0; arcLamp.power = 0; if (t < 0) { if (live.length || arcs.mesh.visible || streams.mesh.visible) { live.length = 0; arcs.begin(); arcs.end(); streams.begin(0); streams.end(); } if (root.parent) { root.removeFromParent(); for (const g of GIRDERS) clear(g); } }
  else { if (root.parent !== m.mesh) m.mesh.add(root); const d = m.mesh.position.distanceTo(G.camera.position); girders(dt, t, m); burn(dt, t, m, d); cranes(m, d); current(dt, t, m, d); }
  debris.tick(dt, burning); scars.tick(dt); after(dt); if (F.flash) { const f = F.flash, k = 1 - (G.time - f.t) / .45; if (k <= 0) F.flash = null; else F.flare(f.p.x, f.p.y, f.p.z, '#ffb060', 2.4 * k, 60 * f.k, 6); }
  if (shake > .01) { shake = damp(shake, 0, 2.6, dt); if (!G.view) { const k = shake * .02; G.camera.rotateX((rnd() - .5) * k); G.camera.rotateY((rnd() - .5) * k); G.camera.rotateZ((rnd() - .5) * k * 1.5); } }
} });
