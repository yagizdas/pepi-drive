import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Drinks, tins and packs. The game's axes: label side +z (Blender -y). What is left inside a glass is drawn by src/art/looks/drinks.js


# ------------------------------------------------------------------ prints
def face(*names):
    """the first of these Windows fonts there is, else Blender's own"""
    return next((p for p in ('C:/Windows/Fonts/' + n for n in names) if os.path.exists(p)), None)
BLACK, SERIF, HAND = face('ariblk.ttf', 'arialbd.ttf'), face('georgiab.ttf', 'timesbd.ttf'), face('segoescb.ttf', 'comicbd.ttf')


def ink(color, **k): return paper(color=color, **{**dict(wear=0, soft=0, bump=0, dirt=.18, blotch=.2, rough=.7), **k})


def lay(me, r, d, turn, mat):
    """a flat print (x, z, in front of y = 0) onto the wall: r: a number or r(z) of something round; None: a flat wall at distance d. turn: degrees round the thing"""
    bm = bmesh.new(); bm.from_mesh(me); X = [v.co.x for v in bm.verts]
    if r is not None:
        for x in np.arange(math.floor(min(X) / .003) * .003, max(X), .003): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(float(x), 0, 0), plane_no=(1, 0, 0), dist=1e-6)
        Z = [v.co.z for v in bm.verts]
        for z in np.arange(math.floor(min(Z) / .005) * .005, max(Z), .005): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, float(z)), plane_no=(0, 0, 1), dist=1e-6)      # so that it follows dents
    for v in bm.verts:
        x, y, z = v.co
        if r is None: v.co = (x, y - d, z)
        else: R = (r(z) if callable(r) else r); a = x / R; R += d - y; v.co = (R * sin(a), -R * cos(a), z)
    bm.transform(Matrix.Rotation(math.radians(turn), 4, 'Z')); bm.to_mesh(me); bm.free(); return put(bpy.data.objects.new('print', me), mat, detail=True)


def shape(pts, mat, r=None, d=.0004, turn=0):
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0: pts = pts[::-1]
    me = bpy.data.meshes.new('s'); me.from_pydata([(x, 0, z) for x, z in pts], [], [tuple(range(len(pts)))]); return lay(me, r, d, turn, mat)


def words(s, size, x, z, mat, r=None, d=.0008, turn=0, font=BLACK, tilt=0, bold=0.):
    o = apply(text(s, size, (x, 0, z), None, depth=.0001, rot=(90, -tilt, 0), font=font, bold=bold)); me = o.data.copy(); bpy.data.objects.remove(o); me.materials.clear(); return lay(me, r, d, turn, mat)


def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def oval(x, z, a, b=None, n=28): return [(x + a * cos(i / n * TAU), z + (b or a) * sin(i / n * TAU)) for i in range(n)]
def star(x, z, r1, r2, n, t=0): return [(x + (r2 if i % 2 else r1) * cos(i / n * PI + t), z + (r2 if i % 2 else r1) * sin(i / n * PI + t)) for i in range(n * 2)]


def sheet(r, z0, z1, wide, mat):
    """a paper label round a glass, seen from both sides"""
    return solid(lathe([(r, z0), (r, z1)], (0, 0, 0), mat, 'z', 14, rot=(0, 0, -90 - wide / 2), arc=wide), .0004, 1)


def everything(f):
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'part' in o]: warp(o, f)


def dents(*l, lift=0.):
    """[(x, y, z), how wide, how deep] ...: pressed in towards the middle. lift: prints stand off the wall that much more, or a corner of the dented wall comes through them"""
    for o in [o for o in bpy.data.objects if o.name.startswith('print')]: warp(o, lambda v: v + Vector((v.x, v.y, 0)).normalized() * lift)
    def f(v):
        for c, w, d in l:
            q = (v - Vector(c)).length / w
            if q < 1: k = d * (1 - q * q) ** 2; n = Vector((v.x, v.y, 0)); v = v - n.normalized() * k if n.length > .004 else v
        return v
    everything(f)


def by(n, axis): s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return s.outputs['xyz'.index(axis)]
def bands(*l):
    """coat: [from, to, colour] by height"""
    def f(n, c, r, m, k):
        z = by(n, 'z')
        for a, b, col in l: c = n.mix(n.mul(n.step(z, a - .0002, a + .0002), n.step(z, b - .0002, b + .0002, 1., 0.)), c, n.mix(.25, lin(col), n.mix(1., c, lin(col), 'MULTIPLY')))
        return c, r, m
    return f


# ------------------------------------------------------------------ food tins. The paper label and what swims in it come from the game
def tinplate(**k): return steel(**{**dict(color='#b4b3ac', rough=.36, wear=0, dirt=.35, scratch=.4, rust=.02), **k})


def lid_rings(mat, z, rs=(.041, .035, .029)):
    with detail(): [torus(r, .0009, (0, 0, z), mat, 'z', 36, 6) for r in rs]


