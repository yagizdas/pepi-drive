// Controller (beta). Off unless switched on in Settings: then nothing in here runs and no controller is even looked for.
// Buttons press the same keys the keyboard has (input.fake). The sticks and triggers are only read where no key is held (input.stick, G.pad.car), so the keyboard always wins.
import { G, system, on, get } from '../core.js'; import { clamp } from '../lib.js';
import { input } from '../input.js'; import { wheel, read, plugged, setup } from '../wheel.js';
// which key a button is, by its place on the pad: 0 below, 1 right, 2 left, 3 above, 4/5 shoulders, 6/7 triggers, 8 back, 9 start, 10/11 sticks, 12 to 15 cross up, down, left, right
const FOOT = { 0: 'Space', 1: 'KeyC', 2: 'KeyE', 3: 'KeyF', 4: 'KeyG', 5: 'KeyR', 6: 'Mouse2', 7: 'Mouse0', 8: 'KeyX', 10: 'ShiftLeft', 11: 'KeyT', 12: 'far', 13: 'near', 14: 'slot-', 15: 'slot+' };
const CAR = { 0: 'Space', 1: 'Mouse0', 2: 'KeyE', 3: 'KeyF', 4: 'gear-', 5: 'gear+', 8: 'KeyR', 10: 'KeyN', 11: 'KeyV', 12: 'KeyB', 13: 'KeyT', 14: 'KeyP', 15: 'KeyG' }, DEAD = { ...FOOT, 8: 'Tab' };
const XBOX = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'L3', 'R3', '↑', '↓', '←', '→'], SONY = ['✕', '○', '□', '△', 'L1', 'R1', 'L2', 'R2', 'Create', 'Options', 'L3', 'R3', '↑', '↓', '←', '→'];
const LOOK = 1250, EDGE = .16, FIRM = .35;                              // look: mouse pixels a second at full stick. EDGE: a worn stick never rests at zero. FIRM: this much is a hand, not a worn stick
const S = G.pad = { on: false, used: false, car: null, found: '', set, name, list }, down = new Map(), held = new Set(), stick = { x: 0, y: 0, rx: 0, ry: 0 }; let names = XBOX, map = FOOT, digit = null, turn = false, run = false, start = false, buzzAt = 0;

