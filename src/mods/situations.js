// What is going on in a house beside the road (src/sits.js), made to happen. The house is drawn for it already (befall in art/homes.js); here somebody wakes up, drives off, rings, burns.
// The host does it once per place and remembers it in G.save.places[id].sit. Smoke, flames and puddles are seen by everyone and follow from the plan alone.
import * as T from 'three';
import { G, STEP, system, define, spawn, remove, on, emit, touch, is } from '../core.js';
import { clamp, hash, rng, weighted, PI, TAU } from '../lib.js';
import * as A from '../art/buildings.js'; import * as R3 from '../art/real.js';
import { blaze, blazeTime, spill } from '../art/blaze.js';
import { live, rec, keep } from './places.js';
import { ring } from './utilities.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), q = new T.Quaternion(), UP = V(0, 1, 0), snd = (n, p, v = 1, r = 1) => G.sfx.play(n, p, v, r);
const at = (p, x, y, z) => V(x, y, z).applyAxisAngle(UP, p.yaw).add(a.set(p.x - G.origin.x, p.y, p.z - G.origin.z)), closest = p => { let d = 1e9; const o = p.root.position; for (const u of G.players.values()) if (!u.dead) d = Math.min(d, Math.hypot(u.pos.x - o.x, u.pos.z - o.z)); return d; }, km = p => p.z / 1000, went = p => !!rec(p.id).sit, done = p => { rec(p.id).sit = 1; };
const later = []; const after = (t, f) => later.push([G.time + t, f]);

/* ---------- how each of them begins: near (metres), start(p) once ---------- */
const kindsAt = k => ({ dawdler: 6, skitter: k > 14 ? 3 : 0, heaver: k > 30 ? 1 : 0, napper: 1 });
const crowd = (p, n, r0 = 34, r1 = 52) => { const o = at(p, 0, 0, -3); n = Math.min(G.mobs.some(n), Math.max(1, G.mobs.room())); for (let i = 0; i < n; i++) { const t = Math.random() * TAU, l = r0 + Math.random() * (r1 - r0), m = G.mobs.spawn(weighted(Math.random, kindsAt(km(p))), V(o.x + Math.sin(t) * l, -1e9, o.z + Math.cos(t) * l), { armour: null }); if (m?.sag) { m.sag.hear = o.clone(); m.sag.hearT = 30; } } };
const raider = (p, x, z, yaw, o) => { const w = at(p, x, 0, z), h = G.height(w.x + G.origin.x, w.z + G.origin.z); w.y = h; const e = G.rivals.come({ at: w, yaw: p.yaw + yaw, ...o }); if (e && o.loot) after(.5, () => { if (e.gone) return; const r = G.rivals.gang.get(e.id), id = G.cargo?.draw?.(Math.random, 1); if (r && id) G.rivals.load?.(r, spawn('cargo_' + id, { pos: [e.p.x, e.p.y + 2, e.p.z] })); }); return e; };
const START = {
  nest: { near: 70, go(p) { const l = p.b.bodies || []; for (const [x, z] of l.slice(0, G.mobs.some(l.length + 1))) G.mobs.spawn(weighted(Math.random, kindsAt(km(p))), at(p, x, A.F + .1, z), { armour: null, mode: 'sleep', lie: 1 }); } },
  barred: { near: 70, go: dead }, stand: { near: 90, go(p) { dead(p); const r = Math.random, [x, z] = p.b.arm, u = at(p, x, A.F + .2, z), gun = G.items.armed(r, km(p) + 8); spawn(gun, { pos: u.toArray(), rot: [0, r(), 0, r()], state: { ammo: Math.ceil(G.defs[gun].gun.cap * .5) } }); } },
  raiders: { near: 95, go(p) { const [x, z] = p.b.front; raider(p, x, z, PI / 2 * p.side, { see: 24, then: 'away', loot: 1 }); } },
  bait: { near: 110, go(p) { const [x, z, y] = p.b.back; raider(p, x, z, y, { see: 0, then: 'chase' }); if (km(p) > 30) raider(p, x + Math.sign(x) * 4.5, z - 2, y, { see: 0, then: 'chase' }); } },
  phone: { near: 60, go(p) { p.rings = true; } },
};
function dead(p) { for (const [x, z, k] of p.b.bodies || []) { const y = Math.abs(z) < 60 && z > -1 ? p.b.ctx.ground(x, z) + .3 : A.F + .5, m = G.mobs.spawn('dawdler', at(p, x, y, z), { hp: 0, armour: null }); if (m?.body) m.body.setAngvel({ x: 2 - 4 * Math.random(), y: 0, z: 2 }, true); } }

