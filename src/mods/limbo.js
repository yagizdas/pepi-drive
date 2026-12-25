// Limbo: the seam inside the road. A dead player may walk the last fifteen metres to the light, one muscle at a time. A fall costs three metres at most.
// First the walk itself: a small Rapier world of its own, fixed step, no chance anywhere, so the same fingers give the same walk.
import R from '@dimforge/rapier3d-compat';
import { makeLimbo, KEYS } from '../art/limbo.js';
import { G, system, on, emit } from '../core.js';
import { input } from '../input.js';

const { sin, cos, abs, min, max, atan2, floor } = Math, clamp = (v, a = 0, b = 1) => min(b, max(a, v));
export const START = 15, GOAL = 30, TICK = 1 / 60, SUB = 4;
export const BODY = { thigh: .42, shin: .40, foot: .075, hip: .895, torso: .50, arm: .46 };
/* Each leg has two straps. fold: knee up, thigh forward. push: leg straight, thigh back, heel off the ground.
   h = where the thigh should be (radians, + is forward). Let go of both and the leg slowly comes home under the body. */
export const TUNE = {
  up: 3.4, upTo: .72, back: 2.4, backTo: -.25, home: .9, soft: .12, mix: .2, knee: 1.05, kneeRate: 9, toe: 45,
  hip: [900, 60, 210], kneeM: [900, 45, 230], ankle: [420, 26, 95], neck: [50, 4, 20], arm: [7, 1.1, 9],
  lean: .03, help: .75, helpD: .09, ankP: 900, ankD: 200, one: 1.25, grip: 1.15, lump: .3, fore: .045, push: 6,
  hold: 900, holdD: 200, holdMax: 200, holdTo: 12, holdMin: .9, right: 60,      // a kind hand for the first metres: pushes back only when the weight has left the feet, and has faded to holdMin at holdTo
};
// Things trodden into the floor, learnt by heart after a while: [where, how high]. They are why shuffling is not walking.
export const LUMPS = [[4.2, .025], [7.5, .028], [10.4, .035], [13.6, .032], [16.4, .038], [19.6, .035], [22.4, .042], [25.0, .038], [27.4, .045]];
const LR = .16, half = h => Math.sqrt(LR * LR - (LR - h) ** 2), floorAt = (z, k = 1) => { let y = 0; for (const [a, h0] of LUMPS) { const h = h0 * k, d = abs(z - a); if (d < LR) y = max(y, h - LR + Math.sqrt(LR * LR - d * d)); } return y; };
const COM = { torso: 22, head: 3, thigh: 6.5, shin: 3.4, foot: 1.6, arm: 2.2 };
// slow breaths of dust from the light: newtons on the chest at place z and time t. They can be seen coming.
export const GUST = { every: 46, speed: 3.6, wide: 2.4, from: 6 };
export function wind(z, t) { const u = (((t * GUST.speed + z) / GUST.every) % 1 + 1) % 1 * GUST.every, d = (u - 30) / GUST.wide; return abs(d) < 1 ? (1 - d * d) ** 2 * clamp((z - GUST.from) / 10) : 0; }

