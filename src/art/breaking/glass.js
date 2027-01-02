// How things break: what is made of glass and china. What the fields mean: index.js
export const plane = (x, y, z, d) => { const l = Math.hypot(x, y, z); return [x / l, y / l, z / l, d / l]; };
// Sectors round the upright axis, unevenly shared out: f = [[x, z, g], ...], the way each one looks and how far it reaches over the middle (times r)
export const fan = (f, r) => f.map(([x, z, g]) => f.flatMap(([X, Z, h]) => X === x && Z === z ? [] : [plane(X - x, 0, Z - z, (g - h) * r)]));
// the same for a disc that stands on edge: cut from the middle outwards at these degrees
export const flat = l => l.map((a, i) => [[a, 1], [l[(i + 1) % l.length], -1]].map(([a, s]) => [0, Math.cos(a / 57.3) * -s, Math.sin(a / 57.3) * s, .004 * s]));
// what stands on a plate: all below y stays with the plate, and pieces named in `half` come apart once more at that plane
export const lay = (l, y, half = {}) => [[[0, 1, 0, y]], ...l.flatMap((p, i) => { const h = half[i] && plane(...half[i]), q = [0, -1, 0, -y]; return h ? [[q, h, ...p], [q, h.map(v => -v), ...p]] : [[q, ...p]]; })];
// A vessel: neck (above h), bottom (below b) and the walls between them in shards. The edges of neck and bottom run up and down by `up` and `down` metres on a metre
const vessel = (f, r, h, b, up = .8, down = .6) => { const side = fan(f, r), U = f.map(([x, z, g]) => plane(x * up, -1, z * up, -h - g * r * up)), D = f.map(([x, z, g]) => plane(x * down, 1, z * down, b - g * r * down)), no = l => l.map(v => -v); return [...(h === null ? [] : [U]), ...(b === null ? [] : [D]), ...side.map((s, i) => [...s, ...(h === null ? [] : [no(U[i])]), ...(b === null ? [] : [no(D[i])])])]; };
const three = [[1, .2, .1], [-.5, .9, 0], [-.4, -1, .15]], four = [[1, .1, .1], [0, 1, 0], [-1, .2, .15], [.1, -1, .05]];

export default {
  vase: { cuts: () => vessel(four, .08, .07, -.1), thick: .006, core: ['china', '#d9cdb8'] },
  glassbottle: { cuts: () => vessel(three, .05, .05, -.13, 1.1, .7) },
  teaglass: { region: (p, _, b) => b.max.y > .03 || b.max.y > -.02 ? -1 : p.z > .015 ? 1 : 0, snap: { 0: [plane(.9, .1, .35, .006)] }, full: true, glass: 3, rough: .001, grain: .02, core: ['china', '#f1ece2'] },
  // the lid in its cloth, the label, and the jam in one lump
  jam: { region: (p, _, b) => p.y > .03 ? 0 : b.min.z > .01 && b.max.y - b.min.y > .03 ? 2 : 1, glass: 3 },
  // the lid, and the gherkins by twos; the label goes with the two behind it
  picklejar: { region: p => p.y > .05 ? 0 : p.z > .02 ? 1 : p.x > .01 ? 2 : 3, glass: 3 },
  // the little world comes out of its globe on its snow
  snowglobe: { region: p => p.y > -.033 ? 1 : 0, glass: 3 },
  serum: { region: (p, _, b) => b.max.x - b.min.x > .05 && b.max.z < .04 && b.max.z - b.min.z > .045 ? 2 : p.z < -.05 ? 0 : 1, glass: 3 },
  // the pot breaks under its rim: the cactus keeps that and the earth it stands in, the rest goes to shards round a lump of earth
  cactuspot: { cuts: () => { const T = plane(.15, 1, .08, -.078); return [[T.map(v => -v)], ...vessel(four, .06, -.28, null, 3.85).map(l => [T, ...l])]; }, full: true, rough: .004, grain: .03, core: ([x, y, z]) => y < -.156 || Math.hypot(x, z) > (y > -.075 ? .078 : .049 + (y + .166) * .24) ? ['stone', '#b5603a'] : ['foam', '#6b4e33'] },
  // the crate goes to its sides, the cap with the neck's ring, the jar to shards
  carboy: { region: p => p.y > .15 ? 4 : p.z > .15 ? 1 : p.x < -.15 ? 2 : p.x > .15 ? 3 : 0, glass: 3 },
  toilet: { region: (p, _, b) => b.max.y - b.min.y < .006 && p.y < -.09 ? -1 : p.y > .3 ? 4 : p.y > .1 && b.min.z > -.2 ? 2 : p.y > .1 ? 3 : p.y > -.03 ? 1 : 0, snap: { 0: [plane(.25, .9, .5, -.17)], 3: [plane(.8, .5, .1, .07)] }, thick: .012, inner: false, core: ['china', '#e9ebe8'] },
  stationclock: { region: (p, _, b) => { const w = b.max.x - b.min.x; return w < .004 ? (p.x > 0 ? 2 : 3) : w < .03 && p.x > .02 ? 1 : 0; }, snap: { 2: [plane(0, .5, .85, .03)], 3: [plane(0, .9, -.4, -.04)] }, thick: .003, core: ['paint', '#cfc7b4'] },
  lantern: { region: (p, _, b) => b.max.y > .14 ? 2 : p.y > -.02 && b.min.y > -.06 ? 1 : 0, glass: 3 },
};
