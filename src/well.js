// The rules of the well, without a picture: mods/limbo.js plays them, test/limbo/hands.mjs lets made-up hands climb. No randomness but the seed, metres and seconds.
// Left and right hand in turn, but every hold has a key of its own: W, A, S or D, in no order. Holds with cracks break if you hang on them. When dust comes down the keys of both hands have to be held. Something that takes the world apart comes up from below.
// An ordinary player should get out about four times in five the first time, three in five the second, two in five the third (the user, 27 December 2026), and there is no fourth. Every climb is longer and adds a trick: the horn takes the letters away, holds that want two keys, letters that change at the last moment.
import { clamp, lerp, smooth, rng } from './lib.js';
export const WELL = { gap: .5, side: .2, start: -8, reach: .34, quick: .23, crumble: 1.6, warn: 1.7, blow: 1.4, grace: .4, most: 181, flee: 20, climbs: 3,
  friends: { high: 44, more: 5, cap: 90, speed: [.65, .665, .7], lead: 24, torn: 10, broke: 5, tricks: { dark: 1, two: 1, swap: 2, flee: 9 } },
  alone: { high: 40, more: 5, cap: 90, speed: [.665, .67, .71], lead: 24, torn: 10, broke: 5, tricks: { dark: 1, two: 1, swap: 2, flee: 9 } } };      // climbs: how many a trip has; after the last one only a friend, a serum or a stretcher helps. high, more: metres at first and per climb; speed: of what comes from below, first, second, third climb; torn, broke: how many holds a mistake costs
