// Loading a gun, as everybody sees it: the magazine comes out and a new one goes in, the drum swings open, shells are pushed in one by one, a box and its belt are changed under an open lid. Also the bolt and the pump after a shot.
// Nothing here decides anything: guns.js says on the host when a gun is full again (state.re, state.ammo). This starts by itself when state.re turns to 1 and plays a script of that length (reloadTime) on every computer, for every gun: in your hands, in those of others, on a mount.
// The pieces come out of the gun's own model (PIECES: loose parts of the mesh that lie inside a box); what it has not got (cartridges, clips, a pistol magazine) is in art/things/gunbits.json. Only while a script runs is a gun in pieces; before and after it is the one mesh it always was.
// A script: { T seconds, pose, parts: { piece: keys }, l, r: what the hands hold from when on, ev: what happens when }. A key is [t, x, y, z, rx, ry, rz, way]: metres and radians away from its place, [t] alone is gone from sight; way: 1 even, 2 faster and faster, 3 slower and slower.
import * as T from 'three';
import { G, LAYER, system, on, get, ray } from '../core.js';
import { clamp, damp } from '../lib.js';
import * as Th from '../art/things.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), eu = new T.Euler(0, 0, 0, 'YXZ'), rand = Math.random, snd = (s, p, k = 1, r = 1) => G.sfx.play(s, p, k, r);
// how long it takes: a little more when it was empty, because then a slide or a bolt has to be worked as well
export const START = .3, reloadTime = (g, ammo) => g.one ? START + g.reload : g.reload + (ammo > 0 ? 0 : g.dry || 0);

