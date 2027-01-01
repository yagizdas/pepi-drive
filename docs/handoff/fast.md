# Fast tests without a browser (31 December)

The whole game with today's source in plain Node, one player or several. Nothing is drawn, and the clock runs as fast as the computer can.

- `npm test` runs those scripts of `test/fast/good.txt` that today's change can reach. Each one remembers which functions of the game it ran when it last passed (`test/fast/touch.mjs`, `known.mjs`). Nothing changed: 1 second. A rare thing: a handful. The core: all, about 6 minutes. `PLAN=1` only says which, `ALL=1` runs every one.
- `node test/fast.mjs test/<any script>` runs that one. The scripts are the same as for `test/shot.mjs` and `test/net`.
- The same script gives the same log every time: the dice belong to the seed. `AGAINST=origin/main` runs both versions and shows the lines that differ. A change that draws one more dice shifts everything after it: then look at the numbers.
- Friends: `test/fast/lab.mjs` stands in for the browser of `test/net/lib.mjs`. Every player is a thread, all on one clock. They talk over the game's own test line, always 17 ms, nothing gets lost.
- `KM=60 SEEDS=1,2,3 node test/fast.mjs test/vehicles/trip.js` drives by itself and logs speed, things, bodies and zombies every 2 km. `FROM` beyond 30 starts past the end of the finished road: no zombies there.
- `node tools/report.mjs newest --play s.js` starts from the save in a bug report and runs a script in it, also without a browser.
- `node tools/cloud.mjs` runs all of them on 12 of GitHub's computers in about four minutes (here: seven, and hot), with whatever is in the folder right now. `night` runs `test/fast/night.txt`, the long bug hunt; every night on main if something changed. A new run stops your older one. The night uses 6 computers at once, so publishing always finds a free one. `PART=2/12` is one computer's share, `times.txt` only spreads the long ones evenly.
- If the repo becomes private: 2,000 free minutes a month, a full run costs about 40. Then only send what `PLAN=1` names, and the night less often. The tests are plain scripts and run anywhere; only `.github/workflows/tests.yml` and `tools/cloud.mjs` belong to GitHub.
- `console.error` or a thrown error makes a script fail. A script that only returns numbers never fails: read them.
- Not in here: anything seen or heard, frame rate, real connections (`net/live`, `net/voice`, `net/impostor`), files on the disk (`net/again`), the app. Those need `test/shot.mjs` or a browser.
- Something missing in the page (`X is not defined`): add it to `test/fast/page.mjs`, not to the game.

Learned on the way:

- Never force loose things to sleep that touch each other. While one neighbour is awake, the engine moves the sleeper on but no longer looks what it touches. TVs hung in the air, mattresses fell through beds.
- A position remembered on a thing must slide along when the world slides (`on('rebase')`).
- `state.key` on a car is `true`. Look for your own things by something only they have.
- `core.js` switches off `mapNewSoftBodies` of the physics library: it searched all shapes for torn soft bodies after every step. If soft bodies ever come in, take that line out.
- Runs in Chrome without a frame limit take the graphics card away from a game that is open on the same computer: three reports of "big lag spikes" on 1 January 2027 were exactly that. Look whether the game is open first, and compare the clock of a lag report with your own runs.
- Loot (31 December, `comeback.js`): `serumDue` takes its draw always, or every shelf after it changes on the second visit. A place remembers the new car model it gave (`rec(id).car`), the shelf with the serum (`rec(id).serum`), and shelves that came up empty (as `out`).
- A depot from `G.places.plan` has no `x` until it is built. Putting the player at such a spot makes them NaN, and then cars "go strange".
