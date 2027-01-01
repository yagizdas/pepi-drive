// Something broke? 9 keeps the moment: a picture, a film strip of the twelve seconds before, a log of the last minute, and the save. tools/report.mjs reads it and starts the game right there.
// The black box runs all the time and is small: ten times a second where everybody and their car are, what happened, which keys, every error, every picture that came late.
// Right after it a small box asks what went wrong. The moment is already kept by then, so typing takes nothing away from it. The words are printed under the picture and lie beside it as note.txt.
// With friends everybody's side is kept: whoever presses 9 asks the others for theirs, and all of it ends up in the report of whoever pressed, and in the host's.
// No names, no addresses, no room code, no tokens. Nothing leaves the computers of the people on the trip.
//   G.report = { now(), list(), on(f), pic(k), note(k, text), zip(keys), forget(k), asking, folder: { can, state, name, pick(), allow(), leave() } }
import * as T from 'three';
import { G, STEP, system, on, get, km } from '../core.js';
import { input } from '../input.js';
import { drawer } from '../drawer.js';
import { draw, blob, canvas } from '../shot.js';
import { zip } from '../zip.js';
import { diary } from './net.js';
import { called } from '../version.js';

const D = drawer('pepi-drive.bugs'), KEEP = 40, WAIT = 5000, NEAR = 25, CELLS = [4, 3], CELL = [384, 216], MAX = 2e6, now = () => performance.now(), r2 = v => Number.isFinite(v) ? Math.round(v * 100) / 100 : String(v), xyz = p => [r2(p.x + G.origin.x), r2(p.y), r2(p.z + G.origin.z)], vec = v => v ? [r2(v.x), r2(v.y), r2(v.z)] : 0;
const ring = n => { const l = []; return { l, put(x) { l.push(x); if (l.length > n) l.shift(); } }; }, track = ring(750), far = ring(180), acts = ring(400), keys = ring(240), bad = ring(80), odd = ring(120), slow = ring(80), T0 = () => r2(G.time), clock = () => new Date().toTimeString().slice(0, 8);
const two = n => String(n).padStart(2, '0'), stamp = (d = new Date()) => `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}.${two(d.getMinutes())}.${two(d.getSeconds())}`;

/* ---------- errors ---------- */
const say = x => { try { return x instanceof Error ? (x.stack || x.message).split('\n').slice(0, 9).join('\n') : typeof x === 'object' ? JSON.stringify(x)?.slice(0, 300) : String(x).slice(0, 600); } catch { return '?'; } };
const err = (how, ...a) => { const s = a.map(say).join(' ').slice(0, 1800), o = bad.l[bad.l.length - 1]; if (o?.[3] === s) return void o[4]++; bad.put([clock(), T0(), how, s, 1]); };
for (const k of ['error', 'warn']) { const was = console[k]; console[k] = (...a) => { err(k, ...a); was.apply(console, a); }; }
addEventListener('error', e => { if (e.message) err('page', e.error || e.message); }); addEventListener('unhandledrejection', e => err('promise', e.reason));

/* ---------- what happened ---------- */
const word = v => v == null ? 0 : typeof v === 'number' ? r2(v) : typeof v === 'string' ? v.slice(0, 40) : typeof v === 'boolean' ? v : v.def ? v.kind + ' ' + v.id : v.eye ? v.id : v.isVector3 ? vec(v) : Array.isArray(v) ? v.slice(0, 4).map(word) : '';
for (const n of ['crash', 'hurt', 'death', 'revive', 'respawn', 'limp', 'getup', 'knock', 'sit', 'stand', 'grab', 'drop', 'throw', 'mount', 'unmount', 'tear', 'fault', 'hit', 'tugged', 'join', 'leave', 'rebase', 'gameover', 'newtrip', 'milestone', 'kept', 'limboWon', 'limboFell']) on(n, (...a) => { if (n === 'kept' ? !a[0] : n !== 'mount' || G.time - (a[1]?.born || 0) > 1) acts.put([T0(), n, ...a.slice(0, 5).map(word)]); });
on('ask', a => acts.put([T0(), 'ask', a.id, word(get(a.e)), word(a.arg)]));
for (const n of ['keydown', 'keyup', 'mousedown', 'mouseup']) addEventListener(n, e => { if (e.repeat || !document.body.classList.contains('playing') || /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '')) return; keys.put([T0(), n.endsWith('down') ? 1 : 0, e.code || 'Mouse' + e.button]); }, true);

