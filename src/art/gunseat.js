// The gunner's seat: a plate one welds on, a post, a tractor saddle that turns on it, two arms at the shoulders that carry a gun in front of the eyes. mods/gunseat.js turns 'swivel' and 'arms'. The eyes are at y 0 of 'arms'.
import * as T from 'three';
import { kit, PI, smooth, fbm, vnoise } from '../lib.js';

const RUST = '#7c4526', IRON = '#4b4542', STEEL = '#8b8478';
const worn = (c, amt = .45, sc = 7, seed = 1) => { const a = new T.Color(c), b = new T.Color(RUST), o = new T.Color(); return p => o.copy(a).lerp(b, smooth(1 - amt, 1.05 - amt * .5, fbm(p.x * sc + p.z * sc * .7, p.y * sc - p.z * sc * .3, seed, 3) + .18)).multiplyScalar(.84 + .28 * vnoise(p.x * 11, p.z * 11 + p.y * 9, seed + 4)); };
export const FLOOR = -.56, EYE = .62;                                  // from the middle of its box
export function gunseat() {
  const g = new T.Group(), K = kit(), M = kit(), f = worn('#55504a', .5, 8, 3), olive = worn('#5f6647', .42, 6, 9); const zone = o => { o.userData.zone = 'gunseat'; return o; };
  K.cyl(.25, .27, .022, f, 0, FLOOR + .011, 0, 0, 0, 0, 24); for (let i = 0; i < 6; i++) { const a = i / 6 * PI * 2; M.cyl(.015, .015, .02, STEEL, Math.cos(a) * .21, FLOOR + .03, Math.sin(a) * .21, 0, a, 0, 6); } for (let i = 0; i < 4; i++) { const a = i / 4 * PI * 2 + .4; K.box(.012, .12, .13, f, Math.cos(a) * .10, FLOOR + .08, Math.sin(a) * .10, 0, PI / 2 - a, 0); }
  K.cyl(.052, .058, .24, f, 0, FLOOR + .14, 0, 0, 0, 0, 16); M.cyl(.075, .075, .03, STEEL, 0, FLOOR + .27, 0, 0, 0, 0, 20); g.add(zone(K.mesh('matte')), zone(M.mesh('metal')));
  // what turns with the gunner
  const s = new T.Group(); s.name = 'swivel'; const A = kit(), B = kit(), C = kit(), y0 = FLOOR + .29;
  A.cyl(.036, .036, .13, f, 0, y0 + .06, -.02, 0, 0, 0, 14); A.lathe([[0, .0], [.10, .004], [.17, .022], [.205, .055], [.212, .06], [.2, .05], [.16, .012], [.09, -.008], [0, -.012]], olive, 0, y0 + .13, -.03, 0, 0, 0, 26); for (let i = -2; i <= 2; i++) A.box(.012, .004, .22 - Math.abs(i) * .03, '#2d2a26', i * .052, y0 + .139 + Math.abs(i) * .008, -.03);
  for (const x of [1, -1]) { B.tube([[x * .05, y0 + .08, -.08], [x * .17, y0 + .10, -.26], [x * .25, y0 + .30, -.30], [x * .29, EYE - .30, -.24], [x * .29, EYE - .06, -.10], [x * .29, EYE - .02, 0]], .017, f, 30, 8); C.cyl(.032, .032, .05, STEEL, x * .29, EYE, 0, 0, 0, PI / 2, 14); C.cyl(.014, .014, .075, '#b5afa4', x * .29, EYE, 0, 0, 0, PI / 2, 6); }
  A.rbox ? A.rbox(.40, .20, .045, .02, '#3a332c', 0, y0 + .36, -.285, .12) : A.box(.40, .20, .045, '#3a332c', 0, y0 + .36, -.285, .12); B.tube([[.24, y0 + .27, -.30], [0, y0 + .25, -.32], [-.24, y0 + .27, -.30]], .013, f, 14, 7); for (const x of [1, -1]) { B.tube([[x * .06, y0 + .05, .02], [x * .16, y0 - .06, .22], [x * .17, y0 - .13, .34]], .013, f, 12, 7); B.box(.11, .012, .13, f, x * .17, y0 - .135, .37, .2); for (let i = 0; i < 3; i++) B.box(.10, .006, .008, '#8b8478', x * .17, y0 - .124 - i * .009, .33 + i * .036, .2); }
  for (const [k, m] of [[A, 'matte'], [B, 'matte'], [C, 'metal']]) s.add(zone(k.mesh(m)));
  // what goes up and down with the gun
  const arms = new T.Group(); arms.name = 'arms'; arms.position.y = EYE; const D = kit(), E = kit();
  for (const x of [1, -1]) { D.tube([[x * .265, 0, 0], [x * .262, -.10, .16], [x * .235, -.19, .32], [x * .15, -.245, .50], [x * .06, -.262, .58]], .015, f, 26, 8); D.cyl(.03, .03, .03, f, x * .262, 0, 0, 0, 0, PI / 2, 12); D.tube([[x * .262, -.10, .16], [x * .262, -.18, -.02], [x * .262, -.20, -.14]], .012, f, 10, 7); D.cyl(.036, .036, .07, worn('#6b5f55', .5, 9, 5), x * .262, -.205, -.18, 0, 0, PI / 2, 14); }
  D.box(.16, .045, .10, f, 0, -.262, .60); E.box(.012, .11, .07, STEEL, .038, -.20, .60); E.box(.012, .11, .07, STEEL, -.038, -.20, .60); E.cyl(.008, .008, .10, '#b5afa4', 0, -.17, .60, 0, 0, PI / 2, 8);
  for (const x of [1, -1]) { D.box(.21, .23, .007, olive, x * .165, -.315, .735, -.10, x * .32, 0); D.box(.10, .14, .007, olive, x * .20, -.135, .72, -.10, x * .32, 0); for (const [u, v] of [[.08, -.22], [.245, -.24], [.10, -.41], [.24, -.40]]) E.cyl(.008, .008, .012, STEEL, x * u, v, .742 - u * .16, PI / 2, 0, 0, 7); } D.box(.30, .02, .02, f, 0, -.285, .69);
  arms.add(zone(D.mesh('matte')), zone(E.mesh('metal'))); s.add(arms); g.add(s); return g;
}
