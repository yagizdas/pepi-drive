// What stands fixed until something hits it harder than it can bear: walls of boards, glass, posts, fences, rails, canopies. And furniture, which only stands there by its own weight.
//   G.giveway.site({ id, body, frags, ground(x, z) }) => site       a fixed body whose colliders may give way. frag: { w, h, d, p, q, k, c, ci, col, hide(), geo() }, all in the space of the body
//   G.giveway.close(site)    site.gone: Map(index => 0 or [yaw, tilt] of something bent)       emit('gaveway', site, i, mover or null, newtons)
// Force is what counts, in newtons of the physics engine: mass x speed / one step (900 kg at 60 km/h: about 900 kN, 80 kg of crate thrown at 5 m/s: 24 kN).
// Kinds: glass, board, post (wood, snaps), wood (a wall of boards), tin (sheet), steel (bends), box (stands loose, gets knocked over), deck (roofs and canopies: come down when nothing holds them up), stone (never).
// What broke is remembered in G.save.broken[id] as 'index.index.index:yaw:tilt', base 36.
import * as T from 'three';
import { G, STEP, LAYER, layers, system, define, spawn, remove, on, emit, is, touch } from '../core.js';
import { hang } from '../bonds.js';
import { clamp, hash, MAT, kit, PI } from '../lib.js';
import * as A from '../art/buildings.js'; import { REAL } from '../art/real.js'; import { PERCH } from '../art/people.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), n = V(), lv = V(), w = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), UP = V(0, 1, 0), m4 = new T.Matrix4(), one = V(1, 1, 1);
const snd = (s, p, v = 1, r = 1) => G.sfx.play(s, p, v, r), xyz = v => ({ x: v.x, y: v.y, z: v.z }), r2 = v => Math.round(v * 100) / 100;
export const STRENGTH = { glass: 900, board: 2.2e4, post: 6e4, wood: 3.4e5, tin: 1.7e5, steel: 2.6e5, box: 1.1e5, deck: 7e5, stone: Infinity };
const SOUND = { glass: ['glass_break', 1], board: ['snap', .7], post: ['snap', 1], wood: ['crate_break', 1], tin: ['crash_small', 1], steel: ['clang', 1], box: ['crash_small', .7], deck: ['crash_big', .8] };
const sites = new Map(), byCol = new Map(), rubble = new Set(); const CAP = 64;

/* ---------- what is it made of ---------- */
export function kindOf(s) {
  if (s.k) return s.k; const [x, y, z] = [s.w, s.h, s.d].sort((a, b) => a - b), top = s.p[1] + s.h / 2; if (!s.c) return 'stone'; if (s.c === '#a29b8e' && z > .5) return 'stone';
  if (y * z > 4 && top - s.h > 1.8) return 'deck'; if (top < .3 || x >= .34 && x * y * z > .9) return 'stone'; if (y * z > 4) return 'deck'; if (y <= .34 && z > .9) return s.m === 'metal' || s.c === '#8b8f90' ? 'steel' : 'post'; if (x <= .06) return 'board'; return 'box';
}
const force = f => f.F ? f.F : f.k === 'post' || f.k === 'steel' ? STRENGTH[f.k] * clamp((f.t / .1) ** 2, .5, 6) : STRENGTH[f.k];
const kilos = f => { if (f.kg) return f.kg; const [x, y, z] = [f.w, f.h, f.d].sort((a, b) => a - b); return f.k === 'glass' ? y * z * 10 : f.k === 'wood' ? y * z * 13 : f.k === 'tin' ? y * z * 9 : f.k === 'deck' ? clamp(y * z * 11, 20, 260) : f.k === 'steel' ? clamp(z * 7, 4, 90) : clamp(x * y * z * 330, 1, 90); };

