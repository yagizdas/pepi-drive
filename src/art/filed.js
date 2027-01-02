// Buildings that are files: src/art/places/. One line is one piece, with a name (id) it keeps for good. tools/bakeplace.mjs made them out of the buildings drawn by code; since then the file is the building, and the editor (mods/arrange.js) changes its lines.
//   motel.json       the building      motel+2.json   another one of the same kind: each place by the road gets one of them (`which`)      motel.left.json   a kind of room, for every building of that kind (motel.left+2.json: another one of it)      shapes/motel.json   the forms of pieces that are not moulds, and the drawings on signs
// A line: { id, t, ... }
//   at, turn, tilt [x, z], grow [x, y, z]   where it is, as in art/arranged.js; mat: all of it at once, for what is skewed. What stands in a room is measured from the corner of that room
//   part { of: 'motelfit/curtain' (art/moulds.js) | '#3f' (a shape), kit, fr: the solid it breaks with ('-': none), tint, wear, grain, flip, surf, c: its colour, big, kin }      far { of, c }   only seen from far away      solid { size, k, c, ci, m, bare }
//   model, furn, prop, thing, seat, shop, hang, rig, door, lamp, ladder, car, sign, loot, put   the lists of the builder (art/buildings.js)      hole, open, gate, slab, set, ground   what the building knows about itself
//   lie: [x, z]   it stands on the land, as high as that is there; edge: 1   it stands by the road and goes with it. The ground around a house is a shape in which every corner does that by itself (`settle`)
//   bend: [x, z]   it goes with the bends of the road and is turned with it, around that spot; bend: [x]   it is only moved, as far as the road is in front of x. lean: [a, b]   on a slope it leans with the land (a: along the road, b: across), around `lie`
//   alt: [['u3&u7', '1&0', ...]]   both at once
//   roll { k, sit: { robbed: 1 } }   dice: how likely 1 is, and in which situation it is different      pick { n }   one of n, for instance a colour
//   slot { at, size, from }   here comes a room: one of motel.*.json, never the same twice
//   alt: [[what, is, changes], ...]   in any line: if the dice `what` show `is`, or what is 'sit' and that is going on, or what is a slot and that room is in it, then these fields are different. null: without it. `what` may also be 'fuel' (0: none here) or 'flow' (-1: on the other side of the road). gone: 1: the piece is not there
import * as T from 'three'; import { inflateSync } from 'three/examples/jsm/libs/fflate.module.js'; import { FILES, SHAPES } from 'placefiles';
import { FLAT, GROUNDS, alpha } from './buildings.js'; import { cast } from './moulds.js'; import { weave } from './fabric.js'; import { framed } from './models.js'; import { respelled, heavy, wordsOf } from './respell.js'; import { hash, clamp } from '../lib.js'; import { pose } from './fileout.js';

/* ---------- which files there are. The editor lays its own lines over them ---------- */
const kindOf = n => n.split(/[+.]/)[0], all = new Map(Object.entries(globalThis.PEPI_ARRANGE?.files || FILES));
const bytes = s => { if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < a.length; i++) a[i] = t.charCodeAt(i); return a; }, unpack = s => JSON.parse(new TextDecoder().decode(inflateSync(bytes(s))));
export const files = { get: n => { const l = all.get(n); if (typeof l !== 'string') return l; const o = unpack(l); all.set(n, o); return o; }, set: (n, lines) => { lines ? all.set(n, lines) : all.delete(n); }, names: () => [...all.keys()], of: kind => [...all.keys()].filter(n => kindOf(n) === kind && !n.includes('.')).sort(), rooms: kind => [...all.keys()].filter(n => n.startsWith(kind + '.')).sort(), kinds: () => [...new Set([...all.keys()].map(kindOf))] };
export const sortOf = n => n.split('.')[1]?.split('+')[0];      // motel.left+2 is a `left`
const code = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
export const dice = (seed, name) => { const h = code(name); return hash(h & 0xffff, h >>> 16, Math.floor(seed)); };
// The one with the highest dice: when somebody adds another building, only those places change that get the new one
export const best = (seed, l) => l.reduce((a, n) => a === null || dice(seed, n + '?') > dice(seed, a + '?') ? n : a, null);
export const which = (kind, seed) => best(seed, files.of(kind));

