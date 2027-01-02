// Snow and burnt land. How this works: index.js. The pieces: tools/forge/make/site_wildcold.py
import * as T from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { TAU, lerp, rng } from '../../lib.js'; import { weld } from '../../quick.js';
const { sin, cos } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), W = 'wildcold/';
const tone = (a, b, k) => '#' + new T.Color(a).lerp(new T.Color(b), Math.min(1, Math.max(0, k))).getHexString();
// What breaks off is a body as big as its box. Of a crown only the middle counts, r wide: nobody is stopped by needles and twigs
const slim = (g, r) => { g.computeBoundingBox = function () { const b = new T.Box3().setFromBufferAttribute(this.attributes.position), c = b.getCenter(V()); b.min.x = Math.max(b.min.x, -r); b.max.x = Math.min(b.max.x, r); b.min.z = Math.max(b.min.z, -r); b.max.z = Math.min(b.max.z, r); this.boundingBox = b; }; return g; };
// A bough of needles: two halves that hang down from its middle rib like a roof, so it is never a flat card. cell: column and row on the sheet of leaves (lands.js)
function boughs() {
  const P = [], N = [], C = [], U = [], c = new T.Color(), s = V(), n = V(), up = V(), q = V();
  return {
    add(o, d, l, w, fold, [cx, cy], col, soft, flip) {
      const u0 = cx / 4 + .004, u1 = u0 + .242, v1 = 1 - cy / 3 - .004, v0 = v1 - 1 / 3 + .008, um = (u0 + u1) / 2; s.crossVectors(d, V(0, 1, 0)).normalize(); up.crossVectors(s, d).normalize(); c.set(col); const e = o.clone().addScaledVector(d, l);
      for (const k of [-1, 1]) { const ue = (k > 0) !== flip ? u1 : u0, a = o.clone().addScaledVector(s, k * w * .5).addScaledVector(up, -fold * .5), b = e.clone().addScaledVector(s, k * w * .5).addScaledVector(up, -fold), R = [[o, um, v0], [a, ue, v0], [b, ue, v1], [o, um, v0], [b, ue, v1], [e, um, v1]]; n.copy(up).addScaledVector(s, k * .6);
        for (const i of k > 0 ? [0, 1, 2, 3, 4, 5] : [0, 2, 1, 3, 5, 4]) { const [p, u, v] = R[i]; P.push(p.x, p.y, p.z); q.copy(p).sub(soft).normalize().addScaledVector(n, .7).normalize(); N.push(q.x, q.y, q.z); U.push(u, v); C.push(c.r, c.g, c.b); } }
    },
    done(g) { const b = new T.BufferGeometry(); for (const [k, l, z] of [['position', P, 3], ['normal', N, 3], ['color', C, 3], ['aCard', U, 2]]) b.setAttribute(k, new T.Float32BufferAttribute(l, z)); const o = P.length ? weld(mergeGeometries([g.index ? g.toNonIndexed() : g, b])) : g; o.computeBoundingSphere(); return o; },
  };
}
const SNOWY = [0, 2];
// Where the twigs of the burnt trees hang: printed by the forge. Pine: [which way, height, length, how steep]; tree: [point, direction, length]
const PINE = [[.64, 2.1, 1.47, -.2], [5.57, 3.5, 1.8, -.16], [7.53, 4.14, 1.46, -.14], [12.72, 5.36, 1.39, -.09], [17.04, 6.54, 1.03, -.05], [19.42, 7.12, 1.07, -.03], [24.48, 8.26, .84, .01], [29.42, 9.39, .63, .06]];
const TREE = [[[.76, 4.01, 1.91], [.48, 1.64, 1.44], 1.67], [[-.17, 3.66, 1.63], [-.81, .92, .87], 1.35], [[.95, 4.96, -1.73], [.63, 1.84, -1.25], 1.55], [[.07, 4.49, -1.58], [-.62, .85, -.9], 1.25], [[-1.59, 5.82, -.2], [-1.29, 1.92, -.09], 1.43], [[-1.02, 5.28, -.51], [-.31, .78, -.96], 1.15], [[1.43, 6.49, 0], [1.06, 1.49, .11], 1.18], [[1.02, 6.08, -.35], [.39, .65, -.73], .95], [[-.53, 7.22, -1.29], [-.36, 1.41, -.82], 1]];