/* ---------- where everybody was ---------- */
let n = 0, fps = 60, seen = 0; const was = new Map(), marks = new WeakMap(), mark = (o, f) => marks.get(o) || (marks.set(o, f()), marks.get(o)), v = new T.Vector3();
const ofPlayer = p => { const o = [p.id, ...xyz(p.pos), r2(p.yaw), r2(p.pitch), Math.ceil(p.hp)]; o.push(p.seat ? p.seat.to + '/' + p.seat.i : p.on ? 'on ' + p.on : 0, p.held || 0, (p.dead ? 'dead ' : '') + (p.limp ? 'limp ' : '') + (p.grounded ? '' : 'air')); return o; };
const ofCar = e => { const l = e.body?.linvel(), a = e.body?.angvel(); return [e.id, e.state.body || e.kind, ...xyz(e.p), ...[e.q.x, e.q.y, e.q.z, e.q.w].map(r2), vec(l), vec(a), r2(e.rt?.rpm || 0), r2(e.rt?.steer || 0), r2(e.rt?.gas || 0), r2(e.rt?.brk || 0)]; };
const cars = () => { const s = new Set(); for (const p of G.players.values()) { let e = get(p.seat?.to || p.on); if (e && !e.gone && e.body && !e.def.fixed) s.add(e); } for (const e of G.ents.values()) if (e.kind === 'trailer' && e.state.tow && !e.gone) s.add(e); return [...s].slice(0, 8); };
const strange = (key, what, ...a) => { const t = was.get(key + what) || -9; if (G.time - t < 1) return; was.set(key + what, G.time); odd.put([T0(), what, key, ...a]); };
function watch() {                                                      // every step: things that do not happen on a normal trip
  for (const p of G.players.values()) { if (!Number.isFinite(p.pos.x + p.pos.y + p.pos.z)) { strange(p.id, 'place is no number'); continue; } const o = mark(p, () => ({ p: p.pos.clone(), ox: G.origin.x, oz: G.origin.z })); v.set(p.pos.x + G.origin.x - o.p.x - o.ox, p.pos.y - o.p.y, p.pos.z + G.origin.z - o.p.z - o.oz); const d = v.length() / STEP; o.p.copy(p.pos); o.ox = G.origin.x; o.oz = G.origin.z; if (p.seat || p.on || p.limp || p.dead) o.free = G.time + .3; else if (d > 22 && !(G.time < o.free)) strange(p.id, 'flies', r2(d), xyz(p.pos)); }
  if (!G.host) return; for (const p of G.players.values()) { const e = p.seat && get(p.seat.to), b = e?.body; if (!b) continue; const l = b.linvel(), a = b.angvel(), o = mark(e, () => ({ x: l.x, y: l.y, z: l.z })), d = Math.hypot(l.x - o.x, l.y - o.y, l.z - o.z), w = Math.hypot(a.x, a.y, a.z); if (d > 5) strange(e.id, 'speed jumps', r2(d), vec(o), vec(l)); if (w > 9) strange(e.id, 'spins', r2(w)); if (l.y > 9) strange(e.id, 'goes up', r2(l.y)); o.x = l.x; o.y = l.y; o.z = l.z; }
}

