import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Batteries and radiators, written in the game's axes (y up, front +z). Batteries: + pole at +x. Radiators for the slot .62 x .42 x .08: filler neck at x .186 on top, hoses to -z, upper at x .186, lower at x -.186.

FRONT, BACK, UP, RIGHT, LEFT = (90, 0, 0), (-90, 0, 0), (0, 0, 0), (0, 90, 0), (0, -90, 0)


def save(name, tris=1300, tex=384, q=70, sharp=42): finish(name, tris=tris, tex=tex, nor=tex * 3 // 5, mrt=tex * 4 // 9, sharp=sharp, cage=.0035, q=q)


def bx(w, h, d, x, y, z, mat, r=.002, rot=(0, 0, 0), seg=2, **k): return boxy((w, d, h), G(x, y, z), mat, rot, r, seg, **k)
def bar(pts, w, x, mat, r=.002, seg=2): return slab([(-z, y) for z, y in pts], w, (x, 0, 0), mat, 'x', r, seg)                 # outline (z, y), w wide along x
def plate(pts, t, z, mat, r=.0008, holes=(), x=0., y=0.): return slab(pts, t, G(x, y, z), mat, 'y', r, 1, holes)                   # outline (x, y), looks to the front
def turn(prof, x, y, z, mat, rot=UP, seg=14): return lathe(prof, G(x, y, z), mat, seg=seg, rot=rot)
def hose(pts, r, mat, seg=8, res=4, smooth=True, closed=False): return tube([G(*p) for p in pts], r, mat, seg, res, closed, smooth)
def rr(w, h, r, n=4): return [(sx * (w / 2 - r) + r * cos(a0 + i / n * PI / 2), sy * (h / 2 - r) + r * sin(a0 + i / n * PI / 2)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, PI * 1.5)) for i in range(n + 1)]
def circ(r, n=24, x=0., y=0.): return [(x + r * cos(i / n * TAU), y + r * sin(i / n * TAU)) for i in range(n)]
def ink(color, **k): return paint(name='ink', **{**dict(color=color, wear=0, dirt=.3, scratch=.2, rough=.7, soft=0), **k})


def mesh(V, F, mat, **k):
    """corners in the game's axes, faces as they are"""
    me = bpy.data.meshes.new('m'); me.from_pydata([G(*v) for v in V], [], F); me.update(); o = bpy.data.objects.new('m', me); put(o, mat, **k)
    for p in me.polygons: p.use_smooth = True
    return o


def strip(pts, w, t, mat, z=0.):
    """a strap: a line of (x, y), w wide along z"""
    n = len(pts); V, F = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / l * t / 2, (b[0] - a[0]) / l * t / 2
        V += [(x + nx, y + ny, z + w / 2), (x + nx, y + ny, z - w / 2), (x - nx, y - ny, z - w / 2), (x - nx, y - ny, z + w / 2)]
    for i in range(n - 1):
        for k in range(4): F.append((i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k))
    F += [(3, 2, 1, 0), (n * 4 - 4, n * 4 - 3, n * 4 - 2, n * 4 - 1)]; o = mesh(V, F, mat); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=.7); return o


# ------------------------------------------------------------------ batteries
def bloom(*pts, r=.032, k=.85):
    """white-green crust of acid round the poles (x, z)"""
    def f(n, c, ro, me, m):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); a = 0.
        for x, z in pts:
            d = n.math('SQRT', n.add(n.math('POWER', n.math('ABSOLUTE', n.sub(s.outputs[0], x)), 2.), n.math('POWER', n.math('ABSOLUTE', n.sub(s.outputs[1], -z)), 2.))); a = n.math('MAXIMUM', a, n.step(n.add(d, n.mul(n.sub(m['mid'], .5), .05)), r * .5, r, 1., 0.))
        a = n.mul(n.mul(a, n.step(m['fine'], .3, .62, .3, 1.)), k); c = n.mix(a, c, n.mix(n.step(m['fine'], .4, .62), lin('#d9ddcd'), lin('#8fb5a2'))); return c, n.lerp(a, ro, .95), n.lerp(a, me, 0.)
    return f


def poles(x, y, z, top=.0265, foot=True):
    """+ is the thicker one, with the red ring"""
    lead = steel(name='lead', color='#66686b', rough=.55, metal=.7, dirt=.6, wear=.3, worn='#a9acae', bump=.5, coat=bloom((x, z), (-x, z), r=.0145, k=.75))
    for s, r, c in ((1, .0136, '#a32a1e'), (-1, .0118, '#202022')):
        turn([(0, -.006), (r + .0045, -.006), (r + .0045, .0005), (r + .001, .003), (r - .0008, top - .0025), (r - .003, top), (0, top)], s * x, y, z, lead, seg=12)
        if foot: turn([(r + .0015, .0), (r + .0085, -.001), (r + .009, .0025), (r + .006, .0045), (r + .0012, .0042)], s * x, y, z, rubber(name='ring', color=c, dirt=.3), seg=14)
        with detail(): ball(.0022, G(s * x + .003, y + top - .0008, z + .002), lead, (1.6, 1, .5), 8, 5)
    return lead


def mark(x, y, z, mat, s=1, size=.012):
    with detail():
        bx(size, .0016, size * .28, x, y, z, mat, 0)
        if s > 0: bx(size * .28, .0016, size, x, y, z, mat, 0)


def cap(x, y, z, mat, r=.0115, h=.010, seg=10):
    turn([(0, -.002), (r * 1.08, -.002), (r * 1.08, .0015), (r, .003), (r * .94, h - .001), (r * .8, h), (0, h)], x, y, z, mat, seg=seg)
    with detail(): bx(r * 1.3, .0022, r * .28, x, y + h, z, mat, .0004); bx(r * .28, .0022, r * 1.3, x, y + h, z, mat, .0004); cyl(.0013, .003, G(x + r * .5, y + h, z + r * .5), ink('#0b0a09'), 'z', 6, 0)


def label(w, h, x, y, z, color, lines, tone='#27201c', band=None, edge=.0035, wear=.0):
    """paper on the front and on the back, which is the side the player sees in his hands. lines: [(text, size, dy), ...]"""
    had = set(bpy.context.scene.collection.objects)
    p = paper(name='label', color=color, wear=0, dirt=.5, blotch=.35, soft=0, scratch=.5, worn='#8a7a60'); t = ink(tone)
    with detail():
        plate(rr(w, h, edge, 3), .0012, z + .0004, p, 0, x=x, y=y)
        if band: plate(rr(w - .004, band[1], .001, 1), .0006, z + .0010, ink(band[0]), 0, x=x, y=y + band[2])
        for s, k, dy, *c in lines: text(s, k, G(x, y + dy, z + .0013), ink(c[0]) if c else t, 'y', .0004, bold=k * .02)
    for o in set(bpy.context.scene.collection.objects) - had: copy(o, rot=(0, 0, 180))


def shell(w, y0, y1, d, mat, foot=.005, r=.004, x=0., fh=.016):
    """a moulded case with a ledge at its foot, by which it is held down"""
    a, b = d / 2 - foot, d / 2; return bar([(-b, y0), (b, y0), (b, y0 + fh), (a, y0 + fh + foot), (a, y1), (-a, y1), (-a, y0 + fh + foot), (-b, y0 + fh)], w, x, mat, r, 2)


def ribs(xs, y0, y1, z, mat, w=.006, both=True):
    with detail():
        for x in xs:
            for s in ((1, -1) if both else (1,)): bx(w, y1 - y0, .005, x, (y0 + y1) / 2, s * z, mat, .0014)


