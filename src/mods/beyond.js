// Past the machine. Four kilometres into what has not been made yet the road begins to climb into the sky, closes overhead, and you are inside the coil it was all unwound from.
// Nothing here changes how anything drives: the ground is the ground the world would have had, a wide shoulder and lids over broken bridges are the only help. Nothing is said in words.
import * as T from 'three';
import { G, STEP, LAYER, system, define, on, emit, spawn, remove, get, touch, is, near as around, mounted } from '../core.js';
import { sit } from '../player.js';
import { input } from '../input.js';
import { SCAR } from '../art/hands.js';
import { clamp, lerp, smooth, damp, rng, hash, kit, group, PI, TAU } from '../lib.js';
import { hush as dustless } from '../look.js';
import * as A from '../art/beyond.js';
import { moan } from './lastmachine.js';                                // what you hear and feel of it
import { U } from '../art/nature.js';

const { abs, min, max, floor, round, sin, cos, sqrt } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), B = A.B, v = V(), w = V(), q0 = new T.Quaternion(), q1 = new T.Quaternion();
/* q = metres into the coil's own road. 0 begins 3.6 km past the place where the machine was blown up. As long as it lives there is no coil: out there is nothing but road, and the machine can go on as far as it likes */
export const PLAN = { start: 3600, core: 4000, curl: [-600, 1350], big: 420, small: 175, tighten: [2300, 3850], odd: [[1500, 2600], [3600, 4900], [6000, 7400]], agePerSec: 8, ageMax: 1600 };
const CELL = 100, CAP = 1000, INK = { scrub: '#d99a52', salt: '#efe6d6', scrap: '#a9603c', orchard: '#93ad4c', canyon: '#cf5a3b', marsh: '#4c8a70', solar: '#e0b040', snow: '#bcd8f2', glass: '#3fb8a6', lava: '#ff6a2a', seabed: '#e2cfa0', burnt: '#8d8681', forest: '#4f8a3a' };

/* ---------- memory: G.save.beyond belongs to this trip, the browser keeps what passes from trip to trip ---------- */
const KEY = 'pepi-drive.beyond', S = () => { G.save ||= {}; const b = G.save.beyond ||= {}; b.cells ||= []; b.ev ||= []; b.odd ||= [0, 0, 0]; b.done ||= [0, 0, 0]; b.inside ||= 0; return b; };
const keepsake = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } }, keep = o => { try { localStorage.setItem(KEY, JSON.stringify({ ...keepsake(), ...o })); } catch { /* private window */ } };
const absZ = p => p.z + G.origin.z, alive = () => [...G.players.values()].filter(p => !p.dead), roadY = z => G.road?.y ? G.road.y(z) : G.height(G.roadX(z), z), say = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch);
const oddAt = j => { const r = rng((G.seed || 1) * 7 + 311 * (j + 1)), [a, b] = PLAN.odd[j]; r(); return round(lerp(a, b, r())); };

/* ---------- the host's version, seen by every guest ---------- */
let book = null; define('beyondbook', { nosave: true, tags: ['nograb'], state: { z0: null, trip: null, ev: [], odd: [0, 0, 0], done: [0, 0, 0], palm: null, drop: null, wake: 0, seed: 0 }, spawned(e) { if (book && book !== e && G.host) remove(book); book = e; }, removed(e) { if (book === e) book = null; } });
const st = () => book?.state, qOf = z => { const s = st(); return s?.z0 == null ? -1e6 : z - s.z0 - PLAN.start; }, zOf = q => st().z0 + PLAN.start + q;

/* =====================================================================================================================
   THE TRIP, WRITTEN DOWN: one row per 100 m [sideways dm, light 0..9, seconds stood still], and what happened: [metre, kind, side]
   ===================================================================================================================== */
let recAt = 0, bookAt = 0, tripN = 0;
const note = (z, kind) => { if (!G.host || G.edge?.past(z) > 50 || z < 0) return; const e = S().ev, l = e[e.length - 1]; if (e.some(x => x[1] === kind && abs(x[0] - z) < 60)) return; e.push([round(z), kind, l && l[2] > 0 ? -1 : 1]); if (e.length > 180) e.splice(e.findIndex(x => x[1] === 0) + 1 || 1, 1); };
function record() {
  if (G.time < recAt) return; recAt = G.time + 1; const p = G.me; if (!p || p.dead || G.edge?.past(absZ(p.pos)) > 0) return; const z = absZ(p.pos), i = floor(z / CELL), b = S(); if (i < 0 || i >= CAP) return;
  const car = p.seat && get(p.seat.to), l = car?.body?.linvel(), sp = l ? Math.hypot(l.x, l.z) : Math.hypot(p.vel.x, p.vel.z), c = b.cells[i] ||= [0, 0, 0], off = clamp(p.pos.x + G.origin.x - G.roadX(z), -12, 12); c[0] = round(c[0] ? (c[0] + off * 10) / 2 : off * 10) || 1; c[1] = round((1 - clamp(G.weather.night || 0)) * 9); if (sp < .6) { c[2]++; if (c[2] === 25) note(z, 0); } for (let k = 0; k < i; k++) if (b.cells[k] === undefined) b.cells[k] = 0;
}
on('crash', (e, speed) => { if (speed > 6 && e?.def?.parts) note(absZ(e.p), 1); }); on('tear', (part, to) => { if (to?.def?.parts) note(absZ(to.p), 1); }); on('death', p => note(absZ(p.pos), 2));

let texKey = ''; const tripKey = () => { const s = st(); return s.z0 + '/' + (s.trip || S().cells).length + '/' + s.ev.length; }; function writeTrip() {                                    // the picture the coil is made of; past your own trip lie the roads of others, paler
  const t = st()?.trip || S().cells, n = 640, d = new Uint8Array(n * 2 * 4), c = new T.Color(); for (let i = 0; i < n; i++) { const x = t[i], h = hash(i >> 1, 5, G.seed), id = G.biome?.((i + .5) * CELL)?.id, k = x ? 1 : i < t.length ? .75 : .62; c.set(INK[id] || INK.scrub).convertLinearToSRGB(); const j = .84 + h * .28; d[i * 4] = clamp(c.r * j * k) * 255; d[i * 4 + 1] = clamp(c.g * j * k) * 255; d[i * 4 + 2] = clamp(c.b * j * k) * 255; d[i * 4 + 3] = 255;
    const o = (n + i) * 4; d[o] = (x ? x[1] / 9 : .25 + .75 * hash(i >> 3, 9, G.seed)) * 255; d[o + 1] = clamp(.5 + (x ? x[0] / 10 : sin(i * .7) * 2 + sin(i * .23) * 3) / 24) * 255; d[o + 2] = x ? clamp(x[2] / 60) * 255 : 0; d[o + 3] = x ? 255 : 90; }
  B.uTrip.value?.dispose(); const x = new T.DataTexture(d, n, 2); x.magFilter = x.minFilter = T.LinearFilter; x.needsUpdate = true; B.uTrip.value = x; B.uTripN.value = n; texKey = tripKey();
  const C = A.CELLS, ev = st()?.ev?.length ? st().ev : S().ev, list = []; for (const [s, kind, side] of ev) for (const g of [side, -side]) list.push([s, g, [20, 23, 22][kind], kind === 2 ? g * .5 : hash(s, 3) * 6, [C.ring, C.hole, C.fig][kind], [1.3, 1.5, 2][kind], [1, .8, 0][kind], 0]);
  for (let j = 0; j < 3; j++) for (const g of [-1, 1]) list.push([oddAt(j), g, 15, 0, [C.ring, C.hole, C.palm][j], 1.6, 1, 1]); show.marks.set(list);
}