/* ---------- the film strip: one small picture a second, twelve of them, the newest writes over the oldest ---------- */
let strip = null, at = 0, next = 0; const cells = CELLS[0] * CELLS[1], times = [];
function frame() { strip ||= canvas(CELL[0] * CELLS[0], CELL[1] * CELLS[1]); const i = at++ % cells; times[i] = T0(); draw(c => { if (c?.width) strip.getContext('2d').drawImage(c, i % CELLS[0] * CELL[0], Math.floor(i / CELLS[0]) * CELL[1], CELL[0], CELL[1]); }); }
function film() { if (!at) return null; const o = canvas(strip.width, strip.height), x = o.getContext('2d'), n = Math.min(at, cells); x.font = '700 15px monospace'; for (let k = 0; k < n; k++) { const i = (at - n + k) % cells, sx = i % CELLS[0] * CELL[0], sy = Math.floor(i / CELLS[0]) * CELL[1], dx = k % CELLS[0] * CELL[0], dy = Math.floor(k / CELLS[0]) * CELL[1]; x.drawImage(strip, sx, sy, ...CELL, dx, dy, ...CELL); x.fillStyle = '#000a'; x.fillRect(dx, dy, 78, 20); x.fillStyle = '#fff'; x.fillText((times[i] - T0()).toFixed(1) + ' s', dx + 6, dy + 15); } return o; }

system({ name: 'report', order: 97.5,
  after() { watch(); if (++n % 6) return; const s = [T0(), Math.round(fps), [...G.players.values()].map(ofPlayer), cars().map(ofCar)], h = get(G.me?.held); if (h) s.push([h.kind, h.id, ...xyz(h.p)]); track.put(s); if (n % 300 === 0) far.put([T0(), Math.round(fps), G.ents.size, Math.round(km() * 100) / 100, G.net?.ping || 0]); },
  frame() { const t = now(), d = t - seen; seen = t; if (d < 1000) fps += (1000 / Math.max(1, d) - fps) * .06; if (d > 130 && d < 60000 && !document.hidden) slow.put([T0(), Math.round(d)]); if (!G.paused && !document.hidden && document.body.classList.contains('playing') && t > next) { next = t + 1000; frame(); } } });

