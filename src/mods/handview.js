// Your own two hands. Nothing here moves the world: it looks at what player.js, items.js and vehicles.js are doing and puts hands exactly there.
// p.handPose = { r: { p: Vector3, q: Quaternion, mode, f }, l: ... } in world space for every living player (art and net may draw them on other people).
// Look space F: +z forward, +y up, +x to the left, like everything else that drives.
import * as T from 'three';
import { G, LAYER, STEP, system, on, get, ray, is } from '../core.js';
import { canGrab, canTug, MIGHT } from '../player.js';
import { input } from '../input.js';
import { PI, TAU, clamp, lerp, smooth, damp } from '../lib.js';
import { PROPS, shaped } from '../art/props.js';
import { glove, wrap, TONE, WRIST } from '../art/hands.js';
import { wristbox, slices } from '../art/wristbox.js'; import { CAST } from '../art/cast.js'; import { ownArms, coatsToTry } from '../art/ownlimbs.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), HALFTURN = Q().setFromAxisAngle(V(0, 1, 0), PI), ONE = V(1, 1, 1);
const a = V(), b = V(), c = V(), d = V(), n = V(), x = V(), y = V(), z = V(), q = Q(), q2 = Q(), m4 = new T.Matrix4(), inv4 = new T.Matrix4(), caster = new T.Raycaster(); caster.layers.enableAll();
const palm = .021;                                                    // from the middle of the hand to its skin

/* ================================ where a thing likes to be held ================================
   Handles by kind, in the coordinates of the drawing: [x, y, z, axis, radius]. Everything else is worked out from its shape. */
