// A turning look at something that is not there: what the developer page would bring, before it is brought. Nothing enters the world, it is only drawn: one thing at a time, beside the list, while the mouse is on its name.
//   G.peek = { show(id, column) id: a kind, or the body of a car or trailer; column: the element it stands beside, hide(), build(id) the model alone }
import * as T from 'three';
import { TRAILERS } from '../cardata.js';
import { K } from '../carwreck.js';
import { G, system } from '../core.js';
import { Herd, RIG, pose, P as POSE } from '../art/mobs.js';
import { PI } from '../lib.js';

const RES = 520, SIZE = 280, FOV = 26, KEPT = 30, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const ghost = (kind, state) => ({ id: -1, kind, def: G.defs[kind], state: { ...structuredClone(G.defs[kind].state || {}), ...state }, mount: null, holder: null, body: null, mesh: null, p: V(), q: new T.Quaternion(), p0: V(), q0: new T.Quaternion(), ghost: true });      // like goal.js: enough of a thing for its own model function
const made = (kind, state) => { const e = ghost(kind, state); e.mesh = e.def.model(e); return e; };

/* ---------- the models ---------- */
function* carSteps(body, o = {}) {                                                    // a new one, with everything it leaves the factory with (vehicles.js: buildCar)
  const c = G.cars[body] || TRAILERS[body], g = made(c.trailer ? 'trailer' : 'car', { body, paint: o.paint || c.paint, dirt: .05, rust: 0, temp: 20, ...o.state, tank: { cap: c.tank || 0, mix: {} }, oil: { cap: c.oil || 0, mix: {} }, cool: { cap: c.cool || 0, mix: {} } }); yield;
  for (const s in c.slots) { const S = c.slots[s]; if (c.without?.includes(s) || S.fits === 'roofload' || S.fits === 'bedload') continue; const own = o.part?.(s, S); if (own === null) continue; const k = own?.kind || (s === 'engine' ? c.engine.stock : s === 'battery' ? c.stockBattery : s === 'gearbox' ? c.box : s.startsWith('wheel') ? c.wheel : S.fits); if (!G.defs[k]?.model || c.trailer && !s.startsWith('wheel')) continue;
    const p = made(k, { hp: 1, dirt: 0, rust: 0, body, slot: s, paint: o.paint || c.paint, ...own?.state }); p.mesh.position.set(...S.at); p.mesh.quaternion.copy(K.slotRot(S, s, p)); g.mesh.add(p.mesh); o.seat?.(s, S, p); yield; } return g.mesh;
}
const car = (body, o) => { const g = carSteps(body, o); let r; while (!(r = g.next()).done); return r.value; };
function bike() { const e = made('motorbike', { i: 0 }); e.mesh.updateMatrixWorld(true); for (const s in G.motorbike.kit) { const p = made(G.motorbike.kit[s], { hp: 1, dirt: 0, rust: 0 }), o = new T.Object3D(); G.motorbike.seat(o, e, s, p); p.mesh.position.copy(o.position); p.mesh.quaternion.copy(o.quaternion); e.mesh.add(p.mesh); } return e.mesh; }
let herd = null, flock = null;                                          // the creatures are drawn all at once from one table: this is a second, small one
function creature(kind) { if (!herd) { flock = new T.Group(); herd = new Herd(flock, G.mobs.herd); } const g = new T.Group(); g.userData.sag = kind; return g; }
function build(id) {
  if (G.cars[id] || TRAILERS[id]) return car(id); if (id === 'motorbike') return bike(); const d = G.defs[id]; if (d.sag) return creature(d.sag);
  const best = d.cap && G.items?.lives(id)?.[0], e = made(id, best ? { label: best, tank: { cap: d.cap, mix: { [best]: d.cap } } } : d.battery ? { charge: 1 } : {}); if (id === 'spraycan') e.state.color ??= '#c4482f'; return e.mesh;
}

