// Axles, dampers and shafts of a car that shows them (art/legs.js): hung into it when it is drawn, moved with its wheels while somebody is near.
import { G, system, on } from '../core.js';
import { CARS } from '../cardata.js';
import { has, legs, pose } from '../art/legs.js';

const all = new Set(), cars = new Map(), KNOWN = {}, wears = id => KNOWN[id] ??= has(id);
on('spawn', e => { if (e.def.parts) all.add(e); }); on('remove', e => { all.delete(e); cars.delete(e.id); });
G.legs = { of: e => cars.get(e.id)?.g || null };
system({ name: 'legs.view', order: 60.3, frame() {
  const eye = G.me?.eye || G.camera?.position; if (!eye) return;
  for (const e of all) {
    if (!e.rt?.slots || !e.mesh || !wears(e.state.body)) continue; const C = CARS[e.state.body]; let L = cars.get(e.id);
    if (!L || L.on !== e.mesh) { L?.g.removeFromParent(); L = { e, on: e.mesh, g: legs(e.state.body), was: '' }; e.mesh.add(L.g); for (const [n] of C.axles) { const h = e.mesh.getObjectByName('hubs:' + n); if (h) h.visible = false; } cars.set(e.id, L); }
    const show = !e.state.bare; L.g.visible = show; if (!show || L.was && e.p.distanceToSquared(eye) > 8100) continue;
    const lift = C.axles.map(([n]) => ['L', 'R'].map(s => { const w = e.rt.wheels?.['wheel' + n + s], at = e.rt.slots['wheel' + n + s]?.mesh.position; return at && w ? at.y - C.wheelR : w ? w.x : 0; })), free = C.axles.map(([n]) => !G.under?.kit(e, n)), key = lift.flat().map(v => v.toFixed(3)).join() + free; if (key === L.was) continue; L.was = key; pose(L.g, C, lift, free);
  }
} });