/* ---------- the report ---------- */
const lean = (k, x) => typeof x === 'number' && !Number.isInteger(x) ? r2(x) : typeof x === 'string' ? x.slice(0, 80) : x, stateOf = e => { try { const s = JSON.stringify(e.state, lean); return s.length > 1500 ? s.slice(0, 1500) : JSON.parse(s); } catch { return '?'; } };
function things() {
  const c = [G.me.pos, ...cars().map(e => e.p)], l = []; for (const e of G.ents.values()) { const d = Math.min(...c.map(p => p.distanceTo(e.mount ? get(e.mount.to)?.p || e.p : e.p))); if (!(d > NEAR)) l.push([d, e]); } l.sort((a, b) => a[0] - b[0]);
  return l.slice(0, 500).map(([, e]) => ({ id: e.id, kind: e.kind, at: xyz(e.p), q: [e.q.x, e.q.y, e.q.z, e.q.w].map(r2), ...(e.mount ? { on: [e.mount.to, e.mount.slot] } : e.body?.isDynamic?.() ? { v: vec(e.body.linvel()), w: vec(e.body.angvel()), kg: r2(e.body.mass()), sleeps: e.body.isSleeping() } : {}), ...(e.holder && { holder: e.holder }), s: stateOf(e) }));
}
function log(name) {
  const p = G.me, S = G.net, look = p.look?.e, gl = G.renderer?.getContext(), x = gl?.getExtension('WEBGL_debug_renderer_info'), info = G.renderer?.info, L = p.look; return { report: 1, name, version: __VERSION__, host: G.host, me: p.id, players: G.players.size, online: !!S?.online, relayed: !!S?.relayed, ping: S?.crew?.().map(c => [c.slot, c.ping]), seed: G.seed, time: T0(), origin: [G.origin.x, G.origin.z], km: r2(km()), bank: G.bank, at: xyz(p.pos), view: { yaw: r2(p.yaw), pitch: r2(p.pitch) }, seat: p.seat, held: word(get(p.held)), looksAt: look ? [look.kind, look.id, L.zone, r2(L.d)] : 0, dead: !!p.dead, hp: r2(p.hp), needs: p.needs, weather: G.weather, dev: !!G.dev?.allowed, text: (document.querySelector('#hints')?.textContent + ' | ' + document.querySelector('#tell')?.textContent).slice(0, 500),
    machine: { browser: navigator.userAgent, gpu: x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : '', window: [innerWidth, innerHeight, devicePixelRatio], cores: navigator.hardwareConcurrency, heap: Math.round((performance.memory?.usedJSHeapSize || 0) / 1e6), fps: Math.round(fps), things: G.ents.size, draws: info?.render.calls, triangles: info?.render.triangles, settings: G.menu?.set },
    errors: bad.l, strange: odd.l, late: slow.l, events: acts.l, keys: keys.l, net: diary, minutes: far.l, columns: { track: '[time, fps, [[player, x, y, z, yaw, pitch, hp, seat|on, held, dead|limp|air]], [[car, body, x, y, z, qx, qy, qz, qw, [speed], [spin], rpm, steer, gas, brake]], held thing]', strange: '[time, what, who, ...]', keys: '[time, down, key]', late: '[time, ms without a picture]', minutes: '[time, fps, things, km, ping]' }, track: track.l, things: things() };
}
function caption(c, o) {                                                // the picture says by itself what it needs to: also when it is all that arrives
  if (!c?.width) return null; const k = Math.min(1, 1600 / c.width), w = c.width * k, h = c.height * k, out = canvas(w, h + 52), x = out.getContext('2d'), e = cars()[0], l = e?.body?.linvel(); x.drawImage(c, 0, 0, w, h); x.fillStyle = '#111'; x.fillRect(0, h, w, 52); x.fillStyle = '#eee'; x.font = '15px monospace';
  x.fillText(`${called(o.version)}  ${o.name}  ${o.host ? 'host' : 'friend ' + o.me} of ${o.players}  ${o.km} km  seed ${o.seed}  at ${o.at.join(' ')}  ${o.machine.fps} fps`, 10, h + 21); const b = o.errors[o.errors.length - 1], s = o.strange[o.strange.length - 1]; x.fillText([e ? `${e.state.body || e.kind} ${Math.round(Math.hypot(l?.x || 0, l?.y || 0, l?.z || 0) * 3.6)} km/h` : '', o.held ? 'holds ' + o.held : '', o.looksAt ? 'looks at ' + o.looksAt.slice(0, 2).join(' ') : '', s ? 'strange: ' + s.slice(1, 4).join(' ') : '', b ? 'error: ' + b[3].split('\n')[0].slice(0, 90) : ''].filter(Boolean).join('  |  '), 10, h + 42); return out;
}
// who played along is known in a save by a secret token: that stays here
const clean = t => { if (typeof t !== 'string') return null; const i = t.indexOf('\n'), h = JSON.parse(i < 0 ? t : t.slice(0, i)); h.who = Object.fromEntries(Object.values(h.who || {}).map((o, i) => ['friend' + i, o])); return JSON.stringify(h) + (i < 0 ? '' : t.slice(i)); };
async function gather(name, small) {
  let o; try { o = log(name); } catch (e) { o = { report: 1, name, version: __VERSION__, broken: say(e), errors: bad.l, events: acts.l, strange: odd.l, net: diary }; }
  const text = JSON.stringify(o), strip = film(), [pic, film1, save, before] = await Promise.all([draw(c => caption(c, o)).then(c => blob(c, small ? .7 : .88)), blob(strip, .75), G.host ? Promise.race([G.keep?.take(), new Promise(ok => setTimeout(ok, 3000))]) : null, G.host ? G.past?.before(25) : null]);
  const f = { 'picture.jpg': pic, 'film.jpg': film1, 'log.json': new Blob([text]) }; try { if (save) f['save.txt'] = new Blob([clean(save)]); if (before) f['save before.txt'] = new Blob([clean(before)]); } catch (e) { err('report', e); } for (const k in f) if (!f[k]) delete f[k]; return f;
}

