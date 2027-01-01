// What hangs, stands and lies on a depot: how it looks. What one bumps into: art/station.js. No solids and no dice in here. The pieces: tools/forge/make/site_depotdecor.py
import { PI, hash } from '../../lib.js';
const S = 'depotdecor/', TINS = ['#8f8a7c', '#9a9078', '#7f8880', '#94857a'], PIPE = { pipe: '#85877f' };
// in front of a room, 0 is its middle
const ROOM = {
  shop(b, q, F) { b.mould(S + 'awning', 0, F + 2.72, .62, { rx: .16, tint: { band: q.band, steel: q.steel }, wear: .55 }); b.mould(S + 'arms', 0, F + 2.84, 0, { tint: { steel: q.steel } }); },
  toilets(b, q, F) { b.mould(S + 'soil', 0, 0, 0, { tint: { pipe: q.rust }, wear: .5 }); for (const x of [-.5, .5]) b.mould(S + 'louvre', x, F + 2.72, 0, { tint: { trim: q.trim }, wear: .5 }); },
  office(b, q, F) { b.mould(S + 'canopy', 1.25, F + 2.84, 0, { tint: { band: q.band, steel: q.steel }, wear: .5 }); },
  canteen(b, q, F) { b.mould(S + 'canopy', 1.25, F + 2.84, 0, { tint: { band: q.band, steel: q.steel }, wear: .5 }); b.mould(S + 'blind', -.72, F + 2.66, 0, { tint: { band: q.band, trim: q.trim, steel: q.steel } }); },
  store(b, q) { for (const s of [-1, 1]) b.mould(S + 'bollard', s * 1.42, 0, .2, { tint: { yellow: q.yellow, steel: q.steel }, wear: .6 }); },
  plant(b, q, F) {
    b.mould(S + 'grille', .85, F + 1.1, 0, { wear: .3 }); b.mould(S + 'soil', -1.95, 0, 0, { tint: { pipe: q.rust }, wear: .6 }); b.mould(S + 'warn', -.24, F + 1.85);
    b.in(() => { b.mould(S + 'boiler', 1.2, F, -4.5, { ry: -.35, tint: { body: '#66705f' }, wear: .45, fr: q.fr.boiler }); b.mould(S + 'plumbing', 0, F, 0, { tint: { rust: '#7a4a34' }, wear: .4 }); }); b.mould(S + 'flue', .5, F + 5.9, -5.2, { tint: { rust: q.rust } });
  },
  lounge(b, q, F) { b.mould(S + 'canopy', -1.25, F + 2.84, 0, { tint: { band: q.band, steel: q.steel }, wear: .5 }); },
};
export function draw(b, q, P) {
  const { F, f1, zb, w0, w1, m } = P, h = i => hash(i, P.n, 77);
  /* ---------- the roofs ---------- */
  for (const [i, { t, x, y, z }] of P.roofAt.entries()) b.group(x, y, z, 0, () => {
    const tin = TINS[Math.floor(h(i) * 4)], o = { tint: { tin, steel: q.steel, rust: q.rust }, wear: .45 + h(i + 9) * .3 };
    if (t === 'tank') { b.mould(S + 'tank', 0, 0, 0, { ...o, ry: h(i + 4) < .5 ? -.5 : .5 }); b.far(1.6, 1.9, 1.6, tin, 0, 1, 0); }
    else if (t === 'cooler') b.mould(S + 'skids', 0, 0, 0, o); else if (t === 'mast') b.mould(S + 'mast', 0, 0, 0, { ...o, ry: h(i + 4) * 1.6 - .8 });
    else if (t === 'silo') { b.mould(S + 'silo', 0, 0, 0, { ...o, ry: h(i + 4) < .5 ? -.4 : .4 }); b.far(2.2, 3.5, 2.2, tin, 0, 0, 0); }
    else if (t === 'stack') { b.mould(S + 'stack', 0, 0, 0, o); b.far(.86, 2.5, .86, '#7d5a4a', 0, 0, 0); } else { b.mould(S + 'ducts', 0, 0, 0, o); b.far(4.4, .7, .6, tin, 0, .3, 0); }
  });
  b.mould(S + 'hatch', -3.4 * m, F + 7.62, -14.6, { tint: { tin: q.steel } }); b.mould(S + 'vent', 3.8 * m, F + 7.62, -13.2, { tint: { tin: '#8f9088' }, wear: .5 });
  for (const s of [-1, 1]) { b.mould(S + 'vent', s * 15.4, F + 5.92, -12.4, { tint: { tin: '#8f9088' }, wear: .6 }); b.mould(S + 'sign', s * 8.1, 7.9, -.8, { ry: s * PI / 2, tint: { trim: q.trim, steel: q.steel, tin: '#8c8d86' }, wear: .4 }); b.far(.12, 2, 7.8, '#2f2c29', s * 8.1, 7.9, -.8); }
  /* ---------- the walls ---------- */
  const drain = (k, x, z, ry = 0) => b.mould(S + k, x, 0, z, { ry, tint: PIPE, wear: .5 }), gutter = (L, x, y) => b.mould(S + 'gutter', x, y, zb, { ry: PI, s: [L, 1, 1], tint: PIPE, wear: .55 });
  for (const w of P.wings) { drain('rain', w.s * (w1 - .25), f1); drain('rain', w.s * (w1 - .4), zb, PI); gutter(w.L + .1, w.cx, F + 5.62); for (const x of [13.05, 17.35]) b.mould(S + 'lampwire', w.s * x, F, f1); w.list.forEach((k, i) => b.group(w.X[i], 0, f1, 0, () => ROOM[k](b, q, F))); }
  drain('rainfront', 8.46, f1); drain('rainhall', -7.9 * m, zb, PI); gutter(w0 * 2 + .1, 0, F + 7.3); b.mould(S + 'climb', m * w1, 0, -13.9 - 2.45, { ry: m * PI / 2, tint: { steel: q.steel }, wear: .5 });
  for (const k of ['wires', 'wires2']) b.mould(S + k, 0, F, f1, { wear: .2 }); b.mould(S + 'warn', 6.2, F + 1.75, f1); b.mould(S + 'fire', 4.6, F + 1.42, f1, { tint: { red: '#8f3026' }, wear: .4 });
  /* ---------- the yard ---------- */
  for (const x of [-5.55, 5.55]) b.mould(S + 'barrier', x, 0, 5.2, { tint: { yellow: q.yellow }, wear: .55 });
  b.group(P.island.x, 0, P.island.z, 0, () => { b.mould(S + 'island', 0, 0, 0, { tint: { yellow: q.yellow }, wear: .55 }); for (const e of [-1, 1]) b.mould(S + 'bollard', e * 3.5, 0, 0, { tint: { yellow: q.yellow, steel: q.steel }, wear: .6 }); });
  for (const x of [-3, 3]) { b.box(.03, .03, 11.7, '#9a9c94', x, 6.86, -4.3, { surf: 'bare' }); for (const z of [1.5, -3.6, -8.6]) b.mould(S + 'rods', x, 6.73, z); }
}
