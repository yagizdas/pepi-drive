// A basketball court somebody left behind (event 'court' in art/buildings.js, placed by court() in places.js). Just a ball that bounces and two rims it can go through: no game, no score on the screen.
// Hold the left button to dribble, also while walking; hold the right one to throw, the longer the harder. Baskets are counted in chalk on the board, and the chain net rattles.
//   basketball   def.uses: 'dribble', 'shoot' [power 0..1, dir]     hoop   state { h: height of the rim, tilt, s: baskets so far, main: this one brings the ball }
import * as T from 'three';
import { G, STEP, LAYER, define, system, on, spawn, get, touch, act } from '../core.js';
import { drop, grab } from '../player.js';
import { input } from '../input.js';
import { kit, clamp, rng, PI, TAU } from '../lib.js';

const R = .125, RIM = .25, OUT = 1.42, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), q = new T.Quaternion(), balls = new Set(), hoops = new Set(), snd = (n, p, k = 1, r = 1) => G.sfx.play(n, p, k, r);

/* ---------- the ball ---------- */
let skin = null;
function leather() { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d'), r = rng(12); x.fillStyle = '#b0582a'; x.fillRect(0, 0, 512, 256); for (let i = 0; i < 5200; i++) { x.fillStyle = `rgba(${r() < .5 ? '40,16,6' : '226,140,84'},${r() * .16})`; x.fillRect(r() * 512, r() * 256, 2, 2); } for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(62,44,34,${r() * .2})`; x.beginPath(); x.ellipse(r() * 512, r() * 256, 10 + r() * 46, 4 + r() * 16, r() * 3, 0, TAU); x.fill(); }
  x.strokeStyle = '#241712'; x.lineWidth = 5; x.beginPath(); x.moveTo(0, 128); x.lineTo(512, 128); for (const a of [0, 256, 512]) { x.moveTo(a, 0); x.lineTo(a, 256); } for (const s of [-1, 1]) for (let i = 0; i <= 64; i++) { const a = i / 64 * 512, y = 128 + s * (62 + Math.cos(a / 512 * TAU * 2) * 34); i ? x.lineTo(a, y) : x.moveTo(a, y); } x.stroke(); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return new T.MeshStandardMaterial({ map: t, roughness: .82 }); }
define('basketball', { mass: .62, tags: ['junk', 'toy'], drag: .02, spin: .25, ccd: true, feel: 26, hold: .74, grip: [.06, -.24, 0], state: {}, shape: [{ t: 'ball', r: R, friction: .8, bounce: .8 }],
  model: () => { const m = new T.Mesh(new T.SphereGeometry(R, 28, 20), skin ||= leather()); m.castShadow = m.receiveShadow = true; const g = new T.Group(); g.add(m); return g; },
  spawned(e) { balls.add(e); e.was = V().copy(e.p); if (e.body) e.body.collider(0).setRestitutionCombineRule(G.R.CoefficientCombineRule.Max); }, removed(e) { balls.delete(e); },
  uses: () => [{ id: 'none', key: 'Mouse0', icon: null, run() {} }, { id: 'none', key: 'Mouse2', icon: null, run() {} }],
  act(e, id, p, arg) {
    if (e.holder !== p.id) return; const base = p.vel || V();
    if (id === 'dribble') { const d = u.set(p.dir.x, 0, p.dir.z).normalize().clone(); drop(p); e.dribble = { p: p.id, t: G.time }; const run = Math.hypot(base.x, base.z); e.body.setLinvel({ x: base.x + (p.eye.x + d.x * .55 - e.p.x) * 2.2, y: -5.6 - run * .12, z: base.z + (p.eye.z + d.z * .55 - e.p.z) * 2.2 }, true); return; }
    if (id !== 'shoot' || !Array.isArray(arg) || arg.length !== 4 || !arg.every(Number.isFinite)) return; const k = clamp(arg[0]); v.set(arg[1], arg[2], arg[3]); if (v.lengthSq() < .1) return; v.normalize(); drop(p); e.dribble = null; e.thrown = p.id; shot(e, p, v.clone(), 4.2 + k * 8, base);
  } });
