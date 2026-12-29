// Things find a place. G puts what you hold where you look, neatly instead of letting it fall: dice hang from the roof in front of the windscreen and swing, a duck stands on the dashboard or the bonnet, a painting
// hangs on a wall, tins are tied to the bumper, a cushion lies on a seat, a plank goes under a wheel that spins. A click takes it off again, a hard crash shakes it off.
//   mounted on a car, its parts or a motorbike: slot 'keep:<id>', state.kp 'hang' | 'stand' | 'wall' | 'tie'      in the world: state.hung (on a wall, the body is fixed), state.laid (a plank under a wheel)
//   G.keepsakes = { spot(p, e, L), kin: what rides along, stuck: what is fixed }      G.grit(x, z) for vehicles.js and motorbike.js: a plank lies there
// Also here: hairdryer and fan blow, the snow in the snow globe, the parasol (player.js: walk).
import * as T from 'three';
import { G, STEP, LAYER, layers, system, on, emit, get, is, mount, unmount, place, touch, act } from '../core.js';
import { drop, kept } from '../player.js';
import { clamp, damp, lerp, hash, PI, TAU } from '../lib.js';
import * as W from '../carwreck.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), a = V(), b = V(), UP = V(0, 1, 0), Z = V(0, 0, 1), q = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch);
const HANG = new Set(['fuzzydice', 'boot', 'maraca', 'emptytin']), TIE = new Set(['emptytin', 'boot']), FLAT = { painting: 'z', photo: 'z', stationclock: 'x', roundsign: 'x', skydish: 'x', potlid: 'x', silverplatter: 'x', dartdisc: 'x', gong: 'x', lifering: 'x', bikewheel: 'x', tabletop: 'x' }, LAY = new Set(['plank', 'scrapplate']), LIGHT = 6.6, BIG = .62;
const rootOf = e => { let o = e; while (o?.mount) o = get(o.mount.to); return o; }, boxOf = e => G.hands.boxOf(e), rides = r => !!(r && (r.def.parts || r.def.ride)), fine = n => +n.toFixed(4);

