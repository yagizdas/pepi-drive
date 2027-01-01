// Everything you can do in a moving car without steering it. Leaning costs arms, everything outside the window is real,
// and whatever needs two people can be done by one with a strap on the wheel and bad judgement.
// Local hands live in `me`; what others must see lives in car.state.{strap, belts, riders, pour, cap, hold, screen, fire, snag} and radio.state.
import * as T from 'three';
import { G, STEP, LAYER, layers, system, define, spawn, remove, get, act, on, emit, mount, unmount, mounted, touch, is, place } from '../core.js';
import { input } from '../input.js';
import { seated, sit, stand, grab, drop } from '../player.js';
import { PI, TAU, clamp, damp, lerp, smooth, hash, vnoise, MAT } from '../lib.js';
import * as A from '../art/passengers.js'; import { makeFilm, fans, blade } from '../art/screenfilm.js'; import { lens } from '../look.js';
import { shut } from '../words.js';
import { anchor } from '../art/bodies.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), UP = V(0, 1, 0), GR = 9.81, KMH = 3.6;
const a = V(), b = V(), c = V(), d = V(), q = Q(), q2 = Q(), iq = Q(), eu = new T.Euler(), caster = new T.Raycaster();
const me = { arms: 1, slip: 0, knock: 0, kick: 0, job: null, open: 0, rest: 0, spin: 0, seenHurt: 100, regrab: null, hand: V(), handOk: false, wind: 0, pose: null, snag: 0 };
const isCar = e => is(e, 'car') || is(e, 'trailer'), world = (e, v) => v.applyQuaternion(e.q).add(e.p), local = (e, v) => v.sub(e.p).applyQuaternion(iq.copy(e.q).invert());
const rideOf = p => { const e = p?.seat && get(p.seat.to); return e && isCar(e) ? e : null; }, seatOf = (p, e) => e.def.seats(e)[p.seat.i];
const ask = (car, k, o) => act(car, 'pax', { k, ...o });
const headOf = (p, e, o) => { const s = seatOf(p, e); return world(e, o.set(s.at[0] + p.lean * .62, s.at[1] + Math.abs(p.lean) * .06, s.at[2])); };
const outward = (p, s) => s.roof ? 0 : p.lean * (Math.sign(s.at[0]) || Math.sign(p.lean));

for (const [n, path] of Object.entries({
  strap: 'M7 4h10v5a5 5 0 01-10 0zM12 14v7M9 18h6', belt: 'M5 12a4 4 0 118 0 4 4 0 11-8 0M13 12h8M17 9v6', radio: 'M3 9h18v11H3zM7 9l9-6M7 14.500a2 2 0 104 0 2 2 0 10-4 0M15 13h3M15 16h3', cap: 'M6 8h12v8H6zM4 12a9 9 0 0114-7M18 2v4h-4', roof: 'M3 17l3-6h12l3 6zM12 9V2M9 5l3-3 3 3',
  string: 'M3 8c5 6 13-2 18 4M3 5v6M21 9v6', crank: 'M12 12h7v-6M12 12a4 4 0 10.100 0', reach: 'M4 21l5-9 3-7 2 1-1 5 6-3 1 2-5 4 5 1v2l-7 1-4 4', wire: 'M4 21L15 7c2-4 6-3 5 0s-4 1-3-1', stamp: 'M8 3h6v11l4 3v3H8zM3 21l2-2M4 15l2 1',
})) G.hud.addIcon ? G.hud.addIcon(n, path) : on('ready', () => G.hud.addIcon?.(n, path));

/* ---------- each car: how it moves, felt from inside ---------- */
const cars = new Map();
const rt = e => { let r = cars.get(e.id); if (!r) cars.set(e.id, r = { v: V(), v0: null, lv: V(), acc: V(), raw: V(), up: V(0, 1, 0), kmh: 0, bump: 0, air: 0, fit: null, vis: null, roll: 0, peak: 0, wet: 0, tick: 0 }); return r; };
function feel(e, dt) {
  const r = rt(e), was = r.t0; if (G.host && e.body) { const l = e.body.linvel(); r.v.set(l.x, l.y, l.z); } else r.v.copy(e.p).sub(e.p0).divideScalar(dt); r.t0 = G.time;
  iq.copy(e.q).invert(); r.up.set(0, 1, 0).applyQuaternion(iq); r.lv.copy(r.v).applyQuaternion(iq); r.kmh = r.v.length() * KMH; r.roll = Math.atan2(r.up.x, r.up.y);
  if (r.v0 && G.time - was < .1) { a.copy(r.v).sub(r.v0).divideScalar(dt).applyQuaternion(iq); if (a.lengthSq() > 9e4) a.setLength(300); r.raw.copy(a); r.acc.lerp(a, 1 - Math.exp(-14 * dt)); r.bump = Math.max(r.bump * Math.exp(-9 * dt), Math.abs(a.y) / GR > .25 ? Math.min(4, Math.abs(r.acc.y) / GR) : 0); } (r.v0 ||= V()).copy(r.v); return r;
}
on('remove', e => { cars.delete(e.id); }); on('rebase', (dx, dz, k) => { if (k?.me) return; for (const f of flying) { f.at.x -= dx; f.at.z -= dz; } me.hand.x -= dx; me.hand.z -= dz; marks?.children.forEach(m => { m.position.x -= dx; m.position.z -= dz; }); });

/* ---------- where things are in a car nobody told us about: feel for the dash, the glass, the roof ---------- */
const fits = new Map(), baseSeats = e => (e.def.seats0 || e.def.seats)(e);
function probe(e) {
  const list = []; e.mesh.updateWorldMatrix(true, true); e.mesh.traverse(o => { if (!o.isMesh || !o.visible || o.userData.ghost || !o.geometry.attributes.position) return; for (let p = o; p && p !== e.mesh; p = p.parent) if (p.userData.pax || (p.userData.ent !== undefined && !is(get(p.userData.ent), 'part'))) return; list.push(o); });
  const w = Q(); e.mesh.getWorldQuaternion(w);
  return { list, cast(x, y, z, dx, dy, dz, far = 3, test) { a.set(x, y, z); e.mesh.localToWorld(a); b.set(dx, dy, dz).normalize().applyQuaternion(w); caster.set(a, b); caster.near = 0; caster.far = far; caster.camera = G.camera; for (const h of caster.intersectObjects(list, false)) if (!test || test(h)) return { p: e.mesh.worldToLocal(h.point.clone()), n: h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld).applyQuaternion(iq.copy(w).invert()) : V(0, 1, 0), o: h.object, d: h.distance }; return null; } };
}
const seeThrough = o => [].concat(o.material).some(m => m.transparent);
function find(e, test) { let hit = null; e.mesh.traverse(o => { if (!hit && !o.userData.pax && test(o)) hit = o; }); return hit; }
const inCar = (e, o) => { e.mesh.updateWorldMatrix(true, true); return e.mesh.worldToLocal(o.getWorldPosition(V())); };
export function fit(e) {
  const r = rt(e); if (r.fit) return r.fit; const key = e.kind + ':' + (e.state.body ?? ''); if (fits.has(key)) return r.fit = fits.get(key);
  const S = baseSeats(e), s = S[0].at, P = probe(e), D = G.cars?.[e.state.body] || {}, solid = h => !seeThrough(h.object); let W = D.W / 2, l0 = -D.L / 2, l1 = D.L / 2;
  if (!D.W) { const box = new T.Box3(), inv = e.mesh.matrixWorld.clone().invert(); for (const o of P.list) { o.geometry.boundingBox || o.geometry.computeBoundingBox(); box.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv)); } W = Math.min(1.4, Math.max(box.max.x, -box.min.x)); l0 = box.min.z; l1 = box.max.z; }
  const f = { s, w: W, l0, l1, solo: S.length < 2, sill: D.belt ?? s[1] - .3, H: D.H }, so = find(e, o => o.name === 'steer' || o.userData.zone === 'steer'); f.steer = D.helm ? V(...D.helm.at) : so ? inCar(e, so) : V(s[0], s[1] - .28, s[2] + .5);
  const face = x => { let best = null; for (let y = f.steer.y + .06; y > f.steer.y - .34; y -= .05) { const h = P.cast(x, y, s[2] + .1, 0, 0, 1, 1.4, solid); if (h && h.n.z < -.3 && h.d > .15 && (!best || h.p.z < best.p.z - .06)) best = h; } return best?.p; };
  const nb = S.slice(1).find(x => Math.abs(x.at[2] - s[2]) < 1.2), px = nb ? nb.at[0] : s[0] ? -s[0] : -.4, cx = Math.abs(s[0]) < .2 ? -.32 : Math.sign(px) * .235, felt = face(cx) || face(px * .6), dash = felt || V(cx, f.steer.y - .1, f.steer.z + .16); f.px = px; f.pz = nb ? nb.at[2] : s[2]; const slot = anchor(e.state.body, 'radio') || D.radio; f.radio = slot ? V(...slot) : stood(P, s, dash.clone().setX(cx)); f.dash = dash;
  f.fix = V(lerp(cx, px, .8), dash.y - .2, dash.z - .072); f.side = Math.sign(px) || -1; f.wedge = V(f.side * f.w, f.sill + .03, Math.min(f.pz + .62, D.cabin ? D.cabin[1] - .02 : 9));
  for (const [z, y] of D.cabin ? [[D.cabin[1] + .07, -.05], [D.cabin[1] + .07, -.12], [f.wedge.z, -.05], [f.wedge.z, -.14]] : []) { const h = P.cast(f.side * (f.w + .5), f.sill + y, z, -f.side, 0, 0, .9, solid); if (h && Math.abs(h.p.x) > .25) { f.wedge = h.p.setX(h.p.x - f.side * .012); break; } }      // the aerial is stuck into the metal ahead of the door, wherever that is on this body
  if (D.trailer) { f.filler = V(0, -40, 0); f.fn = V(1); f.native = true; } else if (D.fillers) { f.filler = V(...D.fillers.fuel.at); f.fn = V(...D.fillers.fuel.n).normalize(); f.native = true; } else { const z = Math.max(l0 + .35, Math.min(...S.map(x => x.at[2])) - .55), h = P.cast(f.side * 3, f.sill - .12, z, -f.side, 0, 0, 3); f.filler = h ? h.p : V(f.side * f.w, f.sill - .12, z); f.fn = V(f.side); } f.fside = Math.sign(f.filler.x) || f.side;
  if (felt || !D.W || (r.felt = (r.felt || 0) + 1) > 6) { if (felt || !D.W) fits.set(key, f); r.fit = f; } return f;      // a car that is not whole yet, or lies on its roof, must not decide for all others of its kind
}
// The radio stands on top of the dashboard, its face flush with the front edge: feel for the highest spot under it, then come back from the windscreen until the handle is clear
function stood(P, s, d) {
  const solid = h => !seeThrough(h.object) && !/^(steer|gear)$/.test(h.object.userData.zone || ''), top = z0 => { let y = -9, n = 0; for (const x of [-.12, 0, .12]) for (const z of [.01, .05, .09]) { const h = P.cast(d.x + x, s[1] + .02, z0 + z, 0, -1, 0, .8, solid); if (h && h.p.y > d.y - .08 && h.p.y < d.y + .26) { y = Math.max(y, h.p.y); n++; } } return n > 2 ? y : null; };
  let z = d.z, y = top(z); if (y === null) return V(d.x, d.y, d.z - .012); for (let i = 0; i < 4; i++) { let gap = 9; for (const x of [-.13, 0, .13]) for (const [h, b] of [[.1, .105], [.145, .06]]) { const w = P.cast(d.x + x, y + h, z - .14, 0, 0, 1, .4); if (w) gap = Math.min(gap, w.d - .14 - b - .012); } if (gap >= 0 || z < d.z - .06) break; z = Math.max(d.z - .07, z + gap); y = top(z) ?? y; }
  return V(d.x, y + .051, z);
}
function fitGlass(e, f) {                                               // the part that needs a couple of dozen feelers waits until somebody is inside
  if (f.roof !== undefined) return; const P = probe(e), s = f.s;
  f.roof = []; for (let i = 0; i < 5; i++) for (let j = 0; j < 9; j++) { const x = lerp(-f.w * .8, f.w * .8, i / 4), z = lerp(f.l0 + .1, f.l1 - .1, j / 8), h = P.cast(x, s[1] + 2.5, z, 0, -1, 0, 4); if (h && h.p.y > s[1] + .06 && h.p.y < s[1] + 1.2 && h.n.y > .6) f.roof.push(h.p); } if (f.roof.length < 5) f.roof = null; else { const X = f.roof.map(p => p.x), Z = f.roof.map(p => p.z); f.rb = [Math.min(...X), Math.max(...X), Math.min(...Z), Math.max(...Z)]; }
  f.top = []; for (let i = 0; i < 9; i++) for (let j = 0; j < 5; j++) { const x = lerp(-f.w + .22, f.w - .22, i / 8), z = f.dash.z + .02 + j * .06, h = P.cast(x, s[1] - .02, z, 0, -1, 0, .5, h => !seeThrough(h.object) && h.object.userData.zone !== 'steer'); if (h && h.n.y > .75 && h.p.y > f.dash.y) f.top.push(h.p); } if (f.top.length > 6) { const ys = f.top.map(p => p.y).sort((m, n) => m - n), y = ys[ys.length >> 1], flat = f.top.filter(p => Math.abs(p.y - y) < .025), X = flat.map(p => p.x), Z = flat.map(p => p.z); f.tb = [Math.min(...X), Math.max(...X), Math.min(...Z), Math.max(...Z), y]; if (f.radio.y > y && f.radio.x > f.tb[0] - .15 && f.radio.x < f.tb[1] + .15) { const l = f.radio.x - .15, r2 = f.radio.x + .15; if (l - f.tb[0] > f.tb[1] - r2) f.tb[1] = l; else f.tb[0] = r2; } /* the toys slide beside the radio */ if (f.tb[1] - f.tb[0] < .2 || f.tb[3] - f.tb[2] < .05) f.tb = null; } else f.tb = null;
}
const roofY = (f, x, z) => { let y = 0, w = 0; for (const p of f.roof) { const k = 1 / (.02 + (p.x - x) ** 2 + (p.z - z) ** 2); y += p.y * k; w += k; } return y / w; };

/* ---------- where else one can sit: on the roof, the bonnet, the shut boot lid, in the open boot, on the load bed ----------
   zone(car, k) => { b: [x0, x1, z0, z1], y(x, z), wall: it has sides that keep you in, top: how high the eyes may be } or null when that place is not there now */
