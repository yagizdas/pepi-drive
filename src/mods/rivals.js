// Rivals: somebody else is on this road, and wants what you carry. Their car is an ordinary car (spawnCar) with a driver that is not a player, so everything works on it: shot tyres, rams, welded plates, tow ropes.
// It comes from behind, draws level, slams into your side, and takes a crate off your car if it can. Shoot the driver or wreck the car: what is left is yours. Host drives; guests see a car and a figure in it.
import * as T from 'three';
import { G, STEP, define, spawn, remove, mount, unmount, system, on, emit, get, is, touch } from '../core.js';
import { TAU, PI, clamp, lerp, smooth } from '../lib.js';
import { CARS } from '../cardata.js';
import { makeRaider, EYE } from '../art/raider.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), q = new T.Quaternion(), rand = Math.random, gang = new Map(), snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k);
const carOf = p => { const e = p.seat && get(p.seat.to); return e?.def.parts && e.body ? e : null; }, absZ = e => e.p.z + G.origin.z, absX = e => e.p.x + G.origin.x, wrap = d => ((d + PI) % TAU + TAU) % TAU - PI;
define('raider', { tags: ['nograb', 'notug'], nosave: true, state: { hp: 55 }, model: () => makeRaider() });

/* what can be taken: goods strapped on, or lying in the boot */
const swag = car => { let best = null, bs = 0; for (const e of G.ents.values()) { const on1 = e.mount?.to === car.id && /^(load|boot:)/.test(e.mount.slot || '') || e.hang?.to === car && e.def.goods; if (!on1 || e.kind === 'body' || is(e, 'part')) continue; const n = (e.def.goods ? 100 : 10) + (e.def.mass || 1); if (n > bs) { bs = n; best = e; } } return best; };
const BODIES = [['mallow', 'engineBasso'], ['shiv', 'engineBasso'], ['muckle', 'engineBasso'], ['pantry', 'engineClatter']];
const fitting = (body, k) => G.partKinds.engine.includes(k) && (CARS[body].engine.size >= (k === 'engineBasso' ? 3 : 2)) ? k : undefined;
function come(o = {}) {                                                 // o: { near, back, body }
  const p = o.near || [...G.players.values()].find(p => !p.dead); if (!p) return null; const t = carOf(p) || p, z0 = (t.p || t.pos).z + G.origin.z, km = z0 / 1000, z = o.at ? o.at.z + G.origin.z : Math.max(30, z0 - (o.back ?? 170)), x = o.at ? o.at.x + G.origin.x : G.roadX(z), yaw = o.yaw ?? Math.atan2(G.roadX(z + 4) - G.roadX(z - 4), 8), [body, eng] = BODIES.find(b => b[0] === o.body) || BODIES[Math.floor(rand() * Math.min(BODIES.length, 2 + km / 6))], n = clamp(Math.floor(km / 9) + (rand() < .5 ? 1 : 0), 0, 3);
  const lx = x - G.origin.x, lz = z - G.origin.z, e = G.spawnCar(body, { pos: [lx, G.height(x, z) + .15, lz], yaw, paint: ['#2c2622', '#4a2a20', '#3a3a34'][Math.floor(rand() * 3)], wear: .45, parts: { engine: fitting(body, eng) }, fuel: 16, missing: ['hood', 'lampR', 'mirror'].filter(() => rand() < .5), state: { dirt: .06, rust: .3, weld: { n: Math.min(3, 1 + n), t: Math.min(2, n), l: Math.min(3, n), r: Math.min(3, n) } } });
  e.nosave = true; const s = e.state; s.on = s.key = !o.at; s.auto = true; s.gear = 2; s.park = false; s.lights = G.weather.night > .3; const v0 = o.at ? 0 : clamp(Math.abs(t.body?.linvel?.().z || 0) + 6, 14, 26); e.body.setLinvel({ x: Math.sin(yaw) * v0, y: 0, z: Math.cos(yaw) * v0 }, true); if (e.rt && !o.at) { e.rt.we = 260; for (const k in e.rt.wheels) e.rt.wheels[k].w = v0 / .33; e.rt.dirty = e.rt.undressed = true; } touch(e);
  const at = CARS[body].sit[0], d = spawn('raider', { pos: e.p.toArray() }); mount(d, e, 'crew', [at[0], at[1] - EYE * .74, at[2] - .10]); e.crew = d;
  gang.set(e.id, { e, d, t: 0, md: o.at ? 'wait' : 'chase', see: o.see ?? 26, then: o.then || 'away', side: rand() < .5 ? 1 : -1, mt: 0, stuck: 0, back: 0, hits: 0, want: o.want ?? 3, cmd: { bot: true, steer: 0, gas: 1, brake: 0, hand: 0 }, honk: 1.5 }); return e;
}
/* the driver's head: guns.js asks who else can be hit */
(G.marks ||= []).push(function* () { for (const r of gang.values()) if (!r.d.gone) { const c = CARS[r.e.state.body].sit[0]; a.set(c[0], c[1] - .06, c[2] - .02).applyQuaternion(r.e.q).add(r.e.p); yield { e: r.d, at: a, r: .36, car: r.e }; } });
function dead(r, why, dir) {                                            // out of the seat, one way or another
  const { e, d } = r; if (!gang.delete(e.id)) return; drop(r); e.nosave = false; e.state.horn = false; if (why !== 'shot' && why !== 'out') e.state.on = false; e.crew = null; touch(e); const c = CARS[e.state.body].sit[0], l = e.body?.linvel() || { x: 0, y: 0, z: 0 }, sd = Math.sign(c[0]) || 1; a.set(c[0] + sd * 1.1, c[1] - .3, c[2]).applyQuaternion(e.q).add(e.p); const at = a.clone(); if (!d.gone) remove(d);
  if (G.mobs?.spawn && e.body) { const m = G.mobs.spawn('dawdler', at, { armour: null }); if (m?.body) { m.body.setLinvel({ x: l.x * .8 + sd * 2, y: 2.5, z: l.z * .8 }, true); if (why === 'shot') emit('hit', m, 999, dir || V(0, 0, 1), null, null); } }
  const km = Math.max(0, absZ(e)) / 1000; if (G.items) { const gun = G.items.armed(rand, km + 6), box = G.items.boxed(rand, km + 6); spawn(gun, { pos: [at.x, at.y + .6, at.z], vel: [l.x * .6, 2, l.z * .6], state: { ammo: Math.ceil(G.defs[gun].gun.cap * .7) } }); spawn(box, { pos: [at.x + .3, at.y + .8, at.z], vel: [l.x * .6, 2.4, l.z * .6], state: { n: 8 + Math.floor(rand() * 10) } }); } emit('rivaldown', e, why);
}
function drop(r) { const o = r.loot; r.loot = null; if (o && !o.gone && o.mount?.to === r.e.id) { const l = r.e.body?.linvel() || { x: 0, y: 0, z: 0 }; unmount(o, [l.x * .7, 3, l.z * .7]); o.nosave = false; } }
on('hit', (e, n, dir, p) => { if (!G.host || e?.kind !== 'raider' || e.gone) return; const r = [...gang.values()].find(r => r.d === e); e.state.hp -= n; touch(e); snd('zombie_hit', r?.e.p || e.p, 1, .9); if (r && e.state.hp <= 0) { snd('zombie_die', r.e.p, 1, .9); dead(r, 'shot', dir); } });
on('unmount', (o, to, slot) => { if (slot === 'crew') return; for (const r of gang.values()) if (r.loot === o) r.loot = null; });
on('crash', (e, sp) => { const r = gang.get(e?.id); if (r && sp > 5) { r.hits += sp; if (sp > 8) { r.d.state.hp -= (sp - 7) * 3; if (r.d.state.hp <= 0) dead(r, 'crash'); } } });

