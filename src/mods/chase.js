// V in a car: look at it from behind instead of from your seat. Everything is still done from the seat (p.eye, p.dir), only the camera stands somewhere else.
// G.chase is true while that is so: net.js then draws your own body, handview.js hides the two hands, player.js looks at nothing but the car itself.
import * as T from 'three';
import { G, LAYER, layers, system, get } from '../core.js';
import { input } from '../input.js';
import { clamp, damp } from '../lib.js';

const V = () => new T.Vector3(), f = V(), at = V(), dir = V(), e3 = new T.Euler(0, 0, 0, 'YXZ'), UP = V().set(0, 1, 0); let sat = '', want = false, head = null, far = 0;
const carOf = p => { const e = p?.seat && get(p.seat.to); return e?.def.parts || e?.def.ride ? e : null; };
system({ name: 'chase.keys', order: 4.5, frame() {
  const p = G.me, car = carOf(p); if (car && !p.dead && !input.owner && !G.view && input.pressed('KeyV')) { want = !want; head = null; }
  const S = car && car.def.seats(car)[p.seat.i], now = car ? car.id + '/' + p.seat.i : ''; if (p) p.back = !!S?.roof; if (now !== sat) { sat = now; if (S?.z === 'trunk') p.yaw = Math.PI; }      // in the boot you sit with your back to the car
  const was = G.chase; G.chase = !!(want && car && !p.dead && !G.view && !input.owner && !G.guns?.aims(p)) || !!G.dancing /* dance.js moves the camera itself */; if (was !== G.chase) document.body.classList.toggle('chase', G.chase);
} });
system({ name: 'chase', order: 10.5, frame(dt) {
  if (!G.chase) { head = null; return; } const p = G.me, car = carOf(p), c = G.cars?.[car?.state.body]; if (!car) return; const L = c?.L || (car.def.ride ? 2.6 : 4.5), H = c?.H || (car.def.ride ? 1.35 : 1.6);
  f.set(0, 0, 1).applyQuaternion(car.mesh.quaternion); if (Math.hypot(f.x, f.z) > .25) { const to = Math.atan2(f.x, f.z); if (head === null) { head = to; far = 0; } else head += Math.atan2(Math.sin(to - head), Math.cos(to - head)) * (1 - Math.exp(-7 * dt)); } else head ??= 0;      // the way the nose points, a little behind: no nodding and no rolling
  e3.set(-clamp(p.pitch + .2, -.32, 1.35), head + p.yaw + Math.PI, 0); G.camera.quaternion.setFromEuler(e3); dir.set(0, 0, 1).applyQuaternion(G.camera.quaternion); at.copy(car.mesh.position).addScaledVector(UP, H * .8 + .35);
  let d = L * .62 + 3.1; const h = G.phys.castRay(new G.R.Ray(at, dir), d + .3, true, undefined, layers(0xffff, LAYER.GROUND), undefined, car.body || undefined); if (h) d = Math.max(.6, h.timeOfImpact - .3); far = !far || d < far ? d : damp(far, d, 3, dt);
  const C = G.camera.position.copy(at).addScaledVector(dir, far), gy = G.height ? G.height(C.x + G.origin.x, C.z + G.origin.z) + .35 : -1e9; if (C.y < gy) C.y = gy;
} });