export default (S, t) => {
  const M = (k, n, o) => t.mould(k, W + n, o), BIG = { s: 2 };
  // a shape with a far version: the same kind of thing, its number of the far one first
  const put = (n, group, mat, o = {}) => { S[n] = [group, k => { M(k, n, o); }, ...(mat ? [mat] : [])]; S[n].lo = k => { M(k, n + '_lo', o); }; };
  /* ---------- trees ---------- */
  // cuts: where it breaks. leaves(q, b, y0, y1): what hangs between two heights, on flat cards (q) or as boughs (b)
  const tree = (n, mould, leaves, r, cuts) => {
    const make = (piece, y0, y1) => k => { M(k, piece, BIG); const q = t.cards(), b = boughs(); leaves(q, b, y0, y1); return b.done(q.done(k)); }, E = [-9, ...cuts, 99];
    S[n] = ['card', null, () => make(mould, -9, 99)(t.plainKit())]; S[n].bits = E.slice(1).map((y1, i) => k => slim(make(`${mould}_${i}`, E[i], y1)(k), r));
  };
  tree('snowfir', 'fir', (q, b, y0, y1) => {
    const r = rng(5), NR = [5, 5, 5, 5, 4, 4, 4, 4, 3, 3]; NR.forEach((n, i) => { const f = i / (NR.length - 1), y = lerp(1.75, 9.9, f ** .94), L = lerp(3.55, 1.05, f ** .95), soft = V(0, y - L * .7, 0);
      for (let j = 0; j < n; j++) { const a = (j + i * .41 + r() * .35) / n * TAU, l = L * (.78 + r() * .36), h = y + (r() - .5) * .5, up = lerp(-.40, -.12, f) + (r() - .5) * .2, c = tone('#1b2925', '#3a4d43', r() * .6 + f * .4), e = r() < .5; if (h > y0 && h <= y1) b.add(V(sin(a) * .05, h, cos(a) * .05), V(sin(a) * cos(up), sin(up), cos(a) * cos(up)), l, l * .98, l * lerp(.34, .60, f), SNOWY, c, soft, e); }
      if (i < 9) for (let j = 0; j < 2; j++) { const a = (i * .31 + j * .5 + .1) * TAU, h = y + .35, l = L * .55 + .5; if (h > y0 && h <= y1) q.leaf(V(sin(a) * .12, h, cos(a) * .12), V(sin(a) * .62, .78, cos(a) * .62), l, l * .9, 'snowy', tone('#17231f', '#2c3d34', f), soft, r() * 1.2 - .6); } });
    if (y1 > 11) for (const a of [0, 1.57]) q.leaf(V(0, 10.1, 0), V(.02, 1, 0).normalize(), 1.62, .8, 'snowy', '#3a4d43', V(0, 9, 0), a);
  }, .32, [.78, 4.6]);
  tree('charpine', 'charpine', (q, b, y0, y1) => PINE.forEach(([a, y, l, up], i) => { if (y > y0 && y <= y1) { const d = V(sin(a), up * .8, cos(a)).normalize(); q.leaf(V(sin(a) * l * .2, y, cos(a) * l * .2), d, l * 1.15, l * .9, 'twigs', '#332e2b', V(0, y - 2, 0), i * 1.3, i % 2); } }), .26, [.85, 5]);
  tree('chartree', 'chartree', (q, b, y0, y1) => TREE.forEach(([p, d, l], i) => { const y = [2.7, 2.7, 3.5, 3.5, 4.3, 4.3, 5.3, 5.3, 6.1][i]; if (y > y0 && y <= y1) { const e = V(...d).normalize(); q.leaf(V(...p).addScaledVector(e, -l * .25), e, l, l * .9, 'twigs', '#332e2b', V(0, p[1] - 2, 0), i * 1.1, i % 2); } }), .34, [.9, 3.15]);
  // the pine of the older roads
  const needles = (k, y0, y1) => { const P = [], N = [], X = [], r = rng(61), rows = [8, 7, 7, 6, 5, 4, 3]; rows.forEach((n, i) => { const f = i / 6, y = 1.05 + f * 4.3, L = lerp(1.66, .46, f ** .9); for (let j = 0; j < n; j++) { const a = (j + r() * .5) / n * TAU + i * 1.1, l = L * (.82 + r() * .3), w = l * lerp(.48, .60, f), c = cos(a), z = sin(a), Y = y + (r() - .3) * .34 * (1 - f * .6), up = lerp(-.40, -.95, f) + (r() - .5) * .14; if (Y <= y0 || Y > y1) continue;
      const A = [0, Y, 0], E = [c * l, Y + up * l, z * l]; for (const u of [-1, 1]) { const D = [c * l * .52 - z * u * w, Y + up * l * .52 - w * .46, z * l * .52 + c * u * w], U = [[0, 0], [u, .52], [0, 1]], T3 = [A, D, E]; for (const e of u > 0 ? [0, 1, 2] : [0, 2, 1]) { P.push(...T3[e]); X.push(...U[e]); N.push(c * .35 - z * u * .3, .88, z * .35 + c * u * .3); } } } });
    if (y1 > 6) for (const a of [0, 2.1, 4.2]) { const c = cos(a) * .17, z = sin(a) * .17; for (const e of [[0, 5.0, 0, 0, 0], [c, 5.28, z, 1, .52], [0, 5.72, 0, 0, 1]]) { P.push(e[0], e[1], e[2]); X.push(e[3], e[4]); N.push(c * 3, .8, z * 3); } }
    const g = new T.BufferGeometry(); for (const [n, l, z] of [['position', P, 3], ['normal', N, 3], ['tx', X, 2]]) g.setAttribute(n, new T.Float32BufferAttribute(l, z)); k.as('fir', .66).add(g, p => tone('#1f3029', '#3f5748', p.y / 5.5)); };
  const pine = (n, y0, y1) => k => { M(k, n); if (y1 > 1) needles(k, y0, y1); return k; }, cutPine = [-9, .5, 2.3, 99];
  S.pine = ['solid', k => { pine('pine', -9, 99)(k); }, 'fir']; S.pine.lo = k => { M(k, 'pine_0'); const P = []; for (const [y, r, h] of [[.75, 1.45, 2.3], [2.3, 1.05, 2.0], [3.8, .62, 1.9]]) for (let j = 0; j < 6; j++) { const p = a => [cos(a) * r, y - .12 * (j % 2), sin(a) * r]; P.push(0, y + h, 0, ...p((j + 1) / 6 * TAU), ...p(j / 6 * TAU)); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); k.as('plain').add(g, (p, n) => tone('#2a3c34', '#b9c6cf', .1 + n.y * .5 + .25 * Math.sin(p.x * 5 + p.y * 3))); };
  S.pine.bits = [0, 1, 2].map(i => k => slim((pine(`pine_${i}`, cutPine[i], cutPine[i + 1])(k)).geo(), .3));
  put('deadpine', 'solid'); S.deadpine.bits = [0, 1, 2].map(i => k => { M(k, 'deadpine_' + i); return slim(k.geo(), .24); });
  S.deadtwigs = ['card', null, () => { const q = t.cards(), r = rng(14); [[1.15, 1.25, 0, .10], [1.0, 1.15, .9, .30], [.95, 1.1, 2.0, .34], [.72, 1.0, 2.9, .75]].forEach(([h, w, a, lean], i) => q.leaf(V(sin(a) * .18, -.07, cos(a) * .18), V(sin(a + .5) * lean, 1, cos(a + .5) * lean).normalize(), h, w, 'twigs', tone('#1c1917', '#4d463f', r()), V(0, -2.5, 0), a, i % 2)); return q.done(); }];
  /* ---------- what is hard ---------- */
  put('snowrock', 'solid'); put('bricks', 'solid'); put('rail', 'solid'); put('charlog', 'log', 'solid'); put('smokestump', 'log', 'solid'); put('ashheap', 'log', 'solid');      // 'log': made like all that is solid, but placed as it was before, steep ground or not
  /* ---------- what breaks ---------- */
  put('stake', 'small'); S.stake.bits = [0, 1, 2].map(i => k => { M(k, 'stake_' + i); });
  put('fence', 'solid'); S.fence.bits = [0, 1, 2, 3, 4, 5].map(i => k => { M(k, 'fence_' + i); });
};
export const hit = {
  snowfir: { gives: { k: 'steel', F: 2.6e5, kg: 190, snd: 'snap' }, solid: [[{ cyl: [.25, 6], y: 3 }]] },
  charpine: { gives: { k: 'steel', F: 1.3e5, kg: 100, snd: 'snap' }, solid: [[{ cyl: [.2, 6], y: 3 }]] },
  chartree: { gives: { k: 'steel', F: 1.5e5, kg: 110, snd: 'snap' }, solid: [[{ cyl: [.22, 6], y: 3 }]] },
  pine: { gives: { k: 'steel', F: 3e5, kg: 210, snd: 'snap' }, solid: [[{ cyl: [.25, 5], y: 2.5 }]] },
  deadpine: { gives: { k: 'post', F: 1.6e5, kg: 75, snd: 'snap' }, solid: [[{ cyl: [.18, 5], y: 2.5 }]] },
  stake: { gives: { k: 'post', F: 1400, kg: 2.4, snd: 'snap' }, solid: [[{ box: [.09, 2.4, .09], y: 1.15 }]] },
  fence: { gives: { k: 'post', F: 5.5e4, kg: 60, snd: 'crate_break' }, solid: [[{ box: [4.1, 1.6, .16], y: .9 }]] },
  snowrock: { solid: [[{ ball: 1.02, y: .02 }, { box: [2.0, 1.1, 1.5], y: .35 }]] },
  bricks: { solid: [[{ box: [1.5, 2.6, .44], x: -.75, y: 1.2, z: -.42 }, { box: [1.55, 1.3, .44], x: .76, y: .45, z: -.42 }, { box: [.44, 1.1, 1.5], x: -1.28, y: .35, z: .5 }]] },
  charlog: { solid: [[{ box: [4.5, .6, .46], y: .19 }]] },
  smokestump: { solid: [[{ cyl: [.38, .8], y: .22 }]] },
  ashheap: { soft: { r: .9, h: .2, drag: 25, puff: '#8f8a84' } },
  deadtwigs: { soft: { r: .6, h: 1.1, drag: 18, snd: 'snap', puff: '#4b453f' } },
};
