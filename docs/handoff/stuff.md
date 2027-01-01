# things: hands, items, creatures, needs, sound (Version 3 work, live note)
DONE
- src/art/hands.js + src/mods/handview.js: bare human hands (one skinned mesh each, grown once from tapered bones; posed() freezes one for tools, passengers and other people), grips from shape or HANDLE table, reach/hook/tug/slip/wheel/gear/push, outline on what can be taken, `p.handPose = { r, l: { p, q, mode, f, bend } }` for every living player. G.noHands = true hides them.
- Carrying (28 December 2026, user: item physics must be separate while held): what is held touches nothing and pushes nothing (`airy`), so it cannot get stuck, and it comes along when you fly, ride or stand on the machine. The hand comes nearer when something is in the way (`within`). Solid again: during a swing, and after letting go (`letLoose` lifts it out of whatever it stands in). An open box still holds its contents. Heavy things on a rope are torn out of the hand. fridge/locker/strongbox are `nograb` (dragged).
- **Things find a place** (`src/mods/keepsakes.js`): G puts what you hold where you look. In or on a car: dice, boot, maraca and tins hang from the inside mirror and swing, small things stand on dashboard, bonnet or roof (`stand`), tins and a boot are tied to the rear bumper (they rattle and are heard by Sags), clocks and signs go on doors (`wall`). Slot `keep:<id>`, `state.kp`. In the world: things are set down upright, paintings, clocks and signs hang on walls (`state.hung`, body fixed until the wall goes), a plank or scrap plate goes under a wheel (`state.laid`, `G.grit`: grip like road). A crash above 9 m/s shakes things off. The prompt only shows when it is more than setting down.
- **Uses**: hairdryer and fan blow light things about, the hairdryer clears a dusty windscreen; a parasol in the hand slows a fall; a cushion on a seat; snow in the globe; the globe turns; paper plane and ball are thrown with a click. "Play with it" is gone, each thing says what it does (`PLAY` in words.js), and only soft things are squashed (`SOFT` in items.js). Tests: `test/items/keep.js` (`&part=cars | ride | world | air`), `test/items/keep-save.mjs`, `test/net/things.mjs`.
- src/mods/breaks.js: strength in N (FRAIL, DENT), pieces cut from the model ('shard' entities, nosave, max 70), wrecks with jointed legs, dents, leaks, thrusters `gasbottle` and `puffer`, puffs (G.breaks.mist). Test: test/items/force.js.
- Melee in items.js: weapon is steered with at most 1500 N / 330 Nm, `emit('hit', t, dmg, dir, by, weapon, J)` from contact impulses, `emit('blow', p, weapon, target, J)`. Test: test/items/melee.js.
- Creatures (src/mods/mobs.js): free bodies kept upright by balance() (LEGS = most torque, m.wob = how groggy), standing friction .08 with the Min rule (grip()), falls over beyond .92 rad, gets up by torque in about 2.4 s. They wear nothing: the scrap armour was not wanted (user, 28 December 2026), only its loose pieces are still defined (`scrap_*`) for old trips. Dead ones are dolls of `sagbit` limbs (doll/stiffen, 5 at a time), 'yank' pulls doors and hung parts and is dragged along. A slow car (user, 31 December 2026: it only slid them along) takes their balance instead, `pressed()`: they stagger, fall away from the bumper and are hurt; below .6 m/s nothing happens. Whoever lies in front of a car slower than `CREEP` goes under it (`under()`: collider without LAYER.CAR until the car is off them), and each wheel that rolls over hurts and bumps the car. The heaver never goes under. Tests: test/mobs/phys.js, car.js, creep.js, drag.js, density.js.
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

