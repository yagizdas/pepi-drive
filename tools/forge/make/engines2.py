import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _run = forge.run; forge.run = lambda: None                                 # engines1 lends its pieces, its own engines are not made
from engines1 import *; forge.run = _run; from forge import *; forge.MAKE.clear(); apply = forge.apply
# What is only painted on (`detail`) needs wear=0: such thin skins count as edges and would be worn through all over.
# Engines, the big ones and the electric ones. Points are in the game's axes, as in engines1. The four V engines share the bottom end (block, pan, flywheel) and the way a bank is measured; everything one sees is their own.

R2 = math.sqrt(.5); CY = -.170


class Bank:
    """one side of the V. h: along the cylinders, from the crank. o: across them, outwards and down. s: +1 | -1"""
    def __init__(b, s, dz=.0): b.s = s; b.dz = dz; b.U = Vector((s * R2, R2, 0)); b.O = Vector((s * R2, -R2, 0))
    def P(b, h, o, z): return (b.s * (h + o) * R2, CY + (h - o) * R2, z + b.dz)
    def dir(b, u, o, z=0): return tuple(b.U * u + b.O * o + Vector((0, 0, z)))
    def ring(b, w, d, r, h, co=0., cz=0., n=1): return [b.P(h, p, q) for p, _, q in rr(w, d, r, 0, co, cz, n)]
    def rod(b, sec, z0, z1, mat, caps=(1, 1), smooth=30): return loft([[b.P(h, o, z) for o, h in sec] for z in (z0, z1)], mat, caps, smooth)
    def word(b, s, size, h, o, z, mat, depth=.0012, bold=.0008): return word(s, size, b.P(h, o, z), (0, 0, -b.s), tuple(-b.O), mat, depth, bold)


BANKS = lambda dz=.010: (Bank(1, dz), Bank(-1, -dz))


def word(s, size, at, right, up, mat, depth=.0012, bold=.0008):
    r, u = G(*right).normalized(), G(*up).normalized(); n = r.cross(u); return text(s, size, G(*at), mat, rot=tuple(math.degrees(a) for a in Matrix((r, u, n)).transposed().to_euler()), depth=depth, bold=bold)


def screws(pts, d, r, mat, flat=.0025):
    """small heads that are only painted on"""
    with detail(): [turn([(r, 0), (r * .9, flat), (0, flat)], p, d, mat, 6, 25) for p in pts]


def bake(name, tris=4700, q=72): finish(name, tris=tris, tex=512, nor=288, mrt=208, sharp=50, cage=.0035, q=q)


def mouth(at, d, r, mat, dark, n=8, t=.0035, deep=.012):
    """the open end of a hose or a pipe: a rim and a dark hole"""
    turn([(r, 0), (r - t, 0), (r - t - .001, -deep)], at, d, mat, n, 40); turn([(r - t, -deep + .001), (0, -deep + .001)], at, d, dark, n)


def pulley(r, M, mat, face, n=14, holes=0, hub=.33, w=.010, z=0., nose=.012, tip=1):
    """pressed from sheet, open at the back: the thing it drives sits there"""
    turn([(r, z - w), (r - .012, z), (r, z + w), (r - .013, z + .0015), (r * hub * 1.2, z + .0015), (r * hub, z + nose), (0, z + nose)], (0, 0, 0), (0, 0, 1), mat, n, 38)
    with detail():
        for i in range(holes): a = (i + .5) / holes * TAU; turn([(r * .15, .001), (r * .125, .0002), (0, .0002)], (r * .62 * sin(a), r * .62 * cos(a), z + .0012), (0, 0, 1), M.dark, 14)
    if tip: nut((0, 0, z + nose), (0, 0, 1), r * .19, face, .008)


def plug(p, d, M):
    """only the cap of a plug shows. Returns where the lead leaves"""
    d = Vector(d).normalized(); keep(turn([(.0090, 0), (.0105, .024), (.0085, .050), (0, .052)], p, d, M.bake, 5)); return tuple(Vector(p) + d * .050)


def keep(*l): [firm(o) for o in l]; return l[0]


# ------------------------------------------------------------------ the bottom end
def block(M, Z, mat=None, plugs=3, bulge=.046, name='8V 5520'):
    B = mat or M.block; half = [(.129, -.206), (.129, -.194), (.110, -.186), (.112, -.160), (.138, -.152), (.2121, -.0779), (.0919, .0423), (.055, .012)]
    loft([[(x, y, z) for x, y in half + [(-x, y) for x, y in reversed(half)]] for z in (-.250, .236)], B, (1, 1), 30)
    for b in BANKS():
        for z in Z: loft([[b.P(h, .082 + .013 * cos(a), z + bulge * sin(a)) for a in (-1.45, -.75, 0, .75, 1.45)] for h in (.122, .206)], B, (1, 1), 50)
        for z in (-.236, -.12, 0, .12, .222): plate([(z - .005, -.192), (z + .005, -.192), (z + .005, -.150), (z - .005, -.150)], .024, (b.s * .114, 0, 0), B, 'x', 0)
        with detail(): [turn([(.0185, .0015), (.0175, .0015), (.015, -.001), (0, -.0005)], b.P(.165, .0935, (Z[i] + Z[i + 1]) / 2 - .004), tuple(b.O), M.brass, 24) for i in range(0, len(Z) - 1, 1 if len(Z) < 5 else 2)]
    with detail(): word(name, .020, (0, -.0955, .2365), (1, 0, 0), (0, 1, 0), B)


def pan(M, deep=-.290, fins=0):
    loft([rr(.268, .484, .02, y, 0, -.007) for y in (-.2065, -.2095)], M.cork, (0, 0))
    loft([rr(.266, .482, .02, -.2095, 0, -.007), rr(.266, .482, .02, -.214, 0, -.007), rr(.222, .452, .02, -.214, 0, -.007), rr(.212, .442, .02, -.236, 0, -.007), rr(.206, .262, .02, -.250, 0, -.088), rr(.190, .206, .02, deep + .006, 0, -.128), rr(.176, .192, .02, deep, 0, -.128)], M.pan, (0, 1), 35)
    for s in (-1, 1): screws([(s * .1225, -.214, -.205 + i * .099) for i in range(5)], (0, -1, 0), .0062, M.steel)
    nut((-.0975, -.270, -.128), (-1, -.10, 0), .0095, M.brass, .009)
    for i in range(fins): z = -.205 + i * .150 / max(1, fins - 1); plate([(-.100, -.240), (.100, -.240), (.094, deep - .003), (-.094, deep - .003)], .005, (0, 0, z), M.pan, 'z', 0)


def rear(M, B=None):
    """bell flange, flywheel, clutch"""
    B = B or M.block; plate(arc(0, -.150, .136, -24, 204, 12), .012, (0, 0, -.256), B, 'z', .0015); [nut((.125 * cos(math.radians(a)), -.150 + .125 * sin(math.radians(a)), -.250), (0, 0, 1), .0070, M.steel, .007) for a in (-8, 35, 65, 115, 145, 188)]
    turn([(.1165, -.262), (.1165, -.276), (.1095, -.278), (.1095, -.291), (.087, -.294), (.084, -.307), (.052, -.311), (.031, -.302), (0, -.302)], (0, CY, 0), (0, 0, 1), M.iron, 18, 30)
    with detail():
        for i in range(76): a = i / 76 * TAU; bx(.0045, .0030, .0100, .1172 * cos(a), CY + .1172 * sin(a), -.269, M.steel, (0, 0, math.degrees(a) + 90), 0)
        for i in range(14): a = i / 14 * TAU; bx(.0022, .028, .0016, .045 * cos(a), CY + .045 * sin(a), -.3095, M.dark, (0, 0, math.degrees(a) + 90), 0)
        for i in range(6): a = i / 6 * TAU + .3; turn([(.0065, 0), (.006, .003), (0, .003)], (.086 * cos(a), CY + .086 * sin(a), -.303), (0, 0, -1), M.steel, 6, 25)


def starter(M, s=-1):
    x = s * .152; turn([(.026, -.240), (.034, -.210), (.036, -.206), (.036, -.112), (.032, -.105), (0, -.104)], (x, -.196, 0), (0, 0, 1), M.black, 11, 35); turn([(.017, -.212), (.017, -.138), (.014, -.134), (0, -.134)], (x + s * .030, -.152, 0), (0, 0, 1), M.zinc, 9); nut((x + s * .030, -.152, -.134), (0, 0, 1), .005, M.copper, .012)
    pipe([(x + s * .030, -.152, -.126), (x + s * .034, -.160, -.110), (x + s * .028, -.176, -.110), (x + s * .016, -.182, -.116)], .0045, M.copper, 5, 1)
    with detail(): turn([(.0368, -.130), (.0372, -.128), (.0372, -.118), (.0368, -.116)], (x, -.196, 0), (0, 0, 1), M.zinc, 28)


def mounts(M, z=.045):
    for s in (-1, 1):
        bx(.008, .044, .070, s * .124, -.176, z, M.black, r=0); bx(.050, .007, .062, s * .150, -.156, z, M.black, r=0); turn([(.022, 0), (.0245, .013), (.022, .026), (0, .026)], (s * .154, -.1595, z), (0, -1, 0), M.rubber, 9); pin((s * .154, -.184, z), (s * .154, -.202, z), .0045, M.steel, 6); nut((s * .154, -.1525, z), (0, 1, 0), .0075, M.steel, .007)


def oilfilter(M, at=(.128, -.186, .150), d=(.90, -.43, 0), body=None):
    F = Vector(d).normalized(); turn([(.032, -.010), (.032, .010), (.027, .012)], at, F, M.alu, 12); keep(turn([(.034, .013), (.037, .016), (.037, .084), (.030, .093), (0, .094)], at, F, body or M.white, 14))
    with detail(): turn([(.0373, .034), (.0376, .035), (.0376, .062), (.0373, .063)], at, F, M.lid, 32)


