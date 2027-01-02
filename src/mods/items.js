// Everything you can pick up, swing, eat, pour, throw, open or sit on. Drawings live in art/props.js, colliders are measured from them.
// For other modules: G.loot(table, pos, rng) and G.items (see the bottom). Runtime helper on an entity: e.stream = { from, to, vel, rate, hit } while it pours.
import * as T from 'three';
import { G, STEP, LAYER, layers, define, spawn, remove, on, emit, system, get, is, touch, act, near } from '../core.js';
import { input } from '../input.js';
import { bruised, mend } from '../carwreck.js';
import { see, guess, skinned, leaky, weldShut, SCUFF } from '../holes.js';
import { thump, madeOf } from './thump.js';
import { PI, TAU, clamp, lerp, damp, smooth, hash, rng, pick, weighted } from '../lib.js';
import { PROPS, FLUID, FLUIDS, SPRAY, propModel, reshape, hull, size, mouth, variants } from '../art/props.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0), v = V(), w = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), eu = new T.Euler(0, 0, 0, 'YXZ');
const mine = new Set(), loud = (p, k, by) => emit('noise', V().copy(p), k, by), snd = (n, p, vol = 1, pitch = 1) => G.sfx.play(n, p, vol, pitch);
const need = (p, k, d) => { if (p.needs) p.needs[k] = clamp((p.needs[k] || 0) + d, 0, 100); };
const xyz = p => Array.isArray(p) ? p : [p.x, p.y, p.z];

/* ================================ liquids: vehicles.js owns G.fluid, this is enough to work without it ================================ */
const sum = t => { let n = 0; for (const k in t.mix) n += t.mix[k]; return n; };
const spill = (t, l) => { const n = sum(t); if (n <= 0) return 0; l = Math.min(l, n); const k = 1 - l / n; for (const f in t.mix) if ((t.mix[f] *= k) < 1e-4) delete t.mix[f]; return l; };
const pourInto = (a, b, l) => { if (G.fluid?.pour) return G.fluid.pour(a, b, l); const n = sum(a); l = Math.min(l, n, Math.max(0, b.cap - sum(b))); if (l <= 0) return 0; for (const f in a.mix) b.mix[f] = (b.mix[f] || 0) + a.mix[f] * l / n; spill(a, l); return l; };
const inkCache = new Map(), ca = new T.Color(), cb = new T.Color();
const ink = t => { const n = sum(t) || 1; ca.setRGB(0, 0, 0); for (const k in t.mix) if (FLUID[k]) { cb.set(FLUID[k].ink); const s = t.mix[k] / n; ca.r += cb.r * s; ca.g += cb.g * s; ca.b += cb.b * s; } return ca; };
const inkMat = t => { const h = ink(t).getHex() & 0xf8f8f8; if (!inkCache.has(h)) inkCache.set(h, new T.MeshStandardMaterial({ color: h, roughness: .25 })); return inkCache.get(h); };

/* ================================ one way to define a thing ================================ */
const stale = e => e.state.fresh === undefined ? 0 : e.state.fresh < .15 ? 2 : e.state.fresh < .45 ? 1 : 0;
const opts = e => { const s = e.state; return { v: s.v, f: s.bites === undefined ? 1 : s.bites / e.def.bites, on: s.on || s.used || (e.def.paper && s.open), tag: sign(s), old: stale(e) }; };
let halo = null; const haloMat = () => { if (halo) return halo; const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), a = g.createRadialGradient(32, 32, 2, 32, 32, 32); a.addColorStop(0, 'rgba(255,60,100,.42)'); a.addColorStop(.35, 'rgba(255,40,85,.13)'); a.addColorStop(1, 'rgba(255,80,110,0)'); g.fillStyle = a; g.fillRect(0, 0, 64, 64); return halo = new T.SpriteMaterial({ map: new T.CanvasTexture(c), blending: T.AdditiveBlending, depthWrite: false, toneMapped: false }); };
const unit = new T.CylinderGeometry(1, .94, 1, 16).translate(0, .5, 0);
function model(e) {
  const s = e.state, k = e.kind; if (s.v === undefined) s.v = Math.floor(hash(e.id, 77, G.seed) * variants(k)); if (e.def.cap && !s.tank) fill(e);
  if (e.def.bites && s.bites === undefined) s.bites = e.def.bites; if (e.def.rot && s.fresh === undefined) s.fresh = +(.3 + .7 * hash(e.id, 78, G.seed)).toFixed(2);
  const r = propModel(k, opts(e)), P = PROPS[k]; if (P.opt.fill) { const [rad, y, h] = P.opt.fill, m = new T.Mesh(unit, inkMat(s.tank)); m.position.set(0, y + P.off.y, 0); m.scale.set(rad, h, rad); m.userData.ghost = true; r.add(m); r.userData.level = m; r.userData.h = h; }
  if (k === 'serum') { const h = r.userData.halo = new T.Sprite(haloMat()); h.scale.setScalar(.5); h.userData.ghost = true; h.raycast = () => {}; r.add(h); } return r;
}
const none = [{ id: 'none', key: 'Mouse0', icon: null, run() {} }];
// E belongs to whatever you look at if that thing wants it
const freeE = (e, p, L) => !L?.e || !L.e.def.actions?.(L.e, p, e, L)?.some(a => (a.key || 'KeyE') === 'KeyE');
function usesFor(o, tags) {
  if (o.bites) return { uses(e, p, L) { const id = 'bite' + e.state.bites, a = [p.mouseWait ? none[0] : { id, key: 'Mouse0', icon: 'eat', hold: .8 }]; if (freeE(e, p, L)) a.push({ id, key: 'KeyE', icon: 'eat', hold: .8 }); return a; } };
  if (o.cap) return { uses(e, p, L) { const a = [{ id: 'pour', key: 'Mouse0', icon: 'drop', run() {} }]; if (sum(e.state.tank) > .01 && freeE(e, p, L)) a.push({ id: 'sip' + (e.state.n || 0) % 2, key: 'KeyE', icon: 'eat', hold: .9 }); return a; } };
  if (o.melee) return { uses: () => none };
  if (o.play || o.toggle) return { uses: () => [{ id: 'use', key: 'Mouse0', icon: o.icon || 'hand' }], ...(o.toggle && !tags.includes('tool') ? { actions: (e, p, held) => held ? [] : [{ id: 'use', key: 'KeyE', icon: o.icon || 'light' }] } : {}) };
  return tags.includes('tool') ? { uses: () => none } : {};
}
function deed(e, id, p, arg) {
  const s = e.state, d = e.def; if (id.startsWith('bite')) return bite(e, p); if (id.startsWith('sip')) return sip(e, p); if (id === 'pour') { p.pouring = !!arg; return; }
  if (id !== 'use') return; s.n = (s.n || 0) + 1; touch(e); if (d.toggle) { s.on = s.on ? 0 : 1; snd('click', e.p); return; } d.play?.(e, p, s);
}
function item(kind, mass, tags, sound, worth, o = {}) {
  const d = define(kind, { mass, tags: tags.split(' '), snd: sound, worth, price: Math.max(1, Math.round(worth * .6)), mine: true, model, shape: () => hull(kind), pose: [.12, 0, 0], ...(o.play || o.toggle || o.bites || o.cap ? { act: deed } : {}), ...usesFor(o, tags), ...o });
  if (o.grip === undefined && mass < 3.6 && !o.cap && !tags.includes('round')) Object.defineProperty(d, 'grip', { get() { const z = size(kind); return Math.max(z.x, z.y, z.z) < .5 ? [.15, -.12, 0] : [.06, -.1, 0]; } });       // carried low on the right, out of the way of the road
  if (o.hold === undefined) Object.defineProperty(d, 'hold', { get() { const s = size(kind); return clamp(.5 + Math.max(s.x, s.y, s.z) * .62, .58, 1.45); } });
  if (d.melee) { const old = d.act; d.act = (e, id, p, a) => { if (!fight(e, id, p, a)) old?.(e, id, p, a); }; }
}

/* ================================ appetite: needs.js may say no ================================ */
const may = (p, k) => G.needs?.[k] ? G.needs[k](p) !== false : true;
function refuse(e, p) {                                               // the head shakes, the hand jerks away, nothing is written anywhere
  const s = e.state; s.n = (s.n || 0) + 1; touch(e); snd('refuse', p.eye, .8); if (p === G.me) { nope.t = 0; const pee = e.def.cap || is(e, 'drink') && !is(e, 'food'); G.tell?.(pee ? 'Your bladder is full. Pee first: <kbd>X</kbd>' : 'You are too full to eat. Crouch and press <kbd>X</kbd> first.', 5); } if (e.body) { const k = 2.2 * e.body.mass(); e.body.applyImpulse({ x: p.dir.x * k, y: -.5 * k, z: p.dir.z * k }, true); }
}
const nope = { t: 9 };

/* ================================ cans ================================
   litres, dry weight, litres a second with the neck wide open, what usually lives in it */
const CANS = {
  jerrycan: [20, 4, 1.15, 'petrol diesel', 'metal'], flatcan: [10, 1.2, .9, 'petrol coolant bio', 'plastic'], jug: [5, .4, .7, 'diesel bio coolant water acid pee', 'plastic'], petbottle: [1.5, .08, .35, 'water pee petrol', 'plastic'], glassbottle: [.75, .5, .25, 'pee acid oilThin', 'glass'],
  oiltin: [1, .3, .22, 'oilThin oilThick', 'metal'], oilbottle: [4, .3, .5, 'oilThin oilThick coolant', 'plastic'], carboy: [15, 4, .8, 'acid', 'glass'], keg: [50, 9, 1.6, 'diesel oilThick petrol', 'metal'], fryerpot: [12, 3, 1.8, 'bio', 'metal'],
  boost_nitro: [1, .4, .3, 'nitro', 'metal'], boost_shine: [1, .4, .3, 'shine', 'metal'], boost_float: [1, .3, .3, 'float', 'metal'], boost_honey: [1, .5, .2, 'honey', 'metal'], boost_slick: [1, .4, .25, 'slick', 'metal'], boost_frost: [1, .4, .3, 'frost', 'metal'],
  coolerbottle: [18, .9, 1.3, 'water', 'plastic'], canteen: [1, .4, .2, 'water', 'metal'], drizzler: [.4, .3, .05, 'oilThin oilThick', 'metal'], bucket: [8, .8, 3, 'water', 'plastic'], teaurn: [4, 5, .3, 'water', 'metal'],
};
const LIVES = {}; for (const k in CANS) for (const f of CANS[k][3].split(' ')) (LIVES[f] ||= []).push(k);
const boost = k => k.startsWith('boost_');
// What the label says is what is inside, unmixed. Anything else in there was poured in by a player.
function brew(kind, fluid, r = Math.random, o = {}) {
  const cap = CANS[kind][0], km = far(), full = o.fill ?? (boost(kind) ? 1 : r() < .22 + Math.min(.4, km * .004) ? .02 + r() * .1 : .18 + r() * .62), l = cap * clamp(full); return { label: fluid, tank: { cap, mix: l > .005 ? { [fluid]: +l.toFixed(3) } : {} } };
}
const sign = s => { if (!s.tank) return s.label; let b = null; for (const k in s.tank.mix) if (FLUID[k] && (!b || s.tank.mix[k] > s.tank.mix[b])) b = k; return b && s.tank.mix[b] > .03 ? b : s.label; };      // refilled with something else, the label follows
function fill(e) { const r = rng(hash(e.id, 5, G.seed) * 1e9); Object.assign(e.state, brew(e.kind, e.state.label || pick(r, CANS[e.kind][3].split(' ')), r, e.kind === 'bucket' ? { fill: 0 } : {})); }
for (const k in CANS) { const [cap, dry, flow, , sound] = CANS[k]; item(k, +(dry + cap * .42).toFixed(2), boost(k) ? 'can boost' : k === 'bucket' ? 'can tool' : k === 'canteen' || k === 'petbottle' ? 'can drink' : 'can', sound, boost(k) ? 26 : 4 + cap * .4, { cap, dry, flow, open: k === 'bucket' || k === 'fryerpot', frag: sound === 'glass' ? 5.5 : 0, state: { pouring: 0, tilt: 0 } }); }
const weigh = e => { const c = e.body?.collider(0); if (!c) return; const m = e.def.dry + sum(e.state.tank) * .9; if (Math.abs((e.weighed || 0) - m) > .05) { e.weighed = m; c.setMass(m); } };

