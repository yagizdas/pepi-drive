// The little road computer everybody wears on the left forearm. wristbox(key, slice) => Group: x runs along the arm to the fingers (the way one reads), y across it, z out of the back of the hand; 0 is the middle of the arm.
// slice(d): the outline of the arm d metres from the place asked for (towards the fingers: +), as points [y, z]; slices() cuts them out of a model. It moves to where it lies well: userData.at, as far from that place. Everybody's screen is one and the same picture.
// The box is modelled in Blender (tools/forge/make/wrist.py); the face with its print, the screen and the strap are made here.
import * as T from 'three';
import { clamp, lerp, vnoise, PI } from '../lib.js'; import { geo, skin } from './things.js';

const PW = 792, PH = 640, face = document.createElement('canvas'); face.width = PW; face.height = PH; const X = face.getContext('2d');      // 20 dots to a millimetre
const map = new T.CanvasTexture(face); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
const glass = new T.MeshStandardMaterial({ map, color: '#a8a8a8', roughness: .6, metalness: 0, emissive: '#dfe8c0', emissiveMap: map, emissiveIntensity: .05 });
export const LCD = { canvas: face, glow: v => { glass.emissiveIntensity = v; }, paint };

/* ---------- the face: print on black, and a screen with dark pieces on grey-green and a breath of all the pieces that are off ---------- */
const INK = '#1a2019', OFF = 'rgba(40,48,32,.07)', CREAM = '#cfc7ae', L = { x: 36, y: 82, w: 720, h: 474 }, SEGS = { 0: 63, 1: 6, 2: 91, 3: 79, 4: 102, 5: 109, 6: 125, 7: 7, 8: 127, 9: 111, '-': 64, ' ': 0 };
function digit(x, y, w, h, c) {                                         // seven pieces, leaning a little
  const t = w * .19, m = y + h / 2, lean = .07, on = SEGS[c] ?? 0, g = w * .03, P = (...l) => { X.beginPath(); for (let i = 0; i < l.length; i += 2) X.lineTo(l[i] + (y + h - l[i + 1]) * lean, l[i + 1]); X.fill(); };
  const flat = Y => P(x + t * .5 + g, Y, x + t + g, Y - t / 2, x + w - t - g, Y - t / 2, x + w - t * .5 - g, Y, x + w - t - g, Y + t / 2, x + t + g, Y + t / 2), tall = (C, a, b) => P(C, a + g, C + t / 2, a + t / 2 + g, C + t / 2, b - t / 2 - g, C, b - g, C - t / 2, b - t / 2 - g, C - t / 2, a + t / 2 + g), T0 = y + t / 2, B0 = y + h - t / 2, l = x + t / 2, r = x + w - t / 2;
  const all = [() => flat(T0), () => tall(r, T0, m), () => tall(r, m, B0), () => flat(B0), () => tall(l, m, B0), () => tall(l, T0, m), () => flat(m)]; all.forEach((f, i) => { if (on >> i & 1) { X.fillStyle = 'rgba(30,38,24,.16)'; X.save(); X.translate(w * .035, w * .05); f(); X.restore(); X.fillStyle = INK; } else X.fillStyle = OFF; f(); });      // what is dark throws a little shadow on the plate behind it
}
// a number with one sign after the point; n places in all. The place of the point is fixed, as on a real one
function number(s, n, x, y, w, h, step) { const [a, b] = String(s).split('.'), d = (a + (b ?? '')).padStart(n, ' ').slice(-n); for (let i = 0; i < n; i++) digit(x + i * step, y, w, h, d[i]); const k = w * .17; X.fillStyle = b !== undefined ? INK : OFF; X.fillRect(x + (n - 1) * step - (step - w) / 2 - k / 2, y + h - k, k, k); }
const word = (t, x, y, size, align = 'left', ink = INK, wide = 0) => { X.font = '700 ' + size + 'px "Bahnschrift","DIN Condensed","Arial Narrow",sans-serif'; X.letterSpacing = wide + 'px'; X.textAlign = align; X.fillStyle = ink; X.fillText(t, x, y); X.letterSpacing = '0px'; };
const rounded = (x, y, w, h, r) => { X.beginPath(); X.roundRect(x, y, w, h, r); };
let was = '';
// s: { num: how far the machine is, unit, way: 1 closer -1 away 0, top, trip: how far we have come, in km, k: 0..1 how much of the gap is closed }. True if anything changed
function paint(s) {
  const key = JSON.stringify(s); if (key === was) return false; was = key; const { x, y, w, h } = L;
  let g = X.createLinearGradient(0, 0, PW * .6, PH); g.addColorStop(0, '#1d2224'); g.addColorStop(.5, '#14181a'); g.addColorStop(1, '#101314'); X.fillStyle = g; X.fillRect(0, 0, PW, PH);
  word('PEPI', 40, 58, 46, 'left', CREAM, 5); word('ROAD COMPUTER', PW - 40, 54, 30, 'right', '#5aa39f', 3); X.strokeStyle = '#c8622c'; X.lineWidth = 5; rounded(x - 13, y - 13, w + 26, h + 26, 26); X.stroke(); for (const [a, t] of [[172, 'LIGHT'], [396, 'TRIP'], [620, 'RANGE']]) word(t, a, 612, 30, 'center', CREAM, 3);
  X.save(); rounded(x, y, w, h, 16); X.clip(); g = X.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#9ba788'); g.addColorStop(.55, '#929e80'); g.addColorStop(1, '#838f74'); X.fillStyle = g; X.fillRect(x, y, w, h);
  word(s.top, x + 26, y + 50, 40, 'left', INK, 2); for (const [d, a] of [[1, x + w - 92], [-1, x + w - 42]]) { X.fillStyle = s.way === d ? INK : OFF; X.beginPath(); X.moveTo(a - 19, d > 0 ? y + 49 : y + 20); X.lineTo(a + 19, d > 0 ? y + 49 : y + 20); X.lineTo(a, d > 0 ? y + 18 : y + 51); X.fill(); }      // up: closer. down: it gets away
  number(s.num, 4, x + 30, y + 72, 104, 192, 134); word(s.unit, x + w - 26, y + 262, 64, 'right');
  for (let i = 0; i < 24; i++) { X.fillStyle = i < s.k * 24 ? INK : OFF; X.fillRect(x + 28 + i * 27.9, y + 288, 22, 24); }
  X.fillStyle = INK; X.fillRect(x + 22, y + 332, w - 44, 4); word('DRIVEN', x + 26, y + 420, 40, 'left', INK, 2); number(s.trip, 5, x + 224, y + 354, 58, 98, 76); word('KM', x + w - 26, y + 450, 44, 'right');
  // the screen lies under the edge of the face: a shadow from above and the left; and a pale streak of sky in the glass
  g = X.createLinearGradient(0, y, 0, y + 30); g.addColorStop(0, '#0b100aa8'); g.addColorStop(1, '#0b100a00'); X.fillStyle = g; X.fillRect(x, y, w, 30); g = X.createLinearGradient(x, 0, x + 22, 0); g.addColorStop(0, '#0b100a80'); g.addColorStop(1, '#0b100a00'); X.fillStyle = g; X.fillRect(x, y, 22, h); X.restore();
  g = X.createLinearGradient(PW * .5, 0, PW * .82, PH * .5); g.addColorStop(0, '#ffffff00'); g.addColorStop(.3, '#ffffff16'); g.addColorStop(.62, '#ffffff16'); g.addColorStop(.63, '#ffffff00'); X.fillStyle = g; X.fillRect(0, 0, PW, PH); map.needsUpdate = true; return true;
}
paint({ num: '----', unit: 'KM', way: 0, top: 'MACHINE', trip: '0.0', k: 0 });

