// What makes the rooms and the yard of a depot look used, besides the furniture of station.js: seen only. Same rules as shell.js and decor.js: no solids, no dice. The pieces: tools/forge/make/site_depotprops.py
// Furniture can be carried away, so nothing here stands on it: everything hangs on walls and ceilings or is painted on them.
import { PI, hash } from '../../lib.js';
const S = 'depotprops/', hb = PI / 2, CEIL = 3.07, PAINT = { shop: '#7d5a45', office: '#66745f', canteen: '#8d8a72', store: '#5d665f', plant: '#56645f', lounge: '#5b6872' }, LAMP = { shop: [-1.86, 0, -1.3], office: [.6, 0, -2], canteen: [.6, .7, -1.4], store: [1.6, 0, -2], plant: [-.35, .2, -2.4], lounge: [-.6, 0, -2] };      // LAMP: x of the switch, x and z of the lamp

// the four walls of a room: l r k(back) f(ront). a: along the wall, off: how far in front of it
const wall = (b, B, s, name, a, y, o = {}, off = 0) => s === 'l' ? b.mould(S + name, B.l + off, y, a, { ry: hb, ...o }) : s === 'r' ? b.mould(S + name, B.r - off, y, a, { ry: -hb, ...o }) : s === 'k' ? b.mould(S + name, a, y, B.k + off, o) : b.mould(S + name, a, y, B.f - off, { ry: PI, ...o });
// paint up to a height, a line on top, skirting at the foot. Doors stay free, below a window it ends at the sill
function dado(b, B, F, h, c, line, sides = 'lrkf', foot = '#5a4a3a', wear = .3) {
  const bit = (s, a, e, y0, y1, low) => { if (e - a < .05) return; const m = (a + e) / 2, L = e - a; if (y1 - y0 > .05) wall(b, B, s, 'paint', m, F + y0, { s: [L, y1 - y0, 1], tint: { paint: c }, wear }, .008); if (y1 === h && line) wall(b, B, s, 'paint', m, F + h, { s: [L, .045, 1], tint: { paint: line }, wear }, .008); if (low && foot) wall(b, B, s, 'skirt', m, F + .01, { s: [L, 1, 1], tint: { wood: foot }, wear: .45 }, .004); };
  for (const s of sides) { const [a, e] = s === 'l' || s === 'r' ? [B.k, B.f] : [B.l, B.r]; let at = a; for (const q of (B.holes || []).filter(q => q.s === s).sort((x, y) => x.x - y.x)) { const x0 = q.x - q.w / 2 - .07, x1 = q.x + q.w / 2 + .07; bit(s, at, x0, 0, h, 1); if (q.y > .1) bit(s, Math.max(at, x0), Math.min(e, x1), 0, Math.min(h, q.y - .08), 1); at = Math.max(at, x1); } bit(s, at, e, 0, h, 1); }
}
const beams = (b, B, l, c) => { for (const z of l) b.mould(S + 'beam', (B.l + B.r) / 2, CEIL, z, { s: [B.r - B.l, 1, 1], tint: { paint: c } }); };
// from the switch up the wall and along the ceiling to the lamp
function wire(b, B, F, [x, to, z]) {
  const y0 = F + 1.27, y = CEIL - .014, d = to - x; b.mould(S + 'conduit', x, y0, B.f - .014, { s: [1, y - y0, 1] }); b.mould(S + 'conduit', x, y, B.f - .01, { rx: -hb, s: [1, B.f - z, 1] }); if (Math.abs(d) > .1) b.mould(S + 'conduit', x, y, z, { rz: d > 0 ? -hb : hb, s: [1, Math.abs(d), 1] }); b.mould(S + 'box_', x, CEIL, z, { rx: hb });
}

