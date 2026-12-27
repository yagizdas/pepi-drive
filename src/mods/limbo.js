// The well between dying and waking up. Rules: ../well.js, picture: ../art/limbo.js.
//   G.limbo = { start(p), stop(), active, tries, best, climb, white }. Only the dead player at this keyboard is ever in there; the world outside goes on without noticing.
//   W, A, S, D: the letter on the next hold. Now and then the machine blows its horn, far away, and everything out there looks. Reaching the light emits limboWon(p), being caught emits limboFell(p, metres); death.js decides what that means.
//   A trip has WELL.climbs of them, each harder than the one before; every death and every fall takes the next. Then the well stays shut (`open` is false) and only a friend, a serum or a stretcher helps.
//   A friend with a serum (the body's state.waking) lets a rope down.
import { G, system, emit, on } from '../core.js';
import { input } from '../input.js';
import { clamp, smooth } from '../lib.js';
import { makeClimb, WELL } from '../well.js';
import { makeWell } from '../art/limbo.js';

let guest = { best: 0, tries: 0, climb: 0 };                          // for whoever joined: G.save is the host's there, and is written over again and again
for (const n of ['newtrip', 'gameover']) on(n, () => { guest = { best: 0, tries: 0, climb: 0 }; });
const { min, max } = Math, TICK = 1 / 60, say = (n, vol = 1, pitch = 1) => G.sfx.play(n, null, vol, pitch), big = (n, gain, o) => G.sfx.grand?.(n, gain, o), mine = () => { if (!G.host) return guest; G.save ||= {}; const b = G.save.beyond ||= {}, l = b.limbo ||= { best: 0, tries: 0 }; l.climb ||= 0; return l; };
let A = null, C = null, who = null, mode = '', t = 0, tries = 0, hum = null, hush = 0, sent = false, toll = 0, call = null, gone = 0, knock = 0; const key = { hit: [], held: {} }, KEYS = { W: ['KeyW', 'ArrowUp'], A: ['KeyA', 'ArrowLeft'], S: ['KeyS', 'ArrowDown'], D: ['KeyD', 'ArrowRight'] };
const TOLL = { first: [6, 10], gap: [21, 32], last: 9, dark: [1.1, 3.2] };                  // seconds between two blasts of the machine's horn, and how long one shakes the well; dark: so long after it the letters are gone, for so long
const veil = Object.assign(document.createElement('div'), { id: 'birth' }); veil.style.cssText = 'position:fixed;inset:0;pointer-events:none;opacity:0;z-index:3'; document.body.append(veil); const V = { k: 0, to: 0, sp: 1, white: true, shown: -1 }, fade = (to, sec, white = V.white) => { if (white !== V.white) { V.white = white; V.k = 0; V.shown = -1; } V.to = to; V.sp = 1 / max(.01, sec); };
const dot = o => { const d = G.hud.root?.querySelector?.('#dot'); if (d) d.style.opacity = o ? '' : 0; };
const HEAR = { reach: () => say('cloth', .25, 1.1 + C.flow * .04), grip: () => { say('stone', .42, .85 + Math.random() * .25 + C.flow * .03); A.jolt(.12); }, flow: () => say('breath_in', .5, 1.1), slip: () => { say('glove_slip', .7); say('scrape', .35, 1.3); A.jolt(.55); }, crack: () => { say('stone_break', .3, 1.7); A.crumble(C.H[C.i], 4); }, crumb: () => { say('stone_break', .5, 1.2); A.crumble(C.H[C.i], 14); },
  break: () => { say('stone_break', .9); say('gasp', .7); A.crumble(C.H[C.i], 20); A.jolt(1); }, warn: () => { big('thunder_far', .8, { pitch: 1.35 }); say('breath_in', .6); }, blow: () => { big('nuke_dust', .3, { pitch: 1.5, tone: 2600 }); A.jolt(.5); }, brace: () => say('strap', .5, .8), torn: () => { say('glove_slip', .9, .8); say('gasp', .9); A.jolt(1.3); }, near: () => { say('heart_kick', .9, .8); big('colossus_screech', .22, { pitch: .7, tone: 1800 }); }, caught() {}, won() {}, swap: () => say('switch', .3, 1.7), flee: () => { big('nuke_inhale', .6, { pitch: 1.1, tone: 3000 }); say('gasp', .8); A.jolt(.9); } };
const friends = () => [...G.players.values()].filter(o => o !== who && !o.dead);
function begin() { tries++; mine().tries++; C = makeClimb({ seed: (G.seed || 1) % 9973 + tries * 31, level: max(0, mine().climb - 1), alone: !friends().length, tell: w => HEAR[w]?.() }); A.fresh(C); mode = 'climb'; t = 0; sent = false; hush = 0; gone = 0; key.hit.length = 0; toll = TOLL.first[0] + Math.random() * (TOLL.first[1] - TOLL.first[0]); }
function sound() { toll = TOLL.gap[0] + Math.random() * (TOLL.gap[1] - TOLL.gap[0]); call?.stop(2); call = big('colossus_horn', .85, { pitch: .74, tone: 1500, wide: .031 }); A.toll(); gone = TOLL.dark[0]; }
const who_ = () => who || G.me || {}, body = () => G.death?.body?.(who);
G.limbo = { get active() { return !!who; }, get tries() { return tries; }, get best() { return mine().best; }, get climb() { return C; }, get mine() { return mine(); }, get open() { const l = mine(); return l.last === who_().fell ? !!l.may : l.climb < WELL.climbs; }, blow: () => who && sound(), get mode() { return who ? mode : ''; }, get white() { return V.white ? V.k : 0; },
  start(p) { if (who || !p || p !== G.me) return false; const l = mine(); if (l.last !== p.fell) { l.last = p.fell; l.may = l.climb < WELL.climbs; if (l.may) l.climb++; } if (!l.may) { emit('limboFell', p, 0); return false; } A ||= makeWell(); who = p; G.sfx.cook?.('colossus_horn'); begin(); input.capture('limbo'); dot(0); G.view = { scene: A.scene, camera: A.camera }; fade(1, .01, false); V.k = 1; fade(0, 1.6, false); G.sfx.duck?.(.12, .5); hum = big('limbo_well', 1, { loop: true }); A.update(C, .016, state()); return true; },
  stop() { if (!who) return; who = null; document.body.classList.remove('callers'); mode = ''; input.release('limbo'); dot(1); if (G.view?.scene === A.scene) G.view = null; hum?.stop(1.5); hum = null; call?.stop(2.4); call = null; G.sfx.duck?.(1, .6); } };
