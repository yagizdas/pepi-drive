// The fog with a body: rare thick weather on the road, and the bank around the big machine. The first blast of its horn blows that away for good: from then on it stands behind you on the road, and only a thin layer lies round the machine.
//   G.fog   { mode, open, sight, clear, storm(z), through(p) }
//   mode    0 volumetric, 1 the plain kind (things fade into a colour), 2 none. The menu sets it (Settings: Fog), on this computer only
//   open    metres around the machine without fog, from colossus.js, the same for everybody
//   sight   metres one can see in the plain kind; clear: how far the haze would reach without any of this (world.js)
import * as T from 'three';
import { G, system } from '../core.js';
import { makeAir, REPEAT } from '../art/fog.js';
import { air as picture, plain, GRIT } from '../look.js';
import { U } from '../art/nature.js';
import { clamp, lerp, smooth, damp } from '../lib.js';

export const BANK = { out: 1750, thick: .105, way: .12 };                // metres from the machine to the outer end of the bank; how thick it is, and how thick fog on the road gets (.2: about 12 m of sight, .1: 25 m)
const F = G.fog = { get air() { return air; }, mode: 0, open: 0, back: 0, side: 1, bank: 0, sight: 1e9, clear: 870, BANK, get body() { return GRIT && F.mode === 0; }, way: 0, away: 1e9,
  /* the storm that hangs around the machine: 0..1 at this place on the road */
  storm: z => { const E = G.edge; return E && !E.dead && !G.weather.calm ? smooth(2100, 1350, Math.abs(E.z - z)) : 0; },
  /* how much of a lamp at p is left when it reaches your eye. `own`: how far p is from the middle of the machine */
  through(p, own = 0) { if (F.mode === 2) return 1; const d = G.camera.position.distanceTo(p); if (F.mode === 1) return F.away < F.open ? 1 : Math.exp(-d / 160 * F.bank); return Math.exp(-(F.way * .8 * d + F.bank * F.side * BANK.thick * .7 * Math.max(0, Math.min(F.away, BANK.out) - Math.max(F.open, own)))); } };
