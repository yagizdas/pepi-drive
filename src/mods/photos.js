// The instant camera. It takes a real picture of what is in front of it, and the photo comes out at the top, a thing like any other: it develops in your hand, fits a pocket, hangs on doors and walls (keepsakes.js), can be sold.
//   snapper: state.left pictures, state.tm = { at, by } while the self-timer runs. photo: state.k the name of its picture, state.t when it was taken, state.s what is on it. Slot of the camera a fresh photo sits in: 'out'
// Only the names travel with the things. The pictures (JPEG, 25 to 50 kB) lie in the browser's own drawer (IndexedDB), on the computer of everybody on the trip; who has not got one asks the host for it.
// Whoever presses the button draws the picture: G.photos.shoot(). The host does the rest: G.bagActs.snap, timer, takeout, film.
//   G.photos = { list() all pictures kept here, newest first, get(k), trip() names of this trip, card(k) a picture with its white edge as a canvas, forget(k), on(f) }
import * as T from 'three';
import { G, LAYER, layers, system, on, emit, get, is, spawn, remove, mount, unmount, touch, act } from '../core.js';
import { grab, drop } from '../player.js';
import { input } from '../input.js';
import { PROPS, shaped } from '../art/props.js';
import { clamp, damp, lerp, smooth, PI } from '../lib.js';

const PIX = 400, BIG = 720, FOV = 46, ROLL = 10, TRIP = 60, KEEP = 240, WAIT = 8, SLOW = 15, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), d = V(), n = V(), q = new T.Quaternion(), eu = new T.Euler(0, 0, 0, 'YXZ'), m4 = new T.Matrix4(), box = new T.Frustum(), UP = V(0, 1, 0), HALF = new T.Quaternion(0, 1, 0, 0), HEAD = 'data:image/jpeg;base64,', snd = (s, p, v = 1, r = 1) => G.sfx.play(s, p, v, r);
const cams = new Set(), cards = new Set(), okName = k => typeof k === 'string' && /^[a-z0-9]{10}$/.test(k), okPic = t => typeof t === 'string' && t.length > 400 && t.length < 100000 && t.startsWith('/9j/') && /^[A-Za-z0-9+/=]+$/.test(t);
const LENS = [.012, -.02, .078], OUT = [0, .0915, -.026];                    // on the drawing: where it looks from, and the middle of a photo that has come out

/* ---------- the drawer ---------- */
const have = new Map(), heard = new Set(); let base = null, ready = null;  // name -> { k, d, at, km }
const open = () => base ||= new Promise(ok => { try { const r = indexedDB.open('pepi-drive.photos', 1); r.onupgradeneeded = () => r.result.createObjectStore('pics', { keyPath: 'k' }); r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => ok(null); } catch { ok(null); } });
const drawer = async (mode, f) => { const db = await open(); if (db) try { const t = db.transaction('pics', mode); f(t.objectStore('pics')); await new Promise(ok => { t.oncomplete = t.onerror = t.onabort = ok; }); } catch { /* private window: they last as long as the page */ } };
const load = () => ready ||= drawer('readonly', s => { s.getAll().onsuccess = e => { for (const o of e.target.result || []) if (okName(o?.k) && okPic(o.d) && !have.has(o.k)) have.set(o.k, o); }; }).then(tell);
const list = () => [...have.values()].sort((x, y) => y.at - x.at), tell = () => { for (const f of heard) f(); };
function put(k, data, km) {
  if (have.has(k)) return; const o = { k, d: data, at: Date.now(), km: Math.round((km ?? where()) * 10) / 10 }; have.set(k, o); const old = list().slice(KEEP).filter(p => !(G.save?.photos || []).includes(p.k)); for (const p of old) have.delete(p.k); drawer('readwrite', s => { s.put(o); for (const p of old) s.delete(p.k); }); tell();
}
const forget = k => { have.delete(k); drawer('readwrite', s => s.delete(k)); tell(); }, where = () => Math.max(0, ((G.me?.pos.z || 0) + G.origin.z) / 1000);
const image = new Map(); function img(k) { let i = image.get(k); if (i) return i; const o = have.get(k); if (!o) return null; i = new Image(); i.src = HEAD + o.d; image.set(k, i); if (image.size > 90) image.delete(image.keys().next().value); return i; }

