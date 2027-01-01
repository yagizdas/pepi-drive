// What you have been through is seen on your own arms: a crash, a fall or a fist leaves a bruise, the dead leave the marks of their teeth, fire and steam a red patch. They go as your health comes back, and with all of it back there is nothing left.
// Only on your own screen. Nothing is sent or saved: whoever comes back to a trip hurt gets bruises for what is missing. Drawn in art/ownlimbs.js (MARKS).
import { G, system, on } from '../core.js';
import { clamp, damp, smooth } from '../lib.js';
import { MARKS, sleeved } from '../art/ownlimbs.js';

const NONE = new Set(['hunger', 'thirst', 'food', 'drink', 'parcel', 'yank']), HOT = new Set(['fire', 'steam', 'zap']), BRUISE = 0, BITE = 1, BURN = 2, N = MARKS.at.length;
// where one sees them, which is mostly the side of the thumb (1.57 round the arm), at the wheel the back too: [hand, 1 right -1 left, towards the thumb, round the arm, along it: the fingers are towards +, the elbow towards -]
// The first four are flat enough for a bite, the others only take what has no shape
const ARM = [[1, 0, 1.75, -.165], [-1, 0, 0, .002], [-1, 0, 1.0, -.15], [1, 0, 2.2, -.235], [1, 0, 1.57, .032], [-1, 0, 1.57, .028], [1, 0, .5, -.010], [-1, 0, 1.7, -.205]];
const HAND = [[1, .002, 0, .014], [-1, -.002, 0, .012], [-1, .004, 0, -.024], [1, -.004, 0, -.024], [1, 0, 1.57, .032], [-1, 0, 1.57, .028], [1, 0, 1.45, -.045], [-1, 0, 1.4, -.045]];
let list = [], was = null, why = '', whyT = -9, small = 0, clock = 0;
const total = () => list.reduce((n, m) => n + m.n, 0);
function mark(kind, n) {
  for (let parts = kind === BITE ? 1 : n > 45 ? 3 : n > 22 ? 2 : 1, i = 0; i < parts; i++) { const q = n / parts; const free = [...(kind === BITE ? [0, 1, 2, 3] : [4, 5, 6, 7, 1, 2, 3, 0])].filter(a => !list.some(m => m.at === a)); if (free.length) { list.push({ kind, n: q, at: free[0], turn: Math.random() * 6.28, seen: 0 }); continue; }
    const m = list.filter(m => m.kind === kind).sort((a, b) => a.n - b.n)[0] || list.sort((a, b) => a.n - b.n)[0]; m.n += q; }      // no room left: the faintest one gets worse
}
on('hurt', (p, n, w) => { if (p === G.me) { why = w; whyT = clock; } });
G.bruises = { get list() { return list; }, mark };
system({ name: 'bruises', order: 60.7, frame(dt) {
  const p = G.me; if (!p) return; clock += dt; const hp = p.hp, lost = was === null ? 0 : was - hp; if (was === null && hp < 88) mark(BRUISE, 100 - hp); was = hp;
  if (lost > 0) { const known = clock - whyT < .5; if (!(known && NONE.has(why))) { small += lost; if (small >= 3.5) { if (known && why === 'mob') { mark(BITE, small * .65); mark(BRUISE, small * .35); } else mark(known && HOT.has(why) ? BURN : BRUISE, small); small = 0; } } }
  const gone = 100 - hp, all = total(); if (all > gone + .01) { const k = gone / all; for (const m of list) m.n *= k; }
  const own = sleeved(G.who) ? HAND : ARM; list = list.filter(m => m.n > .25 || m.seen > .01);
  for (let i = 0; i < N; i++) { const m = list[i], a = MARKS.at[i], b = MARKS.how[i]; if (!m) { b.y = 0; continue; } const [side, x, round, z] = own[m.at], r = (m.kind === BITE ? .0165 + clamp(m.n / 40) * .006 : .012 + clamp(m.n / 45) * .020) * (own === HAND ? .85 : 1); m.seen = damp(m.seen, smooth(.2, 7, m.n), 2.2, dt); a.set(x * side, round * side, z, r); b.set(m.kind, m.seen, m.turn, side); }
} });
