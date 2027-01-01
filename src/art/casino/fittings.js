// Doors, windows, curtains, switches of the casino (modelled in tools/forge/make/site_casinofit.py). This file must not import buildings.js, homes.js or casino.js (they import it).
import { PI } from '../../lib.js'; import { model } from '../moulds.js';
const S = 'casinofit/', OUT = '#d8c69c', IN = '#5f3422', WEAR = { wood: .3, bare: .16, steel: .42, plastic: .3 };

/* ---------- round an opening. Walls break, so every side is a piece of its own that leaves with the wall it is fixed to (the numbers as in filling/fittings.js) ---------- */
// wing: that door stands in two walls back to back, both its sides are in rooms. pair: the two leaves of the front door share what is between them
export function frame(b, q) {
  const { x, y, w, h, t, glass, door } = q, L = b.solids.length, n = w > 1.9 && b.solids[L - 1].w < w - .01 ? Math.ceil(w / 1.7) : 1, over = i => L - n + i, left = L - n * (y > 0 ? 2 : 1) - 1, right = L + (glass ? 1 : 0), k = t / .2, wing = door === 'wood', kind = glass ? 'win' : 'door', slim = glass ? .034 : .046, pair = door === 'glass' ? Math.sign(x) : 0;
  const put = (name, X, Y, sx, sy, fr, o) => b.mould(S + name, X, Y, 0, { s: [sx, sy, k], wear: WEAR, fr, ...o });
  const two = (name, X, Y, sx, sy, fr, o) => {
    const i = { ...o, tint: { trim: IN } }; b.in(() => put(name + '_i', X, Y, sx, sy, fr, i)); if (!wing) return put(name + '_o', X, Y, sx, sy, fr, { ...o, tint: { trim: OUT } });
    b.in(() => name === 'cap' ? b.mould(S + 'cap_o', X, Y, .2, { s: [sx, sy, 1], wear: WEAR, fr, ...i }) : put('deep_' + name.slice(5) + '_o', X, Y, sx, sy, fr, i));
  };
  for (const s of [-1, 1]) two((s === -pair ? 'mid' : kind) + '_post', x + s * w / 2, y, 1, h, s < 0 ? left : right, { mirror: s < 0 });
  for (let i = 0; i < n; i++) {                                        // along: parts that meet in the middle of the hole; the cap and the sill are wider than it
    const part = end => { const e = s => s === -pair ? Math.max(end, -.04) : end, a = i ? -w / 2 + w * i / n : e(-1) - w / 2, c = i < n - 1 ? -w / 2 + w * (i + 1) / n : w / 2 - e(1); return [x + (a + c) / 2, c - a]; }, [X, l] = part(slim), [U, m] = part(-.110), [V, r] = part(-.104);
    two(kind + '_head', X, y + h, l, 1, over(i)); two('cap', U, y + h, m, 1, over(i)); if (glass) two('win_sill', V, y, r, 1, L - 2 * n + i);
  }
  if (door) return wing ? b.in(() => put('threshold', x, y, w - .088, 1, -1)) : b.mould('fillfit/step', x, y, 0, { s: [w - .088, 1, k], wear: .5, fr: -1 });      // lies on the floor, whatever happens to the wall
  const [name, W, H] = w > 2.4 ? ['sash_wide', 2.8, 1.7] : w > 1.5 ? ['sash_mid', 2, 1.7] : ['sash_wing', 1.2, .9]; b.mould(S + name, x, y, 0, { s: [w / W, h / H, 1], wear: WEAR, fr: L });      // goes with the glass
}

/* ---------- things with a life of their own ---------- */
export function door(s) {
  const [n, w, h] = { glass: [S + 'door_glass', 1.06, 2.27], wood: [S + 'door_inner', .88, 2.02] }[s.style] || ['motelfit/door_store', .88, 2.02], g = model(n, { tint: { door: s.c }, wear: { steel: .44, bare: s.style === 'glass' ? .1 : .2, wood: .3, plastic: .3 }, mirror: s.side < 0 }); g.scale.set(s.w / w, s.h / h, 1); return g;
}
export function lightswitch() { const g = model(S + 'switch', { wear: { bare: .12 } }), l = model(S + 'toggle'); l.position.z = .010; g.add(l); g.userData.lever = l; g.traverse(o => { o.castShadow = false; }); return g; }

/* ---------- curtains at the four windows to the road: each half hangs with the wall beside the window, the pelmet with the wall over it ---------- */
export function draw(b, P) {
  const { F, zf } = P, zi = zf - .2, wall = P.walls.filter(s => s.k !== 'glass' && Math.abs(s.z - zf + .1) < .05), side = x => wall.find(s => s.h > 3 && Math.abs(s.x - x) <= s.w / 2 + .01)?.fr, over = (x, y) => wall.find(s => s.y > y - .2 && Math.abs(s.x - x) <= s.w / 2 + .01)?.fr;
  b.in(() => {
    for (const q of P.holes.f) {
      if (!q.glass) continue; const top = F + q.y + q.h + .36;
      for (const s of [-1, 1]) {                                       // seen from the room, so turned round; over the stage they end above its boards
        const x = q.x + s * q.w / 2, foot = F + (Math.abs(x + s * .2 - P.stage.x) < P.stage.w / 2 + .25 ? .24 : .035), n = q.w > 2.4 ? 4 : 3, l = (q.w / 2 + .44) / n, o = { ry: PI, mirror: s < 0, wear: WEAR }, fr = over(q.x + s * q.w / 4, F + q.y + q.h);
        b.mould(S + 'curtain', x, foot, zi, { ...o, fr: side(x + s * .2), s: [1, (top - .06 - foot) / 2.83, 1] });
        for (let i = 0; i < n; i++) b.mould(S + 'swag', q.x + s * l * (i + .5), top, zi, { ...o, fr, s: [l / .46, 1, 1] });
        b.mould(S + 'swag_end', q.x + s * (q.w / 2 + .44), top, zi, { ...o, mirror: s > 0, fr });
      }
    }
  });
}