/* ---------- sending them round ---------- */
const parts = new Map(), asked = new Map(), owed = new Map();
function send(k, data) { if (!G.net?.online) return; if (G.host) return G.net.post({ t: 'pic', k, d: data }); const N = Math.ceil(data.length / 3400); for (let i = 0; i < N; i++) G.net.post({ t: 'pic', k, i, n: N, d: data.slice(i * 3400, (i + 1) * 3400) }); }
function want(k) { const t = asked.get(k) || 0; if (G.host || !G.net?.online || !G.net.post || G.time - Math.abs(t) < 4) return; asked.set(k, G.time); G.net.post({ t: 'pic', k, ask: 1 }); }
function incoming(m, slot) {
  if (!okName(m.k)) return; if (!G.host) return void (okPic(m.d) && put(m.k, m.d));
  if (m.ask) { const o = have.get(m.k), key = slot + m.k; if (!o) return void owed.set(key, [slot, m.k]); if (G.time - (asked.get(key) ?? -9) < 3) return; asked.set(key, G.time); return G.net.post({ t: 'pic', k: m.k, d: o.d }, slot); }
  const N = m.n, i = m.i; if (!Number.isInteger(N) || N < 1 || N > 30 || !Number.isInteger(i) || typeof m.d !== 'string' || !(G.save?.photos || []).includes(m.k) && !waiting.has(m.k)) return; let P = parts.get(slot); if (!P || P.k !== m.k) { if (i) return; parts.set(slot, P = { k: m.k, n: N, l: [] }); } if (P.l.length !== i || P.n !== N) return; P.l.push(m.d); if (P.l.length < N) return;
  parts.delete(slot); const data = P.l.join(''); if (!okPic(data) || have.has(m.k)) return; put(m.k, data); G.net.post({ t: 'pic', k: m.k, d: data }, undefined, slot); for (const [key, [s, k]] of owed) if (k === m.k) owed.delete(key);
}
const waiting = new Set();                                              // names a friend has just announced