def dipstick(M, s=-1):
    x = lambda v: s * v; pipe([(x(.128), -.186, .190), (x(.176), -.130, .236), (x(.232), -.040, .254), (x(.240), .050, .252), (x(.238), .098, .250)],   .0048, M.zinc, 4, 1, None, (0, 0)); pin((x(.238), .096, .250), (x(.238), .107, .250), .0075, M.red, 7); pipe([(x(.238), .107, .250), (x(.224), .121, .250), (x(.238), .137, .250), (x(.252), .121, .250), (x(.238), .107, .250)], .0026, M.bright, 4, 1, None, (0, 0))


def neck(M, foot, z, top=.272, x=.187, mat=None, r=.0165):
    """the oil goes in here: the car's own cap sits right above"""
    fx, fy = foot; pipe([(fx, fy, z), (fx - .002, fy + .026, z), (x + .003, top - .050, z), (x, top - .010, z)], r, mat or M.zinc, 9, 1, [1.25, 1, 1, 1], (0, 0)); keep(turn([(r, -.012), (r + .0045, -.010), (r + .0045, 0), (r - .001, 0), (r - .002, -.012)], (x, top, z), (0, 1, 0), mat or M.zinc, 10, 35)); turn([(r - .002, -.011), (0, -.011)], (x, top, z), (0, 1, 0), M.dark, 10)


# ------------------------------------------------------------------ belts and what they turn
def frontcover(M, mat, bolts=True):
    out = arc(0, CY, .092, 206, 334, 6) + [(.090, -.120), (.078, -.030), (.052, .036), (-.052, .036), (-.078, -.030), (-.090, -.120)]; plate(out, .024, (0, 0, .247), mat, 'z', .004); turn([(.040, .257), (.034, .268), (.028, .270)], (0, CY, 0), (0, 0, 1), mat, 14)
    if bolts: screws([(x, y, .259) for x, y in ((.080, -.120), (-.080, -.120), (.070, -.035), (-.070, -.035), (.078, -.210), (-.078, -.210), (.034, -.249), (-.034, -.249))], (0, 0, 1), .0060, M.steel)


def waterpump(M, mat):
    """sits behind the fan: a round casting with two arms"""
    turn([(.050, .250), (.050, .268), (.038, .280), (.030, .300), (.019, .304), (.013, .316)], (0, .050, 0), (0, 0, 1), mat, 14); [pipe([(s * .020, .045, .268), (s * .058, .030, .266), (s * .078, -.004, .256)], .0195, mat, 8, 1, [1.2, 1, 1], (0, 1)) for s in (-1, 1)]
    screws([(.045 * cos(math.radians(a)), .05 + .045 * sin(math.radians(a)), .268) for a in (45, 135, 225, 315)], (0, 0, 1), .0052, M.steel)
    P = [(-.052, .020, .274), (-.074, -.030, .284), (-.072, -.080, .287), (-.060, -.112, .289)]; pipe(P, .0185, M.hose, 9, 1, None, (1, 0)); mouth(P[-1], (.3, -1, .05), .0185, M.hose, M.dark, 9); clip((-.069, -.016, .282), (-.35, -.9, .12), .0185, M, side=(-1, 0, .4))


def alternator(M, x=.150, y=.020, r=.050, dz=0.):
    keep(turn([(.024, .238), (.043, .241), (r, .252), (r, .296), (.043, .306), (.018, .309), (.015, .318)], (x, y, dz), (0, 0, 1), M.alu, 13, 30))
    with detail():
        turn([(r + .0010, .2635), (r + .0010, .2815)], (x, y, dz), (0, 0, 1), M.copper, 28)
        for i in range(9): a = i / 9 * TAU; bx(.009, .018, .002, x + .031 * cos(a), y + .031 * sin(a), dz + .3083, M.dark, (0, 0, math.degrees(a) + 90), 0)
        for i in range(14): a = i / 14 * TAU; bx(.0012, .004, .022, x + (r + .001) * cos(a), y + (r + .001) * sin(a), dz + .2725, M.dull, (0, 0, math.degrees(a) + 90), 0)


def arm(M, a, b, z, mat, t=.007, w=.0105, r=.0070):
    plate(oval(*a, *b, w, 2), t, (0, 0, z), mat, 'z', 0); [nut((*p, z + t / 2), (0, 0, 1), r, M.steel, .007) for p in (a, b)]


def steerpump(M, x=-.150, y=0., dz=0.):
    """a round can with its own filler, the belt drives it"""
    keep(turn([(0, .240), (.040, .241), (.045, .248), (.045, .290), (.038, .300), (.016, .302), (.013, .318)], (x, y, dz), (0, 0, 1), M.black, 11, 35)); pin((x, y + .036, .266), (x - .006, y + .066, .266), .014, M.black, 9); keep(turn([(.019, 0), (.019, .011), (.016, .014), (0, .014)], (x - .006, y + .064, .266), (-.1, 1, 0), M.bake, 8))
    pipe([(x - .040, y - .010, .262), (x - .062, y - .040, .262), (x - .050, y - .100, .256), (x - .004, y - .160, .230)], .0062, M.hose, 4, 2, None, (0, 0))


def blades(M, n, R, mat, z=.030, rivets=1, w=1., boss=.034, first=.024, tw=1.):
    turn([(boss, z - .012), (boss, z - .004), (.014, z - .004)], (0, 0, 0), (0, 0, 1), mat, 10)
    for i in range(n):
        a = i / n * TAU; q = lambda r, t, zz: (sin(a) * r + cos(a) * t, cos(a) * r - sin(a) * t, zz); sec = lambda r, w_, k, zz: [q(r, -w_, zz + w_ * k * tw + .001), q(r, 0, zz - .005), q(r, w_, zz - w_ * k * tw + .001), q(r, w_, zz - w_ * k * tw - .001), q(r, 0, zz - .007), q(r, -w_, zz + w_ * k * tw - .001)]
        loft([sec(first, .011 * w, .1, z), sec(R * .5, .021 * w, .40, z), sec(R, .032 * w, .42, z)], mat, (1, 1), 50)


def damper(M): turn([(.062, -.052), (.066, -.050), (.066, -.022), (.040, -.018), (.040, -.006)], (0, 0, 0), (0, 0, 1), M.iron, 14, 35)


# ------------------------------------------------------------------ things on top
def fourbarrel(M, y, z=0., k=1.):
    """a carburettor with four throats. y: its foot"""
    g = M.gold; bx(.118 * k, .008, .118, 0, y + .004, z, M.dull, r=0); bx(.112 * k, .020, .108, 0, y + .018, z, g, r=.002)
    for s in (-1, 1): loft([[(a, y + b, z + s * c) for a, b in ((-.046, .012), (.046, .012), (.050, .020), (.050, .044), (.044, .050), (-.044, .050), (-.050, .044), (-.050, .020))] for c in (.040, .076)], g, (0, 1), 30); screws([(a, y + b, z + s * .076) for a in (-.040, .040) for b in (.020, .042)], (0, 0, s), .0045, M.brass); nut((0, y + .022, z + s * .076), (0, 0, s), .0062, M.brass, .005)
    loft([rr(.100 * k, .092, .020, y + .026, 0, z), rr(.096 * k, .088, .020, y + .050, 0, z), rr(.104 * k, .096, .022, y + .054, 0, z), rr(.104 * k, .096, .022, y + .060, 0, z)], g, (0, 1), 30)
    with detail():
        for a in (-.024, .024):
            for c in (-.022, .022): turn([(.0195, .0012), (.0180, .0012), (.0178, .0004), (0, .0004)], (a * k, y + .060, z + c), (0, 1, 0), M.dark, 20); bx(.034, .0012, .003, a * k, y + .0612, z + c, M.brass, r=0)
    pin((-.062 * k, y + .012, z - .022), (.066 * k, y + .012, z - .022), .0032, M.steel, 5); plate(oval(z - .034, y + .010, z - .004, y + .032, .0065, 2), .003, (.064 * k, 0, 0), M.zinc, 'x', 0); pin((.067 * k, y + .031, z - .004), (.060 * k, y + .016, z - .150), .0024, M.steel, 5)
    pin((-.054 * k, y + .032, z + .004), (-.074 * k, y + .032, z + .004), .014, M.bake, 9)                                                                        # choke
    pin((0, y + .058, z), (0, y + .076, z), .0032, M.steel, 5)


def cap8(M, at, n, D=(0, 1, 0), r=.034, body=None, foot=.055, turnby=.2):
    """distributor. Returns where the leads leave, the middle one last"""
    D = Vector(D).normalized(); at = Vector(at); p = lambda h: tuple(at + D * h); u = Vector((1, 0, 0)); u = (u - D * u.dot(D)).normalized(); w = D.cross(u); tow = []
    turn([(.017, 0), (.017, foot - .012), (r * .92, foot), (r * .94, foot + .018)], at, D, M.alu, 10); keep(turn([(r, foot + .018), (r * 1.03, foot + .022), (r * .98, foot + .040), (r * .76, foot + .048), (0, foot + .048)], at, D, body or M.bake, 11))
    turn([(.014, 0), (.017, .004), (.017, .012), (.013, .018), (0, .018)], at + D * (foot + .008) + w * r * .8, tuple(w), M.zinc, 8)
    for i in range(n + 1): a = i / n * TAU + turnby; q = at + D * (foot + .042) + (u * cos(a) + w * sin(a)) * (r * .72 if i < n else 0); turn([(.0060, 0), (.0052, .015), (0, .015)], q, D, M.bake, 5); tow.append(q + D * .012)
    return tow


def leads(M, b, ends, tow, top, rise=.03, red=True, r=.0035, out=.094, start=-.200):
    """from the distributor over the lid of a bank, down to each plug. top: height of the lid"""
    n = len(ends); free = sorted(tow, key=lambda q: -b.s * q[0])[-n:]; free.sort(key=lambda q: q[2])
    for i, (e, q) in enumerate(zip(ends, free)):
        z = e[2] - b.dz; k = lambda a, c, t: a + (c - a) * t; h = top + .006
        pipe([tuple(q), (q[0] + b.s * .020, q[1] + rise, q[2] + .002), b.P(h + .004, -.050, k(start, z, .16) + i * .006), b.P(h, -.012 + i * .004, k(start, z, .72)), b.P(h - .006, .046, z - .003), b.P(top - .032, out - .010, z), tuple(e)], r, M.red if red else M.rubber, 3, 1, None, (0, 0))


