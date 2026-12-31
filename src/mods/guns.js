// Guns. items.js says what each one is (def.gun), this pulls the trigger. The host decides what a shot hits; everybody sees the flash and the line, from state.k and state.to.
// Bullets are three kinds, pistol, rifle and shells, and live in the satchel (pockets.js), not in a slot. state = { ammo in the gun, k shots so far, to where the last one went, re reloading }
// Whoever fires sees, hears and feels it in the frame of the click, on every computer (boom); the host then says who was hit.
import * as T from 'three';
import { G, STEP, LAYER, layers, spawn, remove, system, on, emit, get, is, touch, act } from '../core.js';
import { drop } from '../player.js';
import { input } from '../input.js';
import { clamp, lerp, damp } from '../lib.js';
import { panes, smashGlass, isDown, batter, inside, dent } from '../carwreck.js';
import { see, scar, sheet, skinned, round, HOLE, OUT, PIT, GRAZE } from '../holes.js';
import { spread, streak, muzzle, kicked } from './gunview.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), d = V(), q = new T.Quaternion(), rand = Math.random, loading = new Set(), guns = new Set(), spare = (p, g) => G.pockets?.bag(p)?.state.ammo[g.ammo] || 0;
on('spawn', e => { if (e.def.gun) { guns.add(e); e.kSeen = e.state.k; } }); on('remove', e => { guns.delete(e); loading.delete(e); });

const KIND = { ammobox_pistol: 'p', ammobox_rifle: 'r', ammobox_shell: 's' };
function take(p, e) { const B = G.pockets?.bag(p); if (!G.host || !B || e.gone || !(e.state.n > 0)) return; B.state.ammo[KIND[e.kind]] = (B.state.ammo[KIND[e.kind]] || 0) + Math.min(60, Math.round(e.state.n)); touch(B); e.state.n = 0; if (p.held === e.id) drop(p); e.holder = null; G.sfx.play('gun_load', p.eye, .5, 1.3); G.sfx.play('pocket', p.eye, .7); remove(e); }
on('grab', (p, e) => { if (G.host && is(e, 'ammo')) take(p, e); });

