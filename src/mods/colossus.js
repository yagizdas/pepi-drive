// The Colossus of ending A (src/ending.js): the big machine at the end of the made world, and the only one you see: `paver` (goal.js) is its clockwork, without a body. It follows G.edge and changes nothing about how the world is made.
// Here: how it walks, its decks and ladders (nobody falls from them), its horn, its groaning and its sparks. Everybody works all of it out from the edge and the clock, so nothing is sent.
import * as T from 'three';
import { G, STEP, LAYER, layers, shapeDesc, system, define, on, spawn, remove, get, place, is, touch } from '../core.js';
import { clamp, lerp, smooth, damp, hash, PI, TAU, kit } from '../lib.js';
import { makePuffs, makeFlares, makeBeam } from '../art/goal.js';
import * as A from '../art/colossus.js';
import { U } from '../art/nature.js';
import { part } from '../ending.js';

const ME = 0;                                                          // ending A. The other machine: exhaust.js

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), q = new T.Quaternion(), eul = new T.Euler(0, 0, 0, 'YXZ'), UP = V(0, 1, 0), LEGS0 = A.solid().length, LONG = 60, FEET = .83, CLIMB = 3.3, FAST = 5.2;
const FOOT = [...A.BOGIES.map(([x, z]) => [x, z, A.LEG.w / 2 + .45, A.LEG.d / 2 + .5]), ...A.SHOVE.map(b => [b.x, b.z, b.w / 2 + .45, b.d / 2 + .5])];      // everything that shoves: middle and half its size
const inside = (l, m = 0) => Math.abs(l.x) < A.BAY.x + m && l.z < A.BAY.z1 + m && l.z > A.BAY.z0 - A.BAY.ramp - 1 - m && l.y > -1 && l.y < A.BAY.y1 + 1 || l.x > 0 && l.x < 14.5 && l.z > -60 && l.z < -54 && l.y > A.BAY.y0 - .5 && l.y < A.BAY.y1;      // in the bay, on its ramp or at the ladder beside it: machine metres
const GAP = [8, 18];                                                   // seconds between two creaks, each about seven long: quiet in between
export const HORN = { every: 120, from: 6000, first: 500, wide: 800, push: 8 };      // seconds of game time between two blasts, metres from which it is heard. The first one comes when somebody is `first` metres away: once in a trip it blows the fog away, `wide` metres in `push` seconds. From then on the big fog stays behind on the road, only a thin layer lies round the machine, and the horn is a sound
const fx = { flash: null, puff: (...a) => puffs?.puff(...a), flare: (...a) => flares?.add(...a), spark: (...a) => sparks?.add(...a) };      // smoke, glowing dots and sparks, also for others
const mine = () => G.ending === ME; let shown = true, big = null, puffs, flares, sparks, beams = [], engine = null, scrap = null; const night = () => clamp(G.weather.night ?? 0), say = (n, p, vol, pitch) => G.sfx.play(n, p, vol, pitch);

define('colossus', { nosave: true, fixed: true, own: true /* every computer places it itself, the network leaves it alone: otherwise whoever stands on it is pushed along */, deck: true, layer: LAYER.CAR, tags: ['nograb', 'paver'], state: { t0: 0, every: HORN.every, hatch: 0, slot: 0, drop: 0, crane: 0 /* when they fell */, crane2: 0, slow: 0 /* somebody is parked in there: it walks */, core: 0 /* what stands in its hall: 0 the heart, 1 the reactor, 2 the world engine (art/cores.js) */, bolt: 0 /* colour of its lightning, BOLTS in art/collapse.js */ }, model: () => A.colossusModel(), act(e, id, p) { if (id === 'slot' && p && !p.dead) G.heart?.put(p); if (id === 'drop' && p && !p.dead) G.heart?.drop(); }, shape: () => [...A.solid(), ...A.BOGIES.map(([x, z]) => ({ t: 'box', ...A.LEG, at: [x, A.LEG.h / 2, z], friction: .3 })), ...A.KEEL.map(b => ({ ...b, friction: .3 }))],
  spawned(e) { e.body.setBodyType(G.R.RigidBodyType.KinematicPositionBased, true); for (let i = 0; i < LEGS0; i++) e.body.collider(i).setCollisionGroups(layers(LAYER.MOB, LAYER.ITEM)); for (let i = LEGS0 + 4; i < e.body.numColliders(); i++) e.body.collider(i).setCollisionGroups(layers(LAYER.CAR, ALL)); e.tilt = SHUT; e.floor = G.phys.createRigidBody(G.R.RigidBodyDesc.fixed()); e.floor.userData = e; for (const s of A.solid()) G.phys.createCollider(shapeDesc(s).setCollisionGroups(layers(LAYER.CAR, LAYER.PLAYER)), e.floor); e.flap = [[e.body, ALL], [e.floor, LAYER.PLAYER]].map(([b, hits]) => G.phys.createCollider(shapeDesc(A.RAMP).setCollisionGroups(layers(LAYER.CAR, hits)), b)); hang(e); if (big && big !== e && G.host) remove(big); big = e; e.lift = [0, 0, 0, 0]; e.dist = 0; e.spark = 2; e.moan = 4; pose(e); place(e, e.p, e.q); set(e); for (let i = 0; i < 4; i++) e.lift[i] = under(e, i); }, removed(e) { if (big === e) big = null; if (e.floor) G.phys.removeRigidBody(e.floor); e.floor = null; for (const p of G.players.values()) { if (p.deck === e) p.deck = null; if (p.rung?.e === e) p.rung = null; } engine?.stop(); engine = null; } });
