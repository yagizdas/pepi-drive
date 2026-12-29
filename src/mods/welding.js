// Welding by hand. A welder (item, 10 rods, each finished weld uses one, then it breaks) in a pocket, the thing itself in the hands, E on the bodywork: it stands where it will be and the eyes come close.
// The mouse leads the flame along the seam, the button burns. Each piece of the seam glows and fills; staying on one spot burns through. No meters: what you see is how good it is. E stops, more than half of a seam is enough to hold.
//   G.welding.begin({ p, e: what is held, to: what it goes on, at: { pos, rot, wl } from rig.js, send(weld) })   or with plate: 'n' | 't' | 'l' | 'r' in place of `at` for scrap (weld.js)
//   weld = { b: nine points of the seam in the thing's own axes, w: '1021…' one digit a piece (0 open, 1 good, 2 burnt through), q: how good, 0..1 }. rig.js keeps it in state.wl, seam(wl) draws it from then on.
//   G.welding.use(p) runs on the host: takes one rod out of p's welder, false if there is none.   Tests: G.rig.auto = true welds as before, without a welder and without a seam
import * as T from 'three';
import { G, system, on, emit, get, touch, remove } from '../core.js';
import { input } from '../input.js';
import { clamp, damp, lerp, smooth, kit, PI } from '../lib.js';
import { CARS } from '../cardata.js';
import { K } from '../carwreck.js';
import { weldMesh } from '../art/weld.js';
import { propModel } from '../art/props.js';

export const RODS = 10; const ENOUGH = .5, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = () => new T.Quaternion(), a = V(), b = V(), c = V(), d = V(), X = V(), U = V(), F = V(), q = Q(), m4 = new T.Matrix4(), I4 = new T.Matrix4(), ray = new T.Raycaster(), rand = Math.random, fine = n => +n.toFixed(3), snd = (n, p, v = 1, r = 1) => G.sfx.play(n, p, v, r);

/* ---------- the welder ---------- */
const full = e => e?.kind === 'welder' && !e.gone && e.state.left > 0;
function find(p) { if (!p) return null; const h = get(p.held); if (full(h)) return h; let best = null; for (const e of G.pockets?.bag(p)?.items || []) if (full(e) && (!best || e.state.left < best.state.left)) best = e; return best; }      // the one that is nearly used up first
function use(p) {
  const w = find(p); if (!w) return false; w.state.left--; touch(w); if (w.state.left > 0) return true;
  const B = G.pockets?.bag(p); if (p.held === w.id) p.held = null; remove(w); if (B) touch(B); snd('spark', p.eye, 1, .8); snd('metal_dent', p.eye, .5, 1.5); a.copy(p.eye).addScaledVector(p.dir, .4).y -= .3; for (let i = 0; i < 8; i++) K.puff?.(a, (rand() - .5) * .8, .4 + rand() * .6, (rand() - .5) * .8, '#4b463f', .06, .7, .16, .5, 0, false); return true;
}

