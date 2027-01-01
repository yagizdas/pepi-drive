// How far the machine is and how far we have come: no words at the top of the screen, but a little box everybody has taped to the left arm (art/wristbox.js). It is up as long as Tab is held, and goes down when it is let go (user).
// G.wrist = { on }: handview.js brings the own arm up, p.watch travels in the flags of net.js so that friends see it, people.js lifts the arm of a whole figure. From outside (chase, dancing) one has no arm to look at: then the same picture is shown flat.
import { G, system } from '../core.js';
import { input } from '../input.js'; import { clamp, damp } from '../lib.js'; import { LCD } from '../art/wristbox.js';

const S = G.wrist = { on: false, far: null }; let light = .05;
const box = document.createElement('div'); box.id = 'wrist'; box.append(LCD.canvas); document.body.append(box);
document.head.append(Object.assign(document.createElement('style'), { textContent: '#wrist{position:fixed;left:50%;top:18px;translate:-50% 0;padding:9px;border-radius:12px;background:#2d2f2b;box-shadow:inset 0 0 0 2px #45473f,0 3px 10px #0007;pointer-events:none;z-index:2}#wrist:not(.on){display:none}#wrist canvas{position:static;display:block;width:248px;height:200px;border-radius:6px}' }));

let next = 0, last = null, pace = 0, whole = 0;
const driven = p => { const F = G.far, z = (p.pos.z + G.origin.z) / 1000, k = Math.max(0, G.dev?.allowed ? Math.max(F?.trip || 0, z) : F?.trip || 0); return (Math.floor(k * 10) / 10).toFixed(1); };      // the same number as "This trip" in the menu (far.js); in developer mode, where nothing counts, the place on the road
function read(p) {
  const trip = driven(p);
  if (!G.edge) return LCD.paint({ num: '----', unit: 'KM', way: 0, top: 'MACHINE', trip, k: 0 }); const gap = -G.edge.past(p.pos.z + G.origin.z), t = G.time; if (!whole || gap > whole + 3000) { whole = Math.max(30000, gap); last = null; pace = 0; } whole = Math.max(whole, gap);
  if (last && t > last.t + .9) { const v = (last.gap - gap) / (t - last.t); if (Math.abs(v) < 90) pace += (v - pace) * .35; else pace = 0; last = { t, gap }; } last ||= { t, gap };       // metres per second we gain on it, smoothed over a few seconds
  const dead = G.edge.dead, m = S.far = Math.max(0, gap - (dead ? 0 : 80)), k = pace * 3.6; if (dead) return LCD.paint({ num: '----', unit: '', way: 0, top: gap > 5 ? 'DRIVE ON' : 'NO SIGNAL', trip, k: 1 });
  LCD.paint({ num: m >= 1000 ? (Math.floor(m / 100) / 10).toFixed(1) : String(Math.round(m / 10) * 10), unit: m >= 1000 ? 'KM' : 'M', way: m < 15 ? 0 : k > 2 ? 1 : k < -2 ? -1 : 0, top: m < 15 ? 'HERE' : 'MACHINE', trip, k: clamp(1 - m / whole) });
}
system({ name: 'watch', order: 6.1, frame(dt) {
  const p = G.me; if (!p) return; const can = !p.dead && !p.limp && !G.view && !G.menu?.open && !input.owner && !(p.seat && G.beyond?.bound?.(p));
  S.on = can && input.held('Tab'); p.watch = S.on;
  light = damp(light, S.on ? .15 : .05, 6, dt); LCD.glow(light); box.classList.toggle('on', S.on && !!G.chase); const t = performance.now(); if (t > next) { next = t + 200; read(p); }
} });
