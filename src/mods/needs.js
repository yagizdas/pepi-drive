// A body with opinions: hungry, thirsty, tired, full. No bars anywhere: it growls, it squirms, it blinks, and in the end it decides for you.
// For other modules: G.needs = { canEat(p), canDrink(p), busy(p) => 'pee'|'poop'|'sleep'|'faint'|'', gag(p) }. The numbers live in p.needs, 0..100:
// food, water, rest run down (100 is fine), pee and poop fill up (0 is fine).
// What a player is doing right now is a small entity `relief` { of, m, k }, so guests see the same stream, the same flies and the same nap.
import * as T from 'three';
import { G, STEP, LAYER, layers, define, spawn, remove, system, on, emit, get, is, touch, act } from '../core.js';
import { input } from '../input.js';
import { drop } from '../player.js';
import { PI, TAU, clamp, lerp, damp, smooth, hash } from '../lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), v = V(), w = V(), u = V(), q = new T.Quaternion(), m4 = new T.Matrix4(), R = Math.random;
const snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch), slot = p => +String(p.id).slice(1) || 0, who = n => { for (const p of G.players.values()) if (slot(p) === n) return p; return null; };
const acts = new Set(), doing = (p, ...m) => { for (const e of acts) if (e.state.of === slot(p) && m.includes(e.state.m)) return e; return null; }, ACTIVE = ['pee', 'poop', 'sleep', 'faint'];
const holds = (p, c) => p === G.me ? input.held(c) && !input.owner : !!G.holds?.(p, c), low = p => p.duck > .25;

/* ---------- how fast life happens: points per second. A full belly lasts most of an hour, nobody dies of a skipped lunch ---------- */
const RATE = { food: 100 / 3300, water: 100 / 2300, rest: 100 / 3900, pee: 100 / 2900, poop: 100 / 5200 }, FULL = 93, LITRE = .011, G9 = 9.81, DRAG = .9;

G.needs = { canEat: p => !p.needs || p.needs.poop < FULL, canDrink: p => !p.needs || p.needs.pee < FULL, busy: p => doing(p, ...ACTIVE)?.state.m || '', gag };

define('relief', { model: () => new T.Group(), nosave: true, tags: ['nograb'], state: { of: 0, m: 'pee', k: 0 }, spawned: e => acts.add(e), removed: e => { acts.delete(e); e.hum?.stop(); e.hum = null; },
  act(e, id, p, a) {                                                   // only the person it belongs to may push, stop or wake
    if (p && slot(p) !== e.state.of) return; const s = e.state; if (id === 'push' && s.m === 'poop') push(e, who(s.of), clamp(+a || 0, -1, 1)); else if (id === 'stop' && s.m === 'poop') remove(e); else if (id === 'wake' && s.m === 'sleep' && e.t > .8) wake(e);
  } });
function start(p, m, more = {}) { const e = spawn('relief', { pos: p.pos.toArray(), state: { of: slot(p), m, k: 0, ...more } }); e.t = 0; return e; }