const PERCH = { roof: 'Sit on the roof', hood: 'Sit on the bonnet', lid: 'Sit on the boot', trunk: 'Sit in the boot', bed: 'Sit in the back' }, RIDERS = 6, SITS = .96, LIES = .3;
function feelTop(e, x0, x1, z0, z1, y) {
  const P = probe(e), l = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const h = P.cast(lerp(x0, x1, i / 3), y + .5, lerp(z0, z1, j / 3), 0, -1, 0, .8); if (h && h.n.y > .6) l.push(h.p); } if (l.length < 6) return null;
  const X = l.map(p => p.x), Z = l.map(p => p.z), o = { roof: l }; return { b: [Math.min(...X), Math.max(...X), Math.min(...Z), Math.max(...Z)], y: (x, z) => roofY(o, x, z) };
}
function findZone(e, k) {
  if (k.startsWith('weld:')) return G.rig?.seat(e, +k.slice(5)) || null; const D = G.cars?.[e.state.body], S = D?.slots, on1 = e.rt?.slots; if (k === 'roof') { const f = fit(e); fitGlass(e, f); return f.roof ? { b: f.rb, y: (x, z) => roofY(f, x, z) } : null; } if (!S || !on1) return null;
  if (k === 'hood' || k === 'lid') { const s = k === 'lid' ? 'trunk' : k, q = S[s]; if (!q || q.size[1] > .2 || k === 'lid' && D.bed || !on1[s] || !shut(e, s)) return null; const [w, , d] = q.size, [x, y, z] = q.at; return feelTop(e, x - w / 2 + .14, x + w / 2 - .14, z - d / 2 + .08, z + d / 2 - .08, y); }
  const R = G.boot?.room(e.state.body).load; if (!R || !D.bed === (k === 'bed') || !R.open && !R.lid) return null; const m = Math.min(.24, (R.x1 - R.x0) / 4), n = Math.min(.24, (R.z1 - R.z0) / 4); return { b: [R.x0 + m, R.x1 - m, R.z0 + n, R.z1 - n], y: () => R.y0, wall: 1, top: !R.open && shut(e, R.lid) ? R.y1 - .1 : 9, closed: !R.open && shut(e, R.lid) };
}
const zone = (e, k = 'roof') => { const r = rt(e), Z = r.zones ||= {}, o = Z[k]; if (o && Math.abs(G.time - o.t) < .6) return o.v; const v = findZone(e, k); Z[k] = { t: G.time, v }; return v; }, highOn = (Z, x, z, lie) => Math.min(Z.y(x, z) + (lie ? LIES : SITS), Z.top || 9);
// what F offers somebody who stands next to a car (or on it) and looks at one of these places
G.perchAt = (p, L) => {
  if (p.seat || !L?.e || !L.p) return null; const own = G.rig?.sits(L.e); if (own) return (own.car.state.riders || []).some(o => o?.z === own.z) ? null : { key: 'KeyF', icon: 'seat', text: 'Sit down', e: own.car, id: 'pax', arg: { k: 'weldseat', z: own.z } }; const e = isCar(L.e) ? L.e : get(L.e.mount?.to ?? L.e.state.hang?.to); if (!e || !isCar(e) || e.mount) return null; const D = G.cars?.[e.state.body]; if (!D || (e.state.riders || []).filter(Boolean).length >= RIDERS) return null;
  const l = local(e, a.copy(L.p)), x = l.x, y = l.y, z = l.z, ny = L.n?.y || 0, kind = L.e.kind, R = G.boot?.room(e.state.body).load; let k = null;
  if (kind === 'hood' && L.e.mount) k = 'hood'; else if (kind === 'trunk' && L.e.mount) k = D.bed ? 'bed' : 'lid'; else if (R && x > R.x0 - .16 && x < R.x1 + .16 && z > R.z0 - .16 && z < R.z1 + .16 && y > R.y0 - .12 && y < (R.open ? R.y0 + .62 : R.y1)) k = D.bed ? 'bed' : 'trunk';
  if (!k && !/^(door|seat)/.test(kind) && z > D.cabin[0] - .1 && z < D.cabin[1] + .1 && (y > D.H - .12 || y > D.H - .4 && ny > .6)) k = 'roof'; const Z = k && zone(e, k); return Z && !Z.closed ? { key: 'KeyF', icon: 'seat', text: PERCH[k], e, id: 'pax', arg: { k: 'perch', z: k, at: [+x.toFixed(2), +z.toFixed(2)] } } : null;
};
G.perched = (e, slot) => !!e.state.riders?.some(o => o && (slot === 'hood' ? o.z === 'hood' : slot === 'trunk' && o.z === 'lid'));      // somebody sits on this lid

/* ---------- furniture: every car gets a tin radio and a bent wire in the door ---------- */
define('tinRadio', { model: A.radio, shape: [{ t: 'box', w: .19, h: .064, d: .11, at: [0, 0, -.055] }], mass: 2.4, tags: ['radio'], hold: .8, state: { on: 1, dial: 22, vol: .45 }, act(e, id, p, o) { if (id === 'tune') { e.state.dial = clamp(o.d, 0, 100); touch(e); } if (id === 'vol') { e.state.vol = clamp(o.v); touch(e); } if (id === 'power') { e.state.on = e.state.on ? 0 : 1; touch(e); } } });
define('bentWire', { model: A.wire, shape: [{ t: 'cap', h: .7, r: .02, at: [0, .01, .42], rot: [PI / 2, 0, 0] }], mass: .5, tags: ['tool', 'aerial'], hold: .55, pose: [-.35, PI, 0], reach: .9 });
define('handParcel', { model: e => A.parcel(e.id), shape: [{ t: 'box', w: .32, h: .24, d: .26, friction: .9 }], mass: 8, tags: ['cargo', 'junk'], hold: .85, state: { from: 'arm' } });
const flipY = [0, 1, 0, 0], whip = e => !!G.cars?.[e.state.body]?.whip;      // whip: the rare ones have an aerial of their own that suits them (cardata.js), nobody sticks a wire into those
function furnish(e) {
  if (e.gone) return; if (e.state.pax) { const w = mounted(e, 'radio'), a = anchor(e.state.body, 'radio'); if (w?.mount?.pos && a && Math.hypot(w.mount.pos[0] - a[0], w.mount.pos[1] - a[1], w.mount.pos[2] - a[2]) > .004) { unmount(w); mount(w, e, 'radio', a.slice(), flipY); } return; }      // a game saved when it still stood on the dashboard
  const f = fit(e); e.state.pax = 1; if (mounted(e, 'radio')) return touch(e);
  mount(spawn('tinRadio', { state: { dial: 5 + hash(e.id, 3) * 90, on: 0 } }), e, 'radio', f.radio.toArray(), flipY); if (!whip(e)) wedge(e, spawn('bentWire')); touch(e);
}
function wedge(e, w) { const f = fit(e); q.setFromUnitVectors(V(0, 0, 1), V(f.side * .8, .36, .34).normalize()); mount(w, e, 'wire', f.wedge.toArray(), q.toArray()); }
const wireTip = (e, f, o) => world(e, o.set(f.wedge.x + f.side * .62, f.wedge.y + .3, f.wedge.z + .26));

/* ---------- cars learn a few new words: extra seats on the roof, and one act for everything a passenger asks ---------- */
const HOST = {};
on('spawn', e => {
  if (isCar(e) && G.host && e.state.pax) { const S = e.state; for (const k in S.hold || {}) if (S.faults?.[k]) S.faults[k] = S.hold[k].f0; for (const k of ['riders', 'belts', 'pour', 'hold', 'snag', 'strap']) delete S[k]; }
  const D = e.def; if (!isCar(e) || D.seats0 || !D.seats) return; const seats = D.seats, act0 = D.act; D.seats0 = seats;
  D.seats = x => { const r = x.state.riders; if (!r?.some(Boolean)) return seats(x); return [...seats(x), ...r.map(o => o ? { at: o.at, roof: true, z: o.z || 'roof', lie: o.lie, turn: o.turn, id: o.id, out: [Math.sign(o.at[0] || 1) * ((x && rt(x).fit?.w) || 1) * 1.5, o.at[1] - .2, o.at[2]] } : { at: [0, -99, 0], roof: true })]; };
  D.act = (x, id, p, o) => id === 'pax' ? HOST[o?.k]?.(x, p, o) : act0?.(x, id, p, o);
});
const move = (p, e, i) => { const h = get(p.held); p.held = null; const ok = sit(p, e, i); if (h) { p.held = h.id; h.holder = p.id; } return ok; };
on('stand', (p, e, i) => { const r = e.state?.riders; if (r) { const k = r.findIndex(o => o?.id === p.id); if (k >= 0 && i >= baseSeats(e).length) { r[k] = null; touch(e); } } if (e.state?.belts?.[p.id]) { delete e.state.belts[p.id]; touch(e); } for (const k in e.state?.belts || {}) if (e.state.belts[k] === p.id) { delete e.state.belts[k]; touch(e); } });
HOST.seat = (e, p, o) => { if (p.seat?.to === e.id && !seated(e, o.i) && baseSeats(e)[o.i]) move(p, e, o.i); };

/* ---------- 1. the wheel strap: steering and brick stay where they are, the driver does not ---------- */
HOST.strap = (e, p) => { const r = rt(e), s = e.state; if (s.strap) { s.strap = null; G.sfx.play('latch', e.p, .6); } else { s.strap = { steer: 0, v: r.lv.z > 1.2 ? +r.lv.z.toFixed(2) : 0, t: G.time }; G.sfx.play('strap', e.p, .9); } touch(e); };
HOST.unstrap = e => { if (e.state.strap) { e.state.strap = null; G.sfx.play('latch', e.p, .6); touch(e); } };
const brickGas = (e, s) => s.v ? clamp((s.v - rt(e).lv.z) * .35 + .18, 0, .8) : 0, still = { player: null, steer: 0, gas: 0, brake: 0, hand: 0, boost: 0, lean: 0, holds: () => false };
on('ready', () => { const who = G.driver; G.driver = e => { const d = who?.(e), s = e.state.strap; if (d) { if (d.player === G.me && me.job && input.owner === 'pax') { d.steer = -.55 * input.axis('KeyA', 'KeyD'); d.gas = +input.held('KeyW'); d.brake = +input.held('KeyS'); } if (s && !d.steer && !d.gas && !d.brake && !d.hand) { d.steer = s.steer; d.gas = brickGas(e, s); } return d; } if (!s) return null; still.steer = s.steer; still.gas = brickGas(e, s); return still; }; });
function strapped(e) { const s = e.state.strap; if (s?.v && rt(e).raw.length() * STEP > 4) { s.v = 0; s.fell = 1; touch(e); G.sfx.play('stone', e.p, .9); emit('noise', e.p, .3, e); } }

/* ---------- 2. outside the window: posts, ground, sideways, goodbye ---------- */
const solid = col => { const t = col.shapeType(), S = G.R.ShapeType; return t !== S.HeightField && t !== S.TriMesh && t !== S.HalfSpace; }, ball = r => (ball[r] ||= new G.R.Ball(r)), stiff = { x: 0, y: 0, z: 0, w: 1 };
const snag = (e, p, how) => { e.state.snag = { id: p.id, how, n: (e.state.snag?.n || 0) + 1 }; touch(e); if (p === G.me) snagged(e); };   // tells the owner of those hands that something just happened to them
const snagged = e => { const s = e.state.snag; if (!s || s.n === me.snag) return; me.snag = s.n; if (s.id !== G.me?.id) return; if (s.how === 'slap') { me.knock = 1.5; me.kick = 1; } if (s.how === 'stuck') me.stuck = .4; if (s.how === 'out') { me.spin = 1; me.kick = .6; } };
const belted = (e, p) => { const h = e.state.belts?.[p.id]; return h !== undefined && !!seated(e) && [...G.players.values()].some(o => o.id === h && o.seat?.to === e.id); };
function eject(e, p, side, up = 1.6) {
  const r = rt(e), v = r.v.clone(), h = V(); headOf(p, e, h); const k = r.v.length(); if (G.phys.intersectionWithShape(h, stiff, ball(.2), undefined, layers(0xffff, LAYER.GROUND), undefined, e.body || undefined, solid)) h.y += .6; stand(p);
  a.set(side, 0, 0).applyQuaternion(e.q); a.y = Math.max(a.y, 0); p.pos.copy(h).addScaledVector(a, .55); p.pos.y = Math.max(p.pos.y, G.height(p.pos.x + G.origin.x, p.pos.z + G.origin.z) + .9); p.vel.copy(v).addScaledVector(a, 3); p.vel.y += up; p.grounded = false;
  if (k > 4) emit('hurt', p, Math.min(60, (k - 4) * 2.3), 'thrown'); G.sfx.play('thud', h, 1); emit('noise', h, .5, p); snag(e, p, 'out'); emit('thrownOut', p, e);
}
function outside(e, r, p, s, dt) {
  const o = outward(p, s), side = Math.sign(p.lean) || 1; p.pax ||= { hit: 0, scrape: 0, slide: 0 }; const x = p.pax; x.hit = Math.max(0, x.hit - dt); const held = belted(e, p);
  if (s.roof) {
    const k = e.state.riders.find(q => q?.id === p.id); if (!k) return; const Z = zone(e, k.z); if (!Z) { stand(p); return; } if (e.state.buckled?.[p.id]) return; const hold = (k.grip ? 1.1 : .72) * (k.lie ? 1.4 : 1) * (Z.wall ? 4 : 1) * (held ? 2 : 1) * 13.5, pull = Math.hypot(r.acc.x + r.up.x * GR, r.acc.z + r.up.z * GR); x.slide = pull > hold ? x.slide + dt * (pull / hold) : Math.max(0, x.slide - dt);
    if (x.slide > .16 || r.up.y < .2 || (r.acc.y < -11 && !k.grip && !Z.wall)) { eject(e, p, Math.abs(r.acc.x) > 2 ? -Math.sign(r.acc.x) : Math.sign(s.at[0]) || 1); return; }
    if (Z.wall) return;
  } else if (o < .3) { x.scrape = 0; return; }
  headOf(p, e, c); const gy = G.height(c.x + G.origin.x, c.z + G.origin.z);
  if (r.kmh > 6 && !x.hit) {
    d.copy(r.v).multiplyScalar(dt * .5).add(c); d.y -= .12; const col = G.phys.intersectionWithShape(d, stiff, ball(.24), undefined, layers(0xffff, LAYER.GROUND), undefined, e.body || undefined, solid);
    if (col) { x.hit = 1.5; const v = r.v.length(); G.sfx.play('smack', c, 1); emit('hurt', p, clamp(20 * v / 14, 4, 45), 'post'); emit('noise', c, .4, p); if (get(p.held)) { const h = drop(p); h?.body?.setLinvel({ x: r.v.x * .3, y: 2, z: r.v.z * .3 }, true); } if (s.roof) eject(e, p, 0, 1); else snag(e, p, 'slap'); return; }
  }
  if (!s.roof && r.up.x * side < -.64 && c.y - gy < .42 && r.kmh > 3) { x.scrape += dt; if (x.scrape > .25) { x.scrape -= .25; emit('hurt', p, 2.5, 'scrape'); G.sfx.play('scrape', c, .7); spark(e, c); } }
  if (!s.roof && o > .8 && !held && (r.up.y < .34 || Math.abs(r.acc.x) > 1.4 * GR)) eject(e, p, side);
}
HOST.belt = (e, p, o) => { const t = G.players.get(o.id); if (!t || t.seat?.to !== e.id) return; e.state.belts = { ...e.state.belts, [o.id]: p.id }; G.sfx.play('cloth', e.p, .6); touch(e); };
HOST.unbelt = (e, p) => { for (const k in e.state.belts || {}) if (e.state.belts[k] === p.id) delete e.state.belts[k]; touch(e); };

