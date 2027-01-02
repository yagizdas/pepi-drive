// The trip is remembered as the seed plus what changed: things near a player, vehicles somebody has sat in (with their load) and G.save. Never more than about 1 MB,
// never a hitch: the places are copied in one go, the rest is written in slices of a millisecond. Two copies take turns, so a failed save cannot hurt the last good one.
//   G.save      plain JSON any module may keep things in (small!)        G.loaded   true from the first init on when this world comes from a save: do not hand out starter things
//   G.keep      { found, now(), forget(), stats }                         emit('kept') after every save
//               take() the next whole save as text (a promise, null when there is none), put(text) makes such a text the trip that a reload goes on with
import * as T from 'three';
import { G, system, define, spawn, remove, mount, place, get, on, emit, touch } from '../core.js';
import * as P from '../player.js';
import { clamp } from '../lib.js';

const VER = 1, KEY = 'pepi-drive', EVERY = 20, NEAR = 1500, LIMIT = 900000, PART = 65536, SLICE = 1.2, USED = 12, LOAD = 7, N = Number.isFinite, now = () => performance.now();
const query = new URLSearchParams(location.search), off = query.has('seed') && !query.has('save'), box = (() => { try { return window.localStorage; } catch { return null; } })();      // ?seed= is for trying things out: it never touches the real trip
const plain = v => !!v && typeof v === 'object' && !Array.isArray(v), nums = (a, n) => Array.isArray(a) && a.length === n && a.every(N), r3 = v => Math.round(v * 1000) / 1000, short = (k, v) => typeof v === 'number' && !Number.isInteger(v) ? (N(v) ? Math.round(v * 1e4) / 1e4 : 0) : v;
const sum = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
const K = G.keep = { found: false, stats: { size: 0, things: 0, frames: 0, worst: 0, total: 0, dropped: 0, failed: 0, n: 0 }, now: () => finish(), forget, take, put };
let used = [], job = null, last = 0, clock = 0, slot = 'a', serial = 0, pending = null, dead = false, ready = false, cut = 0, fresh = null; const takers = [];

/* ---------- choosing ---------- */
const root = e => { for (let i = 0; e?.mount && i < 9; i++) e = get(e.mount.to); return e; };
on('sit', (p, e) => { if (!G.host || !e.def.parts && !e.def.ride && !e.def.tags.includes('car')) return; used = used.filter(i => i !== e.id && get(i)); used.push(e.id); if (used.length > USED) used.shift(); }); on('remove', e => { used = used.filter(i => i !== e.id); });
function choose() {                                                   // [thing, how easily it is given up: 0 never .. 2 first]
  const ps = [...G.players.values()], cars = used.map(get).filter(Boolean), list = [];
  for (const e of G.ents.values()) {
    const r = root(e); if (!r || e.def.nosave || e.nosave) continue; if (used.includes(r.id)) { list.push([e, 0]); continue; } if (cars.some(c => Math.abs(c.p.z - r.p.z) < LOAD && c.p.distanceToSquared(r.p) < LOAD * LOAD) || r.holder) { list.push([e, 1]); continue; }
    if (ps.some(p => p.pos.distanceToSquared(r.p) < NEAR * NEAR)) list.push([e, r.def.fixed ? 1 : 2]);
  } return list;
}