/* ---------- a gun taken apart: [from, to] the box round each piece, at: what it turns about. of: 'slide' when it belongs to the moving part ---------- */
const PIECES = {
  snub: { drum: { from: [-.026, .017, -.073], to: [.026, .067, -.018], at: [-.0065, .0185, -.045] } },
  deskpistol: { plate: { from: [-.015, -.086, -.007], to: [.015, -.074, .048] } },
  sewinggun: { mag: { from: [-.016, -.182, -.134], to: [.016, .006, -.077] } },
  fencerifle: { bolt: { from: [-.011, .040, -.078], to: [.067, .061, .095], at: [0, .050, 0] } },
  ranchcarbine: { mag: { from: [-.018, -.163, -.196], to: [.018, .022, -.092], at: [0, 0, -.16] } },
  drainpipe: { mag: { from: [-.018, -.045, -.161], to: [.018, .018, -.075] } },
  pumpgun: {},
  twinbarrel: { head0: { of: 'slide', from: [.0075, .032, .0295], to: [.0315, .056, .0330] }, head1: { of: 'slide', from: [-.0315, .032, .0295], to: [-.0075, .056, .0330] } },
  beltgun: { lid: { both: 1, from: [-.046, .106, -.20], to: [.046, .185, .090], at: [0, .110, -.140] }, belt: { from: [.033, .062, -.092], to: [.110, .120, -.004], at: [.100, .050, -.030] }, box: { from: [.044, -.052, -.127], to: [.160, .062, .068] } },
  heavygun: { lid: { both: 1, from: [-.052, .124, -.110], to: [.052, .156, .126], at: [0, .128, -.095] }, belt: { from: [-.136, .061, -.068], to: [-.040, .130, .044], at: [-.120, .056, -.010] }, box: { from: [-.195, -.072, -.118], to: [-.056, .060, .120] } },
};
const cuts = new Map();
function cut(kind, geo, of = '') {                                      // { '': what stays, piece: … }, all on the same corners
  const key = kind + '|' + of; if (cuts.has(key)) return cuts.get(key); const P = geo.attributes.position.array, I = geo.index.array, n = P.length / 3, id = new Map(), w = new Int32Array(n), up = []; for (let i = 0; i < n; i++) { const k = Math.round(P[i * 3] * 2e4) + ',' + Math.round(P[i * 3 + 1] * 2e4) + ',' + Math.round(P[i * 3 + 2] * 2e4); let j = id.get(k); if (j === undefined) { id.set(k, j = up.length); up.push(j); } w[i] = j; }
  const root = x => { while (up[x] !== x) x = up[x] = up[up[x]]; return x; }; for (let i = 0; i < I.length; i += 3) { up[root(w[I[i]])] = root(w[I[i + 1]]); up[root(w[I[i + 1]])] = root(w[I[i + 2]]); }
  const box = new Map(); for (const i of I) { const k = root(w[i]); let c = box.get(k); if (!c) box.set(k, c = [9, 9, 9, -9, -9, -9]); for (let j = 0; j < 3; j++) { const v = P[i * 3 + j]; if (v < c[j]) c[j] = v; if (v > c[j + 3]) c[j + 3] = v; } }
  const whose = new Map(), list = Object.entries(PIECES[kind] || {}).filter(([, p]) => (p.of || '') === of), out = { '': [] }; for (const [k, c] of box) whose.set(k, list.find(([, p]) => [0, 1, 2].every(j => c[j] >= p.from[j] && c[j + 3] <= p.to[j]))?.[0] || ''); for (let i = 0; i < I.length; i += 3) { const k = whose.get(root(w[I[i]])); (out[k] ||= []).push(I[i], I[i + 1], I[i + 2]); }
  const r = {}; for (const k in out) { const g = new T.BufferGeometry(); for (const n of ['position', 'normal', 'uv']) if (geo.attributes[n]) g.setAttribute(n, geo.attributes[n]); g.setIndex(out[k]); const B = new T.Box3(); for (const i of out[k]) B.expandByPoint(a.fromArray(P, i * 3)); g.boundingBox = B; g.boundingSphere = B.getBoundingSphere(new T.Sphere()); r[k] = g; } cuts.set(key, r); return r;
}
// the same seen from inside: models have no faces where nobody could look
const inner = new Map(), inside = g => { if (inner.has(g)) return inner.get(g); const r = new T.BufferGeometry(), I = g.index.array.slice(), N = g.attributes.normal; for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; } r.setAttribute('position', g.attributes.position); r.setAttribute('uv', g.attributes.uv); r.setAttribute('normal', new T.BufferAttribute(N.array.map(v => -v), 3)); r.setIndex(new T.BufferAttribute(I, 1)); r.boundingBox = g.boundingBox; r.boundingSphere = g.boundingSphere; inner.set(g, r); return r; };
const mesh = (g, m) => { const o = new T.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; };
const bit = (name, x = 0, y = 0, z = 0, s = 1) => { const o = mesh(Th.geo('gunbits', name), Th.skin('gunbits')); o.position.set(x, y, z); Array.isArray(s) ? o.scale.set(...s) : o.scale.setScalar(s); return o; };
// the dark inside of a chamber or a magazine well
const hole = (x, y, z, r) => { const o = new T.Mesh(hole.g ||= new T.CircleGeometry(1, 18), hole.m ||= new T.MeshBasicMaterial({ color: '#080706' })); o.position.set(x, y, z); o.scale.setScalar(r); return o; };
const steel = (x, y, z, r) => { const o = hole(x, y, z, r); o.material = steel.m ||= new T.MeshStandardMaterial({ color: '#77756f', metalness: .85, roughness: .38 }); return o; };      // the end of a barrel
const six = (name, r, z = 0) => Array.from({ length: 6 }, (_, i) => { const w = i / 6 * Math.PI * 2 + Math.PI / 2; return bit(name, Math.cos(w) * r, Math.sin(w) * r, z); });
/* what is added to the gun while it is loaded: name -> [children], where it stands, in which piece it hangs. n: how many rounds go in */
const MAGTILT = -.235, ADD = {
  snub: n => ({ loader: { at: [0, .042, -.018], in: 'drum', o: [bit('loader'), ...six('pround', .0148)] }, old: { at: [0, .042, -.0185], in: 'drum', o: six('spent', .0148).slice(0, n) }, fresh: { at: [0, .042, -.0185], in: 'drum', o: six('pround', .0148) } }),
  deskpistol: () => ({ mag: { at: [0, .0215, -.0035], tilt: MAGTILT, o: [bit('pmag')] } }),
  sewinggun: () => ({ top: { at: [0, .012, -.100], in: 'mag', o: [bit('lips', 0, 0, 0, [.98, 1, .55])] }, well: { at: [0, -.0078, -.100], o: [hole(0, 0, 0, .012)], flat: 1 } }),
  ranchcarbine: () => ({ top: { at: [0, .026, -.127], in: 'mag', o: [bit('lips', 0, 0, 0, [1.05, 1, .84])] } }),
  drainpipe: () => ({ top: { at: [0, .022, -.118], in: 'mag', o: [bit('lips', 0, 0, 0, [1.2, 1, 1.02])] } }),
  fencerifle: n => ({ strip: { at: [0, .0625, .012], o: [bit('strip')] }, ...Object.fromEntries(Array.from({ length: n }, (_, i) => ['r' + i, { at: [0, .0625 + i * .0128, .012], in: 'strip', o: [bit('round')] }])) }),
  pumpgun: () => ({ shell: { at: [0, .012, -.035], o: [bit('shell')] } }),
  twinbarrel: n => ({ hole0: { at: [0, 0, 0], in: 'slide', o: [hole(.0195, .044, .0308, .0108)] }, hole1: { at: [0, 0, 0], in: 'slide', o: [hole(-.0195, .044, .0308, .0108)] }, face: { at: [0, 0, 0], in: 'slide', o: [steel(.0195, .044, .0303, .0200), steel(-.0195, .044, .0303, .0200)] }, new0: { at: [.0195, .044, .0315], in: 'slide', o: [bit('shell')] }, new1: { at: [-.0195, .044, .0315], in: 'slide', o: [bit('shell')] } }),
  beltgun: () => ({ tray: { at: [0, .108, -.030], o: [bit('tray', 0, 0, 0, [1.04, 1, 1])] } }),
  heavygun: () => ({ tray: { at: [0, .125, .010], o: [bit('tray', 0, 0, 0, [1.18, 1, .94])] } }),
};
function open(e, n, extra) {                                            // takes it apart. extra: with what goes into it
  if (e.rig) close(e); const u = e.mesh.userData, R = e.rig = { n, was: u.solid.geometry, root: new T.Group(), p: {}, geo: {} }, C = cut(e.kind, R.was), add = (k, at, to, kids) => { const o = new T.Group(); o.position.set(...at); o.add(...kids); to.add(o); return R.p[k] = { o, at: o.position.clone(), q: o.quaternion.clone(), kids }; }; e.mesh.add(R.root); u.solid.geometry = C[''];
  const S = u.slide; if (S) { S.userData.z ??= S.position.z; const inner = new T.Object3D(); inner.position.set(-S.position.x, -S.position.y, -S.userData.z); S.add(inner); R.inner = inner; R.p.slide = { o: S, at: V(S.position.x, S.position.y, S.userData.z), q: new T.Quaternion(), space: inner }; const c = S.children[0], D = Object.values(PIECES[e.kind] || {}).some(p => p.of) ? cut(e.kind, c.geometry, 'slide') : null; if (D) { R.wasS = c.geometry; R.s = c; c.geometry = D['']; Object.assign(R.geo, D); } }
  for (const [k, p] of Object.entries(PIECES[e.kind] || {})) { const g = (p.of ? R.geo : C)[k]; if (!g) continue; const at = p.at || [0, 0, 0], m = mesh(g, p.of ? R.s.material : u.solid.material); m.position.set(-at[0], -at[1], -at[2]); const kids = [m]; if (p.both) { const o = mesh(inside(g), m.material); o.position.copy(m.position); kids.push(o); } const P = add(k, at, p.of ? S : R.root, kids); P.space = m; }
  const L = extra && ADD[e.kind]?.(n) || {}; for (const [k, d] of Object.entries(L)) { const to = d.in === 'slide' ? S : d.in ? R.p[d.in].o : R.root, off = d.in && d.in !== 'slide' ? PIECES[e.kind][d.in]?.at || L[d.in]?.at || [0, 0, 0] : [0, 0, 0], P = add(k, d.at.map((v, i) => v - off[i]), to, d.o); if (d.tilt) { P.o.rotation.x = d.tilt; P.q.copy(P.o.quaternion); } if (d.flat) P.o.rotation.x = Math.PI / 2, P.q.copy(P.o.quaternion); P.space = P.o; }
  return R;
}
function close(e) { const R = e.rig; if (!R) return; e.rig = null; const u = e.mesh?.userData; if (!u?.solid) return; u.solid.geometry = R.was; R.root.removeFromParent(); R.inner?.removeFromParent(); if (R.s) R.s.geometry = R.wasS; for (const k in R.p) { const P = R.p[k]; if (k === 'slide') { P.o.position.copy(P.at); P.o.quaternion.identity(); } else P.o.removeFromParent(); } if (R.p.slide) e.stays = false; }

