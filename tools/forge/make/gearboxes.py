import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _run = forge.run; forge.run = lambda: None                                 # engines1 lends its pieces, its engines are not made
from engines1 import *; forge.run = _run; from forge import *; forge.MAKE.clear(); apply = forge.apply
# Gearboxes. In the game's axes: the bell looks to +z (Blender -y), the output shaft to -z. One rib for every gear, so the gears can be counted. The turret of the stick has its foot at (0, .071, -.018) in all of them: the car's own stick stands there.
# fourSpeed is written in Blender's axes, the others in the game's (as in engines1).


def tapped(r, n, y, mat, a0=0., rad=.0045, axis='-y'):
    """a circle of bolts round the shaft"""
    for i in range(n): a = a0 + i / n * TAU; bolt((r * cos(a), y, r * sin(a)), axis, rad, mat)


@thing
def fourSpeed():
    alu = castalu(color='#8f8c84', dirt=.75, wear=.45); dark = castalu(name='lid', color='#77746c', dirt=.8); st = steel(dirt=.5, rust=.12); irn = castiron(rust=.35); br = brass()
    # bell housing: a flared cast bell with a flange, ears for the bolts and ribs running back from it
    lathe([(.050, .012), (.056, .0), (.066, -.022), (.083, -.046), (.090, -.056), (.0985, -.058), (.0985, -.070), (.088, -.071), (.080, -.066), (.060, -.040), (.045, -.030), (0, -.030)], (0, -.095, 0), alu, 'y', 40, rot=(-90, 0, 0))
    for i in range(6): a = i / 6 * TAU + .26; cyl(.0125, .012, (.0985 * cos(a), -.159, .0985 * sin(a)), alu, 'y', 14, .002); bolt((.1005 * cos(a), -.153, .1005 * sin(a)), 'y', .0052, st)
    fin = slab([(-.150, .080), (-.092, .046), (-.092, .062), (-.150, .092)], .0055, (0, 0, 0), alu, 'x', .0012); ring(fin, 8, 'y')                              # ribs behind the bell
    cyl(.012, .075, (0, -.150, 0), st, 'y', 16, .001); cyl(.0145, .02, (0, -.118, 0), irn, 'y', 16)            # input shaft and its bearing sleeve
    # the case: a rounded box, thinner towards the tail
    c = slab([(-.070, -.060), (-.050, -.078), (.050, -.078), (.070, -.060), (.074, .030), (.060, .062), (-.060, .062), (-.074, .030)], .178, (0, .000, 0), alu, 'y', .007, 3)
    for v in (apply(c)).data.vertices: k = 1 - .10 * max(0, v.co.y / .09); v.co.x *= k; v.co.z = (v.co.z + .01) * k - .01
    for i in range(4):                                                                   # one rib for a gear
        y = -.058 + i * .038; k = 1 - .10 * max(0, y / .09); slab([(x * k * 1.075, z * k * 1.09 - .001) for x, z in [(-.070, -.060), (-.050, -.078), (.050, -.078), (.070, -.060), (.074, .030), (.060, .058), (-.060, .058), (-.074, .030)]], .007, (0, y, 0), alu, 'y', .0018)
    # lid with the turret of the stick
    boxy((.108, .150, .010), (0, -.004, .067), dark, r=.003); boxy((.116, .158, .0035), (0, -.004, .0618), card(color='#3a3026', wear=0), r=0)      # gasket
    for x in (-.046, .046):
        for y in (-.070, -.026, .018, .062): bolt((x, y - .0, .072), 'z', .0048, st)
    lathe([(.036, 0), (.034, .006), (.025, .012), (.021, .026), (.023, .030), (.023, .036), (.019, .038), (.0, .038)], (0, .018, .071), dark, 'z', 24); lathe([(.021, 0), (.018, .010), (.012, .016), (.0085, .020), (0, .020)], (0, .018, .106), rubber(), 'z', 18); cyl(.0062, .03, (0, .018, .132), st, 'z', 12, .001)
    # tail housing, output flange
    lathe([(.056, 0), (.054, .010), (.040, .022), (.033, .040), (.033, .052), (.030, .054), (0, .054)], (0, .086, -.006), alu, 'y', 28); [boxy((.0045, .036, .020), (.041 * cos(a), .108, -.006 + .041 * sin(a)), alu, (0, -math.degrees(a) + 90, 0), .0012) for a in (.5, PI - .5, -.5, PI + .5)]
    tapped(.047, 6, .097, st, .3, .004, 'y'); cyl(.0125, .034, (0, .152, -.006), st, 'y', 16, .001); cyl(.031, .008, (0, .162, -.006), irn, 'y', 28, .0015); [bolt((.0215 * cos(a), .166, -.006 + .0215 * sin(a)), 'y', .0042, st, washer=False) for a in (.78, 2.35, 3.92, 5.5)]
    # drain and filler plug, breather, speedo drive, mounting ears
    cyl(.012, .006, (.077, -.018, -.022), br, 'x', 6, .001); cyl(.0085, .006, (.0815, -.018, -.022), br, 'x', 6, .001); cyl(.0105, .008, (.012, .030, -.082), st, 'z', 6, .001); cyl(.004, .016, (-.038, .052, .078), br, 'z', 10, .0006); cyl(.0065, .006, (-.038, .052, .088), br, 'z', 12, .001)
    cyl(.010, .020, (-.044, .108, .006), br, 'x', 14, .0015); tube([(-.054, .108, .006), (-.072, .106, .010), (-.082, .080, .026), (-.080, .030, .050)], .0042, rubber(), 8, 5)
    for s in (-1, 1): b = slab([(-.022, -.010), (.022, -.010), (.016, .012), (-.016, .012)], .016, (s * .076, .046, -.056), alu, 'x', .0025); cut(b, cyl(.0055, .05, (s * .076, .046, -.057), axis='x', r=0))
    # the patched corner: a plate riveted over a crack, weld beads round it
    pl = boxy((.050, .003, .040), (.0, .0, 0), steel(color='#7d776d', rust=.45, dirt=.6), r=.0008, cut=1); pl.rotation_euler = (0, 0, math.radians(90)); pl.location = (.0745, .052, .004)
    with detail():
        for a, b in ((-.019, .013), (.019, .013), (-.019, -.014), (.019, -.014)): ball(.0026, (.0762, .052 + a, .004 + b), st, (.6, 1, 1), 10, 6)
        text('4 F', .020, (-.0725, -.004, -.018), alu, '-x', .0012, bold=.0006); text('SAE 90', .008, (.0, -.045, .0722), dark, 'z', .0007)
    bake('fourSpeed', 2600)