# ------------------------------------------------------------------ Basso: an old lorry V8, an enamel soup plate for a hat
def ironheads(M, Z, mat, plugs=True, dz=.052, gap=0.):
    """heads with their gaskets, plugs between the ports. Returns {side: ends of the plugs}"""
    out = {}
    for b in BANKS():
        b.rod([(-.0865, .2135), (.0865, .2135), (.0865, .2185), (-.0865, .2185)], -.242, .230, M.gasket); b.rod([(-.084, .218), (.080, .218), (.080, .264), (.066, .300), (-.070, .300), (-.084, .286)], -.240, .228, mat)
        for z in (.2285, -.2405): sg = 1 if z > 0 else -1; screws([b.P(.258, o, z) for o in (-.066, .062)], (0, 0, sg), .0075, M.steel, .003); 
        with detail(): [turn([(.021, .0015), (.0198, .0015), (.017, -.001), (0, -.0005)], b.P(.258, 0, z), (0, 0, 1 if z > 0 else -1), M.brass, 24) for z in (.2285, -.2405)]
        if plugs: out[b.s] = [plug(b.P(.279, .072, z + dz), b.dir(.52, .85), M) for z in Z]
    return out


def castexhaust(M, Z, wide=.024):
    """a cast log on each side"""
    for b in BANKS():
        s = b.s
        for z in Z: b.rod([(.079, .220), (.088, .220), (.088, .262), (.079, .262)], z - wide, z + wide, M.hot, (1, 1)); R_ = pipe([b.P(.241, .084, z), b.P(.240, .116, z), (s * .306, -.092, z * .90)], .0185, M.hot, 6, 1, [1, 1.02, 1.1], (0, 0)); firm(*([R_] if len(Z) < 5 else []))
        zs = [Z[-1] * .90 + .030, Z[-1] * .5, 0, Z[0] * .6, Z[0] * .90 - .012]; pipe([(s * (.312 + .004 * (i % 2)), -.104 - .003 * i, z) for i, z in enumerate(zs)] + [(s * .316, -.136, Z[0] * .9 - .046), (s * .312, -.176, Z[0] * .9 - .058)], .0265, M.hot, 9, 1, [.82, 1, 1, 1.02, 1.05, 1, 1], (1, 0))
        zf = Z[0] * .9 - .058; plate(oval(s * .312 - .030, zf, s * .312 + .030, zf, .016, 2), .009, (0, -.180, 0), M.hot, 'y', 0); plate(oval(s * .312 - .030, zf, s * .312 + .030, zf, .016, 2), .009, (0, -.191, 0), M.iron, 'y', 0); [nut((s * .312 + q, -.1755, zf), (0, 1, 0), .0068, M.brass, .008) for q in (-.032, .032)]
        pipe([(s * .312, -.194, zf), (s * .308, -.222, zf - .010), (s * .300, -.244, zf - .040)], .0225, M.hot, 9, 1, None, (0, 0)); mouth((s * .300, -.244, zf - .040), (-.1 * s, -.55, -.9), .0225, M.hot, M.dark, 9, .003)


def intake(M, Z, mat, top=.112):
    """fills the valley: a plenum with an arm to every port"""
    v = [(0, .006), (.052, .010), (.096, .0475), (.138, .0885), (.124, .098), (.084, .064), (0, .058)]; loft([[(x, y, z) for x, y in v + [(-x, y) for x, y in reversed(v[1:-1])]] for z in (-.226, .218)], mat, (1, 1), 30)
    loft([rr(.150, .250, .03, .050), rr(.132, .228, .03, .090), rr(.124, .150, .02, top - .012), rr(.124, .130, .012, top)], mat, (0, 1), 35)
    for s in (-1, 1):
        for i, z in enumerate(Z): pipe([(s * .046, .086, z * .50), (s * .086, .098, z * .82), (s * .130, .086, z + s * .010)], .0205, mat, 8, 1, [1.05, 1, .95], (0, 0), .82, (0, 1, 0))
        screws([(s * .1165, .0915, (a + c) / 2) for a, c in zip(Z, Z[1:])], (-s * .62, .78, 0), .0065, M.steel, .003)


def toHose(M, mat, z0=.196, y0=.060, x0=0.):
    """thermostat housing and the hose up to the radiator"""
    turn([(.030, 0), (.030, .034), (.034, .035), (.034, .042), (.026, .046), (.023, .058)], (x0, y0 - .010, z0), (0, 1, 0), mat, 12); [nut((x0 + s * .029, y0 + .032, z0), (0, 1, 0), .0055, M.steel, .006) for s in (-1, 1)]
    P = [(x0 + .002, y0 + .044, z0), (x0 + .008, y0 + .068, z0 + .010), (x0 + .022, y0 + .084, z0 + .036)]; pipe(P, .0205, mat, 8, 1, [1.05, 1, .85], (1, 0)); Q = [(x0 + .016, y0 + .079, z0 + .024), (x0 + .036, y0 + .096, z0 + .058), (x0 + .062, y0 + .118, z0 + .088), (x0 + .078, y0 + .134, z0 + .106)]; pipe(Q, .0215, M.hose, 9, 1, None, (1, 0)); mouth(Q[-1], (.5, .45, .7), .0215, M.hose, M.dark, 9); clip((x0 + .026, y0 + .088, z0 + .042), (.5, .45, .75), .0215, M, side=(-.6, 1, 0))


FAN = lambda: paint(name='fan', color='#24262a', wear=0, dirt=.5, rust=0, blotch=.4)                 # thin sheet: no worn edges, they would cover it
RED = lambda: rubber(name='lead', color='#b02a1c', dust=.05, dirt=.2, wear=0)


@thing
def engineBasso():
    ink = lambda: paint(name='rim', color='#22405c', wear=0, dirt=.3, rust=0)
    M = Mats(block=lambda: paint(name='block', color='#4c6679', tex='concrete_wall_003', size=.10, contrast=.4, rough=.55, bump=.5, wear=.5, worn='#6d6862', worn_metal=.6, dirt=.75, dirt_color='#17120e', rust=.16, scratch=.25),
             lid=lambda: paint(name='lid', color='#cf9a26', rough=.42, wear=.55, worn='#b9b5aa', dirt=.5, scratch=.4, bump=.25, blotch=.35), enamel=lambda: china(name='enamel', color='#d9d1bd', rough=.24, wear=.35, worn='#3a2d25', dirt=.35, scratch=.3), rim=ink, pleat=lambda: paper(name='pleat', color='#b98445', dirt=.45, wear=0, blotch=.15), fan=FAN, red=RED)
    Z = [-.178, -.062, .054, .170]; block(M, Z); pan(M); rear(M); starter(M); mounts(M); oilfilter(M); dipstick(M); ends = ironheads(M, Z, M.dull, dz=.048); castexhaust(M, Z)
    for b in BANKS():                                                                    # cast lids: the name between two rows of ribs
        c = -.003; loft([b.ring(.136, .460, .014, .300, c, -.006), b.ring(.136, .460, .014, .306, c, -.006), b.ring(.120, .444, .014, .3065, c, -.006), b.ring(.112, .436, .014, .348, c, -.006), b.ring(.096, .420, .012, .362, c, -.006)], M.lid, (0, 1), 30)
        for o in (-.032, -.011, .010, .031):
            for z0, z1 in ((-.150, -.076), (.064, .138)): loft([[b.P(h, c + o + a * w, z) for a, z in ((-1, z0 + e), (1, z0 + e), (1, z1 - e), (-1, z1 - e))] for w, h, e in ((.0045, .360, 0), (.0032, .371, .005))], M.lid, (0, 1), 20)
        loft([b.ring(.066, .118, .006, .360, c, -.006), b.ring(.062, .114, .005, .3665, c, -.006)], M.lid, (0, 1), 20); b.word('BASSO', .030, .3665, c, -.006, M.bright)
        for z in (-.186, .174): turn([(.016, .358), (.0145, .368), (0, .368)], b.P(0, c, z), tuple(b.U), M.lid, 10); nut(b.P(.367, c, z), tuple(b.U), .0088, M.steel, .010)
        screws([b.P(.3055, c + q * .062, z) for q in (-1, 1) for z in (-.200, -.060, .060, .190)], tuple(b.U), .0062, M.steel)
    b = Bank(1, .010); neck(M, b.P(.340, -.046, 0)[:2], -.040)
    intake(M, Z, M.alu); toHose(M, M.alu); fourbarrel(M, .112, .012)
    tow = cap8(M, (0, .052, -.196), 8, foot=.050); [leads(M, b, ends[b.s], tow[:8], .372) for b in BANKS()]
    keep(turn([(.024, 0), (.026, .004), (.026, .070), (.022, .074), (.010, .076), (.009, .090), (0, .090)], (-.082, .100, -.150), (0, .25, 1), M.black, 11)); pipe([tuple(tow[8]), (-.012, .196, -.176), (-.052, .172, -.100), (-.082, .142, -.044), (-.082, .124, -.060)], .0036, M.red, 4, 2, None, (0, 0))      # coil
    # fuel: pump on the right, a line up the front to the carburettor
    fp = (.150, -.172, .200); turn([(.015, -.022), (.027, -.008), (.0285, -.006), (.0285, .004), (.022, .012), (.016, .024), (0, .026)], fp, (.3, .9, 0), M.alu, 10); pipe([(.160, -.150, .204), (.206, -.110, .244), (.212, -.030, .246), (.128, .090, .240), (.070, .142, .160), (.036, .140, .094)], .0034, M.copper, 4, 1, None, (0, 0))
    # front
    frontcover(M, M.block); waterpump(M, M.block); alternator(M); steerpump(M); arm(M, (.150, .076), (.060, .066), .262, M.zinc); arm(M, (-.150, -.052), (-.070, -.060), .264, M.black)
    z = .325; spin('crank', (0, CY, z), lambda: (damper(M), pulley(.085, M, M.drum, M.steel, 17, 5, .34, .010, nose=.016)))
    spin('fan', (0, .050, z), lambda: (pulley(.060, M, M.drum, M.steel, 13, 0, .5, .010, nose=.014), blades(M, 6, .148, M.fan, .032)))
    for n, x, y in (('idlerA', .150, .020), ('idlerB', -.150, 0)): spin(n, (x, y, z), lambda: pulley(.045, M, M.zinc, M.steel, 11, 3, .42, .010, nose=.008))
    belt([(0, CY, .085), (.150, .020, .045), (0, .050, .060), (-.150, 0, .045)], z, M, .0075, .009)
    with part('hat', 'off', hinge=G(0, 0, 0)):                                           # soup plate, paper, soup plate
        c = (0, 0, .012); turn([(.052, .178), (.146, .181), (.161, .188), (.162, .197), (.146, .197)], c, (0, 1, 0), M.enamel, 20, 30); turn([(.147, .196), (.147, .243)], c, (0, 1, 0), M.pleat, 20)
        turn([(.146, .241), (.1645, .241), (.1645, .249), (.150, .259), (.118, .263), (.108, .2585), (0, .2575)], c, (0, 1, 0), M.enamel, 20, 32); pin((0, .260, .012), (0, .276, .012), .0036, M.steel, 6)
        for s in (-1, 1): plate([(0, .001), (s * .016, .003), (s * .021, .015), (s * .013, .017), (s * .006, .009), (0, .009)][::s], .004, (0, .263, .012), M.bright, 'z', 0)
        with detail():
            for i in range(110): a = i / 110 * TAU; bx(.0030, .045, .0036, .1475 * cos(a), .2195, .012 + .1475 * sin(a), M.pleat, (0, 45 - math.degrees(a), 0), 0)
            turn([(.1642, .2405), (.1652, .2415), (.1652, .2495), (.1630, .2515)], c, (0, 1, 0), M.rim, 48); turn([(.1615, .1885), (.1628, .1895), (.1628, .1970), (.1605, .1985)], c, (0, 1, 0), M.rim, 48)
            word('BASSO', .034, (0, .2580, .076), (1, 0, 0), (0, 0, -1), M.rim, .0014, .0012); word('EIGHT', .015, (0, .2580, .046), (1, 0, 0), (0, 0, -1), M.rim, .0014, .0005)
    bake('engineBasso', tris=4800)


