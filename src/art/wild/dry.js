// Scrub and canyon. How this works: index.js. The pieces come from tools/forge/make/site_wilddry.py
import * as T from 'three'; import { AS } from '../cladding.js'; import { pieces } from '../moulds.js'; import { TAU, clamp, rng } from '../../lib.js';
const { sin, cos } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), dir = (a, up) => V(sin(a) * cos(up), sin(up), cos(a) * cos(up)), tone = (a, b, k) => '#' + new T.Color(a).lerp(new T.Color(b), clamp(k)).getHexString();
// A cactus knows where its ribs run: a second piece of the same corners says it (rib / 10, metres along it). far: no ribs, their middle shade. The foot is cork
function ribbed(k, name, far) {
  const l = pieces('wilddry/' + name), at = far ? null : pieces(`wilddry/${name}_uv`)[0];
  for (const g of l) { const green = g.tint === 'cactus', n = g.I.length, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n * 3); if (green && at && at.I.length !== n) throw new Error('ribs of ' + name);
    for (let i = 0; i < n; i++) { for (let j = 0; j < 3; j++) { const q = g.I[i] * 3 + j; P[i * 3 + j] = g.P[q]; N[i * 3 + j] = g.N[q]; C[i * 3 + j] = g.C[q]; } if (green) { S[i * 3] = at ? at.P[at.I[i] * 3] * 10 : .20; S[i * 3 + 1] = at ? at.P[at.I[i] * 3 + 1] : .3; } S[i * 3 + 2] = AS[g.tint] + .05 + (green ? clamp(1.05 - P[i * 3 + 1] * 1.7) * .85 : 0); }
    const b = new T.BufferGeometry(); for (const [a, v] of [['position', P], ['normal', N], ['color', C], ['aS', S]]) b.setAttribute(a, new T.BufferAttribute(v, 3)); k.raw(b); }
  return k;
}
export default (S, t) => {
  const part = (n, o) => k => { t.mould(k, 'wilddry/' + n, o); }, thing = (n, kind, o) => { S[n] = [kind, part(n, o)]; S[n].lo = part(n + '_lo', o); };
  thing('boulder', 'solid'); thing('slab', 'solid'); thing('redrock', 'solid'); thing('redslab', 'solid'); thing('hoodoo', 'solid', { s: 2 }); thing('redchips', 'small'); S.pebbles = ['small', part('pebbles')];
  thing('dripper', 'small', { wear: { iron: .35, paint: .22 } }); S.dripper.bits = [0, 1].map(i => part('dripper_b' + i, { wear: { iron: .35, paint: .22 } }));
  S.flask = ['solid', k => ribbed(k, 'flask')]; S.flask.lo = k => ribbed(k, 'flask_lo', true); S.flask.bits = [0, 1, 2, 3, 4].map(i => k => ribbed(k, 'flask_b' + i));

  // leaves on cards, standing in rings round the wood: [how many, how steep, how long, how wide, from which height]
  const card = (n, f, lo) => { S[n] = ['card', null, () => f()]; S[n].lo = lo; }, round = (q, r, rings, cell, a, b, soft) => { let i = 0; for (const [n, up, l, w, y] of rings) for (let j = 0; j < n; j++, i++) { const h = i * 2.4 + r() * .7, u = up + (r() - .5) * .35; q.leaf(V(sin(h) * .03, y, cos(h) * .03), dir(h, u), l * (.8 + r() * .4), w * (.85 + r() * .3), cell, tone(a, b, r() * .8 + y), soft, (r() - .5) * 2.2, j % 2 === 0); } };
  // sage: a dome of small leaves. Shingles that look outwards, others that show their edge, a few dry flower stalks
  const dome = (q, r, rows, a, b, soft) => { let i = 0; for (const [n, far, y, up, l, w, turn] of rows) { const a0 = r() * TAU; for (let j = 0; j < n; j++, i++) { const h = a0 + (j + (r() - .5) * .5) / n * TAU; q.leaf(V(sin(h) * far, y, cos(h) * far), dir(h + (r() - .5) * .5, up + (r() - .5) * .3), l * (.85 + r() * .35), w * (.85 + r() * .3), i % 3 ? 'oak' : 'birch', tone(a, b, r() * .55 + y * 1.5), soft, (r() - .5) * turn, j % 2 === 0); } } }, SAGE = ['#595840', '#aba886', V(0, -.12, 0)];
  card('sage', () => { const q = t.cards(), r = rng(31), k = t.plainKit(); t.mould(k, 'wilddry/sagewood'); dome(q, r, [[6, .20, -.03, .95, .34, .36, .7], [5, .06, .03, .25, .40, .34, 2.6], [5, .13, .14, 1.05, .34, .34, .8], [4, .04, .18, .75, .38, .32, 3], [3, .03, .26, 1.3, .34, .32, 1]], ...SAGE); round(q, r, [[3, 1.1, .66, .16, .10]], 'grass', '#857a48', '#a89b62', V(0, -.5, 0)); return q.done(k); },
    () => { const q = t.cards(), r = rng(31); dome(q, r, [[5, .18, -.03, .95, .44, .50, .6], [3, .05, .16, .9, .44, .46, 2], [2, .0, .1, 1.4, .52, .46, 1]], ...SAGE); return q.done(); });
  card('thornbush', () => { const q = t.cards(), r = rng(9), k = t.plainKit(); t.mould(k, 'wilddry/thornwood'); round(q, r, [[5, .38, 1.05, 1.05, -.03], [5, .85, 1.12, 1.0, -.03], [3, 1.25, 1.15, .95, 0]], 'twigs', '#4d3b28', '#937a54', V(0, -.6, 0)); round(q, r, [[3, .35, .42, .36, .22]], 'birch', '#6f6d3c', '#a39a60', V(0, -.4, 0)); for (let i = 0; i < 6; i++) { const a = i * 2.4 + .5, d = dir(a, .5 + (i % 3) * .3); q.leaf(V(d.x * .5, d.y * .55, d.z * .5), dir(a + .5, .9), .34 + r() * .1, .30, 'birch', tone('#6f6d3c', '#a39a60', r()), V(0, -.4, 0), r() * 3); } return q.done(k); },
    () => { const q = t.cards(), r = rng(9); round(q, r, [[4, .45, 1.1, 1.3, -.03], [3, 1.05, 1.15, 1.2, -.03]], 'twigs', '#4d3b28', '#937a54', V(0, -.6, 0)); round(q, r, [[2, .62, .95, .7, .25]], 'birch', '#6f6d3c', '#a39a60', V(0, -.4, 0)); return q.done(); });
  S.drygrass = ['card', null, () => { const q = t.cards(), r = rng(17); [[.70, .80, .10], [.56, .92, .32], [.42, .66, .5]].forEach(([h, w, lean], i) => { const a = i * 1.15 + .3; q.leaf(V(sin(a) * .07 * i, -.06, cos(a) * .07 * i), V(sin(a) * lean, 1, cos(a) * lean).normalize(), h, w, 'grass', tone('#73592f', '#a58a56', .25 + i * .3), V(0, -2.5, 0), a + r() * .4, i === 1); }); return q.done(); }];
  // needle grass: fine and close, its tips hang outwards
  const needles = (n, seed, h, w, a, b) => { S[n] = ['card', null, () => { const q = t.cards(), r = rng(seed); for (let i = 0; i < 4; i++) { const c = i * .8 + r() * .5, l = i ? .18 + r() * .30 : .05, e = i * 2.4; q.leaf(V(sin(e) * .035, -.06, cos(e) * .035), V(sin(e) * l, 1, cos(e) * l).normalize(), h * (1 - i * .11), w * (.85 + r() * .35), 'grass', tone(a, b, .25 + r() * .6), V(0, -2.5, 0), c, i % 2 === 0); } return q.done(); }]; };
  needles('tuft', 11, .66, .40, '#6b5730', '#ab9157'); needles('greytuft', 15, .60, .42, '#4d4f38', '#8f9170');
};
export const hit = {
  flask: { gives: { k: 'steel', F: 5.5e4, kg: 120, snd: 'squish', puff: '#a9c47c' }, solid: [[{ cyl: [.25, 2.95], y: 1.4 }]] },
  dripper: { gives: { k: 'post', F: 2e4, kg: 9, snd: 'clang' }, solid: [[{ box: [.66, .9, .28], x: -.36, y: .45, z: 0 }]] },
  sage: { soft: { r: .45, h: .6, drag: 70, snd: 'swing', puff: '#a9ab86' } },
  thornbush: { soft: { r: .8, h: 1.1, drag: 130, snd: 'snap', puff: '#9a8a62' } },
  drygrass: { soft: { r: .4, h: .55, drag: 6 } }, tuft: { soft: { r: .3, h: .5, drag: 5 } }, greytuft: { soft: { r: .3, h: .45, drag: 5 } },
  boulder: { solid: [[{ box: [1.5, 1.6, 1.3], x: -.1, y: .2, z: 0, ry: .24 }, { box: [.36, 1.1, .9], x: .92, y: .05, z: .26, ry: -.42 }]] },
  slab: { solid: [[{ box: [2.5, .7, 1.7], y: 0, ry: .1 }, { box: [1.75, .26, 1.15], x: .34, y: .42, z: -.1, ry: .3 }]] },
  redrock: { solid: [[{ box: [1.6, 2.7, 1.65], x: -.56, y: .2, z: -.16, ry: .16 }, { box: [1.55, 1.8, 1.8], x: .46, y: -.1, z: .02, ry: -.28 }, { box: [.85, .8, .7], x: 1.28, y: -.12, z: .62, ry: .49 }]] },
  redslab: { solid: [[{ box: [4.1, .7, 2.1], y: -.14 }, { box: [3.2, .34, 1.75], x: .28, y: .35, z: -.1, ry: .12 }, { box: [2.3, .52, 1.3], x: .5, y: .76, z: -.14, ry: .1 }]] },
  hoodoo: { solid: [[{ cyl: [1.75, 5.5], y: 2.1 }, { cyl: [1.25, 4.5], x: .1, y: 6, z: -.3 }, { box: [3.7, 1.5, 3.1], x: .1, y: 8.75, z: -.24, ry: .37 }]] },
};
