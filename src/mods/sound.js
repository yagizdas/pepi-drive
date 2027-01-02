// Every noise in PEPI: Drive. Things you can touch are field recordings (tapes.json, all CC0, see docs/CREDITS.md); machines that
// talk and dreams are synthesised, and so is anything without a tape. Each sound is cooked once into a small buffer and
// played back through a pool of channels that know distance, direction and whether you sit behind a closed car door.
import * as T from 'three';
import { G, system, on, emit, get, ray, is, LAYER, STEP } from '../core.js';
import { clamp, lerp, smooth, damp, rng, hash, vnoise, pick, TAU } from '../lib.js';
import TAPES from '../tapes.json';
import { RAW, dice } from '../bigsound.js'; import BIGCODE from 'packed:bigsound.js';

const RATE = 32000, { sin, cos, exp, abs, min, max, round, floor, PI } = Math;

/* ================================ the studio ================================
   While a sound is being cooked these say where the notes go. */
let C, BUS, T0 = 0, R = Math.random; const RR = (a, b) => a + R() * (b - a), RR2 = (r, a, b) => a + r() * (b - a);
const white = (() => { const a = new Float32Array(RATE * 2), r = rng(77); for (let i = 0; i < a.length; i++) a[i] = r() * 2 - 1; return a; })(), whites = new WeakMap();
const noiseOf = c => { let b = whites.get(c); if (!b) { b = c.createBuffer(1, white.length, RATE); b.copyToChannel(white, 0); whites.set(c, b); } return b; };
// o: at (delay), a (attack), s (release: holds the level until then), type, vib [rate, depth], q
function env(d, v, o) { const g = C.createGain(), t = T0 + (o.at || 0), p = g.gain, a = min(o.a ?? .003, d * .6); p.setValueAtTime(0, t); p.linearRampToValueAtTime(v, t + a); if (o.s) { p.setValueAtTime(v, max(t + a, t + d - o.s)); p.linearRampToValueAtTime(0, t + d); } else p.exponentialRampToValueAtTime(max(1e-5, v * .0012), t + d); g.connect(BUS); return g; }
const go = (n, d, o) => { const t = T0 + (o.at || 0); n.start(t); n.stop(t + d + .01); return n; };
const slide = (p, a, b, d, o) => { const t = T0 + (o.at || 0); p.setValueAtTime(a, t); if (b !== a) p.exponentialRampToValueAtTime(max(8, b), t + d); };
const wobble = (p, d, o) => { if (!o.vib) return; const l = C.createOscillator(), g = C.createGain(); l.frequency.value = o.vib[0]; g.gain.value = o.vib[1]; l.connect(g).connect(p); go(l, d, o); };
const tone = (f, f1, d, v, o = {}) => { const n = C.createOscillator(); n.type = o.type || 'sine'; slide(n.frequency, f, f1, d, o); wobble(n.frequency, d, o); n.connect(env(d, v, o)); go(n, d, o); };
const hiss = (f, f1, d, v, o = {}) => { const n = C.createBufferSource(), b = C.createBiquadFilter(); n.buffer = noiseOf(C); n.loop = true; b.type = o.type || 'bandpass'; b.Q.value = o.q ?? 1; slide(b.frequency, f, f1, d, o); wobble(b.frequency, d, o); n.connect(b).connect(env(d, v, o)); const t = T0 + (o.at || 0); n.start(t, R() * 1.8); n.stop(t + d + .01); };
const BODY = { bar: [1, 2.76, 5.4, 8.93], plate: [1, 1.58, 2.24, 2.92, 3.6, 4.3], tin: [1, 1.47, 2.09, 2.56, 3.39, 4.1, 5.2], glass: [1, 2.32, 4.25, 6.63], wood: [1, 2.57, 4.6], bell: [.5, 1, 1.19, 1.71, 2, 2.74, 3.76] };
const ring = (f, kind, d, v, o = {}) => BODY[kind].forEach((m, i) => { const k = f * m * RR(.985, 1.015); if (k < 14000) tone(k, k, d / (1 + i * (o.damp ?? .5)), v / (1 + i * (o.dull ?? .6)), { a: .001, ...o }); });
const scatter = (n, span, f, o = {}) => { for (let i = 0; i < n; i++) f((o.at || 0) + (o.early ? R() ** 2 : R()) * span, i); };
const into = (make, f) => { const was = BUS, n = make(); n.connect(was); BUS = n; f(); BUS = was; };
const pass = (type, freq, q, f) => into(() => { const b = C.createBiquadFilter(); b.type = type; b.frequency.value = freq; b.Q.value = q; return b; }, f);
const drive = (k, f) => into(() => { const w = C.createWaveShaper(), a = new Float32Array(513); for (let i = 0; i < 513; i++) a[i] = Math.tanh((i / 256 - 1) * k) / Math.tanh(k); w.curve = a; return w; }, f);
const shake = (rate, depth, f, type = 'sine') => { const g = C.createGain(), l = C.createOscillator(), d = C.createGain(); g.gain.value = 1 - depth / 2; d.gain.value = depth / 2; l.type = type; l.frequency.value = rate; l.connect(d).connect(g.gain); l.start(T0); l.stop(T0 + 12); into(() => g, f); };
// A throat: buzz and breath squeezed through three resonances. F = [[Hz, q, level], ...]
const AH = [[700, 7, 1], [1150, 9, .6], [2500, 9, .22]], OH = [[420, 7, 1], [760, 9, .55], [2300, 9, .12]], UH = [[320, 6, 1], [880, 9, .3], [2200, 9, .1]], NG = [[250, 6, 1], [1000, 10, .15], [2100, 10, .05]];
const mouth = (f, f1, d, v, F = AH, o = {}) => F.forEach(([c, q, k]) => pass('bandpass', c * (o.size ?? 1), q, () => { tone(f, f1, d, v * k * 3, { type: 'sawtooth', a: .04, ...o }); if (o.air) hiss(c, c, d, v * k * o.air * 3, { a: .05, ...o, q: .5, vib: null }); }));

/* ================================ single sounds ================================
   name: seconds, loudness, metres at which it is still full, how, versions */
const SHOT = {}, shot = (name, len, loud, reach, make, n = 2) => { SHOT[name] = { len, loud, reach, make, n }; };
// what things are made of
shot('thud', .3, .24, 2.5, () => { tone(RR(110, 135), 42, .22, .9); hiss(320, 160, .14, .7, { q: .6 }); });
shot('knock', .16, .15, 2, () => { ring(RR(300, 380), 'wood', .1, .6); hiss(900, 500, .05, .4); });
shot('wood', .28, .19, 2.5, () => { ring(RR(210, 260), 'wood', .2, .7); hiss(1200, 500, .06, .5); tone(120, 70, .1, .4); }, 3);
shot('crate_break', .8, .27, 4, () => { scatter(9, .4, a => ring(RR(180, 620), 'wood', .14, RR(.3, .7), { at: a }), { early: 1 }); hiss(1600, 500, .3, .6, { q: .5 }); tone(130, 60, .15, .6); });
shot('metal', .6, .19, 3, () => { ring(RR(420, 560), 'plate', .5, .4); hiss(2600, 1500, .04, .6); }, 3);
shot('clank', .5, .2, 3, () => { ring(RR(700, 900), 'bar', .35, .4); ring(RR(280, 330), 'plate', .3, .4); hiss(3000, 2000, .03, .7); }, 3);
shot('clang', 1.6, .24, 5, () => { ring(RR(210, 260), 'plate', 1.5, .5, { damp: .3 }); ring(RR(640, 700), 'bar', .8, .25); hiss(1800, 900, .05, .8); });
shot('tin', .4, .16, 2.5, () => { ring(RR(560, 760), 'tin', .22, .35, { dull: .2 }); hiss(3800, 2500, .03, .6); }, 3);
shot('tink', .3, .1, 1.5, () => { ring(RR(2300, 3100), 'bar', .25, .5); hiss(6000, 5000, .012, .5); }, 3);
shot('chain', .6, .12, 2, () => scatter(12, .45, a => ring(RR(1900, 4200), 'bar', .07, RR(.2, .5), { at: a })));
shot('plastic', .16, .14, 1.8, () => { ring(RR(480, 640), 'wood', .07, .6); hiss(1700, 1100, .04, .6); }, 3);
shot('rubber', .3, .18, 2, () => { tone(RR(130, 165), 74, .2, .9, { type: 'triangle' }); hiss(480, 260, .08, .5); });
shot('bounce', .5, .18, 2.5, () => { tone(190, 88, .32, .8, { vib: [27, 26] }); hiss(620, 300, .06, .5); });
shot('glass', .5, .13, 2, () => { ring(RR(1700, 2300), 'glass', .4, .5); hiss(7000, 6000, .015, .5); }, 3);
shot('glass_break', 1.3, .27, 6, () => { hiss(5200, 3200, .16, .8, { q: .5 }); scatter(24, .75, a => ring(RR(1800, 5200), 'glass', RR(.05, .3), RR(.12, .4) * (1 - a * .8), { at: a }), { early: 1 }); tone(230, 90, .07, .4); });
shot('soft', .2, .1, 1.5, () => { hiss(420, 220, .15, .8, { q: .6, a: .012 }); tone(95, 55, .1, .4); });
shot('cloth', .3, .07, 1.2, () => { hiss(1900, 1100, .24, .5, { q: .7, a: .05 }); hiss(3400, 2600, .1, .25, { at: .1, a: .03 }); });
shot('paper', .4, .08, 1.2, () => scatter(16, .3, a => hiss(RR(2600, 6000), 3000, .03, RR(.2, .8), { at: a, q: 1.5 })));
shot('stone', .22, .17, 2.5, () => { ring(RR(760, 980), 'wood', .07, .7); hiss(2100, 900, .05, .6); tone(170, 90, .06, .4); }, 3);
shot('squish', .4, .15, 1.6, () => { hiss(420, 1500, .2, .7, { q: 3, a: .05 }); hiss(1300, 380, .16, .6, { q: 4, at: .14, a: .03 }); tone(150, 85, .12, .3); });
shot('splat', .4, .19, 2, () => { hiss(1500, 340, .14, 1, { q: .8 }); tone(180, 62, .12, .7); scatter(5, .22, a => tone(RR(300, 620), RR(700, 1100), .04, .16, { at: a + .06 })); });
// the car as an object
shot('crash_small', .6, .27, 6, () => { tone(120, 48, .2, .8); ring(RR(240, 300), 'tin', .35, .4); hiss(1300, 500, .14, .7, { q: .5 }); }, 3);
shot('crash', 1.2, .38, 10, () => drive(2, () => { tone(95, 34, .35, .9); ring(RR(150, 190), 'plate', .7, .4); ring(RR(420, 520), 'tin', .4, .3, { at: .02 }); hiss(900, 260, .4, .8, { q: .4 }); scatter(9, .6, a => ring(RR(900, 2600), 'bar', .1, .18, { at: a + .08 })); }), 3);
shot('crash_big', 2.4, .5, 16, () => drive(3, () => { tone(72, 24, .8, 1); tone(140, 40, .3, .7); ring(RR(92, 120), 'plate', 1.5, .4, { damp: .3 }); hiss(700, 150, 1, .9, { q: .3 }); [.09, .24, .42].forEach(a => { ring(RR(260, 520), 'tin', .4, .32, { at: a }); hiss(1500, 500, .16, .5, { at: a, q: .5 }); }); scatter(22, 1.6, a => ring(RR(1500, 4200), 'glass', .12, .1, { at: a + .1 }), { early: 1 }); }));
shot('scrape', .7, .22, 5, () => drive(3, () => { shake(46, .7, () => { hiss(1900, 2500, .6, .5, { q: 6, a: .04 }); hiss(3100, 2600, .6, .3, { q: 9, a: .04 }); tone(310, 260, .6, .2, { type: 'sawtooth', a: .05 }); }, 'sawtooth'); }));
shot('suspension', .28, .16, 3, () => { tone(RR(80, 100), 46, .16, 1); hiss(420, 240, .07, .5); ring(RR(500, 640), 'bar', .07, .14, { at: .012 }); }, 3);
shot('bottom_out', .5, .28, 5, () => drive(2, () => { tone(74, 34, .25, 1); ring(210, 'plate', .3, .4); hiss(800, 300, .12, .6); }));
shot('door_open', .5, .16, 2.5, () => { ring(1500, 'bar', .05, .5); hiss(2600, 2000, .03, .5); ring(900, 'bar', .06, .4, { at: .06 }); shake(31, .8, () => tone(260, 340, .3, .14, { type: 'sawtooth', at: .14, a: .06 }), 'square'); });
shot('door_close', .5, .26, 4, () => { tone(98, 48, .2, 1); hiss(520, 240, .1, .8, { q: .5 }); ring(310, 'plate', .16, .24); ring(1700, 'bar', .05, .2, { at: .025 }); });
shot('hood', .8, .22, 3.5, () => { ring(190, 'tin', .5, .4, { dull: .35 }); tone(110, 60, .16, .6); hiss(1400, 600, .06, .5); ring(1400, 'bar', .06, .25, { at: .07 }); });
shot('latch', .2, .13, 1.6, () => { ring(1850, 'bar', .05, .6); ring(1200, 'bar', .06, .6, { at: .055 }); hiss(4200, 3000, .015, .5); });
shot('lever', .35, .14, 1.8, () => { [0, .05, .095, .135].forEach((a, i) => { ring(1000 + i * 130, 'bar', .03, .5, { at: a }); hiss(3300, 2600, .012, .4, { at: a }); }); });
shot('gear', .3, .15, 2, () => { ring(520, 'bar', .08, .5); tone(120, 70, .08, .6); hiss(1700, 900, .05, .5); ring(840, 'bar', .06, .35, { at: .09 }); });
shot('gear_grind', .7, .23, 4, () => drive(4, () => shake(74, .9, () => { tone(210, 260, .55, .5, { type: 'sawtooth', a: .02 }); hiss(1600, 2100, .55, .7, { q: 3 }); }, 'sawtooth')));
shot('click', .06, .1, 1.2, () => { hiss(3400, 2600, .02, .8, { q: 2 }); tone(1500, 900, .015, .5); }, 3);
shot('engine_catch', .9, .2, 6, () => { hiss(300, 160, .8, .7, { q: .7, a: .03 }); tone(70, 46, .8, .6, { type: 'sawtooth', a: .03 }); });
shot('starter', .9, .2, 5, () => { for (let i = 0; i < 8; i++) { const a = i * .105; hiss(620, 460, .09, .7, { at: a, q: 2, a: .02 }); tone(210, 168, .095, .5, { at: a, type: 'sawtooth', a: .02 }); tone(66, 48, .08, .6, { at: a }); } hiss(2400, 2400, .84, .1, { q: 4, s: .05 }); });
shot('starter_weak', 1.5, .16, 4, () => { [0, .3, .68, 1.12].forEach((a, i) => { tone(150 - i * 24, 92 - i * 16, .26 + i * .03, .6, { at: a, type: 'sawtooth', a: .05 }); hiss(430 - i * 60, 260, .24, .6, { at: a, q: 2, a: .05 }); }); });
shot('starter_click', .3, .13, 3, () => { [0, .09, .17].forEach(a => { ring(1250, 'bar', .03, .6, { at: a }); tone(160, 90, .03, .5, { at: a }); }); });
shot('stall', 1, .22, 6, () => { [0, .1, .23, .4, .62].forEach((a, i) => { tone(86 - i * 8, 40, .13, .9 - i * .12, { at: a }); hiss(500 - i * 60, 200, .1, .5, { at: a }); }); ring(700, 'bar', .1, .2, { at: .7 }); });
shot('backfire', .7, .42, 18, () => drive(4, () => { tone(150, 38, .22, 1); hiss(1100, 260, .2, 1, { q: .4 }); hiss(300, 120, .5, .3, { at: .06 }); }), 3);
shot('puncture', 1.6, .38, 14, () => { drive(4, () => { tone(190, 44, .16, 1); hiss(1800, 500, .1, 1, { q: .4 }); }); hiss(4200, 1500, 1.4, .3, { at: .05, q: .8 }); shake(22, .8, () => hiss(700, 300, 1.1, .25, { at: .1, q: 1.4 })); });
// the emergency button: a beep that means it, a signal rocket, a plane passing over, and the blast itself: a crack, then a long low roll
shot('alarm', .3, .4, 60, () => { tone(1650, 1650, .2, .7, { type: 'square', s: .06 }); tone(3300, 3300, .2, .2, { s: .06 }); }, 1);
shot('flare', 3.4, .5, 60, () => { hiss(900, 3800, .25, 1, { q: .6 }); hiss(3200, 1300, 2.2, .7, { q: .7, a: .1 }); tone(700, 1700, 2, .12, { a: .2 }); hiss(1500, 300, .5, 1, { at: 2.3, q: .4 }); tone(170, 60, .4, .8, { at: 2.3 }); }, 1);
shot('flyover', 10, .4, 60, () => { for (const f of [92, 95, 184]) tone(f * 1.12, f * .86, 9.5, f > 150 ? .25 : .7, { a: 4, type: 'sawtooth' }); hiss(340, 190, 9.5, .6, { q: .5, a: 4 }); }, 1);
const vast = (name, len, loud, reach, big, n = 1) => { SHOT[name] = { len, loud, reach, big, n }; };      // worked out sample by sample in bigsound.js
vast('nuke', 19, .62, 700, 'boom'); vast('nuke_inhale', 1.9, .34, 400, 'inhale'); vast('nuke_deaf', 7, .035, 400, 'deaf'); vast('nuke_dust', 8, .34, 400, 'dustwall');
vast('colossus_horn', 13, .5, 400, 'horn'); vast('colossus_creak', 8, .4, 80, 'wrench', 6); SHOT.colossus_creak.feed = ['machine_groan', 'metal_tear', 'metal_groan']; vast('colossus_settle', 6, .36, 80, 'settle', 4); SHOT.colossus_settle.feed = ['far_metal', 'machine_ram']; vast('machine_stretch', 8, .34, 90, 'stretch', 2);      // feed: recordings they are made of
 vast('colossus_groan', 6, .3, 60, 'groan', 4); vast('colossus_screech', 4.4, .2, 50, 'screech', 3); vast('colossus_sparks', 1.7, .2, 16, 'sparks', 3); vast('limbo_birth', 6.2, .3, 1, 'birth');
