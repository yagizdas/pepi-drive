# PEPI: Drive, module contract

First-person, physics-first road trip through a wasteland run by leftover robots. Dry, absurd, lonely, funny. One HTML file, three.js + Rapier, 1-4 players. Read `src/core.js`, `src/player.js`, `src/lib.js` first: they are short and they are the API.

## Rules for everybody
1. **Original work only.** This is our own game in the road-trip survival genre. Do not reproduce any existing game's or film's vehicles, characters, robots, item names, map, textures, logos, sounds or text, and no real car brands or recognisable real models. No "same thing with small changes" either: start from the function and draw your own shape, name and colours.
2. You own only the files named in your task. Need something from another module? Use the events and state below. Never edit core.js, player.js, input.js, hud.js, lib.js, main.js or someone else's file; report the wish in your final message.
3. A file in `src/mods/` is loaded automatically and registers itself with `define()`, `system()` and `on()`. Do not import another mod: talk through `G`, `emit`/`on`, tags and state. Shared art lives in `src/art/`. Everything must still boot when other mods are missing (`MODS=yours node test/shot.mjs ...`).
4. The host simulates. Change the world only in `fixed`/`act` when `G.host`; put everything that must survive saving or be seen by guests in `e.state` (plain JSON) and call `touch(e)`. Visuals are derived from `e.state` in `frame`, so a guest who only receives state sees the same thing.
5. Words on screen: none by default. Show it with models, lights, needles, sounds, wobble. Text belongs on objects (signs, labels), short, English, funny. No stat numbers in the UI, ever.
6. Metres, kilograms, seconds, y up, **+z is forward along the road and forward for vehicles, +x is the driver's left**. World positions are local: add `G.origin` for absolute ones, and handle `on('rebase', (dx, dz))` for any position you store yourself.
7. Cheap: merge geometry (use `kit()`), share `MAT`, instance repeated things, no per-frame allocation in hot loops, target 60 fps on a laptop with everything loaded. No textures from the network; canvas textures are fine.
8. Test in the real page with `test/shot.mjs` (put your scripts in `test/<yourmod>/`), LOOK at the screenshots, and fix what looks or behaves wrong before reporting.

## Shared vocabulary
**Tags**: `part` (car part), `tool`, `melee`, `food`, `drink`, `can` (holds fluid), `junk`, `cargo`, `loot`, `round` (can be fitted as a wheel), `light`, `nograb`.