# ------------------------------------------------------------------ the other three of the V
def headers(M, Z, mat, r=.0155, end=(.306, -.216, -.262), low=0.):
    """bent steel tubes, all into one on each side"""
    for b in BANKS():
        s = b.s; m = len(Z)
        for i, z in enumerate(Z):
            b.rod([(.079, .222), (.086, .222), (.086, .260), (.079, .260)], z - .023, z + .023, mat); screws([b.P(.241, .086, z + q) for q in (-.019, .019)], tuple(b.O), .0055, M.steel); e = i / max(1, m - 1); q = (-.010 + .020 * (i % 2)); out = .312 + .014 * (i % 2)
            keep(pipe([b.P(.241, .080, z), b.P(.243, .118, z), (s * (out + .004), -.100 - low, z - .030), (s * (.310 + q), -.150 + q, -.150)], r, mat, 7, 1, None, (0, 0)))
        pipe([(s * .312, -.146, -.120), (s * .312, -.158, -.165), (s * .310, -.184, -.215), (s * end[0], end[1], end[2])], .0275, mat, 9, 1, [1.12, 1.08, .92, .92], (1, 0)); mouth((s * end[0], end[1], end[2]), (0, -.6, -.8), .0255, mat, M.dark, 9, .003)


def compressor(M, x=-.150, y=0.):
    """of the air conditioning: a cast can with a magnetic clutch"""
    keep(turn([(0, .236), (.041, .238), (.046, .246), (.046, .284), (.040, .288), (.040, .304), (.030, .308), (.015, .318)], (x, y, 0), (0, 0, 1), M.alu, 11, 30)); bx(.040, .020, .032, x, y + .050, .262, M.alu, r=0)
    for q in (-1, 1): pipe([(x + q * .010, y + .056, .262), (x + q * .012 - .006, y + .088, .262), (x + q * .012 - .040, y + .112, .250)], .0062, M.hose, 6, 2, None, (0, 1))


def front(M, cover, pump, alt=True, second=steerpump, dz=0., z=.325, face=None, fan=None, zinc=None, crank=None, hose=True):
    """timing cover, pump, belt and all it drives"""
    zinc = zinc or M.zinc; face = face or M.steel; frontcover(M, cover); waterpump(M, pump); alternator(M, dz=dz); second(M) if not dz else second(M, dz=dz); arm(M, (.150, .076), (.060, .066), .262, zinc); arm(M, (-.150, -.052), (-.070, -.060), .264, M.black); g = z + dz - .325
    spin('crank', (0, CY, .325), lambda: (damper(M), pulley(.085, M, M.drum, face, 17, 5, .34, .010, g, .016), crank and crank())); spin('fan', (0, .050, .325), lambda: (pulley(.060, M, M.drum, face, 13, 0, .5, .010, g, .012), fan and fan()))
    for n, x, y in (('idlerA', .150, .020), ('idlerB', -.150, 0)): spin(n, (x, y, .325), lambda: pulley(.045, M, zinc, face, 11, 3, .42, .010, g, .008))
    belt([(0, CY, .085), (.150, .020, .045), (0, .050, .060), (-.150, 0, .045)], z + dz, M, .0075, .009)


@thing
def engineSix():
    grey = lambda **k: castalu(**{**dict(color='#8f9496', dirt=.55, wear=.35, contrast=.25), **k}); tube = lambda: steel(name='tube', color='#7d6a58', dirt=.5, rust=.25, rough=.45, metal=.8)
    M = Mats(block=grey, cover=lambda: plastic(name='cover', color='#1a1c1f', rough=.34, wear=.2, dirt=.3, dust=.05, scratch=.3, blotch=.05), lidp=lambda: plastic(name='lidp', color='#2b2f32', rough=.55, dirt=.5), fan=lambda: plastic(name='fanp', color='#1b1c1e', wear=0, dirt=.35), tube=tube, red=lambda: plastic(name='yell', color='#d0a21e', wear=.1), silver=lambda: steel(name='silver', color='#b3b8b9', dirt=.2, wear=.1), lid=lambda: plastic(name='stripe', color='#2f6a8c'), white=lambda: paint(name='filt', color='#26292c', wear=.2, dirt=.5))
    Z = [-.150, .002, .154]; block(M, Z, plugs=2, bulge=.058, name='V6 3400'); pan(M, fins=5); rear(M); starter(M); mounts(M); oilfilter(M); dipstick(M); headers(M, Z, M.tube)
    for b in BANKS():
        s = b.s; b.rod([(-.084, .2145), (.082, .2145), (.082, .252), (.064, .292), (-.070, .292), (-.084, .280)], -.240, .228, M.alu); c = -.004
        loft([b.ring(.136, .458, .016, .292, c, -.006), b.ring(.136, .458, .016, .299, c, -.006), b.ring(.122, .444, .016, .300, c, -.006), b.ring(.114, .436, .018, .330, c, -.006), b.ring(.094, .416, .016, .340, c, -.006)], M.lidp, (0, 1), 32); screws([b.P(.299, c + q * .063, z) for q in (-1, 1) for z in (-.215, -.105, .005, .105, .200)], tuple(b.U), .0058, M.steel)
        for z in Z:                                                                      # a coil on every plug
            loft([b.ring(.040, .052, .008, h, .016, z) for h in (.336, .352)] + [b.ring(.030, .042, .006, .358, .016, z)], M.bake, (0, 1), 32); q = b.P(.349, .038, z); keep(loft([[b.P(h, .034, z + d) for h, d in ((.341, -.010), (.341, .010), (.355, .010), (.355, -.010))], [b.P(h, .056, z + d) for h, d in ((.341, -.008), (.341, .008), (.353, .008), (.353, -.008))]], M.dull, (0, 1), 30)); nut(b.P(.351, .010, z + .034), tuple(b.U), .0062, M.steel, .005)
        pipe([b.P(.346, .060, .200), b.P(.344, .064, .05), b.P(.346, .060, -.10), b.P(.350, .040, -.215), (s * .150, .130, -.245)], .0072, M.hose, 6, 1, None, (1, 0))
    v = [(0, .006), (.052, .010), (.096, .0475), (.138, .0885), (.124, .100), (.084, .080), (0, .080)]; loft([[(x, y, z) for x, y in v + [(-x, y) for x, y in reversed(v[1:-1])]] for z in (-.226, .214)], M.alu, (1, 1), 30); loft([rr(.236, .400, .05, y, 0, -.006) for y in (.078, .168)], M.lidp, (0, 0))
    for s in (-1, 1): [pipe([(s * .104, .140, z), (s * .132, .122, z), (s * .134, .092, z)], .021, M.lidp, 7, 1, None, (0, 0)) for z in Z]
    cv = lambda w, d, y, r=.034: rr(w, d, r, y, 0, -.004, 2); bow = lambda l, k: [(x, y - k * (x / .18) ** 2 - k * .7 * (z / .23) ** 2, z) for x, y, z in l]
    loft([cv(.360, .456, .152), cv(.372, .468, .156), cv(.372, .468, .176), cv(.362, .458, .179), cv(.352, .448, .212)] + [bow(cv(.330, .426, .2275), .003), bow(cv(.236, .336, .2355, .03), .002), bow(cv(.226, .326, .2325, .028), .002), bow(cv(.110, .210, .2345, .02), .0005)], M.cover, (0, 1), 32)
    with detail():
        for s in (-1, 1): loft([[(s * .092 + a, .2338 + (.0015 if up else -.006), z) for z in (-.190, -.10, .0, .10, .175)] + [(s * .092 - a, .2338 + (.0015 if up else -.006), z) for z in (.175, .10, 0, -.10, -.190)] for a, up in ((.0065, 0), (.0055, 1))], M.silver)
        turn([(.0095, .0035), (.008, .0035), (.007, .001), (0, .001)], (.142, .2215, .17), (.2, 1, .1), M.dark, 18); [turn([(.0095, .0035), (.008, .0035), (.007, .001), (0, .001)], (x, .2215, z), (0, 1, 0), M.dark, 18) for x, z in ((-.142, .17), (.142, -.178), (-.142, -.178))]
    loft([rr(.096, .046, .008, y, 0, .128, 1) for y in (.232, .2415)] + [rr(.090, .040, .007, .2432, 0, .128, 1)], M.silver, (0, 1), 30); word('SIX', .030, (0, .2432, .128), (1, 0, 0), (0, 0, -1), M.lid, .0010, .001)
    # air comes from behind through a ribbed hose
    turn([(.036, 0), (.036, .030), (.030, .034)], (.030, .190, -.215), (.25, 0, -1), M.alu, 12); P = [(.034, .190, -.236), (.050, .192, -.268), (.088, .184, -.300), (.130, .166, -.326)]; pipe(P, .0330, M.hose, 10, 2, None, (1, 0)); mouth(P[-1], (.8, -.36, -.48), .0330, M.hose, M.dark, 10); clip((.036, .190, -.244), (.3, 0, -1), .0330, M)
    with detail(): [turn([(.0325, -.003), (.0355, 0), (.0325, .003)], tuple(Vector((.050, .192, -.268)) + (Vector((.088, .184, -.300)) - Vector((.050, .192, -.268))) * t), (.76, -.16, -.62), M.hose, 24) for t in (-.1, .2, .5, .8, 1.1)]
    b = Bank(1, .010); neck(M, b.P(.330, -.030, 0)[:2], -.040, .250, .207, M.lidp); toHose(M, M.alu, z0=.232, y0=.052, x0=-.060)
    front(M, M.alu, M.alu, second=compressor, fan=lambda: blades(M, 7, .144, M.fan, .032, w=.86, boss=.040, tw=1.2)); bake('engineSix', tris=4800)


