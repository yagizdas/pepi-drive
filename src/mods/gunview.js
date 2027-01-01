// A gun in your own hands. The body of a held thing lags and knocks about, which is right for a jerrycan and wrong for a gun: so in first person the drawing sits firmly in front of the eye and moves by itself: sway, steps, recoil on a spring, aiming, reloading, walls.
// Also everything a shot leaves behind on every computer: flash, line, sparks, dust, holes, empty cases. Nothing here decides who is hit (guns.js does).
import * as T from 'three';
import { G, LAYER, layers, system, on, get, ray, is } from '../core.js';
import { clamp, damp, lerp, smooth, rng } from '../lib.js';
import { mist } from './breaks.js';
import { see, guess, sheet, skinned, HOLE, PIT, GRAZE } from '../holes.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), n = V(), q = new T.Quaternion(), eu = new T.Euler(), m4 = new T.Matrix4(), ONE = V(1, 1, 1), NONE = new T.Matrix4().makeScale(0, 0, 0), rand = Math.random, snd = (s, p, k, r) => G.sfx.play(s, p, k, r);

/* ---------- where the bullets go: the same on every computer, because it hangs on the number of the shot ---------- */
export function spread(d, wide, count, seed) {
  const r = rng(seed * 7919 + 13), x = V(-d.z, 0, d.x); if (x.lengthSq() < 1e-4) x.set(1, 0, 0); x.normalize(); const y = V().crossVectors(x, d).normalize(), out = [];
  for (let i = 0; i < count; i++) { const t = r() * 6.2832, l = wide * (count > 1 ? Math.sqrt((i + r()) / count) : Math.sqrt(r())); out.push(d.clone().addScaledVector(x, Math.cos(t) * l).addScaledVector(y, Math.sin(t) * l).normalize()); } return out;
}