/* ---------- taking one ---------- */
let film = null, bytes = null, eye = null; const canvas = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
function target() { const t = new T.WebGLRenderTarget(BIG, BIG, { samples: 4 }); t.isXRRenderTarget = true; t.texture.colorSpace = T.SRGBColorSpace; t.texture.internalFormat = 'RGBA8'; return t; }      // like the mirrors: light and colours as in the big picture, no shader is built anew
function lens(e, own) {                                                 // the eye of the camera: yours when you hold it, else where it stands, turned a little towards whoever poses for it
  const c = eye ||= new T.PerspectiveCamera(FOV, 1, .06, 1500); c.far = G.camera.far; c.fov = FOV; if (own) { c.position.copy(G.camera.position); c.quaternion.copy(G.camera.quaternion); } else {
    shaped('snapper'); e.mesh.updateWorldMatrix(true, false); c.position.set(...LENS).add(PROPS.snapper.off).applyMatrix4(e.mesh.matrixWorld); d.set(0, 0, 1).transformDirection(e.mesh.matrixWorld); const face = d.clone(); let l = 0, wide = 0, near = 0; b.set(0, 0, 0); const pts = [];
    for (const p of G.players.values()) { a.copy(p.pos); a.y += p.seat ? -.15 : .3; const w = a.clone().sub(c.position), far = w.length(); if (p.dead || far < .5 || far > 15 || w.dot(face) < far * .5) continue; near = Math.max(near, Math.atan(.42 / far)); pts.push(w.normalize()); b.add(w); l++; } if (l) { b.normalize(); const an = b.angleTo(face), k = an > 1e-3 ? Math.min(1, .62 / an) : 1; d.copy(face).lerp(b, k).normalize(); for (const w of pts) wide = Math.max(wide, w.angleTo(d) + near); }
    c.fov = clamp(wide * 2 * 57.3 + 12, 50, 84); c.up.copy(UP); c.lookAt(a.copy(c.position).add(d)); } c.updateProjectionMatrix(); c.updateMatrixWorld(true); return c;
}
/* what is on it: names of what somebody would pay for. In the picture, big enough, nothing in front of it */
const NAME = e => e.ape ? 'ape' : e.kind === 'raider' ? 'raider' : e.kind === 'loco' ? 'train' : e.kind === 'paver' || e.kind === 'liner' ? 'machine' : e.kind.startsWith('sag_') && e.state.mode !== 'dead' ? e.kind : null, SIZE = { ape: 1, raider: .8, train: 2.4, machine: 4 };
const PAY = { ape: 22, train: 16, machine: 12, raider: 10, sag_heaver: 8, sag_trundle: 7, sag_limpet: 6, sag_skitter: 5, sag_pilfer: 5, sag_napper: 5, sag_dawdler: 4 };
function seen(c) {
  box.setFromProjectionMatrix(m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); const out = new Map(), t = Math.tan(c.fov * PI / 360); for (const e of G.ents.values()) { const k = NAME(e); if (!k || e.state.m === 'dead') continue; e.mesh.getWorldPosition(a); a.y += k === 'train' ? 1.6 : k === 'raider' ? .5 : .2; const far = a.distanceTo(c.position), r = SIZE[k] || .7, big = r / Math.max(.1, far) / t; if (!box.containsPoint(a) || big < .055 || far > 160) continue;
    const h = G.phys.castRay(new G.R.Ray(c.position, d.copy(a).sub(c.position).normalize()), Math.max(.1, far - r), true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), undefined, e.body || undefined, k => { const o = k.parent()?.userData; return o !== e && !(e.mount && o?.id === e.mount.to) && o?.id !== G.me.seat?.to; }); if (h) continue; if (!(out.get(k) > big)) out.set(k, big); }
  return [...out].sort((x, y) => (PAY[y[0]] || 0) - (PAY[x[0]] || 0)).slice(0, 5).map(x => x[0]);
}
function shoot(e, own) {                                                // one more drawing of the world, right now. Gives { s, data: a promise of the JPEG }
  const R = G.renderer, c = lens(e, own), was = R.getRenderTarget(), sh = R.shadowMap.autoUpdate, L = G.gunview?.light, me = G.me, off = [...(G.ownHands || []), e.mesh], on1 = off.map(o => o.visible), root = me.crew?.root, up = root?.visible; film ||= target(); bytes ||= new Uint8Array(BIG * BIG * 4); const s = seen(c);
  if (L) { flash.on = true; L.color.set('#fffaf0'); L.distance = 30; L.position.copy(c.position).addScaledVector(UP, .05); const h = G.phys.castRay(new G.R.Ray(c.position, d.set(0, 0, -1).applyQuaternion(c.quaternion)), 6, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), undefined, e.body || undefined), near = clamp((h ? h.timeOfImpact : 6) / 3.2, .16, 1), inside = own && me.seat; L.intensity = lerp(inside ? 0 : 22, inside ? 1.5 : 90, clamp(Math.max(G.weather?.night || 0, inside ? 0 : G.indoors || 0))) * (inside ? 1 : near ** 1.5); }      // through a windscreen a flash only lights up the dirt on it
  for (const o of off) o.visible = false; if (root) root.visible = !own && !me.dead && !me.limp; R.shadowMap.autoUpdate = false; R.setRenderTarget(film); const all = () => R.render(G.scene, c); G.exact ? G.exact(all) : all(); R.setRenderTarget(was); R.shadowMap.autoUpdate = sh; off.forEach((o, i) => { o.visible = on1[i]; }); if (root) root.visible = up;
  if (L) L.intensity = own ? 190 : 260; const data = R.readRenderTargetPixelsAsync(film, 0, 0, BIG, BIG, bytes).then(develop); return { s, data };
}
const flash = { on: false, glare: null };
function develop() {                                                    // the colours of such a film: soft blacks, warm light, a little green in the shadows, dark corners, grain
  const big = canvas(BIG), g = big.getContext('2d'), im = g.createImageData(BIG, BIG), row = BIG * 4; for (let y = 0; y < BIG; y++) im.data.set(bytes.subarray((BIG - 1 - y) * row, (BIG - y) * row), y * row); for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; g.putImageData(im, 0, 0);
  const c = canvas(PIX), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(big, 0, 0, PIX, PIX); const p = x.getImageData(0, 0, PIX, PIX), D = p.data; for (let i = 0, y = 0; y < PIX; y++) for (let k = 0; k < PIX; k++, i += 4) {
    let r = D[i] / 255, h = D[i + 1] / 255, l = D[i + 2] / 255; const o = r * .3 + h * .59 + l * .11, dark = (1 - o) * (1 - o), dx = k / PIX - .5, dy = y / PIX - .5, v = 1 - .62 * Math.pow((dx * dx + dy * dy) * 2, 1.5), z = (Math.random() - .5) * .035; r = o + (r - o) * .92; h = o + (h - o) * .92; l = o + (l - o) * .86;
    const s = t => { t = clamp(t * v * 1.05); return t + t * (1 - t) * (t - .42) * .55; }; D[i] = 255 * (.052 + .93 * s(r) + o * .022 + z); D[i + 1] = 255 * (.056 + .915 * s(h) + dark * .012 + z); D[i + 2] = 255 * (.062 + .85 * s(l) + dark * .02 + z); } x.putImageData(p, 0, 0); return c.toDataURL('image/jpeg', .82).slice(HEAD.length);
}
const name = () => Array.from(crypto.getRandomValues(new Uint8Array(10)), v => 'abcdefghijklmnopqrstuvwxyz0123456789'[v % 36]).join('');
let due = null, busy = 0;                                               // the picture is taken at the very end of the frame, when everything is where it will be seen
const press = (e, own) => { if (due || G.time < busy) return false; if (!(e.state.left > 0)) { busy = G.time + .5; const pack = own && G.pockets?.bag(G.me)?.items.some(o => o?.kind === 'filmpack'); if (pack) { act(G.pockets.bag(G.me), 'film', e.id); busy = G.time + 1; } else snd('click', G.me.eye, 1, 1.4); return false; } busy = G.time + 2.6; due = { e, own }; return true; };
function take() {
  const { e, own } = due; due = null; if (e.gone) return; const k = name(), at = own ? G.camera.position : e.mesh.getWorldPosition(V()), { s, data } = shoot(e, own); snd('instant_photo', at, 1); act(G.pockets.bag(G.me), 'snap', { e: e.id, k, s, km: +where().toFixed(1), at: [fine(eye.position.x + G.origin.x), fine(eye.position.y), fine(eye.position.z + G.origin.z)], d: a.set(0, 0, -1).applyQuaternion(eye.quaternion).toArray().map(fine) }); if (own) { G.combat?.jolt?.(.02, 0); kick = 1; }
  data.then(t => { if (!okPic(t)) return; put(k, t); send(k, t); }).catch(err => console.error('[photo]', err));
}
const fine = v => +v.toFixed(3); let kick = 0;

