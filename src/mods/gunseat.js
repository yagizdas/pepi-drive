// Guns on a car. Two ways, both built with what one finds:
//   a gunner's seat (RIGS.gunseat, welded on like any seat; it also works on bare ground): any gun goes onto its arms, whoever sits in it aims with the eyes and fires with the mouse.
//   the turret of the Weevil (cardata.js: TURRETS, gunner): brings a heavy machine gun of its own that stays on it. Whoever sits in the seat under it is up in it.
//   a gun welded to the bodywork points where it was put; the driver fires all of them with G.
// Bullets come out of the satchel of whoever fires. guns.js asks G.gunseat.of(player) which gun he has under his hands. Slot 'gun' on the seat.
import * as T from 'three';
import { G, STEP, system, on, emit, get, is, spawn, mount, unmount, touch, act } from '../core.js';
import { drop, grab, seated } from '../player.js';
import { input } from '../input.js';
import { damp, clamp } from '../lib.js';
import { EYE as EYE0 } from '../art/gunseat.js'; import { TURRET_EYE } from '../art/cars.js';

const V = (...a) => new T.Vector3(...a), a = V(), b = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), eu = new T.Euler(0, 0, 0, 'YXZ'), seats = new Set(), snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k), OUT = .40, LOW = .19, outOf = g => g.heavy ? .56 : OUT, holds = e => e?.kind === 'gunseat' || e?.kind === 'turret', eyeOf = s => s.kind === 'turret' ? TURRET_EYE : EYE0;
on('spawn', e => { if (holds(e)) seats.add(e); if (e.mount?.slot === 'gun') note(e, get(e.mount.to)); }); on('mount', (e, to, slot) => { if (slot === 'gun') note(e, to); }); on('unmount', (e, to, slot) => { if (slot === 'gun' && to) { to.gun = null; e.mesh.visible = true; } });
on('remove', e => { if (holds(e)) seats.delete(e); if (e.mount?.slot === 'gun') { const s = get(e.mount.to); if (s) s.gun = null; } });
const note = (e, to) => { if (to) to.gun = e; }, gunIn = s => s?.gun && !s.gun.gone && s.gun.mount?.to === s.id ? s.gun : null;
// the seat this player sits in: welded to a car (a rider in 'weld:<id>') or standing on its own
function seatOf(p) { const c = p?.seat && get(p.seat.to); if (!c) return null; if (c.kind === 'gunseat') return c; if (c.def.parts && G.cars[c.state.body]?.gunner?.i === p.seat.i) return c.rt?.slots.turret || null; const r = c.state.riders?.find(o => o?.id === p.id), s = r?.z?.startsWith?.('weld:') && get(+r.z.slice(5)); return s?.kind === 'gunseat' ? s : null; }
function of(p) { if (!p || p.dead) return null; const h = p.held && get(p.held); if (h) return h.def.gun ? h : null; return gunIn(seatOf(p)); }
const gunner = s => { for (const p of G.players.values()) if (!p.dead && seatOf(p) === s) return p; return null; }, carOf = e => { while (e?.mount) e = get(e.mount.to); return e?.def.parts ? e : null; };

