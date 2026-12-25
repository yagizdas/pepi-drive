// Pilots with human hands. drive(P, { delay, jitter }) plays; search() breeds one that knows the figure. node pilot.mjs '{tune}' tries seed
import R from '@dimforge/rapier3d-compat'; import { makeWalk, TICK, LUMPS } from '../../src/mods/limbo.js'; import { rng } from '../../src/lib.js'; await R.init();
// fold: how long the knee is up; pushAt: when the standing leg starts to push, pushFor: how long; land: rest after touching down; gate: the body must be this far past the standing foot; back: if it leans further than this, wait
export const P0 = { fold: .22, foldGo: .15, pushAt: .05, pushFor: .35, rest: .15, gate: -.05, vk: .1, v0: .5, pk: .3, slow: .9, first: .8, high: .06, wait: .1, gust: .4, brace: .5 };
export function drive(P, h = {}, over, max = 240, see) {
  const m = makeWalk(over), r = rng(h.seed || 1), D = Math.round((h.delay || 0) / TICK), H = []; let a = 'L', t = 0, on = false, steps = 0, top = 0, stall = 0, late = 0; const nz = () => (r() + r() + r() - 1.5) * 1.15 * (h.jitter || 0);
  for (let n = 0; n < max * 60 && !m.limp && !m.won && stall < 420; n++) {
    if (m.z > top + .1) { top = m.z; stall = 0; } else stall++; const b = a === 'L' ? 'R' : 'L'; H.push({ z: m.com, v: m.vel, p: m.pitch, L: m.parts.footL.translation().z, R: m.parts.footR.translation().z, dL: m.leg.L.down, dR: m.leg.R.down }); const o = H[Math.max(0, H.length - 1 - D)]; t += TICK;
    const i = { Lf: 0, Lp: 0, Rf: 0, Rp: 0 };
    if (!on) { if (m.wind > P.gust) { t = Math.min(t, .1); i.Lp = i.Rp = P.brace > .5 ? 1 : 0; } else if (t > P.rest + late + (Math.abs(o.p) > .16 ? P.wait : 0) && (o.z - o[b] > P.gate || t > P.slow)) { on = true; t = 0; late = nz(); } }
    if (on) { const k = steps ? 1 : P.first, near = LUMPS.some(([z]) => z - o[a] > -.12 && z - o[a] < .6) ? 1 : 0, up = Math.max(.08, P.fold + near * P.high + P.vk * (o.v - P.v0) + P.pk * o.p) * k + late; i[a + 'f'] = t < up ? 1 : 0; i[b + 'p'] = t > P.pushAt && t < P.pushAt + P.pushFor * k + late ? 1 : 0; if (t > Math.max(up + P.foldGo, P.pushAt + P.pushFor * k)) { on = false; t = 0; a = b; steps++; late = nz(); } }
    m.step(i); see?.(m, i, n);
  } const out = { z: +(m.won ? GOALZ : m.limp ? m.fellAt : m.z).toFixed(2), t: +m.t.toFixed(1), won: m.won, steps }; m.free(); return out;
} const GOALZ = 30;
export function search(over, h = {}, n = 480, seed = 1, start = P0, seeds = 1, spread = 1, max = 90) {
  const r = rng(seed * 977), g = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(6.2832 * r()), keys = Object.keys(start), N = 24, E = 6;
  const score = p => { let s = 0; for (let k = 0; k < seeds; k++) { const o = drive(p, { ...h, seed: k + 1 }, over, max); s += o.z + (o.won ? 8 - o.t * .05 : 0); } return s / seeds; };
  let mean = { ...start }, sd = {}; for (const k of keys) sd[k] = spread * Math.max(.05, Math.abs(start[k]) * .5); let best = start, bs = score(start);
  for (let c = 0; c < n; c += N) { const pop = []; for (let k = 0; k < N; k++) { const p = {}; for (const x of keys) p[x] = (k < 3 ? best[x] : mean[x]) + g() * sd[x] * (k < 3 ? .3 : 1); pop.push([score(p), p]); } pop.sort((a, b) => b[0] - a[0]); if (pop[0][0] > bs) { bs = pop[0][0]; best = pop[0][1]; }
    for (const x of keys) { let m = 0, v = 0; for (let k = 0; k < E; k++) m += pop[k][1][x] / E; for (let k = 0; k < E; k++) v += (pop[k][1][x] - m) ** 2 / E; mean[x] = mean[x] * .3 + m * .7; sd[x] = Math.max(sd[x] * .45, sd[x] * .3 + Math.sqrt(v) * .75); } }
  return { best, score: bs };
}
export const round = o => JSON.stringify(o, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v);
if (process.argv[1].endsWith('pilot.mjs')) { const over = JSON.parse(process.argv[2] || '{}'), t = Date.now(), a = search(over, JSON.parse(process.argv[5] || '{}'), +(process.argv[3] || 480), +(process.argv[4] || 1)); console.log(process.argv[4] || 1, a.score.toFixed(2), round(a.best), round(drive(a.best, {}, over)), Math.round((Date.now() - t) / 1000) + 's'); }