def bent_lid(mat, r=.0455, turn=-111, at=(0, .0455, .058), curl=.10):
    """cut open and folded back, its underside to the front. The edge is ragged"""
    o = lathe([(0, 0), (.026, 0), (.028, .0012), (.036, .0012), (.038, 0), (r, 0)], (0, 0, 0), mat, 'z', 32); rnd = np.random.RandomState(4)
    apply(o)
    for v in o.data.vertices:
        if v.co.xy.length > r - .001: v.co.xy *= 1 + rnd.uniform(-.028, .012)
        v.co.y -= r; v.co.z += (v.co.y / r) ** 2 * curl * r
    solid(o, .0007); apply(o); o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'X')); return o


FOOT = [(0, -.0560), (.0465, -.0560), (.0480, -.0595), (.0505, -.0610), (.0535, -.0610), (.0548, -.0595), (.0545, -.0570), (.0515, -.0550)]


@thing
def tin():
    t = tinplate(); lathe(FOOT + [(.0515, .0550), (.0545, .0570), (.0548, .0595), (.0535, .0610), (.0505, .0610), (.0485, .0595), (.0470, .0565), (.041, .0562), (.040, .0575), (0, .0575)], (0, 0, 0), t, 'z', 32); lid_rings(t, .0575, (.034, .028))
    # the ring to pull it open, lying in the lid
    b = steel(color='#c6c5be', wear=0, dirt=.3); torus(.0100, .0016, (.003, .0215, .0605), b, 'z', 16, 6); slab([(-.0045, -.010), (.0045, -.010), (.0060, .008), (-.0060, .008)], .0016, (.002, .006, .0600), b, 'z', .0004, 1); cyl(.0036, .0022, (.0015, -.001, .0610), b, 'z', 10, .0004, bseg=1)
    with detail():
        for z in (-.018, -.006, .006, .018): torus(.0512, .0011, (0, 0, z), t, 'z', 40, 6)
        boxy((.0016, .003, .108), (.0, .0508, 0), t, r=.0004)
    finish('tin', tris=880, tex=288, q=74)


@thing
def tin_open():
    t = tinplate(rust=.02); lathe(FOOT + [(.0515, .0550), (.0545, .0570), (.0548, .0595), (.0535, .0610), (.0505, .0610), (.0490, .0590), (.0490, .0350)], (0, 0, 0), t, 'z', 32); bent_lid(t)
    # what is in it: the game colours it, and lays beans, fish or worse on top
    s = surface('sauce', color='#8c8c88', rough=.22, bump=.5, wear=0, dirt=.1, blotch=.5, scratch=0, tint=True); o = lathe([(.0495, .040)] + [(.0495 * k, .0415) for k in (.93, .75, .55, .33)] + [(0, .0415)], (0, 0, 0), s, 'z', 26, 60); lumps(o, .016, .0045, 3)
    with detail():
        for z in (-.018, -.006, .006, .018): torus(.0512, .0011, (0, 0, z), t, 'z', 40, 6)
    finish('tin_open', tris=880, tex=272, q=72, sharp=45)


@thing
def emptytin():
    t = tinplate(color='#a5a196', rust=.20, dirt=.5, rough=.45); k = .94
    lathe([(r * k, z * k) for r, z in FOOT] + [(.0484, -.030), (.0484, -.012), (.0484, .006), (.0484, .024), (.0484, .050), (.0512, .052), (.0515, .0545), (.0500, .056), (.0474, .055), (.0464, .050), (.0464, .010), (.0464, -.030), (.0455, -.050), (0, -.051)], (0, 0, 0), t, 'z', 28)
    bent_lid(tinplate(color='#b0ada3', rust=.14, dirt=.4), .043, -96, (.004, .043, .054), .16)
    # what is left of its label, stuck to the back and the side
    p = ink('#d9c9a2', dirt=.5, blotch=.6); q = ink('#b5532f', dirt=.45, blotch=.5)
    with detail():
        for z in (-.016, -.004, .008, .020): torus(.0481, .0011, (0, 0, z), t, 'z', 40, 6)
        shape([(-.030, -.040), (.018, -.041), (.013, -.022), (.021, -.008), (.004, .002), (.008, .018), (-.012, .013), (-.017, .031), (-.034, .034)], p, .0484, .0014, 75); shape([(-.030, -.034), (.010, -.036), (.006, -.022), (.012, -.012), (-.029, -.008)], q, .0484, .0018, 75)
    dents(((.043, -.026, .012), .034, .011), ((-.042, -.028, -.024), .026, .006), ((-.020, .046, .018), .028, .007)); finish('emptytin', tris=860, tex=256, q=70, sharp=45, cage=.004)


