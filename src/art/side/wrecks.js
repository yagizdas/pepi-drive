// Small places beside the road, modelled anew: cars and trolleys that were left. They take the place of the plain ones in buildings.js; how often they come and how much room they need is written there.
// The old one still says where everything stands and throws its dice (saved trips count on that): old() runs it without its looks. What is seen is drawn here, out of moulds/sidewrecks.json.
import * as T from 'three';
import { C, EVENTS, PROP } from '../buildings.js';
import { again } from '../roadside.js'; import { bones } from '../bones.js'; import { model } from '../moulds.js'; import { hash, lerp, PI } from '../../lib.js';

const H2 = PI / 2, WEAR = { steel: .5, sheet: .45, bare: .35, wood: .5, concrete: .6, plastic: .4, plain: .4, tile: .3 };
const WAS = Object.fromEntries(['pileup', 'vans', 'trolleys', 'mailbox', 'flash', 'billboard', 'signs', 'fork', 'nothing', 'ended'].map(k => [k, EVENTS[k].build]));
// all: its solids, in their order; got: what it picked
export const old = (b, k) => { const pick = b.pick, got = []; b.pick = l => { const v = pick(l); got.push(v); return v; }; const all = bones(b).quiet(() => WAS[k](b)); b.pick = pick; return { all, got }; };
export const put = (b, name, x, y, z, fr, o = {}) => b.mould('sidewrecks/' + name, x, y, z, { ...o, wear: typeof o.wear === 'number' ? o.wear : { ...WEAR, ...o.wear }, fr });
// d metres from the middle of the road, turned along it
export const follow = (b, x, d, f, o) => { const z = b.ctx.road(x) - d, z2 = b.ctx.road(x + 1) - d; return b.group(x, b.ctx.ground(x, z), z, -Math.atan2(z2 - z, 1), f, o); };
// a part that is one metre high, stretched from a to c
export const along = (b, name, a, c, fr, o = {}) => { const d = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], L = Math.hypot(...d); put(b, name, ...a, fr, { rx: Math.acos(d[1] / L), ry: Math.atan2(d[0], d[2]), s: [1, L, 1], ...o }); };
// something painted or spilt on the ground: rows of points across a way, at(i, j) -> [x, z, how much of it there is]
export const spread = (b, n, m, at, c, h = .035) => {
  const P = [], K = [], I = [], q = new T.Color(c); for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const [x, z, a] = at(i, j); P.push(x, Math.max(-.6, b.ctx.ground(x, z)) + h, z); K.push(q.r, q.g, q.b, a); }
  const k = (p, o) => (P[p * 3 + 2] - P[o * 3 + 2]) * (P[(p + 1) * 3] - P[p * 3]) - (P[p * 3] - P[o * 3]) * (P[(p + 1) * 3 + 2] - P[p * 3 + 2]) < 0; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const p = i * (m + 1) + j, o = p + m + 1; I.push(...(k(p, o) ? [p, o, p + 1, p + 1, o, o + 1] : [p, p + 1, o, o, p + 1, o + 1])); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(K, 4)); g.setIndex(I); g.computeVertexNormals(); return b.raw(g.toNonIndexed(), 0, 0, 0, { m: 'pave', fr: -1 });
};

PROP.trolley.model = () => model('sidewrecks/trolley_near', { wear: .25, tint: { grip: C.red } });

