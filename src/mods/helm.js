// Steering wheels come off like any other part. Look at one: hold the left button and it is in your hands; E puts one on the bare column, or swaps it for the one that is there. Any wheel fits any car, and a wrench holds on to the column, too.
// Without one a car starts, drives and brakes, but does not turn (vehicles.js, carStep). The driver takes it off only while the car stands; everybody else whenever they like.
//   car.state.helm: not there = its own wheel, 0 = none, { k, b } = another one (k: kind of the thing it was in the hand, b: the car it came from)
//   G.helm = { on(car), feel(car) → [how quick, how far] against the wheel it was built with, turns(car), grip(car) → { kind, r } for the hands, busy(p) }
import * as T from 'three';
import { G, define, spawn, remove, system, on, get, touch, act } from '../core.js';
import { grab } from '../player.js';
import { CARS } from '../cardata.js';
import { clamp, PI } from '../lib.js';
import { steeringWheel, ownHelm } from '../art/cars.js';
import { propModel } from '../art/props.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), fine = n => +n.toFixed(3);
// quick: how fast it goes round, far: how much the front wheels follow
const OWN = { hoop: [1.1, 1], thin: [.95, 1], yoke: [1.25, .95], thick: [1, 1], flat: [1.25, 1], tiller: [.9, 1], bus: [.75, 1.15] };
export const HELMS = { helmSport: { style: 'sport', kind: 'thick', r: .155, feel: [2.1, 1], mass: 1.2, price: 14 }, helmTruck: { style: 'bus', kind: 'bus', r: .24, feel: [.5, 1.25], mass: 2.6, price: 9 }, helmValve: { style: 'valve', kind: 'thin', r: .165, feel: [.8, .9], mass: 3.2, price: 5 }, wrench: { kind: 'stick', r: .24, feel: [.32, .45] } };
const model = k => k.k === 'wrench' ? stick() : k.k === 'helm' ? ownHelm(k.b) : steeringWheel(HELMS[k.k].style, HELMS[k.k].r);
function stick() { const g = new T.Group(), m = propModel('wrench', {}); m.rotation.z = PI; m.position.y = .165; g.add(m); return g; }      // the jaws round the column, the handle sticks out
const box = r => [{ t: 'box', w: r * 2, h: r * 2, d: .07, friction: .7 }], loose = m => { m.traverse(o => { delete o.userData.zone; o.name = ''; }); return m; };
define('helm', { model: e => loose(ownHelm(e.state.b)), shape: e => box(CARS[e?.state?.b]?.helm?.r || .19), mass: 1.5, tags: ['tool', 'helm'], hold: .75, price: 6, state: { b: 'mallow' } });
for (const k in HELMS) if (k !== 'wrench') define(k, { model: () => loose(model({ k })), shape: box(HELMS[k].r), mass: HELMS[k].mass, tags: ['tool', 'helm'], hold: .75, price: HELMS[k].price });

const carOf = e => { while (e?.mount) e = get(e.mount.to); return e?.def.parts && e.rt?.slots && e.ui?.steer && CARS[e.state.body]?.helm && !CARS[e.state.body].escape && !CARS[e.state.body].trailer && !e.state.bare ? e : null; };
const kindOf = e => e.state.helm === undefined ? CARS[e.state.body].helm.kind : e.state.helm === 0 ? null : e.state.helm.k === 'helm' ? CARS[e.state.helm.b]?.helm.kind || 'two' : HELMS[e.state.helm.k]?.kind;
const feelOf = k => k.k === 'helm' ? OWN[CARS[k.b]?.helm.kind] || [1, 1] : HELMS[k.k]?.feel || [1, 1], ONE = [1, 1], specOf = h => !h ? null : h.kind === 'helm' ? { k: 'helm', b: CARS[h.state.b] ? h.state.b : 'mallow' } : HELMS[h.kind] ? { k: h.kind } : null;
const hub = (e, out) => { e.mesh.updateWorldMatrix(true, false); return out.set(...CARS[e.state.body].helm.at).applyMatrix4(e.mesh.matrixWorld); };
const near = (p, e) => { hub(e, a); const d = a.distanceTo(p.eye); return d < 1.9 && b.copy(a).sub(p.eye).normalize().dot(p.dir) > (d < .9 ? .86 : .93); };
// looked at from anywhere but the driver's seat: the whole round counts, not only the thin rim
function round(p, e, L) { hub(e, a); b.set(0, 0, 1).transformDirection(e.ui.steer.matrixWorld); const k = b.dot(p.dir), d = Math.abs(k) > .1 ? b.dot(a.sub(p.eye)) / k : -1; return d > 0 && d < 2.4 && L.d > d - .12 && b.copy(p.eye).addScaledVector(p.dir, d).distanceTo(hub(e, a)) < G.helm.grip(e).r + .02; }
// what p could do here with what is in the hands
function offer(p, L, held) {
  const e = carOf(L?.e) || p.seat && carOf(get(p.seat.to)); if (!e || p.dead || p.limp) return null; const none = e.state.helm === 0, k = specOf(held);
  if (!held) return !none && L?.e === e && (p.seat?.to === e.id && p.seat.i === 0 ? L.zone === 'steer' && (e.rt.vs || 0) < 1.2 : L.zone === 'steer' || round(p, e, L)) ? { e, key: 'Mouse0', text: 'Take the steering wheel off', hold: .8 } : null;
  return k && (none || k.k !== 'wrench') && near(p, e) ? { e, key: 'KeyE', text: none ? k.k === 'wrench' ? 'Clamp it on the column' : 'Put the steering wheel on' : 'Swap the steering wheel', hold: .5 } : null;
}
(G.handy ||= []).push((p, L, held, list) => { const o = offer(p, L, held); if (!o) return; for (let i = list.length; i--;) if ((list[i].key || 'KeyE') === o.key || o.key === 'KeyE' && list[i].id === 'key') list.splice(i, 1); list.push({ ...o, icon: 'wrench', id: 'helm', run: () => act(G.pockets.bag(p), 'helm', o.e.id) }); });