# ------------------------------------------------------------------ cans
def can(r, h0, h1, neck, print_, lid=None):
    """drawn aluminium: domed underneath, necked in, a rolled rim, a ring to pull"""
    alu = steel(color='#c4c5c4', rough=.28, wear=0, dirt=.22, scratch=.35); k = r / .0335; n = 10
    lathe([(0, h0 + .007), (.018 * k, h0 + .0055), (.0225 * k, h0 + .001), (.0245 * k, h0), (.0262 * k, h0 + .0012), (.0315 * k, h0 + .009)], (0, 0, 0), alu, 'z', 28)
    lathe([(.0315 * k, h0 + .009), (r, h0 + .014)] + [(r, h0 + .014 + (h1 - h0 - .034) * i / n) for i in range(1, n + 1)] + [(r * .965, h1 - .014), (neck, h1 - .005)], (0, 0, 0), print_, 'z', 40, 50)
    lathe([(neck, h1 - .005), (neck, h1 - .003), (neck + .0014, h1 - .0015), (neck + .0009, h1), (neck - .0006, h1), (neck - .0016, h1 - .0045), (neck - .003, h1 - .0052), (0, h1 - .0045)], (0, 0, 0), alu, 'z', 28)
    z = h1 - .0045; torus(.0062, .0011, (0, -.0055, z + .0016), alu, 'z', 14, 5); slab(rect(-.0036, .0036, -.004, .0055), .0012, (0, .0030, z + .0012), alu, 'z', .0003, 1); cyl(.0024, .0016, (0, .0045, z + .0020), alu, 'z', 8, .0004, bseg=1)
    with detail(): o = slab(oval(0, 0, .0068, .0092, 20), .0006, (0, .0115, z + .0001), alu, 'z', .0002, 1)


@thing
def sodacan():
    r = .0335; pr = dict(rough=.34, metal=.35, dirt=.18, scratch=.35, worn='#c8c8c4', wear=0); can(r, -.060, .0625, .0265, paint(color='#1f8f78', **pr)); I = lambda c: ink(c, rough=.36, metal=.25)
    lime, cream, dark, teal = I('#d3dc4e'), I('#f3ecd6'), I('#0f4a42'), I('#1f8f78')
    with detail():
        w = PI * r * .9995; pts = [(-w + 2 * w * i / 60, -.006 + .009 * sin(i / 60 * TAU * 2)) for i in range(61)]
        shape([(-w, -.0455), (w, -.0455)] + pts[::-1], lime, r); shape([(x, z + .0045) for x, z in pts] + [(x, z + .0018) for x, z in pts[::-1]], cream, r)
        for t in (0, 180):
            words('FLAT', .0285, .0012, .0182, dark, r, .0007, t, tilt=7); words('FLAT', .0285, 0, .0195, cream, r, .0011, t, tilt=7); words('NOW FLATTER', .0088, 0, -.0195, dark, r, .0008, t); words('LIME, MORE OR LESS', .0056, 0, -.0290, dark, r, .0008, t); words('33 cl', .0064, .018, -.0385, dark, r, .0008, t)
            for x, z, a in ((-.026, -.038, .0050), (-.0135, -.039, .0032), (-.034, -.026, .0028)): shape(oval(x, z, a, n=20), cream, r, .0007, t); shape(oval(x, z, a * .72, n=20), lime, r, .0010, t)
    dents(((.030, -.016, -.028), .020, .0040), ((-.026, .022, .012), .016, .0030), lift=.0005); finish('sodacan', tris=900, tex=384, nor=176, q=78)


@thing
def paniccan():
    r = .0292; can(r, -.080, .0815, .0235, paint(color='#26282e', rough=.38, metal=.35, dirt=.15, scratch=.3, worn='#c8c8c4', wear=0)); I = lambda c: ink(c, rough=.38, metal=.2); y, dark, red = I('#ead83c'), I('#1c1d22'), I('#cf3d24')
    with detail():
        w = PI * r * .9995; shape(rect(-w, w, -.0650, -.0610), y, r); shape(rect(-w, w, .0560, .0585), y, r); shape(rect(-w, w, -.0595, -.0580), red, r)
        for t in (0, 180):
            shape(star(0, .022, .0345, .0255, 14, .1), y, r, .0004, t); shape(oval(0, .022, .0185, .0215), dark, r, .0008, t)                    # somebody who has just had one
            for s in (-1, 1): shape(oval(s * .0078, .029, .0056, .0066, 20), y, r, .0011, t); shape(oval(s * .0078 + .0006, .0285, .0017, n=12), dark, r, .0014, t); shape([(s * .003, .0385), (s * .012, .0405), (s * .0125, .0390), (s * .004, .0368)], y, r, .0011, t)
            shape(oval(0, .0125, .0062, .0078, 20), red, r, .0011, t); shape(rect(-.0042, .0042, .0165, .0185), y, r, .0014, t)
            words('PANIC', .0212, 0, -.0265, y, r, .0008, t, tilt=5); words('DRINK FAST', .0085, 0, -.0425, y, r, .0008, t); words('250 ml of bad ideas', .0066, 0, -.0530, y, r, .0008, t, HAND)
    dents(((-.024, -.018, -.046), .020, .0032), ((.020, .022, .030), .016, .0026), lift=.0005); finish('paniccan', tris=860, tex=384, nor=176, q=74)