/* ---------- three or four that met. Each ran into the one before it; the first had run into the pole ---------- */
// where they stand: [x, z, heading, whose, dents as in carwreck.js: x, y, z cm, direction * 100, depth mm, reach cm, width cm]
const MET = [
  [-3.43, .70, 1.68, 'muckle', [[-35, 80, 241, 12, -5, -99, 330, 110, 70], [0, 116, 190, 0, -70, -70, 120, 80, 70], [-93, 72, -120, 100, 0, 0, 190, 60, 62]]],
  [0, 0, .25, 'mallow', [[-92, 64, 20, 100, 0, 0, 230, 75, 70], [-60, 138, 10, 50, -85, 0, 90, 60, 70], [92, 62, 165, -98, 0, -20, 240, 70, 75], [45, 76, 251, -20, -10, -97, 170, 80, 60]]],
  [3.19, .585, -1.2, 'wattle', [[32, 64, 186, -14, 0, -99, 320, 95, 70], [10, 96, 130, 0, -75, -66, 130, 70, 70]]],
  [-4.66, 3.18, PI - .1, 'pip', [[0, 52, 121, 4, -6, -100, 230, 85, 80], [0, 78, 80, 0, -80, -60, 80, 60, 60]]],
];
again('pileup', b => {
  const { all: [post] } = old(b, 'pileup'), g = (x, z) => b.ctx.ground(x, z), edge = x => b.ctx.road(x) - 3.95;
  b.cars.forEach((c, i) => { const [x, z, ry, body, dents] = MET[i]; Object.assign(c, b.spot(x, 0, z, { ry }), { body, dents }); });
  [[-8.3, 6.2], [-7.6, 4.7], [-7.1, 3.2]].forEach(([x, z], i) => { b.props[i].p = [x, g(x, z) + .01, z]; });
  // the tracks of their wheels from the road to where they stand. from: where they left it, k: how far they came straight on
  const track = (i, from, k, w) => { const [x, z, ry] = MET[i], f = [Math.sin(ry), Math.cos(ry)], A = [from[0], edge(from[0]) - .1], D = [x + f[0] * 1.5, z + f[1] * 1.5], B = [A[0] + from[1] * k, A[1] + from[2] * k], E = [D[0] - f[0] * k, D[1] - f[1] * k], p = (t, c) => (1 - t) ** 3 * A[c] + 3 * (1 - t) ** 2 * t * B[c] + 3 * (1 - t) * t * t * E[c] + t ** 3 * D[c];
    for (const s of [-1, 1]) spread(b, 16, 3, (n, j) => { const t = n / 16, dx = p(t + .01, 0) - p(t - .01, 0), dz = p(t + .01, 1) - p(t - .01, 1), L = Math.hypot(dx, dz), o = s * w + (j / 3 - .5) * .30, X = p(t, 0) + dz / L * o, Z = p(t, 1) - dx / L * o; return [X, Math.min(Z, edge(X)), (j % 3 ? 1 : .25) * (.5 + .5 * t)]; }, '#241f1b'); };
  track(0, [-13, .97, -.25], 4, .70); track(1, [-4.2, .5, -.5], 3.4, .68); track(2, [9.5, -.9, -.44], 3.6, .68); if (b.cars[3]) track(3, [-5.4, .1, -1], 1.6, .5);
  // what ran out of them
  for (const [x, z, r] of [[-1.5, 1.5, .8], [1.8, 1.9, .55]]) spread(b, 10, 3, (i, j) => { const a = i / 10 * 2 * PI, q = r * j / 3 * (.75 + .4 * hash(i % 10, 3, 7)); return [x + Math.cos(a) * q, z + Math.sin(a) * q * .8, [1, .9, .6, 0][j]]; }, '#1d1713', .04);
  const lie = (n, x, z, ry) => put(b, n, x, g(x, z), z, -1, { ry, wear: 0 }); lie('shards_a', -1.25, 1.75, .3); lie('shards_b', -1.55, -.75, 1.4); lie('shards_a', 1.75, 2.35, 2.1); lie('shards_b', 2.1, -.65, .4); lie('strip', -1.9, 2.2, .7); lie('strip', .9, 3.3, 2.4); if (b.cars[3]) { lie('shards_b', -3.55, 2.35, 2.6); lie('shards_b', -6.05, 2.2, .8); }
  Object.assign(b.solids[post.fr], { w: .26, d: .26, h: 1.75, p: [post.x, g(post.x, post.z) + .55, post.z], k: 'post', c: '#77634c' }); put(b, 'stump', post.x, g(post.x, post.z), post.z, post.fr, { ry: .6 });
  const a = [-7.1, -2.15], ry = .62, e = [a[0] + Math.cos(ry) * 5.2, a[1] - Math.sin(ry) * 5.2], y0 = g(...a), rz = Math.atan2(g(...e) - y0, 5.2), fr = b.solids.length, v = new T.Vector3(2.6, .03, 0).applyEuler(new T.Euler(0, ry, rz, 'YXZ')); b.solid(5.2, .25, .25, a[0] + v.x, y0 + v.y, a[1] + v.z, { ry, rz, k: 'post', c: '#77634c' }); put(b, 'pole', a[0], y0, a[1], fr, { ry, rz });
  b.prop('hubcap', 2.5, g(2.5, 3.1) + .03, 3.1, { rx: -H2 });
});

