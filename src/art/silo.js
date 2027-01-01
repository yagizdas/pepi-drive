// The old silo: a hole of sixteen metres with stairs along its walls, two concrete lids that never closed again, a platform with an engine on it, and a button at the very bottom (mods/rocket.js).
// First the skeleton: solids, dice, furniture, lamps, in an order that saved trips count by (add at the end of it only). quiet() (bones.js) leaves out how the old one looked. Then the looks, modelled in tools/forge/make/site_silo.py: no solids and no dice there.
import * as T from 'three'; import { hash, lerp, clamp, PI } from '../lib.js'; import { F, apron, mast } from './buildings.js'; import { bones } from './bones.js';
import { dim, real, aj, light, lightswitch, board } from './homes.js'; import { stains } from './services.js'; import { SILO } from './rocket.js'; import * as FIT from './workshop/fittings.js';
const H2 = PI / 2, { d: D, s: S, step: W, deck: R, lift: N, top: UP } = SILO, L = 2 * (S - W), E = S + .22, TILT = .24, LID = S + 1.7, con = '#8f887b', dk = '#4b4a46', rust = '#74482c', yel = '#b8922f';
const CON = '#9d988d', OXIDE = '#6b4232', STEEL = '#56645f', GREEN = '#66705f', YELLOW = '#b98a26', LAMP = i => i ? [-S + .75, -.02 - i * D / 4, -.4] : [-S + .75, -1.1, -2.6], LEVEL = ['#b98d3a', '#4f7c76', '#a24c35'];

/* ---------- paint and gratings: pictures with holes in them, on the one canvas of the place. A hole is where there is no paint ---------- */
const worn = (g, w, h, n, most, no) => { g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < n; i++) { const x = hash(i, 1, no) * w, y = hash(i, 2, no) * h, r = most * h * hash(i, 3, no) ** 2; g.beginPath(); for (let k = 0; k < 7; k++) { const a = k / 7 * 6.283, q = r * (.5 + .7 * hash(i * 7 + k, 4, no)); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q * 1.3); } g.fill(); } g.globalCompositeOperation = 'source-over'; };
const grate = (w1, d1) => (g, w, h) => { const n = Math.round(w1 / .042), m = Math.round(d1 / .11), b = '#77736c'; g.fillStyle = b; for (let i = 0; i <= n; i++) { g.fillStyle = hash(i, 5) < .3 ? '#6a4a35' : b; g.fillRect(w * i / n - w / n * .27, 0, w / n * .54, h); } g.fillStyle = '#5c5852'; for (let j = 0; j <= m; j++) g.fillRect(0, h * j / m - h / d1 * .007, w, h / d1 * .014); g.strokeStyle = '#625e57'; g.lineWidth = h / d1 * .05; g.strokeRect(0, 0, w, h); };
const TREAD = grate(1.2, .36), FLOOR = grate(1.28, 1.28), HAZARD = (g, w, h) => { g.fillStyle = '#4a3a2e'; g.fillRect(0, 0, w, h); const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.fillStyle = '#c79a2e'; q.fillRect(0, 0, w, h); q.fillStyle = '#26231f'; const s = w / 6; for (let i = -2; i < 7; i++) { q.beginPath(); q.moveTo(i * s, h); q.lineTo(i * s + s / 2, h); q.lineTo(i * s + s / 2 + h, 0); q.lineTo(i * s + h, 0); q.fill(); } worn(q, w, h, 46, .22, 3); g.drawImage(c, 0, 0); };
// letters sprayed through a sheet: bridges in them, and what the years have left
const stencil = (text, c, no, small) => (g, w, h) => { const t = small ? h * .2 : 0; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = c; const put = (s, y, px) => { g.font = `900 ${px}px "Arial Narrow",Impact,"Helvetica Neue",sans-serif`; const k = g.measureText(s).width; if (k > w * .96) g.font = g.font.replace(/[\d.]+px/, px * w * .96 / k + 'px'); g.fillText(s, w / 2, y); return Math.min(k, w * .96); }; if (small) put(small, t * .55, t * .95); const k = put(text, t + (h - t) * .53, (h - t) * (text.length > 1 ? .98 : 1.16)); g.globalCompositeOperation = 'destination-out'; if (text.length === 1) g.fillRect(w / 2 - h * .016, t, h * .032, h - t); else for (let i = 0; i < text.length; i++) if (text[i] !== ' ') g.fillRect(w / 2 - k / 2 + k * (i + .5) / text.length - h * .02, 0, h * .05, h); g.globalCompositeOperation = 'source-over'; worn(g, w, h, 40, .05, no); };
const NUMBER = [1, 2, 3].map(i => stencil(String(i), '#2f2b26', i, 'LEVEL')), NINE = stencil('9', '#8e3324', 9), BOTTOM = stencil('BOTTOM', '#8e3324', 11), SHUT = stencil('SHUT FOR GOOD', '#d8cfb4', 13);

