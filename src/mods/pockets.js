// Four pockets and two fists. What you hold sits in the slot that is lit; 1 2 3 4 swaps it for what is in another one, the same number again leaves your hands free.
// Every player has a `satchel`: one invisible thing that walks along. What is in a pocket is mounted on it (slot 'bag:<i>'), so it is saved, sent and unloaded like every other mounted thing.
// state = { of: player slot, sel: lit slot or -1, ammo: { p, r, s } }. For other modules: G.pockets = { bag(p), fits(e), stash(p), take(p, e) }, and G.bagActs[id] = (p, arg) => {} runs on the host.
import * as T from 'three';
import { G, STEP, LAYER, layers, define, spawn, remove, mount, unmount, place, system, on, emit, get, is, touch, act } from '../core.js';
import { grab, drop, canGrab } from '../player.js';
import { input } from '../input.js';
import { clamp, twin } from '../lib.js';

const N = 4, bags = new Map(), slotOf = p => p.slot ?? (+p.id.slice(1) || 0), V = () => new T.Vector3(), v = V(), w = V(), d = V(), size = V();
define('satchel', { model: () => { const g = new T.Group(); g.visible = false; return g; }, tags: ['nograb', 'notug'], state: { of: 0, sel: 0, ammo: { p: 0, r: 0, s: 0 } }, spawned(e) { e.items = []; e.mesh.visible = false; const old = bags.get(e.state.of); if (old && !old.gone) doubles.push(old, e); bags.set(e.state.of, e); }, act: (e, id, p, arg) => ACTS[id]?.(p, arg, e) });
const doubles = [], bag = p => { const e = p && bags.get(slotOf(p)); return e && !e.gone ? e : null; }, hold = slot => /^bag:([0-3])$/.exec(slot || '')?.[1];
on('mount', (e, to, slot) => { const i = hold(slot); if (i && to.items) to.items[i] = e; }); const out = (e, to, slot) => { const i = hold(slot); if (i && to?.items?.[i] === e) to.items[i] = null; };
on('unmount', out); on('remove', e => { if (e.mount) out(e, get(e.mount.to), e.mount.slot); });
const load = e => e.items.filter(Boolean).length;

/* ---------- what goes into a pocket: anything one hand can carry ---------- */
export const fits = e => { if (!e || e.def.goods || is(e, 'nograb') || is(e, 'ammo') || e.def.mass > 14 || e.kind === 'token') return false; const b = G.hands?.boxOf(e); if (!b) return e.def.mass < 6; const s = b.getSize(size).toArray().sort((x, y) => x - y); return s[1] < .52 && s[0] * s[1] * s[2] < .06; };
const free = B => { for (let i = 0; i < N; i++) if (!B.items[i] && B.state.sel !== i) return i; return -1; };
let busy = false;
function put(e, B, i) { if (e.state.on && e.def.drain) { e.state.on = 0; touch(e); } mount(e, B, 'bag:' + i); }
function stash(p) {                                                    // hands free, now: what is held goes back into its pocket
  const B = bag(p), e = get(p.held); if (!B || !e || !fits(e)) return false; let i = B.state.sel; if (i < 0 || B.items[i]) i = free(B); if (i < 0) return false; busy = true; drop(p); busy = false; put(e, B, i); B.state.sel = -1; touch(B); return true;
}
function draw(p, e) {
  unmount(e, [0, 0, 0]); const far = Math.min(e.def.hold ?? .8, 1), h = G.phys.castRay(new G.R.Ray(p.eye, p.dir), far + .3, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR), undefined, e.body || undefined, c => c.parent()?.userData?.id !== p.seat?.to); v.copy(p.eye).addScaledVector(p.dir, Math.max(.25, Math.min(far, (h?.timeOfImpact ?? 9) - .25))); v.y -= .12; place(e, v, p.camq || e.q); if (e.body && p.vel) e.body.setLinvel(p.seat ? get(p.seat.to)?.body?.linvel() || p.vel : p.vel, true); grab(p, e);
}
const ACTS = {
  slot(p, i, B) {
    if (!Number.isInteger(i) || i < 0 || i >= N || p.dead || p.limp) return; const S = B.state, h = get(p.held); if (i === S.sel) { if (h) { if (!stash(p)) return; } else if (!B.items[i]) return; else { S.sel = -1; } touch(B); if (h) return; }
    busy = true; if (h && i !== S.sel) { let k = S.sel; if (k < 0 || B.items[k]) k = free(B) === i ? -1 : free(B); drop(p); if (fits(h) && k >= 0) put(h, B, k); }
    S.sel = i; const e = B.items[i]; if (e) draw(p, e); busy = false; touch(B); G.sfx.play('pocket', p.eye, .6);
  },
  stow(p, id, B) { const e = Number.isInteger(id) && get(id), i = free(B); if (!e || i < 0 || !canGrab(e) || !fits(e) || e.p.distanceTo(p.eye) > 4.5) return; if (e.mount) unmount(e); put(e, B, i); G.sfx.play('pocket', p.eye, .7); emit('stowed', p, e); },
  punch(p, a) { punch(p, a); },
};
G.bagActs = ACTS;
on('grab', (p, e) => { const B = G.host && !busy && bag(p); if (!B || is(e, 'ammo')) return; const S = B.state; if (!fits(e)) { if (S.sel >= 0 && B.items[S.sel]) S.sel = -1; touch(B); return; } if (S.sel < 0 || B.items[S.sel]) { S.sel = -1; S.sel = free(B); touch(B); } });
G.stash = p => G.host && stash(p);

