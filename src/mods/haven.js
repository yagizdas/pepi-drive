// Depots are safe: guns on the roof shoot whatever walks up to them, and no Sag comes into the world near one. One depot in five has no power when you find it (never the first of a trip, never two in a row):
// dark, robots asleep, guns hanging down, somebody inside. Any battery with something left in it, put on the shelf of the cabinet in front, starts it again, for good.
//   state.dark of a depot: 1 no power. The shape of it all is in art/haven.js.
//   G.haven = { at(x, z): is this ground guarded (world metres), unlit(n): does depot n start without power, off(e): does this machine stand in a dark depot, furnish, wake }
import * as T from 'three';
import { G, STEP, LAYER, layers, define, system, on, emit, spawn, remove, get, is, act, mount, unmount, touch } from '../core.js';
import { drop, grab } from '../player.js';
import { clamp, damp, hash, PI } from '../lib.js';
import * as A from '../art/haven.js';
import { streak, muzzle } from './gunview.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), q = new T.Quaternion(), snd = (n, p, v = 1, k = 1) => G.sfx.play(n, p, v, k), rand = Math.random;
const REACH = 62, FREE = 78, RATE = .22, DMG = 13, FLAT = .05, ODDS = .25, yards = new Set(), guns = new Set(), boxes = new Set();
const depotOf = e => { for (const d of yards) if (d.state.n === e.state.n && !d.gone) return d; return null; }, W = (d, x, y, z, out = V()) => out.set(x, y, z).applyQuaternion(d.q).add(d.p);
on('spawn', e => { if (e.kind === 'depot') yards.add(e); else if (e.kind === 'sentry') { guns.add(e); e.kSeen = e.state.k; } else if (e.kind === 'starter') boxes.add(e); }); on('remove', e => { yards.delete(e); guns.delete(e); boxes.delete(e); });

/* ---------- which ones ---------- */
const raw = n => hash(n, 41, G.seed * 7 + 3) < ODDS, unlit = n => { if (!G.save?.unlit || n < 2) return 0; let was = 0; for (let i = 2; i <= n; i++) was = raw(i) && !was ? 1 : 0; return was; };
const KIOSK = new Set(['vend', 'pump', 'dose', 'sellbox', 'bot_lofty', 'bot_clause', 'bot_shuffle', 'nozzle']), of = e => e?.kind === 'nozzle' ? get(e.state.pump) : e, off = e => { const o = of(e); return !!o && (KIOSK.has(o.kind) || !!o.state.offer) && !!(o.state.offer ? [...yards].find(d => d.state.n === o.state.from) : depotOf(o))?.state.dark; };
const at = (x, z) => { for (const o of G.cargo?.list || []) { if (Math.abs(o.z - z) > 160 || o.x === undefined) continue; if (Math.hypot(o.x - x, o.zz - z) > FREE) continue; const d = [...yards].find(d => d.state.n === o.n); if (!(d ? d.state.dark : unlit(o.n))) return true; } return false; };