@thing
def engineBlown():
    M = Mats(block=lambda: paint(name='block', color='#2d2f32', tex='concrete_wall_003', size=.10, contrast=.4, rough=.5, bump=.5, wear=.5, worn='#77726b', worn_metal=.6, dirt=.6, rust=.1), lid=lambda: paint(name='lid', color='#a82a1c', rough=.34, wear=.55, worn='#c8c4ba', dirt=.45, scratch=.4, bump=.2, blotch=.3), case=lambda: castalu(name='case', color='#a9a69e', dirt=.6, wear=.6, worn='#dedbd2'), tube=lambda: steel(name='tube', color='#7a6a5c', dirt=.5, rust=.22, rough=.4, metal=.8, wear=.1), cogs=lambda: castalu(name='cog', color='#85837c', dirt=.6, wear=.2), white=lambda: paint(name='filt', color='#c08a22', wear=.3, dirt=.5), chr=lambda: chrome(dirt=.25), red=RED)
    Z = [-.178, -.062, .054, .170]; block(M, Z, name='8V 7000'); pan(M, fins=6); rear(M); starter(M); mounts(M); oilfilter(M); dipstick(M); ends = ironheads(M, Z, M.dull, dz=.048); headers(M, Z, M.tube, .0165)
    for b in BANKS():                                                                    # lids with a comb of tall fins from end to end
        c = -.003; loft([b.ring(.136, .460, .010, .300, c, -.006), b.ring(.136, .460, .010, .307, c, -.006), b.ring(.118, .442, .010, .3075, c, -.006), b.ring(.110, .434, .010, .342, c, -.006)], M.lid, (0, 1), 30)
        for i in range(6): o = -.045 + i * .018; loft([[b.P(h, c + o + a * w, z) for a, z in ((-1, -.216 + e), (1, -.216 + e), (1, .204 - e), (-1, .204 - e))] for w, h, e in ((.0040, .341, 0), (.0027, .366, .014))], M.lid, (0, 1), 20)
        for z in (-.150, .138): turn([(.013, .341), (.012, .366), (0, .366)], b.P(0, c, z), tuple(b.U), M.lid, 9); nut(b.P(.366, c, z), tuple(b.U), .0085, M.chr, .009)
        screws([b.P(.3065, c + q * .063, z) for q in (-1, 1) for z in (-.200, -.060, .060, .190)], tuple(b.U), .0062, M.steel)
    b = Bank(1, .010); neck(M, b.P(.340, -.046, 0)[:2], -.040, .262)
    # the blower: a waisted case with ribs, end plates, a snout to the pulley
    v = [(0, .006), (.052, .010), (.096, .0475), (.138, .0885), (.124, .100), (.098, .110), (0, .110)]; loft([[(x, y, z) for x, y in v + [(-x, y) for x, y in reversed(v[1:-1])]] for z in (-.214, .218)], M.dull, (1, 1), 30)
    sec = lambda k, z, e=0.: [(x * k, .172 + (y - .172) * k, z) for x, y in ((-.092, .112), (.092, .112), (.108, .136), (.108, .178), (.094, .212), (.062, .230), (-.062, .230), (-.094, .212), (-.108, .178), (-.108, .136))]
    loft([sec(1, -.178), sec(1, .190)], M.case, (0, 0), 40)
    for i in range(9): z = -.148 + i * .0385; loft([sec(.97, z - .0045), sec(1.075, z - .0030), sec(1.075, z + .0030), sec(.97, z + .0045)], M.case, (0, 0), 25)
    for z0, z1 in ((-.190, -.174), (.186, .204)): loft([sec(1.09, z0), sec(1.09, z1)], M.case, (1, 1), 30)
    screws([(x * 1.0, y, .204) for x, y in ((-.090, .120), (.090, .120), (.107, .160), (-.107, .160), (.090, .210), (-.090, .210), (.045, .232), (-.045, .232), (0, .116))], (0, 0, 1), .0065, M.steel); turn([(.060, .202), (.056, .214), (.044, .224), (.038, .296), (.030, .304), (.016, .306), (.016, .330)], (0, .185, 0), (0, 0, 1), M.case, 14, 35)
    with detail(): word('B-88', .022, (.032, .118, .2045), (1, 0, 0), (0, 1, 0), M.case) if 0 else None
    loft([rr(.200, .272, .016, y, 0, -.012) for y in (.226, .240)] + [rr(.188, .260, .014, .246, 0, -.012)], M.black, (0, 1), 30); [nut((x, .246, z), (0, 1, 0), .0065, M.steel, .006) for x in (-.080, .080) for z in (-.124, .100)]
    with detail(): [turn([(.044, .0015), (.040, .0015), (.0395, .0002), (0, .0002)], (s * .055, .246, -.02), (0, 1, 0), M.dark, 26) for s in (-1, 1)]
    with part('hat', 'off', hinge=G(0, 0, 0)):
        for s in (-1, 1):
            at = (s * .058, 0, -.020); bx(.090, .008, .100, s * .058, .2505, -.020, M.gold, r=0); turn([(.041, .253), (.040, .284), (.052, .310), (.066, .3205), (.063, .3225), (.044, .304), (.036, .280)], at, (0, 1, 0), M.chr, 16, 60); turn([(.037, .281), (0, .281)], at, (0, 1, 0), M.dark, 10); bx(.066, .0022, .016, s * .058, .287, -.020, M.brass, (28, 0, 0), r=0)
        pin((-.112, .262, .012), (.112, .262, .012), .0034, M.steel, 5); plate(oval(-.004, .262, .022, .284, .0065, 2), .003, (.108, 0, 0), M.zinc, 'x', 0)
    tow = cap8(M, (0, .050, -.226), 8, foot=.050, r=.032, body=M.red); [leads(M, b, ends[b.s], tow[:8], .372, start=-.222) for b in BANKS()]
    toHose(M, M.alu, z0=.196, y0=.066, x0=-.072)
    # a wide toothed belt runs in front of the ordinary one
    def cog(r, z, n):
        turn([(r + .004, z - .024), (r + .004, z - .0215), (r, z - .021), (r, z + .021), (r + .004, z + .0215), (r + .004, z + .024), (r * .80, z + .0235), (r * .74, z + .012), (r * .40, z + .012), (r * .36, z + .022), (0, z + .022)], (0, 0, 0), (0, 0, 1), M.cogs, n, 35); nut((0, 0, z + .022), (0, 0, 1), r * .17, M.steel, .005)
        with detail():
            for i in range(5): a = i / 5 * TAU; turn([(r * .15, .001), (r * .125, .0002), (0, .0002)], (r * .57 * sin(a), r * .57 * cos(a), z + .0124), (0, 0, 1), M.dark, 14)
    front(M, M.block, M.dull, dz=-.014, crank=lambda: cog(.074, .0205, 16)); spin('blower', (0, .185, .350), lambda: cog(.058, -.0045, 14)); belt([(0, CY, .0775), (0, .185, .0615)], .3455, M, .0195, .0035, 24)
    with detail():
        for s in (-1, 1): [bx(.004, .0035, .034, s * (.0775 - .016 * (y - CY) / .355 - .0035), y, .3455, M.belt, r=0) for y in [CY + .02 + i * .012 for i in range(26)]]
    bake('engineBlown', tris=4900)


