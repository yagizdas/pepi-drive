// What the sign menu (mods/signs.js) is made of: sheets of enamelled steel. Every sheet is a real thing in the scene, and its face is drawn onto a canvas in the same pixels the draft was drawn in (PX to a metre).
//   sheet({ shape, w, h, seed, rust, holes }) → { group, face, paint(look, draw) }   look: { fill, rim }, draw(x, w, h) puts the words on
//   shapes: 'left' 'right' an arrow, 'plate', 'disc', 'eight', 'tri', 'dia'; 'ink': no sheet of its own, only words and knobs that lie on the board behind it (a row of the settings)
import * as T from 'three';
import { kit, hash, vnoise, clamp, PI } from '../lib.js';
import rusty from '../tex/rusty.jpg'; import stain from '../tex/stain.jpg';

export const PX = 110.32, C = { teal: '#1f5c5e', cream: '#f3e8d2', amber: '#f0a233', red: '#a5372a', ink: '#241d1a', old: '#d9ccb4', steel: '#8d8a86' };
const FONT = '"Pepi Sign","DIN Condensed","Bahnschrift","Arial Narrow",sans-serif', SHARP = 2.3, THICK = .035;
export const font = (size, weight = 800) => `${weight} ${size}px ${FONT}`;
export const ICON = { trip: 'M13 2h6v28h-6zM4 6h20l6 5-6 5H4z', friends: 'M9 4a5 5 0 100 10 5 5 0 000-10zM23 4a5 5 0 100 10 5 5 0 000-10zM1 28v-6q0-5 5-5h20q5 0 5 5v6z', settings: 'M5 2h5v28H5zM22 2h5v28h-5zM7.5 15a6 6 0 100 12 6 6 0 000-12zM24.500 4a6 6 0 100 12 6 6 0 000-12z', quit: 'M6 30V13a10 10 0 0 1 20 0v5h5l-8 9-8-9h5v-5a4 4 0 0 0-8 0v17z',
  saves: 'M5 3h17l6 6v20H5zM10 3v8h10V3zM10 18v11h13V18z', who: 'M16 2a7 7 0 100 14 7 7 0 000-14zM3 30v-4q0-8 8-8h10q8 0 8 8v4z', more: 'M3 12h7v8H3zM13 12h7v8h-7zM23 12h7v8h-7z', photo: 'M2 8h7l3-4h8l3 4h7v20H2zM16 11a7 7 0 100 14 7 7 0 000-14zM16 14a4 4 0 110 8 4 4 0 010-8z', news: 'M3 12h6L24 3v26L9 20H3zM10 21h5l2 8h-5zM26 11q4 5 0 10z', bug: 'M10 9a6 6 0 0112 0zM8 11h16v8a8 8 0 01-16 0zM1 13h6v3H1zM25 13h6v3h-6zM2 23l6-3 1 3-6 3zM30 23l-6-3-1 3 6 3z', keys: 'M1 7h30v19H1zM5 11v4h4v-4zM12 11v4h4v-4zM19 11v4h4v-4zM26 11v4h2v-4zM8 18v4h16v-4z', full: 'M2 2h11v4H6v7H2zM19 2h11v11h-4V6h-7zM2 19h4v7h7v4H2zM26 19h4v11H19v-4h7z', old: 'M6 30V13a10 10 0 0 1 20 0v5h5l-8 9-8-9h5v-5a4 4 0 0 0-8 0v17z' };

