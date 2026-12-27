// The way out: from the moment the bomb is in the heart until the machine is gone it falls apart around you. Nothing here ever hurts anybody.
//   GIRDERS  come down on the same second for everybody and stay: things to jump over or to walk round. One gets its collider only once nobody stands there
//   fires, bangs, scrap   pictures only, more of them the less time is left
//   arcs     in the last seconds current looks for the ground, far around: never within CLEAR metres of anybody, but it burns a line wherever it lands
//   the hole G.edge.pit (goal.js) and world.js; here only the wreckage round it, its smoke, and the weather that calms down
// Shapes: src/art/collapse.js. The clock: G.heart.left (heart.js). The blast itself: sos.js.
import * as T from 'three';
import { G, LAYER, layers, shapeDesc, define, spawn, remove, on, system } from '../core.js';
import { clamp, lerp, smooth, damp, hash, PI, TAU } from '../lib.js';
import { blaze } from '../art/blaze.js';
import * as A from '../art/collapse.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), q = new T.Quaternion(), UP = V(0, 1, 0), rnd = Math.random, big = () => G.colossus?.e, snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p.clone(), vol, pitch), say = (t, s) => G.tell?.(t, s);
const at = (x, y, z, o) => o.set(x, y, z).applyQuaternion(big().mesh.quaternion).add(big().mesh.position), floorAt = (x, z) => G.height(x + G.origin.x, z + G.origin.z);
/* seconds after the clock starts, then x, y (the floor it lands on), z in the machine's metres, length, turned by, burning */
const GIRDERS = [[3, 5.4, 68.75, -30, 5, 1.45, 1], [11, 11.4, 53.75, -34.6, 5.4, .2, 0], [18, 8.2, 53.75, -40.4, 3.6, 1.3, 1], [25, 8.6, 38.75, -47.4, 4, 1.7, 1], [32, 15.6, 16.25, -54, 5, .25, 0], [38, 6, 16.25, -57.5, 5, 1.3, 1], [44, -3.9, 1.25, -66.5, 3.6, .5, 1], [58, 4, 1.25, -41, 3.6, -.45, 1], [70, -4.1, 1.25, -36, 3, .3, 1]].map(([t, x, y, z, len, yaw, hot], i) => ({ i, t, x, y: y + .3, z, len, yaw, hot, k: 0, mesh: null, cols: null }));
const FIRES = [[5, -7.6, 68.75, -21, 1.5], [9, 6.6, 68.75, -35.4, 1.3], [16, -11, 53.75, -19.5, 2], [22, -12, 38.75, -46, 2.4], [28, 11, 38.75, -12, 3], [34, -21, 16.25, -52, 3.4], [40, 20, 16.25, -34, 3], [48, 0, 83.75, -36, 3.4], [56, -11.7, 46, -30, 3.6], [62, -4.7, 1.25, -52, 1.6], [74, 4.8, 1.25, -68, 1.6], [84, 13, 46.5, -40, 4], [94, 0, 90, -30, 5]];
const CLEAR = 9, LATE = 34; let fires = null, debris = null, arcs = null, scars = null, bangT = 0, inT = 0, shake = 0, arcT = 0, buzz = 0, lost = 0, root = null; const live = [], glows = G.glows ||= [], lamps = [0, 1].map(() => ({ p: V(), color: '#ff7a2a', power: 0, far: 26 })), arcLamp = { p: V(), color: '#7dff5a', power: 0, far: 46 }; glows.push(...lamps, arcLamp);
const ran = () => { const l = G.heart?.left; return l === null || l === undefined || l > G.heart.RUN ? -1 : G.heart.RUN - l; };