/* ---------- a queue at a light that no longer changes: they all look at it ---------- */
const PAINT = [['#d6ccb4', '#7f9aa0'], [C.sky, C.sky], ['#cfc4aa', '#cfc4aa'], [C.mustard, '#d6ccb4'], [C.mint, C.mint], ['#cdbfa2', '#a5573c']], KINDS = ['a', 'b', 'c', 'a', 'c', 'b'];
again('vans', b => {
  const { all } = old(b, 'vans'), d = 6.5; for (let i = 0; i < 6; i++) { const x = 9 - i * 5.6, z = q => b.ctx.road(q) - d, rx = -Math.atan2(b.ctx.ground(x + 1.45, z(x + 1.45)) - b.ctx.ground(x - 1.45, z(x - 1.45)), 2.9), [paint, low] = PAINT[i], lean = KINDS[i] === 'c' ? -.02 : 0;
    follow(b, x, d, () => b.group(0, 0, 0, H2 + (hash(i, 2, 5) - .5) * .05, () => { const s = b.solids[all[i].fr]; Object.assign(s, { w: 1.8, h: 1.9, d: 4.6, ...b.spot(0, 1.35, 0) }); put(b, 'van_' + KINDS[i], 0, 0, 0, all[i].fr, { tint: { paint, low, rim: i % 2 ? '#d9d2bf' : '#b7a98a' }, wear: { sheet: .36 + .14 * hash(i, 4, 9), plain: 0 } }); }, { rx, rz: lean }));
    follow(b, x, d, () => b.far(4.5, 1.8, 1.7, paint, 0, .45, 0)); }
  const s = all[6]; put(b, 'marker', s.x, b.ctx.ground(s.x, s.z), s.z, s.fr, { ry: s.ry });
  // what fell out lies behind the last one
  [[-22.4, 6.9], [-22.9, 5.9]].forEach(([x, D], i) => { const q = b.zones[i]; follow(b, x, D, () => { q.p = b.spot(0, .06, 0).p; }); });
});

