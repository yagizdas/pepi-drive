// What somebody changed in the buildings by hand (npm run edit, mods/arrange.js). The list is arranged.json, one line each. `in`: the kind of place, `what`: 'furn:sofa_02', 'model:wall_clock', 'sign:LAUNDRY' ...
//   { in, what, at: [x, y, z] }   the one nearest to that spot is taken out, in every place of that kind. only: 1: there was no other like it, so a single one counts wherever it stands (what lies by the road follows its bends)
//   { ..., by: [x, y, z], turn }   it is not taken out but moved by that much, and turned     { in, what, all: 1 }   every one of them out     { in, what, at, add: 1, turn, room }   a new one: furn or model
// What comes by chance is changed in the same way: 'loot:tools' (something from that table in mods/places.js or mods/items.js), 'put:wrench' (exactly that), 'car:any', 'cargo:any', and 'cargo:front', the cargo somebody left in front of a house
//   { ..., k }   how likely, 0 to 1, and then it is never empty     { ..., as: 'loot:food' }   something else comes there     { in, what, at, add: 1, k, turn }   a new spawner     { in, 'sign:...', at, text }   other words on a sign
// Nothing is taken out of the lists of a place: saved trips know furniture by its number. It is only marked (`cut`), and whoever draws or brings it passes it over. New ones go to the end.
//   CUTS  the list      pieces(b) => all that can be changed: { what, key: its name in a saved trip (things of their own), d: its entry in b, m: where (frame of the place), box }
//   found(l, c) => those of l that c means      shift(b, x, by, turn)      sow(p), before the promises, and trim(p), after them: called once for every place, before anything of it is drawn
import * as T from 'three'; import LIST from './arranged.json'; import { SIZE } from './models.js'; import { REAL, sizeOf } from './real.js'; import { FLAT } from './buildings.js'; import { alters } from './arrangedfile.js'; import { hash } from '../lib.js';
// 'part:workdecor/compressor', 'part:box': what is merged into the building, by its name in art/moulds or else its shape; size: how big it is, so that a pipe is not taken for the board beside it. Can only be taken out
// 'rig:', 'door:', 'shop:': moving parts, doors, machines
export const CUTS = [...(globalThis.PEPI_ARRANGE?.list || LIST)];
const REACH = .5, ONE = new T.Vector3(1, 1, 1), UP = new T.Vector3(0, 1, 0), LIGHT = /lamp|light|lantern|chandelier|fluorescent/i, at = d => new T.Matrix4().compose(new T.Vector3(...d.p), new T.Quaternion(...d.q), ONE), v = new T.Vector3(), q = new T.Quaternion();
const around = (w, h, d) => new T.Box3(new T.Vector3(-w / 2, 0, -d / 2), new T.Vector3(w / 2, h, d / 2));
const CHANCE = /^(loot|put|car|cargo):/, spotsOf = b => [...new Set([...b.zones, ...b.spots])], cube = new T.Box3(new T.Vector3(-.15, -.05, -.15), new T.Vector3(.15, .25, .15));
function list(b) {
  const l = [], own = (list, k, what) => list?.forEach((d, i) => { const n = d && what(d); if (n) l.push({ what: n, key: k + i, d, m: at(d), box: null }); });
  for (const d of b.models) { const n = d.name.split('#')[0]; l.push({ what: 'model:' + n, d, m: d.m, box: around(...SIZE[n]) }); }
  for (const d of b.signs) l.push({ what: 'sign:' + (typeof (d.said ?? d.text) === 'string' ? (d.said ?? d.text).replace(/\s+/g, ' ').slice(0, 60) : 'picture'), d, m: d.m, box: new T.Box3(new T.Vector3(-d.w / 2, 0, 0), new T.Vector3(d.w / 2, d.h, .05)) });
  own(b.furn, 'm', d => 'furn:' + (d.f === 'real' ? d.a[0] : d.f)); own(b.props, 'p', d => 'prop:' + d.t); own(b.things, 'f', d => 'thing:' + d.t); own(b.seats, 'b', d => 'seat:' + d.t); own(b.hangs, 'h', d => 'hang:' + d.state.m); own(b.rigs, 'r', d => 'rig:' + d.t); own(b.doors, 'd', d => !d.gone && 'door:' + d.style); own(b.serves, 'v', d => 'shop:' + d.kind);
  // area: not a thing but a place where one may turn up
  for (const s of spotsOf(b)) { const what = s.what || 'put:' + s.table.slice(1); l.push({ what, d: s, m: new T.Matrix4().makeTranslation(...s.p), box: cube, ...(what[0] === 'p' && s.table[0] === '=' && !(s.k < 1) ? { key: 'l' + b.spots.indexOf(s) } : { area: 1 }) }); }
  b.cars.forEach((d, i) => { if (!d.due) l.push({ what: 'car:' + (d.of ?? d.body), key: 'c' + i, d, m: at(d), box: around(1.9, 1.4, 4.4), area: 1 }); }); if (b.freight) l.push({ what: 'cargo:front', d: b.freight, m: at(b.freight), box: around(14, .9, 5), area: 1 }); return l;
}
// What is merged into the building. fixed: walls, floors, roofs and the ground, which the editor does not let go. want(what): only those
// SHELL: curved or small pieces of walls, floors and roofs, which their size does not give away
const SHELL = /\/(w_[a-d]|w_win|i_(up|g|win)|g_[abc]|shell[ABC]|inner[AB]|bay|corbel|dome(_i|_in)?|sector(_i)?|ceil|slab|floor(_[bd])?|roof|tinroof|underroof|hutroof|deck|stage|loft|walk|walkend|porch|porchend|landing|brick|tin[34]|foundation|curb_[io])$/;
const SHAPE = { BoxGeometry: 'box', CylinderGeometry: 'bar', TubeGeometry: 'pipe', TorusGeometry: 'ring', SphereGeometry: 'ball', LatheGeometry: 'turned' }, size = new T.Vector3(), face = (x, y, z) => { const [a, b, c] = [x, y, z].sort((a, b) => a - b); return [a, b, c, b * c]; }, whole = s => { const [, w, l] = face(s.w, s.h, s.d); return s.k !== 'glass' && (s.ci !== undefined || w > 2); };
function parts(b, want) {
  const m = new Map(), l = []; for (const k in b.kits) for (const g of b.kits[k]) { const what = 'part:' + (g.name || SHAPE[g.type] || 'shape'); if (want && !want(what)) continue; const id = g.part || g; let x = m.get(id); if (!x) { m.set(id, x = { what, d: { geos: [] }, part: 1, kin: g.kin || 0, all: new T.Box3(), flat: k in FLAT, fr: g.fr }); l.push(x); } x.d.geos.push(g); g.boundingBox || g.computeBoundingBox(); x.all.union(g.boundingBox); }
  for (const x of l) { const c = x.all.getCenter(new T.Vector3()); x.all.getSize(size); x.size = size.toArray().map(n => +n.toFixed(2)); x.m = new T.Matrix4().makeTranslation(c.x, c.y, c.z); x.box = x.all.clone().translate(c.clone().negate()); const [, w, , A] = face(...x.size), s = b.solids[x.fr]; x.fixed = x.flat || w > 2.3 || SHELL.test(x.what) || !!s && whole(s) && A > face(s.w, s.h, s.d)[3] * .4; } return l;
}
export const pieces = b => [...list(b), ...parts(b)];
// Out of the building, and so is what one bumped into: every solid that is no bigger than the piece. Lamps go dark, ladders cannot be climbed
function hew(p, x) {
  const { b } = p, gone = new Set(x.d.geos), B = x.all.clone().expandByScalar(.1), s = new T.Box3(), h = new T.Vector3(); for (const k in b.kits) { b.kits[k] = b.kits[k].filter(g => !gone.has(g)); if (!b.kits[k].length) delete b.kits[k]; } b.big = b.big.filter(g => !gone.has(g.of || g));
  for (const d of b.solids) if (!d.cut && !whole(d)) { s.setFromCenterAndSize(v.set(0, 0, 0), h.set(d.w, d.h, d.d)).applyMatrix4(at(d)); if (B.containsBox(s)) d.cut = true; }
  for (const l of b.ladders) if (x.all.max.y - x.all.min.y > l.h * .6 && B.containsPoint(v.set(l.p[0], l.p[1] + l.h / 2, l.p[2]))) l.cut = true; if (LIGHT.test(x.what) || /bulb|tube/.test(x.what)) for (const l of b.lamps) if (B.containsPoint(v.set(...l.p))) Object.assign(l, { bulb: 0, mode: 'off', power: 0 });
}
function strip(p, mine) {
  const names = new Set(mine.map(c => c.what)), l = parts(p.b, w => names.has(w)), out = new Set(); for (const c of mine) { if (c.all) { for (const x of l) if (x.what === c.what && !x.flat) out.add(x); continue; } const reach = Math.hypot(c.at[0], c.at[2]) > 18 ? 8 /* a sign far out by the road follows its bends and the ground */ : c.what.includes('/') ? REACH : .3; let best = null, bd = 1e9; for (const x of l) { if (x.what !== c.what || out.has(x)) continue; const d = far(x, c), off = (c.size || x.size).map((n, i) => Math.abs(n - x.size[i])), k = d + Math.max(...off); if (d < reach && k < bd && off.every((o, i) => o < .08 + x.size[i] * .2)) { bd = k; best = x; } } if (best) out.add(best); }
  for (const x of out) hew(p, x);
}
const far = (x, c) => { v.setFromMatrixPosition(x.m); return Math.hypot(v.x - c.at[0], (v.y - c.at[1]) * .35, v.z - c.at[2]); };      // outside, things stand on the ground, and that is not as high everywhere
export function found(l, c) { const same = l.filter(x => x.what === c.what); if (c.all) return same; let best = null, bd = REACH; for (const x of same) { const d = far(x, c); if (d < bd) { bd = d; best = x; } } return best ? [best] : c.only && same.length === 1 ? same : []; }
const sure = s => '=!'.includes(s.table[0]), held = (b, x) => x.key?.[0] === 'm' ? spotsOf(b).filter(s => s.inside === +x.key.slice(1) + 1) : [];
function lights(b, x) { if (x.key?.[0] === 'r') return [b.lamps[x.d.state.li]].filter(Boolean); if (!LIGHT.test(x.what)) return []; const [w, h] = x.box ? [x.box.max.x * 1.05 + .15, x.box.max.y] : [.25, x.d.state?.drop || .5], o = new T.Vector3().setFromMatrixPosition(x.m), k = v.setFromMatrixScale(x.m).x; return b.lamps.filter(l => Math.hypot(l.p[0] - o.x, l.p[2] - o.z) < w * k && Math.abs(l.p[1] - o.y) < h * k + .3); }
// What goes with it: the solid to bump into, what lay in its drawers, the light it gave. A thing put there on purpose (a key) or promised (the can of fuel: '!' in mods/places.js) stays and lies on the floor
function out(p, x) { const { d, key } = x; d.cut = true; if (d.solid) d.solid.cut = true; if (key) (p.cut ||= new Set()).add(key); for (const s of held(p.b, x)) { if (!sure(s)) { s.table = '='; s.cut = true; } s.inside = 0; } for (const l of lights(p.b, x)) Object.assign(l, { bulb: 0, mode: 'off', power: 0 }); }
// What stands on it comes along, unless it has a line of its own
const delta = (m, by, turn) => { v.setFromMatrixPosition(m); return new T.Matrix4().makeTranslation(v.x + by[0], v.y + by[1], v.z + by[2]).multiply(new T.Matrix4().makeRotationY(turn || 0)).multiply(new T.Matrix4().makeTranslation(-v.x, -v.y, -v.z)); };
const go = (d, D) => { if (d.m) { d.m = D.clone().multiply(d.m); return; } d.p = v.set(...d.p).applyMatrix4(D).toArray(); if (d.q) d.q = q.set(...d.q).premultiply(new T.Quaternion().setFromRotationMatrix(D)).toArray(); }, dot = (s, D) => { s.from ||= [...s.p]; s.p = v.set(...s.p).applyMatrix4(D).toArray(); if (s.front) s.front = v.set(...s.front).applyMatrix4(D).toArray(); };
function shift(b, x, c, l, named) {
  const D = delta(x.m, c.by, c.turn), glow = lights(b, x), move = y => { y.d.from ||= new T.Vector3().setFromMatrixPosition(y.m).toArray(); y.d.turned = (y.d.turned || 0) + (c.turn || 0); go(y.d, D); if (y.d.solid) go(y.d.solid, D); }; const inside = held(b, x);
  const n = x.key?.[0] === 'm' && x.d.f === 'real' && sizeOf(x.d.a[0]), on = n && around(...n).expandByVector(new T.Vector3(.02, 0, .02)), I = x.m.clone().invert(), top = u => on && (v.copy(u).applyMatrix4(I), Math.abs(v.x) < on.max.x && Math.abs(v.z) < on.max.z && v.y > on.max.y - .08 && v.y < on.max.y + .35);
  for (const s of spotsOf(b)) if (!s.gone && (inside.includes(s) || !s.inside && top(v.set(...s.p)))) { s.gone = 1; dot(s, D); }
  if (on) for (const y of l) if (y !== x && !named.has(y) && !y.rode && y.key && top(v.setFromMatrixPosition(y.m))) { y.rode = 1; move(y); for (const s of held(b, y)) if (!s.gone) { s.gone = 1; dot(s, D); } }
  move(x); for (const g of glow) dot(g, D);
}
const real = (kind, n) => kind === 'furn' ? Object.hasOwn(REAL, n) : Object.hasOwn(SIZE, n);
function add(b, c) { const [kind, n] = c.what.split(':'); if (!real(kind, n)) return; const d = { p: c.at, q: [0, Math.sin((c.turn || 0) / 2), 0, Math.cos((c.turn || 0) / 2)] }; if (kind === 'furn') b.furn.push({ f: 'real', a: [n, 0], ...d, in: c.room ? 1 : 0, added: c }); else b.models.push({ name: n, m: at(d), in: !!c.room, added: c }); }
const roll = (p, c, n = 0) => hash(p.seed, Math.round(c.at[0] * 97 + c.at[2] * 1009) + n, Math.round(c.at[1] * 31) + 7), tableOf = w => w.startsWith('put:') ? '=' + w.slice(4) : w === 'cargo:any' ? '#' : w.slice(5), gone = (p, key) => (p.cut ||= new Set()).add(key);
// A spot keeps the dice it was built with: changing how likely it is changes nothing else in the house. off: nothing lies there this time
function chance(p, x, c) {
  const { d } = x, b = p.b, spot = !/^car:|:front$/.test(x.what); if (!c.all) d.edit = c; if (!alters(c)) { d.cut = true; if (spot) d.off = 1; else if (x.key) gone(p, x.key); return; }
  if (c.by && d.q || c.by && spot) { const D = delta(x.m, c.by, c.turn); if (spot) { dot(d, D); d.gone = 1; d.ry = (d.ry || 0) + (c.turn || 0); } else { d.from ||= [...d.p]; go(d, D); } d.turned = (d.turned || 0) + (c.turn || 0); }
  if (c.k !== undefined) { d.k = c.k; d.exact = d.mine = 1; } if (c.as && !spot) { d.of = d.body; d.body = c.as.split(':')[1]; } else if (c.as) { d.what ||= x.what; d.table = tableOf(c.as); d.mine = 1; delete d.state; }
  if (spot) { const on = (d.roll ??= roll(p, c)) < (d.k ?? 1), has = b.spots.includes(d); if (on && !has) b.spots.push(d); else if (!on && has) d.off = 1; }
}
function plant(p, c) {
  const k = c.k ?? 1, b = p.b, t = (c.turn || 0) / 2; if (c.what.startsWith('car:')) { b.cars.push({ wreck: .55, body: c.what.slice(4), p: [...c.at], q: [0, Math.sin(t), 0, Math.cos(t)], k, added: c }); return; }
  const s = { table: tableOf(c.what), what: c.what, k, roll: roll(p, c), seed: Math.floor(roll(p, c, 1) * 1e9), p: [c.at[0], c.at[1] + .06, c.at[2]], ry: c.turn || 0, exact: 1, mine: 1, gone: 1, added: c }; b.zones.push(s); if (s.roll < k) b.spots.push(s);
}
const here = (p, by) => p.b ? CUTS.filter(c => c.in === p.type && CHANCE.test(c.what) === by) : [];
export function sow(p) { const mine = here(p, true); if (!mine.length) return; const l = list(p.b).filter(x => CHANCE.test(x.what)); for (const [c, x] of mine.filter(c => !c.add).flatMap(c => found(l, c).map(x => [c, x]))) chance(p, x, c); for (const c of mine) if (c.add) plant(p, c); }
// Other words, on both sides of a board
function say(l, x, c) { for (const y of l) if (y.what === x.what && (y === x || far(y, { at: new T.Vector3().setFromMatrixPosition(x.m).toArray() }) < .2)) { y.d.said ??= y.d.text; y.d.text = c.text; } }
export function trim(p) {
  p.b?.spots.forEach((s, i) => { if (s.off && s.table[0] !== '!') gone(p, 'l' + i); });      // what the place has promised lies there all the same
  const all = here(p, false), mine = all.filter(c => !c.what.startsWith('part:')); if (mine.length < all.length) strip(p, all.filter(c => c.what.startsWith('part:'))); if (!mine.length) return; const l = list(p.b).filter(x => !CHANCE.test(x.what)), todo = mine.filter(c => !c.add).flatMap(c => found(l, c).map(x => [c, x])), named = new Set(todo.map(t => t[1]));
  for (const [c, x] of todo) { if (!c.all) x.d.edit = c; if (c.text && x.what.startsWith('sign:')) say(l, x, c); if (c.by) shift(p.b, x, c, l, named); } for (const [c, x] of todo) if (!alters(c) && !x.d.cut) out(p, x); for (const c of mine) if (c.add) add(p.b, c);
}
