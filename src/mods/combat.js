// What makes a fight answer: who a blow reaches (a cone in front of your eyes, not luck with colliders), how far they fly, the kick, and what you see and feel the moment it lands.
// Weapons swing in items.js, fists are in pockets.js, triggers in guns.js; all three ask here. The click is answered in the same frame on every computer, the host decides what it did.
import * as T from 'three';
import { G, LAYER, layers, system, on, emit, get, is, act } from '../core.js';
import { input } from '../input.js';
import { drop } from '../player.js';
import { clamp, damp, smooth, kit, PI } from '../lib.js';
import { thump, madeOf } from './thump.js'; import { dress } from '../look.js'; import { CAST } from '../art/cast.js'; import { ownLeg } from '../art/ownlimbs.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), n0 = V(), rand = Math.random;
/* everybody a blow along d reaches, nearest first: [{ e, at, far }]. reach is measured from the eyes to their skin, cone is the cosine of the half angle. */
function targets(p, d, reach, cone = .72, max = 2) {
  const out = [], flat = Math.hypot(d.x, d.z) || 1e-6, see = (e, c, r, half, wall) => {
    v.set(c.x - p.eye.x, 0, c.z - p.eye.z); const l = v.length(), y = clamp(p.eye.y + d.y / flat * l, c.y - half, c.y + half), dy = y - p.eye.y, far = Math.hypot(l, dy) - r; if (far > reach || Math.abs(d.y) > .93 && l > r + .5) return; const cos = l < r + .15 ? 1 : (v.x * d.x + v.z * d.z) / (l * flat); if (cos < cone && !(cos > 0 && l * Math.sqrt(1 - cos * cos) < r + .15)) return;
    const at = V(c.x, y, c.z).addScaledVector(v, -Math.min(r, l * .9) / (l || 1)); if (wall && far > .2) { w.copy(at).sub(p.eye); const L = w.length(); if (G.phys.castRay(new G.R.Ray(p.eye, w.divideScalar(L)), L - .12, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR))) return; } out.push({ e, at, far, w: far + (1 - cos) * 1.6 });
  };
  for (const m of G.mobs?.list || []) if (!m.e.gone && m.e.state.hp > 0) see(m.e, m.e.p, m.k.r, m.c, !m.e.state.cling); for (const e of G.ape?.list || []) if (!e.gone && e.state.hp > 0) see(e, e.p, .75, 1.1, true); for (const f of G.marks || []) for (const o of f()) see(o.e, o.at, o.r, .1, false);
  return out.sort((a, b) => a.w - b.w).slice(0, max);
}
/* a shove you can see: metres per second for somebody of 70 kg */
function fling(e, d, dv) { const b = e.body; if (!b || e.gone || e.state.cling || !b.isDynamic?.()) return; const m = b.mass(), k = dv * Math.min(1.5, (70 / m) ** .6), l = b.linvel(), f = Math.hypot(d.x, d.z) || 1; b.setLinvel({ x: l.x + d.x / f * k, y: l.y + k * .12, z: l.z + d.z / f * k }, true); if (e.sag) e.sag.cool = Math.max(e.sag.cool || 0, .4); }
function blow(p, t, n, d, J, dv, thing = null) { const look = p.look; p.look = { e: t.e, p: t.at }; emit('hit', t.e, n, d.clone(), p, thing, J); p.look = look; G.sfx.play('on_flesh', t.at, clamp(.3 + J / 80), 1.1); fling(t.e, d, dv); }