on('ready', () => { for (const o of [bit('round'), hole(0, 0, 0, .01), steel(0, 0, 0, .01)]) { o.receiveShadow = true; G.rehearse?.(o); } });      // no hitch at the first magazine

/* ---------- keys ---------- */
const WAY = [k => k * k * (3 - 2 * k), k => k, k => k * k, k => 1 - (1 - k) * (1 - k)], at6 = new Float32Array(6);
function read(K, t) { let i = 0; while (i < K.length - 1 && K[i + 1][0] <= t) i++; const A = K[i], B = K[i + 1]; if (A.length < 2) return false; if (!B || B.length < 2 || t <= A[0]) { for (let j = 0; j < 6; j++) at6[j] = A[j + 1] || 0; return true; } const k = WAY[B[7] || 0](clamp((t - A[0]) / (B[0] - A[0]))); for (let j = 0; j < 6; j++) at6[j] = (A[j + 1] || 0) + ((B[j + 1] || 0) - (A[j + 1] || 0)) * k; return true; }
const last = (L, t) => { let r = null; for (const k of L) { if (k[0] > t) break; r = k; } return r; };

/* ---------- where hands take hold, seen from the gun at rest: wrap(at, axis, thickness, back of the hand) closes round it, palm(at, back of the hand, fingers, curl) lies on it. The third entry of a hand's line is how long it takes to get there ---------- */
const wrap = (at, ax, r, n, f = [0, 0, -1]) => ({ at, ax, r, n, f }), palm = (at, n, f, curl = .05) => ({ at, n, f, curl }), POCKET = 'pocket';
const onMag = (y, z, r = .020) => wrap([0, y, z], 'y', r, [-1, 0, .12]);

/* ---------- magazines: pulled down and out (out), dropped when empty, carried away when not; a new one from the pocket. o: pose, mag the piece, hand, out [keys from 0], lead where it stands before it goes in, rest: what is worked when it was empty ---------- */
function magazine(o) { return (n, dry) => {
  const { mag = 'mag', hand, lead, down, low = [-.15, -.34, .08, .5, 0, -.5], t = 1 } = o, s = v => v * t, P = o.pose, cw = Math.cos(P[5]), sw = Math.sin(P[5]), pocket = [cw * low[0] + sw * low[1], cw * low[1] - sw * low[0], ...low.slice(2)] /* down and to the left as one sees it, however the gun is turned */, seat = s(1.22), more = dry ? o.dry || 0 : 0, T = o.T + more, back = Math.max(T - .42, seat + .18), hit = [P[0] - .004, P[1] + .016, P[2] + .004, P[3] + .05, P[4], P[5] + .03], W = o.work?.(seat + .12) || { ev: [] };
  const S = { T, pose: [[0], [s(.27), ...P], [s(.33), P[0], P[1] - .006, P[2], P[3] - .03, P[4], P[5]], [s(.46), ...P], [seat - .07, P[0], P[1] - .004, P[2], P[3], P[4], P[5] - .02], [seat, ...hit, 2], [seat + .16, ...P], ...(dry && W.pose ? W.pose : []), [dry && W.pose ? Math.max(back, W.pose.at(-1)[0] + .04) : back, ...(dry && W.pose ? W.pose.at(-1).slice(1, 7) : P)], [T, 0, 0, 0]], parts: {}, l: [[0, hand, .2]], r: [], ev: [[.02, 're_cloth', .5], [s(.27), 're_out', .9, o.pitch], [seat - .1, 're_slip', .55, o.pitch], [seat - .01, 're_in', 1, o.pitch], [seat, 'bump', 1]] };
  S.pose[0] = [0, 0, 0, 0]; const K = S.parts[mag] = [[0, 0, 0, 0], [s(.27), 0, 0, 0], [s(.34), ...down.map(v => v * .28)], [s(.46), ...down, 2]]; if (dry) { S.ev.push([s(.46), 'drop', mag]); K.push([s(.461)]); S.l.push([s(.48), POCKET, .22]); } else { K.push([s(.66), ...pocket, 2], [s(.661)]); S.l.push([s(.68), POCKET, .1]); }
  K.push([s(.74), ...pocket], [s(1.04), ...lead, 3], [s(1.13), ...lead], [seat, 0, 0, 0, 0, 0, 0, 2]); S.l.push([s(.74), hand, .1]); for (const k of o.hide || []) S.parts[k] = [[0], [T, 0, 0, 0]]; if (o.show) for (const k of o.show) S.parts[k] = [[0]];
  if (dry && o.work) { Object.assign(S.parts, W.parts); S.l.push(...W.l || [[seat + .1, null, .2]]); S.r.push(...W.r || []); S.ev.push(...W.ev); } else S.l.push([seat + .1, null, .22]); return S;
}; }

/* ---------- a bolt worked by hand: up, back, forward, down. part: which piece, far: metres, up: radians ---------- */
const bolt = (t, far, up, k = 1) => [[t, 0, 0, 0], [t + .09 * k, 0, 0, 0, 0, 0, up], [t + .22 * k, 0, 0, far, 0, 0, up, 3], [t + .30 * k, 0, 0, far, 0, 0, up], [t + .42 * k, 0, 0, 0, 0, 0, up, 2], [t + .52 * k, 0, 0, 0]];
const KNOB = { fencerifle: palm([.060, .026, .060], [.75, -.65, .15], [-.25, .35, -1], .022), drainpipe: palm([.056, .046, .088], [.75, -.65, .15], [-.25, .35, -1], .022), ranchcarbine: palm([.046, .080, -.006], [1, .40, .25], [-.35, .15, -1], .022), sewinggun: palm([.040, .080, -.042], [1, .40, .25], [-.35, .15, -1], .022) };
const worked = (kind, part, far, up, t, k = 1) => ({ parts: { [part]: bolt(t + .14, far, up, k) }, r: [[t, KNOB[kind], .14], [t + .14 + .54 * k, null, .16]], ev: [[t + .14, 're_up', .7], [t + .14 + .12 * k, 're_back', .85], [t + .14 + .40 * k, 're_home', .9], [t + .14 + .50 * k, 're_up', .6, .8]] });

