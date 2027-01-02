// Everything that grows, lies or was left behind in the thirteen lands, modelled anew in January 2027. Where it stands and how many: src/mods/world.js and src/terrain.js, which stay as they are.
// One file for a few lands that share things. Each says
//   export default (S, t) => { S.boulder = ['solid', k => { t.mould(k, 'wilddry/boulder'); }]; S.boulder.lo = k => { ... }; }
//      S: shapes by name, [kind, draw] as in art/nature.js (solid, small, leaf, shard, panel; 'card' and 'bare' for leaves on cards, see art/lands.js). lo: what stands there from some 80 m on, far fewer triangles
//      S.flask.bits = [k => ..., k => ...]: what it falls into when a car hits it, each drawn where it was on the standing thing. Together they look like the whole
//      t: tools, see `tools` in art/nature.js. t.mould(k, 'set/part', { x, y, z, ry, s, wear }): a piece from Blender; the name given to its surface (M('plain', colour, 'rock')) says what it is made of: a word of AS in art/cladding.js
//   export const hit = { name: ... }: what happens to whoever drives into it. For size 1; it grows with the thing
//      { solid: [[part], ...] }          stands like a rock. part: { ball: r, y } | { cyl: [r, h], y } | { box: [w, h, d], x, y, z, ry }; y: its middle
//      { gives: { k, F, kg, snd }, solid: [[part]] }      gives way at F newtons (giveway.js: what F means, kinds k). Falls into S[name].bits if there are any, else it falls over whole
//      { soft: { r, h, drag, snd, puff } }      a bush, grass: no wall. Who drives through presses it flat and loses drag (kg m/s at size 1); puff: colour of what flies up
//   Things that were solid before keep their number in saved trips whatever stands here; only their form and strength are taken from here.
import * as dry from './dry.js'; import * as white from './white.js'; import * as scrap from './scrap.js'; import * as farm from './farm.js'; import * as wood from './wood.js'; import * as cold from './cold.js'; import * as sea from './sea.js';
const ALL = [dry, white, scrap, farm, wood, cold, sea];
export const HIT = Object.assign({}, ...ALL.map(f => f.hit)), addWild = (S, t) => { for (const f of ALL) f.default(S, t); };
