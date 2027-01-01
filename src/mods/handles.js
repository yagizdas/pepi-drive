// Everything in the world that a hand can move without carrying it off: drawers, roller shutters, levers, valves, cranks, a winch with a real cable, hanging signs and lamps, a plank to seesaw on.
// Each is one body on one joint to a fixed point. The hand (tug) moves it, E is the lazy way. What it does follows from where it is, never from the key.
//   art/buildings.js writes them down with b.rig(type, x, y, z, { ry, ...state }); mods/places.js spawns them as 'rig'. state.link: key of the machine it works ('f3').
import * as T from 'three';
import { G, STEP, LAYER, define, system, spawn, get, on, emit, touch } from '../core.js';
import { hang, unhang } from '../bonds.js';
import * as P from '../player.js';
import { clamp, kit, group, hash, PI, TAU, MAT } from '../lib.js';
import * as A from '../art/buildings.js';
import { hose } from '../art/robots.js'; import { thingOf } from '../art/real.js'; import * as FIT from '../art/depot/fittings.js'; import * as WORKSHOP from '../art/workshop/fittings.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), q = new T.Quaternion(), rigs = new Set(), xyz = v => ({ x: v.x, y: v.y, z: v.z }), snd = (n, p, v = 1, r = 1) => G.sfx.play(n, p, v, r);
const S = (w, h, d, x = 0, y = 0, z = 0, o) => ({ w, h, d, at: [x, y, z], ...o }), WOOD = '#8d6440', STEEL = '#8b8f90', DARK = '#33302e';
/* type: { slide or turn: axis | ball: true, at: pivot in the part, min, max, rub (what slows it), kg, shape, model, step(e, v) every tick while awake, use(e, p) for E } */
// lamps from models.json: radius, height and middle of what one can bump into, over their lowest point. The rope above is nothing to the hand
const HUNG = { hanging_industrial_lamp: [[.26, .34, .2], [.07, .3, .52]], lantern_chandelier_01: [[.27, .42, .24], [.08, .3, .6]], modern_ceiling_lamp_01: [[.2, .22, .12]] };
function hung(s, e) {
  const m = new T.Matrix4().makeScale(s.s, s.s, s.s).setPosition(0, -s.drop, 0), p = s.in && G.places?.roomAt?.(e.p), out = new T.Group(); let m4; if (p?.real) m4 = new T.Matrix4().compose(e.p, e.q, ONE).multiply(m).premultiply(new T.Matrix4().compose(p.root.position, p.root.quaternion, ONE).invert());
  const g = thingOf(s.m, p?.real?.inside.userData, m4); e.forget = g.userData.forget; g.position.y = -s.drop; g.scale.setScalar(s.s); out.add(g); return out;
}
const ONE = new T.Vector3(1, 1, 1);
const TYPE = {
  drawer: { slide: [0, 0, 1], min: 0, max: s => s.d * .82, rub: 24, kg: 3.2, big: [0, 1], shape: s => [S(s.w, .02, s.d, 0, -s.h / 2 + .01, 0), S(s.w, s.h, .025, 0, 0, s.d / 2 - .012), S(s.w, s.h * .7, .02, 0, -s.h * .1, -s.d / 2 + .01), S(.02, s.h * .7, s.d, -s.w / 2 + .01, -s.h * .1, 0), S(.02, s.h * .7, s.d, s.w / 2 - .01, -s.h * .1, 0)],
    model: s => { const k = kit(), c = s.c || WOOD, i = '#c9a878'; k.box(s.w, .02, s.d, i, 0, -s.h / 2 + .01, 0).box(s.w + .03, s.h, .025, c, 0, 0, s.d / 2 - .012).box(s.w, s.h * .7, .02, i, 0, -s.h * .1, -s.d / 2 + .01); for (const x of [-1, 1]) k.box(.02, s.h * .7, s.d, i, x * (s.w / 2 - .01), -s.h * .1, 0); k.box(.14, .022, .03, '#d59a2f', 0, .01, s.d / 2 + .018); return k.mesh('matte'); }, ends: ['wood_slide', 'door_close'] },
  shutter: { slide: [0, 1, 0], min: 0, max: s => s.h - .35, rub: 160, kg: 26, big: [0, 1], still: true, shape: s => [S(s.w, s.h, .07)], model: s => { if (s.look) return (s.look === 'workshop' ? WORKSHOP : FIT).shutter(s); const g = new T.Group(), k = kit(), n = Math.round(s.h / .17); for (let i = 0; i < n; i++) k.cyl(.09, .09, s.w, i % 2 ? s.c || STEEL : '#7d8182', 0, -s.h / 2 + (i + .5) * s.h / n, 0, 0, 0, PI / 2, 5); k.box(s.w, .09, .1, DARK, 0, -s.h / 2 + .045, 0).box(.3, .05, .1, '#d59a2f', 0, -s.h / 2 + .16, .08); const m = k.mesh('metal'); m.scale.z = .35; g.add(m); g.userData.roll = m; return g; }, ends: ['shutter', 'shutter'],
    // open: 1 stands open from the start; bolt: 1 is bolted from the inside, only who stands in there can draw it
    init(e) { const s = e.state, t = e.D.max(s); if (s.bolt) return e.joint.setLimits(0, 0); if (s.open) { e.p.y += t; e.body.setTranslation(xyz(e.p), true); e.at1 = 2; } } },
  lever: { turn: [1, 0, 0], min: -.7, max: .7, rub: .8, kg: 1.4, shape: s => [S(.05, .34, .05, 0, .17, 0), S(.12, .07, .07, 0, .34, 0)], model: () => group(kit().cyl(.018, .022, .34, STEEL, 0, .17, 0).box(.13, .065, .065, '#b8382b', 0, .35, 0).mesh('metal')),
    init(e) { e.side = e.state.on ? 1 : -1; e.joint.configureMotorPosition(e.side * .62, 70, 8); }, step(e, v) { const side = v > .12 ? 1 : v < -.12 ? -1 : e.side; if (side === e.side) return; e.side = side; e.state.on = side > 0 ? 1 : 0; touch(e); e.joint.configureMotorPosition(side * .62, 70, 8); snd('lever', e.p, .9); emit('noise', e.p, .15, e.by || null); const m = linked(e); if (m && !!m.state.on !== side > 0) m.def.act(m, 'use', e.by || G.me); }, use(e, p) { e.by = p; e.joint.configureMotorPosition(-e.side * .65, 170, 16); e.body.wakeUp(); } },
  valve: { turn: [0, 0, 1], turns: 1.6, rub: .5, kg: 2.2, shape: () => [S(.36, .07, .05), S(.07, .36, .05)], model: s => s.look ? FIT.valve(s) : group(kit().torus(.17, .022, '#b8382b', 0, 0, 0).box(.32, .03, .025, STEEL, 0, 0, 0).box(.03, .32, .025, STEEL, 0, 0, 0).cyl(.035, .035, .1, STEEL, 0, 0, -.04, PI / 2).mesh('metal')),
    step(e) { const o = clamp(e.a / (TAU * 1.6)); if (Math.abs(o - (e.state.o || 0)) > .04 || o === 0 && e.state.o) { e.state.o = Math.round(o * 50) / 50; touch(e); } if ((e.creak = (e.creak || 0) + Math.abs(e.w) * STEP) > 1.4) { e.creak = 0; snd('squeak', e.p, .4, .7 + Math.random() * .2); } }, always(e) { if (e.state.o > .03) emit('tap', linked(e), e.state.o, e.by); }, use(e, p) { e.by = p; e.goal = e.a > TAU * .8 ? 0 : TAU * 1.6; } },
  crank: { turn: [1, 0, 0], turns: Infinity, rub: 1.2, kg: 3, shape: () => [S(.05, .34, .05, 0, .13, 0), S(.2, .06, .06, .1, .3, 0)], model: () => WORKSHOP.crank(), step(e) { const h = get(e.state.hook); if (h) reel(e, h); }, use(e, p) { e.by = p; e.goal = e.a + TAU; } },
  sign: { turn: [1, 0, 0], min: -1.3, max: 1.3, rub: .12, kg: 5, shape: s => [S(s.w, s.h, .04, 0, -s.h / 2 - .16, 0)], wind: .5, model: s => { const g = group(A.label(s.text || 'OPEN', s.w, s.h, { bg: s.bg || '#e9d9b6', fg: s.fg || DARK })), l = g.children[0], k = kit().box(s.w + .06, s.h + .06, .03, s.c || WOOD, 0, -s.h / 2 - .16, 0); l.position.set(0, -s.h / 2 - .16, .02); const r = A.label(s.text || 'OPEN', s.w, s.h, { bg: s.bg || '#e9d9b6', fg: s.fg || DARK }); r.position.set(0, -s.h / 2 - .16, -.02); r.rotation.y = PI; for (const x of [-1, 1]) k.cyl(.008, .008, .17, STEEL, x * s.w * .4, -.08, 0); g.add(r, k.mesh('matte')); return g; }, creak: ['squeak', .22] },
  lamp: { ball: true, rub: 0, kg: 1.3, damp: .8, air: .45, shape: s => s.m ? HUNG[s.m].map(([r, h, y]) => ({ t: 'cyl', r: r * s.s, h: h * s.s, at: [0, y * s.s - s.drop, 0] })) : [{ t: 'cyl', r: .14, h: .16, at: [0, -s.drop - .06, 0] }], model: (s, e) => { if (s.m) return hung(s, e); const k = kit().cyl(.01, .01, s.drop, DARK, 0, -s.drop / 2, 0, 0, 0, 0, 6); if (s.shade) k.cyl(.05, .2, .14, s.c || '#4b8d88', 0, -s.drop - .04, 0); return group(k.mesh('matte')); }, wind: .02,
    look(e) { const p = G.places?.live.get(e.state.at), l = p?.b?.lamps[e.state.li]; if (!l) return; e.home0 ||= [...l.p]; b.set(0, -(e.state.off ?? e.state.drop + .13), 0).applyQuaternion(e.mesh.quaternion).add(e.mesh.position).sub(p.root.position).applyAxisAngle(a.set(0, 1, 0), -p.yaw); l.p[0] = b.x; l.p[1] = b.y; l.p[2] = b.z; l.mesh?.position.copy(b); if (l.mesh) l.mesh.updateMatrix(); } },
  seesaw: { turn: [0, 0, 1], min: -.24, max: .24, rub: 5, kg: 26, all: true, shape: s => [S(s.w, .07, .4), S(.04, .3, .3, -s.w * .38, .18, 0), S(.04, .3, .3, s.w * .38, .18, 0)], model: s => { const k = kit().box(s.w, .07, .4, s.c || WOOD, 0, 0, 0); for (const x of [-1, 1]) { k.box(.32, .02, .36, '#d59a2f', x * s.w * .44, .045, 0).box(.03, .32, .03, STEEL, x * s.w * .38, .19, .13).box(.03, .32, .03, STEEL, x * s.w * .38, .19, -.13).cyl(.02, .02, .3, '#b8382b', x * s.w * .38, .33, 0, PI / 2); } return group(k.mesh('matte')); },
    always(e) { q.copy(e.q).invert(); for (const p of G.players.values()) { if (p.seat || !p.grounded || p.pos.distanceToSquared(e.p) > 9) continue; a.copy(p.pos).sub(e.p).applyQuaternion(q); if (Math.abs(a.x) > e.state.w / 2 + .1 || Math.abs(a.z) > .45 || a.y < 0 || a.y > 1.4) continue; e.body.applyImpulseAtPoint({ x: 0, y: -720 * STEP, z: 0 }, xyz(p.pos), true); } }, creak: ['wood_creak', .3] },
  hook: { ball: true, rub: 0, kg: 14, damp: .25, wind: .4, shape: s => [S(.1, .3, .1, 0, -s.drop - .1, 0, { mass: 13 }), S(.02, s.drop, .02, 0, -s.drop / 2, 0, { mass: 1 })], model: s => WORKSHOP.hook(s), creak: ['chain', .3] },
};
const linked = e => { const p = G.places?.live.get(e.state.at); return p?.ents.find(o => !o.gone && o.state.k === e.state.link) || null; };
const kg = s => TYPE[s.t].kg * (s.kg || 1);
const rig = define('rig', { mass: 3, nosave: true, layer: LAYER.GROUND, hits: 0xffff & ~(LAYER.GROUND | LAYER.FURN), tags: ['nograb', 'place'], drag: .05, spin: .1, feel: 300, state: { t: 'lever', w: .5, h: .2, d: .4 }, model: e => TYPE[e.state.t].model(e.state, e), shape: e => TYPE[e.state.t].shape(e.state),
  spawned(e) {
    const D = e.D = TYPE[e.state.t], s = e.state; e.def = Object.create(rig, { mass: { value: kg(s), enumerable: true } }); e.home = e.p.clone(); e.homeQ = e.q.clone(); e.y0 = e.p.y; e.a = 0; e.w = 0; e.yields = !!D.ball; rigs.add(e); if (!G.host) return; const R = G.R, B = e.body; let m = 0; for (let i = 0; i < B.numColliders(); i++) m += B.collider(i).mass(); for (let i = 0; i < B.numColliders(); i++) B.collider(i).setMass(B.collider(i).mass() * kg(s) / m); if (D.damp !== undefined) { B.setAngularDamping(D.damp); B.setLinearDamping(D.air ?? .02); } if (D.still) B.setGravityScale(0, true);
    e.anchor = G.phys.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(e.p.x, e.p.y, e.p.z).setRotation(B.rotation())); const o = { x: 0, y: 0, z: 0 }, ax = D.slide || D.turn; const d = D.slide ? R.JointData.prismatic(o, o, { x: ax[0], y: ax[1], z: ax[2] }) : D.turn ? R.JointData.revolute(o, o, { x: ax[0], y: ax[1], z: ax[2] }) : R.JointData.spherical(o, o);
    e.joint = G.phys.createImpulseJoint(d, e.anchor, B, true); e.joint.setContactsEnabled(false); if (D.max !== undefined) e.joint.setLimits(D.min, typeof D.max === 'function' ? D.max(s) : D.max); if (D.rub) e.joint.configureMotorVelocity(0, D.rub); D.init?.(e); B.sleep();
  },
  removed(e) { rigs.delete(e); e.forget?.(); if (e.anchor) G.phys.removeRigidBody(e.anchor); e.anchor = e.joint = null; if (e.home0) { const l = G.places?.live.get(e.state.at)?.b?.lamps[e.state.li]; if (l) l.p = e.home0; } },
  actions: e => TYPE[e.state.t].use || TYPE[e.state.t].slide ? [{ id: 'move', icon: 'turn', hold: e.state.t === 'crank' ? .01 : 0 }] : [],
  act(e, id, p) { if (id !== 'move' || p.pos.distanceTo(e.p) > 6 || !e.joint) return; const D = e.D; if (e.state.bolt) { if (a.copy(p.pos).sub(e.home).applyQuaternion(q.copy(e.homeQ).invert()).z > 0) return snd('locked', e.p, .9); e.state.bolt = 0; touch(e); const r = G.places?.rec?.(e.state.at); if (r) (r.s ||= {})[e.state.k] = { bolt: 0 }; e.joint.setLimits(0, D.max(e.state)); snd('latch', e.p, .9, .8); } e.body.wakeUp(); if (D.use) return D.use(e, p); const top = D.max(e.state), open = where(e) < top * .5; e.push = G.time + (D.still ? 2.4 : 1); e.joint.configureMotorPosition(open ? top : 0, D.still ? 9 : 40, D.still ? 6 : 12);/* the engine counts these per kilogram */ e.body.wakeUp(); emit('noise', e.p, .15, p); } });
