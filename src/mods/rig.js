// Build on a car: hold E with a real part in your hands and it is welded on where you look. It does its job there.
//   seat (any furniture one sits on, too): one more place to sit      lamp: shines where it points, on battery      battery: a reserve that fills the main one      radiator: cools as well
//   can: a reserve that runs into tank, radiator or oil, by what is in it      exhaust: a little more power      gas bottle: Shift at the wheel opens it      wing and loose panels: the air pushes on them
//   solar panel, wind generator: charge the battery      wheel and the rest: weight and something in the way
// Welded: mounted on the car, on a part of it or on something welded, slot 'weld:<id>', state.wl = { n: which way the car is, in the thing's own axes, h: half its depth that way, flat }.
// Bolted onto an engine: slot 'tune:top' | 'tune:side' (TUNE in cardata.js). vehicles.js, carwreck.js, passengers.js and words.js ask G.rig; everything is read from r.rig, made anew after each change.
import * as T from 'three';
import { G, STEP, system, on, emit, get, is, mount, unmount, touch, act, spawn } from '../core.js';
import { drop, grab, seated } from '../player.js';
import { input } from '../input.js';
import { clamp, damp, smooth, kit, PI } from '../lib.js';
import { CARS } from '../cardata.js';
import { K } from '../carwreck.js';
import { mist } from './breaks.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), X = V(1), Y = V(0, 1), Z = V(0, 0, 1), a = V(), b = V(), d = V(), q = Q(), q2 = Q(), eu = new T.Euler(0, 0, 0, 'YXZ'), rand = Math.random, fine = n => +n.toFixed(4);
const MAX = 16, LIDS = /^(hood|trunk|door|bumper)/, FLAT = { door: X, hood: Y, trunk: Y, bumper: null, solarPanel: Y }, snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k);
const welded = e => !!e?.mount?.slot?.startsWith('weld:'), tuned = e => !!e?.mount?.slot?.startsWith('tune:'), carOf = e => { while (e?.mount) e = get(e.mount.to); return e?.def.parts && e.rt?.slots ? e : null; };
const chair = e => !!e.def.seats && !e.def.parts && !e.def.ride, can = e => !!e.state.tank && is(e, 'can') && !is(e, 'boost') && e.state.tank.cap >= 3;
const takes = e => e && !is(e, 'nograb') && !e.def.engine && !e.def.gearbox && !is(e, 'tune') && !is(e, 'springs') && !is(e, 'drawbar') && e.def.mass <= 60 && (is(e, 'part') || chair(e) || can(e) || !!e.def.jet || !!e.def.gun);

