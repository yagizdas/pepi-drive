// The end of the big machine, shapes only: scrap that flies (rubble.js) and the wreckage round the hole (collapse.js).
//   makeDebris(n)     → { mesh, shift, drop(p, v, size, floor), tick(dt, each) }: tumbling pieces, a picture only. each(p, age, piece) is called for whatever still burns
//   ruin(kind)        → { mesh, boxes }: one piece of the machine, half in the ground
import * as T from 'three';
import { PI, TAU, clamp, lerp, hash, kit, group } from '../lib.js';

const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), RUST = '#6b3a26', DARK = '#2b2522', IRON = '#4a4039', HAZ = '#c99a24';
const beam = (k, len, c = RUST, s = 1) => { k.box(len, .09 * s, .56 * s, c, 0, .26 * s, 0).box(len, .09 * s, .56 * s, c, 0, -.26 * s, 0).box(len, .5 * s, .08 * s, DARK, 0, 0, 0); for (let x = -len / 2 + .4; x < len / 2; x += .95) k.box(.07 * s, .46 * s, .5 * s, IRON, x, 0, 0); };

/* ---------- what flies off it ---------- */
export function makeDebris(n = 96) {
  const k = [kit(), kit(), kit()]; beam(k[0], 2.6, RUST, .7); k[1].box(1.7, .07, 1.2, RUST).box(1.7, .16, .08, IRON, 0, .1, .4).box(1.7, .16, .08, IRON, 0, .1, -.4).box(.5, .06, .7, HAZ, .7, .08, 0); k[2].cyl(.42, .42, 1.1, IRON, 0, 0, 0, .3, 0, 0, 12).box(.9, .5, .6, DARK, .3, -.3, .2).tube([[0, .5, 0], [.4, .9, .1], [.9, .7, .4]], .07, '#14110f', 8, 5);
  const G1 = new T.Group(), sets = k.map(x => { const m = new T.InstancedMesh(x.geo(), new T.MeshStandardMaterial({ vertexColors: true, roughness: .85, metalness: .2 }), Math.ceil(n / 3)); m.frustumCulled = false; m.raycast = () => {}; m.castShadow = true; G1.add(m); return m; }), M = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), S = V(), L = Array.from({ length: n }, (_, i) => ({ m: sets[i % 3], i: Math.floor(i / 3), p: V(), v: V(), a: V(), w: V(), t: 99, s: 0, floor: null })); let at = 0, live = 0; M.makeScale(0, 0, 0); for (const o of L) o.m.setMatrixAt(o.i, M); G1.visible = false;
  return { mesh: G1, shift(dx, dz) { for (const o of L) { o.p.x -= dx; o.p.z -= dz; } },
    drop(p, v, size, floor) { const o = L[at = (at + 1) % n], r = Math.random; o.p.copy(p); o.v.copy(v); o.a.set(r() * 6, r() * 6, r() * 6); o.w.set(r() * 6 - 3, r() * 6 - 3, r() * 6 - 3); o.t = 0; o.s = size; o.floor = floor; o.down = 0; live = 1; return o; },
    tick(dt, each) { G1.visible = !!live; if (!live) return; live = 0; for (const o of L) { if (o.t > 14) continue; live = 1; o.t += dt; if (!o.down) { o.v.y -= 15 * dt; o.p.addScaledVector(o.v, dt); o.a.addScaledVector(o.w, dt); const y = o.floor(o.p.x, o.p.z) + .28 * o.s; if (o.p.y < y) { o.p.y = y; if (o.v.y < -5) { o.v.multiplyScalar(.4); o.v.y *= -.7; o.w.multiplyScalar(.6); each(o.p, o.t, o, true); } else o.down = o.t; } }
      if (o.t < 9) each(o.p, o.t, o, false); M.compose(o.p, q.setFromEuler(e.set(o.a.x, o.a.y, o.a.z)), S.setScalar(o.s * clamp((14 - o.t) * .8))); o.m.setMatrixAt(o.i, M); } for (const m of sets) m.instanceMatrix.needsUpdate = true; } };
}

