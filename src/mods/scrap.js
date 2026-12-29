// Scrap is what the depots pay for. A grinder by the road (YARDS in art/services.js) makes it out of anything that is thrown or driven into it, whole cars as well; the casino takes parts for less than half, at once.
import * as T from 'three';
import { G, LAYER, define, spawn, remove, unmount, emit, touch, is } from '../core.js';
import { drop } from '../player.js';
import * as A from '../art/scrap.js';
import { clamp, damp } from '../lib.js';

const v = new T.Vector3(), w = new T.Vector3(), q = new T.Quaternion(), fixed = { fixed: true, nosave: true, layer: LAYER.GROUND, tags: ['nograb'] }, wall = (W, h, d, x = 0, y = h / 2, z = 0, o) => ({ t: 'box', w: W, h, d, at: [x, y, z], ...o });
const at = (e, x, y, z) => new T.Vector3(x, y, z).applyQuaternion(e.q).add(e.p), inside = (e, p, o = v) => o.copy(p).sub(e.p).applyQuaternion(q.copy(e.q).invert()), snd = (n, p, vol = .6, k = 1) => G.sfx.play(n, p, vol, k), rnd = (a, b) => a + Math.random() * (b - a);

/* ---------- worth. A part by its weight, cargo a little, the rest what it always was: 1 to 5. 0: the machine throws it back ---------- */
export const isScrap = e => e?.kind === 'scrap' || e?.kind === 'scrapplate';
export const scrapOf = e => { const d = e?.def; if (!d || d.fixed) return 0; if (d.value) return 1; if (e.kind === 'scrap') return e.state.v || 1; if (e.kind === 'scrapplate') return 2; if (d.engine) return clamp(Math.round(9 + d.mass * .05), 9, 18); if (d.parts) return Math.round(8 + (e.body?.mass() || 800) * .012); if (d.goods) return clamp(Math.round(3 + d.mass * .03), 3, 8); if (is(e, 'part') && e.kind !== 'keepsake') return clamp(Math.round(3 + d.mass * .1), 3, 14); return G.cargo.resale(e); };
export const CASINO = .4, cheap = e => { if (e?.def.value) return e.def.value(e); const n = isScrap(e) ? 0 : scrapOf(e); return e?.def.parts || e?.def.goods || !n ? 0 : Math.max(1, Math.round(n * CASINO)); };
define('scrap', { model: e => A.cube(e.state.v || 1, e.id), shape: e => { const s = A.side(e.state.v || 1); return [{ t: 'box', w: s, h: s, d: s, friction: .8 }]; }, mass: 7, tags: ['junk'], snd: 'metal', state: { v: 1 }, pose: [.12, 0, 0] });

