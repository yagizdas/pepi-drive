// Esc, Respawn: whoever is dead comes back at once, beside the others. The host decides where:
//   the nearest friend who is alive drives  -> a free seat in that car, else outside on it (bed, open boot, roof ...), else on the road behind it
//   that friend stands or parks             -> next to them
//   nobody is left                          -> beside the car last sat in, else on the road beside the body
//   G.respawn(p)   for the host; a friend asks for it with emit('ask', { id: 'respawn' }) (net.js)
import * as T from 'three';
import { G, LAYER, layers, system, on, emit, get, ray, is } from '../core.js';
import { revive, sit, taken } from '../player.js';

const UP = new T.Vector3(0, 1, 0), DOWN = { x: 0, y: -1, z: 0 }, NONE = { x: 0, y: 0, z: 0, w: 1 }, SAFE = 6, FAR = 400, SOLID = LAYER.GROUND | LAYER.CAR, STAND = .92, v = new T.Vector3(), u = new T.Vector3(), want = new Set(), lastCar = new Map();
const whole = p => Number.isFinite(p.x) && Number.isFinite(p.y) && Number.isFinite(p.z), speed = e => { const l = e?.body?.linvel(); return l ? Math.hypot(l.x, l.y, l.z) : 0; }, root = e => { for (let i = 0; e?.mount && i < 9; i++) e = get(e.mount.to); return e; };
on('sit', (p, e) => { if (e.def.parts || e.def.ride) lastCar.set(p.id, e.id); });

/* room for somebody to stand at x, z: a floor at about the height of `y`, nothing in the way */
function floor(x, z, y, up = 1.2) {
  const h = ray(v.set(x, y + up, z), DOWN, up + 2.6, SOLID); if (!h || h.n.y < .6) return null; const at = new T.Vector3(x, h.p.y + STAND, z); if (at.y < G.height(x + G.origin.x, z + G.origin.z) + .3) return null;
  return G.phys.intersectionWithShape({ x, y: at.y + .06, z }, NONE, new G.R.Capsule(.5, .27), undefined, layers(0xffff, SOLID | LAYER.ITEM)) ? null : at;
}
function beside(p, r0 = 1.1) {                                         // around a friend, not through a wall. No room at all: where the friend is, people do not push each other
  for (const r of [r0, r0 + .7, r0 + 1.6]) for (let i = 0; i < 8; i++) { const a = i * 2.4, x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r, at = floor(x, z, p.y, .5); if (at && Math.abs(at.y - p.y) < .9 && !ray(p, u.subVectors(at, p).normalize(), r, SOLID)) return at; } return null;
}
function road(z) { const Z = z + G.origin.z, X = G.roadX(Z); for (const s of [1.4, -1.4, 0, 2.6, -2.6]) { const x = X + s - G.origin.x, y = G.height(X + s, Z), at = floor(x, z, y + 1, 2.5); if (at) return at; } const x = X - G.origin.x; return new T.Vector3(x, G.height(X, Z) + STAND + .1, z); }
function nextTo(car) { const r = Math.max(1.6, (G.cars?.[car.state.body]?.W || 1.6) / 2 + .8); for (const [x, z] of [[1, 0], [-1, 0], [1, .8], [-1, .8], [0, -2], [0, 2]]) { v.set(x * r, 0, z * r * (x ? 1 : 1.4)).applyAxisAngle(UP, Math.atan2(2 * (car.q.w * car.q.y + car.q.x * car.q.z), 1 - 2 * (car.q.y ** 2 + car.q.x ** 2))).add(car.p); const at = floor(v.x, v.z, car.p.y + .8, 1.6); if (at) return at; } return null; }

function aboard(p, car) {
  if (Math.abs(1 - 2 * (car.q.x ** 2 + car.q.z ** 2)) < .5) return false; const S = car.def.seats?.(car) || [], real = i => !!car.rt?.slots?.[S[i].name], free = S.map((s, i) => i).filter(i => !S[i].roof && !S[i].drive && !taken(car, i)); free.sort((a, b) => real(b) - real(a));      // where a seat is fitted first, then the bare floor
  return free.some(i => sit(p, car, i)) || !!G.aboard?.(car, p) || S.some((s, i) => s.drive && !taken(car, i) && sit(p, car, i));
}
G.respawn = p => { if (G.host && p?.dead) want.add(p); };
function back(p) {
  const at0 = G.death?.free?.(p) || p.pos.clone(), near = [...G.players.values()].filter(o => o !== p && !o.dead && whole(o.pos)).map(o => { const e = root(get(o.seat?.to || o.on)), car = e && (e.def.parts || e.def.ride) && whole(e.p) ? e : null; return { car, at: car ? car.p : o.pos, o }; }).sort((a, b) => a.at.distanceToSquared(at0) - b.at.distanceToSquared(at0))[0];
  let at, car = null; if (near) { car = near.car && speed(near.car) > 2 ? near.car : null; at = car ? car.p.clone() : near.car && near.o.seat ? nextTo(near.car) || beside(near.o.eye, 1.8) || road(near.at.z) : beside(near.o.pos) || near.o.pos.clone(); }
  else { const c = get(lastCar.get(p.id)); at = c && !c.gone && whole(c.p) && (!whole(at0) || c.p.distanceTo(at0) < FAR) && speed(c) < 2 && !c.state.fire && nextTo(c) || road(whole(at0) ? at0.z : 0); }
  p.limp = null; revive(p, at, 100); p.safe = G.time + SAFE; if (car && !aboard(p, car)) { const l = car.body.linvel(), z = car.p.z - Math.sign(l.z || 1) * 9; p.pos.copy(road(z)); p.body.setTranslation(p.pos, true); } if (!p.seat && near && !car) p.yaw = Math.atan2(p.pos.x - near.at.x, p.pos.z - near.at.z);
  G.sfx.play('gasp', p.eye, 1); emit('respawn', p);
}
system({ name: 'respawn', order: 13.5, fixed() { if (!want.size) return; const l = [...want]; want.clear(); for (const p of l) if (p.dead && G.players.get(p.id) === p) back(p); } });