/* =====================================================================================================================
   THE ROAD OF THE COIL: a level shoulder, lids over bridges with missing slabs, the last machine, the three warm patches
   ===================================================================================================================== */
let laid = null; const lids = [];
function lay(z0 = st()?.z0) {                                                       // the same on every machine, worked out from z0 alone
  if (laid === (z0 ?? null)) return; laid = z0 ?? null; const zOf = q => z0 + PLAN.start + q; for (const b of lids.splice(0)) G.phys.removeRigidBody(b); if (G.flat) for (let i = G.flat.length - 1; i >= 0; i--) if (G.flat[i].roll) G.flat.splice(i, 1); if (z0 == null) return;
  for (let q = -60; q <= PLAN.core + 140; q += 22) { const z = zOf(q); G.flat?.push({ x: G.roadX(z), z, r: q > PLAN.core - 80 ? 46 : 25, y: roadY(z) - .04, sink: .04, soft: 16, roll: true }); }
  const seen = new Set(); for (let q = 0; q <= PLAN.core + 100; q += 128) { const f = G.road?.feature?.(zOf(q)); if (f?.t !== 'bridge' || seen.has(f)) continue; seen.add(f); for (let z = f.z - f.hw - 1; z < f.z + f.hw + 1; z += 4) { const y = roadY(z + 2), dy = roadY(z + 4) - roadY(z), dx = G.roadX(z + 4) - G.roadX(z), b = G.phys.createRigidBody(G.R.RigidBodyDesc.fixed().setTranslation(G.roadX(z + 2) - G.origin.x, y - .27, z + 2 - G.origin.z)); q0.setFromEuler(new T.Euler(-Math.atan2(dy, 4), Math.atan2(dx, 4), 0, 'YXZ')); b.setRotation(q0, false); G.phys.createCollider(G.R.ColliderDesc.cuboid(13, .25, 2.05).setFriction(.8).setCollisionGroups(((LAYER.GROUND << 16) | 0xffff) >>> 0), b); lids.push(b); } }
}
const onRoad = (q, side = 0, up = 0) => { const z = zOf(q), a = Math.atan2(G.roadX(z + 2) - G.roadX(z - 2), 4), x = G.roadX(z) + side * cos(a); return [x - G.origin.x, roadY(z) + up, z - side * sin(a) - G.origin.z]; };

const LIFT = 52, HOLD = 5.5; let machine = null, back = null; const lift = () => { const s = st(), t = s?.wake ? G.time - s.wake : 0; return t > 0 ? LIFT * smooth(6, 17, t) : 0; };
define('lastmachine', { fixed: true, nosave: true, beyond: true, mass: 1, tags: ['nograb', 'notug'], layer: LAYER.GROUND, shape: A.M2.shape, model: () => A.machineModel(), seats: () => { const l = lift(); return [{ at: [A.M2.seat[0], A.M2.seat[1] + l, A.M2.seat[2]], out: l > .3 ? [0, A.M2.seat[1] + l + .3, A.M2.seat[2] - 1] : A.M2.out }]; },
  spawned(e) { machine = e; }, removed(e) { if (machine === e) machine = null; } });
define('oddpatch', { fixed: true, nosave: true, beyond: true, tags: ['nograb', 'notug'], state: { j: 0 }, layer: LAYER.GROUND, hits: LAYER.SENSOR, shape: e => [{ t: 'cyl', r: [2.4, 1.6, 1.5][e.state.j], h: .1, at: [0, .02, 0] }], model: e => { const m = A.momentModel(e.state.j); if (e.state.j === 1) m.userData.item = null; return m; },
  actions(e) { return e.state.j === 2 && !st()?.done[2] ? [{ id: 'palm', key: 'KeyE', icon: 'hand' }] : []; }, act(e, id) { if (id === 'palm') finish(2, e); } });
