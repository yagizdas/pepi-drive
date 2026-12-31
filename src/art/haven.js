// What makes a depot a safe place: a wall of scrap round it with lights on two masts, guns on the roof, and the cabinet with which a dead depot is started again. mods/haven.js runs all of it.
import * as T from 'three';
import { C, F } from './buildings.js';
import { real, dim } from './homes.js';
import { bags, hedgehog } from './services.js';
import { worn, quad, text, sheetMesh } from './robots.js';
import { kit, group, lerp, PI, TAU } from '../lib.js';

/* ---------- the wall. Drawn with the station (art/station.js), so in its measures: x along the road, z towards it. Open to the road, wide enough for a trailer ---------- */
export const WALL = { x: 30, back: -22.5, front: 1.5, mast: [30.2, 8.6, 3.2] };
const TIN = ['#7d6a58', '#8a5a3f', '#6f7468', '#8f8674', '#59655f', '#7a4a34', '#9a8f7a'], POST = '#4b4640';
const line = (b, x0, z0, x1, z1, f) => { const L = Math.hypot(x1 - x0, z1 - z0); b.group(x0, 0, z0, Math.atan2(-(z1 - z0), x1 - x0), () => f(L, (u, w = 0) => b.ctx.ground(x0 + (x1 - x0) * u / L - (z1 - z0) / L * w, z0 + (z1 - z0) * u / L + (x1 - x0) / L * w))); };
// sheets of tin that were a roof somewhere else, screwed to posts, no two of the same height
function tin(b, x0, z0, x1, z1) {
  line(b, x0, z0, x1, z1, (L, g) => { const n = Math.round(L / 1.5), w = L / n; for (let i = 0; i < n; i++) { const h = 2.15 + b.r() * .75, y = Math.min(g(i * w), g((i + 1) * w)) - .12, c = b.pick(TIN), tilt = b.jit(.025), m = (i + .5) * w; b.group(m, y, b.jit(.03), 0, () => {
      b.box(w + .12, h, .025, dim(c, .8), 0, 0, 0, { m: 'metal', big: true }); for (let k = 0, q = Math.round(w / .19); k < q; k++) b.box(.085, h - .02, .05, dim(c, .86 + b.r() * .22), (k + .5) * w / q - w / 2, .01, 0, { m: 'metal' }); if (b.chance(.3)) b.box(.7 + b.r() * .4, .5 + b.r() * .4, .02, dim(b.pick(TIN), .9), b.jit(.2), .4 + b.r() * .9, .045, { m: 'metal', rz: b.jit(.2) }); }, { rz: tilt }); }
    b.solid(L, 2.5, .14, L / 2, g(L / 2) - .1, 0, { k: 'stone', c: TIN[1] });
    for (let i = 0, m = Math.max(1, Math.round(L / 3)); i <= m; i++) { const u = i / m * L, y = g(u); b.box(.1, 2.7, .1, POST, u, y - .2, -.1, { m: 'metal' }); if (i % 2) b.beam([u, y + 1.7, -.14], [u, g(u, -1.25) - .05, -1.25], .07, '#6e4a34', { m: 'metal' }); } for (const h of [.55, 1.75]) b.box(L, .06, .06, POST, L / 2, g(L / 2) + h, -.06, { m: 'metal' });
    coil(b, L, u => g(u) + 2.86); });
}
// wire in loops along the top
function coil(b, L, y) { const n = Math.round(L / .19), pts = []; for (let i = 0; i <= n; i++) { const a = i * 1.02, u = i / n * L; pts.push([u, y(u) + Math.sin(a) * .24, -.06 + Math.cos(a) * .24]); } b.pipe(pts, .0085, '#6d655b', { m: 'metal', k: .5, seg: n * 2 }); }
// a box off a ship, its doors rusted shut
function crate20(b, x, z, ry, c) {
  b.group(x, b.ctx.ground(x, z) - .06, z, ry, () => { const L = 6.06, H = 2.59, W = 2.44; b.solid(L, H, W, 0, 0, 0, { k: 'stone', c }); b.box(L - .1, H - .1, W - .1, dim(c, .78), 0, .05, 0, { m: 'metal', big: true });
    for (const s of [-1, 1]) { for (let i = 0; i < 26; i++) b.box(.12, H - .3, .035, dim(c, .92 + b.r() * .12), -L / 2 + .3 + i * (L - .6) / 25, .15, s * (W / 2 - .035), { m: 'metal' }); for (const y of [.02, H - .16]) b.box(L, .15, .1, dim(c, .7), 0, y, s * (W / 2 - .05), { m: 'metal' }); for (const e of [-1, 1]) b.box(.14, H, .14, dim(c, .7), e * (L / 2 - .07), 0, s * (W / 2 - .07), { m: 'metal' }); }
    for (const e of [-1, 1]) { b.box(.1, .15, W, dim(c, .7), e * (L / 2 - .05), H - .16, 0, { m: 'metal' }); for (const s of [-.62, .62]) { b.box(.05, H - .35, 1.1, dim(c, .95), e * (L / 2 - .035), .18, s, { m: 'metal' }); b.box(.03, H - .4, .03, C.steel, e * L / 2, .2, s * .6, { m: 'metal' }); } } });
}
const tyres = (b, x, z, n) => { for (let i = 0; i < n; i++) b.furnish.tyre(x + b.jit(.05), b.ctx.ground(x, z) + .02 + i * .2, z + b.jit(.05)); };
export function rampart(b) {
  const { x: X, back: B, front: E } = WALL, end = {};
  for (const s of [-1, 1]) {
    // the side: two stretches of tin with a box between or behind them
    const box = b.chance(.5), c = b.pick(['#6d4334', '#4f6158', '#7c6a3f', '#59636c']); end[s] = box ? X : X - 6.7; if (box) { tin(b, s * X, B, s * X, -11.2); crate20(b, s * (X + .1), -8.0, PI / 2 + b.jit(.03), c); tin(b, s * X, -4.8, s * X, E); } else { tin(b, s * X, B + 1.1, s * X, E); crate20(b, s * (X - 3.6), B + .1, b.jit(.04), c); }
    // where it ends, by the road: bags, a steel cross, tyres somebody painted
    bags(b, s * (X - .2), 3.9, s * (X - 4.6), 5.1, 4, .35); hedgehog(b, s * (X - 1.6), 6.6, .82); tyres(b, s * (X - 5.6), 4.9, 3);
    // the mast: light over the yard, away from the road
    const [mx, mh, mz] = WALL.mast, y = b.ctx.ground(s * mx, mz); b.block(.9, .35, .9, '#99917f', s * mx, y - .1, mz, { k: 'stone' }); b.cyl(.07, .1, mh, '#5a5d58', s * mx, y + .2, mz, { m: 'metal', seg: 12, big: true }); b.solid(.2, 4, .2, s * mx, y, mz, { k: 'stone', c: C.steel }); b.box(.1, .1, 1.7, POST, s * mx, mh - .1, mz, { m: 'metal' });
    for (const e of [-1, 1]) b.group(s * (mx - .12), mh + .12, mz + e * .55, -s * PI / 2, () => b.group(0, 0, 0, 0, () => { b.box(.5, .36, .16, '#3b3d3a', 0, -.18, -.08, { m: 'metal' }); b.box(.44, .3, .01, '#cfc7ac', 0, -.15, .005, { m: 'metal' }); }, { rx: .55 })); b.lamp(s * (mx - .3), mh - .02, mz, { mode: 'dusk', color: '#ffe6bb', power: 60, far: 34, bulb: .13 });
  }
  const g0 = -X + (b.chance(.5) ? 0 : 5); tin(b, -end[-1], B, -3.2, B); tin(b, 3.2, B, end[1], B); crate20(b, b.jit(.1), B, b.jit(.03), b.pick(['#6d4334', '#4f6158', '#59636c']));
  real(b, 'Barrel_01', g0 + 12, B + 1, 0, {}); real(b, 'Barrel_01', g0 + 12.7, B + 1.15, 2, {}); tyres(b, 13 + b.jit(3), B + 1.1, 4); tyres(b, 14.2 + b.jit(2), B + 1.2, 2);
}