part(ME, { colossus: { get e() { return big; }, fling: d => fling(d), inside: p => !!big && inside(local(big, p, u)), local: (p, o) => local(big, p, o), HEART: A.HEART, SLOT: A.SLOT, ROOM: A.ROOM, HALL: A.HALL, DOOR: A.DOOR, BAY: A.BAY, get horn() { return blast; }, front, back: () => back(), HORN, blow, close: sec => { if (big && G.host) { big.state.t0 = 0; if (G.save) G.save.horned = 0; big.quiet = G.time + sec; touch(big); } }, DECKS: A.DECKS, LADDERS: A.LADDERS, LAMPS: A.LAMPS, BACK: A.BACK, fx, lampAt: (i, o) => A.lampAt(big.mesh, i, o),
  /* metres from p to its bodywork, and where that is (o): 0 inside */
  near(p, o) { const e = big; if (!e) return 1e9; local(e, p, w); u.set(clamp(w.x, -23, 23), clamp(w.y, 0, 60), clamp(w.z, -A.BACK, 9)); const d = u.distanceTo(w); o?.copy(u).applyQuaternion(e.q).add(e.p); return d; },
  /* does the thing at (x, z), so wide, stand where the machine still is? */
  over(x, z, r = 0) { const e = big; if (!e) return false; w.set(x, e.p.y, z).sub(e.p).applyQuaternion(q.copy(e.q).invert()); return Math.abs(w.x) < 25 + r && w.z < 12 + r && w.z > -A.BACK - 4 - r; } } });

/* Two bodies: things and cars feel the moving one. People stand on `floor`, which jumps along without having a speed: the walking code of the physics engine adds the speed of a moving floor by itself, and carry() would do it twice. */
const set = e => { e.floor.setTranslation(e.p, false); e.floor.setRotation(e.q, false); };

/* ---------- the hatch at the back: open for whoever comes near, shut behind a car that holds on inside, until its driver wants out or somebody comes from outside. Once the bomb is in the heart only EMERGENCY DROP opens it, at once. Its end lies on the road, wherever that is ---------- */
const SHUT = 1.38, ALL = LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB, tilt = new T.Quaternion(), X1 = V(1, 0, 0);
function hang(e) { tilt.setFromAxisAngle(X1, e.tilt); v.set(0, -.25 * A.SC, -A.BAY.ramp / 2).applyQuaternion(tilt); for (const c of e.flap) { c.setTranslationWrtParent({ x: v.x, y: v.y + A.BAY.y0, z: v.z + A.BAY.z0 }); c.setRotationWrtParent(tilt); } }
function hatch(e) {
  const s = e.state; if (G.host && (e.look = (e.look || 0) + 1) % 12 === 0) { v.set(0, 2, A.BAY.z0).applyQuaternion(e.q).add(e.p); const has = [...G.ents.values()].some(c => c.def.parts && c.state.dock); let d = 1e9; for (const p of G.players.values()) if (!p.dead && !(has && (p.deck === e || p.rung || get(p.seat?.to)?.state.dock || inside(local(e, p.pos, w), 1)))) d = Math.min(d, p.pos.distanceTo(v)); const slow = has || s.slot ? 1 : 0; if (slow !== s.slow) { s.slow = slow; touch(e); } const on = s.drop || !s.slot && d < (s.hatch ? 170 : 120) ? 1 : 0; if (on !== s.hatch) { s.hatch = on; touch(e); } }
  let to = SHUT; if (s.hatch) { v.set(0, 0, A.BAY.z0 - A.BAY.ramp).applyQuaternion(e.q).add(e.p); w.set(0, 1, 0).applyQuaternion(e.q); to = Math.asin(clamp((top(v.x + G.origin.x, v.z + G.origin.z) - v.y + .03 - A.BAY.y0) / A.BAY.ramp, -.42, .3)); }
  if (e.wasHatch !== s.hatch) { if (e.wasHatch !== undefined) { at0(e, 0, A.BAY.y0, A.BAY.z0, v); say('colossus_settle', v.clone(), .8, 1.2); say('steamPuff', v.clone(), .8, .6); } e.wasHatch = s.hatch; } const was = e.tilt, far = Math.abs(to - was); e.tilt = far < .12 ? damp(was, to, 5, STEP) : was + Math.sign(to - was) * Math.min(far, (s.drop ? 3.4 : .42) * STEP); if (far >= .12) e.slam = 1; else if (e.slam) { e.slam = 0; at0(e, 0, 0, s.hatch ? A.BAY.z0 - A.BAY.ramp : A.BAY.z0, v); say(s.drop ? 'crash_big' : 'crash_small', v.clone(), 1, .5); say('clank', v.clone(), 1, .5); if (s.drop) for (let i = 0; i < 14; i++) puffs?.puff(v.x + (Math.random() - .5) * 9, v.y + .3, v.z, (Math.random() - .5) * 6, 1 + Math.random() * 2, -2 - Math.random() * 5, 2.4, 1, 5, '#c9a273', .5); }
  if (Math.abs(e.tilt - (e.hung ?? 9)) > 1e-4) { e.hung = e.tilt; hang(e); }
}
const at0 = (e, x, y, z, o) => o.set(x, y, z).applyQuaternion(e.q).add(e.p);

