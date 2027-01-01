// What the small places share (laundry, coach stop, house on its head, shop for round things, bunker, rest home, car show): surfaces on everything that is drawn with boxes, modelled frames round doors and windows, the edge of the roof, the foot of the walls.
// Nothing in here makes a solid or throws dice. Their own pieces: tools/forge/make/site_light.py
import * as T from 'three'; import { PI, clamp } from '../lib.js'; import { F } from './buildings.js'; import { bones } from './bones.js';
import * as MOTEL from './motel/fittings.js'; import * as FILLING from './filling/fittings.js'; import * as WORKSHOP from './workshop/fittings.js';
const dim = (c, k) => new T.Color(c).multiplyScalar(k), KIND = { post: 'wood', board: 'wood', deck: 'plastic', tin: 'sheet', steel: 'steel', stone: 'concrete', box: 'sheet' }, LOOKS = { motel: MOTEL, filling: FILLING, workshop: WORKSHOP };

// From here on every box and pipe of the plan has a surface: outside, rooms and metal become two draw calls instead of three.   o: out, in, floor, wain, ceil: surfaces; wear, wi, wf: how worn; look: whose doors and windows; trim: their colour
export function clad(b, o) {
  const { look = 'motel', trim = '#8d8a7e', wain = 'tile', ceil = 'plain' } = o, box = b.box, raw = b.raw, give = (q, flat) => { const m = q.m || b.mat; return q.surf || m !== 'in' && m !== 'out' && m !== 'metal' ? q : { ...q, surf: m === 'metal' ? 'steel' : flat || KIND[q.k] || 'plain', wear: q.wear ?? .35 }; };
  b.near = true; b.accent = trim; b.look = look; b.surf = { out: 'plaster', in: 'plaster', floor: 'wood', wear: .3, wi: .2, wf: .45, ...o, frame };
  b.box = (w, h, d, c, x, y, z, q = {}) => box(w, h, d, c, x, y, z, give(q, b.mat === 'in' && !q.m || q.m === 'in' ? h > .8 && d === .02 ? wain : h <= .03 && w > 2.5 && d > 2.5 ? ceil : null : null)); b.raw = (g, x, y, z, q = {}) => raw(g, x, y, z, give(q));
  function frame(b, q) {
    if (q.open) { const { x, y, w, h, t } = q; for (const s of [-1, 1]) b.box(.09, h, t + .06, trim, x + s * (w / 2 - .035), y, 0, { surf: 'wood' }); b.box(w + .1, .09, t + .07, trim, x, y + h - .08, 0, { surf: 'wood' }); return; }
    if (q.glass && look === 'motel') {      // the frames of the motel, with a plain cross of bars instead of its sash: a hundred triangles less for every window
      const mould = b.mould, { x, y, w, h } = q, n = Math.max(1, Math.round(w / 1.3)); b.mould = (name, X, Y, Z, e) => { if (!name.includes('/sash_')) return mould(name, X, Y, Z, e); const r = { fr: e.fr, surf: 'wood', wear: .4 }; for (let i = 1; i < n; i++) b.box(.05, h - .06, .06, trim, x - w / 2 + w * i / n, y + .03, 0, r); b.box(w - .06, .045, .055, trim, x, y + h * (w > 1.9 ? .74 : .5), 0, r); return b; }; try { MOTEL.frame(b, q); } finally { b.mould = mould; } return;
    }
    if (q.dark || b.mat === 'in') return MOTEL.frame(b, { ...q, c: '#9b8d74' }); return LOOKS[look].frame(b, look === 'filling' ? { ...q, trim } : q);
  }
}
// cuts a passage out of a mound: what of g lies between x -w and w, under y h and before z 0 goes
export function passage(g, w, h) {
  const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv, ix = g.index, out = [], at = i => { const k = ix ? ix.getX(i) : i; return [p.getX(k), p.getY(k), p.getZ(k), n.getX(k), n.getY(k), n.getZ(k), u.getX(k), u.getY(k)]; };
  const cut = (l, a, s, v) => { const r = []; l.forEach((q, i) => { const e = l[(i + 1) % l.length], dq = (q[a] - v) * s, de = (e[a] - v) * s; if (dq >= 0) r.push(q); if (dq * de < 0) r.push(q.map((m, j) => m + (e[j] - m) * dq / (dq - de))); }); return r; }, keep = l => { for (let i = 1; i < l.length - 1; i++) out.push(l[0], l[i], l[i + 1]); };
  for (let i = 0, c = ix ? ix.count : p.count; i < c; i += 3) { let l = [at(i), at(i + 1), at(i + 2)]; if (l.every(q => q[2] < .01) || l.every(q => q[0] <= -w) || l.every(q => q[0] >= w) || l.every(q => q[1] >= h)) { keep(l); continue; } for (const [a, s, v] of [[0, -1, -w], [0, 1, w], [1, 1, h]]) { keep(cut(l, a, s, v)); l = cut(l, a, -s, v); } }
  const r = new T.BufferGeometry(); for (const [k, o, m] of [['position', 0, 3], ['normal', 3, 3], ['uv', 6, 2]]) r.setAttribute(k, new T.Float32BufferAttribute(out.flatMap(q => q.slice(o, o + m)), m)); r.setIndex(out.map((_, i) => i)); return r;
}
export const quiet = (b, f) => bones(b).quiet(f);      // f() with its solids and dice, but nothing to see
// the outer walls of a house: what f() builds, without its floor
export const outer = (b, f) => bones(b).walls(f).filter(s => s.k !== 'glass' && s.h > .25);
const beside = (b, s, e) => b.holes.some(h => { if (h.door < 0) return false; const k = new T.Vector3(h.x, 0, 0).applyMatrix4(h.m), co = Math.cos(s.ry), si = -Math.sin(s.ry); return Math.abs(Math.hypot(s.x + e * s.w / 2 * co - k.x, s.z + e * s.w / 2 * si - k.z) - h.w / 2) < .06; });
// a foot of concrete under the walls, a post or quoin at every corner, skirting in the rooms.   o: post: colour; skirt: colour or null; W: how wide the house is, H: how high, X: its middle; few: not at the back
export function trim(b, l, { post, skirt, W, H, X = 0, few }) {
  for (const s of l) b.group(s.x, F, s.z, s.ry, () => {
    const co = Math.cos(s.ry), z = s.d / 2, ends = [-1, 1].map(e => beside(b, s, e) ? .07 : 0), w = s.w - ends[0] - ends[1], m = (ends[0] - ends[1]) / 2, o = { fr: s.fr, wear: .5 }; if (s.y > F + .1 || w < .05 || few && co < -.9) return;
    b.mould('motelshell/kick', m, 0, z, { ...o, s: [w, 1, 1] }); if (skirt) b.in(() => b.mould('motelshell/skirt', m, 0, -z, { ...o, ry: PI, s: [w, 1, 1], tint: { skirt } }));
    if (Math.abs(co) > .9) for (const e of [-1, 1]) if (Math.abs(s.x - X + e * co * s.w / 2) > W / 2 - .03) { b.mould('motelshell/cornerkick', e * s.w / 2, 0, z, { ...o, mirror: e > 0 }); if (post) b.box(.14, H + .03, .14, post, e * (s.w / 2 - .048), .03, z - .048, { fr: s.fr, surf: 'wood', wear: .4, big: false }); }
  });
}
// a flat roof as bones.js makes it, in the looks of the motel's: gravel in tar, boards along its faces, a folded edge, a gutter at the back, boards from below (few: without these two)
export function roof(b, P, c, gone, { trim = c, line = '#cfc8b4', ceil = '#dcd8c8', few = false, gutter = true } = {}) {
  const K = bones(b); K.roof(P, c, gone); const { W, D, zc } = P, E = { tint: { trim, line, edge: '#bdb9aa' }, wear: { sheet: .42, bare: .35 } };
  for (const s of P.plates) b.group(s.x, s.y, s.z, 0, () => {
    const o = { fr: s.fr }, w = s.w + .008, out = s.d / 2 - 3.95; b.mould('motelshell/plate', 0, 0, 0, { ...o, s: [w, 1, s.d / 7.9], tint: { slab: '#8d7f69', gravel: dim(c, 1.05) }, wear: { wood: .6, concrete: .5, plastic: .5 } });
    for (const k of [0, PI]) b.group(0, 0, 0, k, () => b.mould('motelshell/eave', 0, 0, out, { ...E, ...o, s: [w, 1, 1] })); if (!few && gutter) b.mould('motelshell/gutter', 0, .035, -s.d / 2 - .025, { ...o, ry: PI, s: [w, 1, 1], wear: .45 });
    for (const e of [-1, 1]) if (Math.abs(s.x + e * s.w / 2) > W / 2 - .05) b.mould('motelshell/verge', e * s.w / 2, 0, 0, { ...E, ...o, ry: e * PI / 2, s: [s.d - .02, 1, 1] });
    b.in(() => few ? b.box(w, .02, s.d - .1, ceil, 0, -.02, 0, { ...o, surf: 'wood', wear: .3, grain: 2 }) : b.mould('motelshell/ceil', 0, -.008, 0, { ...o, s: [w, 1, (D - .38) / 7], tint: { board: ceil }, wear: { wood: .2, plain: .3 } }));
  });
  for (const s of P.rims) b.group(s.x, s.y, s.z, s.z > zc ? 0 : PI, () => { b.mould('motelshell/rim', 0, 0, 0, { ...E, fr: s.fr, s: [W + .17, 1, 1] }); for (const e of [-1, 1]) b.mould('motelshell/rimend', e * (W / 2 + .082), 0, 0, { ...E, fr: s.fr, mirror: e < 0 }); });
  return P;
}
// a rain pipe at the back, x from the middle of the house
export const rain = (b, l, x, c = '#9a9484') => { const s = l.find(s => Math.cos(s.ry) < -.9 && s.y < F + .1 && s.h > 2 && Math.abs(s.x - x) < s.w / 2); if (s) b.mould('motelshell/downpipe', clamp(x, s.x - s.w / 2 + .15, s.x + s.w / 2 - .15), F, s.z - s.d / 2 - .05, { ry: PI, fr: s.fr, tint: { steel: c }, wear: .45 }); };
// a board along the front of a flat roof gets a lip above and below
export const lips = (b, s, c) => b.group(s.x, s.y, s.z, s.ry, () => { b.box(s.w + .03, .05, s.d + .06, c, 0, s.h - .02, 0, { fr: s.fr, surf: 'sheet' }); b.box(s.w + .02, .04, s.d + .04, c, 0, -.02, 0, { fr: s.fr, surf: 'sheet' }); });
// the floor of small tiles of homes.js, dice and all, in squares twice as large: a quarter of the triangles
export function tiles(b, x, z, w, d, a, c, s) {
  const n0 = Math.ceil(w / s) * Math.ceil(d / s), k = []; for (let i = 0; i < n0; i++) k.push(b.r()); const n = Math.round(w / s / 2), m = Math.round(d / s / 2), P = [], C = [], A = new T.Color(a), B = new T.Color(c);
  for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const q = ((i + j) % 2 ? A : B).clone().multiplyScalar((.9 + .14 * k[(i * m + j) % n0]) * (i && j && i < n - 1 && j < m - 1 ? 1 : .88)), x0 = -w / 2 + w * i / n, z0 = -d / 2 + d * j / m, x1 = x0 + w / n, z1 = z0 + d / m; P.push(x0, 0, z0, x0, 0, z1, x1, 0, z1, x0, 0, z0, x1, 0, z1, x1, 0, z0); for (let e = 0; e < 6; e++) C.push(q.r, q.g, q.b); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); b.in(() => b.raw(g, x, F + .018, z, { surf: 'tile', wear: .45 }));
}
// at the end of a place: whose doors and switches it has; where the roof is gone its lamps are out, and the tubes lie on the floor
export function done(b, P) {
  for (const d of b.doors) d.look = b.look; for (const t of b.things) if (t.t === 'switch') t.state.look = b.look; if (!P?.hole?.at.length) return;
  const out = (x, y, z) => y > F + P.H - .5 && y < F + P.H + .1 && z < P.zf && z > P.zb && P.hole.at.some(X => Math.abs(x - X) < P.hole.w / 2 + .3); for (const m of b.models) { const e = m.m.elements; if (m.name.startsWith('mounted_fluorescent_lights') && out(e[12], e[13], e[14])) e[13] = F + .03; } for (const l of b.lamps) if (out(...l.p)) Object.assign(l, { bulb: 0, mode: 'off', power: 0 });
}