const ROOM = {
  shop(b, q, F, B) { wall(b, B, 'l', 'prices', -2.55, F + 1.72, { tint: { rim: q.band } }); wall(b, B, 'r', 'tinplate', -1.58, F + 2.42, { tint: { rim: '#8f3026' } }); },
  toilets(b, q, F) { const t = (x, z, ry, w) => b.mould(S + 'tiles', x, F, z, { ry, s: [w, 1.45, 1], tint: { tile: q.tile }, wear: .45 }); for (const s of [-1, 1]) { t(s * 1.03, -3.118, 0, 1.9); for (const e of [-1, 1]) t(s * 1.03 + e * .936, -1.68, -e * hb, 2.9); b.mould(S + 'washpipe', s * 1.45, F, -3.11, { mirror: s < 0, wear: .35 }); b.mould(S + 'towels', s * .07, F + 1.64, -2.5, { ry: s * hb, wear: .4 }); } },
  office(b, q, F, B) { wall(b, B, 'r', 'map_', -2.0, F + 1.82); wall(b, B, 'r', 'coats', -4.7, F + 1.78); wall(b, B, 'l', 'binders', -4.0, F + 2.24); wall(b, B, 'f', 'keys', .5, F + 1.78, { s: .8 }); wall(b, B, 'f', 'blind', -.72, F + 2.2, {}, .03); },
  canteen(b, q, F, B) {
    // the wall of tiles behind the kitchen stands 20 cm off the real one: closed on top, with what one needs
    const t = { tint: { tile: q.tile }, wear: .4 }, W = B.r - B.l, m = (B.l + B.r) / 2; b.mould(S + 'tiles', m, F, -5.363, { ...t, s: [W, 1.36, 1] }); b.mould(S + 'ledge', m, F + 1.4, B.k, { s: [W, 1, 1], wear: .4 }); for (const s of 'lr') wall(b, B, s, 'tiles', -4.3, F, { ...t, s: [2.12, 1.4, 1] }, .012);
    b.mould(S + 'crockery', 1.0, F + 1.4, B.k); b.mould(S + 'hood', -1.66, F + 1.93, B.k + .02, { wear: .4 }); b.mould(S + 'pans', -.84, F + 1.86, B.k); wall(b, B, 'r', 'menu', -2.3, F + 1.95); wall(b, B, 'l', 'poster2', -2.3, F + 1.9, { s: 1.2 });
  },
  store(b, q, F, B) { b.mould(S + 'highshelf', .85, F + 2.24, B.k); wall(b, B, 'l', 'rack', -4.24, F + 2.05); wall(b, B, 'r', 'buckets', -3.62, F + 2.3, { wear: .5 }); wall(b, B, 'r', 'paper', -.85, F + 1.65); },
  plant(b, q, F, B) { wall(b, B, 'l', 'switchgear', -3.35, F + 1.6, { wear: .35, s: [1, .76, 1] }); wall(b, B, 'l', 'tools', -1.85, F + 1.62); },
  lounge(b, q, F, B) { wall(b, B, 'f', 'curtains', .72, F + 2.25, { tint: { cloth: ['#8a5a3c', '#6f7a5c', '#7d6a80'][Math.floor(hash(b.ctx.n, 5) * 3)] } }); wall(b, B, 'r', 'poster', -1.55, F + 1.9); b.mould(S + 'poster2', 1.5, F + 1.55, -3.335); wall(b, B, 'l', 'coats', -3.35, F + 1.78); b.mould(S + 'poster', .85, F + 1.5, -3.465, { ry: PI }); wall(b, B, 'k', 'paper', 1.2, F + 1.75); },
};

