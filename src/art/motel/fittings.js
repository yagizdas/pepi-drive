// Doors, windows, curtains, blinds, switches of the motel (modelled in tools/forge/make/site_motelfit.py). This file must not import buildings.js, homes.js or motel.js (they import it).
import * as T from 'three'; import { PI, hash } from '../../lib.js'; import { model } from '../moulds.js';
const S = 'motelfit/', OUT = '#e4d9bd', IN = '#d3c5a0', WEAR = { wood: .36, bare: .22, steel: .42, plastic: .3 }, INNER = ['#9b8d74', '#7d6a50'], pale = (c, k) => new T.Color(c).lerp(new T.Color('#d6c8a4'), k);      // INNER: the doors of bath and office

/* ---------- round an opening. Walls break, so every side is a piece of its own that leaves with the wall it is fixed to (the numbers as in filling/fittings.js) ---------- */
export function frame(b, q) {
  const { x, y, w, h, t, glass, door, c } = q, L = b.solids.length, n = w > 1.9 && b.solids[L - 1].w < w - .01 ? Math.ceil(w / 1.7) : 1, over = i => L - n + i, left = L - n * (y > 0 ? 2 : 1) - 1, right = L + (glass ? 1 : 0), k = t / .2, room = INNER.includes(c), kind = glass ? 'win' : 'door', slim = glass ? .034 : .046; if (door === 'glass') b.accent = c;      // the first hole there is: its colour goes on the sashes too
  const put = (name, X, Y, sx, sy, fr, o) => b.mould(S + name, X, Y, 0, { s: [sx, sy, k], wear: WEAR, fr, ...o }), two = (name, X, Y, sx, sy, fr, o) => { const f = (e, c) => put(name + e, X, Y, sx, sy, fr, { ...o, tint: { trim: c } }); if (room) b.in(() => { f('_o', pale(c, .4)); f('_i', pale(c, .4)); }); else { f('_o', OUT); b.in(() => f('_i', IN)); } };
  for (const s of [-1, 1]) two(kind + '_post', x + s * w / 2, y, 1, h, s < 0 ? left : right, { mirror: s < 0 });
  for (let i = 0; i < n; i++) {                                        // along: parts that meet in the middle of the hole; the cap and the sill are wider than it
    const part = end => { const a = i ? -w / 2 + w * i / n : end - w / 2, e = i < n - 1 ? -w / 2 + w * (i + 1) / n : w / 2 - end; return [x + (a + e) / 2, e - a]; }, [X, l] = part(slim), [U, m] = part(-.098), [V, r] = part(-.090);
    two(kind + '_head', X, y + h, l, 1, over(i)); two('cap', U, y + h, m, 1, over(i)); if (glass) two('win_sill', V, y, r, 1, L - 2 * n + i);
  }
  if (door) return room ? b.in(() => put('threshold', x, y, w - .088, 1, -1)) : b.mould('fillfit/step', x, y, 0, { s: [w - .088, 1, k], wear: .5, fr: -1 });      // lies on the floor, whatever happens to the wall
  const [name, W, H] = w > 1.9 ? ['sash_shop', 2, 1.25] : w > 1 ? ['sash_room', 1.7, 1.2] : ['sash_bath', .5, .4]; b.mould(S + name, x, y, 0, { s: [w / W, h / H, 1], tint: { sash: b.accent }, wear: WEAR, fr: L });      // goes with the glass
}

/* ---------- things with a life of their own ---------- */
export function door(s) {
  const wood = s.style === 'wood', glass = s.style === 'glass', g = model(S + (glass ? 'door_glass' : !wood ? 'door_store' : INNER.includes(s.c) ? 'door_inner' : 'door_room'), { tint: { door: s.c }, wear: { steel: .44, bare: .24, wood: INNER.includes(s.c) ? .38 : .44, plastic: .3 }, mirror: s.side < 0 }); g.scale.set(s.w / (glass ? .9 : .88), s.h / 2.02, 1); return g;
}
export function lightswitch() { const g = model(S + 'switch', { wear: { bare: .15 } }), l = model(S + 'toggle'); l.position.z = .010; g.add(l); g.userData.lever = l; g.traverse(o => { o.castShadow = false; }); return g; }

/* ---------- what hangs: with the piece of wall over the window, or behind the shower ---------- */
export function draw(b, P) {
  const { F, zf, zb } = P, wall = P.walls.filter(s => s.k !== 'glass'), at = (x, z, top) => wall.find(s => Math.abs(s.z - z) < .15 && Math.abs(s.x - x) <= s.w / 2 + .001 && Math.abs(Math.sin(s.ry)) < .1 && (top ? s.y > F + 1.5 : s.y < F + .1))?.fr, zi = zf - .2;
  b.in(() => {
    for (const r of P.rooms) {
      const { X } = r, mid = X + .7, o = { fr: at(mid, zf - .1, 1), ry: PI, tint: { cloth: pale(r.cloth, .3) }, wear: WEAR }, foot = F + .78, hang = (n, x, k) => { b.mould(S + n, x, foot, zi - .070, o); for (const d of k) b.mould(S + 'rings', x + d, foot + 1.474, zi, o); };      // seen from the room, so turned round
      b.mould(S + 'rod_curtain', mid, foot + 1.474, zi, o); hang('curtain', X - .15, [0]); if (r.drawn) hang('curtain_wide', X + 1.28, [-.26, .26]); else hang('curtain_r', X + 1.55, [0]);
      const s = r.flip ? -1 : 1, e = X - s * 2.13, w = { fr: at(X - s * 1.34, zb + .1), mirror: s < 0, tint: { cloth: ['#b9cbc6', '#d2c49a', '#c59a8c'][Math.floor(hash(r.i, 5, P.seed % 9973) * 3)] }, wear: { bare: .2, plastic: .4 } }; b.mould(S + 'rail_shower', e, F + 2.04, zb + .2, w); b.mould(S + 'curtain_shower', e + s * .25, F + .22, zb + 1.15, w);
    }
    for (const [x, n] of [[-7.80, 'blind'], [-6.80, 'blind_up']]) b.mould(S + n, x, F + .8 + 1.25 - .012, zf - .168, { ry: PI, fr: at(x, zf - .1, 1), wear: WEAR });
  });
  b.mould(S + 'bell', -8.70, F + 1.18, zf, { fr: at(-8.70, zf - .1), wear: { bare: .2 } });
}