/* Where you look is where it goes, with some height given to it, as an arm does. Close to right is right: whoever almost has it gets a little help. */
function shot(e, p, d, s, base) {
  const flat = Math.hypot(d.x, d.z) || 1e-3, loft = clamp(.62 - Math.abs(d.y) * .55, 0, .62) * (d.y < -.35 ? 0 : 1), from = u.copy(p.eye).addScaledVector(d, .45); from.y += .12; const l = V(d.x, d.y + loft, d.z).normalize().multiplyScalar(s);
  let best = null, bd = .2; for (const h of hoops) { rimOf(h, w); const x = w.x - from.x, z = w.z - from.z, D = Math.hypot(x, z), a = D > .8 && D < 13 ? Math.acos(clamp((x * d.x + z * d.z) / D / flat, -1, 1)) : 9; if (a < bd) { bd = a; best = { x: x / D, z: z / D, D, y: w.y - from.y }; } }
  if (best) { const H = Math.hypot(l.x, l.z), th = Math.atan(clamp(2 * best.y / best.D + .95, .7, 2.6)), ct = Math.cos(th), need = best.D * Math.tan(th) - best.y, ideal = need > .05 ? 1.012 * Math.sqrt(9.81 * best.D * best.D / (2 * ct * ct * need)) : 0, off = ideal ? Math.abs(s / ideal - 1) : 9, help = off < .16 ? .85 : off < .3 ? .4 : 0, S = s + (ideal - s) * help, side = .75; l.set((l.x / H * (1 - side) + best.x * side), 0, (l.z / H * (1 - side) + best.z * side)).normalize().multiplyScalar(S * ct); l.y = S * Math.sin(th); }
  e.body.setTranslation({ x: from.x, y: from.y, z: from.z }, true); e.p.copy(from); e.was.copy(from); e.body.setLinvel({ x: l.x + base.x * .5, y: l.y + Math.max(0, base.y) * .4, z: l.z + base.z * .5 }, true); w.set(-d.z, 0, d.x).multiplyScalar(6); e.body.setAngvel({ x: w.x, y: 0, z: w.z }, true); snd('throw', p.eye, .5, 1.1);
}

/* ---------- the hoop: +z is into the court, the origin stands on the ground ---------- */
const rimOf = (h, out) => out.set(0, h.state.h, OUT).applyQuaternion(h.q).add(h.p);
const rimParts = (h, tilt) => Array.from({ length: 12 }, (_, i) => { const a = i / 12 * TAU, x = Math.sin(a) * RIM, z = Math.cos(a) * RIM; return { x, y: h - (z + RIM) * Math.tan(tilt), z: OUT + z, a }; });
define('hoop', { nosave: true, fixed: true, tags: ['nograb', 'notug'], layer: LAYER.GROUND, state: { h: 2.9, tilt: 0, s: 0, main: 0, c: '#d9c9a4' },
  shape: e => [{ t: 'box', w: .16, h: 3.6, d: .16, at: [0, 1.8, 0], friction: .5 }, { t: 'box', w: 1.36, h: .96, d: .05, at: [0, e.state.h + .36, OUT - RIM - .14], bounce: .5 }, { t: 'box', w: .12, h: .05, d: .16, at: [0, e.state.h, OUT - RIM - .06] }, ...rimParts(e.state.h, e.state.tilt).map(p => ({ t: 'box', w: .14, h: .024, d: .024, at: [p.x, p.y, p.z], rot: [0, p.a, 0], bounce: .4 }))],
  model: e => {
    const { h, tilt, c } = e.state, g = new T.Group(), m = kit(), t = kit(), b = OUT - RIM - .14, rust = '#7d5138', n = V(); m.cyl(.07, .085, 3.6, '#5b5650', 0, 1.8, 0, 0, 0, 0, 10).cyl(.16, .2, .16, '#76706a', 0, .08, 0, 0, 0, 0, 10); for (const s of [-1, 1]) { m.tube([[s * .05, 3.5, 0], [s * .16, h + .62, b - .03]], .022, '#5b5650', 2, 6).tube([[s * .05, 2.75, 0], [s * .16, h + .12, b - .03]], .022, rust, 2, 6); }
    t.box(1.28, .88, .036, c, 0, h + .36, b); for (const y of [-1, 1]) t.box(1.36, .05, .046, '#7c4334', 0, h + .36 + y * .455, b); for (const x of [-1, 1]) t.box(.05, .96, .046, '#7c4334', x * .655, h + .36, b); for (const [x, y, ww, hh] of [[0, h + .5, .6, .035], [0, h + .12, .6, .035], [-.285, h + .31, .035, .4], [.285, h + .31, .035, .4]]) t.box(ww, hh, .006, '#8d3f2c', x, y, b + .023);
    const pts = rimParts(h, tilt); m.tube([...pts, pts[0]].map(p => [p.x, p.y, p.z]), .012, '#a8512e', 36, 7).box(.12, .05, .18, rust, 0, h - .005, b + .1).box(.2, .16, .02, rust, 0, h - .02, b + .03); g.add(m.mesh('metal'), t.mesh('matte'));
    const net = new T.Group(), k = kit(); for (let i = 0; i < 12; i++) for (const s of [-1, 1]) { const L = []; for (let j = 0; j < 5; j++) { const a = (i + s * j * .5) / 12 * TAU, r = RIM * (1 - j * .1 - (j > 3 ? -.02 : 0)); L.push([Math.sin(a) * r, -j * .1, Math.cos(a) * r]); } k.tube(L, .0042, '#8b8781', 6, 3); } const mesh = k.mesh('metal'); mesh.castShadow = false; net.add(mesh); net.position.set(0, h - .01, OUT); net.rotation.x = tilt; g.add(net);
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const map = new T.CanvasTexture(cv), chalk = new T.Mesh(new T.PlaneGeometry(1.12, .28), new T.MeshStandardMaterial({ map, transparent: true, roughness: 1, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false })); chalk.position.set(0, h + .665, b + .0225); chalk.userData.ghost = true; g.add(chalk); g.userData = { net, chalk, cv, map }; return g;
  }, spawned(e) { hoops.add(e); e.seen = e.state.s; e.rip = 9; e.born0 = G.time; draw(e); }, removed(e) { hoops.delete(e); e.mesh.userData.map.dispose(); } });