/* ---------- where it would go ---------- */
let turned = 0;                                                         // the held thing was turned with R: then it stays the way it is held, in steps of 15 degrees
const step15 = n => Math.round(n / (PI / 12)) * PI / 12;
function spot(p, e, L) {
  if (!L?.p || !L.n || !L.e || p.seat || L.d > 2.7) return null;
  if (is(e, 'tune')) { const E = L.e.def.engine, on1 = L.e.mount && carOf(L.e), t = e.def.variant; if (!E || L.d > 2.7 || L.e.mount && (!on1 || on1.mount || (on1.rt.vs || 0) > 1) || E.electric || E.steam || E.lag || t.petrol && E.diesel) return null; const s = bolt(L.e, e); for (const k of G.ents.values()) if (k.mount?.to === L.e.id && k.mount.slot === s.slot) return null; return { to: L.e, ...s, text: 'Bolt it on' }; }
  const car = carOf(L.e); if (!car || car.mount || car.state.bare || (car.rt.vs || 0) > 1 || L.mesh?.material?.transparent && L.zone !== 'paint') return null;
  if (!takes(e) || /^cap|^drain$/.test(L.zone || '')) return null; const own = L.e === car || welded(L.e) || L.e.mount.to === car.id && LIDS.test(L.e.mount.slot); if (!own || (car.rt.rig?.list.length || 0) >= MAX) return null;
  return against(car, e, L, p.eye, turned === e.id ? p : null, Math.abs(turnOf(p, car)) > PI * .75);
}
// e against the bodywork at L (p: where, n: which way it faces, e: the car or the part of it), seen from eye. free: turned by this player's hands. back: a chair looks backwards
function against(car, e, L, eye, free, back) {
  car.mesh.updateWorldMatrix(true, false); const cq = q2.copy(car.mesh.quaternion).invert(), n = V().copy(L.n).applyQuaternion(cq); if (n.dot(d.copy(eye).sub(L.p).applyQuaternion(cq)) < 0) n.negate();
  const k = is(e, 'part') ? e.def.variant?.is || e.kind : '', thin = e.def.round ? axle(e) : FLAT[k], R = Q(); let flat = 0;
  if (free) { R.copy(cq).multiply(q.copy(free.camq || q.identity()).multiply(free.grip.q)); eu.setFromQuaternion(R); R.setFromEuler(eu.set(step15(eu.x), step15(eu.y), step15(eu.z))); }
  else if (thin) { R.setFromUnitVectors(thin.dot(n) < 0 ? a.copy(thin).negate() : a.copy(thin), n); flat = 1; }
  else if (k === 'exhaust' && n.y > .6) R.setFromAxisAngle(X, PI / 2); else if (e.def.jet) R.setFromAxisAngle(X, -PI / 2); else if (e.def.gun) R.setFromAxisAngle(Y, PI); else if (chair(e) && n.y > .8) R.setFromAxisAngle(Y, back ? PI : 0);
  const B = G.hands.boxOf(e), s = B.getSize(V()).multiplyScalar(.5), c = B.getCenter(V()).applyQuaternion(R), h = Math.abs(n.dot(a.set(s.x, 0, 0).applyQuaternion(R))) + Math.abs(n.dot(a.set(0, s.y, 0).applyQuaternion(R))) + Math.abs(n.dot(a.set(0, 0, s.z).applyQuaternion(R)));
  const at = V().copy(L.p).applyMatrix4(q0.copy(car.mesh.matrixWorld).invert()).addScaledVector(n, h + (flat ? .006 : .016)).sub(c), low = n.clone().negate().applyQuaternion(R.clone().invert());
  // from the car's axes into those of whatever carries it
  let pos = at, rot = R; if (L.e !== car) { L.e.mesh.updateWorldMatrix(true, false); const M = q0.copy(L.e.mesh.matrixWorld).invert().multiply(car.mesh.matrixWorld); pos = at.applyMatrix4(M); rot = L.e.mesh.getWorldQuaternion(Q()).invert().multiply(car.mesh.quaternion).multiply(R); }
  return { to: L.e, slot: 'weld:' + e.id, pos: pos.toArray().map(fine), rot: rot.toArray().map(fine), wl: { n: low.toArray().map(fine), h: fine(h), flat }, text: 'Weld it on' };
}
// On an engine: down onto what is there, or in from the side, by the model itself. What sat on top (an air filter: child 'hat') comes off for it
const tops = new Set(), fits = {}, ray = new T.Raycaster(), hatOf = E => E.hatOn === E.mesh ? E.hat1 : (E.hatOn = E.mesh, E.hat1 = E.mesh.getObjectByName('hat') || null), hat = (E, on1) => { const h = E?.def.engine && E.mesh && hatOf(E); if (h && h.visible !== on1) h.visible = on1; };
function bolt(E, e) {
  const t = e.def.variant, top = t.at === 'top', B = E.def.engine.box, w = t.box, key = E.kind + e.kind;
  if (fits[key] === undefined) {
    E.mesh.updateWorldMatrix(true, true); const own = (E.mesh.getObjectByName(E.kind) || E.mesh).children.filter(m => m.isMesh && m.name !== 'hat' && !m.name.startsWith('glow') && !m.userData.ghost), M = q0.copy(E.mesh.matrixWorld).clone(), I = M.clone().invert(), l = [], o = V(), n = V(...(top ? [0, -1, 0] : [-1, 0, 0])).transformDirection(M);
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { o.set(...(top ? [i * w[0] * .16, 1, .02 + j * w[2] * .16] : [1, .04 + i * w[1] * .16, -.06 + j * w[2] * .16])).applyMatrix4(M); ray.set(o, n); const h = ray.intersectObjects(own, false)[0]; if (h) l.push(h.point.applyMatrix4(I).getComponent(top ? 1 : 0)); }
    l.sort((x, y) => x - y); fits[key] = l.length > 6 ? l[Math.floor(l.length * .75)] : top ? B[1] / 2 - .03 : B[0] / 2 - .05;
  }
  const f = fits[key]; return { slot: 'tune:' + t.at, pos: top ? [0, fine(f + w[1] / 2 - .015), .02] : [fine(f + w[0] / 2 - .02), .04, -.06], rot: [0, 0, 0, 1] };
}
const q0 = new T.Matrix4(), turnOf = (p, car) => { a.copy(p.dir).applyQuaternion(q.copy(car.mesh.quaternion).invert()); return Math.atan2(a.x, a.z); };      // a chair looks forwards, or backwards for somebody who stands in front of the car and looks at its tail
function axle(e) { const s = Array.isArray(e.def.shape) && e.def.shape.find(k => k.t === 'cyl'), A = V(1); if (e.def.round?.axis) A.set(...{ x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] }[e.def.round.axis]); else if (s) A.set(0, 1, 0).applyEuler(new T.Euler(...(s.rot || [0, 0, 0]))); return A; }

