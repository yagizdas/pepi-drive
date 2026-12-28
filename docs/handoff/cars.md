# cars: handoff (Version 3, physics pass)
**Files**: mods/vehicles.js (car, engine, hands, first car), src/carwreck.js (crashes, dents, glass, hanging parts, hinges, wheels, being run over), src/lash.js (straps, tape, tow rope), cardata.js, art/cars.js (all eleven bodies have a shell). carwreck and lash are only imported by vehicles.js.
**How a hard crash works (src/softcar.js)**: a car is a rigid body until its shell is about to enter something solid (wall, pole, another car, the ground from above) at more than `START` = 2.3 m/s. Then it is a cage of about 200-500 nodes and 1500-3000 beams until that is over (at most 110 steps).
- `crashStep` (fixed, order 92) runs 8 or 12 small steps ahead of the solver. The solver skips that pair (`G.hooks`, passed to `phys.step`). `back` gives the cabin's motion to the rigid body, `crashAfter` (after) reports the damage, `parting` eases the car out before the solver gets the pair back.
- Beams work like friction: they can only slow down what their ends do to each other, up to their strength. So nothing here can add energy. Above the strength the beam keeps its new length.
- `carwreck.js` bends the meshes by the cage (`bend`, `shift`), shrinks the colliders (`crushed`), and decides what comes off (`report` -> `wreck` -> `crush`): by energy, and by how far the metal carried the part (`GEO`, metres).
- **More or less brittle**: `STIFF` in softcar.js (lower = crumples deeper), `BRITTLE` and `GEO` in carwreck.js (lower = parts leave sooner). Now, middle car into a wall: 20 km/h 10 cm, 40: 57 cm, 60: 1 m, 90: 1.5 m and the engine is out.
- **Traps**: `worldCom()` and `col.translation()` are one step late after `rebase` (use `comOf`). A hanging part stuck in the wall shoots the car away through its hinge, so it shares the car's skip list (`kin`). A car has many colliders but is one obstacle. Always run `rolls` after a change: it looks for NaN in random rollovers.
**Smaller knocks** still go the old way: every outer part has its own collider on the car body (`dress`), rebuilt when slots, dents, hubs or glass change; windscreen and rear window are thin colliders until they are out. `impact` -> energy per kg, 3 steps are one crash (`r.crash`), then `crush()` goes inward from the contact: strain > .17 loose, > .62 hangs, > 1.15 off. Strength: `TOUGH` (J/kg), `BOND` (N).
**State**: part `{ hp, loose 0..1, bust (latch broken), dents, glass, how { slot, sd }, bend [nx, ny, nz, hx, hy, hz, text] }`; car `{ cage (text, 5 mm steps, one character per number, 3 per node), cageN, dents, dentN, glass { windscreen: [0|1|2, u, v] }, hubs { wheelFL: 0 straight .. .9 folded .. 1.5 leaves }, buckled { playerId: 1 }, frame }`. A dent is `[x, y, z cm, dir %, depth mm, reach cm, width cm]`; add 1 to `dentN` after changing dents. Load: `state.lash = 'tape' | 'rope'` or `state.strap = 1`. Rope item: `state.tie = { a: [car, x, y, z], b, len }`.
**rt**: `slots[slot]` bolted, `hung[slot]` hanging on a joint (open doors, bonnets, lids are hinges). `G.wreck = { dangle, ajar, tear, shove, openness, hurtWheel, smashGlass, dent, undent, shift }`, `rt.crumple` = the running crash (not `rt.soft`, that is soft CCD), `G.lash = { lash, unlash, untie, ropes, lashed }`.
**Hands**: tug opens latches, loosens and tears parts, pulls dents out; tap E = push open / slam; hold E on a dangling part bolts it back; hold E on a rattling part tightens it; T = seat belt. Tape or tow rope in hand + E on a load = tie down; tow rope + E on one car, then on another = tow; E at a knot unties.
**Glass**: `impact` of a thing under 90 kg near a pane: 4 Ns cracks, 17 Ns added up breaks. Only the first .07 s of a touch counts. Thrown things get CCD on `drop`.
**Loads**: cargo.js still mounts strapped goods; lash.js turns every `load…` mount into a fixed joint in the next step. Snaps at about 6 g averaged over five steps. Own count of the damage, because goods strapped side by side press on each other.
**First car**: `deal(seed)` picks body, engine, box, wheels, wear, missing panels, frame until `potential()` says 45-78 km/h and pull > .24. One wheel lies beside it, fuel for about 12 km at full throttle (part in the can). `G.freeCar(pos, yaw)` = a complete one. Not dealt when `G.loaded`.
**Before a part leaves**: call `W.snap(car)` first. `unmount` reads the drawn mesh, which is several steps old when no frame was drawn; without it parts start metres away with huge speed. `hungStep` (pinched panel) and `freshStep` (1.5 s speed cap on torn parts) are only safety nets.
**Wheels**: a kerb or pothole step `rise` seen by the second ray bends the rim (`hurtWheel`, grows with speed). The wheel collider and soft CCD are only on when something is in the way; always-on versions flipped cars on 9 cm potholes.
**Tuning spots**: rollover and steering at speed `TT` above `carStep`; clutch for peaky engines `biteOf`; soft ground `ROLL`, `SOFT`; wheel collider .52 of the radius (bigger ones catch on potholes); each wheel has a second ray ahead.
**Events added**: `thrown(player, car, velocity)`, `runOver(player, car, speed)`.
**Tests**: `MODS=vehicles node test/vehicles/run.mjs crash|carcar|rolls|seam|parts|look9|lab|offroad|rollover|deal <outdir>`; `MODS=vehicles,items ... glass`; `MODS=vehicles,cargo,items ... load`; full game `QUERY='?seed=5' ... firstcar`, `... full`; save round trip `node test/vehicles/keep.mjs`.
**Open**: tape on a roof is borderline in a full-lock swerve at 60 (held 2 of 4); no trailer; tape does not repair panels; ordinary doors' fixed side windows have no collider of their own.
## Pileups (2026-12-24, later)
- The cost was drawing, not physics: bent sheets were cut anew for every dent. carwreck.js now has a purse of 4.5 ms per frame (`PURSE`), nearest first. softcar.js: at most 2-3 cars crumple at once, metal that has crumpled for long needs a harder hit (`hot`), steps adapt to the measured cost. core.js: no catch-up ticks after 22 ms, only the 70 hardest contacts are felt.
- Measured with a processor slowed 4x (test/shot.mjs SLOW=4), three cars colliding: 2.2 -> 17.8 frames/s, worst frame 669 -> 124 ms.
- First car: `deal(seed, whole, crew)` only draws bodies with enough seats, four at most (user, 2026-12-25: five or six people do not need the bus). When somebody joins and the first car still stands where it was dealt, `enough()` in vehicles.js swaps it for one with enough of them. A driven car and a saved trip keep theirs. Check: `SEED=3 node test/net/crew.mjs <out>`.
## Later (2026-12-25)
- Lamps: brake, tail and front lamps, cabin lamp on L (`state.dome`); horn is N. V is the view from outside (`mods/chase.js`, `G.chase`), the gear stick bottom left is `mods/shifter.js` (driver only, a gate that is built from the number of gears), numbers on the speed dial come from `figures()` in art/cars.js.
- `whyNot` / `state.why` in vehicles.js and `whyLine` in words.js: why the engine did not start.
- Seats outside (roof, bonnet, boot, bed): `zone / perchAt / board` in passengers.js. A lid moved by hand never hurts (`calmCar` in death.js).
- Standing cars used to hop 10 to 34 cm: a body was put to sleep while a lid still moved on its joint. `sleepAll` puts everything to sleep together. Check: test/vehicles/hop.js.
- Wipers: P (`state.wipe`), passengers.js `wiping()`. The film of dirt is the windscreen's own geometry, two upright blades clear one half each. The old string is gone. Check: test/passengers/wipers.js.
- A resting car must not sleep while a tied load is awake (lash.js `lashStep`, vehicles.js on 'hang'), or the joint does not hold and the rope breaks by itself; the same the other way round. Check: test/vehicles/tie.js, ropesleep.js. With the rope in the hand T means tie, not "put in boot", and looking near the load is enough (`aimed`).
- Boots (`room` in boot.js): a boot must not reach into anything solid of the car, or "Put in boot" squeezes and breaks things. `wall` in cardata.js ends it at a bulkhead (wattle). The boots in the nose (pip, shiv) lie inside one solid hull: `load.solid`, things are held there at once, no rope, and `lift` brings them straight to the hand.
- Tying (lash.js): only a rope ties. T held about a second ties a loose thing that lies on a car, again unties it and gives the rope back; a crash over 6 m/s breaks every rope. Without a rope things only lie in the car.
- Continuous collision is on only while something really flies (`swift()` in core.js); it cut the step of a scraping car short and tore ropes off.
- Checks: outside, ropes, vessels, hop in test/vehicles, six players in test/net/crew.mjs.

