// The world: an endless road as a function of absolute z, ground that is built around whoever is driving, nine regions, a sky with a clock and weather with bad manners.
// One lattice of heights per 128 m chunk is the only truth: G.height reads it, the picture is drawn from it and the collider is made of it.
import * as T from 'three';
import { G, STEP, LAYER, layers, system, define, spawn, remove, on, emit, touch, get, place, ray, rebase } from '../core.js';
import { PI, TAU, clamp, lerp, smooth, damp, rng, hash, vnoise, kit, MAT, group } from '../lib.js';
import { U, M, raw, puddle, makeSky, makeFront, makeFall, makeBolt, makeBoards, ROOFS, ROOFN, SHAPES, shape, face, digits, names, popDepth } from '../art/nature.js';
import { HULKS, hulk } from '../art/hulks.js';

const { abs, floor, ceil, sin, cos, min, max, hypot, sqrt, sign, atan, round } = Math, R = G.R, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const CH = 128, HALF = 3.5, NEAR = 14, FAR = 740, AHEAD = 900, BEHIND = 350, BLEND = 800, WATER = -14.78, CELL = 512, BEND = 1152;
const seedOf = (i, s = 0) => (floor(hash(i, s, G.seed) * 4294967296)) >>> 0, rnd = (i, s) => hash(i, s, G.seed), vn = (x, z, s = 0) => vnoise(x, z, G.seed + s);

/* =====================================================================================================================
   REGIONS. g: two ground colours, rock: steep ground, det: pebbles cracks ripples layers, sand: how much lies on the road
   ===================================================================================================================== */
const BIOMES = {
  scrub: { g: ['#bd8f58', '#94703f'], rock: '#8f6644', det: [.8, .15, .15, .7], glint: 0, sand: .30, over: 'sand', off: 'dirt', elev: 0, relief: 1, wear: .35, temp: 27, sky: ['#3d7ba4', '#a9c4c6', '#ead0a2'], far: [.055, .75, .1, '#8a5f45'], air: {},
    kinds: { rain: 2, dust: 3, heat: 2, storm: 1 }, hum: 'insects',
    grow: [['sage', 46, 6, 95, 1.4, .7, 1.5], ['flask', 9, 9, 120, 1.2, .8, 1.5, { solid: [.3, 2] }], ['dripper', 8, 6, 26, 1, .9, 1.1], ['tuft', 95, 4.6, 60, 1.6, .7, 1.4], ['pebbles', 34, 4.4, 50, 1.4, .6, 1.6], ['boulder', 7, 11, 260, 1.5, .5, 2.4, { solid: [.8, 1] }], ['slab', 5, 9, 200, 1.4, .7, 2.6, { solid: [1.1, .6] }]] },
  salt: { g: ['#ece6de', '#dcc8c0'], rock: '#cdb4aa', det: [.05, .75, .05, 0], glint: .5, sand: .34, over: 'salt', off: 'salt', elev: -9, relief: .06, wear: .2, temp: 33, sky: ['#4c8fc0', '#b9d5de', '#f3e9e0'], far: [.018, .1, .3, '#9a8d94'], air: { heat: .55 },
    kinds: { dust: 2, heat: 4, rain: 1, hail: 1 }, hum: 'flat',
    grow: [['crystal', 16, 6, 130, 1.3, .4, 1.3], ['comb', .5, 14, 60, 1, .9, 1.1, { solid: [1.6, 1] }], ['cone', 0, 14, 90, 1, .9, 1.15, { grid: [9, 9, .62, 14, 60], solid: [.8, 1] }]] },
  scrap: { g: ['#7d5e48', '#5c463a'], rock: '#8c4a2c', det: [1.2, .1, 0, .5], glint: .22, sand: .16, over: 'gravel', off: 'scrap', elev: 5, relief: .8, wear: .7, temp: 22, sky: ['#5a7f8c', '#b9ae98', '#dcb389'], far: [.06, .35, .15, '#6b4334'], air: { cloud: .25 },
    kinds: { rain: 3, storm: 2, fog: 1, dust: 1 }, hum: 'creaks',
    grow: [['heap', 9, 13, 150, 1.2, .7, 2.2, { solid: [2, 1.4] }], ['bale', 0, 10, 40, 1, .95, 1.05, { grid: [2.6, 9, .3, 10, 24], solid: [.6, 1.2] }], ['coil', 34, 4.8, 46, 1.5, .7, 1.8], ['pebbles', 40, 4.4, 40, 1.3, .7, 1.8], ['greytuft', 30, 5, 50, 1.4, .6, 1.1], ['crane', .4, 48, 130, 1, .85, 1.25, { solid: [1.6, 17] }]] },
  orchard: { g: ['#b3a07c', '#8f7d5b'], rock: '#7d6a4e', det: [.25, .35, .1, .2], glint: 0, sand: .2, over: 'dirt', off: 'grass', elev: 2, relief: .7, wear: .45, temp: 18, sky: ['#6f95a5', '#cfceb0', '#efdca6'], far: [.03, 0, .1, '#857654'], air: { fog: .03 },
    kinds: { rain: 3, fog: 3, storm: 1, dust: 1 }, hum: 'branches',
    grow: [['fruit', 0, 11, 120, 1, .85, 1.15, { grid: [6.6, 7, .78, 12, 92], solid: [.18, 2.5] }], ['fruit2', 0, 11, 120, 1, .85, 1.15, { grid: [6.6, 7, .5, 12, 92, 3], solid: [.18, 2.5] }], ['stump', 5, 9, 60, 1, .8, 1.2, { solid: [.3, .5] }], ['basket', 6, 9, 50, 1.2, .9, 1.1], ['ladder', 1.2, 11, 40, 1, .9, 1.1], ['tuft', 110, 4.6, 60, 1.5, .5, 1.1], ['greytuft', 60, 5, 60, 1.4, .6, 1]] },
  canyon: { g: ['#c4683f', '#d58d5c'], rock: '#b4532f', det: [.7, .1, .25, 1.3], glint: 0, sand: .36, over: 'sand', off: 'dirt', elev: 14, relief: 1.1, wear: .4, temp: 30, sky: ['#3f78ad', '#b3bfc0', '#f0bd8c'], far: [.11, .95, 0, '#9c4a30'], air: {},
    kinds: { dust: 3, heat: 2, storm: 2, rain: 1 }, hum: 'hollow',
    grow: [['hoodoo', 3, 17, 60, 1, .7, 1.5, { solid: [1.6, 7] }], ['redrock', 16, 8, 60, 1.4, .4, 2.2, { solid: [1.3, 1.2] }], ['redslab', 6, 10, 60, 1.2, .6, 1.8, { solid: [1.7, 1] }], ['sage', 14, 6, 40, 1.3, .5, 1], ['tuft', 50, 4.7, 40, 1.5, .5, 1], ['pebbles', 46, 4.4, 40, 1.4, .8, 2]] },
  marsh: { g: ['#5b5a3a', '#3d412c'], rock: '#38382c', det: [.1, .3, 0, 0], glint: 0, sand: .22, over: 'mud', off: 'mud', elev: -14, relief: .035, wear: .75, temp: 11, sky: ['#5f7a7c', '#9aa79a', '#b3b69c'], far: [.03, 0, .4, '#4c5548'], air: { fog: .24, cloud: .5, wet: .35 },
    kinds: { fog: 4, rain: 4, storm: 2 }, hum: 'marsh',
    grow: [['reeds', 120, 5.4, 60, 1.3, .7, 1.4, { wet: 1 }], ['drowned', 9, 11, 140, 1.2, .7, 1.4, { solid: [.35, 4] }], ['lily', 15, 9, 70, 1.2, .8, 1.5, { float: 1 }], ['mossrock', 8, 7, 70, 1.3, .5, 1.6, { solid: [.8, .8] }], ['pipe', 1.2, 10, 40, 1, .8, 1.5, { solid: [1, 1] }], ['greytuft', 90, 4.7, 50, 1.5, .8, 1.5]] },
  solar: { g: ['#9d977d', '#7f7b62'], rock: '#7c745e', det: [.5, .2, 0, .1], glint: 0, sand: .24, over: 'dirt', off: 'dirt', elev: 3, relief: .9, wear: .15, temp: 24, sky: ['#2f6fb0', '#9cc3dc', '#dbe0d2'], far: [.026, 0, .1, '#6f7f8f'], air: {},
    kinds: { heat: 2, rain: 2, hail: 3, storm: 1 }, hum: 'panels',
    grow: [['panel', 0, 11, 44, 1, 1, 1, { grid: [6.4, 8.6, .94, 13, 40], still: 1, solid: [.2, 2] }], ['panelfar', 0, 44, 210, 1, 1, 1, { grid: [6.4, 8.6, .97, 45, 205], still: 1 }], ['deadpanel', 1.6, 9, 40, 1, .9, 1.1, { solid: [1, .4] }], ['crate', 2.5, 7, 12, 1, .9, 1.2, { solid: [.4, 1] }], ['tuft', 40, 4.7, 40, 1.5, .5, .9], ['greytuft', 40, 4.7, 40, 1.5, .5, .9], ['pebbles', 26, 4.4, 40, 1.4, .6, 1.3]] },
  snow: { g: ['#e9eff5', '#cfdbe8'], rock: '#4d525c', det: [0, 0, .55, .35], glint: .35, sand: .46, over: 'snow', off: 'snow', elev: 50, relief: 1.5, wear: .5, temp: -9, sky: ['#5d8bb5', '#b6cbda', '#dfe6ea'], far: [.17, 0, 1, '#66768c'], air: { snow: .16, cloud: .35, ice: 1, wet: .42 },
    kinds: { snow: 5, fog: 1, hail: 1 }, hum: 'snowhush',
    grow: [['pine', 26, 9, 210, 1.2, .8, 2, { solid: [.25, 5] }], ['deadpine', 8, 9, 120, 1.2, .7, 1.4, { solid: [.2, 5] }], ['snowrock', 13, 8, 150, 1.4, .5, 2.6, { solid: [1, 1] }], ['bricks', 1.3, 8, 18, 1, .8, 1.3, { solid: [1.4, 2] }], ['stake', 0, 5, 5.4, 1, 1, 1, { edge: 16 }], ['fence', .8, 9, 22, 1, .9, 1.1]] },
  glass: { g: ['#dcb872', '#c79a55'], rock: '#8fae7c', det: [.1, 0, 1.2, .1], glint: .9, sand: .52, over: 'sand', off: 'sand', elev: 8, relief: .9, wear: .3, temp: 34, sky: ['#3b5f96', '#a7bfa4', '#ecd79a'], far: [.05, 0, .35, '#a07b4a'], air: { heat: .25, dust: .04 },
    kinds: { dust: 5, storm: 3, heat: 2 }, hum: 'glassy',
    grow: [['shards', 11, 9, 110, 1.3, .6, 2, { solid: [.5, 2] }], ['strike', 5, 10, 90, 1.1, .8, 1.7, { solid: [.25, 3] }], ['puddleglass', 9, 6, 60, 1.2, .6, 1.8], ['goldrock', 8, 8, 120, 1.4, .5, 1.8, { solid: [.8, .7] }], ['tuft', 34, 4.8, 50, 1.4, .7, 1.4]] },
};
SHAPES.panelfar = ['panel', k => { k.box(.12, 2, .12, '#8f8b82', 0, 1, 0); k.box(3.5, .05, 7.3, (p, n) => n.y > .5 ? '#19325f' : '#a9a69c', 0, 2.22, 0); }];
const IDS = Object.keys(BIOMES), B = IDS.map(id => { const b = BIOMES[id], c = h => new T.Color(h); return { ...b, id, c1: c(b.g[0]), c2: c(b.g[1]), c3: c(b.rock), top: raw(b.sky[0]), mid: raw(b.sky[1]), hor: raw(b.sky[2]), farc: raw(b.far[3]) }; });
const N = Object.fromEntries(IDS.map((id, i) => [id, i])), order = [{ a: N.scrub, z0: -Infinity, z1: 0 }]; let bag = [];
function region(z) {                                                   // the list grows as far as anyone asks; always the same for one seed
  if (!bag.r) { bag.r = rng(seedOf(1, 900)); order[0].z1 = 4200 + bag.r() * 900; }
  while (order[order.length - 1].z1 <= z) {
    const last = order[order.length - 1]; if (!bag.length) { const r = bag.r; bag = IDS.map((_, i) => i).filter(i => order.length > 2 || (i !== N.scrub && i !== N.snow && i !== N.glass)); if (order.length < 3) for (const i of [N.scrub, N.snow, N.glass]) bag.push(i); bag.r = r; }
    let n = floor(bag.r() * min(bag.length, order.length < 3 ? 4 : 5)); if (bag[n] === last.a) n = (n + 1) % bag.length; const a = bag[n] === last.a ? (last.a + 1) % B.length : bag.splice(n, 1)[0]; order.push({ a, z0: last.z1, z1: last.z1 + 4000 + bag.r() * 5000 });
  }
  let lo = 0, hi = order.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (order[m].z1 <= z) lo = m + 1; else hi = m; } return lo;
}
const mx = { a: 0, b: 0, k: 0 }, mx0 = { ...mx }; function mixAt(z, o = mx) { const i = region(z), s = order[i]; o.k = z > s.z1 - BLEND ? (z - s.z1 + BLEND) / BLEND : 0; if (o.k > 0) region(s.z1 + 1); o.a = s.a; o.b = o.k > 0 ? order[i + 1].a : s.a; return o; }
const blend = (m, f) => { const x = f(B[m.a]); return m.k > 0 ? lerp(x, f(B[m.b]), smooth(0, 1, m.k)) : x; };
G.biome = z => { const m = mixAt(z), i = region(z); return { id: B[m.a].id, next: B[order[i + 1] ? order[i + 1].a : (region(order[i].z1 + 1), order[i + 1].a)].id, k: m.k }; };

/* =====================================================================================================================
   THE ROAD
   ===================================================================================================================== */
