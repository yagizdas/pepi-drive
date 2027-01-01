// Furniture that opens: every drawer, door and lid of a piece of real furniture (art/real.js) is a body of its own on a joint of its own, held by the furniture and not by the wall.
// So it is pulled by hand, or with E; it runs out when the thing is tipped over, and what lies inside falls out. Host moves them, guests see it.
// Taken in the hand or laid in a boot, a box and all that is in it are one thing: lids fall shut, lids, drawers and contents are mounted on it ('lid:<piece>', 'in:<n>') and come loose again where it is put down.
// A lid or a door opens as far as there is room: its way is felt out for walls and furniture first.
//   furn { f: 'real', a: [name, opts] } (mods/giveway.js) is the furniture, 'flap' one moving piece: state { of: the furniture, m: name, i: piece }
import * as T from 'three';
import { G, STEP, LAYER, layers, define, system, spawn, remove, get, on, emit, touch, mount, unmount, is } from '../core.js';
import { inBox } from '../player.js';
import { clamp, hash, PI } from '../lib.js';
import * as R3 from '../art/real.js';

const a = new T.Vector3(), b = new T.Vector3(), q = new T.Quaternion(), q2 = new T.Quaternion(), flaps = new Set(), one = new T.Vector3(1, 1, 1), xyz = v => ({ x: v[0], y: v[1], z: v[2] }), snd = (n, p, v = 1, r = 1) => G.sfx.play(n, p, v, r);
export const isReal = e => e.kind === 'furn' && e.state.f === 'real';
const move = s => R3.movesOf(s.m)[s.i], way = m => m.how === 'slide' ? [0, 0, 1] : m.how === 'door' ? [0, 1, 0] : [1, 0, 0];
// how far: a drawer four fifths of its depth; a door swings away from its hinge, to the front; a lid stands up a little past straight, a flap lies level
const reach = m => m.how === 'slide' ? [0, m.size[2] * .72] : m.how === 'door' ? m.hinge[0] < 0 ? [-2, 0] : [0, 2] : m.how === 'lid' ? [-1.85, 0] : [0, 1.5], far = m => { const [x, y] = reach(m); return Math.abs(x) > y ? x : y; };
const NOISE = { slide: ['wood_creak', .25, 1.5], door: ['door_open', .5, 1.25], lid: ['lid_open', .7, 1], flap: ['latch', .7, .9] };
const flap = define('flap', { mass: 2, nosave: true, layer: LAYER.GROUND, hits: 0xffff & ~(LAYER.GROUND | LAYER.FURN), tags: ['nograb', 'place'], drag: .1, spin: .4, feel: 300, state: { of: 0, m: '', i: '', in: 0 },
  model(e) { const s = e.state, p = s.in && G.places?.roomAt?.(e.p); let m4; if (p?.real) m4 = new T.Matrix4().compose(e.p, e.q, one).premultiply(new T.Matrix4().compose(p.root.position, p.root.quaternion, one).invert()); const g = R3.thingOf(s.m + '/' + s.i, p?.real?.inside.userData, m4); e.forget = g.userData.forget; return g; },
  shape: e => { const m = move(e.state), l = R3.flapShape(m), v = l.reduce((n, s) => n + s[0] * s[1] * s[2], 0), kg = kilos(e.state); return l.map(([w, h, d, x, y, z]) => ({ w: Math.max(.008, w), h: Math.max(.008, h), d: Math.max(.008, d), at: [x, y, z], mass: kg * w * h * d / v, friction: .6 })); },
  spawned(e) {
    flaps.add(e); e.def = Object.create(flap, { mass: { value: kilos(e.state), enumerable: true } }); e.a = 0; e.side = 0; if (!G.host) return; const f = get(e.state.of), m = move(e.state), J = G.R.JointData, ax = xyz(way(m)); if (!f?.body) return;
    if (m.how === 'slide') e.joint = G.phys.createImpulseJoint(J.prismatic(xyz(m.mid), xyz([0, 0, 0]), ax), f.body, e.body, true); else e.joint = G.phys.createImpulseJoint(J.revolute(xyz(m.mid.map((v, i) => v + m.hinge[i])), xyz(m.hinge), ax), f.body, e.body, true);
    if (m.how === 'flap') e.joint.configureMotorModel(G.R.MotorModel.ForceBased); e.joint.setContactsEnabled(false); e.joint.setLimits(...reach(m)); rub(e, m);      // never put to sleep by hand: a body on a joint that sleeps and is woken in the same step brings the physics down
  },
  removed(e) { flaps.delete(e); e.forget?.(); e.joint = null; },
  actions: e => e.lock || e.mount && away(get(e.state.of) || e) ? [] : [{ id: 'open', icon: 'open' }],
  act(e, id, p) { const f = get(e.state.of); if (e.mount && f && packed.has(f) && !away(f)) unpack(f); if (id !== 'open' || !e.joint || e.mount || p.pos.distanceTo(e.p) > 4) return; const m = move(e.state), full = roomFor(e, f, m), open = Math.abs(where(e, f, m)) < Math.abs(full) * .45; f?.body.wakeUp(); e.body.wakeUp(); e.push = G.time + 1.1; if (open && e.tight && f.def.mass < 40) { const M = f.body.mass(); a.set(0, 0, M * 1.1).applyQuaternion(f.q); f.body.applyImpulse({ x: a.x, y: M * .3, z: a.z }, true); }      /* a chest right at the wall comes forward a little */ e.joint.configureMotorPosition(open ? full * (m.how === 'door' && full === far(m) ? .8 : 1) : 0, m.how === 'lid' ? 190 : m.how === 'flap' ? 26 : m.how === 'slide' ? 45 : 30, m.how === 'lid' ? 20 : m.how === 'flap' ? 6 : m.how === 'slide' ? 12 : 9); emit('noise', e.p, .12, p); } });