function set(v) { v = !!v; if (v === S.on) return; S.on = v; input.stick = v ? axis : null; if (!v) { calm(); calm(true); turn = false; S.car = null; S.used = false; S.found = ''; } }
const driving = p => { const e = p?.seat?.i === 0 && !p.dead && !input.owner && get(p.seat.to); return e && (e.def.parts || e.def.ride) ? e : null; };
function calm(ofWheel = false) { const its = k => typeof k === 'string' === ofWheel; for (const k of [...down.keys()]) if (its(k)) lift(k); for (const k of held) if (its(k)) held.delete(k); if (ofWheel) return; if (digit) { input.fake(digit, false); digit = null; } if (run) { run = false; input.fake('ShiftLeft', false); } stick.x = stick.y = stick.rx = stick.ry = 0; }
// what a pair of keys would say, from the left stick
function axis(a, b) {
  if (!S.used) return 0; const p = G.me; if (a === 'KeyS' && b === 'KeyW') return stick.y; if (a === 'KeyA' && b === 'KeyD') return stick.x; if (a === 'KeyD' && b === 'KeyA') return -stick.x;
  if (a === 'KeyQ' && p?.seat && !driving(p)) { const e = get(p.seat.to), s = e?.def.seats?.(e)[p.seat.i]; return stick.x * Math.sign(s?.at[0] || 1); } return 0;
}
function round(x, y) { const l = Math.hypot(x, y); if (l < EDGE) return [0, 0]; const k = Math.min(1, (l - EDGE) / (.95 - EDGE)) / l; return [x * k, y * k]; }
const line = v => { const l = Math.abs(v); return l < .09 ? 0 : Math.sign(v) * Math.min(1, (l - .09) / .87) ** 1.4; }, pull = v => v < .05 ? 0 : Math.min(1, (v - .05) / .9);
const pad = () => plugged().find(g => g.mapping === 'standard' && !wheel.owns(g)) || null;
const firm = g => g.buttons.some((b, i) => i === 6 || i === 7 ? b.value > FIRM : b.pressed) || g.axes.slice(0, 4).some(v => Math.abs(v) > FIRM);
function lift(i) { const c = down.get(i); down.delete(i); if (c && /^[A-Z]/.test(c) && ![...down.values()].includes(c)) input.fake(c, false); }
function push(i, c) {
  if (c === 'KeyR' && map === CAR && !(get(G.me?.seat?.to)?.def.parts && G.under?.rams(get(G.me.seat.to)))) c = 'Tab'; if (c === 'far' && map === FOOT && !G.me?.held && !G.dances?.open) c = 'Tab'; if (c === 'near' && !G.me?.held && !G.dances?.open) c = 'KeyB'; if (!c) return; if (c === 'ShiftLeft') { run = !run; input.fake(c, run); return; } down.set(i, c); if (/^[A-Z]/.test(c)) return input.fake(c, true);
  if (c === 'gear+' || c === 'far') input.wheel--; else if (c === 'gear-' || c === 'near') input.wheel++;
  else if (!digit) { const B = G.pockets?.bag(G.me), at = B?.state.sel ?? -1, n = c === 'slot+' ? at + 1 : at < 0 ? 3 : at - 1; digit = 'Digit' + ((n + 4) % 4 + 1); input.fake(digit, true); }
}
system({ name: 'pad', order: -900, frame(dt) {
  if (!S.on) return; const p = G.me; if (G.menu?.at === 'wheel') { calm(); calm(true); return setup.tick(performance.now()); }
  const g = pad(), w = read(); S.found = g ? 'yes' : w ? 'wheel' : plugged().length ? 'other' : ''; const car = p && driving(p); turning(w, p, car);
  if (hands(g, p, car, dt) === 'menu') return; const one = car && S.used && g, two = car && turn && w; if (one || two) { const a = S.car ||= { s: 0, g: 0, b: 0 }, b = g?.buttons; a.s = one && -line(g.axes[0]) || two && w.s || 0; a.g = Math.max(one ? pull(b[7]?.value || 0) : 0, two ? w.gas : 0); a.b = Math.max(one ? pull(b[6]?.value || 0) : 0, two ? w.brake : 0); } else S.car = null;
  if (p) feel(p, dt);
} });
function hands(g, p, car, dt) {
  if (!g) { if (S.used) { S.used = false; calm(); } return; }
  names = /054c|playstation|dualsense|dualshock/i.test(g.id) ? SONY : XBOX; if (firm(g)) S.used = true; const st = g.buttons[9]?.pressed, hit = st && !start; start = st;
  const load = window.pepiLoading; if (load?.on) { for (let i = 0; i < 16; i++) { const d = g.buttons[i]?.pressed; if (d && !held.has(i)) { held.add(i); load.skip(); } else if (!d) held.delete(i); } return; }      // the loading screen: a button only skips it
  if (hit) { if (G.menu?.open) G.menu.drive(); else document.exitPointerLock?.(); return 'menu'; } if (!S.used || !p || G.menu?.open) return calm();
  if (digit) { input.fake(digit, false); digit = null; } map = car ? CAR : p.dead ? DEAD : FOOT;
  const [ax, ay, bx, by] = g.axes; [stick.x, stick.y] = round(ax, -ay); [stick.rx, stick.ry] = round(bx, by); if (run && Math.hypot(stick.x, stick.y) < .3) { run = false; input.fake('ShiftLeft', false); }
  for (let i = 0; i < 16; i++) if (i !== 9) { const b = g.buttons[i]; if (!b) continue; const was = held.has(i), d = i === 6 || i === 7 ? b.value > (was ? .25 : .4) : b.pressed; if (d !== was) { d ? held.add(i) : held.delete(i); d ? push(i, map[i]) : lift(i); } }
  const l = Math.hypot(stick.rx, stick.ry), k = l * LOOK * Math.min(dt, .05); input.dx += stick.rx * k; input.dy += stick.ry * k * .75;
}
// a steering wheel that was set up (../wheel.js). It stays where it was left, so only a pedal or a button says that somebody is using it.
function turning(w, p, car) {
  if (!w || !p || G.menu?.open) { if (!w) turn = false; return calm(true); } if (w.gas > .1 || w.brake > .1 || w.keys.some(([, d]) => d)) turn = true; if (!turn) return;
  for (const [c, d] of w.keys) { const k = 'w' + c, was = held.has(k); if (d === was) continue; if (d) { held.add(k); if (car || c === 'KeyF' || c === 'KeyE') push(k, c); } else { held.delete(k); lift(k); } }
}
/* ---------- what it says on the screen ---------- */
function name(code) { if (!S.on || !S.used) return null; if (map === CAR && (code === 'KeyW' || code === 'KeyS')) return names[code === 'KeyW' ? 7 : 6]; if (/^Key[WASD]$/.test(code)) return 'Left stick'; for (const i in map) if (map[i] === code) return names[i]; return null; }
function list() { const n = names; return [['On foot', [['Left stick', 'Walk. Press it to run'], ['Right stick', 'Look around'], [n[7], 'Pick up, pull or use'], [n[6], 'Kick, throw, aim'], [n[2], 'Open, fit, push'], [n[3], 'Get in'], [n[0], 'Jump'], [n[1], 'Crouch'], [n[4], 'Put down'], [n[5], 'Turn it, reload'], [n[11], 'Put it in the boot'], ['← →', 'Pockets'], ['↑ ↓', 'Hold further or nearer'], ['↑', 'Empty hands: hold to look at your arm, how far the machine is'], ['↓', 'Empty hands: dances. ↑ ↓ and ' + n[0] + ' pick one'], [n[8], 'Relieve yourself']]],
  ['In the car', [['Left stick', 'Steer'], [n[7], 'Gas'], [n[6], 'Brake and reverse'], [n[0], 'Handbrake'], [n[2], 'Hold to start the engine'], [n[3], 'Get out'], [n[4] + ' ' + n[5], 'Gear down, gear up'], [n[1], 'Use your hand'], [n[10], 'Horn'], [n[11], 'See the car from outside'], ['↑', 'Headlights'], ['↓', 'Seat belt'], ['←', 'Wipers'], ['→', 'Fire the guns on the car'], [n[8], 'Hold to look at your arm. With hydraulic springs: those'], [n[9], 'Menu']]]]; }
