// Things out of the moulds of the buildings that are nobody's wall: they hang or stand where the plan says and are yours if you want them (place_<name>, mods/places.js). Nothing of the kind is drawn into a house.
//   hang(b, 'hammer', x, y, z, { ry, rz, state })   on a nail: z is the face of the wall, the thing looks along +z of the plan. It does not move until somebody takes it or the wall goes (mods/keepsakes.js)
//   stand(b, 'engine', x, y, z, { ry })             on its own feet
import { PROP } from './buildings.js'; import { model } from './moulds.js';
// mould, kilos, how much bigger, the box round it and its middle
const LOOSE = {
  spanner: ['workdecor/t_spanner', .9, 1.9, [.06, .24, .01], [0, -.1, .01]], pipewrench: ['workdecor/t_pipe', 1.6, 1.29, [.07, .38, .01], [.01, -.15, .01]], hammer: ['workdecor/t_hammer', 1.1, 1.18, [.1, .32, .01], [0, -.14, .01]], saw: ['workdecor/t_saw', .7, 1.18, [.39, .14, .02], [-.01, -.07, .01]], pliers: ['workdecor/t_pliers', .4, 1.23, [.06, .19, .02], [0, -.05, .01]],
  hubcap: ['workdecor/cap', .8, 1, [.35, .33, .05], [0, 0, .03]], exhaust: ['workdecor/exhaust', 6, 1, [.25, 1.53, .16], [-.01, -.75, .08]], mask: ['workdecor/mask', .7, 1, [.23, .38, .14], [0, -.14, .07]], broom: ['workdecor/broom', 1, 1, [.37, 1.45, .15], [0, .72, .06]], engine: ['workdecor/engine', 70, 1, [.66, .62, .38], [0, .31, .02]], cardoor: ['workdecor/cardoor', 15, 1, [.95, 1.07, .25], [0, .54, .1]],
  hat: ['moteldecor/hat', .2, 1, [.35, .34, .16], [0, -.05, .09]], bag: ['moteldecor/bag', .6, 1, [.27, .52, .09], [0, -.26, .06]], oilcan: ['filldecor/can', .7, 1, [.09, .17, .08], [0, .09, 0]],
};
for (const k in LOOSE) { const [m, mass, s, [w, h, d], [x, y, z]] = LOOSE[k], t = Math.max(.03, d * s); PROP[k] = { mass, shape: [{ w: w * s, h: h * s, d: t, at: [x * s, y * s, Math.max(z * s, d * s < .03 ? t / 2 : 0)] }], model: e => { const g = model(m, { wear: .35, tint: e.state.c ? { c: e.state.c } : {} }); g.scale.setScalar(s); return g; } }; }
export const stand = (b, k, x, y, z, o = {}) => b.prop(k, x, y, z, o), hang = (b, k, x, y, z, o = {}) => b.prop(k, x, y, z, { ...o, state: { ...o.state, hung: 1 } });