/* ---------- torn bits: nothing of it comes down in one piece. About 2 to 4 m each at size 1 ---------- */
export const SHARDS = 14; const cache = new Map();
function shard(i) {
  if (cache.has(i)) return cache.get(i); const k = kit(), h = j => hash(i * 13 + j, 9), PLATE = '#5e3323', SCORCH = '#1f1917'; let boxes = [[2.6, .5, 2, 0, .25, 0]];
  const torn = (r, n, seed) => Array.from({ length: n }, (_, j) => { const a = j / n * TAU, q = r * (.55 + .6 * hash(seed + j, 3)); return [Math.cos(a) * q * 1.25, Math.sin(a) * q]; }), flat = (pts, w, c, y = 0, rx = 0, rz = 0) => { const q = kit(); q.slab(pts, w, c, 0, 0, 0, .02); k.raw(q.geo().applyMatrix4(new T.Matrix4().compose(V(0, y, 0), new T.Quaternion().setFromEuler(new T.Euler(PI / 2 + rx, 0, rz)), V(1, 1, 1)))); };
  if (i < 4) { flat(torn(1.5, 9 + i, i * 20), .09, [PLATE, RUST, '#70402a', DARK][i], .3, h(1) * .3); flat(torn(.9, 7, i * 20 + 11), .07, SCORCH, .75, .7 + h(2) * .5, .6); for (let j = 0; j < 3; j++) k.box(.09, .3, 1.5 + h(j) * .8, IRON, -.8 + j * .75, .18, 0, h(j + 3) * .2, 0, 0); if (i % 2) for (let j = 0; j < 4; j++) k.box(.24, .03, 1.0, HAZ, -.9 + j * .5, .37, .1, h(1) * .3, .5, 0); }
  else if (i === 4 || i === 5) { for (const s of [-1, 1]) { const q = kit(); beam(q, 1.9, s < 0 ? RUST : IRON, .7); k.raw(q.geo().applyMatrix4(new T.Matrix4().compose(V(s * .85, .35 + (s > 0 ? .4 : 0), 0), new T.Quaternion().setFromEuler(new T.Euler(h(4) * .7, s * .2, s * (.25 + h(5) * .5))), V(1, 1, 1)))); } for (let j = 0; j < 5; j++) k.box(.05, .5, .12, SCORCH, 1.7 + h(j) * .2, .7 + h(j + 5) * .4, -.2 + j * .1, h(j), 0, .7); boxes = [[3.4, .7, .6, 0, .45, 0]]; }
  else if (i === 6) { k.tube([[-1.5, .2, 0], [-.6, .3, .1], [.1, .75, 0], [.5, 1.5, -.2]], .27, '#8a7a68', 14, 10).cyl(.42, .42, .1, IRON, -1.5, .2, 0, 0, 0, PI / 2, 14).tube([[-1.2, .1, .5], [0, .2, .7], [1.4, .1, .4]], .11, '#9c3b22', 10, 7); boxes = [[2.4, .7, .9, -.2, .35, .2]]; }
  else if (i === 7) { for (const a of [-.4, .4]) for (const b of [0, .8]) k.box(2.6 + h(a * 5 + b) * .8, .11, .11, '#a2452c', h(b + 2) * .3, .1 + b, a, 0, 0, b * .08); for (let j = 0; j < 4; j++) k.box(1.0, .07, .07, '#8a3a26', -.9 + j * .62, .5, j % 2 ? .4 : -.4, 0, 0, j % 2 ? .85 : -.85); boxes = [[2.8, .9, .9, 0, .45, 0]]; }
  else if (i === 8) { for (let j = 0; j < 4; j++) { const a = j * .32; k.box(.85, .16, 1.5, '#4b443d', -1.2 + j * .85, .12 + a * a * .5, 0, 0, 0, a * .5).box(.12, .22, 1.5, '#7b746a', -1.2 + j * .85, .28 + a * a * .5, 0, 0, 0, a * .5); } boxes = [[3.4, .5, 1.5, 0, .25, 0]]; }
  else if (i === 9) { k.torus(1.5, .19, DARK, 0, .1, 0, PI / 2 - .2, 0, 0, 22, TAU * .36); for (let j = 0; j < 7; j++) { const a = j / 7 * TAU * .36; k.box(.5, .26, .3, j % 2 ? IRON : RUST, Math.cos(a) * 1.5, .16, Math.sin(a) * 1.5, 0, -a, 0); } boxes = [[1.4, .5, 1.6, .8, .25, .8]]; }
  else if (i === 10) { k.slab([[-.3, 0], [.35, 0], [.75, 2.4], [-.55, 2.1]], .07, '#8a4a30', 0, .3, 0, .02).cyl(.4, .45, .4, IRON, 0, .2, 0, PI / 2, 0, 0, 14); boxes = [[1, .6, .6, 0, .3, 0]]; }
  else if (i === 11) { for (let j = 0; j < 9; j++) k.box(.16, 1.6 - Math.abs(j - 4) * .14, .07, j % 2 ? '#2c5450' : '#23433f', -1.2 + j * .3, .8 - j * .04, Math.sin(j * .7) * .22, .15 * Math.sin(j), Math.sin(j * .7) * .4, 0); k.box(2.6, .12, .14, RUST, 0, .08, 0); boxes = [[2.6, 1.4, .5, 0, .7, 0]]; }
  else if (i === 12) { k.cyl(.6, .6, 1.3, '#4d5a4e', 0, .6, 0, 0, 0, PI / 2 - .1, 16).cyl(.22, .22, 1.8, '#8a8379', .1, .62, 0, 0, 0, PI / 2 - .1, 10).box(1.3, .2, 1, DARK, 0, .08, 0).box(.5, .35, .4, IRON, .1, 1.2, .1, .3); for (let j = 0; j < 5; j++) k.torus(.62, .03, IRON, -.5 + j * .24, .6, 0, 0, PI / 2, 0, 18); boxes = [[1.5, 1.3, 1.1, 0, .6, 0]]; }
  else { k.torus(1.05, .4, '#171412', 0, .32, 0, PI / 2 - .12, 0, 0, 18, TAU * .55).cyl(.72, .72, .4, RUST, 0, .3, 0, .12, 0, 0, 16).cyl(.28, .28, .66, IRON, 0, .34, 0, .12, 0, 0, 12); boxes = [[2, .7, 2, 0, .35, 0]]; }
  const r = { get mesh() { return new T.Mesh(this.geo, this.mat); }, boxes }, m = k.mesh('matte'); r.geo = m.geometry; r.mat = m.material; cache.set(i, r); return r;
}

