# The gritty look, window shooting, welded scrap (24 December 2026)
**Look** (`src/look.js`): the user chose "gritty", toned down a little. Models have no UVs: `dress(material, kind)` lays photo textures (`src/tex`, CC0, credited) over them in object space. Kinds: paint, metal, scrap, matte, skin, rubber, wall, pave, prop. `present()` is the last pass over the picture (grain, vignette, haze). The picture is drawn with 900, 1200 or 1440 lines (menu: Picture, `LINES` in menu.js, `sizeFor` in look.js) and stretched to the screen; fewer lines look blurry. `lines` in the saved settings marks a choice made since 25 December 2026; older ones are ignored because the setting did nothing then. Contact shadows are drawn at half size (`TOUCHF`) and smoothed in the last pass; without the smoothing every near surface gets speckled, which the user found hard on the eyes (25 December 2026). Ground bumps (`gE`) are measured in the texture, not with `dFdx`, which made 2 x 2 pixel blocks. The HUD style is at the end of the file. Text is written in capitals by CSS, so tests that read the screen must ignore case.
**Zombies**: `src/art/corpse.js`, but `dawdler`, `heaver` and `napper` come from Blender (their size: `SIZES` in dead.js, body boxes `WIDE`, voices `TONE` in mobs.js; the heavy one loses limbs less easily; pilfer, skitter, limpet and trundle are still the old ones): `tools/forge/make/dead.py` writes `src/art/dead/<name>.json` (never edited), `src/art/dead.js` reads them. Two looks, a man and a woman (`guise`, from the id, so friends see the same). User: no story and no props, it has to look well made. So photographed skin and cloth in their own colours, head nearly life size, 2048 px. What made them look cheap: repainted or blurred textures, big heads, tubes as props. `BROKEN` in art/mobs.js bends each look out of shape on top of walking.
**Limbs off**: `state.cut` is a bitmask (1 head, 2 3 arms, 4 5 legs = bone >> 1). dead.js measures the opening in the net and sets a raw end on both sides, only seen when cut. Rules in mobs.js (`sever`, `tear`, `limbAt`): an arm or leg by a strong hit there, the head only when it kills, more when run over above 10 m/s. Each missing arm makes his blow softer. One leg can go while he lives: he hops on (`hop` in art/mobs.js) at .62 of his speed. Sounds: `DEAD_SAYS` in mobs.js, tapes `dead_*`, `gore_*`.
**Blood** (`src/art/blood.js`): liquid, user: no balls. Drops with a tail, eight shapes of stain on what stays (floor, wall with runs), spurts in beats from a stump, a pool that grows under the dead, dry after 15 to 45 s, gone after 70. Every page makes its own from `cut` and `dead`, nothing is sent. The other six kinds bleed the same way.
Pictures: `sh test/mobs/run.sh dead <out>`; rules: `test/mobs/tear.js`.
 The playable characters are the user's own people: textured only, never replaced.