const spline = (z, S, s) => { const q = z / S, i = floor(q), t = q - i, u = 1 - t, h = k => rnd(i + k, s) * 2 - 1; return (h(-1) * u * u * u + h(0) * (3 * t * t * t - 6 * t * t + 4) + h(1) * (3 * u * u * u - 6 * u * u + 4) + h(2) * t * t * t) / 6; };
const ease = t => { t = clamp(t); return t * t * t * (10 - 15 * t + 6 * t * t); }, calm = z => smooth(50, 800, abs(z));
const bends = new Map(), feats = new Map();
function bendOf(c) {                                                   // one possible nasty bend per 1152 m: out, maybe hold, and back, so the road always heads for +z
  let b = bends.get(c); if (b !== undefined) return b; const r = rng(seedOf(c, 11)); b = null;
  if ((c >= 1 || c <= -2) && r() < .6) { const chic = r() < .25, L = chic ? 62 : 78 + r() * 70, rad = 44 + r() * r() * 90, H = (chic ? 11 : min(46, L * L / (5.77 * rad))) * (r() < .5 ? -1 : 1), hold = chic || r() < .4 ? 0 : 60 + r() * 260, z0 = c * BEND + 80 + r() * (BEND - 160 - 2 * L - hold); b = { z0, L, H, z1: z0 + L + hold, end: z0 + 2 * L + hold, rad }; }
  bends.set(c, b); return b;
}
G.roadX = z => { const b = bendOf(floor(z / BEND)); return calm(z) * (spline(z, 900, 1) * 210 + spline(z, 260, 2) * 34 + spline(z, 110, 3) * 5) + (b ? b.H * (ease((z - b.z0) / b.L) - ease((z - b.z1) / b.L)) : 0); };
G.roadW = HALF * 2; G.earth = z => { const m = mixAt(z); return '#' + B[m.a].c1.clone().lerp(B[m.b].c1, m.k).getHexString(); };      // the colour of the ground there
const slopeX = z => G.roadX(z + .5) - G.roadX(z - .5);
let pit = null, pitKey = ''; const pitR = (x, z) => pit ? hypot(x - pit.x, z - pit.z) : 1e9;      // the hole the machine leaves, see below
function feat(z) { const f = feat0(z); return pit?.r && f?.t === 'bridge' && abs(f.z - pit.z) < f.hw + pit.r * 1.5 ? null : f; }
function feat0(z) {                                                    // one possible surprise per 512 m
  const c = floor(z / CELL); let f = feats.get(c); if (f !== undefined) return f; const r = rng(seedOf(c, 21)), q = r(), zc = c * CELL + 130 + r() * 252; f = null;
  if (c >= 1 || c <= -2) {
    if (q < .17) f = { t: 'crest', z: zc, h: 1.5 + r() * 1.5, L: 25 + r() * 14 }; else if (q < .29) f = { t: 'dip', z: zc, h: -1.3 - r() * 1.3, L: 24 + r() * 14 }; else if (q < .43) f = { t: 'bridge', z: round(zc), n: 7 + floor(r() * 7), D: 5 + r() * 4 }; else if (q < .54) f = { t: 'rough', z: zc, L: 24 + r() * 16 }; else if (q < .68) f = { t: 'drift', z: zc, L: 26 + r() * 40 }; else if (q < .8) f = { t: 'broken', z: zc, L: 40 + r() * 60 };
    if (f?.t === 'bridge') { f.hw = f.n * 2; f.L = f.hw; if (B[mixAt(zc, mx0).a].id === 'salt') f = null; } if (f && (f.t === 'bridge' || f.t === 'crest') && abs(slopeX(f.z + f.L + 12) - slopeX(f.z - f.L - 12)) > .22) f = null;
  }
  feats.set(c, f); return f;
}
const wide = (z, f) => { const t = 1 - ((z - f.z) / f.L) ** 2; return t > 0 ? t * t * t : 0; };
const lineOf = (k, km, d) => { const f = G.line?.[k]; return typeof f === 'function' ? clamp(+f(km) || 0) : d; };      // baked into heights and colours, so only ever a function of absolute z
const baseY = (z, m) => blend(m, b => b.elev) + blend(m, b => b.relief) * spline(z, 700, 4) * 21 * calm(z);
const SHORE = WATER + .42, dry = (y, k) => { const s = SHORE - 5 * (1 - smooth(0, .15, k)); return y > s + 1.5 ? y : s + .12 * Math.log(1 + Math.exp((y - s) / .12)); };      // in the swamp the road never dips under the water: it flattens out a hand above it. k: how much of the land is swamp
const roadY = (z, m = mixAt(z)) => { const f = feat(z), y = baseY(z, m) + calm(z) * blend(m, b => b.relief) * spline(z, 190, 5) * 3.4 + (f && (f.t === 'crest' || f.t === 'dip') ? f.h * wide(z, f) : 0); const k = (B[m.a].id === 'marsh' ? 1 - m.k : 0) + (B[m.b].id === 'marsh' ? m.k : 0); return k > 0 ? dry(y, k) : y; };
const wearOf = (z, m) => { const f = feat(z); let w = clamp(blend(m, b => b.wear) * .75 + spline(z, 150, 6) * .8); if (f && (f.t === 'broken' || f.t === 'rough')) w = max(w, smooth(0, .3, wide(z, f))); return w * (1 - lineOf('smooth', z / 1000, 0)) * smooth(20, 200, abs(z)); };
const coverOf = (u, z, m) => { const f = feat(z), s = blend(m, b => b.sand); let c = s * 1.25 - .52 + .5 * vn(z / 58, 3.3, 61) + .34 * vn(u / 2.6, z / 8, 62) + .2 * smooth(1.6, 3.6, abs(u)); if (f?.t === 'drift') c += .75 * smooth(0, .4, wide(z, f)) * (.6 + .5 * vn(u / 3, z / 14, 63)); return clamp(c * smooth(15, 120, abs(z)) * (1 - .55 * lineOf('smooth', z / 1000, 0))); };
// how far the ground reaches in under the deck: enough for the corner of a deck that crosses at an angle (and never close to a whole metre, where the grid has its own rows)
const insetOf = f => f.ins ||= (() => { const s = max(abs(slopeX(f.z - f.hw)), abs(slopeX(f.z + f.hw))), n = .2 + 3.5 * s / sqrt(1 + s * s); return [.3, .7, 1.3, 1.7, 2.3, 2.7, 3.3].find(v => v >= n) || 3.3; })();
const slabs = f => f.slabs ||= (() => { const r = rng(seedOf(f.z, 31)), km = abs(f.z) / 1000, out = []; let lost = false; for (let i = 0; i < f.n; i++) { const mid = i > 1 && i < f.n - 2, q = r(); let s = 3; if (mid && !lost) { if (q < .06 && km > 14) s = 0; else if (q < .24 && km > 5) s = r() < .5 ? 1 : 2; } lost = s !== 3; out.push({ s, z: f.z - f.hw + 2 + i * 4, dip: (r() - .5) * .05, roll: (r() - .5) * .006 }); } return out; })(), holed = f => slabs(f).some(s => s.s !== 3), joint = (f, i) => roadY(f.z - f.hw + i * 4) + .006 + (i > 0 && i < f.n ? slabs(f)[i].dip * .6 : 0);      // 3 whole, 1 left half only, 2 right half only, 0 gone

/* =====================================================================================================================
   THE GROUND: height lattice per chunk. zones: 0 along the road, 1 right side, 2 left side
   ===================================================================================================================== */
const U0 = [-14, -11, -8.8, -7, -5.6, -4.6, -3.9, -3.5, -3, -2.5, -2, -1.5, -1, -.5, 0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 3.9, 4.6, 5.6, 7, 8.8, 11, 14], U2 = [14, 17, 20.5, 25, 30, 36, 43, 51, 61, 73, 88, 106, 128, 155, 188, 224, 262, 302, 344, 388, 440, 510, 600, FAR], U1 = U2.map(u => -u).reverse(), COLS = [U0, U1, U2], NC = COLS.map(u => u.length);
const sm = smooth, terrace = t => { const q = clamp(t) * 4, i = floor(q); return (i + sm(.5, 1, q - i)) / 4; };
const SHAPE = {
  scrub: (x, z, d) => (vn(x / 90, z / 90, 1) - .36) * 9 * sm(14, 95, d) + (d < 60 ? (vn(x / 17, z / 17, 2) - .4) * 1.1 * sm(8, 20, d) : 0) + sm(.60, .66, vn(x / 210, z / 260, 3)) * 30 * sm(165, 230, d),
  salt: (x, z, d) => -.22 * sm(5, 10, d) + sm(.74, .8, vn(x / 230, z / 230, 4)) * 16 * sm(260, 330, d),
  scrap: (x, z, d) => vn(x / 44, z / 44, 5) ** 2 * 24 * sm(15, 62, d) + (d < 80 ? vn(x / 9, z / 9, 6) * 1.5 * sm(8, 18, d) : 0),
  orchard: (x, z, d) => (vn(x / 140, z / 140, 7) - .4) * 8 * sm(18, 120, d),
  canyon: (x, z, d, u) => { const w = 19 + 34 * vn(z / 62, u < 0 ? 1 : 9, 8) + 60 * sm(.62, .85, vn(z / 280, u < 0 ? 3 : 5, 9)); return 48 * terrace((d - w) / 46) + (vn(x / 34, z / 34, 10) - .4) * 5 * sm(w - 6, w + 16, d) + (d < 50 ? vn(x / 8, z / 8, 11) * .8 * sm(9, 18, d) : 0); },
  marsh: (x, z, d) => -.42 * sm(4.4, 7.5, d) + (vn(x / 30, z / 30, 12) - .52) * 2.6 * sm(6.5, 18, d) + sm(.7, .85, vn(x / 160, z / 160, 13)) * 7 * sm(130, 220, d),
  solar: (x, z, d) => (vn(x / 160, z / 130, 14) - .5) * 15 * sm(18, 130, d),
  snow: (x, z, d, u) => { const up = sm(-.25, .25, spline(z, 1500, 15) * 2 + (u < 0 ? .35 : -.35)); return .7 * sm(4.7, 6, d) * sm(9.5, 7, d) + lerp(-34, 78, up) * sm(12, 250, d) * (.55 + .7 * vn(x / 110, z / 110, 16)) + (d < 120 ? (vn(x / 21, z / 21, 17) - .4) * 3 * sm(10, 26, d) : 0); },
  glass: (x, z, d) => { const n = 1 - abs(vn(x / 88 + z / 260, z / 70 + x / 300, 18) * 2 - 1); return n * n * 17 * sm(12, 58, d) + (d < 60 ? vn(x / 13, z / 20, 19) * .9 * sm(5.5, 14, d) : 0); },
}, shapes = IDS.map(id => SHAPE[id]);

/* ---------- side roads: a gravel track that leaves the road at an angle and heads out into the land. Some swing back to the road, some just stop. One possible per 4096 m, so nothing ever has to look further than its own cell ---------- */
const TRAIL = 4096, CLEAR = 62, HALFT = 2.7, BOW = 95, END = 46, trails = new Map();          // CLEAR: closer to the road than this it is still a junction, where nobody builds. BOW: metres it takes to turn away. END: how far past a dead end the ground still belongs to it
const away = (q, s) => q <= 0 ? 0 : q < BOW ? s * BOW * (q / BOW) ** 3 * (1 - q / BOW / 2) : s * (q - BOW / 2), lower = (a, b, k) => min(a, b) - max(k - abs(a - b), 0) ** 3 / (6 * k * k);      // turns off, then runs straight out; and the lower of two such lines, with the corner rounded
const last = (t, z) => t.end ? min(z, t.z1) : z;                       // behind a dead end everything stays as it is at its last metre
const offAt = (t, z) => { z = last(t, z); if (z <= t.z0 || !t.end && z >= t.z1) return 0; let o = away(z - t.z0, t.s0); if (!t.end) o = lower(o, away(t.z1 - z, t.s1), 80); o = lower(o, t.D, 90); return max(0, o + smooth(60, 190, o) * (spline(z, 170, 82) * 38 + spline(z, 64, 83) * 7)); }, trailX = (t, z) => G.roadX(last(t, z)) + t.side * offAt(t, z), slopeT = (t, z) => { if (t.end) z = min(z, t.z1 - .5); return trailX(t, z + .5) - trailX(t, z - .5); };
function trailOf(c) {
  let t = trails.get(c); if (t !== undefined) return t; t = null; if (c >= 0) { const r = rng(seedOf(c, 81)), want = c < 2 ? 1 : r();
    const dead = r() < .5; if (c < 2 || want < .8) for (let n = 0; n < 60 && !t; n++) { const far = 170 + r() * 220, s0 = .85 + r() * .65, s1 = .85 + r() * .65, on = r() < .4 ? 60 + r() * 180 : 0, len = far / s0 + BOW / 2 + on + (dead ? 0 : far / s1 + BOW / 2), z0 = c * TRAIL + 40 + r() * (TRAIL - 90 - END - len), q = { c, z0, z1: z0 + len, D: dead && !on ? far + 200 : far, s0, s1, side: r() < .5 ? -1 : 1, end: dead }; if (z0 < 1700) continue; let ok = true, h0 = null;
      for (let z = q.z0 + 8; ok && z < q.z1; z += 16) { const s = slopeT(q, z), h = atan(s); if (abs(s) > 1.9 || offAt(q, z) > 440 || h0 !== null && abs(h - h0) > .4) ok = false; h0 = h; }
      for (let z = q.z0 - 40; ok && z < q.z1 + 40; z += 16) { const o = offAt(q, z), g = feat(z), b = bendOf(floor(z / BEND)); if (g?.t === 'bridge' && abs(z - g.z) < g.hw + 16 && o < 98 || o < CLEAR && b && z > b.z0 - 10 && z < b.end + 10) ok = false; } if (ok) t = q; } }
  trails.set(c, t); return t;
}
const trailAt = z => { const t = trailOf(floor(z / TRAIL)); return t && z > t.z0 && z < t.z1 + (t.end ? END : 0) ? t : null; };
// its own heights every 8 m: the land as it lies, smoothed, level where something stands beside it (G.stands), and never steeper than a tired car can climb
function trailY(t, z) {
  if (!t.y) { const n = floor((t.z1 - t.z0) / 8) + 2, zs = Array.from({ length: n }, (_, i) => t.z0 + i * 8), y = zs.map(q => { const o = offAt(t, q), w = smooth(10, 26, o); let h = natural(trailX(t, q), q); const m = mixAt(q); if (B[m.a].id === 'marsh' || B[m.b].id === 'marsh') h = max(h, WATER + .7); return lerp(roadY(q) - .1, h, w); }), near = zs.map(q => offAt(t, q) < 10), st = zs.map(q => 8 * sqrt(1 + slopeT(t, q) ** 2) * .085);
    const soft = k => { for (let p = 0; p < k; p++) for (let i = 1, a = y[0]; i < n - 1; i++) { const b = y[i]; if (!near[i]) y[i] = (a + b * 2 + y[i + 1]) / 4; a = b; } }; soft(30); const on = G.stands?.(t) || []; for (let k = on.length ? 7 : 1; k--;) {      // level, then not too steep, and again, until both are true
      for (const [z, r] of on) { let h = 0, m = 0; for (let i = 0; i < n; i++) if (abs(zs[i] - z) < r + 45) { h += y[i]; m++; } h /= m || 1; for (let i = 0; i < n; i++) if (!near[i]) y[i] = lerp(h, y[i], smooth(r + 45, r + 115, abs(zs[i] - z))); }
      for (let i = 1; i < n; i++) if (!near[i]) y[i] = clamp(y[i], y[i - 1] - st[i], y[i - 1] + st[i]); for (let i = n - 2; i > 0; i--) if (!near[i]) y[i] = clamp(y[i], y[i + 1] - st[i], y[i + 1] + st[i]); }
    soft(8); t.y = y; }
  const q = clamp((z - t.z0) / 8, 0, t.y.length - 1.001), i = floor(q); return lerp(t.y[i], t.y[i + 1], q - i);
}
const trailGap = (x, z) => { const t = trailAt(z); if (!t) return 1e9; const s = slopeT(t, z), g = abs(x - trailX(t, z)) / sqrt(1 + s * s); if (!t.end || z < t.z1 - 20) return g; const e = hypot(x - trailX(t, t.z1), z - t.z1); return min(z > t.z1 ? e : g, max(0, e - 7)); };      // a dead end is wide enough to turn round in
const fields = new Map();
const ctxOf = z => { const m = mixAt(z, { a: 0, b: 0, k: 0 }), dx = slopeX(z), f = feat(z), t = trailAt(z), sl = t ? slopeT(t, z) : 0; return { t, tx: t ? trailX(t, z) : 0, sl, ts: sqrt(1 + sl * sl), z, m, k: smooth(0, 1, m.k), rx: G.roadX(z), s: sqrt(1 + dx * dx), yr: roadY(z, m), yf: baseY(z, m), wear: wearOf(z, m), f }; };
function holesOf(i) {
  const z0 = i * CH, r = rng(seedOf(i, 41)), out = [], w = wearOf(z0 + 64, mixAt(z0 + 64)), n = floor(w * w * 9 + r() * w * 3.5);
  if (abs(z0 + 64) < 200) return out; for (let j = 0; j < n; j++) { const z = z0 + 6 + r() * (CH - 12), c = feat(z), big = r() < .16; if (c?.t === 'bridge' && abs(z - c.z) < c.hw + 5) continue; if (r() > wearOf(z, mixAt(z)) * 1.6) continue; out.push(big ? { z, u: r() < .5 ? -1.75 : 1.75, r: .95 + r() * .5, w: 1.6, d: .1 + r() * .05 } : { z, u: (r() - .5) * 6, r: .36 + r() * r() * .75, w: 1, d: .055 + r() * .085 }); } return out;
}
function field(i) {
  let f = fields.get(i); if (f) return f; const z0 = i * CH, holes = holesOf(i), zs = []; for (let q = 0; q <= CH; q += 2) zs.push(q);
  for (const h of holes) for (const o of [-1.05, -.55, 0, .55, 1.05]) zs.push(h.z - z0 + o * h.r);
  for (const z of [z0 + 1, z0 + CH - 1]) { const c = feat(z); if (c?.t === 'bridge') for (const e of [-1, 1]) for (const o of [-6, -3, -1.2, -.4, insetOf(c), insetOf(c) + .2, insetOf(c) + .6]) zs.push(c.z + e * (c.hw - o) - z0); if (c?.t === 'rough') for (let q = c.z - c.L; q < c.z + c.L; q += .55) zs.push(q - z0); }
  zs.sort((a, b) => a - b); const rows = []; for (const z of zs) { if (z < 0 || z > CH) continue; const l = rows[rows.length - 1]; if (rows.length && z - l < .16) { if (z % 2 === 0) { if (l % 2 !== 0) rows[rows.length - 1] = z; else rows.push(z); } continue; } rows.push(z); }
  const outer = Array.from({ length: CH / 8 + 1 }, (_, q) => q * 8), zone = (t, z) => ({ zs: Float64Array.from(z), nr: z.length, nc: NC[t], us: COLS[t], c: z.map(q => ctxOf(z0 + q)), X: new Float64Array(z.length * NC[t]), H: new Float32Array(z.length * NC[t]).fill(NaN) });
  f = { i, z0, holes, z: [zone(0, rows), zone(1, outer), zone(2, outer)], used: 0 };
  for (const t of [1, 2]) { const o = f.z[t]; for (let r = 0; r < o.nr; r++) for (let c = 0; c < o.nc; c++) o.X[r * o.nc + c] = o.c[r].rx + o.us[c] * o.c[r].s; }
  const n = f.z[0], at8 = n.at8 = new Int32Array(CH / 8 + 1); for (let r = 0; r < n.nr; r++) { const z = n.zs[r], q = min(CH / 8 - 1, floor(z / 8)), t = z / 8 - q, a = f.z[1], b = f.z[2], c = n.c[r]; if (z % 8 === 0) at8[z / 8] = r;
    const eL = lerp(a.X[q * a.nc + a.nc - 1], a.X[(q + 1) * a.nc + a.nc - 1], t) - (c.rx - NEAR * c.s), eR = lerp(b.X[q * b.nc], b.X[(q + 1) * b.nc], t) - (c.rx + NEAR * c.s); for (let j = 0; j < n.nc; j++) { const u = n.us[j], w = clamp((abs(u) - 5) / (NEAR - 5)); n.X[r * n.nc + j] = c.rx + u * c.s + (u < 0 ? eL : eR) * w; } }
  fields.set(i, f); if (fields.size > 64) for (const [k, o] of fields) { if (!chunks.has(k) && abs(k - i) > 3) { fields.delete(k); if (fields.size < 48) break; } } return f;
}
/* ---------- level ground asked for by others: G.flat.push({ x, z, r, y, soft }) in absolute metres. With sink: level across, but it climbs with the road, that much below it ---------- */
G.flat = []; let flatRef = G.flat, flatN = 0, flatLast = null, flats = new Map();
const flatReach = f => f.r + (f.soft ?? max(7, f.r * .7)) + 30;
function syncFlats() {
  const old = flats; flats = new Map(); flatRef = G.flat; flatN = G.flat.length; flatLast = G.flat[flatN - 1]; const hit = new Set();
  for (const f of G.flat) { if (pit?.r && hypot(f.x - pit.x, f.z - pit.z) - f.r < pit.r * 1.3) continue; f.y ??= (f.auto = 1, natural(f.x, f.z)); const q = flatReach(f); for (let i = floor((f.z - q) / CH); i <= floor((f.z + q) / CH); i++) { if (!flats.has(i)) flats.set(i, []); flats.get(i).push(f); } }
  for (const [i, l] of flats) { const o = old.get(i) || []; if (l.length !== o.length || l.some((f, k) => f !== o[k])) hit.add(i); } for (const i of old.keys()) if (!flats.has(i)) hit.add(i);
  for (const i of hit) { const f = fields.get(i); if (f) for (const z of f.z) z.H.fill(NaN); const c = chunks.get(i); if (c && (c.stage > 0 || c.gen)) c.stale = true; }
}
const flatsOk = () => { if (G.flat !== flatRef || G.flat.length !== flatN || G.flat[flatN - 1] !== flatLast) syncFlats(); };
const taken = (x, z, pad = 0) => pit && pitR(x, z) < max(pit.r * 1.22, pit.bare || 0) || inFlat(x, z, pad) || G.onRails?.(x, z, pad) || trailGap(x, z) < HALFT + 1 + pad;                       // somebody's ground, or a track
const inFlat = (x, z, pad = 0) => { for (const f of flats.get(floor(z / CH)) || []) if (hypot(x - f.x, z - f.z) < f.r + pad) return f; return null; };