function draw(e) {                                                     // fives, as on the wall of a cell; when the board is full somebody wipes it and starts again
  const { cv, map } = e.mesh.userData, x = cv.getContext('2d'), n = e.state.s % 60 || (e.state.s ? 60 : 0), r = rng(7 + Math.floor((e.state.s - 1) / 60)); x.clearRect(0, 0, 512, 128); x.strokeStyle = 'rgba(46,38,34,.82)'; x.lineWidth = 4; x.lineCap = 'round';
  for (let i = 0; i < n; i++) { const five = Math.floor(i / 5), j = i % 5, X = 14 + (five % 6) * 83 + r() * 3, Y = 8 + Math.floor(five / 6) * 62 + r() * 4; x.beginPath(); if (j < 4) { x.moveTo(X + j * 14, Y); x.lineTo(X + j * 14 + r() * 5 - 2, Y + 46); } else { x.moveTo(X - 9, Y + 38); x.lineTo(X + 54, Y + 6); } x.stroke(); } map.needsUpdate = true;
}

/* ---------- on the host: caught again, through the ring, and never without a ball ---------- */
system({ name: 'hoops', order: 42,
  after() {
    if (!G.host || !balls.size && !hoops.size) return;
    for (const e of balls) { if (!e.body || e.gone) continue; const D = e.dribble;
      if (D && !e.holder) { const p = G.players.get(D.p), l = e.body.linvel(), t = G.time - D.t; if (!p || p.dead || p.held || p.seat || t > 1.3) e.dribble = null; else if (l.y > 0 && t > .12 && (e.p.y > p.pos.y + .12 || l.y < 1.2) && Math.hypot(e.p.x - p.pos.x, e.p.z - p.pos.z) < 1.5) { e.dribble = null; grab(p, e); } }
      if (e.p.distanceToSquared(e.was) < 4 && !e.holder) for (const h of hoops) { rimOf(h, w); if (e.was.y >= w.y && e.p.y < w.y && Math.hypot(e.p.x - w.x, e.p.z - w.z) < RIM - .02 && (h.next || 0) < G.time) { h.next = G.time + .5; h.state.s++; touch(h); const l = e.body.linvel(); e.body.setLinvel({ x: l.x * .35, y: l.y * .6, z: l.z * .35 }, true); } } e.was.copy(e.p); }
    for (const h of hoops) if (h.state.main && !h.fed && G.time - h.born0 > 1.5) { h.fed = true; v.set(.4, 1.2, 3.4).applyQuaternion(h.q).add(h.p); let near = false; for (const e of balls) if (e.p.distanceTo(v) < 70) near = true; if (!near) spawn('basketball', { pos: v.toArray() }); }
  },
  frame(dt) {
    for (const h of hoops) { if (h.seen !== h.state.s) { const up = h.state.s > h.seen; h.seen = h.state.s; draw(h); if (up) { h.rip = 0; if (h.mesh.visible) { rimOf(h, w); snd('chain', w, .9, 1.25); } } } if (h.rip < 1.4) { h.rip += dt; const n = h.mesh.userData.net, k = Math.exp(-h.rip * 3.4) * Math.sin(h.rip * 21); n.scale.set(1 - k * .16, 1 + k * .34, 1 - k * .16); if (h.rip >= 1.4) n.scale.set(1, 1, 1); } }
    aim(dt);
  } });
on('impact', (e, f, o) => { if (e.kind !== 'basketball' || e.holder) return; const n = G.time; if (n - (e.sung || 0) < .07) return; e.sung = n; snd(o?.kind === 'hoop' && e.p.y > o.p.y + 2 ? 'clang' : 'bounce', e.p, clamp(f / 260, .12, .9), o?.kind === 'hoop' ? 1.5 : 1); });

/* ---------- your hands ---------- */
let load = 0, wait = 0, home = 0, beat = 0;               // beat: a dribble is going on, so the button may stay down
function aim(dt) {
  const p = G.me, e = p && get(p.held); wait -= dt; beat -= dt; if (e?.kind !== 'basketball' || p.dead || input.owner || p.mouseWait && beat < 0) { if (load) load = 0; home = 0; return; } home ||= p.grip.dist;
  if (input.held('Mouse2')) { load = Math.min(1, load + dt / .95); p.grip.dist = home - load * .24; p.lift = load; } else if (load) { const k = load; load = 0; p.grip.dist = home; wait = .35; act(e, 'shoot', [+k.toFixed(3), ...p.dir.toArray().map(n => +n.toFixed(4))]); return; }
  if (!load && !p.seat && input.held('Mouse0') && wait < 0) { wait = .16; beat = 1.6; act(e, 'dribble'); }
}
G.hoops = { hoops, balls, rimOf };
