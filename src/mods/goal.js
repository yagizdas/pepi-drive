// Wet Paint: a machine far ahead is still making the world, and we are chasing it. The gap, the machine, the seam where creation happens, milestones, records and what happens when it notices you.
// Others read G.edge, G.line, G.goal, G.rescue and G.rules; nothing here is ever said in words.
import * as T from 'three';
import { G, STEP, LAYER, system, define, on, emit, spawn, remove, get, touch, place, mount, is } from '../core.js';
import { stand } from '../player.js';
import { clamp, lerp, smooth, damp, hash, rng, kit, vnoise, PI, TAU } from '../lib.js';
import * as A from '../art/goal.js';
import { U, M } from '../art/nature.js';

/* ---------- the numbers of the chase: km/h and metres ----------
   far: its pace in game time, always, also while everybody sleeps. near: what is left of it once somebody can watch, because the heavy work starts then. walk: for whoever honks. */
export const PACE = { start: 20000, far: 45, near: 10, walk: 3.6, slowFrom: 1800, slowTo: 900, quickFrom: 1300, quickTo: 2300, horn: 40, notice: 700 };

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), CELL = 100, DEG = 180 / PI, UP = V(0, 1, 0), LIDS = ['#ff7a3a', '#3f8a80', '#f2c14e', '#7d5ba6', '#d8472f', '#5b8fd9'];
const v = V(), w = V(), u = V(), q = new T.Quaternion(), eul = new T.Euler(0, 0, 0, 'YXZ');
const half = () => (G.roadW || 7.5) / 2, roadAt = z => G.roadX(z), turn = z => Math.atan2(G.roadX(z + 2) - G.roadX(z - 2), 4);
const ground = (x, z) => G.height(x, z);                               // absolute in, height out
const beside = (z, off, o) => { const a = turn(z), x = roadAt(z) + off * Math.cos(a); z -= off * Math.sin(a); return o.set(x - G.origin.x, ground(x, z), z - G.origin.z); };
const say = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch);

/* ---------- what is remembered between trips: G.save.goal, plain JSON, mirrored in this browser ---------- */
// best, palm and beacon outlive a trip (kept in this browser too); everything else belongs to this trip and lives in the save.
const KEY = 'pepi-drive.goal', blank = () => ({ v: 2, best: null, palm: null, beacon: false }), LASTING = ['best', 'palm', 'beacon'];
const store = { read() { try { const o = JSON.parse(localStorage.getItem(KEY)) || {}; return Object.fromEntries(LASTING.filter(k => o[k]).map(k => [k, o[k]])); } catch { return null; } }, write(s) { try { localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(LASTING.map(k => [k, s[k]])))); } catch { /* private window: this trip only */ } } };
const S = () => { G.save ||= {}; return G.save.goal ||= Object.assign(blank(), store.read()); }; S(); let dirty = false;
const keep = () => { if (dirty) { dirty = false; store.write(S()); } }; addEventListener('pagehide', () => { dirty = true; keep(); });

/* ---------- the host's version of the goal, seen by every guest ---------- */
let book = null, spare = null;
define('roadbook', { nosave: true, tags: ['nograb'], state: { edge: null, dabZ: 0, reached: false, color: null, prev: null, old: null, friends: [], salvaged: false, dead: false }, spawned(e) { if (book && book !== e && G.host) remove(book); book = e; }, removed(e) { if (book === e) book = null; } });
const fresh = () => { const s = S(), t = s.trip || {}; return { edge: t.edge ? { ...t.edge } : null, dabZ: t.dabZ || 0, reached: !!t.reached, color: t.color || null, prev: t.prev || null, old: s.best ? structuredClone(s.best) : null, friends: [], salvaged: !!t.salvaged, dead: !!t.dead }; };
const B = () => book?.state || (spare ||= fresh());

/* ---------- the edge: where the made world ends. It never stops. The host moves it, everybody else follows the same numbers ---------- */
const query = new URLSearchParams(location.search), testEdge = __TEST__ && Number(query.get('edge')) * 1000 || 0;      // ?edge=21 next to ?km=20, tests only
const E = { z: PACE.start, v: PACE.far / 3.6, near: false, front: PACE.start, a: PACE.start, b: PACE.start, since: 9, step: 0, heard: -1, aim: null, last: null }, KMH = 1 / 3.6;
G.edge = { get z() { return E.z; }, get speed() { return E.v; }, stopped: false, past: z => z - E.z, get front() { return E.front; }, get work() { return paver ? paver.work || 0 : 0; }, push(z) { E.z = E.front = E.a = E.b = z; E.near = false; if (G.host) B().dead = false; }, get dead() { return !!B().dead; }, destroy };      // front: the same place as it looks, moving in thumps
const machineZ = () => E.z;
function destroy() {                                                   // the bomb (sos.js): the machine is gone, the made world ends here from now on and the way behind it stays open
  if (!G.host || B().dead) return; const b = B(); b.dead = true; E.v = 0; b.edge = { z: +E.z.toFixed(2), v: 0, n: (E.n = (E.n || 0) + 1) }; S().trip = { ...S().trip, edge: b.edge, dead: true }; if (paver) remove(paver); if (book) touch(book); emit('machineGone');
}
function runEdge() {
  const b = B(), t = G.time; if (!E.set) { E.set = true; const s = b.edge; if (s) { E.z = s.z; E.v = s.v; } else if (testEdge) E.z = testEdge; E.front = E.a = E.b = E.z; }
  if (!G.host) {                                                       // follow what the host last said, without jumps
    const s = b.edge; if (s && s.n !== E.heard) { E.heard = s.n; E.aim = s.z; E.v = s.v; } if (E.aim !== null) { E.aim += E.v * STEP; E.z = Math.abs(E.aim - E.z) > 40 ? E.aim : damp(E.z + E.v * STEP, E.aim, 2, STEP); } return;
  }
  if (b.dead) { E.v = 0; E.last = t; if ((E.n = (E.n || 0) + 1) % 120 === 0) { b.edge = { z: +E.z.toFixed(2), v: 0, n: E.n }; S().trip = { ...S().trip, edge: b.edge, dead: true }; if (book) { book.p.copy(G.me.pos); touch(book); } } return; }
  const jump = E.last === null ? 0 : t - E.last - STEP; E.last = t; if (jump > .4) E.z += PACE.far * KMH * jump;
  let d = 1e9, ahead = false; for (const p of G.players.values()) if (!p.dead) { const q = E.z - p.pos.z - G.origin.z; d = Math.min(d, Math.abs(q)); if (q < 0) ahead = true; }
  if (d < PACE.slowTo) E.near = true; else if (d > PACE.quickTo) E.near = false;
  const k = E.near ? smooth(PACE.quickFrom, PACE.quickTo, d) : smooth(PACE.slowTo, PACE.slowFrom, d), mode = paver?.state.mode, want = (mode === 'look' || mode === 'dab' || mode === 'gift' ? PACE.walk : ahead ? PACE.near : lerp(PACE.near, PACE.far, k)) * KMH;
  E.v = damp(E.v, want, want < E.v ? .6 : .22, STEP); E.z += E.v * STEP;
  if ((E.n = (E.n || 0) + 1) % 20 === 0) { b.edge = { z: +E.z.toFixed(2), v: +E.v.toFixed(3), n: E.n }; if (book) { book.p.copy(G.me.pos); touch(book); } if (E.n % 60 === 0) S().trip = { edge: b.edge, dabZ: b.dabZ, reached: b.reached, color: b.color, prev: b.prev, salvaged: b.salvaged, gift: !!S().trip?.gift }; }
}
on('skip', sec => { if (G.host && sec > 0 && !B().dead) E.z += PACE.far * KMH * sec; });

// Everything that world.js bakes into the ground (opacity, smooth) depends on absolute z alone, because guests work it out for themselves. Wet and fresh follow the machine and are looked up when asked; the ground does the same in its shader.
const behind = k => E.z - k * 1000;
G.line = {
  color: A.INK.white, colorAt: k => B().color && k * 1000 >= B().dabZ ? B().color : B().prev || A.INK.white,
  opacity: k => .12 + .88 * Math.pow(clamp(k / 18), 1.2), crack: k => .88 - .88 * Math.pow(clamp(k / 18), 1.2),
  smooth: k => (.25 * smooth(2.4, 9, k) + .3 * smooth(9.4, 10.4, k) + .25 * smooth(14, 18, k)) * lerp(1, .35 + .75 * vnoise(k / 2.7, .5, G.seed + 71), smooth(18, 24, k)),
  wet: k => { const d = behind(k); return d < 0 ? 0 : .45 * smooth(900, 700, d) + .55 * smooth(330, 250, d); },
  grip: k => { const d = behind(k); return d > 0 && d < 330 ? .85 : 1; }, quiet: k => { const d = behind(k); return d < 2000 && d > -50; }, chime: k => k < 3 ? 0 : clamp((k - 3) / 17, .1, 1), get endKm() { return E.z / 1000; }, blink: () => Math.pow(Math.max(0, Math.cos(spin)), 9),
};
const friendColour = p => p?.color || LIDS[Math.floor(hash(String(p?.id ?? 'me').length * 7 + String(p?.id ?? 'me').charCodeAt(0), 3) * LIDS.length)];
G.rules = { friendlyDamage: 1, friendlyShove: 1, ...G.rules };

/* ---------- soft visuals shared by everything below ---------- */
const root = new T.Group(); let puffs, flares, prints, feet, smoke, lamp, rays, shake = 0, best = { p: 0, x: 0, y: -50, z: 0, d: 40 };
const flare = (x, y, z, col, power, size, min) => flares.add(x, y, z, col, power, size, min);
const shine = (x, y, z, power, dist = 40) => { const s = power / (30 + G.camera.position.distanceToSquared(w.set(x, y, z))); if (s > best.p) best = { p: s, x, y, z, power, dist }; };
const wind = () => G.weather.wind || UP;

/* ---------- things on the road ---------- */
const mover = e => { e.body.setBodyType(G.R.RigidBodyType.KinematicPositionBased, true); };
define('paintDrum', { mass: 19, hold: 1.35, tags: ['junk', 'round', 'paint'], round: { r: .3, w: .86, grip: .38, bounce: .3, lumps: .3, hp: 60 }, state: { look: 0, paint: 0 }, model: A.drumModel, shape: [{ t: 'cyl', r: .3, h: .88, friction: .6, bounce: .22 }],
  seats: () => [{ at: [0, .22, 0], out: [0, 1.3, .7] }], actions: e => e.state.paint ? [{ id: 'dip', key: 'KeyE', icon: 'brush' }] : [],
  act(e, id, p) { if (id === 'dip' && e.state.paint) { const f = step(p); f.ink = 46; f.color = A.INK.white; e.state.paint = Math.max(0, e.state.paint - 1); touch(e); say('paintDip', e.p, .7); emit('splash', e.p.clone(), 'paint', 1); } } });