/* ---------- it stands on the road like a bridge: the line between two far points, never the bumps ---------- */
// On a bridge the ground is the bottom of the gap: there the deck of the road counts, and only the wheels reach down
const top = (x, z) => { const f = G.road.feature(z); return f?.t === 'bridge' && Math.abs(z - f.z) < f.hw + 1.5 && Math.abs(G.road.off(x, z)) < 5 ? G.road.y(z) : G.height(x, z); };
/* It mends the bridges it goes over: steel plates from end to end with a kerb on both sides, whatever planks are missing. Everybody lays them for himself, they lie there until they are far away */
const mended = new Map(); let look = 0;
function mend(z0) {
  if (look++ % 30) return; const me = G.camera.position.z + G.origin.z; if (z0 !== null) for (let z = z0 - 260; z <= z0 + 30; z += 145) { const f = G.road.feature(z); if (f?.t !== 'bridge' || mended.has(f.z) || f.z + f.hw < z0 - 230 || f.z - f.hw > z0 + 20) continue; const o = { z: f.z, bodies: [], mesh: null }, k = kit(), x0 = G.roadX(f.z), n = Math.ceil((f.hw + 1.5) / 2);
    for (let i = -n; i < n; i++) { const a = f.z + i * 2, m = a + 1, y = G.road.y(m) + .02, dy = G.road.y(a + 2) - G.road.y(a), dx = G.roadX(a + 2) - G.roadX(a), pt = -Math.atan2(dy, 2), yw = Math.atan2(dx, 2), x = G.roadX(m); k.box(8.4, .14, 2.04, i % 2 ? '#54463a' : '#4a3d34', x - x0, y - .07, m - f.z, pt, yw, 0); for (const s of [-1, 1]) { k.box(.3, .42, 2.04, (i >> 1) % 2 ? '#c99a24' : '#231f1d', x - x0 + s * 4.1 * Math.cos(yw), y + .18, m - f.z - s * 4.1 * Math.sin(yw), pt, yw, 0); k.box(.16, .05, .16, '#8b7a68', x - x0 + s * 3.4, y + .02, m - f.z - .7, pt, yw, 0); }
      const b = G.phys.createRigidBody(G.R.RigidBodyDesc.fixed().setTranslation(x - G.origin.x, y, m - G.origin.z)); eul.set(pt, yw, 0); b.setRotation(q.setFromEuler(eul), false); for (const [w, hh, X, Y] of [[8.4, .3, 0, -.15], [.3, .5, -4.1, .2], [.3, .5, 4.1, .2]]) G.phys.createCollider(shapeDesc({ t: 'box', w, h: hh, d: 2.1, at: [X, Y, 0], friction: .9 }).setCollisionGroups(layers(LAYER.GROUND, 0xffff)), b); b.userData = null; o.bodies.push(b); }
    o.mesh = k.mesh('matte'); o.mesh.position.set(x0 - G.origin.x, 0, f.z - G.origin.z); o.mesh.receiveShadow = true; o.mesh.raycast = () => {}; G.scene.add(o.mesh); mended.set(f.z, o); }
  for (const o of mended.values()) if (Math.abs(o.z - me) > 1300) unmend(o);
}
const unmend = o => { for (const b of o.bodies) G.phys.removeRigidBody(b); o.mesh.removeFromParent(); o.mesh.geometry.dispose(); mended.delete(o.z); };
on('pit', p => { if (p) for (const o of [...mended.values()]) if (Math.abs(o.z - p.z) < 140 && G.road.feature(o.z)?.t !== 'bridge') unmend(o); });
on('rebase', (dx, dz) => { for (const o of mended.values()) { o.mesh.position.x -= dx; o.mesh.position.z -= dz; } });
const E = { n: 6 };
function pose(e) {
  const z = G.edge.z, a = z + 1, b = z - LONG, xa = G.roadX(a), xb = G.roadX(b); let y = 0, up = -1e9, off = 0; for (let i = 0; i <= E.n; i++) { const t = i / E.n, zz = lerp(a, b, t), h = top(G.roadX(zz), zz); y += h; up = Math.max(up, h); off += G.roadX(zz) - lerp(xa, xb, t); } y /= E.n + 1; off /= E.n + 1;
  const pitch = clamp(-Math.atan2(top(xa, a) - top(xb, b), LONG + 1) * .6, -.07, .07), yaw = Math.atan2(xa - xb, LONG + 1); e.q.setFromEuler(eul.set(pitch, yaw, 0)); const mid = (LONG + 1) / 2; v.set(0, 0, mid).applyQuaternion(e.q); e.p.set((xa + xb) / 2 + off - G.origin.x + v.x, Math.max(y, up - 3) + v.y + .1, (a + b) / 2 - G.origin.z + v.z);
}
// How far a bogie has to pull up its feet: the ground under its four corners. What stands there is not made yet (goal.js, veil).
function under(e, i) {
  const [bx, bz] = A.BOGIES[i]; let hi = -13; for (const f of [-1, 0, 1]) for (const s of [-1, 1]) { v.set(bx + s * 3.3, 0, bz + f * A.AXLE).applyQuaternion(e.q).add(e.p); hi = Math.max(hi, G.height(v.x + G.origin.x, v.z + G.origin.z) - v.y); }
  return clamp(hi, -12, 2.6);
}
function run() {
  const m = mine() && G.goal?.paver; if (G.host) { if (m && !big && !G.edge.dead) spawn('colossus', { pos: [0, -200, 0], state: { t0: G.save?.horned ? G.time - 60 : 0, core: G.save?.core || 0, bolt: G.save?.bolt || 0 } }); else if (big && (!m || G.edge.dead)) remove(big); } const e = big; mend(e ? G.edge.z : null); if (!e) return;
  pose(e); e.body.setNextKinematicTranslation(e.p); e.body.setNextKinematicRotation(e.q); set(e); hatch(e); e.dist += G.edge.speed * STEP;
  for (let i = 0; i < 4; i++) { if ((e.beat = (e.beat || 0) + 1) % 5 === 0 || !e.aim) (e.aim ||= [...e.lift])[i] = under(e, i); const was = e.lift[i], to = e.aim[i] ?? was; e.lift[i] = damp(was, to, to > was ? 2.2 : 1.1, STEP); const c = e.body.collider(LEGS0 + i); if (Math.abs((e.at ||= [])[i] - e.lift[i]) > .04 || e.at[i] === undefined) { e.at[i] = e.lift[i]; c.setTranslationWrtParent({ x: A.BOGIES[i][0], y: A.LEG.h / 2 + e.lift[i], z: A.BOGIES[i][1] }); } }
  const p = G.me; if (p && !p.seat && !p.dead && !p.deck && !p.rung && p.pos.distanceToSquared(e.p) < 12000) { local(e, p.pos, w); if (!inside(w, .6)) for (const [x, z, X, Z] of FOOT) { const dx = w.x - x, dz = w.z - z; if (Math.abs(dx) < X && Math.abs(dz) < Z && w.y < 13) { const s = X - Math.abs(dx) < Z - Math.abs(dz) ? V((X - Math.abs(dx)) * Math.sign(dx || 1), 0, 0) : V(0, 0, (Z - Math.abs(dz)) * Math.sign(dz || 1)); s.clampLength(0, .14).applyQuaternion(e.q).setY(0); p.pos.add(s); p.body.setNextKinematicTranslation(p.pos); } } }      // a wheel pushes people aside, it does not eat them
}
const local = (e, p, o) => o.copy(p).sub(e.p).applyQuaternion(q.copy(e.q).invert());
// Kinematic bodies fling what they overlap: a car that got under a wheel is shoved, not fired across the desert.
function calm() { const e = big; if (!G.host || !e) return; for (const c of G.ents.values()) { if (!c.body || c.mount || c.def.fixed || c.body.isSleeping() || c.p.distanceToSquared(e.p) > 9800) continue; local(e, c.p, w); let by = false; if (!inside(w, .6)) for (const [x, z, X, Z] of FOOT) if (Math.abs(w.x - x) < X + 2.6 && Math.abs(w.z - z) < Z + 3) by = true; const l = c.body.linvel(), n = Math.hypot(l.x, l.y, l.z), was = c.nearLeg; if (!by) { c.nearLeg = undefined; continue; } if (was !== undefined && n > was + 2.2 && n > 6) { const k = (was + 1) / n; c.body.setLinvel({ x: l.x * k, y: Math.min(l.y * k, 2), z: l.z * k }, true); c.nearLeg = was + 1; } else c.nearLeg = n; } }