def bake(name, tris=2600, tex=448, nor=280, mrt=208, sharp=44): finish(name, tris=tris, tex=tex, nor=nor, mrt=mrt, sharp=sharp, cage=.0035, q=72)


def sec(w, h, r, z, cx=0., cy=0., n=2):
    """a rounded rectangle standing at z, for loft"""
    return [(x, y, z) for x, _, y in rr(w, h, r, 0, cx, cy, n)]


def sup(w, h, z, cy=0., p=2.6, n=24, waist=0., wide=.024):
    """between a circle (p 2) and a box. waist: pinched in the middle, as round two drums"""
    l = []
    for i in range(n): a = (i + .5) / n * TAU; c, s = cos(a), sin(a); x, y = w / 2 * math.copysign(abs(c) ** (2 / p), c), h / 2 * math.copysign(abs(s) ** (2 / p), s); l.append((x, cy + y * (1 - waist * math.exp(-(x / wide) ** 2)), z))
    return l


def rib(f, z, g, t, mat):
    """a rib round the case. f(z, more) is its outline there"""
    return loft([f(z + t / 2, -.002), f(z + t * .3, g), f(z - t * .3, g), f(z - t / 2, -.002)], mat, (0, 0), 40)


def studs(r, n, z, d, rad, mat, a0=0., cy=0., cx=0., stud=0.):
    for i in range(n): a = a0 + i / n * TAU; nut((cx + r * cos(a), cy + r * sin(a), z), (0, 0, d), rad, mat, n=6, stud=stud)


def screws(pts, d, r, mat, flat=.0025):
    """small heads that are only painted on"""
    with detail(): [turn([(r, 0), (r * .9, flat), (0, flat)], p, d, mat, 6, 25) for p in pts]


def word(s, size, at, right, up, mat, depth=.0012, bold=.0005):
    r, u = G(*right).normalized(), G(*up).normalized(); n = r.cross(u); return text(s, size, G(*at), mat, rot=tuple(math.degrees(a) for a in Matrix((r, u, n)).transposed().to_euler()), depth=depth, bold=bold)


def shaft(M, z0, z1=.187, r=.012):
    """input shaft with its splines, and the sleeve of the bearing"""
    turn([(0, z0), (r, z0), (r, z1 - .003), (r - .003, z1), (0, z1)], (0, 0, 0), (0, 0, 1), M.bright, 14); turn([(r + .010, z0 - .002), (r + .009, z0 + .006), (r + .0035, z0 + .008), (r + .0035, z0 + .024), (r, z0 + .024)], (0, 0, 0), (0, 0, 1), M.iron, 14)
    with detail(): [bx(.0022, .0022, .034, (r + .0002) * cos(i / 10 * TAU), (r + .0002) * sin(i / 10 * TAU), z1 - .024, M.steel, (0, 0, 0), .0004) for i in range(10)]


def yoke(M, z=-.158, r=.031, n=4, mat=None, y=0.):
    """output flange with its bolts and the nut in the middle"""
    turn([(.0135, z + .02), (.0135, z), (r - .002, z), (r, z - .002), (r, z - .007), (r - .002, z - .009), (.016, z - .009), (.014, z - .006), (0, z - .006)], (0, y, 0), (0, 0, 1), mat or M.iron, 22); studs(r * .72, n, z - .009, -1, .0045, M.steel, .785, y); nut((0, y, z - .006), (0, 0, -1), .0088, M.steel, .006, .004)


def turret(M, mat, prof=((.036, 0), (.034, .006), (.025, .012), (.021, .026), (.023, .030), (.023, .036), (.019, .038)), n=20, pad=0., boot=None, tall=.022, up=.146):
    """where the stick stands. prof: (radius, height over the foot); pad: how far its foot goes on downwards"""
    h = prof[-1][1]; r = prof[-1][0]; turn([(prof[0][0], -pad), *prof, (0, h)], (0, .071, -.018), (0, 1, 0), mat, n); turn([(r, h - .003), (r * .98, h + tall * .22), (r * .74, h + tall * .42), (r * .8, h + tall * .55), (r * .5, h + tall * .8), (.0075, h + tall), (0, h + tall)], (0, .071, -.018), (0, 1, 0), boot or M.rubber, 14); pin((0, .071 + h + tall - .004, -.018), (0, up, -.018), .0062, M.bright, 10)


def hexplug(at, d, r, mat, M, n=6):
    """a big plug on its collar"""
    turn([(r * 1.25, -.004), (r * 1.25, .003), (r * 1.1, .005), (0, .005)], at, d, mat, 18); v = Vector(d); nut(tuple(Vector(at) + v * .005), d, r, mat, r * .7, n=n)


