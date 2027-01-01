// The cabinet that starts a depot without power (kind 'starter' in mods/haven.js), modelled in tools/forge/make/site_depotprops.py: a door in front, behind it the shelf for a battery, its two leads and the switch.
// userData.lid: the door, a group on its hinge: rotation.y 0 shut, wide open. userData.lamp: its material.color says whether there is power
import * as T from 'three'; import { group } from '../../lib.js'; import { model } from '../moulds.js'; import { cell, quad, sheetMesh } from '../robots.js';
export const CELL = [0, .74, .02];
const Y = '#b28a2e', K = '#211e1b', FONT = 'px "Arial Narrow", "Helvetica Neue", Arial, sans-serif';
// sprayed through a stencil: every letter has its bridge
function stencil(x, s, mid, y, px, fill, back) {
  x.font = `900 ${px}${FONT}`; const wide = [...s].reduce((a, c) => a + x.measureText(c).width + px * .07, 0); if (wide > 468) x.font = `900 ${px *= 468 / wide}${FONT}`; x.textAlign = 'left'; x.textBaseline = 'middle'; const gap = px * .07, w = [...s].map(c => x.measureText(c).width + gap); let at = mid - (w.reduce((a, b) => a + b) - gap) / 2;
  [...s].forEach((c, i) => { x.fillStyle = fill; x.fillText(c, at, y); if (back && !/[ TYI1V]/.test(c)) { x.fillStyle = back; x.fillRect(at + (w[i] - gap) * .5 - px * .03, y - px * .5, px * .06, px); } at += w[i]; });
}
// its plate: what it is, what one has to do, and rust under the screws
const plate = () => cell('starterplate', 512, 340, (x, w, h) => {
  x.fillStyle = Y; x.fillRect(0, 0, w, h); x.fillStyle = K; x.fillRect(0, 238, w, h); stencil(x, 'EMERGENCY', w / 2, 66, 98, K, Y); stencil(x, 'START', w / 2, 174, 112, K, Y); stencil(x, 'CONNECT 12 V BATTERY', w / 2, 290, 43, '#cdb578');
  const r = i => { const v = Math.sin(i * 127.1) * 43758.5; return v - Math.floor(v); }; for (let i = 0; i < 70; i++) { x.globalAlpha = .05 + r(i) * .13; x.fillStyle = r(i + .5) < .6 ? '#4b3a29' : '#e2d6b4'; x.save(); x.translate(r(i + .1) * w, r(i + .2) * h); x.rotate(r(i + .3) * 3); x.fillRect(0, 0, 6 + r(i + .4) * 46, 1 + r(i + .7) * 2); x.restore(); }
  for (const X of [16, w - 16]) for (const t of [16, h - 16]) { x.globalAlpha = .55; x.fillStyle = '#6a3c22'; x.beginPath(); x.ellipse(X, t + 7, 11, 17, 0, 0, 7); x.fill(); x.globalAlpha = 1; x.fillStyle = '#3a352f'; x.beginPath(); x.arc(X, t, 7, 0, 7); x.fill(); x.fillStyle = '#8d8a80'; x.beginPath(); x.arc(X - 1, t - 2, 4, 0, 7); x.fill(); }
});
export function starter() {
  const o = { wear: { steel: .5, bare: .4 } }, lid = model('depotprops/starter_door', o); lid.add(sheetMesh([quad(plate(), .63, .41, .4, .95, .0165)])); lid.position.set(-.4, .18, .225);
  const lamp = new T.Mesh(new T.SphereGeometry(.045, 12, 8), new T.MeshBasicMaterial({ color: '#ff4a30', toneMapped: false })); lamp.position.set(.3, 1.575, .06);
  const g = group(model('depotprops/starter', o), lid, lamp); g.userData = { lamp, lid, wide: -1.9 }; return g;
}
