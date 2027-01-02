# The lands: ground, heights, what stands there, the road

Thirteen lands. Where to change what:

| what | where |
|---|---|
| sky, weather, sound, plants, grip of the nine old lands | `BIOMES` in `src/mods/world.js` |
| the four newer ones (`lava`, `seabed`, `burnt`, `forest`) and what is different in the old nine on new trips | `FRESH` and `AGAIN` in `src/terrain.js` |
| heights on new trips | `heights()` in `src/terrain.js` (`S`: one function per land) |
| ground pictures, colours, blending, asphalt | `LANDS`, `LAYERS`, `groundColor` in `src/art/ground.js`; the pictures are made by `tools/forge/lands.py` |
| plants and things of the new lands, far trees | `src/art/lands.js` |
| footprints and ruts | `src/mods/ruts.js`, depth in `soft` of `LANDS` |

## Old and new trips
`G.save.road` is the version of the ground. 5 = thirteen lands and the new heights, only for trips begun with it. Trips saved before keep 4 or less: the same order, heights and plants as before, only prettier surfaces. **Never change a height, a `grow` list or the order of an existing version: people's camps stand on it. Make version 5.** To check: hash the heights and the matrices of the plants for one seed before and after (seed 7, 30 stretches of 3 km, 12 places).
A guest gets the save in `hi`, before its ground is built. PROTO went up to 32 because an older game would build other ground.

Road 6 (1 January 2027, PROTO 36): the same heights as road 5, but trees and bushes come up to the road. `NEARER` in terrain.js has the orchard's rows from 7 m on; everywhere else `dress()` in world.js moves part of the plants closer (`close`, noise along the road, at least 4.9 m plus the size of the plant from the middle). Road 5 is untouched, down to the last plant.
Road 7 (2 January 2027, PROTO 47): the same ground as road 6. What grows beside the road goes on, thinner and thinner, up to some 330 m instead of ending at its last metre; hard things never stand in one another, in a pylon or in a pole (`plots` in world.js, test/world/clash.js). Older trips keep what stands where.

## Ground picture
- One texture array (14 layers, 768 px), one sampler. A pixel reads at most two kinds of ground of one land (`pick`), and a second land only where two meet. Do not add a third.
- Against pictures that come back every two metres (`lay`, `lay1` in ground.js): a slow noise over the land counts in steps, each step has the picture in another place and every second one turned; between two steps they melt together. All of it is fixed to the land. **Nothing about a picture may depend on how far the camera is** (larger ones far away, say): that draws rings that slide over the ground with the car.
- Burnt land: its dark patches are big single blotches now with a few small ones between them, not many small ones (`blot` in `LANDS.burnt`: from where the big ones begin, from where the small ones). Only this land has `blot`; the embers of the night sit in those blotches (`gBl` in the shader).
- Against patches that stand in rows (seen from the air: dark spots every 19 m in the burnt woods, orchards, scrapland): one layer of the noise tile comes back every 1024 / hypot(a, b) metres, and a threshold on it puts the same spot in the same place each time. `both()` adds a second layer half a right angle apart, `wp` pushes both about by some metres. Whoever puts a new patch on the ground: never a threshold on one layer alone. Too much `wp` (34 instead of 18) smears the patches into brush strokes.
- The pools of glass do come back every 99 m, and the heights of saved trips hang on them (`glass` in terrain.js), so they stay where they are. `poolAt` lets sand lie over some; shader and footing (`world.js`) use the same sum.
- What stands out in a picture stands out again two metres on. `photo()` in lands.py levels light and dark patches (`flat`) before a picture is packed; look at it tiled two by two. No `step()` on fine noise in the shader either, it flickers in the distance.
- All scales are whole tiles per 1024 m: the world slides back in such steps.
- Lava, glass pools and brine come from `zoneOf`, the same sum in the shader and in the game (who stands in lava is hurt). Lava never comes closer to the road than `LAVA.near`.
- Terrain grid as before (`U0`, `U2` in world.js). Relief smaller than that is only in the normals.