/* ---------- a gun that looks after itself. Local -z is where it points at rest. `under`: below a beam instead of on a roof. userData: turn (yaw), tip (pitch), muzzles, lens ---------- */
export const GUN = { up: 1.12, muzzle: [[-.075, .03, -1.3], [.075, .03, -1.3]] };
export function sentry(under) {
  const s = under ? -1 : 1, base = kit(), dk = '#34352f', ol = worn('#5b5f46', .5, 1.2), st = '#6a6c66';
  base.cyl(.42, .46, .07, dk, 0, s * .035, 0, 0, 0, 0, 20).cyl(.1, .13, .62, st, 0, s * .36, 0, 0, 0, 0, 14).cyl(.25, .25, .1, dk, 0, s * .7, 0, 0, 0, 0, 20); for (let i = 0; i < 4; i++) base.box(.05, .34, .2, st, Math.sin(i * PI / 2) * .2, s * .2, Math.cos(i * PI / 2) * .2, 0, i * PI / 2, 0); base.cyl(.028, .028, .7, '#23211f', .13, s * .36, .1, 0, 0, 0, 8);
  const turn = new T.Group(), tip = new T.Group(), y = kit(), g = kit(), m = kit(); turn.position.y = s * .75; tip.position.y = GUN.up - .75; if (under) tip.position.y = -(GUN.up - .75);
  y.cyl(.24, .24, .1, ol, 0, s * .04, 0, 0, 0, 0, 20); for (const e of [-1, 1]) y.box(.05, .46, .24, ol, e * .27, s * .27, 0).cyl(.07, .07, .05, dk, e * .3, s * .37, 0, 0, 0, PI / 2, 14); turn.add(y.mesh('metal'));
  g.box(.3, .24, .66, ol, 0, .02, .06).box(.24, .18, .2, dk, 0, .02, -.36).box(.2, .3, .4, worn('#4c5038', .5, 1), .42, -.06, .06).box(.14, .1, .16, dk, .28, .06, 0).box(.32, .05, .5, dk, 0, .17, .08); for (const e of [-1, 1]) { m.cyl(.021, .021, .98, '#2e2f2d', e * .075, .03, -.82, PI / 2, 0, 0, 12).cyl(.042, .042, .5, '#3c3e3a', e * .075, .03, -.62, PI / 2, 0, 0, 14).cyl(.033, .028, .1, '#242523', e * .075, .03, -1.27, PI / 2, 0, 0, 12); for (let i = 0; i < 6; i++) m.torus(.043, .006, '#1d1e1c', e * .075, .03, -.42 - i * .08, 0, 0, 0, 14); }
  g.box(.16, .15, .24, dk, -.02, .28, -.14).cyl(.05, .055, .08, '#1a1a19', -.02, .28, -.29, PI / 2, 0, 0, 16); for (const e of [-1, 1]) g.box(.27, .44, .025, ol, e * .29, .05, -.42, 0, e * -.25, 0);      // a plate on both sides of the barrels
  const lens = kit().cyl(.034, .034, .012, '#ffffff', -.02, .28, -.335, PI / 2, 0, 0, 14).mesh('glow', false); lens.material = new T.MeshBasicMaterial({ color: '#7dff9a', toneMapped: false }); tip.add(g.mesh('metal'), m.mesh('metal'), lens); turn.add(tip);
  const o = group(base.mesh('metal'), turn); o.scale.setScalar(1.3); o.userData = { turn, tip, lens }; return o;
}
/* ---------- the cabinet that starts a depot: a battery goes on its shelf ---------- */
export const CELL = [0, .74, .02];
export function starter() {
  const k = kit(), c = worn('#7a7f74', .6, 1.5), d = '#4a4d47'; for (const e of [-1, 1]) k.box(.06, .3, .4, d, e * .36, .15, 0).box(.05, 1.25, .46, c, e * .4, .9, 0); k.box(.85, .05, .46, c, 0, .3, 0).box(.85, .05, .5, c, 0, 1.54, .01).box(.8, 1.24, .03, dim2(c), 0, .92, -.21).box(.8, .04, .42, d, 0, .68, 0).box(.76, .36, .04, c, 0, 1.34, .2).box(.76, .3, .04, c, 0, .47, .2);
  k.box(.03, 1.2, .74, c, -.44, .92, .56, 0, .22, 0); for (const y of [.5, 1.35]) k.cyl(.018, .018, .1, d, -.42, y, .24, 0, 0, 0, 8);                    // its door, open
  const cab = kit(); for (const [e, col] of [[-1, '#8d2a1e'], [1, '#23211f']]) cab.tube([[e * .3, 1.16, -.1], [e * .3, 1.02, .08], [e * .2, .99, .1], [e * .13, .96, .05]], .013, col, 10, 8).box(.05, .05, .08, col, e * .13, .95, .05);
  const s = [quad(text('EMERGENCY START', '#a8842c', '#1f1c1a', 256, 64), .7, .17, 0, 1.415, .222), quad(text('CONNECT 12 V BATTERY', '#d9d2ba', '#3a3632', 256, 64), .7, .15, 0, 1.25, .222)];
  const lamp = new T.Mesh(new T.SphereGeometry(.045, 14, 10), new T.MeshBasicMaterial({ color: '#ff4a30', toneMapped: false })); lamp.position.set(.3, 1.6, .06); k.cyl(.06, .06, .05, d, .3, 1.58, .06, 0, 0, 0, 14); const o = group(k.mesh('metal'), cab.mesh('rubber'), sheetMesh(s), lamp); o.userData = { lamp }; return o;
}
const dim2 = f => p => dim(typeof f === 'function' ? f(p, p) : f, .7);