/* ---------- riding: whoever stands on a deck is moved by exactly what the machine moved, turned with it, and never slides, clips or falls ---------- */
const yawOf = r => { eul.setFromQuaternion(r); return eul.y; };
function carry() {
  const p = G.me; if (!p) return; if (p.seat || p.dead) { p.deck = p.rung = null; return; } const L = p.rung; if (L) { if (L.e.gone) { p.rung = p.deck = null; return; } spotOn(L, p.pos); p.vel.set(0, 0, 0); p.yaw += turnOf(L.e); p.body.setNextKinematicTranslation(p.pos); return; }
  const e = p.deck; if (!e) return; if (e.gone || G.dev?.fly) { p.deck = null; return; } p.pos.sub(e.p0).applyQuaternion(q.copy(e.q0).invert()).applyQuaternion(e.q).add(e.p); p.yaw += turnOf(e); p.body.setNextKinematicTranslation(p.pos);
}
const turnOf = e => { const d = yawOf(e.q) - yawOf(e.q0); return Math.atan2(Math.sin(d), Math.cos(d)); };
/* ---------- ladders. p.rung = { e, i, y: feet above the machine's zero, k: 0..1 while stepping over the edge, out } ---------- */
const hold = (l, y, o) => o.set(l.x - l.n[0] * .52, y + FEET, l.z - l.n[1] * .52), land = (l, o) => o.set(l.to[0], l.y1 + FEET + .03, l.to[1]);
function spotOn(L, o) { const l = A.LADDERS[L.i]; hold(l, L.y, o); if (L.k > 0) { const k = smooth(0, 1, L.k); land(l, u); o.x = lerp(o.x, u.x, smooth(.25, 1, L.k)); o.z = lerp(o.z, u.z, smooth(.25, 1, L.k)); o.y = lerp(o.y, u.y, k) + Math.sin(k * PI) * .35; } return o.applyQuaternion(L.e.q).add(L.e.p); }
function reach(p) {                                                    // the ladder in front of you, or the one that goes down at your feet
  const e = big; if (!e || p.seat || p.dead || p.rung || p.pos.distanceToSquared(e.p) > 26000) return null; local(e, p.pos, w); const y = w.y - FEET; let best = null; A.LADDERS.forEach((l, i) => { hold(l, 0, u); const d = Math.hypot(u.x - w.x, u.z - w.z); if (d < 1.25 && y > l.y0 - 2.2 && y < l.y0 + 2.4) best = { i, up: true, y, l }; const t = Math.hypot(l.to[0] - w.x, l.to[1] - w.z); if (t < 2 && Math.abs(y - l.y1) < .7) best = { i, up: false, l }; }); return best;
}
const grab = (p, r) => { if (p.held && (get(p.held)?.def.mass || 0) > 12) return; p.vel.set(0, 0, 0); p.deck = null; p.rung = { e: big, i: r.i, y: r.up ? Math.max(r.l.y0, r.y) : r.l.y1 - .05, k: r.up ? 0 : 1, out: false, on: r.up ? 0 : -1 }; say('clank', p.pos, .5, .8); };
const climb = (p, i) => {                                                  // asked by player.js on every step, instead of walking
  if (p !== G.me) return false; const L = p.rung;
  if (!L) { if (i.f <= 0 || !big) return false; const r = reach(p); if (!r?.up) return false; v.set(r.l.n[0], 0, r.l.n[1]).applyQuaternion(big.q); if (Math.sin(p.yaw) * v.x + Math.cos(p.yaw) * v.z < .5) return false; local(big, p.pos, w); hold(r.l, 0, u); if (Math.hypot(u.x - w.x, u.z - w.z) > .8) return false; grab(p, r); return true; }
  const l = A.LADDERS[L.i], sp = i.run ? FAST : CLIMB;
  if (L.on === -1) { L.k -= STEP / .6; if (L.k <= 0) { L.k = 0; L.on = 0; } return true; }
  if (L.on === 1) { L.k += STEP / .6; if (L.k >= 1) { p.rung = null; p.deck = L.e; land(l, p.pos).applyQuaternion(L.e.q).add(L.e.p); p.vel.set(0, 0, 0); p.grounded = true; } return true; }
  const f = i.f; if (f) { L.y += f * sp * (get(p.held)?.def.burden ? .75 : 1) * STEP * (f < 0 ? 1.25 : 1); L.step = (L.step || 0) + sp * STEP; if (L.step > .95) { L.step = 0; L.s = !L.s; say(L.s ? 'clank' : 'strap', p.pos, L.s ? .16 : .3, L.s ? 1.5 + Math.random() * .2 : 1.2); } }
  if (L.y >= l.y1 - .02) { L.y = l.y1 - .02; L.on = 1; L.k = .001; say('clank', p.pos, .4, .7); return true; }
  let floor = l.y0; if (L.i === 0) { hold(l, 0, v).applyQuaternion(L.e.q).add(L.e.p); floor = Math.min(l.y0, G.height(v.x + G.origin.x, v.z + G.origin.z) - v.y + FEET); if (L.y < floor) floor = L.y = Math.max(L.y, floor); }
  if (f < 0 && L.y <= floor + .02) { L.y = floor; p.rung = null; p.deck = L.i ? L.e : null; hold(l, L.y + .06, p.pos); p.pos.x -= l.n[0] * .35; p.pos.z -= l.n[1] * .35; p.pos.applyQuaternion(L.e.q).add(L.e.p); p.vel.set(0, 0, 0); } return true;
};
part(ME, { climb }); (G.handy ||= []).push((p, L, held, list) => { if (!mine()) return; if (p.rung) { list.length = 0; list.push({ id: 'climb', key: 'KeyW', icon: 'turn', text: 'Up', run() {} }, { id: 'climbDown', key: 'KeyS', icon: 'turn', text: 'Down', run() {} }); return; } const r = reach(p); if (r && !list.some(a => a.key === 'KeyE')) list.push({ id: 'climb', key: 'KeyE', icon: 'turn', text: r.up ? 'Climb' : 'Climb down', run() { grab(p, r); } }); });
on('rebase', (dx, dz) => { puffs?.shift(dx, dz); sparks?.shift(dx, dz); scrap?.shift(dx, dz); });