const from = V(), vel = V();
function spout(e) { from.copy(mouth(e.kind)).applyQuaternion(e.q).add(e.p); vel.copy(UP).applyQuaternion(e.q); vel.y = Math.min(.1, vel.y); vel.multiplyScalar(.55); const c = e.holder && G.players.get(e.holder), car = c?.seat && get(c.seat.to)?.body; if (car) { const l = car.linvel(); vel.x += l.x; vel.y += l.y; vel.z += l.z; } else if (c) vel.add(v.set(c.vel.x, 0, c.vel.z)); }
const cast = (a, d, far, hits, skip, seat) => G.phys.castRayAndGetNormal(new G.R.Ray(a, d), far, true, undefined, layers(0xffff, hits), undefined, skip || undefined, seat ? c => c.parent() !== seat : undefined);
function trace(e) {                                                   // follow the stream down until it lands on something
  spout(e); const S = e.stream ||= { from: V(), to: V(), vel: V(), t: 0, rate: 0, hit: null }; S.from.copy(from); S.vel.copy(vel); S.rate = e.state.pouring; S.hit = null; w.copy(from); const dt = .055;
  for (let i = 1; i <= 14; i++) { const t = i * dt; v.copy(S.from).addScaledVector(S.vel, t); v.y -= 4.9 * t * t; const d = v.clone().sub(w), n = d.length(); if (n > 1e-4) { d.multiplyScalar(1 / n); const h = cast(w, d, n, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.MOB, e.body); if (h) { S.to.copy(w).addScaledVector(d, h.timeOfImpact); S.t = t - dt + dt * h.timeOfImpact / n; S.hit = h.collider.parent()?.userData || null; return S; } } w.copy(v); S.to.copy(v); S.t = t; } return S;
}
const takes = (c, e) => !!c && c !== e && (c.def.cap || c.def.vessel) && c.state.tank && sum(c.state.tank) < (c.def.cap || c.state.tank.cap);      // another can, or the wash bucket, with room in it
const ends = (S, t) => { if (t >= S.t) return; S.t = t; S.to.copy(S.from).addScaledVector(S.vel, t); S.to.y -= 4.9 * t * t; };      // the stream stops t seconds below the spout
function pouring(e) {
  const s = e.state, t = s.tank, n = sum(t), p = e.holder && G.players.get(e.holder), open = e.def.open || p?.pouring; let rate = 0, tilt = 0;
  if (open && n > .001 && !(e.dry && e.holder)) { v.copy(UP).applyQuaternion(e.q); tilt = Math.acos(clamp(v.y, -1, 1)); const thr = lerp(e.def.open ? 1.35 : 1.7, .55, n / t.cap); if (tilt > thr) rate = Math.min(e.def.flow * clamp((tilt - thr) / .55, .1, 1), n / STEP); }
  const shown = Math.round(rate * 20) / 20 || (rate > 0 ? .02 : 0); if (shown !== s.pouring || (rate && Math.abs(tilt - s.tilt) > .06)) { s.pouring = shown; s.tilt = +tilt.toFixed(2); touch(e); } if (!rate) { e.fed = 0; if (e.stream) e.stream.rate = 0; weigh(e); return; }
  const S = trace(e), taken = e.fed > 0, drank = e.fed === 2; e.fed = 0; let l = rate * STEP;                // a filler neck already took this stream (vehicles.js): then it does not hit the floor as well, and it ends at the neck
  const c0 = S.hit; let into = 0; if (drank) { const h = Math.max(.02, S.from.y - e.neck), t1 = (S.vel.y + Math.sqrt(S.vel.y * S.vel.y + 19.6 * h)) / 9.8; into = Math.min(S.t, t1); ends(S, into); } else if (!taken && takes(c0, e)) into = 9; if (!into !== !s.into || Math.abs(into - s.into) > .03) { s.into = +into.toFixed(2); touch(e); }
  if (!taken) { const c = S.hit; if (takes(c, e)) { const a = c.def.open || c.def.vessel || near(c.p, .5, x => x.kind === 'funnel').length ? 1 : .6; pourInto(t, c.state.tank, l * a); touch(c); if (c.def.cap) weigh(c); l *= 1 - a; } l = spill(t, l); e.lost = (e.lost || 0) + l; if (e.lost > .12) { for (const k in t.mix) { const share = t.mix[k] / (sum(t) || 1); if (share > .08) emit('splash', S.to.clone(), k, e.lost * share); } e.lost = 0; } }
  e.age = (e.age || 0) + 1; if (e.age % 20 === 0) touch(e); weigh(e);
}
// drinking straight from the can is allowed; so is regretting it.   water, food, poop, hurt
const GULP = { water: [16, 0, 0, 0], pee: [6, 0, 10, 1], bio: [0, 7, 26, 3], petrol: [0, 0, 12, 12], diesel: [0, 0, 18, 9], oilThin: [0, 1, 38, 5], oilThick: [0, 2, 46, 5], coolant: [3, 0, 10, 14], acid: [0, 0, 5, 34], nitro: [0, 0, 8, 16], shine: [5, 1, 4, 0], float: [2, 0, 4, 2], honey: [2, 7, 8, 0], slick: [0, 1, 46, 5], frost: [6, 0, 0, 7] };
function sip(e, p) {
  const s = e.state, n = sum(s.tank); if (n <= .005) return; if (!may(p, 'canDrink')) return refuse(e, p); const l = Math.min(.25, n), k = l / .25; let hurt = 0, bad = 0; for (const f in s.tank.mix) { const a = s.tank.mix[f] / n * k, g = GULP[f]; if (!g) continue; need(p, 'water', g[0] * a); need(p, 'food', g[1] * a); need(p, 'poop', g[2] * a); hurt += g[3] * a; if (f !== 'water') bad += a; }
  need(p, 'pee', 7 * k); spill(s.tank, l); s.n = (s.n || 0) + 1; touch(e); snd('gulp', p.eye); if (hurt > 1) { emit('hurt', p, hurt, 'drink'); snd('gag', p.eye); } else if (bad > .3) snd('gag', p.eye, .7); emit('ate', p, e, 1 - bad);
}

/* ================================ food ================================
   kg, bites, then per bite food, water, rest, poop; minutes until it is a science project (0: never); what is left over */
const FOOD = {
  sausage: [.4, 4, 9, -1, 0, 5, 30], loaf: [.5, 5, 7, -2, 0, 3, 45], tinbeans: [.45, 4, 8, 1, 0, 9, 0, 'emptytin'], tinfish: [.4, 3, 9, 0, 0, 4, 0, 'emptytin'], tinmystery: [.45, 3, 10, 0, 0, 12, 0, 'emptytin'], crisps: [.15, 4, 4, -3, 0, 2, 0], picklejar: [.8, 7, 2, 2, 0, 3, 0],
  jam: [.35, 5, 5, -1, 2, 3, 120], noodlecup: [.2, 4, 7, 2, 0, 4, 0], chocobar: [.2, 4, 6, -1, 5, 2, 90], apple: [.2, 4, 4, 3, 0, 2, 25], bananas: [.7, 5, 6, 2, 1, 3, 40], onion: [.2, 4, 2, 2, -1, 6, 60], corncob: [.3, 5, 4, 1, 0, 4, 30], simit: [.15, 5, 6, -2, 0, 2, 35], cactusfruit: [.15, 3, 3, 7, 0, 4, 25],
  birthdaycake: [1.1, 8, 7, -1, 3, 4, 40], jelly: [.5, 5, 3, 3, 0, 2, 50], boiledegg: [.1, 2, 8, 0, 0, 5, 20],
};
const DRINK = { sodacan: [.35, 3, 1, 10, 2, 0, 0], paniccan: [.45, 3, 0, 7, 16, 6, 0], milk: [.9, 5, 3, 8, 0, 4, 10], juicebox: [.25, 3, 1, 9, 0, 1, 60], teaglass: [.3, 3, 0, 9, 6, 0, 0], flask: [.8, 6, 0, 7, 12, 2, 0] };
const GLASSY = ['picklejar', 'jam', 'teaglass'];
const eat = (k, tag, [mass, bites, food, water, rest, poop, min, left]) => item(k, mass, tag, k.startsWith('tin') || k.endsWith('can') ? 'metal' : GLASSY.includes(k) ? 'glass' : 'soft', 3 + bites, { bites, gives: { food, water, rest, poop }, rot: min, left, hold: .62, frag: GLASSY.includes(k) ? 5 : 0 });
for (const k in FOOD) eat(k, 'food', FOOD[k]); for (const k in DRINK) eat(k, 'drink', DRINK[k]);
function bite(e, p) {
  const s = e.state, g = e.def.gives, drink = is(e, 'drink') && !is(e, 'food'); if (s.bites <= 0) return; if (!may(p, drink ? 'canDrink' : 'canEat')) return refuse(e, p); const old = stale(e), good = old === 2 ? .3 : old ? .7 : 1, odd = e.kind === 'tinmystery' && hash(e.id, s.bites) < .4;
  for (const k of ['food', 'water', 'rest']) need(p, k, g[k] * good); need(p, 'poop', g.poop + (old === 2 ? 34 : old ? 11 : odd ? 28 : 0)); if (g.water > 4) need(p, 'pee', g.water * .7); s.bites--; touch(e); snd(drink ? 'gulp' : e.kind === 'crisps' || e.kind === 'onion' || e.kind === 'apple' ? 'crunch' : 'chew', p.eye, .8, .9 + hash(e.id, s.bites, 3) * .2);
  if (old === 2 || odd) { snd('gag', p.eye); if (old === 2) emit('hurt', p, 3, 'food'); } emit('ate', p, e, good); if (s.bites > 0) return; if (g.food > 6 || drink) snd('burp', p.eye, .6);
  const left = e.def.left, at = e.p.toArray(), rot = e.q.toArray(); if (p.held === e.id) p.held = null; remove(e); if (left) spawn(left, { pos: at, rot, vel: [0, .5, 0] });
}

/* ================================ tools. work.js does the jobs, here they only exist, light up and refuse to be dropped by a click ================================ */
const tool = (k, mass, sound, worth, o) => item(k, mass, 'tool', sound, worth, o);
tool('hammer', 1.6, 'metal', 14, { pose: [-.3, PI - .5, 0], hold: .75, uses: (e, p, L) => { const P = !p.mouseWait && L?.p && L.e, car = P && (P.def.parts ? P : P.mount && G.ents.get(P.mount.to)); return P && (car?.def.parts || is(P, 'part')) && bruised(car?.def.parts ? car : null, P === car ? null : P) ? [{ id: 'mend' + (e.state.n || 0) % 2, key: 'Mouse0', icon: 'wrench', hold: .5, text: 'Hammer it straight' }] : none; },
  act(e, id, p) { if (!id.startsWith('mend') || !p.look?.p || !mend(p.look.e, p.look.p)) return; e.state.n = (e.state.n || 0) + 1; touch(e); snd('hammer', p.look.p, .9, .9 + hash(e.id, e.state.n) * .25); snd('metal_dent', p.look.p, .5, 1.3); emit('swing', p); emit('noise', p.look.p.clone(), .35, p); if (e.body) { const k = 4.5 * e.body.mass(); e.body.applyImpulse({ x: p.dir.x * k, y: (p.dir.y - .35) * k, z: p.dir.z * k }, true); } } });
tool('wrench', 1.3, 'metal', 9); tool('screwdriver', .3, 'plastic', 5); tool('jack', 7, 'metal', 22); tool('sponge', .1, 'soft', 2, { state: { wet: 0 } }); item('polisher', 1.8, 'tool body', 'plastic', 24); item('wirebrush', .3, 'tool body', 'wood', 8); tool('grinder', 2.2, 'metal', 26, { state: { disc: 1 } });
item('spraycan', .4, 'tool body', 'metal', 12, { state: { left: 1 }, spawned: e => { e.state.color ??= SPRAY[e.state.v % 12]; } }); tool('multimeter', .4, 'plastic', 14); tool('tyrepump', 2.4, 'metal', 16); tool('patchkit', .5, 'plastic', 12, { state: { left: 4 } }); tool('welder', 2.2, 'metal', 30, { state: { left: 10 }, uses: (e, p, L) => !p.mouseWait && e.state.left > 0 && L?.p && L.e && leaky(L.e, L.p) ? [{ id: 'close' + (e.state.left % 2), key: 'Mouse0', icon: 'wrench', hold: 1.2, text: 'Weld it' }] : none,
  act(e, id, p) { const at = p.look?.p; if (!G.host || !id.startsWith('close') || !at || !(e.state.left > 0) || !weldShut(p.look.e, at)) return; snd('weld', at, .9); snd('sizzle', at, .7, .9); G.breaks?.mist(at, '#ffd27a', 14, 3, .012, null, .5, 9); emit('noise', at.clone(), .3, p); G.welding?.use(p); } }); item('cigpack', .05, 'toy', 'soft', 8, { hold: .5, state: { left: 12 }, uses: (e, p) => G.smokes?.left(p) ? [{ id: 'smoke', key: 'Mouse0', icon: 'hand', text: 'Throw the cigarette away' }] : e.state.left > 0 ? [{ id: 'smoke', key: 'Mouse0', icon: 'spark', text: 'Light a cigarette' }] : none, act: (e, id, p) => { if (id === 'smoke') G.smokes?.use(e, p); } }); item('snapper', .7, 'toy', 'plastic', 20, { twohand: 1, pose: [0, PI, 0], hold: .5, state: { left: 10 } }); item('filmpack', .12, 'film', 'soft', 7); item('photo', .01, 'card', 'soft', 1, { card: 1, hold: .42, pose: [0, 0, 0], shape: [{ w: .108, h: .132, d: .012 }], state: {} }); tool('funnel', .2, 'plastic', 5); tool('jumpleads', 1.6, 'soft', 15);