define('cone', { mass: 1.6, tags: ['junk'], state: {}, model: A.coneModel, shape: [{ t: 'cyl', r: .1, h: .5, at: [0, -.02, 0], mass: .4 }, { t: 'box', w: .36, h: .05, d: .36, at: [0, -.255, 0], mass: 1.2 }] });
define('lidPost', { fixed: true, layer: LAYER.GROUND, tags: ['nograb', 'post'], state: { text: '', wear: 0, palms: [], wet: false }, model: e => A.postModel(e.state), shape: [{ t: 'cyl', r: .05, h: 1.2, at: [0, .6, 0] }, { t: 'cyl', r: .3, h: .06, at: [0, 1.18, 0], rot: [PI / 2, 0, 0] }],
  actions: (e, p) => e.state.wet && !e.state.palms.some(a => a.by === String(p.id)) ? [{ id: 'palm', key: 'KeyE', icon: 'hand' }] : [],
  act(e, id, p) { if (id !== 'palm' || e.state.palms.length > 5) return; const n = e.state.palms.length, c = friendColour(p); e.state.palms.push({ by: String(p.id), color: c, x: n ? (n % 2 ? .3 : -.3) : 0, y: n ? .1 * (n % 3 - 1) : -.05, r: hash(n, 8) * .6 - .3 }); touch(e); say('palmPress', e.p, .8); emit('palm', p, e); if (p === G.me) { S().palm = c; dirty = true; } } });
const relid = e => { const s = e.state, k = s.palms.length + s.text; if (e.drawn !== k) { e.drawn = k; e.mesh.userData.draw(s); } };

define('liner', { fixed: true, layer: LAYER.CAR, tags: ['nograb', 'robot'], state: { z: 6000, off: 0, went: 0, open: false, free: false }, model() { const g = new T.Group(), m = A.linerModel(), h = A.heapModel(); g.add(m, h); h.position.z = 1.08; g.userData.rig = m.userData.rig; g.userData.bot = m; return g; },
  shape: [{ t: 'box', w: .74, h: .62, d: 1.5, at: [0, .37, 0] }, { t: 'cyl', r: .23, h: .84, at: [0, .86, -.2], rot: [PI / 2, 0, 0] }], spawned: mover,
  actions: e => [e.state.open ? null : { id: 'hatch', key: 'KeyE', icon: 'box' }, e.state.open && !e.state.free ? { id: 'free', key: 'KeyE', icon: 'turn', hold: 1.4 } : null].filter(Boolean),
  act(e, id, p) { const s = e.state; if (id === 'hatch' && !s.open) { s.open = true; say('hatchPop', e.p, .8); G.loot?.('scrap', v.set(e.p.x, e.p.y + 1.1, e.p.z - .9).clone(), rng(e.id * 77 + G.seed)); } if (id === 'free' && !s.free) { s.free = true; say('linerWake', e.p, 1); emit('linerFree', e, p); } touch(e); } });

/* ---------- cells of a hundred metres: posts, drums, cones, string and stakes come and go with the road ---------- */
const cells = new Map(), made = new Set();
const once = (key, near, f) => { if (made.has(key)) return; for (const e of G.ents.values()) if (e.state.key === key) { made.add(key); return; } if (near && !near()) return; made.add(key); f(key); };
const tilt = (a, b, c) => { q.setFromEuler(eul.set(a, b, c)); return [q.x, q.y, q.z, q.w]; };
const flatDecal = (tex, ww, hh, z, off, o = .8) => { const a = turn(z), m = new T.Mesh(new T.PlaneGeometry(ww, hh), new T.MeshStandardMaterial({ map: tex, transparent: true, opacity: o, roughness: .8, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 })); beside(z, off, v); m.rotation.set(-PI / 2, 0, a + PI); m.position.copy(v).setY(v.y + .02); m.raycast = () => {}; m.receiveShadow = true; m.renderOrder = 2; return m; };
function buildCell(i) {
  const z0 = i * CELL, k0 = z0 / 1000, g = new T.Group(), H = half(); g.position.set(-G.origin.x, 0, z0 - G.origin.z); const at = (m, z) => { m.position.x += G.origin.x; m.position.z += G.origin.z - z0; g.add(m); return m; };
  const put = (z, off) => { beside(z, off, u); u.x += G.origin.x; u.z += G.origin.z - z0; return u; };
  if (i === 0) { const s = A.slabModel(); beside(38, H + 2.2, v); s.position.copy(v); s.rotation.set(-.07, turn(38) + .62, .05, 'YXZ'); at(s); at(flatDecal(A.stencilTex(), 2.3, 2.3, 62, -H * .5, .5)); }
  if (k0 < 6) { const k = kit(); let n = 0; for (let j = 0; j < 9; j++) if (hash(i, j, 41) > k0 / 6) { const z = z0 + hash(i, j, 42) * CELL, o = hash(i, j, 43) > .35 ? (hash(i, j, 44) - .5) * .3 : (hash(i, j, 45) - .5) * H * 1.8; put(z, o); A.tuft(k, u.x, u.y, u.z, 1.1 + hash(i, j, 46), i * 31 + j); n++; } if (n) g.add(k.mesh('matte', false)); }
  if (i % 10 === 0 && k0 >= 10 && k0 < 20) at(flatDecal(A.numberTex(i / 10), 3.0, 1.5 * 1.6, z0 + 3, -H * .5, .92));
  g.traverse(o => { if (o.isMesh) o.raycast = () => {}; }); root.add(g); return g;
}
function stock(i) {                                                    // the solid things, made by the host
  const z0 = i * CELL, k0 = z0 / 1000, H = half(), b = B(), here = z => () => Math.abs(z - G.origin.z - G.me.pos.z) < 230;
  if (i % 10 === 0 && i > 0) { const n = i / 10, last = n === PACE.start / 1000; once('post' + n, null, key => { const l = last ? 0 : .42 * Math.pow(clamp(1 - n / 9), 1.3), s = hash(n, 5) > .5 ? 1 : -1, wear = last ? 0 : n < 3 ? lerp(1, .5, n / 3) : lerp(.28, 0, clamp((n - 3) / 8)), palms = [], mine = friendColour(G.me);
    if (last && S().palm) palms.push({ by: 'me', color: S().palm, x: 0, y: -.05, r: -.12 }); const old = b.old; if (old && Math.round(old.km) === n && !last) palms.push({ color: mine, x: .25, y: .2, r: .3 }); for (const f of b.friends) if (Math.round(f.km) === n) palms.push({ color: f.color, x: (hash(palms.length, n) - .5) * .8, y: (hash(palms.length, n, 2) - .5) * .7, r: hash(n, palms.length) - .5 });
    beside(z0, -(H + .85), v); spawn('lidPost', { pos: [v.x, v.y - l * .1, v.z], rot: tilt(l * (hash(n, 6) - .3), turn(z0) + (hash(n, 7) - .5) * l, l * s), state: { key, text: String(n), wear, seed: n, palms, wet: last } }); }); }
  const bucket = Math.floor(i / 9), pickZ = bucket * 9 + 1 + Math.floor(hash(bucket, 11, G.seed) * 7); if (i === pickZ && k0 >= 1) { const n = 1 + Math.floor(hash(i, 12) * 3.4), z = z0 + hash(i, 13) * 80; once('drums' + i, here(z), key => { const s = hash(i, 14) > .5 ? 1 : -1, neat = k0 >= 3; for (let j = 0; j < n; j++) { const look = k0 < 3 ? 0 : k0 < 10 ? (hash(i, j, 15) > .5 ? 1 : 0) : 2, off = neat ? s * (H + .7 + (j === 2 ? .64 : 0)) : s * (H * .55 + hash(i, j, 16) * 4), zz = z + (neat ? (j % 2) * .66 : j * 2.3 + hash(i, j, 17)); beside(zz, off, v);
      const lying = !neat && hash(i, j, 18) > .3, e = spawn('paintDrum', { pos: [v.x, v.y + (lying ? .31 : .45), v.z], rot: lying ? tilt(0, hash(i, j, 19) * 6, PI / 2) : tilt(0, hash(i, j, 19) * 6, 0), state: { key: key + '.' + j, look, paint: look === 2 && hash(i, j, 20) > .45 ? 6 : 0 } }); e.body.sleep(); } }); }
  if (k0 >= 10 && i % 17 === 5) { const z = z0 + 10, s = hash(i, 21) > .5 ? 1 : -1; once('cones' + i, here(z + 14), key => { for (let j = 0; j < 9; j++) { beside(z + j * 3.5, s * (H - .35), v); spawn('cone', { pos: [v.x, v.y + .285, v.z], rot: tilt(0, turn(z), 0), state: { key: key + '.' + j } }).body.sleep(); } }); }
  if (i === 60) once('liner', here(6000), key => { spawn('liner', { state: { key, z: 6000 } }); });
  if (i === 0 && S().beacon) once('beacon0', here(20), key => { beside(20, H + .9, v); spawn('amberLamp', { pos: [v.x, v.y + .3, v.z], state: { key } }); });
  const old = b.old; if (old && Math.floor(old.km * 10) === i && old.km > .4) once('wreck', null, key => { if ([...G.ents.values()].some(e => e.state.trip && e.state.trip === old.token)) return; const z = old.km * 1000; beside(z, H + 2.4, v); spawn('recordWreck', { pos: [v.x, v.y, v.z], rot: tilt(.02, turn(z) + .34, .05), state: { key, car: { kind: old.kind, state: old.state, parts: old.parts }, taken: b.salvaged } }); });
}
function stream(z) {
  const c = Math.floor(z / CELL), upto = E.front - 30; for (const [i, g] of cells) if (i < c - 4 || i > c + 9) { g.removeFromParent(); g.traverse(o => { if (o.geometry) o.geometry.dispose(); }); cells.delete(i); }
  let n = 0; for (let j = 0; j <= 9; j++) for (const i of j && j < 4 ? [c + j, c - j] : [c + j]) if (i >= 0 && (i + 1) * CELL < upto) { if (!cells.has(i) && n++ < 2) cells.set(i, buildCell(i)); if (G.host && cells.has(i)) stock(i); }
  if (G.host) for (const e of G.ents.values()) if (e.state.key && !e.mount && !e.holder && e.kind !== 'amberLamp' && Math.abs(e.p.z - G.me.pos.z) > (e.def.fixed ? 1300 : 700)) { made.delete(e.kind === 'paintDrum' || e.kind === 'cone' ? e.state.key.split('.')[0] : e.state.key); remove(e); }
}

