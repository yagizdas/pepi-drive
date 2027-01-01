// Walls, roofs, steel and the ground of a filling station: how they look (modelled in tools/forge/make/site_fillshell.py). What one bumps into: art/filling.js. No solids and no dice in here.
import * as T from 'three'; import { hash, vnoise, clamp, lerp, PI } from '../../lib.js';
export const SURF = { out: 'plaster', in: 'plaster', floor: 'concrete', wear: .32, wi: .25, wf: .5 };
const H2 = PI / 2, dim = (c, k) => new T.Color(c).multiplyScalar(k), mix = (a, b, k) => new T.Color(a).lerp(new T.Color(b), k), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export function draw(b, P) {
  const { F, H, W, zf, zb, zc, xs, c1, c2 } = P, seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), COOL = new T.Color(1, 1.12, 1.3), GREY = '#8f9189', IRON = '#6f6b62';
  // every piece belongs to a solid s and leaves with it; it is put up in the measures of that solid: x 0 its middle, y 0 its foot, z 0 its middle
  const on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould('fillshell/' + n, x, y, z, { ...o, fr: s.fr });
  canopy(); walls(); roof(); rooms(); tower(); ground(); far();

  /* ---------- the roof over the pumps ---------- */
  function canopy() {
    const edge = { tint: { band: c1, trim: c2 }, wear: .3 }, steel = { tint: { band: c1, trim: c2, steel: GREY }, wear: .42 }, [back, left, front, right] = P.fascia, O = .065, E = 5.125;      // O: how far the painted field stands in front of the middle of its solid, E: where the round corners begin
    const run = (s, n, x0, x1, ry) => on(s, () => b.group(0, 0, 0, ry, () => piece(s, n, (x0 + x1) / 2, 0, O, { ...edge, s: [x1 - x0, 1, 1] })));
    run(front, 'fascia', -E, -1.72, 0); run(front, 'fasciaplain', -1.72, 1.72, 0); run(front, 'fascia', 1.72, E, 0); run(back, 'fascia', -E, E, PI); run(left, 'fascia', -2.525, 2.525, -H2); run(right, 'fascia', -2.525, 2.525, H2);
    for (const [s, k] of [[front, 1], [back, -1]]) on(s, () => { for (const e of [-1, 1]) piece(s, 'fasciacorner', e * E, 0, k * (O - .16), { ...edge, ry: k > 0 ? e > 0 ? 0 : -H2 : e > 0 ? H2 : PI }); });
    P.decks.forEach((s, i) => on(s, () => { const t = .94 + .1 * rnd(i, 1); piece(s, 'deck', 0, 0, 0, { s: [2.598, 1, 1], tint: { ceil: mix(c2, '#ffffff', .3).multiply(COOL).multiplyScalar(t), roof: dim('#c9c6bb', .8 + .25 * rnd(i, 2)) }, wear: { sheet: .08 + .16 * rnd(i, 3), bare: .25 + .3 * rnd(i, 4), steel: .5 } }); for (const q of P.posts) if (Math.abs(q.x - s.x) < 1.3) piece(s, 'beam', q.x - s.x, 0, q.z - s.z, { tint: { steel: mix(c2, '#ffffff', .2) }, wear: .36 }); }));
    P.posts.forEach((s, i) => on(s, () => { piece(s, 'post', 0, 0, 0, steel); if (!i) piece(s, 'drain', 0, 0, 0, { tint: { steel: dim(c2, .8) }, wear: .5 }); })); P.feet.forEach((s, i) => on(s, () => piece(s, 'foot', 0, 0, 0, { wear: .6, ry: i * PI })));
    on(P.island, () => piece(P.island, 'island', 0, 0, 0, { wear: .6 }));
  }
  /* ---------- the walls from outside: concrete at the foot, the accent colour up to the windows, a rail, strips on the corners ---------- */
  // the ends of a piece of wall in its own measures; at a doorway a little short of it: that is where the frame stands
  function ends(s, l) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), doors = l.filter(q => q.y > F + 1.9 && !l.some(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03));
    return [-1, 1].map(k => { const x = k * s.w / 2, X = s.x + x * c, Z = s.z + x * n; return doors.some(q => [-1, 1].some(e => Math.hypot(q.x + e * q.w / 2 * c - X, q.z + e * q.w / 2 * n - Z) < .03)) ? x - k * .04 : x; });
  }
  function walls() {
    const wear = { plaster: .34, wood: .4, concrete: .6 }, low = { tint: { low: c1, rail: c2 }, wear }, strip = { tint: { wall: dim(c2, .93), low: dim(c1, .92), rail: c2 }, wear }, l = P.walls.filter(s => s.k !== 'glass');
    for (const s of l) if (s.y < F + .1) on(s, () => {
      const [a, e] = ends(s, l), x = (a + e) / 2, L = { ...low, s: [e - a, 1, 1] }, z = s.d / 2, co = Math.cos(s.ry); for (const n of ['kick', 'low', 'rail']) piece(s, n, x, 0, z, L);
      if (s.h < 2 || Math.abs(co) < .1) return; for (const k of [-1, 1]) if (Math.abs(s.x + k * co * s.w / 2) > W / 2 - .02) { const X = k * s.w / 2, o = { ...strip, mirror: k < 0 }, o2 = { ...strip, mirror: k > 0 }; piece(s, 'quoin', X, .66, z, { ...o2, s: [1, 2.24, 1] }); piece(s, 'quoinlow', X, .05, z, { ...o2, s: [1, .552, 1] }); piece(s, 'quoinkick', X, 0, z, o); piece(s, 'quoinrail', X, 0, z, o); }
      const X = s.x + 5.06; if (co < 0 && Math.abs(X) < s.w / 2) piece(s, 'downpipe', X, 0, z, { tint: { steel: dim(c2, .8) }, wear: .5 });
    });
    for (const h of P.walls.filter(s => s.y > F + 1.9 && s.w < 2)) on(h, () => b.mould('fillshell/step', 0, F - h.y, h.d / 2, { s: [h.w + .24, 1, 1], wear: .6, fr: -1 }));      // in front of every door
  }
  /* ---------- the roof of the shop, and the long board ---------- */
  function roof() {
    const edge = { tint: { edge: dim(c1, .78), trim: c2 }, wear: .36 }, sign = { tint: { band: c1, trim: c2 }, wear: .3 };
    for (const s of P.plates) { const i = Math.round(s.x * 10); on(s, () => {
      piece(s, 'plate', 0, 0, 0, { s: [s.w + .006, 1, 1], tint: { slab: '#7d6f5b', roof: dim('#b9b2a4', .7 + .35 * rnd(i, 5)) }, wear: { wood: .6, bare: .35 + .4 * rnd(i, 6) } });
      for (const e of [-1, 1]) if (Math.abs(s.x + e * s.w / 2) > W / 2 - .05) { piece(s, 'verge', e * s.w / 2, 0, 0, { ...edge, ry: e * H2, s: [s.d, 1, 1] }); b.group(0, .04, -s.d / 2, PI, () => piece(s, 'gutterend', -e * (s.w / 2 + .004), 0, 0, { mirror: e > 0, wear: .45 })); }
      b.group(0, .04, -s.d / 2, PI, () => piece(s, 'gutter', 0, 0, 0, { s: [s.w + .008, 1, 1], wear: .45 }));
      b.in(() => piece(s, 'ceil', 0, -.009, 0, { s: [s.w + .008, 1, 1], ry: rnd(i, 7) > .5 ? PI : 0, tint: { board: COOL.clone().multiplyScalar(1.1 + .12 * rnd(i, 8)), lath: COOL }, wear: { wood: .35, plain: .3 } })); }); }
    for (const s of P.rims) on(s, () => { if (s.z > zc) return piece(s, 'rimbare', 0, 0, 0, { ...edge, s: [W + .02, 1, 1] }); piece(s, 'rim', 0, 0, 0, { ...edge, ry: PI, s: [W + .1, 1, 1] }); for (const e of [-1, 1]) for (const n of ['rimend', 'rimendcap']) piece(s, n, e * (W / 2 + .035), 0, 0, { ...edge, mirror: e < 0 }); });
    const s = P.sign, B = (n, x0, x1) => piece(s, n, (x0 + x1) / 2, 0, .055, { ...sign, s: [x1 - x0, 1, 1] }); on(s, () => { B('sign', -5.52, -3.74); B('signplain', -3.74, -.66); B('sign', -.66, 5.52); for (const e of [-1, 1]) piece(s, 'cheek', e * 5.585, 0, .055, sign); for (const x of [1.42, 3.48]) piece(s, 'seamstripe', x, 0, .055, sign); });
  }
  /* ---------- in the rooms ---------- */
  function rooms() {
    const e = .2, x0 = -W / 2 + e, x1 = W / 2 - e, z1 = zf - e, z0 = zb + e, xa = xs - .07, xb = xs + .07, SHOP = [x0, xa, z0, z1], STORE = [xb, x1, z0, zf - 2.61], solid = l => l.filter(s => s.k !== 'glass');
    const tile = { tint: { tile: mix(c2, '#dfe0d2', .55), cap: dim(c1, .9), skirt: '#4a3d31' }, wear: { tile: .45, wood: .5 } }, paint = { tint: { low: '#656b60' }, wear: .45 };
    b.in(() => {
      for (const [l, sides] of [[solid(P.walls), [1]], [solid(P.inner), [0, 1]]]) for (const s of l) if (s.y < F + .1) for (const side of sides) for (const R of [SHOP, STORE]) {
        const ry = s.ry + side * PI, co = Math.cos(ry), si = Math.sin(ry), [a, c] = ends(s, l), [l0, l1] = side ? [-c, -a] : [a, c], along = Math.abs(co) > .5, fx = s.x + si * (s.d / 2 + .1), fz = s.z + co * (s.d / 2 + .1); if (along ? fz < R[2] || fz > R[3] : fx < R[0] || fx > R[1]) continue;      // it looks into another room
        const k = along ? co : -si, [r0, r1] = along ? R : [R[2], R[3]], o = along ? s.x : s.z, m = [(r0 - o) / k, (r1 - o) / k].sort((p, q) => p - q), p0 = Math.max(l0, m[0]), p1 = Math.min(l1, m[1]); if (p1 - p0 < .04) continue;
        b.group(s.x, s.y, s.z, ry, () => { const x = (p0 + p1) / 2, z = s.d / 2, S = [p1 - p0, 1, 1]; if (R === STORE) return piece(s, 'paint', x, 0, z, { ...paint, s: S }); const h = Math.min(1.05, s.h - .13); piece(s, 'skirt', x, 0, z, { ...tile, s: S }); piece(s, 'tiles', x, .118, z, { ...tile, s: [p1 - p0, h - .118, 1] }); piece(s, 'cap', x, h, z, { ...tile, s: S }); });
      }
      // the floor of the shop: squares of lino, each a little different, some of them gone
      const nx = 15, nz = 12, w = (xa - x0) / nx, d = (z1 - z0) / nz, p = [], n = [], c = [], A = new T.Color('#aaa48f'), D = mix('#625f54', c1, .22), y = F + .023;
      for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { if (rnd(i * 31 + 7, j) > .975) continue; const X = x0 + i * w, Z = z0 + j * d, worn = sm(2.6, .4, Math.hypot(X + w / 2 + .5, (Z + d / 2 - z1) * .6)), q = ((i + j) % 2 ? A : D).clone().lerp(new T.Color('#85796a'), .12 + .28 * worn).multiplyScalar(.84 + .22 * rnd(i, j + 50)); for (const [u, v] of [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]) { p.push(X + u * w, y, Z + v * d); n.push(0, 1, 0); c.push(q.r, q.g, q.b); } }
      const g = new T.BufferGeometry(); for (const [k, l] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new T.Float32BufferAttribute(l, 3)); b.raw(g, 0, 0, 0, { surf: 'concrete', wear: .45, fr: -1 });
    });
  }
  /* ---------- the mast of the price board ---------- */
  function tower() { on(P.mast, () => { piece(P.mast, 'mast', 0, 0, 0, { tint: { band: c1, steel: GREY }, wear: .42 }); b.mould('fillshell/pad', 0, 0, 0, { wear: .6, fr: -1 }); }); }
  /* ---------- the ground: one skin from the wall to the road. What it looks like: court.js ---------- */
  function ground() {
    const X = 11, z0 = zf - .1, { road, off, roadW } = b.ctx, end = x => { const r = road(x); return (Math.abs(r - off) < 5 ? r : off) - roadW / 2 + .6; }, NX = 24, NZ = 25, pos = [], col = [], Y = [], I = [], C = new T.Color('#95846f'), feet = [...P.feet, P.mast];
    const oils = [[-1.9, 3.75, 1.1, 1], [1.2, 3.65, 1.2, 1], [-1.2, -.62, 1, .9], [1.9, -.55, .9, .9], [7.7, 1.9, 1.2, .7], [-7.4, 4.2, .7, .6], [4.6, 3.9, .6, .6]];
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
      const x = -X + 2 * X * i / NX, ze = end(x), z = lerp(z0, ze, j / NZ), ax = Math.abs(x), n1 = vnoise(x * .31 + seed, z * .31, 5), n2 = vnoise(x * .9 + seed, z * .9, 8), zr = ze - z;
      let rim = Math.max(0, X - ax - 2.3 * vnoise(z * .34 + seed, Math.sign(x), 3)); if (ax > W / 2 + .1) rim = Math.min(rim, (z - z0) * .8 - 1.1 * n1 * sm(0, 1.5, z - z0)); const enter = sm(2.6, 1.5, Math.abs(ax - 8.1)) * sm(5.5, 7.5, z);      // the two ways in
      let sand = sm(2.4, .7, rim) * (.75 + .5 * n1) * (1 - .45 * enter); sand = Math.max(sand, sm(6.5, 3.6, ax) * sm(5.2, 2.2, zr) * (.72 + .5 * n1), sm(1.6, .2, zr) * (.35 + .4 * n2), sm(.70, 1, n1) * .6, sm(.9, 0, z - z0) * (.22 + .35 * n2)); for (const f of feet) sand = Math.max(sand, sm(1.2, .35, Math.hypot(x - f.x + .15, z - f.z - .1)) * (.45 + .35 * n2));
      let oil = 0; for (const [a, c, r, k] of oils) oil = Math.max(oil, k * .62 * sm(r * 1.5, 0, Math.hypot(x - a, z - c))); const busy = sm(6.4, 4, ax) * sm(3.9, 2.2, Math.abs(z - 1.6)); sand *= 1 - .6 * busy;
      pos.push(x, Math.max(-.6, P.ground(x, z)) + .045, z); col.push(C.r, C.g, C.b, sm(0, 2.5, rim)); Y.push(sand, oil, clamp(busy * .8 + n2 * .3), seed % 97); if (i && j) { const o = pos.length / 3 - 1, u = o - NX - 1; I.push(u - 1, o - 1, o, u - 1, o, u); }
    }
    const g = new T.BufferGeometry(); for (const [k, l, n] of [['position', pos, 3], ['color', col, 4], ['aY', Y, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, n)); g.setIndex(I); g.computeVertexNormals(); b.raw(g, 0, 0, 0, { m: 'court' });
  }
  /* ---------- hundreds of metres away: plain boxes (the walls are there already) ---------- */
  function far() {
    b.far(10.6, .52, 5.4, c1, 0, 3.97, 1.6); for (const s of P.posts) b.far(.22, 4, .22, c2, s.x, 0, s.z); for (const s of P.plates) b.far(s.w, .2, s.d, IRON, s.x, s.y, s.z); b.far(W + .3, .66, .4, c1, 0, P.sign.y - .02, zf + .2); b.far(W + .1, .22, .14, dim(c1, .78), 0, F + H + .18, zc - P.D / 2 - .2);
    const m = P.mast, s = P.board; b.far(.24, 6, .24, GREY, m.x, 0, m.z); b.far(.3, 2.4, 2, c1, s.x, s.y, s.z);
  }
}
