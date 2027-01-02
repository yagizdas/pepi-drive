// The Sags. Seven ways for old upholstery to ruin your afternoon. Shapes and poses live in art/mobs.js; this file is appetite, manners and physics.
// Everything visible follows from e.state: { hp, mode, what, cling: null | { to, at, q }, loot }.
import * as T from 'three';
import { G, STEP, LAYER, layers, system, define, spawn, remove, get, on, emit, mount, unmount, touch, is, ray, place } from '../core.js';
import { drop, stand } from '../player.js';
import { hang, unhang } from '../bonds.js';
import { PI, TAU, clamp, lerp, smooth, damp, rng, hash, vnoise, weighted } from '../lib.js';
import { Blood, bloodDice } from '../art/blood.js';
import { Herd, Fluff, KINDS, RIG, LOOKS, SCRAP, TIERS, scrapMesh, pose, P, BONES, ROWS, HIPS, CHEST, HEAD, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR } from '../art/mobs.js';

/* ---------- the whole difficulty curve. crowd: sags per km of a busy stretch, before SHARE; cap: how many are awake at once for one player;
   bold: what night does to their number, eyesight and speed. The rest is the mix of types. Between rows everything is blended.
   One player meets about 2 per km on the first five kilometres (an introduction), then 6, 12 from km 10, 18 from km 20, 24 from km 30 (user, 31 December). ---------- */
const CURVE = [
  // km  crowd cap speed tough  bold   dawdler skitter heaver limpet pilfer napper trundle
  [   0,   10,   3,  .85,  .8,   .5,      1,     0,     0,     0,     0,     0,     0 ],
  [ 4.5,   15,   3,  .9,   .85,   .65,     1,     0,     0,     0,     0,     0,     0 ],   // from here on somebody new every five kilometres or so: napper
  [ 6.5,   42,   8,  .92,  .9,   .7,      1,     0,     0,     0,     0,    .25,    0 ],
  [   9,   48,   9,  .93,  .93,   .8,      1,     0,     0,     0,     0,    .25,    0 ],   // pilfer
  [  14,   76,  12,  .96, 1,   .9,      1,     0,     0,     0,    .25,   .3,     0 ],   // skitter
  [  20,   92,  13, 1,    1.1, 1,       1,    .4,     0,     0,    .3,    .35,    0 ],   // limpet
  [  24,  106,  16, 1.03, 1.17, 1.06,    1,    .5,     0,    .2,    .3,    .35,    0 ],   // trundle
  [  32,  132,  20, 1.08, 1.32, 1.16,   .95,   .65,    0,    .35,   .35,   .35,   .25 ],  // heaver
  [  38,  142,  20, 1.11, 1.45, 1.25,   .85,   .75,   .1,    .45,   .35,   .35,   .4 ],
  [  48,  148,  20, 1.17, 1.7,   1.38,   .7,    .9,    .2,    .55,   .35,   .35,   .6 ],
  [  70,  152,  20, 1.23, 2,   1.5,    .6,   1,      .38,   .65,   .35,   .35,   .75 ],
  [  97,  156,  20, 1.3,  2.3,   1.6,    .6,   1,      .45,   .7,    .35,   .35,   .8 ],
  [ 250,  170,  20, 1.45, 3.5,   1.8,    .5,   1,      .6,    .8,    .4,    .4,   1 ],
];
// How many of them there really are: SHARE of the crowd above for one player, MORE for each friend; never more than cap + EACH for every friend are awake at once, and never more than MOST, whatever happens.
// STOP: that much denser round a house by the road (HOLD metres to both sides), the open road gets a little less.
// Where one was put down nobody new turns up for CALM seconds, NEAR metres around: a house that was cleared stays empty.
const SHARE = .24, MORE = .08, EACH = 4, MOST = 32, CALM = 3000, NEAR = 120, STOP = 2.6, OPEN = .85, HOLD = 90;
const folk = () => Math.max(1, G.players.size), share = () => Math.min(.7, SHARE + MORE * (folk() - 1)), ahead = () => { let z = 0; for (const p of G.players.values()) z = Math.max(z, p.pos.z + G.origin.z); return z / 1000; }, most = () => Math.min(MOST, Math.round(curve(ahead()).cap) + EACH * (folk() - 1));
const calm = p => { const x = p.x + G.origin.x, z = p.z + G.origin.z; return (G.save?.calm || []).some(c => G.time - c[2] < CALM && Math.hypot(c[0] - x, c[1] - z) < NEAR); };
on('sagdown', e => { if (!G.host || !G.save) return; const x = Math.round(e.p.x + G.origin.x), z = Math.round(e.p.z + G.origin.z), l = (G.save.calm ||= []).filter(c => G.time - c[2] < CALM && c[1] > z - 6000), o = l.find(c => Math.hypot(c[0] - x, c[1] - z) < 30); if (o) o[2] = Math.round(G.time); else l.push([x, z, Math.round(G.time)]); G.save.calm = l.slice(-60); });
const QUIET = [1.3, .4, .6], CELL = 64, AHEAD = 230, BEHIND = 150;     // calm and busy stretches alternate about every 1.3 km
const COLS = ['crowd', 'cap', 'speed', 'tough', 'bold'];
export function curve(km) { let i = 0; while (i < CURVE.length - 2 && km > CURVE[i + 1][0]) i++; const a = CURVE[i], b = CURVE[i + 1], k = clamp((km - a[0]) / (b[0] - a[0])), o = { mix: {} }; COLS.forEach((c, j) => { o[c] = lerp(a[j + 1], b[j + 1], k); }); KINDS.forEach((c, j) => { o.mix[c] = lerp(a[j + 6], b[j + 6], k); }); return o; }
const swell = km => lerp(.1, .3, clamp(km / 30)) + .86 * smooth(QUIET[1], QUIET[2], vnoise(km / QUIET[0], 3.7, G.seed + 5));

//              hit points, kilograms, radius, strolling, hurrying, push, eyesight, arm, damage, windup, steps per metre
const K = {
  dawdler: { hp: 40, mass: 70, r: .3, walk: .8, run: 1.9, acc: 9, see: 38, reach: 1.25, dmg: 9, wind: .55, stride: 3.1 },
  skitter: { hp: 24, mass: 34, r: .42, walk: 2, run: 8, acc: 26, see: 60, reach: 3.3, dmg: 8, wind: .38, stride: 1.9 },
  heaver: { hp: 170, mass: 260, r: .62, walk: .9, run: 2.5, acc: 10, see: 45, reach: 2.1, dmg: 26, wind: .85, stride: 2.1 },
  limpet: { hp: 30, mass: 26, r: .37, walk: 1.2, run: 5.4, acc: 22, see: 50, reach: 2.4, dmg: 6, wind: .4, stride: 3.6 },
  pilfer: { hp: 30, mass: 48, r: .27, walk: 1.5, run: 6.7, acc: 20, see: 70, reach: 1.1, dmg: 0, wind: .4, stride: 2.1 },
  napper: { hp: 55, mass: 85, r: .4, walk: .9, run: 4.7, acc: 16, see: 0, reach: 1.45, dmg: 16, wind: .5, stride: 3 },
  trundle: { hp: 65, mass: 95, r: .46, walk: .9, run: 13, acc: 30, see: 50, reach: 1.1, dmg: 18, wind: .5, stride: 4.4 },
};
// how long the short performances last
const LAST = { notice: .5, strike: .3, stagger: .6, cheer: 2.6, shrug: 1.6, wake: .95, dig: 1.7, curl: .78, dizzy: 2.5, cower: 1.3, rise: .75, leap: .75 };
const HEFT = { tin: 1.2, sign: 2.6, fridge: 6, safe: 11 }, SLOTS = ['head', 'chest', 'foot'];
const LYING = new T.Quaternion(-Math.SQRT1_2, 0, 0, Math.SQRT1_2), LOOSE = new Set(['flop', 'dead']), BUSY = new Set(['windup', 'strike', 'stagger', 'wake', 'dig', 'curl', 'dizzy', 'cheer', 'shrug', 'cower', 'warm', 'notice', 'pry', 'freeze', 'heave', 'sleep', 'idle', 'yank']);

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), d = V(), UP = V(0, 1, 0), ONE = V(1, 1, 1), q = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), s4 = new T.Matrix4(), tint = new T.Color(), R3 = Math.random;
const sags = [], cars = new Map(), torches = [], fires = [], missiles = [], scraps = [], cells = new Map(), rows = Array.from({ length: ROWS }, (_, i) => ROWS - 1 - i); let herd, fluff, blood, ticks = 0, mine = false, stir = 0, last = 0;
const night = () => clamp(G.weather?.night || 0), wet = () => clamp(G.weather?.rain || 0), dusty = () => clamp(G.weather?.dust || 0), floorAt = p => G.height(p.x + G.origin.x, p.z + G.origin.z), flat = (p, o) => Math.hypot(p.x - o.x, p.z - o.z);
const DEAD_SAYS = { mobMoan: 'deadMoan', mobYelp: 'deadHurt', mobWake: 'deadGrowl', mobDeflate: 'deadDie', mobThud: 'goreHit', mobHuff: 'deadGrowl', mobCheer: 'deadStrike' };      // the two from Blender have recordings of their own; the woman a higher voice
const TONE = { heaver: .70, napper: .86 }; const sound = (m, name, vol = .7, pitch = 1) => RIG[m.kind].soft ? G.sfx.play(DEAD_SAYS[name] || name, m.e.p, vol, pitch * (.92 + (m.e.id * 37 % 17) / 100) * (name === 'mobThud' ? 1 : TONE[m.kind] || (m.guise === 1 ? 1.24 : 1))) : G.sfx.play(name, m.e.p, vol, pitch * (.92 + (m.e.id * 37 % 17) / 100) * (m.kind === 'heaver' ? .8 : 1));
let auto = true; const api = G.mobs = { sever: (...a) => sever(...a), dazzle: (...a) => dazzle(...a), list: sags, curve, ms: { fixed: 0, frame: 0 }, get auto() { return auto && !G.dev?.peace; }, set auto(v) { auto = v; }, clear(all) { for (const m of [...sags]) if (m.mode !== 'dead' && (all || !m.e.keep)) vanish(m); }      /* keep: brought by hand on the developer screen */, calm, most, room: () => most() - sags.filter(m => m.mode !== 'dead').length, some: n => Math.max(1, Math.round(n * Math.min(1, .35 + .15 * (folk() - 1)))) /* a scene drawn for n of them: how many come for this many players */, spawn: (kind, pos, state) => birth(kind, pos, state), pack: (pos, n = 4, km = kmOf(pos)) => { const w = curve(km), out = []; for (let i = 0; i < n; i++) { const an = R3() * TAU, l = 1 + R3() * (1.5 + n * .4); out.push(birth(weighted(R3, w.mix), a.set(pos.x + Math.sin(an) * l, pos.y, pos.z + Math.cos(an) * l))); } return out; } };
const kmOf = p => Math.max(0, p.z + G.origin.z) / 1000;

/* ---------- things: seven bodies. They wear nothing: the armour of scrap they once had was not wanted. Its pieces stay known, because old trips may have some lying in a boot ---------- */
for (const kind of KINDS) { const k = K[kind], h = RIG[kind].c; define('sag_' + kind, { mass: k.mass, tags: ['mob', 'nograb'], layer: LAYER.MOB, hits: LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB | LAYER.PLAYER, shape: [{ t: 'cap', r: k.r, h: Math.max(.04, 2 * (h - k.r)), friction: .3 }], drag: .1, spin: 1.6, feel: k.mass * 9.81 * 2.4, sag: kind, state: { hp: k.hp, mode: 'idle', what: '', cling: null, loot: 0 }, spawned: wakeUp, removed: e => { const i = sags.indexOf(e.sag); if (i >= 0) sags.splice(i, 1); if (e.sag) { rows.push(e.sag.row); e.sag.hum?.stop?.(); } } }); }
for (const slot of SLOTS) for (let t = 1; t < 5; t++) {
  const [w, h, l] = SCRAP[slot], n = TIERS[t], disc = slot === 'chest' && n === 'sign', kg = HEFT[n] * { head: .8, chest: 1.4, foot: .7 }[slot];
  // the road sign breastplate is a disc: turned sideways it goes on a hub, and drives exactly as well as you would think
  define(`scrap_${slot}_${n}`, { mass: kg, tags: disc ? ['junk', 'loot', 'round'] : ['junk', 'loot'], shape: [disc ? { t: 'cyl', r: .33, h: .5, rot: [0, 0, PI / 2] } : { t: 'box', w: slot === 'foot' ? .75 : w, h, d: l }], ...(disc && { round: { r: .33, w: .5, grip: .42, bounce: .25, lumps: .3, hp: 25 } }), model: () => { const g = scrapMesh(slot, t); if (disc) g.children[0].rotation.y = PI / 2; return g; }, spawned: e => scraps.push(e), removed: e => { const i = scraps.indexOf(e); if (i >= 0) scraps.splice(i, 1); } });
}