/* ---------- where the seam runs ---------- */
function hull2(P) {                                                    // [x, y][] -> its outline, round to the left
  P.sort((p, r) => p[0] - r[0] || p[1] - r[1]); const turn = (o, p, r) => (p[0] - o[0]) * (r[1] - o[1]) - (p[1] - o[1]) * (r[0] - o[0]), half = l => { const h = []; for (const p of l) { while (h.length > 1 && turn(h[h.length - 2], h[h.length - 1], p) <= 1e-9) h.pop(); h.push(p); } h.pop(); return h; };
  return [...half(P), ...half(P.slice().reverse())];
}
// along the foot of e, on the side that faces the eye, laid down on the metal of `to`. All in the axes of e; M: from there into those of to
function foot(e, to, at, M, eye) {
  const n = V(...at.wl.n).normalize(), B = G.hands.boxOf(e), mid = B.getCenter(V()), side = Math.abs(n.y) > .9 ? V(1, 0, 0) : V(0, 1, 0), u = V().crossVectors(n, side).normalize(), v = V().crossVectors(n, u).normalize(), P = [], h = at.wl.h; e.mesh.updateWorldMatrix(true, true); I4.copy(e.mesh.matrixWorld).invert();
  for (const deep of [.05, .12, 9]) { P.length = 0; e.mesh.traverse(o => { const g = o.geometry?.attributes?.position; if (!g || o.isSprite || o.isInstancedMesh || o.userData.ghost || o !== e.mesh && !o.visible) return; m4.multiplyMatrices(I4, o.matrixWorld); const skip = Math.max(1, Math.floor(g.count / 4000)); for (let i = 0; i < g.count; i += skip) { a.fromBufferAttribute(g, i).applyMatrix4(m4).sub(mid); if (a.dot(n) > h - deep) P.push([a.dot(u), a.dot(v)]); } }); if (P.length > 2) break; }
  const H = P.length > 2 ? hull2(P) : []; if (H.length < 3) H.splice(0, 9, [-.08, -.08], [.08, -.08], [.08, .08], [-.08, .08]);
  const seg = H.map((p, i) => { const r = H[(i + 1) % H.length]; return Math.hypot(r[0] - p[0], r[1] - p[1]); }), all = seg.reduce((s, l) => s + l, 0), len = clamp(all * .34, .16, .46), cx = H.reduce((s, p) => s + p[0], 0) / H.length, cy = H.reduce((s, p) => s + p[1], 0) / H.length;
  a.copy(eye).applyMatrix4(I4.copy(M).invert()).sub(mid); let ex = a.dot(u) - cx, ey = a.dot(v) - cy; const el = Math.hypot(ex, ey) || 1; ex /= el; ey /= el;
  let near = 0, bd = -9, run = 0; H.forEach((p, i) => { const r = H[(i + 1) % H.length], mx = (p[0] + r[0]) / 2 - cx, my = (p[1] + r[1]) / 2 - cy, ox = (r[1] - p[1]) / (seg[i] || 1), oy = -(r[0] - p[0]) / (seg[i] || 1), k = (ox * ex + oy * ey) * Math.min(1, .3 + seg[i] * 4) + (mx * ex + my * ey) * .2; if (k > bd) { bd = k; near = run + seg[i] / 2; } run += seg[i]; });      // the middle of the edge that faces you
  const along = s => { s = (s % all + all) % all; for (let i = 0; i < H.length; i++) { if (s <= seg[i] || i === H.length - 1) { const p = H[i], r = H[(i + 1) % H.length], k = clamp(s / (seg[i] || 1)), ox = (r[1] - p[1]) / (seg[i] || 1), oy = -(r[0] - p[0]) / (seg[i] || 1); return [lerp(p[0], r[0], k) + ox * .009, lerp(p[1], r[1], k) + oy * .009]; } s -= seg[i]; } };
  to.mesh.updateWorldMatrix(true, true); const W = m4.multiplyMatrices(to.mesh.matrixWorld, M).clone(), IW = W.clone().invert(), down = n.clone().transformDirection(W), pts = [], deep = [];
  for (let i = 0; i < 9; i++) { const [x, y] = along(near + (i / 8 - .5) * len), p = mid.clone().addScaledVector(u, x).addScaledVector(v, y).addScaledVector(n, h), o = p.clone().addScaledVector(n, -.1).applyMatrix4(W); const t = hit(to.mesh, o, down, .3); pts.push(p); deep.push(t ? a.copy(t).applyMatrix4(IW).sub(p).dot(n) : null); }
  const known = deep.filter(k => k !== null).sort((x, y) => x - y), fall = known[known.length >> 1] ?? 0; deep.forEach((k, i) => { const l = [deep[i - 1], k, deep[i + 1]].filter(z => z !== null && z !== undefined).sort((x, y) => x - y); pts[i].addScaledVector(n, l.length ? l[l.length >> 1] : fall); }); return { pts, n };
}
const hit = (o, from, dir, far) => { ray.set(from, dir); ray.near = 0; ray.far = far; for (const h of ray.intersectObject(o, true)) if (h.face && h.object.visible && !h.object.isSprite && !h.object.userData.ghost && !h.object.material?.transparent) return h.point.clone(); return null; };
// a scrap plate: along its upper edge, in the axes of the car
function edge(car, z, L) {
  const only = weldMesh(car.state.body, { n: 0, t: 0, l: 0, r: 0, [z]: 1 }, car.id), side = z === 'l' || z === 'r', C = CARS[car.state.body], s = z === 'l' || z === 'n' ? 1 : -1, n = side ? V(-s, 0, 0) : V(0, 0, -s), from = side ? C.W / 2 + .5 : C.L / 2 + .7, p = a.copy(L).applyMatrix4(I4.copy(car.mesh.matrixWorld).invert()).clone(), box = new T.Box3().setFromObject(only), room = side ? [box.min.z + .25, box.max.z - .25] : [box.min.x + .22, box.max.x - .22], m = room[0] < room[1] ? clamp(side ? p.z : p.x, ...room) : (room[0] + room[1]) / 2, pts = [];
  for (let i = 0; i < 9; i++) { const k = m + (i / 8 - .5) * .42; let best = null; for (let y = box.max.y + .01; y > box.min.y; y -= .012) { const h = hit(only, side ? b.set(s * from, y, k) : b.set(k, y, s * from), n, 1.2); if (h) { best = h; break; } } if (best) pts.push(best.addScaledVector(n, -.004)); } only.traverse(o => o.geometry?.dispose());
  if (pts.length < 3) return null; const curve = new T.CatmullRomCurve3(pts); return { pts: curve.getPoints(8), n };
}

