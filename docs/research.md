# PEPI: Drive - genre research

Scope: why the "scavenge, fix, drive, panic" road trip genre is fun, and what we build instead of copying it.
Other games' vehicles, items, characters and places are described generically on purpose. Do not reintroduce their names.

**Evidence tags**
- [DEV] developer store page or official update log. [WIKI] community or official wiki. [PLAYER] forum post or player guide. [press] article or review. [review digest] automated summary of Steam reviews.
- [EXCERPT] seen only in a search-result excerpt, page not opened. [OURS] our interpretation or design. [?] could not confirm.
- Pages were read through a summarising fetch tool. Re-check a number at its source before quoting it publicly.
- Not readable: the main fan wiki for The Long Drive (HTTP 402), Reddit (blocked), several Steam guides (rate limited).

Short names: TLD = The Long Drive, DBH = Drive Beyond Horizons, PD = Pacific Drive, MSC = My Summer Car, RVTY = RV There Yet?, BD = Backseat Drivers, LDN = Long Drive North.

## 0. Reception snapshot (English Steam reviews, Dec 2026)
- TLD 88% of 26,284, but only 78% of the last 294. RVTY 89% of 33,243. [DEV store pages]
- DBH 76% of 7,442. BD 78% of 710. LDN 40% of 283. [DEV store pages]
- Reading: the two best-rated games here are openly janky but have the strongest physical toys. Jank alone does not sink a game. [OURS]

## 1. Core loop, minute to minute
- Start in a house with a garage, a random worn car, and basic supplies. Fill fluids, fit missing parts, leave. [PLAYER]
- One player's summary: almost the whole game is getting the car running. Driving is the reward for that work. [PLAYER]
- Loop: drive -> spot a building on the horizon -> decide whether to stop -> loot by hand -> sniff and sort liquids -> swap or clean parts -> repack -> drive. [PLAYER/OURS]
- What runs out: fuel, oil, coolant, food, water, tyre and radiator condition, daylight. [PLAYER]
- Main road is about 5,000 km, a full tank is advertised as about 500 km. [DEV] At 100 km/h the road takes about 50 hours. [PLAYER]
- Measured economy: small moped 2.7 L/100 km; a frugal car driver got about 50 km from 3 L (6 L/100 km). [PLAYER]
- Building spacing: no official figure. [?] One player passes 3-4 stops on 1 L. At 6 L/100 km that implies one stop per 4-6 km. [OURS, weak]
- Loot fuel is small: ground cans 0.2-0.9 L, rooftop cans 2+ L, crates in bunkers 10+ L, starting can 2 L. [PLAYER]
- Wrecked ships are the jackpot: many barrels, contents unknown until checked. [PLAYER]
- Pumps at stations are dead or nearly empty, so "station" promises more than it gives. Good tension trick. [PLAYER]
- Any container may hold any liquid (beer bottles, engines, buckets). Checking everything is the slot machine. [PLAYER]
- The developer tuned scarcity directly: a 2019 hotfix cut fuel by about 50% (the log does not say how, probably found fuel); fuel and oil burn went up 50% in 2022. [DEV]
- Diesel is reported as much rarer than petrol, so picking a diesel vehicle is a commitment. [PLAYER]
- Several players say they never truly ran dry. The fear is stronger than the actual failure rate. [PLAYER]
- Lesson: tune for "nearly out" often and "actually out" rarely, and make "out" playable (coast, push, walk with a can). [OURS]

### Starting tuning proposal [OURS]
- Stop spacing 1.2-2.5 km (about 55-110 s at 80 km/h). Every fifth gap is a "long gap" of 4-6 km, signposted.
- Full tank = 5 normal gaps. Player normally drives with 25-50% of a tank.
- Chance a stop has any useful fuel 60%, the right fuel 35%, a jackpot 5%. Pity rule: after 2 dry stops the third has some.
- A stop should be loot-able in 90-180 s. Beyond that it becomes chores.