**Shooting from windows** (`src/mods/guns.js`): right click aims (`p.aimK` 0..1, less spread, zoom). In a car it also leans out (`G.guns.out`). Firing from inside breaks the car's own glass (`ownGlass`). Guns are put down with G; right click no longer throws them.
**Welded scrap** (`src/mods/weld.js`, `src/art/weld.js`): hold a scrap plate, look at nose, tail or side, hold E. `car.state.weld = { n, t, l, r }`, 0..3 each. Less crash damage from that side, harder ramming (n), spikes from layer 2 on hurt clinging zombies (l, r), hard crashes can tear a layer off. The nose and side meshes have no colliders of their own.
**Tests**: `node test/net/fight.mjs [out]` (guest shoots from the window and welds).
**Ideas agreed but not started**: rival cars, rare road surprises, tuning.
**Speed** (25 December 2026, M4, 1200 lines). Nothing in this list may change a picture: old and new were compared value by value on the same frozen frame.
- *Aiming* (`src/quick.js`): the eye's ray used to be tested against every triangle of every car around, 2.4 to 3.4 ms a frame. Boxes around every 24 triangles leave out those it cannot touch: 0.2 ms, the very same hits (`test/places/aim.js`, also on bent metal; the boxes follow `position.version`, so set `needsUpdate` when moving points).
- *Lamps and sun* (`lights_fragment_begin` in look.js): lamps that are off are skipped whole in every shader, and surfaces turned away from the sun work out neither its light nor its shadow. With shared corners: graphics time -29 % driving, -21 % at the start.
- *Shared corners* (`weld` in quick.js): scenery, creatures and hands keep every corner once. The models have an index now; code that needs separate triangles calls `toNonIndexed()` (`plain` in world.js does).
- Edges are sampled 2 times on Fast and Balanced, 4 times on Sharp (`edge` in look.js); the ground reads puddle, crack, pebble and rock textures only where they show.
- *Tried, no gain on the M4, taken out*: skipping photo reads of near-zero weight, skipping the sand under the asphalt, drawing the ground last, a smaller format for the contact shadows, corner sharing for car parts (1 %). Glass drawn once instead of twice gains .1 ms of processor time but changes a few pixels.
- *What is left while driving*: ground about a third, the two last passes a fifth, windows an eighth, receiving shadows an eighth.
- *Measuring*: `test/places/bench.js` (one scene at a time, nothing else running). Single runs differ by 10 % because the chip changes its clock; compare two versions inside one page, in turns, and look at the ratio.

## Clouds and weather far away (26 December 2026)
- **Clouds** (`puff` in `src/art/nature.js`): one map of fair weather clouds 900 m up. The sky draws it in six slices (dark flat bottom, lit round top); everything lit by the sun gets its moving shade from the same map (`SHADE`; cars and people do not). `uDrift` starts over every 6 units, so anything that uses it must repeat after 6. How many there are changes every few minutes, from the clock and the seed: the same for everybody.
- **Before weather arrives** the sky closes slowly (`coming` in `weather()`), the light goes down with it and the fair clouds get fewer.
- **The front** (`makeFront`): everything in it is measured in metres, so it grows while it comes closer. The foot fades into the haze, the top into clouds. No thin stripes: rain far away is a soft veil.
- **Cost**: about 0.4 ms a frame at 1200 lines on the Mac it was made on. Reading the noise with `textureLod` instead of `texture2D` is what made it cheap (it was 1.5 ms).

## The main screen (src/mods/lobby.js)

- One evening that never stops: `HOURS` goes from sunset over dusk and night to first light in `LONG` seconds and round again. `SHOTS` are four slow camera moves with a short fade between them; the character page always uses the first.
- `G.lobby.at(shot, hour, seconds)` freezes a moment, for pictures.
- The machine on the horizon stays a silhouette: only wires, sparks, smoke and a lamp, never a face or parts one can make out.
- Nothing moves for people who asked their computer for less movement.
- Kilometres (src/mods/far.js) do not count while developer mode is on.
- Hands on long guns: `cradle` in src/mods/handview.js puts the left hand under the barrel and moves it with the pump.

## Fog with a body (27 December 2026)
- `src/art/fog.js` draws it, `src/mods/fog.js` decides how much (`G.fog`). Settings: Fog, Volumetric / Normal / Off, on each computer by itself.
- One see-through mesh in the scene. When its turn comes, everything solid is drawn: it takes the depth so far, walks through two or three copies of one 48³ pattern at half size (a third on Fast) and lays the result over the picture. It is sorted as if it stood 14 m in front of the eye, so glass, rain and dust near you stay in front of it. Glowing things with a high `renderOrder` far away would shine through: multiply them by `G.fog.through(place)`.
- Only the big picture has it. Mirrors get the plain kind; `before` and `after` swap the two.
- The last pass adds dust and a pale sky to what is far away. It asks the fog first (`tF`, `uPlain`), or hidden hills would come back.
- The order of see-through things while the fog is on: `sort` in src/art/fog.js. Windows and lamps farther than 14 m come before the fog whatever their `renderOrder` says, and so does anything with `userData.behind` (smoke of the train) in thick weather.
- Weather fog never thins out below half (`.50` in `way=`): with real holes in it, dark things like rails stand out 40 m away.
- How thick: `BANK` in src/mods/fog.js. A `//` comment in the middle of a long line switches the rest of it off; that has cost an hour here.