const HANDLE = {
  duck: [0, .038, -.01, 'y', .036], airhorn: [0, -.05, .045, 'y', .034], teaglass: [0, .02, 0, 'y', .025], hairdryer: [0, -.04, .032, 'y', .018], iron: [0, .086, 0, 'z', .014], birdcage: [0, .23, 0, 'x', .006],
  jerrycan: [.02, .262, 0, 'x', .016], flatcan: [.03, .185, 0, 'x', .018], jug: [.1, .1, 0, 'y', .014], oilbottle: [.05, .175, 0, 'x', .012], bucket: [0, .248, .07, 'x', .014], oiltin: [.037, .145, 0, 'x', .008], suitcase: [0, -.04, .262, 'x', .013], drizzler: [0, .0, .09, 'y', .01],
  snub: [0, -.03, .02, 'y', .022], deskpistol: [0, -.03, .02, 'y', .022], sewinggun: [0, -.035, .03, 'y', .022], fencerifle: [0, -.005, .1, 'y', .022], ranchcarbine: [0, -.012, .09, 'y', .022], drainpipe: [0, -.035, .055, 'y', .024], pumpgun: [0, -.02, .05, 'y', .024], beltgun: [0, -.045, .10, 'y', .024], heavygun: [.07, .042, .287, 'y', .020], twinbarrel: [0, -.02, .08, 'y', .024],
  ampbox: [0, .22, -.04, 'x', .010], wirebrush: [0, .008, .075, 'z', .016], wrench: [0, -.05, 0, 'y', .02], welder: [0, -.055, 0, 'y', .033], hammer: [0, -.13, 0, 'y', .021], screwdriver: [0, -.06, 0, 'y', .021], flask: [0, -.03, 0, 'y', .05], polisher: [0, .06, .1, 'z', .038], grinder: [0, 0, .1, 'z', .036], mop: [0, .1, 0, 'y', .016], parasol: [0, -.1, 0, 'y', .026], floorlamp: [0, -.05, 0, 'y', .014], fan: [0, -.1, 0, 'y', .018],
};
const AX = { x: V(1, 0, 0), y: V(0, 1, 0), z: V(0, 0, 1) }, boxes = new WeakMap();
function boxOf(e) {                                                   // its size at rest, in its own space
  let r = boxes.get(e); if (r) return r; r = new T.Box3(); const t = new T.Box3(); e.mesh.updateWorldMatrix(true, true); inv4.copy(e.mesh.matrixWorld).invert();
  e.mesh.traverse(o => { if (o.isSprite || o.userData.ghost || !o.geometry?.attributes?.position || o.isInstancedMesh) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); if (g.boundingBox.isEmpty()) return; r.union(t.copy(g.boundingBox).applyMatrix4(m4.multiplyMatrices(inv4, o.matrixWorld))); });
  if (r.isEmpty()) r.set(V(-.1, -.1, -.1), V(.1, .1, .1)); boxes.set(e, r); return r;
}
// right-handed frame: y out of the back of the hand, z along the fingers
const frame = (Y, Z, out) => { y.copy(Y).normalize(); z.copy(Z).addScaledVector(y, -Z.dot(y)); if (z.lengthSq() < 1e-6) z.set(y.z, y.x, y.y).addScaledVector(y, -(y.z * y.x + y.x * y.y + y.y * y.z)); z.normalize(); x.crossVectors(y, z); return out.setFromRotationMatrix(m4.makeBasis(x, y, z)); };
function around(at, axis, r, N, away, H) {                            // fingers wrapped round a bar. N: where the back of the hand should be
  n.copy(N).addScaledVector(axis, -N.dot(axis)); if (n.lengthSq() < 1e-4) n.copy(away).negate().addScaledVector(axis, axis.dot(away)); n.normalize(); z.crossVectors(axis, n); if (z.dot(away) < -.05) z.negate(); const Zf = c.copy(z).clone(); frame(n, Zf, H.q); const thin = clamp(1 - r / .06); H.p.copy(at).addScaledVector(n, r + palm).addScaledVector(Zf, -.03 * thin - r * .1); wrap(r, H.bend, 1); return H;
}
// the hand under a long barrel: it lies in the palm, the fingers come up on the far side pointing forward, the thumb stays on the near side, the wrist is straight and below
function cradle(at, r, R, U, F, H) { const N = V().addScaledVector(U, -.93).addScaledVector(R, -.36).normalize(), Z = V().addScaledVector(F, .74).addScaledVector(R, .62).addScaledVector(U, .12).normalize(); frame(N, Z, H.q); H.p.copy(at).addScaledVector(N, r + palm - .004).addScaledVector(Z, -.034); wrap(r * 1.35, H.bend, .92); return H; }
const flatOn = (at, N, fingers, H, bend = .12) => { frame(N, fingers, H.q); H.p.copy(at).addScaledVector(n.copy(N).normalize(), palm - .002).addScaledVector(z.copy(fingers).normalize(), -.012); wrap(bend, H.bend); return H; };
const spot = () => ({ p: V(), q: Q(), bend: new Float32Array(16) });
// a hold as reloads.js writes it down
const gripOf = h => { const at = V(...h.at), N = V(...h.n), F = V(...h.f).normalize(); if (h.ax) return around(at, AX[h.ax], h.r, N, F, spot()); const S = flatOn(at, N.normalize(), F, spot(), h.curl); if (h.curl > .3) S.bend.set(HOOK); return S; };
function hitMesh(e, from, dir, far) { e.mesh.updateWorldMatrix(true, true); caster.camera = G.camera; caster.set(d.copy(from).applyMatrix4(e.mesh.matrixWorld), b.copy(dir).transformDirection(e.mesh.matrixWorld)); caster.far = far; for (const h of caster.intersectObject(e.mesh, true)) { if (h.object.userData.ghost || h.object.isSprite || !h.face) continue; inv4.copy(e.mesh.matrixWorld).invert(); return { p: h.point.clone().applyMatrix4(inv4), n: h.face.normal.clone().transformDirection(h.object.matrixWorld).transformDirection(inv4) }; } return null; }
/* Works out both grips in item space, for the way it is carried now. side 1 = right hand. */
function fit(e, rel) {
  const box = boxOf(e), S = box.getSize(V()), C = box.getCenter(V()), disc = e.def.round; if (disc && disc.w < .13 && S.x > disc.w && PROPS[e.kind]?.off) { S.x = disc.w; C.x = PROPS[e.kind].off.x; }      // darts and an antenna stick out: a disc is still held by its rim
  const back = rel.clone().invert(), R = V(1, 0, 0).applyQuaternion(back), U = V(0, 1, 0).applyQuaternion(back), F = V(0, 0, -1).applyQuaternion(back), out = { r: null, l: null, rel: rel.clone() }, dims = [S.x, S.y, S.z], big = Math.max(...dims), small = Math.min(...dims), mid = S.x + S.y + S.z - big - small, long = 'xyz'[dims.indexOf(big)], thin = 'xyz'[dims.indexOf(small)], M = e.def.melee, P = PROPS[e.kind], h = HANDLE[e.kind], heavy = (e.def.mass > 5 && !M) || e.def.twohand;
  if (M) { out.r = around(V(0, .06, 0), AX.y, .019, d.copy(R).addScaledVector(F, -.5).clone(), F, spot()); if (M.heavy > .5) out.l = around(V(0, .2, 0), AX.y, .02, d.copy(R).multiplyScalar(-1).addScaledVector(F, -.4).clone(), F, spot()); return out; }
  if (h && P) { if (!P.off) shaped(e.kind); const at = V(h[0], h[1], h[2]).add(P.off), ax = AX[h[3]], N = d.copy(U).multiplyScalar(Math.abs(ax.dot(R)) + .15).addScaledVector(R, Math.abs(ax.dot(U)) + .2).addScaledVector(F, -.35).clone(); if (e.mount && e.def.gun?.heavy) { for (const s of [1, -1]) out[s > 0 ? 'r' : 'l'] = around(V(s * .066, .0, .245).add(P.off), AX.y, .016, d.copy(R).multiplyScalar(s).addScaledVector(F, -.6).clone(), F, spot()); out.gun = 1; return out; }      // both fists on the grips behind it
    out.r = around(at, ax, h[4], N, F, spot()); if (e.def.gun && e.def.twohand) { const f = e.def.gun.fore || [e.def.gun.muzzle[1] - .03, e.def.gun.muzzle[2] * .45]; const at2 = V(0, f[0], f[1]).add(P.off); out.l = f[2] ? around(at2, AX[f[2]], .024, d.copy(R).multiplyScalar(-1).addScaledVector(F, -.55).clone(), F, spot()) : cradle(at2, e.def.gun.thick || .026, R.clone(), U.clone(), F.clone(), spot()); out.gun = 1; } if (heavy && e.def.mass > 9) { const g = hitMesh(e, a.copy(C).addScaledVector(R, -1).addScaledVector(U, -.3 * S.y).clone(), R, 2); if (g) out.l = flatOn(g.p, g.n, d.copy(F).addScaledVector(U, .25).clone(), spot()); } return out; }
  if (e.def.card) { const Z = V().copy(U).addScaledVector(R, -.32).normalize(); frame(F, Z, (out.r = spot()).q); out.r.p.copy(C).addScaledVector(U, -.056).addScaledVector(R, .022).addScaledVector(F, palm + .001); out.r.bend.set(CARD); return out; }      // a photo: the hand flat behind its lower half, the thumb over the edge
  const two = heavy || big > .42 && mid > .2;
  if (!two && mid < .125) {                                           // bottles, tins, tools, sausages: a fist from the side
    const ax = big > mid * 1.25 ? AX[long] : AX[['x', 'y', 'z'].sort((i, j) => Math.abs(AX[j].dot(U)) - Math.abs(AX[i].dot(U)))[0]], N = d.copy(R).addScaledVector(F, -.55).addScaledVector(U, .15).clone(); n.copy(N).addScaledVector(ax, -N.dot(ax)).normalize(); const r = clamp(Math.abs(n.x) * S.x / 2 + Math.abs(n.y) * S.y / 2 + Math.abs(n.z) * S.z / 2, .008, .075) * (dims.filter(v => Math.abs(v - mid) < .02).length > 1 ? .92 : .85); out.r = around(C.clone().addScaledVector(ax, -big * (big > .3 ? .12 : .04) * Math.sign(ax.dot(U) || 1)), ax, r, N, F, spot()); return out;
  }
  const plate = (small < .1 || small < .13 && mid > .3) && Math.abs(AX[thin].dot(R)) < .7; if (plate) R.addScaledVector(AX[thin], -R.dot(AX[thin])).normalize();
  const side = s => { let g = null; if (plate) { const k = Math.abs(big - mid) < .05 && (e.def.round || /^cyl/.test(P?.opt.hull)) ? big / 2 : Math.min(...[0, 1, 2].map(i => { const v = Math.abs(R.getComponent(i)); return v > .02 ? S.getComponent(i) / 2 / v : 9; })); g = { p: C.clone().addScaledVector(R, s * k), n: R.clone().multiplyScalar(s) }; } else for (const o of [0, .035, -.04]) { const h = hitMesh(e, C.clone().addScaledVector(R, s * 2).addScaledVector(U, (plate ? 0 : -Math.min(.12, S.y * .18)) + o), R.clone().multiplyScalar(-s), 4); if (h && (!g || h.p.dot(R) * s > g.p.dot(R) * s + .02)) g = h; } g ||= { p: C.clone().addScaledVector(R, s * .2), n: R.clone().multiplyScalar(s) }; if (g.n.dot(R) * s < 0) g.n.negate();
    if (plate) { const ax = d.crossVectors(AX[thin], n.copy(R).multiplyScalar(s)).normalize().clone(); return around(g.p.addScaledVector(R, -s * .028), ax, clamp(small / 2, .01, .03), R.clone().multiplyScalar(s), F, spot()); }        // rims and planks: fingers behind, thumb in front
    const N = g.n.clone().addScaledVector(R, s * .8).normalize(); return flatOn(g.p, N, d.copy(F).addScaledVector(U, .3).clone(), spot(), clamp(mid * .45, .07, .3)); };
  if (!two) { const N = d.copy(R).addScaledVector(U, -.75).addScaledVector(F, -.4).normalize().clone(), g = small < .1 ? null : hitMesh(e, C.clone().addScaledVector(N, 2), N.clone().negate(), 4); out.r = g ? flatOn(g.p, g.n.dot(N) < .5 ? N : g.n, d.copy(F).addScaledVector(U, .6).clone(), spot(), clamp(mid * .5, .05, .16)) : side(1); return out; }
  out.r = side(1); out.l = side(-1); return out;
}