const kilos = s => { const m = move(s), v = m.size[0] * m.size[1]; return clamp(m.how === 'slide' ? v * m.size[2] * 60 + 1.2 : v * 13, .8, 14); };
// so it stays where it is left; shut, a door or a drawer is held by a catch. An oven door (flap) has its hinge below: it weighs on the catch and has to be lifted to be shut (up to 4.3 Nm). Its motor works in real newton metres (ForceBased, in spawned): the usual kind forgets how far the weight is from the hinge, so it fell open by itself and stayed open
const rub = (e, m) => m.how === 'lid' && e.short && Math.abs(e.short) < 1.5 && e.side === 2 ? e.joint.configureMotorPosition(e.short, 60, 10) : m.how !== 'lid' && Math.abs(where(e, get(e.state.of), m) / far(m)) < .06 ? e.joint.configureMotorPosition(0, m.how === 'flap' ? 70 : 14, m.how === 'flap' ? 10 : 5) : e.joint.configureMotorVelocity(0, m.how === 'slide' ? 7 : m.how === 'door' ? 2.2 : 1.2);
function where(e, f, m) { if (!f) return 0; q.copy(f.q).invert(); if (m.how === 'slide') return a.copy(e.p).sub(f.p).applyQuaternion(q).z - m.mid[2]; q.multiply(e.q); const k = way(m); return 2 * Math.atan2(q.x * k[0] + q.y * k[1] + q.z * k[2], q.w) * (q.w < 0 ? -1 : 1); }