/* ---------- drums boom, tip over and lose their paint ---------- */
function drums() {
  for (const e of G.ents.values()) if (e.kind === 'paintDrum' && e.body && !e.mount) { const l = e.body.linvel(), o = e.v0 ||= V(), d = Math.hypot(l.x - o.x, l.y - o.y, l.z - o.z); o.set(l.x, l.y, l.z); if (d > 1.6 && G.time > (e.rang || 0)) { const k = clamp(d / 9); e.rang = G.time + .16; say('drumBoom', e.p, .25 + k * .75, (e.state.paint ? .72 : 1) * lerp(1.12, .9, k)); if (k > .25) emit('noise', e.p.clone(), k * .9, e); }
    if (e.state.paint) { v.set(0, 1, 0).applyQuaternion(e.q); if (v.y < .35) { e.state.paint = 0; touch(e); e.spill = 1; } } }
}

/* ---------- prints: wheels and shoes that crossed the wet line ---------- */
const wheels = new Map(), steps = new Map(), pa = V(), pb = V(), pc = V(), pd = V(), side = V(); let scan = 0, treads = [];
const step = p => { if (!steps.has(p.id)) steps.set(p.id, { ink: 0, color: A.INK.white, x: p.pos.x, z: p.pos.z, s: 1 }); return steps.get(p.id); };
const wetAt = (x, z, r) => { const k = z / 1000; if (behind(k) > 950 || behind(k) < 5) return 0; const a = turn(z); return Math.abs((x - roadAt(z)) * Math.cos(a)) < r + .08 ? G.line.wet(k) : 0; };
function tyres(dt) {
  if ((scan -= dt) < 0) { scan = .4; treads = []; for (const e of G.ents.values()) if (e.mount && /^wheel/.test(e.mount.slot || '') && get(e.mount.to)?.p.distanceToSquared(G.camera.position) < 16000) treads.push(e); for (const [id] of wheels) if (!G.ents.has(id)) wheels.delete(id); }
  for (const e of treads) { const car = get(e.mount?.to); if (!car) continue; const R = e.def.round || { r: .3, w: .2 }; let t = wheels.get(e.id); e.mesh.updateWorldMatrix(true, false); e.mesh.getWorldPosition(v); const ax = v.x + G.origin.x, az = v.z + G.origin.z; if (!t) wheels.set(e.id, t = { x: v.x, z: v.z, ink: 0, len: 40, v: 0, k: 0, color: A.INK.white, on: false, ring: null });
    const gy = ground(ax, az), down = v.y - R.r - gy < .14, dx = v.x - t.x, dz = v.z - t.z, d = Math.hypot(dx, dz); if (d > 6) { t.x = v.x; t.z = v.z; t.on = false; continue; }
    const wet = down ? wetAt(ax, az, R.w / 2) : 0; if (wet && d > .001) { if (t.ink < .5) { say('paintSquelch', v, .5 + wet * .3); emit('paintSplash', car, e.mount.slot, wet, G.line.colorAt(az / 1000)); } t.ink = 1; t.len = wet > .8 ? 95 : 40; t.color = G.line.colorAt(az / 1000); t.stain = 1; if (wet > .8 && d / dt > 3 && Math.random() < .7) puffs.puff(v.x, gy + .15, v.z, dx / dt * .4 + Math.random() - .5, 1 + Math.random() * 1.4, dz / dt * .4 + Math.random() - .5, .45, .08, .3, t.color, .8); }
    if (t.ink > 0 && d > Math.max(.14, 0)) { side.set(1, 0, 0).applyQuaternion(car.mesh.quaternion).setY(0).normalize().multiplyScalar(Math.max(.07, R.w * .42)); const k1 = Math.max(0, t.ink - d / t.len), l = d / .3;
      if (down) { const y0 = t.on ? t.y : gy, lift = .014; pa.set(t.x + side.x, y0 + lift, t.z + side.z); pb.set(t.x - side.x, y0 + lift, t.z - side.z); pc.set(v.x + side.x, gy + lift, v.z + side.z); pd.set(v.x - side.x, gy + lift, v.z - side.z); prints.quad(pa, pb, pc, pd, t.color, Math.sqrt(t.ink) * .95, Math.sqrt(k1) * .95, t.v, t.v + l); t.v = (t.v + l) % 16; } t.ink = k1; t.x = v.x; t.z = v.z; t.y = gy; t.on = down; }
    else if (t.ink <= 0) { t.x = v.x; t.z = v.z; t.on = false; t.y = gy; }
    if (t.stain > 0) { t.stain = Math.max(0, t.stain - d / 2600 - (G.weather.rain || 0) * dt / 40); if (!t.ring) { const g = new T.CylinderGeometry(R.r + .006, R.r + .006, R.w * .8, 26, 1, true).rotateZ(PI / 2); t.ring = new T.Mesh(g, new T.MeshStandardMaterial({ map: prints.mesh.material.map, transparent: true, roughness: .5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); const n = g.attributes.uv; for (let i = 0; i < n.count; i++) n.setXY(i, n.getY(i), n.getX(i) * 7); t.ring.raycast = () => {}; t.ring.userData.ghost = true; t.ring.quaternion.copy(e.mesh.getWorldQuaternion(q).invert().multiply(car.mesh.getWorldQuaternion(new T.Quaternion()))); e.mesh.add(t.ring); } t.ring.visible = t.stain > .02; t.ring.material.opacity = Math.max(t.ink, t.stain * .55); t.ring.material.color.set(t.color); }
  }
  for (const p of G.players.values()) { const f = step(p), d = Math.hypot(p.pos.x - f.x, p.pos.z - f.z); if (p.seat || d > 3) { f.x = p.pos.x; f.z = p.pos.z; continue; } if (d < .72) continue; const dir = Math.atan2(p.pos.x - f.x, p.pos.z - f.z); f.x = p.pos.x; f.z = p.pos.z; f.s = -f.s; const x = p.pos.x + Math.cos(dir) * f.s * .11, z = p.pos.z - Math.sin(dir) * f.s * .11, ax = x + G.origin.x, az = z + G.origin.z, gy = ground(ax, az); if (p.pos.y - gy > 1.1) continue; const wet = wetAt(ax, az, .16); if (wet) { f.ink = wet > .8 ? 40 : 24; f.color = G.line.colorAt(az / 1000); say('paintStep', p.pos, .5); } if (f.ink > 0) { feet.add(x, gy + .016, z, dir, f.s, f.color, clamp(f.ink / 24)); f.ink--; } }
}

/* ---------- the machine ---------- */
let paver = null, clock = 0, spin = 0, beat = 0, puffT = 0, chimeT = 0; const armAt = V(), HOME = V(-3.3, 4.0, .4), lift = [0, 0], BEAT = 3.4, warm = new T.Color();
define('paver', { nosave: true, fixed: true, layer: LAYER.CAR, tags: ['nograb', 'paver'], state: { mode: 'work', k: 0, hush: 0, car: 0, side: 0, gift: false, blink: 0 }, model: () => A.paverModel(), shape: A.PAVER_SHAPE, spawned(e) { mover(e); if (paver && paver !== e && G.host) remove(paver); paver = e; e.off = 0; e.veer = 0; e.dist = 0; e.work = E.v < 6 ? 1 : 0; armAt.copy(HOME); pose(e); e.p0.copy(e.p); e.q0.copy(e.q); place(e, e.p, e.q); }, removed(e) { if (paver === e) paver = null; },
  seats: () => [{ at: A.PAVER.seat, out: [1.9, 3.4, -2.5] }],
  actions(e, p) { v.set(...A.PAVER.seat); return p.seat || e.mesh.worldToLocal(w.copy(p.eye)).distanceTo(v) < 2.6 ? [] : [{ id: 'far', key: 'KeyF', icon: null, run() {} }]; }, act() {} });
function pose(e) {                                                     // sits on the road, leans with it
  const z = E.z, a = turn(z), x = roadAt(z) + e.off * Math.cos(a), c = Math.cos(a), n = Math.sin(a), f = ground(x + n * 5, z + c * 5), r = ground(x - n * 5, z - c * 5); eul.set(-Math.atan2(f - r, 10), a + e.veer, 0); e.q.setFromEuler(eul); e.p.set(x - G.origin.x, (f + r) / 2 + .02, z - G.origin.z);
}
const nearest = (list, p) => { let b = null, d = Infinity; for (const e of list) { const k = e.p.distanceToSquared(p); if (k < d) { d = k; b = e; } } return b && { e: b, d: Math.sqrt(d) }; }, cars = () => [...G.ents.values()].filter(e => is(e, 'car') && !e.mount);
function runPaver() {                                                  // host and guests run the same clock; the host's version wins
  let far = 1e9; for (const p of G.players.values()) far = Math.min(far, Math.abs(p.pos.z + G.origin.z - E.z));
  if (G.host) { if (!paver && far < 2350 && !B().dead) spawn('paver', { pos: [0, -40, 0], state: { gift: !!S().trip?.gift } }); if (paver && far > 2700) remove(paver); }
  E.since += STEP; const f = 1 - clamp(E.since / .5); E.front = lerp(E.a, E.b, 1 - f * f * f); if (!paver || far > 2400 || Math.abs(E.z - E.front) > 70) { E.front = E.a = E.b = E.z; } if (!paver) return;
  const e = paver, s = e.state, H = half(); s.k += STEP; s.hush = Math.max(0, s.hush - STEP); s.blink = Math.max(0, s.blink - STEP); e.speed = E.v; e.dist += E.v * STEP; e.work = clamp(e.work + (E.v < 7 ? 1 : -1) * STEP / 5.5);
  const car = get(s.car), rig = e.mesh.userData.rig;
  if (G.host) {
    if (s.mode === 'look' && (s.k > 26 || !car)) next(e, 'work'); if (s.mode === 'look' && s.k > 3 && car && touchPoint(e, car, v) < 6.7 && armAt.distanceTo(v) < .4) next(e, 'dab'); if (s.mode === 'dab' && s.k > 2) finishDab(e, car);
    if (s.mode === 'gift' && s.k > 3.4) { e.mesh.updateMatrixWorld(true); rig.head.localToWorld(v.set(0, -.72, 0)); if (!s.gift) { spawn('amberLamp', { pos: [v.x, v.y, v.z], state: { key: 'trophy' + G.time } }); S().beacon = true; dirty = true; say('latch', v, .7); } s.gift = true; (S().trip ||= {}).gift = true; next(e, 'work'); }
    if ((e.scan = (e.scan || 0) - 1) < 0) { e.scan = 6; let side = 0; for (const c of cars()) { w.copy(c.p).sub(e.p); if (w.z < -46 || w.z > 15 || Math.abs(w.x) > 14) continue; if (c.state.horn && !c.tooted) horn(c); c.tooted = !!c.state.horn; const a = Math.atan2(G.roadX(E.z + w.z + 2) - G.roadX(E.z + w.z - 2), 4), o = (c.p.x + G.origin.x - roadAt(c.p.z + G.origin.z)) * Math.cos(a); side ||= s.side || (o < -1.6 ? 1 : -1); } if (s.mode === 'look' || s.mode === 'dab' || s.mode === 'gift') side = s.side; if (side) e.free = G.time + 4; else if (G.time < (e.free || 0)) side = s.side; if (side !== s.side) { s.side = side; touch(e); } }
  }
  const to = s.side * 3.3, mv = clamp(to - e.off, -1, 1) * Math.min(1.1, .25 + E.v * .3); e.off += mv * STEP; e.veer = damp(e.veer, clamp(mv / Math.max(1.5, E.v)) * .5 * Math.sign(mv || 1), 1.6, STEP);
  pose(e); e.body.setNextKinematicTranslation(e.p); e.body.setNextKinematicRotation(e.q); if (G.host && (e.sent = (e.sent || 0) + 1) % 40 === 0) touch(e);
  const m = G.me; if (!m.seat && !m.dead && far < 30) { w.copy(m.pos).sub(e.p).applyQuaternion(q.copy(e.q).invert()); if (Math.abs(w.x) < 4.3 && w.z > 5.4 && w.z < 8.4 && w.y < 2.4) { v.set(0, 0, 1).applyQuaternion(e.q); m.pos.addScaledVector(v, .02 + E.v * STEP); } }   // it eats scrap, not people
  const was = clock; clock += STEP * clamp(Math.sqrt(E.v / 2.8), .6, 1.7); for (let i = 0; i < 2; i++) { const f = ((clock / BEAT + i * .5) % 1 + 1) % 1, g = ((was / BEAT + i * .5) % 1 + 1) % 1; lift[i] = f < .66 ? smooth(0, .62, f) : f < .7 ? 1 - ((f - .66) / .04) ** 2 : 0; if (f >= .7 && g < .7) thump(e, i); }
}
const next = (e, mode) => { e.state.mode = mode; e.state.k = 0; if (G.host) touch(e); };
function thump(e, i) {
  beat = 1; E.a = E.front; E.b = E.z; E.since = 0; E.step++; throwLight(e); const hv = .55 + .45 * e.work; const [x, z] = A.PAVER.stamp[i], d = e.p.distanceTo(G.camera.position); v.set(x, .1, z).applyQuaternion(e.q).add(e.p); const far = clamp(1 - d / 2300) ** 1.5; w.copy(v).sub(G.camera.position); if (w.length() > 90) w.setLength(90); w.add(G.camera.position); say('paverThump', w.clone(), (.15 + .85 * far) * hv, (i ? .94 : 1) * lerp(1.12, .92, e.work)); shake = Math.max(shake, .045 * hv * clamp(1 - d / 70));
  if (d < 500) for (let j = 0; j < 9; j++) { const a = j / 9 * TAU; puffs.puff(v.x + Math.cos(a) * .6, v.y + .1, v.z + Math.sin(a) * .7, Math.cos(a) * 2.6, .5 + Math.random() * .5, Math.sin(a) * 2.6, 1.6, .5, 2.2, '#c4a077', .38); }
  if (d < 500) { u.set(...A.PAVER.valve).applyQuaternion(e.q).add(e.p); for (let j = 0; j < 4; j++) puffs.puff(u.x, u.y + .3, u.z, Math.random() - .5, 3.5 + j * .8, Math.random() - .5, 1.5, .25, 1.6, '#f4efe6', .5); say('steamPuff', u, .35 * far); }
  if (G.host) crush(e, x, z);
  if (G.host && d < 60) for (const o of G.ents.values()) if (o.body && !o.mount && !o.holder && !o.hang && !o.def.fixed && o.def.mass < 30 && o.p.distanceToSquared(v.set(x, .1, z).applyQuaternion(e.q).add(e.p)) < 90) { const l = o.body.linvel(); if (Math.abs(l.y) < .2) o.body.applyImpulse({ x: 0, y: o.body.mass() * .55, z: 0 }, true); }      // the ground jumps, and what lies on it jumps too
}
// Whatever lies under a stamper when it comes down gets the whole blow, at that very spot: a push into the ground, and the force told to everybody who cares.
const SHOE = 62000; let shoeBox = null;
function crush(e, x, z) {
  shoeBox ||= new G.R.Cuboid(.42, .62, .56); v.set(x, .7, z).applyQuaternion(e.q).add(e.p); const hit = new Map(); G.phys.intersectionsWithShape(v, e.q, shoeBox, c => { const b = c.parent(), o = b?.userData; if (o?.kind && o !== e && b.isDynamic() && !hit.has(o)) hit.set(o, c); return true; });
  for (const [o, c] of hit) { const m = o.body.mass(), J = Math.min(SHOE * STEP, m * 3.2); o.body.applyImpulseAtPoint({ x: 0, y: -J, z: 0 }, v, true); emit('impact', o, SHOE, e, { col: c, otherCol: e.body.collider(0), dir: [0, -1, 0] }); say(is(o, 'car') ? 'crash_big' : 'crash_small', v.clone(), 1, .8); emit('noise', v.clone(), .8, e); }
  for (const p of G.players.values()) if (!p.seat && !p.dead) { w.copy(p.pos).sub(e.p).applyQuaternion(q.copy(e.q).invert()); if (Math.abs(w.x - x) < .6 && Math.abs(w.z - z) < .75 && w.y < 1.9) emit('hurt', p, 60, 'stamper'); }
}
// The machine is a kinematic body: what it overlaps is spat out by the solver at up to 10 m/s. A push may be as strong as it likes, but not faster than the machine.
const spat = new Map();
function noSpit() { const e = paver; if (!G.host || !e?.body) return; for (const c of G.ents.values()) { if (!c.body || c.mount || c === e || c.def.fixed || c.p.distanceToSquared(e.p) > 260 || c.body.isSleeping()) { spat.delete(c.id); continue; } const l = c.body.linvel(), n = Math.hypot(l.x, l.y, l.z), was = spat.get(c.id), cap = Math.max(was ?? n, E.v + 1.5) + .02; let k = 1; if (was !== undefined && n > cap && touching(c, e)) { k = cap / n; c.body.setLinvel({ x: l.x * k, y: l.y * k, z: l.z * k }, true); } spat.set(c.id, n * k); } }
const touching = (a, b) => { let hit = false; for (let i = 0; i < a.body.numColliders() && !hit; i++) for (let j = 0; j < b.body.numColliders() && !hit; j++) G.phys.contactPair(a.body.collider(i), b.body.collider(j), m => { if (m.numContacts()) hit = true; }); return hit; };
// The nearest bit of bodywork to the arm, in machine space; returns the distance from the shoulder.
function touchPoint(e, car, out) { const b = car.box ||= new T.Box3().setFromObject(car.mesh).applyMatrix4(new T.Matrix4().makeTranslation(-car.mesh.position.x, -car.mesh.position.y, -car.mesh.position.z)).getSize(new T.Vector3()); u.set(...A.PAVER.arm).applyQuaternion(e.q).add(e.p); w.copy(u).sub(car.p).applyQuaternion(q.copy(car.q).invert()); const L = clamp(Math.max(b.z, b.x) / 2, 1, 3), W = .72; w.set(clamp(w.x, -W, W), clamp(b.y * .42, .55, 1.0), clamp(w.z, -L * .8, L * .8)); car.dab = w.toArray(); w.applyQuaternion(car.q).add(car.p); const d = w.distanceTo(u); out.copy(w).sub(e.p).applyQuaternion(q.copy(e.q).invert()); out.y += .28; return d; }
export const bodyColour = car => { const s = car?.state || {}, p = s.paint, c = typeof p === 'string' || typeof p === 'number' ? p : p?.c ?? p?.color ?? p?.base ?? '#a5673f'; warm.set(c); return (s.rust || 0) > .6 ? '#8a4526' : '#' + warm.getHexString(); };
function finishDab(e, car) {
  const b = B(), first = !b.reached; b.prev = b.color; b.color = bodyColour(car); b.reached = true; b.dabZ = Math.round(E.z + A.PAVER.brush[2]); dirty = true; if (book) touch(book); if (car) { car.state.goalDab = { at: car.dab, color: A.INK.white }; touch(car); } say('brushDab', e.p, .8); emit('dab', car, b.color); if (first) emit('arrive', b.color); next(e, e.state.gift ? 'work' : 'gift');
}
function horn(car) { if (!paver || !G.host) return; const s = paver.state, c = car?.p ? car : null; if (!c || c.p.distanceTo(paver.p) > PACE.horn + 7 || s.mode !== 'work') return; s.hush = 2; s.blink = 1.2; s.car = is(c, 'car') ? c.id : 0; say('paverAnswer', paver.p, 1); if (s.car) next(paver, 'look'); touch(paver); }
on('horn', (a, b) => horn(a?.def ? a : b?.def ? b : a?.seat ? get(a.seat.to) : get(G.me?.seat?.to)));

function showPaver(dt) {
  const e = paver; spin += dt * TAU / 2; beat = Math.max(0, beat - dt * 3); if (!e) return; const s = e.state, d = e.mesh.position.distanceTo(G.camera.position), night = nightK(), b = B(), rig = e.mesh.userData.rig, car = get(s.car);
  if (s.mode === 'work') u.copy(HOME); else if (s.mode === 'gift') { const p = nearest([...G.players.values()].map(p => ({ p: p.pos })), e.p); u.copy(p ? p.e.p : e.p).sub(e.mesh.position).applyQuaternion(q.copy(e.mesh.quaternion).invert()); u.x = Math.min(u.x, 1.5); const h = Math.hypot(u.x - A.PAVER.arm[0], u.z - A.PAVER.arm[2]), k = Math.min(1, 5.6 / Math.max(.1, h - 1.4)); u.x = A.PAVER.arm[0] + (u.x - A.PAVER.arm[0]) * k; u.z = Math.min(-7.8, A.PAVER.arm[2] + (u.z - A.PAVER.arm[2]) * k); u.y = 1.55; }
  else { const t = car ? touchPoint(e, car, u) : 99; if (t > 6.7) { u.set(clamp(u.x, -3, 3), 2.6 + Math.sin(G.time * 5) * .35, -9.4 + Math.cos(G.time * 5) * .3); } else if (s.mode === 'dab') { u.y += Math.abs(Math.sin(s.k * PI * 1.5)) * .22 - .05; } }
  const kk = 1 - Math.exp(-(s.mode === 'work' ? 1.3 : 3.2) * dt); armAt.lerp(u, kk); const col = b.reached ? b.color : A.INK.white, haze = clamp(.35 + (G.weather.dust || 0) + (G.weather.rain || 0) * .5);
  A.paverPose(e.mesh, { t: G.time, dist: e.dist, lift, night, spin, beat, work: e.work, step: E.step, since: E.since, hit: hitK(), arm: armAt, brush: Math.abs(e.off) < 1.2 ? 1 : 0, colour: col, lazy: d > 260, awake: s.mode === 'work' ? .3 + (s.hush > 0 ? .5 : 0) : 1, eye: .35 + beat * .65, lamp: i => { if (s.blink > 0) return Math.floor(s.blink * 5) % 2; const c = G.time * 1.1 % 1.6 * 4; return smooth(1.1, .0, Math.abs(Math.abs(i - 4) - c)); }, beam: (.12 + night * .5) * (.5 + haze) });
  if (!rig.held) { rig.held = A.beaconModel(.9); rig.held.position.y = -.75; rig.held.traverse(o => { o.raycast = () => {}; }); rig.held.userData.rig.beam.visible = false; rig.head.add(rig.held); } rig.held.visible = s.mode === 'gift' && !s.gift;
  const big = 1 + smooth(150, 700, d) * .8; e.mesh.scale.setScalar(big); rig.beacon.beam.scale.set(1.5 + big * 2 - 2, 1.5 + big * 2 - 2, 1.9 * big * big); e.mesh.updateMatrixWorld(true); const P = (x, y, z) => v.set(x, y, z).applyMatrix4(e.mesh.matrixWorld);
  P(...A.PAVER.mast); w.copy(G.camera.position).sub(v); const face = Math.cos(spin + eulerY(e.mesh) - Math.atan2(w.x, w.z)), dbl = s.blink > 0 ? Math.floor(s.blink * 5) % 2 : 0, fl = Math.max(dbl, .12 + Math.pow(Math.max(0, face), 7)); flare(v.x, v.y, v.z, '#ff9420', fl * lerp(.55, 1.5, night), lerp(1.6, 3.4, night), lerp(5, 11, night) * (.45 + fl * .55)); workLights(e, d, night); shine(v.x, v.y + .6, v.z, (30 + 210 * fl) * (.12 + night), 70);
  for (let i = 0; i < 9; i++) { const c = G.time * 1.1 % 1.6 * 4, k = s.blink > 0 ? Math.floor(s.blink * 5) % 2 : smooth(1.1, 0, Math.abs(Math.abs(i - 4) - c)); P(-3 + i * .75, 3.86, -5.76); flare(v.x, v.y, v.z, '#ff8d1c', k * lerp(.4, .8, night), .9, 3); }
  for (const x of [-2.86, 2.86]) { P(x, 3.2, -5.95); flare(v.x, v.y, v.z, '#ff4a1c', (.3 + beat * .7) * lerp(.3, .8, night), 1.7, 3); } if (night > .05) { for (const [x, y, z] of A.PAVER.eyes) { P(x, y + .42, z + .15); flare(v.x, v.y, v.z, '#ffe3ad', night * .9, 2.6, 5); } for (const x of [-3.2, 3.2]) { P(x, 4.72, -5.7); flare(v.x, v.y, v.z, '#ffe9c4', night * .55, 1.5, 3); } P(1.95, 3.05, -.35); flare(v.x, v.y, v.z, '#ff6a1c', night * .6, 1.8, 2); }
  if ((puffT -= dt) < 0) { puffT = d < 120 ? .05 : .11; const wx = wind().x || 0, wz = wind().z || 0, r = Math.random; if (d < 1500) { P(...A.PAVER.stack); puffs.puff(v.x, v.y, v.z, wx * .3 + r() - .5, 2.6 + r(), wz * .3 + r() - .5, 7, .5, 6.5, '#6b5d52', .3); if (r() < .4) { P(...A.PAVER.stack2); puffs.puff(v.x, v.y, v.z, r() - .5, 2.2, r() - .5, 2.6, .25, 2, '#e9e4da', .4); } }
    if (d < 500) { P((r() - .5) * 8, .3, 6.9 + r() * .6); puffs.puff(v.x, v.y, v.z, (r() - .5) * 2.4, .8 + r(), 1 + r(), 3.2, .7, 3.4, '#c9a273', .34); if (r() < .5) { P((r() < .5 ? -1 : 1) * 3.4, .2, -1.4); puffs.puff(v.x, v.y, v.z, (r() - .5) * 2, .5, (r() - .5) * 2, 2.4, .4, 2.2, '#c9a273', .3); } }
    if (d < 400) for (let i = 0; i < 2; i++) { P((r() - .5) * 7, .15, -7 - r() * 7); puffs.puff(v.x, v.y, v.z, (r() - .5) * .4, .55 + r() * .5, (r() - .5) * .4, 2.6, .4, 1.9, '#efe9dd', .2); } }
}
/* ---------- light thrown at the work: every thump picks new spots ahead, each lamp in its own band of the seam ---------- */
const spots = Array.from({ length: 44 }, () => ({ at: V(), src: 0, kind: 0, on: 0 })), srcAt = Array.from({ length: 7 }, () => V()), RAYCOL = ['#ff6a35', '#ffcf9a', '#ffb03a'], hitK = () => Math.exp(-E.since * 3.2);
function throwLight(e) {
  if (e.work < .3) { for (const s of spots) s.on = 0; return; } const r = Math.random;
  spots.forEach((s, i) => { const k = i < 18 ? 0 : i < 26 ? 1 : i < 36 ? 2 : 3, sd = i % 2 ? 1 : -1, off = [[160, 116], [108, 56], [48, 14], [12, -2]][k], z = E.b + lerp(off[0], off[1], r()), wide = [150, 90, 46, 34][k], u = sd * (k === 0 ? r() * wide : 7 + r() * wide), x = roadAt(z) + u; s.src = k === 0 ? 0 : 1 + (sd > 0 ? 3 : 0) + (k - 1); s.kind = k === 0 || k === 1 ? 0 : k === 2 ? 2 : 1; s.at.set(x, k === 0 ? ground(roadAt(z), z) : ground(x, z), z); s.on = .6 + r() * .4; });
}
function workLights(e, d, night) {
  const k = e.work; rays.mesh.visible = k > .3 && d < 1300; if (!rays.mesh.visible) return; const g = e.mesh.userData.rig, near = smooth(1300, 700, d), hit = hitK(), lum = lerp(.8, 1, night) * near * smooth(.3, 1, k);
  g.lantern.getWorldPosition(srcAt[0]); g.boom.forEach((b, i) => b.hs.forEach((h, j) => h.localToWorld(srcAt[1 + i * 3 + j].set(0, -1.35, 0))));
  spots.forEach((s, i) => { v.copy(s.at); v.x -= G.origin.x; v.z -= G.origin.z; const p = s.on * lum * (.3 + .7 * hit); rays.set(i, srcAt[s.src], v, RAYCOL[s.kind], p); if (i % 2 === 0 && d < 500) flare(v.x, v.y + .3, v.z, RAYCOL[s.kind], p * .55, 2.4, 1.5); }); rays.flush();
  srcAt.forEach((p, i) => flare(p.x, p.y, p.z, i === 0 ? '#ff7a40' : RAYCOL[[0, 2, 1][(i - 1) % 3]], (.55 + .6 * hit) * lerp(.75, 1.2, night) * near, i ? 2.6 : 4.6, 4)); shine(srcAt[0].x, srcAt[0].y - 2, srcAt[0].z, 260 * (.4 + hit) * (.1 + night) * near, 90);
}

/* ---------- things of other modules stand past the edge long before it gets there: hidden, then a drawing, then plaster, then themselves ---------- */
const veils = new Map(); let veiled = false;
function dress(o, st) {                                                // 0 nothing, 1 drawing, 2 plaster, 3 itself
  const was = veils.get(o) ?? 3; if (was === st && st !== 0) return; if (st === 0) { o.visible = false; if (was !== 0) veils.set(o, 0); return; } o.visible = true;
  const m = st === 1 ? M.draft : st === 2 ? M.plaster : null; o.traverse(c => { if (!c.isMesh || c.userData.lamp !== undefined) return; if (c.userData.mat0 === undefined) { if (!m) return; c.userData.mat0 = c.material; c.userData.cast0 = c.castShadow; } if (m) { c.material = m; c.castShadow = st === 2 && c.userData.cast0; } else { c.material = c.userData.mat0; c.castShadow = c.userData.cast0; delete c.userData.mat0; } });
  if (st === 3) veils.delete(o); else veils.set(o, st);
}
const free = e => e.mount || e.holder || e.def.beyond || e.keep || e.thrown || e.kind === 'paver' || e.kind === 'roadbook' || e.kind === 'weather' || e.kind === 'amberLamp' || is(e, 'car') || is(e, 'body') || is(e, 'player') || is(e, 'paver');
const stageAt = (s, x, z) => { if (s > 26) return 3; if (s > 13) return 2; if (s > 4) return 1; for (const p of G.players.values()) if (Math.abs(p.pos.x - x) < 26 && Math.abs(p.pos.z - z) < 26) return 1; return 0; };
function veil() {
  const f = E.front - G.origin.z, on = f - G.camera.position.z < 1500; if (!on) { if (veiled) { for (const o of [...veils.keys()]) dress(o, 3); veiled = false; } return; } veiled = true;
  for (const e of G.ents.values()) { const o = e.mesh; if (free(e)) { if (veils.has(o)) dress(o, 3); continue; } const s = f - e.p.z - (e.id * 7 % 10), st = is(e, 'mob') && s < 26 ? 0 : stageAt(s, e.p.x, e.p.z); if (st < 3 || veils.has(o)) { if (veils.get(o) !== st && st > 0 && (veils.get(o) ?? 3) < st && (e.def.fixed || e.def.scenery)) e.popT = G.time; dress(o, st); } if (e.popT !== undefined) { const t = (G.time - e.popT) / .5; if (t >= 1 || t < 0) { delete e.popT; o.scale.setScalar(1); } else { const p = t - 1; o.scale.setScalar(Math.max(.05, 1 + 2.7 * p * p * p + 1.7 * p * p)); } } }
  for (const o of G.scene.children) if (o.userData.absZ !== undefined) { const st = stageAt(E.front - o.userData.absZ, o.position.x, o.position.z); if (st < 3 || veils.has(o)) dress(o, st); }
  if (G.places?.live) for (const p of G.places.live.values()) if (p.root) { const st = stageAt(E.front - p.z + 4, p.root.position.x, p.root.position.z); if (st < 3 || veils.has(p.root)) dress(p.root, st); }
  if (veils.size > 400) for (const o of veils.keys()) if (!o.parent) veils.delete(o);
}
if (G.host) on('spawn', e => { if (G.host && is(e, 'mob') && !e.def.beyond && G.edge.past(e.p.z + G.origin.z) > -20) strays.push(e); }); const strays = [];      // nobody lives there yet

/* ---------- the numbers every world material reads, and who has crossed ---------- */
const sideOf = new Map(); let noticed = false;
function showEdge() {
  const c = G.camera.position, o = G.origin.z, gap = E.front - o - c.z, b = B(); U.uOn.value = gap < 1500 ? 1 : 0; U.uSkyOn.value = smooth(9000, 5500, gap); U.uBeat.value = Math.min(1e7, E.front - o); U.uHit.value = hitK();
  U.uEnd.value = paver ? paver.mesh.position.z + A.PAVER.chute * Math.cos(eulerY(paver.mesh)) : E.z - o + A.PAVER.chute; U.uDab.value = b.color ? b.dabZ - o : 1e9; if (b.color) U.uLine2.value.set(b.color); G.line.color = b.prev || A.INK.white;
  let i = 0; for (const p of G.players.values()) if (i < 6) U.uWho.value[i++].copy(p.pos); for (; i < 6; i++) U.uWho.value[i].set(0, 0, -1e5);
  for (const p of G.players.values()) { const s = G.edge.past(p.pos.z + o), was = sideOf.get(p.id); if (was === undefined) { sideOf.set(p.id, s > 0); continue; } if (was ? s < -4 : s > 4) { sideOf.set(p.id, !was); emit('edgeCross', p, !was); } } if (!noticed && G.me && Math.abs(G.edge.past(G.me.pos.z + o)) < PACE.notice) { noticed = true; emit('edgeNear'); }
}
const eulerY = m => { eul.setFromQuaternion(m.quaternion); return eul.y; }, nightK = () => clamp(G.weather.night ?? 0);

/* ---------- the blink and the smoke, seen from very far away ---------- */
function horizon(dt) {
  if (B().dead) { smoke.visible = false; return; }
  const c = G.camera.position, z = machineZ() - G.origin.z, x = roadAt(machineZ()) - G.origin.x, dx = x - c.x, dz = z - c.z, D = Math.hypot(dx, dz), k = (c.z + G.origin.z) / 1000, night = nightK(), storm = clamp((G.weather.dust || 0) + (G.weather.rain || 0) * .7), vis = lerp(1, .28, storm), left = machineZ() / 1000 - k; smoke.visible = false; if (left < -1.2) return;
  const F = 1900, near = D < F, close = 1 / (1 + Math.pow(Math.max(0, left - .5) / 7, 1.3)), extra = near ? 0 : (.0022 + .014 * smooth(.2, .98, close)) * smooth(F, F + 9000, D);   // radians above where it would really be
  const ux = near ? dx : dx / D * F, uz = near ? dz : dz / D * F, gy = near ? ground(roadAt(machineZ()), machineZ()) : lerp(c.y - 1.5, ground(roadAt(c.z + G.origin.z + F), c.z + G.origin.z + F), .5), top = gy + (near ? 6.4 : 6.4 * F / D + extra * F), px = lerp(2, 15, close ** 1.6), blink = Math.pow(Math.max(0, Math.cos(spin)), 9);
  if (!paver || D > 420) { const p = blink * vis * smooth(0, .22, close) * Math.max(night, .6 * smooth(.45, .9, close)); flare(c.x + ux, top, c.z + uz, '#ff9a24', p * 1.5, 4, px); flare(c.x + ux, top, c.z + uz, '#ff7a14', (blink * .8 + .12) * p * .0 + (.05 + blink * .22) * night * (.4 + storm * .9) * smooth(.15, .9, close), 60, px * 16); }
  const day = 1 - night * .7, sm = smooth(.24, .5, close) * (.35 + .55 * close); smoke.visible = sm > .01 && D > 260; if (!smoke.visible) return; const h = near ? 340 : F * Math.tan(lerp(.03, .19, smooth(.2, 1, close) ** 1.35)); smoke.position.set(c.x + ux, gy - (near ? -5 : 4), c.z + uz); smoke.rotation.y = Math.atan2(-ux, -uz); smoke.scale.set(h * .9, h, 1); const m = smoke.material.uniforms; m.t.value = G.time; m.power.value = sm * vis * day * (near ? smooth(260, 900, D) : 1); m.bend.value = clamp(-(wind().x || 1) * .12, -.6, .6) || .25; m.under.value.set('#ff7a14').multiplyScalar(blink * night * .9); m.tint.value.set('#473a31').multiplyScalar(lerp(1, .12, night)); const f = G.scene.fog; if (f?.color) m.tint.value.lerp(warm.copy(f.color), near ? .12 : .3);
}

/* ---------- the liner, once it is free, does what it was made for ---------- */
function runLiner(e) { const s = e.state; if (s.free && s.went < 170) { e.speed = damp(e.speed || 0, smooth(1.2, 2.6, e.t = (e.t || 0) + STEP) * smooth(170, 150, s.went) * .9 + .02, 2, STEP); s.went += e.speed * STEP; s.off = Math.min(.95, s.went * .5) * smooth(9, 3, s.went); if (G.host && Math.random() < .03) touch(e); } const z = s.z + s.went, a = turn(z), x = roadAt(z) + s.off * Math.cos(a); e.p.set(x - G.origin.x, ground(x, z) + .01, z - s.off * Math.sin(a) - G.origin.z); e.q.setFromAxisAngle(UP, a + (s.free ? Math.sin(s.went * 1.1) * .03 : 0)); e.body.setNextKinematicTranslation(e.p); e.body.setNextKinematicRotation(e.q); }
function showLiner(e, dt) {
  const s = e.state, r = e.mesh.userData.rig, t = G.time, night = nightK(), heap = e.mesh.children[1]; heap.position.z = 1.08 - s.went; if (s.free) { heap.position.x = -s.off; } const busy = !s.free, done = s.went > 165; r.arm.rotation.x = damp(r.arm.rotation.x, busy ? Math.sin(t * 2.2) * .05 : done ? -.1 : .62, 3, dt); r.lid.rotation.x = damp(r.lid.rotation.x, s.open ? 1.9 : 0, 7, dt); for (const [m, R] of r.spin) m.rotation.x = busy ? Math.sin(t * 3.1) * .06 : s.went / R;
  const p = nearest([...G.players.values()].map(p => ({ p: p.pos })), e.p); v.copy(p.e.p); v.y += .6; const curious = p.d < 7 && (s.free || s.open || Math.sin(t * .4) > .3); if (!curious) v.set(0, .9, 1.1).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); w.copy(v); e.mesh.worldToLocal(w).sub(r.head.position); const yaw = Math.atan2(w.x, w.z), pit = Math.atan2(-w.y, Math.hypot(w.x, w.z)); r.head.rotation.order = 'YXZ'; r.head.rotation.y = damp(r.head.rotation.y, clamp(yaw, -2.6, 2.6), 5, dt); r.head.rotation.x = damp(r.head.rotation.x, pit - PI / 2 + Math.sin(t * 1.7) * .04, 5, dt);
  const b = done ? 1 : .7 + .3 * Math.pow(Math.max(0, Math.sin(t * 3.14)), 6); r.eye.material.color.setRGB(1.3 * b, .72 * b, .2 * b); r.head.getWorldPosition(v); flare(v.x, v.y - .05, v.z, '#ffa030', b * lerp(.25, .8, night), 1.1, 2); shine(v.x, v.y - .2, v.z + .2, 26 * b * night, 14);
  if (busy && (e.drip = (e.drip || 0) - dt) < 0) { e.drip = 1.9; e.mesh.getWorldPosition(v); v.set(0, 1.22, 1.08).applyMatrix4(e.mesh.matrixWorld); puffs.puff(v.x, v.y, v.z, 0, -.3, 0, .5, .05, .06, A.INK.white, 1); say('paintDrip', v, .3, .9 + Math.random() * .2); }
  if (s.free && s.went > 1.2 && !done) { const o = e.lastP ||= v.set(0, 0, .72).applyMatrix4(e.mesh.matrixWorld).clone(); v.set(0, 0, .72).applyMatrix4(e.mesh.matrixWorld); if (v.distanceTo(o) > .3) { const y = z => ground(v.x + G.origin.x, z + G.origin.z) + .016; prints.quad(pa.set(o.x + .07, y(o.z), o.z), pb.set(o.x - .07, y(o.z), o.z), pc.set(v.x + .07, y(v.z), v.z), pd.set(v.x - .07, y(v.z), v.z), A.INK.white, 1, 1, .875, .875, .5, .5); o.copy(v); if (Math.random() < .12) say('linerHum', v, .3); } }
}

/* ---------- the amber lamp: the only trophy ---------- */
const lampRise = [0, .03, 0];
define('amberLamp', { mass: 2.2, hold: .8, ccd: true, tags: ['light', 'keepsake'], state: { on: true }, model: () => A.beaconModel(1), shape: [{ t: 'cyl', r: .12, h: .25, at: [0, .125, 0] }], uses: (e, p, L) => L?.e && is(L.e, 'car') && L.p ? [{ id: 'bolt', key: 'KeyE', icon: 'wrench', hold: .6, arg: null, run: null, ...boltArg(L) }] : [],
  actions: e => e.mount ? [{ id: 'unbolt', key: 'KeyE', icon: 'wrench', hold: 1 }] : [],
  act(e, id, p, arg) { if (id === 'bolt' && arg) { const car = get(arg.to); if (!car) return; const h = G.players.get(e.holder) || p; if (h?.held === e.id) h.held = null; mount(e, car, 'beacon', arg.at, arg.q); say('ratchet', e.p, .8); } if (id === 'unbolt') { const c = get(e.mount?.to); if (!c) return; e.mount = null; e.mesh.getWorldPosition(v); G.scene.add(e.mesh); place(e, v.clone().add(w.set(0, .15, 0)), new T.Quaternion()); e.body.setEnabled(true); touch(e); emit('unmount', e, c, 'beacon'); } } });
function boltArg(L) { const c = L.e, n = L.n ? w.copy(L.n) : w.set(0, 1, 0); c.mesh.updateWorldMatrix(true, false); const at = c.mesh.worldToLocal(v.copy(L.p)).toArray().map(a => +a.toFixed(3)); n.applyQuaternion(q.copy(c.mesh.quaternion).invert()); if (n.y > .5) n.set(0, 1, 0); q.setFromUnitVectors(UP, n.normalize()); return { arg: { to: c.id, at, q: [q.x, q.y, q.z, q.w] } }; }
function showLamp(e) { const r = e.mesh.userData.rig, night = nightK(); r.spin.rotation.y = spin; e.mesh.updateWorldMatrix(true, false); v.setFromMatrixPosition(e.mesh.matrixWorld); v.y += .14; w.copy(G.camera.position).sub(v); e.mesh.getWorldQuaternion(q); u.set(0, 0, 1).applyAxisAngle(UP, spin).applyQuaternion(q); const f = Math.pow(Math.max(0, u.dot(w.normalize())), 6); r.beam.material.uniforms.power.value = e.state.on ? .05 + night * .4 : 0; r.lens.material.emissiveIntensity = .4 + night * .8 + f; if (e.state.on) { flare(v.x, v.y, v.z, '#ff9420', (.15 + f * .85) * lerp(.4, 1.2, night), 1.5, 3); shine(v.x + u.x * .6, v.y + .4, v.z + u.z * .6, (12 + 40 * f) * (.05 + night), 26); } }

/* ---------- the wreck: your best car, exactly where it gave up ---------- */
const ghost = (kind, state) => ({ id: -1, kind, def: G.defs[kind], state: { ...structuredClone(G.defs[kind].state || {}), ...structuredClone(state || {}) }, mount: null, holder: null, body: null, mesh: null, p: V(), q: new T.Quaternion(), p0: V(), q0: new T.Quaternion(), ghost: true });
define('recordWreck', { fixed: true, layer: LAYER.CAR, tags: ['nograb', 'wreck'], state: { car: null, taken: false },
  model(e) { const g = new T.Group(), c = e.state.car; let m = null; try { if (c?.kind && G.defs[c.kind]?.model) { const f = ghost(c.kind, c.state); f.mesh = m = f.def.model(f); for (const p of c.parts || []) if (G.defs[p.kind]?.model) { const h = ghost(p.kind, p.state), k = h.def.model(h); k.position.set(...p.pos); k.quaternion.set(...p.rot); if (k.userData.ent !== undefined) delete k.userData.ent; m.add(k); } } } catch (err) { console.warn('wreck', err.message); m = null; } g.add(m || A.wreckModel(bodyColour(c))); g.updateMatrixWorld(true); g.userData.box = new T.Box3().setFromObject(g); const k = kit(), o = g.userData.box, s = o.getSize(V()); g.children[0].position.y = -o.min.y - .04; g.userData.size = s; g.userData.mid = o.getCenter(V());
    const lens = new T.MeshBasicMaterial({ color: '#ffb040', toneMapped: false }); g.userData.lens = lens; const X = s.x * .36, Z = s.z * .485, Y = clamp(s.y * .4, .4, .9); g.userData.blink = [[X, Y, Z], [-X, Y, Z], [X, Y, -Z], [-X, Y, -Z]]; for (const b of g.userData.blink) { const l = new T.Mesh(new T.SphereGeometry(.055, 10, 8), lens); l.position.set(b[0], b[1], b[2]); l.scale.set(1.2, .8, .6); g.add(l); } k.add(new T.CircleGeometry(1, 20).rotateX(-PI / 2), '#a98a62', 0, .02, 0, 0, 0, 0, [s.x * .8, 1, s.z * .62]); for (let i = 0; i < 6; i++) k.ball(.3 + hash(i, 4) * .3, '#c3a274', (hash(i) - .5) * s.x * 1.2, -.05, (i % 2 ? 1 : -1) * s.z * (.3 + hash(i, 2) * .2), [1.6, .55, 1.3], 10); g.add(k.mesh('matte')); return g; },
  shape(e) { const s = e.mesh.userData.size; return [{ t: 'box', w: s.x * .86, h: s.y * .55, d: s.z * .95, at: [0, s.y * .33, 0] }, { t: 'box', w: s.x * .72, h: s.y * .4, d: s.z * .45, at: [0, s.y * .78, -s.z * .05] }]; },
  actions: e => e.state.taken ? [] : [{ id: 'salvage', key: 'KeyE', icon: 'wrench', hold: 1.6 }],
  act(e, id) { if (id !== 'salvage' || e.state.taken) return; e.state.taken = true; B().salvaged = true; touch(e); if (book) touch(book); say('salvage', e.p, .9); const r = rng(G.seed + 31), parts = (e.state.car?.parts || []).filter(p => G.defs[p.kind]), s = e.mesh.userData.size, at = i => { v.set((i ? -.6 : .6), .8, -s.z / 2 - .8).applyQuaternion(e.q).add(e.p); return [v.x, v.y, v.z]; };
    if (parts.length) { const p = parts[Math.floor(r() * parts.length)], st = structuredClone(p.state || {}); for (const k of ['hp', 'health', 'cond', 'wear', 'life']) if (typeof st[k] === 'number') st[k] = k === 'wear' ? .4 : .6 * (st[k] > 1.5 ? 100 : 1); spawn(p.kind, { pos: at(0), state: st }); } else G.loot?.('parts', V(...at(0)), r);
    const can = Object.values(G.defs).find(d => d.tags.includes('can') && (d.state?.tank?.cap || 0) >= 5 && (d.state.tank.cap || 0) <= 30); if (can) { const f = Object.entries(e.state.car?.state?.tank?.mix || {}).sort((a, b) => b[1] - a[1])[0]?.[0] || 'petrol'; spawn(can.kind, { pos: at(1), state: { tank: { ...structuredClone(can.state.tank), mix: { [f]: 5 } } } }); } } });
function showWreck(e) { const on = G.time * 1.35 % 1 < .5, g = e.mesh.userData, night = nightK(), d = e.p.distanceTo(G.camera.position); g.lens.color.setRGB(on ? 1.8 : .35, on ? .95 : .18, on ? .2 : .04); if (on !== e.lit) { e.lit = on; if (d < 40) say('hazardTick', e.p, .35, on ? 1 : .86); } if (on) { for (const b of g.blink) { v.set(b[0], b[1], b[2] * 1.03).applyMatrix4(e.mesh.matrixWorld); flare(v.x, v.y, v.z, '#ff9420', lerp(.6, 1, night), 1.6, 4); } v.set(0, 1.2, 0).applyMatrix4(e.mesh.matrixWorld); shine(v.x, v.y + .8, v.z, 60 * (.05 + night), 18); } }

/* ---------- the paper strip and the record ---------- */
const run = { roll: [], ink: [], max: 0, km: 0, peak: 0, car: 0, rang: false, bell: 0, start: null }; let strip = null, scroll = 0, sheet = 0, stroke = null, drew = 0;
const rollOf = e => { u.set(1, 0, 0).applyQuaternion(e.q); w.copy(UP).applyQuaternion(e.q); return Math.atan2(u.y, w.y) * DEG; };
const token = e => e.state.trip ||= Math.random().toString(36).slice(2, 9);
function describe(car) { const parts = []; for (const e of G.ents.values()) if (e.mount?.to === car.id && !e.state.key && e.kind !== 'amberLamp') parts.push({ kind: e.kind, slot: e.mount.slot, pos: e.mount.pos.map(a => +a.toFixed(3)), rot: e.mount.rot.map(a => +a.toFixed(4)), state: structuredClone(e.state) }); const s = structuredClone(car.state); delete s.faults; return { kind: car.kind, state: s, parts }; }
function record() {
  const me = G.me, z = me.pos.z + G.origin.z, car = me.seat && get(me.seat.to); if (run.start === null) run.start = run.max = z; if (car && is(car, 'car')) { run.car = car.id; if (G.host) token(car); } const c = get(run.car), roll = car ? rollOf(car) : 0; if (Math.abs(roll) >= Math.abs(run.peak)) run.peak = roll; run.now = roll; const i = Math.floor(z / 100);
  if (i !== run.i) { if (run.i !== undefined && i > run.i) { run.roll[i] = Math.round(run.peak); for (let j = i - 1; j >= 0 && run.roll[j] === undefined; j--) run.roll[j] = null; } run.i = i; run.peak = 0; if (z > run.max) { run.max = z; const s = S(), km = +(z / 1000).toFixed(2); if (km > (s.best?.km || 0) && km > .4) { s.best = { km, token: c?.state.trip || null, ...(c ? describe(c) : { kind: null, state: { paint: '#a5673f' }, parts: [] }), roll: run.roll, ink: run.ink }; dirty = true; } } }
  const old = B().old; if (old && !run.rang && run.start < old.km * 1000 && z > old.km * 1000) { run.rang = true; run.bell = 1; say('stripBell', strip ? strip.getWorldPosition(v).clone() : me.pos, .8); emit('record', old.km); }
}
function showStrip(dt) {
  const me = G.me, car = me.seat && get(me.seat.to); if (car && is(car, 'car') && strip?.userData.car !== car.id) { strip ||= A.stripModel(); strip.userData.car = car.id; const seat = car.def.seats(car)[0].at, S0 = car.def.strip || G.cars?.[car.state.body]?.strip; if (S0) { strip.position.set(...S0.at); strip.rotation.set(...(S0.rot || [0, 0, 0])); } else { strip.position.set(0, seat[1] - .36, seat[2] + .74); strip.rotation.set(.3, 0, 0); } car.mesh.add(strip); }
  if (!strip?.parent) { strip && car && (strip.userData.car = 0); return; } const r = strip.userData.rig, L = me.look, on = L?.zone === 'strip' && L.uv, z = me.pos.z + G.origin.z, PEN = .62; run.bell = Math.max(0, run.bell - dt * .8); r.bell.rotation.z = Math.sin(G.time * 34) * run.bell * .5; if (strip.getWorldPosition(v).distanceToSquared(G.camera.position) > 16) return;
  if (on && G.input?.held('Mouse0')) { const m = z + scroll + (L.uv.y - (1 - PEN)) * A.PAPER.h / A.PAPER.PER, x = L.uv.x; if (!stroke) run.ink.push(stroke = []); const n = stroke.length; if (!n || Math.hypot((stroke[n - 2] - m) / 900, stroke[n - 1] - x) > .008) { stroke.push(+m.toFixed(1), +x.toFixed(3)); drew++; say('pencil', v, .25, .9 + Math.random() * .2); if (run.ink.reduce((a, s) => a + s.length, 0) > 3200) run.ink.shift(); sheet = 0; } } else { stroke = null; if (!on) scroll = damp(scroll, 0, 5, dt); }
  if ((sheet -= dt) < 0) { sheet = Math.abs(scroll) > 2 ? .04 : .16; const o = B().old; A.drawPaper(r, { m: z, scroll, old: o?.roll || [], roll: run.roll, ink: [...(o?.ink || []), ...run.ink], best: o ? o.km * 1000 : 0, now: run.now || 0 }); }
}

/* ---------- waking up again: only if no other module took care of it ---------- */
const down = new Map();
G.rescue = { owner: null, depot: null, delay: 4,                       // set owner to take over; set depot = { x, z } (absolute) whenever a depot is passed
  spot(p = G.me) { const z = Math.max(8, (this.depot?.z ?? p.pos.z + G.origin.z) - 6); return beside(z, half() + 1.6, V()); },
  car(pos, yaw) { if (G.freeCar) return G.freeCar(pos, yaw); if (G.spawnCar) return G.spawnCar('pip', { pos: [pos.x, pos.y + .1, pos.z], yaw, wear: .8 }); const k = Object.values(G.defs).filter(d => d.tags.includes('car') && d.state).sort((a, b) => a.mass - b.mass)[0]; return k ? spawn(k.kind, { pos: [pos.x, pos.y + 1, pos.z], rot: tilt(0, yaw, 0), state: { rust: .9, dirt: .8 } }) : null; },
  wake(p = G.me) { const s = this.spot(p); if (p.seat) stand(p); p.held && (get(p.held).holder = null, p.held = null); p.vel.set(0, 0, 0); p.pos.set(s.x, s.y + 1.1, s.z); p.body?.setTranslation(p.pos, true); p.hp = 70; for (const n of ['food', 'water', 'rest']) p.needs[n] = Math.max(p.needs[n], 55); const z = s.z + G.origin.z + 7, c = beside(z, half() * .5, V()); const got = cars().some(e => e.p.distanceTo(p.pos) < 60 && !(e.state.dead)); if (!got) this.car(c, turn(z)); down.delete(p.id); emit('wake', p); } };
on('death', p => { if (G.host && !down.has(p.id)) down.set(p.id, G.time + G.rescue.delay); if (p === G.me) G.hud.flash?.('dark', 1); });

/* ---------- the systems ---------- */
G.goal = { state: S, run, hello: () => ({ km: S().best?.km || 0, color: friendColour(G.me) }), friend(id, d) { const b = B(), km = clamp(+d?.km || 0, 0, 5000), color = /^#[0-9a-f]{6}$/i.test(d?.color) ? d.color : LIDS[0]; b.friends = b.friends.filter(f => f.id !== String(id)).slice(-7); b.friends.push({ id: String(id), km, color }); if (book) touch(book); }, get paver() { return paver; }, bodyColour, wipe() { G.save.goal = blank(); dirty = true; keep(); } };
const MARKS = [1, 3, 6, 10, 15, 20, 30, 40, 50, 60, 80, 100, 120, 150], seen = new Set(); let startKm = null;
if (__TEST__) { const n = query.get('km'); if (n && !G.warp) { startKm = Number(n); system({ name: 'goalStart', order: -100, init() { G.origin.z = startKm * 1000; } }); } G.goalArt = A; G.edgeTest = E; }

system({ name: 'goalMove', order: 5, frame(dt, a) {                    // before the player looks around: machines glide between steps, unless you stand on them
  for (const e of G.ents.values()) if (e.kind === 'paver' || e.kind === 'liner') { const me = G.me, on = me && !me.seat && e.p.distanceToSquared(me.pos) < 120 && me.pos.y - e.p.y > 1.2; e.mesh.position.lerpVectors(e.p0, e.p, on ? 1 : a); e.mesh.quaternion.slerpQuaternions(e.q0, e.q, on ? 1 : a); }
  if (G.me?.look?.zone === 'strip' && G.input.wheel) { scroll = clamp(scroll - G.input.wheel * 90, -4e5, 900); G.input.wheel = 0; sheet = 0; } } });
system({ name: 'goal', order: 60,
  init() {
    puffs = A.makePuffs(); flares = A.makeFlares(); prints = A.makePrints(); feet = A.makeFeet(); smoke = A.makeSmoke(); lamp = new T.PointLight('#ff9a2e', 0, 40, 1.7); lamp.position.y = -50; rays = A.makeRays();
    root.add(prints.mesh, feet.mesh); G.scene.add(root, rays.mesh, puffs.mesh, flares.mesh, smoke, lamp);
  },
  fixed() {
    if (!G.me) return; const k = (G.me.pos.z + G.origin.z) / 1000; if (G.host && !book) spawn('roadbook', { state: { ...fresh() } }); if (!book && !G.host) return; const n = this.n = (this.n || 0) + 1; if (n % 6 === 0) stream(k * 1000);
    for (const e of G.ents.values()) if (e.kind === 'liner') runLiner(e); runEdge(); runPaver(); while (strays.length) { const e = strays.pop(); if (!e.gone) remove(e); } if (G.host) { drums(); for (const [id, t] of down) { const p = G.players.get(id); if (!p || p.hp > 0) down.delete(id); else if (G.time > t && !G.rescue.owner) G.rescue.wake(p); } } record(); if (n % 300 === 0) keep();
    for (const m of MARKS) if (!seen.has(m) && k >= m) { seen.add(m); if (run.start < m * 1000) emit('milestone', m); }
    if (k >= 3 && (chimeT -= STEP) < 0) { chimeT = 12; const c = G.line.chime(k); emit('chime', c); const e = nearest(cars(), G.me.pos), loud = e && e.d < 45 && (e.e.state.on || e.e.state.running); const gap = behind(k); if (gap < 4000 && gap > 0 && !loud) { v.set(roadAt(k * 1000 + 400) - G.origin.x, G.me.pos.y + 8, G.me.pos.z + 400).sub(G.me.pos).setLength(60).add(G.me.pos); say('chimeFour', v.clone(), .25 + .4 * smooth(4000, 400, gap)); } }
  },
  after() { noSpit(); },
  frame(dt) {
    if (!G.me || !puffs) return; const k = (G.camera.position.z + G.origin.z) / 1000, night = nightK(), px = G.renderer.domElement.height * G.camera.projectionMatrix.elements[5] / 2; puffs.mat.uniforms.px.value = flares.mat.uniforms.px.value = rays.mat.uniforms.px.value = px; puffs.mat.uniforms.lit.value = lerp(1.05, .1, night); best.p = 0; best.power = 0;
    showPaver(dt); horizon(dt); if (!paver) rays.mesh.visible = false; showEdge(); veil(); tyres(dt); showStrip(dt);
    for (const e of G.ents.values()) { const n = e.kind; if (n === 'liner') showLiner(e, dt); else if (n === 'amberLamp') showLamp(e); else if (n === 'recordWreck') showWreck(e); else if (n === 'lidPost') relid(e); else if (n === 'paintDrum') { const p = e.state.paint > 0, m = e.mesh.getObjectByName('paint'); if (m) m.visible = p; if (e.spill || (e.full && !p)) { e.spill = 0; const x = e.p.x, z = e.p.z, y = ground(x + G.origin.x, z + G.origin.z) + .02; for (let i = 0; i < 9; i++) { const a = i * 2.4, r = Math.sqrt(i) * .24, s = .5 - i * .03, X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r; prints.quad(pa.set(X + s, y, Z), pb.set(X, y, Z - s), pc.set(X, y, Z + s), pd.set(X - s, y, Z), A.INK.white, 1, 1, .875, .875, .5, .5); puffs.puff(x, y + .2, z, Math.cos(a) * 1.6, 1.6, Math.sin(a) * 1.6, .7, .1, .4, A.INK.white, .8); } say('paintSpill', e.p, .8); } e.full = p; } if (e.state.goalDab && !e.dabbed) { e.dabbed = new T.Mesh(new T.SphereGeometry(.17, 14, 8), new T.MeshStandardMaterial({ color: e.state.goalDab.color, roughness: .3 })); e.dabbed.scale.set(1, .16, 1.15); e.dabbed.raycast = () => {}; const at = e.state.goalDab.at; e.dabbed.position.set(at[0], at[1] + .02, at[2]); e.mesh.add(e.dabbed); } }
    const wet = G.line.wet(k); if (wet > .9 && Math.random() < dt * 16) { const r = Math.random, z = G.camera.position.z + G.origin.z + (r() - .15) * 90; beside(z, (r() - .5) * half() * 1.8, v); puffs.puff(v.x, v.y + .1, v.z, (r() - .5) * .3, .35 + r() * .5, (r() - .5) * .3, 4.5, .5, 2.8, '#f0eade', .16); }
    puffs.tick(dt, wind().x || 0, wind().z || 0); flares.flush(); prints.flush(); if (best.power > 0) { lamp.color.set('#ff9a2e'); lamp.position.set(best.x, best.y, best.z); lamp.intensity = best.power; lamp.distance = best.dist; } else if (G.spareLamp) { lamp.color.set('#ffcc98'); lamp.position.copy(G.spareLamp.p); lamp.intensity = G.spareLamp.power; lamp.distance = G.spareLamp.far; } else lamp.intensity = 0;
    if (shake > .0004) { G.camera.position.y += Math.sin(G.time * 70) * shake; shake *= Math.exp(-9 * dt); }
  } });
on('rebase', (dx, dz) => { for (const g of cells.values()) { g.position.x -= dx; g.position.z -= dz; } puffs.shift(dx, dz); prints.shift(dx, dz); feet.shift(dx, dz); for (const t of wheels.values()) { t.x -= dx; t.z -= dz; } for (const f of steps.values()) { f.x -= dx; f.z -= dz; } for (const e of G.ents.values()) if (e.lastP) { e.lastP.x -= dx; e.lastP.z -= dz; } });
on('ready', () => { if (startKm !== null && G.me) { const z = G.origin.z, x = G.roadX(z); if (Math.abs(x - G.origin.x) > 1) G.origin.x = Math.round(x / 256) * 256; G.me.pos.set(x - G.origin.x + 2.6, ground(x + 2.6, z) + 1.2, 0); G.me.body.setTranslation(G.me.pos, true); } });
