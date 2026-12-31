// The lands of new trips (G.save.road 4 and up): how high they lie, what grows there, and the four that are new. Older trips keep the tables in src/mods/world.js as they are.
// Heights are pure sums of place and seed. x, z: absolute metres, d: metres from the middle of the road, u: the same with a sign (right is positive).
// Near the road (d < 14) everything stays low and soft: people drive there. Lines finer than the lattice (2 m along the road, 8 m further out, see U0 and U2 in world.js) would only make teeth.
import { LAVA, zoneOf } from './art/ground.js';

export const FRESH = {
  lava: { g: ['#38322f', '#282423'], rock: '#2f2a28', det: [1.2, .3, 0, .4], glint: 0, sand: .22, over: 'gravel', off: 'gravel', elev: 12, relief: 1.1, wear: .7, temp: 38, sky: ['#4a4a55', '#8c7f78', '#c98a5e'], far: [.13, .2, .8, '#3a3034'], air: { cloud: .45, dust: .05, heat: .35 },
    kinds: { dust: 4, storm: 3, heat: 2 }, hum: 'hollow', lava: 1,
    grow: [['basalt', 7, 13, 130, 1.2, .7, 1.8, { solid: [1.1, 2.2] }], ['clinkers', 60, 5.5, 110, 1.4, .5, 2.2], ['vent', 1.6, 24, 120, 1, .8, 1.5, { solid: [1, 1], smoke: 1 }], ['blackrock', 12, 9, 200, 1.3, .5, 2.6, { solid: [1, .9] }], ['chartree', 6, 10, 120, 1.2, .5, .9, { solid: [.22, 5] }]] },
  seabed: { g: ['#cfc2a4', '#bfb08f'], rock: '#b0a187', det: [.3, 1, .2, 0], glint: .15, sand: .34, over: 'sand', off: 'dirt', elev: -8, relief: .5, wear: .6, temp: 27, sky: ['#4d8f9d', '#b4cfc6', '#e9dfc0'], far: [.04, .5, .2, '#8d8468'], air: { fog: .02 },
    kinds: { dust: 3, heat: 3, fog: 2, rain: 1 }, hum: 'flat',
    grow: [['ship', .55, 34, 90, 1, .8, 1.15, { solid: [4.5, 5], pad: 13 }], ['whale', .5, 17, 60, 1, .9, 1.2, { solid: [1.6, 2], pad: 9 }], ['anchor', .9, 9, 60, 1.2, .8, 1.5, { solid: [.6, 1] }], ['coral', 44, 6, 90, 1.4, .5, 1.7], ['braincoral', 12, 8, 110, 1.3, .5, 1.9, { solid: [.8, .7] }], ['shell', 26, 4.8, 45, 1.4, .6, 1.8], ['kelp', 22, 6, 70, 1.4, .7, 1.4], ['palerock', 7, 10, 170, 1.3, .6, 2.6, { solid: [1.1, .8] }], ['pebbles', 26, 4.4, 40, 1.3, .6, 1.3]] },
  burnt: { g: ['#55504b', '#433e3a'], rock: '#4b4541', det: [.5, .1, .2, .1], glint: 0, sand: .28, over: 'dirt', off: 'dirt', elev: 6, relief: 1, wear: .5, temp: 20, sky: ['#6e7478', '#a39a90', '#cdb196'], far: [.07, 0, .5, '#4a4442'], air: { fog: .06, cloud: .4 },
    kinds: { fog: 3, dust: 3, rain: 2, storm: 1 }, hum: 'creaks',
    grow: [['chartree', 170, 7.6, 220, 1.3, .7, 1.9, { solid: [.22, 6] }], ['charpine', 130, 8, 220, 1.3, .7, 1.7, { solid: [.2, 6] }], ['charlog', 11, 9, 90, 1.2, .7, 1.4], ['smokestump', 7, 8, 80, 1.1, .8, 1.5, { solid: [.4, .5], smoke: 1 }], ['ashheap', 18, 6, 90, 1.3, .6, 2], ['deadtwigs', 46, 5.5, 60, 1.4, .6, 1.4], ['blackrock', 5, 9, 150, 1.3, .5, 1.8, { solid: [1, .9] }]] },
  forest: { g: ['#5f4a2c', '#4c3c24'], rock: '#565a48', det: [.2, .1, 0, .1], glint: 0, sand: .24, over: 'dirt', off: 'grass', elev: 10, relief: 1.15, wear: .55, temp: 13, sky: ['#5d7f8c', '#a5b5a6', '#c9cba8'], far: [.10, 0, .35, '#36443a'], air: { fog: .07, cloud: .3, wet: .1 },
    kinds: { rain: 4, fog: 4, storm: 2 }, hum: 'insects',
    grow: [['spruce', 330, 7.6, 300, 1.75, .75, 1.75, { solid: [.3, 7], pad: 4 }], ['oak', 70, 9, 170, 1.4, .8, 1.5, { solid: [.42, 6], pad: 5 }], ['birch', 84, 7.8, 170, 1.45, .8, 1.5, { solid: [.17, 6], pad: 4 }], ['sapling', 70, 6.2, 80, 1.3, .6, 1.5], ['fern', 210, 5, 62, 1.35, .6, 1.5], ['mosslog', 8, 8, 70, 1.2, .8, 1.3, { solid: [.4, .4] }], ['mushrooms', 22, 5.2, 40, 1.4, .7, 1.8], ['stump', 5, 8, 60, 1.1, .8, 1.4, { solid: [.3, .5] }], ['mossrock', 10, 7, 90, 1.3, .5, 1.9, { solid: [.8, .8] }], ['grass', 70, 4.7, 40, 1.5, .5, .9]] },
};
// what is different in the nine that were there before. grow: taken as it stands here, instead of the old list
export const AGAIN = {
  scrub: { grow: [['sage', 60, 6, 100, 1.4, .7, 1.6], ['thornbush', 44, 6.2, 120, 1.35, .6, 1.8], ['drygrass', 170, 4.7, 90, 1.5, .5, 1.3], ['flask', 9, 9, 120, 1.2, .8, 1.5, { solid: [.3, 2] }], ['dripper', 8, 6, 26, 1, .9, 1.1], ['tuft', 70, 4.6, 60, 1.6, .7, 1.4], ['pebbles', 44, 4.4, 60, 1.4, .6, 1.8], ['boulder', 9, 11, 260, 1.5, .5, 2.4, { solid: [.8, 1] }], ['slab', 5, 9, 200, 1.4, .7, 2.6, { solid: [1.1, .6] }]] },
  salt: { grow: [['crystal', 16, 6, 130, 1.3, .4, 1.3], ['saltrock', 3, 60, 330, .8, 1, 3.4], ['comb', .5, 14, 60, 1, .9, 1.1, { solid: [1.6, 1] }], ['cone', 0, 14, 90, 1, .9, 1.15, { grid: [9, 9, .62, 14, 60], solid: [.8, 1] }]] },
  scrap: { relief: .9, grow: [['heap', 14, 13, 170, 1.2, .7, 2.6, { solid: [2, 1.4] }], ['carstack', 4.5, 11, 95, 1.1, .9, 1.1, { solid: [1.5, 3], pad: 3.5 }], ['drums', 7, 7, 70, 1.3, .9, 1.1, { solid: [.7, .8] }], ['tyres', 9, 6.5, 80, 1.3, .8, 1.2, { solid: [.5, .8] }], ['bale', 0, 10, 40, 1, .95, 1.05, { grid: [2.6, 9, .3, 10, 24], solid: [.6, 1.2] }], ['coil', 34, 4.8, 46, 1.5, .7, 1.8], ['sheets', 30, 5, 90, 1.4, .6, 1.6], ['pebbles', 30, 4.4, 40, 1.3, .7, 1.8], ['greytuft', 26, 5, 50, 1.4, .6, 1.1], ['crane', .9, 42, 140, 1, .85, 1.3, { solid: [1.6, 17] }]] },
  orchard: { relief: .9, grow: [['fruit', 0, 17, 120, 1, .85, 1.15, { grid: [6.6, 7, .78, 17.6, 95], solid: [.18, 2.5] }], ['fruit2', 0, 17, 120, 1, .85, 1.15, { grid: [6.6, 7, .5, 17.6, 95, 3], solid: [.18, 2.5] }], ['stump', 5, 16, 60, 1, .8, 1.2, { solid: [.3, .5] }], ['basket', 6, 13, 50, 1.2, .9, 1.1], ['ladder', 1.2, 17, 40, 1, .9, 1.1], ['drygrass', 130, 4.7, 70, 1.4, .5, 1.2], ['tuft', 60, 4.6, 60, 1.5, .5, 1.1], ['reeds', 9, 10.4, 11.6, 1, .5, .8]] },
  canyon: { grow: [['hoodoo', 3, 17, 60, 1, .7, 1.5, { solid: [1.6, 7] }], ['redrock', 18, 8, 60, 1.4, .4, 2.2, { solid: [1.3, 1.2] }], ['redrock', 2.4, 16, 34, 1, 2, 3.6, { solid: [1.3, 1.2], pad: 6 }], ['redslab', 6, 10, 60, 1.2, .6, 1.8, { solid: [1.7, 1] }], ['redchips', 26, 6, 60, 1.1, .6, 1.8], ['sage', 14, 6, 40, 1.3, .5, 1], ['thornbush', 5, 7, 40, 1.2, .5, 1.1], ['tuft', 50, 4.7, 40, 1.5, .5, 1], ['pebbles', 46, 4.4, 40, 1.4, .8, 2]] },
  marsh: { grow: [['cattails', 260, 5.6, 110, 1.25, .7, 1.4, { wet: 1 }], ['reeds', 70, 5.4, 60, 1.3, .7, 1.4, { wet: 1 }], ['mosstree', 44, 11, 200, 1.2, .7, 1.5, { solid: [.4, 5], pad: 4 }], ['drowned', 9, 11, 140, 1.2, .7, 1.4, { solid: [.35, 4] }], ['lily', 26, 9, 90, 1.2, .7, 1.5, { float: 1 }], ['mossrock', 10, 7, 70, 1.3, .5, 1.6, { solid: [.8, .8] }], ['mosslog', 4, 9, 60, 1.2, .7, 1.1], ['pipe', 1.2, 10, 40, 1, .8, 1.5, { solid: [1, 1] }], ['grass', 90, 4.7, 50, 1.5, .7, 1.3]] },
  solar: { relief: 1, grow: [['panel', 0, 11, 44, 1, 1, 1, { grid: [6.4, 8.6, .94, 13, 40], still: 1, solid: [.2, 2], lie: 1 }], ['panelfar', 0, 44, 210, 1, 1, 1, { grid: [6.4, 8.6, .97, 45, 205], still: 1, lie: 1 }], ['wirefence', 0, 9.6, 9.6, 1, 1, 1, { edge: 4, still: 1, lie: 1 }], ['deadpanel', 1.6, 9, 40, 1, .9, 1.1, { solid: [1, .4] }], ['crate', 1.6, 11, 12.5, 1, .9, 1.2, { solid: [.4, 1] }], ['transformer', .7, 11.2, 12, 1, 1, 1.1, { still: 1, solid: [.9, 1.2] }], ['drygrass', 90, 4.7, 60, 1.4, .4, .9], ['grass', 60, 4.7, 60, 1.4, .4, .8], ['pebbles', 26, 4.4, 40, 1.4, .6, 1.3]] },
  snow: { grow: [['snowfir', 210, 9, 260, 1.35, .7, 1.7, { solid: [.25, 6], pad: 4 }], ['deadpine', 8, 9, 120, 1.2, .7, 1.4, { solid: [.2, 5] }], ['snowrock', 13, 8, 150, 1.4, .5, 2.6, { solid: [1, 1] }], ['bricks', 1.3, 8, 18, 1, .8, 1.3, { solid: [1.4, 2] }], ['stake', 0, 5, 5.4, 1, 1, 1, { edge: 16 }], ['fence', .8, 9, 22, 1, .9, 1.1]] },
  glass: { relief: .8, grow: [['spire', 2.4, 22, 170, 1, .8, 2.4, { solid: [1, 4], pad: 4 }], ['shards', 11, 9, 110, 1.3, .6, 2, { solid: [.5, 2] }], ['strike', 5, 10, 90, 1.1, .8, 1.7, { solid: [.25, 3] }], ['puddleglass', 9, 6, 60, 1.2, .6, 1.8], ['goldrock', 5, 8, 120, 1.4, .5, 1.6, { solid: [.8, .7] }], ['drygrass', 10, 4.8, 50, 1.4, .5, 1]] },
};

