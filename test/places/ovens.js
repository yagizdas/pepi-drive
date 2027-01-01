// Every oven in the houses that have one: shut when you come, E opens it and shuts it, and then it stays shut.   node test/fast.mjs test/places/ovens.js    KINDS=kitchen,radio only these
// KIT items/_every.js
const V3 = (x, y, z) => new T.Vector3(x, y, z), R = {}, no = []; G.dev.god = true; if (me.seat) stand(me); G.warp(3); await wait(500); let z = me.pos.z + G.origin.z + 60, n = 0;
const ang = f => { const e = G.ents.get(f.state.of), r = e.q.clone().invert().multiply(f.q); return +(2 * Math.atan2(Math.hypot(r.x, r.y, r.z), Math.abs(r.w))).toFixed(2); };
for (const t of (env.KINDS || 'kitchen,radio,lighthouse,resthome,greenhouse').split(',')) { G.warp(z / 1000); G.dev.fly = true; await wait(150); const L = G.places.show(t, z + 45, 1, 7); z += 700; me.pos.set(L.x - G.origin.x, L.y + 25, L.z - G.origin.z); me.vel.set(0, 0, 0); me.body.setTranslation(me.pos, true); await wait(2500);
  for (const e of [...G.ents.values()].filter(e => e.kind === 'furn' && e.state.a?.[0] === 'electric_stove' && e.flaps && (e.state.at || '').startsWith(L.id))) { me.pos.copy(V3(0, .95, 1.3).applyQuaternion(e.q).add(e.p)); await wait(700);
    for (const f of e.flaps) { n++; const say = w => no.push(`${t} ${e.id} ${f.state.i}: ${w}, ${ang(f)}`), go = async () => { f.def.act(f, 'open', { pos: f.p }); await wait(1400); }; if (ang(f) > .1) say('open when you come'); await go(); if (ang(f) < .9) say('does not open'); await go(); if (ang(f) > .1) say('does not shut'); await wait(1500); if (ang(f) > .1) say('does not stay shut'); } } }
return { ok: n > 3 && !no.length, ovens: n, no };
