# Where to continue (2026-12-24, second session)
Read docs/CONTRACT.md (Version 3 wins), then the note of each area in this folder. Original game, own designs only.
**Works in the full game**: random first car, breakable cars, hands and tugging, breakable things, creatures with bonds, cargo loop with pay, the machine at 45 km/h, The Roll and the next world, ragdolls and serum. See each note for what was measured.
**Fixed by the lead at the end**: Lofty straps every crate that is not inside a real cargo bed (cargo.js, `inBed`); parts leave a car from its physical position (core.js, `trueAt`); limited arms live in player.js `pull()`.
**Open**: trailer; top speed 173 instead of 180; nobody has listened to the sounds; a whole trip from km 0 to the end was never driven in one go; real internet co-op (only two pages on one computer were tested).
**Online game**: https://yagizdas.github.io/pepi-drive/ (this repo; every push to `main` is built and published by `.github/workflows/build.yml`). Rooms work there. The PeerJS server only passes on standard messages: keep `usual()` in net.js.
**Check before every release**: `node test/pause.mjs` (does the world run after the menu?), `node test/net/live.mjs [url]` (two browsers over the real internet, NODIRECT=1 for the relay), `node test/monkey.mjs 7 60` (stuck mouse).
**New since then**: gauges.js (body bars, distance to the machine),  menu (menu.js), texts, easier pouring, lids that stay open (words.md), recordings instead of synthesis (sound.md, ../CREDITS.md).
**Newest**: gritty look, shooting from windows, welded scrap: look.md.
**Checks**: `node test/menu.mjs`, `node test/shot.mjs test/tell.js <out>`, `node test/sound/names.mjs`, `node test/release.mjs` (finished file), `node test/shot.mjs test/play.js <out>` (real-time drive), `node test/net/coop.mjs`, `node test/death/coop.mjs <out>`, `node test/vehicles/run.mjs crash,drive,firstcar <out>`, `KIT=../vehicles/_kit.js QUERY='?seed=7&body=mallow&go=100' sh test/places/run.sh test/places/depot.js <out>` (go = seconds to wait for pay).

## Hands, pulling, dust (24 December)
- `src/art/hands.js` draws every hand in the game (own view, repair tools, passengers, other players). Skin colour: `TONE`.
- `MIGHT` in `src/player.js` is how hard a hand pulls (1800 N). A long hard pull also releases the handbrake of an empty, switched-off car (`vehicles.js`, `on('tug')`).
- Dust drawing: middle mouse button or Z. Left click always pulls or picks up.
- Bars: icons, bottom right (`src/mods/gauges.js`); the card of the held thing stands on top of them.
- Checks: `test/hands.js`, `test/pull.js`, `test/dust.js`, `test/gauges.js`, all through `test/shot.mjs`.
**Windows program (app/)**: Electron window that always shows https://yagizdas.github.io/pepi-drive/ (newest from the web, else the last downloaded, else the packed copy), so an ordinary game update needs no new .exe. New .exe only after changes in `app/`: raise `version` in app/package.json, `node build.mjs index.html`, `node app/build.mjs`, `node app/test.mjs` (opens small windows here), then `gh release create vX.Y.Z app/dist/PEPI-Drive-Setup.exe app/dist/latest.yml -R yagizdas/pepi-drive`. The page sees `window.pepiApp` (full, isFull, quit, onFull, onEsc, version, update, renew, onUpdate, game, onGame). Not signed. **Size limit**: the program refuses a page over `MOST` (app/main.js, 250 MB since 1.0.7; 60 MB up to 1.0.6, so older programs keep an old build of the game until they have renewed themselves). `build.mjs` warns from 200 MB on. 1.0.6 was built and tried on Windows (the tests in app/ hold Mac paths: translate them while loading). `app/test.mjs update` still looks for "Version 9001", which is now shown as v0.1.8901, and the second start in `link` passes two links, which Electron on Windows may refuse. **Invite links** (since 1.0.5): the program signs up for `pepi-drive://join/CODE` at every start; `src/toapp.js` in the page tries that on Windows before it joins, and takes a lost focus as the sign that it worked. Checks: `node app/test.mjs link`, `node test/net/app.mjs`; the question of the browser itself was never seen by us. Since 1.0.2 the program renews itself (`renew` in app/main.js, electron-updater): 15 s after the start it reads the small `latest.yml` of the newest release and loads the .exe only if the version there is higher, so ordinary pushes cost nothing. **The bar at the bottom in the middle** (`#fresh`, `row` in menu.js) shows both: a newer version of the game (`fresher`: percent, then "Switch now", which saves and reloads the page) and a newer program (`news`). Since 1.0.4 the program looks for a newer game every 5 minutes while it is open (`watch`, `newest` in app/main.js) and tells the page how far it is; before that it only looked at the start and said nothing. In a browser the page asks `version.txt`, which the workflow puts next to it. While driving only a thin line is seen, past the edge and in Limbo nothing. "(newest)" stands behind the version number once that is certain. Checks: `node test/version.mjs` (browser), `node app/test.mjs update` (program; the other parts are `play` and `online`). The tag must be `v` + the version.