on('sit', (p, e) => { if (G.host && e === machine && st() && !st().wake) { st().wake = G.time + HOLD; touch(book); } });        // sitting down is enough: it takes you, and then it starts
on('stand', (p, e) => { if (G.host && e === machine && st()?.wake && !ended && !p.dead) back = [p, e]; });      // nobody gets off a machine that is rising
function finish(j, e) { const s = st(); if (!s || s.done[j]) return; s.done[j] = 1; S().done[j] = 1; touch(book); }
const patches = [null, null, null];
/* the long body: ribs over the last six hundred metres, a spine and two sinews that hold them together, and a tail. It moves as a snake does, very slowly: a wave runs from the machine to the tip. Only something to look at */
const RIBS = 26, TAIL = 16, PER = 4, SNAKE = { every: 38, waves: 1.9, wide: 6.4 }, pose = new T.Object3D(), turn = new T.Quaternion(), YY = V(0, 1, 0), push = new T.Matrix4(); let way = null;
const unway = () => { if (way) { G.scene.remove(way.g); way.g.traverse(o => o.geometry?.dispose()); } way = null; }, knit = (P, L) => { const n = P.length - 1; for (let i = 0; i < L.length; i++) { const k = min(n - 1, floor(i / PER)), f = i / PER - k, a = P[max(0, k - 1)], b = P[k], c = P[k + 1], d = P[min(n, k + 2)]; for (const e of ['x', 'y', 'z']) L[i][e] = .5 * (2 * b[e] + (c[e] - a[e]) * f + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * f * f + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * f * f * f); } return L; };
function weave() {                                                     // where everything stands when nothing moves
  const g = new T.Group(), S = []; for (let i = 0; i <= TAIL + (RIBS - 1) * PER; i++) { const n = i < TAIL ? i / TAIL - 1 : (i - TAIL) / ((RIBS - 1) * PER), q = PLAN.core - 660 + (n < 0 ? 95 * n : 622 * Math.pow(n, .94)), a = onRoad(q - 4), b = onRoad(q + 4), z = zOf(q), j = i - TAIL; S.push({ n, z, x: G.roadX(z), y: roadY(z), q: new T.Quaternion().setFromAxisAngle(YY, Math.atan2(b[0] - a[0], b[2] - a[2])), rib: j >= 0 && j % PER === 0 ? A.rib(n, j / PER) : null, gap: sin(PI * (((j % PER) + PER) % PER) / PER), p: [V(), V(), V()] }); }
  for (const s of S) if (s.rib) g.add(s.rib); const nu = (S.length - 1) * PER, line = n => Array.from({ length: n + 1 }, () => V()), ropes = [12, 6, 6].map(v => A.cord(nu, v)), fork = [-1, 1].map(s => ({ s, r: A.cord(6 * PER, 10), P: line(6), L: line(6 * PER) })), sides = [-1, 1].map(s => ({ s, r: A.cord(3 * PER, 6), P: line(3), L: line(3 * PER) })); for (const r of [...ropes, ...fork.map(f => f.r), ...sides.map(f => f.r)]) g.add(r.m); G.scene.add(g); return { g, S, ropes, L: [0, 1, 2].map(() => line(nu)), fork, sides, n: A.look.n };
}
function trail() {
  if (way && way.n !== A.look.n || !machine) unway(); if (!machine || !A.LOOKS[A.look.n].ribs) return; way ||= weave(); const { S, ropes, L } = way, t = G.time % (SNAKE.every * 100); let from = 1e9, to = -1;
  S.forEach((s, i) => {
    const n = s.n, ph = TAU * (t / SNAKE.every + n * SNAKE.waves), wide = SNAKE.wide * smooth(1, .7, n), off = wide * sin(ph), H = A.tall(n), foot = n < 0 ? 1 : .5, up = 1 + .035 * sin(G.time * TAU / 9.5 - (RIBS - 1) * (1 - n) * .42); pose.userData.bent = true; A.bendMesh(pose, s.x - G.origin.x, s.y, s.z - G.origin.z, s.q); const gone = pose.position.y < -3000; if (s.rib) s.rib.visible = !gone; if (gone) return; from = min(from, i); to = max(to, i);
    pose.position.add(v.set(off * foot, 0, 0).applyQuaternion(pose.quaternion)); pose.quaternion.multiply(turn.setFromAxisAngle(YY, Math.atan(wide * cos(ph) * TAU * SNAKE.waves / 622)));      // the feet stay on the ground: a rib leans by being pushed over, not by turning
    const lean = n < 0 ? 0 : off * .5 / H;
    if (s.rib) { s.rib.matrixAutoUpdate = false; s.rib.matrix.compose(pose.position, pose.quaternion, v.set(1 + (1 - up) * .4, up, 1)).multiply(push.set(1, lean, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)); s.rib.matrixWorldNeedsUpdate = true; }
    [PI / 2, PI * .22, PI * .78].forEach((a, k) => { A.hoop(n, a, s.p[k]); s.p[k].y = s.p[k].y * up + (k ? -1.5 * s.gap : .3) * A.thick(n); s.p[k].x += lean * s.p[k].y; s.p[k].applyQuaternion(pose.quaternion).add(pose.position); });
  });
  way.g.visible = to >= 0; if (to < 0) return; ropes.forEach((r, k) => { r.draw(knit(S.map((s, i) => S[clamp(i, from, to)].p[k]), L[k]), (i, a) => { const c = i / PER; if (c < from || c > to) return 0; const n = c < TAIL ? c / TAIL - 1 : (c - TAIL) / ((RIBS - 1) * PER), th = A.thick(n); if (k) return th * .30; const bone = .5 + .5 * cos(i * PI / 2); return th * (.62 + .40 * bone + (a < PI ? 1.5 * bone * sin(a) ** 9 : 0)); }); });      // vertebrae with a thorn each
  /* where it enters the shell it parts, one half on each side of the seat that will rise there */
  const near = to === S.length - 1; for (const f of [...way.fork, ...way.sides]) { f.r.m.visible = near; if (!near) continue; const main = f.P.length > 4, e = S[S.length - 1].p, b = S[S.length - 2].p, M = machine.mesh.matrixWorld, k = main ? 0 : f.s > 0 ? 1 : 2; if (main) { f.P[0].copy(b[0]); f.P[1].copy(e[0]); [[4.6, 38.5, -34], [7.4, 40, -21], [7, 43.5, -9], [4.5, 47.5, 1], [2, 48, 10]].forEach(([x, y, z], i) => f.P[i + 2].set(x * f.s, y, z).applyMatrix4(M)); } else { f.P[0].copy(b[k]); f.P[1].copy(e[k]); f.P[2].set(20 * f.s, 26, -20).applyMatrix4(M); f.P[3].set(15 * f.s, 27, -6).applyMatrix4(M); } f.r.draw(knit(f.P, f.L), i => main ? 1.25 + .35 * cos(i * PI / 2) + .05 * i : .55); }
}
/* the spine: the same idea, short and out of both ends (art/spine.js). It breathes; once the machine is awake a wave runs through it, away from the body in both directions */
let back2 = null; const unback = () => { if (back2) { G.scene.remove(back2.g); back2.g.traverse(o => o.geometry?.dispose()); } back2 = null; }, tilt = new T.Quaternion(), XX = V(1, 0, 0), ONE = V(1, 1, 1), WAVE = { every: 6.4, fast: 46 };
function raise() {
  const g = new T.Group(), m = A.skin(1), all = A.bones().map(b => { const q = PLAN.core + b.d, a = onRoad(q - 4), c = onRoad(q + 4), z = zOf(q), o = A.bone(b, m); g.add(o); return { ...b, o, z, x: G.roadX(z), y: roadY(z), q: new T.Quaternion().setFromAxisAngle(YY, Math.atan2(c[0] - a[0], c[2] - a[2])), top: V() }; }), ends = [-1, 1].map(side => { const s = A.spines(m, side); g.add(s.g); return { side, s, whole: all.filter(b => b.side === side && b.part === 1) }; }); G.scene.add(g); return { g, all, ends, n: A.look.n, m: machine };
}
function spine(t) {
  if (back2 && (back2.n !== A.look.n || back2.m !== machine)) unback(); if (!machine || !A.LOOKS[A.look.n].spine) return; back2 ||= raise(); const M = machine.mesh.matrixWorld;
  for (const b of back2.all) {
    const o = b.o, far = b.side < 0 ? A.FRONT - b.d : b.d - A.BACK, on = max(0, t - 5.5), w = on > 0 ? Math.exp(-((((on - far / WAVE.fast) % WAVE.every + WAVE.every) % WAVE.every - 1) ** 2) * 2.2) * smooth(far / WAVE.fast, far / WAVE.fast + .5, on) : 0, up = 1 + .018 * sin(G.time * TAU / 9.5 - far * .012) + .075 * w;
    o.userData.bent = true; A.bendMesh(o, b.x - G.origin.x, b.y, b.z - G.origin.z, b.q); o.visible = o.position.y > -3000; o.quaternion.multiply(tilt.setFromAxisAngle(XX, (.012 * sin(G.time * .4 + far * .05) + .13 * w) * b.side)); o.scale.set(1 + (up - 1) * .3, up, 1); b.top.set(0, A.high(b.n), -A.high(b.n) * .10).multiply(o.scale).applyQuaternion(o.quaternion).add(o.position);
  }
  for (const e of back2.ends) { e.s.g.visible = e.whole.every(b => b.o.visible); if (e.s.g.visible) e.s.draw(e.whole.map(b => b.top), (s, k) => v2[k].set(...(e.side < 0 ? [[5.5, 39.5, -19], [7.6, 41, -9], [5, 45, 2]] : [[5.5, 37, 70], [8, 36, 56], [7, 37, 42]])[k]).setX((e.side < 0 ? [5.5, 7.6, 5] : [5.5, 8, 7])[k] * s).applyMatrix4(M)); }
}
const v2 = [V(), V(), V()];
function furnish() {                                                   // host: only while somebody is near
  const s = st(); if (s?.z0 == null) { if (machine && !s?.wake) remove(machine); patches.forEach((e, j) => { if (e) { remove(e); patches[j] = null; } }); return; } let best = 1e9; for (const p of G.players.values()) best = min(best, abs(absZ(p.pos) - zOf(PLAN.core)));
  if (best < 1500 && !machine) { const [x, y, z] = onRoad(PLAN.core), a = onRoad(PLAN.core - 25), b = onRoad(PLAN.core + 45), h = Math.atan2(b[0] - a[0], b[2] - a[2]) / 2; spawn('lastmachine', { pos: [x, max(y, onRoad(PLAN.core - 21)[1]), z], rot: [0, sin(h), 0, Math.cos(h)] }).keep = true; } else if (best > 1900 && machine && !s.wake) remove(machine);
  if (best < 900) for (const e of around(v.set(...onRoad(PLAN.core)), 58)) if (!e.def.beyond && !e.def.parts && !e.holder && !is(e, 'car') && !is(e, 'body') && e.def.fixed) remove(e);
  for (let j = 0; j < 3; j++) { const q = A.FIRST + oddAt(j) / A.SCALE, z = zOf(q); let d = 1e9; for (const p of G.players.values()) d = min(d, abs(absZ(p.pos) - z)); if (d < 600 && !patches[j]) patches[j] = spawn('oddpatch', { pos: onRoad(q, [0, -5.6, 5.6][j], .06), state: { j } }), patches[j].keep = true; else if (d > 800 && patches[j]) { remove(patches[j]); patches[j] = null; } }
}