/* ---------- hands ---------- */
let seen = { t: -1 }, lit = 0, heldWas = null; const ghost = { key: '', g: null, mat: new T.MeshBasicMaterial({ color: '#ffe2a0', transparent: true, opacity: .3, depthWrite: false }) };
(G.handy ||= []).push((p, L, held, list) => {
  if (held?.id !== heldWas) { heldWas = held?.id; turned = 0; } if (held && !held.def.gun && input.held('KeyR')) turned = held.id;
  if (!held) { if (p.seat || !L?.e || !(welded(L.e) || tuned(L.e))) return; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1); if (L.e.def.mass <= 60 && !sitting(L.e)) { const o = L.e, t = tuned(o); list.push({ key: 'KeyE', icon: 'wrench', text: t ? 'Take it off' : 'Cut it off', hold: t ? .9 : 1.2, id: 'rigoff', e: o, run: () => act(G.pockets.bag(p), 'rig', { off: o.id }) }); if (!t) sparks(L); } return; }
  if (list.some(k => k.id === 'fit' || k.id === 'gunseat')) return; if (G.time - seen.t > .05 || seen.e !== held) seen = { t: G.time, e: held, s: spot(p, held, L) }; const s = seen.s; if (!s || s.to.gone) return;
  let tap = null; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') { const o = list[i]; if (o.tap) tap = { e: o.e, ...o.tap }; list.splice(i, 1); } show(p, held, s); const { to, text, ...k } = s;
  list.push({ key: 'KeyE', icon: 'wrench', text, hold: 1.4, tap, id: 'rig', e: held, run: () => act(G.pockets.bag(p), 'rig', { to: to.id, ...k }) }); if (s.wl) sparks(L); else if (input.held('KeyE') && G.time > lit) { lit = G.time + .4; snd('ratchet', L.p, .4); }
});
function sparks(L) { if (!input.held('KeyE') || G.time < lit) return; lit = G.time + .05; for (let i = 0; i < 3; i++) K.spark?.(L.p, (rand() - .5) * 2, 1.5, (rand() - .5) * 2); if (rand() < .3) snd('weld', L.p, .35, .9 + rand() * .4); }
function show(p, e, s) {                                                // the thing itself, see-through, where it would be
  const key = e.id + '/' + s.to.id; if (ghost.key !== key) { ghost.g?.removeFromParent(); ghost.key = key; const g = ghost.g = e.mesh.clone(true); g.traverse(o => { o.userData = { ghost: true }; if (o.isMesh) { o.material = ghost.mat; o.castShadow = o.receiveShadow = false; } }); s.to.mesh.add(g); } ghost.g.position.set(...s.pos); ghost.g.quaternion.set(...s.rot); ghost.t = G.time; const z = G.hands.boxOf(e).getSize(a); if (Math.max(z.x, z.y, z.z) > .45) { ghost.hid = e; e.mesh.visible = false; }      // a big thing in the hands would hide the place it goes to
}

/* ---------- done by the host ---------- */
const nums = (l, n) => Array.isArray(l) && l.length === n && l.every(Number.isFinite), sitting = e => { const c = carOf(e); return !!c?.state.riders?.some(o => o?.z === 'weld:' + e.id); };
function rig(p, k) {
  if (!k || typeof k !== 'object' || p.dead || p.seat) return;
  if (k.off !== undefined) { const e = get(k.off), c = carOf(e); if (!e || p.held || !(welded(e) && c || tuned(e)) || c && sitting(e) || (c || get(e.mount.to)).p.distanceTo(p.eye) > 8) return; const t = tuned(e); if (!c) { unmount(e, [0, 0, 0]); touch(e); snd('part_off', p.eye, .7, 1.1); grab(p, e); return; } loosen(e, c, [0, 0, 0]); K.limbo?.(e, c); snd(t ? 'part_off' : 'metal_dent', p.eye, .7, 1.1); emit('noise', p.eye, .25, p); grab(p, e); return; }
  const e = get(p.held), to = get(k.to), car = carOf(to); if (!e || !to || !car && !is(e, 'tune') || !nums(k.pos, 3) || !nums(k.rot, 4) || (car || to).p.distanceTo(p.eye) > 8 || k.pos.some(v => Math.abs(v) > 8)) return; const r = q.set(...k.rot).normalize().toArray().map(fine);
  if (is(e, 'tune')) { if (!to.def.engine || k.slot !== 'tune:' + e.def.variant.at || [...G.ents.values()].some(o => o.mount?.to === to.id && o.mount.slot === k.slot)) return; drop(p); mount(e, to, k.slot, k.pos, r); snd('part_on', p.eye, .8, 1.2); return; }
  if (!takes(e) || !(to === car || welded(to) || LIDS.test(to.mount.slot)) || !k.wl || !nums(k.wl.n, 3) || !Number.isFinite(k.wl.h) || of(car).list.length >= MAX) return;
  drop(p); e.state.wl = { n: k.wl.n, h: clamp(k.wl.h, 0, 2), flat: k.wl.flat ? 1 : 0 }; mount(e, to, 'weld:' + e.id, k.pos, r); car.body?.wakeUp(); snd('weld', p.eye, .9, .8); snd('metal_dent', p.eye, .5, .9); emit('noise', p.eye, .3, p); emit('rigged', car, e, p);
}
function loosen(e, c, vel) { c.mesh.position.copy(c.p); c.mesh.quaternion.copy(c.q); unmount(e, vel); delete e.state.wl; if (e.state.rocket) e.state.rocket = 0; touch(e); }
on('ready', () => { if (G.bagActs) G.bagActs.rig = rig; });