tool('towrope', 2, 'soft', 13, { price: 8 }); tool('ducttape', .3, 'soft', 10, { state: { left: 8 } }); tool('fusetin', .2, 'metal', 9, { state: { left: 5 } }); item('rag', .1, 'tool body', 'soft', 3); item('looroll', .15, 'tool junk', 'soft', 6, { state: { left: 6 } });
// an amplifier for outside: fixed to a car it plays that car's radio to everybody around (mods/passengers.js, sound.js). `loud`: how many times further one hears it
item('ampbox', 13, 'tool body', 'wood', 34, { loud: 5, twohand: 1, uses: () => none, state: { on: 0 } });
item('torch', .6, 'tool light', 'metal', 14, { toggle: 1, icon: 'light', pose: [-.05, 0, 0], beam: 'spot', drain: 1 / 2400, state: { on: 0, charge: 1 } }); item('lantern', 1.1, 'tool light', 'metal', 15, { toggle: 1, icon: 'light', beam: 'point', drain: 1 / 3600, state: { on: 0, charge: 1 } });

/* ================================ melee: kg, reach from the hand, damage, shove, seconds, wear per hit, how much it swings you instead ================================ */
const MELEE = {
  bumperclub: [7, .92, 34, 9, .52, .011, .85, 'metal', 22], mufflermaul: [9, .98, 42, 11, .62, .014, 1, 'hollow', 24], bumpaxe: [4.5, .84, 38, 6, .46, .02, .55, 'metal', 26], prybar: [2.2, .62, 20, 4, .3, .004, .2, 'metal', 18], aerialwhip: [.4, 1.12, 9, 1.5, .2, .016, 0, 'whip', 9],
  panpan: [1.9, .6, 19, 8, .32, .006, .2, 'gong', 15], gearmace: [5.5, .74, 36, 8, .48, .007, .65, 'metal', 25], nailplank: [2.4, .8, 27, 4, .36, .034, .3, 'wood', 12], sockball: [6.5, .66, 45, 13, .66, .018, 1, 'thud', 23], plunger: [.7, .54, 6, 10, .28, .012, .05, 'pop', 6], brollyspear: [1, .88, 15, 5, .28, .025, .1, 'cloth', 11],
  bat: [1.6, .76, 24, 8, .32, .008, .25, 'wood', 15], spade: [2.6, .95, 27, 7, .38, .006, .35, 'metal', 16], sledge: [6.5, .78, 48, 12, .64, .006, .95, 'metal', 27], hedgeblade: [2.8, .76, 31, 4, .36, .014, .3, 'metal', 21],
  nineiron: [.9, .84, 19, 7, .27, .012, .1, 'whip', 13], fireaxe: [3.6, .7, 40, 7, .44, .006, .5, 'metal', 28], rollingpin: [1.1, .5, 15, 6, .26, .005, .1, 'wood', 8], tableleg: [1.8, .66, 21, 6, .33, .02, .25, 'wood', 7],
};
const SNAP = { wood: 7200, cloth: 3400, whip: 2600, pop: 4200 };    // newtons that are too much for the thing itself: LASTS such blows and it is in two
const LASTS = 6;                                                     // times as many blows as the wear in MELEE says (user, 30 December 2026: they broke very quickly)
const CARRIED = { sledge: .036, mufflermaul: .045, bumpaxe: .06, bat: .014, fireaxe: .015 };      // what a blow on a car costs those that used to snap on one: 15 to 65 blows
for (const k in MELEE) { const [mass, reach, dmg, knock, time, wear, heavy, sound, worth] = MELEE[k]; item(k, mass, 'melee', sound === 'wood' ? 'wood' : 'metal', worth, { melee: { reach, dmg, knock, time, wear, heavy, snd: sound, snap: SNAP[sound] || 9000 }, feel: 60, hold: .78, grip: [.33, -.36, 0], pose: [-.5, PI, 0], state: { wear: 0 }, ccd: true }); }
// at rest these are turned so that you see their side or their front, not an edge or the back (a blow has its own angles: arc)
for (const [k, y] of [['fireaxe', PI - .8], ['hedgeblade', PI - .8], ['panpan', 0]]) G.defs[k].pose = [-.5, y, 0];
// two more that were never meant for this
item('stiffish', 1.8, 'melee food', 'soft', 8, { feel: 60, melee: { snap: 6000, reach: .5, dmg: 17, knock: 7, time: .32, wear: .05, heavy: .15, snd: 'slap' }, hold: .75, grip: [.3, -.34, 0], pose: [-.45, PI, 0], bites: 5, gives: { food: 6, water: -5, rest: 0, poop: 4 }, rot: 90, state: { wear: 0 }, uses: (e, p, L) => freeE(e, p, L) ? [none[0], { id: 'bite' + e.state.bites, key: 'KeyE', icon: 'eat', hold: .8 }] : none });
item('slipper', .3, 'melee junk', 'soft', 4, { feel: 40, melee: { snap: 1e9, reach: .3, dmg: 5, knock: 12, time: .2, wear: .004, heavy: 0, snd: 'slap' }, hold: .7, grip: [.28, -.3, 0], pose: [-.4, 0, 0], state: { wear: 0 } });

/* guns: guns.js pulls the trigger, gunview.js shows it in your hands. ammo p pistol, r rifle, s shells; cap rounds, dmg, J the push in newton seconds, time between shots, spread in radians, ads what is left of it when aiming, kick, seconds to reload and how many more when it was empty (dry) as in the scripts of reloads.js (one: shell by shell), stays: the slide stays back when it is empty,
   muzzle where the barrel ends, sight how high you look along it, fore where the left hand goes [y, z], pellets, shove what it does to whoever fires it in m/s, slide how far the moving part runs back [metres, 'auto' | 'hand' | 'break'], zoom, scope */
const GUN = {
  snub: [.8, 'p', { cap: 6, dmg: 28, J: 24, time: .27, spread: .012, ads: .3, kick: .038, reload: 2.2, snd: 'gun_snub', muzzle: [0, .056, -.17], sight: .082, zoom: 1.3 }, 34], deskpistol: [1.4, 'p', { cap: 8, dmg: 42, J: 40, time: .2, spread: .011, ads: .2, kick: .055, reload: 1.5, dry: .3, stays: 1, snd: 'gun_pistol', pitch: .78, muzzle: [0, .062, -.23], sight: .1, slide: [.045, 'auto'], zoom: 1.35 }, 60], sewinggun: [2.6, 'p', { cap: 30, dmg: 15, J: 12, time: .078, spread: .026, ads: .45, kick: .0125, reload: 1.85, dry: .4, auto: 1, snd: 'gun_sewing', muzzle: [0, .06, -.37], sight: .114, fore: [-.03, -.21, 'y'], slide: [.05, 'auto'], zoom: 1.25 }, 80],
  fencerifle: [3.4, 'r', { cap: 5, dmg: 78, J: 60, time: .8, spread: .012, ads: .08, kick: .07, reload: 2.5, snd: 'gun_rifle', muzzle: [0, .05, -.76], sight: .094, slide: [.082, 'hand'], zoom: 1.8 }, 70], ranchcarbine: [3.6, 'r', { cap: 24, dmg: 27, J: 24, time: .108, spread: .017, ads: .25, kick: .019, reload: 2, dry: .42, auto: 1, snd: 'gun_carbine', muzzle: [0, .068, -.71], sight: .127, fore: [.03, -.33], slide: [.06, 'auto'], zoom: 1.45 }, 130], drainpipe: [5.4, 'r', { cap: 4, dmg: 170, J: 120, time: 1.15, spread: .04, ads: 0, kick: .1, reload: 2.5, dry: .75, snd: 'gun_long', muzzle: [0, .078, -.965], sight: .142, fore: [.0, -.26], slide: [.07, 'hand'], zoom: 4.2, scope: 1 }, 170],
  heavygun: [24, 'r', { cap: 120, dmg: 58, J: 85, time: .115, spread: .010, ads: .4, kick: .036, reload: 4.6, auto: 1, heavy: 1, snd: 'gun_carbine', pitch: .56, muzzle: [0, .07, -1.045], sight: .165, fore: [.0, -.30], slide: [.07, 'auto'], zoom: 1.4 }, 260],      // only in the turret (turret, cardata.js)
  beltgun: [12, 'r', { cap: 90, dmg: 34, J: 46, time: .092, spread: .013, ads: .4, kick: .03, reload: 4.2, auto: 1, heavy: 1, snd: 'gun_carbine', pitch: .74, muzzle: [0, .07, -.92], sight: .165, fore: [.0, -.30], slide: [.05, 'auto'], zoom: 1.35 }, 210],
  pumpgun: [3.5, 's', { cap: 6, pellets: 9, dmg: 11, J: 95, time: .74, spread: .045, ads: .72, kick: .075, reload: .5, one: 1, shove: 1.5, snd: 'gun_rifle', pitch: .74, muzzle: [0, .078, -.7], sight: .108, fore: [.015, -.34], slide: [.09, 'hand'], zoom: 1.2 }, 105], twinbarrel: [3.1, 's', { cap: 2, pellets: 13, dmg: 10, J: 150, time: .17, spread: .075, ads: .85, kick: .12, reload: 1.9, shove: 5, snd: 'gun_long', pitch: .8, muzzle: [0, .07, -.57], sight: .112, fore: [.02, -.2], slide: [.62, 'break'], zoom: 1.15 }, 85],
};
for (const k in GUN) { const [mass, ammo, g, worth] = GUN[k], long = ammo !== 'p'; item(k, mass, 'gun', 'metal', worth, { gun: { ammo, ...g }, grip: long ? [.13, -.17, 0] : [.15, -.13, 0], hold: long ? .64 : .56, pose: [0, 0, 0], twohand: long || k === 'sewinggun', state: { ammo: 0, k: 0 }, uses: (e, p) => G.guns?.uses(e, p) || none, act: (e, id, p, arg) => G.guns?.act(e, id, p, arg) }); }
for (const [k, n, worth] of [['ammobox_pistol', 24, 14], ['ammobox_rifle', 15, 18], ['ammobox_shell', 9, 16]]) item(k, .7, 'ammo', 'metal', worth, { state: { n }, actions: () => [{ id: 'pocket', key: 'KeyE', icon: 'hand' }], act(e, id, p) { if (id === 'pocket') G.guns?.take(p, e); } });