shot('explosion', 3, .55, 40, () => drive(3, () => { tone(80, 20, 1.2, 1); hiss(500, 60, 2.2, 1, { q: .3, type: 'lowpass' }); hiss(2400, 400, .3, .8, { q: .3 }); scatter(16, 1.6, a => hiss(RR(500, 1700), 300, .09, RR(.1, .4), { at: a + .2 })); }));
shot('fuse', .4, .17, 2, () => { hiss(6200, 3000, .05, .9); tone(120, 60, .1, .5, { type: 'square' }); ring(3200, 'bar', .1, .15, { at: .02 }); });
shot('horn', .9, .3, 25, () => pass('lowpass', 2600, .7, () => drive(3, () => { tone(392, 389, .7, .4, { type: 'sawtooth', a: .015, s: .08 }); tone(311, 309, .7, .4, { type: 'sawtooth', a: .015, s: .08 }); })), 1);
shot('horn_small', .6, .24, 18, () => { shake(38, .5, () => { tone(610, 520, .4, .4, { type: 'square', a: .01, s: .06 }); }); tone(520, 620, .12, .3, { type: 'square', at: .42, s: .05 }); }, 1);
shot('horn_big', 1.6, .42, 45, () => pass('lowpass', 1500, .8, () => drive(4, () => { [110, 138.6, 164.8, 220].forEach(f => tone(f * .97, f, 1.4, .3, { type: 'sawtooth', a: .06, s: .16 })); hiss(900, 900, 1.4, .08, { a: .05, s: .1 }); })), 1);
shot('horn_goose', .7, .27, 18, () => { mouth(330, 262, .28, .5, AH, { size: 1.5 }); mouth(300, 235, .3, .5, AH, { size: 1.5, at: .31 }); });
shot('blinker', .08, .08, 1, () => { ring(900, 'wood', .04, .8); hiss(2800, 2200, .012, .5); });
shot('wiper', .55, .1, 1.5, () => { hiss(900, 1500, .22, .5, { q: 2, a: .05 }); hiss(1300, 700, .24, .5, { q: 2, a: .05, at: .27 }); tone(720, 560, .06, .12, { at: .22, vib: [60, 90] }); });
shot('belt_squeal', .9, .2, 6, () => { shake(19, .4, () => { tone(1750, 1980, .8, .4, { type: 'sawtooth', vib: [33, 60], a: .03 }); tone(2640, 2900, .8, .2, { vib: [27, 80], a: .03 }); }); });
shot('snap', .3, .2, 4, () => { hiss(3200, 900, .05, 1, { q: .6 }); tone(520, 120, .07, .6, { type: 'triangle' }); hiss(700, 1500, .16, .2, { at: .05 }); });
// work
shot('wrench', .45, .13, 2, () => { for (let i = 0; i < 7; i++) { const a = i * .052; ring(RR(2300, 2600), 'bar', .025, .5, { at: a }); hiss(4600, 3600, .008, .6, { at: a }); } });
shot('bolt', .4, .15, 2, () => { shake(58, .8, () => tone(430, 520, .2, .3, { type: 'sawtooth', a: .02 }), 'sawtooth'); ring(1450, 'bar', .12, .45, { at: .2 }); tone(180, 100, .06, .5, { at: .2 }); });
shot('unbolt', .35, .16, 2.2, () => { ring(620, 'bar', .1, .5); tone(260, 130, .06, .5); shake(64, .8, () => tone(520, 380, .2, .2, { type: 'sawtooth', at: .07, a: .02 }), 'sawtooth'); });
shot('hammer', .5, .26, 6, () => { ring(RR(1050, 1200), 'bar', .4, .5); tone(230, 90, .05, .9); hiss(2700, 1500, .03, .8); }, 3);
shot('screw', .3, .09, 1.4, () => shake(24, .9, () => { hiss(2300, 2700, .26, .5, { q: 5, a: .04 }); tone(880, 990, .26, .12, { type: 'triangle', a: .04 }); }));
shot('ratchet_done', .3, .16, 2, () => { [0, .07].forEach(a => { ring(1900, 'bar', .06, .6, { at: a }); tone(210, 120, .04, .5, { at: a }); }); });
shot('pump', .7, .15, 2.5, () => { hiss(700, 1900, .26, .6, { q: 1.4, a: .1 }); hiss(1500, 600, .3, .35, { q: 1.4, a: .06, at: .32 }); ring(900, 'bar', .04, .3, { at: .29 }); shake(29, .6, () => tone(520, 700, .22, .07, { type: 'sawtooth', a: .05 })); });
shot('squeak', .35, .11, 1.8, () => { tone(RR(900, 1050), RR(1500, 1750), .16, .5, { vib: [48, 60], a: .02 }); tone(1500, 1100, .12, .35, { at: .18, vib: [52, 70], a: .02 }); }, 3);
shot('chips_lay', .3, .16, 2, () => { [0, .05].forEach(a => ring(RR(2100, 2500), 'wood', .05, .6, { at: a })); }, 3);      // these three are recordings (tapes.json)
shot('chips_win', .9, .22, 3, () => scatter(14, .7, a => ring(RR(1900, 2700), 'wood', .05, RR(.3, .6), { at: a })), 3);
shot('ball_drop', .8, .2, 3, () => [0, .16, .28, .37, .44].forEach((a, i) => ring(RR(1300, 1700), 'wood', .06, .6 - i * .09, { at: a })), 3);
shot('defib', 2.1, .3, 5, () => { tone(420, 2300, 1.35, .22, { a: .1 }); tone(1900, 1900, .09, .3, { at: 1.38 }); tone(95, 34, .34, 1, { at: 1.56 }); hiss(1400, 300, .16, .9, { at: 1.56, q: .5 }); }, 1);
shot('spark', .22, .15, 2.5, () => { scatter(7, .12, a => hiss(RR(4500, 8000), 3500, .012, RR(.4, 1), { at: a })); tone(100, 100, .13, .3, { type: 'sawtooth' }); }, 3);
shot('zap', .5, .26, 5, () => drive(5, () => { shake(100, .9, () => { tone(100, 92, .4, .5, { type: 'sawtooth' }); hiss(3600, 2200, .4, .6, { q: .8 }); }, 'square'); }));
shot('arc', 1.1, .5, 26, () => drive(4, () => { shake(100, .95, () => { tone(100, 96, .8, .7, { type: 'sawtooth' }); tone(200, 190, .7, .3, { type: 'square' }); hiss(3400, 1800, .8, .7, { q: .7 }); }, 'square'); scatter(16, .8, a => hiss(RR(3500, 8000), 3000, .02, RR(.5, 1), { at: a })); tone(70, 30, .3, .9); }), 4);      // current that has found the ground
shot('place', .22, .13, 1.8, () => { tone(170, 92, .08, .7); hiss(900, 500, .05, .5); ring(720, 'wood', .05, .3, { at: .02 }); }, 3);
shot('rope_down', 1.1, .24, 3, () => { hiss(500, 1900, .75, .9, { q: 1.1, a: .3, s: .2 }); shake(17, .7, () => hiss(900, 2300, .7, .35, { q: 3, a: .1 })); tone(120, 70, .16, .8, { at: .78 }); hiss(1300, 400, .14, .7, { at: .78 }); }, 2);
shot('strap', .5, .13, 2, () => { for (let i = 0; i < 6; i++) { ring(900 + i * 60, 'bar', .03, .5, { at: i * .06 }); hiss(2100, 1600, .03, .3, { at: i * .06 }); } tone(150, 210, .1, .4, { at: .36 }); });
shot('good', .7, .13, 3, () => { ring(1240, 'bar', .06, .4); hiss(1200, 2600, .22, .2, { at: .05, a: .1 }); tone(330, 330, .3, .3, { type: 'triangle', at: .12 }); tone(554, 554, .42, .3, { type: 'triangle', at: .22 }); }, 1);
shot('bad', .5, .14, 3, () => { ring(330, 'tin', .2, .4); tone(210, 128, .34, .4, { type: 'triangle', at: .05, vib: [11, 12] }); }, 1);
// liquids and fire
shot('glug', .5, .13, 1.6, () => [0, .15, .29].forEach(a => { tone(RR(170, 230), RR(380, 470), .1, .7, { at: a, a: .02 }); hiss(620, 900, .08, .16, { at: a }); }), 3);
shot('gulp', .3, .12, 1.4, () => { tone(260, 120, .09, .8, { a: .015 }); tone(150, 330, .09, .5, { at: .09, a: .02 }); hiss(700, 400, .05, .25); });
shot('splash', .8, .21, 4, () => { hiss(900, 420, .4, .8, { q: .6, a: .01 }); hiss(3000, 1500, .24, .3, { q: .6 }); scatter(12, .55, a => tone(RR(400, 1100), RR(900, 1900), .04, .12, { at: a + .05 })); });
shot('drip', .16, .1, 1.5, () => { tone(RR(700, 950), RR(1500, 1900), .05, .8, { a: .004 }); tone(420, 300, .03, .2, { at: .04 }); }, 3);
shot('bubble', .3, .1, 1.5, () => scatter(5, .2, a => tone(RR(200, 420), RR(480, 800), .05, .5, { at: a, a: .01 })), 3);
shot('sizzle', 1, .16, 2.5, () => { hiss(5200, 3800, .9, .6, { q: .6, a: .02 }); scatter(26, .7, a => hiss(RR(2500, 7000), 3000, .014, RR(.2, .8), { at: a })); });
shot('ignite', .8, .24, 4, () => { hiss(300, 900, .5, .9, { q: .6, a: .06 }); tone(90, 52, .3, .6); scatter(10, .6, a => hiss(RR(1500, 4000), 1500, .015, .5, { at: a + .1 })); });
// robots talk in chirps; machines answer in motors
const chirp = (n, lo, hi, v = .4) => { let a = 0; for (let i = 0; i < n; i++) { const d = RR(.045, .13), f = RR(lo, hi); tone(f, f * pick(R, [.7, 1, 1, 1.35, 1.6]), d, v, { type: pick(R, ['square', 'triangle', 'triangle']), at: a, s: .015, vib: R() < .3 ? [70, 120] : null }); a += d + RR(.01, .05); } };
// the instant camera: the click, then the little motor that pushes the photo out. A recording; what stands here is only for a browser that cannot read it
shot('instant_photo', 2.2, .16, 3, () => { ring(1500, 'bar', .03, .6); hiss(3000, 1500, .04, .7); hiss(900, 700, 1.6, .5, { at: .3, a: .05 }); }, 1);
shot('beep', .2, .13, 4, () => { tone(1180, 1180, .12, .5, { type: 'triangle', s: .02 }); tone(2360, 2360, .12, .1, { s: .02 }); }, 1);
shot('boop', .24, .13, 4, () => tone(520, 440, .16, .5, { type: 'triangle', s: .03 }), 1);
shot('robot_talk', 1.2, .14, 5, () => pass('bandpass', 1500, .7, () => chirp(9, 420, 1700)), 5);
shot('robot_yes', .4, .15, 5, () => pass('bandpass', 1500, .6, () => { tone(620, 660, .09, .5, { type: 'square', s: .02 }); tone(980, 1080, .16, .5, { type: 'square', s: .03, at: .11 }); }));
shot('robot_no', .5, .15, 5, () => pass('bandpass', 1100, .6, () => { tone(520, 500, .13, .5, { type: 'square', s: .02 }); tone(330, 290, .24, .5, { type: 'square', s: .04, at: .16 }); }));
shot('robot_sad', 1, .13, 5, () => pass('bandpass', 1000, .7, () => tone(760, 210, .85, .5, { type: 'triangle', vib: [6, 26], a: .03 })));
shot('robot_what', .5, .14, 5, () => pass('bandpass', 1500, .7, () => { tone(520, 470, .1, .5, { type: 'triangle', s: .02 }); tone(560, 1320, .24, .5, { type: 'triangle', at: .13, s: .04 }); }));
shot('robot_alarm', .9, .24, 14, () => pass('bandpass', 1500, .6, () => [0, .3, .6].forEach(a => { tone(980, 980, .13, .5, { type: 'square', s: .02, at: a }); tone(720, 720, .13, .5, { type: 'square', s: .02, at: a + .14 }); })), 1);
shot('scan', .8, .12, 3, () => { tone(700, 2300, .32, .3, { type: 'triangle', a: .03, vib: [90, 60] }); tone(2300, 700, .32, .3, { type: 'triangle', at: .33, vib: [90, 60] }); tone(1500, 1500, .08, .4, { at: .69 }); }, 1);
shot('flesh_rip', .8, .30, 6, () => { shake(RR(46, 62), .9, () => { hiss(700, 2100, .30, 1, { q: .8, a: .012 }); hiss(1900, 3600, .24, .5, { q: 1.1, a: .02, at: .03 }); }, 'sawtooth'); scatter(20, .34, a => hiss(RR(900, 2600), RR(400, 900), .028, RR(.4, 1), { at: a, q: 2.5 }), { early: 1 }); hiss(620, 210, .30, .9, { q: 2.6, a: .02, at: .16 }); scatter(9, .4, a => tone(RR(260, 520), RR(90, 170), .05, .3, { at: a + .22 })); tone(120, 46, .2, .7); }, 3);
/* somebody who is not there: breath shaped into almost-words, no voice in it */ shot('whisper', 2.8, .05, 3, () => { let t = .1; const n = 5 + floor(R() * 5); for (let i = 0; i < n; i++) { const l = RR(.09, .24), v = RR(.25, .8) * sin(PI * (i + .7) / (n + .6)), f = RR(420, 820), g = RR(1100, 2300); hiss(f, f * RR(.8, 1.2), l, v, { at: t, a: l * .4, s: l * .5, q: 6 }); hiss(g, g * RR(.75, 1.3), l, v * .7, { at: t, a: l * .4, s: l * .5, q: 8 }); if (R() < .5) hiss(RR(4200, 6800), RR(4200, 6000), RR(.05, .13), v * .35, { at: t + l * .8, a: .02, s: .03, q: 2 }); t += l + RR(.01, .12) + (R() < .2 ? .18 : 0); } }, 9);
shot('servo', .5, .12, 3, () => { shake(130, .4, () => { tone(260, 430, .16, .4, { type: 'sawtooth', a: .03, s: .02 }); tone(430, 400, .2, .4, { type: 'sawtooth', at: .16, s: .04 }); }); hiss(2600, 2600, .36, .1, { q: 3, s: .04 }); }, 3);
shot('piston', .7, .17, 4, () => { hiss(2600, 900, .4, .6, { q: .7, a: .02 }); tone(95, 60, .12, .8, { at: .3 }); ring(420, 'plate', .16, .24, { at: .31 }); });
shot('stamp', .5, .22, 4, () => { hiss(1900, 700, .1, .3); tone(120, 50, .14, 1, { at: .1 }); ring(260, 'plate', .16, .3, { at: .1 }); hiss(1200, 500, .06, .7, { at: .1 }); });
shot('printer', .9, .1, 2, () => { for (let i = 0; i < 13; i++) if (i % 5 !== 4) { hiss(RR(2400, 3400), 2400, .04, .6, { at: i * .062, q: 5 }); tone(RR(700, 900), 760, .04, .2, { at: i * .062, type: 'square' }); } }, 3);
shot('coin', .5, .14, 3, () => { ring(1850, 'bar', .2, .4); ring(2440, 'bar', .4, .4, { at: .07 }); [.02, .09, .15].forEach(a => hiss(5200, 4800, .012, .3, { at: a })); });
shot('coins', 1, .16, 3, () => { scatter(11, .7, a => ring(RR(1800, 3100), 'bar', .16, .3, { at: a })); ring(300, 'tin', .1, .2, { at: .04 }); });
shot('bell', 1.8, .16, 6, () => ring(1320, 'bell', 1.7, .4, { damp: .25 }), 1);
shot('chime', 3.4, .16, 8, () => { [233, 349, 311, 415].forEach((x, i) => { tone(x, x, 1.5, .32, { at: i * .52, a: .012 }); tone(x * 2.01, x * 2.01, .8, .1, { at: i * .52 }); tone(x * 3.9, x * 3.9, .2, .04, { at: i * .52 }); }); }, 1);
shot('ding', .8, .12, 3, () => ring(2090, 'bar', .7, .4), 1);
// melee and the hungry
shot('swing', .3, .11, 1.8, () => hiss(RR(480, 620), RR(1400, 1900), .22, .8, { q: 1.6, a: .09 }), 3);
shot('punch', .25, .23, 2.5, () => { tone(RR(150, 180), 55, .12, 1); hiss(1100, 380, .07, .8, { q: .7 }); }, 3);
shot('smack', .3, .25, 3, () => { hiss(1700, 700, .05, 1, { q: .5 }); tone(260, 80, .1, .8); hiss(500, 900, .1, .3, { q: 3, at: .05 }); }, 3);
shot('bite', .4, .19, 2, () => { [0, .12].forEach(a => { hiss(1500, 2600, .035, .9, { at: a, q: 1.5 }); ring(700, 'wood', .035, .6, { at: a }); }); hiss(500, 1100, .16, .4, { q: 3, at: .16 }); });
shot('zombie_groan', 1.6, .18, 5, () => { const f = RR(74, 98); shake(RR(17, 24), .6, () => { mouth(f, f * RR(1.15, 1.35), .7, .3, OH, { air: .5, a: .2 }); mouth(f * 1.25, f * .74, .85, .3, UH, { at: .62, air: .5, a: .1 }); }); }, 4);
shot('zombie_growl', 1, .22, 5, () => { const f = RR(62, 84); drive(2.5, () => shake(RR(26, 34), .8, () => mouth(f, f * .8, .9, .35, AH, { air: 1, a: .1 }), 'triangle')); }, 3);
shot('zombie_scream', 1.1, .3, 14, () => drive(3, () => shake(38, .5, () => mouth(RR(190, 240), RR(330, 390), .95, .35, AH, { air: 1.2, a: .06, vib: [9, 18], size: 1.2 }))), 3);
shot('zombie_hit', .4, .2, 3, () => { mouth(RR(120, 150), 80, .28, .4, UH, { air: .8, a: .01 }); tone(150, 60, .08, .6); }, 3);
shot('zombie_die', 1.4, .21, 5, () => { shake(20, .7, () => mouth(118, 48, 1.15, .35, OH, { air: 1, a: .04 })); hiss(700, 200, .5, .2, { at: .85, a: .2 }); });
// your own body
const foot = (name, loud, make) => shot('step_' + name, .24, loud, 1.4, make, 4);
foot('road', .075, () => { tone(RR(120, 150), 68, .05, .6); hiss(RR(900, 1200), 600, .045, .8, { q: .8 }); hiss(3200, 2600, .02, .25, { at: .03 }); });
foot('sand', .07, () => { hiss(RR(700, 950), 420, .11, .8, { q: .6, a: .02 }); hiss(2600, 1700, .1, .2, { at: .05, a: .03 }); });
foot('gravel', .1, () => scatter(9, .13, a => { hiss(RR(1500, 4000), 1500, .02, RR(.3, .9), { at: a, q: 2 }); }));
foot('mud', .1, () => { hiss(300, 900, .1, .8, { q: 3, a: .03 }); hiss(1100, 420, .07, .5, { at: .11, q: 4, a: .02 }); });
foot('grass', .06, () => scatter(6, .12, a => hiss(RR(2200, 4400), 2200, .035, RR(.3, .7), { at: a, a: .012, q: .8 })));
foot('snow', .085, () => shake(62, .5, () => { hiss(RR(800, 1000), 1500, .13, .8, { q: 2, a: .03 }); hiss(2300, 1700, .1, .3, { a: .03, at: .04 }); }));
foot('salt', .09, () => { scatter(7, .09, a => hiss(RR(3000, 6500), 3000, .012, RR(.4, .9), { at: a })); hiss(1200, 700, .06, .5); });
foot('metal', .11, () => { ring(RR(230, 300), 'tin', .14, .4); tone(120, 70, .05, .6); hiss(1500, 900, .03, .5); });
foot('wood', .1, () => { ring(RR(160, 200), 'wood', .09, .7); hiss(800, 500, .04, .4); });
foot('water', .13, () => { hiss(900, 500, .15, .7, { q: .7, a: .01 }); scatter(5, .12, a => tone(RR(500, 1000), RR(1000, 1700), .03, .2, { at: a + .03 })); });
shot('land', .3, .17, 2, () => { tone(120, 48, .14, .9); hiss(600, 280, .1, .6); }); shot('jump', .2, .06, 1.2, () => hiss(700, 1100, .14, .6, { a: .05 }));
shot('hurt', .4, .15, 2.5, () => mouth(RR(165, 190), 118, .22, .5, UH, { air: .5, a: .01 }), 3);
shot('death', 1.5, .18, 3, () => { mouth(170, 82, .9, .5, AH, { air: .7, a: .04 }); tone(90, 40, .2, .9, { at: 1 }); hiss(320, 160, .2, .6, { at: 1 }); });
shot('grab', .14, .07, 1.2, () => { hiss(1100, 700, .07, .7, { a: .01 }); tone(180, 120, .04, .4); }); shot('throw', .3, .1, 1.5, () => hiss(420, 1300, .2, .8, { q: 1.4, a: .07 }));
shot('eat', .7, .12, 1.5, () => [0, .2, .42].forEach(a => { scatter(6, .07, b => hiss(RR(1200, 3400), 1200, .015, RR(.4, .9), { at: a + b })); hiss(480, 800, .08, .3, { at: a + .05, q: 3 }); }), 3);
shot('drink', .9, .11, 1.5, () => [0, .27, .54].forEach(a => { tone(240, 130, .08, .8, { at: a, a: .015 }); tone(150, 300, .08, .5, { at: a + .08, a: .02 }); }));
shot('burp', .7, .17, 3, () => shake(27, .7, () => mouth(98, 76, .5, .5, OH, { a: .02 }), 'triangle'), 3);
shot('belly', 1.5, .15, 1.8, () => pass('lowpass', 700, 2, () => { let a = 0; while (a < 1.25) { const f = RR(70, 170), d = RR(.07, .22); tone(f, f * RR(.7, 1.9), d, RR(.3, .8), { at: a, a: d * .4, type: 'triangle', vib: [RR(14, 26), f * .2] }); a += d * RR(.6, 1.1); } }), 4);
shot('refuse', .8, .13, 1.6, () => { mouth(190, 150, .2, .4, NG, { a: .03 }); mouth(170, 118, .3, .4, NG, { at: .27, a: .03 }); tone(150, 330, .12, .4, { at: .6, a: .04 }); }, 3);
shot('slosh', .6, .13, 1.6, () => { hiss(480, 900, .24, .6, { q: 2, a: .1 }); hiss(820, 380, .26, .5, { q: 2, at: .24, a: .08 }); scatter(5, .4, a => tone(RR(180, 320), RR(360, 560), .07, .4, { at: a, a: .02 })); }, 3);
shot('dry_mouth', .5, .07, 1, () => { [0, .16, .27].forEach(a => { hiss(RR(1700, 2400), 3300, .025, .9, { at: a, q: 3 }); tone(RR(500, 700), 900, .02, .4, { at: a }); }); hiss(3200, 2400, .16, .18, { at: .3, a: .05 }); }, 3);
shot('lighter', .7, .12, 1.5, () => { for (const a of [0, .17]) { hiss(6200, 4300, .03, .9, { at: a, q: 1.5 }); tone(2600, 1900, .012, .3, { at: a }); } hiss(900, 1500, .34, .5, { at: .19, a: .03, q: .7 }); }, 3);
shot('cough', .7, .16, 2.5, () => [0, .28].forEach(a => { hiss(1300, 650, .13, .9, { at: a, q: .8 }); mouth(150, 105, .14, .35, UH, { at: a, air: 1, a: .008 }); }));
shot('breath_in', .8, .06, 1, () => hiss(900, 1700, .68, .7, { q: 1.3, a: .34, s: .2 }), 3); shot('breath_out', .9, .065, 1, () => hiss(1300, 560, .8, .7, { q: 1.1, a: .16, s: .5 }), 3);
shot('gasp', .5, .12, 1.5, () => { hiss(900, 2300, .34, .8, { q: 1.4, a: .16 }); mouth(260, 330, .22, .12, AH, { a: .08 }); });
shot('yawn', 1.9, .11, 2, () => { hiss(700, 1500, .7, .35, { a: .4, q: 1.2 }); mouth(170, 235, .6, .24, OH, { at: .5, a: .25, air: .4, s: .1 }); mouth(235, 105, .8, .28, AH, { at: 1.05, a: .06, air: .6 }); });
shot('snore', 2.2, .12, 4, () => { shake(31, .9, () => { hiss(340, 480, .9, .8, { q: 3, a: .5 }); mouth(62, 74, .9, .3, NG, { a: .4 }); }, 'triangle'); hiss(1600, 900, .8, .16, { at: 1.15, a: .25, q: 2 }); }, 3);
shot('colossus_heart', 1.3, .42, 9, () => { tone(58, 30, .30, 1, { a: .012 }); tone(92, 46, .12, .45, { a: .006 }); hiss(180, 70, .16, .5, { q: .7, a: .01 }); tone(50, 27, .36, .8, { at: .33, a: .014 }); tone(80, 42, .12, .3, { at: .33, a: .008 }); hiss(150, 60, .2, .35, { at: .33, q: .7, a: .01 }); tone(31, 24, .8, .3, { at: .05, a: .1 }); }, 1);
// the two other cores of the big machine, and what a black hole does to the air
shot('core_reactor', 2.4, .30, 11, () => { tone(41, 41, 2.2, 1, { a: .7, vib: [5, 1.2] }); tone(61.7, 61.7, 2.2, .5, { a: .8 }); shake(27, .5, () => { tone(123, 121, 2.2, .22, { type: 'sawtooth', a: .8 }); hiss(420, 520, 2.2, .3, { q: 4, a: .8 }); }); tone(1370, 1385, 2.1, .03, { a: .9 }); }, 1);
shot('core_engine', 1.8, .20, 9, () => { tone(100, 100, 1.7, .35, { type: 'sawtooth', a: .3 }); tone(50, 50, 1.7, .6, { a: .3 }); tone(7800, 7800, 1.6, .012, { a: .4 }); scatter(16, 1.5, a => { tone(RR(140, 420), 90, .03, .45, { at: a, type: 'square' }); hiss(1800, 1100, .022, .3, { at: a, q: 2 }); }); [.2, .33, .9].forEach(a => tone(RR(700, 1500), RR(700, 1500), .07, .06, { at: a, type: 'square' })); }, 3);
shot('hole_open', 4.4, .7, 400, () => { drive(2, () => { tone(24, 46, 3.4, 1, { a: .25, vib: [3, 2] }); tone(36, 71, 3.4, .7, { a: .5 }); shake(9, .5, () => tone(55, 118, 3.4, .4, { type: 'sawtooth', a: 1.2 })); }); hiss(120, 1900, 3.4, .55, { q: .8, a: 2.2, s: .02 }); hiss(300, 5200, 3.4, .25, { q: 2, a: 2.8, s: .02 }); tone(180, 760, 3.4, .10, { a: 2.6, vib: [6, 9] }); }, 1);
shot('hole_shut', 4.2, .75, 400, () => { drive(3, () => { tone(150, 20, .7, 1, { a: .003 }); tone(64, 24, 2.6, .8, { a: .006 }); hiss(3800, 120, .5, .9, { q: .4, a: .002 }); }); tone(33, 21, 3.8, .7, { a: .02 }); hiss(420, 70, 3.4, .35, { q: .5, a: .03 }); tone(2100, 1900, 2.8, .02, { a: .01 }); }, 1);
shot('heartbeat', .7, .15, 1.5, () => { tone(62, 40, .14, 1, { a: .01 }); tone(54, 36, .16, .7, { at: .22, a: .01 }); }, 1);
shot('relief', 1.2, .1, 1.5, () => { mouth(205, 128, .85, .32, AH, { air: 1, a: .12 }); hiss(1100, 500, .5, .3, { at: .6, a: .2 }); });
shot('spit', .4, .12, 1.5, () => { shake(33, .8, () => hiss(1500, 1000, .24, .8, { q: 1.2, a: .02 }), 'square'); hiss(3000, 1800, .1, .5, { at: .22 }); });
shot('gag', .9, .16, 2.5, () => { mouth(140, 92, .3, .5, UH, { air: .7, a: .03 }); tone(230, 100, .1, .3, { at: .32 }); shake(24, .8, () => mouth(112, 150, .36, .5, OH, { air: 1, at: .42, a: .06 }), 'triangle'); }, 3);
shot('strain', .8, .11, 1.5, () => shake(22, .4, () => mouth(150, 178, .7, .45, NG, { a: .12, s: .15 })), 3);
shot('fart', .8, .19, 5, () => { const n = floor(RR(9, 17)); for (let i = 0; i < n; i++) { const k = i / n; tone(RR(120, 210) * (1 + k * .5), RR(80, 120), .06, .7 - k * .3, { type: 'sawtooth', at: k * .55 + RR(0, .01) }); } hiss(700, 1100, .5, .18, { q: 2 }); }, 6);
shot('flush', 9.1, .26, 5, () => hiss(900, 400, 3, .8, { q: .7, a: .1 })); shot('gen_start', 3.4, .5, 12, () => hiss(300, 600, 3, .8, { q: .7 })); shot('phone_ring', 1.5, .34, 26, () => ring(1500, 'bar', 1, .6), 1);      // recordings too
shot('plop', .35, .17, 2.2, () => { tone(280, 92, .08, .9, { a: .004 }); tone(120, 430, .1, .4, { at: .075, a: .02 }); hiss(500, 260, .08, .4); });
shot('zip', .28, .08, 1.2, () => shake(95, .8, () => hiss(1800, 4200, .2, .9, { q: 3, a: .02 }), 'square'));
// far away
shot('thunder', 4.5, .4, 400, () => { [0, RR(.1, .3), RR(.4, .7)].forEach((a, i) => { hiss(1700 - i * 500, 180, .5, .9 - i * .2, { at: a, q: .4, type: 'lowpass' }); }); scatter(10, 2.6, a => hiss(RR(90, 260), 60, RR(.5, 1.3), RR(.3, .9), { at: a, type: 'lowpass', q: .8, a: .06 })); tone(48, 24, 2.6, .6, { a: .05 }); });
shot('thunder_far', 5, .2, 900, () => { scatter(13, 3.2, a => hiss(RR(70, 150), 50, RR(.8, 1.7), RR(.3, .9), { at: a, type: 'lowpass', q: 1, a: .3 })); });
shot('far_metal', 3, .06, 90, () => pass('lowpass', 900, .7, () => { shake(7, .8, () => tone(RR(150, 190), RR(210, 250), 1.6, .4, { type: 'sawtooth', a: .4, vib: [11, 9] })); ring(170, 'plate', 1.4, .3, { at: 1.5, a: .02 }); }));
shot('far_call', 2.4, .055, 110, () => pass('lowpass', 1300, .7, () => { mouth(260, 390, .8, .3, OH, { a: .3, air: .3, s: .1 }); mouth(390, 230, 1.3, .3, OH, { at: .78, a: .05, air: .3, vib: [5, 9] }); }));
// played by the radio
shot('pluck', 1.4, .2, 1, 0, 1); shot('kick', .3, .3, 1, () => { tone(150, 46, .22, 1); hiss(2400, 1200, .01, .4); }, 1); shot('hat', .1, .1, 1, () => { hiss(8200, 7600, .05, .8, { q: 1 }); ring(5200, 'bar', .03, .2); }, 1); shot('snare', .22, .2, 1, () => { hiss(2300, 1600, .14, .9, { q: .5 }); tone(210, 150, .07, .6); }, 1); shot('shuffle', .3, .09, 1, () => hiss(3600, 2700, .24, .6, { q: .5, a: .06 }), 1);

