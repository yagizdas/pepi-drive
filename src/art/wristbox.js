// The little screen everybody has taped to the left forearm. wristbox(key, slice) => Group: x runs along the arm to the fingers (the way one reads), y across it, z out of the back of the hand; 0 is the middle of the arm.
// slice(d): the outline of the arm d metres from the middle of the box (towards the fingers: +), as points [y, z]; slices() cuts them out of a model. Everybody's screen is one and the same picture.
import * as T from 'three';
import { kit, MAT, clamp, lerp, vnoise, PI } from '../lib.js';

const PW = 320, PH = 200, face = document.createElement('canvas'); face.width = PW; face.height = PH; const X = face.getContext('2d');
const map = new T.CanvasTexture(face); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
const glass = new T.MeshStandardMaterial({ map, color: '#a2a2a2', roughness: .7, metalness: 0, emissive: '#dfe8c0', emissiveMap: map, emissiveIntensity: .05 });
export const LCD = { canvas: face, glow: v => { glass.emissiveIntensity = v; }, paint };

/* ---------- the picture: dark pieces on grey-green, and a breath of all the pieces that are off ---------- */
const INK = '#1d231b', OFF = 'rgba(40,48,32,.075)', SEGS = { 0: 63, 1: 6, 2: 91, 3: 79, 4: 102, 5: 109, 6: 125, 7: 7, 8: 127, 9: 111, '-': 64, ' ': 0 };
function digit(x, y, w, h, c) {                                         // seven pieces, leaning a little
  const t = w * .2, m = y + h / 2, lean = .07, on = SEGS[c] ?? 0, g = 1.6, P = (...l) => { X.beginPath(); for (let i = 0; i < l.length; i += 2) X.lineTo(l[i] + (y + h - l[i + 1]) * lean, l[i + 1]); X.fill(); };
  const flat = Y => P(x + t * .5 + g, Y, x + t + g, Y - t / 2, x + w - t - g, Y - t / 2, x + w - t * .5 - g, Y, x + w - t - g, Y + t / 2, x + t + g, Y + t / 2), tall = (C, a, b) => P(C, a + g, C + t / 2, a + t / 2 + g, C + t / 2, b - t / 2 - g, C, b - g, C - t / 2, b - t / 2 - g, C - t / 2, a + t / 2 + g), T0 = y + t / 2, B0 = y + h - t / 2, l = x + t / 2, r = x + w - t / 2;
  [() => flat(T0), () => tall(r, T0, m), () => tall(r, m, B0), () => flat(B0), () => tall(l, m, B0), () => tall(l, T0, m), () => flat(m)].forEach((f, i) => { X.fillStyle = on >> i & 1 ? INK : OFF; f(); });
}
const word = (t, x, y, size, align = 'left', ink = INK) => { X.font = `800 ${size}px "Bahnschrift","DIN Condensed","Arial Narrow",sans-serif`; X.textAlign = align; X.fillStyle = ink; X.fillText(t, x, y); };
let was = '';
// s: { num: up to four signs and a point, unit, way: 1 closer -1 away 0, top, k: 0..1 how much of the gap is closed }. True if anything changed
function paint(s) {
  const key = JSON.stringify(s); if (key === was) return false; was = key; const g = X.createLinearGradient(0, 0, PW, PH); g.addColorStop(0, '#9aa687'); g.addColorStop(1, '#85917a'); X.fillStyle = g; X.fillRect(0, 0, PW, PH);
  word(s.top, 16, 36, 25); for (const [d, x] of [[1, 264], [-1, 290]]) { X.fillStyle = s.way === d ? INK : OFF; X.beginPath(); X.moveTo(x - 10, d > 0 ? 35 : 18); X.lineTo(x + 10, d > 0 ? 35 : 18); X.lineTo(x, d > 0 ? 17 : 36); X.fill(); }      // up: closer. down: it gets away
  X.fillStyle = INK; X.fillRect(14, 46, PW - 28, 2.5); const [whole, part] = s.num.split('.'), l = (whole + (part ?? '')).padStart(4, ' '); for (let i = 0; i < 4; i++) digit(18 + i * 58, 60, 47, 92, l[i]); X.fillStyle = part !== undefined ? INK : OFF; X.fillRect(18 + 2 * 58 + 49, 143, 9, 9); word(s.unit, PW - 16, 152, 32, 'right');
  for (let i = 0; i < 24; i++) { X.fillStyle = i < s.k * 24 ? INK : OFF; X.fillRect(16 + i * 12.1, 168, 9, 16); } map.needsUpdate = true; return true;
}
paint({ num: '----', unit: 'KM', way: 0, top: 'MACHINE', k: 0 });