## 2. Vehicle systems
### Parts and mounting
- In TLD nearly everything detaches: engine, radiator, wheels, doors, seats, mirrors, bumpers, some fuel tanks. [DEV/PLAYER]
- Parts are carried in front of the camera, rotated with the mouse, and snap to a matching slot when aligned. [PLAYER/WIKI]
- Every part adds weight to the vehicle, and player body weight is simulated too. [DEV]
- Stripping bumpers, trim and radio is a real tuning tactic for weak engines. [PLAYER]
- Mirrors and lamps can be stuck almost anywhere. Players use this for self-expression more than for function. [DEV/PLAYER]
- Alignment pain: a wheel can refuse to mount unless held flush, which reads as a bug. [PLAYER] Use generous snapping and a ghost preview. [OURS]
- DBH lists 14 separate reasons a car will not go: no engine, battery, seat, ignition, shifter, wheels, pedals, radiator, and so on. [WIKI]
- Its funniest ones still let you drive: no steering wheel = straight line only; no brake pedal = cannot stop; no clutch = grinding. [WIKI]
- Lesson: a missing part should change the drive, not block it. Only engine, power and fuel should be hard stops. [OURS]
### Fluids
- Three circuits: fuel tank, engine oil, coolant. Air-cooled engines skip coolant. Two-stroke engines skip the oil sump. [PLAYER]
- Two-stroke mix: about 97% petrol to 3% oil; guides accept 3-10% oil. The moped is listed at 5%. [PLAYER]
- Tank sizes from one player guide (some of its text is muddled): moped 4.2 L, small cars 24-40 L, family car 50 L, big coupe 76 L, truck 150 L, bus 280 L. [PLAYER]
- Same guide: oil 4-5 L for cars, 10 L for truck and bus. Coolant 5 L for cars, 10 L truck and bus, 20 L big coupe. [PLAYER]
- DBH engines: oil 3-10 L, engine weight 90-480 kg, top speed 105-212 depending on engine. [WIKI]
- Wrong or mixed fuel: reduces power, or the engine will not start when the share is too high. [PLAYER/WIKI]
- Small contamination is tolerated in both games. [PLAYER/WIKI] That tolerance is what makes experimenting feel safe. [OURS]
- Coolant is permissive: water, alcohol, blood and urine all reportedly work. [EXCERPT]
- Blood in the fuel tank up to about 20% turns the exhaust red. A pure joke with a visible result. [EXCERPT]
- Some players also claim that alcohol improves mileage; others call it useless. [EXCERPT, ?]
- A worn radiator cools worse and loses coolant faster. In TLD you replace it rather than clean it. [PLAYER]
- Measuring: hover the filler to see type and level; dash gauge when powered. [PLAYER] A real dipstick gesture was not found. [?]
- Draining: gravity siphon hose (receiver must sit lower than the filler), or unscrew the cap and tip the part or the whole vehicle. [PLAYER]
- One player took the wheels off one side of a bus and pushed it over just to pour water out of the tank. Best story in the sources. [PLAYER]
- The siphon hose is rare and easy to miss, yet it is the fix for the most common beginner mistake. Always provide one. [PLAYER/OURS]
### Battery and lights
- In TLD battery charge is reportedly not simulated: it is always full. [PLAYER, excerpt]
- PD does simulate it, with charge states that can trigger car misbehaviour. [WIKI]
- So a real "lights versus starting the engine" trade-off is open ground for us. [OURS]
### Engine swaps and wheels
- Engine swapping between vehicles arrived one month after TLD's launch and stays a headline attraction. [DEV]
- In DBH a petrol engine makes a diesel truck run on petrol: fuel type follows the engine, not the body. Clear and teachable. [WIKI]
- The trap there is fitting the heaviest engine without having the oil to fill it. [EXCERPT]
- Bigger wheels raise top speed but raise the centre of gravity, so the car becomes unstable. [PLAYER, excerpt]
- A tall truck reportedly rolls in corners above about 80 km/h until it gets smaller wheels. [EXCERPT]
- Different wheels left and right cause bumping and pulling. Players do it anyway for the look. [EXCERPT]
### Paint, rust, washing, polishing
- Five condition stages from rusted to pristine. [PLAYER]
- Order matters: wire brush for rust, then sponge or spray for dirt and shine, then paint. [PLAYER]
- Brush and sponge last about 4 uses each; polish spray needs about 4 sprays per stage. [EXCERPT]
- Tyre condition changes grip; radiator condition changes cooling; body rust is mostly cosmetic. [PLAYER]
- DBH lets players mix custom paint from red, green and blue cartridges, and rewards full restorations. [WIKI]
- Warning: DBH players complain that rust returns too fast and cleaning becomes a chore. [PLAYER]
- Lesson: scrubbing is lovely when voluntary and visible, hated when it is a tax. [OURS]