/* ---------- outlines, as points in pixels from the top left corner; k: how far in from the edge ---------- */
const round = (w, h, r, k) => { const l = [], R = Math.max(1, r - k); for (const [cx, cy, a] of [[w - k - R, k + R, -PI / 2], [w - k - R, h - k - R, 0], [k + R, h - k - R, PI / 2], [k + R, k + R, PI]]) for (let i = 0; i <= 7; i++) l.push([cx + Math.cos(a + i / 7 * PI / 2) * R, cy + Math.sin(a + i / 7 * PI / 2) * R]); return l; };
const ngon = (w, h, n, k, turn) => Array.from({ length: n }, (_, i) => { const a = turn + i / n * PI * 2; return [w / 2 + Math.cos(a) * (w / 2 - k), h / 2 + Math.sin(a) * (h / 2 - k)]; });
const OUT = {
  plate: (w, h, k, r = 18) => round(w, h, r, k), disc: (w, h, k) => ngon(w, h, 56, k, 0), eight: (w, h, k) => ngon(w * 1.0824, h * 1.0824, 8, k * 1.0824, PI / 8).map(([x, y]) => [x - w * .0412, y - h * .0412]),
  right: (w, h, k) => { const t = h * .42; return [[k, k], [w - t - k * .35, k], [w - k * 1.25, h / 2], [w - t - k * .35, h - k], [k, h - k]]; }, left: (w, h, k) => OUT.right(w, h, k).map(([x, y]) => [w - x, y]).reverse(),
  tri: (w, h, k) => [[w / 2, k * 2], [w - k * 1.7, h - k], [k * 1.7, h - k]], dia: (w, h, k) => [[w / 2, k * 1.41], [w - k * 1.41, h / 2], [w / 2, h - k * 1.41], [k * 1.41, h / 2]].flatMap(([x, y], i, l) => { const p = l[(i + 3) % 4], n = l[(i + 1) % 4], m = (a, t) => [x + (a[0] - x) * t, y + (a[1] - y) * t], a = m(p, .07), b = m(n, .07); return [0, .25, .5, .75, 1].map(t => [(1 - t) ** 2 * a[0] + 2 * t * (1 - t) * x + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * y + t * t * b[1]]); }),
};
const trace = (x, l) => { x.beginPath(); l.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.closePath(); };

/* ---------- weather ---------- */
const pics = {}, waits = []; const pic = (n, src) => { if (pics[n]) return; const i = pics[n] = new Image(); i.src = src; waits.push(i.decode().catch(() => {})); };
// the letters and the two pictures of rust have to be there before the first sheet is painted
export const stuff = () => { pic('rusty', rusty); pic('stain', stain); return Promise.all([...waits, ...[700, 800, 900].map(w => document.fonts?.load(font(40, w)))]).catch(() => {}); };
let scrap = null; function blot(x, px, py, r, seed, strong) {       // a patch where the enamel has gone: the rust of the cars, with a ragged edge
  const n = 96; scrap ||= Object.assign(document.createElement('canvas'), { width: n, height: n }); const g = scrap.getContext('2d', { willReadFrequently: true }); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, n, n); g.drawImage(pics.rusty, hash(seed, 1) * 200, hash(seed, 2) * 200, 200, 200, 0, 0, n, n);
  const d = g.getImageData(0, 0, n, n), D = d.data; for (let i = 0; i < n * n; i++) { const u = (i % n) / n * 2 - 1, v = Math.floor(i / n) / n * 2 - 1, e = 1 - Math.hypot(u, v) + (vnoise(u * 3.1, v * 3.1, seed) - .5) * 1.1 + (vnoise(u * 9, v * 9, seed + 1) - .5) * .5; D[i * 4] *= .72; D[i * 4 + 1] *= .62; D[i * 4 + 2] *= .55; D[i * 4 + 3] = clamp(e * 2.1 - .35) * (1 - Math.hypot(u, v) ** 4) * 255 * strong; } g.putImageData(d, 0, 0); x.drawImage(scrap, px - r, py - r, r * 2, r * 2);
}
function age(x, w, h, seed, rust, light) {
  const H = n => hash(seed, n, 31); x.save();
  let g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fff3d830'); g.addColorStop(.5, '#fff3d800'); g.addColorStop(1, '#1a0f0a30'); x.fillStyle = g; x.fillRect(0, 0, w, h);                                                      // bleached from above, dirty from below
  for (let i = 0; i < w / 26; i++) { const a = H(i) * w, b = 1.5 + H(i + 90) * 7, l = h * (.3 + H(i + 180) * .8), y = H(i + 270) > .5 ? 0 : h * H(i + 300) * .5; g = x.createLinearGradient(0, y, 0, y + l); g.addColorStop(0, light ? '#4a321f2c' : '#0b1a1a3a'); g.addColorStop(1, '#00000000'); x.fillStyle = g; x.fillRect(a, y, b, l); }      // what the rain left
  x.globalCompositeOperation = 'multiply'; x.globalAlpha = light ? .22 : .34; const k = Math.max(w, h, 300) / 512; x.save(); x.translate(-H(5) * 90, -H(6) * 90); x.scale(k * 1.5, k * 1.5); x.drawImage(pics.stain, 0, 0, 512, 512); x.restore(); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
  for (const [px, py, r, s = .85] of rust) blot(x, px, py, r, Math.round(seed * 7 + px), s); x.restore();
}
function wear(x, w, h, seed, holes) {                                // over the letters: scratches and what was shot at it
  const H = n => hash(seed, n, 57); x.lineCap = 'round'; for (let i = 0; i < 2 + w * h / 60000; i++) { const a = H(i) * w, b = H(i + 20) * h, l = 14 + H(i + 40) * 46, q = H(i + 60) * 6.3; x.strokeStyle = `rgba(255,246,222,${.12 + H(i + 80) * .2})`; x.lineWidth = .8 + H(i + 99); x.beginPath(); x.moveTo(a, b); x.lineTo(a + Math.cos(q) * l, b + Math.sin(q) * l); x.stroke(); }
  for (const [px, py, r = 10] of holes) { for (const [k, c] of [[1.75, '#5a342244'], [1.4, '#5a3422b0'], [1.15, '#b9b2a6'], [.72, '#6b4a38'], [.55, '#0f0b0a']]) { x.fillStyle = c; x.beginPath(); for (let i = 0; i < 15; i++) { const a = i / 15 * PI * 2, q = r * k * (.92 + hash(i, px, k * 9) * .16); x.lineTo(px + Math.cos(a) * q, py + Math.sin(a) * q); } x.fill(); } }
}