/* ---------- on the host ---------- */
const gunOf = p => G.gunseat ? G.gunseat.of(p) : get(p?.held), lax = e => e?.mount ? { k: .32, s: .55 } : e?.def.gun.heavy ? { k: 2.4, s: 4 } : { k: 1, s: 1 };      // on a mount it hardly kicks; the heavy one in bare hands is a wild animal
function reload(e, p) { const g = e.def.gun; if (e.reT || e.state.ammo >= g.cap || !spare(p, g)) return false; e.reT = G.time + g.reload; e.reBy = p.id; e.state.re = 1; touch(e); loading.add(e); G.sfx.play('gun_load', p.eye, .7, .8); return true; }
const wide = (p, g, e) => { const ride = carOf(p)?.body?.linvel(), run = p.seat ? 0 : Math.hypot(p.vel.x, p.vel.z), loose = g.spread * lax(e).s * lerp(1, g.ads ?? .35, p.aimK || 0); return g.pellets ? loose : (loose + .004 * (ride ? clamp(Math.hypot(ride.x, ride.z) / 30) : 0)) * (1 + clamp(run / 6) * 1.2) * (p.crouch || p.duck > .3 ? .6 : 1); };
const HITS = () => layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.MOB);
function fire(e, p, arg, own = gunOf(p) === e) {
  const s = e.state, g = e.def.gun, busy = e.reT && !(g.one && s.ammo > 0); if (!own || busy || G.time < (e.next || 0) - .02) return; if (!Array.isArray(arg) || arg.length < 3 || arg.length > 4 || !arg.every(Number.isFinite)) return; if (!(s.ammo > 0)) { e.next = G.time + .25; if (!reload(e, p)) G.sfx.play('gun_dry', p.eye, .8); return; }
  if (e.reT) { e.reT = 0; s.re = 0; loading.delete(e); } e.next = G.time + g.time * .94; s.ammo--; s.k = (s.k || 0) + 1; d.set(arg[0], arg[1], arg[2]); if (d.lengthSq() < .1) d.copy(p.dir); d.normalize(); const mid = d.clone(), hard = g.ammo !== 'p', sum = new Map(), metal = new Map(), car = carOf(p); ownGlass(p, mid, hard); s.sd = Math.abs(Math.round(arg[3] || s.k)) % 1e6;
  for (const dir of spread(mid, wide(p, g, e), g.pellets || 1, s.sd)) { const o = bullet(e, p, g, dir, hard); if (!s.to2) s.to2 = o.at; if (o.on) { const M = o.on.car || o.on.own; metal.has(M) || metal.set(M, []); metal.get(M).push(o); if (!o.who) continue; } const S = o.t && sum.get(o.t); if (S) { S.dmg += o.dmg; S.n++; } else if (o.t) sum.set(o.t, { ...o, n: 1 }); }
  const at = s.to2; delete s.to2; s.to = [+(at.x + G.origin.x).toFixed(2), +at.y.toFixed(2), +(at.z + G.origin.z).toFixed(2)]; touch(e); G.sfx.play(g.snd, p.eye, 1, (g.pitch || 1) * (.97 + rand() * .06)); emit('noise', p.eye.clone(), hard ? 1 : .8, p); emit('shot', p);
  if (e.body && !e.mount) { const m = e.body.mass() * (1.2 + g.kick * 5); e.body.applyImpulse({ x: -mid.x * m, y: m * .3, z: -mid.z * m }, true); } if (car?.body) car.body.applyImpulseAtPoint({ x: -mid.x * g.J * 1.6, y: 0, z: -mid.z * g.J * 1.6 }, p.eye, true);      // what goes out of the window that way pushes the car the other way
  for (const [t, l] of metal) shell(t, l, g, p);
  for (const [t, o] of sum) land(p, g, t, o, o.dmg, g.J * o.n / (g.pellets || 1), hard);
}
/* one bullet: { t: what it met, at, dir, dmg, on: the metal of a car it went into, as drawn (holes.js) } */
function bullet(e, p, g, d, hard) {
  const FAR = 160, own = p.seat?.to, h = G.phys.castRayAndGetNormal(new G.R.Ray(p.eye, d), FAR, true, undefined, HITS(), undefined, e.body || undefined, c => !c.isSensor() && c.parent()?.userData?.id !== own && !skinned(c.parent()?.userData)); let far = h ? h.timeOfImpact : FAR, who = null, head = 1, held = false, on = see(p.eye, d, far, { skip: own });
  for (const x of on?.panes || []) { const was = x.own.state.glass?.[x.name]?.[0] || 0; smashGlass(x.own, x.name, hard || was ? 2 : 1, x.at); if ((x.own.state.glass?.[x.name]?.[0] || 0) === was) { far = x.t; on = null; held = true; G.sfx.play('metal_dent', x.p, .6, 1.6); break; } } if (on?.own) far = on.t; else on = null;       // a pane that does not give (armour) stops it
  for (const o of G.players.values()) { if (o === p || o.id === p.id || o.dead) continue; v.copy(o.pos).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far) continue; w.copy(p.eye).addScaledVector(d, t).sub(o.pos); w.y = Math.max(0, Math.abs(w.y) - .55); if (w.length() < .3) { far = t; who = o; } }
  const blk = held ? null : on ? on.car || on.own : h?.collider.parent()?.userData; for (const f of G.marks || []) for (const o of f()) { v.copy(o.at).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far + (blk === o.car ? 2.2 : 0)) continue; w.copy(p.eye).addScaledVector(d, t).sub(o.at); if (w.length() < o.r) { far = t; who = o.e; } }      // drivers of other cars, through their windows and doors
  let near = null; if (!who && !is(blk, 'mob')) for (const m of G.mobs?.list || []) { const e1 = m.e; if (e1.gone || !(e1.state.hp > 0)) continue; v.copy(e1.p).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far + .2 || t > 60) continue; w.copy(p.eye).addScaledVector(d, t).sub(e1.p); w.y = Math.max(0, Math.abs(w.y) - m.c); if (w.length() < m.k.r + (g.pellets ? .03 : .1 + Math.min(.08, t * .004))) { far = Math.max(.3, t - m.k.r); near = e1; } }      // a hair's breadth past somebody counts
  const at = p.eye.clone().addScaledVector(d, far), t = who || near || blk || null, m = is(t, 'mob') && t.sag; if (m && (at.y - t.p.y + m.c) / (2 * m.c) > .72) head = g.pellets ? 1.25 : 1.6; if (h || on) emit('shotat', at); if (on && t !== blk && at.distanceTo(p.eye) < on.t) on = null;
  return { t, who, on, at, dir: d.clone(), dmg: g.dmg * head * (g.pellets ? lerp(1, .3, clamp((far - 9) / 28)) : lerp(1, .7, clamp((far - 50) / 100))) };
}
function land(p, g, t, o, dmg, J, hard) {
  const { at, dir } = o; if (o.who) return void emit('hit', o.who, dmg * .8, dir, p, null);
  if (is(t, 'mob')) { const look = p.look; p.look = { e: t, p: at }; emit('hit', t, dmg, dir, p, null, J); p.look = look; return; }
  const b = t.body; if (b && !t.def.fixed && !t.mount) b.applyImpulseAtPoint({ x: dir.x * J * .7, y: dir.y * J * .7 + J * .12, z: dir.z * J * .7 }, at, true);
  if (!t.def.fixed || t.def.shot) { const look = p.look; p.look = { e: t, p: at }; emit('hit', t, dmg, dir, p, null); p.look = look; }
}
/* Metal. A bullet makes a hole and hardly a dent; at a slant it glances off (always, no dice); thick things (bumper, engine, exhaust) only get a pit. A rifle goes through the whole car unless a machine is in the way.
   A load of shot from close by caves the panel in and tears it open, from further off every pellet makes its own small hole. t: the car, or a panel that lies about */
