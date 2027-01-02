// Forest and marsh. How this works: index.js. Trunks, limbs, rock and wood are from Blender (tools/forge/make/site_wildwood.py), leaves and grass are cards hung on them here
import * as T from 'three'; import { weld } from '../../quick.js'; import { PI, TAU, clamp, lerp, rng } from '../../lib.js';
const { sin, cos, sqrt, abs, hypot } = Math, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), C = c => new T.Color(c), dir = (a, up) => V(sin(a) * cos(up), sin(up), cos(a) * cos(up));

/* ---------- leaves: cards that are bent, with a colour for every corner, so that a crown is dark inside and light outside ---------- */
function foliage(t) {
  const P = [], N = [], K = [], U = [], cells = {}, cell = n => cells[n] ||= (() => { const q = t.cards(); q.leaf(V(), V(0, 1, 0), 1, 1, n, '#ffffff', V(0, -1, 0)); const a = q.done().attributes.aCard.array; let b = [9, 9, -9, -9]; for (let i = 0; i < a.length; i += 2) b = [Math.min(b[0], a[i]), Math.min(b[1], a[i + 1]), Math.max(b[2], a[i]), Math.max(b[3], a[i + 1])]; return b; })();
  const tri = (pts, n, soft) => { const [u0, v0, u1, v1] = cell(n); for (const [p, x, y, c] of pts) { const m = p.clone().sub(soft).normalize(); P.push(p.x, p.y, p.z); N.push(m.x, m.y, m.z); K.push(c.r, c.g, c.b); U.push(lerp(u0, u1, x), lerp(v0, v1, y)); } };
  return {
    // a flat spray that hangs over its own rib like a roof: o its root, along a at the slope up, l long and w wide. roof: how far its sides hang, arch: how far its middle is lifted (0: two triangles, else four). tones: root, side, tip
    // one half of the picture is used for both sides. mid: where it is widest, wide: how far past the picture its corners reach (only to the right at the rim of the sheet: there is nothing beside it, while a place below zero means wood)
    spray(o, a, up, l, w, n, soft, [c0, c1, c2], { roof = .2, arch = 0, mid = .09, wide = 1.02, right = false } = {}) {
      const d = dir(a, up), s = V(cos(a), 0, -sin(a)), at = (v, x) => o.clone().addScaledVector(d, l * v).addScaledVector(s, x * w / 2).add(V(0, arch * l * 4 * v * (1 - v) - roof * w * abs(x), 0)), u = x => right ? .5 + x / 2 : .5 - x / 2, m = c0.clone().lerp(c2, .55);
      for (const e of [-1, 1]) { const S = [at(mid, e * wide), u(wide), mid, c1], R = [at(0, 0), .5, 0, c0], X = [at(1.1, 0), .5, 1.1, c2]; if (arch) { const M = [at(.5, 0), .5, .5, m]; tri([R, S, M], n, soft); tri([M, S, X], n, soft); } else tri([R, S, X], n, soft); }
    },
    // a tuft of leaves: p its middle, out the way it faces, s its size, folded back by cup along one diagonal. tone(p): colour there. roll null: its picture stays upright
    tuft(p, out, s, n, soft, tone, cup = .2, roll = null, h = s) {
      const o = out.clone().normalize(), a = V().crossVectors(abs(o.y) > .93 ? V(1, 0, 0) : V(0, 1, 0), o).normalize(), b = V().crossVectors(o, a); if (roll !== null) { a.applyAxisAngle(o, roll); b.applyAxisAngle(o, roll); }
      const q = [[0, 0, 1], [1, 0, 0], [1, 1, 1], [0, 1, 0]].map(([x, y, back]) => { const r = p.clone().addScaledVector(a, (x - .5) * s).addScaledVector(b, (y - .5) * h).addScaledVector(o, (back ? -cup : cup * .35) * s); return [r, x, y, tone(r)]; }); for (const f of [[0, 1, 2], [0, 2, 3]]) tri(f.map(i => q[i]), n, soft);
    },
    // standing blades: root at o, turned a, leaning by lean metres at the top
    stand(o, a, lean, w, h, n, soft, lo, hi, top = 1) { const s = V(cos(a), 0, -sin(a)).multiplyScalar(w / 2), e = V(sin(a) * lean, h, cos(a) * lean), q = [[o.clone().sub(s), 0, 0, lo], [o.clone().add(s), 1, 0, lo], [o.clone().addScaledVector(s, top).add(e), 1, 1, hi], [o.clone().addScaledVector(s, -top).add(e), 0, 1, hi]]; for (const f of [[0, 1, 2], [0, 2, 3]]) tri(f.map(i => q[i]), n, soft); },
    // together with wood: names of moulds
    done(...moulds) {
      const k = t.plainKit(), l = []; for (const [m, o] of moulds) t.mould(k, m, o); if (!k.empty()) l.push(t.cards().done(k)); if (P.length) { const g = new T.BufferGeometry(); for (const [n, a, s] of [['position', P, 3], ['normal', N, 3], ['color', K, 3], ['aCard', U, 2]]) g.setAttribute(n, new T.Float32BufferAttribute(a, s)); l.push(g); }
      const q = t.plainKit(); for (const g of l) q.raw(g.index ? g.toNonIndexed() : g); const g = weld(q.geo()); g.computeBoundingSphere(); return g;
    },
  };
}
// a piece of a tree lies on its trunk, not on the box round its leaves: [x0, y0, z0, x1, y1, z1] is what its body gets
const slim = (g, [a, b, c, d, e, f]) => { g.computeBoundingBox = () => { g.boundingBox = new T.Box3(V(a, b, c), V(d, e, f)); }; g.computeBoundingBox(); return g; };