/* ---------- machine guns: lid up, old box off, new box on, belt laid in, lid shut, handle pulled. d: which side the box is on (1 right) ---------- */
function belted(d, o) { return () => {
  const P = o.pose, LID = -1.28, lid = palm([-.022, o.top, o.back - .02], [-.35, 1, .15], [1, 0, -.45], .08), box = palm([o.box + d * .055, .0, -.02], [d, -.15, 0], [0, .2, -1], .10), belt = wrap([o.box - d * .045, .100, o.bz], 'z', .016, [d * .5, 1, .2], [-d, 0, -.2]), T = o.T, far = [d * .05, -.36, .10, 0, 0, d * -.5];
  return { T, pose: [[0, 0, 0, 0], [.30, ...P], [.52, ...P], [.66, P[0], P[1] - .01, P[2], P[3] + .05, P[4], P[5]], [.85, ...P], [1.15, P[0], P[1] + .012, P[2], P[3], P[4], P[5] + d * .06], [1.9, ...P], [2.02, P[0], P[1] + .016, P[2], P[3] + .03, P[4], P[5] - d * .05, 2], [2.2, ...P], [2.76, ...P], [2.84, P[0], P[1] - .020, P[2], P[3] - .06, P[4], P[5], 2], [3.0, ...P], [3.24, P[0], P[1], P[2] + .012, P[3] + .05, P[4], P[5]], [3.36, P[0], P[1], P[2] - .010, P[3] - .01, P[4], P[5], 2], [T - .55, ...P], [T, 0, 0, 0]],
    parts: { lid: [[0, 0, 0, 0], [.42, 0, 0, 0], [.68, 0, 0, 0, LID, 0, 0], [.76, 0, 0, 0, LID + .07], [.84, 0, 0, 0, LID], [2.66, 0, 0, 0, LID], [2.82, 0, 0, 0, 0, 0, 0, 2]], tray: [[0], [.42, 0, 0, 0], [2.82]], belt: [[0, 0, 0, 0], [.86, 0, 0, 0], [1.06, 0, .012, 0, 0, 0, d * -1.5], [1.061, ...[d * .012, -.01, 0, 0, 0, d * -1.5]], [1.24, d * .05, -.05, 0, 0, 0, d * -1.6, 2], [1.241], [1.52, far[0], far[1], far[2], 0, 0, d * -2.1], [1.90, d * .035, -.02, 0, 0, 0, d * -1.7, 3], [1.99, 0, 0, 0, 0, 0, d * -1.55, 2], [2.20, 0, 0, 0, 0, 0, d * -1.5], [2.46, 0, .006, 0, 0, 0, d * .06], [2.54, 0, 0, 0]], box: [[0, 0, 0, 0], [1.06, 0, 0, 0], [1.14, d * .016, 0, 0], [1.24, d * .05, -.04, 0, 0, 0, d * -.1, 2], [1.241], [1.52, ...far], [1.90, d * .035, -.01, 0, 0, 0, d * -.1, 3], [1.99, 0, 0, 0, 0, 0, 0, 2]], slide: [[0, 0, 0, 0], [3.06, 0, 0, 0], [3.24, 0, 0, o.pull, 0, 0, 0, 3], [3.30, 0, 0, o.pull], [3.35, 0, 0, 0, 0, 0, 0, 2]] },
    ...(d > 0 ? { l: [[.10, lid, .26, 'lid'], [.52, null, .26], [2.60, lid, .18, 'gun'], [2.92, o.knob, .16, 'slide'], [3.36, null, .3]], r: [[.72, belt, .2, 'belt'], [1.05, box, .1, 'box'], [1.25, POCKET, .2], [1.50, box, .1, 'box'], [2.06, belt, .14, 'belt'], [2.58, null, .24]] }      // whichever hand is on that side
      : { l: [[.10, lid, .26, 'lid'], [.52, belt, .28, 'belt'], [1.05, box, .1, 'box'], [1.25, POCKET, .2], [1.50, box, .1, 'box'], [2.06, belt, .14, 'belt'], [2.60, lid, .18, 'gun'], [2.90, null, .24]], r: [[2.90, o.knob, .18, 'slide'], [3.36, null, .22]] }),
    ev: [[.02, 're_cloth', .7], [.42, 're_up', .8, .7], [.66, 're_lid', .7, 1.15], [.90, 're_belt', .6], [1.08, 're_out', 1, .62], [1.24, 'drop', 'box'], [1.98, 're_in', 1, .58], [1.99, 'bump', 1.3], [2.12, 're_belt', .9], [2.52, 're_shell', .7, .8], [2.81, 're_lid', 1, .85], [2.82, 'bump', 1.6], [3.06, 're_back', 1, .7], [3.35, 're_home', 1, .7], [3.36, 'bump', .7]] };
}; }