/* ---------- what a seam looks like: a strip of steel, and the beads on it ---------- */
const line = pts => new T.CatmullRomCurve3(pts), bitsOf = pts => clamp(Math.round(line(pts).getLength() / .019), 9, 24), MARK = (w, i) => w ? +w[i] || 0 : 0;
function strip(k, pts, n) { const P = line(pts).getPoints(8), e = new T.Euler(); for (let i = 0; i < 8; i++) { a.copy(P[i + 1]).sub(P[i]); const l = a.length(); if (l < 1e-4) continue; a.divideScalar(l); b.copy(n).negate(); c.crossVectors(b, a).normalize(); b.crossVectors(a, c); e.setFromRotationMatrix(I4.makeBasis(c, b, a)); d.copy(P[i]).add(P[i + 1]).multiplyScalar(.5).addScaledVector(n, -.001); k.box(.02, .005, l + .003, '#6d665e', d.x, d.y, d.z, e.x, e.y, e.z); } }
export function seam(wl) {                                             // for rig.js: the finished weld as one piece
  if (!Array.isArray(wl.b)) return null; const pts = []; for (let i = 0; i + 2 < wl.b.length; i += 3) pts.push(V(wl.b[i], wl.b[i + 1], wl.b[i + 2])); const n = V(...wl.n), k = kit(), N = wl.w.length, P = line(pts).getSpacedPoints(N - 1), e = new T.Euler(); strip(k, pts, n);
  P.forEach((p, i) => { const w = MARK(wl.w, i); if (!w) return; a.copy(P[Math.min(N - 1, i + 1)]).sub(P[Math.max(0, i - 1)]).normalize(); b.copy(n).negate(); c.crossVectors(b, a).normalize(); b.crossVectors(a, c); e.setFromRotationMatrix(I4.makeBasis(c, b, a)); const r = i * 2.399 % 1; k.ball(.01, w === 2 ? '#1d1815' : i % 2 ? '#8b857c' : '#777067', p.x - n.x * .003, p.y - n.y * .003, p.z - n.z * .003, w === 2 ? [1.5, .35, 1.1] : [.85 + r * .2, .62, 1.15 + r * .2], 6); }); const m = k.mesh('metal'); m.userData.ghost = true; return m;
}
export const okWeld = w => w && Array.isArray(w.b) && w.b.length === 27 && w.b.every(v => Number.isFinite(v) && Math.abs(v) < 6) && typeof w.w === 'string' && /^[012]{9,24}$/.test(w.w) && Number.isFinite(w.q) ? { b: w.b.map(fine), w: w.w, q: clamp(w.q) } : null;