/* ---------- matter under load: it bends, tears, bursts and complains first ---------- */
shot('wood_break', .7, .28, 6, () => { hiss(3400, 700, .05, 1, { q: .5 }); tone(300, 80, .09, .8, { type: 'triangle' }); ring(RR(190, 240), 'wood', .16, .7); scatter(13, .3, a => { hiss(RR(1600, 5200), 900, .014, RR(.3, .9), { at: a, q: 1.4 }); ring(RR(300, 900), 'wood', .06, RR(.1, .4), { at: a }); }, { early: true }); scatter(4, .5, a => ring(RR(260, 520), 'wood', .09, .3, { at: a + .15 })); }, 3);
shot('wood_snap', .4, .26, 5, () => { hiss(4200, 1100, .03, 1, { q: .5 }); tone(620, 130, .06, .8, { type: 'triangle' }); ring(RR(330, 420), 'wood', .1, .6); scatter(6, .16, a => hiss(RR(2200, 5000), 1800, .012, RR(.3, .8), { at: a + .01, q: 1.5 })); }, 3);
shot('wood_creak', .6, .1, 2.5, () => pass('bandpass', 760, 1.6, () => { const f = RR(26, 38); shake(f, 1, () => { tone(RR(330, 380), RR(430, 520), .5, .5, { type: 'sawtooth', a: .08, vib: [9, 22] }); hiss(1300, 1700, .5, .5, { q: 5, a: .08 }); }, 'square'); }), 4);
shot('tin_break', .8, .27, 6, () => { drive(2, () => { hiss(2600, 1100, .08, .9, { q: .6 }); ring(RR(320, 420), 'tin', .4, .5); }); scatter(7, .5, a => ring(RR(600, 1900), 'tin', .16, RR(.15, .4), { at: a + .03 }), { early: true }); }, 3);
shot('tin_dent', .3, .19, 3, () => { tone(RR(210, 250), RR(120, 140), .07, .8, { type: 'triangle' }); ring(RR(380, 460), 'tin', .1, .5, { dull: .9 }); tone(RR(150, 170), 240, .05, .5, { at: .055 }); }, 4);
shot('tin_creak', .6, .1, 2.5, () => { shake(RR(17, 25), .9, () => { hiss(RR(1100, 1400), RR(1600, 2100), .5, .7, { q: 12, a: .1 }); tone(RR(260, 300), RR(300, 370), .5, .16, { type: 'sawtooth', a: .1, vib: [13, 20] }); }, 'triangle'); scatter(4, .4, a => tone(RR(220, 320), 150, .03, .5, { at: a })); }, 4);
shot('metal_groan', 1.1, .2, 6, () => drive(2.5, () => { const f = RR(84, 118); shake(RR(9, 14), .6, () => { tone(f, f * RR(1.12, 1.35), .95, .5, { type: 'sawtooth', a: .16, vib: [5, 7] }); hiss(f * 7, f * 9, .95, .6, { q: 11, a: .14 }); hiss(f * 13.3, f * 11.7, .9, .35, { q: 14, a: .2 }); }); }), 4);
shot('metal_tear', 1, .32, 9, () => drive(3.5, () => { shake(RR(88, 120), .85, () => { hiss(RR(1100, 1400), RR(2700, 3400), .5, .8, { q: 2.4, a: .015 }); hiss(3300, 5200, .45, .4, { q: 4, a: .03 }); tone(RR(190, 230), RR(420, 540), .46, .3, { type: 'sawtooth', a: .02 }); }, 'sawtooth'); tone(130, 50, .12, .9, { at: .44 }); ring(RR(260, 330), 'plate', .45, .4, { at: .45 }); scatter(5, .3, a => ring(RR(1500, 3000), 'bar', .06, .3, { at: a + .48 })); }), 3);
shot('slam', .7, .34, 7, () => drive(1.8, () => { tone(104, 36, .22, 1); hiss(700, 200, .13, .9, { q: .5 }); ring(RR(170, 210), 'plate', .3, .4, { dull: .5 }); ring(1500, 'bar', .04, .3, { at: .012 }); scatter(5, .22, a => ring(RR(1100, 2700), 'bar', .03, RR(.1, .25), { at: a + .05 })); }), 3);
shot('glass_crack', .45, .19, 4, () => { hiss(6500, 4200, .012, 1, { q: .6 }); ring(RR(2300, 2800), 'glass', .1, .4); scatter(11, .32, a => { hiss(RR(4200, 8500), 4500, .006, RR(.3, .9), { at: a, q: 2 }); if (R() < .4) ring(RR(2800, 5200), 'glass', .04, .2, { at: a }); }, { early: true }); }, 3);
shot('card_rip', .5, .14, 2.5, () => { shake(74, .8, () => { hiss(900, 2600, .34, .8, { q: .8, a: .03 }); hiss(3000, 4600, .3, .35, { q: 1, a: .05 }); }, 'sawtooth'); hiss(420, 240, .08, .7, { q: .6, at: .32 }); }, 3);
shot('fruit_burst', .5, .23, 3.5, () => { tone(210, 58, .1, 1); hiss(1100, 260, .16, .9, { q: .7 }); hiss(500, 1700, .14, .5, { q: 3, at: .05, a: .03 }); scatter(8, .32, a => tone(RR(320, 800), RR(700, 1300), .03, .25, { at: a + .06, a: .005 })); }, 3);
shot('stone_break', .7, .27, 5, () => { tone(180, 60, .07, 1); hiss(1500, 500, .07, 1, { q: .5 }); ring(RR(620, 800), 'wood', .08, .6); scatter(12, .45, a => { ring(RR(800, 2100), 'wood', .03, RR(.15, .5), { at: a + .03 }); hiss(RR(1200, 3000), 900, .02, .3, { at: a + .03 }); }, { early: true }); }, 3);
shot('leak_start', .4, .14, 2, () => { tone(900, 300, .03, .7); hiss(3800, 1500, .26, .6, { q: .8, a: .01 }); scatter(5, .28, a => tone(RR(420, 800), RR(900, 1500), .035, .4, { at: a + .06, a: .005 })); }, 3);
shot('valve_pop', .7, .4, 14, () => { drive(3, () => { ring(RR(900, 1100), 'bar', .16, .7); tone(320, 70, .08, 1); hiss(3600, 1800, .5, 1, { q: .4, a: .003 }); }); ring(2300, 'bar', .3, .25, { at: .12 }); }, 2);
shot('bolt_pop', .35, .19, 3.5, () => { ring(RR(1500, 1900), 'bar', .08, .7); tone(700, 210, .035, .8, { type: 'triangle' }); ring(RR(2500, 3200), 'bar', .1, .3, { at: .13 }); ring(RR(2500, 3200), 'bar', .06, .2, { at: .22 }); }, 3);
shot('glove_slip', .24, .09, 1.2, () => { tone(RR(380, 460), RR(760, 900), .1, .35, { type: 'triangle', a: .02, vib: [44, 40] }); hiss(1300, 2600, .15, .8, { q: 1.2, a: .02 }); }, 3);
shot('lid_open', .4, .11, 2, () => { ring(1100, 'bar', .04, .5); shake(30, .7, () => tone(RR(330, 400), RR(520, 620), .22, .35, { type: 'triangle', at: .05, a: .05 })); ring(RR(260, 300), 'tin', .1, .4, { at: .27 }); }, 3); shot('lid_shut', .3, .14, 2, () => { tone(150, 70, .07, .8); ring(RR(280, 330), 'tin', .11, .5); ring(1300, 'bar', .03, .4, { at: .05 }); }, 3);
shot('clatter', .5, .16, 3, () => scatter(6, .3, a => { ring(RR(500, 1500), 'tin', .07, RR(.2, .5), { at: a }); hiss(2600, 1500, .012, .5, { at: a }); }), 4);
/* ---------- the paver, the needle and the embarrassments ---------- */
shot('paver_thump', 1.1, .42, 40, () => drive(2, () => { tone(66, 24, .5, 1); hiss(260, 90, .3, .8, { q: .4 }); ring(RR(92, 104), 'plate', .7, .3, { at: .02, dull: .8 }); scatter(9, .5, a => hiss(RR(900, 2600), 700, .03, RR(.1, .35), { at: a + .12 })); }), 3);
shot('steam_puff', .9, .24, 14, () => { hiss(2400, 700, .7, .9, { q: .5, a: .02 }); hiss(5200, 2600, .35, .4, { q: .6, a: .01 }); tone(150, 80, .16, .3, { a: .02 }); }, 3);
shot('chime_four', 3, .2, 20, () => [277, 415, 370, 554].forEach((x, i) => ring(x, 'bell', 1.5, .3, { at: i * .4, damp: .3 })), 1);
shot('serum', 1.2, .17, 2.5, () => { tone(2200, 1300, .03, .7); hiss(5200, 2600, .3, .5, { q: 1.4, a: .02, at: .03 }); [0, .12, .24, .36, .48].forEach((a, i) => tone(330 * 1.189 ** i, 350 * 1.189 ** i, .22, .3, { at: .2 + a, a: .02, type: 'triangle' })); }, 1); shot('serum_cap', .25, .11, 1.5, () => { tone(520, 1150, .05, .8, { a: .003 }); ring(2600, 'glass', .12, .3, { at: .04 }); });
shot('serum_break', 1, .22, 4, () => { hiss(6000, 3600, .08, .8, { q: .5 }); scatter(12, .35, a => ring(RR(2600, 5600), 'glass', .1, RR(.1, .35), { at: a }), { early: true }); hiss(3800, 4600, .7, .5, { q: 1.1, at: .1, a: .05 }); [660, 554, 466].forEach((f, i) => tone(f, f * .8, .25, .2, { at: .15 + i * .16, a: .02, type: 'triangle' })); }, 2);
shot('embarrassed', 1, .13, 2, () => { mouth(230, 210, .1, .4, NG, { a: .02 }); mouth(250, 196, .3, .4, UH, { at: .2, a: .04, air: .5 }); hiss(1500, 800, .3, .4, { at: .56, a: .08, q: 1 }); }, 3); shot('faint', 1.6, .16, 2.5, () => { mouth(240, 105, .8, .45, OH, { a: .08, air: .7, vib: [5, 9] }); tone(100, 42, .17, 1, { at: .95 }); hiss(420, 220, .13, .7, { at: .95 }); tone(90, 46, .1, .6, { at: 1.14 }); }, 2);
shot('oof', .4, .16, 2.5, () => { mouth(RR(150, 175), 96, .22, .5, UH, { air: .9, a: .01 }); hiss(900, 420, .16, .4, { q: .8, a: .01 }); }, 4); shot('body_thud', .5, .26, 3.5, () => { tone(RR(88, 104), 36, .16, 1); hiss(360, 170, .12, .9, { q: .5 }); scatter(4, .26, a => { tone(110, 52, .07, .5, { at: a + .08 }); hiss(700, 380, .05, .3, { at: a + .08 }); }); }, 4);
shot('body', .5, .24, 3, () => { tone(RR(92, 110), 40, .14, 1); hiss(420, 200, .12, .8, { q: .6 }); hiss(1700, 900, .16, .15, { a: .04 }); }, 3);
shot('limbo', 4, .13, 1, () => { [110, 164.8, 233.1].forEach((f, i) => { tone(f, f * .985, 3.6, .3, { a: 1.2, s: 1.4, vib: [.7 + i * .2, 2] }); }); hiss(500, 900, 3.6, .25, { q: 7, a: 1.4, s: 1.2 }); }, 1); shot('void', 3, .16, 1, () => { tone(48, 31, 2.8, 1, { a: .5 }); pass('lowpass', 420, .8, () => hiss(260, 90, 2.8, .7, { a: .6, q: .5 })); }, 1);