/* ================================ number one ================================ */
const WIND = V(), wind = () => { const f = G.weather?.wind, n = f ? Math.hypot(f.x, f.z) : 0; return n < 1e-3 ? WIND.set(0, 0, 0) : WIND.copy(f).setY(0).multiplyScalar((G.weather.speed ?? 3) / n); };
const cabin = p => { const c = p.seat && get(p.seat.to); if (!c?.def.parts || Math.abs(p.lean || 0) > .45) return null; const h = G.phys.castRay(new G.R.Ray(p.eye, UP), 1.3, true, undefined, layers(0xffff, LAYER.CAR | LAYER.PART)); return h ? c : null; };
// where it leaves and how fast: always from below the edge of the picture
function nozzle(p, k, S) {
  const d = p.dir, h = Math.hypot(d.x, d.z) || 1e-3, up = clamp(Math.asin(clamp(d.y, -1, 1)) + .34, -1.45, 1.15), sp = 1.7 + 4.5 * k, c = Math.cos(up); w.set(d.x / h, 0, d.z / h); S.o.copy(p.eye).addScaledVector(w, .09); S.o.y -= p.seat ? .6 : .66 - (p.duck || 0) * .3; S.v.set(w.x * c, Math.sin(up), w.z * c).multiplyScalar(sp);
  const car = p.seat && get(p.seat.to)?.body; if (car) { const l = car.velocityAtPoint(p.eye); S.v.x += l.x; S.v.y += l.y; S.v.z += l.z; } else { S.v.x += p.vel.x; S.v.z += p.vel.z; if (!p.grounded) S.v.y += p.vel.y * .8; }
  const shut = S.shut = cabin(p); if (shut) { const l = shut.body.linvel(); S.a.set(l.x, l.y, l.z); } else S.a.copy(wind()); S.k = k; return S;
}
const E1 = (t, c) => (1 - Math.exp(-c * t)) / c;                       // air takes the speed out of a drop and hands it the wind's
const fly = (S, t, out) => { const f = E1(t, DRAG); return out.set(S.a.x * t + (S.v.x - S.a.x) * f, S.a.y * t * (S.shut ? 1 : 0) + (S.v.y - (S.shut ? S.a.y : 0)) * f - G9 * (t - f) / DRAG, S.a.z * t + (S.v.z - S.a.z) * f).add(S.o); };
const HITS = LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.MOB;
function trace(p, S) {                                                 // the drop leaves a moving car behind, so the ray runs in the frame of whoever aims
  const own = p.seat && get(p.seat.to), bx = own?.body ? own.body.linvel() : { x: 0, y: 0, z: 0 }; S.hit = null; w.copy(S.o); const dt = .06, lim = S.shut ? 7 : 24; S.t = 0;
  for (let i = 1; i <= lim; i++) {
    const t = i * dt; fly(S, t, v); u.copy(v).sub(w); const n = u.length(); if (n < 1e-4) continue; u.multiplyScalar(1 / n); const skip = own && (!S.shut || t < .13) ? own.body : null, h = G.phys.castRayAndGetNormal(new G.R.Ray(w, u), n, true, undefined, layers(0xffff, HITS), undefined, undefined, skip ? c => c.parent() !== skip : undefined);
    if (h) { S.to.copy(w).addScaledVector(u, h.timeOfImpact); S.t = t - dt + dt * h.timeOfImpact / n; S.hit = h.collider.parent()?.userData || null; S.n.set(h.normal.x, h.normal.y, h.normal.z); break; } w.copy(v); S.to.copy(v); S.t = t;
  }
  S.rel = S.rel || V(); S.rel.set(bx.x, bx.y, bx.z); return S;
}
const stream = () => ({ o: V(), v: V(), a: V(), to: V(), n: V(0, 1, 0), t: 0, k: 0, hit: null, shut: null });
const tank = l => ({ cap: 9, mix: { pee: l } }), sum = t => { let n = 0; for (const k in t.mix) n += t.mix[k]; return n; };
function into(t, l) { l = Math.min(l, Math.max(0, t.cap - sum(t))); if (l <= 0) return 0; if (G.fluid?.pour) return G.fluid.pour(tank(l), t, l); t.mix.pee = (t.mix.pee || 0) + l; return l; }
function peeing(e, p, dt) {
  const s = e.state, n = p.needs, on = holds(p, 'KeyX') && !p.dead && n.pee > .3; e.open = damp(e.open || 0, on ? 1 : 0, on ? 5 : 16, dt); if ((!on && e.open < .08) || p.dead) { if (n.pee < 6 && e.got > 25) snd('sigh', p.eye, .8); return remove(e); }
  const k = e.open * clamp(.32 + n.pee / 45) * (n.pee < 9 ? .55 + .45 * Math.sin(e.t * 13) : 1), got = Math.min(n.pee, (3 + 9 * k) * dt); n.pee -= got; e.got = (e.got || 0) + got; e.bank = (e.bank || 0) + got * LITRE; const shown = Math.round(k * 20) / 20; if (shown !== s.k) { s.k = shown; touch(e); }
  if ((e.beat = (e.beat || 0) + 1) % 18) return; const S = trace(p, nozzle(p, Math.max(.1, k), e.S ||= stream())); let l = e.bank, c = S.hit; e.bank = 0; const mine = get(p.held); if (mine?.state.tank && mine.def.cap && (S.shut || p.dir.y < -.35)) c = mine;
  if (c?.def?.cap && c.state.tank) { l -= into(c.state.tank, l * (c === mine || c.def.open ? 1 : .6)); touch(c); if (l < 1e-4) return; }
  if (c?.def?.tags?.includes('car') && c.state.dirt > 0) { c.state.dirt = Math.max(0, c.state.dirt - l * .3); touch(c); } if (S.shut) { e.sat = (e.sat || 0) + 1; if (e.sat % 6 === 3) stink(p, 25); }
  if (c && !is(c, 'car') && c.state?.fire > 0) { c.state.fire = Math.max(0, c.state.fire - l * 9); touch(c); snd('sizzle', S.to, .6); }
  for (const o of G.players.values()) if (o !== p && !o.dead && Math.hypot(o.pos.x - S.to.x, o.pos.z - S.to.z) < .55 && Math.abs(o.pos.y - S.to.y) < 1) gag(o);
  emit('splash', S.to.clone(), 'pee', l); if (e.beat % 72 === 0) emit('noise', S.to.clone(), .07, p);
}

