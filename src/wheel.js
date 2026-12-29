// A steering wheel (beta). Browsers do not know which of its axes is the gas and which the brake, so the player shows it once (menu.js, page "wheel"); kept on this computer.
// Pedals or a shifter with a plug of their own work too: every binding remembers its device. { d: device, a: axis, up, down } or { d, b: button }
const STORE = 'pepi-drive.wheel', num = Number.isFinite, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const BUTTONS = [['gear+', 'gear up'], ['gear-', 'gear down'], ['Space', 'handbrake'], ['KeyE', 'start the engine'], ['KeyF', 'get in and out'], ['KeyN', 'horn'], ['KeyB', 'headlights'], ['KeyV', 'see the car from outside']];
export const plugged = () => [...(navigator.getGamepads?.() || [])].filter(g => g?.connected);
const okBind = o => o && typeof o.d === 'string' && (num(o.b) || num(o.a) && num(o.up) && num(o.down) && Math.abs(o.down - o.up) > .2);
function load() { try { const o = JSON.parse(localStorage.getItem(STORE)), s = o?.steer; if (typeof s?.d !== 'string' || ![s.a, s.l, s.c, s.r].every(num) || (s.l - s.c) * (s.r - s.c) >= 0) return null; return { steer: s, gas: okBind(o.gas) ? o.gas : null, brake: okBind(o.brake) ? o.brake : null, keys: BUTTONS.flatMap(([c]) => okBind(o.keys?.[c]) ? [[c, o.keys[c]]] : []) }; } catch { return null; } }
let mine = load(); const awake = new Set();
const save = o => { try { o ? localStorage.setItem(STORE, JSON.stringify(o)) : localStorage.removeItem(STORE); } catch { /* private window */ } mine = o ? { ...o, keys: Object.entries(o.keys) } : null; };
export const wheel = { get set() { return !!mine; }, forget: () => save(null), owns: g => !!mine && (mine.steer.d === g.id || mine.gas?.d === g.id || mine.brake?.d === g.id) };
// Until it is touched for the first time an axis says exactly 0, whatever the pedal does. For most pedals 0 would be half pressed.
function axisOf(l, d, a) { const v = l.find(g => g.id === d)?.axes[a]; if (!num(v)) return null; const k = d + a; if (v !== 0) awake.add(k); return awake.has(k) ? v : null; }
const turned = (s, v) => { const x = (v - s.c) * (s.l - s.c) > 0 ? (v - s.c) / (s.l - s.c) : -(v - s.c) / (s.r - s.c), l = Math.abs(x); return l < .015 ? 0 : Math.sign(x) * Math.min(1, (l - .015) / .97); };      // + is left, like everywhere
const pressed = (l, o) => { if (!o) return 0; if (num(o.b)) return clamp(l.find(g => g.id === o.d)?.buttons[o.b]?.value || 0); const v = axisOf(l, o.d, o.a); return v === null ? 0 : clamp(((v - o.up) / (o.down - o.up) - .04) / .92); };
export function read() {
  if (!mine) return null; const l = plugged(), g = l.find(g => g.id === mine.steer.d); if (!g) return null; const v = axisOf(l, mine.steer.d, mine.steer.a);
  return { g, s: v === null ? 0 : turned(mine.steer, v), gas: pressed(l, mine.gas), brake: pressed(l, mine.brake), keys: mine.keys.map(([c, o]) => [c, pressed(l, o) > .5]) };
}
/* ---------- showing it once ---------- */
const STEPS = [['left', 'Turn the wheel left, as far as you want for the sharpest corner. Hold it there.'], ['right', 'Now the same to the right. Hold it there.'], ['middle', 'Back to the middle, and hold it straight.'], ['gas', 'Press the gas all the way down and hold it.'], ['gasUp', 'Let go of the gas.'], ['brake', 'Press the brake all the way down and hold it.'], ['brakeUp', 'Let go of the brake.'], ...BUTTONS.map(([c, t]) => ['key:' + c, `Press the button for: ${t}.`])];
let step = -1, base = new Map(), was = new Map(), got = {}, still = null; const id = (g, i, n) => `${n}|${i}|${g.id}`;
export const setup = {
  get step() { return step; }, get count() { return STEPS.length; }, get text() { return !plugged().length ? 'Press any button on the wheel.' : step < 0 ? '' : step >= STEPS.length ? 'That is all. Try it: the bars follow the wheel and the pedals.' : STEPS[step][1]; }, get done() { return step >= STEPS.length; }, get canSkip() { return step > 2 && step < STEPS.length; },
  start() { got = { steer: null, gas: null, brake: null, keys: {} }; go(0); }, stop() { step = -1; }, skip() { if (!setup.canSkip) return; const k = STEPS[step][0]; go(step + (k === 'gas' || k === 'brake' ? 2 : 1)); }, tick,
};
function go(n) { step = n; base.clear(); still = null; for (const g of plugged()) { g.axes.forEach((v, i) => { const q = id(g, i, 'a'); base.set(q, v); was.set(q, v); }); g.buttons.forEach((b, i) => base.set(id(g, i, 'b'), b.pressed)); } if (n === STEPS.length) save(got); }
const hold = (key, v, now, ms) => { if (!still || still.key !== key || Math.abs(still.v - v) > .02) { still = { key, v, t: now }; return false; } return now - still.t > ms; };
function tick(now) {
  if (step < 0 || step >= STEPS.length) return; const l = plugged(), k = STEPS[step][0], ax = [], bt = [];
  for (const g of l) { g.axes.forEach((v, i) => { const q = id(g, i, 'a'); if (!base.has(q) || was.get(q) === 0 && Math.abs(v) > .85) base.set(q, v); was.set(q, v); ax.push({ g, i, q, v, far: Math.abs(v - base.get(q)) }); });      // from exactly 0 to the end in one go: not a foot, the axis just woke up
    g.buttons.forEach((b, i) => { const q = id(g, i, 'b'); if (!base.has(q)) base.set(q, b.pressed); if (!b.pressed) base.set(q, false); bt.push({ g, i, q, v: b.value, hit: b.pressed && !base.get(q) }); }); }
  const S = got.steer, top = (L, need) => L.filter(o => o.far > need).sort((a, b) => b.far - a.far)[0], at = o => ax.find(x => x.g.id === o.d && x.i === o.a)?.v, sure = (key, v, ms = 450) => v !== undefined && hold(key, v, now, ms);
  if (k === 'left') { const o = top(ax.filter(o => Math.abs(o.v) <= 1.01), .08); if (o && sure(o.q, o.v, 700)) { got.steer = { d: o.g.id, a: o.i, l: o.v, c: base.get(o.q), r: 0 }; go(step + 1); } else if (!o) still = null; return; }
  if (k === 'right') { const v = at(S); if ((v - S.c) * (S.l - S.c) < 0 && Math.abs(v - S.c) > .08) { if (sure('r', v, 700)) { S.r = v; go(step + 1); } } else still = null; return; }
  if (k === 'middle') { const v = at(S), t = (v - S.l) / (S.r - S.l); if (t > .25 && t < .75) { if (sure('m', v, 700)) { S.c = v; go(step + 1); } } else still = null; return; }
  if (k === 'gas' || k === 'brake') {
    const o = top(ax.filter(o => o.g.id !== S.d || o.i !== S.a), .3), b = bt.find(b => b.hit); if (o) { if (sure(o.q, o.v)) { got[k] = { d: o.g.id, a: o.i, down: o.v, up: null }; go(step + 1); } } else if (b) { if (sure(b.q, 1)) { got[k] = { d: b.g.id, b: b.i }; go(step + 1); } } else still = null; return;
  }
  if (k === 'gasUp' || k === 'brakeUp') { const o = got[k.slice(0, -2)]; if ('b' in o) { if (!bt.find(x => x.g.id === o.d && x.i === o.b && x.v > .1)) go(step + 1); return; } const v = at(o); if (Math.abs(v - o.down) > .3) { if (sure('u', v)) { o.up = v; go(step + 1); } } else still = null; return; }
  const taken = [got.gas, got.brake, ...Object.values(got.keys)], b = bt.find(b => b.hit && !taken.some(o => o && o.d === b.g.id && o.b === b.i)); if (b) { got.keys[k.slice(4)] = { d: b.g.id, b: b.i }; go(step + 1); }
}
