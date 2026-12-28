# Motorbike (2026-12-27)
`src/mods/motorbike.js` (logic), `src/art/motorbike.js` (model and `userData.pose`). Its own kind, not a car: no `def.parts`, nothing to repair, no bomb button. Two seats, same keys as a car, E held .45 s starts it and it always catches.

## Why it is built like this
- **Two wheel rays and springs, but lean and heading are set directly** (`setAngvel`). It is meant to be easy, so nothing has to be balanced. It can only lie down after a crash (`THROW` 11.4 m/s lost at once, about 45 km/h into a wall); sitting down on it picks it up.
- **A crash is measured, not felt by contacts**: `felt()` runs right after the solver and compares the velocity with what the step before wanted (`r.pv`). Whoever sets the velocity or place of a bike from outside must set `e.r.fresh = 4`, or that counts as a crash.
- **Whoever gets off is put beside it at once** (`on('stand')`). Without it the player's kinematic body travels from the saddle to its place in one step, hits the bike at 60 m/s and throws it over. Only seen with two people.
- **All speeds are relative to the ground it stands on**, so it starts and stands still on the moving floor of the big machine.
- **The view takes 60 % of the lean out** (`def.tame`). The rest is what makes a bend feel like a bend.
- `SHADE` in the art file is a disc only the sun sees: the shadow map is too coarse for a tyre and the bike seemed to float.
- `see` on the rear seat moves only the eye, not the figure: straight behind the driver there was nothing but hair.

## Who else knows about it
- `def.ride` = "a seat in the open", `G.rides` = all of them. chase.js, save.js, mobs.js, tell.js, dev.js, vehicles.js (lamps, filler) and net.js ask for that.
- **bay.js** owns the two on the big machine. `state.dock` set: no physics here at all, bay.js places it. It lets go on `e.cmd.gas` or `e.cmd.brake`; `cmd.gas` stays 0 while the engine is off, the brake does not.
- `G.save.bikes` is the pair on the machine (bay.js), `G.save.rides` the ones beside the road (motorbike.js). Each place gives one bike once per trip.
- By the road: first one after `FIRST` 3.2 km, then one per `EVERY` 8 km give or take, always beside a building or depot. `G.motorbike.found(i)` tells where.
- Nothing new goes over the wire: `state.live` carries speed, steering and springs for the guests' picture.

## Fuel
Own tank, 9 l, .12 l/km: about 75 km. Same liquids, cans and pumps as cars (`def.filler`, `def.burns`). It burns petrol, bio fuel (weaker) and thin oil (much weaker); it never breaks from the wrong one.

## Checks
`QUERY='?seed=7' node test/shot.mjs test/vehicles/motorbike.js <out>` (all of the riding), `node test/net/motorbike.mjs <out>` (the guest drives), `node test/vehicles/motorbike-keep.mjs` (can, save, reload), `test/colossus/away.js` with `WHAT = 'bike'` (out of the machine).
Measured: 0 to 80 in 6.1 s (two people 7.3), top 110 on asphalt, 103 on dirt, 99 to 0 in 30 m.

## Open
Nobody has ridden it by hand yet: steering was tuned with a program that taps A and D. No wheelies, no jumps with tricks, no dirt on the paint, no damage to the bike.