const gapOf = (z, d, f) => { if (f?.t !== 'bridge') return 0; const q = f.hw - insetOf(f) - abs(z - f.z), w = lerp(.68, 9, sm(4.2, 15, d)); return q <= 0 ? 0 : f.D * clamp(q / w) * (1 - sm(38, 96, d)); };
const holeAt = (u, z, hs) => { let m = 0; for (const h of hs) { const a = hypot((u - h.u) / h.w, z - h.z) / h.r; if (a < 1) m = max(m, h.d * sm(1, .35, a)); } return m; };
function land(x, z, u, c, cell, useFlat) {                             // height next to the road
  const d = abs(u), m = c.m; let rel = shapes[m.a](x, z, d, u); if (m.k > 0) rel = lerp(rel, shapes[m.b](x, z, d, u), c.k);
  let y = lerp(c.yr, c.yf, sm(16, 105, d)) - .06 - .22 * sm(4.3, 6.2, d) * sm(11, 7, d) + rel + (d < 40 ? (vn(x / 2.7, z / 2.7, 20) - .5) * .2 * sm(4.2, 8, d) : 0) + sm(520, FAR, d) ** 2 * (34 + 40 * vn(x / 120, z / 120, 21)); y -= gapOf(z, d, c.f);
  if (useFlat && c.t) { const q = abs(x - c.tx) / c.ts, r = 3.6 + cell * .7, w = (1 - sm(r, r + 12 + cell, q)) * sm(4.4, 8, d) * (c.t.end ? 1 - sm(12, END, z - c.t.z1) : 1); if (w > 0) y = lerp(y, trailY(c.t, last(c.t, z) + clamp((x - c.tx) * c.sl / (c.ts * c.ts), -40, 40)), w); }      // level across the track, whichever way it runs
  let top = 1e9; if (useFlat) for (const f of flats.get(floor(z / CH)) || flats.get(floor(z / CH) - 1) || []) { const q = hypot(x - f.x, z - f.z), r = f.r + cell, w = (1 - sm(r, r + (f.soft ?? max(7, f.r * .7)), q)) * sm(4.4, 8, d); if (f.sink !== undefined && q < r) top = c.yr - f.sink; if (w > 0) y = lerp(y, f.sink === undefined ? f.y : c.yr - f.sink, w); }
  return min(y, top);
}
function ground(x, z, u, c, f, cell) {
  const d = abs(u); if (d > 3.95) return land(x, z, u, c, cell, true); let y = c.yr - d * .012 - (d > 3.6 ? .055 : 0);
  const swept = c.f?.t === 'bridge' ? sm(.5, 6, abs(z - c.f.z) - c.f.hw) : 1; y -= holeAt(u, z, f.holes) * swept; y += (vn(x / 1.7, z / 2.3, 23) - .5) * .05 * c.wear * swept; const cv = coverOf(u, z, c.m) * swept; y += sm(.5, .95, cv) * (.05 + .14 * vn(u / 2, z / 5, 24)); if (c.f?.t === 'rough') y += sin(z * TAU / 2.2) * .032 * sm(0, .3, wide(z, c.f)); if (flats.get(f.i)?.some(o => o.sink !== undefined && hypot(x - o.x, z - o.z) < o.r)) y = min(y, c.yr); return y - gapOf(z, d, c.f);
}
/* ---------- the hole the machine leaves: G.edge.pit = { x, z, r, d, gone, at } (goal.js, kept in the save). Always the whole hole: houses in it are gone (places.js), a bridge in it is gone (feat). Its rim is lower where the road goes in and out, one can drive through.
   The lattice of the chunks is far too coarse for it, so the hole has a fine ground of its own (crater) and theirs lies sunk below it. H of a vertex is the ground without the hole, lookup adds it ---------- */
const PIT = { r: 44, d: 9, end: 1.5 };                                  // end: how many radii out the rim has run out
const dig = (x, z) => { if (!pit?.r) return 0; let q = pitR(x, z) / pit.r; if (q >= PIT.end) return 0; const a = q * pit.r > .01 ? 1 / (q * pit.r) : 0, X = (x - pit.x) * a, Z = (z - pit.z) * a, calm = sm(PIT.end, 1.1, q); q *= 1 + (vn(X * 2.6 + 9, Z * 2.6 + 9, 94) - .5) * .20 * calm; const u = abs(edgeOf(x, z)), way = lerp(.14, 1, sm(7, 19, u)); return -pit.d * (1 - sm(lerp(-.12, .14, way), 1, q)) + 4.6 * way * sm(.66, 1, q) * sm(PIT.end, 1, q) * calm ** .5 * (.7 + .6 * vn(X * 7, Z * 7, 95)) + ((vn(x / 5, z / 5, 91) - .5) * 1.2 + (vn(x / 1.9, z / 1.9, 96) - .5) * .35) * calm * lerp(.25, 1, way) * sm(0, .3, q); };
const below = (x, z) => pit?.r ? -4 * sm(1.42, 1.2, pitR(x, z) / pit.r) : 0;
// what the fire did to the colour of the ground: rays far out, light rubble on the rim, black glass at the bottom. c: r, g, b
function burn(x, z, c) { if (!pit?.r) return; const R = pitR(x, z), q = R / pit.r; if (q > 4.4) return; const X = (x - pit.x) / max(R, .1), Z = (z - pit.z) / max(R, .1), ray = vn(X * 4.5 + 20, Z * 4.5 + 20, 97) * .7 + vn(X * 13 + 5, Z * 13 + 5, 98) * .3, k = sm(1.5 + ray * 2.8, .95, q + (vn(x / 6, z / 6, 92) - .5) * .3) ** .5 * .94, rim = sm(.7, .95, q) * sm(1.45, 1.02, q) * (.35 + .65 * vn(x / 3.1, z / 3.1, 99)), glass = sm(.42, .12, q) * .8, g = (c[0] + c[1] + c[2]) / 3; const to = [.052, .044, .038]; for (let i = 0; i < 3; i++) c[i] = lerp(lerp(lerp(c[i], c[i] * .10 + to[i] * .25, k), lerp(g, c[i], .5) * .27 + to[i], rim * .75), [.016, .026, .018][i], glass); }
let hole = null; function crater() {                                    // the fine ground: rings round the middle, wearing the same material as everything else
  if (hole) { hole.mesh.removeFromParent(); hole.mesh.geometry.dispose(); G.phys.removeRigidBody(hole.body); hole = null; } if (!pit?.r) return;
  const A = 176, N = 50, nv = A * N + 1, P = new Float32Array(nv * 3), Cc = new Float32Array(nv * 3), Rr = new Float32Array(nv * 4), Dd = new Float32Array(nv * 4), Ll = new Float32Array(nv * 4), Ge = new Float32Array(nv * 2), I = [], c3 = [0, 0, 0];
  const put = (k, x, z) => { const q = pitR(x, z) / pit.r, y = lookup(x, z), m = mixAt(z), e = 1.2, ny = 1 / sqrt(1 + ((lookup(x + e, z) - y) / e) ** 2 + ((lookup(x, z + e) - y) / e) ** 2), u = edgeOf(x, z), d = abs(u), kk = tint(x, z, y, ny, m, 1, c3), a = B[m.a], b = B[m.b], raw = sm(1.15, .8, q); P[k * 3] = x - pit.x; P[k * 3 + 1] = y; P[k * 3 + 2] = z - pit.z; for (let i = 0; i < 3; i++) Cc[k * 3 + i] = c3[i]; for (let i = 0; i < 4; i++) Dd[k * 4 + i] = lerp(lerp(a.det[i], b.det[i], kk), [1, .5, 0, .8][i], raw); Rr[k * 4] = u; Rr[k * 4 + 1] = max(d < 4.7 ? coverOf(u, z, m) : 1, 2.2 * sm(1.12, .8, q + (vn(x / 3, z / 3, 93) - .5) * .25)); Rr[k * 4 + 2] = wearOf(z, m); Rr[k * 4 + 3] = lerp(a.glint, b.glint, kk) * (1 - raw); Ll[k * 4] = lineOf('opacity', z / 1000, .25); Ge[k * 2] = roadY(z); };
  put(0, pit.x, pit.z); for (let j = 0; j < N; j++) for (let i = 0; i < A; i++) { const q = pit.r * PIT.end * ((j + 1) / N) ** .92, a = (i + j % 2 * .5) / A * TAU; put(1 + j * A + i, pit.x + sin(a) * q, pit.z + cos(a) * q); }
  for (let i = 0; i < A; i++) I.push(0, 1 + i, 1 + (i + 1) % A); for (let j = 0; j < N - 1; j++) for (let i = 0; i < A; i++) { const a = 1 + j * A + i, b = 1 + j * A + (i + 1) % A, o = j % 2 ? 1 : 0, c = 1 + (j + 1) * A + (i + o) % A, d = 1 + (j + 1) * A + (i + o + A - 1) % A; if (o) I.push(a, d, c, a, c, b); else I.push(a, c, b, a, d, c); }
  const g = new T.BufferGeometry(), at = (n, a, s) => g.setAttribute(n, new T.BufferAttribute(a, s)); at('position', P, 3); at('color', Cc, 3); at('aRoad', Rr, 4); at('aDet', Dd, 4); at('aLine', Ll, 4); at('aGen', Ge, 2); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere(); const mesh = new T.Mesh(g, M.ground), body = G.phys.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(pit.x - G.origin.x, 0, pit.z - G.origin.z)); mesh.position.set(pit.x - G.origin.x, 0, pit.z - G.origin.z); mesh.receiveShadow = true; mesh.userData.ghost = true; G.scene.add(mesh); body.userData = null; G.phys.createCollider(R.ColliderDesc.trimesh(P, new Uint32Array(I), R.TriMeshFlags.FIX_INTERNAL_EDGES).setFriction(.9).setCollisionGroups(GROUND), body); hole = { mesh, body };
}
let bareWas = 0; function dug() {
  const p = G.edge?.pit || null, key = p ? p.x + ' ' + p.z + ' ' + p.r : ''; const bareR = p?.bare || 0; if (key === pitKey) { if (bareR !== bareWas) { bareWas = bareR; pit = p; if (p) for (let i = floor((p.z - bareR) / CH); i <= floor((p.z + bareR) / CH); i++) { const c = chunks.get(i); if (c && (c.stage > 0 || c.gen)) c.stale = true; } } return; } bareWas = bareR; const old = pit; pitKey = key; pit = p; for (const o of [old, p]) if (o) for (let i = floor((o.z - 205) / CH); i <= floor((o.z + 205) / CH); i++) { fields.delete(i); const c = chunks.get(i); if (c && (c.stage > 0 || c.gen)) c.stale = true; } syncFlats();
  if (p && G.host) for (const e of G.ents.values()) { if (!e.body || e.mount || e.def.fixed) continue; const h = dig(e.p.x + G.origin.x, e.p.z + G.origin.z); if (h > .02) { e.p.y += h + .1; e.body.setTranslation(e.p, true); } }      // nobody ends up under the rim
  crater(); emit('pit', p, old);
}
const pitFor = z => ({ x: +G.roadX(z).toFixed(1), z: +z.toFixed(1), r: PIT.r, d: PIT.d });
function vh(f, t, r, c) {                                              // one vertex, worked out once
  const q = f.z[t], n = r * q.nc + c; let h = q.H[n]; if (h === h) return h;
  if (t === 0 && (c === 0 || c === q.nc - 1)) { const o = c === 0 ? 1 : 2, oc = c === 0 ? NC[1] - 1 : 0, z = q.zs[r], a = min(CH / 8 - 1, floor(z / 8)); h = lerp(vh(f, o, a, oc), vh(f, o, a + 1, oc), z / 8 - a); }
  else { const us = q.us, cell = t === 0 ? 3 : max(9, c > 0 ? abs(us[c] - us[c - 1]) : 0, c < q.nc - 1 ? abs(us[c + 1] - us[c]) : 0); h = ground(q.X[n], f.z0 + q.zs[r], us[c], q.c[r], f, cell); }
  return q.H[n] = h;
}
function find(a, n, v) { let lo = 0, hi = n - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m] <= v) lo = m; else hi = m - 1; } return lo; }
const lookup = (x, z) => pit ? bare(x, z) + dig(x, z) : bare(x, z);
function bare(x, z) {
  const i = floor(z / CH), f = field(i), lz = z - f.z0; let t = 0, q = f.z[0], r = find(q.zs, q.nr, lz), k = clamp((lz - q.zs[r]) / (q.zs[r + 1] - q.zs[r])); const X = (c, r0 = r) => lerp(q.X[r0 * q.nc + c], q.X[(r0 + 1) * q.nc + c], k);
  if (x < X(0) || x > X(q.nc - 1)) { t = x < X(0) ? 1 : 2; q = f.z[t]; r = min(CH / 8 - 1, floor(lz / 8)); k = lz / 8 - r; }
  x = clamp(x, X(0), X(q.nc - 1)); let lo = 0, hi = q.nc - 2; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (X(m) <= x) lo = m; else hi = m - 1; }
  const xd = lerp(q.X[r * q.nc + lo], q.X[(r + 1) * q.nc + lo + 1], k), hd = lerp(vh(f, t, r, lo), vh(f, t, r + 1, lo + 1), k);      // the diagonal runs from (row, col) to (row + 1, col + 1), as in the triangles below
  if (x > xd) { const xr = X(lo + 1), hr = lerp(vh(f, t, r, lo + 1), vh(f, t, r + 1, lo + 1), k); return lerp(hd, hr, xr - xd < 1e-6 ? 0 : (x - xd) / (xr - xd)); } const xl = X(lo), hl = lerp(vh(f, t, r, lo), vh(f, t, r + 1, lo), k); return lerp(hl, hd, xd - xl < 1e-6 ? 1 : (x - xl) / (xd - xl));
}
G.height = (x, z) => { flatsOk(); return lookup(x, z); };
const natural = (x, z) => { const c = ctxOf(z), u = (x - c.rx) / c.s; return abs(u) < 3.95 ? c.yr : land(x, z, u, c, 4, false); };
const edgeOf = (x, z) => { const s = slopeX(z); return (x - G.roadX(z)) / sqrt(1 + s * s); };

