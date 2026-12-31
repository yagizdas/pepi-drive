import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _join, _apply = forge._join, forge.apply; _run = forge.run; forge.run = lambda: None                                 # the others lend their pieces, their own things are not made
import wheels as W, pipes as X; from engines2 import *; lean, _join1 = forge.apply, forge._join; forge.run = _run; from forge import *; forge.MAKE.clear(); apply = forge.apply
# What only the Sixteen has (car_sixteen.py): its engine, its wheel, its exhaust. Points are in the game's axes


def quadturbo(M, s, f):
    """one of the four snails: s side of the car (+1 left), f end of the engine (+1 front). Its hot half looks at the middle, its cold one outwards"""
    x, y, z = s * .296, -.098, f * .155; k = f
    volute((x, y, z - k * .030), .040, .0225, M.hot, 90 if s > 0 else 95, 8, 7, .030); turn([(0, -.050), (.044, -.048), (.044, -.012), (.030, -.006), (.026, .006)], (x, y, z), (0, 0, k), M.hot, 11)
    volute((x, y, z + k * .034), .041, .0200, M.alu, 100 if s > 0 else 80, 8, 7, .036); (turn([(.046, .016), (.046, .046), (.032, .056), (.031, .080), (.034, .082), (.034, .088), (.029, .088), (.024, .062)], (x, y, z), (0, 0, k), M.alu, 13, 35)); turn([(.025, .066), (0, .066)], (x, y, z), (0, 0, k), M.dark, 9); turn([(.009, .066), (.005, .080), (0, .082)], (x, y, z), (0, 0, k), M.bright, 7)
    for i in range(6): a = i / 6 * TAU; bx(.016, .0016, .008, x + .015 * cos(a), y + .015 * sin(a), z + k * .070, M.bright, (28 * cos(a), 0, math.degrees(a)), 0)
    volute((x, y, z - k * .030), .040, .0236, glow('hot', '#ff6a2c'), 90 if s > 0 else 95, 6, 4, .026)