/* ---------- where they are kept ---------- */
let all = [], last = -1e9, dir = null, allowed = false; const heard = new Set(), tell = () => { for (const f of heard) f(); }, runName = () => String(G.save?.run || stamp()).replace(/[^\d. -]/g, '').slice(0, 24) || 'trip';
const list = () => [...all].sort((a, b) => b.at - a.at);
async function keep(name, files, extra) {                               // into the drawer of the browser, and into the folder when there is one
  let h = all.find(x => x.k === name); if (!h) { h = { k: name, run: runName(), at: Date.now(), km: Math.round(km() * 10) / 10, files: [], ...extra }; all.push(h); for (const o of list().slice(KEEP)) forget(o.k); } const anew = () => { if (h.out) h.out = h.out.filter(n => !(n in files)); }; for (const n in files) if (!h.files.includes(n)) h.files.push(n); anew(); await D.put(h, files); anew(); tell(); if (allowed) await flush(h); return h;
}
const forget = k => { all = all.filter(h => h.k !== k); tell(); return D.drop(k); }, etc = drawer('pepi-drive.folder');
let line = Promise.resolve(); const flush = h => line = line.then(() => write(h));
async function write(h) { if (!allowed) return; try { const run = await dir.getDirectoryHandle(h.run, { create: true }); h.out ||= []; for (const n of h.files) { if (h.out.includes(n)) continue; const b = await D.file(h.k, n); if (!b) continue; const f = await run.getFileHandle(`${h.k} ${n}`, { create: true }), w = await f.createWritable(); await w.write(b); await w.close(); h.out.push(n); } await D.head(h); } catch (e) { allowed = false; err('folder', e); tell(); } }
const flushAll = async () => { for (const h of list().reverse()) if (allowed && h.files.some(n => !h.out?.includes(n))) await flush(h); };
const folder = { get can() { return !window.pepiApp && typeof window.showDirectoryPicker === 'function'; }, get name() { return dir?.name || ''; }, get state() { return !dir ? 'none' : allowed ? 'on' : 'ask'; },
  async pick() { try { const d = await showDirectoryPicker({ id: 'pepi-drive', mode: 'readwrite', startIn: 'desktop' }); dir = d; allowed = true; for (const h of all) h.out = []; await etc.put({ k: 'dir', at: Date.now() }, { dir }); tell(); await flushAll(); } catch { /* changed their mind */ } tell(); },
  async allow() { try { allowed = await dir.requestPermission({ mode: 'readwrite' }) === 'granted'; } catch { allowed = false; } tell(); await flushAll(); tell(); }, async leave() { dir = null; allowed = false; await etc.drop('dir'); tell(); } };
const loaded = D.heads().then(l => { all.push(...l.filter(h => typeof h?.k === 'string' && Array.isArray(h.files) && !all.some(x => x.k === h.k))); tell(); });
etc.file('dir', 'dir').then(async d => { if (!d?.queryPermission) return; dir = d; allowed = await d.queryPermission({ mode: 'readwrite' }) === 'granted'; tell(); if (allowed) { await loaded; await flushAll(); } }).catch(() => {});
async function pack(ks) { const f = []; for (const h of list()) if (ks.includes(h.k)) for (const n of h.files) f.push([`${h.run}/${h.k} ${n}`, await D.file(h.k, n)]); return zip(f); }