/* ---------- the telephone: heard outside, picked up inside or at the wall. Somebody breathes, hangs up, and something is sent your way ---------- */
on('picked', (e, p) => { const pl = live.get(e.state.at); if (!pl || pl.sit !== 'phone' || rec(pl.id).rang) return; rec(pl.id).rang = 1; const r = hash(pl.seed, 5); after(4, () => { if (r < .4) G.surprises?.start('drop'); else if (r < .7) crowd(pl, 4 + Math.floor(km(pl) / 14)); else G.rivals.come({ near: p, back: 200 }); }); });

/* ---------- petrol on the ground, and what fire does ---------- */
const fires = new Map(), POOL = 3.1, SMOKE = ['#1b1917', '#262320', '#35312c'];
// smoke that rolls: slow, grows, drifts with the wind. k: how much
const wisp = (u, k = 1, o = {}) => { const s = o.spread ?? .3, w = G.weather || {}; G.puff?.(a.set(u.x + (Math.random() - .5) * s, u.y, u.z + (Math.random() - .5) * s), (w.wx || .3) + (Math.random() - .5) * .5, (o.up || 1.5) * (.75 + Math.random() * .5), (w.wz || .15) + (Math.random() - .5) * .5, o.c || SMOKE[Math.floor(Math.random() * 3)], (o.size || .5) * k, o.life || 2.6, o.grow || 1.6, o.alpha || .34); };
function puddle(p) { const [x, , z] = p.b.fuelAt, n = 44, R = []; for (let i = 0; i < n; i++) { const t = i / n * TAU, r = POOL * (.66 + .2 * Math.sin(t * 3 + p.seed % 7) + .1 * Math.sin(t * 5 + p.seed % 11) + .05 * Math.sin(t * 9 + p.seed % 5)); R.push([x + Math.cos(t) * r, z + Math.sin(t) * r * .75]); } const m = spill(R, [x, z], (X, Z) => p.b.ctx.ground(X, Z) + .05); p.root.add(m); return m; }
export const FIRE = define('housefire', { nosave: true, fixed: true, tags: ['nograb', 'notug'], state: { t: 0, big: 1, for: 45 }, model: () => { const g = new T.Group(); g.add(g.userData.f = blaze()); return g; },
  spawned(e) { fires.set(e.id, e); if (e.state.up && !G.host && G.time - e.state.t < 3) flash(V().copy(e.mesh.position).setY(e.mesh.position.y + .5)); }, removed(e) { fires.delete(e.id); e.loop?.stop(); } });