@thing
def engineSixteen():
    forge.apply, forge._join = lean, _join1; r0 = forge.round_; forge.round_ = lambda n, r, low=8: r0(n, r, low) if forge.S.detail else min(n, 10)      # only as round as it has to be: it has sixteen of everything
    """sixteen in a W: two wide banks with a row of pots on each side of them, a broad polished plenum over the valley, a snail at every corner"""
    M = Mats(block=lambda: castalu(name='block', color='#8d8f90', dirt=.45, wear=.35, contrast=.25), lid=lambda: paint(name='lid', color='#17181a', rough=.30, wear=.18, worn='#8a8781', dirt=.25, scratch=.2, bump=.35, blotch=.08, rust=0), black=lambda: paint(name='blackp', color='#1b1c1f', rough=.3, wear=.25, dirt=.3, rust=0, blotch=.1), alu=lambda: castalu(name='alu2', color='#b2b4b5', dirt=.35, wear=.3, contrast=.2), plen=lambda: steel(name='plen', color='#c3c5c6', rough=.24, dirt=.22, rust=0, wear=.15, scratch=.35), pol=lambda: steel(name='pol', color='#bcbec0', rough=.2, dirt=.25, rust=0), hot=lambda: castiron(name='hotm', color='#6a5548', rust=.45, rust_color='#6b3a22', dirt=.35, wear=.15, metal=.35), tube=lambda: steel(name='tube', color='#7d6a58', dirt=.45, rust=.22, rough=.42, metal=.8), red=lambda: paint(name='redp', color='#8c1b1c', rough=.3, wear=.15, dirt=.2, rust=0), white=lambda: paint(name='filt', color='#26292c', wear=.2, dirt=.4), fan=lambda: plastic(name='fanp', color='#1b1c1e', wear=0, dirt=.35), zinc=lambda: steel(name='z', color='#9a9b9a', dirt=.4, rust=0, rough=.4))
    Z = [-.160, -.020, .120]; block(M, Z, plugs=2, bulge=.050, name='W16 8000'); pan(M, fins=7); rear(M); starter(M); mounts(M); oilfilter(M); dipstick(M); Z8 = [-.196 + i * .060 for i in range(8)]
    for b in BANKS():
        s = b.s; b.rod([(-.092, .2145), (.094, .2145), (.100, .226), (.100, .262), (-.092, .262)], -.246, .234, M.block); c = .002; lr = lambda w, d, r, h: b.ring(w, d, r, h, c, -.006, 2)
        loft([lr(.176, .474, .022, .262), lr(.176, .474, .022, .268), lr(.164, .462, .022, .2695), lr(.160, .458, .022, .296), lr(.146, .444, .022, .305)], M.lid, (0, 1), 45); screws([b.P(.268, c + q * .083, z) for q in (-1, 1) for z in (-.215, -.105, .005, .105, .210)], tuple(b.U), .0055, M.steel)
        for i, z in enumerate(Z8):                                       # the pots: eight to a bank, one left, one right
            o = c + (.036 if i % 2 else -.036); firm(loft([[b.P(h, o + r * cos(t), z + r * sin(t)) for t in [TAU * (j + .5) / 8 for j in range(8)]] for r, h in ((.0245, .3035), (.0222, .3160), (.0205, .3345))], M.pol, (0, 1), 40))
            with detail(): turn([(.0218, .0165), (.0224, .0170), (.0224, .0195), (.0218, .020)], b.P(.3035, o, z), tuple(b.U), M.red, 28); turn([(.0100, .0305), (.0095, .0325), (0, .0325)], b.P(.3035, o, z), tuple(b.U), M.dark, 6, 25)
        # out of every head four pipes, two to a snail
        for z in (-.200, -.105, .095, .190):
            f = 1 if z > 0 else -1; q = b.P(.238, .100, z); (pipe([q, b.P(.236, .126, z), (s * .296, -.030, f * .130), (s * .296, -.060, f * .120)], .0175, M.tube, 7, 1, None, (0, 0))); b.rod([(.098, .218), (.106, .218), (.106, .258), (.098, .258)], z - .026, z + .026, M.tube)
        for f in (1, -1):
            quadturbo(M, s, f)
            (pipe([(s * .338, -.080, f * .189), (s * .352, -.010, f * .190), (s * .346, .090, f * .186), (s * .290, .190, f * .160), (s * .200, .226, f * .130), (s * .140, .222, f * .120)], .0195, M.pol, 8, 1, None, (0, 0)))      # squeezed air, over the bank into the plenum
            [clip((s * .3495, y, f * .189), (0, 1, 0), .0195, M) for y in (.030,)]
        pipe([(s * .296, -.120, .060), (s * .296, -.170, -.020), (s * .270, -.210, -.120), (s * .200, -.232, -.240)], .0240, M.hot, 8, 1, [1.1, 1, 1, 1], (1, 0)); mouth((s * .200, -.232, -.240), (-.4, -.2, -1), .0240, M.hot, M.dark, 8, .003)
    # the plenum: broad, low, ribs along it, a red plate with its name
    v = [(0, .006), (.052, .010), (.096, .0475), (.138, .0885), (.124, .100), (.084, .080), (0, .080)]; loft([[(x, y, z) for x, y in v + [(-x, y) for x, y in reversed(v[1:-1])]] for z in (-.226, .214)], M.block, (1, 1), 30); loft([rr(.170, .400, .04, y, 0, -.006) for y in (.078, .180)], M.block, (0, 0))
    bo = lambda w, d, y, r: rr(w, d, r, y, 0, -.004, 2); loft([bo(.250, .440, .168, .045), bo(.284, .474, .180, .055), bo(.290, .480, .208, .058), bo(.276, .466, .232, .055), bo(.236, .426, .248, .045), bo(.150, .340, .2545, .030)], M.plen, (0, 1), 55)
    for x in (-.088, -.060, .060, .088): h = .2495 if abs(x) > .07 else .2540; keep(loft([[(x + a * w, h + o, z) for a, z in ((-1, -.176 + e), (1, -.176 + e), (1, .168 - e), (-1, .168 - e))] for w, o, e in ((.0070, -.010, 0), (.0056, .0065, .008))], M.plen, (0, 1), 25))
    loft([rr(.070, .250, .010, y, 0, -.004, 1) for y in (.250, .2600)] + [rr(.064, .244, .009, .2618, 0, -.004, 1)], M.red, (0, 1), 25)
    with detail(): word('SIXTEEN', .040, (0, .2618, -.004), (0, 0, -1), (-1, 0, 0), M.plen, .0012, .001); word('64 V', .012, (.024, .2618, -.004), (0, 0, -1), (-1, 0, 0), M.plen, .0008)
    for s in (-1, 1):
        for z in (-.150, -.050, .050, .150): (pipe([(s * .118, .176, z), (s * .146, .160, z), (s * .148, .118, z), (s * .138, .092, z)], .0190, M.alu, 7, 1, None, (0, 0)))
        [nut((s * .118, .2415, z), (s * .5, 1, 0), .0060, M.steel, .006) for z in (-.180, -.060, .060, .175)]
    b = Bank(1, .010); neck(M, b.P(.285, -.030, 0)[:2], 0., .262, .200, M.alu); toHose(M, M.alu, z0=.232, y0=.052, x0=-.060)
    front(M, M.black, M.alu, second=compressor, fan=None); forge.round_ = r0; [o.pop('firm') for o in bpy.data.objects if o.get('firm') and not o['part'] and o.dimensions.length > .06 and not o['detail']]; finish('engineSixteen', tris=4200, tex=512, nor=320, mrt=224, sharp=50, cage=.0035, q=72, most=1)


