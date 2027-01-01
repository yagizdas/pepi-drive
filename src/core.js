// The spine: physics world, entities, systems, the fixed-step loop and the floating origin. Modules hang everything on G.
import * as T from 'three';
import { present, sizeFor, GRIT } from './look.js';
import R from '@dimforge/rapier3d-compat';
import './quick.js';
import { clamp } from './lib.js';

export const STEP = 1 / 60, REBASE = 1024;
export const LAYER = { GROUND: 1, CAR: 2, ITEM: 4, PLAYER: 8, MOB: 16, SENSOR: 32, PART: 64, WALK: 128, FURN: 256 };      // FURN: furniture is ground too, but doors have to tell it from the walls they hang in. WALK: people walk against it, although it feels nothing of them. A car is like that: whoever leans on it does not push it
export const layers = (is, hits) => ((is << 16) | hits) >>> 0;
const HITS = { [LAYER.GROUND]: 0xffff, [LAYER.CAR]: LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PLAYER | LAYER.MOB, [LAYER.ITEM]: LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB, [LAYER.PLAYER]: LAYER.GROUND | LAYER.CAR, [LAYER.MOB]: LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB };

export const G = {
  T, R, scene: new T.Scene(), camera: new T.PerspectiveCamera(75, 1, .05, 2400), renderer: null, phys: null,
  defs: {}, ents: new Map(), players: new Map(), me: null, systems: [],
  host: true, time: 0, seed: 1, origin: { x: 0, z: 0, turn: 0 }, paused: false,
  // filled in by modules; these fallbacks keep every module testable alone
  height: () => 0, roadX: () => 0, sfx: { play() {}, loop: () => ({ set() {}, stop() {} }) }, hud: { hint() {}, flash() {} }, weather: { rain: 0, wind: new T.Vector3(), dust: 0, night: 0, temp: 20 },
};

/* ---------- messages between modules ---------- */
const ears = new Map();
export const on = (name, f) => { if (!ears.has(name)) ears.set(name, new Set()); ears.get(name).add(f); return () => ears.get(name).delete(f); };
export const emit = (name, ...a) => { for (const f of ears.get(name) || []) try { f(...a); } catch (e) { console.error(`[${name}]`, e); } };

/* ---------- things ----------
   define('wrench', { model: () => Object3D, shape: [...], mass: 1.2, tags: ['tool'], state: { ... }, actions(e, player, held) {}, act(e, id, player, arg) {} }) */
export const define = (kind, def) => { G.defs[kind] = { kind, mass: 1, tags: [], ...def }; return G.defs[kind]; };
export const is = (e, tag) => !!e?.def?.tags?.includes(tag);
export const get = id => G.ents.get(id);
export const touch = e => { e.dirty = true; };                       // call after changing e.state, so it is saved and sent
let nid = 1;