@thing
def threeSpeed():
    M = Mats(body=lambda: castiron(name='lump', color='#5d4f44', rust=.24, dirt=.6, wear=.5, bump=.9, worn='#94877a'), lug=lambda: castiron(name='lug', color='#4d443d', rust=.25))
    f = lambda z, g=0.: (lambda k: sup(.166 * k + g * 2, .154 * k + g * 2, z, -.012, 2.5, 24))(1 - .28 * max(0, abs(z + .005) / .09) ** 2.4)
    b = loft([sup(.09, .09, .098, 0, 2.2, 24), *[f(z) for z in (.086, .060, .030, -.005, -.04, -.07, -.090)], sup(.085, .085, -.106, -.004, 2.2, 24), sup(.066, .066, -.118, 0, 2, 24)], M.body, (0, 1), 60); lumps(b, .035, .0022, 3)
    for z in (.050, -.004, -.058): lumps(rib(f, z, .0095, .024, M.body), .03, .0012, 5)
    # a short thick pot for a bell, four heavy ears
    turn([(.050, .080), (.066, .090), (.078, .106), (.081, .126), (.099, .131), (.1035, .135), (.1035, .152), (.099, .157), (.083, .157), (.077, .118), (.040, .102), (0, .102)], (0, 0, 0), (0, 0, 1), M.body, 30)
    for i in range(4): a = i * PI / 2 + .785; c, s = cos(a), sin(a); turn([(.019, .128), (.019, .154), (.017, .157), (0, .157)], (.098 * c, .098 * s, 0), (0, 0, 1), M.body, 12); nut((.101 * c, .101 * s, .128), (0, 0, -1), .0082, M.steel, n=6); turn([(.0068, .1572), (0, .1574)], (.101 * c, .101 * s, 0), (0, 0, 1), M.dark, 8)
    # the one long bolt that holds it all together
    B = lambda z: (.083, .040, z)
    for z in (.050, -.058): turn([(.0, -.015), (.0135, -.014), (.015, -.010), (.015, .010), (.0135, .014), (0, .015)], B(z), (0, 0, 1), M.body, 10); bx(.022, .022, .022, .073, .034, z, M.body, (0, 0, 30), .003)
    firm(pin(B(.090), B(-.150), .0066, M.steel, 8)); turn([(.0165, 0), (.0165, .003), (0, .003)], B(.0655), (0, 0, 1), M.steel, 12); nut(B(.068), (0, 0, 1), .0165, M.steel, .013, n=4); nut(B(-.073), (0, 0, -1), .0125, M.steel, .012, n=6); nut(B(-.087), (0, 0, -1), .0115, M.steel, .008, n=6)
    with detail(): [turn([(.0066, -.001), (.0076, 0), (.0066, .001)], B(-.100 - i * .004), (0, 0, 1), M.steel, 10) for i in range(12)]
    turret(M, M.lug, ((.041, 0), (.040, .005), (.030, .009), (.024, .017), (.0215, .028), (.0225, .031), (.0225, .036), (.019, .038)), pad=.016)
    for a in (.785, 2.356, 3.927, 5.498): nut((.034 * cos(a), .076, -.018 + .034 * sin(a)), (0, 1, 0), .005, M.steel, n=6)
    turn([(.040, -.112), (.038, -.122), (.030, -.130), (.028, -.146), (.024, -.150), (0, -.150)][::-1], (0, 0, 0), (0, 0, 1), M.body, 20); shaft(M, .100); yoke(M)
    hexplug((-.0835, -.020, -.031), (-1, 0, 0), .0115, M.brass, M); hexplug((0, -.0885, .023), (0, -1, 0), .0105, M.iron, M, 4)
    with detail(): word('III', .024, (-.0835, .012, -.031), (0, 0, 1), (0, 1, 0), M.body, .0016, .0012)
    bake('threeSpeed', 2500)


@thing
def fiveSpeed():
    M = Mats(body=lambda: castalu(name='slim', color='#aaa79d', dirt=.65, wear=.4), lug=lambda: castalu(name='lug', color='#8b887f', dirt=.7))
    f = lambda z, g=0.: (lambda k: sec(.092 * k + g * 2, .148 * k + g * 2, .020 + g * .7, z, 0, -.012, 3))(1 - .16 * max(0, -(z + .03) / .06) ** 2 * (z < -.03))
    loft([f(.080), f(.070), f(-.03), f(-.055), f(-.078), sec(.066, .080, .03, -.092, 0, -.006, 3)], M.body, (0, 1), 45)
    for i in range(5): rib(f, .057 - i * .027, .0135, .0085, M.body)
    # a long flare, thin at the lip, with four webs
    turn([(.044, .070), (.049, .088), (.062, .112), (.082, .134), (.0915, .143), (.099, .146), (.099, .156), (.091, .158), (.076, .138), (.052, .110), (.034, .098), (0, .098)], (0, 0, 0), (0, 0, 1), M.body, 32)
    for i in range(6): a = i / 6 * TAU + .52; c, s = cos(a), sin(a); turn([(.0115, .143), (.0115, .157), (0, .157)], (.098 * c, .098 * s, 0), (0, 0, 1), M.body, 10); nut((.100 * c, .100 * s, .143), (0, 0, -1), .0056, M.steel, n=6)
    for a in (PI / 2, -PI / 2): cc = [(.044, .066), (.052, .078), (.089, .141), (.0795, .1365), (.058, .112), (.043, .084)]; plate([(z, (r if a > 0 else -r)) for r, z in cc], .006, (0, 0, 0), M.body, 'x')
    for s in (1, -1): plate([(r * s, z) for r, z in [(.040, .070), (.050, .076), (.089, .141), (.0795, .1365), (.058, .112), (.040, .084)]], .006, (0, 0, 0), M.body, 'y')
    # long slim tail
    turn([(0, -.152), (.0235, -.152), (.027, -.149), (.027, -.140), (.0235, -.136), (.027, -.108), (.033, -.095), (.044, -.090), (.044, -.080)], (0, 0, 0), (0, 0, 1), M.body, 22); studs(.0395, 5, -.0905, -1, .0042, M.steel, .3)
    for s in (1, -1): plate([(-.088, .040), (-.130, .024), (-.088, .024)] if s > 0 else [(-.088, -.040), (-.130, -.024), (-.088, -.024)], .005, (0, 0, 0), M.body, 'x')
    # narrow lid
    bx(.074, .009, .128, 0, .0655, -.004, M.lug, r=.003); bx(.078, .003, .132, 0, .0605, -.004, M.gasket, r=0)
    for x in (-.030, .030):
        for z in (.050, .010, -.056): nut((x, .070, z), (0, 1, 0), .0046, M.steel, n=6)
    turret(M, M.lug, ((.030, 0), (.029, .005), (.022, .011), (.0185, .024), (.0205, .027), (.0205, .035), (.017, .037)), pad=.004); shaft(M, .096); yoke(M)
    # the lever of the selector on one side with its rod, the plugs and the lamp switch on the other
    turn([(.017, 0), (.016, .006), (.010, .008), (.009, .017), (0, .017)], (-.0585, .012, .0165), (-1, 0, 0), M.lug, 14); plate(oval(.0165, .012, .0165, -.030, .0085, 4), .0045, (-.074, 0, 0), M.zinc, 'x'); nut((-.076, .012, .0165), (-1, 0, 0), .0062, M.steel, n=6); firm(pin((-.0795, -.030, .0165), (-.0795, -.022, -.092), .0032, M.steel, 6)); bx(.050, .013, .006, -.061, -.022, -.082, M.lug, r=.0015); nut((-.076, -.030, .0165), (-1, 0, 0), .0045, M.steel, .007, n=6)
    hexplug((.058, -.030, .0165), (1, 0, 0), .0092, M.brass, M); hexplug((.058, -.060, -.0375), (1, 0, 0), .0085, M.steel, M); turn([(.008, 0), (.008, .008), (.0055, .010), (.0055, .018), (0, .018)], (.044, .020, -.064), (1, 0, 0), M.brass, 10); pipe([(.061, .020, -.064), (.070, .026, -.070), (.060, .058, -.080), (.036, .066, -.076)], .0026, M.rubber, 6, 3)
    with detail(): word('5', .026, (.0445, .020, .0165), (0, 0, -1), (0, 1, 0), M.body, .0015, .001); word('80W', .009, (0, .0702, .034), (1, 0, 0), (0, 0, -1), M.lug, .0009)
    bake('fiveSpeed', 2700)