/* ---------- the host ---------- */
const slotted = e => { for (const c of cards) if (c.mount?.to === e.id && c.mount.slot === 'out') return c; return null; }, vec = v => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite), close = (p, e) => { e.mesh.getWorldPosition(b); return b.distanceTo(p.eye) < 4.5; };
on('ready', () => {
  if (!G.bagActs) return; const A = G.bagActs, cam = id => { const e = Number.isInteger(id) && get(id); return e?.kind === 'snapper' && !e.gone ? e : null; };
  A.snap = (p, o) => {
    const e = o && cam(o.e), mine = e && (p.held === e.id || e.state.tm?.by === p.id && G.time > e.state.tm.at - 1); if (!mine || !okName(o.k) || !(e.state.left > 0) || G.time - (e.shot ?? -9) < 1.6 || !vec(o.at) || !vec(o.d)) return; e.shot = G.time; const S = G.save ||= {}, L = S.photos ||= []; if (L.includes(o.k)) return; const old = slotted(e); if (old) { unmount(old, [0, .8, 0]); }
    e.state.left--; delete e.state.tm; touch(e); L.push(o.k); if (L.length > TRIP) L.shift(); waiting.add(o.k); shaped('snapper'); const f = spawn('photo', { pos: e.p.toArray(), state: { k: o.k, t: +G.time.toFixed(2), s: (Array.isArray(o.s) ? o.s : []).filter(k => Object.hasOwn(PAY, k)).slice(0, 5), km: Number.isFinite(o.km) ? o.km : 0 } }); mount(f, e, 'out', a.set(...OUT).add(PROPS.snapper.off).toArray(), [0, 1, 0, 0]);
    a.set(o.at[0] - G.origin.x, o.at[1], o.at[2] - G.origin.z); if (a.distanceTo(e.p) > 6) a.copy(p.eye); const dir = V(...o.d); if (dir.lengthSq() < .1) dir.copy(p.dir); dir.normalize(); const at = a.clone(); emit('flashed', p, at); G.mobs?.dazzle?.(at, dir); emit('noise', at, .3, p); G.tally?.add('photos');
  };
  A.takeout = (p, id) => { const e = cam(id), f = e && slotted(e); if (!f || e.holder && p.held !== e.id || !close(p, e)) return; unmount(f, [0, 0, 0]); if (p.held === e.id && !G.stash(p)) { drop(p); } if (p.held) return; grab(p, f); snd('paper', p.eye, .6, 1.3); };
  A.timer = (p, id) => { const e = cam(id); if (!e || e.holder || !close(p, e)) return; if (e.state.tm) delete e.state.tm; else if (e.state.left > 0) e.state.tm = { at: +(G.time + WAIT).toFixed(2), by: p.id }; else return; snd('click', p.eye, .8, 1.2); touch(e); };
  A.film = (p, id) => { const e = cam(id), B = G.pockets.bag(p), pack = B?.items.find(o => o?.kind === 'filmpack'); if (!e || p.held !== e.id || e.state.left > 0 || !pack) return; remove(pack); touch(B); e.state.left = ROLL; touch(e); snd('gun_load', p.eye, .6, 1.35); };
  if (G.net) G.net.onpic = incoming; G.net?.share?.('flashed', 'ap'); load();
});
on('grab', (p, e) => { if (G.host && e.kind === 'snapper' && e.state.tm) { delete e.state.tm; touch(e); } });
on('flashed', (p, at) => { if (p === G.me || !at) return; const L = G.gunview?.light; if (L) { flash.on = true; L.color.set('#fffaf0'); L.distance = 30; L.position.copy(at); L.intensity = 200; } });
// what a photo is worth to somebody who buys one: something rare on it, and not the tenth of the same. The hole in the casino pays it (scrap.js: cheap)
const value = e => { const N = G.save?.sold || {}; let v = 1; for (const k of e.state.s || []) v = Math.max(v, Math.round((PAY[k] || 1) / (1 + (N[k] || 0) * .8))); return v; };
on('sold', e => { if (!G.host || e?.kind !== 'photo') return; const N = (G.save ||= {}).sold ||= {}; for (const k of e.state.s || []) N[k] = (N[k] || 0) + 1; });