/* ---------- writing, a slice at a time ---------- */
const row = (e, k, w, i) => {
  const d = e.def.state || {}, s = {}; let any = 0; for (const key in e.state) { const a = e.state[key]; if (a === undefined || typeof a === 'function' || a === d[key]) continue; if (a !== null && typeof a === 'object' && JSON.stringify(a, short) === JSON.stringify(d[key], short)) continue; s[key] = a; any = 1; }
  const m = e.mount; return JSON.stringify([k, e.id, Math.round(e.born || 0), ...(m ? [0, 0, 0, 0, 0, 0, 1] : [r3(w[i]), r3(w[i + 1]), r3(w[i + 2]), r3(w[i + 3]), r3(w[i + 4]), r3(w[i + 5]), r3(w[i + 6])]), any ? s : 0, m ? [m.to, m.slot, m.pos, m.rot] : 0], short);
};
const wipe = (s, from = 0) => { if (!from) box.removeItem(`${KEY}/${s}`); for (let i = from; box.getItem(`${KEY}/${s}.${i}`) !== null; i++) box.removeItem(`${KEY}/${s}.${i}`); };
function* write() {
  const list = choose(), n = list.length, w = new Float64Array(n * 7), kinds = [], at = new Map(), me = G.me, o = G.origin;
  for (let i = 0; i < n; i++) { const e = list[i][0], j = i * 7; w[j] = e.p.x + o.x; w[j + 1] = e.p.y; w[j + 2] = e.p.z + o.z; w[j + 3] = e.q.x; w[j + 4] = e.q.y; w[j + 5] = e.q.z; w[j + 6] = e.q.w; if (!at.has(e.kind)) { at.set(e.kind, kinds.length); kinds.push(e.kind); } }      // one instant, so the load stays in the trunk
  emit('saving'); const head = JSON.stringify({ v: VER, seed: G.seed, t: Math.round(G.time * 60) / 60, bank: G.bank ?? 0, day: G.day ?? null, save: G.save || {}, used, kinds, who: G.net?.who?.() || G.roster || {}, me: me && { at: [r3(me.pos.x + o.x), r3(me.pos.y), r3(me.pos.z + o.z)], yaw: me.yaw, pitch: me.pitch, hp: me.hp, dead: me.dead ? 1 : 0, needs: me.needs, seat: me.seat ? [me.seat.to, me.seat.i] : 0, held: me.held || 0 } }, short); yield 1;
  const rows = new Array(n); let size = head.length; for (let i = 0; i < n; i++) { const [e, k] = list[i]; if (!e.gone) { rows[i] = row(e, at.get(e.kind), w, i * 7); size += rows[i].length + 1; } yield 0; }
  const old = list.map((x, i) => i).filter(i => rows[i] && list[i][1]).sort((a, b) => list[b][1] - list[a][1] || (list[a][0].born || 0) - (list[b][0].born || 0)); let given = 0, tries = 0; const drop = until => { while (size > until && given < old.length) { const i = old[given++]; size -= rows[i].length + 1; rows[i] = null; } };
  drop(Math.min(LIMIT, cut || LIMIT)); yield 1; const to = slot === 'a' ? 'b' : 'a';
  for (;;) {
    let failed = false; const sizes = [], sums = [], text = [head, ...rows.filter(Boolean)].join('\n'); if (takers.length) fresh = text; yield 1;
    try { box.removeItem(`${KEY}/${to}`); } catch {}
    for (let i = 0, p = 0; p < text.length; i++, p += PART) { const s = text.slice(p, p + PART); try { box.setItem(`${KEY}/${to}.${i}`, s); } catch { failed = true; break; } sizes.push(s.length); sums.push(sum(s)); yield 1; }
    if (!failed) try { wipe(to, sizes.length); box.setItem(`${KEY}/${to}`, JSON.stringify({ v: VER, n: serial + 1, sizes, sums })); } catch { failed = true; }
    if (!failed) { serial++; slot = to; Object.assign(K.stats, { size: text.length, things: n - given, dropped: given, n: serial }); if (tries) cut = text.length; K.found = true; return true; }
    try { wipe(to); } catch {} K.stats.failed++; if (given >= old.length || ++tries > 6) return false; drop(size * .7); yield 1;                                           // full: the oldest loose things go first, the other copy is still whole
  }
}
const begin = () => { job = write(); Object.assign(K.stats, { frames: 0, worst: 0, total: 0 }); }, may = () => ready && !dead && !off && box && G.host && !pending && G.me;
function step(budget) { const t = now(), S = K.stats; let r; do r = job.next(); while (!r.done && !(budget < 1e6 && r.value) && now() - t < budget); const d = now() - t; S.frames++; S.total += d; S.worst = Math.max(S.worst, d); if (r.done) { job = null; const t = fresh; fresh = null; if (t) for (const f of takers.splice(0)) f(t); emit('kept', r.value); } }
function finish() { if (!may()) return false; begin(); while (job) step(Infinity); return K.stats; }     // the page is closing: everything at once
function take() { return new Promise(ok => { if (!may()) return ok(null); takers.push(ok); }); }      // frame() below starts the writing, in the usual slices
function put(text) {                                                    // like the end of write(), but at once: the page is loaded anew right after it
  if (!box) return false; dead = true; job = null; const to = slot === 'a' ? 'b' : 'a'; for (const all of [false, true]) try { if (all) wipe(slot); wipe(to); const sizes = [], sums = []; for (let i = 0, p = 0; p < text.length; i++, p += PART) { const s = text.slice(p, p + PART); box.setItem(`${KEY}/${to}.${i}`, s); sizes.push(s.length); sums.push(sum(s)); } box.setItem(`${KEY}/${to}`, JSON.stringify({ v: VER, n: serial + 1, sizes, sums })); return true; } catch { /* full: without the other copy it fits */ } dead = false; return false;
}
function forget() { dead = true; job = null; try { wipe('a'); wipe('b'); } catch {} location.reload(); }

