// How long until the machine is caught, for ways of driving? The speeds and the easing are read out of mods/goal.js.   node test/goal/chase.mjs
import { readFileSync } from 'fs'; const src = readFileSync(new URL('../../src/mods/goal.js', import.meta.url), 'utf8'), PACE = eval('(' + src.match(/PACE = (\{[^}]*\})/)[1] + ')'), lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
// avg: km/h with the stops in it; every `every` minutes of driving a stop of `stop` minutes; max: hours to give up
function chase(avg, every = 25, stop = 5, max = 6, dt = .1) {
  const cruise = avg * (every + stop) / every / 3.6, period = (every + stop) * 60; let z = 0, e = PACE.start, v = PACE.far / 3.6, near = false, t = 0, seen = 0, worst = 0, most = 0, wait = 0; const gaps = {};
  for (; t < max * 3600; t += dt) {
    const drive = t % period < every * 60; if (drive) z += cruise * dt; else wait += dt; const d = Math.abs(e - z); if (d < PACE.slowTo) near = true; else if (d > PACE.quickTo) near = false;
    const k = near ? smooth(PACE.quickFrom, PACE.quickTo, d) : smooth(PACE.slowTo, PACE.slowFrom, d), want = (z > e ? PACE.near : lerp(PACE.near, PACE.far, k)) / 3.6; v += (want - v) * (1 - Math.exp(-(want < v ? .6 : .22) * dt)); e += v * dt;
    if (!seen && d < PACE.slowFrom) seen = t; most = Math.max(most, e - z); for (const h of [1, 2, 3]) if (!gaps[h] && t >= h * 3600) gaps[h] = +((e - z) / 1000).toFixed(1); if (z > e + 5) return { avg, cruise: Math.round(cruise * 3.6), slowZoneMin: Math.round(seen / 60), passMin: Math.round(t / 60), km: +(z / 1000).toFixed(1), stoppedMin: Math.round(wait / 60), biggestGapKm: +(most / 1000).toFixed(1) };
  }
  return { avg, cruise: Math.round(cruise * 3.6), passMin: 'never in ' + max + ' h', gapAfterHours: gaps, km: +(z / 1000).toFixed(1) };
}
for (const a of [35, 45, 50, 55, 70, 90]) console.log(JSON.stringify(chase(a))); console.log('one long stop of 30 min first, then 70:', (() => { const g = PACE.start + PACE.far / 3.6 * 1800; return `gap ${(g / 1000).toFixed(1)} km`; })());
