// How things break: what is made of wood, card and stone. What the fields mean: index.js
import { cells } from '../cut.js';
const P = (x, y, z, ...at) => { const l = Math.hypot(x, y, z); x /= l; y /= l; z /= l; return [x, y, z, x * (at[0] || 0) + y * (at[1] || 0) + z * (at[2] || 0)]; }, back = p => p.map(v => -v);       // a plane that looks along x, y, z and goes through a point; the same from the other side
const into = (S, pts) => cells(pts.map(p => [p[0] * S.x, p[1] * S.y, p[2] * S.z]), [S.x, S.y, S.z]);       // one piece round each point, in parts of the size
const spokes = (y, z, ...w) => w.map((a, i) => { const b = w[(i + 1) % w.length]; return [P(0, -Math.sin(b), Math.cos(b), 0, y, z), P(0, Math.sin(a), -Math.cos(a), 0, y, z)]; });      // slices of a disc that faces x, between these angles (from y to z), from a middle that is not quite the middle
const near = (p, m) => p * p < m * m;
const NONE = P(0, 1, 0, 0, 9);      // for `snap`: no second half, only the planes behind it

export default {
  // torn card: every wall goes with a strip of the next one still folded to it, the lid in two along its tape
  cardbox: { cuts: S => into(S, [[-.5, .04, -.16], [.13, -.06, -.5], [.5, .05, .17], [-.15, -.03, .5], [-.2, .52, .04], [.25, .5, -.06], [.04, -.52, .05]]), thick: .005, inner: true, core: (p, d) => ['paper', d ? '#a67c4b' : '#cfa871'] },
  // what is nailed together stays together: both long walls and the lid on their battens, two boards on each handle. The rest are single boards
  crate: { region: (p, kid) => kid ? 1 : p.y < -.235 ? 0 : Math.abs(p.z) > .2 ? p.z > 0 ? 2 : 3 : (p.x > 0 ? 4 : 5) + (p.y < -.1 ? 2 : 0) },
  // across, to a long point; the other end is split along the grain
  plank: { cuts: (S, r) => { const at = [.02 + .18 * r(), 0, r() < .5 ? -.03 : .034], k = Math.sign(at[2]), a = P(.034, .012, -.05 * k, ...at), b = P(.05, -.014, .035 * k, ...at), c = P(.1 * (r() - .5), 0, -k, ...at); return [[a, b], [back(a), back(c)], [back(b), c]]; }, full: true, rough: .009, grain: .05, core: ['woodx', '#d2ab72'] },
  mop: { cuts: (S, r) => { const a = P(.9, .22, .2 * (r() - .5), 0, .02 + .14 * r(), 0); return [[a], [back(a)]]; }, full: true, rough: .002, grain: .012, core: ['woody', '#dcb985'] },
  // the four sides of the frame come apart at the corners, the canvas is torn out of them
  painting: { cuts: (S, r) => { const X = .1445, Y = .1085, c = [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([x, y]) => P(x, -y, 0, x * X, y * Y, 0)), a = P(.5, 1, .2, .02 * r(), .03 * (r() - .5), 0), R = P(1, 0, 0, X), L = P(-1, 0, 0, -X), T = P(0, 1, 0, 0, Y), B = P(0, -1, 0, 0, -Y); return [[R, L, T, B, a], [R, L, T, B, back(a)], [back(T), c[0], c[3]], [back(B), c[1], c[2]], [back(R), back(c[0]), back(c[1])], [back(L), back(c[2]), back(c[3])]]; }, full: true, rough: .002, grain: .018, core: p => near(p[0], .145) && near(p[1], .109) ? ['cloth', '#d9ccae'] : [Math.abs(p[0]) > .146 ? 'woody' : 'woodx', '#bf935c'] },
  // along the rays, like firewood
  logslice: { cuts: (S, r) => { const o = r() * 6; return spokes(.03, -.02, o, o + 1.35, o + 2.9, o + 4.5); }, full: true, rough: .006, grain: .08, core: p => Math.hypot(p[1], p[2]) > .272 ? ['woodx', '#4b382a'] : ['woodx', '#cc9c62'] },
  // along the glue between its boards. The iron cross stays on the middle one
  tabletop: { cuts: (S, r) => { const t = P(.1, 1, .04 * (r() - .5), 0, .236), b = P(.1, -1, .04 * (r() - .5), 0, -.238), e = P(.15, .3 * (r() - .5), 1, 0, 0, .255); return [[t, b, e], [t, b, back(e)], [back(t)], [back(b)]]; }, full: true, rough: .01, grain: .11, core: p => p[0] < -.0145 ? ['metal', '#5a5b5d'] : ['woodz', '#8c6242'] },
  // three slices, each with its dart still in it, and a bit of the rim
  dartdisc: { cuts: (S, r) => { const s = spokes(0, 0, .3 + .2 * r(), 2.1 + .2 * r(), 4.4 + .2 * r()), c = P(0, -.9, .5, 0, -.15, .08); return [s[0], [...s[1], c], [...s[1], back(c)], s[2]]; }, full: true, rough: .005, grain: .07, core: ['husk', '#b2925c'] },
  // the neck off, the belly split along the grain. Varnish outside, maple inside
  skittle: { cuts: (S, r) => { const n = P(.5 * (r() - .5), 1, .6, 0, .045 + .02 * r(), 0), b = P(1, .12, .5 * (r() - .5), .004, 0, 0); return [[n], [back(n), b], [back(n), back(b)]].map(l => l.map(back)); }, full: true, rough: .003, grain: .016, core: (p, d) => d < .0015 ? ['china', '#efe8d8'] : ['woody', '#dcb57c'] },
  // hoops off, the shell in two, one head torn
  bassdrum: { region: (p, kid, b) => { const s = Math.abs(p.x) > .12, head = Math.abs(p.x) > .1525 && b.max.y - b.min.y > .3; return !s ? 0 : p.x > 0 ? head ? 3 : 1 : 2; }, snap: { 0: [P(0, 1, .41, 0, .05, 0)], 3: [P(0, .5, 1, 0, .02, .04)] }, thick: .006, inner: true, core: p => Math.abs(p[0]) > .145 ? ['paper', '#d8ccb0'] : ['woodx', '#c79d68'] },
  // both wheels come off the drum and part between their boards; the cable stays on
  cablereel: { region: p => Math.abs(p.x) < .1 ? 0 : p.x > 0 ? 1 : 2, snap: { 0: [NONE, P(1, 0, 0, .122), P(-1, 0, 0, -.122)], 1: [P(.1, 1, 0, .137, .062, 0)], 2: [P(.1, -1, 0, -.137, -.066, 0)] }, full: true, rough: .004, grain: .11, core: p => near(p[0], .1235) ? ['woodx', '#80593a'] : ['woodz', '#9a6b3e'] },
  // a dried gourd: two shells and the stick
  maraca: { region: p => p.y > .03 ? 1 : 0, snap: { 1: [P(1, .45, .3, .006, .075, 0)] }, thick: .003, inner: true, core: ['husk', '#cda56c'] },
  brick: { cuts: (S, r) => { const at = [-.02 + .02 * r(), 0, .02 * (r() - .5)], a = P(1, .25, .5, ...at), b = P(1, -.15, -.4, ...at), c = P(-.5, .2, 1, ...at); return [[a, b], [back(a), back(c)], [back(b), c]]; }, full: true, rough: .009, grain: .018, core: p => ['stone', Math.sin(p[0] * 310 + p[1] * 170) * Math.sin(p[2] * 290 - p[1] * 120) > .55 ? '#a2563f' : '#c76b50'] },
  // the ball is a shell of card, the stand stays whole
  globe: { loose: [''], cuts: (S, r) => { const c = [-.01, .019, 0], e = P(.25, 1, .3 * (r() - .5), c[0], c[1] - .02, 0), u = P(1, .1, .8, ...c), d = P(-.5, .2, 1, c[0] + .03, c[1], c[2]); return [[e, d], [e, back(d)], [back(e), u], [back(e), back(u)]].map(l => l.map(back)); }, thick: .004, inner: true, core: (p, d) => ['paper', d ? '#b9a27c' : '#d8c8a4'] },
  // 0 the bottom, 1 the lid that cracks in two (each on its hinge), 2 the handle
  suitcase: { region: (p, kid) => kid ? 1 : p.z > .19 && near(p.x, .12) ? 2 : 0, snap: { 1: [P(1, 0, .35, .03, 0, 0)] }, full: true, rough: .002, grain: .03, core: ['paper', '#a58356'] },
  // 0 the seat, 1 to 4 the legs torn out of it, 5 the ring of the iron one
  stool: { region: (p, kid, b) => p.y > .165 ? 0 : b.max.x - b.min.x > .28 && b.max.z - b.min.z > .28 ? 5 : 1 + (p.x > 0 ? 1 : 0) + (p.z > 0 ? 2 : 0), snap: Object.fromEntries([1, 2, 3, 4].map(k => [k, [NONE, P(k % 2 ? .5 : -.5, 1, .3, k % 2 ? -.13 : .13, .19, k < 3 ? -.13 : .13)]])), full: true, rough: .003, grain: .02, core: ['woody', '#c79a63'] },
  // off its foot, and a flap torn out of its side
  roadcone: { region: p => p.y < -.2 ? 0 : 1, snap: { 1: [P(-1, .5, .25, .03, -.02, 0)] }, thick: .005, inner: true, core: (p, d) => ['rubber', d ? '#8a3a1e' : '#d8602c'] },
};