function wakeUp(e) {                                                   // a new or loaded sag gets its head back; half-finished business is forgotten
  const kind = e.def.sag, s = e.state, k = K[kind], m = e.sag = { e, kind, k, c: RIG[kind].c, row: rows.pop() ?? 0, guise: Math.floor(hash(+e.id || 0, 17, 5) * LOOKS(kind)), mode: s.mode, t: 0, yaw: R3() * TAU, vx: 0, vz: 0, gx: 0, gz: 0, want: 0, face: null, who: null, car: null, gap: 9, hear: null, hearT: 0, home: V().copy(e.p), rove: R3() * 5, cool: 0, grace: .5, stuck: 0, side: 0, sideT: 0, floor: -1e9, doze: 0, bored: 0, prey: 0, look: 0, heat: 0, pull: 0, grip: 1, snag: null, still: 0, watched: 0, spd: 1,
    pose: new Float32Array(BONES * 7), spin: new Float32Array(BONES * 3), shown: '', st: R3() * 9, ph: R3() * 9, gs: 0, was: V().copy(e.p), vel: V(), acc: V(), flash: 0, squash: 0, cq0: new T.Quaternion(), loose: null, tint: .84 + hash(e.id, 3) * .26, warm: hash(e.id, 4) * .1 - .05 };
  e.sag = m; for (let i = 0; i < BONES; i++) m.pose[i * 7 + 6] = i === 13 ? 0 : 1; sags.push(m); m.yaw = 2 * Math.atan2(e.q.y, e.q.w) || m.yaw; if (!G.host || !e.body) return;
  s.cling = null; grip(m); m.wob = 0; m.tilt = 0; m.Jc = 0; s.loot = 0; s.mode = m.mode = s.hp <= 0 ? 'dead' : s.mode === 'sleep' ? 'sleep' : 'idle'; m.st = R3() * 9; if (m.mode === 'sleep') { bury(m); } else if (m.mode === 'dead') limp(m); m.spd = curve(kmOf(e.p)).speed;
}
function birth(kind, pos, state = {}) { const z = pos.z + G.origin.z; if (edgeOf(z) > UNMADE) pos.z -= edgeOf(z) - UNMADE; const k = K[kind], y = Math.max(pos.y ?? -1e9, floorAt(pos)) + RIG[kind].c + .02, h = R3() * PI, w = curve(kmOf(pos)); return spawn('sag_' + kind, { pos: [pos.x, y, pos.z], rot: [0, Math.sin(h), 0, Math.cos(h)], state: { hp: k.hp * w.tough, ...(kind === 'napper' && { mode: 'sleep' }), ...state } }); }

/* ---------- moods and bodies ---------- */
function go(m, mode, what = '') { const s = m.e.state; m.mode = s.mode = mode; s.what = what; m.t = 0; touch(m.e); if (mode === 'windup' && RIG[m.kind].soft) sound(m, 'deadStrike', .9); if (BUSY.has(mode)) m.want = 0; if (mode === 'chase' || mode === 'seek') m.cool = Math.max(m.cool, .15); }
const grip = (m, f) => { const C = m.e.body.collider(0); C.setFriction(f ?? .08); C.setFrictionCombineRule(f ? 0 : 1); };            // feet are lifted when walking, so they slide; a body lying down does not
const ball = (m, rad) => m.e.body.collider(0).setShape(new G.R.Ball(rad)), capsule = m => m.e.body.collider(0).setShape(new G.R.Capsule(Math.max(.02, m.c - m.k.r), m.k.r)), mask = (m, hits) => m.e.body.collider(0).setCollisionGroups(layers(LAYER.MOB, hits)), ALL = LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB | LAYER.PLAYER;
function lift(m, y) { a.copy(m.e.p); a.y = y; q.setFromAxisAngle(UP, m.yaw); place(m.e, a, q); m.e.body.setLinvel({ x: 0, y: 0, z: 0 }, true); m.vx = m.vz = 0; }
function bury(m) { ball(m, .55); mask(m, LAYER.ITEM); m.e.body.setGravityScale(0, true); lift(m, floorAt(m.e.p) + .05); m.doze = 0; }
function unbury(m) { capsule(m); mask(m, ALL); m.e.body.setGravityScale(1, true); lift(m, floorAt(m.e.p) + m.c + .02); m.grace = .4; m.wob = 0; }
function limp(m) { const B = m.e.body; free(m); if (m.mode === 'roll') unroll(m); if (m.mode === 'sleep') unbury(m); grip(m, .85); B.setAngularDamping(m.kind === 'skitter' || m.kind === 'limpet' ? 3 : 1.4); }
function flop(m, vel, twist = 0, secs = .9) { limp(m); if (m.mode !== 'dead') go(m, m.e.state.hp > 0 ? 'flop' : 'dead'); m.down = secs; m.still = 0; if (vel) m.e.body.setLinvel(vel, true); if (twist) m.e.body.applyTorqueImpulse({ x: (R3() - .5) * twist * m.k.mass * .1, y: (R3() - .5) * twist * m.k.mass * .04, z: (R3() - .5) * twist * m.k.mass * .1 }, true); }
function getUp(m) { const B = m.e.body; a.set(0, 0, 1).applyQuaternion(m.e.q); if (Math.hypot(a.x, a.z) > .1) m.yaw = Math.atan2(a.x, a.z); B.setAngularDamping(1.6); grip(m, .85); m.wob = 0; m.tries = 0; go(m, 'rise'); }
/* Standing is work: a torque turns the body upright and keeps it facing m.yaw. LEGS is the most it can give, in rad/s2; a blow (m.wob, 0..1) takes most of that away for a moment.
   Too far over and they go down, the way anything goes down. */
const LEGS = { dawdler: 26, skitter: 62, heaver: 34, limpet: 62, pilfer: 32, napper: 27, trundle: 32 };
function balance(m, dt, lim = LEGS[m.kind] * (1 - .92 * m.wob), kp = 95, kd = 14) {
  const B = m.e.body, w = B.angvel(); c.copy(UP).applyQuaternion(m.e.q); m.tilt = Math.acos(clamp(c.y, -1, 1)); a.set(0, 0, 1).applyQuaternion(m.e.q); let dy = m.yaw - Math.atan2(a.x, a.z); dy -= Math.round(dy / TAU) * TAU; if (m.tilt < .025 && Math.abs(dy) < .02 && Math.abs(w.x) + Math.abs(w.y) + Math.abs(w.z) < .06) return;
  const I = B.principalInertia(), ip = Math.max(I.x, I.z), s = m.tilt > .001 ? m.tilt / Math.max(.05, Math.sin(m.tilt)) : 1; let x = -c.z * s * kp - w.x * kd, z = c.x * s * kp - w.z * kd; const l = Math.hypot(x, z); if (l > lim) { x *= lim / l; z *= lim / l; } const y = clamp(dy * (m.kind === 'heaver' ? 28 : 75) - w.y * 13, -60, 60) * Math.max(.2, c.y);
  B.applyTorqueImpulse({ x: x * ip * dt, y: y * I.y * dt, z: z * ip * dt }, true);
}
function curlUp(m) { ball(m, .5); grip(m, .9); a.copy(m.e.p); a.y += .5 - m.c + .04; q.setFromAxisAngle(UP, m.yaw); place(m.e, a, q); go(m, 'roll'); m.bit = false; m.hum = G.sfx.loop('mobRoll', () => m.e.p); }
function unroll(m) { capsule(m); const B = m.e.body; grip(m); m.hum?.stop?.(); m.hum = null; m.cool = 3; lift(m, m.e.p.y - .5 + m.c); }
const lies = c => { const e = c.parent()?.userData; return !c.isSensor() && (!e || !!e.def?.fixed); };      // what blood can stay on: the ground, a building
const WET = { stuffing: 1.4, goo: 3 };                                  // what runs out of them is blood; only dust, sand and bolts are still thrown by art/mobs.js
function puff(m, kind, n, v) { const k = WET[kind], fl = m.floor > -1e8 ? m.floor : m.e.p.y - m.c; if (k) return blood?.spray(m.e.p, v, Math.ceil(n * k), 2.2 + Math.min(2.5, n * .12), fl); if (G.puff && (kind === 'dust' || kind === 'sand')) { for (let i = 0; i < n; i++) G.puff(P1.copy(m.e.p).add(P2.set((bloodDice() - .5) * .5, (bloodDice() - .3) * .3, (bloodDice() - .5) * .5)), (bloodDice() - .5) * 2 + (v?.x || 0) * .4, bloodDice() * (kind === 'sand' ? 2.2 : .8), (bloodDice() - .5) * 2 + (v?.z || 0) * .4, kind === 'sand' ? '#b08d5c' : '#bda27c', .22 + bloodDice() * .2, .8 + bloodDice() * .6, 2.6, .26); return; } fluff?.puff(m.e.p, kind, n, v, m.floor > -1e8 ? m.floor : m.e.p.y - m.c); }

