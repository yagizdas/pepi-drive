# Limbo handoff: playable
**Made much easier on 25 December (user wish; replaces the numbers below)**: the walk starts at 15 m (`START`), a fall costs three metres at most, `holdMin` .9, `lump` .3, `push` 6. Same bred pilot, `node test/limbo/bare.mjs easy`: trained, ordinary and clumsy hands all reach the light 12/12, about 100 s, 0 to 2 falls. `bare.mjs <file>` runs any physics file here without the pictures.
A dead player walks 30 m to a pothole of light through a low seam inside the road, one muscle at a time.
**Files** src/mods/limbo.js (physics + `G.limbo`), src/art/limbo.js (scene, figure, marks). No words on screen.
**API** `G.limbo = { start(p), stop(), active, tries, best, walk }`. `start` only takes `G.me`. Emits `limboWon(p)` 1.5 s after reaching the light (after stopping itself) and `limboFell(p, z)`. Rendered through `G.view`, input captured as 'limbo'. Best and tries are kept in `G.save.beyond.limbo`. death.js opens it with Tab, and only if another player is there: alone there is no Limbo.
**Keys** (letters on the limbs) F / D = fold / push left leg, J / K = fold / push right leg. Walk: fold one leg while pushing with the other, let go, wait, change sides.
**Physics** own Rapier world, planar figure, 240 Hz, 0.19 ms per tick, stepped only while active, no randomness. Motors are used as plain muscles; ankles and a planted hip balance by themselves. The old standing bug was an ankle gain (`ankP`) below what gravity needs.
**The kind hand** (`hold*`, `right` in TUNE): a soft push back when the weight leaves the feet and a small torque that keeps the back upright. Full at the start, fades to `holdMin` .45 at `holdTo` 12 m. `holdMin` is the difficulty knob for the far half: 0 to .15 = trained hands win 0 of 20, .3 = 3, .45 = 10.
**Hard parts** nine pipes trodden into the floor (LUMPS), gusts of dust from the light after 6 m (GUST; both feet pushing braces). Falling = 2 s, then from the start. A flag marks the best try.

**Measured** (bred pilot with human delay and jitter, 40 walks each: test/limbo/proof.mjs)
| hands | reach the light | middle | worst |
|---|---|---|---|
| trained (0.17 s, 45 ms) | 17/40, about 190 s | 24.8 m | 12.7 m |
| ordinary (0.22 s, 90 ms) | 0/40 | 7.4 m | 4.8 m |
| clumsy (0.28 s, 160 ms) | 0/40 | 3.8 m | 1.9 m |

Hands off stands 20 s and never moves (stand.mjs). Eyes-closed rhythms: 1.9 m on average, best 11.1 m, none wins (blind.mjs). Full game (look.js): 16.5 ms per frame, a shoved figure falls and is standing again after 2.0 s, no console errors. Guest dies, Tab, moves a leg, reaches the light, host wakes him: 6/6 (coop.mjs; the figure is placed next to the light there).

**Not done / not known**
- No human has tried it. "Trained" is a scripted pilot; the whole 30 m was walked in the bare simulation, never in the full game.
- Mashing every key no longer falls, it slides backwards about 2 m in 20 s. There is no wall behind the start.
- No crawling after a fall. Sounds were never heard by ear.

**Tests** motor, stand, blind, proof, human, pilot .mjs with node; `node test/shot.mjs test/limbo/look.js <dir>`; `node test/limbo/coop.mjs`. tune.sh breeds new pilots; do that after changing TUNE, then put the pilot into proof.mjs.