/* ---------- in your own words ---------- */
const plain = t => String(t ?? '').replace(/[\u0000-\u0009\u000b-\u001f]/g, ' ').replace(/ {2,}/g, ' ').replace(/\n{2,}/g, '\n').trim().slice(0, 400);
function printed(im, tall, text) {                                       // the words under the picture. tall: how high it is without them
  const w = im.width, x0 = canvas(1, 1).getContext('2d'), font = `600 ${Math.round(Math.max(18, w / 58))}px system-ui, sans-serif`, step = Math.round(Math.max(18, w / 58) * 1.35), l = []; x0.font = font;
  for (const p of text ? text.split('\n') : []) { let s = ''; for (const word of p.split(' ').flatMap(t => t.match(/.{1,60}/gu) || [])) { const t = s ? s + ' ' + word : word; if (s && x0.measureText(t).width > w - 32) { l.push(s); s = word; } else s = t; } l.push(s); }
  const c = canvas(w, tall + (l.length ? l.length * step + 26 : 0)), x = c.getContext('2d'); x.fillStyle = '#e9dcc0'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, w, tall, 0, 0, w, tall); x.fillStyle = '#1b1713'; x.font = font; x.textBaseline = 'middle'; l.forEach((s, i) => x.fillText(s, 16, tall + 13 + step * (i + .5))); return c;
}
async function note(name, text) {
  const h = all.find(o => o.k === name); if (!h || (text = plain(text)) === (h.note || '')) return; const f = { 'note.txt': new Blob([text]) }, b = await D.file(name, 'picture.jpg'); if (b) try { const im = await createImageBitmap(b); h.tall ??= im.height; f['picture.jpg'] = await blob(printed(im, h.tall, text), .92); } catch (e) { err('note', e); } if (!f['picture.jpg']) delete f['picture.jpg']; h.note = text; await keep(name, f);
}
let shut = null; const box = Object.assign(document.createElement('div'), { id: 'bugnote', hidden: true }), words = Object.assign(document.createElement('textarea'), { rows: 3, maxLength: 400, id: 'bugwords', spellcheck: false }); box.innerHTML = '<label for="bugwords">What went wrong?</label><small><kbd>Enter</kbd> Save</small>'; box.children[0].after(words); document.body.append(box);
function ask() {                                                         // a promise of what was typed. The mouse stays with the game and nothing you type reaches it. Alone the world waits, with friends it goes on
  shut?.(); if (!document.body.classList.contains('playing')) return Promise.resolve(''); const mine = input.capture('note'), still = !G.net?.online && !G.paused, pushed = new Set(); if (still) G.paused = true; words.value = ''; box.hidden = false; words.focus({ preventScroll: true });
  return new Promise(ok => {
    shut = () => { shut = null; const t = words.value; box.hidden = true; words.onkeydown = words.onblur = null; words.blur(); if (mine) input.release('note'); if (still && !G.menu?.open) G.paused = false; ok(t); };
    words.onkeydown = e => { if (e.code === 'Escape') return void setTimeout(() => shut?.()); e.stopPropagation(); if (e.repeat && !pushed.has(e.code)) return e.preventDefault(); pushed.add(e.code); if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); shut(); } };      // a key held since before (driving) types nothing
    words.onblur = () => setTimeout(() => { if (shut && document.hasFocus()) words.focus({ preventScroll: true }); });
  });
}
on('lock', l => { if (!l) shut?.(); });

/* ---------- with friends ----------
   { t: 'bug', n: name, ask: 1 } goes round. Friends send their side to the host in small pieces { n, i, of, d }; the host passes everything on to the friend who pressed.
   { n, note } what the friend who pressed wrote, for the report the host has of it. */
