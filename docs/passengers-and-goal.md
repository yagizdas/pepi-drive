# PEPI: Drive. Passengers and the goal

Assumed until the code says otherwise: 1 unit = 1 m, g = 9.81, car mass M = 1100 kg, half-track 0.725 m, centre of mass 0.75 m above ground, roll inertia about 420 kg m2, player 80 kg. The host simulates the car; clients send input. Where a number is written "x M" it scales with vehicle mass, so vans and buggies feel the same. All are first-playtest values, computed but not yet played.

## Shared foundation (build once, everything below uses it)

- **Lean state.** RMB in a seat with the window open or missing leans you out. A/D sets how far: L from 0 to 1 in 0.35 s, back in 0.25 s. Your hip moves from 0.55 m to 0.95 m from the car's centreline.
- **Hand mode.** While LMB holds an object, the mouse moves your hand, not the camera (camera follows at 25%). Hand box: +-0.6 m.
- **Wheel strap (the solo answer to everything).** Hold E on the steering wheel for 0.6 s: a strap freezes steering at its current angle and a brick freezes the throttle. Works up to 45 km/h. The lone driver can then change seats and use any passenger toy while the car drives itself. On a gentle bend that buys about 4 s, on a near-straight about 8 s. An impact above 4 m/s knocks the brick off (throttle 0).
- **Sync packet per player, 15 Hz, about 8 bytes:** seat, L (signed), handX, handY, held item id, flags (gripping, pouring, bracing, open hand). Outcomes (caught, spilled, broke, ignited) are separate reliable events decided by the host.

## A. Twelve passenger mechanics

**1. Hike Out.** Be the ballast.
- Do: RMB + A/D to hang out of the window. A second passenger can press E on you to hold your belt.
- Helps: leaning to the inside of a corner lets the car take it about 12% faster before it tips. Also trims roll in mid-air.
- Sabotages: leaning to the outside does the exact opposite. Three people on one side and any bend finishes the job.
- Solo: strap the wheel, or simply use it while parked on a side slope. Alone, the same action also rights a flipped car.
- Sync: L. Effort: S.

**2. Human Spare Part.** When a part fails on the move, a person becomes the part.
- Do: saw the mouse left and right to pull dead wipers by string; hold a finger on a leaking hose; clamp a loose battery cable; aim a torch out of the window when the headlights are gone.
- Helps: the car keeps going, badly, until you find a safe place for the real repair.
- Sabotages: let go. Or aim the torch at the driver's face through the mirror.
- Solo: wipers and clamp are reachable from the driver's seat with one hand (steering at half rate). Hose and torch need the strap.
- Sync: job id, holder id, contact yes/no, windscreen dirt 0 to 1. Effort: M.

**3. Pour on the Move.** Refuel without stopping.
- Do: lean out of the rear window, unscrew the cap with mouse circles, then tilt the can and keep the spout on a filler that jumps with every bump.
- Helps: no stop with a horde behind you. The driver has to hold a calm, steady speed, so both players are working.
- Sabotages: pour the wrong liquid. Nothing warns anyone; only colour, smell haze and the engine note tell.
- Solo: strap the wheel at 30 km/h, or do it parked like a normal person.
- Sync: cap turn, pour rate, litres by liquid type, litres spilled on the panel. Effort: M.

**4. Radio and Antenna.** Two bodies, one signal.
- Do: turn a stiff knob by dragging. Someone else holds a bent wire out of the window and finds the angle where the noise clears.
- Helps: hears storms early, hears depot pips that say which side the next parcel arm is on, steadies tired hands with music.
- Sabotages: full volume calls zombies. Detuning to pure hiss is also a personality.
- Solo: wedge the wire in the door gap for 60% signal, tune with one hand.
- Sync: dial 0 to 100, volume, antenna angle, seed of the sweet angle. Audio is synthesised locally. Effort: M.

**5. Arm Snatch.** Robot arms beside the road hold out parcels for vehicles that no longer come.
- Do: lean out, open your hand, match its height, and take the parcel at speed. A crowbar adds reach.
- Helps: bonus money, more for going faster. The driver must pass close, but not too close.
- Sabotages: drive 30 cm too near and the passenger meets the arm.
- Solo: mount a coat-hook on the door frame; it catches in a smaller radius with no aim, so the driver aims with the car.
- Sync: arm id and state, catch claim (client) plus host check. Effort: M.