## Instant camera (2026-12-29)
- `src/mods/photos.js`. Things: `snapper` (state.left, state.tm = self-timer), `filmpack`, `photo` (state.k = name of its picture, state.t, state.s = what is on it). A fresh photo is mounted on the camera in the slot `out`.
- The picture is one more drawing of the world, made at the end of the frame by whoever pressed the button, 720 px, read back without waiting, then coloured and shrunk to a 400 px JPEG (about 40 kB). Things only carry the name. Pictures lie in IndexedDB (`pepi-drive.photos`, the newest 240); `G.save.photos` lists the names of this trip.
- Online: net messages `{ t: 'pic' }`. A guest sends the picture in parts of 3400 characters, the host passes it on whole; who lacks one asks for it (`want`). The host takes only names it has heard of, and only things that look like a JPEG.
- Photos are sold at the hole in the casino (scrap.js `cheap`), at full price; the depots only buy scrap, and to the grinder a photo is worth 1. `PAY` says what the casino gives for who is on it; each sale of the same makes the next one cheaper (`G.save.sold`). `G.mobs.dazzle` is what the flash does to zombies.
- Through a windscreen the flash is almost off: it would only light up the dirt on the glass.
- Album in the menu, six photos on the last page (death.js `stuck`).
- Tests: test/items/photos.js (`&part=take | timer | night | end`), test/items/photos-save.mjs, test/net/photos.mjs.

## Developer page: preview and undo (2026-12-29)
- `src/mods/peek.js`: while the mouse is on a name in the list, the thing turns beside it. Built by its own model function from a `ghost` (no entity, no body, nothing sent), drawn on a small stage of its own and read back without waiting; shaders are made in the background first. Cars get their factory parts, the motorbike its kit, creatures a second `Herd` that borrows the shapes of the first (`herd.use()` says whose bones the shader reads).
- Undo in `src/mods/dev.js` (`brought`, one list per player, kept by the host): Z on the page, Ctrl+Z or Cmd+Z while playing. A car goes with everything on it, whoever sits in it is stood beside it; a part that went into your car is swapped back. `rebuild` makes a new car, so it also has to put the new one into these lists.
- Check: `node test/peek.mjs out` (`sheets`: a picture of every single thing).
- **Gas bottles** (user, 31 December 2026: "if it is not empty, it should just explode"): `bang` in breaks.js. A bullet, a heavy blow or a hard crash, loose or welded to a car; others close by follow. A 2 m drop is harmless, a knock on the top still makes a rocket of it, an empty one dents. The blast is `blow` in situations.js. Test: test/vehicles/gas.js.

## Standing still (1 January 2027)
- `walk` in player.js: without a key nobody moves against what is under them (`still`), on a car they keep their place on it (`p.stand`). Before, the pressing down of the controller turned sideways on a slope: 25 mm a second on a car roof. Steeper than `footing` .5 (60 degrees) one slides, as before; so does a car that brakes hard under you.
- Known: whoever jumps onto a motorbike pushes it about for a second, it is so light. Test: test/items/stand.js.

## Cigarettes (1 January 2027)
- `cigpack` in items.js, `src/mods/smokes.js`. One packet lies by the first car of a new trip, others among the toys, in tills, offices, bedsides and luggage. What is burning is no entity: `state.cig` (1 to 0) on the satchel, so hands stay free and it is saved and sent. It helps a little against being tired.
- `mouthOf(who)` in cast.js: the corner of the mouth, measured on the skin. Smoke of somebody in a car moves with the car.
- Tests: test/items/smokes.js, test/net/smokes.mjs.

## Puddles and scuffs (2026-12-31)
- `G.items.puddle(from, colour, dt, rate)`: `from` is where it drips, not where it lies. It looks for the floor itself (ground, buildings, fixed furniture; never cars or loose things), tilts with it, stops growing at an edge and goes when that floor goes. Do not work out a height with `G.height` for this: it knows nothing of the floors inside buildings.
- Scuffs of thrown things and window swings: `mark` in passengers.js, picture `scuffTex` in art/passengers.js. Size and stretch come from how hard and how flat the blow was; under 0.12 nothing stays. Only on things that are fixed.
- Check: `QUERY=?seed=724859447 node test/shot.mjs test/items/spots.js <out>`, look at `leak`, `marks`, `close`.
