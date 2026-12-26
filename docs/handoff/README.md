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
**Windows program (app/)**: Electron window that always shows https://yagizdas.github.io/pepi-drive/ (newest from the web, else the last downloaded, else the packed copy), so an ordinary game update needs no new .exe. New .exe only after changes in `app/`: raise `version` in app/package.json, `node build.mjs index.html`, `node app/build.mjs`, `node app/test.mjs` (opens small windows here), then `gh release create vX.Y.Z app/dist/PEPI-Drive-Setup.exe app/dist/latest.yml -R yagizdas/pepi-drive`. The page sees `window.pepiApp` (full, isFull, quit, onFull, onEsc). Not signed; never run on a real Windows by us. Since 1.0.2 the program renews itself (`renew` in app/main.js, electron-updater): 15 s after the start it reads the small `latest.yml` of the newest release and loads the .exe only if the version there is higher, so ordinary pushes cost nothing. The menu shows the download and a restart button (`news` in menu.js). The tag must be `v` + the version.

## Characters, main screen, hammer (24 December, later)
- Nine characters: `node tools/cast.mjs <folder with the models>` writes `src/art/cast.json`; `src/art/cast.js` and `people.js` draw them. The choice is stored as `who` in localStorage `pepi-drive.menu`.
- Main screen before the game: `src/mods/lobby.js` (scene) and `menu.js`. Check: `node test/lobby.mjs <out>`.
- Hammer: `hammer` in `items.js`, `mend()` and `bruised()` in `carwreck.js`. One lies beside the first car, also given once to old saves (`G.save.hammer`). Check: `test/items/hammer.js`.
- Damage was softened: `BRITTLE`, `GEO` in `carwreck.js`. Walls are stronger: `STRENGTH` in `giveway.js`.
- Pooping is crouch and hold X, no mouse strokes any more (`effort` in `needs.js`). Jugs and cans: hold E to drink.
- Not run after these changes: rolls, carcar, wreck.mjs, knock, late, the old doll/car/tie/bed scripts in test/death (they use the removed `heave`), monkey, live.

**2026-12-25**: combat rebuilt, kick, gorilla, rival cars, road surprises: see fight.md. Old scripts test/items/duel.js, melee.js, melee2.js and test/death/alone.js still use the removed 'wind' command.

**2026-12-25, later**: plain liquid names, water and antifreeze, rare liquids, wire brush, spray paint by hand, no paint booth: see fluids.md.

## Developer mode (user, 2026-12-26: "like a Minecraft game mode 1")
`src/mods/dev.js`. Type `hesoyam` anywhere in the game or the menu (again to turn it off; it is off after closing the game); then J or the Esc menu opens it. "What the last machine looks like" changes between its looks at once, and "The green valley on its screen" switches the picture on and off for all of them (beyond.md). "The ending" has a button for each step: the big machine, blow it up, just behind it, where the road goes up, the sky roads, the last machine (test: `test/dev-ending.js`). Fly (Space twice), nothing hurts, repair and fill, money, time of day, go to the next place of any kind or any km, bring any car, part, thing or creature. Parts go straight into the car one sits in (`rebuild`: the same car once more, with other parts). Beyond the big machine nothing exists, so going there sends it ahead (`G.edge.push`). Host only. Handy for trying things: `G.dev.go / next / give / car / rebuild` also work from tests. Checks: `node test/shot.mjs test/dev.js <out>`, `node test/devmenu.mjs <out>` (finished file, dressed as the Windows app, also looks for bars beside or under the main buttons).