/* ---------- the Sags: soft, vain and easily offended ---------- */
shot('mob_yelp', .4, .2, 5, () => { mouth(RR(330, 390), RR(560, 640), .1, .5, AH, { a: .01, size: 1.25 }); mouth(RR(500, 560), 260, .18, .4, UH, { at: .1, a: .01, size: 1.25 }); }, 4);
shot('mob_cheer', .9, .19, 6, () => [0, .22, .4].forEach((a, i) => mouth(210 + i * 60, 330 + i * 50, .19, .45, i === 2 ? AH : OH, { at: a, a: .02, size: 1.15, vib: [11, 10] })), 3);
shot('mob_huff', .6, .13, 3, () => { hiss(520, 1100, .2, .8, { q: 1, a: .06 }); hiss(1200, 420, .26, 1, { q: .8, at: .24, a: .03 }); mouth(130, 92, .24, .25, UH, { at: .24, air: 1 }); }, 3);
shot('mob_heave', 1, .2, 5, () => shake(27, .5, () => mouth(110, 168, .8, .5, NG, { a: .15, s: .1, air: .3, size: .85 })), 3);
shot('mob_snort', .4, .15, 3, () => { shake(42, .9, () => hiss(620, 340, .24, 1, { q: 1.8, a: .02 }), 'sawtooth'); hiss(1500, 700, .12, .4, { at: .2 }); }, 3);
shot('mob_snicker', .6, .13, 4, () => { for (let i = 0; i < 5; i++) mouth(420 - i * 22, 330 - i * 22, .06, .45, i % 2 ? UH : AH, { at: i * .1, a: .01, size: 1.4, air: .8 }); }, 3);
shot('mob_hiss', .8, .16, 5, () => { hiss(3300, 4700, .6, .9, { q: 1.2, a: .08 }); shake(31, .8, () => hiss(1900, 2400, .55, .5, { q: 3, a: .06 })); }, 3);
shot('mob_curl', .6, .18, 5, () => { for (let i = 0; i < 6; i++) ring(420 + i * 85, 'wood', .06, .6, { at: i * .065 }); tone(150, 70, .14, 1, { at: .42 }); });
shot('mob_deflate', 1.5, .19, 5, () => { shake(33, .5, () => { hiss(1900, 500, 1.2, .7, { q: 1, a: .02 }); mouth(300, 74, 1.2, .35, UH, { a: .03, vib: [14, 16] }); }, 'triangle'); hiss(420, 260, .2, .5, { at: 1.15 }); }, 3);
shot('mob_wake', 1.2, .22, 6, () => { hiss(700, 2100, .3, .8, { q: .5, a: .03 }); mouth(120, 330, .55, .5, AH, { at: .2, a: .2, air: .5 }); scatter(10, .6, a => hiss(RR(1500, 3600), 1200, .03, .3, { at: a })); }, 3);
shot('mob_strike', .4, .22, 4, () => { mouth(220, 130, .16, .4, AH, { a: .01 }); tone(170, 55, .12, 1, { at: .06 }); hiss(900, 400, .08, .7, { at: .06 }); }, 3); shot('mob_swipe', .35, .2, 3, () => { hiss(600, 1900, .14, .8, { q: 1.4, a: .05 }); tone(240, 90, .08, .7, { at: .12 }); hiss(2100, 900, .05, .8, { at: .12 }); }, 3);
shot('mob_suck', .5, .16, 3, () => { hiss(500, 2600, .2, .9, { q: 5, a: .08 }); tone(300, 950, .05, .9, { at: .22, a: .005 }); tone(140, 80, .08, .6, { at: .24 }); }, 3); shot('mob_thump_car', .6, .28, 8, () => { tone(98, 46, .2, 1); ring(RR(150, 190), 'tin', .4, .45, { dull: .4 }); hiss(600, 300, .08, .6); }, 4);
shot('mob_run_over', .8, .32, 9, () => { tone(80, 32, .2, 1); hiss(500, 180, .16, .9, { q: .5 }); mouth(260, 90, .3, .4, UH, { at: .05, a: .01, air: 1 }); tone(74, 30, .16, .8, { at: .3 }); ring(170, 'tin', .3, .3, { at: .3 }); }, 3); shot('mob_armour_drop', .8, .24, 6, () => [0, .16, .27, .34].forEach((a, i) => { ring(RR(380, 460) * (1 + i * .06), 'tin', .22 - i * .04, .6 - i * .13, { at: a }); hiss(2800, 1600, .015, .5, { at: a }); }), 3);
shot('car_groan', 1.2, .22, 7, () => { shake(8, .5, () => { tone(74, 98, 1, .7, { type: 'sawtooth', a: .3, vib: [3, 4] }); hiss(520, 700, 1, .7, { q: 9, a: .25 }); hiss(1240, 1480, .9, .4, { q: 14, a: .35 }); }); ring(180, 'plate', .3, .2, { at: .8 }); }, 3);
/* ---------- small change ---------- */
shot('applause', 1.8, .15, 6, () => scatter(70, 1.5, a => hiss(RR(900, 2400), 700, .02, RR(.2, .8) * (1 - a * .4), { at: a, q: .9 })), 2);
shot('engine_off', .8, .18, 5, () => { [0, .1, .22, .37].forEach((a, i) => { tone(82 - i * 10, 42, .11, .9 - i * .18, { at: a }); hiss(500, 260, .06, .4 - i * .08, { at: a }); }); ring(420, 'plate', .16, .25, { at: .48 }); });
shot('engine_seize', 1.2, .36, 12, () => drive(4, () => { shake(52, .9, () => { hiss(1500, 700, .4, .9, { q: 4 }); tone(320, 90, .4, .5, { type: 'sawtooth' }); }, 'square'); tone(90, 30, .3, 1, { at: .4 }); ring(190, 'plate', .6, .6, { at: .4 }); }));
shot('fault', .5, .2, 5, () => { ring(RR(520, 700), 'bar', .1, .6); tone(180, 80, .08, .7); hiss(2100, 900, .2, .4, { at: .08, q: 1.5 }); ring(RR(700, 900), 'tin', .12, .3, { at: .16 }); }, 4);
shot('sigh', .9, .1, 1.5, () => { hiss(1300, 520, .7, .8, { q: .9, a: .12 }); mouth(160, 104, .6, .16, UH, { a: .12, air: 1 }); }, 3); shot('grunt', .35, .13, 1.6, () => mouth(RR(120, 140), 100, .2, .5, NG, { a: .02, air: .3 }), 3);
shot('shine', .7, .1, 2, () => [1568, 2093, 2637].forEach((f, i) => tone(f, f, .3, .3, { at: i * .07, a: .01 }))); shot('plunger', .6, .19, 3, () => { hiss(300, 900, .18, .7, { q: 3, a: .06 }); tone(130, 520, .07, 1, { at: .22, a: .004 }); hiss(1300, 500, .1, .5, { at: .24 }); }, 3);
shot('buckle', .3, .13, 1.8, () => { ring(1500, 'bar', .04, .6); ring(1050, 'bar', .06, .6, { at: .06 }); hiss(2600, 1600, .03, .5, { at: .06 }); }); shot('blow', .7, .11, 1.8, () => hiss(900, 1500, .5, .9, { q: .7, a: .06 }), 3); shot('locked', .35, .15, 2, () => [0, .1].forEach(a => { ring(620, 'bar', .06, .6, { at: a }); tone(150, 90, .05, .7, { at: a }); }));
shot('life_out', 1.8, .15, 2, () => { mouth(190, 78, 1.1, .3, OH, { a: .1, air: 1.2 }); [440, 330, 247].forEach((f, i) => tone(f, f * .97, .5, .22, { at: .3 + i * .3, a: .05 })); }, 1); shot('post_rise', 1, .18, 4, () => { shake(13, .6, () => tone(110, 190, .7, .6, { type: 'sawtooth', a: .06 })); hiss(700, 1100, .7, .4, { q: 1, a: .1 }); tone(120, 60, .1, 1, { at: .75 }); });
shot('trip_end', 2, .17, 4, () => { [294, 370, 440, 587].forEach((f, i) => ring(f, 'bell', .9, .3, { at: i * .16, damp: .4 })); }, 1); shot('valve', .4, .13, 2, () => { shake(26, .8, () => ring(900, 'bar', .2, .4)); hiss(3000, 4200, .22, .4, { q: 2, a: .04 }); }); shot('thumb', .2, .09, 1.5, () => { tone(260, 180, .05, .7); hiss(900, 500, .04, .5); });
shot('pocket', .3, .07, 1.2, () => { hiss(1700, 900, .16, .7, { q: .7, a: .03 }); tone(150, 100, .05, .4, { at: .13 }); }, 3); shot('putty', .4, .1, 1.5, () => { hiss(380, 1100, .16, .8, { q: 3, a: .05 }); hiss(900, 340, .14, .7, { q: 3, at: .15, a: .04 }); }, 3); shot('flick', .1, .07, 1.2, () => { tone(1300, 500, .02, .8); hiss(3000, 2000, .015, .5); });

// guns: the recordings are in tapes.json, these stand in for them until those are unrolled
const bang = (lo, len, w) => () => drive(5, () => { tone(lo * 3, lo, len * .5, 1); hiss(2400, 300, len * .5, 1, { q: .4 }); hiss(500, 120, len, w, { at: .04 }); });
shot('gun_pistol', 1.1, .5, 22, bang(60, .5, .3), 2); shot('gun_snub', 1, .55, 22, bang(48, .6, .35), 2); shot('gun_sewing', .55, .36, 18, bang(70, .3, .2), 1); shot('gun_rifle', 1.6, .62, 30, bang(42, .9, .45), 1); shot('gun_carbine', .75, .52, 26, bang(55, .6, .3), 1); shot('gun_long', 2.2, .72, 36, bang(32, 1.4, .5), 1);
// the dead of the road and what comes off them: recordings (tapes.json), what is made here only stands in
const gasp = (f, l) => () => shake(RR(18, 26), .6, () => mouth(f, f * .75, l * .8, .4, UH, { air: .9, a: .05 })), wet = l => () => { hiss(900, 260, l * .7, .8, { q: .7 }); tone(90, 45, .1, .8); };
shot('dead_moan', 1.9, .30, 6, gasp(86, 1.9), 5); shot('dead_growl', 1.15, .36, 7, gasp(72, 1.1), 4); shot('dead_strike', .62, .38, 6, gasp(104, .6), 3); shot('dead_hurt', .56, .34, 5, gasp(122, .5), 4); shot('dead_die', 1.5, .36, 6, gasp(70, 1.4), 3);
// blows (mods/thump.js says which ones together): what the weapon says, then what it hit
const knocks = (f, l) => () => { tone(f * 1.6, f * .7, l * .3, 1); hiss(1800, 500, l * .2, .7, { q: .6 }); };
shot('mel_wood', .3, .34, 4, knocks(260, .3), 3); shot('mel_iron', .55, .30, 5, knocks(520, .4), 3); shot('mel_blade', .45, .32, 4, knocks(340, .4), 3); shot('mel_heavy', .75, .44, 7, knocks(70, .6), 3); shot('mel_hollow', .6, .40, 6, knocks(110, .5), 3); shot('mel_pan', 1, .34, 8, () => ring(RR(560, 600), 'plate', .9, .7), 3); shot('mel_thud', .45, .42, 4, knocks(80, .4), 3); shot('mel_slap', .26, .34, 4, knocks(420, .2), 3); shot('mel_whip', .3, .32, 4, knocks(700, .2), 3);
shot('on_flesh', .36, .42, 4, wet(.3), 4); shot('on_bone', .5, .46, 5, wet(.4), 4); shot('on_cut', .4, .40, 4, wet(.35), 3); shot('on_stone', .6, .40, 5, knocks(95, .5), 3); shot('on_board', .45, .38, 5, knocks(150, .4), 3); shot('on_sheet', .65, .38, 6, knocks(200, .5), 3); shot('on_dirt', .36, .32, 3, knocks(80, .3), 3);
shot('gore_hit', .32, .30, 3, wet(.3), 4); shot('gore_tear', .8, .44, 5, wet(.7), 4); shot('gore_pop', .72, .50, 6, wet(.6), 3); shot('gore_flop', .3, .30, 3, wet(.3), 3);
// loading a gun, one noise for every step (mods/reloads.js says when). The recordings are in tapes.json; what is made here only stands in for them
shot('re_cloth', .3, .07, 1.2, () => { hiss(1500, 700, .22, .5, { a: .06, q: .6 }); }, 2);
shot('re_out', .3, .23, 2, () => { ring(1900, 'bar', .025, .45); hiss(3400, 1700, .10, .55, { at: .02, q: .8 }); ring(620, 'bar', .05, .35, { at: .07 }); }, 2);
shot('re_slip', .25, .15, 1.6, () => { hiss(2200, 3600, .10, .6, { a: .03, q: .9 }); ring(1500, 'bar', .025, .25, { at: .07 }); }, 2);
shot('re_in', .35, .32, 2.6, () => { tone(190, 90, .07, .7); hiss(1700, 700, .05, .7); ring(740, 'bar', .06, .6); ring(1650, 'bar', .035, .5, { at: .045 }); }, 2);
shot('re_up', .2, .18, 1.6, () => { ring(1350, 'bar', .03, .55); hiss(2600, 1800, .03, .4); }, 2);
shot('re_back', .3, .26, 2.4, () => { hiss(1500, 2900, .10, .65, { a: .02, q: .8 }); ring(930, 'bar', .05, .6, { at: .085 }); tone(210, 130, .04, .4, { at: .085 }); }, 2);
shot('re_home', .35, .34, 2.8, () => { hiss(3000, 1300, .045, .6); ring(820, 'bar', .07, .75, { at: .03 }); ring(2100, 'bar', .03, .4, { at: .035 }); tone(230, 110, .05, .55, { at: .03 }); }, 2);
shot('re_shell', .25, .23, 2, () => { hiss(1500, 900, .06, .5); ring(1250, 'bar', .035, .5, { at: .045 }); tone(260, 150, .04, .4, { at: .045 }); }, 3);
shot('re_open', .35, .23, 2, () => { ring(1500, 'bar', .03, .5); hiss(2400, 1400, .08, .35, { at: .02 }); ring(980, 'bar', .07, .5, { at: .09 }); }, 2);
shot('re_shut', .35, .31, 2.4, () => { ring(1100, 'bar', .06, .7); ring(2300, 'bar', .03, .45, { at: .012 }); tone(220, 100, .05, .5); }, 2);
shot('re_lid', .45, .32, 2.8, () => { tone(160, 80, .08, .7); ring(520, 'plate', .10, .5); ring(1150, 'bar', .04, .4, { at: .02 }); hiss(1600, 600, .06, .5); }, 2);
shot('re_belt', .5, .16, 1.8, () => { for (let i = 0; i < 7; i++) ring(2300 + RR(-500, 700), 'bar', .03, RR(.25, .55), { at: i * .045 + RR(0, .02) }); }, 2);
shot('re_rip', .45, .20, 1.9, () => { for (let i = 0; i < 5; i++) { ring(1400 + i * 90, 'bar', .025, .5, { at: .02 + i * .066 }); hiss(2000, 1200, .03, .35, { at: i * .066 }); } }, 2);
shot('re_tap', .2, .16, 1.6, () => { ring(1900, 'bar', .04, .5); }, 2);
shot('re_drop', .5, .27, 3, () => { tone(240, 110, .06, .6); ring(640, 'bar', .07, .6); hiss(1400, 600, .05, .5); ring(900, 'bar', .05, .35, { at: .13 }); }, 3);
shot('gun_dry', .25, .12, 1.6, () => { ring(1700, 'bar', .03, .6); hiss(3000, 2000, .02, .5); }, 1); shot('gun_load', .7, .2, 2.4, () => { ring(1100, 'bar', .05, .6); hiss(2400, 1500, .06, .6, { at: .2 }); ring(800, 'bar', .06, .7, { at: .34 }); }, 1);

/* ================================ things that keep going ================================
   A track is a loop without a seam. A loop mixes one or more tracks from what the caller sets: vol, pitch, load and friends. */