/* ---------- the kick: right click, with empty hands or something to hit with. Little harm, much distance ---------- */
function kick(p, a) {
  if (!G.host || p.dead || p.limp || p.seat || (p.kickT || 0) > G.time || !Array.isArray(a) || a.length !== 3 || !a.every(Number.isFinite)) return; p.kickT = G.time + .62; if (p !== G.me) emit('strike', p, 0); n0.set(...a); if (n0.lengthSq() < .1) return; const d = n0.normalize().clone(); if (p.needs) p.needs.rest = Math.max(0, p.needs.rest - .2);
  const l = targets(p, d, 1.75, .7, 3); G.sfx.play('swing', p.eye, .6, .8); for (const t of l) blow(p, t, 6, d, 46, 5.2); if (l.length) return void G.sfx.play('smack', l[0].at, .9, .75);
  const own = get(p.held)?.body, h = G.phys.castRay(new G.R.Ray(p.eye, d), 2.1, true, undefined, layers(0xffff, LAYER.GROUND | LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.MOB), undefined, own || undefined), t = h?.collider.parent()?.userData; if (!h) return; const at = V().copy(p.eye).addScaledVector(d, h.timeOfImpact); G.sfx.play('body_thud', at, .7, 1.1); if (t?.body && !t.def.fixed && !t.mount) { const J = Math.min(42, t.body.mass() * 13); t.body.applyImpulseAtPoint({ x: d.x * J, y: d.y * J + J * .19, z: d.z * J }, at, true); }      // a toy leaves the foot at 13 m/s at most, not at 118 if (t) emit('hit', t, 7, d, p, null);
}
on('ready', () => { if (G.bagActs) G.bagActs.kick = (p, a) => kick(p, a); });
const canKick = (p, e) => !p.seat && !p.dead && !p.limp && !p.tug && (!e || e.def.melee);

/* ---------- your side of it ---------- */
const K = { t: 9, leg: null, who: -1, own: null }, shake = { x: 0, z: 0, vx: 0, vz: 0 }, mark = { el: null, t: 9, seen: [] }; let gHold = 0, wantKick = 0;
function jolt(x, z) { shake.vx += x; shake.vz += z; }                    // the head gives way and comes back: your aim stays where you put it
function leg() { const k = kit(), m = dress(new T.MeshStandardMaterial({ vertexColors: true, roughness: .9 }), 'rubber'); k.tube([[0, -.30, .85], [0, -.16, .42], [0, -.03, .10]], .095, '#3b4048', 10, 12); k.tube([[0, -.10, .22], [0, -.03, .06]], .098, '#2b2019', 4, 12); k.tube([[0, -.05, .02], [0, .08, -.01], [0, .19, -.035]], .062, '#33261d', 8, 12); k.tube([[0, .14, -.02], [0, .215, -.045]], .066, '#3d2d22', 4, 12); for (const s of [-1, 1]) k.tube([[s * .022, -.08, -.045], [s * .024, .08, -.07], [s * .02, .20, -.095]], .045, '#14100e', 6, 8); for (const y of [.02, .065, .11]) k.tube([[-.05, y, .055], [0, y + .008, .072], [.05, y, .055]], .008, '#c9b48a', 4, 5); const g = k.mesh(m); g.frustumCulled = false; g.userData.ghost = true; g.raycast = () => {}; return g; }
// the leg of the character you chose, as soon as it is cut out of the figure; the boot above until then
function dressLeg() { const who = CAST[G.who] ? G.who : 0; if (who === K.who) return; K.who = who; ownLeg(who).then(o => { if (K.who !== who) return; K.own = o; K.leg.clear(); K.leg.add(o.root); G.newcomer?.(o.root); }, () => {}); }
function hitMark(kill) { const e = mark.el; mark.t = 0; e.className = kill ? 'kill' : ''; e.style.opacity = 1; }
on('hit', (t, n, dir, by, thing) => { if (by !== G.me || !t || t.gone || !(t.sag || t.ape || t.kind === 'raider' || t.eye) || t === G.me) return; if ((t.state?.hp ?? 1) <= 0 && t.sag?.mode === 'dead') return; mark.seen.push({ t, at: G.time }); if (G.time - felt > .7) feel(thing); });
let felt = -9; const feel = thing => { const M = thing?.def.melee, h = M?.heavy || 0, last = M && G.swingAt?.() === 2; hitMark(false); G.swingStop?.(.05 + h * .07 + (last ? .035 : 0)); jolt(.6 + h * .9 + (last ? .4 : 0), (rand() - .5) * (.6 + h * .8)); };      // it sticks for a moment: a slipper hardly, a sledge long
// a guest need not wait for the host to feel what he can see: who stands there gets hit
function foresee(reach, cone, thing) { const p = G.me; if (G.host) return; const t = targets(p, p.dir, reach, cone, 1)[0]; if (!t) return; feel(thing); if (thing?.def.melee) { const M = thing.def.melee, last = G.swingAt() === 2; thump(t.at, thing.kind, madeOf(t.e), .25 + M.dmg * (last ? 1.35 : 1) / 60, last); } felt = G.time; }
const start = () => { K.t = 0; emit('strike', G.me, 0); act(G.pockets.bag(G.me), 'kick', G.me.dir.toArray().map(x => +x.toFixed(3))); jolt(-.45, .25); foresee(1.75, .7); };
system({ name: 'combatHands', order: 6, frame(dt) {                      // before the player's own system, so the mouse is still fresh
    const p = G.me; if (!p) return; const e = get(p.held), free = !input.owner && !p.mouseWait; if (free && canKick(p, e) && input.pressed('Mouse2')) wantKick = .25; wantKick -= dt; if (wantKick > 0 && K.t > .62) { wantKick = 0; if (canKick(p, e) && G.pockets?.bag(p)) start(); }
    if (e?.def.melee && !input.owner) { if (input.held('KeyG')) { gHold += dt; if (gHold > .28 && gHold < 9) { gHold = 9; G.host ? drop(p, 14) : emit('ask', { id: 'throw' }); } } else { if (gHold > 0 && gHold < 9) G.host ? drop(p) : emit('ask', { id: 'drop' }); gHold = 0; } } else if (!input.held('KeyG')) gHold = 0;      // G puts a weapon down, held a moment longer it throws it
  } });