@thing
def sixSpeed():
    M = Mats(body=lambda: castalu(name='billet', tex=None, color='#9b9c9c', rough=.24, metal=.9, bump=.08, dirt=.35, wear=.25, worn='#e2e0da', scratch=.35, blotch=.1), blue=lambda: steel(name='anod', color='#2c4f86', rough=.28, dirt=.25, wear=.35, worn='#c9c7c0'), redd=lambda: steel(name='anodr', color='#9a2f27', rough=.28, dirt=.25, wear=.35, worn='#c9c7c0'), gold=lambda: steel(name='anodg', color='#b08a3c', rough=.28, dirt=.25, wear=.25))
    # turned from one bar: six collars, clean grooves
    P = [(0, .080), (.071, .080), (.073, .078), (.073, .066), (.071, .064), (.058, .064)]; y = -.006
    for i in range(6): z = .056 - i * .0205; P += [(.058, z), (.0695, z), (.0705, z - .001), (.0705, z - .010), (.0695, z - .011), (.058, z - .011)]
    P += [(.058, -.066), (.066, -.066), (.067, -.068), (.067, -.078), (.065, -.080), (.045, -.080), (.036, -.092), (.036, -.112), (.030, -.118), (.0245, -.122), (.0245, -.144), (0, -.144)]
    turn(P[::-1], (0, 0, 0), (0, 0, 1), M.body, 30, 30)
    # a bell that is only a ring on six legs
    turn([(.088, .143), (.099, .143), (.1005, .1445), (.1005, .1585), (.099, .160), (.088, .160), (.0865, .1585), (.0865, .1445), (.088, .143)], (0, 0, 0), (0, 0, 1), M.body, 34)
    for i in range(6): a = i / 6 * TAU + PI / 6; c, s = cos(a), sin(a); l = pipe([(.064 * c, .064 * s, .070), (.074 * c, .074 * s, .092), (.0925 * c, .0925 * s, .146)], .0085, M.body, 4, 1, flat=1.0, up=(cos(a + .785), sin(a + .785), 0)); turn([(.0068, .1595), (.0068, .165), (.006, .166), (0, .166)], (.0935 * c, .0935 * s, 0), (0, 0, 1), M.black, 8); turn([(.006, -.0800), (.006, -.0855), (0, -.0855)][::-1], (.056 * c, .056 * s, 0), (0, 0, 1), M.black, 8)
    with detail(): [turn([(.0034, .1662), (0, .1662)], (.0935 * cos(i / 6 * TAU + PI / 6), .0935 * sin(i / 6 * TAU + PI / 6), 0), (0, 0, 1), M.dark, 6) for i in range(6)]
    # milled deck under the stick
    loft([[(x * .9, .040, z) for x, _, z in rr(.062, .108, .010, 0, 0, -.018, 2)], rr(.062, .108, .010, .069, 0, -.018, 2), rr(.059, .105, .009, .071, 0, -.018, 2)], M.body, (0, 1), 30)
    for x in (-.0235, .0235):
        for z in (.028, -.064): turn([(.0055, 0), (.0055, .005), (0, .005)], (x, .071, z), (0, 1, 0), M.black, 8)
    turret(M, M.body, ((.025, 0), (.025, .006), (.020, .008), (.017, .012), (.017, .026), (.0195, .027), (.0195, .035), (.018, .037)), 22, tall=.018); turn([(.0172, .014), (.0205, .0145), (.0205, .022), (.0172, .0225)], (0, .071, -.018), (0, 1, 0), M.blue, 20)
    shaft(M, .080, r=.011); yoke(M, -.150, .029, 4, M.blue); turn([(.0245, -.128), (.0275, -.1285), (.0275, -.137), (.0245, -.1375)][::-1], (0, 0, 0), (0, 0, 1), M.gold, 20)
    # two fittings and a braided line to the cooler, a plug
    for z, m, q in ((.030, M.redd, 1), (-.052, M.blue, 1)): turn([(.0105, -.006), (.0105, .004), (0, .004)], (.068, -.022, z), (1, 0, 0), m, 6, 20); turn([(.0075, .003), (.0075, .008), (.0095, .009), (.0095, .017), (0, .017)], (.068, -.022, z), (1, 0, 0), m, 10, 20)
    pipe([(.083, -.022, .030), (.0955, -.026, .024), (.100, -.032, -.010), (.0955, -.026, -.046), (.083, -.022, -.052)], .0062, M.hose, 8, 3)
    hexplug((-.0655, -.026, -.011), (-1, 0, 0), .0085, M.gold, M)
    with detail(): word('VI', .020, (0, .0712, .017), (1, 0, 0), (0, 0, -1), M.dark, .0004, .0004); [word(str(i + 1), .0075, (-.0705, .006, .0505 - i * .0205), (0, 0, 1), (0, 1, 0), M.dark, .0005) for i in range(6)]
    bake('sixSpeed', 2700, sharp=34)


