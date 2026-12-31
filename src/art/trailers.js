// Trailers (TRAILERS in cardata.js). Their bodies are made in Blender: tools/forge/make/car_trailers.py -> bodies/tagalong.json, longhaul.json. Here they are put together: the wheel on its crank is a part of its own, 'leg', because it folds up when the trailer is coupled (mods/tow.js).
// The bar for the nose of a car and the ball under its tail are drawn below, in code.
import * as T from 'three';
import { kit, MAT, PI, smooth, fbm, vnoise } from '../lib.js';
import { CARS } from '../cardata.js';
import { build } from './bodies.js';

const RUST = '#7c4526', worn = (c, amt = .4, to = RUST, sc = 6, seed = 1) => { const a = new T.Color(c), b = new T.Color(to), o = new T.Color(); return p => { const n = fbm(p.x * sc + p.z * sc * .7, p.y * sc - p.z * sc * .3, seed, 3); return o.copy(a).lerp(b, smooth(1 - amt, 1.05 - amt * .5, n + .18)).multiplyScalar(.86 + .26 * vnoise(p.x * 9, p.z * 9 + p.y * 7, seed + 4)); }; };
const hinge = c => [.125, c.tow[1] - .085, c.tow[2] - .40];                // LEG in car_trailers.py
const GREY = MAT.wood.clone(); GREY.roughness = 1.7;                       // planks that lay in the sun for years: no varnish left to shine, the grain runs along the bed and is paler than that of a veneer (KIND.wood in look.js)
{ const was = GREY.onBeforeCompile, key = GREY.customProgramCacheKey; GREY.customProgramCacheKey = function () { return key.call(this) + 'plank'; };
  GREY.onBeforeCompile = function (s, r) { was.call(this, s, r); s.fragmentShader = s.fragmentShader.replace('texture2D(t_hide,vOP.xz*', 'texture2D(t_hide,vOP.zx*').replace('vec3(.24,.17,.13),vec3(1.62,1.48,1.28)', 'vec3(.60,.53,.47),vec3(1.26,1.19,1.09)'); }; }
const make = id => () => {
  const g = new T.Group(), at = hinge(CARS[id]), leg = build(id, 'leg', { zone: 'towbar', slots: { leg: { at } } }); g.add(...build(id, 'shell', { paint: MAT.paint, zone: 'paint' }).children);
  leg.name = 'leg'; leg.position.set(...at); g.add(leg); g.traverse(o => { if (o.material === MAT.wood) o.material = GREY; }); return g;
};
export const trailerArt = { tagalong: make('tagalong'), longhaul: make('longhaul') };

// the bar on its own: two eyes to bolt it on with, a head at the other end. z = 0 is where the car's nose is
const head = (K, M, y, z) => { K.box(.10, .10, .10, worn('#57514a', .5, RUST, 7, 3), 0, y, z - .17); M.box(.055, .05, .15, worn('#8b8478', .35), 0, y + .01, z - .07); M.ball(.042, worn('#8b8478', .3), 0, y + .012, z, [1, .85, 1.15], 14); M.box(.018, .016, .17, worn('#a23a2c', .5), 0, y + .075, z - .09, -.32); };
export function drawbar() {
  const K = kit(), M = kit(), f = worn('#5f5348', .55, RUST, 9, 6); for (const s of [1, -1]) { const x0 = .24, z1 = .86, l = Math.hypot(x0 - .03, z1); K.box(.045, .06, l, f, s * (x0 + .03) / 2, 0, z1 / 2, 0, -s * Math.atan2(x0 - .03, z1)); K.box(.07, .11, .05, f, s * x0, 0, -.02); M.cyl(.016, .016, .12, '#8b8478', s * x0, 0, .012, 0, 0, PI / 2, 8); M.cyl(.024, .024, .02, '#8b8478', s * (x0 + .055), 0, .012, 0, 0, PI / 2, 6); }
  K.box(.34, .04, .05, f, 0, 0, .32); K.box(.62, .07, .04, f, 0, 0, -.05); head(K, M, 0, 1.05); const g = new T.Group(); g.add(K.mesh('matte'), M.mesh('metal')); for (const m of g.children) { m.userData.zone = 'drawbar'; m.position.z = -.49; } return g;
}
// under the tail of every car: a flat bar out of the dark, a ball on it. at = where the ball is
export function hitch([x, y, z]) { const K = kit(), f = worn('#4b4542', .5, RUST, 9, 2); K.box(.07, .016, .42, f, x, y - .058, z + .19); K.box(.07, .10, .016, f, x, y - .10, z + .39); K.cyl(.015, .019, .045, '#8b8478', x, y - .03, z, 0, 0, 0, 10); K.ball(.026, '#a9a49b', x, y, z, 1, 12); K.cyl(.02, .02, .02, '#77716a', x, y - .074, z, 0, 0, 0, 6); const m = K.mesh('metal'); m.name = 'hitch'; m.userData.ghost = true; return m; }
