// Smooth before sharp: when the graphics chip cannot keep up, the picture is drawn with fewer lines, and with all of them again as soon as that works. The menu's Picture setting is the most it ever gets.
// Almost everything a picture costs is paid per pixel: three quarters of the lines take about half the time. A slow processor is not helped by it, nor is a screen that shows 30 pictures a second anyway: then it goes back and leaves it alone.
//   G.ease   1 all lines .. .62 of them, for sizeFor in look.js
import { G, system } from '../core.js';
const STEPS = [1, .86, .74, .62], SLOW = 21.5, FINE = 18.2, LOOK = 90;      // milliseconds per picture; how many pictures one look takes
let at = 0, times = [], work = 0, last = 0, t0 = 0, rest = 2, wait = 40, since = 0, before = 0, off = 0; const say = G.smooth = { get at() { return at; }, log: [] };
const mid = l => l.sort((a, b) => a - b)[l.length >> 1], set = (n, why) => { say.log.push([Math.round(performance.now() / 1000), STEPS[at], STEPS[n], why]); if (say.log.length > 30) say.log.shift(); at = n; G.ease = STEPS[n]; dispatchEvent(new Event('resize')); times = []; work = 0; rest = 1; since = performance.now(); };
G.ease = 1;
const from = () => { t0 = performance.now(); };
system({ name: 'smooth.start', order: -1000, fixed: from, frame: from });
system({ name: 'smooth', order: 1000, after() { work += performance.now() - t0; }, frame() {
  const now = performance.now(), d = now - last; last = now; if (document.hidden || G.paused || G.view || !document.body.classList.contains('playing') || d > 250) { times = []; work = 0; rest = 1; return; }      // a pause, another window, a hiccup: look again afterwards
  times.push(d); work += now - t0; if (times.length < LOOK) return; const ms = mid(times), own = work / LOOK; times = []; work = 0; if (rest-- > 0) return; rest = 0;
  if (before) { const was = before; before = 0; if (ms > was * .93) { off++; return set(at - 1, 'no help'); } }      // fewer lines, and hardly faster: something else is slow
  if (ms > SLOW && own < ms * .6 && at < STEPS.length - 1 && off < 2) { if (since && now - since < 20000 && say.log.at(-1)?.[3] === 'try') wait = Math.min(600, wait * 2); before = ms; return set(at + 1, 'slow'); }
  if (at && ms < FINE && now - since > wait * 1000) set(at - 1, 'try');
} });