**Buildings changed by hand** (`src/art/arranged.json`): before you change the layout of a building, read its lines there and keep them working. How: "The editor for buildings" in stops.md.

**Menu of road signs** (2027-01-01; H brings back the old one): signs.md.

## Characters, main screen, hammer (24 December, later)
- Ten characters: `node tools/cast.mjs <folder with the models>` writes `src/art/cast.json`; `src/art/cast.js` and `people.js` draw them. The choice is stored as `who` in localStorage `pepi-drive.menu`.
- Main screen before the game: `src/mods/lobby.js` (scene) and `menu.js`. Check: `node test/lobby.mjs <out>`.
- Hammer: `hammer` in `items.js`, `mend()` and `bruised()` in `carwreck.js`. One lies beside the first car, also given once to old saves (`G.save.hammer`). Check: `test/items/hammer.js`.
- Damage was softened: `BRITTLE`, `GEO` in `carwreck.js`. Walls are stronger: `STRENGTH` in `giveway.js`.
- Pooping is crouch and hold X, no mouse strokes any more (`effort` in `needs.js`). Jugs and cans: hold E to drink.
- Not run after these changes: rolls, carcar, wreck.mjs, knock, late, the old doll/car/tie/bed scripts in test/death (they use the removed `heave`), monkey, live.

**2026-12-25**: combat rebuilt, kick, gorilla, rival cars, road surprises: see fight.md. Old scripts test/items/duel.js, melee.js, melee2.js and test/death/alone.js still use the removed 'wind' command.

**2026-12-25, later**: plain liquid names, water and antifreeze, rare liquids, wire brush, spray paint by hand, no paint booth: see fluids.md.

## Developer mode (user, 2026-12-26: "like a Minecraft game mode 1")
`src/mods/dev.js`. Type `hesoyam` anywhere in the game or the menu (again to turn it off; it is off after closing the game); then J or the Esc menu opens it. "What the last machine looks like" changes between its looks at once, and "The green valley on its screen" switches the picture on and off for all of them (beyond.md). "The ending" has a button for each step: the big machine, blow it up, just behind it, where the road goes up, the sky roads, the last machine. Fly (Space twice), nothing hurts, peaceful (no enemies), repair and fill, money, time of day (a part of its own), go to the next place of any kind or any km, bring any car, part, thing or creature. Parts go straight into the car one sits in (`rebuild`: the same car once more, with other parts). Beyond the big machine nothing exists, so going there sends it ahead (`G.edge.push`). Host only. Handy for trying things: `G.dev.go / next / give / car / rebuild` also work from tests. Checks: `node test/shot.mjs test/dev.js <out>`, `node test/devmenu.mjs <out>` (finished file, dressed as the Windows app, also looks for bars beside or under the main buttons).

## Bomb button (user, 2026-12-26: "every car we are in is equipped with a nuclear bomb")
`src/mods/sos.js`, art in `src/art/nuke.js`. The story: the bomb in the car is meant for the big machine. A red button under a glass lid in the roof of every car (between mirror and cabin lamp; the open Grub has it beside the dials), so that nobody presses it by accident (user, 26 December): E opens the glass (`sosLid`, ten seconds, everybody hears and sees it), then let go and hold E. Check: `test/sos/glass.js`. It is meant for when there is no fuel and nowhere to go (the empty-tank hint mentions it), but it always works.
- A tap on E closes the glass again (`sosShut`), holding E presses the button. An action with `tap: { id }` does that when a hold is let go within 0.3 s (`hands()` in player.js).
- **Vote**: more than half of the living have to press (hold E, from any seat; the back seats only need to look at it). A press counts 30 s, pressing again takes it back. Alone, one press is enough.
- **Then** 3 s of beeping, then the bomb or supplies. `RISK`: the first call of a trip is 50 % bomb, the second 75, the third 90, from the fourth on always (counted in `G.save.calls`, all cars together; a new trip starts at 50 again). Calls at the machine, from a car without a bomb and from developer mode do not count. One synced entity `sos` per call: the host decides in `step`, everybody draws and hears it in `show`.
- **Bomb**: the end for everybody. Whoever is outside dies when the wave gets there (`WAVE`, after 3.5 s at the latest). Everybody sees it the same way (`sosEye`, 12.6 s): the sound is sucked away, 2.3 s of silence, a flash from 540 m where the car is a speck, only ringing ears, the boom 5.3 s after the light, then dust. Sound in `src/bigsound.js`, cloud in `src/art/nuke.js`.
- **Supplies**: a flare goes up from the car, 10 s later a plane drops a crate with what that car needs (its fuel, its oil, water, food, a radiator or battery if missing).
- **At the machine**: the button only works while the car is parked inside it. Pressed, it always goes off, 45 s later, and the car goes with the machine. See colossus.md.
- An earlier version the same day had a horde as a third outcome and a bomb one could run from; the user replaced it.
- To try one: developer mode has a button for each. Tests: `test/sos/`, `test/net/sos.mjs`, `test/net/end.mjs`; `test/sos/end.js` needs `QUERY='?seed=7&edge=21&km=20.9'`.

