// The Foreman (CARS.escape) and the wave: when the machine goes off, the wave takes everything off it wherever it stands. What stays is six seats on two rails, a steering wheel, and whoever sat there. They slide on and keep steering. Nobody in it is hurt.
//   state.bare   [vx, vy, vz, dx, dz, t]: how fast it went, which way the wave went, when. The host sets it once; everybody lets the slabs fly from that, as a picture only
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
  c.rt.undressed = c.rt.dirty = true; c.body.setLinvel({ x: l.x + v.x * 13, y: 3.5, z: l.z + v.z * 13 }, true); c.body.setAngvel({ x: 0, y: rnd(2.2, 3.4) * (Math.random() < .5 ? -1 : 1), z: 0 }, true); touch(c);
}
G.escape = { spares, strip, safe: p => !!p.seat && spares(get(p.seat.to)) };

/* ---------- the slabs in the air ---------- */
let small = null; const flying = [], box = new T.Box3(), one = new T.Box3();
function measure(o) { box.makeEmpty(); o.traverse(m => { if (!m.isMesh) return; if (m.isInstancedMesh) one.set(w.set(m.userData.x - .3, 0, -2.3), u.set(m.userData.x + .3, 1, 2.3)); else { m.geometry.computeBoundingBox(); one.copy(m.geometry.boundingBox); if (m.parent !== o) return; } box.union(one); }); return box; }
function undress(e, fresh) {                                           // everybody: off the model with it, and into the air if it has just happened
  const keep = e.mesh.getObjectByName('keep'), shell = keep?.parent; if (!shell) return; const [vx, , vz, dx, dz] = e.state.bare; e.rt.undressed = true; for (const o of [e.mesh.getObjectByName('hubs'), e.ui?.dome, e.sos, ...e.mesh.children.filter(o => o.userData.pax), ...Object.values(e.ui?.rings || {})]) o?.removeFromParent(); for (const o of [...shell.children]) {
    if (o === keep || o.name === 'steer') continue; if (!fresh || !o.name.startsWith('piece:')) { o.removeFromParent(); continue; } const name = o.name.slice(6), b = measure(o), c = b.getCenter(V()), s = b.getSize(V()), g = new T.Group(); if (b.isEmpty()) { o.removeFromParent(); continue; }
    o.removeFromParent(); o.position.copy(c).negate(); g.add(o); g.quaternion.copy(e.mesh.quaternion); g.position.copy(c).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); G.scene.add(g); u.set(c.x * rnd(7, 11), 0, c.z * rnd(3, 5)).applyQuaternion(e.mesh.quaternion); const up = { roofF: 19, roofB: 23, visor: 15, belly: 3, beacon: 31, desk: 12, blade: 9 }[name] ?? rnd(7, 14), k = name === 'beacon' ? 0 : name === 'belly' ? .3 : 1;
    flying.push({ e, name, g, s, v: V(vx + u.x * k + dx * rnd(7, 14) * k, up, vz + u.z * k + dz * rnd(7, 14) * k), w: V(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalize(), spin: rnd(3, 8) * (name === 'belly' ? .3 : 1), thin: s.x < s.y && s.x < s.z ? V(1) : s.y < s.z ? V(0, 1) : V(0, 0, 1), low: Math.min(s.x, s.y, s.z) / 2, hits: 0, lie: null, t: 0 });
  }
  e.sos = null; e.mirrorIn = null;
  if (!fresh) return; if (!small) { small = makeDebris(48); G.scene.add(small.mesh); } const p = e.mesh.position, F = G.colossus?.fx; for (let i = 0; i < 34; i++) { const a = rnd(0, TAU), n = rnd(4, 16); small.drop(w.set(p.x + rnd(-1, 1), p.y + rnd(1, 2.4), p.z + rnd(-1, 1)), u.set(vx + dx * 9 + Math.cos(a) * n, rnd(4, 17), vz + dz * 9 + Math.sin(a) * n), rnd(.12, .34), floorAt); }
  if (F) { for (let i = 0; i < 26; i++) { const a = rnd(0, TAU), n = rnd(3, 14); F.puff(p.x, p.y + 1, p.z, vx * .4 + Math.cos(a) * n, rnd(1, 6), vz * .4 + Math.sin(a) * n, rnd(1.4, 3), 1, 6, '#a58a68', .5); } for (let i = 0; i < 60; i++) { const a = rnd(0, TAU), n = rnd(5, 22); F.spark(p.x, p.y + rnd(.6, 2.4), p.z, vx + Math.cos(a) * n, rnd(2, 14), vz + Math.sin(a) * n, rnd(.6, 1.6), p.y - 1); } }
  snd('crash_big', p, 1, .7); snd('clank', p, 1, .6); snd('glass_break', p, .5, .8); e.oops = G.time;
}
// how the ground lies under something of radius r: where its middle rests and which way is up. Flat on a slope, half of it hung in the air
function lying(p, r) { const a = floorAt(p.x + r, p.z), b = floorAt(p.x - r, p.z), c = floorAt(p.x, p.z + r), d = floorAt(p.x, p.z - r); return { y: Math.min(floorAt(p.x, p.z), (a + b + c + d) / 4), up: V(b - a, 2 * r, d - c).normalize() }; }
// at which height its lowest corner touches the ground when it lies as q: some pieces have less in them than their box says
function foot(g, q) { let best = -1e9; const c = V(); g.updateMatrixWorld(true); const back = g.matrixWorld.clone().invert(); g.traverse(m => { if (!m.isMesh || m.isInstancedMesh) return; const p = m.geometry.attributes.position, n = Math.max(1, Math.floor(p.count / 160)); for (let i = 0; i < p.count; i += n) { c.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).applyMatrix4(back).applyQuaternion(q); best = Math.max(best, floorAt(g.position.x + c.x, g.position.z + c.z) - c.y); } }); return best < -1e8 ? 1e9 : best - .02; }
function fly(o, dt) {
  const { g, e } = o, p = g.position; o.t += dt; if (o.lie) { o.k = Math.min(1, o.k + dt * 4); g.quaternion.slerpQuaternions(o.lie[0], o.lie[1], smooth(0, 1, o.k)); p.y += (o.y - p.y) * Math.min(1, dt * 12); return; }
  o.v.y -= 15 * dt; p.addScaledVector(o.v, dt); g.quaternion.premultiply(q.setFromAxisAngle(o.w, o.spin * dt)); if (o.name === 'beacon' && !e.gone && o.v.y < 6) { w.set(.1, 0, 3.4).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); const k = 1 - Math.exp(-2.2 * dt); p.x += (w.x - p.x) * k; p.z += (w.z - p.z) * k; }      // the lamp from the roof comes down last, right in front of them
  const f = floorAt(p.x, p.z), r = Math.max(o.low, Math.hypot(o.s.x, o.s.y, o.s.z) * .3); if (p.y > f + r || o.v.y > 0) return; p.y = f + r; const hard = -o.v.y; o.hits++; const d = p.distanceTo(G.camera.position); if (d < 160 && hard > 3) { snd(o.name === 'beacon' ? 'clank' : o.hits > 1 ? 'crash_small' : 'crash', p, clamp(hard / 16) * clamp(1.2 - d / 160), o.name === 'beacon' ? 1.7 : rnd(.55, .9)); const F = G.colossus?.fx; if (F) for (let i = 0; i < 6; i++) F.puff(p.x, f + .2, p.z, rnd(-3, 3), rnd(.5, 2), rnd(-3, 3), 1.8, .5, 3, '#b99a72', .4); }
  o.v.x *= .62; o.v.z *= .62; o.v.y = hard * .34; o.spin *= .6; o.w.set(o.v.z, rnd(-1, 1), -o.v.x).normalize(); if (o.hits > 2 || hard < 3.5) { w.copy(o.thin).applyQuaternion(g.quaternion); const n = lying(p, Math.max(o.s.x, o.s.y, o.s.z) * .35), k = w.dot(n.up) < 0 ? -1 : 1; u.copy(n.up).multiplyScalar(k); o.lie = [g.quaternion.clone(), q2.setFromUnitVectors(w, u).multiply(g.quaternion).clone()]; o.y = Math.min(n.y + o.low * .85, foot(g, o.lie[1])); o.k = 0; }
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
  for (let i = flying.length - 1; i >= 0; i--) { const o = flying[i]; if (o.e.gone || o.t > 30 && (o.g.position.distanceToSquared(G.camera.position) > 160000 || o.t > 900)) { o.g.removeFromParent(); flying.splice(i, 1); continue; } fly(o, dt); }
  small?.tick(dt, () => {});
} });
on('rebase', (dx, dz) => { small?.shift(dx, dz); for (const o of flying) { o.g.position.x -= dx; o.g.position.z -= dz; } for (const e of ours) if (e.was) { e.was.x -= dx; e.was.z -= dz; } });