/* ---------- reading ---------- */
function read() {
  if (!box) return null; const got = []; for (const s of ['a', 'b']) try { const h = JSON.parse(box.getItem(`${KEY}/${s}`)); if (!plain(h) || h.v !== VER || !N(h.n) || !Array.isArray(h.sizes) || h.sizes.length > 200) continue; let text = '', ok = true; for (let i = 0; i < h.sizes.length; i++) { const p = box.getItem(`${KEY}/${s}.${i}`) ?? ''; if (p.length !== h.sizes[i] || sum(p) !== h.sums[i]) ok = false; text += p; } got.push({ s, n: h.n, ok, text }); } catch {}
  got.sort((a, b) => b.ok - a.ok || b.n - a.n); serial = Math.max(0, ...got.map(g => g.n));                                                                                // a whole old one beats a broken new one
  for (const g of got) try { const lines = g.text.split('\n'), m = JSON.parse(lines[0]); if (m.v !== VER || !N(m.seed) || !N(m.t) || !Array.isArray(m.kinds) || !plain(m.save) || !nums(m.me?.at, 3)) continue; const rows = []; for (let i = 1; i < lines.length; i++) try { const r = JSON.parse(lines[i]); if (Array.isArray(r) && r.length === 12 && nums(r.slice(0, 10), 10) && Object.hasOwn(G.defs, m.kinds[r[0]])) rows.push(r); } catch {} slot = g.s; return { ...m, rows }; } catch {} return null;
}
const seatIn = m => { const at = m.me.at; G.me.pos.set(at[0] - G.origin.x, at[1], at[2] - G.origin.z); G.me.body.setTranslation(G.me.pos, false); };
define('keepsake', { nosave: true, state: {} });
const MOVED = ['vend', 'slots', 'dose'];                               // the depots were furnished anew: what an older trip remembers of these belongs to the one that stands there now
function restore(m) {
  m.rows = m.rows.filter(r => !G.defs[m.kinds[r[0]]].nosave);
  const here = new T.Vector3(m.me.at[0] - G.origin.x, m.me.at[1], m.me.at[2] - G.origin.z), still = [], fresh = [...G.ents.values()], ids = new Set(m.rows.map(r => r[1])); let top = 1; for (const e of fresh) top = Math.max(top, e.id + 1); for (const i of ids) top = Math.max(top, i + 1);
  for (const e of fresh) { if (e.gone || e.mount) continue; if (e.def.fixed) still.push(e); else if (e.p.distanceTo(here) < NEAR) remove(e); }                               // starter things and loot that the seed laid out again: the save knows better
  const name = (e, id) => { if (e.id === id) return; const kids = [...G.ents.values()].filter(k => k.mount?.to === e.id); G.ents.delete(e.id); e.id = id; e.mesh.userData.ent = id; G.ents.set(id, e); for (const k of kids) k.mount.to = id; };
  const taken = new Set(), pair = new Map(); for (const r of m.rows) { const kind = m.kinds[r[0]]; if (!G.defs[kind].fixed || r[11]) continue; const e = still.find(s => !taken.has(s) && s.kind === kind && Math.hypot(s.p.x + G.origin.x - r[3], s.p.z + G.origin.z - r[5]) < .5 && Math.abs(s.p.y - r[4]) < 2) || MOVED.includes(kind) && still.find(s => !taken.has(s) && s.kind === kind && Math.hypot(s.p.x + G.origin.x - r[3], s.p.z + G.origin.z - r[5]) < 16); if (e) { taken.add(e); pair.set(r, e); } }
  for (const e of [...G.ents.values()]) if (ids.has(e.id)) name(e, top++); remove(spawn('keepsake', { id: top }));
  for (const r of m.rows) try {
    const [k, id, born, x, y, z, a, b, c, d, st] = r, kind = m.kinds[k], old = pair.get(r), l = Math.hypot(a, b, c, d) || 1; if (old) { name(old, id); if (plain(st)) Object.assign(old.state, st); touch(old); continue; }
    spawn(kind, { id, state: plain(st) ? st : {}, pos: [x - G.origin.x, y, z - G.origin.z], rot: [a / l, b / l, c / l, d / l] }).born = born;
  } catch (e) { console.warn('[save] left behind', m.kinds[r[0]], e.message); }
  for (const r of m.rows) { const q = r[11], e = q && get(r[1]); if (!e || e.mount) continue; const to = Array.isArray(q) && get(q[0]); if (to && to !== e && nums(q[2], 3) && nums(q[3], 4)) mount(e, to, String(q[1]), q[2], q[3]); else remove(e); }
  const p = G.me, w = m.me; seatIn(m); used = (Array.isArray(m.used) ? m.used : []).filter(i => get(i)).slice(-USED); p.yaw = N(w.yaw) ? w.yaw : 0; p.pitch = N(w.pitch) ? clamp(w.pitch, -1.5, 1.5) : 0; if (N(w.hp)) p.hp = clamp(w.hp, 1, 100); if (plain(w.needs)) for (const k in p.needs) if (N(w.needs[k])) p.needs[k] = clamp(w.needs[k], 0, 100);
  if (w.dead) { p.dead = true; p.hp = 0; p.col.setEnabled(false); emit('restored'); return; }
  const car = nums(w.seat, 2) ? get(w.seat[0]) : null; if (car?.def.seats?.(car)[w.seat[1]]) { const y = p.yaw, t = p.pitch; P.sit(p, car, w.seat[1]); p.yaw = y; p.pitch = t; } const h = w.held && get(w.held); if (h && P.canGrab(h)) P.grab(p, h); emit('restored');
}