export function shapeDesc(s) {
  const d = s.t === 'ball' ? R.ColliderDesc.ball(s.r) : s.t === 'cyl' ? R.ColliderDesc.cylinder(s.h / 2, s.r) : s.t === 'cap' ? R.ColliderDesc.capsule(s.h / 2, s.r) : s.t === 'hull' ? R.ColliderDesc.convexHull(new Float32Array(s.pts.flat())) : R.ColliderDesc.cuboid(s.w / 2, s.h / 2, s.d / 2);
  if (s.at) d.setTranslation(...s.at); if (s.rot) { const q = new T.Quaternion().setFromEuler(new T.Euler(...s.rot)); d.setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }); }
  return d.setFriction(s.friction ?? .7).setRestitution(s.bounce ?? .05);
}
export function spawn(kind, o = {}) {
  const def = G.defs[kind]; if (!def) throw new Error('unknown thing: ' + kind);
  const e = { id: o.id ?? nid, kind, def, state: { ...structuredClone(def.state || {}), ...o.state }, mount: null, holder: null, body: null, mesh: null, dirty: true, born: G.time, p: new T.Vector3(...(o.pos || [0, 0, 0])), q: new T.Quaternion(...(o.rot || [0, 0, 0, 1])), p0: new T.Vector3(), q0: new T.Quaternion() };
  nid = Math.max(nid, e.id) + 1; e.p0.copy(e.p); e.q0.copy(e.q);
  e.mesh = def.model ? def.model(e) : new T.Group(); e.mesh.userData.ent = e.id; e.mesh.position.copy(e.p); e.mesh.quaternion.copy(e.q); G.scene.add(e.mesh);
  if (def.shape || def.body) {
    const bd = def.fixed ? R.RigidBodyDesc.fixed() : G.host ? R.RigidBodyDesc.dynamic() : R.RigidBodyDesc.kinematicPositionBased();
    bd.setTranslation(e.p.x, e.p.y, e.p.z).setRotation({ x: e.q.x, y: e.q.y, z: e.q.z, w: e.q.w }).setCcdEnabled(!!def.ccd).setLinearDamping(def.drag ?? .05).setAngularDamping(def.spin ?? .3);
    if (o.vel) bd.setLinvel(...o.vel); e.body = G.phys.createRigidBody(bd); e.body.userData = e;
    const shapes = typeof def.shape === 'function' ? def.shape(e) : def.shape || [], L = def.layer || LAYER.ITEM;
    for (const s of shapes) { const c = shapeDesc(s).setCollisionGroups(layers(L, def.hits ?? HITS[L] ?? 0xffff)); if (!def.fixed) c.setMass(s.mass ?? def.mass / shapes.length); if (s.sensor) c.setSensor(true); if (!def.fixed && G.host) c.setActiveEvents(R.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(def.feel ?? Math.max(40, def.mass * 9.81 * 4)); G.phys.createCollider(c, e.body); }
  }
  G.ents.set(e.id, e); def.spawned?.(e); emit('spawn', e); return e;
}
// The shapes of what is gone: without dispose() the graphics card keeps every one for good (a car: 53 of them, 4 MB). Many are shared, so every few seconds one look at the scene tells which nobody uses any more.
// Letting go of one that comes back later does no harm, it is simply sent to the card again
const left = new Set(); let idle = [], lookT = 0;
export function tidy(dt) {
  for (let i = 0; i < 24 && idle.length; i++) idle.pop().dispose(); if ((lookT += dt) < 4 || idle.length || !left.size) return; lookT = 0; G.scene.traverse(o => { if (o.geometry) left.delete(o.geometry); }); idle = [...left]; left.clear();
}
export function remove(e) {
  if (!G.ents.has(e.id)) return; for (const k of [...G.ents.values()]) if (k.mount?.to === e.id) remove(k);
  emit('remove', e); e.def.removed?.(e); G.ents.delete(e.id); e.mesh.traverse(o => { if (o.geometry) left.add(o.geometry); }); e.mesh.removeFromParent(); if (e.body) G.phys.removeRigidBody(e.body); e.body = null; e.gone = true;
}
// Fix a thing onto another one (a wheel on a hub, a crate strapped in a truck bed). Its own body sleeps meanwhile.
export function mount(e, to, slot, pos = [0, 0, 0], rot = [0, 0, 0, 1]) {
  e.holder = null; e.mount = { to: to.id, slot, pos, rot }; e.body?.setEnabled(false); to.mesh.add(e.mesh); e.mesh.position.set(...pos); e.mesh.quaternion.set(...rot); touch(e); emit('mount', e, to, slot);
}
const _v = new T.Vector3(), _q = new T.Quaternion();
// Where a mounted thing is by physics, not where it was last drawn: at speed the picture can be several steps behind.
function trueAt(e, p, r) { const to = e.mount && get(e.mount.to); if (!to) { p.copy(e.p); r.copy(e.q); return; } const lp = e.mesh.position.clone(), lq = e.mesh.quaternion.clone(); trueAt(to, p, r); p.add(lp.applyQuaternion(r)); r.multiply(lq); }
export function unmount(e, vel) {
  const to = e.mount && get(e.mount.to), slot = e.mount?.slot; if (!e.mount) return; if (G.host) trueAt(e, _v, _q); else { e.mesh.updateWorldMatrix(true, false); e.mesh.getWorldPosition(_v); e.mesh.getWorldQuaternion(_q); } e.mount = null;
  G.scene.add(e.mesh); place(e, _v, _q); if (e.body) { e.body.setEnabled(true); const v = vel || to?.body?.linvel(); if (v && G.host) e.body.setLinvel(Array.isArray(v) ? { x: v[0], y: v[1], z: v[2] } : v, true); } touch(e); emit('unmount', e, to, slot);
}
const hq = new T.Quaternion(), hv = new T.Vector3();
export function place(e, p, q = e.q) {
  if (e.rt?.hung) for (const k in e.rt.hung) { const h = e.rt.hung[k]; if (!h.hang || !h.body) continue; hq.copy(e.q).invert(); hv.copy(h.p).sub(e.p).applyQuaternion(hq).applyQuaternion(q).add(p); place(h, hv.clone(), hq.premultiply(q).multiply(h.q).clone()); }     // what dangles from it comes along, or its hinge would fling the car
  e.p.copy(p); e.p0.copy(p); e.q.copy(q); e.q0.copy(q); e.mesh.position.copy(p); e.mesh.quaternion.copy(q); e.body?.setTranslation({ x: p.x, y: p.y, z: p.z }, true); e.body?.setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }, true); }