@thing
def wheelVelvet():
    forge.apply, forge._join = _apply, _join                                             # the engines have their own way of thinning out
    low = W.Low(); tr = W.rub('#3b3938', r=.35, bead=.268, dusty=.14, groove=.45); al = steel(name='arm', color='#b9bbbc', rough=.26, dirt=.25, rust=0, scratch=.3); po = chrome(color='#c4c6c7', rough=.16, dirt=.22); dk = steel(name='dk', color='#74767a', rough=.5, dirt=.5, rust=0); st = darksteel(); rd = paint(name='cap', color='#8c1b1c', rough=.3, rust=0, wear=.1, dirt=.2)
    sec = W.Sec([(0, .350), (.092, .3495), (.124, .3455), (.140, .335), (.148, .317), (.1495, .302), (.1465, .287), (.140, .274), (.133, .266)])
    with detail(): W.tyre(sec, tr, W.road(sec, .35, 74, (-.092, -.044, 0, .044, .092), 0., .0055, .0040, ((.052, .084),), (.100, .134), ((.3125, .0010, .0009), (.276, .0018, .0014))), 1300); W.letters('VELVET', .020, .294, 0, sec, tr, .0011, .001); W.letters('VELVET', .020, .294, PI, sec, tr, .0011, .001); W.letters('300 / 30 - 21', .011, .294, PI / 2, sec, tr); W.letters('420 KM/H', .011, .294, -PI / 2, sec, tr)
    W.side_low(low, sec, [sec.of(.267), sec.of(.286), sec.of(.305), sec.of(.324), .118, 0], 48, .118)
    W.open_well(low, .2585, .139, al, dk, 48, polished=po, k=.75)
    # ten thin arms: narrow in the middle, they lean outwards to the edge
    W.solidm(low, [W.bar(.034, .066, .024, .034, .75), W.bar(.085, .070, .019, .030, .62), W.bar(.170, .092, .0195, .028, .60), W.bar(.243, .118, .034, .026, .72)], W.round_(10), al, .0018)
    W.lathed(low, [(.076, .024), (.077, .050), (.072, .062), (.036, .066), (.026, .058), (.026, 0)], al, 28, .003); W.lathed(low, [(.0880, 0), (.0875, .017), (.0850, .0215), (.077, .0235)], po, 18); W.lathed(low, [(.0890, 0), (.0888, .0125), (.0880, .0145)], rd, 16)
    with detail(): W.nuts(low, 5, .046, .0745, .0068, st, .010, PI / 10); W.valve(low, .072, .232, PI / 10, st, brass(), .022)
    W.done('wheelVelvet', low, tr, tris=2800, most=1)


@thing
def exhaust_wide():
    """a flat silencer and one mouth as wide as two hands, three ways in it"""
    forge.apply, forge._join = _apply, _join
    M = Mats(body=lambda: steel(name='inox', color='#a09f9a', rough=.27, dirt=.32, wear=.2, scratch=.55, bump=.05, rust=.05), pip=X.pipesteel(stops=[(.35, '#6d6055'), (.28, '#6a6070'), (.22, '#98805a'), (.15, '#a09c93')], k=.6, rust=.10), tip=lambda: chrome(name='tip', color='#c3c4c5', dirt=.25, coat=X.heat([(-.20, '#ffffff'), (-.30, '#d8c8a8'), (-.345, '#8d86a0')], .4)), soot=X.SOOT)
    f = lambda w, h, z, p=5: X.sup(w, h, z, 0, p, 28)
    loft([f(.05, .05, .245, 2.2), f(.10, .066, .225, 3), f(.232, .088, .185), f(.240, .092, .175), f(.240, .092, -.085), f(.232, .088, -.095), f(.225, .070, -.110)], M.body, (1, 1), 45)
    with detail(): [loft([X.rr(.014, .215, .0065, k * .0455, x, .045, 4), X.rr(.014, .215, .0065, k * .0475, x, .045, 4), X.rr(.008, .209, .0036, k * .0486, x, .045, 4)], M.body, (1, 1), 60) for k in (1, -1) for x in (-.08, -.04, 0, .04, .08)]
    X.run_([(0, 0, .35), (0, 0, .30), (0, 0, .235)], .0235, M.pip, M, 16, k=1); X.band(M, .0245, .322)
    loft([f(.225, .056, -.100), f(.280, .060, -.150), f(.292, .064, -.200), f(.292, .064, -.342), f(.300, .072, -.348), f(.300, .072, -.352), f(.284, .056, -.350), f(.280, .052, -.335), f(.280, .052, -.230)], M.tip, (0, 0), 40); loft([f(.281, .053, -.232), f(.281, .053, -.222)], M.soot, (1, 1), 30)
    for x in (-.048, .048): bx(.007, .050, .100, x, 0, -.292, M.tip, r=.001)
    bx(.034, .003, .040, 0, .0480, .02, M.steel, r=.0008); X.hang(M, .048, .02); X.save('exhaust_wide', 1700)


run()