/* ---------- what is under the wheels ---------- */
const DRY = { road: 1, gravel: .78, dirt: .74, sand: .56, mud: .4, salt: .84, grass: .68, snow: .42, ice: .15, puddle: .5, rock: .88, scrap: .72, glass: .5, water: .3, bridge: .92 }, WET = { road: .66, gravel: .9, dirt: .66, sand: 1.12, mud: .72, salt: .6, grass: .7, rock: .75, scrap: .7, glass: .7, bridge: .7 };
G.grip = { ...DRY }; G.drag = { road: .012, gravel: .03, dirt: .035, sand: .085, mud: .12, salt: .02, grass: .05, snow: .075, ice: .01, puddle: .05, rock: .02, scrap: .05, glass: .015, water: .2, bridge: .012 };
G.surface = (x, z) => {
  const c = field(floor(z / CH)), m = mixAt(z), u = edgeOf(x, z), d = abs(u), b = B[m.k > hash(floor(x / 3), floor(z / 3), 7) ? m.b : m.a], f = feat(z), W = G.weather; if (f?.t === 'bridge' && abs(z - f.z) < f.hw && d < 3.6) return 'bridge';
  const pud = W.wet > .12 && puddle(x, z) > 1.02 - W.wet * .45; if (d < 3.55) { if (coverOf(u, z, m) > .5) return b.over; if (pud) return b.air.ice ? 'ice' : 'puddle'; if (holeAt(u, z, c.holes) > .03 || (d > 3.3 && wearOf(z, m) > .5)) return 'gravel'; return W.snowy > .55 ? 'snow' : 'road'; }
  if (d < 4.7) return b.off === 'snow' || b.off === 'salt' ? b.off : 'gravel'; const y = G.height(x, z); if (y < WATER - .12 && mixAt(z).k + (b.id === 'marsh') > 0 && (B[m.a].id === 'marsh' || B[m.b].id === 'marsh')) return 'water'; if (trailGap(x, z) < HALFT) return W.snowy > .5 ? 'snow' : 'gravel'; if (inFlat(x, z)) return 'dirt'; if (pud && b.air.ice) return 'ice'; if (W.snowy > .5) return 'snow'; if (W.wet > .75 && (b.off === 'dirt' || b.off === 'grass') && puddle(x, z) > .5) return 'mud'; return b.off;
};
// More about the road for whoever plans things next to it: y without sand and holes, heading, the bridge at z, and whether a stretch is free of bridges and hard bends.
G.road = { pitFor, y: z => roadY(z), heading: z => atan(slopeX(z)), off: edgeOf, feature: feat, wear: z => wearOf(z, mixAt(z)), quiet: (a, b) => { for (let z = a; z <= b + 16; z += 16) { const f = feat(z), n = bendOf(floor(z / BEND)); if (f?.t === 'bridge' && abs(z - f.z) < f.hw + 14) return false; if (n && z > n.z0 - 10 && z < n.end + 10) return false; const t = trailAt(z); if (t && offAt(t, z) < CLEAR) return false; } return true; },
  // the side roads: which touch a stretch, where the middle of one runs, how high, and the part of it that is far enough out to build on
  trails: (a, b) => { const l = []; for (let c = floor(a / TRAIL); c <= floor(b / TRAIL); c++) { const t = trailOf(c); if (t && t.z1 > a && t.z0 < b) l.push(t); } return l; }, trailX, trailY, trailOff: offAt, trailGap };

/* =====================================================================================================================
   BUILDING CHUNKS, a slice at a time
   ===================================================================================================================== */
const chunks = new Map(), idle = [], col = new T.Color(), e4 = new T.Euler(0, 0, 0, 'YXZ'), q4 = new T.Quaternion(), m4 = new T.Matrix4(), p4 = V(), s4 = V();
export const stats = G.worldStats = { built: 0, ms: [], slice: 0, tris: 0 };
const GROUND = layers(LAYER.GROUND, 0xffff), NET = [-14, -10, -7, -3.5, 0, 3.5, 7, 10, 14], netCol = u => { let i = 0; while (i < 7 && u > NET[i + 1]) i++; return i + (u - NET[i]) / (NET[i + 1] - NET[i]); };      // netCol: which string of the surveyor's net runs here
// colour: the seam between two regions wanders, so nobody sees a line across the desert
const TC = [0, 0, 0]; function tint(x, z, y, ny, m, wt, o) {
  const kk = m.k > 0 ? smooth(.12, .88, m.k + (vn(x / 70, z / 70, 30) - .5) * .5 + (vn(x / 11, z / 11, 31) - .5) * .22) : 0, a = B[m.a], b = B[m.b], n1 = clamp(vn(x / 26, z / 26, 32) * .75 + vn(x / 7, z / 7, 33) * .45 - .1), steep = sm(.9, .68, ny);
  col.copy(a.c1).lerp(a.c2, n1).lerp(a.c3, steep); let cr = col.r, cg = col.g, cb = col.b; if (kk > 0) { col.copy(b.c1).lerp(b.c2, n1).lerp(b.c3, steep); cr = lerp(cr, col.r, kk); cg = lerp(cg, col.g, kk); cb = lerp(cb, col.b, kk); }
  let low = 1; if (y < WATER + .35 && (a.id === 'marsh' || b.id === 'marsh')) low = .5 + .5 * sm(WATER - .5, WATER + .35, y); o[0] = cr * wt * low; o[1] = cg * wt * low; o[2] = cb * wt * low; if (pit) burn(x, z, o); return kk;
}
function* build(c) {
  const f = field(c.i), z0 = f.z0, nv = f.z.reduce((n, z) => n + z.nr * z.nc, 0), nt = f.z.reduce((n, z) => n + (z.nr - 1) * (z.nc - 1) * 2, 0), old = c.ground && { ground: c.ground, body: c.body, extra: c.extra }; let n = 0;
  for (const t of [1, 2, 0]) { const q = f.z[t]; for (let r = 0; r < q.nr; r++) { for (let j = 0; j < q.nc; j++) vh(f, t, r, j); if ((n += q.nc) > 230) { n = 0; yield; } } }
  const P = new Float32Array(nv * 3), Nn = new Float32Array(nv * 3), Cc = new Float32Array(nv * 3), Rr = new Float32Array(nv * 4), Dd = new Float32Array(nv * 4), Ll = new Float32Array(nv * 4), Ge = new Float32Array(nv * 2), I = new Uint32Array(nt * 3), off = [0, 0, 0]; let vi = 0, ii = 0; off[1] = 0; off[2] = f.z[1].nr * f.z[1].nc; off[0] = off[2] + f.z[2].nr * f.z[2].nc;
  const get3 = (t, r, j) => { let g = f; if (r < 0) { g = field(c.i - 1); r += g.z[t].nr - 1; } else if (r >= f.z[t].nr) { g = field(c.i + 1); r -= f.z[t].nr - 1; } const q = g.z[t]; j = min(j, q.nc - 1); const X = q.X[r * q.nc + j], Z = g.z0 + q.zs[r]; return [X, vh(g, t, r, j) + (pit ? dig(X, Z) : 0), Z]; };
  for (const t of [1, 2, 0]) {
    const q = f.z[t]; for (let r = 0; r < q.nr; r++) { const cx = q.c[r], m = cx.m, z = z0 + q.zs[r], km = z / 1000, op = t ? 0 : lineOf('opacity', km, .25), we = 0, fr = t ? 0 : lineOf('smooth', km, 0);
      for (let j = 0; j < q.nc; j++) {
        const k = off[t] + r * q.nc + j; Ge[k * 2] = cx.yr; Ge[k * 2 + 1] = t === 1 ? j - q.nc + 1 : t === 2 ? j + 8 : netCol(q.us[j]); const x = q.X[r * q.nc + j], y = vh(f, t, r, j) + (pit ? dig(x, z) : 0), u = q.us[j], d = abs(u); P[k * 3] = x; P[k * 3 + 1] = y + (pit ? below(x, z) : 0); P[k * 3 + 2] = q.zs[r]; let nx, ny = 1, nz;
        if (t === 0 && (j === 0 || j === q.nc - 1)) { const o = j ? 2 : 1, b0 = off[o] + (j ? 0 : NC[1] - 1), a = min(CH / 8 - 1, floor(q.zs[r] / 8)), w = q.zs[r] / 8 - a, i0 = (b0 + a * NC[o]) * 3, i1 = i0 + NC[o] * 3; nx = lerp(Nn[i0], Nn[i1], w); ny = lerp(Nn[i0 + 1], Nn[i1 + 1], w); nz = lerp(Nn[i0 + 2], Nn[i1 + 2], w); }
        else {
          const L = t === 2 && j === 0 ? get3(0, f.z[0].at8[r], NC[0] - 2) : j > 0 ? get3(t, r, j - 1) : [x, y, z], Rg = t === 1 && j === q.nc - 1 ? get3(0, f.z[0].at8[r], 1) : j < q.nc - 1 ? get3(t, r, j + 1) : [x, y, z], A = get3(t, r - 1, j), C = get3(t, r + 1, j);
          const gx = (Rg[1] - L[1]) / max(.01, Rg[0] - L[0]), gz = (C[1] - A[1] - gx * (C[0] - A[0])) / max(.01, C[2] - A[2]), l = 1 / sqrt(1 + gx * gx + gz * gz); nx = -gx * l; ny = l; nz = -gz * l;
        }
        Nn[k * 3] = nx; Nn[k * 3 + 1] = ny; Nn[k * 3 + 2] = nz;
        const fl = t || d > 8 ? inFlat(x, z, 3) : null, wt = fl ? .8 : 1, a = B[m.a], b = B[m.b], kk = tint(x, z, y, ny, m, wt, TC); Cc[k * 3] = TC[0]; Cc[k * 3 + 1] = TC[1]; Cc[k * 3 + 2] = TC[2];
        for (let e = 0; e < 4; e++) Dd[k * 4 + e] = lerp(a.det[e], b.det[e], kk); Rr[k * 4] = u; Rr[k * 4 + 3] = lerp(a.glint, b.glint, kk);
        if (t === 0) { const cv = d < 4.7 ? max(coverOf(u, z, m), pit?.r ? 2.2 * sm(1.12, .8, pitR(x, z) / pit.r + (vn(x / 3, z / 3, 93) - .5) * .25) : 0) : 1, hd = d < 3.9 ? holeAt(u, z, f.holes) : 0; Rr[k * 4 + 1] = cv; Rr[k * 4 + 2] = cx.wear; Ll[k * 4] = op; Ll[k * 4 + 1] = we; Ll[k * 4 + 2] = fr; Ll[k * 4 + 3] = hd / .1 + (d < 5 && gapOf(z, d, cx.f) > .3 ? 1 : 0); }
      }
      if ((n += q.nc * 2) > 300) { n = 0; yield; }
    }
    for (let r = 0; r < q.nr - 1; r++) for (let j = 0; j < q.nc - 1; j++) { const a = off[t] + r * q.nc + j, b = a + 1, d = a + q.nc, e = d + 1; I[ii++] = e; I[ii++] = b; I[ii++] = a; I[ii++] = d; I[ii++] = e; I[ii++] = a; }
  }
  yield; const body = G.phys.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(-G.origin.x, 0, z0 - G.origin.z)); body.userData = null;
  G.phys.createCollider(R.ColliderDesc.trimesh(P, I, R.TriMeshFlags.FIX_INTERNAL_EDGES).setFriction(.9).setCollisionGroups(GROUND), body);
  for (const s of [-1, 1]) G.phys.createCollider(R.ColliderDesc.cuboid(1, 400, CH / 2 + 2).setTranslation(G.roadX(z0 + 64) + s * (FAR - 30), 0, 64).setCollisionGroups(GROUND), body);
  c.body = body; c.extra = []; if (c.stage < 2) { c.stage = 2; release(c.i); } if (old) { if (c.yields) { G.giveway.close(c.yields); c.yields = null; } G.phys.removeRigidBody(old.body); } yield;
  const g = new T.BufferGeometry(), at = (n, a, s) => g.setAttribute(n, new T.BufferAttribute(a, s)); at('position', P, 3); at('normal', Nn, 3); at('color', Cc, 3); at('aRoad', Rr, 4); at('aDet', Dd, 4); at('aLine', Ll, 4); at('aGen', Ge, 2); g.setIndex(new T.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox();
  const grp = new T.Group(); grp.position.set(-G.origin.x, 0, z0 - G.origin.z); const mesh = new T.Mesh(g, M.ground); mesh.receiveShadow = true; mesh.userData.ghost = true; grp.add(mesh); c.tris = nt;
  const m0 = mixAt(z0, { a: 0, b: 0, k: 0 }), m1 = mixAt(z0 + CH - .1, { a: 0, b: 0, k: 0 }); if ([m0.a, m0.b, m1.a, m1.b].includes(N.marsh) && g.boundingBox.min.y < WATER) { const w = new T.Mesh(waterGeo ||= new T.PlaneGeometry(FAR * 2, CH).rotateX(-PI / 2), M.water); w.position.set(G.roadX(z0 + 64), WATER, 64); w.userData.ghost = w.userData.land = true; w.renderOrder = 1; grp.add(w); }
  const way = track(f); if (way) grp.add(way); if (old) { old.ground.removeFromParent(); drop(old); } c.ground = grp; G.scene.add(grp); yield; yield* dress(c, grp, body); c.stage = 3;
}
// the track itself is a strip laid on the ground: the lattice out there is far too coarse to paint wheel marks on
function track(f) {
  const t = G.road.trails(f.z0, f.z0 + CH)[0]; if (!t) return null; const P = [], Q = [], K = [], I = [], us = [-1, -.55, 0, .55, 1]; let rows = 0;
  for (let q = 0; q <= CH; q += 2) { const z = f.z0 + q, o = t.end && z > t.z1 + 2 ? 0 : offAt(t, z); if (o < 1.2 || pit && pitR(trailX(t, z), z) < pit.r * 1.12) { rows = 0; continue; } const s = slopeT(t, z), l = sqrt(1 + s * s), X = trailX(t, z), m = mixAt(z), a = smooth(1.2, 5, o) * (t.end ? smooth(t.z1 + 1, t.z1 - 14, z) : 1); col.copy(B[m.a].c1).lerp(B[m.a].c2, .4); if (m.k > 0) { col.r = lerp(col.r, B[m.b].c1.r, m.k); col.g = lerp(col.g, B[m.b].c1.g, m.k); col.b = lerp(col.b, B[m.b].c1.b, m.k); } t.v0 ??= 0;
    for (const u of us) { const x = X + u * HALFT / l, zz = z - u * HALFT * s / l; P.push(x, lookup(x, zz) + (abs(edgeOf(x, zz)) < 4 ? .03 : .055), zz - f.z0); Q.push((u + 1) / 2, (z - t.z0) * l / 5.4); K.push(col.r, col.g, col.b, a * (abs(edgeOf(x, zz)) < 3.7 ? 0 : 1)); }
    if (rows++) { const n = P.length / 3 - 10; for (let i = 0; i < 4; i++) I.push(n + i, n + i + 5, n + i + 1, n + i + 1, n + i + 5, n + i + 6); } }
  if (!I.length) return null; const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(Q, 2)); g.setAttribute('color', new T.Float32BufferAttribute(K, 4)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere(); const w = new T.Mesh(g, M.track); w.receiveShadow = true; w.renderOrder = 1; w.userData.ghost = w.userData.own = true; return w;
}
let waterGeo; const drop = o => { for (const m of o.ground.children) { if (m.isInstancedMesh) m.dispose(); else if (m.material === M.ground || m.userData.own) m.geometry.dispose(); } };