// Somebody was here before: an old car by the road that already carries a few things. r: the random numbers of that place, km: only what exists that far out
const PAST = [['seat', 0, 'roof'], ['seat', 0, 'hood'], ['jerrycan', 0, 'side'], ['lamp', 2, 'roof'], ['wheelPlain', 0, 'side'], ['wheelMudlark', 0, 'roof'], ['batteryBrick', 0, 'tail'], ['radiatorHouse', 0, 'hood'], ['exhaustStraight', 2, 'hood'], ['gasbottle', 0, 'side'], ['solarPanel', 0, 'roof'], ['windCharger', 0, 'tail'], ['wing', 0, 'tail'], ['armchair', 0, 'roof'], ['gunseat', 0, 'roof'], ['toilet', 0, 'tail'], ['bigCarbs', 0, 'engine'], ['turboKit', 0, 'engine'], ['blower', 0, 'engine']], ray1 = new T.Raycaster();
function deck(car, r, km) {
  const C = CARS[car.state.body], S = C.slots, made = [], full = new Set(), pool = PAST.filter(([k]) => G.defs[k] && !((G.defs[k].from || 0) > km)), take = 1 + (r() * 3 | 0); car.mesh.updateWorldMatrix(true, true);
  const onto = (kind, from, dir) => { const m = car.mesh, o = V(...from).applyMatrix4(m.matrixWorld); ray1.set(o, V(...dir).transformDirection(m.matrixWorld)); ray1.far = 3; const h = ray1.intersectObject(m, true).find(h => h.object.visible && !h.object.userData.ghost && h.face); if (!h || h.object.material?.transparent) return; let t = h.object; while (t && t.userData.ent === undefined) t = t.parent; const to = get(t?.userData.ent); if (!to || !(to === car || to.mount?.to === car.id && LIDS.test(to.mount.slot))) return; const e = spawn(kind, { pos: car.p.toArray() }), k = against(car, e, { e: to, p: h.point, n: h.face.normal.clone().transformDirection(h.object.matrixWorld) }, o, null, r() < .3); e.state.wl = k.wl; if (is(e, 'can')) e.state.tank.mix = r() < .4 ? { petrol: r() * 4 } : {}; if (e.def.battery) e.state.charge = r() * .4; if (e.def.jet) e.state.gas = .3 + r() * .7; e.state.rust = .3 + r() * .5; mount(e, to, k.slot, k.pos, k.rot); made.push(e); if (kind === 'gunseat' && G.items && r() < .4) { const gk = G.items.armed(r, km); G.gunseat.hang(e, spawn(gk, { pos: car.p.toArray(), state: { ammo: Math.ceil(G.defs[gk].gun.cap * r() * .6) } })); } };
  for (let i = 0; i < take && pool.length; i++) {
    const [k, two, where] = pool.splice(r() * pool.length | 0, 1)[0], x = C.W * (.12 + r() * .12), zc = (C.cabin[0] + C.cabin[1]) / 2; if (full.has(where)) continue; full.add(where); if (where === 'engine') { const E = car.rt.slots.engine, D = E?.def.engine, t = G.defs[k].variant; if (!D || D.electric || D.steam || D.lag || t.petrol && D.diesel || made.some(m => m.mount.to === E.id)) continue; const e = spawn(k, { pos: car.p.toArray() }), s = bolt(E, e); mount(e, E, s.slot, s.pos, s.rot); made.push(e); continue; }
    const down = (X, z) => onto(k, [X, C.H + 1, z], [0, -1, 0]), s = r() < .5 ? 1 : -1, z = where === 'roof' ? zc + (r() - .5) * .3 : where === 'hood' ? S.hood?.at[2] : S.trunk?.at[2] ?? C.cabin[0] - .25; if (z === undefined) continue; if (where === 'side') onto(k, [s * (C.W / 2 + 1), C.belt - .14, zc - .1], [-s, 0, 0]); else if (two) { down(x, z + .1); down(-x, z + .1); } else down(k === 'seat' ? s * x : 0, z);
  } return made;
}