const X = V(), Y = V(), Z = V(), F = V(), RT = V(), U = V(), pow = V(), tq = new T.Quaternion(), tp = V();
// weapon pose for an angle on the arc: th < 0 behind you, 0 straight ahead; (ux, uy) is the direction of the swing on the screen
function arc(p, th, ux, uy, arm = .2) { F.copy(p.dir); RT.set(1, 0, 0).applyQuaternion(p.camq); U.set(0, 1, 0).applyQuaternion(p.camq); tp.copy(p.eye).addScaledVector(F, .3).addScaledVector(RT, .17).addScaledVector(U, -.25); U.multiplyScalar(uy).addScaledVector(RT, ux).normalize(); Y.copy(F).multiplyScalar(Math.cos(th)).addScaledVector(U, Math.sin(th)); Z.copy(F).multiplyScalar(-Math.sin(th)).addScaledVector(U, Math.cos(th)); X.crossVectors(Y, Z); tq.setFromRotationMatrix(m4.makeBasis(X, Y, Z)); tp.addScaledVector(Y, arm); }
// The weapon is a loose body on the end of two arms: they steer it along the arc with at most MIGHT newtons and TWIST newton metres. Heavy things start late and stop late.
const MIGHT = 1500, TWIST = 330;
function drive(e, base, gain, k = 1) {
  const b = e.body, t = b.translation(), r = b.rotation(), c = b.worldCom(), l0 = b.linvel(), a0 = b.angvel(), m = b.mass(), I = b.principalInertia(), i = Math.max(.02, Math.max(I.x, I.y, I.z)); q.set(-r.x, -r.y, -r.z, r.w); q2.copy(tq).multiply(q); if (q2.w < 0) q2.set(-q2.x, -q2.y, -q2.z, -q2.w); const s = 2 * gain / STEP; w.set(q2.x * s, q2.y * s, q2.z * s).clampLength(0, 42); const o = s3.set(c.x - t.x, c.y - t.y, c.z - t.z);
  v.set(tp.x - t.x, tp.y - t.y, tp.z - t.z).multiplyScalar(gain / STEP).clampLength(0, 26); if (base) v.add(base); v.add(V().crossVectors(w, o)); v.x -= l0.x; v.y -= l0.y - 9.81 * STEP; v.z -= l0.z; v.clampLength(0, MIGHT * k / m * STEP); b.setLinvel({ x: l0.x + v.x, y: l0.y + v.y, z: l0.z + v.z }, true); w.x -= a0.x; w.y -= a0.y; w.z -= a0.z; w.clampLength(0, TWIST * k / i * STEP); b.setAngvel({ x: a0.x + w.x, y: a0.y + w.y, z: a0.z + w.z }, true);
}
/* What a blow is worth is what the contact measured: J in newton seconds, added up over the three steps a blow lasts. 12 hurts, 40 floors a Sag, 70 breaks furniture. */
const worth = j => Math.min(95, 2.6 * j ** .6);
on('impact', (e, force, other, i) => { if (!G.host || !e.def.melee || !e.holder) return; const p = G.players.get(e.holder), s = p?.swing; if (!s || s.t < s.T * UPTO) return; const key = other || 'ground'; if (s.hits.has(key)) return; let b = s.blows.get(key); if (!b) s.blows.set(key, b = { J: 0, n: 0, other, dir: V(), at: null, col: i.otherCol }); b.J += force * STEP; b.dir.add(s3.set(...i.dir)); if (!b.at) try { G.phys.contactPair(i.col, i.otherCol, m => { if (!b.at && m.numSolverContacts()) { const c = m.solverContactPoint(0); if (c) b.at = V(c.x, c.y, c.z); } }); } catch {} });
function land(e, p, s, B) {
  const t = B.other?.gone ? null : B.other, M = e.def.melee, at = B.at || s.tip.clone(), j = B.J, power = clamp(j / 60), hard = !t || t.def?.fixed || is(t, 'car') || (t.body && t.body.mass() > 60 && t.def.layer !== LAYER.MOB && !t.ape); s.hits.add(t || 'ground'); if (j < 1.5) return; s.J = Math.max(s.J || 0, j);
  pow.copy(Z).addScaledVector(F, .45).normalize(); if (B.dir.lengthSq() > .1) { B.dir.normalize(); if (B.dir.dot(pow) < 0) B.dir.negate(); if (B.dir.dot(pow) > .25) pow.lerp(B.dir, .5).normalize(); } thump(at, e.kind, B.on && !B.on.p ? 'glass' : madeOf(t, B.col, at), B.soft ? clamp(.25 + M.dmg * (s.i === 2 ? 1.35 : 1) / 60) : Math.min(power, .3 + M.dmg / 60), s.i === 2); loud(at, clamp(.12 + power * .4 + (M.snd === 'gong' ? .35 : 0)), p);
  if (t) { e.struck = !t.eye && !B.soft; e.hitAt = at; e.hitOn = B.on || null; emit('hit', t, B.dmg ?? worth(j), pow.clone(), p, e, j); e.hitAt = e.hitOn = null; e.struck = false; } emit('blow', p, e, t, j);
  e.state.wear = clamp(e.state.wear + M.wear / LASTS * clamp(j / 35, .2, 2.2) * (hard ? 1.4 : 1) + (hard && j * 60 > M.snap ? .9 / LASTS : 0) + (B.on?.own && CARRIED[e.kind] || 0)); touch(e); if (hard && j > 12 && p === G.me) { sw.back = true; G.swingStop(.03 + M.heavy * .05); G.combat?.jolt(.6 + power * .5 + M.heavy * .6, (Math.random() - .5) * (.4 + M.heavy)); } if (hard && !t?.ape) s.stop = true;
  if (e.state.wear >= 1) { snd('snap', e.p); p.swing = null; if (e.kind === 'stiffish') { p.held = null; e.holder = null; remove(e); } else shatter(e, pow.clone()); }
}
const ARM = M => .2 + clamp(.62 - M.reach, 0, .34);                  // with something short you stretch further
/* A swing: up in a fifth of its time, through by the half, the rest is coming back. It lands at LANDS, whatever the click before it was; the next one may start at AGAIN.
   Three in a row: from the right, from the left, down on the head (slower to forgive, a third harder). */
const UPTO = .2, THRU = .5, LANDS = .33, AGAIN = .74, WAYS = [[-.9, -.45], [.93, -.3], [-.16, -1]], long = M => .24 + M.time * .85, bend = k => k < UPTO ? lerp(.3, -1.5, smooth(0, UPTO, k)) : lerp(-1.5, 1.15, clamp((k - UPTO) / (THRU - UPTO)) ** 1.4);
const carOf = e => e.mount && get(e.mount.to) || e, aimed = (p, M, skip) => { const r = M.reach + 1.4, on = see(p.eye, p.dir, r, { skip }); if (!on) return null; const t = Math.min(on.t, on.panes[0]?.t ?? 1e9), h = G.phys.castRay(new G.R.Ray(p.eye, p.dir), t, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.ITEM | LAYER.PART), undefined, get(p.held)?.body || undefined, c => !c.isSensor() && !skinned(c.parent()?.userData) && c.parent()?.userData?.id !== skip); return h ? null : on; };
// what stands in front of somebody who swings: ground, a wall, a thing. Your own car does not count
const before = (p, e, d) => { const own = p.seat?.to; return G.phys.castRay(new G.R.Ray(p.eye, d), e.def.melee.reach + 1.4, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART), undefined, e.body, c => !c.isSensor() && (own === undefined || c.parent()?.userData?.id !== own) /* ground and walls have no id either */); };
function strikes(e, p, s) {                                           // the moment it lands: everybody in front of you, or else the thing you look at. The first two blows keep them there, the third sends them off
  const M = e.def.melee, last = s.i === 2, mul = last ? 1.35 : 1, d = s.d, l = G.combat.targets(p, d, M.reach + 1.15, last ? .86 : .7, last ? 1 : M.heavy > .5 ? 3 : 2); s.done = true;
  for (const t of l) { if (s.hits.has(t.e)) continue; const look = p.look; p.look = { e: t.e, p: t.at }; land(e, p, s, { other: t.e, J: M.dmg * 1.1 * mul, dmg: M.dmg * mul, dir: V().copy(d), at: t.at, soft: true }); p.look = look; if (e.gone || !p.swing) return; G.combat.fling(t.e, d, last ? 2 + M.knock * .35 : .6 + M.knock * .13); } if (l.length) return;
  const own = p.seat?.to, on = aimed(p, M, own); if (on) { const car = on.car || on.own || carOf(on.panes[0].own); land(e, p, s, { other: on.own?.mount || !on.own ? car : on.own, J: M.dmg * mul, dir: V().copy(d), at: on.p || on.panes[0].p, soft: true, on }); s.car = car; return; }       // the crosshair says where on the car it lands, the weapon only when
  const only = s.blows.size && [...s.blows.values()].every(b => !b.other || b.other.def.fixed); if (s.blows.size && !only) return; const h = before(p, e, d); if (only) { const b = h && s.blows.get(h.collider.parent()?.userData || 'ground'); if (b) { b.J = Math.max(b.J, M.dmg * mul * .6); b.col = h.collider; b.at ||= V().copy(p.eye).addScaledVector(d, h.timeOfImpact); } return; }      /* it only grazed the ground or a wall: still a blow */ if (h) land(e, p, s, { other: h.collider.parent()?.userData || null, col: h.collider, J: M.dmg * mul, dir: V().copy(d), at: V().copy(p.eye).addScaledVector(d, h.timeOfImpact), soft: true });
}
function swing(p, e) {
  const s = p.swing, M = e.def.melee, seat = p.seat && get(p.seat.to), base = seat?.body ? seat.body.linvel() : p.vel;
  s.t += STEP; const k = clamp(s.t / s.T), [x, y] = WAYS[s.i]; if (k < .62) { arc(p, bend(k), x, y, ARM(M)); if (!s.stop) drive(e, base, .62, 1); } Y.set(0, 1, 0).applyQuaternion(e.q); s.tip.copy(e.p).addScaledVector(Y, M.reach); s.was = true;
  if (k >= LANDS && !s.done) { strikes(e, p, s); if (e.gone || !p.swing) { p.swing = null; return; } }
  if (s.done) for (const [key, B] of s.blows) { if (s.hits.has(key) || s.car && (key === s.car || key?.mount?.to === s.car.id)) continue; if (++B.n > 3 || k > .6) { if (key.sag || key.ape) { B.dmg = Math.max(worth(B.J), M.dmg * .6); B.J = Math.max(B.J, B.dmg); } land(e, p, s, B); if (e.gone || !p.swing) { p.swing = null; return; } } }
  if (s.next && k >= AGAIN) { const a = s.next; p.swing = null; return begin(e, p, a); } if (k >= 1) p.swing = null;
}
function begin(e, p, a) { const M = e.def.melee, d = V(...a.d).normalize(); p.swing = { t: 0, T: long(M), i: a.i, d, hits: new Set(), blows: new Map(), tip: V(), done: false }; need(p, 'rest', -.14 - M.heavy * .25); snd(M.heavy > .5 ? 'whooshHeavy' : 'whoosh', p.eye, .8, 1.2 - M.heavy * .4); emit('swing', p); }
function fight(e, id, p, a) {
  if (id !== 'swing') return false; if (e.holder !== p.id || p.dead || p.limp || !a || !(a.i >= 0 && a.i < 3) || !Array.isArray(a.d) || a.d.length !== 3 || !a.d.every(Number.isFinite) || Math.hypot(...a.d) < .3) return true; a = { i: a.i | 0, d: a.d }; if (p.swing) { if (p.swing.t / p.swing.T >= AGAIN) begin(e, p, a); else p.swing.next = a; } else begin(e, p, a); return true;
}
/* What you see of your own swing does not wait for physics or the host: the picture of the weapon follows the arc from the very frame of the click, then settles back onto the real one. */
const eyes = { dir: V(), camq: new T.Quaternion(), eye: V() }, sw = { e: null, t: 9, T: 1, i: 2, last: -9, hold: 0, want: 0, p: V(), q: new T.Quaternion(), bp: V(), bq: new T.Quaternion(), back: false }, iq = new T.Quaternion();
const relative = (m, P0, Q0) => { iq.copy(G.camera.quaternion).invert(); P0.copy(m.position).sub(G.camera.position).applyQuaternion(iq); Q0.copy(iq).multiply(m.quaternion); };
function click(p, e) {
  const M = e.def.melee; sw.i = sw.e === e && G.time - sw.last < sw.T + .45 ? (sw.i + 1) % 3 : 0; relative(e.mesh, sw.p, sw.q); Object.assign(sw, { e, t: 0, T: long(M), last: G.time, hold: 0, want: 0, back: false }); act(e, 'swing', { i: sw.i, d: p.dir.toArray().map(k => +k.toFixed(4)) }); G.combat?.jolt(.15 + M.heavy * .35, -WAYS[sw.i][0] * (.12 + M.heavy * .3));
  if (!p.seat && p.grounded) { const t = G.combat.targets(p, p.dir, M.reach + 2.4, .8, 1)[0]; if (t && t.far > M.reach + .25) { v.copy(t.at).sub(p.eye).setY(0).normalize(); p.vel.addScaledVector(v, 2.6); } }      // the step into it
}
G.swingStop = s => { if (sw.t < sw.T) sw.hold = Math.max(sw.hold, s); }; G.swingAt = () => sw.i;
system({ name: 'swingView', order: 71, frame(dt) {
  const e = sw.e, p = G.me; if (!e || sw.t >= sw.T || e.gone || p?.held !== e.id || G.view || p.dead) { if (sw.t < sw.T && p?.held !== e?.id) sw.t = 9; else if (sw.t < sw.T) sw.t += dt; return; } if (sw.hold > 0) sw.hold -= dt; else { const was = sw.t / sw.T; sw.t += dt; if (was < LANDS && sw.t / sw.T >= LANDS) G.combat.foresee(e.def.melee.reach + 1.15, sw.i === 2 ? .86 : .7, e); if (!G.host && was < LANDS && sw.t / sw.T >= LANDS && !G.combat.targets(p, p.dir, e.def.melee.reach + 1.15, .7, 1).length) { const M = e.def.melee, on = aimed(p, M, p.seat?.to); if (on) { const at = on.p || on.panes[0].p; if (!on.panes.length) guess(on, SCUFF, .04 + .035 * M.heavy, null); thump(at, e.kind, on.panes.length ? 'glass' : 'metal', .25 + M.dmg / 60, sw.i === 2); sw.back = true; G.swingStop(.03 + M.heavy * .05); G.combat.jolt(.8 + M.heavy * .5, 0); } else { const h = before(p, e, p.dir), t = h?.collider.parent()?.userData; if (h && (!t || t.def.fixed)) { thump(V().copy(p.eye).addScaledVector(p.dir, h.timeOfImpact), e.kind, madeOf(t, h.collider, V().copy(p.eye).addScaledVector(p.dir, h.timeOfImpact)), .25 + M.dmg / 60, sw.i === 2); sw.back = true; G.swingStop(.03 + M.heavy * .05); G.combat.jolt(.6 + M.heavy * .6, 0); } } } } const k = clamp(sw.t / sw.T), c = G.camera, M = e.def.melee, m = e.mesh;
  eyes.camq.copy(c.quaternion); eyes.eye.copy(c.position); eyes.dir.set(0, 0, -1).applyQuaternion(c.quaternion); const [x, y] = WAYS[sw.i], end = .56;
  if (k < end && !sw.back) { if (k < UPTO) { arc(eyes, -1.5, x, y, ARM(M)); const u = smooth(0, UPTO, k); v.copy(sw.p).applyQuaternion(c.quaternion).add(c.position); q.copy(c.quaternion).multiply(sw.q); m.position.copy(v).lerp(tp, u); m.quaternion.copy(q).slerp(tq, u); } else { arc(eyes, bend(k), x, y, ARM(M)); m.position.copy(tp); m.quaternion.copy(tq); } relative(m, sw.bp, sw.bq); sw.bk = k; }
  else { sw.back = true; const u = smooth(sw.bk, 1, k); v.copy(sw.bp).applyQuaternion(c.quaternion).add(c.position); q.copy(c.quaternion).multiply(sw.bq); m.position.lerp(v, 1 - u); m.quaternion.slerp(q, 1 - u); }
} });

