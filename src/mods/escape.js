// The Foreman (CARS.escape) and the wave: when the machine goes off, the wave takes everything off it wherever it stands. What stays is six seats on two rails, a steering wheel, and whoever sat there. They slide on and keep steering. Nobody in it is hurt.
//   state.bare   [vx, vy, vz, dx, dz, t]: how fast it went, which way the wave went, when. The host sets it once; its slabs are things of their own from then on: slabs.js
//   G.escape     { safe(person), spares(car), strip(car, from) }      safe: sits in one that has left the machine
// What it looks like, slab by slab ('piece:…', 'keep', 'steer') and its chains: art/cars.js. What is left to slide on: `bare` in cardata.js, used in carwreck.js and vehicles.js. The wave itself: sos.js. Where it stands: bay.js.
import * as T from 'three';
import { G, get, touch, unmount, on, emit, system } from '../core.js';
import { unhang } from '../bonds.js';
import { TAU, clamp, smooth } from '../lib.js';
import { CARS } from '../cardata.js';
import { chain } from '../art/cars.js';
import { makeDebris } from '../art/collapse.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), u = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), Y = V(0, 1, 0), rnd = (a, b) => a + Math.random() * (b - a), floorAt = (x, z) => G.height(x + G.origin.x, z + G.origin.z), snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch);
const ours = new Set(), bombs = new Set(), FAST = 300, BEAT = .35, WHITE = 1.9;      // m/s, as in sos.js. BEAT: it holds for a moment after the wave, and WHITE: never before the flash has faded, or nobody sees it
on('spawn', e => { if (e.kind === 'sos') bombs.add(e); if (CARS[e.state.body]?.escape && e.def.parts) ours.add(e); }); on('remove', e => { bombs.delete(e); ours.delete(e); });
const spares = c => !!CARS[c?.state.body]?.escape && !G.bay?.docked(c) && !G.colossus?.inside(c.p);
function strip(c, from) {                                              // the host
  if (c.state.bare || !c.body) return; const l = c.body.linvel(); v.copy(c.p).sub(from).setY(0).normalize(); c.state.bare = [l.x, l.y, l.z, v.x, v.z, G.time].map(n => +n.toFixed(2)); Object.assign(c.state, { on: false, key: false, lights: false, dome: false, horn: false, park: false, dents: null, cage: null, drain: null }); c.state.tank.mix = {}; c.state.oil.mix = {}; c.state.cool.mix = {};
  for (const n in { ...c.rt.slots }) { if (n.startsWith('seat')) continue; const P = c.rt.slots[n], [x, , z] = CARS[c.state.body].slots[n].at, wheel = n.startsWith('wheel'); u.set(x * rnd(5, 9), 0, z * rnd(2, 4)).applyQuaternion(c.q); unmount(P, [l.x + u.x + v.x * rnd(6, 14), rnd(6, wheel ? 17 : 13), l.z + u.z + v.z * rnd(6, 14)]); P.body?.setAngvel({ x: rnd(-11, 11), y: rnd(-6, 6), z: rnd(-11, 11) }, true); touch(P); }
  for (const o of [...G.ents.values()]) {                               // the radio, what hangs on the mirror, what lay in it or was tied on: nothing stays where the car was
    if (o.hang?.to === c) unhang(o); if (o.mount?.to !== c.id || o.mount.slot.startsWith('seat')) continue; u.set(rnd(-5, 5), 0, rnd(-3, 3)); unmount(o, [l.x + u.x + v.x * rnd(6, 13), rnd(6, 13), l.z + u.z + v.z * rnd(6, 13)]); touch(o);
  }
  G.slabs.scatter(c, w.set(v.x, 0, v.z).clone(), l);
  c.rt.undressed = c.rt.dirty = true; c.body.setLinvel({ x: l.x + v.x * 13, y: 3.5, z: l.z + v.z * 13 }, true); c.body.setAngvel({ x: 0, y: rnd(2.2, 3.4) * (Math.random() < .5 ? -1 : 1), z: 0 }, true); touch(c);
}
G.escape = { spares, strip, safe: p => !!p.seat && spares(get(p.seat.to)) };

