// Cigarettes. A click with the packet in your hand lights one. It stays in the corner of your mouth, hands free, until it has burned down; another click throws it away.
// The host keeps what is left of it: `state.cig`, 1 to 0, on the smoker's satchel (pockets.js). So it is saved and everybody sees it. Glow, draws and smoke are made up by whoever is looking.
import * as T from 'three';
import { G, STEP, system, get, touch } from '../core.js';
import { PI, clamp, damp, smooth } from '../lib.js';
import { mouthOf } from '../art/cast.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), w = V(), tipAt = V(), ahead = V(), R = Math.random, BURN = 160, REST = 9, FILTER = .021, PAPER = .058;      // BURN: seconds one lasts. REST: what it does against being tired, all in all
const bag = p => G.pockets?.bag(p), left = p => p && !p.dead && !p.limp && bag(p)?.state.cig || 0, snd = (n, p, vol, pitch = 1) => G.sfx.play(n, p, vol, pitch);
const put = (B, n) => { B.state.cig = n; B.cigNow = n; touch(B); };
G.smokes = { left, use(e, p) {                                          // host: the click with the packet
  const B = bag(p); if (!B || p.dead || p.limp) return; if (B.state.cig > 0) { put(B, 0); return snd('sizzle', p.eye, .15, 1.3); }
  if (!(e.state.left > 0)) return; if (!--e.state.left) e.state.used = 1; touch(e); put(B, 1); snd('lighter', p.eye, .8);
} };

/* ---------- what it looks like: +z is away from the lips ---------- */
const unit = new T.CylinderGeometry(1, 1, 1, 10).rotateX(PI / 2).translate(0, 0, .5), stuff = (c, r = .9) => new T.MeshStandardMaterial({ color: c, roughness: r }), CORK = stuff('#c98d4e'), WHITE = stuff('#efeae0'), ASH = stuff('#8b8783', 1), COLD = new T.Color('#5a1206'), HOT = new T.Color('#ff7a26');
function cigarette() {
  const g = new T.Group(), part = (m, r) => { const o = new T.Mesh(unit, m); o.scale.set(r, r, 1); o.userData.ghost = true; o.raycast = () => {}; g.add(o); return o; }, filter = part(CORK, .0034), paper = part(WHITE, .0033), ember = part(new T.MeshBasicMaterial({ toneMapped: false }), .0032), ash = part(ASH, .0029); filter.scale.z = FILTER; paper.position.z = FILTER; ember.scale.z = .003; ash.scale.z = .005;
  return { g, tip: 0, set(n, glow) { const l = PAPER * clamp(n, .04, 1); paper.scale.z = l; ember.position.z = FILTER + l; ash.position.z = FILTER + l + .002; ash.scale.z = .003 + .004 * (1 - glow); ember.material.color.lerpColors(COLD, HOT, glow).multiplyScalar(.7 + glow * 1.6); this.tip = FILTER + l + .006; } };
}

/* ---------- smoke. Of somebody in a car it belongs to the car, or it would be gone through the back window at once ---------- */
const N = 150, S = Array.from({ length: N }, () => ({ t: 9, T: 1, on: null, p: V(), v: V(), s: 0, grow: 0, a: 0 })); let pts = null, si = 0, live = false;
function cloud() {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 3), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('look', new T.BufferAttribute(new Float32Array(N * 2), 2).setUsage(T.DynamicDrawUsage));
  pts = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { h: { value: 700 }, day: { value: 1 } }, vertexShader: 'attribute vec2 look; uniform float h; varying float a; void main(){ a = look.y; vec4 m = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * m; gl_PointSize = min(420., look.x * h * projectionMatrix[1][1] / max(.1, -m.z)); }',
    fragmentShader: 'uniform float day; varying float a; void main(){ float r = length(gl_PointCoord - .5) * 2., k = (1. - r * r) * smoothstep(1., .2, r) * a; if (k < .004) discard; gl_FragColor = vec4(vec3(.74, .76, .79) * day, k);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); pts.frustumCulled = false; pts.userData.ghost = true; pts.raycast = () => {}; pts.visible = false; G.scene.add(pts);
}
const way = new T.Quaternion();
function breathe(p, at, dir, sp, up, s, grow, a, life) {              // at and dir in the world
  const o = S[si = (si + 1) % N], car = p.seat && get(p.seat.to), m = car?.mesh; o.on = m ? car : null; o.p.copy(at); o.v.copy(dir).multiplyScalar(sp); o.v.x += (R() - .5) * sp * .35; o.v.z += (R() - .5) * sp * .35; if (m) { m.worldToLocal(o.p); o.v.applyQuaternion(way.copy(m.quaternion).invert()); } else if (p.vel) { o.v.x += p.vel.x * .8; o.v.z += p.vel.z * .8; } o.v.y += up; o.t = 0; o.T = life * (.8 + R() * .4); o.s = s; o.grow = grow; o.a = a; live = true;
}
function drift(dt) {
  if (!live) return; live = false; const P = pts.geometry.attributes.position, L = pts.geometry.attributes.look, W = G.weather?.wind, d = Math.exp(-1.8 * dt);
  for (let i = 0; i < N; i++) { const o = S[i]; if (o.t >= o.T || o.on?.gone) { L.setX(i, 0); L.setY(i, 0); continue; } live = true; o.t += dt; const wx = o.on ? 0 : (W?.x || 0) * .3, wz = o.on ? 0 : (W?.z || 0) * .3; o.v.x = wx + (o.v.x - wx) * d + Math.sin(G.time * 5 + i) * dt * .05; o.v.y = .13 + (o.v.y - .13) * d; o.v.z = wz + (o.v.z - wz) * d; o.p.addScaledVector(o.v, dt); v.copy(o.p); if (o.on) o.on.mesh.localToWorld(v); P.setXYZ(i, v.x, v.y, v.z); const k = Math.min(1, o.t / o.T); L.setXY(i, o.s + o.grow * o.t, o.a * Math.min(1, k * 8) * (1 - k) ** 1.4); }
  P.needsUpdate = L.needsUpdate = true; pts.visible = live; pts.material.uniforms.h.value = G.renderer.domElement.height / 2; pts.material.uniforms.day.value = 1 - .85 * clamp(G.weather?.night || 0);
}