/* ---------- things ---------- */
define('sentry', { fixed: true, layer: LAYER.GROUND, tags: ['nograb'], state: { n: 0, under: 0, to: 0, k: 0 }, model: e => A.sentry(e.state.under), shape: e => [{ t: 'box', w: .9, h: 1.6, d: .9, at: [0, e.state.under ? -.8 : .8, 0] }] });
define('starter', { fixed: true, layer: LAYER.GROUND, tags: ['nograb'], state: { n: 0, open: 0 }, model: () => A.starter(), shape: [{ t: 'box', w: .85, h: 1.56, d: .48, at: [0, .78, 0] }],
  // its lid: userData.lid turns about its hinge, 0 shut, userData.wide open. E opens it; with the lid open a short E shuts it, a long one is for the battery
  view(e, dt) { const u = e.mesh.userData; if (u.lid) u.lid.rotation.y = damp(u.lid.rotation.y, e.state.open ? u.wide : 0, 7, dt); },
  actions(e, p, held) { const x = cell(e), tap = { id: 'lid', t: .25 }; if (!e.state.open) return [{ id: 'lid', icon: 'hand', text: 'Open' }]; return held?.def.battery && !x ? [{ id: 'put', icon: 'hand', hold: .6, tap, text: (held.state.charge ?? 1) < FLAT ? 'Put it in, it is flat' : 'Put it in' }] : x && !held ? [{ id: 'take', icon: 'hand', hold: .4, tap, text: 'Take the battery' }] : [{ id: 'lid', icon: 'hand', text: 'Close' }]; },
  act(e, id, p) { if (!p || p.dead) return; const x = cell(e); if (id === 'lid') { e.state.open = e.state.open ? 0 : 1; touch(e); snd(e.state.open ? 'door_open' : 'door_close', e.p, .6, 1.3); return; } if (!e.state.open) { e.state.open = 1; touch(e); } if (id === 'take') { if (!x || p.held) return; unmount(x, [0, 0, 0]); touch(x); snd('part_off', e.p, .6, 1.2); grab(p, x); return; } const h = get(p.held); if (id !== 'put' || !h?.def.battery || x) return; drop(p); settle(e, h); snd('clank', e.p, .6, .9); e.try = G.time + .7; } });
const cell = e => { for (const x of G.ents.values()) if (x.mount?.to === e.id && !x.gone) return x; return null; }, settle = (e, x) => { x.mesh.updateWorldMatrix(true, true); const g = new T.Box3(), i = x.mesh.matrixWorld.clone().invert(); x.mesh.traverse(o => { if (o.geometry && !o.userData.ghost && !o.isSprite) { o.geometry.computeBoundingBox(); g.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld.clone().premultiply(i))); } }); mount(x, e, 'cell', [A.CELL[0], A.CELL[1] - (g.isEmpty() ? 0 : g.min.y) + .0, A.CELL[2]], [0, 0, 0, 1]); };

/* what stands at a depot besides its machines. add() is the one of cargo.js: in the measures of the depot, x away from the road */
const SPOTS = [[-2.5, 5.508, -20.9, PI / 2, 0], [-2.5, 5.508, 20.9, PI / 2, 0], [15.4, 7.742, 0, -PI / 2, 0], [-5.85, 6.56, -3.5, PI / 2, 1]];      // on the sheets of the low roofs, on the slab of the hall, under the arm that depot/shell.js hangs out in front of it ('gunarm')
function furnish(d, add, mem) { SPOTS.forEach(([x, y, z, yaw, under], i) => add('sentry', x, y, z, yaw, { under, i })); d.starter = add('starter', -5.35, .06, 9.7, -PI / 2); if (mem?.cell && G.defs[mem.cell[0]]) settle(d.starter, spawn(mem.cell[0], { pos: d.starter.p.toArray(), state: { charge: mem.cell[1] } })); }
const cellOf = d => { const x = d.starter && !d.starter.gone && cell(d.starter); return x ? [x.kind, x.state.charge ?? 1] : 0; };
function wake(d) { if (!d.state.dark) return; d.state.dark = 0; touch(d); G.cargo.remember?.(d); d.start?.(); snd('lever', d.starter?.p || d.p, 1, .7); snd('gen_start', W(d, 13, 1, 0), 1, .8); emit('depotlit', d); d.greet = G.time + 2.4; }

on('restored', () => { for (const e of boxes) { const l = [...G.ents.values()].filter(x => x.mount?.to === e.id && !x.gone); for (const x of l.slice(0, -1)) remove(x); } });      // the save and the depot's own memory both know the battery