## Plants
**What stands in the lands is modelled in Blender** (user, 2 January 2027): `src/art/wild/<group>.js` (dry, white, scrap, farm, wood, cold, sea), models from `tools/forge/make/site_wild*.py`, dead cars from `tools/forge/hulks.mjs`. One file gives:
- the shape, `S.x.lo` (the same thing for far away, a tenth of the triangles; world.js draws it as a second mesh) and `S.x.bits` (what it breaks into);
- `hit`: `solid` (its bodies, in parts), `gives` (k, F newtons, kg, snd, puff: a cactus breaks, a tree falls), `soft` (bushes and reeds: pressed flat behind the car, mods/trample.js, everybody draws it for himself). A rock or a dead car has only `solid`. What is rooted stays standing when the rest breaks off (`foot` in giveway.js).
- Small plants do not end at one distance, they get fewer (`THIN` in art/lands.js).
- Anything newly breakable goes LAST in the lists of `dress()`, or the numbers of what is broken in saved trips are wrong.
- Rails and fences are laid from post to post (`span`, `LINES`), so they join in bends and on slopes.
Tests: test/world/wild.js drives into one of everything (`QUERY='?seed=7&edge=900000&lands=salt,glass'`), test/world/clash.js.
- `grow` entries: name, how many, nearest and farthest metres from the road, clumping, sizes, options (`grid`, `edge`, `solid` [radius, height], `still`, `float`, `wet`, `pad`: metres it keeps from houses and tracks, `lie`: tilts with the ground, `smoke`).
- Trees have three sides: near (up to about 74 m, `NEARBY`), and beyond that crossed flat pictures baked from the near tree at the start (`bakeFar`). Both share one list of matrices. Only near ones cast shadows.

## Ground that gives way
- `ruts.js` keeps a map of what is pressed, 85 m round the camera, 4 cm a point, that wraps round like a treadmill; and a fine net of 18 m that lies `soft` metres above the hard ground and dips where the map is pressed. Physics know nothing of it: wheels and feet stand on the hard ground, so they stand IN the snow.
- The net wears `M.ground` itself; `aGen.x` 1e5 tells the shader who it is.
- Each player draws the marks from what it sees moving: nothing is sent. Marks are kept for the last 14000 steps and wheel lengths, not in the save.
- Not on the road, tracks, bridges, rails, or anywhere flattened (`G.softAt`). Fresh deep snow holds wheels back a little (`G.fresh`, vehicles.js).
- Test cameras: the net follows the player's camera. A picture from elsewhere shows ruts only where the player was near.

## Water in the marsh, wind, bridges (1 January 2027)

- The water of a chunk is its own mesh, made from the ground triangles that lie under it (`water()` in world.js), with the depth in `aDeep`. The old sheet cut the ground at a flat angle, that was the twitching along the shore. Colour, duckweed and rings: `M.water` in art/nature.js.
- Wind in leaves and cards: `WIND` in art/lands.js, one wind direction for the whole world. The strength may change, a frequency never: time times a changing frequency jumps, that was the odd movement in a storm.
- Below a bridge the road's vertices get `aRoad.y` 2.2 (`under`), so that no asphalt and no lines are painted on the river bed.
- The gravel beside the road follows the same number (`gone` in art/ground.js): none below a bridge and none in the crater.
- **Rings of raindrops** in puddles and the marsh: `RINGS` in art/nature.js, four turned nets with a random place, size and moment for every drop.

## Weather comes in three strengths (1 January 2027)

- `state.lvl` of the weather entity: 0 light, 1 normal, 2 heavy; the host picks it together with the kind, friends read it. `LEVELS` in world.js says what is different, `G.setWeather(kind, delay, len, lvl)`, developer page: Drizzle, Downpour, Dusty breeze, Thick dust, Light snow, Blizzard.
- `G.weather.pour` 0..1 is what a heavy one has on top, because rain and dust end at 1 for everybody who reads them. A shower swells and drops by itself (`swell`), from the shared clock and seed.
- `G.mire(x, z)` 0..1: how much mud the ground throws up now. Loose ground counts as soon as it is wet, also after the rain.
- Tests: world/levels.js, net/rainmud.mjs.

## The land is round (1 January 2027)
- 1024 m left of the road and 1024 m right of it are one place (`WRAP` in core.js). Players are not to notice, so nothing tells them: keep it out of the news.
- `src/mods/round.js`: whoever crosses stays exactly where they are (camera, car, load, dust, marks) and everything else slides once round: `rebase(dx, 0, keep)`. A new `on('rebase', (dx, dz, keep) => …)` has to leave alone what `keep.has(entity or player)` names, and everything near the camera if `keep.me`.
- What is drawn from `G.origin.x` (sky, fog, noise) uses `G.origin.x - G.origin.turn`, or it jumps. Moving things are drawn in the image nearest the camera (`G.nearest`).
- Far plants (`OUT` in world.js) are only drawn for somebody more than 130 m from the road. They come last in every list: the numbers of broken things in old trips stay right.
- Tests: round/round.js, net/dance.mjs.

## Dances (1 January 2027)
- A dance is a function of the beat in `src/art/dances.js`; `pose` in people.js bends the limbs to it. A new one goes at the END of the list (the number travels), at most 15 (four bits in the flags, net.js), with a key in `KEYS` of `src/mods/dance.js`. Own steps only, nobody's choreography.