const where = e => { const D = e.D, ax = D.slide || D.turn; if (!ax) return 0; if (D.slide) return a.copy(e.p).sub(e.home).applyQuaternion(q.copy(e.homeQ).invert()).dot(b.set(...ax)); q.copy(e.homeQ).invert().multiply(e.q); return 2 * Math.atan2(q.x * ax[0] + q.y * ax[1] + q.z * ax[2], q.w) * (q.w < 0 ? -1 : 1); };
on('rebase', (dx, dz) => { for (const e of rigs) { e.home.x -= dx; e.home.z -= dz; } }); on('tug', (e, p) => { if (e.kind === 'rig') { e.by = p; e.goal = undefined; } });

/* ---------- the winch: a drum, a crank, and a cable that only pulls ---------- */
const DRUM = .09, HOLD = 9000;
define('winchhook', { mass: 2.6, nosave: true, tags: ['junk', 'hook'], hold: .8, spin: 1, state: { rig: 0 }, shape: [S(.1, .24, .06)], model: () => WORKSHOP.winchhook(),
  uses: (e, p, L) => L?.e?.body && L.e.id !== e.state.rig && L.p && P.canTug(L.e) ? [{ id: 'hitch', key: 'KeyE', icon: 'hand', arg: hitchArg(L) }] : [],
  act(e, id, p, arg) { if (id !== 'hitch' || !arg) return; let o = get(arg[0]); while (o?.mount) o = get(o.mount.to); if (!o?.body || o.def.fixed) return; c.set(arg[1], arg[2], arg[3]); if (c.length() > 8) return; if (p.held === e.id) P.drop(p); a.copy(c).applyQuaternion(o.q).add(o.p); if (a.distanceTo(p.eye) > 5) return; const B = e.body; B.setTranslation(xyz(a), true); e.p.copy(a); hang(e, o, { at: c.toArray(), own: [0, -.05, 0], strength: 2e4 }); const R = get(e.state.rig); if (R?.home) R.len = drum(R, b).distanceTo(e.p) + .15; snd('latch', a, .9); },
  spawned(e) { e.rope = hose(); e.rope.visible = false; G.scene.add(e.rope); }, removed(e) { e.rope.removeFromParent(); e.rope.geometry.dispose(); } });
