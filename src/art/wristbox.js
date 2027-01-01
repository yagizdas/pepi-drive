// The little screen everybody has taped to the left forearm. wristbox(key, slice) => Group: x runs along the arm to the fingers (the way one reads), y across it, z out of the back of the hand; 0 is the middle of the arm.
// slice(d): the outline of the arm d metres from the middle of the box (towards the fingers: +), as points [y, z]; slices() cuts them out of a model. Everybody's screen is one and the same picture.
// The box is modelled in Blender (tools/forge/make/wrist.py); the face with its print, the screen and the tape are made here.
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

/* ---------- cloth tape: a weave of threads under a dull skin, creases across ---------- */
function weave() {
  const n = 128, c = document.createElement('canvas'), b = document.createElement('canvas'); c.width = c.height = b.width = b.height = n; const x = c.getContext('2d'), z = b.getContext('2d'), p = x.createImageData(n, n), q = z.createImageData(n, n), wrap = (i, j, k, s) => { const f = i / n, g = j / n, a = (u, v) => vnoise(u * k, v * k, s); return lerp(lerp(a(f, g), a(f - 1, g), f), lerp(a(f, g - 1), a(f - 1, g - 1), f), g); };
  const H = (i, j) => { i = (i + n) % n; j = (j + n) % n; const u = Math.abs(Math.sin(i / n * PI * 16)), v = Math.abs(Math.sin(j / n * PI * 16)); return Math.max(u ** .6 * .5, v ** .6 * .5) + wrap(i, j, 6, 4) * 1.5; };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = (j * n + i) * 4, h = H(i, j), dx = (H(i + 1, j) - H(i - 1, j)) * 1.1, dy = (H(i, j + 1) - H(i, j - 1)) * 1.1, l = Math.hypot(dx, dy, 1), old = wrap(i, j, 3, 8), v = 56 + h * 20 + old * 16; p.data.set([v * 1.02, v, v * .93, 255], o); q.data.set([127.5 - dx / l * 127, 127.5 - dy / l * 127, 127.5 + 127 / l, 255], o); }
  x.putImageData(p, 0, 0); z.putImageData(q, 0, 0); return [c, b].map((c, i) => { const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (!i) t.colorSpace = T.SRGBColorSpace; return t; });
}
const [cm, nm] = weave(), cloth = new T.MeshStandardMaterial({ map: cm, normalMap: nm, normalScale: new T.Vector2(.7, .7), roughness: .68, metalness: .05, side: T.DoubleSide });