@thing
def haulFive():
    M = Mats(body=lambda: castiron(name='ox', color='#5c5846', rust=.33, dirt=.65, wear=.5, worn='#8d877a', bump=.8), lug=lambda: castiron(name='lug', color='#4a473c', rust=.35)); y = -.028
    f = lambda z, g=0.: sec(.176 + g * 2, .176 + g * 2, .012, z, 0, y, 1)
    loft([f(.084), f(-.088)], M.body, (1, 1), 35)
    for i in range(5): z = .058 - i * .0285; loft([sec(.196, .186, .010, z + .0075, 0, y - .004, 1), sec(.202, .192, .012, z + .0045, 0, y - .004, 1), sec(.202, .192, .012, z - .0045, 0, y - .004, 1), sec(.196, .186, .010, z - .0075, 0, y - .004, 1)], M.body, (1, 1), 35)
    # square bell: a pyramid with a flat frame
    b = loft([sec(.170, .170, .014, .078, 0, y, 3), sec(.150, .150, .03, .092, 0, -.012, 3), sec(.186, .182, .035, .134, 0, -.004, 3), sec(.190, .186, .035, .138, 0, -.004, 3)], M.body, (1, 1), 35); cut(b, turn([(0, .100), (.045, .100), (.080, .120), (.0865, .150), (0, .150)], (0, 0, 0), (0, 0, 1), M.body, 24)); O = [(x, q) for x, q, _ in sec(.216, .206, .028, 0, 0, -.004, 3)]; H = [(.086 * cos(i / 24 * TAU), .086 * sin(i / 24 * TAU)) for i in range(24)]; plate(O, .020, (0, 0, .146), M.body, 'z', .0025, [H]);
    for x in (-1, 1):
        for q in (-1, 1): nut((x * .088, -.004 + q * .083, .136), (0, 0, -1), .0085, M.steel, n=6); nut((x * .088, -.004 + q * .083, .156), (0, 0, 1), .0085, M.steel, n=6, stud=.004)
    # rear plate with the caps of two bearings
    bx(.196, .188, .012, 0, y, -.092, M.lug, r=.003); turn([(.046, -.096), (.045, -.106), (.036, -.112), (.032, -.138), (.026, -.142), (0, -.142)][::-1], (0, 0, 0), (0, 0, 1), M.body, 20); turn([(.036, -.096), (.034, -.108), (.028, -.112), (0, -.112)][::-1], (.026, -.076, 0), (0, 0, 1), M.body, 18); studs(.0405, 4, -.104, -1, .0052, M.steel, .785)
    for x, q in ((-.086, .056), (.086, .056), (-.086, -.026), (.086, -.026), (-.086, -.108), (.086, -.108), (-.030, -.108)): nut((x, q, -.098), (0, 0, -1), .0072, M.steel, n=6)
    # the drain plug, as big as a fist
    turn([(.043, -.018), (.042, .004), (.038, .007), (0, .007)], (.095, -.062, .001), (1, 0, 0), M.body, 20); turn([(.0355, 0), (.0355, .003), (0, .003)], (.102, -.062, .001), (1, 0, 0), M.copper, 20); nut((.105, -.062, .001), (1, 0, 0), .031, M.brass, .020, n=6)
    with detail(): word('OIL', .015, (.1252, -.062, .001), (0, 0, -1), (0, 1, 0), M.brass, .001, .0006)
    # lid, lifting eye
    bx(.150, .012, .146, 0, .0645, -.006, M.lug, r=.003); bx(.156, .003, .152, 0, .0590, -.006, M.gasket, r=0)
    for x in (-.064, .064):
        for z in (.056, -.006, -.068): nut((x, .0705, z), (0, 1, 0), .0065, M.steel, n=6)
    turret(M, M.lug, ((.042, 0), (.041, .008), (.031, .013), (.027, .027), (.029, .030), (.029, .037), (.024, .039)), pad=.002, tall=.024)
    pipe([(-.028, .068, .052), (-.027, .084, .052), (-.013, .096, .052), (.013, .096, .052), (.027, .084, .052), (.028, .068, .052)], .0052, M.iron, 6, 2)
    shaft(M, .098, r=.0135); yoke(M, -.156, .036, 6); hexplug((-.098, -.010, .015), (-1, 0, 0), .0105, M.steel, M)
    bx(.004, .030, .060, -.1025, -.062, .0, M.brass, r=.0008); screws([(-.1045, -.050, .026), (-.1045, -.050, -.026), (-.1045, -.074, .026), (-.1045, -.074, -.026)], (-1, 0, 0), .002, M.steel, .0014)
    with detail(): word('HAUL', .013, (-.1047, -.056, 0), (0, 0, 1), (0, 1, 0), M.dark, .0004); word('5 + R', .009, (-.1047, -.069, 0), (0, 0, 1), (0, 1, 0), M.dark, .0004)
    bake('haulFive', 2700)