## 3. Needs and body functions
- TLD: health, hunger, thirst, plus separate bladder and digestion bars. [PLAYER]
- Clever coupling: a full bladder blocks drinking, and a full gut blocks eating. You must go before you can recover. [PLAYER]
- Peeing and pooping are manual actions on dedicated keys, along with burping and farting. [PLAYER]
- Waste is a real substance: urine counts as water in a tank or radiator, poop is an object that others can see. [PLAYER/DEV]
- Eating poop fills the stomach but costs health and adds thirst. One player ran a long pseudo-scientific study of this. [PLAYER]
- Same player: urine keeps the properties of what you drank, so a bucket of alcohol becomes a closed life-support loop. [PLAYER]
- DBH: thirst empties in about 35 minutes; each food or drink restores about 40%. [WIKI]
- DBH: drunkenness gives blurred vision and random steering. Seat belt stops you flying through the windscreen. [WIKI]
- DBH: the engine will run on urine from a drunk player, slowly. TLD players report the same trick. [WIKI/EXCERPT]
- MSC timers (real time to red): thirst 40 min, hunger 53 min, fatigue about 77 min, bladder about 5 h. [PLAYER guide]
- MSC: exhaustion causes blackouts at the wheel; you shake the mouse to wake up. Excellent, cheap, physical. [PLAYER guide]
- MSC: stress falls by swearing, smoking, speeding, winning. Needs are fixed by fun actions, not only by food. [PLAYER guide]
- Sleep in TLD reportedly skips the night. [EXCERPT] Body temperature as an active need: not confirmed. [?]
- Lesson: needs work when they collide with driving (must pee at 120 km/h), and bore when they are only a timer. [OURS]

## 4. Enemies, hazards, weapons, night, weather
- TLD outdoors enemy: a small hopping animal that charges you or the car. It once killed in one hit; a 2022 update removed that. [DEV/PLAYER]
- It can flip or launch the car, passes through doors, and dies if it hits something hard. [PLAYER]
- TLD indoors enemy: slow figures inside buildings who mostly attack on touch by grabbing. They make looting tense. [PLAYER]
- A peaceful mode was added in May 2020 and is the standard advice to frustrated players. [DEV/PLAYER]
- Melee is favoured; the weakest gun needs a headshot, a blade kills in one swing. [EXCERPT]
- DBH zombies: criticised as weak and rare (11% of weighted weakness mentions). They die in about three punches, which makes guns pointless. [review digest/PLAYER]
- Players did like that zombies can damage the car rather than only chasing the player. [PLAYER]
- Landmines in DBH: disliked, because they end a run with little warning (8%). [review digest]
- Exact spawn rates and enemy health: not published in anything we could read. [?]
- Sandstorm in TLD: a visible cloud you drive through; it blocks sight and throws loose items around, otherwise harmless. [EXCERPT]
- Weather added over time: blending biomes, winter areas, cloud shadows, a storm wall, snow walls. [DEV]
- LDN has a recurring storm that you must avoid. [DEV]
- Night in TLD: pole lamps mark the road, strange sounds, most players sleep through it. [EXCERPT] Missed opportunity for us. [OURS]
- PD puts pressure on through a zone that becomes unstable, plus hazards that act on car systems rather than on the player. [review excerpts]

## 5. Loved bugs and how to build them on purpose
Shared rule [OURS]: a launch is funny when the player caused it, saw it coming one second too late, and can recover in under a minute.
It is infuriating when it happens on load, destroys the save, or has no visible cause. DBH players list "vehicle randomly flies away" as a weakness (8%).
The "why" notes below are our reading. The bugs are sourced, the psychology is not. [OURS]

- **Pebble corkscrew.** A tiny bump sends the car spinning until it falls apart. [press]
  - Why: huge effect from a tiny cause. Ours: marked ramp rocks and ruts, roll torque with a cap, parts shed one at a time in slow order.
- **Animal launches the car.** Something knee-high flips a ton of steel. [PLAYER]
  - Why: status reversal. Ours: one squat scrap creature that lowers its head, squeals, then headbutts. Dodge, or bait it into zombies.
- **Loose cargo turns into an engine.** Items bouncing in the cabin push the car into the air. [PLAYER]
  - Why: greed punished by greed. Ours: cabin clutter transfers a small capped impulse; the car starts to hop when overfilled.
- **Fitting a part throws everyone.** Installing a rear seat sent car and player airborne. [PLAYER]
  - Why: calm chore, sudden violence. Ours: forced fits. Hammer a wrong part in and it holds, but creaks, then pops out at speed.
- **Barrels launch from the trailer.** [PLAYER]
  - Why: chain reaction. Ours: gas-filled barrels that hiss when dented, then jet off along their axis. Rideable.