/* ---------- the guns, on the host ---------- */
const eyeOf = (s, out) => out.set(0, (s.state.under ? -1 : 1) * A.GUN.up * 1.3, 0).add(s.p), chest = (t, out) => out.copy(t.at || t.e.p);
function* foes() { for (const m of G.mobs?.list || []) if (!m.e.gone && m.mode !== 'dead' && m.mode !== 'sleep' && m.e.state.hp > 0) yield { e: m.e, r: m.k.r, thief: m.kind === 'pilfer' || !!m.e.state.loot, m }; for (const f of G.marks || []) for (const o of f()) if (o.e?.kind === 'raider') yield { e: o.e, at: o.at.clone(), r: o.r || .3 }; for (const e of G.ape?.list || []) if (!e.gone && e.state.hp > 0) yield { e, r: .8 }; }
function clear(s, t) { eyeOf(s, a); chest(t, b).sub(a); const l = b.length(); if (l < .5) return true; const h = G.phys.castRay(new G.R.Ray(a, b.divideScalar(l)), Math.max(.1, l - t.r - .35), true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), undefined, s.body || undefined, k => !k.isSensor() && k.parent()?.userData !== t.e && !(t.m && k.parent()?.userData?.id === t.e.state.cling?.to)); return !h; }
let tick = 0;
function think() {
  for (const d of yards) {
    if (d.gone || d.state.dark || d.state.pop) continue; W(d, 5, 0, 0, c); let near = false; for (const p of G.players.values()) if (p.pos.distanceToSquared(c) < 200 * 200) near = true; const l = near ? [...foes()].filter(t => { const u = t.at || t.e.p; return Math.hypot(u.x - c.x, u.z - c.z) < REACH; }) : [];
    for (const s of guns) { if (s.state.n !== d.state.n || s.gone) continue; let best = null; if (l.length) { const k = l.map(t => ({ t, w: (t.at || t.e.p).distanceTo(s.p) - (t.thief ? 60 : 0) - (t.e.id === s.state.to ? 9 : 0) + (([...guns].some(o => o !== s && o.state.to === t.e.id && !t.thief)) ? 7 : 0) })).sort((x, y) => x.w - y.w); for (const o of k.slice(0, 5)) if (clear(s, o.t)) { best = o.t; break; } } s.aim = best; const id = best?.e.id || 0; if (id !== s.state.to) { s.state.to = id; s.lock = 0; touch(s); } }
  }
}
function shoot(s, t) {
  eyeOf(s, a); chest(t, b); const l = b.distanceTo(a), v = t.e.body?.linvel(), hit = rand() < clamp(1.06 - l / 130 - (v ? Math.hypot(v.x, v.z) * .022 : 0), .3, .97); b.sub(a).normalize(); if (!hit) { b.x += (rand() - .5) * .07; b.y -= .01 + rand() * .03; b.z += (rand() - .5) * .07; b.normalize(); }
  s.next = G.time + RATE; const S = s.state; S.k = (S.k + 1) % 1e6; S.d = b.toArray().map(x => +x.toFixed(3)); touch(s); snd('gun_carbine', s.p, .75, 1.12 + rand() * .06); if (!hit) return;
  const D = b.clone(); if (t.m) t.m.byDepot = 1; emit('hit', t.e, DMG, D, null, null, 26); if (t.m && t.m.mode !== 'dead') t.m.byDepot = 0;
}