/* ---------- a sheet ---------- */
const outline = (o, k) => OUT[o.shape](o.w, o.h, k, o.round), shapeOf = (o, k) => { const s = new T.Shape(); outline(o, k).forEach(([x, y], i) => i ? s.lineTo((x - o.w / 2) / PX, (o.h / 2 - y) / PX) : s.moveTo((x - o.w / 2) / PX, (o.h / 2 - y) / PX)); s.closePath(); return s; };
/* the sheet behind a face has no front of its own: 2 mm behind the face it flickered through, grey, as soon as the sign was some way off */
const body = s => { const g = new T.ExtrudeGeometry(s, { depth: THICK, bevelEnabled: false }), P = g.attributes.position, N = g.attributes.normal, keep = []; for (let i = 0; i < P.count; i += 3) if (N.getZ(i) < .5) keep.push(i, i + 1, i + 2); const r = new T.BufferGeometry(); for (const k of ['position', 'normal', 'uv']) { const a = g.attributes[k], n = a.itemSize, l = new Float32Array(keep.length * n); keep.forEach((v, j) => { for (let c = 0; c < n; c++) l[j * n + c] = a.array[v * n + c]; }); r.setAttribute(k, new T.BufferAttribute(l, n)); } return r; };
function ink(o) {
  const c = document.createElement('canvas'); c.width = Math.round(o.w * o.sharp); c.height = Math.round(o.h * o.sharp); const map = new T.CanvasTexture(c); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
  const mat = new T.MeshStandardMaterial({ map, emissiveMap: map, emissive: '#fff', emissiveIntensity: .1, roughness: .62, metalness: .05, toneMapped: false, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 }), face = new T.Mesh(new T.PlaneGeometry(o.w / PX, o.h / PX), mat), group = new T.Group(); face.position.z = THICK + .01; face.receiveShadow = true; face.renderOrder = 2; group.add(face);
  return { group, face, mat, o, map, paint(look, draw) { const x = c.getContext('2d'); x.setTransform(o.sharp, 0, 0, o.sharp, 0, 0); x.clearRect(0, 0, o.w, o.h); x.fillStyle = '#1f5c5e08'; x.fillRect(0, 0, o.w, o.h); x.save(); draw?.(x, o.w, o.h); x.restore(); map.needsUpdate = true; } };      // a breath of the colour of the board, or the letters get dark edges
}
export function sheet(o) {
  if (o.shape === 'ink') return ink({ sharp: 2.6, ...o });
  o = { rim: 4, seed: 1, rust: [], holes: [], sharp: SHARP, ...o }; const group = new T.Group(), g = new T.ShapeGeometry(shapeOf(o, 0)), P = g.attributes.position, U = g.attributes.uv, W = o.w / PX, H = o.h / PX; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / W + .5, P.getY(i) / H + .5);
  const c = document.createElement('canvas'); c.width = Math.round(o.w * o.sharp); c.height = Math.round(o.h * o.sharp); const map = new T.CanvasTexture(c); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
  const mat = new T.MeshStandardMaterial({ map, emissiveMap: map, emissive: '#fff', emissiveIntensity: .1, roughness: .62, metalness: .05, toneMapped: false }), face = new T.Mesh(g, mat); face.position.z = THICK + .002; face.receiveShadow = true;
  const back = kit().add(body(shapeOf(o, .6)), '#77726b').mesh('metal'); group.add(back, face);
  return { group, face, mat, o, map, paint(look, draw) {
    const x = c.getContext('2d'); x.setTransform(o.sharp, 0, 0, o.sharp, 0, 0); x.clearRect(0, 0, o.w, o.h); x.fillStyle = look.rim; x.fillRect(0, 0, o.w, o.h); x.save(); trace(x, outline(o, look.edge ?? o.rim)); x.clip(); x.fillStyle = look.fill; x.fillRect(0, 0, o.w, o.h); const light = look.fill === C.cream || look.fill === C.amber || look.fill === C.old; if (pics.stain) age(x, o.w, o.h, o.seed, o.rust, light); x.restore(); x.save(); draw?.(x, o.w, o.h); x.restore(); wear(x, o.w, o.h, o.seed, o.holes); map.needsUpdate = true;
  } };
}
/* ---------- words ---------- */
export const big = t => String(t ?? '').toLocaleUpperCase('en');
export function say(x, t, px, py, size, { color = C.cream, weight = 800, align = 'left', max = 0, space = .01 } = {}) {      // py: the middle of the capitals. Too long for max: smaller
  x.font = font(size, weight); x.letterSpacing = size * space + 'px'; let w = x.measureText(t).width; if (max && w > max) { size *= max / w; x.font = font(size, weight); x.letterSpacing = size * space + 'px'; w = max; } x.fillStyle = color; x.textAlign = align; x.textBaseline = 'alphabetic'; x.fillText(t, px, py + size * .345); return w;
}
export function icon(x, name, px, py, size, color) { x.save(); x.translate(px, py); x.scale(size / 32, size / 32); x.fillStyle = color; x.fill(new Path2D(ICON[name]), 'evenodd'); x.restore(); }
// the words of an ordinary arrow: a small picture, what it is, and something on the right
export function label(x, w, h, { shape, text, right = '', pic = '', ink, size }) {
  const tip = h * .42, a = shape === 'left' ? tip + 15 : 22, b = shape === 'right' ? tip + 13 : 20; let at = a; size ||= h * .67; if (pic) { icon(x, pic, at, h / 2 - size * .39, size * .78, ink); at += size * .78 + 14; } const r = right ? say(x, big(right), w - b, h / 2, size, { color: ink, align: 'right', max: (w - b - at) * .6 }) + 14 : 0; say(x, big(text), at, h / 2, size, { color: ink, max: w - b - at - r });
}
/* ---------- posts: pipes that have been run into ---------- */
export function posts(list) { const k = kit(); for (const [x, y0, top, lean = 0] of list) { const l = top - y0; k.cyl(.052, .052, l, C.steel, x + lean * l * .5, y0 + l / 2, -.075, 0, 0, -lean, 10); for (let i = 0; i < 2; i++) k.cyl(.06, .06, .05, '#6f6a64', x + lean * (l * .4 + i), y0 + l * .4 + i, -.075, 0, 0, -lean, 10); } return k.mesh('metal'); }
