// The Sags: old upholstery that got up and wandered off. Seven original creatures, four tiers of scrap armour, their poses, and one
// draw call per creature type: all skeletons of the whole herd live in a single small texture that the vertex shader reads.
import * as T from 'three'; import { LOOK, TOON, GRIT, dressHerd } from '../look.js'; import { corpse, CORPSE_RIG } from './corpse.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { kit, PI, TAU, clamp, lerp, smooth, fbm } from '../lib.js';

export const HIPS = 0, CHEST = 1, HEAD = 2, JAW = 3, ARML = 4, HANDL = 5, ARMR = 6, HANDR = 7, LEGL = 8, FOOTL = 9, LEGR = 10, FOOTR = 11, EXTRA = 12, ALT = 13, BONES = 14, ROWS = 64;
const PARENT = [-1, HIPS, CHEST, HEAD, CHEST, ARML, CHEST, ARMR, HIPS, LEGL, HIPS, LEGR, CHEST, -1];

/* ---------- sculpting: lumps, limbs and cloth ---------- */
const _c = new T.Color(), _d = new T.Color(), _p = new T.Vector3(), _w = new T.Vector3();
const lumpy = (g, amp, f = 5, s = 3) => { if (!amp) return g; const p = g.attributes.position; for (let i = 0; i < p.count; i++) { _p.fromBufferAttribute(p, i); const n = 1 + (fbm(_p.x * f + _p.z * 3.1 + 9, _p.y * f - _p.z * 2.3 + 9, s, 2) - .4) * amp; p.setXYZ(i, _p.x * n, _p.y * n, _p.z * n); } g.computeVertexNormals(); return g; };
const blob = (k, r, s, c, x, y, z, rx = 0, ry = 0, rz = 0, amp = .25, seg = 12) => k.add(lumpy(new T.SphereGeometry(r, seg, Math.ceil(seg * .7)), amp, 2.2 / r, seg + r * 90 | 0), c, x, y, z, rx, ry, rz, s);
// a limb through points [x, y, z, radius]
function limb(k, pts, c, seg = 8, n = 8) {
  const cv = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], p[1], p[2]))), g = new T.TubeGeometry(cv, seg, 1, n), p = g.attributes.position, m = pts.length - 1;
  for (let i = 0; i <= seg; i++) { const u = i / seg, t = cv.getUtoTmapping(u) * m, j = Math.min(m - 1, Math.floor(t)), r = lerp(pts[j][3], pts[j + 1][3], smooth(0, 1, t - j)); cv.getPointAt(u, _w); for (let a = 0; a <= n; a++) { const q = i * (n + 1) + a; _p.fromBufferAttribute(p, q).sub(_w).multiplyScalar(r).add(_w); p.setXYZ(q, _p.x, _p.y, _p.z); } }
  g.computeVertexNormals(); k.add(g, c); for (const e of [pts[0], pts[m]]) k.add(new T.SphereGeometry(e[3], n, 6), c, e[0], e[1], e[2]); return k;
}
// cloth: a base colour that gets blotchy, optionally striped
const cloth = (a, b = null, o = {}) => { const A = new T.Color(a), D = new T.Color(b || a); if (!b) D.multiplyScalar(.55); const f = o.f || 7, S = o.stripe && new T.Color(o.stripe); return p => { const n = fbm(p.x * f + p.z * 4 + 20, p.y * f + 20 - p.z * 3, 5, 3); _c.copy(S && Math.sin((o.axis === 'x' ? p.x : o.axis === 'z' ? p.z : p.y) * (o.n || 60)) > 0 ? S : A); return _c.lerp(D, smooth(.42, .72, n) * (o.k ?? .7)); }; };
const EYE = '#ffe9a0', INK = '#1c1716', STUFF = '#f2e6cc', TOOTH = '#efe3bd';

function creature(build) {
  const list = [], part = (bone, fn, lum = 0, shine = 0, mtl = 0) => { const k = kit(); fn(k); if (k.empty()) return; const g = k.geo(), n = g.attributes.position.count; if (TOON) g.computeVertexNormals(); for (const [name, v] of [['bone', bone], ['lum', lum], ['shine', shine], ['mtl', mtl]]) g.setAttribute(name, new T.BufferAttribute(new Float32Array(n).fill(v), 1)); list.push(g); };
  const eye = (bone, x, y, z, r, c = EYE, look = [0, 0, 1], pupil = .5) => { part(bone, k => k.ball(r, c, x, y, z, 1, 10), 1); part(bone, k => { const l = Math.hypot(...look); k.ball(r * pupil, INK, x + look[0] / l * r * .68, y + look[1] / l * r * .68, z + look[2] / l * r * .68, 1, 8); }); };
  build(part, eye); return mergeGeometries(list);
}
const both = f => { f(1); f(-1); };
const L = (s, l, r) => s > 0 ? l : r;