const hitchArg = L => { let o = L.e; while (o?.mount) o = get(o.mount.to); if (!o) return null; return [o.id, ...a.copy(L.p).sub(o.p).applyQuaternion(q.copy(o.q).invert()).toArray().map(v => Math.round(v * 1000) / 1000)]; };
on('grab', (p, e) => { if (e.kind === 'winchhook' && e.hang) unhang(e); });
const drum = (e, o = c) => o.set(-.25, 0, 0).applyQuaternion(e.homeQ).add(e.home);
function reel(e, h) {                                                  // e: crank, h: hook. Turning winds up; the pawl keeps what is won, a hand on the hook pulls it out again
  const root = h.hang?.to || h, D = drum(e), d = h.p.distanceTo(D); e.len ??= d + .05; const turn = e.a - (e.a1 ?? e.a); e.a1 = e.a; if (turn) { e.len = clamp(e.len - turn * DRUM * 1.6, .35, 30); if ((e.click = (e.click || 0) + Math.abs(turn)) > .55) { e.click = 0; snd('click', e.p, .35, 1.5); } } if (h.holder || !h.hang && d > e.len && !turn) e.len = Math.min(30, Math.max(e.len, d));
  if (h.holder && d > 29.5) { const p = G.players.get(h.holder); if (p) P.drop(p); }
  const ext = d - e.len; let F = 0; if (ext > 0) { b.copy(D).sub(h.p).normalize(); const B = root.body, v = B.velocityAtPoint(xyz(h.p)), out = -(v.x * b.x + v.y * b.y + v.z * b.z), m = Math.min(B.mass(), 900); F = clamp(ext * m * 40 + out * m * 9, 0, HOLD * 1.3); if (F > HOLD) e.over = (e.over || 0) + STEP; else e.over = 0; B.applyImpulseAtPoint({ x: b.x * F * STEP, y: b.y * F * STEP, z: b.z * F * STEP }, xyz(h.p), true); if (h.hang && e.over > .25) { snd('snap', h.p, 1, .7); unhang(h, true); e.over = 0; } }
  if (Math.abs((e.load || 0) - F) > 60) { e.load = F; if (e.goal === undefined) e.joint.configureMotorVelocity(0, 1.2 + F * .02); }
}