/* ---------- fists ---------- */
const alive = e => is(e, 'mob') && e.state.hp > 0, fist = { t: 0, s: -1, want: 0, on: false };
function punch(p, a) {
  if (p.held || p.dead || p.limp || p.seat || (p.fist || 0) > G.time) return; if (!Array.isArray(a) || a.length !== 3 || !a.every(Number.isFinite)) return; p.combo = G.time - (p.fist || 0) < .7 ? (p.combo || 0) + 1 : 1; p.fist = G.time + .27; d.set(...a).normalize(); const big = p.combo % 3 === 0; if (p !== G.me) emit('strike', p, p.combo % 2 ? 1 : -1); if (p.needs) p.needs.rest = Math.max(0, p.needs.rest - .15);
  const l = G.combat.targets(p, d, 1.7, .72, 1), t = l[0]; let best = null, bd = 9; if (!t) for (const o of G.players.values()) if (o !== p && !o.dead && !o.seat) { v.set(o.pos.x - p.eye.x, clamp(p.eye.y + d.y, o.pos.y - .8, o.pos.y + .8) - p.eye.y, o.pos.z - p.eye.z); const far = v.length(); if (v.dot(d) > 0 && far < 1.9 && Math.sqrt(Math.max(0, v.lengthSq() - v.dot(d) ** 2)) < .5 && far < bd) { bd = far; best = o; } }
  G.sfx.play('swing', p.eye, .5, 1.25); if (t) { G.sfx.play(big ? 'smack' : 'punch', t.at, big ? 1 : .8, .95 + Math.random() * .15); return void G.combat.blow(p, t, big ? 18 : 10, d.clone(), big ? 30 : 14, big ? 3.8 : .7); } if (!best) return;
  const wall = G.phys.castRay(new G.R.Ray(p.eye, w.copy(best.pos).sub(p.eye).normalize()), Math.max(.1, bd - .3), true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR)); if (wall) return; G.sfx.play(big ? 'smack' : 'punch', best.pos, big ? 1 : .8, .95 + Math.random() * .15); emit('hit', best, big ? 9 : 5, d.clone(), p, null);
}
function jab(p, B) { fist.t = G.time + .3; fist.want = 0; fist.s = -fist.s; emit('jab', p, fist.s); emit('strike', p, fist.s); G.combat.foresee(1.7, .72); G.combat.jolt(.12, fist.s * .1); { const t = p.grounded && G.combat.targets(p, p.dir, 3, .8, 1)[0]; if (t && t.far > 1.1) { v.copy(t.at).sub(p.eye).setY(0).normalize(); p.vel.addScaledVector(v, 2.2); } } act(B, 'punch', p.dir.toArray().map(k => +k.toFixed(3))); }
system({ name: 'fists', order: 13, frame(dt) { const p = G.me, B = p && !p.held && !p.seat && !p.dead && !p.limp && !input.owner && !p.tug && bag(p); fist.want -= dt; if (B && G.time >= fist.t && (fist.want > 0 || fist.on && input.held('Mouse0'))) jab(p, B); if (!input.held('Mouse0')) fist.on = false; } });      // clicks are kept, a held button goes on punching
(G.handy ||= []).push((p, L, held, list) => {
  const B = bag(p); if (!B) return; const has = k => list.some(a => a.key === k);
  if (held && L?.e && !has('KeyE') && canGrab(L.e) && fits(L.e) && free(B) >= 0) list.push({ key: 'KeyE', icon: 'hand', id: 'stow', e: B, arg: L.e.id, text: 'Pocket' });
  if (held || p.seat || has('Mouse0') || p.mouseWait) return; const foe = L?.e && alive(L.e) || G.combat?.targets(p, p.dir, 2.3, .7, 1).length > 0; if (!foe && L?.e && (canGrab(L.e) || !L.e.def.fixed)) return;
  list.push({ key: 'Mouse0', icon: foe ? 'fight' : null, text: 'Punch', id: 'punch', e: B, run() { fist.on = true; if (G.time < fist.t) fist.want = .3; else jab(p, B); } });
});