/* ---------- the seven ---------- */
const SCULPT = {
  // A sad pear on a question-mark neck, knuckles near the ground, flared trousers, a cardigan losing its filling.
  dawdler(part, eye) {
    const skin = cloth('#7f9a7a', '#4e6656'), wool = cloth('#a8502e', '#6d3323', { stripe: '#b9652f', n: 85 }), jeans = cloth('#4a4668', '#2f2c46');
    part(HIPS, k => { blob(k, .28, [1.1, .85, .95], jeans, 0, .86, 0); });
    part(CHEST, k => { blob(k, .31, [1.05, 1.1, .92], wool, 0, 1.08, .01); blob(k, .19, [1.25, .9, .9], wool, 0, 1.36, 0); blob(k, .1, [1.1, .7, .9], STUFF, -.22, 1.43, .02, 0, 0, .4, .7); blob(k, .06, [1, 1, 1], STUFF, -.29, 1.36, .07, 0, 0, 0, .7, 8); for (let i = 0; i < 3; i++) k.cyl(.028, .028, .02, ['#e3b23a', '#d9d2bd', '#5aa0a0'][i], .02 * i - .02, 1.26 - i * .12, .285 - Math.abs(i - 1.6) * .02, PI / 2, 0, 0, 8); k.box(.16, .15, .02, '#d8a53a', .15, .98, .265, .05, .5, .15); });
    part(HEAD, k => { limb(k, [[0, 1.40, 0, .085], [0, 1.64, .1, .07], [0, 1.68, .28, .07], [0, 1.58, .42, .09]], skin, 10); blob(k, .21, [.95, 1.15, .95], skin, 0, 1.5, .47); blob(k, .055, [1, 1.7, 1], cloth('#c07a6a'), 0, 1.44, .68, .25, 0, 0, .1, 8); both(s => blob(k, .07, [.4, 1.3, .8], skin, s * .2, 1.47, .44, 0, 0, s * .4, .1, 8)); limb(k, [[.02, 1.72, .44, .012], [.1, 1.86, .4, .01], [.02, 1.92, .46, .01], [-.05, 1.82, .5, .008]], '#2a2320', 10, 5); });
    eye(HEAD, .085, 1.555, .635, .075); eye(HEAD, -.085, 1.545, .645, .045);
    part(JAW, k => { blob(k, .15, [1, .55, 1], skin, 0, 1.335, .5); for (let i = -1; i < 2; i++) k.box(.045, .06, .02, i ? TOOTH : '#c9b98d', i * .055, 1.4, .625); });
    both(s => {
      part(L(s, ARML, ARMR), k => limb(k, [[s * .22, 1.37, 0, .1], [s * .33, 1.16, .02, .085], [s * .36, .95, .03, .095]], wool));
      part(L(s, HANDL, HANDR), k => { limb(k, [[s * .36, .95, .03, .05], [s * .37, .7, .06, .045], [s * .36, .5, .08, .05]], skin); blob(k, .1, [.8, 1.2, .6], skin, s * .36, .42, .09, 0, 0, 0, .15, 9); for (let i = -1; i < 2; i++) limb(k, [[s * .36 + i * .05, .36, .1, .028], [s * .36 + i * .065, .27, .12, .024], [s * .36 + i * .06, .2, .15, .018]], skin, 4, 6); });
      part(L(s, LEGL, LEGR), k => limb(k, [[s * .14, .84, 0, .14], [s * .16, .6, .01, .11], [s * .16, .42, .02, .1]], jeans));
      part(L(s, FOOTL, FOOTR), k => { limb(k, [[s * .16, .42, .02, .1], [s * .17, .22, .01, .14], [s * .17, .07, .01, .2]], jeans); blob(k, .1, [.9, .55, 1.5], s > 0 ? cloth('#c9a13c') : skin, s * .17, .05, .15, 0, s * .15, 0, .15, 9); });
    });
  },
  // Low and wrong: knees higher than its back, a wire coat-hook spine, a wide flat head and three amber eyes.
  skitter(part, eye) {
    const hide = cloth('#35333d', '#191820', { f: 6 }), pale = cloth('#e6d9b4', '#a89468');
    const ribs = p => (Math.sin(p.z * 34) > .35 && p.y > -.02 ? pale(p) : hide(p));
    part(HIPS, k => { limb(k, [[0, .40, -.62, .06], [0, .47, -.42, .16], [0, .5, -.2, .14], [0, .5, -.02, .13]], ribs, 12, 10); for (let i = 0; i < 3; i++) k.cyl(.002, .03, .2, pale, 0, .69 - i * .03, -.14 - i * .16, -.6, 0, 0, 6); });
    part(CHEST, k => { limb(k, [[0, .5, -.05, .13], [0, .52, .15, .18], [0, .5, .34, .13]], ribs, 10, 10); for (let i = 0; i < 2; i++) k.cyl(.002, .035, .24, pale, 0, .75, .2 - i * .15, -.5, 0, 0, 6); });
    part(HEAD, k => { blob(k, .18, [1.55, .62, 1.05], hide, 0, .56, .5, 0, 0, 0, .15); both(s => { limb(k, [[s * .16, .62, .44, .02], [s * .25, .84, .34, .014], [s * .38, .9, .24, .012], [s * .33, .8, .18, .01]], pale, 8, 5); }); k.box(.36, .025, .05, pale, 0, .655, .56, .3); });
    eye(HEAD, 0, .59, .67, .055, '#ffb13d', [0, -.1, 1], .45); both(s => eye(HEAD, s * .14, .58, .64, .045, '#ffb13d', [s * .3, -.1, 1], .45));
    part(JAW, k => { blob(k, .16, [1.45, .35, 1], hide, 0, .47, .53, 0, 0, 0, .1); for (let i = -3; i < 4; i++) k.cyl(.002, .022, .085, TOOTH, i * .058, .52, .665 - Math.abs(i) * .012, 0, 0, i * -.08, 5); });
    part(EXTRA, k => { limb(k, [[0, .42, -.6, .03], [0, .5, -.74, .02], [0, .62, -.82, .02]], hide, 6, 6); k.ball(.045, '#c23b3b', 0, .65, -.83, 1, 8); k.cyl(.03, .06, .14, '#d9574a', 0, .72, -.85, -.3, 0, 0, 8); });
    both(s => {
      part(L(s, ARML, ARMR), k => limb(k, [[s * .12, .5, .22, .07], [s * .3, .74, .24, .05], [s * .42, .93, .26, .055]], hide, 7));
      part(L(s, HANDL, HANDR), k => { limb(k, [[s * .42, .93, .26, .05], [s * .5, .5, .36, .035], [s * .5, .07, .44, .035]], ribs, 8); for (let i = -1; i < 2; i++) limb(k, [[s * .5, .05, .44, .03], [s * .5 + i * .06, .025, .54, .018]], pale, 3, 5); });
      part(L(s, LEGL, LEGR), k => limb(k, [[s * .1, .46, -.34, .09], [s * .3, .78, -.46, .06], [s * .4, 1.0, -.56, .06]], hide, 7));
      part(L(s, FOOTL, FOOTR), k => { limb(k, [[s * .4, 1.0, -.56, .055], [s * .5, .5, -.62, .035], [s * .5, .07, -.5, .035]], ribs, 8); for (let i = -1; i < 2; i++) limb(k, [[s * .5, .05, -.5, .03], [s * .5 + i * .06, .025, -.39, .018]], pale, 3, 5); });
    });
  },
  // An upside-down triangle with a mattress on its back and forearms like flour sacks.
  heaver(part, eye) {
    const hide = cloth('#8d3b34', '#54211f', { f: 4 }), belt = '#2d3440', ticking = cloth('#d8cfb8', '#a2967a', { stripe: '#4c6a92', axis: 'x', n: 42, k: .5 });
    part(HIPS, k => { blob(k, .36, [1.2, .8, .9], cloth('#3c4652', '#262d36'), 0, .8, 0); k.box(.2, .15, .06, '#c9a23a', 0, .93, .33); });
    part(CHEST, k => {
      blob(k, .58, [1.4, 1.0, .88], hide, 0, 1.45, 0, .1, 0, 0, .22, 16); blob(k, .3, [1.5, .8, .8], hide, 0, 1.02, .04);
      k.add(lumpy(new T.BoxGeometry(1.3, 1.25, .26, 10, 6, 2), .05, 3), ticking, 0, 1.62, -.56, -.14); for (let i = 0; i < 9; i++) k.ball(.03, '#33465f', (i % 3 - 1) * .4, 1.24 + (i / 3 | 0) * .38, -.75 + (i / 3 | 0) * -.04, [1, 1, .5], 6);
      both(s => limb(k, [[s * .5, 2.02, -.42, .05], [s * .46, 1.98, .1, .05], [s * .34, 1.5, .53, .05], [s * .5, 1.05, .34, .05], [s * .62, 1.0, -.4, .05]], belt, 14, 5)); k.box(.9, .09, .05, belt, 0, 1.42, .5); k.box(.13, .13, .05, '#c4c0b4', 0, 1.42, .54);
      blob(k, .12, [1, .8, .7], STUFF, .55, 1.86, .24, 0, 0, 0, .8, 9);
    });
    part(HEAD, k => { blob(k, .2, [1.05, .95, .95], hide, 0, 1.84, .5); blob(k, .15, [1.4, .4, .7], hide, 0, 1.93, .62, .3, 0, 0, .1, 9); both(s => k.torus(.05, .015, '#c9a23a', s * .21, 1.8, .5, 0, PI / 2, 0, 10)); });
    both(s => eye(HEAD, s * .07, 1.865, .675, .038, '#ff8d5a', [0, 0, 1], .4));
    part(JAW, k => { blob(k, .22, [1.2, .6, .95], hide, 0, 1.68, .55); both(s => { k.cyl(.012, .045, .16, TOOTH, s * .15, 1.8, .7, -.1, 0, s * -.15, 7); }); for (let i = -1; i < 2; i++) k.box(.05, .05, .03, TOOTH, i * .065, 1.77, .74); });
    both(s => {
      part(L(s, ARML, ARMR), k => { blob(k, .27, [1, 1, 1], hide, s * .74, 1.72, .02); limb(k, [[s * .74, 1.72, .02, .22], [s * .95, 1.42, .06, .19], [s * 1.02, 1.12, .1, .2]], hide); });
      part(L(s, HANDL, HANDR), k => { limb(k, [[s * 1.02, 1.12, .1, .2], [s * 1.06, .85, .16, .3], [s * 1.02, .52, .28, .27]], hide, 8, 10); k.torus(.27, .045, '#c4bda6', s * 1.04, .6, .25, PI / 2 - .3, 0, 0, 12); blob(k, .29, [1, .85, 1.05], hide, s * 1.0, .33, .36, 0, 0, 0, .12); for (let i = -1; i < 3; i++) blob(k, .1, [1, 1, 1.1], cloth('#a9534a', '#6b2c28'), s * 1.0 + (i - .5) * .14, .22, .58, 0, 0, 0, .1, 7); blob(k, .1, [1, 1.5, 1], hide, s * .74, .36, .46, 0, 0, s * -.4, .1, 7); });
      part(L(s, LEGL, LEGR), k => limb(k, [[s * .26, .78, 0, .2], [s * .3, .55, .02, .18], [s * .31, .38, .03, .16]], cloth('#3c4652', '#262d36')));
      part(L(s, FOOTL, FOOTR), k => { limb(k, [[s * .31, .38, .03, .16], [s * .32, .2, .02, .16], [s * .32, .1, .03, .17]], cloth('#3c4652', '#262d36')); blob(k, .19, [1, .6, 1.45], cloth('#5d4632', '#36281e'), s * .33, .09, .1, 0, s * .15, 0, .1); });
    });
  },
  // A cushion with one enormous eye and four plunger limbs.
  limpet(part, eye) {
    const skin = cloth('#2f8f8c', '#1b5560', { f: 6 }), pad = cloth('#f0b8a0', '#c47a6c'), quilt = p => (Math.abs(Math.sin(Math.atan2(p.x, p.z) * 4)) < .16 ? _d.set('#175058') : skin(p));
    part(CHEST, k => { blob(k, .36, [1, .62, 1], quilt, 0, .34, -.02, 0, 0, 0, .1, 18); k.torus(.33, .055, pad, 0, .25, -.02, PI / 2, 0, 0, 20); k.cyl(.05, .06, .05, '#d9b13c', 0, .565, -.1, 0, 0, 0, 10); });
    part(EXTRA, k => { for (let i = 0; i < 5; i++) k.torus(.024, .008, '#d8d2c0', 0, .6 + i * .036, -.1 - i * i * .006, 0, i * 1.4, 0, 8); k.cyl(.05, .035, .06, '#e9e2cf', 0, .8, -.21, .6, 0, 0, 10); });
    part(HEAD, k => { k.add(new T.SphereGeometry(.185, 14, 6, 0, TAU, 0, PI * .42), skin, 0, .47, .17, .15); });
    eye(HEAD, 0, .47, .19, .165, '#f7f0c8', [0, .12, 1], .5);
    part(JAW, k => { blob(k, .13, [1.3, .4, .8], skin, 0, .245, .3, 0, 0, 0, .1, 9); both(s => k.box(.05, .055, .03, TOOTH, s * .04, .285, .395)); });
    both(s => { for (const [up, lo, d] of [[L(s, ARML, ARMR), L(s, HANDL, HANDR), 1], [L(s, LEGL, LEGR), L(s, FOOTL, FOOTR), -1]]) {
      part(up, k => limb(k, [[s * .24, .32, d * .2, .085], [s * .4, .44, d * .34, .07], [s * .54, .48, d * .46, .065]], skin, 7));
      part(lo, k => { limb(k, [[s * .54, .48, d * .46, .062], [s * .7, .32, d * .58, .05], [s * .76, .08, d * .63, .055]], skin, 7); k.cyl(.075, .15, .07, pad, s * .76, .035, d * .63, 0, 0, 0, 12); k.torus(.145, .018, '#a85a52', s * .76, .012, d * .63, PI / 2, 0, 0, 12); });
    } });
  },
  // A stilt-legged coat with a nose, and a burlap sack bigger than itself.
  pilfer(part, eye) {
    const coat = cloth('#5a3a63', '#33213d'), skin = cloth('#b9a78e', '#8a7460'), scarf = cloth('#a9cf4a', '#7da035', { stripe: '#f0ecd2', n: 70, k: .4 }), jute = cloth('#b08a55', '#7a5a34', { f: 9 });
    part(HIPS, k => { blob(k, .16, [1.1, .9, .9], coat, 0, 1.03, 0); both(s => limb(k, [[s * .07, 1.05, -.1, .08], [s * .1, .82, -.17, .06], [s * .1, .62, -.2, .02]], coat, 6, 6)); });
    part(CHEST, k => { blob(k, .2, [1, 1.45, .8], coat, 0, 1.3, 0); for (let i = 0; i < 3; i++) k.ball(.02, '#d9b13c', 0, 1.42 - i * .12, .165, 1, 6); k.add(new T.TorusGeometry(.11, .06, 7, 14), scarf, 0, 1.58, .02, PI / 2 + .2); limb(k, [[.06, 1.56, .12, .05], [.09, 1.4, .19, .045], [.08, 1.22, .2, .05]], scarf, 8, 5); both(s => limb(k, [[s * .15, 1.52, .06, .022], [s * .16, 1.3, .16, .022], [s * .14, 1.12, -.1, .022]], '#4b3826', 8, 5)); });
    part(EXTRA, k => { blob(k, .42, [1.05, 1.2, .95], jute, 0, 1.56, -.46, .15, 0, 0, .35, 16); limb(k, [[0, 1.98, -.5, .14], [0, 2.1, -.5, .06], [.02, 2.22, -.52, .13]], jute, 8, 9); k.torus(.075, .022, '#6b2f2a', 0, 2.1, -.5, PI / 2, 0, 0, 12); limb(k, [[.06, 2.15, -.52, .012], [.16, 2.42, -.6, .012]], '#c9c4b6', 3, 5); k.ball(.055, '#c9c4b6', .18, 2.46, -.61, [1, 1.3, .4], 8); k.box(.2, .2, .02, '#8a4a3a', .2, 1.5, -.07, 0, .5, .2); k.box(.14, .16, .02, '#5d7a5a', -.34, 1.7, -.2, 0, -.9, .1); });
    part(HEAD, k => { limb(k, [[0, 1.56, .03, .05], [0, 1.68, .07, .05]], skin, 3, 7); blob(k, .15, [.9, 1.15, 1], skin, 0, 1.79, .1); limb(k, [[0, 1.79, .2, .055], [0, 1.79, .36, .045], [0, 1.7, .52, .04], [0, 1.6, .56, .026]], cloth('#c98672', '#9a5d4f'), 9, 8); k.add(new T.SphereGeometry(.165, 12, 6, 0, TAU, 0, PI * .45), cloth('#3d2a22'), 0, 1.83, .08, -.1); both(s => limb(k, [[s * .15, 1.86, .06, .05], [s * .18, 1.74, .06, .045], [s * .17, 1.64, .07, .03]], cloth('#3d2a22'), 5, 6)); });
    both(s => { eye(HEAD, s * .068, 1.83, .215, .052, '#bff0ff', [s * -.2, 0, 1], .35); part(HEAD, k => k.torus(.058, .017, '#8a6a2a', s * .07, 1.83, .235, 0, s * .15, 0, 12), 0, .6); });
    part(JAW, k => { blob(k, .09, [1.1, .5, .9], skin, 0, 1.67, .14, 0, 0, 0, .1, 8); k.box(.03, .035, .02, '#e3b23a', .03, 1.71, .215); });
    both(s => {
      part(L(s, ARML, ARMR), k => limb(k, [[s * .17, 1.48, 0, .075], [s * .3, 1.28, -.03, .055], [s * .34, 1.1, -.02, .06]], coat));
      part(L(s, HANDL, HANDR), k => { limb(k, [[s * .34, 1.1, -.02, .055], [s * .35, .9, .06, .04], [s * .34, .76, .14, .035]], coat); blob(k, .08, [.8, 1, .55], skin, s * .34, .7, .16, 0, 0, 0, .1, 8); for (let i = -1; i < 3; i++) limb(k, [[s * .34 + (i - .5) * .04, .66, .17, .02], [s * .34 + (i - .5) * .065, .54, .2, .017], [s * .34 + (i - .5) * .06, .44, .26, .012]], skin, 4, 5); });
      part(L(s, LEGL, LEGR), k => limb(k, [[s * .08, 1.02, 0, .075], [s * .12, .78, .04, .05], [s * .13, .54, .05, .05]], cloth('#2f3a3a', '#1c2424')));
      part(L(s, FOOTL, FOOTR), k => { limb(k, [[s * .13, .54, .05, .045], [s * .13, .3, .01, .035], [s * .13, .08, 0, .04]], cloth('#2f3a3a', '#1c2424')); limb(k, [[s * .13, .05, -.05, .05], [s * .14, .045, .1, .05], [s * .15, .06, .25, .025], [s * .15, .14, .3, .012]], cloth('#7a3d2a'), 8, 7); });
    });
  },
  // A bean in striped pyjamas with shovel paws, a nightcap and eyes that never open. Asleep it is a mound, a pipe and ten toes.
  napper(part) {
    const skin = cloth('#d59a7c', '#a56a55'), pj = cloth('#e9e4d2', '#bdb49a', { stripe: '#3f86b8', n: 48, k: .35 }), cap = cloth('#e9e4d2', '#bdb49a', { stripe: '#c8453c', n: 40, k: .35 }), sand = cloth('#c29a63', '#a17c4c', { f: 3 });
    part(HIPS, k => blob(k, .32, [1.08, .85, .95], pj, 0, .58, 0));
    part(CHEST, k => { blob(k, .37, [1.05, 1.1, .92], pj, 0, .88, 0); for (let i = 0; i < 3; i++) k.cyl(.035, .035, .02, '#d9b13c', 0, 1.06 - i * .15, .325 + (i === 1 ? .015 : 0), PI / 2, 0, 0, 9); k.box(.16, .14, .02, '#3f86b8', .17, .96, .315, 0, .45, 0); });
    part(HEAD, k => { blob(k, .27, [1.12, .88, 1], skin, 0, 1.28, .08, 0, 0, 0, .12, 14); k.ball(.075, '#e8677a', 0, 1.27, .36, [1.2, .9, .8], 9); both(s => { limb(k, [[s * .07, 1.36, .325, .014], [s * .12, 1.33, .335, .016], [s * .18, 1.355, .285, .014]], INK, 5, 5); blob(k, .055, [1, .7, .6], cloth('#b87a86'), s * .13, 1.295, .305, 0, 0, 0, 0, 7); blob(k, .07, [.5, 1, .8], skin, s * .3, 1.28, .05, 0, 0, 0, .1, 7); for (let i = 0; i < 2; i++) limb(k, [[s * .06, 1.24, .37, .006], [s * .22, 1.24 - i * .05, .4, .004]], INK, 2, 4); }); });
    part(JAW, k => { blob(k, .17, [1.15, .5, .95], skin, 0, 1.12, .16, 0, 0, 0, .1); k.box(.055, .06, .03, TOOTH, .035, 1.18, .305); k.box(.055, .06, .03, TOOTH, -.03, 1.175, .305); });
    part(EXTRA, k => { k.add(new T.TorusGeometry(.225, .05, 7, 16), STUFF, 0, 1.44, .04, PI / 2 - .12); limb(k, [[0, 1.44, .04, .22], [.03, 1.62, 0, .17], [.16, 1.76, -.06, .09], [.32, 1.66, -.12, .05], [.36, 1.5, -.14, .03]], cap, 14, 10); blob(k, .075, [1, 1, 1], STUFF, .37, 1.44, -.14, 0, 0, 0, .5, 9); });
    both(s => {
      part(L(s, ARML, ARMR), k => limb(k, [[s * .33, 1.05, .02, .13], [s * .46, .9, .06, .11], [s * .52, .76, .1, .12]], pj));
      part(L(s, HANDL, HANDR), k => { limb(k, [[s * .52, .76, .1, .09], [s * .53, .64, .16, .08]], skin, 4); blob(k, .19, [1.1, 1.15, .38], skin, s * .53, .5, .22, -.2, 0, 0, .08); for (let i = 0; i < 4; i++) k.add(new T.ConeGeometry(.036, .17, 6), TOOTH, s * .53 + (i - 1.5) * .092, .29 + Math.abs(i - 1.5) * .025, .25, PI - .1, 0, 0); });
      part(L(s, LEGL, LEGR), k => limb(k, [[s * .16, .52, 0, .16], [s * .18, .38, 0, .14], [s * .18, .26, 0, .14]], pj, 5));
      part(L(s, FOOTL, FOOTR), k => { limb(k, [[s * .18, .26, 0, .13], [s * .18, .12, 0, .15]], pj, 4); if (s > 0) { blob(k, .12, [1, .5, 1.5], cloth('#c8453c'), s * .19, .06, .1, 0, 0, 0, .1, 9); k.ball(.05, STUFF, s * .19, .13, .2, 1, 7); } else { blob(k, .11, [1, .5, 1.4], skin, s * .19, .055, .08, 0, 0, 0, .1, 9); for (let i = -2; i < 3; i++) k.ball(.032, skin, s * .19 + i * .045, .06, .23 - Math.abs(i) * .012, 1, 6); } });
    });
    part(ALT, k => { blob(k, 1, [.95, .3, 1.15], sand, 0, .02, 0, 0, 0, 0, .35, 16); limb(k, [[.05, .2, .62, .045], [.05, .62, .64, .045], [.05, .72, .74, .045], [.05, .7, .84, .05]], cloth('#e9e4d2', '#e9e4d2', { stripe: '#c8453c', n: 36 }), 12, 8); limb(k, [[-.15, .24, .4, .16], [-.22, .42, .34, .09], [-.42, .46, .28, .045], [-.5, .3, .26, .03]], cap, 10, 8); blob(k, .075, [1, 1, 1], STUFF, -.51, .25, .26, 0, 0, 0, .5, 8); both(s => { for (let i = 0; i < 5; i++) k.ball(.042 - i * .004, skin, s * (.12 + i * .075), .27 - i * .012, -.86 + i * .02, [1, 1.35, 1], 7); blob(k, .1, [1.8, .7, .6], skin, s * .26, .2, -.84, 0, 0, 0, .1, 8); }); });
  },
  // A small shy face behind a stack of slate plates. Rolled up it is a bowling ball with opinions.
  trundle(part, eye) {
    const slate = '#46566e', rim = '#a9bccb', belly = cloth('#e4d0a4', '#b9996a'), plate = p => { const n = fbm(p.x * 9 + 9, p.y * 9 + p.z * 5 + 9, 4, 3); return _c.set(slate).lerp(_d.set('#28344a'), smooth(.35, .7, n)); };
    const shell = (k, r, w, y, z, tilt) => { k.add(new T.SphereGeometry(r, 16, 5, 0, TAU, 0, PI * .36), plate, 0, y, z, tilt, 0, 0, [w, .62, 1]); k.torus(r * Math.sin(PI * .36), .025, rim, 0, y + Math.cos(tilt) * r * .62 * Math.cos(PI * .36), z + Math.sin(tilt) * r * .62 * Math.cos(PI * .36), PI / 2 + tilt, 0, 0, 18); };
    part(HIPS, k => { blob(k, .29, [1.05, .95, .95], belly, 0, .48, .02); shell(k, .36, 1.1, .42, -.06, -2.05); shell(k, .4, 1.1, .56, -.06, -1.7); });
    part(CHEST, k => { blob(k, .32, [1.08, 1, .9], belly, 0, .76, .04); for (let i = 0; i < 3; i++) k.add(new T.TorusGeometry(.2 - i * .02, .012, 5, 12, PI * .8), '#a5834f', 0, .8 - i * .1, .2, .3, 0, PI + .3); shell(k, .43, 1.1, .74, -.05, -1.35); shell(k, .42, 1.08, .9, 0, -.95); });
    part(HEAD, k => { blob(k, .19, [1, .95, 1.05], belly, 0, 1.06, .2); blob(k, .09, [1.1, .8, 1.2], cloth('#b77a5e'), 0, 1.0, .39, 0, 0, 0, .1, 8); shell(k, .29, 1.05, 1.03, .12, -.35); k.cyl(.0, .05, .16, rim, 0, 1.27, .1, -.35, 0, 0, 7); });
    eye(HEAD, .075, 1.08, .365, .045, '#d8f6c0', [.1, 0, 1], .5); eye(HEAD, -.075, 1.08, .365, .045, '#d8f6c0', [-.1, 0, 1], .5);
    part(JAW, k => { blob(k, .1, [1.1, .5, 1], belly, 0, .93, .3, 0, 0, 0, .1, 8); k.box(.04, .04, .02, TOOTH, 0, .965, .4); });
    both(s => {
      part(L(s, ARML, ARMR), k => limb(k, [[s * .28, .88, .1, .09], [s * .4, .78, .16, .075]], belly, 4)); part(L(s, HANDL, HANDR), k => { limb(k, [[s * .4, .78, .16, .07], [s * .44, .62, .25, .06]], belly, 4); for (let i = -1; i < 2; i++) k.add(new T.ConeGeometry(.024, .1, 5), slate, s * .44 + i * .045, .55, .29, PI - .4, 0, 0); });
      part(L(s, LEGL, LEGR), k => limb(k, [[s * .17, .38, .04, .13], [s * .19, .24, .05, .11]], belly, 4)); part(L(s, FOOTL, FOOTR), k => { limb(k, [[s * .19, .24, .05, .1], [s * .2, .09, .06, .1]], belly, 4); for (let i = -1; i < 2; i++) k.add(new T.ConeGeometry(.032, .12, 5), slate, s * .2 + i * .06, .045, .19, PI / 2, 0, 0); });
    });
    // the ball: raised bands around its middle, plus fingers and eyes in the seam
    part(ALT, k => { const g = new T.SphereGeometry(.5, 26, 18).rotateZ(PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { _p.fromBufferAttribute(p, i); const a = (Math.atan2(_p.y, _p.z) / TAU + 1) * 9 % 1, r = 1 + (a - .5) * .13 * clamp(1 - Math.abs(_p.x) * 1.5); p.setXYZ(i, _p.x * .96, _p.y * r, _p.z * r); } g.computeVertexNormals(); k.add(g, q => { const a = (Math.atan2(q.y, q.z) / TAU + 1) * 9 % 1; return a > .8 ? rim : Math.abs(q.x) > .42 ? '#b9996a' : plate(q); }, 0, .56, 0); both(s => { k.cyl(.07, .1, .06, rim, s * .47, .56, 0, 0, 0, s * PI / 2, 10); for (let i = 0; i < 3; i++) blob(k, .045, [1, .8, 1.4], belly, s * (.1 + i * .08), .86, .41, .8, 0, 0, 0, 6); }); });
    both(s => part(ALT, k => k.ball(.055, '#d8f6c0', s * .1, .62, .485, 1, 8), 1));
  },
};
if (LOOK) SCULPT.dawdler = (part, eye) => corpse(part, eye, { HIPS, CHEST, HEAD, JAW, ARML, HANDL, ARMR, HANDR, LEGL, FOOTL, LEGR, FOOTR }, TOON);
export const KINDS = Object.keys(SCULPT);

/* where joints turn, where armour sits: head and chest boxes are [centre], [size], [tilt]; feet are given for the left one */
export const RIG = {
  dawdler: { c: .87, pivot: [[0, .85, 0], [0, .95, 0], [0, 1.42, 0], [0, 1.4, .42], [.22, 1.37, 0], [.36, .95, .03], [-.22, 1.37, 0], [-.36, .95, .03], [.14, .84, 0], [.16, .42, .02], [-.14, .84, 0], [-.16, .42, .02], [0, 1.4, 0], [0, 0, 0]], head: [[0, 1.55, .46], [.47, .5, .47], [.1, 0, .08]], chest: [[0, 1.13, .01], [.66, .62, .62], [.04, 0, 0]], foot: [[.17, .15, .05], [.36, .36, .44]] },
  skitter: { c: .45, pivot: [[0, .5, -.1], [0, .5, 0], [0, .54, .36], [0, .5, .42], [.12, .5, .22], [.42, .93, .26], [-.12, .5, .22], [-.42, .93, .26], [.1, .46, -.34], [.4, 1, -.56], [-.1, .46, -.34], [-.4, 1, -.56], [0, .42, -.6], [0, 0, 0]], extra: HIPS, head: [[0, .6, .52], [.58, .32, .4], [.05, 0, -.05]], chest: [[0, .56, .1], [.44, .4, .5], [0, 0, 0]], foot: [[.5, .1, -.47], [.2, .24, .26]] },
  heaver: { c: 1.1, pivot: [[0, .78, 0], [0, .95, 0], [0, 1.78, .36], [0, 1.72, .4], [.74, 1.76, .02], [1.02, 1.12, .1], [-.74, 1.76, .02], [-1.02, 1.12, .1], [.26, .78, 0], [.31, .38, .03], [-.26, .78, 0], [-.31, .38, .03], [0, 1.4, -.4], [0, 0, 0]], head: [[0, 1.86, .54], [.52, .48, .48], [.06, 0, -.06]], chest: [[0, 1.42, .1], [1.32, .92, 1.02], [.08, 0, 0]], foot: [[.33, .16, .07], [.44, .38, .56]] },
  limpet: { c: .4, pivot: [[0, .3, 0], [0, .3, 0], [0, .42, .1], [0, .26, .2], [.24, .32, .2], [.54, .48, .46], [-.24, .32, .2], [-.54, .48, .46], [.24, .32, -.2], [.54, .48, -.46], [-.24, .32, -.2], [-.54, .48, -.46], [0, .57, -.1], [0, 0, 0]], head: [[0, .62, -.02], [.42, .4, .36], [-.25, 0, .1]], chest: [[0, .34, -.03], [.68, .3, .66], [0, 0, 0]], foot: [[.75, .1, -.62], [.22, .2, .24]] },
  pilfer: { c: .98, pivot: [[0, 1.02, 0], [0, 1.1, 0], [0, 1.58, .03], [0, 1.7, .08], [.17, 1.48, 0], [.34, 1.1, -.02], [-.17, 1.48, 0], [-.34, 1.1, -.02], [.08, 1.02, 0], [.13, .54, .05], [-.08, 1.02, 0], [-.13, .54, .05], [0, 1.5, -.12], [0, 0, 0]], head: [[0, 1.88, .1], [.38, .4, .38], [-.05, 0, .1]], chest: [[0, 1.31, .02], [.46, .5, .4], [0, 0, 0]], foot: [[.14, .12, .04], [.2, .3, .34]] },
  napper: { c: .78, pivot: [[0, .56, 0], [0, .66, 0], [0, 1.14, .02], [0, 1.16, .06], [.33, 1.05, .02], [.52, .76, .1], [-.33, 1.05, .02], [-.52, .76, .1], [.16, .52, 0], [.18, .26, 0], [-.16, .52, 0], [-.18, .26, 0], [0, 1.44, .04], [0, 0, 0]], extra: HEAD, head: [[0, 1.37, .07], [.62, .46, .56], [0, 0, .06]], chest: [[0, .88, 0], [.82, .62, .74], [0, 0, 0]], foot: [[.18, .13, .05], [.36, .3, .44]] },
  trundle: { c: .62, pivot: [[0, .46, 0], [0, .62, 0], [0, .98, .14], [0, .95, .22], [.28, .88, .1], [.4, .78, .16], [-.28, .88, .1], [-.4, .78, .16], [.17, .38, .04], [.19, .24, .05], [-.17, .38, .04], [-.19, .24, .05], [0, .8, 0], [0, .56, 0]], head: [[0, 1.14, .19], [.44, .4, .44], [0, 0, -.07]], chest: [[0, .72, .04], [.76, .5, .74], [0, 0, 0]], foot: [[.2, .1, .08], [.3, .24, .34]] },
};

if (LOOK) RIG.dawdler = CORPSE_RIG;
/* ---------- scrap armour: unit pieces, stretched over whoever wears them ---------- */
export const TIERS = ['', 'tin', 'sign', 'fridge', 'safe'];
const TIN = cloth('#5f8fa3', '#8a5a38', { f: 4, k: .8 }), CREAM = cloth('#ead9a8', '#b98a4e', { f: 5, k: .6 }), YEL = cloth('#f0b51e', '#b0781c', { f: 4, k: .5 }), WHITE = cloth('#eef0ea', '#c9cdc4', { f: 3, k: .5 }), STEEL = cloth('#33473f', '#1f2d29', { f: 4, k: .6 }), BRASS = '#d9a93f', CHROME = '#cfd3d2';
const rivets = (k, w, h, z, c, r = .022) => { for (const x of [-1, 1]) for (const y of [-1, 1]) k.ball(r, c, x * w, y * h, z, [1, 1, .6], 6); };
const PIECES = {
  // helmets: 1 x 1 x 1 around the head, open below, a slot to look through
  head: [null,
    k => { const w = .05; for (const s of [-1, 1]) k.box(w, .92, 1, TIN, s * .5, 0, 0); k.box(1, .92, w, TIN, 0, 0, -.5); k.box(1.04, .4, w, TIN, 0, .3, .5); k.box(1.04, .16, w, CREAM, 0, -.4, .5); k.box(1.04, .1, .06, '#b8382c', 0, .14, .505); k.box(1.06, .06, 1.06, CREAM, 0, .5, 0); k.box(1.1, .07, 1.1, TIN, .12, .72, -.06, -.12, .1, .34); k.cyl(.16, .16, .03, '#b8382c', -.04, .32, .53, PI / 2, 0, 0, 14); k.cyl(.1, .1, .04, CREAM, -.04, .32, .535, PI / 2, 0, 0, 14); },
    k => { const w = .045; for (const s of [-1, 1]) k.box(w, 1, 1, YEL, s * .5, 0, 0, 0, 0, s * .03); k.box(1, 1, w, YEL, 0, 0, -.5); k.box(1.06, .42, w, YEL, 0, .32, .51); k.box(.3, .36, w, YEL, -.38, -.1, .51); k.box(.3, .36, w, YEL, .38, -.1, .51); k.box(1.02, w, 1.02, YEL, 0, .52, 0); k.box(1.1, .06, .05, INK, 0, .1, .53); k.box(.3, .1, .03, INK, -.05, .33, .54, 0, 0, .5); k.box(.3, .1, .03, INK, .15, .33, .54, 0, 0, -.5); k.cyl(.05, .28, .62, '#ee6a22', 0, .84, 0, .08, 0, -.12, 14); k.cyl(.13, .195, .18, '#f2eee0', .012, .86, 0, .08, 0, -.12, 14); k.box(.7, .05, .7, '#d9591a', 0, .56, 0, 0, .3, 0); for (const s of [-1, 1]) k.ball(.04, CHROME, s * .4, .45, .53, 1, 6); },
    k => { const w = .1; for (const s of [-1, 1]) k.box(w, 1, 1, WHITE, s * .48, 0, 0); k.box(1, 1, w, WHITE, 0, 0, -.48); k.box(1.06, w, 1.06, WHITE, 0, .52, 0); k.box(1.02, .34, .1, WHITE, 0, .34, .5); k.box(1.02, .12, .1, WHITE, 0, -.42, .5); k.box(1.0, .04, .11, '#7fb7c9', 0, .16, .5); k.box(.09, .9, .92, WHITE, .72, 0, .74, 0, -.95, 0); k.box(.02, .74, .76, '#9ed3e2', .665, 0, .71, 0, -.95, 0); k.cyl(.03, .03, .4, CHROME, .98, 0, .98, 0, 0, 0, 8); k.box(.12, .1, .03, '#d6453a', -.26, .38, .565, 0, 0, .3); k.cyl(.055, .055, .03, '#3d8f5a', .1, .33, .565, PI / 2, 0, 0, 10); k.box(.3, .22, .22, '#dfe3da', 0, .67, -.2); for (let i = -2; i < 3; i++) k.box(.03, .2, .02, '#8d948e', i * .06, .67, -.085); },
    k => { const w = .09; for (const s of [-1, 1]) { k.box(w, 1, 1, STEEL, s * .5, 0, 0); k.cyl(.13, .13, .1, BRASS, s * .57, -.05, 0, 0, 0, PI / 2, 12); } k.box(1, 1, w, STEEL, 0, 0, -.5); k.box(1.1, .1, 1.1, STEEL, 0, .52, 0); k.box(1.08, .42, .1, STEEL, 0, .3, .52); k.box(1.08, .26, .1, STEEL, 0, -.34, .52); for (const s of [-1, 1]) for (const y of [-.44, .5]) for (const z of [-.5, .54]) k.box(.2, .18, .16, BRASS, s * .5, y, z); k.cyl(.17, .19, .07, BRASS, 0, .32, .59, PI / 2, 0, 0, 16); k.cyl(.12, .12, .05, INK, 0, .32, .63, PI / 2, 0, 0, 14); k.box(.03, .16, .03, '#f4ead0', .02, .35, .655, 0, 0, -.5); k.torus(.13, .035, BRASS, 0, .72, 0, 0, .3, 0, 14); k.box(.5, .05, .06, BRASS, 0, -.32, .59); }],
  // breastplates: 1 x 1 x 1 around the body, a front, a back and something holding them together
  chest: [null,
    k => { k.box(.82, .86, .1, TIN, 0, .02, .5, 0, 0, .05); k.box(.7, .5, .04, CREAM, 0, .06, .56, 0, 0, .05); k.cyl(.17, .17, .03, '#b8382c', .02, .08, .585, PI / 2, 0, 0, 14); k.cyl(.06, .06, .04, CREAM, .02, .08, .59, PI / 2, 0, 0, 8); k.box(.78, .8, .1, CREAM, 0, 0, -.5, 0, 0, -.06); for (const s of [-1, 1]) { k.box(.07, .05, 1.0, '#c9b28a', s * .28, .5, 0); k.box(.05, .06, .98, '#c9b28a', s * .5, -.1, 0); } },
    k => { k.cyl(.5, .5, .05, WHITE, 0, .02, .54, PI / 2, 0, 0, 20); k.torus(.45, .055, '#cf3a2b', 0, .02, .56, 0, 0, 0, 22); k.box(.1, .42, .04, INK, -.08, -.04, .575); k.box(.3, .1, .04, INK, .04, .17, .575); k.add(new T.ConeGeometry(.12, .18, 3), INK, .24, .17, .575, 0, 0, -PI / 2, [1, 1, .25]); k.box(.8, .8, .05, YEL, 0, 0, -.52, 0, 0, PI / 4); k.box(.4, .1, .06, INK, 0, 0, -.54); for (const s of [-1, 1]) { k.box(.09, .06, 1.06, CHROME, s * .3, .44, 0); k.box(.06, .09, 1.02, CHROME, s * .52, -.05, 0); k.ball(.035, CHROME, s * .12, .42, .58, 1, 6); } },
    k => { k.box(1.02, 1.1, .16, WHITE, 0, 0, .54); k.box(1.03, .025, .17, '#8d948e', 0, .22, .54); k.cyl(.03, .03, .42, CHROME, -.4, -.08, .68, 0, 0, 0, 8); for (const y of [-.28, .12]) k.box(.05, .05, .09, CHROME, -.4, y, .65); k.cyl(.03, .03, .16, CHROME, -.4, .38, .68, 0, 0, 0, 8); k.box(.13, .11, .03, '#d6453a', .1, .4, .635, 0, 0, .2); k.cyl(.06, .06, .03, '#e8b52c', .32, .1, .635, PI / 2, 0, 0, 10); k.box(.2, .26, .015, '#efe0a8', .12, -.12, .63, 0, 0, -.1); k.box(.12, .02, .02, '#4c6a92', .12, -.06, .64, 0, 0, -.1); k.box(.1, .02, .02, '#4c6a92', .12, -.12, .64, 0, 0, -.1); k.box(.96, 1.0, .1, '#3a4040', 0, 0, -.54); for (let i = -4; i < 5; i++) k.box(.92, .03, .05, '#1f2323', 0, i * .1, -.6); for (const s of [-1, 1]) { k.box(.12, .08, 1.1, WHITE, s * .34, .52, 0); k.box(.06, .5, .96, WHITE, s * .53, -.12, 0); } },
    k => { k.box(1.08, 1.06, .16, STEEL, 0, 0, .54); k.box(1.04, 1.02, .14, STEEL, 0, 0, -.54); k.cyl(.36, .38, .08, BRASS, 0, .02, .64, PI / 2, 0, 0, 24); k.cyl(.3, .3, .06, STEEL, 0, .02, .68, PI / 2, 0, 0, 24); k.torus(.19, .028, CHROME, 0, .02, .76, 0, 0, 0, 18); for (let i = 0; i < 3; i++) k.cyl(.018, .018, .46, CHROME, 0, .02, .76, 0, 0, i * PI / 3 + .2, 6); k.ball(.055, BRASS, 0, .02, .77, 1, 8); rivets(k, .46, .45, .63, BRASS, .04); for (const s of [-1, 1]) { k.box(.2, .12, 1.12, STEEL, s * .4, .52, 0); k.box(.08, .6, 1, STEEL, s * .54, -.12, 0); k.box(.24, .06, .3, BRASS, s * .42, .6, 0); k.box(.06, .16, .2, BRASS, s * .58, .1, 0); } }],
  // one boot, 1 x 1 x 1 around ankle and foot
  foot: [null,
    k => { k.box(.9, .44, 1, TIN, 0, -.26, 0); k.box(.92, .1, 1.02, '#b8382c', 0, -.24, 0); k.box(.86, .04, .5, CREAM, 0, .2, .42, -.75); k.cyl(.07, .07, .9, CREAM, 0, .36, .6, 0, 0, PI / 2, 8); },
    k => { k.cyl(.3, .56, .95, '#ee6a22', 0, .04, -.08, 0, 0, 0, 14); k.cyl(.375, .455, .28, '#f2eee0', 0, .08, -.08, 0, 0, 0, 14); k.box(1.1, .12, 1.15, '#d9591a', 0, -.44, 0); },
    k => { k.box(.96, .7, 1.05, WHITE, 0, -.14, 0); k.box(.8, .1, .06, CHROME, 0, 0, .56); k.box(.86, .3, .03, '#9ed3e2', 0, -.28, .53); k.box(1.04, .08, 1.1, WHITE, 0, .22, 0); },
    k => { k.box(1, .74, 1.08, STEEL, 0, -.12, 0); for (const y of [-.42, .2]) k.box(1.06, .1, 1.14, BRASS, 0, y, 0); k.cyl(.12, .12, .06, BRASS, 0, -.1, .56, PI / 2, 0, 0, 12); k.box(.03, .1, .03, INK, 0, -.1, .6); }],
};
const shineOf = [0, .35, .3, .6, .95];

/* ---------- materials ---------- */
const uBones = { value: null }, uNight = { value: 0 };
const HEAD_GLSL = `attribute float bone; attribute float row; uniform highp sampler2D uBones;
mat4 boneOf() { int x = int(bone + .5) * 3, y = int(row + .5); return transpose(mat4(texelFetch(uBones, ivec2(x, y), 0), texelFetch(uBones, ivec2(x + 1, y), 0), texelFetch(uBones, ivec2(x + 2, y), 0), vec4(0., 0., 0., 1.))); }\n`;
const LIT = s => { s.uniforms.uNight = uNight; s.fragmentShader = 'varying float vLum; varying float vShine; uniform float uNight;\n' + s.fragmentShader.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .28, vShine);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vShine * .35;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += vColor.rgb * vLum * mix(.35, 1.9, uNight);'); };
function herdMaterial() {
  const m = new T.MeshStandardMaterial({ vertexColors: true, roughness: .93, metalness: 0 });
  m.onBeforeCompile = s => { s.uniforms.uBones = uBones; LIT(s); s.vertexShader = HEAD_GLSL + 'attribute vec3 tint; attribute float lum; attribute float shine; varying float vLum; varying float vShine;\n' + s.vertexShader.replace('#include <beginnormal_vertex>', 'mat4 bm = boneOf(); vLum = lum; vShine = shine; vec3 objectNormal = mat3(bm) * normal;').replace('#include <begin_vertex>', 'vec3 transformed = (bm * vec4(position, 1.)).xyz;').replace('#include <color_vertex>', '#include <color_vertex>\n vColor.rgb *= mix(tint, vec3(1.), lum);'); };
  const was = m.onBeforeCompile; m.onBeforeCompile = s => { was(s); dressHerd(s); }; m.customProgramCacheKey = () => 'sag'; return m;
}
function shadowMaterial(Mat, key) { const m = new Mat(); m.onBeforeCompile = s => { s.uniforms.uBones = uBones; s.vertexShader = HEAD_GLSL + s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = (boneOf() * vec4(position, 1.)).xyz;'); }; m.customProgramCacheKey = () => key; return m; }
const scrapMat = new T.MeshStandardMaterial({ vertexColors: true, roughness: .8 });
scrapMat.onBeforeCompile = s => { LIT(s); s.vertexShader = 'attribute float shine; varying float vLum; varying float vShine;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vLum = 0.; vShine = shine;'); }; scrapMat.customProgramCacheKey = () => 'sagscrap';
const pieceGeo = {};
function piece(slot, tier) { const id = slot + tier; if (!pieceGeo[id]) { const k = kit(); PIECES[slot][tier](k); const g = pieceGeo[id] = k.geo(); g.setAttribute('shine', new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(shineOf[tier]), 1)); } return pieceGeo[id]; }
// a knocked-off piece lying around; a pair of boots stays a pair
export const SCRAP = { head: [.48, .46, .46], chest: [.66, .6, .6], foot: [.34, .34, .42] };
export function scrapMesh(slot, tier) { const g = new T.Group(); for (const s of slot === 'foot' ? [1, -1] : [0]) { const m = new T.Mesh(piece(slot, tier), scrapMat); m.scale.set(...SCRAP[slot]); m.position.x = s * .2; m.castShadow = m.receiveShadow = true; g.add(m); } return g; }

/* ---------- the herd: everything alive in a handful of draw calls ---------- */
const M = Array.from({ length: BONES }, () => new T.Matrix4()), _m = new T.Matrix4(), _r = new T.Matrix4(), _e = new T.Euler(), _q = new T.Quaternion(), _s = new T.Vector3(), white = new T.Color(1, 1, 1);
export class Herd {
  constructor(scene) {
    this.data = new Float32Array(BONES * 3 * ROWS * 4); this.tex = new T.DataTexture(this.data, BONES * 3, ROWS, T.RGBAFormat, T.FloatType); uBones.value = this.tex; this.kinds = {}; this.scrap = {}; this.fit = {}; const mat = herdMaterial(), depth = shadowMaterial(T.MeshDepthMaterial, 'sagdepth'), dist = shadowMaterial(T.MeshDistanceMaterial, 'sagdist');
    for (const k of KINDS) {
      const src = creature(SCULPT[k]), g = new T.InstancedBufferGeometry(); for (const n in src.attributes) g.setAttribute(n, src.attributes[n]); const row = new T.InstancedBufferAttribute(new Float32Array(ROWS), 1).setUsage(T.DynamicDrawUsage), tint = new T.InstancedBufferAttribute(new Float32Array(ROWS * 3), 3).setUsage(T.DynamicDrawUsage); g.setAttribute('row', row); g.setAttribute('tint', tint); g.instanceCount = 0;
      const mesh = new T.Mesh(g, mat); mesh.customDepthMaterial = depth; mesh.customDistanceMaterial = dist; mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.visible = false; mesh.raycast = () => {}; scene.add(mesh); this.kinds[k] = { mesh, g, row, tint, n: 0, tris: src.attributes.position.count / 3 };
      const R = RIG[k], f = this.fit[k] = {}; for (const slot of ['head', 'chest']) { const [at, dim, tilt] = R[slot]; f[slot] = new T.Matrix4().compose(new T.Vector3(...at), new T.Quaternion().setFromEuler(new T.Euler(...tilt)), new T.Vector3(...dim)); } const [at, dim] = R.foot; f.footL = new T.Matrix4().compose(new T.Vector3(...at), new T.Quaternion(), new T.Vector3(...dim)); f.footR = new T.Matrix4().compose(new T.Vector3(-at[0], at[1], at[2]), new T.Quaternion(), new T.Vector3(...dim));
    }
    for (const slot of ['head', 'chest', 'foot']) for (let t = 1; t < 5; t++) { const im = new T.InstancedMesh(piece(slot, t), scrapMat, ROWS * (slot === 'foot' ? 2 : 1)); im.instanceMatrix.setUsage(T.DynamicDrawUsage); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; im.visible = false; im.raycast = () => {}; scene.add(im); this.scrap[slot + t] = im; }
  }
  begin(night) { uNight.value = night; for (const k in this.kinds) this.kinds[k].n = 0; for (const k in this.scrap) this.scrap[k].count = 0; }
  // root: where the feet are and how it is turned; pose: BONES x 7 numbers (rotation, offset, scale); worn: { head, chest, foot } tiers
  add(kind, row, root, pose, worn, tint = white) {
    const K = this.kinds[kind], R = RIG[kind], d = this.data; let o = row * BONES * 12;
    for (let b = 0; b < BONES; b++) {
      const i = b * 7, p = R.pivot[b], s = pose[i + 6], par = b === EXTRA ? R.extra ?? CHEST : PARENT[b]; _r.makeRotationFromEuler(_e.set(pose[i], pose[i + 1], pose[i + 2])); const e = _r.elements; for (let j = 0; j < 11; j++) e[j] *= s;
      e[12] = p[0] + pose[i + 3] - (e[0] * p[0] + e[4] * p[1] + e[8] * p[2]); e[13] = p[1] + pose[i + 4] - (e[1] * p[0] + e[5] * p[1] + e[9] * p[2]); e[14] = p[2] + pose[i + 5] - (e[2] * p[0] + e[6] * p[1] + e[10] * p[2]);
      const m = M[b].multiplyMatrices(par < 0 ? root : M[par], _r).elements; d[o++] = m[0]; d[o++] = m[4]; d[o++] = m[8]; d[o++] = m[12]; d[o++] = m[1]; d[o++] = m[5]; d[o++] = m[9]; d[o++] = m[13]; d[o++] = m[2]; d[o++] = m[6]; d[o++] = m[10]; d[o++] = m[14];
    }
    K.row.array[K.n] = row; tint.toArray(K.tint.array, K.n * 3); K.n++;
    if (worn) { const f = this.fit[kind]; if (worn.head) this.put('head', worn.head, HEAD, f.head); if (worn.chest) this.put('chest', worn.chest, CHEST, f.chest); if (worn.foot) { this.put('foot', worn.foot, FOOTL, f.footL); this.put('foot', worn.foot, FOOTR, f.footR); } }
  }
  put(slot, tier, bone, fit) { const im = this.scrap[slot + tier]; im.setMatrixAt(im.count++, _m.multiplyMatrices(M[bone], fit)); }
  end() {
    let any = false; for (const k in this.kinds) { const K = this.kinds[k]; K.g.instanceCount = K.n; K.mesh.visible = K.n > 0; if (K.n) { any = true; K.row.needsUpdate = K.tint.needsUpdate = true; } } if (any) this.tex.needsUpdate = true;
    for (const k in this.scrap) { const im = this.scrap[k]; im.visible = im.count > 0; if (im.count) im.instanceMatrix.needsUpdate = true; }
  }
}

/* ---------- fluff, dust, bolts and goo: what comes out instead of anything unpleasant ---------- */
const MAXP = 260;
export class Fluff {
  constructor(scene) { this.m = new T.InstancedMesh(new T.IcosahedronGeometry(1, 0), new T.MeshStandardMaterial({ roughness: 1, flatShading: true }), MAXP); this.m.frustumCulled = false; this.m.count = 0; this.m.visible = false; this.m.raycast = () => {}; this.m.setColorAt(0, white); this.m.instanceColor.setUsage(T.DynamicDrawUsage); this.m.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(this.m); this.list = Array.from({ length: MAXP }, () => ({ p: new T.Vector3(), v: new T.Vector3(), c: new T.Color(), t: 9, life: 1, r: .1, g: 0, s: 0, grow: 0, y: 0 })); this.i = 0; }
  puff(p, kind, n, v, floor = -1e9) {
    const [c, r, g, life, sp, grow] = { dust: ['#cdb08a', .075, -.2, 1.0, 1.5, 1.5], stuffing: ['#f3e8d0', .055, 2.2, 1.7, 2.4, 0], bolt: ['#9a948a', .022, 9.8, 1.4, 3.2, 0], goo: ['#9fcf4e', .045, 9.8, 1.0, 2.6, 0], sand: ['#c29a63', .09, 7, 1.0, 3.6, .3] }[kind];
    for (let i = 0; i < n; i++) { const o = this.list[this.i = (this.i + 1) % MAXP]; o.p.copy(p); o.p.x += (Math.random() - .5) * .3; o.p.y += (Math.random() - .3) * .3; o.p.z += (Math.random() - .5) * .3; o.v.set((Math.random() - .5) * 2 * sp, Math.random() * sp, (Math.random() - .5) * 2 * sp); if (v) o.v.addScaledVector(v, .35 + Math.random() * .4); o.c.set(c).multiplyScalar(.8 + Math.random() * .35); o.t = 0; o.life = life * (.7 + Math.random() * .6); o.r = r * (.6 + Math.random() * .9); o.g = g; o.grow = grow; o.s = Math.random() * 9; o.y = floor; }
    this.busy = true;
  }
  frame(dt, wind) {
    if (!this.busy) return; let n = 0; for (const o of this.list) { if (o.t >= o.life) continue; o.t += dt; const k = o.t / o.life; if (k >= 1) continue; o.v.y -= o.g * dt; const f = Math.exp(-dt * (o.g < 5 ? 2.4 : .3)); o.v.multiplyScalar(f); if (o.g < 5 && wind) { o.v.x += wind.x * dt * .5; o.v.z += wind.z * dt * .5; } o.p.addScaledVector(o.v, dt); if (o.p.y < o.y + o.r && o.g > 1) { o.p.y = o.y + o.r; o.v.multiplyScalar(.5); o.v.y = Math.abs(o.v.y) * .4; } const r = o.r * (1 + o.grow * k) * (k > .55 ? 1 - (k - .55) / .45 : 1); this.m.setMatrixAt(n, _m.compose(o.p, _q.setFromEuler(_e.set(o.s + o.t * 3, o.s * 2 + o.t * 2, 0)), _s.setScalar(Math.max(.001, r)))); this.m.setColorAt(n++, o.c); }
    this.m.count = n; this.m.visible = n > 0; this.busy = n > 0; if (n) { this.m.instanceMatrix.needsUpdate = true; this.m.instanceColor.needsUpdate = true; }
  }
  shift(dx, dz) { for (const o of this.list) { o.p.x -= dx; o.p.z -= dz; } }
}

/* ---------- poses ----------
   pose(a) writes BONES x 7 target numbers into P. a: { kind, mode, t, ph, go, run, id, what, proud }: seconds in this mode, stride phase, 0..1 walking, 0..1 hurry */
export const P = new Float32Array(BONES * 7);
const r = (b, x = 0, y = 0, z = 0) => { const i = b * 7; P[i] = x; P[i + 1] = y; P[i + 2] = z; }, more = (b, x = 0, y = 0, z = 0) => { const i = b * 7; P[i] += x; P[i + 1] += y; P[i + 2] += z; }, off = (b, x = 0, y = 0, z = 0) => { const i = b * 7; P[i + 3] = x; P[i + 4] = y; P[i + 5] = z; }, size = (b, s) => { P[b * 7 + 6] = s; };
const arms = (x, z = 0, hx = 0) => { r(ARML, x, 0, z); r(ARMR, x, 0, -z); r(HANDL, hx); r(HANDR, hx); };
export const rest = () => { P.fill(0); for (let b = 0; b < BONES; b++) P[b * 7 + 6] = 1; size(ALT, 0); };
const sin = Math.sin, cos = Math.cos, up = v => Math.max(0, v);
const GAIT = {
  dawdler(a) { const p = a.ph, g = a.go, h = a.run, s = sin(p); off(HIPS, s * .03 * g, -.03 - Math.abs(cos(p)) * .04 * g); r(HIPS, 0, s * .12 * g, s * .06 * g); r(CHEST, .16 + h * .12 + sin(a.t * 1.3) * .03, s * -.2 * g, s * -.1 * g); r(HEAD, .1 - h * .25 + sin(p * 2) * .06 * g, sin(a.t * .7 + a.id) * .25 * (1 - h), sin(a.t * .9 + a.id) * .16); r(JAW, .12 + .1 * sin(a.t * 1.9)); r(LEGL, -s * .5 * g); r(LEGR, s * .5 * g); r(FOOTL, up(cos(p)) * .75 * g); r(FOOTR, up(-cos(p)) * .75 * g); r(ARML, s * .3 * g - h * 1.25, 0, .08); r(ARMR, -s * .3 * g - h * 1.05, 0, -.08); r(HANDL, -.25 - h * .1 + sin(p * 1.3) * .2 * h); r(HANDR, -.2 - h * .3 + cos(p * 1.3) * .2 * h); },
  skitter(a) { const p = a.ph, g = a.go, j = sin(a.t * 9 + a.id) * .04; off(HIPS, 0, (sin(p * 2) * .07) * g - (1 - g) * .1); r(HIPS, sin(p) * .14 * g + .05 * (1 - g)); r(CHEST, sin(p + 1) * .16 * g - .06); r(HEAD, -.1 - sin(p) * .15 * g, sin(a.t * 2.1 + a.id) * .4 * (1 - g), j * 3); r(JAW, .15 + up(sin(a.t * 5)) * .25); r(EXTRA, sin(a.t * 8) * .3, sin(a.t * 6) * .4); const F = (b, c, q, m) => { r(b, -sin(q) * .55 * g, sin(q) * .2 * g * m, m * cos(q) * .1 * g); r(c, sin(q + .9) * .45 * g, 0, m * (.06 - (1 - g) * .1)); }; F(ARML, HANDL, p, 1); F(ARMR, HANDR, p + .7, -1); F(LEGL, FOOTL, p + 2.6, 1); F(LEGR, FOOTR, p + 3.3, -1); },
  heaver(a) { const p = a.ph, g = a.go, s = sin(p); off(HIPS, s * .06 * g, -Math.abs(cos(p)) * .06 * g + sin(a.t * 1.6) * .012); r(HIPS, 0, s * .1 * g, s * .07 * g); r(CHEST, .14 + a.run * .22 + sin(a.t * 1.6) * .02, s * -.22 * g, s * -.08 * g); r(HEAD, -.1 - a.run * .15, s * .2 * g); r(JAW, .06 + up(sin(a.t * 1.6)) * .1); r(LEGL, -s * .5 * g); r(LEGR, s * .5 * g); r(FOOTL, up(cos(p)) * .6 * g); r(FOOTR, up(-cos(p)) * .6 * g); r(ARML, s * .5 * g - .1 - a.run * .2, 0, .05); r(ARMR, -s * .5 * g - .1 - a.run * .2, 0, -.05); r(HANDL, -.2); r(HANDR, -.2); },
  limpet(a) { const p = a.ph, g = a.go; off(HIPS, 0, sin(p * 2) * .05 * g + sin(a.t * 2) * .012); r(HIPS, sin(p * 2) * .06 * g, 0, sin(p) * .1 * g); r(HEAD, sin(a.t * .8) * .06, sin(a.t * 1.1 + a.id) * .4 * (1 - a.run)); r(JAW, .1 + .1 * sin(a.t * 3)); r(EXTRA, sin(p) * .4 * g, 0, cos(p) * .4 * g); const F = (b, c, q, m) => { r(b, -cos(q) * .3 * g, -sin(q) * .5 * g * m, m * up(cos(q)) * .4 * g); r(c, 0, 0, m * up(cos(q)) * .25 * g); }; F(ARML, HANDL, p, 1); F(ARMR, HANDR, p + PI, -1); F(LEGL, FOOTL, p + PI, 1); F(LEGR, FOOTR, p, -1); },
  pilfer(a) { const p = a.ph, g = a.go, s = sin(p), c = cos(p); off(HIPS, 0, Math.abs(c) * .07 * g - .05); r(HIPS, .1); r(CHEST, .22 - a.run * .1, s * .12 * g); r(HEAD, -.15, sin(a.t * 3.1 + a.id) * .5 * (1 - g * .6)); r(JAW, .08); r(EXTRA, s * .08 * g, 0, c * .1 * g); r(LEGL, -s * .75 * g - .15 * g); r(LEGR, s * .75 * g - .15 * g); r(FOOTL, up(c) * 1.3 * g); r(FOOTR, up(-c) * 1.3 * g); arms(-.75 + s * .1 * g, .25, -1.5); more(HANDL, sin(a.t * 7) * .15); more(HANDR, cos(a.t * 7) * .15); },
  napper(a) { const p = a.ph, g = a.go, s = sin(p); off(HIPS, s * .05 * g, Math.abs(cos(p)) * .07 * g); r(HIPS, 0, s * .16 * g, s * .12 * g); r(CHEST, .1 + a.run * .16, 0, s * -.1 * g); r(HEAD, -.05 - a.run * .15 + sin(a.t * 1.2) * .06, sin(a.t * 1.7) * .3); r(JAW, .1 + up(sin(a.t * 2.2)) * .15); r(EXTRA, sin(p * 2) * .12 * g, 0, s * .2 * g); r(LEGL, -s * .7 * g); r(LEGR, s * .7 * g); r(FOOTL, up(cos(p)) * .5 * g); r(FOOTR, up(-cos(p)) * .5 * g); r(ARML, -.9 * a.run + s * .7 * g, 0, .25); r(ARMR, -.9 * a.run - s * .7 * g, 0, -.25); r(HANDL, -.5); r(HANDR, -.5); },
  trundle(a) { const p = a.ph, g = a.go, s = sin(p); off(HIPS, 0, Math.abs(cos(p)) * .04 * g); r(HIPS, 0, s * .15 * g, s * .14 * g); r(CHEST, .1 + sin(a.t * 2) * .02, 0, s * -.08 * g); r(HEAD, sin(a.t * 1.4) * .08, sin(a.t * .9 + a.id) * .4); r(JAW, .08); r(LEGL, -s * .7 * g); r(LEGR, s * .7 * g); arms(-.5 + s * .1 * g, .1, -.4); },
};
// everything that is not walking; returns how fast the body should reach the pose
const ACT = {
  notice: a => { r(HEAD, -.2, 0, sin(a.t * 14) * .08 * up(1 - a.t * 2)); more(CHEST, -.15); off(HIPS, 0, .05 * up(1 - a.t * 3)); return 14; },
  windup(a) { if (a.kind === 'skitter' || a.kind === 'limpet') { off(HIPS, 0, -.16, -.1); r(CHEST, -.15); r(HEAD, -.35); r(JAW, .5); return 14; } const k = a.kind === 'heaver' ? 1.35 : 1; r(CHEST, -.28 * k); r(HEAD, -.3); r(JAW, .45); r(ARML, -2.7, 0, .25); r(ARMR, a.kind === 'dawdler' ? -.9 : -2.7, 0, -.25); r(HANDL, -.5); r(HANDR, -.5); off(HIPS, 0, .03, -.06); return 11; },
  strike(a) { if (a.kind === 'skitter' || a.kind === 'limpet') { off(HIPS, 0, .1, .1); r(CHEST, .1); r(ARML, -.9, 0, .3); r(ARMR, -.9, 0, -.3); r(LEGL, .8); r(LEGR, .8); r(JAW, .6); return 24; } r(CHEST, .55, a.kind === 'dawdler' ? -.3 : 0); r(HEAD, .1); r(JAW, .3); r(ARML, -.75); r(ARMR, a.kind === 'dawdler' ? .3 : -.75); r(HANDL, -.15); r(HANDR, -.15); off(HIPS, 0, -.06, .1); return 26; },
  stagger(a) { const k = up(1 - a.t * 1.6); r(CHEST, -.45 * k, .5 * k * (a.id & 1 ? 1 : -1), .2 * k); r(HEAD, -.55 * k, -.4 * k, .3 * k); r(ARML, -.6 * k, 0, 1.1 * k); r(ARMR, -.2 * k, 0, -1.3 * k); r(JAW, .3); return 20; },
  // caught without their hat, their front or their boots
  blush(a) { const j = sin(a.t * 26) * .03, peek = a.t > .5 ? sin((a.t - .5) * 7) * .55 : 0; if (a.kind === 'skitter' || a.kind === 'limpet') { off(HIPS, 0, -.18); r(HEAD, .5, peek, 0); r(ARML, -.5, .5, -.35); r(ARMR, -.5, -.5, .35); r(HANDL, -.5); r(HANDR, -.5); r(JAW, 0); return 13; } if (a.what === 'foot') { off(HIPS, 0, up(sin(a.t * 13)) * .09); r(LEGL, -1.35, 0, -.25); r(FOOTL, 1.7); r(CHEST, .35); r(ARML, -1, 0, -.15); r(ARMR, .1, 0, -1.2 + sin(a.t * 13) * .3); r(HANDL, -.7); r(HEAD, .1, peek); return 15; } off(HIPS, 0, -.05); r(LEGL, -.25, 0, -.16); r(LEGR, -.25, 0, .16); r(FOOTL, .35); r(FOOTR, .35); if (a.what === 'chest') { r(ARML, -.75, 0, -.5); r(ARMR, -.75, 0, .5); r(HANDL, -1.2, 0, -.7); r(HANDR, -1.2, 0, .7); r(CHEST, .3, 0, j); r(HEAD, .05, peek); } else { r(ARML, -2.75, 0, -.2 + j); r(ARMR, -2.75, 0, .2 + j); r(HANDL, -.75, 0, -.5); r(HANDR, -.75, 0, .5); r(CHEST, .25, 0, j); r(HEAD, .3, peek); } r(JAW, .5); return 14; },
  cheer(a) { const s = Math.abs(sin(a.t * 6)); off(HIPS, 0, s * .16); arms(-2.8, .35 + sin(a.t * 12) * .15, -.2); r(HEAD, -.35, 0, sin(a.t * 6) * .15); r(JAW, .6); r(CHEST, -.15); return 16; },
  shrug(a) { arms(-.35, .75, -1.1); r(HEAD, .1, sin(a.t * 2) * .2, .3); r(CHEST, -.05); return 10; },
  cower(a) { off(HIPS, 0, a.kind === 'skitter' ? -.2 : -.12); r(CHEST, .4, .35); r(HEAD, .5, .8); arms(-1.7, -.1, -1.2); more(ARMR, -.4); r(JAW, .3 + sin(a.t * 30) * .06); return 14; },
  warm(a) { arms(-1.25, .1, -.15); more(HANDL, sin(a.t * 9) * .15, 0, -.2); more(HANDR, cos(a.t * 9) * .15, 0, .2); r(CHEST, .1); r(HEAD, .05, sin(a.t * .8) * .2, .1); return 7; },
  // I am a signpost. I have always been a signpost.
  freeze() { r(HIPS); off(HIPS); r(CHEST); r(HEAD, 0, 0, .12); r(JAW); r(ARML, 0, 0, 1.55); r(ARMR, 0, 0, -1.5); r(HANDL); r(HANDR); r(LEGL, -.1); r(FOOTL, 1.6); r(LEGR); r(FOOTR); return 30; },
  // both fists on somebody else's door, heels in the sand
  yank(a) { const k = a.go, s = sin(a.t * 15) * .04; off(HIPS, s, -.16, -.12 - k * .12); r(HIPS, -.12 - k * .22); r(CHEST, .25 - k * .3, s); r(HEAD, -.25 - k * .25, 0, s * 3); r(JAW, .25 + k * .4); arms(-1.35 + k * .1, -.12, -.12); r(LEGL, -.75, 0, .08); r(LEGR, -.3, 0, -.08); r(FOOTL, .45); r(FOOTR, .7); return 18; },
  pry(a) { const s = sin(a.t * 15); off(HIPS, s * .04, -.18, .05); r(CHEST, .55, s * .15); arms(-1.1 + s * .12, 0, -.6); r(HEAD, -.2, sin(a.t * 4) * .7); r(LEGL, -.6); r(LEGR, .4); r(FOOTL, .7); r(FOOTR, .3); return 20; },
  carry(a) { const w = sin(a.ph * 2) * .06; arms(-3.0, .12 + w, -.05); r(CHEST, -.05, 0, w); r(HEAD, -.1, sin(a.t * 5) * .3); r(JAW, .5); return 18; },
  sleep(a) { size(HIPS, 0); size(ALT, 1); const b = sin(a.t * 1.7 + a.id); off(ALT, 0, b * .025); r(ALT, b * .02); return 9; },
  wake(a) { size(ALT, up(1 - a.t * 3)); const k = smooth(.05, .55, a.t); off(HIPS, 0, -1.1 * (1 - k) + sin(k * PI) * .45); arms(-2.9 * (1 - smooth(.6, .9, a.t)), .5, -.3); r(HEAD, -.5 * k); r(JAW, .8 * k); r(EXTRA, sin(a.t * 20) * .3); r(LEGL, -.4 * sin(k * PI)); r(LEGR, .4 * sin(k * PI)); return 22; },
  dig(a) { const k = smooth(.5, 1.6, a.t), s = sin(a.t * 18); off(HIPS, 0, -1.2 * k); r(CHEST, .7); r(ARML, -1.3 + s * .7); r(ARMR, -1.3 - s * .7); r(HEAD, .2); size(ALT, smooth(1.1, 1.6, a.t)); if (k > .98) size(HIPS, 0); return 18; },
  curl(a) { const k = smooth(.1, .5, a.t); size(HIPS, 1 - k); size(ALT, k); off(ALT, 0, sin(a.t * 40) * .02, -.18 * sin(clamp(a.t / .8) * PI)); r(ALT, -1.2 * sin(clamp(a.t / .8) * PI)); r(CHEST, 1.1 * k); r(HEAD, .8 * k); return 24; },
  roll: () => { size(HIPS, 0); size(ALT, 1); return 40; },
  dizzy(a) { off(HIPS, 0, -.2); r(HIPS, -.2, 0, sin(a.t * 5) * .12); r(LEGL, -1.3, 0, .35); r(LEGR, -1.3, 0, -.35); r(CHEST, .1 + cos(a.t * 5) * .15, 0, sin(a.t * 5) * .2); r(HEAD, cos(a.t * 7) * .35, a.t * .2, sin(a.t * 7) * .35); r(JAW, .5); arms(-.3, .7, -.3); return 14; },
  // both hands under the sill, the whole back in it; go is the current pull
  heave(a) { const k = a.go; off(HIPS, 0, -.2 + k * .22, .1); r(CHEST, .75 - k * .55); r(HEAD, -.3 - k * .3); r(JAW, .2 + k * .5); arms(-1.15 - k * .35, -.12, -.35); r(LEGL, -.5 + k * .35, 0, .1); r(LEGR, -.5 + k * .35, 0, -.1); r(FOOTL, .8 - k * .6); r(FOOTR, .8 - k * .6); return 18; },
  cling(a) { const s = sin(a.ph * 1.7), g = a.go; off(HIPS, 0, -.1); r(HIPS, 0, s * .15 * g); r(HEAD, -.15 + sin(a.t * 1.7) * .1, sin(a.t * 1.3) * .3); r(JAW, .2 + up(sin(a.t * 6)) * .3); r(ARML, 0, s * .4 * g); r(ARMR, 0, s * .4 * g); r(LEGL, 0, -s * .4 * g); r(LEGR, 0, -s * .4 * g); if (a.run) { r(ARMR, -1.6 + sin(a.t * 17) * .5, 0, .6); r(LEGR, sin(a.t * 14) * .4, 0, .7); r(HEAD, -.4, 0, .4); } return 16; },
  knock(a) { ACT.cling(a); const k = up(sin(a.t * 6.3)); r(HEAD, -.5 + k * .8); r(ARML, -.9 * k, 0, .5 * k); r(ARMR, -.9 * up(sin(a.t * 6.3 + PI)), 0, -.5 * k); return 24; },
  leap: () => { off(HIPS, 0, .06); r(HEAD, -.4); r(JAW, .7); r(ARML, -1.1, 0, .5); r(ARMR, -1.1, 0, -.5); r(LEGL, .9, 0, .3); r(LEGR, .9, 0, -.3); r(HANDL, -.2); r(HANDR, -.2); return 22; },
};
export function pose(a) {
  rest(); (GAIT[a.kind] || GAIT.dawdler)(a); if (a.proud && a.mode !== 'windup') { r(CHEST, -.22, sin(a.ph) * .1); r(HEAD, -.28, 0, sin(a.ph) * .06); more(LEGL, sin(a.ph) < 0 ? -.35 * a.go : 0); more(LEGR, sin(a.ph) > 0 ? -.35 * a.go : 0); r(ARML, sin(a.ph) * .8 * a.go, 0, .22); r(ARMR, -sin(a.ph) * .8 * a.go, 0, -.22); }
  const f = ACT[a.mode]; return f ? f(a) : 16;
}