const burn = (u, big = 1, t = 45, up = 0) => { const e = spawn('housefire', { pos: u.toArray(), state: { t: G.time, big, for: t, ...(up && { up }) /* something went up here: guests see that too */ } }); e.nosave = true; return e; };
const flash = u => { for (let i = 0; i < 16; i++) { const t = Math.random() * TAU, s = 2 + Math.random() * 5; G.puff?.(a.set(u.x + Math.cos(t) * .6, u.y + .3, u.z + Math.sin(t) * .6), Math.cos(t) * s, 1.5 + Math.random() * 4, Math.sin(t) * s, i % 3 ? '#ff8a2a' : '#ffd07a', .9 + Math.random() * .8, .35 + Math.random() * .3, 3.4, 1, 0, true); } for (let i = 0; i < 26; i++) wisp(u, 1.5 + Math.random(), { spread: 3, up: 3.2, life: 4 + Math.random() * 2, grow: 1.5, alpha: .26 }); };
function blow(u, r = 7, most = 1e9) {                                    // petrol goes up all at once. most: N s that one thing gets at the most, a gas bottle does not throw a truck
  snd('explosion', u, 1); emit('noise', u, 1, null); flash(u);
  for (const o of [...G.ents.values()]) { if (!o.body || o.mount || o.def.fixed) continue; const d = o.p.distanceTo(u); if (d > r * 1.6) continue; const k = 1 - d / (r * 1.6), m = Math.min(o.body.mass(), most / 9); a.copy(o.p).sub(u).setY(0).normalize(); if (is(o, 'mob')) { emit('hit', o, 140 * k, a.clone().setY(.6), null, null); continue; } o.body.applyImpulse({ x: a.x * m * 9 * k, y: m * 6 * k, z: a.z * m * 9 * k }, true); if (o.def.parts && d < r) o.state.fire ||= 6; }
  for (const p of G.players.values()) if (!p.dead) { const d = p.pos.distanceTo(u); if (d < r * 1.3) emit('hurt', p, Math.round(95 * (1 - d / (r * 1.3)) * (p.seat ? .5 : 1)), 'fire'); }
}
function alight(p) { if (!G.host || rec(p.id).burnt || !p.b?.fuelAt) return; rec(p.id).burnt = 1; const [x, , z] = p.b.fuelAt, u = at(p, x, p.b.ctx.ground(x, z) + .1, z); blow(u.clone().add(V(0, .6, 0))); for (let i = 0; i < 4; i++) { const t = i * 1.7; burn(at(p, x + Math.cos(t) * 1.6, p.b.ctx.ground(x, z) + .05, z + Math.sin(t) * 1.2), 1.3, 40 + i * 6); } }
const hitsPool = (p, u, r = POOL) => { const [x, , z] = p.b.fuelAt, w = at(p, x, 0, z); return Math.hypot(u.x - w.x, u.z - w.z) < r; };
on('shotat', u => { for (const p of live.values()) if (p.sit === 'leak' && p.b?.fuelAt && p.stage > 1 && hitsPool(p, u)) alight(p); });
on('douse', (u, n) => { for (const e of fires.values()) if (G.host && e.p.distanceToSquared(u) < 5) { e.state.big -= n * .8; touch(e); if (e.state.big < .25) { snd('sizzle', e.p, .8); remove(e); } } });