/* ---------- plants, stones, poles, wrecks ---------- */
function* dress(c, grp, body) {
  const z0 = c.i * CH, r = rng(seedOf(c.i, 51)), sets = {}; let work = 0, solids = 0;
  const put = (name, x, y, z, ry = 0, s = 1, rx = 0, rz = 0, tint = 1) => { const b = sets[name] ||= { m: [], c: [] }; m4.compose(p4.set(x, y, z - z0), q4.setFromEuler(e4.set(rx, ry, rz)), typeof s === 'number' ? s4.setScalar(s) : s4.set(...s)); b.m.push(...m4.elements); b.c.push(tint); };
  const solid = (d, x, y, z, ry = 0, rx = 0, rz = 0) => { q4.setFromEuler(e4.set(rx, ry, rz)); return G.phys.createCollider(d.setTranslation(x, y, z - z0).setRotation({ x: q4.x, y: q4.y, z: q4.z, w: q4.w }).setFriction(.8).setCollisionGroups(GROUND), body); }, box = (w, h, d) => R.ColliderDesc.cuboid(w / 2, h / 2, d / 2);
  // things beside the road that can be run over: the colliders first, then which instance they are drawn with. The order is the seed's, so an index means the same thing next time
  const frags = [], weak = (k, w, h, d, col, name, x) => { const t = col.translationWrtParent(), r = col.rotationWrtParent(); frags.push({ k, w, h, d, p: new T.Vector3(t.x, t.y, t.z), q: new T.Quaternion(r.x, r.y, r.z, r.w), c: '#7c634a', col, set: name, n: sets[name].c.length - 1, ...x }); weak.last = frags[frags.length - 1]; };
  const late = [] /* the snow poles come after everything else, so that the numbers of what is already broken in a saved trip stay right */, count = name => sets[name].c.length - 1, owned = [], own = (col, name, n = count(name)) => { owned.push([col, name, n]); return col; };      // whose collider this is, so that both can go together (clearAway)
  const m = { a: 0, b: 0, k: 0 }, ids = new Set(); for (const z of [z0, z0 + CH - .1]) { mixAt(z, m); ids.add(m.a); ids.add(m.b); }
  for (const id of ids) for (const [name, cnt, d0, d1, pw, s0, s1, o = {}] of B[id].grow) {
    const spots = []; if (o.grid) { const [du, dz, keep, a, b, skip = 0] = o.grid; for (let q = ceil(z0 / dz); q * dz < z0 + CH; q++) for (const s of [-1, 1]) for (let j = 0; a + j * du < b; j++) if ((skip ? rnd(q * 977 + j * 31 + s, 52) > .78 : true) && rnd(q * 977 + j * 31 + s, skip ? 53 : 52) < keep && (id !== N.salt || rnd(floor(q / 9), 54 + s) < .3) && (id !== N.scrap || rnd(floor(q / 3) + s * 50, 55) < .35)) spots.push([s * (a + j * du), q * dz]); }
    else if (o.edge) { for (let q = ceil(z0 / o.edge); q * o.edge < z0 + CH; q++) for (const s of [-1, 1]) if (rnd(q * 2 + s, 56) < .8) spots.push([s * d0, q * o.edge]); } else { const k = floor(cnt + r()); for (let q = 0; q < k; q++) spots.push([(r() < .5 ? -1 : 1) * (d0 + (d1 - d0) * r() ** pw), z0 + r() * CH]); }
    for (const [u, z] of spots) {
      if (++work % 26 === 0) yield; const rr = r(), ry = r() * TAU, s = lerp(s0, s1, r() * r()), tn = .82 + r() * .32; mixAt(z, m); const w = (m.a === id ? 1 - smooth(0, 1, m.k) : 0) + (m.b === id ? smooth(0, 1, m.k) : 0); if (rr > w) continue;
      const x = G.roadX(z) + u * sqrt(1 + slopeX(z) ** 2); if (taken(x, z, 2.5)) continue; const f = feat(z), d = abs(u); if (f?.t === 'bridge' && d < 40 && abs(z - f.z) < f.hw + 3) continue; let y = lookup(x, z); if (id === N.marsh) { if (o.float) { if (y > WATER - .15) continue; y = WATER - .02; } else if (y < WATER - (o.wet ? .7 : 1.1)) continue; }
      const big = s * (SHAPES[name][0] === 'solid' ? 1 : 0), sl = big ? abs(lookup(x + 1, z) - y) + abs(lookup(x, z + 1) - y) : 0; if (sl > 1.1 && !o.grid) continue; const up = o.still || o.edge || o.solid?.[1] > 1.4; put(name, x, y - (o.still ? 0 : sl * .3 * s), z, o.still ? 0 : ry, s, up ? 0 : (r() - .5) * .25, up ? 0 : (r() - .5) * .25, tn);
      if (name === 'stake') { const n = count('stake'); late.push(() => weak('post', .09, 2.4, .09, solid(box3(.09, 2.4, .09), x, y + 1.15, z, ry), 'stake', { n, F: 1400, kg: 2.4 })); } else if (name === 'fence' && d < 40) weak('post', 4.4, 1.6, .16, solid(box3(4.4, 1.6, .16), x, y + .9, z, up ? ry : ry), 'fence', { F: 5.5e4, planks: 4 }); else if (name === 'deadpine' && d < 62) { solids++; weak('post', .3 * s, 5 * s, .3 * s, solid(box3(.3 * s, 5 * s, .3 * s), x, y + 2.5 * s, z, ry), 'deadpine', { F: 1.6e5 * s }); }
      else if (o.solid && d < 62 && solids < 46) { solids++; const [sr, sh] = o.solid; own(solid(sh / sr < 1.3 ? R.ColliderDesc.ball(sr * s * .92) : R.ColliderDesc.cylinder(sh * s / 2, sr * s), x, y + (sh / sr < 1.3 ? sr * s * .1 : sh * s / 2), z, ry), name); }
    }
  }
  yield; yield* furnish(c, grp, { put, solid, box, r, weak, own, count }); for (const f of late) f(); yield; const shown = {};
  for (const name in sets) {
    const { geo, mat } = shape(name), b = sets[name], n = b.c.length, im = new T.InstancedMesh(geo, mat, n); im.instanceMatrix.array.set(b.m); const cc = new Float32Array(n * 3); for (let q = 0; q < n; q++) cc.fill(b.c[q], q * 3, q * 3 + 3); im.instanceColor = new T.InstancedBufferAttribute(cc, 3);
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let q = 0; q < n; q++) { const x = b.m[q * 16 + 12], y = b.m[q * 16 + 13]; x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y); } im.boundingSphere = new T.Sphere(V((x0 + x1) / 2, (y0 + y1) / 2, 64), hypot((x1 - x0) / 2, (y1 - y0) / 2, 64) + geo.boundingSphere.radius * 2.6);
    im.castShadow = !['pebbles', 'panelfar', 'puddleglass', 'lily'].includes(name); im.receiveShadow = true; im.customDepthMaterial = popDepth; im.userData.ghost = true; im.userData.near = SHAPES[name][0] === 'small' || SHAPES[name][0] === 'leaf'; grp.add(im); shown[name] = [im, geo, b]; c.tris += n * (geo.index || geo.attributes.position).count / 3; yield;
  }
  c.owned = owned.map(([col, name, n]) => ({ col, im: shown[name]?.[0], n }));
  if (frags.length && G.giveway) { for (const f of frags) { const [im, geo, b] = shown[f.set] || []; if (!im) continue; const mat = new T.Matrix4().fromArray(b.m, f.n * 16); f.home = grp; f.hide = () => { im.instanceMatrix.array.fill(0, f.n * 16, f.n * 16 + 16); im.instanceMatrix.needsUpdate = true; f.also?.(f.quiet); }; let g = null; f.geo = () => [[g ||= plain(geo).applyMatrix4(mat), MAT.matte, true], ...(f.extra?.() || [])]; } c.yields = G.giveway.site({ id: 'r' + c.i, body, frags: frags.filter(f => f.hide), ground: (x, z) => lookup(x, z + z0) }); }
}
const plain = g => { const o = new T.BufferGeometry(); for (const k of ['position', 'normal', 'color']) if (g.attributes[k]) o.setAttribute(k, g.attributes[k].clone()); if (g.index) o.setIndex(g.index.clone()); return g.index ? o.toNonIndexed() : o; }, box3 = (w, h, d) => R.ColliderDesc.cuboid(w / 2, h / 2, d / 2);
const stand2 = (u, z) => { const s = slopeX(z), x = G.roadX(z) + u * sqrt(1 + s * s); return [x, lookup(x, z), z, atan(s)]; };
const poleAt = n => { const z = n * 42 + 9, [x, y, , h] = stand2(8.4, z), m = mixAt(z), id = B[m.k > .5 ? m.b : m.a].id, f = feat(z); return { n, x, y, z, h, tilt: (rnd(n, 63) - .5) * .16, ok: rnd(floor(z / 1500), 61) < .62 && !['canyon', 'snow'].includes(id) && rnd(n, 62) > .1 && !taken(x, z, 1) && !(f?.t === 'bridge' && abs(z - f.z) < f.hw + 2) && y > WATER - 1 }; };
const pylonAt = n => { const z = n * 210 + 60, [x, y, , h] = stand2(-88, z), m = mixAt(z), id = B[m.k > .5 ? m.b : m.a].id; return { n: 'y' + n, x, y, z, h, ok: rnd(floor(z / 5200), 64) < .6 && !['canyon', 'snow', 'solar'].includes(id) && !taken(x, z, 5) }; };
function* furnish(c, grp, { put, solid, box, r, weak, own, count }) {
  const z0 = c.i * CH, z1 = z0 + CH, wires = [], spans = new Map(), hang = (a, b, dx, dy, sag) => { for (const e of [a, b]) { if (!spans.has(e.n)) spans.set(e.n, []); spans.get(e.n).push([wires.length, e === a]); } const pt = p => [p.x + cos(p.h) * dx - sin(p.tilt || 0) * dy, p.y + dy, p.z - sin(p.h) * dx], A = pt(a), Z = pt(b); let l = null; for (let i = 0; i <= 10; i++) { const t = i / 10, q = [lerp(A[0], Z[0], t), lerp(A[1], Z[1], t) - sag * 4 * t * (1 - t), lerp(A[2], Z[2], t) - z0]; if (l) wires.push(...l, ...q); l = q; } };
  for (let n = ceil((z0 - 9) / 42); n * 42 + 9 < z1; n++) { const a = poleAt(n), b = poleAt(n + 1); if (!a.ok) continue; put('pole', a.x, a.y, a.z, a.h, 1, 0, a.tilt); weak('steel', .26, 7.2, .26, solid(box(.24, 7.2, .24), a.x, a.y + 3.4, a.z, a.h, 0, a.tilt), 'pole', { F: 1.7e5, kg: 150, falls: 1, snd: 'snap', also: away => cut(n, away) }); if (b.ok) for (const [dx, dy] of [[-.95, 7.05], [.15, 7.05], [1.1, 7.05]]) hang(a, b, dx, dy, .7 + rnd(n, 65 + dx) * .6); }
  for (let n = ceil((z0 - 60) / 210); n * 210 + 60 < z1; n++) { const a = pylonAt(n), b = pylonAt(n + 1); if (!a.ok) continue; put('pylon', a.x, a.y, a.z, a.h, 1); if (b.ok) for (const dx of [-5.2, 5.2, -3.9, 3.9]) hang(a, b, dx, abs(dx) > 5 ? 15.4 : 19.4, 7); }
  // a pole that falls takes its wires along: from the next one that still stands they come down to the ground
  let wired = null; const cut = (n, away) => { const A = wired?.attributes.position.array; if (!A) return; for (const [i0, first] of spans.get(n) || []) if (away) { for (let i = 3; i < 60; i += 3) for (let k = 0; k < 3; k++) A[i0 + i + k] = A[i0 + k]; } else for (let i = 0; i < 60; i += 3) { const x = A[i0 + i], z = A[i0 + i + 2], t = (Math.floor(i / 6) + (i % 6 ? 1 : 0)) / 10, k = Math.max(0, 1 - (first ? 1 - t : t) * 1.5) ** 2, g = lookup(x, z + z0) + .04; A[i0 + i + 1] = g + Math.max(0, A[i0 + i + 1] - g) * k; } wired.attributes.position.needsUpdate = true; };
  if (wires.length) { const g = wired = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(wires, 3)); g.computeBoundingSphere(); const l = new T.LineSegments(g, M.wire); l.userData.ghost = l.userData.own = true; grp.add(l); }
  yield; const mid = mixAt(z0 + 64), id = B[mid.k > .5 ? mid.b : mid.a].id, f = [feat(z0), feat(z1 - 1)].filter((x, i, a) => x && a.indexOf(x) === i);
  for (const b of f) if (b.t === 'bridge') {                          // the deck: separate planks, some of them elsewhere
    for (const [i, s] of slabs(b).entries()) { if (s.z < z0 || s.z >= z1 || !s.s) continue; const x = G.roadX(s.z), h = atan(slopeX(s.z)), ya = joint(b, i), yb = joint(b, i + 1), y = (ya + yb) / 2, pt = -atan((yb - ya) / 4), o = s.s === 3 ? 0 : s.s === 1 ? 1.8 : -1.8; put(o ? 'halfplank' : 'plank', x + cos(h) * o, y, s.z - sin(h) * o, h + (o < 0 ? PI : 0), 1, o < 0 ? -pt : pt, s.roll); q4.setFromEuler(e4.set(pt, h, s.roll)); p4.set(0, -.16, 0).applyQuaternion(q4); solid(box(o ? 3.4 : 7, .32, 4.06 / cos(h)), x + cos(h) * o + p4.x, y + p4.y, s.z - sin(h) * o + p4.z, h, pt, o < 0 ? -s.roll : s.roll);
      for (const e of [-1, 1]) if (rnd(s.z * 2 + e, 66) > .22) { const u = e * 3.55; put('kerb', x + cos(h) * u, y, s.z - sin(h) * u, h, 1, pt); weak('post', .2, .9, 3.9, solid(box(.2, .9, 3.9), x + cos(h) * u, y + .4, s.z - sin(h) * u, h, pt), 'kerb', { F: 7e4 }); } if (floor((s.z - b.z + b.hw) / 4) % 3 === 1) put('trestle', x, y - .3, s.z, h); }
  }
  for (const n of [bendOf(floor(z0 / BEND)), bendOf(floor(z1 / BEND))].filter((x, i, a) => x && a.indexOf(x) === i)) for (let z = ceil(z0 / 4) * 4; z < z1; z += 4) for (const [a, dir] of [[n.z0, 1], [n.z1, -1]]) { const t = (z - a) / n.L; if (t < .02 || t > .98 || rnd(z, 67) < .16) continue; const u = (t < .5 ? -1 : 1) * dir * sign(n.H) * 4.75, [x, y, , h] = stand2(u, z), tl = (rnd(z, 68) - .5) * .12; if (taken(x, z, 1)) continue; put('rail', x, y, z, h + (u < 0 ? PI : 0), 1, 0, tl); weak('steel', .18, .95, 4, solid(box(.18, .95, 4), x, y + .45, z, h), 'rail', { F: 3.2e5 }); }
  yield; const calmHere = abs(z0) > 200 && G.road.quiet(z0, z1);
  // dead cars: they lie as the ground does, have weeds and stones round them, and are as solid as their own sheets
  if (calmHere && r() < (id === 'scrap' ? .55 : .28)) {
    const kind = HULKS[floor(r() * HULKS.length)], inLane = abs(z0) > 3000 && r() < .13, side = r() < .5 ? -1 : 1, u = side * (inLane ? 2.6 : 7.4 + r() * 9), z = z0 + 14 + r() * 100, [x] = stand2(u, z), ry = r() * TAU, s = sin(ry), k = cos(ry), y1 = lookup(x + s * 1.7, z + k * 1.7), y2 = lookup(x - s * 1.7, z - k * 1.7), y3 = lookup(x + k * .8, z - s * .8), y4 = lookup(x - k * .8, z + s * .8), rx = -atan((y1 - y2) / 3.4), rz = atan((y3 - y4) / 1.6), y = (y1 + y2 + y3 + y4) / 4;
    if (!taken(x, z, 3.4) && abs(rx) < .4 && abs(rz) < .4) {
      put(kind, x, y, z, ry, 1, rx, rz, .86 + r() * .28); const nr = count(kind); yield; const Q = new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, 'YXZ')), p = V(), q = new T.Quaternion(); for (const b of hulk(kind).boxes) { p.set(...b.p).applyQuaternion(Q); q.set(...b.q).premultiply(Q); own(G.phys.createCollider(box(b.w, b.h, b.d).setTranslation(x + p.x, y + p.y, z - z0 + p.z).setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }).setFriction(.8).setCollisionGroups(GROUND), c.body), kind, nr); }
      const by = B[N[id]].grow.filter(g => ['leaf', 'small'].includes(SHAPES[g[0]][0]) && !['coil', 'basket', 'lily'].includes(g[0]) && !g[7]?.float && !g[7]?.edge && !g[7]?.grid); if (by.length && !inLane) for (let i = 0; i < 9; i++) { const [name, , , , , s0, s1] = by[floor(r() * by.length)], t = r() * TAU, e = 1 + r() * .5, X = x + (sin(t) * 1.05 * k + cos(t) * 2.5 * s) * e, Z = z + (-sin(t) * 1.05 * s + cos(t) * 2.5 * k) * e; put(name, X, lookup(X, Z), Z, r() * TAU, lerp(s0, s1, r()) * .8); }
    }
  }
  if (calmHere && r() < .1) { const u = (r() < .5 ? -1 : 1) * (12.5 + r() * 4), z = z0 + 20 + r() * 88, [x, y, , h] = stand2(u, z), ad = names.ads[floor(r() * names.ads.length)], ry = h + sign(u) * -.22; if (!taken(x, z, 5) && y > WATER) { put('billboard', x, y, z, ry); const m = new T.Mesh(face('ad:' + ad, 7.6, 3.85, 0, 4.65, .035), M.board); m.position.set(x, y, z - z0); m.rotation.y = ry; m.userData.own = m.userData.ghost = true; m.receiveShadow = true; grp.add(m); const l = new T.Mesh(adLamp(), M.lamp); l.position.copy(m.position); l.rotation.y = ry; l.userData.ghost = true; l.userData.lamp = r() < .3 ? 1 : 0; (c.lamps ||= []).push(l); grp.add(l); const [p1, p2] = [-2.9, 2.9].map(s => solid(box(.3, 5.4, .3), x + cos(ry) * s, y + 2.4, z - sin(ry) * s, ry)); m.updateMatrix(); const adG = m.geometry, mx = m.matrix.clone();
    weak('steel', 7.6, 6.6, .3, p1, 'billboard', { F: 1.9e5, kg: 240, falls: 1, snd: 'crash_big', also: () => { m.visible = l.visible = false; }, extra: () => [[adG.clone().applyMatrix4(mx), M.board, true]] }); const A = weak.last; A.p.set(x, y + 3.3, z - z0); weak('steel', .3, 5.4, .3, p2, 'billboard', { F: 1.9e5, twin: A }); A.more = [weak.last]; } }
  if (id === 'canyon' && mid.k < .1 && calmHere && rnd(c.i, 70) < .16) { const z = z0 + 64, x = G.roadX(z), y = roadY(z), h = atan(slopeX(z)); put('arch', x, y - .6, z, h); for (const s of [-1, 1]) { solid(R.ColliderDesc.ball(4.2), x + s * 13.2 * cos(h), y + 1.4, z - s * 13.2 * sin(h)); solid(R.ColliderDesc.ball(3.4), x + s * 11.6 * cos(h), y + 6.5, z - s * 11.6 * sin(h)); } solid(box(12, 3.4, 4.6), x, y + 12, z, h); }
  if (id === 'solar' && c.i % 5 === 0) { const z = z0 + 64, [x, y] = stand2((rnd(c.i, 71) < .5 ? -1 : 1) * 250, z); put('tower', x, y - 3, z); }
  yield; if (!G.host || c.ents) return; c.ents = []; const add = (kind, u, z, state, ry = 0) => { const [x, y, , h] = stand2(u, z); if (taken(x, z, 1)) return; const g = feat(z); if (g?.t === 'bridge' && abs(z - g.z) < g.hw + 1.5) return; q4.setFromEuler(e4.set(0, h + ry, 0)); const e = spawn(kind, { pos: [x - G.origin.x, y + .04, z - G.origin.z], rot: [q4.x, q4.y, q4.z, q4.w], state }); c.ents.push(e.id); }, sg = (face, z, u = -5.7) => add('roadsign', u, z, { face: 'sign:' + face, lean: floor(rnd(round(z), 72) * 5) - 2 }, (rnd(round(z), 73) - .5) * .25), here = z => z >= z0 && z < z1;
  for (let n = ceil(z0 / 1000); n * 1000 < z1; n++) if (n >= 0) add('kmpost', -4.95, n * 1000, { km: n }); const b = bendOf(floor(z0 / BEND)), bn = bendOf(floor((z0 + 200) / BEND)); let busy = false;
  for (const q of new Set([b, bn])) if (q && here(q.z0 - 55)) { sg(q.H > 0 ? 'bendL' : 'bendR', q.z0 - 55); busy = true; }
  for (const q of new Set([feat(z0), feat(z0 + 200)])) if (q && here(q.z - q.L - 60) && (q.t === 'bridge' && holed(q) || rnd(round(q.z), 74) < .75)) { const n = { crest: 'crest', dip: 'dip', bridge: 'bridge', rough: 'sorry', broken: 'rough', drift: 'drift' }[q.t]; sg(n, q.z - q.L - 60); busy = true; }
  for (const q of new Set([feat(z0), feat(z1 - 1)])) if (q?.t === 'bridge' && G.defs.roadcone) for (const [i, l] of slabs(q).entries()) { const z = l.z - 2.7; if (l.s === 3 || !here(z)) continue; const h = atan(slopeX(z)), y = joint(q, i); for (const u of l.s === 1 ? [-.9, -2.5] : l.s === 2 ? [.9, 2.5] : [-2.4, -.8, .8, 2.4]) { const e = spawn('roadcone', { pos: [G.roadX(z) + cos(h) * u - G.origin.x, y + .3, z - sin(h) * u - G.origin.z] }); c.ents.push(e.id); } }      // somebody has put cones in front of what is missing
  const s = order[region(z0)]; for (const zz of [s.z1 - BLEND * .4]) if (here(zz)) { region(s.z1 + 1); add('roadsign', -7, zz, { face: 'hello:' + B[order[order.indexOf(s) + 1].a].id, wide: 1, lean: 0 }); busy = true; }
  if (here(-70)) sg('back', -70, 5.7); if (!busy && abs(z0) > 150 && r() < .26) { const list = ['yes', 'scenery', 'still', 'here', 'wetwhen', 'good', 'work', 'quiet', 'park', 'lane', 'deer', 'rest', 'lost', 'honk', 'count']; sg(list[floor(r() * list.length)], z0 + 10 + r() * 108, r() < .8 ? -5.7 : 5.9); }
}
const adLamp = () => lampGeo ||= (() => { const k = kit(); for (const x of [-2.4, 0, 2.4]) k.box(.4, .04, .1, '#ffe2a8', x, 2.99, -1.17, .6); return k.geo(); })(); let lampGeo;

