// Things passengers fiddle with: hands, the tin radio, straps, wipers, the roadside hand-out arm. Shapes only.
import * as T from 'three';
import { posed, POSE } from './hands.js';
import { kit, MAT, PI, TAU, group, lerp, clamp, vnoise, fbm, hash } from '../lib.js';

const C = { hide: '#c98a3c', hide2: '#a86c2b', cuff: '#7d3a2c', stitch: '#ead9b0', tin: '#7f8f7a', tin2: '#5d6b5b', cream: '#eadfc4', ink: '#2a2320', iron: '#4a4440', steel: '#a8a298', rust: '#8a4c2a', red: '#c2452f', web: '#8f8a5a', web2: '#6d6943', brick: '#b0563a', wood: '#8f623a', paper: '#efe4c6', card: '#b98a55', card2: '#a07342', foot: '#c4633f', rib: '#2b2725', amber: '#ffb52e', copper: '#bd7244', mint: '#8fc4ae' };
const V = (...a) => new T.Vector3(...a);
const zone = (o, z, data) => { o.userData.zone = z; Object.assign(o.userData, data); return o; };
const ghost = o => { o.traverse(x => { x.userData.ghost = true; }); return o; };
const rod = (K, a, b, r, c, seg = 7, r1 = r) => { const A = V(...a), B = V(...b), l = A.distanceTo(B), g = new T.CylinderGeometry(r1, r, l, seg); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(V(0, 1, 0), B.clone().sub(A).normalize())); g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2); return K.add(g, c); };
const pill = (K, a, b, r, c) => { rod(K, a, b, r, c, 8); K.ball(r, c, ...a, 1, 8); K.ball(r, c, ...b, 1, 8); };

/* ---------- a bare hand. Wrist at the origin, fingers along -z (away from the eye), palm down. side 1 = right ---------- */
export function hand(pose = 'grip', side = 1) { const m = new T.Mesh(posed(side, POSE[pose] || POSE.grip, { cell: .0023, elbow: [0, 0, -.3] }).translate(0, 0, .052).rotateY(PI), MAT.skin); m.receiveShadow = true; return ghost(m); }

/* ---------- the wheel strap: a webbing loop with a ratchet, and the brick that drives ---------- */
export function strap() { const K = kit(); K.tube([[-.17, .07, .012], [-.05, -.02, .022], [.02, -.16, .03], [.05, -.34, -.12]], .012, p => (p.y * 60 | 0) % 3 ? C.web : C.web2, 18, 5); K.tube([[.17, .06, .012], [.08, -.04, .026], [.02, -.17, .034], [.05, -.34, -.12]], .012, p => (p.y * 60 | 0) % 3 ? C.web : C.web2, 18, 5); K.box(.055, .07, .03, C.red, .02, -.16, .04, 0, 0, .2); K.box(.07, .012, .04, C.steel, .03, -.12, .055, .4, 0, .2); for (const s of [-1, 1]) K.torus(.022, .009, C.web2, s * .17, .065, .004, 0, PI / 2, 0, 8); return ghost(K.mesh('matte', false)); }
export function brick() { const K = kit(); K.box(.1, .066, .2, p => vnoise(p.x * 40, p.z * 40 + p.y * 30, 3) > .72 ? '#8e4029' : C.brick, 0, 0, 0); for (const z of [-.055, 0, .055]) K.cyl(.016, .016, .068, '#5e2b1c', 0, 0, z, 0, 0, 0, 8); return ghost(K.mesh('matte', false)); }

/* ---------- radio: slides into the hole in the dashboard (radio_slot() in tools/forge/car.py), its face at z 0. dial() turns, needle slides over the names of the stations ---------- */
let dialTex;
function dialFace() { if (dialTex) return dialTex; const c = document.createElement('canvas'); c.width = 512; c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#f7c35c'; x.fillRect(0, 0, 512, 64); x.fillStyle = x.strokeStyle = '#4b2410'; x.lineWidth = 4; for (let i = 0; i <= 50; i++) x.fillRect(16 + i * 9.600 - 1, 64 - (i % 5 ? 10 : 18), i % 5 ? 2 : 4, 18); x.font = '800 30px "DIN Condensed","Bahnschrift","Arial Narrow",sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; ['KRAL', 'SÜPER', 'JOY', 'POWER', 'HABER'].forEach((n, i) => { x.fillText(n, 16 + 48 + i * 96, 24, 84); if (i) x.fillRect(16 + i * 96 - 2, 6, 4, 58); });      // the five stations of mods/sound.js
   dialTex = new T.CanvasTexture(c); dialTex.colorSpace = T.SRGBColorSpace; return dialTex; }
