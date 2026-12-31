// A car is about two hundred pieces, and every piece costs the processor a call, twice: once in the picture, once in the shadow. Three cars side by side were 1200 calls and half the speed; how many triangles they have hardly mattered.
// So each car has a joined copy: one mesh for every surface and one for its shadow. Every piece keeps its own corners and has a matrix of its own (as in art/running.js), so rust and dirt lie where they lay, and doors, wheels and lids move without anything being made anew.
// The pieces themselves stay in the car. Aiming, bending, welding and everything else work on them; they are only left out while a picture is drawn. A piece that has changed (a dent, a hole, another material, a part taken off) is drawn by itself again at once,
// and when nothing has changed for a moment a new copy is made on the side, STEP milliseconds of a picture. What is see-through, glows, or is drawn in its own way always stays by itself.
//   G.joined = { on, of(e) the copy of a car or undefined, made how many were made, all }     on = false: everything piece by piece, to compare
import * as T from 'three';
import { G, system, on } from '../core.js';
import { MAT } from '../lib.js';

const STEP = 1.2, FAR = 420, CALM = .9, MOST = 1.5e6, SLICE = 16384;                       // ms of a picture; metres; seconds without a change; corners in one copy; corners handed over at a time
const cars = new Map(), root = new T.Group(), i4 = new T.Matrix4(), m4 = new T.Matrix4(), sph = new T.Sphere(), fr = new T.Frustum(), pv = new T.Matrix4(), a = new T.Vector3(), b = new T.Vector3(), nil = () => {};
root.name = 'joined'; const say = G.joined = { on: true, of: e => cars.get(e)?.live, made: 0, all: cars, root, worst: 0 };

/* ---------- which pieces, and which of them look the same ---------- */
const plainMat = m => (m.isMeshStandardMaterial || m.isMeshBasicMaterial) && !m.transparent && m.visible && m.depthWrite && m.depthTest && m.colorWrite && !m.wireframe && !m.userData.skin && m.userData.look !== 'skin' && !m.isMeshPhysicalMaterial;      // userData.skin: painted metal, each sheet has its own picture of dirt and scratches (work.js)
const plainGeo = g => { const A = g.attributes, ok = (x, n) => !x || !x.isInterleavedBufferAttribute && x.itemSize === n; return !!A.position && !!A.normal && !Object.keys(g.morphAttributes).length && ok(A.position, 3) && ok(A.normal, 3) && ok(A.color, 3) && ok(A.uv, 2); };
const casts = o => o.castShadow && o.material.visible && !o.material.alphaTest, body = o => o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && !Array.isArray(o.material) && !o.customDepthMaterial && plainGeo(o.geometry);
const shows = o => plainMat(o.material) && !o.renderOrder && o.onBeforeRender === T.Object3D.prototype.onBeforeRender && !(o.castShadow && o.material.alphaTest);
const fits = o => body(o) && (casts(o) || shows(o));                      // what may not be joined in the picture can still share the shadow
// Long before the first dent every sheet is cut up finer (ready in carwreck.js). Until it is bent it looks as before, and the uncut one is far smaller
const shape = o => { const f = o.userData.fine, u = o.userData.unbent; return f?.g && u && f.g === o.geometry && f.same === undefined ? u : o.geometry; };
const MAPS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap', 'bumpMap', 'envMap', 'alphaMap', 'lightMap'];
const own = m => m.userData.look || m.onBeforeCompile === T.Material.prototype.onBeforeCompile;      // its look is all in its values: two with the same values are one
const keyOf = m => !own(m) ? m.uuid : [m.customProgramCacheKey(), m.color.r, m.color.g, m.color.b, m.type, m.roughness, m.metalness, m.emissive?.getHex(), m.emissiveIntensity, m.envMapIntensity, m.side, m.shadowSide, m.flatShading, m.vertexColors, m.alphaTest, m.opacity, m.normalScale?.x, m.polygonOffset, m.polygonOffsetFactor, m.fog, m.toneMapped, m.dithering, ...MAPS.map(k => m[k]?.uuid || '')].join();
const twin = m => { const c = m.clone(); if (!m.userData.look) { c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; } return c; };      // a material that draws both kinds of mesh would be set up anew each time it changes over
const ALL = new Set(Object.values(MAT)), twins = new Map(), everyones = m => ALL.has(m) || !!m.userData.thing;      // surfaces that all cars have in common: with one twin for all, three.js sets it up once a picture and not once a car
const twinOf = (m, J) => { if (everyones(m)) { if (!twins.has(m)) twins.set(m, twin(m)); return twins.get(m); } const t = twin(m); J.own.push(t); return t; };
const same = (m, t) => m.color.equals(t.color) && m.roughness === t.roughness && m.metalness === t.metalness && (!m.emissive || m.emissive.equals(t.emissive)) && m.emissiveIntensity === t.emissiveIntensity && m.map === t.map;