@thing
def engineRegal():
    gloss = lambda n, c='#141517', **k: paint(name=n, color=c, **{**dict(rough=.16, wear=.22, worn='#a08a55', dirt=.28, scratch=.25, bump=.04, blotch=.1, rust=0), **k})
    M = Mats(block=lambda: paint(name='block', color='#232529', tex='concrete_wall_003', size=.10, contrast=.3, rough=.42, bump=.35, wear=.35, worn='#77726b', dirt=.45, rust=.04), lid=lambda: gloss('lid'), black=lambda: gloss('black', '#1b1c1f', rough=.3), hot=lambda: gloss('enamel', '#1f1f21', rough=.4, wear=.35, worn='#5b4a3c', rust=.12, dirt=.4), brass=lambda: brass(color='#b58c3c', dirt=.35, rough=.28), white=lambda: gloss('filt'), fan=lambda: paint(name='fan', color='#191a1d', rough=.3, wear=0, dirt=.3), copper=lambda: copper(dirt=.4), drum=lambda: gloss('drum', '#1d1e21', rough=.35), zinc=lambda: brass(name='z', color='#a5823c', dirt=.5), red=lambda: rubber(name='r', color='#221c1a'))
    Z = [-.200 + i * .078 for i in range(6)]; block(M, Z, plugs=3, bulge=.032, name='XII 9000'); pan(M, fins=7); rear(M, M.black); starter(M); mounts(M); oilfilter(M, body=M.brass); dipstick(M); castexhaust(M, Z, .0195)
    for b in BANKS():
        s = b.s; c = -.003; b.rod([(-.084, .2145), (.080, .2145), (.080, .264), (.066, .300), (-.070, .300), (-.084, .286)], -.244, .232, M.block); ends = [plug(b.P(.277, .074, z + .036), b.dir(.40, .92), M) for z in Z]
        lr = lambda w, d, r, h: b.ring(w, d, r, h, c, -.006, 2); loft([lr(.136, .470, .020, .300), lr(.136, .470, .020, .306), lr(.122, .456, .020, .307), lr(.120, .454, .022, .336), lr(.104, .438, .022, .354), lr(.070, .404, .020, .361)], M.lid, (0, 1), 50)
        for o in (-.026, 0, .026): keep(loft([[b.P(h, c + o + a * w, z) for a, z in ((-1, -.196 + e), (1, -.196 + e), (1, .184 - e), (-1, .184 - e))] for w, h, e in ((.0036, .352, 0), (.0026, .3655, .010))], M.brass, (0, 1), 20))
        for z in (-.212, -.109, -.006, .097, .200): p = b.P(.306, c + .0625, z); nut(p, tuple(b.U), .0078, M.brass, .009)
        screws([b.P(.306, c - .0625, z) for z in (-.212, -.109, -.006, .097, .200)], tuple(b.U), .0075, M.brass, .003)
        rail = lambda z: b.P(.325, .083, z); pipe([(s * .064, .124, -.262), (s * .160, .140, -.262), b.P(.352, .050, -.254), rail(-.226), rail(-.02), rail(.215)], .0085, M.brass, 7, 1, None, (0, 1))                          # the leads run in a brass pipe
        for z, e in zip(Z, ends): pipe([rail(z + .022), b.P(.316, .100, z + .032), tuple(e)], .0034, M.rubber, 3, 1, None, (0, 0))
    # the long box of the intake with an arched pipe to every pot
    v = [(0, .006), (.052, .010), (.096, .0475), (.138, .0885), (.124, .098), (.084, .070), (0, .070)]; loft([[(x, y, z) for x, y in v + [(-x, y) for x, y in reversed(v[1:-1])]] for z in (-.226, .214)], M.block, (1, 1), 30); loft([rr(.120, .400, .02, y, 0, .006) for y in (.066, .160)], M.block, (0, 0))
    bo = lambda w, d, y, r: rr(w, d, r, y, 0, .004, 2); loft([bo(.160, .478, .148, .025), bo(.176, .494, .156, .032), bo(.180, .498, .188, .034), bo(.168, .486, .208, .034), bo(.130, .448, .221, .030), bo(.070, .388, .2255, .02)], M.lid, (0, 1), 50)
    for s in (-1, 1):
        for z in Z: keep(pipe([(s * .080, .186, z + .006), (s * .108, .199, z + .006), (s * .130, .180, z + .006), (s * .136, .136, z + .006), (s * .133, .090, z + s * .010)], .0115, M.brass, 7, 1, None, (0, 0)))
        with detail(): [turn([(.016, 0), (.0155, .003), (.0115, .0035)], (s * .0885, .189, z + .006), (s, .30, 0), M.brass, 16) for z in Z]
        firm(pin((s * .042, .2305, -.205), (s * .042, .2305, .215), .0062, M.brass, 7)); [turn([(.0085, 0), (.0070, .012)], (s * .042, .217, z), (0, 1, 0), M.brass, 6) for z in (-.180, .005, .190)]
    loft([rr(.064, .150, .010, y, 0, .005, 1) for y in (.222, .2290)] + [rr(.058, .144, .009, .2305, 0, .005, 1)], M.brass, (0, 1), 25); word('REGAL', .034, (0, .2305, .005), (0, 0, -1), (-1, 0, 0), M.dark, .0010, .001); 
    with detail(): word('XII', .013, (.023, .2305, .005), (0, 0, -1), (-1, 0, 0), M.dark, .0010)
    tow = cap8(M, (0, .055, -.250), 10, foot=.048, r=.040); [pipe([tuple(tow[i]), tuple(tow[i] + Vector((sg * .012, .022, 0))), (sg * .058, .152, -.262), (sg * .070, .126, -.262)], .0036, M.rubber, 4, 1, None, (0, 0)) for i, sg in ((0, 1), (1, 1), (9, 1), (4, -1), (5, -1), (6, -1))]
    b = Bank(1, .010); neck(M, b.P(.350, -.036, 0)[:2], -.120, .246, .196, M.brass); toHose(M, M.brass, z0=.230, y0=.050, x0=-.040)
    front(M, M.black, M.black, face=M.brass, fan=lambda: (blades(M, 8, .146, M.fan, .032, w=.8), turn([(.030, .028), (.024, .036), (0, .038)], (0, 0, 0), (0, 0, 1), M.brass, 10))); bake('engineRegal', tris=4900)