/* ---------- the horn: by the clock, so everybody hears the same one. Six kilometres away it is a thing you are not sure about; next to it you feel it in your teeth ---------- */
const blast = { at: -99, n: null, warned: false, shake: 0 };
export const loudAt = d => d > HORN.from + 150 ? 0 : lerp(.2, 1, Math.pow(1 - clamp((d - 60) / HORN.from), 2.4)), toneAt = d => lerp(300, 7000, Math.pow(1 - clamp(d / 3400), 2.6));
function toot(d, seen) { const g = loudAt(d); if (!g) return; blast.at = G.time; blast.d = d; G.sfx.grand('colossus_horn', g, { tone: toneAt(d), wide: lerp(.031, .012, clamp(d / 3000)), pitch: 1 }); if (seen && d < 300) blast.shake = smooth(300, 40, d); G.sfx.log?.push(['HORN', Math.round(d)]); }
/* t0: the blast that opened the fog (0: nobody has come near yet), every: seconds to the next. The host decides, everybody works out the rest */
function blow(every) { const e = big; if (!e || !G.host) return; const s = e.state; if (every) s.every = every; s.t0 = G.time; (G.save ||= {}).horned = 1; touch(e); }
const since = () => big?.state.t0 ? Math.max(0, G.time - big.state.t0) : -1;
function front() { const t = since(); return t < 0 ? 0 : HORN.wide * (1 - (1 - clamp(t / HORN.push)) ** 2); }      // metres around the machine without fog. It never comes back
const back = () => { const t = since(); return t < 0 ? 0 : smooth(1, HORN.push, t); };                // 1: the fog stands only on the side people come from
function guard() {                                                      // has somebody come near enough? q - 80: the same metres the screen shows
  const e = big; if (!e || !G.host || e.state.t0 || G.time < e.quiet || (e.watch = (e.watch || 0) + 1) % 10) return; for (const p of G.players.values()) if (!p.dead) { const q = G.edge.z - p.pos.z - G.origin.z; if ((q > 0 ? q - 80 : -q) < HORN.first) return blow(); }
}
/* the first blast is a wave. It carries the fog away with it, and whatever lay around: that flies past to the left and the right of you, never into you, and is nothing but a picture */
const wave = { t0: 0, hit: 0, k: 0 }, fling = dir => { scrap ||= (() => { const s = A.makeScrap(); G.scene.add(s.mesh); return s; })(); scrap.blow(G.camera.position, dir, (x, z) => G.height(x + G.origin.x, z + G.origin.z)); };
function gust(dt) {
  const t = since(), p = G.me; if (!p) return; if (t < 0) { wave.t0 = 0; return; } const c = G.camera.position; if (wave.t0 !== big.state.t0) { wave.t0 = big.state.t0; wave.hit = t < 1 ? 0 : 1; }
  v.copy(c).sub(big.mesh.position).setY(0); const d = v.length(); v.divideScalar(d || 1);
  if (t < HORN.push && d < 1400) { const f = front(), r = Math.random; if (f > 30 && Math.abs(f - d) < 260) for (let i = 0; i < 5; i++) { const s = (r() - .5) * 170, x = big.mesh.position.x + v.x * f - v.z * s, z = big.mesh.position.z + v.z * f + v.x * s; if (Math.abs(s) < 6 && Math.abs(f - d) < 12) continue; puffs.puff(x, G.height(x + G.origin.x, z + G.origin.z) + 1 + r() * 6, z, v.x * 60, 3 + r() * 6, v.z * 60, 1.6 + r(), 4, 17, r() < .5 ? '#cdb48f' : '#e4dccd', .5); }
    if (!wave.hit && f > d - 130 && d < 900) { wave.hit = 1; wave.at = G.time + Math.max(0, d - f) / 150; fling(v); G.sfx.grand('nuke_dust', .5 * clamp(1.4 - d / 900), { wide: .02, pitch: 1.35 }); } }
  if (wave.at) { const s = G.time - wave.at; if (s > 2.6) wave.at = 0; else if (s > 0 && !G.view) { const k = (1 - s / 2.6) ** 2 * .011; G.camera.rotateX((Math.random() - .5) * k); G.camera.rotateY((Math.random() - .5) * k); G.camera.rotateZ((Math.random() - .5) * k * 1.6); } }
}
function hornClock() {
  guard(); { const s = big?.state; if (s?.t0) { const t = G.time - s.t0, n = Math.floor(t / s.every), id = s.t0 + n / 1000; if (t >= 0 && big.blown !== id) { big.blown = id; if (t - n * s.every < 4) toot(big.p.distanceTo(G.camera.position), true); } blast.n = Math.floor(G.time / HORN.every); if (big.p.distanceTo(G.camera.position) < 3000) return; } }
  const me = G.me; if (!me || G.edge.dead || G.limbo?.active) return; const left = G.edge.z - me.pos.z - G.origin.z, d = big ? big.p.distanceTo(G.camera.position) : Math.abs(left), n = Math.floor(G.time / HORN.every); if (left < -900) return;
  if (!blast.warned && left < HORN.from) { blast.warned = true; blast.n = n; if (G.time > 6) return toot(d, !!big); } if (left > HORN.from + 400) blast.warned = false; if (blast.n === null) blast.n = n; if (n !== blast.n) { blast.n = n; if (G.time - blast.at > 25 && Math.abs(left) > 1100) toot(d, !!big); }
}