/* ---------- being hit ---------- */
function harm(m, n, dir, slot) {
  const s = m.e.state; m.flash = .1; if (m.mode === 'dizzy') n *= 2; if (m.mode === 'roll') n *= .25; sound(m, 'mobThud', .7); puff(m, 'stuffing', 3 + Math.min(9, n / 4), dir); if (slot === 'head') n *= 1.3;
  s.hp -= n; touch(m.e); if (s.hp <= 0 && m.mode !== 'dead') die(m, dir); return n;
}
function die(m, dir) { letGo(m); giveBack(m, dir); m.e.state.hp = 0; limp(m); go(m, 'dead'); m.still = 0; sound(m, 'mobDeflate', .8); puff(m, 'stuffing', 14, dir); puff(m, 'dust', 5); puff(m, 'goo', 4, dir); doll(m); emit('sagdown', m.e, dir); }
/* ---------- the dead are dolls: a sack with a head, two arms and two legs on ball joints, each a body of its own. At most five at a time; older ones stiffen where they lie ---------- */
const PARTS = [[HEAD, .1], [ARML, .07], [ARMR, .07], [LEGL, .12], [LEGR, .12]], END = { [ARML]: HANDL, [ARMR]: HANDR, [LEGL]: FOOTL, [LEGR]: FOOTR }, dolls = [], bitsOf = new Map(), eu = new T.Euler();
const M5 = new T.Matrix4(), bitShape = ({ k, i }) => { const R = RIG[k], P0 = R.pivot[i], f = PARTS.find(x => x[0] === i)[1]; if (i === HEAD) return [{ t: 'ball', r: Math.min(...R.head[1]) * .42, at: R.head[0].map((v, j) => v - P0[j]), mass: K[k].mass * f, friction: .8 }]; const v = V(...R.pivot[END[i]]).sub(d.set(...P0)).multiplyScalar(i === LEGL || i === LEGR ? 1.7 : 1.55), l = v.length(), rad = clamp(l * .15, .05, .14); eu.setFromQuaternion(new T.Quaternion().setFromUnitVectors(UP, v.clone().normalize())); return [{ t: 'cap', r: rad, h: Math.max(.03, l - rad), at: v.multiplyScalar(.52).toArray(), rot: [eu.x, eu.y, eu.z], mass: K[k].mass * f, friction: .8 }]; };
const BIT = define('sagbit', { mass: 5, tags: ['mob', 'nograb', 'limb'], nosave: true, layer: LAYER.MOB, hits: LAYER.GROUND | LAYER.CAR | LAYER.ITEM, feel: 500, drag: .12, spin: 2.4, state: { of: 0, i: HEAD, k: 'dawdler' }, shape: e => bitShape(e.state), spawned(e) { const s = e.state; e.def = Object.create(BIT, { mass: { value: K[s.k].mass * PARTS.find(x => x[0] === s.i)[1] } }); let o = bitsOf.get(s.of); if (!o) bitsOf.set(s.of, o = {}); o[s.i] = e; }, removed(e) { const o = bitsOf.get(e.state.of); if (o?.[e.state.i] === e) delete o[e.state.i]; } });
function doll(m) {
  if (!G.host || m.doll || m.mode === 'roll') return; m.doll = true; const e = m.e, B = e.body, R = RIG[m.kind], y0 = R.pivot[HIPS][1], y1 = R.pivot[HEAD][1], rad = m.k.r * .8, C = B.collider(0); C.setShape(new G.R.Capsule(Math.max(.03, (y1 - y0) / 2 - rad * .45), rad)); C.setTranslationWrtParent({ x: 0, y: (y0 + y1) / 2 - m.c, z: 0 }); C.setMass(m.k.mass * .52); const l = B.linvel();
  for (const [i] of PARTS) if (!(e.state.cut >> (i >> 1) & 1)) { const { b0, at } = loose(m, i); hang(b0, e, { at, own: [0, 0, 0], strength: 105 * m.k.mass, slot: 'limb' }); }
  dolls.push(m); if (dolls.length > 5) stiffen(dolls.shift());
}
function loose(m, i) { const e = m.e, R = RIG[m.kind], l = e.body.linvel(), pv = R.pivot[i], at = [pv[0], pv[1] - m.c, pv[2]], j = i * 7; q2.setFromEuler(eu.set(m.pose[j], m.pose[j + 1], m.pose[j + 2])); q.copy(e.q).multiply(q2); a.set(...at).applyQuaternion(e.q).add(e.p); const b0 = spawn('sagbit', { pos: a.toArray(), rot: q.toArray(), vel: [l.x, l.y, l.z], state: { of: e.id, i, k: m.kind } }); return { b0, at }; }
/* Heads, arms and legs come off (only of those that are made for it, art/dead.js). state.cut says which, for everybody; what came off is the same little body as the limb of a doll, only that nothing holds it any more. An arm can go while its owner still walks */
const LIMB = [HEAD, ARML, ARMR, LEGL, LEGR], armsOf = s => 2 - (s.cut >> 2 & 1) - (s.cut >> 3 & 1), D0 = V(), P1 = V(), P2 = V(), Q1 = new T.Quaternion();
function sever(m, i, dir, v = 4) {
  const s = m.e.state, l = i >> 1; if (!G.host || !RIG[m.kind].soft || m.e.gone || s.cut >> l & 1) return false; const o = bitsOf.get(m.e.id)?.[i], b0 = o || loose(m, i).b0; s.cut = (s.cut || 0) | 1 << l; touch(m.e); if (o) unhang(o);
  D0.copy(dir || UP).setY(0); if (D0.lengthSq() < .01) D0.set(R3() - .5, 0, R3() - .5); D0.normalize(); const k = b0.body?.mass() || 1, side = i === HEAD ? 0 : i >> 1 & 1 ? -1 : 1; P1.set(side * 1.3, 0, 0).applyQuaternion(m.e.q); b0.body?.applyImpulse({ x: (D0.x * v + P1.x + (R3() - .5)) * k, y: (1.6 + v * .28 + R3()) * k, z: (D0.z * v + P1.z + (R3() - .5)) * k }, true); b0.body?.setAngvel({ x: (R3() - .5) * 16, y: (R3() - .5) * 9, z: (R3() - .5) * 16 }, true);
  const from = { e: { p: P2.copy(b0.p) }, floor: m.floor, c: m.c }; puff(from, 'goo', 14, dir); G.sfx.play(i === HEAD ? 'gorePop' : 'goreTear', b0.p, 1, .9 + R3() * .2); if (s.hp > 0) sound(m, 'mobYelp', 1, .95); if (i >= LEGL) m.hop = 0; return true;
}
// which of them somebody hit: the spot, seen from the body as it stands or lies. 0: the trunk
function limbAt(m, p) { if (!p) return 0; const R = RIG[m.kind].pivot; P1.copy(p).sub(m.e.p).applyQuaternion(Q1.copy(m.e.q).invert()); const x = P1.x, y = P1.y + m.c; return y > R[HEAD][1] - .04 ? HEAD : y > R[HANDL][1] - .30 && Math.abs(x) > R[ARML][0] - .055 ? x > 0 ? ARML : ARMR : y < R[LEGL][1] - .05 ? x > 0 ? LEGL : LEGR : 0; }
function tear(m, n, D, p, was) {                                        // after the blow: n is what it took. One leg may go while he lives: he hops on
  const dead = m.mode === 'dead'; if (!RIG[m.kind].soft) return; if (n > 90 && dead && was !== 'dead' && !p) { let k = 1 + Math.floor(R3() * 3); for (const i of LIMB.slice().sort(() => R3() - .5)) if (k-- > 0) sever(m, i, D, 5 + R3() * 3); return; }
  const i = limbAt(m, p); if (m.kind === 'heaver') n *= .6; /* thick bones */ if (!i || n < 13) return; const odds = i === HEAD ? dead ? clamp((n - 8) / 42, .2, 1) : 0 : i <= ARMR ? clamp((n - 6) / 55, .12, .9) : dead ? clamp((n - 6) / 70, .1, .8) : m.e.state.cut & 48 ? 0 : clamp((n - 10) / 75, .08, .7); if (R3() < odds) sever(m, i, D, clamp(n / 14, 2, 6));
}
function stiffen(m, all = false) { const o = bitsOf.get(m.e.id), cut = m.e.state.cut || 0; m.doll = false; if (!o) return; m.stiff = true; for (const k in o) if (all || !(cut >> (k >> 1) & 1)) remove(o[k]); if (all || !cut) bitsOf.delete(m.e.id); const i = dolls.indexOf(m); if (i >= 0) dolls.splice(i, 1); }
const pulled = m => { const o = bitsOf.get(m.e.id); for (const p of G.players.values()) if (p.tug && (p.tug.root === m.e || (o && p.tug.root?.state.of === m.e.id))) return p; return null; };
const slotAt = (m, by) => { const L = by?.look; if (L?.e === m.e && L.p) { const h = (L.p.y - m.e.p.y + m.c) / (2 * m.c); return h > .72 ? 'head' : h < .25 ? 'foot' : 'chest'; } const r = R3(); return r < .4 ? 'head' : r < .85 ? 'chest' : 'foot'; };
/* J: the push in newton seconds. A blow with a body behind it has already pushed (contacts did); one without gets its push here. */
function struck(m, n, dir, by, weapon, J) {
  if (!G.host) return; const D = a.copy(dir || UP).clone(); if (D.lengthSq() < 1e-6) D.set(0, 1, 0); D.normalize(); const real = J !== undefined, j = real ? J : (n / 2.6) ** 1.67, slot = slotAt(m, by), B = m.e.body, was = m.mode, k = m.k, hy = { head: .8, chest: .35, foot: -.75 }[slot] * m.c, extra = j * (real ? .55 : 1.3);
  const shoveIt = () => B.applyImpulseAtPoint({ x: D.x * extra, y: extra * .22, z: D.z * extra }, b.set(0, LOOSE.has(m.mode) ? 0 : hy, 0).applyQuaternion(m.e.q).add(m.e.p), true); const spot = by?.look?.e === m.e && by.look.p ? by.look.p.clone() : null; if (was === 'dead') { puff(m, 'stuffing', 3, dir); shoveIt(); tear(m, n, D, spot, was); return; }
  harm(m, n, D, slot); tear(m, n, D, spot, was); emit('noise', m.e.p, .18, m.e); if (by?.pos) { m.hear = V().copy(by.pos); m.hearT = 9; m.bored = 0; } if (was === 'sleep') { m.doze = 9; return; } giveBack(m, D); if (m.e.state.cling) { m.grip -= .3 + n * .012; if (m.grip <= 0 || m.mode === 'dead') fallOff(m, D); return; } if (m.snag?.part && j > 18) free(m);
  if (was === 'roll') return void B.applyImpulse({ x: D.x * extra, y: 0, z: D.z * extra }, true); shoveIt(); m.grace = .3; if (m.mode === 'dead' || LOOSE.has(was)) return;
  m.wob = Math.min(1, m.wob + j / k.mass * ({ head: 1.5, chest: 1.05, foot: 1.9 }[slot])); if (m.wob > .97) return flop(m, null, 0, .7); if (m.kind === 'heaver' && m.wob < .2) return; if (j > 5) go(m, 'stagger');
}
const fastest = (m, C) => { const l = m.e.body.linvel(); return (cars.get(C?.id)?.sp || 0) + Math.hypot(l.x, l.y, l.z) + 1; };      // squeezed between a car and the road the push says nothing about the speed: "crashes" at 450 km/h
// A car, or something else with an engine's worth of momentum, arrives.
function rammed(m, car, rel, told) {
  if (m.grace > 0 && !told) return; const e = m.e, r = cars.get(car.id), cv = r?.v || a.set(0, 0, 0), sp = rel, mass = m.k.mass, light = clamp(1.12 - mass / 620, .55, 1.08); m.grace = .5; b.copy(e.p).sub(car.p); b.y = 0; b.normalize(); const dir = c.copy(cv).setY(0); if (dir.lengthSq() < 1) dir.copy(b); dir.normalize(); const D = dir.clone(), out = b.clone(), side = D.x * out.z - D.z * out.x;
  letGo(m); giveBack(m, D); const before = m.mode; if (before === 'sleep') unbury(m); const iron = G.weld?.toward(car, out) || 0; harm(m, Math.max(0, sp - 3) * 8 * (1 + iron * .3), D, 'chest'); G.sfx.play('mobRunOver', e.p, clamp(sp / 14, .3, 1), clamp(1.3 - mass / 400, .6, 1.3)); puff(m, 'stuffing', Math.min(18, 3 + sp), D); puff(m, 'dust', 4); if (m.mode === 'dead' && before !== 'dead' && sp > 10) { let k = sp > 25 ? 3 : sp > 17 ? 2 : 1; for (const i of LIMB.slice().sort(() => R3() - .5)) if (k > 0 && R3() < .75) { k--; sever(m, i, D, sp * .45); } }
  flop(m, null, clamp(sp * .5, 1, 8), clamp(sp * .16, .7, 2.4)); if (sp > 4) e.body.applyImpulse({ x: (cv.x - e.body.linvel().x) * mass * .25, y: mass * Math.min(3.2, sp * .17) * light, z: (cv.z - e.body.linvel().z) * mass * .25 }, true);       // the bumper did the rest
  if (!told) { mine = true; emit('crash', car, sp * clamp(Math.sqrt(mass / 1100) * .85, .1, .5) * (1 - iron * .2), e.p.clone(), e); mine = false; } emit('noise', e.p, clamp(sp / 24, .1, .5), e);
  if (sp > 3.5 && sp < 17 && Math.abs(side) < .55 && mass < 90 && R3() < .28) hook(m, car);
}
/* A car that only creeps does not knock anybody over, it pushes at the knees: the feet stay where they are, balance goes, the faster the push the sooner, and down they go, away from the bumper. The big ones hold out longest.
   Whoever lies in front of it is not shoved along the road: the car goes over them, and every wheel that does so is felt by both. */
const touching = m => { if (!m.felt) return null; if (G.time - m.felt < .2) return cars.get(m.feltBy); if (m.mode !== 'stagger' || G.time - m.felt > .6) return null; const r = cars.get(m.feltBy); if (r && r.sp > .4 && gapTo(m, r.e) < .15) { m.felt = G.time; return r; } return null; };      // a car that keeps on pushing evenly is too soft for a contact to be told
function pressed(m, r, dt) {
  const e = m.e, k = m.k, x = e.p.x - r.e.p.x, z = e.p.z - r.e.p.z, push = (r.v.x * x + r.v.z * z) / (Math.hypot(x, z) || 1); if (push < .6) return false;
  if (!m.planted) grip(m, .5); m.planted = G.time + .3; m.wob = Math.min(1, m.wob + dt * (1.15 + push * 2.4 * Math.sqrt(80 / k.mass))); if (m.wob > .25 && m.mode !== 'stagger' && m.mode !== 'rise') { free(m); sound(m, 'mobYelp', .7, 1.1); go(m, 'stagger'); } if (m.wob < .97) return false;
  const l = r.sp || 1, D = V(r.v.x / l, 0, r.v.z / l); giveBack(m, D); m.planted = 0; m.grace = .5; const w = 1.5 + push * .25, o = l * .85 + w * m.c * .6; flop(m, { x: D.x * o, y: 0, z: D.z * o }, 0, .9 + push * .15); e.body.setAngvel({ x: D.z * w, y: (R3() - .5) * 1.5, z: -D.x * w }, true); harm(m, 1 + push * 2.6, D, 'chest'); emit('noise', e.p, .12, e); return true;
}
const CREEP = 7;                                                      // m/s: anything faster throws them about instead (rammed)
function under(m, r) {
  const e = m.e, c0 = G.cars?.[r.e.state.body]; q.copy(r.e.q).invert(); d.copy(e.p).sub(r.e.p).applyQuaternion(q); if (r.e.gone || !c0 || Math.abs(d.x) > c0.W / 2 + m.c || Math.abs(d.z) > c0.L / 2 + m.c + .2 || Math.abs(d.y) > 2) { m.under = null; mask(m, ALL); e.body.setAngularDamping(1.4); return; }
  if (r.sp < .3) return; c.copy(UP).applyQuaternion(e.q).applyQuaternion(q); const half = Math.max(.05, m.c - m.k.r);      // the body as a line in the car's own space
  for (const slot in c0.slots) { if (!slot.startsWith('wheel') || !r.e.rt?.slots?.[slot]?.def.round || G.time < (m.rolled?.[slot] || 0)) continue; const at = c0.slots[slot].at, t = clamp((at[0] - d.x) * c.x + (at[2] - d.z) * c.z, -half, half), far = Math.hypot(at[0] - d.x - c.x * t, at[2] - d.z - c.z * t); if (far > m.k.r * .6 + .14) continue;
    (m.rolled ||= {})[slot] = G.time + .9; const B = r.e.body, M = B.mass(); a.set(...at).applyQuaternion(r.e.q).add(r.e.p); B.applyImpulseAtPoint({ x: 0, y: M * (.22 + Math.min(r.sp, 4) * .07), z: 0 }, { x: a.x, y: a.y, z: a.z }, true); const D = V(r.v.x, 0, r.v.z).normalize(); G.sfx.play('mobRunOver', e.p, clamp(.35 + r.sp * .07), clamp(1.25 - m.k.mass / 400, .6, 1.3)); puff(m, 'stuffing', 8, D); emit('noise', e.p, .2, e); if (m.mode !== 'dead') { harm(m, 10 + Math.min(r.sp, CREEP) * 3, D, 'chest'); if (m.mode === 'dead') return; sound(m, 'mobYelp', .8, .9); } }
}
function hook(m, car) {                                                // caught on the bumper by the belt loops: comes along for a while
  d.copy(m.e.p).sub(car.p).applyQuaternion(q.copy(car.q).invert()); d.y = Math.max(.35, d.y * .7); const h = a.copy(d).applyQuaternion(car.q).add(car.p).sub(m.e.p).applyQuaternion(q.copy(m.e.q).invert());      // the same point on both, as they are now: any gap between the two is a blow for the car
  m.snag = { car, joint: G.phys.createImpulseJoint(G.R.JointData.spherical({ x: d.x, y: d.y, z: d.z }, { x: h.x, y: h.y, z: h.z }), car.body, m.e.body, true), t: 1 + R3() * 3 }; sound(m, 'mobYelp', .8);
}
function free(m) { const s = m.snag; m.snag = null; if (s && s.joint && (s.part || s.car).body && m.e.body && s.joint.isValid()) G.phys.removeImpulseJoint(s.joint, true); }