function steal(r, car) {
  const o = swag(car); if (!o) return false; if (o.hang) G.bonds?.unhang(o); else unmount(o); const C = CARS[r.e.state.body], h = (o.def.shape?.[0]?.h || .5) / 2; o.state.strap = 0; mount(o, r.e, 'booty', [0, C.H + h * .9, C.bed ? (C.bed.z0 + C.bed.z1) / 2 : -.2]); o.nosave = true; r.loot = o; snd('part_rip', car.p, 1, 1.1); snd('mob_snicker', r.e.p, 1, .8); emit('noise', car.p.clone(), .5, null); return true;
}
function brain(r) {
  const { e, cmd } = r, s = e.state, v = e.rt?.v || 0, C = CARS[s.body]; r.t += STEP; r.mt += STEP; r.honk -= STEP; let best = null, bd = 1e9; for (const p of G.players.values()) if (!p.dead) { const c = carOf(p), at = c?.p || p.pos, d = Math.hypot(at.x - e.p.x, at.z - e.p.z); if (d < bd) { bd = d; best = { p, car: c, at }; } }
  // parked at somebody's house (mods/situations.js), until they see or hear you
  if (r.md === 'wait') { r.t = 0; if (!e.body || e.gone) return void gang.delete(e.id); for (const p of G.players.values()) if (p.seat?.to === e.id && p.seat.i === 0) return dead(r, 'out'); cmd.gas = cmd.steer = 0; cmd.brake = 0; cmd.hand = 1; if (!r.up && best && (bd < r.see || r.d.state.hp < 55)) { r.up = 1.6; snd('slam', e.p, 1); snd('mob_huff', e.p, .8, .8); } if (r.up && (r.up -= STEP) <= .1) { s.on = s.key = true; e.rt.we = 200; e.rt.dirty = true; touch(e); snd('engine_catch', e.p, 1); go(r, r.then); r.off = 0; } return; }
  if (!e.body || e.gone) return void gang.delete(e.id); for (const p of G.players.values()) if (p.seat?.to === e.id && p.seat.i === 0) return dead(r, 'out'); a.set(0, 1, 0).applyQuaternion(e.q); r.over = a.y < .35 ? (r.over || 0) + STEP : 0; if (r.over > 2.5 || !e.rt.slots.engine || r.still > 14) return dead(r, 'wreck'); const wheels = Object.keys(e.rt.slots).filter(k => k.startsWith('wheel')).length; if (wheels < 3) r.still = (r.still || 0) + STEP;
  if (!best || bd > 420 || (r.md === 'away' && bd > 230)) { for (const k of [r.d, r.loot]) if (k && !k.gone) remove(k); gang.delete(e.id); return remove(e); } if (r.t > 95 && r.md !== 'away') go(r, 'away');
  const f = b.set(0, 0, 1).applyQuaternion(e.q), yaw = Math.atan2(f.x, f.z), T0 = best, tv = T0.car?.body.linvel() || T0.p.vel, tz = T0.at.z + G.origin.z, ez = absZ(e), dz = tz - ez, tu = T0.at.x + G.origin.x - G.roadX(tz), eu = absX(e) - G.roadX(ez), tsp = Math.max(0, tv.z), W = ((T0.car && CARS[T0.car.state.body].W) || .6) / 2 + C.W / 2; let lane = clamp(tu, -2.6, 2.6), want = 30, look = 9 + v * .75;
  if (r.md === 'chase') { want = tsp + clamp(dz * .3, 4, 16); if (dz < 26) lane = clamp(tu + r.side * (W + .9), -5.5, 5.5); if (Math.abs(dz) < 4.5 && T0.car && tsp > 4) go(r, 'level'); if (r.honk < 0 && bd < 60) { r.honk = 3 + rand() * 4; r.hornT = .7; } }
  else if (r.md === 'level') { lane = clamp(tu + r.side * (W + .75), -6, 6); want = tsp + clamp(dz * 1.4, -7, 7); look = 7 + v * .5; if (Math.abs(dz) > 14) go(r, 'chase'); else if (r.mt > 1.1 && Math.abs(dz) < 2.6) { if (!r.loot && r.rams > 0 && Math.abs(eu - tu) < W + 1.6 && rand() < .5 && T0.car && steal(r, T0.car)) go(r, 'away'); else go(r, 'ram'); } }
  else if (r.md === 'ram') { lane = tu - r.side * .8; want = tsp + clamp(dz * 1.2, -4, 5); look = 4.5 + v * .22; if (r.mt > 1.15) { r.rams = (r.rams || 0) + 1; if (rand() < .3) r.side *= -1; if (r.rams > r.want + 3) go(r, 'away'); else go(r, 'level'); } }
  else if (r.md === 'away') { want = !r.loot || r.mt > 45 || dz < 40 ? 34 : Math.max(14, tsp * .96); const by = Math.abs(dz) < 7; lane = by ? clamp(tu + (Math.sign(eu - tu) || r.side) * (W + 1.9), -7, 7) : 1.6 * r.side; if (by && r.mt < 6 && e.rt.ground > 2) { const M = e.body.mass() * STEP; e.body.applyImpulse({ x: f.x * M * 2.6, y: 0, z: f.z * M * 2.6 }, true); } }      // pull clear, then stay just far enough ahead to be worth chasing
  for (const o of G.places?.values() || []) if (o.type === 'warfield' && ez > o.road - 60 && ez < o.road + 18) { lane = 0; look = Math.min(look, 9); want = Math.min(want, ez < o.road - 34 ? 16 : 9); }      // a roadblock (art/dugout.js): slowly through the middle of it
  const curve = Math.abs(wrap(Math.atan2(G.roadX(ez + look * 2 + 8) - G.roadX(ez + look), look + 8) - Math.atan2(G.roadX(ez + look) - G.roadX(ez), look))); want = Math.min(want, 36 / (1 + curve * 7)); let gx, gz; if (!T0.car && bd < 34 && r.md !== 'away') { gx = T0.at.x; gz = T0.at.z; want = 15; if (r.mt > 14) go(r, 'away'); } else { gz = e.p.z + look; gx = G.roadX(ez + look) + lane - G.origin.x; }
  let turn = wrap(Math.atan2(gx - e.p.x, gz - e.p.z) - yaw); a.copy(e.body.linvel()); if (v > 5) turn += wrap(yaw - Math.atan2(a.x, a.z)) * -.35; cmd.steer = clamp(turn * 2.3, -1, 1); cmd.hand = 0; const dv = want - v; cmd.gas = dv > .4 ? clamp(dv * .4 + .25, 0, 1) : 0; cmd.brake = dv < -2.5 ? clamp(-dv * .14, 0, .9) : 0; if (Math.abs(turn) > .9 && v > 9) { cmd.gas *= .4; cmd.brake = .3; }
  r.stuck = v < 1.2 && r.t > 2 ? r.stuck + STEP : Math.max(0, r.stuck - STEP * 2); if (r.stuck > 2.2) { r.back = 1.7; r.stuck = 0; r.fails = (r.fails || 0) + 1; if (r.fails > 4) return dead(r, 'stuck'); } if (r.back > 0) { r.back -= STEP; cmd.gas = 0; cmd.brake = 1; cmd.steer = -cmd.steer; }
  if (!s.on && r.t > 1) { r.off = (r.off || 0) + STEP; if (r.off > 1.6) { r.off = 0; if ((r.restarts = (r.restarts || 0) + 1) > 3) return dead(r, 'engine'); s.on = s.key = true; e.rt.we = 160; touch(e); } } r.hornT = (r.hornT || 0) - STEP; const h = r.hornT > 0; if (!!s.horn !== h) { s.horn = h; touch(e); }
}
const go = (r, md) => { r.md = md; r.mt = 0; };
const drv = e => gang.get(e.id)?.cmd;
on('ready', () => { const was = G.driver; G.driver = e => drv(e) || was?.(e); });
system({ name: 'rivals', order: 11.5, fixed() { if (G.host) for (const r of [...gang.values()]) brain(r); } });
// a crate on their roof from the start
const loaded = (r, o) => { const C = CARS[r.e.state.body], h = (o.def.shape?.[0]?.h || .5) / 2; mount(o, r.e, 'booty', [0, C.H + h * .9, C.bed ? (C.bed.z0 + C.bed.z1) / 2 : -.2]); o.nosave = true; r.loot = o; };
// all of them off the road (peaceful mode): a parked car stays as a car, what they took lies on the road
function clear() { for (const r of [...gang.values()]) { const { e, d } = r; drop(r); gang.delete(e.id); if (!d.gone) remove(d); if (e.gone) continue; if (r.md === 'wait') { e.crew = null; e.nosave = false; touch(e); } else remove(e); } }
G.rivals = { clear, come, gang, swag, load: loaded };
