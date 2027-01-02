// Every vehicle, engine, battery, wheel and gearbox in PEPI: Drive, as plain numbers. No behaviour here.
//
// FRAME: origin on the GROUND under the middle of the car as it stands on its own wheels. +z front, +x the driver's LEFT, y up. Metres, kg.
// SLOTS: slot = { at: [x, y, z] middle of the part, rot: [x, y, z] euler, fits: tag, size: [w (x), h (y), d (z)] box the part should fill, hinge? }
// CAR ART  carArt[bodyId](e)  draws the shell only (no doors, bonnet, boot lid, bumpers, lamps, seats, wheels, engine: those are separate parts).
//   Moving bits inside the shell are found by object NAME; vehicles.js draws a plain one itself for every name the shell does not have:
//     steer (at `helm`, rotation.z = left), gear (lever at `lever`), key, 'needle:speed|rpm|fuel|temp|volt' (userData.from/to, dials at `dash`, facing the driver),
//     'lamp:oil|battery|heat|engine|brake' (visible = lit), capFuel capOil capCool (at `fillers`, axis = n), drain (at `drain`), 'pedal:gas|brake' (userData.press).
//   Those meshes carry userData.zone = their name. Keep the engine bay under `hood` hollow. Panels in body colour: mesh.userData.paint = true, white vertex colours.
// PART ART partArt[artId](opts): origin at the middle of the part, built for the +x (left) side; opts = { body, slot, size: [w, h, d], side: 1 left | -1 right, paint, state }.
//   artIds: door hood trunk bumper seat lamp mirror exhaust radiator alternator, every id in ENGINES, BATTERIES and WHEELS. Wheels turn about x.

/* ---------- engines ----------
   size: 1..3, fits a bay of the same class or bigger. torque Nm at the crank, curve: [[rpm / max, share of torque], ...]
   fuel: how well each liquid burns 0..1 (missing: poison). oil: what the sump wants (premix: no sump, that share of oil belongs in the fuel).
   from: the first kilometre where it exists (cars, engines, batteries, wheels and gearboxes; the further out, the newer things are). Such things are never on the first car.
   thirst: battery charge per kW and second, on top of what is in the tank. price: coins at a depot.
   heat: how much it leans on the radiator (0 = air cooled). sip: litres per kWh-ish, eats: oil it burns. voice: sound character. */
export const ENGINES = {
  engineSputnip: { name: 'Sputnip', size: 1, weight: 34, box: [.42, .40, .40], torque: 52, idle: 900, max: 5600, inertia: .07, curve: [[0, .35], [.2, .55], [.45, .8], [.7, 1], [.88, .85], [1, .5]], fuel: { petrol: 1, oilThin: .75 }, oil: 'oilThin', premix: .035, oilCap: 0, heat: .25, sip: .55, eats: 0, smoke: .35, voice: { name: 'engine_twostroke', pitch: 1.5, rough: .7 }, look: 'two finned pots like stacked biscuits, one crooked carburettor' },
  engineQuartet: { name: 'Quartet', size: 2, weight: 98, box: [.52, .52, .62], torque: 138, idle: 800, max: 6000, inertia: .16, curve: [[0, .45], [.2, .72], [.5, 1], [.75, .95], [.92, .78], [1, .45]], fuel: { petrol: 1, bio: .3 }, oil: 'oilThin', oilCap: 4, heat: 1, sip: .34, eats: .02, smoke: .02, voice: { name: 'engine_four', pitch: 1, rough: .25 }, look: 'four in a row under a ribbed lid with one missing bolt' },
  engineBasso: { name: 'Basso', size: 3, weight: 215, box: [.72, .58, .74], torque: 395, idle: 620, max: 4800, inertia: .38, curve: [[0, .6], [.18, .86], [.4, 1], [.65, .94], [.88, .7], [1, .4]], fuel: { petrol: 1, bio: .15 }, oil: 'oilThick', oilCap: 6, heat: 1.7, sip: .5, eats: .05, smoke: .03, voice: { name: 'engine_eight', pitch: .62, rough: .45 }, look: 'eight pots in a wide V with a soup-plate air filter' },
  engineClatter: { name: 'Clatter', size: 2, weight: 158, box: [.54, .62, .68], torque: 215, idle: 700, max: 3900, inertia: .34, curve: [[0, .55], [.25, .92], [.45, 1], [.7, .9], [.9, .62], [1, .25]], fuel: { diesel: 1, bio: .72 }, oil: 'oilThick', oilCap: 5.5, heat: 1.1, sip: .27, eats: .02, smoke: .14, diesel: true, voice: { name: 'engine_diesel', pitch: .7, rough: .8 }, look: 'a cast iron cupboard with fat injector pipes' },
  engineFryer: { name: 'Fryer', size: 2, weight: 146, box: [.54, .60, .66], torque: 188, idle: 680, max: 3700, inertia: .36, curve: [[0, .5], [.25, .88], [.45, 1], [.7, .88], [.9, .6], [1, .25]], fuel: { bio: 1, diesel: .9, oilThin: .5 }, oil: 'oilThick', oilCap: 5, heat: .9, sip: .3, eats: .02, smoke: .2, diesel: true, voice: { name: 'engine_fryer', pitch: .66, rough: .65 }, look: 'an oil engine with a chip basket for a fuel filter' },
  engineHum: { name: 'Hum', size: 2, weight: 72, box: [.46, .42, .52], torque: 205, idle: 0, max: 9000, inertia: .05, curve: [[0, 1], [.3, 1], [.5, .72], [.75, .46], [1, .26]], fuel: { acid: 1 }, oil: null, oilCap: 0, heat: .4, sip: .24, eats: 0, smoke: 0, electric: true, voice: { name: 'engine_electric', pitch: 1.3, rough: 0 }, look: 'a smooth drum in a cage: a flow cell that drinks battery acid' },
  engineWhirl: { name: 'Whirl', size: 2, weight: 80, box: [.46, .46, .46], torque: 126, idle: 1000, max: 8600, inertia: .08, curve: [[0, .25], [.2, .48], [.45, .8], [.75, 1], [.93, .92], [1, .6]], fuel: { petrol: 1 }, oil: 'oilThin', oilCap: 3.5, heat: 1.5, sip: .58, eats: .3, smoke: .06, voice: { name: 'engine_rotary', pitch: 1.7, rough: .15 }, look: 'a stack of rounded-triangle plates with a red-hot pipe' },
  engineLawnlord: { name: 'Lawnlord', size: 1, weight: 24, box: [.40, .36, .42], torque: 31, idle: 1100, max: 4000, inertia: .06, curve: [[0, .6], [.3, .9], [.55, 1], [.8, .85], [1, .5]], fuel: { petrol: 1, bio: .8, diesel: .65 }, oil: 'oilThin', oilCap: 1, heat: 0, sip: .5, eats: .03, smoke: .1, pull: true, voice: { name: 'engine_mower', pitch: 1.15, rough: .9 }, look: 'one pot, a pull cord and grass in the fins' },
  // the motorbike's: one pot, light, revs high. Fits a small car too
  engineSingle: { name: 'Single', size: 1, weight: 36, box: [.28, .56, .46], torque: 38, idle: 1100, max: 7400, inertia: .05, curve: [[0, .3], [.2, .5], [.45, .8], [.7, 1], [.9, .9], [1, .6]], fuel: { petrol: 1, bio: .7, oilThin: .3 }, oil: 'oilThin', oilCap: 1, heat: 0, sip: .5, eats: .02, smoke: .05, voice: { name: 'engine_twostroke', pitch: 1.3, rough: .4 }, look: 'one tall finned pot on a round gearbox' },
  // the newer ones
  engineTurbo: { name: 'Turbo Four', from: 6, price: 42, size: 2, weight: 112, box: [.54, .54, .62], torque: 232, idle: 850, max: 6600, inertia: .15, curve: [[0, .3], [.2, .5], [.36, .94], [.5, 1], [.72, .96], [.9, .8], [1, .5]], fuel: { petrol: 1 }, oil: 'oilThin', oilCap: 4, heat: 1.75, sip: .36, eats: .04, smoke: .02, voice: { name: 'engine_four', pitch: 1.12, rough: .2 }, look: 'four in a row with a blue lid and a snail that glows' },
  engineSix: { name: 'Modern Six', from: 12, price: 56, size: 3, weight: 152, box: [.70, .54, .70], torque: 338, idle: 700, max: 6400, inertia: .22, curve: [[0, .55], [.18, .82], [.38, .97], [.6, 1], [.8, .92], [1, .6]], fuel: { petrol: 1, bio: .3 }, oil: 'oilThin', oilCap: 5, heat: 1, sip: .31, eats: .01, smoke: .01, voice: { name: 'engine_eight', pitch: .84, rough: .15 }, look: 'six in a V under one smooth black cover' },
  engineTwin: { name: 'Twin Hum', from: 20, price: 72, size: 3, weight: 118, box: [.72, .46, .56], torque: 430, idle: 0, max: 9500, inertia: .08, curve: [[0, 1], [.32, 1], [.5, .76], [.75, .5], [1, .3]], fuel: { acid: 1 }, oil: null, oilCap: 0, heat: .7, sip: .16, eats: 0, smoke: 0, electric: true, thirst: .00006, voice: { name: 'engine_electric', pitch: 1.12, rough: 0 }, look: 'two drums side by side under a finned box, thick orange cables' },
  engineBlown: { name: 'Blown Eight', from: 24, price: 85, size: 3, weight: 238, box: [.74, .64, .76], torque: 585, idle: 720, max: 6000, inertia: .4, curve: [[0, .62], [.18, .9], [.4, 1], [.7, .97], [.88, .78], [1, .45]], fuel: { petrol: 1 }, oil: 'oilThick', oilCap: 7, heat: 2.15, sip: .6, eats: .06, smoke: .04, voice: { name: 'engine_eight', pitch: .7, rough: .5 }, look: 'eight pots in a wide V, a ribbed blower on top with two open mouths' },
  // Air cooled ones need no radiator (heat under .8). steam: any fire will do, it needs water instead of oil or a battery. lag: seconds until it answers the pedal.
  engineBoxer: { name: 'Flat Twin', from: 3, price: 26, size: 1, weight: 48, box: [.44, .34, .40], torque: 76, idle: 850, max: 5400, inertia: .09, curve: [[0, .5], [.2, .74], [.45, 1], [.7, .95], [.88, .76], [1, .45]], fuel: { petrol: 1, bio: .35 }, oil: 'oilThin', oilCap: 2, heat: .3, sip: .38, eats: .03, smoke: .03, voice: { name: 'engine_twostroke', pitch: .8, rough: .5 }, look: 'two big finned pots lying left and right' },
  engineKettle: { name: 'Steam Engine', from: 7, price: 45, size: 3, weight: 290, box: [.70, .66, .78], torque: 610, idle: 260, max: 2900, inertia: .5, curve: [[0, 1], [.3, 1], [.55, .78], [.8, .5], [1, .25]], fuel: { diesel: 1, bio: 1, petrol: 1, oilThick: .9, oilThin: .9, shine: 1 }, oil: null, oilCap: 0, heat: .3, sip: .62, eats: 0, smoke: .3, pull: true, steam: true, voice: { name: 'pumping', pitch: .8, rough: .9 }, look: 'a riveted boiler with a fire door and two cylinders' },
  enginePancake: { name: 'Flat Six', from: 9, price: 52, size: 2, weight: 128, box: [.58, .50, .62], torque: 262, idle: 800, max: 7000, inertia: .15, curve: [[0, .42], [.2, .65], [.45, .92], [.7, 1], [.88, .88], [1, .55]], fuel: { petrol: 1 }, oil: 'oilThin', oilCap: 6, heat: .6, sip: .4, eats: .08, smoke: .02, voice: { name: 'engine_rotary', pitch: .72, rough: .3 }, look: 'six lying down, an upright fan in a round shroud' },
  engineTug: { name: 'Boat Diesel', from: 11, price: 60, size: 3, weight: 340, box: [.62, .66, .80], torque: 690, idle: 420, max: 3000, inertia: .7, curve: [[0, .8], [.2, 1], [.5, .98], [.75, .85], [.92, .55], [1, .2]], fuel: { diesel: 1, bio: .9, oilThin: .4 }, oil: 'oilThick', oilCap: 9, heat: 1.2, sip: .22, eats: .02, smoke: .18, diesel: true, voice: { name: 'engine_diesel', pitch: .5, rough: .9 }, look: 'four huge pots, each with a head of its own' },
  engineRadial: { name: 'Aircraft Radial', from: 15, price: 74, size: 3, weight: 225, box: [.76, .66, .56], torque: 540, idle: 520, max: 3800, inertia: .45, curve: [[0, .6], [.2, .82], [.45, 1], [.75, .98], [.92, .78], [1, .4]], fuel: { petrol: 1, shine: 1 }, oil: 'oilThick', oilCap: 10, heat: .7, sip: .55, eats: .5, smoke: .12, voice: { name: 'engine_eight', pitch: .58, rough: .8 }, look: 'seven finned pots in a star' },
  // the long black one's own (CARS.limo). from: never dealt, never sold
  engineRegal: { name: 'Quiet Twelve', from: 1e9, price: 180, size: 3, weight: 268, box: [.72, .56, .80], torque: 1180, idle: 560, max: 6400, inertia: .42, curve: [[0, .74], [.14, .94], [.34, 1], [.66, .98], [.86, .84], [1, .56]], fuel: { petrol: 1, shine: 1 }, oil: 'oilThin', oilCap: 9, heat: 1.5, sip: .34, eats: .01, smoke: .005, voice: { name: 'engine_eight', pitch: .62, rough: .04 }, look: 'twelve pots in a V under two long polished lids, all brass and black' },
  // the fast one's own (CARS.sixteen), the same
  engineSixteen: { name: 'Quad Sixteen', from: 1e9, price: 320, size: 3, weight: 385, box: [.76, .62, .80], torque: 1250, idle: 680, max: 6600, inertia: .46, curve: [[0, .42], [.14, .68], [.32, 1], [.84, 1], [.93, .88], [1, .5]], fuel: { petrol: 1, shine: 1 }, oil: 'oilThin', oilCap: 12, heat: 2.1, sip: .92, eats: .02, smoke: .005, voice: { name: 'engine_eight', pitch: .92, rough: .08 }, look: 'sixteen pots in a W under a broad plenum, a snail at each corner' },
  engineBrute: { name: 'Methanol Brute', from: 1e9, price: 210, size: 3, weight: 296, box: [.76, .72, .76], torque: 1700, idle: 780, max: 6000, inertia: .55, curve: [[0, .66], [.14, .9], [.34, 1], [.66, .97], [.86, .8], [1, .5]], fuel: { petrol: 1, shine: 1 }, oil: 'oilThick', oilCap: 11, heat: 2.6, sip: .70, eats: .05, smoke: .03, flame: true, voice: { name: 'engine_eight', pitch: .56, rough: .6 }, look: 'a huge ribbed blower on eight pots, a scoop with three red flaps, eight short pipes and nothing behind them. Drinks petrol like water' },
  engineTurbine: { name: 'Gas Turbine', from: 28, price: 95, size: 3, weight: 130, box: [.56, .54, .80], torque: 640, idle: 1500, max: 7600, inertia: .3, lag: 1.1, curve: [[0, .55], [.3, .7], [.6, .92], [.85, 1], [1, .85]], fuel: { diesel: 1, petrol: 1, bio: .9, shine: 1 }, oil: 'oilThin', oilCap: 3, heat: .55, sip: 1.05, eats: 0, smoke: 0, flame: true, voice: { name: 'gas_jet', pitch: 1.1, rough: 0 }, look: 'a wide intake full of blades and a blue-burnt cone' },
};

