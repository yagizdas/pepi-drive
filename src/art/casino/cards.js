// Playing cards on a table: one picture for all of them, one mesh for all that lie there (a draw call). The printed cloth of the blackjack table is in the same picture.
//   CARD: size of one. deck(n) => mesh with userData.put(i, card, x, y, z, turn, flip), .tag(i, what, x, y, z, size), .hide(i), .done()
//   card: 0..51 (rank = card % 13, ace first; suit = card / 13: spades, hearts, diamonds, clubs). flip: 0 face up, PI face down. tag: a number 0..26 or one of WORDS
import * as T from 'three'; import { PI, hash } from '../../lib.js';
export const CARD = [.112, .159], WORDS = ['WIN', 'LOSE', 'PUSH', 'BUST', 'BLACKJACK']; const W = 1440, H = 1242, cw = 73, ch = 100; let pic = null, mat = null, baize = null;
function suit(x, n, X, Y, s, c) {
  x.fillStyle = c || (n === 1 || n === 2 ? '#a3271c' : '#221e1c'); x.beginPath();
  if (n === 2) { x.moveTo(X, Y - s); x.lineTo(X + s * .74, Y); x.lineTo(X, Y + s); x.lineTo(X - s * .74, Y); }
  else if (n === 3) { for (const [a, b] of [[0, -.45], [-.48, .22], [.48, .22]]) { x.moveTo(X + a * s, Y + b * s); x.arc(X + a * s, Y + b * s, s * .44, 0, 7); } x.moveTo(X, Y); x.lineTo(X + s * .32, Y + s); x.lineTo(X - s * .32, Y + s); }
  else { const k = n ? 1 : -1; x.moveTo(X, Y + k * s); x.bezierCurveTo(X - s * 1.5, Y - k * s * .1, X - s * .7, Y - k * s * 1.25, X, Y - k * s * .42); x.bezierCurveTo(X + s * .7, Y - k * s * 1.25, X + s * 1.5, Y - k * s * .1, X, Y + k * s); if (!n) { x.moveTo(X, Y); x.lineTo(X + s * .32, Y + s); x.lineTo(X - s * .32, Y + s); } }
  x.fill();
}
// the back: a net of gold lines on red, in the middle a lozenge with a spade
function back(x, X, Y) {
  x.save(); x.beginPath(); x.rect(X + 5, Y + 5, cw - 10, ch - 10); x.clip(); x.fillStyle = '#7a2420'; x.fillRect(X, Y, cw, ch); x.strokeStyle = '#b98a45'; x.lineWidth = 1; for (let i = -14; i < 22; i++) { x.beginPath(); x.moveTo(X + i * 9, Y); x.lineTo(X + i * 9 + 62, Y + ch); x.moveTo(X + i * 9, Y + ch); x.lineTo(X + i * 9 + 62, Y); x.stroke(); } x.restore();
  x.strokeStyle = '#d9b45e'; x.lineWidth = 2; x.strokeRect(X + 8, Y + 8, cw - 16, ch - 16); const X0 = X + cw / 2, Y0 = Y + ch / 2; x.beginPath(); x.moveTo(X0, Y0 - 34); x.lineTo(X0 + 23, Y0); x.lineTo(X0, Y0 + 34); x.lineTo(X0 - 23, Y0); x.closePath(); x.fillStyle = '#5a1714'; x.fill(); x.stroke(); suit(x, 0, X0, Y0, 12, '#e3c273');
}
// the cloth, in metres: x along the table, y towards the players. What is printed on it was gold once; where people sit and where the cards go it is worn
export const CLOTH = [1.21, .61];
function cloth(x) {
  const k = W / CLOTH[0] / 2, R = (i, j) => hash(i, j, 77); x.save(); x.beginPath(); x.rect(0, 516, W, H - 516); x.clip(); x.translate(W / 2, 516 + CLOTH[1] * k); x.scale(k, k); x.fillStyle = '#1f5138'; x.fillRect(-2, -1, 4, 2);
  for (let i = 0; i < 5200; i++) { x.fillStyle = i & 1 ? 'rgba(255,255,235,.035)' : 'rgba(0,14,6,.07)'; x.fillRect((R(i, 1) - .5) * 2.5, (R(i, 2) - .5) * 1.3, .004 + R(i, 3) * .016, .002); }
  const gold = '#d0a751', cream = '#dccfa6', line = (r0, a, w, c) => { x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.arc(0, -1.9, r0, PI / 2 - a, PI / 2 + a); x.stroke(); };
  const bow = (t, r, size, c, gap) => { x.fillStyle = c; x.font = '900 100px "Arial Narrow",Impact,sans-serif'; const s = size / 100, w = [...t].map(q => x.measureText(q).width * s + gap), all = w.reduce((a, b) => a + b, 0); let at = -all / 2; [...t].forEach((q, i) => { const a = (at + w[i] / 2) / r; at += w[i]; x.save(); x.translate(Math.sin(a) * r, -1.9 + Math.cos(a) * r); x.rotate(-a); x.scale(s, s); x.fillText(q, 0, 0); x.restore(); }); };
  line(1.655, .455, .005, gold); line(1.668, .455, .002, gold); bow('BLACKJACK PAYS 3 TO 2', 1.718, .066, gold, .010); bow('DEALER STANDS ON 17', 1.802, .040, cream, .009); line(1.842, .42, .002, gold); line(1.853, .42, .005, gold);
  for (const s of [-1, 1]) { for (const [r, n] of [[1.655, s < 0 ? 0 : 1], [1.853, s < 0 ? 2 : 3]]) suit(x, n, Math.sin(s * .485) * r, -1.9 + Math.cos(.485) * r, .030, gold); }
  [-.74, 0, .74].forEach((X, i) => { x.strokeStyle = gold; x.lineWidth = .007; x.beginPath(); x.arc(X, .44, .1, 0, 7); x.stroke(); x.lineWidth = .002; x.beginPath(); x.arc(X, .44, .089, 0, 7); x.stroke(); x.fillStyle = 'rgba(10,38,24,.45)'; x.fill(); suit(x, [0, 1, 2][i], X, .44, .045, gold); });
  for (const X of [-.37, .37]) { x.strokeStyle = gold; x.lineWidth = .003; for (const q of [.085, .068]) { x.beginPath(); x.moveTo(X, .40 - q * 1.25); x.lineTo(X + q, .40); x.lineTo(X, .40 + q * 1.25); x.lineTo(X - q, .40); x.closePath(); x.stroke(); } suit(x, 3, X, .40, .032, gold); }
  const spot = (X, Y, r, c) => { const g = x.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, c); g.addColorStop(1, c.replace(/[\d.]+\)$/, '0)')); x.fillStyle = g; x.fillRect(X - r, Y - r, r * 2, r * 2); };
  for (const X of [-.74, 0, .74]) { spot(X, .15, .22, 'rgba(150,158,110,.20)'); spot(X + .1, .50, .16, 'rgba(165,160,118,.24)'); } spot(0, -.34, .30, 'rgba(150,158,110,.16)'); spot(.45, .26, .09, 'rgba(38,22,10,.42)'); spot(-1.0, .05, .13, 'rgba(38,22,10,.30)');
  for (let i = 0; i < 420; i++) { x.fillStyle = 'rgba(31,81,56,.55)'; x.fillRect((R(i, 5) - .5) * 1.7, -.26 + R(i, 6) * .26, .004 + R(i, 7) * .018, .0025); }      // the print rubs off
  x.restore();
}
function paint() {
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true }), R = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (let s = 0; s < 4; s++) for (let r = 0; r < 14; r++) {
    const X = r * cw, Y = s * ch; x.fillStyle = '#e9dfc4'; x.fillRect(X, Y, cw, ch);
    if (r === 13) { if (!s) back(x, X, Y); continue; }
    x.strokeStyle = 'rgba(70,50,35,.5)'; x.lineWidth = 2; x.strokeRect(X + 1, Y + 1, cw - 2, ch - 2); x.fillStyle = s === 1 || s === 2 ? '#a3271c' : '#221e1c'; x.font = '900 44px "Arial Narrow",Impact,sans-serif'; x.fillText(R[r], X + cw / 2, Y + 31); suit(x, s, X + cw / 2, Y + 74, 17);
  }
  for (let i = 0; i <= 26; i++) { x.fillStyle = '#211b18'; x.fillRect(i * 37, 402, 36, 48); x.fillStyle = '#f0dfb0'; x.font = '900 32px "Arial Narrow",Impact,sans-serif'; x.fillText(i, i * 37 + 18, 428); }
  WORDS.forEach((w, i) => { x.fillStyle = ['#3d6b3a', '#7a2420', '#5b5346', '#7a2420', '#b58a2c'][i]; x.fillRect(i * 200, 454, 198, 56); x.fillStyle = '#f4e8c8'; x.font = '900 38px "Arial Narrow",Impact,sans-serif'; x.fillText(w, i * 200 + 99, 484, 184); });
  cloth(x); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
}
// a flat piece of the printed cloth, its points [x, z] on the table
export function felt(pts) {
  baize ||= new T.MeshStandardMaterial({ map: pic ||= paint(), roughness: .96 }); const g = new T.ShapeGeometry(new T.Shape(pts.map(([x, z]) => new T.Vector2(x, -z)))), p = g.attributes.position, u = g.attributes.uv, k = W / CLOTH[0] / 2; for (let i = 0; i < p.count; i++) u.setXY(i, .5 + p.getX(i) * k / W, 1 - (516 + (CLOTH[1] - p.getY(i)) * k) / H);
  g.rotateX(-PI / 2); const m = new T.Mesh(g, baize); m.receiveShadow = true; return m;
}
export function deck(n) {
  mat ||= new T.MeshStandardMaterial({ map: pic ||= paint(), roughness: .6, side: T.DoubleSide }); const g = new T.BufferGeometry(), P = new Float32Array(n * 12), N = new Float32Array(n * 12), U = new Float32Array(n * 8), I = [];
  for (let i = 0; i < n; i++) { for (let k = 0; k < 4; k++) N[i * 12 + k * 3 + 1] = 1; I.push(i * 4, i * 4 + 2, i * 4 + 1, i * 4 + 2, i * 4 + 3, i * 4 + 1); }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setIndex(I);
  const m = new T.Mesh(g, mat); m.frustumCulled = false; m.receiveShadow = true;
  const quad = (i, x, y, z, w, h, turn, flip, u, v, du, dv) => {
    const c = Math.cos(turn), s = Math.sin(turn), cf = Math.cos(flip), sf = Math.sin(flip);
    for (let k = 0; k < 4; k++) { const a = (k & 1 ? .5 : -.5) * w, b = (k & 2 ? .5 : -.5) * h, X = a * cf; P[i * 12 + k * 3] = x + X * c + b * s; P[i * 12 + k * 3 + 1] = y + Math.abs(a * sf); P[i * 12 + k * 3 + 2] = z - X * s + b * c; const right = cf < 0 ? !(k & 1) : k & 1; U[i * 8 + k * 2] = (u + (right ? du : 0)) / W; U[i * 8 + k * 2 + 1] = 1 - (v + (k & 2 ? dv : 0)) / H; }
  };
  Object.assign(m.userData, {
    hide: i => { for (let k = 0; k < 12; k++) P[i * 12 + k] = 0; },
    put: (i, card, x, y, z, turn = 0, flip = 0) => { const back = Math.cos(flip) < 0 || card < 0; quad(i, x, y, z, ...CARD, turn, flip, (back ? 13 : card % 13) * cw + 1, (back ? 0 : Math.floor(card / 13)) * ch + 1, cw - 2, ch - 2); },
    tag: (i, what, x, y, z, s = .07) => typeof what === 'number' ? quad(i, x, y, z, s * .78, s, 0, 0, Math.min(26, what) * 37, 402, 36, 48) : quad(i, x, y, z, s * 3.5, s, 0, 0, WORDS.indexOf(what) * 200, 454, 198, 56),
    done: () => { g.attributes.position.needsUpdate = g.attributes.uv.needsUpdate = true; } });
  return m;
}
