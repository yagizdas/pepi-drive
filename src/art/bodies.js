// Bodies of the cars and their panels, modelled in Blender (tools/forge/car.py writes art/bodies/<car>.json). They have no picture: colour and shade sit in the corners,
// and the surfaces are those of the rest of the game, so paint, rust, dirt, dents and holes work on them as on anything drawn in code.
//   has(car, slot)                      is there a model for this part ('shell', 'doorL', 'hood' ...)
//   build(car, slot, { paint, clean, slots, zone })   => a group; with slots (those of the car) the part lies round its own middle, without them it is where it was modelled
import * as T from 'three'; import { inflateSync } from 'three/examples/jsm/libs/fflate.module.js'; import { MAT } from '../lib.js'; import DATA from './bodies/index.js';
const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < a.length; i++) a[i] = t.charCodeAt(i); return a; };
const MIRROR = new T.MeshStandardMaterial({ vertexColors: true, roughness: .09, metalness: 1 });      // chrome somebody polishes
const own = (id, p) => !!DATA[id]?.m.some(m => m.p === p), cache = new Map();
// the slots of the right side wear the parts of the left one, all seats that of the driver
const find = (id, slot) => own(id, slot) ? [slot, false] : /R$/.test(slot) && own(id, slot.replace(/R$/, 'L')) ? [slot.replace(/R$/, 'L'), !slot.startsWith('seat')] : slot.startsWith('seat') && own(id, 'seatL') ? ['seatL', false] : slot.startsWith('bumper') && own(id, 'bumperF') ? ['bumperF', false] : null;
export const anchor = (id, what) => DATA[id]?.a?.[what] || null;      // places the model has ready for something: 'radio' = the middle of its face, in the car
export const has = (id, slot = 'shell') => !!find(id, slot);

function read(m, q) {                                                   // columns of differences, low bytes and high bytes apart
  const raw = inflateSync(bytes(m.d)), n = m.v, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), U = m.u ? new Float32Array(n * 2) : null, I = new Uint32Array(m.i); let o = 0;
  const col = (A, k, c, two, f) => { let v = 0; for (let i = 0; i < n; i++) { const z = two ? raw[o + i] | raw[o + n + i] << 8 : raw[o + i]; v += z >>> 1 ^ -(z & 1); A[i * k + c] = f(v); } o += two ? n * 2 : n; };
  for (const c of [0, 1, 2]) col(P, 3, c, 1, v => v * q); for (const c of [0, 1, 2]) col(N, 3, c, 0, v => v / 63); for (const c of [0, 1, 2]) col(C, 3, c, 0, v => (v / 127) ** 2); if (U) for (const c of [0, 1]) col(U, 2, c, 1, v => v / 1023);
  let top = 0; for (let i = 0; i < m.i; i++) { const v = top - (raw[o + i] | raw[o + m.i + i] << 8); I[i] = v; if (v >= top) top = v + 1; } return { n, P, N, C, U, I };
}
const mirror = g => { const P = g.P.slice(), N = g.N.slice(), I = g.I.slice(); for (let i = 0; i < P.length; i += 3) { P[i] = -P[i]; N[i] = -N[i]; } for (let i = 0; i < I.length; i += 3) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; } return { ...g, P, N, I }; };
const both = (a, b) => { const j = (x, y) => { const r = new Float32Array(x.length + y.length); r.set(x); r.set(y, x.length); return r; }, I = new Uint32Array(a.I.length + b.I.length); I.set(a.I); for (let i = 0; i < b.I.length; i++) I[a.I.length + i] = b.I[i] + a.n; return { n: a.n + b.n, P: j(a.P, b.P), N: j(a.N, b.N), C: j(a.C, b.C), U: a.U && b.U ? j(a.U, b.U) : null, I }; };
function geometry(g, kind) {
  const r = new T.BufferGeometry(); let U = g.U; r.setAttribute('position', new T.BufferAttribute(g.P, 3)); r.setAttribute('normal', new T.BufferAttribute(g.N, 3)); r.setAttribute('color', new T.BufferAttribute(g.C, 3)); r.setIndex(new T.BufferAttribute(g.n > 65535 ? g.I : new Uint16Array(g.I), 1)); r.computeBoundingBox(); r.computeBoundingSphere();
  if ((kind === 'paint' || kind === 'glass') && !U) { const b = r.boundingBox, w = b.max.z - b.min.z, x = b.max.x - b.min.x, h = Math.max(.001, b.max.y - b.min.y), c = w > x * (kind === 'glass' ? 1 : .5) ? 2 : 0, l = c ? b.min.z : b.min.x, s = c ? w : x; U = new Float32Array(g.n * 2); for (let i = 0; i < g.n; i++) { U[i * 2] = (g.P[i * 3 + c] - l) / s; U[i * 2 + 1] = (g.P[i * 3 + 1] - b.min.y) / h; } }
  if (U) r.setAttribute('uv', new T.BufferAttribute(U, 2)); r.userData.shared = true; return r;
}
const swap = n => n.replace(/L(B?)(\d*)$/, 'R$1$2');
function pieces(id, part, flip, at, rot, scale) {                       // [{ name, kind, geo }], kept: every car of the kind shares them
  const key = [id, part, flip, at, rot, scale].join(); if (cache.has(key)) return cache.get(key); const l = new Map(), d = DATA[id], put = (n, k, g) => { const q = n + '|' + k; l.set(q, l.has(q) ? [n, k, both(l.get(q)[2], g)] : [n, k, g]); };
  for (const m of d.m) if (m.p === part) { let g = read(m, d.q); if (flip) { g = mirror(g); } const n = flip ? swap(m.n) : m.n; put(n, m.k, g); if (m.h) put(part === 'shell' ? swap(n) : n, m.k, mirror(g)); }
  const r = [...l.values()].map(([name, kind, g]) => { const geo = geometry(g, kind); if (at) geo.translate(-at[0], -at[1], -at[2]); if (rot?.some(v => v)) geo.applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(...rot)).invert()); if (scale) geo.scale(...scale); geo.computeBoundingBox(); geo.computeBoundingSphere(); return { name, kind, geo }; }); cache.set(key, r); return r;
}
export function build(id, slot, { paint, clean = null, slots = null, zone = null } = {}) {
  const [part, flip] = find(id, slot), g = new T.Group(), a = slots?.[part].at, at = a && (flip ? [-a[0], a[1], a[2]] : a), s0 = slots?.[part].size, s1 = slots?.[slot]?.size, scale = s0 && s1 && s0.some((v, i) => Math.abs(v - s1[i]) > .002) ? s1.map((v, i) => v / s0[i]) : null;
  for (const { name, kind, geo } of pieces(id, part, flip, at, slots?.[part].rot, scale)) {
    const m = new T.Mesh(geo, kind === 'paint' ? paint : kind === 'metal' && clean ? clean : kind === 'chrome' && clean ? MIRROR : MAT[kind]); m.castShadow = m.receiveShadow = kind !== 'glass' && kind !== 'glow'; m.name = name;
    if (kind === 'paint') { const z = name === 'frame' && zone ? zone : name; m.name = 'panel:' + z; Object.assign(m.userData, { zone: z, paint: true, paintable: !clean }); } else if (zone) m.userData.zone = zone;
    if (kind === 'glass') { m.renderOrder = 2; m.userData.glass = true; m.userData.zone = zone || name; } if (kind === 'glow') m.visible = false; g.add(m);
  }
  return g;
}
