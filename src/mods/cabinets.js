// Furniture that opens: every drawer, door and lid of a piece of real furniture (art/real.js) is a body of its own on a joint of its own, held by the furniture and not by the wall.
// So it is pulled by hand, or with E; it runs out when the thing is tipped over, and what lies inside falls out. Host moves them, guests see it.
//   furn { f: 'real', a: [name, opts] } (mods/giveway.js) is the furniture, 'flap' one moving piece: state { of: the furniture, m: name, i: piece }
import * as T from 'three';
import { G, STEP, LAYER, define, system, spawn, remove, get, on, emit, touch } from '../core.js';
import { clamp, hash, PI } from '../lib.js';
import * as R3 from '../art/real.js';

const a = new T.Vector3(), b = new T.Vector3(), q = new T.Quaternion(), q2 = new T.Quaternion(), flaps = new Set(), one = new T.Vector3(1, 1, 1), xyz = v => ({ x: v[0], y: v[1], z: v[2] }), snd = (n, p, v = 1, r = 1) => G.sfx.play(n, p, v, r);
export const isReal = e => e.kind === 'furn' && e.state.f === 'real';
const move = s => R3.movesOf(s.m)[s.i], way = m => m.how === 'slide' ? [0, 0, 1] : m.how === 'door' ? [0, 1, 0] : [1, 0, 0];
// how far: a drawer four fifths of its depth; a door swings away from its hinge, to the front; a lid stands up a little past straight, a flap lies level
const reach = m => m.how === 'slide' ? [0, m.size[2] * .72] : m.how === 'door' ? m.hinge[0] < 0 ? [-2, 0] : [0, 2] : m.how === 'lid' ? [-1.85, 0] : [0, 1.5], far = m => { const [x, y] = reach(m); return Math.abs(x) > y ? x : y; };
const NOISE = { slide: ['wood_creak', .25, 1.5], door: ['door_open', .5, 1.25], lid: ['lid_open', .7, 1], flap: ['latch', .7, .9] };
const flap = define('flap', { mass: 2, nosave: true, layer: LAYER.GROUND, hits: 0xffff & ~LAYER.GROUND, tags: ['nograb', 'place'], drag: .1, spin: .4, feel: 300, state: { of: 0, m: '', i: '', in: 0 },
  model(e) { const s = e.state, p = s.in && G.places?.roomAt?.(e.p); let m4; if (p?.real) m4 = new T.Matrix4().compose(e.p, e.q, one).premultiply(new T.Matrix4().compose(p.root.position, p.root.quaternion, one).invert()); const g = R3.thingOf(s.m + '/' + s.i, p?.real?.inside.userData, m4); e.forget = g.userData.forget; return g; },
  shape: e => { const m = move(e.state), l = R3.flapShape(m), v = l.reduce((n, s) => n + s[0] * s[1] * s[2], 0), kg = kilos(e.state); return l.map(([w, h, d, x, y, z]) => ({ w: Math.max(.008, w), h: Math.max(.008, h), d: Math.max(.008, d), at: [x, y, z], mass: kg * w * h * d / v, friction: .6 })); },
  spawned(e) {
    flaps.add(e); e.def = Object.create(flap, { mass: { value: kilos(e.state), enumerable: true } }); e.a = 0; e.side = 0; if (!G.host) return; const f = get(e.state.of), m = move(e.state), J = G.R.JointData, ax = xyz(way(m)); if (!f?.body) return;
    if (m.how === 'slide') e.joint = G.phys.createImpulseJoint(J.prismatic(xyz(m.mid), xyz([0, 0, 0]), ax), f.body, e.body, true); else e.joint = G.phys.createImpulseJoint(J.revolute(xyz(m.mid.map((v, i) => v + m.hinge[i])), xyz(m.hinge), ax), f.body, e.body, true);
    e.joint.setContactsEnabled(false); e.joint.setLimits(...reach(m)); rub(e, m);      // never put to sleep by hand: a body on a joint that sleeps and is woken in the same step brings the physics down
  },
  removed(e) { flaps.delete(e); e.forget?.(); e.joint = null; },
  actions: e => e.lock ? [] : [{ id: 'open', icon: 'open' }],
  act(e, id, p) { if (id !== 'open' || !e.joint || p.pos.distanceTo(e.p) > 4) return; const f = get(e.state.of), m = move(e.state), full = far(m), open = Math.abs(where(e, f, m)) < Math.abs(full) * .45; f?.body.wakeUp(); e.body.wakeUp(); e.push = G.time + 1.1; e.joint.configureMotorPosition(open ? full * (m.how === 'door' ? .8 : 1) : 0, m.how === 'lid' ? 190 : m.how === 'slide' ? 45 : 30, m.how === 'lid' ? 20 : m.how === 'slide' ? 12 : 9); emit('noise', e.p, .12, p); } });
