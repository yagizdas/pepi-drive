# Motorbike (2026-12-27)
`src/mods/motorbike.js` (logic), `src/art/motorbike.js` (model and `userData.pose`). Its own kind, not a car: no `def.parts`, no bomb button. But since 28 December 2026 it has slots that take the same things as a car's. Two seats, same keys as a car, E held .45 s starts it and it always catches.

## Parts (user: "motorbikes feel like they are not exactly from this game, by non-interchangeable parts and physics wise")
- Three slots, `e.r.slots` { wheelF, wheelR, engine }, mounted entities like a car's parts. New kinds: `wheelSpoke` and `engineSingle`, normal wheel and engine that fit cars as well. The model is only a frame; `seat()` puts the parts on `userData.hubs` and `EHUB` every frame.
- Wheels: anything `round` up to 38 cm radius and 28 cm width (`TALL`, `WIDE`), so cheese and pizza too. The fork, the swing arm and the mudguards widen or go (`pose`, `wf` / `wr`). Engines: size 1 and 2. `spec(e)` turns the parts into pull, power, top speed, grip and fuel use; it is worked out again twice a second and when a part changes.
- An engine that cannot burn what is in the tank does not start; R lets the fuel out then.
- `state.fit`: it has had its first set. Bikes from older trips get theirs on the first step. After that, what is missing was taken or lost.
- Taking off, fitting and the ghost go through vehicles.js, which asks `G.motorbike` (`holds`, `partActions`, `partAct`, `slotFor`, `seat`, `fit`).
- A hard hit wears the front wheel and can tear it off (`bent`, `shed`).

## Why it is built like this
- **Two wheel rays and springs; the rider holds it up with a limited pull** (`roll` in `step`, 60 rad/s2). It is meant to be easy, so nobody has to balance, but a knock is felt and a hard one throws it over. It also slides away when the rear brake is held in a bend at speed for more than .4 s (`r.slide`). A crash above `THROW` (11.4 m/s lost at once) throws the rider. On foot: hold E to push it, or to stand it up.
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
Own tank, 9 l, .12 l/km with its own engine: about 75 km. Same liquids, cans and pumps as cars (`def.filler`, `G.motorbike.burns(e)`). What it burns depends on the engine in it.

## Checks
`QUERY='?seed=7' node test/shot.mjs test/vehicles/bike-parts.js <out>` (parts, pushing, sliding, crash; `&part=hands`, `ride1`, `ride2`, `foot` to split it), `node test/net/things.mjs` (a guest takes a wheel off).
`QUERY='?seed=7' node test/shot.mjs test/vehicles/motorbike.js <out>` (all of the riding), `node test/net/motorbike.mjs <out>` (the guest drives), `node test/vehicles/motorbike-keep.mjs` (can, save, reload), `test/colossus/away.js` with `WHAT = 'bike'` (out of the machine).
Measured: 0 to 80 in 6.1 s (two people 7.3), top 110 on asphalt, 103 on dirt, 99 to 0 in 30 m.

## Open
Nobody has ridden it by hand yet: steering was tuned with a program that taps A and D. No jumps with tricks, no dirt on the paint, no dents in the frame.