/* ---------- what is on a car, read once after each change ---------- */
const cars = new Set(), stale = e => { const c = carOf(e); if (c) { c.rt.rig = null; c.rt.dirty = c.rt.undressed = true; cars.add(c); } };
on('mount', (e, to) => { stale(to); if (e.mount?.slot === 'tune:top') tops.add(e); if (!welded(e)) return; if (e.loop) e.loop = null; }); on('unmount', (e, to, slot) => { if (to) stale(to); if (slot === 'tune:top') { tops.delete(e); hat(to, true); } if (slot?.startsWith('weld:')) { e.bracket?.removeFromParent(); e.bracket = null; const m = beamOf(e); if (m) m.visible = false; } }); on('hang', (e, to) => stale(to)); on('unhang', (e, to) => stale(to)); on('spawn', e => { if (e.mount?.slot === 'tune:top') tops.add(e); if (e.mount) stale(e); else if (e.def.parts) cars.add(e); }); on('remove', e => { if (tops.delete(e) && e.mount) hat(get(e.mount.to), true); cars.delete(e); if (e.mount) stale(get(e.mount.to)); });
const NONE = { guns: [], list: [], tune: null, cool: 0, fans: 0, pipes: 0, lamps: [], bats: [], cans: [], jets: [], air: [], suns: [], winds: [], ahead: 0 };
function of(c) {
  const r = c?.rt; if (!r?.slots) return NONE; if (r.rig) return r.rig; const o = r.rig = { guns: [], list: [], tune: null, cool: 0, fans: 0, pipes: 0, lamps: [], bats: [], cans: [], jets: [], air: [], suns: [], winds: [], ahead: 0 }, eng = r.slots.engine, C = CARS[c.state.body];
  for (const e of G.ents.values()) {
    if (!e.mount) continue; if (tuned(e)) { if (eng && e.mount.to === eng.id) { const t = e.def.variant; o.tune ||= { gain: 0, heat: 1, sip: 1, on: null, lag: 0, fit: 1, snail: 0 }; const U = o.tune; U.gain += t.gain * (.6 + .4 * (e.state.hp ?? 1)); U.heat *= t.heat; U.sip *= t.sip; U.on = U.on ? [Math.min(U.on[0], t.on[0]), Math.min(U.on[1], t.on[1])] : t.on; if (t.lag) { U.lag = U.lag === 0 && U.n ? .3 : t.lag; U.snail = 1; } else if (U.lag) U.lag = .3; U.n = 1; } continue; }
    if (!welded(e)) continue; const at = V(...e.mount.pos), R = Q().set(...e.mount.rot); let up = get(e.mount.to); while (up && up !== c && up.mount) { const m = up.mount, S = C.slots[m.slot]; q.set(...m.rot); at.applyQuaternion(q).add(a.set(...m.pos)); R.premultiply(q); if (S && up.state.open) up = null; else up = get(m.to); } if (up !== c) continue;
    const B = G.hands.boxOf(e), s = B.getSize(V()), I = { e, at, R, s, mid: B.getCenter(V()).applyQuaternion(R).add(at) }, P = e.def.variant, k = P?.is || e.kind; o.list.push(I);
    if (is(e, 'radiator')) { o.cool += .5 * (P?.cool ?? 1) * (.4 + .6 * (e.state.hp ?? 1)); o.fans = Math.max(o.fans, P?.fans || 0); } else if (is(e, 'exhaust')) o.pipes++; else if (e.def.battery) o.bats.push(I); else if (can(e)) o.cans.push(I); else if (e.def.jet) o.jets.push(I); else if (e.def.gun) o.guns.push(I);
    else if (k === 'lamp') { I.dir = V(0, 0, 1).applyQuaternion(R); o.lamps.push(I); if (I.dir.z > .75) o.ahead++; } else if (k === 'solarPanel') o.suns.push(I); else if (k === 'windCharger') o.winds.push(I);
    if (k === 'wing') o.air.push({ ...I, wing: 1, n: V(0, 1, 0).applyQuaternion(R), A: .47 }); else if (FLAT[k] && !e.state.wl?.flat) o.air.push({ ...I, n: V().copy(FLAT[k]).applyQuaternion(R), A: (s.x * s.y * s.z) / Math.max(.05, Math.min(s.x, s.y, s.z)) * .8 });
  }
  return o;
}
G.rig = {
  spot, takes, deck, welded, tuned, of, bolt, act: rig,
  tune: e => of(e).tune, pipes: e => Math.min(4, of(e).pipes) * .025, cool: e => of(e).cool, fans: e => of(e).fans, ahead: e => of(e).ahead,
  boxes: e => of(e).list.map(({ e: k, R, s, mid }) => { const w = i => Math.abs(a.set(s.x, 0, 0).applyQuaternion(R).getComponent(i)) + Math.abs(a.set(0, s.y, 0).applyQuaternion(R).getComponent(i)) + Math.abs(a.set(0, 0, s.z).applyQuaternion(R).getComponent(i)); return { key: 'weld:' + k.id, size: [w(0), w(1), w(2)].map(v => Math.max(.04, v * .92)), at: mid.toArray() }; }),
  sits: e => { if (!welded(e) || !chair(e)) return null; const car = carOf(e); return car && of(car).list.some(i => i.e === e) ? { car, z: 'weld:' + e.id } : null; },
  // for passengers.js: a place as wide as one person, with a back that keeps you in
  seat(c, id) { const I = of(c).list.find(i => i.e.id === id); if (!I || !chair(I.e)) return null; const s = I.e.def.seats(I.e)[0]; a.set(...s.at).applyQuaternion(I.R).add(I.at); if (b.copy(Y).applyQuaternion(I.R).y < .5) return null; b.copy(Z).applyQuaternion(I.R); const y = a.y - .96; return { b: [a.x, a.x, a.z, a.z], y: () => y, wall: 1, turn: fine(Math.atan2(b.x, b.z)) }; },
  // in the middle of the step of one car: air and gas
  push(e, push, lin, com, dt) {
    const o = of(e); if (!o.air.length && !o.jets.length) return; const w = G.weather?.wind;
    for (const S of o.air) { d.copy(lin); if (w) { d.x -= w.x; d.z -= w.z; } b.copy(S.n).applyQuaternion(e.q); const at = V().copy(S.mid).applyQuaternion(e.q).add(e.p); if (S.wing) { const f = Math.max(0, a.copy(Z).applyQuaternion(S.R).applyQuaternion(e.q).dot(d)), v2 = Math.min(f * f, 2500); push(b.multiplyScalar(-1.5 * v2).addScaledVector(a, -.12 * v2), at); } else { const v = d.dot(b); push(b.multiplyScalar(-1.1 * S.A * v * Math.min(60, Math.abs(v))), at); } }
    for (const J of o.jets) if (J.e.state.rocket && J.e.state.gas > 0) push(b.copy(Y).applyQuaternion(J.R).applyQuaternion(e.q).multiplyScalar(-J.e.def.jet * 8 * Math.min(1, J.e.state.gas * 3 + .25)), V().copy(J.mid).applyQuaternion(e.q).add(e.p));
  },
};