/* ---------- where: { to, pos, rot, how, text } ---------- */
const mirrorAt = c => {                                                 // under the mirror inside
  if (c.mirrorIn === undefined) { c.mirrorIn = null; c.mesh.updateWorldMatrix(true, true); c.mesh.traverse(o => { if (o.name !== 'mirrorGlass') return; let k = o; while (k && k.userData.ent === undefined) k = k.parent; if (k?.userData.ent === c.id) c.mirrorIn = c.mesh.worldToLocal(o.getWorldPosition(V())).toArray(); }); }
  if (c.mirrorIn) return v.set(c.mirrorIn[0], c.mirrorIn[1] - .025, c.mirrorIn[2] + .035); return null;
};
const facing = (n, eye, at) => { w.subVectors(eye, at).addScaledVector(n, -w.dot(n)); if (w.lengthSq() < 1e-4) w.copy(Z); w.normalize(); return q.setFromRotationMatrix(m4.makeBasis(a.crossVectors(n, w), n, w)); };      // upright on n, its face to whoever puts it there
const inTo = (to, p, r) => { to.mesh.updateWorldMatrix(true, false); const l = to.mesh.worldToLocal(p.clone()), k = to.mesh.getWorldQuaternion(new T.Quaternion()).invert().multiply(r); return { pos: l.toArray().map(fine), rot: k.toArray().map(fine) }; };
function spot(p, e, L) {
  const d = e.def; if (!d.mine || d.gun || is(e, 'nograb')) return null; const B = boxOf(e), size = B.getSize(b), long = Math.max(size.x, size.y, size.z), r = L?.e && rootOf(L.e), top = B.max.y, low = B.min.y;
  if (HANG.has(e.kind)) for (const c of near(p)) {                       // from the roof in front of the windscreen, or from the handlebars
    const l = c.def.ride ? v.set(0, 1.0, .53) : mirrorAt(c); if (!l) continue; const at = c.mesh.localToWorld(l.clone()), t = a.copy(at).sub(p.eye), far = t.length(); if (far > 1.75 || t.dot(p.dir) < 0 || Math.sqrt(Math.max(0, t.lengthSq() - t.dot(p.dir) ** 2)) > (c.def.ride ? .22 : .3) || full(c, 'hang')) continue;
    return { to: c.id, pos: [l.x, l.y - top, l.z].map(fine), rot: [0, 0, 0, 1], how: 'hang', text: 'Hang up' };
  }
  if (LAY.has(e.kind) && r?.rt?.wheels) { const s = L.e.mount?.slot; if (s && r.rt.wheels[s] && r.rt.vs < 2) return { wheel: r.id, slot: s, how: 'lay', text: 'Lay under the wheel' }; }
  if (!L?.p || !L.n || L.d > 2.7) return null; const n = V().copy(L.n), up = rides(r) ? w.copy(UP).applyQuaternion(r.mesh.quaternion).dot(n) : n.y, pane = L.mesh?.material?.transparent;
  if (rides(r)) {
    if (pane || d.mass > (FLAT[e.kind] ? 9.5 : LIGHT) || L.e.def.round || L.e.def.engine && r.def.parts) return null; const to = r.def.ride ? r : L.e; if (TIE.has(e.kind) && atTail(r, L)) { const k = inTo(to, L.p, q.identity()); return { to: to.id, pos: k.pos, rot: [0, 0, 0, 1], how: 'tie', text: 'Tie on' }; }
    if (up > .5 && long < BIG && !d.melee) { if (up < .85) n.lerp(a.copy(UP).applyQuaternion(r.mesh.quaternion), .75).normalize(); facing(n, p.eye, L.p); return { to: to.id, ...inTo(to, v.copy(L.p).addScaledVector(n, -low), q), how: 'stand', text: 'Put it here' }; }
    if (FLAT[e.kind] && Math.abs(up) < .5) return { to: to.id, ...flat(e, L, B), how: 'wall', text: 'Hang up' }; return null;
  }
  const still = !L.e || !L.e.body || L.e.body.isFixed(); if (FLAT[e.kind] && Math.abs(up) < .3 && still && !pane) { const k = flat(e, L, B, true); return { pos: k.pos, rot: k.rot, n: n.toArray().map(fine), how: 'wall', text: 'Hang up' }; }
  if (up > .8 && !d.melee && !d.glide && !is(L.e, 'mob') && !L.e?.def.goods) { facing(UP, p.eye, L.p); return { pos: v.copy(L.p).addScaledVector(UP, -low + .004).toArray().map(fine), rot: q.toArray().map(fine), how: 'down' }; } return null;
}
// its back to the wall: x or z of the thing along the normal, its own y upwards
function flat(e, L, B, world) { const n = w.copy(L.n).normalize(), u = a.copy(UP).addScaledVector(n, -n.y).normalize(), s = b.crossVectors(u, n), x = FLAT[e.kind] === 'x'; q2.setFromRotationMatrix(x ? m4.makeBasis(n.clone(), u.clone(), s.clone().negate()) : m4.makeBasis(s.clone(), u.clone(), n.clone())); const at = v.copy(L.p).addScaledVector(L.n, -(x ? B.min.x : B.min.z) + .004); return world ? { pos: at.toArray().map(fine), rot: q2.toArray().map(fine) } : inTo(L.e, at, q2); }
const atTail = (r, L) => { const S = G.cars[r.state?.body]?.slots.bumperB; if (!S) return false; const l = r.mesh.worldToLocal(a.copy(L.p)); return l.z < S.at[2] + .3 && Math.abs(l.y - S.at[1]) < .3; };
const near = p => { const l = []; for (const e of G.vehicles?.cars || []) if (!e.mount && e.p.distanceToSquared(p.eye) < 30) l.push(e); for (const e of G.rides || []) if (e.p.distanceToSquared(p.eye) < 9) l.push(e); return l; };
const full = (c, how) => { let n = 0; for (const e of kin) if (e.mount?.to === c.id && e.state.kp === how) n++; return n > 1; };