const TRACK = {}, LOOP = {}, track = (key, len, loud, make) => { TRACK[key] = { len, loud, make }; };
const loop = (name, len, loud, reach, make, o = {}) => { track(name, len, loud, make); LOOP[name] = { reach, parts: [name], mix(s, g, r) { g[0] = s.load === undefined ? 1 : lerp(.3, 1, s.load); r[0] = s.pitch; return s.load === undefined ? 18000 : lerp(o.dark || 1800, 16000, s.load); } }; };
for (const [n, len, loud, reach, big] of [['colossus_engine', 7, .2, 45, 'engine'], ['limbo_well', 8, .11, 1, 'well']]) { TRACK[n] = { len, loud, big }; LOOP[n] = { reach, parts: [n], mix(s, g, r) { g[0] = 1; r[0] = s.pitch; return s.load === undefined ? 18000 : lerp(500, 16000, s.load); } }; }
loop('spray', 1.6, .12, 2.5, () => { hiss(3600, 3600, 3, .6, { q: .5, s: .01 }); hiss(1400, 1400, 3, .25, { q: 1, s: .01 }); shake(13, .3, () => hiss(6200, 6200, 3, .3, { q: 1, s: .01 })); });
loop('hose', 2, .16, 3, () => { hiss(1500, 1500, 3, .5, { q: .4, s: .01 }); shake(9, .4, () => hiss(800, 800, 3, .5, { q: .7, s: .01, vib: [5, 220] })); hiss(4300, 4300, 3, .2, { q: .6, s: .01 }); });
loop('gen', 1.6, .3, 15, () => hiss(300, 300, 3, .8, { q: .7, s: .01 })); loop('tap', 1.6, .13, 3, () => hiss(2200, 2200, 3, .5, { q: .5, s: .01 })); loop('firebell', 1.6, .42, 40, () => hiss(2600, 2600, 3, .5, { q: 6, s: .01 }));
loop('grinder', 1.6, .2, 7, () => drive(2.5, () => { shake(48, .35, () => { [420, 843, 1690, 2530].forEach((f, i) => tone(f, f, 3, .25 / (1 + i * .4), { type: 'sawtooth', s: .01, vib: [7, f * .006] })); hiss(4700, 4700, 3, .6, { q: .7, s: .01 }); }); }), { dark: 1500 });
loop('sander', 1.6, .15, 5, () => { shake(31, .6, () => { hiss(2300, 2300, 3, .6, { q: .7, s: .01 }); tone(178, 178, 3, .3, { type: 'sawtooth', s: .01 }); }); });
loop('scrub', 1.1, .1, 1.8, () => { for (let i = 0; i < 6; i++) { hiss(900, 1900, .16, .8, { at: i * .275, q: 1.2, a: .06 }); hiss(1700, 800, .14, .6, { at: i * .275 + .14, q: 1.2, a: .05 }); scatter(3, .2, a => tone(RR(500, 900), RR(900, 1500), .03, .1, { at: i * .275 + a })); } });
loop('polish', 1.2, .08, 1.6, () => { for (let i = 0; i < 6; i++) { hiss(1500, 2600, .22, .6, { at: i * .3, q: 1, a: .1 }); hiss(2600, 1500, .18, .5, { at: i * .3 + .16, q: 1, a: .08 }); if (i % 2) tone(1400, 1720, .08, .07, { at: i * .3 + .1, vib: [50, 40], a: .02 }); } });
loop('pour', 2, .12, 1.8, () => { hiss(1100, 1100, 3, .3, { q: .7, s: .01 }); scatter(80, 2.6, a => tone(RR(260, 760), RR(500, 1400), RR(.03, .08), RR(.08, .35), { at: a, a: .008 })); });
loop('pee_ground', 1.6, .08, 1.6, () => { hiss(2300, 2300, 3, .5, { q: .7, s: .01 }); shake(17, .5, () => hiss(900, 900, 3, .4, { q: .9, s: .01 })); scatter(50, 2.2, a => hiss(RR(1500, 4000), 1800, .015, RR(.2, .6), { at: a })); });
loop('pee_metal', 1.6, .11, 2.4, () => { scatter(130, 2.4, a => ring(RR(900, 1500), 'tin', .05, RR(.05, .2), { at: a })); hiss(3000, 3000, 3, .3, { q: .7, s: .01 }); });
loop('pee_water', 1.6, .11, 2, () => { hiss(1300, 1300, 3, .22, { q: .7, s: .01 }); scatter(110, 2.4, a => tone(RR(420, 1000), RR(900, 1900), RR(.02, .05), RR(.1, .4), { at: a, a: .006 })); });
loop('steam', 1.8, .15, 4, () => { hiss(4300, 4300, 3, .7, { q: .5, s: .01 }); shake(11, .35, () => hiss(2300, 2300, 3, .4, { q: .8, s: .01 })); });
loop('leak', 1.4, .07, 2, () => { shake(23, .5, () => hiss(5200, 5200, 3, .7, { q: 2, s: .01 })); });
loop('fire', 3, .13, 4, () => { hiss(260, 260, 5, .8, { q: .5, s: .01, vib: [3, 90] }); hiss(700, 700, 5, .25, { q: .8, s: .01, vib: [5, 220] }); scatter(46, 4, a => hiss(RR(1200, 4500), 1500, RR(.006, .03), RR(.3, 1), { at: a })); });
loop('flies', 2.4, .05, 1.1, () => { [[196, 5], [223, 7.3], [171, 3.7]].forEach(([f, w]) => shake(w * .37 + .4, .9, () => { pass('bandpass', 1300, .8, () => tone(f, f, 4, .5, { type: 'sawtooth', s: .01, vib: [w, f * .07] })); })); });
loop('insects', 3.2, .05, 1, () => { for (let k = 0; k < 4; k++) { const f = 3400 + k * 430 + RR(-60, 60), gap = .32 + k * .17; for (let a = k * .1; a < 5; a += gap) for (let j = 0; j < 3; j++) tone(f, f * .99, .032, .24 / (1 + k * .5), { at: a + j * .044, a: .008 }); } shake(27, .7, () => tone(5100, 5100, 5, .06, { s: .01 })); });
loop('cicada', 3, .03, 1, () => { shake(43, .9, () => shake(.7, .7, () => { hiss(5600, 5600, 5, .6, { q: 6, s: .01 }); hiss(4300, 4300, 5, .3, { q: 8, s: .01 }); })); });
loop('wind_low', 5, .14, 1, () => { [[170, .37, 60], [260, .23, 110], [120, .6, 40]].forEach(([f, w, d]) => shake(w, .6, () => hiss(f, f, 8, .8, { q: 1.1, s: .01, vib: [w * 1.7, d] }))); });
loop('wind_high', 5, .1, 1, () => { shake(.4, .5, () => { hiss(1000, 1000, 8, .5, { q: 1.2, s: .01, vib: [.31, 380] }); hiss(2500, 2500, 8, .3, { q: .7, s: .01, vib: [.53, 600] }); }); });
loop('wind_whistle', 5, .07, 1, () => { shake(.6, .8, () => { hiss(760, 760, 8, .6, { q: 26, s: .01, vib: [.43, 150] }); hiss(1180, 1180, 8, .3, { q: 30, s: .01, vib: [.29, 210] }); }); });
loop('dust', 4, .16, 1, () => { hiss(420, 420, 7, .8, { q: .5, s: .01, vib: [.5, 170] }); shake(.8, .6, () => hiss(4200, 4200, 7, .35, { q: .5, s: .01 })); scatter(120, 6, a => hiss(RR(3500, 8000), 4000, .01, RR(.1, .4), { at: a })); });
loop('rain', 3, .12, 1, () => { hiss(5200, 5200, 5, .5, { q: .3, s: .01 }); hiss(1300, 1300, 5, .22, { q: .5, s: .01 }); scatter(160, 4, a => hiss(RR(2200, 7000), 2500, .012, RR(.1, .5), { at: a })); });
loop('rain_metal', 3, .15, 1, () => { scatter(300, 4, a => { const f = RR(420, 1500); tone(f, f * .93, RR(.02, .06), RR(.06, .4), { at: a, a: .001 }); if (R() < .35) hiss(RR(2500, 5000), 2500, .008, .3, { at: a }); }); hiss(900, 900, 5, .16, { q: .4, s: .01 }); });
loop('rain_roof', 3, .1, 1, () => { scatter(220, 4, a => hiss(RR(280, 900), 260, RR(.012, .03), RR(.1, .7), { at: a, q: 1.5 })); hiss(600, 600, 5, .2, { q: .5, s: .01 }); });
loop('hum', 2, .07, 4, () => { [100, 200, 300, 500].forEach((f, i) => tone(f, f, 4, .5 / (1 + i), { s: .01, type: i ? 'sine' : 'triangle' })); hiss(900, 900, 4, .03, { s: .01 }); });
// the air of each country: what you hear when nothing happens
for (const [n, f, v] of [['flat', 300, .09], ['snowhush', 900, .08], ['hollow', 380, .1], ['glassy', 1500, .07], ['branches', 2600, .09], ['marsh', 700, .1], ['panels', 1000, .09], ['creaks', 800, .09]]) loop(n, 4, v, 40, () => shake(.5, .4, () => hiss(f, f, 6, .5, { q: .7, s: .01 })));
loop('machine', 2, .12, 5, () => { for (let i = 0; i < 8; i++) { ring(i % 2 ? 260 : 210, 'plate', .12, .3, { at: i * .5 }); hiss(900, 500, .2, .4, { at: i * .5 + .2, a: .06 }); } [90, 180].forEach(f => tone(f, f, 4, .3, { type: 'sawtooth', s: .01 })); });
loop('conveyor', 1.5, .1, 4, () => { for (let i = 0; i < 20; i++) ring(RR(500, 620), 'wood', .04, .4, { at: i * .125 }); hiss(500, 500, 3, .3, { q: .8, s: .01 }); tone(75, 75, 3, .4, { type: 'sawtooth', s: .01 }); });
loop('motor', 1.4, .1, 4, () => { [150, 301, 604, 1210].forEach((f, i) => tone(f, f, 3, .4 / (1 + i * .7), { type: 'sawtooth', s: .01, vib: [9, f * .004] })); hiss(2600, 2600, 3, .08, { q: 2, s: .01 }); });
loop('winch', 1.2, .14, 5, () => { for (let i = 0; i < 24; i++) { ring(RR(1300, 1500), 'bar', .025, .4, { at: i * .1 }); } [118, 239].forEach(f => tone(f, f, 3, .4, { type: 'sawtooth', s: .01, vib: [10, 4] })); });
loop('alarm', 1.6, .2, 22, () => { for (let i = 0; i < 4; i++) { tone(820, 1240, .36, .4, { type: 'square', at: i * .8, a: .01, s: .02 }); tone(1240, 820, .36, .4, { type: 'square', at: i * .8 + .4, a: .01, s: .02 }); } });
loop('drone', 1.4, .13, 6, () => { [[212, 1], [219, .8], [424, .4], [641, .25]].forEach(([f, v]) => tone(f, f, 3, v * .4, { type: 'sawtooth', s: .01, vib: [6, 3] })); hiss(1900, 1900, 3, .3, { q: .8, s: .01 }); });
loop('horn_hold', .8, .3, 25, () => pass('lowpass', 2600, .7, () => drive(3, () => { [392, 311].forEach(f => tone(f, f, 2, .4, { type: 'sawtooth', s: .01 })); })));
loop('snoring', 2.6, .1, 3, () => { [0, 2.6].forEach(a => { shake(31, .9, () => hiss(340, 480, .9, .8, { at: a, q: 3, a: .5 }), 'triangle'); hiss(1600, 900, .8, .2, { at: a + 1.3, a: .25, q: 2 }); }); });
loop('static', 4, .12, 1, () => { hiss(2300, 2300, 7, .5, { q: .35, s: .01 }); shake(3.1, .35, () => hiss(1100, 1100, 7, .3, { q: .8, s: .01 })); scatter(60, 6, a => hiss(RR(1500, 5000), 1500, RR(.004, .02), RR(.3, 1), { at: a })); });
loop('crackle', 3, .12, 1, () => drive(3, () => scatter(90, 5, a => hiss(RR(900, 5000), 900, RR(.004, .05), RR(.3, 1), { at: a, q: .6 }))));
// two things rubbing: speed is the pitch, weight the level
loop('mob_roll', 1.4, .2, 7, () => { for (let i = 0; i < 7; i++) { tone(92, 48, .13, .9, { at: i * .4 }); ring(RR(260, 330), 'wood', .06, .4, { at: i * .4 + .13 }); } hiss(420, 420, 3, .5, { q: .6, s: .01 }); }); loop('rotor', 1, .12, 5, () => { shake(17, .8, () => hiss(620, 620, 3, .9, { q: .6, s: .01 })); tone(136, 136, 3, .3, { type: 'sawtooth', s: .01 }); });
loop('scraping', 1.4, .2, 7, () => drive(3, () => { shake(46, .6, () => { hiss(2100, 2100, 3, .6, { q: 6, s: .01, vib: [6, 320] }); hiss(3200, 3200, 3, .35, { q: 9, s: .01, vib: [4, 300] }); }, 'sawtooth'); tone(290, 290, 3, .15, { type: 'sawtooth', s: .01, vib: [5, 26] }); }));
loop('pumping', 1.4, .12, 2.5, () => { for (let i = 0; i < 5; i++) { hiss(700, 1700, .3, .6, { at: i * .7, q: 1.4, a: .1 }); hiss(1500, 600, .3, .4, { at: i * .7 + .34, q: 1, a: .08 }); tone(120, 74, .07, .6, { at: i * .7 + .62 }); } });
loop('ringing', 1, .17, 8, () => { for (let i = 0; i < 44; i++) ring(i % 2 ? 1760 : 1660, 'bar', .09, .35, { at: i * .05 }); });
loop('ratcheting', .8, .13, 3, () => { for (let i = 0; i < 32; i++) { ring(RR(900, 1050), 'bar', .03, .5, { at: i * .0667 }); hiss(2200, 1400, .01, .4, { at: i * .0667 }); } });
loop('fan_belt', 1, .13, 6, () => { shake(19, .5, () => { tone(1840, 1840, 3, .4, { type: 'sawtooth', s: .01, vib: [19, 70] }); hiss(3600, 3600, 3, .4, { q: 5, s: .01 }); }); });
loop('drag_metal', 1.6, .15, 4, () => drive(2, () => { shake(31, .5, () => { hiss(1500, 1500, 3, .6, { q: 5, s: .01, vib: [7, 260] }); hiss(2650, 2650, 3, .4, { q: 8, s: .01, vib: [5, 300] }); }, 'triangle'); hiss(420, 420, 3, .4, { q: .7, s: .01 }); scatter(16, 2.4, a => ring(RR(700, 1500), 'tin', .04, RR(.05, .2), { at: a })); }));
loop('drag_wood', 1.6, .12, 3, () => { shake(23, .5, () => { hiss(620, 620, 3, .8, { q: 1.6, s: .01, vib: [6, 120] }); hiss(1500, 1500, 3, .25, { q: 1, s: .01 }); }, 'triangle'); scatter(14, 2.4, a => ring(RR(190, 330), 'wood', .04, RR(.1, .3), { at: a })); });
loop('drag_soft', 1.6, .08, 2, () => { shake(7, .5, () => { hiss(520, 520, 3, .8, { q: .6, s: .01 }); hiss(1700, 1700, 3, .25, { q: .6, s: .01, vib: [4, 300] }); }); });
loop('rattle', 1.3, .13, 4, () => { for (let i = 0; i < 26; i++) { const a = i * .1 + RR(0, .035); ring(RR(480, 640), 'tin', .035, RR(.15, .5), { at: a }); if (i % 3 === 0) ring(RR(1700, 2500), 'bar', .03, .25, { at: a + .03 }); hiss(2400, 1300, .008, .5, { at: a }); } });
loop('gas_jet', 1.4, .3, 16, () => drive(2, () => { hiss(2700, 2700, 3, .8, { q: .4, s: .01 }); hiss(900, 900, 3, .6, { q: .7, s: .01, vib: [11, 120] }); shake(37, .3, () => hiss(5200, 5200, 3, .4, { q: 1.2, s: .01 })); }));
loop('leak_drip', 1.6, .07, 1.8, () => { for (let i = 0; i < 9; i++) tone(RR(520, 760), RR(1200, 1700), .045, RR(.4, .9), { at: i * .355 + RR(0, .05), a: .004 }); hiss(1900, 1900, 3, .06, { q: .8, s: .01 }); });
// tyres: what they roll on is a mix, a naked hub is a cry for help
track('t_road', 2, .12, () => { hiss(620, 620, 4, .8, { q: .8, s: .01 }); hiss(180, 180, 4, .5, { q: 1, s: .01 }); shake(26, .3, () => hiss(1500, 1500, 4, .2, { q: 1, s: .01 })); });
track('t_sand', 2, .12, () => { hiss(380, 380, 4, .9, { q: .5, s: .01 }); shake(7, .4, () => hiss(1900, 1900, 4, .25, { q: .5, s: .01 })); });
track('t_gravel', 2, .15, () => { scatter(230, 3.4, a => { hiss(RR(900, 4200), 900, RR(.008, .03), RR(.2, 1), { at: a, q: 1.6 }); }); hiss(420, 420, 4, .35, { q: .7, s: .01 }); });
track('t_wet', 2, .13, () => { hiss(3300, 3300, 4, .7, { q: .4, s: .01 }); hiss(1200, 1200, 4, .3, { q: .7, s: .01, vib: [5, 300] }); scatter(60, 3, a => tone(RR(600, 1300), RR(1200, 2200), .02, .07, { at: a })); });
track('t_hub', 1.2, .22, () => drive(3, () => { shake(17, .6, () => { hiss(2600, 2600, 3, .6, { q: 7, s: .01, vib: [6, 200] }); hiss(3900, 3900, 3, .4, { q: 9, s: .01, vib: [9, 260] }); tone(340, 340, 3, .2, { type: 'sawtooth', s: .01, vib: [17, 30] }); }, 'sawtooth'); scatter(12, 2.4, a => ring(RR(500, 900), 'plate', .08, .3, { at: a })); }));
track('t_skid', 1, .19, () => { [[840, 1], [1130, .6], [1690, .4]].forEach(([f, v]) => tone(f, f, 2.4, v * .3, { type: 'sawtooth', s: .01, vib: [23, f * .035] })); hiss(1500, 1500, 2.4, .4, { q: 1.2, s: .01 }); });
track('t_lumps', 1, .18, () => { for (let i = 0; i < 8; i++) { tone(105, 50, .12, .9, { at: i * .25 }); hiss(500, 260, .08, .4, { at: i * .25 }); } });
const TYRE = ['road', 'sand', 'gravel', 'wet', 'hub', 'skid', 'lumps'];
LOOP.tyre = { reach: 4, parts: TYRE.map(k => 't_' + k), mix(s, g, r) { for (let i = 0; i < 7; i++) { g[i] = s[TYRE[i]] || 0; r[i] = clamp(s.pitch, .4, 2); } r[5] = lerp(.9, 1.12, clamp(s.skid || 0)); r[6] = clamp(s.pitch * 1.3, .3, 3); return lerp(900, 14000, clamp(s.load ?? .6)); } };
for (const k of TYRE) LOOP['tyre_' + k] = { reach: 4, parts: ['t_' + k], mix(s, g, r) { g[0] = 1; r[0] = clamp(s.pitch, .3, 2.5); return s.load === undefined ? 14000 : lerp(900, 14000, s.load); } };

/* ---------- engines: every bang is placed by hand on a circle, at a low and a high speed, pulling and coasting ----------
   turns: crank turns per circle, hits [place, strength], body [Hz, seconds, level, only under load], idle/top in rpm */
const even = (n, amps, off = [0]) => Array.from({ length: n }, (_, i) => [i / n + off[i % off.length], amps[i % amps.length]]);
export const ENGINE = {
  two: { turns: 1, hits: [[0, 1], [.47, .86]], idle: 1100, top: 6800, lo: 1500, hi: 5200, jit: .02, slop: .5, air: .5, air_: 3200, push: .25, body: [[120, .014, .8], [330, .018, 1], [760, .009, .7], [1650, .005, .5, 1]] },
  four: { turns: 2, hits: even(4, [1, .9, 1.05, .94]), idle: 850, top: 6000, lo: 1200, hi: 4400, jit: .006, slop: .16, air: .22, air_: 1800, push: .8, tick: .1, body: [[64, .04, .8], [131, .035, 1], [246, .018, .5], [540, .008, .45, 1], [980, .005, .4, 1], [1850, .003, .25, 1]] },
  eight: { turns: 2, hits: even(8, [1, .62, .95, .5, 1.08, .7, .86, .55], [0, .013, -.008, .016, 0, -.01, .012, -.014]), idle: 650, top: 5200, lo: 900, hi: 3600, jit: .005, slop: .2, air: .3, air_: 1300, push: 1.1, tick: .06, body: [[46, .055, 1], [87, .05, 1], [168, .026, .55], [410, .012, .5, 1], [890, .006, .4, 1], [1600, .003, .2, 1]] },
  diesel: { turns: 2, hits: even(4, [1, .88, .97, .9], [0, .006]), idle: 620, top: 3400, lo: 850, hi: 2500, jit: .008, slop: .2, air: .3, air_: 1000, push: 1, clat: [2100, .0032, .85], body: [[41, .06, 1], [92, .04, .8], [205, .018, .45], [620, .006, .3]] },
  bio: { turns: 2, hits: [[0, 1], [.53, .74]], idle: 480, top: 2900, lo: 760, hi: 2200, jit: .045, slop: .8, air: .35, air_: 900, push: .9, clat: [1250, .006, .5], fry: .5, body: [[56, .05, 1], [148, .045, .8], [340, .022, .6]] },
  rotary: { turns: 6, hits: even(12, [1, .94, .6, .42, .95, 1, .5, .55, .9, .7, 1.05, .45]), idle: 1000, top: 9000, lo: 1700, hi: 6600, jit: .003, slop: .12, air: .4, air_: 2600, push: .3, whine: [[8, .05]], body: [[205, .012, 1], [430, .012, .85], [930, .007, .7], [2050, .004, .5, 1]] },
  mower: { turns: 2, hits: [[0, 1]], idle: 1300, top: 3900, lo: 1700, hi: 3300, jit: .02, slop: .3, air: .3, air_: 1500, push: .5, clat: [3100, .005, .4], tick: .25, body: [[86, .03, .8], [262, .02, 1], [655, .012, .7], [1290, .007, .5]] },
  electric: { idle: 300, top: 11000, lo: 1500, hi: 6200, volts: true },
};
function motor(E, rpm, load, sick, r) {
  const dt = 1 / RATE; if (E.volts) {                                // no bangs at all: magnets singing in chords that follow the wheel
    const rev = rpm / 60, K = round(1.2 * rev), N = round(K / rev * RATE), b = new Float32Array(N), w = TAU * K / N, L = [[2, .5], [6, .34], [12, .3 + load * .3], [18, .16 * load], [24, .12 + .2 * load], [48, .07 * load]];
    for (let i = 0; i < N; i++) { const a = w * i, flut = .25 * sin(a * 2) + .1 * sin(a * 3); let v = 0; for (const [m, g] of L) v += g * sin(a * m + flut * m * .06); v += (.07 + sick * .5) * white[(i * 3) % white.length] * (.5 + .5 * sin(a * 6)); if (sick) v *= .55 + .45 * Math.sign(sin(a) + .3); b[i] = v; } return b;
  }
  const P = RATE * 60 / rpm * E.turns, K = max(3, round(RATE * 1.25 / P)), N = round(P * K), b = new Float32Array(N), n = (RATE * .19) | 0, kern = new Float32Array(n), air = new Float32Array(n), k1 = 1 - exp(-TAU * E.air_ * lerp(.6, 1.6, load) * dt); let lp = 0, lp2 = 0;
  for (const [f, d, g, hot] of E.body) { const w = TAU * f * dt, k = -dt / (d * lerp(.8, 1.15, load)), v = g * (hot ? load : 1); for (let i = 0; i < n; i++) kern[i] += v * exp(i * k) * sin(w * i); }
  for (let i = 0; i < n; i++) { const t = i * dt; kern[i] += E.push * (t / .0035) * exp(1 - t / .0035) * .9; lp += k1 * (white[i + 900] - lp); lp2 += k1 * .25 * (lp - lp2); air[i] = (lp - lp2) * exp(-t / lerp(.012, .022, load)) * E.air * lerp(.7, 2.6, load); }
  const add = (at, a, spice) => { let j = floor(at) % N; if (j < 0) j += N; const roll = floor(r() * 9000), cw = E.clat && TAU * E.clat[0] * RR2(r, .86, 1.16) * dt; for (let i = 0; i < n; i++) { let v = kern[i] * a + air[i] * a * (white[(i + roll) % white.length] * .8 + .6); if (cw && i < 700) v += spice * E.clat[2] * exp(-i * dt / E.clat[1]) * sin(cw * i); b[j] += v; if (++j >= N) j = 0; } };
  for (let c = 0; c < K; c++) for (const [ph, amp] of E.hits) { let a = amp * (1 + (r() - .5) * E.slop); const at = (c + ph + (r() - .5) * E.jit * (1 + sick * 3)) * P; if (sick && r() < .36) a *= .08; else if (sick && r() < .2) a *= 1.7; add(at, a, a * lerp(.7, 1.1, load)); if (E.tick) { let j = (floor(at + P * .06) % N + N) % N; for (let i = 0; i < 90; i++) { b[j] += E.tick * exp(-i / 14) * sin(TAU * 4300 * i * dt); if (++j >= N) j = 0; } } }
  for (const [m, g] of E.whine || []) { const cyc = round(m * rpm / 60 * N * dt); for (let i = 0; i < N; i++) b[i] += g * sin(TAU * cyc * i / N); }
  if (E.fry) for (let q = 0; q < N / 260; q++) { let j = floor(r() * N); const g = r() ** 2 * E.fry, d = 6 + r() * 40; for (let i = 0; i < 160; i++) { b[j] += g * exp(-i / d) * white[(i * 7 + q * 31) % white.length]; if (++j >= N) j = 0; } }
  let mean = 0, s = 0; for (const x of b) mean += x / N; for (const x of b) s += (x - mean) ** 2; const hard = lerp(.75, 1.5, load) * .62 / (Math.sqrt(s / N) || 1); for (let i = 0; i < N; i++) b[i] = Math.tanh((b[i] - mean) * hard); return b;
}
// Recorded engines know the speed they were taped at: at = [low, high, and for some a third one near the top].
Object.assign(TAPES, { '@four.top': TAPES['@rotary.hi'], '@dust': TAPES['@wind_high'], '@flat': TAPES['@wind_low'], '@snowhush': TAPES['@wind_high'], '@hollow': TAPES['@wind_whistle'], '@glassy': TAPES['@wind_whistle'], '@creaks': TAPES['@panels'], mob_wake: TAPES.zombie_growl, paver_thump: TAPES.bottom_out, re_cloth: TAPES.cloth });
for (const [k, E] of Object.entries(ENGINE)) {
  const T1 = TAPES[`@${k}.lo`], T2 = TAPES[`@${k}.hi`], T3 = TAPES[`@${k}.top`], at = E.at = T1 && T2 ? [T1.rpm, T2.rpm] : [E.lo, E.hi]; if (T1 && T3) at.push(T3.rpm);
  const keys = ['lo.off', 'lo.on', 'hi.off', 'hi.on', 'sick'].map(s => `${k}.${s}`); keys.forEach((key, i) => { TRACK[key] = { loud: [.13, .16, .13, .18, .16][i], tape: T1 && T2 && `@${k}.${i === 2 || i === 3 ? 'hi' : 'lo'}`, on: i === 1 || i === 3, sick: i === 4 && E, raw: r => motor(E, i === 2 || i === 3 ? at[1] : at[0], i === 4 ? .7 : i % 2, i === 4 ? 1 : 0, r) }; });
  if (at[2]) TRACK[k + '.top'] = { loud: .16, tape: `@${k}.top`, raw: r => motor(E, at[2], 1, 0, r) };
  LOOP['engine_' + k] = { reach: 5, engine: E, parts: at[2] ? [...keys, 'rod', k + '.top'] : [...keys, 'rod'], mix(s, g, r) {
    // pitch 1 is idling, 2.6 is screaming; rpm (or rev 0..1 between idle and top) is exact and wins
    const rpm = clamp(s.rpm ?? (s.rev !== undefined ? lerp(E.idle, E.top, s.rev) : E.idle * (E.top / E.idle) ** ((s.pitch - 1) / 1.6)), E.idle * .35, E.top * 1.15), hi = clamp(Math.log(rpm / at[0]) / Math.log(at[1] / at[0])), top = at[2] ? clamp(Math.log(rpm / at[1]) / Math.log(at[2] / at[1])) : 0, on = clamp(s.load ?? .4), sick = clamp(s.miss || s.misfire || 0), wear = clamp(s.wear || s.damage || 0), ok = cos(sick * PI / 2 * .94);
    const a = cos(hi * PI / 2) * ok, b = sin(hi * PI / 2) * cos(top * PI / 2) * ok, c = cos(on * PI / 2), d = sin(on * PI / 2); g[0] = a * c; g[1] = a * d; g[2] = b * c; g[3] = b * d; g[4] = sin(sick * PI / 2 * .94); g[5] = wear * .7 * (.4 + .6 * on); r[0] = r[1] = rpm / at[0]; r[2] = r[3] = rpm / at[1]; r[4] = rpm / at[0] * (1 - sick * .06); r[5] = rpm / 1500; if (at[2]) { g[6] = sin(top * PI / 2) * ok * lerp(.7, 1, on); r[6] = rpm / at[2]; }
    const v = lerp(.5, 1.15, on) * lerp(.75, 1.1, clamp(rpm / E.top)); for (let i = 0; i < g.length; i++) g[i] *= v; return s.open ? 14000 : lerp(E.volts ? 5000 : 1500, E.volts ? 12000 : 7500, on * .6 + clamp(rpm / E.top) * .4);
  } };
}
track('rod', 1.28, .15, () => { for (let i = 0; i < 40; i++) { ring(RR(820, 900), 'bar', .03, i % 2 ? .35 : .7, { at: i * .08 }); hiss(2400, 1800, .008, .4, { at: i * .08 }); if (i % 5 === 2) ring(RR(400, 480), 'tin', .05, .3, { at: i * .08 + .03 }); } });

