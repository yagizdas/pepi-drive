// The travellers. makePerson(who) => { root, pose(o, dt), props(on) }. root stands on its feet at (0, 0, 0) and looks along +z; +x is its left.
// The bodies come from cast.js; this file only knows how they walk, sit and reach.
import * as T from 'three';
import { figure, chunk, jointsOf, eyesOf, S, BONES, CAST } from './cast.js';
import { clamp, lerp, damp, PI } from '../lib.js';

export const SLOTS = ['#d9772b', '#3fa39c', '#dcb23c', '#c9606f', '#7b8fd0', '#8fae4a'];     // the six places in a trip, for name tags and the last post
const GRIP = .15 * S, far3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), made = new Map();
// how somebody is built, in metres. LEG: 1 for a Pepi, more for the longer legs of everybody else
export const buildOf = who => { const J = jointsOf(who); let b = made.get(J); if (!b) { const y = n => J[n][1], HIP = y('hips'), THIGH = far3(J.thighL, J.shinL), SHIN = far3(J.shinL, J.footL); made.set(J, b = { HIP, CHEST: y('chest') - HIP, NECK: y('head') - HIP, NECKZ: J.head[2], SHOULDER: [J.upperL[0], y('upperL') - HIP, J.upperL[2]], THIGH, SHIN, ANKLE: y('footL'), UPPER: far3(J.upperL, J.foreL), FORE: far3(J.foreL, J.handL), LEGX: J.thighL[0], LEG: (THIGH + SHIN) / .3348, EYES: eyesOf(who), pepi: !CAST[who]?.joint }); } return b; };
export const EYES = 2.44 * S, SEATED = .92, PERCH = .82;      // SEATED: how much of the size fits behind a wheel. PERCH: how far the eyes are above the seat of a chair
export const seatRoot = (at, k = SEATED, who = 0) => [at[0], at[1] - eyesOf(who) * k + .03, at[2] - .08];              // where the feet of a sitting person would be: the eyes belong where the seat has its camera

// the same person in eleven pieces, for when nobody is holding them up (art/death.js puts the pieces on real bodies)
const PIECES = { pelvis: ['hips'], chest: ['chest'], head: ['head'], upperL: ['upperL'], foreL: ['foreL', 'handL'], upperR: ['upperR'], foreR: ['foreR', 'handR'], thighL: ['thighL'], shinL: ['shinL', 'footL'], thighR: ['thighR'], shinR: ['shinR', 'footR'] };
export const piece = (who, name, c) => chunk(who, PIECES[name], c);

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), d = V(), n = V(), s = V(), X = V(), Y = V(), Z = V(), M = new T.Matrix4(), knee = V(), hold = V(), I = Object.fromEntries(BONES.map((b, i) => [b, i]));
const ease = k => 1 - (1 - k) ** 2, smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const aim = (bone, from, to, front) => { Y.copy(from).sub(to).normalize(); Z.copy(front).addScaledVector(Y, -front.dot(Y)); if (Z.lengthSq() < 1e-5) Z.set(0, 0, 1); Z.normalize(); X.crossVectors(Y, Z); bone.position.copy(from); bone.quaternion.setFromRotationMatrix(M.makeBasis(X, Y, Z)); };
// Two bones from a to b, bending towards `pole`. Out of reach the limb grows a little (`give`), and then b moves closer.
function limb(up, low, a, b, l1, l2, pole, front, give = 1) {
  d.copy(b).sub(a); let r = d.length() || 1e-4; const f = clamp(r / (l1 + l2 - .004), 1, give); l1 *= f; l2 *= f; const far = l1 + l2 - .004; if (r > far) { b.copy(a).addScaledVector(d, far / r); r = far; } const near = Math.abs(l1 - l2) + .02; if (r < near) { b.copy(a).addScaledVector(d, near / r); r = near; } d.normalize(); const x = clamp((l1 * l1 - l2 * l2 + r * r) / (2 * r), -l1, l1);
  n.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(); knee.copy(a).addScaledVector(d, x).addScaledVector(n, Math.sqrt(Math.max(0, l1 * l1 - x * x))); aim(up, a, knee, front); aim(low, knee, b, front); up.scale.y = low.scale.y = f;
}