// Trips from road 6 on: what grows comes up to the road here and keeps back there (`close` in dress(), world.js), instead of stopping at one line. Only what cannot be had that way stands here
export const NEARER = {
  orchard: { grow: AGAIN.orchard.grow.map(g => g[0] === 'fruit' ? ['fruit', 0, 6, 120, 1, .85, 1.15, { grid: [6.6, 7, .74, 7, 95], wild: 1, solid: [.18, 2.5] }] : g[0] === 'fruit2' ? ['fruit2', 0, 6, 120, 1, .85, 1.15, { grid: [6.6, 7, .5, 7, 95, 3], wild: 1, solid: [.18, 2.5] }] : g) },
};

// vn: soft noise 0..1 of place and seed, sm: smoothstep, line: a slow line along z (-1..1), tile: the noise picture (art/nature.js), rnd: a fixed number per whole number
export function heights({ vn, sm, line, tile, rnd }, old) {
  const { abs, floor, hypot, max, min, sin, exp } = Math;
  // long hills with a sharp back: up slowly from the windy side, down in a slope of loose sand. They run across the land, because the lattice is finest that way
  const dunes = (x, z) => { const w = (z + x * .34) / 96 + 1.5 * vn(x / 190, z / 240, 44), i = floor(w), f = w - i, h = .35 + .65 * vn(x / 130 + i * 7.3, i * 3.1, 45); return h * (f < .72 ? (f / .72) ** 1.35 : 1 - sm(.72, 1, f)); };
  // the mountain that smokes: one per 2600 m at most, always far from the road. Its foot is wider than what the fog lets one see
  const cone = z => { const c = floor(z / 2600); return { z: (c + .3 + .4 * rnd(c, 47)) * 2600, s: rnd(c, 48) < .5 ? -1 : 1, d: 470 + 40 * rnd(c, 49), h: 120 + 50 * rnd(c, 50) }; };
  const S = {
    ...old,
    scrub: (x, z, d, u) => { const s = abs(vn(x / 150, z / 190, 40) * .75 + vn(x / 48, z / 48, 41) * .25 - .5); return old.scrub(x, z, d, u) * 1.5 + (vn(x / 38, z / 38, 42) - .45) * 4.5 * sm(14, 50, d) - 2.2 * sm(.062, .022, s) * sm(17, 46, d); },
    salt: (x, z, d) => { const n = vn(x / 150, z / 150, 4); return -.22 * sm(5, 10, d) + sm(.70, .80, n) * sm(200, 290, d) * (11 + 20 * vn(x / 34, z / 34, 43)); },
    scrap: (x, z, d, u) => old.scrap(x, z, d, u) * 1.12 + sm(.60, .86, vn(x / 58, z / 58, 46)) * 9 * sm(26, 70, d),
    orchard: (x, z, d) => (vn(x / 140, z / 140, 7) - .4) * 13 * sm(20, 130, d) - .62 * sm(8.9, 10.9, d) * sm(13.9, 11.1, d) * sm(.25, .45, vn(z / 70, 1.5, 51)),
    marsh: (x, z, d, u) => old.marsh(x, z, d, u) - .5 * sm(.56, .30, vn(x / 46, z / 46, 52)) * sm(10, 26, d),
    solar: (x, z, d) => (vn(x / 170, z / 140, 14) - .5) * 19 * sm(18, 130, d) + (vn(x / 60, z / 70, 53) - .5) * 3 * sm(14, 60, d),
    snow: (x, z, d, u) => { const n = 1 - abs(vn(x / 30 + z / 90, z / 26, 54) * 2 - 1), k = 1 - abs(vn(x / 150, z / 150, 55) * 2 - 1); return old.snow(x, z, d, u) + n * n * 1.5 * sm(7, 20, d) * sm(150, 90, d) + k * k * 62 * sm(150, 420, d); },
    glass: (x, z, d) => { const p = zoneOf(tile, 'pool', x, z), flat = 1 - .93 * sm(.555, .605, p); return (dunes(x, z) * 27 * sm(9, 58, d) + (vn(x / 13, z / 20, 19) - .3) * .8 * sm(5.5, 14, d) * sm(80, 40, d)) * flat - .5 * (1 - flat) * sm(6, 14, d); },
    lava: (x, z, d, u) => {
      const s = d > 14 && d < 420 ? sm(.075, .024, abs(zoneOf(tile, 'lava', x, z) - LAVA.mid)) * sm(LAVA.near, LAVA.full, d) : 0; let y = (vn(x / 74, z / 74, 56) - .4) * 13 * sm(12, 95, d) + (d < 130 ? (vn(x / 15, z / 15, 57) - .5) * 1.8 * sm(7, 22, d) : 0) - 1.5 * s;
      if (d > 200) { const c = cone(z), r = hypot(d - c.d, z - c.z); if (Math.sign(u) === c.s && r < 260) y += c.h * max(0, 1 - r / 260) ** 1.5 - c.h * .16 * exp(-((r / 34) ** 2)); } return y;
    },
    seabed: (x, z, d) => { const n = vn(x / 190, z / 170, 58), q = n * 5, i = floor(q), f = q - i; return ((i + sm(.62, .95, f)) / 5 - .35) * 17 * sm(16, 120, d) + (vn(x / 24, z / 24, 59) - .5) * 1.3 * sm(8, 26, d); },
    burnt: (x, z, d) => (vn(x / 120, z / 120, 60) - .4) * 17 * sm(12, 120, d) + (vn(x / 19, z / 19, 64) - .5) * 1.5 * sm(7, 24, d) * sm(150, 80, d),
    forest: (x, z, d, u) => (vn(x / 125, z / 125, 65) - .38) * 22 * sm(10, 130, d) + (vn(x / 21, z / 21, 66) - .5) * 1.9 * sm(6, 22, d) * sm(150, 80, d) + 26 * sm(170, 420, d) * vn(z / 330, u < 0 ? 2 : 6, 67),
  };
  return { S, cone };
}
