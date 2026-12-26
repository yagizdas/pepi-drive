// Machines that only stand in the casino, in the garage and by the road (art/services.js puts them there). Slot machine, shop walls, wash, serum and stretcher are in cargo.js.
import * as T from 'three';
import { G, LAYER, define, spawn, remove, emit, touch, on, get } from '../core.js';
import * as A from '../art/robots.js';
import { damp, clamp, PI, TAU } from '../lib.js';

const v = new T.Vector3(), q = new T.Quaternion(), fixed = { fixed: true, nosave: true, layer: LAYER.GROUND, tags: ['nograb'] }, box = (w, h, d, x = 0, y = h / 2, z = 0) => ({ t: 'box', w, h, d, at: [x, y, z] });
const snd = (n, e, vol = .6, k = 1) => G.sfx.play(n, e.p, vol, k), at = (e, x, y, z) => new T.Vector3(x, y, z).applyQuaternion(e.q).add(e.p);
const pay = (e, n) => { if ((G.bank || 0) < n) { snd('robot_no', e, .5, 1.3); return false; } emit('money', -n, e.p.clone()); return true; };

/* ---------- roulette. The first chip starts the clock, everybody can put money on it until the wheel turns ---------- */
export const TABLE = { chip: 10, wait: 6, spin: 5, most: 100, pays: { red: 2, black: 2, green: 14 } };
define('roulette', { ...fixed, model: () => A.roulette(), shape: [box(3.2, .85, 1.56), { t: 'cyl', r: .5, h: .12, at: [-.84, .9, 0] }] /* never higher than the felt: what you look at is behind it otherwise */, state: { red: 0, black: 0, green: 0, go: 0, r: 0, n: 0 },
  actions: (e, p, h, L) => { const s = e.state, k = L?.zone; return TABLE.pays[k] && !(s.go && G.time > s.go) && s[k] < TABLE.most ? [{ id: 'bet', icon: 'coin', arg: k, text: `${k[0].toUpperCase() + k.slice(1)}, ${TABLE.chip}` }] : []; },
  act(e, id, p, k) { const s = e.state; if (id !== 'bet' || !TABLE.pays[k] || s.go && G.time > s.go || s[k] >= TABLE.most || !pay(e, TABLE.chip)) return; s[k] += TABLE.chip; if (!s.go) s.go = Math.round((G.time + TABLE.wait) * 60) / 60; touch(e); snd('chips_lay', e, .8); },
  step(e) {
    const s = e.state; if (!s.go || G.time < s.go) return; if (e.run !== s.go) { e.run = s.go; s.r = Math.floor(Math.random() * A.POCKETS.length); s.n++; touch(e); } if (G.time < s.go + TABLE.spin) return;
    const c = A.POCKETS[s.r], won = s[c] * TABLE.pays[c]; s.red = s.black = s.green = s.go = 0; touch(e); if (won) { emit('money', won, at(e, .6, 1, .3)); snd('chips_win', e, 1); snd('chime', e, .6); G.cargo.puff(at(e, .6, 1.1, .2), Math.min(40, 8 + won / 5), { c: ['#e3b64c', '#c4482f', '#efe3c4'], size: .025, up: 2.4, speed: 1.2, g: 5, life: 1.4, grow: 0 }); } else snd('robot_no', e, .4, .8);
  },
  view(e, dt) {                                                        // the ball runs against the wheel, slows down and falls into the pocket that was drawn
    const u = e.mesh.userData, s = e.state, t = s.go ? G.time - s.go : -1, on = s.go && t >= 0; e.turn = (e.turn || 0) + dt * (on ? 1.6 : .25); u.wheel.rotation.y = e.turn; for (const k in u.chips) { const m = u.chips[k]; m.visible = s[k] > 0; m.scale.y = clamp(s[k] / 100, .1, 1); }
    if (on && e.sn === undefined) e.sn = s.n - 1; if (on && e.sn !== s.n && s.n) { e.sn = s.n; snd('ball_drop', e, .9); } if (s.n) { const pocket = s.r / A.POCKETS.length * TAU, k = on ? clamp(t / (TABLE.spin - .9)) : 1, lead = (1 - k) ** 2 * 26, a = pocket - e.turn + lead, R = .35 + .15 * (1 - k ** 5) + Math.abs(Math.sin(k * 40)) * .02 * (k > .75 && k < 1), y = .955 + .05 * (1 - k ** 5) + Math.abs(Math.sin(k * 47)) * .03 * (k > .7 && k < 1); u.ball.visible = true; u.ball.position.set(-.84 + Math.cos(a) * R, y, Math.sin(a) * R); }
    for (const k in u.pads) { const hot = !on && s.n && !s.go && A.POCKETS[s.r] === k; u.pads[k].position.y = .872 + (hot && G.time * 3 % 1 < .5 ? .004 : 0); }
  } });

