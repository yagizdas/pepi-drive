// How small things break, by kind. How much they bear and what they sound like stays in FRAIL (mods/breaks.js). Measures in metres from the middle of the thing, as it stands.
//   watermelon: {
//     cuts: 5                       that many pieces, cut by planes at random (the same for everybody). Or [[x, y, z], ...]: one piece round each point, in parts of its size (-.5 to .5). Or (S, r) => planes: [[[nx, ny, nz, d], ...], ...], a list of planes for each piece: it is what lies behind all of them
//     full: true                    solid all through: the cut is closed. Without it the thing is a skin, `thick` metres strong
//     inner: true                   the back of a skin gets the surface `core` too (twice the triangles; by itself only where there are few)
//     core: (p, d) => ['flesh', '#d8423a']     what one sees inside at p, d metres below the surface: a swatch of FINISH (art/props.js) and a colour. Or just ['flesh', '#d8423a']
//     rough: .004, grain: .03       how uneven the cut is, and how long its bits are (small: many triangles)
//     region: (p, kid) => 0         instead of cuts: whole parts (legs, slats, tubes) that belong to piece 0, 1, 2. Parts are never torn; `snap: { 1: [[0, 1, 0, .1]] }` cuts piece 1 by planes too
//     loose: [part names]           moving parts (lids, handles) that fly off whole, each a piece of its own behind the others
//     glass: 3                      a pane breaks into that many of its own pieces, which fly with the others. Default: it is cut like the rest
//   }
// A kind that is not here breaks by the numbers in FRAIL, with `core` by its sort. Piece 0 of a wreck is what the others hang on (`on` and `bond` in FRAIL).
import glass from './glass.js'; import food from './food.js'; import wood from './wood.js'; import machines from './machines.js';
export const BREAK = { ...glass, ...food, ...wood, ...machines };
// what the inside is, when nobody said
export const CORE = { glass: ['china', '#e9efec'], wood: ['wood', '#c79d68'], wet: ['flesh', '#d9a08a'], soft: ['paper', '#b98f5e'], tin: ['paint', '#6c6f6e'], stone: ['stone', '#9c6a52'], wreck: ['wood', '#b98d5c'] };