/* ---------- 3. life on the roof: the rider is a seat that crawls ---------- */
const board = (e, p, z, x, w) => { const Z = zone(e, z); if (!Z) return false; let R = e.state.riders; if (!R || R.length < RIDERS) R = e.state.riders = Array.from({ length: RIDERS }, (_, i) => R?.[i] || null); const k = R.findIndex(o => !o); if (k < 0) return false; x = clamp(x, Z.b[0], Z.b[1]); w = clamp(w, Z.b[2], Z.b[3]); let n = 0; while (n++ < 8 && R.some(o => o && (o.z || 'roof') === z && Math.hypot(o.at[0] - x, o.at[2] - w) < .42)) { x = lerp(Z.b[0], Z.b[1], (n * .382) % 1); w = lerp(Z.b[2], Z.b[3], (n * .618) % 1); }
  R[k] = { id: p.id, at: [x, highOn(Z, x, w), w], grip: z === 'roof' ? 1 : 0, lie: 0, z }; if (!move(p, e, baseSeats(e).length + k)) { R[k] = null; return false; } touch(e); G.sfx.play('metal', e.p, .7); return true; };
// a place outside for somebody who finds no seat (respawn.js). Bonnet last: the driver wants to see something
G.aboard = (e, p) => isCar(e) && ['bed', 'trunk', 'roof', 'lid', 'hood'].some(z => { const Z = zone(e, z); return Z && !Z.closed && board(e, p, z, (Z.b[0] + Z.b[1]) / 2, (Z.b[2] + Z.b[3]) / 2); });
HOST.climb = (e, p) => { const s = p.seat?.to === e.id && seatOf(p, e); if (!s || s.roof) return; const yaw = p.yaw; if (board(e, p, 'roof', s.at[0], s.at[2] - .2)) p.yaw = yaw * .3; };
HOST.perch = (e, p, o) => { if (p.seat || p.dead || p.limp || p.load || !Object.hasOwn(PERCH, o.z) || !Array.isArray(o.at) || !o.at.every(Number.isFinite) || o.at.length !== 2 || p.eye.distanceTo(world(e, a.set(o.at[0], zone(e, o.z)?.y(...o.at) ?? 0, o.at[1]))) > 4.5 || zone(e, o.z)?.closed) return; board(e, p, o.z, o.at[0], o.at[1]); };
HOST.weldseat = (e, p, o) => { if (p.seat || p.dead || p.limp || p.load || typeof o.z !== 'string' || !o.z.startsWith('weld:') || (e.state.riders || []).some(q => q?.z === o.z)) return; delete rt(e).zones?.[o.z]; const Z = zone(e, o.z); if (!Z || p.eye.distanceTo(world(e, a.set(Z.b[0], Z.y(), Z.b[2]))) > 4.5) return; if (board(e, p, o.z, Z.b[0], Z.b[2])) { const k = e.state.riders.find(q => q?.id === p.id); k.turn = Z.turn; k.grip = 1; if (p === G.me) p.yaw = Z.turn; touch(e); } };      // a seat somebody welded on the outside
HOST.crawl = (e, p, o) => { const k = e.state.riders?.find(q => q?.id === p.id); if (!k) return; k.at = o.at; k.grip = o.grip; k.lie = o.lie; touch(e); };
HOST.getin = (e, p) => { const s = seatOf(p, e), B = baseSeats(e); let bi = -1, bd = 9; if (!s?.roof) return; B.forEach((q, i) => { if (seated(e, i)) return; const n = Math.hypot(q.at[0] - s.at[0], q.at[2] - s.at[2]); if (n < bd) { bd = n; bi = i; } }); if (bi >= 0) { move(p, e, bi); G.sfx.play('metal', e.p, .5); } };
HOST.stamp = (e, p) => { G.sfx.play('knock', headOf(p, e, V()), 1, .9 + Math.random() * .2); emit('noise', e.p, .35, p); };

/* ---------- 4. window swing ---------- */
const swings = new Map(), REACH = 1.3, CUT = .28;
const dmgOf = w => w?.def.dmg ?? w?.def.melee?.dmg ?? w?.def.melee?.damage ?? (w ? 6 + w.def.mass * 5 : 4);
HOST.swing = (e, p, o) => { const w = get(p.held); if (!w || swings.has(p.id)) return; swings.set(p.id, { t: 0, dir: Math.sign(o.dir) || 1, tilt: clamp(o.tilt || 0, -.8, .8), arc: o.arc || 1, w, seen: new Set(), stop: false }); G.sfx.play('swing', headOf(p, e, V()), .7, clamp(1.4 - w.def.mass * .12, .6, 1.4)); };
HOST.yank = (e, p) => { if (e.state.snag?.id === p.id && p.seat) { const s = seatOf(p, e); if (belted(e, p)) emit('hurt', p, 8, 'yank'); else eject(e, p, Math.sign(p.lean) || Math.sign(s.at[0]) || 1, 1); } };
function swingAim(p, s, o) { const k = smooth(0, 1, clamp(s.t / CUT)), th = lerp(-.96, .96, k) * s.dir * s.arc; q.setFromAxisAngle(UP, th); q2.setFromAxisAngle(a.set(0, 0, 1), s.tilt); return o.set(0, 0, -1).applyQuaternion(q).applyQuaternion(q2).applyQuaternion(p.camq); }
function tone(col) { const h = col.halfExtents?.(), s = h ? Math.max(h.x, h.y, h.z) * 2 : (col.radius?.() || .1) * 4 + (col.halfHeight?.() || .5); return clamp(1.75 - s * .38, .45, 1.7); }
function jolt(e, at, J) { const r = rt(e), M = e.body?.mass?.() || 0; if (!M || !G.host || r.kmh < 2) return; a.copy(r.v).normalize().multiplyScalar(-J * M / 1100 * clamp(r.kmh / 40, .1, 1.3)); e.body.applyImpulseAtPoint({ x: a.x, y: 0, z: a.z }, at, true); }
function cut(e, p, s) {                                                // the weapon sweeps the air beside the car; everything it meets is hit once
  headOf(p, e, c); c.y -= .12; const r = rt(e), reach = REACH + (s.w.def.reach ?? .3), hitting = col => { const b = col.parent(), o = b?.userData; return b !== e.body && b !== s.w.body && !b?.player && !s.seen.has(col.handle) && (solid(col)) && !(o && o.holder); };
  for (let i = 0; i < 3 && !s.stop; i++) {
    s.t += STEP / 3; swingAim(p, s, d); const h = G.phys.castRayAndGetNormal(new G.R.Ray(c, d), reach, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB), undefined, undefined, hitting); let o = h?.collider.parent()?.userData || null, at = h && V().copy(c).addScaledVector(d, h.timeOfImpact);
    if (!h) for (const m of G.ents.values()) if (m.mount && m.mount.to === e.id && (is(m, 'mob') || is(m, 'zombie')) && !s.seen.has(m.id)) { m.mesh.getWorldPosition(b); b.sub(c); const l = b.length(); if (l < reach + .4 && b.dot(d) > l * .86) { o = m; at = b.clone().add(c); s.seen.add(m.id); break; } }
    if (!at) continue; if (h) s.seen.add(h.collider.handle); const rel = r.kmh, n = dmgOf(s.w) * Math.min(3, .5 + rel / 60), soft = o && (is(o, 'mob') || is(o, 'zombie') || o.def.layer === LAYER.MOB), dir = V(...d.toArray()).multiplyScalar(.3).addScaledVector(r.v, .02).setLength(1), hard = !soft && (!o || o.def.fixed);
    if (soft) { emit('hit', o, n, dir, p, s.w); jolt(e, at, 120); G.sfx.play('punch', at, .9, .9 + Math.random() * .2); if (rel > 12 && (o.state.armor || o.state.armour) && Math.random() < .25) return stuck(e, p, s, at, o); }
    else { const t = h ? tone(h.collider) : 1; G.sfx.play('clang', at, .6 + .4 * clamp(rel / 60), t); emit('noise', at, .55, p); if (hard) mark(at, h ? h.normal : dir, clamp(.35 + rel / 60), dir); s.w.hitAt = at; if (hard) { jolt(e, at, 400); s.stop = true; if (o) emit('hit', o, n, dir, p, s.w); if (rel > 25 && Math.random() < .16) return stuck(e, p, s, at, null); } else { emit('hit', o, n, dir, p, s.w); if (o.body && !o.mount) { const J = 6 * Math.min(1, o.def.mass / 8) * (1 + rel / 40); o.body.applyImpulseAtPoint({ x: dir.x * J, y: J * .3, z: dir.z * J }, at, true); } } s.w.hitAt = null; }
    if (p === G.me) me.kick = Math.max(me.kick, hard ? .8 : .45);
  }
}
function stuck(e, p, s, at, target) { swings.delete(p.id); const w = s.w; if (p.held !== w.id) return; drop(p); place(w, at); if (target) { w.body?.setLinvel(target.body?.linvel?.() || { x: 0, y: 0, z: 0 }, true); } else w.body?.setBodyType(G.R.RigidBodyType.Fixed, true); w.lodged = true; G.sfx.play('snap', at, 1); snag(e, p, 'stuck'); }
on('grab', (p, e) => { if (e.lodged) { e.lodged = false; e.body?.setBodyType(G.R.RigidBodyType.Dynamic, true); } });
// what you hold inside a car must not push the car from the inside
const quiet = (e, on) => { if (!e?.body || e.gone) return; const L = e.def.layer || LAYER.ITEM, H = e.def.hits ?? (LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB); for (let i = 0; i < e.body.numColliders(); i++) e.body.collider(i).setCollisionGroups(layers(L, on ? H & ~LAYER.CAR & ~LAYER.MOB & ~LAYER.ITEM : H)); };
on('grab', (p, e) => { if (p.seat) quiet(e, true); }); on('sit', p => { if (p.held) quiet(get(p.held), true); }); for (const n of ['drop', 'throw']) on(n, (p, e) => { if (p?.seat) quiet(e, false); }); on('stand', p => { if (p.held) quiet(get(p.held), false); }); on('mount', e => quiet(e, false));

/* ---------- 5. noise makers: anything thrown at roadside metal rings its own note and leaves a star ---------- */
const flying = []; let marks = null; on('ready', () => A.scuffTex());                                  // drawn while the game loads, not at the first throw
on('throw', (p, e) => { if (G.host && e.body) flying.push({ e, at: e.p.clone(), t: 4, n: 0 }); });
function rings(dt) {
  for (let i = flying.length; i--;) { const f = flying[i], e = f.e; f.t -= dt; if (f.t < 0 || e.gone || e.holder || e.mount || f.n > 2) { flying.splice(i, 1); continue; }
    d.copy(e.p).sub(f.at); const l = d.length(); if (l > .02) { d.divideScalar(l); const h = G.phys.castRayAndGetNormal(new G.R.Ray(f.at, d), l + .35, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.ITEM), undefined, e.body, x => solid(x) && (!x.parent()?.userData || x.parent().userData.def.fixed)); if (h && !(f.wait > 0)) { f.n++; f.wait = .3; const at = V().copy(f.at).addScaledVector(d, h.timeOfImpact), v = Math.min(1, l / dt / 18); G.sfx.play('clang', at, .3 + .7 * v, tone(h.collider)); emit('noise', at, .3 + .4 * v, e); mark(at, h.normal, v, d); const o = h.collider.parent()?.userData; if (o?.kind === 'handArm') o.def.act(o, 'knock', null); } f.at.copy(e.p); } f.wait = (f.wait || 0) - dt; }
}
function mark(at, n, hard, way) {                                     // hard: 0 to 1, way: where the thing was going. A soft touch leaves nothing
  if (hard < .12) return; if (!marks) { G.scene.add(marks = new T.Group()); mark.g = [0, 1, 2, 3].map(A.scuffGeo); mark.m = new T.MeshStandardMaterial({ map: A.scuffTex(), transparent: true, depthWrite: false, roughness: 1, polygonOffset: true, polygonOffsetFactor: -4 }); }
  const g = mark.g[Math.floor(Math.random() * 4)], m = marks.children.length > 28 ? marks.children[0] : new T.Mesh(g, mark.m); m.geometry = g; m.raycast = () => {}; m.userData.ghost = true; m.receiveShadow = true; marks.add(m);
  const Z = V(n.x, n.y, n.z).normalize(), X = V().copy(way).addScaledVector(Z, -way.dot(Z)), slant = clamp(X.length()); if (slant < .1) X.set(Math.random() - .5, Math.random() - .5, Math.random() - .5).addScaledVector(Z, -X.dot(Z)); X.normalize(); const Y = V().crossVectors(Z, X).normalize(); X.crossVectors(Y, Z);
  m.position.copy(at).addScaledVector(Z, .006); m.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(X, Y, Z)); const s = (.13 + .17 * clamp(hard)) * (.85 + Math.random() * .3); m.scale.set(s * (1 + slant * .7), s, 1);
}