/* ================================ round enough: axle along x. Any hub takes them, these numbers are the whole difference ================================ */
const ROUND = {                                                       // r, w, grip, bounce, lumps, hp, kg, sound
  tabletop: [.36, .05, .5, .1, .02, .5, 9, 'wood'], potlid: [.3, .05, .22, .15, .03, .3, 1.6, 'gong'], cheesewheel: [.27, .15, .72, .3, .06, .22, 14, 'soft'], bassdrum: [.31, .34, .45, .9, .05, .25, 6, 'drum'], manhole: [.32, .05, .3, 0, .01, 1, 42, 'metal'], dartdisc: [.24, .06, .55, .2, .02, .3, 4, 'wood'],
  cablereel: [.34, .29, .58, .15, .04, .7, 15, 'wood'], skydish: [.33, .1, .25, .3, .28, .35, 5, 'hollow'], grindstone: [.32, .13, .66, 0, .03, .95, 48, 'stone'], pouffe: [.3, .28, .8, .85, .22, .3, 5, 'soft'], stationclock: [.29, .09, .35, .1, .02, .3, 8, 'metal'], roundsign: [.3, .03, .28, .05, .02, .55, 3.5, 'metal'],
  bikewheel: [.33, .04, .7, .35, .03, .35, 1.8, 'metal'], pizzawheel: [.25, .04, .6, .1, .14, .12, 1.4, 'soft'], watermelon: [.2, .4, .5, .2, .3, .1, 7, 'soft'], lifering: [.32, .15, .85, .7, .06, .4, 2.5, 'soft'], logslice: [.31, .15, .55, .05, .15, .75, 17, 'wood'], gong: [.33, .06, .2, .1, .03, .7, 9, 'gong'], hugecog: [.33, .1, 1.05, 0, .3, 1, 34, 'metal'], silverplatter: [.26, .03, .15, .1, .02, .3, 1.5, 'gong'],
};
const TREATS = { cheesewheel: [12, 9, -2, 0, 5, 200], pizzawheel: [8, 8, -1, 0, 4, 45], watermelon: [9, 3, 9, 0, 3, 70] };
for (const k in ROUND) { const [r, w0, grip, bounce, lumps, hp, mass, sound] = ROUND[k], t = TREATS[k]; item(k, mass, 'round ' + (t ? 'food' : 'junk'), sound, k === 'silverplatter' ? 45 : 5 + mass * .4, { round: { r, w: w0, grip, bounce, lumps, hp }, pose: [0, (k === 'pizzawheel' ? -PI : PI) / 2 - .25, 0], ...(sound === 'gong' || sound === 'drum' ? { ring: sound } : {}), ...(t ? { bites: t[0], gives: { food: t[1], water: t[2], rest: t[3], poop: t[4] }, rot: t[5] } : {}) }); }

/* ================================ junk, toys and noise ================================ */
const junk = (k, mass, sound, worth, o) => item(k, mass, 'junk', sound, worth, o), toy = (k, mass, sound, worth, play, o) => item(k, mass, 'junk toy', sound, worth, { play, ...o });
const hurl = () => [{ id: 'hurl', key: 'Mouse0', icon: 'hand', text: 'Throw', run() { const p = G.me; G.host ? G.hurl(p) : emit('ask', { id: 'throw' }); } }];
const toot = (n, k) => (e, p) => { snd(n, e.p); if (k) loud(e.p, k, p); };
junk('toaster', 1.8, 'metal', 7); junk('iron', 1.6, 'metal', 6); junk('vase', 1.2, 'glass', 12, { frag: 4 }); junk('book', .6, 'soft', 5); junk('emptytin', .06, 'metal', 1); junk('trophy', 1.4, 'metal', 16); junk('birdcage', 1.6, 'hollow', 11); item('hairdryer', .7, 'junk', 'plastic', 6, { toggle: 1, icon: 'spark', state: { on: 0 } }); junk('mop', 1.1, 'wood', 4);
junk('cactuspot', 1.7, 'glass', 6, { frag: 6 }); junk('painting', 1.5, 'wood', 15); junk('plank', 2.2, 'wood', 2); junk('scrapplate', 3, 'metal', 6); junk('brick', 2.8, 'stone', 1); junk('roadcone', 1.8, 'plastic', 4); junk('boot', .9, 'soft', 3);
item('wirecoil', 2.2, 'junk loot', 'metal', 24); item('goldbrick', 6, 'junk loot', 'metal', 60); item('oddcube', .9, 'junk loot', 'metal', 90);
toy('typewriter', 5, 'metal', 18, toot('clack', .1)); toy('dialphone', 1.4, 'plastic', 10, toot('dialtone', .1)); toy('globe', 1.3, 'plastic', 12, toot('spin', 0));
toy('alarmclock', .5, 'metal', 8, (e, p, s) => { s.ring = 12; snd('windup', e.p); }, { icon: 'turn', state: { ring: 0 } });   // throw it, walk the other way
toy('duck', .15, 'rubber', 6, toot('squeak', .3)); junk('bouncer', .2, 'rubber', 4, { uses: hurl }); toy('rudecushion', .2, 'rubber', 5, toot('parp', .4)); toy('maraca', .2, 'plastic', 5, toot('maraca', .25)); toy('snowglobe', .6, 'glass', 11, toot('tinkle', .05), { frag: 5 }); toy('fuzzydice', .15, 'soft', 6, toot('fwip', 0)); junk('paperplane', .02, 'soft', 1, { glide: 1, uses: hurl }); junk('skittle', .9, 'wood', 3);
toy('airhorn', .4, 'metal', 13, (e, p, s) => { if (s.left > 0) { s.left--; snd('airhorn', e.p); loud(e.p, 1, p); } else snd('pfft', e.p, .5); }, { state: { left: 12 } }); toy('tinbeetle', .3, 'metal', 14, (e, p, s) => { s.wind = Math.min(1, s.wind + .25); snd('windup', e.p); }, { icon: 'turn', state: { wind: 0 } });
item('gasbottle', 13, 'junk pressure', 'metal', 24, { boom: 1, jet: 520, valve: 1900, lasts: 4.6, foam: '#dfe6e4', hold: 1, state: { gas: 1, jet: 0 } });
item('puffer', 6, 'tool pressure', 'metal', 19, { jet: 300, valve: 1300, lasts: 5.5, foam: '#f6f8f4', trigger: 1, hold: .85, pose: [.05, 0, 0], state: { gas: 1, jet: 0, spray: 0 }, uses: () => none, act: (e, id, p, arg) => G.breaks?.spray(e, id, p, arg) });
junk('poopswirl', .3, 'squish', 0, { price: 0, frag: 0 });          // needs.js makes them, flies and Sags appreciate them
// One shot, one friend. death.js decides what it does; state.used is all that is left afterwards
item('serum', .35, 'serum medical', 'glass', 130, { frag: 6.2, pose: [.1, -.12, 0], hold: .62, state: { used: 0 } });
/* furniture: the seat's `at` is where your eyes end up */
const sit = (y, z = 0) => ({ seats: () => [{ at: [0, y, z], out: [0, .4, .85] }] });
junk('stool', 3.5, 'wood', 8, sit(.98)); junk('lawnchair', 3.5, 'metal', 10, sit(.72, -.05)); junk('armchair', 24, 'soft', 20, sit(.86, .02)); junk('toilet', 26, 'stone', 14, { ...sit(.84, .08), frag: 9 }); junk('cafetable', 11, 'wood', 12); junk('parasol', 6, 'wood', 9, { hold: 1 });
item('floorlamp', 7, 'junk light', 'metal', 12, { toggle: 1, beam: 'point', state: { on: 0 } }); item('heater', 5, 'junk light', 'metal', 9, { toggle: 1, icon: 'spark', beam: 'point', dim: .35, state: { on: 0 } }); item('tv', 14, 'junk light', 'glass', 16, { toggle: 1, icon: 'spark', beam: 'point', dim: .25, state: { on: 0 } }); item('fan', 3, 'junk', 'metal', 9, { toggle: 1, icon: 'spark', state: { on: 0 } });

/* ================================ boxes with something in them. Five walls and a lid that is only solid while it is shut ================================ */
const walls = (W, h, d, t, side) => [{ w: W, h: t, d, at: [0, -h / 2 + t / 2, 0] }, { w: t, h, d, at: [-W / 2 + t / 2, 0, 0] }, { w: t, h, d, at: [W / 2 - t / 2, 0, 0] }, { w: W, h, d: t, at: [0, 0, -d / 2 + t / 2] }, side === 'top' ? { w: W, h, d: t, at: [0, 0, d / 2 - t / 2] } : { w: W, h: t, d, at: [0, h / 2 - t / 2, 0] }, side === 'top' ? { w: W, h: t, d, at: [0, h / 2, 0] } : { w: W, h, d: t, at: [0, 0, d / 2] }].map(s => ({ t: 'box', ...s }));
const BOX = {                                                         // width, height, depth, wall, opens at, kg, table, how many, seconds to open, hits it takes (0: any amount), sound
  crate: [.72, .52, .52, .03, 'top', 16, 'junk', [2, 4], .8, 45, 'wood'], cardbox: [.46, .35, .36, .02, 'top', 3, 'junk', [1, 3], .4, 15, 'soft'], fridge: [.62, 1.48, .6, .05, 'front', 52, 'kitchen', [2, 5], .5, 0, 'metal'], locker: [.5, 1.78, .46, .03, 'front', 36, 'workshop', [1, 4], .5, 0, 'metal'],
  toolchest: [.66, .36, .36, .03, 'top', 18, 'workshop', [2, 4], .5, 0, 'metal'], coolbox: [.58, .4, .37, .035, 'top', 6, 'kitchen', [2, 4], .4, 0, 'plastic'], suitcase: [.61, .2, .43, .015, 'top', 7, 'junk', [2, 4], .5, 60, 'soft'], strongbox: [.42, .44, .42, .03, 'front', 40, 'rare', [2, 3], 2.6, 130, 'metal'],
};
for (const k in BOX) {
  const [W, h, d, t, side, mass, table, n, secs, hp, sound] = BOX[k]; item(k, mass, mass > 34 ? 'junk box nograb' : 'junk box', sound, mass * .5, { spawned: e => lid(e), shape: () => walls(W, h, d, t, side), dims: [W, h, d], side, table, n, hp, paper: k === 'cardbox', pose: undefined, hold: 1.35, spin: .8, state: { open: 0, done: 0 },
    actions(e, p, held) { if (e.kind === 'strongbox' && !e.state.done && held?.kind !== 'prybar') return [{ id: 'rattle', icon: 'open' }]; return e.state.open ? held ? [] : [{ id: 'shut', icon: 'open' }] : [{ id: 'open', icon: 'open', hold: e.state.done ? .2 : secs }]; },
    act(e, id, p) { const s = e.state; if (id === 'rattle') { s.n = (s.n || 0) + 1; touch(e); snd('locked', e.p); loud(e.p, .2, p); } else if (id === 'shut') { s.open = 0; touch(e); snd('lidShut', e.p); } else if (id === 'open' && !s.open) { s.open = 1; touch(e); snd(e.kind === 'strongbox' ? 'pry' : side === 'top' ? 'lidOpen' : 'doorCreak', e.p); lid(e); if (!s.done) { s.done = 1; stock(e); } } } });
}
const lid = e => e.body?.collider(5)?.setEnabled(!e.state.open);
function stock(e, wild = 0) {                                         // the contents exist from the moment you look inside
  const s = e.state, [W, h, d] = e.def.dims, r = rng(hash(e.id, 31, G.seed) * 1e9), n = e.def.n[0] + Math.floor(r() * (e.def.n[1] - e.def.n[0] + 1)), front = e.def.side === 'front', out = V(0, 0, front ? 1 : 0).applyQuaternion(e.q), l = e.body?.linvel() || { x: 0, y: 0, z: 0 };
  for (let i = 0; i < n; i++) { const at = V((r() - .5) * W * .35, front ? lerp(-h * .36, h * .3, (i + .5) / n) : -h * .1 + i * .13, front ? d * .1 : (r() - .5) * d * .3).applyQuaternion(e.q).add(e.p), got = G.loot(s.table || e.def.table, at, r, { small: Math.min(W, d) * 1.15, exact: true }); for (const g of got) g.body?.setLinvel({ x: l.x + out.x * (.7 + r()) + wild * (r() - .5) * 4, y: l.y + wild * 2 + (front ? .3 : .6), z: l.z + out.z * (.7 + r()) + wild * (r() - .5) * 4 }, true); }
}
const shatter = (e, dir) => G.breaks ? G.breaks.burst(e, dir) : remove(e);         // breaks.js decides what is left of it
on('hit', (e, dmg) => { if (G.host && e?.def?.mine && !e.gone && e.def.ring) { snd(e.def.ring, e.p, 1); loud(e.p, .9, null); } });

