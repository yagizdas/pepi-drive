// Seat belts like in an airplane: a lap belt that belongs to the seat. Undone, its two halves lie on the cushion; done up, it is shut over the lap. There is nothing in between.
// Every car seat has one, wherever it is, and every other chair gets one when it is welded to something. Who wears one: car.state.buckled = { playerId: 1 } (vehicles.js 'belt', carwreck.js, passengers.js).
// G.belts.has(car, p): is there a belt where this player sits? No seat, no belt.
import * as T from 'three';
import { G, system, get, touch } from '../core.js';
import { kit, PI } from '../lib.js';
import { CARS } from '../cardata.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), d = V(), W = .023, N = 14, ray = new T.Raycaster(), web = new T.MeshStandardMaterial({ color: '#3b3e44', roughness: .85, side: T.DoubleSide }), done = new Map();
const chair = e => !!e.def.seats && !e.def.parts && !e.def.ride, own = e => e.kind === 'seat' || e.kind === 'gunseat';
// where the eyes of the person are, in the seat's own axes
function eyes(e) {
  const c = e.mount && CARS[get(e.mount.to)?.state.body], i = c && !e.mount.slot.startsWith('weld:') ? c.seats.findIndex(s => s[0] === e.mount.slot) : -1; if (i < 0) return e.def.seats(e)[0].at;
  const s = c.seats[i], p = c.sit[i], k = s[4] ? -1 : 1; return [(p[0] - s[1]) * k, p[1] - s[2], (p[2] - s[3]) * k];
}
// a flat band along points; up: which way its flat side looks
function band(P, up) {
  const cr = new T.CatmullRomCurve3(P, false, 'catmullrom', .4), pos = [], nor = [], idx = []; for (let i = 0; i <= N; i++) { cr.getPoint(i / N, a); cr.getTangent(i / N, d); b.crossVectors(d, up).normalize(); const n = d.cross(b).negate().normalize(); for (const s of [1, -1]) { pos.push(a.x + b.x * W * s, a.y + b.y * W * s, a.z + b.z * W * s); nor.push(n.x, n.y, n.z); } if (i < N) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g;
}
const join = l => { const g = new T.BufferGeometry(), pos = [], nor = [], idx = []; for (const o of l) { const k = pos.length / 3; pos.push(...o.attributes.position.array); nor.push(...o.attributes.normal.array); idx.push(...[...o.index.array].map(i => i + k)); o.dispose(); } g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g; };
const plate = (k, x, y, z, ry = 0, rx = 0) => { k.box(.062, .014, .05, '#aeb1b4', x, y, z, rx, ry); k.box(.05, .008, .038, '#d2d4d6', x, y + .009, z - .003, rx - .08, ry); };      // the buckle with its flap
function cut(e) {                                                      // measured on the cushion itself, once for every kind of seat
  const [ex, , ez] = eyes(e), s = e.state, key = [e.kind, own(e) ? s.body : '', own(e) ? s.slot : '', ex.toFixed(2), ez.toFixed(2)].join(); if (done.has(key)) return done.get(key);
  e.mesh.updateWorldMatrix(true, true); const M = e.mesh.matrixWorld, I = M.clone().invert(), list = [], box = G.hands.boxOf(e), half = Math.min(.215, (box.max.x - box.min.x) / 2 - .045), down = V(0, -1, 0).transformDirection(M); e.mesh.traverse(o => { if (o.isMesh && !o.userData.ghost && o.visible) list.push(o); });
  const eyeY = eyes(e)[1]; let last = eyeY - .69; const top = (x, z) => { ray.set(a.set(x, eyeY - .36, z).applyMatrix4(M), down); ray.far = .9; const h = ray.intersectObjects(list, false)[0]; if (h) last = h.point.applyMatrix4(I).y; return last; };
  const y0 = top(ex, ez + .02), back = ez - .2, open = [], shut = [], k0 = kit(), k1 = kit(), UP = V(0, 1, 0);
  for (const k of [1, -1]) { const P = [0, .25, .5, .75, 1].map(t => { const x = ex + k * (half - t * .07), z = back + .02 + t * (k > 0 ? .2 : .25); return V(x, Math.min(top(x, z), y0 + .05) + .007, z); }); open.push(band(P, UP)); const p = P[4], q = P[3], ry = Math.atan2(p.x - q.x, p.z - q.z); if (k > 0) plate(k0, p.x, p.y + .008, p.z + .02, ry); else { k0.box(.05, .006, .045, '#b9bcc0', p.x, p.y + .004, p.z + .018, 0, ry); k0.box(.03, .005, .02, '#8d9094', p.x, p.y + .004, p.z + .048, 0, ry); } }
  const w = half + .005, y = y0; shut.push(band([V(ex + w, y + .01, back + .03), V(ex + w - .005, y + .085, ez - .06), V(ex + w * .72, y + .15, ez + .085), V(ex, y + .165, ez + .135), V(ex - w * .72, y + .15, ez + .085), V(ex - w + .005, y + .085, ez - .06), V(ex - w, y + .01, back + .03)], V(0, .8, .6))); plate(k1, ex, y + .172, ez + .143, 0, .62);
  const o = { open: [join(open), k0.mesh('metal')], shut: [join(shut), k1.mesh('metal')] }; done.set(key, o); return o;
}
function dress(e) {
  if (e.belt) { e.belt.g.removeFromParent(); } const c = cut(e), g = new T.Group(), side = l => { const o = new T.Group(); for (const m of [new T.Mesh(l[0], web), l[1].clone()]) { m.userData = { ghost: true }; m.raycast = () => {}; m.castShadow = false; m.receiveShadow = true; o.add(m); } g.add(o); return o; }; g.userData.ghost = true; e.belt = { g, on: e.mesh, at: placeOf(e), open: side(c.open), shut: side(c.shut) }; e.belt.shut.visible = false; e.mesh.add(g);
}
const placeOf = e => e.mount ? e.mount.to + e.mount.slot : '', carOf = e => { while (e?.mount) e = get(e.mount.to); return e?.def.parts ? e : null; };
function sitter(e, c) { for (const p of G.players.values()) if (p.seat?.to === c.id) { const s = c.def.seats(c)[p.seat.i]; if (s && (s.roof ? s.z === e.mount.slot : c.rt.slots?.[s.name] === e)) return p; } return null; }

G.belts = { has(c, p) { const s = c.def.seats(c)[p.seat?.i]; return !!s && (s.roof ? !!s.z?.startsWith('weld:') : !!c.rt?.slots?.[s.name]); } };
let list = [], look = 0;
system({ name: 'belts', order: 61, frame() {
  const eye = G.me?.eye; if (!eye) return; if (G.time > look || G.time < look - 1) { look = G.time + .4; list = []; for (const e of G.ents.values()) if (e.def.seats && (own(e) || chair(e) && e.mount?.slot?.startsWith('weld:')) && e.mesh.getWorldPosition(a).distanceToSquared(eye) < 240) list.push(e); else if (e.belt && !own(e) && !e.mount) { e.belt.g.removeFromParent(); e.belt = null; } }
  for (const e of list) { if (e.gone) continue; if (!e.belt || e.belt.on !== e.mesh || e.belt.at !== placeOf(e)) dress(e); const c = e.mount && carOf(e), p = c && sitter(e, c), on = !!p && !!c.state.buckled?.[p.id]; e.belt.shut.visible = on; e.belt.open.visible = !on; }
},
fixed() { if (!G.host) return; for (const p of G.players.values()) { const c = p.seat && get(p.seat.to); if (c?.state.buckled?.[p.id] && c.rt?.slots && !G.belts.has(c, p)) { c.state.buckled = { ...c.state.buckled }; delete c.state.buckled[p.id]; touch(c); } } } });
// also when one looks at something else than the car (T itself: vehicles.js)
(G.handy ||= []).push((p, L, held, list) => { const c = p.seat && get(p.seat.to); if (c?.def.parts && c.def.seats(c)[p.seat.i]?.roof && !c.state.buckled?.[p.id] && G.belts.has(c, p) && !list.some(k => k.key === 'KeyT')) list.push({ key: 'KeyT', icon: 'belt', id: 'belt', text: 'Seat belt', run() {} }); });