/* ---------- what you see and hear of it once it is there ---------- */
/* four lights on moving arms. They swing slowly and heavily, never at once to where they want to look */
const SL = A.SEARCH.map((s, i) => ({ kind: s[3], from: s, i, to: V(), now: null, beam: null, spot: null, k: 0 })); let mist = null; const dark = new T.Color();
function searching(e, dt, d, nt, vis) {
  const t = G.time, on = d < 2600 ? smooth(.25, .7, nt) : 0; e.mesh.getWorldQuaternion(q).invert(); for (const L of SL) {
    if (!L.beam) { L.beam = A.makeSearch(); if (L.kind !== 'sky') { L.spot = A.makeSpot(); G.scene.add(L.spot.mesh); } } if (L.beam.parent !== e.mesh) { e.mesh.add(L.beam); L.now = null; } L.beam.position.set(L.from[0], L.from[1], L.from[2]); const s = L.i % 2 ? 1 : -1; let hunt = 0;
    if (L.kind === 'sky') L.to.set(Math.sin(t * .11) * 520, 170 + 70 * Math.sin(t * .07), Math.cos(t * .11) * 520); else L.to.set(s * 95 + Math.sin(t * .13 + L.i * 2.1) * 170, 0, -430 + Math.sin(t * .087 + L.i * 1.3) * 170);
    if (L.kind === 'you' && d < 760 && d > 70 && G.me && !G.me.dead && (t % 34) > 17) { hunt = 1; local(e, G.me.pos, L.to); L.to.x += Math.sin(t * .9) * 3; L.to.z += Math.sin(t * .7) * 5; }      // for some seconds it has seen you, then it loses you
    L.now ||= L.to.clone(); L.now.lerp(L.to, 1 - Math.exp(-dt * (hunt ? .9 : .6))); v.copy(L.now).sub(L.beam.position); const far = v.length(); v.divideScalar(far); L.beam.rotation.set(-Math.asin(clamp(v.y, -1, 1)), Math.atan2(v.x, v.z), 0, 'YXZ'); L.beam.material.uniforms.power.value = on * .62 * vis * lerp(.12, 1, smooth(25, 140, at(e, L.from, w).distanceTo(G.camera.position))); L.beam.visible = on > .01;
    at(e, L.from, w); u.copy(G.camera.position).sub(w); const cd = u.length(); u.divideScalar(cd).applyQuaternion(q); const glare = Math.pow(Math.max(0, u.dot(v)), 260); flares.add(w.x, w.y, w.z, '#ffeccb', on * vis * (.55 + 2.4 * glare), 7 + 34 * glare, 5 + 26 * glare);
    if (L.spot) { const show = on > .01 && d < 1100; L.spot.mesh.visible = show; if (show) { w.copy(L.now).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); u.copy(v).applyQuaternion(e.mesh.quaternion); const h = Math.hypot(u.x, u.z) || 1, r = .8 + far * .0386; L.spot.lay(w, u.x / h, u.z / h, r, r / clamp(-u.y, .3, 1), (x, z) => G.height(x + G.origin.x, z + G.origin.z)); L.spot.mesh.material.uniforms.power.value = on * vis * .36 * clamp(1.3 - far / 900, .3, 1) * smooth(G.fog.open + 30, G.fog.open - 90, far); } }
  }
  mist ||= A.makeMist(); if (mist.mesh.parent !== e.mesh) e.mesh.add(mist.mesh); mist.mesh.visible = d < 2600; if (mist.mesh.visible) mist.tick(t, dark.copy(G.scene.fog.color).multiplyScalar(.30), vis * smooth(35, 160, d));
}
const unlit = () => { for (const L of SL) if (L.spot) L.spot.mesh.visible = false; };
let puffT = 0; const at = (e, a, o) => o.set(a[0], a[1], a[2]).applyMatrix4(e.mesh.matrixWorld);
function burst(e, d, i = Math.floor(Math.random() * A.SPARKS.length)) {
  const s = A.SPARKS[i], r = Math.random; at(e, s, v); const n = Math.round(lerp(46, 16, clamp(d / 500))), fl = d < 90 ? G.height(v.x + G.origin.x, v.z + G.origin.z) + .05 : v.y - 26, dir = r() * TAU; e.weld = { i, t: .5 + r() * .9, n: 0, dir }; for (let j = 0; j < n; j++) { const a = dir + (r() - .5) * 1.5, sp = 2 + r() * 9; sparks.add(v.x, v.y, v.z, Math.cos(a) * sp, 1 + r() * 5, Math.sin(a) * sp, .8 + r() * 1.7, fl); } if (r() < .3) say('colossus_sparks', v.clone(), .5 + r() * .5, .85 + r() * .3);
}
function show(e, dt) {
  const c = G.camera.position, d = e.mesh.position.distanceTo(c), nt = night(), r = Math.random, storm = clamp((G.weather.dust || 0) + (G.weather.rain || 0) * .7 * (1 - G.fog.storm(c.z + G.origin.z)) + (G.weather.fog || 0)), seen = G.fog.through(e.mesh.position); A.veil.value = lerp(.88, 1, storm); const W0 = G.goal?.beat; A.colossusPose(e.mesh, { dist: e.dist, lift: e.lift, near: d < 420, t: G.time, ramp: e.tilt, work: W0?.work ?? 1, step: W0?.step ?? 0, since: W0?.since ?? 9 }); e.mesh.updateMatrixWorld(true); const vis = (1 - storm * .7) * seen, t = G.time; searching(e, dt, d, nt, vis);
  for (const [x, y, z, k, s] of A.LAMPS) { if (k === 'r' && (e.state.crane && x === 20 || e.state.crane2 && x < -21 && x > -22)) continue; v.set(x, y, z).applyMatrix4(e.mesh.matrixWorld); const b = k === 'r' ? Math.pow(Math.max(0, Math.sin(t * 1.7 + (y > 70 ? 0 : 1.3))), 3) * 1.1 + .08 : k === 'a' ? 1 : .75 + .25 * hash(Math.floor(t * 9), Math.round(x * 7 + y)); flares.add(v.x, v.y, v.z, k === 'r' ? '#ff3a22' : k === 'a' ? '#ffa030' : '#ffe6b8', b * lerp(.5, 1.15, nt) * vis, s * lerp(1.6, 3.2, nt), lerp(2.5, 5, nt) * (k === 'r' ? 1.2 : 1)); }
  A.BEAMS.forEach(([x, y, z, yaw, pit], i) => { const b = beams[i]; if (b.parent !== e.mesh) e.mesh.add(b); b.position.set(x, y, z); b.rotation.set(-pit + Math.sin(t * .23 + i * 2) * .10, PI + yaw + Math.sin(t * .17 + i) * (i ? .5 : .16), 0, 'YXZ'); b.material.uniforms.power.value = (.05 + .34 * nt) * (.6 + storm); });
  if ((puffT -= dt) < 0 && d < 2000) { puffT = d < 500 ? .09 : .16; const wx = G.weather.wind?.x || 0, wz = G.weather.wind?.z || 0; for (const s of A.EXHAUST) { at(e, s, v); puffs.puff(v.x, v.y, v.z, wx * .5 + r() - .5, 6 + r() * 2, wz * .5 + r() - .5, 10, 2, 19, '#3b322c', .42); }
    if (d < 420) { const [x, z] = A.BOGIES[Math.floor(r() * 4)], i = A.BOGIES.findIndex(b => b[0] === x && b[1] === z); if (e.lift[i] < 5) { v.set(x + (r() - .5) * 9, .4 + e.lift[i], z - A.AXLE - 3 + r() * 15).applyMatrix4(e.mesh.matrixWorld); puffs.puff(v.x, v.y, v.z, (r() - .5) * 3, .8 + r(), (r() - .5) * 3, 3.6, 1.2, 6, '#c9a273', .36); } if (r() < .12) { v.set((r() < .5 ? -1 : 1) * 24.8, 5 + r() * 6, -55 + r() * 50).applyMatrix4(e.mesh.matrixWorld); for (let j = 0; j < 6; j++) puffs.puff(v.x, v.y, v.z, (r() - .5) * 2, -3 - r() * 2, (r() - .5) * 2, 1.7, .3, 2.6, '#efe9df', .45); if (G.time > (e.hiss || 0)) { e.hiss = G.time + 14 + r() * 18; say('steamPuff', v.clone(), .7, .6); } } } }
  if (t - blast.at < 6 && t - blast.at > 0 && d < 1200 && r() < .7) { at(e, A.HORNS, v); w.set((r() - .5) * 2, .6 + r(), -9).applyQuaternion(e.mesh.quaternion); puffs.puff(v.x + (r() - .5) * 4, v.y, v.z, w.x, w.y, w.z, 2.8, .7, 7, '#f1ece2', .5); }
  if (d < 700) { if ((e.spark -= dt) < 0) { e.spark = lerp(1.1, 3.4, clamp(d / 600)) * (.4 + r() * 1.3); burst(e, d); } if ((e.moan -= dt) < 0) { e.moan = GAP[0] + r() * (GAP[1] - GAP[0]); e.odd = r() < .3 && !e.odd; v.set((r() - .5) * 32, 20 + r() * 42, -55 + r() * 50).applyMatrix4(e.mesh.matrixWorld); say(e.odd ? 'colossus_settle' : 'colossus_creak', v.clone(), lerp(1, .5, clamp(d / 650)) * (.75 + r() * .25), .86 + r() * .2); } }
  const W = e.weld; if (W && (W.t -= dt) > 0) { at(e, A.SPARKS[W.i], v); const f = r() < .72 ? .5 + r() * .7 : .05; flares.add(v.x, v.y, v.z, '#bfe0ff', f * vis, 6, 5); flares.add(v.x, v.y, v.z, '#ff9a4a', f * .5 * vis, 15, 9); if (d < 350) for (let j = 0; j < 2; j++) { const a = W.dir + (r() - .5) * 1.3, sp = 2 + r() * 7; sparks.add(v.x, v.y, v.z, Math.cos(a) * sp, r() * 5, Math.sin(a) * sp, .6 + r() * 1.3, v.y - 12); } }
  if (d < 1500) { engine ||= G.sfx.loop('colossus_engine', () => big ? w.set(0, 30, -30).applyQuaternion(big.mesh.quaternion).add(big.mesh.position) : null); engine.set({ vol: .35 * clamp(1 - d / 1500) ** .6, pitch: .82 + G.edge.speed * .02 }); } else if (engine) { engine.stop(); engine = null; }
}
system({ name: 'colossusMove', order: 5.1, frame(dt, a) { if (!mine()) return; const e = big; U.uInn.value = 0; if (!e) return; const p = G.me, k = p && (p.deck === e || p.rung?.e === e || p.seat && get(p.seat.to)?.state.dock) ? 1 : a; e.mesh.position.lerpVectors(e.p0, e.p, k); e.mesh.quaternion.slerpQuaternions(e.q0, e.q, k); U.uShip.value.compose(e.mesh.position, e.mesh.quaternion, v.set(1, 1, 1)).invert(); U.uInn.value = 1; } });
system({ name: 'colossus', order: 61, init() { puffs = makePuffs(1200); flares = makeFlares(130); sparks = A.makeSparks(800); G.scene.add(puffs.mesh, flares.mesh, sparks.mesh); beams = A.BEAMS.map((b, i) => makeBeam(i ? 90 : 60, .5, i ? 9 : 11, '#ffdfae')); },
  fixed() { run(); if (mine()) { carry(); hornClock(); } }, after() { calm(); },
  frame(dt) {
    if (!puffs) return; if (shown !== mine()) { shown = mine(); for (const o of [puffs, flares, sparks]) o.mesh.visible = shown; if (scrap && !shown) scrap.mesh.visible = false; blast.shake = 0; unlit(); } if (!shown) return; const px = G.renderer.domElement.height * G.camera.projectionMatrix.elements[5] / 2; puffs.mat.uniforms.px.value = flares.mat.uniforms.px.value = px; puffs.mat.uniforms.lit.value = lerp(1.05, .12, night()); if (big) { show(big, dt); gust(dt); } else unlit(); puffs.tick(dt, G.weather.wind?.x || 0, G.weather.wind?.z || 0); flares.flush(); sparks.tick(dt); scrap?.tick(dt, G.camera.position);
    if (G.me?.deck === big && !G.view && big) { const t = G.time, k = G.fog.storm(G.camera.position.z + G.origin.z); G.camera.rotateZ((Math.sin(t * .52) * .0085 + Math.sin(t * .83 + 1) * .004) * k); G.camera.rotateX(Math.sin(t * .41 + 2) * .005 * k); }      // up there it rolls a little, like a ship
    if (blast.shake > .01) { const t = G.time - blast.at, k = blast.shake * smooth(0, .3, t) * smooth(5.4, 4, t) * .0035; if (t > 5.5) blast.shake = 0; else if (!G.view) { G.camera.rotateX((Math.random() - .5) * k); G.camera.rotateY((Math.random() - .5) * k); } } } });