const NEXT = { W: 'ADAD', S: 'ADAD', A: 'WSD', D: 'WSA' }, PAIR = { A: ['WD', 'SD'], D: ['WA', 'SA'], W: ['AD'], S: ['AD'] }, AFTER = { AD: 'WS', WD: 'A', SD: 'A', WA: 'D', SA: 'D' };              // never the same key twice, and never W next to S: one finger has both
export const highOf = (level, alone) => { const M = alone ? WELL.alone : WELL.friends; return Math.min(M.cap, M.high + M.more * level); };
export function makeHolds(seed = 1, level = 0, alone = false) {
  const M = alone ? WELL.alone : WELL.friends, has = t => level >= M.tricks[t], high = highOf(level, alone) + (has('flee') ? WELL.flee : 0), r = rng(seed * 7 + 3), n = Math.round(high / WELL.gap) + 2, out = [], gusts = []; let last = 0, odd = 6, key = 'WASD'[Math.floor(r() * 4)];
  for (let y = 8.2; y < high - 4; y += 6 + r() * 2.4) gusts.push(y);
  for (let i = 0; i < n; i++) {
    const y = i * WELL.gap, calm = i > 9 && i < n - 4 && !gusts.some(g => Math.abs(g - y) < 1.3), bad = calm && i - last > 3 && r() < .2 + Math.min(level, 5) * .03; if (bad) last = i; const h = { y, k: '', k2: '', alt: '', s: i % 2 ? 1 : -1, x: (i % 2 ? 1 : -1) * WELL.side + (r() - .5) * .07, tilt: (r() - .5) * .22, bad, gone: false, t: 0 };
    if (calm && !bad && i - odd > 4 && has('two') && r() < .2) { const P = PAIR[key], p = P[Math.floor(r() * P.length)]; h.k = p[0]; h.k2 = p[1]; key = p; odd = i; } else { const N = AFTER[key] || NEXT[key]; h.k = key = N[Math.floor(r() * N.length)]; if (calm && !bad && i - odd > 4 && has('swap') && r() < .24) { h.alt = '?'; odd = i; } } out.push(h);
  }
  for (let i = 1; i < n - 1; i++) if (out[i].alt) { const a = out[i - 1], b = out[i + 1], l = [...'WASD'].filter(c => c !== out[i].k && !a.k2 && !b.k2 && NEXT[a.k].includes(c) && NEXT[c].includes(b.k)); out[i].alt = l.length ? l[Math.floor(r() * l.length)] : ''; }
  out.gusts = gusts; return out;
}
/* step(dt, { hit: keys just pressed, held: { W, A, S, D } }) ; tell(what) gets: reach grip flow slip crack break warn blow brace torn near swap flee caught won ; blind(s): no letters for that long */
export function makeClimb({ seed = 1, level = 0, alone = false, tell = () => {} } = {}) {
  const M = alone ? WELL.alone : WELL.friends, H = makeHolds(seed, level, alone), fast = M.speed[Math.min(level, M.speed.length - 1)], dark = level >= M.tricks.dark;
  const C = { H, level, alone, high: highOf(level, alone), fled: level < M.tricks.flee, i: 1, y: H[1].y, t: 0, void: WELL.start, go: null, next: '', flow: 0, since: 0, stun: 0, fall: null, gust: null, gusted: 0, brace: false, won: false, caught: false, slips: 0, wild: 0, dark: 0, late: 0,
    get want() { return H[C.i + 1]?.k ?? ''; }, get want2() { return H[C.i + 1]?.k2 ?? ''; }, get gap() { return C.y - C.void; }, blind(s) { if (dark) C.dark = s; } };
  const on = (h, c) => !!h && !!c && (h.k === c || h.k2 === c), end = () => Math.round(C.high / WELL.gap);
  const drop = (n, why) => { const to = Math.max(1, C.i - n), d = C.i - to; C.fall = { from: C.y, to, t: 0, T: .24 + .09 * Math.min(d, 6) + .035 * Math.max(0, d - 6) }; C.go = null; C.next = ''; C.flow = 0; C.slips++; tell(why); };
  const reach = () => { C.next = ''; const quick = C.since < .3; if (quick) { C.flow = Math.min(6, C.flow + 1); if (C.flow === 3) tell('flow'); } else C.flow = Math.max(0, C.flow - 2); C.go = { t: 0, T: lerp(WELL.reach, WELL.quick, C.flow / 6), from: C.y }; tell('reach'); };
  const wrong = () => { C.stun = .38; C.flow = 0; C.wild += 1; if (C.wild > 2.2) { C.wild = 0; drop(M.torn, 'torn'); C.stun = .5; } else { C.slips++; tell('slip'); } };      // one wrong key costs a moment, three in a row cost the grip
  C.step = (dt, k) => {
    if (C.won || C.caught) return; C.t += dt; C.since += dt; C.stun = Math.max(0, C.stun - dt); C.wild = Math.max(0, C.wild - dt * .3); C.dark = Math.max(0, C.dark - dt); C.late = Math.max(0, C.late - dt);
    const g = C.gust, to1 = H[C.i + 1], side = k.hit.length > 2 ? '?' : k.hit.find(c => on(to1, c)) || k.hit[0] || '', both = h => k.held[h.k] && k.held[h.k2] || k.hit.includes(h.k) && k.hit.includes(h.k2) || k.held[h.k] && k.hit.includes(h.k2) || k.held[h.k2] && k.hit.includes(h.k);
    if (g) { g.t += dt; C.brace = !!(k.held[H[C.i].k] && k.held[H[C.i - 1]?.k]) && !C.go && !C.fall; if (g.t >= WELL.warn && !g.on) { g.on = true; tell('blow'); } if (g.on) { g.loose = C.brace ? 0 : g.loose + dt; if (C.brace && !g.held) { g.held = true; tell('brace'); } if (g.loose > WELL.grace && !g.torn && !C.fall) { g.torn = true; drop(M.torn, 'torn'); C.stun = .5; } } if (g.t > WELL.warn + WELL.blow) { C.gust = null; C.brace = false; C.since = 9; } }
    else if (C.gusted < H.gusts.length && C.y >= H.gusts[C.gusted] && C.y < C.high - 3 && !C.fall) { C.gusted++; C.gust = { t: 0, on: false, loose: 0, held: false, torn: false }; tell('warn'); }
    if (side && !g && (C.go ? !on(to1, side) && !on(H[C.i + 2], side) : C.stun)) C.wild += .45;                          // hammering on everything does not help
    if (C.fall) { const f = C.fall; f.t += dt; C.y = lerp(f.from, H[f.to].y, smooth(0, 1, f.t / f.T)); if (f.t >= f.T) { C.i = f.to; for (let j = f.to - 1; j < H.length; j++) if (H[j].gone) { H[j].gone = false; H[j].bad = false; } C.y = H[C.i].y; C.fall = null; C.stun = Math.max(C.stun, .32); C.since = 9; tell('grip'); } }
    else if (C.go) { const o = C.go, to = to1; o.t += dt; const after = H[C.i + 2]; if (side && o.t > o.T * .25 && k.hit.length < 3 && after && !after.k2 && k.hit.includes(after.k)) C.next = after.k; const p = o.t / o.T; C.y = lerp(o.from, to.y, smooth(.45, 1, p));
      if (p >= 1) { C.i++; C.y = to.y; C.go = null; C.since = 0; if (C.wild > 2.2) { wrong(); return; } to.t = 0; tell('grip'); if (to.bad) tell('crack');
        if (!C.fled && C.y > C.high - 5) { C.fled = true; C.high += WELL.flee; tell('flee'); } if (C.i >= end()) { C.won = true; tell('won'); return; }
        const n = H[C.i + 1]; if (n.alt) { [n.k, n.old, n.alt] = [n.alt, n.k, '']; C.late = .3; C.next = ''; tell('swap'); }      // the old letter still counts for nothing for a moment, not as a mistake
        if (!C.gust?.on && !C.stun && (n.k2 ? both(n) : C.next === n.k)) reach(); C.next = ''; } }
    else if (side && !C.stun && !(g && g.on)) { if (!on(to1, side)) { if (!(C.late && side === to1.old)) wrong(); } else if (!to1.k2 || both(to1)) reach(); }
    const h = H[C.i]; if (h.bad && !h.gone && !C.fall) { h.t += dt; if (h.t > WELL.crumble) { h.gone = true; if (!C.go || C.go.t < C.go.T * .4) drop(M.broke, 'break'); else tell('crumb'); } }
    C.void = Math.max(C.void + fast * dt * (g ? .35 : 1), C.y - M.lead); const near = C.gap < 3.2; if (near && !C.near) tell('near'); C.near = near; if (C.gap < .55) { C.caught = true; tell('caught'); }
  };
  return C;
}