**6. Window Swing.** Melee at road speed.
- Do: lean out, hold LMB to wind up, flick the mouse to swing. Hit zombies, posts, signs, your own mirror.
- Helps: clears climbers and roadside groups. Car speed does most of the damage.
- Sabotages: hitting a post twitches the whole car and may keep your weapon. Every sign size rings a different note.
- Solo: driver can swing out of the driver's window with one hand on the wheel, 60% arc.
- Sync: swing event with hit id, impulse, stuck weapon state. Effort: M (S if on-foot melee exists).

**7. Trip Recorder.** A paper strip crawls through a slot in the dashboard while a pen draws how the car is rolling.
- Do: scroll the wheel to wind the paper back and look; hold LMB to draw on it with the pencil. It springs back when released.
- Helps: old ink shows where the last trip rolled over, so passengers can call out "scribble coming".
- Sabotages: draw a fake disaster. Or an obscene one.
- Solo: works by itself; readable at a glance.
- Sync: one roll sample per 100 m, pencil strokes (capped at 32 KB). Effort: S. **Needed by the recommended goal.**

**8. Roof Rider.** Climb out of the window and live up there.
- Do: Space from a full lean climbs up. WASD to shuffle, hold LMB to grip the rack, C to lie flat, stamp to talk to the driver.
- Helps: reaches rack cargo, kicks climbers off, aims a roof lamp, holds loose cargo down, sees storms earlier.
- Sabotages: raises the centre of mass, and a stamping code nobody agreed on. Falling off at 60 is your own fault.
- Solo: strap the wheel, enjoy eight seconds of freedom.
- Sync: position in car space, grip flag, pose. Effort: L (character on a moving body).

**9. Bonnet Sled.** Any detached bonnet, door or boot lid plus an 8 m rope is a sled.
- Do: sit on it, lean to steer, drag a hand magnet along the verge for scrap; E lets go of the rope.
- Helps: hauls overflow cargo and gathers scrap without stopping. Drops off to act as a bait team.
- Sabotages: swinging wide drags the car's tail; the driver can also choose the gravel.
- Solo: load cargo on it instead of a friend.
- Sync: a normal rigid body, a rope joint and L. Effort: L.

**10. Fussy Crates.** The depots pack things that need company.
- Do: one crate must be held level on your lap (mouse balances it), one hums louder until patted, one builds pressure and needs its valve bled, one must hang in cold air outside the window. Each shows one symbol and no words.
- Helps: full pay for a calm crate. The driver learns to brake gently, or hears about it.
- Sabotages: a furious crate opens itself. Contents vary: foam, bees made of brass, a very loud horn.
- Solo: strap crates to the seat for 60% pay, or pick jobs without a symbol.
- Sync: mood 0 to 1, owner id, burst event. Effort: M.

**11. Junk Toss.** Everything on the floor is ammunition.
- Do: grab floor junk, hold LMB to charge, release. Targets: toll cameras that still fine passing traffic, signs, zombie groups.
- Helps: a covered or broken camera cannot take its cut of your next delivery. A noisy tin thrown wide pulls zombies off the road.
- Sabotages: throw the driver's spare fuses, or the one good spark plug.
- Solo: the driver can throw one-handed with a short charge.
- Sync: throw event (item, origin, velocity in world space), then normal prop sync. Effort: S.

**12. Window Relief.** The body does not respect the schedule.
- Do: lean out and aim with the mouse. The stream obeys the relative wind, so forwards is a mistake above 30 km/h.
- Helps: puts out small panel fires, tops up a boiling radiator in an emergency, and the solid option is a throwable that slows zombies.
- Sabotages: whoever sits in the back seat with the window open.
- Solo: a bottle in the door pocket. Do not confuse the bottles.
- Sync: stream on/off, aim, tank 0 to 1, screen dirt on the victim. Effort: S (if on foot already works).

## B. Build these six first

