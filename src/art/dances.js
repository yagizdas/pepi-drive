// The dances, all of our own making: folk steps and club steps everybody knows, nobody's choreography. A dance says where hips, trunk, head, hands and feet are at a beat; people.js bends the limbs to it.
//   DANCES[i] = { id, name, bpm, go(b) }   b: beats since the world began (G.time), so whoever dances the same is in step without a word between the computers. It must close: go(b) = go(b + len)
//   go gives, and may leave out what stays at rest:
//   hip [x, y, z]   body [forward, turn, tilt]   head [nod, turn, tilt]   pel [tilt, turn] the hips against the trunk   jump   spin: the whole figure, turns
//   l, r [out, up, forward]: each hand from its own shoulder, in lengths of the arm, in the frame of the trunk   el, er: 0 elbows hang, 1 elbows up
//   fl, fr [x, up, forward, toe]: each foot from where it stands at rest, in lengths of the leg. fy [l, r]: feet turned out
// +x is the dancer's left. Lengths are of arm and leg, so short Pepis and long people dance the same.
import { clamp, lerp, PI, TAU } from '../lib.js';

const { sin, cos, abs, floor, max } = Math, mod = (a, n) => ((a % n) + n) % n, S = (x, a = 0) => sin((x + a) * TAU), ease = t => { t = clamp(t); return t * t * (3 - 2 * t); }, hop = b => abs(sin(b * PI)), dip = b => 1 - hop(b);
// values that follow one another, one a beat, round and round. hard: how much of the beat the change takes (.2: a robot, 1: a cat)
const K = (b, list, soft = .7) => { const n = list.length, i = floor(mod(b, n)), f = mod(b, n) - i, t = ease((f - (1 - soft)) / soft), p = list[i], q = list[(i + 1) % n]; return Array.isArray(p) ? p.map((v, j) => lerp(v, q[j], t)) : lerp(p, q, t); };
// a foot that goes from place to place: [x, up, forward, toe] at every beat. It lifts off on its way and is down on the beat
const F = (b, list, high = .16) => { const n = list.length, i = floor(mod(b, n)), f = mod(b, n) - i, t = ease((f - .35) / .65), p = list[i], q = list[(i + 1) % n], far = Math.hypot((q[0] || 0) - (p[0] || 0), (q[2] || 0) - (p[2] || 0)), o = [0, 1, 2, 3].map(j => lerp(p[j] || 0, q[j] || 0, t)); o[1] += sin(t * PI) * clamp(far * 3) * high; o[3] += sin(t * PI) * clamp(far * 2) * .35; return o; };
const phase = (b, a, z, n, soft = .5) => { const t = mod(b, n); return ease((t - a) / soft) * (1 - ease((t - z + soft) / soft)); };      // 1 between beats a and z of every n