/* ---------- batteries: cap = how much, kick = starting strength, keep = 0..1 how well it holds charge ---------- */
export const BATTERIES = {
  batteryPebble: { name: 'Pebble', weight: 6, box: [.18, .16, .13], cap: .45, kick: .6, keep: .9 },
  batteryBrick: { name: 'Brick', weight: 14, box: [.26, .20, .18], cap: 1, kick: 1, keep: .95 },
  batteryOxtwin: { name: 'Oxtwin', weight: 29, box: [.44, .24, .22], cap: 2.2, kick: 1.35, keep: .97 },
  batteryPickle: { name: 'Pickle Jars', weight: 11, box: [.34, .22, .20], cap: .7, kick: .8, keep: .55 },
  batterySliver: { name: 'Sliver', weight: 5, box: [.30, .10, .22], cap: 1.3, kick: 1.25, keep: .995 },
  batteryVault: { name: 'Vault', from: 9, weight: 24, box: [.42, .20, .22], cap: 3.4, kick: 1.5, keep: .99 },
  batteryForklift: { name: 'Forklift Battery', from: 5, price: 34, weight: 56, box: [.44, .24, .24], cap: 7.5, kick: 1.4, keep: .97 },
  batteryCells: { name: 'Cell Pack', from: 22, price: 58, weight: 11, box: [.40, .14, .22], cap: 5.5, kick: 2, keep: .998 },
};

/* ---------- wheels: the contract's `round` numbers, plus loose = how well it copes off the road 0..1 ---------- */
export const WHEELS = {
  wheelCrumb: { name: 'Crumb', weight: 7, round: { r: .23, w: .12, grip: .82, bounce: .12, lumps: 0, hp: 1, loose: .35 }, look: 'pram-sized, one thick white ring' },
  wheelPlain: { name: 'Plain', weight: 14, round: { r: .30, w: .17, grip: .92, bounce: .06, lumps: 0, hp: 1, loose: .45 }, look: 'pressed steel, five round holes' },
  wheelPillow: { name: 'Pillow', weight: 17, round: { r: .34, w: .21, grip: .84, bounce: .22, lumps: .02, hp: 1, loose: .5 }, look: 'fat cream-walled tyre, dish hubcap' },
  wheelMudlark: { name: 'Mudlark', weight: 24, round: { r: .39, w: .25, grip: .88, bounce: .12, lumps: .03, hp: 1, loose: .85 }, look: 'chunky blocks, eight bolts' },
  wheelLick: { name: 'Lick', weight: 15, round: { r: .31, w: .27, grip: 1.12, bounce: .03, lumps: 0, hp: 1, loose: .15 }, look: 'smooth, wide, thin star spokes' },
  wheelCarter: { name: 'Carter', weight: 19, round: { r: .37, w: .08, grip: .5, bounce: .02, lumps: .09, hp: 1, loose: .4 }, look: 'wooden spokes and an iron hoop' },
  wheelGrubber: { name: 'Grubber', weight: 34, round: { r: .47, w: .30, grip: .86, bounce: .16, lumps: .04, hp: 1, loose: 1 }, look: 'farm lugs in a chevron' },
  wheelHalo: { name: 'Halo', weight: 13, round: { r: .33, w: .18, grip: .98, bounce: .04, lumps: 0, hp: 1, loose: .35 }, look: 'closed smooth disc with one glowing arc' },
  wheelSpoke: { name: 'Spoke', weight: 9, round: { r: .31, w: .11, grip: .94, bounce: .06, lumps: 0, hp: .9, loose: .6 }, look: 'motorbike wheel, thin wire spokes' },
  wheelGravel: { name: 'Gravel', from: 5, weight: 15, round: { r: .33, w: .20, grip: 1.03, bounce: .06, lumps: .01, hp: 1, loose: .92 }, look: 'white rally rim, eight spokes, small blocks' },
  wheelTrail: { name: 'Trail', from: 11, weight: 26, round: { r: .41, w: .27, grip: .98, bounce: .09, lumps: .015, hp: 1, loose: 1 }, look: 'tall blocks on a black star rim' },
  wheelHaul: { name: 'Hauler', from: 9, weight: 44, round: { r: .56, w: .33, grip: .96, bounce: .1, lumps: .02, hp: 1, loose: 1 }, look: 'hip-high lorry tyre, deep blocks, ten bolts' },
  wheelScout: { name: 'Scout', from: 1e9, weight: 40, round: { r: .45, w: .25, grip: .97, bounce: .05, lumps: .01, hp: 1, loose: 1 }, look: 'army tyre filled with rubber, a split steel rim. No bullet lets the air out: there is none' },
  wheelVelvet: { name: 'Velvet', from: 1e9, price: 90, weight: 25, round: { r: .35, w: .30, grip: 1.42, bounce: .015, lumps: 0, hp: 1, loose: .05, swift: 62 }, look: 'ten thin arms and a strip of rubber, wider than a hand is long' },      // swift: made for speed, see rollV in vehicles.js
  wheelGiant: { name: 'Big Pepi', from: 1e9, weight: 58, round: { r: .84, w: .62, grip: .97, bounce: .2, lumps: .012, hp: 1, loose: 1 }, look: 'chest-high tractor tyre, lugs as thick as an arm, a deep dish of a rim' },
};

/* ---------- radiators, alternators and exhausts that are not the ordinary ones. is: the slot they fit ----------
   radiators: cool = how much heat they carry away, 1 is the ordinary one. fans: they move their own air when the car stands, on battery. tough: no crash makes them leak. thin: they leak more easily
   alternators: charge, 1 is the ordinary one. low: charges at idle, too.    exhausts: power, loud (added to the engine, 0 is the ordinary one), flames */
export const PARTS = {
  radiatorTruck: { is: 'radiator', name: 'Truck Radiator', from: 4, price: 24, weight: 17, cool: 1.55 },
  radiatorFans: { is: 'radiator', name: 'Radiator with Fans', from: 7, price: 30, weight: 12, cool: 1.1, fans: .75 },
  radiatorAlloy: { is: 'radiator', name: 'Racing Radiator', from: 13, price: 44, weight: 5, cool: 1.8, thin: 1 },
  radiatorHouse: { is: 'radiator', name: 'House Radiator', price: 9, weight: 25, cool: .62, tough: 1 },
  dynamo: { is: 'alternator', name: 'Dynamo', price: 7, weight: 9, charge: .45, low: 1 },
  alternatorTruck: { is: 'alternator', name: 'Truck Alternator', from: 6, price: 28, weight: 12, charge: 2.8 },
  exhaustStraight: { is: 'exhaust', name: 'Straight Pipe', price: 8, weight: 3, power: 1.05, loud: .3 },
  exhaustQuiet: { is: 'exhaust', name: 'Truck Silencer', price: 12, weight: 14, power: .96, loud: -.3 },
  exhaustTwin: { is: 'exhaust', name: 'Sports Exhaust', from: 8, price: 30, weight: 7, power: 1.08, loud: .12 },
  exhaustStubs: { is: 'exhaust', name: 'Stub Pipes', from: 12, price: 26, weight: 4, power: 1.11, loud: .5, flames: 1 },
};
/* ---------- what is bolted onto an engine: one thing on top, one at its side ----------
   gain: extra torque at full effect, from .. to: share of the top speed where it comes in, heat and sip: how much more of both */
