// containers: { kind: { name(o) => which model, tint(o) => its colour, over(m, o) prints and small pieces on top } }   o = { v look, f how much is left 0..1, on, tag liquid, old 0..2 }
import { FLUID } from '../props.js';
const its = ({ tag }) => FLUID[tag].c, boost = model => ({ name: () => model, tint: its, over: ({ wrap }, { tag }) => wrap('f_' + tag, .0688, .1, 2.4, 0, -.03) });

export default {
  jerrycan: { tint: its, over: ({ label }, { tag }) => label('f_' + tag, .2, .13, 0, -.03, .099) },
  flatcan: { tint: its, over: ({ label }, { tag }) => { label('f_' + tag, .165, .083, .028, .011, .1168); label('t_' + tag, .15, .054, .028, .011, -.1168, 0, Math.PI, .05); } },
  jug: { tint: its, over: ({ label }, { tag }) => label('f_' + tag, .165, .105, .043, -.082, .0885) },
  petbottle: { tint: its, over: ({ wrap }, { tag }) => wrap('t_' + tag, .0556, .046, 2.6, 0, -.02) },
  glassbottle: { over: ({ wrap }, { tag }) => wrap('t_' + tag, .0508, .048, 2.6, 0, -.05) },
  oiltin: { name: () => 'oil_tin', tint: its, over: ({ label }, { tag }) => { label('f_' + tag, .124, .096, 0, .03, .0535); label('stripes', .124, .028, 0, -.07, .0535); } },
  oilbottle: { tint: its, over: ({ label }, { tag }) => label('f_' + tag, .165, .125, 0, -.05, .063) },
  carboy: { tint: its, over: ({ label }, { tag }) => label('f_' + tag, .2, .118, 0, -.085, .1815) },
  boost_nitro: boost('boost_flask'), boost_frost: boost('boost_flask'), boost_float: boost('boost_cone'), boost_slick: boost('boost_cone'), boost_shine: boost('boost_jug'), boost_honey: boost('boost_jug'),
  keg: { tint: its, over: ({ wrap }, { tag }) => wrap('f_' + tag, .2425, .19, 1.35, 0, 0) },
  fryerpot: { over: ({ wrap }, { tag }) => wrap('t_' + tag, .1563, .06, 1, 0, -.03) },
  coolerbottle: { tint: its, over: ({ wrap }, { tag }) => wrap('f_' + tag, .1386, .1, 1.3, 0, -.06) },
  canteen: { over: ({ label }, { tag }) => label('t_' + tag, .13, .05, 0, 0, .0305, 0, 0, -.08) },
  // the handle is in front: the tape goes to the side of it
  drizzler: { tint: its, over: ({ wrap }, { tag }) => wrap('t_' + tag, .0525, .032, 1.9, 0, -.036, 0, 0, -1.25) },
  // two of painted steel, the third of wood
  bucket: { name: ({ v }) => v === 2 ? 'bucket_wood' : 'bucket', tint: ({ v }) => ['#3b7fb0', '#c9402e'][v] },
};