export function draw(b, q, P) {
  const { F, f1, zb, m } = P, h = i => hash(i, P.n, 91), dark = '#5c5546';
  /* ---------- the rooms ---------- */
  for (const { s, cx, X, list, holes } of P.wings) list.forEach((k, i) => b.group(X[i], 0, f1, 0, () => b.in(() => {
    const B = { l: s > 0 && i === 0 ? -2.3 : s < 0 && i === 2 ? -2.2 : -2.09, r: s < 0 && i === 0 ? 2.3 : s > 0 && i === 2 ? 2.2 : 2.09, f: -.2, k: -5.6, holes: holes.map(o => ({ ...o, y: o.y || 0, s: 'f', x: o.x + cx - X[i] })).filter(o => Math.abs(o.x) < 2.1) };
    if (!i) b.mould(S + 'mark', -s * 2.27, F + .014, -.2, { rx: -hb, s: [.12, 5.4, 1], tint: { paint: '#706a62' } });      // the floor of the wing ends 5 cm before the hall
    if (k !== 'toilets') { dado(b, B, F, 1.4, PAINT[k], dark, k === 'canteen' ? 'lrf' : 'lrkf'); beams(b, B, [-.95, -2.8, -4.65], '#a39a85'); wire(b, B, F, LAMP[k]); } ROOM[k](b, q, F, B);
  })));
  /* ---------- the hall: steel along the walls carries a small crane that has not moved for years ---------- */
  b.in(() => {
    const { hz, gate, low, W } = P.hall, B = { l: -W / 2 + .2, r: W / 2 - .2, f: f1 - .2, k: zb + .2, holes: [...low.map(o => ({ ...o, y: 0, s: 'f' })), { x: -5.6, w: .98, y: 0, s: 'k' }] }, t = { tint: { steel: q.steel, yellow: q.yellow }, wear: .45 }, top = 7.52 - F, y = F + 4.46, M = (z, s) => b.mould(S + 'rail', 0, y, z, { ...t, ry: s ? PI : 0, s: [B.r - B.l, 1, 1] });
    dado(b, B, F, 1.7, '#5f6c62', q.yellow, 'lrkf', null, .34); M(B.k + .03, 0); M(B.f - .03, 1); for (const [s, l] of [['k', [-6.85, -2.68, 3.6, 6.6]], ['f', [-1.2, 3.55, 6]]]) for (const x of l) { wall(b, B, s, 'pilaster', x, F, { ...t, s: [1, top, 1] }, .009); wall(b, B, s, 'foot', x, F + .01, t); wall(b, B, s, 'bracket', x, y, t, .009); }
    b.mould(S + 'crane', -1.9 + h(1) * .9, F, (B.f + B.k) / 2, t); [[1, -7.55], [2, -4.1], [3, .45], [4, 5.1]].forEach(([n, x]) => wall(b, B, 'k', 'no' + n, x, F + 2.3, { s: 1.15, tint: { paint: '#6a4a38' }, wear: .2 }, .01));
    for (const x of [gate - 1.5, gate + 1.5]) b.mould(S + 'mark', x, F + .024, B.f - .3, { rx: -hb, s: [.1, 4.1, 1], tint: { paint: '#a8893f' } }); b.mould(S + 'mark', gate, F + .024, B.f - 4.3, { rx: -hb, s: [2.9, .1, 1], tint: { paint: '#a8893f' } });
    wall(b, B, 'f', 'pigeon', 7.15, F + 1.85); wall(b, B, 'r', 'clock', -13, F + 3.1); wall(b, B, 'r', 'papers', -13.1, F + 1.75, {}, .01); wall(b, B, 'l', 'map_', -15.7, F + 1.85, {}, .01); wall(b, B, 'k', 'pallet', .25, F + .01, { wear: .6 });
  });
  /* ---------- the yard ---------- */
  b.mould(S + 'pallet', -2.35, .07, f1 + .02, { wear: .65 }); b.mould(S + 'pallet', -2.2, .07, f1 + .18, { wear: .6, mirror: true });
  for (const c of P.canopies) { const [x, z] = c.posts[c.fuel ? 0 : 1]; if (c.fuel) { b.mould(S + 'buckets', x - c.s * .125, 1.35, z, { ry: -c.s * hb, wear: .5 }); continue; }
    b.mould(S + 'chocks', x - c.s * .1, .066, z - .55, { ry: .3, wear: .6 }); for (const u of [13.1, 16.55, 20]) b.mould(S + 'mark', c.s * u, .076, -4.9, { rx: -hb, s: [.11, 4.6, 1], tint: { paint: '#bdb6a2' } }); }
}
