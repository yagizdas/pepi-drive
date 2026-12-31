# cars: handoff (Version 3, physics pass)
**Files**: mods/vehicles.js (car, engine, hands, first car), src/carwreck.js (crashes, dents, glass, hanging parts, hinges, wheels, being run over), src/lash.js (straps, tape, tow rope), cardata.js, art/cars.js (all eleven bodies have a shell). carwreck and lash are only imported by vehicles.js.
**How a hard crash works (src/softcar.js)**: a car is a rigid body until its shell is about to enter something solid (wall, pole, another car, the ground from above) at more than `START` = 2.3 m/s. Then it is a cage of about 200-500 nodes and 1500-3000 beams until that is over (at most 110 steps).
- `crashStep` (fixed, order 92) runs 8 or 12 small steps ahead of the solver. The solver skips that pair (`G.hooks`, passed to `phys.step`). `back` gives the cabin's motion to the rigid body, `crashAfter` (after) reports the damage, `parting` eases the car out before the solver gets the pair back.
- Beams work like friction: they can only slow down what their ends do to each other, up to their strength. So nothing here can add energy. Above the strength the beam keeps its new length.
- `carwreck.js` bends the meshes by the cage (`bend`, `shift`), shrinks the colliders (`crushed`), and decides what comes off (`report` -> `wreck` -> `crush`): by energy, and by how far the metal carried the part (`GEO`, metres).
- **More or less brittle**: `STIFF` in softcar.js (lower = crumples deeper), `BRITTLE` and `GEO` in carwreck.js (lower = parts leave sooner). Now, middle car into a wall: 20 km/h 10 cm, 40: 57 cm, 60: 1 m, 90: 1.5 m and the engine is out.
- **Traps**: `worldCom()` and `col.translation()` are one step late after `rebase` (use `comOf`). A hanging part stuck in the wall shoots the car away through its hinge, so it shares the car's skip list (`kin`). A car has many colliders but is one obstacle. Always run `rolls` after a change: it looks for NaN in random rollovers.
**Smaller knocks** still go the old way: every outer part has its own collider on the car body (`dress`), rebuilt when slots, dents, hubs or glass change; windscreen and rear window are thin colliders until they are out. `impact` -> energy per kg, 3 steps are one crash (`r.crash`), then `crush()` goes inward from the contact: strain > .17 loose, > .62 hangs, > 1.15 off. Strength: `TOUGH` (J/kg), `BOND` (N).
**Clubs, bullets, thrown things** (user, 30 December 2026: "where I point the crosshair is where I would love the dent to appear", "guns puncture"): `see(from, dir, far)` in src/holes.js finds the first *drawn* metal on a line and where it was before any dent. Colliders are boxes, up to 30 cm away from the metal: never use physics to say where a blow lands on a car. `batter(car, at, dir, { deep, w, en, rip, on, shot })` in carwreck.js is one blow: dents the part (and the body behind it, or the door behind a strip of trim), `en` (joules per kilo, against TOUGH) loosens it through the same `strain` as a crash.
**Guns** (guns.js `shell`, `pierce`): a bullet makes a hole and no dent, at a slant (`SLANT`) it always glances off, bumpers and machines only get a pit, a rifle comes out on the other side unless `inside` finds a machine in the way. Shot from close by tears the sheet open: tenth number of a dent = radius in cm, `tear1` drops the triangles; from far off single small holes. **Clubs** (items.js `aimed`): the crosshair says where, the swing when; only if the crosshair is off the car does the contact count.
**Marks**: `state.scars` on car or part, `[x, y, z mm, normal %, kind, size mm, turn]`, up to 44; add 1 to `scarN` after changing them. `draw` makes one mesh per sheet, in a material that needs no shader of its own (another one meant 0.3 s of standstill at the first shot). A guest draws his own (`guess`) until the host's arrives. Hammer: dents and scratches. Welder in the hand, hold click: all holes within 26 cm, one rod (`weldShut`). Tests: test/vehicles/aim.js (is it where the crosshair is, does all metal answer), marks.js and batter.js (pictures), test/net/batter.mjs.
**State**: part `{ hp, loose 0..1, bust (latch broken), dents, glass, how { slot, sd }, bend [nx, ny, nz, hx, hy, hz, text] }`; car `{ cage (text, 5 mm steps, one character per number, 3 per node), cageN, dents, dentN, glass { windscreen: [0|1|2, u, v] }, hubs { wheelFL: 0 straight .. .9 folded .. 1.5 leaves }, buckled { playerId: 1 }, frame }`. A dent is `[x, y, z cm, dir %, depth mm, reach cm, width cm]`; add 1 to `dentN` after changing dents. Load: `state.lash = 'tape' | 'rope'` or `state.strap = 1`. Rope item: `state.tie = { a: [car, x, y, z], b, len }`.
**rt**: `slots[slot]` bolted, `hung[slot]` hanging on a joint (open doors, bonnets, lids are hinges). `G.wreck = { dangle, ajar, tear, shove, openness, hurtWheel, smashGlass, dent, undent, shift, batter }`, `rt.crumple` = the running crash (not `rt.soft`, that is soft CCD), `G.lash = { lash, unlash, untie, ropes, lashed }`.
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
- Wipers: P (`state.wipe`), passengers.js `wiping()`. The film of dirt is the windscreen's own geometry with one shader for dust, rain and mud (`src/art/screenfilm.js`, user, 31 December 2026: the old one looked unrealistic). Two blades turn together towards the driver's side and bend with the glass; `fans()` says where they sit and how far they reach, `film.dirt` is the dirt per angle of the blade, `film.rest` what lies outside their arcs and stays until rain or a dry-off. It costs no more than the old one (about 5 ms a picture at 2133 x 1200 either way). Dust gathers at .07 a second in a storm (was .17). Check: test/passengers/wipers.js.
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
- **Gear cover**: `gearcover` in `cockpit` (art/cars.js), with a leather bag (`gaiter`) unless the stick is a stub. `follow(ui)` in vehicles.js shears the bag with the stick. Hold E: `state.noCover`, the cover is a thing of its own (`gearCover`) in the hand; with it in the hand near the box E puts it back. Only then the gearbox can be taken out, also by the driver in the seat (`bareBox`). `COVERS` keeps a clone, never the car's own cover: that one is hidden when it is off or the gearbox is missing, and every loose cover of that body was then hidden too. Check: test/vehicles/gearcover.js.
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
- **Belts** (`src/mods/belts.js`, 29 December; user: "airplane like, on the chair itself", no animation): a lap belt belongs to the seat, also to every welded chair. Open halves on the cushion, or shut over the lap when `state.buckled[id]`. `G.belts.has(car, p)`: no seat, no belt. Somebody with a belt on is not thrown off a welded chair. Check: `test/vehicles/belts.js`. `FLY` in carwreck.js: speed lost at once above which one without a belt flies. The nose folds and takes part of it, so 5 m/s is a crash at about 30 km/h. The escape car (`escape`) never throws anybody out.
- **Hand at something**: set `G.reach = { s, p, n, key, t: G.time }` every frame and that hand goes to the world point p (crank, mirror, belt).
- **Window**: the pane shrinks from its lower edge, so nothing ever sticks through the door. From inside E anywhere on the door winds it (`wound`); only the crank is outlined (`outline(..., only)` in handview.js).
- Check: `test/vehicles/cabin.js` (all of this with real keys), `node test/net/windows.mjs` (as a guest).