/* ---------- the guns ---------- */
const SCRIPT = {
  snub: n => { const P = [-.075, .065, -.03, .16, -.10, -.34], IN = [0, 0, .034], up = [-.085, .070, -.01, 1.02, 0, -.20], load = [-.085, .060, -.03, -.16, -.22, -.30], OPEN = 1.62, drum = wrap([-.018, .042, -.046], 'z', .024, [-.85, -.5, 0], [0, 1, -.3]), ld = palm([-.008, .020, .014], [-.55, 1, .1], [.28, -.31, -1], .030);
    return { T: 2.2, pose: [[0, 0, 0, 0], [.22, ...P], [.34, P[0] + .01, P[1], P[2], P[3], P[4], P[5] - .10], [.56, ...up], [.64, up[0], up[1] - .014, up[2], up[3] + .08, 0, up[5], 2], [.72, ...up], [.96, ...load], [1.40, ...load], [1.47, load[0], load[1] + .006, load[2] - .010, load[3], load[4], load[5], 2], [1.68, ...load], [1.82, P[0] + .02, P[1], P[2], .05, 0, .16, 2], [1.90, P[0] + .02, P[1], P[2], .05, 0, .06], [2.2, 0, 0, 0]],
      parts: { drum: [[0, 0, 0, 0], [.20, 0, 0, 0], [.34, 0, 0, 0, 0, 0, OPEN, 3], [1.70, 0, 0, 0, 0, 0, OPEN], [1.80, 0, 0, 0, 0, 0, 0, 2]], old: [[0], [.20, 0, 0, 0], [.58, 0, 0, 0], [.64, 0, 0, .020, 0, 0, 0, 2], [.641]], fresh: [[0], [1.47, 0, 0, 0], [1.81]], loader: [[0], [.92, -.27, .13, .18, .3, .3, 0], [1.22, 0, .004, .060, .06, 0, .2, 3], [1.30, ...IN], [1.45, 0, 0, .0006, 0, 0, 0, 2], [1.451]], },
      l: [[.05, drum, .2, 'drum'], [.66, POCKET, .2], [.92, ld, .08, 'loader'], [1.55, palm([-.027, .042, -.045], [-1, .1, 0], [0, .3, -1], .12), .12, 'drum'], [1.84, null, .24]], r: [],
      ev: [[.20, 're_up', .8, 1.3], [.33, 're_open', .9], [.63, 're_slip', .9, 1.5], [.64, 'spill', 'old'], [1.24, 're_cloth', .4, 1.4], [1.44, 're_shell', 1, 1.25], [1.46, 'bump', .5], [1.455, 'empty', 'loader'], [1.46, 'drop', 'loader', 1], [1.79, 're_shut', 1], [1.80, 'bump', .9]] }; },
  deskpistol: (n, dry) => { const down = [0, -.118, .0285], f = magazine({ T: 1.5, dry: .3, t: .88, pose: [-.060, .070, -.02, .24, .10, -.42], hand: wrap([0, -.078, 0], 'y', .016, [-1, 0, .15]), down, lead: [0, -.128, .031], low: [-.15, -.30, .10, .3, 0, -.4], hide: ['plate'], pitch: 1.2, work: t => ({ parts: {}, l: [[t + .05, null, .2]], pose: [[t + .12, -.060, .062, -.012, .20, .10, -.20], [t + .26, -.060, .064, -.010, .22, .10, -.16], [t + .31, -.060, .054, -.034, .08, .08, -.12, 2]], ev: [[t + .24, 're_up', .6, 1.3], [t + .29, 're_home', 1, 1.2], [t + .29, 'bump', .8]] }) })(n, dry);
    if (dry) { const t = 1.22 * .88 + .12; f.parts.slide = [[0, 0, 0, .045], [t + .26, 0, 0, .045], [t + .29, 0, 0, 0, 0, 0, 0, 2]]; } return f; },
  sewinggun: magazine({ T: 1.85, dry: .4, t: .95, pose: [-.070, .075, -.02, .22, .08, -.46], hand: onMag(-.125, -.106, .017), down: [0, -.20, -.012], lead: [0, -.215, -.013], pitch: 1.1, work: t => ({ parts: { slide: [[0, 0, 0, 0], [t + .16, 0, 0, 0], [t + .30, 0, 0, .05, 0, 0, 0, 3], [t + .34, 0, 0, .05], [t + .38, 0, 0, 0, 0, 0, 0, 2]] }, l: [[t - .02, null, .24]], r: [[t - .02, KNOB.sewinggun, .15], [t + .41, null, .18]], pose: [[t + .12, -.085, .060, -.03, .12, .10, .30], [t + .30, -.085, .060, -.018, .16, .10, .30], [t + .39, -.085, .060, -.034, .10, .10, .28, 2]], ev: [[t + .17, 're_back', .9, 1.15], [t + .37, 're_home', 1, 1.1], [t + .38, 'bump', .7]] }) }),
  ranchcarbine: magazine({ T: 2, dry: .42, pose: [-.080, .070, -.02, .20, .10, -.44], hand: onMag(-.090, -.158), down: [0, -.150, -.030, .55], lead: [0, -.075, -.034, .50], work: t => ({ parts: { slide: [[0, 0, 0, 0], [t + .17, 0, 0, 0], [t + .32, 0, 0, .06, 0, 0, 0, 3], [t + .36, 0, 0, .06], [t + .40, 0, 0, 0, 0, 0, 0, 2]] }, l: [[t - .02, null, .24]], r: [[t - .02, KNOB.ranchcarbine, .16], [t + .43, null, .18]], pose: [[t + .12, -.095, .055, -.03, .10, .10, .30], [t + .32, -.095, .055, -.016, .15, .10, .30], [t + .41, -.095, .055, -.036, .09, .10, .28, 2]], ev: [[t + .18, 're_back', 1], [t + .39, 're_home', 1], [t + .40, 'bump', .8]] }) }),
  drainpipe: magazine({ T: 2.5, dry: .75, t: 1.12, pose: [-.110, .100, -.03, .34, .16, -1.12], hand: palm([0, -.040, -.112], [-.25, -1, .15], [.15, .1, -1], .032), down: [0, -.130, -.010, .10], lead: [0, -.100, -.008, .08], pitch: .82, work: t => ({ ...worked('drainpipe', 'slide', .07, .95, t + .02, 1.15), l: [[t - .02, null, .24]], pose: [[t + .14, -.075, .045, -.03, .10, .12, .16], [t + .36, -.075, .045, -.014, .13, .12, .18], [t + .62, -.075, .045, -.034, .09, .12, .16]] }) }),
  fencerifle: n => { const P = [-.095, .050, -.04, .16, .12, .22], B = bolt(.20, .082, 1.0, 1), top = .0625, S = { T: 2.5, pose: [[0, 0, 0, 0], [.20, ...P], [.42, P[0], P[1], P[2] + .016, P[3] + .03, P[4], P[5]], [1.0, ...P], [1.07, P[0], P[1] - .008, P[2], P[3], P[4], P[5], 2], [1.46, P[0], P[1] - .016, P[2], P[3] - .02, P[4], P[5]], [1.60, ...P], [1.84, P[0], P[1], P[2] - .014, P[3] - .02, P[4], P[5], 2], [2.02, ...P], [2.5, 0, 0, 0]],
      parts: { bolt: [[0, 0, 0, 0], [.18, 0, 0, 0], [.28, 0, 0, 0, 0, 0, 1], [.44, 0, 0, .082, 0, 0, 1, 3], [1.68, 0, 0, .082, 0, 0, 1], [1.83, 0, 0, 0, 0, 0, 1, 2], [1.94, 0, 0, 0]], strip: [[0], [.56, -.13, -.28, .08, .2, -1.1, .3], [.92, -.004, .034, .004, .06, -.75, 0, 3], [1.06, 0, 0, 0, 0, 0, 0, 2], [1.50, 0, 0, 0], [1.56, .02, .03, .01, 0, 0, -.5], [1.561]] },
      l: [[.34, POCKET, .2], [.58, palm([-.004, .030, -.056], [-.45, -.25, -1], [1, .55, -.1], .034), .1, 'strip'], [1.08, palm([-.006, top + .052, -.050], [-.45, .25, -1], [1, .45, .2], .030), .12, 'thumb'], [1.60, null, .28]], r: [[.02, KNOB.fencerifle, .16, 'bolt'], [.50, null, .2], [1.50, KNOB.fencerifle, .16, 'bolt'], [1.97, null, .18]],
      ev: [[.02, 're_cloth', .5], [.20, 're_up', .8], [.36, 're_back', 1], [1.05, 're_shell', 1, .8], [1.10, 're_rip', .9], [1.52, 're_tap', .6, 1.5], [1.56, 'drop', 'strip', 1], [1.81, 're_home', 1], [1.83, 'bump', .7], [1.92, 're_up', .8, .8]] };
    S.parts.thumb = [[0, 0, 0, 0], [1.12, 0, 0, 0], [1.44, 0, -.062, 0]]; for (let i = 0; i < n; i++) { const d = -i * .0128 - .012, t = 1.12 + .32 * (i * .0128 + .012) / (n * .0128 + .004); S.parts['r' + i] = [[0, 0, 0, 0], [1.12, 0, 0, 0], [Math.min(1.45, t), 0, d, 0, 0, 0, 0, 1], [Math.min(1.45, t) + .001]]; } return S; },
  twinbarrel: n => { const P = [-.060, .025, -.05, .10, .08, -.10], OPEN = -.76, two = n > 1, hand = palm([two ? -.046 : -.010, -.014, -.030], [-1, -.75, -.1], [.35, .25, -1], .030), S = { T: 1.9, pose: [[0, 0, 0, 0], [.20, ...P], [.40, P[0], P[1] + .03, P[2], P[3] + .26, P[4], P[5]], [.47, P[0], P[1] + .022, P[2], P[3] + .20, P[4], P[5]], [.80, P[0], P[1] - .02, P[2], P[3] + .22, P[4], P[5]], [1.02, P[0], P[1] - .02, P[2], P[3] + .22, P[4], P[5]], [1.16, P[0], P[1] - .02, P[2] - .010, P[3] + .20, P[4], P[5], 2], [1.34, P[0], P[1], P[2], P[3] + .22, P[4], P[5]], [1.47, P[0], P[1] + .020, P[2], P[3] + .02, P[4], P[5], 2], [1.56, P[0], P[1] + .012, P[2], P[3] + .06, P[4], P[5]], [1.9, 0, 0, 0]],
      parts: { slide: [[0, 0, 0, 0], [.20, 0, 0, 0], [.38, 0, 0, 0, OPEN - .05, 0, 0, 2], [.46, 0, 0, 0, OPEN], [1.32, 0, 0, 0, OPEN], [1.47, 0, 0, 0, 0, 0, 0, 2]] }, l: [[.06, null, .1], [.44, POCKET, .2], [.66, hand, .1, 'new0'], [1.20, wrap([0, .049, -.168], 'z', .030, [-.3, -1, 0], [.4, 0, -1]), .16, 'slide'], [1.56, null, .2]], r: [], ev: [[.18, 're_up', .8, .9], [.36, 're_open', 1, .8], [.38, 'hulls'], [1.14, 're_shell', 1], [1.45, 're_shut', 1, .75], [1.47, 'bump', 1.3]] };
    for (let i = 0; i < 2; i++) { const d = i ? 1 : -1, off = i && !0 ? .004 : 0, used = i < n; S.parts['head' + i] = used ? [[0, 0, 0, 0], [.38], [1.16, 0, 0, 0]] : [[0, 0, 0, 0]]; S.parts['hole' + i] = used ? [[0], [.38, 0, 0, 0], [1.16]] : [[0]]; S.parts['new' + i] = used ? [[0], [.66, d * .006 - .10, -.22, .20, .5, .2, 0], [.94, d * (two ? .006 : 0), .002, .072 + off, .04, 0, 0, 3], [1.02, 0, 0, .066, 0, 0, 0], [1.15, 0, 0, 0, 0, 0, 0, 2], [1.161]] : [[0]]; } return S; },
  beltgun: belted(1, { T: 4.2, pose: [-.150, .070, -.04, .24, .12, -.16], top: .131, back: .040, box: .100, bz: -.036, pull: .05, knob: wrap([-.072, .075, .020], 'x', .010, [-.5, .5, .6], [0, -.3, -1]) }),
  heavygun: belted(-1, { T: 4.6, pose: [-.020, .030, -.04, .12, 0, .06], top: .152, back: .070, box: -.125, bz: -.012, pull: .07, knob: palm([.090, .088, .034], [1, .35, .25], [-.35, .15, -1], .022) }),
};
/* shell by shell: how it is held, one shell, and the end. c: seconds into this shell, of T */
const PUMP = { pose: [-.085, .085, -.01, .26, .10, -.95], one: T => ({ T, parts: { shell: [[0], [.03, -.055, -.15, .09, .5, 0, -.3], [T * .48, -.004, -.012, .030, .22, 0, 0, 3], [T * .62, 0, .004, .006, .10], [T * .86, 0, .020, -.062, 0, 0, 0, 2], [T * .861]] }, l: [[0, palm([-.004, -.011, -.016], [-.35, -1, .05], [.15, .25, -1], .026), .07, 'shell']], r: [], ev: [[T * .60, 're_slip', .5, 1.3], [T * .82, 're_shell', 1], [T * .84, 'bump', .45]] }) };
/* ---------- after a shot, for what is worked by hand: bolts, the pump ---------- */
const CYCLE = {
  fencerifle: () => { const W = worked('fencerifle', 'bolt', .082, 1.0, .07, .82); W.ev.push([.07 + .14 + .2 * .82, 'case']); return { T: .8, l: [], pose: [[0, 0, 0, 0], [.20, 0, 0, 0, .02, 0, .05], [.40, 0, -.004, .010, .05, 0, .09], [.56, 0, 0, -.006, .01, 0, .05], [.78, 0, 0, 0]], ...W }; },
  drainpipe: () => { const W = worked('drainpipe', 'slide', .07, .95, .16, 1.05); W.ev.push([.16 + .14 + .2 * 1.05, 'case']); return { T: 1.02, l: [], pose: [[0, 0, 0, 0], [.28, 0, 0, 0, .02, 0, .05], [.52, 0, -.004, .012, .05, 0, .10], [.74, 0, 0, -.006, .01, 0, .05], [1.0, 0, 0, 0]], ...W }; },
  pumpgun: () => ({ T: .56, pose: [[0, 0, 0, 0], [.17, 0, 0, 0], [.32, 0, -.006, .012, .05, 0, .03], [.45, 0, 0, -.010, -.01, 0, 0, 2], [.56, 0, 0, 0]], parts: { slide: [[0, 0, 0, 0], [.17, 0, 0, 0], [.31, 0, 0, .09, 0, 0, 0, 3], [.345, 0, 0, .09], [.45, 0, 0, 0, 0, 0, 0, 2]] }, l: [], r: [], ev: [[.18, 're_back', 1, .85], [.30, 'case'], [.44, 're_home', 1, .85], [.45, 'bump', .5]] }),
};