/* ---------- the grinder ---------- */
export const RUN = 25, MOST = 25;                                      // seconds a pull of the lever lasts, and the most that is pressed into one cube
const riders = c => { for (const p of G.players.values()) if (p.seat?.to === c.id) return true; for (const k of G.ents.values()) if (k.mount?.to === c.id && is(k, 'body')) return true; return false; };
function sparks(p, n = 6) { G.cargo.puff(p, n, { c: ['#ffd27a', '#fff1c4', '#c9763a'], size: .03, up: 1.8, speed: 2, g: 6, life: .6, grow: 0 }); }
function chew(e, g, n) { e.state.pot = (e.state.pot || 0) + n; touch(e); const p = g.p.clone(); sparks(p, 8); G.cargo.puff(p, 4, { c: ['#6b6058', '#4a4440'], size: .09, up: .8, speed: .8, g: 1, life: 1, grow: .6 }); snd(['metal_tear', 'crash_small', 'tin_break', 'metal_groan'][Math.floor(Math.random() * 4)], p, .8, rnd(.7, 1)); emit('noise', p, .5, e); }
// a car comes apart from the outside in: one part after the other, the bare body last
function bite(e, c) {
  if (riders(c)) { if (!(e.warn > G.time)) { e.warn = G.time + 2; snd('robot_alarm', e.p, .7, .9); } return; }
  let best = null, bh = -1e9; for (const k of G.ents.values()) { if (k.mount?.to !== c.id) continue; const h = k.def.engine ? -5 : k.mesh.position.y; if (h > bh) { bh = h; best = k; } }
  if (best) { const n = scrapOf(best); if (!n) { unmount(best, [rnd(-2, 2), 5, 4]); return; } best.mesh.getWorldPosition(w); chew(e, { p: w }, n); remove(best); c.rt.undressed = true; touch(c); return; } chew(e, c, scrapOf(c)); snd('metal_groan', c.p, 1, .7); remove(c);
}
define('crusher', { ...fixed, model: () => A.crusher(), deep: 1, state: { on: 0, pot: 0 },
  shape: (() => { const { w: W, d: D, edge, lever: [x, , z] } = A.TROUGH; return [...[-1, 1].flatMap(s => [wall(.2, 2.6, D * 2 + .3, s * (W + .1), 1.3), { t: 'box', w: 1.42, h: .08, d: D * 2, at: [s * (W - .62), .93, 0], rot: [0, 0, s * .42], friction: .2 }]), wall(1, .5, D * 2, 0, .35), wall(W * 2 + .3, edge - .06, .14, 0, (edge - .06) / 2, D + .02), wall(W * 2 + .3, 2.8, .14, 0, 1.4, -D - .02), wall(2.7, 1.4, .8, 0, .7, -D - .5), { t: 'box', w: .95, h: .06, d: 1.1, at: [W + .72, .62, -.9], rot: [0, 0, -.5], friction: .15 }, wall(.44, 1.6, .3, x, .8, z)]; })(),
  actions: (e, p, h, L) => L?.zone === 'lever' ? [{ id: 'lever', icon: 'turn', text: e.state.on > G.time ? 'Stop the grinder' : 'Start the grinder' }] : [],
  act(e, id) { if (id !== 'lever') return; const s = e.state; s.on = s.on > G.time ? 0 : Math.round((G.time + RUN) * 10) / 10; touch(e); snd('lever', at(e, ...A.TROUGH.lever), .9); },
  step(e, dt) {
    const s = e.state, T0 = A.TROUGH; if (s.pot > 0 && G.time > (e.next || 0) && (s.pot >= MOST || G.time > (e.fed || 0) + 1.3)) { const n = Math.min(MOST, s.pot); s.pot -= n; touch(e); e.next = G.time + .9; const g = spawn('scrap', { pos: at(e, ...T0.out).toArray(), rot: e.q.toArray(), state: { v: n } }); w.set(1.6, .2, rnd(-.2, .2)).applyQuaternion(e.q); g.body?.setLinvel({ x: w.x, y: w.y, z: w.z }, true); snd('crash_small', g.p, .6, .8); }
    if (!(s.on > G.time)) return; e.t = (e.t || 0) - dt; const now = e.t <= 0; if (now) e.t = .16;
    for (const g of now ? [...G.ents.values()] : e.cars || []) {
      if (g === e || g.gone || !g.body || g.mount || g.holder || g.def.fixed || g.p.distanceToSquared(e.p) > 42) continue; inside(e, g.p); const car = !!g.def.parts; if (car) { if (now) (e.cars ||= new Set()).add(g); if (Math.abs(v.x) > 1.6 || v.z < -T0.d || v.z > T0.d + 1.5 || v.y > 2.9) continue; const m = g.body.mass(), l = g.body.linvel(), out = v.z > T0.d - 1.9;      // the teeth have hold of its nose: in it comes
        w.set(-v.x * 1.5, 0, out ? -1.6 : -v.z * .8).applyQuaternion(e.q); g.body.applyImpulse({ x: (w.x - l.x) * m * dt * 5, y: out && v.y < 1.9 ? m * 9 * dt : 0, z: (w.z - l.z) * m * dt * 5 }, true); if (out) continue; g.body.applyTorqueImpulse({ x: rnd(-1, 1) * m * .07, y: 0, z: rnd(-1, 1) * m * .07 }, true); if (!now || (g.bitten || 0) > G.time) continue; g.bitten = G.time + .32; e.fed = G.time; bite(e, g); continue; }
      if (!now || Math.abs(v.x) > T0.w || Math.abs(v.z) > T0.d || v.y > 1.5 || v.y < .2) continue; if (is(g, 'mob')) { emit('hit', g, 1e4, w.set(0, 1, 0).clone(), null, null); continue; } const n = scrapOf(g); if (!n || g.kind === 'scrap') { w.set(rnd(-.6, .6), 6.5, 4.6).applyQuaternion(e.q); g.body.setLinvel({ x: w.x, y: w.y, z: w.z }, true); continue; } e.fed = G.time; chew(e, g, n); remove(g);
    }
    if (e.cars) for (const c of e.cars) if (c.gone || c.p.distanceToSquared(e.p) > 50) e.cars.delete(c);
    if (now) for (const p of G.players.values()) { if (p.dead || p.seat || (p.ground || 0) > G.time) continue; inside(e, p.pos); if (Math.abs(v.x) < T0.w && Math.abs(v.z) < T0.d && v.y < 1.9) { p.ground = G.time + .45; emit('hurt', p, 16, 'crash'); sparks(p.pos, 3); } }
  },
  view(e, dt) { const u = e.mesh.userData, s = e.state, on = s.on > G.time; e.sp = damp(e.sp || 0, on ? 1 : 0, 1.6, dt); u.A.rotation.z -= dt * 3.2 * e.sp; u.B.rotation.z += dt * 3.2 * e.sp; u.fly.rotation.z += dt * 8 * e.sp; u.lever.rotation.x = damp(u.lever.rotation.x, on ? .7 : -.5, 9, dt); u.lamp.scale.setScalar(on ? 1 + Math.max(0, Math.sin(G.time * 7)) * .5 : .55); u.pot.set(s.pot || 0); hum(e, 'grindLow', 'machine', e.sp > .05, .9 * e.sp, .5 + .35 * e.sp); },
  removed(e) { for (const k in e.loops || {}) e.loops[k].stop(); } });