class Rig extends T.Skeleton { constructor(n) { const one = new T.Bone(); super(Array.from({ length: n }, () => one)); this.computeBoneTexture(); this.boneMatrices.fill(0); } update() {} }

const sideOf = m => m.shadowSide ?? [T.BackSide, T.FrontSide, T.DoubleSide][m.side];
/* ---------- one copy ---------- */
function gather(e) {                                                    // [nodes, pieces]: a node knows the one above it, so a glance tells what was taken off or hidden
  const nodes = [{ o: e.mesh, p: e.mesh.parent, up: null, ok: true }], pieces = []; let wait = false;
  const walk = (o, up) => { for (const k of o.children) { if (!k.visible) continue; const n = { o: k, p: o, up, ok: true }; nodes.push(n); if (fits(k)) { if (!k.layers.mask) wait = true; else pieces.push({ o: k, n, geo: shape(k), mat: k.material, show: shows(k), side: sideOf(k.material), cast: casts(k), get: k.receiveShadow, gone: false, off: false, i: 0, m: 1 }); } walk(k, n); } }; walk(e.mesh, nodes[0]);
  return { nodes, pieces, wait };
}
const stamp = g => (g.attributes.position.version || 0) + (g.attributes.normal.version || 0) * 1e3 + (g.attributes.color?.version || 0) * 1e6 + (g.index?.version || 0) * 1e9;
// A list of corners has to be one from its first moment, and is bound to whatever is being drawn: so nothing is, meanwhile
function list(gl, q, at, arr) { const was = gl.getParameter(gl.VERTEX_ARRAY_BINDING); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, q ||= gl.createBuffer()); if (arr) gl.bufferSubData(gl.ELEMENT_ARRAY_BUFFER, at, arr); else gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, at, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, null); gl.bindVertexArray(was); return q; }
let weights = null;
function* make(e) {
  const gl = G.renderer.getContext(), { nodes, pieces, wait } = gather(e); if (wait || pieces.length < 4) return null; const J = { e, nodes, pieces: [], meshes: [], cast: [], mats: [], own: [], bufs: [], dead: false, since: 0, turn: 0, fresh: 8, odd: 0 };
  yield; const box = new T.Box3(), bb = new T.Box3(), good = [], M = new T.Matrix4(); let k = 0; pieces.sort((x, y) => x.geo.attributes.position.count - y.geo.attributes.position.count); let nv = 0, ni = 0;
  for (const p of pieces) {                                             // pulled out of shape or turned inside out: its light would come out differently
    if (!(k++ % 12)) yield; m4.multiplyMatrices(M.copy(e.mesh.matrixWorld).invert(), p.o.matrixWorld); const q = m4.elements, sx = Math.hypot(q[0], q[1], q[2]), sy = Math.hypot(q[4], q[5], q[6]), sz = Math.hypot(q[8], q[9], q[10]), n = p.geo.attributes.position.count; if (m4.determinant() <= 0 || Math.max(sx, sy, sz) - Math.min(sx, sy, sz) > .004 * sx || nv + n > MOST) continue;
    p.ver = stamp(p.geo); p.i = good.length; p.v0 = nv; p.nv = n; p.ni = p.geo.index?.count ?? n; nv += n; if (p.show) ni += p.ni; bb.makeEmpty(); { const P = p.geo.attributes.position, d = 1 + (n / 400 | 0); for (let i = 0; i < n; i += d) bb.expandByPoint(b.fromBufferAttribute(P, i)); } box.union(bb.applyMatrix4(m4));      // some corners are enough, the ball gets a metre more
     good.push(p);
  }
  if (good.length < 4) return null; yield; J.pieces = good; box.getBoundingSphere(J.ball = new T.Sphere()); J.ball.radius += 1.1; J.rig = new Rig(good.length);      // 1.1: open doors
  const keys = new Map(), groups = new Map(); for (const p of good) { if (!p.show) continue; if (!keys.has(p.mat)) keys.set(p.mat, keyOf(p.mat)); const k = keys.get(p.mat) + '|' + p.get, g = groups.get(k) || groups.set(k, { mat: p.mat, get: p.get, l: [], srcs: new Set() }).get(k); g.l.push(p); g.srcs.add(p.mat); p.g = g; }
  yield; const room = (bytes, what) => { const q = gl.createBuffer(); gl.bindBuffer(gl.COPY_WRITE_BUFFER, q); gl.bufferData(gl.COPY_WRITE_BUFFER, bytes, gl.STATIC_DRAW); J.bufs.push(q); return q; }, put = (q, at, arr) => { gl.bindBuffer(gl.COPY_WRITE_BUFFER, q); gl.bufferSubData(gl.COPY_WRITE_BUFFER, at, arr); };
  try {
    const B = {}; for (const [k, n] of [['position', 12], ['normal', 12], ['color', 12], ['uv', 8], ['skinIndex', 2], ['skinWeight', 1]]) { B[k] = room(nv * (k === 'skinIndex' ? 8 : k === 'skinWeight' ? 4 : n)); yield; }
    const floats = (x, n) => { if (x.array instanceof Float32Array && x.array.length === n * x.itemSize) return x.array; const r = new Float32Array(n * x.itemSize); for (let i = 0; i < n; i++) for (let j = 0; j < x.itemSize; j++) r[i * x.itemSize + j] = x.getComponent(i, j); return r; };
    for (const p of good) {
      const A = p.geo.attributes; for (const [k, z] of [['position', 3], ['normal', 3], ['color', 3], ['uv', 2]]) if (A[k] && (p.show || k === 'position')) { const l = floats(A[k], p.nv); for (let i = 0; i < p.nv; i += SLICE) { put(B[k], (p.v0 + i) * z * 4, l.subarray(i * z, Math.min(p.nv, i + SLICE) * z)); if (p.nv > SLICE) yield; } }
      if (!weights || weights.length < p.nv * 4) { weights = new Uint8Array(Math.max(p.nv, 4096) * 4); for (let i = 0; i < weights.length; i += 4) weights[i] = 255; } put(B.skinWeight, p.v0 * 4, weights.subarray(0, p.nv * 4)); const s = new Uint16Array(p.nv * 4); if (p.i) for (let i = 0; i < s.length; i += 4) s[i] = p.i; put(B.skinIndex, p.v0 * 8, s); yield;
    }
    const cn = good.reduce((n, p) => n + (p.cast ? p.ni : 0), 0), ib = list(gl, 0, (ni + cn) * 4); J.bufs.push(ib); yield; let at = 0; const F = gl.FLOAT, at0 = (k, t, n, s, norm) => { const x = new T.GLBufferAttribute(B[k], t, n, s, nv, norm); return x; }, index = new T.GLBufferAttribute(ib, gl.UNSIGNED_INT, 1, 4, ni + cn);
    const attrs = { position: at0('position', F, 3, 4), normal: at0('normal', F, 3, 4), color: at0('color', F, 3, 4), uv: at0('uv', F, 2, 4), skinIndex: at0('skinIndex', gl.UNSIGNED_SHORT, 4, 2), skinWeight: at0('skinWeight', gl.UNSIGNED_BYTE, 4, 1, true) };
    const sides = new Map(); for (const p of good) if (p.cast) { const s = p.side; if (!sides.has(s)) sides.set(s, []); sides.get(s).push(p); }
    const run = function* (l) { const from = at; for (const p of l) { const r = new Uint32Array(p.ni), ix = p.geo.index?.array; if (ix) for (let i = 0; i < r.length; i++) r[i] = ix[i] + p.v0; else for (let i = 0; i < r.length; i++) r[i] = i + p.v0; list(gl, ib, at * 4, r); at += r.length; yield; } return [from, at - from]; };
    const mesh = ([from, n], mat) => { const g = new T.BufferGeometry(); Object.assign(g.attributes, attrs); g.index = index; g.setDrawRange(from, n); g.boundingSphere = J.ball; const m = new T.SkinnedMesh(g, mat); m.bindMode = T.DetachedBindMode; m.bind(J.rig, new T.Matrix4()); m.boundingSphere = J.ball; m.matrixAutoUpdate = m.matrixWorldAutoUpdate = false; m.frustumCulled = m.visible = false; m.raycast = nil; m.userData.ghost = true; return m; };
    for (const g of groups.values()) { const range = yield* run(g.l), t = twinOf(g.mat, J); J.mats.push({ g, t, srcs: [...g.srcs] }); const m = mesh(range, t); m.receiveShadow = g.get; J.meshes.push(m); }
    for (const [s, l] of sides) { const range = yield* run(l), t = shadeOf(s), m = mesh(range, t); m.castShadow = true; J.cast.push(m); }
    J.verts = nv; J.done = true; return J;
  } finally { if (!J.done) { for (const q of J.bufs) gl.deleteBuffer(q); J.rig.dispose(); J.own.forEach(m => m.dispose()); } }      // the car went away meanwhile
}
const shades = new Map(), shadeOf = s => { if (!shades.has(s)) shades.set(s, new T.MeshBasicMaterial({ shadowSide: s })); return shades.get(s); };      // only says which side the sun looks at, it is never drawn itself
function free(J) { if (!J || J.dead) return; J.dead = true; for (const m of [...J.meshes, ...J.cast]) { m.removeFromParent(); m.geometry.dispose(); m.geometry.attributes = {}; m.geometry.index = null; } const gl = G.renderer.getContext(); for (const q of J.bufs) gl.deleteBuffer(q); J.rig.dispose(); J.own.forEach(m => m.dispose()); }