const state = () => ({ rope: mode === 'rope' ? t : -1, white: C.won ? clamp(t / 1.7) : mode === 'rope' ? smooth(1.2, 2.4, t) * .4 : 0, fall: mode === 'caught' ? t : -1, key });
on('death', p => { if (p === G.me) p.fell = G.time; }); on('revive', p => { if (p !== who) return; const born = mode === 'white' || mode === 'rope'; G.limbo.stop(); if (born) { V.k = 1; fade(0, 3.2, true); } else if (!V.white) fade(0, .6, false); }); on('gameover', () => { G.limbo.stop(); if (V.k > 0 || V.to > 0) fade(0, 1.6, V.white); });       // death.js may have stopped it already
const best = () => { mine().best = max(mine().best, +min(C.y, C.high).toFixed(1)); };
// somebody up there stands next to your body: muffled knocking, and the eye beside the Tab key blinks
function near(dt) { const b = body(), d = b && mode === 'climb' ? min(99, ...friends().map(o => o.pos.distanceTo(b.p))) : 99, on1 = d < 6; document.body.classList.toggle('callers', on1); if (!on1) { knock = .3; return; } if ((knock -= dt) < 0) { knock = 2.6; for (const [ms, v] of [[0, .5], [190, .35], [420, .5]]) setTimeout(() => who && say('stone', v * (1.2 - d / 8), .42), ms); } }
system({ name: 'limbo-keys', order: 9.4, frame() {                      // before player.js empties the input
  if (!who) return; for (const k in KEYS) { const [a, b] = KEYS[k]; if (mode === 'climb' && (input.pressed(a) || input.pressed(b)) && !key.hit.includes(k)) key.hit.push(k); key.held[k] = input.held(a) || input.held(b); } A.look(input.dx, input.dy);
} });
system({ name: 'limbo', order: 12,
  fixed() {
    if (!who) return; t += TICK; if (body()?.state.waking && (mode === 'climb' || mode === 'caught')) { best(); mode = 'rope'; t = 0; C.void = min(C.void, C.y - 2.4); say('rope_down', .8); say('swing', .7, .7); fade(0, .3, false); return; }
    if (mode === 'climb') {
      C.step(TICK, key); key.hit.length = 0; if ((toll -= TICK) < 0) sound(); if (gone > 0 && (gone -= TICK) <= 0) C.blind(TOLL.dark[1]); if (C.won) { best(); mode = 'won'; t = 0; big('limbo_birth', .95); fade(1, 1.6, true); } else if (C.caught) { best(); mode = 'caught'; t = 0; sent = false; big('nuke_inhale', .55, { pitch: 1.4, tone: 4000 }); say('gasp', 1); fade(1, 1.3, false); }
    } else if (mode === 'won') { if (t > 1.75) { mode = 'white'; t = 0; emit('limboWon', who); } }
    else if (mode === 'rope') { if (Math.abs(t - .85) < TICK * .6) { say('strap', .8, .7); say('gasp', .5); A.jolt(.4); } if (Math.abs(t - 1.35) < TICK * .6) { big('limbo_birth', .85); fade(1, 1.15, true); } if (t > 9) { const p = who; G.limbo.stop(); fade(0, 1, true); emit('limboLost', p); } }
    else if (mode === 'white') { if (t > 9) { G.limbo.stop(); fade(0, 1, true); } }
    else if (mode === 'caught' && t > 1.5) { const p = who; if (!sent) { sent = true; emit('limboFell', p, C.y); } if (who && friends().length) { const l = mine(); if (l.climb < WELL.climbs) { l.climb++; begin(); fade(0, 1.4, false); } else { l.may = false; G.limbo.stop(); fade(0, 1.4, false); } } }      // somebody up there is still alive: the next climb, if there is one left
  },
  frame(dt) {
    if (V.k !== V.to) { V.k = V.to > V.k ? min(V.to, V.k + dt * V.sp) : max(V.to, V.k - dt * V.sp); } if (V.k !== V.shown) { V.shown = V.k; const k = smooth(0, 1, V.k); veil.style.opacity = V.k > 0 ? 1 : 0; veil.style.background = V.white ? `radial-gradient(circle at 50% 44%,rgba(255,253,247,${k}),rgba(255,247,230,${min(1, k * 1.25)}))` : `rgba(4,3,5,${k})`; }
    if (!who) return; near(dt); if (mode === 'climb' && (hush -= dt) < 0) { const near = clamp(1 - C.gap / 9); hush = near > .1 ? 1.15 - near * .6 : 1.4; if (near > .1) say('heartbeat', .3 + near * .6, .9 + near * .3); else say(C.flow > 2 ? 'breath_out' : 'breath_in', .18); } A.update(C, min(dt, .05), state()); G.hud.hint([], 0, false);
  } });