/* ---------- hands ---------- */
let satIn = 0, satT = 0; const lose = (list, key) => { for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === key) list.splice(i, 1); }, REACH = 2.9;
(G.handy ||= []).push((p, L, held, list) => {
  const s = seatOf(p), g = gunIn(s); if (!s) satIn = 0;
  if (s && !held) { if (!g) return; const n = G.pockets?.bag(p)?.state.ammo[g.def.gun.ammo] || 0; lose(list, 'KeyE'); lose(list, 'Mouse0'); lose(list, 'Mouse2'); if (satIn !== s.id) { satIn = s.id; satT = G.time; } if (G.time - satT > 4 || p.aimK > .2) for (const k of list) if (k.key === 'KeyF') { k.icon = null; k.text = undefined; }      // nothing in front of the sights
    list.push({ id: 'none', key: 'Mouse0', icon: null, run() {} }, { id: 'none', key: 'Mouse2', icon: null, run() {} }); if (!g.state.re && g.state.ammo < g.def.gun.cap && n && !list.some(k => k.key === 'KeyR')) list.push({ id: 'reload', key: 'KeyR', icon: g.state.ammo <= g.def.gun.cap / 3 ? 'turn' : null, text: 'Reload', e: g, run: () => act(g, 'reload') }); return; }
  if (!p.seat && L?.e && L.d < REACH) { const at = L.e.kind === 'gunseat' ? L.e : L.e.mount?.slot === 'gun' ? get(L.e.mount.to) : null; if (at && held?.def.gun && !gunIn(at)) { lose(list, 'KeyE'); list.push({ key: 'KeyE', icon: 'hand', text: 'Put it on', hold: .5, id: 'gunseat', e: held, run: () => act(G.pockets.bag(p), 'gunseat', { to: at.id }) }); return; } if (at?.kind === 'gunseat' && !held && L.e === gunIn(at)) { lose(list, 'KeyE'); list.push({ key: 'KeyE', icon: 'hand', text: 'Take it off', hold: .4, id: 'gunseat', e: L.e, run: () => act(G.pockets.bag(p), 'gunseat', { off: at.id }) }); return; } }
  const car = p.seat?.i === 0 && !held ? get(p.seat.to) : null; if (car?.def.parts && guns(car).length && !list.some(k => k.key === 'KeyG')) list.push({ key: 'KeyG', icon: 'wrench', text: 'Fire', id: 'none', e: car, run() {} });
});
const guns = car => (car.rt?.slots ? G.rig?.of(car).guns : null) || [];
on('ready', () => {
  G.bagActs.gunseat = (p, k) => { if (!k || p.dead || p.seat) return; const s = get(k.to ?? k.off); if (s?.kind !== 'gunseat' || s.mesh.getWorldPosition(a).distanceTo(p.eye) > 5) return; if (k.off !== undefined) { const g = gunIn(s); if (!g || p.held || gunner(s)) return; unmount(g, [0, 0, 0]); touch(g); snd('part_off', p.eye, .5, 1.4); grab(p, g); return; } const e = get(p.held); if (!e?.def.gun || gunIn(s)) return; drop(p); hang(s, e); snd('latch', p.eye, .8, .9); snd('gun_load', p.eye, .5, .9); };
  G.bagActs.volley = (p, on1) => { const c = p.seat?.i === 0 ? get(p.seat.to) : null; if (!c?.def.parts || p.dead) return; c.volley = on1 ? { p: p.id, t: G.time } : null; if (on1) c.volleyed = 1; };
});
function hang(s, e) { const [pos, rot] = rest(e, s); mount(e, s, 'gun', pos, rot); note(e, s); }
const rest = (e, s) => { const P = [0, eyeOf(s) - LOW - e.def.gun.muzzle[1] * .5, outOf(e.def.gun)]; return [P, [0, 1, 0, 0]]; };

// a new turret brings its gun, once (on the host)
system({ name: 'turrets', order: 39.6, fixed() { if (!G.host) return; for (const s of seats) if (s.kind === 'turret' && !s.gone && !s.state.armed) { s.state.armed = 1; touch(s); const g = spawn('heavygun', { pos: [s.p.x, s.p.y + .3, s.p.z], state: { ammo: 60 } }); hang(s, g); } } });

/* ---------- the driver's guns: held down, all fire as fast as each of them can ---------- */
let mine = 0, sent = 0;
system({ name: 'volley', order: 6.1, frame() {
  const p = G.me, c = p?.seat?.i === 0 && !p.held && !p.dead && !input.owner && get(p.seat.to), on1 = c && c.def.parts && input.held('KeyG') && guns(c).length ? 1 : 0; if (on1 === mine && !(on1 && G.time - sent > .4)) return; mine = on1; sent = G.time; const B = p && G.pockets?.bag(p); if (B) act(B, 'volley', on1);
} });
system({ name: 'volleys', order: 39.7, fixed() {
  if (!G.host) return; for (const c of G.vehicles?.cars || []) { const v = c.volley; if (!v) continue; const p = G.players.get(v.p); if (!p || p.dead || p.seat?.to !== c.id || p.seat.i !== 0 || G.time - v.t > 1) { c.volley = null; continue; }
    for (const I of guns(c)) { const e = I.e, g = e.def.gun; if (G.time < (e.next || 0) || !(e.state.ammo > 0) && e.reT || !g.auto && !c.volleyed) continue; b.set(0, 0, -1).applyQuaternion(I.R).applyQuaternion(c.q).normalize(); a.set(...g.muzzle).applyQuaternion(I.R).add(I.at).applyQuaternion(c.q).add(c.p); G.guns.bolted(e, p, a.clone(), b.clone()); } c.volleyed = 0; if (!v.semi || G.time - v.semi > .35) { v.semi = G.time; c.volleyed = 1; } }
} });