export const DANCES = [
  { id: 'halay', name: 'Halay', bpm: 118, go(b) {                       // three steps and a kick, to one side and back
    const x = K(b, [0, -.45, -.75, -1, -1, -.8, -.8, -.35, -.05, .2, .2, 0]), sw = S(b / 2), u = hop(b);
    return { hip: [x, -.10 + .07 * u, 0], body: [.04 + .05 * sw, 0, .05 * S(b / 2, .25)], head: [-.05, .22 * S(b / 12), .05 * sw], pel: [.07 * S(b / 2, .25), 0], l: [.72, -.55 + .06 * u, .22 + .34 * sw], r: [.72, -.55 + .06 * u, .22 + .34 * sw],
      fr: F(b, [[0], [-.6], [-.6], [-1.15], [-1.15], [-.95, .34, .62, -.35], [-.8], [-.8], [-.3, 0, .2], [-.3, 0, .2], [.05, .34, .62, -.35], [0]]), fl: F(b, [[0], [0], [-.8, 0, .22], [-.8, 0, .22], [-.95, .34, .62, -.35], [-.75], [-.75], [-.2], [-.2], [.38], [.38], [.1, .34, .62, -.35]]), fy: [.15, .15] }; } },
  { id: 'zeybek', name: 'Zeybek', bpm: 62, go(b) {                      // slow and proud, arms like wings, and down on one knee
    const kn = phase(b, 9, 13.6, 16, 1.3), w = 1 - kn, a = S(b / 4), step = S(b / 4) * w, sn = .05 * max(0, S(b * 2)) * w;
    return { hip: [.16 * step, -.06 - .05 * dip(b / 2) * w - .60 * kn, .04 * kn], body: [-.05 + .16 * kn, .22 * S(b / 8) * w + .25 * kn, .10 * step], head: [-.12 + .25 * kn, .35 * S(b / 8, .1) * w, -.08 * a], l: [.80, .30 + .18 * a * w - .12 * kn + sn, .16], r: [.80, .30 - .18 * a * w + .30 * kn + sn, .16], el: .55, er: .55,
      fl: [0, .58 * max(0, -S(b / 4)) ** 1.5 * w, .46 * max(0, -S(b / 4)) * w + .42 * kn, .25 * max(0, -S(b / 4)) * w], fr: [0, .58 * max(0, S(b / 4)) ** 1.5 * w + .02 * kn, .46 * max(0, S(b / 4)) * w - .62 * kn, .25 * max(0, S(b / 4)) * w + 1.1 * kn], fy: [.3, .3], spin: ease(mod(b, 16) / 9) }; } },
  { id: 'horon', name: 'Horon', bpm: 152, go(b) {                       // the Black Sea: everything shakes, arms up, then low over the knees
    const low = phase(b, 16, 24, 32, 1.5), t = S(b * 2), T = S(b, .1), up = 1 - low;
    return { hip: [.05 * T, -.10 - .22 * low + .06 * abs(t), -.10 * low], body: [.06 + .52 * low + .05 * T, .13 * t, .05 * T], head: [-.10 - .30 * low, .10 * t, .06 * T], pel: [.09 * t, .1 * T], l: [lerp(.42, .36, low), lerp(.74, -.28, low) + .06 * t, lerp(.20, .80, low) + .05 * T], r: [lerp(.42, .36, low), lerp(.74, -.28, low) - .06 * t, lerp(.20, .80, low) + .05 * T], el: .3 * up, er: .3 * up,
      fl: F(b, [[0], [0, .22, .14], [0], [0], [0, .22, .14], [0], [.12, .10, .46, -.2], [0]], .1), fr: F(b, [[0], [0], [0, .22, .14], [0], [0], [0, .22, .14], [0], [0]], .1), fy: [.12, .12] }; } },
  { id: 'belly', name: 'Belly dance', bpm: 98, go(b) {                  // hips write eights, arms are snakes, and a shiver now and then
    const sh = phase(b, 12, 15.6, 16, .4), q = S(b / 2), c = S(b / 2, .25), sn = (o, k) => S(b / 4, o) * k;
    return { hip: [.20 * q, -.12 - .05 * abs(c), .06 * S(b)], body: [-.10 - .06 * c, .16 * S(b * 4) * sh, -.13 * q], head: [-.06, .28 * S(b / 8), .16 * q], pel: [.34 * q + .12 * S(b * 4) * sh, .30 * c], l: [.78 - .12 * abs(sn(0, 1)), .22 + sn(0, .42), .30 + sn(.25, .14)], r: [.78 - .12 * abs(sn(.5, 1)), .22 + sn(.5, .42), .30 + sn(.75, .14)], el: .5 + sn(.9, .4), er: .5 + sn(.4, .4),
      fl: [0, .05 * max(0, -q), .06, .30 * max(0, -q)], fr: [0, .05 * max(0, q), -.06, .30 * max(0, q)], fy: [.25, .25], spin: ease((mod(b, 32) - 20) / 7) }; } },
  { id: 'kicks', name: 'Squat kicks', bpm: 138, go(b) {                 // arms folded, sitting on nothing, legs flying. Then up with a turn
    const up = phase(b, 12, 15.7, 16, .8), d = 1 - up, k = mod(b, 2) < 1 ? 1 : 0, f = sin(mod(b, 1) * PI) ** .8, L = k * f * d, R = (1 - k) * f * d;
    return { hip: [(.06 * k - .03) * d, -.50 * d + .10 * hop(b) * d, -.10 * d], body: [.16 * d - .08 * up, 0, .05 * (k * 2 - 1) * f * d], head: [-.12, 0, .07 * (k * 2 - 1) * f * d], l: [lerp(-.34, .86, up), lerp(-.20, .40, up), lerp(.46, .1, up)], r: [lerp(-.34, .86, up), lerp(-.12, .40, up), lerp(.50, .1, up)], el: .5, er: .5,
      fl: [.08, .06 * L, lerp(-.05, .98, L), -.45 * L + .35 * (1 - L) * d], fr: [-.08, .06 * R, lerp(-.05, .98, R), -.45 * R + .35 * (1 - R) * d], fy: [.35, .35], jump: .55 * up * sin(clamp((mod(b, 16) - 12.9) / 1.9) * PI), spin: ease((mod(b, 16) - 12.9) / 1.9) }; } },
  { id: 'disco', name: 'Disco', bpm: 118, go(b) {                       // point at the sky, point at the floor, and change the arm
    const m = mod(b, 16) < 8 ? 1 : -1, t = K(b, [0, 1], .5), q = S(b / 2, .25), near = [-.50, -.55, .40], far = [.62, .80, .22], on = near.map((v, i) => lerp(v, far[i], t)), off = [.34, -.62, .12], h = ease((mod(b, 8) - 7.4) / .6), a = on.map((v, i) => lerp(v, off[i], h)), z = off.map((v, i) => lerp(v, near[i], h)), u = m * (1 - 2 * h);
    return { hip: [.17 * q, -.10 - .06 * dip(b), 0], body: [0, -.24 * u * (t - .4), -.12 * u * (t - .5)], head: [-.28 * t, .40 * u * (t * 2 - 1), .08 * q], pel: [.24 * q, .1 * q], [m > 0 ? 'l' : 'r']: a, [m > 0 ? 'r' : 'l']: z, [m > 0 ? 'er' : 'el']: .55 * (1 - h), [m > 0 ? 'el' : 'er']: .55 * h,
      fl: F(b, [[0], [.30, 0, .06], [0], [0]], .14), fr: F(b, [[0], [0], [0], [-.30, 0, .06]], .14), fy: [.25, .25] }; } },
  { id: 'twist', name: 'Twist', bpm: 132, go(b) {                       // put it out with both toes, down to the floor and up again
    const q = S(b / 2), dn = (1 - cos(mod(b, 16) / 16 * TAU)) / 2, lift = phase(b, 13, 15.6, 16, .5);
    return { hip: [.06 * q, -.10 - .36 * dn, -.08 * dn], body: [.10 + .16 * dn, -.34 * q, .06 * q], head: [-.14 - .1 * dn, .10 * q, 0], pel: [.05 * q, .62 * q], l: [.30 + .16 * q, -.28 + .05 * hop(b), .46 - .30 * q], r: [.30 - .16 * q, -.28 + .05 * hop(b), .46 + .30 * q], el: .25, er: .25,
      fl: [.10, .30 * lift, .26 * lift, .30], fr: [-.10, 0, 0, .30], fy: [.55 * q, -.55 * q] }; } },
  { id: 'robot', name: 'Robot', bpm: 104, go(b) {                       // one joint at a time, and every one of them stops dead
    const k = (...l) => K(b, l, .2), jolt = .02 * S(b * 6) * Math.exp(-mod(b, 1) * 7), A = [[.10, -.42, .55], [.10, .42, .55], [.72, -.05, .10], [.72, .55, .10]], a = i => K(b, [0, 1, 2, 2, 3, 2, 0, 0].map(j => A[(j + i) % 4]), .2);
    return { hip: [k(0, 0, .10, .10, 0, 0, -.10, -.10), -.06 + jolt, 0], body: [k(0, .22, 0, 0, 0, .22, 0, 0) + jolt, k(0, 0, .5, .5, 0, 0, -.5, -.5), k(0, 0, 0, .14, 0, 0, 0, -.14)], head: [k(0, 0, 0, .2, 0, -.2, 0, 0), k(.5, 0, 0, .9, -.5, 0, 0, -.9), k(0, .2, 0, 0, 0, -.2, 0, 0)], l: a(0), r: a(1), el: .8, er: .8,
      fl: F(b, [[0], [0], [0, .16, .1], [0], [0], [0], [0], [0]], .05), fr: F(b, [[0], [0], [0], [0], [0], [0], [0, .16, .1], [0]], .05), fy: [.05, .05] }; } },
  { id: 'shuffle', name: 'Shuffle', bpm: 130, go(b) {                   // running on the spot, and nobody knows how
    const leg = o => { const t = mod(b / 2 + o, 1); if (t < .5) return [0, 0, lerp(.46, -.46, ease(t * 2)), 0]; const u = (t - .5) * 2; return [0, .60 * sin(u * PI) ** .9, lerp(-.46, .46, ease(u)), .5 * sin(u * PI)]; }, q = S(b / 2, .25), u = hop(b);
    return { hip: [.05 * q, -.14 + .13 * u, 0], body: [.16 + .05 * u, .16 * q, .04 * q], head: [-.08 + .10 * dip(b), 0, .04 * q], pel: [.06 * q, -.14 * q], l: [.24, -.34 + .14 * q, .40 + .40 * q], r: [.24, -.34 - .14 * q, .40 - .40 * q], el: .1, er: .1, fl: leg(0), fr: leg(.5), fy: [.06, .06], spin: ease((mod(b, 32) - 14) / 2) * .5 + ease((mod(b, 32) - 30) / 2) * .5 }; } },
  { id: 'metal', name: 'Headbang', bpm: 146, go(b) {                    // a guitar nobody else sees
    const wild = phase(b, 24, 31.5, 32, 1), n = cos(b * TAU), c = S(b / 2), s = S(b / 2, .25), g = 1 - wild;
    return { hip: [.05 * c, -.20 - .05 * n, -.08], body: [lerp(.22 + .20 * n, .34 + .16 * s, wild), .14, lerp(0, .20 * c, wild)], head: [lerp(.16 + .46 * n, .25 + .40 * s, wild), 0, lerp(0, .62 * c, wild)], l: [.60, lerp(-.06, .78, wild), lerp(.52, .25, wild)], r: [lerp(-.05, .20, wild), lerp(-.60 + .16 * S(b * 2) * g, -.50, wild), .42], el: .2 * g, er: .35,
      fl: [.34, 0, .30, .05 * (1 + n)], fr: [-.34, .05 * (1 + n), -.24, .25], fy: [.35, .45] }; } },
  { id: 'ballet', name: 'Pirouette', bpm: 92, go(b) {                   // three turns on one toe, and a bow
    const t = mod(b, 12), sp = ease((t - 2) / 5), on = ease((t - 1.6) / .8) * (1 - ease((t - 7) / .8)), pre = phase(b, .6, 2.2, 12, .8), bow = phase(b, 8, 11.4, 12, 1), rest = 1 - on;
    return { hip: [-.10 * on, .10 * on - .22 * pre - .30 * bow, -.16 * bow], body: [.50 * bow - .04 * on, 0, .03 * on], head: [.25 * bow - .10 * on, 0, 0], l: [lerp(lerp(.80, .18, on), .86, bow), lerp(-.10, .84, on) - .05 * bow, lerp(.35, .22, on) - .2 * bow], r: [lerp(lerp(.80, .18, on), .30, bow), lerp(-.10, .84, on) - .30 * bow, lerp(.35, .22, on) + .2 * bow], el: .8, er: .8,
      fl: [-.24 * on, .50 * on, .12 * on - .40 * bow, .9 * on + .6 * bow], fr: [-.02, .11 * on, .10 * bow, .80 * on], fy: [.55 + .5 * on, .55 * rest + .2], spin: 3 * sp }; } },
  { id: 'wave', name: 'Wave', bpm: 100, go(b) {                         // it goes in at one hand and comes out at the other
    const w = (o, k = 1) => k * S(b / 4, -o), u = S(b / 4, -.30);
    return { hip: [.10 * w(.32), -.12 - .06 * hop(b / 2), .05 * w(.5)], body: [.10 * w(.6), .10 * w(.3), .14 * w(.32)], head: [.10 * w(.5), .25 * w(.1), -.16 * u], pel: [-.14 * w(.4), 0], l: [.90 - .10 * abs(w(.06)), .10 + w(0, .38), .12 + .06 * w(.2)], r: [.90 - .10 * abs(w(.56)), .10 + w(.62, .38), .12 + .06 * w(.8)], el: .5 - w(.12, .9), er: .5 - w(.50, .9), fl: F(b / 2, [[0], [.14], [0], [0]], .08), fr: F(b / 2, [[0], [0], [0], [-.14]], .08), fy: [.2, .2] }; } },
];

// one list of numbers, so that one dance can run into the next: where what lies is known to people.js alone (apply)
const NONE = [0, 0, 0, 0]; export const SIZE = 33, COUNT = DANCES.length;
export function fill(out, n, time) {
  const D = DANCES[n - 1]; if (!D) return false; const d = D.go(time * D.bpm / 60), put = (i, a, k) => { for (let j = 0; j < k; j++) out[i + j] = a?.[j] || 0; };
  put(0, d.hip || NONE, 3); put(3, d.body || NONE, 3); put(6, d.head || NONE, 3); put(9, d.l, 3); put(12, d.r, 3); out[15] = d.el || 0; out[16] = d.er || 0; put(17, d.fl || NONE, 4); put(21, d.fr || NONE, 4); put(25, d.fy || NONE, 2); const s = (d.spin || 0) % 1; out[27] = (s > .5 ? s - 1 : s) * TAU; out[28] = d.jump || 0; put(29, d.pel || NONE, 2); return true;
}