/* ---------- when ---------- */
system({ name: 'save', order: -990,
  init() {
    G.save ||= {}; G.loaded = false; if (!G.host) return; G.save.road = off && +new URLSearchParams(location.search).get('road') || 7; G.save.unlit = 1; if (off) return; const m = read(); if (!m) return; pending = m; K.found = G.loaded = true; G.seed = m.seed; G.time = m.t; G.bank = N(m.bank) ? m.bank : 0; if (N(m.day)) G.day = m.day; G.save.road = 1; G.save.unlit = 0; Object.assign(G.save, m.save); G.roster = plain(m.who) ? m.who : {};
    G.origin.x = 0; G.origin.z = Math.floor(m.me.at[2] / 1024) * 1024;      // whole steps of 1024: everything drawn on the ground is counted in them
    emit('kept');
  },
  fixed() { if (pending) { const m = pending; pending = null; G.restoring = true; try { restore(m); } catch (e) { console.error('[save]', e.stack || e); } finally { G.restoring = false; } } },
  frame(dt) {
    if (!may()) return; clock += dt; if (job) step(SLICE); else if (clock - last > EVERY || takers.length) { last = clock; begin(); }
    if (!G.ents.size || (sweepAt += dt) < 1) return; sweepAt = 0; let lo = Infinity, k = 0; for (const p of G.players.values()) lo = Math.min(lo, p.pos.z - NEAR);         // what lies far behind everybody is forgotten in the world, too
    for (const e of G.ents.values()) { if (e.mount || e.holder || used.includes(e.id) || e.p.z > lo) continue; if (used.some(i => get(i)?.p.distanceToSquared(e.p) < LOAD * LOAD)) continue; tired.push(e); if (++k > 30) break; } for (const e of tired) remove(e); tired.length = 0;
  } });
let sweepAt = 0; const tired = [];
system({ name: 'save-place', order: 10.4, init() { if (pending && G.me) seatIn(pending); } }); on('ready', () => { ready = true; });
addEventListener('pagehide', () => finish()); document.addEventListener('visibilitychange', () => { if (document.hidden && !G.net?.guests?.size) finish(); });
