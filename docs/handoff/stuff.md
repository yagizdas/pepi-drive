# things: hands, items, creatures, needs, sound (Version 3 work, live note)
DONE
- src/art/hands.js + src/mods/handview.js: bare human hands (one skinned mesh each, grown once from tapered bones; posed() freezes one for tools, passengers and other people), grips from shape or HANDLE table, reach/hook/tug/slip/wheel/gear/push, outline on what can be taken, `p.handPose = { r, l: { p, q, mode, f, bend } }` for every living player. G.noHands = true hides them.
- Carrying: player.js pull() is limited to 240 + 24 N/kg (max 1100), open boxes move gently. test/items/carry.js: 144 kinds ok, stacks of 4 sleep, contents stay in the box. fridge/locker/strongbox are `nograb` (dragged).
- src/mods/breaks.js: strength in N (FRAIL, DENT), pieces cut from the model ('shard' entities, nosave, max 70), wrecks with jointed legs, dents, leaks, thrusters `gasbottle` and `puffer`, puffs (G.breaks.mist). Test: test/items/force.js.
- Melee in items.js: weapon is steered with at most 1500 N / 330 Nm, `emit('hit', t, dmg, dir, by, weapon, J)` from contact impulses, `emit('blow', p, weapon, target, J)`. Test: test/items/melee.js.
- Creatures (src/mods/mobs.js): free bodies kept upright by balance() (LEGS = most torque, m.wob = how groggy), standing friction .08 with the Min rule (grip()), falls over beyond .92 rad, gets up by torque in about 2.4 s. Armour dangles on joints (dangle), dead ones are dolls of `sagbit` limbs (doll/stiffen, 5 at a time), 'yank' pulls doors and hung parts and is dragged along. Tests: test/mobs/phys.js, car.js, drag.js, density.js.
- Sound (src/mods/sound.js): on('impact') plays both materials by newtons (louder()), on('tug') groans, on('tear') rips, listen() makes drag_* and rattle loops for tugged and hung things. G.sfx.log = [] records every name asked for. ALIAS (shots) and HUMS (loops) map other modules' names. Tests: test/sound/levels.js, test/sound/matter.js.
- Item 7: test/items/use.js (food, fluids, loot near and far, serum rate) and test/items/melee2.js (weapons against the car).
- Also: test/items/dash.js, dash2.js (loose things in moving cars), duel.js (blows on a second player).
NOT DONE: nobody has listened to the sounds (only levels and names are checked); push pose of the gloves waits for vehicles' rt.push; force-limited arms still live in items.js (armsBefore/arms) instead of player.js pull(); suitcase collider is 4 cm taller than its picture; creatures' new behaviour is not tested with a real guest.
## Pockets, guns, fists, boot (2026-12-24, later)
- `mods/pockets.js`: one `satchel` entity per player, items mounted on it as `bag:0..3`, bullets in `state.ammo {p, r}`. `G.bagActs[id]` run on the host. The row at the bottom is a picture of the real mesh, taken once per kind. Keys 1-4; a digit with Shift changes seats.
- `mods/guns.js`: `def.gun` in items.js is the whole description of a gun. The trigger is its own system at order 6, because the player system (10) clears the input. Host decides hits; everybody draws flash and line from `state.k` and `state.to`. Sags drop things on `sagdown`.
- `mods/boot.js`: T packs into the boot (`boot:<id>` mounts); loose load is bolted down when somebody sits at the wheel, the car moves or the lid shuts. Goods are left alone while a depot serves the car (`d.car`), else the crane cannot get at them.
- Loot by distance: `clubs`, `armed`, `boxed` curves in items.js.
- Checked: guest uses all of it, everything survives a save, items stay in six bodies over bumps. Not checked: how the loot curves feel over a long trip.

## Repairs made easier (2026-12-25)
- `crank` in work.js ties the hand to the nut while the button is down; either direction or back and forth counts. Bolts cannot be overtightened, the belt and the tyre cannot burst, letting go of the belt loses nothing, wider windows everywhere, and the result is judged more kindly.
- `node test/work/run.mjs play <out>` lets sloppy hands do all ten repairs (about 2 minutes, real time).