/* ---------- rumble: crashes, blows, shots, rough ground ---------- */
let y0 = 0, v0 = 0, seat = null, rough = 0, big = 0;
function buzz(strong, weak, ms) { const g = S.used ? pad() : turn ? read()?.g : null; g?.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: clamp(strong), weakMagnitude: clamp(weak) })?.catch?.(() => {}); }
function thump(k, ms) { if (!S.on || G.time < big && k < .5) return; big = G.time + ms / 1000; buzz(k, k * .7, ms); }
function feel(p, dt) {
  if (G.paused || !p.seat || p.seat.to !== seat) { seat = p.seat?.to; y0 = p.eye.y; v0 = 0; rough = 0; return; } const v = (p.eye.y - y0) / Math.max(dt, .004), a = Math.abs(v - v0) / Math.max(dt, .004); y0 = p.eye.y; v0 = v; rough += ((a < 200 ? a : 0) - rough) * (1 - Math.exp(-10 * dt));
  if (G.time > big && G.time > buzzAt && rough > 5) { buzzAt = G.time + .1; buzz(0, clamp((rough - 5) / 45, 0, .5), 120); }
}
on('crash', (e, dv) => { if (S.on && e && e.id === G.me?.seat?.to && dv > 1.2) thump(clamp(dv / 12, .2, 1), dv > 6 ? 420 : 200); }); on('hurt', (p, n) => { if (S.on && p === G.me && n > 2) thump(clamp(n / 40, .25, .9), 220); });
/* ---------- the hand goes back to the keyboard ---------- */
for (const n of ['keydown', 'mousedown']) addEventListener(n, e => { if (!S.on) return; if (turn && /^Key[WASD]$/.test(e.code)) { const w = read(); if (!w || w.gas < .1 && w.brake < .1) turn = false; } if (!S.used) return; const g = pad(); if (g && firm(g)) return; S.used = false; calm(); }); on('lock', l => { if (!l && S.on) { calm(); calm(true); S.car = null; } });