## How fast it is (2026-12-29, M-series Mac, 1200 lines)
- Processor: 2 to 5 ms a picture, everything included. Graphics: 7 to 18 ms, the depot is the dearest. Drawing the world is most of it; contact shadows, fog and the gritty pass together about 2 ms, the shadow map under 1 ms, painting things that end up hidden next to nothing. 900 lines instead of 1200 take half the time.
- So `src/mods/smooth.js` draws fewer lines when the graphics chip cannot keep up (`G.ease`, down to 62 %), and all of them again when it can. It leaves slow processors and 30 Hz screens alone. Test: `test/smooth.js`.
- `test/places/ab.js` compares settings back and forth (`&steps=1` each step of the picture, `&over=1` how often a pixel is painted). Single measurements differ by half, because the chip changes its speed: only compare like this.

## What a thing is made of (29 December 2026)
Small things (`src/art/props.js`) used to get wood grain whenever they were brown, so bread, bricks and gold looked carved. Colour decides nothing any more: the kit a piece is built with does.
- In `prop(id, …, ({ wood, plastic, paint, metal, chrome, gold, rubber, cloth, leather, paper, stone, china, crust, peel, husk, flesh, wet, foam, matte }) => …)` take the kit of the right material. A colour made with `wood()` goes to the timber kit by itself, the grain runs along the longest side.
- New finish: name at the end of `FINISH` in look.js (32 at most, the order is the place in the atlas), roughness and metalness in `FIN` of props.js, a branch in `KIND.prop`.
- Things without the atlas: `MAT.plastic` (batteries, cans), `MAT.part` (engines and car parts: old paint, oil, rust), `MAT.foam` (sponges). `MAT.matte` has a cloth weave, so it is for seats and cloth. `KIND.board` is the old guess by colour, only for the train and the parachute box.
- Bumps are only worked out within about 4.5 m. `test/places/bench.js` before and after: same time in `start` and `depot`.

## Things modelled in Blender (30 December 2026)
Small things, engines, gearboxes, exhausts, batteries, radiators, wheels and cargo are no longer put together in code. `tools/forge/make/*.py` models them, bakes them down and writes `src/art/things/<name>.json`. How to make or change one: `tools/forge/README.md`.
- If a file with the name of a kind exists it is used, otherwise the old drawing in `props.js`, `cars.js` or `extras.js`. So the old drawings stay: they still give the hull, the balance and the mouth, and taking a file away brings them back.
- `src/art/looks/<family>.js` says which file a state shows (half eaten, open, lit), its tint, and what is drawn on top (a liquid, a flame).
- A car with its own version of a part: `OWN` in `cars.js` (`exhaust_stack` on the trucks).
- After baking, run `node tools/forge/squeeze.mjs` once: about an eighth smaller, every file only once.
- Look at a thing in the game: `node tools/forge/hold.mjs out.png kind +kind !kind` (in the hand, on the road, broken). A hand beside it: give it a line in `HANDLE` of `handview.js`.
- When things break, `fine()` in `breaks.js` halves triangles and the halves share their corners: never move the corners afterwards, or lids turn into spikes.

## Paint, glass, chrome and cloth of the cars (31 December 2026)
- `SHEEN` and `PANE` in look.js: paint has a coat of lacquer that mirrors sky and ground (cars themselves: the panel skin in mods/work.js), glass is clear from the front and a mirror from the side. `MAT` has `chrome`, `cord` and `carpet` besides leather, cloth, plaid and wood.
- Leather, walnut, carpet, wool and corduroy come from two pictures with a surface in each colour channel: `src/tex/hide.jpg` and `rug.jpg`, packed by `tools/forge/fabrics.py`.

