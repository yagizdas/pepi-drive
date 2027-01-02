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
- `robots.js`: `layoutOf(n, lay)` decides which wing is where (`mirror`), the rooms, colours and roof things. The building itself is `src/art/station.js` since 2026-12-28 (see the end of this file). `lay` is in the state of the depot and says which machines stand there; 0 (old saves) gives the plain order. Crane, shelf, belt and hatch never move, the robots drive by those numbers.
- Lofty: closing the hand used to count as a knock (slip ignored for .5 s), and he tries goods three times.

## Cargo with addresses, side roads (2026-12-25)
- Every cargo entity has `state.addr = { k: 'd' depot | 'p' drop-off, id, z, name, side, turn }`, given by the host on spawn (`address` in cargo.js). How far: `TRIPS` and the tier of the kind (`hops` only says: nothing short, or nothing long). `fare(g, nice, mood)` is the pay at the address (distance, state; drop-offs +25 %). Pay at the wrong depot: refused; address already passed: 35 %.
- Depots sell: `state.offer` + `state.price` (35 % of the pay), E buys (`buy`), nothing for sale can be picked up. `state.bought` = depot number: the crane loads it when a car is parked. The lever is gone. `shelf(r)`: one cheap thing, then mostly `tier` 1 and 2.
- Kinds: the first 15 in cargo.js, 8 stranger ones in wares.js + art/wares.js (bell, jelly, storm, egg, watcher, mirror, lead, rockets). `tier` 0 lies around, 1 and 2 are mostly bought.
- Found cargo: `freight(p)` in places.js (half of the houses, all houses on side roads, few events).
- errands.js: drop-off plates (40 % of the houses, half of those on side roads, under 65 % of the bridges), signs in front of side roads, the list top left. Things over 60 kg only go to depots, because nobody can lay them on a plate.
- Side roads (reworked later the same day: the first ones ran beside the road like a second lane and had a building every 200 m): `trailOf` in world.js, at most one per 4096 m, from the seed. Half of them come back to the road, half are dead ends (`t.end`, with room to turn). They run straight out at 40 to 55 degrees, 170 to 440 m away, and are 300 to 1300 m long. `offAt` is the shape; `trailY` keeps them under about 10 % and level beside anything that has its own ground (`G.stands`). `along(t)` in places.js: at most one building or depot at the far end (`goalOf`), sometimes something small on the way, sometimes nothing (`PACE.side`). A sign with names stands only where there is a depot or a drop-off, otherwise a post with an arrow (`forkpost`), so nobody knows if it is worth it.
- One calm road for new trips (`G.save.road = 4`, 2026-12-31): the six lists together put something beside the road every 700 m, 28 seconds at 90 km/h, far too much. `calmer()` in places.js is one list for everything, side roads included: one thing every 1.5 to 3 km (about 90 seconds), a depot about every 7 km, `CALM` holds the numbers. Older trips keep their road, so the lists below stay as they are. test/places/scarce.js still has to end without `dryAt` for whoever carries cargo.
- The machine starts 30 km ahead. The roads in the sky get their place only when it is blown up (`machineGone` in beyond.js); while it lives there is only road out there. test/beyond/place.js checks that.
- Pace (changed 2026-12-25, the user found 10 km between depots far too long): depots 3 to 7 km apart, always (`PACE.depot`), a house or two in between, the long nothing is 5.6 to 6.7 km from one depot to the next. Trips saved before that keep the old road: `G.save.road` is 1 for them and 2 for new ones, and `planner(seed, old)` must go on giving exactly the old list for 1 (compare with `git show 360d3b1`).
- Supplies per 60 km: 210 to 340 l of petrol, about 40 meals, 4 to 5 serums. After changing `PACE` run test/places/scarce.js with `use=3.6`; `dryAt` should stay empty.
- `post(i)` in places.js: mailbox, parked caravan, bus stop, camp. One in most stretches of 1500 m, never beside anything else, always with a drop-off plate. Together with houses and bridges there is a drop-off about every kilometre.
- Trips: `TRIPS` in cargo.js, 1 to 3, 3 to 7 and 7 to 15 km. Every depot has at least two short ones on offer (`newGood`). Pay: `farther()`, about 5 to 10 for the short ones, 10 to 30 for the normal, 50 and more for the long.
- The shop row (reworked 2026-12-25, the user: "feels like a roblox obby prize section"): no matching frames, no titles. `layoutOf` says where things are: a hatch with an awning (`hatch`), the slot machine alone beside the toilets, the serum at the back of a parked ambulance outside (`ambulance`). Rope (`towrope`) is always first on the shelf and never sold out; 'strap' was the belt that holds bodies, never sell that. A serum is 20.
- Sell box (`sellbox` in cargo.js, one per depot): buys anything that is not cargo, thrown in or held at it with E. `resale(e)`: 1 for rubbish up to 5 for gold; the inspector's plate pays the same.
- Checks: `sh test/places/run.sh test/cargo/addresses.js|errands.js|sidecargo.js <out>`, `test/world/sideroads.js`, `node test/vehicles/run.mjs sideroad <out>`, `node test/net/errands.mjs <out>`, `node test/shot.mjs test/cargo/wares.js <out>`.