/* ---------- places where things can give way ---------- */
const broken = () => G.save.broken ||= {};
const write = s => { const t = [...s.gone].map(([i, v]) => i.toString(36) + (v ? `:${r2(v[0])}:${r2(v[1])}` : '')).join('_'); broken()[s.id] = t; if (s.stump && !s.stump.gone) { s.stump.state.b = t; touch(s.stump); } };
const parse = t => { const m = new Map(); if (typeof t === 'string') for (const x of t.split('_')) { const [i, y, l] = x.split(':'); if (i) m.set(parseInt(i, 36), y === undefined ? 0 : [+y, +l]); } return m; };
define('stump', { nosave: true, fixed: true, body: true, far: 500, state: { s: '', b: '' }, tags: ['notug'] });               // the fixed point everything that still hangs on hangs from; it also tells guests what is gone
function stump(s) { if (!s.stump || s.stump.gone) { const t = s.body.translation(), r = s.body.rotation(); s.stump = spawn('stump', { pos: [t.x, t.y, t.z], rot: [r.x, r.y, r.z, r.w], state: { s: s.id, b: '' } }); } return s.stump; }
function site({ id, body, frags, ground }) {
  close(sites.get(id)); const s = { id, body, frags, ground, gone: new Map(), stump: null, r: 0, links: null, bent: [] }; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, y1 = -1e9;
  frags.forEach((f, i) => { if (!f) return; f.t = Math.min(f.w, f.h, f.d); f.F = force(f); if (f.F === Infinity) return; const e = Math.max(f.w, f.h, f.d) / 2; x0 = Math.min(x0, f.p.x - e); x1 = Math.max(x1, f.p.x + e); z0 = Math.min(z0, f.p.z - e); z1 = Math.max(z1, f.p.z + e); y1 = Math.max(y1, f.p.y + e); byCol.set(f.col.handle, [s, i]); });
  s.mid = V((x0 + x1) / 2, y1 / 2, (z0 + z1) / 2); s.hx = (x1 - x0) / 2; s.hz = (z1 - z0) / 2; s.top = y1; sites.set(id, s);
  if (G.host) { const was = parse(broken()[id]); if (was.size) { for (const [i, v] of was) out(s, i, v); write(s); stump(s); write(s); } } else for (const e of G.ents.values()) if (e.kind === 'stump' && e.state.s === id) apply(s, e.state.b); return s;
}
function close(s) { if (!s) return; if (sites.get(s.id) === s) sites.delete(s.id); for (const f of s.frags) if (f?.col) byCol.delete(f.col.handle); for (const m of s.bent) { m.parent?.remove(m); } if (G.host) { for (const e of [...rubble]) if (e.state.s === s.id) remove(e); if (s.stump && !s.stump.gone) remove(s.stump); } s.stump = null; }
function out(s, i, v) {                                                // takes the fragment itself away; v: it lies bent instead
  const f = s.frags[i]; if (!f || s.gone.has(i)) return; s.gone.set(i, v || 0); f.keepsake?.(); f.hide(); for (const x of [f, ...(f.more || [])]) if (x.col) { byCol.delete(x.col.handle); if (s.body.isValid?.() !== false) G.phys.removeCollider(x.col, true); x.col = null; }
  if (v && f.geo) { const g = look(f, true); if (!g) return; a.set(0, -f.h / 2, 0).applyQuaternion(f.q).add(f.p); q.setFromAxisAngle(b.set(Math.cos(v[0]), 0, -Math.sin(v[0])), v[1]); const h = new T.Group(); h.position.copy(f.p).sub(a).applyQuaternion(q).add(a); h.quaternion.copy(q).multiply(f.q); h.add(g); f.home?.add(h); s.bent.push(h); }
}
// it goes without a sound and without pieces: the machine has come past (exhaust.js). The host tells everybody
function take(s, i) { if (s.frags[i]?.twin) i = s.frags.indexOf(s.frags[i].twin); if (s.gone.has(i) || !s.frags[i]) return; s.frags[i].quiet = true; out(s, i); if (G.host) write(s); }
const apply = (s, t) => { for (const [i, v] of parse(t)) out(s, i, v); };

/* ---------- pieces ---------- */
function look(f) {                                                     // the very geometry that stood there, seen from the middle of the fragment
  const l = f.geo?.(); if (!l?.length) return null; const g = new T.Group(), i = new T.Group(); q.copy(f.q).invert(); i.quaternion.copy(q); i.position.copy(f.p).negate().applyQuaternion(q); for (const [geo, mat, sh = true] of l) { const m = new T.Mesh(geo, mat); m.castShadow = sh; m.receiveShadow = true; i.add(m); } g.add(i); return g;
}
const glassy = new T.MeshStandardMaterial({ forceSinglePass: true, color: '#cfe6e2', transparent: true, opacity: .5, roughness: .1, side: T.DoubleSide, depthWrite: false });
const plank = (w, h, d, c, ci, jag, seed) => { const k = kit(), col = new T.Color(c || '#8d6440'), t = .8 + hash(seed, 3) * .35; col.multiplyScalar(t); const inn = ci ? new T.Color(ci).multiplyScalar(t) : col.clone().multiplyScalar(.8), raw = new T.Color('#c39a68'); const dir = d <= w ? 2 : 0;
  k.box(w, h, d, (p, m) => (dir ? m.z : m.x) < -.5 ? inn : Math.abs(m.y) > .5 ? raw : col); if (jag) for (const s of jag === 2 ? [1, -1] : [jag > 0 ? 1 : -1]) for (let i = 0; i < 3; i++) { const l = .06 + hash(seed, i, s) * .16; k.box(w * .28, l, d * .7, raw, (i - 1) * w * .32, s * (h / 2 + l / 2 - .01), 0, 0, 0, (hash(seed, i, 7) - .5) * .3); } return k.mesh('matte'); };
const rub = define('rubble', { mass: 8, nosave: true, tags: ['junk'], feel: 260, drag: .08, spin: .5, ccd: true, state: { s: '', i: -1, w: .3, h: 1, d: .05, c: 0, ci: 0, kg: 5, k: 'wood', j: 0 },
  model(e) { const s = e.state, f = s.i >= 0 && sites.get(s.s)?.frags[s.i]; if (f) { const g = look(f); if (g) return g; } if (s.k === 'glass') { const m = new T.Mesh(new T.BoxGeometry(s.w, s.h, s.d), glassy); return m; } return plank(s.w, s.h, s.d, s.c, s.ci, s.j, e.id); },
  shape: e => { const s = e.state, k = v => Math.max(.02, v * .9 - .01), foot = s.k === 'steel' && s.i >= 0 ? Math.min(.45, s.h * .4) : 0; if (foot) return [{ w: k(s.w), h: s.h - foot, d: k(s.d), at: [0, foot / 2, 0], mass: s.kg, friction: .5 }]; return [{ w: k(s.w), h: k(s.h), d: k(s.d), mass: s.kg, friction: s.k === 'tin' || s.k === 'steel' ? .45 : .75 }]; },
  spawned(e) { e.def = Object.create(rub, { mass: { value: e.state.kg, enumerable: true }, snd: { value: ['tin', 'steel'].includes(e.state.k) ? 'metal' : 'wood' } }); rubble.add(e); if (e.state.kg > 45 && e.body) for (let i = 0; i < e.body.numColliders(); i++) e.body.collider(i).setCollisionGroups(layers(LAYER.GROUND, 0xffff)); if (G.host && rubble.size > CAP) thin(); }, removed(e) { rubble.delete(e); } });
