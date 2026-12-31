// Dead cars by the road. The same bodies, doors and lids as the ones that still drive (cars.js), stripped, bent, eaten by rust, sunk into the ground, and baked into one piece each.
//   HULKS                their names: scenery (nature.js SHAPES, placed by world.js) and place_wreck (places.js)
//   hulk(name)        → { geo, boxes, up }: geometry with colours (alpha: how much paint is left, 0 none), y = 0 is the ground; boxes [{ w, h, d, p, q }] to stand against
// The surface itself, rust, flaking paint and the holes in the sheet, is painted by the shader (look.js hulkGLSL).
import * as T from 'three';
import { PI, clamp, lerp, smooth, fbm, vnoise, kit, MAT } from '../lib.js';
import { CARS } from '../cardata.js';
import { carArt, partArt } from './cars.js';
import { field } from '../carwreck.js';

// on: what is still there, and how far it stands open (0 shut); wheels: which are left; lies: what came off and lies beside it, [x, z, turn]
// pose: [pitch, turn, roll], down: how deep it has sunk; dents as in carwreck.js [x, y, z cm, direction * 100, depth mm, reach cm, width cm]; cave: how far the roof has come down
const LIST = {
  hulk0: { body: 'mallow', paint: '#8fa79c', on: { doorL: .85, doorBL: 0, doorBR: .1, trunk: .12, bumperB: 0, seatR: 1, seatBL: 1, seatBR: 1 }, wheels: ['wheelBR'], lies: { hood: [2.1, 2.5, .6] }, pose: [.012, 0, -.035], down: .27, cave: .10, dents: [[-92, 70, 120, 100, -10, 0, 210, 60, 60], [20, 60, 255, -10, 0, -100, 300, 90, 70], [90, 60, -170, -100, 0, 20, 120, 50, 50]] },
  hulk1: { body: 'muckle', paint: '#a86a4a', on: { hood: .8, doorR: .6, bumperF: 0, seatL: 1, lampL: 0 }, wheels: ['wheelFL', 'wheelBR'], lies: { doorL: [2.2, -.4, 1.9] }, pose: [.055, 0, .05], down: .20, cave: .05, dents: [[96, 75, 130, -100, 0, 0, 160, 60, 55], [-60, 140, -40, 20, -100, 0, 180, 50, 70]] },
  hulk2: { body: 'wattle', paint: '#b9a27a', on: { bumperB: 0, trunk: .6, doorR: 0, doorBR: 0, doorBL: .25, seatL: 1, seatBR: 1, exhaust: 0 }, wheels: ['wheelFR', 'wheelBL'], lies: { hood: [-2.3, 1.9, .8] }, pose: [.03, .1, 1.36], down: .22, cave: .12, dents: [[88, 80, -40, -100, 0, 0, 200, 80, 80], [-30, 60, 190, 0, 0, -100, 260, 70, 80]] },
  hulk3: { body: 'shiv', paint: '#9a8f45', on: { trunk: .05, bumperB: 0, exhaust: 0, doorL: .3 }, wheels: ['wheelBL', 'wheelFR'], lies: { hood: [-2.0, 1.2, -.9] }, pose: [-.03, 0, PI + .07], down: .42, cave: .30, dents: [[-85, 60, 60, 100, 0, 0, 180, 60, 60]] },
  hulk4: { body: 'nettle', paint: '#6f8791', on: { trunk: .9, doorR: 0, seatL: 1, bumperB: 0, hood: 0 }, wheels: ['wheelBL'], lies: { doorL: [2.0, -1.7, .4] }, pose: [.16, 0, -.07], down: .36, cave: .07, dents: [[0, 60, 220, 0, 0, -100, 380, 110, 110], [86, 65, -60, -100, 0, 0, 170, 60, 60]] },
};
export const HULKS = Object.keys(LIST), STANDING = ['hulk0', 'hulk1', 'hulk4'];

const DROP = /^(glow|needle|figures|plate|mirrorGlass|cap|drain|key|pedal|lamp:|wind|rearw|screen|lens|glass|beam|gear)/, V = () => new T.Vector3(), a = V(), b = V(), c = V(), n = V(), m = V(), col = new T.Color(), soot = new T.Color('#33251c');
const bare = o => o.material.transparent || o.material.isMeshBasicMaterial || DROP.test(o.name) || o.userData.glass || o.userData.crack;