/* ---------- girders ---------- */
const span = (g, o, s) => o.set(g.x + Math.cos(g.yaw) * s, g.y, g.z - Math.sin(g.yaw) * s);
function free(g) { for (const o of [G.me, ...G.ents.values()]) { if (!o || o !== G.me && !o.def?.parts || o.dead) continue; const p = o.pos || o.p, r = o === G.me ? 1.1 : 3.4; G.colossus.local(p, u); if (Math.abs(u.y - g.y) > 4) continue; const c = Math.cos(g.yaw), s = -Math.sin(g.yaw), dx = u.x - g.x, dz = u.z - g.z, along = clamp(dx * c + dz * s, -g.len / 2, g.len / 2); if (Math.hypot(dx - along * c, dz - along * s) < r) return false; } return true; }
function girders(dt, t, m) {
  for (const g of GIRDERS) {
    if (t < g.t) { if (g.mesh) clear(g); continue; } if (g.of && g.of !== m) clear(g); if (!g.mesh) { if (!free(g)) continue; g.of = m; g.mesh = A.girder(g.len); g.mesh.rotation.y = g.yaw; if (g.hot) { g.mesh.add(g.fire = blaze(9, .8)); g.fire.position.set(g.len * .28, .15, 0); } root.add(g.mesh); g.k = t - g.t > 3 ? 1 : 0; at(g.x, g.y + 5, g.z, v); if (!g.k && v.distanceTo(G.camera.position) < 60) snd('colossus_creak', v, .9, 1.25); }
    if (g.k < 1) { g.k = Math.min(1, g.k + dt * 1.5); const h = 1 - g.k ** 2; g.mesh.position.set(g.x, g.y + h * 7.5, g.z); g.mesh.rotation.z = h * .9; if (g.k >= 1) { at(g.x, g.y, g.z, v); const d = v.distanceTo(G.camera.position); if (d < 70) { snd('crash_big', v, 1, .8 + rnd() * .15); shake = Math.max(shake, smooth(30, 3, d)); } if (d < 90) for (let i = 0; i < 26; i++) { span(g, w, (rnd() - .5) * g.len); at(w.x, w.y, w.z, w); G.colossus.fx.spark(w.x, w.y, w.z, (rnd() - .5) * 9, 2 + rnd() * 5, (rnd() - .5) * 9, .6 + rnd(), w.y - .3); if (i % 3 === 0) G.colossus.fx.puff(w.x, w.y, w.z, (rnd() - .5) * 4, .6, (rnd() - .5) * 4, 1.6, .6, 2.6, '#8a7866', .4); } } }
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
function fall(t, d, m) {                                                 // something breaks off the outside
  const s = spots[Math.floor(rnd() * spots.length)], k = .7 + rnd() * .6; at(s[0], s[1], s[2], v); bang(v, k, d); const n = 2 + Math.floor(rnd() * 3 + t / 45), out = w.set(s[0], 0, s[2] + 35).applyQuaternion(m.mesh.quaternion).normalize().clone();
  for (let i = 0; i < n; i++) { u.copy(out).multiplyScalar(4 + rnd() * 13).add({ x: (rnd() - .5) * 13, y: 2 + rnd() * 10, z: (rnd() - .5) * 13 }); w.copy(v).add({ x: (rnd() - .5) * 5, y: (rnd() - .5) * 5, z: (rnd() - .5) * 5 }); debris.drop(w, u, 1 + rnd() * rnd() * 2.6, floorAt).hot = rnd() < .6; }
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
  if ((bangT -= dt) < 0) { bangT = lerp(8, 1.1, clamp(t / 112)) * (.6 + rnd() * .8); if (d < 1600) fall(t, d, m); } const p = G.me, inn = p.deck === m || p.rung?.e === m || G.colossus.inside(p.pos); if (inn && (inT -= dt) < 0) { inT = lerp(2.6, .5, clamp(t / 110)) * (.6 + rnd()); indoors(t, m); }
  if (inn && !G.view) { const k = .0012 + .0035 * clamp(t / 120); G.camera.rotateZ(Math.sin(G.time * 1.3) * k * 3); G.camera.rotateX((rnd() - .5) * k); G.camera.rotateY((rnd() - .5) * k); }
}

/* ---------- current ---------- */
const people = f => { for (const p of G.players.values()) if (!p.dead && f(p.pos)) return true; return false; }, passes = (a, b, r) => people(p => { w.copy(b).sub(a); const k = clamp(u.copy(p).sub(a).dot(w) / w.lengthSq()); return w.multiplyScalar(k).add(a).distanceTo(p) < r; });
function strike(left, d) {
  const L = G.colossus.LAMPS.filter(l => l[1] > 24), s = rnd() < .75 ? L[Math.floor(rnd() * L.length)] : spots[Math.floor(rnd() * spots.length)], a = at(s[0], s[1], s[2], V()), M = big().mesh.position, me = G.me.pos; let b = null; for (let i = 0; i < 8 && !b; i++) { const ang = rnd() * TAU; b = V(); if (d < 420 && rnd() < .6) { const r = CLEAR + 5 + rnd() * rnd() * 75; b.set(me.x + Math.sin(ang) * r, 0, me.z + Math.cos(ang) * r); } else { const r = 45 + rnd() ** 1.4 * 330; b.set(M.x + Math.sin(ang) * r, 0, M.z + Math.cos(ang) * r - 20); } b.y = floorAt(b.x, b.z) + .06; const z = b.z + G.origin.z; if (z > G.edge.z - 4 && Math.abs(b.x - M.x) < 30 || passes(a, b, CLEAR)) b = null; }
  if (!b) return; const dir = V(rnd() - .5, 0, rnd() - .5).normalize(); live.push({ s, a, b, dir, turn: (rnd() - .5) * 5, sp: 7 + rnd() * 20, t: 0, life: .35 + rnd() * .9, w: lerp(.10, .22, rnd()), seed: rnd() * 1e4 | 0, last: b.clone() }); const n = b.distanceTo(G.camera.position); if (n < 260) { snd('arc', b, lerp(1, .5, n / 260), .8 + rnd() * .4); if (n < 60) shake = Math.max(shake, .3 * (1 - n / 60)); }
}
const nor = (x, z) => u.set(floorAt(x - .7, z) - floorAt(x + .7, z), 1.4, floorAt(x, z - .7) - floorAt(x, z + .7)).normalize();
function current(dt, t, m, d) {
  const left = G.heart.RUN - t, F = G.colossus.fx, cam = G.camera.position; arcLamp.power = 0; arcs.begin(); if (left < LATE && d < 1500 && (arcT -= dt) < 0) { const k = clamp(1 - left / LATE); arcT = lerp(1.5, .10, k ** .8) * (.5 + rnd()); if (live.length < 12) strike(left, d); if (left < 3 && live.length < 12) strike(left, d); }
  let near = 1e9; for (let i = live.length; i--;) { const o = live[i]; o.t += dt; if (o.t > o.life) { live.splice(i, 1); continue; } at(o.s[0], o.s[1], o.s[2], o.a); o.dir.applyAxisAngle(UP, o.turn * dt); v.copy(o.b).addScaledVector(o.dir, o.sp * dt); v.y = floorAt(v.x, v.z) + .06; if (people(p => p.distanceTo(v) < CLEAR)) { o.life = 0; continue; } o.b.copy(v);
    const step = o.b.distanceTo(o.last); if (step > .55) { w.copy(o.b).add(o.last).multiplyScalar(.5); const c = o.b.clone().sub(o.last).normalize(), n = nor(w.x, w.z).clone(); w.y = floorAt(w.x, w.z) + .045; scars.lay(w, c, n, step * 1.25, .32 + rnd() * .3); if (rnd() < .3) scars.lay(w, c.applyAxisAngle(UP, .7 - rnd() * 1.4), n, 1 + rnd() * 1.6, .16); o.last.copy(o.b); }
    const blink = hash(Math.floor(G.time * 50), o.seed); if (blink > .16) { let j = Math.floor(G.time * 24) * 7 + o.seed; arcs.arc(o.a, o.b, o.w, .5 + .75 * blink, cam, () => hash(j++, 3)); } const n = o.b.distanceTo(cam); F.flare(o.b.x, o.b.y + .3, o.b.z, '#9dff7a', (.6 + blink) * 1.2, 5, 5); F.flare(o.a.x, o.a.y, o.a.z, '#9dff7a', .4 + blink, 7, 5); if (n < 220) for (let j = 0; j < 2; j++) F.spark(o.b.x, o.b.y + .1, o.b.z, (rnd() - .5) * 12, 2 + rnd() * 8, (rnd() - .5) * 12, .3 + rnd() * .5, o.b.y); if (rnd() < .3) F.puff(o.b.x, o.b.y, o.b.z, 0, 1.6, 0, 1.5, .4, 2.2, '#4a5a44', .35);
    if (n < near) { near = n; arcLamp.p.copy(o.b).y += 1.5; arcLamp.power = n < 90 ? 60 * blink : 0; } }
  arcs.end();
}

/* ---------- afterwards ---------- */
define('ruin', { nosave: true, fixed: true, beyond: true, layer: LAYER.CAR, tags: ['nograb', 'notug'], state: { k: 0, s: 1 }, model(e) { const r = A.ruin(e.state.k), g = new T.Group(); g.add(r.mesh); r.mesh.scale.setScalar(e.state.s); return g; }, shape(e) { return A.ruin(e.state.k).boxes.map(([w, h, d, x, y, z]) => { const s = e.state.s; return { t: 'box', w: w * s, h: h * s, d: d * s, at: [x * s, y * s, z * s], friction: .7 }; }); } });
const RING = [[0, .5, 24, 1.1], [1, 1.5, 47, 1.3], [2, 2.3, 30, .9], [3, 3.5, 52, 1], [4, 4.2, 26, 1], [1, 5.2, 34, .8], [4, 5.9, 50, 1.2], [2, 4.7, 58, .7]];
function wreckage(P) { for (const [k, a, r, s] of RING) { const x = P.x + Math.sin(a) * r, z = P.z + Math.cos(a) * r; if (Math.abs(x - G.roadX(z)) < 11) continue; q.setFromEuler(new T.Euler((hash(k, a) - .5) * .7, a * 3, (hash(a, k) - .5) * .7)); spawn('ruin', { pos: [x - G.origin.x, G.height(x, z) - .5, z - G.origin.z], rot: q.toArray(), state: { k, s } }); } }
on('machineGone', () => { G.setWeather('clear', 0, 900); lost = G.time; });
let looked = 0, embers = null; function after(dt) {
  const P = G.edge?.pit; if (!P) { if (G.host && looked) { looked = 0; for (const e of [...G.ents.values()]) if (e.kind === 'ruin') remove(e); } embers?.removeFromParent(); embers = null; return; } const x = P.x - G.origin.x, z = P.z - G.origin.z, d = Math.hypot(x - G.camera.position.x, z - G.camera.position.z);
  if (G.host && !looked && d < 900) { looked = 1; wreckage(P); } if (!lost || G.time - lost > 260 || d > 900) { if (embers) { embers.removeFromParent(); embers = null; } return; }
  if (!embers) { embers = new T.Group(); for (let i = 0; i < 6; i++) { const f = blaze(10, .9), a = i * 1.1 + .4, r = 7 + i * 5.2; f.at = [Math.sin(a) * r, Math.cos(a) * r]; { const X = P.x + f.at[0] - G.roadX(P.z + f.at[1]); if (Math.abs(X) < 7) f.at[0] += (X < 0 ? -7 : 7) - X; }      // the way through stays free
      f.scale.setScalar(1.5 + hash(i, 8) * 1.8); embers.add(f); } G.scene.add(embers); }
  const F = G.colossus.fx, k = smooth(260, 150, G.time - lost) * smooth(3, 9, G.time - lost); for (const f of embers.children) { f.position.set(x + f.at[0], floorAt(x + f.at[0], z + f.at[1]) - .1, z + f.at[1]); f.userData.k.value = k; if ((f.sm = (f.sm || rnd()) - dt) < 0) { f.sm = .3; F.puff(f.position.x, f.position.y + 1.5, f.position.z, G.weather.wind?.x * .3 || 0, 4, G.weather.wind?.z * .3 || 0, 7, 1.6, 10, '#2a2420', .34 * k); } }
}

on('rebase', (dx, dz) => { debris?.shift(dx, dz); scars?.shift(dx, dz); for (const o of live) for (const p of [o.a, o.b, o.last]) { p.x -= dx; p.z -= dz; } });
system({ name: 'collapse', order: 60.5, frame(dt) {
  if (!G.me || !G.colossus?.fx) return; if (!debris) { debris = A.makeDebris(); arcs = A.makeArcs(); scars = A.makeScars(); G.scene.add(debris.mesh, arcs.mesh, scars.mesh); root = new T.Group(); }
  const m = big(), t = m ? ran() : -1, F = G.colossus.fx; for (const l of lamps) l.power = 0; arcLamp.power = 0; if (t < 0) { if (live.length || arcs.mesh.visible) { live.length = 0; arcs.begin(); arcs.end(); } if (root.parent) { root.removeFromParent(); for (const g of GIRDERS) clear(g); } }
  else { if (root.parent !== m.mesh) m.mesh.add(root); const d = m.mesh.position.distanceTo(G.camera.position); girders(dt, t, m); burn(dt, t, m, d); current(dt, t, m, d); }
  debris.tick(dt, burning); scars.tick(dt); after(dt); if (F.flash) { const f = F.flash, k = 1 - (G.time - f.t) / .45; if (k <= 0) F.flash = null; else F.flare(f.p.x, f.p.y, f.p.z, '#ffb060', 2.4 * k, 60 * f.k, 6); }
  if (shake > .01) { shake = damp(shake, 0, 2.6, dt); if (!G.view) { const k = shake * .02; G.camera.rotateX((rnd() - .5) * k); G.camera.rotateY((rnd() - .5) * k); G.camera.rotateZ((rnd() - .5) * k * 1.5); } }
} });