# ------------------------------------------------------------------ jars and glasses
@thing
def picklejar():
    # empty: the game puts in as many as are left
    lathe([(0, -.086), (.050, -.088), (.056, -.090), (.0625, -.086), (.0645, -.078), (.0645, .046), (.062, .056), (.0525, .069), (.0505, .073), (.0505, .080)], (0, 0, 0), glass(color='#b9cf9a', opacity=.30), 'z', 28)
    red = paint(color='#b8402c', wear=.15, worn='#b9b7b0', dirt=.25, rough=.35, rust=.10); lathe([(.0500, .074), (.0555, .0745), (.0565, .0760), (.0560, .0785), (.0560, .0930), (.0548, .0965), (.0525, .0975), (.0490, .0962), (.030, .0962), (.028, .0975), (0, .0980)], (0, 0, 0), red, 'z', 32)
    r = .0650; sheet(r, -.052, .022, 165, paper(color='#ece2c6', wear=0, dirt=.3, blotch=.35)); g, dk, cr, lt = ink('#3f6b2c'), ink('#24421a'), ink('#efe6cc'), ink('#8fae3f')
    with detail():
        ring(boxy((.0018, .0016, .0125), (0, -.0560, .0855), paint(color='#b8402c', wear=0, dirt=.1, rough=.35), r=.0006), 40)
        shape(rect(-.090, .090, .0080, .0195), g, r, .0008); shape(rect(-.090, .090, -.0500, -.0425), g, r, .0008); words('AUNT NOBODY\'S', .0092, 0, .0138, cr, r, .0012, font=SERIF); words('SOUR', .0205, 0, -.0045, dk, r, .0009); words('FINGERS', .0165, 0, -.0230, dk, r, .0009); words('not fingers', .0098, 0, -.0358, g, r, .0009, font=HAND); words('NET 7 PIECES', .0064, 0, -.0463, cr, r, .0012)
        for s in (-1, 1): x = s * .064; shape([(x + a * 1.0, z) for a, z in oval(0, -.017, .0080, .0215, 24)], g, r, .0009); shape(oval(x - .0012, -.015, .0052, .0170, 20), lt, r, .0012); [shape(oval(x - .0012 + (i % 2 * 2 - 1) * .0018, -.027 + i * .006, .0009, n=8), g, r, .0015) for i in range(5)]
    finish('picklejar', tris=900, tex=384, nor=176, q=80, sharp=45)


@thing
def jam():
    lathe([(0, -.051), (.036, -.053), (.041, -.055), (.0475, -.052), (.0500, -.045), (.0500, .026), (.0480, .032), (.0425, .037), (.0425, .046)], (0, 0, 0), glass(color='#e6d3d0', opacity=.26), 'z', 28)
    # a square of kitchen cloth over the lid, tied with string
    def check(n, c, r, m, k):
        for a in 'xy': c = n.mix(n.mul(n.step(n.math('ABSOLUTE', n.sub(n.math('FRACT', n.add(n.math('DIVIDE', by(n, a), .0150), .25)), .5)), .235, .265), .72), c, lin('#b8301f'), 'MULTIPLY')
        return c, r, m
    k = cloth(color='#efe6d2', own=.05, size=.06, bump=.2, wear=0, dirt=.12, coat=check); c = lathe([(0, .0640), (.030, .0635), (.0420, .0620), (.0462, .0575), (.0462, .0490), (.0452, .0462), (.0500, .0410), (.0560, .0340), (.0600, .0275)], (0, 0, 0), k, 'z', 36, 60); apply(c)
    for v in c.data.vertices:
        a = math.atan2(v.co.y, v.co.x); q = max(0, (.047 - v.co.z) / .020); f = 1 + q * (.055 * sin(a * 11) + .03 * sin(a * 4 + 1)); v.co.x *= f; v.co.y *= f; v.co.z += q * .0040 * abs(sin(a * 2)) * 1.4 - (v.co.z > .06) * .0006 * sin(v.co.x * 160)
    solid(c, .0009); s = cloth(color='#a98a5a', wear=0, dirt=.3); torus(.0462, .0014, (0, 0, .0462), s, 'z', 26, 5)
    for i, b in ((-1, .011), (1, .009)): tube([(0, -.0475, .0465), (i * .007, -.0520, .0510), (i * .0135, -.0525, .0465), (i * .006, -.0500, .0445), (0, -.0480, .0465)], .0010, s, 4, 3); tube([(0, -.0480, .0460), (i * .004, -.0560, .0400), (i * .008, -.0610, .0400 - b)], .0010, s, 4, 3)
    r = .0504; sheet(r, -.036, .014, 130, paper(color='#efe5cb', wear=0, dirt=.28, blotch=.3)); red, dk, gr = ink('#9c2438'), ink('#4a2a1c'), ink('#557a2c')
    with detail():
        for a, b, d in ((.0530, .0225, .0007), (.0518, .0213, .0010)): shape([(x, z - .011) for x, z in rect(-a, a, -b, b)], red if a > .052 else ink('#efe5cb'), r, d)
        words('JAM', .0205, 0, .0005, red, r, .0014, font=SERIF); words('traffic flavour', .0098, 0, -.0150, dk, r, .0014, font=HAND); words('A GOOD YEAR, PROBABLY', .0050, 0, -.0255, dk, r, .0014)
        for s in (-1, 1): x = s * .038; [shape(oval(x + a * .0036, -.006 + b * .0036, .0036, n=14), red, r, .0013 + i * .0002) for i, (a, b) in enumerate(((-1, 0), (1, 0), (0, -1.5), (-2, 1.5), (2, 1.5), (0, 1.5)))]; shape(star(x, .0045, .0062, .0020, 5, PI / 2), gr, r, .0028)
    finish('jam', tris=680, tex=328, nor=136, mrt=96, q=66, sharp=50)


