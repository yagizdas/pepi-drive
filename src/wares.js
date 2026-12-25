// The stranger goods: each one changes how you drive it or carry it. Behaviour runs on the host, show() everywhere.
import * as T from 'three';
import * as W from './art/wares.js';

export const wares = H => {
  const { G, V, clamp, damp, rnd, kick, carOf, whereIs, tiedOn, puff, touch, emit, sfx, hurt, GLASS } = H;
  // the car it is tied to, or the one it lies loose in (carOf only knows the tied ones)
  const ride = e => { const c = carOf(e); if (c || !H.cars) return c; for (const k of H.cars) { if (!k.body || k.p.distanceToSquared(e.p) > 16) continue; q2.copy(k.q).invert(); to.copy(e.p).sub(k.p).applyQuaternion(q2); if (Math.abs(to.x) < 1.1 && Math.abs(to.z) < 3 && to.y > -.3 && to.y < 2.6) return k; } return null; };
  const q2 = new T.Quaternion(), at = V(), to = V(), vel = V(), acc = V();
  const art = id => (stage, seed) => W.make(id, stage, seed, { glass: GLASS() });
  // parts are looked up once per rebuilt shell
  const part = (e, n) => { const u = e.shell.userData; return u[n] === undefined ? (u[n] = e.shell.getObjectByName(n) || null) : u[n]; };
  // a damped weight that lags behind whatever carries it: drives the swing of the bell and the wobble of the jelly
  const spring = (o, pos, dt, k, c) => {
    o.p ||= pos.clone(); o.f ||= V(); o.l ||= V(); o.s ||= V(); o.v ||= V(); dt = clamp(dt, .008, .05);
    vel.copy(pos).sub(o.p).divideScalar(dt); o.p.copy(pos); if (vel.lengthSq() > 3600) { o.f.set(0, 0, 0); o.l.set(0, 0, 0); return o.s; }
    o.f.lerp(vel, 1 - Math.exp(-14 * dt)); acc.copy(o.f).sub(o.l).divideScalar(dt).clampLength(0, 30); o.l.copy(o.f);
    o.v.addScaledVector(o.s, -k * dt).addScaledVector(o.v, -c * dt).addScaledVector(acc, -dt); o.s.addScaledVector(o.v, dt).clampLength(0, .16); return o.s;
  };
  const q = new T.Quaternion(), UPY = new T.Vector3(0, 1, 0);
  // the spring offset seen from the thing's own axes
  const local = (e, s) => { e.mesh.getWorldQuaternion(q).invert(); return to.copy(s).applyQuaternion(q); };

  return {
    bell: { title: 'church bell', tier: 1, hops: [1, 2], pay: 66, size: [.98, 1, .66], mass: 105, th: 2.4, k: .05, cry: 'clang', face: [.19, 0, -.43, .336], label: ['BELL', 'HEAVY\nTWO TO LIFT', 'bell', '#e6dcc3', '#2d2a28'], make: art('bell'),
      shape: [{ t: 'box', w: .92, h: .14, d: .66, at: [0, -.43, 0], mass: 24, friction: .8 }, { t: 'cyl', r: .27, h: .5, at: [0, -.08, 0], mass: 67 }, { t: 'box', w: .09, h: .84, d: .12, at: [-.405, .04, 0], mass: 5 }, { t: 'box', w: .09, h: .84, d: .12, at: [.405, .04, 0], mass: 5 }, { t: 'box', w: .96, h: .11, d: .14, at: [0, .445, 0], mass: 4 }],
      run(e, dt, dv) { if (dv > .5 && (e.ring || 0) < G.time) { e.ring = G.time + .7; const loud = clamp(dv / 3, .25, 1); sfx('bell', e.p, loud, rnd(.58, .63)); emit('noise', whereIs(e).clone(), loud, e); } },
      show(e, dt) { const b = part(e, 'bell'); e.mesh.getWorldPosition(at); const s = local(e, spring(e.sw ||= {}, at, dt, 30, 1.1)); b.rotation.set(clamp(s.z * -4, -.3, .3), 0, clamp(s.x * 4, -.3, .3)); } },

    jelly: { title: 'jelly', tier: 1, hops: [1, 1], pay: 52, size: [.62, .42, .62], mass: 16, th: 1.5, k: .11, cry: 'splat', face: [.14, 0, -.18, .318], label: ['JELLY', 'THIS SIDE UP\nDRIVE SOFTLY', 'up', '#e6dcc3', '#a5402c'], make: art('jelly'),
      shape: [{ t: 'cyl', r: .31, h: .07, at: [0, -.175, 0], mass: 6, friction: .9 }, { t: 'cyl', r: .2, h: .3, at: [0, .02, 0], mass: 10 }],
      run(e, dt) { const s = spring(e.hw ||= {}, whereIs(e, at), dt, 140, 3), m = Math.hypot(s.x, s.z); whereIs(e, at); if (m > .075 && (e.shed || 0) < G.time) { e.shed = G.time + .8; hurt(e, .07 + (m - .075)); sfx('squish', e.p, .7, rnd(.8, 1.1)); at.y += .1; puff(at, 7, { c: '#b8281c', size: .04, speed: 1.6, up: 1.2, g: 8, life: .8, grow: 0 }); } },
      show(e, dt) { const j = part(e, 'jelly'); e.mesh.getWorldPosition(at); const s = local(e, spring(e.sw ||= {}, at, dt, 140, 3)), idle = Math.sin(G.time * 7 + e.id) * .008, x = clamp(s.x * 3.2, -.4, .4) + idle, z = clamp(s.z * 3.2, -.4, .4), y = 1 + clamp(s.y * 2.5, -.25, .25) - idle;
        j.matrixAutoUpdate = false; j.matrix.set(1 / Math.sqrt(y), x, 0, 0, 0, y, 0, j.position.y, 0, z, 1 / Math.sqrt(y), 0, 0, 0, 0, 1); j.matrixWorldNeedsUpdate = true; } },

    storm: { title: 'storm in a jar', tier: 1, hops: [1, 2], pay: 64, size: [.53, .74, .53], mass: 24, th: 1.6, k: .08, cry: 'glass_crack', state: { mad: 0, zap: 0 }, face: [.17, 0, -.305, .264], label: ['STORM', 'FRAGILE\nKEEP CALM', 'wave', '#e6dcc3', '#3d4a63'], make: art('storm'),
      shape: [{ t: 'cyl', r: .26, h: .14, at: [0, -.3, 0], mass: 10, friction: .8 }, { t: 'cyl', r: .23, h: .58, at: [0, .06, 0], mass: 14 }],
      run(e, dt, dv) { const s = e.state; e.mad = clamp((e.mad ?? s.mad) + Math.max(0, dv - .3) * .3 - dt * .025);
        if (Math.abs(e.mad - s.mad) > .1) { s.mad = Math.round(e.mad * 20) / 20; touch(e); }
        if (e.mad < .55 || (e.next || 0) > G.time) return; e.next = G.time + rnd(2.5, 6) * (1.4 - e.mad); e.mad = Math.max(0, e.mad - .18); s.zap++; touch(e); sfx('spark', e.p, .9, rnd(.7, 1)); sfx('thunder_far', e.p, .35, 1.5);
        const c = ride(e); if (!c?.body) return; const m = c.body.mass() * .35, a = rnd(Math.PI * 2); c.body.applyImpulse({ x: Math.cos(a) * m, y: m * .3, z: Math.sin(a) * m }, true);
        const b = c.rt?.slots?.battery; if (b) { b.state.charge = clamp((b.state.charge || 0) + .04); touch(b); } },
      show(e, dt) { const m = e.state.mad || 0, cl = part(e, 'cloud'); if (e.zapped !== e.state.zap) { if (e.zapped !== undefined) e.flash = .5; e.zapped = e.state.zap; } e.flash = Math.max(0, (e.flash || 0) - dt);
        const lit = e.flash > 0 ? Math.random() < .7 : Math.random() < dt * (.25 + m * 5); if (lit) { e.glow = .08; e.arc = Math.random() * 3 | 0; } e.glow = Math.max(0, (e.glow || 0) - dt);
        cl.material = e.glow > 0 ? W.M.cloudLit : W.M.cloud; cl.rotation.y += dt * (.3 + m * 4); cl.scale.setScalar(1 + m * .3 + Math.sin(G.time * (2 + m * 9)) * .03);
        for (let i = 0; i < 3; i++) part(e, 'bolt' + i).visible = e.glow > 0 && (i === e.arc || e.flash > .2); } },

    egg: { title: 'giant egg', tier: 2, hops: [2, 3], pay: 130, size: [.66, .74, .66], mass: 32, th: 1, k: .2, cry: 'splat', state: { grow: 0, stir: 0 }, face: [.22, 0, -.27, .334], label: ['EGG', 'FRAGILE\nKEEP WARM', 'up', '#e6dcc3', '#7a4a30'], make: art('egg'),
      shape: [{ t: 'cyl', r: .31, h: .22, at: [0, -.26, 0], mass: 8, friction: .9 }, { t: 'cyl', r: .2, h: .5, at: [0, .08, 0], mass: 24 }], worth: e => .5 + .5 * clamp(e.state.grow || 0),
      run(e, dt, dv) { const s = e.state; e.grow = clamp((e.grow ?? s.grow) + dt / 720); e.stir = clamp((e.stir ?? 0) + Math.max(0, dv - .2) * .5 - dt * .08);
        if (e.grow - s.grow > .01 || Math.abs(e.stir - s.stir) > .12) { s.grow = Math.round(e.grow * 1000) / 1000; s.stir = Math.round(e.stir * 20) / 20; touch(e); }
        if (e.stir > .3 && (e.beat || 0) < G.time) { e.beat = G.time + 1.1 - e.stir * .75; sfx('thud', e.p, .12 + e.stir * .2, .55); } },
      build(e) { e.eggMat = W.M.egg.clone(); }, show(e, dt) { const g = part(e, 'egg'), st = e.state.stir || 0; g.material = e.eggMat; e.phase = ((e.phase || 0) + dt * (.9 + st * 2)) % 1;
        const beat = Math.exp(-e.phase * 14) + Math.exp(-Math.abs(e.phase - .26) * 18) * .6, size = 1 + .35 * clamp(e.state.grow || 0); e.eggMat.emissiveIntensity = .05 + beat * (.22 + st * .3); g.scale.setScalar(size * (1 + beat * .012)); } },

    watcher: { title: 'stone head', tier: 2, hops: [1, 3], pay: 108, size: [.48, .7, .48], mass: 55, th: 3, k: .07, cry: 'stoneChip', face: [.2, 0, -.305, .222], label: ['STONE HEAD', 'HEAVY\nTIE IT DOWN', 'bust', '#e6dcc3', '#2d2a28'], make: art('watcher'),
      shape: [{ t: 'box', w: .46, h: .7, d: .44, at: [0, 0, 0], mass: 55, friction: .85 }],
      run(e) { if ((e.next || 0) > G.time) return; e.next = G.time + rnd(.8, 1.4); if (e.holder || tiedOn(e) || !e.body) return; whereIs(e, at); let best = null, near = 40;
        for (const p of G.players.values()) { if (p.dead) continue; to.copy(at).sub(p.eye); const d = to.length(); if (d > 40) continue; if (to.dot(p.dir) > d * .643) return; if (d < near) { near = d; best = p; } }
        if (!best || near < 1.3) return; const dx = best.eye.x - at.x, dz = best.eye.z - at.z, d = Math.hypot(dx, dz) || 1; q.setFromAxisAngle(UPY, Math.atan2(dx, dz)); e.body.setRotation(q, true); kick(e, dx / d * 95, 120, dz / d * 95); sfx('stone', e.p, .35, rnd(.6, .8)); },
      show(e, dt) { let best = null, near = 1600; e.mesh.getWorldPosition(at); for (const p of G.players.values()) { const d = p.dead ? 1e9 : p.eye.distanceToSquared(at); if (d < near) { near = d; best = p; } }
        let yaw = 0, pitch = 0; if (best) { e.mesh.getWorldQuaternion(q).invert(); to.copy(best.eye).sub(at).applyQuaternion(q); yaw = clamp(Math.atan2(to.x, to.z), -.75, .75); pitch = clamp(-Math.atan2(to.y, Math.hypot(to.x, to.z)), -.4, .4); }
        for (let i = 0; i < 2; i++) { const m = part(e, i ? 'eyeR' : 'eyeL'); m.rotation.set(damp(m.rotation.x, pitch, 8, dt), damp(m.rotation.y, yaw, 8, dt), 0); } } },

    mirror: { title: 'standing mirror', tier: 2, hops: [1, 2], pay: 112, size: [1.3, 1, .1], mass: 13, th: .85, k: .24, cry: 'glass_break', face: [.2, -.36, -.27, .052], label: ['MIRROR', 'FRAGILE\nGLASS', 'up', '#e6dcc3', '#3c6474'], make: art('mirror'),
      shape: [{ t: 'box', w: 1.3, h: .955, d: .09, at: [0, .0225, 0], mass: 9, friction: .7 }, { t: 'box', w: .09, h: .045, d: .26, at: [-.48, -.4775, 0], mass: 2, friction: .9 }, { t: 'box', w: .09, h: .045, d: .26, at: [.48, -.4775, 0], mass: 2, friction: .9 }] },

    lead: { title: 'small steel case', tier: 1, hops: [2, 3], pay: 70, size: [.42, .3, .16], mass: 110, th: 9, k: .01, cry: 'clank', face: [.14, 0, -.075, .085], label: ['LEAD', 'HEAVY\nTWO TO LIFT', 'magnet', '#d6a72c', '#1d1b1c'], make: art('lead') },

    rockets: { title: 'crate of fireworks', tier: 1, hops: [1, 2], pay: 60, size: [.7, .5, .5], mass: 28, th: 1.9, k: .07, cry: 'crateCrack', state: { left: 9 }, face: [.24, 0, -.09, .254], label: ['FIREWORKS', 'FLAMMABLE\nNO BUMPS', 'flag', '#d6a72c', '#1d1b1c'], make: art('rockets'),
      shape: [{ t: 'box', w: .7, h: .32, d: .5, at: [0, -.06, 0], mass: 28, friction: .8 }], worth: e => (e.state.left ?? 9) / 9,
      run(e, dt, dv) { const s = e.state, dmg = s.dmg || 0, worse = dmg * 3.6 >= 2 && dmg > (e.seen ?? 0) + .001; e.seen = dmg; if (!s.left || (e.cool || 0) > G.time || !(dv > 2.4 || worse)) return;
        e.cool = G.time + 1.2; s.left--; touch(e); whereIs(e, at); sfx('ignite', e.p, .8, 1.2); sfx('gun_snub', e.p, .9, rnd(1.2, 1.6)); emit('noise', at.clone(), .9, e);
        const c = ride(e), a = rnd(Math.PI * 2); if (c?.body) { const m = c.body.mass() * .5; c.body.applyImpulseAtPoint({ x: Math.cos(a) * m, y: m * .5, z: Math.sin(a) * m }, at, true); } else if (!e.holder) kick(e, Math.cos(a) * 60, 90, Math.sin(a) * 60); },
      show(e, dt) { const left = e.state.left ?? 9; for (let i = 0; i < 9; i++) part(e, 'r' + i).visible = i < left;
        if (e.had > left) { e.fly = 0; e.from ||= V(); e.mesh.localToWorld(e.from.set(0, .3, 0)); e.lean ||= V(); e.lean.set(rnd(-4, 4), 14, rnd(-4, 4)); puff(e.from, 14, { c: ['#b9b3a8', '#8d877d'], size: .09, speed: 1.2, up: .8, life: 2, grow: 2 }); puff(e.from, 18, { c: ['#ffcf5a', '#ff6a3a', '#7ad0ff'], size: .035, speed: 4, up: 2, g: 7, life: .8, grow: 0 }); }
        e.had = left; const f = part(e, 'flash'); if (e.fly === undefined) { f.visible = false; return; } e.fly += dt; f.visible = e.fly < .12; if (f.visible) f.scale.setScalar(.4 + e.fly * 9);
        to.copy(e.from).addScaledVector(e.lean, e.fly); if (e.fly < .7) puff(to, 2, { c: ['#ffd98a', '#a8a29a'], size: .05, speed: .3, up: 0, life: .9, grow: 1 }); else { puff(to, 40, { c: [['#ff5a4a', '#ffd0a0'], ['#6fe08a', '#e8ffd0'], ['#6ab4ff', '#e0ecff']][left % 3], size: .09, speed: 7, up: 0, g: 3, life: 1.3, grow: 0 }); e.fly = undefined; } } },
  };
};