# ------------------------------------------------------------------ the rotary
@thing
def engineWhirl():
    M = Mats(block=lambda: castalu(name='h', color='#b0aa9c', dirt=.6, wear=.45), plum=lambda: paint(name='plum', color='#54398a', rough=.38, wear=.45, worn='#bdb9ae', dirt=.45, blotch=.3), copr=lambda: castiron(name='c', color='#7e5136', rust=.2, dirt=.55, metal=.3), blu=lambda: rubber(name='bl', color='#2b5a86', dust=.1), hot=lambda: castiron(name='pipe', color='#7a5240', rust=.55, rust_color='#6b3a22', dirt=.35, wear=.1, metal=.35))
    cy = .010; tri = lambda r, z, n=21, k=.13: [(sin(i / n * TAU) * r * (1 + k * cos(3 * i / n * TAU - PI)), cy + cos(i / n * TAU) * r * (1 + k * cos(3 * i / n * TAU - PI)), z) for i in range(n)]
    at = lambda a, r=.15, d=0., k=.13: (sin(a) * (r * (1 + k * cos(3 * a - PI)) + d), cy + cos(a) * (r * (1 + k * cos(3 * a - PI)) + d))
    L = [(.150, .150, M.block, 21), (.1625, .030, M.iron, 21), (.151, .070, M.block, 21), (.1645, .034, M.copr, 21), (.151, .070, M.block, 21), (.1625, .030, M.iron, 21), (.152, .040, M.block, 21)]; th = [.044, .030, .070, .034, .070, .030, .052]; z = -.168
    for i, ((r, _, m, n), t) in enumerate(zip(L, th)):
        q = .004 if i % 2 else 0; loft([tri(r - q, z, n), tri(r, z + max(q, .001), n), tri(r, z + t - max(q, .001), n), tri(r - q, z + t, n)] if q else [tri(r, z - .001, n), tri(r, z + t + .001, n)], m, (i == 0, i == 6) if not q else (1, 1), 34)
        if t == .070:                                                                    # water ribs round the two chambers
            for d in (.018, .035, .052):
                with detail(): loft([tri(r + e, z + d + f, 60) for e, f in ((-.001, -.0035), (.0026, -.0025), (.0026, .0025), (-.001, .0035))], M.block, (0, 0))
        z += t
    f = z; loft([tri(.128, f - .001), tri(.122, f + .010), tri(.088, f + .016)], M.block, (0, 1), 34)
    for i in range(9): a = i / 9 * TAU + .18; x, y = at(a, .1375); nut((x, y, f), (0, 0, 1), .0088, M.steel, .009); [pin((*at(a, .1625, -.004), zz), (*at(a, .1625, -.004), zz + t), .0115, m, 7) for zz, t, m in ((-.126, .034, M.iron), (-.026, .038, M.copr), (.078, .034, M.iron))]
    with detail(): word('2 x 650', .020, (0, .100, f + .013), (1, 0, 0), (0, 1, 0), M.block); word('WHIRL', .030, (*at(0, .151)[:1], at(0, .151)[1] + .0002, -.057), (0, 0, -1), (-1, 0, 0), M.block)
    # foot, pan
    loft([rr(.190, .300, .02, y) for y in (-.150, -.120)], M.block, (0, 0)); loft([rr(.150, .300, .02, -.168), rr(.150, .300, .02, -.140)], M.block, (0, 0)); loft([rr(.250, .350, .016, -.1655), rr(.250, .350, .016, -.171), rr(.232, .332, .02, -.172), rr(.222, .320, .02, -.196), rr(.200, .300, .02, -.2025)], M.pan, (1, 1), 35); [nut((s * .120, -.1655, q), (0, 1, 0), .0065, M.steel, .006) for s in (-1, 1) for q in (-.150, 0, .150)]; nut((.111, -.186, .06), (1, 0, 0), .0095, M.brass, .009)
    # back: plate, flywheel
    plate(arc(0, cy, .118, 0, 360, 20)[:-1], .010, (0, 0, -.172), M.block, 'z', 0); keep(turn([(.104, -.176), (.104, -.192), (.096, -.194), (.090, -.206), (.050, -.210), (.030, -.200), (0, -.200)], (0, cy, 0), (0, 0, 1), M.iron, 20, 30))
    with detail():
        for i in range(64): a = i / 64 * TAU; bx(.0045, .0030, .0110, .1047 * cos(a), cy + .1047 * sin(a), -.184, M.steel, (0, 0, math.degrees(a) + 90), 0)
    # the red hot side
    E = [(-.134, -.020, .068), (-.176, -.024, .068), (-.201, -.044, .030), (-.204, -.070, -.030), (-.198, -.098, -.110), (-.180, -.120, -.160), (-.168, -.128, -.212)]; pipe(E, .0310, M.hot, 11, 2, None, (0, 0)); pipe([(-.134, -.020, -.070), (-.172, -.024, -.070), (-.196, -.052, -.086), (-.199, -.090, -.108)], .0275, M.hot, 9, 1, None, (0, 0)); mouth(E[-1], (.2, -.12, -1), .0310, M.hot, M.dark, 11, .003)
    for z in (.068, -.070): plate(oval(z - .034, -.020, z + .034, -.020, .020, 2) if 0 else [(z - .050, -.044), (z + .050, -.044), (z + .050, .004), (z - .050, .004)], .010, (-.141, 0, 0), M.hot, 'x', 0); [nut((-.146, -.020 + e, z + d), (-1, 0, 0), .0062, M.brass, .008) for d, e in ((-.040, .014), (.040, -.014))]
    pipe(E[:4], .0316, glow('hot', '#ff6a2c'), 11, 2, None, (0, 0))
    # intake: two arms down from a painted box, a throttle in front
    bx_ = lambda w, h, d, r: [(x, y, z) for x, y, z in rr(w, d, r, 0)]
    T = lambda l, h: [((.158 + p * cos(-.30) - h * sin(-.30)), (.112 + p * sin(-.30) + h * cos(-.30)), q - .015) for p, _, q in l]
    loft([T(rr(.096, .216, .024, 0, n=2), -.044), T(rr(.108, .228, .028, 0, n=2), -.034), T(rr(.108, .228, .028, 0, n=2), .022), T(rr(.092, .212, .026, 0, n=2), .038), T(rr(.050, .170, .02, 0, n=2), .043)], M.plum, (1, 1), 50)
    with detail(): word('RPM', .032, T([(0, 0, 0)], .0432)[0], (0, 0, -1), (-cos(.3), sin(.3), 0), M.bright)
    [nut(T([(p, 0, q)], .036)[0], (.29, .95, 0), .006, M.steel, .007) for p in (-.038, .038) for q in (-.090, .090)]
    for z in (.068, -.070): pipe([(.170, .080, z), (.192, .044, z), (.186, .004, z), (.158, -.022, z), (.134, -.030, z)], .0225, M.alu, 9, 1, None, (0, 0)); plate(oval(z - .020, -.030, z + .020, -.030, .023, 2), .009, (.141, 0, 0), M.alu, 'x', 0); [nut((.145, -.030, z + d), (1, 0, 0), .006, M.brass, .007) for d in (-.034, .034)]
    turn([(.034, .092), (.034, .120), (.040, .122), (.040, .130), (.034, .132), (.034, .166), (.038, .168), (.038, .176), (.030, .176), (.028, .150)], (.160, .115, 0), (0, 0, 1), M.alu, 14, 35); turn([(.029, .152), (0, .152)], (.160, .115, 0), (0, 0, 1), M.dark, 12); bx(.052, .016, .0022, .160, .115, .158, M.brass, (30, 0, 0), 0); pin((.196, .115, .146), (.206, .115, .146), .004, M.steel, 5); plate(oval(.146, .115, .158, .092, .0065, 2), .003, (.205, 0, 0), M.zinc, 'x', 0)
    # four plugs, a distributor on top, two red and two blue leads
    D0 = Vector((-.012, .150, .070)); tow = cap8(M, D0, 4, foot=.040, r=.031, turnby=.8, D=(-.12, 1, .10)); k = 0
    for z, c in ((.068, M.red), (-.070, M.blu)):
        for a in (-1.18, -.86):
            x, y = at(a, .150, -.004); e = plug((x, y, z), (sin(a), cos(a), 0), M); q = tow[(2, 1, 3, 0)[k] if 0 else k]; pipe([tuple(q), (q[0] - .010, q[1] + .026, q[2]), ((q[0] + e[0]) / 2 - .010, q[1] + .022, (q[2] * .6 + z * .4)), (e[0] - .012, e[1] + .046, z), tuple(e)], .0040, M.red if k % 2 else M.blu, 4, 2, None, (0, 0)); k += 1
    keep(turn([(.022, 0), (.024, .004), (.024, .062), (.020, .066), (.009, .068), (.008, .080), (0, .080)], (-.052, .146, -.150), (0, .1, 1), M.black, 11)); pipe([tuple(tow[4]), (-.016, .272, .040), (-.045, .226, -.030), (-.052, .158, -.058)], .0036, M.rubber, 4, 2, None, (0, 0))
    # oil: neck, filter, stick
    pipe([(.052, .148, -.020), (.060, .182, -.020), (.100, .206, -.020), (.138, .222, -.020), (.152, .244, -.020)], .0155, M.zinc, 9, 1, None, (0, 0)); keep(turn([(.0155, -.012), (.020, -.010), (.020, 0), (.0145, 0), (.0135, -.011)], (.155, .251, -.020), (.2, 1, 0), M.zinc, 10, 35)); turn([(.0135, -.010), (0, -.010)], (.155, .251, -.020), (.2, 1, 0), M.dark, 10)
    keep(turn([(.030, 0), (.033, .004), (.033, .066), (.027, .074), (0, .075)], (.054, .145, -.150), (.25, .8, .3), M.yellow, 12))
    # front: belt, water pump low on the right
    turn([(.052, f + .012), (.046, .200), (.030, .202), (.018, .204)], (0, cy, 0), (0, 0, 1), M.dull, 14); turn([(.044, .150), (.044, .176), (.032, .190), (.016, .194), (.012, .198)], (.120, -.100, 0), (0, 0, 1), M.alu, 13); pipe([(.120, -.080, .166), (.160, -.066, .166), (.196, -.082, .170), (.214, -.120, .176)], .0185, M.hose, 9, 1, None, (0, 0)); mouth((.214, -.120, .176), (.35, -.9, .1), .0185, M.hose, M.dark, 9); clip((.166, -.067, .166), (1, .1, 0), .0185, M); arm(M, (.120, -.100), (.062, -.078), f + .012, M.dull, .010, .018)
    z = .205; spin('crank', (0, cy, z), lambda: pulley(.055, M, M.drum, M.steel, 15, 4, .38, .009, .004, .012)); spin('idlerA', (.120, -.100, z), lambda: pulley(.035, M, M.zinc, M.steel, 11, 0, .42, .009, .004, .009)); belt([(0, cy, .055), (.120, -.100, .035)], z + .004, M, .0068, .009, 26)
    bake('engineWhirl', tris=4600)


# ------------------------------------------------------------------ the electric ones
def warning(size, at, right, up, M):
    """a yellow triangle with a flash, no words needed"""
    r, u = Vector(right), Vector(up); n = r.cross(u); at = Vector(at)
    with detail():
        for k, m, h in ((1, M.dark, .0004), (.80, M.warn, .0009)): loft([[tuple(at + (r * x + u * y) * size * k + n * d) for x, y in ((0, .60), (-.56, -.36), (.56, -.36))] for d in (-.001, h)], m)
        loft([[tuple(at + (r * x + u * y) * size * .9 + n * d) for x, y in ((.06, .34), (-.14, -.02), (0, -.02), (-.08, -.30), (.14, .06), (.01, .06))] for d in (0, .0014)], M.dark)


def cable(M, pts, r=.0135, n=8, k=2, lugs=(1, 1)):
    """thick orange, a black boot at each end"""
    keep(pipe(pts, r, M.orange, n, k, None, (0, 0)))
    for i, a, b in ((0, pts[0], pts[1]), (1, pts[-1], pts[-2])):
        if lugs[i]: d = Vector(b) - Vector(a); turn([(r * 1.45, -.004), (r * 1.45, .020), (r * 1.15, .026), (r * .95, .026)], a, tuple(d), M.rubber, n, 40)


def hub(M, r):
    """what the gearbox is bolted to, with a red mark to see it turn"""
    turn([(r * .8, -.022), (r, -.014), (r, .010), (r * .92, .014), (r * .42, .014), (r * .38, .020), (0, .020)], (0, 0, 0), (0, 0, 1), M.steel, 16, 35); [nut((r * .68 * sin(i / 6 * TAU), r * .68 * cos(i / 6 * TAU), .014), (0, 0, 1), .0068, M.drum, .007) for i in range(6)]
    with detail(): bx(.009, r * .62, .0016, 0, r * .30, .0205, M.lid, r=0); bx(.008, r * .30, .0016, 0, r * .84, .0146, M.lid, r=0)


VOLT = lambda **k: dict(label=lambda: paper(name='label', color='#c9bf9f', dirt=.4, wear=0), orange=lambda: rubber(name='orange', color='#d4661a', rough=.6, dirt=.35, dust=.08, wear=.15, worn='#e8a070'), warn=lambda: paint(name='warn', color='#dcae1c', wear=0, dirt=.25), shell=lambda: castalu(name='shell', color='#c3c7c3', dirt=.45, wear=.35, worn='#e2e2dc', contrast=.2, rough=.45), dull=lambda: castalu(name='bell', color='#8e9695', dirt=.55, wear=.4), box=lambda: castalu(name='box', color='#33383b', metal=.5, dirt=.45, wear=.55, worn='#a9aaa6'), lid=lambda: paint(name='mark', color='#b32a1e', wear=0, dirt=.2), **k)


def posts(M, at, dx):
    """plus and minus: a copper stud under a red and a black cap"""
    for s, m in ((-1, M.lid), (1, M.bake)): p = (at[0] + s * dx, at[1], at[2]); bx(.040, .008, .034, *p, M.bake, r=0); turn([(.013, .004), (.0125, .016), (.0090, .020)], p, (0, 1, 0), m, 9); firm(pin((p[0], p[1] + .010, p[2]), (p[0], p[1] + .030, p[2]), .0062, M.copper, 6)); nut((p[0], p[1] + .020, p[2]), (0, 1, 0), .0095, M.brass, .005)