/* =====================================================================================================================
   THE LOOP: three odd things in the first eight kilometres of every trip; in the coil you find out who did them
   ===================================================================================================================== */
const LET = e => !e.def.parts && !e.def.fixed && !e.holder && !e.mount && e.body && !is(e, 'car') && !is(e, 'body') && !is(e, 'mob') && !is(e, 'round') && e.def.mass < 60 && !e.def.seats;
function odd() {                                                       // host
  const s = st(); if (!s) return; for (let j = 0; j < 3; j++) { if (s.odd[j]) continue; const at = oddAt(j); for (const p of alive()) { const z = absZ(p.pos); if (z < at || z > at + 2500 || G.edge?.past(z) > 0) continue;
    if (j === 1) { const c = p.seat && get(p.seat.to)?.body?.linvel(), sp = c ? max(0, c.z) : max(0, p.vel.z), old = keepsake().thrown, kind = old && G.defs[old.kind] ? old.kind : ['boot', 'can', 'crate', 'lamp'].find(k => G.defs[k]) || Object.keys(G.defs).find(k => G.defs[k].tags.includes('junk') && G.defs[k].shape); if (!kind) break; const zz = z + 26 + sp * 3.4, x = G.roadX(zz) + 1.6; const e = spawn(kind, { pos: [x - G.origin.x, roadY(zz) + 58, zz - G.origin.z], state: old?.kind === kind ? old.state : undefined }); e.keep = true; e.body?.setAngvel({ x: 2, y: 1, z: 3 }, true); s.drop = { x, y: roadY(zz) + 60, z: zz, id: e.id }; }
    if (j === 2) { const f = glassOf(p); if (!f) continue; s.palm = f; } s.odd[j] = 1; S().odd[j] = 1; touch(book); break; } }
}
const cast = new T.Raycaster(); function glassOf(p) {                 // the pane in front of somebody's face
  const car = p.seat && get(p.seat.to); if (!car?.def.parts) return null; car.mesh.updateWorldMatrix(true, true); cast.set(p.eye, v.set(-.12, -.10, 1).applyQuaternion(car.mesh.getWorldQuaternion(q0)).normalize()); cast.far = 2.5; cast.camera = G.camera;
  for (const h of cast.intersectObject(car.mesh, true)) { const m = h.object.material; if (!h.object.visible || h.object.userData.ghost || !(m?.transparent) || !h.face) continue; const at = car.mesh.worldToLocal(h.point.clone()), n = h.face.normal.clone().transformDirection(h.object.matrixWorld).applyQuaternion(q0.clone().invert()); if (n.z > 0) n.negate(); return { car: car.id, at: at.toArray().map(x => +x.toFixed(3)), n: n.toArray().map(x => +x.toFixed(3)) }; } return null;
}
const seen = { odd: [0, 0, 0], done: [0, 0, 0], set: false }, hand = { m: null, t: 0 }, sky = { m: null, t: 0 }; let wave = -1;
const horn = (p, far) => { say('horn_big', p, 1.6, .62); setTimeout(() => say('horn_big', p, 1.1, .47), 180); if (far) setTimeout(() => say('thunder_far', null, .5, .8), 900); };
function react(dt) {                                                   // everybody: hears and sees what the host wrote down
  const s = st(); if (!s) return; if (!seen.set) { seen.set = true; seen.odd = [...s.odd]; seen.done = [...s.done]; }
  for (let j = 0; j < 3; j++) { if (s.odd[j] && !seen.odd[j]) { seen.odd[j] = 1; const p = G.me.pos; if (j === 0) { horn(V(p.x + 14, p.y + 85, p.z + 60), true); sky.t = 5; sky.at = V(p.x + 14, p.y + 85, p.z + 95); } if (j === 1 && s.drop) { sky.t = 7; sky.at = V(s.drop.x - G.origin.x, s.drop.y, s.drop.z - G.origin.z); say('pop', sky.at, 1.6, .5); } if (j === 2 && s.palm) press(s.palm); }
    if (s.done[j] && !seen.done[j]) { seen.done[j] = 1; wave = 0; const p = patches[j]?.p || find('oddpatch', j)?.p; if (j === 0) setTimeout(() => horn(p ? V(p.x, p.y - 30, p.z) : null, true), 700); else say(j === 1 ? 'plop' : 'squish', p, 1.2, .7); setTimeout(() => say('chime', null, .5, .5), 1300); } }
  if (hand.m) { hand.t += dt; const m = hand.m; m.material.opacity = smooth(0, .35, hand.t) * (1 - smooth(50, 80, hand.t)) * .85; if (hand.t > 80 || !m.parent) { m.removeFromParent(); hand.m = null; } }
  if (sky.t > 0) { sky.t -= dt; sky.m ||= G.scene.add(A.halo('#ffd9a0', 1, 0)) && G.scene.children[G.scene.children.length - 1]; sky.m.position.copy(sky.at); const k = smooth(0, 1.5, sky.t) * smooth(7, 5.5, sky.t + 1); sky.m.scale.setScalar(6 + 16 * k); sky.m.material.opacity = k * .9; sky.m.visible = sky.t > 0; }
  for (const e of G.ents.values()) if (e.kind === 'oddpatch') { const d = s.done[e.state.j], u = e.mesh.userData, o = u.o = damp(u.o ?? 1, d ? .12 : 1, 1.5, dt); u.mat.opacity = o * (.75 + .25 * sin(G.time * 2)); u.column.material.uniforms.uO.value = o; }
}
const find = (kind, j) => { for (const e of G.ents.values()) if (e.kind === kind && e.state.j === j) return e; return null; };
function press(f) { const car = get(f.car); if (!car) return; hand.m?.removeFromParent(); const m = hand.m = A.palmDecal(); m.position.set(...f.at).addScaledVector(v.set(...f.n), .012); { const n = V(...f.n), x = V(0, 1, 0).cross(n).normalize(), y = n.clone().cross(x); m.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, n)); m.rotateZ(.22); } car.mesh.add(m); hand.t = 0; say('squish', car.p, .7, 1.4); setTimeout(() => say('squeak', car.p, .35, .7), 260); }
function cause() {                                                     // host: somebody does it
  const s = st(); if (!s) return; const h = patches[0]; if (h && !s.done[0]) for (const e of G.ents.values()) if (e.def.parts && e.state.horn && e.p.distanceToSquared(h.p) < 30 * 30) { finish(0, h); break; }
  const o = patches[1]; if (o && !s.done[1]) for (const e of around(o.p, 1.9, LET)) if (e.p.y < o.p.y + 1.2) { const state = JSON.stringify(e.state).length < 2000 ? structuredClone(e.state) : undefined; keep({ thrown: { kind: e.kind, state } }); remove(e); finish(1, o); break; }
}
on('noise', (p, loud) => { const h = patches[0]; if (G.host && h && loud > .7 && p?.distanceToSquared?.(h.p) < 400) finish(0, h); });

