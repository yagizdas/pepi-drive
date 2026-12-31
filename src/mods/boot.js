// The boot. T lays what you hold in the boot or bed of the car you stand at. In an open bed or under an open lid it only lies there, and a bad road throws it out: a rope holds it (lash.js, T again).
// Behind a shut lid and in the cabin nothing can fall out: what lies there is made fast (mount slot 'boot:<id>') as soon as the car drives or the lid is shut. A click takes it out again (player.js: inBoot). A hard crash or a car on its roof still empties an open bed.
import * as T from 'three';
import { G, system, on, emit, get, is, mount, unmount, place, act } from '../core.js';
import { drop, canGrab, inBoot, seated } from '../player.js';
import { shut } from '../words.js';
import { clamp } from '../lib.js';

const V = () => new T.Vector3(), v = V(), w = V(), c3 = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), H = Math.PI / 2, rooms = {};
/* the space of a body, in its own metres: load = where T puts things, also the cabin counts for what lies about */
function room(body) {
  if (rooms[body]) return rooms[body]; const c = G.cars[body], t = c.slots.trunk, top = (z0, z1) => c.roof === false ? 9 : z1 < c.cabin[0] - .05 && c.H - c.clear > 1.2 && !(c.bed?.wall === 0) ? 9 : c.H; let load = null;
  if (c.bed) { const b = c.bed, roofed = !b.wall && c.H > b.y + 1; load = { x0: -b.w / 2 + .05, x1: b.w / 2 - .05, y0: b.y, y1: roofed ? c.H - .14 : b.y + Math.max(b.wall || 0, .2) + .55, z0: b.z0 + .06, z1: b.z1 - .06, lid: roofed && t ? 'trunk' : null, open: !roofed }; }
  else if (t && t.size[1] < .2) { const [x, y, z] = t.at, [W, , D] = t.size, y0 = c.tub ?? Math.max(c.clear + .1, y - .46); load = { x0: x - W / 2 + .07, x1: x + W / 2 - .07, y0, y1: y - .03, z0: z - D / 2 + .05, z1: z + D / 2 - .05, lid: 'trunk' }; }
  else if (t) { const [x, y, z] = t.at, [W, h] = t.size; load = { x0: x - W / 2 + .1, x1: x + W / 2 - .1, y0: c.clear + .1, y1: Math.min(c.H - .1, y + h / 2 - .04), z0: z + .06, z1: Math.min(z + .92, (c.wall ?? 9) - .03), lid: 'trunk' }; }
  if (load && load.z0 > 0) load.solid = true;                              // a boot in the nose has no hollow for the physics: what lies there is held at once, and stays
  return rooms[body] = { load, cabin: { x0: -c.W / 2 + .08, x1: c.W / 2 - .08, y0: c.clear + .05, y1: c.H - .05, z0: c.cabin[0], z1: c.cabin[1] } };
}
const inside = (b, p, m = 0) => !!b && p.x > b.x0 - m && p.x < b.x1 + m && p.y > b.y0 - .06 && p.y < b.y1 + m && p.z > b.z0 - m && p.z < b.z1 + m, toCar = (c, p, o) => o.copy(p).sub(c.p).applyQuaternion(q.copy(c.q).invert()), closed = (c, b) => !!b.lid && shut(c, b.lid);
const boxOf = (e, r, out) => { const b = G.hands.boxOf(e); out.makeEmpty(); for (let i = 0; i < 8; i++) out.expandByPoint(w.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyQuaternion(r)); return out; };
const TURNS = [[0, 0, 0], [0, H, 0], [H, 0, 0], [0, 0, H], [H, H, 0], [0, H, H]].map(a => new T.Quaternion().setFromEuler(new T.Euler(...a, 'YXZ'))), bb = new T.Box3();
/* the lowest place it fits, lying as flat as it can, furthest in first */
export function pack(car, e) {
  const L = room(car.state.body).load; if (!L) return null; const full = []; for (const o of G.ents.values()) if (o !== e && !o.mount && !o.holder && o.body && !o.def.fixed && !o.def.parts && !is(o, 'mob') && o.p.distanceToSquared(car.p) < 25 && inside(L, toCar(car, o.p, v), .1)) { const c = v.clone(); full.push(boxOf(o, q2.copy(car.q).invert().multiply(o.q), new T.Box3()).translate(c).clone()); } else if (o !== e && o.mount?.to === car.id && inBoot(o)) { const b = boxOf(o, q2.set(...o.mount.rot), new T.Box3()); full.push(b.translate(v.set(...o.mount.pos)).clone()); }
  let best = null; for (const r of TURNS) {
    const b = boxOf(e, r, bb), sx = b.max.x - b.min.x, sy = b.max.y - b.min.y, sz = b.max.z - b.min.z, X = L.x1 - L.x0, Z = L.z1 - L.z0, over = L.open ? .3 : 0; if (sx > X + over * .5 || sz > Z + over) continue; const nx = Math.max(1, Math.ceil(Math.max(0, X - sx) / .07)), nz = Math.max(1, Math.ceil(Math.max(0, Z - sz) / .07));
    for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) { const x = X > sx ? L.x0 + (X - sx) * i / nx : (L.x0 + L.x1 - sx) / 2, z = Z > sz ? L.z1 - sz - (Z - sz) * j / nz : (L.z0 + L.z1 - sz) / 2; let y = L.y0; for (const o of full) if (o.min.x < x + sx - .01 && o.max.x > x + .01 && o.min.z < z + sz - .01 && o.max.z > z + .01) y = Math.max(y, o.max.y); if (y + sy > L.y1) continue; const k = y * 3 + sy * 1.2 + j / nz * .12 + i / nx * .04; if (!best || k < best.k) best = { k, pos: [x - b.min.x, y - b.min.y + .004, z - b.min.z], rot: r.toArray() }; }
  } return best;
}
const LIMIT = 60, may = e => e.def.mass <= LIMIT && !is(e, 'nograb') && !is(e, 'ammo') && e.kind !== 'token', cars = () => { const l = []; for (const e of G.ents.values()) if (e.def.parts && e.rt?.slots && !e.mount && e.body) l.push(e); return l; };
function at(p) {                                                       // the car whose load space is in reach and in front of you
  let best = null, bd = 1.75; for (const c of cars()) { if (c.state.bare || c.p.distanceToSquared(p.eye) > 49) continue; const L = room(c.state.body).load; if (!L) continue; toCar(c, p.eye, v); c3.set(clamp(v.x, L.x0, L.x1), clamp(v.y, L.y0, L.y1), clamp(v.z, L.z0, L.z1)); const l = c3.distanceTo(v); if (l > bd) continue; c3.set((L.x0 + L.x1) / 2, (L.y0 + L.y1) / 2, (L.z0 + L.z1) / 2).sub(v).normalize(); w.copy(p.dir).applyQuaternion(q.copy(c.q).invert()); if (l > .2 && c3.dot(w) < .45) continue; bd = l; best = c; } return best;
}
const shutIn = (c, L) => L.solid || !L.open && (!L.lid || closed(c, L));                // nothing can fall out of here
function lay(e, c, to) { place(e, v.set(...to.pos).applyQuaternion(c.q).add(c.p), q2.copy(c.q).multiply(q.set(...to.rot))); const l = c.body.velocityAtPoint(e.p); e.body?.setLinvel(l, true); e.body?.setAngvel(c.body.angvel(), true); }
let told = 0, seen = { t: 0, c: null }; (G.handy ||= []).push((p, L, held, list) => {
  if (!held || p.seat || !may(held) || list.some(a => a.key === 'KeyT') || G.lash?.aims(p, L)) return; if (G.time - seen.t > .15) seen = { t: G.time, c: at(p) }; const c = seen.c; if (!c || c.gone) return; const lid = closed(c, room(c.state.body).load);
  list.push({ key: 'KeyT', icon: 'box', text: lid ? 'Open the boot first' : 'Put in boot', id: 'boot', e: c, run() { if (lid) return void G.tell?.('Open the boot first.', 2.5); if (!pack(c, held)) return void G.tell?.('That does not fit in there any more.', 3); if (!shutIn(c, room(c.state.body).load) && told < 2) { told++; G.tell?.(G.lash.ropeOf(p) ? 'It lies loose. Look at it and hold T to tie it down.' : 'It lies loose. With a rope you can tie it down.', 5); } act(G.pockets.bag(p), 'boot', c.id); } });
});
on('ready', () => { G.bagActs.boot = (p, id) => { const c = Number.isInteger(id) && get(id), e = get(p.held); if (!c?.rt?.slots || !e || !may(e) || p.eye.distanceTo(c.p) > 7) return; const L = room(c.state.body).load, to = L && !closed(c, L) && pack(c, e); if (!to) return; drop(p); if (shutIn(c, L)) fix(e, c, to.pos, to.rot); else lay(e, c, to); G.sfx.play('grab', p.eye, .7, .8); }; });
function fix(e, c, pos, rot) { mount(e, c, 'boot:' + e.id, pos.map(k => +k.toFixed(3)), rot.map(k => +k.toFixed(4))); }