**People weigh nothing** (user, 2026-12-25): `weigh()` always counts one driver of 80 kg, whoever sits in the car, and people on the roof do not press on it. Leaning out still tips the car.

## Newer cars and parts, by distance (user, 2026-12-25: "more cars that is not starters and unlocked throughout the journey, also better engines, maybe getting more modern")
- **One rule**: `from` in cardata.js (cars, engines, batteries, wheels, gearboxes) is the first kilometre where a thing exists. Nothing with `from` is ever dealt on a first car or a free car. There is no unlock menu: things are found, and only last for the trip.
- Round one: `nettle` (6 km, 4 seats, all wheels pull), `tusker` (12 km, 5 seats, big boot); engines `engineTurbo` 6, `engineSix` 12, `engineTwin` 20, `engineBlown` 24; `wheelGravel` 5, `batteryVault` 9, `twinClutch` 10, `wheelTrail` 11.
- Round two (agreed, not built): armoured truck from 20 km (4 seats, slow, thirsty, shrugs off raiders and crashes), electric saloon from 28 km (5 seats), prototype from 38 km (2 seats, fastest, fragile, no room).
- **Where they come from**: `leave` in places.js. The first one of each new car is certain (`G.save.met`): on a side road at once, on the main road `LATE` km later; `standNew` puts one in front of a house that has no car of its own. At most one per place. It always lacks a battery or a wheel, one in four the engine too. `better` = an old wreck with a newer engine, gearbox or battery in it. Loot (items.js) and the depot shop (cargo.js, `stockList(r, km)`) follow `from`, too; prices are `price` in cardata.js.
- `thirst` (engineTwin): takes battery charge per kW besides its acid. Empty means a tenth of the power until the alternator has caught up, never a dead stop.
- A car with an upright tailgate: `estate` (pillars, side windows) and `gate` (the lid) in art/cars.js. `flares` = wide arches, `spots` = extra lamps that light with the headlights.
- Measured flat out: nettle 0-100 in 13 s, top 127; tusker 15 s, 112; shiv with engineBlown and twinClutch 5 s, 181 (the only way to 180).
- **Lids fell off parked cars** (also in older versions): the engine sometimes refuses to let a car sleep, `carStep` then woke only the car, and everything on a joint fell through it. It now wakes all that hangs on it.
- Checks: `lids`, `look10 <out>`, `newer` (PART1=0..2 for a third), `newer2`, `boots <out>` in test/vehicles; `QUERY='?seed=5' sh test/places/run.sh test/places/newcars.js <out>`; `node test/shot.mjs test/cargo/newer.js <out>`.