/* ---------- 6. pouring on the move, and what spilled fuel does near sparks ---------- */
const tiny = { total: t => Object.values(t?.mix || {}).reduce((n, v) => n + v, 0), pour(f, t, l) { const n = tiny.total(f), k = Math.min(l, n, t.cap - tiny.total(t)); if (n <= 0 || k <= 0) return 0; for (const i in f.mix) { const v = f.mix[i] * k / n; f.mix[i] -= v; t.mix[i] = (t.mix[i] || 0) + v; } return k; }, color: () => '#d9b04a' };
const fluid = () => G.fluid?.pour ? G.fluid : tiny, colorOf = t => { try { return fluid().color(t) || '#d9b04a'; } catch { return '#d9b04a'; } }, main = t => Object.entries(t?.mix || {}).sort((m, n) => n[1] - m[1])[0]?.[0];
const burns = { petrol: 1, diesel: .4, bio: .3, oilThin: .3, oilThick: .2 };
HOST.pour = (e, p, o) => { const can = get(p.held); if (!can?.state.tank || e.state.pour) return; mount(can, e, 'pour', [0, 0, 0]); p.held = null; e.state.pour = { by: p.id, can: can.id }; touch(e); };
HOST.flow = (e, p, o) => { const u = e.state.pour, can = u && get(u.can); if (!can || u.by !== p.id) return; const l = clamp(o.l, 0, .2), s = clamp(o.s, 0, .2), k = main(can.state.tank), f = fit(e); if (l) { fluid().pour(can.state.tank, e.state.tank ||= { cap: 40, mix: {} }, l); touch(e); } if (s) { const gone = { cap: 1e9, mix: {} }, n = fluid().pour(can.state.tank, gone, s) ?? s; rt(e).wet += (n || 0) * (burns[k] || 0); emit('splash', world(e, f.filler.clone()), k, n || s); } touch(can); };
HOST.pourEnd = (e, p) => { const u = e.state.pour; if (!u || (p && u.by !== p.id)) return; const can = get(u.can), t = G.players.get(u.by); e.state.pour = null; touch(e); if (can?.mount) { unmount(can); if (t && !t.held) grab(t, can); } };
HOST.cap = (e, p, o) => { e.state.cap = o.v ? 1 : 0; touch(e); G.sfx.play(o.v ? 'unbolt' : 'screw', e.p, .7); };
function spark(e, at) { const r = rt(e); if (r.wet > 2 && !e.state.fire) { e.state.fire = 8; r.wet = 0; touch(e); G.sfx.play('ignite', at || e.p, 1); emit('noise', e.p, .5, e); } }
on('crash', (e, v) => { if (e && isCar(e) && v > 2.5) spark(e); }); on('spark', (e, at) => e && isCar(e) && spark(e, at));
on('splash', (p, k, l) => { if (!G.host || !p) return; for (const [id, r] of cars) { const e = get(id); if (!e || e.p.distanceToSquared(p) > 9) continue; if (e.state.fire && !burns[k]) { e.state.fire = Math.max(0, e.state.fire - (l || .1) * 9); touch(e); } if (k === 'mud') { const s = e.state.screen ||= { d: 0, k: 'mud' }; s.k = 'mud'; s.d = clamp(s.d + .6); touch(e); } } });
function wetPanel(e, r, dt) {
  r.wet = Math.max(0, r.wet - dt * .07); const f = e.state.fire; if (f) { const n = Math.max(0, f - dt); if (Math.floor(n * 2) !== Math.floor(f * 2)) { touch(e); e.state.rust = clamp((e.state.rust || 0) + .02); for (const p of G.players.values()) if (p.seat?.to === e.id && Math.abs(p.lean) > .3) emit('hurt', p, 2.5, 'fire'); } e.state.fire = n; }
  if (e.state.cap && r.kmh > 5 && e.state.tank && !e.state.pour) { r.slosh = (r.slosh || 0) + dt * .05; if (r.slosh > .1) { fluid().pour(e.state.tank, { cap: 1e9, mix: {} }, r.slosh); r.wet += r.slosh * .5; r.slosh = 0; touch(e); } }
}

/* ---------- 7. human spare part: a hand on a hose, a fist on a cable, an elbow on a crank ---------- */
const FIX = { radiatorLeak: 'hose', battery: 'cable', fuse: 'cable', alternator: 'crank', belt: 'crank' };
export const broken = e => { const F = e.state.faults || {}, H = e.state.hold || {}; for (const k in FIX) if (H[k] || F[k] > .05) return k; return null; };
HOST.hold = (e, p, o) => { const F = e.state.faults ||= {}, H = e.state.hold ||= {}, k = o.f; if (!FIX[k]) return; if (o.ok) { if (!H[k]) { if (!F[k]) return; H[k] = { by: p.id, f0: F[k] }; } H[k].off = 0; H[k].by = p.id; F[k] = H[k].f0 * .3; } else if (H[k]) H[k].off = G.time + .5; touch(e); };
HOST.steam = (e, p) => emit('hurt', p, 5, 'steam'); HOST.stall = (e, p) => { if (e.state.on) { e.state.on = typeof e.state.on === 'boolean' ? false : 0; touch(e); G.sfx.play('stall', e.p, 1); } };
HOST.zap = (e, p) => { emit('hurt', p, 5, 'zap'); emit('horn', e); G.sfx.play('zap', e.p, .9); };
on('repair', (e, k) => { if (e?.state?.hold?.[k]) { delete e.state.hold[k]; touch(e); } });
function helpers(e) { const H = e.state.hold; if (H) for (const k in H) if (!H[k].off) { const p = G.players.get(H[k].by); if (!p || p.dead || p.seat?.to !== e.id) H[k].off = G.time + .5; }      /* got out, thrown out, dead or offline: that hand is not there any more */ else if (G.time > H[k].off) { if (e.state.faults[k]) e.state.faults[k] = H[k].f0; delete H[k]; touch(e); } }

/* ---------- 8. the windscreen: weather sticks to it, the wipers (state.wipe, a key in vehicles.js) take it off ---------- */
const WIPE = [0, { t: 1, rest: 2.4, clear: .5 }, { t: .8, rest: 0, clear: 1.4 }, { t: .42, rest: 0, clear: 3 }];      // P goes round: off, slow (one wipe, then a rest), normal, fast. t: seconds from one side to the other
const shelter = (e, r) => { if ((r.roofT ?? -9) < G.time - .3 || r.roofT > G.time) { r.roofT = G.time; r.roofed = !!G.sheltered?.(e.p); } return r.roofed; };      // under a roof nothing falls on it, and what is wet dries
const follows = (e, r) => { if ((r.followT ?? -9) > G.time - .5 && r.followT <= G.time) return r.follow; r.followT = G.time; r.follow = false; const f = a.set(0, 0, 1).applyQuaternion(e.q); for (const id of cars.keys()) { const o = get(id); if (!o || o === e) continue; b.subVectors(o.p, e.p); const l = b.length(); if (l < 18 && l > 2 && b.dot(f) > l * .9 && cars.get(id).kmh > 15) { r.follow = true; break; } } return r.follow; };      // close behind somebody who drives
function weather(e, r, dt) {
  const W = G.weather || {}, x = e.p.x + G.origin.x, z = e.p.z + G.origin.z, ground = r.kmh > 15 && G.surface?.(x, z), v = r.kmh / 60, dry0 = shelter(e, r), rain = dry0 ? 0 : clamp(W.rain || 0), dust = dry0 ? 0 : clamp(W.dust || 0), s = e.state.screen || (rain + dust > .05 || ground === 'mud' ? e.state.screen = { d: 0, k: 'rain' } : null); if (G.host && e.state.wipe && (r.stroke = (r.stroke || 0) - dt) <= 0) { const m = WIPE[+e.state.wipe]; r.stroke = m.t * 2 + m.rest; G.sfx.play('wiper', e.p, .3, .8 / m.t * (.95 + Math.random() * .1)); if (!m.rest) r.stroke /= 2; } r.grime = 0; if (!s) return;
  /* wet ground flies up: a splat now and then on dirt, a lot in mud, most behind another car. In the rain it lies between the drops: s.m, how much of the film is mud */
  const pour = 1 + 1.4 * (W.pour || 0), mire = ground ? G.mire(x, z, ground) : 0, dirt = mire > .03 ? v * .12 * mire * mire ** .5 * (follows(e, r) ? 3 : 1) * (1 + .6 * (W.pour || 0)) : 0;
  let up = rain * .25 * (1 + v * .3) * pour + dust * .07 * (dust ? pour : 1); if (up + dirt > 0) s.m = lerp(s.m || 0, dirt / (up + dirt), Math.min(1, (up + dirt) * dt / (s.d + .05))); const wetter = up; up += dirt; if (dirt && dirt > wetter * 2) { if (s.k !== 'mud') s.k = 'mud'; } else if (wetter && s.k !== 'mud' && s.k !== (rain >= dust ? 'rain' : 'dust')) s.k = rain >= dust ? 'rain' : 'dust'; if (s.k === 'mud' && rain > .3 && !dirt) up -= .1; const dry = s.k === 'rain' && !rain ? .12 : s.k === 'rain' ? 0 : rain * .1;
  r.grime = Math.max(0, up); s.d = clamp(s.d + (up - dry) * dt); if (e.state.wipe) s.d = Math.min(s.d, Math.max(.05, s.d - WIPE[+e.state.wipe].clear * dt)); if (s.k !== 'rain' && rain > .2 && s.d < .15) s.k = 'rain'; const c8 = Math.round(s.d * 8); if (c8 !== r.c8) { r.c8 = c8; touch(e); }
}

/* ---------- 9. arms beside the road that still hold out parcels for vehicles that stopped coming ---------- */
let nextArm = 0, nextSide = 1, armClock = 0;
const holds = (e, o) => o.set(-.9, e.state.h, 0).applyQuaternion(e.q).add(e.p);
export const working = () => { const j = G.job ?? G.jobs; if (j !== undefined) return Array.isArray(j) ? j.length > 0 : !!j; for (const e of G.ents.values()) if (is(e, 'cargo') && e.kind !== 'handParcel' && (e.mount || e.state.to !== undefined)) return true; return false; };
define('handArm', { model: () => A.handout(), shape: [{ t: 'cyl', r: .25, h: .4, at: [0, .2, 0] }, { t: 'cyl', r: .12, h: 1.1, at: [0, .95, 0] }], fixed: true, layer: LAYER.GROUND, mass: 180, tags: ['nograb'], state: { h: 1.5, got: 0, broke: 0, fold: 0 },
  act(e, id, p, o) {
    const s = e.state; if (s.got || s.broke) return; const at = holds(e, V());
    if (id === 'knock') { s.got = 2; touch(e); G.sfx.play('robot_what', at, .8); spawn('handParcel', { pos: at.toArray(), vel: [0, 1.5, 0] }); return; }
    if (id !== 'catch' || !p) return; const car = rideOf(p), r = car && rt(car), v = r ? r.kmh : 0; if (car && headOf(p, car, a).distanceTo(at) > 3 + v / KMH * .25) return; s.got = 1; touch(e); if (car && v > 90 && !belted(car, p)) eject(car, p, Math.sign(p.lean) || 1); take(e, at, v, car, p, o?.hook); } });
function take(arm, at, v, car, p, hook) {
  const vel = car ? rt(car).v.toArray() : [0, 0, 0], k = clamp(v / 60, .5, 2.5), box = spawn('handParcel', { pos: at.toArray(), vel }); G.sfx.play('robot_yes', at, 1, .9 + k * .15); emit('money', Math.round((G.jobPay || 60) * .2 * k), at.clone()); emit('snatch', p, box, k);
  if (hook) { const f = fit(car); mount(box, car, 'hook', [f.wedge.x + f.side * .62, f.wedge.y + .1, f.wedge.z + .26]); } else if (p && !p.held) grab(p, box); else if (p?.seat) { const s = seatOf(p, car); place(box, world(car, V(s.at[0], s.at[1] - .35, s.at[2] + .3)), car.q); box.body?.setLinvel(rt(car).v, true); }
}
function arms(dt) {
  if ((armClock += dt) > .5) {
    armClock = 0; let lead = -1e9; for (const p of G.players.values()) if (p.seat) lead = Math.max(lead, p.pos.z + G.origin.z); const busy = working(); if (!busy) nextArm = 0; else if (lead > -1e8) { if (!nextArm || nextArm < lead - 500) { nextArm = lead + 700 + Math.random() * 1500; nextSide = Math.random() < .5 ? 1 : -1; } if (lead > nextArm - 430) { putArm(nextArm, nextSide); nextArm += 2500 + Math.random() * 3000; nextSide = Math.random() < .5 ? 1 : -1; } }
    for (const e of G.ents.values()) if (e.kind === 'handArm') { let near = 1e9; for (const p of G.players.values()) near = Math.min(near, Math.abs(p.pos.z - e.p.z)); if (near > 620) remove(e); }
  }
  for (const e of G.ents.values()) if (e.kind === 'handArm' && !e.state.broke) {
    const s = e.state, at = holds(e, V()); for (const [id, r] of cars) { const car = get(id); if (!car || Math.abs(car.p.z - e.p.z) > 60) continue; const D = r.fit || (seated(car) ? fit(car) : null); if (!D) continue; b.copy(at); local(car, b); const l = V().copy(b), step = r.lv.z * dt;
      if (!s.got && !s.fold && r.kmh < 10 && Math.abs(b.z) < 22 && seated(car)) { s.fold = 1; touch(e); G.sfx.play('robot_sad', at, .7); }
      if (s.fold) { if (r.kmh > 16 && b.z > 25) { s.fold = 0; touch(e); } continue; }
      if (Math.abs(l.x) < D.w + .02 && l.z > D.l0 - .1 && l.z < D.l1 + Math.abs(step) && l.y < (D.H || 1.6) && l.y > .3 && r.kmh > 4) { s.broke = 1; touch(e); emit('money', -Math.round((G.jobPay || 60) * .3), at.clone()); G.sfx.play('crash_small', at, 1); emit('noise', at, .6, car); jolt(car, at, 160); spark(car, at); if (!s.got) spawn('handParcel', { pos: at.toArray(), vel: r.v.clone().multiplyScalar(.5).toArray() }); break; }
      if (s.got) continue; for (const p of G.players.values()) if (p.seat?.to === id) { const q = seatOf(p, car); if (!q.roof && outward(p, q) < .3) continue; headOf(p, car, c); local(car, c); if (Math.abs(c.x - l.x) < .27 && Math.abs(c.y - l.y) < .3 && l.z - c.z < .2 && l.z - c.z > -Math.abs(step) - .15) { s.got = 2; touch(e); emit('hurt', p, 10, 'parcel'); G.sfx.play('smack', at, .9); snag(car, p, 'slap'); spawn('handParcel', { pos: at.toArray(), vel: r.v.clone().multiplyScalar(.6).toArray() }); break; } }
      if (s.got || !mounted(car, 'wire') || mounted(car, 'hook') || r.kmh < 6) continue; wireTip(car, D, c); local(car, c); if (Math.hypot(c.x - l.x, c.y - l.y) < .4 && l.z - c.z < .25 && l.z - c.z > -Math.abs(step) - .2) { s.got = 1; touch(e); take(e, at, r.kmh, car, null, true); }
    }
  }
}
export function putArm(z, side = Math.random() < .5 ? 1 : -1, h = 1 + Math.random()) { const x = G.roadX(z) + side * ((G.roadW || 7) / 2 + 1.6), yaw = Math.atan2(G.roadX(z + 3) - G.roadX(z - 3), 6); q.setFromAxisAngle(UP, yaw + (side < 0 ? PI : 0)); return spawn('handArm', { pos: [x - G.origin.x, G.height(x, z), z - G.origin.z], rot: q.toArray(), state: { h } }); }
HOST.catch = (e, p, o) => { const m = get(o.id); if (m?.kind === 'handArm') m.def.act(m, 'catch', p, o); };
HOST.wedge = (e, p) => { const w = get(p.held); if (w?.kind !== 'bentWire' || whip(e) || mounted(e, 'wire')) return; w.holder = null; p.held = null; wedge(e, w); G.sfx.play('pluck', e.p, .6); };
HOST.unwedge = (e, p, o) => { const w = mounted(e, o.slot); if (!w || p.held) return; unmount(w); grab(p, w); G.sfx.play('pluck', e.p, .6); };
HOST.bolt = (e, p) => { const w = get(p.held); if (w?.kind !== 'tinRadio' || mounted(e, 'radio')) return; w.holder = null; p.held = null; mount(w, e, 'radio', fit(e).radio.toArray(), flipY); };
G.testArm = putArm;