@thing
def engineHum():
    M = Mats(**VOLT(teal=lambda: paint(name='teal', color='#2f7f78', rough=.35, wear=0, rust=0, dirt=.35), acid=lambda: surface('acid', '#a9cc2e', rough=.25, wear=0, dirt=0, scratch=0, bump=0, blotch=.25), cage=lambda: steel(name='cage', color='#8d9090', dirt=.45, rust=.12, rough=.35)))
    keep(turn([(.140, -.176), (.146, -.172), (.146, .172), (.140, .176)], (0, 0, 0), (0, 0, 1), M.shell, 28, 30))
    for s in (-1, 1):                                                                    # end shields: a bolted flange, a dome with ribs
        turn([(.140, .168), (.153, .169), (.153, .183), (.146, .186), (.120, .203), (.074, .212), (.066, .222), (.058, .223), (.030, .223) if s > 0 else (0, .223)], (0, 0, 0), (0, 0, s), M.dull, 24, 32)
        for i in range(8): a = (i + .5) / 8 * TAU; nut((.1465 * cos(a) * .985, .1465 * sin(a) * .985, s * .1855), (0, 0, s), .0068, M.steel, .007); c, d = cos(a + .39), sin(a + .39); loft([[(c * r - d * w, d * r + c * w, s * z) for r, z in ((.066, .205), (.136, .186), (.136, .196), (.120, .2075), (.076, .2185), (.066, .218))] for w in (-.0035, .0035)], M.dull, (1, 1), 30)
    with detail():
        turn([(.1455, -.044), (.1475, -.043), (.1475, .043), (.1455, .044)], (0, 0, 0), (0, 0, 1), M.teal, 48); [turn([(.1455, z - .002), (.1445, z), (.1455, z + .002)], (0, 0, 0), (0, 0, 1), M.dark, 48) for z in (-.110, .110)]
        [word('HUM', .034, (s * .1475, 0, 0), (0, 0, -s), (0, 1, 0), M.shell, .001, .001) for s in ()]
        word('FLOW CELL', .016, (.1035, .1035, .078), (0, 0, -1), (-.707, .707, 0), M.dark, .0007); word('FLOW CELL', .016, (-.1035, .1035, .078), (0, 0, 1), (.707, .707, 0), M.dark, .0007)
    warning(.052, (.1035, .1035, -.068), (0, 0, -1), (-R2, R2, 0), M); warning(.052, (-.1035, .1035, -.068), (0, 0, 1), (R2, R2, 0), M)
    # the cage: bent tube, four long ones, welded feet
    for z in (-.205, 0, .205): keep(torus(.178, .0100, G(0, 0, z), M.cage, seg=22, n=6, rot=aim((0, 0, 1))))
    for a in (45, 135, 225, 315): c, d = .178 * cos(math.radians(a)), .178 * sin(math.radians(a)); firm(pin((c, d, -.240), (c, d, .240), .0112, M.cage, 8)); [turn([(.0145, -.007), (.0145, .007)], (c, d, z), (0, 0, 1), M.cage, 8) for z in (-.205, 0, .205)]; [turn([(.0112, 0), (.0130, .001), (.0130, .009), (.008, .012), (0, .012)], (c, d, q * .238), (0, 0, q), M.rubber, 8) for q in (-1, 1)]
    for s in (-1, 1):
        loft([[(s * .150 + x, y, z) for x, y in ((-.036, -.206), (.036, -.206), (.036, -.200), (.012, -.198), (.012, -.176), (-.012, -.176), (-.012, -.198), (-.036, -.200))] for z in (-.250, .250)], M.box, (1, 1), 30); [plate([(s * .106, -.180), (s * .160, -.180), (s * .150, -.120), (s * .104, -.108)][::s], .008, (0, 0, z), M.cage, 'z', 0) for z in (-.205, .205)]; [nut((s * .150 + q * .025, -.200, z), (0, 1, 0), .0075, M.steel, .007) for z in (-.215, .215) for q in (-1, 1)]
        # a jar of acid in a clamp; the cable leaves on top
        x, z = s * .186, -.105; turn([(.034, -.128), (.036, -.124), (.036, -.106), (.030, -.104)], (x, 0, z), (0, 1, 0), M.bake, 14); turn([(.030, .034), (.036, .036), (.036, .056), (.028, .062), (.012, .064), (0, .064)], (x, 0, z), (0, 1, 0), M.bake, 14); turn([(.0245, -.106), (.0245, .012), (0, .012)], (x, 0, z), (0, 1, 0), M.acid, 12); turn([(.0300, -.105), (.0300, .035)], (x, 0, z), (0, 1, 0), glass('jar', '#cfe0c0', .30), 14)
        plate(oval(s * .146, 0, s * .160, 0, .010, 2), .014, (0, -.036, z), M.cage, 'y', 0); torus(.0318, .0032, G(x, -.036, z), M.cage, seg=14, n=5); pipe([(x, -.126, z), (x - s * .004, -.150, z + .020), (x - s * .040, -.140, z + .050), (x - s * .072, -.112, z + .060)], .0085, M.hose, 7, 2, None, (0, 0)); nut((s * .110, -.106, z + .061), (s * .5, -.6, 0), .013, M.brass, .010)
        cable(M, [(x, .062, z), (x - s * .004, .108, z - .002), (x - s * .036, .156, z + .020), (s * .086, .172, z + .062)], .0125)
    # the box that rules it: fins on top, posts
    loft([rr(.150, .200, .014, y, 0, .040) for y in (.128, .150)], M.box, (0, 0)); loft([rr(.176, .226, .016, .146, 0, .040), rr(.176, .226, .016, .152, 0, .040), rr(.164, .214, .014, .153, 0, .040), rr(.160, .210, .014, .186, 0, .040)], M.box, (1, 1), 30); [loft([[(-w, y, z - t), (w, y, z - t), (w, y, z + t), (-w, y, z + t)] for w, y, t in ((.074, .184, .0032), (.070, .204, .0020))], M.box, (0, 1), 25) for z in [-.052 + i * .0165 for i in range(7)]]
    posts(M, (0, .186, .096), .036); [nut((s * .081, .152, z), (0, 1, 0), .006, M.steel, .006) for s in (-1, 1) for z in (-.060, .140)]; warning(.024, (0, .168, .1462), (1, 0, 0), (0, 1, 0), M)
    spin('crank', (0, 0, .240), lambda: hub(M, .050)); bake('engineHum', tris=4400)


@thing
def engineTwin():
    M = Mats(**VOLT(band=lambda: paint(name='band', color='#cf6a22', rough=.4, wear=.4, worn='#c9cbc6', dirt=.35)))
    for s in (-1, 1):
        x, y = s * .175, -.050; n = 26; star = lambda z: [(x + cos((i + .5 * (j > 1)) / n * TAU + e) * r, y + sin((i + .5 * (j > 1)) / n * TAU + e) * r, z) for i in range(n) for j, (r, e) in enumerate(((.129, -.035), (.129, .035), (.113, 0)))]
        for z0, z1 in ((-.128, -.020), (.020, .128)): keep(loft([star(z0), star(z1)], M.shell, (1, 1), 30))
        turn([(.110, -.0225), (.131, -.0215), (.131, .0215), (.110, .0225)], (x, y, 0), (0, 0, 1), M.band, 24, 30)
        for q in (-1, 1):
            turn([(.112, .126), (.133, .127), (.133, .150), (.127, .153), (.127, .176), (.112, .192), (.070, .201), (.060, .212), (.050, .213), (.026, .213) if q > 0 else (0, .213)], (x, y, 0), (0, 0, q), M.dull, 22, 32)
            for i in range(6): a = (i + .5) / 6 * TAU; nut((x + .1185 * cos(a), y + .1185 * sin(a), q * .186), (q * .4 * cos(a), q * .4 * sin(a), q) if 0 else (0, 0, q), .0072, M.steel, .009)
        with detail(): word('A' if s > 0 else 'B', .034, (x, y + .1315, 0), (1, 0, 0), (0, 0, -1), M.shell, .001, .001)
        # feet, coolant
        for z in (-.140, .140): plate([(x - .070, -.200), (x + .070, -.200), (x + .070, -.188), (x + .052, -.184), (x + .060, -.130), (x - .060, -.130), (x - .052, -.184), (x - .070, -.188)], .018, (0, 0, z), M.dull, 'z', 0); [nut((x + e * .061, -.188, z), (0, 1, 0), .0075, M.steel, .008) for e in (-1, 1)]
        bx(.062, .014, .470, x, -.198, 0, M.box, r=0); warning(.050, (x + s * .0905, y + .0905, .139) if 0 else (x, y - .040, -.2135) if 0 else (x + s * .1320, y, 0), (0, 0, -s), (0, 1, 0), M)
        # two thick cables each, out of the drum and up into the box
        for z in (-.092, .066): turn([(.026, 0), (.026, .014), (.020, .018)], (x + s * .046, y + .108, z), (s * .4, .92, 0), M.box, 10, 32); cable(M, [(x + s * .053, y + .124, z), (x + s * .070, .118, z), (x + s * .058, .156, z), (x + s * .012, .168, z - .002), (s * .206, .164, z)], .0158, 8, 2)
        spin('crank' if s > 0 else 'idlerA', (x, y, .240), lambda: hub(M, .047))
    # the cross piece between them
    bx(.150, .060, .050, 0, -.050, -.150, M.box, r=0); bx(.130, .040, .050, 0, -.050, .140, M.box, r=0); pipe([(-.060, -.140, .160), (-.020, -.112, .176), (.020, -.112, .176), (.060, -.140, .160)], .0125, M.hose, 8, 2, None, (0, 0)); [clip((q * .046, -.129, .166), (q * .8, -.5, -.3), .0125, M) for q in (-1, 1)]; loft([rr(.110, .200, .02, y, 0, -.01) for y in (-.040, .122)], M.box, (1, 0))
    # box with fins across
    loft([rr(.420, .352, .022, .112, 0, -.010), rr(.432, .364, .024, .120, 0, -.010), rr(.432, .364, .024, .134, 0, -.010), rr(.414, .346, .020, .136, 0, -.010), rr(.408, .340, .020, .186, 0, -.010)], M.box, (1, 1), 30); [nut((q * .206, .134, z), (0, 1, 0), .0068, M.steel, .007) for q in (-1, 1) for z in (-.150, -.045, .030, .130)]
    for i in range(11): z = -.166 + i * .0255; keep(loft([[(-w, yy, z - t), (w, yy, z - t), (w, yy, z + t), (-w, yy, z + t)] for w, yy, t in ((.196, .184, .0042), (.190, .221, .0024))], M.box, (0, 1), 25))
    posts(M, (0, .186, .134), .050); warning(.034, (-.130, .160, .1612), (1, 0, 0), (0, 1, 0), M)
    with detail(): loft([[(x, yy, z) for x, yy in ((.070, .144), (.180, .144), (.180, .178), (.070, .178))] for z in (.155, .1618)], M.label); word('2 x 215 Nm', .013, (.125, .167, .1618), (1, 0, 0), (0, 1, 0), M.dark, .0008); word('ACID CELL ONLY', .010, (.125, .152, .1618), (1, 0, 0), (0, 1, 0), M.dark, .0008)
    bake('engineTwin', tris=4600)


run()