/* ---------- what the keys do ---------- */
const D = G.defs.snapper, F = G.defs.photo, look = { id: 'finder', key: 'Mouse2', icon: 'eye', text: 'Look through it', hold: 9, shown: 1 };
D.uses = (e, p, L) => { const l = [{ id: 'snap', key: 'Mouse0', icon: 'eye', text: 'Take a photo', run: () => press(e, true) }, look]; if (slotted(e)) l.push({ id: 'takeout', key: 'KeyE', icon: 'hand', text: 'Take out the photo', run: () => act(G.pockets.bag(p), 'takeout', e.id) }); return l; };
D.actions = (e, p, held) => { if (held || e.holder) return []; if (slotted(e)) return [{ id: 'takeout', key: 'KeyE', icon: 'hand', text: 'Take out the photo', run: () => act(G.pockets.bag(p), 'takeout', e.id) }]; return e.state.left > 0 ? [{ id: 'timer', key: 'KeyE', icon: 'turn', text: e.state.tm ? 'Stop the self-timer' : 'Self-timer', run: () => act(G.pockets.bag(p), 'timer', e.id) }] : []; };
F.uses = () => [{ id: 'near', key: 'Mouse2', icon: 'eye', text: 'Look closer', hold: 9, shown: 1 }, { id: 'none', key: 'Mouse0', icon: null, run() {} }];
F.actions = (e, p, held) => { const c = e.mount?.slot === 'out' && get(e.mount.to); return c && !held && !c.holder ? ['KeyE', 'Mouse0'].map(key => ({ id: 'takeout', key, icon: 'hand', text: key === 'KeyE' ? 'Take out the photo' : '', run: () => act(G.pockets.bag(p), 'takeout', c.id) })) : []; };
F.value = value; F.face = e => e.state.k ? e.state.k + (have.has(e.state.k) ? Math.round(grown(e) * 2) : '-') : '';