// where a piece is, seen from its furniture, when it stands open by t
function poseOf(m, t, p, r) { if (m.how === 'slide') { p.set(m.mid[0], m.mid[1], m.mid[2] + t); return void r.identity(); } r.setFromAxisAngle(b.set(...way(m)), t); p.set(...m.hinge).applyQuaternion(r).negate(); p.x += m.mid[0] + m.hinge[0]; p.y += m.mid[1] + m.hinge[1]; p.z += m.mid[2] + m.hinge[2]; }
/* how far it can open here: its shape is put at every tenth of the way. What it touches when it is shut does not count, and loose little things are pushed aside. The joint gets that as its limit */
const pp = new T.Vector3(), pr = new T.Quaternion(), sp = new T.Vector3(), HARD = layers(0xffff, LAYER.GROUND | LAYER.CAR), N0 = 14;
function roomFor(e, f, m) {
  const full = far(m), L = R3.flapShape(m), touchy = new Set(), at = t => { let hit = false; poseOf(m, t, pp, pr); pp.applyQuaternion(f.q).add(f.p); pr.premultiply(f.q); for (const [w, h, d, x, y, z] of L) { sp.set(x, y, z).applyQuaternion(pr).add(pp); G.phys.intersectionsWithShape(sp, pr, new G.R.Cuboid(Math.max(.004, w / 2 - .012), Math.max(.004, h / 2 - .012), Math.max(.004, d / 2 - .012)), c => { const o = c.parent()?.userData; if (c.isSensor() || o === e || o === f || o?.kind === 'flap' && o.state.of === f.id || o?.yields || o?.holder) return true; if (t === 0) touchy.add(c.handle); else if (!touchy.has(c.handle)) hit = true; return !hit; }, undefined, HARD); if (hit) break; } return hit; };
  at(0); let k = 1; while (k <= N0 && !at(full * k / N0)) k++; let t = k > N0 ? full : full * Math.max(.02, (k - 1) / N0 - .01); e.tight = m.how === 'lid' && t > -1.2; if (e.tight) t = -1.2; if (Math.abs(t - (e.short ?? full)) > .01) { const [x, y] = reach(m); if (full < 0) e.joint.setLimits(t, y); else e.joint.setLimits(x, t); } e.short = t; return t;
}
/* ---------- carried ---------- */
const packed = new Set(), away = e => !!e.holder || !!e.mount;
function pack(e) {
  if (!G.host || packed.has(e) || !isReal(e)) return; const [w, h, d] = R3.sizeOf(e.state.a[0]); packed.add(e); e.freed = e.still = 0; let n = 0; q2.copy(e.q).invert(); const rel = o => { a.copy(o.p).sub(e.p).applyQuaternion(q2); q.copy(q2).multiply(o.q); };
  if (R3.REAL[e.state.a[0]]?.hold?.length) for (const o of G.ents.values()) { if (!o.body || o.mount || o.holder || o.kind === 'flap' || o === e || o.def.fixed || o.def.parts || is(o, 'mob') || is(o, 'body') || o.def.mass > 15 || o.p.distanceToSquared(e.p) > 6) continue; rel(o); if (Math.abs(a.x) < w / 2 + .06 && Math.abs(a.z) < d / 2 + .06 && a.y > -.01 && a.y < h + .25) mount(o, e, 'in:' + n++, a.toArray(), q.toArray()); }
  for (const f of e.flaps || []) { if (f.gone || f.mount) continue; const m = move(f.state); f.shut = Math.abs(where(f, e, m)) > .02 ? { t: where(f, e, m), k: 0 } : null; poseOf(m, f.shut?.t || 0, pp, pr); mount(f, e, 'lid:' + f.state.i, pp.toArray(), pr.toArray()); }
}
function unpack(e) { packed.delete(e); if (e.gone) return; for (const o of [...G.ents.values()]) if (o.mount?.to === e.id && /^(in|lid):/.test(o.mount.slot)) { unmount(o); if (o.kind === 'flap') { o.shut = null; o.side = 0; o.short = undefined; if (o.joint) { o.joint.setLimits(...reach(move(o.state))); rub(o, move(o.state)); } } } }
on('grab', (p, e) => pack(e)); on('mount', e => pack(e)); on('broke', e => { if (packed.has(e)) unpack(e); });
on('spawn', e => { if (!G.host || !isReal(e) || !e.body) return; const name = e.state.a[0], l = R3.movesOf(name); for (const i in l) if (!['off', 'spin'].includes(l[i].how)) { a.set(...l[i].mid).applyQuaternion(e.q).add(e.p); (e.flaps ||= []).push(spawn('flap', { pos: a.toArray(), rot: e.q.toArray(), state: { of: e.id, m: name, i, in: e.state.in } })); } });
on('remove', e => { if (e.flaps) for (const f of e.flaps) if (!f.gone) remove(f); });
on('tug', e => { const f = e.kind === 'flap' && !e.mount && get(e.state.of); if (f) { if (e.joint && !(e.felt > G.time)) { e.felt = G.time + .4; roomFor(e, f, move(e.state)); } f.body?.wakeUp(); e.push = 0; if (e.joint) rub(e, move(e.state)); } });
export const flapsOf = e => e.flaps || [];
// one that stands open already: somebody was here before
export const ajar = (e, k = 1) => { const f = get(e.state.of), m = move(e.state); if (!f?.body || !e.joint || e.mount) return; const lim = roomFor(e, f, m), t = Math.abs(far(m) * k) > Math.abs(lim) ? lim : far(m) * k; poseOf(m, t, a, q2); a.applyQuaternion(f.q).add(f.p); q2.premultiply(f.q); e.body.setTranslation({ x: a.x, y: a.y, z: a.z }, true); e.body.setRotation({ x: q2.x, y: q2.y, z: q2.z, w: q2.w }, true); e.p.copy(a); e.q.copy(q2); e.side = 1; if (m.how === 'lid' && t === lim && Math.abs(t) < 1.5) { e.side = 2; rub(e, m); } };
let tick = 0;
system({ name: 'cabinets', order: 86.5,
  fixed() {
    if (!G.host) return; tick++;
    for (const e of packed) { if (e.gone) { packed.delete(e); continue; } if (away(e)) { e.freed = e.still = 0; for (const f of e.flaps || []) if (f.shut && f.mount) { const s = f.shut, m = move(f.state); s.k = Math.min(1, s.k + STEP / .22); poseOf(m, s.t * (1 - s.k * s.k), pp, pr); f.mesh.position.copy(pp); f.mesh.quaternion.copy(pr); if (s.k === 1) { f.shut = null; f.mount.pos = pp.toArray(); f.mount.rot = pr.toArray(); touch(f); if (Math.abs(s.t) > .3) snd(NOISE[m.how][0] === 'latch' ? 'latch' : 'lid_shut', e.p, .5, 1.1); } } } else { const l = e.body?.linvel(), w = e.body?.angvel(); e.still = l && Math.hypot(l.x, l.y, l.z) < .12 && Math.hypot(w.x, w.y, w.z) < .3 ? e.still + 1 : 0; if (++e.freed > 3 && (e.still > 8 || e.freed > 300)) unpack(e); } }      // what is in it stays put until the box lies still
    if (tick % 90 === 0) for (const o of [...G.ents.values()]) if (inBox(o)) { const c = get(o.mount.to); if (c && !away(c) && !packed.has(c)) unmount(o); }      // a trip that was saved with the box in the hand
    for (const e of flaps) {
      if (!e.joint || !e.body || e.mount) continue; if (e.push && G.time > e.push) { e.push = 0; rub(e, move(e.state)); } if (e.body.isSleeping()) continue;
      const m = move(e.state), f = get(e.state.of); if (!f?.body) continue; if ((tick + e.id) % 20 === 0 && (e.side > 0 || f.body.isMoving())) roomFor(e, f, m); const v = Math.abs(where(e, f, m) / (e.short ?? far(m))), side = v < .06 ? 0 : v > .94 ? 2 : 1; if (side !== e.side) { const l = e.body.linvel(), sp = Math.hypot(l.x, l.y, l.z); if (e.side === 0) { const [n, vol, r] = NOISE[m.how]; snd(m.tin ? 'metal' : n, e.p, vol, r * (.9 + hash(e.id) * .2)); } else if (side === 0 && sp > .12) snd(m.how === 'slide' ? 'knock' : m.tin ? 'clank' : 'lid_shut', e.p, clamp(.3 + sp * .5), 1.1); e.side = side; if (!e.push) rub(e, m); }
    }
  },
  frame(dt) { for (const e of G.ents.values()) if (isReal(e) && e.lamp) { const p = G.places?.live.get(String(e.state.at || '').split('/')[0]); e.lamp.visible = !!p?.power && e.flaps?.some(f => f.side > 0); } } });