export function radio() {
  const g = new T.Group(), K = kit(), M = kit(), P = kit();
  // a tin box with a lid that is screwed on, cooling slots, the plug behind; in front a bright frame round a dark plate
  K.box(.180, .056, .106, p => vnoise(p.x * 26, p.y * 30 + p.z * 9, 5) > .72 ? C.rust : C.tin, 0, 0, -.057); K.box(.184, .004, .100, C.tin2, 0, .029, -.058); for (let i = -4; i <= 4; i++) K.box(.003, .0015, .05, '#1b1a18', i * .016, .0315, -.062); for (const s of [1, -1]) for (const z of [-.02, -.095]) M.cyl(.003, .003, .002, C.steel, s * .084, .0315, z, 0, 0, 0, 8); K.box(.034, .020, .012, '#1f1d1b', -.05, 0, -.115); K.tube([[-.05, 0, -.118], [-.045, -.01, -.130], [-.02, -.02, -.128]], .004, C.red, 8, 5); M.cyl(.006, .006, .012, C.steel, .05, .006, -.114, PI / 2, 0, 0, 8);
  P.box(.186, .062, .006, '#211f1d', 0, 0, -.001); for (const [w, h, x, y] of [[.190, .0035, 0, .0308], [.190, .0035, 0, -.0308], [.0035, .065, .0935, 0], [.0035, .065, -.0935, 0]]) M.box(w, h, .009, '#d6d1c4', x, y, 0);
  for (const s of [1, -1]) { M.torus(.0185, .0016, '#cfc9ba', s * .0735, .004, .003, 0, 0, 0, 22); for (let i = 0; i < 11; i++) { const q = -2.3 + i * .46; P.box(.0009, .0032, .0006, C.cream, s * .0735 + Math.sin(q) * .0215, .004 + Math.cos(q) * .0215, .0024, 0, 0, -q); } }
  for (let i = 0; i < 5; i++) { P.box(.0165, .0092, .009, i === 2 ? '#a8402c' : C.cream, -.040 + i * .020, -.0195, .0055); P.box(.0165, .0012, .0015, '#8d8469', -.040 + i * .020, -.0195, .0102); M.box(.0185, .0110, .002, '#b9b3a4', -.040 + i * .020, -.0195, .0018); }
  for (const [w, h, x, y] of [[.1075, .0022, 0, .0225], [.1075, .0022, 0, .0010], [.0022, .0235, .0535, .0118], [.0022, .0235, -.0535, .0118]]) M.box(w, h, .007, '#d6d1c4', x, y, .0030);
  g.add(K.mesh('part', false), P.mesh('plastic', false), M.mesh('chrome', false));
  const lit = new T.Mesh(new T.PlaneGeometry(.104, .0185), new T.MeshBasicMaterial({ map: dialFace(), toneMapped: false })); lit.position.set(0, .0118, .0026); g.add(lit); const pane = new T.Mesh(new T.PlaneGeometry(.104, .0195), MAT.glass); pane.position.set(0, .0118, .0050); pane.renderOrder = 2; g.add(pane);
  const N = kit(); N.box(.0014, .0185, .0008, '#e2331c', 0, 0, 0); const needle = N.mesh('glow', false); needle.position.set(0, .0118, .0036); g.add(needle);
  const cap = (r, h, c) => { const k = kit(), m = kit(); k.lathe([[r * 1.0, 0], [r, h * .55], [r * .86, h * .72], [r * .84, h], [.0001, h * 1.02]], c, 0, 0, 0, PI / 2, 0, 0, 20); for (let i = 0; i < 18; i++) { const a = i / 18 * TAU; k.box(r * .12, r * .12, h * .5, c, Math.cos(a) * r, Math.sin(a) * r, h * .28, 0, 0, a); } m.cyl(r * .70, r * .70, .0012, '#d6d1c4', 0, 0, h * 1.03, PI / 2, 0, 0, 18); k.box(r * .14, r * .62, .002, C.cream, 0, r * .42, h * 1.05); return group(k.mesh('plastic', false), m.mesh('chrome', false)); };
  const dial = cap(.0145, .017, '#26221f'), vol = cap(.0145, .017, '#26221f'); dial.position.set(.0735, .004, .002); vol.position.set(-.0735, .004, .002); g.add(dial, vol);
  g.traverse(o => { if (o.isMesh) o.userData.zone = 'radio'; }); vol.traverse(o => { o.userData.zone = 'volume'; }); return Object.assign(g, { ui: { lit, needle, dial, vol } });
}
export const dialX = v => lerp(-.0485, .0485, clamp(v / 100));