/* ================================ one player's pair ================================ */
const bendOf = (...v) => Float32Array.from(v), fist = f => wrap(f);
const CARD = bendOf(.12, .1, .06, .1, .1, .06, .1, .12, .08, .12, .16, .1, .95, .5, .35, 0);
const RELAX = bendOf(.35, .4, .3, .4, .45, .35, .5, .5, .4, .55, .55, .4, .25, .2, .2, .05), OPEN = bendOf(.02, .12, .1, .0, .1, .1, .03, .12, .1, .08, .16, .12, 0, .05, .05, .2), HOOK = bendOf(.5, .95, .7, .5, 1, .75, .55, 1, .75, .6, 1, .75, .6, .4, .3, .05), CUFFED = bendOf(.16, .22, .16, .18, .24, .18, .2, .28, .2, .26, .32, .22, .1, .12, .12, .07), FLAT = bendOf(-.12, .05, .04, -.12, .05, .04, -.1, .05, .04, -.08, .06, .05, .05, .05, .05, .13);
const made = () => ({ key: '', k: 1, T: .2, p: V(0, -.4, .3), q: Q(), bend: new Float32Array(RELAX), fp: V(), fq: Q(), fb: new Float32Array(16), kick: V(), kv: V(), wp: V(), wq: Q(), mode: 'rest', f: 0 });
const pairs = new Map(), pairOf = p => { let r = pairs.get(p.id); if (!r) pairs.set(p.id, r = { r: made(), l: made(), grips: null, item: 0, tug: null, bob: 0, gear: null, gearT: 9, look: V() }); return r; };
const goal = { p: V(), q: Q(), bend: new Float32Array(16), world: false, key: '', T: .2, mode: '', f: 0 }, FQ = Q(), FP = V();
const rest = (s, p, W) => {                                           // s = -1 right hand (x is to the left), 1 left
  const run = Math.hypot(p.vel.x, p.vel.z), low = p.seat ? .1 : input.owner && p === G.me ? .2 : 0, sw = Math.sin(W.bob + (s > 0 ? PI : 0)), k = clamp(run / 6) * (p.grounded ? 1 : .3); goal.world = false; goal.key = 'rest'; goal.mode = 'rest'; goal.T = .3; goal.f = 0; goal.bend.set(RELAX);
  goal.p.set(s * (.245 - k * .03), -.3 - low - (p.duck || 0) * .04 + Math.abs(sw) * .012 * k + Math.sin(G.time * 1.4 + s) * .003 + (p.grounded ? 0 : .06), .4 + sw * .05 * k); q.setFromAxisAngle(x.set(0, 0, 1), s * -.75); goal.q.setFromAxisAngle(y.set(1, 0, 0), -.42 + sw * .16 * k).premultiply(q2.setFromAxisAngle(z.set(0, 1, 0), s * -.28)).multiply(q);
};
// the arm lies across the chest: fingers to the right (-x), the back of the hand up and to the face
const WATCH = { f: V(-1, .06, .12).normalize(), p: V(-.06, -.125, .285), q: (() => { const f = V(-1, .06, .12).normalize(), up = V(0, .62, -.78), r = V().crossVectors(up, f).normalize(); up.crossVectors(f, r); return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(r, up, f)); })() };
const stick = (e, S) => { goal.world = true; e.mesh.updateWorldMatrix(true, false); goal.p.copy(S.p).applyMatrix4(e.mesh.matrixWorld); e.mesh.getWorldQuaternion(q); goal.q.copy(q).multiply(S.q); goal.bend.set(S.bend); };
const away = V(), rootOf = e => { let o = e; while (o?.mount) o = get(o.mount.to); return o; };
// A glove holds on to one spot of the rim and goes all the way round with it. Where the wheel turns further than an arm can (a bus), it lets go and takes hold again further back, one hand at a time.
const ARM = 1.95; function rimSpot(e, s, W, base, turn) {
  const R = W.rim?.e === e.id ? W.rim : W.rim = { e: e.id, n: 0, t: -9, [-1]: null, 1: null }; let an = R[s] ?? base; const off = an + turn - base, busy = G.time - R.t < .2 && G.time >= R.t, take = to => { R[s] = an = to; R.n++; R.t = G.time; R['n' + s] = R.n; };
  if (Math.abs(off) > ARM && (!busy || Math.abs(off) > ARM + .7)) take(base - Math.sign(off) * ARM * .55 - turn); else if (!busy && R[s] !== null && Math.abs(turn) < .06) { take(base); R[s] = null; } R.on = R['n' + s] || 0; return an;
}
function wheelAt(e, s, W) {
  const u = e.ui?.steer, helm = G.helm ? G.helm.grip(e) : G.cars?.[e.state.body]?.helm; if (!u || !helm) return false; const turn = u.rotation.z - (e.ui.steer0 || 0), yoke = helm.kind === 'yoke' || helm.kind === 'tiller', base = s < 0 ? (yoke ? 0 : .42) : PI - (yoke ? 0 : .42), an = yoke ? base : rimSpot(e, s, W, base, turn), again = yoke ? 0 : W.rim.on, r = helm.r * (helm.kind === 'tiller' ? 1.07 : 1); u.updateWorldMatrix(true, false);
  if (helm.kind === 'stick') { if (s < 0) return false; a.set(0, helm.r, 0).applyMatrix4(u.matrixWorld); d.set(0, 1, 0).transformDirection(u.matrixWorld); const N = n.set(.6, 0, .8).transformDirection(u.matrixWorld).clone(), D = d.clone(), A = a.clone(); around(A, D, .02, N, away, goal); goal.world = true; goal.key = 'stick'; goal.T = .32; goal.mode = 'wheel'; return true; }      // a wrench on the column
  b.set(Math.cos(an), Math.sin(an), 0); if (helm.kind === 'tiller') { a.set(Math.sign(b.x) * r, -.02, .03); d.set(1, 0, 0); n.set(0, .7, .7); } else { a.copy(b).multiplyScalar(r); d.set(-b.y, b.x, 0); n.copy(b).multiplyScalar(.55); n.z = .85; }
  a.applyMatrix4(u.matrixWorld); d.transformDirection(u.matrixWorld); const N = n.transformDirection(u.matrixWorld).clone(), D = d.clone(), A = a.clone(); around(A, D, .014, N, away, goal); goal.world = true; goal.key = 'wheel' + again; goal.T = again ? .17 : .32; goal.mode = 'wheel'; return true;
}
function gearAt(e) { const g = e.ui?.gear; if (!g?.visible) return false; g.updateWorldMatrix(true, true); const box = e.ui.knob ||= (() => { const t = new T.Box3(), o = new T.Box3(); inv4.copy(g.matrixWorld).invert(); g.traverse(k => { if (k.geometry) { k.geometry.computeBoundingBox(); o.union(t.copy(k.geometry.boundingBox).applyMatrix4(m4.multiplyMatrices(inv4, k.matrixWorld))); } }); return V((o.min.x + o.max.x) / 2, o.max.y - .02, (o.min.z + o.max.z) / 2); })(); a.copy(box).applyMatrix4(g.matrixWorld); e.mesh.getWorldQuaternion(q); n.set(0, 1, -.35).applyQuaternion(q); flatOn(a.clone(), n.clone(), away, goal, .03); goal.world = true; goal.key = 'gear'; goal.T = .16; goal.mode = 'wheel'; return true; }
const probe = (from, dir, far, skip) => ray(from, dir, far, LAYER.CAR | LAYER.ITEM | LAYER.PART | LAYER.GROUND | LAYER.MOB, skip);