/* ================================ number two: crouch and be patient ================================ */
const NEED = 5, onLoo = p => { const e = p.seat && get(p.seat.to); return !!e && (e.kind === 'toilet' || !!e.def.loo); };
function push(e, p, k) {
  if (!p || p.dead) return; const s = e.state; e.idle = 0; s.n = (s.n || 0) + 1; if (k < 0) { s.k = Math.max(0, s.k - .3); snd(R() < .5 ? 'fart' : 'grunt', p.pos, .8, 1.15); } else { s.k += k; snd('strain', p.eye, .7, .85 + s.k / NEED * .5); if (R() < .3) snd('fart', p.pos, .4 + R() * .3, .8 + R() * .6); } touch(e); if (s.k < NEED) return;
  const big = p.needs.poop > 80, loo = onLoo(p); p.needs.poop = Math.max(0, p.needs.poop - 88); p.needs.pee = Math.max(0, p.needs.pee - 15); snd('plop', p.pos, 1); setTimeout(() => snd('sigh', p.eye, .9), 500); emit('noise', p.pos.clone(), .15, p);
  if (loo) { snd('splash', p.pos, .5); p.needs.rest = Math.min(100, p.needs.rest + 6); } else lay(p, big ? 2 : 1); emit('pooped', p); remove(e);
}
function lay(p, n) { if (!G.defs.poopswirl) return; const h = Math.hypot(p.dir.x, p.dir.z) || 1; for (let i = 0; i < n; i++) { v.copy(p.pos); if (!p.seat) { v.x -= p.dir.x / h * .32; v.z -= p.dir.z / h * .32; v.y -= .62 - i * .2; } else v.y -= .5 - i * .2; const c = p.seat && get(p.seat.to)?.body?.linvel(); spawn('poopswirl', { pos: v.toArray(), rot: [0, Math.sin(i + p.yaw), 0, Math.cos(i + p.yaw)], vel: c ? [c.x, c.y, c.z] : [0, 0, 0] }); } }
function squatting(e, p, dt) { e.idle = (e.idle || 0) + dt; const seat = onLoo(p); if (p.dead || e.idle > 9 || (!seat && e.t > .4 && !low(p)) || Math.hypot(p.vel.x, p.vel.z) > 1.5 && !p.seat) remove(e); }

/* ================================ too late ================================ */
const later = [];                                                      // [time, function]: people take a moment to notice
function gag(p) { if (!p || p.dead || (p.gagT || 0) > G.time) return; p.gagT = G.time + 2.2; snd('gag', p.eye, .9, .85 + hash(slot(p), 4) * .4); if (p === G.me) kick.t = 0; }
const same = (a, b) => a.seat && b.seat && a.seat.to === b.seat.to;
const around = (p, f) => { for (const o of G.players.values()) if (o !== p && !o.dead && (same(o, p) || o.pos.distanceTo(p.pos) < 4)) f(o); };
function stink(p, secs) { const e = doing(p, 'stink'); if (e) { e.state.k = Math.max(e.state.k, secs); return; } start(p, 'stink', { k: secs }); }
function accident(p, k) {
  p.needs[k] = k === 'pee' ? 12 : 8; p.late = 0; snd(k === 'pee' ? 'splash' : 'fart', p.pos, 1, k === 'pee' ? .8 : .6); if (k === 'poop') setTimeout(() => snd('squish', p.pos, .9), 450); setTimeout(() => snd('embarrassed', p.eye, .9), 1100); if (k === 'pee') { v.copy(p.pos); v.y -= p.seat ? .5 : .8; for (let i = 0; i < 3; i++) emit('splash', v.clone(), 'pee', .3); } else if (!p.seat) lay(p, 1); emit('noise', p.pos.clone(), .3, p);
  stink(p, k === 'pee' ? 35 : 70); around(p, o => later.push([G.time + .5 + R() * 1.4, () => gag(o)])); if (p === G.me) kick.t = .2;
}