/* ---------- what lies in a car stays in it ---------- */
const calm = new Map(); let n = 0;
system({ name: 'boot', order: 93, after() {
  if (!G.host || ++n % 8) return; for (const c of cars()) { if (c.state.bare) continue;
    const l = c.body.linvel(), sp = Math.hypot(l.x, l.y, l.z), R = room(c.state.body), up = 1 - 2 * (c.q.x ** 2 + c.q.z ** 2), lid = R.load && closed(c, R.load); if (up < .15) { if (R.load && !lid && !(R.load.lid && shut(c, R.load.lid))) spill(c, 0); continue; } const served = [...G.depots?.values() || []].some(d => d.car === c); if (served && !R.load?.solid) for (const e of [...G.ents.values()]) if (e.def.goods && e.mount?.to === c.id && inBoot(e)) { unmount(e, [0, 0, 0]); e.calm = G.time + 1; } const all = sp > .6 || !!seated(c, 0); if (!all && !lid) continue;              // somebody at the wheel: whatever lies still is made fast before the car moves
    for (const e of G.ents.values()) {
      if (!e.body || e.mount || e.holder || e.hang || e.def.fixed || e.def.parts || e.sag || e.limbo || !may(e) || is(e, 'mob') || is(e, 'body') || is(e, 'cargo') && !R.load || (e.outT || 0) > G.time || e.p.distanceToSquared(c.p) > 25) continue; toCar(c, e.p, v); const load = inside(R.load, v, .04); if (load && !shutIn(c, R.load)) { calm.delete(e.id); continue; } if (!load && !(all && inside(R.cabin, v))) { calm.delete(e.id); continue; } if (e.def.goods && (served || !load)) continue;
      const u = e.body.linvel(), base = c.body.velocityAtPoint(e.p), rel = Math.hypot(u.x - base.x, u.y - base.y, u.z - base.z); if (rel > (sp > 3 ? 2 : .9)) { calm.delete(e.id); continue; } const k = (calm.get(e.id) || 0) + 1; calm.set(e.id, k); if (k < 2) continue; calm.delete(e.id); fix(e, c, toCar(c, e.p, v).toArray(), q2.copy(q).multiply(e.q).toArray());
    }
  } if (calm.size > 200) calm.clear();
} });
function spill(c, dv) { if (room(c.state.body).load?.solid) return; const l = c.body.linvel(); for (const e of [...G.ents.values()]) if (e.mount?.to === c.id && inBoot(e)) { c.mesh.position.copy(c.p); c.mesh.quaternion.copy(c.q); unmount(e, [l.x + (Math.random() - .5) * dv * .5, l.y + 1 + Math.random() * dv * .3, l.z + (Math.random() - .5) * dv * .5]); e.outT = G.time + 5; } }
on('crash', (c, dv) => { if (!G.host || !c?.rt?.slots || !(dv > 8)) return; const L = room(c.state.body).load; if (L && (L.open || !c.rt.slots[L.lid])) spill(c, dv); });
const lift = (p, e, c) => { if (room(c.state.body).load?.solid) place(e, v.copy(p.eye).addScaledVector(p.dir, .55), e.q.clone()); };      // out of a boot in the nose it comes straight to the hand: on the way it would be squeezed
G.boot = { lift, room, pack, at, fix, inBoot, canGrab };
