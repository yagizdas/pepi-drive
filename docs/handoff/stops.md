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
- Every cargo entity has `state.addr = { k: 'd' depot | 'p' drop-off, id, z, name, side, turn }`, given by the host on spawn (`address` in cargo.js). How many depots away: `hops` of the kind. `fare(g, nice, mood)` is the pay at the address (distance, state; drop-offs +25 %). Pay at the wrong depot: refused; address already passed: 35 %.
- Depots sell: `state.offer` + `state.price` (35 % of the pay), E buys (`buy`), nothing for sale can be picked up. `state.bought` = depot number: the crane loads it when a car is parked. The lever is gone. `shelf(r)`: one cheap thing, then mostly `tier` 1 and 2.
- Kinds: the first 15 in cargo.js, 8 stranger ones in wares.js + art/wares.js (bell, jelly, storm, egg, watcher, mirror, lead, rockets). `tier` 0 lies around, 1 and 2 are mostly bought.
- Found cargo: `freight(p)` in places.js (half of the houses, all houses on side roads, few events).
- errands.js: drop-off plates (40 % of the houses, half of those on side roads, under 65 % of the bridges), signs in front of side roads, the list top left. Things over 60 kg only go to depots, because nobody can lay them on a plate.
- Side roads (reworked later the same day: the first ones ran beside the road like a second lane and had a building every 200 m): `trailOf` in world.js, at most one per 4096 m, from the seed. Half of them come back to the road, half are dead ends (`t.end`, with room to turn). They run straight out at 40 to 55 degrees, 170 to 440 m away, and are 300 to 1300 m long. `offAt` is the shape; `trailY` keeps them under about 10 % and level beside anything that has its own ground (`G.stands`). `along(t)` in places.js: at most one building or depot at the far end (`goalOf`), sometimes something small on the way, sometimes nothing (`PACE.side`). A sign with names stands only where there is a depot or a drop-off, otherwise a post with an arrow (`forkpost`), so nobody knows if it is worth it.
- Pace: the user wants emptiness. `PACE.gaps` average 4.9 km between places, roadside events every 0.9 to 2.5 km.
- Fewer places must not mean less to live on. Per 60 km about 200 l of petrol, 25 to 37 meals, 2 to 5 serums: every building has a sure meal and drink (`!meal`), 60 % have sure fuel, an empty shelf of a building is tried twice. After changing `PACE` run test/places/scarce.js with `use=3.6` (the measured use varies with wind and wear) on several seeds; `dryAt` should stay empty.
- Sell box (`sellbox` in cargo.js, one per depot): buys anything that is not cargo, thrown in or held at it with E. `resale(e)`: 1 for rubbish up to 5 for gold; the inspector's plate pays the same.
- Checks: `sh test/places/run.sh test/cargo/addresses.js|errands.js|sidecargo.js <out>`, `test/world/sideroads.js`, `node test/vehicles/run.mjs sideroad <out>`, `node test/net/errands.mjs <out>`, `node test/shot.mjs test/cargo/wares.js <out>`.