export function makeWalk(over = {}) {
  const K = { ...TUNE, ...over }, W = new R.World({ x: 0, y: -9.81, z: 0 }), J = R.JointData, G1 = (1 << 16) | 2, G2 = (2 << 16) | 1; W.timestep = TICK / SUB; W.numSolverIterations = 8;
  const parts = {}, joints = {}, B = BODY, H = B.hip, T = B.torso;
  const Z0 = K.at || 0, part = (n, z, y, m, shapes) => { const b = W.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(0, y, z + Z0).setLinearDamping(0).setAngularDamping(.05).setCanSleep(false)); b.setEnabledTranslations(false, true, true, true); for (const d of shapes) W.createCollider(d.setMass(m / shapes.length).setCollisionGroups(G1).setFriction(n[0] === 'f' ? K.grip : .7).setRestitution(0), b); return parts[n] = b; };      // (a body with locked rotations gets no friction in this Rapier, so the hinges keep it flat)
  const hinge = (n, a, b, p, q, [k, d, f], lo, hi) => { const j = W.createImpulseJoint(J.revolute({ x: 0, y: p[0], z: p[1] }, { x: 0, y: q[0], z: q[1] }, { x: 1, y: 0, z: 0 }), parts[a], parts[b], true); j.setContactsEnabled(false); j.setLimits(lo, hi); j.configureMotorModel(R.MotorModel.ForceBased); j.setMotorMaxForce(f); j.configureMotorPosition(0, k, d); return joints[n] = { j, k, d, f }; };
  const cap = (l, r) => R.ColliderDesc.capsule(l / 2 - r, r);
  W.createCollider(R.ColliderDesc.cuboid(.8, .25, 30).setTranslation(0, -.25, 18).setFriction(K.grip).setCollisionGroups(G2));
  for (const [z, h0] of LUMPS) { const h = h0 * K.lump; if (h > .001) W.createCollider(R.ColliderDesc.cylinder(.8, LR).setRotation({ x: 0, y: 0, z: Math.SQRT1_2, w: Math.SQRT1_2 }).setTranslation(0, h - LR, z).setFriction(K.grip).setCollisionGroups(G2)); }
  part('torso', 0, H + T / 2, COM.torso, [cap(T, .12)]); part('head', 0, H + T + .15, COM.head, [R.ColliderDesc.ball(.12)]);
  for (const s of 'LR') {
    part('thigh' + s, 0, H - B.thigh / 2, COM.thigh, [cap(B.thigh, .07)]); part('shin' + s, 0, H - B.thigh - B.shin / 2, COM.shin, [cap(B.shin, .055)]);
    part('foot' + s, K.fore, B.foot / 2, COM.foot, [R.ColliderDesc.cuboid(.055, B.foot / 2, .145)]); part('arm' + s, 0, H + .44 - B.arm / 2, COM.arm, [cap(B.arm, .045)]);
    hinge('hip' + s, 'torso', 'thigh' + s, [-T / 2, 0], [B.thigh / 2, 0], K.hip, -1.7, 1.1); hinge('knee' + s, 'thigh' + s, 'shin' + s, [-B.thigh / 2, 0], [B.shin / 2, 0], K.kneeM, -.02, 2.3); hinge('ankle' + s, 'shin' + s, 'foot' + s, [-B.shin / 2, 0], [B.foot / 2, -K.fore], K.ankle, -.7, .8);
    hinge('shoulder' + s, 'torso', 'arm' + s, [.44 - T / 2, 0], [B.arm / 2, 0], K.arm, -2.8, 1.2);
  }
  hinge('neck', 'torso', 'head', [T / 2, 0], [-.15, 0], K.neck, -.6, .6);
  const ang = b => { const q = b.rotation(); return 2 * atan2(q.x, q.w); }, names = Object.keys(parts), F = { x: 0, y: 0, z: 0 }, TQ = { x: 0, y: 0, z: 0 };
  const aim = (n, to) => { const o = joints[n]; o.j.configureMotorPosition(to, o.k, o.d); }, force = (n, tau, d) => { const o = joints[n]; o.j.configureMotorPosition(o.now + tau / o.k, o.k, d ?? o.d); };      // force: the motor as a plain muscle
  const M = { parts, joints, names, K, t: 0, n: 0, z: Z0, far: Z0, fell: 0, pitch: 0, hipY: H, com: 0, vel: 0, limp: false, won: false, wind: 0, leg: { L: { h: 0, k: .2, down: 1, hit: 0, fold: 0, push: 0 }, R: { h: 0, k: .2, down: 1, hit: 0, fold: 0, push: 0 } } };
  // i = { Lf, Lp, Rf, Rp }: fold and push of the left and the right leg, 0 or 1
  M.step = i => {
    let c = 0, cv = 0, ms = 0; for (const n of names) { const b = parts[n], q = b.mass(); c += b.translation().z * q; cv += b.linvel().z * q; ms += q; } c /= ms; cv /= ms; M.com = c; M.vel = cv;
    const pitch = ang(parts.torso), spin = parts.torso.angvel().x; M.wind = wind(parts.torso.translation().z, M.t); F.z = -M.wind * K.push; parts.torso.resetForces(false); parts.torso.resetTorques(false);
    const kind = M.limp ? 0 : max(K.holdMin, clamp(1 - M.z / K.holdTo)); if (kind) { const a = parts.footL.translation().z, b = parts.footR.translation().z, lo = min(a, b) - .06, hi = max(a, b) + .1, e = c > hi ? c - hi : c < lo ? c - lo : 0; if (e) F.z -= kind * clamp(K.hold * e + K.holdD * (cv * e > 0 ? cv : 0), -K.holdMax, K.holdMax); TQ.x = -kind * clamp(K.right * pitch + K.right * .15 * spin, -40, 40); parts.torso.addTorque(TQ, true); }
    parts.torso.addForce(F, true);
    if (!M.limp) {
      const both = M.leg.L.down && M.leg.R.down, n = M.leg.L.down + M.leg.R.down;
      for (const s of 'LR') {
        const g = M.leg[s], o = M.leg[s === 'L' ? 'R' : 'L'], fold = g.fold = i[s + 'f'] ? 1 : 0, push = g.push = i[s + 'p'] && !fold ? 1 : 0, to = fold ? K.upTo : push ? K.backTo : 0, rate = (fold ? K.up : push ? K.back : K.home) * TICK; g.h += clamp(to - g.h, -rate, rate); const kr = K.kneeRate * TICK; g.k += clamp((fold ? K.knee : push ? .02 : K.soft) - g.k, -kr, kr);
        const th = ang(parts['thigh' + s]), sh = ang(parts['shin' + s]), ft = ang(parts['foot' + s]); joints['hip' + s].now = th - pitch; joints['ankle' + s].now = ft - sh; aim('knee' + s, g.k);
        const planted = g.down && !fold;
        // the only help there is: a planted hip that rights the back, and ankles that lean against a slow fall. Good on two feet, poor on one
        const want = -g.h - K.lean, right = K.help * (th - K.lean + K.helpD * spin) + (1 - K.help) * want; aim('hip' + s, planted ? (push ? K.mix * want + (1 - K.mix) * right : right) : -g.h - pitch * .8);
        if (planted) { const mid = both ? (parts.footL.translation().z + parts.footR.translation().z) / 2 : parts['foot' + s].translation().z, e = c - mid + .0, tau = clamp((both ? 1 : K.one) * (K.ankP * e + K.ankD * cv), -90, 95) / n, heel = push ? K.toe * clamp(-g.h * 6) : 0; force('ankle' + s, tau + heel, 6); } else aim('ankle' + s, clamp(-sh - .06, -.6, .6));
        aim('shoulder' + s, -(o.h - 0) * .9 - .05);
      }
    }
    for (let k = 0; k < SUB; k++) W.step();
    for (const s of 'LR') { const g = M.leg[s], f = parts['foot' + s], p = f.translation(), a = ang(f), on = p.y - .145 * abs(sin(a)) - B.foot / 2 * cos(a) < .012 + max(floorAt(p.z - .13, K.lump), floorAt(p.z, K.lump), floorAt(p.z + .13, K.lump)) ? 1 : 0; g.hit = on && !g.down ? 1 : 0; g.down = on; }
    M.t += TICK; M.n++; const t = parts.torso.translation(), a0 = ang(parts.torso), hy = t.y - cos(a0) * T / 2, hz = t.z - sin(a0) * T / 2; M.pitch = a0; M.hipY = hy; M.z = hz;
    if (!M.limp) M.far = max(M.far, hz); if (!M.limp && hz >= GOAL) M.won = true;
    if (!M.limp && !M.won && (hy < .5 || abs(a0) > 1.2 || parts.head.translation().y < .7)) { M.limp = true; M.fellAt = max(0, hz); for (const n in joints) { const o = joints[n]; o.j.configureMotorPosition(0, o.k * .01, o.d * .05); } }
    if (M.limp) M.fell += TICK; return M;
  };
  M.angle = n => ang(parts[n]); M.free = () => W.free(); M.world = W; return M;
}

