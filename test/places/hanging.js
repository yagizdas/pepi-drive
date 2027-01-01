// What hangs on a wall of a building (art/loose.js) stays there, comes off in a hand, and is a thing like any other from then on.
G.surprises.off = true; G.mobs.auto = false; G.noHands = true; G.dev.god = true; clear(); const res = {}, say = (ok, t) => { res[t] = ok ? 'ok' : 'FAIL'; }, me = G.me, { grab, drop } = P; let z = 2000; while (G.places.plan(z - 400, z + 400).length) z += 100; await warp(z - 60, 1200);
for (const type of ['workshop', 'motel', 'filling']) {
  const q = G.places.show(type, z, 1, 5); await wait(600); steps(60); const l = [...G.ents.values()].filter(e => e.state?.hung); say(l.length > 2, `${type}: ${l.map(e => e.kind.slice(6)).join(', ')}`);
  const at = l.map(e => e.p.clone()); stand(q, 0, 5); steps(360); const gone = l.filter((e, i) => e.p.distanceTo(at[i]) > .01 || !e.state.hung); say(!gone.length, `${type}: all of it stays ${gone.map(e => e.kind).join(' ')}`);
  for (const e of l.filter(e => e.def.mass < 20)) { const y = e.p.y, k = e.kind.slice(6); if (me.held) drop(me); grab(me, e); if (me.held !== e.id) { say(false, `${type}: ${k} does not come off`); continue; } steps(20); drop(me); e.body.setTranslation({ x: me.pos.x, y: me.pos.y + 1.2, z: me.pos.z + 1.5 }, true); steps(10); const y1 = e.body.translation().y; steps(150); say(!e.state.hung && !e.body.isFixed() && e.body.translation().y < y1 - .3, `${type}: ${k} comes off and falls`); }
  G.places.shut(q, true); await wait(150);
}
return res;
