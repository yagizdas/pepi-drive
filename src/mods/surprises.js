// Rare things that happen on the road. Something every few kilometres, never the same twice in a row, never near a depot or the machine. What has happened is kept in G.save.surprise.
import * as T from 'three';
import { G, STEP, LAYER, define, spawn, remove, system, on, emit, get, is, touch } from '../core.js';
import { TAU, PI, clamp, lerp, kit } from '../lib.js';
import { dress } from '../look.js'; import { parachute, collapse } from '../art/parachute.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), rand = Math.random, live = [], snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k), AT = V();
const lead = () => { let best = null, bz = -1e9; for (const p of G.players.values()) if (!p.dead) { const z = p.pos.z + G.origin.z; if (z > bz) { bz = z; best = p; } } return best && { p: best, z: bz, car: best.seat && get(best.seat.to)?.def.parts ? get(best.seat.to) : null }; };
const road = (z, off = 0, up = 0) => { const x = G.roadX(z) + off; return V(x - G.origin.x, G.height(x, z) + up, z - G.origin.z); };

/* ---------- a crate on a parachute ---------- */
const wood = dress(new T.MeshStandardMaterial({ vertexColors: true, roughness: .9 }), 'board');
define('airdrop', { mass: 60, tags: ['nograb'], nosave: true, drag: 1.1, spin: 3, shape: [{ t: 'box', w: 1.0, h: .8, d: .8 }], state: { open: 1 }, model: e => {
  const g = new T.Group(), k = kit(); k.box(1, .8, .8, '#6d6a45'); for (const s of [-1, 1]) { k.box(.07, .84, .84, '#4a452f', s * .36, 0, 0); k.box(1.04, .07, .84, '#4a452f', 0, s * .34, 0); } k.box(.5, .3, .01, '#d8c9a0', 0, 0, .405); for (const y of [-.08, 0, .08]) k.box(.42, .035, .012, '#a8361f', 0, y, .408); const m = k.mesh(wood); g.add(m);
  const c = parachute(); g.add(c); g.userData.chute = c; return g; },
  actions: (e, p, held) => e.state.open ? [{ id: 'open', key: 'KeyE', icon: 'open', hold: 1.2, text: 'Break it open' }] : [], act(e, id, p) { if (id !== 'open' || !e.state.open || e.p.y - G.height(e.p.x + G.origin.x, e.p.z + G.origin.z) > 1.6) return; e.state.open = 0; snd('crate_break', e.p); const at = e.p.clone(); remove(e); G.breaks?.mist(at, '#c9ab7c', 14, 2.4, .1); ['weapon', 'weapon', 'rare', 'fuel', 'workshop', 'kitchen'].forEach((t, i) => { AT.set(at.x + Math.cos(i) * .45, at.y + .1 + i * .05, at.z + Math.sin(i) * .45); G.loot?.(t, AT.clone(), rand, { exact: 1 }); }); const km = Math.max(0, at.z + G.origin.z) / 1000; if (G.items) spawn(G.items.boxed(rand, km + 5), { pos: [at.x, at.y + .5, at.z], state: { n: 12 } }); } });