/* ---------- the bent wire: aerial, coat hook, best friend ---------- */
export function wire() { const M = kit(); M.tube([[0, 0, 0], [0, 0, .2], [.012, .01, .4], [-.01, -.004, .62], [0, .02, .8], [.03, .08, .86], [.075, .06, .85], [.07, .005, .82]], .0045, C.steel, 34, 6); M.tube([[0, 0, -.02], [.05, 0, -.01], [.06, 0, .06], [.012, 0, .11]], .0045, C.steel, 14, 6); const K = kit(); K.cyl(.008, .008, .09, C.red, 0, 0, .15, PI / 2, 0, 0, 7); K.box(.02, .001, .05, C.cream, .01, .012, .6, .2, .3, 0); return group(M.mesh('metal'), K.mesh('matte')); }

/* ---------- bits that roll about on the dash ---------- */
export function toy(kind) {
  const K = kit(); if (kind === 'marble') { K.ball(.013, p => Math.sin(p.x * 260 + p.y * 200) > .35 ? '#e8efe6' : '#2f7f93', 0, 0, 0, 1, 14); return Object.assign(K.mesh('paint', false), { r: .013, roll: .25 }); }
  if (kind === 'nut') { K.add(new T.TorusGeometry(.011, .0065, 4, 6), C.steel, 0, 0, 0, PI / 2); return Object.assign(K.mesh('metal', false), { r: .0165, roll: 2.4, low: .0062 }); }
  if (kind === 'cube') { K.box(.022, .022, .022, C.cream, 0, 0, 0); for (const [x, y, z] of [[0, 1, 0], [1, .4, .4], [1, -.4, -.4], [.4, .4, 1], [-.4, -.4, 1], [0, 0, 1], [-1, 0, 0]]) K.box(x ** 2 === 1 ? .002 : .005, y ** 2 === 1 ? .002 : .005, z ** 2 === 1 ? .002 : .005, C.ink, x * .0112, y * .0112, z * .0112); return Object.assign(K.mesh('matte', false), { r: .0155, roll: 3.4, low: .011 }); }
  // the snail on a spring: its head keeps nodding long after the bump
  K.ball(.02, p => (Math.atan2(p.y, p.z) * 5 + Math.hypot(p.y, p.z) * 420) % 3 < 1.2 ? C.red : C.mint, 0, .021, -.004, [.62, 1, 1], 14); K.ball(.012, C.cream, 0, .007, .008, [.8, .5, 2.2], 10); const H = kit(); H.tube([[0, 0, 0], [.004, .008, 0], [-.004, .014, 0], [.003, .02, 0], [0, .027, 0]], .0014, C.steel, 14, 4); H.ball(.011, C.cream, 0, .034, .003, [1, .85, 1.15], 12); for (const s of [-1, 1]) { H.cyl(.0012, .0012, .014, C.cream, s * .005, .046, .003, 0, 0, -s * .3, 5); H.ball(.003, C.ink, s * .0072, .0535, .003, 1, 7); }
  const head = H.mesh('matte', false); head.position.set(0, .01, .026); const g = group(K.mesh('matte', false), head); return Object.assign(g, { r: .03, fixed: true, head });
}

/* ---------- the arm that carries a wiper blade (screenfilm.js), one metre long and stretched, or the cap it turns on ---------- */
export function wiper(cap) { const K = kit(); if (cap) K.cyl(.011, .013, .016, '#1b1817', 0, 0, 0, 0, 0, 0, 12).cyl(.006, .006, .02, C.steel, 0, .003, 0, 0, 0, 0, 8); else K.cyl(.0035, .0065, 1, C.ink, 0, 0, 0, 0, 0, 0, 6); return ghost(K.mesh('matte', false)); }