const SLANT = { p: .28, r: .16, s: .3 }, SIZE = { p: .0125, r: .0145, s: .0085 };
function flat(c, P) { const n = P.mount?.slot; if (P.kind === 'wheelScout' || P.state.flat || !P.def.tags.includes('part') || !c.state.faults) return; P.state.flat = 1; touch(P); if (n) c.state.faults['puncture:' + n] = 1; touch(c); G.sfx.play('valve', P.mesh.getWorldPosition(w), .8); }
function pierce(t, o, g, dmg, en) {
  const { on, dir } = o, car = on.car, own = on.own, k = g.ammo, big = dmg > 100; if (round(own)) { G.sfx.play('metal_dent', on.p, .6, 1.4); if (car) flat(car, own); return; }
  if (Math.abs(dir.dot(on.n)) < SLANT[k]) { scar(on, GRAZE, k === 's' ? .012 : .017, dir); G.sfx.play('clang', on.p, .35, 2.1 + rand() * .5); if (car) batter(car, on.p, dir, { on, en: en * .2, shot: true }); return; }
  const thin = sheet(on) && !(car && G.cars[car.state.body]?.shut) && own.kind !== 'turret'; scar(on, thin ? HOLE : PIT, SIZE[k] * (big ? 1.5 : 1)); if (k !== 's' || rand() < .4) G.sfx.play('metal_dent', on.p, .55, 1.5 + rand() * .2); if (!car) return;
  batter(car, on.p, dir, { on, en, deep: big ? .025 : 0, w: .09, shot: true }); if (!thin || k === 's' && o.at.distanceTo(o.eye) > 7) return; const stop = inside(car, on.p, dir, k === 'r' ? 6 : .5, en); if (k !== 'r' || stop) return;
  const back = see(v.copy(on.p).addScaledVector(dir, 9).clone(), dir.clone().negate(), 9, { only: car }); for (const x of back?.panes || []) smashGlass(x.own, x.name, 2, x.at); if (back?.own && on.p.distanceTo(back.p) > .12 && sheet(back)) scar(back, OUT, SIZE.r * (big ? 1.8 : 1.35));      // and out on the other side
}
function shell(t, l, g, p) {
  const b = t.body; for (const o of l) { o.eye = p.eye; o.at = o.on.p; } if (b && !t.def.fixed && !t.mount) { const J = g.J * l.length / (g.pellets || 1), { at, dir } = l[0]; b.applyImpulseAtPoint({ x: dir.x * J * .7, y: dir.y * J * .7 + J * .12, z: dir.z * J * .7 }, at, true); }
  if (!g.pellets) { for (const o of l) pierce(t, o, g, o.dmg, o.dmg * .2); return; }
  const c = V(), body = l.filter(o => !round(o.on.own)); let dmg = 0, r = 0; for (const o of body) { c.addScaledVector(o.at, 1 / body.length); dmg += o.dmg; } for (const o of body) r += o.at.distanceTo(c) / body.length; const near = body.reduce((x, o) => !x || o.at.distanceTo(c) < x.at.distanceTo(c) ? o : x, null);
  let rip = 0; if (near && body.length > 3 && r < .3) { rip = Math.max(0, dmg * .0007 * (1 - r / .2)); if (rip < .03 || !sheet(near.on)) rip = 0; const deep = dmg * .0012 / (1 + r * 2), wide = clamp(.1 + r * 1.2, .13, .5); if (near.on.car) { batter(near.on.car, near.at, near.dir, { on: near.on, deep, w: wide, en: dmg * .5, rip, shot: true }); if (sheet(near.on)) inside(near.on.car, near.at, near.dir, .5, dmg * .5); } else { dent(near.on.own.state, near.on.p0, near.on.n0.clone().negate(), deep, wide, .3, rip); touch(near.on.own); G.sfx.play('metal_crunch', near.at, .7); } }
  let n = 0; for (const o of l) if (!(rip && o !== near && o.at.distanceTo(near.at) < rip * 1.1) && !(rip && o === near) && n++ < 10) pierce(t, o, g, o.dmg, body.length > 3 && r < .3 ? .5 : o.dmg * .3);
}
/* the click, for the one who clicked: no waiting for the host */
function boom(e, p, dir, seed) {
  const g = e.def.gun, own = p.seat?.to, from = muzzle(e, g); spread(dir, wide(p, g, e), g.pellets || 1, seed).forEach((d, i) => streak(from, p.eye, d, g, e, own, i % 2 === 0)); if (!G.host) G.sfx.play(g.snd, p.eye, 1, (g.pitch || 1) * (.97 + rand() * .06)); kicked(e, g);
  if (g.shove && !p.seat && !e.mount) { p.vel.x -= dir.x * g.shove; p.vel.z -= dir.z * g.shove; if (dir.y < -.5 && g.shove > 3) { p.vel.y = Math.min(8.5, Math.max(0, p.vel.y) - dir.y * g.shove * 1.3); p.grounded = false; } }      // both barrels into the ground are a jump
}
/* ---------- aiming: right click. In a car it takes you out of your own window; whoever shoots from inside loses the glass first ---------- */
const carOf = p => { const c = p.seat && get(p.seat.to); return c?.def.parts ? c : null; };
const aims = p => { const g = !p.dead && gunOf(p)?.def.gun; return g ? p === G.me ? !input.owner && !p.mouseWait && input.held('Mouse2') : !!p.aim : false; };
function out(p) { const c = aims(p) && carOf(p), s = c && c.def.seats(c)[p.seat.i]; return s && !s.roof && !s.shut && !s.turret && !gunOf(p)?.mount ? Math.sign(s.at[0]) || Math.sign(p.lean) || 1 : 0; }
const carOf2 = e => { while (e?.mount) e = get(e.mount.to); return e; };
const ry = new T.Ray(), im = new T.Matrix4(), hitAt = V();
function glass(c, from, dir, hard, far) {                               // the nearest pane on the way
  let best = null, bd = far; c.mesh.updateWorldMatrix(true, true);
  for (const own of [c, ...Object.values(c.rt.slots)]) for (const m of own?.mesh ? panes(own) : []) { if ((own.state.glass?.[m.name]?.[0] || 0) > 1 || isDown(m)) continue; m.geometry.boundingBox || m.geometry.computeBoundingBox(); ry.origin.copy(from); ry.direction.copy(dir); ry.applyMatrix4(im.copy(m.matrixWorld).invert()); if (!ry.intersectBox(m.geometry.boundingBox, hitAt)) continue; const l = hitAt.applyMatrix4(m.matrixWorld).distanceTo(from); if (l < bd) { bd = l; best = [own, m.name]; } }
  if (best) smashGlass(best[0], best[1], hard || best[0].state.glass?.[best[1]]?.[0] ? 2 : 1); return best ? bd : 1e9;
}
function ownGlass(p, dir, hard) { const c = carOf(p), s = c?.def.seats(c)[p.seat.i]; if (c && !s.roof && Math.abs(p.lean) <= .6) glass(c, p.eye, dir, hard, 3); }
const uses = (e, p) => { const g = e.def.gun, a = [{ id: 'none', key: 'Mouse0', icon: null, run() {} }, { id: 'none', key: 'Mouse2', icon: null, run() {} }]; if (!e.state.re && e.state.ammo < g.cap && spare(p, g)) a.push({ id: 'reload', key: 'KeyR', icon: e.state.ammo <= g.cap / 3 ? 'turn' : null, text: 'Reload' }); return a; };
G.guns = { uses, take, out, aims, act(e, id, p, arg) { if (id === 'fire') fire(e, p, arg); else if (id === 'reload' && gunOf(p) === e) reload(e, p); },
  // a gun welded to a car: from where it is, where it points. p: the driver, whose bullets they are
  bolted(e, p, at, dir) { const s = Object.create(p); Object.defineProperties(s, { eye: { value: at }, dir: { value: dir }, aimK: { value: 1 }, seat: { value: p.seat }, look: { value: null, writable: true } }); e.bolted = p.id; fire(e, s, [...dir.toArray(), rand() * 1e5 | 0], true); } };

