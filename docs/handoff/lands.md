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

## Ground picture
- One texture array (14 layers, 768 px), one sampler. A pixel reads at most two kinds of ground of one land (`pick`), and a second land only where two meet. Do not add a third.
- Against pictures that come back every two metres (`lay`, `lay1` in ground.js): a slow noise over the land counts in steps, each step has the picture in another place and every second one turned; between two steps they melt together. All of it is fixed to the land. **Nothing about a picture may depend on how far the camera is** (larger ones far away, say): that draws rings that slide over the ground with the car.
- What stands out in a picture stands out again two metres on. `photo()` in lands.py levels light and dark patches (`flat`) before a picture is packed; look at it tiled two by two. No `step()` on fine noise in the shader either, it flickers in the distance.
- All scales are whole tiles per 1024 m: the world slides back in such steps.
- Lava, glass pools and brine come from `zoneOf`, the same sum in the shader and in the game (who stands in lava is hurt). Lava never comes closer to the road than `LAVA.near`.
- Terrain grid as before (`U0`, `U2` in world.js). Relief smaller than that is only in the normals.

## Plants
- `grow` entries: name, how many, nearest and farthest metres from the road, clumping, sizes, options (`grid`, `edge`, `solid` [radius, height], `still`, `float`, `wet`, `pad`: metres it keeps from houses and tracks, `lie`: tilts with the ground, `smoke`).
- Trees have three sides: near (up to about 74 m, `NEARBY`), and beyond that crossed flat pictures baked from the near tree at the start (`bakeFar`). Both share one list of matrices. Only near ones cast shadows.

## Ground that gives way
- `ruts.js` keeps a map of what is pressed, 85 m round the camera, 4 cm a point, that wraps round like a treadmill; and a fine net of 18 m that lies `soft` metres above the hard ground and dips where the map is pressed. Physics know nothing of it: wheels and feet stand on the hard ground, so they stand IN the snow.
- The net wears `M.ground` itself; `aGen.x` 1e5 tells the shader who it is.
- Each player draws the marks from what it sees moving: nothing is sent. Marks are kept for the last 14000 steps and wheel lengths, not in the save.
- Not on the road, tracks, bridges, rails, or anywhere flattened (`G.softAt`). Fresh deep snow holds wheels back a little (`G.fresh`, vehicles.js).
- Test cameras: the net follows the player's camera. A picture from elsewhere shows ruts only where the player was near.