/* ================================ sleep, asked for or not ================================ */
const bedOf = p => { const e = p.seat && get(p.seat.to); return e && !(e.def.parts && p.seat.i === 0 && e.body && Math.hypot(e.body.linvel().x, e.body.linvel().z) > 1.5) ? e : null; };
function wake(e) { const p = who(e.state.of); remove(e); if (!p) return; p.asleep = 0; snd('yawn', p.eye, .7); if (p.needs.rest < 25) p.needs.rest = 25; }
function sleeping(e, p, dt) {
  const s = e.state, n = p.needs, faint = s.m === 'faint'; p.asleep = 1; n.rest = Math.min(100, n.rest + dt * (faint ? 2.6 : 2.3)); if (p.hp < 100 && n.food > 5 && n.water > 5) p.hp = Math.min(100, p.hp + dt * .8);
  if (p.dead || (!faint && !p.seat)) return remove(e), void (p.asleep = 0); if (faint ? e.t > 15 : n.rest >= 99.5 && e.t > 4) return wake(e); if ((n.pee > 97 || n.poop > 97) && !faint) return wake(e);
  const b = e.b = (e.b || 0) + 1; if (b % 240 === 60) { snd('snore', p.eye, .8, .85 + hash(slot(p), 5) * .3); emit('noise', p.pos.clone(), .08, p); }
  if (b % 6 === 0 && !faint && G.setDay && Number.isFinite(G.day)) { let all = true; for (const o of G.players.values()) if (!o.dead && !doing(o, 'sleep')) all = false; if (all && slot(p) === Math.min(...[...G.players.values()].filter(o => !o.dead).map(slot))) { G.setDay((G.day + STEP * 6 / 110) % 1); n.food -= STEP * .5; n.water -= STEP * .6; } }   // eight hours in forty seconds
  if (b % 300 === 299 && G.mobs?.pack) {                                // snoring carries, and not everybody who hears it is asleep
    const z = p.pos.z + G.origin.z, dark = clamp(G.weather?.night || 0), odds = z < 1800 || G.mobs.calm(p.pos) || G.mobs.room() < 1 || G.edge?.past?.(z) > -60 ? 0 : .06 + .16 * dark + Math.min(.12, z / 4e5); if (R() < odds) { const an = R() * TAU, l = 26 + R() * 12; v.set(p.pos.x + Math.sin(an) * l, -1e9, p.pos.z + Math.cos(an) * l); for (const m of G.mobs.pack(v, 1 + Math.floor(R() * (1 + dark * 2)), z / 1000)) if (m?.sag) { m.sag.hear = p.pos.clone(); m.sag.hearT = 30; } }
  }
}
on('hurt', p => { if (G.host) { const e = doing(p, 'sleep'); if (e) wake(e); } }); on('crash', (c, sp) => { if (G.host && sp > 2) for (const p of G.players.values()) if (p.seat?.to === c?.id) { const e = doing(p, 'sleep'); if (e) wake(e); } });
on('noise', (p, k, by) => { if (!G.host || !(k > .35)) return; p = p?.p || p; if (!p) return; for (const o of G.players.values()) if (by !== o && o.pos.distanceTo(p) < k * 30) { const e = doing(o, 'sleep'); if (e && e.t > 2) wake(e); } });

