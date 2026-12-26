// The mirrors of cars show what is behind them: the one under the windscreen and the one outside. Every mirror hangs so that the driver looks straight back in it; lean over and the picture moves along, knock the outside one round and it shows something else.
// Only mirrors of the car you sit in (or stand next to) that are in your picture cost anything: one of them is drawn small every other frame, with everything that is already there. In the one inside you see yourself, too.
import * as T from 'three';
import { G, system, get, on } from '../core.js';

const V = () => new T.Vector3(), a = V(), b = V(), d = V(), n = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), UP = new T.Vector3(0, 1, 0), known = new Map(), box = new T.Frustum(), view = new T.Matrix4(), cam = new T.PerspectiveCamera(20, 1, .06, 1000);
const KIND = { in: { h: 128, fov: 15, side: 0, down: -.02 }, out: { h: 176, fov: 25, side: .13, down: -.06 } };      // picture lines; how much of the world is in it, in degrees up and down; how far it looks away from the car and to the ground
const paint = () => new T.ShaderMaterial({ uniforms: { tM: { value: null }, uCrack: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D tM;uniform float uCrack;
  void main(){vec2 p=vec2(1.-u.x,u.y),o=p-vec2(.62,.4);float k=0.;if(uCrack>.5){float w=atan(o.y,o.x)*1.6+length(o)*1.3,s=floor(w),f=fract(w);p+=(fract(sin(vec2(s,s+7.)*12.9)*437.5)-.5)*.09;k=smoothstep(.06,.0,min(f,1.-f)*length(o)*1.6);}
  vec3 c=texture2D(tM,p).rgb*vec3(.90,.95,.94)+.012;vec2 e=abs(u-.5)*2.;c*=1.-.35*smoothstep(.86,1.,max(e.x,e.y));gl_FragColor=vec4(mix(c,vec3(.75,.8,.8),k*.7),1.);}` });
function target(w, h) { const t = new T.WebGLRenderTarget(w, h, { samples: 2, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); t.isXRRenderTarget = true; t.texture.colorSpace = T.SRGBColorSpace; t.texture.internalFormat = 'RGBA8'; return t; }      // like the big picture in look.js, so that no shader has to be made a second time
const eyeOf = c => { const s = (c.def.seats0 || c.def.seats)(c)[0].at; return known.get(c.id)?.eye || a.set(s[0], s[1] + .62, s[2]); };

function glasses(c) {                                                    // the two of this car: [mesh, kind, the part it belongs to]
  const l = [], m = c.mesh.getObjectByName('mirrorGlass'), P = c.rt?.slots.mirror, o = P?.mesh.getObjectByName('mirrorGlass'); if (o) l.push([o, 'out', P]); if (m && m !== o) l.push([m, 'in', null]); return l;
}
function setUp(g, kind, c, part) {                                       // which way it hangs: halfway between the driver's eye and the road behind
  const K = KIND[kind], R = Math.round(K.h * g.userData.ratio), s = g.userData.seen = { t: target(R, K.h), old: g.material, n: V(), car: c.id }; g.material = paint(); g.material.uniforms.tM.value = s.t.texture; c.mesh.updateWorldMatrix(true, true);
  const at = c.mesh.worldToLocal(g.getWorldPosition(b)), k = Math.sign(at.x) || 1; s.n.copy(eyeOf(c)).sub(at).normalize().add(d.set(K.side * k, K.down, -1).normalize()).normalize(); g.getWorldQuaternion(q).premultiply(c.mesh.getWorldQuaternion(q2).invert()); if (part?.state.turn) q.multiply(q2.setFromAxisAngle(UP, -part.state.turn)); s.n.applyQuaternion(q.invert()); return s;
}
function forget(g) { const s = g.userData.seen; if (!s) return; s.t.dispose(); g.material.dispose(); g.material = s.old; g.userData.seen = null; live.delete(g); }
const live = new Set(); let turn = 0, frame = 0;
function draw(g, kind, c) {
  const s = g.userData.seen, K = KIND[kind], R = G.renderer, was = R.getRenderTarget(), sh = R.shadowMap.autoUpdate, me = G.me, hands = G.ownHands || [], on1 = hands.map(h => h.visible), own = me.crew?.root;
  g.getWorldPosition(b); d.copy(b).sub(G.camera.position).normalize(); n.copy(s.n).applyQuaternion(g.getWorldQuaternion(q)); d.addScaledVector(n, -2 * d.dot(n)); if (d.dot(n) < 0) d.negate(); cam.position.copy(b).addScaledVector(n, .02); cam.up.set(0, 1, 0).applyQuaternion(c.mesh.quaternion); cam.lookAt(a.copy(cam.position).add(d)); cam.fov = K.fov; cam.aspect = g.userData.ratio; cam.near = kind === 'in' ? .05 : .09; cam.far = G.camera.far; cam.updateProjectionMatrix();
  for (const h of hands) h.visible = false; g.visible = false; if (own && kind === 'in') own.visible = true; R.shadowMap.autoUpdate = false; R.setRenderTarget(s.t); R.render(G.scene, cam); R.setRenderTarget(was); R.shadowMap.autoUpdate = sh; g.visible = true; hands.forEach((h, i) => { h.visible = on1[i]; }); if (own && !G.chase) own.visible = false; s.done = true;
}
G.mirrors = { live, glasses, KIND };
on('remove', e => { known.delete(e.id); for (const g of [...live]) if (g.userData.seen?.car === e.id) forget(g); });
system({ name: 'mirrors', order: 99, frame() {                           // last of all: the head is where it will be in the picture
  const p = G.me; if (p?.crew && !G.chase) p.crew.root.visible = false; if (!p || G.view) { G.mirror = false; return; } frame++; let c = p.seat && get(p.seat.to); if (!c?.def.parts) { c = null; if (!p.dead && !p.seat) { let best = 9; for (const e of G.ents.values()) if (e.def.parts && e.rt) { const r = e.p.distanceToSquared(p.eye); if (r < best) { best = r; c = e; } } } }
  if (c && p.seat?.i === 0 && !known.has(c.id) && !p.lean && !G.chase && Math.abs(p.yaw) < .5) known.set(c.id, { eye: c.mesh.worldToLocal(G.camera.position.clone()) });
  const C = G.camera; let inside = false; const see = []; if (c && C.position.distanceToSquared(c.p) < 64) { C.updateMatrixWorld(); box.setFromProjectionMatrix(view.multiplyMatrices(C.projectionMatrix, C.matrixWorldInverse)); for (const [g, kind, part] of glasses(c)) { if (!g.userData.seen) { setUp(g, kind, c, part); live.add(g); } g.updateWorldMatrix(true, false); g.getWorldPosition(b); if (kind === 'in' && p.seat) inside = true; d.set(0, 0, 1).applyQuaternion(g.getWorldQuaternion(q)); if (b.distanceToSquared(C.position) > 16 || d.dot(a.copy(C.position).sub(b)) <= 0) continue; g.geometry.boundingSphere || g.geometry.computeBoundingSphere(); if (!box.intersectsObject(g)) continue; g.material.uniforms.uCrack.value = part && (part.state.hp ?? 1) < .55 ? 1 : 0; see.push([g, kind]); } }
  for (const g of [...live]) if (!c || g.userData.seen.car !== c.id || !g.parent) forget(g);
  G.mirror = inside && see.some(s => s[1] === 'in'); if (!see.length) return; const fresh = see.find(s => !s[0].userData.seen.done), every = (G.lines || 1200) < 1200 ? 3 : 2; if (fresh) draw(...fresh, c); else if (frame % every === 0) { turn++; draw(...see[turn % see.length], c); }
} });