function aim(p, W, s) {                                               // what this hand wants right now -> goal
  const R = s < 0, me = p === G.me, held = get(p.held) || G.gunseat?.of(p), g = p.tug, L = me ? p.look : null; rest(s, p, W); away.copy(p.dir);
  const seat = p.seat && get(p.seat.to), helm = seat?.ui?.steer && p.seat.i === 0;
  if (p.seat && G.beyond?.bound?.(p)) { G.beyond.rest(s, goal.p, goal.q); goal.bend.set(CUFFED); goal.world = true; goal.key = goal.mode = 'cuff'; goal.T = 1.1; return; }      // the last machine has them
  if (!R && p.watch && !p.dead) { goal.p.copy(WATCH.p).addScaledVector(WATCH.f, -.07 - (L0?.boxAt ?? -.07)); goal.q.copy(WATCH.q); goal.bend.set(RELAX); goal.key = goal.mode = 'watch'; goal.T = .32; return; }      // watch.js: the back of the left hand before the eyes
  const Z = me && !p.dead && G.reach; if (Z && Z.s === s && Math.abs(G.time - Z.t) < .12 && (!held || !R)) { if (Z.in?.mesh) { Z.in.mesh.updateWorldMatrix(true, false); if (Z.l) Z.in.mesh.localToWorld(Z.p.copy(Z.l)); else Z.l = Z.in.mesh.worldToLocal(Z.p.clone()); } flatOn(a.copy(Z.p).clone(), Z.n.clone().normalize(), d.set(0, 1, 0).addScaledVector(p.dir, .3).clone(), goal, .05); goal.bend.set(HOOK); goal.world = true; goal.key = Z.key; goal.T = .16; goal.mode = 'reach'; return; }      // a mirror, a crank, the belt: whoever moves it says where the hand is
  const Y = me && !p.dead && G.torch; if (Y && Math.abs(G.time - Y.t) < .12) { if (!R) return; around(Y.at, Y.ax, Y.r, n.set(1, .1, .35).applyQuaternion(p.camq).clone(), away, goal); goal.world = true; goal.key = 'torch'; goal.T = .2; goal.mode = 'hold'; goal.f = 0; return; }      // welding.js: the torch in the right hand, the other one stays down
  if (p.dead) return; const J = W.jab, jt = J ? (G.time - J.t) / .3 : 9; if (jt < 1.6 && !held) {          // fists: one goes out, the other stays up by the chin
    const out = J.s === s ? Math.sin(clamp(jt) * PI) : 0; goal.p.set(s * lerp(.15, .02, out), lerp(-.2, -.075, out), lerp(.36, .82, out)); goal.q.setFromAxisAngle(x.set(0, 0, 1), s * -lerp(.9, .15, out)); q2.setFromAxisAngle(y.set(1, 0, 0), -.18); goal.q.multiply(q2); goal.bend.set(wrap(.012)); goal.key = 'fist'; goal.T = .07; goal.mode = 'fist'; return; }
  if (g && !g.root.gone) {
    const t = W.tug; if (t) { const f = g.f || 0; goal.f = f / MIGHT; if (R || (t.two && f > 400) || t.both) { if (!R) t.both = true; const S = R ? t.r : t.l; if (S) { stick(t.root, S); goal.key = 'tug' + g.e.id; goal.T = .11; goal.mode = 'tug'; return; } } }
  }
  const N = held && !held.gone && held.rl && G.reloads.hand(held, s, gripOf); if (N) {      // loading it: the magazine, the bolt, or down at the belt for a new one
    if (N.pocket) { goal.p.set(s * .27, -.60, .24); goal.q.setFromAxisAngle(y.set(1, 0, 0), .5); goal.bend.set(RELAX); goal.world = false; } else { goal.world = true; N.o.updateWorldMatrix(true, false); goal.p.copy(N.spot.p); goal.p.y += N.lift; goal.p.applyMatrix4(N.o.matrixWorld); N.o.getWorldQuaternion(q); goal.q.copy(q).multiply(N.spot.q); goal.bend.set(N.spot.bend); } goal.key = N.key; goal.T = N.T; goal.mode = 'hold'; goal.f = 0; return; }
  if (held && !held.gone && W.grips) { const S = R ? W.grips.r : W.grips.l; if (S) { stick(held, S); if (!R && held.rl && held.kind === 'pumpgun') goal.p.add(b.set(0, 0, held.sl || 0).applyQuaternion(held.mesh.getWorldQuaternion(q))); goal.key = 'hold' + held.id + W.fitN; goal.T = W.refit ? .22 : .15; goal.mode = 'hold'; goal.f = clamp((held.def.mass - 12) / 48); return; } }
  if (seat?.def.bars && p.seat.i === 0) { seat.def.bars(seat, s, a, d); const A = a.clone(), D = d.clone(); around(A, D, .0175, n.set(0, .8, -.45).applyQuaternion(seat.mesh.quaternion).clone(), away, goal); goal.world = true; goal.key = 'bars'; goal.T = .3; goal.mode = 'hold'; goal.f = 0; return; }
  if (helm) { if (R && W.gearT < .5 && !held && gearAt(seat)) return; if (!(R && held) && wheelAt(seat, s, W)) return; }
  const shove = !seat && L?.e && (L.e.rt?.push?.has?.(p.id) || rootOf(L.e)?.rt?.push?.has?.(p.id)); if (shove || W.lean > .2) {
    const r = x.crossVectors(G.camera.up, p.dir).setY(0).normalize().clone(); a.copy(p.eye).addScaledVector(r, s * .2); a.y -= .22; b.copy(p.dir).setY(Math.min(p.dir.y, -.02)).normalize(); const h = ray(a, b, 1.35, LAYER.CAR | LAYER.PART); if (h) { flatOn(h.p, h.n, d.set(0, 1, 0).addScaledVector(p.dir, .25).clone(), goal); goal.bend.set(FLAT); goal.world = true; goal.key = 'push'; goal.T = .16; goal.mode = 'push'; goal.f = .6; return; }
  }
  if (R && me && !held && !input.owner && L?.p && L.e && !p.seat) {                 // the open hand comes up towards what it could take: palm for light things, hook for heavy ones
    const light = canGrab(L.e), hook = !light && canTug(L.e); if (light || hook) { b.copy(L.p).sub(p.eye).applyQuaternion(q.copy(FQ).invert()); const far = b.length(); b.x -= .05; b.y -= .06; b.setLength(clamp(far - .13, .2, .95)); goal.p.lerp(b, light ? .6 : .42); q2.setFromAxisAngle(x.set(0, 0, 1), light ? .95 : .35); goal.q.setFromAxisAngle(y.set(1, 0, 0), light ? -.3 : -.15).multiply(q2); goal.bend.set(light ? OPEN : HOOK); goal.key = light ? 'reach' : 'hook'; goal.mode = 'reach'; goal.T = .2; } }
}
const ease = k => 1 - (1 - k) ** 3;
function settle(H, p, W, s, dt) {
  aim(p, W, s); if (H.key !== goal.key) { H.fp.copy(H.p); H.fq.copy(H.q); H.fb.set(H.bend); H.key = goal.key; H.k = 0; H.T = goal.T; } H.k = Math.min(1, H.k + dt / H.T); H.mode = goal.mode; H.f = goal.f;
  if (goal.world) { goal.p.sub(FP).applyQuaternion(q.copy(FQ).invert()); goal.q.premultiply(q); } const k = ease(H.k), soft = goal.world ? 1 : 1 - Math.exp(-14 * dt);       // H.p, H.q live in look space, so turning your head never leaves them behind
  a.lerpVectors(H.fp, goal.p, k); q2.copy(H.fq).slerp(goal.q, k); if (H.k < 1 || goal.world) { H.p.copy(a); H.q.copy(q2); } else { H.p.lerp(a, soft); H.q.slerp(q2, soft); }
  const open = goal.mode === 'hold' || goal.mode === 'tug' ? Math.sin(Math.min(1, H.k * 1.1) * PI) * .8 : 0; for (let i = 0; i < 16; i++) { const v = lerp(goal.bend[i], OPEN[i], open); H.bend[i] = H.k < 1 ? lerp(H.fb[i], v, smooth(0, .7, H.k)) : damp(H.bend[i], v, 18, dt); }
  H.kv.addScaledVector(H.kick, -190 * dt).multiplyScalar(Math.exp(-13 * dt)); H.kick.addScaledVector(H.kv, dt);
  H.wp.copy(H.p).add(H.kick); if (goal.mode === 'tug' && H.k > .5) { const t = smooth(.55, 1, H.f) * .0052 + smooth(.2, .7, H.f) * .0008; H.wp.x += Math.sin(G.time * 71 + s) * t; H.wp.y += Math.sin(G.time * 83 + s * 2) * t; q2.setFromAxisAngle(x.set(0, 0, 1), Math.sin(G.time * 64 + s) * t * 7); H.wq.copy(FQ).multiply(q2).multiply(H.q); } else { if (goal.mode === 'hold' && goal.f > 0) H.wp.y += Math.sin(G.time * 37 + s) * .0012 * goal.f; H.wq.copy(FQ).multiply(H.q); }
  H.wp.applyQuaternion(FQ).add(FP);
}
/* grips are worked out the moment something is taken, and again if it is turned round in the hands */
function update(p, dt) {
  const W = pairOf(p), e = get(p.held) || G.gunseat?.of(p), g = p.tug; FQ.copy(p.camq || q.identity()).multiply(HALFTURN); FP.copy(p.eye); W.bob += Math.hypot(p.vel.x, p.vel.z) * dt * 2.1 * (p.grounded ? 1 : .2);
  if (e && e.mesh) { const turned = W.grips && W.item === e.id && !e.mount && W.grips.rel.angleTo(p.grip.q) > (e.def.cap ? .7 : .45) && !p.swing && !p.wind; if (W.item !== e.id || turned || W.onto !== !!e.mount) { W.onto = !!e.mount; W.refit = W.item === e.id; if (!W.refit) boxes.delete(e); W.item = e.id; W.fitN = (W.fitN || 0) + 1; W.grips = fit(e, e.mount ? q2.identity() : p.grip.q); } } else { W.item = 0; W.grips = null; }
  if (g && W.tug?.of !== g) { const t = W.tug = { of: g, root: g.root, both: false, two: false }, o = g.root.mesh; o.updateWorldMatrix(true, false); const at = V(...g.at).applyMatrix4(o.matrixWorld), nn = (p.look?.n && p.look.e === g.e ? p.look.n : d.copy(p.dir).negate()).clone().normalize(); if (nn.dot(p.dir) > 0) nn.negate(); inv4.copy(o.matrixWorld).invert(); o.getWorldQuaternion(q2).invert(); const put = (P, N) => { const S = spot(); flatOn(P, N, d.set(0, 1, 0).addScaledVector(p.dir, .5).addScaledVector(N, -.1).clone(), S); S.bend.set(HOOK); S.p.applyMatrix4(inv4); S.q.premultiply(q2); return S; }; t.r = put(at, nn); const l = x.crossVectors(G.camera.up, p.dir).normalize().clone(), to = at.clone().addScaledVector(l, .17).sub(p.eye), far = to.length(), h = ray(p.eye, to.normalize(), far + .25); if (h && rootOf(h.e) === g.root) { t.l = put(h.p, h.n); t.two = true; } W.pull = 0; }
  else if (g) { if (W.tug.root !== g.root && !g.root.gone) { const o = g.root.mesh, w = W.tug.root.mesh; m4.copy(o.matrixWorld).invert().multiply(w.matrixWorld); o.getWorldQuaternion(q2).invert(); w.getWorldQuaternion(q); q2.multiply(q); for (const S of [W.tug.r, W.tug.l]) if (S) { S.p.applyMatrix4(m4); S.q.premultiply(q2); } W.tug.root = g.root; } W.pull = g.f || 0; }
  else if (W.tug) { if (W.pull > 900 && !W.tug.gave) slip(W, W.pull); W.tug = null; }
  const seat = p.seat && get(p.seat.to); if (seat) { if (W.gear !== null && W.gear !== seat.state.gear) W.gearT = 0; W.gear = seat.state.gear ?? null; } else W.gear = null; W.gearT += dt;
  settle(W.r, p, W, -1, dt); settle(W.l, p, W, 1, dt); const o = p.handPose ||= { r: { p: W.r.wp, q: W.r.wq, mode: 'rest', f: 0, bend: W.r.bend }, l: { p: W.l.wp, q: W.l.wq, mode: 'rest', f: 0, bend: W.l.bend } }; o.r.mode = W.r.mode; o.r.f = W.r.f; o.l.mode = W.l.mode; o.l.f = W.l.f; return W;
}
const slip = (W, f) => { for (const H of [W.r, W.l]) if (H.mode === 'tug') { H.kv.set((Math.random() - .5) * 1.5, 1.4 + f / 1700, -2 - f / 620); } G.sfx.play('gloveSlip', G.me.eye, .5); };
on('tear', part => { for (const p of G.players.values()) if (p.tug?.e === part) { const W = pairs.get(p.id); if (W) for (const H of [W.r, W.l]) if (H.mode === 'tug') H.kv.set(0, .8, -1.6); } });
on('jab', (p, s) => { const W = pairOf(p); W.jab = { s, t: G.time }; }); on('recoil', (p, k) => { const W = pairs.get(p.id); if (W) for (const H of [W.r, W.l]) if (H.mode === 'hold') H.kv.set((Math.random() - .5) * k * 4, k * 9, -k * 16); });
on('leave', p => pairs.delete(p.id)); on('throw', p => { const W = pairs.get(p?.id); if (W) for (const H of [W.r, W.l]) if (H.mode === 'hold') H.kv.set(0, .6, 3.2); });