// flat faces with a colour in every corner. add([a, b, c, d], n, [colours] or colour): corners any way round
function sheet() {
  const P = [], M = [], C = [], I = [], A = new T.Vector3(), B = new T.Vector3();
  return { add(q, n, c) { const o = P.length / 3; q.forEach((p, i) => { P.push(...p); M.push(...n); const k = Array.isArray(c) ? c[i] : c; C.push(k.r, k.g, k.b); }); A.set(q[1][0] - q[0][0], q[1][1] - q[0][1], q[1][2] - q[0][2]).cross(B.set(q[2][0] - q[0][0], q[2][1] - q[0][1], q[2][2] - q[0][2])); I.push(...(A.x * n[0] + A.y * n[1] + A.z * n[2] > 0 ? [o, o + 1, o + 2] : [o, o + 2, o + 1])); if (q.length > 3) I.push(...(I.at(-2) === o + 1 ? [o, o + 2, o + 3] : [o, o + 3, o + 2])); },
    put(b, o) { const g = new T.BufferGeometry(); for (const [k, l] of [['position', P], ['normal', M], ['color', C]]) g.setAttribute(k, new T.Float32BufferAttribute(l, 3)); g.setIndex(I); b.raw(o.m === 'pave' ? g.toNonIndexed() : g, 0, 0, 0, o); } };
}

