# Fast tests without a browser (31 December)

`node test/fast.mjs` runs the scripts of `test/fast/good.txt`; with names it runs those. It is the whole game with today's source in plain Node: `test/fast/page.mjs` stands in for the page, `test/fast/child.mjs` runs one trip. The scripts are the same as for `test/shot.mjs`.

- The clock moves only when the game has done its work, so `wait(5000)` costs just the arithmetic. The dice (`Math.random`) belong to the seed. The same script gives the same log every time.
- `AGAINST=origin/main` runs both versions and shows the lines that differ. A change that draws one more dice shifts everything after it: then look at the numbers, not at single lines.
- `KM=60 SEEDS=1,2,3 node test/fast.mjs test/vehicles/trip.js` drives by itself and writes a log with speed, things, bodies and zombies every 2 km. It reports falling through the ground, numbers that are not numbers and getting stuck again and again.
- `console.error` or a thrown error makes a script fail. A script that only returns numbers never fails: read them, or compare them.
- Not in here: anything seen or heard, frame rate, the menu's real layout, friends (WebRTC). Those stay in `test/shot.mjs` and `test/net`.
- Something missing in the page (`X is not defined`): add it to `page.mjs`, not to the game.
- `core.js` switches off `mapNewSoftBodies` of the physics library: it searched all shapes for torn soft bodies after every step. If soft bodies ever come in, take that line out.