- **Trailer lands on its back or whips the car.** Players swerve to right it. [PLAYER]
  - Why: the tail wags the dog. Ours: real hitch joint, sway grows with speed and rear-heavy loads, emergency hitch release lever.
- **Flying by holding a bike and jumping.** [PLAYER]
  - Why: outsmarting the world. Ours: legal cheats, such as umbrella plus tailwind, or a leaking gas bottle strapped to a chair.
- **Flying toilet machine.** Two props combined became an aircraft. [PLAYER, possibly patched]
  - Why: players love discovering a machine. Ours: thrusters are just props (extinguisher, gas bottle, leaf blower), attachable to anything.
- **Clipping through floors and doors.** [PLAYER]
  - Why: rarely funny, usually lost loot. Ours: do not imitate. Rust holes in the floor are the honest version: visible, patchable with a sign.
- **Pause or lag acts like hitting a wall.** [PLAYER]
  - Why: not funny. Ours: do not imitate. Clamp the physics step and freeze cleanly.
- **Basket contents fly out on bumps.** Players then ask for a lock setting. [PLAYER]
  - Why: slapstick once, tedium after the third time. Ours: straps as a visible in-world choice, not a menu option.
- **Killed by your own door.** One player drove about 1,600 miles in 3.4 hours and died opening the car door. [press]
  - Why: epic trip, stupid end. Ours: doors swing with real force, hit zombies, and knock you over rather than kill you.
- **Extra wheels in silly places.** [press]
  - Why: pointless, yet it works. Ours: any hub accepts any round object, and spare wheels on the roof act when upside down.
- **Items keep moving when thrown from a moving car.** [OURS, ?]
  - Ours: honest inherited velocity, so a bottle thrown forward at 100 km/h is a weapon.
- **Runaway car.** Vehicles roll off without the handbrake, also in towing advice. [WIKI]
  - Why: you did it to yourself. Ours: slopes at some stops and a physical handbrake. Chasing your own car is a mini-event.
- **Parts drop off in a roll.** Praised by name in an RVTY review. [press]
  - Why: damage you can read and pick up. Ours: every part has a break threshold and stays in the world to be collected.

## 6. Complaints to design against
- Performance and bugs dominate everywhere: 96% of weighted weaknesses in DBH, 99% in Jalopy. [review digest]
- Save bloat in TLD: one save hit 360 MB, over 10 minutes to load, about 30 s freeze per autosave. [EXCERPT]
  - Ours: store a seed plus changes only, forget anything 3 km behind unless marked, cap loose bodies, put them to sleep.
- World repetition: DBH 62%, Jalopy 94% (short and repetitive), also raised for Under the Sand. [review digest/EXCERPT]
  - Ours: fewer building shells, but each stop rolls one event, one hazard and one oddity.
- Upkeep as a tax: Jalopy 90% for parts breaking too easily and tedious maintenance. [review digest]
  - Ours: failures are rare, foreshadowed by sound, each with its own 10-25 s hand repair.
- Fiddly menus: PD reviewers dislike grid inventory and the leave-the-car checklist. [press excerpts]
  - Ours: no grid. Two hands, a few pockets, and the car as the inventory.
- Forced quirks of handling objects: Jalopy's wallet that returns to the car irritated many (68%). [review digest]
- Confusing first ten minutes: new TLD players cannot start the car, leave the car, or tell fluids apart. [PLAYER]
  - Ours: colour, shape and sound per fluid; caps match cans; first car starts with one obvious missing part.
- No aim: small in DBH (7%), louder as "a bit empty" in TLD. Players argue both sides. [review digest/PLAYER]
  - Ours: optional pull, never a quest log. See the list below.
- Losing long stretches of progress: RVTY checkpoints, TLD early deaths. [press/PLAYER]
  - Ours: death costs the walk back to the wreck, not the trip.
- Weak combat and pointless guns (DBH). Ours: the car, doors and thrown junk are the best weapons.
- Motion sickness is a top complaint in BD. [review digest] Ours: camera horizon assist and a roll-damping slider from day one.
- Abandonment: TLD's store page warns the last update is over 3 years old. [DEV]

### Light sense of direction [OURS]
- A light on the horizon that grows slightly with every 100 km. Nobody explains it.
- Best-distance marker: your last wreck stands on the roadside at the exact kilometre where it died, with part of its loot.
- Biome borders are physical gates run by robots that want a cargo type, not a key.

