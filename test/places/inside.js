// A look inside through every way in. NIGHT=1 for the dark version.
const res = {}; day(window.NIGHT ? .98 : .45); await wait(300);
for (const id of (window.LIST || Object.keys(G.places.BUILDINGS))) {
  let p = first(id, 200); await warp(p.z - 30, 200); p = G.places.live.get(p.id); if (!p) { res[id] = 'not live'; continue; } stand(p, 0, p.def.off - 4, [0, 1, 0]); G.places.now(); await wait(500);
  for (const t of p.b.things) if (window.NIGHT && t.t === 'switch') { const e = p.ents.find(e => e.state.t === 'switch'); if (e) P.act(e, 'use'); } await wait(200);
  for (const [i, g] of p.b.gates.entries()) { if (i > 1) break; const n = g.n, y = g.p[1] + 1.65; look(p, [g.p[0] - n[0] * 1, y, g.p[2] - n[2] * 1], [g.p[0] - n[0] * 5, g.p[1] + 1, g.p[2] - n[2] * 5]); await wait(250); await shot(id + '_in' + i); if (!i) { look(p, [g.p[0] - n[0] * 4.2 + n[2] * 1.5, y, g.p[2] - n[2] * 4.2 - n[0] * 1.5], [g.p[0], g.p[1] + 1.1, g.p[2]]); await wait(200); await shot(id + '_out'); } }
} return res;
