// The way back from art/filed.js: a building becomes lines. Used by tools/bakeplace.mjs (a building drawn by code) and by the editor (what was moved, added, taken out).
//   pose(m) => { at, turn, tilt, grow } | { mat }      write(b, put) => lines without ids: `ref` names a line by what it is and where, and that is also how lines speak of each other until named() gives them their ids
//   put: { shape(g) => { of, c } | null, sign(d) => the drawing of a sign }
import * as T from 'three';
export const r4 = n => +(+n).toFixed(4) || 0, r5 = n => +(+n).toFixed(5) || 0;
const E = new T.Euler(), Q = new T.Quaternion(), P = new T.Vector3(), S = new T.Vector3(), M = new T.Matrix4(), round = (o, f = r4) => Array.isArray(o) ? o.map(f) : o;
const turned = q => { E.setFromQuaternion(q, 'YXZ'); const [x, y, z] = [E.x, E.y, E.z].map(r5); return { ...(y && { turn: y }), ...((x || z) && { tilt: [x, z] }) }; };
export function pose(m) {
  m.decompose(P, Q, S); const s = S.toArray().map(r5), o = { at: P.toArray().map(r4), ...turned(Q.clone()), ...(s.some(n => Math.abs(n - 1) > 1e-4) && { grow: s }) };
  M.compose(P, Q, S); if (M.elements.some((v, i) => Math.abs(v - m.elements[i]) > (i > 11 ? 2e-4 : 2e-3))) { const e = m.elements; return { mat: [e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]].map(r5) }; } return o;
}
export const stood = d => ({ at: d.p.map(r4), ...turned(Q.set(...d.q).clone()) });
// a colour as a string if it is one that a string can say; what is brighter than white keeps its three numbers
export const paint = c => { if (c === undefined || c === null || typeof c === 'string' || typeof c === 'number' || Array.isArray(c)) return c; if (!c.isColor) return undefined; const h = '#' + c.getHexString(), q = new T.Color(h); return Math.max(Math.abs(q.r - c.r), Math.abs(q.g - c.g), Math.abs(q.b - c.b)) < .004 ? h : [c.r, c.g, c.b].map(r4); };
const tidy = o => { const n = {}; for (const k in o) if (o[k] !== undefined && typeof o[k] !== 'function') n[k] = o[k]; return n; };
const plain = o => o === undefined ? undefined : JSON.parse(JSON.stringify(o, (k, v) => v?.isColor ? paint(v) : typeof v === 'number' && !Number.isInteger(v) ? r4(v) : v));
// what a seed turns into: keys are called 'k' + seed
export const seedless = (o, seed) => typeof o === 'string' ? o.startsWith('k' + seed) ? 'k$seed' + o.slice(String(seed).length + 1) : o : Array.isArray(o) ? o.map(v => seedless(v, seed)) : o && typeof o === 'object' ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, seedless(v, seed)])) : o;
const LISTS = { props: 'prop', things: 'thing', seats: 'seat', hangs: 'hang', rigs: 'rig' };
export const KNOWN = new Set(['kits', 'solids', 'doors', 'spots', 'zones', 'lamps', 'ladders', 'things', 'props', 'seats', 'cars', 'opens', 'signs', 'gates', 'big', 'models', 'serves', 'slabs', 'holes', 'bands', 'rigs', 'hangs', 'furn', 'earths', 'seed', 'ctx', 'mat', 'part', 'kin', 'furnish', 'surf', 'owned', 'settled', 'merged', 'sheet', 'r', 'skin', 'filed', 'missing', 'where']);
export function write(b, put, fresh = {}) {
  const out = [], names = new Map(), seen = new Map(), lost = [], call = (d, key) => { const n = (seen.get(key) || 0) + 1; seen.set(key, n); const s = n > 1 ? key + '~' + n : key; if (d) names.set(d, s); return s; }, add = (d, l, more = '') => { l = tidy(l); const at = d && b.where?.get(d) /* made by which spot of the code: tools/bakeplace.page.js */; l.ref = call(d, at ? l.t + '|' + at : [l.t, l.key ?? l.of ?? '', (l.at || []).map(n => n.toFixed(2)).join(), more].join('|')); out.push(l); return l; }, of = d => names.get(d), S = o => seedless(plain(o), b.seed), solid = i => i === undefined ? undefined : i < 0 ? '-' : of(b.solids[i]) ?? '-';
  for (const d of b.solids) add(d, { t: 'solid', size: [d.w, d.h, d.d].map(r4), ...stood(d), k: d.k, c: paint(d.c), ci: paint(d.ci), m: d.m, bare: d.bare }, [d.w, d.h, d.d].map(n => n.toFixed(2)).join());
  for (const d of b.furn) add(d, { t: 'furn', ...(d.f === 'real' ? { of: d.a[0], ...(d.a[1] && { a: d.a }) } : { of: d.f, f: d.f, a: plain(d.a) }), ...stood(d), in: d.in || undefined, ajar: plain(d.ajar) });
  for (const d of b.doors) { const { p, q, ...o } = d; add(d, { t: 'door', ...stood(d), o: S(tidy(o)) }); }
  for (const d of b.lamps) { const { p, mesh, ...o } = d; add(d, { t: 'lamp', at: p.map(r4), o: S(tidy(o)) }); }
  const far = new Set(b.big), behind = new Set(b.big.map(g => g.of).filter(Boolean)), groups = new Map();
  for (const k in b.kits) for (const g of b.kits[k]) { if (g.earth) continue; if (g.part && g.cast) { const q = groups.get(g.part); if (q) { q.push([k, g]); continue; } const l = [[k, g]]; groups.set(g.part, l); } const kin = g.kin || undefined, fr = solid(g.fr), big = far.has(g) || behind.has(g) ? 1 : undefined; const L = put.part(k, g); if (!L) { lost.push(k + ' ' + (g.name || g.type)); continue; } L.fr = fr; L.kin = kin; L.big = big; L.order = out.length; add(g, L); g.out = L; }
  for (const l of groups.values()) { const f = l.find(([k]) => k[0] === 'f') || l[0]; f[1].out.kit = f[0]; if (l.some(([, g]) => far.has(g) || behind.has(g))) f[1].out.big = 1; }
  for (const g of b.big) if (!g.out && !g.of && !g.earth) { const L = put.far(g); if (L) add(g, L); }
  for (const d of b.models) add(d, { t: 'model', of: d.name.split('#')[0], ...pose(d.m), in: d.in ? 1 : undefined, solid: d.solid && of(d.solid) });
  for (const k in LISTS) for (const d of b[k]) { const { li, ...state } = d.state || {}; add(d, { t: LISTS[k], of: d.t, ...stood(d), state: d.state && Object.keys(state).length ? S(state) : undefined, li: li !== undefined ? of(b.lamps[li]) : undefined }); }
  for (const d of b.serves) if (d) add(d, { t: 'shop', of: d.kind, ...stood(d), state: d.state && Object.keys(d.state).length ? S(d.state) : undefined });
  for (const d of b.signs) { const o = tidy({ fg: paint(d.fg), bg: paint(d.bg), font: d.font, lit: d.lit || undefined, border: d.border || undefined, tilt: d.tilt || undefined, under: d.under, letters: d.letters, words: d.words }); add(d, { t: 'sign', ...put.sign(d), size: [d.w, d.h].map(r4), ...pose(d.m), o, fr: Object.getOwnPropertyDescriptor(d, 'fr')?.get && d.fr >= 0 ? solid(d.fr) : undefined /* nailed to that one; the others find the nearest by themselves */ }); }
  for (const d of b.cars) { const { p, q, ...o } = d; add(d, { t: 'car', ...stood(d), o: S(tidy(o)) }); }
  for (const d of b.ladders) add(d, { t: 'ladder', at: d.p.map(r4), n: d.n.map(r4), h: d.h, fr: d.fr >= 0 ? solid(d.fr) : undefined });
  const inside = d => d.inside ? of(b.furn[d.inside - 1]) : undefined; for (const d of b.zones) add(d, { t: 'loot', of: d.table, at: d.p.map(r4), k: r4(d.k), front: round(d.front || undefined), inside: inside(d) });
  for (const d of b.spots) if (!b.zones.includes(d)) add(d, { t: 'put', of: d.table.replace(/^=/, ''), at: d.p.map(r4), turn: r5(d.ry || 0) || undefined, state: d.state && Object.keys(d.state).length ? S(d.state) : undefined, inside: inside(d) });
  for (const d of b.holes) { const { m, door, ...o } = d; add(d, { t: 'hole', ...pose(m), o: { ...S(tidy(o)), ...(door >= 0 && { door: of(b.doors[door]) }) } }); }
  for (const d of b.opens) add(null, { t: 'open', at: d.slice(0, 3).map(r4), a: r4(d[3]) }); for (const d of b.gates) add(d, { t: 'gate', at: d.p.map(r4), n: d.n.map(r4), w: r4(d.w), vault: d.vault });
  for (const d of b.slabs) { const { m, k, ...o } = d, N = 9; add(d, { t: 'slab', ...pose(m), o: S(tidy(o)), lay: k && Array.from({ length: N * N }, (_, i) => r4(k((i % N / (N - 1) - .5) * d.w, (Math.floor(i / N) / (N - 1) - .5) * d.d))) }); }
  for (const e of b.earths) add(null, { t: 'ground', of: e.name, o: plain(e.o) });
  for (const k in b) if (!KNOWN.has(k) && typeof b[k] !== 'function' && b[k] !== undefined && JSON.stringify(b[k]) !== JSON.stringify(fresh[k])) add(null, { t: 'set', k, v: S(b[k]) }, k); for (const k in b) if (typeof b[k] === 'function' && !(k in fresh) && !['deal'].includes(k)) lost.push('function ' + k); if (b.bands.length) lost.push(b.bands.length + ' bands');
  return { lines: out, lost };
}
// ids, and everything that speaks of another line by its ref says its id. have: ids already taken
export const SHORT = { solid: 's', furn: 'm', door: 'd', lamp: 'l', part: 'p', far: 'f', model: 'o', prop: 'k', thing: 't', seat: 'b', hang: 'h', rig: 'r', shop: 'v', sign: 'w', car: 'c', ladder: 'e', loot: 'z', put: 'y', hole: 'x', open: 'i', gate: 'g', slab: 'a', ground: 'q', set: 'n' };
export const fresh = (t, taken) => { const s = SHORT[t] || 'u'; let n = (taken.top ||= {})[s] || 0; do n++; while (taken.has(s + n)); taken.top[s] = n; taken.add(s + n); return s + n; };
const REFS = ['fr', 'solid', 'li', 'inside'];
export function named(lines, taken = new Set(), outer = new Map()) {
  const ids = new Map(outer); for (const L of lines) if (L.ref) { const id = L.id || fresh(L.t, taken); ids.set(L.ref, id); L.id = id; } const fix = o => { for (const k of REFS) if (typeof o[k] === 'string' && o[k] !== '-') o[k] = ids.get(o[k]) ?? (k === 'fr' ? '-' : undefined); if (o.o?.door) o.o = { ...o.o, door: ids.get(o.o.door) }; return o; };
  return lines.map(L => { const { ref, key, order, id, t, ...r } = L; fix(r); if (r.alt) r.alt = r.alt.map(([v, is, d]) => [v, is, fix({ ...d })]); return tidy({ id, t, ...r }); });
}
export { text } from './filelines.js';