const range = p => { let d = 1e9; for (const o of G.players.values()) d = Math.min(d, o.pos.distanceToSquared(p)); return d; };
function thin() { let far = null, fd = -1; for (const e of rubble) { if (e.holder || G.time - e.born < 2) continue; const d = range(e.p) + (e.body?.isSleeping() ? 60 : 0) + (e.state.k === 'glass' ? 400 : 0); if (d > fd) { fd = d; far = e; } } if (far) remove(far); }
const world = (s, p, o = V()) => { const t = s.body.translation(), r = s.body.rotation(); return o.copy(p).applyQuaternion(q.set(r.x, r.y, r.z, r.w)).add(w.set(t.x, t.y, t.z)); };
const turned = (s, r) => { const o = s.body.rotation(); return q2.set(o.x, o.y, o.z, o.w).multiply(r); };
function piece(s, f, i, o = {}) {                                       // o: x, y, z offset and w, h, d of a cut; without it the whole thing
  const dim = { w: o.w ?? f.w, h: o.h ?? f.h, d: o.d ?? f.d }, p = world(s, c.set(o.x || 0, o.y || 0, o.z || 0).applyQuaternion(f.q).add(f.p)), r = turned(s, f.q).clone(), v = o.v || [0, 0, 0];
  return spawn('rubble', { pos: p.toArray(), rot: r.toArray(), vel: v, state: { s: s.id, i: o.w || o.h ? -1 : i, ...dim, c: typeof f.c === 'string' ? f.c : f.c?.isColor ? '#' + f.c.getHexString() : 0, ci: typeof f.ci === 'string' ? f.ci : 0, kg: +(o.kg ?? kilos(f)).toFixed(2), k: f.k, j: o.j || 0 } });
}
const pin = (s, e, f, off, o = {}) => { a.copy(off).applyQuaternion(f.q).add(f.p); const t = stump(s); for (let j = 0; j < e.body.numColliders(); j++) e.body.collider(j).setCollisionGroups(layers(LAYER.ITEM, LAYER.GROUND)); e.soft = G.time + .3; e.log = !!f.falls; soft.add(e); return hang(e, t, { at: a.toArray(), ...o }); };
// a joint holds like a rock for as long as one step lasts. What still hangs on one is passed through by whoever broke it, and becomes solid again once nobody is inside it
const soft = new Set(), clear = () => { for (const e of soft) { if (e.gone || !e.body) { soft.delete(e); continue; } if (G.time < e.soft) continue; const C = e.body.collider(0); if (G.phys.intersectionWithShape(C.translation(), C.rotation(), C.shape, undefined, layers(0xffff, LAYER.CAR | LAYER.MOB), undefined, e.body)) continue; C.setCollisionGroups(e.log ? layers(LAYER.GROUND, 0xffff & ~LAYER.CAR) /* people climb over a felled pole, cars roll over it: held at its foot and leaning, it was a ramp that lifted four tonnes */ : e.state.kg > 45 ? layers(LAYER.GROUND, 0xffff) : layers(LAYER.ITEM, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.MOB)); soft.delete(e); } };

