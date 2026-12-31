// Shared maths, noise and the little geometry kit every model in PEPI: Drive is built with.
import * as T from 'three'; import { dress } from './look.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const PI = Math.PI, TAU = PI * 2;
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
export const damp = (a, b, rate, dt) => lerp(a, b, 1 - Math.exp(-rate * dt));       // frame-rate independent easing

// A model once more, without its notes (userData), only `ghost` stays. clone(true) of three.js writes the notes out as text, and pictures in them as whole PNG files: up to half a second for a wrench
export function twin(o) { const l = []; o.traverse(k => { l.push([k, k.userData]); }); try { for (const [k, u] of l) k.userData = u.ghost ? { ghost: true } : {}; return o.clone(true); } finally { for (const [k, u] of l) k.userData = u; } }

/* ---------- repeatable randomness ---------- */
export const rng = seed => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export const hash = (x, y = 0, s = 0) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s | 0, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export const pick = (r, list) => list[Math.floor(r() * list.length) % list.length];
export const weighted = (r, table) => { let n = 0; for (const k in table) n += table[k]; n *= r(); for (const k in table) if ((n -= table[k]) <= 0) return k; return Object.keys(table)[0]; };
export const vnoise = (x, y, s = 0) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return lerp(lerp(hash(i, j, s), hash(i + 1, j, s), f), lerp(hash(i, j + 1, s), hash(i + 1, j + 1, s), f), g); };
export const fbm = (x, y, s = 0, oct = 4) => { let v = 0, a = .5; for (let o = 0; o < oct; o++) { v += a * vnoise(x, y, s + o); x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; a *= .5; } return v; };

/* ---------- materials: few and shared, colour comes from the vertices ---------- */
const std = o => new T.MeshStandardMaterial({ vertexColors: true, ...o });
export const MAT = {
  matte: std({ roughness: .92, metalness: 0 }), skin: std({ roughness: .62, metalness: 0 }), paint: std({ roughness: .38, metalness: .25 }), metal: std({ roughness: .45, metalness: .75 }), chrome: std({ roughness: .15, metalness: 1 }), enamel: std({ roughness: .5, metalness: .15 }), plastic: std({ roughness: .5, metalness: 0 }), part: std({ roughness: .66, metalness: .12 }), foam: std({ roughness: 1, metalness: 0 }), leather: std({ roughness: .52, metalness: 0 }), cloth: std({ roughness: .97, metalness: 0 }), plaid: std({ roughness: .97, metalness: 0 }), cord: std({ roughness: .95, metalness: 0 }), carpet: std({ roughness: 1, metalness: 0 }), wood: std({ roughness: .30, metalness: 0 }),
  rubber: std({ roughness: .98, metalness: 0 }), flat: std({ roughness: .9, metalness: 0, flatShading: true }),
  glass: std({ roughness: .08, metalness: .1, transparent: true, opacity: .32, depthWrite: false, side: T.DoubleSide, forceSinglePass: true }),      // one pass: with two, three.js sets the material up anew for every pane, every picture
  glow: new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
};

for (const k in MAT) dress(MAT[k], k);

/* ---------- geometry kit ----------
   const k = kit(); k.box(1,.2,.5,'#c33', 0,.1,0); k.cyl(.1,.1,.4,'#222', ...); const mesh = k.mesh('paint');
   Every call: sizes, colour (string or (point, normal) => colour), x, y, z, rx, ry, rz. Metres, y up, +z forward. */