/* ---------- 10. radio: how well does this car hear ---------- */
const angle = (m, n) => { let k = (m - n) % TAU; if (k > PI) k -= TAU; if (k < -PI) k += TAU; return k; };
export const sweet = r => hash(G.seed, r.id) * TAU + G.time * 5 * PI / 180;
export function reception(r) {                                         // 0.35 bare, 0.6 wedged in the door, up to 1 in a patient hand outside
  const e = r.mount && get(r.mount.to); let best = .35; if (e && (whip(e) || mounted(e, 'wire')?.kind === 'bentWire')) best = .6;
  for (const p of G.players.values()) { const w = get(p.held); if (w?.kind !== 'bentWire') continue; const in0 = p.seat && p.seat.to === e?.id; if (!in0 && (!p.pos || p.pos.distanceTo(e ? e.p : r.p) > 4)) continue; if (in0) { const s = seatOf(p, e); if (!s.roof && outward(p, s) < .3) { best = Math.max(best, .45); continue; } } const at = Math.atan2(p.dir.x, p.dir.z); best = Math.max(best, .35 + .65 * Math.max(0, Math.cos(angle(at, sweet(r))))); } return best;
}
// amplifiers (def.loud) on cars: welded to it, to a part of it, or tied down. Whoever is outside hears the radio from there
const under = e => { let c = e; for (let i = 0; i < 6; i++) { const id = c.mount?.to ?? c.hang?.to?.id ?? c.state.hang?.to; if (id == null) break; const up = get(id); if (!up) break; c = up; } return c !== e && isCar(c) ? c : null; }, amps = new Map(), ampAt = V();
function amplify() { amps.clear(); for (const e of G.ents.values()) if (e.def.loud && !e.holder) { const c = under(e), r = c && mounted(c, 'radio'), on = r?.state.on && r.state.vol > .02 ? 1 : 0; if (c && !amps.has(c.id)) amps.set(c.id, e); if (G.host && (e.state.on || 0) !== on) { e.state.on = on; touch(e); } } else if (e.def.loud && G.host && e.state.on) { e.state.on = 0; touch(e); } }
let ears = null, ampT = 0;                                             // the one radio I hear; sound.js sings it through G.radio
function listen(p, dt) {
  if ((ampT -= dt) < 0) { ampT = .3; amplify(); }
  let r = null, bd = 45 * 45, amp = null; for (const e of G.ents.values()) if (e.kind === 'tinRadio' && e.state.on) { const at = e.mount ? get(e.mount.to)?.p : e.p, A = e.mount && amps.get(e.mount.to), l = at ? at.distanceToSquared(p.pos) / (A && !A.gone ? A.def.loud ** 2 : 1) : 1e9; if (l < bd) { bd = l; r = e; amp = A && !A.gone ? A : null; } }
  ears = r; const S = G.signal ||= { on: false, reception: .35, q: 0, music: false, pos: V() }, R = G.radio; S.on = !!r; if (R) { R.on = S.on; R.at = r; R.pos = r ? S.pos : null; R.amp = r && amp ? amp.mesh.getWorldPosition(ampAt) : null; } if (!r) { S.q = 0; S.music = false; return; }
  S.reception = damp(S.reception, reception(r), 5, dt); r.mesh.getWorldPosition(S.pos); if (R) { R.tune = r.state.dial / 100; R.volume = r.state.vol; S.q = R.signal ?? 0; } else S.q = S.reception * Math.exp(-(((r.state.dial - 24) / 1.7) ** 2));
  S.music = S.q > .6;
}

/* ================= from here on: only this player's own hands and eyes ================= */
const menu = [], eaten = new Set(); let hudBase = null, bar = 0;             // eaten: keys this file already answered this frame, so player.js does not answer them again
for (const k of ['pressed', 'held']) { const f = input[k]; input[k] = c => !eaten.has(c) && f(c); }
const offer = (key, icon, run, hold = 0, text = '') => { if (!menu.some(m => m.key === key)) menu.push({ key, icon, run, hold, text }); };
const turnHead = (p, k = 1) => { p.yaw -= input.dx * .0022 * k; p.pitch = clamp(p.pitch + input.dy * .0022 * k, -1.5, 1.5); if (p.seat) p.yaw = clamp(p.yaw, -2.7, 2.7); };
const eyeIn = (p, e, o) => { const s = seatOf(p, e); return o.set(s.at[0] + p.lean * .62, s.at[1] + Math.abs(p.lean) * .06, s.at[2]); };
const faceTo = (p, e, at, rate, dt) => { eyeIn(p, e, a); b.copy(at).sub(a); const l = b.length() || 1, k = 1 - Math.exp(-rate * dt); p.yaw = clamp(p.yaw + clamp(Math.atan2(b.x, b.z) - p.yaw, -3, 3) * k, -2.7, 2.7); p.pitch = clamp(p.pitch + (-Math.asin(clamp(b.y / l, -1, 1)) - p.pitch) * k, -1.5, 1.5); };
const look3 = (p, e, at) => { eyeIn(p, e, a); b.copy(at).sub(a); const l = b.length(); b.divideScalar(l || 1); c.set(Math.sin(p.yaw) * Math.cos(p.pitch), -Math.sin(p.pitch), Math.cos(p.yaw) * Math.cos(p.pitch)); return { l, dot: b.dot(c), off: l * Math.sqrt(Math.max(0, 1 - b.dot(c) ** 2)) }; };
const block = k => input.fake(k, false), wob = (t, s) => [vnoise(t * 2.1, s) * 2 - 1, vnoise(t * 2.6, s + 9) * 2 - 1];
const start = (k, job) => { if (!input.capture('pax')) return; me.job = { k, t: 0, bar: 0, ...job }; };
const circle = j => { const l = Math.hypot(input.dx, input.dy); if (l < 1.5) return 0; const t = Math.atan2(input.dy, input.dx); let n = j.last === undefined ? 0 : angle(t, j.last); j.last = t; if (Math.abs(n) > 1.8) n = 0; j.dir = lerp(j.dir || 0, Math.sign(n), .2); return Math.abs(n); };

const JOBS = {
  // the mouse writes, the arm obeys: pour hand and hose finger share the same shaky plane
  hand(j, p, e, k = .0006) { const cx = Math.sin(p.yaw), cz = Math.cos(p.yaw); a.set(-cz, 0, cx); j.o.addScaledVector(a, input.dx * k); j.o.y -= input.dy * k * .9; if (j.o.length() > .3) j.o.setLength(.3); },
  volume(j, p, e, dt) {                                                 // the small knob: to the right or up is louder
    const s = j.r.state; if (!input.held('Mouse0') || j.r.gone) { if (!j.r.gone && j.sent !== undefined) act(j.r, 'vol', { v: s.vol }); return false; } s.vol = clamp(s.vol + (input.dx - input.dy) * .0025); j.sent ??= s.vol; if (Math.abs(s.vol - j.sent) > .02 && (j.wait = (j.wait || 0) - dt) <= 0) { j.wait = .08; j.sent = s.vol; act(j.r, 'vol', { v: +s.vol.toFixed(3) }); } return true;
  },
  dial(j, p, e, dt) { if (!input.held('Mouse0') || j.r.gone) return false; j.r.state.dial = clamp(j.r.state.dial + input.dx * .055 - input.dy * .055, 0, 100); if (Math.abs(j.r.state.dial - (j.sent ?? -9)) > .3 && (j.wait = (j.wait || 0) - dt) <= 0) { j.wait = .08; j.sent = j.r.state.dial; act(j.r, 'tune', { d: +j.sent.toFixed(2) }); } if (Math.abs(j.r.state.dial - (j.click ?? j.r.state.dial)) > 2) { G.sfx.play('click', p.eye, .25, 1.2); j.click = j.r.state.dial; } j.click ??= j.r.state.dial; return true; },
  belt(j, p, e) { turnHead(p, .6); const t = G.players.get(j.id); if (!input.held('KeyE') || t?.seat?.to !== e.id) { ask(e, 'unbelt'); return false; } return true; },
  fix(j, p, e, dt) {
    const F = fit(e), r = rt(e); if (!input.held('Mouse0') || broken(e) !== j.f) { ask(e, 'hold', { f: j.f, ok: false }); return false; } j.t += dt; faceTo(p, e, F.fix, 5, dt); let ok = true;
    if (j.type === 'hose') { JOBS.hand(j, p, e, .00045); if (r.bump > .5 && j.t - j.jump > .7) { j.jump = j.t; const n = Math.random() * 6.3, l = .02 + Math.random() * .03; j.h.x += Math.cos(n) * l; j.h.y += Math.sin(n) * l; if (j.h.length() > .11) j.h.setLength(.11); G.sfx.play('squish', e.p, .4); } me.hole = j.h; ok = Math.hypot(j.o.x - j.h.x, j.o.y - j.h.y) < .04; j.burn = ok ? 0 : (j.burn || 0) + dt; if (j.burn > 1) { j.burn = .2; ask(e, 'steam'); G.sfx.play('steam', e.p, .8); } }
    if (j.type === 'cable') { if (r.bump > .6 && j.t > .4) { ask(e, 'hold', { f: j.f, ok: false }); me.regrab = { f: j.f, t: 1.5 }; me.kick = .4; G.sfx.play('spark', e.p, .9); return false; } if (Math.abs(input.dx) > 90) ask(e, 'zap'); }
    if (j.type === 'crank') { const n = circle(j); j.spin += n; me.crank = j.spin; j.rate = damp(j.rate, n / dt / TAU, 4, dt); ok = j.rate > .8; j.bar = clamp(j.rate / 1.6); me.arms = clamp(me.arms - dt * .03); if (Math.floor(j.spin / TAU) !== j.n) { j.n = Math.floor(j.spin / TAU); G.sfx.play('squeak', e.p, .4, .8 + j.rate * .3); } if (me.arms <= 0) return ask(e, 'hold', { f: j.f, ok: false }), false; }
    if (ok !== j.ok) { j.ok = ok; ask(e, 'hold', { f: j.f, ok }); } return true; },
  pour(j, p, e, dt) {
    const F = fit(e), r = rt(e), u = e.state.pour, open = e.state.cap; if (!input.held('Mouse0') || outward(p, seatOf(p, e)) < .35 || me.knock > 0) { if (j.on) ask(e, 'pourEnd'); return false; } j.t += dt; faceTo(p, e, F.filler, 6, dt);
    if (!open) { const n = circle(j); j.cap += n / (TAU * 1.5); me.cap = j.cap; j.bar = clamp(j.cap); if (Math.floor(j.cap * 9) !== j.n) { j.n = Math.floor(j.cap * 9); G.sfx.play('screw', e.p, .3, 1 + j.cap * .3); } if (j.cap >= 1) { ask(e, 'cap', { v: 1 }); j.bar = 0; } return true; }
    if (!j.on) { j.on = true; ask(e, 'pour'); return true; } if (!u) return j.t < 1.2 || (ask(e, 'pourEnd'), false);
    JOBS.hand(j, p, e); j.drift ||= Math.random() * 6; j.drift += dt * .7; j.o.y += Math.cos(j.drift) * .02 * dt; j.o.z += Math.sin(j.drift * 1.3) * .02 * dt; const amp = (1.5 + .06 * r.kmh) / 100 * (r.kmh > 60 ? 1 + (r.kmh - 60) / 50 : 1) * (r.kmh < 2 ? .3 : 1), n = wob(G.time * 1.6, 3); me.jit = [n[0] * amp * 1.25, n[1] * amp * 1.25 + Math.min(.05, r.bump * .03)];
    j.tilt = damp(j.tilt, 1.45, 1.8, dt); const err = Math.hypot(j.o.z + me.jit[0], j.o.y + me.jit[1]), flow = clamp(.9 * Math.sin(Math.max(0, j.tilt - .35)), 0, .8) * dt; me.pourOk = err < .06; if (me.pourOk) j.l += flow; else j.s += flow; me.poured = [(me.poured?.[0] || 0) + (me.pourOk ? flow : 0), (me.poured?.[1] || 0) + (me.pourOk ? 0 : flow)];
    if ((j.wait = (j.wait || 0) - dt) < 0) { j.wait = .1; ask(e, 'flow', { l: j.l, s: j.s }); j.l = j.s = 0; const can = get(u.can); if (!can || fluid().total(can.state.tank) < .02) { ask(e, 'pourEnd'); return false; } } return true; },
  swing(j, p, e, dt) {
    j.t += dt; if (j.cut) { turnHead(p, .6); j.cut -= dt; return j.cut > 0; } turnHead(p, .3); me.wind = damp(me.wind, 1, 9, dt); const fl = Math.hypot(input.dx, input.dy), flick = fl > 1500 * dt && j.t > .12; if (flick || !input.held('Mouse0')) { const dir = -Math.sign(Math.abs(input.dx) > 3 ? input.dx : -j.side); ask(e, 'swing', { dir, tilt: clamp(input.dy / (Math.abs(input.dx) + 30) * -dir, -.7, .7), arc: p.seat.i === 0 && !e.state.strap ? .6 : 1 }); j.cut = CUT + .55; me.wind = 0; } return true; },
};