/* ---------- holding on to cars ---------- */
const seatsOf = car => car.def.seats?.(car) || [], riders = function* (car) { const S = seatsOf(car); for (const p of G.players.values()) if (p.seat?.to === car.id && !p.dead && !S[p.seat.i]?.shut) yield p; };      // behind armour nobody gets at them
function cast(m, car, th, z) { a.set(Math.cos(th) * 3, .85 + Math.sin(th) * 3, z).applyQuaternion(car.q).add(car.p); b.set(0, .85, z).applyQuaternion(car.q).add(car.p).sub(a); const far = b.length(); b.normalize(); const h = ray(a, b, far, LAYER.CAR); return h?.e === car ? h : null; }
function grabOn(m, car) {
  d.copy(m.e.p).sub(car.p).applyQuaternion(q.copy(car.q).invert()); m.th = Math.atan2(d.y - .85, d.x); if (m.th < -1.2 && m.th > -PI / 2) m.th = -.1; else if (m.th <= -PI / 2) m.th = PI + .1; m.cz = clamp(d.z, -1.9, 1.9); let h = cast(m, car, m.th, m.cz); if (!h) { m.cz *= .5; h = cast(m, car, m.th, m.cz); } if (!h) return false;
  letGo(m); m.e.state.cling = { to: car.id, at: [0, 0, 0], q: [0, 0, 0, 1] }; m.grip = 1; m.bite = 0; m.e.body.setBodyType(G.R.RigidBodyType.KinematicPositionBased, true); mask(m, LAYER.ITEM); stick(m, car, h, 1); go(m, 'cling'); sound(m, 'mobSuck', .9); emit('noise', m.e.p, .1, m.e); return true;
}
function stick(m, car, h, dz) { const s = m.e.state.cling; q.copy(car.q).invert(); d.copy(h.p).sub(car.p).applyQuaternion(q); c.copy(h.n).applyQuaternion(q); s.at = [d.x, d.y, d.z]; q2.setFromUnitVectors(UP, c); s.q = q2.multiply(q.setFromAxisAngle(UP, m.turn = lerp(m.turn || 0, Math.atan2(m.dth || 0, dz || .001), .3))).toArray(); touch(m.e); }
function crawl(m, car) {                                               // round the bodywork in polar coordinates, towards the nearest window with somebody behind it
  let best = null, bd = 9; const S = seatsOf(car), hw = Math.abs(m.e.state.cling.at[0]) || .9; for (const p of riders(car)) { const s = S[p.seat.i]; if (!s) continue; for (const k of [1, -1]) { const th = Math.atan2(s.at[1] + .1 - .85, k * .9), t = th < -1 ? th + TAU : th, dd = Math.abs(t - m.th) + Math.abs(s.at[2] - m.cz) + (k * s.at[0] < -.05 ? 1 : 0); if (dd < bd) { bd = dd; best = { p, th: t, z: s.at[2] + .1, side: k * s.at[0] >= -.05 }; } } }
  m.victim = best; if (!best) { if (m.mode === 'knock') go(m, 'cling'); const p = nearest(m.e.p); if (!p || flat(p.pos, m.e.p) > 16) return; if (!p.seat && flat(p.pos, m.e.p) < 5 && m.cool <= 0) { const n = c.copy(p.pos).sub(m.e.p).normalize().clone(); letGo(m); m.e.body.setLinvel({ x: n.x * 6, y: 3, z: n.z * 6 }, true); go(m, 'leap', 'player'); } return; }
  const dth = clamp(best.th - m.th, -.07, .07), dz = clamp(best.z - m.cz, -.08, .08), there = Math.abs(best.th - m.th) < .09 && Math.abs(best.z - m.cz) < .1; m.crawling = !there; if (there) { if (m.mode !== 'knock') { go(m, 'knock'); m.bite = 0; } return; } if (m.mode === 'knock') go(m, 'cling'); m.th += dth; m.cz += dz; m.dth = -Math.sign(Math.cos(m.th)) * dth / .07 * .08; const h = cast(m, car, m.th, m.cz); if (h) stick(m, car, h, dz);
}
function letGo(m) { const s = m.e.state; if (!s.cling) return; const r = cars.get(s.cling.to); s.cling = null; m.victim = null; touch(m.e); const B = m.e.body; B.setBodyType(G.R.RigidBodyType.Dynamic, true); mask(m, ALL); if (r) B.setLinvel({ x: r.v.x, y: r.v.y, z: r.v.z }, true); m.grace = .6; m.cool = 1.5; }
function fallOff(m, dir) { const r = cars.get(m.e.state.cling?.to), bang = !m.e.state.cling; a.set(0, 1, 0).applyQuaternion(m.e.q); const n = a.clone(); letGo(m); if (bang) return; sound(m, 'mobYelp', .9, 1.2); flop(m, { x: (r?.v.x || 0) * .9 + n.x * 3.4 + (dir?.x || 0) * 2, y: (r?.v.y || 0) + 2.4 + n.y * 1.5, z: (r?.v.z || 0) * .9 + n.z * 3.4 + (dir?.z || 0) * 2 }, 7, 1); m.grace = .7; }

/* ---------- borrowing things ---------- */
const wantable = e => e.body && !e.mount && !e.holder && !e.def.fixed && !e.def.parts && !e.sag && e.def.mass <= 28 && !is(e, 'nograb') && !e.kind.startsWith('scrap_'), TASTE = { mirror: 4, lampL: 3, lampR: 3, exhaust: 2, bumperF: 1.5, bumperB: 1.5, roof: 5, hood: 1, trunk: 1 };
function fancy(m, p) {                                                 // something lying near you or your car, sometimes something still attached to it, sometimes what you are holding
  let best = 0, bs = 0; for (const e of G.ents.values()) { let s = 0; if (wantable(e)) { const near = flat(e.p, p.pos); if (near > 18 || flat(e.p, m.e.p) > 45) continue; s = (is(e, 'cargo') ? 5 : is(e, 'part') || is(e, 'tool') || is(e, 'can') ? 4 : is(e, 'food') || is(e, 'drink') ? 3 : 1.4) / (1 + flat(e.p, m.e.p) * .06); } else if (e.mount && TASTE[e.mount.slot] && night() * m.bold + .35 > .75) { const car = cars.get(e.mount.to); if (!car || car.sp > 1 || flat(car.e.p, p.pos) > 40 || flat(car.e.p, m.e.p) > 50) continue; s = TASTE[e.mount.slot] * .7; } if (s && (s *= .6 + hash(e.id, m.e.id) * .8) > bs) { bs = s; best = e.id; } }
  const h = get(p.held); if (h && h.def.mass < 14 && 2.2 > bs) best = h.id; return best;
}
function take(m, it) { const p = it.holder && G.players.get(it.holder); if (p) drop(p); if (it.mount) unmount(it); mount(it, m.e, 'loot', [0, 2.32 - m.c, .05], [0, 0, 0, 1]); m.e.state.loot = it.id; go(m, 'carry'); m.runT = 18 + R3() * 8; sound(m, 'mobSnicker', 1); }
function giveBack(m, dir) { const id = m.e.state.loot; if (!id) return; m.e.state.loot = 0; touch(m.e); const it = get(id); if (it?.mount?.to === m.e.id) unmount(it, [(dir?.x || 0) * 2, 2.6, (dir?.z || 0) * 2]); }

/* ---------- senses ---------- */
const alive = p => p.hp > 0 && !p.dead;
function nearest(o) { let best = null, bd = 1e9; for (const p of G.players.values()) if (alive(p)) { const l = p.pos.distanceToSquared(o); if (l < bd) { bd = l; best = p; } } return best; }
function glare(m) {                                                    // how much somebody's beam is in my eyes
  if (night() < .3) return null; for (const r of cars.values()) if (r.e.state.lights) { a.copy(m.e.p).sub(r.e.p); b.set(0, 0, 1).applyQuaternion(r.e.q); const l = a.dot(b); if (l > 1 && l < 42 && a.addScaledVector(b, -l).setY(0).length() < .9 + l * .36) return r.e.p; }
  for (const e of torches) { const p = e.holder && G.players.get(e.holder), o = p ? p.eye : e.p; a.copy(m.e.p).sub(o); if (p) b.copy(p.dir); else b.set(0, 0, 1).applyQuaternion(e.q); const l = a.dot(b); if (l > .5 && l < 26 && a.addScaledVector(b, -l).setY(0).length() < .5 + l * .3) return o; } return null;
}
function spots(m, p) {                                                 // eyes and ears
  const l = p.pos.distanceTo(m.e.p), car = p.seat && cars.get(p.seat.to); let see = m.k.see * (1 - dusty() * .6) * (1 - wet() * .25) * (1 + night() * (m.bold - .8) * .5); if (p.duck > .25) see *= .5; if (car) see = Math.max(see, car.e.state.on ? 55 : 0) * (car.e.state.lights && night() > .4 ? 1.7 : 1); a.copy(p.pos).sub(m.e.p); if (l > 7 && a.x * Math.sin(m.yaw) + a.z * Math.cos(m.yaw) < -.1 * l) see *= .45; return l < see;
}
const watchedBy = m => { for (const p of G.players.values()) { if (p.dead) continue; a.copy(m.e.p).sub(p.eye); const l = a.length(); if (l < 28 && a.dot(p.dir) / l > .9) return p; } return null; };
function hush(m) { const f = nearFire(m); return f && { x: f.x, z: f.z, r: f.r }; }
function nearFire(m) { if (m.kind === 'heaver' || m.kind === 'trundle') return null; for (const f of fires) if (flat(f, m.e.p) < f.r + 1.2) return f; return null; }