**Cars run straight** (user, 2026-12-26: "my car is riding towards the right while I sleep"): every first car was dealt a crooked frame (`frame.pull`), up to 12 m to the side in 65 m with hands off. It is no longer used, also in saved trips. Still pulling to a side: a flat or odd front wheel, and what a crash has bent (`askew`). Tying the wheel now ties it straight, not at the angle it had. Check: `node test/vehicles/run.mjs drift <out>`.

**The wheel strap never worked by hand** (found 2026-12-26): in passengers.js a key that was answered is put in `eaten`, which makes `input.held` false for everybody, and the line that lets go of a hold asked just that; every hold restarted each frame. Now "Let the car drive straight on" (E held 0.6 s): only while the driver looks down at the wheel and the car rolls, at any speed (it used to refuse above 47 km/h without a word); steering, gas or brake takes over again. Check: `node test/shot.mjs test/passengers/wheel.js <out>`.

## Cars never under the ground (2026-12-27)
The ground is a thin sheet that only stops things from above. A crushed or fast car could get through and was then thrown up. `rise(e)` in vehicles.js lifts any corner of the crushed shape (`r.hull` in carwreck.js) that is under `G.height` and takes away the speed into the ground. Check: `node test/vehicles/run.mjs clip <out>`.

- Wipers: `state.wipe` is 0 to 3 (off, slow with a rest, normal, fast), P goes round. Speeds in `WIPE`, src/mods/passengers.js.

## Rubber on the road (2026-12-28)
User: no white tyre prints, nothing wrapped round the tyre, marks only on the road and only when a tyre really slides. The white paint prints and the ring in goal.js are gone for wheels (shoes still carry paint). `src/mods/skids.js` lays dark streaks instead.
- `w.rub` (vehicles.js) = how hard a wheel slides, 0 off the asphalt. The first 2.2 m/s sideways do not count, or every quick bend with A and D would leave marks; a slide also has to last `LONG` (.12 s).
- Guests have only the skid of the whole car (`state.live`): the rear wheels mark, the front ones too while braking.
- Checks: `QUERY='?seed=7' node test/shot.mjs test/vehicles/skids.js <out>` (all cars, slow: set `globalThis.CARS_` for some), `skids-bike.js` the same way, `node test/net/skids.mjs`.

## Dead cars by the road