/* ================================ what can be taken: a warm outline, thin for what must be tugged ================================ */
const rim = new T.MeshBasicMaterial({ color: '#ffe2a0', side: T.BackSide, transparent: true, depthWrite: false, toneMapped: false }); rim.onBeforeCompile = s => { s.uniforms.uFat = rim.userData.fat; s.vertexShader = 'uniform float uFat;\n' + s.vertexShader.replace('#include <project_vertex>', 'vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.); vec3 nv = normalize(normalMatrix * normal); mvPosition.xyz += nv * uFat * (.35 - mvPosition.z); gl_Position = projectionMatrix * mvPosition;'); }; rim.userData.fat = { value: .004 };
on('ready', () => G.rehearse?.(new T.Mesh(new T.PlaneGeometry(.01, .01), rim)));
const halo = { e: null, list: [], k: 0 };
function outline(e, light, dt, only) {                                  // only: just this bit of it
  if (halo.e !== e || halo.only !== only) { halo.only = only; for (const m of halo.list) m.removeFromParent(); halo.list.length = 0; halo.e = e; halo.k = 0; if (e) { const take = o => { if (o.userData.ent !== undefined && o !== e.mesh) return; if (o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && o.visible && !o.userData.ghost && !o.material.transparent && o.geometry.attributes.normal) { const m = new T.Mesh(o.geometry, rim); m.userData.ghost = true; m.raycast = () => {}; m.renderOrder = 2; halo.list.push([o, m]); } for (const c of o.children) take(c); }; take(only || e.mesh); halo.list = halo.list.slice(0, 8).map(([o, m]) => (o.add(m), m)); } }
  if (!e) return; halo.k = Math.min(1, halo.k + dt * 8); rim.opacity = halo.k * (light ? .95 : .5); rim.color.set(light ? '#ffe2a0' : '#ff9c5a'); rim.userData.fat.value = (light ? .0042 : .0028) * (1 + Math.sin(G.time * 5) * .15);
}