/* ---------- thinking, eight times a second each ---------- */
function toward(m, p, speed) { m.gx = p.x; m.gz = p.z; m.want = speed; }
function away(m, p, speed, wobble = .5) { const dx = m.e.p.x - p.x, dz = m.e.p.z - p.z, l = Math.hypot(dx, dz) || 1, an = Math.atan2(dx, dz) + Math.sin(m.t * 2.2 + m.e.id) * wobble; m.gx = m.e.p.x + Math.sin(an) * 8; m.gz = m.e.p.z + Math.cos(an) * 8; m.want = speed; return l; }
function gapTo(m, car) { a.copy(m.e.p); a.y = Math.max(car.p.y + .35, Math.min(a.y, car.p.y + 1)); b.copy(car.p); b.y = a.y; d.copy(m.e.p).sub(car.p).applyQuaternion(q.copy(car.q).invert()); b.set(0, d.y > 0 ? .6 : .6, clamp(d.z, -1.6, 1.6)).applyQuaternion(car.q).add(car.p); b.sub(a); const l = b.length(); b.normalize(); const h = ray(a, b, l, LAYER.CAR); m.lx = d.x; m.lz = d.z; return m.gap = h?.e === car ? h.d - m.k.r : l; }
function think(m) {
  const e = m.e, s = e.state, k = m.k, mode = m.mode, wk = curve(kmOf(e.p)); m.bold = wk.bold; m.spd = wk.speed * (e.state.cut & 48 ? .62 : 1) * (1 + night() * .1 * wk.bold) * (m.kind === 'dawdler' ? 1 - wet() * .25 : 1) * ((G.weather?.temp ?? 20) < 0 ? .82 : 1); m.floor = floorAt(e.p);
  if (s.cling) { const r = cars.get(s.cling.to); if (!r) return letGo(m), go(m, 'chase'); return crawl(m, r.e); }
  if (mode === 'sleep') { for (const r of cars.values()) { const l = flat(r.e.p, e.p); if (l < 1.7) m.doze = 9; else if (l < 15 && r.e.state.on) m.doze += (.03 + r.sp * .008) * (1 - l / 15); } m.doze = Math.max(0, m.doze - .006); if (m.doze > .45 && R3() < .1) sound(m, 'mobSnort', .6); else if (R3() < .035) sound(m, 'mobSnore', .5); return; }
  if (LOOSE.has(mode) || mode === 'roll' || LAST[mode] || mode === 'windup' || mode === 'pry' || mode === 'heave' || mode === 'flee' || mode === 'yank') return;
  const p = m.bored > 0 ? null : m.who = nearest(e.p), sees = p && spots(m, p), l = p ? flat(p.pos, e.p) : 1e9, car = p?.seat && cars.get(p.seat.to), run = k.run * m.spd; if (sees) { m.mem = 5; } const hot = nearFire(m);
  if (mode === 'warm' && !hot) return go(m, 'idle'); if (hot && mode !== 'flee') { const f = flat(hot, e.p); if (f < hot.r - .6) return away(m, hot, run * .7, .1); if (m.kind === 'dawdler' || m.kind === 'napper') { m.face = hot; if (mode !== 'warm') go(m, 'warm'); return; } if (p && flat(p.pos, hot) < hot.r + .5) { m.face = hot; if (mode !== 'idle') go(m, 'idle'); return; } }
  if ((m.kind === 'skitter' || m.kind === 'pilfer' || m.kind === 'limpet') && m.cool <= 0 && !s.loot) { const g = glare(m); if (g) { m.dazzle = V().copy(g); m.cool = 3.5; sound(m, 'mobHiss', .7); return go(m, 'cower'); } }
  if (m.kind === 'pilfer') return burgle(m, p, sees, l, run); if (m.kind === 'napper') return grope(m, p, l, run);
  if (!p || (!(m.mem > 0) && !(m.hearT > 0))) { m.mem = 0; return stroll(m); }
  if (mode === 'idle' || mode === 'stroll') { m.face = p.pos; if (R3() < .8) sound(m, { dawdler: 'mobWake', skitter: 'mobChitter', heaver: 'mobHuff', limpet: 'mobSquelch', trundle: 'mobRattle' }[m.kind], .8); return go(m, 'notice'); }
  if (R3() < .02) sound(m, { dawdler: 'mobMoan', skitter: 'mobChitter', heaver: 'mobHuff', limpet: 'mobSquelch', trundle: 'mobRattle' }[m.kind], .6);
  if (!(m.mem > 0)) { if (mode !== 'seek') go(m, 'seek'); toward(m, m.hear, lerp(k.walk, k.run, .5) * m.spd); if (flat(m.hear, e.p) < 2) m.hearT = 0; return; }
  if (mode !== 'chase') go(m, 'chase');
  if (car) return siege(m, p, car, run); m.gap = 9;
  if (m.kind === 'trundle') { m.face = p.pos; if (m.cool <= 0 && l > 4.5 && l < 19) { sound(m, 'mobCurl', 1); return go(m, 'curl'); } if (l < 4.5) { if (l < k.reach + .2 && m.cool <= 2.2) return go(m, 'windup', 'player'); return away(m, p.pos, 2.6, .2); } return toward(m, p.pos, k.walk * 2.4 * m.spd); }
  if (l < k.reach + .15 && Math.abs(p.pos.y - e.p.y) < 1.9 && m.cool <= 0) return go(m, 'windup', 'player');
  toward(m, p.pos, run); if (m.kind === 'skitter' && l > 5) { const an = Math.atan2(p.pos.x - e.p.x, p.pos.z - e.p.z) + Math.sin(G.time * 2.6 + e.id) * .75; m.gx = e.p.x + Math.sin(an) * 6; m.gz = e.p.z + Math.cos(an) * 6; } if (l < k.reach * .7) m.want = 0;
}
function siege(m, p, car, run) {                                       // the food is in the tin
  const C = car.e, l = flat(C.p, m.e.p), gap = l < 6.5 ? gapTo(m, C) : 9; m.face = null;
  if (car.sp > 9 && l > 30) { m.mem = Math.min(m.mem, 1.2); } if (C.state.fire && gap < 2) return away(m, C.p, run * .7);
  if (m.kind === 'limpet') { if (gap < 2.7 && m.cool <= 0 && Math.abs(car.v.length()) < 14) { b.copy(C.p).sub(m.e.p).setY(0).normalize(); m.e.body.setLinvel({ x: car.v.x + b.x * 5.5, y: 3.4, z: car.v.z + b.z * 5.5 }, true); m.onto = C.id; m.grace = .8; return go(m, 'leap', 'car'); } a.copy(C.p).addScaledVector(car.v, clamp(l / 9, 0, 1)); return toward(m, a, run * (car.sp > 6 ? 1.5 : 1)); }
  if (m.kind === 'heaver' && car.sp < 2.4) { const sd = Math.sign(m.lx ?? 1) || 1; if (gap < .75 && Math.abs(m.lz) < 1.1 && up(C) > .55) { m.side = sd; m.heat = 0; m.hold = C.id; return go(m, 'heave'); } a.set(sd * 1.9, 0, 0).applyQuaternion(C.q).add(C.p); if (l < 7 && Math.abs(m.lz) < 1.2) a.copy(C.p); return toward(m, a, run); }
  if (m.kind === 'trundle') { m.face = C.p; if (m.cool <= 0 && l > 6 && l < 22) { sound(m, 'mobCurl', 1); return go(m, 'curl'); } if (l < 6) return away(m, C.p, 3, .2); return toward(m, C.p, 2.6); }
  if (gap < .75 && m.cool <= 0 && car.sp < 4 && !m.snag && m.kind !== 'skitter' && R3() < .5) { const it = handhold(m, C); if (it) { m.pullAt = it.id; m.hold = C.id; m.face = C.p; return go(m, 'yank'); } }
  if (gap < .6 && m.cool <= 0 && car.sp < 4) { m.face = C.p; return go(m, 'windup', 'car'); } a.copy(C.p).addScaledVector(car.v, clamp(l / 12, 0, .8)); toward(m, a, run);
}
const up = e => 1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z);
function stroll(m) {
  m.face = null; if (night() > .4 && R3() < .04) for (const r of cars.values()) if (r.e.state.lights && flat(r.e.p, m.e.p) < 110) { m.hear = V().copy(r.e.p); m.hearT = 6; }
  m.rove -= 8 / 60; if (m.rove > 0) return; m.rove = 2.5 + R3() * 6; if (R3() < .55) { if (m.mode !== 'idle') go(m, 'idle'); m.want = 0; return; } const an = R3() * TAU, l = 3 + R3() * 9; if (m.mode !== 'stroll') go(m, 'stroll'); toward(m, a.set(m.home.x + Math.sin(an) * l, 0, m.home.z + Math.cos(an) * l), m.k.walk * m.spd);
}
function burgle(m, p, sees, l, run) {
  const e = m.e, s = e.state; if (s.loot) { if (m.mode !== 'carry') go(m, 'carry'); const from = p?.pos || m.home; away(m, from, run, .45); if (m.runT < 0 || flat(from, e.p) > 110) { giveBack(m); m.bored = 60; return go(m, 'cheer'); } if (R3() < .03) sound(m, 'mobSnicker', .8); return; }
  if (!p || l > 75) return stroll(m); const w = watchedBy(m);
  if (w && l < 28) { m.watched += 8 / 60; if (l < 4.5 || m.watched > 7) { m.watched = 0; m.dazzle = V().copy(w.pos); sound(m, 'mobYelp', .8); return go(m, 'flee'); } if (m.mode !== 'freeze') { go(m, 'freeze'); sound(m, 'mobCreak', .4); } return; }
  m.watched = Math.max(0, m.watched - .05); if (!sees && !m.prey) return stroll(m); let it = get(m.prey); if ((m.look -= 8 / 60) < 0 || !it) { m.look = .7; m.prey = fancy(m, p); it = get(m.prey); } if (!it) { if (l > 16) return m.mode === 'chase' || go(m, 'chase'), toward(m, p.pos, 2.4); return stroll(m); }
  if (m.mode !== 'chase') go(m, 'chase'); it.mesh.getWorldPosition(b); const f = Math.hypot(b.x - e.p.x, b.z - e.p.z), arm = it.mount ? 1.5 : 1.1; if (it.mount && f < 3.5) gapTo(m, get(it.mount.to)); if (f < arm || (it.mount && m.gap < .35)) { m.face = b.clone(); return go(m, 'pry', it.mount ? 'part' : 'item'); } toward(m, b, l < 12 ? 2.6 : run * .75);
}
function grope(m, p, l, run) {                                         // eyes shut: goes where the last noise was, hits whatever it bumps into
  if (!(m.hearT > 0)) { m.quiet = (m.quiet || 0) + 8 / 60; if (m.quiet > 3) { m.quiet = 0; sound(m, 'mobYawn', .9); return go(m, 'dig'); } m.want = 0; if (m.mode !== 'idle') go(m, 'idle'); return; } m.quiet = 0; if (m.mode !== 'chase') go(m, 'chase');
  if (p && !p.seat && l < m.k.reach && Math.abs(p.pos.y - m.e.p.y) < 1.6 && m.cool <= 0) { m.face = p.pos; return go(m, 'windup', 'player'); } if (p?.seat && l < 5) { const r = cars.get(p.seat.to); if (r && gapTo(m, r.e) < .5 && m.cool <= 0) { m.face = r.e.p; return go(m, 'windup', 'car'); } } m.face = null; toward(m, m.hear, flat(m.hear, m.e.p) < .8 ? 0 : run);
}