/* ================================ anything in the air is a weapon: mass times speed ================================ */
const flying = new Map(), track = (e, by) => { if (G.host && e?.body) flying.set(e.id, { e, by, t: 0, v: V().copy(e.body.linvel()), seen: new Set(), n: 0 }); }, idle = p => { p.pouring = false; p.swing = p.wind = null; };
on('throw', (p, e) => { if (!p) return; idle(p); if (!G.host || !e?.body) return; const l = e.body.linvel(), n = Math.hypot(l.x, l.y, l.z), top = e.def.glide ? 8 : 15; if (n > top) e.body.setLinvel({ x: l.x * top / n, y: l.y * top / n, z: l.z * top / n }, true); if (e.def.glide) e.body.setGravityScale(.12, true); else e.body.setAngvel({ x: hash(e.id, 1) * 8 - 4, y: hash(e.id, 2) * 8 - 4, z: hash(e.id, 3) * 8 - 4 }, true); track(e, p); snd('toss', p.eye, .4); });
on('drop', (p, e) => { idle(p); track(e, null); }); on('unmount', e => track(e, null));
on('grab', (p, e) => { flying.delete(e.id); idle(p); p.tilt = 0; p.turned = false; p.chew = null; if (p === G.me) p.mouseWait = true; if (e.def.glide) e.body?.setGravityScale(1, true); });
// it breaks on what it hits, before the hit is told: a car still gets its dent
on('broke', e => { const f = flying.get(e.id), n = f?.v.length(); if (!f?.by || f.n || n < 4) return; const d = V().copy(f.v).divideScalar(n), h = G.phys.castRay(new G.R.Ray(V().copy(e.p).addScaledVector(d, -.3), d), 1.8, true, undefined, layers(0xffff, LAYER.CAR | LAYER.PART)), o = h?.collider.parent()?.userData; if (!o || o.gone) return; e.hitAt = V().copy(e.p).addScaledVector(d, h.timeOfImpact - .3); emit('hit', o, clamp(e.def.mass * n * .7, .5, 80), d, f.by, e); e.hitAt = null; });
function flight() {
  for (const [id, f] of flying) {
    const e = f.e, b = e.body; if (e.gone || e.mount || e.holder || !b) { flying.delete(id); continue; } f.t += STEP; const sp = f.v.length(), met = []; let end = f.t > 6;
    if (sp > 1.4) for (let i = 0; i < b.numColliders(); i++) { const mineC = b.collider(i); G.phys.contactPairsWith(mineC, c => { const o = c.parent()?.userData || null; if (o === e || f.seen.has(o || 'ground')) return; let real = false; G.phys.contactPair(mineC, c, m => { if (m.numContacts() > 0) real = true; }); if (real) { f.seen.add(o || 'ground'); met.push(o); } }); }   // collect first: the world must not change inside the query
    for (const o of met) {
      if (e.gone) break; f.n++; const rel = o?.body && !o.gone && !o.def.fixed ? pow.copy(f.v).sub(v.copy(o.body.linvel())).length() : sp, m = b.mass(), hit = m * rel;
      if (hit > 3) loud(e.p, clamp(hit / 45, .08, .9), f.by); if (e.def.ring && rel > 2) snd(e.def.ring, e.p, clamp(rel / 8)); if (e.kind === 'rudecushion') { snd('parp', e.p); loud(e.p, .4, f.by); } if (e.def.glide) b.setGravityScale(1, true);
      if (f.by && o && !o.gone && rel > 2 && f.n < 5) emit('hit', o, clamp(hit * (f.n > 1 ? .5 : 1), .5, 95), f.v.clone().normalize(), f.by, (e.struck = true, e));
    }
    if (!e.gone) { f.v.copy(b.linvel()); if (e.def.glide && f.n === 0 && f.v.lengthSq() > .5) { q.setFromUnitVectors(v.set(0, 0, -1), w.copy(f.v).normalize()); b.setRotation(q, true); b.setAngvel({ x: 0, y: 0, z: 0 }, true); b.setLinvel({ x: f.v.x + Math.cos(f.t * 2.3) * .03, y: f.v.y + Math.sin(f.t * 4) * .05, z: f.v.z }, true); } if (f.t > .3 && f.v.lengthSq() < .3) end = true; } if (end || e.gone) flying.delete(id);
  }
}

/* ================================ hands: before the player's own system, so the mouse is still fresh ================================ */
const mv = V(), hand = { e: null, on: false, t: 0, sent: 0, x: -.8, y: -.6 };
system({ name: 'itemHands', order: 5,
  frame(dt) {
    const p = G.me; if (!p) return; 
    if (nope.t < .55) { nope.t += dt; p.yaw += Math.cos(nope.t * 23) * dt * 2.2 * (1 - nope.t / .55); }
    const e = get(p.held), h = hand, held = input.held('Mouse0') && !input.owner; if (!input.held('Mouse0')) p.mouseWait = false; if (input.held('KeyR')) p.turned = true;
    const kd = Math.exp(-dt * 9); mv.x = mv.x * kd + input.dx; mv.y = mv.y * kd - input.dy; const sp = Math.hypot(mv.x, mv.y); if (h.e && (h.e !== e || e.gone)) { h.e = null; h.on = false; }
    if (e?.def.melee) {
      if (input.pressed('Mouse0') && !input.owner && !p.mouseWait) sw.want = .4; sw.want -= dt; if ((sw.want > 0 || held && !p.mouseWait) && !p.limp && !p.dead && (sw.e !== e || sw.t >= sw.T * AGAIN)) click(p, e);      // a click during a swing is kept, a held button goes on swinging
    } else if (e?.def.cap) { if (input.pressed('Mouse0') && !input.owner) { h.e = e; h.on = true; act(e, 'pour', 1); } else if (h.on && !held) { h.on = false; act(e, 'pour', 0); } }
    const chew = e?.def.bites && !p.mouseWait && !e.def.melee && (held || input.held('KeyE')) && !input.owner; if (chew || p.chew) { p.chew ??= p.grip.dist; p.grip.dist = damp(p.grip.dist, chew ? .42 : p.chew, 9, dt); if (!chew && (!e || Math.abs(p.grip.dist - p.chew) < .02)) p.chew = null; }
  } });

const upright = new T.Quaternion(); let beat = 0;
system({ name: 'items', order: 9,
  init() { stage(); },
  fixed() {
    if (!G.host) return;
    for (const p of G.players.values()) { const e = get(p.held); if (p.rest > 0) p.rest -= STEP; if (!e?.def.cap || !p.camq) continue; p.tilt = clamp((p.tilt || 0) + (p.pouring && !p.shutCap ? .85 : -2.4) * STEP); if (p.turned && !p.pouring) continue;       // cans stay upright in the hand however you look, until you tip them
      eu.set(-smooth(0, 1, p.tilt) * 2.05, Math.atan2(p.dir.x, p.dir.z) + PI, 0); upright.setFromEuler(eu); p.grip.q.copy(p.camq).invert().multiply(upright); }
    const tick = ++beat % 60 === 0; for (const e of mine) { if (e.def.cap && !e.mount && (e.holder || e.def.open || e.state.pouring)) pouring(e); else if (e.mount && e.state.pouring) { e.state.pouring = e.fed = 0; if (e.stream) e.stream.rate = 0; touch(e); }      // put away or tied down while it ran: else the stream hangs in the air for good
      if (tick) { slow(e); if (e.def.cap && e.body) weigh(e); } if (e.state.wind > 0 && !e.holder && !e.mount && e.body) crawl(e); }
  },
  after() { if (G.host) flight(); } });
system({ name: 'itemSwing', order: 12, fixed() { if (G.host) for (const p of G.players.values()) if (p.swing) { const e = get(p.held); if (e?.body && e.def.melee && p.camq) swing(p, e); else p.swing = null; } } });
function slow(e) {                                                    // once a second
  const s = e.state, d = e.def; if (d.rot) { const a = stale(e), hot = clamp(((G.weather?.temp ?? 20) - 5) / 20, .3, 2); s.fresh = Math.max(0, s.fresh - hot / (d.rot * 60)); if (stale(e) !== a) touch(e); }
  if (d.drain && s.on) { s.charge = Math.max(0, s.charge - d.drain); if (!s.charge) { s.on = 0; touch(e); } } if (s.ring > 0) { s.ring--; if (s.ring <= 4) { snd('alarm', e.p); loud(e.p, 1, null); e.body?.applyImpulse({ x: 0, y: .6, z: 0 }, true); s.n = (s.n || 0) + 1; } touch(e); }
}
function crawl(e) { const s = e.state, b = e.body, l = b.linvel(); s.wind = Math.max(0, s.wind - STEP / 14); if (!s.wind) touch(e); w.copy(UP).applyQuaternion(e.q); if (w.y < .4) { if (beat % 45 === 0) { b.applyImpulse({ x: 0, y: .5, z: 0 }, true); b.applyTorqueImpulse({ x: .004, y: 0, z: .006 }, true); } return; } v.set(0, 0, 1).applyQuaternion(e.q); if (Math.hypot(l.x, l.z) < .9) b.applyImpulse({ x: v.x * .02, y: .004, z: v.z * .02 }, true); b.setAngvel({ x: 0, y: Math.sin(G.time * 1.7 + e.id) * 2.2, z: 0 }, true); }