function collect(p, e) {
  if (G.chase && !seatOf(p, e)?.roof) return; const L = p.look, s = seatOf(p, e), F = fit(e), z = L?.zone, held = get(p.held), out = outward(p, s), ours = !L?.e || L.e === e || L.e.mount?.to === e.id, driver = p.seat.i === 0; if (!s) return; fitGlass(e, F); const kind = L?.e?.kind, out3 = out > .5 || s.roof;
  if (s.roof) { if (!held) offer('KeyE', 'stamp', () => { ask(e, 'stamp'); me.kick = .25; }); if (s.z === 'roof' && p.pitch > .55 && !G.chase) offer('KeyF', 'seat', () => ask(e, 'getin'), 0, 'Get in'); else offer('KeyF', 'seat', () => G.host ? stand(p) : emit('ask', { id: 'stand' }), 0, 'Get off'); if (!held && !me.gripping && !zone(e, s.z)?.wall && rt(e).kmh > 4) offer('Mouse0', 'hand', () => {}, 1e6, 'Hold on'); }
  if (kind === 'tinRadio' && L.e.mount) { offer('KeyE', 'radio', () => act(L.e, 'power'), 0, L.e.state.on ? 'Radio off' : 'Radio on'); if (!held) { if (z === 'volume') offer('Mouse0', 'turn', () => start('volume', { r: L.e }), 0, `Volume ${Math.round(L.e.state.vol * 100)}%`); else offer('Mouse0', 'turn', () => start('dial', { r: L.e }), 0, 'Change station' + (G.radio?.at === L.e && G.radio.live ? `: ${G.radio.live}` : '')); if (input.wheel) act(L.e, 'vol', { v: L.e.state.vol - input.wheel * .1 }); } }
  if (held?.kind === 'bentWire' && !out3 && ours && !whip(e) && !mounted(e, 'wire')) offer('KeyE', 'wire', () => ask(e, 'wedge')); if (held?.kind === 'tinRadio' && !mounted(e, 'radio')) offer('KeyE', 'radio', () => ask(e, 'bolt'));
  if (!held && L?.e?.mount?.to === e.id && (L.e.mount.slot === 'wire' || L.e.mount.slot === 'hook')) offer('KeyE', 'hand', () => ask(e, 'unwedge', { slot: L.e.mount.slot }), 0, 'Take it off');
  // only for somebody who looks down at the wheel on purpose: with the eyes on the road the hint was there all the time
  if (!s.roof && driver && e.state.helm !== 0 && z !== 'key' && !G.chase && p.pitch > .3 && look3(p, e, F.steer).off < .11 && kind !== 'tinRadio' && (e.state.strap || e.state.on && rt(e).kmh > 5)) { const tied = e.state.strap; offer('KeyE', 'strap', () => { ask(e, 'strap'); if (!tied) G.tell?.('The car keeps going straight at this speed. Steer or brake to take over.', 5); }, tied ? .01 : .6, tied ? 'Take the wheel again' : 'Let the car drive straight on'); }
  for (const o of G.players.values()) if (o !== p && o.seat?.to === e.id && !held) { const q = seatOf(o, e); if (!q.roof && outward(o, q) < .5) continue; eyeIn(o, e, d); const k = look3(p, e, d.clone()); if (k.l < 2.3 && k.dot > .88) offer('KeyE', 'belt', () => { ask(e, 'belt', { id: o.id }); start('belt', { id: o.id }); }, 0, 'Fasten their belt'); }
  const f = broken(e); if (f && !held && (z === 'fix' || (look3(p, e, F.fix).off < .16 && ours && look3(p, e, F.fix).l < 1.6))) offer('Mouse0', 'hand', () => { const type = FIX[f]; me.regrab = null; start('fix', { f, type, o: V(), h: me.hole?.clone() || V(.03, .01, 0), jump: 0, spin: me.crank || 0, rate: 0, n: 0, ok: null }); G.sfx.play(type === 'cable' ? 'latch' : 'squish', e.p, .5); });
  const fd = look3(p, e, F.filler); if (out > .5 && Math.sign(p.lean) === F.fside && fd.l < 1.75) { if (is(held, 'can') && fd.dot > .55) offer('Mouse0', 'drop', () => start('pour', { o: V(), cap: 0, tilt: 0, l: 0, s: 0, n: 0 }), 0, 'Refuel while driving'); else if (!held && e.state.cap && fd.dot > .9) offer('KeyE', 'cap', () => ask(e, 'cap', { v: 0 })); }
  if (held && (is(held, 'melee') || is(held, 'tool')) && !is(held, 'can') && (out > .3 || s.roof)) offer('Mouse0', 'fight', () => { me.wind = 0; start('swing', { side: Math.sign(p.lean) || 1, cut: 0 }); });
  if (out3 && (!held || held.kind === 'bentWire') && !me.job) { let near = false; for (const o of G.ents.values()) if (o.kind === 'handArm' && !o.state.got && !o.state.broke) { const dz = o.p.z - p.pos.z; if (Math.abs(dz) < 340) near = true; } if (near) offer('Mouse0', 'reach', () => { if (me.rest <= 0) { me.open = 1.5; me.handOk = false; } }); }
  if (out > .85 && F.roof && !G.guns?.aims(p) && (!driver || e.state.strap)) offer('Space', 'roof', () => { ask(e, 'climb'); block('Space'); });
  const B = baseSeats(e); if (!s.roof || p.pitch <= .55) B.forEach((q, i) => { if (i === p.seat.i || seated(e, i) || s.roof) return; const k = look3(p, e, V(q.at[0], q.at[1] - .4, q.at[2])); if (k.dot > .9 && k.l < 2.4) offer('KeyF', 'seat', () => ask(e, 'seat', { i })); });
  if (!s.roof && input.held('ShiftLeft')) for (let i = 0; i < Math.min(8, B.length); i++) if (input.pressed('Digit' + (i + 1)) && i !== p.seat.i && !seated(e, i)) ask(e, 'seat', { i });
}
function roofLife(p, e, s, dt) {
  const k = e.state.riders?.find(o => o?.id === p.id), F = k && zone(e, k.z); if (!F) return; const lie = input.held('KeyC') || input.held('ControlLeft') ? 1 : 0, held = get(p.held), grip = !held && !me.open && input.held('Mouse0') ? 1 : lie ? .7 : 0;      // who sits, sits: no key slides them about. F gets up, and F on another spot sits down there
  const x = clamp(k.at[0], F.b[0], F.b[1]), z = clamp(k.at[2], F.b[2], F.b[3]), y = damp(k.at[1], highOn(F, x, z, lie), 8, dt), g = grip === 1 ? 1 : 0; me.gripping = g;
  if (Math.abs(x - k.at[0]) + Math.abs(y - k.at[1]) + Math.abs(z - k.at[2]) > 1e-4 || g !== k.grip || lie !== k.lie) { k.at = [x, y, z]; const edge = g !== k.grip || lie !== k.lie; k.grip = g; k.lie = lie; if ((me.crawl = (me.crawl || 0) - dt) < 0 || edge) { me.crawl = .1; ask(e, 'crawl', { at: k.at, grip: g, lie }); } }
}

system({ name: 'paxHands', order: 5,
  init() { hudBase = G.hud.hint; G.hud.hint = (list, k, g) => { const mine = menu.map(m => ({ key: m.key, icon: m.icon, hold: m.hold, text: m.text })); hudBase([...mine, ...list.filter(o => !mine.some(m => m.key === o.key))], Math.max(k || 0, bar), g && !mine.some(m => m.key === 'Mouse0')); }; },
  fixed(dt) {                                                          // swinging arms move what they hold: bend the aim before player.js pulls on it, straighten it afterwards
    if (!G.host) return; for (const p of G.players.values()) { const s = swings.get(p.id), w = p === G.me ? me.wind : 0; if ((!s && w < .02) || !p.camq) continue; p.keep = { d: p.dir.clone(), q: p.camq.clone() }; if (s) { swingAim(p, s, p.dir); const th = lerp(-.96, .96, smooth(0, 1, clamp(s.t / CUT))) * s.dir * s.arc; p.camq.multiply(q2.setFromAxisAngle(a.set(0, 0, 1), s.tilt)).multiply(q.setFromAxisAngle(UP, th)); } else { q.setFromAxisAngle(UP, -w * .7); p.dir.set(0, .25 * w, -1).normalize().applyQuaternion(q).applyQuaternion(p.camq); p.camq.multiply(q); } } },
  frame(dt) {
    const p = G.me; bar = 0; if (!p) return; const e = rideOf(p); me.kick = Math.max(0, me.kick - dt * 2.5); me.knock = Math.max(0, me.knock - dt); me.rest = Math.max(0, me.rest - dt); me.spin = p.seat ? 0 : Math.max(0, me.spin - dt * .9); if (me.open > 0) { me.open -= dt; if (me.open <= 0) { me.open = 0; me.rest = 1; } }
    if (!e) { menu.length = 0; if (me.job) { me.job = null; input.release('pax'); } me.arms = clamp(me.arms + dt / 6); me.wind = me.open = 0; me.stuck = null; return; }
    snagged(e); const s = seatOf(p, e); if (!s) return; const out = outward(p, s), key = Math.sign(s.at[0]) ? 'KeyQ' : p.lean > 0 ? 'KeyZ' : 'KeyQ';
    // arms: twelve seconds of hanging out, shaking from nine, six to recover; a friend on the belt halves the bill, a good song pays some back
    const hang = !s.roof && out > .55 ? belted(e, p) ? .5 : 1 : s.roof && me.gripping ? .55 : 0; me.arms = clamp(me.arms + (hang ? -dt * hang * out * (s.roof ? 1 / Math.max(.4, out || 1) : 1) / 12 : dt / 6 * (G.signal?.music ? 1.25 : 1))); if (me.arms <= 0) { me.slip = 1; if (s.roof) me.gripping = 0; else G.sfx.play('gasp', p.eye, .6); } if (me.slip) { me.slip -= dt / 1.8; if (me.slip < 0) me.slip = 0; } if (me.slip > 0 || me.knock > 0) block(key);
    if (me.stuck != null) { if (!input.held('Mouse0')) me.stuck = null; else if ((me.stuck -= dt) <= 0) { me.stuck = null; ask(e, 'yank'); } }
    if (me.regrab && (me.regrab.t -= dt) <= 0) { if (me.regrab.f === broken(e)) ask(e, 'stall'); me.regrab = null; }
    if (e.state.strap && p.seat.i === 0 && G.time - (e.state.strap.t || 0) > .7 && ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'Space'].some(input.pressed)) ask(e, 'unstrap');
    if (me.job) { menu.length = 0; const j = me.job; if (!JOBS[j.k](j, p, e, dt)) { me.job = null; me.wind = 0; input.release('pax'); } else bar = j.bar || 0; hudBase?.([], bar, false); return; }
    menu.length = 0; if (input.owner) return; if (s.roof) roofLife(p, e, s, dt); collect(p, e);
    for (const m of [...menu]) { if (m.hold) { if (input.held(m.key)) { if (me.hold?.key !== m.key || me.hold.icon !== m.icon) me.hold = { key: m.key, icon: m.icon, t: 0 }; const h = me.hold; h.t += dt; eaten.add(m.key); if (h.done) continue; bar = clamp(h.t / m.hold); if (h.t >= m.hold) { h.done = true; m.run(); } } else if (me.hold?.key === m.key) me.hold = null; } else if (input.pressed(m.key)) { m.run(); eaten.add(m.key); } } if (me.hold && !eaten.has(me.hold.key) && !input.held(me.hold.key)) me.hold = null;      // a key answered above counts as let go for everybody else, not here: that kept every hold at zero
    
  } });

system({ name: 'paxWorld', order: 55,
  fixed(dt) {
    for (const p of G.players.values()) if (p.keep) { p.dir.copy(p.keep.d); p.camq.copy(p.keep.q); p.keep = null; }
    const close = G.me?.pos; for (const e of G.ents.values()) { if (!isCar(e)) continue; const on = !!seated(e); if (!on && G.host && e.state.wipe) { e.state.wipe = false; touch(e); } if (!on && (!close || e.p.distanceToSquared(close) > 900)) continue; const r = feel(e, dt); weather(e, r, dt); if (!G.host) continue; if (!e.state.pax && G.time - e.born > .1 && e.def.seats) furnish(e); if (whip(e)) { const w = mounted(e, 'wire'); if (w?.kind === 'bentWire') remove(w); /* from an older save */ } if (e.state.pax && !r.sat) { const F = fit(e); if (r.fit) r.sat = 1; const m = r.sat && mounted(e, 'radio'), t = m && F.radio; if (t && t.distanceTo(m.mesh.position) > .01) { m.mount.pos = t.toArray(); m.mesh.position.copy(t); touch(m); } const w = r.sat && mounted(e, 'wire'), W = w && F.wedge; if (W && W.distanceTo(w.mesh.position) > .01) { w.mount.pos = W.toArray(); w.mesh.position.copy(W); touch(w); } }      // radios of older trips were sunk into the dashboard
    strapped(e); helpers(e); wetPanel(e, r, dt); if (e.state.pour && !G.players.get(e.state.pour.by)?.seat) HOST.pourEnd(e, null);
      if (on) for (const p of [...G.players.values()]) if (p.seat?.to === e.id) { const s = seatOf(p, e); if (s) outside(e, r, p, s, dt); } }
    if (!G.host) return; for (const [id, s] of swings) { const p = G.players.get(id), e = rideOf(p); if (!e || p.held !== s.w.id || s.t >= CUT) { swings.delete(id); continue; } if (s.stop) s.t += dt; else cut(e, p, s); } rings(dt); arms(dt);
  },
  after() {                                                            // the open hand: tested as a swept line, because a parcel at eighty is nowhere for long
    const p = G.me, e = rideOf(p); if (!e) return; if (!me.open) { me.handOk = false; return; } c.copy(p.eye).addScaledVector(p.dir, 1.05); if (me.handOk) for (const o of G.ents.values()) if (o.kind === 'handArm' && !o.state.got && !o.state.broke) { const at = holds(o, d); b.copy(c).sub(me.hand); const l = b.lengthSq(), t = l ? clamp(a.copy(at).sub(me.hand).dot(b) / l) : 0; if (a.copy(me.hand).addScaledVector(b, t).distanceTo(at) < (get(p.held)?.kind === 'bentWire' ? .9 : .55)) { me.open = 0; me.rest = .3; me.kick = 1; ask(e, 'catch', { id: o.id }); break; } } me.hand.copy(c); me.handOk = true;
  } });