/* ---------- Sags carry things in their stuffing now and then, more often far out ---------- */
on('sagdown', e => {
  if (!G.host || !G.items || e.sag?.byDepot) return; const km = Math.max(0, (e.p.z + G.origin.z) / 1000), r = rand(), ammo = .05 + clamp(km / 60) * .13, arms = .035 + clamp(km / 80) * .03; let kind = null, state; if (r < ammo) { kind = G.items.boxed(rand, km); state = { n: Math.round((3 + rand() * (4 + clamp(km / 40) * 5)) * (kind === 'ammobox_shell' ? .8 : 1.6)) }; } else if (r < ammo + arms) { if (rand() < clamp(km / 45, 0, .6)) { kind = G.items.armed(rand, km); state = { ammo: Math.ceil(G.defs[kind].gun.cap * rand() * .6) }; } else { const l = Object.values(G.defs).filter(k => k.mine && k.melee && k.mass < 5); kind = l[Math.floor(rand() * l.length)].kind; } }
  if (kind) spawn(kind, { pos: [e.p.x, e.p.y + .35, e.p.z], state, vel: [rand() - .5, 1.6, rand() - .5] });
});

/* ---------- your finger, and what everybody sees ---------- */
let cd = 0, trig = 0, back = 0, shots = Math.floor(rand() * 9e4);
system({ name: 'trigger', order: 6, frame(dt) {                          // before the player's own system, so the mouse is still fresh
    const p = G.me, e = p && gunOf(p), g = e?.def.gun; cd -= dt; trig = input.pressed('Mouse0') ? .22 : trig - dt; if (back > .0004 && p) { const k = back * (1 - Math.exp(-8 * dt)); back -= k; p.pitch = clamp(p.pitch + k * .72, -1.5, 1.5); }
    if (!g || p.dead || input.owner || p.mouseWait || cd > 0 || e.state.re && !(g.one && e.state.ammo > 0) || !(g.auto && e.state.ammo > 0 ? input.held('Mouse0') : trig > 0)) return;
    const full = e.state.ammo > 0 && (e.last !== e.state.ammo || G.time - (e.lastT || 0) > .5 || G.host); trig = 0; cd = g.time; const dir = p.dir.clone(), seed = ++shots; if (full) { e.last = e.state.ammo; e.lastT = G.time; boom(e, p, dir, seed); const k = g.kick * lax(e).k * (1 - .3 * (p.aimK || 0)); p.pitch = clamp(p.pitch - k, -1.5, 1.5); p.yaw += (rand() - .5) * g.kick * lax(e).k * .55; back += k; } act(e, 'fire', [...dir.toArray().map(k => +k.toFixed(4)), seed]);
  } });