`src/art/hulks.js`: five wrecks baked from the bodies, doors and lids of real cars, so there is no second, boxy car style any more. `LIST` says per wreck what is still on it and how far it stands open, which wheels are left, what lies beside it, how it lies (`pose`, `down`), dents and how far the roof came down. The ones that lie on their side or roof get an underside (`belly`). Colliders are the shell boxes of the same car.
- Placed by `furnish` in world.js (along the slope, with some of the biome's weeds and stones), and by `place_wreck` in places.js when nobody answers the call for a car (`STANDING`: only upright ones).
- Surface: `hulkGLSL` in look.js. The alpha of the vertex colour says how much paint is left; the shader makes flakes, rust, holes and dirt from it.
- About 20,000 triangles each, built in 45-80 ms, one per frame right after the start.
- `finer` cuts long triangles so sheets can bend; its corners are shared until the last line copies them. Bending shared corners twice tears the sheet into spikes.
- Check: `test/vehicles/hulks.js` (all five stop people and cars), pictures with `test/shot.mjs`.

## Windows, mirrors, gear cover, trembling (2026-12-28, notes from a play evening)
- **Window crank**: zone `winder` on every door with a window (art/cars.js). E turns it, `state.down` on the door part, 0 to 1; `windows()` in vehicles.js moves glass and handle. `isDown(m)` in carwreck.js: a wound-down pane neither stops bullets nor breaks. Open windows let the wind in (`G.draught`), so rain and dust get through as with a broken pane.
- **Mirrors by hand**: look at one, hold the left mouse button and move the mouse (mods/mirrors.js, `G.adjust` in player.js). Outside mirrors keep `turn` and `tip` on their part, the inner one `mir` on the car. Works from the seat through the side window.
- **Gear cover**: `gearcover` in `cockpit` (art/cars.js), with a leather bag (`gaiter`) unless the stick is a stub. `follow(ui)` in vehicles.js shears the bag with the stick. Hold E: `state.noCover`, the cover is a thing of its own (`gearCover`) in the hand; with it in the hand near the box E puts it back. Only then the gearbox can be taken out, also by the driver in the seat (`bareBox`).
- **Only junk trembles** (`shaky(e)`: starter car or rust over .2). In all others engine and loose parts sit still.
- **Under a roof** (`G.sheltered` in world.js: the machine, dry rooms, anything solid within 9 m above) the windscreen gets no rain, dust or snow, and dries.
- Checks: `node test/net/windows.mjs` (guest sees crank and mirrors).
- **Caps** (28 December, vehicles.js): fuel, oil and cooling water each have a cap, closed by default. `state.caps[f]` = off; `G.capOff(car, f)`, act `cap`, E opens and closes. Nothing goes in while it is on (cans, pump nozzle, rain). Left open, it spills when the car leans far enough: `runs(car, f, quat)` in litres per second. The rings round the necks are gone; `ui.mouths` holds an unseen disc to aim at. Checks: `test/vehicles/caps.js`, `node test/net/caps.mjs`.
- **Torn cars** (art/chunks.js, mods/slabs.js): `G.slabs.blow(car, from)` cuts the drawing of any car into real, light pieces and is used by every blast near the machine. People walk through them, cars push them, they never hurt anybody. Tidied beyond 420 m or 120 pieces.
- Snow poles are `weak('post', ...)` in world.js, registered after everything else, so the numbers of broken things in old saves stay right.

## Cabin and glass (2026-12-28, second round of notes, Version 79)
- **Holes** (cardata.js `fillers`): `out` is how far the neck stands out of the bodywork along `n`; the finalizer moves `at`, the drain stays. Check: `test/vehicles/holes.js`. With empty hands a tap of E opens a cap, holding E drains (`tap` on an action, player.js). Check: `test/vehicles/capkeys.js`.
- **Glass**: `screen()` in art/cars.js fills the opening of the body: lower edge on the bonnet (`s.top`), upper edge under the roof (`B.roofEdge`, set by `roofSheet`). No `gap` numbers any more. `o.flat`, `o.w` for a window cut in a flat wall (Muckle).
- **Outside mirror**: stands on an arm that belongs to the body (`cockpit`), the part is only the mirror. Mirrors never tremble, however loose they are.
- **Aerial and radio** (`fit(e)` in passengers.js): both places are felt with rays, once per body. The radio stands on top of the dashboard (`stood`), or at `radio` of the car (Grub). A car whose dashboard is not found does not decide for the others (`felt`). Cars of older saves get both moved once (`r.sat`).
- **Belts**: `straps` in passengers.js draws one for every seat; hanging, or over shoulder and lap when `state.buckled[id]`. `FLY` in carwreck.js: speed lost at once above which one without a belt flies. The nose folds and takes part of it, so 5 m/s is a crash at about 30 km/h. The escape car (`escape`) never throws anybody out.
- **Hand at something**: set `G.reach = { s, p, n, key, t: G.time }` every frame and that hand goes to the world point p (crank, mirror, belt).
- **Window**: the pane shrinks from its lower edge, so nothing ever sticks through the door. From inside E anywhere on the door winds it (`wound`); only the crank is outlined (`outline(..., only)` in handview.js).
- Check: `test/vehicles/cabin.js` (all of this with real keys), `node test/net/windows.mjs` (as a guest).