/* ---------- acting, sixty times a second ---------- */
function bite(m) {                                                     // the moment the arms come down
  const e = m.e, k = m.k, what = e.state.what, p = m.who; m.cool = m.kind === 'heaver' ? 1.5 : .75; e.state.what = what;
  if (what === 'car') { const r = p?.seat && cars.get(p.seat.to); if (!r || m.gap > .9) return; b.copy(r.e.p).sub(e.p).setY(0).normalize(); r.e.body.applyImpulseAtPoint({ x: b.x * k.mass * 1.2, y: 0, z: b.z * k.mass * 1.2 }, { x: e.p.x, y: e.p.y, z: e.p.z }, true); G.sfx.play('mobThumpCar', e.p, .9, .9 + R3() * .25); emit('hit', r.e, 3, b.clone(), e, null); m.blows = (m.blows || 0) + 1; const S = seatsOf(r.e)[p.seat.i], side = Math.sign(m.lx || 1) === Math.sign(S?.at[0] || 1), slots = G.cars?.[r.e.state.body]?.slots, slot = 'door' + (S?.at[0] > 0 ? 'L' : 'R'), gone = slots?.[slot] && ![...G.ents.values()].some(o => o.mount?.to === r.e.id && o.mount.slot === slot); if (side && (gone || m.blows % 3 === 0)) emit('hurt', p, k.dmg * (gone ? .9 : .45), 'mob'); return; }
  if (!p || p.seat && !get(p.seat.to)?.def.ride) return; const l = flat(p.pos, e.p), dy = Math.abs(p.pos.y - e.p.y);
  if (m.kind === 'heaver') { G.sfx.play('mobSlam', e.p, 1); emit('noise', e.p, .5, e); puff(m, 'dust', 14); puff(m, 'sand', 12); if (l < 3 && p.grounded && dy < 1.6) { emit('hurt', p, k.dmg * clamp(1.25 - l / 4), 'mob'); shove(p, e.p, 5, 3.5); } return; }
  if (l < k.reach + .4 && dy < 1.7) { emit('hurt', p, k.dmg * (e.state.cut ? [.35, .65, 1][armsOf(e.state)] : 1), 'mob'); shove(p, e.p, 1.7, 0); G.sfx.play('mobSwipe', e.p, .8); }
}
const shove = (p, from, h, y) => { const l = flat(p.pos, from) || 1; p.vel.x += (p.pos.x - from.x) / l * h; p.vel.z += (p.pos.z - from.z) / l * h; if (y) { p.vel.y = Math.max(p.vel.y, y); p.grounded = false; } };      // a slap does not lift you off your feet
// a flash straight into the eyes (photos.js): whoever is awake and looks that way covers its face, then runs. The big ones only stop for a moment. By day it reaches four metres
function dazzle(at, dir) {
  const far = lerp(4, 10, clamp(Math.max(night(), G.indoors || 0))); let n = 0; for (const m of sags) { const e = m.e, l = a.copy(e.p).sub(at).length(); if (l > far || a.dot(dir) < l * .72 || LOOSE.has(m.mode) || ['sleep', 'roll', 'rise', 'cower', 'flee'].includes(m.mode) || e.state.cling || Math.sin(m.yaw) * -a.x + Math.cos(m.yaw) * -a.z < l * .1) continue;
    if (G.phys.castRay(new G.R.Ray(at, a.normalize()), Math.max(.1, l - .7), true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR))) continue; n++; m.dazzle = V().copy(at); m.cool = 3; sound(m, 'mobYelp', .8); go(m, m.kind === 'heaver' ? 'stagger' : 'cower'); } return n;
}
const NEXT = {
  notice: m => { m.mem = Math.max(m.mem || 0, 4); go(m, 'chase'); }, strike: m => go(m, 'chase'), stagger: m => go(m, 'chase'), cheer: m => { go(m, 'idle'); m.cool = 1; }, shrug: m => go(m, 'idle'), dizzy: m => go(m, 'chase'), leap: m => go(m, 'chase'),
  wake: m => { m.cool = 0; m.hearT = Math.max(m.hearT, 5); if (!m.hear) { const p = nearest(m.e.p); m.hear = V().copy(p ? p.pos : m.e.p); } go(m, 'chase'); }, dig: m => { bury(m); go(m, 'sleep'); }, curl: curlUp, cower: m => go(m, 'flee'), rise: m => go(m, 'chase'),
};
function act(m, dt) {
  const e = m.e, s = e.state, B = e.body, k = m.k; m.t += dt; m.cool -= dt; m.grace -= dt; m.hearT -= dt; m.bored -= dt; if (m.mem) m.mem -= dt; m.runT -= dt;
  if (s.cling) return ride(m, dt); if (m.mode === 'sleep') { if (m.doze >= 1) { unbury(m); go(m, 'wake'); sound(m, 'mobWake', 1); if (!s.lie) puff(m, 'sand', 26); puff(m, 'dust', 8); } return; }
  const v = B.linvel();
  if (LOOSE.has(m.mode)) return lie(m, v, dt);
  // contacts have been adding up for two steps: a car, or a wall while rolling
  if (m.Jc > 0 && ++m.Jn > 2) { const J = m.Jc, C = m.Jcar, rel = Math.min(J / k.mass, fastest(m, C)); m.Jc = 0; m.Jn = 0; if (m.grace <= 0) { const r = C && cars.get(C.id); if (r) { if (m.mode === 'roll') { mine = true; emit('crash', C, rel * .3, e.p.clone(), e); mine = false; return r.sp > 5 ? rammed(m, C, rel) : bonk(m, rel); } if (rel > 2.8 && r.sp > 1.8) return rammed(m, C, rel); if (rel > 4.5) { m.wob = Math.min(1, m.wob + rel * .1); m.grace = 1; sound(m, 'mobBonk', .9, 1.2); return go(m, 'stagger'); } } else if (m.mode === 'roll' ? rel > 4 : rel > 5) { if (m.mode === 'roll') return bonk(m, rel); m.wob = Math.min(1, m.wob + rel * .12); m.grace = .6; return go(m, 'stagger'); } } }
  { const r = m.mode !== 'roll' && m.mode !== 'leap' && touching(m); if (r && pressed(m, r, dt)) return; if (m.planted && G.time > m.planted) { m.planted = 0; if (m.mode !== 'rise') grip(m); } }
  m.wob = Math.max(0, m.wob - dt * 1.15);
  if (m.mode === 'rise') { balance(m, dt, lerp(24, 78, clamp(m.t / .8)), 60, 11); if (m.tilt < .28 && m.t > .4) { grip(m); return NEXT.rise(m); } if (m.t > 2.4) { m.t = .3; if (++m.tries > 2) lift(m, m.floor + m.c + .03); else B.applyImpulse({ x: (R3() - .5) * k.mass, y: k.mass * 2.2, z: (R3() - .5) * k.mass }, true); } const f = Math.exp(-6 * dt); B.setLinvel({ x: v.x * f, y: v.y, z: v.z * f }, true); m.vx = m.vz = 0; return; }
  if (m.mode !== 'roll') { balance(m, dt); if (m.tilt > .92 && m.mode !== 'leap') { sound(m, 'mobYelp', .5, 1.1); return flop(m, null, 0, .5); } }
  if (m.floor > -1e8 && e.p.y < m.floor + (m.mode === 'roll' ? .5 : k.r + (m.c - k.r) * Math.cos(m.tilt)) - .14) { a.copy(e.p); a.y = m.floor + (m.mode === 'roll' ? .5 : m.c); B.setTranslation(a, true); B.setLinvel({ x: v.x, y: Math.max(0, v.y), z: v.z }, true); v.y = Math.max(0, v.y); }
  const end = m.mode === 'windup' ? k.wind : m.mode === 'rise' ? 0 : LAST[m.mode]; if (end && m.t > end) { if (m.mode === 'windup') { const w = s.what; go(m, 'strike', w); if (m.kind === 'skitter' || m.kind === 'limpet') { const p = m.who; if (p && w === 'player') { const l = flat(p.pos, e.p) || 1, n = Math.min(8.5, l * 2.4 + 1.5); B.setLinvel({ x: (p.pos.x - e.p.x) / l * n, y: 3.1, z: (p.pos.z - e.p.z) / l * n }, true); m.vx = (p.pos.x - e.p.x) / l * n; m.vz = (p.pos.z - e.p.z) / l * n; go(m, 'leap', 'player'); m.bit = false; m.cool = 1.3; } else bite(m); } else bite(m); } else NEXT[m.mode](m); return; }
  if (m.mode === 'roll') return bowl(m, v, dt);
  if (m.mode === 'leap') { m.vx = v.x; m.vz = v.z; if (s.what === 'car') { const r = cars.get(m.onto); if (r && m.t > .12 && gapTo(m, r.e) < .75) { if (!grabOn(m, r.e)) m.cool = 1; } } else if (!m.bit && m.who && !m.who.seat && flat(m.who.pos, e.p) < .95 && Math.abs(m.who.pos.y - e.p.y) < 1.5) { m.bit = true; emit('hurt', m.who, k.dmg, 'mob'); shove(m.who, e.p, 2, 1); G.sfx.play('mobSwipe', e.p, .8, 1.3); } return; }
  if (m.mode === 'yank') return yank(m, v, dt); if (m.mode === 'heave') heave(m, dt); if (m.mode === 'pry') { const it = get(m.prey); if (!it || (it.holder && !m.who)) return go(m, 'chase'); if ((m.creak = (m.creak || 0) - dt) < 0 && s.what === 'part') { m.creak = .32; sound(m, 'mobPry', .7); } if (m.t > (s.what === 'part' ? 2.6 : .4)) take(m, it); }
  if (m.mode === 'flee') { away(m, m.dazzle || m.home, k.run * m.spd * .8, .6); if (m.t > 2.6) { m.cool = 1.5; m.prey = 0; go(m, 'idle'); } }
  // walking
  let wx = 0, wz = 0; if (m.want > 0) { const dx = m.gx - e.p.x, dz = m.gz - e.p.z, l = Math.hypot(dx, dz); if (l > .15) { let an = Math.atan2(dx, dz); if (m.sideT > 0) { m.sideT -= dt; an += m.sway * 1.1; } const sp = Math.min(m.want, l * 4); wx = Math.sin(an) * sp; wz = Math.cos(an) * sp; m.stuck = Math.hypot(v.x, v.z) < m.want * .3 ? m.stuck + dt : 0; if (m.stuck > .55 && !(m.gap < 1)) { m.stuck = 0; m.sideT = .8; m.sway = R3() < .5 ? 1 : -1; if (e.p.y < m.floor + m.c + .3) v.y = m.kind === 'heaver' ? 0 : 3.4; } } }
  const ac = k.acc * dt, nx = v.x + clamp(wx - v.x, -ac, ac), nz = v.z + clamp(wz - v.z, -ac, ac); if (Math.abs(nx) + Math.abs(nz) + Math.abs(v.y) > .01) B.setLinvel({ x: nx, y: v.y, z: nz }, true); m.vx = nx; m.vz = nz;
  const tx = m.face ? m.face.x - e.p.x : wx, tz = m.face ? m.face.z - e.p.z : wz; if (Math.abs(tx) + Math.abs(tz) > .1) { let dy = Math.atan2(tx, tz) - m.yaw; dy -= Math.round(dy / TAU) * TAU; if (Math.abs(dy) > .004) { m.yaw += dy * (1 - Math.exp(-(m.kind === 'heaver' ? 4 : 9) * dt)); } }
}
function lie(m, v, dt) {
  const sp = Math.hypot(v.x, v.y, v.z), s = m.e.state, y = m.e.p.y; if (y < m.floor + m.k.r - .12 && m.floor > -1e8) { a.copy(m.e.p); a.y = m.floor + m.k.r; m.e.body.setTranslation(a, true); if (v.y < 0) m.e.body.setLinvel({ x: v.x * .9, y: 0, z: v.z * .9 }, true); }
  if (m.snag) { m.snag.t -= dt; const r = cars.get(m.snag.car.id); if (!r || r.sp < 1.5 || m.snag.t < 0) { free(m); m.grace = .5; } else if (R3() < .12) puff(m, 'dust', 1); m.grace = .3; } if (sp > 5 && y < m.floor + m.k.r + .15 && R3() < .3) puff(m, 'dust', 1);
  if (m.Jc > 0 && ++m.Jn > 2) { const J = m.Jc, C = m.Jcar; m.Jc = m.Jn = 0; const r = C && cars.get(C.id), rel = Math.min(J / m.k.mass, fastest(m, C)); if (r && r.sp > 4 && rel > 3.5 && m.grace <= 0 && m.mode !== 'dead') return rammed(m, C, rel * .7); }
  if (m.under) under(m, m.under); else if (m.mode === 'flop' && m.t > .25 && m.kind !== 'heaver' && !m.snag) { const r = touching(m); if (r && r.sp > .4 && r.sp < CREEP) { m.under = r; mask(m, ALL & ~LAYER.CAR); m.e.body.setAngularDamping(9); } }
  if (m.mode === 'dead' && (m.snag || pulled(m))) { m.t = Math.min(m.t, 2.5); m.still = 0; }
  if (false) for (const r of cars.values()) if (r.sp > 7 && flat(r.e.p, m.e.p) < 3.4 && gapTo(m, r.e) < .25) { const rel = Math.hypot(r.v.x - v.x, r.v.z - v.z); if (rel > 6) { rammed(m, r.e, rel * .7); break; } }
  m.still = sp < .8 ? m.still + dt : 0; if (m.mode === 'flop') { if (!m.under && m.t > m.down && (m.still > .35 || m.t > 5)) getUp(m); return; } if (m.t > 7 && (m.still > .5 || m.t > 14)) { if (!s.what) { s.what = 'flat'; touch(m.e); stiffen(m); } m.sag = (m.sag || 0) + dt; if (m.sag > 2.6) { puff(m, 'dust', 6); vanish(m); } }
}
// everybody sees it from what is known of him (what is off, whether he is dead), nothing about blood is sent
function bleed(m, pos, rot, mine, dt) {
  const e = m.e, s = e.state, now = s.cut || 0, fl = m.floor > -1e8 ? m.floor : e.p.y - m.c; if (m.bled === undefined) m.bled = now; const fresh = now & ~m.bled; m.bled = now; if (fresh) for (const i of LIMB) if (fresh >> (i >> 1) & 1) {
    const R = RIG[m.kind].pivot, at = V(R[i][0], R[i][1] - m.c, R[i][2]), out = i === HEAD ? V(0, 1, 0) : V(R[i][0] > 0 ? .8 : -.8, i > ARMR ? -.9 : .15, .1).normalize(), A0 = { p: V(), d: V() }, B0 = { p: V(), d: V() };
    blood.spurt(() => e.gone ? null : (A0.p.copy(at).applyQuaternion(e.mesh.quaternion).add(e.mesh.position), A0.d.copy(out).applyQuaternion(e.mesh.quaternion), A0), i === HEAD ? 4.5 : 3.2, i === HEAD ? 1.3 : .9, fl); const o = mine?.[i]; if (o) blood.spurt(() => o.gone ? null : (B0.p.copy(o.mesh.position), B0.d.set(0, 1, 0).applyQuaternion(o.mesh.quaternion), B0), 1.8, .5, fl); }
  if (m.mode === 'dead' && !m.pooled && (m.lying = (m.lying || 0) + dt) > 1.7) { m.pooled = true; blood.pool(pos, .42 + bloodDice() * .22, fl, 9); }
}
function bonk(m, j) { sound(m, 'mobBonk', 1); puff(m, 'dust', 8); emit('noise', m.e.p, .3, m.e); unroll(m); m.grace = .5; go(m, 'dizzy'); }
function bowl(m, v, dt) {
  const e = m.e, B = e.body, p = m.who; if (m.t < .03) { const T0 = p?.seat && cars.get(p.seat.to); a.copy(T0 ? T0.e.p : p ? p.pos : m.home); if (T0) a.addScaledVector(T0.v, .6); else if (p) a.addScaledVector(p.vel, .35); m.dir = Math.atan2(a.x - e.p.x, a.z - e.p.z); } else if (p && m.t < 1.6) { let dy = Math.atan2(p.pos.x - e.p.x, p.pos.z - e.p.z) - m.dir; dy -= Math.round(dy / TAU) * TAU; if (Math.abs(dy) < 1.2) m.dir += clamp(dy, -.65 * dt, .65 * dt); }
  const sp = m.k.run * m.spd * smooth(0, .35, m.t + .1) * (m.t > 2.4 ? smooth(3.3, 2.4, m.t) : 1), ac = m.k.acc * dt, nx = v.x + clamp(Math.sin(m.dir) * sp - v.x, -ac, ac), nz = v.z + clamp(Math.cos(m.dir) * sp - v.z, -ac, ac); B.setLinvel({ x: nx, y: v.y, z: nz }, true); B.setAngvel({ x: nz / .5, y: 0, z: -nx / .5 }, true); m.vx = nx; m.vz = nz; m.yaw = m.dir; if (R3() < .35) puff(m, 'dust', 1); m.hum?.set?.({ vol: clamp(sp / 14), pitch: .7 + sp / 26 });
  if (!m.bit && p && !p.seat && p.pos.distanceTo(e.p) < 1.15 && sp > 4) { m.bit = true; emit('hurt', p, m.k.dmg, 'mob'); shove(p, e.p, 6, 4); G.sfx.play('mobStrike', e.p, 1); return bonk(m, 9); } if (m.t > 3.3) { unroll(m); go(m, 'chase'); }
}
/* Taking hold of a car. Bolted parts are worked at with the same 'tug' a hand gives them, so vehicles.js decides what bends, opens and tears; as soon as the part has a body of its own
   the Sag hangs on to it with a joint, walks backwards, and comes along if you drive off. */