system({ name: 'combat', order: 70,
  init() { K.leg = new T.Group(); K.leg.visible = false; K.leg.add(leg()); G.scene.add(K.leg); (G.ownHands ||= []).push(K.leg); const s = document.createElement('style'); s.textContent = '#hitmark{position:fixed;left:50%;top:50%;width:0;height:0;opacity:0;pointer-events:none;z-index:4}#hitmark i{position:absolute;width:9px;height:2px;margin:-1px -4.5px;background:#fff;box-shadow:0 0 2px #0008}#hitmark.kill i{background:#ff5a36;width:13px;height:3px;margin:-1.5px -6.5px}'; document.head.append(s); mark.el = document.createElement('div'); mark.el.id = 'hitmark'; mark.el.innerHTML = [45, 135, 225, 315].map(a => `<i style="transform:rotate(${a}deg) translateX(11px)"></i>`).join(''); document.body.append(mark.el); },
  frame(dt) {
    const p = G.me, c = G.camera; if (!p) return;
    dt = Math.min(dt, .05); shake.vx += (-shake.x * 260 - shake.vx * 22) * dt; shake.vz += (-shake.z * 260 - shake.vz * 22) * dt; shake.x += shake.vx * dt; shake.z += shake.vz * dt; if (!G.view && !p.dead && Math.abs(shake.x) + Math.abs(shake.z) > 1e-4) { c.rotateX(clamp(shake.x, -.12, .12)); c.rotateZ(clamp(shake.z, -.12, .12)); }
    if (K.t > .42 && G.who !== K.who) dressLeg(); K.t += dt; const kt = K.t / .42, L = K.leg; L.visible = kt < 1 && !G.view && !p.dead; if (L.visible) { const out = kt < .28 ? smooth(0, .28, kt) : 1 - smooth(.42, 1, kt); if (K.own) { K.own.kick(out); L.position.copy(c.position); L.quaternion.copy(c.quaternion); } else { L.position.set(.13, -.62 + out * .26, -.05 - out * .62).applyQuaternion(c.quaternion).add(c.position); L.quaternion.copy(c.quaternion).multiply(TILT.setFromAxisAngle(XX, -.35 + out * .2)); } }
    mark.t += dt; for (let i = mark.seen.length - 1; i >= 0; i--) { const s = mark.seen[i]; if ((s.t.state?.hp ?? (s.t.dead ? 0 : 1)) <= 0) { hitMark(true); mark.seen.splice(i, 1); } else if (G.time - s.at > .5) mark.seen.splice(i, 1); } if (mark.t < .4) { mark.el.style.opacity = 1 - smooth(.09, .3, mark.t); mark.el.style.transform = `scale(${1 + .5 * (1 - smooth(0, .1, mark.t))})`; }
  } });
const TILT = new T.Quaternion(), XX = V(1, 0, 0);
(G.handy ||= []).push((p, L, held, list) => { if (canKick(p, held) && !list.some(a => a.key === 'Mouse2' && a.id !== 'none')) list.push({ id: 'none', key: 'Mouse2', icon: null, run() {} }); });
G.combat = { foresee, targets, fling, blow, jolt }; G.legs = { get who() { return K.own ? K.who : -1; }, of: ownLeg, now: K };      // for tests and pictures
