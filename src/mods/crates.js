// Boxes for cargo: hold one, look at a piece of cargo, E. Each keeps one kind of trouble away (cargo.js asks e.state.box), and it comes back empty when the cargo is delivered.
import * as T from 'three';
import { G, define, spawn, remove, get, touch } from '../core.js';
import { drop } from '../player.js';
import { crate } from '../art/crates.js';

export const BOX = {
  ice: { name: 'Cool box', does: 'Ice does not melt in it', price: 14, size: [.56, .4, .42], mass: 4 },
  foam: { name: 'Padded box', does: 'Fragile cargo survives bumps', price: 12, size: [.54, .42, .44], mass: 4 },
  cage: { name: 'Cage', does: 'Holds cargo that jumps, pulls or floats', price: 12, size: [.5, .46, .46], mass: 5 },
  tight: { name: 'Airtight box', does: 'Keeps rain out and smell in', price: 10, size: [.56, .38, .4], mass: 5 },
};
export const WILD = new Set(['cables', 'magnet', 'clocks', 'storm', 'springs', 'watcher', 'balloons']), PAD = .05, closed = e => e.state.box && e.state.box !== 'cage';
export const boxed = d => d.size.map(v => v + PAD);                     // the outer size of a box round this
export const fits = d => !d.long && Math.max(...d.size) < 1.25;
for (const [k, b] of Object.entries(BOX)) define('box_' + k, { wraps: k, model: () => crate(k, b.size), shape: [{ t: 'box', w: b.size[0], h: b.size[1], d: b.size[2], friction: .8 }], mass: b.mass, price: b.price, worth: 4, tags: ['cargobox', 'loot'], snd: k === 'cage' ? 'metal' : k === 'foam' ? 'wood' : 'plastic', hold: .95 });

// The same piece of cargo again, with or without a box: its body gets another shape, so it is made anew where it stands
function anew(e, box) { const g = spawn(e.kind, { pos: [e.p.x, e.p.y + (box ? PAD / 2 + .01 : 0), e.p.z], rot: [e.q.x, e.q.y, e.q.z, e.q.w], state: { ...structuredClone(e.state), box } }); g.calm = G.time + 1; if (e.mesh.userData.absZ !== undefined) g.mesh.userData.absZ = e.mesh.userData.absZ; remove(e); return g; }
export function pack(e, box, p) { const k = box.def.wraps; if (!k || e.state.box) return; if (p) drop(p); remove(box); if (k === 'cage') { if (e.state.mad) e.state.mad = 0; if (e.state.ring) e.state.ring = 0; } if (e.melt !== undefined) e.state.dmg = e.melt; G.sfx.play(k === 'cage' ? 'latch' : 'lid_shut', e.p, .8); return anew(e, k); }
export function unpack(e, away) { const k = e.state.box, p = e.p.clone(), top = e.def.shape && G.cargo.GOODS[e.def.goods].size[1] / 2; if (!k) return e; const g = anew(e, null), b = spawn('box_' + k, { pos: [p.x, p.y + top + .32, p.z] }); if (away) b.body?.setLinvel({ x: away.x, y: 2.6, z: away.z }, true); G.sfx.play('lid_open', p, .8); return g; }
G.crates = { BOX, pack, unpack };