const HOLDS = /^(door|mirror|lamp|bumper|hood|trunk|exhaust)/, partPos = (e, o) => e.mount ? (e.mesh.updateWorldMatrix(true, false), e.mesh.getWorldPosition(o)) : o.copy(e.p), claw = { tug: { p: [0, 0, 0], e: null, f: 0 }, eye: V(), dir: V(), sag: true };
function handhold(m, C) { if (G.cars[C.state.body]?.shut) return null; let best = null, bd = 1.25; const look = e => { const l = flat(partPos(e, d), m.e.p) * (e.hang ? .5 : 1) + (Math.abs(d.y - m.e.p.y) > 1.1 ? 1 : 0); if (l < bd) { bd = l; best = e; } }; for (const n in C.rt?.slots || {}) if (HOLDS.test(n) && C.rt.slots[n]) look(C.rt.slots[n]); for (const n in C.rt?.hung || {}) if (C.rt.hung[n]) look(C.rt.hung[n]); return best; }
function yank(m, v, dt) {
  const r = cars.get(m.hold), part = get(m.pullAt), e = m.e, B = e.body, k = m.k; if (!r || !part || m.t > 9 || (part.mount && part.mount.to !== r.e.id) || (!part.mount && !part.hang) || part.holder) { free(m); m.cool = 1.2; return go(m, 'chase'); } partPos(part, d); const l = flat(d, e.p); if (l > 1.7 || (!m.snag && r.sp > 5)) { free(m); m.cool = .8; return go(m, 'chase'); }
  const out = b.copy(e.p).sub(r.e.p).setY(0).normalize().clone(), pulse = .35 + .65 * Math.max(0, Math.sin(m.t * 7.5)), F = Math.min(900, k.mass * 9.5) * pulse; m.yaw += clamp(Math.atan2(Math.sin(Math.atan2(-out.x, -out.z) - m.yaw), Math.cos(Math.atan2(-out.x, -out.z) - m.yaw)), -6 * dt, 6 * dt); m.pull = pulse;
  if (part.hang && part.body && !m.snag) { a.copy(part.p).sub(e.p).setLength(Math.min(.55, l)).applyQuaternion(q.copy(e.q).invert()); a.y = clamp(a.y, -.2, m.c * .5); c.copy(a).applyQuaternion(e.q).add(e.p).sub(part.p).clampLength(0, .35).applyQuaternion(q.copy(part.q).invert()); const j = G.phys.createImpulseJoint(G.R.JointData.spherical({ x: c.x, y: c.y, z: c.z }, { x: a.x, y: a.y, z: a.z }), part.body, B, true); j.setContactsEnabled(false); m.snag = { car: r.e, part, joint: j, t: 4 + R3() * 3 }; sound(m, 'mobHuff', .8); }
  if ((m.creak = (m.creak || 0) - dt) < 0) { m.creak = .42; sound(m, 'mobPry', .6); emit('noise', d.clone(), .15, e); }
  if (part.mount || part.hang) { claw.tug.p[0] = d.x; claw.tug.p[1] = d.y; claw.tug.p[2] = d.z; claw.tug.e = part; claw.tug.f = F; claw.eye.copy(e.p); claw.dir.copy(out).negate(); emit('tug', part, claw, F, out.clone().multiplyScalar(F)); } if (!m.snag) r.e.body.applyImpulseAtPoint({ x: out.x * F * dt, y: 0, z: out.z * F * dt }, d, true);
  const ac = k.acc * dt, sp = m.snag ? 1.6 * pulse : 0; m.vx = v.x + clamp(out.x * sp - v.x, -ac, ac); m.vz = v.z + clamp(out.z * sp - v.z, -ac, ac); B.setLinvel({ x: m.vx, y: v.y, z: m.vz }, true); if (m.snag && r.sp > 3.5) { sound(m, 'mobYelp', .9); const S = m.snag; m.snag = null; flop(m, null, 0, 1); m.snag = S; }      // you drive, it comes along
}
function heave(m, dt) {                                                // finds the rhythm of your car, and then uses it
  const r = cars.get(m.hold), e = m.e; if (!r || r.sp > 3.2 || flat(r.e.p, e.p) > 4) { m.cool = 1; m.pull = 0; if (r && r.sp > 3.2) sound(m, 'mobHuff', 1); return go(m, 'stagger'); } const C = r.e, M = C.body.mass(), tilt = up(C); m.face = C.p; m.heat = Math.min(1, m.heat + dt / 7); m.pull = Math.max(0, Math.sin(m.t * TAU * .85)); const F = Math.min(15500 * m.spd, M * 9.81 * (.18 + .62 * m.heat)) * m.pull;
  a.set(m.side * .8, .3, 0).applyQuaternion(C.q).add(C.p); b.set(-m.side * .2, 0, 0).applyQuaternion(C.q); C.body.applyImpulseAtPoint({ x: b.x * F * dt, y: F * dt, z: b.z * F * dt }, { x: a.x, y: a.y, z: a.z }, true); if (m.pull > .5 && !m.oomph) { m.oomph = true; G.sfx.play('mobHeave', e.p, .6 + m.heat * .4, .9 + m.heat * .2); G.sfx.play('carGroan', C.p, .4 + m.heat * .5); emit('noise', C.p, .2, e); } if (m.pull < .1) m.oomph = false;
  if (tilt < .35) { m.pull = 0; m.cool = 4; sound(m, 'mobCheer', 1); return go(m, 'cheer'); } if (m.t > 13) { m.pull = 0; m.cool = 5; m.bored = 6; sound(m, 'mobHuff', 1); go(m, 'shrug'); }
}
function ride(m, dt) {
  const r = cars.get(m.e.state.cling.to); if (!r) { letGo(m); return go(m, 'chase'); } const pull = Math.max(0, r.g - 5.5) * .3 * dt + (r.jolt > 3 ? .6 : 0) + (up(r.e) < .15 ? dt * 2 : 0); m.grip = Math.min(1, m.grip - pull + (pull ? 0 : .14 * dt)); if ((m.grip < .45) !== !!m.slip) { m.slip = m.grip < .45; m.e.state.what = m.slip ? 'slip' : ''; touch(m.e); if (m.slip) sound(m, 'mobYelp', .7); } if (m.grip <= 0) return fallOff(m);
  if (Math.abs(Math.cos(m.th)) > .6) { const n = G.weld?.level(r.e, Math.cos(m.th) > 0 ? 'l' : 'r') || 0; if (n > 1 && (m.prick = (m.prick || 0) + dt) > .8) { m.prick = 0; m.grip -= .12 * n; harm(m, 4 * n, a.set(Math.sign(Math.cos(m.th)), .2, 0).applyQuaternion(r.e.q).clone(), 'chest', 2); if (!m.e.state.cling) return; if (m.mode === 'dead') return fallOff(m); } }          // spikes
  r.e.body.applyImpulseAtPoint({ x: 0, y: -m.k.mass * 9.81 * dt, z: 0 }, m.e.p, true); const w = m.victim; if (m.mode !== 'knock' || !w) return; m.bite += dt; const n = Math.floor(m.bite / 1.0); if (n !== m.rap) { m.rap = n; G.sfx.play('mobGlassKnock', m.e.p, .9, .95 + R3() * .1); emit('noise', m.e.p, .1, m.e); if (n > 2 && n % 2 && alive(w.p) && w.p.seat?.to === r.e.id) { emit('hurt', w.p, m.k.dmg * (w.side ? 1 : .5), 'mob'); G.sfx.play('mobSwipe', m.e.p, .7, 1.3); } }
}
function vanish(m) { stiffen(m, true); free(m); giveBack(m); if (m.e.state.cling) letGo(m); remove(m.e); }

/* ---------- who turns up, and when ---------- */
const edgeOf = z => G.edge?.past ? G.edge.past(z) : -1e9, UNMADE = -60, burnt = z => { const p = G.edge?.pit; return !!p && Math.abs(z - p.z) < 800; };       // metres past the end of the made world; Sags stay this side of it
function director() {
  let lo = 1e9, hi = -1e9; for (const p of G.players.values()) { const z = p.pos.z + G.origin.z; lo = Math.min(lo, z); hi = Math.max(hi, z); } if (hi < lo) return;
  for (let i = sags.length - 1; i >= 0; i--) { const m = sags[i], z = m.e.p.z + G.origin.z; if (m.mode === 'dead') continue; if (edgeOf(z) > UNMADE + 25 && !m.e.state.cling) { puff(m, 'dust', 10); vanish(m); continue; } let l = 1e9; for (const p of G.players.values()) l = Math.min(l, flat(p.pos, m.e.p)); if (z < lo - BEHIND || l > AHEAD + 60) vanish(m); }
  if (!api.auto) return; const awake = sags.filter(m => m.mode !== 'dead').length, w = curve(hi / 1000), cap = Math.min(most(), 2 + w.crowd * share() * .8 * (1 + night() * .4)); let room = cap - awake;
  for (let i = Math.floor((lo - 60) / CELL); i <= Math.floor((hi + AHEAD) / CELL) && room > 0; i++) { if (i < 0 || G.time - (cells.get(i) ?? -1e9) < CALM) continue; const mid = (i + .5) * CELL; if (edgeOf((i + 1) * CELL) > UNMADE || burnt(mid)) continue; let close = 1e9; for (const p of G.players.values()) close = Math.min(close, Math.abs(mid - p.pos.z - G.origin.z)); if (close < (G.time < 3 ? 40 : 85)) { if (G.time >= 3) cells.set(i, G.time); continue; } cells.set(i, G.time); room -= populate(i); }
  if (cells.size > 400) for (const k of cells.keys()) { if (k * CELL < lo - 3000) cells.delete(k); }
  stir = Math.max(0, stir - .02); if (stir > 1 && [...G.players.values()].some(p => calm(p.pos) || G.haven?.at(p.pos.x + G.origin.x, p.pos.z + G.origin.z))) stir = 0; if (stir > 1 && !burnt(hi) && night() > .5 && room > 0 && w.crowd > 4 && edgeOf(hi + 110) < UNMADE) { stir = 0; const p = [...G.players.values()][0], an = Math.atan2(p.dir.x, p.dir.z) + PI + (R3() - .5) * 2.4, l = 75 + R3() * 30, n = Math.min(room, 1 + Math.floor(R3() * (1 + w.crowd * share() / 12))); for (let i = 0; i < n; i++) { const z = p.pos.z + Math.cos(an) * l + R3() * 6, mid = G.roadX(z + G.origin.z) - G.origin.x, x = p.pos.x + Math.sin(an) * l + R3() * 6, u = x - mid, e = birth(weighted(R3, { ...w.mix, napper: 0 }), a.set(Math.abs(u) < 9 ? mid + (u < 0 ? -1 : 1) * (9 + R3() * 5) : x, -1e9, z));      /* beside the road, never on it */ e.sag.hear = V().copy(p.pos); e.sag.hearT = 25; } }
}
function populate(i) {
  const r = rng(hash(i, 77, G.seed) * 4294967296), k = (i + .5) * CELL / 1000, w = curve(k); let n = 0; const put = (kind, off, dz, extra, alone) => { if (!alone && Math.abs(off) < 8) off = (off < 0 ? -1 : 1) * (8 + Math.abs(off) * .6);      /* a ring round a house close to the road used to lie half on it */
    const z = i * CELL + dz, x = G.roadX(z) + off; if (n && n >= api.room() || calm({ x: x - G.origin.x, z: z - G.origin.z }) || G.haven?.at(x, z)) return; birth(kind, a.set(x - G.origin.x, -1e9, z - G.origin.z), { ...extra }); n++; };
  if (i === Math.floor(1300 / CELL)) { put('dawdler', (G.roadW || 7) / 2 + 2.5, 20); return n; }                  // the first one just stands there. That is the whole scene.
  const stop = (G.places?.plan(i * CELL - HOLD, (i + 1) * CELL + HOLD) || []).find(p => p.kind !== 'event' && p.kind !== 'depot' && Number.isFinite(p.x)); let left = w.crowd * share() * CELL / 1000 * swell(k) * (1 + night() * .5 * w.bold) * (stop ? STOP : OPEN);
  while (left > 0) { const g = 1 + Math.floor(r() * (1 + k / (stop ? 12 : 18))); if (r() < left / g) { const kind = weighted(r, w.mix), side = r() < .5 ? -1 : 1; const lone = r() < .07; let off = kind === 'napper' ? side * ((G.roadW || 7) / 2 + 2.5 + r() * 9) : lone ? (r() - .5) * 5 : side * (10 + r() * r() * 48), z = r() * CELL;
    if (stop && r() < .75) { const an = r() * TAU, l = (stop.def?.r || 7) + 2 + r() * 14; z = stop.z + Math.cos(an) * l - i * CELL; off = stop.x + Math.sin(an) * l - G.roadX(i * CELL + z); }      // round the house, not in it
    for (let j = 0; j < (lone && !stop ? 1 : g); j++) put(j && r() < .35 ? weighted(r, w.mix) : kind === 'heaver' && j ? 'dawdler' : kind, off + (r() - .5) * 3 * Math.sqrt(g), z + (r() - .5) * 3 * Math.sqrt(g), null, lone && !stop); } left -= g; } return n;
}
function scan() {
  for (const [id, r] of cars) if (r.e.gone || r.e.mount) cars.delete(id); torches.length = fires.length = 0;
  for (const e of G.ents.values()) { if (e.sag) continue; if ((e.def.parts || is(e, 'car')) && e.body && !e.mount) { if (!cars.has(e.id)) cars.set(e.id, { e, v: V(), sp: 0, g: 0, jolt: 0 }); } const s = e.state; if (is(e, 'light') && (s.on || s.lit)) torches.push(e); if (is(e, 'fire') || (s.fire && !e.mount)) fires.push({ x: e.p.x, z: e.p.z, r: 5 }); } if (G.fires) for (const f of G.fires) fires.push({ x: f.x - G.origin.x, z: f.z - G.origin.z, r: f.r || 5 });
}

