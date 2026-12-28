// Guns. items.js says what each one is (def.gun), this pulls the trigger. The host decides what a shot hits; everybody sees the flash and the line, from state.k and state.to.
// Bullets are three kinds, pistol, rifle and shells, and live in the satchel (pockets.js), not in a slot. state = { ammo in the gun, k shots so far, to where the last one went, re reloading }
// Whoever fires sees, hears and feels it in the frame of the click, on every computer (boom); the host then says who was hit.
import * as T from 'three';
import { G, STEP, LAYER, layers, spawn, remove, system, on, emit, get, is, touch, act } from '../core.js';
import { drop } from '../player.js';
import { input } from '../input.js';
import { clamp, lerp, damp } from '../lib.js';
import { panes, smashGlass, isDown } from '../carwreck.js';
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
  if (e.reT) { e.reT = 0; s.re = 0; loading.delete(e); } e.next = G.time + g.time * .94; s.ammo--; s.k = (s.k || 0) + 1; d.set(arg[0], arg[1], arg[2]); if (d.lengthSq() < .1) d.copy(p.dir); d.normalize(); const mid = d.clone(), hard = g.ammo !== 'p', sum = new Map(), car = carOf(p); ownGlass(p, mid, hard); s.sd = Math.abs(Math.round(arg[3] || s.k)) % 1e6;
  for (const dir of spread(mid, wide(p, g, e), g.pellets || 1, s.sd)) { const o = bullet(e, p, g, dir, hard); if (!s.to2) s.to2 = o.at; const S = o.t && sum.get(o.t); if (S) { S.dmg += o.dmg; S.n++; } else if (o.t) sum.set(o.t, { ...o, n: 1 }); }
  const at = s.to2; delete s.to2; s.to = [+(at.x + G.origin.x).toFixed(2), +at.y.toFixed(2), +(at.z + G.origin.z).toFixed(2)]; touch(e); G.sfx.play(g.snd, p.eye, 1, (g.pitch || 1) * (.97 + rand() * .06)); emit('noise', p.eye.clone(), hard ? 1 : .8, p); emit('shot', p);
  if (e.body && !e.mount) { const m = e.body.mass() * (1.2 + g.kick * 5); e.body.applyImpulse({ x: -mid.x * m, y: m * .3, z: -mid.z * m }, true); } if (car?.body) car.body.applyImpulseAtPoint({ x: -mid.x * g.J * 1.6, y: 0, z: -mid.z * g.J * 1.6 }, p.eye, true);      // what goes out of the window that way pushes the car the other way
  for (const [t, o] of sum) land(p, g, t, o, o.dmg, g.J * o.n / (g.pellets || 1), hard);
}
/* one bullet: { t: what it met, at, dir, dmg, col } */
function bullet(e, p, g, d, hard) {
  const FAR = 160, own = p.seat?.to, h = G.phys.castRayAndGetNormal(new G.R.Ray(p.eye, d), FAR, true, undefined, HITS(), undefined, e.body || undefined, c => !c.isSensor() && c.parent()?.userData?.id !== own); let far = h ? h.timeOfImpact : FAR, who = null, head = 1;
  for (const o of G.players.values()) { if (o === p || o.id === p.id || o.dead) continue; v.copy(o.pos).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far) continue; w.copy(p.eye).addScaledVector(d, t).sub(o.pos); w.y = Math.max(0, Math.abs(w.y) - .55); if (w.length() < .3) { far = t; who = o; } }
  const blk = h?.collider.parent()?.userData; for (const f of G.marks || []) for (const o of f()) { v.copy(o.at).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far + (blk === o.car ? 2.2 : 0)) continue; w.copy(p.eye).addScaledVector(d, t).sub(o.at); if (w.length() < o.r) { far = t; who = o.e; } }      // drivers of other cars, through their windows and doors
  let near = null; if (!who && !is(blk, 'mob')) for (const m of G.mobs?.list || []) { const e1 = m.e; if (e1.gone || !(e1.state.hp > 0)) continue; v.copy(e1.p).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far + .2 || t > 60) continue; w.copy(p.eye).addScaledVector(d, t).sub(e1.p); w.y = Math.max(0, Math.abs(w.y) - m.c); if (w.length() < m.k.r + (g.pellets ? .03 : .1 + Math.min(.08, t * .004))) { far = Math.max(.3, t - m.k.r); near = e1; } }      // a hair's breadth past somebody counts
  const at = p.eye.clone().addScaledVector(d, far), t = who || near || blk || null, m = is(t, 'mob') && t.sag; if (m && (at.y - t.p.y + m.c) / (2 * m.c) > .72) head = g.pellets ? 1.25 : 1.6; if (h) emit('shotat', at);
  return { t, who, at, dir: d.clone(), col: h?.collider, dmg: g.dmg * head * (g.pellets ? lerp(1, .3, clamp((far - 9) / 28)) : lerp(1, .7, clamp((far - 50) / 100))) };
}
function land(p, g, t, o, dmg, J, hard) {
  const { at, dir } = o; if (o.who) return void emit('hit', o.who, dmg * .8, dir, p, null);
  if (is(t, 'mob')) { const look = p.look; p.look = { e: t, p: at }; emit('hit', t, dmg, dir, p, null, J); p.look = look; return; }
  const b = t.body; if (b && !t.def.fixed && !t.mount) b.applyImpulseAtPoint({ x: dir.x * J * .7, y: dir.y * J * .7 + J * .12, z: dir.z * J * .7 }, at, true);
  if (t.def.parts) { const c = t.rt?.cols?.get(o.col.handle), P = c?.slot?.startsWith('wheel') && t.rt.slots[c.slot]; G.sfx.play('metal_dent', at, .6, 1.4); glass(t, p.eye, dir, hard, at.distanceTo(p.eye) + 1.5); if (P && !P.state.flat && 'faults' in t.state && P.def.tags.includes('part')) { P.state.flat = 1; touch(P); (t.state.faults ||= {})['puncture:' + c.slot] = 1; touch(t); G.sfx.play('valve', at, .8); } return; }
  if (!t.def.fixed || t.def.shot) { const look = p.look; p.look = { e: t, p: at }; emit('hit', t, dmg, dir, p, null); p.look = look; }
}
/* the click, for the one who clicked: no waiting for the host */
function boom(e, p, dir, seed) {
  const g = e.def.gun, own = p.seat?.to, from = muzzle(e, g); spread(dir, wide(p, g, e), g.pellets || 1, seed).forEach((d, i) => streak(from, p.eye, d, g, e, own, i % 2 === 0)); if (!G.host) G.sfx.play(g.snd, p.eye, 1, (g.pitch || 1) * (.97 + rand() * .06)); kicked(e, g);
  if (g.shove && !p.seat && !e.mount) { p.vel.x -= dir.x * g.shove; p.vel.z -= dir.z * g.shove; if (dir.y < -.5 && g.shove > 3) { p.vel.y = Math.min(8.5, Math.max(0, p.vel.y) - dir.y * g.shove * 1.3); p.grounded = false; } }      // both barrels into the ground are a jump
}
/* ---------- aiming: right click. In a car it takes you out of your own window; whoever shoots from inside loses the glass first ---------- */
const carOf = p => { const c = p.seat && get(p.seat.to); return c?.def.parts ? c : null; };
const aims = p => { const g = !p.dead && gunOf(p)?.def.gun; return g ? p === G.me ? !input.owner && !p.mouseWait && input.held('Mouse2') : !!p.aim : false; };
function out(p) { const c = aims(p) && carOf(p), s = c && c.def.seats(c)[p.seat.i]; return s && !s.roof && !gunOf(p)?.mount ? Math.sign(s.at[0]) || Math.sign(p.lean) || 1 : 0; }
const carOf2 = e => { while (e?.mount) e = get(e.mount.to); return e; };
const ry = new T.Ray(), im = new T.Matrix4(), hitAt = V();
function glass(c, from, dir, hard, far) {                               // the nearest pane on the way
  let best = null, bd = far; c.mesh.updateWorldMatrix(true, true);
  for (const own of [c, ...Object.values(c.rt.slots)]) for (const m of own?.mesh ? panes(own) : []) { if ((own.state.glass?.[m.name]?.[0] || 0) > 1 || isDown(m)) continue; m.geometry.boundingBox || m.geometry.computeBoundingBox(); ry.origin.copy(from); ry.direction.copy(dir); ry.applyMatrix4(im.copy(m.matrixWorld).invert()); if (!ry.intersectBox(m.geometry.boundingBox, hitAt)) continue; const l = hitAt.applyMatrix4(m.matrixWorld).distanceTo(from); if (l < bd) { bd = l; best = [own, m.name]; } }
  if (best) smashGlass(best[0], best[1], hard || best[0].state.glass?.[best[1]]?.[0] ? 2 : 1);
}
function ownGlass(p, dir, hard) { const c = carOf(p), s = c?.def.seats(c)[p.seat.i]; if (c && !s.roof && Math.abs(p.lean) <= .6) glass(c, p.eye, dir, hard, 3); }
const uses = (e, p) => { const g = e.def.gun, a = [{ id: 'none', key: 'Mouse0', icon: null, run() {} }, { id: 'none', key: 'Mouse2', icon: null, run() {} }]; if (!e.state.re && e.state.ammo < g.cap && spare(p, g)) a.push({ id: 'reload', key: 'KeyR', icon: e.state.ammo <= g.cap / 3 ? 'turn' : null, text: 'Reload' }); return a; };
G.guns = { uses, take, out, aims, act(e, id, p, arg) { if (id === 'fire') fire(e, p, arg); else if (id === 'reload' && gunOf(p) === e) reload(e, p); },
  // a gun welded to a car: from where it is, where it points. p: the driver, whose bullets they are
  bolted(e, p, at, dir) { const s = Object.create(p); Object.defineProperties(s, { eye: { value: at }, dir: { value: dir }, aimK: { value: 1 }, seat: { value: p.seat }, look: { value: null, writable: true } }); e.bolted = p.id; fire(e, s, [...dir.toArray(), rand() * 1e5 | 0], true); } };