export const TUNE = {
  bigCarbs: { name: 'Twin Carburettors', at: 'top', from: 4, price: 30, weight: 8, box: [.30, .24, .40], gain: .16, on: [.3, .6], heat: 1.08, sip: 1.18, petrol: 1 },
  turboKit: { name: 'Turbocharger', at: 'side', from: 8, price: 48, weight: 11, box: [.30, .26, .28], gain: .4, on: [.28, .55], heat: 1.3, sip: 1, lag: .7 },
  blower: { name: 'Supercharger', at: 'top', from: 14, price: 62, weight: 19, box: [.34, .34, .46], gain: .34, on: [0, .15], heat: 1.32, sip: 1.12 },
};
/* ---------- made for the outside of a car ---------- */
export const RIGS = {
  solarPanel: { name: 'Solar Panel', from: 2, price: 26, weight: 9, box: [1.0, .05, .62] },
  windCharger: { name: 'Wind Generator', from: 5, price: 28, weight: 7, box: [.52, .62, .46] },
  wing: { name: 'Wing', from: 6, price: 22, weight: 8, box: [1.3, .30, .36] },
  gunseat: { name: 'Gunner Seat', from: 4, price: 60, weight: 34, box: [.60, 1.12, .60], sit: { at: [0, .62, 0], out: [0, .5, -1] } },
};

/* ---------- brakes for one axle, instead of the ones the car came with ----------
   force: how hard, 1 is what it was built with. fade: how much of that is gone when they are far too hot. room: how much warmth they swallow until then. air: how fast they cool.
   bite: how much more the tyre holds while one brakes, because the wheel is kept just short of locking: this makes the way shorter, force alone does not. hold: what is left when it locks all the same. lag: seconds until they take hold. cold: share of the force until they are warm */
export const BRAKES0 = { drum: { force: 1, fade: .55, room: .34, hold: .55 }, disc: { force: 1, fade: .35, room: .46, hold: .55, air: 1.25 } };      // those
export const BRAKES = {
  brakesDrum: { name: 'Drum Brakes', price: 8, weight: 18, box: [.46, .20, .36], force: 1, fade: .5, room: .42, hold: .55 },
  brakesDisc: { name: 'Disc Brakes', from: 2, price: 20, weight: 15, box: [.46, .20, .36], force: 1.15, fade: .3, room: .60, hold: .45, air: 1.4, bite: 1.07 },
  brakesTruck: { name: 'Truck Brakes', from: 5, price: 30, weight: 46, box: [.46, .24, .36], force: 1.6, fade: .25, room: 1.25, hold: .5, lag: .12, bite: 1.14 },
  brakesVented: { name: 'Vented Discs', from: 8, price: 44, weight: 17, box: [.46, .20, .36], force: 1.35, fade: .15, room: .95, hold: .4, air: 2, bite: 1.16 },
  brakesRace: { name: 'Racing Brakes', from: 15, price: 78, weight: 9, box: [.46, .20, .36], force: 1.6, fade: 0, room: 1.4, hold: .4, air: 1.6, cold: .5, bite: 1.28 },
};
/* ---------- springs for one axle, instead of the ones the car came with ----------
   lift: metres higher, up: what the rams add when they stand, hz and damp: times stiffer, travel: times as far, wide: metres further out on each side */
export const SPRINGS = {
  springsTruck: { name: 'Truck Springs', from: 2, price: 22, weight: 26, box: [.39, .176, .40], lift: .12, hz: 1.2, damp: 1.15, travel: 1.25 },
  springsLow: { name: 'Lowering Springs', from: 3, price: 24, weight: 12, box: [.29, .144, .33], lift: -.07, hz: 1.4, damp: 1.25, travel: .75 },
  springsRams: { name: 'Hydraulic Rams', from: 7, price: 58, weight: 21, box: [.39, .112, .26], lift: -.05, up: .26, hz: 1.15, damp: 1.1, travel: 1.1 },
  springsLong: { name: 'Long Travel Springs', from: 9, price: 46, weight: 19, box: [.51, .152, .35], lift: .16, hz: .95, damp: 1.5, travel: 2.2 },
  springsStilts: { name: 'Stilts', from: 13, price: 64, weight: 38, box: [.585, .121, .28], lift: .36, wide: .17, hz: 1.1, damp: 1.6, travel: 1.8 },
};
/* ---------- the turret of the Weevil: bolted onto the ring of its roof, brings its own gun (mods/turret.js) ---------- */
export const TURRETS = { turret: { name: 'Turret', from: 1e9, price: 160, weight: 52, box: [1.06, .50, 1.06] } };

/* ---------- gearboxes: overall ratios, crank turns per wheel turn. shift: seconds without drive ---------- */
export const GEARBOXES = {
  threeSpeed: { name: 'Three Wishes', weight: 27, ratios: [13.5, 7.6, 4.3], reverse: 14, shift: .55, clunk: .7, look: 'a cast lump with one long bolt' },
  fourSpeed: { name: 'Fourfold', weight: 21, ratios: [14.5, 8.3, 5.4, 3.9], reverse: 14, shift: .4, clunk: .4, look: 'ribbed alloy, a patched corner' },
  fiveSpeed: { name: 'High Five', weight: 24, ratios: [12.8, 7.8, 5.5, 4.2, 3.3], reverse: 12.5, shift: .22, clunk: .25, look: 'slim ribbed case' },
  sixSpeed: { name: 'Sixpence', weight: 20, ratios: [11.5, 7.4, 5.4, 4.2, 3.4, 2.8], reverse: 11.5, shift: .1, clunk: .1, rare: true, look: 'machined bright, small and tidy' },
  haulFive: { name: 'Oxbow', weight: 46, ratios: [22, 12.6, 7.7, 5.1, 3.9], reverse: 21, shift: .5, clunk: .6, look: 'square iron with a drain plug as big as a fist' },
  crawler: { name: 'Molasses', weight: 52, ratios: [52, 28, 15.6], reverse: 46, shift: .6, clunk: .9, look: 'a fat drum that has never hurried' },
  direct: { name: 'Straight Answer', weight: 11, ratios: [8.6], reverse: 8.6, shift: 0, clunk: 0, look: 'a smooth plug, no choices' },
  belt: { name: 'Rubber Rumour', weight: 14, ratios: [19, 13, 9, 7, 5.6], reverse: 18, shift: .08, clunk: 0, look: 'two cones and a belt in a cage' },
  twinClutch: { name: 'Quickstep', from: 10, weight: 26, ratios: [13.2, 8.4, 5.9, 4.5, 3.5, 2.8], reverse: 12.5, shift: .03, clunk: .03, rare: true, look: 'a smooth grey shell with two drums side by side' },
  sevenSlip: { name: 'Sevenfold', from: 1e9, weight: 62, ratios: [11.4, 7.4, 5.3, 4.05, 3.2, 2.6, 2.12], reverse: 11, shift: .03, clunk: .02, rare: true, look: 'long and ribbed, seven bands, two clutches' },
};

