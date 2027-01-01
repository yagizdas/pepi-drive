// Doors, windows, shutters, switches, valve and the hatch of a depot: how they look (modelled in tools/forge/make/site_depotfit.py). This file must not import buildings.js, station.js or robots.js (they import it).
import * as T from 'three'; import { PI } from '../../lib.js'; import { cast, model } from '../moulds.js';
const S = 'depotfit/', TIN = '#6b6f68', CREAM = '#f0e6cd', paint = (k, c) => ({ [k]: c, [k + '2']: c, [k + '3']: c, [k + '4']: c });

/* ---------- round an opening. Frames are modelled w0 x h0 and their corners are moved apart, so a wide one has the same timber as a narrow one ---------- */
const MADE = { steel: [.98, 2.1], wood: [.98, 2.1], gate: [2.6, 2.7], lining: [2.1, 2.02], win: [2, 1.15], high: [1.9, 1.05], small: [1, .6] }, CORNER = .07;
const move = (v, a, b) => Math.abs(v) > a - CORNER ? v + Math.sign(v) * (b - a) : v * (b - CORNER) / (a - CORNER);
function fit(b, name, kind, x, y, w, h, t, tint, wear) {
  const [w0, h0] = MADE[kind], c = cast(S + name, { tint, wear }); for (const k in c) { const g = c[k], p = g.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i); p.setXYZ(i, move(p.getX(i), w0 / 2, w / 2), h / 2 + move(p.getY(i) - h0 / 2, h0 / 2, h / 2), Math.abs(z) > .085 ? z + Math.sign(z) * (t / 2 - .1) : z); } b.raw(g, x, y, 0, { fr: -1, m: k === 'fab' ? undefined : k, surf: k === 'fab' ? 'plain' : undefined }); }
}
export function frame(b, q) {
  const { x, y, w, h, t, glass, door, trim = CREAM } = q, tint = paint('trim', trim), kind = glass ? h < .8 ? 'small' : q.nx ? 'high' : 'win' : door ? door === 'metal' ? 'steel' : 'wood' : h < 2.3 ? 'lining' : 'gate', wear = { wood: .5, steel: kind === 'gate' || kind === 'lining' ? .5 : .42, concrete: .4, bare: .5 };
  if (kind === 'lining') return b.in(() => fit(b, kind, kind, x, y, w, h, t, tint, wear)); fit(b, kind + '_o', kind, x, y, w, h, t, tint, wear); b.in(() => fit(b, kind + '_i', kind, x, y, w, h, t, tint, wear));
}

/* ---------- things with a life of their own ---------- */
// toilets and the plant have doors a little wider than the rest: those with slits for air
export function door(s) { const g = model(S + (s.style === 'metal' ? s.w > .89 ? 'door_vent' : 'door_metal' : 'door_wood'), { tint: paint('door', s.c), wear: { steel: .42, wood: .5, bare: .45 }, mirror: s.side < 0 }); g.scale.set(s.w / .88, s.h / 2.02, 1); return g; }
// roll: the curtain. handles.js squeezes it while it goes up, so its size is one group deeper
export function shutter(s) { const g = new T.Group(), roll = new T.Group(), c = model(S + 'shutter', { tint: { slat: s.c }, wear: { bare: .35, steel: .6 } }); c.scale.set(s.w / 2.5, s.h / 2.5, 1); roll.add(c); g.add(roll); g.userData.roll = roll; return g; }
export function valve() { return model(S + 'valve', { wear: { steel: .4, bare: .5 } }); }
export function lightswitch() { const g = model(S + 'switch', { wear: { steel: .4, bare: .3 } }), l = model(S + 'toggle'); l.position.z = .026; g.add(l); g.userData.lever = l; g.traverse(o => { o.castShadow = false; }); return g; }

/* ---------- what stands still ---------- */
function guides(b, x, z, w, h, F, q) {      // for a roller shutter of that size whose middle hangs at x, z: rails on both sides, the box it rolls up in
  const t = { tint: { steel: q.steel }, wear: .5 }; for (const s of [-1, 1]) b.mould(S + 'rail', x + s * w / 2, F, z, { ...t, s: [1, h + .03, 1], mirror: s < 0 }); b.mould(S + 'rollbox', x, F + h - .02, z + .1, { ...t, s: [(w + .14) / 2.7, 1, 1] });
}
export function draw(b, q, P) {
  const { F, f1 } = P, { hz, gate } = P.hall; b.mould(S + 'portal', hz, 0, f1, { tint: { yellow: q.yellow }, wear: { steel: .5, sheet: .4 } });
  b.in(() => {
    b.mould(S + 'housing', hz, F, f1, { tint: { tin: TIN, yellow: q.yellow }, wear: .4 }); b.mould(S + 'belt', hz, F, f1, { wear: .6, fr: q.fr.belt }); guides(b, gate, f1 - .3, 2.54, 2.7, F, q);
  });
  for (const { list, X } of P.wings) list.forEach((k, i) => {
    if (k === 'store') b.in(() => guides(b, X[i], f1 - .3, 2.44, 2.5, F, q)); if (k === 'canteen') b.mould(S + 'counter', X[i] - .72, F + .86, f1, { fr: q.fr.counter, wear: .5 });
  });
}