/* ---------- twice a second: what flows into what ---------- */
let slow = 0; const F = () => G.fluid;
function flows(c, dt) {
  const o = of(c), s = c.state, r = c.rt; if (!o.list.length) return; const main = r.slots.battery, E = r.slots.engine?.def.engine, cap = b => b.def.battery.cap, give = (b, n) => { const was = b.state.charge; b.state.charge = clamp(was + n / cap(b)); return (b.state.charge - was) * cap(b); };
  let free = 0; const W = G.weather || {}, shade = G.sheltered?.(c.p); if (o.suns.length && !shade) for (const S of o.suns) free += .0009 * (1 - smooth(.2, .8, W.night || 0)) * (1 - .6 * (W.cloud || 0)) * (1 - .5 * (W.rain || 0)) * clamp(.25 + .75 * b.copy(Y).applyQuaternion(S.R).applyQuaternion(c.q).y);
  if (o.winds.length) { const l = c.body?.linvel() || a.set(0, 0, 0); for (const S of o.winds) { b.set((W.wind?.x || 0) - l.x, 0, (W.wind?.z || 0) - l.z); free += .0022 * clamp(b.length() / 16); } }
  const lit = s.lights && (r.power ?? 1) > .05 ? o.lamps.filter(i => !i.e.state.dead).length : 0; if (lit && main) give(main, -lit * .0003 * dt);
  if (free) { let n = free * dt; for (const B of [main, ...o.bats.map(i => i.e)]) if (B && n > 1e-7) n -= give(B, n); }
  if (main) for (const { e: B } of o.bats) { const m = main.state.charge, x = B.state.charge; if (m < .96 && x > .02 && (x > m || m < .6)) { const n = Math.min(.03 * dt, x * cap(B), (1 - m) * cap(main)); give(B, -n); give(main, n); touch(B); touch(main); } else if (m > .97 && r.charging && x < .99) give(B, .0025 * dt); }
  for (const { e: k } of o.cans) { const t = k.state.tank, n = F().total(t); if (n < .01) continue; const m = F().main(t); let to = null; if (m === 'water' || m === 'coolant') to = s.cool; else if (E && (E.fuel[m] ?? 0) >= .7) to = s.tank; else if (E?.oil === m) to = s.oil; if (!to) continue; const room = to.cap - F().total(to); if (room > (to === s.tank ? 1 : .15) && F().pour(t, to, Math.min(room, .5 * dt)) > 0) { touch(k); r.dirty = true; if (G.time - (k.touched || 0) > 6) { k.touched = G.time; touch(c); } } }
}
function rockets(c, dt) {
  const p = seated(c, 0), open = !!p && !p.dead && G.holds(p, 'ShiftLeft'); for (const { e } of of(c).jets) { const on1 = open && e.state.gas > 0 ? 1 : 0; if (on1 !== (e.state.rocket || 0)) { e.state.rocket = on1; touch(e); if (on1) { snd('valvePop', c.p, .8); c.body?.wakeUp(); } } if (!on1) continue; e.state.gas = Math.max(0, e.state.gas - dt / e.def.lasts); if (rand() < dt * 2) emit('noise', c.p, .6, null); }
}