/* ---------- bodies ---------- */
const HP = Math.PI / 2, R3 = v => Math.round(v * 1000) / 1000;
// The short form below is unfolded into slots, seats and collision boxes, so all of them always agree.
function car(id, c) {
  const { L, W, H, clear, belt, axles, track, wheelR, cabin: [c0, c1], doors = [] } = c, hw = W / 2, s = {}, S = (name, at, fits, size, more) => { s[name] = { at: at.map(R3), rot: [0, 0, 0], fits, size: size.map(R3), ...more }; };
  for (const [name, z, x = 1] of axles) { if (x) for (const [side, k] of [['L', 1], ['R', -1]]) S('wheel' + name + side, [k * track / 2, wheelR, z], 'round', [.2, wheelR * 2, wheelR * 2]); else S('wheel' + name, [0, wheelR, z], 'round', [.2, wheelR * 2, wheelR * 2]); }
  const e = c.engine; S('engine', e.at, 'engine' + e.size, [[.44, .42, .44], [.58, .64, .72], [.76, .66, .80]][e.size - 1]);
  S('battery', c.battery, 'battery', [.44, .24, .22], c.batteryTurned && { rot: [0, HP, 0] }); S('radiator', c.radiator, 'radiator', [Math.min(.62, W * .45), .42, .08]); S('alternator', c.alternator, 'alternator', [.17, .17, .19]);
  S('gearbox', [c.lever[0], Math.max(c.clear + .16, c.lever[1] - .15), c.lever[2]], 'gearbox', [.24, .22, .36]);
  if (c.hood) S('hood', c.hood.at, 'hood', c.hood.size, { hinge: c.hood.hinge, rot: c.hood.rot || [0, 0, 0] });
  if (c.trunk) S('trunk', c.trunk.at, 'trunk', c.trunk.size, { hinge: c.trunk.hinge, rot: c.trunk.rot || [0, 0, 0] });
  // door: z range; hinge is on its front edge or it slides back along the side (slide)
  doors.forEach(([z0, z1, more = {}], i) => { for (const [side, k] of [['L', 1], ['R', -1]]) if (!more.only || more.only === side) S('door' + (i ? 'B' : '') + side, [k * (hw - .035), (clear + .06 + (more.top || H - .12)) / 2, (z0 + z1) / 2], 'door', [.07, (more.top || H - .12) - clear - .06, z1 - z0], { belt, hinge: more.slide ? { slide: [k * .09, 0, -(z1 - z0) * .92] } : { at: [k * .02, 0, (z1 - z0) / 2], axis: 'y', angle: k * -1.15 } }); });
  c.seats.forEach(([name, x, y, z, back]) => S(name, [x, y, z], 'seat', c.seatSize || [.48, .85, .52], { rot: [0, back ? Math.PI : 0, 0] }));
  S('bumperF', [0, c.bumperY, L / 2 + .02], 'bumper', [W * .96, .17, .14]); S('bumperB', [0, c.bumperY, -L / 2 - .02], 'bumper', [W * .96, .17, .14], { rot: [0, Math.PI, 0] });
  S('lampL', [c.lamp[0], c.lamp[1], c.lamp[2]], 'lamp', [.2, .2, .12]); if (c.lamp[0]) S('lampR', [-c.lamp[0], c.lamp[1], c.lamp[2]], 'lamp', [.2, .2, .12]);
  if (c.turret) S('turret', c.turret, 'turret', [1.1, .5, 1.1]);
  S('exhaust', c.exhaust, 'exhaust', [.1, .1, .7], { rot: c.stack ? [-HP, 0, 0] : [0, 0, 0] }); S('mirror', [hw + .09, belt + .09, c1 - .12], 'mirror', [.2, .14, .06]);
  if (c.roof !== false) S('roof', [0, H, (c0 + c1) / 2 - .1], 'roofload', [W * .8, .04, (c1 - c0) * .75]);
  if (c.bed) S('bed', [0, c.bed.y, (c.bed.z0 + c.bed.z1) / 2], 'bedload', [c.bed.w, .04, c.bed.z1 - c.bed.z0], { wall: c.bed.wall });
  // collision: boxes [w, h, d] at [x, y, z]; `slot` boxes only exist while that part is on and shut; cut = bevelled long edges
  const boxes = [], B = (w, h, d, x, y, z, more) => { if (w > .01 && h > .01 && d > .01) boxes.push({ size: [w, h, d].map(R3), at: [x, y, z].map(R3), ...more }); };
  B(W * .94, .09, L - .1, 0, clear + .045, 0, { cut: .03 });
  const hoodTop = c.hoodY, tailTop = c.tailY, nose = L / 2 - c1, tail = c0 + L / 2;
  if (hoodTop) B(W * .96, hoodTop - clear - .09, nose - .04, 0, (hoodTop + clear + .09) / 2, (c1 + L / 2 - .04) / 2, { cut: .12 });
  if (tailTop && tail > .15) {
    if (c.boot) { const y = (tailTop + clear) / 2, h = tailTop - clear - .08; for (const k of [1, -1]) B(.06, h, tail - .05, k * (hw - .05), y, (c0 - L / 2) / 2); B(W * .9, h, .06, 0, y, -L / 2 + .05); B(W * .86, .04, tail - .1, 0, tailTop - .02, (c0 - L / 2) / 2, { slot: c.boot }); B(W * .86, .5, .04, 0, Math.min(tailTop, clear + .6) - .25, c0); }
    else B(W * .96, tailTop - clear - .09, tail - .04, 0, (tailTop + clear + .09) / 2, (c0 - L / 2 + .04) / 2, { cut: .12 });
  }
  if (c.roof !== false) { const r0 = c0 + (c.rake?.[0] || .1), r1 = c1 - (c.rake?.[1] || .35); B(W - (c.tuck || .14), .08, r1 - r0, 0, H - .04, (r0 + r1) / 2, { cut: .035 }); for (const k of [1, -1]) for (const z of [r0 + .05, r1 - .05]) B(.06, H - belt, .06, k * (hw - (c.tuck || .14) / 2 - .04), (H + belt) / 2, z); }
  const cuts = doors.map(([z0, z1, m = {}], i) => ({ z0, z1, m, i })).sort((a, b) => a.z0 - b.z0), wh = belt - clear - .06, wy = (belt + clear + .06) / 2;
  for (const [side, k] of [['L', 1], ['R', -1]]) {
    let z = c0; for (const { z0, z1, m, i } of cuts) { if (m.only && m.only !== side) continue; B(.06, wh, z0 - z, k * (hw - .04), wy, (z + z0) / 2); B(.06, wh, z1 - z0, k * (hw - .04), wy, (z0 + z1) / 2, { slot: 'door' + (i ? 'B' : '') + side }); z = z1; }
    if (c.sides !== false) B(.06, wh, c1 - z, k * (hw - .04), wy, (z + c1) / 2);
  }
  if (c.dashBox !== false) B(W * .86, .3, .2, 0, belt - .15, c1 - .12);
  if (c.bed) { const { y, z0, z1, w, wall } = c.bed; B(w, .06, z1 - z0, 0, y - .03, (z0 + z1) / 2); if (wall) { for (const k of [1, -1]) B(.05, wall, z1 - z0, k * w / 2, y + wall / 2, (z0 + z1) / 2); B(w, wall, .05, 0, y + wall / 2, z1 - .02); B(w, wall, .05, 0, y + wall / 2, z0, { slot: c.bed.gate }); } }
  boxes.push(...(c.extra || []));
  const f = c.fillers.fuel, fillers = {}; for (const k in c.fillers) { const F = c.fillers[k], l = (F.out || 0) / Math.hypot(...F.n); fillers[k] = { ...F, at: F.at.map((v, i) => v + F.n[i] * l) }; }      // out: how far the neck stands out of the bodywork along n, so no metal lies over the hole (test/vehicles/holes.js)
  return { id, ...c, slots: s, boxes, fillers, drain: { at: [f.at[0], Math.max(clear + .08, .3), f.at[2]], n: f.n } };
}