/* =====================================================================================================================
   TIME: outside, minutes in here are hours
   ===================================================================================================================== */
const LATE = 900, level = z => { const c = z + PLAN.start + PLAN.core; let a = 1e9, b = -1e9, side = 0; for (let d = -20; d <= 60; d += 10) { const y = roadY(c + d); a = min(a, y); b = max(b, y); side = max(side, abs(G.roadX(c + d) - G.roadX(c))); } return b - a + side * .2; };      // how much the road climbs and bends under the last machine if the coil is counted from z. It may begin a bit later, so that the machine stands level and straight
const spot = e => { let z0 = e, best = 1e9; for (let k = 0; k <= LATE; k += 10) { const c = level(e + k) + k / 3000; if (c < best) { best = c; z0 = e + k; } } return z0; };
const begin = () => { const s = st(); s.z0 = S().z0 = spot(round(G.edge.z)); S().done = [0, 0, 0]; s.done = [0, 0, 0]; touch(book); lay(); };
on('machineGone', () => { if (G.host && st()) begin(); });
on('edgeCross', (p, out) => {
  if (!G.host) return; const s = st(), z = absZ(p.pos); if (!s) return;
  if (out) { if (s.z0 == null && G.edge.dead) begin(); S().inside = 0; s.trip = S().cells.slice(0, CAP); s.ev = S().ev.slice(); touch(book); return; }
  const t = S().inside; if (t < 20 || alive().some(o => o !== p && G.edge.past(absZ(o.pos)) > 5)) return; S().inside = 0; const k = clamp(t / 900);
  for (const e of G.ents.values()) if (e.def.parts && !e.mount) { e.state.rust = clamp((e.state.rust || 0) + .12 + .45 * k); e.state.dirt = clamp((e.state.dirt || 0) + .35 + .5 * k); touch(e); } G.skipTime?.(min(PLAN.ageMax, t * PLAN.agePerSec)); G.setWeather?.('dust', 0, 70 + 90 * k); emit('aged', t);
});

/* =====================================================================================================================
   WHAT IT SOUNDS LIKE: everything goes quiet, one kind after the other, and what is left is the road breathing
   Rules of the swell: noise through narrow gates, so it is tyre hum and not an instrument; every nine to fourteen seconds two gates open, a step or a gap apart from the last ones, never the same pair twice; deeper in means more gates and lower ones.
   ===================================================================================================================== */
