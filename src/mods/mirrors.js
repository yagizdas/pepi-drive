// The mirrors of cars show what is behind them: the one under the windscreen and the one outside. Every mirror hangs so that the driver looks straight back in it; lean over and the picture moves along, knock the outside one round and it shows something else.
// Look at one and hold the left button: the mouse turns it (state.turn, state.tip on the outside one, state.mir on the car for the one inside), friends see it. The mirrors over washbasins (ornate_mirror_01) reflect, too: true to the place you stand.
// Only mirrors of the car you sit in (or stand next to) that are in your picture cost anything: one of them is drawn small every other frame, with everything that is already there. In the one inside you see yourself, too.
import * as T from 'three';
import { G, system, get, on, act } from '../core.js';
import { input } from '../input.js';
import { clamp } from '../lib.js';

const V = () => new T.Vector3(), a = V(), b = V(), d = V(), n = V(), q = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4(), eul = new T.Euler(), known = new Map(), box = new T.Frustum(), view = new T.Matrix4(), cam = new T.PerspectiveCamera(20, 1, .06, 1000);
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
  const bent = part ? part.mesh : g.parent, was = bent.quaternion.clone(); if (part) bent.quaternion.multiply(q2.setFromEuler(eul.set(part.state.tip || 0, part.state.turn || 0, 0, 'YXZ')).invert()); else if (bent.userData.base) bent.quaternion.setFromEuler(eul.set(...bent.userData.base, 0, 'YXZ')); bent.updateWorldMatrix(true, true);      // as it hung before anybody turned it
  const at = c.mesh.worldToLocal(g.getWorldPosition(b)), k = Math.sign(at.x) || 1; s.n.copy(eyeOf(c)).sub(at).normalize().add(d.set(K.side * k, K.down, -1).normalize()).normalize(); g.getWorldQuaternion(q).premultiply(c.mesh.getWorldQuaternion(q2).invert()); s.n.applyQuaternion(q.invert()); bent.quaternion.copy(was); bent.updateWorldMatrix(true, true); return s;
}
function forget(g) { const s = g.userData.seen; if (!s) return; s.t.dispose(); g.material.dispose(); g.material = s.old; g.userData.seen = null; live.delete(g); }
const live = new Set(); let turn = 0, frame = 0;
function draw(g, kind, c) {
  const s = g.userData.seen, K = KIND[kind], R = G.renderer, was = R.getRenderTarget(), sh = R.shadowMap.autoUpdate, me = G.me, hands = G.ownHands || [], on1 = hands.map(h => h.visible), own = me.crew?.root;
  g.getWorldPosition(b); d.copy(b).sub(G.camera.position).normalize(); n.copy(s.n).applyQuaternion(g.getWorldQuaternion(q)); d.addScaledVector(n, -2 * d.dot(n)); if (d.dot(n) < 0) d.negate(); cam.position.copy(b).addScaledVector(n, .02); cam.up.set(0, 1, 0).applyQuaternion(c.mesh.quaternion); cam.lookAt(a.copy(cam.position).add(d)); cam.fov = K.fov; cam.aspect = g.userData.ratio; cam.near = kind === 'in' ? .05 : .09; cam.far = G.camera.far; cam.updateProjectionMatrix();
  for (const h of hands) h.visible = false; g.visible = false; if (own && kind === 'in') own.visible = true; R.shadowMap.autoUpdate = false; R.setRenderTarget(s.t); R.render(G.scene, cam); R.setRenderTarget(was); R.shadowMap.autoUpdate = sh; g.visible = true; hands.forEach((h, i) => { h.visible = on1[i]; }); if (own && !G.chase) own.visible = false; s.done = true;
}
/* ---------- turning one by hand ---------- */
let hand = null; const caster = new T.Raycaster(); caster.far = 1.9;
// from the seat the outside one is behind the side window: what one looks at is the glass, or nothing at all when it is wound down
function through(p) { const c = p.seat && get(p.seat.to), P = c?.rt?.slots?.mirror, L = p.look; if (!P || L?.mesh && !L.mesh.userData.glass) return L; caster.set(p.eye, p.dir); const h = caster.intersectObject(P.mesh, true).find(h => h.object.visible); return h ? { e: P, zone: 'mirror', p: h.point } : L; }
const aimAt = p => { if (!p.look && !p.seat) return null; const L = through(p), e = L?.e; if (!e || p.held || p.dead || p.load || p.lean || G.chase || !L.p || p.eye.distanceToSquared(L.p) > 3.2) return null; if (e.kind === 'mirror' && L.zone === 'mirror' && get(e.mount?.to)?.def.parts) return { e, now: () => [e.state.turn || 0, e.state.tip || 0], put(a) { e.state.turn = a[0]; e.state.tip = a[1]; }, max: [1.3, .5] }; if (e.def.parts && L.zone === 'innerMirror' && p.seat?.to === e.id) return { e, now: () => e.state.mir || [0, 0], put(a) { e.state.mir = a; }, max: [.9, .5] }; return null; };
(G.handy ||= []).push((p, L, held, list) => { const o = hand || aimAt(p); if (!o) return; for (let i = list.length; i--;) if (list[i].key === 'Mouse0') list.splice(i, 1); list.push({ key: 'Mouse0', icon: 'turn', hold: 9, text: 'Turn the mirror', id: 'aim', e: o.e, shown: 1 }); });
// the hand is on its edge, or on the pane if the window is up
function grip(p) {
  const out = hand.e.kind === 'mirror', o = (out ? hand.e.mesh : hand.e.mesh.getObjectByName('innerMirror'))?.getObjectByName('mirrorGlass'); if (!o) return; o.geometry.boundingBox || o.geometry.computeBoundingBox(); const B = o.geometry.boundingBox; o.updateWorldMatrix(true, false); o.getWorldPosition(a); b.copy(a).sub(p.eye); d.crossVectors(b, G.camera.up).normalize(); const left = out && d.dot(n.set(1, 0, 0).applyQuaternion(p.seat ? get(p.seat.to).mesh.quaternion : hand.e.mesh.quaternion)) < 0 && !!p.seat, s = left ? 1 : -1, w = (B.max.x - B.min.x) / 2;
  a.addScaledVector(d, -s * w * .75).addScaledVector(G.camera.up, -(B.max.y - B.min.y) * .55); b.copy(a).sub(p.eye); if (p.seat && out) { caster.set(p.eye, b.clone().normalize()); const h = caster.intersectObject(get(p.seat.to).mesh, true).find(h => h.object.visible && h.object.userData.glass && h.object.name === 'window' && h.object.scale.y > .02); if (h && h.distance < b.length()) a.copy(h.point).addScaledVector(b.normalize(), -.02); }
  G.reach = { s, p: a.clone(), n: p.dir.clone().negate(), key: 'mirror', t: G.time, in: p.seat ? get(p.seat.to) : null };
}
G.adjust = (p, dx, dy) => {                                             // player.js asks before it turns the head
  if (hand && (!input.held('Mouse0') || input.owner || hand.e.gone || p.dead)) { act(hand.e, 'aim', hand.a); hand = null; } if (!hand && !input.owner && input.pressed('Mouse0')) { hand = aimAt(p); if (hand) { hand.a = [...hand.now()]; hand.t = 0; } } if (!hand) return false;
  const M = hand.max; if (dx || dy) { hand.a = [clamp(hand.a[0] + dx * .0011, -M[0], M[0]), clamp(hand.a[1] - dy * .0011, -M[1], M[1])].map(v => +v.toFixed(4)); hand.new = true; if (G.time - (hand.s || 0) > .35) { hand.s = G.time; G.sfx.play('squeak', p.eye, .12, 1.7); } } hand.put(hand.a); grip(p); if (hand.new && G.time - hand.t > .12) { hand.t = G.time; hand.new = false; act(hand.e, 'aim', hand.a); } return true;
};