/* ---------- the strap: black resin. Ribs beside the case, a groove along both edges, holes in the longer half. u: metres from the case / FAR; lower half of the picture: the side with the holes ---------- */
const FAR = .08;
function resin() {
  const w = 512, h = 256, c = document.createElement('canvas'), b = document.createElement('canvas'); c.width = b.width = w; c.height = b.height = h; const x = c.getContext('2d'), z = b.getContext('2d'), p = x.createImageData(w, h), q = z.createImageData(w, h), pit = (d, r) => clamp(1 - Math.abs(d) / r);
  const H = (i, j) => { const d = clamp(i, 0, w - 1) / w * FAR, k = Math.floor(j / 128), v = (j - k * 128) / 128; let g = -pit(v - .15, .035) - pit(v - .85, .035); if (v > .2 && v < .8 && d > .004 && d < .019) g -= pit((d - .004) % .003 - .0015, .0006); if (k && d > .032) { const a = Math.hypot((d - .032) % .0065 - .00325, (v - .5) * .0185); g -= 2.6 * clamp((.00125 - a) / .0003); } return g; };
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const o = (j * w + i) * 4, e = H(i, j), dx = (H(i + 1, j) - H(i - 1, j)) * .9, dy = (H(i, j + 1) - H(i, j - 1)) * .9, l = Math.hypot(dx, dy, 1), v = j % 128 / 128, old = vnoise(i / 46, j / 30, 5), rim = clamp(1 - Math.min(v, 1 - v) / .07) * old, g = 43 + old * 9 + rim * 34 + vnoise(i / 2, j / 2, 3) * 5 + e * 9; p.data.set([g * 1.01, g, g * .96, 255], o); q.data.set([127.5 - dx / l * 127, 127.5 - dy / l * 127, 127.5 + 127 / l, 255], o); }
  x.putImageData(p, 0, 0); z.putImageData(q, 0, 0); return [c, b].map((c, i) => { const t = new T.CanvasTexture(c); t.flipY = false; t.anisotropy = 8; if (!i) t.colorSpace = T.SRGBColorSpace; return t; });
}
const [cm, nm] = resin(), black = new T.MeshStandardMaterial({ map: cm, normalMap: nm, roughness: .56, metalness: 0, side: T.DoubleSide });

