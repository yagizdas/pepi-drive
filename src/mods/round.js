// The land is round. Whoever leaves the road and goes on and on the same way comes back to it from the other side: HALFWAY metres out on the left and on the right are one place (mods/world.js makes the land there
// fit, and draws the far side before anybody gets there). Nobody is to notice: what moves is not the traveller but the land below. They, what they drive, tow and carry, whoever is beside them, the dust, the marks and the
// camera all stay exactly where they are on the screen, and everything else slides once round (rebase with `keep`, core.js).
//   G.round.side(p)   metres from the road's middle line, straight across
// Each computer does it for the one in front of it. The host also for every car, whoever drives; a guest on foot says where they are and the host believes it (guide(), net.js); a guest in a car sees it jump and turns their own land with it.
import { G, WRAP, system, rebase, get, emit } from '../core.js';

const EDGE = WRAP / 2 + 10, LAST = WRAP / 2 + 76, WITH = 80, { abs, sign, round } = Math;      // over the middle by this much and you go round; nobody gets further than LAST. WITH: how far before the middle things come along
const side = p => p.x + G.origin.x - G.roadX(p.z + G.origin.z), rootOf = e => { for (let n = 0; e?.mount && n < 9; n++) e = get(e.mount.to); return e || null; }, rideOf = p => rootOf(get(p.seat?.to || p.on));
const group = () => { const k = { me: false, ents: new Set(), players: new Set(), has: x => k.ents.has(x) || k.players.has(x) }; return k; };
G.round = { side, n: 0 };
// everything loose on that side of the middle, within reach: nothing that hangs on a rope between two of them is torn apart
function along(s, z) {
  const k = group(), near = p => side(p) * s > EDGE - WITH && abs(p.z - z) < 170; for (const e of G.ents.values()) if (!e.mount && !e.def.fixed && near(e.p)) k.ents.add(e);
  for (const p of G.players.values()) { const r = rideOf(p); if (r ? k.ents.has(r) : p === G.me && near(p.pos)) k.players.add(p); } for (const p of k.players) { const r = rideOf(p), h = get(p.held); if (r) k.ents.add(r); if (h && !h.mount) k.ents.add(h); } k.me = k.players.has(G.me); return k;
}
function turn(dx, k) { rebase(dx, 0, k); if (!k.me) rebase(-dx, 0); for (const p of k.players) p.across = side(p.pos); G.round.n++; emit('round', k); }
G.round.go = (p = G.me) => { const o = side(p.pos), k = along(sign(o), p.pos.z); k.players.add(p); if (rideOf(p)) k.ents.add(rideOf(p)); k.me = k.players.has(G.me); turn(-sign(o) * WRAP, k); };      // at once, for tests
system({ name: 'round', order: -1000, after() {
  if (!G.roadX || !G.me) return; const me = G.me;
  if (!G.host) {                                                       // what the host has sent round has jumped in this step
    const r = rideOf(me); if (r) { const dx = round((r.p.x - r.p0.x) / WRAP) * WRAP; if (!dx) { me.across = undefined; return; } const k = group(); k.me = true; k.players.add(me); for (const e of G.ents.values()) if (!e.mount && !e.def.fixed && round((e.p.x - e.p0.x) / WRAP) * WRAP === dx) { k.ents.add(e); e.p.x -= dx; /* the mesh is still where it was last drawn: that is right */ e.body?.setTranslation(e.p, false); } for (const p of G.players.values()) if (k.ents.has(rideOf(p))) k.players.add(p); rebase(dx, 0, k); G.round.n++; emit('round', k); return; }
    const o = side(me.pos), was = me.across ?? o; me.across = o; if (abs(o) > EDGE && abs(was) <= EDGE || abs(o) > LAST) { const k = group(); k.me = true; k.players.add(me); const h = get(me.held); if (h && !h.mount) k.ents.add(h); turn(-sign(o) * WRAP, k); } return;
  }
  for (const p of [...G.players.values()]) {
    if (p !== me && !rideOf(p)) { p.across = undefined; continue; } const o = side(p.pos), was = p.across ?? o; p.across = o; if (!(abs(o) > EDGE && abs(was) <= EDGE || abs(o) > LAST)) continue;
    G.round.go(p);
  }
  // what rolls on by itself: a wheel, a barrel, a dead car
  if (round(G.time * 60) % 20 === 0) for (const e of G.ents.values()) if (!e.mount && !e.def.fixed && e.body && abs(side(e.p)) > LAST && abs(side(e.p)) < WRAP) { const k = group(); k.ents.add(e); turn(-sign(side(e.p)) * WRAP, k); }
} });