system({ name: 'guns', order: 61,
  fixed() { for (const p of G.players.values()) p.aimK = damp(p.aimK || 0, aims(p) && !(gunOf(p)?.state.re) ? 1 : 0, gunOf(p)?.def.gun?.scope ? 8 : 14, STEP); if (!G.host) return; for (const e of loading) { const p = G.players.get(e.reBy), g = e.def.gun; if (!p || gunOf(p) !== e && !(e.mount && e.bolted === e.reBy && p.seat) || e.gone) { e.reT = 0; e.state.re = 0; touch(e); loading.delete(e); continue; } if (G.time < e.reT) continue; const B = G.pockets.bag(p), have = B?.state.ammo[g.ammo] || 0, n = Math.min(g.one ? 1 : g.cap - e.state.ammo, have); e.state.ammo += n; if (B) { B.state.ammo[g.ammo] = have - n; touch(B); } touch(e); if (g.one && e.state.ammo < g.cap && have - n > 0) { e.reT = G.time + g.reload; G.sfx.play('gun_load', p.eye, .6, 1.25 + rand() * .15); continue; } e.reT = 0; e.state.re = 0; loading.delete(e); G.sfx.play('gun_dry', p.eye, .7, 1.2); } },
  frame(dt) {
    { const g = !G.me?.dead && gunOf(G.me)?.def.gun, k = 1 + (G.me?.aimK || 0) * ((g?.zoom || 1.3) - 1), c = G.camera; if (Math.abs(k - c.zoom) > .002 || (k === 1 && c.zoom !== 1)) { c.zoom = k < 1.004 ? 1 : k; c.updateProjectionMatrix(); } }
    for (const o of guns) {
      const s = o.state, u = o.mesh.userData, mine = G.me && o.id === G.me.held && !G.chase && !G.view; if (o.kSeen !== s.k) { o.kSeen = s.k; const at0 = o.mount && get(o.mount.to), w8 = G.gunseat.holds(at0) ? G.gunseat.gunner(at0) : null; if (s.to && at0 && !w8 && !G.gunseat.holds(at0)) { const g = o.def.gun, from = muzzle(o, g), c = carOf2(o); w.set(s.to[0] - G.origin.x, s.to[1], s.to[2] - G.origin.z).sub(from).normalize(); spread(w, g.pellets ? g.spread * .85 : 0, g.pellets || 1, s.sd || s.k).forEach((d, i) => streak(from, from, d, g, o, c?.id, i % 2 === 0)); } const p = w8 || G.players.get(o.holder); if (s.to && o.mesh.visible && (!o.mount || w8) && p && p !== G.me && p.eye) { const g = o.def.gun, from = muzzle(o, g); o.kickT = 1; w.set(s.to[0] - G.origin.x, s.to[1], s.to[2] - G.origin.z).sub(p.eye).normalize(); spread(w, g.pellets ? g.spread * .85 : 0, g.pellets || 1, s.sd || s.k).forEach((d, i) => streak(from, p.eye, d, g, o, p.seat?.to, i % 2 === 0)); } }
      if (!mine && !o.mount && u.solid && (o.kickT > 0 || s.re || o.dip > .01)) { o.kickT = Math.max(0, (o.kickT || 0) - dt * 9); o.dip = (o.dip || 0) + ((s.re ? 1 : 0) - (o.dip || 0)) * (1 - Math.exp(-9 * dt)); u.solid.position.z = o.kickT * .05; u.solid.rotation.set(o.kickT * .12 - o.dip * .5, 0, o.dip * .45); }
    }
  } });