@thing
def crawler():
    M = Mats(body=lambda: paint(name='ochre', color='#876a35', tex='concrete_wall_003', size=.12, contrast=.35, rough=.55, bump=.45, wear=.55, worn='#5b544b', worn_metal=.6, dirt=.7, rust=.22, scratch=.35), lug=lambda: castiron(name='lug', color='#4b453c', rust=.3)); y = -.026
    # the drum with three hoops, lids bolted on at both ends
    turn([(0, -.094), (.040, -.094), (.066, -.090), (.080, -.080), (.084, -.074), (.090, -.070), (.090, .064), (.084, .068), (.080, .074), (.066, .084), (0, .088)], (0, y, 0), (0, 0, 1), M.body, 32)
    for z in (.050, -.003, -.056): turn([(.088, z - .012), (.097, z - .010), (.099, z - .006), (.099, z + .006), (.097, z + .010), (.088, z + .012)], (0, y, 0), (0, 0, 1), M.body, 32)
    studs(.073, 10, -.084, -1, .0066, M.steel, .2, y); studs(.0725, 10, .078, 1, .0060, M.steel, .2, y)
    turn([(.045, .078), (.047, .100), (.056, .122), (.084, .130), (.0925, .134), (.0925, .152), (.090, .155), (.078, .155), (.068, .134), (.036, .116), (0, .116)], (0, 0, 0), (0, 0, 1), M.lug, 28)
    for i in range(6): a = i / 6 * TAU + .52; nut((.0845 * cos(a), .0845 * sin(a), .131), (0, 0, -1), .0062, M.steel, n=6); turn([(.005, .1552), (0, .1553)], (.0845 * cos(a), .0845 * sin(a), 0), (0, 0, 1), M.dark, 8)
    # stands on two cast saddles
    for z in (.0235, -.0295): plate([(-.090, -.122), (-.090, -.112), (-.078, -.106), (-.072, -.070), (.072, -.070), (.078, -.106), (.090, -.112), (.090, -.122), (.030, -.122), (.024, -.1165), (-.024, -.1165), (-.030, -.122)], .027, (0, 0, z), M.lug, 'z', .002)
    # tower of the stick on a pad that sits on the drum
    loft([rr(.108, .098, .014, .040, 0, -.018, 2), rr(.094, .086, .014, .066, 0, -.018, 2), rr(.090, .082, .012, .071, 0, -.018, 2)], M.body, (0, 1), 40)
    for x in (-.036, .036):
        for z in (.014, -.050): nut((x, .071, z), (0, 1, 0), .0062, M.steel, n=6)
    turret(M, M.lug, ((.034, 0), (.033, .008), (.028, .012), (.026, .028), (.029, .030), (.029, .036), (.024, .038)), pad=.001, tall=.024)
    turn([(.050, -.088), (.049, -.104), (.044, -.108), (.036, -.110), (.034, -.140), (.028, -.144), (0, -.144)][::-1], (0, 0, 0), (0, 0, 1), M.lug, 22); studs(.0425, 5, -.107, -1, .0048, M.steel, .3); shaft(M, .114, r=.0135); yoke(M, -.156, .037, 6)
    # oil cup, eye to look at the oil, name plate
    turn([(.008, -.01), (.008, .006), (.006, .008), (.006, .016), (.0125, .020), (.0125, .034), (.010, .038), (.003, .039), (0, .041)], (-.058, .045, .024), (-.35, 1, 0), M.brass, 12); turn([(.016, -.008), (.016, .004), (.0135, .006), (.011, .004), (0, .004)], (.0885, -.036, .0235), (1, 0, 0), M.brass, 16)
    with detail(): turn([(.0105, .0044), (0, .0048)], (.0885, -.036, .0235), (1, 0, 0), surface('oil', '#5a3a12', rough=.12, wear=0, dirt=.2, scratch=0, bump=0), 14)
    hexplug((.079, -.076, -.0295), (.84, -.54, 0), .0115, M.steel, M)
    plate([(-.021, -.012), (.021, -.012), (.021, .012), (-.021, .012)], .003, (-.0905, y, .0235), M.brass, 'x', .0008); plate([(-.021, -.012), (.021, -.012), (.021, .012), (-.021, .012)], .003, (-.0905, y, -.0295), M.brass, 'x', .0008)
    with detail(): [word(t, .0072, (-.0922, y + q, .0235), (0, 0, 1), (0, 1, 0), M.dark, .0004) for t, q in (('LOW', .0065), ('LOWER', -.0005), ('LOWEST', -.0075))]; word('III', .018, (-.0922, y, -.0295), (0, 0, 1), (0, 1, 0), M.dark, .0004, .0004)
    bake('crawler', 2700)