## Who can go on the trip (31 December 2026)
- `CAST` is ten Pepis first, then the people of `src/art/crowd.js`; the menu shows the new people first and the Pepis as a group of their own. The place in CAST travels to friends and is kept as the choice: never put anybody in between.
- **Pepis** keep their files; `src/art/flesh.js` gives them pores, wrinkles, weave, leather and hairs in the shader, meant to be far too real. Everything is measured in the rest pose (attribute `rest`: place and kind). Fine bumps fade with distance, or they sparkle.
- **New people** have their own joints and long legs. Anything that puts a person somewhere takes `who`: `seatRoot(at, k, who)`, `eyesOf(who)`, `rigOf(who)`, `buildOf(who)`.
- **Mouths** (31 December 2026): `figure().say(0..1)`, driven by `o.talk` in people.js, which is the level of the voice chat (net.js). A 16th bone, the jaw, hangs on the head; `jawed` in cast.js decides what goes down with it (chin, lower lip, whole tufts of beard, no moustache), `talks` in flesh.js draws the opening where the skin is now. New people need a line in `LIPS` (height of the line between the lips, corners, half width).
- **Flat things on the ground in fog**: anything long that lies on the ground and is see-through (tracks, tyre marks, footprints, puddles) needs `userData.land`, or it is painted on top of the fog.
- Scarves lie on the chest (`lay` in tools/forge/make/people.py). The two finished files were changed by hand in the same way.

## What stands in the landscape (31 December 2026)
- `SHAPES` in `src/art/nature.js` draws it, `src/art/cladding.js` says what it is made of: `k.as('wood', .3).box(...)`, everything after `as()` is that until the next one. Kinds and the meaning of the number (moss, tar, rust, whitewash, snow) are at the top of cladding.js. It travels in the attribute `aS`, so one thing of five materials is still one draw call.
- A new kind: name at the END of `AS`, a branch in `CODE`. Read pictures in there with `CT` (from three sides) or `textureGrad`: a plain `texture2D` in a branch is read for every pixel of everything. A material that shows only some kinds lists them (`made(...)`), a kind missing there shows its bare colour.
- `SHAPES[n]` is `[group, build, material]`. The group (`solid`, `small`, `leaf`...) also decides where a thing may stand and how early it fades; the third is only for a thing with a skin of its own (the pine).
- Knocked over by a car: `felled()` keeps where every corner stood, `downOf(name)` is the same skin for a single mesh. Signs and kilometre stones use that too.
- Budget: a thing may cost about 1.3 times what it did before the new skins; `made` in the output of the picture test lists triangles and how many stand there. `strap`, `tube`, `sheet`, `twig` are the cheap parts.
- The wires hang on fixed points of `pole` and `pylon` (world.js), panels turn everything above 1.9 m. `rock()` is a ball cut by planes: `cuts`, `flat`, `step` (layers).
- Pictures of all of it, before and after: `node test/places/nature.mjs <folder> <name> "where=scrub&sky=day,eve,snow,rain" [older name]`, frame time with `&bench=1`.

## Texture settings (2026-12-31)
- `src/texset.js`: mipmaps, filter, anisotropy and LOD bias for every picture on things, changed live from the menu. It hears of each picture through `needsUpdate` and sets the filters on the graphics chip itself, so `anisotropy` on a texture is only what three.js starts with: the setting (8 at first, never more than the chip can do) wins.
- Left alone: DataTextures (the noise `uN` is read at chosen mip levels), render targets, pictures without mipmaps.
- WebGL has no bias setting: the shader text gets `uBias` through two macros (`texture2D`, `textureGrad`), only in shaders that read `map` or `t_…`. So `texture2D` with a bias of its own as third argument does not work there; use `textureGrad` or `textureLod`.
- Developer menu: "Go to a land".

## Parachutes (1 January 2027)

`parachute()` and `collapse()` in art/parachute.js, for the airdrop and the SOS crate: after landing the cloth loses its air, drifts down beside the crate with the wind and lies on the ground in folds.

## Bridges (1 January 2027)
Shapes in nature.js, set up in world.js. The deck is one smooth surface along the road, no longer a box for every slab, so a car does not hop at the joints. The slabs that are missing or broken off stay as they are: the user wants the gaps. Piers and abutments are solid. Check: `test/world/bridges.js`.