/* ---------- the thing ---------- */
const LONG = .058, WIDE = .043, THICK = .0105, HW = .0195, HH = .0122;      // the box, and half of what one sees of the screen
const plate = (w, h, r) => { const s = new T.Shape(), x = w / 2, y = h / 2; s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.absarc(x - r, -y + r, r, -PI / 2, 0); s.lineTo(x, y - r); s.absarc(x - r, y - r, r, 0, PI / 2); s.lineTo(-x + r, y); s.absarc(-x + r, y - r, r, PI / 2, PI); s.lineTo(-x, -y + r); s.absarc(-x + r, -y + r, r, PI, PI * 1.5); return s; };
const block = (w, h, d, r, b, hole) => { const s = plate(w - b * 2, h - b * 2, r); if (hole) s.holes.push(plate(...hole)); return new T.ExtrudeGeometry(s, { depth: d - b * 2, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 4 }).translate(0, 0, b); };
// tape goes the shortest way round arm and box: the hull of both, [y, z] the whole way round
function hull(ring, mid, top, size) {
  const l = ring.map(([y, z]) => [(y - mid) / size, z / size]); l.push([-WIDE / 2, top - .0012], [-WIDE / 2 + .0012, top], [WIDE / 2 - .0012, top], [WIDE / 2, top - .0012]);
  l.sort((p, q) => p[0] - q[0] || p[1] - q[1]); const turn = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]), half = L => { const h = []; for (const p of L) { while (h.length > 1 && turn(h.at(-2), h.at(-1), p) <= 1e-9) h.pop(); h.push(p); } h.pop(); return h; }; return [...half(l), ...half(l.slice().reverse())].reverse();
}
function band(x, w, H, seed) {                                          // one strip of cloth tape: its edges are not quite straight, it has small folds and goes softly round corners
  const ring = []; for (let i = 0; i < H.length; i++) { const p = H[i], q = H[(i + 1) % H.length], n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / .003)); for (let j = 0; j < n; j++) ring.push([lerp(p[0], q[0], j / n), lerp(p[1], q[1], j / n)]); }
  const n = ring.length, P = [], I = [], ACROSS = [-.5, -.5, -.2, .2, .5, .5], m = ACROSS.length, at = (i, s) => vnoise(Math.cos(i / n * 2 * PI) * 5 + 9, Math.sin(i / n * 2 * PI) * 5 + 9 + s, seed);
  for (let i = 0; i < n; i++) { const [y, z] = ring[i], l = Math.hypot(y, z); ACROSS.forEach((u, j) => { const edge = (at(i, u < 0 ? 0 : 20) - .5) * .0026, k = 1 + (j === 0 || j === m - 1 ? .0001 : .0009 + at(i * 2.2, j * 1.7 + 40) * .0009) / l; P.push(x + u * w + edge + y * .05, y * k, z * k); }); }
  for (let i = 0; i < n; i++) for (let j = 0; j < m - 1; j++) { const p = i * m + j, q = (i + 1) % n * m + j; I.push(p, p + 1, q, p + 1, q + 1, q); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const made = new Map();
// where a surface at one height is cut: P its corners, I its triangles, ok(corner) whether it counts, ax the axis of the height
export function slices(P, I, ok, ax, at) { const l = []; for (let i = 0; i < I.length; i += 3) for (let j = 0; j < 3; j++) { const u = I[i + j], v = I[i + (j + 1) % 3], p = P[u * 3 + ax] - at, q = P[v * 3 + ax] - at; if (p < 0 === q < 0 || !ok(u) || !ok(v)) continue; const t = p / (p - q); l.push([0, 1, 2].map(k => lerp(P[u * 3 + k], P[v * 3 + k], t))); } return l; }
export function wristbox(key, slice, most = 1.3) {
  let g = made.get(key); if (!g) {
    const C = slice(0), ys = C.map(p => p[0]), mid = (Math.min(...ys) + Math.max(...ys)) / 2, wide = (Math.max(...ys) - Math.min(...ys)) / 2, size = clamp(wide / .0285, .95, most), E = LONG / 2 - .0035, [A, B] = [slice(E * size), slice(-E * size)], high = l => Math.max(...l.filter(p => Math.abs(p[0] - mid) < wide * .6).map(p => p[1])), b = Math.max(high(C), high(A), high(B) - .004) / size;
    const k = kit(), low = b - .0025, top = low + THICK, old = (c, d, s) => p => vnoise(p.x * 260 + 9, p.y * 260 + p.z * 190, s) > .68 ? d : c, grey = old('#3a3c38', '#4b4c46', 3);
    k.box(LONG - .012, WIDE - .008, b * .6, '#1b1a18', 0, 0, low - b * .3 + .002); k.add(block(LONG + .002, WIDE + .002, .0016, .004, .0004), old('#6d6a62', '#7d5a41', 5), 0, 0, low);      // a pad and a bent sheet under it
    k.add(block(LONG, WIDE, THICK - .0012, .0055, .0012, [HW * 2 + .003, HH * 2 + .003, .0022]), grey, 0, .0, low + .0012); k.add(block(HW * 2 + .006, HH * 2 + .006, .0012, .003, .0004, [HW * 2, HH * 2, .0012]), '#23241f', 0, 0, top - .0006);
    for (const x of [-.0135, 0, .0135]) k.add(block(.0068, .0026, .0016, .0009, .0003), x ? '#57584f' : '#8a4a34', x, -WIDE / 2 + .0042, top - .0004); for (const s of [-1, 1]) k.cyl(.0013, .0013, .0008, '#8d897e', s * .0165, WIDE / 2 - .0036, top + .0001, PI / 2, 0, 0, 8);
    k.tube([[-LONG / 2 + .009, WIDE / 2 - .002, low + .004], [-LONG / 2 + .004, WIDE / 2 + .0035, low + .002], [-LONG / 2 - .004, WIDE / 2 + .001, low - .002], [-LONG / 2 - .012, WIDE * .34, low - .006]], .0009, '#7b2f26', 14, 5);      // a wire that goes under the sleeve
    const tape = old('#57544c', '#454239', 8); k.add(band(E, .0105, hull(A, mid, top, size), 2), tape); k.add(band(-E, .0115, hull(B, mid, top, size), 5), tape);
    made.set(key, g = { mid, size, body: k.geo(), pane: new T.PlaneGeometry(HW * 2, HH * 2).translate(0, 0, top - .0009) });
  }
  const o = new T.Group(); for (const [q, m] of [[g.body, MAT.matte], [g.pane, glass]]) { const n = new T.Mesh(q, m); n.userData.ghost = true; n.raycast = () => {}; n.receiveShadow = true; o.add(n); } o.scale.setScalar(g.size); o.userData.mid = g.mid; o.name = 'wristbox'; return o;
}