/* ---------- what a hit does ---------- */
function off(e, c, l) { const x = c.r?.was || l || c.body.linvel(); snd('part_rip', c.p, .9, 1.1); loosen(e, c, [x.x + (rand() - .5) * 4, x.y + 1.5 + rand() * 2.5, x.z + (rand() - .5) * 4]); K.limbo?.(e, c); }
on('impact', (c, f, other, hit) => { if (!G.host || !c.rt?.cols || !of(c).list.length) return; const o = c.rt.cols.get(hit?.col?.handle); if (!o?.key?.startsWith('weld:')) return; const v = f * STEP / (c.rt.M || 1000); if (v > 1.6) { const e = get(+o.key.slice(5)); if (e && welded(e)) (c.torn ||= new Set()).add(e); } });
on('crash', (c, dv) => { if (!G.host || !(dv > 7) || !c.rt?.slots) return; for (const { e } of of(c).list) if (rand() < (dv - 6) / (e.def.mass > 20 ? 18 : 28)) (c.torn ||= new Set()).add(e); });

/* ---------- every step, every frame ---------- */
let spot1 = null; const beamOf = e => is(e, 'lamp') ? e.beam1 && e.beamOn === e.mesh ? e.beam1 : (e.beamOn = e.mesh, e.beam1 = e.mesh.getObjectByName('beam') || e.mesh.getObjectByName('glow') || null) : null;
function bracket(e) {                                                  // four stubs of angle iron and a bead of weld: what holds it to the bodywork
  const w = e.state.wl; if (!w) return; const B = G.hands.boxOf(e), s = B.getSize(V()).multiplyScalar(.5), c = B.getCenter(V()), n = V(...w.n), k = kit(), g = new T.Group(), R = Q().setFromUnitVectors(a.set(0, -1, 0), n), i = R.clone().invert(), A = V(Math.abs(a.set(s.x, 0, 0).applyQuaternion(i).x) + Math.abs(a.set(0, s.y, 0).applyQuaternion(i).x) + Math.abs(a.set(0, 0, s.z).applyQuaternion(i).x), 0, Math.abs(a.set(s.x, 0, 0).applyQuaternion(i).z) + Math.abs(a.set(0, s.y, 0).applyQuaternion(i).z) + Math.abs(a.set(0, 0, s.z).applyQuaternion(i).z));
  const l = w.flat ? .05 : .13; for (const x of [-1, 1]) for (const z of [-1, 1]) { const px = x * Math.max(.02, A.x * .72), pz = z * Math.max(.02, A.z * .72); k.box(.026, l, .005, '#6a635b', px, -l * .35, pz); k.box(.005, l, .026, '#5f5850', px - x * .012, -l * .35, pz - z * .011); k.ball(.011, '#8f8a82', px, -.012, pz, [1.5, .6, 1.5], 6); k.ball(.008, '#3a332d', px + x * .012, -.014, pz + z * .008, [1.4, .5, 1.2], 5); }
  const m = k.mesh('metal'); g.add(m); m.userData.ghost = true; g.quaternion.copy(R); g.position.copy(c).addScaledVector(n, w.h); e.mesh.add(g); e.bracket = g;
}
system({ name: 'rig', order: 60.5,
  init() { spot1 = new T.SpotLight('#ffe9c0', 0, 70, .6, .65, 1.25); G.scene.add(spot1, spot1.target); },
  fixed(dt) {
    if (!G.host) return; slow += dt; const now = slow > .5; for (const c of cars) { if (c.gone) { cars.delete(c); continue; } if (c.torn?.size) { for (const e of c.torn) if (welded(e) && carOf(e) === c) off(e, c); c.torn.clear(); } const o = of(c); if (!o.list.length) continue; if (o.jets.length) rockets(c, dt); if (now) flows(c, slow); } if (now) slow = 0;
  },
  frame(dt) {
    if (ghost.g && G.time - ghost.t > .08) { ghost.g.removeFromParent(); ghost.g = null; ghost.key = ''; } if (ghost.hid && !ghost.g) { ghost.hid.mesh.visible = true; ghost.hid = null; } ghost.mat.opacity = (ghost.hid ? .55 : .3) + .1 * Math.sin(G.time * 6);
    for (const e of tops) hat(get(e.mount?.to), false); const eye = G.me?.eye; if (!eye || !spot1) return; let best = null, bd = 3600;
    for (const c of cars) {
      if (c.gone || !c.rt?.slots) continue; const r = c.rt, far = c.p.distanceToSquared(eye); if (far > 22500) continue; const o = of(c), wet = r.slots.radiator, spins = (wet?.def.variant?.fans || o.fans) && c.state.on && c.state.temp > 88; r.fanV = damp(r.fanV || 0, spins ? 24 : 0, 1.5, dt); if (wet?.def.variant?.fans) blades(wet, r.fanV * dt);
      if (o.tune) { const n = r.slots.engine?.def.engine, k = c.state.on ? clamp((r.vRpm || 0) / (n?.max || 6000)) : 0; whine(c, 'snail', o.tune.snail ? k * (r.vGas || 0) * .3 : 0, .8 + k * 1.5, 'wind_whistle'); }
      if (!o.list.length) continue; for (const I of o.list) { const e = I.e; if (!e.bracket) bracket(e); if (o.fans && is(e, 'radiator')) blades(e, r.fanV * dt); }
      for (const I of o.lamps) { const m = beamOf(I.e), on1 = !!r.lit && !I.e.state.dead; if (m) m.visible = on1; if (on1 && I.dir.z <= .75 && far < bd) { bd = far; best = [c, I]; } }
      for (const I of o.winds) { I.e.turner ??= I.e.mesh.getObjectByName('rotor') || 0; const l = c.body?.linvel(), v = Math.hypot((G.weather?.wind?.x || 0) - (G.host && l ? l.x : 0), (G.weather?.wind?.z || 0) - (G.host && l ? l.z : 0), G.host ? 0 : r.vs || 0); I.e.turnV = damp(I.e.turnV || 0, Math.min(26, v * 1.7), 1.2, dt); if (I.e.turner) I.e.turner.rotation.z += I.e.turnV * dt; }
      for (const I of o.jets) { const e = I.e, on1 = !!e.state.rocket && e.state.gas > 0; if (on1) { b.copy(Y).applyQuaternion(I.R).applyQuaternion(c.mesh.quaternion); a.set(0, I.s.y / 2, 0).applyQuaternion(I.R).add(I.mid).applyMatrix4(c.mesh.matrixWorld); mist(a, '#e8eeec', 4, 9, .09, b, .5); for (let i = 0; i < 2; i++) K.puff?.(a, b.x * 9 + (rand() - .5) * 2, b.y * 9 + (rand() - .5), b.z * 9 + (rand() - .5) * 2, rand() < .5 ? '#ffb347' : '#ff7a2a', .16, .16, 1.4, 1, 0, true); } if (on1 && !e.loop) e.loop = G.sfx.loop('gas_jet', () => c.p); if (e.loop) { if (on1) e.loop.set({ vol: .8, pitch: 1 }); else { e.loop.stop(); e.loop = null; } } }
    }
    spot1.intensity = 0; if (best) { const [c, I] = best; c.mesh.updateWorldMatrix(true, false); spot1.position.copy(I.mid).addScaledVector(I.dir, .1).applyMatrix4(c.mesh.matrixWorld); spot1.target.position.copy(I.mid).addScaledVector(I.dir, 12).applyMatrix4(c.mesh.matrixWorld); spot1.target.position.y -= 1.2; spot1.target.updateMatrixWorld(); spot1.intensity = 170; }
  },
});
const blades = (e, n) => { e.fan2 ??= ['fan:0', 'fan:1'].map(k => e.mesh.getObjectByName(k)).filter(Boolean); for (const f of e.fan2) f.rotation.z += n; };
function whine(c, key, vol, pitch, name) { const L = (c.whines ||= {}); if (vol < .01) { if (L[key]) { L[key].stop(); delete L[key]; } return; } (L[key] ||= G.sfx.loop(name, () => c.p)).set({ vol, pitch }); }
on('remove', e => { for (const k in e.whines || {}) e.whines[k].stop(); e.loop?.stop?.(); });
// the driver of a car with bottles on it
G.handy.push((p, L, held, list) => { const c = p.seat?.i === 0 && get(p.seat.to); if (c?.rt?.slots && of(c).jets.some(j => j.e.state.gas > 0) && !list.some(k => k.key === 'ShiftLeft')) list.push({ key: 'ShiftLeft', icon: 'turn', text: 'Gas bottles', id: 'rocket', run() {} }); });