/* ---------- the key ---------- */
let seen = { t: 0 };
(G.handy ||= []).push((p, L, held, list) => {
  if (!held || p.dead || list.some(k => k.key === 'KeyG')) return; if (G.time - seen.t > .1 || seen.e !== held) seen = { t: G.time, e: held, s: spot(p, held, L) }; const s = seen.s; if (!s) return;
  list.push({ key: 'KeyG', icon: s.text ? 'hand' : null, text: s.text, id: 'keep', e: held, run() { const k = { ...s }; delete k.text; if (!k.to && k.pos) k.pos = [fine(k.pos[0] + G.origin.x), k.pos[1], fine(k.pos[2] + G.origin.z)]; act(G.pockets.bag(p), 'keep', k); } });
});
const nums = (l, n) => Array.isArray(l) && l.length === n && l.every(Number.isFinite);
function keep(p, k) {
  const e = get(p.held); if (!e || !k || typeof k !== 'object') return; const to = k.to === undefined ? null : get(k.to);
  if (k.how === 'lay') { const c = get(k.wheel); if (!LAY.has(e.kind) || !c?.rt?.wheels?.[k.slot] || c.p.distanceTo(p.eye) > 6) return; const C = G.cars[c.state.body], S = C.slots[k.slot], f = v.copy(Z).applyQuaternion(c.q).setY(0).normalize(), at = w.set(...S.at).applyQuaternion(c.q).add(c.p), ang = Math.atan2(f.x, f.z) + PI / 2; at.y = G.height(at.x + G.origin.x, at.z + G.origin.z) + .02; drop(p); place(e, at.clone(), q.setFromAxisAngle(UP, ang).clone()); e.state.laid = 1; settle(e); touch(e); snd('wood', at, .8, .8); return; }
  if (!nums(k.pos, 3) || !nums(k.rot, 4)) return; q.set(...k.rot).normalize();
  if (to) { const r = rootOf(to); if (!rides(r) || r.p.distanceTo(p.eye) > 7 || !['hang', 'stand', 'wall', 'tie'].includes(k.how) || e.def.mass > (FLAT[e.kind] ? 9.5 : LIGHT)) return; drop(p); mount(e, to, 'keep:' + e.id, k.pos, q.toArray().map(fine)); e.state.kp = k.how; touch(e); snd(e.kind === 'photo' ? 'paper' : k.how === 'stand' ? 'grab' : 'rope_tie', p.eye, .6, 1.2); return; }
  v.set(k.pos[0] - G.origin.x, k.pos[1], k.pos[2] - G.origin.z); if (v.distanceTo(p.eye) > 4) return; const at = v.clone(), r = q.clone(); if (k.how === 'wall' && FLAT[e.kind] && nums(k.n, 3)) { drop(p); place(e, at, r); e.state.hung = k.n; settle(e); touch(e); e.kind === 'photo' ? snd('paper', at, .8, 1.2) : snd('wood', at, .5, 1.3); return; }
  if (!room(e, at, r)) { drop(p); return; } drop(p); place(e, at, r); if (e.body) { e.body.setLinvel(p.rung?.e.body?.linvel() || { x: 0, y: 0, z: 0 }, true); e.body.setAngvel({ x: 0, y: 0, z: 0 }, true); } snd('grab', at, .5, .9);
}
function room(e, at, r) { const B = boxOf(e), s = B.getSize(V()), c = B.getCenter(V()).applyQuaternion(r).add(at); c.y += .02; return !G.phys.intersectionWithShape(c, r, new G.R.Cuboid(Math.max(.01, s.x / 2 - .015), Math.max(.01, s.y / 2 - .025), Math.max(.01, s.z / 2 - .015)), undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB), undefined, e.body); }
on('ready', () => { if (G.bagActs) G.bagActs.keep = keep; });

/* ---------- what hangs on a wall or lies under a wheel does not move until somebody takes it or the wall goes ---------- */
const stuck = new Set(), settle = e => { if (!e.body || !G.host) return; e.body.setBodyType(G.R.RigidBodyType.Fixed, false); stuck.add(e); e.since = G.time; }, off = e => { if (!stuck.delete(e) && !e.state.hung && !e.state.laid) return; delete e.state.hung; delete e.state.laid; if (e.body && !e.def.fixed) { e.body.setBodyType(G.R.RigidBodyType.Dynamic, true); e.body.wakeUp(); } touch(e); };
on('spawn', e => { if (e.state.hung || e.state.laid) settle(e); if (e.mount) join(e); }); on('remove', e => { stuck.delete(e); kin.delete(e); });
on('grab', (p, e) => { if (G.host) off(e); }); on('tug', e => { if (stuck.has(e)) off(e); }); on('hit', e => { if (G.host && stuck.has(e) && e.state.hung) off(e); });
let beat = 0; system({ name: 'keepsakes.still', order: 9.3, fixed() {
  if (!G.host) return; blowing(); if (++beat % 45 || !stuck.size) return; for (const e of [...stuck]) { if (e.gone || e.mount) { stuck.delete(e); continue; } if (!e.state.hung || G.time - e.since < 4) continue; let seenBy = false; for (const p of G.players.values()) if (p.pos.distanceToSquared(e.p) < 1600) seenBy = true; if (!seenBy) continue; const [x, y, z] = e.state.hung, h = G.phys.castRay(new G.R.Ray({ x: e.p.x + x * .15, y: e.p.y + y * .15, z: e.p.z + z * .15 }, { x: -x, y: -y, z: -z }), .5, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), undefined, e.body); if (h) e.bare = 0; else if ((e.bare = (e.bare || 0) + 1) > 1) off(e); }
} });
G.grit = (x, z) => { if (!stuck.size) return false; for (const e of stuck) if (e.state.laid) { v.set(x - G.origin.x - e.p.x, 0, z - G.origin.z - e.p.z).applyQuaternion(q.copy(e.q).invert()); if (Math.abs(v.x) < .75 && Math.abs(v.z) < .34) return true; } return false; };