export const mounted = (to, slot) => { for (const e of G.ents.values()) if (e.mount?.to === to.id && (slot === undefined || e.mount.slot === slot)) return e; return null; };
export const near = (p, r, test) => { const out = []; for (const e of G.ents.values()) if (!e.mount && e.p.distanceToSquared(p) < r * r && (!test || test(e))) out.push(e); return out.sort((a, b) => a.p.distanceToSquared(p) - b.p.distanceToSquared(p)); };
// Everything a player does to the world goes through here: the host does it, a guest asks the host.
export const act = (e, id, arg) => { if (G.host) e.def.act?.(e, id, G.me, arg); else emit('ask', { e: e.id, id, arg }); };

/* ---------- feeling ----------
   emit('impact', e, force N, other entity or null, { col, otherCol, dir: [x, y, z] }): the hardest contact of each pair in this step. def.feel is the threshold. */
let queue = null; const blows = [];
function feel() {
  blows.length = 0; queue.drainContactForceEvents(c => { const d = c.maxForceDirection(); blows.push([c.collider1(), c.collider2(), c.totalForceMagnitude(), d ? [d.x, d.y, d.z] : [0, 1, 0]]); });
  if (blows.length > 70) { blows.sort((x, y) => y[2] - x[2]); blows.length = 70; }                 // a heap of wrecks: the hardest ones tell the story
  for (const [a, b, f, d] of blows) { const A = G.phys.getCollider(a), B = G.phys.getCollider(b); if (!A || !B) continue; const x = A.parent()?.userData || null, y = B.parent()?.userData || null; if (x?.kind && !x.gone) emit('impact', x, f, y, { col: A, otherCol: B, dir: d }); if (y?.kind && !y.gone && !G.phys.getCollider(b)?.parent()?.isFixed?.()) emit('impact', y, f, x, { col: B, otherCol: A, dir: d }); }
}

/* ---------- looking ---------- */
export function ray(from, dir, far, hits = 0xffff, skip) {
  const r = new R.Ray(from, dir), h = G.phys.castRayAndGetNormal(r, far, true, undefined, layers(0xffff, hits), undefined, skip?.body || undefined);
  return h ? { d: h.timeOfImpact, p: new T.Vector3().copy(from).addScaledVector(dir, h.timeOfImpact), n: new T.Vector3(h.normal.x, h.normal.y, h.normal.z), e: h.collider.parent()?.userData || null, col: h.collider } : null;
}

/* ---------- the road is endless, floats are not: every kilometre the world slides back under the player ---------- */
export const abs = p => ({ x: p.x + G.origin.x, z: p.z + G.origin.z });
export const km = (p = G.me?.pos) => p ? Math.max(0, p.z + G.origin.z) / 1000 : 0;
// keep { me, ents, players, has() }: what stays where it is on the screen while the land below it turns (mods/round.js). Whoever keeps places in numbers of its own and is asked to slide looks at it first: keep.me for what is only ever near the eye (dust, marks), keep.has(thing) for what belongs to one
export const WRAP = 2048;                                            // metres round the world, across the road. Whole kilometres of 1024: everything drawn on the ground is counted in them
export function rebase(dx, dz, keep) {
  G.origin.x += dx; G.origin.z += dz; if (keep?.me) G.origin.turn += dx; G.phys.forEachRigidBody(b => { if (keep && (b.player ? keep.has(b.player) : b.userData && keep.has(b.userData))) return; const t = b.translation(); b.setTranslation({ x: t.x - dx, y: t.y, z: t.z - dz }, false); });
  for (const e of G.ents.values()) if (!e.mount && !keep?.has(e)) for (const v of [e.p, e.p0, e.mesh.position]) { v.x -= dx; v.z -= dz; }
  for (const p of G.players.values()) if (!keep?.has(p)) { p.pos.x -= dx; p.pos.z -= dz; } emit('rebase', dx, dz, keep);
}