const okName = s => typeof s === 'string' && /^[\d. -]{10,24}$/.test(s), open = new Map(), parts = new Map(), pressed = new Map();
const b64 = async b => { const a = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 24576) s += btoa(String.fromCharCode(...a.subarray(i, i + 24576))); return s; }, un64 = s => new Blob([Uint8Array.from(atob(s), c => c.charCodeAt(0))]), nap = ms => new Promise(r => setTimeout(r, ms));
async function send(name, who, b, to) {                                 // slowly, so that the game itself is not held up
  const d = await b64(b); if (d.length > MAX) return; const size = to === undefined ? 3400 : 30000, of = Math.ceil(d.length / size); for (let i = 0; i < of; i++) { if (!G.net?.online) return; if (to !== undefined) { const g = G.net.guests.get(to); if (!g?.in) return; for (let k = 0; k < 100 && g.link.buffered() > 60000; k++) await nap(50); } G.net.post({ t: 'bug', n: name, who, i, of, d: d.slice(i * size, (i + 1) * size) }, to); await nap(to === undefined ? 40 : 60); }
}
const whole = async (name, f) => zip(Object.entries(f).map(([n, b]) => [n, b]));
async function mate(name, who, b) { const o = open.get(name); if (!o) return; await o.own; await keep(name, { [who === 0 ? 'host.zip' : `friend ${who}.zip`]: b }); if (G.host && o.by && o.by !== who) await send(name, who, b, o.by); }
async function take(name, by) {                                         // host: a friend pressed 9.   friend: somebody asks for my side
  if (!G.host) return void send(name, G.net.slot, await whole(name, await gather(name, true))); const own = gather(name); open.set(name, { by, own: own.then(f => keep(name, f)) }); G.net.post({ t: 'bug', n: name, ask: 1 }, undefined, by); await send(name, 0, await whole(name, await own), by);
}
function hear(m, slot) {
  if (!okName(m.n)) return; if (m.ask) { if (G.host) { const p = pressed.get(slot) || { t: -1e9, n: 0 }; if (now() - p.t < WAIT || p.n > 40 || open.has(m.n)) return; pressed.set(slot, { t: now(), n: p.n + 1 }); } else if (now() - (pressed.get(0)?.t ?? -1e9) < 1500) return; else pressed.set(0, { t: now() }); return void take(m.n, slot).catch(e => err('report', e)); }
  if (typeof m.note === 'string') { const o = open.get(m.n); if (G.host && o?.by === slot && !o.said) { o.said = true; o.own.then(() => note(m.n, m.note)).catch(e => err('note', e)); } return; }
  if (!open.has(m.n) || !Number.isInteger(m.i) || !Number.isInteger(m.of) || m.of < 1 || m.of > 700 || typeof m.d !== 'string') return; const who = G.host ? slot : Number.isInteger(m.who) && m.who >= 0 && m.who < 6 ? m.who : 0, key = m.n + who; let P = parts.get(key); if (!m.i) parts.set(key, P = { of: m.of, l: [], size: 0 }); if (!P || P.l.length !== m.i || P.of !== m.of || (P.size += m.d.length) > MAX) return void parts.delete(key); P.l.push(m.d); if (P.l.length < P.of) return; parts.delete(key); try { mate(m.n, who, un64(P.l.join(''))).catch(e => err('report', e)); } catch { /* no picture, no harm */ }
}
async function report() {
  if (now() - last < WAIT || !G.me) return false; last = now(); const name = stamp(); G.sfx?.play('instant_photo', null, .5); const own = gather(name); open.set(name, { by: 0, own: own.then(f => keep(name, f, { players: G.players.size })) }); if (G.net?.online && G.players.size > 1) G.net.post({ t: 'bug', n: name, ask: 1 });
  if (!G.host && G.net?.online) own.then(async f => send(name, G.net.slot, await whole(name, f))).catch(e => err('report', e)); const own1 = open.get(name).own; ask().then(async t => { await own1; if (plain(t)) { await note(name, t); if (!G.host && G.net?.online) G.net.post({ t: 'bug', n: name, note: plain(t) }); } const n = all.filter(h => h.run === runName()).length; G.tell?.(`Bug report ${n} saved. ` + (allowed ? 'It is in your folder.' : 'Files: Esc, Bug reports.'), 5); }).catch(e => err('note', e)); await own1; return name;
}
addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA)$/.test(e.target?.tagName || '') || !(e.code === 'Digit9' || e.code === 'Numpad9') || G.dances?.open) return; if (document.body.classList.contains('playing')) e.preventDefault(); report().catch(x => err('report', x)); });
on('ready', () => { if (G.net) G.net.onbug = hear; if (G.host) G.save.run ||= stamp().slice(0, 16); });
G.report = { now: report, list, on: f => { heard.add(f); }, pic: k => D.file(k, 'picture.jpg'), note, get asking() { return !!shut; }, zip: pack, forget, folder, stamp };