/* ---------- before a picture: where every piece is now, and whether it is still what it was ---------- */
function pose(J) {
  const M = J.e.mesh.matrixWorld, R = J.rig.boneMatrices; let moved = false, odd = 0; i4.copy(M).invert(); for (const n of J.nodes) if (n.up) { n.cut = n.up.cut || n.o.parent !== n.p; n.ok = n.o.visible && n.up.ok && !n.cut; }
  for (const x of J.mats) { const s = x.srcs[0]; if (!same(s, x.t)) { x.t.color.copy(s.color); x.t.roughness = s.roughness; x.t.metalness = s.metalness; x.t.emissive?.copy(s.emissive); x.t.emissiveIntensity = s.emissiveIntensity; if (x.t.map !== s.map) { x.t.map = s.map; } } x.g.bad = null; for (let i = 1; i < x.srcs.length; i++) if (!same(x.srcs[i], s)) (x.g.bad ||= new Set()).add(x.srcs[i]); }
  const e = J.e, all = !!(e.bending || e.rt?.crumple || J.fresh-- > 0), t = J.turn = (J.turn + 1) % 8, E = m4.elements; if (e.bending || e.rt?.crumple) J.fresh = 8;      // how a piece looks: an eighth of them is asked every picture, all of them while the car is being bent
  for (const p of J.pieces) {
    const o = p.o, at = p.i * 16; if (!p.gone && (p.n.cut || (all || p.i % 8 === t || p.g?.bad) && ((p.show ? o.material !== p.mat : sideOf(o.material) !== p.side) || casts(o) !== p.cast || shape(o) !== p.geo || stamp(p.geo) !== p.ver || p.g?.bad?.has(p.mat)))) p.gone = true;
    p.off = p.gone || !p.n.ok; if (p.gone) odd++; if (p.off) { if (R[at + 15]) { R.fill(0, at, at + 16); moved = true; } continue; }
    m4.multiplyMatrices(i4, o.matrixWorld); for (let i = 0; i < 16; i++) if (Math.abs(R[at + i] - E[i]) > 2e-6) { for (let j = 0; j < 16; j++) R[at + j] = E[j]; moved = true; break; }
  }
  if (odd !== J.odd) { J.odd = odd; J.at = G.time; } if (moved) J.rig.boneTexture.needsUpdate = true;
}
const sunny = new T.Vector3(), hid = [];
// Can the shadow of this car reach the picture? It lies in a tube away from the sun, down to the ground. Mirrors and photographs look elsewhere with the same shadows: near ones stay.
function shades1(J, cam) { sph.copy(J.ball).applyMatrix4(J.e.mesh.matrixWorld); if (sph.center.distanceToSquared(cam.position) < 900 && (G.me?.seat || G.me?.held || G.mirror)) return true; const l = Math.min(90, (sph.radius * 2 + 3) / Math.max(.05, -sunny.y)); a.copy(sph.center); for (let d = 0; d <= l; d += sph.radius) { sph.center.copy(a).addScaledVector(sunny, d); if (fr.intersectsSphere(sph)) return true; } return false; }
let cam0 = null; function before(r, scene, cam) {
  if (hid.length) after(); cam0 = cam; if (!say.on) return; fr.setFromProjectionMatrix(pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth);
  for (const c of cars.values()) { const J = c.live; if (!J || !J.e.mesh.parent || !J.e.mesh.visible) continue; sph.copy(J.ball).applyMatrix4(J.e.mesh.matrixWorld); const seen = J.seen = fr.intersectsSphere(sph); pose(J); for (const p of J.pieces) if (p.show && !p.gone) { p.m = p.o.layers.mask; p.o.layers.mask = 0; hid.push(p); } for (const m of J.meshes) { m.visible = seen; m.matrixWorld.copy(J.e.mesh.matrixWorld); } }
}
function after() { for (const p of hid) p.o.layers.mask = p.m; hid.length = 0; for (const c of cars.values()) if (c.live) for (const m of c.live.meshes) m.visible = false; }
function shadows(r) {                                                   // the shadow pieces are there only while the sun looks
  const S = r.shadowMap, was = S.render; S.render = function (lights, scene, cam) {
    if (scene !== G.scene || !say.on || !hid.length || !S.autoUpdate && !S.needsUpdate) return was.call(this, lights, scene, cam); const L = [], own = []; sunny.copy(G.sun.target.position).sub(G.sun.position).normalize();
    for (const c of cars.values()) { const J = c.live; if (!J || !J.e.mesh.parent || !J.e.mesh.visible) continue; for (const p of J.pieces) if (!p.show && p.cast && !p.gone) { p.o.castShadow = false; own.push(p.o); } if (shades1(J, cam)) for (const m of J.cast) { m.matrixWorld.copy(J.e.mesh.matrixWorld); m.visible = true; L.push(m); } } try { return was.call(this, lights, scene, cam); } finally { for (const m of L) m.visible = false; for (const o of own) o.castShadow = true; }
  };
}