/* ---------- the thing ---------- */
const WIDE = .030, FLAT = .0016, END = .0302;            // the strip of steel the tape goes over; where its ends are
// tape goes the shortest way round arm and box: the hull of both, [y, z] the whole way round
function hull(ring, mid, top, size) {
  const l = ring.map(([y, z]) => [(y - mid) / size, z / size]); l.push([-WIDE / 2, top - .0008], [-WIDE / 2 + .0008, top], [WIDE / 2 - .0008, top], [WIDE / 2, top - .0008]);
  l.sort((p, q) => p[0] - q[0] || p[1] - q[1]); const turn = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), half = L => { const h = []; for (const p of L) { while (h.length > 1 && turn(h.at(-2), h.at(-1), p) <= 1e-9) h.pop(); h.push(p); } h.pop(); return h; }; return [...half(l), ...half(l.slice().reverse())].reverse();
}
function band(x, w, H, seed) {                                          // one strip, a little more than once round: its end, torn off, lies on its beginning under the edge of the box
  let ring = []; for (let i = 0; i < H.length; i++) { const p = H[i], q = H[(i + 1) % H.length], n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / .0025)); for (let j = 0; j < n; j++) ring.push([lerp(p[0], q[0], j / n), lerp(p[1], q[1], j / n)]); }
  let s0 = 0, far = -9; ring.forEach(([y, z], i) => { const k = -y * .8 + z * .55; if (k > far) { far = k; s0 = i; } }); ring = [...ring.slice(s0), ...ring.slice(0, s0)];      // it begins on the side one sees: below the screen
  const N = ring.length, lap = Math.min(5, N >> 2), n = N + lap, P = [], U = [], I = [], ACROSS = [-.5, -.5, -.25, 0, .25, .5, .5], m = ACROSS.length, at = (i, s) => vnoise(Math.cos(i / N * 2 * PI) * 5 + 9, Math.sin(i / N * 2 * PI) * 5 + 9 + s, seed); let run = 0;
  for (let i = 0; i < n; i++) { const [y, z] = ring[i % N], o = ring[(i + N - 1) % N], l = Math.hypot(y, z), up = i >= N - 1 ? .0006 : 0; if (i) run += Math.hypot(y - o[0], z - o[1]); ACROSS.forEach((u, j) => { const edge = (at(i, u < 0 ? 0 : 20) - .5) * .0018, skin = j === 0 || j === m - 1, torn = i === n - 1 ? (vnoise(j * 1.7, seed, 3) - .5) * .0024 : 0, k = 1 + (up + (skin ? .0001 : .0007 + at(i * 1.7, j * 1.3 + 40) * .0010)) / l, T1 = ring[(i + 1) % N]; P.push(x + u * w + edge + y * .05, y * k + (T1[0] - y) * torn * 400, z * k + (T1[1] - z) * torn * 400); U.push(run / .012, (u * w + edge) / .012); }); }
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < m - 1; j++) { const p = i * m + j, q = p + m; I.push(p, p + 1, q, p + 1, q + 1, q); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const join = l => { const o = new T.BufferGeometry(), I = []; let n = 0; for (const g of l) { for (const i of g.index.array) I.push(i + n); n += g.attributes.position.count; } for (const k of ['position', 'normal', 'uv']) { const s = l[0].attributes[k].itemSize, a = new Float32Array(n * s); let i = 0; for (const g of l) { a.set(g.attributes[k].array, i); i += g.attributes[k].array.length; } o.setAttribute(k, new T.BufferAttribute(a, s)); } o.setIndex(I); return o; };
const made = new Map();
// where a surface at one height is cut: P its corners, I its triangles, ok(corner) whether it counts, ax the axis of the height
export function slices(P, I, ok, ax, at) { const l = []; for (let i = 0; i < I.length; i += 3) for (let j = 0; j < 3; j++) { const u = I[i + j], v = I[i + (j + 1) % 3], p = P[u * 3 + ax] - at, q = P[v * 3 + ax] - at; if (p < 0 === q < 0 || !ok(u) || !ok(v)) continue; const t = p / (p - q); l.push([0, 1, 2].map(k => lerp(P[u * 3 + k], P[v * 3 + k], t))); } return l; }
export function wristbox(key, slice, most = 1.3) {
  let g = made.get(key); if (!g) {
    const C = slice(0), ys = C.map(p => p[0]), mid = (Math.min(...ys) + Math.max(...ys)) / 2, wide = (Math.max(...ys) - Math.min(...ys)) / 2, size = clamp(wide / .0285, .95, most), E = END, [A, B] = [slice(E * size), slice(-E * size)], high = l => Math.max(...l.filter(p => Math.abs(p[0] - mid) < wide * .6).map(p => p[1])), b = Math.max(high(C), high(A), high(B) - .004) / size;
    const low = b - .0006, top = low + FLAT + .0003; made.set(key, g = { mid, size, low, tape: join([band(E, .0112, hull(A, mid, top - .0003, size), 2), band(-E, .0120, hull(B, mid, top - .0003, size), 5)]), pane: new T.PlaneGeometry(.0396, .0320).translate(0, .0005, low + .0108) });
  }
  const o = new T.Group(); for (const [q, m, z] of [[geo('wristbox'), skin('wristbox'), g.low], [g.tape, cloth, 0], [g.pane, glass, 0]]) { const n = new T.Mesh(q, m); n.position.z = z; n.userData.ghost = true; n.raycast = () => {}; n.receiveShadow = true; o.add(n); } o.scale.setScalar(g.size); o.userData.mid = g.mid; o.name = 'wristbox'; return o;
}