/* a triangle soup [x, y, z, nx, ny, nz, r, g, b, paint] * 3, in the metres of the car */
function soup(root, out, dark) {
  root.updateMatrixWorld(true); root.traverse(o => {
    if (!o.isMesh || !o.geometry.attributes.position) return; for (let p = o; p; p = p.parent) if (!p.visible || DROP.test(p.name)) return; if (bare(o)) return;
    const g = o.geometry, P = g.attributes.position, N = g.attributes.normal, C = o.material.vertexColors && g.attributes.color, I = g.index, look = o.material.userData.look, k = look === 'paint' ? 1 : look === 'metal' ? .15 : look === 'rubber' ? 0 : .5, W = o.matrixWorld, R = new T.Matrix3().getNormalMatrix(W), flip = W.determinant() < 0, cnt = (I || P).count;
    for (let i = 0; i < cnt; i += 3) { const t = []; for (let j = 0; j < 3; j++) { const q = i + (flip ? 2 - j : j), v = I ? I.getX(q) : q; a.fromBufferAttribute(P, v).applyMatrix4(W); if (N) n.fromBufferAttribute(N, v).applyMatrix3(R).normalize(); else n.set(0, 1, 0); if (C) col.setRGB(C.getX(v), C.getY(v), C.getZ(v)); else col.setRGB(1, 1, 1); col.multiply(o.material.color); if (k < 1) col.lerp(soot, k ? dark : .5); t.push([a.x, a.y, a.z, n.x, n.y, n.z, col.r, col.g, col.b, k]); } out.push(t); }
  }); return out;
}
/* sheets that are to bend need corners in the middle: every edge that is too long is halved, and since both neighbours halve it, no gaps open */
const half = (p, q) => p.map((v, i) => (v + q[i]) / 2), long = (p, q, l) => (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 > l * l;
function finer(list, l) {
  for (let r = 0; r < 4; r++) { const o = []; let any = false; for (const t of list) { if (t[0][9] < .4) { o.push(t); continue; } const [p, q, s] = t, e = [long(p, q, l), long(q, s, l), long(s, p, l)], k = e[0] + e[1] + e[2]; if (!k) { o.push(t); continue; } any = true;
    if (k === 3) { const x = half(p, q), y = half(q, s), z = half(s, p); o.push([p, x, z], [x, q, y], [z, y, s], [x, y, z]); continue; }
    const i = k === 1 ? e.indexOf(true) : (e.indexOf(false) + 1) % 3, [A, B, D] = [t[i], t[(i + 1) % 3], t[(i + 2) % 3]], x = half(A, B); if (k === 1) o.push([A, x, D], [x, B, D]); else { const y = half(B, D); o.push([A, x, D], [x, B, y], [x, y, D]); } } list = o; if (!any) break; }
  return list.map(t => t.map(p => p.slice()));                         // neighbours shared their new corners; from here on each triangle has its own
}
const face = (t, o) => { a.set(t[1][0] - t[0][0], t[1][1] - t[0][1], t[1][2] - t[0][2]); b.set(t[2][0] - t[0][0], t[2][1] - t[0][1], t[2][2] - t[0][2]); return o.crossVectors(a, b).normalize(); };
function bend(list, S, X) {
  const o = V(), was = V(), now = V(); for (const t of list) { face(t, was); for (const p of t) {
    o.set(0, 0, 0); field(S.dents, p[0], p[1], p[2], o); const up = smooth(X.belt - .05, X.H, p[1]), mid = 1 - .55 * smooth(0, X.W / 2, Math.abs(p[0])); o.y -= S.cave * up * mid * (.7 + .6 * vnoise(p[2] * 2.1 + 9, p[0] * 2.3, 5)); const w = .016 * (p[9] > .4 ? 1 : 0); o.x += (fbm(p[2] * 4.1, p[1] * 4.7, 3) - .5) * w * 2; o.y += (fbm(p[0] * 4.3, p[2] * 3.9, 7) - .5) * w * 2; p[0] += o.x; p[1] += o.y; p[2] += o.z;
  } face(t, now); if (!(now.lengthSq() > .5)) continue; for (const p of t) { n.set(p[3] + now.x - was.x, p[4] + now.y - was.y, p[5] + now.z - was.z); if (n.lengthSq() < .04) n.copy(now); n.normalize(); p[3] = n.x; p[4] = n.y; p[5] = n.z; } }
}
const part = (kind, body, slot, S) => { const X = CARS[body].slots[slot], art = { doorL: 'door', doorR: 'door', doorBL: 'door', doorBR: 'door', bumperF: 'bumper', bumperB: 'bumper', lampL: 'lamp', lampR: 'lamp', exhaust: 'exhaust', hood: 'hood', trunk: 'trunk' }[slot] || (slot.startsWith('seat') ? 'seat' : slot.startsWith('wheel') ? CARS[body].wheel : null); return X && partArt[art]?.({ body, slot, paint: S.paint, side: slot.endsWith('R') ? -1 : 1, size: X.size }); };

/* what nobody sees of a car that still stands on its wheels: axles, shaft, tank, sump, exhaust, springs */
function belly(X) {
  const k = kit(), f = X.slots.wheelFL.at, r = X.slots.wheelBL.at, y = X.clear, w = f[0] * 2, c = '#4a3a30', d = '#3a302a', l = (f[2] + r[2]) / 2;
  k.cyl(.035, .035, w, c, 0, r[1], r[2], 0, 0, PI / 2).ball(.13, c, .04, r[1], r[2], [1, 1, 1.15]).cyl(.03, .03, w, c, 0, f[1], f[2] - .05, 0, 0, PI / 2).box(.5, .1, .14, d, 0, y - .02, f[2] - .05);
  k.cyl(.036, .036, f[2] - r[2] - .75, d, .02, y - .01, l - .22, PI / 2).cyl(.1, .15, .55, c, .02, y + .02, f[2] - .42, PI / 2).slab([[-.26, -.05], [.2, -.05], [.26, .08], [-.3, .08]], .36, d, 0, y - .03, f[2] + .28, .03);
  k.slab([[-.24, -.07], [.24, -.07], [.28, .07], [-.28, .07]], .74, '#5a4a3a', .12, y - .02, r[2] + .62, .04).box(.03, .16, .5, d, .3, y - .03, r[2] + .62).box(.03, .16, .5, d, -.08, y - .03, r[2] + .62);
  for (const s of [-1, 1]) k.box(.09, .08, f[2] - r[2] + .9, c, s * w * .3, y - .02, l).slab([[-.55, .05], [0, -.05], [.55, .05], [.55, .075], [0, -.015], [-.55, .075]], .06, d, s * w * .37, r[1] - .02, r[2], .004).cyl(.028, .028, .34, d, s * w * .36, r[1] + .1, r[2] + .12, .5);
  k.tube([[-.2, y, f[2] + .1], [-.34, y - .05, f[2] - .5], [-.36, y - .05, l], [-.4, y - .04, r[2] + .5], [-.44, y + .02, r[2] + .1], [-.46, y - .02, r[2] - .5]], .028, '#54402f', 26, 8).add(new T.CapsuleGeometry(.085, .42, 3, 12), '#5a4433', -.37, y - .05, l - .1, PI / 2, 0, 0, [1.25, 1, .8]); return k.mesh(MAT.metal);
}
const made = {};
export function hulk(name) {
  if (made[name]) return made[name]; const S = LIST[name], X = CARS[S.body], list = [], beside = [], e = { state: { body: S.body, paint: S.paint }, id: 0 }, M = new T.Matrix4(), Q = new T.Quaternion(), one = new T.Vector3(1, 1, 1);
  soup(carArt[S.body](e), list, .55);
  for (const slot of [...Object.keys(S.on), ...S.wheels]) {
    const g = part(0, S.body, slot, S); if (!g) continue; const P = X.slots[slot], open = S.on[slot] || 0, H = P.hinge; const r = new T.Group(), h = new T.Group(); r.position.set(...P.at); r.rotation.set(...(P.rot || [0, 0, 0])); if (slot.startsWith('wheel') && slot.endsWith('R')) r.rotateY(PI);
    if (H && !H.slide && open) { h.position.set(...H.at); h.rotation[H.axis || 'y'] = H.angle * open; g.position.sub(m.set(...H.at)); h.add(g); r.add(h); } else { if (H?.slide && open) r.position.add(m.set(...H.slide).multiplyScalar(open)); r.add(g); } soup(r, list, .6);
  }
  if (Math.abs(S.pose[2]) > 1) soup(belly(X), list, .35);
  { const k = kit(), a = Object.keys(X.slots).filter(s => s.startsWith('wheel')); for (const s of a) { const [x, y, z] = X.slots[s].at; k.cyl(.11, .12, .06, '#4a3a30', x - Math.sign(x) * .09, y, z, 0, 0, PI / 2, 12); if (x > 0) k.cyl(.032, .032, x * 2 - .2, '#3a302a', 0, y, z, 0, 0, PI / 2, 7); } if (a.length) soup(k.mesh(MAT.metal), list, .35); }      // drums and axles, also where a wheel is gone
  for (const slot in S.lies) { const g = part(0, S.body, slot, S), [x, z, ry] = S.lies[slot]; if (!g) continue; const r = new T.Group(), f = new T.Group(); if (slot.startsWith('door')) f.rotation.z = PI / 2 * (slot.endsWith('L') ? 1 : -1); f.add(g); r.add(f); r.rotation.set(.05, ry, -.07); r.position.set(x, .05, z); soup(r, beside, .5); }
  let body = finer(list, .36); bend(body, S, X);
  /* how it lies: turned about the middle of the car, then down until its lowest corner is `down` under the ground */
  Q.setFromEuler(new T.Euler(S.pose[0], S.pose[1], S.pose[2], 'YXZ')); let low = 1e9; const mid = m.set(0, X.H / 2, 0).clone(); for (const t of body) for (const p of t) { a.set(p[0], p[1], p[2]).sub(mid).applyQuaternion(Q); low = Math.min(low, a.y); } const lift = -low - S.down;
  M.compose(a.copy(mid).negate().applyQuaternion(Q).add(b.set(0, lift, 0)), Q, one); for (const t of body) for (const p of t) { a.set(p[0], p[1], p[2]).applyMatrix4(M); n.set(p[3], p[4], p[5]).applyQuaternion(Q); p[0] = a.x; p[1] = a.y; p[2] = a.z; p[3] = n.x; p[4] = n.y; p[5] = n.z; }
  body = body.filter(t => t.some(p => p[1] > -.12)); const all = [...body, ...beside], N = all.length * 3, pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), cs = new Float32Array(N * 4); let i = 0;
  /* the sun has bleached the paint, unevenly; close to the ground there is less of it */
  for (const t of all) for (const p of t) { const k = p[9] * (p[9] === 1 ? clamp(.35 + .75 * fbm(p[0] * 1.7 + 4, p[2] * 1.5 + p[1] * 1.9, 11) + .25 * smooth(.1, .8, p[1])) : 1), g = .3 * p[6] + .59 * p[7] + .11 * p[8], f = p[9] === 1 ? .35 : 0; pos.set([p[0], p[1], p[2]], i * 3); nor.set([p[3], p[4], p[5]], i * 3); cs.set([lerp(p[6], g, f), lerp(p[7], g, f), lerp(p[8], g, f), k], i * 4); i++; }
  const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(pos, 3)); geo.setAttribute('normal', new T.BufferAttribute(nor, 3)); geo.setAttribute('color', new T.BufferAttribute(cs, 4)); geo.computeBoundingSphere();
  const boxes = X.boxes.filter(k => (!k.slot || S.on[k.slot] === 0)).map(k => { const roof = k.at[1] > X.belt + .1; return { w: k.size[0], h: k.size[1], d: k.size[2], p: a.set(k.at[0], k.at[1] - (roof ? S.cave * .8 : 0), k.at[2]).applyMatrix4(M).toArray(), q: Q.toArray() }; }).filter(k => k.p[1] > -.6);
  return made[name] = { geo, boxes, tris: all.length };
}