## Live radio (2026-12-25)
- The radio plays only real stations: `LIVE` in src/mods/sound.js, Kral FM, Süper FM, JoyTürk, Power FM (hits from all over the world), Habertürk Radyo (news), each a fifth of the dial (names drawn in `dialFace`, art/passengers.js). The invented bands and the robots' stock exchange are gone at the user's wish, and with them static and the use of the aerial. Loaded only when switched on; a lost stream is called again after 5 s. A new one needs https and CORS. Add its host to `RADIO` in app/main.js too, or the Windows program stays silent and needs a new installer. Kral FM is HLS: browsers without it (Firefox) get Süper FM there.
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

## Houses that feel lived in (2026-12-27)
- **The plan**: every house is a place x a situation. `src/sits.js` says how often and from which kilometre; `sitOf(p)` decides from the seed; a place takes part once it lists its `sits`. Not wanted (user): "unfinished" houses, a hint that something big sleeps, places going wrong further out, joke signs, jokes in item texts. Odd places stay odd.
- `src/art/homes.js` holds the houses done this way: `home(id, options, sits, build)`, then `befall(b)` draws what is going on there. **All 21 houses are done this way** (2026-12-28), spread over `homes.js`, `homes2.js`, `homes3.js`, `homes4.js`; the first drawings are gone. `STOPS` in buildings.js only keeps their names, weights and order, which decide where they stand: do not reorder it. A house sets `b.inn` (floor points of rooms, the main room first), `b.hide` (where a key lies), `b.back` (a car waiting beside the house, with a free way to the road), `b.siren0`, `b.front`, `b.table`, `b.spill`.
- `src/mods/situations.js` makes it happen (sleepers, raiders, ambush, phone, burning, petrol). `src/mods/utilities.js`: generator, fuse box, basin, shower, toilet, alarm, keys, drinks machine. Lamps, pumps and alarms ask `p.mains`; a lamp with `sw` has a real switch.
- **Furniture**: `b.furnish.real(name, x, z, ry, { y, loot, k, ajar, rx, rz })`. Models from art/models.json (CC0, `node tools/props.mjs`), some made in art/real.js. Every drawer and door is a body on a joint (`mods/cabinets.js`), what lies in it is loose. `b.put(kind, x, y, z, state, { inside })` is one certain loose thing. Rule of the user: what looks loose is loose.
- **Never `sleep()` or `setEnabled(false)` a body that hangs on a joint**: Rapier dies with "unreachable" (interaction_groups.rs) and the whole game with it. world.js nails such bodies down instead (`nail`).
- Things that settle in the first seconds make no noise and break nothing (`e.born`), else sleepers wake.
- The ground: `apron`, `settleIn`, `drifts` in buildings.js, `src/mods/depotsand.js` for depots. No slab may end in a clean edge on the sand.
- **Doorways**: stripes, panels and tiles on a wall are one long thin box each. `settleIn` cuts them at every doorway (`clearDoors`), whoever nails them on. `test/places/doorways.js` shoots rays through every door of every kind; only boarded-up houses and the upside-down one may be blocked. `window.HALF` = 1 or 2 does half.
- **Dry inside**: rain and snow leave out up to six boxes (`ROOFS` in art/nature.js), filled by `roofs()` in mods/world.js from `b.room` within 60 m, plus one for the big machine.
- Checks: `sh test/places/use.sh out [water power locks events fire]` uses everything; `sh test/places/stress.sh out` goes through every house in every situation; `sh test/places/look.sh out "[['motel','nest',.42,['front','corner','in']]]"` takes pictures; `test/places/open.js` opens every drawer.
- Saves: `G.save.plans` in places.js (`PLANS`) forgets what old trips remember about houses that were redrawn. Raise it when houses change their furniture.
- **The bank**: its vault opens with a key (sometimes on the clerk's desk) or with a tow rope between the door and a car, and a few seconds of gas (`ropable` in places.js, `r.work` in lash.js). Check: `test/places/vault.js`.
- A shutter may start open or bolted from inside (`open`, `bolt` in handles.js). The Park of Doors has one locked door with a room behind it, its key is in the attendant's hut.
- **Dust has the colour of the ground**: `DUST` in buildings.js, turned by places.js while driving. No fixed sand colour on anything that touches the ground, it looks pasted on in snow and marsh.
- Signs say what a sign would say. The ones that winked at the player are gone, also from the things between the houses.
- `test/places/doors.js` walks through every way in. It reports some that start inside a chair or a bed; the ways themselves are wide enough.

## The same for everything that is not a house (2026-12-28)
- **Depots**: `src/art/station.js` draws the building with the kit of the houses. It is a place of its own (`stationOf` in places.js, id `y<number of the depot>`, type `station`), so doors, cupboards, lamps, loot and breaking walls work as in a house. Rooms: `ROOM` (shop, toilets, office, canteen, store, plant, lounge), each with holes, inside and outside; behind the hatch there is a sorting hall. Measures: x = depot z, z = -depot x. Nothing loose may stand in front of a door: free wall is only at 13.05 and 17.35, between two rooms, because every room can be in every place.
- **Casino, car parts, hospital**: `src/art/services.js`. Each has a wing with rooms and a toilet. `skin` (cladding cut round the openings), `lining` (lower half of the inner walls) and `counter` are made there. No situations yet, the user wants them later (`sit` is undefined there).
- **Casino, drawn anew and bigger**: skeleton `src/art/casino.js`, looks in `src/art/casino/` (shell, decor, fittings), machines in `casino/machines.js`. Six slot machines, roulette, and blackjack (`src/mods/blackjack.js`, entity `blackjack`): a robot deals, three places, a chip is 10, no more than 50 on a place, E puts a chip or takes a card, F stands, a win pays double, blackjack two and a half times. The host deals; what the dealer has face down is not in the state friends get. `PLANS` 5 in places.js lets only the machines of older casinos be placed again. Test: `test/places/blackjack.js`.
- **Nothing that looks like a thing may be drawn into a house** (user, 1 January): whoever sees a hammer wants to take it. `src/art/loose.js` makes real things out of the moulds (`hang(b, 'hammer', x, y, z)` on a nail, `stand` on its feet; `place_<name>`, hanging until somebody takes it or the wall goes). Few of them: the user does not want it to get slow. Signs, paper, pipes, boards and what is bolted on may be drawn. And nothing may stick in anything else or in a wall. Test: `test/places/hanging.js`.
- **Caravan, bus shelter, toll booth**: `src/art/roadside.js` puts the new drawings over the empty ones in buildings.js (`again`). The caravan can be entered.
- **Paint**: `mesh('paint')` is for cars, it takes the colour of the material and turns painted machines white with rust. Machines use `mesh('enamel')`.
- **Lamps**: only three real lamps burn at once. `lights()` in places.js now prefers the near ones to the strong ones, otherwise a small room stays dark beside a bright hall.
- Checks: `test/places/lookdepot.js` (pictures), `test/places/doors.js` with `window.LIST = ['y3', 'casino']`, `test/places/service.js`, `test/cargo/toilets.js`.
- **Pumps**: `src/art/pumps.js` has one body for all: `post` for filling stations, `row` for depots (one slim pump per liquid, name on the front and on the round head, price, sight glass, drums that run while it pours). Places in a row: `spotOf`. The nozzle hangs beside the pump; `deep` on a definition says how far behind its collision box the crosshair still looks for things on it. Check: `test/cargo/pumps.js`.
- **Not every liquid everywhere** (29 December, user: "dont showcase every fluid there"): `liquids(n)` in cargo.js, 2 to 5 per depot, now and then a dry one. Petrol and diesel are never missing or dry at two depots in a row. Where a pump was taken away a capped pipe may be left (`stub`). Depots of older trips keep what they had. Check: `test/cargo/pumps.js`.

## Grinder, old silo (2026-12-29)
- Both are `YARDS` in art/services.js (`yard: 1`), planned by `PACE.yards` in places.js. A list of their own: never put them into SERVICES or BUILDINGS, or the road of every saved trip changes.
- **Depots buy scrap only.** The grinder makes it out of anything (`G.scrap.of`), cars part by part; the casino's hole pays `CASINO` = 40 % at once.
- **A real hole in the ground**: `deep: { r, sink }` on a place gives it a second entry in `G.flat` with `sink` (`p.pit`), taken along with `p.flat`. The lattice is coarse, so about 23 m around are lowered: a solid slab must cover all of that, and `G.height` is the bottom of the pit there. `under()` in mods/rocket.js puts back who fell below before the slab stood.
- The platform keeps `left`, `ready`, `woke` with the place (`sold` in places.js), so the engine is taken once and the creatures come once.
- **Fewer creatures** (user: "way too many"): caps in mobs.js grow with the number of players (`most()`), and a house that was cleared stays calm for a long time (`G.save.calm`).
- Checks: `test/places/grinder.js`, `test/places/silo.js`, `test/cargo/sellbox.js`, `test/cargo/crates.js`.

## Show pit (2026-12-29)
- `YARDS.tvpit` in art/services.js, everything that moves in mods/limo.js + art/limo.js. A real hole like the silo's (`deep`), one place about every 24 km from 6.5 km on.
- `showpit` counts televisions lying in the hole (`tv`, and the real one out of houses). At five: `ready`, `t0`; board, lids and platform run off the clock alone, so late joiners see the right moment. `left: 0` once the car has been handed over (host), kept with the place: it never gives a second one.
- An apron that starts at z 0 is a sheet over the hole. Start it at the slab's edge.
- Loot: `tv` has its own weight in TABLES.junk and roadside (mods/items.js), or five would take all evening.
- Checks: `test/places/limo.js`, `node test/net/limo.mjs` (two players). Developer menu: "Show pit".

## Army post and roadblock (2026-12-31, new on 2027-01-02)
- `YARDS.dugout` (the Weevil, whole but without its turret) and `YARDS.warfield` (the roadblock: the turret, rifle bullets, crates). How both look: art/dugout.js, mould set `dugout`. About one each in 22 to 24 km. New yards go at the END of `YARDS` and `PACE.yards`: a later kind keeps clear of the ones before it, so old roads stay as they are.
- `warfield` was a battlefield until 2027-01-02 (user: take it out). The roadblock keeps its key, `r`, `off` and the turret as the first thing put down, so a taken turret stays taken. In a trip that had already been there everything lies where it lay, the turret about 40 m off the road. `r` and `off` also decide where the railway may run: leave them.
- Each half of the road is shut once, 16 m apart. A straight way of 2.9 m stays open in the middle because rivals only follow the road; near `p.road` they take it slowly (rivals.js). Keep both.
- `YARDS.crushring` (the Gulper at the start of its run over five flat cars), one about every 27 to 34 km from 12.5 km on. The flat cars are scenery, one solid box each and no `b.car`: five real wrecks would cost a hundred thousand triangles each.
- `b.car(x, z, ry, wreck, { body, whole: 1 })`: always there, nothing missing, nothing welded on.
- Dust is painted over everything that faces up. A dark patch on the ground needs `m: 'sand'` with `alpha()`.
- To look at places past 20 km add `&edge=90` to QUERY.

## Street lights, hanging lamps, seats, lids (2026-12-29)
- **Street lights**: shapes in `src/art/streetlights.js` (wooden mast, steel arm, concrete with two tubes, site mast). Where they stand is worked out in `lightAt(n)` in mods/world.js, one possible place every `ROW` = 34 m, so host and guests agree without a word: rows at buildings and depots, at side roads, some on open road. About a third are dead, some tired. Only the three nearest are real lights (`GL`, shared list `G.glows`); all others are a pool drawn on the ground and a halo. They break like telegraph poles (`weak`). `G.road.lights(a, b)` lists them. Checks: `test/world/lit.js`, `test/world/streetlights.js`.
- Test pictures more than 20 km down the road are black with red lines: the machine has not built that part yet. Use places before that.
- **Hanging lamps**: `b.model` of a lamp in `HANGS` (art/buildings.js) becomes a body on a ball joint (mods/handles.js, `hung`), and the light of the room goes with it. Linear damping (`air`) is what stops the swing, angular damping hardly does.
- **Pictures**: `face` in tools/props.mjs cuts other paintings into the same frame (`name#1`, `name#2` ...); `framed()` in art/models.js deals them out so that one building does not repeat itself.
- **Seats**: `sit: [height, z, [x ...], 1 = stool]` in art/real.js, or `def.seats`. `rest` is how high the seat is (feet reach the floor), `round` turns the body with the head, `flip` is for a drum on its head. Nobody can sit on what lies on its side. Falling off: mods/sitting.js (tipped, knocked, or leaning too far out with Q or Z on something narrow). Who sits on a roof or a boot cannot slide about any more. Checks: `test/places/sitting.js`, `test/net/strike.mjs`.
- **Chests in the hand** (`pack`, `unpack` in mods/cabinets.js): while one is carried the lid falls shut and is mounted, and so is what lies inside. All of it comes loose once the chest lies still, not before: loose things in a falling chest broke it from the inside. A lid or door feels for walls first (`roomFor`) and stops there. Check: `test/places/lids.js`.

## Depots are safe (2026-12-31)
- The user saw thieves empty a depot and wanted a safe haven. `src/mods/haven.js` runs it, `src/art/haven.js` draws it: `rampart(b)` (scrap wall, two masts; called at the very end of `build` in station.js so that nothing else in the building changes), `sentry`, `starter`.
- **Guns**: four `sentry` things per depot (`SPOTS`: two on the front corners, one at the back, one below the hall roof for the yard). The host decides (`think`, `shoot`), everybody turns them with the same sum from `state.to` (whom they aim at); `state.k` counts shots. Thieves first. What they kill drops nothing and counts for nobody (`sag.byDepot`). They also shoot rivals and the ape.
- `G.haven.at(x, z)`: guarded ground, no Sag is born within `FREE` metres.
- **No power**: `state.dark` on the depot, `unlit(n)` decides from the seed: one in five, never the first, never two in a row, only in trips with `G.save.unlit` (set for new trips), so an older trip keeps its depots. `d.start()` in cargo.js begins the robots' work; anything that sells asks `G.haven.off(e)`; lamps of the building ask `p.dark`. 4 to 6 Sags live inside (`nest`), more with friends. A battery with 5 % or more on the shelf of the cabinet (`starter`, slot `cell`) starts it for good; the depot charges that battery and it can be taken out again.
- Do not call a field of a state `hung`: keepsakes.js takes it for something nailed to a wall.
- Checks: `QUERY='?seed=7' sh test/places/run.sh test/places/haven.js out`, `node test/net/haven.mjs out`.
- **How many Sags**: `CURVE` in mobs.js, new on the same day: 2 per km on the first 5 km, then 6, 12, 18, 24 (one player, by day), `cap` awake at once from 3 to 20, 4 more per friend, 32 at most. `STOP`: denser round houses. The empty stretch from km 97 to 103 was a leftover and is gone. Check: `test/mobs/density.js`.

## The ways into a depot follow the road (2027-01-01)
- The floor of a depot is level, the road is not. Both driveways were flat boxes that reached 40 cm into the lane: downhill they stood there like a kerb of up to 2 m. Now `rimOf` in cargo.js says where the asphalt ends in front of the four corners (`state.rim`, synced, worked out anew on every load, so old trips are repaired too) and `driveways` in robots.js makes ramps to there. Drawn and solid are the same pieces.
- No plan, position or ground height changed. Where the road falls 11 % the ramp is steep (about 35 degrees), but there is no wall.
- Rule: `test/world/driveways.js` (nothing of a depot on the road, no kerb on the way in).

## Depots modelled in Blender (1 January 2027)
- `src/art/station.js` is only the skeleton now: solids, dice, furniture, signs, lamps. At its end it hands `P` (wings, hall, posts, sheets, boards, canopies, places on the roof ...) to three files that draw and nothing else: `src/art/depot/shell.js` (walls' dress, steel, roofs), `decor.js` (roof things, pipes, yard, room fronts), `fittings.js` (frames, doors, shutters, switch, valve, hatch). Their pieces come out of `tools/forge/make/site_depot*.py`; how that works: `tools/forge/README.md`, "Buildings".
- Round two: `depot/props.js` (what hangs in the rooms and lies in the yard, same rules), and files of their own, outside the building kit, for what works there: `yard.js` (slab with its ramps, paint and stains in one surface, number signs), `belt.js` (platform, belt, strips, plate, hoop; `run()` every frame, does nothing while the belt stands), `clerk.js`, `shop.js`, `scrapbox.js` (garages use it too), `starter.js`. They and robots.js import each other: use what comes from robots.js only inside functions.
- Nothing flat may lie in the plane of something else: the platform flickered because planks and box had the same top. Sand on the slab is thin drifts with a broken edge (`depotsand.js`), never a wide fade over the concrete.
- The guns stand where `SPOTS` in mods/haven.js says; the hanging one needs the arm that shell.js draws (`gunarm`): move both together. The cabinet has `state.open`: E opens the lid, with it open a short E shuts it and a long one is for the battery. A battery put in by code opens it.
- Clause's arm reaches 1.8 m: -.23 is the angle over the plate (`over` in `desk()`).
- The three may be changed freely. In station.js the order of solids and of every die is what saved trips count by: add at the end only, and never in the three files.
- So a crash does what it did before: no more pieces, the same things come off. Check: `test/places/depotcrash.js` (cars into door, window, gate, wall, posts, barrier), `AGAINST=origin/main` shows the differences.
- Doors with `state.look = 'depot'` (also switches, shutters, valves) take their model from fittings.js; without it the old ones. Torn off leaves keep the `look`.
- Next building: give it its own folder beside `src/art/depot`, its own `look`, and the same split.

## Filling station modelled in Blender (1 January 2027)
- `src/art/filling.js` is the skeleton (taken out of homes.js, solids and dice in the same order), `src/art/filling/` draws: `shell.js` (walls, roofs, posts, island), `court.js` (the ground in front: slabs, cracks, oil, paint and sand in one surface, one shader, made ready while loading in `depotsand.js`), `decor.js` (roof things, what hangs in the shop), `fittings.js` (doors, window, switch). `src/art/pumps.js`: the post pump is new too, the nozzle and `userData` are as before. Pieces: `tools/forge/make/site_fill*.py`.
- Which look belongs to which files: `FIT` in buildings.js (`depot`, `filling`), one line for the next building.
- `b.near = true`: pieces without `fr` belong to the nearest solid, up to 32 cm away, otherwise they stay for ever. Models of `b.model` (lamps, clock) then leave with their wall as well, also when they load after the crash (`tell` in `put()`, `L.late` in places.js). Other buildings do not set it and keep the old way.
- `lay(name, material, order)` in buildings.js: a surface of its own for `b.raw(g, ..., { m: name })`.
- The box with the spare cans (`b.furnish.cans`) is modelled and shared with the garage and the museum.
- Check: `test/places/housecrash.js` (`QUERY='?seed=7&type=workshop&house=2'`: which building, which one of them). A crash is chaotic: count the pieces of several houses together, never one alone.
- **Doors**: a door somebody on foot pushes (`e.shoved`) opens, however fast they run, and never breaks out of its frame. Cars and thrown heavy things still tear it off.

## Garage modelled in Blender (1 January 2027)
- `src/art/workshop.js` is the skeleton (taken out of homes2.js, solids and dice in the same order; new solids at the end, before `unlit(P)`), `src/art/workshop/` draws: `shell.js`, `decor.js`, `fittings.js`. Pieces: `tools/forge/make/site_work*.py`. The ground is `court('garage')` in `filling/court.js`: one shader text per `KINDS`, the sand and the concrete are shared.
- `src/art/bones.js`: what such skeletons share. `quiet(f)` keeps solids and dice of f and throws away what it draws, `put`, `walls`, a roof of plates that can fall in, `unlit`.
- The shutter is not squeezed like the others: `userData.roll` there is an object whose setter pushes the slats up into the box. The office door is picked by its colour in `door()`.
- The hook of the winch used to be born at the middle of the world and flew about on its cable (`local()` in places.js hands out a shared vector: never add another shared one to it). It lies in front of the winch now.
- The first modelled house was invisible for 1.8 s on Windows: its surfaces had no program yet. `cloths()` in buildings.js, made ready while loading in `depotsand.js`: a new kind of surface for houses belongs in there.

## Motel modelled in Blender (1 January 2027)
- `src/art/motel.js` is the skeleton (taken out of homes.js, solids and dice in the same order; the ice machine, the plant box and the front of the desk are new solids at the end), `src/art/motel/` draws: `shell.js`, `decor.js`, `fittings.js`. Pieces: `tools/forge/make/site_motel*.py`. The ground is `court('motel')`. Every room has its own paper, panels and rug (`P.rooms`).
- Side walls: the left one has the big advert, the right one a sign and a field of ornamental block. Look at both before hanging something there.
- Signs of a house are one canvas (`atlas()` in buildings.js). It is painted by the processor (`willReadFrequently`): left to the graphics chip, the fifty signs of the motel held up one picture for 200 ms.
- `thaw()` in moulds.js unpacks all modelled pieces while the game loads (about 0.1 s), so the first building of a kind does not have to.
- Framed pictures are called `name#number`: whoever looks up a size by name cuts that off.

## The other houses modelled in Blender (2 January 2027)

- One file each in `src/art/`, its set is `tools/forge/make/site_<name>.py`, baked to `src/art/moulds/<name>.json`: carparts, clinic, grinder (the machine: crusher), bank, silo, diner, museum, starhouse (observatory), testcentre (simulator), lighthouse, tankhouse (water tower), greenhouse, manuals (reading room), radiohouse (radio station), drivein, light (laundry, coach stop, tyre shop, rest home, bunker, upside down house, TV pit, ambulance). `scrapland` has the heaps and stacks of the scrap land. One line of each stays in homes*.js or services.js.
- **Order**: solids, dice and things come in the same order as before, or saved trips break. New ones only at the end; `b.late` in homes.js runs after everything saved trips count.
- **Nothing that could be taken is painted in** (user). Chairs, tools, books are things of the game. Only what a house is about stays fixed: poker table, grinder, hospital bed, telescope, pumps.
- Since the evening also doorpark (park of doors), dugout (army post and roadblock), lockup (lone garage), crushring. Every kind of place has been done.
- Crash: `test/places/housecrash.js` drives into any house from every side; pieces should stay near the number from before.

## Things in the rooms (2 January 2027)
- How a thing lies: `G.items.lying(kind, yaw, q)` in items.js, by its size: flat ones on their face, long thin ones on their side, the rest stands. `UPRIGHT` and `LIES` are the exceptions.
- Where: `strewn` in places.js puts it somewhere within 34 cm of its spot where all its corners stand on the same board and nothing else is; what was placed on purpose (`b.put`) moves 7 cm at most, pots on stoves (`SET`) not at all. A spot beside the board finds the nearest bit of it. A house filled in one go is not in the lists of the physics yet, so `close` asks the colliders nearby one by one; a plain `ray` finds nothing there.
- Ovens: a flap hangs far off its own middle, so its motor has to be ForceBased, or it is too weak to close (cabinets.js). They never start ajar.
- The wheel machine is gone (asked for). Its place in the list of machines stays empty (`b.serves.push(null)`), because trips remember machines by number. Wheels are still on the shop wall of the garage.
- Checks: places/strewn.js, places/ovens.js.
## Buildings are files (user, 2 January 2027: edits should change the building itself, not lie on top of code)
`src/art/places/<kind>.json`, one piece a line, rules at the top of `src/art/filed.js`, which makes a building of it (`pour`). Shapes that are not moulds and drawings on signs: `places/shapes/`. `tools/placefiles.mjs` packs them into the page.
- **The file is the building.** The function that drew it is only kept as `code` for the tool that made the file (`node tools/bakeplace.mjs <kind>`). Do not bake again: that throws away what was changed by hand.
- A second one of a kind is `motel+2.json`. `which` picks by the seed of the place, so a new one only changes the places that get it. Rooms (`motel.left.json`) belong to every motel; a line `slot` says where one goes.
- Dice are lines too (`roll`, `pick`), other lines hang on them (`alt`). Situations (`sit`), fuel and the side of the road work the same way. What a situation adds to any house (`befall` in homes.js: fire, raiders, planks) is still code and comes on top.
- Ids are for good. The editor gives new lines random ones (`m_k3f9a2`), so two people can add things at the same time.
- Pieces that follow the land say `lie`, by the road `edge`; the ground around a house is a shape whose corners do it each.
- Saved trips know things by number. A visited place remembers its file and a check number of the lists (`numbered` in places.js); if that no longer fits, this one place is as new. Moving things and adding them at the end resets nothing.
- An edit is one of the old lines (arranged.js), carried out once on a fresh building; then the lines that are different are written (`fold` in src/art/fold.js). src/mods/arrangefiles.js keeps them: in the browser, in the folder, undo, duplicates.
- A new building: draw it in code like the others, bake it once, then it is a file. The tool knows a throw and a piece by the spot in the code that makes it and by the round of the loop (tools/loops.mjs), so a chair is one line whatever the dice say about it.
- Where every throw hangs on the ones before it (the park of doors: which frame comes next), the file keeps them as they fell and there are several files: `node tools/bakeplace.mjs doorpark,doorpark+2,doorpark+3`, the list `STAY` in tools/bakeplace.page.js.
- Modelled anew in code after 2 January 2027? Then bake that kind again with AGAIN=1, or nobody sees it. Look first whether somebody changed its file by hand (`git log src/art/places/<kind>.json`): that is lost.
- Checks: `test/places/filed.js` (every file in every situation, edits), `node test/places/arrangefiles.mjs <out>` (the editor in Chrome).

## The small places beside the road (user, 2 January 2027)
Party, satellite, ticket booth, pile-up and the others are modelled in Blender too: `src/art/side/{wrecks,rest,odd,posts,signs}.js`, models from `tools/forge/make/site_side*.py`. They are files like the buildings and open in the editor. The code (`again(id, build)`) is only what they were baked from. No new texts on them.
- What goes with the bends of the road has `bend: [x, z]` in its line (turned with the road around that spot) or `bend: [x]` (only moved), on a slope `lean`. The file holds it as on a straight level road; `carried` in filed.js brings it to this one, `put` in fold.js brings an edit back.
- `$next` in a text is how far it is to the next services.
- The bake tool builds each of them in a bend and on a slope, by code and from the file, and says what stands elsewhere (`check`). Places whose looks hang on the seed (court) differ there by nature.

## The editor for buildings (user, 2 January 2027: "not while on the game", "select the houses and edit them and save them")
`npm run edit` (tools/edit.mjs), then "Edit buildings" on the main screen: src/mods/arrange.js, a page of its own (`?studio=motel&v=5`) without menu, trip or saves. For buildings that are files it changes those; for the rest there is a list, `src/art/arranged.json`, rules in `src/art/arranged.js`.
- In the published game the word `build` on the main screen shows the button (user). There the changes are kept in the browser (`draft`) and written into the project folder somebody chose; the Windows program can only save the file. Nobody's trip changes before the file is published. Check: `node test/places/arrangeweb.mjs <out>`.
- **Before changing how something that is still code is laid out: look in `src/art/arranged.json` for lines with its name (`in`).** They are what people changed by hand, and they are laid over your code. Keep them working: a line finds its piece by name and spot (half a metre), so if you move or rebuild that piece, change the line too, or write the change into the code and take the line out. Never just drop one.
- Take out, move, turn, add: models on walls, signs, furniture, loose things, machines, seats, lamps and other moving parts (`rig:`), doors, shop machines (`shop:`).
- Take out, move, turn, stretch and copy: what is merged into the building (`part:`), by its mould's name or its shape, with its size. `b.raw` notes which pieces belong together (`part`, `kin`). Walls, floors, roofs and the ground are locked (`fixed` in arranged.js, by size and by name in SHELL): they hold each other up. A moved piece takes its solids, lamps and ladders along (`haul`); labels and moving parts on it are selected with it (`kins` in arrange.js).
- The shell is walls, floors and roofs only; everything else can go (user). `LOOSE` in arranged.js frees things as big as a wall (crane, boat, aerial, rug). A new building: one object, one mould, one `b.mould` call.
- Copies of what has no name of its own (merged pieces, signs, props, machines, seats): `of` is the spot of the original in the same kind of building. `twins` in arranged.js takes them before anything is changed and puts them up after everything, at the end of the lists. A house whose dice left the original out has no copy either. Check: `test/places/copies.js`.
- Stretching: `grow: [x, y, z]` along the piece's own sides, solids included. Not for furniture and loose things: their bodies have one size.
- An item (`put:`) with `tilt` lies exactly in that pose (`posed` in places.js), one without lies as `G.items.lying` and `strewn` say.
- A small thing inside a spawn area wins the click over the area's box (`pick`).
- Turning: `turn` upright, `tilt: [x, z]` for the rest, one rotation in the order y, x, z (`spin` and `spun` in arranged.js). Spawn areas and doors only turn upright. Tipped furniture falls as physics wants.
- Lamps put up by hand: `SHINE` in arranged.js says for each lamp model where its light is; `shine` puts it on the switch of the nearest lamp with no wall between. A new lamp model needs a line there. They go to the end of `b.lamps`.
- Play (`play` in arrange.js): the place is built again with `bare` off and one walks in it; everything that came into being since then is removed when the mouse is let go.
- Published versions: tools/arrangedversions.mjs reads them from git (of files only the lines that are different from the newest), build.yml puts them beside the page as `arranged-versions.json` (the newest 40), `npm run edit` serves them itself. `peek` only shows one, the next change makes it one's own.
- Size of a spawner: `wide` in metres. `roam` in places.js picks a place within it, never behind a wall, with dice of its own. Drawers, cars and the cargo in front have none.
- Spawn areas: in the editor nothing that comes by chance is brought (`G.places.arranged.bare`), only its place is shown. `b.zones` has every call of `b.loot`, also those that stay empty in this house; a spot keeps its dice (`roll`, `seed`), so a changed chance changes nothing else. Shown is the real chance (k and the table's `nothing`); once somebody sets it, the spot never comes up empty on top of that (`exact`). Cars: 38 % on the new roads (`carOdds`), cargo in front: `freightOdds`.
- `sow(p)` changes spawners before `promise(p)`, so the promised fuel and meal move to another spot; only if there is none left do they lie on a removed one. Tables for hand-made spawners (engineparts, petrol ...) are at the end of SHELVES in places.js.
- Signs: `text` in a line replaces the words or a drawn picture, on both sides of a board. A drawn sign is drawn by its own code with other words (src/art/respell.js), so colour and font stay; signs drawn without words (pictures, single strokes) cannot be changed. Words of letters that are models are `letters:OFFICE`: the letters go and the new word is painted in layers of the same height, depth and colour (`spell` in arranged.js). A new function that draws words has to call `g.spell` first, as `word()` does.
- Nothing leaves the lists of a place, it is only marked `cut`: saved trips know pieces by number. Whoever draws or spawns from a new list has to pass over `cut` (isOut() does it for everything with a key). New pieces go to the end.
- Found again by kind and spot (half a metre), or by being the only one. If a building is laid out anew, old lines may find nothing: harmless.
- What stands on a moved piece of furniture comes along. What was promised (fuel, meal) and things put there on purpose (keys) are never lost.
- Furniture already standing in a saved trip stays as it is until that place is unloaded.
- The depot's building is not in the editor: it needs its crane.
- Checks: `test/places/arranged.js` (everything out, every kind of place), `test/places/spawners.js` (0 %, 100 %, other kinds, new ones), `node test/places/arrange.mjs <out>` (the editor in Chrome).