/* ---------- signs and posts are real: hit one and it goes ---------- */
const signGeo = new Map(), cache = (k, f) => { if (!signGeo.has(k)) signGeo.set(k, f()); return signGeo.get(k); };
define('roadsign', { mass: 17, scenery: true, tags: ['junk'], state: { face: 'sign:still', lean: 0, wide: 0 }, hold: 1.6, model: e => {
  const { face: n, lean, wide } = e.state, [post, plate] = cache(n + lean, () => { const k = kit(), a = lean * .045, w = wide ? 3 : 1.36, h = wide ? 1.03 : 1.02, y = wide ? 2 : 2.05, turn = g => g.applyMatrix4(new T.Matrix4().makeRotationZ(a)); k.box(wide ? 2.6 : .62, .17, .55, (p, m) => m.y > .5 ? '#aaa294' : '#7d766a', 0, .085, 0); const p = kit(); for (const x of wide ? [-1.1, 1.1] : [0]) p.cyl(.035, .04, y + .4, p => p.y > 1.4 ? '#8f8778' : '#6b4a35', x, (y + .4) / 2, .05, 0, 0, 0, 7); p.box(w + .05, h + .05, .03, '#6e675c', 0, y, .005); k.add(turn(p.geo()), '#888'); return [k.geo(), turn(face(n, w, h, 0, y, -.016, (rnd(n.length, lean) - .3) * .12))]; }), g = group(new T.Mesh(post, MAT.matte), new T.Mesh(plate, M.board)); g.children.forEach(m => { m.castShadow = m.receiveShadow = true; }); return g; },
  shape: e => { const w = e.state.wide ? 3 : 1.36; return [{ t: 'box', w: e.state.wide ? 2.6 : .62, h: .17, d: .55, at: [0, .085, 0], mass: 13, friction: .9 }, { t: 'box', w: e.state.wide ? 2.3 : .08, h: 1.5, d: .08, at: [0, .85, .05], mass: 1.6 }, { t: 'box', w, h: 1.05, d: .06, at: [-sin(e.state.lean * .045) * 2, 2, 0], mass: 2.4, bounce: .25 }]; } });
define('kmpost', { mass: 34, scenery: true, tags: ['junk'], state: { km: 0 }, hold: 1.5, model: e => { const [a, b] = cache('km' + e.state.km, () => { const k = kit(); k.slab([[-.13, 0], [.13, 0], [.1, .98], [0, 1.12], [-.1, .98]], .56, (p, n) => p.y > .9 ? '#d9772b' : p.y < .16 ? '#8c8372' : '#e6dcc4', 0, 0, 0, .02); return [k.geo(), digits(e.state.km, .5, .34, 0, .6, -.125)]; }), g = group(new T.Mesh(a, MAT.matte), new T.Mesh(b, M.board)); g.children.forEach(m => { m.castShadow = m.receiveShadow = true; }); return g; }, shape: [{ t: 'box', w: .56, h: .3, d: .3, at: [0, .15, 0], mass: 24, friction: .95 }, { t: 'box', w: .54, h: .8, d: .2, at: [0, .7, 0], mass: 10 }] });
// Cable weeds: the wind rolls them across the road. Only while it blows, never more than four.
define('cableweed', { mass: 1.4, scenery: true, tags: ['junk', 'round'], drag: .25, spin: .25, round: { r: .46, w: .7, grip: .35, bounce: .7, lumps: .6, hp: 3 }, state: {}, model: () => { const g = cache('weed', () => { const k = kit(), r = rng(4); for (let j = 0; j < 9; j++) { const p = [], a = r() * TAU, b = r() * PI; for (let i = 0; i < 8; i++) { const t = i / 7 * TAU * .9; const v = V(cos(t), sin(t), sin(t * 2 + j) * .25).multiplyScalar(.44).applyEuler(new T.Euler(a, b, j)); p.push([v.x, v.y, v.z]); } k.tube(p, .014, ['#a4532f', '#3b3633', '#c39a4c', '#5b7a6b'][j % 4], 14, 4); } return k.geo(); }), m = new T.Mesh(g, MAT.matte); m.castShadow = true; return group(m); }, shape: [{ t: 'ball', r: .44, bounce: .6, friction: .8 }] });

/* ---------- nothing may fall through ground that is not there yet ---------- */
const parked = new Set(), readyAt = z => (chunks.get(floor(z / CH))?.stage || 0) >= 2, loose = e => e.body && !e.def.fixed && !e.mount && !e.def.rails;
// A body on a joint (a door, a drawer, something on a rope) must never be switched off: the physics engine goes on using the joint and falls over ("unreachable" in interaction_groups.rs). It is nailed down instead.
const nail = (b, on) => { b.nailed = on; b.lockTranslations(on, !on); b.lockRotations(on, !on); };
const park = e => { if (!G.host || parked.has(e.id) || !loose(e)) return; if (e.body.jointed) nail(e.body, true); else e.body.setEnabled(false); parked.add(e.id); };
system({ name: 'joints', order: -90, init() { const make = G.phys.createImpulseJoint; G.phys.createImpulseJoint = function (d, x, y, w) { for (const b of [x, y]) if (b.isDynamic()) { b.jointed = true; if (!b.isEnabled()) { b.setEnabled(true); nail(b, true); } } return make.call(this, d, x, y, w); }; } });
function release(i) { for (const id of [...parked]) { const e = get(id); if (!e) { parked.delete(id); continue; } if (floor((e.p.z + G.origin.z) / CH) !== i) continue; parked.delete(id); if (e.body && !e.mount) { e.body.setEnabled(true); if (e.body.nailed) nail(e.body, false); } } }
on('spawn', e => { if (loose(e) && !readyAt(e.p.z + G.origin.z)) park(e); }); on('mount', e => parked.delete(e.id)); on('unmount', e => { if (!readyAt(e.p.z + G.origin.z)) park(e); }); on('grab', (p, e) => { e.keep = true; });

/* ---------- streaming ---------- */
let live = false, sweep = 0;
function announce(i) { if (chunks.has(i)) return; const c = { i, stage: 0, tris: 0, ents: null, flat: [] }; chunks.set(i, c); const n = G.flat.length; emit('chunk', i, i * CH, (i + 1) * CH, rng(seedOf(i, 99))); c.flat = G.flat.slice(n); flatsOk(); }
function unload(c) {
  const z0 = c.i * CH; if (G.host) { for (const id of c.ents || []) { const e = get(id); if (e && !e.keep && !e.holder && !e.mount) remove(e); } }
  emit('unchunk', c.i); if (c.flat.length) { const gone = new Set(c.flat); for (let i = G.flat.length - 1; i >= 0; i--) if (gone.has(G.flat[i])) G.flat.splice(i, 1); }
  if (c.yields) { G.giveway.close(c.yields); c.yields = null; } chunks.delete(c.i); if (c.body) G.phys.removeRigidBody(c.body); if (c.ground) { c.ground.removeFromParent(); drop(c); } if (G.host) for (const e of G.ents.values()) if (loose(e) && floor((e.p.z + G.origin.z) / CH) === c.i) park(e); flatsOk();
}
const finish = c => { const t = performance.now(); if (!c.gen) c.gen = build(c); while (!c.gen.next().done); c.gen = null; c.ms = (c.ms || 0) + performance.now() - t; count(c); }, count = c => { stats.built++; stats.ms.push(c.ms); if (stats.ms.length > 60) stats.ms.shift(); };
function stream(budget) {
  dug();
  const t0 = performance.now(), zs = []; for (const p of G.players.values()) if (p === G.me || G.host) zs.push(p.pos.z + G.origin.z); if (!zs.length) zs.push(G.origin.z);
  const here = (i, a, b) => zs.some(z => (i + 1) * CH > z - a && i * CH < z + b); let told = 0; const near = i => min(...zs.map(z => { const d = (i + .5) * CH - z; return d < 0 ? -d * 1.6 : d; }));
  if (sweep++ % 20 === 0) { for (const c of [...chunks.values()]) if (!here(c.i, BEHIND + 230, AHEAD + 330)) unload(c); if (G.host) for (const e of G.ents.values()) if (loose(e) && e.body.isEnabled() && !readyAt(e.p.z + G.origin.z)) park(e); }
  const want = []; for (const z of zs) for (let i = floor((z - BEHIND) / CH) - 1; i <= floor((z + AHEAD) / CH) + 1; i++) if (!chunks.has(i)) want.push(i); want.sort((a, b) => near(a) - near(b)); for (const i of want) { announce(i); if (budget < 1e6 && ++told >= 1) break; }
  const todo = [...chunks.values()].filter(c => (c.stage < 3 || c.stale || c.gen) && here(c.i, BEHIND, AHEAD) && chunks.has(c.i - 1) && chunks.has(c.i + 1)).sort((a, b) => near(a.i) - near(b.i));
  for (const c of todo) { if (near(c.i) < 150 && c.stage < 2) { finish(c); continue; } if (performance.now() - t0 > budget) break; if (!c.gen) { c.stale = false; c.ms = 0; c.gen = build(c); } const t = performance.now(); let d; do d = c.gen.next().done; while (!d && performance.now() - t0 < budget); c.ms += performance.now() - t; if (d) { c.gen = null; if (c.stage < 3) c.stage = 3; count(c); } if (budget > 1e6) continue; if (performance.now() - t0 > budget) break; }
  if (budget < 1e6 && !todo.length && idle.length && performance.now() - t0 < .5) idle.pop()(); stats.slice = performance.now() - t0;
}
on('rebase', (dx, dz) => { for (const c of chunks.values()) if (c.ground) { c.ground.position.x -= dx; c.ground.position.z -= dz; } for (const m of [front, bolt, hole?.mesh]) if (m) { m.position.x -= dx; m.position.z -= dz; } cam0.x -= dx; cam0.z -= dz; });
// Jump up the road, for tests and for ?km=40. Whoever sits in something takes it along.
G.warp = km => { const z = km * 1000, p = G.me, k = floor(z / 1024) * 1024 - G.origin.z; if (k) rebase(0, k); const x = G.roadX(z), e = p.seat && get(p.seat.to), y = G.height(x, z); if (e) { place(e, V(x - G.origin.x, y + 1, z - G.origin.z), q4.setFromEuler(e4.set(0, atan(slopeX(z)), 0))); e.body?.setLinvel({ x: 0, y: 0, z: 0 }, true); } p.pos.set(x - G.origin.x, y + 1, z - G.origin.z); p.vel.set(0, 0, 0); sweep = 0; stream(1e9); if (e && parked.has(e.id)) release(floor(z / CH)); };

/* =====================================================================================================================
   SKY, CLOCK AND WEATHER
   ===================================================================================================================== */
