# Sound

`src/mods/sound.js` makes every noise. Things you can touch are recordings from `src/tapes.json` (CC0 clips from FSD50K, listed in `docs/CREDITS.md`). Everything else is synthesised, and the synthesised version is also the fallback when a recording fails to decode.

## How a tape works
- `tapes.json` holds `{ name: { n, len, b } }` for single sounds (n takes of len seconds, .03 s apart) and `{ '@name': { size, rpm?, b } }` for loops (size in samples). `b` is an MP3 in base64: 32 kHz, mono, 56 kbit/s.
- Every tape starts with a short 4 kHz blip. MP3 decoders disagree about where a file starts, so `unroll()` finds the blip and counts from there.
- `cook()` uses the tape if there is one. Loudness and reach still come from the `shot()` or `loop()` line, so change them there.
- To give a sound a second name, add it to `ALIAS` (single sounds) or `HUMS` (loops). To let two sounds share one tape, add it to the `Object.assign(TAPES, …)` line.

The last machine has its own file, `src/machine-tapes.json`, in the same format. `src/mods/lastmachine.js` adds it to the tapes and decides when each sound is heard; `test/beyond/machine-sound.js` measures it from 400 m to the seat.

## Engines
Each engine has a slow and a fast recording that were straightened to one constant speed. `rpm` is that speed, and playback rate is rpm / tape rpm. `four` has a third recording near the top. "Under load" is the same recording pushed harder; "sick" is the same recording with some bangs taken out. The electric motor and the rod knock are synthesised.

## Checks
- `MODS=sound node test/shot.mjs test/sound/tapes.js`: every tape decodes, none is silent or clipped, loops have no click, engine pitch matches its rpm.
- `MODS=sound node test/shot.mjs test/sound/levels.js`: levels of everything, `bad` must be empty.
- `node test/sound/names.mjs`: every sound name in the source finds a sound, `unknown` must be empty.

## Known limits
- The clips were chosen by their labels and texts and checked by measurement. Nobody has listened to them yet.
- Weakest tape: `bio.lo` (a tractor idling unevenly; its firing pitch is hard to measure).
- The scripts that cut the clips are not part of the project.

## Weather indoors
`indoors()` in world.js measures five times a second how closed in you are (a ray up, eight around), `shut` follows over about two seconds, `HUSH` says how much each weather sound loses. `G.indoors` is the value, 0 to 1. In a car it is .5.

## Amplifier for outside (31 December 2026)
`ampbox` (items.js, model tools/forge/make/amp.py): welded to a car or tied down with a rope it plays that car's radio outside. `amplify` in mods/passengers.js finds it, `G.radio.amp` is where it stands, `radio()` in mods/sound.js makes it louder and clearer; `loud: 5` = heard five times as far (225 m). Who sits in the car hears the plain radio. It follows the volume knob and makes twice the noise for creatures.