export const CARS = {
  // 1. A bread bin with a visor. Two seats, engine behind them, luggage in front. Light, hoppy, noisy, tips when you sneeze.
  pip: car('pip', {
    name: 'Pip', era: 'old', look: 'a bread bin on casters: rounded box, one huge visor-like front window, engine under a slatted lid at the back', paint: '#e3a72f',
    L: 2.5, W: 1.26, H: 1.42, clear: .18, belt: .82, cabin: [-.52, .78], hoodY: .74, tailY: .80, rake: [.12, .3], tuck: .16, track: 1.06, wheelR: .23, axles: [['F', .86], ['B', -.80]], wheel: 'wheelCrumb',
    mass: 225, com: [0, .46, -.05], drive: 'B', steer: .62, travel: .1, hz: 2.0, damp: .3, brake: 5200, drag: .95, side: 2.6, box: 'fourSpeed',
    dial: 120, engine: { at: [0, .44, -.90], size: 1, stock: 'engineSputnip' }, battery: [-.345, .545, -.86], batteryTurned: true, stockBattery: 'batteryPebble', radiator: [0, .47, -1.165], alternator: [.32, .40, -.82],
    hood: { at: [0, .80, -.88], size: [1.02, .04, .62], hinge: { at: [0, 0, .31], axis: 'x', angle: 1.1 } }, trunk: { at: [0, .75, 1.0], size: [1.0, .04, .42], hinge: { at: [0, 0, -.21], axis: 'x', angle: -1.1 } },
    doors: [[-.38, .62]], seats: [['seatL', .28, .56, -.12], ['seatR', -.28, .56, -.12]], seatSize: [.42, .72, .46], sit: [[.28, 1.13, .02], [-.28, 1.13, .02]],
    bumperY: .34, lamp: [.42, .60, 1.23], exhaust: [-.30, .20, -1.05], fillers: { fuel: { at: [.60, .72, -.72], n: [1, .35, 0], out: 0.028 }, oil: { at: [.10, .68, -.86], n: [0, 1, 0] }, cool: { at: [.20, .74, -1.10], n: [0, 1, 0] } },
    dash: { at: [.28, .80, .60], tilt: .45, dials: ['speed', 'fuel'], w: .26 }, helm: { at: [.28, .76, .42], tilt: .75, r: .15, kind: 'hoop' }, lever: [0, .46, .36], tank: 18, oil: 2, cool: 2,
  }),
  // 2. A sofa that learned to roll. Heavy, soft, wallows, floats over holes, needs a field to stop.
  mallow: car('mallow', {
    name: 'Mallow', era: 'old', look: 'a long sofa of a saloon: one low swell from nose to tail, thick rounded sills, no fins and no chrome grille, a wide slot mouth', paint: '#7fa39b',
    L: 5.1, W: 1.84, H: 1.46, clear: .20, belt: .90, cabin: [-1.15, 1.02], hoodY: .88, tailY: .90, rake: [.45, .55], tuck: .32, track: 1.54, wheelR: .34, axles: [['F', 1.52], ['B', -1.45]], wheel: 'wheelPillow', boot: 'trunk',
    mass: 1050, com: [0, .67, .02], drive: 'B', steer: .60, travel: .2, hz: 1.12, damp: .2, brake: 14500, drag: 1.32, side: 6.2, box: 'threeSpeed',
    engine: { at: [0, .55, 1.62], size: 3, stock: 'engineBasso' }, battery: [.58, .62, 1.30], stockBattery: 'batteryBrick', radiator: [0, .56, 2.24], alternator: [-.36, .66, 1.95],
    hood: { at: [0, .91, 1.76], size: [1.52, .05, 1.36], hinge: { at: [0, 0, -.68], axis: 'x', angle: -1.05 } }, trunk: { at: [0, .92, -1.86], size: [1.48, .05, 1.16], hinge: { at: [0, 0, .58], axis: 'x', angle: 1.1 } },
    doors: [[-.05, .92], [-1.02, -.07]], seats: [['seatL', .42, .62, .12], ['seatR', -.42, .62, .12], ['seatBL', .42, .62, -.78], ['seatBR', -.42, .62, -.78]], seatSize: [.62, .82, .60], sit: [[.42, 1.20, .28], [-.42, 1.20, .28], [.42, 1.18, -.62], [-.42, 1.18, -.62]],
    bumperY: .44, lamp: [.68, .68, 2.50], exhaust: [-.52, .22, -2.20], fillers: { fuel: { at: [.90, .74, -1.62], n: [1, .3, 0], out: 0.01 }, oil: { at: [.18, .84, 1.58], n: [0, 1, 0] }, cool: { at: [0, .81, 2.22], n: [0, 1, 0] } },
    dash: { at: [.42, .92, .86], tilt: .4, dials: ['speed', 'fuel', 'temp', 'volt'], w: .62 }, helm: { at: [.42, .84, .62], tilt: .55, r: .21, kind: 'thin' }, lever: [.04, .82, .66], tank: 65, oil: 6, cool: 10,
  }),
  // 3. A clean modern cube that drinks battery acid. Heavy in the floor, silent, quick off the line, sulks in sand.
  wattle: car('wattle', {
    name: 'Wattle', era: 'modern', look: 'a smooth upright cube with softened corners, blank face, one light strip slot, deep glass', paint: '#d8dde0', wall: -1.12,      // wall: the back of the rear seats is solid, the boot ends there
    L: 3.8, W: 1.74, H: 1.60, clear: .17, belt: .92, cabin: [-1.10, 1.20], hoodY: .92, tailY: .92, rake: [.08, .42], tuck: .16, track: 1.52, wheelR: .33, axles: [['F', 1.28], ['B', -1.24]], wheel: 'wheelHalo', boot: 'none',
    mass: 1080, com: [0, .60, -.02], drive: 'F', steer: .64, travel: .12, hz: 1.7, damp: .36, brake: 15500, drag: .98, side: 5.2, box: 'direct',
    engine: { at: [0, .46, 1.42], size: 2, stock: 'engineHum' }, battery: [.52, .60, 1.56], stockBattery: 'batterySliver', radiator: [0, .52, 1.78], alternator: [-.44, .52, 1.38],
    hood: { at: [0, .94, 1.52], size: [1.40, .04, .62], hinge: { at: [0, 0, -.31], axis: 'x', angle: -1.15 } }, trunk: { at: [0, 1.05, -1.86], size: [1.46, .94, .06], hinge: { at: [0, .47, 0], axis: 'x', angle: 1.35 } },
    doors: [[.02, 1.05], [-.95, 0]], seats: [['seatL', .40, .66, .22], ['seatR', -.40, .66, .22], ['seatBL', .40, .66, -.66], ['seatBR', -.40, .66, -.66]], sit: [[.40, 1.30, .36], [-.40, 1.30, .36], [.40, 1.28, -.52], [-.40, 1.28, -.52]],
    bumperY: .40, lamp: [.64, .72, 1.88], exhaust: [-.50, .19, -1.50], fillers: { fuel: { at: [.85, .80, -1.24], n: [1, .3, 0], out: 0.03 }, oil: { at: [.16, .72, 1.40], n: [0, 1, 0] }, cool: { at: [-.20, .78, 1.72], n: [0, 1, 0], out: 0.09 } },
    dash: { at: [.40, .96, 1.02], tilt: .3, dials: ['speed', 'volt', 'fuel'], w: .46, style: 'slab' }, helm: { at: [.40, .92, .74], tilt: .45, r: .18, kind: 'yoke' }, lever: [0, .74, .66], tank: 40, oil: 4, cool: 6,
  }),
  // 4. A working animal. Flat bed with low boards, stiff behind, light tail when empty.
  muckle: car('muckle', {
    name: 'Muckle', era: 'old', look: 'a blunt cab like a tool chest in front of a plank bed, square shoulders, a snub nose with vertical slats', paint: '#a8482f',
    L: 4.9, W: 1.86, H: 1.80, clear: .30, belt: 1.12, cabin: [-.35, .95], hoodY: 1.10, tailY: 0, rake: [.06, .3], tuck: .18, track: 1.56, wheelR: .39, axles: [['F', 1.55], ['B', -1.42]], wheel: 'wheelMudlark',
    mass: 1080, com: [0, .72, .12], drive: 'B', steer: .58, travel: .19, hz: 1.75, damp: .26, brake: 15000, drag: 1.3, side: 5.6, box: 'haulFive',
    engine: { at: [0, .74, 1.60], size: 3, stock: 'engineClatter' }, battery: [.60, .80, 1.26], stockBattery: 'batteryOxtwin', radiator: [0, .78, 2.16], alternator: [-.40, .88, 1.92],
    hood: { at: [0, 1.13, 1.68], size: [1.44, .05, 1.36], hinge: { at: [0, 0, -.68], axis: 'x', angle: -1.0 } }, trunk: { at: [0, 1.02, -2.42], size: [1.66, .40, .06], hinge: { at: [0, -.20, 0], axis: 'x', angle: -1.5 } },
    doors: [[-.20, .85]], seats: [['seatL', .42, .84, .10], ['seatR', -.42, .84, .10]], sit: [[.42, 1.48, .24], [-.42, 1.48, .24]], bed: { y: .84, z0: -2.40, z1: -.45, w: 1.70, wall: .36, gate: 'trunk' },
    bumperY: .56, lamp: [.70, .86, 2.40], exhaust: [-.62, .30, -1.30], fillers: { fuel: { at: [.93, .92, -.62], n: [1, .3, 0], out: 0.01 }, oil: { at: [.18, 1.06, 1.56], n: [0, 1, 0] }, cool: { at: [0, 1.03, 2.14], n: [0, 1, 0] } },
    dash: { at: [.42, 1.14, .80], tilt: .35, dials: ['speed', 'rpm', 'fuel', 'temp'], w: .56 }, helm: { at: [.42, 1.08, .56], tilt: .65, r: .20, kind: 'thick' }, lever: [0, .82, .65], tank: 80, oil: 6, cool: 10,
  }),
  // 5. A pantry with an engine. Tall, narrow for its height, a sail in the wind, swallows cargo.
  pantry: car('pantry', {
    name: 'Pantry', era: 'modern', look: 'a tall cupboard van: flat ribbed sides, stubby sloped nose, one sliding side door, double-height back', paint: '#c9c2a8',
    L: 5.0, W: 1.86, H: 2.36, clear: .24, belt: 1.18, cabin: [-2.38, 1.62], hoodY: 1.14, tailY: 0, rake: [.04, .55], tuck: .10, track: 1.60, wheelR: .33, axles: [['F', 1.62], ['B', -1.56]], wheel: 'wheelPlain',
    mass: 1260, com: [0, .86, .12], drive: 'F', steer: .60, travel: .17, hz: 1.45, damp: .25, brake: 16500, drag: 1.7, side: 10.6, box: 'haulFive',
    engine: { at: [0, .66, 1.92], size: 2, stock: 'engineFryer' }, battery: [.58, .72, 1.80], stockBattery: 'batteryBrick', radiator: [0, .66, 2.34], alternator: [-.44, .78, 2.0],
    hood: { at: [0, 1.17, 2.02], size: [1.46, .05, .72], hinge: { at: [0, 0, -.36], axis: 'x', angle: -1.05 }, rot: [.16, 0, 0] }, trunk: { at: [0, 1.30, -2.46], size: [1.64, 1.90, .06], hinge: { at: [0, .95, 0], axis: 'x', angle: 1.5 } },
    doors: [[.44, 1.46, { top: 2.0 }], [-1.10, .24, { slide: true, only: 'R', top: 2.14 }]], seats: [['seatL', .48, .92, .74], ['seatR', -.48, .92, .74], ['seatBL', .50, .78, -.42]], sit: [[.48, 1.62, .88], [-.48, 1.62, .88], [.50, 1.44, -.30]], bed: { y: .42, z0: -2.30, z1: -.75, w: 1.56, wall: 0 },
    bumperY: .48, lamp: [.72, .82, 2.46], exhaust: [-.62, .26, -2.05], fillers: { fuel: { at: [.92, .96, -.30], n: [1, .3, 0], out: 0.03 }, oil: { at: [.18, .98, 1.90], n: [0, 1, 0] }, cool: { at: [0, .92, 2.30], n: [0, 1, 0], out: .14 } },
    extra: [{ size: [1.7, 1.86, .05], at: [0, 1.30, -2.44], slot: 'trunk' }, { size: [.05, 1.0, 2.5], at: [.88, 1.74, -1.15] }, { size: [.05, 1.0, 1.2], at: [-.88, 1.74, -1.78] }],
    dash: { at: [.48, 1.22, 1.44], tilt: .3, dials: ['speed', 'fuel', 'temp'], w: .50 }, helm: { at: [.48, 1.14, 1.20], tilt: .8, r: .22, kind: 'thick' }, lever: [.05, .98, 1.18], tank: 70, oil: 5.5, cool: 9,
  }),
  // 6. A door wedge with a grudge. Low, wide, engine behind your ears, terrible anywhere but on tarmac.
  shiv: car('shiv', {
    name: 'Shiv', era: 'modern', look: 'one folded sheet: a plain doorstop wedge with a single crease, cut-off tail full of slots, tiny side windows', paint: '#5a3f8f',
    L: 4.05, W: 1.88, H: 1.10, clear: .12, belt: .74, cabin: [-.55, .82], hoodY: .58, tailY: .80, rake: [.10, .72], tuck: .44, track: 1.64, wheelR: .31, axles: [['F', 1.28], ['B', -1.22]], wheel: 'wheelLick',
    mass: 790, com: [0, .43, -.10], drive: 'B', steer: .54, travel: .08, hz: 2.5, damp: .45, brake: 17500, drag: .312, side: 3.6, box: 'fiveSpeed',
    dial: 200, engine: { at: [0, .46, -1.18], size: 3, stock: 'engineWhirl' }, battery: [.42, .42, -1.70], stockBattery: 'batterySliver', radiator: [-.17, .45, -1.70], alternator: [-.36, .52, -.90],
    hood: { at: [0, .82, -1.26], size: [1.42, .04, 1.12], hinge: { at: [0, 0, .56], axis: 'x', angle: 1.0 } }, trunk: { at: [0, .56, 1.38], size: [1.40, .04, .88], hinge: { at: [0, 0, -.44], axis: 'x', angle: -1.0 }, rot: [.18, 0, 0] },
    doors: [[-.42, .70, { top: .98 }]], seats: [['seatL', .40, .40, -.12], ['seatR', -.40, .40, -.12]], seatSize: [.50, .62, .66], head: .05, sit: [[.40, .90, .02], [-.40, .90, .02]],
    bumperY: .30, lamp: [.70, .46, 1.94], exhaust: [-.34, .22, -1.78], fillers: { fuel: { at: [.88, .74, -.74], n: [.8, .8, 0], out: 0.05 }, oil: { at: [.16, .74, -1.12], n: [0, 1, 0] }, cool: { at: [-.33, .70, -1.70], n: [0, 1, 0] } },
    dash: { at: [.40, .72, .60], tilt: .25, dials: ['rpm', 'speed', 'temp', 'fuel'], w: .50, style: 'slab' }, helm: { at: [.40, .68, .40], tilt: .3, r: .16, kind: 'flat' }, lever: [0, .46, .24], tank: 55, oil: 4, cool: 8,
  }),
  // 7. A wardrobe on a tricycle. One wheel in front, driver in the middle, falls over with dignity.
  tippet: car('tippet', {
    name: 'Tippet', era: 'old', look: 'an upright sentry box leaning over a single front wheel, bench and tray behind, driver dead centre', paint: '#4f7f57',
    L: 2.95, W: 1.34, H: 1.72, clear: .22, belt: 1.00, cabin: [-.72, .86], hoodY: .84, tailY: .86, rake: [.10, .22], tuck: .14, track: 1.16, wheelR: .23, axles: [['F', 1.06, 0], ['B', -.88]], wheel: 'wheelCrumb',
    mass: 265, com: [0, .60, -.18], drive: 'B', steer: .85, travel: .13, hz: 1.6, damp: .22, brake: 5200, drag: .95, side: 3.6, box: 'fourSpeed',
    dial: 100, engine: { at: [0, .50, -1.12], size: 1, stock: 'engineLawnlord' }, battery: [.36, .48, -.86], stockBattery: 'batteryPebble', radiator: [0, .52, -1.38], alternator: [-.32, .46, -1.0],
    hood: { at: [0, .88, -1.10], size: [1.08, .04, .68], hinge: { at: [0, 0, .34], axis: 'x', angle: 1.1 } },
    doors: [[-.05, .72, { only: 'L' }]], seats: [['seatL', 0, .66, .16], ['seatBL', .32, .64, -.46], ['seatBR', -.32, .64, -.46]], seatSize: [.42, .74, .44], sit: [[0, 1.36, .30], [.32, 1.30, -.34], [-.32, 1.30, -.34]],
    bumperY: .38, lamp: [0, .92, 1.44], exhaust: [-.40, .24, -1.25], fillers: { fuel: { at: [.64, .80, -.90], n: [1, .35, 0], out: 0.032 }, oil: { at: [.12, .72, -1.08], n: [0, 1, 0] }, cool: { at: [0, .77, -1.36], n: [0, 1, 0] } },
    dash: { at: [0, 1.00, .74], tilt: .4, dials: ['speed', 'fuel'], w: .26 }, helm: { at: [0, .96, .56], tilt: .9, r: .19, kind: 'tiller' }, lever: [-.35, .62, .40], tank: 16, oil: 1, cool: 2,
  }),
  // 8. The Choir: everybody in, everybody sings. Long, tall, slow to answer, folds up on fast bends.
  choir: car('choir', {
    name: 'Choir', era: 'old', look: 'a small bus like a row of tall arched windows between two rounded ends, engine under a flap at the back, folding door', paint: '#c86b4a',
    L: 6.6, W: 2.14, H: 2.52, clear: .28, belt: 1.32, cabin: [-3.10, 3.10], hoodY: 0, tailY: 0, rake: [.08, .28], tuck: .14, track: 1.82, wheelR: .39, axles: [['F', 1.95], ['B', -1.85]], wheel: 'wheelMudlark',
    mass: 2350, com: [0, .98, -.05], drive: 'B', steer: .66, travel: .18, hz: 1.35, damp: .24, brake: 28000, drag: 2.3, side: 14, box: 'haulFive',
    engine: { at: [0, .72, -2.84], size: 3, stock: 'engineClatter' }, battery: [.78, .66, -2.78], stockBattery: 'batteryOxtwin', radiator: [-.62, .74, -3.08], alternator: [.42, .86, -2.92],
    hood: { at: [0, .82, -3.27], size: [1.60, .86, .05], hinge: { at: [0, .43, 0], axis: 'x', angle: 1.35 } },
    doors: [[2.00, 2.90, { only: 'R', top: 2.3 }]], seats: [['seatL', .62, 1.0, 2.05], ['seatR', -.62, .96, 1.15], ['seatBL', .62, .96, .55], ['seatBR', -.62, .96, .10], ['seatCL', .62, .96, -.55], ['seatCR', -.62, .96, -.95]], sit: [[.62, 1.74, 2.22], [-.62, 1.66, 1.27], [.62, 1.66, .67], [-.62, 1.66, .22], [.62, 1.66, -.43], [-.62, 1.66, -.83]],
    bed: { y: .46, z0: -2.30, z1: -1.35, w: 1.80, wall: 0 }, bumperY: .52, lamp: [.82, .82, 3.28], exhaust: [.60, .30, -3.0], fillers: { fuel: { at: [1.06, .92, -1.05], n: [1, .3, 0], out: 0.042 }, oil: { at: [.16, 1.04, -2.98], n: [0, .6, -1] }, cool: { at: [-.62, 1.02, -3.12], n: [0, .7, -1], out: .035 } },
    extra: [{ size: [2.0, 1.0, .08], at: [0, .84, 3.22] }, { size: [2.0, .5, .06], at: [0, 1.55, -3.2] }, { size: [1.6, .86, .05], at: [0, .82, -3.24], slot: 'hood' }, { size: [1.9, .05, .8], at: [0, 1.22, -2.78] }, { size: [1.9, .8, .05], at: [0, .82, -2.38] }],
    dash: { at: [.56, 1.36, 2.92], tilt: .5, dials: ['speed', 'rpm', 'fuel', 'temp', 'volt'], w: .70 }, helm: { at: [.62, 1.24, 2.62], tilt: 1.1, r: .27, kind: 'bus' }, lever: [.14, 1.0, 2.5], tank: 110, oil: 8, cool: 16,
  }),
  // 9. Six fat wheels and no hurry. Climbs anything, tops out at a jog, steers at both ends.
  grub: car('grub', { radio: [-.74, 1.07, .40],      // no dashboard: it stands on the mudguard
   
    name: 'Grub', era: 'modern', look: 'a squat six-wheeled field crawler: a tub between two banks of fat wheels, engine naked in front, a hoop over one sprung seat, a flat deck behind', paint: '#c7b22a',
    L: 3.6, W: 1.90, H: 2.05, clear: .46, belt: 1.02, cabin: [-.55, .55], hoodY: 0, tailY: 0, rake: [.30, .30], tuck: .5, track: 1.58, wheelR: .47, axles: [['F', 1.22], ['M', 0], ['B', -1.22]], wheel: 'wheelGrubber', sides: false, dashBox: false,
    mass: 1180, com: [0, .66, -.05], drive: 'FMB', steer: .46, steerBack: true, travel: .24, hz: 1.6, damp: .32, brake: 21000, drag: 1.4, side: 3.4, box: 'crawler',
    dial: 80, engine: { at: [0, .98, 1.20], size: 3, stock: 'engineClatter' }, battery: [.48, .82, .78], stockBattery: 'batteryBrick', radiator: [0, 1.02, 1.70], alternator: [-.40, 1.0, 1.02],
    hood: { at: [0, 1.40, 1.18], size: [.92, .05, 1.10], hinge: { at: [0, 0, -.55], axis: 'x', angle: -1.0 } },
    seats: [['seatL', 0, 1.12, -.10], ['seatR', -.56, .98, -.62]], sit: [[0, 1.80, .02], [-.56, 1.56, -.50]], bed: { y: .96, z0: -1.75, z1: -.85, w: 1.30, wall: .14 },
    bumperY: .66, lamp: [.36, 1.22, 1.76], exhaust: [.42, 1.62, .86], stack: true, fillers: { fuel: { at: [.62, .98, -.48], n: [.5, 1, 0], out: 0.077 }, oil: { at: [.18, 1.30, 1.16], n: [0, 1, 0] }, cool: { at: [0, 1.27, 1.68], n: [0, 1, 0] } },
    extra: [{ size: [.9, .34, 1.3], at: [0, .72, 1.12] }], dash: { at: [0, 1.30, .50], tilt: .5, dials: ['speed', 'fuel', 'temp'], w: .42 }, helm: { at: [0, 1.28, .34], tilt: 1.0, r: .20, kind: 'thick' }, lever: [.37, 1.0, .20], tank: 60, oil: 6, cool: 9,
  }),
  // ---- newer cars: nobody starts with one of these, they stand somewhere down the road ----
  // 10. A hatchback that was built for a stage nobody timed. Light, eager on dirt, all four wheels pull.
  nettle: car('nettle', {
    name: 'Nettle', from: 6, era: 'modern', look: 'a short upright hatchback with wide dark arches, two stripes, a wing over the rear window and four round eyes', paint: '#d94f2b', wall: -1.07,
    L: 3.9, W: 1.76, H: 1.48, clear: .22, belt: .90, cabin: [-1.05, 1.08], hoodY: .90, tailY: .90, rake: [.08, .50], tuck: .20, track: 1.52, wheelR: .33, axles: [['F', 1.27], ['B', -1.23]], wheel: 'wheelGravel', boot: 'none',
    mass: 860, com: [0, .50, .02], drive: 'FB', steer: .66, travel: .18, hz: 1.95, damp: .40, brake: 17500, drag: .74, side: 4.4, box: 'fiveSpeed',
    dial: 200, engine: { at: [0, .47, 1.40], size: 2, stock: 'engineTurbo' }, battery: [.52, .58, 1.56], stockBattery: 'batterySliver', radiator: [0, .53, 1.78], alternator: [-.44, .52, 1.36],
    hood: { at: [0, .92, 1.47], size: [1.40, .04, .74], hinge: { at: [0, 0, -.37], axis: 'x', angle: -1.1 } }, trunk: { at: [0, .985, -1.90], size: [1.46, .83, .06], hinge: { at: [0, .415, 0], axis: 'x', angle: 1.35 } },
    doors: [[-.02, .98], [-.93, -.04]], seats: [['seatL', .39, .61, .14], ['seatR', -.39, .61, .14], ['seatBL', .39, .61, -.68], ['seatBR', -.39, .61, -.68]], seatSize: [.50, .76, .54], head: .05, sit: [[.39, 1.19, .28], [-.39, 1.19, .28], [.39, 1.18, -.54], [-.39, 1.18, -.54]],
    bumperY: .42, lamp: [.60, .68, 1.90], exhaust: [-.50, .23, -1.56], fillers: { fuel: { at: [.86, .78, -1.30], n: [1, .3, 0], out: 0.063 }, oil: { at: [.16, .71, 1.38], n: [0, 1, 0] }, cool: { at: [-.20, .78, 1.72], n: [0, 1, 0] } },
    dash: { at: [.39, .95, .89], tilt: .32, dials: ['speed', 'rpm', 'temp', 'fuel'], w: .50, style: 'slab' }, helm: { at: [.39, .90, .61], tilt: .5, r: .18, kind: 'thick' }, lever: [0, .72, .56], tank: 48, oil: 4, cool: 8,
  }),
  // 11. A tall box on long legs. Five seats, a boot like a shed, and it does not care where the road is.
  tusker: car('tusker', {
    name: 'Tusker', from: 12, era: 'modern', look: 'a tall square wagon on big wheels, flat bonnet, a pipe to breathe through and four lamps on the roof', paint: '#5f6f4a', wall: -1.17,
    L: 4.7, W: 1.96, H: 2.00, clear: .38, belt: 1.20, cabin: [-1.15, 1.02], hoodY: 1.18, tailY: 1.18, rake: [.08, .32], tuck: .16, track: 1.68, wheelR: .41, axles: [['F', 1.52], ['B', -1.44]], wheel: 'wheelTrail', boot: 'none',
    mass: 1580, com: [0, .60, .04], drive: 'FB', steer: .54, travel: .26, hz: 1.55, damp: .36, brake: 22500, drag: 1.4, side: 6.8, box: 'haulFive',
    engine: { at: [0, .82, 1.62], size: 3, stock: 'engineSix' }, battery: [.64, .92, 1.28], stockBattery: 'batteryOxtwin', radiator: [0, .86, 2.18], alternator: [-.42, .94, 1.94],
    hood: { at: [0, 1.21, 1.67], size: [1.54, .05, 1.22], hinge: { at: [0, 0, -.61], axis: 'x', angle: -1.0 } }, trunk: { at: [0, 1.36, -2.31], size: [1.62, 1.12, .06], hinge: { at: [0, .56, 0], axis: 'x', angle: 1.4 } },
    doors: [[-.02, .93], [-1.02, -.04]], seats: [['seatL', .46, .92, .10], ['seatR', -.46, .92, .10], ['seatBL', .56, .92, -.76], ['seatBR', -.56, .92, -.76], ['seatBM', 0, .92, -.76]], seatSize: [.52, .85, .52], sit: [[.46, 1.60, .24], [-.46, 1.60, .24], [.56, 1.58, -.62], [-.56, 1.58, -.62], [0, 1.58, -.62]],
    bumperY: .62, lamp: [.70, .92, 2.34], exhaust: [-.62, .38, -1.90], fillers: { fuel: { at: [.96, 1.02, -1.80], n: [1, .3, 0], out: 0.016 }, oil: { at: [.18, 1.12, 1.58], n: [0, 1, 0] }, cool: { at: [0, 1.11, 2.14], n: [0, 1, 0] } },
    dash: { at: [.46, 1.25, .84], tilt: .35, dials: ['speed', 'rpm', 'fuel', 'temp'], w: .56 }, helm: { at: [.46, 1.18, .58], tilt: .6, r: .20, kind: 'thick' }, lever: [0, .98, .52], tank: 85, oil: 7, cool: 12,
  }),
  // 13. A field tractor that ate a lorry: cab and bed on one frame, six wheels as high as your hip, all of them pull. Carries what nothing else carries; ropes hold it (lash.js).
  drover: car('drover', {
    name: 'Drover', from: 9, era: 'modern', look: 'a tall square cab on six huge wheels, a short snub bonnet, black round arches and a long steel bed on the same frame', paint: '#c98a2b',
    L: 7.0, W: 2.30, H: 2.70, clear: .56, belt: 1.78, cabin: [.36, 1.80], hoodY: 1.62, tailY: 0, rake: [.05, .26], tuck: .16, track: 1.92, wheelR: .56, axles: [['F', 2.50], ['M', -1.22], ['B', -2.56]], wheel: 'wheelHaul',
    mass: 3300, com: [0, .86, .25], drive: 'FMB', steer: .56, travel: .27, hz: 1.5, damp: .36, brake: 47000, drag: 2.2, side: 9, box: 'haulFive',
    dial: 140, engine: { at: [0, 1.10, 2.52], size: 3, stock: 'engineTug' }, battery: [.66, 1.14, 2.02], stockBattery: 'batteryOxtwin', radiator: [0, 1.14, 3.20], alternator: [-.46, 1.24, 2.92],
    hood: { at: [0, 1.625, 2.60], size: [1.56, .05, 1.46], hinge: { at: [0, 0, -.73], axis: 'x', angle: -1.0 } }, trunk: { at: [0, 1.51, -3.46], size: [2.06, .54, .06], hinge: { at: [0, -.27, 0], axis: 'x', angle: -1.5 } },
    doors: [[.52, 1.70]], seats: [['seatL', .56, 1.46, .86], ['seatR', -.56, 1.46, .86]], seatSize: [.54, .88, .54], sit: [[.56, 2.14, 1.00], [-.56, 2.14, 1.00]], bed: { y: 1.24, z0: -3.44, z1: .20, w: 2.10, wall: .50, gate: 'trunk' },
    bumperY: .86, lamp: [.84, 1.14, 3.46], exhaust: [-.98, 2.10, .27], stack: true, fillers: { fuel: { at: [1.12, 1.02, .02], n: [1, .3, 0], out: .02 }, oil: { at: [.22, 1.54, 2.46], n: [0, 1, 0] }, cool: { at: [0, 1.51, 3.14], n: [0, 1, 0] } },
    dash: { at: [.56, 1.82, 1.63], tilt: .35, dials: ['speed', 'rpm', 'fuel', 'temp'], w: .56 }, helm: { at: [.56, 1.73, 1.38], tilt: .75, r: .24, kind: 'thick' }, lever: [.08, 1.44, 1.34], tank: 160, oil: 10, cool: 18,
  }),
  // 13. Long, black and spotless. Comes up out of the ground in one place (mods/limo.js) and is dealt nowhere. armour: how much of every blow gets through; it looks like any other sheet metal. missile: what its bomb button does. seam: where it comes apart
  limo: car('limo', {
    name: 'Longfellow', from: 1e9, whip: true, armour: .22, missile: true, seam: -.30, era: 'old', look: 'a very long black saloon with an upright bright grille, dark glass, curtains in the back and not a scratch on it', paint: '#0d0d10',
    L: 7.4, W: 1.92, H: 1.55, clear: .25, belt: .97, cabin: [-2.50, 1.98], hoodY: .96, tailY: .96, rake: [.34, .58], tuck: .28, track: 1.62, wheelR: .34, axles: [['F', 2.76], ['B', -2.74]], wheel: 'wheelPillow', boot: 'trunk',
    mass: 2150, com: [0, .62, .05], drive: 'FB', steer: .72, travel: .19, hz: 1.45, damp: .34, brake: 38000, drag: .74, side: 7.4, box: 'twinClutch',
    dial: 260, engine: { at: [0, .62, 2.74], size: 3, stock: 'engineRegal' }, battery: [.60, .70, 2.22], stockBattery: 'batteryVault', radiator: [0, .64, 3.42], alternator: [-.38, .74, 3.14],
    hood: { at: [0, .985, 2.83], size: [1.52, .05, 1.50], hinge: { at: [0, 0, -.75], axis: 'x', angle: -1.0 } }, trunk: { at: [0, .985, -3.12], size: [1.50, .05, .98], hinge: { at: [0, 0, .49], axis: 'x', angle: 1.1 } },
    doors: [[.84, 1.88], [-2.34, -1.28]], seats: [['seatL', .44, .70, 1.06], ['seatR', -.44, .70, 1.06], ['seatCL', .44, .70, -.92], ['seatCR', -.44, .70, -.92], ['seatBL', .44, .70, -2.08], ['seatBR', -.44, .70, -2.08]], seatSize: [.62, .82, .60],
    sit: [[.44, 1.28, 1.22], [-.44, 1.28, 1.22], [.44, 1.26, -.76], [-.44, 1.26, -.76], [.44, 1.26, -1.92], [-.44, 1.26, -1.92]],
    bumperY: .50, lamp: [.72, .74, 3.64], exhaust: [-.54, .27, -3.32], fillers: { fuel: { at: [.93, .81, -3.12], n: [1, .3, 0], out: .01 }, oil: { at: [.18, .91, 2.62], n: [0, 1, 0] }, cool: { at: [0, .88, 3.38], n: [0, 1, 0] } },
    dash: { at: [.44, .99, 1.82], tilt: .4, dials: ['speed', 'rpm', 'fuel', 'temp', 'volt'], w: .64 }, helm: { at: [.44, .92, 1.58], tilt: .55, r: .21, kind: 'thin' }, lever: [.02, .88, 1.62], tank: 130, oil: 9, cool: 16,
  }),
  // 14. A small armoured scout car of an old war: slanting plates as thick as a thumb, four seats, engine behind. Lies in one rare place (yard 'dugout') and nowhere else. armour: a tenth of every blow gets through. shut: nobody leans out and nothing gets at who sits inside; they look through slits.
  //     turret: the ring on its roof is empty, the turret lies somewhere else (yard 'warfield', the roadblock in art/dugout.js). gunner: the seat that then goes up into it, and where its eyes are
  weevil: car('weevil', {
    name: 'Weevil', from: 1e9, whip: true, slits: { at: [.38, 1.485, .814], axis: [0, .511, .86] }, sos: [.02, 1.82, .44], armour: .10, shut: true, without: ['mirror', 'turret'], turret: [0, 2.12, -.14], gunner: { i: 2, at: [0, 2.36, -.14] }, era: 'old', look: 'a small four-wheeled scout car of slanting steel plates, slits to look through, an empty ring on the roof', paint: '#77784f',
    L: 4.2, W: 1.92, H: 1.88, clear: .40, belt: 1.24, cabin: [-.88, .96], hoodY: 1.06, tailY: 1.18, rake: [.14, .36], tuck: .46, track: 1.62, wheelR: .45, axles: [['F', 1.42], ['B', -1.42]], wheel: 'wheelScout',
    mass: 1950, com: [0, .62, -.04], drive: 'FB', steer: .56, travel: .2, hz: 1.7, damp: .4, brake: 30000, drag: 1.5, side: 7.6, box: 'haulFive', dashBox: false,
    dial: 120, engine: { at: [0, .78, -1.56], size: 2, stock: 'engineClatter' }, battery: [.26, 1.0, -1.03], stockBattery: 'batteryOxtwin', radiator: [0, .84, -1.95], alternator: [-.36, .96, -1.20],
    hood: { at: [0, 1.215, -1.46], size: [1.02, .05, 1.04], hinge: { at: [0, 0, .52], axis: 'x', angle: 1.05 } },
    doors: [[-.22, .66, { top: 1.24 }]], seats: [['seatL', .38, .85, .16], ['seatR', -.38, .85, .16], ['seatBL', .38, .85, -.54], ['seatBR', -.38, .85, -.54]], seatSize: [.46, .70, .46], sit: [[.38, 1.54, .40], [-.38, 1.54, .40], [.38, 1.54, -.42], [-.38, 1.54, -.42]],
    bumperY: .62, lamp: [.72, 1.20, 1.70], exhaust: [-.52, .42, -1.86], fillers: { fuel: { at: [.40, 1.02, -2.03], n: [0, .2, -1] }, oil: { at: [.10, 1.13, -1.40], n: [0, 1, 0] }, cool: { at: [0, 1.10, -1.92], n: [0, 1, 0] } },
    extra: [{ size: [.06, .52, 1.36], at: [.79, 1.56, -.08] }, { size: [.06, .52, 1.36], at: [-.79, 1.56, -.08] }, { size: [1.4, .5, .08], at: [0, 1.55, .80] }, { size: [1.4, .6, .08], at: [0, 1.54, -.82] }], dash: { at: [.38, 1.20, .78], tilt: .5, dials: ['speed', 'fuel', 'temp'], w: .34 }, helm: { at: [.38, 1.12, .66], tilt: .85, r: .18, kind: 'thin' }, lever: [0, .94, .34], tank: 90, oil: 8, cool: 14,
  }),
  // 15. The fast one, about 2005: sixteen pots behind two seats, all four wheels pull. Stands in one very rare place (yard 'lockup') and nowhere else. fast: from this speed (m/s) on the air is a wall (the others: 47.5); down: how hard the air presses it on the road
  sixteen: car('sixteen', {
    name: 'Pepi Sixteen', whip: true, brakes: 'brakesVented', L: 4.46, W: 2.0, H: 1.20, clear: .11, belt: .80, cabin: [-.62, .98], hoodY: .74, tailY: .90, rake: [.12, .84], tuck: .56, track: 1.62, wheelR: .35, axles: [['F', 1.36], ['B', -1.35]], wheel: 'wheelVelvet',
    mass: 1080, com: [0, .36, -.02], drive: 'FB', steer: .56, travel: .13, hz: 2.05, damp: .62, brake: 34000, drag: .175, side: 3.2, box: 'sevenSlip', paint: '#a3161b', dial: 420, fast: 112, down: .85, era: 'modern', from: 1e9, run: { F: ['arms', 'disc'], B: ['arms', 'disc'], col: '#8a8d90' },
    engine: { at: [0, .50, -1.16], size: 3, stock: 'engineSixteen' }, battery: [.36, .42, -1.66], tub: .43, stockBattery: 'batterySliver', radiator: [-.17, .43, -1.655], alternator: [-.40, .50, -.86],
    hood: { at: [0, .895, -1.24], size: [1.12, .04, .96], hinge: { at: [0, 0, .48], axis: 'x', angle: 1.0 } }, trunk: { at: [0, .785, 1.40], size: [1.10, .04, .76], hinge: { at: [0, 0, -.38], axis: 'x', angle: -1.0 }, rot: [.15, 0, 0] },
    doors: [[-.52, .82, { top: 1.07 }]], seats: [['seatL', .39, .36, -.14], ['seatR', -.39, .36, -.14]], seatSize: [.50, .74, .66], head: .08, sit: [[.39, .95, .02], [-.39, .95, .02]],
    bumperY: .22, lamp: [.66, .585, 1.95], exhaust: [0, .205, -1.94], fillers: { fuel: { at: [-.80, .80, -.80], n: [-.5, .8, 0] }, oil: { at: [.20, .82, -1.16], n: [0, 1, 0] }, cool: { at: [-.33, .69, -1.655], n: [0, 1, 0] } },
    dash: { at: [.39, .80, .66], tilt: .25, dials: ['speed', 'rpm', 'temp', 'fuel'], w: .46, style: 'round' }, helm: { at: [.39, .74, .44], tilt: .32, r: .17, kind: 'thick' }, lever: [0, .46, .22], tank: 100, oil: 12, cool: 14,
  }),
  // 12. What the people of the big machine kept for the day it turns on them: a crawler walled in with steel, concrete and steel. Stands inside it (bay.js) and nowhere else. A blade in front, slits to look through, six seats in the dark. escape: its fan gives way to this one, it carries no bomb, and the wave takes it apart to the seats (escape.js). tracks: the six wheels run inside two chains; bare: what is left to slide on
  foreman: car('foreman', {
    name: 'Foreman', from: 1e9, whip: true, armour: .2, escape: true, tracks: true, without: ['mirror', 'bumperF', 'bumperB'], bare: { size: [1.5, .24, 2.9], at: [0, .78, -.36] }, era: 'modern', look: 'a bulldozer walled in with slabs of steel and concrete: huge striped blade, two crawler tracks, narrow slits all round, six seats in the dark', paint: '#8f8c80',
    L: 5.8, W: 2.5, H: 2.7, clear: .46, belt: 1.7, cabin: [-2.12, 1.36], hoodY: 1.40, tailY: 0, rake: [.04, .04], tuck: .2, track: 1.94, wheelR: .47, axles: [['F', 1.75], ['M', 0], ['B', -1.75]], wheel: 'wheelGrubber', dashBox: false,
    mass: 3300, com: [0, .72, .0], drive: 'FMB', steer: .5, steerBack: true, travel: .12, hz: 2.1, damp: .8, brake: 46000, drag: 1.7, side: 9, box: 'haulFive',
    dial: 100, engine: { at: [0, .98, 1.98], size: 3, stock: 'engineBasso' }, battery: [.60, .84, 1.60], stockBattery: 'batteryOxtwin', radiator: [0, 1.02, 2.50], alternator: [-.42, 1.0, 1.72],
    hood: { at: [0, 1.42, 1.98], size: [1.84, .06, 1.2], hinge: { at: [0, 0, -.6], axis: 'x', angle: -1.0 } },
    seats: [['seatL', .50, 1.22, .56], ['seatR', -.50, 1.22, .56], ['seatBL', .50, 1.22, -.46], ['seatBR', -.50, 1.22, -.46], ['seatCL', .50, 1.22, -1.48], ['seatCR', -.50, 1.22, -1.48]], sit: [[.50, 1.90, .70], [-.50, 1.90, .70], [.50, 1.90, -.32], [-.50, 1.90, -.32], [.50, 1.90, -1.34], [-.50, 1.90, -1.34]],
    bumperY: .98, lamp: [.84, 1.56, 2.46], exhaust: [-.86, 1.92, 1.62], stack: true, fillers: { fuel: { at: [1.17, 1.34, -1.95], n: [1, 0, 0] }, oil: { at: [.20, 1.33, 1.92], n: [0, 1, 0] }, cool: { at: [0, 1.31, 2.40], n: [0, 1, 0] } },
    extra: [{ size: [2.9, 1.1, .16], at: [0, .74, 2.92] }, { size: [2.2, .8, .1], at: [0, 1.36, -2.16] }, { size: [2.2, .56, .1], at: [0, 2.3, 1.36] }, { size: [2.2, .56, .1], at: [0, 2.3, -2.16] }, { size: [.1, .56, 3.4], at: [1.09, 2.3, -.4] }, { size: [.1, .56, 3.4], at: [-1.09, 2.3, -.4] }], dash: { at: [.50, 1.50, 1.22], tilt: .42, dials: ['speed', 'fuel', 'temp', 'volt'], w: .5 }, helm: { at: [.50, 1.42, 1.02], tilt: 1.0, r: .22, kind: 'thick' }, lever: [.06, 1.06, .86], tank: 90, oil: 8, cool: 14,
  }),
  // 15. A show truck: the cab and the short bed of an old pick-up, standing on a frame of tubes over four wheels as high as a chest. Climbs over whatever is in the way and flattens it. Lives in one rare place (yard 'crushring').
  //     over: how wide it is over its tyres. out: how far from its middle one lands who gets out. walk: steps only people feel, so that they never catch on what it drives over
  gulper: car('gulper', {
    name: 'Gulper', from: 1e9, whip: true, era: 'old', look: 'the round cab and short bed of an old pick-up high up on orange tubes, four wheels as tall as a car, teeth painted round every wheel', paint: '#1f7f7a',
    L: 4.7, W: 1.94, H: 2.98, clear: 1.46, belt: 2.30, cabin: [-.50, .80], hoodY: 2.27, tailY: 0, rake: [.06, .30], tuck: .18, track: 2.38, wheelR: .84, axles: [['F', 1.68], ['B', -1.68]], wheel: 'wheelGiant', over: 3.0, out: 1.86,
    mass: 2900, com: [0, .45, .0], drive: 'FB', steer: .50, travel: .34, hz: 1.2, damp: .5, brake: 60000, drag: 1.7, side: 9, box: 'crawler',
    dial: 160, engine: { at: [0, 1.97, 1.44], size: 3, stock: 'engineBrute' }, battery: [-.80, 1.22, -.42], stockBattery: 'batteryOxtwin', radiator: [0, 1.98, 2.00], alternator: [-.42, 2.05, 1.78],
    hood: { at: [0, 2.295, 1.56], size: [1.46, .05, 1.44], hinge: { at: [0, 0, -.72], axis: 'x', angle: -1.0 } }, trunk: { at: [0, 1.97, -2.32], size: [1.22, .60, .06], hinge: { at: [0, -.30, 0], axis: 'x', angle: -1.5 } },
    doors: [[-.35, .70]], seats: [['seatL', .42, 2.02, -.05], ['seatR', -.42, 2.02, -.05]], seatSize: [.52, .92, .54], sit: [[.42, 2.66, .09], [-.42, 2.66, .09]], bed: { y: 1.68, z0: -2.31, z1: -.62, w: 1.22, wall: .60, gate: 'trunk' },
    bumperY: 1.60, lamp: [.76, 2.00, 2.36], exhaust: [-.46, 2.62, -.86], stack: true, fillers: { fuel: { at: [1.02, 1.32, -.46], n: [1, .55, 0], out: .02 }, oil: { at: [.20, 2.20, 1.60], n: [0, 1, 0] }, cool: { at: [0, 2.21, 1.99], n: [0, 1, 0] } },
    extra: [{ size: [.92, .40, 3.4], at: [0, 1.28, 0] }, { size: [1.14, .06, .30], at: [0, 2.98, -.78] }, { size: [.84, .05, .46], at: [0, .79, 2.59], walk: 1 }, { size: [.54, .05, .22], at: [0, .40, 2.92], walk: 1 }, { size: [1.06, .05, .44], at: [0, .79, -2.615], walk: 1 }, { size: [.60, .05, .22], at: [0, .40, -2.92], walk: 1 }, { size: [.40, .05, .50], at: [1.16, .83, .22], walk: 1 }, { size: [.40, .05, .50], at: [-1.16, .83, .22], walk: 1 }, { size: [.26, .05, .46], at: [1.42, .41, .22], walk: 1 }, { size: [.26, .05, .46], at: [-1.42, .41, .22], walk: 1 }],
    dash: { at: [.42, 2.32, .65], tilt: .35, dials: ['speed', 'rpm', 'fuel', 'temp'], w: .56 }, helm: { at: [.42, 2.25, .42], tilt: .65, r: .19, kind: 'thick' }, lever: [0, 1.99, .48], tank: 300, oil: 11, cool: 20,
  }),
};
export const BODY_IDS = Object.keys(CARS);