@thing
def teaglass():
    # the tea is the game's
    def rim(n, c, r, m, k):
        x, y = by(n, 'x'), by(n, 'y'); R = n.math('SQRT', n.add(n.mul(x, x), n.mul(y, y))); a = n.math('FRACT', n.mul(n.math('ARCTAN2', y, x), 14 / TAU)); on = n.mul(n.step(R, .0470, .0474), n.step(n.math('ABSOLUTE', n.sub(a, .5)), .24, .27, 1., 0.)); on = n.math('MAXIMUM', on, n.mul(n.step(R, .0435, .0438), n.step(R, .0448, .0451, 1., 0.)))
        return n.mix(on, c, lin('#b3261d')), r, m
    p = china(color='#eee6d6', wear=0, dirt=.2, coat=rim); lathe([(0, -.0520), (.026, -.0520), (.027, -.0550), (.030, -.0550), (.031, -.0520), (.046, -.0485), (.0575, -.0440), (.0585, -.0428), (.0572, -.0424), (.046, -.0462), (.030, -.0490), (.0235, -.0490), (.0225, -.0500), (0, -.0500)], (0, 0, 0), p, 'z', 28)
    lathe([(0, -.0475), (.017, -.0480), (.0205, -.0495), (.0222, -.0480), (.0232, -.043), (.0268, -.032), (.0270, -.022), (.0232, -.006), (.0212, .006), (.0222, .020), (.0265, .038), (.0295, .0505)], (0, 0, 0), glass(color='#e9efe9', opacity=.16, rough=.04), 'z', 22)
    # a spoon across the saucer, a lump of sugar that nobody wanted
    s = steel(color='#c9c6bd', rough=.22, wear=0, dirt=.35); b = ball(.0085, (0, 0, 0), s, (1.45, 1, .32), 12, 8); h = tube([(.010, 0, .0008), (.026, 0, .0028), (.050, 0, .0040), (.068, 0, .0030)], .0014, s, 8, 4, radii=[1.4, 1, 1.1, 1.9])
    for o in (b, h): apply(o).data.transform(Matrix.Translation((-.031, -.0325, -.0425)) @ Matrix.Rotation(-.06, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'Z'))
    boxy((.0125, .0105, .0095), (-.0335, .0215, -.0418), surface('sugar', color='#efece4', rough=.95, bump=.8, wear=0, dirt=.08, scratch=0), (4, 9, 28), .0009, 1); finish('teaglass', tris=1250, tex=256, sharp=45)


# ------------------------------------------------------------------ packs
def cup_r(z): return .0405 + (z + .060) * .0150 / .122


def cup(level=None):
    p = paper(color='#ece2cb', wear=0, dirt=.22, rough=.6); y = ink('#e0992c', rough=.55); red, cr, dk = ink('#ad3319', rough=.55), ink('#f3ead2', rough=.55), ink('#4a2314', rough=.55)
    pts = [(0, -.0560), (.0370, -.0560), (.0378, -.0605), (.0402, -.0608)] + [(cup_r(z), z) for z in (-.058, -.02, .02, .0610)] + [(.0580, .0615), (.0594, .0635), (.0580, .0655), (.0556, .0655), (.0545, .0630)]
    lathe(pts + ([(.0545 - (.063 - level) * .123, level - .002)] if level is not None else []), (0, 0, 0), p, 'z', 32)
    w = PI * .0480
    with detail():
        for a, b, m in ((-.0500, -.0360, red), (-.0340, -.0315, red), (.0360, .0480, red)): lathe([(cup_r(a) + .0004, a), (cup_r(b) + .0004, b)], (0, 0, 0), m, 'z', 48)
        for t in (0, 180):
            shape(star(0, .004, .0440, .0375, 22), y, cup_r, .0006, t); words('5 MINUTE', .0148, 0, .0175, red, cup_r, .0010, t); words('NOODLE', .0190, 0, .0025, red, cup_r, .0010, t); words('minute 9 million', .0098, 0, .0420, cr, cup_r, .0009, t, HAND); words('JUST ADD WATER', .0068, 0, -.0430, cr, cup_r, .0009, t)
            shape([(-.0145, -.0125), (.0145, -.0125), (.0095, -.0225), (-.0095, -.0225)], dk, cup_r, .0010, t); [shape([(x + .0012 * sin(i * 1.3 + x * 300), -.0115 + i * .0012) for i in range(6)] + [(x + .0014 + .0012 * sin(i * 1.3 + x * 300), -.0115 + i * .0012) for i in range(5, -1, -1)], dk, cup_r, .0010, t) for x in (-.008, -.001, .006)]
    return p, y, red