/* ---------- giving way ---------- */
// hit: { at: world point, dir: world direction of the push, J: impulse left for the pieces, v: speed they may reach }
export function give(s, i, hit = {}, by = null, N = 0) {
  if (s.frags[i]?.twin) i = s.frags.indexOf(s.frags[i].twin); const f = s.frags[i]; if (!G.host || !f || s.gone.has(i) || f.F === Infinity) return; const dir = hit.dir || V(0, 0, 0), kg = kilos(f), at = hit.at || world(s, f.p), speed = Math.min(hit.v || 0, (hit.J || 0) / kg), push = k => [dir.x * speed * k, Math.max(0, dir.y * speed * k) + speed * .08 * k, dir.z * speed * k];
  const t = s.body.translation(), r = s.body.rotation(), L = b.copy(at).sub(w.set(t.x, t.y, t.z)).applyQuaternion(q.set(-r.x, -r.y, -r.z, r.w)).sub(f.p).applyQuaternion(q.copy(f.q).invert()).clone(), D = dir.clone().applyQuaternion(q.set(-r.x, -r.y, -r.z, r.w)), P = [], seed = i * 7 + s.frags.length; let bent = null; f.keepsake?.();
  const [name, vol] = f.snd ? [f.snd, 1] : SOUND[f.k] || SOUND.box; snd(name, at, vol, f.k === 'glass' ? 1 : clamp(1.35 - kg / 90, .7, 1.3)); emit('noise', at, f.k === 'glass' ? .6 : clamp(.35 + kg / 80), by?.kind ? null : by);
  if (f.k === 'glass') { const k = clamp(Math.round(f.w * f.h * 4), 3, 6); for (let j = 0; j < k; j++) { const u = (j % 2 - .5) * f.w * .5, v = ((j >> 1) / Math.ceil(k / 2) - .3) * f.h, sz = .16 + hash(seed, j) * .2; P.push(piece(s, f, i, { x: u, y: v, w: sz, h: sz * (.7 + hash(seed, j, 2)), d: .012, kg: .25, v: push(.4 + hash(seed, j, 4) * .8) })); } }
  else if (f.planks) { const m = f.planks, H = f.h / m; for (let j = 0; j < m; j++) { const y = (j + .5) * H - f.h / 2, e = piece(s, f, i, { y, h: H * .42, d: .045, kg: kg / m, v: push(.5 + hash(seed, j) * .5) }); P.push(e); if (j < 2 && Math.abs(L.x) > .3) pin(s, e, f, a.set(-Math.sign(L.x) * f.w / 2, y, 0), { strength: 1600 }); } }
  else if (f.k === 'wood' && f.h > .5 && f.w > .3) {                    // boards: the ones that took the blow snap, the outer ones may keep hanging from the top
    const m = clamp(Math.round(f.w / .34), 1, 6), W = f.w / m, d = Math.min(.055, f.d); let hung = 0; for (let j = 0; j < m; j++) { const x = (j + .5) * W - f.w / 2, near = Math.abs(x - L.x) < Math.max(W, .5), cut = clamp(L.y / f.h + .5 + (hash(seed, j) - .5) * .2, .22, .78);
      if (near && f.h > 1.2) { P.push(piece(s, f, i, { x, y: -f.h / 2 + f.h * cut / 2, w: W * .95, h: f.h * cut, d, kg: kg / m * cut, v: push(.9), j: 1 })); const up = piece(s, f, i, { x, y: f.h * cut / 2, w: W * .95, h: f.h * (1 - cut), d, kg: kg / m * (1 - cut), v: push(.6), j: -1 }); P.push(up); if (hung < 2 && hash(seed, j, 5) < .5 && pin(s, up, f, a.set(x, f.h / 2 - .03, 0), { strength: 1500 })) hung++; }
      else { const e = piece(s, f, i, { x, w: W * .95, h: f.h, d, kg: kg / m, v: push(.5) }); P.push(e); if (hung < 2 && pin(s, e, f, a.set(x + W * .3 * (j % 2 ? 1 : -1), f.h / 2 - .04, 0), { strength: 1900 })) hung++; } } }
  else if (f.k === 'post' && f.h > .9 && Math.abs(b.copy(UP).applyQuaternion(f.q).y) > .7) { const cut = clamp(L.y / f.h + .5, .12, .7), lo = piece(s, f, i, { y: -f.h / 2 + f.h * cut / 2, h: f.h * cut, w: f.w, kg: kg * cut, v: push(.3), j: 1 }), up = piece(s, f, i, { y: f.h * cut / 2, h: f.h * (1 - cut), w: f.w, kg: kg * (1 - cut), v: push(.8), j: -1 }); P.push(lo, up); pin(s, lo, f, a.set(0, -f.h / 2 + .02, 0), { strength: 5000 }); }
  else if (f.falls && !f.more) {                                       // a pole or a lamp snaps off at the ground and is as loose as anything from then on: its foot is kicked away in front, its top comes down where it likes, on the roof too
    const e = piece(s, f, i), B = e.body; P.push(e); const me = heavy(B, at, n.copy(dir)), K = Math.min((hit.J || 0) * .6, me * (hit.v || 0) * 1.15); B.applyImpulseAtPoint({ x: dir.x * K, y: Math.max(0, dir.y) * K + K * .06, z: dir.z * K }, xyz(at), true); B.setAngularDamping(.35); e.bend = { s, i, free: true };
    const sp = Math.min(hit.v || 0, 26); if (by?.rt?.cols && sp > 3) G.wreck?.batter(by, at, n.copy(dir).negate().clone(), { deep: .018 * sp, w: f.w + .06, en: sp * sp * .32 }); }                 // it goes through the pole before the sheet metal had time to give: the dent is made here, as wide as the pole
  else if (f.k === 'steel' && Math.abs(b.copy(UP).applyQuaternion(f.q).y) > .7) { const e = piece(s, f, i); P.push(e); a.set(D.z, 0, -D.x); if (a.lengthSq() < .01) a.set(1, 0, 0); a.normalize(); const ax = a.toArray(); if (f.more) pin(s, e, f, a.set(-Math.sign(L.x || 1) * f.w * .38, -f.h / 2 + .05, 0), { strength: 9e4 }); else pin(s, e, f, a.set(0, -f.h / 2 + .03, 0), { axis: ax, min: -.05, max: 1.55, ...(f.falls ? { spring: .01, rest: 0, damp: .4 } : { rest: clamp(.3 + (hit.v || 3) * .08, .4, 1.45), spring: 900, damp: 110 }), strength: 9e4 }); if (f.falls) e.body.applyImpulseAtPoint({ x: dir.x * speed * kg * .5, y: 0, z: dir.z * speed * kg * .5 }, xyz(at), true); bent = e; e.bend = { s, i, yaw: Math.atan2(D.x, D.z) }; }
  else if (f.k === 'tin' || f.k === 'deck') { const e = piece(s, f, i, { v: push(.7) }); P.push(e); if (f.k === 'tin' && f.h > .6) pin(s, e, f, a.set((L.x > 0 ? -1 : 1) * f.w / 2, f.h / 2, 0), { strength: 3500 }); }
  else P.push(piece(s, f, i, { v: push(.9) }));
  out(s, i); emit('gaveway', s, i, by, N, P); hold(s, i, hit.depth || 0); write(s); stir(at, 5); return P;
}
const stir = (p, r) => { for (const e of G.ents.values()) if (e.body && !e.def.fixed && !e.mount && e.body.isSleeping() && e.p.distanceToSquared(p) < r * r) e.body.wakeUp(); };

