// Speed only: nothing in here may change a picture or a result.
import * as T from 'three';

/* ---------- a colour written as text is read once, not for every corner that wears it ---------- */
const words = new Map(), read = T.Color.prototype.setStyle;
T.Color.prototype.setStyle = function (s, space) { if (space !== undefined && space !== T.SRGBColorSpace) return read.call(this, s, space); let c = words.get(s); if (!c) { read.call(this, s, space); if (words.size > 6000) words.clear(); words.set(s, [this.r, this.g, this.b]); return this; } this.r = c[0]; this.g = c[1]; this.b = c[2]; return this; };

/* ---------- aiming: the eye's ray is tested against whole cars every frame. Boxes around every few triangles leave out those it cannot touch ---------- */
const RUN = 24, known = new WeakMap(), slow = T.Mesh.prototype._computeIntersections;
function boxes(g, pos, idx) {
  const n = (idx || pos).count, m = Math.ceil(n / (RUN * 3)), b = new Float32Array(m * 6), a = pos.array, w = pos.itemSize, ix = idx?.array;
  for (let k = 0, i = 0; k < m; k++) {
    let x0 = 1e30, y0 = 1e30, z0 = 1e30, x1 = -1e30, y1 = -1e30, z1 = -1e30; const end = Math.min(n, i + RUN * 3);
    for (; i < end; i++) { const o = (ix ? ix[i] : i) * w, x = a[o], y = a[o + 1], z = a[o + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    const p = 1e-4 + 1e-4 * Math.max(x1 - x0, y1 - y0, z1 - z0, Math.abs(x0), Math.abs(y0), Math.abs(z0)), o = k * 6; b[o] = x0 - p; b[o + 1] = y0 - p; b[o + 2] = z0 - p; b[o + 3] = x1 + p; b[o + 4] = y1 + p; b[o + 5] = z1 + p;       // a hair too big: never misses what the exact test would hit
  }
  const e = { b, m, n, pos, idx, v: pos.version, iv: idx?.version }; known.set(g, e); return e;
}
T.Mesh.prototype._computeIntersections = function (caster, hits, ray) {
  const g = this.geometry, pos = g.attributes.position, idx = g.index, d = g.drawRange;
  if (!pos || pos.isInterleavedBufferAttribute || pos.normalized || Array.isArray(this.material) || this.isSkinnedMesh || g.morphAttributes.position || d.start !== 0 || d.count !== Infinity || (idx || pos).count < RUN * 6) return slow.call(this, caster, hits, ray);
  let e = known.get(g); if (!e || e.pos !== pos || e.idx !== idx || e.v !== pos.version || e.iv !== idx?.version || e.n !== (idx || pos).count) e = boxes(g, pos, idx);      // bent metal: its version moves on, the boxes are made again
  const b = e.b, ox = ray.origin.x, oy = ray.origin.y, oz = ray.origin.z, ix = 1 / ray.direction.x, iy = 1 / ray.direction.y, iz = 1 / ray.direction.z; let from = -1;
  for (let k = 0; k <= e.m; k++) {
    let on = false;
    if (k < e.m) {
      const o = k * 6; let t0 = 0, t1 = Infinity, a = (b[o] - ox) * ix, c = (b[o + 3] - ox) * ix; if (a > c) { const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c;
      if (t0 <= t1) { a = (b[o + 1] - oy) * iy; c = (b[o + 4] - oy) * iy; if (a > c) { const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 <= t1) { a = (b[o + 2] - oz) * iz; c = (b[o + 5] - oz) * iz; if (a > c) { const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; on = t0 <= t1; } }
    }
    if (on) { if (from < 0) from = k; } else if (from >= 0) { d.start = from * RUN * 3; d.count = (k - from) * RUN * 3; from = -1; try { slow.call(this, caster, hits, ray); } finally { d.start = 0; d.count = Infinity; } }
  }
};

T.Mesh.prototype._computeIntersections.slow = slow;                     // for test/places/aim.js

/* ---------- corners: a model built from separate triangles keeps every corner up to six times. Exactly equal ones become one, so the graphics chip works it out once ---------- */
export function weld(g) {
  const names = Object.keys(g.attributes), at = names.map(n => g.attributes[n]); if (g.morphAttributes.position || at.some(a => a.isInterleavedBufferAttribute || a.isInstancedBufferAttribute || a.count !== at[0].count)) return g;
  const n = at[0].count, bits = at.map(({ array: a }) => new (a.BYTES_PER_ELEMENT === 4 ? Uint32Array : a.BYTES_PER_ELEMENT === 2 ? Uint16Array : Uint8Array)(a.buffer, a.byteOffset, a.length)), size = at.map(a => a.itemSize), cap = 1 << Math.ceil(Math.log2(n * 2 + 2)), slot = new Int32Array(cap).fill(-1), to = new Uint32Array(n), keep = []; let m = 0;
  for (let i = 0; i < n; i++) {
    let h = 2166136261; for (let q = 0; q < bits.length; q++) { const s = size[q], b = bits[q]; for (let j = i * s, e = j + s; j < e; j++) { h = Math.imul(h ^ b[j], 16777619); h ^= h >>> 15; } } h = (h >>> 0) & (cap - 1);
    for (;;) { const o = slot[h]; if (o < 0) { slot[h] = m; keep.push(i); to[i] = m++; break; } const k = keep[o]; let same = true; for (let q = 0; same && q < bits.length; q++) { const s = size[q], b = bits[q]; for (let j = 0; j < s; j++) if (b[k * s + j] !== b[i * s + j]) { same = false; break; } } if (same) { to[i] = o; break; } h = (h + 1) & (cap - 1); }
  }
  if (m > n * .8) return g;                                              // hardly anything shared: an index would only cost
  const o = new T.BufferGeometry(); for (let q = 0; q < at.length; q++) { const s = size[q], a = at[q].array, c = new a.constructor(m * s); for (let i = 0; i < m; i++) for (let j = 0, k = keep[i] * s; j < s; j++) c[i * s + j] = a[k + j]; const f = o.attributes[names[q]] = new T.BufferAttribute(c, s, at[q].normalized); f.gpuType = at[q].gpuType; }
  const was = g.index, len = was ? was.count : n, ix = m < 65535 ? new Uint16Array(len) : new Uint32Array(len); for (let i = 0; i < len; i++) ix[i] = to[was ? was.getX(i) : i]; o.setIndex(new T.BufferAttribute(ix, 1));
  for (const q of g.groups) o.addGroup(q.start, q.count, q.materialIndex); o.userData = g.userData; o.name = g.name; o.boundingSphere = g.boundingSphere?.clone() ?? null; o.boundingBox = g.boundingBox?.clone() ?? null; return o;
}