## 7. Keeping passengers busy
- TLD's multiplayer is a developer test branch; it syncs shooting, paint, ragdolls and poop, but no designed passenger role was found. [DEV, ?]
- LDN only recently made the passenger seat usable, and its description lists no passenger activity. [EXCERPT/DEV] It sits at 40%.
- RVTY gives passengers hands: front and rear winch, tyre drill, tool rack, cooking, cigarettes, tapes, snowballs. [DEV/press]
- RVTY's map is an object you hold up and turn round to show the driver. Tiny feature, constant conversation. [press]
- RVTY loose tins and furniture slide about on bends, and voice chat fades with distance. [press/DEV]
- BD splits information: the driver cannot see the road, the passenger can. Strong hook, but "boring quickly" is a top complaint. [DEV/review digest]
- Other co-op drivers split the controls, or let the back seat grab control at any time. [EXCERPT]
- DBH towing chains create jobs for a second driver: steering and braking the towed car. [WIKI]
- Pattern: passengers stay happy with (a) a physical object to use every 20-40 s, (b) knowledge the driver lacks, (c) power to cause trouble. [OURS]
- Rule: every passenger job must also be possible solo by stopping the car. Passenger = same job without stopping. [OURS]

## 8. Unpredictable cars without unfairness (from Pacific Drive)
- Each quirk links one trigger to one odd result, for example closing the boot sounds the horn. [WIKI/EXCERPT]
- Quirks do not fire every time, and build up faster from damage and strange cargo. [WIKI]
- The player diagnoses by guessing cause and effect; 8 guesses per run by default. [WIKI]
- The designers disabled combinations that stop you from driving. Annoy the player, never remove the core verb. [press]
- Some quirks are helpful and players keep them on purpose. That creates affection for one particular car. [WIKI/EXCERPT]
- Quirks are cheap: a table of triggers, a table of effects, and a filter. Best value idea in this document. [OURS]

## 9. Sources
- TLD store page: https://store.steampowered.com/app/1017180/The_Long_Drive/
- TLD update log 2019-2024: https://steamcommunity.com/app/1017180/discussions/0/1630790506917984192
- TLD bug thread, page 41: https://steamcommunity.com/app/1017180/discussions/0/1630790987601787396/?ctp=41
- TLD guides (the first two are flagged as removed by Steam): https://steamcommunity.com/sharedfiles/filedetails/?id=3478127705 , https://steamcommunity.com/sharedfiles/filedetails/?id=2696448102 , https://steamcommunity.com/sharedfiles/filedetails/?id=2645366122 (excerpt)
- TLD threads: fuel https://steamcommunity.com/app/1017180/discussions/0/3466101084945823965 ; oil mix https://steamcommunity.com/app/1017180/discussions/0/3949154699983739286 ; draining https://steamcommunity.com/app/1017180/discussions/0/2840039920179394135/
- TLD threads: moped study https://steamcommunity.com/app/1017180/discussions/0/3824162050997497610/ ; animals https://steamcommunity.com/app/1017180/discussions/0/4353367983024476283/ ; goals https://steamcommunity.com/app/1017180/discussions/0/603043375716810530/
- TLD threads: learning https://steamcommunity.com/app/1017180/discussions/0/599643321875379894/ ; trailer https://steamcommunity.com/app/1017180/discussions/0/2963894618461959024/ ; battery (excerpt) https://steamcommunity.com/app/1017180/discussions/0/5570437819434648200/ ; save size (excerpt) https://steamcommunity.com/app/1017180/discussions/0/4633734546101198468/
- TLD vehicle figures: https://kosgames.com/the-long-drive-all-vehicles-guide-2022-20098/
- TLD press: https://pcgamesn.com/the-long-drive/steam-sale , https://www.pcgamer.com/the-long-drive-is-a-lonely-road-trip-through-an-endless-desert , https://gameforce-czy.pages.dev/reviews/the-long-drive , https://boards.straightdope.com/t/the-long-drive-pc-game/970213
- DBH: https://store.steampowered.com/app/2625420/Drive_Beyond_Horizons/ , https://wiki.drivebeyondhorizons.com/article/engine (also /player, /troubleshooting, /towing, /surviving-the-road, /customizing-your-vehicle), https://steamcommunity.com/app/2625420/discussions/0/604143843941614554
- Review digests (weighted mentions, not vote counts): https://vaporlens.app/app/2625420/drive_beyond_horizons.md , https://vaporlens.app/app/446020/jalopy.md , https://vaporlens.app/app/3949040 , https://vaporlens.app/app/3558400/backseat_drivers
- PD: https://pacificdrive.wiki/view/Quirks , https://www.gamedeveloper.com/design/did-you-know-the-car-in-pacific-drive-has-a-soul- , https://opencritic.com/game/16317/pacific-drive/reviews (excerpt)
- MSC needs: https://kosgames.com/my-summer-car-all-player-attributes-guide-41236/ , https://www.gamepressure.com/my-summer-car/character-attributes/z1c7c4
- RVTY: https://store.steampowered.com/app/3949040/RV_There_Yet/ , https://gertlushgaming.co.uk/rv-there-yet-co-op-road-trip-review/ , https://blogs.tuni.fi/playlab/game-reviews/map-full-of-bad-ideas-why-rv-there-yet-is-the-road-trip-game-for-you-and-your-friends/
- BD: https://store.steampowered.com/app/3558400 ; LDN: https://store.steampowered.com/app/3179350/Long_Drive_North ; Jalopy: https://en.wikipedia.org/wiki/Jalopy_(video_game) ; Under the Sand (excerpt): https://store.steampowered.com/app/1062960/

