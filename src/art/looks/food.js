// food: what is special about these things: { kind: { name, tint, over } }, see tools/forge/README.md
// A model for every stage of being eaten: [as long as more than this is left, model] ..., the last one for the rest
const eaten = (...l) => ({ f }) => (l.find(([k]) => f > k) || l.at(-1))[1];
const stages = (...l) => ({ name: eaten(...l) });
// a candle that burns as long as there is cake
const flame = ({ glowA }) => glowA.lathe([[0, -.009], [.0035, -.006], [.0048, -.001], [.0034, .006], [.0012, .012], [0, .015]], '#ffffff', .02, .141, .02, 0, 0, 0, 8);

export default {
  apple: stages([.9, 'apple'], [.3, 'apple_bite'], [0, 'apple_core']),
  onion: stages([.9, 'onion'], [.3, 'onion_half'], [0, 'onion_end']),
  bananas: stages([.9, 'bananas'], [.3, 'bananas_three'], [0, 'bananas_one']),
  cactusfruit: stages([.9, 'cactusfruit'], [.5, 'cactusfruit_bite'], [0, 'cactusfruit_end']),
  sausage: stages([.9, 'sausage'], [.3, 'sausage_bite'], [0, 'sausage_end']),
  loaf: stages([.9, 'loaf'], [.5, 'loaf_half'], [0, 'loaf_end']),
  corncob: stages([.9, 'corncob'], [.5, 'corncob_half'], [0, 'corncob_core']),
  simit: stages([.9, 'simit'], [.5, 'simit_part'], [0, 'simit_end']),
  boiledegg: stages([.9, 'boiledegg'], [0, 'boiledegg_open']),
  crisps: stages([.9, 'crisps'], [0, 'crisps_open']),
  chocobar: stages([.9, 'chocobar'], [.3, 'chocobar_bite'], [0, 'chocobar_end']),
  birthdaycake: { ...stages([.95, 'birthdaycake'], [.4, 'birthdaycake_cut'], [0, 'birthdaycake_slice']), over: flame },
  jelly: stages([.9, 'jelly'], [.5, 'jelly_half'], [0, 'jelly_end']),
  stiffish: stages([.9, 'stiffish'], [.5, 'stiffish_bite'], [0, 'stiffish_bones']),
  cheesewheel: stages([.95, 'cheesewheel'], [.4, 'cheesewheel_cut'], [0, 'cheesewheel_slice']),
  watermelon: stages([.95, 'watermelon'], [.4, 'watermelon_cut'], [0, 'watermelon_slice']),
  pizzawheel: stages([.95, 'pizzawheel'], [.4, 'pizzawheel_cut'], [0, 'pizzawheel_slice']),
};
