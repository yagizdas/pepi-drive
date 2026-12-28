// What a car becomes when a blast takes it: its own body in pieces (art/chunks.js). Every piece is a real, light thing: it flies, falls, lies as the ground does, is pushed aside by cars and can be pulled. Nobody on foot stumbles over it.
//   G.slabs   { scatter(car, dir, vel): the pieces into the air (host), blow(car, from): the whole car, with all its parts, load and people; then it is gone (host), strew(car, from, share): it only loses some of its parts (host) }
//   state     b which body, p its paint, i which piece, t when it was torn off, x: the first of them, it carries the fire and the bang
import * as T from 'three';
import { G, LAYER, layers, define, spawn, remove, unmount, touch, on, system } from '../core.js';
import { clamp, TAU } from '../lib.js';
import { stand } from '../player.js';
import { unhang } from '../bonds.js';
import { CARS } from '../cardata.js';
import { chunks } from '../art/chunks.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), u = V(), w = V(), rnd = (a, b) => a + Math.random() * (b - a), all = new Set(), MOST = 120, FREE = .7;      // FREE: seconds in which they touch nothing but the ground, or they would throw each other about
const one = e => chunks(e.state.b, e.state.p || undefined)[e.state.i], floorAt = p => G.height(p.x + G.origin.x, p.z + G.origin.z);
const UP = { roofF: 19, roofB: 22, visor: 15, belly: 4, beacon: 25, desk: 12, blade: 9, body: 11 };
const kind = define('slab', { mass: 20, nosave: true, beyond: true, far: 420, tags: ['junk'], feel: 900, drag: .08, spin: .5, state: { b: 'foreman', p: '', i: 0, t: 0, x: 0, kg: 20 }, model: e => one(e)?.mesh() || new T.Group(),
  shape: e => { const c = one(e), s = c?.size; return c?.hull.length > 3 && Math.min(...s) > .03 ? [{ t: 'hull', pts: c.hull, mass: e.state.kg, friction: .65, bounce: .12 }] : [{ w: Math.max(.05, s?.[0] || .2), h: Math.max(.05, s?.[1] || .2), d: Math.max(.05, s?.[2] || .2), mass: e.state.kg, friction: .65 }]; },
  spawned(e) { all.add(e); e.def = Object.create(kind, { mass: { value: e.state.kg, enumerable: true }, snd: { value: 'metal' } }); if (G.host) { e.free = G.time + FREE; groups(e, layers(LAYER.ITEM, LAYER.GROUND)); } if (e.state.x && G.time - e.state.t < 2) bang(e); }, removed(e) { all.delete(e); } });
const groups = (e, g) => { for (let i = 0; i < e.body.numColliders(); i++) e.body.collider(i).setCollisionGroups(g); };

function scatter(c, dir, l) {
  const b = c.state.body, own = CARS[b].escape, p = own ? '' : c.state.paint || CARS[b].paint; chunks(b, p || undefined).forEach((k, i) => {
    v.set(...k.at); const kg = Math.round(clamp(k.size[0] * k.size[1] * k.size[2] * 50 + 7, 7, 44)), out = u.set(v.x * rnd(5, 9), 0, v.z * rnd(2.5, 4.5)).applyQuaternion(c.q), slow = k.name === 'belly' ? .4 : 1; v.applyQuaternion(c.q).add(c.p);
    const e = spawn('slab', { pos: v.toArray(), rot: c.q.toArray(), vel: [l.x + (out.x + dir.x * rnd(6, 14)) * slow, l.y * .3 + (UP[k.name] ?? 10) * rnd(.7, 1.15), l.z + (out.z + dir.z * rnd(6, 14)) * slow], state: { b, p, i, t: +G.time.toFixed(2), x: i ? 0 : 1, kg } }); e.body?.setAngvel({ x: rnd(-6, 6), y: rnd(-4, 4), z: rnd(-6, 6) }, true);
  });
}
const away = (c, from) => v.copy(c.p).sub(from).setY(0).normalize().clone(), kids = c => [...G.ents.values()].filter(k => k.mount?.to === c.id), fling = (k, c, dir, l, hard) => { const at = k.mount.pos || [0, 0, 0]; u.set((at[0] || 0) * rnd(4, 8), 0, (at[2] || 0) * rnd(2, 3.5)).applyQuaternion(c.q); unmount(k, [l.x + u.x + dir.x * rnd(5, 13) * hard, rnd(5, 15) * hard, l.z + u.z + dir.z * rnd(5, 13) * hard]); k.body?.setAngvel({ x: rnd(-9, 9), y: rnd(-6, 6), z: rnd(-9, 9) }, true); touch(k); };
function blow(c, from) {
  if (!G.host || !c.body || c.gone) return; const dir = away(c, from), l = { ...c.body.linvel() }; for (const p of [...G.players.values()]) if (p.seat?.to === c.id) stand(p);
  for (const k of [...G.ents.values()]) if (k.hang?.to === c) unhang(k); for (const k of kids(c)) { const s = k.state; if (s.paint) s.paint = '#2a2421'; if (s.hp !== undefined) s.hp = Math.min(s.hp, rnd(.05, .35)); if (s.wear !== undefined) s.wear = Math.max(s.wear, .8); if (s.rust !== undefined) s.rust = Math.max(s.rust, .7); fling(k, c, dir, l, 1); }
  scatter(c, dir, l); remove(c);
}
function strew(c, from, share) {
  if (!G.host || !c.body || c.gone) return; const dir = away(c, from), l = { ...c.body.linvel() }; for (const k of kids(c)) if (/^(door|hood|trunk|bumper|lamp|mirror)/.test(k.mount.slot) && Math.random() < share) fling(k, c, dir, l, .6);
}
G.slabs = { scatter, blow, strew };