def seam(w, d, y, mat, t=.0035, r=.004):
    """a dark line round the top, where the lid was sealed with pitch"""
    with detail():
        for s in (1, -1): bx(w, .002, t, 0, y, s * (d / 2), mat, .0006); bx(t, .002, d, s * w / 2, y, 0, mat, .0006)


@thing
def batteryPebble():
    b = plastic(name='case', color='#74867e', rough=.6, wear=.15, worn='#a3b0a4', wear_width=.003, dirt=.5, bump=.3, blotch=.3); l = plastic(name='lid', color='#4a5852', rough=.55, wear=.35, worn='#8b978d', dirt=.6, coat=bloom((.045, 0), (-.045, 0), r=.026)); pitch = ink('#15120f', rough=.4)
    def sq(o, p=3.4, h=(.089, .064, .060)):
        for v in apply(o).data.vertices: c = v.co; k = sum((abs(a) / b) ** p for a, b in zip(c, h)) ** (-1 / p); v.co = c * k; v.co.z = max(v.co.z, -.0545)
        o.data.update(); return o
    o = sq(ball(1, (0, 0, 0), b, seg=28, rings=16)); o.location = G(0, -.0225, 0); apply(o)
    # seam of the two halves, a raised collar for the lid, three feet
    c = sq(ball(1, (0, 0, 0), b, seg=28, rings=4), 3.4, (.0905, .0655, .003)); c.location = G(0, -.012, 0); apply(c)
    slab(rr(.128, .070, .026, 5), .016, G(0, .036, 0), l, 'z', .003, 2); slab(rr(.134, .076, .028, 5), .005, G(0, .030, 0), pitch, 'z', .001, 1)
    for x in (-.055, .055): bx(.034, .012, .088, x, -.0745, 0, b, .004)
    poles(.045, .045, 0); red = bakelite(name='cap', color='#6b2a1c', dirt=.5, wear=.3)
    for x in (-.017, 0, .017): cap(x, .044, .014, red, .0078, .008, 9)
    turn([(0, 0), (.004, 0), (.004, .008), (.0025, .010), (.0025, .016), (0, .016)], .0, .043, -.021, brass(), seg=8)
    with detail():
        [copy(o, rot=(0, 0, 180)) for o in (text('PEBBLE', .021, G(0, -.034, .0632), b, 'y', .0016, bold=.0006), text('6 V', .016, G(0, -.056, .0605), b, 'y', .0016, bold=.0004))]; [bx(.09, .002, .003, 0, y, .0632, b, .0006) for y in (-.0185, )]; bx(.003, .002, .06, .024, .0445, 0, l, .0005); bx(.003, .002, .06, -.024, .0445, 0, l, .0005)
        for i in range(5):
            for s in (1, -1): bx(.004, .003, .062 - abs(i - 2) * .008, s * .088, -.045 + i * .009, 0, b, .001)
    mark(.0, .0445, -.0, l, -1, .001); save('batteryPebble', 1150, 336)


@thing
def batteryBrick():
    P = [(.095, -.045), (-.095, -.045)]; red = plastic(name='case', color='#833826', rough=.62, wear=.14, worn='#b47a60', wear_width=.002, dirt=.6, dirt_size=.08, bump=.35, blotch=.35); lid = plastic(name='lid', color='#5f2a1d', rough=.6, wear=.4, worn='#a06a50', dirt=.6, dust=.25, coat=bloom(*P)); pitch = ink('#14100d', rough=.35); w = cloth(name='strap', color='#a79568', dirt=.6)
    red0 = plastic(name='case0', color='#8c4230', rough=.62, wear=0, dirt=.5)
    shell(.256, -.100, .040, .184, red); bx(.265, .021, .183, 0, .0495, 0, lid, .0035); bx(.258, .004, .176, 0, .0385, 0, pitch, .0005); seam(.244, .164, .0602, pitch)
    bx(.200, .005, .034, 0, .0615, .045, lid, .002)                                               # a ridge with the caps
    yel = bakelite(name='cap', color='#c08a26', rough=.4, wear=.25, worn='#e0c890', dirt=.5)
    for i in range(6): cap(-.075 + i * .03, .0635, .045, yel)
    poles(.095, .060, -.045); mark(.058, .0602, -.045, lid, 1); mark(-.058, .0602, -.045, lid, -1)
    # ribs at the ends, strap from lug to lug, held by a rivet
    for s in (1, -1):
        bx(.007, .030, .052, s * .130, .012, 0, red, .002)
        for z in (-.066, -.044, .044, .066): bx(.007, .108, .008, s * .1275, -.024, z, red0, .002)
        cyl(.0065, .003, G(s * .1375, .012, 0), steel(rust=.3), 'x', 8, .0008)
    strip([(-.1355, .002), (-.1365, .030), (-.1365, .054), (-.128, .067), (-.095, .0705), (-.045, .078), (0, .081), (.045, .077), (.095, .0695), (.128, .067), (.1365, .054), (.1365, .030), (.1355, .002)], .024, .0024, w)
    with detail(): [bx(.008, .002, .024, x, .0795, 0, w, .0006, (0, 0, 0)) for x in (-.012, .012)]
    label(.150, .074, 0, -.022, .087, '#d6c79c', [('BRICK', .032, .013, '#d9cba4'), ('12 VOLT  54 Ah', .0135, -.0165)], band=('#3f2219', .036, .014)); save('batteryBrick', 1250, 384, 66)


@thing
def batteryOxtwin():
    P = [(.17, .06), (-.17, .06), (.052, .06), (-.052, .06)]; g = plastic(name='case', color='#35423a', rough=.6, wear=.12, worn='#7c8676', wear_width=.002, dirt=.55, dirt_color='#5b4a33', bump=.3, blotch=.3); y = plastic(name='lid', color='#a97c2c', rough=.55, wear=.15, worn='#d0b57a', dirt=.6, dirt_size=.08, coat=bloom(*P)); irn = steel(name='yoke', color='#5c5954', rough=.6, metal=.6, rust=.3, dirt=.5, wear=.1, worn='#85817a'); blk = bakelite(name='cap', color='#1d1a18', wear=.3); lead = poles(.17, .080, .06); g0 = plastic(name='case0', color='#45544a', rough=.6, wear=0, dirt=.5)
    for s in (1, -1):
        c = shell(.207, -.112, .060, .222, g, x=s * .109); bx(.211, .021, .222, s * .109, .0705, 0, y, .004); bx(.205, .004, .216, s * .109, .0585, 0, ink('#14100d'), .0005); ribs([s * .109 + k * .034 for k in (-2, -1, 1, 2)], -.030, .050, .1065, g0, .008); ribs([s * .109 + k * .034 for k in (-2, -1, 0, 1, 2)], -.088, -.062, .1065, g0, .008)
        for k in (-1, 0, 1): cap(s * .109 + k * .052, .080, -.045, blk, .0135, .010, 10)
        with detail(): bx(.172, .002, .046, s * .109, .0805, -.045, y, .0008); text('OX', .040, G(s * .109, .009, .1075), plastic(name='ox', color='#8c9780', wear=0, dirt=.3), 'y', .0016, bold=.001)
        mark(s * .13, .0812, .06, y, s, .014); mark(s * .082, .0812, .06, y, -s, .014)
        # the short bridge between the two
        turn([(0, 0), (.0135, 0), (.012, .018), (0, .018)], s * .045, .078, .06, lead, seg=10)
        # yoke: ends of the iron strap that keeps the pair together
        for z in (1, -1): bolt(G(s * .2155, -.046, z * .096), 'x' if s > 0 else '-x', .006, irn)
    bx(.122, .008, .026, 0, .0975, .06, copper(name='bridge', dirt=.6, coat=bloom((.045, .06), (-.045, .06), r=.03)), .002); [bolt(G(s * .045, .101, .06), 'z', .006, irn, washer=False) for s in (1, -1)]
    for z in (1, -1): bx(.434, .026, .003, 0, -.046, z * .1085, irn, .0008)
    for s in (1, -1): bx(.003, .026, .218, s * .2155, -.046, 0, irn, .0008); bx(.030, .004, .040, s * .160, .083, -.004, irn, .001); [bolt(G(s * .160, .085, -.004 + k * .013), 'z', .0042, irn, washer=False) for k in (1, -1)]
    # the long handle: steel rod, rubber hose over its middle
    hose([(-.160, .083, -.004), (-.160, .118, -.004), (-.146, .138, -.004), (-.110, .143, -.004), (.110, .143, -.004), (.146, .138, -.004), (.160, .118, -.004), (.160, .083, -.004)], .0055, irn, 8, 3); hose([(-.105, .143, -.004), (0, .1445, -.004), (.105, .143, -.004)], .0115, rubber(name='grip', dust=.3), 10, 4); save('batteryOxtwin', 1400, 384, 62)