/* ---------- trailers: wheels, springs, a bed and a drawbar, nothing that drives. They live in CARS as well, so that everything that asks for a body finds them, but are not counted there: nobody deals one as a car ----------
   tow: the eye at the end of the drawbar. mods/tow.js couples it to the ball every car has under its rear bumper (ballOf) */
const NOPE = [0, .4, 0];
function trailer(id, c) {
  const t = car(id, { hoodY: 0, tailY: 0, tuck: .1, rake: [.05, .05], roof: false, sides: false, dashBox: false, doors: [], seats: [], sit: [[0, -40, 0]], lamp: [0, .4, 0], exhaust: NOPE, battery: NOPE, radiator: NOPE, alternator: NOPE, lever: NOPE, engine: { at: NOPE, size: 1, stock: null }, stockBattery: null, box: null, bumperY: .4,
    drive: '', steer: 0, side: 1.4, drag: .35, tank: 0, oil: 0, cool: 0, dial: 0, fillers: { fuel: { at: NOPE, n: [0, 1, 0] } }, era: 'old', ...c, trailer: true });
  for (const k in t.slots) if (!k.startsWith('wheel') && k !== 'bed') delete t.slots[k]; t.fillers = {}; t.drain = null; const y = c.tow[1], z0 = c.L / 2, z1 = c.tow[2];
  t.leg = t.boxes.push({ size: [.09, .05, .09], at: [0, .03, z1 - .22] }) - 1; t.boxes.push({ size: [.10, .09, z1 - z0 - .05], at: [0, y, (z0 + z1) / 2 - .03] }); return t;      // leg: what it stands on when no car holds it
}
// a bar with an eye, for the nose of any car: whatever it sits on can be pulled as well
export const TOWS = { drawbar: { name: 'Drawbar', from: 2, price: 45, weight: 14, box: [.62, .12, 1.15] } };
export const TRAILERS = {
  tagalong: trailer('tagalong', { name: 'Flat Trailer', L: 2.5, W: 1.66, H: .92, clear: .30, belt: .62, cabin: [-1.0, 1.0], track: 1.46, wheelR: .30, axles: [['B', -.12]], wheel: 'wheelPlain', mass: 135, com: [0, .42, .06], travel: .11, hz: 2.1, damp: .4, brake: 1500, paint: '#6f7a4a', from: 1,
    bed: { y: .56, z0: -1.22, z1: 1.22, w: 1.18, wall: .30 }, tow: [0, .42, 2.12] }),
  longhaul: trailer('longhaul', { name: 'Long Trailer', L: 4.3, W: 2.06, H: .98, clear: .34, belt: .72, cabin: [-1.9, 1.9], track: 1.84, wheelR: .33, axles: [['M', .24], ['B', -.52]], wheel: 'wheelPlain', mass: 330, com: [0, .46, .05], travel: .12, hz: 2, damp: .4, brake: 2600, paint: '#8a4a34', from: 5,
    bed: { y: .64, z0: -2.12, z1: 2.12, w: 1.50, wall: .16 }, tow: [0, .44, 3.10] }),
};
for (const k in TRAILERS) Object.defineProperty(CARS, k, { value: TRAILERS[k], enumerable: false });
export const ballOf = c => c.trailer ? [0, c.tow[1], -c.L / 2 - .12] : [0, Math.min(.46, Math.max(.36, c.bumperY - .06)), -c.L / 2 - .14];
export const PAINTS = ['#e3a72f', '#7fa39b', '#d8dde0', '#a8482f', '#c9c2a8', '#5a3f8f', '#4f7f57', '#c86b4a', '#c7b22a', '#2f4a63', '#8c8f7a', '#d9a7a0', '#33363a', '#6b8fb3'];