/* ---------- what hangs out from under the dash when something gives up ---------- */
export function hoseLoop() { const K = kit(); K.tube([[-.17, .06, -.05], [-.13, -.03, .015], [0, -.075, .035], [.13, -.03, .015], [.17, .06, -.05]], .021, p => Math.abs(p.x * 32 % 1) < .28 ? '#3a3431' : C.rib, 26, 9); for (const s of [-1, 1]) K.torus(.023, .005, C.steel, s * .145, -.005, 0, 0, PI / 2, .5, 12); const m = K.mesh('rubber', false); m.userData.zone = 'fix'; const H = kit(); H.ball(.0085, '#0b0908', 0, 0, 0, [1.4, .7, .5], 8); for (let i = 0; i < 3; i++) H.box(.003, .02, .002, '#0b0908', 0, 0, .002, 0, 0, i * 1.1 + .5); const hole = ghost(H.mesh('matte', false)); return Object.assign(group(m, hole), { hole }); }
export function cable() { const K = kit(), M = kit(); K.tube([[.13, .12, -.05], [.1, .02, 0], [.03, .02, .03], [0, 0, .02]], .011, C.red, 18, 8); K.tube([[-.13, .12, -.05], [-.12, -.01, 0], [-.07, -.03, .02]], .011, C.rib, 14, 8); M.cyl(.017, .02, .04, '#8d8a86', -.045, -.03, .02, 0, 0, 0, 10); M.box(.05, .016, .03, C.copper, -.045, -.05, .02); for (const s of [-1, 1]) M.box(.03, .005, .013, C.copper, -.012, s * .006, .02, 0, 0, s * .25); const g = group(K.mesh('rubber', false), M.mesh('metal', false)); g.traverse(o => { o.userData.zone = 'fix'; }); return g; }
export function crank() { const K = kit(), M = kit(); K.cyl(.05, .05, .05, C.tin2, 0, 0, -.03, PI / 2, 0, 0, 14); K.cyl(.036, .036, .06, C.copper, 0, 0, -.03, PI / 2, 0, 0, 12); M.cyl(.008, .008, .06, C.steel, 0, 0, 0, PI / 2, 0, 0, 8); const A = kit(); A.box(.018, .085, .008, C.steel, 0, .035, .028); A.cyl(.013, .015, .06, C.wood, 0, .072, .06, PI / 2, 0, 0, 9); const arm = A.mesh('matte', false), g = group(K.mesh('matte', false), M.mesh('metal', false), arm); g.traverse(o => { o.userData.zone = 'fix'; }); return Object.assign(g, { arm }); }

/* ---------- filler: a neck and a cap on a chain, for cars that do not bring their own ---------- */
export function filler() { const M = kit(); M.torus(.034, .008, C.steel, 0, 0, .004, 0, 0, 0, 18); M.cyl(.03, .03, .03, '#120f0e', 0, 0, -.012, PI / 2, 0, 0, 14); const neck = M.mesh('metal', false), K = kit(); K.cyl(.038, .04, .022, C.red, 0, 0, 0, PI / 2, 0, 0, 12); K.box(.066, .012, .014, C.cream, 0, 0, .014); const cap = K.mesh('matte', false); for (const m of [neck, cap]) m.userData.zone = 'filler'; return Object.assign(group(neck, cap), { cap }); }

/* ---------- the roadside hand-out. A clay foot, a bellows body, a tin umbrella, one amber eye.
   It reaches along -x. ui: { lamp, hat, body, arm, fore, claw } ---------- */