@thing
def batteryPickle():
    wd = timber(name='tray', color='#a07748', grain='x', dirt=.35, wear=.4); w2 = timber(name='sides', color='#b98c55', grain='x', dirt=.35); br = brass(name='lid', dirt=.6, wear=.3, coat=bloom((.108, 0), (0, 0), (-.108, 0), r=.018, k=.6)); cop = copper(); st = steel(color='#77736c', rust=.25, wear=.1)
    brine = plastic(name='brine', color='#a5a650', rough=.35, wear=0, dirt=0, scratch=0, blotch=.4, bump=.05); pic = plastic(name='gherkin', color='#47601f', rough=.4, wear=.0, dirt=.2, scratch=0, blotch=.7, bump=1.4); gl = glass('jar', '#cfdcc8', .26, .06)
    for i in range(3): bx(.338, .016, .0625, 0, -.100, (i - 1) * .0645, wd, .002, seg=1)
    for z in (1, -1): bx(.340, .052, .013, 0, -.068, z * .0905, w2, .002, seg=1)
    for s in (1, -1):
        bx(.013, .052, .167, s * .1635, -.068, 0, timber(name='ends', color='#ad8350', grain='y', dirt=.35), .002, seg=1)
        for z in (1, -1): plate([(-.012, -.026), (.012, -.026), (.012, .024), (-.012, .024)], .0016, z * .0975, st, .0005, x=s * .156, y=-.068)
        with detail(): [cyl(.003, .003, G(s * .156, -.068 + k * .015, z * .0985), st, 'y', 8, .0006) for k in (1, -1) for z in (1, -1)]
    import random; rnd = random.Random(4)
    for j in range(3):
        x = (j - 1) * .108; turn([(0, -.090), (.034, -.090), (.036, -.086), (.036, .018), (0, .018)], x, 0, 0, brine, seg=14)
        for i in range(5): a = i / 5 * TAU + j * .5 + .4; bend = rnd.uniform(-9, 9); lumps(ball(.0135, G(x + .0305 * cos(a), -.036 + rnd.uniform(-.008, .008), .0305 * sin(a)), pic, (.95, .95, 3.2), 8, 7, (bend, bend * .5, 0)), .012, .0012, i + j)
        turn([(.030, -.0915), (.042, -.0905), (.0465, -.085), (.0465, .024), (.044, .034), (.0385, .040), (.0385, .046)], x, 0, 0, gl, seg=18)
        turn([(.0415, .043), (.0425, .044), (.0425, .063), (.040, .0665), (.034, .0675), (.032, .066), (0, .066)], x, 0, 0, br, seg=18)
        with detail(): [bx(.0016, .013, .0022, x + .0428 * cos(a), .052, .0428 * sin(a), br, 0, (0, 0, -math.degrees(a) + 90)) for a in [k / 30 * TAU for k in range(30)]]
        cyl(.0062, .026, G(x, .078, -.004), cop, 'z', 8, .001); cyl(.0095, .005, G(x, .0695, -.004), br, 'z', 6, .0006); cyl(.0088, .004, G(x, .080, -.004), br, 'z', 6, .0006)
    for s in (1, -1): bx(.050, .0035, .018, s * .119, .069, .0155, cop, .0008, (0, 0, -s * 60)); bx(.026, .0035, .026, s * .13, .0692, .035, cop, .001)
    poles(.13, .0725, .035, .026)
    for i, c in ((0, '#a63324'), (1, '#35597c')): x = (i - 1) * .108; hose([(x, .0845, -.004), (x + .016, .088, -.007), (x + .054, .100, -.016), (x + .092, .088, -.007), (x + .108, .0845, -.004)], .0042, plastic(name='wire', color=c, dirt=.4), 6, 3)
    save('batteryPickle', 1300, 336, 52)


@thing
def batterySliver():
    P = [(.11, -.06), (-.11, -.06)]; w = plastic(name='shell', color='#b9b9ad', rough=.42, wear=.2, worn='#f0f0ea', dirt=.45, dirt_color='#4a3d2e', blotch=.2, bump=.1, coat=bloom(*P, r=.026)); t = rubber(name='gasket', color='#2b6f69', dirt=.3, dust=.1); k = plastic(name='dark', color='#22272a', wear=.2); st = steel()
    slab(rr(.292, .212, .022, 5), .030, G(0, -.0275, 0), w, 'z', .006, 3); slab(rr(.292, .212, .022, 5), .027, G(0, .0035, 0), w, 'z', .006, 3); slab(rr(.300, .220, .025, 5), .0065, G(0, -.0118, 0), t, 'z', .0015, 1)
    for s in (1, -1):
        bx(.030, .010, .190, s * .100, -.0405, 0, k, .003)                                      # rubber runners
        for z in (1, -1): turn([(0, .0), (.0085, 0), (.0085, .004), (.006, .0055), (0, .0055)], s * .127, .0155, z * .086 if z > 0 else -.096, st, seg=8)
        bx(.012, .020, .110, s * .1475, .003, 0, k, .004)
    slab(rr(.110, .150, .010, 3), .003, G(-.0, .0175, .018), w, 'z', .001, 1)
    # window with four lamps, two of them tired
    slab(rr(.108, .042, .006, 3), .0045, G(0, .0195, .062), k, 'z', .0012, 1)
    with detail():
        for i, c in enumerate(('#93dcc0', '#8ad3b8', '#6fae9b', '#2f4a45')): bx(.018, .002, .024, -.036 + i * .024, .0216, .062, ink(c, dirt=.1, rough=.25), .0005)
        text('SLIVER', .022, G(0, .0192, .020), ink('#23605b'), 'z', .0004, bold=.0008); text('SEALED CELL  12 V', .0085, G(0, .0192, -.002), ink('#33383a'), 'z', .0004)
        for i in range(9): bx(.004, .003, .040, -.032 + i * .008, .0188, -.034, k, .0008)
        for i in range(11): [bx(.010, .010, .003, -.100 + i * .020, -.028, s * .1062, w, .001) for s in (1, -1)]
    mark(.078, .0170, -.06, ink('#a32a1e'), 1); mark(-.078, .0170, -.06, k, -1)
    poles(.11, .020, -.06); save('batterySliver', 1000, 368, 68)


