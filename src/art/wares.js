// Models of the eight strange goods. Each is a few named parts, geometry cached per kind, damage stage and variant.
import * as T from 'three';
import { kit, MAT, rng, vnoise, PI, TAU } from '../lib.js';
import { C, worn } from './robots.js';

const std = o => new T.MeshStandardMaterial({ vertexColors: true, ...o }), basic = o => new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false, ...o });
// only glass-like and glowing things get materials of their own
export const M = {
  jelly: std({ roughness: .12, metalness: .05, transparent: true, opacity: .84, emissive: '#3a0604' }),
  cloud: std({ roughness: 1, emissive: '#10131c' }), cloudLit: std({ roughness: 1, emissive: '#8fa6e8' }), bolt: basic({}),
  egg: std({ roughness: .55, emissive: '#ff7a22', emissiveIntensity: .12 }),
  mirror: std({ metalness: .82, roughness: .09, emissive: '#1b2024' }), flash: basic({ color: '#ffd9a0', transparent: true, opacity: .9, depthWrite: false }),
};
const mix = (a, b, k) => '#' + new T.Color(a).lerp(new T.Color(b), k).getHexString();
const mottle = (a, b, f, s = 1) => p => mix(a, b, vnoise(p.x * f + p.z * f * .7, p.y * f + p.z * f * .5, s));
// knock hollows into a surface: the same trick for dented bronze and chipped stone
function dent(g, r, n, rad, deep) {
  const p = g.attributes.position, v = new T.Vector3(), c = new T.Vector3(); g.computeBoundingSphere(); const mid = g.boundingSphere.center, R = g.boundingSphere.radius;
  for (let d = 0; d < n; d++) { c.fromBufferAttribute(p, Math.floor(r() * p.count)); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const q = v.distanceTo(c) / (R * rad); if (q < 1) { v.lerp(mid, (1 - q * q) * deep); p.setXYZ(i, v.x, v.y, v.z); } } }
  g.computeVertexNormals(); return g;
}
// a jagged line of thin slivers on a plane facing z, or wrapped on a round side when R is given
function crack(k, r, x, y, z, len, col, t = .006, R = 0, a0 = 0) {
  let a = r() * TAU;
  for (let i = 0; i < 7; i++) { a += (r() - .5) * 1.5; const l = len / 7, nx = x + Math.cos(a) * l, ny = y + Math.sin(a) * l, mx = (x + nx) / 2, my = (y + ny) / 2;
    if (R) { const u = a0 + mx / R; k.box(l * 1.15, t, t, col, Math.sin(u) * R, my, Math.cos(u) * R, 0, u, a); } else k.box(l * 1.15, t, .003, col, mx, my, z, 0, 0, a); x = nx; y = ny; }
}
const rod = (k, a, b, r0, r1, col, seg = 8) => { const d = new T.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = d.length(), g = new T.CylinderGeometry(r1, r0, L, seg); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize())); return k.add(g, col, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); };
const straw = (k, r, n, rad, y, h) => { for (let i = 0; i < n; i++) { const a = r() * TAU, q = rad * (.55 + r() * .45); k.box(.09 + r() * .07, .006, .008, mix('#c9a95a', '#86692f', r()), Math.cos(a) * q, y + r() * h, Math.sin(a) * q, (r() - .5) * .7, -a + PI / 2 + (r() - .5) * .9, (r() - .5) * .7); } };