/* ---------- the row at the bottom ---------- */
let bar = null, cells = [], shown = '', last = null; const shots = new Map(), RES = 112;
let stage = null; function picture(e) {                                // a small photograph of the real thing, taken once per kind
  const key = `${e.kind}|${e.state.v ?? ''}|${e.state.paint ?? ''}|${e.state.color ?? ''}|${e.def.face?.(e) ?? ''}`; if (shots.has(key)) return shots.get(key); if (shots.size > 160) shots.clear(); let url = ''; shots.set(key, 'data:,');      // until its shaders are there the slot is empty: waiting for them here held up the game for most of a second
  try {
    if (!stage) { const s = new T.Scene(), sun = new T.DirectionalLight('#fff4de', 3.2), rim = new T.DirectionalLight('#bcd8ff', 1.4); sun.position.set(-2, 4, 3); rim.position.set(3, 1, -2); s.add(new T.HemisphereLight('#fff', '#8a7a66', 2.2), sun, rim); stage = { s, c: new T.OrthographicCamera(-1, 1, 1, -1, .01, 20), t: new T.WebGLRenderTarget(RES, RES, { samples: 4 }), px: new Uint8Array(RES * RES * 4) }; stage.c.position.set(0, 0, 5); }
    const g = new T.Group(), m = twin(e.mesh); m.traverse(o => { o.layers.set(0); if (o.userData.ghost || o.isLight) o.visible = false; }); m.visible = true; m.position.set(0, 0, 0); m.quaternion.identity(); m.scale.setScalar(1); g.add(m); g.updateMatrixWorld(true); const b = new T.Box3(), t = new T.Box3(); m.traverseVisible(o => { if (o.isMesh && o.geometry?.attributes.position) { o.geometry.boundingBox || o.geometry.computeBoundingBox(); b.union(t.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld)); } });
    const s = b.getSize(V()), long = s.y > Math.max(s.x, s.z) * 1.5; m.position.copy(b.getCenter(V())).negate(); if (e.def.gun) g.rotation.set(.12, Math.PI / 2 - .25, 0); else if (long) g.rotation.set(0, -.5, -.72); else g.rotation.set(.42, -.55, 0); if (e.def.gun) { const o = new T.Group(); o.add(g); o.rotation.z = .3; stage.s.add(o); stage.o = o; } else { stage.s.add(g); stage.o = g; }
    stage.s.updateMatrixWorld(true); b.setFromObject(stage.o); b.getSize(s); const k = Math.max(s.x, s.y) / 2 * 1.08, c = b.getCenter(V()), C = stage.c, o1 = stage.o; o1.removeFromParent();
    const take = () => { try { stage.s.add(o1); C.left = c.x - k; C.right = c.x + k; C.top = c.y + k; C.bottom = c.y - k; C.updateProjectionMatrix();
    const R = G.renderer, old = R.getRenderTarget(), col = R.getClearColor(new T.Color()), al = R.getClearAlpha(), sh = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; R.setRenderTarget(stage.t); R.setClearColor(0, 0); R.clear(); R.render(stage.s, C); R.readRenderTargetPixels(stage.t, 0, 0, RES, RES, stage.px); R.setRenderTarget(old); R.setClearColor(col, al); R.shadowMap.autoUpdate = sh; o1.removeFromParent();
    const cv = document.createElement('canvas'); cv.width = cv.height = RES; const x = cv.getContext('2d'), im = x.createImageData(RES, RES); for (let y = 0; y < RES; y++) for (let i = 0; i < RES * 4; i += 4) { const a = (RES - 1 - y) * RES * 4 + i, o = y * RES * 4 + i, A = stage.px[a + 3] / 255 || 1; for (let q = 0; q < 3; q++) im.data[o + q] = 255 * Math.min(1, (stage.px[a + q] / 255 / A)) ** .4545; im.data[o + 3] = stage.px[a + 3]; } x.putImageData(im, 0, 0); url = cv.toDataURL(); } catch (x) { console.error('[pocket picture]', x); } shots.set(key, url); shown = ''; };
    if (!G.soon) take(); else { const R = G.renderer, old = R.getRenderTarget(); R.setRenderTarget(stage.t); try { G.soon(o1, C, stage.s, take); } finally { R.setRenderTarget(old); } }
  } catch (x) { console.error('[pocket picture]', x); } return shots.get(key);
}
function row() {
  if (!bar) { bar = document.createElement('div'); bar.id = 'slots'; for (let i = 0; i < N; i++) { const c = document.createElement('div'); c.innerHTML = `<small>${i + 1}</small><img alt=""><b></b>`; bar.append(c); cells.push(c); } G.hud.root.append(bar); }
  const p = G.me, B = bag(p); bar.style.display = !B || p.dead || G.view ? 'none' : ''; if (!B) return; const S = B.state, h = get(p.held), l = [0, 1, 2, 3].map(i => B.items[i] || (S.sel === i && h && fits(h) ? h : null)); let key = S.sel + '';
  const num = e => e?.def.gun ? `${e.state.ammo}<i>${S.ammo[e.def.gun.ammo] || 0}</i>` : ''; for (const e of l) key += '|' + (e ? e.id + num(e) + (e.state.color ?? '') + (e.def.face?.(e) ?? '') : ''); if (key === shown) return; shown = key;
  l.forEach((e, i) => { const c = cells[i], [, img, b] = c.children; c.className = (S.sel === i ? 'lit' : '') + (e ? ' full' : ''); img.src = e ? picture(e) : 'data:,'; b.innerHTML = num(e); });
}