@thing
def direct():
    M = Mats(body=lambda: paint(name='teal', color='#4a716d', rough=.24, bump=.08, wear=.38, worn='#b9bab4', dirt=.4, dirt_size=.04, scratch=.45, blotch=.12))
    R = [(.0945, .152), (.0940, .130), (.0915, .105), (.0870, .075), (.0815, .040), (.0755, .005), (.0690, -.030), (.0615, -.062), (.0525, -.092), (.0425, -.116), (.0335, -.133), (.0290, -.142)]
    turn([(0, .106), (.040, .106), (.072, .124), (.087, .148), (.0885, .160), (.0965, .160), (.0990, .1575), (.0990, .1535), (.0965, .151), *R, (.027, -.146), (0, -.146)][::-1], (0, 0, 0), (0, 0, 1), M.body, 36, 50)
    turn([(.0800, .060), (.0880, .0595), (.0895, .057), (.0888, .046), (.0862, .0435), (.0790, .043)][::-1], (0, 0, 0), (0, 0, 1), M.bright, 36)                    # one gear, one ring
    turn([(.041, -.012), (.0355, -.004), (.031, .0), (.028, .004), (.0225, .012), (.0205, .022), (.0205, .030), (.018, .034), (0, .034)], (0, .071, -.018), (0, 1, 0), M.body, 26, 60); turn([(.0205, .024), (.0225, .025), (.0225, .031), (.0190, .034)], (0, .071, -.018), (0, 1, 0), M.bright, 24); turn([(.018, .033), (.016, .042), (.0105, .048), (.0075, .056), (0, .056)], (0, .071, -.018), (0, 1, 0), M.rubber, 14); pin((0, .123, -.018), (0, .146, -.018), .0062, M.bright, 10)
    shaft(M, .104, r=.0125); yoke(M, -.150, .031, 4, M.bright)
    turn([(.0155, -.007), (.0155, .003), (.013, .0055), (0, .0055)], (.0735, -.012, .000), (.98, 0, -.19), M.bright, 20)
    with detail(): bx(.0028, .003, .021, .0793, -.012, -.0012, M.dark, (0, -11, 0), .0004); word('1', .034, (-.0752, -.004, .000), (.19, 0, .98), (0, 1, 0), M.cream, .0014, .001)
    for i in range(4): a = i * PI / 2 + .785; c, s = cos(a), sin(a); turn([(.0125, .149), (.0135, .152), (.0135, .1585), (.012, .160), (0, .160)], (.0975 * c, .0975 * s, 0), (0, 0, 1), M.body, 12); nut((.0985 * c, .0985 * s, .150), (0, 0, -1), .0058, M.steel, n=6); turn([(.005, .1602), (0, .1604)], (.0985 * c, .0985 * s, 0), (0, 0, 1), M.dark, 8)
    bake('direct', 2200, sharp=36)


@thing
def belt_():
    M = Mats(cage=lambda: paint(name='cage', color='#7c3d30', rough=.45, wear=.6, worn='#6f6a62', dirt=.5, rust=.15), cone=lambda: castalu(name='cone', tex=None, color='#a9a69c', rough=.35, dirt=.4, wear=.3), plat=lambda: castalu(name='plat', color='#7e7b73', dirt=.7)); y, X = -.016, .047
    O = [(x, q) for x, q, _ in sec(.212, .160, .040, 0, 0, y, 3)]
    for z in (.078, -.094): plate(O, .010, (0, 0, z), M.plat, 'z', .0018)
    # two cones with five steps each, one the other way round; the belt lies on the third
    Rr = [.026 + i * .008 for i in range(5)]
    for s in (1, -1):
        P = [(0, .062)]
        for i in range(5): r = Rr[i if s > 0 else 4 - i]; z = .060 - i * .0275; P += [(r - .002, z), (r, z - .002), (r, z - .0245), (r - .002, z - .0265)]
        turn([*P, (0, -.0775)][::-1], (s * X, y, 0), (0, 0, 1), M.cone, 22, 30); pin((s * X, y, .077), (s * X, y, -.106), .0085, M.bright, 10); turn([(0, -.106), (.0125, -.106), (.016, -.103), (.018, -.097)], (s * X, y, 0), (0, 0, 1), M.lug if s > 9 else M.iron, 16); turn([(.017, .072), (.013, .064), (.0085, .063)], (s * X, y, 0), (0, 0, 1), M.iron, 14)
    r = Rr[2] + .0002; zc = -.0085; C = lambda q: [(X + q * cos(a), y + q * sin(a)) for a in [(-90 + i * 20) * PI / 180 for i in range(10)]] + [(-X + q * cos(a), y + q * sin(a)) for a in [(90 + i * 20) * PI / 180 for i in range(10)]]
    o, n_ = C(r + .0062), C(r); loft([[(a, b, z) for a, b in l] for l, z in ((n_, zc - .0095), (o, zc - .0095), (o, zc + .0095), (n_, zc + .0095))], M.belt, (0, 0), 30)
    # the cage: long bars and two hoops
    for i, (a, b) in enumerate([(.098, .036), (.106, y), (.098, -.068), (.052, -.0935), (0, -.0945), (.062, .0585)]):
        for s in ((1, -1) if a else (1,)): firm(pin((s * a, b, .080), (s * a, b, -.096), .0036, M.cage, 6))
    for z in (.036, -.052): pipe([(-.066, .0585, z), (-.098, .036, z), (-.1065, y, z), (-.098, -.068, z), (-.052, -.0945, z), (0, -.0955, z), (.052, -.0945, z), (.098, -.068, z), (.1065, y, z), (.098, .036, z), (.066, .0585, z)], .0034, M.cage, 6, 1)
    # a thin pressed bell on a ring of screws
    turn([(.060, .078), (.062, .090), (.072, .116), (.090, .142), (.0985, .1445), (.0995, .146), (.0995, .1545), (.092, .156), (.0885, .146), (.068, .114), (.056, .094), (0, .094)], (0, 0, 0), (0, 0, 1), M.cage, 32)
    for i in range(6): a = i / 6 * TAU + .52; nut((.0935 * cos(a), .0935 * sin(a), .1435), (0, 0, -1), .0046, M.steel, n=6); turn([(.0036, .1562), (0, .1563)], (.0935 * cos(a), .0935 * sin(a), 0), (0, 0, 1), M.dark, 6)
    for x, q in ((-.092, .044), (.092, .044), (-.092, -.076), (.092, -.076)): nut((x, q, -.099), (0, 0, -1), .0062, M.steel, n=6, stud=.005); nut((x, q, .083), (0, 0, 1), .0055, M.steel, n=6)
    # bridge for the stick, with the fork that pushes the belt
    bx(.080, .009, .186, 0, .0655, -.008, M.plat, r=.002); [nut((x, .070, z), (0, 1, 0), .005, M.steel, n=6) for x in (-.030, .030) for z in (.072, -.088)]
    turret(M, M.plat, ((.031, 0), (.030, .005), (.022, .010), (.0185, .024), (.0205, .027), (.0205, .034), (.017, .036)), pad=.001); firm(pin((.034, .054, .080), (.034, .054, -.096), .0042, M.bright, 6)); bx(.014, .016, .030, .034, .054, zc, M.brass, r=.002); [bx(.012, .034, .0035, .030, .036, zc + s * .0128, M.brass, r=.0008) for s in (1, -1)]
    turn([(.030, -.098), (.029, -.108), (.022, -.114), (.021, -.142), (0, -.142)][::-1], (0, 0, 0), (0, 0, 1), M.plat, 18); studs(.0255, 4, -.108, -1, .0036, M.steel, .785); shaft(M, .092, r=.0115); yoke(M, -.152, .029)
    with detail(): [word(str(i + 1), .013, (X + Rr[i] + .0002, y, .0477 - i * .0275), (0, 0, -1), (0, 1, 0), M.dark, .0005) for i in range(5) if i != 2]; word('KEEP FINGERS OUT', .0072, (0, .0702, .046), (1, 0, 0), (0, 0, -1), M.cream, .0004)
    bake('belt', 2800, sharp=36)