/* ================================ names ================================ */
const ALIAS = { handbrake_on: 'lever', handbrake_off: 'gear', bench_in: 'cloth', clocks_jangle: 'bell', heart_kick: 'body_thud', mugs_break: 'glass_break', globe_bonk: 'plastic', mob_slam: 'mob_thump_car', paint_step: 'step_mud', water_hit: 'splash', door_open: 'latch', door_shut: 'slam', hood_open: 'hood', hood_shut: 'slam', trunk_open: 'latch', trunk_shut: 'slam', bolt_on: 'ratchet', rope_tie: 'glove_slip', rope_taut: 'wood_creak', rope_snap: 'bolt_pop', tape_pull: 'card_rip', tape_rip: 'card_rip', belt_click: 'buckle', belt_off: 'latch', metal_dent: 'tin_dent', metal_crunch: 'crash_small', panel_slap: 'slam', latch_break: 'bolt_pop', part_loose: 'bolt_pop', body_hit: 'body_thud', axle_crack: 'metal_tear', stay_slip: 'tin_creak', rim_bend: 'metal_groan', barrier_up: 'servo', barrier_motor: 'servo', clocks_ring: 'bell', fork_whirr: 'servo', grab_close: 'clank', grab_open: 'servo', halt_munch: 'eat', hoist_move: 'winch', liner_wake: 'ignite', nozzle_hang: 'clank', nozzle_take: 'latch', palm_press: 'click', paver_answer: 'horn_big', pencil: 'scrub', plate_flip: 'tin', reel_jackpot: 'coins', reel_spin: 'wrench', reel_stop: 'clank', salvage: 'metal_tear', slip_print: 'printer', token_clunk: 'coin', trader_deal: 'good', vend_thump: 'thud', vend_drop: 'tin', vend_whirr: 'servo', paint_dip: 'squish', paint_spill: 'splash', paint_squelch: 'squish', tyre_bounce: 'bounce', tyre_hum: 'rubber', wheel_click: 'click', grumble: 'belly', sneeze: 'cough', cables_purr: 'hum', cables_writhe: 'scrape', balloon_pop: 'snap', hatch_pop: 'lid_open', hatch_flap: 'lid_shut', hatch_thump: 'lid_shut', hoist: 'winch', drum_boom: 'thud', belt_run: 'conveyor', wash_start: 'splash', wash_end: 'drip', strap_ratchet: 'strap', coin_refused: 'bad', count: 'beep', hello: 'robot_yes', happy: 'robot_yes', huh: 'robot_what', hurry: 'robot_alarm', sad: 'robot_sad', bye: 'robot_talk', wow: 'robot_yes', ow: 'oof', part_rip: 'metal_tear', part_off: 'unbolt', part_on: 'bolt', suspension_thump: 'suspension', mirror_flop: 'tin_creak', strap_snap: 'snap', creak: 'metal_groan', bend: 'metal_groan', pfft: 'steam_puff', parp: 'fart', windup: 'swing', tyre_bang: 'puncture', jar_light: 'ignite', toss: 'swing', pry: 'metal_groan', pee: 'pee_ground', peeing: 'pee_ground', poop: 'plop', door: 'door_close', slam: 'door_close', trunk: 'hood', boot: 'hood', bonnet: 'hood', honk: 'horn', bark: 'horn_goose', repair: 'good', fixed: 'good', success: 'good', fail: 'bad', error: 'bad', deny: 'robot_no', buy: 'coins', sell: 'coins', money: 'coins', pay: 'coins', pickup: 'grab', take: 'grab', put: 'place', attach: 'bolt', mount: 'bolt', fit: 'bolt', detach: 'unbolt', unmount: 'unbolt', remove: 'unbolt', ratchet: 'wrench', spanner: 'wrench', nail: 'hammer', weld: 'zap', shock: 'zap', electric: 'spark', short: 'spark', bang: 'backfire', pop: 'backfire', boom: 'explosion', blast: 'explosion', groan: 'zombie_groan', moan: 'zombie_groan', growl: 'zombie_growl', snarl: 'zombie_growl', scream: 'zombie_scream', roar: 'zombie_scream', shriek: 'zombie_scream', whoosh: 'swing', whip: 'swing', slap: 'smack', bonk: 'punch', honk_big: 'horn_big', chirp: 'robot_talk', talk: 'robot_talk', vending: 'servo', button: 'click', switch: 'click', toggle: 'click', tick: 'click', knob: 'click', key: 'latch', lock: 'latch', cap: 'screw', lid: 'screw', shatter: 'glass_break', tear: 'cloth', sponge: 'scrub', wash: 'scrub', brush: 'scrub', soap: 'scrub', rub: 'polish', wax: 'polish', buff: 'polish', grind: 'grinder', paint: 'spray', aerosol: 'spray', jet: 'hose', washer: 'hose', tap: 'pour', refuel: 'pour', fill: 'pour', drain: 'pour', smoke: 'steam', burn: 'fire', flame: 'fire', campfire: 'fire', buzz: 'hum', neon: 'hum', transformer: 'hum', fridge: 'hum', skid: 'tyre_skid', screech: 'tyre_skid', drift: 'tyre_skid', roll: 'tyre_road', tires: 'tyre', tyres: 'tyre', tire: 'tyre', wheel: 'tyre', wheels: 'tyre', siren: 'alarm', step: 'step_road', footstep: 'step_road', footsteps: 'step_road', lightning: 'thunder', stomach: 'belly', chew: 'eat', sip: 'drink' };
const HUMS = { duststorm: 'dust', bell: 'ringing', belt_creak: 'fan_belt', hail: 'rain_metal', scrape: 'scraping', drag: 'drag_metal', cables_writhe: 'scraping', clocks_ring: 'ringing', reel_spin: 'ratcheting', fork_whirr: 'motor', barrier_motor: 'motor', belt: 'fan_belt', horn: 'horn_hold', pump: 'pumping', pump_flow: 'pumping', knock: 'rattle', starter: 'ratcheting' };          // the same names, asked for as something that keeps going
const GUESS = [[/glass.*(break|smash|shatter)|(break|smash|shatter).*glass|shatter/, 'glass_break'], [/glass|bottle|jar|window|windscreen|bulb|mirror/, 'glass'], [/crash.*(big|large|huge|heavy)|(big|large|huge|heavy).*crash|wreck/, 'crash_big'], [/crash.*(small|light)|(small|light).*crash|dent|bump/, 'crash_small'], [/crash|collid|impact/, 'crash'], [/hub|rim\b/, 'tyre_hub'], [/door|gate|hatch|shutter/, 'door_close'], [/horn|honk|toot/, 'horn'], [/zombie|undead|ghoul|mob|monster/, 'zombie_groan'], [/robot|bot\b|android|kiosk|drone/, 'robot_talk'], [/thunder/, 'thunder'], [/rain/, 'rain'], [/wind|gust/, 'wind_low'], [/step|foot|walk/, 'step_road'], [/splash|puddle|spill/, 'splash'], [/drip|drop\b.*(water|oil)/, 'drip'], [/pour|water|fluid|liquid|petrol|fuel|oil/, 'pour'], [/pour|water|fluid|liquid|petrol|fuel|oil/, 'glug'], [/beep|bip|blip|ping|scan|radar/, 'beep'], [/coin|cash|money|price/, 'coin'], [/wrench|bolt|nut|screw|ratchet|spanner/, 'wrench'], [/wood|plank|crate|log|box|timber/, 'wood'], [/tin|can\b|foil|bucket/, 'tin'], [/metal|steel|iron|pipe|scrap|clank|clink/, 'clank'], [/chain|rattle|keys/, 'chain'], [/plastic|cone|toy/, 'plastic'], [/rubber|boing|spring/, 'bounce'], [/stone|rock|brick|gravel/, 'stone'], [/paper|card|map|page|note/, 'paper'], [/cloth|rag|tape|strap|belt/, 'cloth'], [/spark|electr|volt|zap|arc/, 'spark'], [/fire|flame|burn/, 'fire'], [/steam|gas|air|hiss|leak/, 'steam'], [/hit|hurt|punch|slam|smack|thwack/, 'punch'], [/swing|swoosh|whoosh|throw/, 'swing'], [/break|snap|crack/, 'snap'], [/bell|chime|ding/, 'bell'], [/servo|arm|crane|lift/, 'servo'], [/click|tick|button|switch/, 'click'], [/eat|bite|chew|crunch/, 'eat'], [/drink|gulp|swallow/, 'drink'], [/squish|mud|goo|slime|meat/, 'squish'], [/fly|flies|insect|bug|cricket/, 'flies'], [/thud|fall|land|drop|body/, 'thud'], [/motor|machine|fan|generator/, 'motor'], [/alarm|warning|siren/, 'robot_alarm'], [/good|done|ok\b|win|yes/, 'good'], [/bad|no\b|fail|wrong/, 'bad']];
const ENG = [[/two|stroke|moped|scoot/, 'two'], [/chip|bio|fat|fry|veg/, 'bio'], [/diesel|tractor|truck|bus/, 'diesel'], [/electr|volt|ev\b|battery/, 'electric'], [/rotary|triangle|spin/, 'rotary'], [/mow|single|lawn|one|mono/, 'mower'], [/eight|v8|v6|six|v12|big/, 'eight']], heard = new Map();
export const engineKind = s => ENG.find(([r]) => r.test(String(s).toLowerCase()))?.[1] || 'four';
const words = n => String(n).replace(/([a-z])([A-Z])/g, '$1_$2').toLowerCase().replace(/[^a-z0-9]+/g, '_');
function find(name, looping = false) {                                // whatever another module calls it, something fitting must come out
  const key = (looping ? '~' : '') + name; if (heard.has(key)) return heard.get(key); const has = n => looping ? LOOP[n] : SHOT[n] || LOOP[n], n = words(name), parts = n.split('_'); let out = null;
  if (looping && LOOP[HUMS[n]] && !LOOP[n]) out = HUMS[n];
  if (looping && (/engine/.test(n) || ENGINE[n])) out = 'engine_' + (ENGINE[n] ? n : ENGINE[parts[1]] ? parts[1] : engineKind(n));
  out ||= has(n) ? n : has(ALIAS[n]) ? ALIAS[n] : null; if (!out && parts[0] === 'step') out = 'step_road';
  if (!out && /^(tyre|tire|wheel)/.test(n)) out = parts.map(p => 'tyre_' + p).find(p => LOOP[p]) || (looping ? 'tyre' : 'rubber');
  if (!out) for (const p of [parts.slice(1).join('_'), parts.slice(0, -1).join('_'), ...parts]) { if (!p) continue; if (has(p)) { out = p; break; } if (has(ALIAS[p])) { out = ALIAS[p]; break; } }
  if (!out) for (const [r, to] of GUESS) if (r.test(n.replace(/_/g, ' ')) && has(to)) { out = to; break; }
  const known = !!out; out ||= looping ? 'hum' : 'knock'; const e = { name: out, tilt: known ? 1 : .8 + hash(n.length, n.charCodeAt(0), n.charCodeAt(n.length - 1)) * .5, known }; heard.set(key, e); return e;
}

/* ================================ the kitchen: sounds become buffers ================================ */
const bank = new Map(), cooking = new Map(); let live = null;         // live: the AudioContext you actually hear
const soft = x => { const y = abs(x); return y < .7 ? x : Math.sign(x) * (.7 + .28 * Math.tanh((y - .7) / .28)); };
function level(a, from, to, loud) {                                   // loudest 50 ms at `loud`, peaks rounded off, never clipped
  let top = 1e-6, s = 0; const w = min(1600, to - from); for (let i = from; i < to; i++) { s += a[i] * a[i]; if (i - from >= w) s -= a[i - w] * a[i - w]; if (i - from >= w - 1) top = max(top, s / w); }
  const k = loud / Math.sqrt(top); for (let i = from; i < to; i++) a[i] = soft(a[i] * k); const f = min(200, (to - from) >> 3); for (let i = 0; i < f; i++) a[to - 1 - i] *= i / f;
}
function string() { const n = round(RATE * 1.4), a = new Float32Array(n), p = round(RATE / 147), r = rng(5), l = Float32Array.from({ length: p }, () => r() * 2 - 1); let j = 0; for (let k = 0; k < 2; k++) for (let i = 1; i < p; i++) l[i] = (l[i] + l[i - 1]) / 2; const mid = l.reduce((a, b) => a + b, 0) / p; for (let i = 0; i < p; i++) l[i] -= mid; for (let i = 0; i < n; i++) { const m = (j + 1) % p; a[i] = l[j]; l[j] = (l[j] + l[m]) * .5 * .9965; j = m; } return a; }
// A tape is an MP3: a short 4 kHz blip, a pause, the sound. Decoders disagree about where an MP3 starts, the blip does not.
const BLIP = Float32Array.from({ length: 160 }, (_, i) => (.5 - .5 * cos(TAU * i / 159)) * sin(TAU * 4000 / RATE * (i - 80)));
async function unroll(t, d) {
  const s = atob(t.b), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); const x = (await new OfflineAudioContext(1, 1, RATE).decodeAudioData(u.buffer)).getChannelData(0);
  let best = 0, off = -1; for (let i = 0; i < 2750; i++) { let c = 0; for (let j = 0; j < 160; j++) c += x[i + j] * BLIP[j]; if (c > best) { best = c; off = i; } } if (best < 20) throw new Error('no blip');
  if (!t.size) return x.slice(off + 2000, off + 2000 + round(t.n * (t.len + .03) * RATE)); let a = x.slice(off + 3600, off + 3600 + t.size); for (let i = 0; i < 600; i++) a[i] += (x[off + 3600 + t.size + i] - a[i]) * (1 - i / 600);
  if (d.on) { let e = 0; for (const v of a) e += v * v; const k = .5 / Math.sqrt(e / a.length || 1); for (let i = 0; i < a.length; i++) a[i] = Math.tanh(a[i] * k); }            // under load: the same engine, pushed harder
  if (d.sick) { const E = d.sick, r = rng(41), n = max(2, round(1.6 * RATE / a.length)), b = new Float32Array(a.length * n), slot = RATE * 60 / t.rpm * E.turns / E.hits.length, m = round(b.length / slot), k = Array.from({ length: m }, () => r() < .3 ? .1 : r() < .2 ? 1.5 : 1); let g = 1; for (let i = 0; i < b.length; i++) { g += .02 * (k[floor(i / b.length * m)] - g); b[i] = a[i % a.length] * g; } for (let i = 0; i < 400; i++) b[b.length - 400 + i] *= 1 + (k[0] / g - 1) * i / 400; a = b; }   // some bangs do not happen
  return a;
}
let worker = null, jobs = new Map(), job = 0; function vastly(k, seed, x) {       // in a worker; where none may start, right here
  const here = () => RAW[k](dice(seed), x); if (worker === null) try { worker = new Worker(URL.createObjectURL(new Blob([BIGCODE], { type: 'text/javascript' }))); worker.onmessage = e => { jobs.get(e.data.id)?.ok(e.data.a); jobs.delete(e.data.id); }; worker.onerror = e => { e.preventDefault?.(); worker = false; for (const j of jobs.values()) j.ok(j.here()); jobs.clear(); }; } catch { worker = false; }
  return worker ? new Promise(ok => { jobs.set(++job, { ok, here }); worker.postMessage({ id: job, k, seed, x }); }) : Promise.resolve(here());
}
export function cook(key) {                                           // one-shots by name, tracks by '@' + name; resolves to { buf, len, n }
  if (bank.has(key)) return Promise.resolve(bank.get(key)); if (cooking.has(key)) return cooking.get(key);
  const p = (async () => {
    const loopy = key[0] === '@', d = loopy ? TRACK[key.slice(1)] : SHOT[key], r = rng([...key].reduce((h, c) => Math.imul(h, 31) + c.charCodeAt(0) | 0, 7)); let a, len, n = 1; const t = TAPES[d.tape || key];
    if (t) try { a = await unroll(t, d); n = t.n || 1; len = t.len || a.length / RATE; } catch (e) { a = null; console.warn('[sound] no tape', key, e.message); }
    if (a) ; else if (d.big) { const takes = async k => { const t = TAPES[k]; if (!t) return null; try { const s = await unroll(t, {}), w = round((t.len + .03) * RATE); return Array.from({ length: t.n }, (_, i) => s.slice(i * w, i * w + round(t.len * RATE))); } catch { return null; } }; a = await vastly(d.big, [...key].length * 131 + 7, d.feed && (await Promise.all(d.feed.map(takes))).filter(Boolean)); n = d.n || 1; len = d.len; } else if (d.raw) { a = d.raw(r); len = a.length / RATE; } else if (key === 'pluck') { a = string(); len = a.length / RATE; } else {
      n = loopy ? 1 : d.n; const fade = loopy ? min(.45, d.len * .3) : 0, step = d.len + .03; len = d.len; const c = new OfflineAudioContext(1, Math.ceil((loopy ? len + fade : step * n) * RATE), RATE), was = [C, BUS, T0, R]; C = c; BUS = c.destination; R = r; try { for (let i = 0; i < n; i++) { T0 = i * step; d.make(); } } finally { [C, BUS, T0, R] = was; }
      a = (await c.startRendering()).getChannelData(0); if (loopy) { const N = round(len * RATE), F = round(fade * RATE), b = a.slice(0, N); for (let i = 0; i < F; i++) { const k = i / F * PI / 2; b[i] = a[i] * sin(k) + (a[N + i] || 0) * cos(k); } a = b; }
    }
    if (loopy) { let s = 0, mid = 0; for (const x of a) mid += x / a.length; for (let i = 0; i < a.length; i++) { a[i] -= mid; s += a[i] * a[i]; } const k = d.loud / Math.sqrt(s / a.length || 1e-9); for (let i = 0; i < a.length; i++) a[i] = soft(a[i] * k); } else for (let i = 0; i < n; i++) { const f = round(i * (len + .03) * RATE); level(a, f, min(a.length, f + round(len * RATE)), d.loud); }
    const buf = new AudioBuffer({ length: a.length, sampleRate: RATE, numberOfChannels: 1 }); buf.copyToChannel(a, 0); const e = { buf, len, n, step: len + .03 }; bank.set(key, e); cooking.delete(key); return e;
  })(); cooking.set(key, p); p.catch(e => { cooking.delete(key); console.error('[sound]', key, e); }); return p;
}

/* ================================ ears ================================ */
const ear = new T.Vector3(), iq = new T.Quaternion(), v = new T.Vector3(), w = new T.Vector3(), w2 = new T.Vector3(), up = new T.Vector3(0, 1, 0);
const cab = { e: null, top: false, shut: 0, roof: 0, roofed: 0, lean: 0, speed: 0, seatZ: 0 }, loops = new Set(), beds = {}; const mix = { music: 1, engine: 1, weather: 1, other: 1, voice: 1 }, MOTOR = /^engine|^fan_belt|starter|stall|backfire|misfire|^crank/, mixOf = n => MOTOR.test(n) ? mix.engine : mix.other; let vol = .85, chans = [], turn = 0, master, dry, air;
function wake() {
  if (live) { if (live.state !== 'running') live.resume().catch(() => {}); return live; }
  try { live = new AudioContext({ latencyHint: 'interactive' }); } catch { return null; } wire(live); return live;
}
function wire(c) {
  master = c.createGain(); master.gain.value = vol; const comp = c.createDynamicsCompressor(); comp.threshold.value = -15; comp.knee.value = 10; comp.ratio.value = 6; comp.attack.value = .004; comp.release.value = .22; const lim = c.createWaveShaper(), a = new Float32Array(1025); for (let i = 0; i < 1025; i++) { const x = i / 512 - 1; a[i] = abs(x) < .6 ? x : Math.sign(x) * (.6 + .36 * Math.tanh((abs(x) - .6) / .36)); } lim.curve = a; master.connect(comp).connect(lim).connect(c.destination);
  dry = c.createGain(); dry.connect(master);
  const room = (len, f) => { const n = c.createConvolver(), b = c.createBuffer(2, round(len * c.sampleRate), c.sampleRate); for (let ch = 0; ch < 2; ch++) f(b.getChannelData(ch), rng(9 + ch), c.sampleRate); n.buffer = b; const g = c.createGain(); g.gain.value = 0; dry.connect(n).connect(g).connect(master); return g.gain; };
  air = { open: room(1.8, (d, r, sr) => { let lp = 0; for (let i = 0; i < d.length; i++) { const t = i / sr; lp += .16 * ((r() * 2 - 1) - lp); d[i] = lp * exp(-t * 3.2) * smooth(.05, .3, t) * .3; } for (let k = 0; k < 9; k++) { const at = floor((.11 + r() * .75) * sr); for (let i = 0; i < 260; i++) d[at + i] += (r() * 2 - 1) * exp(-i / 90) * .5 / (1 + k * .5); } }), shut: room(.45, (d, r, sr) => { let lp = 0; for (let i = 0; i < d.length; i++) { lp += .45 * ((r() * 2 - 1) - lp); d[i] = lp * exp(-i / sr * 13); } }) };
  chans = Array.from({ length: 30 }, (_, i) => { const g = c.createGain(), lp = c.createBiquadFilter(), pan = c.createPanner(); lp.type = 'lowpass'; lp.Q.value = .3; lp.frequency.value = 18000; pan.panningModel = i < 14 ? 'HRTF' : 'equalpower'; pan.distanceModel = 'linear'; pan.rolloffFactor = 0; pan.positionZ.value = -1; g.gain.value = 0; g.connect(lp).connect(pan).connect(dry); return { g, lp, pan, near: i < 14, busy: null, loud: 0 }; });
}
let placed = false; const own = p => { if (placed) return 1; if (!cab.e) return 0; w.copy(p); cab.e.mesh.worldToLocal(w); const x = abs(w.x), z = abs(w.z - cab.seatZ); return x < 1.05 && w.y > -.3 && w.y < 2.4 && z < 1.3 ? 1 : x < 1.3 && abs(w.z) < 4 ? .35 : 0; };   // in the cabin, or bolted to the same car
// where a sound sits for this listener: loudness and darkness, and v = its direction seen from the head
const H = { a: 1, f: 19000 };
function hear(p, reach) {
  if (!p) { v.set(0, 0, -1); H.a = 1; H.f = 19000; return H; } v.copy(p).sub(ear); const d = v.length(), a = d < reach ? 1 : reach / (reach + 1.25 * (d - reach)) * (1 - smooth(reach * 26, reach * 45, d)); v.applyQuaternion(iq); if (d > .4) v.multiplyScalar(1 / d); else v.set(v.x * 1.5, v.y * 1.5, -.7);
  const wall = cab.shut * (1 - own(p)) * (1 - cab.lean), back = max(0, v.z) * .35; H.a = a * lerp(1, .42, wall); H.f = min(19000 * exp(-d / 170), lerp(19000, 520, wall ** .5)) * (1 - back); return H;
}
const setP = (p, x, t, tau) => { if (p.last !== undefined && abs(p.last - x) <= abs(x) * .012) return; p.last = x; p.setTargetAtTime(x, t, tau); };
function aim(ch, p, reach, gain, cut, first) { const h = hear(p, reach), t = live.currentTime, f = clamp(min(h.f, cut), 60, 19000); ch.loud = h.a * gain; if (first) for (const [q, x] of [[ch.lp.frequency, f], [ch.g.gain, ch.loud]]) { q.cancelScheduledValues(t); q.setValueAtTime(x, t); q.last = x; } else { setP(ch.g.gain, ch.loud, t, .05); setP(ch.lp.frequency, f, t, .05); } ch.pan.positionX.value = v.x; ch.pan.positionY.value = v.y; ch.pan.positionZ.value = v.z; }
function channel(loud, near) { let free = null, weak = null; for (const c of chans) { if (!c.busy) { if (!free || (near ? c.near && !free.near : !c.near && free.near)) free = c; } else if (!weak || c.loud < weak.loud) weak = c; } if (free) return free; if (weak && weak.loud < loud * .7) { weak.busy.cut(); return weak; } return null; }