Order is by fun per hour of work and by how often it happens on an ordinary kilometre. Items 1, 3, 5 and 6 share the lean and hand code.

**1. Hike Out (S)**
- Roll torque about the car's forward axis, towards the leaner: `1.9 x M x L` N m (2090 at 1100 kg, 27% of the 7820 N m that keeps it upright). Torques add up. All wheels off the ground for more than 0.1 s: multiply by 0.35, which gives about 50 degrees of trim in the first second.
- Full lean lasts 12 s, hands shake from 9 s, then you slide in. Recovers in 6 s inside.
- Posts, signs and rock within 1.2 m of the car side hit a leaner: 20 damage, L forced to 0 for 1.5 s, held item dropped. Car rolled more than 40 degrees towards you: 10 damage per second of scraping.
- Thrown out if L > 0.8 and either roll > 70 degrees or sideways acceleration > 1.4 g: keep car velocity plus 3 m/s outwards. A belt held by another passenger prevents this and costs the holder their free hand.
- Righting a flipped car uses the same code on foot: each pusher gives `4.5 x M` N m at the high edge. Two people right it at once. Alone, your push ramps from 4.5 to `9.0 x M` over 3 s. Needed is about 7.4 from its side and 8.3 from its roof. Cut the torque below 50 degrees of roll.

**2. Human Spare Part (M)** Four jobs. A held part works at 70%. Letting go returns the fault after 0.5 s.
- *Wiper string:* one stroke = 240 px of sideways mouse; it clears 90% of its arc. Dirt refills in 4 s in rain, 6 s in a sandstorm, +60% at once for a mud splash. More than 3 strokes per second for 2 s snaps the string (replace with any rope or belt).
- *Hose:* leak drains 0.15 L/s (a 6 L system lasts 40 s). Held: 0.01 L/s. Keep the hand within 4 cm of the hole; each bump above 0.5 g shifts the hole 2 to 5 cm. Off target for 1 s while the engine is hot: 5 damage from steam.
- *Battery clamp:* a bump above 0.6 g knocks it off. Regrab within 1.5 s or the engine dies. Touching both terminals: 5 damage and the horn sounds.
- *Torch:* 18 degree cone, 45 m range, hand-aimed. Zombies within 60 m turn towards it.

**3. Pour on the Move (M)**
- Needs L >= 0.6 at the rear window on the filler side. Cap: 540 degrees of mouse circling. It hangs on a chain; left open it loses 0.05 L/s.
- Can holds 10 L. Flow = `0.9 x sin(tilt - 20 deg)` L/s, max 0.8, so a full can takes about 13 s.
- Spout tolerance 6 cm. Target jitter amplitude in cm = `1.5 + 0.06 x km/h`: calm at 30 (3.3), hard at 60 (5.1), mostly spilling at 80 (6.3).
- Outside tolerance all flow is spilled onto the panel. More than 2 L spilled in 30 s plus any spark (scraping, backfire, grinder): fire for 8 s, 5 damage per second to anyone leaning out and 4% paint loss per second on that panel. Water, sand or mechanic 12 puts it out.
- Any liquid may be poured into any filler. No prompt. The fuel system receives (type, litres) and handles the consequences.

**4. Radio and Antenna (M)**
- Dial 0 to 100 over 4 full knob turns. Tuning quality = `exp(-(distance / 1.2)^2)`. Antenna factor: 0.35 bare, 0.6 wire wedged in the door, up to 1.0 hand-held = `0.35 + 0.65 x max(0, cos(angle error))`. The sweet angle drifts 5 degrees per second. Signal Q = tuning x antenna.
- Stations: music at 22 and 48 (generated, no licensed audio), weather at 63, depots at 80, the unexplained chime at 97 (see C).
- Music with Q > 0.7: lean and grip stamina recover 25% faster for everyone. Weather: crackle density rises 60 s before a storm arrives. Depots: one pip = next parcel arm on the left, two pips = right, tempo doubles within 1 km.
- Zombies hear the car from 40 m; radio at full volume makes that 90 m.