/* ---------- what rides along: it swings, wobbles, rattles and falls off ---------- */
const gl = V(), kin = new Set(), join = e => { if (kept(e)) { kin.add(e); e.sw = null; } }; on('mount', join); on('unmount', (e, to, slot) => { if (!kin.delete(e)) return; e.mesh.scale.setScalar(1); e.loop?.stop(); e.loop = null; if (G.host) { delete e.state.kp; touch(e); } });
on('crash', (c, dv) => { if (!G.host || !(dv > 9)) return; for (const e of [...kin]) if (rootOf(e) === c && Math.random() < (dv - 8) / 9) { const l = (c.r?.was || c.body.linvel()); unmount(e, [l.x + (Math.random() - .5) * 4, 2 + Math.random() * 2, l.z + (Math.random() - .5) * 4]); } });
on('sit', (p, e, i) => { if (!G.host) return; const s = e?.def.seats?.(e)?.[i]; if (!s) return; const at = v.set(...s.at).applyQuaternion(e.q).add(e.p); at.y -= .55; for (const o of G.ents.values()) if (o.kind === 'rudecushion' && !o.holder && (o.mount ? o.mesh.getWorldPosition(w) : w.copy(o.p)).distanceToSquared(at) < .45) { o.state.n = (o.state.n || 0) + 1; touch(o); snd('parp', at, 1); emit('noise', at.clone(), .4, p); break; } });
const NOISY = { duck: ['squeak', .5], maraca: ['maraca', .5], alarmclock: ['bell', .25], snowglobe: ['tinkle', .3], dialphone: ['bell', .3] };
system({ name: 'keepsakes', order: 61.5, frame(dt) {
  if (!G.me || !kin.size) return; const cam = G.camera.position, seenCars = new Map(); dt = Math.min(dt, .05); for (const e of kin) {
    const c = rootOf(e); if (!c || c === e || !e.mount) continue; if (c.mesh.position.distanceToSquared(cam) > 2500) { if (e.loop) { e.loop.stop(); e.loop = null; } continue; }
    let M = seenCars.get(c); if (!M) { M = c.felt ||= { v: V(), a: V(), p: null, g: V() }; const x = w.copy(c.mesh.position); x.x += G.origin.x; x.z += G.origin.z; if (M.p && dt > 1e-4) { a.copy(x).sub(M.p).divideScalar(dt); if (a.lengthSq() > 1e4) a.copy(M.v); const k = 1 - Math.exp(-14 * dt); b.copy(M.v); M.v.lerp(a, k); b.subVectors(M.v, b).divideScalar(dt); M.a.lerp(b, 1 - Math.exp(-10 * dt)).clampLength(0, 26); } M.p = (M.p || V()).copy(x); M.g.set(0, -9.8, 0).sub(M.a); M.sp = M.v.length(); seenCars.set(c, M); }
    const how = e.state.kp, S = e.sw ||= { x: 0, z: 0, vx: 0, vz: 0, B: boxOf(e), t: 0 }, g = gl.copy(M.g).applyQuaternion(e.mesh.parent.getWorldQuaternion(q).invert()), [px, py, pz] = e.mount.pos, m = e.mesh, hangs = how === 'hang' || how === 'tie'; if (how === 'wall') continue;
    if (hangs) { m.scale.setScalar(e.kind === 'fuzzydice' ? .8 : 1); const len = Math.max(.12, (S.B.max.y - S.B.min.y) * .75) + (how === 'tie' ? .3 : 0), n = Math.ceil(dt / .012), h = dt / n; for (let i = 0; i < n; i++) { S.vx += ((g.x - Math.abs(g.y) * S.x) / len - S.vx * 1.1) * h; S.vz += ((g.z - Math.abs(g.y) * S.z) / len - S.vz * 1.1) * h; S.x = clamp(S.x + S.vx * h, -1, 1); S.z = clamp(S.z + S.vz * h, -1.2, .8); if (Math.abs(S.x) === 1) S.vx *= -.3; if (S.z === .8 || S.z === -1.2) S.vz *= -.3; }
      q.setFromUnitVectors(v.set(0, -1, 0), a.set(S.x, -1, S.z).normalize()); q2.setFromAxisAngle(UP, Math.sin(G.time * .7 + e.id) * .25); m.quaternion.copy(q).multiply(q2); const drop1 = how === 'tie' ? .34 : 0; v.set(px, py + (how === 'tie' ? 0 : S.B.max.y), pz); m.position.copy(v).add(a.set(0, -S.B.max.y - drop1, 0).applyQuaternion(q)); if (how === 'tie') string(e, v, S, drop1);
    } else { const n = Math.ceil(dt / .012), h = dt / n; for (let i = 0; i < n; i++) { S.vx += (g.x * 4 - S.x * 190 - S.vx * 9) * h; S.vz += (g.z * 4 - S.z * 190 - S.vz * 9) * h; S.x += S.vx * h; S.z += S.vz * h; } a.set(clamp(S.z, -.3, .3), 0, clamp(-S.x, -.3, .3)); const l = a.length(); q.set(...e.mount.rot); if (l > .002) q2.setFromAxisAngle(a.divideScalar(l), l); else q2.identity(); v.set(0, S.B.min.y, 0).applyQuaternion(q); m.position.set(px, py, pz).add(v); m.quaternion.copy(q2).multiply(q); m.position.sub(v.set(0, S.B.min.y, 0).applyQuaternion(m.quaternion)); }
    const N = NOISY[e.kind], shake = Math.hypot(M.a.x, M.a.y, M.a.z); if (e.flakes) e.flakes.k = Math.max(e.flakes.k, clamp((shake - 5) / 10)); if (N && shake > 13 && G.time > (S.t || 0)) { S.t = G.time + 1.1 + Math.random(); snd(N[0], m.getWorldPosition(V()), N[1] * clamp(shake / 22), .95 + Math.random() * .1); }
    if (how === 'tie') { const on1 = M.sp > 2.2; if (on1 && !e.loop) e.loop = G.sfx.loop('drag_metal', () => e.mesh.getWorldPosition(V())); if (e.loop) { e.loop.set({ vol: on1 ? clamp(M.sp / 18, .12, .5) : 0, pitch: 1.7 }); if (!on1) { e.loop.stop(); e.loop = null; } } if (on1 && e.kind === 'emptytin' && G.time > S.t) { S.t = G.time + .12 + Math.random() * .35; S.vx += (Math.random() - .5) * 7; S.vz += (Math.random() - .5) * 5; snd('clank', m.getWorldPosition(V()), .12 + Math.random() * .15, 1.7 + Math.random() * .5); if (G.host) emit('noise', c.p, .35, null); } }
  }
} });
// the bit of string a tied thing hangs on
const cord = new T.CylinderGeometry(.004, .004, 1, 5).translate(0, .5, 0), hemp = new T.MeshStandardMaterial({ color: '#b9a57c', roughness: .95 });
function string(e, top, S, l) { if (!e.cord) { e.cord = new T.Mesh(cord, hemp); e.cord.userData.ghost = true; e.mesh.add(e.cord); } e.cord.position.set(0, S.B.max.y - .01, 0); e.cord.scale.set(1, l + .01, 1); e.cord.visible = true; }
on('unmount', e => { if (e.cord) e.cord.visible = false; });