/* ---------- Sags carry things in their stuffing now and then, more often far out ---------- */
on('sagdown', e => {
  if (!G.host || !G.items) return; const km = Math.max(0, (e.p.z + G.origin.z) / 1000), r = rand(), ammo = .05 + clamp(km / 60) * .13, arms = .035 + clamp(km / 80) * .03; let kind = null, state; if (r < ammo) { kind = G.items.boxed(rand, km); state = { n: Math.round((3 + rand() * (4 + clamp(km / 40) * 5)) * (kind === 'ammobox_shell' ? .8 : 1.6)) }; } else if (r < ammo + arms) { if (rand() < clamp(km / 45, 0, .6)) { kind = G.items.armed(rand, km); state = { ammo: Math.ceil(G.defs[kind].gun.cap * rand() * .6) }; } else { const l = Object.values(G.defs).filter(k => k.mine && k.melee && k.mass < 5); kind = l[Math.floor(rand() * l.length)].kind; } }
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
      const s = o.state, u = o.mesh.userData, mine = G.me && o.id === G.me.held && !G.chase && !G.view; if (o.kSeen !== s.k) { o.kSeen = s.k; const at0 = o.mount && get(o.mount.to), w8 = at0?.kind === 'gunseat' ? G.gunseat.gunner(at0) : null; if (s.to && at0 && !w8 && at0.kind !== 'gunseat') { const g = o.def.gun, from = muzzle(o, g), c = carOf2(o); w.set(s.to[0] - G.origin.x, s.to[1], s.to[2] - G.origin.z).sub(from).normalize(); spread(w, g.pellets ? g.spread * .85 : 0, g.pellets || 1, s.sd || s.k).forEach((d, i) => streak(from, from, d, g, o, c?.id, i % 2 === 0)); } const p = w8 || G.players.get(o.holder); if (s.to && o.mesh.visible && (!o.mount || w8) && p && p !== G.me && p.eye) { const g = o.def.gun, from = muzzle(o, g); o.kickT = 1; w.set(s.to[0] - G.origin.x, s.to[1], s.to[2] - G.origin.z).sub(p.eye).normalize(); spread(w, g.pellets ? g.spread * .85 : 0, g.pellets || 1, s.sd || s.k).forEach((d, i) => streak(from, p.eye, d, g, o, p.seat?.to, i % 2 === 0)); } }
      if (!mine && !o.mount && u.solid && (o.kickT > 0 || s.re || o.dip > .01)) { o.kickT = Math.max(0, (o.kickT || 0) - dt * 9); o.dip = (o.dip || 0) + ((s.re ? 1 : 0) - (o.dip || 0)) * (1 - Math.exp(-9 * dt)); u.solid.position.z = o.kickT * .05; u.solid.rotation.set(o.kickT * .12 - o.dip * .5, 0, o.dip * .45); }
    }
  } });
