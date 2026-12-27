// Walk through every way in with the real keys, climb every ladder.
const res = {}; day(.45);
G.situations && (G.situations.off = true); for (const id of (window.LIST || Object.keys(G.places.BUILDINGS))) {
  let p = first(id, 200); if (!p) { res[id] = 'never planned'; continue; } p.sit = 'quiet'; await warp(p.z - 30, 200); p = G.places.live.get(p.id); if (!p) { res[id] = 'not live'; continue; } stand(p, 0, p.def.off - 4, [0, 1, 0]); G.places.now(); steps(30); for (const e of p.ents) if (e.kind === 'place_door' && e.state.lock) { delete e.state.lock; e.joint.setLimits(-1.95, 1.95); } const bad = [];
  const pl = G.me, loc = () => { const x = pl.pos.x + G.origin.x - p.x, z = pl.pos.z + G.origin.z - p.z; return [x * p.cos - z * p.sin, pl.pos.y - p.y, x * p.sin + z * p.cos]; };
  for (const [i, g] of p.b.gates.entries()) {
    let ok = false, last; for (const dir of [1, -1]) { const s = dir * 1.7, v = at(p, g.p[0] + g.n[0] * s, g.p[1], g.p[2] + g.n[2] * s); v.y += 1.0; pl.pos.copy(v); pl.vel.set(0, 0, 0); pl.body.setTranslation(v, true); steps(12); const t = at(p, g.p[0] - g.n[0] * s, g.p[1], g.p[2] - g.n[2] * s).sub(pl.pos); pl.yaw = Math.atan2(t.x, t.z); pl.pitch = 0; press('KeyW', true); steps(70); press('KeyW', false); const l = loc(), d = (l[0] - g.p[0]) * g.n[0] + (l[2] - g.p[2]) * g.n[2]; last = d; if (dir === 1) ok = d < -.5; else if (d < .5) ok = false; }
    if (!ok) bad.push([i, g.p.map(round), round(last)]);
  }
  const lad = []; for (const l of p.b.ladders) { const n = new T.Vector3(...l.n), v = at(p, l.p[0] + n.x * .9, l.p[1], l.p[2] + n.z * .9); v.y += 1; pl.pos.copy(v); pl.vel.set(0, 0, 0); pl.body.setTranslation(v, true); steps(10); const t = at(p, l.p[0], l.p[1], l.p[2]).sub(pl.pos); pl.yaw = Math.atan2(t.x, t.z); pl.pitch = 0; press('KeyW', true); steps(Math.round(60 * (l.h / 2.7 + 1.2))); press('KeyW', false); steps(20); lad.push([round(l.h), round(loc()[1] - .83 - l.p[1])]); }
  const ld = p.b.spots.length, got = [...G.ents.values()].filter(e => typeof e.state.at === 'string' && e.state.at.startsWith(p.id + '/l')); const low = got.filter(e => { const w = p.b.spots[+e.state.at.split('/l')[1]]; return w && e.p.y - p.y < w.p[1] - .35; }).length;
  res[id] = { gates: p.b.gates.length, bad, lad, spots: ld, loot: got.length, fell: low, doors: p.b.doors.length };
} return res;