/* ---------- what it all looks like: props hang on the car mesh and are read from state every frame ---------- */
on('ready', () => { const F = makeFilm(); F.geometry = new T.PlaneGeometry(1, 1); G.rehearse?.(F); });      // so that the first dust does not hold up the picture
const DUSTY = new T.Color('#c39a62'), hue = new T.Color(), KINDS = ['rain', 'dust', 'mud'];
// where the glass is at some uv: looked up in its triangles, because a dented car has another number of them. Kept as three rows of points: near the lower edge, half way up, near the upper edge
const EDGE = [.03, .5, .96], ROW = 24;
function edges(g) {
  const p = g.attributes.position, m = g.attributes.uv, ix = g.index, n = (ix || p).count, rows = EDGE.map(v => Array.from({ length: ROW + 1 }, (_, s) => { const u = clamp(s / ROW, .01, .99); for (let t = 0; t < n; t += 3) { const [A, B, C] = [t, t + 1, t + 2].map(q => ix ? ix.getX(q) : q), x0 = m.getX(A), y0 = m.getY(A), x1 = m.getX(B) - x0, y1 = m.getY(B) - y0, x2 = m.getX(C) - x0, y2 = m.getY(C) - y0, D = x1 * y2 - x2 * y1; if (!D) continue; const j = ((u - x0) * y2 - x2 * (v - y0)) / D, k = (x1 * (v - y0) - (u - x0) * y1) / D; if (j < -1e-4 || k < -1e-4 || j + k > 1.0001) continue; const o = V().fromBufferAttribute(p, A).multiplyScalar(1 - j - k); o.addScaledVector(b.fromBufferAttribute(p, B), j); return o.addScaledVector(b.fromBufferAttribute(p, C), k); } return null; }));
  return rows.every(r => r.every(Boolean)) ? rows : null;
}
const gp = [V(), V(), V()], onGlass = (rows, u, v, o) => { const x = clamp(u) * ROW, i = Math.min(ROW - 1, Math.floor(x)), [e0, e1, e2] = EDGE; for (let r = 0; r < 3; r++) gp[r].lerpVectors(rows[r][i], rows[r][i + 1], x - i); return o.set(0, 0, 0).addScaledVector(gp[0], (v - e1) * (v - e2) / ((e0 - e1) * (e0 - e2))).addScaledVector(gp[1], (v - e0) * (v - e2) / ((e1 - e0) * (e1 - e2))).addScaledVector(gp[2], (v - e0) * (v - e1) / ((e2 - e0) * (e2 - e1))); };
const wp = [V(), V(), V(), V()], ringP = Array.from({ length: 11 }, V), ringN = Array.from({ length: 11 }, V);
function layBlades(v, k) {
  const E = v.rows, L = v.fan, A0 = L.a0 + (L.a1 - L.a0) * k, uv = (x, r, o, dx = 0, dy = 0) => { const X = (x + Math.cos(A0) * r) / L.W, Y = (L.y + Math.sin(A0) * r) / L.H; return onGlass(E, clamp(L.side > 0 ? X : 1 - X, .006, .994) + dx, Math.max(Y, .006) + dy, o); };
  const nor = (x, r, o) => { uv(x, r, wp[0]); uv(x, r, wp[1], wp[0].x < 0 ? .03 : -.03); uv(x, r, wp[2], 0, .04); o.copy(wp[1]).sub(wp[0]).cross(wp[2].sub(wp[0])).normalize(); return o.z < 0 ? o.negate() : o; };
  v.blades.forEach((B, i) => { const x = L.x[i], n = B.rubber.rings; for (let q = 0; q < n; q++) { const r = lerp(L.r0 * 1.5, L.R, q / (n - 1)); nor(x, r, ringN[q]); uv(x, r, ringP[q]); } B.rubber.lay(ringP, ringN); const mid = Math.round(n * .55); uv(x, 0, wp[2]).addScaledVector(ringN[0], .022); wp[3].copy(ringP[mid]).addScaledVector(ringN[mid], .02); link(B.arm, wp[2].clone(), wp[3], 1.15); B.cap.position.copy(wp[2]).addScaledVector(ringN[0], -.006); B.cap.quaternion.setFromUnitVectors(UP, ringN[0]); });
}
// a car with slits for a windscreen: a little blade before each, turning about its pin. No film, there is no glass
function slits(S, s, dt) {
  const on = s.wipe || S.k % 2 > 0; if (!on && S.set) return; S.set = !on; if (on && !((S.rest = (S.rest || 0) - dt) > 0 && s.wipe)) { const m = WIPE[+s.wipe] || WIPE[2], was = S.k; S.k += dt / m.t; if (Math.floor(S.k / 2) > Math.floor(was / 2) && (!s.wipe || m.rest)) { S.k = 0; S.rest = m.rest; } }
  q.setFromAxisAngle(S.ax, -1.35 * Math.cos(S.k * PI)); for (const o of S.l) { a.copy(S.at); if (o.name === 'sweepR') a.x = -a.x; o.quaternion.copy(q); o.position.copy(a).sub(b.copy(a).applyQuaternion(q)); }
}
function wiping(v, c, r, dt) {                                         // two blades that turn together, up towards the driver's side and back. What lies outside their fans stays until it rains or somebody dries it
  const s = c.state, F = v.film, w = s.screen, g = v.pane.geometry, U = F.u, on = s.wipe || v.sweep % 2 > 0, was = v.sweep; if (F.geometry !== g) F.geometry = g;
  const ver = g.uuid + g.attributes.position.version, fresh = v.ver !== ver && !(v.rows && c.bending); if (fresh) { v.ver = ver; v.rows = edges(g); const E = v.rows; if (E) { let W = 0; for (let i = 0; i < ROW; i++) W += E[1][i].distanceTo(E[1][i + 1]); const L = v.fan = fans(W / .98, (E[0][12].distanceTo(E[1][12]) + E[1][12].distanceTo(E[2][12])) / (EDGE[2] - EDGE[0]), v.right); U.uSize.value.set(L.W, L.H); U.uFan.value.set(...L.x, L.y, L.R); U.uArc.value.set(L.a0, L.a1, L.r0, L.side); U.uOdd.value = c.id % 17 * 1.37; } }
  if (on && !((v.rest = (v.rest || 0) - dt) > 0 && s.wipe)) { const m = WIPE[+s.wipe] || WIPE[2]; v.sweep += dt / m.t; if (Math.floor(v.sweep / 2) > Math.floor(was / 2) && (!s.wipe || m.rest)) { v.sweep = 0; v.rest = m.rest; } } const at = q => .5 - .5 * Math.cos(q * PI), k = at(v.sweep), k0 = at(was), n = F.dirt.length;
  if (w) {
    const up = (r.grime || 0) * dt, rain = r.roofed ? 0 : clamp(G.weather?.rain || 0); if (on) { const lo = Math.min(k, k0) * (n - 1) - 1, hi = Math.max(k, k0) * (n - 1) + 1; for (let i = 0; i < n; i++) F.dirt[i] = i >= lo && i <= hi ? 0 : clamp(F.dirt[i] + up); F.rest = clamp(F.rest + up - (w.k !== 'rain' ? rain * .1 * dt : 0)); } else { for (let i = 0; i < n; i++) F.dirt[i] = damp(F.dirt[i], w.d, 3, dt); F.rest = Math.max(w.d, F.rest + Math.min(0, w.d - (F.last ?? w.d)) - (w.k === 'rain' && !rain ? .12 : 0) * dt); } F.last = w.d;
    KINDS.forEach((q, i) => U.uKind.value.setComponent(i, F.seen ? damp(U.uKind.value.getComponent(i), w.k === q ? 1 : 0, 2.5, dt) : w.k === q ? 1 : 0)); if (w.k !== 'mud' && (w.m || 0) > .02) U.uKind.value.z = Math.max(U.uKind.value.z, Math.min(1, w.m * 25)); U.uSplat.value = damp(U.uSplat.value, w.k === 'mud' ? 1 : clamp((w.m || 0) * 1.15), 3, dt); const v0 = r.kmh / 3.6; U.uRun.value += dt * rain * (v0 > 14 ? -Math.min(1.6, (v0 - 14) * .07) : .35);      // drops run down, and up when the wind takes them
  }
  let top = F.rest; for (let i = 0; i < n; i += 3) top = Math.max(top, F.dirt[i]); F.visible = F.seen = top > .02; F.turn = Math.floor(v.sweep) + (F.turns = (F.turns || 0) + (v.sweep < was ? 2 : 0)) & 255; if (F.visible) { if (U.uKind.value.x > .01) lens.want = 2; U.uRest.value = F.rest; let diff = false; for (let i = 0; i < n; i++) { const q = Math.round(F.dirt[i] * 255); if (q !== F.bytes[i * 2]) { F.bytes[i * 2] = q; diff = true; } if (!q && F.bytes[i * 2 + 1] !== F.turn) { F.bytes[i * 2 + 1] = F.turn; diff = true; } } if (diff) F.tex.needsUpdate = true;
    const f = G.scene.fog?.color; if (f) { const l = Math.max(f.r, f.g, f.b, .02); hue.setRGB(f.r / l, f.g / l, f.b / l).multiply(DUSTY).multiplyScalar(1.12); U.uDust.value.copy(DUSTY).lerp(hue, .5); } }      // dust has something of the air it came with
  if (v.rows && v.fan && (on || fresh || was !== v.sweep)) layBlades(v, k);
}
const GLOVE = {}; let gloves = null, belts = [];
function glove(slot, pose, parent, at, quat) { gloves ||= {}; const k = slot + pose; let m = gloves[k]; if (!m) { m = gloves[k] = A.hand(pose, slot === 'R' ? 1 : -1); } if (m.parent !== parent) parent.add(m); m.visible = true; m.position.copy(at); m.quaternion.copy(quat); return m; }
const gaze = (fwd, up, o) => { const m = GLOVE.m ||= new T.Matrix4(), z = GLOVE.z ||= V(), x = GLOVE.x ||= V(), y = GLOVE.y ||= V(); z.copy(fwd).normalize().negate(); x.crossVectors(up, z).normalize(); y.crossVectors(z, x); m.makeBasis(x, y, z); return o.setFromRotationMatrix(m); };
const link = (m, p0, p1, r = 1) => { a.copy(p1).sub(p0); const l = a.length() || .001; m.position.copy(p0).addScaledVector(a, .5); m.quaternion.setFromUnitVectors(UP, a.divideScalar(l)); m.scale.set(r, l, r); };
const tubeG = new T.CylinderGeometry(1, 1, 1, 6), cloth = new T.MeshStandardMaterial({ color: '#8f8a5a', roughness: .9 }), twine = new T.MeshStandardMaterial({ color: '#e6dcc0', roughness: .9 }), ghostly = m => { m.userData.ghost = true; m.raycast = () => {}; return m; };

function dress(e, r, f) {
  const g = new T.Group(), v = { g, toys: [] }; g.userData.pax = true; e.mesh.add(g); const face = Q().setFromAxisAngle(UP, PI);
  v.strap = A.strap(); v.strap.quaternion.copy(face).multiply(q.setFromAxisAngle(a.set(1, 0, 0), -(G.cars?.[e.state.body]?.helm?.tilt ?? .4) * .5)); v.strap.position.copy(f.steer); v.brick = A.brick(); const pd = find(e, o => o.name === 'pedal:gas'); if (pd) v.brick.position.copy(inCar(e, pd)).add(a.set(0, -.02, -.07)); else v.brick.position.set(f.steer.x - .12, f.steer.y - .5, f.steer.z + .1); v.brick.rotation.x = .5; g.add(v.strap, v.brick);
  const W0 = G.cars[e.state.body]?.slits; if (W0) { v.slits = { at: V(...W0.at), ax: V(...W0.axis), l: [], k: 0 }; e.mesh.traverse(o => { if (o.isMesh && /^sweep[LR]$/.test(o.name)) { o.castShadow = false; v.slits.l.push(o); } }); }
  v.pane = find(e, o => o.name === 'windscreen'); if (v.pane) { v.film = makeFilm(); v.film.geometry = v.pane.geometry; v.right = f.steer.x > 0; v.blades = [0, 1].map(() => ({ rubber: blade(MAT.matte), arm: A.wiper(), cap: A.wiper(true) })); v.pane.add(v.film, ...v.blades.flatMap(b => [b.rubber, b.arm, b.cap])); v.sweep = 0; }
  if (f.tb) for (const [i, k] of ['marble', 'nut', 'cube', 'snail'].entries()) { if (hash(e.id, i, 5) < .22) continue; const m = A.toy(k), [x0, x1, z0, z1, y] = f.tb; g.add(m); m.traverse(o => { if (o.isMesh) o.userData.zone = 'toy'; }); v.toys.push({ m, k, x: lerp(x0, x1, .15 + .7 * hash(e.id, i)), z: lerp(z0, z1, k === 'snail' ? .55 : .3 + .4 * hash(e.id, i, 2)), y: 0, vx: 0, vz: 0, vy: 0, spin: Q(), nod: 0, vn: 0 }); }
  v.fix = {}; v.stream = ghostly(new T.Mesh(tubeG, new T.MeshStandardMaterial({ transparent: true, opacity: .8, roughness: .15 }))); g.add(v.stream); if (!f.native) { v.filler = A.filler(); gaze(V().copy(f.fn).negate(), UP, v.filler.quaternion); v.filler.position.copy(f.filler); g.add(v.filler); } v.stain = ghostly(new T.Mesh(new T.CircleGeometry(1, 14), new T.MeshStandardMaterial({ transparent: true, opacity: .5, roughness: .1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 }))); v.stain.position.copy(f.filler).addScaledVector(f.fn, .008).add(a.set(0, -.14, 0)); gaze(V().copy(f.fn).setY(0).negate(), UP, v.stain.quaternion); g.add(v.stain);
  return v;
}
function toys(v, f, r, dt) {
  const [x0, x1, z0, z1, y] = f.tb, gx = -(r.acc.x + r.up.x * GR), gz = -(r.acc.z + r.up.z * GR), N = r.up.y * GR + r.acc.y; for (const t of v.toys) {
    const m = t.m, low = m.low ?? m.r; if (t.k === 'snail') { t.vn += (-t.nod * 90 - t.vn * 1.6 + (gz + (N - GR) * .8) * 2.2) * dt; t.nod = clamp(t.nod + t.vn * dt, -1, 1); m.head.rotation.x = t.nod * .8; t.vs = (t.vs || 0) + (-(t.sw || 0) * 70 - (t.vs || 0) * 1.4 + gx * 2) * dt; t.sw = clamp((t.sw || 0) + t.vs * dt, -1, 1); m.head.rotation.z = -t.sw * .8; m.position.set(t.x, y, t.z); m.rotation.y = PI + .4; continue; }
    const g = Math.hypot(gx, gz), sp = Math.hypot(t.vx, t.vz), mu = m.roll * .055 * Math.max(0, N); if (sp < .02 && g < mu) { t.vx = t.vz = 0; } else { t.vx += gx * dt; t.vz += gz * dt; const s1 = Math.hypot(t.vx, t.vz), cut = Math.min(s1, mu * dt); if (s1) { t.vx -= t.vx / s1 * cut; t.vz -= t.vz / s1 * cut; } }
    t.vy -= Math.max(2, N) * dt; if (N < 0) t.vy += -N * dt * 1.5; t.y = clamp(t.y + t.vy * dt, 0, .12); if (t.y <= 0) { if (t.vy < -.35) { t.vy *= -.35; G.sfx.play('tink', G.me.eye, .18, 1.3); } else t.vy = 0; } if (r.bump > 1 && t.y <= 0) t.vy = r.bump * .25;
    t.x += t.vx * dt; t.z += t.vz * dt; for (const [k, lo, hi, vk] of [['x', x0, x1, 'vx'], ['z', z0, z1, 'vz']]) if (t[k] < lo || t[k] > hi) { t[k] = clamp(t[k], lo, hi); const w = Math.abs(t[vk]); t[vk] *= -.38; if (w > .25) G.sfx.play(t.k === 'marble' ? 'glass' : 'tink', G.me.eye, Math.min(.5, w * .3), 1 + Math.random() * .3); }
    for (const o of v.toys) if (o !== t) { const dx = t.x - o.x, dz = t.z - o.z, l = Math.hypot(dx, dz), R = m.r + o.m.r; if (l < R && l > 1e-4) { const k = (R - l) / l; t.x += dx * k; t.z += dz * k; const vn = (t.vx * dx + t.vz * dz) / l; if (vn < 0) { t.vx -= 1.3 * vn * dx / l; t.vz -= 1.3 * vn * dz / l; if (o.k !== 'snail') { o.vx += .6 * vn * dx / l; o.vz += .6 * vn * dz / l; } else o.vn += vn * 3; } } }
    if (sp > .005) { q.setFromAxisAngle(a.set(t.vz, 0, -t.vx).normalize(), sp / m.r * dt); if (t.k !== 'nut') t.spin.premultiply(q); } if (t.k === 'nut') t.spin.premultiply(q.setFromAxisAngle(UP, t.vx * dt * 20)); m.quaternion.copy(t.spin); if (t.k === 'cube' && sp < .05) { const u = V(0, 1, 0).applyQuaternion(iq.copy(t.spin).invert()), n = V(Math.abs(u.x) > .7 ? Math.sign(u.x) : 0, Math.abs(u.y) > .7 ? Math.sign(u.y) : 0, Math.abs(u.z) > .7 ? Math.sign(u.z) : 0); if (n.lengthSq() !== 1) n.set(0, 1, 0); n.applyQuaternion(t.spin); q.setFromUnitVectors(n, UP); t.spin.premultiply(Q().slerp(q, 1 - Math.exp(-18 * dt))); } m.position.set(t.x, y + low + t.y, t.z);
  }
}
const sputs = new Map();                                               // can kind -> where its liquid leaves
function spout(can) { if (can.def.spout) return V(...can.def.spout); if (sputs.has(can.kind)) return sputs.get(can.kind); const B = new T.Box3(), w = can.mesh.parent, p = can.mesh.position.clone(), r = can.mesh.quaternion.clone(); w?.remove(can.mesh); can.mesh.position.set(0, 0, 0); can.mesh.quaternion.identity(); can.mesh.updateMatrixWorld(true); B.setFromObject(can.mesh); w?.add(can.mesh); can.mesh.position.copy(p); can.mesh.quaternion.copy(r); const S = B.getSize(V()), o = S.x > S.z ? V(B.max.x * .92, B.max.y * .97, 0) : V(0, B.max.y * .97, B.max.z * .92); sputs.set(can.kind, o); return o; }
function pouring(e, r, f, v, dt) {
  const u = e.state.pour, can = u && get(u.can); v.stream.visible = false; const mine = u && me.job?.k === 'pour' && u.by === G.me.id, j = mine ? me.job : null; v.tilt = u ? j ? j.tilt : damp(v.tilt || 0, 1.4, 2, dt) : 0; if (!u || !can?.mount) return; const jit = me.jit || [0, 0], F = V().copy(f.filler), S = V().copy(F).addScaledVector(f.fn, .075).add(a.set(0, .06, 0)); if (j) S.add(a.set(0, j.o.y + jit[1], j.o.z + jit[0])); else { const n = wob(G.time, 3); S.add(a.set(0, n[1] * .03, n[0] * .03)); }
  const sp = spout(can), h = V(sp.x, 0, sp.z), side = Math.sign(f.filler.x) || 1, inwards = V(-side, 0, 0), turn = h.lengthSq() > 1e-4 ? Q().setFromUnitVectors(h.normalize(), inwards) : Q(), R = Q().setFromAxisAngle(V().crossVectors(UP, inwards), v.tilt).multiply(turn); can.mesh.quaternion.copy(R); can.mesh.position.copy(S).sub(a.copy(sp).applyQuaternion(R)); can.mount.pos = can.mesh.position.toArray(); can.mount.rot = R.toArray();
  if (v.tilt > .4 && fluid().total(can.state.tank) > .01) { const ok = j ? me.pourOk : true, end = ok ? F.addScaledVector(f.fn, .01) : V(S.x - side * .03, F.y - .4, S.z - Math.min(.35, r.kmh * .004)); v.stream.visible = true; v.stream.material.color.set(colorOf(can.state.tank)); link(v.stream, S, end, ok ? .0085 : .006 + Math.random() * .006); if (!ok) { v.stained = Math.min(1, (v.stained || 0) + dt * .5); v.stain.material.color.copy(v.stream.material.color).multiplyScalar(.6); } }
}
function props(e, r, f, v, dt) {                                       // the thing under the dash, only while something is broken
  const k = broken(e), type = k && FIX[k], held = k && e.state.hold?.[k]; for (const n in v.fix) v.fix[n].visible = n === type; if (!type) return; let m = v.fix[type]; if (!m) { m = v.fix[type] = type === 'hose' ? A.hoseLoop() : type === 'cable' ? A.cable() : A.crank(); m.position.copy(f.fix); m.quaternion.setFromAxisAngle(UP, PI); v.g.add(m); if (type === 'hose') { m.jet = []; for (let i = 0; i < 6; i++) { const d = ghostly(new T.Mesh(new T.SphereGeometry(.008, 6, 5), new T.MeshStandardMaterial({ color: '#a7d4c8', roughness: .1, transparent: true, opacity: .8 }))); m.add(d); m.jet.push(d); } } if (type === 'cable') { m.bolt = ghostly(new T.Mesh(new T.IcosahedronGeometry(.014, 0), new T.MeshBasicMaterial({ color: '#bfe6ff', toneMapped: false }))); m.add(m.bolt); } }
  const mine = me.job?.k === 'fix', stop = held && !held.off; if (type === 'hose') { const h = me.hole || V(.03, .01, 0); m.hole.position.set(-h.x, -.072 + h.y, .058); m.jet.forEach((d, i) => { const t = (G.time * 3 + i / 6) % 1, n = stop ? .12 : 1; d.visible = !stop || i < 2; d.position.copy(m.hole.position).add(a.set(Math.sin(i * 9) * .09 * t * n, (.12 * t - .5 * t * t) * n, .28 * t * n)); d.scale.setScalar(1.2 - t * .6); }); }
  if (type === 'cable') { m.children[0].position.x = stop ? 0 : .012 + Math.sin(G.time * 7) * .004; m.children[0].rotation.z = stop ? 0 : .22 + Math.sin(G.time * 5) * .06; m.bolt.visible = !stop && Math.sin(G.time * 31) + Math.sin(G.time * 7.3) > 1.1; m.bolt.position.set(-.012, 0, .035); m.bolt.scale.setScalar(.5 + Math.random()); } if (type === 'crank') m.arm.rotation.z = mine ? (me.crank || 0) : held ? G.time * 8 : m.arm.rotation.z; if (type === 'crank' && mine) m.arm.rotation.z = -me.crank * Math.sign(me.job.dir || 1);
}
function flames(e, f, v) { const n = e.state.fire || 0; if (n && !v.fire) { v.fire = new T.Group(); const g = A.flame(); for (let i = 0; i < 6; i++) v.fire.add(ghostly(new T.Mesh(g, MATF))); v.fire.position.copy(f.filler); v.g.add(v.fire); } if (!v.fire) return; v.fire.visible = n > 0; if (n > 0) v.fire.children.forEach((m, i) => { const t = G.time * 11 + i * 2.1; m.position.set(Math.sign(f.filler.x) * .03 + Math.sin(t) * .02, -.18 + (i % 3) * .06, (i - 2.5) * .1 - .04); m.scale.set(1 + .3 * Math.sin(t * 1.3), Math.min(1, n / 2) * (1.2 + .5 * Math.sin(t * 1.9)), 1 + .3 * Math.cos(t)); m.rotation.x = -.5; }); }
const MATF = new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false, transparent: true, opacity: .85, blending: T.AdditiveBlending, depthWrite: false });