/* ---------- shapes and drawings ---------- */
const forms = new Map(), thawed = new Set(), thaw = k => {             // '#motel.3f' => what bare() takes, '~motel.3f' => the calls of a drawing. Those of one building at a time
  const S = SHAPES[k]; if (S) { const b = inflateSync(bytes(S.d)).buffer; for (const [id, at, n, i, q, col, wide, more] of S.shapes) forms.set('#' + id, { b, at, n, i, q, col, wide, more }); const D = unpack(S.signs); for (const id in D) forms.set('~' + id, D[id]); } };
export const form = id => { const k = id.slice(1, id.indexOf('.')); if (!thawed.has(k)) { thawed.add(k); thaw(k); } return forms.get(id); };
// The bytes of a shape, in this order: position (3 x 16 bit, steps of q), normal (3 x 8), colour (3 or 4 x 16, parts of `col`) as columns, `more` (other attributes, 32 bit), corners (16 bit)
export function bare(id, c = [1, 1, 1]) {
  const s = form(id); if (!s) return null; const g = new T.BufferGeometry(), { b, n, i, q, col, wide, more } = s; let at = s.at; const two = (k, f) => { const a = new Int16Array(b.slice(at, at += n * k * 2)), o = new Float32Array(n * k); for (let j = 0; j < n * k; j++) o[j] = f(a[j], j % k); return o; };
  g.setAttribute('position', new T.BufferAttribute(two(3, v => v * q), 3)); const N = new Int8Array(b.slice(at, at += n * 3)); at += at & 1; g.setAttribute('normal', new T.BufferAttribute(Float32Array.from(N, v => v / 127), 3));
  g.setAttribute('color', new T.BufferAttribute(two(wide, (v, j) => v / 32000 * (j < 3 ? c[j] : 1) * col), wide)); for (const [k, size] of more) { g.setAttribute(k, new T.BufferAttribute(new Float32Array(b.slice(at, at += n * size * 4)), size)); } if (i) g.setIndex(new T.BufferAttribute(new Uint16Array(b.slice(at, at += i * 2)), 1)); return g;
}
const drawn = new Map();
function drawing(id) {                                                  // { w, h, ops: [[name, ...], ...] }: '=x' sets, '@n' is a gradient made before, 'spell' is a word whose letters are the next n calls
  if (drawn.has(id)) return drawn.get(id); const S = form(id); const f = !S ? () => {} : (g, w, h) => { const made = [], val = v => typeof v === 'string' && v[0] === '@' ? made[+v.slice(1)] : v; g.save(); g.scale(w / S.w, h / S.h); for (let i = 0; i < S.ops.length; i++) { const [k, ...a] = S.ops[i]; if (k[0] === '=') g[k.slice(1)] = val(a[0]); else if (k === 'spell') { if (g.spell?.(...a.slice(1))) i += a[0]; } else if (k === 'stop') made[a[0]].addColorStop(a[1], a[2]); else if (k.startsWith('create')) made.push(g[k](...a)); else g[k](...a); } g.restore(); };
  drawn.set(id, f); return f;
}
const said = new Map();
export function words(L) { if (L.heavy) { const k = JSON.stringify(L.heavy); if (!said.has(k)) said.set(k, heavy(...L.heavy)); return said.get(k); } if (L.of[0] !== '~') return L.of.startsWith('\\') ? L.of.slice(1) : L.of; const f = drawing(L.of); if (!L.words) return f; const k = L.of + JSON.stringify(L.words); if (!said.has(k)) said.set(k, respelled(f, (t, i) => L.words[i])); return said.get(k); }