/* ---------- the photo itself ---------- */
const grown = e => e.state.t === undefined ? 1 : clamp((G.time - e.state.t - 2) / SLOW), W = .092, plane = new T.PlaneGeometry(W, W), tapeGeo = new T.PlaneGeometry(.042, .016); let blank = null, tape = null;
const paper = map => new T.MeshStandardMaterial({ map, emissiveMap: map, color: '#8f8f8f', emissive: '#fff', emissiveIntensity: .07, roughness: .42 }), skin = c => { const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
const empty = () => blank ||= (() => { const c = canvas(8), x = c.getContext('2d'); x.fillStyle = '#4d5a55'; x.fillRect(0, 0, 8, 8); return paper(skin(c)); })();
const ready1 = new Map();                                               // finished pictures, shared: name -> { m, n }
{ const model = F.model; F.model = e => { const r = model(e), m = new T.Mesh(plane, empty()); m.name = 'print'; shaped('photo'); m.position.set(0, .0125, .0016).add(PROPS.photo.off); m.receiveShadow = true; r.add(m); const t = new T.Mesh(tapeGeo, tape ||= new T.MeshStandardMaterial({ color: '#cdbf93', roughness: .8, transparent: true, opacity: .82, depthWrite: false })); t.position.set(.004, .064, .0024).add(PROPS.photo.off); t.rotation.z = .07; t.visible = false; t.userData.ghost = true; t.raycast = () => {}; r.add(t); r.userData.print = m; r.userData.tape = t; return r; }; }
function drop1(e) { const o = e.print; if (!o) return; e.print = null; if (o.own) { o.own.map.dispose(); o.own.dispose(); } if (o.k && o.shared) { const s = ready1.get(o.k); if (s && --s.n < 1) { s.m.map.dispose(); s.m.dispose(); ready1.delete(o.k); } } const m = e.mesh?.userData.print; if (m) m.material = empty(); }
function face(e, far) {                                                 // which picture is on it now
  const m = e.mesh.userData.print, k = e.state.k; if (!m) return; if (far > 26 || !k) { if (e.print) drop1(e); return; } if (e.print?.shared || far > 18 && !e.print) return; if (!have.has(k)) { want(k); return; } const i = img(k); if (!i?.complete || !i.naturalWidth) return; const g = grown(e);
  if (g >= 1) { drop1(e); let s = ready1.get(k); if (!s) { const c = canvas(PIX); c.getContext('2d').drawImage(i, 0, 0, PIX, PIX); s = { m: paper(skin(c)), n: 0 }; ready1.set(k, s); } s.n++; m.material = s.m; e.print = { k, shared: 1 }; return; }
  const o = e.print ||= { k, own: paper(skin(canvas(PIX))), g: -1 }; if (g - o.g < .012 && o.g >= 0) return; o.g = g; const x = o.own.map.image.getContext('2d'); x.globalAlpha = 1; x.fillStyle = `rgb(${lerp(70, 116, g)},${lerp(82, 108, g)},${lerp(78, 92, g)})`; x.fillRect(0, 0, PIX, PIX); x.globalAlpha = Math.pow(g, 1.25); x.drawImage(i, 0, 0, PIX, PIX); x.globalAlpha = 1; o.own.map.needsUpdate = true; m.material = o.own;
}
// the little window at the back says how many are left, the lamp in front blinks while it counts down
const digits = new Map(), digit = v => { if (!digits.has(v)) { const c = canvas(64, 48), x = c.getContext('2d'); x.fillStyle = '#17191b'; x.fillRect(0, 0, 64, 48); x.fillStyle = v ? '#e9dfc4' : '#d0452f'; x.font = '800 40px "DIN Condensed","Arial Narrow",Arial,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(String(v), 32, 26); digits.set(v, paper(skin(c))); } return digits.get(v); };
{ const model = D.model, num = new T.PlaneGeometry(.018, .0128), dot = new T.SphereGeometry(.0042, 10, 8), RED = new T.MeshBasicMaterial({ color: '#ff4a2a', toneMapped: false }); D.model = e => { const r = model(e), m = new T.Mesh(num, digit(10)), l = new T.Mesh(dot, RED); shaped('snapper'); m.position.set(.046, -.018, -.0506).add(PROPS.snapper.off); m.rotation.y = PI; l.position.set(-.053, .037, .0525).add(PROPS.snapper.off); l.visible = false; for (const o of [m, l]) o.userData.ghost = true; m.raycast = l.raycast = () => {}; r.add(m, l); r.userData.num = m; r.userData.lamp = l; return r; }; }
on('spawn', e => { if (e.kind === 'snapper') cams.add(e); else if (e.kind === 'photo') cards.add(e); }); on('remove', e => { if (cams.delete(e)) { const f = G.host && slotted(e); if (f) unmount(f); } if (cards.delete(e)) drop1(e); });

/* ---------- in the hands: held still in front of you, up to the eye with the right button ---------- */
const S = { e: null, up: 0, k: 0, bob: 0, sx: 0, sy: 0, yaw: 0, pitch: 0, on: false, frame: null };
const css = '#finder{position:fixed;inset:0;z-index:1;pointer-events:none;opacity:0;--s:min(74vh,86vw)}#finder i{position:absolute;left:50%;top:50%;width:var(--s);height:var(--s);transform:translate(-50%,-50%);border-radius:3.2vmin;box-shadow:0 0 0 200vmax #070605,inset 0 0 5vmin 1vmin #070605cc}#finder b{position:absolute;left:50%;top:50%;width:calc(var(--s)*.86);height:calc(var(--s)*.86);transform:translate(-50%,-50%);--c:#f2e7c8b0;background:linear-gradient(var(--c),var(--c)) 0 0/5vmin 2px,linear-gradient(var(--c),var(--c)) 0 0/2px 5vmin,linear-gradient(var(--c),var(--c)) 100% 0/5vmin 2px,linear-gradient(var(--c),var(--c)) 100% 0/2px 5vmin,linear-gradient(var(--c),var(--c)) 0 100%/5vmin 2px,linear-gradient(var(--c),var(--c)) 0 100%/2px 5vmin,linear-gradient(var(--c),var(--c)) 100% 100%/5vmin 2px,linear-gradient(var(--c),var(--c)) 100% 100%/2px 5vmin;background-repeat:no-repeat}#finder u{position:absolute;inset:0;background:#fffdf4;opacity:0}body.finder :is(#dot,#hints,#coach,#errands,#step,#toast,#held),body.closer #hints{opacity:0!important}';
const finder = v => { if (v) G.scoped = 'photo'; if (v === S.on) return; S.on = v; S.frame.style.opacity = v ? 1 : 0; document.body.classList.toggle('finder', v); if (!v && G.scoped === 'photo') G.scoped = false; };
system({ name: 'photos.hold', order: 60.7,
  init() { document.head.append(Object.assign(document.createElement('style'), { textContent: css })); S.frame = document.createElement('div'); S.frame.id = 'finder'; S.frame.append(document.createElement('i'), document.createElement('b'), document.createElement('u')); document.body.append(S.frame); },
  frame(dt) {
    dt = Math.min(dt, .05); const p = G.me, L = G.gunview?.light; if (flash.on && L && L.intensity <= 0) { flash.on = false; L.color.set('#ffc06a'); L.distance = 14; }
    const h = p && !p.dead && !p.limp && !G.view && !G.chase ? get(p.held) : null, e = h && (h.kind === 'snapper' || h.kind === 'photo') && h.mesh ? h : null; if (S.e !== e) { if (S.e?.mesh && !S.e.gone) S.e.mesh.visible = true; S.e = e; S.up = 0; S.k = 0; document.body.classList.remove('closer'); } if (!e) return finder(false); const cam = e.kind === 'snapper';
    S.up = Math.min(1, S.up + dt / .3); S.k = clamp(S.k + (input.held('Mouse2') && !input.owner ? dt : -dt) / .2); const k = smooth(0, 1, S.k), dy = Math.atan2(Math.sin(p.yaw - S.yaw), Math.cos(p.yaw - S.yaw)), dx = p.pitch - S.pitch; S.yaw = p.yaw; S.pitch = p.pitch; S.sx = damp(S.sx, clamp(dy / Math.max(dt, .004) * .012, -.06, .06), 10, dt); S.sy = damp(S.sy, clamp(dx / Math.max(dt, .004) * .012, -.05, .05), 10, dt); const run = p.seat ? 0 : Math.hypot(p.vel.x, p.vel.z), bk = clamp(run / 6) * (1 - k); S.bob += run * dt * 2.1 * (p.grounded ? 1 : .2); kick = damp(kick, 0, 9, dt);
    const low = 1 - smooth(0, 1, S.up), end = cam ? [0, -.028, -.17] : [0, -.004, -.185], at = cam ? [.045, -.158, -.33] : [.085, -.105, -.3]; a.set(lerp(at[0], end[0], k) + S.sx * (1 - k) + Math.sin(S.bob) * .01 * bk, lerp(at[1], end[1], k) + S.sy * (1 - k) - Math.abs(Math.cos(S.bob)) * .012 * bk - low * .25 + kick * .006, lerp(at[2], end[2], k));
    e.mesh.position.copy(a).applyQuaternion(G.camera.quaternion).add(G.camera.position); q.setFromEuler(eu.set(cam ? lerp(.3, 0, k) - low * .7 + kick * .05 : lerp(-.12, 0, k) - low * .7, (cam ? lerp(.05, 0, k) : lerp(-.16, 0, k)) + S.sx * .8, (cam ? 0 : lerp(-.05, 0, k)) - S.sx * .5)); e.mesh.quaternion.copy(G.camera.quaternion).multiply(q); if (cam) e.mesh.quaternion.multiply(HALF); const u = e.mesh.userData.solid; if (u && u !== e.mesh) { u.position.set(0, 0, 0); u.quaternion.identity(); }
    const see = cam && k > .86; finder(see); document.body.classList.toggle('closer', !cam && k > .3); e.mesh.visible = !see; e.mesh.updateMatrixWorld(true); if (see) { const c = G.camera, z = Math.tan(c.fov * PI / 360) * (Math.min(.74 * innerHeight, .86 * innerWidth) / innerHeight) / Math.tan(FOV * PI / 360); if (Math.abs(c.zoom - z) > .001) { c.zoom = z; c.updateProjectionMatrix(); } }
  } });
/* ---------- last of all: the shutter. And the photos: which one shows what, which one is still coming out ---------- */
let slow = 0; const beeped = new WeakMap();
system({ name: 'photos', order: 99.6, frame(dt) {
  const p = G.me; if (!p) return; let mine = false; if (due) take(); if (S.frame) { const u = S.frame.lastChild, o = Math.max(0, (+u.style.opacity || 0) - dt * 4); if (kick > .97 && S.on) u.style.opacity = .9; else if (+u.style.opacity) u.style.opacity = o; }
  for (const e of cams) {
    const { num, lamp } = e.mesh.userData, m = digit(clamp(e.state.left ?? 0, 0, ROLL)); if (num.material !== m) num.material = m; const T1 = e.state.tm; if (!T1) { lamp.visible = false; continue; } const left = T1.at - G.time, step = left > 3 ? 1 : left > .9 ? .33 : 9, at = Math.floor(left / step) * (step === 1 ? 1 : .01); lamp.visible = left < .9 || left % step > step * .55; if (beeped.get(e) !== at) { beeped.set(e, at); if (left > .1) snd('beep', e.mesh.getWorldPosition(V()), .5, left < .9 ? 1.5 : 1.2); }
    if (T1.by === p.id) { if (left < 1) mine = true; if (left <= 0 && !e.shut) { e.shut = G.time; press(e, false); if (due) take(); } } else if (G.host && left < -3) { delete e.state.tm; touch(e); } if (e.shut && G.time - e.shut > 2) e.shut = 0;
  }
  if (mine) G.mirror = true;                                            // net.js draws your own body, too, so that you are on it
  for (const e of cards) if (e.mount?.slot === 'out') { const k = smooth(0, 1, clamp((G.time - (e.state.t ?? -9) - .35) / 1.75)); if (k < 1 || e.rose !== e.mount.to) { e.rose = k < 1 ? 0 : e.mount.to; e.mesh.position.y = e.mount.pos[1] - .094 * (1 - k); e.mesh.scale.y = lerp(.72, 1, k); } } else if (e.rose) { e.rose = 0; e.mesh.scale.y = 1; }
  if ((slow -= dt) > 0) return; slow = .16; for (const e of cards) { const u = e.mesh.userData; if (u.tape) u.tape.visible = !!e.state.hung || e.state.kp === 'wall'; if (e.mount && get(e.mount.to)?.kind === 'satchel') { if (e.print && !e.print.shared && grown(e) >= 1) drop1(e); continue; } face(e, e.mesh.getWorldPosition(b).distanceTo(G.camera.position)); }
} });
on('unmount', e => { if (e.kind === 'photo') { e.mesh.scale.y = 1; e.rose = 0; } });

/* ---------- for the menu and the last page ---------- */
function card(k, w = 1) { const i = img(k); if (!i) return null; const c = canvas(PIX * 1.174 * w, PIX * 1.435 * w), x = c.getContext('2d'), m = PIX * .087 * w; x.fillStyle = '#e4ddcc'; x.fillRect(0, 0, c.width, c.height); x.drawImage(i, m, m, PIX * w, PIX * w); return c; }
G.photos = { list, get: k => have.get(k), src: k => have.has(k) ? HEAD + have.get(k).d : '', trip: () => (G.save?.photos || []).filter(k => have.has(k)), all: load, card, img, forget, shoot, press, seen, lens, value, grown, slotted, on: f => heard.add(f), have, PAY, S };