**5. Arm Snatch (M)**
- One arm every 4 km on average, never closer than 2.5 km, only while a cargo job is active. Post 1.6 m off the road edge, parcel hanging 0.9 m off it, height random 1.0 to 2.0 m. A bare hand reaches 2.1 m from the car's centreline, so the car side must be within 0.35 m of the road edge; about 0.3 m past the edge the parcel meets your face. Amber lamp pulses from 300 m. If you pass below 10 km/h the arm politely folds away.
- LMB opens the hand for at most 1.5 s, then 1 s of rest. At 80 km/h that is 33 m of road, so timing is loose and hand position is the skill. Catch radius 0.55 m, crowbar or hook 0.9 m, solo door hook 0.4 m (sticks out 0.5 m, so solo means wheels right on the edge). Test the swept segment between frames, not a point.
- Client detects the catch; the host accepts if its own distance is below 3 m and the claim is under 250 ms old.
- Pay = 20% of an average cargo job x `clamp(speed / 60, 0.5, 2.5)`, credited when the 8 kg parcel is slotted at any depot.
- Face contact: 10 damage. Car contact: arm breaks, fine of 30% of an average job. Catching above 90 km/h without a held belt throws you out.

**6. Window Swing (M)**
- Reach 1.3 m from the hip, arc 110 degrees, swing 0.28 s, recovery 0.55 s. Damage = base x `min(3, 0.5 + relative km/h / 60)`.
- Impulse on the car at the hit point, against travel: zombie 120 N s (about 6 degrees/s of yaw), post or sign 400 N s (about 19 degrees/s).
- Metal scrap armour: 25% chance the weapon sticks. Release within 0.4 s or be pulled out as in item 1. The zombie is dragged along with 60 N of drag until it has taken 2 more hits, a post, or the shoulder. The weapon is recovered with it.
- Climbers on the car take 2 clean hits to fall. Your own mirror takes 1.

Cut order if time is short: 6, then the hose and clamp jobs of 2, then 4 down to a plain knob with the chime. Never cut 1 or the wheel strap.

## C. The goal

**Proposal 1: Wet Paint.** The road is endless because a machine is still building it. Near the start the centre line is a ghost, cracked and sun-bleached. The further you drive the newer it gets: whole, then bright, then tacky, then wet enough to print from your own tyres. Nobody says anything. One day you notice, and then you cannot stop looking down. Signals: the line itself, empty paint drums, km posts that stand straighter, an amber blink on the night horizon, a four-note chime far up the radio dial, a dashboard paper strip that goes blank where nobody has been.

**Proposal 2: The Parcel Nobody Wants.** The glovebox holds a small parcel for a depot number that no depot recognises. Each depot robot scans it, thinks, stamps it and pushes it back, pointing up the road. The wrapping fills with stamps until there is no paper left to stamp. Signals: robot gestures, the growing layer of stamps, depot numbers counting down on gates, a pip on the radio that quickens when the parcel is near the dash.

**Proposal 3: The Long Shadow.** Something stands on the horizon, always dead ahead: a tower so tall that its shadow crosses the road at dusk. For hours it does not grow. Then it does. At the foot is a lift that still works and a view back along everything you drove. Signals: the silhouette, its shadow reaching you earlier each evening, a slow blinking top light, the wind note it adds to every radio station.

**Recommendation: Wet Paint.** It explains the endless road, it lives on the surface everyone already stares at, it needs few new assets, it cannot block sandbox play, and its ending makes the personal record a physical place. The other two promise a destination; this one can have a destination and still never end.

### Full spec

- Line opacity = `0.12 + 0.88 x min(1, km / 80)^1.2`. Crack mask = 1 - opacity. It layers over any biome and never triggers a message, marker or quest entry.
- "km" is road distance reached, not the odometer. The odometer counts wheel turns and can be cheated on a jack. The road cannot.
- The amber blink is a billboard on the horizon in the road's mean direction: one flash every 2 s, hidden by storms and hills.
- The chime plays at dial 97 every 12 s with strength `clamp((km - 15) / 85, 0.1, 1)`, starting at km 15.

