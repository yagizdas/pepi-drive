// How things break: appliances and furniture. What the fields mean: index.js
// only(...planes): the part loses what lies beyond these planes (splinters nobody misses) and shows its inside there; nothing else comes off
const only = (...planes) => [[0, 1, 0, 9], ...planes], spotty = (x, y, n) => { const k = Math.sin(Math.round(x * n) * 12.9 + Math.round(y * n) * 78.2) * 43758.5; return k - Math.floor(k); };
export default {
  // the belly tears open under the shoulder, the teapot, the stand, the tap and a handle come off
  teaurn: { thick: .0035, inner: true, core: (p, d) => d ? ['metal', '#8b857a'] : ['metal', '#d9b765'], snap: { 0: [[.42, .86, -.28, .055]] },
    region: p => p.y > .16 ? 1 : p.y < -.1 && p.z > -.07 ? 2 : p.z < -.11 && Math.abs(p.x) < .05 ? 3 : p.x > .12 ? 4 : 0 },
  // the bars part all the way round, the tray falls out, the little door too
  birdcage: { full: true, rough: 0, core: ['metal', '#d8bf7c'], snap: { 0: [[.24, .96, .12, -.075]] }, region: p => p.y < -.16 ? 1 : p.z > .12 ? 2 : 0 },
  // the pole breaks across, the shade rolls away
  floorlamp: { full: true, rough: 0, core: ['metal', '#b9a06a'], snap: { 0: [[-.12, -.99, 0, -.06]] }, region: (p, kid, b) => p.y > .46 && b.max.x - b.min.x > .09 ? 1 : 0 },
  // the top splits along the grain, a foot of cast iron breaks off the column
  cafetable: { full: true, rough: .008, grain: .03, core: p => p.y > .2 ? ['woodz', '#dcb078'] : ['metal', '#8f9294'], snap: { 0: [[.97, 0, .22, .1]], 2: only([-1, 0, 0, -.072]) },
    region: p => p.y > .29 ? 0 : p.x > .1 ? 2 : 1 },
  // the back folds off the seat, the sides come away with a foot bar each, the webbing of the seat tears out
  lawnchair: { thick: .002, rough: 0, core: p => Math.abs(p.x) < .2 && p.y < -.08 ? ['cloth', '#d9d6c4'] : ['metal', '#a9adae'], snap: { 0: [[0, 1, -.2, -.02]], 3: [[.96, 0, .28, .05]] },
    region: (p, kid, b) => { const w = b.max.x - b.min.x; if (p.y < -.37) return p.z > 0 ? 1 : 2; if (Math.abs(p.x) > .25) return p.x > 0 ? 1 : 2; return p.y < -.09 && p.z > -.19 && b.max.y - b.min.y < .1 ? 3 : 0; } },
  // arms and cushion come off, the back breaks over the seat: foam round a frame of wood
  armchair: { full: true, rough: .012, grain: .085, core: (p, d) => d > .03 && (Math.abs(p.x) < .2 || p.z < -.15 && p.y > .02 ? Math.abs(Math.abs(p.x) - .23) < .05 : Math.abs(p.y + .22) < .04 || Math.abs(p.z + .2) < .04 || Math.abs(p.z - .26) < .04) ? ['woody', '#b58a58'] : ['foam', spotty(p.y, p.z + p.x, 25) > .7 ? '#c9ab62' : '#dcc585'],
    snap: { 1: [[.12, 1, .1, .08]], 2: only([-1, 0, 0, -.297]), 3: only([1, 0, 0, -.297]) },
    region: (p, kid, b) => p.y < -.36 && p.x < 0 && p.z > 0 ? 4 : p.x > .26 ? 2 : p.x < -.26 ? 3 : p.y > .05 && p.z < -.1 ? 1 : p.y > -.11 ? 5 : 0 },
  // the screen bursts, the panel with the knobs hangs out, one looks into the cabinet at the chassis and the vents of the back
  tv: { thick: .011, inner: false, core: p => p.z > .15 ? ['china', '#aebfbd'] : ['woodx', '#b98a58'], snap: { 0: only([0, 0, 1, .147]), 3: [[.8, .6, 0, -.09]] },
    region: p => p.y > .12 ? (p.x > 0 ? 1 : 2) : p.z > .14 && p.y > -.25 ? (p.x < .12 ? 3 : 4) : 0 },
  // the pole snaps, the canopy tears beside it
  parasol: { full: true, rough: 0, core: p => p.y > .3 ? ['cloth', '#d8cbb0'] : ['woody', '#c49a66'], snap: { 0: [[-.3, -.95, 0, .5]], 1: [[.9, .1, .42, .3]] }, region: p => p.y > .3 ? 1 : 0 },
  // the cage comes off in front, one blade breaks away, the motor leaves its stand
  fan: { region: (p, kid) => kid ? (p.x > .05 ? 4 : 3) : p.z > .049 ? 2 : p.y > -.1 ? 1 : 0 },
  // the carriage with its roller jumps off, the paper flies, the cover lies open, the case tears behind the keys
  typewriter: { thick: .003, inner: true, core: (p, d) => d ? ['metal', '#3d4140'] : ['metal', '#a3a9a6'], snap: { 0: [[.18, 0, -.98, .03]] },
    region: (p, kid, b) => p.y > .06 ? 2 : p.y > -.03 && p.z < -.03 && Math.max(Math.abs(b.min.x), Math.abs(b.max.x)) > .12 ? 1 : p.z < .03 && p.y > -.07 ? 3 : 0 },
  // the shell opens at its seam, the nozzle, the grille and the handle with its flex come off
  hairdryer: { thick: .0028, inner: true, core: (p, d) => d ? ['plastic', '#8c3c5c'] : ['plastic', '#e08db0'], snap: { 0: [[.98, .17, 0, .002]] }, region: p => p.z < -.05 ? 2 : p.y < .02 ? 1 : p.z > .085 ? 3 : 0 },
  // the receiver flies with its cord, the dial pops out, the housing cracks across
  dialphone: { thick: .0035, inner: true, core: (p, d) => d ? ['plastic', '#3a1512'] : ['plastic', '#8d2a22'], snap: { 0: [[.93, .3, .2, .018]] },
    region: (p, kid, b) => p.x < -.1 && p.y < 0 || p.y > .05 ? 1 : p.z > .03 && p.y > -.06 ? 2 : 0 },
  // the sheet metal tears beside the slots, the foot and the toast fall out
  toaster: { thick: .003, inner: true, core: (p, d) => d ? ['metal', '#77736c'] : ['metal', '#c9cccc'], snap: { 0: [[.95, .2, .24, .05]] }, region: p => p.y < -.09 ? 1 : p.y > .05 && p.x < .1 ? (p.z > 0 ? 2 : 3) : 0 },
  // head, barrel and cap part across; in the barrel the batteries
  torch: { full: true, rough: 0, grain: .012, glass: 2, core: p => Math.hypot(p.x, p.y) < .006 ? ['gold', '#d9bb6a'] : ['metal', '#aeb2b1'],
    cuts: () => [[[.1, .12, .98, -.05]], [[-.1, -.12, -.98, .05], [-.12, .1, .98, .066]], [[.12, -.1, -.98, -.066]]] },
};