// Far out beside the road the shortest way to somebody may lead round the back: there they are drawn, or a friend beside you would be gone while only one of you has come round
G.nearest = v => { if (G.rim) { const d = v.x - G.camera.position.x; if (Math.abs(d) > WRAP / 2) v.x -= Math.sign(d) * WRAP; } return v; };

/* ---------- systems and the loop ----------
   system({ name, order, init(), fixed(dt), frame(dt, alpha) }); fixed runs at 60 Hz before physics, after() right behind it */
import { useTextures, tickTextures } from './texset.js';
export const system = s => { G.systems.push({ order: 50, ...s }); };
const run = (k, ...a) => { for (const s of G.systems) if (s[k]) try { s[k](...a); } catch (e) { if (!s.sick) { s.sick = true; console.error(`[${s.name}.${k}]`, e); } } };
export async function boot({ canvas, seed = 1, host = true }) {
  await R.init(); G.seed = seed; G.host = host; G.phys = new R.World({ x: 0, y: -9.81, z: 0 }); G.phys.timestep = STEP; G.phys.mapNewSoftBodies = () => {};      // after every step the library looks through all shapes for pieces of torn soft bodies. There are none here, and it was a quarter of all the work
  queue = new R.EventQueue(true);
  G.renderer = new T.WebGLRenderer({ canvas, antialias: !GRIT, powerPreference: 'high-performance' }); useTextures(G.renderer); G.renderer.shadowMap.enabled = true; G.renderer.shadowMap.type = T.PCFShadowMap; G.renderer.toneMapping = T.ACESFilmicToneMapping;
  const size = () => { const w = innerWidth, h = innerHeight; sizeFor(G.renderer, h, G.lines, G.ease); G.renderer.setSize(w, h, false); G.camera.aspect = w / h; G.camera.updateProjectionMatrix(); }; addEventListener('resize', size); size();
  G.systems.sort((a, b) => a.order - b.order); for (const s of G.systems) await s.init?.(); emit('ready');
}
// Following a thrown thing between two steps also cuts short the way of every other fast body that touches something: a car scraping over a rough road stood still for half a step, again and again.
// So it is only on while such a thing really flies (bodies with enableCcd), and then with enough part steps for the others to catch up.
function swift() { for (const e of G.ents.values()) { const b = e.body; if (!b || e.mount || e.def.fixed || e.def.parts || b.isSleeping() || !b.isCcdEnabled()) continue; if (e.follow && G.time > e.follow) { e.follow = 0; b.enableCcd(!!e.def.ccd); continue; } const l = b.linvel(); if (l.x * l.x + l.y * l.y + l.z * l.z > 25) return true; } return false; }
// Something thin and fast can slip through the ground between two steps. It is put back up, and with it whatever hangs on it: a cupboard without its door, or a body without its arm,
// would be torn at by eighty metres of stretched joint and fly over the hills.
const DOWN = new T.Vector3(), UPW = { x: 0, y: 1, z: 0 };
function through(e) { const l = e.body.linvel(); if (l.y > -9) return false; const y = G.height(e.p.x + G.origin.x, e.p.z + G.origin.z); return e.p.y < y - 1 && !!ray(e.p, UPW, y - e.p.y + 1.5, LAYER.GROUND, e); }      // ground above it: not just a hole or a cellar
function back(e) {
  DOWN.copy(e.p); const all = [...G.ents.values()].filter(o => o === e || o.body && !o.mount && !o.def.fixed && o.body.isDynamic() && o.p.distanceToSquared(DOWN) < 36 && o.p.y < G.height(o.p.x + G.origin.x, o.p.z + G.origin.z) - .5), ball = new R.Ball(.45), at = new T.Vector3(); let dy = 0;
  for (let i = 0; i < 25; i++) { const k = i * 2.4, f = i * .22; at.set(DOWN.x + Math.sin(k) * f, 0, DOWN.z + Math.cos(k) * f); const y = G.height(at.x + G.origin.x, at.z + G.origin.z) + .6; dy = y - DOWN.y; at.y = y; if (!G.phys.intersectionWithShape(at, { x: 0, y: 0, z: 0, w: 1 }, ball, undefined, layers(0xffff, LAYER.CAR | LAYER.ITEM | LAYER.PART))) break; }      // beside the car it came from, not inside it
  const dx = at.x - DOWN.x, dz = at.z - DOWN.z; for (const o of all) { o.p.x += dx; o.p.y += dy; o.p.z += dz; place(o, o.p); o.body.setLinvel({ x: 0, y: 0, z: 0 }, true); o.body.setAngvel({ x: 0, y: 0, z: 0 }, true); }
}
// A single thing on a slope that is to lie still until it is touched (a drum, a cone). It lives through one step first: put to sleep before that, the engine does not know what it stands on.
// Never force anything to sleep that touches other loose things: while one neighbour is awake the engine moves the sleeper on, but no longer looks what it touches. Mattresses fell through their beds.
const naps = new Map(); export const nap = e => { if (e?.body) naps.set(e, 0); };
const settle = () => { for (const [e, n] of naps) { if (e.gone || !e.body || e.holder || e.mount) naps.delete(e); else if (e.body.isEnabled()) { if (!n) { naps.set(e, 1); continue; } naps.delete(e); const o = { x: 0, y: 0, z: 0 }; e.body.setLinvel(o, false); e.body.setAngvel(o, false); e.body.sleep(); } } };
export function tick() {                                              // one fixed step, also used by headless tests
  for (const e of G.ents.values()) { e.p0.copy(e.p); e.q0.copy(e.q); }
  if (naps.size) settle(); run('fixed', STEP); G.phys.maxCcdSubsteps = swift() ? 4 : 0; G.phys.step(queue, G.hooks); G.time += STEP;
  for (const e of G.ents.values()) if (e.body && !e.mount && !e.def.fixed) { const t = e.body.translation(), r = e.body.rotation(); e.p.set(t.x, t.y, t.z); e.q.set(r.x, r.y, r.z, r.w); if (G.host && (t.y < -80 || through(e))) back(e); }
  if (G.host) feel(); run('after', STEP);
}
let acc = 0, then = 0;
export function loop(now) {
  requestAnimationFrame(loop); const dt = Math.min(.1, (now - then) / 1000 || 0); then = now;
  if (!G.paused) { acc += dt; let n = 0; const t0 = performance.now(); while (acc >= STEP && n++ < 5) { tick(); acc -= STEP; if (performance.now() - t0 > 22) { n = 5; break; } } if (n >= 5) acc = Math.min(acc, STEP); }      // a slow computer gets slow motion for a moment, never a queue of steps that makes the next picture later still
  if (G.host && G.me && Math.abs(G.me.pos.z) > REBASE) rebase(0, Math.sign(G.me.pos.z) * REBASE);
  if (G.me && Math.abs(G.me.pos.x) > WRAP * .75) rebase(Math.sign(G.me.pos.x) * WRAP, 0);
  const a = clamp(acc / STEP); for (const e of G.ents.values()) if (e.body && !e.mount && !e.def.fixed) { if (Math.abs(e.p.x - e.p0.x) > 1500) e.p0.x = e.p.x; e.mesh.position.lerpVectors(e.p0, e.p, a); if (e.id !== G.me?.seat?.to) G.nearest(e.mesh.position); /* the eyes follow what they sit in, not the other way round */ e.mesh.quaternion.slerpQuaternions(e.q0, e.q, a); }
  run('frame', dt, a); tickTextures(); if (globalThis.pepiLoading?.blind) return; const w = G.view; present(G.renderer, w ? w.scene : G.scene, w ? w.camera : G.camera, G);          // G.view = { scene, camera } shows another place to this player only
}