/* ================================ what everybody sees, guests included: only from state ================================ */
on('spawn', e => { if (e.def.mine) mine.add(e); }); on('remove', e => { mine.delete(e); flying.delete(e.id); });
const SOFT = new Set(['duck', 'rudecushion', 'bouncer', 'sponge', 'pouffe']), SHAKEN = new Set(['maraca', 'snowglobe', 'fuzzydice', 'alarmclock', 'typewriter']);
function blot() { const g = new T.CircleGeometry(1, 40), P = g.attributes.position; for (let i = 1; i < P.count; i++) { const a = (i - 1) / 40 * PI * 2, k = .86 + .08 * Math.sin(a * 2 + 1) + .07 * Math.sin(a * 3 + 4) + .04 * Math.sin(a * 7); P.setXY(i, P.getX(i) * k, P.getY(i) * k); } return g.rotateX(-PI / 2); }      // the outline of something spilled, not of a coin
const DROPS = 200, drops = new T.InstancedMesh(new T.SphereGeometry(1, 7, 5), new T.MeshStandardMaterial({ roughness: .2 }), DROPS), POOLS = 48, pools = new T.InstancedMesh(blot(), new T.MeshStandardMaterial({ roughness: .12, transparent: true, opacity: .8, polygonOffset: true, polygonOffsetFactor: -2 }), POOLS), wet = Array.from({ length: POOLS }, () => ({ p: V(), n: V(0, 1, 0), q: new T.Quaternion(), r: 0, ok: 0, miss: 0, t: 99 })), bits = Array.from({ length: 40 }, () => ({ p: V(), v: V(), t: 9, c: 0 }));
let nextPool = 0, looked = 0, spotL, pointL, pipe = null, pipeAt = null; const s3 = V(), zero = new T.Matrix4().makeScale(0, 0, 0), white = new T.Color('#fff');
function stage() { for (const m of [drops, pools]) { m.frustumCulled = false; m.receiveShadow = true; for (let i = 0; i < m.count; i++) { m.setMatrixAt(i, zero); m.setColorAt(i, white); } G.scene.add(m); } pools.renderOrder = 1; pools.userData.land = true; spotL = new T.SpotLight('#fff0cc', 0, 46, .36, .55, 1.3); G.scene.add(spotL, spotL.target); pointL = new T.PointLight('#ffc27a', 0, 13, 1.5); G.scene.add(pointL); }
function burst(p, c) { let n = 0; for (const b of bits) if (b.t > 1.2 && n++ < 14) { b.p.copy(p); b.v.set(Math.random() - .5, Math.random() * .9, Math.random() - .5).multiplyScalar(5); b.t = 0; b.c = c; } }
// A puddle lies on a floor that stays: the ground, a building, fixed furniture. What runs over a car, an engine or down a wall drips off it, and a can that leaks in somebody's hand drips onto whatever floor is below.
const DOWN = V(0, -1, 0), still = c => { const e = c.parent()?.userData; return !c.isSensor() && (!e || !!e.def?.fixed); };
const floorAt = (p, d, far) => G.phys.castRayAndGetNormal(new G.R.Ray(p, d), far, true, undefined, layers(0xffff, LAYER.GROUND), undefined, undefined, still);
function puddle(from, c, dt, rate) {                                  // from: where it drips, anywhere above the floor
  const at = V().copy(from), up = V(0, 1, 0); at.y += .1; const h = floorAt(at, DOWN, 4.1); if (h) { at.y -= h.timeOfImpact; up.set(h.normal.x, h.normal.y, h.normal.z); if (up.y < .3) return; } else { const y = G.height(at.x + G.origin.x, at.z + G.origin.z); if (!(at.y - y < 4.1 && at.y - y > -.3)) return; at.y = y; }
  let b = null; for (const k of wet) if (k.t < 40 && k.p.distanceToSquared(at) < .09) { b = k; break; } if (!b) { nextPool = (nextPool + 1) % POOLS; b = wet[nextPool]; b.p.copy(at); b.n.copy(up); b.q.setFromUnitVectors(UP, up).multiply(q2.setFromAxisAngle(UP, Math.random() * 6.28)); b.r = b.ok = .04; b.miss = 0; pools.setColorAt(nextPool, c); pools.instanceColor.needsUpdate = true; }
  b.t = 0; const r = Math.min(.75, b.r + dt * (.02 + rate * .12) / (b.r + .15) * .4); if (r > b.ok && b.ok < .75) { if (rim(b, b.ok + .08)) b.ok += .08; } b.r = Math.min(r, b.ok);
}
const under = (b, p) => floorAt(p.addScaledVector(b.n, .1), V().copy(b.n).negate(), .22);
const rim = (b, r) => { for (let i = 0; i < 6; i++) if (!under(b, V(Math.cos(i * 1.047) * r, 0, Math.sin(i * 1.047) * r).applyQuaternion(b.q).add(b.p))) return false; return true; };      // is there floor all around? It stops at the edge of a table
function dryUp() { for (let i = 0; i < POOLS; i++) { const b = wet[looked = (looked + 1) % POOLS]; if (b.t >= 46) continue; if (under(b, V().copy(b.p))) b.miss = 0; else if (!b.miss) b.miss = G.time; else if (G.time - b.miss > .4) b.t = 45.999; return; } }      // one a frame: is the floor it lay on gone? Asked again a moment later, because the world may just have been shifted
system({ name: 'itemLooks', order: 60, frame(dt) {
  let n = 0, spot = null, sd = 900, point = null, pd = 700; const cam = G.camera.position;
  for (const e of mine) {
    const s = e.state, r = e.mesh, d = e.def, u = r.userData, a = e.seen ||= {}, st = d.rot ? stale(e) : 0;
    if (a.b !== s.bites || a.on !== (s.on || s.used) || a.l !== sign(s) || a.o !== s.open || a.st !== st || a.v !== s.v) { if (a.v !== undefined) reshape(r, e.kind, opts(e)); if (d.dims) lid(e); if (a.b > s.bites) e.jolt = 1; a.b = s.bites; a.on = s.on || s.used; a.l = sign(s); a.o = s.open; a.st = st; a.v = s.v; }
    if (a.n !== s.n) { if (a.n !== undefined || s.n === 1) { e.jolt = 1; a.turn = 14; } a.n = s.n; } if (u.ball && a.turn > .02) u.ball.rotation.y += a.turn * dt; if (e.jolt > 0) { e.jolt = Math.max(0, e.jolt - dt * 4); const k = Math.sin(e.jolt * 9) * e.jolt; if (SOFT.has(e.kind) || d.dims || d.bites) { const f = k * (d.dims ? .03 : .22); r.scale.set(1 + f * .6, 1 - f, 1 + f * .6); } else if (u.solid && SHAKEN.has(e.kind)) u.solid.rotation.z = Math.sin(e.jolt * 22) * Math.min(1, e.jolt * 1.6) * .4; } if (u.ball && (a.n !== s.n || a.turn > .01)) a.turn = (a.turn || 0) * Math.exp(-dt * .9);
    if (u.level) { const f = clamp(sum(s.tank) / d.cap); if (a.f !== f) { a.f = f; u.level.visible = f > .004; u.level.scale.y = u.h * Math.max(.01, f); u.level.material = inkMat(s.tank); } }
    if (u.cone) u.cone.position.z = (a.z0 ??= u.cone.position.z) + (s.on ? .004 * Math.sin(G.time * 47) * Math.max(0, Math.sin(G.time * 12.6)) ** 3 : 0);      // the speaker works
    if (u.lid) { const k = damp(a.lid ?? (s.open ? 1 : 0), s.open ? 1 : 0, 7, dt); if (k !== a.lid) { a.lid = k; if (d.side === 'top') u.lid.rotation.x = -k * 1.95; else u.lid.rotation.y = -k * 2.05; } }
    if (u.halo) { u.halo.visible = !s.used; const k = 1 + Math.max(0, Math.sin(G.time * 5.2)) ** 6 * .45 + Math.max(0, Math.sin(G.time * 5.2 - .9)) ** 6 * .25; u.halo.scale.setScalar(.42 * k); }   // it has a pulse
    if (u.key && s.wind > 0 && !e.holder) u.key.rotation.y -= dt * 7; if (u.blades) { a.spin = damp(a.spin || 0, s.on ? 26 : 0, 1.5, dt); u.blades.rotation.z += a.spin * dt; } if (s.wear > .3) u.solid.rotation.z = (s.wear - .3) * .22;
    if (s.on && d.beam) { const q0 = r.position.distanceToSquared(cam); if (d.beam === 'spot') { if (q0 < sd) { sd = q0; spot = e; } } else if (q0 < pd) { pd = q0; point = e; } }
    if (s.pouring > 0 && sum(s.tank) > .001 && n < DROPS - 40) { const S = G.host && e.stream ? e.stream : trace(e), c = ink(s.tank); if (!G.host && s.into > 0) ends(S, s.into); const neck = s.into > 0 && s.into < 9 && G.neckNear?.(S.from); if (neck) { const t = Math.max(.07, (S.vel.y + Math.sqrt(S.vel.y ** 2 + 19.6 * Math.max(.02, S.from.y - neck.y))) / 9.8); S.vel.x = (neck.x - S.from.x) / t; S.vel.z = (neck.z - S.from.z) / t; S.t = t; S.to.copy(neck); }      /* what goes into a tank is seen going into the tank */ const fat = .006 + Math.sqrt(s.pouring) * .012, N = 26; for (let i = 0; i < N; i++) { const t = ((i + (G.time * 6 % 1)) / N) * S.t; v.copy(S.from).addScaledVector(S.vel, t); v.y -= 4.9 * t * t; w.copy(S.vel); w.y -= 9.8 * t; const sp = w.length() || 1; q2.setFromUnitVectors(UP, w.multiplyScalar(1 / sp)); s3.set(fat, Math.max(fat * 1.3, sp * S.t / N * .85), fat).multiplyScalar(1 - t * .25); drops.setMatrixAt(n, m4.compose(v, q2, s3)); drops.setColorAt(n++, c); } if (S.t < .75 && !s.into) { const l = Math.hypot(S.vel.x, S.vel.z) || 1; puddle(v.copy(S.to).add(w.set(-S.vel.x / l * .04, 0, -S.vel.z / l * .04)), c, dt, s.pouring); } pipeAt = S.to; if (!pipe) pipe = G.sfx.loop('pour', () => pipeAt); pipe.set({ vol: clamp(.25 + s.pouring * .5), pitch: 1.3 - sum(s.tank) / d.cap * .5 }); }
  }
  if (!n && pipe) { pipe.stop(); pipe = null; }
  for (const b of bits) if (b.t < 1.2) { b.t += dt; b.v.y -= 9.8 * dt; b.p.addScaledVector(b.v, dt); if (n < DROPS) { q2.setFromAxisAngle(UP, b.t * 9); drops.setMatrixAt(n, m4.compose(b.p, q2, s3.set(.02, .006, .014).multiplyScalar(1.2 - b.t))); drops.setColorAt(n++, ca.setHex(b.c)); } }
  const was = drops.was || 0; for (let i = n; i < was; i++) drops.setMatrixAt(i, zero); if (n || was) { drops.instanceMatrix.needsUpdate = true; drops.instanceColor.needsUpdate = true; } drops.was = n;
  dryUp(); let any = false; wet.forEach((b, i) => { if (b.t < 46) { b.t += dt; any = true; const k = b.t > 46 ? 0 : b.r * clamp((46 - b.t) / 20); pools.setMatrixAt(i, m4.compose(v.copy(b.p).addScaledVector(b.n, .008), b.q, s3.set(k, 1, k * .85))); } }); if (any) pools.instanceMatrix.needsUpdate = true;
  spotL.intensity = damp(spotL.intensity, spot ? 60 * (spot.state.charge < .12 ? .35 + Math.random() * .4 : 1) : 0, 20, dt); if (spot) { spot.mesh.getWorldPosition(spotL.position); spot.mesh.getWorldQuaternion(q2); v.set(0, 0, -1).applyQuaternion(q2); spotL.target.position.copy(spotL.position).addScaledVector(v, 5); spotL.position.addScaledVector(v, .1); }
  pointL.intensity = damp(pointL.intensity, point ? 9 * (point.def.dim || 1) * (.92 + Math.sin(G.time * 13) * .05) : 0, 12, dt); if (point) { point.mesh.getWorldPosition(pointL.position); pointL.position.y += .25; pointL.color.set(point.kind === 'tv' ? '#bcd6ff' : '#ffc27a'); }
} });
on('rebase', (dx, dz, k) => { if (!k?.me) for (const l of [wet, bits]) for (const b of l) { b.p.x -= dx; b.p.z -= dz; } for (const e of mine) if (e.stream && !k?.has(e)) for (const n of ['from', 'to']) { e.stream[n].x -= dx; e.stream[n].z -= dz; } });

/* ================================ loot ================================
   Tokens: a kind, 'can:fluid', 'battery', 'part', 'tyre', 'round', 'melee', 'food', 'drink', 'toy', 'tool' (never bodywork tools), 'boost', 'junk', 'spray', 'nothing'. Fuel, oil and batteries dry up with distance. */
