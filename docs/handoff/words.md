# Texts and clarity (words.js, tell.js, hud.js)
The player asked for words after trying the game without them: what a thing is, what each key does, what is wrong with the car. Rule: say it only when it helps, one thing at a time.
- `src/words.js`: every text. `about(e, zone)` name and one line, `label(action)` what a key does, `diagnose(car)` faults worst first with the cure and the place, `step(job)` next step of a repair. A new kind of thing needs one line in `N`; a new action one line in `DO`.
- `src/hud.js`: middle of the screen (name, keys). `G.hud.words = false` shows pictures only (Settings, "Help texts").
- `src/mods/tell.js`: card for the thing in the hand, one card for the nearest car, a ring on the car where that is, repair step, hungry/thirsty/tired/hurt only when low, two one-time lines (goal, driving keys). `G.tell(html, seconds)` for more.
- Pouring (`aimed()` in vehicles.js): whoever tips a can while pointing within about 40 cm of a filler hits it and spills nothing; the arm brings the spout there (`p.grip.at`). Oil and coolant need the lid open.
- Lids: short bonnets used to fall shut before they stayed up (pip, wattle, pantry, tippet, shiv boot). `drive()` in carwreck.js now always has the strength to lift them; checked on all nine bodies.
- `findLook`: wires of the car no longer hide an engine, battery, radiator or alternator up to 22 cm behind them.
Check: `node test/shot.mjs test/tell.js <out>`, also with `QUERY='?seed=3'` (pip), 12 (wattle), 7 (pantry).
**Less text (user, after seeing a gun card with a sentence)**: an item shows its name and nothing else. `line` in `about()` is only for an amount or a state (litres, bullets in a box, charge, Flat, Loose). The card of the held thing goes away after 2.5 s; G and right click are shown only for the first two things of a session. Faults of the car (`diagnose`) still say what to do.
## The machines speak (2026-12-25)
- `SPEECH` in words.js, shown by mods/speak.js as one bubble over the speaker. The host calls `tells(e, key, ...numbers)` (cargo.js), it travels in `state.t`; what the barrier and the trader want is read off their state. A text in a list is an explanation: heard three times per browser (`pepi.heard`), then never again. Results (pay, missing door, dirt) always come.
- Voice: plain, about six words at most, no jokes and no company tone (the user called the first version "AI slop"). Say it only if there is something to do or to know. The same goes for signs on machines and buildings.
- The board: art/notice.js, three lines (PARK, GET PAID, BUY CARGO). Checks: `sh test/places/run.sh test/cargo/speech.js <out>` (a whole visit) and `test/cargo/bots.js` (barrier, trader, labels, night).
