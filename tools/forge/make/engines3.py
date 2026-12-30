import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _run = forge.run; forge.run = lambda: None                                 # engines1 lends its pieces, its own engines are not made
from engines1 import *; forge.run = _run; from forge import *; forge.MAKE.clear(); apply = forge.apply
# Engines, the odd ones: flat, round, steam, boat, jet. Points are in the game's axes, as in engines1.

F, B_, U, D = (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)


def pol(r, a, z, x=0., y=0.):
    """a point on a circle about an axis along z. a: from the top, towards +x"""
    return (x + r * sin(a), y + r * cos(a), z)


def xr(w, d, r, x, cy, cz, n=1): return [(x, cy + p, cz + q) for p, _, q in rr(w, d, r, 0, 0, 0, n)]          # rounded rectangles for loft, standing across x ...
def zr(w, h, r, z, cx, cy, n=1): return [(cx + p, cy + q, z) for p, _, q in rr(w, h, r, 0, 0, 0, n)]          # ... and across z


def both(half): return half + [(-x, y) for x, y in reversed(half)]


def rod(sec, zs, mat, caps=(1, 1), smooth=30):
    """an outline (x, y) drawn along z. zs: [(z, scale) ...]"""
    return loft([[(x * k, y * k, z) for x, y in sec] for z, k in zs], mat, caps, smooth)


def word(s, size, at, right, up, mat, depth=.0012, bold=.0008):
    r, u = G(*right).normalized(), G(*up).normalized(); n = r.cross(u); return text(s, size, G(*at), mat, rot=tuple(math.degrees(a) for a in Matrix((r, u, n)).transposed().to_euler()), depth=depth, bold=bold)


def screws(l, r, mat, h=.0028, n=6):
    """heads that are only painted on. l: [(point, direction), ...]"""
    with detail(): [turn([(r, -.001), (r * .92, h), (0, h)], p, d, mat, n, 25) for p, d in l]


def rivets(l, r, mat, h=.0030):
    with detail(): [turn([(r, -.001), (r * .86, h * .47), (r * .5, h * .87), (0, h)], p, d, mat, 8, 70) for p, d in l]


def finned(r0, r1, h0, h1, k, t=.0018):
    """outline of k thin discs"""
    q = (h1 - h0) / k; l = [(r0, h0)]
    for i in range(k): m = h0 + (i + .5) * q; l += [(r1, m - t / 2), (r1, m + t / 2), (r0, h0 + (i + 1) * q)] if t else [(r1, m), (r0, h0 + (i + 1) * q)]
    return l


def bx(w, h, d, x, y, z, mat, rot=(0, 0, 0), r=0, taper=1.): return boxy((w, d, h), G(x, y, z), mat, (rot[0], -rot[2], rot[1]), r if r > .0035 else 0, 1, taper)


_plate = plate
def plate(pts, t, at, mat, face='z', r=0, holes=()): return _plate(pts, t, at, mat, face, 0, holes)


def blade(n, first, R, mat, w0, w1, a0, a1, z=0., bow=.003, t=.0012):
    """a ring of twisted blades. w: half width, a: angle against the plane of the wheel, at the root and at the tip"""
    for i in range(n):
        a = i / n * TAU; q = lambda r, x, zz: (sin(a) * r + cos(a) * x, cos(a) * r - sin(a) * x, zz + z)
        sec = lambda r, w, k: [q(r, x * w * cos(k), x * w * sin(k) + b) for x, b in ((-1, 0), (0, bow + t), (1, 0), (0, bow - t))]
        firm(loft([sec(first + (R - first) * u, w0 + (w1 - w0) * u, a0 + (a1 - a0) * u) for u in (0, .5, 1)], mat, (0, 1), 60))


def heat(z0, z1, wob=.25):
    """steel that has been hot: straw, bronze, purple, blue and grey from z0 to z1 (the game's z)"""
    def f(n, c, r, met, m):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.pos(1.)); t = n.add(n.math('DIVIDE', n.sub(n.mul(s.outputs[1], -1.), z0), z1 - z0), n.add(n.mul(n.sub(m['mid'], .5), wob), n.mul(n.sub(m['big'], .5), wob * 1.6))); k = c
        for lo, hi, col in ((.05, .22, '#b08a4e'), (.24, .40, '#8c5232'), (.42, .54, '#5d3a50'), (.56, .72, '#43547c'), (.80, 1., '#57565a')): k = n.mix(n.step(t, lo, hi), k, lin(col))
        d = n.mul(m['dirt'], .8) if 'dirt' in m else 0.; return n.mix(d, k, c), r, met
    return f


def drum(at, d, r, h0, h1, mat, n=12, b=.004): return turn([(0, h0), (r - b, h0), (r, h0 + b), (r, h1 - b), (r - b, h1), (0, h1)], at, d, mat, n, 40)


def handwheel(at, d, r, M, mat):
    v = Vector(d).normalized(); u = v.orthogonal().normalized(); w = v.cross(u); c = Vector(at); P = lambda a, q: tuple(c + (u * cos(a) + w * sin(a)) * q)
    turn([(r - .003, -.003), (r + .003, -.003), (r + .003, .003), (r - .003, .003), (r - .003, -.003)], at, d, mat, 8, 80); [firm(pin(P(a, r - .001), P(a + PI, r - .001), .0024, mat, 4, open=True)) for a in (0, TAU / 6, TAU / 3)]; pin(tuple(c - v * .020), tuple(c + v * .005), .0045, M.brass, 5)


def flywheel(M, r, cy, z, mat=None, n=24, bolts=6):
    """the big plate at the back, ground clean where the clutch rubs"""
    firm(turn([(r * .5, z + .040), (r - .006, z + .040), (r, z + .034), (r, z + .004), (r - .005, z), (r * .80, z), (r * .78, z + .006), (r * .46, z + .006), (r * .42, z + .001), (0, z + .001)], (0, cy, 0), F, mat or M.iron, n, 30))
    screws([(pol(r * .27, i / bolts * TAU, z + .001, 0, cy), B_) for i in range(bolts)], .0068, M.steel)
    with detail(): turn([(r * .77, z + .0055), (r * .47, z + .0055)], (0, cy, 0), F, M.dull, 48); [turn([(.006, z - .0004), (0, z - .0004)], pol(r * .90, (i + .5) / 6 * TAU, 0, 0, cy), F, M.dark, 12) for i in range(6)]