/* ---------- the thing ---------- */
const PIN = .0268, UP = .0036;                                         // where the strap leaves the case: this far from its middle, this high
// the shortest way round arm and case: the hull of both, [y, z] the whole way round
function hull(ring, mid, top, size) {
  const l = ring.map(([y, z]) => [(y - mid) / size, z / size]); l.push([-PIN, top], [PIN, top]);
  l.sort((p, q) => p[0] - q[0] || p[1] - q[1]); const turn = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), half = L => { const h = []; for (const p of L) { while (h.length > 1 && turn(h.at(-2), h.at(-1), p) <= 1e-9) h.pop(); h.push(p); } h.pop(); return h; }; return [...half(l), ...half(l.slice().reverse())].reverse();
}
const even = (l, step) => { const at = [0]; for (let i = 1; i < l.length; i++) at.push(at[i - 1] + Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1])); const n = Math.ceil(at.at(-1) / step), o = []; let j = 0; for (let i = 0; i <= n; i++) { const d = at.at(-1) * i / n; while (j < l.length - 2 && at[j + 1] < d) j++; const k = clamp((d - at[j]) / (at[j + 1] - at[j] || 1)); o.push([lerp(l[j][0], l[j + 1][0], k), lerp(l[j][1], l[j + 1][1], k)]); } return [o, at.at(-1)]; };
// from the upper side of the case under the arm to the lower one, narrower on the way. Returns it with the places of buckle and loop
function strap(H, top) {
  let i0 = 0, best = 9; H.forEach(([y, z], i) => { const d = Math.hypot(y - PIN, z - top); if (d < best) { best = d; i0 = i; } }); let l = [...H.slice(i0), ...H.slice(0, i0)]; l = l.filter(([y, z], i) => !i || z < top + 1e-6); const In = [[.0215, top - .0004]]; l = [...In, ...l, ...In.map(([y, z]) => [-y, z])]; let [o] = even(l, .002);
  for (let k = 0; k < 6; k++) o = o.map((p, i) => i && i < o.length - 1 ? [0, 1].map(a => (o[i - 1][a] + 2 * p[a] + o[i + 1][a]) / 4) : p); const [R, long] = even(o, .0035), n = R.length, P = [], U = [], I = [], T2 = R.map((_, i) => { const a = R[Math.max(0, i - 1)], b = R[Math.min(n - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / d, (b[1] - a[1]) / d]; });
  const ACROSS = [[0, -.0004], [0, .0013], [.06, .0021], [.15, .0019], [.5, .0021], [.85, .0019], [.94, .0021], [1, .0013], [1, -.0004]], m = ACROSS.length, half = .56;      // the buckle sits a little past the middle
  for (let i = 0; i < n; i++) { const d = long * i / (n - 1), far = Math.min(d, long - d), k = clamp(far / .05), w = lerp(.0216, .0168, k * k * (3 - 2 * k)), thick = 1 + .35 * clamp(1 - far / .012), [ty, tz] = T2[i], holes = d > long * half; for (const [v, h] of ACROSS) { const u = h * thick + .0004; P.push((v - .5) * w, R[i][0] - tz * u, R[i][1] + ty * u); U.push(Math.min(far, FAR) / FAR * .996, (v * .96 + .02 + (holes ? 1 : 0)) / 2); } }
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < m - 1; j++) { const p = i * m + j, q = p + m; I.push(p, p + 1, q, p + 1, q + 1, q); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
  const place = d => { const i = clamp(Math.round(d / long * (n - 1)), 0, n - 1), [ty, tz] = T2[i]; return new T.Matrix4().makeBasis(new T.Vector3(1, 0, 0), new T.Vector3(0, ty, tz), new T.Vector3(0, -tz, ty)).setPosition(0, R[i][0] - tz * .0004, R[i][1] + ty * .0004); }; return { g, ring: R, buckle: place(long * half), loop: place(long - .027) };
}
const made = new Map();
// where a surface at one height is cut: P its corners, I its triangles, ok(corner) whether it counts, ax the axis of the height
export function slices(P, I, ok, ax, at) { const l = []; for (let i = 0; i < I.length; i += 3) for (let j = 0; j < 3; j++) { const u = I[i + j], v = I[i + (j + 1) % 3], p = P[u * 3 + ax] - at, q = P[v * 3 + ax] - at; if (p < 0 === q < 0 || !ok(u) || !ok(v)) continue; const t = p / (p - q); l.push([0, 1, 2].map(k => lerp(P[u * 3 + k], P[v * 3 + k], t))); } return l; }
// where it sits well: on skin or on a sleeve, not half on the edge of one, and beside what somebody wears there already. Up to 5 cm up the arm, near: so far towards the hand. slice(d, true): with jewellery
const LIES = [-.0265, -.0215, -.016, -.0105, -.005, 0, .005, .0105, .016, .0215, .0265];
function seat(slice, size, near) {
  const seen = new Map(), look = d => { const k = Math.round(d * 2000); if (!seen.has(k)) { const C = slice(k / 2000, true), ys = C.map(p => p[0]), lo = Math.min(...ys), hi = Math.max(...ys), mid = (lo + hi) / 2, wide = (hi - lo) / 2; seen.set(k, C.length ? { mid, wide, top: Math.max(...C.filter(p => Math.abs(p[0] - mid) < Math.min(wide, .024 * size)).map(p => p[1])), low: Math.min(...C.map(p => p[1])) } : null); } return seen.get(k); }; let best = null;
  for (let at = -.05; at <= near + 1e-6; at += .0025) { const l = LIES.map(x => look(at + x * size)); if (l.some(q => !q)) continue; for (let a = -.12; a < .13; a += .03) { const c = Math.max(...l.map((q, i) => q.top - a * LIES[i] * size)), gap = l.reduce((n, q, i) => n + c + a * LIES[i] * size - q.top, 0) / 11, in3 = l.slice(3, 8), step = g => Math.max(...in3.map(g)) - Math.min(...in3.map(g)), cost = gap + .5 * (step(q => q.wide) + step(q => q.low)) + .12 * Math.abs(at) + .004 * Math.abs(a); if (!best || cost < best.cost) best = { cost, at, a, c, mid: l[5].mid }; } }
  return best;
}
export function wristbox(key, slice, { most = 1.3, near = .016 } = {}) {
  let g = made.get(key); if (!g) {
    const C = slice(0).map(p => p[0]), size = clamp((Math.max(...C) - Math.min(...C)) / 2 / .0285, .95, most), { at, a, c, mid } = seat(slice, size, near), low = c / size + .0004, top = low + UP, k = strap(hull([-.0105, -.005, 0, .005, .0105].flatMap(d => slice(at + d * size, true)), mid, top, size), top);
    made.set(key, g = { mid, size, low, at, tilt: -Math.atan(a), ...k, pane: new T.PlaneGeometry(.0396, .0320).translate(0, .0005, .0108) });
  }
  const o = new T.Group(); for (const [q, m, z] of [[geo('wristbox'), skin('wristbox')], [g.g, black, 0], [g.pane, glass], [geo('wristbox', 'buckle'), skin('wristbox'), g.buckle], [geo('wristbox', 'loop'), skin('wristbox'), g.loop]]) { const n = new T.Mesh(q, m); if (z?.isMatrix4) n.applyMatrix4(z); else if (z === undefined) { n.position.z = g.low; n.rotation.y = g.tilt; } n.userData.ghost = true; n.raycast = () => {}; n.receiveShadow = true; o.add(n); } o.scale.setScalar(g.size); Object.assign(o.userData, { mid: g.mid, at: g.at, ring: g.ring }); o.name = 'wristbox'; return o;
}