def foil_print(z, y, red):
    with detail(): shape_ = lathe([(0, z), (.047, z)], (0, 0, 0), y, 'z', 40)


@thing
def noodlecup():
    p, y, red = cup(); f = paper(color='#e6dcc4', rough=.45, wear=0, dirt=.2); lathe([(.0590, .0640), (.0592, .0662), (.0560, .0668), (.0540, .0660), (0, .0655)], (0, 0, 0), f, 'z', 32); slab([(-.010, 0), (.010, 0), (.0075, .013), (-.0075, .013)], .0010, (0, -.0585, .0655), f, 'z', .0003, 1, rot=(158, 0, 0))
    with detail():
        lathe([(.0500, .0659), (0, .0659)], (0, 0, 0), y, 'z', 40); words_ = [text(s, k, (0, a, .0664), m, 'z', .0002, font=BLACK) for s, k, a, m in (('LIFT HERE', .0085, -.040, red), ('NOODLE', .0190, .0, red), ('5 minutes, or so', .0072, -.0175, red), ('BEEF-ISH', .0085, .021, red))]
    finish('noodlecup', tris=760, tex=352, nor=160, q=76)


@thing
def noodlecup_open():
    L = .047; p, y, red = cup(L); f = paper(color='#c9c7c0', rough=.35, metal=.5, wear=0, dirt=.2)
    # the foil peeled back, still hanging on at the far side
    o = lathe([(0, 0), (.020, 0), (.040, 0), (.0575, 0)], (0, 0, 0), f, 'z', 28); apply(o)
    for v in o.data.vertices: q = (.0575 - v.co.y) / .115; a = math.radians(-112) - q * 1.0; l = q * .110; v.co = Vector((v.co.x * (1 - .12 * q), .0560 + .055 * sin(q * 1.25) * .75, .0655 + .100 * sin(min(q, 1) * 1.45) * .85))
    solid(o, .0006)
    n = surface('noodle', color='#e2b85c', rough=.4, bump=.15, wear=0, dirt=.16, blotch=.3, scratch=0, dirt_color='#7a4216'); b = surface('broth', color='#a8672a', rough=.2, bump=.2, wear=0, dirt=.2, scratch=0); m = lathe([(.0512, L), (.047, L + .001), (.036, L + .004), (.022, L + .006), (.010, L + .006), (0, L + .006)], (0, 0, 0), b, 'z', 24, 60); lumps(m, .022, .004, 2)
    rnd = np.random.RandomState(7); up = lambda x, y: L + .0062 * max(0, 1 - (math.hypot(x, y) / .050) ** 2) + .001
    def strand(det, rad):
        a, r0 = rnd.uniform(0, TAU), rnd.uniform(.006, .030); cx, cy = rnd.uniform(-.014, .014, 2); w = rnd.uniform(.0015, .0035); P = []
        for i in range(13): t = a + i * .32; r = r0 + w * sin(i * 1.9); x, y_ = cx + r * cos(t), cy + r * sin(t); k = min(1, .0450 / max(1e-6, math.hypot(x, y_))); P.append((x * k, y_ * k, up(x * k, y_ * k) + (0 if det else .0028 * sin(i / 12 * PI))))
        tube(P, rad, n, 8 if det else 4, 3 if det else 1)
    with detail(): [strand(True, .0019) for _ in range(60)]
    finish('noodlecup_open', tris=820, tex=320, nor=160, mrt=96, q=68, sharp=50, cage=.005)