function myHands(p, e, s, f, dt) {
  const t = G.time, tired = smooth(.3, 0, me.arms) * .012, out = outward(p, s), side = Math.sign(p.lean) || 1, j = me.job, sh = V((Math.random() - .5) * tired * 2, (Math.random() - .5) * tired, (Math.random() - .5) * tired * 2), g = e.mesh, r = rt(e);
  if (j?.k === 'fix') { const at = V().copy(f.fix), on = j.type === 'hose' ? a.set(j.o.x, -.072 + j.o.y, -.078) : j.type === 'cable' ? a.set(.02, .0, -.05) : a.set(-Math.sin(m0(e)) * .072, Math.cos(m0(e)) * .072, -.1); at.add(on); if (j.type === 'hose') at.y += .02; glove('R', j.type === 'hose' ? 'point' : 'grip', g, at.add(b.set(0, -.02, -.1)), gaze(V(0, .15, 1), UP, q)); return; }
  if (j?.k === 'volume') { glove('R', 'grip', j.r.mesh, V(.02, -.03, .15), Q().setFromAxisAngle(a.set(0, 0, 1), 1 - j.r.state.vol * 2)); return; }
  if (j?.k === 'dial') { const m = j.r.mesh; glove('R', 'grip', m, V(.09, -.03, .15), Q().setFromAxisAngle(a.set(0, 0, 1), -j.r.state.dial * .05)); return; }
  if (j?.k === 'pour') { if (!e.state.cap) glove('R', 'grip', g, V().copy(f.filler).addScaledVector(f.fn, .15), gaze(V().copy(f.fn).negate(), V(0, Math.cos(j.cap * 5), Math.sin(j.cap * 5)), q)); }
  if (me.open > 0) { a.copy(p.dir).multiplyScalar(.95).add(p.eye); glove('R', 'open', G.scene, a.clone(), Q().copy(p.camq).multiply(q2.setFromEuler(eu.set(.55, 0, -.3)))); }
  if (s.roof) { const Z = zone(e, s.z); if (me.gripping && Z) for (const [n, x] of [['L', .22], ['R', -.22]]) { const c0 = V(s.at[0] + Math.sin(p.yaw) * .45 + Math.cos(p.yaw) * x, 0, s.at[2] + Math.cos(p.yaw) * .45 - Math.sin(p.yaw) * x); c0.y = Z.y(clamp(c0.x, Z.b[0], Z.b[1]), clamp(c0.z, Z.b[2], Z.b[3])) + .045; glove(n, 'grip', g, c0.add(sh), gaze(V(Math.sin(p.yaw), -.15, Math.cos(p.yaw)), UP, q)); } return; }
  if (out > .3) { const k = clamp((out - .3) * 3), x = side * (f.w - .02 - (1 - k) * .15); glove(side > 0 ? 'R' : 'L', 'grip', g, V(x - side * .05, f.sill + .035, s.at[2] + .26).add(sh), gaze(V(side, -.12, .15), UP, q)); }
}
const m0 = e => rt(e).vis?.fix.crank?.arm.rotation.z || 0;

system({ name: 'paxLate', order: 11, frame(dt) {
  eaten.clear(); const p = G.me; if (!p) return; const e = rideOf(p), cam = G.camera; if (gloves) for (const k in gloves) gloves[k].visible = false; if (!p.camq) return;
  if (me.kick > 0 || me.spin > 0) { const k = me.kick * me.kick; cam.rotateZ((Math.random() - .5) * .07 * k + Math.sin(me.spin * PI) * 2.2 * me.spin); cam.rotateX((Math.random() - .5) * .05 * k); }
  if (e) { const s = seatOf(p, e); if (s) { const n = smooth(.28, 0, me.arms) * (outward(p, s) > .3 || s.roof ? 1 : 0); if (n) { cam.rotateZ(Math.sin(G.time * 41) * .006 * n); cam.position.y += Math.sin(G.time * 53) * .003 * n; } if (!G.chase) myHands(p, e, s, fit(e), dt); } }
  for (const [id, r] of cars) { const c = get(id); if (!c) continue; const l = c.p.distanceToSquared(p.pos), inside = c === e; if (!r.vis && (inside || l < 60) && r.fit) { fitGlass(c, r.fit); r.vis = dress(c, r, r.fit); } const v = r.vis; if (!v) continue; v.g.visible = l < 900; if (!v.g.visible) continue; const s = c.state, f = r.fit;
    v.strap.visible = !!s.strap; v.brick.visible = !!s.strap && !s.strap.fell; if (v.pane?.visible) wiping(v, c, r, dt); if (v.slits) slits(v.slits, s, dt);
    if (v.toys.length && l < 36) toys(v, f, r, Math.min(dt, .033)); if (v.filler) { const o = s.cap ? 1 : inside && me.job?.k === 'pour' ? me.cap || 0 : 0; v.filler.cap.rotation.z = -o * 9; v.filler.cap.position.set(0, s.cap ? -.09 : 0, s.cap ? .02 : o * .012); v.filler.cap.rotation.x = s.cap ? .9 : 0; } v.stained = Math.max(0, (v.stained || 0) - dt * .03); v.stain.visible = v.stained > .03; v.stain.scale.set(.09 + v.stained * .05, .05 + v.stained * .2, 1); v.stain.material.opacity = Math.min(.6, v.stained); pouring(c, r, f, v, dt); props(c, r, f, v, dt); flames(c, f, v);
    const B = s.belts || {}; let n = 0; v.belts ||= []; for (const k in B) { const h = G.players.get(B[k]), t = [...G.players.values()].find(o => String(o.id) === k); if (!h?.seat || !t?.seat || t.seat.to !== c.id || h.seat.to !== c.id) continue; const m = v.belts[n] ||= v.g.add(ghostly(new T.Mesh(tubeG, cloth))) && v.g.children[v.g.children.length - 1]; m.visible = true; const x = eyeIn(h, c, V()), y = eyeIn(t, c, V()); x.y -= .42; x.z += .2; y.y -= .55; link(m, x, y, .016); n++; } for (; n < v.belts.length; n++) v.belts[n].visible = false; }
  for (const o of G.ents.values()) { if (o.kind === 'tinRadio' && o.mesh.ui) { const u = o.mesh.ui, s = o.state, on = s.on, near = o === ears; u.needle.position.x = A.dialX(s.dial) + (on && near ? (Math.random() - .5) * .0012 * (1 - (G.signal?.q || 0)) : 0); u.dial.rotation.z = -s.dial / 25 * TAU; u.vol.rotation.z = -s.vol * 4.6 + 2.3; u.lit.material.color.setScalar(on ? .75 + .45 * (near ? G.signal?.q || 0 : 0) : .22); } else if (o.kind === 'handArm') armLives(o, dt); }
  listen(p, dt);
} });
function armLives(e, dt) {
  const s = e.state, m = e.mesh, u = m.ui, me0 = G.me.pos, dz = e.p.z - me0.z, l = Math.abs(dz), t = G.time + e.id; m.k = damp(m.k ?? 0, s.broke ? 1 : s.fold ? 0 : l < 330 ? 1 : 0, s.broke ? 9 : 2.2, dt); const top = s.h + .3 - .37, w = Math.sin(t * 1.7) * .03 * m.k, b0 = u.body.children[0]; b0.scale.y = top / .9; u.top.position.y = top; m.wave = Math.max(0, (m.wave ?? 0) - dt * .8); if (s.got === 1 && !m.was) m.wave = 1; if (s.got && !m.was) m.was = 1;
  if (s.broke) { u.arm.rotation.z = damp(u.arm.rotation.z, 1.15, 5, dt); u.fore.rotation.z = damp(u.fore.rotation.z, .5, 5, dt); u.claw.rotation.z = -.6; u.body.rotation.z = damp(u.body.rotation.z, .16, 4, dt); u.lamp.material.color.setScalar(Math.sin(t * 23) > .92 ? 1 : .06); }
  else { const up = m.wave > 0 ? Math.sin(m.wave * 18) * .35 * m.wave : 0; u.arm.rotation.z = lerp(-1.42, -.2, m.k) + w - (m.wave > 0 ? .9 * m.wave : 0); u.fore.rotation.z = lerp(2.5, .45, m.k) + up; u.claw.rotation.z = -(u.arm.rotation.z + u.fore.rotation.z) + w * 2; const pulse = Math.max(.12, Math.sin(t * 4.2) ** 4 * (l < 330 || s.fold ? 1 : .4)); u.lamp.material.color.set('#ffb52e').multiplyScalar(s.got ? .15 : .25 + pulse * 1.5); u.hat.rotation.set(m.wave * .5, t * .1, 0); }
  u.box.visible = !s.got && !s.broke;
}