## Bomb button (user, 2026-12-26: "every car we are in is equipped with a nuclear bomb")
`src/mods/sos.js`, art in `src/art/nuke.js`. The story: the bomb in the car is meant for the big machine. A red button under a glass lid on the dashboard of every car, meant for when there is no fuel and nowhere to go (the empty-tank hint mentions it), but it always works.
- **Vote**: more than half of the living have to press (hold E, from any seat; the back seats only need to look at it). A press counts 30 s, pressing again takes it back. Alone, one press is enough.
- **Then** 3 s of beeping, then the bomb or supplies. `RISK`: the first call of a trip is 50 % bomb, the second 75, the third 90, from the fourth on always (counted in `G.save.calls`, all cars together; a new trip starts at 50 again). Calls at the machine, from a car without a bomb and from developer mode do not count. One synced entity `sos` per call: the host decides in `step`, everybody draws and hears it in `show`.
- **Bomb**: the end for everybody. Whoever is outside dies when the wave gets there (`WAVE`, after 3.5 s at the latest). Everybody sees it the same way (`sosEye`, 12.6 s): the sound is sucked away, 2.3 s of silence, a flash from 540 m where the car is a speck, only ringing ears, the boom 5.3 s after the light, then dust. Sound in `src/bigsound.js`, cloud in `src/art/nuke.js`.
- **Supplies**: a flare goes up from the car, 10 s later a plane drops a crate with what that car needs (its fuel, its oil, water, food, a radiator or battery if missing).
- **At the machine** (car within 70 m): no chance in it. The bomb jumps onto the machine (outcome `end`), 15 s to get away, dead only within 104 m (`DEADLY`) or on the machine itself. `G.edge.destroy()` (goal.js) removes the machine for good: the edge stands still, `G.edge.dead` is synced and saved, the road behind it (beyond.js) stays open to the last machine. That car's bomb is used up (`state.bombed`): its button then only calls supplies.
- An earlier version the same day had a horde as a third outcome and a bomb one could run from; the user replaced it.
- To try one: developer mode has a button for each. Tests: `test/sos/`, `test/net/sos.mjs`, `test/net/end.mjs`; `test/sos/end.js` needs `QUERY='?seed=7&edge=21&km=20.9'`.

## Places that do something for you (user, 2026-12-26: "the depot may be divided", casino, car parts, hospital, ambulance)
The depot keeps fuel and liquids, cargo, the sell box, the serum machine and a small shop (`RACK.depot` in cargo.js: rope, patch kit, water, petrol, oil, torch, food). Everything else moved into houses of its own.
- **Where**: `src/art/services.js` draws them, `serve(i)` in `src/mods/places.js` places them: about one every 2.5 km (`PACE.serve`), first car parts, hospital, casino, ambulance, then shuffled in groups of four. They are a stream of their own and not in `BUILDINGS`: a new kind in that bag would change the road of every saved trip.
- **Casino**: four slot machines and roulette (`TABLE` in `src/mods/stops.js`: chip 10, red and black pay 2x, green 14x, 15 pockets, 6 s to bet). **Car parts**: a wall of parts and a wall of tools and paint (`RACK.parts`, `RACK.tools`), repair of the car in the bay (`FIX`, 35; keeps fuel, paint and whatever was missing), wash, tyre machine, sell box. **Hospital**: two beds (`CARE`: heal 4, wake a friend 12) and a serum machine. **Ambulance by the road**: heals for nothing, wakes two dead friends for nothing, then it is used up.
- **Machines in houses**: `b.serve(kind, x, y, z, state)` in a build function; the host spawns them, `sold()` remembers stock and uses. They are never saved as things of their own.
- **Realistic furniture**: `b.model(name, …)`, from `src/art/models.json` (packed by `tools/props.mjs`, Poly Haven). `b.base` is how light a room is without daylight.
- `enamel` in look.js: painted machines that keep their own colour (`paint` ignores it, it is for cars).
- A collision box in front of a button hides the button from the eye: keep it lower or further back than what is to be aimed at.
- Depots in trips from before still have their ambulance (`lay.van` missing means yes).
- Tests: `test/places/stops.js` (pictures), `test/places/service.js` (`window.PART` 1 or 2: uses and aims at everything), `test/cargo/ambulance.js`, `node test/net/stops.mjs`.