// a friend's voice (voice.js) comes in from outside and is placed like every other sound, on a channel nobody can take away
function voice() { const c = wake(); if (!c) return null; const g = c.createGain(), lp = c.createBiquadFilter(), pan = c.createPanner(); lp.type = 'lowpass'; lp.Q.value = .3; lp.frequency.value = 18000; pan.panningModel = 'HRTF'; pan.distanceModel = 'linear'; pan.rolloffFactor = 0; pan.positionZ.value = -1; g.gain.value = 0; g.connect(lp).connect(pan).connect(dry); const ch = { g, lp, pan, loud: 0 }; return { c, input: g, ch, aim(p, gain, cut) { placed = true; aim(ch, p, 3.5, gain * mix.voice, cut); placed = false; },      // what is in between is worked out in voice.js
    stop() { g.disconnect(); pan.disconnect(); } }; }
const lastAt = {}, crowd = {}; let played = 0, dropped = 0;
function play(name, pos = null, gain = 1, pitch = 1) {
  G.sfx?.log?.push([name, +gain.toFixed(2), +pitch.toFixed(2)]);     // tests listen here
  if (!live || live.state !== 'running' || !(gain > 0)) return; const f = find(name), d = SHOT[f.name]; if (!d) return dab(f, pos, gain, pitch);
  gain *= mixOf(f.name); const t = live.currentTime; if (hear(pos, d.reach).a * gain * d.loud < .0012 || t - (lastAt[f.name] ?? -9) < .035 || (crowd[f.name] || 0) > 5) return; lastAt[f.name] = t;
  const e = bank.get(f.name), p = pos ? new T.Vector3().copy(pos) : null; if (e) start(f, d, e, p, gain, pitch); else cook(f.name).then(e => { if (live.currentTime - t < .6) start(f, d, e, p, gain, pitch); }, () => {});
}
function start(f, d, e, pos, gain, pitch) {
  gain = min(2, gain); const ch = channel(hear(pos, d.reach).a * gain, d.loud > .1); if (!ch) { dropped++; return; } played++; const s = live.createBufferSource(), i = floor(Math.random() * e.n); s.buffer = e.buf; s.playbackRate.value = clamp((+pitch || 1) * f.tilt * (e.n > 1 ? 1 + (Math.random() - .5) * .1 : 1), .2, 4); crowd[f.name] = (crowd[f.name] || 0) + 1;
  aim(ch, pos, d.reach, gain, 19000, true); s.connect(ch.g); let done = false; const one = { pos, reach: d.reach, gain, cut() { if (done) return; done = true; crowd[f.name]--; if (ch.busy === one) ch.busy = null; try { s.stop(); s.disconnect(); } catch {} } }; ch.busy = one; s.onended = one.cut; s.start(live.currentTime, i * e.step, e.len);
}
function dab(f, pos, gain, pitch) { const p = pos ? new T.Vector3().copy(pos) : null, l = sfxLoop(f.name, () => p); l.set({ vol: gain, pitch }); setTimeout(() => l.stop(), 380); }   // a loop asked for once: a short dab of it

/* grand(name, gain, { wide, pitch, tone }): fills the whole head and passes `dry`, so duck(0) can take every other noise in the world away while it plays. Returns { stop(seconds) } */
let hold = 1; const duck = (k, tau = .05) => { hold = k; if (live) { dry.gain.cancelScheduledValues(live.currentTime); dry.gain.setTargetAtTime(k, live.currentTime, tau); } };
function grand(name, gain = 1, { wide = .013, pitch = 1, tone: hz = 19000, loop = false } = {}) {
  G.sfx?.log?.push([name, +gain.toFixed(2), pitch]); let gone = false, g = null, s = null; const h = { stop(t = .4) { gone = true; if (!g) return; g.gain.cancelScheduledValues(live.currentTime); g.gain.setTargetAtTime(0, live.currentTime, t / 3); try { s.stop(live.currentTime + t * 2); } catch { /* over already */ } } }, d = loop ? TRACK[name] : SHOT[name]; if (!live || live.state !== 'running' || !d) return h; const t0 = live.currentTime;
  cook(loop ? '@' + name : name).then(e => { if (gone) return; const late = live.currentTime - t0; if (!loop && late > e.len * .5) return; s = live.createBufferSource(); s.buffer = e.buf; s.loop = loop; s.playbackRate.value = pitch; g = live.createGain(); g.gain.value = gain * mix.other; const f = live.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = hz; f.Q.value = .3; const m = live.createChannelMerger(2), l = live.createDelay(.1); l.delayTime.value = wide; s.connect(f); f.connect(m, 0, 0); f.connect(l); l.connect(m, 0, 1); m.connect(g).connect(master); s.onended = () => g.disconnect(); if (loop) return s.start(); s.start(live.currentTime, (late > .25 ? late : 0) + (d.n > 1 ? floor(Math.random() * e.n) * e.step : 0), e.len); }, () => {}); return h;
}

function sfxLoop(name, where) {
  const f = (G.sfx?.log?.push(['~' + name]), find(name, true)), L = LOOP[f.name], s = { vol: 1, pitch: 1, load: undefined }, n = L.parts.length;
  const me = { name: f.name, asked: name, L, s, pos: new T.Vector3(), at: false, on: null, loud: 0, cut: 19000, g: new Float32Array(n), r: new Float32Array(n).fill(1), where: typeof where === 'function' ? where : () => where, set(o) { Object.assign(s, o); return me; }, stop() { hush(me); loops.delete(me); } }; loops.add(me); return me;
}
function hush(l) { const o = l.on; if (!o) return; l.on = null; const t = live.currentTime; for (const x of o.src) if (x) { x.g.gain.cancelScheduledValues(t); x.g.gain.setTargetAtTime(0, t, .03); try { x.n.stop(t + .2); } catch {} } if (o.ch.busy === o) o.ch.busy = null; }
function sing(l) { const vol = l.s.vol * mixOf(l.name), ch = channel(vol, true); if (!ch) return; const o = l.on = { ch, src: [], cut() { hush(l); } }; ch.busy = o; aim(ch, l.at ? l.pos : null, l.L.reach, vol, l.cut, true); }
function feed(l) {                                                    // keep the running tracks in step with what was set
  const o = l.on, t = live.currentTime; for (let i = 0; i < l.L.parts.length; i++) {
    const want = l.g[i] > .004; let x = o.src[i]; if (want && !x) { const e = bank.get('@' + l.L.parts[i]); if (!e) { cook('@' + l.L.parts[i]); continue; } const n = live.createBufferSource(), g = live.createGain(); n.buffer = e.buf; n.loop = true; g.gain.value = 0; n.connect(g).connect(o.ch.g); n.playbackRate.value = clamp(l.r[i], .1, 6); n.start(t, Math.random() * e.len); x = o.src[i] = { n, g, quiet: 0 }; }
    if (!x) continue; setP(x.g.gain, l.g[i], t, .04); setP(x.n.playbackRate, clamp(l.r[i], .1, 6), t, .035); x.quiet = want ? 0 : x.quiet + 1; if (x.quiet > 90) { try { x.n.stop(); } catch {} o.src[i] = null; }
  }
}
const order = []; function runLoops() {
  order.length = 0; for (const l of loops) { let p = null; try { p = l.where(); } catch { p = null; } l.at = !!p; if (p) l.pos.copy(p); l.cut = l.L.mix(l.s, l.g, l.r); let m = 0; for (const x of l.g) m = max(m, x); l.loud = hear(l.at ? l.pos : null, l.L.reach).a * max(0, l.s.vol) * mixOf(l.name) * m * (l.on ? 1.25 : 1); order.push(l); }
  order.sort((a, b) => b.loud - a.loud); for (let i = order.length; i--;) if (order[i].on && (order[i].loud < .006 || i > 12)) hush(order[i]); for (let i = 0; i < order.length; i++) { const l = order[i]; if (l.loud >= .006 && i < 13 && !l.on) sing(l); if (l.on) { feed(l); aim(l.on.ch, l.at ? l.pos : null, l.L.reach, l.s.vol * mixOf(l.name), l.cut); } }
}

/* ================================ the world around you ================================ */
// A bed is a wide loop without a place: wind, rain, insects.
function bed(name, gain, cut = 19000, rate = 1) {
  let b = beds[name]; if (!b) { if (gain < .003) return; const e = bank.get('@' + name); if (!e) { cook('@' + name); return; } const g = live.createGain(), lp = live.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = .2; g.gain.value = 0; lp.connect(g).connect(master); const src = [-.8, .8].map((x, i) => { const n = live.createBufferSource(), p = live.createStereoPanner(); n.buffer = e.buf; n.loop = true; p.pan.value = x; n.connect(p).connect(lp); n.start(0, (i * .47 + .1) * e.len); return n; }); b = beds[name] = { g, lp, src, still: 0 }; }
  const t = live.currentTime; setP(b.g.gain, gain * .72 * mix.weather, t, .18); setP(b.lp.frequency, clamp(cut, 80, 19000), t, .15); for (const n of b.src) setP(n.playbackRate, rate, t, .2); b.still = gain < .003 ? b.still + 1 : 0; if (b.still > 240) { for (const n of b.src) try { n.stop(); } catch {} b.g.disconnect(); delete beds[name]; }
}
const speedOf = e => e?.sv ? e.sv.length() : 0, ajar = d => { const s = d.state || {}; return clamp(+(s.open ?? s.swing ?? s.ajar ?? 0) || 0); }, WALL = /^(door|window|windscreen|canopy)/;
const shutOf = car => { const body = G.cars?.[car.state.body]; let want = 0, got = 0; for (const k in body?.slots || {}) if (WALL.test(k)) want++; for (const o of G.ents.values()) if (o.mount?.to === car.id && WALL.test(o.mount.slot || '')) got += 1 - ajar(o); return body?.open ? 0 : want ? clamp(got / want) ** 1.6 * .95 : .15; };      // doors, windows and roof: 0 open, .95 all there and closed
function cabin() {                                                    // how shut in are you, and what is over your head
  const p = G.me; if (!p) return; const e = p.seat && get(p.seat.to), car = e && (e.def.parts || is(e, 'car')) ? e : null, dt = 1 / 20; cab.e = car; cab.lean = damp(cab.lean, abs(p.lean) > .45 ? 1 : 0, 8, dt); let shut = 0;
  if (car) { shut = shutOf(car); try { const s = e.def.seats(e)[p.seat.i]; cab.seatZ = s.at[2]; cab.top = !!s.roof || !!s.z; } catch { cab.seatZ = 0; } }
  cab.shut = damp(cab.shut, shut, 6, dt); w.copy(ear); w.y += .1; const h = ray(w, up, 14, LAYER.GROUND | LAYER.CAR); cab.roof = car && shut > .3 ? 1 : h ? (h.e && (h.e.def.parts || is(h.e, 'car')) ? 1 : 2) : 0; cab.roofed = damp(cab.roofed, cab.roof === 2 ? 1 : 0, 4, dt); cab.speed = speedOf(car);
}
let thunderAt = 0, farAt = 20, flash = -99;
function around() {
  const W = G.weather || {}, rain = clamp(W.rain || 0), dust = clamp(W.dust || 0), night = clamp(W.night || 0), blow = W.wind?.length ? W.wind.length() : abs(+W.wind || 0), inside = max(cab.shut * (1 - cab.lean), cab.roofed * .8), v2 = max(cab.speed, G.me && !G.me.seat ? G.me.vel.length() * .8 : 0);
  const hard = 1 + .4 * (W.pour || 0), gust = .75 + .25 * sin(G.time * .31) * sin(G.time * .83 + 1), k = clamp(blow / 16) * gust, rush = clamp(v2 / 42);
  bed('wind_low', clamp(.1 + k * 1.1 + rush ** 1.4 * 1.9, 0, 2.2) * lerp(1, .5, inside), lerp(2200, 380, inside) * (1 + rush), .85 + rush * .5); bed('wind_high', clamp(k * .7 + rush ** 1.7 * 2.4 * lerp(1.2, .45, cab.shut), 0, 2.2) * lerp(1, .2, inside), lerp(12000, 700, inside), .8 + rush * .7); bed('wind_whistle', (clamp((rush - .4) * 2) * cab.shut * .7 + clamp(k - .5) * .8 + cab.roofed * k * .8) * .9, 5000, .8 + rush * .5);
  bed('rain', rain * hard * lerp(1.15, .32, inside), lerp(16000, 900, inside)); bed('rain_metal', cab.roof === 1 ? rain * 1.25 * hard : 0, 9000, .9 + rain * .25); bed('rain_roof', cab.roof === 2 ? rain * 1.1 * hard : 0, 4000); bed('dust', dust * hard * lerp(1.5, .7, inside), lerp(12000, 800, inside), .9 + k * .3);
  const z = (G.me?.pos.z || 0) + G.origin.z, dead = /salt|snow|ice|ash|glass/.test(String(G.biome?.(z)?.id || '')) ? .12 : 1, calm = (1 - clamp(rain * 3)) * (1 - clamp(dust * 2)) * (1 - clamp(v2 / 14)) * (.35 + .65 * vnoise(z / 420, 3, 5)) * dead; bed('insects', smooth(.45, .8, night) * calm * smooth(2, 12, W.temp ?? 20) * lerp(1.1, .3, inside), lerp(16000, 1500, inside)); bed('cicada', (1 - smooth(.1, .4, night)) * calm * smooth(22, 34, W.temp ?? 20) * lerp(.9, .2, inside), lerp(16000, 1500, inside));
  const t = live.currentTime; setP(air.open, (1 - inside) * .3 * (1 - cab.shut), t, .4); setP(air.shut, cab.roofed * .5 + cab.shut * .12, t, .4);
  if (/storm|thunder|electric/.test(W.kind || '') && !/dust|sand/.test(W.kind || '') && G.time > thunderAt) { if (thunderAt && G.time - flash > 40) rumble(null, .4 + Math.random() * .6); thunderAt = G.time + 7 + Math.random() * 22; }   // a world that sends 'lightning' does its own timing
  if (G.time > farAt) { farAt = G.time + 35 + Math.random() * 80; if (night > .5 && !rain && G.time > 30) { const a = Math.random() * TAU; play(Math.random() < .6 ? 'far_metal' : 'far_call', w2.set(ear.x + cos(a) * 70, ear.y + 4, ear.z + sin(a) * 70), 1, .8 + Math.random() * .4); } }
}
function rumble(p, power = 1) { const d = p ? w2.copy(p).sub(ear).length() : 300 + Math.random() * 1700; setTimeout(() => { if (d < 700) play('thunder', null, clamp(1.25 - d / 1200) * power, .9 + Math.random() * .2); else play('thunder_far', null, clamp(1.3 - d / 2600) * power, .85 + Math.random() * .3); }, min(9000, d / 340 * 1000)); }

/* ---------- cars that nobody gave a voice get one here ---------- */
const voices = new Map(), taken = re => { for (const l of loops) if (!l.auto && re.test(l.name)) return true; return false; }; G.sfxAuto = { tyres: true, engine: true, knocks: true, items: true };
const quiet = id => { const V = voices.get(id); V?.tyre?.stop(); V?.eng?.stop(); voices.delete(id); }, parts = new Map();
const surfaceAt = (x, z) => G.surface?.(x, z) || (abs(x - G.roadX(z)) < (G.roadW || 7) / 2 ? 'road' : 'sand');
function rolling() {
  const eng = G.sfxAuto.engine && !taken(/^engine/), tyr = G.sfxAuto.tyres && !taken(/^tyre/); parts.clear(); if (eng || tyr) for (const o of G.ents.values()) if (o.mount) { if (!parts.has(o.mount.to)) parts.set(o.mount.to, []); parts.get(o.mount.to).push(o); }
  for (const e of G.ents.values()) {
    if (!(e.def.parts || is(e, 'car')) || e.mount || !e.body) continue; let V = voices.get(e.id); if (e.p.distanceTo(ear) > 160) { if (V) quiet(e.id); continue; } if (!V) voices.set(e.id, V = {}); const on_ = parts.get(e.id) || [];
    if (tyr) {
      if (!V.tyre) { V.tyre = sfxLoop('tyre', () => e.p); V.tyre.auto = true; } const s = e.sv || w.set(0, 0, 0), sp = Math.hypot(s.x, s.z), hx = 2 * (e.q.x * e.q.z + e.q.w * e.q.y), hz = 1 - 2 * (e.q.x * e.q.x + e.q.y * e.q.y), side = abs(s.x * hz - s.z * hx) / (Math.hypot(hx, hz) || 1), ax = e.p.x + G.origin.x, az = e.p.z + G.origin.z, low = (1 - smooth(1.4, 2.6, e.p.y - G.height(ax, az))) * (1 - 2 * (e.q.x * e.q.x + e.q.z * e.q.z) > .3 ? 1 : 0);
      let want = 0, wheels = 0, lumps = 0; for (const k in G.cars?.[e.state.body]?.slots || {}) if (/^wheel/.test(k)) want++; for (const o of on_) if (/^wheel/.test(o.mount.slot || '')) { wheels++; lumps = max(lumps, o.def.round?.lumps || 0); } const hub = want ? clamp((want - wheels) / want * 2.5) : 0, surf = surfaceAt(ax, az), wet = clamp(max(G.weather.wet || 0, (G.weather.rain || 0) * .8)), k = smooth(.4, 22, sp) * low, hard = /road|metal|salt|rock/.test(surf), loose = /gravel|dirt|salt|rock|scree|ash/.test(surf);
      V.tyre.set({ pitch: .65 + sp / 34, load: clamp(sp / 24), road: hard ? k * 1.1 : 0, sand: hard ? 0 : k * (loose ? .5 : 1.3), gravel: loose ? k * 1.3 : hard ? 0 : k * .25, wet: wet * k * 1.2, hub: hub * smooth(.5, 8, sp) * low * (hard ? 1 : .45), lumps: lumps * smooth(1, 14, sp) * low, skid: hard ? clamp((side - 2.2) / 5) * low * (1 - wet * .6) : 0 });
    } else if (V.tyre) { V.tyre.stop(); V.tyre = null; }
    if (eng && +e.state.on > .5) { const m = on_.find(o => o.mount.slot === 'engine'), k = engineKind(m ? (m.def.engine?.type || m.def.type || m.kind) : e.state.engine || 'four'); if (V.kind !== k) { V.eng?.stop(); V.kind = k; V.eng = sfxLoop('engine_' + k, () => w.set(0, .5, 1.4).applyQuaternion(e.q).add(e.p)); V.eng.auto = true; } const sp = speedOf(e), g = clamp(sp / 9, 0, 4), f = e.state.faults || {}; V.eng.set({ rev: clamp(.05 + (g % 1) * .5 + min(sp, 34) / 90), load: e === cab.e && G.input?.held('KeyW') ? .9 : .25, miss: max(f.plugs || 0, f.fuelFilter || 0), wear: f.oilLeak || 0 }); } else if (V.eng) { V.eng.stop(); V.eng = V.kind = null; }
  }
  for (const id of voices.keys()) if (!get(id)) quiet(id);
}