/* ================================ the slow part: hosts only, everyone who is alive ================================ */
function live(p, dt) {
  const n = p.needs, nap = p.asleep, fit = p.vel.lengthSq() > 25 && !p.seat ? 1.6 : 1, hot = clamp(((G.weather?.temp ?? 20) - 24) / 14); for (const k in n) if (!Number.isFinite(n[k])) n[k] = 50;
  n.food = Math.max(0, n.food - RATE.food * fit * dt); n.water = Math.max(0, n.water - RATE.water * fit * (1 + hot * .6) * dt); if (!nap) n.rest = Math.max(0, n.rest - RATE.rest * fit * (1 + .25 * clamp(G.weather?.night || 0)) * dt); n.pee = Math.min(100, n.pee + RATE.pee * (n.water > 20 ? 1 : .4) * dt); n.poop = Math.min(100, n.poop + RATE.poop * (n.food > 15 ? 1 : .35) * dt);
  if (n.food > 25 && n.water > 25 && p.hp < 100) p.hp = Math.min(100, p.hp + dt * .22);
  // empty for a long time costs a little, and says why
  p.starve = n.food <= 0 || n.water <= 0 ? (p.starve || 0) + dt : 0; if (p.starve > 12) { p.starve = 0; emit('hurt', p, n.food <= 0 && n.water <= 0 ? 3 : 1.6, n.water <= 0 ? 'thirst' : 'hunger'); if (p.dead) return; }
  p.body2 = (p.body2 || 0) - dt; if (p.body2 < 0) {                    // the noises, about one at a time
    p.body2 = 7 + R() * 9; const say = []; if (n.food < 38) say.push([1.2 - n.food / 38, () => snd('belly', p.pos, .35 + .65 * (1 - n.food / 38), .8 + R() * .4)]); if (n.water < 35) say.push([1.2 - n.water / 35, () => snd('dryMouth', p.eye, .8)]); if (n.rest < 32) say.push([1.2 - n.rest / 32, () => snd('yawn', p.eye, .7, .9 + R() * .2)]); if (n.poop > 62) say.push([(n.poop - 50) / 50, () => { snd('fart', p.pos, .25 + (n.poop - 60) / 70, .7 + R() * .8); if (n.poop > 85 && p.seat) around(p, o => R() < .35 && later.push([G.time + 1, () => gag(o)])); }]); if (n.pee > 84) say.push([.7, () => snd('strain', p.eye, .4, 1.4)]); if (say.length && !nap) { const s = say[Math.floor(R() * say.length)]; if (R() < s[0]) s[1](); }
  }
  // the clock starts when it is completely full, and it is generous
  const over = n.pee >= 100 ? 'pee' : n.poop >= 100 ? 'poop' : ''; p.late = over && !doing(p, over) ? (p.late || 0) + dt : Math.max(0, (p.late || 0) - dt * 2); if (p.late > (over === 'pee' ? 40 : 60)) accident(p, over);
  const e = doing(p, ...ACTIVE); if (n.rest <= 0 && !e) { p.out = (p.out || 0) + dt; if (p.out > 9) { p.out = 0; snd('faint', p.eye, 1); drop(p); start(p, 'faint'); emit('noise', p.pos.clone(), .25, p); } return; } p.out = 0; if (e) return;
  const x = holds(p, 'KeyX'); if (!x) p.xUsed = false; if (x && !p.xUsed) { const loo = onLoo(p), squat = !p.seat && (low(p) || holds(p, 'KeyC') || holds(p, 'ControlLeft')); if (squat || loo) { p.xUsed = true; if (n.poop > 12) start(p, 'poop'); else { snd('grunt', p.eye, .5, 1.3); if (p === G.me) G.tell?.('You do not need to poop yet.', 3); } } else if (n.pee > 5) start(p, 'pee'); else { p.xUsed = true; snd('grunt', p.eye, .4, 1.2); if (p === G.me && n.poop > 12) G.tell?.('To poop: hold <kbd>C</kbd> to crouch, then hold <kbd>X</kbd>.', 5); } }
  p.hush = holds(p, 'KeyH') && bedOf(p) && n.rest < 96 ? (p.hush || 0) + dt : 0; if (p.hush > .7) { p.hush = 0; start(p, 'sleep'); }
}
on('revive', p => { const n = p.needs; if (!G.host || !n) return; for (const k of ['food', 'water', 'rest']) n[k] = Math.max(n[k], 45); n.pee = Math.min(n.pee, 30); n.poop = Math.min(n.poop, 30); p.late = p.out = p.starve = 0; });
on('death', p => { p.asleep = 0; if (G.host) for (const e of [...acts]) if (e.state.of === slot(p)) remove(e); });

