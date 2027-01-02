// How things break: what one eats. What the fields mean: index.js
import { fan, flat, lay, plane } from './glass.js';
const melon = (p, d) => ['flesh', d < .008 ? '#f2bfa6' : d < .022 ? '#e2564a' : '#d5302b'];
// the cake stays stuck to its plate with the lowest crumbs; above that it falls into slices, and every slice comes apart once more under the cream, which one sees there. (Its walls are open in the model: these planes were picked because every piece is closed with them)
const slices = [[1, -.083, .103], [-.403, 1, -.026], [-.577, -1, .102]], within = (x, z) => { const [a, b] = slices.map(([X, Z, g]) => x * X + z * Z + g * .1).sort((a, b) => b - a); return a - b; };
const cake = ([x, y, z]) => { const r = Math.hypot(x, z); return y < -.083 && r > .111 || y < -.0875 ? ['china', '#efe9df'] : y > .028 || y > .012 && r > .1115 ? ['foam', '#f0a9bd'] : y > -.049 && y < -.034 && r < .104 && within(x, z) > .012 ? ['foam', '#f4e8d6'] : ['crust', '#8a5028']; };
const pie = ([x]) => x > .004 ? ['flesh', '#e9b648'] : x > -.002 ? ['wet', '#a8321a'] : ['crust', '#ecd3a0'];
const egg = ([x, y, z]) => { const r = Math.hypot(x, z); return r / .031 > 1 || Math.hypot(r / .031, (y - .012) / .046) > 1 ? ['china', '#e9ece8'] : Math.hypot(r, y - .008) < .017 ? ['matte', '#f0a92c'] : ['wet', '#f7f3e6']; };
export default {
  watermelon: { cuts: [[-.211, .363, -.091], [-.27, -.178, .31], [-.253, -.149, -.283], [.284, .291, -.089], [.286, -.213, .015]], full: true, rough: .008, grain: .06, core: melon },
  birthdaycake: { cuts: () => lay(fan(slices, .1), -.082, { 0: [.016, 1, -.016, -.04], 1: [-.002, 1, 0, -.04], 2: [.007, 1, .017, -.043] }), full: true, rough: .004, grain: .024, core: cake },
  pizzawheel: { cuts: () => flat([-72, 4, 51, 81, 155, 226]), full: true, rough: .004, grain: .06, core: pie },
  jelly: { cuts: () => lay(fan([[1, .2, .1], [-.3, 1, 0], [-1, -.3, .1], [.2, -1, .1]], .1), -.0435, { 0: [.3, 1, -.2, 0] }), full: true, rough: .003, grain: .036, core: ([x, y]) => y < -.0485 ? ['china', '#eef0ee'] : ['wet', '#58b443'] },
  boiledegg: { cuts: () => [1, -1].flatMap(k => [[[0, -1, 0, -.0055], plane(.3 * k, .2 * k, -.92 * k, .006 * k)], [[0, 1, 0, .0055], plane(.8 * k, .1 * k, .6 * k, .003 * k)]]), full: true, rough: .0008, grain: .017, core: egg },
};