## Places that do something for you (user, 2026-12-26: "the depot may be divided", casino, car parts, hospital, ambulance)
The depot keeps fuel and liquids, cargo, the sell box, the serum machine and a small shop (`RACK.depot` in cargo.js: rope, patch kit, water, petrol, oil, torch, food). Everything else moved into houses of its own.
- **Where**: `src/art/services.js` draws them, `serve(i)` in `src/mods/places.js` places them: about one every 2.5 km (`PACE.serve`), first car parts, hospital, casino, ambulance, then shuffled in groups of four. They are a stream of their own and not in `BUILDINGS`: a new kind in that bag would change the road of every saved trip.
- **Casino**: six slot machines, blackjack against a robot (stops.md) and roulette (`TABLE` in `src/mods/stops.js`: chip 10, red and black pay 2x, green 14x, 15 pockets, 6 s to bet). **Car parts**: a wall of parts and a wall of tools and paint (`RACK.parts`, `RACK.tools`), repair of the car in the bay (`FIX`, 35; keeps fuel, paint and whatever was missing), wash, tyre machine, sell box. **Hospital**: two beds (`CARE`: heal 4, wake a friend 12) and a serum machine. **Ambulance by the road**: heals for nothing, wakes two dead friends for nothing, then it is used up.
- **Machines in houses**: `b.serve(kind, x, y, z, state)` in a build function; the host spawns them, `sold()` remembers stock and uses. They are never saved as things of their own.
- **Realistic furniture**: `b.model(name, …)`, from `src/art/models.json` (packed by `tools/props.mjs`, Poly Haven). `b.base` is how light a room is without daylight.
- `enamel` in look.js: painted machines that keep their own colour (`paint` ignores it, it is for cars).
- A collision box in front of a button hides the button from the eye: keep it lower or further back than what is to be aimed at.
- Depots in trips from before still have their ambulance (`lay.van` missing means yes).
- Tests: `test/places/stops.js` (pictures), `test/places/service.js` (`window.PART` 1 or 2: uses and aims at everything), `test/cargo/ambulance.js`, `node test/net/stops.mjs`.

## Mirrors (user, 26 December 2026)
`src/mods/mirrors.js`; the glass is a mesh called `mirrorGlass` (`seeing` in `src/art/cars.js`): one under the windscreen, turned to the driver, one in the part `mirror`. The view is worked out as if the mirror hung just right for the driver of that car, so it always shows the road behind; leaning moves the picture, a mirror knocked round shows something else, a broken one (hp under .55) is cracked. Only the car you sit in or stand next to, only mirrors in your picture, one small picture every second frame (every third on Fast): about .7 ms. The target is set up like the big one in look.js, so no shader is made twice.
The paper roll on the dashboard and the dead black screen of Nettle and Wattle were taken out (user: "not working and not needed"); the trip itself is still written down in `run` (goal.js) for the ending.

## No freezes while driving (user, 26 December 2026)
Measured at 95 km/h: worst single picture 141 ms before, about 25 after; longest gap between two pictures 133 ms before, 17 after. Three rules keep it that way:
- **New surfaces are prepared first** (`src/mods/ready.js`). A kind of material that was never drawn costs 10 to 70 ms. Whatever is added to `G.scene` stays out of the picture (`layers.mask = 0`) until the graphics chip is ready for it. Hanging something with a new material under a thing that is already in the scene: call `G.newcomer(object)`.
- **Big things are built over many steps**: depots (`building` in cargo.js, `depotAhead` in robots.js), houses (`walls`, `furnish`, `stock` in places.js), cars (`G.buildCar`), the goods on a shop wall (`fill` of `vend`), the metal of a car before its first dent (`cutting` in carwreck.js). All are generators; close by, on saving and in tests they run through at once. A half-built depot is not in `G.depots` yet.
- **Glass**: a see-through material with `side: DoubleSide` needs `forceSinglePass: true`, or three.js sets it up again for every pane in every picture.

