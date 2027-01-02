// Pieces of buildings modelled in Blender (tools/forge/site_.py writes art/moulds/<set>.json). They have no picture of their own: every corner has a colour with the shade in it, every piece says what it is made of (art/fabric.js).
//   has('set/part')
//   cast('set/part', { tint, wear, grain, mirror }) => { fab, glass, glow }   geometries of its own, ready to be moved. tint: { name: colour } for what was modelled with M(surface, colour, 'name'); it is multiplied with that colour
//   b.mould('set/part', x, y, z, { ry, rx, rz, s, tint, wear, fr, big })       puts one into a plan (buildings.js)
//   model('set/part', { ... }) => a group, for things with a life of their own (doors, shutters). lit: 'glow' pieces show
//   box('set/part') => T.Box3
import * as T from 'three'; import { inflateSync } from 'three/examples/jsm/libs/fflate.module.js'; import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'; import { MAT } from '../lib.js'; import { SURF, weave } from './fabric.js'; import DATA from './moulds/index.js';
const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < a.length; i++) a[i] = t.charCodeAt(i); return a; }, raw = new Map();
function read(m, q) {                                                   // columns of differences, low bytes and high bytes apart (as in bodies.js)
  const b = inflateSync(bytes(m.d)), n = m.v, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), I = new Uint32Array(m.i); let o = 0;
  const col = (A, c, two, f) => { let v = 0; for (let i = 0; i < n; i++) { const z = two ? b[o + i] | b[o + n + i] << 8 : b[o + i]; v += z >>> 1 ^ -(z & 1); A[i * 3 + c] = f(v); } o += two ? n * 2 : n; };
  for (const c of [0, 1, 2]) col(P, c, 1, v => v * q); for (const c of [0, 1, 2]) col(N, c, 0, v => v / 63); for (const c of [0, 1, 2]) col(C, c, 0, v => (v / 127) ** 2); let top = 0; for (let i = 0; i < m.i; i++) { const v = top - (b[o + i] | b[o + m.i + i] << 8); I[i] = v; if (v >= top) top = v + 1; } return { P, N, C, I };
}
const turned = g => { const P = g.P.slice(), N = g.N.slice(), I = g.I.slice(); for (let i = 0; i < P.length; i += 3) { P[i] = -P[i]; N[i] = -N[i]; } for (let i = 0; i < I.length; i += 3) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; } return { ...g, P, N, I }; };
function find(name) {                                                   // [{ surf, tint, P, N, C, I }], kept
  if (raw.has(name)) return raw.get(name); const i = name.indexOf('/'), d = DATA[name.slice(0, i)], part = name.slice(i + 1), l = []; if (d) for (const m of d.m) if (m.p === part) { const g = read(m, d.q); l.push({ surf: m.k, tint: m.n, ...g }); if (m.h) l.push({ surf: m.k, tint: m.n, ...turned(g) }); }
  raw.set(name, l); return l;
}
export const pieces = name => { const l = find(name); if (!l.length) throw new Error('no mould ' + name); return l; };
export const thaw = () => { for (const k in DATA) for (const m of DATA[k].m) find(k + '/' + m.p); };      // all of them unpacked while the game loads (mods/depotsand.js): the first building of its kind does not have to
export const has = name => find(name).length > 0, box = name => { const b = new T.Box3(), v = new T.Vector3(); for (const g of find(name)) for (let i = 0; i < g.P.length; i += 3) b.expandByPoint(v.set(g.P[i], g.P[i + 1], g.P[i + 2])); return b; };
const col = new T.Color();
export function cast(name, { tint = {}, wear = .35, grain, mirror = false } = {}) {
  const l = find(name); if (!l.length) throw new Error('no mould ' + name); const out = {}, put = (k, g) => { (out[k] ||= []).push(g); };
  for (const g0 of l) { const g = mirror ? turned(g0) : g0, r = new T.BufferGeometry(), C = g.C.slice(), t = tint[g.tint]; if (t !== undefined) { col.set(t); for (let i = 0; i < C.length; i += 3) { C[i] *= col.r; C[i + 1] *= col.g; C[i + 2] *= col.b; } } r.setAttribute('position', new T.BufferAttribute(mirror ? g.P : g.P.slice(), 3)); r.setAttribute('normal', new T.BufferAttribute(mirror ? g.N : g.N.slice(), 3)); r.setAttribute('color', new T.BufferAttribute(C, 3)); r.setIndex(new T.BufferAttribute(g.I.slice(), 1)); if (g.surf in SURF) put('fab', weave(r, g.surf, typeof wear === 'object' ? wear[g.surf] ?? .35 : wear, grain)); else put(g.surf, r.toNonIndexed()); }
  for (const k in out) out[k] = out[k].length > 1 ? mergeGeometries(out[k]) : out[k][0]; return out;
}
// kinds: { fab: material }, given by buildings.js
let coats = null; export const wear = c => { coats = c; };
export function model(name, o = {}) {
  const g = new T.Group(), c = cast(name, o); g.name = name; for (const k in c) { const m = new T.Mesh(c[k], k === 'fab' ? coats.fab : MAT[k]); m.castShadow = k === 'fab'; m.receiveShadow = k !== 'glow'; if (k === 'glass') m.renderOrder = 2; if (k === 'glow') m.visible = o.lit !== false; m.name = k; g.add(m); } return g;
}