/* ================================ what the owner of the body sees ================================ */
const kick = { t: 9 }, game = { on: false, dy: 0, y: 0, t: 0, eff: 0 }, eyes = { lid: 0, next: 4, blink: 0, breath: 0, inn: true, puff: 0, el: null, fall: 0 }, eu = new T.Euler(0, 0, 0, 'YXZ');
function lids(k) { if (k < .004) { if (eyes.el) eyes.el.style.display = 'none'; return; } if (!eyes.el) { const d = eyes.el = document.createElement('div'); d.style.cssText = 'position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:3'; for (let i = 0; i < 2; i++) { const n = document.createElement('i'); n.style.cssText = `position:absolute;left:-30%;right:-30%;height:54%;background:radial-gradient(ellipse at 50% ${i ? 0 : 100}%,#2a1512 0,#0c0605 45%);filter:blur(7px);${i ? 'bottom:0;border-radius:50% 50% 0 0/38% 38% 0 0' : 'top:0;border-radius:0 0 50% 50%/0 0 38% 38%'}`; d.append(n); } document.body.append(d); } eyes.el.style.display = ''; const o = (1 - k) * 104; eyes.el.children[0].style.transform = `translateY(${-o}%)`; eyes.el.children[1].style.transform = `translateY(${o}%)`; }
function effort(e, dt) {                                               // crouch, hold X, wait. A push every half second, about four seconds in all
  const g = game; if (!g.on) Object.assign(g, { on: true, y: .2, t: 0 }); g.t += dt; g.y -= dt; g.eff = damp(g.eff, 0, 2.2, dt); if (!input.held('KeyX')) { if (g.t > .25) act(e, 'stop'); return; } if (g.y < 0) { g.y = .5; g.eff = 1; act(e, 'push', .65); }
}
function mine(p, dt) {
  const n = p.needs, cam = G.camera, e = doing(p, ...ACTIVE), m = p.dead ? '' : e?.state.m || '', t = performance.now() / 1000;
  const nap = m === 'sleep' || m === 'faint'; if (nap && !eyes.nap) { eyes.nap = input.capture('nap'); eyes.napT = 0; } else if (!nap && eyes.nap) { eyes.nap = false; input.release('nap'); } if (nap) eyes.napT += dt;
  if (p.dead) { lids(eyes.lid = 0); eyes.fall = 0; return; }
  // eyelids
  const tired = clamp(1 - n.rest / 30); eyes.next -= dt; if (tired > 0 && eyes.next < 0) { eyes.next = lerp(9, 2.6, tired) * (.7 + R() * .6); eyes.blink = lerp(.35, 1.5, tired); eyes.len = eyes.blink; } let to = tired * .3; if (eyes.blink > 0) { eyes.blink -= dt; to = Math.max(to, Math.sin(PI * clamp(eyes.blink / eyes.len)) * 1.05); } if (nap) to = .9 + Math.sin(t * .8) * .03; if (n.rest <= 0 && !nap) to = Math.max(to, .5); eyes.lid = nap ? damp(eyes.lid, to, 1.8, dt) : damp(eyes.lid, to, 14, dt); lids(clamp(eyes.lid));
  // lungs
  const run = !p.seat && Math.hypot(p.vel.x, p.vel.z) > 5 ? 1 : 0; eyes.puff = damp(eyes.puff, run, run ? .16 : .1, dt); const air = Math.max(eyes.puff * .9, tired * .8, clamp(1 - n.water / 22) * .7); eyes.breath -= dt; if (air > .22 && eyes.breath < 0 && !nap) { eyes.breath = lerp(1.7, .62, air); G.sfx.play(eyes.inn ? 'breath_in' : 'breath_out', p.eye, .35 + air * .65, .95 + eyes.puff * .15); eyes.inn = !eyes.inn; }
  // what the camera does about all this
  const urge = Math.max(smooth(76, 100, n.pee), smooth(80, 100, n.poop)) * (m === 'pee' || m === 'poop' ? 0 : 1), late = clamp((p.late || 0) / 20), a = urge * (.55 + late), f = 5.2 + late * 4; let roll = Math.sin(t * f) * .016 * a + Math.sin(t * f * .5) * .012 * a, x = Math.sin(t * f) * .022 * a, y = Math.abs(Math.sin(t * f * .5)) * -.028 * a, pitch = tired * .05 * Math.sin(t * .6);
  if (air > .22) { y += Math.sin(t * lerp(2, 5, air)) * .007 * air; } if (m === 'poop') { const k = game.eff; roll += (R() - .5) * .022 * k; pitch += .16 * k; y -= .06 * k; x += (R() - .5) * .012 * k; }
  if (kick.t < .8) { kick.t += dt; const k = Math.sin(clamp(kick.t / .8) * PI); pitch += k * .24; y -= k * .1; roll += Math.sin(kick.t * 26) * .03 * k; } eyes.fall = damp(eyes.fall, m === 'faint' && !p.seat ? 1 : 0, 4, dt); if (eyes.fall > .003) { y -= eyes.fall * 1.05; roll += eyes.fall * 1.1; pitch += eyes.fall * .2; } if (nap && p.seat) { pitch += .28 * clamp(eyes.lid) + Math.sin(t * .9) * .03; roll += .13 * clamp(eyes.lid); }
  if (Math.abs(roll) + Math.abs(x) + Math.abs(y) + Math.abs(pitch) > 1e-4) { cam.position.add(v.set(x, y, 0).applyQuaternion(cam.quaternion)); cam.quaternion.multiply(q.setFromEuler(eu.set(-pitch, 0, roll))); }
  if (!G.host) for (const o of acts) if (o.state.m === 'stink' && o.state.of !== slot(p)) { const b = who(o.state.of); if (b && (same(b, p) || b.pos.distanceTo(p.pos) < 3) && (p.gagV || 0) < t) { p.gagV = t + 5 + R() * 5; kick.t = 0; } }
}

