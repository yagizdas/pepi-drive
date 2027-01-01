// Helpers for buildings whose skeleton (solids, dice, furniture) and looks are in files of their own: filling.js, workshop.js. They draw nothing themselves, except what has fallen in.
import { PI } from '../lib.js'; import { F } from './buildings.js'; import { dim } from './homes.js';
export function bones(b) {
  // a solid as the drawing files get it: { fr: its number, w, h, d, x, y (its foot), z, ry, k, c }. What is drawn with that fr leaves with it
  const note = (s, fr) => ({ fr, w: s.w, h: s.h, d: s.d, x: s.p[0], y: s.p[1] - s.h / 2, z: s.p[2], ry: 2 * Math.atan2(s.q[1], s.q[3]), k: s.k, c: s.c });
  const put = (w, h, d, x, y, z, o) => { const fr = b.solids.length; b.solid(w, h, d, x, y, z, o); return note(b.solids[fr], fr); }, all = n => b.solids.slice(n).map((s, i) => note(s, n + i));
  // f() with its solids and its dice, but without anything to see: what it makes is drawn somewhere else
  const quiet = f => { const was = Object.fromEntries(Object.entries(b.kits).map(([k, l]) => [k, l.length])), l = [b.big, b.signs, b.bands], n = l.map(q => q.length), s = b.solids.length; f(); for (const k in b.kits) if (was[k]) b.kits[k].length = was[k]; else delete b.kits[k]; l.forEach((q, i) => { q.length = n[i]; }); return all(s); };
  return { put, quiet, walls: f => { const n = b.solids.length; f(); return all(n).filter(s => s.d <= .21); }, roof, unlit };
  // a flat roof of separate plates, so that some of them can lie on the floor (homes.js has the same with plain boxes)
  function roof(P, c, gone) {
    const { W, D, H, zc } = P, n = Math.max(2, Math.round(W / 2.3)), s = W / n, fell = b.ctx.sit === 'fallen', hole = []; P.plates = []; P.rims = []; for (let i = 0; i < n; i++) {
      const X = -W / 2 + s * (i + .5), k = (i + .5) / n; if (fell && k > gone[0] && k < gone[1]) { hole.push(X); continue; } P.plates.push(put(s - .008, .18, D + .5, X, F + H, zc, { c: dim(c, .92 + .14 * b.r()), k: 'deck' })); }
    for (const e of [-1, 1]) P.rims.push(put(W + .1, .2, .12, 0, F + H + .18, zc + e * (D / 2 + .2), { c: dim(c, .75), k: 'board' })); P.hole = { at: hole, w: s };
    hole.forEach((X, i) => { const up = i % 2 ? 1 : -1, L = D * .56; b.block(s - .1, .16, L, dim(c, .85), X, F + H * .42, zc - D * .19, { rx: up * (.42 + .1 * b.r()), rz: b.jit(.08), k: 'deck', big: true, surf: 'sheet', wear: .6 }); b.block(s - .2, .14, D * .34, dim(c, .8), X + b.jit(.2), F + .06, zc + D * .28, { rx: b.jit(.12), ry: b.jit(.3), k: 'box', surf: 'sheet', wear: .7 }); b.opens.push([...b.spot(X, F + H, zc).p, 5]); for (let j = 0; j < 7; j++) b.box(.1 + b.r() * .35, .03 + b.r() * .06, .1 + b.r() * .6, j % 3 ? '#8d8371' : '#8d6440', X + b.jit(s * .5), F + .01, zc + b.jit(D * .4), { ry: b.r() * 3, rx: b.jit(.2), m: 'in', surf: j % 3 ? 'plaster' : 'wood' }); for (const e of [-1, 1]) b.beam([X + e * .5, F + .1, zc + b.jit(1)], [X + e * (.2 + b.r()), F + H * .9, zc + b.jit(1.6)], .09, '#8d6440', { solid: true, k: 'post', surf: 'wood' }); });
  }
  // where the roof is gone no lamp hangs. At the end: everything else counts them
  function unlit(P) {
    if (!P.hole.at.length) return; const out = (x, y, z) => y > F + P.H - .5 && y < F + P.H + .1 && z < P.zf && z > P.zb && P.hole.at.some(X => Math.abs(x - X) < P.hole.w / 2 + .3);
    b.models = b.models.filter(m => m.name !== 'mounted_fluorescent_lights' || !m.in || !out(...m.m.elements.slice(12, 15))); for (const l of b.lamps) if (out(...l.p)) Object.assign(l, { bulb: 0, mode: 'off', power: 0 });
  }
}
