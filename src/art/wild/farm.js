// Orchard and solar field. How this works: index.js. Everything of wood and iron: tools/forge/make/site_wildfarm.py
import * as T from 'three';
const { sin, cos, PI, atan2, hypot, round } = Math, TAU = PI * 2, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
// where leaves sit on the boughs: number of the bough, place, direction. Printed by the forge (ANCH=file)
const ON = {
  fruit: [[0, .85, 2.64, .6, .5, .85, .14], [0, .27, 1.93, .4, -.12, .71, .7], [0, .23, 2.25, .65, -.11, .78, .61], [0, .74, 2.42, .37, .6, .73, -.33], [0, .95, 2.79, .25, .48, .84, -.26], [1, .74, 2.89, -.51, .43, .9, -.01], [1, .28, 2.32, -.56, -.19, .81, -.56], [1, .2, 2.69, -.79, -.18, .84, -.51], [1, .81, 2.86, -.34, .63, .64, .44], [1, 1.03, 3.08, -.18, .65, .61, .46], [2, -.4, 2.49, -.99, -.19, .83, -.52], [2, -.07, 2.31, -.93, .52, .57, -.64], [2, .14, 2.51, -1.18, .54, .52, -.66], [2, -.33, 1.89, -.33, -.72, .69, -.01], [2, -.59, 2.15, -.33, -.69, .72, -.01], [3, -.62, 3.09, -.11, -.29, .96, -.02], [3, -.58, 3.11, .1, -.16, .83, .53], [3, -.64, 3.55, .31, -.13, .89, .43], [3, -.33, 2.3, -.21, -.23, .78, -.59], [3, -.39, 2.55, -.38, -.22, .81, -.55], [4, -.13, 2.76, .87, -.07, .89, .44], [4, -.33, 2.06, .22, -.65, .76, .03], [4, -.64, 2.55, .23, -.53, .85, .03], [4, .11, 2.46, .72, .56, .69, .46], [4, .29, 2.83, .87, .43, .83, .35]],
  fruit2: [[0, .34, 2.23, 1.05, .67, .66, .33], [0, -.3, 1.63, .59, -.68, .43, .6], [0, -.56, 1.74, .83, -.71, .32, .63], [0, .36, 2.11, .82, .86, .51, .03], [0, .78, 2.38, .84, .84, .55, .03], [1, .37, 2.88, -.27, .28, .96, .01], [1, .06, 2.09, -.31, -.12, .63, -.77], [1, .03, 2.25, -.56, -.13, .53, -.84], [1, .39, 2.81, -.08, .4, .69, .6], [1, .52, 2.99, .11, .44, .6, .66], [2, -.55, 2.56, -.88, -.22, .88, -.43], [2, -.15, 2.28, -.76, .65, .6, -.46], [2, .1, 2.55, -.94, .61, .66, -.44], [2, -.57, 1.76, -.31, -.83, .53, -.15], [2, -.94, 1.94, -.38, -.88, .44, -.16], [3, -1.04, 2.13, .42, -.44, .74, .51], [3, -1, 2.26, .6, -.19, .62, .76], [3, -1.08, 2.58, .91, -.17, .7, .69], [3, -.86, 1.84, -.18, -.52, .48, -.71], [3, -1.11, 2.11, -.52, -.5, .54, -.68]],
};
const tone = (a, b, k) => '#' + new T.Color(a).lerp(new T.Color(b), k).getHexString();
const dice = n => { let s = n * 7919 + 13; return () => (s = (s * 16807) % 2147483647) / 2147483647; };