// every maker returns [name, geometry, material, position]
const PARTS = {
  bell(st, r) {
    const f = kit(), wd = mottle('#6d4f31', '#41301f', 9);
    f.box(.92, .14, .66, wd, 0, -.43, 0);
    for (const s of [-1, 1]) { const lean = s * st * .025 * r(); f.box(.085, .84, .11, wd, s * .405, .04, 0, 0, 0, lean); for (const z of [-1, 1]) if (!(st > 1 && s > 0 && z > 0)) rod(f, [s * .405, -.37, z * .3], [s * .405, .08, z * .04], .028, .028, wd); else rod(f, [s * .405, -.37, z * .3], [s * .43, -.2, z * .22], .028, .012, '#c9a26a'); f.box(.1, .03, .13, C.dark, s * .405, .34, 0).box(.11, .025, .13, C.rust, s * .405, -.34, 0); }
    f.box(.98, .11, .14, wd, 0, .445, 0, 0, 0, st * .018); for (const x of [-.16, .16]) f.box(.035, .13, .16, C.dark, x, .445, 0);
    const b = kit(), bronze = p => { const u = vnoise(p.x * 9 + p.z * 4, p.y * 7 + p.z * 9, 5); return u > .68 - st * .05 ? mix('#587a66', '#6f9380', u) : mix('#9a7132', '#5d431f', vnoise(p.x * 17, p.y * 13 + p.z * 11, 2)); };
    const g = new T.LatheGeometry([[0, 0], [.1, -.005], [.15, -.05], [.165, -.15], [.18, -.28], [.215, -.39], [.27, -.47], [.295, -.51], [.29, -.535], [.255, -.53], [.21, -.45], [.15, -.3], [.12, -.1], [0, -.06]].map(p => new T.Vector2(p[0], p[1] - .09)), 28);
    b.add(st ? dent(g, r, st * 2, .22, .13) : g, bronze).torus(.262, .012, bronze, 0, -.55, 0, PI / 2, 0, 0, 28).torus(.178, .008, bronze, 0, -.36, 0, PI / 2, 0, 0, 28).torus(.055, .02, C.dark, 0, -.055, 0, 0, 0, 0).box(.04, .07, .06, C.dark, 0, -.02, 0);
    rod(b, [0, -.18, 0], [0, -.55, 0], .014, .014, C.dark); b.ball(.045, C.dark, 0, -.56, 0);
    if (st > 1) for (let i = 0; i < st - 1; i++) { const a = r() * .8 - .4 + i * 2.4; let y = -.62, u = a; for (let j = 0; j < 4 + st; j++) { const ny = y + .055, R = .295 - (y + .62) * .36 - (j > 1 ? .04 : 0), nu = u + (r() - .5) * .35; b.box(.011, .07, .016, '#140e08', Math.sin(u) * R, y + .025, Math.cos(u) * R, 0, u, (nu - u) * -.8); y = ny; u = nu; } }
    return [['frame', f.geo(), MAT.matte], ['bell', b.geo(), MAT.metal, [0, .46, 0]]];
  },
  jelly(st, r) {
    const p = kit(); p.lathe([[0, 0], [.2, 0], [.25, .02], [.31, .05], [.315, .062], [.295, .062], [.245, .038], [0, .032]], mottle('#d8d2c2', '#b5ac97', 8), 0, -.21, 0, 0, 0, 0, 28).torus(.303, .004, '#3d5a80', 0, -.147, 0, PI / 2, 0, 0, 32);
    const g = new T.CylinderGeometry(.14, .235, .33, 36, 8), a = g.attributes.position, bites = Array.from({ length: st * 2 }, () => { const u = r() * TAU; return new T.Vector3(Math.sin(u) * .19, .05 + r() * .13, Math.cos(u) * .19); }), v = new T.Vector3();
    for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); const u = Math.atan2(v.x, v.z), rib = 1 + Math.cos(u * 10) * .09; v.x *= rib; v.z *= rib; if (v.y > .16) v.y += Math.hypot(v.x, v.z) < .01 ? .02 : 0; for (const b of bites) { const q = Math.hypot(v.x - b.x, v.y - b.y, v.z - b.z) / .13; if (q < 1) { v.x *= 1 - (1 - q) * .75; v.z *= 1 - (1 - q) * .75; v.y -= (1 - q) * .06; } } if (st > 2 && v.y > 0) v.y *= .6; a.setXYZ(i, v.x, v.y + .165, v.z); }
    g.computeVertexNormals(); const j = kit(); j.add(g, q => mix('#7c120f', '#d8402a', Math.min(1, q.y / .34 + vnoise(q.x * 20, q.z * 20 + q.y * 14, 4) * .3)));
    for (let i = 0; i < 6; i++) { const u = r() * TAU; j.ball(.018, '#e8b04a', Math.sin(u) * .08, .05 + r() * .18, Math.cos(u) * .08, 1, 8); }
    for (let i = 0; i < st * 4; i++) { const u = r() * TAU, q = .2 + r() * .09; p.ball(.02 + r() * .018, '#a3231a', Math.sin(u) * q, -.16, Math.cos(u) * q, [1, .5, 1], 8); }
    return [['plate', p.geo(), MAT.paint], ['jelly', j.geo(), M.jelly, [0, -.178, 0]]];
  },
  storm(st, r, X) {
    const b = kit(), wd = mottle('#5d422b', '#372619', 11); b.cyl(.245, .26, .13, wd, 0, -.305, 0, 0, 0, 0, 20).torus(.252, .009, '#8a6a34', 0, -.26, 0, PI / 2, 0, 0, 28).torus(.262, .009, '#8a6a34', 0, -.355, 0, PI / 2, 0, 0, 28);
    b.cyl(.15, .15, .06, worn('#77736a', .8, .6), 0, .315 - (st > 2 ? .015 : 0), 0, 0, 0, st > 2 ? .1 : 0, 20).ball(.035, C.rust, 0, .355, 0).torus(.155, .008, C.dark, 0, .28, 0, PI / 2, 0, 0, 24);
    for (const s of [-1, 1]) rod(b, [s * .25, -.26, 0], [s * .165, .31, 0], .008, .008, C.dark);
    const prof = [[0, -.245], [.19, -.24], [.225, -.19], [.228, .13], [.19, .21], [.135, .25], [.14, .29]].map(p => new T.Vector2(...p));
    const glass = new T.LatheGeometry(prof, 24, 0, st > 2 ? TAU * .84 : TAU);
    const lines = kit(); lines.torus(.227, .003, '#cfe6e4', 0, .13, 0, PI / 2, 0, 0, 32).torus(.224, .003, '#cfe6e4', 0, -.19, 0, PI / 2, 0, 0, 32).box(.008, .26, .003, '#eef9f8', -.12, -.03, .194, 0, -.55);
    for (let i = 0; i < st * 3; i++) crack(lines, r, (r() - .5) * .2, (r() - .6) * .25, 0, .16 + st * .03, '#e8f6f4', .004, .231, (r() - .5) * 3);
    const c = kit(); for (let i = 0; i < 16; i++) { const u = r() * TAU, q = r() * .1; c.ball(.045 + r() * .04, mix('#1f2430', '#6d7484', r()), Math.sin(u) * q, .06 + (r() - .5) * .08, Math.cos(u) * q, [1, .7, 1], 9); }
    for (let i = 0; i < 14; i++) c.box(.003, .035, .003, '#7d92ad', (r() - .5) * .25, -.07 - r() * .14, (r() - .5) * .25, 0, 0, .2);
    const out = [['base', b.geo(), MAT.metal], ['glass', glass, X.glass], ['glint', lines.geo(), MAT.matte], ['cloud', c.geo(), M.cloud]];
    for (let n = 0; n < 3; n++) { const z = kit(); let p = [(r() - .5) * .16, .03, (r() - .5) * .16]; for (let i = 0; i < 4; i++) { const q = [p[0] + (r() - .5) * .1, p[1] - .06, p[2] + (r() - .5) * .1]; rod(z, p, q, .006, .004, '#dfe8ff', 4); p = q; } out.push(['bolt' + n, z.geo(), M.bolt]); }
    return out;
  },
  egg(st, r) {
    const n = kit(); n.lathe([[0, 0], [.24, 0], [.3, .07], [.325, .2], [.305, .22], [.27, .1], [0, .08]], p => mix('#8a6838', '#4f3a1e', (Math.floor(p.y * 38) + Math.floor((Math.atan2(p.x, p.z) + 4) * 7)) % 2 ? .75 : .15), 0, -.37, 0, 0, 0, 0, 24).torus(.315, .018, '#6b4f29', 0, -.155, 0, PI / 2, 0, 0, 28);
    straw(n, r, 190, .3, -.22, .09);
    const e = kit(), pts = Array.from({ length: 17 }, (_, i) => { const a = i / 16 * PI; return new T.Vector2(Math.max(.001, Math.sin(a) * .212 * (1 + Math.cos(a) * .12)), .28 - Math.cos(a) * .28); });
    e.add(new T.LatheGeometry(pts, 30), p => { const s = vnoise(p.x * 38 + p.z * 17, p.y * 34 - p.z * 29, 9); return s > .7 ? mix('#6a4a36', '#8f6c4e', s) : mix('#d9cbb0', '#b7a387', vnoise(p.x * 8 + p.z * 6, p.y * 9, 3)); });
    // cracks are drawn on a cylinder, then pulled onto the shell's own profile
    const cr = kit(); for (let i = 0; i < st * 3; i++) crack(cr, r, (r() - .5) * .08, .14 + r() * .26, 0, .18 + st * .04, st > 1 && i % 2 ? '#d9781e' : '#2c1a0e', .007, .214, (r() - .5) * 2.2);
    if (st) { const g = cr.geo(), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const y = a.getY(i), c = Math.max(-1, Math.min(1, (.28 - y) / .28)), R = .212 * Math.sqrt(1 - c * c) * (1 + c * .12), q = (R + .002 + (Math.hypot(a.getX(i), a.getZ(i)) - .214)) / Math.hypot(a.getX(i), a.getZ(i)); a.setX(i, a.getX(i) * q); a.setZ(i, a.getZ(i) * q); } e.raw(g); }
    if (st > 2) for (let i = 0; i < 5; i++) n.box(.06, .006, .05, '#d9cbb0', (r() - .5) * .4, -.14, .15 + r() * .12, r(), r() * 3, r());
    return [['nest', n.geo(), MAT.matte], ['egg', e.geo(), M.egg, [0, -.26, 0]]];
  },
  watcher(st, r) {
    const stone = p => { const u = vnoise(p.x * 26 + p.z * 11, p.y * 23 + p.z * 19, 6), big = vnoise(p.x * 6 + p.z * 4, p.y * 5, 2); return mix(mix('#96897a', '#6c6156', big), u > .66 ? '#4d463e' : '#aa9d8a', Math.abs(u - .5) * .7); };
    const k = kit(); k.box(.46, .09, .44, stone, 0, -.305, 0).cyl(.13, .17, .14, stone, 0, -.2, -.02);
    const g = new T.SphereGeometry(1, 30, 22), a = g.attributes.position, v = new T.Vector3();
    for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); const jaw = v.y < 0 ? 1 + v.y * .22 : 1; v.set(Math.sign(v.x) * Math.abs(v.x) ** .8 * .2 * jaw, v.y * .27, Math.min(.72, v.z) * .23); a.setXYZ(i, v.x, v.y + .07, v.z); }
    g.computeVertexNormals(); k.add(st ? dent(g, r, st * 3, .24, .14) : g, stone);
    k.box(.31, .05, .07, stone, 0, .155, .155, -.15).box(.11, .022, .04, stone, 0, -.075, .17).box(.09, .02, .035, stone, 0, -.105, .165).box(.11, .006, .045, '#3a332c', 0, -.089, .17);
    if (st < 3) { rod(k, [0, .14, .175], [0, -.01, .215], .018, .034, stone, 6); } else k.box(.05, .04, .02, '#b9ae9c', 0, .02, .172, .4, 0, .5);
    for (const s of [-1, 1]) { k.ball(.05, '#4a433b', s * .083, .09, .132, [1.15, .85, .6]).box(.1, .02, .05, stone, s * .085, .048, .162, .2); if (!(st > 1 && s > 0)) k.box(.035, .13, .08, stone, s * .2, .05, -.01, 0, 0, s * .08); }
    for (let i = 0; i < st * 3; i++) crack(k, r, (r() - .5) * .3, (r() - .3) * .32, 0, .2, '#332c26', .006, .19, (r() - .5) * 2);
    for (let i = 0; i < st * 4; i++) k.box(.02 + r() * .03, .02, .02 + r() * .03, stone, (r() - .5) * .44, -.25, .12 + r() * .1, r(), r() * 3, r());
    const out = [['head', k.geo(), MAT.flat]];
    for (const s of [-1, 1]) { const e = kit(); e.ball(.033, '#cfc5ae', 0, 0, 0, 1, 14).ball(.015, '#14100c', 0, 0, .027, [1, 1, .6], 10); out.push([s < 0 ? 'eyeL' : 'eyeR', e.geo(), MAT.paint, [s * .082, .09, .148]]); }
    return out;
  },
  mirror(st, r) {
    const f = kit(), gilt = p => mix('#c09a48', '#6d5322', vnoise(p.x * 31 + p.z * 9, p.y * 29, 4) * (.7 + st * .2));
    for (const s of [-1, 1]) { if (!(st > 2 && s > 0)) f.box(1.3, .065, .08, gilt, 0, s * .4675, 0); else f.box(.8, .065, .08, gilt, -.25, .4675, 0).box(.44, .065, .08, gilt, .42, .45, .01, 0, 0, -.11); f.box(.065, .87, .08, gilt, s * .6175, 0, 0); f.box(1.17, .016, .095, gilt, 0, s * .428, 0).box(.016, .87, .095, gilt, s * .578, 0, 0); for (const t of [-1, 1]) f.ball(.052, gilt, s * .6175, t * .4675, .012, [1, 1, .8], 12); f.box(.09, .045, .26, '#4d3a1c', s * .48, -.5 + .0225, 0); }
    f.ball(.06, gilt, 0, .48, .01, [1.8, .8, .7]).box(1.2, .9, .02, mottle('#4a3826', '#2e2318', 6), 0, 0, -.03);
    const g = new T.PlaneGeometry(1.17, .87, 26, 20), m = kit(), holes = Array.from({ length: Math.max(0, st - 1) * 2 }, () => [(r() - .5) * 1.05, (r() - .5) * .75, .06 + r() * .06 * st]);
    let flat = g.toNonIndexed(); const a = flat.attributes.position, keep = [];
    for (let i = 0; i < a.count; i += 3) { const x = (a.getX(i) + a.getX(i + 1) + a.getX(i + 2)) / 3, y = (a.getY(i) + a.getY(i + 1) + a.getY(i + 2)) / 3; if (!holes.some(([hx, hy, hr]) => Math.hypot(x - hx, y - hy) < hr * (.6 + vnoise(x * 40, y * 40, 8) * .8))) for (let j = 0; j < 9; j++) keep.push(a.array[i * 3 + j]); }
    const pane = new T.BufferGeometry(); pane.setAttribute('position', new T.Float32BufferAttribute(keep, 3)); pane.computeVertexNormals();
    // the painted sky, horizon and two streaks stand in for a reflection
    m.add(pane, p => { const h = p.y + p.x * .08, base = h > -.06 ? mix('#d3d6d2', '#6f8ca6', Math.min(1, (h + .06) / .46)) : mix('#a58a68', '#4e4238', Math.min(1, (-.06 - h) / .34)), d = p.x * .75 - p.y * .65, shine = Math.max(0, 1 - Math.abs(d + .2) / .07) + Math.max(0, 1 - Math.abs(d - .02) / .025); return mix(base, '#ffffff', Math.min(.7, shine * .55)); }, 0, 0, .002);
    const c = kit(); c.box(.001, .001, .001, '#000000', 0, 0, -.03);
    for (let i = 0; i < st; i++) { const x = (r() - .5) * .8, y = (r() - .5) * .5; for (let j = 0; j < 3 + st * 2; j++) crack(c, r, x, y, .006, .16 + r() * .12 * st, j % 2 ? '#eef4f4' : '#39424a', .005); }
    return [['frame', f.geo(), MAT.metal], ['pane', m.geo(), M.mirror], ['cracks', c.geo(), MAT.matte]];
  },
  lead(st, r) {
    const k = kit(), steel = p => { const u = vnoise(p.x * 19 + p.z * 7, p.y * 90, 3); return mix(mix('#8d9092', '#64676a', u), '#6e4a32', vnoise(p.x * 9, p.y * 9 + p.z * 13, 11) > .72 - st * .05 ? .6 : 0); };
    k.box(.42, .26, .15, steel, 0, -.02, 0).box(.426, .008, .158, C.dark, 0, .045, 0);
    for (const x of [-1, 1]) for (const y of [-1, 1]) { k.box(.05, .05, .162, '#55585a', x * .19, -.02 + y * .11, 0); for (const z of [-1, 1]) k.ball(.008, '#b4b6b4', x * .19, -.02 + y * .11, z * .083, 1, 8); }
    for (const x of [-.1, .1]) k.box(.045, .05, .014, '#b0a27c', x, .05, .081).box(.02, .016, .012, C.dark, x, .033, .09);
    k.tube([[-.085, .11, 0], [-.07, .142, 0], [.07, .142, 0], [.085, .11, 0]], .014, '#2b2724', 14, 8);
    for (let i = 0; i < st * 6; i++) crack(k, r, (r() - .5) * .34, -.02 + (r() - .5) * .18, .077, .05 + r() * .06, '#c9cbc8', .004);
    return [['case', st > 1 ? dent(k.geo(), r, st, .14, .05) : k.geo(), MAT.metal]];
  },
  rockets(st, r) {
    const k = kit(), wd = mottle('#9d7b4c', '#6d5130', 13);
    k.box(.68, .025, .48, C.wood2, 0, -.207, 0); for (const x of [-1, 1]) for (const z of [-1, 1]) k.box(.05, .28, .05, C.wood2, x * .325, -.08, z * .225);
    for (let i = 0; i < 3; i++) { const y = -.175 + i * .093; for (const s of [-1, 1]) { if (!(st > 1 && i === 2 && s > 0)) k.box(.7, .08, .022, wd, 0, y, s * .24, 0, 0, (r() - .5) * .03 * st); else k.box(.3, .08, .022, wd, -.2, y, .245, 0, 0, -.14); if (r() > st * .14) k.box(.022, .08, .46, wd, s * .34, y, 0, (r() - .5) * .04 * st); } }
    straw(k, r, 130, .27, -.17, .14);
    for (let i = 0; i < st * 4; i++) k.ball(.03 + r() * .04, '#181412', (r() - .5) * .66, (r() - .7) * .2, (r() < .5 ? -1 : 1) * .25, [1, .8, .12], 8);
    const out = [['crate', k.geo(), MAT.matte]];
    for (let i = 0; i < 9; i++) { const q = kit(), c = ['#a63a2a', '#c99a2e', '#3f6b78'][(i + (i / 3 | 0)) % 3];
      q.cyl(.007, .007, .22, '#b79a66', .03, -.09, 0, 0, 0, 0, 6).cyl(.038, .038, .21, mottle(c, '#d9cfb4', 7, i), 0, .07, 0, 0, 0, 0, 12).cyl(.04, .04, .03, '#e2d8bd', 0, .09, 0, 0, 0, 0, 12).cyl(.002, .046, .085, mix(c, '#241c16', .45), 0, .217, 0, 0, 0, 0, 12).cyl(.004, .004, .05, C.dark, -.02, -.055, 0, 0, 0, .6, 5);
      out.push(['r' + i, q.geo(), MAT.matte, [(i % 3 - 1) * .2 + (r() - .5) * .04, -.05 + r() * .03, ((i / 3 | 0) - 1) * .135 + (r() - .5) * .03]]); }
    const fl = kit(); fl.ball(.16, '#ffd08a', 0, 0, 0, 1, 10); out.push(['flash', fl.geo(), M.flash, [0, .28, 0]]);
    return out;
  },
};

const geos = {};
export function make(id, stage, seed, X) {
  const v = (seed >>> 0) % 3, parts = geos[`${id}|${stage}|${v}`] ||= PARTS[id](stage, rng(v * 97 + 13), X), g = new T.Group();
  for (const [name, geo, mat, at] of parts) { const m = new T.Mesh(geo, mat); m.name = name; if (at) m.position.set(...at); m.castShadow = mat !== X.glass && mat.type !== 'MeshBasicMaterial'; m.receiveShadow = true; if (name === 'flash' || name.startsWith('bolt')) m.visible = false; g.add(m); }
  return g;
}