/* ================================ what everybody sees ================================ */
const DROP = 260, BUGS = 60; let drops, bugs, buzz = null, buzzAt = V();
const sources = [], INK = new T.Color('#f3e44a'), WET = new T.Color('#a8943a');
function hose(e, p, n, dt) {                                           // every drop remembers how you were aiming when it left
  const now = G.time, k = e.state.k, H = e.hist ||= [], S = nozzle(p, Math.max(.08, k), H.length > 90 ? H.shift() : stream()); S.at = now; H.push(S); if (((e.fr = (e.fr || 0) + 1) & 1) || !e.end) { trace(p, S); e.end = { t: S.t, to: (e.end?.to || V()).copy(S.to), hit: S.hit, n: (e.end?.n || V()).copy(S.n), shut: S.shut }; } const end = e.end; if (k < .02) return n;
  const N = 64, gap = end.t / N, ph = (now * 1.7 % gap) / gap; let j = H.length - 1;
  for (let i = 0; i < N && n < DROP; i++) {
    const age = (i + ph) * gap; while (j > 0 && now - H[j].at < age) j--; const s = H[j]; fly(s, age, v); fly(s, age + .012, w); w.sub(v); const sp = w.length() / .012 || 1; if (s.shut) v.addScaledVector(s.a, 0); u.copy(w).multiplyScalar(1 / (sp * .012)); q.setFromUnitVectors(UP, u); const far = age / Math.max(.2, end.t), r = (.003 + .003 * k) * (1 + far * .6), jit = far * far * .04; v.x += (hash(i, e.fr >> 2, 1) - .5) * jit; v.y += (hash(i, e.fr >> 2, 2) - .5) * jit; v.z += (hash(i, e.fr >> 2, 3) - .5) * jit;
    drops.setMatrixAt(n++, m4.compose(v, q, w.set(r, Math.max(r, sp * gap * lerp(.8, .2, far * far)), r)));
  }
  const c = end.hit, tin = c?.def && (is(c, 'car') || c.def.cap || c.def.snd === 'metal'), name = tin ? 'pee_metal' : 'pee_ground'; e.spot ||= V(); e.spot.copy(end.to); if (e.humName !== name) { e.hum?.stop(); e.humName = name; e.hum = G.sfx.loop(name, () => e.spot); } const t = c?.state?.tank, full = t && c.def.cap ? sum(t) / t.cap : 0; e.hum.set({ vol: .35 + k * .65, pitch: .85 + k * .2 + full * .7 });
  for (let i = 0; i < 3 && n < DROP; i++) { const a = R() * TAU, h = R(); v.copy(end.to).add(w.set(Math.cos(a) * .06 * h, .015 + h * (1 - h) * .2, Math.sin(a) * .06 * h)); drops.setMatrixAt(n++, m4.compose(v, q.identity(), w.setScalar(.004 + R() * .003))); }
  if (!tin && end.n.y > .5 && !end.shut) G.items?.puddle?.(end.to, WET, dt, k * .4); return n;
}
function flies(dt) {
  sources.length = 0; const cam = G.camera.position; for (const e of G.ents.values()) { if (sources.length > 11) break; if (e.kind === 'poopswirl') { e.mesh.getWorldPosition(v); if (v.distanceToSquared(cam) < 900) sources.push([v.x, v.y + .12, v.z, e.id, .22]); } } for (const e of acts) if (e.state.m === 'stink') { const p = who(e.state.of); if (p && sources.length < 12) sources.push([p.eye.x, p.eye.y + .05, p.eye.z, e.id, .5]); }
  let n = 0, best = 1e9; const t = G.time; for (const [x, y, z, id, r] of sources) { const l = (x - cam.x) ** 2 + (y - cam.y) ** 2 + (z - cam.z) ** 2; if (l < best) { best = l; buzzAt.set(x, y, z); } for (let i = 0; i < 5 && n < BUGS; i++) { const a = t * (2.4 + hash(id, i) * 3) * (i & 1 ? 1 : -1) + i * 1.3, b = t * (3.1 + hash(id, i, 2) * 2) + i, k = r * (.6 + .4 * Math.sin(t * 1.3 + i * 2)); v.set(x + Math.cos(a) * k, y + Math.sin(b) * r * .5, z + Math.sin(a) * k); if (v.distanceToSquared(cam) < .12) continue; q.setFromAxisAngle(UP, -a); const f = .7 + .5 * Math.abs(Math.sin(t * 60 + i)); bugs.setMatrixAt(n++, m4.compose(v, q, w.set(.006 * f * 1.6, .0045, .0075))); } }
  for (let i = n; i < (bugs.was || 0); i++) bugs.setMatrixAt(i, m4.makeScale(0, 0, 0)); if (n || bugs.was) bugs.instanceMatrix.needsUpdate = true; bugs.was = n; if (n && best < 200) { buzz ||= G.sfx.loop('flies', () => buzzAt); buzz.set({ vol: .8 }); } else if (buzz) { buzz.stop(); buzz = null; }
}
on('rebase', (dx, dz, k) => { if (!k?.me) for (const e of acts) { for (const s of e.hist || []) { s.o.x -= dx; s.o.z -= dz; s.to.x -= dx; s.to.z -= dz; } if (e.end) { e.end.to.x -= dx; e.end.to.z -= dz; } } });