/* ---------- fifty-four shopping trolleys: pushed into one another in rows as in front of a shop, a few got away ---------- */
const ROWS = [[19, -11, 7.3, 0], [14, -4.6, 7.5, .05], [10, 1.6, 7.25, -.04]], STEP = .27;      // how many, where the last one stands along the road, how far from its middle, askew
const LOOSE = [[-13.6, 7.9, .5], [-5.4, 8.7, -1.9], [.6, 8.6, 2.5, 1], [5.6, 7.9, .9], [6.9, 7.2, -.35], [7.6, 8.5, 1.7, 1], [9.4, 7.5, .2], [11.6, 7.2, -.12], [14.6, 7.7, -.5, 1], [17.2, 7.2, .1], [21, 7.4, -.2]];      // the last number: it lies on its side
again('trolleys', b => {
  const { all } = old(b, 'trolleys'), n = 54, f = b.ctx.flow, L = []; for (const [k, x, d, a] of ROWS) for (let i = 0; i < k; i++) L.push([x + i * STEP, d + Math.sin(a) * i * STEP, a, 0, i ? 'trolley_row' : 'trolley', i < k - 1 ? STEP : .9]); for (const [x, d, a, lies] of LOOSE) L.push([x, d, a, lies, 'trolley', .9]);
  L.forEach(([x0, D, a, lies, name, long], i) => { const x = x0 * f, h = q => b.ctx.ground(x + q, b.ctx.road(x + q) - D), rx = lies ? 0 : -Math.atan2(h(.36 * f) - h(-.36 * f), .72), ry = f * H2 + f * a, fr = all[i].fr; follow(b, x, D, () => { put(b, name, 0, lies ? .262 : 0, 0, fr, { ry, rx, rz: lies ? H2 : 0, tint: { grip: i < 43 ? [C.red, C.teal, C.red][i < 19 ? 0 : i < 33 ? 1 : 2] : [C.red, C.teal, C.mustard][i % 3] }, wear: .2 + .25 * hash(i, 8, 1) });
    const s = b.solids[fr], c = long < .5 ? -.3 : 0, [w, H, d] = lies ? [1, .5, .9] : [.5, 1, long]; Object.assign(s, { w, h: H, d }, b.spot(Math.sin(ry) * c - (lies ? Math.cos(ry) * .5 : 0), H / 2, Math.cos(ry) * c + (lies ? Math.sin(ry) * .5 : 0), { ry })); }); });
  for (const [k, x, d] of ROWS) follow(b, (x + k * STEP / 2) * f, d, () => b.far(k * STEP + .5, .45, .5, C.steel, 0, .55, 0));
  const s = all[n]; put(b, 'pennant', s.x, b.ctx.ground(s.x, s.z), s.z, s.fr);
});

/* ---------- letter boxes of people who live somewhere behind the hills ---------- */
again('mailbox', b => {
  const { all, got: [c0, c1] } = old(b, 'mailbox'), g = (x, z) => b.ctx.ground(x, z), fence = all.findIndex((s, i) => i > 1 && s.w < .2 && s.h === 1.3), H = [1.05, 1.2, .8], col = [c0, c1, C.steel];
  for (let i = 0; i * 2 + 1 < (fence < 0 ? all.length : fence); i++) { const p = b.solids[all[i * 2].fr], q = all[i * 2 + 1], h = H[i]; const v = new T.Vector3(0, -p.h / 2, 0).applyQuaternion(new T.Quaternion(...p.q)); put(b, 'letterpost', p.p[0] + v.x, p.p[1] + v.y, p.p[2] + v.z, all[i * 2].fr, { ...turn(p), s: [1, h + .385, 1] }); b.group(q.x, q.y, q.z, q.ry, () => { put(b, 'letterarm', 0, 0, 0, q.fr); put(b, 'letterbox', 0, .012, 0, q.fr, { tint: { box: col[i] }, wear: { sheet: .5 } }); }); }
  const P = all.slice(fence); let n = 0; for (let i = 0; i < 4; i++) { const x = -3.4 - i * 1.5, s = P[n], here = s && Math.abs(s.x - x) < .5; if (!here) { put(b, 'fencerail', x - .4, g(x, -.9) + .03, -.7, -1, { ry: .5, rx: H2, s: [1.3, 1, 1] }); continue; } n++; put(b, 'fencepost', s.x, g(s.x, s.z), s.z, s.fr, { ...turn(b.solids[s.fr]) });
    const next = P.find(q => Math.abs(q.x - x + 1.5) < .5); if (i < 3 && next) for (const y of [.36, .74]) { const a = g(x, s.z) + y, e = g(x - 1.5, s.z) + y - (i === 0 && y > .5 ? .05 : 0); put(b, 'fencerail', x + .06, a, s.z + .068, s.fr, { ry: Math.atan2(s.z - next.z, -1.5), rz: Math.atan2(e - a, 1.5), s: [1.5, 1, 1] }); } }
});
const turn = s => { const e = new T.Euler().setFromQuaternion(new T.Quaternion(...s.q), 'YXZ'); return { rx: e.x, ry: e.y, rz: e.z }; };
