// The bank of 1912: it fell down, its vault did not. A ruin without a roof and in the middle a strong room of riveted steel; its door opens with a key, or with a rope and a car.
// First the skeleton: solids, dice, furniture, lamps, in an order that saved trips count by (add at the end only). Then draw(): what one sees, without solids and without dice. The pieces: tools/forge/make/site_bank.py
import * as T from 'three'; import { hash, vnoise, clamp, lerp, PI } from '../lib.js'; import { F, MODEL, apron } from './buildings.js'; import { bones } from './bones.js'; import { model } from './moulds.js';
import { real, aj, rich } from './homes.js';
const VX = 1.4, VZ = -5.6, W = 4.6, D = 4.8, H = 2.9, HINGE = [.32, 1.90];      // the vault: its middle, its size
export const bank = b => {
  const c = b.pick(['#c2b594', '#b9b3a4', '#bfa58c']), key = 'k' + b.seed + 'v', { put, quiet } = bones(b), P = { stone: c, walls: [], ground: (x, z) => Math.max(-.5, b.ctx.ground(x, z)) };
  apron(b, 6, 1, '#8d8272'); b.kits.pave.length -= 5; quiet(() => { b.block(13, F + .5, 10, '#a89e88', 0, -.5, -4, { big: false }); b.group(0, 0, -4, 0, () => b.floor(12.8, 9.8, '#a39a86', '#6f665a')); });
  // walls as they were left: every piece is a block and a loose stone on it
  const bit = (x, z, w, h, ry = 0) => { const m = Math.max(1, Math.round(w / 1.1)), s = w / m, l = quiet(() => b.group(x, F, z, ry, () => { for (let i = 0; i < m; i++) { const H = h * (.45 + .55 * b.r()) * (i === 0 || i === m - 1 ? .8 : 1), X = -w / 2 + (i + .5) * s; b.block(s, H, .3, c, X, 0, 0, { k: 'stone' }); b.block(s * .55, .22, .3, c, X + b.jit(s * .2), H, 0, { k: 'stone' }); } })); P.walls.push({ x, z, w, ry, l }); };
  bit(-4.6, .8, 3.4, 1.9); bit(4.4, .8, 3.6, 2.2); bit(-6.3, -3.8, 8.4, 2.3, PI / 2); bit(6.3, -5, 6, 2.6, PI / 2); bit(-3.4, -8.8, 5.4, 2.8); bit(5.2, -8.8, 1.6, 1.6);
  P.cols = [-2.4, 2.4].map(x => { const h = x < 0 ? 2.8 : 1.1, fr = b.solids.length; b.solid(.5, h, .5, x, F, 1.1, { k: 'stone', c }); b.solid(.8, .2, .8, x, F, 1.1, { k: 'stone', c }); return { x, z: 1.1, h, fr }; });
  for (let i = 0; i < 26; i++) { const x = b.jit(5.8), z = -4 + b.jit(4.4); if (Math.abs(x - 1.4) < 2.6 && z < -2 || Math.abs(x) < 1.2 && z > -3) continue; for (let j = 0; j < 6; j++) b.r(); }      // the dice of stones that lay about: now they are heaps against the walls
  for (let i = 0; i < 4; i++) b.prop('newspaper', b.jit(4), F + .06, -1 + b.jit(1.4), { ry: b.r() * 6 });
  // three beams of the roof: one leans on the back wall, two lie across each other on the floor
  { const s = P.walls[4].l, seg = s[6], cap = s[7], x = -1.98, top = F + seg.h + (Math.abs(x - cap.x) < cap.w / 2 + .1 ? .22 : 0), z0 = -6.45, L = [2.78, 2.58, 2.45], dz = z0 + 8.65, y0 = F + .06, dy = top + .07 - y0, face = Math.hypot(dy, dz) > L[0], up = face ? Math.sqrt(L[0] ** 2 - (dz - .1) ** 2) : dy * L[0] / Math.hypot(dy, dz), on = face ? dz - .1 : dz * L[0] / Math.hypot(dy, dz);
    P.beams = [[[x + .06, y0, z0], [x - .02, y0 + up, z0 - on]], [[-1.24, y0, -3.72], [-1.5, y0, -3.72 - Math.sqrt(L[1] ** 2 - .26 ** 2)]], [[-3.35, y0, -5.55], [-1.04, y0 + .15, -4.75]]].map(([a, d]) => { const fr = b.solids.length; quiet(() => b.beam(a, d, .12, '#6e5a42', { solid: true, k: 'post' })); return { fr, a, d }; }); }
  // the hall: what stood here stands here
  for (let i = 0; i < 3; i++) real(b, 'painted_wooden_cabinet', -4.4, -1.4 - i * 1.23, PI / 2 + b.jit(.02), { loot: ['till', 'coins', 'office', 'till'], k: rich(b) * .7, ajar: aj(b) }); real(b, 'CashRegister_01', -4.4, -1.5, PI / 2, { y: F + 1.19 }); real(b, 'SchoolChair_01', -5.2, -2.4, PI / 2 + b.jit(.6), {}); real(b, 'metal_office_desk', -3.9, -7.6, .12, { loot: ['office', 'till', 'bedside', 'office', 'electric', 'coins'], k: rich(b) * .85, ajar: aj(b) }); b.table = [-3.9, -7.55, F + .8];
  real(b, 'SchoolChair_01', -3.7, -6.5, 2.2, { rx: -PI / 2, y: F + .3 }); real(b, 'drawer_cabinet', -5.6, -6.2, PI / 2, {}); real(b, 'sofa_02', 4.9, -1.3, -PI / 2 - .15, {}); real(b, 'side_table_01', 4.95, .1, -PI / 2, { loot: 'book', k: .7 }); real(b, 'metal_trash_can', 5.4, -2.9, 1, { loot: ['junk', 'office'], k: .7 }); quiet(() => b.furnish.plant(5.5, F, -3.3, 1.1, '#7a6a3c')); real(b, 'desk_lamp_arm_01', -4.6, -7.6, .5, { y: F + .8 });
  if (b.chance(.5)) { b.group(-3.9, 0, -7.6, .12, () => b.put('place_key', .3, F + .8, .1, { of: key })); }
  b.group(VX, F, VZ, 0, () => {
    P.vault = quiet(() => { const o = { k: 'steel', m: 'metal' }, s = '#56625c'; b.block(W, H, .4, s, 0, 0, -D / 2 + .2, o); b.block(.4, H, D, s, -W / 2 + .2, 0, 0, o); b.block(.4, H, D, s, W / 2 - .2, 0, 0, o); b.block(W, .4, D, s, 0, H, 0, o); for (const k of [-1, 1]) b.block((W - 1.5) / 2, H, .4, s, k * (W + 1.5) / 4, 0, D / 2 - .2, o); b.block(1.5, H - 2.2, .4, s, 0, 2.2, D / 2 - .2, o); });
    b.gates.push({ p: b.spot(0, 0, D / 2 - .2).p, n: [0, 0, 1], w: 1.5, vault: 1 }); b.thing('vaultdoor', 0, 0, D / 2 + .1, { lock: key, open: b.ctx.sit === 'robbed' ? 1 : 0 }); b.opens.push([...b.spot(0, 1.1, D / 2).p, 1.2]);
    b.in(() => { for (let i = 0; i < 60; i++) { b.r(); b.r(); }
      const y = 0, k = b.ctx.sit === 'robbed' ? .25 : 1; real(b, 'wooden_military_crate', -.9, -1.6, .1, { y, loot: ['rare', 'weapon', 'rare'], k }); real(b, 'worn_metal_rack', 1, -1.66, 0, { y, loot: ['rare', 'parts', 'coins'], k: k * .85 }); real(b, 'wooden_table_02', 1.2, -.2, -PI / 2, { y }); if (k === 1) { for (let i = 0; i < 3; i++) b.put('goldbrick', 1.1 + i * .02, .81, -.4 + i * .2); b.put('birdcage', -1.4, .02, -.3); } b.loot('ammunition', 1.25, .81, .2, k); b.loot('parts', -1.4, y, .6, k); real(b, 'metal_stool_02', .1, -.6, 0, { y }); b.lamp(0, H - .15, -.2, { mode: 'battery', bulb: .05, power: 5, far: 5, color: '#ffcf8a' }); }); });
  P.arch = put(3, .5, .3, -4, 0, 3.8, { c, ry: .1 }); b.group(-6.02, F + 1.05, -1, PI / 2, () => b.thing('phone', 0, 0, .1, { calls: 2 }));
  b.inn = [[-1.6, -1.6], [-2.6, -4.6], [3.6, -.8], [-4.8, -5]]; b.hide = [[7.2, -2], [-7.2, -3], [6.8, .8]]; b.back = [10.5, -9, 0]; b.siren0 = [1.4 - 1.5, F + 2.4, -5.6 + 2.42, 0]; b.front = [-3, 4.6]; if (b.ctx.sit !== 'raiders' && b.chance(.4)) b.car(6.2, 4, .4 + b.jit(.4), .5 + b.r() * .4);
  // new ones, always behind the old: the two corners at the back, the step, the column that lies there in drums, which a car can push away
  const end = l => l.filter(s => s.h > .3).sort((p, q) => p.z - q.z)[0].h; P.corners = [-1, 1].map(s => put(.3, clamp(end(P.walls[s < 0 ? 2 : 3].l) * (.85 + .3 * hash(s + 2, 1, b.seed % 997)), .7, 2.6), .65, s * 6.3, F, -8.325, { c, k: 'stone' }));
  P.step = put(7, .5, .74, 0, F - .5, 1.37, { c, k: 'stone' }); P.drums = [[2.8, 2.3, .35], [3.95, 2.6, -.22], [4.6, 1.62, .9]].map(([x, z, ry]) => put(.82, .5, .48, x, P.ground(x, z) - .02, z, { c, ry }));
  draw(b, P);
};