const mute = { small: 1, big: 1, air: 1, vol: 1 }; let tone = null; const STEPS = [1, 9 / 8, 6 / 5, 4 / 3, 3 / 2, 8 / 5, 9 / 5, 2, 9 / 4, 12 / 5, 8 / 3, 3];
/* After the blast somebody whispers now and then: very quietly, behind you, never twice at the same distance. Close to the last machine there is nothing left to hear at all, not even your own engine, until it wakes */
const whisper = { next: 0, still: 0, said: 0 };
function stillness(t, dt) {
  const p = G.me, gone = !!G.edge?.dead, m = machine, d = m && !m.gone ? Math.hypot(m.p.x - p.pos.x, m.p.z - p.pos.z) : 1e9, want = gone && !t && !p.dead ? 1 - smooth(110, 330, d) : 0; whisper.still = t || p.dead ? want : damp(whisper.still, want, 1.4, dt); const k = whisper.still < .01 ? 0 : whisper.still > .99 ? 1 : whisper.still; if (p.dead) whisper.said = 0; else if (abs(k - whisper.said) > .015 || k !== whisper.said && (k === 0 || k === 1)) { whisper.said = k; G.sfx.duck?.(1 - k, .15); }
  if (!gone || t || p.dead || G.paused || k > .3) { whisper.next = max(whisper.next, G.time + (gone ? 6 : 28)); return k; } if (G.time < whisper.next || absZ(p.pos) < (G.edge.pit?.z ?? -1e9) - 150) return k; whisper.next = G.time + 13 + Math.random() * 30; const a = p.yaw + PI + (Math.random() - .5) * 2.4, r = 2.2 + Math.random() * 5; v.copy(G.camera.position); v.x += sin(a) * r; v.z += cos(a) * r; v.y += Math.random() * .8 - .2; (G.sfx.clear || say)('whisper', v.clone(), .45 + Math.random() * .5, .78 + Math.random() * .3); return k;
}
function hushers() { const f = G.sfx; if (!f.play || f.beyond) return; f.beyond = true; const play = f.play, loop = f.loop; f.clear = (...a) => play.apply(f, a); const loud = /horn|chime|plop|squish|pop|thunder|land|crash|servo|machine/; f.play = (n, p, vol = 1, pitch = 1) => { const k = loud.test(n) ? 1 : mute.small; if (k > .02) return play.call(f, n, p, vol * k, pitch); }; f.loop = (n, w, o) => { const l = loop.call(f, n, w), set = l.set?.bind(l); if (!set || o?.deep) return l; l.set = o => set(o.vol === undefined ? o : { ...o, vol: o.vol * (/engine|motor|tyre|tire/.test(n) ? mute.big : /horn/.test(n) ? 1 : mute.small) }); return l; }; }
function swell(k, high = 0) {
  const c = G.sfx.studio?.context?.(); if (!c || c.state !== 'running') return; if (!tone) { if (k < .02) return; const g = c.createGain(), n = c.createBufferSource(), b = c.createBuffer(1, c.sampleRate * 4, c.sampleRate), d = b.getChannelData(0); let x = 0; for (let i = 0; i < d.length; i++) { x = x * .97 + (Math.random() * 2 - 1) * .3; d[i] = x; } n.buffer = b; n.loop = true; n.start(); g.gain.value = 0; g.connect(c.destination); tone = { g, n, next: 0, root: 58, last: [0, 4], r: rng((G.seed || 1) + 5) }; }
  tone.g.gain.setTargetAtTime(k * (G.sfx.volume?.() ?? .85) * (G.sfx.mix?.().music ?? 1) * .9, c.currentTime, 1.2); if (k < .02 || c.currentTime < tone.next) return; const r = tone.r, len = 9 + r() * 5 - high * 3; tone.next = c.currentTime + len * .62; const many = 2 + floor(k * 2.5 + high * 2), pick = [];
  for (let i = 0; i < many; i++) { let s = clamp(tone.last[i % 2] + [-2, -1, 1, 2, 3][floor(r() * 5)] + (i > 1 ? 4 : 0) + round(high * 2), 0, STEPS.length - 1); if (pick.includes(s)) s = (s + 1) % STEPS.length; pick.push(s); } tone.last = pick.slice(0, 2);
  pick.forEach((s, i) => { const f = tone.root * STEPS[s] * (i % 3 === 2 ? 4 : 2), t = c.currentTime + r() * 1.6, e = c.createGain(), pan = c.createStereoPanner(); pan.pan.value = (r() - .5) * 1.3; e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(11 / sqrt(many) / (1 + i * .3), t + len * .45); e.gain.linearRampToValueAtTime(0, t + len); let x = tone.n; for (let j = 0; j < 2; j++) { const b = c.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = f; b.frequency.linearRampToValueAtTime(f * (1 + (r() - .5) * .006), t + len); b.Q.value = 55; x.connect(b); x = b; } x.connect(e).connect(pan).connect(tone.g); setTimeout(() => { try { pan.disconnect(); e.disconnect(); } catch {} }, (len + 3) * 1000); });
}

/* =====================================================================================================================
   PICTURES
   ===================================================================================================================== */
