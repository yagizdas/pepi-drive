# stops: places, depots, cargo (handoff)
**State**: builds, boots, last smoke run (test/cargo/smoke.js) without console errors. Run tests with `sh test/places/run.sh <script> <outdir>`.
**Done and seen in the full game**
- All 21 buildings and 22 roadside events are placed; screenshots of each from outside, 18 buildings also inside. New hail planks by the road, paths follow the ground.
- Fixed: lighthouse door walled up (window rings built at floor level), kitchen and museum back doors blocked by furniture, vending machine upside down (never set mesh.rotation on a yawed thing), depot console errors, loot tables that did not exist, ground levels lost with the chunk that announced them (this last fix is not tested by a long drive).
- places.js plans depots too (`G.places.depots`), so they no longer overlap with places. Pacing: test/places/pacing.js.
- Wrecks come from G.spawnCar. Edge: places and depots wait for G.edge; one kitchen was seen to assemble itself (places: `assemble`).
- Serum dispenser `dose` at depots: 120 tokens, 72 after mourning, refill after 10 min. Buying works.
**Written, never run**: mourning (`grieve`, `bringFlower`, `mercy` in cargo.js: needs entity tag `body`, not defined yet when tested); depot assembly at the edge (`popIn`).
**Not done**: delivery, pay, four vehicles, missing door, dirty car; wash, paint, tyres, pumps, vend; behaviour of the cargo types; robots over time; frame cost with several places; interiors at night; stripping or driving a wreck; loot staying gone after a reload.
**Known bugs / suspicions**
- A muckle parked in the bay for 70 s got nothing loaded. Cause unknown: start here (`parked`, `shift`, `load` in cargo.js; the test may have parked it wrongly).
- The door fixes were not re-run through test/places/doors.js. The three `[noise]` errors ("reading 'tags'") seen once in test/places/things.js were not traced.
- piano and flash showed no state change in things.js; telescope is local, so unproven.
- Places test helper _real.js sets G.edge far away unless window.EDGE is set.
**Next step**: doors.js again, then a real car through one depot, then a `body` in the bay.
---
**24 Dec, second round (newest first)**
- ROOT CAUSE of "cargo cannot be loaded" AND "parked car jumps 100 m near the machine": world.js published `G.weather.wind` in newtons (3.1 v^2) while vehicles.js, cargo.js, sound.js, mobs and goal read it as m/s. Clear weather blew parked cars away with ~100 m/s. It is now m/s (4 clear, ~27 dust). Do NOT convert it again in vehicles.js. Earlier car tests were made in that hurricane.
- Tests: `KIT=../vehicles/_kit.js QUERY='?seed=7&body=muckle' sh test/places/run.sh test/places/depot.js out`
- Cargo loop works with real keys in the full game: mallow (starter), muckle, wattle, grub, pip: load, drive 520 m at 55 km/h, park at depot 2, unload, paid (35-50 tokens). Lofty's hoist is now a real pendulum (cable spring + jointed crate, `hoistStep`, gains from test/places/crane.mjs), about 15 s per crate; it lets go when somebody drives off with the crate.
- Machine: `noSpit` in goal.js caps what an overlap spits out, `crush` = stampers hit bodies below them with 62 kN. test/goal/jump.js: 20 parked cars x 3, max 4.5 m/s (only when pushed). All dead = the edge runs on at 45.
## The depot is one building now (2026-12-24, later)
- `robots.js`: `layoutOf(n, lay)` decides which wing is where (`mirror`), the rooms, colours and roof things; `station()` draws, `stationShapes()` collides. `lay` is in the state of the depot and says which machines stand there; 0 (old saves) gives the plain order. Crane, shelf, belt and hatch never move, the robots drive by those numbers.
- Lofty: closing the hand used to count as a knock (slip ignored for .5 s), and he tries goods three times.