@thing
def twinClutch():
    M = Mats(body=lambda: castalu(name='shell', color='#9ca3a6', size=.2, contrast=.2, rough=.42, bump=.25, dirt=.45, wear=.3, worn='#cfd1d0'), plast=lambda: plastic(name='pl', color='#1f2022'), orange=lambda: plastic(name='or', color='#b5561d')); y = -.010; N = 36
    f = lambda z, g=0.: sup(.212 + g * 2, .118 + g * 2, z, y, 2.25, N, .20, .030); mouth_ = lambda r, z: sup(r * 2, r * 2, z, 0, 2, N)
    # one skin from the round bell into two drums side by side
    loft([mouth_(.045, .112), mouth_(.082, .124), mouth_(.0895, .160), mouth_(.0985, .160), mouth_(.101, .157), mouth_(.101, .147), mouth_(.098, .144), sup(.200, .176, .122, -.002, 2.05, N), sup(.206, .144, .098, -.006, 2.15, N, .10, .034), f(.078), f(-.058), f(-.066, -.007)], M.body, (1, 1), 55)
    for i in range(6): rib(f, .066 - i * .0225, .0042, .0075, M.body)
    for s in (1, -1): turn([(.050, -.060), (.050, -.082), (.046, -.090), (.036, -.0935), (.018, -.0935), (.016, -.090), (0, -.090)][::-1], (s * .0535, y, 0), (0, 0, 1), M.body, 24, 40); studs(.0435, 6, -.0905, -1, .0036, M.steel, .52, y, s * .0535)
    turn([(.036, -.070), (.035, -.108), (.031, -.114), (.028, -.138), (.025, -.142), (0, -.142)][::-1], (0, 0, 0), (0, 0, 1), M.body, 22)
    for i in range(8): a = i / 8 * TAU + .39; c, s = cos(a), sin(a); turn([(.0085, .146), (.0085, .1595), (0, .1595)], (.0995 * c, .0995 * s, 0), (0, 0, 1), M.body, 8); nut((.1005 * c, .1005 * s, .146), (0, 0, -1), .0046, M.steel, n=6)
    # deck of the stick
    loft([rr(.092, .110, .020, .030, 0, -.018, 3), rr(.078, .096, .018, .058, 0, -.018, 3), rr(.074, .092, .016, .069, 0, -.018, 3), rr(.071, .089, .015, .071, 0, -.018, 3)], M.body, (0, 1), 45); [nut((x, .071, z), (0, 1, 0), .004, M.steel, n=6) for x in (-.028, .028) for z in (.018, -.054)]
    turret(M, M.plast, ((.027, 0), (.026, .004), (.021, .008), (.019, .024), (.021, .026), (.021, .033), (.018, .035)), pad=.001, tall=.020)
    # black sump with cooling fins, the plug of the brain
    loft([rr(.150, .120, .016, -.056, 0, .008, 2), rr(.150, .120, .016, -.072, 0, .008, 2), rr(.132, .102, .012, -.096, 0, .008, 2)], M.pan, (0, 1), 40); [bx(.108, .008, .0045, 0, -.099, .046 - i * .0155, M.pan, r=.0008) for i in range(6)]; bx(.162, .004, .132, 0, -.064, .008, M.zinc, r=.001)
    turn([(.017, -.010), (.017, .004), (.0145, .006), (.0145, .014), (0, .014)], (-.103, .000, -.0245), (-1, 0, 0), M.plast, 14); turn([(.0162, .006), (.0162, .012), (.0145, .013)], (-.103, .000, -.0245), (-1, 0, 0), M.orange, 14); pipe([(-.114, .000, -.0245), (-.1165, .010, -.036), (-.106, .034, -.066), (-.072, .050, -.084), (-.046, .052, -.070)], .0052, M.rubber, 7, 3)
    shaft(M, .110, r=.0115); turn([(.022, .110), (.022, .130), (.020, .132), (.0165, .132)], (0, 0, 0), (0, 0, 1), M.steel, 16); yoke(M, -.151, .031, 6)
    hexplug((.1045, -.018, -.0245), (1, 0, 0), .0078, M.steel, M)
    with detail(): word('1 3 5', .010, (.0535, y, -.0937), (-1, 0, 0), (0, 1, 0), M.body, .0008); word('2 4 6', .010, (-.0535, y, -.0937), (-1, 0, 0), (0, 1, 0), M.body, .0008)
    bake('twinClutch', 2650, sharp=40)


run()