/* ---------- making them, one at a time ---------- */
let job = null, beat = 0; const drop = e => { const c = cars.get(e); if (!c) return; if (job?.c === c) { job.g.return(); job = null; } free(c.live); free(c.next); cars.delete(e); };
on('spawn', e => { if (e.def.parts) cars.set(e, { live: null, next: null, look: 0, count: 0, calm: G.time, n: -1 }); }); on('remove', drop);
for (const n of ['mount', 'unmount']) on(n, (e, to) => { const c = to && cars.get(to); if (c) { c.look = 0; c.calm = G.time; } });
// what is drawn by itself and need not be
const loose1 = (e, J) => { const had = J && new Set(J.pieces.filter(p => !p.gone).map(p => p.o)); let n = 0; const walk = o => { for (const k of o.children) if (k.visible) { if (!had?.has(k) && !J?.never.has(k) && fits(k)) n++; walk(k); } }; walk(e.mesh); return n; };
system({ name: 'joined', order: 98, init() { if (!G.renderer) return; G.scene.add(root); G.scene.onBeforeRender = before; G.scene.onAfterRender = after; shadows(G.renderer); specks(); }, frame() {
  if (!G.renderer || G.view || ++beat < 8) return; const eye = G.camera.position, t0 = performance.now();
  for (const [e, c] of cars) {
    if (c.next) { const J = c.next; J.since++; if (J.since > 2 && J.meshes.every(m => m.layers.mask)) { free(c.live); c.live = J; c.next = null; c.look = G.time + .5; } }      // ready.js has made their surfaces
    if (G.time < c.look || c.next || job?.c === c || performance.now() - t0 > STEP / 3) continue; c.look = G.time + .5 + (e.id % 7) * .03; c.d = e.mesh.position.distanceToSquared(eye); if (c.d > FAR * FAR * 1.4) { free(c.live); c.live = null; continue; }
    const n = loose1(e, c.live), bent = e.bending || e.rt?.crumple; if (n !== c.n || bent) { c.n = n; c.calm = G.time; } c.want = n && !bent && c.d < FAR * FAR && G.time - c.calm > (c.live ? n > 5 ? CALM : 4 : .2) ? n : 0;
  }
  if (!job) { let best = null; for (const [e, c] of cars) if (c.want && !c.next && e.mesh.parent && (!best || c.d < best.c.d)) best = { e, c }; if (best) { best.c.want = 0; job = { ...best, g: make(best.e) }; } }
  if (job) { let r; do r = job.g.next(); while (!r.done && performance.now() - t0 < STEP); if (r.done) { const { c, e } = job, J = r.value; job = null; if (J) { say.made++; const l = new Set(J.pieces.map(p => p.o)); J.never = new Set(); e.mesh.traverse(o => { if (o.isMesh && !l.has(o) && fits(o)) J.never.add(o); }); J.at = G.time; root.add(...J.meshes, ...J.cast); for (const m of J.meshes) G.newcomer?.(m); c.next = J; c.n = 0; } else c.calm = G.time + 1; } }
  const d = performance.now() - t0; if (d > say.worst) say.worst = d;
} });
// Every surface once with matrices, behind the loading screen, and once in the shadow: the first car would wait for them otherwise
function specks() {
  const g = new T.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['color', 3], ['uv', 2]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(3 * n), n)); g.setAttribute('skinIndex', new T.BufferAttribute(new Uint16Array(12), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(new Uint8Array(12).fill(255), 4, true));      // in the very number formats of a copy, or the chip gets it told a second time
  g.boundingSphere = new T.Sphere(new T.Vector3(), 1); const rig = new Rig(1);
  const p = new T.DataTexture(new Uint8Array(4).fill(255), 1, 1); p.colorSpace = T.SRGBColorSpace; p.needsUpdate = true; const S = o => new T.MeshStandardMaterial(o), B = o => new T.MeshBasicMaterial(o);
  for (const [t, get] of [...Object.values(MAT).filter(plainMat).map(m => [twinOf(m), true]), [S({ map: p, normalMap: p, roughnessMap: p, metalnessMap: p }), true], [S({ side: T.DoubleSide }), true], [S({ vertexColors: true }), true], [S(), false], [B(), false], [B({ map: p, toneMapped: false }), false]]) { const m = new T.SkinnedMesh(g, t); m.bindMode = T.DetachedBindMode; m.bind(rig, new T.Matrix4()); m.boundingSphere = g.boundingSphere; m.receiveShadow = get; m.castShadow = true; m.frustumCulled = false; m.raycast = nil; m.userData.ghost = true; root.add(m); let n = 0; m.onAfterRender = () => { if (++n > 2) m.visible = false; }; }
}