/* ---------- the land, the road and the sand, where this place stands ---------- */
// how much further out than usual the edge of the road is, in front of x
const verge = ({ ctx: { off, roadW, road } }, x) => { const r = road(x); return (Math.abs(r - off) < 5 || Math.abs(x) > 20 ? r : off) - roadW / 2 - (off - 3.5); };
const stand = (b, e, [x, y, z]) => { const out = e.edge ? e.edge * verge(b, e.lie?.[0] ?? e.at?.[0] ?? e.mat[3]) : 0; return [x, y + (e.lie ? b.ctx.ground(e.lie[0], e.lie[1] + out) : 0), z + out]; };
function settle(g, b) {
  const { position: P, color: K, aL, aR, aS, aB } = g.attributes, s = new T.Color(b.ctx.sand); for (let i = 0; i < P.count; i++) { if (aB) P.setZ(i, P.getZ(i) + aB.getX(i) * (b.ctx.road(P.getX(i)) - b.ctx.off)); if (aR) P.setZ(i, P.getZ(i) + aR.getX(i) * verge(b, P.getX(i))); if (aL) P.setY(i, P.getY(i) + aL.getX(i) * Math.max(-.6, b.ctx.ground(P.getX(i), P.getZ(i)))); if (aS) { const k = aS.getX(i); K.setXYZ(i, K.getX(i) + k * s.r, K.getY(i) + k * s.g, K.getZ(i) + k * s.b); } }
  for (const k of ['aL', 'aR', 'aS', 'aB']) g.deleteAttribute(k); if (aL) g.computeVertexNormals();
}

/* ---------- where something is ---------- */
const E = new T.Euler(), Q = new T.Quaternion(), V = new T.Vector3(), ONE = new T.Vector3(1, 1, 1), B3 = new T.Vector3();
const turnOf = L => Q.setFromEuler(E.set(L.tilt?.[0] || 0, L.turn || 0, L.tilt?.[1] || 0, 'YXZ'));
export const matOf = (L, dx = [0, 0, 0]) => { const m = new T.Matrix4(); if (L.mat) m.set(...L.mat, 0, 0, 0, 1); else m.compose(V.set(...L.at || [0, 0, 0]), turnOf(L), L.grow ? B3.set(...L.grow) : ONE); m.elements[12] += dx[0]; m.elements[13] += dx[1]; m.elements[14] += dx[2]; return m; };
// Where a piece of the long rows beside the road goes, from a straight level road to this one. Gives the piece as it stands here, and the way there, so that an edit finds the way back (fold.js)
const UPRIGHT = new T.Vector3(0, 1, 0), SPOTS = new Set(['loot', 'put', 'lamp', 'ladder', 'open', 'gate']), shiftM = (x, y, z) => new T.Matrix4().makeTranslation(x, y, z);
function carried(b, e, at0) {
  const { road, off, ground } = b.ctx, [ax, az] = e.bend, s = road(ax) - off, turn = az === undefined ? 0 : -Math.atan2(road(ax + 1) - road(ax), 1), M = turn ? shiftM(ax, 0, az + s).multiply(new T.Matrix4().makeRotationY(turn)).multiply(shiftM(-ax, 0, -az)) : shiftM(0, 0, s);
  if (e.lie) { const p = new T.Vector3(e.lie[0], 0, e.lie[1]).applyMatrix4(M), D = .9; M.premultiply(shiftM(0, ground(p.x, p.z), 0)); if (e.lean && !SPOTS.has(e.t)) { const g = (ground(p.x + D, p.z + road(p.x + D) - road(p.x)) - ground(p.x - D, p.z + road(p.x - D) - road(p.x))) / D / 2, y = ground(p.x, p.z), q = new T.Quaternion().setFromUnitVectors(UPRIGHT, new T.Vector3(-g * e.lean[0], 1, -g * e.lean[1]).normalize()); M.premultiply(shiftM(-p.x, -y, -p.z)).premultiply(new T.Matrix4().makeRotationFromQuaternion(q)).premultiply(shiftM(p.x, y, p.z)); } }
  const n = { ...e }; for (const k of ['at', 'turn', 'tilt', 'grow', 'mat']) delete n[k]; if (SPOTS.has(e.t)) { n.at = new T.Vector3(...e.at).applyMatrix4(M).toArray(); if (e.turn || turn) n.turn = (e.turn || 0) + turn; if (e.tilt) n.tilt = e.tilt; if (e.front) n.front = new T.Vector3(...e.front).applyMatrix4(M).toArray(); } else Object.assign(n, pose(M.clone().multiply(matOf(e)))); const dx = [...at0]; dx.M = M; return [n, dx];
}
const spot = (L, dx) => ({ p: [L.at[0] + dx[0], L.at[1] + dx[1], L.at[2] + dx[2]], q: turnOf(L).toArray() }), move = (p, dx) => [p[0] + dx[0], p[1] + dx[1], p[2] + dx[2]];
export const colour = c => Array.isArray(c) ? new T.Color(...c) : c;