// the door: the same moving parts as ever (door turns on its hinges, wheel turns on the door)
MODEL.vaultdoor = () => { const o = { tint: { steel: '#5f6f67', strap: '#6d7b72' }, wear: { steel: .34, bare: .08, plastic: .3 } }, d = model('bank/door', o), w = model('bank/wheel', o), g = new T.Group(); w.position.set(.855, 1.1, .16); d.position.set(-.85, 0, .1); d.add(w); g.add(d); Object.assign(g.userData, { door: d, wheel: w }); return g; };

/* ================= WHAT IT LOOKS LIKE ================= */
const ROW0 = .42, ROW = .35, top = r => r > 0 ? ROW0 + ROW * (r - 1) : 0;      // the courses of cut stone: a high foot, then all alike
function draw(b, P) {
  const seed = Math.floor(b.seed || 0) % 9973, rnd = (i, j = 0) => hash(i, j, seed), col = c => new T.Color(c), mix = (a, c, k) => col(a).lerp(col(c), k), sh = (c, k) => c.clone().multiplyScalar(k);
  const STONE = col({ '#c2b594': '#cfae78', '#b9b3a4': '#c6b393', '#bfa58c': '#cb9a74' }[P.stone] || P.stone), WARM = mix(STONE, '#b9774a', .35), PALE = mix(STONE, '#e6d9ba', .4), BRICK = col('#a5654a'), PLASTER = col(['#b9c0a0', '#c9b28c', '#a9b7b0'][Math.floor(rnd(1, 1) * 3)]), OAK = col('#7a4a2a'), stone = { tint: { stone: STONE, dust: mix(STONE, '#8d7656', .45) }, wear: { concrete: .3, plain: .5 } }, M = (n, x, y, z, o) => b.mould('bank/' + n, x, y, z, o);
  // flat faces, collected and put up together: q(solid, surface, corners, where it looks, colour or one for each corner)
  let bag = new Map(); const q = (fr, surf, pts, n, c) => {
    const k = fr + surf; let l = bag.get(k); if (!l) bag.set(k, l = { fr, surf, p: [], n: [], c: [] }); const [A, B, C] = pts, nx = (B[1] - A[1]) * (C[2] - A[2]) - (B[2] - A[2]) * (C[1] - A[1]), ny = (B[2] - A[2]) * (C[0] - A[0]) - (B[0] - A[0]) * (C[2] - A[2]), nz = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]), e = nx * n[0] + ny * n[1] + nz * n[2] > 0, u = Math.hypot(...n);
    for (let i = 1; i < pts.length - 1; i++) for (const j of e ? [0, i, i + 1] : [0, i + 1, i]) { const k = Array.isArray(c) ? c[j] : c; l.p.push(...pts[j]); l.n.push(n[0] / u, n[1] / u, n[2] / u); l.c.push(k.r, k.g, k.b); } };
  const flush = (wear = {}) => { for (const { fr, surf, p, n, c } of bag.values()) { const g = new T.BufferGeometry(); for (const [k, v] of [['position', p], ['normal', n], ['color', c]]) g.setAttribute(k, new T.Float32BufferAttribute(v, 3)); b.raw(g, 0, 0, 0, { surf, wear: wear[surf] ?? .3, grain: 1, fr }); } bag = new Map(); };
  const WIN = []; walls(); windows(); floor(); portico(); rubble(); vault(); far();

  /* ---------- the walls: cut stone outside, brick in the middle, plaster and dark boards inside. They broke along their joints ---------- */
  function walls() {
    const [fl, ft, lf, rt, bl, br] = P.walls, e = P.corners, all = [[fl, 0, .15, 0], [ft, 0, 0, .25], [lf, PI, 0, .25, e[0]], [rt, 0, 0, 0, e[1]], [bl, PI, 0, .35], [br, PI, .45, 0]].map(([w, turn, e0, e1, more]) => {
      const ry = w.ry + turn, cs = Math.cos(ry), sn = Math.sin(ry), at = s => (s.x - w.x) * cs - (s.z - w.z) * sn, l = []; for (let i = 0; i < w.l.length; i += 2) { const s = w.l[i], k = w.l[i + 1], u = at(s); l.push({ a: u - s.w / 2, d: u + s.w / 2, H: s.h, fr: s.fr, cap: { u: at(k), w: k.w, fr: k.fr } }); }
      if (more) { const u = at(more); l.push({ a: u - .325, d: u + .325, H: more.h, fr: more.fr }); } l.sort((p, q) => p.a - q.a); l[0].a -= e0; l.at(-1).d += e1; return { ...w, ry, segs: l };
    });
    // a low piece between two high ones was a window: its sill, and the frame, which nobody told. Not where the telephone hangs
    const low = all.slice(2, 5).flatMap((w, k) => w.segs.map((s, i) => { const L = w.segs[i - 1], R = w.segs[i + 1]; return L && R && s.cap && !(k === 0 && s.a < 3.2 && s.d > 2.4) ? { s, w, gap: Math.min(L.H, R.H) - s.H - .24 } : null; }).filter(q => q && q.gap > .28 && q.s.H > .55)).sort((p, q) => q.gap - p.gap);
    for (const q of low) if (WIN.length < 2 && !WIN.some(o => o.w === q.w)) { q.s.win = 1; WIN.push(q); }
    all.forEach((w, n) => b.group(w.x, F, w.z, w.ry, () => { wall(w, n * 100); flush({ concrete: .28, brick: .5, plaster: .42, wood: .45 }); }));
  }
  function wall(w, no) {
    const S = w.segs, cells = []; for (const s of S) s.R = Math.max(1, 1 + Math.round((s.H - ROW0) / ROW));
    S.forEach((s, i) => {                                                // four cells a piece, and how many courses still stand there
      const t = [0, 1, 2, 3].map(j => s.R - ((j === 1 || j === 2) && rnd(no + i * 4 + j, 2) > .74 ? 1 : 0)); for (const [k, o, l] of [[0, 1, S[i - 1]], [3, 2, S[i + 1]]]) { if (!l) { if (rnd(no + i, k + 3) > .6) t[k]--; continue; } if (l.win) continue; const d = s.R - l.R, r = rnd(no + i, k + 5); if (d > 0) { t[k] = s.R - Math.min(d, Math.floor(r * d * .9 + .6)); t[o] = Math.max(t[k], Math.min(t[o], s.R - (d > 1 && r > .55 ? 1 : 0))); } else if (d < 0) t[k] = s.R + (r > .5 ? 1 : 0); }
      const u = (s.d - s.a) / 4; t.forEach((r, j) => { const a = s.a + u * j, d = a + u, lid = s.win ? s.H + .22 : s.cap && a < s.cap.u + s.cap.w / 2 - .02 && d > s.cap.u - s.cap.w / 2 + .02 ? s.H : 0; cells.push({ s, a, d, lid, r: lid ? Math.max(1, 1 + Math.ceil((lid - ROW0) / ROW - .01)) : Math.max(1, r) }); });      // lid: something lies on it, so it is level
    });
    const N = cells.length, R = (i, j) => rnd(no + i, j + 11), at = i => i < 0 || i >= N ? 0 : cells[i].r;
    cells.forEach((k, i) => { const y = k.lid || top(k.r); k.y = k.lid ? [y, y] : [y - .11 * R(i, 1), y - .11 * R(i, 2)]; if (!k.lid && R(i, 3) > .6) k.y[R(i, 4) > .5 ? 0 : 1] -= .09; });
    // stones
    cells.forEach((k, i) => {
      const back = i === 0 || i === N - 1 ? -.15 : 0; for (let r = 0; r < k.r; r++) {
        const open = r === k.r - 1, joint = j => (j + r) % 2 === 0, L = joint(i), E = joint(i + 1), same = j => j >= 0 && j < N && cells[j].s === k.s && at(j) - 1 > r; if (!open && !L && same(i - 1)) continue; const two = !open && !E && same(i + 1), last = two ? i + 1 : i;
        const g = .005, e = .022, a = k.a + (L && i ? g : 0), d = cells[last].d - ((E || two) && last < N - 1 ? g : 0), z = .15 + (r ? 0 : .03), y0 = top(r), [ya, yd] = open ? k.y : [top(r + 1), top(r + 1)], id = (i - (L ? 0 : 1)) * 31 + r, h = R(id, 21), c = sh(h > .8 ? WARM : h < .3 ? PALE : STONE, .84 + .24 * R(id, 22)), lo = sh(c, r ? .96 : .72); if (Math.max(ya, yd) - y0 < .06) continue;
        const q0 = y0 + (r ? e : 0), m = open ? 0 : e, pa = Math.max(q0 + .01, ya - m), pd = Math.max(q0 + .01, yd - m), za = z - (r ? e : .05), B = (...v) => q(k.s.fr, 'concrete', ...v);
        B([[a, q0, z], [d, q0, z], [d, pd, z], [a, pa, z]], [0, 0, 1], [lo, lo, c, c]); if (r) B([[a, y0, z - e], [d, y0, z - e], [d, q0, z], [a, q0, z]], [0, -1, 1], sh(c, .52));
        if (open) B([[a, pa, z], [d, pd, z], [d, pd + .02, back], [a, pa + .02, back]], [0, 1, 0], sh(c, .84)); else B([[a, pa, z], [d, pd, z], [d, yd, za], [a, ya, za]], [0, 1, 1], sh(c, 1.06));
        if (at(i - 1) <= r) B([[a, y0, z], [a, y0, back], [a, open ? pa + .02 : ya, back], [a, pa, z]], [-1, 0, 0], sh(c, .8)); if (at(last + 1) <= r) B([[d, y0, z], [d, y0, back], [d, open ? pd + .02 : yd, back], [d, pd, z]], [1, 0, 0], sh(c, .8));
      }
    });
    // brick behind them, in steps of its own; what is left of the plaster; boards as high as the hip
    const B = []; cells.forEach((k, i) => { for (const j of [0, 1]) { const a = lerp(k.a, k.d, j / 2), d = lerp(k.a, k.d, (j + 1) / 2), y = Math.min(...k.y), end = (i === 0 && !j) || (i === N - 1 && j); B.push({ k, a, d, h: k.lid || Math.max(.3, end ? y - .02 : Math.min(k.s.H + .2, y + .075 * Math.round((R(i * 2 + j, 31) - .42) * 6))) }); } });
    const Z = .122, I = -.135, n = B.length, edge = B.map((k, i) => Math.max(.06, Math.min(k.h, B[i - 1]?.h ?? 9) - .03 - .07 * R(i, 32) - .85 * Math.max(0, vnoise(i * .31 + no, seed, 6) - .36))); edge.push(Math.max(.06, B[n - 1].h - .1)); const dark = sh(BRICK, .34); for (const s of S) { s.low = Math.min(...B.filter(k => k.k.s === s).flatMap(k => [k.h, ...k.k.y])); q(s.fr, 'brick', [[s.a, 0, Z], [s.d, 0, Z], [s.d, s.low, Z], [s.a, s.low, Z]], [0, 0, 1], dark); }
    B.forEach((k, i) => {
      const f = k.k.s.fr, c = sh(BRICK, .85 + .3 * R(i, 33)), y = k.h, l = B[i - 1], r = B[i + 1], e0 = Math.min(edge[i], y), e1 = Math.min(edge[i + 1], y), low = k.k.s.low; if (y > low + .01) q(f, 'brick', [[k.a, low, Z], [k.d, low, Z], [k.d, y, Z], [k.a, y, Z]], [0, 0, 1], y > Math.min(...k.k.y) ? c : dark); q(f, 'brick', [[k.a, y, Z], [k.d, y, Z], [k.d, y, I], [k.a, y, I]], [0, 1, 0], sh(c, .9)); q(f, 'brick', [[k.a, e0, I], [k.d, e1, I], [k.d, y, I], [k.a, y, I]], [0, 0, -1], c);
      if (l && l.h < y - .01) q(f, 'brick', [[k.a, l.h, Z], [k.a, l.h, I], [k.a, y, I], [k.a, y, Z]], [-1, 0, 0], sh(c, .8)); if (r && r.h < y - .01) q(f, 'brick', [[k.d, r.h, Z], [k.d, r.h, I], [k.d, y, I], [k.d, y, Z]], [1, 0, 0], sh(c, .8));
      const p = y => sh(PLASTER, lerp(.72, 1, clamp(y / 1.6))); q(f, 'plaster', [[k.a, 0, -.15], [k.d, 0, -.15], [k.d, e1, -.15 + .012], [k.a, e0, -.15 + .012]], [0, 0, -1], [p(0), p(0), p(e1), p(e0)]);
      k.w = R(i, 34) > .94 ? 0 : Math.min(1, Math.min(e0, e1) - .03); if (k.w < .2) k.w = 0; if (k.w) { const o = sh(OAK, .78 + .4 * R(i, 35)), t = k.w < 1 ? .09 * R(i, 36) : 0; q(f, 'wood', [[k.a + .004, .1, -.172], [k.d - .004, .1, -.172], [k.d - .004, k.w - t, -.172], [k.a + .004, k.w, -.172]], [0, 0, -1], o); }
    });
    for (const s of S) {
      const O = (y0, y1, z, a, d, c) => { q(s.fr, 'wood', [[a, y0, z], [d, y0, z], [d, y1, z], [a, y1, z]], [0, 0, -1], c); q(s.fr, 'wood', [[a, y1, z], [d, y1, z], [d, y1, -.15], [a, y1, -.15]], [0, 1, 0], sh(c, 1.1)); }, m = B.filter(k => k.k.s === s); O(0, .13, -.185, s.a, s.d, sh(OAK, .62));
      let a = null; m.forEach((k, i) => { if (k.w === 1 && a === null) a = k.a; if (a !== null && (k.w < 1 || i === m.length - 1)) { O(.97, 1.03, -.195, a, k.w === 1 ? k.d : k.a, sh(OAK, .85)); a = null; } });
      if (!s.cap || s.win) continue;      // the loose stone on top
      const { u, w: cw, fr } = s.cap, y = s.H, j = v => .10 * R(Math.round(u * 50) + v, 37), x0 = u - cw / 2, x1 = u + cw / 2, c = sh(R(s.fr, 38) > .5 ? WARM : PALE, .9 + .12 * R(s.fr, 39)), b0 = [[x0, .15], [x1, .15], [x1, -.14], [x0, -.14]], t0 = [[x0 + j(1), .14 - j(2) * .6], [x1 - j(3), .14 - j(4) * .6], [x1 - j(5), -.13 + j(6) * .6], [x0 + j(7), -.13 + j(8) * .6]], hh = [0, 1, 2, 3].map(v => .22 - 1.15 * j(v + 9)), nn = [[0, 0, 1], [1, 0, 0], [0, 0, -1], [-1, 0, 0]], lo = sh(c, .75);
      for (let v = 0; v < 4; v++) { const z = (v + 1) % 4; q(fr, 'concrete', [[b0[v][0], y, b0[v][1]], [b0[z][0], y, b0[z][1]], [t0[z][0], y + hh[z], t0[z][1]], [t0[v][0], y + hh[v], t0[v][1]]], nn[v], [lo, lo, c, c]); } q(fr, 'concrete', t0.map(([x, z], v) => [x, y + hh[v], z]), [0, 1, 0], c);
    }
  }
  function windows() { for (const { s, gap, w } of WIN) b.group(w.x, F + s.H + .22, w.z, w.ry, () => { const u = (s.a + s.d) / 2, l = s.d - s.a; M('sill', u, .05, 0, { ...stone, s: [l - .02, 1, 1], fr: s.fr }); M('winframe', u, .055, -.03, { s: [l - .08, clamp(gap + .02, .45, 1.25), 1], tint: { wood: '#8f9a86' }, wear: .62, fr: s.fr }); }); }
  /* ---------- the floor: diamonds of two marbles in a border of small tiles, what the years and the roof left of it ---------- */
  function floor() {
    b.box(13, F + .4, 10, mix(STONE, '#7c6a52', .55), 0, -.4, -4, { surf: 'concrete', wear: .5, fr: -1, big: false });
    const y = F + .014, x0 = -6.15, z0 = -8.70, x1 = 6.15, z1 = .60, A = col('#c9bd9f'), B = col('#3a3a36'), R = col('#8a4a34'), dust = mix(b.ctx.sand, '#8d7656', .4), worn = (c, x, z) => c.clone().lerp(dust, clamp(1.15 * vnoise(x * .55 + seed, z * .55, 4) - .30, 0, .42)), put = (s, pts, c) => q(-1, s, pts.map(([x, z]) => [x, y, z]), [0, 1, 0], pts.map(([x, z]) => worn(c, x, z))), rect = (a, c, d, e, k) => put('tile', [[a, c], [d, c], [d, e], [a, e]], k), under = (x, z) => Math.abs(x - VX) < W / 2 - .1 && Math.abs(z - VZ) < D / 2 - .1;
    const frame = (o, k, len) => { const t = .15, a = x0 + o, d = x1 - o, c = z0 + o, e = z1 - o, run = (p0, p1, f) => { const n = Math.max(1, Math.round((p1 - p0) / len)); for (let i = 0; i < n; i++) f(lerp(p0, p1, i / n), lerp(p0, p1, (i + 1) / n), k(i)); }; run(a, d, (p, r, c0) => { rect(p, c, r, c + t, c0); rect(p, e - t, r, e, c0); }); run(c + t, e - t, (p, r, c0) => { rect(a, p, a + t, r, c0); rect(d - t, p, d, r, c0); }); };
    frame(0, () => A, 3.2); frame(.15, () => B, 3.2); frame(.3, i => i % 2 ? A : R, .3); frame(.45, () => A, 3.2); frame(.6, () => B, 3.2);
    const o = .75, s = .6; for (let i = 0; i < 18; i++) for (let j = 0; j < 13; j++) {
      const x = x0 + o + i * s, z = z0 + o + j * s, mx = x + s / 2, mz = z + s / 2; if (under(mx, mz)) continue; const gone = vnoise(mx * .8 + seed, mz * .8, 9);
      [[[x, z], [x + s, z]], [[x + s, z], [x + s, z + s]], [[x + s, z + s], [x, z + s]], [[x, z + s], [x, z]]].forEach(([p, r], v) => { if (.5 * rnd(i * 41 + j, 61 + v) + gone > 1.13) return; put('plastic', [p, r, [mx, mz]], sh(v % 2 ? B : mix(A, '#b99a6a', (i + j) % 2 ? 0 : .35), .84 + .26 * rnd(i * 7 + (v === 2 ? j + 1 : j) * 53 + (v === 1 ? 7 : 0), 62 + v % 2))); });
    }
    flush({ tile: .5, plastic: .5 });
  }
  /* ---------- the front: one column stands and carries a bit of what it carried, one broke, one lies there ---------- */
  function portico() {
    for (const p of P.cols) { M('plinth', p.x, F, p.z, { ...stone, fr: p.fr + 1, ry: p.x < 0 ? 0 : PI / 2 }); M(p.h > 2 ? 'column' : 'stump', p.x, F, p.z, { ...stone, fr: p.fr, ry: .11 }); if (p.h > 2) M('archbit', p.x, F + 2.79, p.z, { ...stone, fr: p.fr, ry: .02 }); }
    for (let i = 0; i < 7; i++) M('step', i - 3, F, 1, { ...stone, tint: { stone: sh(STONE, .86 + .2 * rnd(i, 71)) }, fr: P.step.fr });
    P.drums.forEach((s, i) => M(i === 1 ? 'drumbroken' : 'drum', s.x, s.y, s.z, { ...stone, ry: s.ry, fr: s.fr }));
    const s = P.arch; b.group(s.x, s.y, s.z, s.ry, () => { M('architrave', 0, 0, 0, { ...stone, fr: s.fr }); b.sign((g, w, h) => { g.textAlign = 'center'; g.textBaseline = 'middle'; let px = h * .9; const t = 'BANK  OF  ELSEWHERE', f = () => { g.font = `700 ${px}px Georgia,"Times New Roman",serif`; }; f(); px *= Math.min(1, w * .96 / g.measureText(t).width); f(); for (const [o, k] of [[.045, '#e9d9b4'], [0, '#3b2a1c']]) { g.fillStyle = k; g.fillText(t, w / 2 + o * px, h * .54 + o * px); } }, 2.72, .27, 0, .095, .109, { bg: null }); });
    for (const { a, d, fr } of P.beams) b.beam(a, d, .12, '#6b4d33', { surf: 'wood', wear: .6, fr });
    const fr = P.walls[2].l.filter((s, i) => i % 2 === 0).sort((p, q) => Math.abs(p.z + 1) - Math.abs(q.z + 1))[0].fr; b.group(-6.15, F, -1, PI / 2, () => { b.box(.62, .92, .06, '#6b4327', -.05, .9, .03, { surf: 'wood', wear: .4, fr, big: false }); b.box(.50, .66, .05, '#7d5030', -.05, 1.0, .06, { surf: 'wood', wear: .4, fr, big: false }); });      // the board of the telephone, however low the wall behind it is by now
  }
  function rubble() { for (const [n, x, y, z, ry, m] of [['heapa', -6.12, F, -4.7, PI / 2], ['heapb', -5.35, F, .62, PI, 1], ['heapa', 6.12, F, -6.75, -PI / 2, 1], ['heapb', 5.3, F, -8.62, 0], ['heapa', -5, 0, .96, 0, 1], ['heapa', 6.46, 0, -4.7, PI / 2]]) M(n, x, y || P.ground(x, z) + .02, z, { ...stone, ...(y ? {} : { tint: { stone: STONE, dust: mix(b.ctx.sand, STONE, .2) } }), ry, mirror: !!m, fr: -1 }); }
  /* ---------- the strong room ---------- */
  function vault() {
    const [back, left, right, roof, f0, f1, over] = P.vault, o = { tint: { steel: '#5c6c64', strap: '#6d7b72' }, wear: { steel: .42, bare: .22, plastic: .25 } };
    b.group(VX, F, VZ, 0, () => {
      M('vwall', -W / 2, 0, 0, { ...o, ry: -PI / 2, fr: left.fr }); M('vwall', W / 2, 0, 0, { ...o, ry: PI / 2, fr: right.fr }); M('vwall', 0, 0, -D / 2, { ...o, ry: PI, s: [W / D, 1, 1], fr: back.fr }); M('vroof', 0, H, 0, { ...o, fr: roof.fr });
      for (const [s, m] of [[f0, false], [f1, true]]) M('vfront', 0, 0, D / 2, { ...o, mirror: m, fr: s.fr }); M('vlintel', 0, 2.2, D / 2, { ...o, fr: over.fr }); for (const y of HINGE) M('vhinge', -.85, y, D / 2 + .2, { ...o, fr: f0.fr });
      b.box(1.16, .25, .026, '#b08a3e', 0, 2.625, D / 2 + .047, { surf: 'plastic', wear: .3, fr: over.fr, big: false }); b.sign('STRONG ROOM', 1.1, .21, 0, 2.645, D / 2 + .036, { bg: null, fg: '#22180c', font: 'script' });
      b.in(() => {
        const st = (w, h, d, x, y, z, fr, k = '#93a398') => b.box(w, h, d, k, x, y, z, { surf: 'steel', wear: .3, fr, big: false }); st(3.8, .014, 4, 0, 0, 0, -1, '#8f8e86'); st(1.5, .024, .47, 0, 0, D / 2 - .165, -1, '#a5a59c'); st(3.8, H, .012, 0, 0, -D / 2 + .406, back.fr); for (const [k, s] of [[-1, f0], [1, f1]]) st(1.15, H, .012, k * 1.325, 0, D / 2 - .406, s.fr); st(1.5, .7, .012, 0, 2.2, D / 2 - .406, over.fr); for (const e of [-1, 1]) { st(.16, H, .016, e * 1.15, 0, -D / 2 + .414, back.fr, '#7c8b81'); } st(3.8, .16, .016, 0, 1.38, -D / 2 + .416, back.fr, '#7c8b81'); M('vceil', 0, H, 0, { ...o, fr: roof.fr });
        for (const [k, s] of [[-1, left], [1, right]]) b.group(k * 1.9, 0, 0, -k * PI / 2, () => { st(4, .24, .012, 0, 2.66, .006, s.fr); ['safesa', 'safesa', 'safesb'].forEach((n, i) => { M(n, (i - 1) * 1.31, 0, 0, { ...o, fr: s.fr }); b.sign(plates(i), 1.31, 2.5, (i - 1) * 1.31, .1, .156, { bg: null }); }); for (const e of [-1, 1]) M('safesend', e * 1.965, 0, 0, { mirror: e < 0, fr: s.fr }); });
      });
    });
  }
  /* ---------- from hundreds of metres away ---------- */
  function far() { for (const w of P.walls) for (const s of w.l) if (s.h > .3) b.far(s.w, s.h, s.d, STONE, s.x, s.y, s.z, { ry: s.ry }); b.far(W, H + .4, D, '#4d5852', VX, F, VZ); b.far(.5, 3.2, .5, STONE, -2.4, F, 1.1); b.far(3, .5, .3, STONE, -4, 0, 3.8); }
}
// numbers and keyholes of the deposit boxes, painted on one sheet for a whole rank of them. 2: the rank where four stand open (OPEN as in site_bank.py)
const SHEETS = [], OPEN = [8, 13, 17, 24], plates = no => SHEETS[no] ||= (g, w, h) => {
  const cells = []; for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) cells.push([i / 2, .41 * j, .5, .41]); for (let j = 0; j < 7; j++) for (let i = 0; i < 3; i++) cells.push([i / 3, .82 + .24 * j, 1 / 3, .24]);
  cells.forEach(([x, y, cw, ch], k) => { if (no === 2 && OPEN.includes(k)) return; const X = (x + cw / 2) * w, Y = h * (1 - (y + ch / 2) / 2.5), u = w / 1.31; g.fillStyle = '#e3cd8e'; g.fillRect(X - .062 * u, Y - .072 * u, .124 * u, .052 * u); g.fillStyle = '#1d140a'; g.font = `700 ${.05 * u}px Georgia,serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(101 + no * 25 + k), X, Y - .045 * u); for (const s of [-1, 1]) { g.beginPath(); g.arc(X + s * .045 * u, Y + .03 * u, .014 * u, 0, 7); g.fill(); g.fillRect(X + (s * .045 - .006) * u, Y + .03 * u, .012 * u, .032 * u); } });
};
