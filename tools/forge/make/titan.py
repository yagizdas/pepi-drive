import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _run = forge.run; forge.run = lambda: None                                 # wheels.py lends its pieces, its own wheels are not made
from wheels import *; forge.run = _run; from forge import *; from wheels import spin, solidm, bar, mesh, loft, lathed, smooth, plate, letters, tyre, turn; forge.MAKE.clear()
# The wheel of the show truck: as high as a chest, lugs like the arms of a man set in arrows, a deep dish of a rim with a ring of bolts round its edge, a planet gear in the middle.


@thing
def wheelTitan():
    low = Low(); R, r = .385, .84; tr = rub(r=r, bead=.395, dusty=.46, groove=1.); rp = rimpaint('#d9d3c2', dusty=.45, r=.385, rust=.14, wear=.28); hb = paint('hub', color='#d2691e', rust=.14, dirt=.45, wear=.35); st = steel(color='#96938b', rust=.18, dirt=.45); bk = inner('#8f8878', rust=.2); dr = castiron(name='drum', color='#4a4642', rust=.25); ring_ = castalu(color='#aaa79e', dirt=.5)
    sec = Sec([(0, .7790), (.120, .7740), (.212, .7560), (.262, .7180), (.294, .6550), (.306, .5900), (.300, .5150), (.281, .4550), (.268, .3960)]); n = 14; u = TAU * r / n
    e = [(-.034, -.128, -.040, .0580), (.105, -.058, .038, .0610), (.235, .046, .152, .0610), (.312, .098, .198, .0300), (.372, .120, .214, .0060)]
    knobs(low, sec, tr, [e, shift(flip(e), .5 * u)], n, r, [('TITAN', .066, .560, 0, .0026, .0022), ('66 x 43 - 25', .036, .560, PI, .0022, .0006), ('SHOW USE ONLY', .024, .555, PI / 2, .0020), ('8 PLY  RUN SOFT', .024, .555, -PI / 2, .0020)], ((.632, .0026, .0026), (.500, .0020, .0020), (.488, .0014, .0014), (.425, .0060, .0050)), .012, .9, 1500, .0036)
    side_low(low, sec, [sec.of(.397), sec.of(.455), sec.of(.540), sec.of(.620), sec.of(.690), .250, .12, 0], 56, .250, kt=.5)
    # the dish: flat round the hub, then a long cone out to the ring of bolts
    pan(low, [(.040, .110), (.040, .198), (.052, .214), (.050, .232), (.026, .262), (.018, .350)], rp, bk, (.262, .350), holes(8, .306, .0215, 36, PI / 8, 1.45), holes(8, .306, .0215, 10, PI / 8, 1.45), 20, 36, r=.010, th=.008)
    well(low, R, .2790, (.018, .350), rp, bk, 56)
    lathed(low, [(.2790, .3560), (.2920, .3580), (.2940, .3640), (.2940, .3900), (.2900, .3960), (.2790, .3990)], ring_, 56, .003, .8, 160)
    lathed(low, [(.150, 0), (.150, .046), (.142, .058), (.118, .062), (.114, .098), (.106, .108), (.058, .112), (.050, .130), (.040, .134)], hb, 26, .004)
    lathed(low, [(.044, .150), (-.070, .150), (-.074, .124), (-.176, .118), (-.182, .100), (-.182, 0)], dr, 22, .006, .5)                   # the drum behind it, up to where the axle ends
    solidm(low, [bar(.146, .034, .020, .100, .9), bar(.250, .030, .018, .066, .9), bar(.346, .014, .018, .020, .9)], round_(8), bk, .003, .5)          # ribs on the back of the disc
    with detail():
        [cyl(.0085, .010, P3(-.180, .078, TAU * i / 8), st, 'x', 6, .0010) for i in range(8)]; spin([(-.120, .122), (-.121, .131), (-.137, .130), (-.138, .120)], st, 96)
        nuts(low, 10, .165, .040, .0170, st, .027, k=.9); [cyl(.0085, .010, P3(.297, .3770, TAU * (i + .5) / 28), st, 'x', 6, .0010) for i in range(28)]; [bolt(P3(.115, .083, TAU * i / 12), 'x', .0072, st) for i in range(12)]; cyl(.018, .012, (.155, 0, 0), st, 'x', 6, .0015); cyl(.008, .008, P3(.146, .036, 1.), brass(), 'x', 6, .001); valve(low, .026, .338, 0., rubber(color='#2b2a29'), brass(), .045, .1)
    done('wheelTitan', low, tr, cage=.012, tris=4200)


run()