/* ---------- what holds up what ---------- */
const box = f => { const e = [0, 1, 2].map(k => { let v = 0; [[f.w, 1, 0, 0], [f.h, 0, 1, 0], [f.d, 0, 0, 1]].forEach(([l, x, y, z]) => { v += Math.abs(a.set(x, y, z).applyQuaternion(f.q).getComponent(k)) * l / 2; }); return v; }); return [f.p.x - e[0], f.p.x + e[0], f.p.y - e[1], f.p.y + e[1], f.p.z - e[2], f.p.z + e[2]]; };
function links(s) {
  const B = s.frags.map(f => f && box(f)), L = s.links = B.map(() => []), g = .07; s.box = B; s.foot = B.map((x, i) => x && (s.frags[i].k === 'stone' || x[2] < .32 + (s.ground?.(s.frags[i].p.x, s.frags[i].p.z) || 0)));
  for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const x = B[i], y = B[j]; if (x && y && x[0] - g < y[1] && y[0] - g < x[1] && x[2] - g < y[3] && y[2] - g < x[3] && x[4] - g < y[5] && y[4] - g < x[5]) { L[i].push(j); L[j].push(i); } }
  s.level = B.map((x, i) => !!x && !s.foot[i] && s.frags[i].k === 'deck' && steady(s, i, () => true));
}
function steady(s, i, still) { const x = s.box[i], u = [1e9, -1e9, 1e9, -1e9]; let k = 0; for (const j of s.links[i]) { const y = s.box[j]; if (!still(j) || s.frags[j].k === 'glass' || y[3] > x[3] - .02 && s.frags[j].k !== 'stone') continue; k++; u[0] = Math.min(u[0], Math.max(x[0], y[0])); u[1] = Math.max(u[1], Math.min(x[1], y[1])); u[2] = Math.min(u[2], Math.max(x[4], y[4])); u[3] = Math.max(u[3], Math.min(x[5], y[5])); } const p = s.frags[i].p; s.hold = k ? u : null; return k > 0 && p.x > u[0] - .15 && p.x < u[1] + .15 && p.z > u[2] - .15 && p.z < u[3] + .15; }
function hold(s, i0, depth) {
  if (!s.links) { s.gone.delete(i0); links(s); s.gone.set(i0, 0); } if (depth > 6) return; const L = s.links, up = j => s.frags[j] && !s.gone.has(j), ok = new Set(), todo = []; s.foot.forEach((x, i) => { if (x && up(i)) { ok.add(i); todo.push(i); } }); while (todo.length) for (const j of L[todo.pop()]) if (up(j) && !ok.has(j) && s.frags[j].k !== 'glass') { ok.add(j); todo.push(j); }
  const near = new Set([i0]); let ring = [i0]; for (let k = 0; k < 3; k++) { const next = []; for (const i of ring) for (const j of L[i]) if (!near.has(j)) { near.add(j); next.push(j); } ring = next; }
  for (const i of near) if (up(i)) { if (s.frags[i].k === 'glass') { if (!L[i].some(j => ok.has(j))) fall.push([s, i, null, depth + 1]); } else if (!ok.has(i)) { if (s.frags[i].F < Infinity) fall.push([s, i, null, depth + 1]); } else if (s.level[i] && !steady(s, i, j => ok.has(j) && up(j))) fall.push([s, i, s.hold && [...s.hold], depth + 1]); }
}
const fall = [];
function drop() {                                                      // a few per step: what lost its hold comes down, hinged on whatever still holds one side
  for (let k = 0; k < 4 && fall.length; k++) { const [s, i, u, depth] = fall.shift(), f = s.frags[i]; if (!sites.has(s.id) || s.gone.has(i)) continue; if (f.k === 'glass') { give(s, i, { depth }); continue; } f.keepsake?.(); const e = piece(s, f, i, f.k === 'deck' ? { kg: kilos(f) } : {});
    if (u) { const cx = (u[0] + u[1]) / 2, cz = (u[2] + u[3]) / 2, along = u[1] - u[0] > u[3] - u[2] ? [1, 0, 0] : [0, 0, 1], y = s.box[i][2] + .03; if (Math.max(u[1] - u[0], u[3] - u[2]) > .5) hang(e, stump(s), { at: [cx, y, cz], axis: along, strength: 1.4e4 }); else hang(e, stump(s), { at: [cx, y, cz], strength: 5e3 }); }
    out(s, i); snd(f.k === 'deck' ? 'wood_creak' : 'snap', e.p, .9); emit('gaveway', s, i, null, 0, [e]); hold(s, i, depth); write(s); }
}

/* ---------- who is about to hit it ----------
   A contact force is only known when the step is over, and by then the car has already been stopped. So the step before is looked at: mass and closing speed give the same number, and what is too weak
   gives way in time, taking exactly its own strength (times one step) out of whoever hit it. */
