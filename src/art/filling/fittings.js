// Doors, windows, switches, the awning and the air machine of a filling station (modelled in tools/forge/make/site_fillfit.py; the pumps of the same set: ../pumps.js). This file must not import buildings.js, homes.js or filling.js (they import it).
import { model } from '../moulds.js'; import * as DEPOT from '../depot/fittings.js';
const S = 'fillfit/', TRIM = '#8d8a7e', WEAR = { bare: .12, steel: .38, concrete: .4, wood: .5 };

/* ---------- round an opening. Walls break, so every side is a piece of its own that leaves with the wall it is fixed to ---------- */
// b.wall() has just made: [the wall on the left], [under the hole], [over the hole] (long ones in several parts, from left to right), then comes the pane (if there is glass) and the wall on the right
export function frame(b, q) {
  const { x, y, w, h, t, glass, door } = q, L = b.solids.length, n = w > 1.9 && b.solids[L - 1].w < w - .01 ? Math.ceil(w / 1.7) : 1, over = i => L - n + i, left = L - n * (y > 0 ? 2 : 1) - 1, right = L + (glass ? 1 : 0), kind = glass ? 'win' : 'door', k = t / .2, tint = { trim: q.trim || TRIM }, slim = glass ? .050 : .046;
  const put = (name, X, Y, sx, sy, fr, o) => { b.mould(S + name + '_o', X, Y, 0, { s: [sx, sy, k], tint, wear: WEAR, fr, ...o }); b.in(() => b.mould(S + name + '_i', X, Y, 0, { s: [sx, sy, k], tint, wear: WEAR, fr, ...o })); }, both = (name, X, Y, sx, sy, fr) => b.mould(S + name, X, Y, 0, { s: [sx, sy, 1], wear: WEAR, fr });
  for (const s of [-1, 1]) put(kind + '_post', x + s * w / 2, y, 1, h + (glass ? .024 : .04), s < 0 ? left : right, { mirror: s < 0 });
  for (let i = 0; i < n; i++) {                                        // along: parts that meet in the middle of the hole, short of the posts at its ends
    const a = i ? -w / 2 + w * i / n : slim - w / 2, e = i < n - 1 ? -w / 2 + w * (i + 1) / n : w / 2 - slim, out = .05; put(kind + '_head', x + (a + e) / 2, y + h, e - a, 1, over(i));
    if (glass) { const a1 = i ? a : -w / 2 - out, e1 = i < n - 1 ? e : w / 2 + out; put('win_sill', x + (a1 + e1) / 2, y, e1 - a1, 1, L - 2 * n + i); }
  }
  if (door) return b.mould(S + 'step', x, y, 0, { s: [w - .088, 1, k], wear: .5, fr: -1 });      // lies on the floor, whatever happens to the wall
  if (w < 1) return b.mould(S + 'bars', x, y, 0, { s: [w / .5, h / .4, 1], wear: .5, fr: over(0) });
  const up = h - .42, nx = (q.nx || 2) * 2; both('transom', x, y + up, w - .096, 1, L); for (let i = 1; i < nx; i++) { const X = x - w / 2 + w * i / nx; if (i % 2) both('mullion', X, y + up + .016, 1, h - up - .064, L); else both('mullion', X, y + .05, 1, h - .098, L); }      // these go with the glass
}

/* ---------- things with a life of their own ---------- */
export function door(s) {
  if (s.style === 'wood') return DEPOT.door(s); const shop = s.style === 'glass', g = model(S + (shop ? 'door_shop' : 'door_tin'), { tint: { door: s.c }, wear: { steel: .36, bare: .3 }, mirror: s.side < 0 }); g.scale.set(s.w / (shop ? .95 : .88), s.h / 2.02, 1); return g;
}
export const lightswitch = DEPOT.lightswitch;

/* ---------- what stands still ---------- */
export function draw(b, P) {
  const { F, zf } = P, W = { x: -3.2, w: 3.4, top: F + .75 + 1.5 }, over = P.walls.filter(s => Math.abs(s.z - zf) < .2 && s.y > W.top - .05 && Math.abs(s.x - W.x) < W.w / 2).sort((a, c) => a.x - c.x);
  over.forEach((s, i) => b.mould(S + 'awning', W.x + (i - (over.length - 1) / 2) * 3.6 / over.length, W.top + .07, zf, { tint: i % 2 ? { one: P.c2, two: P.c1 } : { one: P.c1, two: P.c2 }, wear: { sheet: .22, steel: .5 }, fr: s.fr, s: [2 / over.length, 1, 1] }));
  const s = P.air, o = { fr: s.fr, tint: { body: P.c2, head: P.c1 }, wear: { steel: .42, bare: .3 } }; b.mould(S + 'air', s.x, s.y, s.z, o); b.mould(S + 'air_face', s.x, s.y, s.z, o); b.mould(S + 'air_hose', s.x, .043, s.z, o); b.sign('AIR', .15, .072, s.x, s.y + .444, s.z + .078, { bg: null, fg: '#efe4c8' });
}