@thing
def batteryVault():
    P = [(.17, -.05), (-.17, -.05)]; b = castiron(name='case', color='#30363a', rough=.55, metal=.15, rust=.05, wear=.2, worn='#73787a', dirt=.5, dirt_color='#54442e', bump=.35); l = plastic(name='lid', color='#262b2e', rough=.5, wear=.35, worn='#7f8586', dirt=.45, dust=.08, coat=bloom(*P)); o = rubber(name='seal', color='#c8692a', dirt=.4, dust=.1, worn='#e0a070'); st = steel(rust=.2, dirt=.5); br = brass()
    bx(.412, .134, .208, 0, -.030, 0, b, .010, seg=3); bx(.424, .010, .222, 0, .0425, 0, o, .003); bx(.418, .024, .214, 0, .056, 0, l, .008, seg=3); bx(.36, .006, .160, 0, .068, 0, l, .003)
    for i in range(9):
        x = -.16 + i * .04
        for s in (1, -1):
            if s > 0 and abs(i - 4) < 2: continue
            bx(.013, .104, .009, x, -.029, s * .1055, b, .003)
    for s in (1, -1):
        for z in (1, -1): bx(.030, .014, .030, s * .188, -.0925, z * .088, rubber(), .003); bx(.028, .120, .028, s * .1975, -.030, z * .097, st, .003); [bolt(G(s * .1975, y, z * .1105), '-y' if z > 0 else 'y', .0055, st, washer=False) for y in (.012, -.072)]
        # latches over the seal
        for x in (.095, -.095): bx(.024, .036, .006, x, .040, s * .1115, st, .0015); hose([(x - .013, .050, s * .113), (x - .013, .066, s * .108), (x + .013, .066, s * .108), (x + .013, .050, s * .113)], .0022, st, 6, 2, False)
    # the lock on the front
    turn([(0, 0), (.036, 0), (.036, .004), (.031, .008), (.029, .007), (0, .007)], 0, -.026, .103, st, FRONT, 22); turn([(0, 0), (.014, 0), (.0125, .010), (0, .011)], 0, -.026, .1095, br, FRONT, 14); [turn([(0, 0), (.0042, 0), (.003, .003), (0, .003)], .0215 * cos(a), -.026 + .0215 * sin(a), .110, br, FRONT, 6) for a in (.8, 2.35, 3.95, 5.5)]
    with detail(): bx(.0026, .009, .003, 0, -.029, .1205, ink('#0a0908'), 0); cyl(.003, .003, G(0, -.0235, .1205), ink('#0a0908'), 'y', 8, 0); text('VAULT', .026, G(0, .071, .008), ink('#c9c3ae'), 'z', .0006, bold=.001); text('12 V  190 Ah', .010, G(0, .071, .034), ink('#a9a490'), 'z', .0006)
    slab(rr(.120, .034, .005, 3), .005, G(0, .0725, .062), plastic(name='dark', color='#101416', rough=.25, wear=0), 'z', .001, 1)
    with detail(): [bx(.014, .002, .020, -.044 + i * .022, .0750, .062, ink(c, dirt=.1, rough=.25), .0004) for i, c in enumerate(('#93dcc0', '#93dcc0', '#8ad3b8', '#7cc4aa', '#33504a'))]
    for s in (1, -1): bx(.018, .012, .024, s * .055, .075, -.04, st, .002)
    hose([(-.055, .077, -.04), (-.055, .100, -.04), (-.044, .1085, -.04), (.044, .1085, -.04), (.055, .100, -.04), (.055, .077, -.04)], .0062, st, 8, 2); mark(.135, .0712, -.05, ink('#a32a1e'), 1); mark(-.135, .0712, -.05, ink('#8a8f90'), -1); poles(.17, .068, -.05); save('batteryVault', 1400, 376, 62)


@thing
def batteryForklift():
    Y = paint(name='tray', color='#a5782a', rough=.6, rust=.33, wear=.24, wear_width=.003, dirt=.5, blotch=.25, bump=.3); irn = steel(name='iron', color='#5c5852', rough=.6, metal=.6, rust=.3, dirt=.6, wear=.1, worn='#85817a'); cx, cz = (-.138, 0, .138), (.054, -.054); P = [(x + s * .035, z) for x in cx for z in cz for s in (1, -1)]
    cell = plastic(name='cell', color='#302e2c', rough=.6, wear=.3, worn='#7a766e', dirt=.6, dust=.3, coat=bloom(*P, r=.026)); lead = poles(.172, .080, .03, .0285)
    # a welded steel tray: walls with a rolled rim, corner straps, holes for the forks, runners
    for s in (1, -1):
        bx(.440, .170, .006, 0, -.026, s * .114, Y, .001); bx(.006, .170, .224, s * .217, -.026, 0, Y, .001); hose([(-.217, .059, s * .114), (.217, .059, s * .114)], .0072, Y, 8, 1, False); hose([(s * .217, .059, -.114), (s * .217, .059, .114)], .0072, Y, 8, 1, False); bx(.030, .012, .222, s * .14, -.114, 0, irn, .002)
        for z in (1, -1): bx(.034, .166, .005, s * .2015, -.028, z * .1185, Y, .001); [bolt(G(s * .2015, y, z * .121), '-y' if z > 0 else 'y', .0062, irn, washer=False) for y in (.032, -.086)]
        with detail():
            for x in (-.085, .085): bx(.092, .026, .003, x, -.080, s * .1172, ink('#0b0a09'), .001); bx(.104, .004, .005, x, -.0645, s * .1172, Y, .001)
        hose([(s * .219, .030, -.034), (s * .2255, .055, -.034), (s * .2265, .072, -.018), (s * .2265, .072, .018), (s * .2255, .055, .034), (s * .219, .030, .034)], .0052, irn, 8, 2)
    bx(.430, .008, .222, 0, -.105, 0, irn, .001); vent = [bakelite(name='cap', color='#b07c28', wear=.3, worn='#e0c890'), bakelite(name='capr', color='#84291d', wear=.3)]
    for i, x in enumerate(cx):
        for j, z in enumerate(cz): bx(.134, .140, .105, x, -.018, z, cell, .004); bx(.116, .006, .088, x, .0535, z, cell, .002); cap(x, .056, z, vent[(i + j) % 3 == 1], .0135, .014, 10)
    # lead bridges from cell to cell
    def post(x, z): turn([(0, -.004), (.017, -.004), (.0135, .003), (.0120, .026), (0, .026)], x, .057, z, lead, seg=9)
    for a, b in (((-.104, .054), (-.034, .054)), ((.034, .054), (.104, .054)), ((-.104, -.054), (-.034, -.054)), ((.034, -.054), (.104, -.054))): bx(.094, .011, .022, (a[0] + b[0]) / 2, .085, a[1], lead, .003); post(*a); post(*b)
    for s in (1, -1): post(s * .172, -.03); post(s * .172, .03)
    bx(.022, .011, .040, -.172, .083, -.045, lead, .003)
    hose([(.172, .092, -.03), (.180, .102, -.020), (.196, .098, .040), (.196, .086, .100), (.190, .050, .1290), (.184, .010, .1290)], .0078, plastic(name='cable', color='#80291f', dirt=.6, wear=.2), 8, 3); turn([(0, 0), (.011, 0), (.011, .018), (0, .018)], .172, .078, -.03, copper(), seg=8)
    with detail(): text('LIFT 12 V', .036, G(0, .016, .1176), ink('#1d1813'), 'y', .0006, bold=.001); text('750 Ah', .022, G(0, -.022, .1176), ink('#1d1813'), 'y', .0006, bold=.0004); text('ACID', .026, G(0, .010, -.1176), ink('#1d1813'), '-y', .0006, bold=.001)
    save('batteryForklift', 1300, 368, 54)


