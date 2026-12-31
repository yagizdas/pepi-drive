# The supply train (2026-12-26)
Own idea, made while the user was away ("impress me"). Files: `src/mods/train.js` (everything that happens), `src/art/train.js` (everything one sees), `src/train-tapes.json` (six CC0 recordings).

**What it is**: every ten kilometres or so (some stretches have none) a railway comes in from the desert, runs beside the road, crosses it and leaves again, into a tunnel if there is a mountain. One train per line. It carries what the big machine makes the world of: rolled-up road, cacti, rocks, poles, signs, half a house. Nobody says so anywhere.

- **Line**: `survey(k)` finds the best place from the seed and the ground alone, so everybody has the same. `SHAPE` is how far beside the road it runs. It keeps clear of buildings, side roads, bends and bridges. A line that would need too much earth is not built (`bad`). It is worked out a slice at a time, two lines ahead; `lineOf(k, true)` does it at once. `into` looks for a steep slope to go into: `ja`, `jb` are the tunnel mouths, -1 if none.
- **Coming**: the train stands out of sight and leaves when it would arrive about two seconds before the car that is furthest ahead (`run`, phase `come`). Whoever is on foot or stops is waited for.
- **Halt**: 540 m behind the crossing for 95 s, counted down only while somebody is near (`RAIL`). Horn 7 s before it leaves, green signal. `G.save.trains[k] = 1`: that line stays empty from then on.
- **Taking things**: hold E at a door of a closed wagon (`unpack`: goods, a parcel or two, sometimes creatures, more of them further out). A nearly complete car stands on one flat wagon, the ramp comes down on the road side. What is left on it goes along again.
- **Wagons** are ordinary entities made kinematic by the host (`kine`), so net.js sends them like everything else; `far: 1700` lets guests see them early. `def.rails` keeps world.js from parking them.
- **Standing on it** works, also while it runs. Rapier carries players along on kinematic bodies by itself, but now and then it returns no movement at all; src/player.js fills that in. This also holds for guests on the roof of a car.
- **In the way**: it hurts by speed, and cars are thrown and broken by the ordinary crash code. The arms of the crossing break when driven through.
- Developer mode: "Next train".
- Checks: `sh test/places/run.sh test/world/train.js <out>`, `node test/net/train.mjs <out>`.

**Found by playing (26 Dec):** a puff of smoke whose age went past its life got the opacity NaN and flashed as a solid black or white lump for one picture: never let `k` pass 1 before a broken power. Whoever was wedged in a load or under the ramp kept gaining falling speed and died of a fall on coming loose: `walk` in `src/player.js` now forgets speed that moved nobody, and `loosen` lets them out. A train below 2 m/s pushes but does not hurt. Trains are also made for the next cell, else a crossing right behind its border got none.

**Walking on it:** Rapier's character controller carries people on moved bodies only now and then, and on perfectly flat floors it can answer "no step" while it is pressed down. So on kinematic bodies `walk` uses `glide` (own shape casts, in the frame of the body), elsewhere a step that came to nothing is asked again without the pressing. Measured on the standing train: 44 of 74 steps lost before, none after; moving: 3.55 m/s, no step backwards.

## Crossings (1 January 2027)

Rails follow the road within 60 m of a crossing (rail top 3 to 5 cm above it) and lie in planks (`planks()` in art/train.js). Before, they ran at a height of their own, up to 20 cm below the road or a metre above it.
