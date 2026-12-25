// Guns. items.js says what each one is (def.gun), this pulls the trigger. The host decides what a shot hits; everybody sees the flash and the line, from state.k and state.to.
// Bullets are two kinds, pistol and rifle, and live in the satchel (pockets.js), not in a slot. state = { ammo in the gun, k shots so far, to where the last one went, re reloading }
import * as T from 'three';
import { G, STEP, LAYER, layers, spawn, remove, system, on, emit, get, is, touch, act } from '../core.js';
import { drop } from '../player.js';
import { input } from '../input.js';
import { clamp, lerp, damp } from '../lib.js';
import { panes, smashGlass } from '../carwreck.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), d = V(), q = new T.Quaternion(), rand = Math.random, loading = new Set(), guns = new Set(), spare = (p, g) => G.pockets?.bag(p)?.state.ammo[g.ammo] || 0;
on('spawn', e => { if (e.def.gun) { guns.add(e); e.kSeen = e.state.k; } }); on('remove', e => { guns.delete(e); loading.delete(e); });

function take(p, e) { const B = G.pockets?.bag(p); if (!G.host || !B || e.gone || !(e.state.n > 0)) return; B.state.ammo[e.kind === 'ammobox_pistol' ? 'p' : 'r'] += Math.min(60, Math.round(e.state.n)); touch(B); e.state.n = 0; if (p.held === e.id) drop(p); e.holder = null; G.sfx.play('gun_load', p.eye, .5, 1.3); G.sfx.play('pocket', p.eye, .7); remove(e); }
on('grab', (p, e) => { if (G.host && is(e, 'ammo')) take(p, e); });