**Fluids** (`state.tank = { cap, mix: { petrol: litres, ... } }` on engines' cars, cans and anything that holds liquid). Kinds: `petrol`, `diesel`, `bio` (chip fat), `oilThin`, `oilThick`, `water`, `coolant`, `pee`, `acid`. Pouring moves litres in proportion to the mix, so contamination is real. Helpers, provided by vehicles.js on `G.fluid`: `total(tank)`, `pour(from, to, litres)`, `share(tank, kind)`, `color(tank)`.

**Wheels**: any item with tag `round` has `def.round = { r, w, grip, bounce, lumps, hp }` (radius, width, 0..1.2 grip, 0..1, 0..1 out-of-round, wear). Real tyres and silly substitutes use the same numbers.

**Car** (`def.parts` true, tag `car`): `state = { body, paint, tank, oil, cool, dirt: 0..1, rust: 0..1, km, gear, on, lights, faults: { id: 0..1 }, cargo }`. Children are mounted entities; slots: `wheelFL wheelFR wheelBL wheelBR` (more on odd vehicles), `engine battery radiator alternator hood trunk doorL doorR doorBL doorBR seatL seatR seatBL seatBR bumperF bumperB lampL lampR exhaust mirror roof bed`. Slot anchors: `G.cars[bodyId].slots[name] = { at, rot, fits: 'tag or size class' }`.
Seat 0 drives.

**Surface zones for hands-on work**: meshes carry `userData.zone` (slot or panel name). `player.look` = `{ e, d, p, n, mesh, uv, zone }`.

**Faults** (`state.faults`): `battery`, `plugs`, `belt`, `radiatorLeak`, `fuelFilter`, `alternator`, `puncture:<slot>`, `oilLeak`, `starter`, `fuse`. vehicles.js sets them (rarely) and makes the car suffer; work.js owns the repair minigames and clears them with `emit('repair', car, faultId, quality 0..1)`.

**World** (world.js): `G.height(absX, absZ)`, `G.roadX(absZ)`, `G.roadW`, `G.biome(absZ) => { id, next, k }`, `G.surface(absX, absZ) => 'road'|'sand'|'mud'|'salt'|'grass'|'snow'...` with `G.grip[surface]`, `G.weather = { kind, rain, dust, wind, night, temp, wet }`, `G.day` 0..1. World emits `chunk(index, absZ0, absZ1, rng)` when a 128 m stretch appears and `unchunk(index)` when it goes.
**Places** (places.js) listen to `chunk`, flatten ground through `G.flat.push({ x, z, r, y })` (absolute), and spawn loot with `G.loot(tableName, pos, rng)`.
**Money**: `G.bank` (number) changed only by `emit('money', delta, pos)`; cargo.js owns it.

**Events**: `spawn remove mount unmount grab drop throw sit stand step hurt death rebase chunk unchunk repair fault crash(e, speed, p, other) splash(p, kind, litres) noise(p, loudness 0..1, by) hit(target, dmg, dir, by, weapon) money weather milestone(km)`. Anything loud emits `noise`; mobs listen.

**Sound**: `G.sfx.play(name, pos, vol, pitch)`, `G.sfx.loop(name, () => pos)` returns `{ set({ vol, pitch, load }), stop() }`. Call with a sensible new name whenever you need a sound and list the names in your final report.

**HUD icons**: `G.hud.addIcon(name, svgPath24x24)`.

**Keys taken**: WASD move/drive, Space jump/handbrake, Shift run, Ctrl or C crouch, E main action, F sit/stand, G drop, Q/Z lean, R rotate held, mouse 0 grab/use, mouse 2 throw, wheel distance. Free for mods: X (relieve yourself), V (horn), B (lights), H, T, 1-4, Tab.

---
# Version 2 (read this too, it wins over everything above)

State of things: every module exists, the whole game boots without console errors, but the authors were cut off before testing together. Backup of that state is not in git: **never leave a file broken; make small edits and keep `node build.mjs` working**, other people test the full game while you work. Do not print big files; use grep/sed ranges. Take few screenshots and look at them.

Decisions by the owner:
- **The machine makes the world.** What looks like procedural generation is really a machine at the front that is still laying the road, the ground and the scenery, step by step, visibly. It starts 20 km ahead and keeps going. Early cars cannot catch it, better ones can, and one can even overtake it and drive on into what has not been made yet. There, things get mystical.
- **Death matters.** The dead become a ragdoll that friends must carry, seat or tie to the car, and wake with a rare serum. All dead = the trip is over. The dead choose at any time between watching through a friend's eyes and *Limbo*, a climb out of a well to the light (alone it starts by itself).
- **Players can hurt each other.** Melee, throws, cars.

### Ownership now
| who | files |
|---|---|
| edge | mods/goal.js, art/goal.js, mods/world.js, art/nature.js |
| beyond | mods/beyond.js, art/beyond.js |
| death | mods/death.js, art/death.js, mods/net.js, mods/save.js, art/people.js |
| limbo | well.js, mods/limbo.js, art/limbo.js |
| cars | mods/vehicles.js, cardata.js, art/cars.js, mods/work.js, art/work.js, mods/passengers.js, art/passengers.js |
| stuff | mods/items.js, art/props.js, mods/mobs.js, art/mobs.js, mods/sound.js, mods/needs.js |
| stops | mods/places.js, art/buildings.js, mods/cargo.js, art/robots.js |
| lead | core.js, player.js, input.js, hud.js, lib.js, main.js, style.css, template.html, build.mjs, test/shot.mjs |

### New interfaces
- `G.edge = { z, speed, stopped, past(absZ) }` from goal.js. `z`: absolute z where the made world ends (number, always present, 20000 in a fresh trip). `past(absZ)`: metres beyond the edge, negative before it. Guests read the same numbers. Events: `edgeNear` (first time within 700 m), `edgeCross(p, out)` (out true: left the made world, false: back in it).
  Physics beyond the edge is unchanged: `G.height` and the ground colliders are the same as if the world were made. Only what you see differs.
- `G.beyond = { k, depth }` from beyond.js: `k` 0..1 how strange it is for the local player, `depth` metres past the edge.
- `p.dead`, `die(p, why)`, `revive(p, pos, hp)` in player.js (host only; net.js mirrors them). Events `death(p, why)`, `revive(p)`, `gameover()`. Living-only code must skip `p.dead`.
- `G.death = { body(p) => the ragdoll entity or null, mode: 'eyes'|'limbo', setMode(m) }` from death.js. The ragdoll is an entity `body`, tag `body`, `state.of` = player id; sat in a car it is mounted on slot `seat:<i>`, tied on elsewhere on slot `tied:<n>`. `taken(car, i)` in player.js covers both players and bodies.
- `G.limbo = { start(p), stop(), active }` from limbo.js; reaching the light emits `limboWon(p)`, death.js then revives. While active it sets `G.view = { scene, camera }`, which core renders instead of the world, for this player only.
- item kind `serum` (items.js: model, loot, prices with cargo.js); death.js handles the injection when somebody looks at a `body` holding it.
- `G.rules.friendlyDamage` is 1.

### Owner's decision: the machine never stops
The edge moves on at a constant 45 km/h of game time, also while players loot, repair, sleep or are dead. Breaks cost ground. No rubber band, no cap. When it comes into rendering range of a living player it eases down to about 10 km/h, so one can watch the world being built; past the edge it also follows at about 10. `G.edge.stopped` is always false.

### Owner's decision: cars
Top speeds span 40-180 km/h; 180 is the ceiling and only an extremely upgraded car reaches it. The first car is random in every new trip (body, frame, parts, handling, paint), always drivable, top speed about 40-80.

### The ending: "The Roll" (beyond.js)
About 7 km past the edge the horizon curls up into an immense roll of road. Inside, its layers show the trip the players really drove, and they cause the three odd moments that happened to them before km 8. At the core the second machine sleeps; starting it begins the next world. Cosmic in feeling, our own in every image and sound: no scene, prop or music from any film. beyond.js keeps its data in `G.save.beyond`; save.js must store it.

---
# Version 3: everything is physics (wins over everything above)
The owner played it and said: moving things by hand is missing, and every part must be a connected piece that gives way according to the force of the crash. Stay in the browser (no Roblox). Still our own original game: own vehicles, creatures, robots, places, images and sound.

**Rule of thumb: nothing teleports, pops off or opens by itself. A measured force, a joint or a hand did it, and the player saw why.** Three states for anything attached: bolted (`mount`), hanging (`hang`, a real jointed body that swings, drags and rattles), free.

New in core (lead owns src/core.js, src/player.js, src/bonds.js):
- `impact(e, forceN, other, { col, otherCol, dir })`: measured contact force, one event per touching pair and step, for every moving body. `def.feel` = threshold in N (default 4 x weight). `other` is null for terrain. Impulse = force / 60. Use this, not guesses from speed.
- `src/bonds.js`: `hang(part, to, { at, own, axis, min, max, spring, rest, damp, strength, slot })`, `unhang(part)`, `hanging(to, slot)`, `swing(part, angle, spring, damp)`, also on `G.bonds`. Hinge axis given, 'fixed' for stiff, nothing for a ball joint. Bonds wear by force and tear by themselves. Events `hang(part, to, slot)`, `unhang`, `tear(part, to, slot)`. `e.state.hang` tells guests.
- Hands: `Mouse0` on something light and loose picks it up as before; on anything heavy, bolted, hinged or alive it tugs the exact point: `p.tug = { e, root, at, d, f, p }`, 750 N at most. Events `tugged(p, e)`, `tug(e, p, forceN, dirVec)` each step while pulling, `letgo(p, e)`. Tag `notug` forbids it. `tug(p, e, point)`, `letGo(p)`, `canTug(e)` in player.js. Guests ask `{ e, id: 'tug', arg: [absX, y, absZ] }` and `{ id: 'letgo' }`.
- Keep hanging bodies cheap: parts stay bolted (no own body) until loosened; let bodies sleep; no more than about 30 live joints near the player. Never set velocities by hand on something that a joint or solver holds. No unexplained launches: overlapping bodies must not collide until clear.

**Owners now** (5 agents, nobody else): cars = vehicles.js, cardata.js, art/cars.js, work.js, art/work.js, passengers.js, art/passengers.js. death = death.js, art/death.js, net.js, save.js, art/people.js. things = items.js, art/props.js, mobs.js, art/mobs.js, needs.js, sound.js, new mods/handview.js + art/hands.js. places = places.js, art/buildings.js, cargo.js, art/robots.js, world.js, art/nature.js, goal.js, art/goal.js. beyond = limbo.js, art/limbo.js, beyond.js, art/beyond.js.
**Working rules**: small edits, `node build.mjs /tmp-of-yours` must always succeed, never leave a file broken. Tests in test/<area>/. Rewrite docs/handoff/<area>.md every time a point is finished, so work survives a sudden stop. Print little, look at few screenshots but do look. Run one browser at a time and never run watch loops. Start no agents of your own. Final report under 35 lines with measured numbers and what is NOT done.

Note: `p.tug.strain` (N) is above 0 only while the pulled thing cannot follow the hand (stuck, latched, bolted). Use it, not `force`, to decide what bends, unlatches or tears.
