// sh test/places/run.sh test/limbo/four.js <outdir>   Alone, four deaths: three climbs, each won here by hand, then the well stays shut and the trip is over.
const R = { climbs: [] }, me = G.me; clear(); G.mobs.auto = false; if (G.surprises) G.surprises.off = true; let over = 0; P.on('gameover', () => over++); await warp(300, 600); steps(60);
for (let i = 0; i < 4; i++) {
  P.emit('hurt', me, 500, 'test'); const o = { dead: false, well: false, level: -1 }; for (let k = 0; k < 60 && !(o.dead && (G.limbo.active || over)); k++) { steps(12); await wait(60); o.dead ||= !!me.dead; } o.well = G.limbo.active; o.level = G.limbo.climb?.level ?? null; o.over = over; R.climbs.push(o); if (!o.well) break;
  P.emit('limboWon', me); for (let k = 0; k < 60 && me.dead; k++) { steps(12); await wait(40); } o.back = !me.dead; me.hp = 100; for (let k = 0; k < 20; k++) { steps(20); await wait(20); }
}
R.over = over; R.ok = R.climbs.length === 4 && R.climbs.slice(0, 3).every(o => o.well && o.back) && !R.climbs[3].well && over > 0; return R;