/* ---------- on the host ---------- */
function reload(e, p) { const g = e.def.gun; if (e.reT || e.state.ammo >= g.cap || !spare(p, g)) return false; e.reT = G.time + g.reload; e.reBy = p.id; e.state.re = 1; touch(e); loading.add(e); G.sfx.play('gun_load', p.eye, .7, .8); return true; }
function fire(e, p, arg) {
  const s = e.state, g = e.def.gun; if (e.holder !== p.id || e.reT || G.time < (e.next || 0) - .02) return; if (!Array.isArray(arg) || arg.length !== 3 || !arg.every(Number.isFinite)) return; if (!(s.ammo > 0)) { e.next = G.time + .25; if (!reload(e, p)) G.sfx.play('gun_dry', p.eye, .8); return; }
  e.next = G.time + g.time; s.ammo--; s.k = (s.k || 0) + 1; d.set(...arg); if (d.lengthSq() < .1) d.copy(p.dir); d.normalize(); const ride = carOf(p)?.body?.linvel(), sp = g.spread * lerp(1, .35, p.aimK || 0) * (1 + (ride ? clamp(Math.hypot(ride.x, ride.z) / 30) : clamp(Math.hypot(p.vel.x, p.vel.z) / 6) * 1.5)) * (p.crouch || p.duck > .3 ? .6 : 1); d.x += (rand() - .5) * 2 * sp; d.y += (rand() - .5) * 2 * sp; d.z += (rand() - .5) * 2 * sp; d.normalize(); ownGlass(p, d, g.ammo === 'r');
  const FAR = 160, own = p.seat?.to, h = G.phys.castRayAndGetNormal(new G.R.Ray(p.eye, d), FAR, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.MOB), undefined, e.body || undefined, c => !c.isSensor() && c.parent()?.userData?.id !== own); let far = h ? h.timeOfImpact : FAR, who = null;
  for (const o of G.players.values()) { if (o === p || o.dead) continue; v.copy(o.pos).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far) continue; w.copy(p.eye).addScaledVector(d, t).sub(o.pos); w.y = Math.max(0, Math.abs(w.y) - .55); if (w.length() < .3) { far = t; who = o; } }
  const blk = h?.collider.parent()?.userData; for (const f of G.marks || []) for (const o of f()) { v.copy(o.at).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far + (blk === o.car ? 2.2 : 0)) continue; w.copy(p.eye).addScaledVector(d, t).sub(o.at); if (w.length() < o.r) { far = t; who = o.e; } }      // drivers of other cars, through their windows and doors
  let near = null; if (!who && !is(blk, 'mob')) for (const m of G.mobs?.list || []) { const e1 = m.e; if (e1.gone || !(e1.state.hp > 0)) continue; v.copy(e1.p).sub(p.eye); const t = v.dot(d); if (t < .3 || t > far + .2 || t > 60) continue; w.copy(p.eye).addScaledVector(d, t).sub(e1.p); w.y = Math.max(0, Math.abs(w.y) - m.c); if (w.length() < m.k.r + .1 + Math.min(.08, t * .004)) { far = Math.max(.3, t - m.k.r); near = e1; } }      // a hair's breadth past somebody counts
  const at = v.copy(p.eye).addScaledVector(d, far).clone(), dir = d.clone(), t = who || near || h?.collider.parent()?.userData || null; s.to = [+(at.x + G.origin.x).toFixed(2), +at.y.toFixed(2), +(at.z + G.origin.z).toFixed(2)]; touch(e); G.sfx.play(g.snd, p.eye, 1, .96 + rand() * .08); emit('noise', p.eye.clone(), g.ammo === 'r' ? 1 : .8, p); if (e.body) { const m = e.body.mass() * (1.6 + g.kick * 12); e.body.applyImpulse({ x: -dir.x * m, y: m * .3, z: -dir.z * m }, true); }
  if (!t) { if (h) G.breaks?.mist(at, '#c9ab7c', 5, 1.8, .06); return; } if (who) return void emit('hit', who, g.dmg * .8, dir, p, null);
  if (is(t, 'mob')) { const look = p.look; p.look = { e: t, p: at }; emit('hit', t, g.dmg * lerp(1, .6, clamp((far - 40) / 100)), dir, p, null, g.J); p.look = look; return; }
  const b = t.body; if (b && !t.def.fixed && !t.mount) b.applyImpulseAtPoint({ x: dir.x * g.J * .35, y: dir.y * g.J * .35, z: dir.z * g.J * .35 }, at, true);
  if (t.def.parts) { const c = t.rt?.cols?.get(h.collider.handle), P = c?.slot?.startsWith('wheel') && t.rt.slots[c.slot]; G.breaks?.mist(at, '#ffd9a0', 6, 3, .02); G.sfx.play('metal_dent', at, .6, 1.4); if (P && !P.state.flat && 'faults' in t.state && P.def.tags.includes('part')) { P.state.flat = 1; touch(P); (t.state.faults ||= {})['puncture:' + c.slot] = 1; touch(t); G.sfx.play('valve', at, .8); } return; }
  G.breaks?.mist(at, '#d8c3a0', 4, 2, .04); if (!t.def.fixed) emit('hit', t, g.dmg, dir, p, null);
}
/* ---------- aiming: right click. In a car it takes you out of your own window; whoever shoots from inside loses the glass first ---------- */
const carOf = p => { const c = p.seat && get(p.seat.to); return c?.def.parts ? c : null; };
const aims = p => { const g = !p.dead && get(p.held)?.def.gun; return g ? p === G.me ? !input.owner && !p.mouseWait && input.held('Mouse2') : !!p.aim : false; };
function out(p) { const c = aims(p) && carOf(p), s = c && c.def.seats(c)[p.seat.i]; return s && !s.roof ? Math.sign(s.at[0]) || Math.sign(p.lean) || 1 : 0; }
const ry = new T.Ray(), im = new T.Matrix4(), hitAt = V();
function ownGlass(p, dir, hard) {
  const c = carOf(p), s = c?.def.seats(c)[p.seat.i]; if (!c || s.roof || Math.abs(p.lean) > .6) return; let best = null, bd = 3; c.mesh.updateWorldMatrix(true, true);
  for (const own of [c, ...Object.values(c.rt.slots)]) for (const m of own?.mesh ? panes(own) : []) { if ((own.state.glass?.[m.name]?.[0] || 0) > 1) continue; m.geometry.boundingBox || m.geometry.computeBoundingBox(); ry.origin.copy(p.eye); ry.direction.copy(dir); ry.applyMatrix4(im.copy(m.matrixWorld).invert()); if (!ry.intersectBox(m.geometry.boundingBox, hitAt)) continue; const l = hitAt.applyMatrix4(m.matrixWorld).distanceTo(p.eye); if (l < bd) { bd = l; best = [own, m.name]; } }
  if (best) smashGlass(best[0], best[1], hard || best[0].state.glass?.[best[1]]?.[0] ? 2 : 1);
}
const uses = (e, p) => { const g = e.def.gun, a = [{ id: 'none', key: 'Mouse0', icon: null, run() {} }, { id: 'none', key: 'Mouse2', icon: null, run() {} }]; if (!e.state.re && e.state.ammo < g.cap && spare(p, g)) a.push({ id: 'reload', key: 'KeyR', icon: e.state.ammo <= g.cap / 3 ? 'turn' : null, text: 'Reload' }); return a; };
G.guns = { uses, take, out, aims, act(e, id, p, arg) { if (id === 'fire') fire(e, p, arg); else if (id === 'reload' && e.holder === p.id) reload(e, p); } };