export function handout() {
  const g = new T.Group(), F = kit(), M = kit();
  F.cyl(.2, .3, .34, p => vnoise(p.x * 9, p.y * 9 + p.z * 7, 2) > .7 ? '#a24e30' : C.foot, 0, .17, 0, 0, 0, 0, 8); F.cyl(.23, .23, .05, C.cream, 0, .35, 0, 0, 0, 0, 8); for (let i = 0; i < 4; i++) F.box(.09, .06, .09, C.iron, Math.cos(i * PI / 2 + .4) * .27, .03, Math.sin(i * PI / 2 + .4) * .27, 0, i, 0); g.add(F.mesh('flat'));
  const body = new T.Group(), B = kit(); for (let i = 0; i < 9; i++) { B.cyl(.085, .12, .05, C.rib, 0, .02 + i * .095, 0, 0, 0, 0, 12); B.cyl(.12, .085, .045, '#3b3532', 0, .067 + i * .095, 0, 0, 0, 0, 12); } body.add(B.mesh('rubber')); body.position.y = .37; g.add(body);
  const top = new T.Group(); top.position.y = .9; body.add(top); M.cyl(.13, .13, .12, C.mint, 0, .02, 0, 0, 0, 0, 14); M.torus(.13, .012, C.steel, 0, .08, 0, PI / 2, 0, 0, 18); M.cyl(.012, .012, .42, C.steel, .03, .28, 0); top.add(M.mesh('paint'));
  const hat = kit(); hat.add(new T.ConeGeometry(.36, .14, 9, 1, true), p => (Math.floor((Math.atan2(p.x, p.z) + PI) / TAU * 9) % 2 ? C.red : C.cream), 0, 0, 0); hat.ball(.022, C.steel, 0, .075, 0, 1, 8); const ht = hat.mesh(new T.MeshStandardMaterial({ vertexColors: true, roughness: .7, side: T.DoubleSide, flatShading: true })); ht.position.set(.03, .52, 0); top.add(ht);
  const E = kit(); E.cyl(.05, .062, .07, C.ink, -.1, .16, 0, 0, 0, PI / 2, 12); E.torus(.052, .009, C.steel, -.135, .16, 0, 0, PI / 2, 0, 14); E.cyl(.012, .012, .12, C.steel, -.05, .1, 0, 0, 0, .8, 6); top.add(E.mesh('matte')); const L = kit(); L.ball(.043, '#ffffff', 0, 0, 0, [.7, 1, 1], 12); const lamp = new T.Mesh(L.geo(), new T.MeshBasicMaterial({ color: C.amber, toneMapped: false })); lamp.position.set(-.132, .16, 0); top.add(lamp);
  const strut = (l, c) => { const k = kit(); for (const s of [-1, 1]) k.box(l, .026, .014, c, -l / 2, 0, s * .035); for (let i = 1; i < 4; i++) k.box(.02, .02, .07, C.steel, -l * i / 4, 0, 0); k.cyl(.034, .034, .1, C.iron, 0, 0, 0, PI / 2, 0, 0, 10); k.cyl(.006, .006, l * .8, C.steel, -l / 2, .034, 0, 0, 0, PI / 2, 5); return k.mesh('paint'); };
  const arm = new T.Group(), fore = new T.Group(), claw = new T.Group(); top.add(arm); arm.add(strut(.52, C.mint), fore); fore.position.x = -.52; fore.add(strut(.42, C.cream), claw); claw.position.x = -.42;
  const W = kit(); W.cyl(.05, .02, .05, C.red, 0, -.05, 0, 0, 0, 0, 12); W.cyl(.03, .03, .04, C.iron, 0, -.01, 0, 0, 0, 0, 10); for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + .5; W.tube([[Math.cos(a) * .03, -.05, Math.sin(a) * .03], [Math.cos(a) * .085, -.09, Math.sin(a) * .085], [Math.cos(a) * .075, -.15, Math.sin(a) * .075], [Math.cos(a) * .03, -.175, Math.sin(a) * .03]], .006, C.steel, 9, 5); } claw.add(W.mesh('matte'));
  const box = parcel(); box.position.y = -.3; claw.add(box); return Object.assign(g, { ui: { body, top, hat: ht, lamp, arm, fore, claw, box } });
}
export function parcel(seed = 1) {
  const K = kit(), w = .32, h = .24, d = .26; K.box(w, h, d, p => vnoise(p.x * 13, p.z * 13 + p.y * 11, seed) > .74 ? C.card2 : C.card, 0, 0, 0); K.box(w + .004, .05, d + .004, '#d8b98a', 0, .02, 0); K.box(.012, h + .012, d + .012, C.red, .03, 0, 0); K.box(w + .012, h + .012, .012, C.red, 0, 0, -.02); for (const s of [-1, 1]) K.torus(.026, .006, C.red, .03 + s * .024, h / 2 + .014, -.02, PI / 2 - .5, 0, 0, 9);
  K.box(.09, .06, .002, C.cream, -.08, .05, d / 2 + .003); K.box(.05, .006, .002, C.ink, -.085, .06, d / 2 + .0045); K.box(.06, .006, .002, C.ink, -.08, .045, d / 2 + .0045); K.cyl(.017, .017, .002, C.cuff, -.055, -.055, d / 2 + .003, PI / 2, 0, 0, 12); return K.mesh('matte');
}

