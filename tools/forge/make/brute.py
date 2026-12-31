import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _run = forge.run; forge.run = lambda: None                                 # engines2 lends its pieces, its own engines are not made
from engines2 import *; forge.run = _run; from forge import *; forge.MAKE.clear(); apply = forge.apply
# The engine of the show truck: the bottom end of the big V8, on top a blower half as big as the block, a scoop with three red flaps, eight short pipes that end in the open.


@thing
def engineBrute():
    M = Mats(block=lambda: paint(name='block', color='#c4541f', tex='concrete_wall_003', size=.10, contrast=.4, rough=.42, bump=.4, wear=.45, worn='#77726b', worn_metal=.6, dirt=.55, rust=.08), lid=lambda: castalu(name='lid', color='#b9b7af', dirt=.45, wear=.6, worn='#e2dfd6'), case=lambda: castalu(name='case', color='#b4b1a8', dirt=.55, wear=.6, worn='#dedbd2'), tube=lambda: steel(name='tube', color='#8a6f58', dirt=.4, rust=.18, rough=.38, metal=.85, wear=.1), cogs=lambda: castalu(name='cog', color='#85837c', dirt=.6, wear=.2), white=lambda: paint(name='filt', color='#c08a22', wear=.3, dirt=.5), chr=lambda: chrome(dirt=.2), flap=lambda: paint(name='flap', color='#c22a1a', rough=.35, wear=.4, rust=0., dirt=.3), blue=lambda: paint(name='blue', color='#2c4f8c', rough=.4, wear=.4, rust=0., dirt=.3), red=RED)
    Z = [-.178, -.062, .054, .170]; block(M, Z, name='8V 8200'); pan(M, fins=6); rear(M); starter(M); mounts(M); oilfilter(M); dipstick(M); ends = ironheads(M, Z, M.dull, dz=.048)
    for b in BANKS():
        # lids milled from one piece, three broad ribs along them
        c = -.003; loft([b.ring(.140, .462, .008, .300, c, -.006), b.ring(.140, .462, .008, .308, c, -.006), b.ring(.122, .446, .010, .309, c, -.006), b.ring(.112, .436, .010, .350, c, -.006)], M.lid, (0, 1), 30)
        for o in (-.034, 0, .034): loft([[b.P(h, c + o + a * w, z) for a, z in ((-1, -.205 + e), (1, -.205 + e), (1, .193 - e), (-1, .193 - e))] for w, h, e in ((.0085, .349, 0), (.0065, .3575, .006))], M.lid, (0, 1), 20)
        screws([b.P(.3095, c + q * .066, z) for q in (-1, 1) for z in (-.200, -.105, -.010, .090, .190)], tuple(b.U), .0068, M.steel)
        # four short pipes: out of the head, a bend, up and back, cut off at a slant
        s = b.s
        for i, z in enumerate(Z):
            b.rod([(.079, .220), (.089, .220), (.089, .264), (.079, .264)], z - .024, z + .024, M.tube, (1, 1)); e = (s * (.352 - .004 * i), .196 + .004 * i, z - .066); P = [b.P(.241, .082, z), b.P(.243, .112, z), (s * .312, -.012, z - .004), (s * .346, .070, z - .028), e]; keep(pipe(P, .0205, M.tube, 8, 2, [1, 1, 1, 1, 1.12], (0, 0))); mouth(e, (s * .06, .93, -.30), .0230, M.tube, M.dark, 9, .0030, .020)
            nut(b.P(.224, .090, z + .021), tuple(b.O), .0062, M.brass, .007); nut(b.P(.258, .090, z - .021), tuple(b.O), .0062, M.brass, .007)
    b = Bank(1, .010); neck(M, b.P(.344, -.050, 0)[:2], -.040, .262)
    # the blower: a tall waisted case with ribs, end plates, a long snout to the pulley
    v = [(0, .006), (.052, .010), (.096, .0475), (.138, .0885), (.124, .100), (.098, .112), (0, .112)]; loft([[(x, y, z) for x, y in v + [(-x, y) for x, y in reversed(v[1:-1])]] for z in (-.220, .218)], M.dull, (1, 1), 30)
    sec = lambda k, z: [(x * k, .192 + (y - .192) * k, z) for x, y in ((-.100, .112), (.100, .112), (.126, .142), (.128, .196), (.112, .244), (.074, .268), (-.074, .268), (-.112, .244), (-.128, .196), (-.126, .142))]
    loft([sec(1, -.196), sec(1, .196)], M.case, (0, 0), 40)
    for i in range(10): z = -.168 + i * .0375; loft([sec(.97, z - .0050), sec(1.075, z - .0032), sec(1.075, z + .0032), sec(.97, z + .0050)], M.case, (0, 0), 25)
    for z0, z1 in ((-.212, -.192), (.190, .210)): loft([sec(1.085, z0), sec(1.085, z1)], M.case, (1, 1), 30)
    P_ = [(-.100, .120), (.100, .120), (.127, .160), (-.127, .160), (.127, .210), (-.127, .210), (.096, .258), (-.096, .258), (.035, .274), (-.035, .274)]; screws([(x, y, .210) for x, y in P_], (0, 0, 1), .0070, M.steel); screws([(x, y, -.212) for x, y in P_], (0, 0, -1), .0070, M.steel)
    turn([(.070, .208), (.066, .220), (.050, .230), (.042, .298), (.033, .306), (.016, .308), (.016, .330)], (0, .200, 0), (0, 0, 1), M.case, 14, 35); [turn([(.034, -.211), (.034, -.219), (.028, -.223), (0, -.223)], (s * .056, .196, 0), (0, 0, 1), M.case, 14, 35) for s in ()]
    for s in (-1, 1): turn([(.036, .211), (.036, .220), (.030, .224), (0, .224)], (s * .060, .186, 0), (0, 0, -1), M.case, 13, 35)
    with detail(): word('GULP 14-71', .026, (.060, .278, -.206), (1, 0, 0), (0, 0, -1), M.case) if 0 else None
    # a strap over it, should it ever burst
    for z in (-.120, .110): loft([sec(1.095, z - .016), sec(1.095, z + .016)], M.blue, (0, 0), 30)
    # injector plate with its rails and hoses, then the scoop
    loft([rr(.232, .330, .016, y, 0, -.012) for y in (.270, .290)] + [rr(.222, .320, .014, .296, 0, -.012)], M.black, (0, 1), 30)
    for s in (-1, 1):
        pin((s * .124, .284, -.170), (s * .124, .284, .146), .0082, M.blue, 7); [nut((s * .124, .284, z), (0, 0, k), .0075, M.steel, .010) for z, k in ((-.170, -1), (.146, 1))]
        for z in Z: pin((s * .124, .290, z * .9), (s * .108, .304, z * .9), .0042, M.brass, 5)
        pipe([(s * .124, .284, -.182), (s * .130, .262, -.232), (s * .100, .190, -.250), (s * .050, .110, -.244)], .0068, M.red, 5, 2, None, (0, 0))
    with detail(): [turn([(.046, .0015), (.042, .0015), (.0415, .0002), (0, .0002)], (s * .054, .296, z), (0, 1, 0), M.dark, 26) for s in (-1, 1) for z in (-.09, .07)]
    with part('hat', 'off', hinge=G(0, 0, 0)):                                                # the scoop: a wedge of thin metal, its mouth to the front, three flaps on one shaft
        def ring(z, y0, y1, w, r=.022):
            q = [(w / 2 - r, r, 0), (w / 2 - r, 1, 90), (-(w / 2 - r), 1, 180), (-(w / 2 - r), r, 270)]; o = []; h = y1 - y0
            for (cx, _, a), cy in zip(((w / 2 - r, 0, -90), (w / 2 - r, 0, 0), (-(w / 2 - r), 0, 90), (-(w / 2 - r), 0, 180)), (y0 + r, y1 - r, y1 - r, y0 + r)): o += [(cx + r * cos(math.radians(a + t)), cy + r * sin(math.radians(a + t)), z) for t in (0, 45, 90)]
            return o
        keep(loft([ring(-.176, .298, .340, .190, .012), ring(-.168, .297, .368, .204), ring(-.110, .297, .448, .220), ring(-.020, .297, .512, .240), ring(.090, .297, .548, .270), ring(.162, .300, .558, .296), ring(.170, .298, .560, .300)], M.lid, (1, 0), 38)); keep(loft([ring(.170, .298, .560, .300), ring(.170, .305, .553, .286), ring(.112, .305, .546, .272)], M.lid, (0, 0), 30)); bx(.280, .248, .006, 0, .4245, .1085, M.dark, r=0)
        for x in (-.0470, .0470): bx(.0045, .246, .056, x, .427, .141, M.lid, r=0)
        pin((-.152, .428, .146), (.157, .428, .146), .0052, M.steel, 7); plate(oval(.132, .400, .148, .431, .0085, 2), .005, (.158, 0, 0), M.zinc, 'x', 0); pin((.158, .402, .132), (.158, .306, -.150), .0034, M.steel, 5)
        for x in (-.094, 0, .094): keep(turn([(.0425, -.0018), (.0437, 0), (.0425, .0018), (0, .0020)], (x, .428, .147), (0, -.34, 1), M.flap, 18)); [bx(.0400, .0022, .012, x, .428, .1515, M.steel, (-18, 0, 0), r=0)]
        with detail():
            [turn([(.0055, 0), (.0050, .0025), (0, .0025)], (x + d, .428, .1530), (0, -.34, 1), M.zinc, 12) for x in (-.094, 0, .094) for d in (-.012, .012)]
            [turn([(.0060, 0), (.0052, .0028), (0, .0028)], (s * .118, .4 + 0 * z, z) if 0 else (s * (.118 + .10 * (z + .02) * .5), .325, z), (s, .06, 0), M.steel, 10) for s in (-1, 1) for z in (-.13, -.06, .01, .08, .15)]
        for s in (-1, 1): bx(.026, .010, .040, s * .118, .303, .020, M.steel, r=0); bx(.026, .010, .040, s * .112, .303, -.120, M.steel, r=0)
    tow = cap8(M, (0, .050, -.232), 8, foot=.050, r=.034, body=M.blue, D=(0, .72, -.70)); [leads(M, b, ends[b.s], tow[:8], .368, start=-.222) for b in BANKS()]
    toHose(M, M.alu, z0=.196, y0=.066, x0=-.072)
    def cog(r, z, n):                                                                       # a toothed belt as wide as a hand
        turn([(r + .005, z - .036), (r + .005, z - .0335), (r, z - .033), (r, z + .033), (r + .005, z + .0335), (r + .005, z + .036), (r * .80, z + .0355), (r * .74, z + .018), (r * .40, z + .018), (r * .36, z + .030), (0, z + .030)], (0, 0, 0), (0, 0, 1), M.cogs, n, 35); nut((0, 0, z + .030), (0, 0, 1), r * .17, M.steel, .006)
        with detail(): [turn([(r * .15, .001), (r * .125, .0002), (0, .0002)], (r * .57 * sin(a), r * .57 * cos(a), z + .0184), (0, 0, 1), M.dark, 14) for a in [i / 5 * TAU for i in range(5)]]
    front(M, M.block, M.dull, dz=-.014, crank=lambda: cog(.080, .0320, 16)); spin('blower', (0, .200, .350), lambda: cog(.064, .0070, 14)); belt([(0, CY, .0838), (0, .200, .0678)], .3570, M, .0310, .0042, 24)
    with detail():
        for s in (-1, 1): [bx(.004, .0035, .058, s * (.0838 - .016 * (y - CY) / .37 - .0035), y, .3570, M.belt, r=0) for y in [CY + .02 + i * .012 for i in range(27)]]
    bake('engineBrute', tris=5400)


run()