@thing
def batteryCells():
    A = castalu(name='alu', color='#8f918f', metal=.8, dirt=.55, wear=.35, rough=.5); E = castalu(name='ends', color='#4a4d4e', metal=.4, dirt=.5, wear=.4); O = plastic(name='orange', color='#d0601f', dirt=.45, wear=.25, worn='#eaa070'); K = plastic(name='box', color='#24272b', dirt=.4, dust=.3); st = steel(rust=.1)
    # an extruded case: its cooling ribs are its outline
    p = [(.100, .028)]
    for i in range(8): x = .092 - i * .0245; p += [(x, .044), (x - .009, .044), (x - .0105, .033), (x - .023, .033)]
    p = p[:-2] + [(-.100, .028)]; side = [q for i in range(4) for q in ((.100, -.0485 + i * .021), (.1065, -.0475 + i * .021), (.1065, -.0425 + i * .021), (.100, -.0415 + i * .021))]
    bar(p + [(-z, y) for z, y in side[::-1]] + [(-.100, -.055), (.100, -.055)] + side, .376, 0, A, 0, 1)
    for s in (1, -1):
        bx(.350, .012, .030, 0, -.057, s * .080, E, .002)
        o = bx(.013, .106, .214, s * .1905, -.008, 0, E, .005); [bolt(G(s * .197, y, z), 'x' if s > 0 else '-x', .0048, st, washer=False) for z in (-.090, 0, .090) for y in (-.050, .034)]
    # control box with a screwed lid, three lamps
    bx(.170, .022, .096, -.045, .051, .024, K, .004); bx(.152, .005, .080, -.045, .0635, .024, K, .0015)
    with detail():
        [cyl(.0042, .003, G(x, .0665, z), st, 'z', 8, .0006) for x in (-.112, .022) for z in (-.008, .056)]; [bx(.012, .002, .006, -.070 + i * .020, .0665, .044, ink(c, rough=.25, dirt=.1), .0004) for i, c in enumerate(('#7cc4aa', '#8d3626', '#7cc4aa'))]; text('CELL PACK', .020, G(-.045, .0667, .026), ink('#b9b7ac'), 'z', .0005, bold=.0005)
    # orange plugs and the thick cables behind them
    for x, y in ((-.130, 0), (-.070, .0)):
        turn([(0, .030), (.0185, .030), (.0185, .044), (.0155, .047), (.0155, .050), (.0175, .052), (.0175, .062), (.012, .070), (0, .071)], x, 0, -.066, O, seg=12)
    hose([(-.130, .064, -.066), (-.128, .070, -.088), (-.120, .058, -.112), (-.100, .010, -.1235), (-.050, -.014, -.1235), (.060, -.016, -.1235)], .0072, O, 8, 4); hose([(-.070, .064, -.066), (-.069, .070, -.088), (-.068, .056, -.112), (-.062, .020, -.1235), (-.030, .004, -.1235), (.040, .002, -.1235), (.060, .002, -.1235)], .0072, O, 8, 4)
    bx(.036, .044, .022, .078, -.007, -.118, K, .003); [bx(.012, .046, .014, x, -.007, -.1165, K, .002) for x in (-.012,)]
    for y in (-.030, .012): turn([(0, -.004), (.0115, -.004), (.0115, .004), (.008, .006), (.008, .018), (.0095, .020), (.0095, .023), (.007, .026), (.0045, .026), (.0045, .016), (0, .016)], .196, y, .058, A, RIGHT, 10)
    hose([(.030, .052, .062), (.062, .058, .070), (.110, .054, .084), (.150, .046, .092)], .0042, rubber(), 6, 3); bx(.028, .018, .022, .160, .043, .090, K, .003)
    hose([(-.062, .030, .100), (-.060, .056, .104), (-.045, .064, .105), (.045, .064, .105), (.060, .056, .104), (.062, .030, .100)], .0045, K, 8, 2)
    for s in (1, -1): bx(.034, .008, .034, s * .155, .0435, -.03, K, .003)
    poles(.155, .0475, -.03); save('batteryCells', 1450, 368, 60)


# ------------------------------------------------------------------ radiators
def ridges(L, z, s, mat, up=.0018):
    """little roofs along lines ((x0, y0), (x1, y1), half width) on a face at depth z, looking to +z (s 1) or -z (s -1): fins and tubes, only for the picture"""
    V, F = [], []
    for (x0, y0), (x1, y1), w in L:
        l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * w, (x1 - x0) / l * w; i = len(V)
        V += [(x0 + nx, y0 + ny, z), (x1 + nx, y1 + ny, z), (x1, y1, z + s * up), (x0, y0, z + s * up), (x1 - nx, y1 - ny, z), (x0 - nx, y0 - ny, z)]; q = [(i + 3, i + 2, i + 1, i), (i + 5, i + 4, i + 2, i + 3)]; F += q if s > 0 else [f[::-1] for f in q]
    return mesh(V, F, mat, detail=True)


def core(W, H, D, z, fin, tube_, kind='plate', px=.0205, py=.0092, y=0.):
    """the block the air goes through. plate: tubes behind level sheets; zigzag: a folded strip between flat tubes; hurt places where stones hit it"""
    dark = plastic(name='deep', color='#161310', rough=.9, wear=0, dirt=0, scratch=0, dust=0); bx(W, H, D, 0, y, z, dark, 0); import random; rnd = random.Random(int(W * 1e4)); hurt = [(rnd.uniform(-.24, .24), rnd.uniform(-.11, .12), rnd.uniform(.012, .026)) for _ in range(5)]; bad = lambda x, yy: any(math.hypot(x - a, yy - b) < r for a, b, r in hurt)
    n = round(W / px); px = W / n; m = round(H / py); py = H / m
    for s in (1, -1):
        zz = z + s * D / 2
        if kind == 'plate':
            ridges([((-W / 2 + (i + .5) * px, y - H / 2), (-W / 2 + (i + .5) * px, y + H / 2), px * .24) for i in range(n)], zz + s * .0001, s, tube_, .0012); L = []
            for j in range(m):
                yy = y - H / 2 + (j + .5) * py
                for i in range(n): x = -W / 2 + i * px; e = lambda x: rnd.uniform(-.0035, .0035) if s > 0 and bad(x, yy) else 0.; L.append(((x, yy + e(x)), (x + px, yy + e(x + px)), py * .27))
            ridges(L, zz + s * .0009, s, fin, .0014)
        else:
            q = round(H / px); g = H / q; k = round(W / py); u = W / k; L = []; ridges([((-W / 2, y - H / 2 + j * g), (W / 2, y - H / 2 + j * g), .0022) for j in range(q + 1)], zz + s * .0006, s, tube_, .0018)
            for j in range(q):
                a, b = y - H / 2 + j * g + .002, y - H / 2 + (j + 1) * g - .002
                for i in range(k): x = -W / 2 + i * u; o = rnd.uniform(-.004, .004) if s > 0 and bad(x, (a + b) / 2) else 0.; L.append(((x + o, a if i % 2 else b), (x + u + o, b if i % 2 else a), .0013 if not o else .0022))
            ridges(L, zz + s * .0002, s, fin, .0014)