## 10. Top 25 mechanics for PEPI: Drive
Ranked by fun per implementation effort. Effort is relative: S = small, M = medium. All are our own designs; the ranking is judgement, not data.

1. **Car habits** (S): each car rolls 1-3 harmless trigger-to-effect quirks (honk opens the boot, left turns change the radio); a firm kick may cure one or swap it.
2. **Pee is a fluid** (S): aim it into a radiator, a fuel tank, a fire, a zombie or a dusty windscreen, and it does what a bad liquid should do there.
3. **Any round thing is a wheel** (S): each hub takes tyres, barrel lids, pans or cable drums, with its own radius and grip, so the car limps, leans and pulls.
4. **No belt, no mercy** (S): a hard crash throws you through the windscreen while the car rolls on without you.
5. **Drive it broken** (S): missing doors, bonnet, brake pedal or steering wheel never block driving, they only change how badly it goes.
6. **Honest rollovers** (S): high centre of gravity, soft springs, capped spin, and a shove-and-rock move to put the car back on its wheels.
7. **Smoke tells the truth** (S): exhaust colour, engine note and smell puffs show what is in the tank, with no text on screen.
8. **Percent-based tanks** (M): every tank stores a mix; a few percent wrong costs power, a lot stalls it, and draining needs a hose, gravity or tipping the car.
9. **The last litre** (S): the engine coughs, you coast in neutral, hop out and push, and downhill becomes a resource.
10. **Straps or chaos** (S): cargo is loose by default; ratchet straps are visible, limited and can snap over big jumps.
11. **Runaway car** (S): forget the handbrake on a slope and chase your own home down the hill.
12. **Your last grave** (S): your previous wreck stands at its exact kilometre with some loot, so the record distance is a place.
13. **Poop economy** (S): eating is blocked when you are full; droppings are throwable, slippery, attract zombies, and robots buy them as fertiliser.
14. **Scrub, grind, polish** (M): mouse strokes wipe a dirt, rust and gloss mask; sparks for grinding, foam for washing, reflections as the reward.
15. **Doors and bumpers as weapons** (S): swing a door into a zombie, drive with it open, or bolt junk to the front.
16. **Junk-armoured zombies** (M): distance adds chunky block armour, buckets and road signs that must be knocked off piece by piece.
17. **Ten-second hand repairs** (M): rare failures with a warning sound and a tactile fix, such as scraping battery terminals, slapping on a belt or plugging a leak with a thumb.
18. **Lights or starter** (S): headlights, radio and winch drain a real battery, so a night stop with lights on may mean a push start.
19. **Storm wall** (M): a visible dust front steals loose items, clogs the air filter and hides the road; bang the filter clean or wait it out.
20. **Passenger hands** (M): lean out to refuel, wipe the windscreen, throw junk, hold up the map and bang on the bonnet, all while moving.
21. **Robot freight** (M): faceless depots load odd crates by picture sign: alive, leaking, magnetic, sleepy; pay depends on what survives.
22. **Whipping trailer** (M): sway grows with speed and bad loading, and a panic lever drops the trailer to save the car.
23. **Too much engine** (M): fuel type follows the engine; oversized ones lift the front wheels, tear mounts and drink oil.
24. **Props with thrust** (M): extinguishers, gas bottles and blowers push whatever they are strapped to, including chairs, toilets and passengers.
25. **The growing light** (S-M): something on the horizon gets slightly bigger every 100 km, and each biome gate asks for one strange delivery to pass.
