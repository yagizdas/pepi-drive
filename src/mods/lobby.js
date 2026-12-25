// The place behind the main menu: an evening beside the road, your car as it really stands there, and everybody who is on the trip. The world itself is not drawn and not running meanwhile.
//   G.lobby.set(on, close)   close: the camera goes up to your own character      G.lobby.hello()   a new character says hello
import * as T from 'three';
import { G, system } from '../core.js';
import { makePerson } from '../art/people.js';
import { kit, clamp, damp, hash, vnoise, smooth, PI } from '../lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), camera = new T.PerspectiveCamera(34, 1, .05, 1500), at = V(0, 1.2, 6), eye = V(0, 1.4, 0), mouse = { x: 0, y: 0 }; let scene = null, on = false, near = false, car = null, carOf = 0, t = 0, seek = 0, lamp = null; const crew = new Map();
const SPOT = [[-1.15, 5.2, -.12], [-.1, 6.9, .1], [-2.5, 6.1, -.2], [.75, 8.2, .16], [-.85, 8.3, .02], [1.75, 9.7, .2]];                     // you, then your friends; screen left is +x
const hill = (x, z) => { const r = Math.abs(x - 6); return vnoise(x * .013 + 9, z * .009, 4) * 26 * smooth(26, 150, r) + (vnoise(x * .16, z * .16, 7) - .5) * .5 * smooth(4, 12, r); };
function build() {
  scene = new T.Scene(); scene.fog = new T.Fog('#dd8f56', 40, 620);
  const sky = new T.Mesh(new T.SphereGeometry(1000, 32, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, toneMapped: false, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=(projectionMatrix*modelViewMatrix*vec4(position,1.)).xyww;}',
    fragmentShader: 'varying vec3 d;void main(){vec3 n=normalize(d);float h=max(n.y,0.);vec3 c=mix(vec3(.96,.56,.27),vec3(.86,.42,.30),smoothstep(0.,.12,h));c=mix(c,vec3(.45,.27,.38),smoothstep(.08,.34,h));c=mix(c,vec3(.13,.12,.24),smoothstep(.3,.85,h));float s=max(dot(n,normalize(vec3(.22,.045,1.))),0.);c+=vec3(1.,.62,.25)*(pow(s,420.)*1.1+pow(s,26.)*.38);gl_FragColor=vec4(min(c,vec3(1.,.74,.42)),1.);}' })); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
  const g = new T.PlaneGeometry(700, 900, 140, 180).rotateX(-PI / 2).translate(0, 0, 400), P = g.attributes.position; for (let i = 0; i < P.count; i++) P.setY(i, hill(P.getX(i), P.getZ(i)));
  const land = kit(); land.add(g, p => { const n = vnoise(p.x * .3, p.z * .3, 2) * .5 + vnoise(p.x * 1.7, p.z * 1.7, 3) * .5; return new T.Color('#b9814f').lerp(new T.Color('#8f5f3b'), n); }); const L = land.mesh('matte'); L.castShadow = false; scene.add(L);
  const k = kit(), road = p => { const n = vnoise(p.x * 2.4, p.z * .8, 5); return new T.Color('#4b4340').lerp(new T.Color('#5d534c'), n); }; k.add(new T.BoxGeometry(6.6, .1, 620, 8, 1, 200), road, 6, .02, 300); for (let i = 0; i < 60; i++) k.box(.13, .012, 2.6, '#d8c9a4', 6, .075, i * 8 + 1);
  for (let i = 0; i < 14; i++) { const z = 34 + i * 34, x = -4.5 - hash(i, 2) * .6; k.cyl(.09, .13, 7, '#4a3527', x, 3.4, z, 0, 0, (hash(i, 3) - .5) * .1).box(1.7, .1, .1, '#4a3527', x, 6.5, z); }
  for (let i = 0; i < 70; i++) { const x = (hash(i, 5) - .5) * 70 + 2, z = 6 + hash(i, 6) * 70, r = .08 + hash(i, 7) ** 3 * .6; if (Math.abs(x - 6) < 4.2 || z < 12 && x > -4.5) continue; k.ball(r, hash(i, 8) > .5 ? '#7c5238' : '#9a6a46', x, hill(x, z) + r * .2, z, [1.3, .7, 1], 7); }
  for (let i = 0; i < 46; i++) { const x = (hash(i, 11) - .5) * 44, z = 7 + hash(i, 12) * 46; if (Math.abs(x - 6) < 4 || z < 10 && x > -3.5 && x < 3) continue; for (let j = 0; j < 6; j++) k.box(.012, .3 + hash(i, j) * .25, .012, '#8d7a45', x + (hash(i, j, 3) - .5) * .25, hill(x, z) + .16, z + (hash(i, j, 4) - .5) * .25, (hash(i, j, 5) - .5) * .7, 0, (hash(i, j, 6) - .5) * .7); }
  k.box(.22, 1.05, .17, '#d9d2bf', 2.2, .5, 24).box(.226, .13, .176, '#d9772b', 2.2, .2, 24); const far = kit(); far.box(34, 30, 26, '#5d3f3a', 24, 26, 560).box(20, 18, 18, '#543732', 26, 50, 560).box(4, 46, 4, '#4c312e', 14, 60, 556).box(44, 4, 6, '#4c312e', 24, 40, 545).box(8, 24, 8, '#4c312e', 12, 10, 560).box(8, 24, 8, '#4c312e', 36, 10, 560);
  const K = k.mesh('matte'), F = far.mesh('matte'); F.castShadow = false; scene.add(K, F); lamp = new T.Mesh(new T.SphereGeometry(2.4, 12, 8), new T.MeshBasicMaterial({ color: '#ffb347', fog: false, toneMapped: false })); lamp.position.set(14, 84, 552); scene.add(lamp);
  scene.add(new T.HemisphereLight('#ffc9a0', '#6b4636', 1.15)); const sun = new T.DirectionalLight('#ffb070', 3.2); sun.position.set(9, 6, 24); sun.target.position.set(-1, 0, 6); scene.add(sun, sun.target);
  const key = new T.DirectionalLight('#fff0dc', 2.5); key.position.set(4.5, 6.5, -3); key.target.position.set(-1, .5, 6.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0005; key.shadow.normalBias = .02; Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 24 }); scene.add(key, key.target);
  const pm = new T.PMREMGenerator(G.renderer), e = new T.Scene(), s2 = sky.clone(); s2.material = sky.material; e.add(s2); scene.environment = pm.fromScene(e, 0, .1, 2000).texture; scene.environmentIntensity = .45; pm.dispose();
}
function park() {                                                      // a picture of the real car, with everything that is on it and missing from it
  let best = null, bd = 1e9; for (const e of G.ents.values()) if (e.def.parts && e.def.tags.includes('car') && !e.mount && e.mesh && G.me) { const d = e.p.distanceTo(G.me.pos); if (d < bd) { bd = d; best = e; } } if (!best) return; if (car) scene.remove(car); carOf = best.id; car = best.mesh.clone(true); car.traverse(o => { if (o.isLight || o.isPoints || o.isSprite) o.visible = false; delete o.userData.ent; });
  car.position.set(-3.3, 0, 9.6); car.rotation.set(0, PI + .62, 0); car.updateMatrixWorld(true); const B = new T.Box3(), b = new T.Box3(); car.traverse(o => { if (o.isMesh && o.visible && !o.material.transparent && o.geometry.attributes.position?.count > 20) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); B.union(b.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld)); } }); if (Number.isFinite(B.min.y)) car.position.y = clamp(-B.min.y, -1, 2); scene.add(car);
}
function people(dt) {
  const S = G.net, here = S?.here?.() || [0], mine = S?.slot ?? 0, list = [mine, ...here.filter(i => i !== mine)]; for (const [i, c] of crew) if (!list.includes(i)) { c.p.root.removeFromParent(); crew.delete(i); }
  list.forEach((i, n) => {
    const who = i === mine ? G.who : S.cast[i] ?? i; let c = crew.get(i); if (!c || c.p.who !== who) { c?.p.root.removeFromParent(); const p = makePerson(who); scene.add(p.root); c = { p, hi: c || i !== mine ? 1.9 : 0, yaw: 0, pitch: 0, o: { vx: 0, vz: 0, hands: [null, null], yaw: 0, pitch: 0 }, hand: V() }; crew.set(i, c); }
    const [x, z, r] = SPOT[n]; c.p.root.position.set(x, hill(x, z) + .01, z); c.p.root.rotation.y = PI + r; const w = G.time * .7 + n * 2 + t; c.hi = Math.max(0, c.hi - dt); c.yaw = damp(c.yaw, i === mine ? clamp(-mouse.x * .5 + .05, -.7, .7) : Math.sin(w * .5) * .4, 5, dt); c.pitch = damp(c.pitch, i === mine ? clamp(mouse.y * .22, -.3, .3) : 0, 5, dt); c.o.yaw = c.yaw; c.o.pitch = c.pitch;
    c.o.hands[1] = c.hi > 0 ? c.hand.set(-.56 + Math.sin(t * 13) * .09, 1.28, .2) : null; c.p.pose(c.o, dt);
  });
}
const view = { scene: null, camera }; addEventListener('mousemove', e => { mouse.x = e.clientX / innerWidth * 2 - 1; mouse.y = e.clientY / innerHeight * 2 - 1; });
G.lobby = { get on() { return on; }, crew,
  set(want, close = false) { near = close; if (want === on) return; if (want && G.view && G.view !== view) return; on = want; document.body.classList.toggle('lobby', on); if (on) { if (!scene) build(); view.scene = scene; G.view = view; seek = 0; cut(false); } else { if (G.view === view) G.view = null; cut(true); } },
  hello() { const c = crew.get(G.net?.slot ?? 0); if (c) c.hi = 1.9; } };