def neck(x, y, z, mat, capm, r=.020, seg=16):
    """filler neck, its cap with two ears, the thin overflow pipe"""
    turn([(0, -.014), (r * 1.3, -.014), (r * 1.15, -.004), (r, -.001), (r, .012), (0, .012)], x, y, z, mat, seg=seg); turn([(0, .009), (r * 1.36, .009), (r * 1.44, .012), (r * 1.44, .0185), (r * 1.25, .0225), (r * .72, .0235), (r * .62, .0268), (0, .0268)], x, y, z, capm, seg=seg)
    for s in (1, -1): bx(.013, .007, .013, x + s * r * 1.5, y + .0150, z, capm, .002)
    with detail(): torus(r * 1.06, .0012, G(x, y + .0212, z), capm, seg=20, n=6); text('HOT', .009, G(x, y + .0268, z), capm, 'z', .0008, bold=.0003)


def stub(x, y, z, mat, r=.0195, l=.032, seg=14):
    """hose stub to the back, with a bead at its end; one can look into it"""
    turn([(0, -.006), (r * 1.35, -.006), (r * 1.3, .001), (r, .003), (r, l - .010), (r * 1.13, l - .006), (r * 1.13, l - .003), (r, l), (r * .84, l), (r * .82, l - .014)], x, y, z, mat, BACK, seg); turn([(r * .84, .0), (0, .0)], x, y, z - l + .014, ink('#0c0a09'), BACK, seg)


def cheeks(H, D, z, mat, W=.620, y0=0., t=.0022):
    """the side channels"""
    for s in (1, -1):
        slab([(s * (W / 2 - .020), -z - D / 2 - .003), (s * W / 2, -z - D / 2 - .003), (s * W / 2, -z + D / 2 + .003), (s * (W / 2 - .020), -z + D / 2 + .003)], H, (0, 0, y0), mat, 'z', .0012, 1)
        with detail(): bx(.004, H * .92, D * .5, s * (W / 2 - .0003), y0, z, mat, .0015)


def ear(s, y, z, mat, W=.62, w=.030, rub=None):
    """a mounting ear with its rubber"""
    bx(.012, .052, w, s * (W / 2 + .002), y, z, mat, .002); turn([(0, 0), (.0115, 0), (.0115, .004), (.009, .006), (0, .006)], s * (W / 2 + .0055), y, z, rub or rubber(), RIGHT if s > 0 else LEFT, 10)


def tank(s, H, z, D, T, mat, w=.612, soft=.6):
    """a tank pressed from sheet: s 1 upper, -1 lower"""
    y = s * H / 2; a = D / 2 + .003; P = [(-a, 0), (-a, T * soft), (-a * .80, T * .86), (-a * .42, T), (a * .42, T), (a * .80, T * .86), (a, T * soft), (a, 0)]; P = [(z + p, y + s * q) for p, q in P]; return bar(P if s > 0 else P[::-1], w, 0, mat, .006, 2)


def blade(r0, r1, w0, w1, pitch0, pitch1, mat, t=.0018, sweep=0., nr=3, camber=.0):
    """one blade that points up, turned about the z axis of the game; the root at r0"""
    V, F = [], []
    for i in range(nr + 1):
        u = i / nr; r = r0 + (r1 - r0) * u; w = w0 + (w1 - w0) * u; p = pitch0 + (pitch1 - pitch0) * u; k = sweep * u * u
        for j in range(3): c = (j - 1) * w / 2; h = -abs(j - 1) * camber; a = k + c * cos(p) / r; V.append((r * sin(a), r * cos(a), c * sin(p) + h))
    for i in range(nr):
        for j in range(2): b = i * 3 + j; F.append((b, b + 1, b + 4, b + 3))
    o = mesh(V, F, mat); solid(o, t, 0); return o


def spinner(name, x, z, mats, r, n, hub, **k):
    """a fan as its own piece"""
    m, h = mats
    with part(name, 'spin', G(x, 0, z)):
        b = blade(hub * .8, r, k.get('w0', .034), k.get('w1', .060), k.get('p0', .75), k.get('p1', .45), m, k.get('t', .0018), k.get('sweep', 0.), camber=k.get('camber', .002))
        l = [b] + [copy(b, rot=(0, i / n * 360, 0)) for i in range(1, n)]
        for o in l: apply(o); o.data.transform(Matrix.Translation(G(x, 0, z)))
        k['hubf'](x, z)


@thing
def radiator():
    # what every car starts with: brass tanks gone brown, one tin fan
    B = brass(name='tank', color='#775c33', dirt=.7, metal=.8, wear=.2, worn='#b0935a', blotch=.4, rough=.52, coat=lambda n, c, r, m, k: (n.mix(n.step(k['big'], .5, .68, 0., .55), c, lin('#5b4630')), n.lerp(n.step(k['big'], .5, .68, 0., .5), r, .8), m)); irn = steel(name='frame', color='#4b4640', rough=.6, metal=.5, rust=.28, dirt=.5, wear=.1, worn='#7d776e'); cap = brass(name='cap', color='#6a5631', worn='#a58c58'); H = .318; D = .044; z = .004
    core(.574, H, D, z, copper(name='fin', color='#675b50', metal=.3, rough=.6, dirt=.25, dirt_size=.12, blotch=.3, wear=0, scratch=0), brass(name='tubes', color='#2a241d', metal=.2, dirt=.4, wear=0), py=.0106)
    for s in (1, -1):
        tank(s, H, z, D, .048, B); bx(.618, .009, D + .013, 0, s * (H / 2 + .001), z, B, .002)
        with detail(): [bx(.003, .030, .003, x, s * (H / 2 + .020), z + D / 2 + .003, B, .001) for x in (-.2, -.1, 0, .1, .2)]; [ball(.0026, G(-.29 + i * .0145, s * (H / 2 + .007), z + q * (D / 2 + .005)), steel(name='solder', color='#8d8c86', rough=.6), (2.2, 1, .8), 8, 5) for i in range(41) for q in (1, -1)]
    cheeks(H, D, z, irn)
    neck(.186, .206, z, B, cap); stub(.186, .184, z - D / 2 - .002, B); stub(-.186, -.184, z - D / 2 - .002, B); turn([(0, 0), (.009, 0), (.009, .008), (.006, .010), (.006, .018), (0, .018)], .245, -.186, z - D / 2 - .002, cap, BACK, 6); hose([(.186, .212, z - .018), (.200, .208, z - .031), (.262, .200, z - .031), (.302, .180, z - .029), (.306, .100, z - .028)], .0036, B, 6, 3)
    with detail(): plate(rr(.074, .024, .003, 2), .0012, z + D / 2 + .0036, cap, 0, x=-.17, y=H / 2 + .0205); text('14 L', .017, G(-.17, H / 2 + .0205, z + D / 2 + .0046), ink('#2b2013'), 'y', .0004)
    # cowl ring on a cross of flat iron, behind it the fan
    zf = -.052; R = .151
    for a, b in ((-.1, 1), (.1, 1)): bx(.014, H + .012, .004, a, 0, z - D / 2 - .0055, irn, .001)
    for y in (.045, -.045): bx(.590, .014, .004, 0, y, z - D / 2 - .0085, irn, .001)
    turn([(R + .003, -.010), (R + .007, -.012), (R + .007, .012), (R + .003, .010), (R + .003, -.010)], 0, 0, zf + .002, irn, BACK, 28)
    for a in range(4): t = a / 4 * TAU + PI / 4; bx(.016, .013, .014, (R + .004) * cos(t), (R + .004) * sin(t), zf + .017, irn, .002)
    turn([(0, 0), (.020, 0), (.020, .010), (.010, .014), (0, .014)], 0, 0, z - D / 2 - .007, irn, BACK, 10); bx(.03, .10, .005, 0, 0, z - D / 2 - .0085, irn, .001)
    red = paint(name='blade', color='#8a4527', rust=.2, dirt=.45, wear=.2, worn='#8a857c', rough=.55)
    def hubf(x, zz): turn([(0, -.010), (.032, -.010), (.034, -.006), (.034, .001), (.026, .004), (.014, .005), (.014, .010), (0, .010)], x, 0, zz, irn, BACK, 16); [bolt(G(x + .022 * cos(a), .022 * sin(a), zz - .003), 'y', .0045, irn, washer=False) for a in (.3, 1.87, 3.44, 5.01)]
    spinner('fan', 0, zf, (red, irn), .143, 5, .034, hubf=hubf, w0=.036, w1=.070, p0=.60, p1=.30, camber=.003)
    save('radiator', 1600, 392, 68)


