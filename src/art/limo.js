// The long black one out of the show pit: whole, in two halves, and what it has inside (mods/limo.js). The car itself is drawn in cars.js like every other
import * as T from 'three';
import { kit, group, lerp, PI, TAU } from '../lib.js';
import { CARS } from '../cardata.js';
import { carArt, partArt, girth } from './cars.js';
import { C, worn, hazard, text, cell, quad, sheetMesh } from './robots.js';
import { fire } from './rocket.js';

/* the pit: hole 2 * w by 2 * l, its two lids at -lid, the floor of the shaft at -d. deck: how far the slab reaches */
export const PIT = { w: 1.9, l: 4.75, lid: 1, d: 3.25, deck: 24, need: 5, step: { x: 3.0, z: 1.1 } };
/* the missile: half its thickness, its length, how high it lies in the car, how far behind the middle it is hinged. gap: how far each half moves */
export const SHOW = { r: .33, len: 4.3, y: .84, hinge: 1.65, gap: 2.45 };
const STEEL = '#8b8c86', DARK = '#2f3033', RAIL = worn('#6f7277', .3, 2);

/* ---------- a whole one with its parts in, for looking at only. parts: [[slot, kind]], paint ---------- */
export const usual = () => { const c = CARS.limo, l = []; for (const s in c.slots) { const S = c.slots[s], k = s === 'engine' ? c.engine.stock : s === 'battery' ? c.stockBattery : s === 'gearbox' ? c.box : s.startsWith('wheel') ? c.wheel : S.fits; if (partArt[k]) l.push([s, k]); } return l; };
export function whole(parts = usual(), paint = CARS.limo.paint) {
  const c = CARS.limo, g = group(carArt.limo({ state: { paint } }));
  for (const [s, k] of parts) { const S = c.slots[s], f = partArt[k]; if (!S || !f) continue; const side = /R$/.test(s) ? -1 : 1, m = f({ body: 'limo', slot: s, size: S.size, side, paint, state: { paint } }); if (!m) continue; const o = group(m); o.position.set(...S.at); o.rotation.set(...S.rot); if (s.startsWith('wheel') && side < 0) o.rotation.y += PI; g.add(o); }
  g.traverse(o => { if (o.name.startsWith?.('glow') || o.name === 'gaiter') o.visible = false; }); return g;
}
/* ---------- sawn through at z: [what is in front of it, what is behind it] ---------- */
export function cut(g, z0) {
  const out = [new T.Group(), new T.Group()], inv = new T.Matrix4(); g.updateMatrixWorld(true); inv.copy(g.matrixWorld).invert();
  g.traverse(m => {
    if (!m.isMesh) return; for (let o = m; o && o !== g; o = o.parent) if (!o.visible) return; const q = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone(); q.applyMatrix4(new T.Matrix4().multiplyMatrices(inv, m.matrixWorld)); if (inv.determinant() * m.matrixWorld.determinant() < 0) return;
    const A = Object.entries(q.attributes).map(([k, a]) => [k, a.itemSize, a.array]), P = q.attributes.position.array, n = P.length / 9, L = [A.map(() => []), A.map(() => [])];
    const put = (s, V3) => { for (const [i, j, k] of V3) A.forEach(([, w, a], h) => { const D = L[s][h]; for (let x = 0; x < w; x++) D.push(k ? lerp(a[i * w + x], a[j * w + x], k) : a[i * w + x]); }); };
    for (let t = 0; t < n; t++) {
      const I = [t * 3, t * 3 + 1, t * 3 + 2], d = I.map(i => P[i * 3 + 2] - z0); if (d.every(x => x >= 0)) { put(0, I.map(i => [i, i, 0])); continue; } if (d.every(x => x <= 0)) { put(1, I.map(i => [i, i, 0])); continue; }
      for (const s of [0, 1]) { const sg = s ? -1 : 1, poly = []; for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, x = d[a] * sg, y = d[b] * sg; if (x >= 0) poly.push([I[a], I[a], 0]); if (x > 0 && y < 0 || x < 0 && y > 0) poly.push([I[a], I[b], x / (x - y)]); } for (let a = 1; a + 1 < poly.length; a++) put(s, [poly[0], poly[a], poly[a + 1]]); }
    }
    for (const s of [0, 1]) { if (!L[s][0].length) continue; const G2 = new T.BufferGeometry(); A.forEach(([k, w], h) => G2.setAttribute(k, new T.BufferAttribute(new Float32Array(L[s][h]), w))); const o = new T.Mesh(G2, m.material); o.castShadow = m.castShadow; o.receiveShadow = m.receiveShadow; o.renderOrder = m.renderOrder; out[s].add(o); }
  }); return out;
}
/* ---------- what stands in its nose-up way out: origin at the tail, nose to +y ---------- */
export function missile() {
  const { r, len } = SHOW, m = kit(), c = '#e4ddca', red = '#a83224'; m.lathe([[r * .84, .17], [r * .5, .17], [r * .42, .10], [r * .72, -.04], [r * .68, -.04], [r * .36, .10], [.001, .12]], '#5e6064', 0, 0, 0, 0, 0, 0, 22);
  const f = [0, 1, 2, 3].map(i => { const o = kit(); o.slab([[r * .9, .24], [r * 1.7, .08], [r * 1.7, .44], [r * .95, 1.05]], .03, i % 2 ? red : '#26272a', 0, 0, 0, .006); const e = o.mesh('enamel'); e.rotation.y = PI / 4 + i * PI / 2; return e; });
  for (const y of [.34, len * .36, len * .60]) m.torus(r + .004, .008, STEEL, 0, y, 0, PI / 2, 0, 0, 26);
  const body = kit(); body.lathe([[r * .86, .16], [r, .30], [r, len * .36], [r, len * .60], [r, len * .64], [r * .97, len * .70], [r * .80, len * .82], [r * .5, len * .93], [r * .2, len * .985], [.001, len]], p => p.y > len * .69 ? red : p.y > len * .61 && p.y < len * .66 ? '#26272a' : c, 0, 0, 0, 0, 0, 0, 26);
  const word = sheetMesh([0, PI].map(a => quad(text('FOR SHOW', '#e4ddca', '#a83224', 512, 96), 1.5, .28, Math.sin(a) * (r + .006), len * .47, Math.cos(a) * (r + .006), 0, a, PI / 2))), g = group(body.mesh('enamel'), m.mesh('metal'), ...f, word), F = fire(r * .8, 0); F.rotation.x = PI; F.position.y = -.02; g.add(F); g.userData.fire = F; return g;
}
/* ---------- both halves on their rails with the launcher between them. pose(open 0..1, up 0..1, gone) ---------- */
export function halves(parts, paint) {
  const z0 = CARS.limo.seam, c = CARS.limo, [front, back] = cut(whole(parts, paint), z0), g = group(front, back), D = SHOW;
  const wall = dir => { const l = girth('limo', z0), s = new T.Shape([...l.map(p => new T.Vector2(p[0] - .02, p[1])), ...[...l].reverse().map(p => new T.Vector2(-p[0] + .02, p[1]))]), h = new T.Path(); h.absarc(0, D.y, D.r + .09, 0, TAU, true); s.holes.push(h); const k = kit(), geo = new T.ExtrudeGeometry(s, { depth: .05, bevelEnabled: false, curveSegments: 20 }); k.add(geo, worn('#54575c', .3, 2), 0, 0, dir > 0 ? .004 : -.054); const f = dir > 0 ? -.008 : .008;
    k.torus(D.r + .10, .028, '#b8922f', 0, D.y, f, 0, 0, 0, 30); for (let i = 0; i < 12; i++) { const a = i * TAU / 12; k.cyl(.013, .013, .02, STEEL, Math.cos(a) * (D.r + .16), D.y + Math.sin(a) * (D.r + .16), f, PI / 2, 0, 0, 6); } for (const x of [-1, 1]) { k.box(.05, .5, .03, DARK, x * .72, .72, f); k.tube([[x * .5, 1.3, f], [x * .62, 1.1, f * 5], [x * .66, .7, f * 5], [x * .60, .42, f]], .014, x > 0 ? '#a83224' : '#26272a', 12, 6); } return k.mesh('metal'); };
  const beams = (x, dir) => { const k = kit(); for (const s of [-1, 1]) { k.box(.09, .13, D.gap + .5, RAIL, s * x, .40, -dir * (D.gap + .5) / 2 + dir * .25); k.box(.04, .02, D.gap, '#b9b5aa', s * x, .475, -dir * D.gap / 2); } return k.mesh('metal'); };
  const F = wall(1), B = wall(-1), rf = beams(.50, 1), rb = beams(.62, -1); F.position.z = B.position.z = rf.position.z = rb.position.z = z0; front.add(F, rf); back.add(B, rb);
  // the launcher: a bed on the rails, a cradle that tips up round the hinge, two pistons
  const bed = kit(); bed.box(1.36, .12, 2.6, DARK, 0, .29, -.25).box(1.0, .10, .34, '#b8922f', 0, .40, -D.hinge + .1); for (const s of [-1, 1]) bed.box(.10, .34, .26, RAIL, s * .46, .50, -D.hinge).cyl(.07, .07, .12, STEEL, s * .46, .60, -D.hinge, 0, 0, PI / 2, 12).box(.16, .10, .22, '#b8922f', s * .40, .38, .62).box(.1, .3, .1, DARK, s * .58, .15, -1.3).box(.34, .05, .34, STEEL, s * .58, .025, -1.3); const base = bed.mesh('metal'); base.position.z = z0;
  const arm = new T.Group(), ak = kit(); for (const s of [-1, 1]) ak.box(.07, .10, 2.7, '#b8922f', s * .30, -.10, 1.1); for (const z of [-.1, .9, 1.9]) { ak.box(.66, .07, .09, RAIL, 0, -.12, z); ak.torus(D.r + .02, .022, DARK, 0, D.y - .60, z, 0, 0, 0, 24); } const M = missile(); M.rotation.x = PI / 2; M.position.set(0, D.y - .60, -.45); arm.add(ak.mesh('metal'), M); arm.position.set(0, .60, z0 - D.hinge);
  const piston = [-1, 1].map(s => { const a = kit().cyl(.055, .055, 1, DARK, 0, .5, 0, 0, 0, 0, 12).mesh('metal'), b = kit().cyl(.034, .034, 1, '#d9d9d4', 0, .5, 0, 0, 0, 0, 10).mesh('metal'); g.add(a, b); return { a, b, s }; }), foot = new T.Vector3(), top = new T.Vector3(), d = new T.Vector3(), UP = new T.Vector3(0, 1, 0);
  g.add(base, arm); base.visible = arm.visible = false;
  const pose = (o, u, gone) => { front.position.z = o * D.gap; back.position.z = -o * D.gap; base.visible = arm.visible = o > .01; M.visible = !gone; arm.rotation.x = -u * PI * .485; for (const { a, b, s } of piston) { a.visible = b.visible = o > .01; foot.set(s * .40, .42, z0 + .62); top.set(s * .30, -.12, 1.35).applyEuler(arm.rotation).add(arm.position); d.copy(top).sub(foot); const l = d.length(); d.divideScalar(l); a.position.copy(foot); b.position.copy(foot); a.quaternion.setFromUnitVectors(UP, d); b.quaternion.copy(a.quaternion); a.scale.y = Math.min(.62, l * .9); b.scale.y = l; } };
  pose(0, 0, false); g.userData = { pose, arm, missile: M, front, back }; return g;
}