/* ---------- everyone else's news ---------- */
on('hit', (t, n, dir, by, weapon, J) => { if (t?.gone) return; if (t?.sag) struck(t.sag, n, dir, by, weapon, J); else if (t?.kind === 'sagbit') { const m = get(t.state.of)?.sag; if (m) { puff({ e: t, floor: m.floor, c: 0 }, 'stuffing', 4, dir); sound({ e: t, kind: m.kind }, 'mobThud', .6); if (n >= 13 && R3() < clamp(n / 50, .25, .9)) sever(m, t.state.i, dir, clamp(n / 14, 2, 6)); } } });
on('impact', (e, f, other, i) => {                                     // what the contacts say; act() reads it two steps later
  const m = e.sag; if (!m || !G.host || !other || m.e.state.cling || m.mode === 'sleep') return; const J = f * STEP; if (cars.has(other.id)) { m.felt = G.time; m.feltBy = other.id; }
  if (cars.has(other.id) || (m.mode === 'roll' && other.def?.fixed)) { m.Jc = (m.Jc || 0) + J; m.Jcar = cars.has(other.id) ? other : null; m.Jn ||= 0; return; }
  if (LOOSE.has(m.mode) || other.def?.layer !== LAYER.ITEM || other.holder || other.hang) return; const sp = Math.hypot(m.vx, m.vz), low = other.p.y < m.floor + .45; if (low && sp > 1.4 && other.body?.mass() > .8 && m.grace <= 0) { m.wob = Math.min(1, m.wob + sp * .16 + J / m.k.mass * .3); m.grace = .8; e.body.applyTorqueImpulse({ x: m.vz * m.k.mass * .12, y: 0, z: -m.vx * m.k.mass * .12 }, true); sound(m, 'mobYelp', .5, 1.2); }      // stumbles over what you left lying about
});
on('tugged', (p, e) => { const m = e.sag; if (!m || !G.host || m.mode === 'dead') return; m.who = p; m.mem = 6; if (m.mode === 'sleep') m.doze = 9; else if (['idle', 'stroll', 'freeze', 'warm'].includes(m.mode)) go(m, 'notice'); });
on('tug', (e, p, f) => { const m = e.sag; if (m && G.host && !LOOSE.has(m.mode) && !m.e.state.cling && f > 260) m.wob = Math.min(.96, m.wob + f / m.k.mass / 9.81 * STEP * 2.4); });
on('tear', part => { for (const m of sags) if (m.snag?.part === part) { free(m); m.grace = .6; if (m.mode === 'dead') continue; if (m.kind === 'pilfer') { m.prey = part.id; go(m, 'pry', 'item'); } else { sound(m, 'mobCheer', .8); if (LOOSE.has(m.mode)) continue; m.wob = Math.min(.9, m.wob + .6); go(m, 'cheer'); } } });
on('mount', part => { for (const m of sags) if (m.snag?.part === part) free(m); });
on('crash', (e, sp, p, other) => { if (mine || !G.host) return; if (other?.sag && !other.gone && (cars.has(e?.id) || e?.def.ride) && other.sag.grace <= 0 && !other.state.cling) rammed(other.sag, e, Math.max(sp, (cars.get(e.id)?.sp || 0) * .8), true); });
on('noise', (p, loud, by) => {
  if (!G.host || !p || (by?.def && is(by, 'mob'))) return; p = p.p || p; loud = clamp(loud || 0); if (loud > .5) stir += loud * .3; const far = (9 + 82 * loud) * (1 - wet() * .4) * (1 - dusty() * .35);
  for (const m of sags) { const l = flat(p, m.e.p); if (l > far) continue; if (m.mode === 'sleep') { m.doze += loud * 1.3 * (1 - l / far) + .01; if (m.doze >= 1) { m.hear = V().copy(p); m.hearT = 7; } continue; } if (m.kind === 'pilfer' || m.mode === 'dead') continue; if (!m.hear) m.hear = V(); m.hear.set(p.x, p.y, p.z); m.hearT = Math.max(m.hearT, 4 + loud * 7); }
});
on('step', (p, run) => { if (!G.host) return; for (const m of sags) if (m.kind === 'napper') { const l = flat(p.pos, m.e.p); if (l > 11) continue; const n = (run ? .3 : p.duck > .25 ? .012 : .1) * (1 - l / 11); if (m.mode === 'sleep') { m.doze += n; if (m.doze >= 1) { m.hear = V().copy(p.pos); m.hearT = 6; } } else if (n > .03) { m.hear = V().copy(p.pos); m.hearT = Math.max(m.hearT, 2.5); } } });
on('throw', (p, e) => { if (G.host && e?.body) missiles.push({ e, by: p, t: 0 }); }); on('grab', (p, e) => { if (e?.kind.startsWith('scrap_')) e.kept = true; });
on('remove', e => { for (const m of sags) if (m.snag && (m.snag.car === e || m.snag.part === e || m.e === e)) { free(m); } if (e.sag) stiffen(e.sag, true); cars.delete(e.id); });
on('rebase', (dx, dz, k) => { const mv = v => { if (v) { v.x -= dx; v.z -= dz; } }; for (const m of sags) { if (k?.has(m.e)) continue; mv(m.home); mv(m.hear); mv(m.was); mv(m.dazzle); if (m.face && m.face !== m.who?.pos && !cars.has(m.face.id)) m.face = null; m.gx -= dx; m.gz -= dz; } if (!k?.me) { fluff?.shift(dx, dz); blood?.shift(dx, dz); } });
function flying(dt) { for (let i = missiles.length - 1; i >= 0; i--) { const x = missiles[i], e = x.e; x.t += dt; if (e.gone || e.mount || e.holder || x.t > 4) { missiles.splice(i, 1); continue; } const v = e.body.linvel(), sp = Math.hypot(v.x, v.y, v.z); if (sp < 4) continue; for (const m of sags) { const dx = e.p.x - m.e.p.x, dz = e.p.z - m.e.p.z; if (dx * dx + dz * dz < (m.k.r + .42) ** 2 && Math.abs(e.p.y - m.e.p.y) < m.c + .25) { { const j = e.body.mass() * sp; struck(m, Math.min(80, 2.6 * j ** .6), a.set(v.x, 0, v.z).normalize().clone(), x.by, e, j); } missiles.splice(i, 1); break; } } } }

on('sit', (p, e) => { if (e.def.parts || is(e, 'car')) p.ride = e.id; });

/* ---------- drawing ---------- */
const A = { kind: '', mode: '', t: 0, ph: 0, go: 0, run: 0, id: 0, what: '' };
function show(m, dt) {
  const e = m.e, s = e.state, mode = s.mode, k = m.k; if (mode !== m.shown) { m.shown = mode; if (mode !== 'idle') m.st = 0; } m.st += dt; const pos = a.copy(e.mesh.position), rot = q.copy(e.mesh.quaternion), car = s.cling && get(s.cling.to); let gone = 0;
  if (car) { car.mesh.updateWorldMatrix(true, false); (m.cat ||= V().fromArray(s.cling.at)).lerp(b.fromArray(s.cling.at), 1 - Math.exp(-9 * dt)); (m.cq ||= new T.Quaternion().fromArray(s.cling.q)).slerp(q2.fromArray(s.cling.q), 1 - Math.exp(-7 * dt)); pos.copy(m.cat).applyMatrix4(car.mesh.matrixWorld); rot.copy(car.mesh.quaternion).multiply(m.cq); } else m.cat = m.cq = null;
  c.copy(pos).sub(m.was).divideScalar(Math.max(dt, .001)); if (c.lengthSq() > 3600) c.set(0, 0, 0); m.was.copy(pos); if (car) { const r = m.crawling || !G.host ? .5 : 0; c.set(0, 0, r); } m.acc.copy(c).sub(m.vel).divideScalar(Math.max(dt, .004)); m.vel.lerp(c, 1 - Math.exp(-14 * dt)); const sp = car ? c.z : Math.hypot(m.vel.x, m.vel.z); m.gs = damp(m.gs, sp, 12, dt); m.ph += m.gs * dt * k.stride;
  const lies = mode === 'sleep' && s.lie; A.kind = m.kind; A.mode = lies ? 'idle' : mode === 'flee' && s.loot ? 'carry' : mode; A.t = m.st; A.ph = m.ph; A.go = mode === 'heave' ? Math.max(0, Math.sin(m.st * TAU * .85)) : clamp(m.gs / (k.walk * 1.1)); A.run = mode === 'cling' || mode === 'knock' ? (s.what === 'slip' ? 1 : 0) : clamp((m.gs - k.walk) / Math.max(.5, k.run - k.walk) * (mode === 'chase' || mode === 'seek' ? 1.4 : .6)); if (mode === 'yank') A.go = Math.max(0, Math.sin(m.st * 7.5)); A.id = e.id; A.guise = m.guise; A.cut = s.cut || 0; A.what = s.what;
  const X = m.pose, rate = pose(A), mine = bitsOf.get(e.id), bits = LOOSE.has(mode) ? mine : null;
  if (m.stiff && mode === 'dead') { /* lies as it lay */ } else if (LOOSE.has(mode)) {                                               // limbs dragged about by whatever the body is doing. They are heavy and stop (no swinging back and forth: that looked like jelly)
    c.copy(m.acc).applyQuaternion(q2.copy(rot).invert()).clampLength(0, 70); const S = m.spin, h = Math.min(dt, .033); d.copy(m.vel); const w = Math.min(1, d.length() / 6); for (let i = 0; i < BONES; i++) { const j = i * 7, t = i * 3, sg = i & 2 ? 1 : -1; for (let n = 0; n < 3; n++) { const drive = (n === 0 ? c.z : n === 2 ? -c.x : 0) * (i > 3 ? 1.5 : .7) + Math.sin(m.st * (4 + i * .8) + i * 2.1 + n) * 20 * w, rest = i < 1 || i > 11 ? 0 : i >= 8 ? (n === 0 ? (i & 1 ? .5 : -.25) : 0) : i >= 4 ? (n === 2 ? (i < 6 ? .9 : -.9) * (i & 1 ? .3 : 1) : 0) : .15 * sg; S[t + n] += (-34 * (X[j + n] - rest) - 12 * S[t + n] + drive) * h; X[j + n] = clamp(X[j + n] + S[t + n] * h, -2.4, 2.4); } X[j + 3] *= .9; X[j + 4] *= .9; X[j + 5] *= .9; X[j + 6] = damp(X[j + 6], i === 13 ? 0 : 1, 14, dt); }
    if (bits) { q2.copy(rot).invert(); for (let i = 0; i < 14; i++) X[i] = damp(X[i], i % 7 === 6 ? 1 : 0, 20, dt); for (const n in bits) { if (s.cut >> (n >> 1) & 1) continue; const o = bits[n], j = n * 7, pv = RIG[m.kind].pivot[n]; eu.setFromQuaternion(m.cq0.copy(q2).multiply(o.mesh.quaternion)); X[j] = eu.x; X[j + 1] = eu.y; X[j + 2] = eu.z; d.copy(o.mesh.position).sub(pos).applyQuaternion(q2); X[j + 3] = d.x - pv[0]; X[j + 4] = d.y - pv[1] + m.c; X[j + 5] = d.z - pv[2]; } }
  } else { const f = 1 - Math.exp(-(rate + m.gs * k.stride) * dt); for (let i = 0; i < X.length; i++) X[i] += (P[i] - X[i]) * f; m.spin.fill(0); }
  if (lies) { rot.multiply(LYING); pos.y += .12 + k.r * .55; }                                  // on the floor of a house, not under the sand
  const cy = mode === 'sleep' && !lies ? .05 : mode === 'roll' ? .56 : m.c; b.set(0, -cy, 0); if (car) b.set(0, 0, 0); b.applyQuaternion(rot).add(pos); m4.compose(b, rot, ONE);
  if (mode === 'dead' && s.what === 'flat') m.squash = Math.min(1, m.squash + dt / 2.2); if (m.squash) { const y0 = pos.y - k.r, sy = 1 - .8 * smooth(0, 1, m.squash), sx = 1 + m.squash * .22; s4.makeScale(sx, sy, sx); s4.setPosition(pos.x * (1 - sx), y0 * (1 - sy), pos.z * (1 - sx)); m4.premultiply(s4); }
  if (RIG[m.kind].soft && blood) bleed(m, pos, rot, mine, dt);
  m.flash -= dt; const f = m.flash > 0 ? 1.9 : 1; tint.setRGB((m.tint + m.warm) * f, m.tint * f, (m.tint - m.warm) * f); herd.add(m.kind, m.row, m4, X, tint, m.guise, s.cut || 0, s.cut ? i => { const o = mine?.[i]; return o && !o.gone ? M5.compose(o.mesh.position, o.mesh.quaternion, ONE) : null; } : null);
}

system({ name: 'mobs', order: 40,
  init() { herd = new Herd(G.scene); fluff = new Fluff(G.scene); blood = new Blood(G.scene, (p, d, far) => G.phys.castRayAndGetNormal(new G.R.Ray(p, d), far, true, undefined, layers(0xffff, LAYER.GROUND), undefined, undefined, lies)); api.herd = herd; api.fluff = fluff; api.blood = blood; },
  fixed(dt) {
    const t0 = performance.now(); ticks++; if (ticks % 12 === 1) scan();
    if (G.host) { for (const r of cars.values()) { const v = r.e.body?.linvel(); if (!v) continue; const j = Math.hypot(v.x - r.v.x, v.y - r.v.y, v.z - r.v.z); r.jolt = j; r.g = damp(r.g, Math.hypot(v.x - r.v.x, v.z - r.v.z) / dt, 9, dt); r.v.set(v.x, v.y, v.z); r.sp = Math.hypot(v.x, v.z); }
      for (let i = sags.length - 1; i >= 0; i--) { const m = sags[i]; if (!m || !m.e.body) continue; if ((ticks + m.e.id) % 8 === 0) think(m); if (m.e.body) act(m, dt); } if (missiles.length) flying(dt); if (ticks % 30 === 7) director(); }
    api.ms.fixed = lerp(api.ms.fixed, performance.now() - t0, .05);
  },
  after() { if (G.host) for (const m of sags) { const s = m.e.state.cling, r = s && cars.get(s.to), e = m.e; if (!r || !e.body) continue; q.fromArray(s.q); a.fromArray(s.at).add(b.set(0, m.c, 0).applyQuaternion(q)).applyQuaternion(r.e.q).add(r.e.p); q.premultiply(r.e.q); e.p.copy(a); e.q.copy(q); e.body.setTranslation(a, true); e.body.setRotation(q, true); } },
  frame(dt) { const t0 = performance.now(); herd.begin(night()); for (const m of sags) show(m, dt); herd.end(); fluff.frame(dt, G.weather?.wind); blood.frame(dt); api.ms.frame = lerp(api.ms.frame, performance.now() - t0, .05); },
});