export default (S, t) => {
  const W = (n, o) => ['wildwood/' + n, o], big = n => W(n, { s: 2 });
  const tree = (n, leaves, y1, y2, boxes) => { const all = (lo, hi) => { const q = foliage(t); leaves(q, y => y >= lo && y < hi); return q; }; S[n] = ['card', null, () => all(-9, 99).done(big(n))]; S[n].bits = [() => slim(all(-9, y1).done(big(n + '_a')), boxes[0]), () => slim(all(y1, y2).done(big(n + '_b')), boxes[1]), () => slim(all(y2, 99).done(big(n + '_c')), boxes[2])]; };
  const shade = (lo, hi, y0, y1, R, x0 = 0, z0 = 0) => { const a = C(lo), b = C(hi); return (p, k = 0) => a.clone().lerp(b, clamp(.12 + .55 * clamp(hypot(p.x - x0, p.z - z0) / R) ** 1.5 + .45 * clamp((p.y - y0) / (y1 - y0)) - .1 + k)); };

  /* ---------- spruce: boughs in whorls, each a roof that hangs over the next ---------- */
  tree('spruce', (q, mine) => {
    const r = rng(3), rows = [[1.8, 3.3, -.22, 6, 1], [3.1, 3.15, -.34, 6, 0], [4.3, 2.85, -.38, 6, 0], [5.45, 2.5, -.38, 5, 0], [6.55, 2.2, -.36, 5, 0], [7.6, 1.9, -.32, 5, 0], [8.6, 1.6, -.26, 5, 0], [9.55, 1.3, -.18, 4, 0], [10.45, 1.0, -.05, 4, 0], [11.3, .72, .15, 4, 0]];
    rows.forEach(([y, L, up, n, arch], i) => { for (let j = 0; j < n; j++) { const a = (j + i * .41 + (r() - .5) * .35) / n * TAU, l = L * (.84 + r() * .3), h = y + (r() - .5) * .5, k = i / 9, tn = r() * .5; if (!mine(h)) continue; q.spray(V(sin(a) * .06, h, cos(a) * .06), a, up, l, l * lerp(1.15, 1.25, k), 'spruce', V(0, h - L * .9, 0), [C('#10160c').lerp(C('#2a361a'), k), C('#1f2b17').lerp(C('#3a4826'), tn + k * .3), C('#3b4a25').lerp(C('#596a35'), tn + k * .4)], { roof: arch ? .2 : lerp(.27, .22, k), arch: arch ? .07 : 0 }); } });
    if (mine(12)) for (const a of [.3, 1.87]) q.stand(V(0, 11.3, 0), a, 0, .8, 2.3, 'spruce', V(0, 9, 0), C('#2a361a'), C('#5b6b36'), 1);
    for (const a of [.9, 2.47]) for (const [lo, hi, w] of [[2, 4.6, 2.9], [4.6, 12.2, 2.5]]) if (mine(lo + .01)) q.stand(V(0, lo, 0), a, 0, w, (hi - lo) * (lo < 4 ? 1.9 : 1), 'spruce', V(0, lo - 1, 0), C('#1a2412'), C('#243016'), 1);      // the dark inside, so that no sky shows between the boughs
  }, .8, 4.6, [[-.5, -.5, -.5, .5, .9, .5], [-.25, .8, -.25, .35, 4.6, .3], [-.35, 4.6, -.35, .45, 13, .4]]);

  /* ---------- oak: a cloud of leaves at the end of every limb ---------- */
  const cloud = (q, r, c, R, n, size, cell, tone, soft, o = {}) => { for (let i = 0; i < n; i++) { const y = 1 - (i + .5) / n * 1.8, a = i * 2.4 + r() * .8, w = sqrt(Math.max(0, 1 - y * y)), out = V(sin(a) * w, y, cos(a) * w), p = c.clone().addScaledVector(V(out.x, out.y * (o.flat || .8), out.z), R * (.5 + .2 * r())), k = (r() - .5) * .3; out.add(V((r() - .5) * 1.1, (r() - .5) * .8 + (o.lift || 0), (r() - .5) * 1.1)); const s = size * (.82 + r() * .36); q.tuft(p, out, s, cell, soft, e => tone(e, k), o.cup ?? .22, o.roll === undefined ? r() * TAU : o.roll, s * (o.long || 1)); } };
  tree('oak', (q, mine) => {
    if (!mine(7)) return; const r = rng(11), tone = shade('#151a0b', '#57642a', 4, 11, 4.8), soft = V(0, 5, 0);
    for (const [x, y, z, R, n] of [[2.5, 7.3, 1.2, 2.0, 7], [-2.3, 7.5, 1.6, 2.0, 7], [.6, 8.4, -1.9, 2.0, 7], [.1, 9.6, .1, 1.7, 7], [-2.8, 5.3, -2.0, 1.6, 6], [2.9, 5.8, -1.8, 1.7, 6], [-3.0, 6.8, -.5, 1.4, 4], [.5, 6.6, 2.9, 1.7, 6]]) cloud(q, r, V(x, y, z), R, n, R * 1.55, 'oak', tone, soft);
  }, .9, 2.4, [[-.6, -.5, -.6, .6, 1, .6], [-.3, .9, -.3, .5, 2.4, .4], [-1, 2.4, -1, 1, 9, 1]]);

  /* ---------- birch: a slim crown, its twigs hang ---------- */
  tree('birch', (q, mine) => {
    if (!mine(7)) return; const r = rng(13), tone = shade('#232c10', '#6f7736', 3.5, 11.5, 3), soft = V(.1, 5, 0);
    for (const [x, y, z, R, n] of [[1.25, 5.7, .9, 1.2, 5], [-1.3, 6.5, -.3, 1.25, 5], [.75, 7.1, -1.35, 1.2, 5], [-.55, 7.9, 1.0, 1.25, 6], [1.15, 8.6, .15, 1.15, 5], [.15, 9.8, -.1, 1.15, 6], [-.75, 9.0, -.9, .9, 4]]) cloud(q, r, V(x, y, z), R, n, R * 1.75, 'birch', tone, soft, { roll: 0, long: 1.3, lift: -.1, flat: 1, cup: .18 });
  }, .75, 3.9, [[-.3, -.5, -.3, .35, .85, .3], [-.15, .75, -.15, .3, 3.9, .3], [-.3, 3.9, -.3, .6, 10.6, .4]]);

  /* ---------- the tree of the marsh: a foot like a tent, moss in long beards ---------- */
  tree('mosstree', (q, mine) => {
    const r = rng(31), soft = V(0, 4, 0), tone = shade('#20280f', '#6a7336', 4, 9.5, 3), old = C('#2e3319'), pale = C('#7d7f58');
    for (let i = 0; i < 7; i++) {
      const a = i * 2.4 + .4, y = 3.7 + i * .56, l = 2.75 - .17 * i, at = f => V(.12 + sin(a) * l * f, y + (f < .5 ? .75 * f * 2 : .75 + .2 * (f - .5) * 2), .05 + cos(a) * l * f); if (!mine(y)) continue;
      for (const [f, turn] of [[.42, .3], [.72, 1.9]]) { const p = at(f), h = 1.5 + r() * .9, w = .95 + r() * .4; q.stand(p.clone().add(V(0, -h, 0)), a + turn + r() * .5, (r() - .5) * .3, w, h + .06, 'moss', V(0, y - 1.5, 0), pale.clone().multiplyScalar(.8 + r() * .3), old, 1); }
      const e = at(.86); cloud(q, r, e.add(V(0, .25, 0)), .95, 3, 1.75, 'birch', tone, soft, { flat: .5, lift: .7, cup: .2 });
    }
    if (mine(8)) cloud(q, r, V(.2, 7.75, .1), .95, 5, 1.75, 'birch', tone, soft, { flat: .6, lift: .5 });
  }, 1.35, 4.5, [[-.9, -.9, -.9, .9, 1.5, .9], [-.35, 1.35, -.35, .5, 4.5, .4], [-.8, 4.5, -.8, .9, 8, .9]]);

  /* ---------- low growth ---------- */
  S.sapling = ['card', null, () => { const q = foliage(t), r = rng(8), tone = shade('#1f290e', '#616e2f', .3, 2.2, .9); for (let i = 0; i < 12; i++) { const a = i * 2.4, y = .62 + i * .12, l = .12 + .44 * sin((i + 2.5) / 14 * PI), p = V(sin(a) * l, y, cos(a) * l), k = (r() - .5) * .3; q.tuft(p, V(sin(a) * (.3 + r() * .7), .5 + r() * .7, cos(a) * (.3 + r() * .7)), .66 + r() * .2 - i * .012, i % 3 ? 'oak' : 'birch', V(0, .2, 0), e => tone(e, k), .24, r() * TAU); } return q.done(W('sapling')); }];
  const dg = C('#1a2410'), mg = C('#303e1b'), lg = C('#4b5b2b');
  const fern = (n, arch, seed) => () => { const q = foliage(t), r = rng(seed); for (let i = 0; i < n; i++) { const inner = arch && i >= n - 2, a = i / (inner ? 2 : n - (arch ? 2 : 0)) * TAU + r() * .6, l = inner ? .66 : .78 + r() * .34, k = r() * .5, c = f => f.clone().lerp(C('#66753a'), k * .5); q.spray(V(sin(a) * .03, -.03, cos(a) * .03), a, inner ? 1.1 : .36 + r() * .36, l, l * .44, 'fern', V(0, -.9, 0), [dg, c(mg), c(lg)], { roof: .16, arch: inner ? 0 : arch, mid: .5, wide: 1.35, right: true }); } return q.done(); };
  S.fern = ['card', null, fern(7, .13, 4)]; S.fern.lo = fern(6, 0, 4);
  // the blades lean away from the middle: a tussock, no cross
  const sward = (n, h, w, cell, lo, hi, lean, seed, top = 1.25) => { const q = foliage(t), r = rng(seed), a0 = C(lo), b0 = C(hi); for (let i = 0; i < n; i++) { const a = i / n * TAU + r() * .5, d = w * .16, k = r() * .6, H = h * (.78 + r() * .4); q.stand(V(sin(a) * d, -.07, cos(a) * d), a, lean * (.6 + r() * .8), w * (.75 + r() * .3), H, cell, V(0, -2.5, 0), a0.clone().multiplyScalar(.55 + k * .3), a0.clone().lerp(b0, .55 + k), top); } return q; };
  S.grass = ['card', null, () => sward(4, .56, .66, 'grass', '#3e4720', '#747a3e', .2, 21).done()];
  // reeds with their cobs: these stand out of the picture, so that one sees them against the sky
  const cobs = q => { const r = rng(5); for (let i = 0; i < 3; i++) { const a = i * 2.2 + .5, l = .22 + r() * .2, x = sin(a) * l, z = cos(a) * l, h = 1.75 + r() * .4; q.push([x, z, h, (r() - .5) * .16]); } return q; };
  S.cattails = ['card', null, () => { const q = sward(5, 2.0, 1.2, 'reeds', '#3a3a1d', '#7a7340', .22, 6, 1.1), k = t.plainKit(); for (const [x, z, h, e] of cobs([])) { t.limb(k, [[x, 0, z], [x + e, h, z]], .012, .007, 1, 3, '#6b6a3a'); k.cyl(.026, .03, .26, p => p.y > .1 ? '#7a5232' : '#4a2c18', x + e * .93, h - .12, z, 0, 0, 0, 5); } const o = t.plainKit(), g = t.cards().done(k); for (const x of [q.done(), g]) o.raw(x.index ? x.toNonIndexed() : x); const m = weld(o.geo()); m.computeBoundingSphere(); return m; }];
  S.cattails.lo = () => sward(4, 2.1, 1.3, 'reeds', '#3a3a1d', '#756e3c', .15, 6, 1.1).done();

  /* ---------- what lies there. 'leaf' as the first word of the log: where it lies must not change (world.js skips 'solid' things on slopes) ---------- */
  const lies = (n, kind, o) => { S[n] = [...kind, null].slice(0, 1).concat(k => { t.mould(k, 'wildwood/' + n, o); }, kind.slice(1)); S[n].lo = k => { t.mould(k, `wildwood/${n}_lo`, o); }; };
  lies('mosslog', ['leaf', 'solid'], { wear: { rock: 1 } }); lies('mossrock', ['solid'], { wear: { rock: .74 } }); lies('drowned', ['solid']); lies('pipe', ['solid'], { wear: { iron: .8 } }); lies('mushrooms', ['small']); lies('lily', ['small']);
  S.drowned.bits = ['_a', '_b', '_c'].map((n, i) => k => { t.mould(k, 'wildwood/drowned' + n); return slim(k.geo(), [[-.5, -.4, -.5, .5, 1, .5], [-.3, .95, -.35, .7, 4.2, .45], [0, 4.2, -.4, 1.3, 7.3, .5]][i]); });
};
const post = (r, h, x, z) => ({ cyl: [r, h], y: h / 2, ...(x && { x }), ...(z && { z }) }), falls = (F, kg) => ({ k: 'steel', F, kg, snd: 'snap' });
export const hit = {
  spruce: { gives: falls(3.2e5, 230), solid: [[post(.3, 7)]] }, oak: { gives: falls(4.6e5, 320), solid: [[post(.42, 6)]] }, birch: { gives: falls(1.7e5, 120), solid: [[post(.17, 6)]] }, mosstree: { gives: falls(2.6e5, 190), solid: [[post(.5, 5)]] }, drowned: { gives: falls(2.2e5, 150), solid: [[post(.35, 4)]] },
  mosslog: { solid: [[{ box: [5.1, .62, .62], x: .02, y: .24 }]] }, mossrock: { solid: [[{ cyl: [.88, 1.5], x: -.08, y: .06 }], [{ ball: .36, x: .9, y: .04, z: -.52 }]] },
  pipe: { solid: [[{ box: [2.0, .55, .6], y: 1.10 }], [{ cyl: [.38, 1.1], x: 1.1, y: .45 }], [{ cyl: [.38, 1.1], x: -1.1, y: .45 }]] },
  sapling: { soft: { r: .45, h: 1.9, drag: 45, snd: 'cloth', puff: '#5c6a30' } }, fern: { soft: { r: .55, h: .6, drag: 10, snd: 'cloth', puff: '#4c5a28' } }, cattails: { soft: { r: .55, h: 2, drag: 25, snd: 'cloth', puff: '#8a8050' } }, grass: { soft: { r: .35, h: .5, drag: 2, snd: 'cloth' } }, mushrooms: { soft: { r: .3, h: .22, drag: 1, snd: 'squish' } },
};