const _m = new T.Matrix4(), _q = new T.Quaternion(), _e = new T.Euler(), _p = new T.Vector3(), _s = new T.Vector3(), _c = new T.Color(), _n = new T.Vector3();
export function dye(g, c) {                                           // the busiest function while a place is being built: plain loops, and every corner is asked once, in the old order
  const ix = g.index?.array, P = g.attributes.position.array; if (!g.attributes.normal && !ix) g.computeVertexNormals(); const N = g.attributes.normal?.array;
  if (g.attributes.position.itemSize !== 3 || g.attributes.position.isInterleavedBufferAttribute || !N || Object.keys(g.attributes).some(k => k !== 'position' && k !== 'normal' && k !== 'uv')) { if (ix) g = g.toNonIndexed(); g.deleteAttribute('uv'); if (!g.attributes.normal) g.computeVertexNormals(); return paint(g, g.attributes.position.array, g.attributes.normal.array, c); }
  if (!ix) { g.deleteAttribute('uv'); return paint(g, P, N, c); }
  const n = ix.length, p = new Float32Array(n * 3), q = new Float32Array(n * 3); for (let i = 0, o = 0; i < n; i++, o += 3) { const k = ix[i] * 3; p[o] = P[k]; p[o + 1] = P[k + 1]; p[o + 2] = P[k + 2]; q[o] = N[k]; q[o + 1] = N[k + 1]; q[o + 2] = N[k + 2]; }
  const f = new T.BufferGeometry(); f.setAttribute('position', new T.BufferAttribute(p, 3)); f.setAttribute('normal', new T.BufferAttribute(q, 3)); return paint(f, p, q, c);
}
function paint(g, P, N, c) {
  const a = new Float32Array(P.length); if (typeof c !== 'function') { _c.set(c); const { r, g: h, b } = _c; for (let i = 0; i < a.length; i += 3) { a[i] = r; a[i + 1] = h; a[i + 2] = b; } }
  else for (let i = 0; i < a.length; i += 3) { _p.set(P[i], P[i + 1], P[i + 2]); _n.set(N[i], N[i + 1], N[i + 2]); _c.set(c(_p, _n)); a[i] = _c.r; a[i + 1] = _c.g; a[i + 2] = _c.b; }
  g.setAttribute('color', new T.BufferAttribute(a, 3)); return g;
}
export function kit() {
  const list = [], K = {
    add(g, c, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1) { g = dye(g, c); g.applyMatrix4(_m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), typeof s === 'number' ? _s.setScalar(s) : _s.set(...s))); list.push(g); return K; },
    box: (w, h, d, c, ...at) => K.add(new T.BoxGeometry(w, h, d), c, ...at),
    cyl: (r0, r1, h, c, x, y, z, rx, ry, rz, seg = 14) => K.add(new T.CylinderGeometry(r0, r1, h, seg), c, x, y, z, rx, ry, rz),
    ball: (r, c, x, y, z, s = 1, seg = 14) => K.add(new T.SphereGeometry(r, seg, Math.ceil(seg * .7)), c, x, y, z, 0, 0, 0, s),
    torus: (r, t, c, x, y, z, rx, ry, rz, seg = 20) => K.add(new T.TorusGeometry(r, t, 8, seg), c, x, y, z, rx, ry, rz),
    lathe: (pts, c, x, y, z, rx, ry, rz, seg = 18) => K.add(new T.LatheGeometry(pts.map(p => new T.Vector2(...p)), seg), c, x, y, z, rx, ry, rz),
    tube: (pts, r, c, seg = 16, n = 6) => K.add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))), seg, r, n), c),
    // side profile [[z, y], ...] pulled out along x, bevelled: the quickest way to a car body or a sign
    slab: (pts, w, c, x = 0, y = 0, z = 0, bevel = .03, holes = []) => { const s = new T.Shape(pts.map(p => new T.Vector2(...p))); for (const h of holes) s.holes.push(new T.Path(h.map(p => new T.Vector2(...p)))); const g = new T.ExtrudeGeometry(s, { depth: w - bevel * 2, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2, curveSegments: 8 }).translate(0, 0, -(w - bevel * 2) / 2).rotateY(-PI / 2); return K.add(g.scale(-1, 1, 1) && flip(g), c, x, y, z); },
    raw(g) { list.push(g); return K; },                                // a piece that already has its colours
    geo: () => mergeGeometries(list), empty: () => !list.length,
    mesh(mat = 'matte', shadow = true) { const m = new T.Mesh(mergeGeometries(list), typeof mat === 'string' ? MAT[mat] : mat); m.castShadow = shadow; m.receiveShadow = shadow; return m; },
  }; return K;
}
function flip(g) { if (g.index) { const a = g.index.array; for (let i = 0; i < a.length; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } } else for (const k in g.attributes) { const { array: a, itemSize: n } = g.attributes[k]; for (let i = 0; i < a.length; i += n * 3) for (let j = 0; j < n; j++) { const t = a[i + j]; a[i + j] = a[i + n + j]; a[i + n + j] = t; } } g.computeVertexNormals(); return g; }
export const group = (...list) => { const g = new T.Group(); const l = list.filter(Boolean); if (l.length) g.add(...l); return g; };