## Ground in the light of lamps (1 January 2027)
User: "grainy with the headlights on, even with TAA". Not shadows: lamps shine along the ground, and there every grain of the made-up relief (`norm` of groundMat in nature.js) is either white or black. At night the relief is a fifth as strong.

## Edge smoothing (src/aa.js, 1 January 2027)
- Menu, `G.aa`: 0 off, 1 FXAA, 2 SMAA (both from three.js), 3 TAA, which everybody has since v0.3.2 (`taa` in the saved settings: an Off saved before that did not count as a choice). It works before the gritty pass. For TAA that pass is split (`ONE`, `TWO`): dust, haze and contact shadows need the distance and belong to each single picture, colours and grain come after the mixture. The moving film grain is off with TAA.
- TAA has no motion vectors. It works out where a spot was from its distance, in three ways: the land stands still, the four nearest cars take what is in their box along (`src/mods/steady.js`), and on foot what is nearer than .95 m moves with the eye. Something new that carries the player (a bigger ride, a train) wants a box there, or it gets soft while it moves.
- Measured by following 2500 fixed spots of the ground from picture to picture, 2560 x 1440 on Balanced: desert 3 to 7 m ahead 3.23 off, 2.69 FXAA, 3.15 SMAA, 0.93 TAA. TAA costs about 1 ms on an Arc A770.
- What makes the ground flicker is the ground: its pictures are rough down to the pixel and the made-up relief on top doubles it. Resolution, shadows and contact shadows have next to nothing to do with it.

## Rain stops at every roof (2027-01-01)
Rooms and the machine were boxes that keep drops out, all other roofs let them through. Now `lids()` in world.js casts rays down around the camera, one per half metre, at most 72 in a picture, and keeps the height of what they hit in a 64x64 picture (`LID` in art/nature.js). The drop shader hides everything below. It knows one height per place: under a bridge it is dry, on it too if something hangs above. New ground is known within a second, until then it rains there. Only LAYER.GROUND counts: no dry place under a car.

## The screen on the arm (1 January 2027)
- How far the machine is stands on a digital watch on everybody's left forearm, not at the top of the screen (asked for). The box is a Blender model (`tools/forge/make/wrist.py`); `src/art/wristbox.js` adds the strap and the whole face, print and screen in one picture (one canvas for everybody); `src/mods/watch.js` has the key (Tab, up only while held) and the numbers: how far the machine is, how far we have come (`G.far.trip`, the same as "This trip" in the menu).
- The strap comes out of the middle of both long sides and is the hull of case and arm, cut out of the real model (`slices`), so a new character needs nothing. `seat` looks for the place where it lies flat: all on skin or all on the sleeve, beside bracelets and another watch (`userData.at`: how far it moved). Hair on the arm is taken away under it (`shave` in cast.js). The arm of the eight travellers leans forward at rest (`off`).
- A held key repeats: every repeat of Tab needs `preventDefault` too (input.js), or the browser takes the focus and `blur` lets go of all keys.
- Own view: mode `watch` in `handview.js`. Friends: `p.watch`, bit 1024 of the flags (net.js), the arm of the figure goes up in `people.js`. Outside view and dancing: the same canvas lies flat on the screen.
- Check: gauges.js, net/dance.mjs.

## Hands under TAA (2 January 2027)
- "The arms twitch and bounce after running or jumping": bones and palms were smooth, the picture was not. TAA took everything nearer than .95 m as glued to the eye, but the hands lag, swing and land on their own, so their old picture was fetched from the wrong place. `G.steady()` now also says how each hand, or the thing held, moved as seen from the eye (`mine`, two entries), and the shader takes the nearer one (`uMine`, `uGrip` in aa.js). After stopping: .37 px of shaking before, .14 now, without TAA .11.

**Particles** (user, 2 January 2027: "never add these blob like particles"): no lit balls or polyhedra for dust, foam, blood or debris, not in test scenes and stand-ins either, it looks like a toy at once. Dust and smoke are soft clouds (`G.puff` in vehicles.js, `mist` in breaks.js; `puff` in cargo.js goes through `G.puff`), sparks are glowing specks, blood is liquid (art/blood.js).