/* ---------- what stays behind ---------- */
const HOLES = 60, CASES = 26, LN = 22; let holes, cases, light, flash, hi = 0, ci = 0, li = 0; const spots = [], shells = Array.from({ length: CASES }, () => ({ t: 99, p: V(), v: V(), r: V(), w: V(), y: 0, n: 0, s: V(1, 1, 1) })), lines = [];
const pic = (size, f) => { const c = document.createElement('canvas'); c.width = c.height = size; f(c.getContext('2d'), size); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
const star = () => pic(64, g => { g.translate(32, 32); const r = g.createRadialGradient(0, 0, 1, 0, 0, 30); r.addColorStop(0, '#fff'); r.addColorStop(.25, '#ffe7a0'); r.addColorStop(.6, 'rgba(255,150,50,.6)'); r.addColorStop(1, 'rgba(255,110,30,0)'); g.fillStyle = r; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, l = i % 2 ? 11 : 31 - (i % 3) * 6; g.lineTo(Math.cos(a) * l, Math.sin(a) * l); } g.fill(); });
const crater = () => pic(64, g => { const r = rng(5); g.translate(32, 32); const k = g.createRadialGradient(0, 0, 4, 0, 0, 30); k.addColorStop(0, 'rgba(20,16,13,.75)'); k.addColorStop(.45, 'rgba(50,40,32,.34)'); k.addColorStop(1, 'rgba(60,48,38,0)'); g.fillStyle = k; g.fillRect(-32, -32, 64, 64); g.fillStyle = '#0b0908'; g.beginPath(); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283, l = 7 + r() * 4; g.lineTo(Math.cos(a) * l, Math.sin(a) * l); } g.fill(); g.strokeStyle = 'rgba(16,12,10,.7)'; g.lineWidth = 1.2; for (let i = 0; i < 7; i++) { const a = r() * 6.283, l = 14 + r() * 13; g.beginPath(); g.moveTo(Math.cos(a) * 7, Math.sin(a) * 7); g.lineTo(Math.cos(a + r() * .3) * l, Math.sin(a + r() * .3) * l); g.stroke(); } });
function hole(p, nn, size) { m4.compose(a.copy(p).addScaledVector(nn, .006), q.setFromUnitVectors(b.set(0, 0, 1), nn).multiply(new T.Quaternion().setFromAxisAngle(b, rand() * 6.28)), n.setScalar(size)); holes.setMatrixAt(hi, m4); spots[hi] = m4.clone(); hi = (hi + 1) % HOLES; holes.instanceMatrix.needsUpdate = true; holes.visible = true; }
/* One bullet as everybody sees it: the line, and what it does to whatever it meets. */
export function streak(from, eye, d, g, skip, own, heavy) {
  const r = new G.R.Ray(eye, d), h = G.phys.castRayAndGetNormal(r, 160, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.MOB), undefined, skip?.body || undefined, c => !c.isSensor() && c.parent()?.userData?.id !== own && !skinned(c.parent()?.userData)), on = see(eye, d, h ? h.timeOfImpact : 160, { skip: own }), car = on?.own ? on : null, t = car ? car.t : h ? h.timeOfImpact : 160, at = V().copy(eye).addScaledVector(d, t), len = from.distanceTo(at);
  if (len > 1.5 && (g.pellets ? heavy : true)) { const L = lines[li = (li + 1) % LN]; L.m.position.copy(from); L.m.lookAt(at); L.m.visible = true; L.t = 0; L.len = len; L.w = g.pellets ? .006 : .011; }
  if (car) { const slant = Math.abs(d.dot(car.n)) < (g.ammo === 'r' ? .16 : .3), few = g.pellets ? 2 : 6; mist(at, '#ffd58a', few + 2, 4.5, .013, car.n, .32, 9); mist(at, '#ff9b3d', few, slant ? 6 : 2.6, .01, car.n, .5, 9); guess(car, slant ? GRAZE : sheet(car) ? HOLE : PIT, g.pellets ? .0085 : g.ammo === 'r' ? .0145 : .0125, slant ? d : null); return; }      // sparks where the metal is, and for a guest the hole before the host has said so
  if (!h) return; const e = h.collider.parent()?.userData || null, nn = V(h.normal.x, h.normal.y, h.normal.z), few = g.pellets ? 2 : 6; if (is(e, 'mob')) return;
  if (e && (e.def.parts || is(e, 'part') || /metal|tin/.test(G.sfx.stuffOf?.(e) || '') || e.kind === 'hoop')) { mist(at, '#ffd58a', few + 2, 4.5, .013, nn, .32, 9); mist(at, '#ff9b3d', few, 2.6, .01, nn, .5, 9); return; }
  mist(at, e ? '#b9a88f' : '#c9ab7c', few + 2, g.pellets ? 1.6 : 3, e ? .035 : .07, nn, .8, 1.5); if ((!e || e.def.fixed) && t < 90) hole(at, nn, g.pellets ? .07 : g.ammo === 'r' ? .13 : .1);
}
function shell(p, e, g) {                                             // out of the right side, hot, onto the floor
  const s = shells[ci = (ci + 1) % CASES], big = g.ammo === 's'; e.mesh.updateWorldMatrix(true, false); s.p.set(.035, g.muzzle[1] + .01, -.03).applyMatrix4(e.mesh.matrixWorld); a.set(1, .75, .25).normalize().applyQuaternion(p.camq); s.v.copy(a).multiplyScalar(1.5 + rand() * .8); const c = p.seat && get(p.seat.to)?.body?.linvel(); if (c) { s.v.x += c.x; s.v.y += c.y; s.v.z += c.z; } else { s.v.x += p.vel.x; s.v.z += p.vel.z; }
  s.r.set(rand() * 6, rand() * 6, rand() * 6); s.w.set(rand() * 24 - 12, rand() * 24 - 12, rand() * 24 - 12); s.t = 0; s.n = 0; s.s.set(big ? 2 : g.ammo === 'r' ? 1.1 : 1, big ? 1.7 : g.ammo === 'r' ? 1.6 : .8, big ? 2 : g.ammo === 'r' ? 1.1 : 1); cases.setColorAt(ci, new T.Color(big ? '#8a2f22' : '#c69a4a')); cases.instanceColor.needsUpdate = true; const h = ray(s.p, b.set(0, -1, 0), 5, LAYER.GROUND | LAYER.CAR | LAYER.PART); s.y = h ? h.p.y : s.p.y - 5;
}
export function muzzle(e, g, big = 1) {
  e.mesh.updateWorldMatrix(true, false); a.set(...g.muzzle).applyMatrix4(e.mesh.matrixWorld); light.position.copy(a); light.intensity = g.ammo === 'p' ? 55 : 110; flash.position.copy(a); flash.scale.setScalar({ p: .3, r: .5, s: .72 }[g.ammo] * (.8 + rand() * .5) * big); flash.material.rotation = rand() * 6; flash.visible = true; flash.t = .042; const f = b.set(0, 0, -1).transformDirection(e.mesh.matrixWorld).clone(); mist(a, '#cfc8bb', g.ammo === 'p' ? 2 : 5, g.ammo === 's' ? 3.4 : 1.6, .055, f, .9, -.3); return a.clone();
}