const nearList = [];
function reach(e) { if (e.girth && e.girthN === e.body.numColliders()) return e.girth; let r = .3; for (let i = 0; i < e.body.numColliders(); i++) { const k = e.body.collider(i), t = k.translation(), h = k.halfExtents?.(), l = h ? Math.hypot(h.x, h.y, h.z) : k.radius?.() || .5; r = Math.max(r, Math.hypot(t.x - e.p.x, t.y - e.p.y, t.z - e.p.z) + l); } e.girthN = e.body.numColliders(); return e.girth = Math.min(r, 5); }
const bolted = new Set(); on('spawn', e => { if (G.host && e.def.fixed && e.def.bolts) bolted.add(e); }); on('remove', e => bolted.delete(e));
function knock(e, sp, R) {                                              // machines, benches and phones stand on bolts, and bolts have a strength, too
  const B = e.body, m = B.mass(); for (const o of bolted) { if (!o.def.fixed) { bolted.delete(o); continue; } if (Math.abs(o.p.x - e.p.x) > R + 6 || Math.abs(o.p.z - e.p.z) > R + 6) continue; const S = o.def.bolts(o); if (m * sp / STEP < S) continue; let best = null, bv = 0;
    for (let j = 0; j < o.body.numColliders(); j++) for (let k = 0; k < B.numColliders(); k++) { const C = B.collider(k), D = o.body.collider(j); if (C.isSensor() || !C.isEnabled()) continue; const h = C.contactCollider(D, sp * STEP * 1.3 + .02); if (!h) continue; point(B, h.point1, lv); const vn = lv.x * h.normal1.x + lv.y * h.normal1.y + lv.z * h.normal1.z; if (vn > bv && h.distance < vn * STEP * 1.25 + .02) { bv = vn; best = { p: V(h.point1.x, h.point1.y, h.point1.z), n: V(h.normal1.x, h.normal1.y, h.normal1.z), C, D }; } }
    if (!best) continue; const me = heavy(B, best.p, best.n); if (me * bv / STEP < S) continue; const J = Math.min(S * STEP, me * bv); emit('impact', e, S, o, { col: best.C, otherCol: best.D, dir: [-best.n.x, -best.n.y, -best.n.z], at: best.p }); if (e.gone || !e.body) return; B.applyImpulseAtPoint({ x: -best.n.x * J, y: -best.n.y * J, z: -best.n.z * J }, xyz(best.p), true);
    loosen(o, o.def.heft(o)); const K = Math.min(J, o.def.mass * bv * .8); o.body.applyImpulseAtPoint({ x: best.n.x * K, y: best.n.y * K, z: best.n.z * K }, xyz(best.p), true); emit('loosened', o, S, e, best.p); stir(best.p, 4); }
}
on('impact', (e, F, other) => { if (G.host && other?.def.fixed && other.def.bolts && F > other.def.bolts(other) && !e.gone) { loosen(other, other.def.heft(other)); emit('loosened', other, F, e, other.p); } });
function sweep() {
  if (!sites.size && !bolted.size) return; nearList.length = 0; for (const e of G.ents.values()) { const B = e.body; if (!B || e.mount || e.def.fixed || !B.isEnabled() || B.isSleeping() || e.kind === 'furn' && G.time - e.born < 5) continue; const l = B.linvel(), sp = Math.hypot(l.x, l.y, l.z); if (sp < .4 || sp * B.mass() < 11 || e.kind === 'rubble' && e.state.kg < 12) continue; nearList.push(e, sp); }
  for (let z = 0; z < nearList.length; z += 2) { const e = nearList[z], sp = nearList[z + 1], B = e.body; if (!B || e.gone) continue; const m = B.mass(), R = reach(e) + sp * STEP * 1.5; if (bolted.size) { knock(e, sp, R); if (e.gone || !e.body) continue; } for (const s of sites.values()) {
    const t = s.body.translation(); a.set(e.p.x - t.x, e.p.y - t.y, e.p.z - t.z); if (Math.abs(a.z) > 200) continue; const r = s.body.rotation(); a.applyQuaternion(q.set(-r.x, -r.y, -r.z, r.w)); if (Math.abs(a.x - s.mid.x) > s.hx + R || Math.abs(a.z - s.mid.z) > s.hz + R || a.y > s.top + R) continue; const px = a.x, py = a.y, pz = a.z;
    for (let i = 0; i < s.frags.length; i++) { const f = s.frags[i]; if (!f || f.F === Infinity || !f.col) continue; const far = R + Math.max(f.w, f.h, f.d) * .87; if (Math.abs(f.p.x - px) > far || Math.abs(f.p.z - pz) > far || Math.abs(f.p.y - py) > far) continue; b.set(px, py, pz).sub(f.p).applyQuaternion(q.copy(f.q).invert()); if (Math.abs(b.x) > f.w / 2 + R || Math.abs(b.y) > f.h / 2 + R || Math.abs(b.z) > f.d / 2 + R) continue; if (m * sp / STEP < f.F) continue;
      let best = null, bv = 0; for (let k = 0; k < B.numColliders(); k++) { const C = B.collider(k); if (C.isSensor() || !C.isEnabled()) continue; const h = C.contactCollider(f.col, sp * STEP * 1.3 + .02); if (!h) continue; point(B, h.point1, lv); const vn = lv.x * h.normal1.x + lv.y * h.normal1.y + lv.z * h.normal1.z; if (vn > bv && h.distance < vn * STEP * 1.25 + .02) { bv = vn; best = { p: V(h.point1.x, h.point1.y, h.point1.z), n: V(h.normal1.x, h.normal1.y, h.normal1.z), C }; } } if (!best) continue;
      const me = heavy(B, best.p, best.n), F = me * bv / STEP; if (F < f.F) continue; const J = Math.min(f.F * STEP, me * bv), col = f.col; emit('impact', e, f.F, null, { col: best.C, otherCol: col, dir: [-best.n.x, -best.n.y, -best.n.z], at: best.p }); if (e.gone || !e.body) break;
      B.applyImpulseAtPoint({ x: -best.n.x * J, y: -best.n.y * J, z: -best.n.z * J }, xyz(best.p), true); give(s, i, { at: best.p, dir: best.n, J, v: bv * .95 }, e, f.F); } if (e.gone) break; } }
}
const point = (B, p, o) => { const l = B.linvel(), g = B.angvel(), t = B.worldCom(), x = p.x - t.x, y = p.y - t.y, z = p.z - t.z; return o.set(l.x + g.y * z - g.z * y, l.y + g.z * x - g.x * z, l.z + g.x * y - g.y * x); };
const heavy = (B, p, d) => { const t = B.worldCom(), I = B.principalInertia(), i = 3 / Math.max(.01, I.x + I.y + I.z); a.set(p.x - t.x, p.y - t.y, p.z - t.z).cross(d); return 1 / (1 / B.mass() + a.lengthSq() * i); };
on('impact', (e, F, other, x) => { if (other || x.at || !G.host || e.kind === 'furn' && G.time - e.born < 5) return; const r = byCol.get(x.otherCol?.handle); if (!r) return; const [s, i] = r, f = s.frags[i]; if (!f?.col || F < f.F || e.kind === 'rubble' && f.k !== 'glass') return; n.set(...x.dir); a.copy(f.p); world(s, a, c).sub(e.p); if (n.dot(c) < 0) n.negate(); give(s, i, { at: e.p.clone(), dir: n.clone(), J: F * STEP * .5, v: 4 }, e, F); });

