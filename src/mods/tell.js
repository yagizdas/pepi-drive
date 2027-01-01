// What the game says in words, and only when it helps: the name of what you look at, what you hold, the one thing the nearest car needs most, and the next step of a repair.
// Texts live in ../words.js. "Help" in the settings turns all of this off; then only keys and pictures are left.
//   G.tell(text, seconds)   one line at the top, for something said once
import * as T from 'three';
import { G, system, get, is } from '../core.js';
import { CARS } from '../cardata.js';
import { about, diagnose, step, repairName, lidOver, suits, BOOST, whyLine } from '../words.js';
import { keyName } from '../hud.js';

const el = (tag, id) => { const n = document.createElement(tag); n.id = id; n.hidden = true; return n; }, box = document.createElement('div'); box.id = 'tell'; const coach = el('div', 'coach'), held = el('div', 'held'), toast = el('p', 'toast'), bench = el('div', 'step'), mark = el('div', 'mark'); box.append(mark, coach, held, toast, bench); document.body.append(box);
const esc = t => String(t).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]), key = k => `<kbd>${esc(keyName(k))}</kbd>`, put = (n, html) => { if (n.html !== html) { n.html = html; if (html) n.innerHTML = html; } n.hidden = !html; };
const v = new T.Vector3(), a = new T.Vector3(), q = new T.Quaternion(); let next = 0, target = null, toastT = 0, drove = false, dark = false, dirty = false, began = false, wasOn = false, was = null, since = 0, shownKeys = 0;
const duo = (k, t) => `<span style="white-space:nowrap;margin:0 .35em">${key(k)} ${t}</span>`;
G.tell = (html, s = 9) => { put(toast, html); toast.style.opacity = 1; toastT = s; };

const amount = t => Object.values(t?.mix || {}).reduce((x, y) => x + y, 0), mainOf = t => Object.entries(t?.mix || {}).sort((x, y) => y[1] - x[1])[0]?.[0];
const gap = (car, p) => { const c = CARS[car.state.body]; a.copy(p.eye).sub(car.p).applyQuaternion(q.copy(car.q).invert()); return Math.hypot(Math.max(0, Math.abs(a.x) - c.W / 2), Math.max(0, Math.abs(a.z) - c.L / 2)); };   // from the side of the car, not from its middle
const nearest = p => { let best = null, bd = 3.2; for (const e of G.vehicles?.cars || []) { if (e.gone || Math.abs(e.p.y - p.eye.y) > 4 || !CARS[e.state.body] || CARS[e.state.body].trailer && !diagnose(e).length) continue; const d = gap(e, p); if (d < bd) { bd = d; best = e; } } return best; };
// where on the car it is; under a shut lid that is the lid
function spot(car, d) { const c = CARS[car.state.body]; if (d.filler) { const slot = d.filler === 'oil' ? 'engine' : d.filler === 'cool' ? 'radiator' : null, l = slot && lidOver(car, slot); return { car, at: l ? c.slots[l].at : c.fillers[d.filler].at, text: '' }; } const l = d.slot && lidOver(car, d.slot), s = l || d.slot; return c.slots[s] ? { car, at: c.slots[s].at, text: '' } : null; }
// a can in the hand: which cap it belongs to
function fillWith(car, can) { const k = mainOf(can.state.tank), E = car.rt.slots.engine?.def.engine; if (!k || amount(can.state.tank) < .05) return null; const f = BOOST[k] || (E?.fuel[k] > .29 ? 'fuel' : k === 'water' || k === 'coolant' ? 'cool' : E && (k === E.oil || k.startsWith('oil')) ? 'oil' : null); if (!f) return null; const d = spot(car, { filler: f }), lid = d.at !== CARS[car.state.body].fillers[f].at; return { ...d, text: lid ? 'Open this first' : { fuel: 'Fuel cap', oil: 'Oil cap', cool: 'Radiator cap' }[f] }; }