/* ---------- the pit: a board that changes its mind, five lamps, two lids that fall open ---------- */
const words = (l, bg, fg) => cell('show|' + l.join('|'), 1024, 288, (x, w, h) => { x.fillStyle = bg; x.fillRect(0, 0, w, h); x.strokeStyle = fg; x.lineWidth = 9; x.strokeRect(14, 14, w - 28, h - 28); x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle'; l.forEach((t, i) => { x.font = `900 ${l.length > 1 ? 92 : 190}px "Arial Narrow", "Helvetica Neue", Arial, sans-serif`; x.fillText(t, w / 2, h * (i + 1) / (l.length + 1) + (l.length > 1 ? (i ? 16 : -8) : 10), w - 70); }); });
export function showpit() {
  const g = new T.Group(), { w, l, lid } = PIT, lids = [-1, 1].map(s => { const k = kit(), e = kit(), W = w - .04; k.box(W, .10, l * 2 - .08, worn('#6b6d6c', .8, 2), -s * W / 2, -.05, 0); for (let i = 0; i < 8; i++) k.box(W - .2, .014, .06, '#8b877c', -s * W / 2, .004, -l + .7 + i * (l * 2 - 1.4) / 7); for (let i = 0; i < 4; i++) k.box(W - .1, .12, .12, DARK, -s * W / 2, -.15, -l + 1 + i * (l * 2 - 2) / 3); e.box(.16, .012, l * 2 - .1, hazard(), -s * (W - .08), .006, 0); const o = group(k.mesh('metal'), e.mesh('enamel')); o.position.set(s * (w - .02), -lid, 0); g.add(o); return o; });
  const face = (lines, bg, fg) => sheetMesh([0, PI].map(a => quad(words(lines, bg, fg), 5.6, 1.575, 0, 0, a ? -.121 : .121, 0, a, 0))), A = face(['FOR SHOW'], '#d9cba2', '#8e2c20'), B = face(['NOTHING INTERESTING.', 'JUST A REGULAR SHOW.'], '#17181a', '#f0dfa8'), frame = kit(); frame.box(5.9, 1.85, .22, '#3b3a38', 0, 0, 0).box(5.9, .36, .22, '#2b2a29', 0, -1.12, 0); const board = group(frame.mesh('enamel'), A, B); B.visible = false; board.position.set(-6.2, 4.9, 6.4); g.add(board);
  const bulb = c => { const m = kit(); for (const z of [-.12, .12]) m.ball(.085, c, 0, 0, z, [1, 1, .5], 12); return m; }, bulbs = Array.from({ length: PIT.need }, (_, i) => { const on = bulb('#ffd27a').mesh('glow', false), off = bulb('#4a4238').mesh('enamel', false), o = group(on, off); on.visible = false; o.position.set((i - (PIT.need - 1) / 2) * .8, -1.12, 0); board.add(o); return { on, off }; });
  g.userData = { lids, A, B, bulbs }; return g;
}
/* the platform: origin at the top of its plate. It carries one to look at until the real one takes its place */
export function showlift() {
  const k = kit(), e = kit(), w = PIT.w - .3, l = PIT.l - .25, c = worn('#6e6a60', .8, 2); k.box(w * 2, .10, l * 2, c, 0, -.05, 0).box(w * 2 - .3, .16, l * 2 - .3, DARK, 0, -.17, 0); for (let i = 0; i < 11; i++) k.box(w * 2 - .4, .010, .05, '#8b877c', 0, .003, -l + .5 + i * (l * 2 - 1) / 10); for (const s of [-1, 1]) { e.box(w * 2, .012, .2, hazard(), 0, .006, s * (l - .1)); e.box(.2, .012, l * 2 - .4, hazard(), s * (w - .1), .006, 0); }
  const legs = [-1, 1].flatMap(s => [-1, 1].map(z => { const a = kit().cyl(.13, .13, 1, '#d4d4cf', 0, -.5, 0, 0, 0, 0, 16).cyl(.17, .17, .05, '#b8922f', 0, -.03, 0, 0, 0, 0, 16).mesh('metal'); a.position.set(s * .8, -.24, z * 3.1); return a; })), g = group(k.mesh('metal'), e.mesh('enamel'), ...legs); g.userData = { legs }; return g;
}