/* ---------- marks that swinging and throwing leave on roadside metal ---------- */
// Four scuffs in one picture: a smudge drawn out along x (the way the thing was going), scratches, and a crumbled chip with a few hairline cracks in the middle
let scuffs = null; export function scuffTex() {
  if (scuffs) return scuffs; const N = 256, cv = document.createElement('canvas'); cv.width = cv.height = N * 2; const g = cv.getContext('2d'), I = g.createImageData(N, N), D = I.data;
  for (let k = 0; k < 4; k++) {
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const X = x / N * 2 - 1, Y = y / N * 2 - 1, r = Math.hypot(X, Y), s = k * 37 + 5, big = fbm(X * 2.6 + s, Y * 2.6, s), fine = clamp(fbm(X * 21 + s, Y * 21, s, 5) * 1.5 - .22), rag = fbm(X * 7 + s, Y * 7, s + 3), line = vnoise(X * 3.2 + s, Y * 46, s + 1);
      const smear = clamp(1 - Math.hypot(X * 1.12, Y * 1.75) - (big - .5) * 1.1) * (.55 + fine * .6), scratch = clamp((line - .66) * 5) * clamp(1.05 - Math.hypot(X * 1.05, Y * 2.1)) * clamp(big * 2.2 - .5);
      const edge = .19 + (rag - .47) * .75 + (fine - .5) * .10, chip = clamp((edge - Math.hypot(X * .85, Y * 1.1)) * 14), lip = chip * (1 - chip) * 4 * clamp(.55 - Y * 3), i = (y * N + x) * 4;
      let c = lerp(34, 122, scratch * .7), al = Math.max(smear * .5, scratch * .42) * clamp((1 - r) * 5); c = lerp(c, 62 + fine * 92, chip); al = lerp(al, .84, chip); c = lerp(c, 16, lip * .8); al = Math.max(al, lip * .6);
      D[i] = c * 1.03; D[i + 1] = c * .97; D[i + 2] = c * .89; D[i + 3] = 255 * clamp(al);
    }
    const ox = k % 2 * N, oy = (k >> 1) * N; g.putImageData(I, ox, oy); g.save(); g.translate(ox + N / 2, oy + N / 2); g.lineCap = 'round';
    for (let i = 0; i < 4 + k % 2; i++) { let w = i / (4 + k % 2) * TAU + hash(i, k, 3) * 1.1, x = Math.cos(w) * 17, y = Math.sin(w) * 17; const n = 3 + Math.floor(hash(i, k, 4) * 5); for (let j = 0; j < n; j++) { w += (hash(i, j, k + 9) - .5) * 1.1; const l = 5 + hash(j, i, k + 20) * 9, u = x + Math.cos(w) * l, v = y + Math.sin(w) * l; g.strokeStyle = `rgba(22,18,15,${.6 * (1 - j / n)})`; g.lineWidth = 2 * (1 - j / n) + .5; g.beginPath(); g.moveTo(x, y); g.lineTo(u, v); g.stroke(); x = u; y = v; } } g.restore();
  }
  scuffs = new T.CanvasTexture(cv); scuffs.colorSpace = T.SRGBColorSpace; scuffs.anisotropy = 8; return scuffs;
}
export const scuffGeo = k => { const g = new T.PlaneGeometry(1, 1), U = g.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, (U.getX(i) + k % 2) / 2, (U.getY(i) + (k >> 1)) / 2); return g; };
export const flame = () => { const K = kit(); K.add(new T.ConeGeometry(.06, .22, 6), p => p.y > .04 ? '#ffd24a' : p.y > -.05 ? '#ff8a1f' : '#ff4a12', 0, .11, 0); return K.geo(); };