export const silo = b => {
  const { quiet, put } = bones(b), P = {};
  // the slab: solid, a hand above nothing
  const plate = (w, d, x, z) => { b.solid(w, 1.3, d, x, .015 - 1.3, z, { k: 'stone', c: con }); const n = Math.max(1, Math.round(w / 6)), m = Math.max(1, Math.round(d / 6)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { b.r(); b.jit(.006); } };
  P.slab = quiet(() => { plate(R * 2, R - S, 0, (R + S) / 2); plate(R * 2, R - S, 0, -(R + S) / 2); for (const s of [-1, 1]) plate(R - S, S * 2, s * (R + S) / 2, 0); }); apron(b, 25, R - .2, '#57524a'); quiet(() => stains(b, 0, 14, 9, 14));
  // walls and floor of the hole: wall, landing, flight, its railing, four times round
  P.shaft = quiet(() => { for (let i = 0; i < 4; i++) b.group(0, 0, 0, -i * H2, () => {
    b.block(.6, D, S * 2 + 1.2, con, -S - .3, -D, 0, { k: 'stone' }); for (let j = 0; j < 7; j++) { b.r(); b.r(); b.r(); b.r(); b.jit(); }
    const y0 = -i * D / 4, a = Math.atan2(D / 4, L), len = Math.hypot(D / 4, L), x = -S + W / 2; b.block(W, .14, W, dk, x, y0 + .015 - .14, S - W / 2, { m: 'metal', k: 'steel' }); b.solid(W, .1, len, x, y0 - D / 8 - .115, 0, { rx: -a, k: 'steel', c: dk }); b.solid(.05, 1, len, -S + W, y0 - D / 8 + .1, 0, { rx: -a, k: 'steel', c: yel });
    b.lamp(...LAMP(i), { color: i === 3 ? '#ff6a4a' : '#ffd9a0', power: i === 3 ? 38 : 48, far: 19, bulb: .07 });      // on an arm of the wall, over the heads
  }); });
  [P.floor] = quiet(() => b.block(S * 2 + 1.2, .8, S * 2 + 1.2, con, 0, -D - .8, 0, { k: 'stone' }));
  b.serve('silolift', 0, -D + UP, 0, { left: 1 }); b.serve('silodesk', -S + .34, -D, .2, {}, { ry: PI / 2 });
  // a collar with a railing, open where the stairs begin and at the gangway to the platform
  P.bars = []; const bar = (x0, z0, x1, z1) => { const w = Math.abs(x1 - x0), d = Math.abs(z1 - z0), x = (x0 + x1) / 2, z = (z0 + z1) / 2; const [kerb, rail] = quiet(() => { b.solid(w || .4, .36, d || .4, x, 0, z, { k: 'stone', c: con }); b.solid(w || .06, .8, d || .06, x, .36, z, { k: 'steel', c: yel }); }); P.bars.push({ kerb, rail, x, z, len: w + d }); };
  bar(-S + W + .1, E, -1, E); bar(1, E, E, E); bar(-E, -E, E, -E); bar(E, -E, E, E); bar(-E, -E, -E, S - W - .05);
  [P.gang, P.step] = quiet(() => { b.block(1.7, .1, S - N / 2 + .5, dk, 0, UP - .1, (S + N / 2) / 2 + .28, { m: 'metal', k: 'steel' }); b.block(1.7, .13, .7, dk, 0, .0, S + .8, { m: 'metal', k: 'steel' }); });
  // the lids stand open on both sides: lid, and the two feet of its rams
  P.lids = [-1, 1].map(s => quiet(() => b.group(s * LID, 0, 0, 0, () => { b.solid(.8, 5.6, S * 2 - .4, 0, -.05, 0, { rz: -s * TILT, k: 'stone', c: con }); for (const z of [-3.4, 3.4]) b.solid(.7, .4, .7, s * 2.7, 0, z, { k: 'steel', c: dk }); })));
  // the hut of the guards
  const hx = 15, hz = -13, holes = { f: [{ x: -1.2, door: 'metal', c: '#5f6b5a' }, { x: 1, w: 1.7, h: .6, y: 1.35, glass: true, nx: 3 }], l: [{ x: 0, w: 1.6, h: .6, y: 1.35, glass: true, nx: 2 }] }; P.hut = b.solids.length; b.surf = { out: 'concrete', in: 'plaster', floor: 'concrete', wear: .5, wi: .34, wf: .5, frame: FIT.frame }; b.room({ x: hx, z: hz, w: 5.2, d: 4, h: 2.7, c: '#9b9383', ci: '#a3a58e', fl: '#7d766a', cl: '#a09a86', top: '#7f786b', base: '#6a655b', holes, lip: .3 }); b.surf = null;
  b.in(() => { real(b, 'metal_office_desk', hx + 1.7, hz - .5, -PI / 2, { loot: ['office', 'tools', 'electric', 'coins'], k: .6, ajar: aj(b) }); real(b, 'SchoolChair_01', hx + .8, hz - .4, PI / 2 + .3, {}); real(b, 'steel_locker', hx - 2, hz - 1.5, 0, { loot: ['weapon', 'clothes', 'tools'], k: .75, ajar: aj(b) }); real(b, 'steel_locker', hx - 1.3, hz - 1.5, 0, { loot: ['weapon', 'clothes', 'tools'], k: .6, ajar: aj(b) }); real(b, 'worn_metal_rack', hx + .2, hz - 1.42, 0, { loot: ['tools', 'electric', 'fluids'], k: .5 }); light(b, hx, hz, 'hut', { h: 2.68, tube: 1, flip: true }); lightswitch(b, hx - .5, hz + 1.79, PI, 'hut', true); board(b, hx + 2.38, 1.5, hz + 1, -PI / 2); });
  // masts with dead lamps, the name, a fence that gave up, things down in the hole
  P.floods = []; for (const [x, z] of [[-17, -14], [18, 14]]) { P.floods.push(quiet(() => b.solid(.24, 7.4, .24, x, 0, z, { k: 'steel', c: rust }))[0]); b.lamp(x, 6.8, z + .4, { mode: 'dusk', color: '#ffc98a', power: 40, far: 20, bulb: .05 }); } [P.mast, P.name] = quiet(() => mast(b, 12, 21, 6, 'OLD SILO', 3, 1, { lit: true }));
  P.fence = []; for (let i = 0; i < 13; i++) { const q = [b.jit(.12), false]; if (b.chance(.75)) { q[1] = true; for (let k = 0; k < 4; k++) b.jit(.03); } P.fence.push(q); } for (const [x, z] of [[12.4, -8.6], [13, -8.1], [-13, -9], [-13.6, -9.5], [-12.9, -9.8]]) real(b, 'Barrel_01', x, z, b.r() * 6, { y: .05 });
  b.loot('weapon', S - .8, -D + .05, -S + .8, 1); b.loot('tools', S - .7, -D + .05, .6, .9); b.loot('parts', S - .8, -D + .05, 2.4, .9); b.loot('fluids', -S + .8, -D + .05, -2.6, .8); b.loot('electric', 1.4, -D + .05, -S + .7, .8); b.loot('parts', -11, .06, 6, .7); b.loot('junk', 11, .06, 3.4, .7); b.car(-14, 7, .7 + b.jit(.4), .95); if (b.chance(.6)) b.car(15.5, -2, PI + b.jit(.4), .9);
  // new since it was modelled: the railing beside the first landing, the thick part of the lids, their axles and rams, the door at the bottom
  P.first = put(.05, 1, W - .05, -S + W, .07, S - W / 2, { k: 'steel', c: yel }); P.more = [-1, 1].map(s => { let g; b.group(s * LID, 0, 0, 0, () => { g = [put(.42, 4, 8.8, -s * .298, 1.28, 0, { rz: -s * TILT, k: 'stone', c: con }), put(.46, .44, 9.2, s * .72, 0, 0, { k: 'stone', c: con }), ...[-3.4, 3.4].map(z => put(.34, 2.2, .34, s * (2.7 - .15), .75, z, { rz: s * .5586, k: 'steel', c: GREEN }))]; }); return g; }); P.door = put(3.6, 3.3, .16, 0, -D, -S + .08, { k: 'stone', c: con });
  draw(b, P); delete b.kits.out; delete b.kits.in;      // what the room drew without a surface: roof and foot, which are modelled here
};

function draw(b, P) {
  const seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), col = (c, k = 1) => new T.Color(c).multiplyScalar(k), mix = (a, c, k) => a.clone().lerp(new T.Color(c), k), SPOIL = '#6e4226';
  const wear = { concrete: .5, steel: .5, bare: .42, sheet: .5, plastic: .3, plain: 0 }, tint = { con: CON, iron: STEEL, rail: YELLOW, door: '#4f6f66', pipe: '#8b8468', duct: '#7f8478' }, piece = (s, n, x, y, z, o = {}) => b.mould('silo/' + n, x, y, z, { wear, ...o, tint: o.tint ? { ...tint, ...o.tint } : tint, fr: s ? s.fr : -1 }), iron = (...a) => { const n = b.kits.fab.length; piece(...a); for (const g of b.kits.fab.splice(n)) { g.deleteAttribute('aM'); g.deleteAttribute('aG'); (b.kits.metal ||= []).push(g); } };      // iron: steel in the depth. What is modelled takes the dust of the ground, the deeper the more: there it all looked like wood
  const lie = (f, w, d, x, y, z, ry = 0) => b.group(x, y - .032, z, ry, () => b.sign(f, w, d, 0, 0, d / 2, { bg: null, rx: -H2 })), under = (f, w, d, x, y, z) => b.sign(f, w, d, x, y + .032, z - d / 2, { bg: null, rx: H2 });      // a picture that looks up, one that looks down
  // a run of rust down a face that looks along +z: its edges have the colour of the wall
  const run = (fr, x, y, z, w, h, c, k) => { const s = sheet(), e = col(c), m = mix(e, SPOIL, k); for (const [y0, y1, a, d] of [[0, .22, .9, 1], [.22, .6, 1, .55], [.6, 1, .55, 0]]) for (const q of [-1, 1]) s.add([[x, y - h * y0, z], [x + q * w / 2, y - h * y0, z], [x + q * w / 2, y - h * y1, z], [x, y - h * y1, z]], [0, 0, 1], [mix(e, m, a), e, e, mix(e, m, d)]); s.put(b, { surf: 'concrete', wear: .5, fr }); };
  slab(); shaft(); bottom(); stairs(); rails(); pipes(); collar(); lids(); hut(); about(); far();

  // plates that have sunk a little, each in its own way, their edges darker where sand and oil stay; under the joints something dark
  function slab() {
    const areas = [[R * 2, R - S, 0, (R + S) / 2], [R * 2, R - S, 0, -(R + S) / 2], [R - S, S * 2, -(R + S) / 2, 0], [R - S, S * 2, (R + S) / 2, 0]], s = sheet(); areas.forEach(([w, d, x, z], a) => { b.box(w, .3, d, '#5d584f', x, .014 - .3, z, { surf: 'concrete', wear: .6, fr: P.slab[a].fr, big: false }); s.add([[x - w / 2, .03, z - d / 2], [x + w / 2, .03, z - d / 2], [x + w / 2, .03, z + d / 2], [x - w / 2, .03, z + d / 2]], [0, 1, 0], col('#14110d')); const n = Math.round(w / 6), m = Math.max(1, Math.round(d / 6)), pw = w / n - .07, pd = d / m - .07;
      for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const no = a * 97 + i * 13 + j, X = x - w / 2 + w * (i + .5) / n, Z = z - d / 2 + d * (j + .5) / m, y = .045 + .006 * (rnd(no, 1) - .5), t = .92 + .22 * rnd(no, 2), v = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q], k) => [[X + p * pw / 2, y, Z + q * pd / 2], col('#968f81', t * (.66 + .3 * rnd(no + k, 3)))]), m0 = [[X + pw * .25 * (rnd(no, 5) - .5), y, Z + pd * .25 * (rnd(no, 6) - .5)], col('#968f81', t * 1.06)]; for (let k = 0; k < 4; k++) { const l = [v[k], v[(k + 1) % 4], m0]; s.add(l.map(e => e[0]), [0, 1, 0], l.map(e => e[1])); } } });
    for (const e of [-1, 1]) for (const [x0, z0, x1, z1] of [[-10.6, e * 8.4, 10.6, e * 8.4], [e * 10.6, -8.4, e * 10.6, 8.4]]) { const n = Math.round(Math.hypot(x1 - x0, z1 - z0) / 1.5), u = x1 - x0 ? [1, 0] : [0, 1]; for (let i = 0; i < n; i++) { if (rnd(i * 3 + e, x0 + z0) < .16) continue; const k = (i + .5) / n, X = lerp(x0, x1, k), Z = lerp(z0, z1, k), l = .45, h = .08; s.add([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q]) => [X + (u[0] ? p * l : p * h), .053, Z + (u[1] ? q * l : q * h)]), [0, 1, 0], mix(col('#968f81'), '#c0922c', .55 + .4 * rnd(i, 7 + e))); } }      // the line nobody should cross
    s.put(b, { m: 'pave', fr: -1 });
  }
  // a face cast against boards, seen along n: at(u, y) is a point of it. runs: number of a board => [from what height, how long, how much] of rust
  function boards(s, at, n, u0, u1, nb, lifts, runs, no, damp = () => 1) { const bw = (u1 - u0) / nb; for (let j = 0; j < lifts.length - 1; j++) for (let q = 0; q < nb; q++) {
    const y0 = lifts[j], y1 = lifts[j + 1], a0 = u0 + q * bw, a1 = a0 + bw, c = col(CON, (.95 + .1 * rnd(no * 31 + j, 15)) * (.82 + .28 * rnd(no * 50 + q, j + 20))), r = runs.get(q), k = y => !r || y > r[0] ? 0 : r[2] * clamp((y - r[0] + r[1]) / r[1]) ** .8, ys = r && k(y1 + .01) + k(y0 - .01) > 0 ? [y0, lerp(y0, y1, .35), y1] : [y0, y1];
    for (let g = 1; g < ys.length; g++) { const a = ys[g - 1], e = ys[g], ca = c.clone().multiplyScalar(damp(a)), ce = c.clone().multiplyScalar(damp(e)), da = ca.clone().multiplyScalar(.84), de = ce.clone().multiplyScalar(.84); if (ys.length < 3) s.add([at(a0, a), at(a1, a), at(a1, e), at(a0, e)], n, [ca, da, de, ce]); else { const m = (a0 + a1) / 2, ma = mix(ca, SPOIL, k(a - .02)), me = mix(ce, SPOIL, k(e - .02)); s.add([at(a0, a), at(m, a), at(m, e), at(a0, e)], n, [ca, ma, me, ce]); s.add([at(m, a), at(a1, a), at(a1, e), at(m, e)], n, [ma, da, de, me]); } }
  } }
  // in lifts of four metres; rust runs down from everything that is screwed to the walls
  function shaft() {
    const nb = 27, lifts = [.0, -4, -8, -12, -D]; for (let i = 0; i < 4; i++) b.group(0, 0, 0, -i * H2, () => { const w = P.shaft[i * 4], s = sheet(), n = [1, 0, 0], X = -S, runs = new Map();
      for (let k = 0; k < 8; k++) { const at = Math.floor((k + .2 + .6 * rnd(i * 9 + k, 11)) * nb / 8), y = [-.3, -4, -8, -4, -.3, -.3, -8, -4][Math.floor(rnd(i * 9 + k, 12) * 8)]; runs.set(at, [y, 2.5 + 5.5 * rnd(i * 9 + k, 13), .62 + .35 * rnd(i * 9 + k, 14)]); }
      boards(s, (u, y) => [X, y, u], n, -S, S, nb, lifts, runs, i, y => 1 - .08 * clamp((-13.6 - y) / 2.4));
      for (const y of lifts.slice(1, -1)) s.add([[X + .01, y + .03, -S], [X + .01, y + .03, S], [X + .01, y - .03, S], [X + .01, y - .03, -S]], n, col('#4d463c'));
      for (let j = 0; j < 4; j++) for (let q = 0; q < 4; q++) { const y = -1.9 - j * 4, z = -S + 1.3 + q * 2.6; s.add([[X + .01, y - .05, z], [X + .01, y, z + .05], [X + .01, y + .05, z], [X + .01, y, z - .05]], n, col('#3d372f')); }      // where the ties of the boards went through
      for (let l = 1; l < 4; l++) for (const [y0, y1, k] of [[.10, .44, 1], [.52, .58, .9]]) { const c = mix(col(LEVEL[l - 1], k), CON, .2); s.add([[X + .012, y0 - l * 4, -S], [X + .012, y0 - l * 4, S], [X + .012, y1 - l * 4, S], [X + .012, y1 - l * 4, -S]], n, c); }      // a band of paint for every level, all the way round
      s.put(b, { surf: 'concrete', wear: .45, fr: w.fr }); b.group(-S, 0, 0, H2, () => piece(w, 'lip', 0, 0, 0, { s: [S * 2, 1, 1] }));
      if (i) b.sign(NUMBER[i - 1], 1.1, .94, -S - .012, -i * 4 + .62, S - W / 2, { ry: H2, bg: null });      // low: who comes down the stairs sees it under the lamp
    });
  }
  // the floor: a skin of concrete, darker in the corners; gratings over the drain; the desk, the door
  function bottom() {
    const s = sheet(), n = 6, y = -D + .004, at = k => -S + 2 * S * k / n, c = (i, j) => col('#b9b0a0', (i % n && j % n ? .95 : .68) + .12 * rnd(i, j + 40)), up = [0, 1, 0]; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) s.add([[at(i), y, at(j)], [at(i + 1), y, at(j)], [at(i + 1), y, at(j + 1)], [at(i), y, at(j + 1)]], up, [c(i, j), c(i + 1, j), c(i + 1, j + 1), c(i, j + 1)]);
    const q = N / 2 + .2; for (const [x0, z0, x1, z1] of [[-q - .12, -q - .12, q + .12, -q], [-q - .12, q, q + .12, q + .12], [-q - .12, -q, -q, q], [q, -q, q + .12, q]]) s.add([[x0, y + .008, z0], [x1, y + .008, z0], [x1, y + .008, z1], [x0, y + .008, z1]], up, mix(col(YELLOW), CON, .35)); s.put(b, { surf: 'concrete', wear: .6, fr: P.floor.fr });
    for (const z of [-3.3, -1.1, 1.1, 3.3]) lie(FLOOR, 2.1, .34, 4.55, -D + .02, z, H2); b.sign(BOTTOM, 1.7, .5, -S - .012, -D + .9, S - .92, { ry: H2, bg: null });
    b.group(0, -D, -S, 0, () => { piece(P.door, 'portal', 0, 0, 0); iron(P.door, 'blast', 0, 0, 0); b.sign(HAZARD, 2.9, .24, 0, 2.89, .122); b.sign(SHUT, 2.0, .30, 0, 2.00, .092, { bg: null }); });
  }
  function stairs() {
    for (let i = 0; i < 4; i++) b.group(0, -i * 4, 0, -i * H2, () => { const [, land, flight, rail] = P.shaft.slice(i * 4), x = -S + W / 2, z = S - W / 2;
      iron(flight, 'flight', -S, 0, 0); for (let j = 0; j < 16; j++) { const y = -.25 * (j + .5) + .01, Z = L / 2 - L * (j + .5) / 16 + .015; lie(TREAD, 1.2, .37, -S + .68, y, Z); under(TREAD, 1.2, .37, -S + .68, y - .004, Z); }
      iron(rail, 'handrail', -S + W, 0, 0); iron(land, 'landing', x, -.125, z); lie(FLOOR, 1.3, 1.3, x, .015, z); under(FLOOR, 1.3, 1.3, x, .01, z); if (i) iron(land, 'knees', x, -.125, z); });
    b.group(-S + W, .36, S - W / 2, H2, () => { piece(P.first, 'railrun', 0, 0, 0, { s: [W, 1, 1] }); for (const e of [-1, 1]) piece(P.first, 'railpost', e * (W / 2 - .03), -.34, 0, { s: [1, 1.44, 1] }); });
    piece(P.gang, 'gang', 0, UP, (S + N / 2) / 2 + .28); lie(FLOOR, 1.56, 1.25, 0, UP, 3.80); lie(FLOOR, 1.56, 1.25, 0, UP, 5.05); under(FLOOR, 1.56, 1.25, 0, UP - .004, 3.80); piece(P.step, 'step', 0, 0, S + .8); lie(FLOOR, 1.56, .6, 0, .15, S + .8);
    for (let i = 0; i < 4; i++) b.group(0, 0, 0, -i * H2, () => iron(P.shaft[i * 4], 'cage', ...LAMP(i)));
  }
  // what the platform runs along, and how it is tied to the walls: never across the stairs
  function rails() {
    for (const x of [-1, 1]) for (const z of [-1, 1]) { const o = { mirror: x > 0 }, X = x * (N / 2 + .15), Z = z * (N / 2 - .1); iron(P.floor, 'guide', X, -D, Z, { ...o, s: [1, D + .45, 1], tint: { iron: '#6a5245' } }); iron(P.floor, 'guidecap', X, .45, Z, o); }
    for (const [i, ys, len] of [[0, [-5.6, -9.4, -13.2], 1.8], [1, [-.9], 2.09], [2, [-1, -5.4, -13.2], 1.8], [3, [-.9], 2.09]]) b.group(0, 0, 0, -i * H2, () => { for (const y of ys) for (const z of [-1, 1]) iron(P.shaft[i * 4], 'tie', -S, y, z * (i % 2 ? N / 2 + .22 : N / 2 - .1), { s: [len, 1, 1] }); });
  }
  // pipes, cables and air: where nobody walks, or higher than a head
  function pipes() {
    const on = (i, z, f) => b.group(0, 0, 0, -i * H2, () => b.group(-S, 0, z, H2, () => f(P.shaft[i * 4]))), K = 1.45, pipe = (i, z, y0, y1) => on(i, z, w => { piece(w, 'risers', 0, y0, 0, { s: [K, y1 - y0, K], tint: { iron: OXIDE } }); piece(w, 'socket', 0, y0, 0, { s: K }); piece(w, 'socket', 0, y1, 0, { s: K }); for (let y = y0 + 1; y < y1 - .6; y += 2.9) piece(w, 'clamp_', 0, y, 0, { s: [K, 1, K] }); });
    const cable = (i, z, y0, y1, n = Math.round((y1 - y0) / 3)) => on(i, z, w => { for (let k = 0; k < n; k++) iron(w, 'tray', 0, lerp(y0, y1, k / n), 0, { s: [1.4, (y1 - y0) / n / 2, 1.4] }); piece(w, 'socket', 0, y1, 0, { s: [1, .8, 1] }); });
    pipe(0, -2.3, -13.3, -5.6); cable(0, .2, -D + 1.6, -5.0); cable(1, 2.2, -12.4, -6.6); pipe(2, -1.6, -7.2, -.9); pipe(3, -2.3, -10.4, -1.0); cable(3, 2.3, -9.6, -1.0);
    on(2, 1.5, w => { piece(w, 'duct', 0, -5.3, 0, { s: [1, 2.42, 1] }); piece(w, 'duct', 0, -2.88, 0, { s: [1, 2.42, 1] }); piece(w, 'ductend', 0, -5.3, 0); });
  }
  function collar() {
    P.bars.forEach(({ kerb, rail, x, z, len }, n) => { const ry = [0, 0, PI, H2, -H2][n], grow = [[0, 0], [0, .2], [.2, .2], [-.2, -.2], [-.2, 0]][n], a = -len / 2 - grow[0], e = len / 2 + grow[1], l = e - a, m = (a + e) / 2;      // at a corner one of the two goes on
      b.group(x, 0, z, ry, () => { piece(kerb, 'collar', m, 0, 0, { s: [l, 1, 1] }); const k = Math.max(1, Math.round(l / 1.9)); for (let i = 0; i < k; i++) { const X = a + l * (i + .5) / k; b.sign(HAZARD, l / k, .26, X, .065, .202); b.sign(HAZARD, l / k, .26, X, .065, -.202, { ry: PI }); }
        for (const [s, X] of [[-1, a], [1, e]]) if (n < 3 || n === 4 && s > 0) piece(kerb, 'collarend', X, 0, 0, { mirror: s < 0 });
        piece(rail, 'railrun', 0, .36, 0, { s: [len, 1, 1] }); const p = Math.max(1, Math.round(len / 2.3)); for (let i = 0; i <= p; i++) if (!(n === 3 && !(i % p)) && !(n === 4 && !i)) piece(rail, 'railpost', -len / 2 + len * i / p, .36, 0); }); });
    b.sign('DO NOT GO DOWN', 1.7, .42, -2.4, .62, E + .03, { bg: '#e0d6b8', fg: '#a5301f' });
  }
  function lids() {
    [-1, 1].forEach((s, n) => { const [body, ...feet] = P.lids[n], [thick, foot, ...rams] = P.more[n], o = { tint: { iron: '#6f6a5f' } };
      b.group(s * LID, 0, 0, 0, () => { b.group(0, -.05, 0, 0, () => b.group(0, 0, 0, -s * H2, () => {
        for (const m of [false, true]) { piece(body, 'lid', 0, 0, 0, { ...o, mirror: m }); piece(thick, 'plug', 0, 1.3, .385, { ...o, mirror: m }); }
        for (let i = 0; i < 5; i++) { b.sign(HAZARD, 1.99, .34, -3.98 + i * 1.99, 5.25, .395); b.sign(HAZARD, 1.99, .34, -3.98 + i * 1.99, 5.25, -.395, { ry: PI }); } b.sign(NINE, 1.95, 3.3, -2.2, 1.7, .79, { bg: null }); b.sign(NINE, 1.95, 3.3, 0, 1.55, -.385, { ry: PI, bg: null });
        const f = sheet(), g = sheet(); boards(f, (u, y) => [u, y, -.40], [0, 0, -1], -4.64, 4.64, 24, [5.24, 2.6, 0], new Map([[1, [5.24, 4.6, .8]], [5, [5.24, 2.2, .6]], [9, [5.24, 3.6, .7]], [16, [5.24, 5, .75]], [18, [2.7, 2.6, .6]], [22, [5.24, 3, .7]]]), 7 + n); f.put(b, { surf: 'concrete', wear: .5, fr: body.fr }); b.box(9.28, .05, .01, '#4d463c', 0, 2.58, -.404, { surf: 'concrete', fr: body.fr, big: false });
        boards(g, (u, y) => [u, y + 1.3, .805], [0, 0, 1], -4.24, 4.24, 24, [3.84, .16], new Map([[2, [3.84, 3, .7]], [6, [3.84, 2.2, .6]], [13, [3.84, 3.4, .75]], [17, [3.84, 1.8, .6]], [21, [3.84, 3.2, .7]]]), 9 + n); g.put(b, { surf: 'concrete', wear: .5, fr: thick.fr });
      }), { rz: -s * TILT });
      b.group(s * .72, 0, 0, s * H2, () => { piece(foot, 'axle', 0, 0, 0, { s: [9.4, 1, 1] }); for (const x of [-4.3, 0, 4.3]) piece(foot, 'hinge', x, 0, 0, o); });
      [-3.4, 3.4].forEach((z, i) => { b.group(s * 2.7, 0, z, 0, () => piece(feet[i], 'ramfoot', 0, 0, 0, o)); b.group(s * 2.7, .58, z, 0, () => b.group(0, 0, 0, s * H2, () => piece(rams[i], 'ram', 0, 0, 0, { tint: { iron: GREEN } })), { rz: s * .5586 }); }); }); });
  }
  // low and flat: a thick slab on top, a battered foot, hoods over the slits
  function hut() {
    b.kits.fab = b.kits.fab.filter(g => g.name !== 'workfit/sash_low'); for (const s of b.solids.slice(P.hut).filter(s => s.k === 'glass')) b.group(...s.p, Math.abs(s.q[1]) > .1 ? -H2 : 0, () => piece({ fr: b.solids.indexOf(s) }, 'slit', 0, -s.h / 2, .05, { s: [s.w, s.h, 1] })); b.sign(stencil('GUARD', '#2f2b26', 15), 1.5, .34, 15 + 1, F + 2.28, -13 + 1.975, { bg: null });
    const hx = 15, hz = -13, o = { tint: { con: '#9b9383' } }, w = { fr: P.hut + 1 }; piece(w, 'hutroof', hx, F + 2.7, hz, o); for (const [x, z, ry, l] of [[0, 2, 0, 5.2], [2.6, 0, H2, 4], [0, -2, PI, 5.2], [-2.6, 0, -H2, 4]]) b.group(hx + x, 0, hz + z, ry, () => { if (!ry) { for (const [a, e] of [[-2.6, -1.74], [-.66, 2.6]]) piece(w, 'hutfoot', (a + e) / 2, 0, 0, { ...o, s: [e - a, 1, 1] }); } else piece(w, 'hutfoot', 0, 0, 0, { ...o, s: [l + (Math.abs(ry) === H2 ? .2 : 0), 1, 1] }); piece(w, 'quoin', l / 2, .1, 0, { ...o, s: [1, F + 2.6, 1] }); });
    piece(w, 'hood', hx + 1, F + 1.97, hz + 2, { ...o, s: [2.1, 1, 1] }); piece(w, 'hood', hx - 1.2, F + 2.14, hz + 2, { ...o, s: [1.3, 1, 1] }); b.group(hx - 2.6, 0, hz, -H2, () => piece(w, 'hood', 0, F + 1.97, 0, { ...o, s: [2, 1, 1] })); for (const [x, h, k] of [[-.3, 1.6, .5], [2.2, 1.9, .6], [.1, 1.1, .4]]) run(w.fr, hx + x, F + 2.6, hz + 2.012, .22, h, '#9b9383', k);
    b.in(() => { b.group(hx + 2.38, 1.5, hz + 1, -H2, () => b.box(.98, .68, .05, '#4a3826', 0, -.04, 0, { surf: 'wood', wear: .4 })); b.box(4.8, .03, 3.6, '#d2ccb8', hx, F + 2.67, hz, { surf: 'concrete', wear: .3, fr: -1 }); }); for (const d of b.doors) d.look = 'workshop'; for (const t of b.things) if (t.t === 'switch') t.state.look = 'workshop';
  }
  function about() {
    for (const m of P.floods) piece(m, 'flood', m.x, 0, m.z); const m = P.mast, s = P.name; piece(m, 'signpost', m.x, .1, m.z, { s: [1, 5.8, 1], tint: { iron: '#7b7d76' } }); piece(null, 'signfoot', m.x, 0, m.z);
    b.group(m.x, 6, m.z, H2, () => { piece(s, 'signbox', 0, 0, 0, { tint: { iron: '#7b7d76' } }); for (const ry of [0, PI]) b.group(0, 0, 0, ry, () => b.sign('OLD SILO', 3, 1, 0, .1, .115, { bg: dk, fg: '#e8d9a0', lit: true })); });
    P.fence.forEach(([lean, whole], i) => { const x = -23 + i * 3.8, z = -22.6; b.group(x, 0, z, 0, () => piece(null, 'fencepost', 0, 0, 0), { rx: lean * 1.2 }); if (!whole || i === 12) return; for (const h of [.7, 1.6]) piece(null, 'wire', x + 1.9, h - .04 * rnd(i, h * 9), z + .07 + h * .05 * (lean + P.fence[i + 1][0]), { s: [3.8, 1, 1] }); piece(null, 'wire', x + 1.9, 2.24, z - .28, { s: [3.8, 1, 1] }); });
  }
  // from hundreds of metres away
  function far() {
    b.far(R * 2, .3, R * 2, '#8f887b', 0, -.26, 0); for (const s of [-1, 1]) { b.far(.8, 5.6, 10, '#8a8274', s * LID, -.05, 0, { rz: -s * TILT }); b.far(.42, 4, 8.8, '#8a8274', s * (LID - .298), 1.28, 0, { rz: -s * TILT }); } for (const m of P.floods) b.far(.24, 7.4, .24, OXIDE, m.x, 0, m.z); b.far(.28, 6, .28, '#7b7d76', P.mast.x, 0, P.mast.z); b.far(.3, 1.2, 3.2, dk, P.mast.x, 6, P.mast.z);
  }
}