**2026-12-31**, a report from Windows: freezes up to several seconds. There one big program takes 1 to 5 s to compile, and the driver spends up to another second when it first draws with it. What keeps that away, all in `src/mods/ready.js`:
- *Nothing waits for a program* (`guard`). A surface that is not ready is drawn in a plain coat or left out for a moment. For a picture that is taken once and kept (photos): `G.exact(f)`.
- *Programs are kept for good.* three.js throws one away with the last thing that used it, and the next car waited again.
- *The start asks for everything at once*, so the programs are made side by side. (Tried and dropped: drawing the world unseen behind the menu. The menu came 10 s later and the wait after Start hardly got shorter.) `src/art/wardrobe.js` holds the surfaces of places. A new kind of surface that appears in the middle of a trip: put it in there, or call `G.rehearse(object)` on ready (death.js, mirrors.js, work.js, handview.js do).
- *Pictures with lights of their own* (pockets, workbench list): `G.soon(object, camera, scene, then)`. Not `compileAsync`, it says ready too early when the material is used in the world as well.
- *Copies*: `twin(o)` in lib.js instead of `clone(true)`. three.js writes userData out as text when it copies, pictures included: half a second for a wrench.
- *The first read-back of a 2D canvas* costs up to 0.8 s, once. shot.js does it at the start.

**2026-12-31**, a report from a 167 Hz screen: tools in the hand flicker while walking. Everything is drawn between two steps (`a` in loop, core.js), but the eyes jumped from step to step. Now they glide too (`eyes(p, crouch, a)` in player.js), for the picture only: at the start of a step `p.eye` is the true place again. Whatever is placed by the eyes in `frame` has to use `p.eye`, not `p.pos`. Check: test/items/steady.js.
- *Measuring*: the driver keeps finished programs on disk, so a second run looks fine whatever the code does. Put a random number into every fragment shader (wrap `shaderSource`). And a gap counts only once it is over: wait for the end of the last one.
- *Bending metal* (`bendFrame` in carwreck.js) has a budget that follows the screen: about a quarter of a picture, 4.5 ms at 60 Hz as before, 1.6 at 165. What never changes about a sheet is worked out once (`flowAll` in softcar.js, must give the same as `flow` with fold), and a sheet that moved less than 0.4 mm is left alone.

**2026-12-26**: the supply train: see train.md.

**2026-12-27**: connections that come back by themselves, connection notes in developer mode, `node test/net/cut.mjs <how>`: see net.md.

**2026-12-27, later**: a motorbike to ride (two seats, beside the road and on the big machine): see motorbike.md.

**2026-12-28**: the motorbike takes car wheels and engines (motorbike.md); things can be hung, stood, tied on and hung up, and held things collide with nothing (stuff.md); debris after the blast and a one-step making line in ending B (colossus.md); the road in a swamp stays above the water (`dry` in world.js). `mixAt` returns one shared object: whoever calls it while somebody else still holds the result must pass an own one (`mx0` in `feat0`). Without that the first look at a stretch with a bridge gave one wrong road height, a spike of up to 15 m on one line.

**2026-12-28, later**, three faults that had crept in and what keeps them out:
- *People walked through cars*: `walk` in player.js asks with `LAYER.PLAYER | LAYER.WALK`, and whatever stops people without feeling them (cars, `CAR_HITS` in carwreck.js) has `WALK` in its groups. Check: `test/vehicles/walls.js`.
- *Hands and all small things were clean*: `src/look.js` must not import anything of the game. lib.js dresses its materials with it while loading; with a ring of imports `GRIT` is not set yet and everything stays bare, without an error. The black hole hands itself in (`lens` in look.js).
- *Cars drove through the heads that paint the lines* in ending B: they and their rail are solid now (`painters` in mods/exhaust.js). Check: `test/colossus/painters.js`.

**2026-12-28, evening**: fourteen notes from a play evening: windows that wind down, mirrors turned by hand, gear cover (end of cars.md), nothing hanging after the wave, the machine back again in developer mode (end of colossus.md). Lamps in houses and streets dip for a moment every 13 to 23 s instead of flickering all the time. The washroom mirror (`washing` in mods/mirrors.js) is a real mirror. tools/props.mjs thins with locked borders since 2026-12-29, the old `whole` switch is gone.