// the player's own system empties the mouse, so whatever reads it has to come first
system({ name: 'needsHands', order: 6, frame(dt) {
  const p = G.me; if (!p?.needs) return; const e = p.dead ? null : doing(p, 'poop', 'sleep'), m = e?.state.m; if (m === 'poop') effort(e, dt); else if (game.on) { game.on = false; game.eff = 0; }
  if (m === 'sleep' && eyes.nap && eyes.napT > 1.2 && ['KeyW', 'KeyS', 'KeyA', 'KeyD', 'Space', 'KeyF', 'KeyE', 'KeyH', 'Mouse0'].some(input.pressed)) act(e, 'wake');
} });
let tick = 0;
system({ name: 'needs', order: 14,
  init() {
    drops = new T.InstancedMesh(new T.SphereGeometry(1, 6, 5), new T.MeshStandardMaterial({ color: INK, roughness: .15, emissive: '#6b5f08', emissiveIntensity: .6 }), DROP); bugs = new T.InstancedMesh(new T.OctahedronGeometry(1, 0), new T.MeshBasicMaterial({ color: '#15120f' }), BUGS); for (const m of [drops, bugs]) { m.frustumCulled = false; m.userData.ghost = true; m4.makeScale(0, 0, 0); for (let i = 0; i < m.count; i++) m.setMatrixAt(i, m4); G.scene.add(m); }
    G.hud.addIcon?.('pee', 'M12 3c3 4 5 6 5 9a5 5 0 01-10 0c0-3 2-5 5-9zM5 21h14'); G.hud.addIcon?.('sleep', 'M19 15A8 8 0 019 5a8 8 0 1010 10zM15 4h5l-5 5h5'); G.hud.addIcon?.('swirl', 'M5 20h14a2.500 2.500 0 000-5H7a2.500 2.500 0 010-5h8a2 2 0 000-4c-2 0-3-1-2-3');
    const hint = G.hud.hint; if (hint) G.hud.hint = (list, bar = 0, grab) => { const p = G.me, n = p?.needs, more = []; if (n && !p.dead && !G.view && !doing(p, ...ACTIVE)) { const squat = p.duck > .25; if (n.pee > 72 && !squat) more.push({ key: 'KeyX', icon: 'pee' }); if (n.poop > 75 || squat && n.poop > 12) { if (!squat && !more.length) more.push({ key: 'KeyC', icon: 'swirl', hold: 9, text: 'Crouch to poop' }); else if (squat) more.push({ key: 'KeyX', icon: 'swirl', hold: 9 }); } if (n.rest < 55 && bedOf(p)) { more.push({ key: 'KeyH', icon: 'sleep' }); if (p.hush) bar = Math.max(bar, clamp(p.hush / .7)); } } const busy = n && !p.dead && !G.view && doing(p, 'poop'); if (busy) { list = []; more.push({ key: 'KeyX', icon: 'swirl', hold: 9, text: 'Keep holding' }); bar = clamp((busy.state.k || 0) / NEED); } return hint(more.length ? [...list, ...more.filter(a => !list.some(b => b.key === a.key))] : list, bar, grab); };
  },
  fixed(dt) {
    if (!G.host) return; tick++; for (const p of G.players.values()) if (p.needs && !p.dead) live(p, dt); for (let i = later.length - 1; i >= 0; i--) if (later[i][0] < G.time) later.splice(i, 1)[0][1]();
    for (const e of [...acts]) { const s = e.state, p = who(s.of); if (!p) { remove(e); continue; } e.t = (e.t || 0) + dt; e.p.copy(p.pos); e.mesh.position.copy(p.pos); if (s.m === 'pee') peeing(e, p, dt); else if (s.m === 'poop') squatting(e, p, dt); else if (s.m === 'stink') { s.k -= dt; if (s.k <= 0) remove(e); else if (tick % 300 === e.id % 300) { touch(e); around(p, o => { if (R() < .5) gag(o); }); } } else sleeping(e, p, dt); }
  },
  frame(dt) {
    const p = G.me; if (!p?.needs) return; mine(p, dt); let n = 0; for (const e of acts) if (e.state.m === 'pee') { const o = who(e.state.of); if (o?.camq) n = hose(e, o, n, dt); } const was = drops.was || 0; if (n < was) { m4.makeScale(0, 0, 0); for (let i = n; i < was; i++) drops.setMatrixAt(i, m4); } if (n || was) drops.instanceMatrix.needsUpdate = true; drops.was = n; flies(dt);
  } });