/* ---------- something heavy that only stood there ---------- */
// A machine, a phone, a pump: bolted to the ground until the bolts go. From then on it is as loose as anything.
export function loosen(e, kg = 90) {
  if (!e.def.fixed) return e; const R = G.R; e.def = Object.create(e.def, { fixed: { value: false }, mass: { value: kg, enumerable: true }, loose: { value: true } }); if (!e.state.loose) { e.state.loose = 1; touch(e); } const B = e.body; if (!B) return e; if (!G.host) { B.setBodyType(R.RigidBodyType.KinematicPositionBased, true); return e; } B.setBodyType(R.RigidBodyType.Dynamic, true); B.setLinearDamping(.05); B.setAngularDamping(.4); B.setAdditionalMass(0, true); let v = 0; const sz = []; for (let i = 0; i < B.numColliders(); i++) { const h = B.collider(i).halfExtents?.(), k = h ? h.x * h.y * h.z : .1; sz.push(k); v += k; }
  for (let i = 0; i < B.numColliders(); i++) { const k = B.collider(i); k.setMass(kg * sz[i] / v); k.setActiveEvents(R.ActiveEvents.CONTACT_FORCE_EVENTS); k.setContactForceEventThreshold(kg * 40); k.setCollisionGroups(layers(LAYER.GROUND | LAYER.FURN, 0xffff)); } B.recomputeMassPropertiesFromColliders(); return e;
}
export const FURN = { shelf: 34, table: 19, chair: 5, stool: 6, bed: 38, sofa: 44, fridge: 58, crate: 26, carton: 4, barrel: 17, tyre: 8 }, TOUGH = { shelf: 1.6e4, table: 9e3, chair: 3.2e3, stool: 5e3, bed: 2e4, sofa: 2.2e4, fridge: Infinity, crate: 9e3, carton: 1500, barrel: Infinity, tyre: Infinity };
const recipe = e => e.made ||= (() => { const p = e.state.in && G.places?.roomAt?.(e.p); return A.furniture({ f: 'chair', a: [0, 0, 0, {}], ...e.state }, p?.real?.inside, p?.real && inRoom(e, p)); })(), inRoom = (e, p) => new T.Matrix4().compose(e.p, e.q, one).premultiply(new T.Matrix4().compose(p.root.position, p.root.quaternion, one).invert()), eu = new T.Euler();
const furn = define('furn', { mass: 20, layer: LAYER.GROUND | LAYER.FURN, hits: 0xffff, tags: ['junk'], drag: .05, spin: .5, feel: 900, hold: 1.2, state: { f: 'chair', a: [0, 0, 0, {}], in: 0, n: 0 },
  model(e) { const r = recipe(e); if (r.real) return r.group; const p = e.state.in && G.places?.roomAt?.(e.p); if (p?.real) { m4.copy(inRoom(e, p)); const inv = m4.clone().invert(); r.group.traverse(o => { if (o.isMesh && o.material === p.real.inside) { o.geometry.applyMatrix4(m4); o.matrixAutoUpdate = false; o.matrix.copy(inv); } }); } return r.group; },          // drawn where it first stood, so the light of the room stays right
  shape(e) { const S = recipe(e).solids; let v = 0; const kg = weight(e.state); for (const s of S) v += s.w * s.h * s.d; const g = .008; return S.map(s => ({ w: Math.max(.02, s.w - g * 2), h: Math.max(.02, s.h - g), d: Math.max(.02, s.d - g * 2), at: [s.p[0], s.p[1] + g / 2, s.p[2]], rot: eu.setFromQuaternion(q.set(...s.q)).toArray().slice(0, 3), mass: kg * s.w * s.h * s.d / v, friction: .62 })); },
  spawned(e) { const S = placesOn(e.state); e.def = Object.create(furn, { ...(S && { seats: { value: () => S, enumerable: true } }), mass: { value: weight(e.state), enumerable: true }, snd: { value: ['fridge', 'barrel'].includes(e.state.f) || e.made?.real?.snd ? 'metal' : 'wood' }, tags: { value: ['junk', ...e.state.f === 'tyre' || e.state.f === 'barrel' ? ['round'] : [], ...['shelf', 'bed', 'sofa', 'fridge'].includes(e.state.f) || weight(e.state) > 30 ? ['nograb'] : []] } }); }, removed(e) { if (e.made?.forget) e.made.forget(); else e.made?.group.traverse(o => o.geometry?.dispose()); e.made = null; } });