/* ---------- what can happen. from: earliest km (spread out like the creatures in mobs.js, so new things keep coming), w: how often ---------- */
const KIND = {
  gorilla: { from: 18, w: 1.1, foe: 1, run(L) { const z = L.z + 235, s = rand() < .5 ? -1 : 1; G.ape.place(road(z, s * (15 + rand() * 5))); return true; } },
  rival: { from: 11, w: 1.6, foe: 1, ok: L => L.car && Math.abs(L.car.rt?.v || 0) > 6, run(L) { const e = G.rivals.come({ near: L.p }); if (e && L.z > 30000 && rand() < .45) G.rivals.come({ near: L.p, back: 215 }); return !!e; } },
  horde: { from: 8, w: 1, foe: 1, run(L) {                                       // a whole crowd on its way across the road
    const s = rand() < .5 ? -1 : 1, n = Math.min(G.mobs.some(Math.round(clamp(9 + L.z / 4000, 9, 22))), Math.max(2, G.mobs.room())), z = L.z + 185; for (let i = 0; i < n; i++) { const at = road(z + (rand() - .5) * 16, s * (15 + rand() * 13)), e = G.mobs.spawn(z < LEGS || rand() < .86 ? 'dawdler' : 'skitter', at, { armour: null }); if (e?.sag) live.push({ t: 26, e, to: road(e.p.z + G.origin.z, -s * (28 + rand() * 12)), step: herd }); } snd('zombie_groan', road(z, s * 12), 1, .8); return true; } },
  drop: { from: 3, w: 1, run(L) { const z = L.z + 170, at = road(z, (rand() < .5 ? -1 : 1) * (6 + rand() * 7), 46), e = spawn('airdrop', { pos: at.toArray() }); e.body.setGravityScale(.16, true); live.push({ t: 200, e, step: sink }); snd('rotor', at, .6); if (G.mobs?.auto) for (let i = 0; i < G.mobs.some(2 + L.z / 12000); i++) live.push({ t: 14 + i, e, step: smell }); return true; } },
  wheels: { from: 6, w: .8, ok: L => L.car, run(L) {                 // somebody's load of tyres comes down the side
    const s = rand() < .5 ? -1 : 1, sp = clamp(L.car?.rt?.v || 12, 8, 30), T1 = 3.4, z = L.z + sp * T1 + 14, KD = G.partKinds.wheel.filter(k => G.defs[k].round); for (let i = 0; i < 13; i++) { const at = road(z + (rand() - .5) * 26, s * (36 + rand() * 13), .7 + rand()), k = KD[Math.floor(rand() * KD.length)], v = 11 + rand() * 4, e = spawn(k, { pos: at.toArray(), rot: [0, Math.SQRT1_2, 0, Math.SQRT1_2], vel: [-s * v, 1, (rand() - .5) * 2], state: { hp: .3 + rand() * .4 } }); const r = G.defs[k].round.r; e.body.setAngvel({ x: 0, y: 0, z: s * v / r }, true); e.nosave = true; live.push({ t: 45, e, step: cull }); } snd('rubber', road(z, s * 30), 1, .6); return true; } },
};
const cull = o => { if (o.t < 0) { const p = lead()?.p; if (!o.e.gone && !o.e.mount && !o.e.holder && p && o.e.p.distanceTo(p.pos) > 60) remove(o.e); else if (!o.e.gone) o.e.nosave = false; return true; } };
const herd = o => { const m = o.e.sag; if (o.t < 0 || o.e.gone || !m) return true; if (m.mode === 'idle' || m.mode === 'stroll') { m.home.copy(o.to); m.mode = m.e.state.mode = 'stroll'; m.gx = o.to.x; m.gz = o.to.z; m.want = m.k.walk * 1.5; m.rove = 3; } };
const sink = o => { const e = o.e; if (e.gone || o.t < 0) return true; if (o.down) return; const h = e.p.y - G.height(e.p.x + G.origin.x, e.p.z + G.origin.z); if (h > .9) { const l = e.body.linvel(), w = G.weather.wind; e.body.setLinvel({ x: clamp((w?.x || 0) * .06, -.6, .6), y: Math.max(l.y - .5, -4.4), z: clamp((w?.z || 0) * .06, -.6, .6) }, true); const p = lead(); if (p && p.z > e.p.z + G.origin.z - 25 && h > 12) e.body.setLinvel({ x: 0, y: -9, z: 0 }, true); } else { o.down = 1; e.state.down = 1; e.body.setGravityScale(1, true); touch(e); snd('crate_break', e.p, .8, .7); emit('noise', e.p.clone(), .8, null); G.breaks?.mist(e.p, '#c9ab7c', 16, 2.6, .12); } };
const smell = o => { if (o.e.gone) return true; if (o.t < 0) { const an = rand() * TAU, l = 22 + rand() * 14, m = G.mobs.spawn(o.e.p.z + G.origin.z < LEGS || rand() < .7 ? 'dawdler' : 'skitter', V(o.e.p.x + Math.sin(an) * l, -1e9, o.e.p.z + Math.cos(an) * l), { armour: null }); if (m?.sag) { m.sag.hear = o.e.p.clone(); m.sag.hearT = 25; } return true; } };
on('rebase', (dx, dz, k) => { for (const o of live) if (o.to && !k?.has(o.e)) { o.to.x -= dx; o.to.z -= dz; } });

const FIRST = 5000, GAP = [8000, 13000], LEGS = 14000; let wait = 0;
const calm = z => { if (G.edge?.past && G.edge.past(z + 420) > 0) return false; for (const e of G.ents.values()) if (/depot|station|kiosk|gate|scale/.test(e.kind) && Math.abs(e.p.z + G.origin.z - z - 180) < 170) return false; return true; };
function start(kind, L = lead()) { const K = KIND[kind]; if (!K || !L || K.ok && !K.ok(L)) return false; let ok = false; try { ok = K.run(L); } catch (e) { console.error('surprise', kind, e); } return ok; }
system({ name: 'surprises', order: 46, fixed() {
  if (!G.host) return; for (let i = live.length - 1; i >= 0; i--) { const o = live[i]; o.t -= STEP; if (o.step(o)) live.splice(i, 1); } if (++wait % 60 || G.surprises.off || !G.save) return;
  const L = lead(), s = G.save.surprise ||= { next: Math.max(FIRST, (L?.z || 0) + 900), last: '' }; if (!L || L.z < s.next || L.z > 98000 && L.z < 103000 || !calm(L.z)) return; const km = L.z / 1000, pool = Object.entries(KIND).filter(([k, K]) => km >= K.from && k !== s.last && !(K.foe && G.dev?.peace) && (!K.ok || K.ok(L))); if (!pool.length) return;
  let n = rand() * pool.reduce((a, [, K]) => a + K.w, 0), pick = pool[0][0]; for (const [k, K] of pool) if ((n -= K.w) <= 0) { pick = k; break; } if (!start(pick, L)) return void (s.next = L.z + 300); s.last = pick; s.next = L.z + lerp(GAP[0], GAP[1], rand());
}, frame(dt) { for (const e of G.ents.values()) if (e.kind === 'airdrop') { const c = e.mesh.userData.chute; if (e.state.down) collapse(c, e.mesh, dt, (x, z) => G.height(x + G.origin.x, z + G.origin.z), G.weather.wind, G.origin, !e.hung); else { e.hung = 1; c.rotation.z = Math.sin(G.time * 1.1 + e.id) * .06; } } } });
G.surprises = { start, kinds: Object.keys(KIND), live, off: false };