// liquid in the hand, near a car: does it belong where it is pointed, or anywhere in this car at all?
const HOLE = { capFuel: 'fuel', filler: 'fuel', capOil: 'oil', capCool: 'cool' };
function advice(p, h, car, L) {
  const k = h.state.k || mainOf(h.state.tank); if (!k || h.state.tank && amount(h.state.tank) < .05) return null; const at = h.state.k ? L?.e?.def.parts && HOLE[L.zone] ? { car: L.e, f: HOLE[L.zone] } : null : G.pourAt?.(p); if (at) return at.car.def?.parts && !G.capOff(at.car, at.f) ? { t: 'The cap is closed', how: 'Open it with E, and close it afterwards.' } : suits(at.car, at.f, k);
  return car && ['petrol', 'diesel', 'bio', 'acid'].includes(k) && (a1 => a1?.bad ? a1 : null)(suits(car, 'fuel', k));
}
function think(p) {
  const L = p.look, h = p.held && get(p.held), seat = p.seat && get(p.seat.to), job = G.bench?.(), inCar = seat?.def.parts ? seat : null, driver = inCar && p.seat.i === 0;
  G.hud.top = !job && L?.e && !(inCar && (L.e === inCar || L.e.mount?.to === inCar.id)) && !(G.chase && L.e === seat) && L.e !== h && L.e !== G.gunseat?.of(p) ? about(L.e, L.zone) : null;
  put(bench, job ? `<strong>${esc(repairName(job.f))}</strong><em>${esc(step(job))}</em><small>${key('KeyE')} Stop. What you did stays done.</small>` : ''); target = null; if (job) G.hud.hint([]);
  if (job || p.dead || G.welding?.job) { put(coach, ''); put(held, ''); return; }
  const n = h && about(h), can = h && is(h, 'can') && h.state.tank; if (h && h !== was) { was = h; since = G.time; if (n) shownKeys++; } if (!h) was = null; const keys1 = shownKeys < 3; put(held, n && (can || G.time - since < (keys1 ? 6 : 2.5)) ? `<strong>${esc(n.name)}</strong>${n.line ? `<em>${esc(n.line)}</em>` : ''}${keys1 ? `<div class="do"><span>${key('KeyG')} ${h.def.melee ? 'Drop, hold to throw' : 'Drop'}</span>${h.kind === 'snapper' || h.def.card ? '' : `<span><kbd>Right click</kbd> ${h.def.gun ? 'Aim' : h.def.melee ? 'Kick' : 'Throw'}</span>`}</div>` : ''}` : '');      // the name for a moment, the two keys only for the first things you pick up
  const car = inCar || nearest(p), all = car ? diagnose(car).filter(d => !driver || !car.state.on || d.stop || d.bad >= .5) : [], top = all[0];
  const wet = can || h && is(h, 'nozzle'), tip = !inCar && wet ? advice(p, h, car, L) : null, w = car?.state.why, fresh = w && !tip && G.time - w.t < (inCar ? 25 : 12) && G.time >= w.t - 1, no = fresh && (inCar || gap(car, p) < 3) ? whyLine(car) : null, say = tip || no || (inCar && !driver ? null : top);
  put(coach, say ? `<strong>${esc(say.t)}</strong><em>${esc(say.how)}</em>` : ''); coach.className = tip ? tip.bad ? 'bad' : '' : no || top?.stop ? 'bad' : '';
  if (!inCar && car) { if (wet) target = fillWith(car, can ? h : { state: { tank: { mix: { [h.state.k]: 1 } } } }); else if (top) { const t = spot(car, top); if (t && gap(car, p) < 3) target = t; } }
}
system({ name: 'tell', order: 4, frame(dt) {
  const p = G.me, on1 = G.hud?.words !== false && !!p && !G.view; box.style.display = on1 ? '' : 'none'; if (!on1) { if (G.hud) G.hud.top = null; return; } if (toastT > 0 && document.body.classList.contains('playing') && (toastT -= dt) <= .5) { toast.style.opacity = 0; if (toastT <= 0) toast.hidden = true; }
  if (document.body.classList.contains('playing') && !began && !p.dead) { began = true; if (!(G.host && G.keep?.found) && !(G.origin.z > 200)) G.tell('Get this car running, then follow the road.<br>Far ahead a huge machine is building it. Catch it.<br>This car carries the bomb for it.<br>' + duo('Tab', 'Hold: how far it is, on your arm'), 12); }
  const c = p.seat?.i === 0 && get(p.seat.to), running = !!(c?.def?.parts || c?.def?.ride) && c.state.on; if (running && !wasOn && !drove) { drove = true; G.tell(`${duo('KeyW', 'Gas')} ${duo('KeyS', 'Brake, then reverse')} ${duo('Space', c.def.ride ? 'Rear brake' : 'Handbrake')} ${duo('KeyV', 'Outside view')} ${duo('KeyF', c.def.ride ? 'Get off' : 'Get out')}`, 9); } wasOn = running; if (running && !dark && !c.state.lights && (G.weather?.night ?? 0) > .55) { dark = true; G.tell(duo('KeyB', 'Headlights') + (c.def.ride ? '' : ' ' + duo('KeyL', 'Light inside')), 8); } if (running && !dirty && !G.cars[c.state.body]?.escape && (c.state.screen?.d || 0) > .4 && !c.state.wipe) { dirty = true; G.tell(duo('KeyP', 'Wipers'), 8); }
  if (G.time - next > .15 || G.time < next) { next = G.time; think(p); }
} });
system({ name: 'tell.mark', order: 95, frame() {
  const t = target; if (!t || t.car.gone || G.view || !G.me || G.hud.words === false) { mark.hidden = true; return; } v.set(...t.at).applyQuaternion(t.car.mesh.quaternion).add(t.car.mesh.position); const far = v.distanceTo(G.camera.position); v.project(G.camera); if (v.z > 1 || Math.abs(v.x) > .97 || Math.abs(v.y) > .95 || far < .5) { mark.hidden = true; return; }
  mark.hidden = false; mark.style.transform = `translate(${((v.x + 1) / 2 * innerWidth).toFixed(1)}px,${((1 - v.y) / 2 * innerHeight).toFixed(1)}px)`; const html = '<u></u>' + (t.text ? `<b>${esc(t.text)}</b>` : ''); if (mark.html !== html) { mark.html = html; mark.innerHTML = html; }
} });