/* ---------- every tick ---------- */
let n = 0;
system({ name: 'situations', order: 47, fixed() {
  if (!G.host) return; for (let i = later.length - 1; i >= 0; i--) if (later[i][0] <= G.time) { const [[, f]] = later.splice(i, 1); try { f(); } catch (e) { console.error('[situations]', e); } }
  if (++n % 15 === 0) for (const p of live.values()) {
    if (!p.sit || p.stage < 2 || p.job || !p.b) continue; const S = START[p.sit], d = closest(p); if (S && !went(p) && d < S.near && G.mobs && !G.situations.off) { done(p); try { S.go(p); } catch (e) { console.error('[situations]', p.sit, e); } }
    if (p.sit === 'phone' && !rec(p.id).rang) for (const e of p.ents) if (e.state.t === 'phone' && !e.gone && !e.state.ring && !(e.state.up > G.time) && d < 55) { e.state.ring = 1; touch(e); }
    if (p.sit === 'burning' && p.stage > 1 && !rec(p.id).ash && d < 80) { p.lit ||= p.b.fireAt.map(([x, y, z], i) => burn(at(p, x, y, z), i ? .7 : 1.1, 240 + i * 40)); if (!p.lit.some(e => !e.gone)) rec(p.id).ash = 1; }
    if (p.sit === 'bait' && !p.sprung && rec(p.id).took) { p.sprung = 1; for (const r of G.rivals.gang.values()) if (r.md === 'wait' && r.e.p.distanceTo(p.root.position) < 60) r.see = 400; }
    if (p.sit === 'leak' && p.b.fuelAt && !rec(p.id).burnt) for (const e of G.ents.values()) if (e.state.fire && e.p.distanceToSquared(p.root.position) < 900 && hitsPool(p, e.p, POOL + 1)) { alight(p); break; }
  }
  if (n % 20 === 0) for (const e of [...fires.values()]) { const s = e.state, age = G.time - s.t; if (age > s.for) { remove(e); continue; } const r = .75 + s.big * .5; for (const p of G.players.values()) if (!p.dead && !p.seat && p.pos.distanceTo(e.p) < r + .8 && Math.abs(p.pos.y - e.p.y) < 2) emit('hurt', p, 6, 'fire'); if (age > 14 && s.big > .6 && s.kids !== 2 && s.for > 100 && hash(e.id, n) < .02 && fires.size < 9) { s.kids = (s.kids || 0) + 1; const t = Math.random() * TAU, u = V(e.p.x + Math.cos(t) * 1.7, e.p.y, e.p.z + Math.sin(t) * 1.7); burn(u, .6, 120); } for (const o of G.ents.values()) if (o.def.parts && o.body && o.p.distanceToSquared(e.p) < 5 && !o.state.fire) { o.state.fire = 4; touch(o); } }
}, frame(dt) {
  blazeTime.value = G.time % 1000; const c = G.camera.position; for (const p of live.values()) { if (p.sit === 'leak' && p.b?.fuelAt && p.stage > 0) { if (!p.pool || p.pool.parent !== p.root) p.pool = puddle(p); } if (p.sit === 'burning' && p.root && p.b?.fireAt && p.far < 900 && !G.save?.places?.[p.id]?.ash) { p.smoke = (p.smoke || 0) + dt; if (p.smoke > .16) { p.smoke = 0; const [x, , z] = p.b.fireAt[0]; wisp(at(p, x, 3.2, z), 2.3, { spread: 1.6, up: 3.4, life: 7, grow: 1.1, alpha: .26 }); } } if (p.b?.lamps && (p.sit === 'burning' || p.sit === 'leak')) for (const l of p.b.lamps) if (l.fire) { let k = 0; a.set(l.p[0], l.p[1], l.p[2]).applyAxisAngle(UP, p.yaw).add(p.root.position); for (const e of fires.values()) if (e.p.distanceToSquared(a) < 9) k = Math.max(k, e.k || 0); l.k = k * (.8 + .14 * Math.sin(G.time * 11 + l.p[0]) + .1 * Math.sin(G.time * 23)); } }
  for (const e of fires.values()) { const s = e.state, d = e.p.distanceToSquared(c); if (d > 1e4) { e.mesh.visible = false; continue; } e.mesh.visible = true; const age = G.time - s.t, k = s.big * clamp(age * 1.5) * clamp((s.for - age) / 6); e.k = k; e.mesh.userData.f.userData.k.value = Math.max(.02, k); e.mesh.scale.setScalar(1.35); if (!e.loop && d < 900) e.loop = G.sfx.loop('fire', () => e.p); e.loop?.set({ vol: .9 * k, pitch: .85 }); if ((e.sm = (e.sm || 0) + dt) > .13 && d < 2500) { e.sm = 0; wisp({ x: e.p.x, y: e.p.y + 1.5 * k, z: e.p.z }, .5 + k * .6, { up: 1.5, life: 2.4, grow: 1.5, alpha: .13 }); if (Math.random() < .35) G.puff?.(a.set(e.p.x + (Math.random() - .5) * .7, e.p.y + .7 * k, e.p.z + (Math.random() - .5) * .7), (Math.random() - .5) * .8, 1.8 + Math.random() * 1.6, (Math.random() - .5) * .8, '#ff9a3a', .022, .9 + Math.random() * .8, 0, 1, 0, true); } }
} });
on('taken', (id, e) => { if (G.host && e.kind !== 'furn' && live.get(id)?.sit === 'bait') rec(id).took = 1; });
G.situations = { START, blow, burn, crowd, off: false };

/* ---------- a bell on a counter ---------- */
define('deskbell', { mass: .45, tags: ['junk'], shape: [{ w: .13, h: .07, d: .13, at: [0, .035, 0] }], model: () => { const g = new T.Group(), b = R3.partOf([R3.la([[0, .052], [.03, .048], [.05, .03], [.055, .014], [.05, .014]], '#b59a55'), R3.cy(.006, .006, .014, '#b59a55', 0, .057, 0)]); g.add(R3.partOf([R3.cy(.06, .064, .012, '#26231f', 0, .006, 0)], 'matte'), b); g.userData.b = b; return g; }, actions: () => [{ id: 'ding', icon: 'hand' }], act(e, id, p) { if (id !== 'ding') return; snd('bell', e.p, .7, 1.9); emit('noise', e.p, .35, p); } });