## Building on a car (2026-12-28)
User: "add more play area for car-building", "more engine or radiator etc variants".
- **Welding** (`src/mods/rig.js`, `G.rig`): a part in the hands, a welder in a pocket, looking at bodywork, E. Mounted on the car, on a lid, door or bumper, or on something already welded: slot `weld:<id>`, `state.wl = { n, h, flat, b, w, q }` (which way the car is, in the thing's own axes; half its depth that way; `b w q` is the weld). What it does comes from its kind and is read once per change into `rt.rig` by `of(car)`: seat (any furniture with `seats`), lamp, radiator, exhaust, gas bottle (Shift at the wheel), `air` (wing, and loose panels that were turned with R), solar panel, wind generator. At most `MAX` = 16.
- **Not welded any more**: cans and batteries (user, 29 December: "adding battery power/gas/oil etc by welding a container or battery doesnt make much sense"). What old trips have stays on as weight.
- **The welder** (`src/mods/welding.js`, `G.welding`; user: "welding shouldn't be infinitely done", "a welding minigame", "generous"): item `welder`, `state.left` 10, one less per finished weld (`use(p)` on the host), gone at 0. The rods on the bottle are the counter. Always on the tool wall of the car parts shop, sometimes in garages. `begin()` puts the thing where it will be, finds the seam (the outline of its foot on the side that faces you, laid on the metal; for scrap the upper edge of the plate) and brings the eyes close. Mouse = flame, left button burns, about four seconds for a long seam. Standing still for a second burns through. E stops; from half a seam on it holds. No meters. `q` (0 to 1) moves the limits in `on('impact')` and `on('crash')` of rig.js, .8 for whatever has none. The seam is stored and drawn by `seam()`.
- Tests that weld without a welder set `G.rig.auto = true` on the host. Checks: `test/vehicles/welder.js` (real mouse; `window.ONLY = 'parts' | 'rules'`), `node test/net/welder.mjs`.
- **Steering wheels** (`src/mods/helm.js`, `G.helm`; user: "remove and interchange steering wheels", "without a steering wheel we can run and go with the car, but we cant turn it"): `car.state.helm`, not there = its own, 0 = none, `{ k, b }` = another one. Hold the left button on it to take it off (E is the starter key), E puts one on or swaps. `steering()` in art/cars.js draws them all. `feel()` = how quick and how far, against the wheel the car was built with. The driver only while standing, others at any time. A wrench clamps on a bare column and falls off in a crash. One in five old cars lacks its wheel. Not a slot with a part of its own: old trips would have had none. Checks: `test/vehicles/helm.js` (`window.PART = 'cars' | 'drive'`), `node test/net/welder.mjs`.
- **Developer menu, "Goes on the car"**: the list and its descriptions are the table `ATTACH` in `src/mods/dev.js`. A new part, or a changed number in cardata.js, needs its line there too.
- **Which way up**: `against()`. Lamps and seats look forwards and stand upright, flat things and wheels lie on the metal, an exhaust stands up on a bonnet, a gas bottle points backwards. Turned with R: stays as held, in steps of 15 degrees.
- **Hooks**: `weigh` (also what sits on a part), `dress` (a box collider each, key `weld:<id>`), `carStep` (`G.rig.push`), `lampsFrame` (lamps that look forwards make the headlights stronger; one more pooled light in rig.js for all others: never add lights later), passengers.js (`zone` `weld:<id>`, `HOST.weldseat`, rider `turn`), net.js (which way the friend faces).
- **Coming off**: a hit on the thing itself over 1.6 m/s of the car's speed, or by chance in a crash over 7 m/s. An open or torn off lid takes its things along and they do nothing meanwhile.
- **On the engine**: `TUNE` in cardata.js, slot `tune:top` or `tune:side` on the engine itself, so it leaves with the engine. `boostNow` in vehicles.js. Not on electric, steam and turbine engines; carburettors not on diesels. Also on an engine that lies on the ground. `bolt()` finds the place by casting rays at the engine's model (one result per engine and add-on); a model's child `hat` (air filter) is hidden while something sits on top.
- **Other kinds** of radiator, alternator, exhaust: `PARTS` in cardata.js, `def.variant`. Tests by slot or tag (`is(e, 'radiator')`), never by `e.kind === 'radiator'`.
- **Steam engine**: burns nearly everything, needs no battery, drinks water from the radiator (`E.steam`). **Turbine**: answers late (`E.lag`).
- **Old cars by the road** beyond 1 km: more than one in four carries one to three such things (`deck`, called at the end of `leave` in places.js).
- Models: `src/art/extras.js`. Checks: `test/vehicles/rig.js`, `test/vehicles/tuning.js`, `test/vehicles/bolts.js` (all `QUERY='?seed=7' node test/shot.mjs ... <out>`), `node test/net/rig.mjs`, `node test/vehicles/keep.mjs` (field `built`).

## Springs, trailers, guns on cars (2026-12-28, second part)
User: "totally amazing ideas please do them".
- **Springs** (`SPRINGS` in cardata.js, `src/mods/under.js`, `G.under`): a pair in the hands, E held at a wheel, slot `axle:<F|M|B>`; what sat there falls out. `springs(e)` in vehicles.js asks `G.under.kit`. Rams: R at the wheel, `state.hyd`. Stilts at more than .36 lift tip most cars over. Check: `test/vehicles/springs.js`.
- **Trailers** (`TRAILERS` in cardata.js, `src/mods/tow.js`, `G.tow`): kind `trailer`, the definition of `car` without its tag, so nothing that looks for a car takes one. The tables live in `CARS` as non-enumerable properties: looking up works, listing leaves them out. One seat nobody can reach (`PHANTOM`) keeps "seat 0 drives" out of the way of people who sit on the bed.
- **Coupling**: `state.tow` = id of what pulls. The host makes one spherical joint between the ball (`ballOf`) and the eye (`towAt`), nothing else. More than 2.5 m apart = the car was put somewhere, the trailer goes along; .35 m for .25 s = torn off; a crash over 9 m/s may tear it off. `towAt`, not `C.tow`: a car with a **drawbar** (`TOWS`) on its nose (slot `drawbar`) can be pulled as well, its front wheels then follow the pull. Whoever is pulled gets `G.tow.driver` as driver (brakes with the car in front), unless somebody sits at its wheel. Chains work.
- **By the road**: `G.tow.leave`, called at the end of `leave` in places.js; about one old car in five, some hooked, some without a wheel. Dev menu: Cars.
- **Gunner seat** (`RIGS.gunseat`, `src/mods/gunseat.js`, `G.gunseat`): welded like any seat, also usable on the ground. A gun hangs in slot `gun`. `G.gunseat.of(p)` is the gun under somebody's hands, held or mounted: guns.js, gunview.js, handview.js and tell.js ask that instead of `p.held`. `pose` turns `swivel` and `arms` with `p.dir` on every computer. Something in the hands always goes first.
- **Guns welded to the bodywork**: point where they were put (forwards by default), G at the wheel fires all of them (`volley`), bullets from the driver's satchel. `G.guns.bolted` shoots from the muzzle with a stand-in for the player; compare players by `id` there, never by object.
- `lax(e)`: a third of the kick on a mount; `heavy` (machine gun `beltgun`, from about 10 km) in bare hands four times the spread.
- `const c = p.seat?.i === 0 && get(...)` gives `false`, and `false?.def.parts` throws: use `? :` with null.
- Checks: `test/vehicles/trailer.js` (`&part=look | hook | drive | bar | find`), `test/vehicles/gunseat.js` (`&part=seat | bolted | heavy`), `node test/vehicles/keep-build.mjs` (saved and opened again), `node test/net/build.mjs` (two players).

## Rocket, truck, rolling toilet (2026-12-29)
- **Rocket** (mods/rocket.js, art/rocket.js): mounted like a welded part, `def.burn` in place of `def.jet`. `fit(body)` says where: behind anything with a bed or higher than 1.8 m, under the small ones, which then stand on longer legs (`G.rocket.under` in `springs()`). It pushes through the centre of weight. Its fuel is its own and is never filled up. Made anew for every car it goes on (`state.c`).
- **Drover**: the big truck, from km 9, six wheels (`wheelHaul`), bed for cargo, loads are tied as in the pick-up.
- **Rolling toilet** (mods/throne.js): kind `throne`, `def.ride`, its own four rays like the motorbike; runs on droppings; no belt, throws its rider when it tips.
- Checks: `node test/net/rocket.mjs` (two players). Tests in test/net now stay in the browser: an invite link is otherwise handed to the program (src/toapp.js) and the page never gets ready.

## Longfellow (2026-12-29)
- `CARS.limo`, `from: 1e9`: never dealt, only from the show pit (stops.md). `armour: .22` scales blows in softcar.js and carwreck.js and nothing shows it. `missile: true` gives its bomb button another job (`G.limo.hint` / `fire`, asked by mods/sos.js); inside the big machine the button stays what it is.
- `seam`: where it is sawn. `longhalf` (mods/limo.js) takes the car's place and draws it from CARS plus the list of parts, cut by `cut()` in art/limo.js. All of it runs off `state.t`; the host only does the hit, through `sos` with `m: 'end'` (`free` when there was nothing in reach).
- Times written with toFixed can lie a hair ahead of G.time: never treat "a little below zero" as broken.
- `lacquer`, `BRIGHT`, `polish` in art/cars.js: paint and chrome without the rust photo, for `LOOK.clean`.

## Bodies from Blender (2026-12-31)
- All cars wear bodies, doors, lids, bumpers, seats, lamps and mirrors from `src/art/bodies/<id>.json`, written by `tools/forge/make/car_<id>.py` (see "Cars" in tools/forge/README.md). `src/art/bodies.js` reads them, `GEAR` in cars.js is what is still drawn in code. Take a file away and the old drawing comes back.
- Numbers for collisions, seats, wheels, fillers and engine did not change. `car_wattle.py` and `car_limo.py` borrow helpers from `car_nettle.py`.
- A pane without its own coordinates gets them from its place (`geometry` in bodies.js): the wipers and the dirt on the windscreen need them.
- About twice the triangles of before, same time to draw (six cars in view: 12.7 against 12.5 ms).
- A part of another car keeps the way it opens from the car it hangs on (`state.cut`).
- Insides differ by car: dashboard `style`, `INSIDE` (door linings), seat `style` in car.py. `CLASH=1` before the bake prints what runs into what (seats, doors, wheel, bonnet); a seat rail in the floor is meant.

### Second round (2026-12-31)
- Every car, both trailers and the rocket engine have models of their own design. Helpers are shared: `oldies.py` (mallow, pip, tippet, grub, rocket), `car_nettle.py` (wattle, limo, tusker), `car_muckle.py` (drover, pantry, choir). Change one of these and bake all that borrow from it.
- The radio sits in a slot: `radio_slot()` in car.py leaves a hole and writes its place as `a.radio` in the json; `anchor(body, 'radio')` reads it, and `furnish` in mods/passengers.js moves the radios of old saves there.
- Still drawn in code (`GEAR`, cars.js): dials, steering wheel, pedals, the hood over the gearbox (three kinds: carpet and leather, plastic, bolted sheet) and engine parts. The lamp under the roof is `domeLamp` in vehicles.js.
- `CLASH=1` also prints `flicker` (two faces in one plane) and `loose` (a piece that touches nothing). Seat rails in the floor are meant.

## The Weevil and its turret (2026-12-31)
- `weevil` in cardata.js: `shut` (nobody leans out, is thrown out or gets hit inside; parts hold 2.4 times as much), `turret` (where the ring is: a slot of that name), `gunner` (seat number and where its eyes go once the turret is on). `without` keeps mirror and turret off a new one.
- `turret` is a part (`TURRETS`) and works like the gunner's seat: `holds()` in mods/gunseat.js. The host gives every new one a `heavygun` once (`state.armed`), and that gun never comes off.
- Meshes named `cover` in the body lie over the ring and go away while a turret is on.
- Neither is in the shops or in LEFT of places.js: the car stands in the yard `dugout`, the turret lies in `warfield` (see stops.md).

## Reports of 31 December 2026
- **A heavy car on a light one**: `bear` in carwreck.js adds up what lies and rolls on the roof, `sink` in softcar.js presses the roof down to the belt line when that is more than it carries (`BEAR`, `HARD`). Wheels on another car are springs that build up slowly and press on that car too; they used to be thrown up.
- **Poles, trees, cacti**: once felled they lie there for people, not for cars (`pin` in giveway.js); a car climbed them like a ramp. `BREAKS.flask` in world.js is the cactus. The Foreman got `armour`.
- **Doors of another car** (user: "only attached"): `doorAt` in vehicles.js puts them on hinge and sill in their own size, mirrored on the other side, and `drive` in carwreck.js turns their swing round. Their collider is as big as the gap while they are on, or a tall one hits the ground and tears off. Bonnets, lids and bumpers are still made to fit.
- **Pushing**: `SHOVE`, `STROLL`. Anything held for longer takes two thirds of what is written (`brisk` in player.js). One press does one thing: `spent(key)`, or the end of bolting something on already pushes the car away.
- **On its roof or side** the engine dies (`rt.tip`, reason `upside`) and the wheels run down.
- **Big and small wheels on one axle** (user: the car should "bend over"): each side has its own height in `roomFor`, the small one stays at its hub and the car leans, up to `LEAN`; above that the big one stands beside the arch.
- Tests: `QUERY='?seed=7' node test/vehicles/run.mjs press|swap|roof|gas|odd <outdir>`, and `posts` with seed 666505365.

## The first look into a mirror (31 December 2026)
One's own body is only drawn in mirrors. Its surfaces were made at that moment and stopped the game for seconds. `prepare` in mods/mirrors.js now builds the figure early and has its shaders made on the side; until they are ready it is missing in the mirror (`dressed`).

## What a wheel is fixed to

- `src/art/running.js`: brakes, hubs, arms, stiff axles, springs, dampers, steering rods. Pieces from `tools/forge/make/running.py`, cut to the measure of each car and joined to one skinned mesh a car (one draw call, 3000 to 6500 triangles). Named `hubs`, hidden beyond 50 m, no raycasts, no shadow.
- `RUN` says what is under which car, a new car may bring `run` in cardata.js, otherwise era and axles decide. `SEAT` is where the hub goes into a wheel; wheels drawn by `wheel()` get theirs alone.
- The bodies no longer have axles, drums or springs baked in: do not add them again, they would not move. `ALL=1` bakes (without `unseen()`) are for shaping only, they leave hidden triangles in.

## The Sixteen (2026-12-31)

- Body `tools/forge/make/car_sixteen.py`, engine, wheel and pipe `sixteen_parts.py`. Never sold (`from: 1e9`); it stands only in the yard `lockup` (last in `PACE.yards`, about one in 70 km) and keeps its own parts there (`c.fast` in places.js).
- Fields only it has so far: `fast` (m/s where the air gets thick, others 47.5), `down` (down force), `swift` on a wheel (rolls easily at speed), `wet` in LOOK (clear coat; its shader is made ready at the start by a speck in ready.js, or the car stands there without panels at first).
- Measured on seed 7 from km 40.96: 0 to 100 in 2.7 s, 0 to 200 in 7.8 s, holds about 370 km/h with all wheels down, 356 to 0 in 353 m. Things on the road are the danger, not the ground.
- Radiator, battery and the cap for the water are at the back beside the engine (PROTO 35); the nose is a boot (`nose_boot`), it holds things like any boot does (T); `tub` is the height of its floor. `lead` (x and height of a battery lead that cannot run under the floor) is still understood by cars.js, no car needs it now.
- Wheels at speed (vehicles.js, "a kerb or a deep hole"): at 100 m/s one step is 1.7 m of road, so an ordinary slope came up as fast as a kerb and tore the rims off. From 45 m/s on part of the rise is forgiven, and a landing counts with the speed the car came down with. Gaps in the road and things on it still cost wheels.
- The start screen sets the car down by its lowest points at the four corners (`settle` in lobby.js), not by boxes: the box of a wheel that has turned is bigger than the wheel.

## The Gulper, a show truck (2026-12-31)
- `gulper` in cardata.js, engine `engineBrute`, wheel `wheelGiant`. All three `from: 1e9`: not in the shops, not in LEFT, never a first car. It stands in the yard `crushring` (stops.md) and in the developer menu.
- New fields of a car: `over` (it stands high above its wheels: spring kits of mods/under.js are drawn longer), `out` (how far from the middle one gets out), and boxes in `extra` with `walk: 1` (steps: only people feel them, `walkers` in carwreck.js).
- Its axles, springs and rods are its own (`art/legs.js`, parts `axle coil ram rod link shaft` in the body file). `running()` hands over to it when the body has a part `axle`: never both.
- `com` is lower than it looks. With the real height (.92) it fell over at 75 km/h with full lock; now it stays up at 110.
- Wheels wider than .5 have a wide collider, and `inWay` also looks beside them.
- `tools/forge/thin.py`: `thin({ part: most triangles })` lays corners onto their neighbours, what shows least first, and keeps normals and colours. The truck went from 110,000 triangles (body, seats, doors, axles) to 69,000, partly by simpler springs, without a change one sees. Call it after `unseen()` (see `light` in car_gulper.py); it works for every other car as well.
- `test/vehicles/gulper.js`: start, 60, 100, top, brakes, litres. `globalThis.BODY = ['drover']` for others.

## Cars side by side and the picture rate

- A car is some two hundred separate pieces, each drawn twice (picture and shadow). Three cars were about 1400 calls and took half the picture rate; how many triangles they had made hardly any difference. `src/mods/joined.js` keeps a joined copy of every car: one mesh a surface, one for the shadow, one matrix a piece (as in `art/running.js`).
- The pieces stay where they are and everything works on them; they are hidden by `layers.mask` only while a picture is drawn. Doors, wheels, needles and lids just move. A piece with another shape, material or parent is drawn by itself again (at once in a crash, otherwise within 8 pictures) and a new copy is made once the car has been left alone for a moment. An untouched car is never made again.
- What stays by itself: painted sheets (each has its own mask from `work.js`; their shadow is joined), glass, lamps that glow, belts and hubs with bones, anything with `renderOrder`, `onBeforeRender` or several materials. **For a new part: use the materials in `MAT` or `things.js`, then it is joined without doing anything.** A material of its own is one more call a car.
- Changing positions or colours in place needs `needsUpdate`, or the copy does not notice. A material that shines or changes colour is followed if it is the only one of its look, otherwise its pieces are drawn singly.
- `specks()` shows every kind of surface once behind the loading screen, in the number formats of the copies. A new kind of surface belongs in that list, or the first car that has it stops the picture for 100 ms and more.
- Building is cut into steps, `STEP` ms a picture. Memory on the graphics chip: about 11 MB a car, up to 28 MB when it is dented all over (`ready` in carwreck.js cuts its sheets up finer), freed when the car goes or is far away (`FAR`).
- To compare: `PEPI.G.joined.on = false` draws every piece by itself; `G.joined.of(car)`, `.made`, `.worst` for tests.

## Mud, head height, mirrors, floating wrecks (1 January 2027)

- **Wheels** have `state.mud` in tenths (`roll()` in work.js, once a second on the host): brown after a few hundred metres on wet dirt, clean on a wet road, in water, in the car wash. The picture is a copy of the wheel's material per tenth (`cake()`), shared by all wheels that look the same. **Body**: mud starts behind the wheels (`axles()`, `spray()`; the same sum is in the shader and in `bake()`, change both). **Windscreen**: `state.screen.m` is how much of the film is mud, splats lie between the drops. The car wash now really takes off dirt and mud (`washed`). Test: world/mud.js.
- **Head height**: arrow up and down in a car, remembered per body on this computer (`headUp` in player.js). A good start for a body: `head` in cardata.js.
- **Inner mirror**: it was aimed 60 cm above the eye, so no angle was right. It follows the head height now, turns further, and leaves out the bomb button that hangs in front of it.
- **Engine in the back** (pip, shiv): battery, radiator and caps are there too. `batteryTurned` turns battery and tray.
- **Wrecks that hung in the air**: while a body crumples the solver leaves out what it hit, the road too. The road came back only when nothing overlapped any more, up to four seconds later; until then `rise()` held the car up and took its speed. Now the road is back after five steps (`parting()` in softcar.js). Test: vehicles/afloat.js.
