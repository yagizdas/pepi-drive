import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Engines, the small ones. All points here are in the game's axes: y up, belts to +z, gearbox end to -z. The small mesh is built as it is, corner by corner (nothing is thinned out afterwards):
# round edges come from the baker, `detail` adds what is flat enough to be painted on.


# ------------------------------------------------------------------ pieces
def aim(d):
    """the turn that brings a lathe's axis along d"""
    return tuple(math.degrees(a) for a in G(*d).normalized().to_track_quat('Z', 'Y').to_euler())


def turn(prof, at, d, mat, n=14, smooth=40): return lathe(prof, G(*at), mat, seg=n, rot=aim(d), smooth=smooth)


def pin(p, q, r, mat, n=8, r2=None, open=False):
    """a rod from p to q. open: without its ends"""
    d = [b - a for a, b in zip(p, q)]; h = math.sqrt(sum(v * v for v in d)); b = r if r2 is None else r2; return turn([(r, 0), (b, h)] if open else [(0, 0), (r, 0), (b, h), (0, h)], p, d, mat, n, 50)


def firm(*l):
    """these keep all their corners when the mesh is thinned out"""
    for o in l: o['firm'] = 1


def lean(o):
    """stands in for apply() inside finish(): firm and turning pieces get a vertex group that the thinning leaves alone"""
    d = o.modifiers.get('d')
    if d: d.vertex_group = 'firm'; d.invert_vertex_group = True; d.vertex_group_factor = 1.
    q = apply(o)
    if 'part' in o and not o['detail'] and o.name != 'lo' and (o.get('firm') or o['part']): o.vertex_groups.clear(); o.vertex_groups.new(name='firm').add(range(len(o.data.vertices)), 1., 'REPLACE')
    return q


import forge as _f; _f.apply = lean; _join0 = _f._join
def _join1(l, name):
    """what glows is not baked: its copy must not lie between the baker and the pipe"""
    if name == 'hi': off = [o for o in l if o.data.materials[0].get('only')]; l = [o for o in l if o not in off]; [bpy.data.objects.remove(o) for o in off]
    return _join0(l, name)


_f._join = _join1


def bake(name, tris=4200, tex=512, **k):
    c = lambda l: sum(sum(len(p.vertices) - 2 for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) for o in l); l = [o for o in bpy.data.objects if o.type == 'MESH' and not o['detail']]; print('    firm', c([o for o in l if o.get('firm') or o['part']]), 'of', c(l))
    finish(name, tris=tris, tex=tex, nor=320, mrt=224, sharp=50, cage=.0035, q=72, **k)


def nut(at, d, r, mat, h=None, stud=0., n=None):
    """head of a bolt, or a nut with its stud"""
    n = n or (6 if r > .0072 else 5); h = h or r * 1.15; v = Vector(d).normalized(); u = v.orthogonal().normalized(); w = v.cross(u); c = Vector(at); o = loft([[tuple(c + v * k + (u * cos(i / n * TAU) + w * sin(i / n * TAU)) * r) for i in range(n)] for k in (0, h)], mat, (0, 1), 25); firm(o)
    if stud: firm(pin(tuple(c + v * h), tuple(c + v * (h + stud)), r * .5, mat, 4))


def acorn(at, d, r, mat): turn([(r * 1.25, 0), (r * 1.2, r * .3), (r, r * .3), (r, r * 1.1), (r * .6, r * 1.8), (0, r * 2)], at, d, mat, 6, 25)


def bx(w, h, d, x, y, z, mat, rot=(0, 0, 0), r=.0015, taper=1.): return boxy((w, d, h), G(x, y, z), mat, (rot[0], -rot[2], rot[1]), r, 1, taper)


def plate(pts, t, at, mat, face='z', r=.001, holes=()):
    """a flat piece t thick. pts: (x, y) for face 'z', (z, y) for 'x', (x, z) for 'y'"""
    f = {'z': lambda l: l, 'x': lambda l: [(-a, b) for a, b in l], 'y': lambda l: [(a, -b) for a, b in l]}[face]; return slab(f(pts), t, G(*at), mat, {'z': 'y', 'x': 'x', 'y': 'z'}[face], r, 1, [f(h) for h in holes])