@thing
def milk():
    W, B, H = .0450, -.0650, .0650; blue = '#2f6c9c'; p = paper(color='#eeebdf', wear=.12, dirt=.22, rough=.5, coat=bands((-.0660, -.0440, blue), (-.0415, -.0395, blue), (.0655, .1040, blue)))
    V = [(-W, -W, B), (W, -W, B), (W, W, B), (-W, W, B), (-W, -W, H), (W, -W, H), (W, W, H), (-W, W, H), (-W, -.0022, .1060), (W, -.0022, .1060), (W, .0022, .1060), (-W, .0022, .1060), (-W, -.0022, .1280), (W, -.0022, .1280), (W, .0022, .1280), (-W, .0022, .1280), (.0200, 0, .1030), (-.0200, 0, .1030)]
    F = [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (6, 7, 11, 10), (8, 9, 13, 12), (10, 11, 15, 14), (12, 13, 14, 15), (9, 10, 14, 13), (11, 8, 12, 15), (5, 6, 16), (5, 16, 9), (6, 10, 16), (9, 16, 10), (7, 4, 17), (4, 8, 17), (7, 17, 11), (8, 11, 17)]      # the sides are folded in under the ridge
    me = bpy.data.meshes.new('carton'); me.from_pydata(V, [], F); o = put(bpy.data.objects.new('carton', me), p); apply(o); bevel(o, .0011, 2, 25)
    b, dk, pk, w = ink(blue, rough=.5), ink('#1f2c3a', rough=.5), ink('#e0a39a', rough=.5), ink('#f3f0e6', rough=.5)
    with detail():
        boxy((.0885, .0056, .0014), (0, 0, .1170), p, r=.0004)                                # where the ridge is pressed together
        for t in (0, 180):
            words('MILK', .0290, 0, .0470, b, None, W + .0005, t); words('was', .0170, .0275, .0285, dk, None, W + .0005, t, HAND, 8); words('FROM A COW, WE THINK', .0056, 0, -.0545, w, None, W + .0005, t)
            z = .000                                                                            # the cow
            shape(oval(0, z, .0165, .0205), w, None, W + .0004, t); shape(oval(-.0085, z + .0085, .0085, .0110), dk, None, W + .0006, t); shape(oval(0, z - .0140, .0180, .0115), pk, None, W + .0008, t)
            for s in (-1, 1): shape(oval(s * .0240, z + .0110, .0085, .0042), dk, None, W + .0004, t); shape(oval(s * .0070, z + .0050, .0026, .0034, 14), w if s < 0 else dk, None, W + .0010, t); shape(oval(s * .0068, z - .0130, .0022, .0032, 12), dk, None, W + .0011, t); shape([(s * .0080, z + .0170), (s * .0150, z + .0265), (s * .0135, z + .0160)], pk, None, W + .0004, t)
            shape([(.0075 * sin(q), z - .0195 - .0025 * cos(q)) for q in np.linspace(-1.2, 1.2, 9)] + [(.0068 * sin(q), z - .0185 - .0025 * cos(q)) for q in np.linspace(1.2, -1.2, 9)], dk, None, W + .0011, t)
        for t in (90, 270): words('1/2 LITRE', .0110, 0, .0440, b, None, W + .0005, t); words('SHAKE WELL.', .0090, 0, .0200, dk, None, W + .0005, t); words('IF IT SHAKES BACK,', .0062, 0, .0080, dk, None, W + .0005, t); words('PUT IT DOWN.', .0062, 0, -.0010, dk, None, W + .0005, t); words('best before: yes', .0095, 0, -.0230, b, None, W + .0005, t, HAND)
    finish('milk', tris=500, tex=416, nor=176, sharp=30)


@thing
def juicebox():
    X, Y, Z = .0345, .0220, .0500; orange = '#e2822a'; p = paper(color=orange, wear=.15, worn='#f0e6d0', dirt=.18, rough=.42, soft=.0008, coat=bands((.030, .0425, '#fff3da'))); boxy((X * 2, Y * 2, Z * 2), (0, 0, 0), p, r=.0013)
    for s in (-1, 1): slab([(-Y + .001, Z - .001), (Y - .001, Z - .001), (0, .0285)], .0012, (s * (X + .0004), 0, 0), p, 'x', .0004, 1)       # the ears, folded down and glued
    boxy((X * 2 - .001, .0085, .0011), (0, .0035, Z + .0003), p, r=.0003, seg=1)
    st = plastic(color='#efece2', wear=0, dirt=.15, coat=lambda n, c, r, m, k: (n.mix(n.step(n.math('ABSOLUTE', n.sub(n.math('FRACT', n.mul(n.add(by(n, 'z'), n.mul(by(n, 'y'), .8)), 110.)), .5)), .22, .26), c, lin('#c23a22')), r, m)); tube([(.0180, -.0115, .038), (.0195, -.0115, .0760), (.0212, -.0115, .0860), (.0270, -.0115, .0930), (.0440, -.0115, .1040)], .0030, st, 8, 4)
    y, dk, cr, rd, lf = ink('#f4b93c', rough=.45), ink('#8f2f14', rough=.45), ink('#fbf0d6', rough=.45), ink('#d6551f', rough=.45), ink('#4d7a34', rough=.45); d = Y + .0004
    with detail():
        cyl(.0052, .0006, (.0180, -.0115, Z + .0006), steel(color='#c9c6bd', wear=0), 'z', 16, 0)
        for t in (0, 180):
            words('JUICE-LIKE', .0098, 0, .0360, dk, None, d + .0002, t); shape(oval(0, -.0040, .0260, n=36), rd, None, d, t); shape(oval(0, -.0040, .0235, n=36), cr, None, d + .0002, t)                  # a slice of something round
            for i in range(9): a = i / 9 * TAU + .15; c = [(.0035 * cos(a), .0035 * sin(a))] + [(.0215 * cos(a + q), .0215 * sin(a + q)) for q in np.linspace(-.30, .30, 7)]; shape([(x, z - .0040) for x, z in c], y, None, d + .0004, t)
            shape([(.004, .0190), (.0140, .0270), (.0260, .0250), (.0170, .0170)], lf, None, d + .0006, t); words('a colour', .0135, 0, -.0385, cr, None, d + .0002, t, HAND)
        for t in (90, 270): words('0% FRUIT', .0068, 0, .0120, cr, None, X + .0004, t); words('100% BOX', .0068, 0, .0030, cr, None, X + .0004, t); shape(rect(-.0140, .0140, -.0390, -.0200), cr, None, X + .0004, t); [shape(rect(-.0120 + i * .0022, -.0120 + i * .0022 + (.0006, .0014, .0010)[i * 7 % 3], -.0370, -.0220), dk, None, X + .0007, t) for i in range(11)]
    finish('juicebox', tris=700, tex=384, nor=176, q=78)