/* ---------- what is left of it ---------- */
export const RUINS = 8;                                                // 5 to 7: a ring of its exhaust, the roller, a lamp arm
export function ruin(i) {
  if (i >= RUINS) return shard(i - RUINS);
  const k = kit(), h = j => hash(i * 7 + j, 5); let boxes; if (i === 0) { for (const s of [-1, 1]) for (let y = -2; y < 9; y += .1) if (Math.round(y * 10) % 24 === 0) { k.box(3.2, .24, .24, RUST, 0, y, s * 1.5).box(.24, .24, 3.2, RUST, s * 1.5, y, 0); } for (const a of [-1.5, 1.5]) for (const b of [-1.5, 1.5]) k.box(.34, 12, .34, DARK, a, 3.4, b); k.box(3.6, .5, 3.6, IRON, 0, 9.2, 0); boxes = [[3.4, 12, 3.4, 0, 3.4, 0]]; }
  else if (i === 1) { k.slab([[-4, -2], [-4.6, 3.8], [-1.5, 6.6], [1.2, 5.2], [3.8, 5.8], [4.4, -2]], .9, RUST, 0, 0, 0, .1); for (let z = -3; z < 4; z += 1.5) k.box(.5, 6.6, .3, IRON, .6, 1.4, z); k.box(.4, .7, 7.4, HAZ, .7, 1.2, 0); boxes = [[1.4, 8, 8.4, 0, 1.6, 0]]; }
  else if (i === 2) { k.torus(3.4, 1.0, '#171412', 0, 1.6, 0, 0, .3, 0, 30).cyl(2.6, 2.6, 1.3, RUST, 0, 1.6, 0, PI / 2, 0, .3, 20).cyl(.8, .8, 2.2, IRON, 0, 1.6, 0, PI / 2, 0, .3, 14); boxes = [[8, 7.6, 2.2, 0, 1.6, 0]]; }
  else if (i === 3) { k.box(2.9, 2.9, 8.4, '#2c5450', 0, 1.1, 0); for (let z = -4; z < 4.2; z += .7) for (const s of [-1, 1]) k.box(.12, 2.7, .3, '#23433f', s * 1.48, 1.1, z); k.box(3, .3, 8.6, RUST, 0, 2.5, 0); boxes = [[3, 3, 8.5, 0, 1.1, 0]]; }
  else if (i === 5) { for (let j = 0; j < 22; j++) { if (j > 14 && j < 19) continue; const a = j / 22 * TAU; k.box(1.05, .3, 3.4, j % 2 ? '#3a2a24' : RUST, Math.cos(a) * 3.3, 1.7 + Math.sin(a) * 3.3, 0, 0, 0, a + PI / 2); if (j % 2) k.cyl(.12, .12, .3, IRON, Math.cos(a) * 3.55, 1.7 + Math.sin(a) * 3.55, 1.2, 0, 0, a + PI / 2, 6); } k.torus(3.42, .24, DARK, 0, 1.7, -1.7, 0, 0, 0, 40).torus(3.42, .16, '#8a4a26', 0, 1.7, 1.7, 0, 0, 0, 40, TAU * .64); boxes = [[1, 6.6, 3.4, 3.2, 1.7, 0], [1, 6.6, 3.4, -3.2, 1.7, 0], [6, .8, 3.4, 0, -1.4, 0]]; }
  else if (i === 6) { k.cyl(1.7, 1.7, 8.2, '#1c1b1c', 0, 1, 0, 0, 0, PI / 2, 40); for (const s of [-1, 1]) k.torus(1.68, .09, IRON, s * 4.1, 1, 0, 0, PI / 2, 0, 36).cyl(.4, .4, .9, '#77706a', s * 4.4, 1, 0, 0, 0, PI / 2, 14).box(.3, 3, .6, RUST, s * 4.6, 2, .3, .5, 0, 0); boxes = [[8.4, 3, 3, 0, 1, 0]]; }
  else if (i === 7) { for (const a of [-.6, .6]) for (const b of [-.6, .6]) k.box(13, .16, .16, '#a2452c', 0, 1.1 + b, a); for (let j = 0; j < 9; j++) { const x = -6 + j * 1.5; for (const a of [-.6, .6]) k.box(1.9, .1, .1, '#8a3a26', x, 1.1, a, 0, 0, j % 2 ? .75 : -.75); k.box(.1, 1.2, .1, '#8a3a26', x, 1.1, -.6).box(.1, .1, 1.2, '#8a3a26', x, 1.7, 0); } k.cyl(.35, 1.2, .9, DARK, 5.2, .1, 1, .6, 0, .3, 16).cyl(1.05, 1.1, .08, '#b8a184', 5.05, -.3, 1.3, .6, 0, .3, 16); boxes = [[13, 1.5, 1.5, 0, 1.1, 0]]; }
  else { for (let j = 0; j < 4; j++) { const q = kit(); beam(q, 6 + h(j) * 3, [RUST, IRON][j % 2], 1.1); k.raw(q.geo().applyMatrix4(new T.Matrix4().compose(V((h(j + 9) - .5) * 2, .5 + j * .5, (h(j + 4) - .5) * 2), new T.Quaternion().setFromEuler(new T.Euler(0, h(j + 2) * 3, (h(j + 6) - .5) * .7)), V(1, 1, 1)))); } boxes = [[5, 2, 2.4, 0, .9, 0]]; }
  return { mesh: k.mesh('matte'), boxes };
}