// F sits down on it: the eyes over the seat, the legs in front
const SITS = { chair: () => [.48, 0, [0]], stool: () => [.7, 0, [0], 1], sofa: s => [.53, .08, (s.a?.[3]?.w || 1.8) > 1.4 ? [-.4, .4] : [0]] }, seatsMade = {};
const placesOn = s => { const l = s.f === 'real' ? REAL[s.a[0]]?.sit : SITS[s.f]?.(s); if (!l) return null; return seatsMade[JSON.stringify(l)] ||= l[2].map(x => ({ at: [x, l[0] + PERCH, l[1]], out: [x, .9, .75], rest: l[0], ...(l[3] && { round: 1 }) })); };
const weight = s => s.f === 'real' ? REAL[s.a[0]]?.kg || 15 : s.f === 'crate' ? clamp((s.a?.[3] || .6) ** 3 * 125, 4, 60) : s.f === 'shelf' ? 21 * (s.a?.[3]?.w || 1.6) : FURN[s.f] || 15;
// How fast it was before it touched something. Setting a rack down gives as many newtons as a kick, so newtons alone broke every shelf that was carried
const quick = new Set(), fast = e => { const l = e.body?.linvel(); return Math.max(e.quick || 0, l ? Math.hypot(l.x, l.y, l.z) : 0); };
on('spawn', e => { if (G.host && e.kind === 'furn') quick.add(e); }); on('remove', e => quick.delete(e)); on('drop', (p, e) => { if (e?.kind === 'furn') e.letGo = G.time; });
const speeds = () => { for (const e of quick) { const B = e.body; if (!B || !B.isEnabled() || B.isSleeping()) { if (e.quick) e.quick = 0; continue; } const l = B.linvel(); e.quick = Math.max(Math.hypot(l.x, l.y, l.z), (e.quick || 0) * .82); } };
on('impact', (e, F, other, x) => {                                      // furniture that is hit hard enough comes apart into its boards
  if (e.kind !== 'furn' || !G.host || e.gone || G.time - e.born < .3 || G.time - e.born < 5 && (!other || G.time - other.born < 5)) return; const lim = e.state.f === 'real' ? REAL[e.state.a[0]].tough || clamp(weight(e.state) * 600, 3e3, 2.6e4) : TOUGH[e.state.f]; if (F < lim || Math.max(e.holder || G.time - (e.letGo ?? -9) < .4 ? 0 : fast(e), other && !other.def.fixed ? fast(other) : 0) < 3.4) return; const S = e.made?.solids || [], l = e.body.linvel(), kg = weight(e.state), v = S.reduce((t, s) => t + s.w * s.h * s.d, 0), o = e.p.clone(), r = e.q.clone(); snd('crate_break', o, 1, clamp(1.4 - kg / 60, .7, 1.3)); emit('noise', o, .5, null); emit('broke', e, o, []); const parts = S.length === 1 ? split(S[0]) : [...S].sort((x, y) => y.w * y.h * y.d - x.w * x.h * x.d).slice(0, 7);
  for (const s of parts) { a.set(...s.p).applyQuaternion(r).add(o); q.set(...s.q).premultiply(r); spawn('rubble', { pos: a.toArray(), rot: q.toArray(), vel: [l.x + (Math.random() - .5), l.y + .4, l.z + (Math.random() - .5)], state: { s: 'furn', w: s.w, h: s.h, d: s.d, c: typeof s.c === 'string' ? s.c : s.c?.isColor ? '#' + s.c.getHexString() : '#8d6440', kg: +clamp(kg * s.w * s.h * s.d / v, .3, 40).toFixed(2), k: 'wood' } }); } remove(e);
});
const split = s => [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([x, z]) => ({ w: x ? .03 : s.w * .92, h: s.h * .95, d: z ? .03 : s.d * .92, p: [s.p[0] + x * s.w * .45, s.p[1], s.p[2] + z * s.d * .45], q: s.q, c: s.c }));

/* ---------- every step ---------- */
let beat = 0;
system({ name: 'giveway', order: 88,
  fixed() { if (!G.host) return; if (fall.length) drop(); if (soft.size) clear(); speeds(); sweep(); if (++beat % 30) return; for (const e of rubble) { const d = range(e.p); if (d > 120 * 120 || G.time - e.born > (e.state.k === 'glass' ? 25 : 240) && d > 900) { settle(e); remove(e); } else if (e.bend && !e.bend.free && (e.body.isSleeping() || G.time - e.born > 12)) settle(e); } },
  frame() { if (G.host || ++beat % 20) return; for (const e of G.ents.values()) { if (e.kind === 'stump') { const s = sites.get(e.state.s); if (s && s.seen !== e.state.b) { s.seen = e.state.b; apply(s, e.state.b); } } if (e.state.loose && e.def.fixed) loosen(e); } } });
function settle(e) { const B = e.bend; if (!B || !e.hang && !B.free) return; const { s, i, yaw } = B, f = s.frags[i]; if (!sites.has(s.id)) return; const r = s.body.rotation(); b.copy(UP).applyQuaternion(e.q).applyQuaternion(q.set(-r.x, -r.y, -r.z, r.w)); s.gone.set(i, [Math.atan2(b.x, b.z), Math.acos(clamp(b.y, -1, 1))]); write(s); }
G.giveway = { site, close, give, take, loosen, sites, rubble, STRENGTH, kindOf, FURN };