/* ---------- every step ---------- */
const gust = V(); let n = 0;
system({ name: 'handles', order: 86,
  fixed() {
    if (!G.host) return; n++; const wind = G.weather.wind;
    for (const e of rigs) {
      const D = e.D, B = e.body; if (!B || !e.joint) continue; D.always?.(e); const hook = e.state.t === 'crank' && get(e.state.hook); if (hook && !hook.gone && (!hook.body.isSleeping() || hook.holder || hook.hang)) { reel(e, hook); }
      if (D.wind && n % 20 === 0 && wind && wind.lengthSq() > 30) { let near = false; for (const p of G.players.values()) if (p.pos.distanceToSquared(e.p) < 900) near = true; if (near && !roofed(e)) { const g = D.wind * wind.lengthSq() * .012 * (.4 + hash(n, e.id)); gust.copy(wind).normalize().multiplyScalar(g); B.applyImpulse(xyz(gust), true); } }
      if (B.isSleeping()) continue; const l = B.angvel(), ax = D.slide || D.turn; let v = 0; if (D.turn) { b.set(...ax).applyQuaternion(e.homeQ); e.w = l.x * b.x + l.y * b.y + l.z * b.z; if (D.turns) { e.a += e.w * STEP; if (D.turns < 99 && (e.a < 0 || e.a > TAU * D.turns)) { const lim = e.a < 0 ? 0 : TAU * D.turns; if (!e.stop) { snd('clank', e.p, .4, 1.3); e.stop = true; } e.joint.configureMotorVelocity(clamp((lim - e.a) * 8, -3, 3), 60); if (Math.abs(lim - e.a) < .02) e.a = lim; } else if (e.stop) { e.stop = false; e.joint.configureMotorVelocity(0, D.rub); } } }
      if (e.goal !== undefined) { const left = e.goal - e.a; if (Math.abs(left) < .15) { e.goal = undefined; e.joint.configureMotorVelocity(0, D.rub + (e.load || 0) * .02); } else e.joint.configureMotorVelocity(Math.sign(left) * 5, 40 + (e.load || 0) * .05); }
      if (e.push && G.time > e.push) { e.push = 0; e.joint.configureMotorVelocity(0, D.rub); }
      if (D.step || D.slide || D.creak) v = where(e); if (D.slide) { const top = D.max(e.state), side = v < .02 ? 0 : v > top - .02 ? 2 : 1, sp = B.linvel(), s = Math.hypot(sp.x, sp.y, sp.z); if (side !== (e.at1 ?? 0)) { snd(side === 1 ? D.ends[0] : D.ends[1], e.p, .6); if (side !== 1) emit('noise', e.p, .12, e.by || null); e.at1 = side; } if (s > .02) e.roll = (e.roll || 0) + s * STEP; if (e.roll > .5) { e.roll = 0; snd(D.ends[0], e.p, .35); } }
      if (D.creak) { const sg = Math.sign(e.w || l.x + l.z); if (sg !== e.sg && Math.hypot(l.x, l.y, l.z) > .25 && G.time > (e.next || 0)) { e.next = G.time + .8; snd(D.creak[0], e.p, D.creak[1], .8 + hash(e.id) * .5); } e.sg = sg; }
      D.step?.(e, v);
    }
  },
  frame() {
    for (const e of rigs) { const D = TYPE[e.state.t]; D.look?.(e); const r = e.mesh.userData.roll; if (r) { const s = e.state, o = clamp(e.mesh.position.y - (e.y0 ?? e.mesh.position.y), 0, s.h), k = Math.max(.08, 1 - o / s.h); r.scale.y = k; r.position.y = -s.h / 2 * (1 - k); } }
    for (const e of G.ents.values()) if (e.kind === 'winchhook') { const R = get(e.state.rig); e.rope.visible = !!R; if (R) { R.home ||= R.p.clone(); R.homeQ ||= R.q.clone(); drum(R); e.mesh.localToWorld(b.set(0, .11, 0)); e.rope.userData.lay(c, b, G.host ? Math.max(R.len || 0, c.distanceTo(b)) : c.distanceTo(b) * 1.02, R.home.y - .7); } }
  } });
const roofed = e => e.roof ??= !!G.phys.castRay(new G.R.Ray({ x: e.p.x, y: e.p.y + .3, z: e.p.z }, { x: 0, y: 1, z: 0 }), 6, true, undefined, undefined, undefined, e.body);
G.handles = { rigs, TYPE, where };
