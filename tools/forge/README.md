# Forge: real models for the things in the game

Things used to be put together in code from boxes and cylinders (`src/art/props.js`, `cars.js`). That looks like toy bricks. Here they are modelled in Blender in as much detail as you like (or taken from a photo scan), and baked down to one small mesh with one small picture. The game shows the new one as soon as `src/art/things/<name>.json` exists; nothing else has to be changed.

    node tools/forge/run.mjs tools/forge/make/<file>.py <name> ... -q      rough bake to judge the shape (about 5 s)
    node tools/forge/run.mjs tools/forge/make/<file>.py <name> ...         the real one (10 to 30 s each)
    node tools/forge/look.mjs out.png <name>[:#tint] ...                   a row each, four views. OLD=1 adds the old one from code on the right. SIZE=300 for smaller cells
    node tools/forge/hold.mjs out.png <kind>[:v] +<kind> ...               the real game: each in the hand; with + it lies on the road

`BLENDER` is the path of Blender 4.5, `FORGE_CACHE` a folder for downloads, `FORGE_OUT` another place to write to.

## Where is what

| | |
|---|---|
| `forge.py` | the library: surfaces, shapes, scans, baking. Read it before you start, it is the reference |
| `make/<family>.py` | the models, one function each. `make/gearboxes.py`, `fourSpeed`, is a good example of a modelled thing, `make/containers.py`, `jerrycan`, of a scan |
| `src/art/things.js` | shows them in the game |
| `src/art/looks/<family>.js` | what is special about a thing: which model at which stage, its colour, prints on top |

## Axes and size

Metres, real size. In the game y is up, the label side is +z, spouts and muzzles point to -z. In Blender z is up and the label side is -y. `G(x, y, z)` turns a point of the game into one of Blender: `(x, -z, y)`.

A new thing takes the exact place of the old one: the same origin, way round and about the same size (within 10 %), because the hand, the mouth of a can, the muzzle, hinges and shelves are set for it. The old one's box, mouth and moving parts are in the list you were given, its shape in `prop('<kind>', ...)` in `src/art/props.js` or in `cars.js`. The hand closes round `HANDLE[kind]` in `src/mods/handview.js`: [x, y, z, axis, radius] seen from the middle of the box (from the origin when the thing has `keep`).

## How to make one look real

Think of one particular real object, 1950 to 1985, used for twenty years and found in a garage in the desert. Then model that: how was it made (cast, pressed from 1 mm sheet, turned, moulded in two halves, sewn), what holds it together, where do hands wear it.

1. The outline decides. Real things are hardly ever a plain box, cylinder or ball: they taper, swell, are pinched, have a lip, a seam, a foot. Handles are oval and swell in the middle. Sheet metal is thin and folded or rolled at its edge. Nothing floats, nothing is stuck through something else without a joint.
2. Every edge is rounded, by as much as the real one: 0.3 mm on turned steel, 2 mm on a casting, 5 mm on plastic. No two things have the same rounding.
3. Three sizes of detail: the big shape, the parts (caps, screws, hinges, ribs, straps), and the fine things (stamped letters, seams, scratches). The last go in `with detail():`, they cost no triangles.
4. Proportions from the real object, not from the old model. The old one is often a caricature: heads too big, handles too fat. Keep the total size and where it is held.
5. Colours of real materials. Few strong colours, and then faded. Paint is worn where it is touched, dirt sits in corners. Do not overdo rust and dirt: food, glass and paper are mostly clean, and a thing still has to be recognised from three metres at a glance.
6. Things that the old one had as a joke (a missing bolt, a face, a nail through it) stay, but built as it would really be.
7. No real brands, logos or names of companies. Invented short labels are fine. If a scan shows one, cover it or use another scan.

A scan (`scan('name')`) of the right object is nearly always better than modelling. Not every scan fits: wrong era, wrong object, brand on it. Mixing is fine: a scanned handle with a modelled head.

## Budget

| | triangles | tex | KB |
|---|---|---|---|
| small things (food, tins, toys) | 400 to 900 | 256 to 320 | 25 to 45 |
| tools, weapons, cans, things held close to the eyes | 900 to 1600 | 384 to 448 | 45 to 75 |
| furniture, chests | 900 to 2000 | 384 to 448 | 50 to 80 |
| wheels, batteries, gearboxes | 1500 to 2800 | 448 to 512 | 70 to 140 |
| engines | 3000 to 4200 | 512 to 640 | 130 to 190 |

`tris` is where thinning starts: the thinned-out mesh is measured against the full one, and gets up to 4.4 times as many (`most=`) until it strays less than 0.12 % of its size. The line with TRY says what it took; FORGE_TRY=1 only measures, without a bake. Round things get enough sides for their radius by themselves (`round_`), and fewer than 8 (tubes: 5) stay as asked: nuts, wires. After a bake with `cut` look at the result: now and then a cut swallows the whole piece, then move it by a millimetre.

Everything is downloaded by every player: stay at the lower end when it looks the same. Things that share a model (three colours of one bottle) are one file with a `tint`.

## Traps

- The detailed model is baked onto a thinned-out copy of itself. Thin rods (under 3 mm) and small spheres lose their shape first: give them fewer corners from the start (`seg=8`), or make them a little thicker.
- Pieces that touch must overlap by a millimetre or have a gap of one: faces in the same plane flicker and bake black.
- `detail` must lie within 3 mm of a real surface (`cage=` in `finish` for more).
- In `with detail():` give paint `wear=0`: such thin skins count as edges, and labels and stripes come out worn away.
- Bake says "hidden faces out": inner faces are removed. An open vessel needs a real inside wall (`solid`), else you look through it.
- Glass (`glass()`) is not baked: keep it a simple clean shape, single wall. What is inside a glass is a normal part.
- `part(...)` takes the hinge in Blender's axes. Names of parts must be those of the old model.
- `tint=True` leaves the painted part to the game (light grey there), rust, bare metal and dirt keep their colour.

## src/art/looks

    export default { kind: { name: o => 'which_model', tint: o => '#rrggbb', over: (m, o) => { m.label('id', w, h, x, y, z, rx, ry, rz); } } };

All three are optional; without an entry the model called like the kind is shown as it is. `o`: `v` which look (0..), `f` how much is left (1 whole, 0 gone), `on`, `tag` the liquid, `old` 0..2 how far gone food is. `over` gets the drawing bench of props.js (`m.label`, `m.wrap`, `m.disc` for prints, `m.paint.box(...)` for small pieces), in the thing's own axes. Print that never changes belongs into the model (`text` in `detail`), not here. What `o` changed in the old model has to change here too: look at its `prop(...)`.
Every model a kind can turn into needs the same origin.

## When there is more than one of you

Only touch your own file in `make/` and in `looks/`. `src/art/things/index.js` is written by the tool. No commits, no stash, no checkout. If the game does not build because of a file that is not yours, wait half a minute and try again.

## Cars
Bodies, doors, lids, bumpers, seats, lamps and mirrors of the cars: `car.py` (the library), `make/car_<id>.py` (one car each), `src/art/bodies/<id>.json` (written, never edited), `src/art/bodies.js` (reads them), `GEAR` in `src/art/cars.js` (what stays drawn in code: dials, wheel, stick, pedals, key, fillers, engine mounts, inner mirror, winders).
- `node tools/forge/run.mjs tools/forge/make/car_mallow.py mallow` (5 seconds), then `node tools/forge/show.mjs out.png mallow:fbsqdijo` (photographs in the real game, half a minute). Look at the picture, change, again.
- Axes of the GAME: x left, y up, z forward, ground 0. A car has no picture: only colours, and shade worked out from the shape. Kinds of surface: `M('paint' | 'matte' | 'plastic' | 'part' | 'metal' | 'rubber' | 'glass' | 'glow' | 'leather' | 'cloth' | 'plaid' | 'cord' | 'carpet' | 'wood', '#rrggbb')`. The soft ones come from `src/tex/hide.jpg` and `rug.jpg` (`fabrics.py`). `PAINT()` takes the colour of the car: never give paint a colour of its own.
- Everything hangs on `Form(id)`: its functions (`hw`, `up`, `ft`, `top`, `zA`, `zR`, `on`) follow the numbers in `cardata.js` and `LOOK`, which collisions, seats, engine and wheels use too. So the outline stays; what changes is how it is made. `Form(id, swage=[...], flare=..., corner=...)` adds pressed lines and round corners, `more=f(z, y)` anything else.
- Names matter: painted sheet of the shell is called fenderL, quarterL, midL, sideL, nose, tail, roof (others: frame); panes are windscreen, rearwindow, windowL, windowR ...; dents, holes, spraying and breaking glass go by them. Model the left side in `with half():`, the right one is its mirror image. Text and anything lopsided goes outside of it.
- A part is drawn where it hangs in the car (`with at('doorL'):`). doorL is also doorR, seatL is every seat, lampL is lampR. A slot nobody modelled keeps the old drawing.
- `chrome` is a mirror (`M('metal', CHROME)` becomes it by itself), `metal` is dull steel. Paint, chrome and glass reflect the sky, so big soft bends show and dead flat faces look cheap.
- The radio sits in a hole: `dashboard()` cuts it and calls `radio_slot(x, y, z)`; a car with a dashboard of its own leaves an opening (`sheet(..., hole=(u0, u1, v0, v1))`) and calls it itself. The place goes into the json as `a.radio` and the game puts the radio there (mods/passengers.js). View `x` of show.mjs looks at it.
- `CLASH=1` before the run prints `clash` (seats, doors, wheel, gear hood), `flicker` (two faces in the same place) and always `loose` (pieces that hang in the air, nothing within 4 mm). Aim for none.
- `loaf()` stuffs a cushion out of its section, `seat()` is made of two.
- Budget: 60 to 75 thousand triangles for a whole car as it is drawn (both sides, two of every seat), a seat 4 thousand. The run prints where they went.
- After Blender `lighter.mjs` takes out what nobody would miss (the line LIGHT): faces no eye can reach, then corners pulled into their neighbours, measured against the full model in pixels as seen from the nearest place somebody can look from (outside, the seats, open doors, open lids). Colours, normals, names and order of the meshes stay. Together the new triangles may never be larger than the old ones (else thin ribs spread into sheets). It stops at the first strength that brings the car under `AIM`, and never goes further than its last one: what is still too heavy then needs fewer pieces in `make/`, mostly stitches, screws and quilts.
- `LIGHT=0` before the run leaves the full model, `LIGHT=2.3` is that strength (1: half a pixel), `ALL=1` is for shaping: no lighter, no `unseen()`. By hand on a finished file: `node tools/forge/lighter.mjs in.json out.json mallow 2.3`; a file that has been through it once is marked and left alone.
- `clash`, `flicker` and `loose` look at the full model, before that step.
- `make/oldies.py` is the box of parts of the round old cars and of the rocket (`from oldies import *`): trims, lamps, handles, doors, chairs, linings, `Board` for a dashboard out of one line, `frame(p, n)` to stand things on a surface.
- `make/car_rocket.py` is not a car but the rocket's pieces (bell and engine, frame, tank rings, struts, shoes), each round its own origin. `src/art/rocket.js` puts them together to the measure of the car and keeps the fire and the sizes: change those there.

## Buildings

Pieces of buildings (posts, sheets, doors, windows, tanks ...) are modelled with `site_.py`, which has the shapes of `car.py` and a few of its own (`ribs`, `hbeam`, `angle`, `channel`, `bar`, `brick`). First one: the cargo depot, `make/site_depotshell.py`, `site_depotdecor.py`, `site_depotfit.py`, `site_depotyard.py`, `site_depotprops.py`, `site_depotmach.py` and `site_depotmach2.py`. Second one: the filling station, `site_fillshell.py`, `site_filldecor.py`, `site_fillfit.py`. Third one: the garage, `site_workshell.py`, `site_workdecor.py`, `site_workfit.py`. Fourth one: the motel, `site_motelshell.py`, `site_moteldecor.py`, `site_motelfit.py`. Fifth one: the casino, `site_casinoshell.py`, `site_casinodecor.py`, `site_casinofit.py`, `site_casinomach.py`.

    node tools/forge/run.mjs tools/forge/make/site_depotfit.py          all parts of the file, some seconds, into src/art/moulds/depotfit.json

- One `@part` function = one piece, `M(surface, colour, 'name')` says what it is made of. The name lets the game choose the colour (`tint`), then the colour here is only a shade.
- No picture is baked: corners carry colour and shade, `src/art/fabric.js` lays plaster, brick, tin, steel, wood ... over it by the metre, with `wear` from 0 to 1. So a wall stays two triangles and still shows bricks where the plaster has come off. Never model what the surface shows anyway. The brick picture is made by `masonry.py`.
- In a building: `b.mould('depotdecor/tank', x, y, z, { ry, s, tint, wear, fr })`, or `surf: 'plaster'` on `b.box`, `b.cyl`, `b.wall`. Everything ends up in the merged kits `fab` (outside) and `fabin` (rooms): one draw call each, however many pieces. Things that move on their own (doors, shutters) use `model()` of `src/art/moulds.js`.
- What breaks: `fr` is the number of the solid a piece disappears with, and it is then also what the rubble looks like. Pieces never add solids, so a prettier building does not fall into more parts.
- A building drawn anew: leave its `b.solid`s and its dice (`b.r`, `b.chance`, `b.loot` ...) in the same order, saved trips know broken pieces and taken things by their number. Draw at the end, without either.

## People
The dead on the road: `make/dead.py` with the same library, `node tools/forge/run.mjs tools/forge/make/dead.py dawdler` (or `waitress`, `heaver`, `napper`, half a minute each). Needs the skins packs 02 and 03 of MakeHuman too.

The travellers beside the Pepis: `person.py` (the library), `make/people.py` (who they are), `src/art/crowd/<name>.json` (written, never edited), `src/art/crowd.js` (reads them; `ORDER` is what friends tell each other and what is kept as the choice: new ones go to the END).
- `node tools/forge/run.mjs tools/forge/make/people.py rosa -q` (rough, half a minute; without -q the real one), then `node tools/forge/crowd.mjs out.png 10:fshbdc` (number = place in CAST, 10 and up are these).
- Needs the MakeHuman data and clothes packs on your own disk: `FORGE_MH` = MPFB's `data` folder, `FORGE_WEAR` = the unpacked packs. Take only pieces marked CC0: some boots in the shoes pack are AGPL.
- They belong to the game's style, like the props: big head and hands, hair in thick locks, clean colours, soft worn cloth. Not photo real.
- One skinned mesh, two bones a corner, own joints in metres. The eyes are 1.56 m up. Sitting bends the hip by 80 degrees: skirts tear, skin comes through trousers (`s.under(lo, hi)` takes it away).
- The body for falling and dying is worked out from the joints (`rigOf` in `src/art/death.js`).