/* ---------- the ambulance by the road: the van itself, and in it a stretcher that works once, for nothing ---------- */
define('rescuevan', { ...fixed, model: () => A.ambulance(), shape: () => A.vanShape(), state: { left: 1 },
  spawned(e) { if (G.host) e.later = true; }, removed(e) { const b = e.bed; if (b && !b.gone) remove(b); },
  step(e) { if (e.later) { e.later = false; const [x, z] = A.VAN.bed, b = e.bed = spawn('medbed', { pos: at(e, x, A.VAN.floor, z).toArray(), rot: e.q.toArray(), state: { left: Math.min(1, e.state.left) } }); b.nosave = true; b.mesh.userData.absZ = e.mesh.userData.absZ; } if (e.bed && !e.bed.gone && e.bed.state.left !== e.state.left) { e.state.left = e.bed.state.left; touch(e); } }, view() {} });

/* ---------- whole again: the car that stands in the bay ---------- */
export const FIX = 35; const cars = new Set(); on('spawn', e => { if (e.def.parts) cars.add(e); }); on('remove', e => cars.delete(e));
const inBay = e => { let best = null, bd = 25; for (const c of cars) { const d = v.copy(c.p).sub(at(e, 0, 0, 2.5)).lengthSq(); if (d < bd && !c.gone && c.rt) { bd = d; best = c; } } return best; };
const tied = c => { for (const o of G.ents.values()) if (o.hang?.to === c || o.state?.tie && (o.state.tie.a?.[0] === c.id || o.state.tie.b?.[0] === c.id)) return true; return false; };
define('fixer', { ...fixed, model: () => A.fixer(FIX), shape: [box(.66, 1.45, .4)], state: { n: 0 },
  actions: (e, p, h, L) => { if (L?.zone !== 'fix') return []; const c = inBay(e); return c ? [{ id: 'fix', icon: 'turn', hold: 1, text: tied(c) ? 'Untie the car first' : `Repair, ${FIX}` }] : []; },
  act(e, id) {
    const c = id === 'fix' && inBay(e); if (!c || tied(c)) { snd('robot_no', e, .5); return; } if (!pay(e, FIX)) return; const s = c.state, keep = {}; for (const k of ['bombed', 'tank', 'oil', 'cool']) if (s[k] !== undefined) keep[k] = structuredClone(s[k]);
    G.dev.rebuild(c, {}, keep); e.state.n++; touch(e); snd('wrench', e, .8); snd('good', e, .6); for (let i = 0; i < 4; i++) G.cargo.puff(at(e, (i - 1.5) * .8, .6, 2.2), 8, { c: ['#ffd27a', '#fff1c4', '#8a8a86'], size: .035, up: 1.6, speed: 1.6, g: 4, life: .8, grow: .2 });
  },
  view(e, dt) { const u = e.mesh.userData, c = inBay(e); u.lamp.scale.setScalar(c ? 1.1 + Math.max(0, Math.sin(G.time * 5)) * .5 : .5); } });