| km | The world changes | You see or hear | Effect on play |
|---|---|---|---|
| 0 | Line barely there, weeds through asphalt, leaning unreadable posts | A roadside stencil: a small boxy machine, facing up the road | Blank or old paper strip in the dash |
| 5 | Empty, rusted white paint drums every 2 to 4 km | They roll and boom when hit | Drum: barrel, seat, raft, bad wheel |
| 15 | Drums stand upright, posts carry legible numbers | First chime under the static at 97 | Reason to hold the antenna |
| 30 | A small line robot, stuck, painting one spot for years; a 1 m stalagmite of paint | Amber blink on the night horizon from crests only, 2 px | Climbable, scrap inside |
| 50 | Asphalt turns dark and smooth, crisp line edges, cones in perfect rows | Blink visible every clear night; thin smoke column by day | Grip +5%; some drums still hold usable white paint |
| 75 | Line is tacky | Crossing it leaves white tyre prints for 40 m; zombies are white to the knee | White on tyres and sills, comes off with washing |
| 90 | Line is wet, asphalt steams, posts are blank with the number stencil on the ground | Chime audible without a radio when the engine is off | Grip -15%, tyres sink 2 cm, paint sprays the flanks |
| 98 | No posts, no line, only string and chalk | A slow thump, 0.8 per second; amber sweeps through haze | No zombies from here until the Paver is behind you. The quiet is the event |
| 100 | The Paver: 9 m wide, 14 m long, 6 m tall, crawling at 1.2 m/s, laying road | An empty driver's seat on top with a worn cushion | See below |

**If someone gets there.**
1. The Paver ignores you. It is working. You can walk on it, climb it, sit in the seat.
2. Sound the horn within 40 m: the thump stops for 2 s, the beacon double-blinks, an arm unfolds over 3 s and dabs your nearest body panel for 2 s. From then on it paints the centre line in your car's colour. Rust is a colour.
3. The last km post is wet. Press E on it and your palm stays there in your player colour, at km 100, in every later world of yours.
4. The arm offers one spare amber beacon. It bolts to any roof, keeps working in every later run, and is the only trophy.
5. The Paver moves to the shoulder and lets you pass. No score, no credits, no text. Beyond is graded dirt with a survey stake every 50 m, grip x0.7, still endless, loot and zombies at full strength.
6. While you are more than 2 km away it follows you. In later sessions the asphalt reaches your record, with your colour down the middle. **The end of the asphalt is your record.** Version 2: whoever sits in the seat steers it with A/D (max 0.46 degrees/s, radius 150 m) and the road goes where they went.

**Personal record inside the world, before km 100.**
- *Paper strip:* moves 1 cm per 100 m. Pen offset = car roll, +-45 degrees = full width. Your best trip is already printed in faded brown, tonight is drawn in blue. When you pass your record the brown stops, the paper ahead is blank and the slot's little bell rings once. That is the whole celebration.
- *Your own wreck:* at the record km sits the car that set it, in its paint, missing the same panels, hazards blinking. Once per run it gives 1 random part at 60% condition and 5 L of its own fuel. It is not placed if you are still driving that same car.
- *Friends:* each player's own best km puts their palm print, in their colour, on the nearest km post.
- Saved by the host's browser: best km, car body, paint, missing parts, roll samples (1000 for 100 km), pencil strokes, reached-Paver flag, line colour. Every joining player sends only best km and colour; the host clamps both.

**Notes for the programmer.**
- 100 km is 100,000 units, where 32-bit positions step by about 8 mm. Shift the world origin every 1 to 2 km and store road distance as segment index + offset.
- The road generator needs a constant mean heading, or the blink will not stay ahead. Build order: line opacity, strip, wreck, blink and chime, props, Paver.
- Testing needs a start-at-km switch from day one. Nobody will drive three hours to check wet paint.

## D. Questions for the owner

1. **How long should the first arrival take?** Default: km 100, about 3 to 4 hours with stops, over several evenings, saved in the host's browser.
2. **What happens when everyone dies or the car is lost?** Default: you wake at the last depot you passed, which dispenses one terrible free car. The old car stays where it died. Money is kept, unsecured cargo is lost.
3. **How nasty may friends be to each other?** Default: melee and thrown junk shove friends but do no damage; everything else (wrong fuel, letting go, leaning the wrong way) is always allowed.