/* ---------- the mirror over a washbasin: the nearest one that is in the picture. The eye is put behind the wall, and looks out through the glass as through a window ---------- */
const NAME = 'ornate_mirror_01', GW = .43, GH = .69, GY = .372, wall = { m: null, t: null, look: 0, at: null }, wm = new T.Matrix4(), X = V(), Y = V(), N = V(), O = V();
const pane = () => { const w = GW / 2, h = GH / 2, r = .15, s = new T.Shape(); s.moveTo(-w, -h); s.lineTo(w, -h); s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h); s.lineTo(r - w, h); s.quadraticCurveTo(-w, h, -w, h - r); const g = new T.ShapeGeometry(s, 8), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / GW + .5, p.getY(i) / GH + .5); return g; };      // round at the top, like its frame
function washing(p) {                                                  // is there one? Searched twice a second, its matrix is asked for every time
  const C = G.camera; if (p.seat || !G.places?.live) return false; if ((wall.look -= 1) < 0) { wall.look = 24; wall.at = null; let best = 30; for (const q of G.places.live.values()) if (q.b?.models && q.far < 60) for (const o of q.b.models) if (o.name === NAME) { q.root.updateMatrixWorld(); const r = b.setFromMatrixPosition(wm.multiplyMatrices(q.root.matrixWorld, o.m)).distanceToSquared(C.position); if (r < best) { best = r; wall.at = [q, o.m]; } } }
  const show = !!wall.at; if (wall.m) wall.m.visible = show; if (!show) return false; if (!wall.m) { wall.m = new T.Mesh(pane(), paint()); wall.t = target(256, Math.round(256 * GH / GW)); wall.m.material.uniforms.tM.value = wall.t.texture; wall.m.userData.ghost = true; wall.m.matrixAutoUpdate = false; wall.m.raycast = () => {}; G.scene.add(wall.m); }
  if (!wall.at[0].root) { wall.at = null; return false; }              // the building has just been put away
  wall.m.matrix.multiplyMatrices(wall.at[0].root.matrixWorld, wall.at[1]).multiply(wm.makeTranslation(0, GY, .0145)); wall.m.matrixWorld.copy(wall.m.matrix); wall.m.matrixWorldNeedsUpdate = false; wall.m.matrixWorld.extractBasis(X, Y, N); wall.k = [X.length(), Y.length()]; X.normalize(); Y.normalize(); N.normalize(); O.setFromMatrixPosition(wall.m.matrixWorld);
  const d0 = a.copy(C.position).sub(O).dot(N); return d0 > .03 && box.intersectsObject(wall.m);
}
function drawWall() {
  const R = G.renderer, was = R.getRenderTarget(), sh = R.shadowMap.autoUpdate, me = G.me, hands = G.ownHands || [], on1 = hands.map(h => h.visible), own = me.crew?.root, C = G.camera, dist = a.copy(C.position).sub(O).dot(N), w2 = GW * wall.k[0] / 2, h2 = GH * wall.k[1] / 2;
  cam.position.copy(C.position).addScaledVector(N, -2 * dist); m4.makeBasis(d.copy(X).negate(), Y, n.copy(N).negate()); cam.quaternion.setFromRotationMatrix(m4); cam.updateMatrixWorld(true); a.copy(O).sub(cam.position); const x = a.dot(d), y = a.dot(Y), near = dist + .02, k = near / dist; cam.near = near; cam.far = 90; cam.projectionMatrix.makePerspective((x - w2) * k, (x + w2) * k, (y + h2) * k, (y - h2) * k, near, 90); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  for (const h of hands) h.visible = false; wall.m.visible = false; if (own) own.visible = true; R.shadowMap.autoUpdate = false; R.setRenderTarget(wall.t); R.render(G.scene, cam); R.setRenderTarget(was); R.shadowMap.autoUpdate = sh; wall.m.visible = true; hands.forEach((h, i) => { h.visible = on1[i]; }); if (own && !G.chase) own.visible = false; wall.done = true;
}
G.mirrors = { live, glasses, KIND, wall };
on('remove', e => { known.delete(e.id); for (const g of [...live]) if (g.userData.seen?.car === e.id) forget(g); });
system({ name: 'mirrors', order: 99, frame() {                           // last of all: the head is where it will be in the picture
  const p = G.me; if (p?.crew && !G.chase) p.crew.root.visible = false; if (!p || G.view) { G.mirror = false; return; } frame++; let c = p.seat && get(p.seat.to); if (!c?.def.parts) { c = null; if (!p.dead && !p.seat) { let best = 9; for (const e of G.ents.values()) if (e.def.parts && e.rt) { const r = e.p.distanceToSquared(p.eye); if (r < best) { best = r; c = e; } } } }
  if (c && p.seat?.i === 0 && !known.has(c.id) && !p.lean && !G.chase && Math.abs(p.yaw) < .5) known.set(c.id, { eye: c.mesh.worldToLocal(G.camera.position.clone()) });
  const C = G.camera; C.updateMatrixWorld(); box.setFromProjectionMatrix(view.multiplyMatrices(C.projectionMatrix, C.matrixWorldInverse)); if (washing(p)) { G.mirror = true; for (const g of [...live]) forget(g); if (!wall.done || frame % 2 === 0) drawWall(); return; } wall.done = false;
  let inside = false; const see = []; if (c && C.position.distanceToSquared(c.p) < 64) { for (const [g, kind, part] of glasses(c)) { if (!g.userData.seen) { setUp(g, kind, c, part); live.add(g); } g.updateWorldMatrix(true, false); g.getWorldPosition(b); if (kind === 'in' && p.seat) inside = true; d.set(0, 0, 1).applyQuaternion(g.getWorldQuaternion(q)); if (b.distanceToSquared(C.position) > 16 || d.dot(a.copy(C.position).sub(b)) <= 0) continue; g.geometry.boundingSphere || g.geometry.computeBoundingSphere(); if (!box.intersectsObject(g)) continue; g.material.uniforms.uCrack.value = part && (part.state.hp ?? 1) < .55 ? 1 : 0; see.push([g, kind]); } }
  for (const g of [...live]) if (!c || g.userData.seen.car !== c.id || !g.parent) forget(g);
  G.mirror = inside && see.some(s => s[1] === 'in'); if (!see.length) return; const fresh = see.find(s => !s[0].userData.seen.done), every = (G.lines || 1200) < 1200 ? 3 : 2; if (fresh) draw(...fresh, c); else if (frame % every === 0) { turn++; draw(...see[turn % see.length], c); }
} });