/* ---------- the little stage ---------- */
const kept = new Map(), b3 = new T.Box3(), t3 = new T.Box3(), root = new T.Matrix4(); let S = null, now = null, busy = false, last = 0;
function stage() {
  const s = new T.Scene(), sun = new T.DirectionalLight('#fff4de', 3.1), rim = new T.DirectionalLight('#bcd8ff', 1.5), box = document.createElement('div'), c = document.createElement('canvas'); sun.position.set(-3, 5, 5); rim.position.set(4, 2, -4); s.add(new T.HemisphereLight('#fff', '#8a7a66', 1.9), sun, rim); s.background = new T.Color('#3a302a');
  const t = new T.WebGLRenderTarget(RES, RES, { samples: 4 }); t.isXRRenderTarget = true; t.texture.colorSpace = T.SRGBColorSpace; t.texture.internalFormat = 'RGBA8';      // as in photos.js: light and colours of the big picture
  box.id = 'peek'; box.hidden = true; c.width = c.height = RES; box.append(c); document.body.append(box); document.head.append(Object.assign(document.createElement('style'), { textContent: `#peek{position:fixed;z-index:7;width:${SIZE}px;height:${SIZE}px;border-radius:14px;overflow:hidden;pointer-events:none;box-shadow:0 10px 40px #000a,0 0 0 2px #f6e6c82e}#peek[hidden]{display:none}#peek canvas{display:block;position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .12s}#peek.on canvas{opacity:1}#peek{background:#3a302a}` }));
  return { s, t, box, x: c.getContext('2d'), im: new ImageData(RES, RES), px: new Uint8Array(RES * RES * 4), cam: new T.PerspectiveCamera(FOV, 1, .02, 200), turn: new T.Group() };
}
function model(id) {                                                    // { g: middle at the origin, r: how far it reaches }
  let m = kept.get(id); if (m) { kept.delete(id); kept.set(id, m); return m; } const o = build(id), g = new T.Group(), sag = o.userData.sag; g.add(o); o.visible = true; o.position.set(0, 0, 0); o.quaternion.identity(); let size;
  if (sag) { const l = RIG[sag].pivot, far = i => Math.max(...l.map(p => Math.abs(p[i]))), h = far(1) * 1.25, w = Math.max(far(0), far(2)) * 1.75; size = V(w, h, w); o.position.y = -h * .48; } else {
    o.traverse(k => { k.layers.set(0); if (k.isLight || k.isSprite || k.material?.blending === T.AdditiveBlending || k.userData.ghost && k !== o.userData.level) k.visible = false; }); g.updateMatrixWorld(true); b3.makeEmpty(); o.traverseVisible(k => { if (!k.isMesh || !k.geometry?.attributes.position) return; k.frustumCulled = false; k.geometry.boundingBox || k.geometry.computeBoundingBox(); b3.union(t3.copy(k.geometry.boundingBox).applyMatrix4(k.matrixWorld)); }); if (b3.isEmpty()) b3.set(V(-.2, -.2, -.2), V(.2, .2, .2)); size = b3.getSize(V()); o.position.copy(b3.getCenter(V())).negate(); }
  m = { id, g, o, sag, ready: false, r: Math.max(.04, Math.max(Math.hypot(size.x, size.z) * .47, size.y * .55 + Math.hypot(size.x, size.z) * .09)) }; kept.set(id, m); if (kept.size > KEPT) kept.delete(kept.keys().next().value); return m;
}
function show(id, column) {
  S ||= stage(); const r = column.getBoundingClientRect(), right = innerWidth - r.right > SIZE + 40; if (now?.id !== id) { let m; try { m = model(id); } catch (err) { console.error('[peek]', id, err); return hide(); } S.turn.clear(); S.turn.add(m.sag ? flock : m.g); S.s.add(S.turn); now = m; m.t = performance.now(); S.box.classList.remove('on'); }
  S.box.style.left = Math.max(8, right ? r.right + 24 : r.left - SIZE - 24) + 'px'; S.box.hidden = false;
}
const beside = y => { if (S) S.box.style.top = Math.max(12, Math.min(innerHeight - SIZE - 12, y - SIZE / 2)) + 'px'; };
function hide() { now = null; if (S) { S.box.hidden = true; S.box.classList.remove('on'); } }
function draw() {
  const m = now, R = G.renderer, was = R.getRenderTarget(), sh = R.shadowMap.autoUpdate, t = (performance.now() - m.t) / 1000, main = G.mobs?.herd; S.turn.rotation.y = -.6 + t * .95; const d = m.r / Math.sin(FOV * PI / 360) * 1.02; S.cam.position.set(0, d * .27, d * .963); S.cam.near = Math.max(.01, d - m.r * 2.4); S.cam.far = d + m.r * 4; S.cam.lookAt(0, 0, 0); S.cam.updateProjectionMatrix();
  if (m.sag) { pose({ kind: m.sag, t, ph: t * 4.2, go: .8, run: 0, id: 1, mode: 'stroll' }); S.turn.updateMatrixWorld(true); herd.begin(0); herd.add(m.sag, 0, root.makeTranslation(0, m.o.position.y, 0), POSE); herd.end(); herd.use(); }
  R.shadowMap.autoUpdate = false; R.setRenderTarget(S.t);
  try {
    if (!m.ready) { if (!m.asked) { m.asked = true; const done = () => { m.ready = true; m.t = performance.now(); }; if (G.soon) G.soon(S.s, S.cam, S.s, done); else Promise.race([R.compileAsync(S.s, S.cam), new Promise(f => setTimeout(f, 30000))]).then(done, done); } return; }      // the shaders first, in the background: no hitch when the mouse runs down the list
    R.render(S.s, S.cam); busy = true; R.readRenderTargetPixelsAsync(S.t, 0, 0, RES, RES, S.px).then(() => { busy = false; if (now !== m) return; const D = S.im.data, w = RES * 4; for (let y = 0; y < RES; y++) D.set(S.px.subarray((RES - 1 - y) * w, (RES - y) * w), y * w); S.x.putImageData(S.im, 0, 0); S.box.classList.add('on'); }, () => { busy = false; });
  } finally { R.setRenderTarget(was); R.shadowMap.autoUpdate = sh; if (m.sag) main?.use(); }
}
system({ name: 'peek', order: 99.7, frame() { if (!now) return; if (G.menu?.at !== 'dev') return hide(); if (!busy) draw(); } });
G.peek = { show, beside, hide, build, car, carSteps, get now() { return now?.id || ''; }, get ready() { return !!S?.box.classList.contains('on'); } };