const DAYLEN = 1440, KINDS = {                                         // cloud, rain, dust, fog, snow, hail, heat, wind in m/s, lightning, degrees
  clear: { cloud: .18, wind: 4 }, rain: { cloud: .92, rain: .85, wind: 11, temp: -6 }, dust: { cloud: .4, dust: 1, wind: 27, temp: 3 }, fog: { cloud: .55, fog: .62, wind: 1.5, temp: -4 }, heat: { cloud: .02, heat: 1, wind: 2, temp: 13 }, snow: { cloud: .9, snow: 1, wind: 12, temp: -8 }, hail: { cloud: .95, hail: 1, rain: .3, wind: 13, temp: -10 }, storm: { cloud: 1, rain: 1, wind: 21, bolt: 1, temp: -7 },
}, FRONT = { rain: ['#4d5a66', 0, 1, 0, 230], dust: ['#b57a43', 1, 0, 0, 190], snow: ['#aebccb', .5, .7, 0, 210], hail: ['#46565a', .2, .9, .4, 250], storm: ['#343b4a', .3, .8, 1, 280] };
const W = G.weather; Object.assign(W, { kind: 'clear', rain: 0, dust: 0, fog: 0, snow: 0, hail: 0, heat: 0, cloud: .2, night: 0, temp: 20, wet: 0, snowy: 0, bolt: 0, speed: 4, front: null, flash: 0 }); W.wind ||= V(); G.day = .36;
let sky, sun, hemi, front, bolt, drops, puffs, pmrem, envRT, off = 0, eSky = null, flashT = 0, nextBolt = 6, envAge = 99, envKey = '', wetness = 0, snowy = 0, cover = 0, coverT = 0, fair = -1, boltLife = 0; const cam0 = V(), camV = V(), sunDir = V(0, 1, 0), moonDir = V(), lightDir = V(0, 1, 0), windDir = V(1, 0, 0), thunder = [], lv = { cloud: .2, rain: 0, dust: 0, fog: 0, snow: 0, hail: 0, heat: 0, wind: 4, bolt: 0, temp: 0 }, climate = {};
define('weather', { model: () => new T.Group(), tags: ['nograb'], state: { now: 0, day: .36, k: 'clear', nx: 'rain', t0: 0, len: 260, az: .4, seed: 1 }, spawned: e => { eSky = e; off = e.state.now - G.time; } });
const clock = () => G.time + off, pickKind = z => { const m = mixAt(z), b = B[m.k > .5 ? m.b : m.a], t = b.kinds; let n = 0; for (const k in t) n += t[k]; n *= Math.random(); for (const k in t) if ((n -= t[k]) <= 0) return k === 'heat' && (G.day < .36 || G.day > .66) ? 'fog' : k; return 'rain'; };
function phase() { const s = eSky.state, p = clock() - s.t0; if (G.host && p > s.len) { const z = (G.me?.pos.z || 0) + G.origin.z; if (s.k === 'clear') { s.k = s.nx; s.len = 80 + Math.random() * 130; } else { s.k = 'clear'; s.nx = pickKind(z + 1500); s.len = 170 + Math.random() * 260; s.az = (Math.random() - .5) * 1.7; } s.t0 = clock(); s.seed = Math.random(); touch(eSky); emit('weather', s.k); return 0; } return p; }
// G.setWeather('dust') sends it now; with a delay in seconds you see it coming first.
G.setWeather = (kind, delay = 0, len = 150) => { const s = eSky.state; if (delay) Object.assign(s, { k: 'clear', nx: kind, t0: clock(), len: delay }); else Object.assign(s, { k: kind, t0: clock() - 60, len: len + 60 }); touch(eSky); emit('weather', s.k); };
// Sleep and other jumps in time: clock, weather and the machine up ahead all move on together.
G.skipTime = sec => { if (!eSky || !(sec > 0)) return; off += sec; eSky.state.now = clock(); eSky.state.jump = (eSky.state.jump || 0) + 1; touch(eSky); emit('skip', sec); };
G.setDay = d => { eSky.state.day = d - clock() / DAYLEN; touch(eSky); };

function climateAt(z) { const m = mixAt(z); for (const k of ['cloud', 'rain', 'dust', 'fog', 'snow', 'heat', 'ice', 'wet']) climate[k] = blend(m, b => b.air[k] || 0); climate.temp = blend(m, b => b.temp); return m; }
function weather(dt, fast) {                                          // numbers only: runs in the fixed step on every machine
  if (!eSky) return; const s = eSky.state, z = (G.me?.pos.z || 0) + G.origin.z, p = phase(), k = KINDS[s.k], ramp = s.k === 'clear' ? 1 : clamp(p / (s.k === 'fog' || s.k === 'heat' ? 35 : 9)) * clamp((s.len - p) / 22), left = s.len - p; climateAt(z); W.kind = s.k; if (G.host && !!s.calm !== (G.storm === false)) { s.calm = G.storm === false ? 1 : 0; touch(eSky); } W.calm = !!s.calm;      /* Settings: Weather at the machine (storm, fog, dusk, black smoke). The host's choice, for everybody: rain and wind change how things drive and roll */
  G.day = ((s.day + clock() / DAYLEN) % 1 + 1) % 1;
  const coming = s.k === 'clear' && FRONT[s.nx] && left < 85 ? left / 85 : 0; W.front = coming ? { kind: s.nx, dist: coming * 1500, az: s.az } : null;
  const day = smooth(-.05, .3, sunDir.y); for (const n in lv) { const c = n === 'cloud' ? max(climate.cloud || 0, KINDS.clear.cloud, coming && lerp(KINDS.clear.cloud, KINDS[s.nx].cloud, .8 * (1 - coming) ** 1.3)) : n === 'wind' ? 4 : n === 'heat' ? climate.heat * day : climate[n] && n !== 'temp' ? climate[n] : 0, t = k[n] === undefined ? c : max(n === 'temp' ? -99 : c, lerp(c, k[n], ramp)); lv[n] = fast ? t : damp(lv[n], t * (n === 'heat' ? day : 1), n === 'wind' ? .5 : .35, dt); }
  { const k = G.fog?.storm(z) || 0; if (k > .001) for (const n of ['rain', 'bolt', 'cloud', 'dust', 'snow', 'hail', 'heat', 'fog']) { const t = lerp(lv[n], n === 'rain' ? .4 : n === 'cloud' ? .6 : KINDS.storm[n] || 0, k); lv[n] = fast ? t : damp(lv[n], t, .8, dt); } W.sea = k; if (k > .001) lv.wind = max(lv.wind, 25 * k); }      // a storm of its own hangs around the big machine, whatever the weather is elsewhere
  if (coming && coming < .5) lv.wind = max(lv.wind, lerp(4, KINDS[s.nx].wind * .7, 1 - coming * 2)); Object.assign(W, { rain: lv.rain, dust: lv.dust, fog: lv.fog, snow: lv.snow, hail: lv.hail, heat: lv.heat, cloud: lv.cloud, bolt: lv.bolt }); W.temp = climate.temp + lv.temp + (day - .5) * 14; W.night = 1 - smooth(-.16, .03, sunDir.y);
  const t = clock(), gust = .72 + .5 * vnoise(t * .23, 1.5, 3) + .45 * smooth(.62, .9, vnoise(t * .7, 8.5, 4)), a = s.seed * 9 + spline(t, 60, 81) * .9, v = lv.wind * (gust + (W.sea || 0) * .32 * Math.sin(t * .62) * Math.sin(t * .23 + 1)); W.speed = v; windDir.set(cos(a) >= 0 ? 1 : -1, 0, sin(a) * .55).normalize(); W.wind.copy(windDir).multiplyScalar(v);      // metres per second. It used to be newtons, and everybody who read it as speed blew parked cars across the desert
  const wet = max(climate.wet, clamp(lv.rain * 1.25 + lv.hail * .3)); wetness = fast ? wet : wetness < wet ? min(wet, wetness + dt * .028) : max(wet, wetness - dt * .009); W.wet = wetness; const sn = clamp(max(0, lv.snow - .3) * 1.4); snowy = fast ? sn : snowy < sn ? min(sn, snowy + dt * .012) : max(sn, snowy - dt * .01); W.snowy = snowy;
  const km = z / 1000, slick = 1 - .15 * lineOf('wet', km, 0), fr = 1 + .05 * lineOf('smooth', km, 0), iced = climate.ice > .5 ? 0 : wetness; for (const n in DRY) G.grip[n] = DRY[n] * lerp(1, WET[n] ?? 1, iced) * (n === 'road' ? slick * fr * (1 - .45 * snowy) : 1);
  if (G.host) { if (!(floor(G.time / STEP) % 150)) { s.now = t; if (G.me) { eSky.p.copy(G.me.pos); eSky.mesh.position.copy(G.me.pos); } touch(eSky); } hurtBy(dt); weeds(dt); } else if (abs(s.now - t) > 3 && s.now !== s.seen) { s.seen = s.now; off = s.now - G.time; }
}
let gloom = 0; const MURK = [new T.Color().setRGB(.25, .28, .29), new T.Color().setRGB(.43, .42, .38)], murk = () => { const E = G.edge, d = E && !E.dead && !W.calm ? E.z - G.camera.position.z - G.origin.z : 1e9, k = smooth(2800, 800, Math.abs(d)); return gloom += (k - gloom) * .02; };      // the air around the big machine: a little darker, a little thicker
const outside = z => G.edge ? smooth(-10, 90, z + G.origin.z - G.edge.z) : 0;      // 0 in the made world, 1 where there is nothing: no weather, no sound
let hailT = 0, weedT = 4; const weedList = [];
function hurtBy(dt) { if (lv.hail < .35 || (hailT -= dt) > 0) return; hailT = .7 + Math.random(); for (const p of G.players.values()) if (!p.seat && !p.dead && outside(p.pos.z) < .5 && !ray(p.eye, { x: 0, y: 1, z: 0 }, 14, LAYER.CAR | LAYER.GROUND)) emit('hurt', p, 1.2 * lv.hail, 'hail'); }
function weeds(dt) {
  for (let i = weedList.length - 1; i >= 0; i--) { const e = get(weedList[i]); if (!e || e.keep) { weedList.splice(i, 1); continue; } if (abs(e.p.z - G.me.pos.z) > 170 || abs(e.p.x - G.me.pos.x) > 90) { remove(e); weedList.splice(i, 1); continue; } if (e.body.isEnabled() && !e.holder && W.speed > 7) e.body.applyImpulse({ x: W.wind.x * W.speed * .00031 * dt * 60, y: .012, z: W.wind.z * W.speed * .00031 * dt * 60 }, true); }
  if ((weedT -= dt) > 0 || !G.me) return; weedT = 3 + Math.random() * 6; const id = G.biome(G.me.pos.z + G.origin.z).id; if (W.speed < 9 || weedList.length > 3 || !['scrub', 'scrap', 'orchard', 'solar', 'canyon', 'glass'].includes(id)) return; const z = G.me.pos.z + 45 + Math.random() * 90, az = z + G.origin.z, x = G.roadX(az) - sign(W.wind.x) * (16 + Math.random() * 10); if (!readyAt(az) || G.edge?.past(az) > -60) return; const e = spawn('cableweed', { pos: [x - G.origin.x, G.height(x, az) + .6, z] }); weedList.push(e.id);
}

