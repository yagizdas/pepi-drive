// What somebody changed in the buildings by hand (npm run edit, mods/arrange.js). The list is arranged.json, one line each. `in`: the kind of place, `what`: 'furn:sofa_02', 'model:wall_clock', 'sign:LAUNDRY' ...
//   { in, what, at: [x, y, z] }   the one nearest to that spot is taken out, in every place of that kind. only: 1: there was no other like it, so a single one counts wherever it stands (what lies by the road follows its bends)
//   { ..., by: [x, y, z], turn }   it is not taken out but moved by that much, and turned     { in, what, all: 1 }   every one of them out     { in, what, at, add: 1, turn, room }   a new one: furn or model
// Nothing is taken out of the lists of a place: saved trips know furniture by its number. It is only marked (`cut`), and whoever draws or brings it passes it over. New ones go to the end.
//   CUTS  the list      pieces(b) => all that can be changed: { what, key: its name in a saved trip (things of their own), d: its entry in b, m: where (frame of the place), box }
//   found(l, c) => those of l that c means      shift(b, x, by, turn)      trim(p): called once for every place, before anything of it is drawn
import * as T from 'three'; import LIST from './arranged.json'; import { SIZE } from './models.js'; import { REAL, sizeOf } from './real.js';
export const CUTS = [...(globalThis.PEPI_ARRANGE?.list || LIST)];
const REACH = .5, ONE = new T.Vector3(1, 1, 1), UP = new T.Vector3(0, 1, 0), LIGHT = /lamp|light|lantern|chandelier|fluorescent/i, at = d => new T.Matrix4().compose(new T.Vector3(...d.p), new T.Quaternion(...d.q), ONE), v = new T.Vector3(), q = new T.Quaternion();
const around = (w, h, d) => new T.Box3(new T.Vector3(-w / 2, 0, -d / 2), new T.Vector3(w / 2, h, d / 2));
export function pieces(b) {
  const l = [], own = (list, k, what) => list?.forEach((d, i) => { const n = d && what(d); if (n) l.push({ what: n, key: k + i, d, m: at(d), box: null }); });
  for (const d of b.models) { const n = d.name.split('#')[0]; l.push({ what: 'model:' + n, d, m: d.m, box: around(...SIZE[n]) }); }
  for (const d of b.signs) l.push({ what: 'sign:' + (typeof d.text === 'string' ? d.text.replace(/\s+/g, ' ').slice(0, 60) : 'picture'), d, m: d.m, box: new T.Box3(new T.Vector3(-d.w / 2, 0, 0), new T.Vector3(d.w / 2, d.h, .05)) });
  own(b.furn, 'm', d => 'furn:' + (d.f === 'real' ? d.a[0] : d.f)); own(b.props, 'p', d => 'prop:' + d.t); own(b.things, 'f', d => 'thing:' + d.t); own(b.seats, 'b', d => 'seat:' + d.t); own(b.hangs, 'h', d => 'hang:' + d.state.m); own(b.rigs, 'r', d => d.t === 'lamp' && 'rig:lamp'); return l;
}
const far = (x, c) => { v.setFromMatrixPosition(x.m); return Math.hypot(v.x - c.at[0], (v.y - c.at[1]) * .35, v.z - c.at[2]); };      // outside, things stand on the ground, and that is not as high everywhere
export function found(l, c) { const same = l.filter(x => x.what === c.what); if (c.all) return same; let best = null, bd = REACH; for (const x of same) { const d = far(x, c); if (d < bd) { bd = d; best = x; } } return best ? [best] : c.only && same.length === 1 ? same : []; }
const sure = s => '=!'.includes(s.table[0]), held = (b, x) => x.key?.[0] === 'm' ? b.spots.filter(s => s.inside === +x.key.slice(1) + 1) : [];
function lights(b, x) { if (x.key?.[0] === 'r') return [b.lamps[x.d.state.li]].filter(Boolean); if (!LIGHT.test(x.what)) return []; const [w, h] = x.box ? [x.box.max.x * 1.05 + .15, x.box.max.y] : [.25, x.d.state?.drop || .5], o = new T.Vector3().setFromMatrixPosition(x.m), k = v.setFromMatrixScale(x.m).x; return b.lamps.filter(l => Math.hypot(l.p[0] - o.x, l.p[2] - o.z) < w * k && Math.abs(l.p[1] - o.y) < h * k + .3); }
// What goes with it: the solid to bump into, what lay in its drawers, the light it gave. A thing put there on purpose (a key) or promised (the can of fuel: '!' in mods/places.js) stays and lies on the floor
function out(p, x) { const { d, key } = x; d.cut = true; if (d.solid) d.solid.cut = true; if (key) (p.cut ||= new Set()).add(key); for (const s of held(p.b, x)) { if (!sure(s)) s.table = '='; s.inside = 0; } for (const l of lights(p.b, x)) Object.assign(l, { bulb: 0, mode: 'off', power: 0 }); }
// What stands on it comes along, unless it has a line of its own
const delta = (m, by, turn) => { v.setFromMatrixPosition(m); return new T.Matrix4().makeTranslation(v.x + by[0], v.y + by[1], v.z + by[2]).multiply(new T.Matrix4().makeRotationY(turn || 0)).multiply(new T.Matrix4().makeTranslation(-v.x, -v.y, -v.z)); };
const go = (d, D) => { if (d.m) { d.m = D.clone().multiply(d.m); return; } d.p = v.set(...d.p).applyMatrix4(D).toArray(); if (d.q) d.q = q.set(...d.q).premultiply(new T.Quaternion().setFromRotationMatrix(D)).toArray(); }, dot = (s, D) => { s.p = v.set(...s.p).applyMatrix4(D).toArray(); if (s.front) s.front = v.set(...s.front).applyMatrix4(D).toArray(); };
function shift(b, x, c, l, named) {
  const D = delta(x.m, c.by, c.turn), glow = lights(b, x), move = y => { y.d.from ||= new T.Vector3().setFromMatrixPosition(y.m).toArray(); y.d.turned = (y.d.turned || 0) + (c.turn || 0); go(y.d, D); if (y.d.solid) go(y.d.solid, D); }; const inside = held(b, x);
  const n = x.key?.[0] === 'm' && x.d.f === 'real' && sizeOf(x.d.a[0]), on = n && around(...n).expandByVector(new T.Vector3(.02, 0, .02)), I = x.m.clone().invert(), top = u => on && (v.copy(u).applyMatrix4(I), Math.abs(v.x) < on.max.x && Math.abs(v.z) < on.max.z && v.y > on.max.y - .08 && v.y < on.max.y + .35);
  for (const s of b.spots) if (!s.gone && (inside.includes(s) || !s.inside && top(v.set(...s.p)))) { s.gone = 1; dot(s, D); }
  if (on) for (const y of l) if (y !== x && !named.has(y) && !y.rode && y.key && top(v.setFromMatrixPosition(y.m))) { y.rode = 1; move(y); for (const s of held(b, y)) if (!s.gone) { s.gone = 1; dot(s, D); } }
  move(x); for (const g of glow) dot(g, D);
}
const real = (kind, n) => kind === 'furn' ? Object.hasOwn(REAL, n) : Object.hasOwn(SIZE, n);
function add(b, c) { const [kind, n] = c.what.split(':'); if (!real(kind, n)) return; const d = { p: c.at, q: [0, Math.sin((c.turn || 0) / 2), 0, Math.cos((c.turn || 0) / 2)] }; if (kind === 'furn') b.furn.push({ f: 'real', a: [n, 0], ...d, in: c.room ? 1 : 0, added: c }); else b.models.push({ name: n, m: at(d), in: !!c.room, added: c }); }
export function trim(p) {
  const mine = p.b && CUTS.filter(c => c.in === p.type); if (!mine?.length) return; const l = pieces(p.b), todo = mine.filter(c => !c.add).flatMap(c => found(l, c).map(x => [c, x])), named = new Set(todo.map(t => t[1]));
  for (const [c, x] of todo) if (c.by) shift(p.b, x, c, l, named); for (const [c, x] of todo) if (!c.by && !x.d.cut) out(p, x); for (const c of mine) if (c.add) add(p.b, c);
}