/* ---------- how they turn: the same sum on every computer, from whom they aim at ---------- */
function turn(s, dt) {
  const d = depotOf(s), u = s.mesh.userData, P = s.pose ||= { y: 0, p: d?.state.dark ? -.75 : 0, kick: 0 }, dark = !!d?.state.dark, t = s.state.to && get(s.state.to); let y = Math.sin(G.time * .22 + s.state.i * 1.9) * .9, p = -.12, rate = .5;
  if (dark) { y = P.y; p = -.75; rate = .8; } else if (t && !t.gone) { eyeOf(s, a); b.copy(s.aim?.at || t.p).sub(a).applyQuaternion(q.copy(s.q).invert()); y = Math.atan2(-b.x, -b.z); p = Math.atan2(b.y, Math.hypot(b.x, b.z)); rate = 3.6; }
  let e = y - P.y; e = Math.atan2(Math.sin(e), Math.cos(e)); P.y += clamp(e, -rate * dt, rate * dt); const g = clamp(p, -1.25, .6) - P.p; P.p += clamp(g, -rate * dt, rate * dt); P.off = Math.abs(e) + Math.abs(g); P.kick = damp(P.kick, 0, 16, dt); return u;
}
const DEF = { muzzle: A.GUN.muzzle[0], ammo: 'r', pellets: 0 };
system({ name: 'haven', order: 41,
  fixed(dt) {
    for (const s of guns) if (!s.gone) turn(s, dt); if (!G.host) return; if (++tick % 10 === 0) think(); if (tick % 30 === 0) power();
    for (const s of guns) { const t = s.aim; if (!t || t.e.gone || !(t.e.state.hp > 0) || t.m?.mode === 'dead') { s.lock = 0; continue; } if (t.at) { let ok = 0; for (const f of G.marks || []) for (const o of f()) if (o.e === t.e) { t.at.copy(o.at); ok = 1; } if (!ok) { s.aim = null; continue; } } s.lock = s.pose.off < .07 ? (s.lock || 0) + dt : Math.max(0, (s.lock || 0) - dt * 2); if (s.lock > .35 && G.time > (s.next || 0)) shoot(s, t); }
  },
  frame(dt) {
    for (const s of guns) { const u = s.mesh?.userData, P = s.pose; if (!u?.turn || !P) continue; const dark = !!depotOf(s)?.state.dark; u.turn.rotation.y = P.y; u.tip.rotation.x = P.p; u.tip.position.z = P.kick * .07; u.lens.visible = !dark; if (s.kSeen !== s.state.k) { s.kSeen = s.state.k; if (!s.state.d) continue; P.kick = 1; const from = muzzle({ mesh: u.tip }, { ...DEF, muzzle: A.GUN.muzzle[s.state.k % 2] }), D = V(...s.state.d); streak(from, from, D, DEF, s, s.id, false); } }
    for (const e of boxes) { const u = e.mesh?.userData; if (u?.lamp) { const dark = !!depotOf(e)?.state.dark; if (u.was !== dark) { u.was = dark; u.lamp.material.color.set(dark ? '#ff4a30' : '#7dff9a'); } } }
    for (const d of yards) { const dark = !!d.state.dark, p = G.places?.live.get('y' + d.state.n); if (p) p.dark = dark; if (d.wasDark !== dark || dark && G.time > (d.dimT || 0)) { d.dimT = G.time + 1.5; const first = d.wasDark !== dark; d.wasDark = dark; if (first || dark) for (const e of G.ents.values()) if (e === d || KIOSK.has(e.kind) && e.state.n === d.state.n) glow(e, dark); } }
    beacons();
  } });
// everything that shines by itself on a machine, off or on
function glow(e, dark) { if (!e.mesh || !dark && !e.dimmed) return; e.dimmed = dark; e.mesh.traverse(o => { if (o.isMesh && o.material?.isMeshBasicMaterial && !o.material.transparent && o.material.colorWrite !== false) o.visible = !dark; else if (o.isMesh && (o.lit0 || o.material?.emissiveMap || o.material?.emissiveIntensity > 0 && o.material.emissive?.getHex())) { o.lit0 ||= o.material; if (dark && o.material === o.lit0) { o.material = o.lit0.clone(); o.material.emissiveIntensity = 0; } else if (!dark && o.material !== o.lit0) { o.material.dispose(); o.material = o.lit0; } } }); }      // a lit sign keeps its face and loses its light