/* ---------- light and colour ---------- */
const Q = Object.fromEntries(Object.entries({ nTop: '#070a1a', nMid: '#0f1830', nHor: '#1e2b45', dTop: '#35426f', dMid: '#b06a72', dHor: '#f2a262', rose: '#ffab92', grey: '#8a9197', greyD: '#5d666d', dust: '#b98350', dustT: '#8d6544', fog: '#b9bfbc', white: '#d7dee4' }).map(([k, h]) => [k, raw(h)])), cT = new T.Color(), cM = new T.Color(), cH = new T.Color(), cF = new T.Color(), tmp = new T.Color(), WARM = new T.Color('#ff9550'), NOON = new T.Color('#fff0d6'), MOON = new T.Color('#a4b8ff'), lum = c => c.r * .3 + c.g * .59 + c.b * .11;
let sunk = 0, evening = 0; const LATE = .758, EARLY = .262;             // where the sun stands near the big machine, whatever the clock says: low, late in the afternoon. Never night there
const dusk0 = d => { const n = G.nightfall || 0; if (n <= 0 && evening < .002) { sunk = 0; return d; } sunk ||= d > .1 && d < .42 ? -1 : 1; let x = d > .9 && sunk < 0 ? d - 1 : d < .1 && sunk > 0 ? d + 1 : d; x = lerp(x, sunk < 0 ? EARLY : LATE, smooth(0, 1, evening)); return (lerp(x, sunk < 0 ? -.02 : .98, n) + 1) % 1; };      // G.nightfall 0..1: only the picture turns to night (the ending), by the shorter way; the clock runs on. evening: late afternoon near the big machine, from the day and from the night
function paintSky(dt) {
  { const E = G.edge, k = E && !E.dead && !W.calm ? smooth(3000, 900, Math.abs(E.z - G.camera.position.z - G.origin.z)) : 0; evening += (k - evening) * (1 - Math.exp(-(dt || .016) / (k > evening || W.calm ? 3 : 14))); }
  const z = G.camera.position.z + G.origin.z, m = mixAt(z), k = smooth(0, 1, m.k), a = B[m.a], b = B[m.b], d = dusk0(G.day), ang = d > .22 && d < .8 ? (d - .22) / .58 * PI : PI + (((d - .8 + 1) % 1) / .42) * PI;
  sunDir.set(cos(ang), sin(ang) * .98, -.52 * cos(ang) - .3 * max(0, sin(ang))).normalize(); moonDir.set(-cos(ang) * .8, max(.05, -sin(ang)) * .8 + .1, .55).normalize(); const e = sunDir.y, day = smooth(-.07, .2, e), dusk = smooth(-.2, -.01, e) * (1 - smooth(.05, .36, e)), night = 1 - smooth(-.22, -.02, e);
  const over = clamp(W.cloud * 1.25 - .3), dst = smooth(0, .9, W.dust), fg = clamp(W.fog * 1.3), sn = clamp(W.snow + W.hail * .4);
  const mixin = (o, key, n, q) => { o.copy(a[key]).lerp(b[key], k).multiplyScalar(lerp(.10, 1, day)).lerp(q, dusk * .82).lerp(n, night * .93); }; mixin(cT, 'top', Q.nTop, Q.dTop); mixin(cM, 'mid', Q.nMid, Q.dMid); mixin(cH, 'hor', Q.nHor, Q.dHor);
  const li = lerp(.13, 1, max(day, dusk * .55)), wash = (g1, g2, amt) => { if (amt <= 0) return; cT.lerp(tmp.copy(g1).multiplyScalar(li), amt); cM.lerp(tmp.copy(g2).multiplyScalar(li), amt); cH.lerp(tmp.copy(g2).multiplyScalar(li * 1.06), amt * .85); };
  wash(Q.greyD, Q.grey, over * .8); wash(Q.white, Q.white, sn * .55); wash(Q.fog, Q.fog, fg * .75); wash(Q.dustT, Q.dust, dst * .95); if (gloom > .001) wash(MURK[0], MURK[1], gloom * .18);
  const hz = clamp(1 - over * .75 - dst * .8 - fg * .6); U.uTop.value.copy(cT); U.uMid.value.copy(cM); U.uHor.value.copy(cH); U.uGlow.value.setRGB(.10 * day + .52 * dusk, .075 * day + .2 * dusk, .04 * day + .03 * dusk).multiplyScalar(hz * (1 - night)); U.uSun.value.copy(sunDir); U.uMoon.value.copy(moonDir); U.uDisc.value = hz * smooth(-.06, .02, e); U.uNight.value = night * clamp(1 - over * .9 - dst - fg); U.uTilt.value = -Math.atan2(sunDir.x, max(.18, sunDir.y)) * .9 * smooth(-.1, .1, e);
  { const s = eSky?.state, t = clock(), v = clamp(.66 + .75 * (vnoise(t / 340 + z / 9000, (s?.seed || 0) + 3.5, 12) - .5) * 1.6, .38, .95); const go = v * (1 - .6 * W.heat) * lerp(1, .6, night) * (W.front ? lerp(.45, 1, clamp(W.front.dist / 1500)) : lerp(1, .5, over)); fair = fair < 0 ? go : damp(fair, go, .25, dt || 0); U.uFair.value = fair * (1 - smooth(.1, .7, W.dust + W.fog)); U.uShade.value = .62 * smooth(.02, .2, e) * hz * (1 - over);      // how many clouds a fair day has: the same for everybody, another number every few minutes
    U.uDrift.value.set(((G.origin.x + t * 9) / 900) % 6, ((G.origin.z + t * 4) / 900) % 6); }
  U.uCloud.value = W.cloud; U.uCloudLit.value.copy(cH).lerp(tmp.setRGB(1, .98, .95), .55 * day).multiplyScalar(lerp(1.05, .82, over)).lerp(Q.rose, dusk * .55 * (1 - over)); U.uCloudDark.value.copy(cM).multiplyScalar(lerp(.86, .55, over)); const fa = a.far, fb = b.far; U.uFar.value.set(lerp(fa[0], fb[0], k), lerp(fa[1], fb[1], k), lerp(fa[2], fb[2], k), 0); U.uFarCol.value.copy(a.farc).lerp(b.farc, k).multiplyScalar(lerp(.16, 1, day)); U.uGround.value.copy(a.c1).lerp(b.c1, k); tmp.setRGB(lum(U.uGround.value), lum(U.uGround.value), lum(U.uGround.value)); U.uGround.value.r = sqrt(U.uGround.value.r) * li; U.uGround.value.g = sqrt(U.uGround.value.g) * li; U.uGround.value.b = sqrt(U.uGround.value.b) * li;
  const near2 = G.fog.storm(z), thick = 1 + 2.2 * (W.front ? smooth(420, 55, W.front.dist) : 0) + 9 * W.dust + 1.7 * W.rain * (1 - .75 * near2) + 4.2 * max(0, W.snow - .1) + 2 * W.hail, soup = 8.5 * W.fog + 3 * murk() * (1 - near2); G.fog.clear = 870 / thick; G.scene.fog.far = G.fog.mode === 2 ? G.fog.clear : min(870 / (thick + soup), G.fog.sight); G.scene.fog.near = min(110, G.scene.fog.far * .1); cF.copy(cH); if (W.flash > .02) cF.lerp(Q.white, W.flash * .3); if (gloom > .001) cF.lerp(tmp.setRGB(cF.r * .84, cF.g * .81, cF.b * .77), gloom); U.uHaze.value.copy(cF); U.uMurk.value = gloom; U.uFogD.value.set(G.scene.fog.near, G.scene.fog.far); U.uLit.value = li; const out = outside(G.camera.position.z); if (out > 0) cF.lerp(U.uVoid.value, out); G.scene.fog.color.setRGB(cF.r, cF.g, cF.b, T.SRGBColorSpace);
  // one lamp for sun and moon, turned in small steps so the shadows do not crawl
  const byDay = e > -.03, want = byDay ? sunDir : moonDir; if (lightDir.angleTo(want) > .0055) lightDir.copy(want); if (lightDir.y < .07) { lightDir.y = .07; lightDir.normalize(); }
  sun.color.copy(byDay ? tmp.copy(WARM).lerp(NOON, smooth(.03, .42, e)) : MOON); sun.intensity = (byDay ? 3.7 * smooth(-.03, .16, e) : .75 * smooth(-.04, -.2, e)) * lerp(1, .16, over) * (1 - .82 * dst) * (1 - .7 * fg); hemi.color.setRGB(cT.r ** 2, cT.g ** 2, cT.b ** 2).lerp(tmp.setRGB(cM.r ** 2, cM.g ** 2, cM.b ** 2), .55).multiplyScalar(1.15); const hl = max(.001, lum(hemi.color)); hemi.color.multiplyScalar(1 / hl).lerp(tmp.setRGB(1, 1, 1), .35);
  hemi.groundColor.copy(a.c1).lerp(b.c1, k).multiplyScalar(.75); hemi.intensity = lerp(.34, 1.45, max(day, dusk * .5)) * lerp(1, .82, over) * (1 - .3 * dst) + W.flash * 3.2; G.scene.environmentIntensity = .62;
  const cs = G.camera, sh = sun.shadow.camera, tx = 144 / 2048, fx = p4.set(0, 0, -1).applyQuaternion(cs.quaternion), fl = hypot(fx.x, fx.z) || 1, cx = cs.position.x + fx.x / fl * 34, cz = cs.position.z + fx.z / fl * 34 + G.origin.z % 1024, right = s4.set(0, 1, 0).cross(lightDir).normalize(), upv = camV2.copy(lightDir).cross(right), pr = cx * right.x + cz * right.z, pu = cx * upv.x + cs.position.y * upv.y + cz * upv.z, dr = round(pr / tx) * tx - pr, du = round(pu / tx) * tx - pu;
  sun.target.position.set(cs.position.x + fx.x / fl * 34 + right.x * dr + upv.x * du, cs.position.y + upv.y * du, cs.position.z + fx.z / fl * 34 + right.z * dr + upv.z * du); sun.position.copy(sun.target.position).addScaledVector(lightDir, 170); sun.target.updateMatrixWorld();
  // reflections for paint and chrome: a small copy of the sky, redrawn only when it has changed
  if ((envAge += dt) > 4) { const key = [cT, cH].map(c => [c.r, c.g, c.b].map(v => round(v * 14))).join(); if (key !== envKey) { envKey = key; envAge = 0; const t = pmrem.fromScene(sky.env, 0, .1, 100); G.scene.environment = t.texture; envRT?.dispose(); envRT = t; } else envAge = 2; }
}
const camV2 = V();
function showWeather(dt) {
  const c = G.camera, cp = c.position, t = clock(); sky.mesh.position.copy(cp); U.uTime.value = t % 7200; U.uWet.value = wetness; U.uRain.value = W.rain; U.uSnow.value = snowy; U.uFreeze.value = climate.ice || 0; U.uHeat.value = W.heat; U.uGust.value.set(windDir.x * W.speed / 9, W.speed / 28, windDir.z * W.speed / 9); let lo = 1e9; for (const q of chunks.values()) if (q.stage === 3) lo = min(lo, q.i); let back = lo; U.uBack.value = back * CH - G.origin.z + 6; const nil = 1 - outside(cp.z); U.uLine.value.set(G.line?.color || '#efe6d0');
  camV.copy(cp).sub(cam0); if (camV.lengthSq() > 900) camV.set(0, 0, 0); camV.divideScalar(max(dt, .004)); cam0.copy(cp); if ((coverT -= dt) < 0) { coverT = .2; const r = G.me && ray(cp, { x: 0, y: 1, z: 0 }, 9, LAYER.CAR | LAYER.GROUND); const dry = roofs(cp), car = G.me?.seat && get(G.me.seat.to)?.def.parts; cover = G.colossus?.inside(cp) ? 40 : car ? 1.75 : dry || !r ? 0 : 3.2; indoors(cp, !!r); }
  // what falls
  const sea = G.fog.storm(cp.z + G.origin.z) * nil, squall = sea * smooth(17, 31, W.speed), n = W.hail > .3 ? 'hail' : W.snow > W.rain * .6 ? 'snow' : 'rain', amt = (n === 'hail' ? W.hail : n === 'snow' ? W.snow : W.rain) * nil, u = drops.material.uniforms, D = { hail: [15, .016, .014, 1400, .95], snow: [1.9, .02, .012, 5200, .85], rain: [15, .0042 + .0008 * sea, .026 + .006 * sea, 6500, .42 - .06 * sea] }[n], ws = W.speed * (n === 'snow' ? .55 : .35 + .35 * sea);
  drops.visible = amt > .03; if (drops.visible) { p4.set(windDir.x * ws, -D[0], windDir.z * ws); u.uOff.value.addScaledVector(p4, dt); for (const [k, q] of [['x', 32], ['y', 16], ['z', 32]]) u.uOff.value[k] = ((u.uOff.value[k] % q) + q) % q; u.uCam.value.copy(cp); u.uStreak.value.copy(p4).sub(camV).multiplyScalar(D[2] * (n === 'snow' ? .5 : 1)); if (u.uStreak.value.length() > 1.6) u.uStreak.value.setLength(1.6); u.uSize.value = D[1]; u.uFl.value = n === 'snow' ? 1 : 0; u.uAl.value = D[4]; u.uCol.value.copy(cH).lerp(Q.white, n === 'rain' ? .45 : .8).multiplyScalar(n === 'rain' ? 1.15 : lerp(.35, 1.05, clamp(lum(cH) * 1.4))); u.uIn.value = cover; drops.geometry.instanceCount = floor(D[3] * clamp(amt)); }
  const v = puffs.material.uniforms, pa = max(W.dust, G.fog.mode === 1 ? W.fog * .8 : 0, W.speed > 9 ? .12 : 0, .35 * sea + .6 * squall) * nil; puffs.visible = pa > .04; if (puffs.visible) { v.uOff.value.addScaledVector(windDir, W.speed * (.8 + .5 * sea) * dt); for (const [k, q] of [['x', 64], ['y', 14], ['z', 64]]) v.uOff.value[k] = ((v.uOff.value[k] % q) + q) % q; v.uCam.value.copy(cp); v.uSize.value = 1.8 + W.fog * 2.5; v.uCol.value.copy(cH).multiplyScalar(1.05); v.uAl.value = .05 + .085 * W.dust + .04 * W.fog + .035 * sea + .05 * squall; v.uIn.value = cover; puffs.geometry.instanceCount = floor(620 * clamp(pa)); }
  // what is coming
  const f = W.front, s = eSky?.state, tail = s && s.k !== 'clear' && FRONT[s.k] ? clock() - s.t0 : 99, F = f ? FRONT[f.kind] : tail < 7 ? FRONT[s.k] : null; front.visible = !!F; if (F) { const q = front.material.uniforms, dist = f ? max(55, f.dist) : 55; const fz = cp.z + cos(s.az) * dist + G.origin.z, foot = min(G.height(G.roadX(fz), fz), cp.y - 1.5); q.uFoot.value = foot; q.uH.value = F[4]; front.position.set(cp.x, foot - 4, cp.z); front.scale.set(dist, F[4] * 3.4, dist); front.rotation.y = s.az; q.uCol.value.copy(raw(F[0])).multiplyScalar(lerp(.16, 1, clamp(lum(cH) * 1.5))); { const l = max(.02, lum(cM)), c = q.uCol.value; c.setRGB(c.r * lerp(1, cM.r / l, .55), c.g * lerp(1, cM.g / l, .55), c.b * lerp(1, cM.b / l, .55)); } q.uKind.value.set(F[1], F[2], F[3], s.seed * 7); q.uD.value = dist; q.uA.value = f ? smooth(1500, 1250, f.dist) * .97 : clamp(1 - tail / 7) * .9; q.uA.value *= G.edge ? smooth(500, 3500, -G.edge.past(cp.z + G.origin.z)) : 1; if (F[3] && Math.random() < dt * .5 * F[3]) flashT = .28; }
  // lightning
  if (W.bolt > .45 && nil > .5 && (nextBolt -= dt) < 0) { nextBolt = (3.5 + Math.random() * 11) * (1 - .55 * sea); const a = Math.random() * TAU, d = Math.random() < .12 ? 60 + Math.random() * 60 : 160 + Math.random() * 480, x = cp.x + sin(a) * d, z = cp.z + cos(a) * d, y = G.height(x + G.origin.x, z + G.origin.z); if (bolt) { bolt.removeFromParent(); bolt.geometry.dispose(); bolt.material.dispose(); } bolt = makeBolt(Math.random); bolt.position.set(x, y, z); G.scene.add(bolt); boltLife = .32; flashT = .5; thunder.push([d / 340, V(x, y + 20, z), clamp(1.3 - d / 700, .3, 1)]); }
  if (bolt) { boltLife -= dt; bolt.visible = boltLife > 0 && (boltLife > .24 || boltLife % .08 > .035); bolt.lookAt(cp.x, bolt.position.y, cp.z); } flashT = max(0, flashT - dt); W.flash = flashT > 0 ? flashT * 2 * (.45 + .55 * (floor(flashT * 24) % 2)) : 0; U.uFlash.value = W.flash;
  for (let i = thunder.length - 1; i >= 0; i--) if ((thunder[i][0] -= dt) < 0) { const [, p, l] = thunder.splice(i, 1)[0]; G.sfx.play('thunder', p, l, .8 + Math.random() * .35); if (G.host) emit('noise', p, l, null); }
  for (const q of chunks.values()) { const g = q.ground; if (!g) continue; const d = abs(g.position.z + 64 - cp.z); for (const o of g.children) if (o.userData.near) o.visible = d < 250; if (q.lamps) for (const l of q.lamps) l.visible = W.night > .3 && U.uBeat.value - g.position.z - l.position.z > 116 && (!l.userData.lamp || (t + q.i * 3.7) % 17 > .3); }
  sounds(t, cp, dt);
}
/* ---------- what the wasteland sounds like ---------- */
/* how far from the weather you are, 0..1: something over your head, and walls around it. In a house nearly 1, under a petrol station's roof .4, in a car .5. It changes over a second or two */
/* rooms and the machine keep the rain out as whole boxes: six nearest. true: the camera is in one of them */
const dryM = new T.Matrix4(), dryS = V(), dryAt = [];
function roofs(c) {
  dryAt.length = 0; let inn = false; const add = (m, w, h, d, x, y, z) => { dryM.makeTranslation(x, y, z).premultiply(m).scale(dryS.set(w / 2, h / 2, d / 2)); const far = Math.hypot(dryM.elements[12] - c.x, dryM.elements[14] - c.z) - Math.hypot(w, d) / 2; if (far < 20) dryAt.push([far, dryM.clone().invert()]); };
  if (G.places?.live) for (const p of G.places.live.values()) { if (!p.b?.slabs || p.far > 60) continue; p.root.updateMatrixWorld(); for (const s of p.b.slabs) if (s.dry) add(m4.multiplyMatrices(p.root.matrixWorld, s.m), s.w - .12, s.dry + .5, s.d - .12, 0, s.dry / 2, 0); }
  const e = G.colossus?.e; if (e) add(e.mesh.matrixWorld, 28, 27, 69.5, 0, 11.5, -42.7); dryAt.sort((a, b) => a[0] - b[0]); ROOFN.value = min(6, dryAt.length);
  for (let i = 0; i < ROOFN.value; i++) { ROOFS.value[i].copy(dryAt[i][1]); dryS.copy(c).applyMatrix4(dryAt[i][1]); if (max(abs(dryS.x), abs(dryS.y), abs(dryS.z)) < 1) inn = true; } return inn;
}
/* is that place under a roof: in the machine, in a room, under a canopy or in a garage. Asked a few times a second by whoever weather sticks to */
G.sheltered = p => { if (G.colossus?.inside(p)) return true; for (const q of G.places?.live?.values() || []) if (q.b?.slabs && q.far < 90) { q.root.updateMatrixWorld(); for (const s of q.b.slabs) if (s.dry) { dryS.copy(p).applyMatrix4(dryM.multiplyMatrices(q.root.matrixWorld, s.m).invert()); if (abs(dryS.x) < s.w / 2 && abs(dryS.z) < s.d / 2 && dryS.y > -1 && dryS.y < s.dry + .5) return true; } } return !!ray({ x: p.x, y: p.y + 2.6, z: p.z }, { x: 0, y: 1, z: 0 }, 9, LAYER.GROUND); };
/* something of the roadside (a rail, a post, a tree, a wreck) goes for good: what one sees and what one drives into, together. false: that collider is something else */
G.clearAway = col => { for (const c of chunks.values()) if (c.body && c.body === col.parent()) { const i = c.yields?.frags.findIndex(f => f.col === col || f.more?.some(x => x.col === col)) ?? -1; if (i >= 0) { G.giveway.take(c.yields, i); return true; } const o = c.owned?.find(o => o.col === col); if (!o?.im) return false; for (const x of c.owned) if (x.im === o.im && x.n === o.n) { if (x.col.isValid()) G.phys.removeCollider(x.col, false); } c.owned = c.owned.filter(x => x.im !== o.im || x.n !== o.n); o.im.instanceMatrix.array.fill(0, o.n * 16, o.n * 16 + 16); o.im.instanceMatrix.needsUpdate = true; return true; } return false; };
let shut = 0, shutT = 0; function indoors(c, roof) {
  if (!G.me) return; if (G.me.seat) { shutT = G.colossus?.inside(c) ? .8 : .5 - .28 * (G.draught?.() || 0); return; } if (!roof) roof = !!ray(c, { x: 0, y: 1, z: 0 }, 14, LAYER.CAR | LAYER.GROUND); if (!roof) { shutT = 0; return; } let n = 0; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; if (ray(c, { x: Math.sin(a), y: .12, z: Math.cos(a) }, 16, LAYER.CAR | LAYER.GROUND)) n++; } shutT = .3 + .7 * smooth(1, 7, n);
}
const HUSH = { wind: .80, rain: .72, duststorm: .82, hail: .6, snowhush: .85 };      // how much of each the walls take away
const loops = {}, LOUD = { wind: () => clamp(W.speed / 26) * .8 + .04, rain: () => W.rain, duststorm: () => max(W.dust, (W.sea || 0) * (.16 + .4 * smooth(17, 31, W.speed))), hail: () => W.hail, snowhush: () => W.snow * .5 }; let hum = '', humV = 0;
function sounds(t, p, dt) { G.indoors = shut = damp(shut, shutT, 1.6, dt);
  for (const n in LOUD) { const v = LOUD[n]() * (1 - .92 * outside(p.z)) * (1 - shut * HUSH[n]), l = loops[n] ||= { h: G.sfx.loop(n, () => G.camera.position), v: -1 }; if (abs(v - l.v) > .012) { l.v = v; l.h.set({ vol: v, pitch: n === 'wind' ? .8 + W.speed / 45 : 1 }); } }
  const m = mixAt(p.z + G.origin.z), id = B[m.k > .5 ? m.b : m.a].hum; if (id !== hum) { humV -= .01; if (humV <= 0) { loops.hum?.stop(); hum = id; humV = 0; loops.hum = G.sfx.loop('air-' + id, () => G.camera.position); } } else humV = min(.35, humV + .003); loops.hum?.set({ vol: (1 - outside(p.z)) * humV * (1 - .6 * W.rain) * (id === 'insects' ? .4 + .6 * W.night : 1), pitch: 1 });
}

system({ name: 'world', order: 1,
  init() {
    G.scene.fog = new T.Fog('#e6c79a', 90, 870); sky = makeSky(); G.scene.add(sky.mesh); front = makeFront(); drops = makeFall(6500, false); puffs = makeFall(700, true); G.scene.add(front, drops, puffs); makeBoards(); pmrem = new T.PMREMGenerator(G.renderer);
    sun = new T.DirectionalLight('#fff', 3); hemi = new T.HemisphereLight('#fff', '#a86', 1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .06; Object.assign(sun.shadow.camera, { left: -72, right: 72, top: 72, bottom: -72, near: 10, far: 420 }); G.scene.add(sun, sun.target, hemi); G.sun = sun;
    G.height(0, 0); for (const n in SHAPES) idle.push(() => shape(n));
  },
  fixed(dt) { if (live) { stream(1.7); weather(dt); } }, frame(dt) { if (!live) return; paintSky(dt); showWeather(dt); },
});
on('ready', () => {
  if (G.host && !eSky) spawn('weather', { state: { seed: rnd(3, 90), az: rnd(4, 90) - .5, nx: ['dust', 'rain'][floor(rnd(5, 90) * 2)], len: 230 + rnd(6, 90) * 120 } }); live = true; const km = Number(new URLSearchParams(location.search).get('km')); if (km) G.warp(km); else stream(1e9); weather(STEP, true); G.renderer.compile(G.scene, G.camera);
});