/* ---------- Sags carry things in their stuffing now and then, more often far out ---------- */
on('sagdown', e => {
  if (!G.host || !G.items) return; const km = Math.max(0, (e.p.z + G.origin.z) / 1000), r = rand(), ammo = .05 + clamp(km / 60) * .13, arms = .035 + clamp(km / 80) * .03; let kind = null, state; if (r < ammo) { kind = G.items.boxed(rand, km); state = { n: 3 + Math.floor(rand() * (4 + clamp(km / 40) * 5)) }; } else if (r < ammo + arms) { if (rand() < clamp(km / 45, 0, .6)) { kind = G.items.armed(rand, km); state = { ammo: Math.ceil(G.defs[kind].gun.cap * rand() * .6) }; } else { const l = Object.values(G.defs).filter(k => k.mine && k.melee && k.mass < 5); kind = l[Math.floor(rand() * l.length)].kind; } }
  if (kind) spawn(kind, { pos: [e.p.x, e.p.y + .35, e.p.z], state, vel: [rand() - .5, 1.6, rand() - .5] });
});

/* ---------- your finger, and what everybody sees ---------- */
let cd = 0, trig = 0, back = 0, light = null, flash = null; const lines = [], LN = 10; let next = 0;
function star() { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'); g.translate(32, 32); const r = g.createRadialGradient(0, 0, 1, 0, 0, 30); r.addColorStop(0, '#fff'); r.addColorStop(.25, '#ffe7a0'); r.addColorStop(.6, 'rgba(255,150,50,.6)'); r.addColorStop(1, 'rgba(255,110,30,0)'); g.fillStyle = r; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, l = i % 2 ? 12 : 31; g.lineTo(Math.cos(a) * l, Math.sin(a) * l); } g.fill(); return new T.CanvasTexture(c); }
system({ name: 'trigger', order: 6, frame(dt) {                          // before the player's own system, so the mouse is still fresh
    const p = G.me, e = p && get(p.held), g = e?.def.gun; cd -= dt; trig = input.pressed('Mouse0') ? .22 : trig - dt; if (back > .0004 && p) { const k = back * (1 - Math.exp(-7 * dt)); back -= k; p.pitch = clamp(p.pitch + k * .7, -1.5, 1.5); }
    if (g && !p.dead && !input.owner && !p.mouseWait && cd <= 0 && !e.state.re && (g.auto && e.state.ammo > 0 ? input.held('Mouse0') : trig > 0)) { cd = g.time; trig = 0; act(e, 'fire', p.dir.toArray().map(k => +k.toFixed(4))); if (e.state.ammo > 0 || e.kSeen !== e.state.k) { p.pitch = clamp(p.pitch - g.kick * (1 - .3 * (p.aimK || 0)), -1.5, 1.5); p.yaw += (rand() - .5) * g.kick * .5; back += g.kick; emit('recoil', p, clamp(g.kick * 5, .1, .5)); } }
  } });
system({ name: 'guns', order: 61,
  init() { light = new T.PointLight('#ffc06a', 0, 14, 1.6); flash = new T.Sprite(new T.SpriteMaterial({ map: star(), blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); flash.visible = false; flash.userData.ghost = true; G.scene.add(light, flash); for (let i = 0; i < LN; i++) { const m = new T.Mesh(new T.BoxGeometry(1, 1, 1).translate(0, 0, .5), new T.MeshBasicMaterial({ color: '#ffe2a0', transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending })); m.visible = false; m.frustumCulled = false; m.userData.ghost = true; G.scene.add(m); lines.push({ m, t: 9 }); } },
  fixed() { for (const p of G.players.values()) p.aimK = damp(p.aimK || 0, aims(p) ? 1 : 0, 11, STEP); if (!G.host) return; for (const e of loading) { const p = G.players.get(e.reBy), g = e.def.gun; if (!p || e.holder !== e.reBy || e.gone) { e.reT = 0; e.state.re = 0; touch(e); loading.delete(e); continue; } if (G.time < e.reT) continue; const B = G.pockets.bag(p), n = Math.min(g.cap - e.state.ammo, B?.state.ammo[g.ammo] || 0); e.state.ammo += n; if (B) { B.state.ammo[g.ammo] -= n; touch(B); } e.reT = 0; e.state.re = 0; touch(e); loading.delete(e); G.sfx.play('gun_dry', p.eye, .7, 1.2); } },
  frame(dt) {
    { const k = 1 + (G.me?.aimK || 0) * .4, c = G.camera; if (Math.abs(k - c.zoom) > .002 || (k === 1 && c.zoom !== 1)) { c.zoom = k < 1.004 ? 1 : k; c.updateProjectionMatrix(); } }
    light.intensity = Math.max(0, light.intensity - dt * 900); if (flash.visible && (flash.t -= dt) < 0) flash.visible = false;
    for (const o of guns) {
      const s = o.state, u = o.mesh.userData; if (o.kSeen !== s.k) { o.kSeen = s.k; if (s.to && o.mesh.visible && !o.mount) { o.kickT = 1; o.mesh.updateWorldMatrix(true, false); v.set(...o.def.gun.muzzle); o.mesh.localToWorld(v); light.position.copy(v); light.intensity = 60; flash.position.copy(v); flash.scale.setScalar((o.def.gun.ammo === 'r' ? .5 : .3) * (.8 + rand() * .5)); flash.material.rotation = rand() * 6; flash.visible = true; flash.t = .045; G.breaks?.mist(v, '#cfc8bb', 3, .7, .05); w.set(s.to[0] - G.origin.x, s.to[1], s.to[2] - G.origin.z); const L = lines[next = (next + 1) % LN], len = v.distanceTo(w); if (len > 1) { L.m.position.copy(v); L.m.lookAt(w); L.m.scale.set(.012, .012, len); L.m.visible = true; L.t = 0; } } }
      if (u.solid && (o.kickT > 0 || s.re || o.dip > .01)) { o.kickT = Math.max(0, (o.kickT || 0) - dt * 9); o.dip = (o.dip || 0) + ((s.re ? 1 : 0) - (o.dip || 0)) * (1 - Math.exp(-9 * dt)); u.solid.position.z = o.kickT * .05; u.solid.rotation.set(o.kickT * .12 - o.dip * .5, 0, o.dip * .45); }
    }
    for (const L of lines) if (L.m.visible) { L.t += dt; L.m.material.opacity = .55 * (1 - L.t / .09); if (L.t > .09) L.m.visible = false; }
  } });
on('rebase', (dx, dz) => { for (const o of [light, flash, ...lines.map(l => l.m)]) if (o) { o.position.x -= dx; o.position.z -= dz; } });
