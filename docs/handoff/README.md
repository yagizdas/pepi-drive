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