system({ name: 'pockets', order: 9.5,
  fixed() {
    if (!G.host) return; if (doubles.length) { const l = [...new Set(doubles.splice(0))].filter(e => !e.gone), by = new Map(); for (const e of l) { const o = by.get(e.state.of); if (!o) { by.set(e.state.of, e); continue; } const [keep, lose] = load(e) + (e.state.ammo.p + e.state.ammo.r + (e.state.ammo.s || 0) > 0) >= load(o) + (o.state.ammo.p + o.state.ammo.r + (o.state.ammo.s || 0) > 0) ? [e, o] : [o, e]; by.set(e.state.of, keep); if (!load(lose)) remove(lose); } for (const [k, e] of by) bags.set(k, e); }
    for (const p of G.players.values()) { let B = bag(p); if (!B) { if (G.time < .5) continue; B = spawn('satchel', { pos: p.pos.toArray(), state: { of: slotOf(p) } }); } B.p.copy(p.pos); B.p0.copy(p.pos); B.mesh.position.copy(p.pos); if (p.limp && p.held) stash(p); }
  },
  frame() {
    const p = G.me, B = bag(p); if (p && B && !input.owner && !p.dead && !p.load) for (let i = 0; i < N; i++) if (input.pressed('Digit' + (i + 1)) && !(p.seat && input.held('ShiftLeft'))) act(B, 'slot', i);
    if (B) { const a = B.state.ammo; if (last && last.B === B) for (const k of ['p', 'r', 's']) if ((a[k] || 0) > (last[k] || 0) && G.time - last.t > .5 && !last.re) G.tell?.(`+${a[k] - (last[k] || 0)} ${{ p: 'pistol bullets', r: 'rifle bullets', s: 'shells' }[k]}`, 2.2); last = { B, p: a.p, r: a.r, s: a.s || 0, t: last?.B === B ? last.t : G.time }; } if (p) row();
  } });
G.pockets = { bag, fits, stash, free: p => { const B = bag(p); return B ? free(B) : -1; }, picture };