const kilos = s => { const m = move(s), v = m.size[0] * m.size[1]; return clamp(m.how === 'slide' ? v * m.size[2] * 60 + 1.2 : v * 13, .8, 14); };
// so it stays where it is left; shut, a door or a drawer is held by a catch
const rub = (e, m) => m.how !== 'lid' && Math.abs(where(e, get(e.state.of), m) / far(m)) < .06 ? e.joint.configureMotorPosition(0, 14, 5) : e.joint.configureMotorVelocity(0, m.how === 'slide' ? 7 : m.how === 'door' ? 2.2 : 1.2);
function where(e, f, m) { if (!f) return 0; q.copy(f.q).invert(); if (m.how === 'slide') return a.copy(e.p).sub(f.p).applyQuaternion(q).z - m.mid[2]; q.multiply(e.q); const k = way(m); return 2 * Math.atan2(q.x * k[0] + q.y * k[1] + q.z * k[2], q.w) * (q.w < 0 ? -1 : 1); }

on('spawn', e => { if (!G.host || !isReal(e) || !e.body) return; const name = e.state.a[0], l = R3.movesOf(name); for (const i in l) if (!['off', 'spin'].includes(l[i].how)) { a.set(...l[i].mid).applyQuaternion(e.q).add(e.p); (e.flaps ||= []).push(spawn('flap', { pos: a.toArray(), rot: e.q.toArray(), state: { of: e.id, m: name, i, in: e.state.in } })); } });
on('remove', e => { if (e.flaps) for (const f of e.flaps) if (!f.gone) remove(f); });
on('tug', e => { const f = e.kind === 'flap' && get(e.state.of); if (f) { f.body?.wakeUp(); e.push = 0; if (e.joint) rub(e, move(e.state)); } });
export const flapsOf = e => e.flaps || [];
// one that stands open already: somebody was here before
export const ajar = (e, k = 1) => { const f = get(e.state.of), m = move(e.state); if (!f?.body || !e.joint) return; const t = far(m) * k; if (m.how === 'slide') a.set(m.mid[0], m.mid[1], m.mid[2] + t).applyQuaternion(f.q).add(f.p), q2.copy(f.q); else { q2.setFromAxisAngle(b.set(...way(m)), t); b.set(...m.hinge).applyQuaternion(q2).negate(); a.set(...m.mid).add(q.set(0, 0, 0, 1) && new T.Vector3(...m.hinge)).add(b).applyQuaternion(f.q).add(f.p); q2.premultiply(f.q); } e.body.setTranslation({ x: a.x, y: a.y, z: a.z }, true); e.body.setRotation({ x: q2.x, y: q2.y, z: q2.z, w: q2.w }, true); e.p.copy(a); e.q.copy(q2); e.side = 1; };
system({ name: 'cabinets', order: 86.5,
  fixed() {
    if (!G.host) return; for (const e of flaps) {
      if (!e.joint || !e.body) continue; if (e.push && G.time > e.push) { e.push = 0; rub(e, move(e.state)); } if (e.body.isSleeping()) continue;
      const m = move(e.state), f = get(e.state.of), v = Math.abs(where(e, f, m) / far(m)), side = v < .06 ? 0 : v > .94 ? 2 : 1; if (side !== e.side) { const l = e.body.linvel(), sp = Math.hypot(l.x, l.y, l.z); if (e.side === 0) { const [n, vol, r] = NOISE[m.how]; snd(m.tin ? 'metal' : n, e.p, vol, r * (.9 + hash(e.id) * .2)); } else if (side === 0 && sp > .12) snd(m.how === 'slide' ? 'knock' : m.tin ? 'clank' : 'lid_shut', e.p, clamp(.3 + sp * .5), 1.1); e.side = side; if (!e.push) rub(e, m); }
    }
  },
  frame(dt) { for (const e of G.ents.values()) if (isReal(e) && e.lamp) { const p = G.places?.live.get(String(e.state.at || '').split('/')[0]); e.lamp.visible = !!p?.power && e.flaps?.some(f => f.side > 0); } } });