# ------------------------------------------------------------------ two big pots, left and right
@thing
def engineBoxer():
    M = Mats(pul=lambda: castiron(name='pul', color='#3d3b39', rust=0, dirt=.6, wear=.3), band=lambda: brass(name='band', color='#86652c', worn='#b08c48', wear=.1, dirt=.55, rough=.45), fin=lambda: castalu(name='fin', color='#5e5a54', rough=.65, metal=.55, wear=.7, worn='#bdb8ac', dirt=.8), head=lambda: castalu(name='head', color='#b0aba0', wear=.45, dirt=.75), pol=lambda: castalu(name='cover', color='#b9b5aa', rough=.34, bump=.15, wear=.3, dirt=.5), enamel=lambda: paint(name='enamel', color='#4d7383', wear=.5, worn='#a7a39a', dirt=.55, rust=.12))
    Y = -.035
    # case: two halves, a flange with bolts where they meet
    rod(both([(.040, .070), (.062, .052), (.078, .010), (.078, -.085), (.058, -.124), (.050, -.130)]), [(-.140, 1), (.096, 1), (.116, .84)], M.alu); firm(plate([(-.142, .077), (.100, .077), (.122, .055), (.122, -.100), (.104, -.136), (-.142, -.136)], .011, (0, 0, 0), M.alu, 'x', .001))
    for z in (.085, .035, -.075, -.125): nut((.0055, .070, z), (1, 0, 0), .0066, M.steel, .006); pin((-.0055, .070, z), (-.012, .070, z), .005, M.steel, 5)
    for s in (-1, 1):
        for z in (-.115, .085): bx(.018, .100, .006, s * .073, -.045, z, M.alu, (0, 0, s * 4), 0)
    # sump with its cooling ribs
    loft([rr(.136, .226, .022, y, 0, -.012) for y in (-.129, -.1315)], M.cork, (0, 0)); loft([rr(w, d, .022, y, 0, -.012) for w, d, y in ((.134, .224, -.1315), (.134, .224, -.137), (.114, .200, -.138), (.106, .190, -.156), (.098, .182, -.160))], M.head, (0, 1), 35); [bx(.100, .012, .0045, 0, -.1615, -.085 + i * .029, M.head, r=0) for i in range(6)]; screws([((s * .060, -.1375, z), D) for s in (-1, 1) for z in (-.10, -.05, 0, .05, .08)], .0055, M.steel); nut((.052, -.148, .020), (1, 0, 0), .010, M.brass, .008)
    # front: timing cover; back: bell
    turn([(.060, .112), (.060, .122), (.052, .128), (.048, .146), (.026, .152), (.024, .170)], (0, Y, 0), F, M.head, 18, 30); screws([(pol(.0555, i / 6 * TAU, .1245, 0, Y), F) for i in range(6)], .0045, M.steel); [firm(bx(.005, .026, .016, *pol(.048, a, .134, 0, Y), M.head, (0, 0, -math.degrees(a)), 0)) for a in (.8, 2.35, 3.93, 5.48)]
    firm(turn([(.076, 0), (.100, .010), (.112, .022), (.112, .052), (.106, .058), (.090, .058), (.086, .046), (0, .046)], (0, Y, -.138), B_, M.dull, 20, 30)); [(pin(pol(.108, a, -.170, 0, Y), pol(.108, a, -.197, 0, Y), .010, M.dull, 7), nut(pol(.108, a, -.170, 0, Y), F, .0062, M.steel, .005)) for a in (.62, 2.0, 4.28, 5.66)]; turn([(.066, .0465), (.062, .052), (.030, .052), (.026, .047), (.014, .047), (.014, .058), (0, .058)], (0, Y, -.138), B_, M.iron, 16, 30); screws([(pol(.046, i / 6 * TAU, -.190, 0, Y), B_) for i in range(6)], .0060, M.steel)
    for s in (-1, 1):
        z, y, d = s * .014, -.008, (s, 0, 0); A = lambda x, p=0., q=0.: (s * x, y + p, z + q)
        turn([(.064, .066), (.064, .080), (.050, .084)], (0, y, z), d, M.head, 14, 30); [nut(A(.080, .055 * cos(a), .055 * sin(a)), d, .0058, M.steel) for a in (.4, 2.75, 3.55, 5.9)]
        firm(turn(finned(.046, .071, .083, .153, 7, 0), (0, y, z), d, M.fin, 18, 50))
        # head: square fins, held by four long studs; polished lid under a wire bail
        firm(turn([(.054, .150), (.054, .190)], (0, y, z), d, M.head, 10)); [firm(loft([xr(w, w, .030, s * (x + e), y, z) for e in (0, .0040)], M.head, smooth=20)) for x, w in ((.1555, .134), (.1650, .140), (.1745, .140), (.1840, .126))]
        firm(loft([xr(a, b, .024, s * x, y, z, 2) for a, b, x in ((.088, .116, .187), (.088, .116, .196), (.080, .108, .198), (.074, .102, .209), (.060, .088, .214))], M.pol, (0, 1), 30)); [firm(bx(.004, .050, .005, *A(.2145, 0, q), M.pol, r=0)) for q in (-.026, -.013, .013, .026)]
        with detail(): turn([(.0155, 0), (.0145, .0012), (.012, .0012), (.011, .0005), (0, .0005)], A(.2140), d, M.enamel, 24)
        pipe([A(.186, .058), A(.206, .050), A(.2165, .036), A(.2175, 0), A(.2165, -.036), A(.206, -.050), A(.186, -.058)], .0022, M.steel, 4, 1)
        for q in (-.022, .024): pin((s * .058, -.092, z + q), A(.168, -.052, q), .0085, M.bright, 8, open=True); turn([(.0125, 0), (.0125, .012), (.009, .015)], (s * .070, -.088, z + q), (s, .30, 0), M.rubber, 7)
        # exhaust: a finned ring nut under the head, the pipe runs back
        firm(turn([(.0165, 0), (.026, .002), (.026, .006), (.018, .008), (.026, .010), (.026, .014), (.017, .016)], A(.172, -.052, -.022), D, M.dull, 10, 30)); pipe([A(.172, -.064, -.022), A(.171, -.090, -.028), (s * .158, -.128, z - .064), (s * .132, -.143, -.125), (s * .118, -.143, -.196)], .0155, M.hot, 7, 2, None, (0, 0)); mouth((s * .118, -.143, -.196), B_, .0155, M.hot, M.dark, 8, .0025)
        # inlet, one runner each from the carburettor between them
        pipe([(s * .014, .083, -.030), (s * .060, .088, -.029), (s * .125, .087, z - .010), (s * .158, .076, z - .012), (s * .168, .050, z - .012)], .0130, M.head, 7, 1, None, (0, 0)); firm(turn([(.0165, -.014), (.0165, .014)], (s * .085, .0885, -.024), (1, 0, 0), M.hose, 8)); [clip((s * x, .0885, -.024), (1, 0, 0), .0165, M, side=(0, .3, s)) for x in (.076, .094)]; plate(oval(s * .168 - .020, z - .012, s * .168 + .020, z - .012, .0125, 2), .007, (0, .0575, 0), M.head, 'y', 0)
        e = plug((s * .172, .030, z + .052), (s * .1, .62, .78), M); pipe([e, (e[0] * .93, .108, z + .074), (s * .112, .118, .010), (s * .082 + .010, .112, -.078), (.048 + s * .010, .126, -.100)], .0040, M.red, 5, 2, None, (0, 0))
    # carburettor and the round air cleaner
    bx(.056, .010, .052, 0, .080, -.030, M.head, r=.002); firm(turn([(.020, .084), (.020, .092), (.016, .094), (.016, .106), (.022, .108), (.022, .114)], (0, 0, -.030), U, M.brass, 12, 30)); turn([(.0145, .074), (.016, .078), (.016, .098), (.018, .099), (.018, .103), (.006, .106), (0, .106)], (.031, 0, -.016), U, M.brass, 9, 30); pin((.018, .099, -.028), (.031, .099, -.016), .006, M.brass, 5); bx(.003, .024, .008, -.024, .092, -.030, M.steel, (0, 0, 20), 0); pipe([(-.024, .101, -.030), (-.034, .104, -.070), (-.030, .080, -.128)], .0022, M.steel, 4, 2)
    firm(turn([(.026, .111), (.054, .113), (.061, .118), (.061, .127), (.0575, .128), (.0575, .142), (.061, .143), (.061, .150), (.055, .157), (.036, .154), (.012, .156), (.012, .160), (0, .160)], (0, 0, -.030), U, M.enamel, 18, 35)); bx(.026, .008, .0030, 0, .1645, -.030, M.brass, (0, 35, 0), .001)
    with detail(): word('AIR', .013, (.024, .1572, -.004), (1, 0, 0), (0, 0, -1), M.white, .0006); [turn([(.0585, .1345 + k), (.0580, .1355 + k), (.0585, .1365 + k)], (0, 0, -.030), U, M.dark, 40) for k in (-.004, 0, .004)]
    # distributor with its cap, coil, generator, filler
    turn([(.015, .045), (.015, .072), (.024, .076), (.024, .086)], (.050, 0, -.100), U, M.dull, 9, 30); firm(turn([(.0255, .085), (.0255, .100), (.019, .112), (.007, .114), (.007, .122), (0, .122)], (.050, 0, -.100), U, M.bake, 10, 35)); firm(turn([(0, 0), (.017, 0), (.019, .003), (.019, .058), (.016, .062), (.008, .064), (.006, .078), (0, .078)], (-.046, .082, -.134), F, M.black, 10, 35)); pipe([(-.046, .082, -.056), (-.034, .104, -.046), (-.012, .108, -.078), (.030, .126, -.104), (.050, .122, -.100)], .0036, M.rubber, 4, 2, None, (0, 0))
    firm(turn([(0, .050), (.020, .050), (.034, .056), (.036, .060), (.036, .140), (.033, .148), (.018, .153), (.014, .170)], (0, .094, 0), F, M.drum, 14, 35)); bx(.042, .026, .052, 0, .068, .100, M.dull, r=.003); nut((.036, .101, .066), (1, .2, 0), .005, M.brass, .006, n=5)
    with detail(): turn([(.0355, .112), (.0375, .1125), (.0375, .1235), (.0355, .124)], (0, .094, 0), F, M.zinc, 36); [bx(.0015, .009, .022, *pol(.0355, a, .070, 0, .094), M.dark, (0, 0, -math.degrees(a)), 0) for a in (-1.5, -1., -.5, 0, .5, 1., 1.5)]
    pin((-.048, .050, .062), (-.058, .076, .062), .015, M.head, 8); firm(turn([(.020, 0), (.020, .010), (.016, .014), (0, .014)], (-.058, .075, .062), (-.36, .93, 0), M.bake, 9, 35))
    with detail(): word('600', .026, (.0785, -.050, .030), (0, 0, -1), (0, 1, 0), M.alu, .0014); word('600', .026, (-.0785, -.050, -.035), (0, 0, 1), (0, 1, 0), M.alu, .0014)
    belt([(0, Y, .056), (0, .094, .032)], .180, M)
    def crank(): pulley(.056, M, M.pul, M.steel, 18, 4); blade(8, .022, .043, M.pul, .006, .009, .5, .35, .004, .001)
    spin('crank', (0, Y, .180), crank); spin('idlerA', (0, .094, .180), lambda: pulley(.032, M, M.dull, M.steel, 14))
    bake('engineBoxer', tris=9000, tex=512)