/* ---------- the snow globe ---------- */
on('spawn', e => { if (e.kind === 'snowglobe') globes.add(e); }); on('remove', e => globes.delete(e)); const globes = new Set(), snow = new T.PointsMaterial({ color: '#ffffff', size: .0055, sizeAttenuation: true });
function flakes(e) { const n = 46, g = new T.BufferGeometry(), P = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const r = .05 * Math.sqrt(hash(i, 1)), t = i * 2.4; P[i * 3] = Math.cos(t) * r; P[i * 3 + 1] = -.024; P[i * 3 + 2] = Math.sin(t) * r; } g.setAttribute('position', new T.BufferAttribute(P, 3)); const m = new T.Points(g, snow); m.userData.ghost = true; m.raycast = () => {}; m.position.y = .015; e.mesh.add(m); return { m, P, k: 0, n: e.state.n || 0 }; }
system({ name: 'snowglobes', order: 61.6, frame(dt) { for (const e of globes) { const far = e.mesh.getWorldPosition(v).distanceToSquared(G.camera.position); if (far > 60) continue; const F = e.flakes ||= flakes(e); if ((e.state.n || 0) !== F.n) { F.n = e.state.n; F.k = 1; } if (F.k <= .002) continue; F.k *= Math.exp(-dt * .28); const { P } = F; for (let i = 0; i < P.length; i += 3) { const t = G.time * (1 + hash(i, 3)) * 1.7 + i, k = F.k; P[i] += (Math.sin(t) * .09 * k) * dt; P[i + 2] += (Math.cos(t * 1.13) * .09 * k) * dt; P[i + 1] += (Math.sin(t * .7 + i) * .16 * k * k - .012) * dt; const r = Math.hypot(P[i], P[i + 1], P[i + 2]); if (r > .054) { const s = .054 / r; P[i] *= s; P[i + 1] *= s; P[i + 2] *= s; } if (P[i + 1] < -.03) P[i + 1] = -.03; } F.m.geometry.attributes.position.needsUpdate = true; } } });

