# Fighting, the gorilla, rivals, surprises

**Rule: the click is answered in the frame it happens, on every computer. The host decides what it did.**

- `src/mods/combat.js` (`G.combat`): `targets(p, dir, reach, cone, max)` is the one place that says who a blow reaches (a cone in front of the eyes, walls block it). `fling` is the visible shove. Kick (right click, not while holding a gun or an ordinary thing), G held throws a weapon, hit mark, `jolt` for the camera. The camera gives way and returns; aim is never moved.
- `src/mods/items.js`, melee: `click()` is local (picture of the weapon: `sw`, system `swingView`), `begin/swing/strikes/land` run on the host. Order of three: right, left, down on the head (x1.35 and a big shove). `LANDS`, `AGAIN` and `long()` set the timing. Clicks during a swing are kept, a held button repeats. The real body still follows the arc, so props and doors get knocked about.
- How long a weapon lasts: `wear` per blow in MELEE divided by `LASTS` (6). A blow beyond `SNAP` newtons used to break it at once, that was every second or third blow against a car or a wall; now it costs .9 / LASTS of its life. What used to snap on cars pays a fixed price per blow there (`CARRIED`): sledge 26 blows, bat 65, fire axe 60.
- Fists: `pockets.js`. Triggers: `guns.js` (early clicks kept .22 s, a hair's breadth past a zombie counts, `G.marks` = extra things that can be hit, e.g. a driver behind glass).
- `src/mods/gorilla.js`, `src/art/ape.js`: sits by the road, warns once, charges, rides on the roof and tears parts off. Eats what a player drops or throws; bananas calm it longest. Braking and swerving shake it off.
- `src/mods/rivals.js`, `src/art/raider.js`: an ordinary car whose `G.driver` is a small brain: chase, level, ram, steal the best thing off the roof or out of the boot, away. Shoot the driver or wreck the car: it is yours. Sitting down in seat 0 throws the driver out.
- `src/mods/surprises.js` (`G.surprises.start('gorilla' | 'rival' | 'horde' | 'drop' | 'wheels')`): one every 3.5 to 6 km, the first after 3.6 km, each kind from its own distance on (`from`), never the same twice in a row, not near stops or the machine. Tests: set `G.surprises.off = true`.
- Checks: `node test/net/fight.mjs <out>`.
- Creatures are introduced one at a time (`CURVE` in mobs.js), because the user met ten kinds in ten minutes: dawdler from the start, napper 4.5 km, pilfer 9, skitter 14, limpet 21, trundle 29, heaver 38. Surprises follow the same idea: drop 3, wheels 6, horde 8, rival 11, gorilla 18.

## Guns, new (2026-12-27)
- The user found the old ones no fun and pointed at the guns of Arena. Models in `art/props.js` follow those shapes in worn steel and wood; the ids are the old ones (`deskpistol` is the heavy pistol, `sewinggun` the submachine gun, `ranchcarbine` the assault rifle, `drainpipe` the sniper rifle), new are `pumpgun` and `twinbarrel`. All numbers: `GUN` in `items.js`. Third kind of ammo: `s`, shells.
- `src/mods/gunview.js`: in first person the drawing sits in front of the eye and moves by springs; the physical body still trails behind and is only seen by others. Also flash, lines, sparks, holes, cases, scope.
- `src/mods/guns.js`: `boom` is what the shooter gets in the frame of the click; `fire`, `bullet`, `land` run on the host. `spread` hangs on the number of the shot, so all computers draw the same pellets.
- Twists: both barrels into the ground are a jump; shots from a car push the car; bullets break the windows of other cars; the pump gun loads shell by shell and can fire in between.
- Loading (2027-01-01, the user: "make them good quality with mag changing"): `src/mods/reloads.js`. The host only says when (`state.re`, seconds from `reloadTime`); every computer plays a script of the same length for every gun it sees, also on a mount and in the hands of others. Pieces are cut out of the gun's own mesh at run time (`PIECES`, boxes round its loose parts), what it lacks (cartridges, clip, speedloader, pistol magazine, feed tray) is `art/things/gunbits.json`, made by `gunbits` in `tools/forge/make/guns.py`. Before and after a script the gun is one mesh again.
- A script's `T` and `reload` + `dry` in `items.js` must be the same; `test/items/reloads.js` says so if not. Hands: a hold is written in the coordinates of the gun at rest and turns with its piece, so a hold on something turned round (open drum, lifted bolt) has to be thought turned back. To see it: that test makes strips of nine pictures per gun (`ONLY`, `WAYS`, `FROM = 'side'`).
- Bolts and the pump after a shot are scripts as well (`CYCLE`), and throw the case out. Sounds `re_*` are not sent: each computer plays them with its own picture.
- Checks: `sh test/places/run.sh test/items/guns.js <out>`, `test/items/reloads.js` the same way, `node test/net/guest.mjs <out>`, `node test/fast.mjs test/net/reload.mjs`.

## Your own hands and the kick (1 January 2027)
`src/art/ownlimbs.js`: hands, sleeves, watch and the kicking leg are cut out of the figure you chose, in small steps, kept afterwards. Until that is ready the old pair is shown. Bones, grips and the timing of the kick are as before. Choosing a Pepi for the first time costs one frame of about 100 ms: loading the figure (cast.js, flesh.js), as it was.
Marks on your own arms (`src/mods/bruises.js`, `MARKS` in ownlimbs.js): every loss of health leaves a bruise, teeth (the dead) or a burn, as much as was lost, and all together never more than what is missing to 100. Seen only by yourself. Hunger and thirst leave none.
The kick you see yourself (`kick` in ownlimbs.js) swings up from below with a leg of 1.46 m, longer than the figure's (user: it looked too short). Keep the hip low and the knee nearly straight, else the thigh fills the picture. What the kick reaches is in combat.js and did not change.
Zombies on the road: `populate` in mobs.js keeps groups 8 m from the middle, also those round a house close to the road. 7 in 100 walk there alone, on purpose.

## Punches and kicks others can see (2026-12-29)
- Event `strike` (player, 1 left fist, -1 right fist, 0 foot), sent to everybody (PROTO 26). `strike()` and the poses are in art/people.js. The own body shows them too, so mirrors do; the leg in the first person view is in `G.ownHands`, which mirrors leave out.
- Checks: `test/mobs/blows.js` (strips of pictures), `test/net/strike.mjs` (two players).
- The double barrel has a real hinge since 2 January 2027: round shoulders behind the barrels, a bar below them, solid between the barrels. Hinge in `guns.py` at y .092, z .026; the numbers of its pieces in reloads.js are counted from there, so change both together.
- **Peaceful** on the developer screen (`G.dev.peace`, friends too: `devpeace`): all sags, gorillas and raiders go, nobody new comes (`G.mobs.auto` is false then, `foe` in surprises.js). Creatures brought by hand stay (`e.keep`). The machine still comes. Something new that attacks has to be added to `calm` in dev.js. Check: places/peace.js.
Loading a gun sounds from the tapes `re_*` (out, slip, in, up, back, home, shell, open, shut, lid, belt, rip, tap, drop). A new gun picks from these names.
