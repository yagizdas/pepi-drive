// The notice at every depot: what happens here, in five steps, in the voice of a company that has run out of people. One on each kerb, so one of them is ahead of the driver whichever way the car stands.
import * as T from 'three';
import { kit, group, rng } from '../lib.js';

const W = 3.5, H = 2.2, F = '"Arial Narrow", "Helvetica Neue", Arial, sans-serif';
const STEPS = [
  ['PARK', 'Stop between the yellow lines. The machines do the rest.'],
  ['INSPECTION', 'The green light checks the car. Dirt and missing parts lower your pay.'],
  ['DELIVERY', 'The crane puts your cargo on the round plate. Clause pays in tokens.'],
  ['NEW CARGO', 'The crane loads goods from the shelf. Any other depot pays for them.'],
  ['LEAVE', 'Far is paid well. Broken is not. Nobody will wave.'],
];
const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); draw(x, w, h); const r = rng(77); x.globalCompositeOperation = 'source-atop'; for (let i = 0; i < 120; i++) { x.globalAlpha = .04 + r() * .1; x.fillStyle = r() < .6 ? '#5b4631' : '#efe6d2'; x.save(); x.translate(r() * w, r() * h); x.rotate(r() * 3); x.fillRect(0, 0, r() * 60 + 5, 1 + r() * 2.5); x.restore(); } for (let i = 0; i < 16; i++) { x.globalAlpha = .12 + r() * .2; x.fillStyle = '#7a4a30'; x.beginPath(); x.ellipse(r() < .5 ? r() * 24 : w - r() * 24, r() * h, 6 + r() * 18, 5 + r() * 16, r() * 3, 0, 7); x.fill(); } x.globalAlpha = 1; const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return new T.MeshStandardMaterial({ map: t, roughness: .85, emissive: '#fff', emissiveMap: t, emissiveIntensity: .22 }); };      // a little light of its own: it can be read at night
const line = (x, s, px, y, size, weight, room) => { x.font = `${weight} ${size}px ${F}`; const m = x.measureText(s).width; if (m > room) x.font = `${weight} ${Math.floor(size * room / m)}px ${F}`; x.fillText(s, px, y); };
let front = null, back = null;
const faces = () => { front ||= canvas(1120, 704, (x, w, h) => {
  x.fillStyle = '#d3c6a4'; x.fillRect(0, 0, w, h); x.fillStyle = '#2d2a28'; x.fillRect(0, 0, w, 104); x.fillStyle = '#e6d8b0'; x.textBaseline = 'middle'; x.textAlign = 'left'; line(x, 'NOTICE TO DRIVERS', 34, 55, 74, 900, 640); x.textAlign = 'right'; line(x, 'This depot has no staff.', w - 34, 38, 34, 700, 380); line(x, 'It has rules.', w - 34, 74, 34, 700, 380);
  STEPS.forEach(([a, b], i) => { const y = 158 + i * 101; x.fillStyle = '#9f3b2a'; x.beginPath(); x.arc(72, y, 38, 0, 7); x.fill(); x.fillStyle = '#efe3c4'; x.textAlign = 'center'; line(x, String(i + 1), 72, y + 3, 56, 900, 60); x.textAlign = 'left'; x.fillStyle = '#2d2a28'; line(x, a, 134, y - 20, 48, 900, w - 170); line(x, b, 134, y + 24, 37, 700, w - 160); });
  x.fillStyle = '#2d2a28'; x.fillRect(0, h - 74, w, 74); x.fillStyle = '#e6d8b0'; x.textAlign = 'center'; line(x, 'Enough goods? Pull the lever. The paper strip is your receipt. It is worth nothing.', w / 2, h - 35, 36, 700, w - 50); });
  back ||= canvas(896, 563, (x, w, h) => { x.fillStyle = '#cf9a2b'; x.fillRect(0, 0, w, h); x.strokeStyle = x.fillStyle = '#2d2a28'; x.lineWidth = 12; x.strokeRect(18, 18, w - 36, h - 36); x.textAlign = 'center'; x.textBaseline = 'middle'; line(x, 'WE PAY', w / 2, 160, 210, 900, w - 90); line(x, 'FOR CARGO', w / 2, 325, 150, 900, w - 90); line(x, 'Drive in and stop. No questions are answered.', w / 2, 470, 48, 700, w - 90); }); return [front, back]; };
export const BOARDS = [-1, 1].map(s => ({ x: -4.95, y: 2.02, z: s * 5.2, ry: Math.PI / 2 + s * .35 }));
export function notices() {
  const [a, b] = faces(), out = new T.Group(); for (const p of BOARDS) {
    const k = kit().box(W + .14, H + .14, .09, '#2d2a28', 0, 0, 0).box(.14, .5, .1, '#8b8c86', -W / 2 + .5, -H / 2 - .2, 0).box(.14, .5, .1, '#8b8c86', W / 2 - .5, -H / 2 - .2, 0).box(W * .8, .1, .24, '#2d2a28', 0, H / 2 + .2, .16).mesh('metal'), l = kit().box(W * .76, .03, .14, '#ffd58a', 0, H / 2 + .14, .18).mesh('glow', false);
    const g = group(k, l, ...[[a, 1], [b, -1]].map(([m, s]) => { const f = new T.Mesh(new T.PlaneGeometry(W, H), m); f.position.z = s * .05; if (s < 0) f.rotation.y = Math.PI; f.receiveShadow = true; return f; })); g.position.set(p.x, p.y, p.z); g.rotation.y = p.ry; out.add(g); }
  return out;
}
export const noticeShapes = () => BOARDS.map(p => ({ t: 'box', w: W + .14, h: H + .14, d: .14, at: [p.x, p.y, p.z], rot: [0, p.ry, 0] }));
