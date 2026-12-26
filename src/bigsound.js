// The very big noises, worked out sample by sample: the machine's horn, its groaning steel, the bomb, the well. sound.js registers them (`raw`).
// Everything is our own arithmetic: no recordings, so src/tapes.json stays as it is.
const RATE = 32000, TAU = Math.PI * 2, { sin, cos, exp, abs, min, max, floor, tanh, pow } = Math;
const buf = s => new Float32Array(Math.round(s * RATE)), cl = (x, a = 0, b = 1) => min(b, max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const each = (a, f) => { for (let i = 0; i < a.length; i++) a[i] = f(i / RATE, i, a[i]); return a; };
const low = (a, f, n = 1) => { for (let p = 0; p < n; p++) { let y = 0; for (let i = 0; i < a.length; i++) { const k = 1 - exp(-TAU * (typeof f === 'function' ? f(i / RATE) : f) / RATE); a[i] = y += k * (a[i] - y); } } return a; };
const high = (a, f) => { let y = 0; const k = 1 - exp(-TAU * f / RATE); for (let i = 0; i < a.length; i++) { y += k * (a[i] - y); a[i] -= y; } return a; };
const noise = (s, r) => each(buf(s), () => r() * 2 - 1);
const add = (a, b, g = 1, at = 0) => { const o = Math.round(at * RATE); for (let i = max(0, -o); i < b.length && i + o < a.length; i++) a[i + o] += b[i] * g; return a; };
const peak = (a, v = 1) => { let m = 1e-9; for (const x of a) m = max(m, abs(x)); for (let i = 0; i < a.length; i++) a[i] *= v / m; return a; };
// a very large empty place: eight loops of different length, each darker every time round
function hall(a, secs, wet, dark = 1800, pre = .04) {
  const L = [.0797, .0893, .0991, .1117, .1249, .1373, .1511, .1693], out = new Float32Array(a.length), o0 = Math.round(pre * RATE); for (const l of L) { const n = Math.round(l * RATE), d = new Float32Array(n), g = pow(.001, l / secs), k = 1 - exp(-TAU * dark / RATE); let j = 0, y = 0; for (let i = 0; i < a.length; i++) { const x = d[j]; y += k * (x - y); d[j] = (i >= o0 ? a[i - o0] : 0) + y * g; out[i] += x; if (++j === n) j = 0; } }
  for (const l of [.0131, .0047]) { const n = Math.round(l * RATE), d = new Float32Array(n); let j = 0; for (let i = 0; i < out.length; i++) { const x = out[i], b = d[j]; d[j] = x + b * .6; out[i] = b - d[j] * .6; if (++j === n) j = 0; } } for (let i = 0; i < a.length; i++) a[i] += out[i] * wet / 4; return a;
}
// the hills answer: [seconds, how loud, how dark]
const hills = (a, list) => { const s = a.slice(); for (const [t, g, f] of list) add(a, low(s.slice(), f, 2), g, t); return a; };
const saws = (f, bend, t, st) => { st.p = (st.p || 0) + f * bend / RATE; const x = st.p % 1; return x * 2 - 1; };

/* ---------- the horn: a fog horn on a coast nobody lives on. Three clean pipes, no rattle: one long note, the little drop at its end, then the hills give it back ---------- */
export function horn(r) {
  const a = buf(13), pipes = [[73.4, 1], [73.66, .7], [110.1, .42]].map(([f, g]) => ({ f, g, p: r() })), blow = [[.04, 4.6, 1], [6.6, 1.9, .62]], N = 13, tone = Array.from({ length: N }, (_, i) => { const n = i + 1; return pow(n, -.95) * (1 + 1.3 * exp(-((n * 73.4 - 300) ** 2) / 24000)) * (n % 2 ? 1 : .8); });
  each(a, t => {
    let x = 0; for (const [at, len, g] of blow) { const u = t - at; if (u < 0 || u > len + .5) continue; const e = sm(0, .22, u) * (1 - sm(len, len + .42, u)) * g, bend = 1 - .035 * exp(-u * 9) - .16 * sm(len - .02, len + .45, u), open = 2 + 11 * sm(.03, .5, u) * (1 - .7 * sm(len - .05, len + .35, u)); for (const q of pipes) { q.p += q.f * bend / RATE; let y = 0; for (let n = 1; n <= N; n++) { const k = cl(open - n + 1); if (k > 0) y += sin(TAU * q.p * n) * tone[n - 1] * k; } x += y * q.g * e; } } return x;
  });
  peak(a); hills(a, [[1.25, .42, 1500], [2.6, .28, 1000], [4.3, .19, 700], [6.2, .11, 480]]); return high(hall(a, 5.5, .3, 1700, .08), 30);
}
/* ---------- real steel, recorded in shipyards (CC0, docs/CREDITS.md), made as big as the machine: slower, so deeper, with its own shadow an octave below, in a very large place. x: the recordings, cut into takes by sound.js ---------- */
const slow = (s, k, bend = 0) => { const o = new Float32Array(Math.floor(s.length / k)); let p = 0; for (let i = 0; i < o.length && p < s.length - 1; i++) { const j = p | 0, f = p - j; o[i] = s[j] * (1 - f) + s[j + 1] * f; p += k * (1 - bend * i / o.length); } return o; };
const ends = (s, a = .03, b = .5) => { const n = s.length, A = a * RATE, B = min(n * .4, b * RATE); for (let i = 0; i < n; i++) s[i] *= min(1, i / A, (n - i) / B); return s; };
function huge(r, x, n, len, plan) {
  const out = buf(n * (len + .03)); for (let v = 0; v < n; v++) { const s = buf(len); for (const { set, take, k, g, at = 0, bend = .1 } of plan(v)) { const l = x[set] || x[0], t = l[take % l.length]; add(s, peak(ends(slow(t, k, bend))), g, at); }
    let e = 0, p = 0; each(s, (t, i, y) => { e += (abs(y) - e) * (abs(y) > e ? .002 : .0002); p += (41 - 9 * t / len) / RATE; return y + sin(TAU * p) * e * .75; }); high(s, 30); peak(s); each(s, (t, i, y) => tanh(y * 1.25)); hills(s, [[.95, .2, 900], [2.1, .1, 600]]); hall(s, 4, .34, 2300, .05); add(out, peak(ends(s, .01, .7)), 1, v * (len + .03)); } return out;
}
const spare = r => { const a = groan(r), n = Math.round(6.03 * RATE); return [[0, 1, 2, 3].map(i => a.slice(i * n, i * n + 4.4 * RATE))]; };      // no recording at hand: worked out ones
export const wrench = (r, x) => huge(r, x?.[0] ? x : spare(r), 6, 8, v => v < 3 ? [{ set: 0, take: v, k: .62, g: 1 }, { set: 0, take: v, k: .34, g: .5, at: .15, bend: .2 }] : [{ set: 0, take: v, k: .8, g: .9, at: .5 }, { set: 1, take: v, k: .24, g: .7 }, { set: 2, take: v, k: .27, g: .5, at: 2.2, bend: .25 }]);
export const settle = (r, x) => huge(r, x?.[0] ? x : spare(r), 4, 6, v => [{ set: 0, take: v, k: v < 2 ? .5 : .38, g: 1 }, { set: 1, take: v, k: .5, g: .55, at: .25 }]);
/* ---------- steel under load: a stick and slip that gets slower and faster, heard through a body as big as a house ---------- */
export function groan(r) {
  const n = 4, len = 6, a = buf(n * (len + .03)); for (let v = 0; v < n; v++) {
    const s = buf(len), up = v % 2, f0 = [7, 19, 11, 26][v], f1 = [24, 9, 38, 12][v], modes = Array.from({ length: 11 }, (_, i) => ({ f: [41, 67, 98, 143, 211, 296, 387, 512, 694, 931, 1240][i] * (.86 + r() * .28), q: .9985 - i * .00018, a: 0, b: 0, g: 1 / (1 + i * .3) })); let ph = 0, last = 0;
    each(s, t => { const u = t / 4.4, e = sm(0, .12, u) * (1 - sm(.7, 1, u)), f = f0 * pow(f1 / f0, u) * (1 + .22 * sin(TAU * (.8 + v * .2) * t)); ph += f / RATE; let hit = 0; if (ph >= 1) { ph -= 1; hit = e * (.6 + r() * .8); } const x = hit + (r() - .5) * .006 * e; let o = 0; for (const m of modes) { const gl = m.f * (1 + (up ? .16 : -.13) * u), w = TAU * gl / RATE, y = x + 2 * m.q * cos(w) * m.a - m.q * m.q * m.b; m.b = m.a; m.a = y; o += y * sin(w) * m.g; } last = o; return tanh(o * 1.6); });
    hall(s, 3.4, .5, 1500); hills(s, [[.8, .2, 500]]); high(high(s, 26), 26); for (let i = 0; i < 2000; i++) s[s.length - 1 - i] *= i / 2000; add(a, peak(s), 1, v * (len + .03));
  } return a;
}
/* ---------- brakes and slewing rings: the high ones ---------- */
export function screech(r) {
  const n = 3, len = 4.4, a = buf(n * (len + .03)); for (let v = 0; v < n; v++) { const s = buf(len), base = [610, 880, 440][v]; const o = [1, 1.503, 2.01, 2.76, 4.12].map((k, i) => ({ k, p: r(), g: [1, .55, .5, .3, .16][i] })), rub = high(noise(len, r), 1400);
    each(s, (t, i) => { const u = t / 2.9, e = sm(0, .2, u) * (1 - sm(.62, 1, u)), f = base * (1 + .3 * sin(PI1 * u) + .05 * sin(TAU * 6.1 * t) + .025 * sin(TAU * 31 * t)); let x = 0; for (const q of o) { q.p += f * q.k / RATE; x += sin(TAU * q.p + 1.4 * sin(TAU * q.p * .5)) * q.g; } return tanh(x * (.7 + .5 * sin(TAU * (17 + 9 * u) * t))) * e * .7 + rub[i] * e * .12; }); low(s, 4200); hall(s, 3, .55, 2400); for (let i = 0; i < 2000; i++) s[s.length - 1 - i] *= i / 2000; add(a, peak(s), 1, v * (len + .03)); } return a;
} const PI1 = Math.PI;
/* ---------- something very old stretches: tendons that creak like wet rope, one vertebra after the other giving way, a breath held and let go in a long throat ---------- */
export function stretch(r) {
  const n = 2, len = 8, out = buf(n * (len + .03)); for (let v = 0; v < n; v++) {
    const T = [6.3, 5.6][v], strain = t => sin(Math.PI * cl(t / T)) ** 1.4, env = t => sm(0, 1.1, t) * (1 - sm(T * .8, T + .3, t)), creak = buf(len), throat = buf(len), bones = buf(len), air = low(high(noise(len, r), 180), t => 420 + 900 * strain(t), 2), M = [[128, .9988], [231, .9984], [402, .9978], [688, .9966], [1130, .995], [1790, .992]].map(([f, q], i) => ({ f: f * (.93 + r() * .14), q, a: 0, b: 0, g: 1 / (1 + i * .35) })); let ph = 0, wob = 0;
    each(creak, t => { const s = strain(t); wob += ((r() - .5) * 2.4 - wob) * .0006; ph += (6 + 34 * s) * (1 + .35 * sin(TAU * .7 * t + v) + wob * 6) / RATE; let x = (r() - .5) * .004 * s; if (ph >= 1) { ph = r() * .35; x += (.25 + r()) * env(t); } let o = 0; for (const m of M) { const w = TAU * m.f * (.86 + .4 * s) / RATE, y = x + 2 * m.q * cos(w) * m.a - m.q * m.q * m.b; m.b = m.a; m.a = y; o += y * sin(w) * m.g; } return tanh(o * 1.5); });
    let p = 0; const F = [[250, 260, .994, 1], [610, 480, .992, .6], [1500, 500, .985, .16]].map(a => ({ a, y: 0, z: 0 })); each(throat, t => { const s = strain(t); p += (29 + 21 * s) * (1 + .03 * sin(TAU * 4.3 * t) + .02 * sin(TAU * 11.7 * t)) / RATE; const x = (max(0, sin(TAU * p)) ** 4 - .27) * (1 - .45 * max(0, sin(TAU * p * .5)) ** 2); let o = 0; for (const f of F) { const w = TAU * (f.a[0] + f.a[1] * s) / RATE, q = f.a[2], y = x + 2 * q * cos(w) * f.y - q * q * f.z; f.z = f.y; f.y = y; o += y * sin(w) * f.a[3]; } return o * env(t); });
    for (let q = .7 + r() * .3; q < T - .3;) { const loud = .3 + r() * .7, f = 520 + r() * 900, b = buf(.16); for (const [at, g] of [[0, 1], [.011 + r() * .012, .55]]) add(b, each(buf(.12), t => (r() * 2 - 1) * exp(-t * 900) * .8 + sin(TAU * f * t) * exp(-t * 210) + sin(TAU * f * 2.31 * t) * exp(-t * 330) * .4 + sin(TAU * (88 - 200 * t) * t) * exp(-t * 42) * 1.1), g, at); add(bones, b, loud, q); q += (.13 + .55 * (1 - strain(q))) * (.6 + r() * .9); }
    const s = buf(len); add(s, peak(creak), .55); add(s, peak(throat), .5); add(s, peak(bones), .7); each(air, (t, i, x) => x * (env(t) * .5 + sm(T - .9, T - .2, t) * exp(-max(0, t - T + .2) * 1.7))); add(s, peak(air), .2); high(s, 28); peak(s); hall(s, 3.4, .32, 1900, .05); add(out, peak(ends(s, .02, .8)), 1, v * (len + .03));
  } return out;
}
/* ---------- a weld that does not hold: sizzle and spit ---------- */
export function sparks(r) {
  const n = 3, len = 1.7, a = buf(n * (len + .03)); for (let v = 0; v < n; v++) { const s = buf(len), h = high(noise(len, r), 1800); let k = 0; each(s, (t, i) => { if (r() < .012 * exp(-t * 1.6)) k = .4 + r(); k *= .993; const arc = max(0, sin(TAU * 100 * t)) ** 3 * exp(-t * 3.4) * (t < .9 ? 1 : 0); return h[i] * (k * .8 + arc * .7) + .25 * sin(TAU * 100 * t) * arc; }); hall(s, 1.2, .25, 3000); add(a, peak(s), 1, v * (len + .03)); } return a;
}
/* ---------- its engine: seven seconds that join up. Slow pistons, a gear that whines, everything humming along ---------- */
export function engine(r) {
  const L = 7, a = buf(L), nz = low(noise(L, r), 170, 2), N = a.length, X = 6000; for (let i = 0; i < X; i++) nz[i] = nz[i] * (i / X) + nz[N - X + i] * (1 - i / X) * 0 + nz[i] * (1 - i / X); const w = k => k / L;
  return each(a, (t, i) => { const beat = (t / L * 9) % 1, beat2 = (t / L * 9 + .5) % 1, hit = exp(-beat * 9) * sin(TAU * 34 * beat * .78) + .7 * exp(-beat2 * 11) * sin(TAU * 27 * beat2 * .78), hum = sin(TAU * w(196) * t) + .6 * sin(TAU * w(295) * t + sin(TAU * w(3) * t)) + .35 * sin(TAU * w(588) * t), gear = (.5 + .5 * sin(TAU * w(2) * t)) * (sin(TAU * w(1351) * t + 2 * sin(TAU * w(98) * t)) * .1 + sin(TAU * w(2093) * t) * .04), edge = min(1, i / 1500, (N - i) / 1500); return tanh(hit * 1.5 + hum * .42 + gear + nz[i] * 7 * (.5 + .5 * exp(-beat * 4)) * (.4 + .6 * edge)); });
}
/* ---------- the bomb ---------- */
export function inhale(r) {                                            // the air goes out of the world, and then nothing at all
  const a = buf(1.9), n = noise(1.9, r); let y = 0; each(a, (t, i) => { const u = t / 1.72, e = u < 1 ? pow(u, 3.2) : 0, k = 1 - exp(-TAU * (200 + 5200 * u * u) / RATE); y += k * (n[i] - y); return (y * 1.4 + .7 * sin(TAU * (46 + 60 * u * u) * t) + .16 * sin(TAU * (900 + 2600 * u * u) * t)) * e; }); return a;
}
export function deaf(r) { const a = buf(7); return each(a, t => sm(0, .5, t) * (1 - sm(2.6, 6.8, t)) * (sin(TAU * 5870 * t) + .6 * sin(TAU * 6215 * t) + .25 * sin(TAU * 3110 * t) * (1 + .3 * sin(TAU * 1.3 * t)) + .12 * sin(TAU * 58 * t))); }
export function boom(r) {                                              // first the crack of the front, then the weight, then ten seconds of sky coming down
  const L = 19, a = buf(L), n = noise(L, r), deep = low(n.slice(), 95, 2), mid = low(noise(L, r), t => 180 + 2600 * exp(-t * 2.1), 2), roll = low(noise(L, r), 5, 2); peak(deep); peak(mid); peak(roll); let ph = 0, ph2 = 0;
  each(a, (t, i) => {
    const crack = t < .012 ? 1 - t / .006 : 0, f = 19 + 64 * exp(-t * 3.6); ph += f / RATE; ph2 += (31 + 18 * exp(-t * .8)) / RATE; const body = sin(TAU * ph) * exp(-t * .62) * 1.25 + sin(TAU * ph2 + 1.2 * sin(TAU * ph)) * exp(-t * .34) * .6;
    const wave = .55 + .9 * abs(roll[i]), long = sm(0, .25, t) * exp(-t * .2), second = exp(-((t - 1.55) ** 2) / .05) * .7 + exp(-((t - 3.3) ** 2) / .22) * .5 + exp(-((t - 5.7) ** 2) / .5) * .32;
    return tanh((crack * 1.6 + body + mid[i] * (exp(-t * 1.5) * 1.5 + second * .7) + deep[i] * wave * (long * 2.1 + second)) * 1.55);
  }); hall(a, 7, .42, 620, .06); return each(high(a, 17), (t, i, x) => x * (1 - sm(14.5, L, t)));
}
export function dustwall(r) { const L = 8, a = noise(L, r), g = low(noise(L, r), 2.2, 2), h = high(noise(L, r), 2200); peak(g); low(a, t => 130 + 900 * sm(.2, 2.6, t) * (1 - .6 * sm(3, 8, t)), 2); peak(a); return each(a, (t, i, x) => (x * (1 + .8 * g[i]) + h[i] * .05 * sm(1.4, 2.6, t)) * sm(0, 2.3, t) * (1 - sm(4, 8, t))); }
/* ---------- the well ---------- */
export function well(r) {                                              // eight seconds that join up: air over a very deep hole, and something humming the road's own note at the bottom
  const L = 8, a = buf(L), n = low(noise(L, r), 330, 2), w = f => Math.round(f * L) / L, X = 16000; peak(n); for (let i = 0; i < X; i++) { const k = i / X; n[i] = n[i] * k + n[a.length - X + i] * (1 - k); } for (let i = 0; i < X; i++) n[a.length - X + i] *= 1;
  return each(a, (t, i) => n[i] * (.35 + .2 * sin(TAU * w(.25) * t)) + .3 * sin(TAU * w(41.25) * t) + .2 * sin(TAU * w(61.9) * t + .8 * sin(TAU * w(.375) * t)) + .1 * sin(TAU * w(82.9) * t) * (.5 + .5 * sin(TAU * w(.5) * t)) + .035 * sin(TAU * w(247.5) * t) * (.5 + .5 * sin(TAU * w(.125) * t)));
}
export function birth(r) {                                             // a chord that only ever climbs, a heart that finds its feet, then the first breath
  const L = 6.2, a = buf(L), v = [55, 82.5, 110, 165, 220, 330, 440, 660, 880].map((f, i) => ({ f, p: r(), i })), n = noise(L, r); let y = 0;
  each(a, (t, i) => { const up = pow(2, t / 5.2), e = sm(0, 3.6, t) * (1 - sm(4.35, 4.6, t)); let x = 0; for (const o of v) { o.p += o.f * up * (1 + .004 * sin(TAU * (.3 + o.i * .11) * t)) / RATE; x += sin(TAU * o.p) * exp(-((o.i - 1.5 - t * .9) ** 2) / 7) * .3; } let h = 0; for (const [b, d] of [[.4, 0], [1.3, 0], [2.1, 0], [2.8, 0], [3.4, 0], [3.9, 0]]) for (const s of [0, .17]) { const u = t - b - s; if (u > 0 && u < .3) h += sin(TAU * (62 - 60 * u) * u) * exp(-u * 17) * (s ? .7 : 1); } const u = t - 4.55, br = u > 0 ? sm(0, .5, u) * (1 - sm(.55, .8, u)) + .45 * sm(.95, 1.15, u) * (1 - sm(1.2, 1.6, u)) : 0; const k = 1 - exp(-TAU * (900 + 1700 * cl(u * 1.7)) / RATE); y += k * (n[i] - y); return tanh(x * e * 1.2 + h * 1.1 + y * br * 1.1); }); return hall(a, 2.6, .3, 3600);
}
/* ---------- in a worker of its own (build.mjs packs this file a second time as text), so that nobody's picture stops while nineteen seconds of thunder are worked out ---------- */
export const RAW = { horn, wrench, settle, stretch, groan, screech, sparks, engine, inhale, deaf, boom, dustwall, well, birth };
export const dice = seed => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
if (typeof WorkerGlobalScope !== 'undefined' && typeof document === 'undefined') self.onmessage = e => { const a = RAW[e.data.k](dice(e.data.seed), e.data.x); self.postMessage({ id: e.data.id, a }, [a.buffer]); };