@thing
def radiatorTruck():
    B = brass(name='tank', color='#80622f', dirt=.65, metal=.8, wear=.22, worn='#b99a5c', blotch=.4, rough=.5); irn = steel(name='frame', color='#4d4741', rough=.6, metal=.5, rust=.28, dirt=.5, wear=.1, worn='#7d776e'); cap = brass(name='cap', color='#6b5732', worn='#a58c58'); H = .300; D = .054; z = -.006
    core(.572, H, D, z, copper(name='fin', color='#544b43', metal=.3, rough=.6, dirt=.4, dirt_size=.12, blotch=.5, wear=0, scratch=0), brass(name='tubes', color='#302922', metal=.2, dirt=.4, wear=0), py=.0100)
    for s in (1, -1):
        tank(s, H, z, D, .058, B, .606, .72); bx(.620, .013, D + .018, 0, s * (H / 2 + .002), z, B, .002)
        with detail():
            for i in range(17): [ball(.0046, G(-.288 + i * .036, s * (H / 2 + .002), z + q * (D / 2 + .009)), B, (1, .6, 1), 10, 6) for q in (1, -1)]
            [bx(.560, .003, .0035, 0, s * (H / 2 + y), z + D / 2 + .003, B, .001) for y in (.016, .036)]
    cheeks(H, D, z, irn)
    for s in (1, -1):
        for y in (.088, -.088): ear(s, y, z, irn, w=.036)
        # stone guard: flat bars top and bottom, round rods between them
        bx(.590, .020, .005, 0, s * .128, .0315, irn, .001); [bx(.016, .020, .014, x, s * .128, .026, irn, .001) for x in (-.286, .286)]; [bolt(G(x, s * .128, .034), '-y', .0062, irn, washer=False) for x in (-.286, 0, .286)]
    for i in range(9): x = -.252 + i * .063; b = .012 if i == 2 else 0; hose([(x, -.134, .0315), (x + b, -.02, .0315 - b * .5), (x + b * .6, .03, .0315 - b * .4), (x, .134, .0315)] if b else [(x, -.134, .0315), (x, .134, .0315)], .0048, irn, 6, 3, bool(b))
    neck(.186, .206, z, B, cap, .022); stub(.186, .181, z - D / 2 - .002, B, .021, .030); stub(-.186, -.181, z - D / 2 - .002, B, .021, .030); turn([(0, 0), (.009, 0), (.009, .008), (.006, .010), (.006, .020), (0, .020)], .235, -.182, z - D / 2 - .002, cap, BACK, 6); bx(.026, .006, .006, .235, -.182, z - D / 2 - .020, cap, .0015, (0, 25, 0))
    with detail(): plate(rr(.110, .026, .003, 2), .0012, z + D / 2 + .0036, cap, 0, x=0, y=H / 2 + .0265); text('HEAVY', .019, G(0, H / 2 + .0265, z + D / 2 + .0046), ink('#2b2013'), 'y', .0004, bold=.0003)
    save('radiatorTruck', 1250, 384, 60)


@thing
def radiatorAlloy():
    A = castalu(name='tank', color='#b4b6b4', tex=None, metal=.9, rough=.36, dirt=.4, wear=.15, bump=.12, scratch=.6); W_ = steel(name='bead', color='#c4c6c6', rough=.4, dirt=.25, wear=0); red = paint(name='cap', color='#a32f22', rough=.35, metal=.4, dirt=.35, worn='#c9c7c0'); H = .312; D = .054; z = 0
    core(.584, H, D, z, castalu(name='fin', color='#9a9b98', tex=None, metal=.6, rough=.5, dirt=.35, dirt_size=.12, blotch=.45, wear=0), castalu(name='tubes', color='#c0c1be', tex=None, metal=.7, dirt=.25, wear=0), 'zigzag', .0205, .0088)
    for s in (1, -1):
        y = s * H / 2; a = D / 2 + .003; T = .053; P = [(-a, 0), (-a, T * .42), (-a * .42, T), (a * .42, T), (a, T * .42), (a, 0)]; P = [(z + p, y + s * q) for p, q in P]; bar(P if s > 0 else P[::-1], .612, 0, A, .0022, 2)
        # end plates stand a little proud, every edge is welded
        for e in (1, -1): slab([(-p * 1.03, y + (q - y) * 1.02) for p, q in P], .004, (e * .307, 0, 0), A, 'x', .0008, 1); bx(.015, H + .004, D + .002, e * .301, 0, z, A, .0015) if s > 0 else 0
        with detail():
            dots = lambda a, b, n: [ball(.0030, G(*[p + (q - p) * i / (n - 1) for p, q in zip(a, b)]), W_, (1, 1, 1), 8, 5) for i in range(n)]
            for q in (1, -1): dots((-.30, y + s * .001, z + q * (a + .0002)), (.30, y + s * .001, z + q * (a + .0002)), 130)
            for e in (1, -1): dots((e * .3045, y + s * T * .44, z + a), (e * .3045, y + s * T, z + a * .42), 9); dots((e * .3045, y + s * T, z + a * .42), (e * .3045, y + s * T, z - a * .42), 7)
    for s in (1, -1):
        for y in (.100, -.100):
            o = plate([(-.016, -.020), (-.016, .020), (.010, .013), (.010, -.013)][::(1 if s > 0 else -1)] if s > 0 else [(.016, .020), (.016, -.020), (-.010, -.013), (-.010, .013)], .005, z + .012, A, .001, x=s * .304, y=y); turn([(0, 0), (.0062, 0), (.0062, .003), (0, .003)], s * .3095, y, z + .0145, rubber(), FRONT, 8)
    neck(.186, .206, z, A, red, .019); stub(.186, .183, z - D / 2 - .001, A); stub(-.186, -.183, z - D / 2 - .001, A); turn([(0, 0), (.0095, 0), (.0095, .009), (0, .009)], .24, -.181, z - D / 2 - .002, paint(name='plug', color='#3c5c88', metal=.6, rough=.35), BACK, 6)
    with detail(): torus(.0255, .0024, G(.186, .183, z - D / 2 - .0035), W_, 'y', 26, 6); torus(.0255, .0024, G(-.186, -.183, z - D / 2 - .0035), W_, 'y', 26, 6); text('LAP 61', .021, G(-.18, H / 2 + .013, z + D / 2 + .0034), ink('#1e2224'), 'y', .0005, bold=.0008)
    save('radiatorAlloy', 950, 368, 50)