/* ---------- how it stands: with the eyes of whoever sits in it, else the barrel hangs a little ---------- */
function pose(s, dt) {
  const w = s.swivel ||= s.mesh.getObjectByName('swivel'), arms = s.arms ||= s.mesh.getObjectByName('arms'); if (!w || !arms) return; const g = gunIn(s), p = gunner(s); const EYE = eyeOf(s), tur = s.kind === 'turret'; let yaw = 0, pitch = tur ? -.04 : .22, k = 0; const P = s.poseNow ||= { yaw: 0, pitch: .22, dy: 0, kick: 0 };
  s.mesh.updateWorldMatrix(true, false); if (p?.eye) { s.mesh.getWorldQuaternion(q).invert(); a.copy(p.dir).applyQuaternion(q); yaw = Math.atan2(a.x, a.z); pitch = -Math.asin(clamp(a.y, -1, 1)); if (tur) pitch = clamp(pitch, -1.1, .34); k = p.aimK || 0; (s.inv ||= new T.Matrix4()).copy(s.mesh.matrixWorld).invert(); b.copy(p.eye).applyMatrix4(s.inv); P.yaw = yaw; P.pitch = pitch; P.dy = clamp(b.y - EYE, -.3, .3); } else { const d1 = Math.atan2(Math.sin(P.yaw), Math.cos(P.yaw)); P.yaw = tur ? d1 : damp(d1, 0, 1.6, dt); P.pitch = damp(P.pitch, pitch, 3, dt); P.dy = damp(P.dy, 0, 5, dt); }
  P.k = k; w.rotation.y = P.yaw; arms.rotation.x = P.pitch; arms.position.y = EYE + P.dy; if (!g?.mesh) return; const G1 = g.def.gun, me = p && p === G.me && !G.chase; if (me) P.kick = -(G.gunview?.z || 0) * .55; else { if (g.kSeen2 !== g.state.k) { g.kSeen2 = g.state.k; P.kick = .045; } P.kick = damp(P.kick, 0, 14, dt); }
  const drop1 = -(LOW + G1.muzzle[1] * .5) * (1 - k) - G1.sight * k, out = outOf(G1) - (G1.heavy ? .04 : .10) * k; g.mesh.position.set(0, drop1, out - P.kick).applyEuler(eu.set(P.pitch, P.yaw, 0)); g.mesh.position.y += EYE + P.dy; q2.setFromEuler(eu.set(P.pitch, P.yaw, 0)); const dip = g.dip = damp(g.dip || 0, g.state.re ? 1 : 0, 9, dt); g.mesh.quaternion.copy(q2).multiply(q.setFromEuler(eu.set(-dip * .28, Math.PI, dip * .35))); g.mesh.visible = !(me && G.scoped);
}
system({ name: 'gunseat.view', order: 60.45, frame(dt) { const eye = G.me?.eye; if (!eye) return; for (const s of seats) { if (s.gone || !s.mesh) { seats.delete(s); continue; } if (s.mesh.getWorldPosition(a).distanceToSquared(eye) > 10000) continue; pose(s, Math.min(dt, .05)); } } });
// boards over the empty ring
system({ name: 'turret.cover', order: 60.46, frame() { for (const c of G.vehicles?.cars || []) if (G.cars[c.state.body]?.gunner && c.mesh) { const on1 = !c.rt?.slots.turret, m = c.rt && (c.rt.cover?.parent ? c.rt.cover : c.rt.cover = c.mesh.getObjectByName('cover')); if (m?.parent) for (const o of m.parent.children) if (o.name === 'cover') o.visible = on1; } } });
G.gunseat = { holds, of, seatOf, gunIn, hang, guns, gunner };