# ------------------------------------------------------------------ steam
@thing
def engineKettle():
    M = Mats(pul=lambda: castiron(name='pul', color='#3d3b39', rust=0, dirt=.6, wear=.3), band=lambda: brass(name='band', color='#86652c', worn='#b08c48', wear=.1, dirt=.55, rough=.45), strap=lambda: castiron(name='strap', color='#3b3733', tex=None, rough=.55, metal=.35, bump=.3, rust=.05, dirt=.5, wear=0), plate=lambda: castiron(name='plate', color='#35322f', tex=None, rough=.55, metal=.35, bump=.3, rust=.34, dirt=.5, wear=.35, worn='#7b746c'), smoke=lambda: castiron(name='smoke', color='#211f1e', rough=.75, metal=.1, rust=.30, dirt=.4, wear=.3), maroon=lambda: paint(name='maroon', color='#7e231b', wear=.45, dirt=.55, rust=.14, worn='#a7a29a'), rail=lambda: castiron(name='rail', color='#46413c', rust=.45), face=lambda: china(name='face', color='#ddd5bf', dirt=.25), water=lambda: china(name='water', color='#5e8279', rough=.1, dirt=.1), ink=lambda: surface('ink', '#1b1816', rough=.6, wear=0, dirt=0, scratch=0, bump=0), needle=lambda: surface('needle', '#8f1d14', rough=.5, wear=0, dirt=0, scratch=0, bump=0))
    Y, R, FY = .045, .165, -.165; top = Y + R
    # boiler: rolled plates, straps over the joints, brass bands between them, a dished front
    pr = [(R, -.240)]
    with detail(): [turn([(R - .001, z - .017), (R + .0012, z - .0165), (R + .0012, z + .0165), (R - .001, z + .017)], (0, Y, 0), F, M.strap, 56) for z in (-.200, -.070, .055)]
    firm(turn(pr + [(R, .078), (R + .006, .080), (R + .006, .168), (R + .001, .176), (.128, .178), (.126, .184)], (0, Y, 0), F, M.plate, 28, 30)); rivets([(pol(R + .0008, -2.3 + i / 23 * 4.6, z + e, 0, Y), pol(1, -2.3 + i / 23 * 4.6, 0)) for z in (-.200, -.070, .055) for e in (-.009, .009) for i in range(24)], .0055, M.strap, .0024); rivets([(pol(R + .006, i / 26 * TAU, .160, 0, Y), pol(1, i / 26 * TAU, 0)) for i in range(26)] + [(pol(.148, (i + .5) / 22 * TAU, .1775, 0, Y), F) for i in range(22)], .0055, M.plate)
    with detail(): [turn([(R - .001, z - .008), (R + .0022, z - .007), (R + .0022, z + .007), (R - .001, z + .008)], (0, Y, 0), F, M.band, 56) for z in (-.135, -.008)]
    # smoke box door: two strap hinges, a wheel in the middle that draws it tight
    firm(turn([(.127, .180), (.127, .190), (.120, .197), (.070, .209), (.020, .213), (.018, .218), (0, .218)], (0, Y, 0), F, M.smoke, 22, 35)); [(firm(loft([[(-.136, y - .010, .196), (-.136, y + .010, .196), (-.136, y + .010, .202), (-.136, y - .010, .202)], [(-.075, y - .009, .204), (-.075, y + .009, .204), (-.075, y + .009, .212), (-.075, y - .009, .212)], [(.030, y - .005, .211), (.030, y + .005, .211), (.030, y + .005, .217), (.030, y - .005, .217)]], M.rail, smooth=20)), pin((-.137, y - .016, .196), (-.137, y + .016, .196), .009, M.steel, 7)) for y in (Y + .052, Y - .052)]; rivets([((x, y, z), F) for y in (Y + .052, Y - .052) for x, z in ((-.105, .2075), (-.060, .2125), (-.015, .2145))], .0045, M.rail); handwheel((0, Y, .236), F, .030, M, M.steel)
    with detail(): [turn([(.007, 0), (.006, .002), (0, .002)], pol(.112, a, .1965, 0, Y), F, M.steel, 6) for a in (.5, 1.2, 2.0, 2.7, 3.6, 5.8)]
    # chimney with a copper crown
    firm(turn([(.074, -.012), (.070, .008), (.054, .016), (.046, .030), (.043, .044), (.043, .090)], (0, top, .122), U, M.smoke, 16, 40)); firm(turn([(.043, .088), (.048, .092), (.049, .106), (.054, .113), (.050, .117), (.042, .117), (.036, .100), (.036, .060)], (0, top, .122), U, M.copper, 16, 50)); turn([(.037, .070), (0, .070)], (0, top, .122), U, M.dark, 12); rivets([((.060 * cos(a), top + .012, .122 + .060 * sin(a)), U) for a in [i / 8 * TAU for i in range(8)]], .005, M.smoke)
    # steam dome, safety valve with its spring and lever
    firm(turn([(.062, -.010), (.060, .003), (.047, .008), (.0455, .014), (.0455, .052), (.041, .068), (.028, .079), (.010, .084), (0, .084)], (0, top, -.070), U, M.brass, 16, 50)); turn([(.012, .082), (.012, .088), (.006, .094), (0, .094)], (0, top, -.070), U, M.brass, 6, 30)
    firm(turn([(.022, -.004), (.022, .010), (.013, .014), (.013, .040), (.018, .044), (.018, .050), (.010, .052), (.010, .056)], (0, top, -.175), U, M.brass, 10, 30)); turn([p for i in range(5) for p in ((.0072, .056 + i * .0052), (.0100, .0586 + i * .0052))] + [(.0072, .082), (.011, .083), (.011, .087), (0, .087)], (0, top, -.175), U, M.steel, 8, 30); pipe([(0, top + .090, -.196), (0, top + .091, -.150), (0, top + .096, -.104)], .0040, M.steel, 5, 1); pin((0, top + .080, -.112), (0, top + .110, -.104), .0035, M.steel, 5)
    # gauge on a swan neck
    g, d = Vector((.098, top + .062, -.108)), Vector((.40, .42, .81)).normalized(); r_ = Vector((0, 1, 0)).cross(d).normalized(); u_ = d.cross(r_)
    pipe([(.075, Y + .140, -.140), (.098, Y + .172, -.140), (.108, Y + .162, -.122), (.108, Y + .178, -.110), tuple(g - d * .012)], .0052, M.copper, 6, 2); firm(turn([(0, -.018), (.032, -.018), (.037, -.014), (.037, .006), (.034, .010), (.0305, .010), (.0300, .005)], tuple(g), tuple(d), M.brass, 16, 35)); turn([(.0302, .0055), (0, .0055)], tuple(g), tuple(d), M.face, 18)
    with detail():
        at = lambda a, r, h=.0060: tuple(g + d * h + (r_ * sin(a) + u_ * cos(a)) * r)
        for i in range(11): a = -2.3 + i * .46; word('I', .0070 if i % 5 else .010, at(a, .0235), tuple(r_ * cos(a) - u_ * sin(a)), tuple(r_ * sin(a) + u_ * cos(a)), M.needle if i > 8 else M.ink, .0004, .0003 if i % 5 else .0006)
        a = .75; word('I', .030, at(a, .008, .0064), tuple(r_ * cos(a) - u_ * sin(a)), tuple(r_ * sin(a) + u_ * cos(a)), M.ink, .0004, .0004); turn([(.0035, .006), (.0030, .0078), (0, .0078)], tuple(g), tuple(d), M.ink, 12); word('BAR', .0055, at(PI, .012), tuple(r_), tuple(u_), M.ink, .0004, 0)
    # fire box: wrapped plates, riveted; the door on its side with three slots, a latch and an ash drawer
    o = [(-.150, -.280), (.150, -.280), (.150, .120), (.128, .160), (.085, .192), (.030, .206), (-.030, .206), (-.085, .192), (-.128, .160), (-.150, .120)]; firm(rod(o, [(-.355, 1), (-.215, 1)], M.plate, smooth=28)); firm(plate([(x * 1.035, y * 1.03 + .003) for x, y in o], .012, (0, 0, -.222), M.plate, 'z', .001))
    rivets([((s * .150, -.262 + i * .0385, z), (s, 0, 0)) for s in (-1, 1) for z in (-.342, -.243) for i in range(10)] + [((-.132 + i * .033, -.262, -.355), B_) for i in range(9)] + [((s * .134, -.225 + i * .040, -.355), B_) for s in (-1, 1) for i in range(9)] + [((-.075 + i * .050, .060 - j * .052, -.355), B_) for i in range(4) for j in range(3)], .0062, M.plate)
    [nut((x, -.105, -.355), B_, .014, M.brass, .012) for x in (-.085, .085)]; bx(.250, .110, .006, 0, -.200, -.357, M.plate, r=.001)
    with detail(): word('No. 7', .030, (0, -.186, -.3602), (-1, 0, 0), (0, 1, 0), M.brass, .0018, .001); word('6 BAR', .018, (0, -.222, -.3602), (-1, 0, 0), (0, 1, 0), M.brass, .0016, .0006)
    Z = -.285; plate(oval(Z, -.128, Z, -.046, .056, 4), .012, (.154, 0, 0), M.rail, 'x', 0); firm(plate(oval(Z, -.125, Z, -.049, .046, 4), .012, (.165, 0, 0), M.smoke, 'x', .001)); hot = glow('hot', '#ff7a2a')
    for i in range(3):
        y = -.112 + i * .025
        with detail(): plate(oval(Z - .022, y, Z + .022, y, .0052, 4), .0010, (.1712, 0, 0), M.dark, 'x', 0)
        plate(oval(Z - .022, y, Z + .022, y, .0046, 2), .0004, (.1720, 0, 0), hot, 'x', 0)
    for y in (-.044, -.130): firm(bx(.006, .013, .068, .174, y, -.258, M.steel, r=0)); pin((.171, y - .012, -.224), (.171, y + .012, -.224), .0075, M.steel, 6)
    pipe([(.172, -.087, -.330), (.190, -.087, -.332), (.198, -.098, -.332), (.198, -.128, -.332)], .0050, M.steel, 6, 1); firm(turn([(.007, 0), (.010, .006), (.009, .024), (0, .027)], (.198, -.118, -.332), D, M.bake, 7)); firm(bx(.030, .046, .110, .160, -.235, Z, M.plate, r=.002)); pipe([(.174, -.226, Z - .024), (.190, -.230, Z - .024), (.190, -.230, Z + .024), (.174, -.226, Z + .024)], .0036, M.steel, 5, 1, None, (0, 0))
    # water glass on the other side
    for y in (.090, -.040): pin((-.150, y, -.285), (-.178, y, -.285), .0085, M.brass, 7); firm(turn([(.012, -.014), (.013, -.010), (.013, .010), (.012, .014)], (-.184, y, -.285), U, M.brass, 8)); handwheel((-.184, y, -.318), B_, .014, M, M.maroon); pin((-.184, y, -.285), (-.184, y, -.312), .006, M.brass, 5)
    pin((-.184, -.028, -.285), (-.184, .034, -.285), .0066, M.water, 7, open=True); pin((-.184, .034, -.285), (-.184, .078, -.285), .0066, M.face, 7, open=True); [pin((-.184 + a, -.036, -.285 + b), (-.184 + a, .086, -.285 + b), .0022, M.brass, 4, open=True) for a, b in ((-.012, .008), (-.012, -.008))]
    # frame: two channels, cross pieces, saddles for the boiler
    for s in (-1, 1):
        loft([[(s * (.125 + a), -.285 + b, z) for a, b in ((-.020, -.034), (.022, -.034), (.022, -.026), (-.010, -.026), (-.010, .026), (.022, .026), (.022, .034), (-.020, .034))] for z in (-.290, .345)], M.rail, smooth=20); [nut((s * .117, -.285, z), (s, 0, 0), .0085, M.steel, .007) for z in (-.110, .080, .290)]
        for z in (-.110, .105): plate([(s * .100, -.255), (s * .146, -.255), (s * .150, -.100), (s * .118, -.060), (s * .092, -.090)], .012, (0, 0, z), M.rail, 'z', 0); bx(.040, .010, .050, s * .124, -.249, z, M.rail, r=0)
    [bx(.226, .046, .012, 0, -.285, z, M.rail, r=0) for z in (-.180, .195, .100)]
    # two cylinders lean outwards, both rods on one crank pin
    turn([(.056, .236), (.059, .239), (.059, .252), (.056, .255), (0, .255)], (0, FY, 0), F, M.iron, 18, 30); pin((0, FY + .036, .250), (0, FY + .036, .290), .012, M.steel, 8)
    for s in (-1, 1):
        a = s * .93; ax, pe = Vector((sin(a), cos(a), 0)), Vector((cos(a), -sin(a), 0)) * s; C = Vector((0, FY, .240)); q = lambda h, t=0., z=0.: tuple(C + ax * h + pe * t + Vector((0, 0, z))); turnby = (0, 0, -math.degrees(a)); d = tuple(ax)
        firm(turn([(.030, .218), (.050, .219), (.050, .230), (.0445, .232)], tuple(C), d, M.iron, 14, 30)); firm(turn([(.0445, .231), (.0445, .331)], tuple(C), d, M.maroon, 14)); firm(turn([(.0445, .330), (.050, .332), (.050, .343), (.034, .346), (.031, .351), (0, .351)], tuple(C), d, M.iron, 14, 30))
        with detail(): [turn([(.044, h - .0045), (.0468, h - .004), (.0468, h + .004), (.044, h + .0045)], tuple(C), d, M.band, 40) for h in (.250, .312)]
        [nut(tuple(Vector(q(.343)) + (pe * cos(b) + Vector((0, 0, 1)) * sin(b)) * .042), d, .0052, M.steel, .004) for b in [k / 6 * TAU + .3 for k in range(6)]]; screws([(tuple(Vector(q(.219)) + (pe * cos(b) + Vector((0, 0, 1)) * sin(b)) * .042), tuple(-ax)) for b in [k / 6 * TAU + .3 for k in range(6)]], .0052, M.steel)
        bx(.056, .090, .036, *q(.281, 0, -.056), M.iron, turnby, .003); bx(.048, .078, .010, *q(.281, .0, -.078), M.dull, turnby, .001); firm(bx(.030, .060, .026, *q(.281, .040, -.030), M.iron, turnby, .002)); [nut(q(.281 + h, .054, -.030), tuple(pe), .0055, M.steel) for h in (-.020, .020)]
        # piston rod, guides, cross head, connecting rod with brass ends
        firm(turn([(.018, .196), (.018, .206), (.014, .208), (.014, .219)], tuple(C), d, M.brass, 8, 30)); firm(pin(q(.110), q(.200), .0075, M.bright, 7, open=True)); firm(bx(.044, .030, .026, *q(.116), M.steel, turnby, .002)); [firm(pin(q(.070, t), q(.222, t), .0055, M.steel, 6, open=True)) for t in (-.025, .025)]; firm(bx(.066, .014, .022, *q(.070), M.iron, turnby, .001)); bx(.030, .070, .014, *q(.040, 0, -.022), M.iron, turnby, .002)
        z = .266 + s * .0055; e = Vector(q(.116)); e.z = z; b = Vector((0, FY + .036, z)); v = (e - b).normalized(); w = Vector((-v.y, v.x, 0)); sec = lambda p, k: [tuple(p + w * k + Vector((0, 0, .004))), tuple(p - w * k + Vector((0, 0, .004))), tuple(p - w * k - Vector((0, 0, .004))), tuple(p + w * k - Vector((0, 0, .004)))]
        firm(loft([sec(b, .011), sec(b.lerp(e, .5), .009), sec(e, .007)], M.bright, smooth=20)); firm(pin((e.x, e.y, z - .012), (e.x, e.y, z + .009), .0125, M.brass, 7)); firm(pin((b.x, b.y, z - .005), (b.x, b.y, z + .005), .0175, M.brass, 8))
        # live steam from the dome, exhaust up into the smoke box
        pipe([q(.300, -.004, -.082), q(.350, -.030, -.098), (s * .228, .130, .100), (s * .165, .214, .015), (s * .090, top + .046, -.050), (s * .038, top + .036, -.068)], .0118, M.copper, 7, 2, None, (0, 0)); firm(turn([(.0165, -.008), (.0165, .008), (.012, .010)], (s * .054, top + .040, -.062), (s, .14, .2), M.brass, 6, 25)); firm(turn([(.0165, 0), (.0165, .012), (.012, .014)], q(.300, 0, -.080), B_, M.brass, 6, 25))
        pipe([q(.255, .030, -.070), q(.250, .040, -.100), (s * .186, -.085, .118), (s * .160, -.030, .125), (s * .140, .0, .126)], .0128, M.hot, 6, 1, None, (0, 0))
    # shaft, bearings with oil cups, coupling at the back
    firm(pin((0, FY, -.360), (0, FY, .325), .019, M.steel, 10, open=True))
    for z in (.205, -.170): bx(.074, .034, .034, 0, FY - .020, z, M.iron, r=.002); firm(turn([(.031, -.015), (.031, .015)], (0, FY, z), F, M.iron, 10)); turn([(.031, -.015), (.018, -.016)], (0, FY, z), F, M.brass, 10); turn([(.031, .015), (.018, .016)], (0, FY, z), F, M.brass, 10); firm(turn([(.005, .028), (.005, .036), (.010, .038), (.010, .050), (0, .054)], (0, FY, z), U, M.brass, 7, 30)); bx(.034, .075, .022, 0, FY - .065, z, M.iron, r=0)
    firm(turn([(.030, .345), (.034, .352), (.080, .354), (.084, .358), (.084, .376), (.080, .380), (.020, .380), (.018, .383), (0, .383)], (0, FY, 0), B_, M.iron, 20, 30)); screws([(pol(.060, i / 6 * TAU, -.380, 0, FY), B_) for i in range(6)], .008, M.steel)
    # feed pump
    firm(turn([(.026, -.050), (.029, -.045), (.029, .016), (.024, .022), (.016, .026), (.016, .040), (.009, .044), (0, .044)], (-.180, -.200, .010), U, M.brass, 12, 35)); bx(.074, .010, .056, -.170, -.252, .010, M.rail, r=0); pipe([(-.180, -.158, .010), (-.183, -.110, .002), (-.196, -.050, -.040), (-.188, .010, -.060), (-.158, .020, -.060)], .0068, M.copper, 6, 2, None, (0, 0)); firm(turn([(.012, -.014), (.012, .014)], (-.196, -.050, -.040), (.1, .9, -.4), M.brass, 8)); handwheel((-.222, -.050, -.040), (-1, 0, 0), .020, M, M.maroon); pin((-.196, -.050, -.040), (-.216, -.050, -.040), .006, M.brass, 5)
    def wheel():
        r = .155; firm(turn([(r - .026, -.016), (r - .004, -.019), (r, -.015), (r, .015), (r - .004, .019), (r - .026, .016), (r - .030, .008), (r - .030, -.008), (r - .026, -.016)], (0, 0, 0), F, M.maroon, 26, 30)); firm(turn([(.030, -.020), (.032, .016), (.026, .022), (.015, .022), (.015, .026), (0, .026)], (0, 0, 0), F, M.maroon, 12, 30)); nut((0, 0, .026), F, .012, M.steel, .010)
        with detail(): turn([(r - .0005, -.0125), (r + .0016, -.012), (r + .0016, .012), (r - .0005, .0125)], (0, 0, 0), F, M.steel, 78)
        for i in range(6): a = i / 6 * TAU; W = lambda q, t: (sin(a + t) * q, cos(a + t) * q, 0); pipe([W(.026, 0), W(.058, .07), W(.096, .20), W(.128, .32)], .0118, M.maroon, 6, 1, [1.15, .9, .8, 1.05], (0, 0), .62, F)
    spin('flywheel', (0, FY, .335), wheel)
    bake('engineKettle', tris=9000, tex=512)