const show = { roll: null, marks: null, sky: null, car: null, veil: null }, curve = new Float32Array(A.CURVE.n * 4), LAT = V(), rgb = new T.Color(); let curveAt = null, lattice = null, before = null, oldVol = null;
function curveNow(z) {                                                 // the real road around the player, for the shader
  const s = A.CURVE.step, a = floor(z / 64) * 64 - A.CURVE.n * s / 2; if (a !== curveAt) { curveAt = a; for (let i = 0; i < A.CURVE.n; i++) { const q = a + i * s; curve[i * 4] = G.roadX(q) - G.origin.x; curve[i * 4 + 1] = roadY(q); } B.uCurve.value.needsUpdate = true; } B.uCurveAt.value = a - G.origin.z;
}
G.beyond = { k: 0, depth: 0, q: -1e6, curl: 0, get book() { return st(); }, zOf, PLAN, oddAt, art: A };
G.beyond.open = () => { const s = st(); if (s && !s.wake && (s.z0 == null || G.edge.z > s.z0 + 5 || s.z0 > G.edge.z + LATE + 5)) begin(); return !!s; };      // developer mode: the coil lies where the edge is now, also if nobody has crossed it yet
function picture(dt) {
  const p = G.me, s = st(); if (!p || !s) return; hold(dt); const z = absZ(G.camera.position), depth = G.edge ? G.edge.past(z) : -1e5, q = qOf(z), t = s.wake ? max(0, G.time - s.wake) : 0; B.uT.value = G.time % 3600;
  const k = smooth(80, 900, depth), curl = depth > 0 ? smooth(...PLAN.curl, q) : 0, inK = depth > 0 || t ? smooth(-1500, -500, q) : 0; Object.assign(G.beyond, { k, depth, q, curl }); trail(); spine(t); G.nightfall = k; dustless.value = k * A.LOOKS[A.look.n].haze; if (!machine) G.spareLamp = null;      // it is always night out there, whatever the clock says
  show.sky.visible = k > .01; show.roll.visible = inK > .01; show.marks.mesh.visible = curl > .3; B.uK.value = k; B.uRoll.value = inK; if (show.sky.visible) show.sky.position.copy(G.camera.position);
  lattice ||= { l: U.uLattice.value.clone(), v: U.uVoid.value.clone(), c: U.uChalk.value.clone() }; U.uLattice.value.copy(lattice.l).lerp(lattice.v, smooth(.15, .8, curl) * .93);
  mute.small = 1 - smooth(-1500, -500, q); mute.big = lerp(1, .18, smooth(-500, 700, q)); const air = lerp(1, .55, smooth(300, 1500, q)); if (G.sfx.volume) { if (abs(air - mute.air) > .01) { oldVol ??= G.sfx.volume(); mute.air = air; G.sfx.volume(oldVol * air); } if (air === 1) oldVol = null; }
  const still = stillness(t, dt); swell(show.roll.visible ? (smooth(-300, 1600, q) * .75 + (t ? .25 : 0)) * (1 - still) : 0, t ? smooth(4, 24, t) : 0); if (!show.roll.visible) return;
  if (texKey !== tripKey()) writeTrip(); curveNow(z); const open = smooth(17, 33, t); B.uCurl.value = curl * (1 - open); B.uR.value = lerp(PLAN.big, PLAN.small, smooth(...PLAN.tighten, q)) * (1 + open * 3);
  if (t) scroll.v = damp(scroll.v, 15 * smooth(13, 22, t), 1, dt); scroll.q += scroll.v * dt; B.uQ.value = q + scroll.q; const j = clamp((z - curveAt) / A.CURVE.step, 0, A.CURVE.n - 2), i = floor(j), f = j - i; B.uMid.value.set(lerp(curve[i * 4], curve[i * 4 + 4], f), lerp(curve[i * 4 + 1], curve[i * 4 + 5], f), z - G.origin.z);
  for (const e of G.ents.values()) if (!e.mount && !e.holder && (e.def.beyond || e.body && !e.def.fixed) && (abs(e.p.z - B.uMid.value.z) > 58 || e.mesh.userData.bent)) A.bendMesh(e.mesh, e.def.fixed ? e.p.x : e.mesh.position.x, e.def.fixed ? e.p.y : e.mesh.position.y, e.def.fixed ? e.p.z : e.mesh.position.z, e.def.fixed ? e.q : q1.copy(e.mesh.quaternion), G.roadX(e.p.z + G.origin.z) - G.origin.x);
  if (wave >= 0) { wave += dt * 260; if (wave > 1500) wave = -1; } B.uWave.value = t ? (t < 18 ? (t - 8) * 130 : -1) : wave; B.uGlow.value = smooth(2, 12, t) * (1 - open * .5); B.uDawn.value = smooth(15, 38, t); B.uWide.value = smooth(17, 30, t); ending(t, dt);
}
const scroll = { v: 0, q: 0 }; let ended = false;
function ending(t, dt) {
  const m = machine; if (!m) return; const g = m.mesh.userData.rig, l = lift(), pulse = .5 + .5 * sin(G.time * .8); g.lift.position.y = l; g.canopy.rotation.x = 1.75 * smooth(4, 6.4, t); g.warm.material.opacity = .34 + .1 * pulse; m.mesh.updateWorldMatrix(true, false); g.lift.updateWorldMatrix(false, false); const read = G.spareLamp ||= { p: new T.Vector3(), power: 0, far: 7 }; read.p.set(-.12, 3.0, -20.32).applyMatrix4(g.lift.matrixWorld); read.power = 1.5; read.tint = null; g.eye = m.mesh.worldToLocal((g.eye || V()).copy(G.camera.position)); if (g.green && t < 6) { const p = g.green.userData.power ?? 1, n = clamp(p * 1.3) * (1 - smooth(4, 4.6, t)); if (n > .05) { read.p.lerp(w.set(0, 6.2, -16.6).applyMatrix4(m.mesh.matrixWorld), n); read.power = lerp(1.5, 26, n); read.far = lerp(7, 34, n); read.tint = n > .3 ? '#dfe8c0' : null; } else read.far = 7; } else read.far = 7;      // the daylight on the screen is the only real light out here
  moan(m, t, dt, smooth(END - 2.1, END - 1.3, t)); g.mirror.material.uniforms.uO.value = t ? smooth(12, 30, t) : .25 * smooth(.7, 1, sin(G.time * .23));
  if (!t) return; if (!m.said) { m.said = 1; horn(m.p.clone().setY(m.p.y + 30), true); } const at = (n, s, name, vol, pitch) => { if (t > s && m.said < n) { m.said = n; say(name, m.p.clone().setY(m.p.y + 20), vol, pitch); } };
  at(2, 2, 'machine', 1, .5); at(3, 5, 'servo', 1.4, .35); at(4, 6.2, 'winch', 1.2, .5); at(5, 13, 'crash_big', .7, .4); at(6, 17, 'thunder', .8, .6); g.drum.rotation.x += dt * .62 * smooth(10, 20, t);
  if (G.me.seat?.to === m.id && t > 9) { const a = .012 * smooth(9, 14, t) * (1 - smooth(18, 24, t) * .7); G.camera.position.x += sin(G.time * 31) * a; G.camera.position.y += sin(G.time * 37) * a; }
  show.car ||= (() => { const c = A.smallCar(); G.scene.add(c); return c; })(); show.car.visible = t > 20; const d = lerp(520, 62, smooth(18, 38, t)) + sin(t * .7) * 4; const M = B.uMid.value; show.car.position.set(M.x + (G.roadX(M.z - d + G.origin.z) - G.origin.x - M.x) * (1 - smooth(60, 420, d)) + 1.6 + sin(t * .31) * .4, M.y + .05 + (B.uCurl.value > .002 ? (d * d) / (2 * B.uR.value) * B.uCurl.value : 0), M.z - d);
  const sitting = G.me.seat?.to === m.id; show.veil.material.color.set(sitting ? '#000000' : '#ffe9c4'); show.veil.material.opacity = sitting ? smooth(END - 2.1, END - 1.3, t) : smooth(END - 7, END - 1.5, t); show.veil.visible = show.veil.material.opacity > 0; show.veil.position.copy(G.camera.position);
  if (t > END && !ended) { ended = true; emit('worldmade'); if (G.host) { emit('newtrip'); if (!G.beyond.hold) { again(); if (G.keep?.forget) G.keep.forget(); else location.reload(); } } }
}
const again = () => { try { sessionStorage.setItem('pepi-drive.again', String(G.who ?? 0)); } catch { /* private window: the main screen comes first */ } };      // menu.js: the next trip begins at the wheel at once, without the main screen, and as the same person