export default (S, t) => {
  const M = (k, ...names) => { for (const n of names) t.mould(k, 'wildfarm/' + n); return k; };
  // what goes round a middle (a stump, a basket) says itself where its picture lies: mould() only knows the longest way through a piece
  const round_ = f => (k, ...names) => { const p = { plain: k.plain, raw(g) { const P = g.attributes.position, A = g.attributes.aS; if (A) for (let i = 0; i < P.count; i += 3) { const kind = Math.floor(A.getZ(i)); let a0 = 0; for (let j = 0; j < 3; j++) { const x = P.getX(i + j), y = P.getY(i + j), z = P.getZ(i + j); let a = atan2(z, x) / TAU; if (!j) a0 = a; a -= round(a - a0); const q = f(kind, a, x, y, z); if (q) { A.setX(i + j, q[0]); A.setY(i + j, q[1]); } } } return k.raw(g); } }; return M(p, ...names); };

  /* ---------- fruit trees: half dead, the last leaves of a late year on them ---------- */
  const crown = (q, name, seed, only, leafy, lo, hi) => { const r = dice(seed), mid = V(0, 1.7, 0); ON[name].forEach(([i, x, y, z, a, b, c], n) => { const r1 = r(), r2 = r(), r3 = r(), r4 = r(); if (only !== null && (only === 0) !== (i === 0)) return; const o = V(x, y, z), d = V(a + r1 - .5, b * .7 + .1, c + r2 - .5).normalize(), leaf = r3 < leafy, s = leaf ? .72 + r4 * .34 : .80 + r4 * .3;
    q.leaf(o.addScaledVector(d, -s * .22), d, s, leaf ? s : s * .8, leaf ? (r1 < .72 ? 'birch' : 'oak') : 'twigs', leaf ? tone(lo, hi, r2 * .8 + (n % 5) * .05) : '#4c3e33', mid, r4 * PI, r1 < .5); }); };
  const APPLES = { fruit: [[1.02, 2.55, .40], [-.74, 2.28, -.30], [.42, 1.98, .50], [-.45, 2.28, .36]], fruit2: [[.62, 2.05, .93]] };
  const tree = (name, seed, leafy, lo, hi, more) => {
    const made = (k, parts, only, apples = []) => { const q = t.cards(); M(k, ...parts.map(p => name + '_' + p)); if (only !== undefined) crown(q, name, seed, only, leafy, lo, hi); for (const i of apples) { const [x, y, z] = APPLES[name][i]; t.mould(k, 'wildfarm/apple', { x, y, z, ry: i, tint: { plain: i % 2 ? '#9a3d22' : '#b8752c' } }); } return q; }, all = APPLES[name].map((_, i) => i), near = all.filter(i => i % 2 === 0), rest = all.filter(i => i % 2);
    S[name] = ['card', null, () => { const k = t.plainKit(), q = made(k, ['lo', 'hi', 'limb'], null, all); if (more) M(k, more); return q.done(k); }];
    S[name].bits = [k => M(k, name + '_lo', name + '_lo_b'), () => { const k = t.plainKit(); return small(made(k, ['hi', 'hi_b'], 1, rest).done(k), .6, .42); }, () => { const k = t.plainKit(), q = made(k, ['limb', 'limb_b'], 0, near); return small(q.done(k), .7, .6); }, ...(more ? [k => M(k, more)] : [])];
    S[name].lo = k => { const q = t.cards(), r = dice(seed + 1), mid = V(0, 1.6, 0); M(k, name + '_far'); for (let i = 0; i < 7; i++) { const a = i * 2.4 + 1, u = i ? .62 : 0, s = 1.25 + r() * .3; q.leaf(V(sin(a) * u * .4, 1.75 + r() * .35, cos(a) * u * .4), V(sin(a) * .8, .75 + r() * .4, cos(a) * .8).normalize(), s, s, r() < leafy + .1 ? 'birch' : 'twigs', r() < leafy + .1 ? tone(lo, hi, r()) : '#4c3e33', mid, r() * PI, i % 2 === 0); } return q.done(k); };
  };
  // leaves and thin twigs give way: what is felled lies on its boughs, not on the corners of its leaves
  const small = (g, k, h) => { g.computeBoundingBox = function () { const b = new T.Box3().setFromBufferAttribute(this.attributes.position), c = b.getCenter(V()), s = b.getSize(V()); s.x *= k; s.z *= k; const y0 = b.min.y; this.boundingBox = new T.Box3(V(c.x - s.x / 2, y0, c.z - s.z / 2), V(c.x + s.x / 2, y0 + s.y * (h + .3), c.z + s.z / 2)); }; return g; };
  tree('fruit', 5, .62, '#3d3a1c', '#85602f', 'prop'); tree('fruit2', 9, .30, '#4e3a20', '#8a5530');

  const onStump = round_((kind, a, x, y, z) => kind === 2 ? [a * 2, y * 1.3] : kind === 15 ? [x / .27, z / .27] : null);
  S.stump = ['solid', k => onStump(k, 'stump')]; S.stump.lo = k => onStump(k, 'stump_lo');

  const woven = round_((kind, a, x, y) => kind === 17 ? [a * 16, y * 28] : null);
  S.basket = ['small', k => woven(k, 'basket')]; S.basket.lo = k => woven(k, 'basket_lo'); S.basket.bits = ['basket_a', 'basket_b', 'fruits_a', 'fruits_b', 'fruits_c'].map(n => k => woven(k, n));

  S.ladder = ['solid', k => M(k, 'ladder_up', 'ladder_l', 'ladder_r', 'ladder_s', 'ladder_leg')]; S.ladder.lo = k => M(k, 'ladder_lo');
  S.ladder.bits = [k => M(k, 'ladder_up', 'ladder_up_b'), k => M(k, 'ladder_l', 'ladder_l_b'), k => M(k, 'ladder_r', 'ladder_r_b'), k => M(k, 'ladder_s'), k => M(k, 'ladder_leg')];

  /* ---------- reeds ---------- */
  // blades that lean out and hang over, two or three with a brown head. n: blades, wide: how many times as wide, so that fewer look like as many
  const reeds = (k, n, wide, heads, sides) => {
    const r = dice(31), P = [], X = [], N = [], H = []; for (let i = 0; i < n; i++) { const a = i * 2.4 + r() * .8, d = Math.sqrt(r()) * .26, h = .95 + r() * .95, ln = h * (.14 + .5 * r() ** 1.5), b = a + (r() - .5), dx = cos(b), dz = sin(b), w = (.016 + r() * .012) * wide, e = r() * PI, px = cos(e) * w, pz = sin(e) * w, x = cos(a) * d, z = sin(a) * d, m = [x + dx * ln * .25, h * .62, z + dz * ln * .25], top = [x + dx * ln, h * (1 - .2 * ln / h), z + dz * ln];
      const q = [[x - px, -.06, z - pz, -1, 0], [x + px, -.06, z + pz, 1, 0], [m[0] + px, m[1], m[2] + pz, 1, .6], [m[0] - px, m[1], m[2] - pz, -1, .6], [...top, 0, 1]]; for (const j of [0, 1, 2, 0, 2, 3, 3, 2, 4]) { P.push(q[j][0], q[j][1], q[j][2]); X.push(q[j][3], q[j][4]); N.push(dx * .4, .9, dz * .4); H.push(.15 + r() * 0 + (i % 4) * .16); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('tx', new T.Float32BufferAttribute(X, 2)); let c = 0; k.as('grass').add(g, p => t.mixc('#3c4020', '#b3a564', p.y * .42 + H[c++]));
    for (let i = 0; i < heads; i++) { const a = i * 2.1 + .6, x = cos(a) * .13, z = sin(a) * .13, h = 1.38 + .24 * i, l = .10 - i * .08, u = V(x + l * .6, h * .55, z), v = V(x + l, h, z); if (sides > 3) { t.twig(k.as('bark'), V(x, -.05, z), V(x + l * 1.03, h + .30, z), .008, '#8d8450'); } t.tube(k.as('plain'), .017, .021, .19, '#4a2c1a', v.x, v.y, v.z, 0, 0, 0, sides); } return k; };
  S.reeds = ['leaf', k => reeds(k, 13, 1, 2, 5)]; S.reeds.lo = k => reeds(k, 4, 2.2, 1, 3);

  /* ---------- the field of tables ---------- */
  S.panel = ['panel', k => M(k, 'post_a', 'post_b', 'rod_', 'axle', 'table')]; S.panel.lo = k => M(k, 'panel_lo');
  S.panel.bits = [k => M(k, 'post_a'), k => M(k, 'post_b'), k => M(k, 'rod_', 'axle'), k => M(k, 'table_a'), k => M(k, 'table_b'), k => M(k, 'table_c')];
  S.panelfar = ['panel', k => M(k, 'panelfar')]; S.panelfar.lo = k => M(k, 'panel_lo');
  const dusty = { cell: .62, iron: .35 }, D = (k, ...n) => { for (const p of n) t.mould(k, 'wildfarm/' + p, { wear: dusty }); return k; };
  S.deadpanel = ['solid', k => D(k, 'dead_a', 'dead_b', 'dead_x', 'dead_post')]; S.deadpanel.lo = k => D(k, 'dead_lo'); S.deadpanel.bits = [k => D(k, 'dead_a'), k => D(k, 'dead_b', 'dead_x'), k => D(k, 'dead_post')];
  S.wirefence = ['solid', k => M(k, 'fpost_lo', 'fpost_hi', 'fend', 'wires')]; S.wirefence.lo = k => M(k, 'fence_lo'); S.wirefence.bits = [k => M(k, 'fpost_lo', 'fpost_lo_b'), k => M(k, 'fpost_hi', 'fpost_hi_b'), k => M(k, 'wire_a'), k => M(k, 'wire_b')];
  const old = { paint: .30, iron: .35 }, C = (k, ...n) => { for (const p of n) t.mould(k, 'wildfarm/' + p, { wear: old }); return k; };
  S.crate = ['solid', k => C(k, 'cab_base', 'cab_body', 'cab_door_l', 'cab_door_r', 'cab_roof')]; S.crate.lo = k => C(k, 'cab_lo'); S.crate.bits = [k => C(k, 'cab_body', 'cab_in'), k => C(k, 'cab_door_l'), k => C(k, 'cab_door_r'), k => C(k, 'cab_roof'), k => C(k, 'cab_base')];
  S.transformer = ['solid', k => C(k, 'transformer')]; S.transformer.lo = k => C(k, 'transformer_lo');
};

export const hit = {
  fruit: { gives: { k: 'post', F: 1.1e5, kg: 130, snd: 'snap' }, solid: [[{ cyl: [.17, 2.4], y: 1.1 }]] },
  fruit2: { gives: { k: 'post', F: 1.1e5, kg: 130, snd: 'snap' }, solid: [[{ cyl: [.19, 2.3], y: 1.05 }]] },
  stump: { solid: [[{ cyl: [.27, .62], y: .17 }]] },
  basket: { gives: { k: 'board', F: 3e3, kg: 7, snd: 'crate_break' }, solid: [[{ cyl: [.33, .46], y: .23 }]] },
  ladder: { gives: { k: 'board', F: 9e3, kg: 15, snd: 'snap' }, solid: [[{ box: [.56, 2.8, .72], y: 1.4, z: -.12 }]] },
  reeds: { soft: { r: .4, h: 1.6, drag: 22 } },
  panel: { gives: { k: 'steel', F: 1.4e5, kg: 70, snd: 'crash_big' }, solid: [[{ box: [.20, 2.05, 5.0], y: 1.0 }]] },      // the two posts and the rod between them
  panelfar: { soft: { r: 1, h: 2.2, drag: 1500, snd: 'crash_small', lean: .42 } },      // thousands: one that is driven into is pushed askew. lean: how far, for mods/trample.js
  deadpanel: { gives: { k: 'tin', F: 6e4, kg: 48, snd: 'glass_break' }, solid: [[{ box: [2.9, .55, 1.0], y: .28 }]] },
  wirefence: { gives: { k: 'post', F: 4e4, kg: 14, snd: 'snap' } },
  crate: { gives: { k: 'box', F: 1.1e5, kg: 55, snd: 'crash_small' }, solid: [[{ box: [.76, 1.05, .56], y: .5 }]] },
  transformer: { solid: [[{ box: [1.7, 1.45, 1.30], y: .72 }, { box: [1.3, .4, .6], y: 1.62 }]] },
};