/* ---------- hairdryer and fan: air ---------- */
const AIR = { hairdryer: [0, .05, -.11, 0, 0, -1, 2.4, 8], fan: [0, .05, .08, 0, 0, 1, 3, 6] }, blowers = new Set(); on('spawn', e => { if (AIR[e.kind]) blowers.add(e); }); on('remove', e => { e.hum?.stop(); blowers.delete(e); });
const nozzle = (e, A, from, dir) => { const m = e.mesh; m.updateWorldMatrix(true, false); from.set(A[0], A[1], A[2]).applyMatrix4(m.matrixWorld); dir.set(A[3], A[4], A[5]).transformDirection(m.matrixWorld); }, from = V(), dir = V();
function blowing() {
  if (beat % 2) return; for (const e of blowers) { if (!e.state.on) continue; const A = AIR[e.kind], reach = A[6]; nozzle(e, A, from, dir); for (const o of G.ents.values()) { if (o === e || !o.body || o.mount || o.holder || o.def.fixed || o.def.mass > 3 || o.p.distanceToSquared(from) > reach * reach || !o.body.isDynamic()) continue; v.subVectors(o.p, from); const l = v.length() || 1; if (v.dot(dir) / l < .8) continue; const k = A[7] * (1 - l / reach) * STEP * 2 * Math.min(1, .25 + o.def.mass); o.body.applyImpulse({ x: dir.x * k, y: dir.y * k + k * .25, z: dir.z * k }, true); }
    if (e.kind === 'hairdryer') for (const c of G.vehicles?.cars || []) { const s = c.state.screen; if (!s || !(s.d > .01) || c.p.distanceToSquared(from) > 16) continue; const C = G.cars[c.state.body]; v.set(0, (C.belt + C.H) / 2, C.cabin[1] - .2).applyQuaternion(c.q).add(c.p).sub(from); const l = v.length(); if (l < 1.7 && v.dot(dir) / l > .5) { s.d = Math.max(0, s.d - STEP * 2 * .12); if (beat % 20 === 0) touch(c); } } }
}
system({ name: 'air', order: 61.7, frame() { for (const e of blowers) { const on1 = e.state.on && e.mesh.getWorldPosition(v).distanceToSquared(G.camera.position) < 400; if (on1 && !e.hum) e.hum = G.sfx.loop('motor', () => e.mesh.getWorldPosition(V())); if (e.hum) { if (on1) e.hum.set({ vol: e.kind === 'fan' ? .1 : .22, pitch: e.kind === 'fan' ? .9 : 2.1 }); else { e.hum.stop(); e.hum = null; } } } } });
G.keepsakes = { spot, kin, stuck, rootOf };
G.hurl = p => drop(p, 14);