export function makePerson(who = 0) {
  who = CAST[who] ? who : 0; const F = figure(who), { HIP, CHEST, NECK, NECKZ, SHOULDER, THIGH, SHIN, ANKLE, UPPER, FORE, LEGX, LEG, EYES, pepi } = buildOf(who), L1 = Math.min(LEG, 1.7), DOWN = pepi ? 0 : -.115, SIDE = pepi ? .4 : SHOULDER[0] + .055, root = new T.Group(), B = n => F.bones[I[n]], hips = B('hips'), chest = B('chest'), top = B('head'), arm = [], leg = []; root.add(F.root);
  for (const [side, k] of [[1, 'L'], [-1, 'R']]) { arm.push({ side, up: B('upper' + k), low: B('fore' + k), end: B('hand' + k), at: V(), hand: V(side * SHOULDER[0], HIP, .08) }); leg.push({ side, up: B('thigh' + k), low: B('shin' + k), foot: B('foot' + k), at: V(), to: V() }); }
  const me = { root, who, eyes: EYES, ready: F.ready, phase: 0, go: 0, sit: 0, squat: 0, swing: 1, hit: 9, blow: 0, guard: 0, up: 0, breath: Math.random() * 9, roll: 0, air: 0, open: 0, bare: false }, hip = V(), spine = new T.Quaternion(), e = new T.Euler(), front = V(0, 0, 1), elbow = V(), kneeWay = V();
  me.strike = k => { me.blow = k; me.hit = 0; if (k !== 'kick') me.guard = .8; };      // 1: the left fist, -1: the right one, 'kick'. Seen by the others and in a mirror; your own eyes see the hands of handview.js and the leg of combat.js
  me.props = on => { me.bare = !on; };                                // Emre's brush and palette

  /* o.floor: sitting flat on something, legs out in front. o.talk: 0..1, how loud. o = { vx, vz: speed over the ground to its left and forward, crouch: 0..1, air, seat, drive, steer, lean: -1..1, yaw, pitch: head against the chest, hands: [left, right] points in root space or null } */
  me.pose = (o, dt) => {
    const sp = Math.hypot(o.vx, o.vz), k = clamp(sp / 1.2), run = clamp((sp - 3.8) / 2.2); me.breath += dt; me.go = damp(me.go, k, 10, dt); me.squat = damp(me.squat, o.crouch || 0, 14, dt); me.air = damp(me.air, o.air ? 1 : 0, 12, dt); me.roll = damp(me.roll, o.lean || 0, 16, dt); me.swing = Math.min(1, me.swing + dt / .42);
    const talk = o.talk > .03 ? clamp(.25 + o.talk * 1.1) * (.62 + .38 * Math.sin(me.breath * 21) * Math.sin(me.breath * 8.3 + 1)) : 0; me.open = damp(me.open, talk, talk > me.open ? 30 : 20, dt); F.say(me.open < .01 ? 0 : me.open);      // the mouth follows the voice, and never stands still in a long loud one
    // a punch: out in .08 s, back in .2. A kick: the knee comes up, the sole goes out flat, the trunk leans away from it
    me.hit += dt; me.guard = Math.max(0, me.guard - dt); me.up = damp(me.up, me.guard > 0 && !o.seat ? 1 : 0, me.guard > 0 ? 26 : 7, dt); const kicks = me.blow === 'kick' && me.hit < .62 && !o.seat, u1 = me.hit, fist = !kicks && me.blow && me.blow !== 'kick' && me.hit < .3 ? u1 < .08 ? ease(u1 / .08) : 1 - smooth(.12, .3, u1) : 0, knee1 = kicks ? smooth(0, .1, u1) * (1 - smooth(.42, .62, u1)) : 0, sole = kicks ? smooth(.07, .17, u1) * (1 - smooth(.25, .42, u1)) : 0, wy = clamp(o.yaw || 0, -.8, .8), aimY = clamp(-(o.pitch || 0), -.9, .9);
    const stride = lerp(.42, .95, clamp(sp / 6)) * lerp(1, L1, .55), dirX = sp > .05 ? o.vx / sp : 0, dirZ = sp > .05 ? o.vz / sp : 1; me.phase += sp / stride * PI * dt; const w = me.phase, bob = Math.abs(Math.sin(w)) * me.go;
    if (o.seat) hip.set(me.roll * .15, HIP, 0); else hip.set(0, HIP - knee1 * .02 - me.squat * (pepi ? .17 : .40) - bob * lerp(.012, .03, run) - .004 + me.air * .03, -me.squat * (pepi ? .08 : .14));
    const tilt = o.seat ? o.ride ? o.drive ? .30 : .12 : -.06 : me.squat * .5 + me.go * lerp(.03, .2, run) * (dirZ > -.2 ? 1 : -.5), twist = o.seat ? 0 : Math.sin(w) * me.go * .16 + (fist || knee1 || me.up > .05 ? wy * .7 * Math.max(fist, knee1, me.up) : 0) - (fist && me.blow * fist * .42) + (knee1 ? .25 * sole : 0) + Math.sin(me.swing * PI) * .3; spine.setFromEuler(e.set(tilt - sole * .34 + fist * .1 + Math.sin(me.breath * 1.6) * .01, twist + (o.seat ? clamp(o.yaw || 0, -.5, .5) * .4 : 0), -me.roll * .74 + Math.sin(w) * me.go * .06, 'ZYX'));
    hips.position.copy(hip); hips.quaternion.identity().slerp(spine, .45); chest.position.set(0, CHEST, 0).applyQuaternion(spine).add(hip); chest.quaternion.copy(spine); const br = 1 + Math.sin(me.breath * 1.6) * .008; chest.scale.set(br, 1, br); top.position.set(0, NECK, NECKZ).applyQuaternion(spine).add(hip); top.quaternion.setFromEuler(e.set(clamp(o.pitch || 0, -.9, .75) * .85, o.yaw || 0, -me.roll * .25 + Math.sin(w) * me.go * .04, 'YXZ'));

    for (const [i, l] of leg.entries()) {
      l.at.set(l.side * LEGX, 0, 0).add(hip); const f = w + (i ? PI : 0), lift = Math.max(0, Math.cos(f)); let toe = 0;
      if (o.floor) { l.to.set(l.side * LEGX * 1.25, HIP - .06, THIGH + SHIN - .07); toe = -1.2; } else if (o.ride) { l.to.set(l.side * .235, HIP - (pepi ? .32 : .50), o.drive ? .20 : .16); toe = -.05; } else if (o.seat && o.feet !== undefined) { const drop = Math.max(o.feet + ANKLE, HIP - THIGH * .3 - SHIN), low = clamp((HIP - drop) / (SHIN * .95)); l.to.set(l.side * LEGX * 1.15, drop, lerp(THIGH + SHIN * .8, THIGH + .02, low * low)); toe = drop > o.feet + ANKLE + .02 ? .25 : -.5 * (1 - low); }      // on a chair: the shins hang down, the feet stand on the floor if they reach it
      else if (o.seat) { l.to.set(l.side * LEGX * (pepi ? .95 : 1.35) + hip.x * .4, HIP - (pepi ? .1 : .30), (pepi ? .3 : .60) + (o.drive && !i ? Math.sin(me.breath * .7) * .012 : 0)); toe = -.3; }
      else { const reach = Math.sin(f) * lerp(.13, .25, run) * L1 * me.go; l.to.set(l.side * LEGX + dirX * reach, ANKLE + lift * me.go * lerp(.06, .15, run) * L1 + me.air * (.08 + .05 * i), dirZ * reach - me.air * .08 * (i ? 1 : -.6)); toe = (lift * .6 - Math.max(0, -Math.sin(f)) * .35) * me.go * dirZ + me.air * .4; }
      if (i && knee1) { const out = lerp(.1, (THIGH + SHIN) * .97, sole), y = lerp(HIP * .62, HIP + .06 + clamp(aimY, -.5, .35) * .5, sole); s.set(-.05 + Math.sin(wy) * out, y, Math.cos(wy) * out); l.to.lerp(s, knee1); toe = lerp(toe, lerp(.2, -1.35, sole), knee1); }
      kneeWay.set(l.side * (o.ride ? .55 : .1 + me.squat * .4), o.seat ? 1 : .1, 1); if (i && knee1) kneeWay.set(Math.sin(wy) * .5 - .1, 1, Math.cos(wy) * .6); limb(l.up, l.low, l.at, l.to, THIGH, SHIN, kneeWay, front, 1.12); l.foot.position.copy(l.to); l.foot.quaternion.setFromEuler(e.set(toe, l.side * (.08 + me.squat * .3), 0, 'YXZ'));
    }
    for (const [i, a] of arm.entries()) {
      a.at.set(a.side * SHOULDER[0], SHOULDER[1], pepi ? 0 : SHOULDER[2]).applyQuaternion(spine).add(hip); const f = w + (i ? 0 : PI), got = o.hands?.[i]; let rate = 18;
      if (got) { s.copy(got); d.copy(s).sub(a.at); const l = d.length(); if (l > GRIP * 2) s.addScaledVector(d, -GRIP / l); rate = 40; }                    // the wrist stops short of what the fingers hold
      else if (knee1 > .05) { s.set(a.side * lerp(.34, .5, sole), hip.y + lerp(.3, .42, sole), lerp(.2, -.02, sole)); rate = 30; }                                // both arms out, for the balance
      else if (me.up > .05 || fist) { const mine = fist && a.side === me.blow, L = (UPPER + FORE) * 1.02, sn = Math.sin(wy), cs = Math.cos(wy), x0 = a.side * .15, z0 = .27; s.set(x0 * cs + z0 * sn, hip.y + SHOULDER[1] - .04, z0 * cs - x0 * sn); if (mine) { const far = Math.cos(aimY) * L; hold.set(a.at.x * .35 + sn * far, a.at.y + .04 + Math.sin(aimY) * L, a.at.z + cs * far); s.lerp(hold, fist); } else if (!fist && me.up < 1) s.lerp(hold.set(a.side * .4, hip.y + .055, .03), 1 - me.up); rate = mine ? 90 : 26; }      // one fist out, the other before the chin
      else if (me.swing < 1 && i) { const u = me.swing, q = u < .3 ? u / .3 : 1, v = clamp((u - .3) / .3); s.set(lerp(lerp(-.34, -.5, q), .2, v), hip.y + lerp(lerp(.1, .95, q), .25, v), lerp(lerp(.2, -.2, q), .5, Math.sin(v * PI / 2))); if (u > .7) s.lerp(hold.set(-.38, hip.y + .06, .06), (u - .7) / .3); rate = 45; }
      else if (o.seat && o.drive) { const t = (o.steer || 0) * 1.5; s.set(a.side * .19 * Math.cos(t), EYES - (pepi ? .4986 : .48) + a.side * .19 * Math.sin(t), .42); }
      else if (o.seat) { s.set(a.side * .2 + hip.x, HIP + .16, .27); if (Math.abs(me.roll) > .25 && Math.sign(me.roll) !== a.side) s.set(a.side * .24, HIP + .4, .2); }                      // the hand that stays inside holds on
      else { const v = Math.sin(f) * me.go * lerp(.16, .3, run); s.set(a.side * (SIDE + me.air * .2) - run * a.side * .03, hip.y + .055 + DOWN * (1 - run * .6) + Math.abs(v) * .25 + run * .16 + me.air * .4, .03 + dirZ * v + run * .1 + me.squat * .15); }
      if (got || Math.abs(a.hand.distanceToSquared(s)) > 4) a.hand.copy(s); else a.hand.lerp(s, 1 - Math.exp(-rate * dt)); s.copy(a.hand); elbow.set(a.side * .6, -1, -.6); limb(a.up, a.low, a.at, s, UPPER, FORE, elbow, front, got ? 1.7 : 1.05); a.end.position.copy(s); a.end.quaternion.copy(a.low.quaternion); if (F.props[i]) F.props[i].visible = !me.bare && !got && !o.seat;
    }
  };
  me.pose({ vx: 0, vz: 0 }, 1); return me;
}