/* ---------- your own hands ---------- */
const S = { e: null, up: 0, z: 0, vz: 0, x: 0, vx: 0, r: 0, vr: 0, sx: 0, sy: 0, yaw: 0, pitch: 0, bob: 0, cyc: 9, wall: 0, dip: 0, ammo: 0, racked: true, lens: null };
export function kicked(e, g) {                                       // called in the frame of the click, on every computer
  const p = G.me, k = g.kick, aim = 1 - .45 * (p.aimK || 0); S.vz += (1.1 + k * 26) * aim; S.vx += (1.6 + k * 46) * aim; S.vr += (rand() - .5) * (3 + k * 40) * aim; S.cyc = 0; S.racked = !(g.slide?.[1] === 'hand'); G.combat?.jolt(-(.15 + k * 5) * (g.scope ? 1.3 : 1), (rand() - .5) * k * 9); if (!g.slide || g.slide[1] !== 'auto') return; shell(p, e, g);
}
const held = p => { const e = p && !p.dead && !G.view && !G.chase ? G.gunseat?.of(p) || null : null; return e?.def.gun && e.mesh ? e : null; };
system({ name: 'gunview', order: 60.5,
  init() {
    light = new T.PointLight('#ffc06a', 0, 14, 1.6); flash = new T.Sprite(new T.SpriteMaterial({ map: star(), blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); flash.visible = false; flash.userData.ghost = true; G.scene.add(light, flash); S.light = light;
    for (let i = 0; i < LN; i++) { const m = new T.Mesh(new T.BoxGeometry(1, 1, 1).translate(0, 0, .5), new T.MeshBasicMaterial({ color: '#ffe2a0', transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending })); m.visible = false; m.frustumCulled = false; m.userData.ghost = true; G.scene.add(m); lines.push({ m, t: 9, len: 1, w: .01 }); }
    holes = new T.InstancedMesh(new T.PlaneGeometry(1, 1), new T.MeshStandardMaterial({ map: crater(), transparent: true, roughness: 1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 }), HOLES); cases = new T.InstancedMesh(new T.CylinderGeometry(.0052, .0058, .026, 14), new T.MeshStandardMaterial({ color: '#fff', roughness: .35, metalness: .7 }), CASES); for (let i = 0; i < HOLES; i++) holes.setMatrixAt(i, NONE); for (let i = 0; i < CASES; i++) { cases.setMatrixAt(i, NONE); cases.setColorAt(i, new T.Color('#c69a4a')); }
    for (const m of [holes, cases]) { m.frustumCulled = false; m.userData.ghost = true; m.visible = false; G.scene.add(m); }
    S.lens = document.createElement('div'); S.lens.id = 'lens'; const st = document.createElement('style'); st.textContent = '#lens{position:fixed;inset:0;z-index:1;pointer-events:none;opacity:0;background:linear-gradient(#17110ce6,#17110ce6) 50% 50%/1.5px 74vmin no-repeat,linear-gradient(#17110ce6,#17110ce6) 50% 50%/74vmin 1.5px no-repeat,radial-gradient(circle at 50% 50%,#0000 0,#0000 30vmin,#0a0705a0 35vmin,#050403 37vmin,#050403 100%)}#lens.on~#dot,body.scope #dot{opacity:0}'; document.head.append(st); document.body.append(S.lens);
  },
  frame(dt) {
    dt = Math.min(dt, .05); light.intensity = Math.max(0, light.intensity - dt * 1500); if (flash.visible && (flash.t -= dt) < 0) flash.visible = false;
    for (const L of lines) if (L.m.visible) { L.t += dt; const k = L.t / .085; L.m.material.opacity = .5 * (1 - k); L.m.scale.set(L.w, L.w, L.len); if (k > 1) L.m.visible = false; }
    let any = false; cases.visible = shells.some(s => s.t < 9); if (cases.visible) { for (let i = 0; i < CASES; i++) { const s = shells[i]; if (s.t > 9) continue; s.t += dt; any = true; if (s.n < 4) { s.v.y -= 9.8 * dt; s.p.addScaledVector(s.v, dt); s.r.addScaledVector(s.w, dt); if (s.p.y < s.y + .008) { s.p.y = s.y + .008; if (!s.n) snd('coin', s.p, .09, 1.5 + rand() * .4); s.v.y *= -.38; s.v.x *= .5; s.v.z *= .5; s.w.multiplyScalar(.45); if (++s.n > 3) { s.r.x = 0; s.r.z = Math.PI / 2; } } } cases.setMatrixAt(i, s.t > 9 ? NONE : m4.compose(s.p, q.setFromEuler(eu.set(s.r.x, s.r.y, s.r.z)), s.s)); } if (any) cases.instanceMatrix.needsUpdate = true; }
    const p = G.me, e = held(p); if (S.e && S.e !== e) { if (S.e.mesh) S.e.mesh.visible = true; part(S.e, 0); } if (S.e !== e) { S.e = e; S.up = 0; S.cyc = 9; S.racked = true; S.z = S.x = S.r = S.vz = S.vx = S.vr = S.dip = 0; S.ammo = e?.state.ammo || 0; }
    const lens = !!e?.def.gun.scope && p.aimK > .82 && !e.state.re; if (lens !== !!G.scoped) { G.scoped = lens; S.lens.style.opacity = lens ? 1 : 0; document.body.classList.toggle('scope', lens); }
    const dy = p ? Math.atan2(Math.sin(p.yaw - S.yaw), Math.cos(p.yaw - S.yaw)) : 0, dx = p ? p.pitch - S.pitch : 0; if (p) { S.yaw = p.yaw; S.pitch = p.pitch; } if (!e) return; const g = e.def.gun, k = smooth(0, 1, p.aimK || 0), long = g.ammo !== 'p' || e.def.twohand, re = e.state.re ? 1 : 0;
    for (let i = 0, h = dt / 2; i < 2; i++) { S.vz += (-S.z * 420 - S.vz * 27) * h; S.z += S.vz * h; S.vx += (-S.x * 330 - S.vx * 23) * h; S.x += S.vx * h; S.vr += (-S.r * 330 - S.vr * 21) * h; S.r += S.vr * h; }
    S.up = Math.min(1, S.up + dt / .28); S.sx = damp(S.sx, clamp(dy / Math.max(dt, .004) * .012, -.07, .07), 10, dt); S.sy = damp(S.sy, clamp(dx / Math.max(dt, .004) * .012, -.06, .06), 10, dt); const run = p.seat ? 0 : Math.hypot(p.vel.x, p.vel.z); S.bob += run * dt * 2.1 * (p.grounded ? 1 : .2); const bk = clamp(run / 6) * (1 - k * .85);
    if (S.ammo < e.state.ammo && g.one && e.state.ammo <= g.cap && re) { S.vx += 1.2; S.vr -= 1; } S.ammo = e.state.ammo; S.dip = damp(S.dip, re, 9, dt); S.cyc += dt;
    // the part that moves: by itself, by hand after the shot (that is when the empty case comes out), or the barrels broken open to reload
    let sl = 0; if (g.slide?.[1] === 'auto') sl = S.cyc < .03 ? S.cyc / .03 : Math.max(0, 1 - (S.cyc - .03) / .06); else if (g.slide?.[1] === 'hand') { const t0 = Math.min(.26, g.time * .3), T0 = Math.min(.36, g.time * .5), t = (S.cyc - t0) / T0; sl = t > 0 && t < 1 ? Math.sin(t * Math.PI) ** .7 : 0; if (t > .4 && !S.racked) { S.racked = true; shell(p, e, g); snd('gun_load', p.eye, .55, 1.55); S.vx -= .7; } } else if (g.slide) sl = S.dip; part(e, S.sl = sl);
    if (e.mount) return;                                                // on its arms in front of a gunner: gunseat.js holds it
    const L = -g.muzzle[2], F = lerp(long ? .33 : .44, long ? .24 : .36, k), h = ray(p.eye, p.dir, L + F + .1, LAYER.GROUND | LAYER.CAR, p.seat ? get(p.seat.to) : e); S.wall = damp(S.wall, h && !p.seat ? clamp(L + F + .1 - h.d, 0, .45) : 0, 14, dt);
    const lift = 1 - smooth(0, 1, S.up), sprint = !p.seat && run > 5 && !k ? clamp((run - 5) * .8) * (S.cyc > .5 ? 1 : 0) : 0; S.run = damp(S.run || 0, sprint, 8, dt);
    a.set(lerp(long ? .135 : .15, 0, k) + S.sx * (1 - k * .8) + Math.sin(S.bob) * .012 * bk - S.dip * .05 - S.run * .03, lerp(long ? -.19 : -.165, -g.sight, k) + S.sy * (1 - k * .8) - Math.abs(Math.cos(S.bob)) * .014 * bk - lift * .34 - S.dip * (g.slide?.[1] === 'break' ? -.04 : .06) - S.wall * .22 - S.run * .05 + S.x * .02, -F + S.z + S.wall * .55);
    e.mesh.position.copy(a).applyQuaternion(p.camq).add(p.eye); e.mesh.quaternion.copy(p.camq).multiply(q.setFromEuler(eu.set(S.x * .55 - lift * .9 - S.dip * .38 + S.wall * 1.5 - S.run * .35 - S.sy * .5, S.sx * 1.1 * (1 - k * .6) + S.dip * .3 + S.run * .55, S.r * .5 + S.dip * .55 - S.sx * .8, 'YXZ'))); if (u0(e)) { u0(e).position.set(0, 0, 0); u0(e).rotation.set(0, 0, 0); } e.mesh.visible = !lens; e.mesh.updateMatrixWorld(true);
  } });
const u0 = e => e.mesh.userData.solid;
function part(e, k) { const s = e.def?.gun?.slide, o = e.mesh?.userData.slide; if (!s || !o) return; o.userData.z ??= o.position.z; if (s[1] === 'break') o.rotation.x = -s[0] * k; else o.position.z = o.userData.z + s[0] * k; }
on('rebase', (dx, dz, k) => { if (!light || k?.me) return; for (const o of [light, flash, ...lines.map(l => l.m)]) { o.position.x -= dx; o.position.z -= dz; } for (const s of shells) { s.p.x -= dx; s.p.z -= dz; } spots.forEach((m, i) => { m.elements[12] -= dx; m.elements[14] -= dz; holes.setMatrixAt(i, m); }); holes.instanceMatrix.needsUpdate = true; });
G.gunview = S;