/* ---------- what everybody sees and hears ---------- */
function bang(e) {
  const F = G.colossus?.fx, p = e.mesh.position; G.sfx.play('crash_big', p.clone(), 1, .62); G.sfx.play('backfire', p.clone(), 1, .5); G.sfx.play('glass_break', p.clone(), .6, .8); if (!F || CARS[e.state.b].escape) return;      // the Foreman has its own dust: escape.js
  for (let i = 0; i < 30; i++) { const a = rnd(0, TAU), n = rnd(2, 11), hot = i % 3; F.puff(p.x + rnd(-.8, .8), p.y + rnd(0, 1), p.z + rnd(-1.4, 1.4), Math.cos(a) * n, rnd(3, 12), Math.sin(a) * n, hot ? rnd(.35, .8) : rnd(2.5, 5), hot ? 1.4 : 1.6, hot ? 5 : 9, hot === 1 ? '#ffb04a' : hot ? '#ff6a22' : '#1d1815', hot ? .85 : .6); }
  for (let i = 0; i < 60; i++) { const a = rnd(0, TAU), n = rnd(5, 24); F.spark(p.x, p.y + rnd(0, 1.2), p.z, Math.cos(a) * n, rnd(3, 17), Math.sin(a) * n, rnd(.7, 1.9), p.y - 2); }
}
let tidy = 0; system({ name: 'slabs', order: 60.8, fixed() {
  if (!G.host || !all.size) return; for (const e of all) if (e.free && G.time > e.free) { e.free = 0; if (e.body) groups(e, layers(LAYER.ITEM, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB)); } if (G.time < tidy && tidy - G.time < 3) return; tidy = G.time + 2;
  const far = e => { let d = 1e12; for (const p of G.players.values()) d = Math.min(d, p.pos.distanceToSquared(e.p)); return d; }; let n = all.size; for (const e of [...all].map(e => [far(e), e]).sort((a, b) => b[0] - a[0])) if (!e[1].holder && !e[1].mount && (e[0] > 420 * 420 || n > MOST)) { remove(e[1]); n--; }
}, frame(dt) {
  for (const e of all) { if (G.time - e.state.t > 14) continue; const y = e.mesh.position.y, f = (y - (e.y0 ?? y)) / Math.max(dt, .004); e.y0 = y; if ((e.f0 || 0) < -5 && f > e.f0 * .4 && y - floorAt(e.mesh.position) < 2.4) { const p = e.mesh.position, d = p.distanceTo(G.camera.position), F = G.colossus?.fx; if (d < 170) { G.sfx.play(e.state.kg > 25 ? 'crash' : 'crash_small', p.clone(), clamp(-e.f0 / 16) * clamp(1.2 - d / 170), rnd(.6, .95)); if (F) for (let i = 0; i < 5; i++) F.puff(p.x, p.y, p.z, rnd(-3, 3), rnd(.5, 2), rnd(-3, 3), 1.7, .5, 2.8, '#b99a72', .4); } } e.f0 = f; }
} });