/* ---------- who is smoking ---------- */
const who = new WeakMap(), mouths = [], rec = p => { let r = who.get(p); if (!r) who.set(p, r = { was: 0, t: 9, next: 0, glow: 0, wisp: 0, out: 0 }); return r; }; let own = null;
const mouth = n => { if (mouths[n] === undefined) { mouths[n] = null; mouthOf(n).then(m => { mouths[n] = m; }, () => {}); } return mouths[n]; };
function worn(p, n, r) {                                                // on the face of a figure: the others, and yourself in a mirror
  const c = p.crew; if (!c) return null; let k = c.cig; if (!n) { if (k) k.g.visible = false; return null; } if (!k) { const at = mouth(c.who), head = c.root.getObjectByName('head'); if (!at || !head) return null; k = c.cig = cigarette(); k.g.position.set(at[0], at[1], at[2] - .008); k.g.rotation.set(.16, .28, 0, 'YXZ'); k.g.scale.setScalar(1.3); head.add(k.g); } k.g.visible = true; k.set(n, r.glow); return k;
}
system({ name: 'smokes', order: 70.6, init() { cloud(); own = cigarette(); own.g.visible = false; G.scene.add(own.g); (G.ownHands ||= []).push(own.g); },
  fixed() {
    if (!G.host) return; for (const p of G.players.values()) { const B = bag(p); if (!(B?.state.cig > 0)) continue; if (p.dead || p.limp) { put(B, 0); continue; } const n = (B.cigNow ?? B.state.cig) - STEP / BURN; if (p.needs) p.needs.rest = Math.min(100, p.needs.rest + REST * STEP / BURN); if (n <= 0) { put(B, 0); if (R() < .4) snd('cough', p.eye, .6); } else if (B.state.cig - n > .03) put(B, +n.toFixed(3)); else B.cigNow = n; }
  },
  frame(dt) {
    dt = Math.min(dt, .1); own.g.visible = false; for (const p of G.players.values()) {
      const n = left(p), r = rec(p), me = p === G.me, k0 = worn(p, n, r); if (!n) { r.was = 0; continue; } if (!me && p.eye.distanceToSquared(G.me.eye) > 900) continue;
      if (!r.was) { r.t = 0; r.out = 0; } r.was = n; r.t += dt; if (r.t > r.next && r.t > 3) { r.t = 0; r.out = 0; r.next = 8 + R() * 7; snd('breath_in', p.eye, .22, 1.1); }      // a draw, and a second later it comes out again
      r.glow = damp(r.glow, r.t < 1.1 ? 1 : .28, r.t < 1.1 ? 5 : 2.5, dt); let k = k0; ahead.copy(p.dir);
      if (me && !G.chase) { k = own; if (!G.view && !G.noHands && !G.scoped) { const C = G.camera, g = own.g; g.visible = true; own.set(n, r.glow); g.quaternion.copy(C.quaternion).multiply(tilt.setFromEuler(eu.set(.10 - r.glow * .05 + Math.sin(G.time * 1.6) * .008, PI - .20, 0, 'YXZ'))); g.position.set(.022, -.080, -.080).applyQuaternion(C.quaternion).add(C.position); } }
      if (!k) continue; k.g.updateWorldMatrix(true, false); tipAt.set(0, 0, k.tip).applyMatrix4(k.g.matrixWorld); if ((r.wisp -= dt) < 0) { r.wisp = .07; breathe(p, tipAt, ahead, me ? .16 : .03, .10, .005, .030, .30, 1.7); }
      if (r.t > 1.7 && r.t < 2.5) { if (!r.out) { r.out = .001; snd('breath_out', p.eye, .28, 1.05); } if ((r.out -= dt) < .001) { r.out = .05; w.set(0, 0, -.01).applyMatrix4(k.g.matrixWorld); w.addScaledVector(ahead, .05); breathe(p, w, ahead, .9, -.05, .03, .16, .17, 1.9); } }
    } drift(dt);
  } });
const tilt = new T.Quaternion(), eu = new T.Euler();