## Cargo with addresses, side roads (2026-12-25)
- Every cargo entity has `state.addr = { k: 'd' depot | 'p' drop-off, id, z, name, side, turn }`, given by the host on spawn (`address` in cargo.js). How far: `TRIPS` and the tier of the kind (`hops` only says: nothing short, or nothing long). `fare(g, nice, mood)` is the pay at the address (distance, state; drop-offs +25 %). Pay at the wrong depot: refused; address already passed: 35 %.
- Depots sell: `state.offer` + `state.price` (35 % of the pay), E buys (`buy`), nothing for sale can be picked up. `state.bought` = depot number: the crane loads it when a car is parked. The lever is gone. `shelf(r)`: one cheap thing, then mostly `tier` 1 and 2.
- Kinds: the first 15 in cargo.js, 8 stranger ones in wares.js + art/wares.js (bell, jelly, storm, egg, watcher, mirror, lead, rockets). `tier` 0 lies around, 1 and 2 are mostly bought.
- Found cargo: `freight(p)` in places.js (half of the houses, all houses on side roads, few events).
- errands.js: drop-off plates (40 % of the houses, half of those on side roads, under 65 % of the bridges), signs in front of side roads, the list top left. Things over 60 kg only go to depots, because nobody can lay them on a plate.
- Side roads (reworked later the same day: the first ones ran beside the road like a second lane and had a building every 200 m): `trailOf` in world.js, at most one per 4096 m, from the seed. Half of them come back to the road, half are dead ends (`t.end`, with room to turn). They run straight out at 40 to 55 degrees, 170 to 440 m away, and are 300 to 1300 m long. `offAt` is the shape; `trailY` keeps them under about 10 % and level beside anything that has its own ground (`G.stands`). `along(t)` in places.js: at most one building or depot at the far end (`goalOf`), sometimes something small on the way, sometimes nothing (`PACE.side`). A sign with names stands only where there is a depot or a drop-off, otherwise a post with an arrow (`forkpost`), so nobody knows if it is worth it.
- Pace (changed 2026-12-25, the user found 10 km between depots far too long): depots 3 to 7 km apart, always (`PACE.depot`), a house or two in between, the long nothing is 5.6 to 6.7 km from one depot to the next. Trips saved before that keep the old road: `G.save.road` is 1 for them and 2 for new ones, and `planner(seed, old)` must go on giving exactly the old list for 1 (compare with `git show 360d3b1`).
- Supplies per 60 km: 210 to 340 l of petrol, about 40 meals, 4 to 5 serums. After changing `PACE` run test/places/scarce.js with `use=3.6`; `dryAt` should stay empty.
- `post(i)` in places.js: mailbox, parked caravan, bus stop, camp. One in most stretches of 1500 m, never beside anything else, always with a drop-off plate. Together with houses and bridges there is a drop-off about every kilometre.
- Trips: `TRIPS` in cargo.js, 1 to 3, 3 to 7 and 7 to 15 km. Every depot has at least two short ones on offer (`newGood`). Pay: `farther()`, about 5 to 10 for the short ones, 10 to 30 for the normal, 50 and more for the long.
- The shop row (reworked 2026-12-25, the user: "feels like a roblox obby prize section"): no matching frames, no titles. `layoutOf` says where things are: a hatch with an awning (`hatch`), the slot machine alone beside the toilets, the serum at the back of a parked ambulance outside (`ambulance`). Rope (`towrope`) is always first on the shelf and never sold out; 'strap' was the belt that holds bodies, never sell that. A serum is 20.
- Sell box (`sellbox` in cargo.js, one per depot): buys anything that is not cargo, thrown in or held at it with E. `resale(e)`: 1 for rubbish up to 5 for gold; the inspector's plate pays the same.
- Checks: `sh test/places/run.sh test/cargo/addresses.js|errands.js|sidecargo.js <out>`, `test/world/sideroads.js`, `node test/vehicles/run.mjs sideroad <out>`, `node test/net/errands.mjs <out>`, `node test/shot.mjs test/cargo/wares.js <out>`.

## Live radio (2026-12-25)
- The radio plays only real stations: `LIVE` in src/mods/sound.js, Kral FM, Süper FM, JoyTürk, each a third of the dial (names drawn in `dialFace`, art/passengers.js). The invented bands and the robots' stock exchange are gone at the user's wish, and with them static and the use of the aerial. Loaded only when switched on; a lost stream is called again after 5 s. A new one needs https and CORS. Add its host to `RADIO` in app/main.js too, or the Windows program stays silent and needs a new installer. Kral FM is HLS: browsers without it (Firefox) get Süper FM there.
- In the car music plays plain and in stereo (`box.out`); on foot and on the roof it comes from where the car stands (`box.spot`, a panner), duller and softer with distance. Both go straight to the speakers past `master`, so `vol` and the pause are applied by hand in `radio()`. A stream that stalls or is paused by the browser starts again after 8 s. The small copper knob (zone `volume`) is the volume: hold the click and move the mouse, or use the wheel.

## Ambulance and shop (user, 2026-12-26)
- **Ambulance**: `VAN` in art/robots.js holds its measures; the drawing (`ambulance`) and its walls (`vanWalls`) both use them. It is a hollow box with a floor and a step, one walks in at the back. The serum machine stands beside the open back, not in the doorway.
- `medbed` (cargo.js) is the stretcher inside: heals to 100 for 4, or wakes a dead friend for 12 (`CARE`), wherever the body was left. `G.death.raise(p, at, foot, yaw)` lays the body on it, then stands it on the free floor, with full health. Cheaper than the serum (20), which can be taken along. **Every stretcher works once** (user, 26 December 2026), then it gives way: `state.broken` holds the seconds until it collapses, `userData.collapse` in `robots.js` draws it; saved with the place.
- **Shop**: the machine used to keep one in six things until somebody hit it, which looked like a bug and is gone; a thing still stuck in an older trip comes out by itself. `clearOf` measures what is sold and sets it down in front of the machine whatever its size, and two things bought quickly both come (`e.out`).
- Pace: the user found the car between depots 2 and 3 fast and called the pacing good. Leave `from`, loot and the machine's 45 km/h as they are.
- Checks: `sh test/places/run.sh test/cargo/ambulance.js <out>`, `sh test/places/run.sh test/cargo/shopout.js <out>`.

## Basketball and toilets (2026-12-27)
- Court: `event('court')` in art/buildings.js, placed by `court(i)` in places.js (`PACE.courts`), which is a list of its own so that no trip changes its road. `src/mods/hoops.js`: ball and rims. The user wants no game and no HUD: baskets are chalk marks on the board. Left button dribbles, right button held throws; `shot()` helps whoever is nearly right. Check: `test/world/court.js`.
- Toilets in the depots can be entered: `WC`, `toiletsAt` in art/robots.js, `wcseat` in cargo.js. The doors are the same `place_door` as in the houses: they hang on hinges, one pushes them with the shoulder, pulls them by hand or presses E. Check: `test/cargo/toilets.js`.