function hum(e, key, name, yes, vol, pitch) { const h = e.loops ||= {}; if (yes && !h[key]) h[key] = G.sfx.loop(name, () => e.p); if (!h[key]) return; if (yes) h[key].set({ vol, pitch }); else { h[key].stop(); delete h[key]; } }

/* ---------- the hole in the casino: parts in, money out, two fifths of what the grinder makes of them. Photos (photos.js, def.value) at their full price ---------- */
define('parthole', { ...fixed, model: () => A.mouth(), shape: [wall(1.3, 2.15, .62)], state: { n: 0, paid: 0 },
  actions: (e, p, held) => { const n = cheap(held); return n ? [{ id: 'sell', icon: 'coin', text: `Throw it in, ${n}` }] : []; },
  act(e, id, p) { const g = id === 'sell' && G.ents.get(p?.held); if (g && cheap(g)) gulp(e, g); },
  step(e, dt) { if ((e.t = (e.t || 0) - dt) > 0) return; e.t = .05; for (const g of G.ents.values()) { if (!g.body || g.mount || g.holder || g.def.fixed || g.p.distanceToSquared(e.p) > 5) continue; inside(e, g.p); if (Math.hypot(v.x, v.y - 1.06) < .52 && v.z > .2 && v.z < .85 && cheap(g)) { gulp(e, g); return; } } },
  view(e, dt) { const u = e.mesh.userData, s = e.state; if (s.n !== e.sn) { if (e.sn !== undefined) e.open = 1; e.sn = s.n; } e.open = damp(e.open || 0, 0, 2.2, dt); u.teeth.forEach((t, i) => { t.position.y = clamp(e.open * 1.6) * .2 + Math.sin(G.time * 22 + i) * .012 * e.open; }); u.pay.set(s.paid); } });
function gulp(e, g) { const n = cheap(g), p = G.players.get(g.holder); if (p) drop(p); e.state.n++; e.state.paid = n; touch(e); emit('sold', g, n); remove(g); const o = at(e, 0, 1.06, .5); emit('money', n, at(e, 0, .5, .5)); snd('bite', o, .8, .6); snd('coins', o, .8); G.cargo.puff(o, 4 + n * 2, { c: ['#e3b64c', '#c4482f', '#efe3c4'], size: .025, up: 1.6, speed: 1, g: 5, life: .9, grow: 0 }); }

G.scrap = { of: scrapOf, is: isScrap, cheap, art: A };
