// Doors, windows, switches, the big shutter, winch and hook of the garage (modelled in tools/forge/make/site_workfit.py). This file must not import buildings.js, homes.js or workshop.js (they import it).
import * as T from 'three'; import { PI } from '../../lib.js'; import { model } from '../moulds.js'; import * as DEPOT from '../depot/fittings.js'; import * as FILL from '../filling/fittings.js';
const S = 'workfit/', IRON = '#6c7268', TIN = '#92978c', YELLOW = '#c9982a', WEAR = { bare: .2, steel: .44, sheet: .42, concrete: .5, wood: .5 };

/* ---------- round an opening. Walls break, so every side is a piece of its own that leaves with the wall it is fixed to (the numbers as in filling/fittings.js) ---------- */
export function frame(b, q) {
  const { x, y, w, h, t, glass, door } = q; if (door && door !== 'wood') return FILL.frame(b, { trim: IRON, ...q });
  const L = b.solids.length, n = w > 1.9 && b.solids[L - 1].w < w - .01 ? Math.ceil(w / 1.7) : 1, over = i => L - n + i, left = L - n * (y > 0 ? 2 : 1) - 1, right = L + (glass ? 1 : 0), k = t / .2, o = { tint: { iron: IRON, yellow: YELLOW, tin: TIN, trim: '#8a7355' }, wear: WEAR };
  const put = (name, X, Y, s, fr, more) => b.mould(S + name, X, Y, 0, { ...o, s, fr, ...more }), two = (name, ...a) => { put(name + '_o', ...a); b.in(() => put(name + '_i', ...a)); }, sides = f => { for (const s of [-1, 1]) f(x + s * w / 2, s < 0 ? left : right, { mirror: s < 0 }); };
  if (door) { for (const e of [0, PI]) b.in(() => b.group(x, y, 0, e, () => { for (const s of [-1, 1]) put('wood_post', s * w / 2, 0, [1, h + .075, k], s * (e ? -1 : 1) < 0 ? left : right, { mirror: s < 0 }); put('wood_head', 0, h, [w - .092, 1, k], over(0)); })); return; }
  const piece = (i, end) => { const a = i ? -w / 2 + w * i / n : end - w / 2, e = i < n - 1 ? -w / 2 + w * (i + 1) / n : w / 2 - end; return [x + (a + e) / 2, e - a]; };      // along: parts that meet in the middle of the hole
  if (!glass) {      // the big one, for a shutter that hangs 20 cm behind the middle of the wall
    sides((X, fr, m) => { two('gate_post', X, y, [1, h / 3.2, 1], fr, m); b.mould(S + 'guard', X - (X > x ? -1 : 1) * .055, y - .12, .1, { ...o, fr }); }); b.mould(S + 'sill_gate', x, y, 0, { ...o, s: [w - .092, 1, 1], wear: .55, fr: -1 });
    for (let i = 0; i < n; i++) { const [X, l] = piece(i, .045), [B, L1] = piece(i, -.10); put('gate_head_o', X, y + h, [l, 1, 1], over(i)); b.in(() => { put('rollbox', B, y + h, [L1, 1, 1], over(i)); if (i) put('rollbox_strap', B - L1 / 2, y + h, 1, over(i)); for (const s of [-1, 1]) if (s < 0 ? !i : i === n - 1) { put('rollbox_end', B + s * L1 / 2, y + h, 1, over(i), { mirror: s < 0 }); put('rollbox_strap', B + s * (L1 / 2 - .025), y + h, 1, over(i)); } }); }
    return;
  }
  sides((X, fr, m) => { put('win_post_o', X, y, [1, h + .022, k], fr, m); b.in(() => put('win_post_i', X, y, [1, h + .055, k], fr, m)); });
  for (let i = 0; i < n; i++) { const [X, l] = piece(i, .030), [U, m] = piece(i, -.05); two('win_head', X, y + h, [l, 1, k], over(i)); two('win_sill', U, y, [m, 1, k], L - 2 * n + i); }
  const wide = w > 1.7; put(wide ? 'sash_high' : 'sash_low', x, y, wide ? [w / 2, h / .7, 1] : [w / 1.4, h, 1], L);      // bars: they go with the glass
}

/* ---------- things with a life of their own ---------- */
// sheet steel with braces, boards on ledges; the office has the better one, with panels
export function door(s) { if (s.style === 'wood' && s.c === '#7d6a50') return DEPOT.door(s); const g = model(S + (s.style === 'wood' ? 'door_board' : 'door_iron'), { tint: { door: s.c }, wear: { steel: .42, bare: .35, wood: .55 }, mirror: s.side < 0 }); g.scale.set(s.w / .88, s.h / 2.02, 1); return g; }
// roll: handles.js gives its height, 1 when the curtain hangs down (it used to squeeze it). Here the slats go up into the box: what is above the lower edge of the box lies flat in it. One mesh, touched only while it moves
export function shutter(s) {
  const g = model(S + 'shutter', { tint: { slat: s.c }, wear: { bare: .34, steel: .58 } }), k = s.h / 3.2, l = g.children.map(m => { m.geometry.computeBoundingSphere(); const p = m.geometry.attributes.position; return [p, p.array.slice()]; }); let was = 1; g.scale.set(s.w / 4.1, k, 1); const out = new T.Group(); out.add(g);
  out.userData.roll = { position: {}, scale: { get y() { return was; }, set y(v) { if (Math.abs(v - was) < 1e-4) return; was = v; const top = (s.h / 2 - (1 - v) * s.h) / k; for (const [p, a] of l) { for (let i = 1; i < a.length; i += 3) p.array[i] = Math.min(a[i], top); p.needsUpdate = true; } } } }; return out;
}
export const lightswitch = DEPOT.lightswitch;
export const crank = () => model(S + 'winch_crank', { wear: { bare: .3, wood: .4 } }), winchhook = () => model(S + 'winchhook', { wear: { bare: .25, steel: .45 } });
// chain, block and hook are one piece with 1.7 m of chain
export function hook(s) { const g = model(S + 'hook', { wear: { bare: .3, steel: .45 } }), k = (s.drop - .07) / 1.63; if (s.drop !== 1.7) for (const m of g.children) { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y > -1.63 ? y * k : y + 1.7 - s.drop); } m.geometry.computeBoundingSphere(); } return g; }

/* ---------- what stands still ---------- */
// the winch: n, the number of its first solid (base, left cheek, right cheek); c: its paint
export function winch(b, n, c) {
  const o = { tint: { paint: c }, wear: { steel: .5, bare: .35 } }; b.mould(S + 'winch_base', 0, 0, 0, { ...o, fr: n }); for (const s of [-1, 1]) b.mould(S + 'winch_cheek', s * .19, .1, 0, { ...o, mirror: s < 0, fr: n + (s < 0 ? 1 : 2) }); b.mould(S + 'winch_drum', 0, .55, 0, { ...o, fr: n + 1 }); b.mould(S + 'winch_brake', -.198, .1, 0, { ...o, fr: n + 1 }); b.mould(S + 'winch_gear', .140, .55, 0, { ...o, fr: n + 2 });
}
export function draw(b, P) {
  const X = .9, s = P.plates.find(s => Math.abs(s.x - X) < s.w / 2); if (s) b.in(() => b.mould(S + 'hook_eye', X, P.F + 4.05, P.zf - 2.6, { wear: .45, fr: s.fr }));      // the chain hook hangs on the roof, unless that has fallen in
}