const far = () => Math.max(0, ((G.me?.pos.z || 0) + G.origin.z) / 1000);
const TABLES = {
  garage: { ampbox: .8, filmpack: .5, boost: 1.2, welder: 2, helmSport: 1, helmTruck: 1, helmValve: 1.5, polisher: 0.8, wirebrush: 1.8, hammer: 6, gasbottle: 2, puffer: 3, 'can:petrol': 5, 'can:diesel': 3, 'can:oilThin': 4, 'can:oilThick': 3, 'can:coolant': 4, battery: 2.5, tyre: 5, part: 9, round: 4, wrench: 5, screwdriver: 4, jack: 3, patchkit: 4, tyrepump: 3, jumpleads: 3, towrope: 7, ducttape: 4, funnel: 4, bucket: 3, sponge: 4, rag: 3, spray: 3, fusetin: 4, torch: 2, melee: 5, emptytin: 6, scrapplate: 9, brick: 3, roadcone: 3, boot: 2, nothing: 10 },
  workshop: { ampbox: 1.4, boost: 2.6, welder: 4, helmSport: 1, helmTruck: 1.5, helmValve: 2, wirebrush: 2.6, hammer: 7, gasbottle: 2, puffer: 3, wrench: 6, screwdriver: 6, multimeter: 5, grinder: 2.4, polisher: 1.8, spray: 4, ducttape: 6, patchkit: 5, tyrepump: 4, funnel: 4, jumpleads: 4, towrope: 5, fusetin: 6, jack: 3, torch: 4, rag: 3, sponge: 4, 'can:oilThin': 4, 'can:oilThick': 3, 'can:coolant': 3, 'can:acid': 3, drizzler: 3, battery: 2, part: 9, wirecoil: 3, melee: 5, hugecog: 2, scrapplate: 10, nothing: 6 },
  fuel: { boost: 2.6, gasbottle: 4, puffer: 4, 'can:petrol': 9, 'can:diesel': 8, 'can:bio': 6, 'can:oilThin': 5, 'can:oilThick': 4, 'can:coolant': 4, 'can:water': 4, 'can:pee': 1, funnel: 3, bucket: 3, drink: 5, food: 4, rag: 2, towrope: 3, roadcone: 3, emptytin: 6, nothing: 16 },
  kitchen: { gasbottle: 2, food: 34, drink: 14, 'can:water': 5, 'can:bio': 4, panpan: 2, potlid: 2, toaster: 2, looroll: 4, teaglass: 2, teaurn: .7, vase: 1, emptytin: 6, sponge: 3, cheesewheel: 1, pizzawheel: 1.4, watermelon: 1.5, stiffish: 1.6, silverplatter: .3, nothing: 5 },
  roadside: { tv: 1, boost: 0.3, wirebrush: 0.4, spray: 0.5, gasbottle: 1.5, junk: 16, food: 7, drink: 6, 'can:petrol': 1.6, 'can:diesel': 1.2, 'can:water': 3, 'can:pee': 1.5, 'can:oilThick': 1, 'can:coolant': 1, round: 6, tyre: 1.5, part: 2.5, melee: 4, towrope: 4, torch: 1.5, toy: 6, roadcone: 5, brick: 5, plank: 5, scrapplate: 4, crate: 2, suitcase: 3, cardbox: 4, nothing: 14 },
  depot: { snapper: .5, filmpack: 1, boost: 1.4, helmValve: 1.5, helmTruck: 1, wirebrush: 1, gasbottle: 3, puffer: 2, crate: 6, cardbox: 10, wirecoil: 4, ducttape: 5, towrope: 9, spray: 1.6, torch: 3, lantern: 2, multimeter: 3, fusetin: 5, battery: 2, 'can:oilThin': 3, 'can:diesel': 3, 'can:coolant': 3, part: 7, round: 3, toy: 4, plank: 6, scrapplate: 11, toolchest: 1.5, nothing: 8 },
  junk: { ampbox: .6, tv: 1.6, boost: 0.4, wirebrush: 0.7, spray: 0.7, junk: 40, toy: 14, food: 5, drink: 4, emptytin: 8, plank: 5, brick: 4, scrapplate: 9, towrope: 3, round: 5, melee: 4, tool: 5, 'can:pee': 1, 'can:water': 1.5, nothing: 6 },
  rare: { ampbox: 3, snapper: 3, spray: 3, boost: 8, oddcube: 3, goldbrick: 5, silverplatter: 5, wirecoil: 6, trophy: 3, sockball: 4, gearmace: 4, bumpaxe: 4, mufflermaul: 3, brimcan: 9, battery: 7, part: 10, grinder: 3, polisher: 3, lantern: 3, birthdaycake: 3, paniccan: 4, tinbeetle: 3, airhorn: 4 },
};
// What to fight with: pipes and planks lie everywhere at first; guns are a rumour, and get common about when the Sags get tough
const ARMS = { garage: [2, 3.4], workshop: [2.2, 3.6], fuel: [1, 2], kitchen: [.8, 1.4], roadside: [2.4, 4.2], depot: [2, 4], junk: [1.6, 3], rare: [8, 7], weapon: [3.5, 5] };
const steps = (x, l) => { let i = 0; while (i < l.length - 2 && x > l[i + 1][0]) i++; const [a, b] = l[i], [c, d] = l[i + 1]; return lerp(b, d, clamp((x - a) / (c - a))); };
const gunny = km => steps(km, [[0, 0], [1.5, .06], [5, .3], [12, .65], [25, 1], [60, 1.7], [100, 2.1]]), shells = km => steps(km, [[0, .05], [1.5, .3], [5, .7], [12, 1], [25, 1.3], [60, 1.8], [100, 2.1]]), clubs = km => steps(km, [[0, 2.8], [8, 2.2], [25, 1.35], [60, 1]]);
const armed = (r, km) => weighted(r, { snub: 5, deskpistol: 4.5, sewinggun: steps(km, [[3, .2], [15, 2], [50, 3]]), fencerifle: steps(km, [[2, .5], [10, 2.5], [40, 3]]), ranchcarbine: steps(km, [[8, .1], [25, 1.6], [70, 3.4]]), drainpipe: steps(km, [[10, .1], [30, 1], [80, 2]]), twinbarrel: steps(km, [[1, 1.2], [10, 2.2]]), pumpgun: steps(km, [[4, .2], [14, 2], [50, 3]]), beltgun: steps(km, [[10, 0], [25, .5], [70, 1.6]]) }), boxed = (r, km) => weighted(r, { ammobox_shell: steps(km, [[1, 1.4], [15, 3]]), ammobox_pistol: 5, ammobox_rifle: steps(km, [[2, .8], [20, 3], [60, 4.5]]) });
const SCARCE = /^(can:(petrol|diesel|bio|oil)|battery|brimcan)/, all = f => Object.values(G.defs).filter(f).map(d => d.kind), kinds = tag => all(d => d.tags.includes(tag)), ODD = new Set(['trophy', 'goldbrick', 'oddcube', 'wirecoil', 'emptytin', 'plank', 'brick', 'scrapplate', 'armchair', 'toilet', 'cafetable', 'parasol']);
const own = tag => all(d => d.mine && d.tags.includes(tag)), POOL = { food: () => own('food'), boost: () => own('boost'), drink: () => own('drink').filter(k => !G.defs[k].cap), toy: () => own('toy'), melee: () => own('melee'), tool: () => own('tool').filter(k => !G.defs[k].tags.includes('body')), junk: () => own('junk').filter(k => !ODD.has(k) && !G.defs[k].dims && !G.defs[k].round), round: () => Object.keys(ROUND).filter(k => k !== 'silverplatter'),
  tyre: () => all(d => d.round && !d.mine && d.tags.includes('part')), battery: () => all(d => !d.mine && (d.slot === 'battery' || /batter/i.test(d.kind))), part: () => all(d => !d.mine && !d.round && d.tags.includes('part') && d.mass <= 60) }, pools0 = {};
const poolOf = k => pools0[k] ||= POOL[k]();
export function scarcity(km = far()) { return clamp(1 / (1 + km / 24), .3, 1); }
// The serum keeps its own books: nothing for the first few kilometres after the last one, then ever more likely. About one per ten kilometres, sooner while a friend lies in the back.
const SERUM = { rare: .8, kitchen: .12, workshop: .12, depot: .1, garage: .09, roadside: .05, junk: .03, fuel: .05 };
function serumDue(table, z, r = Math.random) {
  const roll = r();                                                      // always one draw: skipped while none was due, it gave every shelf other things the second time one came by
  if (!G.host || !SERUM[table] || !(z > 0)) return false; const S = G.save ||= {}, km = (z - (S.serum ?? 1500)) / 1000; let dead = 0; for (const p of G.players.values()) if (p.dead) dead = 1;
  const due = smooth(dead ? 1.5 : 4, dead ? 7 : 13, km); if (!(due > 0) || roll > SERUM[table] * due * (dead ? 2 : 1)) return false; S.serum = z; return true;
}
// a new trip starts with one, in the sand beside the car, under a cone so that somebody asks
on('ready', () => {                                                     // the jugs and cans that come with the car can be drunk from like every other
  for (const d of Object.values(G.defs)) if (d.tags.includes('can') && !d.mine && d.state?.tank) { const deed0 = d.act, uses0 = d.uses; d.uses = (e, p, L) => { const a = uses0?.(e, p, L) || []; return sum(e.state.tank) > .01 && freeE(e, p, L) && !a.some(k => k.key === 'KeyE') ? [...a, { id: 'sip' + (e.state.n || 0) % 2, key: 'KeyE', icon: 'eat', hold: .9 }] : a; }; d.act = (e, id, p, arg) => id.startsWith('sip') ? sip(e, p) : deed0?.(e, id, p, arg); }
});
on('ready', () => { let tries = 0; const t = setInterval(() => { if (++tries > 40 || G.save?.hammer) return clearInterval(t);                                 // every trip starts with a hammer beside the car, and a trip from before there were hammers gets one, too
  if (!G.host || !G.me || !G.defs.hammer || !G.save || G.save.hammer) return; let car = null, bd = 60; for (const c of G.ents.values()) if (c.def.parts && is(c, 'car') && !c.mount) { const d = c.p.distanceTo(G.me.pos); if (d < bd) { bd = d; car = c; } } if (!car) return; G.save.hammer = 1; const C = G.cars[car.state.body]; v.set(-C.W / 2 - .55, 0, .45).applyQuaternion(car.q).add(car.p); v.y = G.height(v.x + G.origin.x, v.z + G.origin.z) + .12; spawn('hammer', { pos: v.toArray(), rot: [.7071, 0, 0, .7071] }); v.set(-C.W / 2 - .62, 0, -.75).applyQuaternion(car.q).add(car.p); v.y = G.height(v.x + G.origin.x, v.z + G.origin.z) + .12; spawn('bat', { pos: v.toArray(), rot: [.7071, 0, 0, .7071] });
}, 700); });
on('ready', () => { if (!G.host || G.loaded) return; let n = 0; const wait = { name: 'firstSerum', order: 95, fixed() {
  if (++n < 40 || wait.done) return; wait.done = 1; for (const e of G.ents.values()) if (e.kind === 'serum') return; let car = null, bd = 1e9; for (const e of G.ents.values()) if (is(e, 'car') && e.body && !e.mount) { const d = e.p.distanceToSquared(G.me.pos); if (d < bd && d < 1600) { bd = d; car = e; } }
  if (car) v.set(1.9, 0, -1.2).applyQuaternion(car.q).setY(0).setLength(2.3).add(car.p); else v.set(G.me.pos.x + 1.5, 0, G.me.pos.z + 1.5); const y = G.height(v.x + G.origin.x, v.z + G.origin.z), x = v.x, z = v.z; spawn('serum', { pos: [x, y + .12, z] }); spawn('roadcone', { pos: [x + .42, y + .3, z + .1] }); } }; G.systems.push(wait); });
/* How a thing lies about: what is flat (a bag of crisps, a book, a steering wheel) on its face, what is long and thin (a rolling pin, a spanner) on its side, the rest stands. All are drawn standing up.
   lying(kind, yaw, q): q gets the turn, the answer is how high it is then. UPRIGHT and LIES: what the rule would get wrong */
const UPRIGHT = new Set(['skittle', 'floorlamp', 'locker', 'serum']), LIES = new Set(['corncob', 'bananas', 'boiledegg', 'cigpack', 'hairdryer', 'canteen']), tilt = new T.Quaternion(), EX = V(1, 0, 0), ZED = V(0, 0, 1);
function lying(kind, yaw, q) {
  const d = G.defs[kind], S = d?.mine ? size(kind) : null; q.setFromAxisAngle(UP, yaw); if (!S) return d?.melee ? .1 : .4; const thin = Math.min(S.x, S.z), wide = Math.max(S.x, S.z), flat = thin < .45 * Math.min(S.y, wide), long = S.y > 2.6 * wide;
  if (UPRIGHT.has(kind) || !(d.gun || d.melee || LIES.has(kind) || d.round && S.x < .3 || !d.round && !d.cap && !d.tags.includes('drink') && !d.tags.includes('light') && S.y > thin && (flat || long))) return S.y;
  const side = d.gun || d.round || S.x < S.z; q.multiply(tilt.setFromAxisAngle(side ? ZED : EX, side ? PI / 2 : -PI / 2)); return side ? S.x : S.z;
}
G.loot = (table, pos, r = Math.random, o = {}) => {
  const base = TABLES[table] || TABLES.junk, k = scarcity(), t = {}, [x, y, z] = xyz(pos), out = []; if (serumDue(table, z + G.origin.z, r)) { out.push(spawn('serum', { pos: [x, y + .1, z] })); return out; } for (const n in base) t[n] = base[n] * (SCARCE.test(n) ? k : n === 'nothing' ? 1 + (1 - k) * .6 : 1); if (o.exact) delete t.nothing;
  const D = far(), A = ARMS[table]; if (t.melee) t.melee *= clubs(D); else if (table === 'kitchen') t.rollingpin = 1.6 * clubs(D); if (A) { t.gun = A[0] * gunny(D); t.ammo = A[1] * shells(D); }
  for (let tries = 0; tries < 6 && !out.length; tries++) {
    let what = weighted(r, t), state; if (what === 'gun') { what = armed(r, D); state = { ammo: Math.round(G.defs[what].gun.cap * (.3 + r() * .7)) }; } else if (what === 'ammo') { what = boxed(r, D); state = { n: Math.max(4, Math.round(G.defs[what].state.n * (.6 + r() * .9))) }; }
    if (what === 'nothing') break; if (what === 'spray') what = 'spraycan'; else if (what === 'brimcan') { what = 'jerrycan'; state = brew(what, pick(r, ['petrol', 'diesel']), r, { fill: .95 }); } else if (what.startsWith('can:')) { const f = what.slice(4), list = LIVES[f].filter(c => !o.small || size(c).x < o.small); what = pick(r, list.length ? list : ['petbottle']); state = brew(what, f, r); } else if (POOL[what]) { const l = poolOf(what).filter(k => !(G.defs[k].from > D)); if (!l.length) { delete t[what]; continue; } const newer = l.filter(k => G.defs[k].from); what = pick(r, newer.length && r() < clamp((D - 4) / 60, 0, .4) ? newer : l); }      // parts with `from` do not exist before that kilometre, and get more common after it
    const d = G.defs[what]; if (!d) continue; const S = d.mine ? size(what) : { x: .4, y: .4, z: .4 }; if (o.small && (Math.max(S.x, S.z) > o.small || S.y > .75 || d.mass > 25)) continue; if (d.rot) state = { ...state, fresh: +clamp(r() * 1.2 - Math.min(.25, far() * .004)).toFixed(2) };
    const tall = lying(what, r() * TAU, q); out.push(spawn(what, { pos: [x, y + tall / 2 + .03, z], rot: q.toArray(), state }));
  } return out;
};
G.items = { lying, opts, lives: k => CANS[k]?.[3].split(' ').filter(f => f !== 'pee'), armed, boxed, mine, stock, inkOf: e => '#' + ink(e.state.tank).getHexString(), price: d => (typeof d === 'string' ? G.defs[d] : d?.def || d)?.price ?? 1, puddle, serumDue, tables: TABLES, colors: SPRAY, fluids: FLUID, scarcity, brew, kinds, shatter, shapesFor: f => LIVES[f], can: (fluid, pos, o = {}) => { const k = o.shape || pick(o.rng || Math.random, LIVES[fluid]); return spawn(k, { pos: xyz(pos), state: brew(k, fluid, o.rng || Math.random, o) }); } };