/* ---------- power, and who lives in the dark ones ---------- */
function power() {
  for (const e of boxes) { const d = depotOf(e), x = cell(e); if (!d) continue; d.starter = e; if (!x) continue; const ch = x.state.charge ?? 1; if (d.state.dark) { if (G.time < (e.try || 0)) continue; if (ch >= FLAT) { snd('zap', e.p, .5, .8); wake(d); } else if (!(e.told > G.time)) { e.told = G.time + 9; snd('starter_weak', e.p, .6, 1.2); } } else if (ch < 1) { x.state.charge = Math.min(1, ch + .5 / 60); if (tick % 120 === 0) touch(x); } }      // a running depot charges it: full in a minute
  for (const d of yards) { if (d.greet && G.time > d.greet) { d.greet = 0; G.cargo.say(d.clause, 'happy'); } if (!d.state.dark || d.state.nest || !G.mobs?.auto && !G.mobs?.nest) continue; let l = 1e9; for (const p of G.players.values()) l = Math.min(l, p.pos.distanceTo(d.p)); if (d.nested?.length) { d.nested = d.nested.filter(e => !e.gone); if (l < 32 || !d.nested.length || d.nested.some(e => e.sag?.mode === 'dead')) { if (d.nested.length) { d.state.nest = 1; touch(d); G.cargo.remember?.(d); } } continue; } if (l > 160 || l < 25) continue; nest(d); }
}
const DENS = [[13.4, 3], [13.2, -3.2], [8.4, -7.5], [2.2, 1.5], [8.7, 7.2], [6.5, -1], [13.6, 0], [1, -14], [9, 13], [8, -13]];
function nest(d) { const km = (d.p.z + G.origin.z) / 1000, w = G.mobs.curve(km).mix, n = Math.min(DENS.length, 4 + Math.floor(hash(d.state.n, 43, G.seed) * 3) + Math.round((G.players.size - 1) * 1.5)), kinds = ['dawdler', 'skitter', 'pilfer', 'heaver'].filter(k => w[k] > .05); d.nested = []; for (let i = 0; i < n; i++) { const k = i && i % 3 === 0 ? kinds[Math.floor(rand() * kinds.length)] : 'dawdler', e = G.mobs.spawn(k, W(d, DENS[i][0], .3, DENS[i][1])); if (e) d.nested.push(e); } }

/* ---------- the two masts, seen from far away in the dark ---------- */
const lamps = []; let mat = null;
function beacons() {
  if (!mat) { const k = document.createElement('canvas'); k.width = k.height = 64; const g = k.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,240,205,1)'); r.addColorStop(.12, 'rgba(255,225,165,.8)'); r.addColorStop(.4, 'rgba(255,205,130,.3)'); r.addColorStop(1, 'rgba(255,190,110,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); mat = new T.SpriteMaterial({ map: new T.CanvasTexture(k), blending: T.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false, fog: false }); }
  const n = clamp(Math.max(G.weather?.night || 0, (G.weather?.dust || 0) * .7) * 3); let i = 0; mat.opacity = n * .8 * (1 - clamp(G.weather?.fog || 0) * .8) * (1 - clamp(G.weather?.dust || 0) * .6); if (n > .02) for (const d of yards) if (!d.gone && !d.state.dark && !d.state.pop) for (const s of [-1, 1]) { const [x, h, z] = A.WALL.mast, o = lamps[i] ||= (() => { const m = new T.Sprite(mat); m.userData.ghost = true; m.raycast = () => {}; G.scene.add(m); return m; })(); W(d, -z, h, s * (x - .3), o.position); o.scale.setScalar(2.2 + Math.min(16, o.position.distanceTo(G.camera.position) * .034)); o.visible = true; i++; }
  for (; i < lamps.length; i++) lamps[i].visible = false;
}
(G.handy ||= []).push((p, L, held, list) => { const e = L?.e; if (e && off(e)) for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === 'KeyE') list.splice(i, 1); });
G.haven = { at, unlit, off, furnish, wake, cellOf, guns, yards, REACH };