/* ---------- everything that hits something is heard ---------- */
const STUFF = [[/bottle|jar|glass|bulb|mirror|lamp|window|windscreen/, 'glass'], [/\bcan|tin|bucket|canister|cup|hubcap|lid/, 'tin'], [/crate|wood|plank|chair|table|bat\b|log|pallet|stool/, 'wood'], [/tyre|tire|wheel|rubber|boot|hose|ball|round/, 'rubber'], [/poop|swirl|meat|burger|fruit|tomato|melon|jelly|mush/, 'splat'], [/food|bag|sack|cloth|rag|pillow|mattress|bread|plush/, 'soft'], [/box|card|book|paper|parcel/, 'knock'], [/plastic|cone|toy|duck|jug|barrel/, 'plastic'], [/stone|rock|brick/, 'stone'], [/engine|battery|radiator|anvil|block/, 'clang'], [/wrench|pipe|bar|tool|hammer|chain|part|metal|melee|scrap|hood|door|bumper|shovel/, 'clank']];
const SORT = { glass: 'glass', wood: 'wood', tin: 'tin', card: 'knock', fruit: 'splat', stone: 'stone' };
export const stuffOf = e => e.stuff ||= e.def.sound || (SHOT[e.def.snd] && e.def.snd) || SORT[G.breaks?.FRAIL[e.state.of || e.kind]?.[1]] || (G.breaks?.DENT[e.kind] && 'tin') || (STUFF.find(([r]) => r.test((e.kind + ' ' + e.def.tags.join(' ')).toLowerCase())) || [0, 'thud'])[1];
/* What the physics has to say. A blow is as loud as its newtons and as high as the thing is light, and both sides are heard: a pan on a rock is a pan and a rock.
   Whatever slides along the ground scrapes, whatever hangs on one bolt rattles, and what a hand is about to tear off groans first. */
const louder = f => clamp(.1 + .27 * Math.log10(max(1, f / 70)), 0, 1.25), HARD = { splat: 1, soft: 1, thud: 1, rubber: 1 }, RUB = { wood: 'drag_wood', knock: 'drag_soft', soft: 'drag_soft', rubber: 'drag_soft', splat: 'drag_soft', thud: 'drag_soft', plastic: 'drag_wood', stone: 'drag_wood' };
let purse = 8; const rubs = new Map(), at3 = new T.Vector3(), partly = e => e.def.part || is(e, 'part') || e.hang, limb = e => is(e, 'mob') || is(e, 'flesh');
on('impact', (e, f, other) => {                                        // the purse: eight at once, then 24 a second, so an avalanche stays an avalanche
  if (!G.sfxAuto.items || e.def.parts || is(e, 'car') || e.def.fixed || is(e, 'mob') && !is(e, 'limb') || e.born > G.time - .25 || e.holder && G.players.get(e.holder)?.swing /* a blow has sounds of its own (thump.js) */) return; let k = louder(f); if (e.holder) k -= .15; if (k < .14 || purse < 1 && k < .8) return;
  if (G.time < (e.hush || 0) && k < (e.said || 0) * 1.35) return; e.hush = G.time + .12; e.said = k; purse--; const m = max(.1, e.def.mass), p = clamp(1.25 - Math.log10(m) * .22 - k * .08, .55, 1.5);
  if (limb(e)) { play(/dawdler|heaver|napper/.test(e.state?.k) ? 'gore_flop' : 'body_thud', e.p, k * .7, 1.1); return; } const own = stuffOf(e); play(own, e.p, k, p); if (f > 5200 && m > 12 && !HARD[own]) play('crash_small', e.p, k * .6, p); if (is(e, 'box') && f > 700) play('clatter', e.p, k * .5, p);
  if (other && !other.def.parts && !is(other, 'car') && !limb(other)) { if (G.time > (other.hush || 0)) { other.hush = G.time + .12; other.said = k; play(stuffOf(other), other.p, k * .7, clamp(1.25 - Math.log10(max(.1, other.def.mass)) * .22, .55, 1.5)); } } else if (other && k > .3) play(k > .75 ? 'crash_small' : 'metal', e.p, k * .55, 1.1);
  if (k > .42 && m > .3 && !(e.state.at && G.time - e.born < 6)) emit('noise', e.p, clamp(k * .45), e);
});
let creakT = 0; on('tug', (e, p, f) => { if (f < 330 || G.time < creakT || limb(e)) return; const s = stuffOf(e), k = clamp((f - 330) / 420); creakT = G.time + lerp(.75, .3, k) * RR2(Math.random, .8, 1.3); play(partly(e) || HARD[s] === undefined && s !== 'wood' ? (e.def.mass > 11 ? 'metal_groan' : 'tin_creak') : 'wood_creak', e.p, .35 + k * .8, .85 + k * .35); });
on('tear', (part, to, slot) => { if (slot === 'limb') return play('squish', part.p, .8); if (!partly(part) || part.rip > G.time) return; part.rip = G.time + .3; const m = part.def.mass; play(/glass/.test(stuffOf(part)) ? 'glass_crack' : stuffOf(part) === 'wood' ? 'wood_snap' : 'metal_tear', part.p, clamp(.5 + m / 30, .5, 1.2), clamp(1.25 - Math.log10(max(.2, m)) * .22, .7, 1.4)); });
function rub(e, dt) {                                                  // once every few steps: does it slide, does it shake?
  const v = e.body.linvel(), sp = Math.hypot(v.x, v.z), to = e.hang?.to; let V = rubs.get(e.id), hit = false; if (sp > .35) { const n = e.body.numColliders(); for (let i = 0; i < n && !hit; i++) G.phys.contactPairsWith(e.body.collider(i), c => { hit ||= !c.parent() || c.parent().isFixed(); }); }
  if (!V) { if (!hit && !to) return; rubs.set(e.id, V = { d: 0, r: 0, w: 0, t: 0, L: null, S: null }); } V.t = G.time; V.d = damp(V.d, hit && !to?.def.parts ? clamp(sp / 5) : 0, 14, dt);      // vehicles.js scrapes for what trails behind a car
  if (to?.body) { const w = e.body.angvel(), u = to.body.angvel(), n = Math.hypot(w.x - u.x, w.y - u.y, w.z - u.z); V.r = damp(V.r, clamp((abs(n - V.w) - .15) / 1.6), 9, dt); V.w = n; } else V.r = 0;
  const key = limb(e) ? 'drag_soft' : RUB[stuffOf(e)] || 'drag_metal', m = e.def.mass; if (V.d > .04) { V.L ||= sfxLoop(key, () => e.p); V.L.set({ vol: V.d * clamp(.35 + m / 40, .35, 1.2), pitch: lerp(.7, 1.35, V.d) * clamp(1.2 - m / 160, .75, 1.2) }); } else if (V.L && V.d < .02) { V.L.stop(); V.L = null; }
  if (V.r > .07 && slotty(e)) { V.S ||= sfxLoop('rattle', () => e.p); V.S.set({ vol: V.r * .9, pitch: clamp(1.35 - m / 60, .7, 1.4) }); } else if (V.S && V.r < .03) { V.S.stop(); V.S = null; }
}
const slotty = e => e.hang && e.hang.slot !== 'limb'; let beat = 0;
function listen() {
  purse = min(8, purse + .4);
  if (!G.host || ++beat % 4) return; const dt = STEP * 4, me = G.camera.position; let n = 0; const go1 = e => { if (e?.body && !e.mount && n < 14 && at3.copy(e.p).distanceToSquared(me) < 900) { n++; rub(e, dt); } };
  for (const p of G.players.values()) if (p.tug) go1(p.tug.root || p.tug.e); if (G.bonds) for (const e of G.bonds.hung) if (!e.def.nosave || is(e, 'limb') || is(e, 'scrap')) go1(e);
  for (const [id, V] of rubs) if (V.t < G.time - .12) { V.L?.stop(); V.S?.stop(); rubs.delete(id); }
}
system({ name: 'sound', order: 80,
  init() {
    const first = ['step_road', 'step_sand', 'click', 'grab', 'place', 'crash', 'crash_small', 'thud', 'clank', 'tin', '@wind_low', '@t_road', '@t_sand', '@wind_high'], all = [...first, ...Object.keys(SHOT).filter(k => !first.includes(k))]; let i = 0; const next = () => { if (i < all.length) cook(all[i++]).catch(() => {}).then(() => setTimeout(next, 12)); }; setTimeout(next, 400);
    for (const n of ['pointerdown', 'keydown']) addEventListener(n, wake, { passive: true }); document.addEventListener('visibilitychange', () => { if (live) document.hidden ? live.suspend() : live.resume(); });
  },
  after() {
    listen();
    for (const e of G.ents.values()) {
      if (!e.body || e.mount || e.def.fixed) continue; const s = e.sv ||= new T.Vector3(), ox = s.x, oy = s.y, oz = s.z; s.set(e.p.x - e.p0.x, e.p.y - e.p0.y, e.p.z - e.p0.z).multiplyScalar(1 / STEP); const dv = Math.hypot(s.x - ox, s.y - oy, s.z - oz); if (dv < 1.1 || s.lengthSq() > 9e4) continue;
      if (e.def.parts || is(e, 'car')) { if (G.sfxAuto.knocks && G.time > (e.hush || 0) && s.y - oy > .85 && dv < 14) { e.hush = G.time + .13; const k = clamp((s.y - oy) / 4); play(k > .8 ? 'bottom_out' : 'suspension', e.p, .35 + k, 1.15 - k * .3); } continue; }
      if (G.host) continue; if (!G.sfxAuto.items || G.time < (e.hush || 0) || e.born > G.time - .25) continue; const was = Math.hypot(ox, oy, oz); if (s.length() > was * .86 || (e.holder && dv < 2.5) || is(e, 'mob')) continue; e.hush = G.time + .11; const k = clamp(dv / 9), m = e.def.mass; play(stuffOf(e), e.p, .25 + k * 1.1, clamp(1.25 - Math.log10(max(.1, m)) * .22, .6, 1.5));   // guests have no contacts, only movement
    }
  },
  frame(dt) {
    ear.copy(G.camera.position); iq.copy(G.camera.quaternion).invert(); if (!live || live.state !== 'running') return; turn++; setP(master.gain, G.paused ? 0 : vol, live.currentTime, .1);
    if (turn % 3 === 0) { cabin(); around(); } if (turn % 2 === 0) { rolling(); runLoops(); for (const c of chans) if (c.busy?.pos) aim(c, c.busy.pos, c.busy.reach, c.busy.gain, 19000); } radio(dt);
  } });
on('rebase', (dx, dz, k) => { if (!k?.me) for (const c of chans) if (c.busy?.pos) { c.busy.pos.x -= dx; c.busy.pos.z -= dz; } });
on('step', (p, run) => { const x = p.pos.x + G.origin.x, z = p.pos.z + G.origin.z, h = ray(p.pos, { x: 0, y: -1, z: 0 }, 1.6, LAYER.GROUND | LAYER.CAR), e = h?.e, s = e ? (e.def.parts || is(e, 'car') || /metal|roof|container/.test((e.def.sound || '') + e.kind) ? 'metal' : 'wood') : surfaceAt(x, z); w2.copy(p.pos); w2.y -= .8; if ((G.weather.wet || 0) > .7 && s === 'road') play('step_water', w2, .4); play(SHOT['step_' + s] ? 'step_' + s : /dirt|rock|scree/.test(s) ? 'step_gravel' : 'step_sand', w2, run ? 1.35 : 1, run ? 1.06 : 1); if (G.host && run) emit('noise', p.pos, .12, p); });
on('crash', (e, speed, p, other) => { if (!speed || speed < 1.2 || G.time < (e?.bang || 0)) return; const at = p?.x !== undefined ? p : e?.p; if (e) e.bang = G.time + .14; const m = clamp((e?.def?.mass || 900) / 1100, .3, 2); play(speed > 13 ? 'crash_big' : speed > 5 ? 'crash' : 'crash_small', at, clamp(.35 + speed / 14, .3, 1.6), clamp(1.15 / m ** .2, .8, 1.3)); if (speed > 9) play('glass_break', at, .5); if (other?.def && !other.def.parts) play(stuffOf(other), at, .8); });
on('hurt', (p, n) => { if (p !== G.me || n > 2) play('hurt', p === G.me ? null : p.pos, clamp(.4 + n / 30)); }); on('death', p => play('death', p === G.me ? null : p.pos)); on('grab', (p, e) => play('grab', e.p, .8, clamp(1.2 - Math.log10(max(.1, e.def.mass)) * .15, .7, 1.4))); on('throw', (p, e) => play('throw', e?.p || p.pos)); on('lightning', (p, power) => { flash = G.time; rumble(p?.x !== undefined ? p : null, power ?? 1); });

/* ================================ the radio ================================
   Five real stations, as they are on the air right now, each with a fifth of the dial, so wherever the needle stands somebody is on. In the car it plays plain and in stereo; for everybody outside
   it comes out of the car, from where the car stands (`spot`), duller and softer with distance. Both go past the squeeze on `master` that holds engine and crashes together: that made it pump. Nothing is loaded until somebody switches on.
   A station has to allow other pages (CORS), else the sound stays silent. */
const RD = G.radio = { on: false, tune: .24, volume: .6, at: null, pos: null, signal: 0, station: null, live: '' };
export const LIVE = [
  { name: 'Kral FM', url: 'https://dygedge2.radyotvonline.net/kralfm/playlist.m3u8' },
  { name: 'Süper FM', url: 'https://playerservices.streamtheworld.com/api/livestream-redirect/SUPER_FM_ITUNES.mp3' },
  { name: 'JoyTürk', url: 'https://playerservices.streamtheworld.com/api/livestream-redirect/JOY_TURK_ITUNES.mp3' },
  { name: 'Power FM', url: 'https://live.powerapp.com.tr/powerfmadver/mpeg/icecast.audio' },      // hits from all over the world
  { name: 'Habertürk Radyo', url: 'https://haberturkradyo.radyotvonline.net/haberturkradyo' },      // news
]; if (!document.createElement('audio').canPlayType('application/vnd.apple.mpegurl')) LIVE[0] = LIVE[1];                 // Firefox and old browsers cannot play Kral FM's kind of stream: the neighbour then
let box = null, cur = null, want = null, wantFor = 0, calmFor = 0, radioLast = null;
function setup() { const c = live, out = c.createGain(), dim = c.createBiquadFilter(); out.gain.value = 0; dim.type = 'lowpass'; dim.Q.value = -3; dim.frequency.value = 5000; const spot = c.createPanner(), far = c.createGain(); far.gain.value = 0; spot.panningModel = 'HRTF'; spot.distanceModel = 'linear'; spot.rolloffFactor = 0; spot.positionZ.value = -1; spot.channelCount = 1; spot.channelCountMode = 'explicit'; out.connect(c.destination); far.connect(dim).connect(spot).connect(c.destination); box = { out, far, dim, spot }; }
function onAir(st) {
  const el = new Audio(), src = live.createMediaElementSource((el.crossOrigin = 'anonymous', el)), g = live.createGain(); g.gain.value = 0; src.connect(g); g.connect(box.out); g.connect(box.far);
  const c = { st, g, el, on: 0, retry: 0, go() { c.retry = 0; el.src = st.url; el.play().catch(() => c.lost()); }, lost() { if (cur === c && !c.retry) { c.on = 0; c.retry = performance.now() + 5000; } }, end() { el.onplaying = el.onerror = el.onended = el.onwaiting = null; el.pause(); el.removeAttribute('src'); el.load(); src.disconnect(); g.disconnect(); } }; el.onplaying = () => { c.on = 1; }; el.onwaiting = () => { c.on = 0; }; el.onerror = el.onended = () => c.lost(); return c;
}
/* Now and then something gets in between: a few seconds of crackle. One time in four, a horn is blowing behind it, very far away. RD.fuzz(true) asks for that one */
const FUZZ = { gap: [120, 260], horn: .25 }, fuzz = { next: 150, k: 0, till: 0, stop: null }; RD.fuzz = (horn = Math.random() < FUZZ.horn) => {
  if (!box || !live || fuzz.stop) return false; const t0 = live.currentTime, len = horn ? 9.5 : 1.6 + Math.random() * 2.6, mix2 = live.createGain(), end = []; mix2.connect(box.out); mix2.connect(box.far); fuzz.till = t0 + len; G.sfx.log?.push([horn ? 'RADIOHORN' : 'RADIOFUZZ', +len.toFixed(1)]); mix2.gain.setValueAtTime(0, t0);
  for (let t = 0; t < len; t += .07 + Math.random() * .16) mix2.gain.linearRampToValueAtTime((.35 + Math.random() * .65) * smooth(0, .5, t) * smooth(len, len - .8, t), t0 + t); mix2.gain.linearRampToValueAtTime(0, t0 + len);      // it comes in waves
  const put = (key, gain, at, rate, lo, hi, loop) => cook(key).then(e => { if (!fuzz.stop) return; const s = live.createBufferSource(), a = live.createBiquadFilter(), b = live.createBiquadFilter(), g = live.createGain(); s.buffer = e.buf; s.loop = loop; s.playbackRate.value = rate; a.type = 'highpass'; a.frequency.value = lo; b.type = 'lowpass'; b.frequency.value = hi; g.gain.value = gain; s.connect(a).connect(b).connect(g).connect(mix2); s.start(max(live.currentTime, t0 + at)); end.push(s); }, () => {});
  fuzz.stop = () => { fuzz.stop = null; fuzz.till = 0; for (const s of end) try { s.stop(); } catch { /* over */ } mix2.disconnect(); }; put('@static', 2.6, 0, 1, 500, 6000, true); if (horn) put('colossus_horn', 1.5, 1.3, .93, 170, 1300, false); return true;
};
function leave() { if (!cur) return; const c = cur; cur = null; c.g.gain.cancelScheduledValues(live.currentTime); c.g.gain.setTargetAtTime(0, live.currentTime, .03); setTimeout(c.end, 300); }
function radio(dt) {
  let at = null, e = null; if (RD.on) { e = RD.at != null ? (typeof RD.at === 'object' ? RD.at : get(RD.at)) : cab.e || get(radioLast); if (typeof RD.pos === 'function') at = RD.pos(); else if (RD.pos) at = RD.pos; else if (e) at = w2.set(0, .55, .75).applyQuaternion(e.mesh.quaternion).add(e.mesh.position); if (e) radioLast = e.id; }
  if (!at) { if (box) for (const n of [box.out, box.far]) if (n.gain.last > 0) setP(n.gain, 0, live.currentTime, .05); fuzz.stop?.(); RD.signal = 0; RD.station = null; RD.live = ''; want = null; leave(); return; } if (!box) setup();
  const t = live.currentTime, st = LIVE[min(LIVE.length - 1, floor(clamp(RD.tune) * LIVE.length))], loud = clamp(RD.volume); if (st !== want) { want = st; wantFor = 0; } wantFor += dt;
  if (cur?.st !== st && (!cur || wantFor > .4)) { leave(); cur = onAir(st); cur.go(); } if (cur.on && !cur.el.paused) cur.quiet = 0; else if ((cur.quiet = (cur.quiet || 0) + dt) > 8) { cur.quiet = 0; cur.go(); } if (cur.retry && performance.now() > cur.retry) cur.go();                  // turning past a station does not call it
  RD.station = RD.live = st.name; RD.signal = cur.st === st && cur.on ? 1 : 0; if (fuzz.stop && t > fuzz.till) fuzz.stop(); if ((fuzz.next -= dt) < 0) { fuzz.next = lerp(...FUZZ.gap, Math.random()); RD.fuzz(); } fuzz.k = damp(fuzz.k, fuzz.stop ? 1 : 0, 9, dt); setP(cur.g.gain, cur.on ? 1 - .8 * fuzz.k : 0, t, .1);
  const mine = !cab.top && own(at) > 0, out = RD.amp, h = hear(!mine && out || at, out ? 9 : 2.2), all = loud * .975 * (G.paused ? 0 : vol * mix.music) * hold; setP(box.out.gain, mine ? all : 0, t, .08); setP(box.far.gain, mine ? 0 : all * (out ? min(1.3, h.a * 2.4) : h.a * 1.3), t, .08); setP(box.dim.frequency, clamp(h.f, 300, out ? 14000 : 5000), t, .06);      // an amplifier on the car (RD.amp: where): louder, clearer, five times as far
  box.spot.positionX.value = v.x; box.spot.positionY.value = v.y; box.spot.positionZ.value = v.z;
  if (G.host && (calmFor -= dt) < 0) { calmFor = 2; if (loud > .25) emit('noise', at, (.1 + loud * .5) * (out ? 2 : 1), e || 'radio'); }
}

/* ================================ what the others call ================================ */
G.sfx = { play, voice, shutOf, grand, duck, loop: sfxLoop, wake, cook, find, names: Object.keys(SHOT), loops: Object.keys(LOOP), engines: ENGINE, engineKind, stuffOf, cabin: cab, volume(x) { if (x !== undefined) vol = clamp(x, 0, 1.2); return vol; }, mix(o) { for (const k in o) if (k in mix) mix[k] = clamp(o[k]); return mix; },      // the sliders of the menu: volume = everything, mix = one kind each
 
  studio: { taped: { shots: Object.keys(SHOT).filter(k => TAPES[k]), loops: Object.keys(TRACK).filter(k => TAPES[TRACK[k].tape || '@' + k]) }, SHOT, TRACK, LOOP, LIVE, RATE, bank, chans: () => chans, context: () => live, out: () => master, radio: () => box ? box.out.gain.value + box.far.gain.value : 0, count: () => ({ state: live?.state, busy: chans.filter(c => c.busy).length, loops: loops.size, singing: [...loops].filter(l => l.on).map(l => l.name), beds: Object.entries(beds).map(([k, b]) => k + ' ' + (b.g.gain.last || 0).toFixed(3)), played, dropped, mb: [...bank.values()].reduce((n, e) => n + e.buf.length * 4, 0) / 1048576 }) } };
