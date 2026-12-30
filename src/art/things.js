// Things modelled in Blender or scanned, baked down to one small mesh with one small picture each (tools/forge writes art/things/*.json).
//   has(name)
//   geo(name, part = '', only = '') => geometry, at once (shared: do not change it). part: a piece that moves; only: 'glass' | 'glow'
//   skin(name, { tint, old }) => its material (shared by all that look the same). tint: colour for what the model leaves to the game; old 0..2: food going off
//   parts(name) => [{ part, only }]      moves(name) => { part: { how, at } }      box(name) => T.Box3
//   pane(p), lamp(p)   the material of a part of glass or of a lamp, as parts() names them
//   thing(name, o) => a group: child 0 the body, then its glass, then one group for every moving part, called by its name, origin in its hinge
import * as T from 'three'; import { inflateSync } from 'three/examples/jsm/libs/fflate.module.js';
import DATA from './things/index.js';

const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < a.length; i++) a[i] = t.charCodeAt(i); return a; };
export const has = n => Object.hasOwn(DATA, n), parts = n => DATA[n].parts.map(({ part = '', only = '', c, o, r }) => ({ part, only, c, o, r })), moves = n => DATA[n].moves || {}, box = n => new T.Box3(new T.Vector3(...DATA[n].box[0]), new T.Vector3(...DATA[n].box[1]));

// written by forge.py as differences from one corner to the next, low bytes and high bytes apart: that packs best
function undo(raw, n, m) { let o = 0; const col = (A, k, c, two) => { let v = 0; for (let i = 0; i < n; i++) { const z = two ? raw[o + i] | raw[o + n + i] << 8 : raw[o + i]; v += z >>> 1 ^ -(z & 1); A[i * k + c] = v; } o += two ? n * 2 : n; }, P = new Float32Array(n * 3), U = new Float32Array(n * 2), N = new Float32Array(n * 3), I = new Uint16Array(m); for (const c of [0, 1, 2]) col(P, 3, c, 1); for (const c of [0, 1]) col(U, 2, c, 1); for (const c of [0, 1, 2]) col(N, 3, c, 0); let top = 0; for (let i = 0; i < m; i++) { const v = top - (raw[o + i] | raw[o + m + i] << 8); I[i] = v; if (v >= top) top = v + 1; } return { n, P, U, N, I }; }
const geos = new Map(), pics = new Map(), skins = new Map();
export function geo(name, part = '', only = '') {
  const key = name + '|' + part + '|' + only; if (geos.has(key)) return geos.get(key); const d = DATA[name], l = d.parts.filter(p => (p.part || '') === part && (p.only || '') === only); if (!l.length) { geos.set(key, null); return null; }
  const got = l.map(p => { const raw = inflateSync(bytes(p.d)), n = p.n; return undo(raw, n, p.i); });
  const n = got.reduce((s, g) => s + g.n, 0), P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2), I = []; let o = 0; for (const g of got) { for (let i = 0; i < g.n * 3; i++) { P[o * 3 + i] = g.P[i] * d.q; N[o * 3 + i] = g.N[i] / 63; } for (let i = 0; i < g.n * 2; i++) U[o * 2 + i] = g.U[i] / 4095; for (const i of g.I) I.push(i + o); o += g.n; }
  const r = new T.BufferGeometry(); r.setAttribute('position', new T.BufferAttribute(P, 3)); r.setAttribute('normal', new T.BufferAttribute(N, 3)); r.setAttribute('uv', new T.BufferAttribute(U, 2)); r.setIndex(new T.BufferAttribute(n > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1)); r.computeBoundingSphere(); r.computeBoundingBox(); r.userData.shared = true; geos.set(key, r); return r;
}
export const pending = new Set();                                       // pictures still on their way
function picture(name, k) {
  const key = name + k; if (pics.has(key)) return pics.get(key); const t = new T.Texture(); t.flipY = false; t.colorSpace = k === 'c' ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = 4; pics.set(key, t);
  const w = createImageBitmap(new Blob([bytes(DATA[name].tex[k])], { type: 'image/webp' }), { colorSpaceConversion: 'none' }).then(b => { t.image = b; t.needsUpdate = true; }).catch(e => console.error('[thing]', name, e)).finally(() => pending.delete(w)); pending.add(w); return t;
}
const GREEN = new T.Color('#8f9a6a');
export function skin(name, { tint = null, old = 0 } = {}) {
  const key = `${name}|${tint || ''}|${old}`; if (skins.has(key)) return skins.get(key); const m = new T.MeshStandardMaterial({ map: picture(name, 'c'), normalMap: picture(name, 'n'), roughnessMap: picture(name, 'm'), metalness: 1, roughness: 1, normalScale: new T.Vector2(1, 1) }); m.metalnessMap = m.roughnessMap; if (old) m.color.lerp(GREEN, old > 1 ? .75 : .3);
  m.userData.thing = name; if (tint) { const u = { value: new T.Color(tint) }; m.onBeforeCompile = s => { s.uniforms.uTint = u; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTint;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=mix(vec3(1.),uTint*1.9,texture2D(roughnessMap,vRoughnessMapUv).r);'); }; m.customProgramCacheKey = () => 'thingTint'; }
  skins.set(key, m); return m;
}
const clear = new Map(), lit = new Map();
export const pane = p => { const k = p.c + p.o + p.r; if (!clear.has(k)) clear.set(k, new T.MeshStandardMaterial({ color: p.c, transparent: true, opacity: p.o ?? .34, roughness: p.r ?? .08, metalness: .1, depthWrite: false, side: T.DoubleSide, forceSinglePass: true })); return clear.get(k); };
export const lamp = p => { if (!lit.has(p.c)) lit.set(p.c, new T.MeshBasicMaterial({ color: p.c, toneMapped: false })); return lit.get(p.c); };
export function thing(name, o = {}) {
  const r = new T.Group(), d = DATA[name], kids = {}; r.name = name;
  for (const p of [...d.parts].sort((a, b) => !!a.part - !!b.part || !!a.only - !!b.only)) { let to = r; if (p.part) { if (!kids[p.part]) { const g = kids[p.part] = new T.Group(); g.name = p.part; g.position.set(...d.moves[p.part].at); r.add(g); } to = kids[p.part]; }
    const g = geo(name, p.part || '', p.only || ''), m = new T.Mesh(g, p.only === 'glass' ? pane(p) : p.only === 'glow' ? lamp(p) : skin(name, o)); m.castShadow = !p.only; m.receiveShadow = !p.only; if (p.only) m.name = p.only; if (p.only === 'glass') m.renderOrder = 2; if (p.only === 'glow') m.visible = !!o.on; to.add(m); }
  r.userData.parts = kids; return r;
}