/* ---------- what falls: magazines, boxes, cases, clips ---------- */
const drops = [], MOST = 26;
function fall(o, geos, vel, turn, mute, life = 12) {                    // o: where it is now (an object of the scene); geos: [[geometry, material, matrix in o]]
  const B = new T.Box3(), t = new T.Box3(), g = new T.Group(), c = V(), s = V(); for (const [x, , m] of geos) { if (!x.boundingBox) x.computeBoundingBox(); B.union(t.copy(x.boundingBox).applyMatrix4(m)); } B.getCenter(c); B.getSize(s); for (const [x, mat, m] of geos) { const k = mesh(x, mat); m.decompose(k.position, k.quaternion, k.scale); k.position.sub(c); k.userData.ghost = true; g.add(k); }
  o.updateWorldMatrix(true, false); g.position.copy(c).applyMatrix4(o.matrixWorld); o.getWorldQuaternion(g.quaternion); G.scene.add(g); const h = ray(g.position, a.set(0, -1, 0), 6, LAYER.GROUND | LAYER.CAR | LAYER.PART), thin = s.x <= s.y && s.x <= s.z ? V(1, 0, 0) : s.y <= s.z ? V(0, 1, 0) : V(0, 0, 1);
  drops.push({ g, v: vel, w: V(rand() - .5, rand() - .5, rand() - .5).multiplyScalar(turn), y: (h ? h.p.y : g.position.y - 6) + Math.min(s.x, s.y, s.z) / 2, thin, t: 0, n: 0, mute, life }); while (drops.length > MOST) drops.shift().g.removeFromParent();
}
function falling(dt) {
  for (let i = drops.length; i--;) { const d = drops[i], g = d.g; if ((d.t += dt) > d.life) { g.removeFromParent(); drops.splice(i, 1); continue; } if (d.n > 3) continue;
    d.v.y -= 9.8 * dt; g.position.addScaledVector(d.v, dt); const w = d.w.length(); if (w > .01) g.quaternion.premultiply(q.setFromAxisAngle(a.copy(d.w).divideScalar(w), w * dt)); if (d.n) { a.copy(d.thin).applyQuaternion(g.quaternion); b.set(0, a.y < 0 ? -1 : 1, 0); g.quaternion.premultiply(q2.setFromUnitVectors(a, b).slerp(q.identity(), Math.exp(-16 * dt))); }
    if (g.position.y < d.y) { g.position.y = d.y; if (!d.n) snd(d.mute ? 'coin' : 're_drop', g.position, d.mute ? .1 : .8, d.mute ? 1.5 + rand() * .4 : .9 + rand() * .2); d.v.y *= -.28; d.v.x *= .45; d.v.z *= .45; d.w.multiplyScalar(.3); if (++d.n > 3) { a.copy(d.thin).applyQuaternion(g.quaternion); g.quaternion.premultiply(q2.setFromUnitVectors(a, b.set(0, a.y < 0 ? -1 : 1, 0))); } } }
}
const parcel = o => { const l = []; o.updateWorldMatrix(true, true); const inv = o.matrixWorld.clone().invert(); const walk = k => { if (!k.visible) return; if (k.isMesh && k.material !== hole.m) l.push([k.geometry, k.material, inv.clone().multiply(k.matrixWorld)]); k.children.forEach(walk); }; walk(o); return l; };
const ride = (p, v) => { const c = p?.seat && get(p.seat.to)?.body?.linvel(); if (c) v.add(c); else if (p) v.add(a.set(p.vel.x, 0, p.vel.z)); return v; };