/* ---------- what everybody sees ---------- */
let small = null;
function undress(e, fresh) {                                           // everybody: off the model with it, and into the air if it has just happened
  const keep = e.mesh.getObjectByName('keep'), shell = keep?.parent; if (!shell) return; const [vx, , vz, dx, dz] = e.state.bare; e.rt.undressed = true; for (const o of [e.mesh.getObjectByName('hubs'), e.ui?.dome, e.sos, ...e.mesh.children.filter(o => o.userData.pax), ...Object.values(e.ui?.mouths || {}).map(m => m.m)]) o?.removeFromParent(); for (const o of [...shell.children]) {
    if (o !== keep && o.name !== 'steer') o.removeFromParent();
  }
  e.sos = null; e.mirrorIn = null;
  if (!fresh) return; if (!small) { small = makeDebris(48); G.scene.add(small.mesh); } const p = e.mesh.position, F = G.colossus?.fx; for (let i = 0; i < 34; i++) { const a = rnd(0, TAU), n = rnd(4, 16); small.drop(w.set(p.x + rnd(-1, 1), p.y + rnd(1, 2.4), p.z + rnd(-1, 1)), u.set(vx + dx * 9 + Math.cos(a) * n, rnd(4, 17), vz + dz * 9 + Math.sin(a) * n), rnd(.12, .34), floorAt); }
  if (F) { for (let i = 0; i < 26; i++) { const a = rnd(0, TAU), n = rnd(3, 14); F.puff(p.x, p.y + 1, p.z, vx * .4 + Math.cos(a) * n, rnd(1, 6), vz * .4 + Math.sin(a) * n, rnd(1.4, 3), 1, 6, '#a58a68', .5); } for (let i = 0; i < 60; i++) { const a = rnd(0, TAU), n = rnd(5, 22); F.spark(p.x, p.y + rnd(.6, 2.4), p.z, vx + Math.cos(a) * n, rnd(2, 14), vz + Math.sin(a) * n, rnd(.6, 1.6), p.y - 1); } }
  snd('crash_big', p, 1, .7); snd('clank', p, 1, .6); snd('glass_break', p, .5, .8); e.oops = G.time;
}
system({ name: 'escape', order: 60.7, fixed() {
  if (!G.host || !ours.size) return; for (const b of bombs) if (b.state.m === 'end' && b.state.hit) for (const c of ours) if (!c.state.bare && c.body && !c.mount && G.time - b.state.hit > Math.max(WHITE, c.p.distanceTo(b.p) / FAST + BEAT) && spares(c)) strip(c, b.p);
}, frame(dt) {
  for (const e of ours) {
    if (e.gone) continue; const b = e.state.bare; if (b && e.bareOf !== e.mesh) { e.bareOf = e.mesh; undress(e, G.time - b[5] < 3); } const d = e.mesh.position.distanceToSquared(G.camera.position);
    if (!b) { if (d > 22000) continue; if (e.chainsOf !== e.mesh) { e.chainsOf = e.mesh; e.chains = ['L', 'R'].map(n => [e.mesh.getObjectByName('tread:' + n), 'wheelM' + n, null]); } for (const c of e.chains) { const W = e.rt.wheels[c[1]]; if (!c[0] || !W) continue; const l = W.th * .47; if (c[2] === null || Math.abs(l - c[2]) > .004) { c[2] = l; chain(c[0], l); } } continue; }
    if (d > 9000) continue; const sit = [...G.players.values()].some(p => p.seat?.to === e.id), going = e.was ? e.mesh.position.distanceTo(e.was) / Math.max(dt, .004) : 0; (e.was ||= V()).copy(e.mesh.position); e.slip = (e.slip || 0) - dt; const F = G.colossus?.fx; if (going > 2.5 && going < 90 && e.slip < 0 && e.mesh.position.y - floorAt(e.mesh.position.x, e.mesh.position.z) < .3) { e.slip = .05; w.set(rnd(-.7, .7), .75, -1.7).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); F?.spark(w.x, w.y, w.z, rnd(-2, 2), rnd(1, 4), rnd(-2, 2), .5, w.y - 1); F?.puff(w.x, w.y, w.z, 0, .8, 0, 1.6, .4, 2.6, '#b99a72', .3); if (Math.random() < .12) snd('scrape', w, clamp(going / 18, .2, .8), rnd(.7, 1.1)); }
    const st = Math.round((e.rt.vSteer || 0) * 5); if (st !== e.st0) { if (e.st0 !== undefined && sit) snd('squeak', e.mesh.position, .35, rnd(1.1, 1.6)); e.st0 = st; } if (e.state.horn && !e.honk) snd('squeak', e.mesh.position, .9, 2); e.honk = e.state.horn;      // the wheel still turns, the horn is a squeak
    if (e.oops && G.time - e.oops > 5.5 && G.me.seat?.to === e.id) { e.oops = 0; G.tell?.('The seats are fine.', 5); }
  }
  small?.tick(dt, () => {});
} });
on('rebase', (dx, dz, k) => { if (!k?.me) small?.shift(dx, dz); for (const e of ours) if (e.was && !k?.has(e)) { e.was.x -= dx; e.was.z -= dz; } });