/* ---------- done by the host ---------- */
function change(p, id) {
  const e = carOf(get(id)), h = get(p.held), k = specOf(h); if (!e || p.dead || p.limp || h && !k || hub(e, a).distanceTo(p.eye) > 3) return; const s = e.state, was = s.helm; if (was === 0 && !k || k?.k === 'wrench' && was !== 0) return; if (!h && p.seat?.to === e.id && p.seat.i === 0 && (e.rt.vs || 0) > 2) return;
  const at = a.toArray(); if (h) { p.held = null; h.holder = null; remove(h); } const old = was === 0 ? null : off(e, at); if (k) { if (k.k === 'helm' && k.b === s.body) delete s.helm; else s.helm = k; } delete s.strap; touch(e); if (old) grab(p, old); G.sfx.play(k ? 'ratchet' : 'latch', p.eye, .7, .9);
}
function off(e, at) { const w = e.state.helm, l = e.body?.linvel(); e.state.helm = 0; touch(e); return spawn(w ? w.k : 'helm', { pos: at, rot: e.q.toArray(), vel: l ? [l.x, l.y + .5, l.z] : undefined, ...((!w || w.k === 'helm') && { state: { b: w ? w.b : e.state.body } }) }); }
on('ready', () => { if (G.bagActs) G.bagActs.helm = (p, id) => { if (Number.isInteger(id)) change(p, id); }; });
on('crash', (e, dv) => { if (G.host && dv > 8 && e.state?.helm?.k === 'wrench' && carOf(e)) { off(e, hub(e, a).toArray()); G.sfx.play('metal_dent', e.p, .6, 1.4); } });      // a wrench only clamps

/* ---------- what everybody sees ---------- */
const cars = new Set(); on('spawn', e => { if (e.def.parts) cars.add(e); }); on('remove', e => cars.delete(e));
system({ name: 'helm', order: 39.4, frame() {
  for (const e of cars) {
    const ui = e.ui, s = e.state.helm, key = s === undefined ? '' : s === 0 ? '0' : s.k + (s.b || ''); if (!ui?.steer || (ui.helm1 ?? '') === key) continue; ui.helm1 = key; ui.helm0 ||= [...ui.steer.children]; if (ui.helm2) { ui.helm2.traverse(o => { if (s === undefined || s === 0 || o.isMesh) o.geometry?.dispose(); }); ui.helm2.removeFromParent(); ui.helm2 = null; }
    for (const o of ui.helm0) o.visible = key === ''; if (!s) continue; const m = ui.helm2 = model(s); m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); m.traverse(o => { o.name = ''; if (o.isMesh) o.userData.zone = 'steer'; }); ui.steer.add(m);
  }
} });
G.helm = {
  on: e => e.state.helm !== 0, feel(e) { const k = e.state.helm; if (!k) return ONE; const f = feelOf(k), o = OWN[CARS[e.state.body].helm?.kind] || ONE; return e.feel1?.k === k ? e.feel1.v : (e.feel1 = { k, v: [clamp(f[0] / o[0], .3, 2.2), clamp(f[1] / o[1], .42, 1.25)] }).v; },
  turns: e => ({ bus: 4.2, tiller: .7, stick: 1.1 })[kindOf(e)] || 1.9 /* as far as two hands go round without letting go (handview.js) */, grip: e => { const k = kindOf(e), s = e.state.helm; return k ? { kind: k, r: !s ? CARS[e.state.body].helm.r : s.k === 'helm' ? CARS[s.b]?.helm.r || .19 : HELMS[s.k].r } : null; },
  busy: p => !!p.held && !!offer(p, p.look, get(p.held)),
};