// how often that piece of a building is there, among all that have this file and, for a room, this room
export function share(b, d, n = 150) { const L = d.line, G = b.filed.groups.find(g => g.file === d.home.file && g.pre === d.home.pre); if (!G || !L.alt) return L.gone ? 0 : 1; const dies = new Map(G.lines.filter(L => L.t === 'roll' || L.t === 'pick').map(L => [L.id, L])), kinds = files.rooms(kindOf(b.filed.name)); let k = 0; for (let s = 1; s <= n; s++) { let gone = L.gone; for (const [w, x, c] of L.alt) { if (!('gone' in c)) continue; const one = w => { const D = dies.get(w), r = D ? dice(s, G.pre + w) : 0, is = !D ? w === 'sit' ? 'quiet' : sortOf(kinds[Math.floor(dice(s, w) * kinds.length)]) : D.t === 'roll' ? +(r < D.k) : Math.floor(r * D.n); return is; }; if ((w.includes('&') ? w.split('&').map(one).join('&') : one(w)) === x) gone = c.gone; } if (!gone) k++; } return k / n; }

/* ---------- a file becomes a building: b as its function in code would leave it ---------- */
const LISTS = { prop: 'props', thing: 'things', seat: 'seats', hang: 'hangs', rig: 'rigs' };
export function pour(b, name) {
  const kind = kindOf(name), seed = Math.floor(b.seed || 0), sit = b.ctx.sit, main = files.get(name), slots = main.filter(L => L.t === 'slot'), inside = {}, left = files.rooms(kind); for (const s of slots) { const from = s.from ? left.filter(n => s.from.includes(sortOf(n))) : left, n = b.ctx.rooms?.[s.id] || best(seed, (from.length ? from : left).map(n => n + '/' + s.id))?.split('/')[0]; if (n) { inside[s.id] = n; if (left.length > 1) left.splice(left.indexOf(n), 1); } }
  const groups = [{ file: name, lines: main, dx: [0, 0, 0], pre: '' }, ...slots.filter(s => inside[s.id]).map(s => ({ file: inside[s.id], lines: files.get(inside[s.id]) || [], dx: s.at, pre: s.id + '/', slot: s }))], own = s => typeof s === 'string' ? s.replaceAll('$seed', String(b.seed)) : Array.isArray(s) ? s.map(own) : s && typeof s === 'object' ? Object.fromEntries(Object.entries(s).map(([k, v]) => [k, own(v)])) : s;
  let parts = 0; const no = new Map(); b.filed = { name, inside, groups }; b.roomAt = (x, z) => groups.find(({ slot: s }) => s && x > s.at[0] && x < s.at[0] + s.size[0] && z > s.at[2] && z < s.at[2] + s.size[2]);
  for (const G of groups) { const v = new Map(); for (const L of G.lines) if (L.t === 'roll') v.set(L.id, dice(seed, G.pre + L.id) < (L.sit?.[sit] ?? L.k) ? 1 : 0); else if (L.t === 'pick') v.set(L.id, Math.floor(dice(seed, G.pre + L.id) * L.n)); const is = k => k.includes('&') ? k.split('&').map(is).join('&') : k === 'sit' ? sit : k === 'fuel' ? b.ctx.fuel ? 1 : 0 : k === 'flow' ? b.ctx.flow < 0 ? -1 : 1 : inside[k] ? sortOf(inside[k]) : v.get(k);
    G.now = []; for (const L of G.lines) { let e = L; if (L.alt) { let n = null; for (const [k, x, d] of L.alt) if (is(k) === x) { n ||= { ...L }; for (const f in d) if (d[f] === null) delete n[f]; else n[f] = d[f]; } if (n) e = n; } if (!e.gone && (!b.ctx.only || b.ctx.only(L, G))) { let dx = G.dx; if (e.bend) [e, dx] = carried(b, e, G.dx); else if (e.lie || e.edge) dx = stand(b, e, G.dx); G.now.push([L, e, { file: G.file, dx, pre: G.pre }]); } } }
  // first what others refer to by its name: solids, furniture, doors, lamps
  const each = (types, f) => { for (const G of groups) for (const [L, e, home] of G.now) if (types.includes(e.t)) { const d = f(e, home.dx, G); if (d) { d.line = L; d.home = home; } } }, mark = (G, e, n) => no.set(G.pre + e.id, n), ref = (G, id) => no.get(G.pre + id) ?? no.get(id);
  each(['solid'], (e, dx, G) => { const d = { w: e.size[0], h: e.size[1], d: e.size[2], ...spot(e, dx), k: e.k, c: colour(e.c), m: e.m, bare: e.bare }; if (e.ci !== undefined) d.ci = colour(e.ci); mark(G, e, b.solids.length); b.solids.push(d); return d; });
  each(['furn'], (e, dx, G) => { const d = { f: e.f || 'real', a: structuredClone(e.a || [e.of, 0]), ...spot(e, dx), in: e.in || 0, ajar: e.ajar }; mark(G, e, b.furn.length); b.furn.push(d); return d; });
  each(['door'], (e, dx, G) => { const d = { ...own(e.o), ...spot(e, dx) }; mark(G, e, b.doors.length); b.doors.push(d); return d; });
  each(['lamp'], (e, dx, G) => { const d = { ...own(e.o), p: move(e.at, dx) }; if (G.slot && e.sw !== undefined) d.sw = G.pre + e.sw; mark(G, e, b.lamps.length); b.lamps.push(d); return d; });
  for (const G of groups) { for (const [L, e, home] of G.now) { const { dx } = home;
    const tag = d => { d.line = L; d.home = home; return d; }, like = () => tag({ t: e.of, state: own(e.state || {}), ...spot(e, dx) });
    if (e.t === 'part') {
      const M = matOf(e, dx), flat = Object.hasOwn(FLAT, e.kit), add = (g, k) => { g.applyMatrix4(M); if (e.fr !== undefined) { const n = e.fr === '-' ? -1 : ref(G, e.fr); if (n !== undefined) g.fr = n; } g.kin = e.kin ? G.pre + e.kin : 0; tag(g); g.at0 = M; if (FLAT[k]) alpha(g); (b.kits[k] ||= []).push(g); if (e.big) { if (g.attributes.aM) { const f = g.index ? g.toNonIndexed() : g.clone(); for (const a of ['aM', 'aG']) f.deleteAttribute(a); b.big.push(Object.assign(f, { of: g })); } else b.big.push(g); } };
      if (e.of[0] === '#') { const g = bare(e.of, e.c); if (!g) continue; if (['aL', 'aR', 'aS', 'aB'].some(k => g.attributes[k])) settle(g, b); if (e.surf && !flat) weave(g, e.surf, e.wear, e.grain); g.part = ++parts; add(g, e.kit); }
      else { const tint = {}; for (const k in e.tint) tint[k] = colour(e.tint[k]); const c = cast(e.of, { tint, wear: e.wear, grain: e.grain, mirror: !!e.flip }), n = ++parts, letter = e.of.includes('/l_'); for (const k in c) { const g = c[k]; g.name = e.of; g.part = n; if (letter) g.pose = M; add(g, k === 'fab' ? e.kit : k); } }
    } else if (e.t === 'far') { const g = bare(e.of, e.c); if (g) { g.applyMatrix4(matOf(e, dx)); tag(g); b.big.push(g); } }
    else if (e.t === 'model') { const d = tag({ name: framed(e.of, Math.floor(dice(seed, G.pre + e.id) * 97)), m: matOf(e, dx), in: !!e.in }); b.models.push(d); const s = e.solid && ref(G, e.solid); if (s !== undefined && s !== '') d.solid = b.solids[s]; }
    else if (LISTS[e.t]) { const d = like(); if (e.li && ref(G, e.li) !== undefined) d.state.li = ref(G, e.li); b[LISTS[e.t]].push(d); }
    else if (e.t === 'shop') { const { t, ...d } = like(); b.serves.push(tag({ kind: t, ...d })); }
    else if (e.t === 'sign') { const said = words(e), d = tag({ text: typeof said === 'string' ? said.replaceAll('$next', b.ctx.next) : said, w: e.size[0], h: e.size[1], font: 'bold', fg: '#33302e', bg: null, ...e.o, m: matOf(e, dx), ...(e.heavy && { heavy: e.heavy }), ...(e.words && { said: drawing(e.of), now: () => wordsOf(drawing(e.of), ...e.size).map((s, i) => e.words[i] ?? s).join('\n') }) }), n = e.fr && ref(G, e.fr); if (n !== undefined && n !== '') Object.defineProperty(d, 'fr', { get: () => n, set() {}, enumerable: true }); b.signs.push(d); }
    else if (e.t === 'car') b.cars.push(tag({ ...own(e.o), ...spot(e, dx) }));
    else if (e.t === 'ladder') b.ladders.push(tag({ p: move(e.at, dx), n: e.n, h: e.h, fr: e.fr ? ref(G, e.fr) ?? -1 : -1 }));
    else if (e.t === 'loot' || e.t === 'put') { const k = e.k ?? 1, sure = e.t === 'put', roll = dice(seed, G.pre + e.id), s = tag({ table: sure ? '=' + e.of : e.of[0] === '=' ? e.of : e.of, what: e.t + ':' + e.of, k, roll, seed: sure ? 1 : Math.floor(dice(seed, G.pre + e.id + '!') * 1e9), p: move(e.at, dx), ...(sure && { state: own(e.state || {}) }), ...(e.front && { front: move(e.front, dx) }), ...(e.inside && ref(G, e.inside) !== undefined && { inside: ref(G, e.inside) + 1 }), ry: e.turn || 0, ...(e.wide !== undefined && { wide: e.wide }), ...(e.tilt && { pose: turnOf(e).toArray() }), ...(e.mine && { exact: 1, mine: 1 }) }); if (sure && k >= 1) { delete s.what; delete s.k; } else b.zones.push(s); if (roll < k) b.spots.push(s); }
    else if (e.t === 'hole') { const { door, ...o } = e.o; b.holes.push(tag({ ...o, m: matOf(e, dx), door: door ? ref(G, door) ?? -1 : -1 })); }
    else if (e.t === 'open') b.opens.push([...move(e.at, dx), e.a]); else if (e.t === 'gate') b.gates.push(tag({ p: move(e.at, dx), n: e.n, w: e.w, ...(e.vault && { vault: 1 }) }));
    else if (e.t === 'slab') { const o = { ...e.o }, K = e.lay; if (K) { const n = Math.sqrt(K.length); o.k = (x, z) => { const u = clamp(x / o.w + .5) * (n - 1), v = clamp(z / o.d + .5) * (n - 1), i = Math.min(n - 2, Math.floor(u)), j = Math.min(n - 2, Math.floor(v)), f = u - i, h = v - j, K1 = a => K[a] * (1 - f) + K[a + 1] * f; return K1(j * n + i) * (1 - h) + K1((j + 1) * n + i) * h; }; } b.slabs.push(tag({ ...o, m: matOf(e, dx) })); }
    else if (e.t === 'set') b[e.k] = own(structuredClone(e.v)); else if (e.t === 'ground') b.earth(e.of, e.o);
  } }
  b.surf = null; return b;
}
// The building of a kind that has a file is the file. How it was drawn by code stays there, as `code`, for tools/bakeplace.mjs
export const swap = lists => { for (const l of lists) for (const k of files.kinds()) { const d = l[k]; if (!d?.inner || d.code) continue; d.code = d.inner; d.inner = b => pour(b, files.get(b.ctx.file) ? b.ctx.file : which(k, b.seed)); } };
