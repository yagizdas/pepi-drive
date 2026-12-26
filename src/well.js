// The rules of the well, without a picture: mods/limbo.js plays them, test/limbo/hands.mjs lets made-up hands climb. No randomness but the seed, metres and seconds.
// Left and right hand in turn, but every hold has a key of its own: W, A, S or D, in no order. Holds with cracks break if you hang on them. When dust comes down the keys of both hands have to be held. Something that takes the world apart comes up from below.
import { clamp, lerp, smooth, rng } from './lib.js';
export const WELL = { high: 40, gap: .5, side: .2, start: -8, speed: .4, worse: .2, most: 1.85, lead: 13, reach: .34, quick: .23, crumble: 1.25, warn: 1.5, blow: 1.5, grace: .28, gusts: [8.2, 15.6, 22.4, 28.6, 34.2] };
const NEXT = { W: 'ADAD', S: 'ADAD', A: 'WSD', D: 'WSA' };              // never the same key twice, and never W next to S: one finger has both
export function makeHolds(seed = 1, level = 0) {
  const r = rng(seed * 7 + 3), n = Math.round(WELL.high / WELL.gap) + 2, out = []; let last = 0, key = 'WASD'[Math.floor(r() * 4)];
  for (let i = 0; i < n; i++) { const y = i * WELL.gap, bad = i > 9 && i < n - 4 && i - last > 3 && !WELL.gusts.some(g => Math.abs(g - y) < 1.3) && r() < .2 + level * .04; if (bad) last = i; const N = NEXT[key]; key = N[Math.floor(r() * N.length)]; out.push({ y, k: key, s: i % 2 ? 1 : -1, x: (i % 2 ? 1 : -1) * WELL.side + (r() - .5) * .07, tilt: (r() - .5) * .22, bad, gone: false, t: 0 }); }
  return out;
}
/* step(dt, { hit: keys just pressed, held: { W, A, S, D } }) ; tell(what) gets: reach grip flow slip crack break warn blow brace torn near caught won */
export function makeClimb({ seed = 1, level = 0, tell = () => {} } = {}) {
  const H = makeHolds(seed, level), fast = WELL.speed * Math.min(WELL.most, 1 + WELL.worse * level);
  const C = { H, level, i: 1, y: H[1].y, t: 0, void: WELL.start, go: null, next: '', flow: 0, since: 0, stun: 0, fall: null, gust: null, gusted: 0, brace: false, won: false, caught: false, slips: 0, wild: 0, shake: 0,
    get want() { return H[C.i + 1]?.k ?? ''; }, get gap() { return C.y - C.void; } };
  const drop = (n, why) => { const to = Math.max(1, C.i - n); C.fall = { from: C.y, to, t: 0, T: .22 + .1 * (C.i - to) }; C.go = null; C.next = ''; C.flow = 0; C.slips++; tell(why); };
  const reach = () => { C.next = ''; const quick = C.since < .3; if (quick) { C.flow = Math.min(6, C.flow + 1); if (C.flow === 3) tell('flow'); } else C.flow = Math.max(0, C.flow - 2); C.go = { t: 0, T: lerp(WELL.reach, WELL.quick, C.flow / 6), from: C.y }; tell('reach'); };
  const wrong = () => { C.stun = .38; C.flow = 0; C.wild += 1; if (C.wild > 2.2) { C.wild = 0; drop(4, 'torn'); C.stun = .5; } else { C.slips++; tell('slip'); } };      // one wrong key costs a moment, three in a row cost the grip
  C.step = (dt, k) => {
    if (C.won || C.caught) return; C.t += dt; C.since += dt; C.stun = Math.max(0, C.stun - dt); C.wild = Math.max(0, C.wild - dt * .3);
    const g = C.gust, side = k.hit.length > 2 ? '?' : k.hit.includes(C.want) ? C.want : k.hit[0] || '';
    if (g) { g.t += dt; C.brace = !!(k.held[H[C.i].k] && k.held[H[C.i - 1]?.k]) && !C.go && !C.fall; if (g.t >= WELL.warn && !g.on) { g.on = true; tell('blow'); } if (g.on) { g.loose = C.brace ? 0 : g.loose + dt; if (C.brace && !g.held) { g.held = true; tell('brace'); } if (g.loose > WELL.grace && !g.torn && !C.fall) { g.torn = true; drop(4, 'torn'); C.stun = .5; } } if (g.t > WELL.warn + WELL.blow) { C.gust = null; C.brace = false; C.since = 9; } }
    else if (C.gusted < WELL.gusts.length && C.y >= WELL.gusts[C.gusted] && !C.fall) { C.gusted++; C.gust = { t: 0, on: false, loose: 0, held: false, torn: false }; tell('warn'); }
    if (side && !g && (C.go ? side !== H[C.i + 1].k && side !== H[C.i + 2]?.k : C.stun)) C.wild += .45;                          // hammering on everything does not help
    if (C.fall) { const f = C.fall; f.t += dt; C.y = lerp(f.from, H[f.to].y, smooth(0, 1, f.t / f.T)); if (f.t >= f.T) { C.i = f.to; for (let j = f.to - 1; j < H.length; j++) if (H[j].gone) { H[j].gone = false; H[j].bad = false; } C.y = H[C.i].y; C.fall = null; C.stun = Math.max(C.stun, .32); C.since = 9; tell('grip'); } }
    else if (C.go) { const o = C.go, to = H[C.i + 1]; o.t += dt; const after = H[C.i + 2]?.k; if (side && o.t > o.T * .25 && k.hit.length < 3 && k.hit.includes(after)) C.next = after; const p = o.t / o.T; C.y = lerp(o.from, to.y, smooth(.45, 1, p)); if (p >= 1) { C.i++; C.y = to.y; C.go = null; C.since = 0; if (C.wild > 2.2) { wrong(); return; } to.t = 0; tell('grip'); if (to.bad) tell('crack'); if (C.i >= H.length - 2) { C.won = true; tell('won'); return; } if (C.next === C.want && !C.gust?.on && !C.stun) reach(); C.next = ''; } }
    else if (side && !C.stun && !(g && g.on)) { if (side === C.want) reach(); else wrong(); }
    const h = H[C.i]; if (h.bad && !h.gone && !C.fall) { h.t += dt; if (h.t > WELL.crumble) { h.gone = true; if (!C.go || C.go.t < C.go.T * .4) drop(3, 'break'); else tell('crumb'); } }
    C.void = Math.max(C.void + fast * dt * (g ? .35 : 1), C.y - WELL.lead); const near = C.gap < 3.2; if (near && !C.near) tell('near'); C.near = near; if (C.gap < .55) { C.caught = true; tell('caught'); }
  };
  return C;
}