let air = null, near = .5, lamps = [], look = 0; const mid = new T.Vector3(), v = new T.Vector3(), w = new T.Vector3(), dir = new T.Vector2(0, -1), c1 = new T.Color(), D = [new T.Vector3(), new T.Vector3(), new T.Vector3()], NIGHT = new T.Vector3(.35, .85, .3).normalize();
const was = { near: 0, far: 0 };
picture.on = null;
system({ name: 'fog', order: 62, init() {
  if (!GRIT) return; air = makeAir(); G.scene.add(air.mesh); picture.on = { get scene() { return F.body && F.way + F.bank > .002 ? G.scene : null; },
    get small() { return air.small.texture; },
    // only the big picture has the fog with a body, so only there the plain kind steps aside
    before(r, rt, cam) { const f = G.scene.fog; was.near = f.near; was.far = f.far; f.far = F.clear; f.near = Math.min(110, F.clear * .1); U.uFogD.value.set(f.near, f.far); air.before(r, rt, cam, G.lines < 1000 ? 0 : G.lines > 1300 ? 2 : 1); },
    after() { air.after(); const f = G.scene.fog; f.near = was.near; f.far = was.far; U.uFogD.value.set(f.near, f.far); } };
}, frame(dt) {
  const E = G.edge, me = G.me, cam = G.camera.position, W = G.weather; if (!me || !E) return; const e = G.colossus?.e, live = !E.dead; if (e) mid.copy(e.mesh.position); else mid.set(G.roadX(E.z) - G.origin.x, 0, E.z - G.origin.z);
  F.away = Math.hypot(mid.x - cam.x, mid.z - cam.z); F.bank = damp(F.bank, live && !W.calm ? 1 : 0, live ? 1.5 : .45, dt); const q = G.colossus?.e?.mesh.quaternion; if (q && live) { w.set(0, 0, -1).applyQuaternion(q); dir.set(w.x, w.z).normalize(); } F.back = e && live ? G.colossus.back() : live ? 0 : F.back; F.side = lerp(1, smooth(-.15, .5, ((cam.x - mid.x) * dir.x + (cam.z - mid.z) * dir.y) / Math.max(1, F.away)), F.back); const bank = F.away < BANK.out + 500 || !live ? F.bank * smooth(BANK.out + 500, BANK.out + 300, F.away) : 0;
  F.open = e && live ? G.colossus.front() : live ? 0 : F.open + dt * 60; const road = smooth(.2, .6, W.fog) ** 1.5 * BANK.way + .012 * smooth(.05, .3, W.fog); F.way = F.mode === 2 ? 0 : damp(F.way, road, 1, dt);
  // the plain kind: near enough the same story, told with one number
  { const gap = F.open - F.away, k = bank * F.side * smooth(BANK.out, BANK.out - 450, F.away); F.sight = k < .01 ? 1e9 : lerp(870, gap > 0 ? 160 + gap * 1.25 : 160, k); }
  plain.value = F.mode === 1 ? smooth(260, 90, G.scene.fog.far) : 0; if (!air || !F.body) return; const u = air.u, sp = (W.speed ?? 3), dx = W.wind?.x || 0, dz = W.wind?.z || 0, drift = [.35, .6, .95]; [REPEAT, REPEAT / 4, REPEAT / 16].forEach((L, i) => { const d = D[i], k = dt * drift[i] / L; d.x = (d.x - (dx * .7 + [.8, -.5, .4][i]) * k + 1) % 1; d.y = (d.y - [.25, .5, .7][i] * k + 1) % 1; d.z = (d.z - (dz * .7 + [.3, .9, -.6][i]) * k + 1) % 1; }); u.uD1.value.copy(D[0]); u.uD2.value.copy(D[1]); u.uD3.value.copy(D[2]);
  const r = (a, o) => (((a + o) % REPEAT) + REPEAT) % REPEAT; u.uAt.value.set(r(cam.x, G.origin.x - G.origin.turn), r(cam.y, 0), r(cam.z, G.origin.z)); u.uC.value.set(mid.x - cam.x, mid.z - cam.z); u.uH.value = cam.y - G.height(cam.x + G.origin.x, cam.z + G.origin.z); u.uWay.value = F.way; u.uBank.value = bank * BANK.thick; u.uR.value = F.open; u.uBack.value = F.back; u.uDir.value.copy(dir); u.uMist.value = live && e && !W.calm ? .013 * smooth(.2, 1, F.back) * smooth(900, 700, F.away) : 0; u.uSpin.value = (u.uSpin.value + dt * .0021) % 1; [[u.uF1, 1021, 2, 8], [u.uF2, 408, 5, 15], [u.uF3, 146, 9, 22]].forEach(([f, L, down, inn]) => { f.value.x = (f.value.x + dt * down / L) % 1; f.value.y = (f.value.y + dt * inn / L) % 1; }); u.uOut.value = BANK.out;
  { const h = G.time - (G.colossus?.horn.at ?? -99); u.uPush.value = h > 0 && h < 20 ? F.back < 1 ? smooth(0, .3, h) * smooth(12, 6, h) : 0 : 0; } u.uFlash.value = W.flash || 0; u.uSun.value.copy(U.uSun.value.y > .02 ? U.uSun.value : NIGHT); near = damp(near, me.seat ? 2.7 : .4, 4, dt); u.uIn.value = near;
  const h = U.uHaze.value, l = h.r * .3 + h.g * .59 + h.b * .11; u.uCol.value.set(h.r, h.g, h.b).multiplyScalar(1.02); u.uDeep.value.set(.93, .97, 1.02).multiplyScalar(clamp(l * .9 + .38, .50, .66)); u.uGlow.value.set(.42, .21, .07).multiplyScalar(live ? .8 : 0);
  // lamps that shine into it: the middle of all that are lit
  if ((look -= dt) < 0) { look = 2; lamps = []; G.scene.traverseVisible(o => { if (o.isSpotLight) lamps.push(o); }); } let n = 0, k = 0; v.set(0, 0, 0); w.set(0, 0, 0); for (const L of lamps) if (L.visible && L.intensity > .5 && L.parent) { v.add(L.position); w.add(L.target.position).sub(L.position); n++; k = Math.max(k, L.intensity); }
  u.uBeamK.value = damp(u.uBeamK.value, n ? .85 * lerp(.07, 1, W.night ?? 0) : 0, 8, dt); if (n) { u.uLamp.value.copy(v.divideScalar(n)).sub(cam); u.uAim.value.copy(w.normalize()); }
} });