/* =====================================================================================================================
   G.limbo = { start(p), stop(), active, tries, best }. Only the dead player at this keyboard is ever in there; the world outside goes on without noticing.
   ===================================================================================================================== */
let A = null, W = null, who = null, wait = 0, light = 0, dark = 0, now = 0, tries = 0, rumble = false; const keys = { Lf: 0, Lp: 0, Rf: 0, Rp: 0 }, mine = () => { G.save ||= {}; const b = G.save.beyond ||= {}; return b.limbo ||= { best: 0, tries: 0 }; };
const dot = o => { const d = G.hud.root?.querySelector?.('#dot'); if (d) d.style.opacity = o ? '' : 0; }, say = (n, vol = 1, pitch = 1) => G.sfx.play(n, null, vol, pitch), fresh = (from = START) => { let at = Math.max(START, floor(from / 3) * 3); while (LUMPS.some(([z]) => abs(z - at) < .5)) at -= .25; W?.free(); W = makeWalk({ at }); wait = 0; A.cut(); dark = 1; };
G.limbo = { get active() { return !!who; }, get tries() { return tries; }, get best() { return mine().best; }, get walk() { return W; },
  start(p) { if (who || !p || p !== G.me) return false; A ||= makeLimbo(BODY, LUMPS, GUST); who = p; light = 0; now = 0; tries++; mine().tries++; fresh(); input.capture('limbo'); dot(0); G.view = { scene: A.scene, camera: A.camera }; A.update(W, keys, 0, 1, mine().best, 0, 1); return true; },
  stop() { if (!who) return; who = null; input.release('limbo'); dot(1); if (G.view?.scene === A.scene) G.view = null; W?.free(); W = null; } };