/* ---------- at work ---------- */
let J = null, bench = null; const COLD = new T.Color('#ffe2a0'), RED = new T.Color('#c22a08'), ORANGE = new T.Color('#ff8a22'), HOT = new T.Color('#fff0c0'), C0 = new T.Color(), one = new T.Object3D();
function make() {                                                      // once, all hidden: the torch in the hand, its flame, the glare, the beads
  const g = new T.Group(), tool = new T.Group(), body = propModel('welder', {}); body.traverse(o => { o.userData.ghost = true; }); tool.add(body); const add = (geo, col, op) => { const m = new T.Mesh(geo, new T.MeshBasicMaterial({ color: col, transparent: true, opacity: op, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false })); m.userData.ghost = true; return m; };
  const cone = r => new T.ConeGeometry(r, 1, 10, 1, true).translate(0, .5, 0).rotateX(PI / 2), jet = add(cone(.0085), '#3f7dff', .6), core = add(cone(.0042), '#dff0ff', .95); g.add(tool, jet, core); const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), r = x.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(.18, 'rgba(255,236,190,.85)'); r.addColorStop(.45, 'rgba(255,150,60,.22)'); r.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = r; x.fillRect(0, 0, 64, 64);
  const glare = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(cv), blending: T.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true, toneMapped: false })); glare.renderOrder = 6; g.add(glare); G.scene.add(g); g.visible = false; const ball = new T.SphereGeometry(.01, 8, 6);
  const bead = new T.InstancedMesh(ball, new T.MeshStandardMaterial({ color: '#8b857c', roughness: .5, metalness: .6 }), 24), glow = new T.InstancedMesh(ball, new T.MeshBasicMaterial({ transparent: true, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false }), 24); for (const m of [bead, glow]) { m.frustumCulled = false; m.userData.ghost = true; m.raycast = () => {}; m.setColorAt(0, C0.set('#000')); } glow.renderOrder = 5; return { g, tool, jet, core, glare, bead, glow };
}
function begin(o) {
  const { p, e, to } = o; if (J || !e || !to || e.gone || to.gone || p !== G.me || !find(p)) return false; const M = new T.Matrix4(); if (o.at) M.compose(V(...o.at.pos), q.set(...o.at.rot), V(1, 1, 1)); to.mesh.updateWorldMatrix(true, true);
  const S = o.at ? foot(e, to, o.at, M, a.copy(p.eye).applyMatrix4(I4.copy(to.mesh.matrixWorld).invert()).clone()) : edge(to, o.plate, p.look?.p || p.eye); if (!S || !input.capture('weld')) return false; bench ||= make();
  const grp = new T.Group(); grp.userData.ghost = true; M.decompose(grp.position, grp.quaternion, grp.scale); let put; if (o.at) { put = e.mesh.clone(true); put.position.set(0, 0, 0); put.quaternion.identity(); put.visible = true; } else { const w = { n: 0, t: 0, l: 0, r: 0, ...to.state.weld }; w[o.plate]++; put = weldMesh(to.state.body, w, to.id); if (to.weldMesh) to.weldMesh.visible = false; } put.traverse(k => { k.userData = { ghost: true }; }); grp.add(put); const k = kit(); strip(k, S.pts, S.n); const bar = k.mesh('metal'); bar.userData.ghost = true; const N = bitsOf(S.pts), P = line(S.pts).getSpacedPoints(N - 1); grp.add(bar, bench.bead, bench.glow); bench.bead.count = bench.glow.count = N; to.mesh.add(grp); to.mesh.updateWorldMatrix(true, true);
  J = { ...o, S, grp, put, bar, N, P, heat: new Float32Array(N), done: new Uint8Array(N), scr: P.map(() => V()), x: 0, y: 0, t: 0, k: 0, out: 0, free: 0, tip: V(), tick: 0, hot: 0, puff: 0, on: false }; e.mesh.visible = false;
  // the eyes: close, from where you stood, but never through the thing itself
  const W = grp.matrixWorld, mid = P[N >> 1].clone().applyMatrix4(W), out = S.n.clone().negate().transformDirection(W), eye = V().copy(p.eye).sub(mid).normalize(), wide = P[0].distanceTo(P[N - 1]); if (eye.dot(out) < .5) eye.addScaledVector(out, .5 - eye.dot(out)).normalize(); const far = clamp(wide * 1.15 + .14, .42, .62), away1 = V().copy(mid).sub(a.setFromMatrixPosition(W)).addScaledVector(out, -a.copy(mid).sub(b.setFromMatrixPosition(W)).dot(out)); if (o.at && away1.lengthSq() > 1e-5) away1.normalize(); else away1.set(0, 0, 0);
  for (let i = 0; i < 5; i++) { a.copy(mid).addScaledVector(out, .02); put.traverse(m => { m.userData.ghost = false; }); const wall = hit(put, a.clone(), eye, far); put.traverse(m => { m.userData.ghost = true; }); if (!wall && !hit(to.mesh, a.clone(), eye, far)) break; eye.addScaledVector(away1, .35).addScaledVector(out, .12).normalize(); } J.eye = eye.multiplyScalar(far).applyQuaternion(q.setFromRotationMatrix(I4.extractRotation(to.mesh.matrixWorld)).invert()); J.mid = P[N >> 1].clone(); 
  document.body.classList.add('welding'); snd('valvePop', p.eye, .35, 1.6); J.gas = G.sfx.loop('gas_jet', () => J?.tip || p.eye); J.spit = G.sfx.loop('crackle', () => J?.tip || p.eye); G.hud.hint([], 0, false); return true;
}
const share = () => { let s = 0; for (const f of J.done) s += f ? 1 : 0; return s / J.N; };
function stop(good) {
  if (!J || J.out) return; J.out = 1; J.good = !!good; J.gas?.stop(.15); J.spit?.stop(.1); J.gas = J.spit = null; G.hud.hint([], 0, false); if (!good) return; let s = 0; for (const f of J.done) s += f === 1 ? 1 : f ? .35 : 0;
  J.send({ b: J.S.pts.flatMap(p => p.toArray().map(fine)), w: [...J.done].join(''), q: fine(s / J.N) }); snd('sizzle', J.tip, .7, .9);
}
function clear() {                                                     // everything as it was
  const j = J; J = null; document.body.classList.remove('welding'); bench.g.visible = false; bench.bead.removeFromParent(); bench.glow.removeFromParent(); j.grp.removeFromParent(); j.bar.geometry.dispose(); if (!j.at) j.put.traverse(o => o.geometry?.dispose()); if (!j.e.gone) j.e.mesh.visible = true; if (!j.at && j.to.weldMesh) j.to.weldMesh.visible = true; const l = G.work?.lamp; if (l) { l.intensity = 0; l.color.set('#ffe2b8'); }
}
system({ name: 'welding', order: 5.5, frame(dt) {
  if (!J) return; const p = J.p; J.t += dt; const v = J.to.rt?.vs ?? 0; if (J.out) return; if (J.e.gone || J.to.gone || p.held !== J.e.id || p.dead || p.limp || p.seat || v > 1.2 || input.owner !== 'weld') return stop(false);
  if (J.t > .25 && (input.pressed('KeyE') || input.pressed('Escape') || input.pressed('KeyF') || input.pressed('KeyG'))) return stop(input.pressed('KeyE') && share() >= ENOUGH);
  const k = Math.tan(G.camera.fov * PI / 360) / (innerHeight * .5) * .8; J.x = clamp(J.x + input.dx * k, -.62, .62); J.y = clamp(J.y - input.dy * k, -.5, .5); J.on = J.k >= 1 && input.held('Mouse0'); J.near = null;
  let bd = 1e9; const near = []; for (let i = 0; i < J.N; i++) { const s = J.scr[i], far = Math.hypot(J.x - s.x, J.y - s.y) * s.z; near.push(far); if (far < bd) { bd = far; J.near = i; } } J.off = bd;
  for (let i = 0; i < J.N; i++) { const f = J.on ? 1 - smooth(.006, .03, near[i]) : 0, h = J.heat[i]; J.heat[i] = Math.max(0, h + f * dt * (h < 1 ? 6.5 : 1.7) - (f > .1 ? 0 : dt * (.25 + h * .55))); if (!J.done[i] && J.heat[i] >= 1) { J.done[i] = 1; } else if (J.done[i] === 1 && J.heat[i] > 2.7) { J.done[i] = 2; J.heat[i] = 2.2; snd('sizzle', J.tip, 1, 1.3); snd('spark', J.tip, .9, .7); for (let n = 0; n < 14; n++) drop1(1.7); } }
  const s = share(); J.free = J.on ? 0 : J.free + dt; if (s >= 1 && J.t > .5 || s >= .88 && J.free > .7) { J.rest = (J.rest || 0) + dt; if (J.rest > .3) return stop(true); } else J.rest = 0;
  G.hud.top = null; G.hud.hint([{ key: 'Mouse0', icon: 'wrench', text: 'Weld', hold: 1 }, { key: 'KeyE', icon: 'wrench', text: s >= ENOUGH ? 'Done' : 'Stop' }], 0, false);
} });
const drop1 = (k = 1) => K.puff?.(J.tip, (rand() - .5) * 1.5 * k, (.3 + rand() * 1.1) * k, (rand() - .5) * 1.5 * k, rand() < .5 ? '#ffd27a' : '#ff9a3c', .004 + rand() * .007, .2 + rand() * .3, 0, 1, 7, true);
// the camera, after player.js has put it where the eyes are
system({ name: 'welding.eyes', order: 10.6, frame(dt) {
  if (!J) return; const p = J.p, cam = G.camera; J.k = J.out ? Math.max(0, J.k - dt / .25) : Math.min(1, J.k + dt / .35); const s = smooth(0, 1, J.k); J.to.mesh.updateWorldMatrix(true, false); J.grp.updateWorldMatrix(true, false); const W = J.grp.matrixWorld; a.copy(J.mid).applyMatrix4(W); q.setFromRotationMatrix(I4.extractRotation(J.to.mesh.matrixWorld)); b.copy(J.eye).applyQuaternion(q).add(a);
  const look = Q().setFromRotationMatrix(I4.lookAt(b, a, G.camera.up)); p.eye.lerp(b, s); p.camq.slerp(look, s); cam.position.copy(p.eye); cam.quaternion.copy(p.camq); cam.updateMatrixWorld(); p.dir.set(0, 0, -1).applyQuaternion(p.camq); X.set(1, 0, 0).applyQuaternion(p.camq); U.set(0, 1, 0).applyQuaternion(p.camq); F.copy(p.dir);
  J.P.forEach((pt, i) => { c.copy(pt).applyMatrix4(W).sub(p.eye); const z = Math.max(.05, c.dot(F)); J.scr[i].set(c.dot(X) / z, c.dot(U) / z, z); }); if (J.k < 1 && !J.out) { const l = J.scr[0].x < J.scr[J.N - 1].x ? 0 : J.N - 1; J.x = J.scr[l].x - .05; J.y = J.scr[l].y - .03; }      // it starts beside the left end
  let z = 0, w = 0; for (let i = 0; i < J.N; i++) { const s1 = J.scr[i], k = 1 / (1e-4 + (J.x - s1.x) ** 2 + (J.y - s1.y) ** 2); z += s1.z * k; w += k; } z = z / w - .004; J.tip.copy(p.eye).addScaledVector(X, J.x * z).addScaledVector(U, J.y * z).addScaledVector(F, z);
} });
system({ name: 'welding.show', order: 60.55, frame(dt) {
  for (const e of kept) rodsOf(e); if (!J) return; const { p, N, tip } = J, B = bench, there = J.e.mount || J.e.gone; if (J.out) { J.out += dt; if (there) { J.grp.visible = false; if (!J.e.gone) J.e.mesh.visible = true; if (!J.at && J.to.weldMesh) J.to.weldMesh.visible = true; } if (J.k <= 0) { input.release('weld'); if (there || !J.good || J.out > 2) return clear(); } } if (!J.e.gone && !J.e.mount) J.e.mesh.visible = false; B.g.visible = J.k > .5 && !J.out;
  const work1 = J.on && J.off < .035, fl = .75 + rand() * .5; J.hot = damp(J.hot, J.on ? 1 : 0, 18, dt);
  // the torch: from below right, its mouth just short of the metal
  d.copy(F).multiplyScalar(.80).addScaledVector(X, -.42).addScaledVector(U, -.30).normalize(); b.copy(U).addScaledVector(d, -U.dot(d)).addScaledVector(X, .35).normalize(); c.crossVectors(b, d).normalize(); b.crossVectors(d, c); q.setFromRotationMatrix(I4.makeBasis(c, b, d)); const gap = .034, back = a.copy(tip).addScaledVector(d, -gap); B.tool.quaternion.copy(q); B.tool.position.copy(back).sub(c.set(...MOUTH).applyQuaternion(q));
  for (const [m, l] of [[B.jet, .016 + J.hot * (.036 + rand() * .008)], [B.core, .008 + J.hot * (.018 + rand() * .004)]]) { m.position.copy(back); m.quaternion.copy(q); m.scale.set(.7 + J.hot * .5, .7 + J.hot * .5, l); } B.glare.position.copy(tip); B.glare.scale.setScalar(work1 ? .10 * fl + .04 : .03 * J.hot); B.glare.material.opacity = work1 ? .95 : .4 * J.hot; B.tool.updateWorldMatrix(true, true);
  if (p === G.me) { a.set(...GRIP).applyMatrix4(B.tool.matrixWorld); b.set(0, 1, 0).transformDirection(B.tool.matrixWorld); G.torch = { t: G.time, at: (J.hand ||= V()).copy(a), ax: (J.handX ||= V()).copy(b), r: .031 }; }
  // beads and heat
  for (let i = 0; i < N; i++) { const h = J.heat[i], f = J.done[i], grow = f ? 1 : smooth(.15, 1, h) * .9, pt = J.P[i]; a.copy(J.P[Math.min(N - 1, i + 1)]).sub(J.P[Math.max(0, i - 1)]).normalize(); b.copy(J.S.n).negate(); c.crossVectors(b, a).normalize(); b.crossVectors(a, c); one.quaternion.setFromRotationMatrix(I4.makeBasis(c, b, a)); one.position.copy(pt).addScaledVector(J.S.n, -.003); const r = i * 2.399 % 1; if (f === 2) one.scale.set(1.5, .35, 1.1); else one.scale.set((.85 + r * .2) * grow, .62 * grow, (1.15 + r * .2) * grow); if (!grow) one.scale.setScalar(1e-4); one.updateMatrix(); B.bead.setMatrixAt(i, one.matrix); B.bead.setColorAt(i, C0.set(f === 2 ? '#2a221d' : i % 2 ? '#ffffff' : '#d8d2c8'));
    const warm = clamp(h); if (h > .03) { C0.copy(RED).multiplyScalar(smooth(0, .4, warm)).lerp(ORANGE, smooth(.4, .9, h)).lerp(HOT, smooth(1, 2.2, h)); if (h > 2) C0.multiplyScalar(.7 + .5 * rand()); } else C0.set('#000'); if (!f) C0.lerp(C1.copy(COLD).multiplyScalar(.30 + .16 * Math.sin(G.time * 5 - i * .5)), 1 - warm); one.scale.set(f ? 1.25 : .8, f ? .8 : .5, 1.3); if (h > 1) one.scale.multiplyScalar(1 + (h - 1) * .22); one.updateMatrix(); B.glow.setMatrixAt(i, one.matrix); B.glow.setColorAt(i, C0); }
  for (const m of [B.bead, B.glow]) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; } B.glow.visible = !J.out || J.k > .2;
  const l = G.work?.lamp; if (l) { l.position.copy(tip).addScaledVector(F, -.06).addScaledVector(U, .03); l.color.set(work1 ? '#ffd9a8' : '#7da8ff'); l.intensity = J.out ? 0 : work1 ? .55 * fl : .05 * J.k; }
  J.gas?.set({ vol: .05 + J.hot * .16, pitch: 1.7 + J.hot * .3 }); J.spit?.set({ vol: work1 ? .9 : 0, pitch: 1.1 }); if (work1) { if ((J.tick -= dt) < 0) { J.tick = .18 + rand() * .25; snd('weld', tip, .4, .9 + rand() * .35); } J.puff += dt * 55; while (J.puff > 1) { J.puff--; drop1(); } if (rand() < dt * 5) K.puff?.(tip, (rand() - .5) * .05, .22, (rand() - .5) * .05, '#8d8a86', .02, .9, .10, .16, -.1, false); }
} });
const C1 = new T.Color(), MOUTH = [0, .158, .118], GRIP = [0, -.055, 0];

/* ---------- the rods on the bottle: one goes with every weld ---------- */
const kept = new Set(), stick = new T.CylinderGeometry(.0026, .0026, .15, 5), steel = new T.MeshStandardMaterial({ color: '#b9b2a4', roughness: .45, metalness: .7 });
on('spawn', e => { if (e.kind === 'welder') kept.add(e); }); on('remove', e => kept.delete(e));
function rodsOf(e) { let r = e.rods; if (!r || r.parent !== e.mesh) { r = e.rods = new T.InstancedMesh(stick, steel, RODS); r.frustumCulled = false; for (let i = 0; i < RODS; i++) { const w = PI * (.72 + i * .062); one.position.set(Math.sin(w) * .0405, -.045 + (i % 3) * .004, Math.cos(w) * .0405); one.quaternion.identity(); one.scale.setScalar(1); one.updateMatrix(); r.setMatrixAt(i, one.matrix); } e.mesh.add(r); } r.count = clamp(e.state.left | 0, 0, RODS); r.visible = r.count > 0; }

G.welding = { begin, stop, find, use, seam, okWeld, RODS, get job() { return J; } };