/* ---------- the seat takes whoever sits down: strap, cuffs, the glasses. Nothing is said. The cuffs shut on the marks that have been on both wrists since the first kilometre ---------- */
const END = 47.5, IN = { strap: .7, hands: 1.5, cuff: [3.1, 3.6], visor: [38, 42.4], see: 42 }, KEYS = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyE', 'KeyF', 'KeyT', 'KeyG', 'KeyC', 'Space', 'Mouse0', 'Mouse2']; let pulls = 0, pulled = 0, step = 0;
const heldFor = p => { const s = st(); return machine && s?.wake && p?.seat?.to === machine.id ? G.time - s.wake + HOLD : -1; };
G.beyond.bound = p => heldFor(p) > IN.hands;
G.beyond.rest = (s, at, q) => { const L = machine.mesh.userData.rig.lift; machine.mesh.updateWorldMatrix(true, false); L.updateWorldMatrix(false, false); at.set(s * A.M2.rest[0], A.M2.rest[1], A.M2.rest[2] + SCAR * 1.08).applyMatrix4(L.matrixWorld); L.getWorldQuaternion(q); };
function hold(dt) {
  const m = machine; if (!m) return; const s = st(), g = m.mesh.userData.rig, u = s.wake ? G.time - s.wake + HOLD : -1, t = u - HOLD, me = heldFor(G.me) >= 0; document.body.classList.toggle('bound', me && u > IN.strap); if (me && input.owner !== 'machine') input.capture('machine'); if (!me && input.owner === 'machine') input.release('machine');
  const k = smooth(IN.strap, IN.strap + .35, u); g.lap.visible = k > 0; g.lap.scale.set(1, .4 + .6 * k, .5 + .5 * k); g.lap.position.y = 2.22 + (1 - k) * .10; g.cuffs.forEach(c => { const a = clamp((u - IN.cuff[c.s < 0 ? 0 : 1] + .16) / .16); c.jaw.rotation.z = -c.s * 2.1 * (1 - a * a); });
  const v = smooth(...IN.visor, t); g.swing.rotation.x = -2.5 * (1 - v) ** 1.7; g.lens.uniforms.uO.value = smooth(IN.see, IN.see + 1.2, t); g.lens.uniforms.uMeet.value = A.LOOKS[A.look.n].car ? clamp((t - IN.see - .5) / (END - 1.6 - IN.see)) : 0;
  const at = (n, when, name, vol, pitch) => { if (u > when && step < n) { step = n; if (u < when + 1.5) (G.sfx.clear || say)(name, me ? null : m.p.clone().setY(m.p.y + 3 + lift()), vol, pitch); } }; if (u < 0) { step = 0; return; }
  at(1, IN.strap, 'zip', .7, .7); at(2, IN.strap + .35, 'buckle', 1, .8); at(3, IN.hands, 'servo', .7, .7); at(4, IN.cuff[0], 'latch', 1.2, .8); at(5, IN.cuff[1], 'latch', 1.2, .72); at(6, HOLD + IN.visor[0], 'servo', 1, .5); at(7, HOLD + IN.visor[1] - .1, 'clank', .8, .7); at(8, HOLD + IN.see, 'click', .8, .8); at(9, HOLD + END - 2.1, 'engine_off', .5, .6);
}
system({ name: 'beyond-seat', order: 9, frame(dt) {                      // the head stays free, almost until the end; the hands only pull at the steel
  const p = G.me, u = heldFor(p); if (u < 0) return; const t = u - HOLD, down = smooth(IN.strap, IN.hands + .5, u) * (1 - smooth(HOLD - .6, HOLD + 1.5, u)), front = smooth(IN.visor[0] - 1.5, IN.visor[1] - .8, t), slow = (1 - front) * (1 - down * .75);
  p.yaw = clamp(p.yaw - input.dx * .0022 * slow, -2.7, 2.7); p.pitch = clamp(p.pitch + input.dy * .0022 * slow, -1.2, 1.2); if (down) { p.yaw = damp(p.yaw, 0, 4 * down, dt); p.pitch = damp(p.pitch, .62, 4 * down, dt); } if (u > HOLD - .6 && u < HOLD + 3) p.pitch = damp(p.pitch, .04, 1.6, dt); if (front) { p.yaw = damp(p.yaw, 0, 6 * front, dt); p.pitch = damp(p.pitch, 0, 6 * front, dt); } p.lean = 0; G.hud?.hint([], 0, false);
  if (u > IN.cuff[1] && G.time > pulled && KEYS.some(k => input.pressed(k))) { pulled = G.time + .32; const W = G.hands?.pairs.get(p.id); if (W) for (const [H, s] of [[W.r, -1], [W.l, 1]]) H.kv.set(s * .10 * (Math.random() - .3), .16 + Math.random() * .08, -.14 - Math.random() * .1); (G.sfx.clear || say)(['clank', 'chain', 'tin'][pulls++ % 3], null, .35, 1.1 + Math.random() * .3); }
} });

system({ name: 'beyond-road', order: .5, init() { if (G.host && G.save?.goal?.trip?.dead) lay(S().z0); } });        // a trip saved inside: level the road before the first ground is built
system({ name: 'beyond', order: 60,
  init() {
    hushers(); const t = B.uCurve.value = new T.DataTexture(curve, A.CURVE.n, 1, T.RGBAFormat, T.FloatType); t.magFilter = t.minFilter = T.LinearFilter; show.sky = A.makeSky(); show.roll = A.makeRoll(); show.marks = A.makeMarks(); show.veil = new T.Mesh(new T.SphereGeometry(.4, 12, 8), new T.MeshBasicMaterial({ color: '#ffe9c4', side: T.BackSide, transparent: true, opacity: 0, depthTest: false, fog: false, toneMapped: false })); show.veil.renderOrder = 999; show.veil.raycast = () => {};
    for (const m of [show.sky, show.roll, show.marks.mesh, show.veil]) { m.visible = false; G.scene.add(m); }
  },
  fixed() {
    if (!G.host) { lay(); return; } if (!book) { const b = S(); spawn('beyondbook', { pos: G.me.pos.toArray(), state: { z0: b.z0 ?? null, odd: [...b.odd], done: [...b.done] } }); }
    if (back) { const [p, e] = back; back = null; if (!e.gone) sit(p, e, 0); } { const s = st(); if (s.z0 != null && !G.edge.dead && !s.wake) { s.z0 = S().z0 = null; touch(book); } } record(); lay(); const n = floor(G.time * 60 + .5); if (n % 15 === 0) { odd(); cause(); } if (n % 60 === 0) { furnish(); book.p.copy(G.me.pos); if (alive().some(p => qOf(absZ(p.pos)) > 0)) S().inside++; if (st().wake || G.time > bookAt) { bookAt = G.time + 10; touch(book); } }
  },
  frame(dt) { react(dt); picture(dt); } });
on('rebase', (dx, dz) => { for (const m of [sky]) if (m.at) { m.at.x -= dx; m.at.z -= dz; } if (dx) curveAt = null; });
if (__TEST__) { G.beyondTest = { anchor(z) { if (!G.edge.dead) { G.edge.push(z); G.edge.destroy(); } st().z0 = S().z0 = spot(z); st().trip = S().cells.slice(); st().ev = S().ev.slice(); texKey = ''; touch(book); }, S, show, scroll, mute, tone: () => tone }; }