@thing
def flask():
    a = scan('plastic_thermos', rot=(0, 0, 180), fit=('z', .290), at=(0, 0, 0)); apply(a); x = [v.co.x for v in a.data.vertices]; y = [v.co.y for v in a.data.vertices]; a.data.transform(Matrix.Translation((-min(x) - (max(y) - min(y)) / 2, 0, 0)))
    # the scan has a name on its cap: a plain disc with two rings goes over it
    top = [v.co for v in a.data.vertices if v.co.z > .135]; c = [(max(v[i] for v in top) + min(v[i] for v in top)) / 2 for i in (0, 1)]; z = max(v.z for v in top) + .0006; p = plastic(color='#cfc3a6', wear=0, dirt=.2)
    with detail(): lathe([(.0285, z), (.0275, z + .0004), (.0265, z), (.0150, z), (.0140, z + .0005), (.0130, z), (0, z)], (*c, 0), p, 'z', 40)
    finish('flask', tris=1200, tex=320)


# ------------------------------------------------------------------ the second chance. Its axis is the game's z, the needle to -z (Blender +y)
def second_chance(name, spent):
    br = brass(dirt=.4, wear=.2); r = rubber(color='#6e3a34' if spent else '#b32a22', dirt=.25, wear=0, rough=.6); st = steel(wear=0, dirt=.15); L = lambda pts, m, seg=20, sm=40: lathe([(a, -z) for a, z in pts], (0, 0, 0), m, 'y', seg, sm)
    L([(0, -.0660), (.0190, -.0660), (.0300, -.0560), (.0325, -.0420), (.0270, -.0240), (.0162, -.0085), (.0310, .0020), (.0425, .0140), (.0438, .0290), (.0380, .0480), (.0300, .0600)], glass(color='#f4dfe3', opacity=.27, rough=.04))
    B = [(.0335, .0890), (.0325, .0985), (.0420, .1070), (.0500, .1220), (.0518, .1390), (.0480, .1630), (.0380, .1820), (.0210, .1945), (0, .1978)]
    if spent: B = [(a, z if z < .100 else .100 + (z - .100) * .55) for a, z in B]
    b = L(B, r)
    if spent: warp(b, lambda v: v + Vector((0, 0, -.012 * math.exp(-((v.x - .006) ** 2 + (v.y + .130) ** 2) / .0012)))  if v.z > 0 else v)      # sucked flat and stays so
    L([(.0290, .0560), (.0372, .0580), (.0372, .0625), (.0345, .0650), (.0345, .0760), (.0365, .0780), (.0365, .0865), (.0320, .0900)], br)
    L([(.0165, -.0125), (.0215, -.0110), (.0215, -.0060), (.0165, -.0040)], br, 16); L([(.0040, -.0990), (.0063, -.0970), (.0065, -.0900), (.0150, -.0840), (.0162, -.0780), (.0262, -.0690), (.0315, -.0595), (.0220, -.0650)], br, 16); lathe([(.0024, .0970), (.0021, .1250), (.0016, .1400), (0, .1450)], (0, 0, 0), st, 'y', 8)
    for i in range(3): a = i * TAU / 3 + .5; tube([(cos(a) * p, -z, sin(a) * p) for p, z in ((.0350, .0660), (.0465, .0560), (.0510, .0240), (.0390, -.0140), (.0385, -.0480), (.0225, -.0700))], .0029, br, 4, 2)
    with detail():
        ring(boxy((.0014, .0085, .0012), (0, -.0820, .0366), br, r=.0003), 40, 'y')
    finish(name, tris=1600, tex=240, nor=144, mrt=96, q=72, sharp=45)


@thing
def serum(): second_chance('serum', False)


@thing
def serum_used(): second_chance('serum_used', True)


run()