let R0, L0, worn = -1, plain = null; const el = V(), SKIN = new T.Color(TONE), CLOTH = .12;
// the little screen (art/wristbox.js) sits where this arm is free: above a watch somebody wears already
function strapOn(who, g) {
  const P = g.attributes.hpos.array, L = g.attributes.limb.array, I = g.index.array, arm = i => L[i * 4 + 2] < 2.5; let z = -.086; let near = .021; for (let i = 0; i < L.length / 4; i++) if (L[i * 4 + 2] > 5.5) { z = Math.min(z, P[i * 3 + 2] - .034); near = 0; }
  const o = wristbox('o' + who, to => slices(P, I, arm, 2, z + to).map(p => [p[0], p[1]]), { most: 1.06, near }); o.quaternion.setFromRotationMatrix(m4.makeBasis(V(0, 0, 1), V(1, 0, 0), V(0, 1, 0))); o.position.set(o.userData.mid, 0, z + .052 + o.userData.at); L0.box?.removeFromParent(); L0.bones[WRIST].add(L0.box = o); L0.boxAt = z + o.userData.at;
}
function wear() {                                                      // your own hands have the skin, the build and the sleeve of the character you chose. Until those are cut out (ownlimbs.js) the old pair has to do, in the right colours
  const who = CAST[G.who] ? G.who : 0; if (who === worn || !R0) return; worn = who; ownArms(who).then(o => { if (worn !== who) return; o.use(); for (const [H, g] of [[R0, o.r], [L0, o.l]]) { H.mesh.geometry = g; H.mesh.material = o.mat; H.long = o.len; } strapOn(who, o.l); }, e => { if (!ownArms.said) console.warn('own arms', e?.message || e); ownArms.said = true; });
  if (R0.mesh.geometry !== plain[0]) return; const { tone, shirt } = CAST[who]; for (const { mesh } of [R0, L0]) { const a = mesh.geometry.attributes.color, b = mesh.userData.base ||= a.array.slice(); for (let i = 0; i < b.length; i += 3) { const cloth = b[i] < .2, c = cloth ? shirt : tone; for (let k = 0; k < 3; k++) { const l = 'rgb'[k]; a.array[i + k] = cloth ? .012 + c[l] * b[i] / CLOTH : b[i + k] * c[l] / SKIN[l] * .68; } } a.needsUpdate = true; }
}
system({ name: 'handview', order: 72,
  init() { R0 = glove(1); L0 = glove(-1); plain = [R0.mesh.geometry, L0.mesh.geometry]; G.scene.add(R0.mesh, L0.mesh); (G.ownHands ||= []).push(R0.mesh, L0.mesh); wear(); },
  frame(dt) {
    const p = G.me; if (!p?.camq) return; if (G.chase) update(p, dt); for (const o of G.players.values()) if (o !== p && !o.dead && o.camq && o.eye) update(o, dt); const show = !p.dead && !G.view && !G.noHands && !G.chase && !G.scoped; R0.mesh.visible = L0.mesh.visible = show; if (G.who !== worn) wear(); if (!show) { outline(null, 0, dt); return; }
    const W = update(p, dt); for (const [H, M, s] of [[W.r, R0, -1], [W.l, L0, 1]]) { s > 0 && W.grips?.gun && H.mode === 'hold' ? el.set(.2, H.p.y - .3, H.p.z - .3) : el.set(s * (.3 + Math.max(0, H.p.x * s - .3) * .5), -.56 - Math.max(0, H.p.z - .6) * .12, H.p.z * .32 - .06); el.applyQuaternion(FQ).add(FP); if (s > 0) { H.wk = damp(H.wk || 0, H.mode === 'watch' ? 1 : 0, 11, dt); if (H.wk > .002) el.lerp(d.set(0, -.05, -.42).applyQuaternion(H.wq).add(H.wp), H.wk); if (M.box) M.box.visible = H.mode !== 'cuff'; } if (H.mode === 'cuff') el.lerp(d.set(s * .03, -.02, -.8).applyQuaternion(H.wq).add(H.wp), smooth(0, .8, H.k)); M.set(H.wp, H.wq, H.bend, el, 1.08); }
    const L = p.look?.e, free = L && !p.held && !p.tug && !input.owner && p.look.d < 2.8, light = free && canGrab(L), bit = L && !input.owner && !p.held && p.look.d < 2.8 && (G.wound?.(L, p.look, p) ? L.mesh.getObjectByName('winder') : p.look.zone === 'gearcover' ? L.ui?.cover : null); if (bit) return outline(L, true, dt, bit); outline(light || (free && canTug(L) && !L.def.parts) ? L : null, light, dt);
  } });
on('ready', () => { if (R0) for (const m of coatsToTry()) { const o = new T.SkinnedMesh(R0.mesh.geometry, m); o.bind(R0.mesh.skeleton, new T.Matrix4()); G.rehearse?.(o); } });
G.hands = { pairs, fit, boxOf, get own() { return [R0, L0]; } };