/* ---------- running it ---------- */
const busy = new Set(), who = e => { const s = e.mount && get(e.mount.to); return s ? G.gunseat?.holds(s) ? G.gunseat.gunner(s) : null : G.players.get(e.holder) || (G.me?.held === e.id ? G.me : null); }, mine = e => G.gunview?.e === e;
function play(e, S, n, kind) { if (!e.mesh?.userData.solid) return; open(e, n, kind !== 'cyc'); e.rl = { S, t: 0, i: 0, kind, n, from: e.rl?.now || null, k: 0, now: new Float32Array(6) }; S.ev.sort((x, y) => x[0] - y[0]); busy.add(e); }
function stop(e) { const L = e.rl; close(e); e.rl = null; busy.delete(e); if (L && e.mesh) { e.rlFade = { v: L.now.slice(), k: 1 }; busy.add(e); } }
function begin(e) { const g = e.def.gun, n = Math.max(1, g.cap - e.state.ammo), dry = !(e.state.ammo > 0); if (g.one) { play(e, { T: 1e9, parts: { shell: [[0]] }, l: [[0, POCKET, .22]], r: [], ev: [[.02, 're_cloth', .5]] }, n, 'one'); e.rl.dry = dry; e.rl.ammo = e.state.ammo; e.rl.c = -START; return; } const S = SCRIPT[e.kind]?.(n, dry); if (S) play(e, S, n, 're'); }
export function cycle(e) { const S = CYCLE[e.kind]?.(); if (S) play(e, S, 0, 'cyc'); else if (e.rl) stop(e); }
function happen(e, k) {
  const L = e.rl, R = e.rig, p = who(e), what = k[1]; e.mesh.updateWorldMatrix(true, false); const at = mine(e) && p ? p.eye : e.mesh.getWorldPosition(V()), seated = !!p?.seat || !!e.mount;
  if (what === 'bump') { if (mine(e)) { G.gunview.vx += .5 * k[2]; G.gunview.vz += .25 * k[2]; G.gunview.vr += (rand() - .5) * 1.4 * k[2]; } }
  else if (what === 'case') { if (p?.camq) G.gunview?.shell(p, e, e.def.gun); }
  else if (what === 'drop') { const P = R.p[k[2]]; P.o.visible = true; fall(P.o, parcel(P.o), ride(p, V(k[3] ? .7 : 0, k[3] ? .6 : -.5, k[3] ? .2 : 0).applyQuaternion(e.mesh.getWorldQuaternion(q2))), k[3] ? 9 : 2.5, k[3] && k[2] === 'strip', seated ? .5 : 12); }
  else if (what === 'empty') R.p[k[2]].kids.forEach((c, i) => { c.visible = !i; });
  else if (what === 'spill') for (const c of R.p[k[2]].kids) { c.updateWorldMatrix(true, false); fall(c, [[c.geometry, c.material, new T.Matrix4()]], ride(p, V((rand() - .5) * .3, (rand() - .5) * .2, .55 + rand() * .3).applyQuaternion(e.mesh.getWorldQuaternion(q2))), 12, true, seated ? .6 : 12); }
  else if (what === 'hulls') for (let i = 0; i < Math.min(2, L.n); i++) { const c = bit('hull', i ? -.0195 : .0195, .044, .044); R.p.slide.o.add(c); c.updateWorldMatrix(true, false); fall(c, [[c.geometry, c.material, new T.Matrix4()]], ride(p, V((i ? -.25 : .25) + (rand() - .5) * .2, 1.1 + rand() * .3, 1.0 + rand() * .3).applyQuaternion(e.mesh.getWorldQuaternion(q2))), 13, true, seated ? .6 : 12); c.removeFromParent(); }
  else snd(what, at, (k[2] ?? 1) * .8, (k[3] || 1) * (.97 + rand() * .06));
}
function lay(e, S, t) { const R = e.rig; for (const k in S.parts) { const P = R.p[k]; if (!P) { if (k === 'thumb') { read(S.parts[k], t); R.thumb = at6[1]; } continue; } const on1 = P.o.visible = read(S.parts[k], t); if (!on1) continue; P.o.position.copy(P.at).add(a.set(at6[0], at6[1], at6[2])); P.o.quaternion.setFromEuler(eu.set(at6[3], at6[4], at6[5])).multiply(P.q); } const sl = S.parts.slide; e.sl = sl && read(sl, t) ? at6[2] : 0; }
function pose(e, v, k) { const s = e.mount && get(e.mount.to); if (s) { if (!G.gunseat?.holds(s)) return; k *= .45; } a.set(v[0], v[1], v[2]).multiplyScalar(k); if (e.mesh.parent === G.scene || s) { e.mesh.position.add(a.applyQuaternion(e.mesh.quaternion)); e.mesh.quaternion.multiply(q.setFromEuler(eu.set(v[3] * k, v[4] * k, v[5] * k))); } }
const ZERO = [[0, 0, 0, 0]];
system({ name: 'reloads', order: 60.6, frame(dt) {
  dt = Math.min(dt, .05); falling(dt); const eye = G.me?.eye;
  for (const e of G.guns?.all || []) { if (e.gone || !e.mesh) continue; const re = !!e.state.re; if (re !== !!e.rlRe) { e.rlRe = re; if (re && eye && e.mesh.getWorldPosition(a).distanceToSquared(eye) < 1600) begin(e); else if (!re && e.rl?.kind === 'one') { const L = e.rl; if (L.dry && e.state.ammo > L.ammo0 && CYCLE[e.kind]) { const now = L.now; cycle(e); e.rl.S.ev = e.rl.S.ev.filter(k => k[1] !== 'case'); e.rl.from = now; } else stop(e); } else if (!re && e.rl?.kind === 're' && e.rl.S.T - e.rl.t > .5) stop(e); } }
  for (const e of busy) {
    if (e.gone || !e.mesh) { busy.delete(e); continue; } let L = e.rl; if (!L) { const F = e.rlFade; if (!F || (F.k -= dt / .18) <= 0) { e.rlFade = null; busy.delete(e); continue; } pose(e, F.v, F.k * F.k); continue; }
    if (L.kind === 'one') { L.ammo0 ??= L.ammo; L.c += dt; if (e.state.ammo !== L.ammo) { L.ammo = e.state.ammo; L.c = 0; L.s = null; L.i = 0; } const T1 = e.def.gun.reload; if (L.c >= 0 && !L.s) { L.s = L.S = PUMP.one(T1); L.i = 0; } }
    L.t += dt; const S = L.S, t = L.kind === 'one' ? L.s ? L.c : L.c + START : L.t; L.at = t; e.mesh.updateWorldMatrix(true, false);
    if (L.kind === 'one') { L.k = Math.min(1, L.k + dt / START); const k = WAY[0](L.k); for (let i = 0; i < 6; i++) L.now[i] = PUMP.pose[i] * k; } else { read(S.pose || ZERO, t); L.now.set(at6); if (L.from && (L.k += dt / .2) < 1) for (let i = 0; i < 6; i++) L.now[i] += L.from[i] * (1 - WAY[0](L.k)); }
    pose(e, L.now, 1); lay(e, S, t); while (L.i < S.ev.length && S.ev[L.i][0] <= t) happen(e, S.ev[L.i++]); if (L.kind !== 'one' && L.t >= S.T) { close(e); e.rl = null; busy.delete(e); }
  }
  // empty, and its slide stays back
  for (const e of G.guns?.all || []) if (e.def.gun.stays && !e.rl && e.mesh?.userData.slide && (e.state.ammo > 0) === !!e.stays) { const o = e.mesh.userData.slide; o.userData.z ??= o.position.z; e.stays = !(e.state.ammo > 0); o.position.z = o.userData.z + (e.stays ? e.def.gun.slide[0] : 0); }
} });
on('rebase', (dx, dz, k) => { if (!k?.me) for (const { g } of drops) { g.position.x -= dx; g.position.z -= dz; } });

/* ---------- for handview.js: what this hand (s < 0 the right one) does now: null nothing special, else { spot, in the space of the object o, lift higher, key, T } or { pocket } ---------- */
const spots = new WeakMap();
function hand(e, s, make) {
  const L = e?.rl, R = e?.rig; if (!L || !R) return null; const S = L.S, k = last(s < 0 ? S.r : S.l, L.at || 0), h = k?.[1]; if (!h) return null; const key = `rl${e.id}${s}${L.kind}${k[0]}`; if (h === POCKET) return { pocket: 1, key, T: k[2] };
  const name = k[3] || PART(e, S, s), P = R.p[name]; const on1 = name === 'thumb' || name === 'gun'; if (!P && !on1) return null; let spot = spots.get(h); if (!spot) spots.set(h, spot = make(h)); const thumb = name === 'thumb'; return { spot, o: on1 ? e.mesh : P.space, lift: thumb ? R.thumb || 0 : 0, key, T: k[2] };
}
const PART = (e, S, s) => s < 0 ? (e.kind === 'fencerifle' ? 'bolt' : 'slide') : 'mag';
G.reloads = { hand, cycle, stop, play, begin, SCRIPT, CYCLE, cut, PIECES, drops, get busy() { return busy; } };
