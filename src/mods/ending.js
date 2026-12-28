// Which of the two endings is on (src/ending.js). The host's setting counts for everybody and travels with the weather (world.js, `end`), like Weather at the machine. Here: the change itself, also with somebody inside the machine or while its clock runs.
import { G, on, get, is, place, remove, touch, system } from '../core.js';
import { stand } from '../player.js';
import { turn } from '../ending.js';

/* under, in or on the machine that is about to go. Right after a trip was loaded it does not stand there yet: then by the road */
const over = p => { if (G.colossus?.e) return G.colossus.over(p.x, p.z, 3); const z = p.z + G.origin.z, d = G.edge.z - z; return d > -12 && d < 92 && Math.abs(p.x + G.origin.x - G.roadX(z)) < 28; };
let first = true, quiet = false;
/* everybody takes himself out, the host the cars: they stand on the road behind it afterwards */
const behind = i => { const z = G.edge.z - 104 - i * 9, x = G.roadX(z); return { x: x - G.origin.x, y: G.height(x, z), z: z - G.origin.z }; };
on('endingOff', () => {
  const me = G.me; if (quiet || !me || G.edge?.dead) return; const seat = me.seat && get(me.seat.to);
  if (!me.dead && !seat && over(me.pos)) { const b = behind(0); me.deck = me.rung = null; me.vel.set(0, 0, 0); me.pos.set(b.x, b.y + 1.1, b.z); me.body.setTranslation(me.pos, true); }
  if (!G.host) return; let n = 0;
  for (const e of [...G.ents.values()]) {
    if (e.kind === 'nukecore' || e.kind === 'sos' && e.state.m === 'end' && !e.state.hit || (e.kind === 'motorbike' || e.kind === 'marble') && e.state.dock) { if (e.kind === 'marble' && G.save) G.save.marble = 0; for (const p of G.players.values()) if (p.seat?.to === e.id) stand(p); remove(e); continue; }
    if (!is(e, 'car') && !e.def.ride || !e.body || e.mount) continue; const d = e.state.dock; delete e.state.dock; if (e.state.nuke) e.state.nuke = 0; if (e.state.bombed) delete e.state.bombed; e.state.votes = null; e.dockT = 0; e.freed = G.time; touch(e);      // to try both, every car has its bomb again
    if (d || over(e.p)) { const b = behind(n++), z = b.z + G.origin.z, a = Math.atan2(G.roadX(z + 3) - G.roadX(z - 3), 6); e.p.set(b.x, b.y + .75, b.z); place(e, e.p, e.q.set(0, Math.sin(a / 2), 0, Math.cos(a / 2))); e.body.setLinvel({ x: 0, y: 0, z: 0 }, true); e.body.setAngvel({ x: 0, y: 0, z: 0 }, true); }
  }
  if (G.save) { G.save.bikes = 0; G.save.plate = 0; }
});
/* a trip that was saved comes back in the ending it was saved with, nothing is cleared up for that. Only then the setting counts */
const still = i => { quiet = true; turn(i); quiet = false; };
system({ name: 'ending', order: 4, fixed() {
  const want = G.host ? G.wish || 0 : G.weather?.end; if (want === undefined) return; if (first) { first = false; still(G.host ? G.save?.ending ?? want : want); } turn(want); if (G.host && G.save && (G.save.ending || 0) !== G.ending) G.save.ending = G.ending;
} });