on('revive', p => { if (p === who) G.limbo.stop(); }); on('gameover', () => G.limbo.stop());
system({ name: 'limbo', order: 12,
  fixed() {
    if (!who) return; now += TICK; for (const k in KEYS) { const v = input.held('Key' + KEYS[k]) && !wait && !light ? 1 : 0; if (v !== keys[k]) { keys[k] = v; if (v) say('strap', .3, k[1] === 'f' ? 1.25 : .9); } }
    if (light) { light = min(1, light + TICK / 1.5); if (light >= 1) { const p = who; G.limbo.stop(); emit('limboWon', p); } else if (!W.limp) W.step({ Lf: 0, Lp: 0, Rf: 0, Rp: 0 }); return; }
    W.step(keys); for (const s of 'LR') if (W.leg[s].hit) say('step', .5, s === 'L' ? .9 : 1.05);
    if (W.won) { light = .01; say('chime', .8, .75); mine().best = GOAL; return; }
    if (W.limp && !wait) { wait = TICK; tries++; mine().tries++; if (W.fellAt > mine().best) mine().best = +W.fellAt.toFixed(1); say('wood', .9, .7); setTimeout(() => say('clank', .35, .8), 130); A.jolt(1); emit('limboFell', who, W.fellAt); } else if (wait && (wait += TICK) > 1.4) { fresh(W.fellAt); say('pop', .4, .7); }
  },
  frame(dt) { if (!who) return; dark = max(0, dark - dt * 2.6); const out = wait > 1.1 ? (wait - 1.1) / .3 : 0, cy = A.update(W, keys, now, dt, mine().best, light, max(dark, out)); if (cy > .3 && cy < .34) { if (!rumble) { rumble = true; say('thunder_far', .22, 1.5); } } else rumble = false; G.hud.hint([], 0, false); } });
