// Walls, roof, loft, lift and the ground of the garage: how they look (modelled in tools/forge/make/site_workshell.py). What one bumps into: art/workshop.js. No solids and no dice in here.
import * as T from 'three'; import { hash, vnoise, clamp, lerp, PI, TAU } from '../../lib.js';
export const SURF = { out: 'plaster', in: 'plaster', floor: 'concrete', wear: .37, wi: .3, wf: .5 };
const H2 = PI / 2, dim = (c, k) => new T.Color(c).multiplyScalar(k), mix = (a, b, k) => new T.Color(a).lerp(new T.Color(b), k), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export function draw(b, P) {
  const { F, H, W, D, zf, zb, zc, xs, c: wall, trim } = P, seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), COOL = new T.Color(1, 1.10, 1.24), OXIDE = '#7d4632', CREAM = '#d8cdb0', BRICK = new T.Color(.34, .155, .10), LIFT = '#b98a30', GREY = '#85877f', DOOR = { x: -2.2, w: 4.2, h: 3.2 };
  // every piece belongs to a solid s and leaves with it; it is put up in the measures of that solid: x 0 its middle, y 0 its foot, z 0 its middle
  const on = (s, f) => b.group(s.x, s.y, s.z, s.ry, f), piece = (s, n, x, y, z, o) => b.mould((n.includes('/') ? '' : 'workshell/') + n, x, y, z, { ...o, fr: s.fr }), still = (n, x, y, z, o) => b.mould('workshell/' + n, x, y, z, { ...o, fr: -1 });
  walls(); roof(); sign(); rooms(); floors(); loft(); lift(); tower(); ground(); far();

  /* ---------- walls: what part of one is free, in its own measures and over the floor ---------- */
  // rows of [x0, x1, y0, y1] between lo and hi: beside an opening a little short of it, that is where its frame stands
  function rows(s, l, lo, hi) {
    const c = Math.cos(s.ry), n = -Math.sin(s.ry), y0 = s.y - F, y1 = y0 + s.h, over = y0 > .1, under = !over && l.some(q => q !== s && q.y > F + .1 && Math.hypot(q.x - s.x, q.z - s.z) < .03), e = .05; if (over || under) { const a = Math.max(lo, over ? y0 + e : 0), d = Math.min(hi, under ? y1 - e : y1); return d - a > .02 ? [[-s.w / 2, s.w / 2, a, d]] : []; }
    const at = (q, k) => [q.x + k * q.w / 2 * c, q.z + k * q.w / 2 * n], gap = [-1, 1].map(k => { const [X, Z] = at(s, k), q = l.find(q => q.y > F + .1 && [-1, 1].some(j => { const p = at(q, j); return Math.hypot(p[0] - X, p[1] - Z) < .03; })); if (!q) return null; const u = l.find(u => u.y < F + .1 && Math.hypot(u.x - q.x, u.z - q.z) < .03); return [u ? u.h - e : -1, q.y - F + e]; });
    const ys = [lo, hi, ...gap.flat().filter(y => y !== null && y > lo && y < hi)].sort((a, d) => a - d), r = []; for (let i = 1; i < ys.length; i++) { const m = (ys[i] + ys[i - 1]) / 2, [a, d] = gap.map(g => g && m > g[0] && m < g[1] ? e : 0); if (ys[i] - ys[i - 1] > .01) r.push([-s.w / 2 + a, s.w / 2 - d, ys[i - 1], Math.min(ys[i], y1)]); } return r;
  }
  function solid(l) { return l.filter(s => s.k !== 'glass'); }
  // in front plaster with a painted foot between pillars of brick, a beam of steel over the big door. The other sides are brick, and tin above it
  function walls() {
    const l = solid(P.walls), wear = { plaster: .36, brick: .5, concrete: .6, sheet: .5, steel: .55 }, rust = { tint: { iron: mix(trim, '#8a5a42', .6) }, wear }, B = { tint: { brick: BRICK }, wear }, K = { wear }, LOW = { tint: { low: trim, line: CREAM }, wear };
    l.forEach((s, no) => b.group(s.x, F, s.z, s.ry, () => {
      const z = s.d / 2, co = Math.cos(s.ry), foot = s.y < F + .1; if (foot) for (const [a, e] of rows(s, l, .05, .07)) piece(s, co > .9 ? 'fillshell/kick' : 'kick', (a + e) / 2, 0, z, { ...K, s: [e - a, 1, 1] });
      if (co > .9) {
        if (foot) { const [a, e] = rows(s, l, .05, .07)[0]; piece(s, 'low', (a + e) / 2, 0, z, { ...LOW, s: [e - a, 1, 1] }); }
        for (const e of [-1, 1]) { const X = DOOR.x + e * (DOOR.w / 2 + .235) - s.x; if (foot && Math.abs(X) < s.w / 2) { piece(s, 'pier', X, .2, z, { ...B, s: [1, 3.05, 1] }); piece(s, 'pierfoot', X, 0, z, K); piece(s, 'piercap', X, 3.15, z, K); } }
        const a = Math.max(-s.w / 2, DOOR.x - 2.60 - s.x), e = Math.min(s.w / 2, DOOR.x + 2.60 - s.x); if (e - a > .1) { piece(s, 'lintel', (a + e) / 2, 3.25, z, { ...rust, s: [e - a, 1, 1] }); if (!foot && Math.abs(s.x - DOOR.x) > 1) piece(s, 'splice', 0, 3.25, z, rust); for (const [x, k] of [[a, -1], [e, 1]]) if (Math.abs(x + s.x - DOOR.x) > 2.59) piece(s, 'lintelend', x - k * .008, 3.25, z, rust); }
      } else {
        const t = .9 + .2 * rnd(no, 3), tin = { tint: { tin: mix(wall, '#8f8a7c', .25).multiplyScalar(t) }, wear: { sheet: .34 + .3 * rnd(no, 4) } };
        for (const [x0, x1, y0, y1] of rows(s, l, .05, 2.4)) piece(s, 'brick', (x0 + x1) / 2, y0, z, { ...B, s: [x1 - x0, y1 - y0, 1] });
        for (const [x0, x1, y0, y1] of rows(s, l, 2.46, 4.2)) piece(s, x1 - x0 < 1.15 ? 'tin3' : 'tin4', (x0 + x1) / 2, y0, z, { ...tin, s: [x1 - x0, y1 - y0, 1] });
        if (s.y < F + 2.4 && s.y + s.h > F + 2.5) piece(s, 'ledge', 0, 2.4, z, { ...K, s: [s.w, 1, 1] });
      }
      if (foot && Math.abs(co) > .9) for (const k of [-1, 1]) if (Math.abs(s.x + k * co * s.w / 2) > W / 2 - .02) {      // the corners of the house
        const X = k * s.w / 2, m = k > 0; if (co > 0) { piece(s, 'frontcorner', X, .2, z, { ...B, mirror: m, s: [1, 3.98, 1] }); piece(s, 'frontfoot', X, 0, z, { ...K, mirror: m }); continue; }
        piece(s, 'backcorner', X, .05, z, { ...B, mirror: m, s: [1, 2.35, 1] }); piece(s, 'ledgecorner', X, 2.4, z, { ...K, mirror: m }); piece(s, 'flashing', X, 2.46, z, { tint: { tin: mix(wall, '#8f8a7c', .25).multiplyScalar(.8) }, wear, mirror: m, s: [1, 1.74, 1] }); piece(s, 'fillshell/quoinkick', X, 0, z, { ...K, mirror: !m });
      }
      const X = s.x + 4.75; if (co < 0 && foot && Math.abs(X) < s.w / 2) piece(s, 'downpipe', X, 0, z, { tint: { steel: dim(CREAM, .7) }, wear });
    }));
    for (const h of P.walls.filter(s => s.y > F + 1.9 && s.w < .99)) on(h, () => b.mould('fillshell/step', 0, F - h.y, h.d / 2, { s: [h.w + .24, 1, 1], wear: .6, fr: -1 })); still('ramp', DOOR.x, F, zf, { s: [DOOR.w + .34, 1, 1], wear: .7 });
  }
  /* ---------- the roof: every plate with its boards, its steel and its piece of the gutter ---------- */
  function roof() {
    const edge = { tint: { edge: dim(trim, .78), trim: CREAM }, wear: .45 }, steel = { tint: { iron: OXIDE }, wear: .5 };
    for (const s of P.plates) { const i = Math.round(s.x * 10); on(s, () => {
      piece(s, 'plate', 0, 0, 0, { s: [s.w + .006, 1, 1], tint: { slab: '#7d6f5b', roof: dim('#c2b7a6', .7 + .35 * rnd(i, 5)) }, wear: { wood: .6, bare: .45 + .4 * rnd(i, 6) } });
      for (const e of [-1, 1]) if (Math.abs(s.x + e * s.w / 2) > W / 2 - .05) { piece(s, 'fillshell/verge', e * s.w / 2, 0, 0, { ...edge, ry: e * H2, s: [s.d, 1, 1] }); b.group(0, .04, -s.d / 2, PI, () => piece(s, 'fillshell/gutterend', -e * (s.w / 2 + .004), 0, 0, { mirror: e > 0, wear: .5 })); }
      b.group(0, .04, -s.d / 2, PI, () => piece(s, 'fillshell/gutter', 0, 0, 0, { s: [s.w + .008, 1, 1], wear: .5 }));
      b.in(() => {
        piece(s, 'ceil', 0, -.008, 0, { s: [s.w + .008, 1, 1], tint: { board: new T.Color('#b4aea2').multiply(COOL).multiplyScalar(.9 + .16 * rnd(i, 8)) }, wear: { wood: .55, plain: .3 } }); piece(s, 'purlins', 0, -.008, 0, { s: [s.w + .008, 1, 1], tint: { wood: new T.Color('#8f8678').multiply(COOL) }, wear: .6, grain: 0 });
        if (s.x + s.w / 2 < 0) piece(s, 'truss', 1.1, 0, 0, steel); if (Math.abs(.9 - s.x) < s.w / 2) piece(s, 'crane', .9 - s.x, 0, 0, { tint: { iron: LIFT }, wear: .5 }); });      // the chain hoist hangs at x .9
    }); }
    for (const s of P.rims) on(s, () => { if (s.z > zc) return piece(s, 'fillshell/rimbare', 0, 0, 0, { ...edge, s: [W + .02, 1, 1] }); piece(s, 'fillshell/rim', 0, 0, 0, { ...edge, ry: PI, s: [W + .1, 1, 1] }); for (const e of [-1, 1]) for (const n of ['rimend', 'rimendcap']) piece(s, 'fillshell/' + n, e * (W / 2 + .035), 0, 0, { ...edge, mirror: e < 0 }); });
  }
  // the long board: a smooth field for the name (x -4 to .8), ribbed on both sides of it
  function sign() {
    const s = P.sign, o = { tint: { band: trim, trim: CREAM }, wear: { sheet: .36 } }, E = 6.06, B = (n, x0, x1) => piece(s, n, (x0 + x1) / 2, 0, .05, { ...o, s: [x1 - x0, 1, 1] });
    on(s, () => { B('signedge', -E, E); B('signfield', -4, .8); B('signribs', -E, -4); B('signribs', .8, E); for (const x of [-4, .8]) piece(s, 'signpost', x, 0, .05, o); for (const e of [-1, 1]) piece(s, 'cheek', e * (E + .03), 0, .05, o); });
  }
  /* ---------- in the rooms: paint on the walls ---------- */
  function rooms() {
    const e = .2, x0 = -W / 2 + e, x1 = W / 2 - e, z1 = zf - e, z0 = zb + e, xa = xs - .06, xb = xs + .06, BAY = [x0, xa, z0, z1], OFFICE = [xb, x1, zf - 3.44, z1], wear = { plaster: .4, wood: .45 };
    const bay = { tint: { low: mix(trim, '#66756c', .62), line: '#b9ad90' }, wear }, under = { tint: { low: '#6f7d6c' }, wear: { plaster: .26 } }, above = { tint: { low: '#b9b596' }, wear: { plaster: .22 } }, wood = { tint: { skirt: '#5b4632' }, wear };
    b.in(() => {
      for (const [l, sides] of [[solid(P.walls), [1]], [solid(P.inner), [0, 1]]]) for (const s of l) for (const side of sides) for (const R of [BAY, OFFICE]) {
        const ry = s.ry + side * PI, co = Math.cos(ry), si = Math.sin(ry), along = Math.abs(co) > .5, fx = s.x + si * (s.d / 2 + .1), fz = s.z + co * (s.d / 2 + .1); if (along ? fz < R[2] || fz > R[3] : fx < R[0] || fx > R[1]) continue;      // it looks into another room
        const k = along ? co : -si, [r0, r1] = along ? R : [R[2], R[3]], o = along ? s.x : s.z, m = [(r0 - o) / k, (r1 - o) / k].sort((p, q) => p - q);
        const put = (lo, hi, f) => { for (const [a, c, y0, y1] of rows(s, l, lo, hi)) { const [l0, l1] = side ? [-c, -a] : [a, c], p0 = Math.max(l0, m[0]), p1 = Math.min(l1, m[1]); if (p1 - p0 > .04) f((p0 + p1) / 2, p1 - p0, y0, y1); } };
        b.group(s.x, F, s.z, ry, () => { const z = s.d / 2, foot = s.y < F + .1;
          if (R === BAY) { if (foot) put(.1, .12, (x, w) => piece(s, 'paint', x, 0, z, { ...bay, s: [w, 1, 1] })); return; }
          if (foot) { put(.1, .12, (x, w) => { piece(s, 'skirt', x, 0, z, { ...wood, s: [w, 1, 1] }); piece(s, 'dado', x, .88, z, { ...wood, s: [w, 1, 1] }); }); put(.1, .885, (x, w, y0, y1) => piece(s, 'paint2', x, y0, z, { ...under, s: [w, y1 - y0, 1] })); } put(.93, 2.6, (x, w, y0, y1) => piece(s, 'paint2', x, y0, z, { ...above, s: [w, y1 - y0, 1] })); });
      }
    });
  }
  /* ---------- floors: one skin of concrete in the bay, on it what has dripped, rolled and been painted there. Stains end in the colour of the floor, so they have no edge ---------- */
  function floors() {
    const x0 = -5.8, x1 = xs - .06, z0 = zb + .2, z1 = zf - .2, y = F + .022, nx = 4, nz = 4, base = new T.Color('#877d6d'), L = { concrete: [[], [], []], plastic: [[], [], []], wood: [[], [], []] };
    const col = (x, z) => { const i = Math.floor((x - x0) / (x1 - x0) * nx), j = Math.floor((z - z0) / (z1 - z0) * nz), w = Math.min(x - x0, x1 - x, z - z0, 9); return base.clone().multiplyScalar((.95 + .09 * rnd(i * 7 + 3, j)) * lerp(.70, 1, sm(-.1, 1.3, w))); };
    const tri = ([p, n, c], y) => (...v) => { const [a, e, d] = v, up = (e[1] - a[1]) * (d[0] - a[0]) - (e[0] - a[0]) * (d[1] - a[1]); for (const q of up > 0 ? v : [a, d, e]) { p.push(q[0], y, q[1]); n.push(0, 1, 0); c.push(q[2].r, q[2].g, q[2].b); } }, quad = (t, a, e, d, f) => { t(a, e, d); t(a, d, f); };
    const rect = (t, X0, Z0, X1, Z1, c) => quad(t, ...[[X0, Z0], [X1, Z0], [X1, Z1], [X0, Z1]].map(([x, z]) => [x, z, typeof c === 'function' ? c(x, z) : c])), con = h => tri(L.concrete, y + h), black = new T.Color('#1c1813');
    const t0 = con(0), g = .007, X = k => x0 + (x1 - x0) * k / nx, Z = k => z0 + (z1 - z0) * k / nz; for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const xm = X(i + .5), zm = Z(j + .5), c = (x, z) => col(lerp(x, xm, .02), lerp(z, zm, .02)); rect(t0, X(i), Z(j), X(i + 1), Z(j + 1), c); }
    for (let i = 1; i < nx; i++) for (let j = 0; j < nz; j++) rect(con(.022), X(i) - g, Z(j) + g, X(i) + g, Z(j + 1) - g, black); for (let j = 1; j < nz; j++) rect(con(.022), x0, Z(j) - g, x1, Z(j) + g, black);      // the joints, over the stains
    // yellow lines round the place under the lift, gone where one walks and drives
    const t1 = con(.009), yel = (x, z) => mix('#b98a2a', base, .12 + .45 * rnd(Math.round(x * 9), Math.round(z * 9))), X0 = -4.62, X1 = .22, Z0 = -10.45, Z1 = -4.15, line = (a, e, along) => { const len = along ? e[1] - a[1] : e[0] - a[0], n = Math.round(len / .55); for (let i = 0; i < n; i++) { if (rnd(i * 13 + 5, Math.round(a[0] * 7 + a[1] * 3)) > .86) continue; const u = i / n, v = (i + 1) / n - .002; if (along) rect(t1, a[0] - .045, a[1] + len * u, a[0] + .045, a[1] + len * v, yel); else rect(t1, a[0] + len * u, a[1] - .045, a[0] + len * v, a[1] + .045, yel); } };
    line([X0, Z0], [X0, Z1], true); line([X1, Z0], [X1, Z1], true); line([X0 + .05, Z0], [X1 - .05, Z0], false);
    // tyres, from the door to the car: dark in the middle, nothing at their edges
    for (const e of [-1, 1]) { let p = null; for (let i = 0; i <= 7; i++) { const z = lerp(-3.96, -9.3, i / 7), x = DOOR.x + e * .70 + .05 * Math.sin(z * .9 + seed), k = .50 + .22 * rnd(i, e + 9), q = [-.115, -.075, .075, .115].map((u, n) => [x + u, z, n % 3 ? col(x + u, z).multiplyScalar(k) : col(x + u, z)]); if (p) for (let n = 0; n < 3; n++) quad(t1, p[n], p[n + 1], q[n + 1], q[n]); p = q; } }
    // oil
    const blob = (l, h, x, z, r, k, n, no, edge) => { const t = tri(l, y + h), P0 = [], P1 = []; for (let i = 0; i < n; i++) { const a = i / n * TAU, R = r * (.94 + .12 * rnd(no * 17 + i, 31) + .20 * Math.sin(a * 2 + no) + .13 * Math.sin(a * 3 + no * 2.3) + .09 * Math.sin(a * 5 + no * 1.7 + seed)), q = (f, c) => { const X = clamp(x + Math.cos(a) * R * f, x0 + .02, x1 - .02), Z = clamp(z + Math.sin(a) * R * f * .8, z0 + .02, z1 - .02); return [X, Z, c || col(X, Z)]; }; P0.push(q(1)); P1.push(q(edge ? .88 : 1, col(x, z).multiplyScalar(k * (.9 + .5 * rnd(no + i, 7))))); } const C = [x, z, col(x, z).multiplyScalar(k * .8)]; for (let i = 0; i < n; i++) { const j = (i + 1) % n; t(C, P1[i], P1[j]); if (edge) quad(t, P1[i], P0[i], P0[j], P1[j]); } };
    [[-2.3, -8.5, .95, .34], [-1.9, -6.5, .5, .42], [.35, -10.1, .85, .36], [1.35, -5.2, .7, .34], [-4.9, -5.6, .6, .5], [-4.9, -9.7, .55, .45]].forEach(([x, z, r, k], i) => blob(L.concrete, .016 + .0006 * i, x + .3 * (rnd(i, 21) - .5), z + .3 * (rnd(i, 22) - .5), r, k, 15, i, true));
    [[-2.15, -8.3, .26], [.5, -9.9, .17], [1.3, -5.3, .2], [-1.75, -6.6, .11], [-2.9, -8.9, .1], [-4.8, -5.5, .12]].forEach(([x, z, r], i) => blob(L.plastic, .028, x + .2 * (rnd(i, 23) - .5), z + .2 * (rnd(i, 24) - .5), r, .07, 11, i + 40, false));      // still wet
    // the office: boards
    const ox = xs + .06, ow = W / 2 - .2 - ox, oz0 = zf - 3.44, n = 15, t3 = tri(L.wood, y); for (let i = 0; i < n; i++) { const u = ox + ow * i / n, j = lerp(oz0, z1, .25 + .5 * rnd(i, 61)); for (const [a, e, k] of [[oz0, j - .004, 1], [j + .004, z1, 2]]) rect(t3, u + .005, a, u + ow / n, e, dim('#8d7352', .78 + .34 * rnd(i, 60 + k))); }
    b.in(() => { for (const [surf, [p, nn, c]] of Object.entries(L)) { const q = new T.BufferGeometry(); for (const [k, l] of [['position', p], ['normal', nn], ['color', c]]) q.setAttribute(k, new T.Float32BufferAttribute(l, 3)); b.raw(q, 0, 0, 0, { surf, wear: surf === 'wood' ? .5 : .55, grain: 2, fr: -1 }); } for (let i = 0; i < 4; i++) still('grate', DOOR.x + (i - 1.5) * .9, y, zf - .72, { wear: .6 }); });
  }
  /* ---------- the floor over the rooms, its rail and its ladder ---------- */
  function loft() {
    const s = P.loft, o = { tint: { top: new T.Color('#a58c68').multiply(COOL), under: new T.Color('#aea494').multiply(COOL), wood: new T.Color('#8f8370').multiply(COOL), iron: OXIDE }, wear: { wood: .6, steel: .5, plain: 0 }, grain: 0 }, red = { tint: { iron: OXIDE }, wear: { steel: .5, bare: .4 } };
    b.in(() => { on(s, () => { for (const n of ['loft', 'joists', 'loftedge']) piece(s, n, 0, 0, 0, o); });
      P.rails.forEach((r, i) => on(r, () => { const a = i ? r.z + .725 : zf - .21, c = i < 3 ? r.z - .725 : zf - 5.12; piece(r, 'railpost', 0, 0, 0, red); piece(r, 'railrun', 0, 0, (a + c) / 2 - r.z, { ...red, s: [1, 1, a - c] }); })); on(P.ladder, () => piece(P.ladder, 'ladder', 0, 0, 0, red)); });
  }
  /* ---------- the lift: two posts that look at each other, each with its foot, its arms and half of what joins them ---------- */
  function lift() {
    const o = { tint: { lift: LIFT }, wear: { steel: .48, bare: .35 } }, [p0, f0, p1, f1] = P.lift; b.in(() => { for (const [p, f, m] of [[p0, f0, false], [p1, f1, true]]) { on(f, () => piece(f, 'liftfoot', 0, 0, 0, { ...o, mirror: m })); on(p, () => { for (const n of ['liftpost', 'carriage', 'liftbeam']) piece(p, n, 0, 0, 0, { ...o, mirror: m }); if (!m) piece(p, 'liftmotor', 0, 0, 0, o); }); } });
  }
  /* ---------- the mast and the box on it ---------- */
  function tower() { on(P.mast, () => { piece(P.mast, 'mast', 0, 0, 0, { tint: { steel: GREY }, wear: .5 }); b.mould('fillshell/pad', 0, 0, 0, { wear: .6, fr: -1 }); }); on(P.board, () => piece(P.board, 'board', 0, 0, 0, { tint: { band: trim, trim: CREAM, steel: GREY }, wear: .4 })); }
  /* ---------- the ground: one skin from the wall to the road. What it looks like: filling/court.js ---------- */
  function ground() {
    const X = 10, z0 = zf - .1, { road, off, roadW } = b.ctx, end = x => { const r = road(x); return (Math.abs(r - off) < 5 ? r : off) - roadW / 2 + .6; }, NX = 24, NZ = 24, pos = [], col = [], Y = [], I = [], C = new T.Color('#877b69'), bend = (x, z, h, a, c) => Math.abs(x - DOOR.x - h * sm(a, c, z));
    const oils = [[-2.5, -1.3, 1.5, 1], [-1.0, .7, 1.1, .95], [-3.9, 1.3, .9, .8], [-5.2, -1.5, .8, .9], [3.7, 2.5, 1, .95], [6.5, 3.2, .9, .85], [-1.9, 4.6, .8, .7], [1.2, -1.9, .6, .7]];
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
      const x = -X + 2 * X * i / NX, ze = end(x), z = lerp(z0, ze, j / NZ), ax = Math.abs(x), n1 = vnoise(x * .31 + seed, z * .31, 5), n2 = vnoise(x * .9 + seed, z * .9, 8), zr = ze - z, busy = sm(2.4, 1, Math.min(bend(x, z, 6.6, .5, 14), bend(x, z, -3.7, 2.5, 14.5)));
      let rim = Math.max(0, X - ax - 2.5 * vnoise(z * .34 + seed, Math.sign(x), 3)); if (ax > W / 2 + .1) rim = Math.min(rim, (z - z0) * .8 - 1.1 * n1 * sm(0, 1.5, z - z0));
      let sand = sm(2.2, .6, rim) * (.75 + .5 * n1); sand = Math.max(sand, sm(2.6, .6, zr) * (.35 + .45 * n1), sm(.72, 1, n1) * .6, sm(.8, 0, z - z0) * (.2 + .35 * n2) * sm(2, 3, Math.abs(x - DOOR.x)), sm(1.2, .35, Math.hypot(x - P.mast.x + .15, z - P.mast.z - .1)) * (.45 + .35 * n2)) * (1 - .55 * busy);
      let oil = 0; for (const [a, c, r, k] of oils) oil = Math.max(oil, k * .72 * sm(r * 1.5, 0, Math.hypot(x - a, z - c)));
      pos.push(x, Math.max(-.6, P.ground(x, z)) + .045, z); col.push(C.r, C.g, C.b, sm(0, 2.5, rim)); Y.push(sand, oil, clamp(busy * .5 + sm(5, 0, z - z0) * .5 + n2 * .3), seed % 97); if (i && j) { const o = pos.length / 3 - 1, u = o - NX - 1; I.push(u - 1, o - 1, o, u - 1, o, u); }
    }
    const g = new T.BufferGeometry(); for (const [k, l, n] of [['position', pos, 3], ['color', col, 4], ['aY', Y, 4]]) g.setAttribute(k, new T.Float32BufferAttribute(l, n)); g.setIndex(I); g.computeVertexNormals(); b.raw(g, 0, 0, 0, { m: 'forecourt' });
  }
  /* ---------- hundreds of metres away: plain boxes (the walls are there already) ---------- */
  function far() {
    for (const s of P.plates) b.far(s.w, .2, s.d, '#756b5d', s.x, s.y, s.z); b.far(W + .2, .76, .45, trim, 0, P.sign.y - .03, zf + .17); b.far(W + .1, .22, .14, dim(trim, .78), 0, F + H + .18, zc - D / 2 - .2);
    const m = P.mast, s = P.board; b.far(.24, 5, .24, GREY, m.x, 0, m.z); b.group(s.x, s.y, s.z, s.ry, () => b.far(2.6, 1, .3, trim, 0, 0, 0));
  }
}