let first = true; function cut(out) { const a = innerWidth / innerHeight, k = near ? 1 : 0; if (!out || first) { eye.copy(goalEye(k, a)); at.copy(goalAt(k, a)); first = false; } }
const ge = V(), ga = V(), wide = a => clamp((1.78 - a) / .9);                                             // a narrow window: step back, and more to the middle
function goalEye(k, a) { return ge.set(k ? -.75 : .35, k ? 1.12 : 1.22, k ? 2.05 - wide(a) : -.6 - wide(a) * 3); }
function goalAt(k, a) { return ga.set((k ? -.6 : -.35) - wide(a) * .4, k ? .92 : 1.12, 7); }
system({ name: 'lobby', order: 12, frame(dt) {
  if (!on) return; if (G.view !== view) { if (G.view) return; G.view = view; } t += dt; if ((seek -= dt) < 0) { seek = 1.5; if (!car || !G.ents.has(carOf)) park(); } people(dt); const a = innerWidth / innerHeight, k = near ? 1 : 0; eye.lerp(goalEye(k, a), 1 - Math.exp(-4.5 * dt)); at.lerp(goalAt(k, a), 1 - Math.exp(-4.5 * dt));
  camera.aspect = a; camera.position.set(eye.x + Math.sin(t * .21) * .05 - mouse.x * .06, eye.y + Math.sin(t * .17) * .02, eye.z); camera.lookAt(at); camera.updateProjectionMatrix(); lamp.visible = t % 2.4 < .5;
} });