@thing
def radiatorFans():
    K = plastic(name='tank', color='#2a2b2d', rough=.55, wear=.15, worn='#66645e', dirt=.45, dust=.12); S = plastic(name='shroud', color='#26272a', rough=.6, wear=.15, worn='#5f5d58', dirt=.45, dust=.05, dirt_color='#5b4a33'); A = castalu(name='crimp', color='#8b8d8a', tex=None, metal=.7, dirt=.5, wear=.2); irn = steel(name='motor', color='#55534f', rust=.25, dirt=.5, rough=.5); H = .312; D = .034; z = .018
    core(.580, H, D, z, castalu(name='fin', color='#73726c', tex=None, metal=.4, rough=.55, dirt=.4, dirt_size=.12, blotch=.5, wear=0), castalu(name='tubes', color='#2a2927', tex=None, metal=.3, dirt=.35, wear=0), py=.0106)
    for s in (1, -1):
        tank(s, H, z, D, .050, K, .606, .62); bx(.618, .012, D + .014, 0, s * (H / 2 + .002), z, A, .002)
        with detail():
            for i in range(24): [bx(.012, .013, .004, -.2875 + i * .025, s * (H / 2 + .002), z + q * (D / 2 + .007), A, .001) for q in (1, -1)]
            for i in range(11): [bx(.005, .034, .004, -.25 + i * .05, s * (H / 2 + .026), z + q * (D / 2 + .003), K, .0012) for q in (1, -1)]
    cheeks(H, D, z, A); zs = z - D / 2 - .006; zf = -.046; R = .134; X = .151
    plate(rr(.590, H + .016, .018, 3), .005, zs, S, .001, [circ(R, 26, X), circ(R, 26, -X)])
    for f, s in enumerate((1, -1)):
        turn([(R - .0005, -.003), (R - .0005, .046), (R + .005, .046), (R + .004, .040), (R + .004, -.003), (R - .0005, -.003)], s * X, 0, zs, S, BACK, 26)
        for i in range(4): a = i / 4 * TAU + .5; bx(.011, R - .026, .006, s * X + (R + .026) / 2 * sin(a), (R + .026) / 2 * cos(a), -.0650, S, .0012, (0, math.degrees(a), 0))
        turn([(0, 0), (.031, 0), (.031, .008), (.027, .0125), (.011, .0145), (0, .0145)], s * X, 0, -.0595, irn, BACK, 14)
        hose([(s * X + .012, -.026, -.068), (s * X + .020, -.060, -.071), (s * X + .024, -R + .004, -.070), (s * X * .72, -R - .012, zs - .006)], .0038, plastic(name='wire', color='#8d2f24' if s > 0 else '#232326', dirt=.4), 6, 3)
        for e in (1, -1): bolt(G(s * .282, e * .145, zs - .0025), 'y', .0065, irn)
        def hubf(x, zz): turn([(0, -.010), (.032, -.010), (.034, -.007), (.034, .008), (.030, .010), (0, .010)], x, 0, zz, S, BACK, 14)
        spinner('fan:%d' % f, s * X, zf, (plastic(name='blade', color='#313335', rough=.5, wear=.12, worn='#6f6d66', dirt=.4, dust=0), 0), R - .006, 7, .034, hubf=hubf, w0=.034, w1=.052, p0=.42, p1=.26, sweep=.32, camber=.002, t=.0020)
    bx(.050, .028, .020, .026, -H / 2 - .010, zs - .010, S, .003)
    neck(.186, .204, z, K, plastic(name='cap', color='#1f2123', worn='#7a7872', dirt=.4), .019, 14); stub(.186, .182, z - D / 2 - .002, K, .019, .034, 12); stub(-.186, -.182, z - D / 2 - .002, K, .019, .034, 12)
    save('radiatorFans', 1900, 392, 66)


@thing
def radiatorHouse():
    def coats(n, c, r, m, k):
        a = n.step(n.add(n.noise(.075, 71., 7., .62), n.mul(k['edge'], .25)), .60, .64); return n.mix(n.mul(a, n.sub(1., k.get('rust', 0.))), c, n.mix(.8, c, lin('#7d8d74'))), r, m
    E = paint(name='enamel', color='#cdbf9b', rough=.45, metal=.0, rust=.22, wear=.2, worn='#5d544b', worn_metal=.4, wear_width=.004, dirt=.55, bump=.5, blotch=.25, coat=coats); irn = steel(name='iron', color='#5c554d', rough=.6, metal=.6, rust=.28, dirt=.5, wear=.1, worn='#7d776e'); br = brass(dirt=.6); w = steel(name='weld', color='#77716a', rough=.6, rust=.3, wear=0); rub = rubber(); n = 8; p = .0745; hy = .184; hz = .0245; X = (n - 1) / 2 * p
    for i in range(n):
        x = (i - (n - 1) / 2) * p; pts = [(hz * .45, hy), (-hz * .45, hy), (-hz, hy - .022), (-hz, -hy + .022), (-hz * .45, -hy), (hz * .45, -hy), (hz, -hy + .022), (hz, hy - .022)]
        o = tube([(0, -z, y) for z, y in pts], .0155, E, 8, 1, True, False, [1.2, 1.2, 1., 1., 1.2, 1.2, 1., 1.])
        for v in apply(o).data.vertices: v.co.x = v.co.x * 1.78 + x
    for s in (1, -1):
        cyl(.0215, X * 2, G(0, s * (hy - .012), 0), E, 'x', 10, 0)
        for e in (1, -1):
            turn([(0, -.004), (.024, -.004), (.024, .010), (.0135, .013), (.0135, .021), (0, .021)], e * (X + .0268), s * (hy - .012), 0, br if s * e > 0 else irn, RIGHT if e > 0 else LEFT, 8)
            if s < 0: [bx(.030, .022, .020, e * X, -.200, k * hz, E, .004, taper=1.15) for k in (1, -1)]
        # flat iron welded on, by which it hangs in the car
        bx(.604, .022, .005, 0, s * .072, -hz - .0165, irn, .001)
        with detail(): [ball(.0045, G((i - 3.5) * p + k * .012, s * .072 + q * .0115, -hz - .0165), w, (1.5, 1, .8), 8, 5) for i in range(n) for k in (-1, 0, 1) for q in (1, -1)]
    for e in (1, -1):
        for y in (.072, -.072): ear(e, y, -hz - .004, irn, .604, .030, rub)
    # filler neck welded into the top, hose tails
    turn([(0, 0), (.026, 0), (.0215, .008), (.019, .012), (0, .012)], .186, .194, 0, w, seg=12); neck(.186, .206, 0, br, br, .018, 14)
    turn([(0, -.012), (.017, -.012), (.017, .004), (.0135, .006), (.0135, .016), (0, .016)], .186, hy - .012, -hz - .017, br, BACK, 8); hose([(.186, .172, -.048), (.186, .171, -.056), (.194, .164, -.0605), (.214, .138, -.0605), (.224, .098, -.0580)], .0165, rub, 10, 3)
    turn([(.0172, -.004), (.0188, -.004), (.0188, .004), (.0172, .004)], .186, .1715, -.0525, irn, BACK, 12)
    # the old corner valve is still there, with its wheel
    vx, vy, vz = -.186, -.172, -.058; turn([(0, -.012), (.014, -.012), (.014, .022), (0, .022)], vx, vy, -.040, br, BACK, 8); turn([(0, -.018), (.015, -.018), (.017, -.014), (.017, .012), (.011, .018), (.008, .020), (.008, .034), (0, .034)], vx, vy, vz, br, seg=10); turn([(0, .030), (.018, .031), (.0225, .035), (.0225, .042), (.018, .046), (0, .046)], vx, vy, vz, paint(name='knob', color='#7c2b22', dirt=.4), seg=9)
    hose([(vx - .010, vy, vz), (vx - .034, vy, vz - .001), (vx - .064, vy + .008, vz - .002), (vx - .084, vy + .042, vz)], .0165, rub, 10, 3); turn([(.0172, -.004), (.0188, -.004), (.0188, .004), (.0172, .004)], vx - .030, vy, vz - .001, irn, LEFT, 12)
    save('radiatorHouse', 1380, 336, 50, 70)


run()