# ------------------------------------------------------------------ six lying down
@thing
def enginePancake():
    M = Mats(pul=lambda: castiron(name='pul', color='#3d3b39', rust=0, dirt=.6, wear=.3), band=lambda: brass(name='band', color='#86652c', worn='#b08c48', wear=.1, dirt=.55, rough=.45), tin=lambda: paint(name='tin', color='#36584c', rough=.45, wear=.55, worn='#a9a59b', dirt=.5, rust=.14, blotch=.3), fin=lambda: castalu(name='fin', color='#77736b', wear=.6, worn='#c4bfb4', dirt=.8), cover=lambda: castalu(name='cover', color='#8d897f', rough=.42, dirt=.6, wear=.4), jacket=lambda: castiron(name='jacket', color='#7a6a5c', tex=None, rough=.6, metal=.55, bump=.3, rust=.55, rust_color='#6f3c20', dirt=.4), vane=lambda: castalu(name='vane', color='#b5b1a7', dirt=.45, rough=.45))
    Y, ZP = -.075, (-.165, -.035, .095); word_ = word
    # magnesium case, split down the middle, ribs and an oil strainer below
    rod(both([(.070, .010), (.092, -.040), (.092, -.128), (.062, -.166), (.030, -.170)]), [(-.262, 1), (.200, 1)], M.alu); firm(plate([(-.262, .014), (.200, .014), (.200, -.176), (-.262, -.176)], .011, (0, 0, 0), M.alu, 'x', .001)); [bx(.120, .012, .005, 0, -.173, -.215 + i * .062, M.alu, r=0) for i in range(7)]
    turn([(.050, 0), (.050, .006), (.018, .007), (.018, .014), (0, .014)], (0, -.170, -.030), D, M.alu, 14, 30); [nut((.038 * cos(a), -.176, -.030 + .038 * sin(a)), D, .0050, M.steel) for a in (.4, 1.45, 2.5, 3.5, 4.6, 5.7)]
    for s in (-1, 1):
        d = (s, 0, 0)
        for z in ZP: firm(turn(finned(.044, .061, .092, .184, 5, 0), (0, Y, z + s * .012), d, M.fin, 11, 50))
        hz = s * .012 - .035; [firm(loft([xr(.118, .372, .014, s * (x + e), Y, hz) for e in (0, .0036)], M.fin, smooth=20)) for x in (.186, .196, .206, .216, .226)]; loft([xr(.092, .352, .014, s * x, Y, hz) for x in (.184, .238)], M.fin, (0, 0))
        # lids: long, ribbed, a nut at every corner
        firm(loft([xr(h, w, r, s * x, Y, hz, 2) for h, w, r, x in ((.106, .366, .018, .2325), (.106, .366, .018, .2395), (.092, .352, .022, .2405), (.084, .344, .024, .254), (.072, .332, .022, .260))], M.cover, (0, 1), 30)); [firm(bx(.008, .0055, .300, s * .2620, Y + y, hz, M.cover, r=0)) for y in (-.024, -.012, .012, .024)]
        for z in (-.170, -.057, .057, .170): [nut((s * .2395, Y + y, hz + z), d, .0056, M.steel, .005) for y in (-.0475, .0475)]
        with detail(): word_('F 6', .016, (s * .2602, Y, hz), (0, 0, -s), (0, 1, 0), M.cover, .0024, .0008)
        # exhaust: three stubs into a sheet metal jacket that warms the cabin
        hx = s * .172
        for z in ZP: pipe([(s * .206, Y - .050, z + s * .012), (s * .205, Y - .072, z + s * .012), (s * .188, -.172, z - .006)], .0165, M.hot, 7, 1, None, (0, 0)); firm(plate(oval(s * .206, z + s * .012 - .018, s * .206, z + s * .012 + .018, .012, 2), .006, (0, Y - .061, 0), M.iron, 'y', 0))
        firm(turn([(.026, -.232), (.032, -.226), (.048, -.202), (.048, .150), (.034, .186), (.034, .210)], (hx, -.196, 0), F, M.jacket, 13, 35)); pipe([(hx, -.196, -.215), (hx, -.197, -.250), (hx * .84, -.200, -.284), (hx * .76, -.202, -.313)], .0205, M.hot, 8, 1, None, (0, 0)); mouth((hx * .76, -.202, -.313), (-s * .2, 0, -1), .0205, M.hot, M.dark, 9, .003); screws([((hx + s * .035, -.158, z), (s * .7, .7, 0)) for z in (-.098, .054)], .006, M.steel)
        # its hose, with rings
        P = [(hx, -.196, .205), (hx, -.186, .240), (s * .190, -.120, .256), (s * .176, -.050, .236), (s * .148, .010, .204), (s * .128, .040, .185)]; pipe(P, .0305, M.hose, 9, 1, None, (0, 0))
        with detail():
            Q = [Vector(p) for p in P]
            for i in range(5):
                for k in range(3): turn([(.0300, -.0035), (.0330, 0), (.0300, .0035)], tuple(Q[i].lerp(Q[i + 1], k / 3)), tuple(Q[i + 1] - Q[i]), M.hose, 20, 60)
        with detail(): [turn([(.0475, z - .006), (.0505, z - .004), (.0505, z + .004), (.0475, z + .006)], (hx, -.196, 0), F, M.jacket, 32) for z in (-.098, .054)]
        clip((hx, -.196, .207), F, .034, M, side=(s, .3, 0))
    # sheet metal over the pots, blown full by the fan
    def cover(u, v):
        S_ = lambda a, b: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a)))); L = lambda a, b, t: a + (b - a) * t; a = PI * (1 - u); W, H, y0, e = L(.140, .235, S_(0, .24)), L(.142, .050, S_(0, .60)), L(.105, .014, S_(0, .5)), L(1, .55, S_(0, .5)); c, s = cos(a), max(0, sin(a)); return (math.copysign(abs(c) ** e, c) * W, y0 + s ** e * H - (L(.100, .036, S_(0, .4)) if u in (0, 1) else 0), L(.172, -.238, v))
    us = [i / 14 for i in range(15)]; firm(loft([[cover(u, v) for u in us] for v in (0, .10, .20, .32, .46, .62, .97, 1.)], M.tin, (0, 1), 45))
    for v in (.60, .78, .95): pipe([tuple(Vector(cover(u, v)) + Vector((0, .0005, 0))) for u in (.05, .14, .25, .5, .75, .86, .95)], .0042, M.tin, 4, 1)
    rivets([(cover(u, v), (cover(u, v)[0] * 3, 1, 0)) for u in (.10, .90) for v in (.40, .50, .69, .87)], .0050, M.zinc)
    # the round shroud: a rolled lip, clamped round the middle
    firm(turn([(.139, .150), (.143, .160), (.143, .222), (.1445, .236), (.139, .241), (.130, .236), (.127, .180)], (0, .105, 0), F, M.tin, 28, 50)); turn([(.128, .181), (.040, .181)], (0, .105, 0), F, M.dark, 20); [firm(bx(.008, .088, .020, *pol(.084, a, .186, 0, .105), M.vane, (0, 0, -math.degrees(a)), 0)) for a in [i / 5 * TAU + .3 for i in range(5)]]; turn([(.046, .180), (.046, .196), (.030, .200)], (0, .105, 0), F, M.vane, 12, 30)
    with detail(): turn([(.1425, .186), (.1455, .187), (.1455, .199), (.1425, .200)], (0, .105, 0), F, M.zinc, 64)
    bx(.026, .014, .014, .108, .205, .193, M.zinc, (0, 0, -46), .001); nut((.114, .213, .193), (.7, -.7, 0), .0055, M.steel, .006)
    # air box and its six runners
    loft([rr(w, d, r, y, 0, -.120, 2) for w, d, r, y in ((.112, .250, .03, .076), (.128, .262, .03, .092), (.128, .262, .03, .132), (.132, .266, .03, .133), (.132, .266, .03, .141), (.114, .248, .03, .146), (.108, .242, .028, .154))], M.black, (0, 1), 35); [firm(bx(.084, .006, .006, 0, .156, -.215 + i * .027, M.black, r=0)) for i in range(8)]; [(firm(bx(.012, .034, .018, s * .068, .128, z, M.zinc, r=.001))) for s in (-1, 1) for z in (-.200, -.040)]
    for s in (-1, 1):
        for z in ZP: k = z > .05; x1 = .196 if k else .212; pipe([(s * .056, .108, z * .72 - .082), (s * .108, .118, z * .82 - .056), (s * .160, .128 if k else .104, z - .004), (s * (x1 - .006), .060, z + s * .012), (s * x1, -.022, z + s * .012)], .0160, M.fin, 7, 1, [1, 1, .95, .95, 1.05], (0, 0)); firm(turn([(.0195, -.010), (.0195, .010)], (s * .104, .1175, z * .81 - .058), (s, .06, 0), M.hose, 8)); clip((s * .104, .1175, z * .81 - .058), (1, 0, 0), .0195, M, side=(0, 1, .4))
    # at the back: flywheel, distributor with six leads, filler, coil, filter
    flywheel(M, .134, Y, -.312, n=26, bolts=8); turn([(.120, -.262), (.128, -.268)], (0, Y, 0), F, M.alu, 16)
    turn([(.017, 0), (.017, .030), (.026, .034), (.026, .046)], (-.060, .040, -.232), (-.2, .9, -.45), M.dull, 9, 30); c, v = Vector((-.060, .040, -.232)), Vector((-.2, .9, -.45)).normalized(); firm(turn([(.0275, .045), (.0275, .060), (.021, .072), (0, .074)], tuple(c), tuple(v), M.bake, 10, 35)); e1 = v.orthogonal().normalized(); e2 = v.cross(e1)
    for i in range(6): s = 1 if i % 2 else -1; z = ZP[i // 2]; p = c + v * .070 + (e1 * cos(i / 6 * TAU) + e2 * sin(i / 6 * TAU)) * .019; pipe([tuple(p), tuple(p + v * .022), (s * .10 - .03, .068 - i * .004, -.262 - (i % 3) * .005), (s * .205, .036 - i * .006, -.246), (s * .240, -.012, -.205 + i // 2 * .02)], .0036, M.red, 4, 1, None, (0, 0))
    pin((.094, .030, -.235), (.112, .068, -.262), .017, M.dull, 9); firm(turn([(.024, 0), (.024, .011), (.018, .016), (0, .016)], (.110, .065, -.260), (.42, .82, -.4), M.bake, 10, 35)); firm(drum((.052, .010, -.292), (1, .12, 0), .020, 0, .075, M.blue, 10)); turn([(.009, .074), (.007, .088), (0, .088)], (.052, .010, -.292), (1, .12, 0), M.bake, 6)
    # front: cover of the timing chains, crank nose
    turn([(.082, .198), (.082, .206), (.072, .212), (.064, .234), (.034, .242), (.030, .272)], (0, Y - .010, 0), F, M.fin, 18, 30); screws([(pol(.077, i / 8 * TAU, .2085, 0, Y - .01), F) for i in range(8)], .0052, M.steel); belt([(0, -.085, .073), (0, .105, .053)], .284, M)
    def fan(): turn([(.050, -.016), (.054, -.012), (.054, .012), (.048, .017), (.020, .019), (.020, .064)], (0, 0, 0), F, M.vane, 14, 35); blade(11, .052, .1245, M.vane, .017, .025, .85, .48, 0., .004, .0013)
    spin('fan', (0, .105, .212), fan); spin('crank', (0, -.085, .284), lambda: pulley(.073, M, M.pul, M.steel, 22, 5)); spin('idlerA', (0, .105, .284), lambda: pulley(.053, M, M.dull, M.steel, 18, 4))
    bake('enginePancake', tris=9000, tex=512)


# ------------------------------------------------------------------ the boat's
@thing
def engineTug():
    M = Mats(pul=lambda: castiron(name='pul', color='#3d3b39', rust=0, dirt=.6, wear=.3), band=lambda: brass(name='band', color='#86652c', worn='#b08c48', wear=.1, dirt=.55, rough=.45), sea=lambda: paint(name='sea', color='#586f58', tex='concrete_wall_003', size=.10, contrast=.35, rough=.5, bump=.4, wear=.5, worn='#7a756d', worn_metal=.5, dirt=.65, rust=.17, scratch=.25), seab=lambda: paint(name='seab', color='#4c624c', tex='concrete_wall_003', size=.10, contrast=.35, rough=.5, bump=.4, wear=.5, worn='#7a756d', worn_metal=.5, dirt=.7, rust=.2), lag=lambda: cloth(name='lag', color='#cfc4a8', dirt=.55), pump=lambda: castalu(name='pump', color='#8b887f', dirt=.7), ink=lambda: surface('ink', '#1b1816', rough=.6, wear=0, dirt=0, scratch=0, bump=0))
    ZC = (.206, .069, -.068, -.205)
    # bed and crank case in one piece, a flange all round, ribs, an opening for every rod
    rod(both([(.108, .100), (.116, .090), (.116, -.050), (.150, -.098), (.150, -.206), (.186, -.224), (.186, -.248)]), [(-.280, 1), (.280, 1)], M.sea); rod(both([(.130, -.248), (.130, -.262), (.104, -.304), (.080, -.310)]), [(-.255, 1), (.255, 1)], M.seab); nut((.0, -.309, .180), D, .013, M.brass, .010); firm(bx(.250, .012, .566, 0, .096, 0, M.sea, r=.001))
    for s in (-1, 1):
        [firm(bx(.022, .140, .013, s * .122, .022, z, M.sea, r=.001)) for z in (.272, .1375, 0, -.1365, -.272)]
        for z in ZC: firm(loft([xr(h, w, .022, s * x, -.152, z) for h, w, x in ((.086, .108, .149), (.086, .108, .158), (.074, .096, .163))], M.seab, (0, 1), 30)); [nut((s * .160, -.152, z + q), (s, 0, 0), .0078, M.steel, .006) for q in (-.045, .045)]; bx(.007, .016, .030, s * .165, -.152, z, M.sea, r=.001)
        for z in (.205, -.205): firm(bx(.082, .024, .076, s * .215, -.240, z, M.sea, r=.003)); plate([(z - .008, -.226), (z + .008, -.226), (z + .008, -.150), (z - .008, -.150)], .034, (s * .165, 0, 0), M.sea, 'x', 0); nut((s * .226, -.228, z), U, .013, M.steel, .012)
    # four pots, each cast alone, each with its own head, rocker lid and brass oiler
    for i, z in enumerate(ZC):
        firm(loft([rr(w, d, r, y, 0, z, 1) for w, d, r, y in ((.214, .128, .016, .100), (.214, .128, .016, .108), (.196, .118, .034, .114), (.196, .118, .034, .158), (.208, .125, .020, .162), (.208, .125, .020, .170))], M.sea, (0, 0), 35)); loft([rr(.206, .123, .020, y, 0, z, 1) for y in (.1695, .1735)], M.copper, (0, 0)); firm(loft([rr(w, d, .020, y, 0, z, 1) for w, d, y in ((.208, .125, .1735), (.208, .125, .216), (.200, .117, .221))], M.sea, (0, 1), 35))
        [nut((a * .086, .221, z + b * .044), U, .0088, M.steel, .013, n=5) for a in (-1, 1) for b in (-1, 1)]; firm(loft([rr(w, d, .018, y, -.008, z, 1) for w, d, y in ((.104, .092, .220), (.104, .092, .228), (.094, .082, .230), (.086, .074, .252), (.074, .062, .257))], M.seab, (0, 1), 35)); firm(turn([(.014, .254), (.014, .260), (.010, .267), (.015, .270), (.015, .279), (.010, .283), (0, .283)], (-.008, 0, z), U, M.brass, 7, 30))
        with detail(): word(str(i + 1), .036, (.1045, .195, z + .028), (0, 0, -1), (0, 1, 0), M.sea, .0020, .001); word(str(i + 1), .030, (-.0985, .136, z), (0, 0, 1), (0, 1, 0), M.sea, .0018, .001)
        # injector, its pipe, the stub of the exhaust, the water outlet
        firm(turn([(.013, .219), (.013, .232), (.008, .236), (.008, .254)], (.066, 0, z), U, M.brass, 7, 30)); x = .197; z2 = .072 - i * .045; pipe([(x, .072, z2), (x + .002, .118, z2 + .004), (.186, .216, z * .55 + z2 * .45), (.130, .264, z * .85 + z2 * .15), (.078, .270, z), (.066, .252, z)], .0050, M.steel, 5, 3, None, (0, 0)); firm(turn([(.0085, .058), (.0085, .072), (.0055, .076), (.0055, .082)], (x, 0, z2), U, M.brass, 6, 25))
        firm(bx(.012, .046, .064, -.108, .194, z, M.hot, r=.001)); pipe([(-.108, .194, z), (-.145, .188, z), (-.185, .172, z - .010)], .0225, M.hot, 8, 1, None, (0, 0)); pin((-.080, .219, z), (-.080, .250, z), .0095, M.copper, 7, open=True); firm(turn([(.015, .219), (.015, .228), (.010, .230)], (-.080, 0, z), U, M.brass, 6, 25))
    # exhaust pipe, wrapped in cloth against burnt sleeves
    pipe([(-.206, .160, .262), (-.206, .160, .100), (-.206, .160, -.080), (-.206, .160, -.352)], .0360, M.hot, 11, 1, None, (1, 0)); firm(turn([(.036, .076), (.043, .070), (.0425, .030), (.045, -.010), (.0435, -.060), (.0455, -.120), (.043, -.180), (.044, -.236), (.036, -.240)], (-.206, .160, 0), F, M.lag, 12, 60)); [clip((-.206, .160, z), F, .0445, M, side=(-1, .4, 0)) for z in (.058, -.085, -.226)]
    with detail(): [turn([(.0425, z - .001), (.0452, z), (.0425, z + .001)], (-.206, .160, 0), F, M.ink, 32) for z in (.022, -.022, -.050, -.128, -.160, -.198)]
    firm(turn([(.036, .340), (.056, .342), (.056, .354), (.036, .356)], (-.206, .160, 0), B_, M.hot, 12, 30)); firm(turn([(.036, .3565), (.056, .3565), (.056, .369), (.032, .369), (.030, .340)], (-.206, .160, 0), B_, M.hot, 12, 30)); turn([(.031, .350), (0, .350)], (-.206, .160, 0), B_, M.dark, 9); [nut(pol(.0465, a, -.369, -.206, .160), B_, .0066, M.steel, .005) for a in (.4, 1.97, 3.54, 5.11)]
    # cooling water: a copper rail over the heads, round to the pump in front
    pipe([(-.080, .256, -.225), (-.080, .256, -.080), (-.080, .256, .080), (-.080, .256, .225), (-.076, .248, .270), (-.052, .218, .300), (-.022, .190, .304)], .0130, M.copper, 8, 2, None, (1, 0)); firm(turn([(.017, -.012), (.017, .012)], (-.063, .232, .289), (.55, -.6, .5), M.hose, 8))
    # injection pump on its shelf, governor behind, feed pump and priming lever
    bx(.070, .014, .290, .170, -.050, -.010, M.sea, r=.001); loft([rr(w, d, .010, y, .190, .004) for w, d, y in ((.064, .236, -.043), (.064, .236, .032), (.050, .224, .040), (.050, .224, .058))], M.pump, (0, 1), 30); firm(turn([(.036, -.116), (.040, -.122), (.040, -.150), (.030, -.166), (.012, -.170), (0, -.170)], (.190, -.004, 0), F, M.pump, 12, 35)); firm(turn([(.026, .120), (.026, .150), (.016, .154), (.016, .200)], (.190, -.004, 0), F, M.pump, 10, 35)); firm(turn([(.040, .196), (.044, .200), (.044, .232), (.040, .280)], (.180, -.004, 0), F, M.sea, 12, 30))
    firm(bx(.006, .050, .150, .222, -.002, .020, M.pump, r=.001)); [nut((.225, y, z), (1, 0, 0), .005, M.steel) for y in (-.020, .016) for z in (-.045, .085)]; pin((.222, -.020, -.095), (.236, -.020, -.095), .013, M.brass, 8); pipe([(.234, -.020, -.095), (.244, .004, -.102), (.246, .040, -.112)], .0045, M.steel, 5, 1); ball(.0095, G(.246, .044, -.113), M.bake, seg=7, rings=5)
    # filters and a brass plate on the other side
    firm(bx(.030, .018, .120, -.134, .066, .110, M.pump, r=.002))
    for z, m in ((.138, M.yellow), (.082, M.black)): firm(turn([(.027, 0), (.027, .010), (.025, .012), (.025, .082), (.018, .090), (.008, .092), (.008, .099), (0, .099)], (-.162, .070, z), D, m, 11, 35)); turn([(.027, 0), (.014, .006), (.008, .007), (.008, .014), (0, .014)], (-.162, .070, z), U, M.pump, 8, 30)
    pipe([(-.162, .080, .082), (-.150, .092, .050), (-.128, .060, .010), (-.124, -.030, -.010), (-.124, -.060, -.120)], .0045, M.copper, 5, 2, None, (0, 0))
    with detail(): plate([(-.150, -.004), (-.070, -.004), (-.070, .044), (-.150, .044)], .0016, (-.1168, 0, 0), M.brass, 'x', .0003); word('HARBOUR', .0125, (-.1178, .030, -.110), (0, 0, 1), (0, 1, 0), M.ink, .0008, .0003); word('4 CYL  60 HP', .0085, (-.1178, .010, -.110), (0, 0, 1), (0, 1, 0), M.ink, .0008, .0002)
    # front: wheel case, two housings; back: a flywheel as heavy as a man
    c = [(.060, .108), (.112, .070), (.112, -.040), (.120, -.190), (.090, -.222)]; firm(rod(both(c), [(.278, 1.02), (.290, 1.02), (.290, .97), (.314, .95)], M.sea, (0, 1), 25)); [nut((x * s, y, .290), F, .0068, M.steel, .005) for s in (-1, 1) for x, y in ((.108, .040), (.111, -.050), (.115, -.140))]; screws([((s * x, y, .3140), F) for s in (-1, 1) for x, y in ((.045, .088), (.070, -.200), (.095, 0))], .007, M.steel)
    with detail(): word('60', .040, (0, .030, .3142), (1, 0, 0), (0, 1, 0), M.sea, .0022, .0016)
    turn([(.050, .312), (.046, .328), (.026, .332), (.024, .345)], (0, -.120, 0), F, M.sea, 14, 30); firm(turn([(.052, .262), (.056, .268), (.056, .296), (.044, .308), (.024, .312), (.022, .345)], (0, .165, 0), F, M.sea, 14, 30)); loft([rr(.070, .050, .010, y, 0, .287) for y in (.095, .135)], M.sea, (0, 0)); pin((-.022, .185, .296), (-.034, .200, .303), .0175, M.sea, 8)
    firm(turn([(.150, .286), (.205, .289), (.205, .366), (.200, .371), (.165, .372), (.158, .352), (.070, .350), (.064, .374), (.026, .376), (0, .374)], (0, -.120, 0), B_, M.iron, 28, 30)); [nut(pol(.048, i / 6 * TAU, -.375, 0, -.120), B_, .0085, M.steel) for i in range(6)]
    with detail(): [turn([(.013, .3525), (.012, .3485), (0, .3485)], pol(.112, (i + .5) / 6 * TAU, 0, 0, -.12), B_, M.dark, 20) for i in range(6)]; [turn([(.0085, .2055), (.008, .2045), (0, .2045)], (0, -.120, -.330), pol(1, i / 12 * TAU, 0), M.dark, 14) for i in range(12)]
    # one lifting eye at each end
    for z in (-.268,): firm(torus(.020, .0058, G(-.008, .245, z), M.steel, 'y', 10, 5)); pin((-.008, .205, z), (-.008, .228, z), .009, M.steel, 6)
    belt([(0, -.120, .092), (0, .165, .052)], .355, M, .0075, .009)
    def crank(): pulley(.092, M, M.pul, M.steel, 24, 5, w=.0105, nose=.020)
    spin('crank', (0, -.120, .355), crank); spin('waterpump', (0, .165, .355), lambda: pulley(.052, M, M.pul, M.steel, 18, 4, w=.0105))
    bake('engineTug', tris=9000, tex=512)


# ------------------------------------------------------------------ seven in a star
@thing
def engineRadial():
    M = Mats(pul=lambda: castiron(name='pul', color='#3d3b39', rust=0, dirt=.6, wear=.3), band=lambda: brass(name='band', color='#86652c', worn='#b08c48', wear=.1, dirt=.55, rough=.45), barrel=lambda: castiron(name='barrel', color='#3a3835', tex=None, rough=.55, metal=.6, bump=.2, wear=.7, worn='#9b968c', rust=.12, dirt=.6), head=lambda: castalu(name='head', color='#8d8980', wear=.55, dirt=.7), nose=lambda: paint(name='nose', color='#6b7a83', rough=.42, wear=.45, worn='#b3aea4', dirt=.5, bump=.25), ringm=lambda: steel(name='ringm', color='#8f7a62', rough=.45, metal=.85, dirt=.4, rust=.15, coat=ringheat), tube=lambda: darksteel(name='tube', color='#2c2d30', rough=.3, dirt=.3))
    def ringheat(n, c, r, met, m): return n.mix(n.step(m['mid'], .38, .66), n.mix(n.step(m['big'], .35, .6), lin('#9a6a3c'), lin('#7b4630')), lin('#54465a')), r, met
    N_ = 7; at = lambda a, R, t=0., z=0.: (sin(a) * R + cos(a) * t, cos(a) * R - sin(a) * t, z)
    # crank case with a flat pad for every pot, nose case in front
    turn([(.086, -.080), (.108, -.072), (.114, -.056), (.114, .052), (.108, .066), (.090, .070)], (0, 0, 0), F, M.alu, 21, 30)
    firm(turn([(.108, .064), (.108, .074), (.094, .078), (.090, .104), (.076, .140), (.054, .168), (.050, .196), (.040, .200), (.038, .218)], (0, 0, 0), F, M.nose, 18, 35)); screws([(pol(.1010, (i + .5) / 14 * TAU, .0755), F) for i in range(14)], .0056, M.steel); screws([(pol(.045, i / 7 * TAU, .1985), F) for i in range(7)], .0045, M.steel)
    for i in range(N_): a = (i + .5) / N_ * TAU; loft([[at(a, R, t, z) for R, z in ((.088, .078), (.101, .078), (.066, .166), (.050, .166))] for t in (-.0035, .0035)], M.nose, smooth=20)
    for i in range(N_):
        a = i / N_ * TAU; d = pol(1, a, 0); tz = (0, 0, -math.degrees(a))
        turn([(.056, .108), (.056, .1165), (.045, .1165)], (0, 0, 0), d, M.iron, 8, 30); screws([(at(a, .1165, .050 * cos(b), .050 * sin(b)), d) for b in [k / 6 * TAU + .5 for k in range(6)]], .0050, M.steel)
        firm(turn(finned(.044, .062, .119, .205, 4, 0), (0, 0, 0), d, M.barrel, 10, 50)); firm(turn(finned(.050, .071, .205, .272, 3, 0) + [(.050, .282), (0, .295)], (0, 0, 0), d, M.head, 10, 50))
        # rocker boxes, push rods in their tubes, a plug between them
        for e in (-1, 1):
            t = e * .037; firm(loft([[at(a, R, t + x, .036 + z) for x, z in ((-w, -l), (w, -l), (w, l), (-w, l))] for R, w, l in ((.258, .014, .026), (.288, .015, .032), (.306, .010, .024))], M.head, (0, 1), 25)); screws([(at(a, .306, t, .036 + z), d) for z in (-.010, .010)], .0045, M.steel)
            pin(at(a, .098, e * .017, .082), at(a, .270, t, .0660), .0068, M.tube, 5, open=True)
        c = at(a, .238, 0, .066); pin(c, at(a, .240, 0, .084), .0080, M.cream, 5, open=True); firm(pin(at(a, .240, 0, .082), at(a, .241, 0, .104), .0090, M.bake, 5)); pipe([at(a, .241, 0, .102), at(a, .215, .004, .112), at(a, .165, .004, .106), at(a, .128, .002, .098)], .0042, M.gold, 4, 1, None, (0, 0))
        # exhaust to the ring, inlet from the blower
        pipe([at(a, .246, -.032, -.040), at(a, .255, -.032, -.090), at(a, .226, -.022, -.122)], .0170, M.ringm, 5, 1, None, (0, 0)); pipe([at(a, .108, .032, -.108), at(a, .162, .038, -.104), at(a, .226, .038, -.082), at(a, .248, .032, -.046)], .0125, M.head, 5, 1, None, (0, 0))
    # ignition ring: brass tube the leads come out of
    firm(turn([(.124 + .0085 * cos(-k / 5 * TAU), .094 + .0085 * sin(-k / 5 * TAU)) for k in range(6)], (0, 0, 0), F, M.brass, 24, 70)); [bx(.012, .024, .004, *pol(.112, (i + .5) / 7 * TAU, .084), M.brass, (0, 0, -math.degrees((i + .5) / 7 * TAU)), 0) for i in (0, 2, 4, 6)]
    # collector, open at the bottom; both ends turn back
    P = [pol(.220, PI + .42 + i / 16 * (TAU - .84), -.132) for i in range(17)]; e = lambda s: [(s * .072, -.232, -.160), (s * .066, -.240, -.205), (s * .066, -.240, -.264)]; firm(pipe(e(-1)[::-1] + P + e(1), .0275, M.ringm, 7, 1, None, (0, 0))); [mouth((s * .066, -.240, -.264), B_, .0275, M.ringm, M.dark, 8, .003) for s in (-1, 1)]
    for i in range(N_):
        a = (i + .5) / N_ * TAU
        if abs(a - PI) > .3: firm(turn([(.0275, -.008), (.0315, -.007), (.0315, .007), (.0275, .008)], pol(.220, a, -.132), (cos(a), -sin(a), 0), M.zinc, 7, 30))
    # blower case with ribs, plate for the gearbox
    firm(turn([(.108, .074), (.130, .088), (.130, .126), (.102, .150), (.100, .204), (.128, .211), (.128, .224), (0, .224)], (0, 0, 0), B_, M.nose, 20, 30)); [firm(bx(.006, .024, .056, *pol(.110, a, -.178), M.nose, (0, 0, -math.degrees(a)), 0)) for a in [(i + .5) / 8 * TAU for i in range(8)]]; screws([(pol(.117, i / 10 * TAU, -.2245), B_) for i in range(10)], .0062, M.steel); firm(turn([(.040, .223), (.040, .228), (.016, .229), (.016, .240), (0, .240)], (0, 0, 0), B_, M.steel, 10, 30))
    # two magnetos with their leads
    for s in (-1, 1): firm(turn([(.026, .140), (.031, .146), (.031, .186), (.027, .188), (.027, .200)], (s * .118, .104, 0), B_, M.black, 9, 35)); firm(turn([(.0285, .198), (.0285, .222), (.022, .233), (0, .235)], (s * .118, .104, 0), B_, M.bake, 9, 35)); pipe([(s * .128, .112, -.230), (s * .152, .128, -.226), (s * .162, .128, -.170), (s * .132, .098, -.080), (s * .100, .080, .030), (s * .094, .080, .090)], .0062, M.gold, 4, 1, None, (0, 0))
    # carburettor under the blower, oil sump between the lowest pots, generator
    bx(.066, .052, .056, 0, -.140, -.180, M.head, r=.004); firm(turn([(.024, 0), (.030, .004), (.030, .016), (.025, .020), (.025, .044), (.034, .052), (.036, .056), (.032, .056), (.024, .046)], (0, -.164, -.180), D, M.gold, 10, 35)); turn([(.0255, .048), (0, .048)], (0, -.164, -.180), D, M.dark, 10); firm(drum((.040, -.182, -.180), U, .015, -.020, .020, M.gold, 7, 0)); pipe([(.040, -.160, -.180), (.046, -.128, -.196), (.080, -.100, -.200)], .0045, M.copper, 5, 2)
    loft([[(x, y, z) for x, z in ((-w, .000), (w, .000), (w, .062), (-w, .062))] for y, w in ((-.100, .026), (-.195, .044), (-.214, .030))], M.head, (0, 1), 25); [firm(bx(.078, .005, .070, 0, -.150 - i * .014, .031, M.head, r=0)) for i in range(4)]; nut((0, -.214, .020), D, .010, M.brass, .008); pipe([(.024, -.205, .050), (.040, -.218, .090), (.082, -.150, .112), (.072, -.078, .100)], .0052, M.copper, 6, 2, None, (0, 0))
    firm(turn([(0, .092), (.028, .092), (.035, .098), (.035, .178), (.031, .186), (.016, .190), (.013, .218)], (0, -.200, 0), F, M.drum, 14, 35)); bx(.032, .070, .040, 0, -.140, .110, M.iron, r=.003)
    with detail(): turn([(.0345, .118), (.0365, .1185), (.0365, .1295), (.0345, .130)], (0, -.200, 0), F, M.brass, 32); [bx(.0015, .008, .018, *pol(.0350, a, .162, 0, -.2), M.dark, (0, 0, -math.degrees(a)), 0) for a in (1.2, 1.7, 2.2, 2.7, 3.2, 3.7, 4.2, 4.7, 5.2)]
    belt([(0, 0, .066), (0, -.200, .037)], .228, M)
    def crank(): pulley(.066, M, M.pul, M.steel, 18, 5, nose=.014); turn([(.022, .012), (.022, .026), (.014, .030), (.013, .046), (0, .046)], (0, 0, 0), F, M.bright, 8, 30)
    spin('crank', (0, 0, .228), crank); spin('idlerA', (0, -.200, .228), lambda: pulley(.037, M, M.dull, M.steel, 14))
    bake('engineRadial', tris=9000, tex=400)


# ------------------------------------------------------------------ the one that whistles
@thing
def engineTurbine():
    Y = .055; hotmetal = lambda name, z0, z1, **k: (lambda: steel(name=name, **{**dict(color='#a59f94', rough=.42, metal=.85, dirt=.35, scratch=.3, rust=.08, coat=heat(z0, z1)), **k}))
    M = Mats(pul=lambda: castiron(name='pul', color='#3d3b39', rust=0, dirt=.6, wear=.3), band=lambda: brass(name='band', color='#86652c', worn='#b08c48', wear=.1, dirt=.55, rough=.45), shell=lambda: steel(name='shell', color='#b4b0a6', rough=.32, metal=.8, dirt=.45, wear=.2), comp=lambda: paint(name='comp', color='#65786a', rough=.48, wear=.5, worn='#b3aea4', dirt=.6, bump=.3), can=hotmetal('can', .070, -.150), cone=hotmetal('cone', -.120, -.330), blade=lambda: steel(name='blade', color='#b9b6ae', rough=.35, metal=.85, dirt=.35), tank=lambda: paint(name='tank', color='#b8892f', rough=.42, wear=.45, dirt=.5, worn='#b3aea4'), plug=lambda: steel(name='plugm', color='#6a5a5c', metal=.7, rough=.5, coat=heat(-.200, -.420)))
    # intake: a spun bell, then the ribbed case of the compressor with its flanges
    firm(turn([(.120, .215), (.121, .345), (.127, .378), (.136, .394), (.145, .400), (.151, .394), (.151, .384), (.142, .366), (.135, .345), (.134, .322)], (0, Y, 0), F, M.shell, 28, 50)); turn([(.1205, .236), (0, .236)], (0, Y, 0), F, M.dark, 20)
    pr = [(.134, .330), (.151, .330), (.151, .316), (.137, .314)]
    for i in range(5): z = .290 - i * .026; r = .1355 - i * .0018; pr += [(r, z + .006), (r + .0095, z + .0025), (r + .0095, z - .0025)]
    firm(turn(pr + [(.126, .168), (.147, .167), (.147, .150), (.128, .149), (.128, .118), (.140, .100), (.162, .080), (.165, .076), (.165, .052), (.152, .040), (.106, .022)], (0, Y, 0), F, M.comp, 24, 32)); [nut(pol(.1445, (i + .5) / 12 * TAU, .316, 0, Y), B_, .0052, M.steel) for i in range(12)]; screws([(pol(.1375, i / 14 * TAU, .1672, 0, Y), F) for i in range(14)] + [(pol(.158, i / 14 * TAU, .0835, 0, Y), pol(.7, i / 14 * TAU, .7)) for i in range(14)], .0055, M.steel)
    [bx(.006, .014, .150, *pol(.139, a, .225, 0, Y), M.comp, (0, 0, -math.degrees(a)), 0) for a in (.40, -.40, 1.75, -1.75, 2.6, -2.6)]; [firm(bx(.006, .078, .030, *pol(.082, a, .262, 0, Y), M.blade, (0, 0, -math.degrees(a)), 0)) for a in [i / 5 * TAU for i in range(5)]]
    # eight burner cans, each with its nozzle and a line from the fuel ring
    for i in range(8):
        a = (i + .5) / 8 * TAU; c = pol(.127, a, 0, 0, Y); firm(turn([(.022, -.064), (.030, -.050), (.0425, -.034), (.0430, .094), (.034, .135), (.032, .160)], c, B_, M.can, 10, 35)); b = a + TAU / 8; pin(pol(.139, a, -.045, 0, Y), pol(.139, b, -.045, 0, Y), .0110, M.can, 6, open=True)
        firm(turn([(.0125, -.004), (.0125, .010), (.0070, .013), (.0070, .024)], pol(.150, a, .036, 0, Y), pol(.8, a, .6), M.brass, 6, 30)); pipe([pol(.165, a, .050, 0, Y), pol(.176, a, .066, 0, Y), pol(.180, a, .090, 0, Y)], .0036, M.steel, 4, 2, None, (0, 0))
        with detail(): [turn([(.0415, h - .006), (.0452, h - .004), (.0452, h + .004), (.0415, h + .006)], c, B_, M.can, 32) for h in (-.002, .088)]; [turn([(.0040, .0428), (.0036, .0418), (0, .0418)], (c[0], c[1], -.072), pol(1, a + q, 0), M.dark, 12) for q in (-.8, -.4, 0, .4, .8)]
    firm(turn([(.180 + .0052 * cos(-k / 5 * TAU), .092 + .0052 * sin(-k / 5 * TAU)) for k in (0, 1, 2, 3, 4, 5)], (0, Y, 0), F, M.copper, 24, 80)); turn([(.092, .024), (.092, -.130)], (0, Y, 0), F, M.can, 12)
    # hot end: turbine ring, bolted, then the cone, blue where the flame has been
    firm(turn([(.088, .118), (.150, .128), (.169, .134), (.1695, .163), (.145, .168), (.137, .202), (.144, .203), (.144, .216), (.130, .218), (.121, .320), (.1195, .372), (.124, .380), (.124, .390), (.1165, .392), (.116, .300), (.120, .235)], (0, Y, 0), B_, M.cone, 24, 35)); [nut(pol(.160, (i + .5) / 14 * TAU, -.164, 0, Y), B_, .0054, M.steel, .004) for i in range(14)]; screws([(pol(.1385, i / 12 * TAU, -.2165, 0, Y), B_) for i in range(12)], .0045, M.steel)
    with detail(): turn([(.1235, .272), (.1262, .2735), (.1265, .276), (.1232, .277)], (0, Y, 0), B_, M.plug, 56)
    turn([(.119, .240), (.066, .240)], (0, Y, 0), B_, M.dark, 20); turn([(.068, .238), (.066, .264), (.044, .315), (.014, .352), (0, .355)], (0, Y, 0), B_, M.plug, 14, 60); [bx(.005, .052, .040, *pol(.092, a, -.272, 0, Y), M.plug, (0, 0, -math.degrees(a)), 0) for a in [i / 4 * TAU + .4 for i in range(4)]]
    g1 = glow('hot', '#ff6a2c'); turn([(.1165, .2408), (.0675, .2408)], (0, Y, 0), B_, g1, 20); turn([(.0686, .2410), (.0666, .2643), (.0446, .3155), (.0146, .3527), (0, .3557)], (0, Y, 0), B_, g1, 14, 60)
    # reduction gearbox slung below, ribbed, the bolted front plate stands proud
    o = both([(.070, -.100), (.124, -.146), (.124, -.230), (.090, -.264)]); firm(rod(o, [(.060, 1), (.262, 1)], M.alu)); o2 = [(x * 1.05, -.16 + (y + .16) * 1.05 + .0025) for x, y in o]; firm(plate(o2, .014, (0, 0, .258), M.alu, 'z', .001)); [firm(plate([(x * 1.04, -.16 + (y + .16) * 1.03) for x, y in o], .006, (0, 0, .082 + i * .040), M.alu, 'z', 0)) for i in range(4)]
    [nut((x * s, y, .265), F, .0064, M.steel, .005) for s in (-1, 1) for x, y in ((.050, -.106), (.100, -.130), (.121, -.190), (.108, -.248), (.040, -.260))]; [bx(.018, .080, .110, s * .064, -.078, .160, M.comp, (0, 0, s * 14), .002) for s in (-1, 1)]; turn([(.040, .263), (.040, .270), (.034, .276), (.022, .280), (.020, .306)], (0, -.185, 0), F, M.dull, 14, 30); turn([(.026, .263), (.026, .290), (.014, .292), (.012, .306)], (.095, -.130, 0), F, M.dull, 10, 30)
    with detail(): word('1 : 6', .022, (-.055, -.150, .2653), (1, 0, 0), (0, 1, 0), M.alu, .0016, .0008)
    # its shaft housing runs back under the burners to the flange for the gearbox
    firm(turn([(.044, -.062), (.042, -.040), (.030, -.026), (.025, 0), (.025, .285), (.031, .296), (.034, .340), (.070, .345), (.073, .349), (.073, .364), (.070, .368), (.022, .368), (.020, .374), (0, .374)], (0, -.185, 0), B_, M.iron, 16, 30)); screws([(pol(.053, i / 6 * TAU, -.368, 0, -.185), B_) for i in range(6)], .0070, M.steel); plate([(-.058, -.226), (.058, -.226), (.050, -.140), (.030, -.105), (-.030, -.105), (-.050, -.140)], .012, (0, 0, -.268), M.comp, 'z', .001); [pipe([(s * .034, -.115, -.268), (s * .070, -.085, -.235), (s * .080, -.045, -.195)], .0075, M.steel, 6, 2, None, (0, 0)) for s in (-1, 1)]
    # oil tank, strapped to a bracket
    firm(turn([(0, -.128), (.020, -.126), (.036, -.116), (.041, -.104), (.041, .104), (.036, .116), (.020, .126), (0, .128)], (-.194, -.118, .090), F, M.tank, 14, 50)); bx(.066, .010, .170, -.146, -.140, .090, M.comp, (0, 0, 8), .001); [firm(turn([(.0405, -.007), (.0435, -.006), (.0435, .006), (.0405, .007)], (-.194, -.118, z), F, M.steel, 14, 30)) for z in (.022, .158)]; pin((-.198, -.080, .110), (-.202, -.062, .110), .013, M.brass, 8); firm(turn([(.018, 0), (.019, .003), (.019, .011), (0, .012)], (-.202, -.063, .110), (-.2, 1, 0), M.brass, 9, 30)); pipe([(-.194, -.118, -.034), (-.192, -.122, -.066), (-.170, -.160, -.074), (-.120, -.186, -.020), (-.088, -.190, .064)], .0090, M.hose, 7, 2, None, (0, 0))
    with detail(): word('OIL', .030, (-.2352, -.118, .090), (0, 0, 1), (0, 1, 0), M.black, .0008, .0012)
    # fuel control: a box full of small screws, lines to the ring, an igniter lead
    loft([zr(w, h, .010, z, .174, -.106) for w, h, z in ((.060, .082, .090), (.070, .092, .096), (.070, .092, .206), (.060, .082, .212))], M.dull, smooth=30); bx(.050, .024, .084, .176, -.050, .150, M.alu, r=.002); firm(turn([(.022, 0), (.022, .008), (.015, .010), (.015, .022), (.010, .025), (0, .025)], (.209, -.106, .122), (1, 0, 0), M.brass, 9, 30)); screws([((.209, y, z), (1, 0, 0)) for y in (-.144, -.068) for z in (.104, .152, .198)], .005, M.steel); [nut((.209, y, .175), (1, 0, 0), .009, M.brass, .010) for y in (-.085, -.125)]
    pipe([(.218, -.085, .175), (.238, -.074, .170), (.240, -.020, .140), (.212, .020, .102), (.178, .036, .092)], .0060, M.red, 6, 2, None, (0, 0)); pipe([(.218, -.125, .175), (.234, -.140, .160), (.222, -.150, .090), (.160, -.170, .040), (.100, -.176, .058)], .0060, M.hose, 5, 2, None, (0, 0)); [pipe([(.200, y, .092), (.212, y, .020), (.216, y + .022, -.080), (.180, y + .085, -.158), (.146, .000, -.205)], .0046, m, 5, 2, None, (0, 0)) for y, m in ((-.140, M.rubber), (-.124, M.gold))]
    belt([(.0, -.185, .052), (.095, -.130, .027)], .318, M)
    def fan(): blade(15, .034, .1165, M.blade, .015, .023, .95, .52, .0, .004, .0012); firm(turn([(.034, -.020), (.037, .004), (.033, .024), (.022, .044), (.009, .056), (0, .058)], (0, 0, 0), F, M.shell, 14, 60))
    spin('fan', (0, Y, .315), fan); spin('crank', (0, -.185, .318), lambda: pulley(.052, M, M.pul, M.steel, 18, 4)); spin('idlerA', (.095, -.130, .318), lambda: pulley(.027, M, M.dull, M.steel, 14))
    bake('engineTurbine', tris=9000, tex=512)


run()