def arc(cx, cy, r, a0, a1, n): return [(cx + r * cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def oval(x0, y0, x1, y1, r, n=3):
    """the outline of a flat bar with round ends"""
    a = math.degrees(math.atan2(y1 - y0, x1 - x0)); return arc(x0, y0, r, a + 90, a + 270, n) + arc(x1, y1, r, a - 90, a + 90, n)


def rr(w, d, r, y, cx=0., cz=0., n=1):
    """a rounded rectangle lying at height y, for loft"""
    return [(cx + p, y, cz + q) for sx, sz, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for p, q in arc(sx * (w / 2 - r), sz * (d / 2 - r), r, a, a + 90, n)]


def loft(rings, mat, caps=(1, 1), smooth=40):
    """a skin over outlines with the same number of points each"""
    bm = bmesh.new(); V = [[bm.verts.new(G(*p)) for p in l] for l in rings]; n = len(V[0])
    for a, b in zip(V, V[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    return lidded(bm, V, mat, caps, smooth)


def lidded(bm, V, mat, ends, smooth):
    """closes both ends so that inside and outside are clear, then takes out the ones that are not wanted"""
    bm.faces.new(V[0]); bm.faces.new(V[-1]); o = _obj_(bm, mat, smooth); n = len(o.data.polygons); off = [k for k, e in ((n - 2, ends[0]), (n - 1, ends[1])) if not e]
    if off: b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[k] for k in off], context='FACES_ONLY'); b.to_mesh(o.data); b.free()
    return o


def _obj_(bm, mat, smooth):
    import forge; return forge._obj(bm, mat, (0, 0, 0), (0, 0, 0), smooth)


def pipe(pts, r, mat, n=8, k=3, radii=None, ends=(1, 1), flat=1., up=None):
    """a hose, a wire, a cast runner through the points: n sides, k pieces from one point to the next. radii: factor at each point"""
    n = _f.round_(n, r * max(radii or [1]), 5); P = [G(*p) for p in pts]; R = radii or [1] * len(P); C, Q = [], []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        if i == 0: a = b * 2 - c
        if i == len(P) - 2: d = c * 2 - b
        for j in range(k): t = j / k; C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); Q.append(R[i] + (R[i + 1] - R[i]) * t)
    C.append(P[-1]); Q.append(R[-1]); T = [(C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized() for i in range(len(C))]; u = (G(*up) if up else T[0].orthogonal()); u = (u - T[0] * u.dot(T[0])).normalized(); bm = bmesh.new(); V = []
    for c, t, q in zip(C, T, Q): u = (u - t * u.dot(t)).normalized(); w = t.cross(u); V.append([bm.verts.new(c + (u * cos(i / n * TAU) + w * flat * sin(i / n * TAU)) * r * q) for i in range(n)])
    for a, b in zip(V, V[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    o = lidded(bm, V, mat, ends, 75 if n < 6 else 61)
    if r < .007: firm(o)                                                                 # thinned out, a wire turns into a ribbon
    return o


def mouth(at, d, r, mat, dark, n=10, t=.0035, deep=.012):
    """the open end of a hose or a pipe: a rim and a dark hole"""
    turn([(r, -.001), (r, 0), (r - t, 0), (r - t - .001, -deep)], at, d, mat, n, 40); turn([(r - t, -deep + .001), (0, -deep + .001)], at, d, dark, n)


def clip(at, d, r, M, a=0., side=(0, 1, 0)):
    """a jubilee clip on a hose of radius r: the band is painted on, the screw sticks out"""
    with detail(): turn([(r - .001, -.0048), (r + .0017, -.0042), (r + .0017, .0042), (r - .001, .0048)], at, d, M.zinc, 20)
    s = Vector(side); s = (s - Vector(d).normalized() * s.dot(Vector(d).normalized())).normalized(); t = Vector(d).normalized().cross(s); c = Vector(at) + s * (r + .003); pin(tuple(c - t * .008), tuple(c + t * .009), .0038, M.zinc, 5)


class Mats:
    """the materials of an engine, made when they are asked for"""
    def __init__(s, **k): s.own = k; s.got = {}
    def __getattr__(s, n):
        if n not in s.got: s.got[n] = s.own[n]() if n in s.own else STUFF[n]()
        return s.got[n]


STUFF = dict(
    block=lambda: paint(color='#66706a', tex='concrete_wall_003', size=.10, contrast=.4, rough=.55, bump=.5, wear=.5, worn='#6d6862', worn_metal=.6, dirt=.8, dirt_color='#17120e', rust=.16, scratch=.25),
    lid=lambda: paint(color='#a5321f', rough=.42, wear=.62, worn='#c2beb4', dirt=.55, scratch=.4, bump=.25, blotch=.35),
    alu=lambda: castalu(color='#a09c93', dirt=.75, wear=.4), dull=lambda: castalu(color='#7b776f', dirt=.8, wear=.35),
    iron=lambda: castiron(color='#4b4743', rust=.35, dirt=.6), hot=lambda: castiron(color='#5b4538', rust=.8, rust_color='#5f341d', dirt=.45, wear=.15, metal=.2),
    pan=lambda: paint(color='#26272a', rough=.45, wear=.5, worn='#8a8781', dirt=.75, rust=.2, blotch=.3), black=lambda: paint(color='#1e1f21', rough=.38, wear=.4, worn='#8a8781', dirt=.45, rust=.08, blotch=.3),
    steel=lambda: steel(dirt=.45, rust=.10), zinc=lambda: steel(color='#8d866c', dirt=.55, rust=0, rough=.5, metal=.7, wear=.12, worn='#a9a598'), drum=lambda: paint(name='drum', color='#232427', rough=.45, wear=.22, worn='#77736c', dirt=.6, rust=.06, blotch=.3), bright=lambda: steel(color='#bdbbb5', rough=.22, dirt=.3), brass=lambda: brass(), copper=lambda: copper(dirt=.5), gold=lambda: castalu(name='carb', color='#a58f5e', worn='#d8c795', dirt=.65, bump=.35),
    rubber=lambda: rubber(), belt=lambda: rubber(color='#19191a', dust=.1, wear=.35), hose=lambda: rubber(color='#222224', dust=.3), bake=lambda: bakelite(), cream=lambda: china(color='#d9cfb8', dirt=.45), gasket=lambda: card(color='#4a3426', wear=0, dirt=.5), cork=lambda: card(color='#8d6a42', wear=0, dirt=.6), dark=lambda: surface('dark', '#0b0a0a', rough=.9, wear=0, dirt=0, scratch=0, bump=0, blotch=0),
    red=lambda: rubber(color='#8e2a1f', dust=.15, dirt=.4), yellow=lambda: paint(color='#c39a2c', rough=.4, wear=.3, dirt=.55, worn='#a9a49a'), blue=lambda: paint(color='#2f5170', rough=.42, wear=.35, dirt=.6, worn='#a9a49a'), label=lambda: paper(color='#b9ae90', dirt=.7), white=lambda: paint(color='#d8d3c4', wear=.35, dirt=.5))


def pulley(r, M, mat, face, n=18, holes=0, hub=.33, bolts=0, w=.0085, z=.0, nose=.012):
    """pressed from sheet, one groove; the middle of the groove lies at z. The belt fills the groove to its edge"""
    turn([(r * .3, z - w - .001), (r, z - w - .001), (r - .0115, z - .001), (r - .0115, z + .001), (r, z + w), (r - .013, z + .0015), (r * hub * 1.2, z + .0015), (r * hub, z + nose), (0, z + nose)], (0, 0, 0), (0, 0, 1), mat, n, 38)
    with detail():
        for i in range(holes): a = (i + .5) / holes * TAU; c = (r * .62 * sin(a), r * .62 * cos(a), z + .0012); turn([(r * .15, .001), (r * .125, .0002), (0, .0002)], c, (0, 0, 1), M.dark, 14)
    if bolts:
        for i in range(bolts): a = i / bolts * TAU; nut((r * hub * .58 * sin(a), r * hub * .58 * cos(a), z + nose), (0, 0, 1), .0042, face, .0035)
    else: nut((0, 0, z + nose), (0, 0, 1), r * .19, face, .008)


def shift(l, at):
    """what was just made round 0 goes to its place"""
    for o in l: o.location += G(*at)


class made:
    """with made() as l: ...   afterwards l holds everything that was made"""
    def __enter__(s): s.had = set(bpy.data.objects); s.l = []; return s.l
    def __exit__(s, *a): s.l += [o for o in bpy.data.objects if o not in s.had]


def spin(name, at, f):
    """a piece that turns about z at `at`; f() builds it round 0"""
    with part(name, 'spin', hinge=G(*at)):
        with made() as l: f()
        shift(l, at)


def belt(list_, z, M, w=.0062, h=.008, step=30):
    """a V belt round the pulleys [(x, y, r), ...], named the way the hands of a clock do not go"""
    P = []; n = len(list_)
    for i, (x, y, r) in enumerate(list_):
        r -= .0005; T = []
        for (ax, ay, ar), (bx_, by, br) in ((list_[i - 1], (x, y, r)), ((x, y, r), list_[(i + 1) % n])):
            d = math.hypot(bx_ - ax, by - ay); T.append(math.atan2(by - ay, bx_ - ax) - math.acos(max(-1, min(1, (ar - br) / d))) if 0 else math.atan2(by - ay, bx_ - ax) - PI / 2 + math.asin(max(-1, min(1, (br - ar) / d))) * -1)
        a0, a1 = T
        while a1 < a0: a1 += TAU
        k = max(2, round(math.degrees(a1 - a0) / step)); P += [(x, y, r, a0 + (a1 - a0) * j / k) for j in range(k + 1)]
    ring_ = lambda x, y, r, a: [(x + cos(a) * q, y + sin(a) * q, z + s) for q, s in ((r, w), (r, -w), (r - h, -w * .62), (r - h, w * .62))]
    bm = bmesh.new(); V = [[bm.verts.new(G(*p)) for p in ring_(*q)] for q in P]
    for a, b in zip(V, V[1:] + V[:1]):
        for i in range(4): j = (i + 1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]))
    o = _obj_(bm, M.belt, 40); firm(o); return o


def plug(p, d, M, boot=None):
    """a spark plug with its cap. Returns where the lead leaves"""
    d = Vector(d).normalized(); at = lambda h: tuple(Vector(p) + d * h); turn([(.0105, 0), (.0105, .010), (.007, .010)], p, d, M.zinc, 6, 25); turn([(.0068, .010), (.0062, .024)], p, d, M.cream, 6); firm(turn([(.0095, .022), (.0105, .026), (.0085, .050), (0, .052)], p, d, boot or M.bake, 7)); return at(.050)


def volute(at, R, r, mat, a0, n=9, m=8, tail=.05, z=(0, 0, 1)):
    """a snail: a pipe that grows on its way round and leaves along a tangent. a0: where it leaves, degrees"""
    x, y, zz = at; P = [(x + R * cos(math.radians(a0 - 330 + 330 * i / n)), y + R * sin(math.radians(a0 - 330 + 330 * i / n)), zz) for i in range(n + 1)]; e = P[-1]; a = math.radians(a0); P.append((e[0] - sin(a) * tail, e[1] + cos(a) * tail, zz)); firm(pipe(P, r, mat, m, 1, [.55 + .45 * i / n for i in range(n + 1)] + [1], (0, 0) if tail < .032 else (0, 1), up=(0, 0, 1)))


def snail(M, Z):
    """the turbocharger of engineTurbo: log manifold, a hot half, a cold half"""
    c = (-.216, .040)
    for z in Z:
        z -= .004; plate(oval(z, .058, z, .098, .0155, 2), .008, (-.1055, 0, 0), M.hot, 'x', 0); pipe([(-.104, .078, z), (-.128, .079, z), (-.150, .074, z)], .0165, M.hot, 7, 1, None, (0, 0))
        nut((-.1095, .1015, z), (-1, 0, 0), .0058, M.brass, .007)
    pipe([(-.152, .074, -.188), (-.154, .074, -.090), (-.155, .074, .010), (-.160, .073, .070), (-.176, .070, .110)], .0215, M.hot, 8, 1, [.8, 1, 1, 1, 1.1]); x, y = c
    volute((x, y, .110), .044, .0255, M.hot, 40, 8, 7, .034); turn([(0, .092), (.050, .094), (.050, .128), (.034, .134), (.030, .146)], (x, y, 0), (0, 0, 1), M.hot, 12)
    turn([(.028, .134), (.028, .154)], (x, y, 0), (0, 0, 1), M.iron, 12); pin((x, y + .024, .144), (x, y + .044, .144), .008, M.brass, 6); pipe([(x, y + .040, .144), (x + .020, y + .062, .146), (-.150, .108, .150), (-.112, .100, .150)], .0036, M.copper, 5, 2, None, (0, 0))
    volute((x, y, .172), .046, .0215, M.alu, 180, 9, 8, .034); firm(turn([(.052, .156), (.052, .184), (.036, .194), (.034, .216), (.037, .218), (.037, .224), (.032, .224), (.026, .200)], (x, y, 0), (0, 0, 1), M.alu, 14, 35)); turn([(.027, .203), (0, .203)], (x, y, 0), (0, 0, 1), M.dark, 10); turn([(.010, .203), (.006, .216), (0, .218)], (x, y, 0), (0, 0, 1), M.bright, 7)
    for i in range(6): a = i / 6 * TAU; bx(.018, .0016, .009, x + .017 * cos(a), y + .017 * sin(a), .207, M.bright, (28 * cos(a), 0, math.degrees(a)), 0)
    pipe([(x, y, .094), (x, y - .004, .066), (-.208, -.010, .042), (-.196, -.080, .030), (-.190, -.180, -.002), (-.192, -.262, -.040)], .0225, M.hot, 9, 1, [1.25, 1.15, 1, 1, 1, 1], (0, 0)); mouth((-.192, -.262, -.040), (0, -.9, -.42), .0225, M.hot, M.dark, 9, .003)
    G1 = glow('hot', '#ff6a2c'); volute((x, y, .110), .044, .0262, G1, 40, 8, 7, .030)


# ------------------------------------------------------------------ the four in a row
def four(name, turbo=False, lid=None, word='QUARTET'):
    M = Mats(**(dict(lid=lid) if lid else {})); Z = [-.165 + i * .11 for i in range(4)]
    # block: the skirt goes down past the crank, the cylinders swell out of its sides
    half = [(.112, -.194), (.112, -.180), (.099, -.172), (.099, -.100), (.082, -.070), (.082, .036)]; loft([[(x, y, z) for x, y in half + [(-x, y) for x, y in reversed(half)]] for z in [-.225] + [z + d for z in Z for d in (-.041, .041)] + [.203]], M.block)
    for s in (-1, 1):
        for z in Z: loft([[(s * (.080 + .012 * cos(a)), y, z - .008 * (z > 0) + .040 * sin(a)) for a in (-1.45, -.75, 0, .75, 1.45)] for y in (-.076, .034)], M.block, (1, 0), 50)
        for z in (-.219, -.110, -.004, .102, .197): plate([(z - .005, -.178), (z + .005, -.178), (z + .005, -.085), (z - .005, -.085)], .009, (s * .1035, 0, 0), M.block, 'x', 0)
    for z in (-.114, -.006, .100):                                                       # core plugs, one of them has wept
        with detail(): turn([(.0185, .0015), (.0175, .0015), (.015, -.001), (0, -.0005)], (-.0835, -.022, z), (-1, 0, 0), M.brass, 24)
    with detail(): text('1147 C', .026, G(-.0995, -.137, .050), M.block, '-x', .0016, bold=.0008)
    # oil pan: shallow in front, deep at the back
    loft([rr(.236, .438, .02, y, 0, -.011) for y in (-.1945, -.1975)], M.cork, (0, 0)); loft([rr(.234, .436, .02, -.1975, 0, -.011), rr(.234, .436, .02, -.202, 0, -.011), rr(.194, .412, .02, -.202, 0, -.011), rr(.186, .404, .02, -.223, 0, -.011), rr(.180, .290, .02, -.238, 0, -.066), rr(.168, .180, .02, -.264, 0, -.115), rr(.150, .160, .02, -.269, 0, -.115)], M.pan, (0, 1), 35)
    for s in (-1, 1):
        for i in range(4): nut((s * .1065, -.202, -.200 + i * .125), (0, -1, 0), .0062, M.steel, .005, n=5)
    nut((-.0845, -.249, -.135), (-1, -.12, 0), .0095, M.brass, .009)
    # head and its gasket
    plate([(-.104, -.228), (.104, -.228), (.104, .206), (-.104, .206)], .0035, (0, .0375, 0), M.gasket, 'y', 0); plate([(-.102, .039), (.102, .039), (.102, .068), (.094, .112), (.088, .117), (-.088, .117), (-.102, .108)], .430, (0, 0, -.011), M.alu, 'z', .002)
    for s in (-1, 1):
        for z in (-.200, -.105, -.010, .085, .180):
            if s < 0 or z != -.010: nut((s * .0895, .1165, z), (0, 1, 0), .0078, M.steel, .009)
    # rocker cover: cast, ribs along it, a plate with the name. Six bolts, the middle one on the exhaust side is gone
    zc = -.025; loft([rr(.158, .372, .012, .1165, 0, zc), rr(.158, .372, .012, .1225, 0, zc), rr(.140, .354, .014, .1235, 0, zc), rr(.134, .348, .014, .160, 0, zc), rr(.118, .332, .012, .176, 0, zc)], M.lid, (0, 1), 30)
    for i in range(5):
        x = (i - 2) * .0225
        for a, b in ((zc - .158, zc + .158),) if abs(i - 2) == 2 else ((zc - .158, zc - .092), (zc + .092, zc + .158)): loft([[(x + sx * w, y, z) for sx, z in ((-1, za), (1, za), (1, zb), (-1, zb))] for w, y, za, zb in ((.0042, .174, a, b), (.0030, .1885, a + .006, b - .006))], M.lid, (0, 1), 20)
    loft([rr(.058, .172, .006, .174, 0, zc), rr(.054, .168, .005, .1805, 0, zc)], M.lid, (0, 1), 20)
    with detail(): text(word, .034 if len(word) < 9 else .028, G(0, .1805, zc), M.bright, 'z', .0012, rot=(0, 0, 90), bold=.0009)
    for s in (-1, 1):
        for i, z in enumerate((-.175, -.025, .125)):
            gone = s < 0 and i == 1; turn([(.0135, .118), (.0125, .1335), (0, .1335)], (s * .0735, 0, z), (0, 1, 0), M.lid, 10)
            if gone:
                with detail(): turn([(.0068, .1348), (.0058, .1338), (0, .1338)], (s * .0735, 0, z), (0, 1, 0), M.dark, 16)
            else: nut((s * .0735, .1335, z), (0, 1, 0), .0078, M.steel, .009)
    turn([(.012, 0), (.012, .010), (.0085, .010), (.0085, .022)], (.028, .175, -.170), (0, 1, 0), M.steel, 8)
    # exhaust: cast runners into one pipe
    if turbo: snail(M, Z)
    for i, z in enumerate(Z if not turbo else []):
        z -= .004; plate(oval(z, .058, z, .098, .0155, 2), .008, (-.1055, 0, 0), M.hot, 'x', 0); e = .012 + (z - .012) * .16
        pipe([(-.104, .078, z), (-.138, .080, z), (-.166, .050, z + (e - z) * .45), (-.176, .004, e), (-.178, -.030, e)], .0165, M.hot, 7, 1 if turbo else 2, [1, 1, 1, 1, .9], (0, 0))
        for y in (.0545, .1015): nut((-.1095, y, z), (-1, 0, 0), .0058, M.brass, .007)
    if not turbo:
        loft([rr(.052, .084, .02, -.016, -.177, .012, 2), rr(.050, .074, .022, -.040, -.177, .012, 2), rr(.045, .045, .0224, -.066, -.177, .012, 2)], M.hot, (1, 0), 60); plate(oval(-.177, -.018, -.177, .042, .018, 2), .009, (0, -.070, 0), M.hot, 'y', 0); plate(oval(-.177, -.018, -.177, .042, .018, 2), .009, (0, -.081, 0), M.iron, 'y', 0)
        for z in (-.022, .046): nut((-.177, -.0655, z), (0, 1, 0), .007, M.brass, .008)
        pipe([(-.177, -.084, .012), (-.178, -.150, .008), (-.186, -.210, -.012), (-.192, -.262, -.040)], .0205, M.hot, 9, 1, None, (0, 0)); mouth((-.192, -.262, -.040), (-.1, -.85, -.45), .0205, M.hot, M.dark, 10, .003)
    # front: timing cover, pump, thermostat, two arms with small pulleys
    out = arc(0, -.140, .083, 200, 340, 6) + [(.078, -.080), (.056, .012), (.040, .030), (-.040, .030), (-.056, .012), (-.078, -.080)]; plate([(x * 1.0, y) for x, y in out], .020, (0, 0, .212), M.black, 'z', .004)
    turn([(.030, .218), (.028, .232), (.021, .234), (.021, .262)], (0, -.140, 0), (0, 0, 1), M.black, 14)
    for a in (28, 62, 118, 152, 208, 240, 300, 332): x, y = .070 * cos(math.radians(a)), -.140 + .070 * sin(math.radians(a)); nut((x, y if a > 180 else y + .02, .222), (0, 0, 1), .0055, M.steel, .005, n=5)
    turn([(.046, .200), (.046, .216), (.036, .226), (.030, .246), (.018, .250), (.012, .262)], (0, .070, 0), (0, 0, 1), M.alu, 14); 
    for a in (45, 135, 225, 315): nut((.040 * cos(math.radians(a)), .07 + .040 * sin(math.radians(a)), .214), (0, 0, 1), .0055, M.steel, .006)
    pipe([(-.020, .066, .214), (-.062, .056, .216), (-.094, .040, .222)], .0165, M.alu, 8, 1, [1.2, 1, 1], (0, 0)); low = [(-.080, .048, .219), (-.104, .034, .228), (-.122, .014, .242)] if turbo else [(-.080, .048, .219), (-.110, .026, .228), (-.140, -.030, .240), (-.152, -.090, .246)]; pipe(low, .0205, M.hose, 9, 1, None, (1, 0)); mouth(low[-1], (-.6, -.7, .5) if turbo else (-.12, -1, .08), .0205, M.hose, M.dark, 9); clip((-.092, .041, .222), (-.8, -.55, .2), .0205, M, side=(-.3, 1, .3))
    turn([(.030, .114), (.030, .124), (.024, .128), (.021, .142)], (0, 0, .183), (0, 1, 0), M.alu, 12); pipe([(0, .132, .183), (0, .152, .192), (.006, .166, .212)], .021, M.alu, 8, 1, [1, 1, .85], (1, 0)); pipe([(.003, .158, .202), (.010, .178, .232), (.022, .200, .262), (.030, .212, .284)], .0215, M.hose, 9, 1, None, (1, 0)); mouth((.030, .212, .284), (.3, .45, .8), .0215, M.hose, M.dark, 9); clip((.007, .169, .218), (.2, .5, .8), .0215, M, side=(-.4, 1, 0))
    for s in (-1, 1): nut((s * .023, .124, .183), (0, 1, 0), .0055, M.steel, .006)
    for x, y, x0, y0 in ((.110, 0, .050, -.030), (-.110, -.020, -.050, -.052)):
        plate(oval(x0, y0, x, y, .0135, 2), .010, (0, 0, .236), M.dull, 'z', 0); turn([(.013, .238), (.012, .262)], (x, y, 0), (0, 0, 1), M.dull, 9); nut((x0, y0, .241), (0, 0, 1), .0075, M.steel, .008); pin((x0, y0, .218), (x0, y0, .234), .010, M.steel, 7, open=True)
    z = .272; spin('crank', (0, -.140, z), lambda: pulley(.070, M, M.drum, M.steel, 17, 4, .36, 0, nose=.013)); spin('waterpump', (0, .070, z), lambda: pulley(.050, M, M.zinc, M.steel, 15, 4, .40, 0, nose=.008))
    for n, x, y in (('idlerA', .110, 0), ('idlerB', -.110, -.020)): spin(n, (x, y, z), lambda: pulley(.034, M, M.zinc, M.steel, 11, 0, .42, 0, nose=.006))
    belt([(0, -.140, .070), (.110, 0, .034), (0, .070, .050), (-.110, -.020, .034)], z, M)
    # back: flange for the gearbox, flywheel with its starter teeth, clutch
    fl = arc(0, -.120, .134, -38, 218, 12); plate(fl, .011, (0, 0, -.2305), M.block, 'z', .0015); 
    for a in (20, 55, 125, 160): nut((.122 * cos(math.radians(a)), -.12 + .122 * sin(math.radians(a)), -.2245), (0, 0, 1), .0068, M.steel, .007)
    turn([(.1135, -.236), (.1135, -.249), (.1065, -.250), (.1065, -.262), (.086, -.264), (.084, -.275), (.050, -.279), (.030, -.268), (0, -.268)], (0, -.140, 0), (0, 0, 1), M.iron, 22, 30)
    with detail():
        for i in range(72): a = i / 72 * TAU; bx(.0045, .0030, .0095, .1142 * cos(a), -.14 + .1142 * sin(a), -.2425, M.steel, (0, 0, math.degrees(a) + 90), 0)
        for i in range(12): a = i / 12 * TAU; bx(.0022, .026, .0016, .042 * cos(a), -.14 + .042 * sin(a), -.2768, M.dark, (0, 0, math.degrees(a) + 90), 0)
        for i in range(6): a = i / 6 * TAU + .3; turn([(.0065, 0), (.006, .003), (0, .003)], (.079 * cos(a), -.14 + .079 * sin(a), -.2735), (0, 0, -1), M.steel, 6, 25)
    # starter motor under the exhaust
    turn([(.026, -.232), (.034, -.202), (.036, -.198), (.036, -.112), (.032, -.105), (0, -.104)], (-.139, -.132, 0), (0, 0, 1), M.black, 11, 35); turn([(.018, -.205), (.018, -.135), (.015, -.131), (0, -.131)], (-.150, -.083, 0), (0, 0, 1), M.zinc, 10); nut((-.150, -.083, -.131), (0, 0, 1), .005, M.copper, .012); pipe([(-.150, -.083, -.124), (-.150, -.090, -.110), (-.148, -.104, -.106), (-.146, -.112, -.112)], .0045, M.copper, 5, 1)
    with detail(): turn([(.0368, -.128), (.0372, -.126), (.0372, -.116), (.0368, -.114)], (-.139, -.132, 0), (0, 0, 1), M.zinc, 28)
    # mounts: bent plate, rubber, stud
    for s, z in ((-1, .125), (1, .135)):
        bx(.007, .058, .070, s * .1115, -.140, z, M.black, r=0); bx(.046, .007, .062, s * .134, -.115, z, M.black, r=0); turn([(.022, 0), (.0245, .013), (.022, .026), (0, .026)], (s * .138, -.1185, z), (0, -1, 0), M.rubber, 9); pin((s * .138, -.144, z), (s * .138, -.160, z), .0045, M.steel, 6); nut((s * .138, -.1115, z), (0, 1, 0), .0075, M.steel, .007)
        for dz in (-.024, .024): nut((s * .115, -.155, z + dz), (s, 0, 0), .0062, M.steel, .006)
    # the other side: intake, carburettor, filter
    for z in (-.118, .096): plate([(z - .040, .072), (z + .040, .072), (z + .036, .106), (z - .036, .106)], .009, (.1015, 0, 0), M.dull, 'x', .001); [nut((.1055, .0895, z + dz), (1, 0, 0), .0058, M.brass, .007) for dz in (-.031, .031)]
    zi = -.011; pipe([(.100, .089, -.118), (.134, .094, -.112), (.158, .102, -.070), (.160, .106, zi), (.158, .102, .048), (.134, .094, .090), (.100, .089, .096)], .0185, M.dull, 8, 1, [1, 1, 1.05, 1.15, 1.05, 1, 1], (0, 0)); bx(.056, .014, .060, .160, .126, zi, M.dull, r=0); bx(.058, .003, .062, .160, .1345, zi, M.gasket, r=0)
    cx = .160
    bx(.056, .008, .060, cx, .140, zi, M.gold, r=0); turn([(.021, .142), (.021, .160), (.024, .164), (.024, .186)], (cx, 0, zi), (0, 1, 0), M.gold, 10); bx(.040, .034, .030, cx, .160, zi + .032, M.gold, r=.003); bx(.050, .005, .074, cx, .1785, zi + .012, M.gold, r=0); turn([(.010, 0), (.010, .010), (.006, .013), (0, .013)], (cx + .021, .158, zi - .004), (1, 0, 0), M.gold, 8)
    with detail():
        for dx, dz in ((-.018, .042), (.018, .042), (.018, -.018), (-.018, -.018)): turn([(.0045, 0), (.004, .0022), (0, .0022)], (cx + dx, .181, zi + .012 + dz * .8), (0, 1, 0), M.steel, 10)
    pin((cx - .034, .150, zi - .006), (cx + .040, .150, zi - .006), .0032, M.steel, 5); plate(oval(-.017, .150, .012, .133, .006, 2), .003, (cx + .039, 0, 0), M.zinc, 'x', 0); pin((cx + .041, .133, .012), (cx + .036, .108, -.150), .0024, M.steel, 5); pipe([(cx + .038, .150, zi - .010), (cx + .038, .146, -.050), (cx + .034, .126, -.088)], .0036, M.bright, 5, 1)
    if turbo:                                                                            # the charge pipe runs over the lid into a box on the carburettor
        loft([rr(.060, .092, .016, y, cx, zi + .010, 1) for y in (.181, .206)] + [rr(.044, .076, .014, .214, cx, zi + .010, 1)], M.alu, (0, 1), 30); [nut((cx - .020 * q, .212, zi + .010), (0, 1, 0), .006, M.steel, .006) for q in (-1, 1)]
        P = [(-.262, .062, .172), (-.258, .130, .172), (-.200, .212, .176), (-.110, .246, .172), (.020, .250, .150), (.110, .238, .110), (.156, .206, .066), (.160, .198, .024)]; pipe(P, .0235, M.hose, 9, 1, None, (0, 0)); clip((-.262, .108, .172), (.02, 1, 0), .0235, M, side=(-1, 0, 1)); clip((-.112, .2455, .172), (1, .25, -.05), .0235, M); clip((.112, .2375, .109), (1, -.35, -.5), .0235, M); clip((.1585, .201, .046), (0, -.2, -1), .0235, M)
    else:
        fx, fz, y0 = .158, -.011, .184
        turn([(.024, 0), (.058, .001), (.0705, .008), (.0715, .030), (.0755, .032), (.0755, .037), (.070, .044), (.034, .049), (.030, .046), (0, .046)], (fx, y0, fz), (0, 1, 0), M.black, 20, 30)
        mouth_ = lambda w, h, z: [(fx + .026 + u, y0 + .0205 + v, z) for u, v in ((-w, -h), (w, -h), (w + .004, 0), (w, h), (-w, h), (-w - .004, 0))]; firm(loft([mouth_(w, h, fz + d) for w, h, d in ((.017, .010, .040), (.015, .0105, .125), (.018, .014, .150))], M.black, (1, 1), 50))
        with detail(): loft([mouth_(.0150, .0112, fz + d) for d in (.1495, .1506)], M.dark)
        pin((fx, y0 + .046, fz), (fx, y0 + .062, fz), .003, M.steel, 6); 
        for s in (-1, 1): plate([(0, .001), (.012, .003), (.014, .011), (.009, .012), (.004, .007), (0, .007)][::1] if s > 0 else [(0, .007), (-.004, .007), (-.009, .012), (-.014, .011), (-.012, .003), (0, .001)], .0026, (fx, y0 + .048, fz), M.zinc, 'z', 0)
        with detail():
            for a in (30, 150, 270): bx(.012, .020, .0016, fx + .0725 * cos(math.radians(a)), y0 + .026, fz + .0725 * sin(math.radians(a)), M.zinc, (0, 90 - a, 0), 0)
            turn([(.0722, .0095), (.0724, .0265)], (fx, y0, fz), (0, 1, 0), M.black, 40)
        pipe([(.028, .190, -.170), (.036, .212, -.166), (.070, .218, -.128), (.112, .206, -.066)], .0085, M.hose, 6, 2, None, (1, 1))
    # plugs, distributor, leads
    D = Vector((.52, .85, -.06)).normalized(); d0 = Vector((.100, -.072, -.060)); at = lambda h: tuple(d0 + D * h)
    turn([(.019, -.01), (.019, .008), (.0135, .010), (.0135, .040), (.026, .050), (.027, .066)], d0, D, M.alu, 10); turn([(.029, .066), (.030, .070), (.0285, .088), (.022, .097), (0, .097)], d0, D, M.bake, 12); u = D.orthogonal().normalized(); w = D.cross(u); tow = []
    for i in range(5): a = i / 4 * TAU + .4; q = Vector(at(.092)) + (u * cos(a) + w * sin(a)) * (.019 if i < 4 else 0); turn([(.0062, 0), (.0052, .016), (0, .016)], q, D, M.bake, 6); tow.append(q + D * .012)
    turn([(.015, 0), (.018, .004), (.018, .012), (.014, .018), (0, .018)], at(.050), tuple(-w * 1. + D * .1), M.zinc, 9); 
    ends = [plug((.100, .056, z - .004), (1, .22, 0), M) for z in Z]
    for i, (p, a) in enumerate(zip(ends, sorted(range(4), key=lambda i: tow[i][2]))):
        q = tow[a]; m = [(a_ + b) / 2 for a_, b in zip(p, q)]; pipe([tuple(q), (q[0] + .018, q[1] + .022, q[2]), (max(p[0], q[0]) + .030, max(p[1], q[1]) + .006, m[2]), (p[0] + .022, p[1] + .008, p[2] + (q[2] - p[2]) * .12), p], .0036, M.red if i != 2 else M.rubber, 4, 2, None, (0, 0))
    pipe([tuple(tow[4]), tuple(tow[4] + D * .025 + Vector((.012, 0, -.01))), (.200, .036, -.130), (.176, .020, -.190), (.150, -.010, -.222)], .0038, M.rubber, 4, 2)
    # oil filter, fuel pump, dipstick
    F = Vector((.95, -.31, 0)).normalized(); turn([(.030, 0), (.030, .012), (.026, .012)], (.092, -.126, -.128), F, M.alu, 12); turn([(.034, .013), (.0365, .016), (.0365, .082), (.030, .091), (0, .092)], (.092, -.126, -.128), F, M.yellow, 14).__setitem__('firm', 1)
    with detail(): turn([(.0368, .034), (.0371, .035), (.0371, .064), (.0368, .065)], (.092, -.126, -.128), F, M.label, 32); turn([(.0372, .040), (.0375, .041), (.0375, .045), (.0372, .046)], (.092, -.126, -.128), F, M.lid, 32)
    fp = (.124, -.092, .040); bx(.012, .040, .054, .105, -.098, .040, M.dull, r=0); turn([(.015, -.026), (.027, -.010), (.0285, -.008), (.0285, .002), (.022, .010), (.016, .024), (.010, .029), (0, .029)], fp, (0, 1, 0), M.alu, 10)
    with detail():
        for i in range(6): a = i / 6 * TAU; turn([(.003, 0), (.003, .002), (0, .002)], (fp[0] + .0245 * cos(a), fp[1] + .0045, fp[2] + .0245 * sin(a)), (0, 1, 0), M.steel, 8)
    pipe([(fp[0] + .012, -.090, .046), (.166, -.086, .056), (.198, -.040, .066), (.202, .060, .064), (.196, .140, .052), (.178, .164, .040)], .0034, M.copper, 5, 2, None, (0, 0)); nut((.176, .1645, .038), (-.5, 0, -.8), .0065, M.brass, .010)
    pipe([(-.106, -.120, .176), (-.122, -.060, .182), (-.126, .020, .186), (-.124, .084, .186)], .0048, M.zinc, 5, 1, None, (0, 0)); pin((-.124, .082, .186), (-.1235, .092, .186), .0075, M.red, 7); pipe([(-.1235, .092, .186), (-.137, .106, .186), (-.1235, .122, .186), (-.110, .106, .186), (-.1235, .092, .186)], .0026, M.bright, 4, 2, None, (0, 0))
    return M


@thing
def engineQuartet(): four('engineQuartet'); bake('engineQuartet', tris=4700)


@thing
def engineTurbo(): four('engineTurbo', True, lambda: paint(name='lid', color='#22507e', rough=.42, wear=.62, worn='#c2beb4', dirt=.5, scratch=.4, bump=.25, blotch=.35), 'TURBO'); bake('engineTurbo', tris=4900)


# ------------------------------------------------------------------ the diesel
@thing
def engineClatter():
    M = Mats(block=lambda: paint(name='green', color='#56635a', tex='concrete_wall_003', size=.10, contrast=.45, rough=.6, bump=.6, wear=.5, worn='#6d6862', worn_metal=.6, dirt=.85, dirt_color='#15100c', rust=.2), red=lambda: paint(name='fan', color='#86291b', wear=0, dirt=.6, rust=0, blotch=.4)); B = M.block
    # a cupboard: thick walls, flanges you could stand on, two doors on each side
    half = [(.142, -.215), (.152, -.215), (.152, -.188), (.138, -.180), (.138, .092), (.152, .098), (.152, .124)]; plate([(x, y) for x, y in half] + [(-x, y) for x, y in reversed(half)], .520, (0, 0, 0), B, 'z', .003)
    for s in (-1, 1):
        for z in (-.248, 0, .248): loft([[(s * x, y, z + d) for x, d in ((.136, -.012), (.151, -.007), (.151, .007), (.136, .012))] for y in (-.186, .096)], B, (0, 0))
        for i, z in enumerate((-.124, .124)):
            plate([(z + a * .088, -.045 + b * .100) for a, b in ((-1, -.85), (-.85, -1), (.85, -1), (1, -.85), (1, .85), (.85, 1), (-.85, 1), (-1, .85))], .012, (s * .143, 0, 0), B, 'x', .002); plate([(z - .055, -.108), (z + .055, -.108), (z + .055, .018), (z - .055, .018)], .007, (s * .1515, 0, 0), B, 'x', .002)
            for a in (-.074, .074):
                for b in (-.128, .038): nut((s * .149, b, z + a), (s, 0, 0), .0092, M.steel, .009)
    with detail(): text('CLATTER', .034, G(.1552, -.045, .124), B, 'x', .0016, bold=.0012, rot=(90, 0, 90)); text('40', .06, G(-.1552, -.045, -.124), B, '-x', .0018, bold=.0014)
    loft([rr(.262, .504, .02, -.215), rr(.262, .504, .02, -.226), rr(.236, .480, .02, -.227), rr(.222, .464, .025, -.262), rr(.200, .300, .03, -.300, 0, -.07)], M.pan, (0, 1), 35); nut((0, -.300, -.12), (0, -1, 0), .013, M.brass, .006)
    for s in (-1, 1):
        for i in range(5): nut((s * .143, -.215, -.216 + i * .108), (0, -1, 0), .0080, M.steel, .008)
    # head with two boxes on it
    plate([(-.146, -.254), (.146, -.254), (.146, .254), (-.146, .254)], .004, (0, .126, 0), M.gasket, 'y', 0); plate([(-.146, .128), (.146, .128), (.146, .150), (.124, .160), (.118, .222), (-.118, .222), (-.124, .160), (-.146, .150)], .504, (0, 0, 0), B, 'z', .003)
    for s in (-1, 1):
        for z in (-.225, -.135, -.045, .045, .135, .225): nut((s * .135, .150, z), (0, 1, 0), .0095, M.steel, .011)
    for z in (-.122, .122):
        loft([rr(.168, .222, .012, .221, -.012, z), rr(.168, .222, .012, .230, -.012, z), rr(.146, .200, .018, .231, -.012, z), rr(.140, .194, .02, .266, -.012, z), rr(.112, .166, .02, .280, -.012, z)], M.pan, (0, 1), 35); acorn((-.012, .279, z), (0, 1, 0), .010, M.brass)
    pipe([(.0, .262, -.030), (.0, .272, 0), (.0, .262, .030)], .009, M.pan, 6, 1, None, (0, 0))
    # injection pump: a long box with four outlets, fat pipes in long bends to the head
    bx(.055, .030, .210, .178, -.012, .015, M.dull, r=.002)
    loft([rr(.066, .300, .010, .002, .208, .005), rr(.070, .304, .010, .045, .208, .005), rr(.058, .292, .010, .078, .208, .005)], M.alu, (1, 1), 35); bx(.004, .036, .180, .2435, .026, .005, M.zinc, r=.001)
    for z in (-.075, .085): nut((.2450, .026, z), (1, 0, 0), .006, M.brass, .005)
    turn([(0, -.232), (.030, -.230), (.042, -.218), (.044, -.160), (.034, -.144)], (.204, .034, 0), (0, 0, 1), M.dull, 14); turn([(.030, .152), (.036, .160), (.036, .205), (.020, .212), (.018, .226), (0, .226)], (.204, .034, 0), (0, 0, 1), M.iron, 14); pipe([(.240, .050, -.190), (.250, .078, -.180), (.238, .108, -.170)], .0045, M.steel, 5, 1); ball(.009, G(.238, .110, -.170), M.red, seg=8, rings=5)
    for i in range(4):
        z, y = -.125 + i * .087, -.186 + i * .124; turn([(.0145, 0), (.0145, .020), (.011, .022), (.0095, .034)], (.208, .076, z), (0, 1, 0), M.zinc, 7, 30); pipe([(.208, .108, z), (.209, .170, z), (.206, .236, z + (y - z) * .25), (.180, .272, z + (y - z) * .55), (.140, .278, y - (y - z) * .15), (.108, .262, y), (.104, .238, y)], .0066, M.copper if i == 2 else M.steel, 6, 2, None, (0, 0)); turn([(.015, .220), (.015, .232), (.0105, .234), (.0095, .246)], (.104, 0, y), (0, 1, 0), M.brass, 7, 30)
    pipe([(.240, .010, .10), (.252, -.030, .09), (.240, -.110, .06), (.200, -.150, .03), (.156, -.150, .0)], .0055, M.hose, 5, 2)
    # exhaust log, the elbows between it and the head
    for i in range(4): z = -.186 + i * .124; pipe([(-.112, .188, z), (-.150, .190, z), (-.192, .176, z)], .025, M.hot, 8, 1, [1.15, 1, 1], (0, 0)); plate([(z - .036, .160), (z + .036, .160), (z + .036, .216), (z - .036, .216)], .010, (-.125, 0, 0), M.hot, 'x', 0); [nut((-.129, y, z + d), (-1, 0, 0), .0072, M.brass, .008) for y, d in ((.170, -.028), (.206, .028))]
    pipe([(-.204, .168, .236), (-.206, .168, .225), (-.206, .168, .0), (-.206, .166, -.200), (-.208, .140, -.268), (-.206, .070, -.300)], .0335, M.hot, 10, 1, [.55, .95, 1, 1, 1, 1], (1, 0)); mouth((-.206, .070, -.300), (0, -.95, -.3), .0335, M.hot, M.dark, 10, .004)
    # two filters under it, on one bracket
    bx(.075, .016, .230, -.186, .010, .080, M.dull, r=.002)
    for z, c in ((.022, 'blue'), (.138, 'yellow')):
        m = M.yellow if c == 'yellow' else M.blue; turn([(.041, 0), (.043, -.006), (.043, -.110), (.037, -.120), (.012, -.123), (.011, -.130), (0, -.130)], (-.200, .001, z), (0, 1, 0), m, 14); nut((-.200, .018, z), (0, 1, 0), .010, M.brass, .010)
        with detail(): turn([(.0433, -.080), (.0436, -.079), (.0436, -.036), (.0433, -.035)], (-.200, 0, z), (0, 1, 0), M.label, 32)
    pipe([(-.200, .026, .022), (-.206, .052, .060), (-.206, .052, .100), (-.200, .026, .138)], .0052, M.copper, 5, 2, None, (0, 0))
    # back: flywheel; starter; front: gear case, fan hub
    turn([(.200, -.268), (.200, -.289), (.192, -.290), (.192, -.327), (.160, -.328), (.150, -.312), (.060, -.312), (.054, -.324), (0, -.324)], (0, -.060, 0), (0, 0, 1), M.iron, 24, 30).__setitem__('firm', 1); [nut((.038 * cos(i * TAU / 6), -.06 + .038 * sin(i * TAU / 6), -.323), (0, 0, -1), .009, M.steel, .009) for i in range(6)]
    with detail():
        for i in range(90): a = i / 90 * TAU; bx(.0065, .003, .014, .2005 * cos(a), -.06 + .2005 * sin(a), -.280, M.steel, (0, 0, math.degrees(a) + 90), 0)
    turn([(.030, -.262), (.044, -.250), (.044, -.130), (.038, -.122), (0, -.120)], (.190, -.146, 0), (0, 0, 1), M.black, 14); turn([(.021, -.245), (.021, -.165), (0, -.160)], (.196, -.084, 0), (0, 0, 1), M.zinc, 9)
    plate(arc(0, -.190, .098, 205, 335, 5) + [(.100, -.120), (.070, .100), (.045, .128), (-.045, .128), (-.070, .100), (-.100, -.120)], .022, (0, 0, .267), B, 'z', .004); [nut((x, y, .278), (0, 0, 1), .0075, M.steel, .007) for x, y in ((.086, -.100), (-.086, -.100), (.074, 0), (-.074, 0), (.050, .112), (-.050, .112), (.075, -.250), (-.075, -.250))]
    turn([(.040, .270), (.034, .282), (.022, .284), (.022, .290)], (0, .080, 0), (0, 0, 1), M.dull, 12)
    pipe([(.060, .180, .225), (.062, .186, .275), (.064, .214, .300), (.064, .262, .306)], .026, M.hose, 9, 2, None, (1, 0)); mouth((.064, .262, .306), (0, 1, .1), .026, M.hose, M.dark, 9); clip((.061, .183, .252), (0, .15, 1), .026, M)
    def fan():
        pulley(.060, M, M.iron, M.steel, 16, 0, .45, 0, .016, nose=.018); turn([(.034, .018), (.034, .026), (.014, .026)], (0, 0, 0), (0, 0, 1), M.red, 10)
        for i in range(5):
            a = i / 5 * TAU; R = lambda r, t, z: (sin(a) * r + cos(a) * t, cos(a) * r - sin(a) * t, z); sec = lambda r, w, tw, zz: [R(r, -w, zz + w * tw + .001), R(r, 0, zz - .006), R(r, w, zz - w * tw + .001), R(r, w, zz - w * tw - .001), R(r, 0, zz - .008), R(r, -w, zz + w * tw - .001)]
            loft([sec(.024, .012, .1, .030), sec(.070, .020, .35, .030), sec(.120, .036, .45, .030), sec(.171, .039, .40, .030)], M.red, (1, 1), 50); [nut(R(r, 0, .023), (0, 0, 1), .0042, M.steel, .004, n=5) for r in (.040, .056)]
    spin('crank', (0, -.190, .295), lambda: pulley(.090, M, M.drum, M.steel, 20, 5, .34, 0, .016, nose=.020)); spin('fan', (0, .080, .295), fan); belt([(0, -.190, .090), (0, .080, .060)], .295, M, .0125, .010, 24)
    pipe([(.150, -.190, .180), (.166, -.120, .196), (.166, .050, .200), (.160, .120, .200)], .005, M.zinc, 5, 1, None, (0, 0)); pin((.160, .118, .200), (.159, .140, .200), .009, M.red, 7)
    bake('engineClatter', tris=4900)


# ------------------------------------------------------------------ the lawn mower
@thing
def engineLawnlord():
    M = Mats(lid=lambda: paint(name='red', color='#93291b', rough=.42, wear=.55, worn='#8d857a', dirt=.75, rust=.2, scratch=.45, dust=.2), white=lambda: plastic(name='filter', color='#cfc7b0', dirt=.6, dust=.3))
    grass = surface('grass', '#6f8a34', rough=.9, wear=0, scratch=0, dirt=.2, bump=.1, blotch=.6); hay = surface('hay', '#a59a55', rough=.95, wear=0, scratch=0, dirt=.2, bump=.1, blotch=.5)
    # bent base plate with slots, crankcase, two caps
    loft([rr(.320, .330, .025, y, 0, -.002) for y in (-.180, -.172)], M.pan, (1, 1)); [nut((sx * .135, -.172, sz * .135 - .002), (0, 1, 0), .009, M.steel, .009) for sx in (-1, 1) for sz in (-1, 1)]
    loft([rr(.236, .250, .02, -.173, 0, -.020), rr(.236, .250, .02, -.160, 0, -.020), rr(.204, .226, .03, -.156, 0, -.020), rr(.196, .218, .03, -.070, 0, -.020), rr(.150, .170, .03, -.040, 0, -.045)], M.alu, (0, 1), 35)
    for s in (-1, 1):
        for z in (-.085, -.020, .045): loft([[(s * x, y, z + d) for d in (-.0045, .0045)] + [(s * .090, y, z + d) for d in (.0045, -.0045)] for x, y in ((.112, -.160), (.101, -.075))], M.alu, (0, 1))
    turn([(.070, -.128), (.070, -.138), (.055, -.142), (.030, -.144), (.026, -.156), (.012, -.156), (.012, -.170), (0, -.170)], (0, -.105, 0), (0, 0, 1), M.alu, 18); [nut((.060 * cos(a), -.105 + .060 * sin(a), -.139), (0, 0, -1), .0062, M.steel, .006) for a in [i * TAU / 6 for i in range(6)]]
    turn([(.017, 0), (.017, .014), (.021, .016), (.021, .026), (.010, .030), (0, .030)], (-.092, -.118, .070), (-1, .45, 0), M.yellow, 9); pin((-.098, -.160, -.02), (-.108, -.160, -.02), .009, M.brass, 6)
    # the pot: thin cast fins, and what the meadow left between them
    pin((0, -.050, -.045), (0, .110, -.045), .058, M.dull, 14, open=True)
    for i in range(9): w = .190 - (.012 if i % 2 else 0); firm(bx(w, .0046, .186, 0, -.026 + i * .0148, -.048, M.alu if i != 8 else M.dull, (0, 0, .8 if i == 3 else 0), 0))
    loft([rr(.120, .124, .02, .092, 0, -.048), rr(.116, .120, .02, .112, 0, -.048)], M.dull, (0, 1)); [bx(.004, .017, .110, x, .120, -.048, M.dull, r=0) for x in (-.044, -.026, .026, .044)]; [nut((sx * .050, .112, -.048 + sz * .050), (0, 1, 0), .0075, M.steel, .008) for sx in (-1, 1) for sz in (-1, 1)]
    e = plug((0, .110, -.048), (0, 1, -.25), M); pipe([e, (.022, .180, -.070), (.080, .150, -.040), (.100, .060, .030), (.098, .010, .085)], .0040, M.rubber, 5, 2, None, (0, 0))
    import random; q = random.Random(4)
    for i in range(26):
        s = q.choice((-1, 1)); face = q.random() < .6; y = -.0185 + q.randrange(7) * .0148; x, z = (s * (.090 + q.random() * .006), -.13 + q.random() * .15) if face else (-.085 + q.random() * .17, -.139 - q.random() * .004); h = .030 + q.random() * .045; dx, dz = q.uniform(-.02, .025) * (s if face else 1), q.uniform(-.025, .025) if face else -q.random() * .02; w = .0026
        loft([[(x - w, y, z - w), (x + w, y, z + w), (x, y - .002, z + w)], [(x + dx * .5 - w, y + h * .6, z + dz * .5 - w), (x + dx * .5 + w, y + h * .6, z + dz * .5 + w), (x + dx * .5, y + h * .58, z + dz * .5 + w)], [(x + dx - .0004, y + h * (.75 if i % 3 else .35), z + dz), (x + dx + .0004, y + h * (.75 if i % 3 else .35), z + dz), (x + dx, y + h * (.75 if i % 3 else .35), z + dz + .0004)]], grass if i % 3 else hay, (0, 0), 80)
    lumps(ball(.030, G(.052, .118, -.092), grass, (1.3, .9, .45), 10, 6), .02, .008, 3)
    # muffler with its holes, on the left; carburettor and filter on the right
    loft([[(-.142 + dx * k, y + .010, -.070 + dz * k) for dx, dz in [(.046 * cos(a), .062 * sin(a)) for a in [i / 12 * TAU for i in range(12)]]] for y, k in ((-.028, .82), (-.022, 1), (.024, 1), (.030, .82))], M.hot, (1, 1), 35); pin((-.088, .010, -.070), (-.110, .010, -.070), .016, M.hot, 8, open=True); [nut((-.142, .040, -.070 + d), (0, 1, 0), .006, M.steel, .006) for d in (-.035, .035)]
    with detail():
        for i in range(9): turn([(.0040, .0403), (0, .0402)], (-.142 + (i % 3 - 1) * .016, 0, -.070 + (i // 3 - 1) * .014), (0, 1, 0), M.dark, 10)
    pin((.085, .020, -.060), (.118, .020, -.060), .016, M.dull, 8, open=True); bx(.034, .040, .036, .112, .012, -.060, M.gold, r=.003); turn([(.016, 0), (.018, -.006), (.018, -.028), (.006, -.032), (.005, -.040), (0, -.040)], (.112, -.006, -.060), (0, 1, 0), M.zinc, 10); loft([[(x, .042 + .052 * k * sin(a), -.060 + .056 * k * cos(a)) for a in [i / 14 * TAU for i in range(14)]] for x, k in ((.122, .9), (.126, 1), (.148, 1), (.156, .88))], M.white, (1, 1), 35)
    nut((.156, .042, -.060), (1, 0, 0), .009, M.black, .008); pipe([(.112, .034, -.040), (.108, .058, -.005), (.080, .062, .030)], .0052, M.hose, 5, 2, None, (0, 0)); pin((.112, .000, -.040), (.112, .000, .070), .002, M.steel, 4)
    # shroud: sheet over the flywheel and up in front of the pot, the starter on it
    o = [(.122 * sin(a), -.050 - .122 * cos(a)) for a in [math.radians(v) for v in range(-120, 121, 20)]] + [(.092, .056), (.078, .074), (-.078, .074), (-.092, .056)]; sc = lambda k, z: [(x * k, -.030 + (y + .030) * k, z) for x, y in o]; loft([sc(1.03, .088), sc(1.03, .094), sc(1, .096), sc(1, .138), sc(.94, .150)], M.lid, (1, 1), 35)
    turn([(.094, .150), (.090, .160), (.084, .172), (.060, .184), (.030, .187), (.026, .193), (0, .194)], (0, -.050, 0), (0, 0, 1), M.lid, 22, 30); [nut((.108 * cos(a), -.05 + .108 * sin(a), .147), (0, 0, 1), .0065, M.steel, .006) for a in (.45, PI - .45, -.7, PI + .7)]
    with detail():
        for i in range(14):
            a = i / 14 * TAU; bx(.0095, .030, .0018, .070 * cos(a), -.05 + .072 * sin(a), .1785, M.dark, (28 * sin(a), -28 * cos(a), math.degrees(a) - 90), 0)
        turn([(.0245, .1945), (0, .1950)], (0, -.050, 0), (0, 0, 1), M.label, 28); text('LL', .030, G(0, -.050, .1955), M.lid, 'y', .0005, bold=.0012)
    # where the cord comes out: a guide, a bit of cord, the handle
    turn([(.012, 0), (.012, .012), (.007, .014), (0, .013)], (.080, .010, .160), (.75, .62, .10), M.black, 8); pin((.086, .016, .162), (.122, .047, .169), .0024, M.label, 5)
    with part('pullcord', 'off', hinge=G(.125, .05, .17)): loft([[(.125 + dx * .8, .05 + dy, .17 + z) for dx, dy in [(r * cos(a), r * sin(a)) for a in [i / 8 * TAU for i in range(8)]]] for z, r in ((-.043, .008), (-.038, .0125), (-.014, .0135), (0, .0115), (.014, .0135), (.038, .0125), (.043, .008))], M.black, (1, 1), 50)
    # tank: two pressed halves with a seam, strap, cap
    c, zz = .098, .088; loft([rr(.128, .100, .03, .056, 0, zz, 2), rr(.160, .128, .034, .072, 0, zz, 2), rr(.164, .132, .034, .096, 0, zz, 2), rr(.170, .138, .036, .097, 0, zz, 2), rr(.170, .138, .036, .100, 0, zz, 2), rr(.164, .132, .034, .101, 0, zz, 2), rr(.156, .124, .034, .124, 0, zz, 2), rr(.112, .084, .03, .138, 0, zz, 2)], M.lid, (1, 1), 38)
    turn([(.016, .134), (.016, .142), (.0225, .142), (.0235, .146), (.0235, .158), (.020, .161), (0, .161)], (.034, 0, zz), (0, 1, 0), M.black, 12); pin((-.045, .060, .062), (-.060, .035, .040), .008, M.dull, 6)
    bake('engineLawnlord', tris=3900)


# ------------------------------------------------------------------ the motorbike's
@thing
def engineSingle():
    M = Mats(blk=lambda: paint(name='enamel', color='#2c2c2b', rough=.6, wear=.3, worn='#8b8780', dirt=.55, rust=0, dirt_color='#40362a'), pol=lambda: castalu(name='cover', color='#aaa69c', rough=.4, bump=.15, wear=.3, dirt=.65))
    # the pot leans forward by .22: P(x, h, d) is a point h up along it and d in front of its middle
    u, v, tip = Vector((0, cos(.22), sin(.22))), Vector((0, -sin(.22), cos(.22))), (math.degrees(.22), 0, 0); P = lambda x, h, d: tuple(Vector((x, -.002, .050)) + u * h + v * d); sq = lambda w, d, c, h: [P(a, h, b) for a, _, b in rr(w, d, c, 0)]
    # case: two halves with a seam, the crank in front, the gears behind
    hull = lambda k: arc(.012, -.102, .113 * k, -72, 92, 7) + arc(-.146, -.112, .086 * k, 100, 262, 6); plate(hull(1), .150, (0, 0, 0), M.alu, 'x', .010); plate(hull(1.05), .008, (0, 0, 0), M.alu, 'x', .001)
    for z, y in ((.127, -.150), (.128, -.060), (-.050, -.218), (-.215, -.175), (-.120, -.018)): pin((-.012, y, z), (.012, y, z), .0095, M.alu, 8); nut((.012, y, z), (1, 0, 0), .0065, M.steel, .006); nut((-.012, y, z), (-1, 0, 0), .0065, M.steel, .006)
    for z in (.050, -.170): plate([(z - .020, -.180), (z + .020, -.180), (z + .012, -.2365), (z - .012, -.2365)], .030, (0, 0, 0), M.alu, 'x', .003); nut((.015, -.218, z), (1, 0, 0), .009, M.steel, .009); nut((-.015, -.218, z), (-1, 0, 0), .009, M.steel, .009)
    nut((.045, -.214, .010), (0, -1, 0), .010, M.brass, .008)
    # right: the clutch under a polished cover
    o = lambda k: arc(.012, -.102, .098 * k, -80, 84, 7) + arc(-.140, -.112, .070 * k, 96, 264, 5); L = lambda q, x: [(x, y, z) for z, y in q]; loft([L(o(1), .070), L(o(1), .092), L(o(.94), .100), L(o(.93), .100)], M.pol, (0, 1), 35); turn([(.066, .099), (.062, .108), (.056, .110), (0, .110)], (0, -.102, .012), (1, 0, 0), M.pol, 18, 25); [nut((.098, y, z), (1, 0, 0), .0058, M.steel, .005) for z, y in ((.088, -.144), (.087, -.056), (.012, -.012), (-.070, -.022), (-.146, -.050), (-.196, -.112), (-.146, -.172), (-.060, -.186), (.014, -.190))]
    with detail(): text('250', .036, G(.1105, -.102, .012), M.blk, 'x', .0010, bold=.0012); turn([(.0605, .1093), (.0590, .1108), (.0565, .1108)], (0, -.102, .012), (1, 0, 0), M.dark, 40)
    # left: magneto cover, the sprocket for the chain
    turn([(.092, .070), (.092, .092), (.086, .100), (.060, .102), (.056, .097), (0, .097)], (0, -.102, .012), (-1, 0, 0), M.pol, 20, 25); [nut((-.099, -.102 + .074 * sin(a), .012 + .074 * cos(a)), (-1, 0, 0), .0058, M.steel, .005) for a in (.4, 2.5, 4.6)]; nut((-.097, -.102, .012), (-1, 0, 0), .013, M.steel, .009)
    cog = [(-.150 + r_ * cos(i / 24 * TAU), -.112 + r_ * sin(i / 24 * TAU)) for i, r_ in enumerate([.040, .045] * 12)]; firm(plate(cog, .007, (-.106, 0, 0), M.steel, 'x', 0)); turn([(.030, .074), (.030, .100)], (0, -.112, -.150), (-1, 0, 0), M.dull, 12); nut((-.1095, -.112, -.150), (-1, 0, 0), .014, M.steel, .009)
    # kick start and gear pedal, each with its rubber
    pin((.098, -.140, -.130), (.128, -.140, -.130), .011, M.steel, 9); pipe([(.122, -.140, -.130), (.142, -.118, -.088), (.158, -.084, -.030), (.164, -.070, -.008)], .0078, M.steel, 7, 2, [1.3, 1, .9, 1], flat=.75); pin((.158, -.070, -.006), (.206, -.070, -.006), .0095, M.rubber, 8); pin((-.098, -.168, -.030), (-.122, -.168, -.030), .009, M.steel, 8); pipe([(-.118, -.168, -.030), (-.130, -.182, .030), (-.146, -.198, .088)], .0062, M.steel, 6, 2, flat=.75); pin((-.146, -.198, .092), (-.192, -.198, .092), .0085, M.rubber, 8)
    # the pot: thin fins, wider ones on the head, four long studs
    loft([sq(.122, .126, .02, -.030), sq(.122, .126, .02, .000)], M.alu, (0, 0)); pin(P(0, -.02, 0), P(0, .140, 0), .058, M.blk, 14, open=True); pin(P(0, .140, 0), P(0, .222, 0), .064, M.pol, 14, open=True)
    for i in range(12):
        head = i > 7; w = .180 if not head else .200; h = .010 + i * .0168 + .002 * head; firm(loft([sq(w, w * 1.03, .016, h), sq(w, w * 1.03, .016, h + (.0036 if not head else .0042))], M.blk if not head else M.pol, smooth=20))
    loft([sq(.110, .112, .03, .212), sq(.092, .094, .03, .226)], M.pol, (0, 1), 30); [bx(.0040, .022, .150 - abs(x) * .6, *P(x, .218, 0), M.pol, tip, 0) for x in (-.080, -.060, -.040, .040, .060, .080)]
    for a in (-1, 1):
        for b in (-1, 1): nut(P(a * .048, .200, b * .066), tuple(u), .0080, M.steel, .024)
    e = plug(P(.018, .220, .012), tuple(u + Vector((.12, 0, .1))), M); pipe([e, (.040, .304, .160), (.074, .296, .100), (.082, .190, -.050), (.066, .060, -.088), (.050, -.010, -.080)], .0038, M.rubber, 5, 2, None, (0, 0))
    # exhaust port with its finned nut: the pipe of the bike starts at (.05, .15, .16)
    pin(P(.020, .125, .050), (.058, .144, .180), .026, M.pol, 10, open=True); firm(turn([(.026, -.020), (.034, -.016), (.034, -.011), (.027, -.010), (.034, -.005), (.034, 0), (.027, .003), (.020, .003), (.019, -.010), (0, -.010)], (.0635, .140, .194), (.36, -.27, .90), M.hot, 14, 30))
    # carburettor behind, its drum of a filter, the throttle cable
    pin(P(0, .118, -.070), (0, .134, -.052), .019, M.dull, 9, open=True); bx(.052, .034, .008, 0, .134, -.046, M.dull, tip); turn([(.019, 0), (.019, .044), (.024, .046), (.024, .054)], (0, .134, -.050), (0, .03, -1), M.gold, 12); turn([(.017, .100), (.017, .150), (.020, .151), (.020, .164), (.008, .170), (0, .170)], (.002, 0, -.074), (0, 1, 0), M.gold, 10); turn([(.021, .116), (.021, .092), (.016, .086), (0, .086)], (0, 0, -.074), (0, 1, 0), M.gold, 10); nut((0, .086, -.074), (0, -1, 0), .007, M.brass, .007)
    turn([(0, 0), (.047, .001), (.050, .005), (.050, .105), (.047, .110), (0, .111)], (.012, .140, -.128), (-1, 0, 0), M.black, 16, 35); nut((-.099, .140, -.128), (-1, 0, 0), .008, M.steel, .007)
    with detail(): [turn([(.0503, x), (.0516, x + .003), (.0503, x + .006)], (.012, .140, -.128), (-1, 0, 0), M.zinc, 30) for x in (.018, .086)]; turn([(.0502, .036), (.0506, .037), (.0506, .076), (.0502, .077)], (.012, .140, -.128), (-1, 0, 0), M.label, 30)
    pipe([(.002, .168, -.074), (.010, .220, -.074), (.030, .285, -.030), (.032, .332, .026)], .0045, M.hose, 5, 2)
    bake('engineSingle', tris=3900)


# ------------------------------------------------------------------ two finned pots
@thing
def engineSputnip():
    M = Mats(biscuit=lambda: castalu(name='biscuit', color='#b3925c', rough=.6, metal=.45, wear=.3, worn='#d9c391', dirt=.8, dirt_color='#2a1a0e', blotch=.4), olive=lambda: paint(name='olive', color='#5d6236', wear=.3, dirt=.5), ivory=lambda: paint(name='ivory', color='#cfc3a0', wear=.12, dirt=.5))
    # case: two cast halves on two rails of folded steel
    half = [(.039, -.027), (.143, -.061), (.138, -.120), (.104, -.170), (.060, -.180)]; o = lambda k: [(x * k, -.105 + (y + .105) * k) for x, y in half + [(-x, y) for x, y in reversed(half)]]; loft([[(x, y, z) for x, y in o(k)] for k, z in ((.82, -.150), (1, -.122), (1, .108), (.82, .134))], M.alu, (1, 1), 35); plate(o(1.06), .010, (0, 0, -.007), M.alu, 'z', .0015)
    for x, y in ((.139, -.090), (.118, -.160), (0, -.033)):
        for s in ((1, -1) if x else (1,)): nut((s * x, y, -.001), (0, 0, 1), .0068, M.steel, .006)
    for z in (-.130, .130): loft([[(x, y, z + dz) for y, dz in ((-.196, -.020), (-.182, -.020), (-.182, .020), (-.196, .020), (-.196, .017), (-.186, .017), (-.186, -.017), (-.196, -.017))] for x in (-.170, .170)], M.pan, (1, 1)); [nut((s * .142, -.182, z), (0, 1, 0), .0085, M.steel, .009) for s in (-1, 1)]; [bx(.034, .030, .026, s * .088, -.168, z * .85, M.alu, r=.003) for s in (-1, 1)]
    turn([(.074, -.148), (.074, -.166), (.066, -.170), (.040, -.170), (.036, -.175), (.014, -.175), (.014, -.186), (0, -.186)], (0, -.110, 0), (0, 0, 1), M.dull, 18, 30); [nut((.058 * cos(a), -.11 + .058 * sin(a), -.170), (0, 0, -1), .0062, M.steel, .005) for a in [i * TAU / 6 for i in range(6)]]; turn([(.044, .130), (.036, .144), (.020, .146), (.020, .156)], (0, -.100, 0), (0, 0, 1), M.dull, 12)
    with detail(): text('2T', .036, G(-.1240, -.120, .060), M.alu, '-x', .0014, bold=.001)
    # pots: thick round fins like biscuits, burnt darker towards the head
    for s in (-1, 1):
        d = (s * sin(.32), cos(.32), 0); z = .02 * s; A = lambda h, q=0., w=0.: (s * .085 + d[0] * h + s * cos(.32) * q, -.06 + d[1] * h - sin(.32) * q, z + w)
        turn([(.060, .014), (.060, .026), (.046, .027)], A(0), d, M.alu, 12, 25); prof = [(.046, .026)]
        for i in range(8): h = .030 + i * .0215; R = .079 + (.005 if i % 2 else 0); prof += [(R - .002, h + .002), (R, h + .006), (R - .002, h + .010), (.047, h + .0145)]
        firm(turn(prof, A(0), d, M.biscuit, 14, 50)); turn([(.072, .200), (.074, .204), (.072, .212), (.052, .217), (.030, .228), (.018, .230), (.018, .236), (0, .236)], A(0), d, M.iron, 14, 35)
        for q in (-1, 1):
            for w in (-1, 1): acorn(A(.213, q * .040, w * .040), d, .0070, M.brass)
            bx(.0045, .016, .070, *A(.222, q * .022), M.iron, (0, 0, -s * math.degrees(.32)), 0)
        e = plug(A(.232), d, M); pipe([e, (e[0] * .80, .262, z - .030), (s * .062, .180, -.120), (s * .050, .020, -.152), (s * .040, -.060, -.140)], .0042, M.red, 5, 2, None, (0, 0))
        bx(.012, .040, .046, *A(.052, .060), M.hot, (0, 0, -s * math.degrees(.32)), .002); pipe([A(.052, .058), (s * .178, -.030, z + .012), (s * .200, -.080, .012), (s * .198, -.130, -.050), (s * .182, -.150, -.120), (s * .176, -.152, -.172)], .0185, M.hot, 9, 2, [1.1, 1, 1, 1, 1, 1], (0, 0)); mouth((s * .176, -.152, -.172), (0, 0, -1), .0185, M.hot, M.dark, 9, .003)
    # between them one carburettor, put on crooked, held by a clip and hope
    pipe([(-.070, .040, .020), (-.030, .032, .034), (.004, .026, .052), (.040, .030, .036), (.072, .040, .012)], .0175, M.alu, 8, 1, None, (0, 0)); c = Vector((.004, .024, .052)); d = Vector((.40, .76, .50)).normalized(); at = lambda h: tuple(c + d * h)
    turn([(.020, -.004), (.020, .022)], c, d, M.hose, 10); clip(at(.012), tuple(d), .020, M, side=(0, 0, 1)); turn([(.017, .020), (.017, .030), (.024, .034), (.024, .064), (.018, .070), (.018, .078)], c, d, M.brass, 12, 30); firm(turn([(.018, .076), (.024, .088), (.038, .100), (.046, .103), (.047, .107), (.044, .108), (.032, .098), (.018, .088)], c, d, M.brass, 14, 50)); turn([(.022, .089), (0, .089)], c, d, M.dark, 12)
    q = Vector((-.8, .1, .55)).normalized(); b = Vector(at(.046)) + q * .034; turn([(.016, -.022), (.018, -.018), (.018, .010), (.020, .011), (.020, .016), (.006, .019), (.005, .026), (0, .026)], b, d, M.brass, 10, 30); pin(at(.044), tuple(b), .008, M.brass, 6, open=True); pin(tuple(Vector(at(.052)) - q * .020), tuple(Vector(at(.052)) - q * .036), .0045, M.steel, 6); pipe([tuple(b + d * .024), tuple(b + d * .050 + q * .010), (-.050, .130, .125), (-.062, .080, .150), (-.066, .010, .146)], .0042, M.copper, 5, 2)
    with part('flywheel', 'spin', hinge=G(0, -.100, .165)):
        with made() as l:
            turn([(.030, -.012), (.081, -.014), (.085, -.011), (.085, .003), (.081, .005), (.078, .002), (.032, .001), (.028, .012), (.016, .013), (0, .013)], (0, 0, 0), (0, 0, 1), M.olive, 24, 35); nut((0, 0, .013), (0, 0, 1), .0125, M.steel, .010)
            for i in range(8):
                a = i / 8 * TAU; R = lambda r, t: (sin(a + t) * r, cos(a + t) * r); loft([[(*R(r, t), .000), (*R(r, t + .0035 / r), .000), (*R(r, t + .0035 / r), h), (*R(r, t), h)] for r, t, h in ((.032, 0, .016), (.052, .13, .020), (.077, .42, .018))], M.ivory, (1, 1), 50)
        shift(l, (0, -.100, .165))
    bake('engineSputnip', tris=4700)


# ------------------------------------------------------------------ runs on what the chip shop throws out
@thing
def engineFryer():
    import random; q = random.Random(7)
    M = Mats(cream=lambda: paint(name='cream', color='#b5a57a', tex='concrete_wall_003', size=.10, contrast=.35, rough=.5, bump=.4, wear=.5, worn='#6d6862', worn_metal=.6, dirt=.85, dirt_color='#2a1a0a', rust=.12), tan=lambda: paint(name='tan', color='#7d6a41', rough=.5, bump=.4, wear=.45, dirt=.8, rust=.12), maroon=lambda: paint(name='maroon', color='#6d2723', rough=.42, wear=.3, dirt=.55, worn='#8a857c', rust=.06), wire=lambda: steel(name='wire', color='#b5b2a8', rust=0, dirt=.5, wear=.1), fry=lambda: surface('fry', '#d9a53c', rough=.45, wear=.5, worn='#9a5a1c', worn_metal=0., wear_width=.004, dirt=.1, scratch=0, bump=.3), fat=lambda: surface('fat', '#7d5418', rough=.2, wear=0, dirt=.15, scratch=0, bump=.15, blotch=.6))
    # base with two feet rails, a barrel of a case, the block on it
    loft([rr(.360, .540, .02, -.290), rr(.360, .540, .02, -.268), rr(.330, .510, .02, -.262), rr(.300, .480, .02, -.236)], M.tan, (1, 1), 35).__setitem__('firm', 1); [nut((sx * .163, -.266, sz * .22), (0, 1, 0), .0115, M.steel, .012) for sx in (-1, 1) for sz in (-1, 0, 1)]
    turn([(.150, -.246), (.176, -.240), (.180, -.226), (.180, .226), (.176, .240), (.150, .246), (.146, .240), (.060, .240)], (0, -.100, 0), (0, 0, 1), M.cream, 22, 35); [turn([(.179, z - .009), (.188, z), (.179, z + .009)], (0, -.100, 0), (0, 0, 1), M.cream, 22, 60) for z in (-.150, 0, .150)]
    for i in range(10): a = i / 10 * TAU + .2; nut((.163 * cos(a), -.1 + .163 * sin(a), .243), (0, 0, 1), .0080, M.steel, .007)
    turn([(.056, .238), (.050, .254), (.030, .256), (.026, .268)], (0, -.100, 0), (0, 0, 1), M.iron, 14)
    for s in (-1, 1):
        for z in (-.150, 0, .150)[:3 if s > 0 else 2]: turn([(.040, .160), (.040, .184), (.034, .189), (0, .190)], (0, -.130, z + (.075 if s < 0 else 0)), (s, 0, 0), M.tan, 11, 30); nut((s * .189, -.130, z + (.075 if s < 0 else 0)), (s, 0, 0), .009, M.brass, .010)
    half = [(.128, -.010), (.120, .040), (.120, .088)]; loft([[(x, y, z) for x, y in half + [(-x, y) for x, y in reversed(half)]] for z in (-.235, -.075, .075, .235)], M.cream); plate([(-.134, -.246), (.134, -.246), (.134, .246), (-.134, .246)], .003, (0, .0895, 0), M.gasket, 'y', 0); bx(.268, .025, .492, 0, .1025, 0, M.tan, r=.003)
    for s in (-1, 1):
        for z in (-.225, -.075, .075, .225): nut((s * .118, .115, z), (0, 1, 0), .0100, M.steel, .011)
    with detail(): text('OIL ENGINE', .024, G(0, .050, .2355), M.cream, 'y', .0014, bold=.0008)
    # three pots with brass injectors, copper from the basket
    for i in range(3):
        z = -.160 + i * .150; turn([(.074, .114), (.074, .124), (.066, .126), (.063, .178), (.056, .192), (.030, .198), (.024, .204)], (-.045, 0, z), (0, 1, 0), M.tan, 14, 30); [nut((-.045 + .068 * cos(a), .124, z + .068 * sin(a)), (0, 1, 0), .0072, M.steel, .008) for a in (.6, 2.55, 3.75, 5.7)]
        turn([(.022, .202), (.022, .212), (.015, .214), (.012, .235), (0, .236)], (-.045, 0, z), (0, 1, 0), M.brass, 7, 30); pipe([(-.045, .230, z), (-.045, .252, z), (-.012, .258, z), (.036, .222, z * .95), (.056, .158, z * .92), (.100, .136, z * .9)], .0062, M.copper, 5, 2, None, (0, 0))
        for k in range(2): firm(turn([(.0645, .138 + k * .018), (.0725, .1425 + k * .018), (.0635, .147 + k * .018)], (-.045, 0, z), (0, 1, 0), M.tan, 14, 60))
    # the filter: a frying basket hooked over a drip pan, still full
    X, Y, W, H, D = .150, .196, .148, .128, .300; loft([rr(.130, .280, .02, .116, X, 0), rr(.142, .296, .02, .120, X, 0), rr(.146, .300, .02, .140, X, 0), rr(.140, .294, .02, .140, X, 0), rr(.134, .288, .02, .131, X, 0)], M.black, (0, 1), 40); wire = lambda a, b, r_=.0016: firm(pin(a, b, r_, M.wire, 3, open=True))
    P = lambda k, y: (X + k[0] * W / 2 * (.92 + .08 * (y - Y + H / 2) / H), y, k[1] * D / 2 * (.95 + .05 * (y - Y + H / 2) / H)); C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for j, y in enumerate((Y - H / 2 + .010, Y - .026, Y + .004, Y + .034, Y + H / 2)):
        for a, b in zip(C, C[1:] + C[:1]): wire(P(a, y), P(b, y), .0038 if j == 4 else .0016)
    for i in range(15): k = i / 7 - 1; [wire(P((s, k), Y - H / 2 + .010), P((s, k), Y + H / 2)) for s in (-1, 1)]
    for i in range(1, 7): k = i / 3.5 - 1; [wire(P((k, s), Y - H / 2 + .010), P((k, s), Y + H / 2)) for s in (-1, 1)]
    loft([rr(W * .92, D * .94, .01, Y - H / 2 + .012, X, 0), rr(W * .93, D * .95, .01, Y - .012, X, 0)], M.fat, (0, 1), 30)
    for i in range(30): l_ = .055 + q.random() * .045; w = .0095 + q.random() * .003; firm(bx(w, w, l_, X + q.uniform(-.045, .045), Y - .008 + q.random() * .046 * (1 - i % 3 * .3), q.uniform(-.095, .095), M.fry, (q.uniform(-28, 28), q.uniform(0, 180), q.uniform(0, 90)), 0))
    pipe([(X - .020, Y + H / 2, D / 2), (X - .016, Y + H / 2 + .006, D / 2 + .050), (X, Y + H / 2 + .008, D / 2 + .090)], .0042, M.wire, 5, 1); pipe([(X + .020, Y + H / 2, D / 2), (X + .016, Y + H / 2 + .006, D / 2 + .050), (X, Y + H / 2 + .008, D / 2 + .090)], .0042, M.wire, 5, 1); pipe([(X, Y + H / 2 + .008, D / 2 + .076), (X, Y + H / 2 + .009, D / 2 + .105), (X, Y + H / 2 + .006, D / 2 + .135)], .0115, M.bake, 8, 2, [.8, 1.1, .9])
    # fat that ran down the side
    for i in range(5): y = .072 - i * .018; z = .150 - i * .075; ball(.013, G(.1205, y, z), M.fat, (.35, .7, 2.4), 6, 4)
    # exhaust, starter tank, flywheels
    for z in (-.150, 0, .150): pipe([(-.112, .060, z), (-.150, .064, z), (-.188, .070, z - .010)], .022, M.hot, 8, 1, [1.2, 1, 1], (0, 0)); plate(oval(z, .040, z, .084, .020, 2), .010, (-.124, 0, 0), M.hot, 'x', 0); [nut((-.129, y, z), (-1, 0, 0), .0066, M.brass, .008) for y in (.036, .088)]
    pipe([(-.206, .072, .180), (-.206, .072, .168), (-.208, .074, 0), (-.208, .074, -.180), (-.206, .046, -.252), (-.204, -.030, -.284)], .031, M.hot, 10, 1, [.5, .95, 1, 1, 1, 1], (1, 0)); mouth((-.204, -.030, -.284), (0, -.95, -.35), .031, M.hot, M.dark, 10, .004)
    turn([(.020, -.206), (.046, -.200), (.053, -.186), (.053, -.052), (.046, -.038), (.020, -.032)], (-.206, 0, .150), (0, 1, 0), M.maroon, 14, 38).__setitem__('firm', 1); turn([(.018, -.036), (.018, -.016), (.012, -.014), (.012, -.002), (0, -.002)], (-.206, 0, .150), (0, 1, 0), M.brass, 9, 30); pipe([(-.206, -.020, .134), (-.204, -.006, .110), (-.180, .000, .090), (-.150, .014, .084), (-.118, .020, .080)], .005, M.copper, 5, 2, None, (0, 0))
    with detail(): [turn([(.0533, y), (.0546, y + .003), (.0546, y + .011), (.0533, y + .014)], (-.206, 0, .150), (0, 1, 0), M.zinc, 30) for y in (-.170, -.080)]
    [bx(.040, .008, .020, -.168, y, .150, M.pan, r=0) for y in (-.163, -.073)]
    firm(turn([(.186, -.250), (.190, -.254), (.190, -.297), (.162, -.300), (.150, -.286), (.056, -.286), (.050, -.302), (0, -.302)], (0, -.100, 0), (0, 0, 1), M.iron, 24, 30)); [nut((.034 * cos(i * TAU / 5), -.1 + .034 * sin(i * TAU / 5), -.302), (0, 0, -1), .009, M.steel, .007) for i in range(5)]
    def wheel():
        turn([(.160, -.019), (.182, -.021), (.187, -.017), (.187, .017), (.182, .021), (.160, .019), (.155, .010), (.155, -.010), (.160, -.019)], (0, 0, 0), (0, 0, 1), M.maroon, 28, 30); turn([(.032, -.018), (.036, -.014), (.036, .016), (.030, .022), (.014, .022), (.014, .028), (0, .028)], (0, 0, 0), (0, 0, 1), M.maroon, 14, 30)
        for i in range(6): a = i / 6 * TAU; R = lambda r, t: (sin(a + t) * r, cos(a + t) * r, 0); pipe([R(.030, 0), R(.070, .06), R(.115, .19), R(.159, .30)], .0135, M.maroon, 6, 1, [1.1, .9, .8, 1.05], (0, 0), .62, (0, 0, 1))
    spin('flywheel', (0, -.100, .285), wheel)
    bake('engineFryer', tris=4900)


run()
