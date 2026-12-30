import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Big round things, carried in front like a shield. They lie across x: the front looks to +x, but who carries one sees the side at -x, so that one is worth a look too.
FONT = 'C:/Windows/Fonts/%s.ttf'; SERIF, FAT, HAND = FONT % 'georgiab', FONT % 'impact', FONT % 'segoeprb'; STENCIL = FONT % 'STENCIL'


# ------------------------------------------------------------------ surfaces
def pol(n):
    """x, y, z, the distance from the axle and the way round it"""
    s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); x, y, z = s.outputs; return x, y, z, n.math('SQRT', n.add(n.mul(y, y), n.mul(z, z))), n.math('ARCTAN2', y, z)


def lay(n, f, c, col): return n.mix(f, c, lin(col) if isinstance(col, str) else col)
def shade(n, c, v): return n.mix(1., c, v, 'MULTIPLY')
def band(n, v, lo, hi, e=.0012): return n.mul(n.step(v, lo - e, lo + e), n.step(v, hi - e, hi + e, 1., 0.))


def boards(n, v, w, c, lo=.66, hi=1.2, gap=.02):
    """a colour cut up into boards of this width"""
    q = n.math('DIVIDE', n.add(v, 5.03 * w), w); t = n.math('FRACT', n.mul(n.math('SINE', n.mul(n.math('FLOOR', q), 12.99)), 437.6)); d = n.math('ABSOLUTE', n.sub(n.math('FRACT', q), .5)); return n.mix(n.step(d, .5 - gap, .5 - gap * .4), shade(n, c, n.lerp(t, lo, hi)), lin('#150e09'))


def rusted(n, c, much=.3, size=.06, off=5., col='#6b3a1c'):
    """stains of rust for sheet metal: surface() takes all of a thin sheet for an edge and would eat it up (so wear=0, rust=0 there)"""
    q = n.noise(size, off, 7., .65); t = .74 - much * .3; return n.mix(n.mul(n.step(q, t - .05, t, 0., .55), 1.), n.mix(n.mul(n.step(q, t, t + .06), .8), c, lin(col)), lin(col))


def zinc(coat2=0, **k):
    def coat(n, c, r, m, k):
        if coat2: R = pol(n)[3]; c = shade(n, c, n.step(n.math('SINE', n.mul(R, 1500.)), -1., 1., .92, 1.05)); c = lay(n, n.math('MAXIMUM', band(n, R, .1035, .1065), band(n, R, .2640, .2670)), c, '#777872'); c = rusted(n, c, .10)
        v = n.new('ShaderNodeTexVoronoi'); n.put(v.inputs['Vector'], n.pos(1 / .016, 2.)); v.inputs['Scale'].default_value = 1.; g = n.lum(v.outputs['Color']); return shade(n, c, n.lerp(g, .74, 1.2)), n.clamp(n.add(r, n.mul(n.sub(g, .5), .3))), m
    return steel(**{**dict(color='#a5aaa9', rough=.42, metal=.8, dirt=.3, wear=0, rust=0, blotch=.1, coat=coat), **k})


# ------------------------------------------------------------------ pieces
def on(o, x, side=1):
    """something drawn flat (x to the right, y up) is put on the face at x, readable from there"""
    apply(o)
    for v in o.data.vertices: u, w, d = v.co; v.co = (x + side * d, side * u, w)
    o.data.update(); return o


def word(s, size, x, side, mat, u=0, v=0, turn=0, font=FAT, depth=.0008, **k): return on(text(s, size, (u, v, 0), mat, rot=(0, 0, turn), font=font, depth=depth, **k), x, side)


def arc(s, size, R, x, side, mat, low=False, font=FAT, depth=.0008, turn=0., **k):
    """letters round the middle, over it or (low) under it"""
    o = apply(text(s, size, (0, 0, 0), mat, 'z', font=font, depth=depth, **k))
    for v in o.data.vertices:
        a = (-PI / 2 + v.co.x / R if low else PI / 2 - v.co.x / R) + turn; r = R - v.co.y if low else R + v.co.y; v.co.x, v.co.y = r * cos(a), r * sin(a)
    return on(o, x, side)


def hug(o, f):
    """letters follow a bowl or a ring: f(radius) is where its surface lies"""
    c = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)
    for v in o.data.vertices: v.co.x += f(math.hypot(v.co.y, v.co.z)) - c
    return o


def disc(R, h, x, mat, seg=40, r=.0015): return cyl(R, h, (x, 0, 0), mat, 'x', seg, r, bseg=1)
def turned(pts, mat, seg=40, smooth=35): return lathe(pts, (0, 0, 0), mat, 'x', seg, smooth)
def round_(n, R, at=(0, 0), a0=0.): return [(at[0] + R * cos(a0 + i / n * TAU), at[1] + R * sin(a0 + i / n * TAU)) for i in range(n)]


def rod(p, q, rad, mat, seg=4):
    """a thin wire of few corners, open at its ends"""
    p, q = Vector(p), Vector(q); d = (q - p).normalized(); u = d.cross(Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 1, 0))).normalized(); w = d.cross(u); bm = bmesh.new(); l = [[bm.verts.new(e + rad * (cos(i / seg * TAU) * u + sin(i / seg * TAU) * w)) for i in range(seg)] for e in (p, q)]
    for i in range(seg): bm.faces.new((l[0][i], l[0][(i + 1) % seg], l[1][(i + 1) % seg], l[1][i]))
    return _keep(bm, mat)


def _keep(bm, mat):
    me = bpy.data.meshes.new('rod'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('rod', me); put(o, mat); [setattr(p, 'use_smooth', True) for p in me.polygons]; return o


def dent(o, *l):
    """(y, z, how wide, how deep)"""
    def f(v):
        for y, z, w, d in l: v.x -= d * math.exp(-((v.y - y) ** 2 + (v.z - z) ** 2) / (w * w))
        return v
    return warp(o, f)


def done(name, tris, tex=384, **k): finish(name, **{**dict(tris=tris, tex=tex, nor=tex // 2, mrt=tex * 5 // 16, q=66, cage=.005, ao_dist=.06), **k})


# ------------------------------------------------------------------ the things
@thing
def tabletop():
    def top(n, c, r, m, k):
        x, y, z, R, a = pol(n); c = boards(n, z, .095, c, .72, 1.2, .012); st = 0.
        for u, v in ((.11, .13), (-.17, -.02), (.05, -.20), (.09, .10)): d = n.math('SQRT', n.add(n.math('POWER', n.sub(y, u), 2.), n.math('POWER', n.sub(z, v), 2.))); st = n.math('MAXIMUM', st, n.mul(band(n, d, .038, .043, .002), n.step(k['mid'], .30, .50)))
        f = n.step(x, .0, .01); c = lay(n, n.mul(n.mul(st, .5), f), c, '#e8cfa4'); c = lay(n, n.mul(n.mul(n.step(n.add(R, n.mul(k['mid'], .03)), .374, .394), .5), f), c, '#c79a62'); return n.mix(n.sub(1., f), c, shade(n, c, .72)), n.lerp(f, .85, r), m
    w = timber(color='#b9773e', tex='wood_table_001', size=.5, own=0., contrast=.8, rough=.38, grain='y', wear=.15, dirt=.15, coat=top); irn = castiron(color='#2c2c2b', rust=.2, wear=.3); gum = plastic(color='#c98a92', wear=0, dirt=.3)
    turned([(0, -.020), (.352, -.020), (.362, -.016), (.366, -.006), (.374, -.002), (.380, .008), (.380, .018), (.374, .026), (.366, .028), (0, .028)], w, 48)
    a = slab([(-.017, .03), (-.013, .19), (-.022, .215), (-.022, .235), (.022, .235), (.022, .215), (.013, .19), (.017, .03)], .010, (-.0245, 0, 0), irn, 'x', .002, 1); ring(a, 4, 'x'); turned([(.028, -.040), (.044, -.040), (.052, -.034), (.058, -.0195), (.028, -.0195)], irn, 20); disc(.0285, .004, -.022, darksteel(), 14, 0)
    with detail():
        ring(bolt((-.0290, 0, .222), '-x', .0065, steel(rust=.3), .003, False)[0], 4, 'x'); word('TABLE 7', .062, -.0205, -1, paint(color='#d8d0b8', wear=0, dirt=.2), .20, .15, -38, HAND, .0004)
        for y, z, s in ((-.24, .16, .013), (-.21, .19, .010), (.12, -.26, .012)): ball(s, (-.0195, y, z), gum, (.28, 1, .85), 12, 8)
    done('tabletop', 760, 416)


@thing
def potlid():
    z = zinc(coat2=1); b = bakelite(color='#241713'); st = steel(rust=.2)
    o = turned([(0, .044), (.05, .044), (.10, .041), (.108, .036), (.19, .028), (.262, .012), (.270, .005), (.285, .003), (.296, .002), (.300, -.003), (.300, -.009), (.296, -.013), (.291, -.012), (.288, -.004), (.268, .0015), (.258, .009), (.19, .025), (.106, .033), (.098, .038), (.05, .041), (0, .041)], z, 44, 50)
    dent(o, (.16, .15, .045, .010), (-.20, -.06, .035, .008), (.05, -.23, .05, .007), (-.10, .20, .03, .005))
    turned([(0, .042), (.024, .042), (.026, .046), (.016, .052), (.013, .060), (.017, .066), (.034, .071), (.040, .077), (.039, .084), (.030, .088), (0, .089)], b, 22); cyl(.017, .003, (.040, 0, 0), st, 'x', 16, 0); cyl(.0085, .008, (.036, 0, 0), st, 'x', 6, .0008, bseg=1)
    with detail(): word('No 30', .034, .0425, 1, darksteel(color='#5a5b58', wear=0, dirt=0), 0, .072)
    done('potlid', 860, 384)


@thing
def bassdrum():
    def skin(side):
        def f(n, c, r, m, k):
            x, y, z, R, a = pol(n); d = n.math('SQRT', n.add(n.mul(y, y), n.math('POWER', n.add(z, .035), 2.))); c = lay(n, n.mul(n.step(n.add(d, n.mul(k['mid'], .06)), .035, .11, 1., 0.), .5), c, '#7d6a4e'); return lay(n, n.mul(n.step(R, .20, .285), .35), c, '#8a7349'), r, m
        return f
    def shell(n, c, r, m, k):
        x, y, z, R, a = pol(n); return lay(n, band(n, n.math('ABSOLUTE', x), .083, .090), c, '#d8b04a'), r, m
    red = paint(color='#98261f', rough=.3, wear=.3, worn='#8a6238', worn_metal=0., scratch=.5, coat=shell); hoop = timber(color='#d3b071', own=0., contrast=.6, grain='y', size=.25, rough=.4, wear=.2, dirt=.3); ch = chrome(rough=.25, rust=.08, dirt=.3); bk = paint(color='#1f1a18', wear=0, dirt=.15); tape = cloth(color='#2f6d6a', wear=0, dirt=.3)
    turned([(.292, -.130), (.292, .130)], red, 40)
    for s in (-1, 1):
        turned([(p, s * x) for p, x in ((.288, .124), (.309, .124), (.311, .128), (.311, .161), (.309, .165), (.291, .165), (.288, .161), (.286, .152))], hoop, 40); turned([(0, s * .1535), (.288, s * .1525)], paper(color='#e6d8b8', rough=.6, wear=0, dirt=.28, tex='brown_leather', size=.5, own=0, contrast=.3, coat=skin(s)), 40)
        with detail(): arc('THE BLOWN', .108, .165, s * .1540, s, bk, bold=.001); arc('GASKETS', .108, .165, s * .1540, s, bk, True, bold=.001)
        g = boxy((.011, .026, .032), (s * .1615, 0, .3080), ch, r=0); ring(g, 8, 'x')
    ring(rod((-.158, 0, .3155), (.158, 0, .3155), .0042, ch, 5), 8, 'x'); ring(boxy((.055, .020, .020), (0, 0, .3015), ch, r=.004, seg=1), 8, 'x')
    with detail():
        for s in (1, -1): boxy((.0014, .085, .026), (s * .1540, s * .07, -.02), tape, (40 * s, 0, 0), 0); boxy((.0014, .085, .026), (s * .1546, s * .07, -.02), tape, (-48 * s, 0, 0), 0)
    done('bassdrum', 860, 352, cull=False)


@thing
def manhole():
    irn = castiron(color='#544e48', rust=.28, wear=.45, worn='#a09a90', dirt=.5, wear_width=.004); top = castiron(color='#837b70', rust=0, wear=0, dirt=.25); X = .030
    turned([(0, X), (.286, X), (.290, .038), (.314, .038), (.320, .033), (.318, .006), (.306, -.004), (.300, -.023), (.284, -.023), (.280, -.004), (0, -.004)], irn, 48)
    r = boxy((.020, .012, .235), (-.0125, 0, .168), irn, r=.003, seg=1); ring(r, 8, 'x'); turned([(.052, -.004), (.056, -.021), (.074, -.021), (.078, -.004)], irn, 24)
    with detail():
        for i in range(-7, 8):
            for j in range(-7, 8):
                y, z = i * .0345, j * .0345; q = math.hypot(y, z)
                if .148 < q < .268 and not (abs(z) > .225 and abs(y) < .04): boxy((.007, .023, .023), (X + .0012, y, z), top, r=.003, seg=1)
        lathe([(.133, X), (.133, X + .004), (.137, X + .0045), (.141, X + .004), (.141, X)], (0, 0, 0), top, 'x', 40); arc('DRYWELL', .058, .076, X + .0012, 1, top, depth=.003, bold=.0006); arc('SEWERS', .058, .076, X + .0012, 1, top, True, depth=.003, bold=.0006); word('1958', .066, X + .0012, 1, top, depth=.003, bold=.0006)
        for s in (-1, 1): boxy((.006, .052, .020), (X + .0002, 0, s * .245), darksteel(color='#0b0a09', wear=0, dirt=1., metal=0), r=.002)
        for i, s in enumerate(('THIS', 'SIDE', 'DOWN', '1958', 'DRY', 'WELL', '42', 'KG')): arc(s, .068, .172, -.0048, -1, top, depth=.0025, bold=.0005, turn=PI / 8 - i * TAU / 8)
    done('manhole', 760, 416)


@thing
def dartdisc():
    for s in (1, -1): scan('dartboard', rot=(0, 0, 90 * s), fit=('z', .493), at=(.0035 * s, 0, 0), bright=1.3)['detail'] = True      # one on each side, baked onto a plain disc
    disc(.246, .043, 0, rubber(), 44, .002)
    st = steel(); br = brass()
    for y, z, c, u, w in ((.050, .060, '#c5281f', 5, -8), (.022, -.100, '#2f6fc0', -7, -4), (-.075, .035, '#c5281f', 3, 9)):
        f = plastic(color=c, wear=.1, dirt=.1); p = Vector((.022, y, z)); d = (Euler((0, math.radians(w), math.radians(u))).to_matrix() @ Vector((1, 0, 0))).normalized(); rod(p, p + d * .034, .0017, st, 5)
        for a, b, r in ((.028, .066, .0042), (.064, .100, .0027)): rod(p + d * a, p + d * b, r, br if r > .003 else f, 6)
        for q in (45, 135): boxy((.030, .0015, .034), p + d * .096, f, (q, w, u), 0)
    done('dartdisc', 620, 384, cage=.005, cull=False)


@thing
def cablereel():
    A = [timber(color='#a8794a', tex='rough_wood', size=.45, own=.3, contrast=.8, rough=.8, grain=g, wear=.35, worn='#c9a878', dirt=.55, coat=(lambda ax: lambda n, c, r, m, k: (boards(n, pol(n)[ax], .098, c, .7, 1.15, .018), r, m))(ax)) for g, ax in (('z', 1), ('y', 2))]; irn = castiron(color='#3a3837', rust=.45); rub = rubber(color='#3b3f45', dirt=.35, dust=.1); bk = paint(color='#1c1a19', wear=0, dirt=.2); nail = steel(color='#6c6660', rust=.5, metal=.6)
    for s in (-1, 1):
        o = turned([(.036, s * .124), (.338, s * .124), (.340, s * .127), (.340, s * .1475), (.335, s * .150), (.036, s * .150)], A[s > 0], 40)
        def worn(v, s=s): a = math.atan2(v.y, v.z); k = 1 - .022 * max(0, sin(5 * a + s) * sin(17 * a)) * (math.hypot(v.y, v.z) > .3); return Vector((v.x, v.y * k, v.z * k))
        warp(o, worn)
        turned([(.052, s * .149), (.052, s * .1525), (.027, s * .1535), (.025, s * .09)], irn, 16); ring(bolt((s * .1495, 0, .150), 'x' if s > 0 else '-x', .011, irn, .004, False)[0], 4, 'x')
        with detail():
            for i in range(-3, 4):
                for q in (.23, .30):
                    for t in (-1, 1):
                        u = i * .098 + .012; h = q * q - u * u
                        if h > .003: h = math.sqrt(h) * t; cyl(.0045, .001, (s * .1503, u, h) if s < 0 else (s * .1503, h, u), nail, 'x', 8, 0)
            arc('ROLL ME', .080, .185, s * .1503, s, bk, font=STENCIL, depth=.0004); arc('240 M', .080, .185, s * .1503, s, bk, True, STENCIL, .0004); lathe([(.3405, s * .1365), (.3405, s * .1385)], (0, 0, 0), bk, 'x', 40)
    turned([(.207, -.1235), (.207, 0), (.207, .1235)], rub, 26, 70)
    with detail(): [torus(.202, .0085, ((i - 3.5) * .031, 0, 0), rub, 'x', 40, 8) for i in range(8)]
    tube([(.02, .10, .185), (.02, .165, .170), (.035, .215, .13), (.075, .245, .10), (.090, .260, .06)], .0135, rub, 8, 4); rod((.086, .2575, .068), (.095, .2625, .046), .008, copper(), 6)
    done('cablereel', 1000, 416)


@thing
def skydish():
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); d = n.mul(n.step(n.noise(.05, 4., 4., .6, (1, 3.4, .5)), .52, .70), n.step(z, .25, -.30)); c = lay(n, n.mul(n.step(R, .29, .345), .35), c, '#8a5a34'); return rusted(n, lay(n, n.mul(d, .4), c, '#7a4b2a'), .22), r, m
    p = paint(color='#b9b3a2', rough=.6, wear=0, dirt=.12, scratch=.2, coat=coat); g = zinc(); d = plastic(color='#c9c3b2', dirt=.35); bl = plastic(color='#232324'); D = lambda r: -.014 + .080 * (r / .325) ** 2
    turned([(r, D(r)) for r in (0, .07, .14, .21, .27, .322)] + [(.330, D(.325) + .001), (.335, D(.325) - .002), (.334, D(.325) - .008), (.328, D(.325) - .007)] + [(r, D(r) - .003) for r in (.318, .27, .21, .14, .07, 0)], p, 44, 60)
    # arm and stays to the feed
    F = (.150, 0, 0); q = tube([(D(.31) - .004, 0, -.338 + .012), (.092, 0, -.295), (.128, 0, -.16), (.152, 0, -.045)], .009, g, 8, 3); [rod((D(.30), s * .262, .148), (.158, s * .016, .010), .0040, g, 5) for s in (-1, 1)]
    turned([(0, .118), (.021, .118), (.028, .122), (.028, .130), (.016, .136), (.016, .150), (.024, .153), (.026, .186), (.022, .190), (0, .190)], d, 18); boxy((.034, .030, .048), (.165, 0, -.034), d, r=.004, seg=1); disc(.020, .002, .1178, bl, 14, 0); tube([(.165, .004, -.056), (.150, .012, -.10), (.122, .012, -.185), (.085, .011, -.300)], .0035, bl, 5, 3)
    boxy((.018, .130, .150), (-.026, 0, 0), g, r=.004, seg=1); [boxy((.018, .012, .190), (-.032, s * .040, 0), g, r=.002, seg=1) for s in (-1, 1)]; [tube([(-.032, -.055, z), (-.043, -.030, z), (-.043, .030, z), (-.032, .055, z)], .0045, g, 6, 2) for z in (-.045, .045)]
    with detail():
        for s in (-1, 1): [cyl(.008, .003, (D(.075) + .0012, s * .045, z), g, 'x', 6, 0) for z in (-.060, .060)]
        hug(arc('STARGAZER', .066, .195, 0, -1, paint(color='#1f4a6a', wear=0, dirt=0, scratch=0), depth=.0007), lambda r: D(r) - .0036); hug(arc('60', .080, .205, 0, 1, paint(color='#b8402c', wear=0, dirt=0, scratch=0), depth=.0007), lambda r: D(r) + .0006)
    done('skydish', 1000, 384, cage=.004)


def clip(P, a, b, c):
    """the part of an outline where a*y + b*z > c"""
    o = []; f = lambda p: a * p[0] + b * p[1] - c
    for p, q in zip(P, P[1:] + P[:1]):
        u, v = f(p), f(q)
        if u >= 0: o.append(p)
        if u * v < 0: t = u / (u - v); o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return o


@thing
def grindstone():
    from mathutils import noise as nz
    st, ld = [surface('stone', c, 'concrete_wall_003', .20, 0., .3, .92, bump=.7, wear=w, worn='#c4bcae', worn_metal=0., worn_rough=.95, wear_width=.004, dirt=d, blotch=.35, scratch=.1, soft=.002) for c, w, d in (('#978e80', .3, .35), ('#aba293', 0, .15))]; irn = castiron(color='#45403c', rust=.55)
    o = turned([(.030, .0635), (.12, .0635), (.22, .0635), (.300, .0635), (.312, .061), (.318, .053), (.320, .030), (.320, 0), (.320, -.030), (.318, -.053), (.312, -.061), (.300, -.0635), (.22, -.0635), (.12, -.0635), (.030, -.0635)], st, 72)
    def chip(v):
        r = math.hypot(v.y, v.z); e = max(0, (r - .295) / .025) * (abs(v.x) / .064) ** 2; k = nz.noise(Vector((v.y * 11, v.z * 11, v.x * 9))) + .4 * nz.noise(v * 40); d = max(0, k - .22) * .055 * min(1, e); q = 1 - d / max(r, .01) - .003 * nz.noise(v * 25); return Vector((v.x * (1 - d * 3), v.y * q, v.z * q))
    warp(o, chip); N_ = 10
    c = boxy((.146, .078, .078), (0, 0, 0), irn, r=.004, seg=1); cut(c, boxy((.3, .040, .040), (0, 0, 0), darksteel(rust=.4), r=0)); ring(boxy((.008, .026, .062), (.0660, 0, .062), irn, r=.002, seg=1), 4, 'x'); ring(boxy((.008, .026, .062), (-.0660, 0, .062), irn, r=.002, seg=1), 4, 'x')
    with detail():
        for s in (-1, 1):
            for i in range(N_):
                a0 = i / N_ * TAU + .1; w = TAU / N_; P = [(.105 * cos(a0), .105 * sin(a0))] + [(.299 * cos(a0 + w * t / 5), .299 * sin(a0 + w * t / 5)) for t in range(6)] + [(.105 * cos(a0 + w), .105 * sin(a0 + w))]; nx, ny = -sin(a0) , cos(a0)
                for j in range(5):
                    lo = .005 + j * .037; Q = clip(clip(P, nx, ny, lo), -nx, -ny, -(lo + .028))
                    if len(Q) < 3: continue
                    ar = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1]))) / 2
                    if ar > 2.5e-4: slab([(s * y, z) for y, z in Q], .0045, (s * .0645, 0, 0), ld, 'x', .0008, 1)
    done('grindstone', 760, 384, sharp=50)


@thing
def pouffe():
    from mathutils import noise as nz
    n_ = 12
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); q = n.math('FRACT', n.math('DIVIDE', n.add(a, PI + .0001), TAU / 6)); c = n.mix(n.step(q, .496, .504), n.mix(1., c, lin('#e0b050'), 'MULTIPLY'), n.mix(1., c, lin('#3f8b86'), 'MULTIPLY')); gold = lin('#e3cf9c')
        t = n.math('ABSOLUTE', n.sub(n.math('FRACT', n.math('DIVIDE', n.add(a, PI), TAU / 12)), .5)); dash = n.step(n.math('SINE', n.mul(R, 620.)), -.3, .1); zig = n.math('ABSOLUTE', n.sub(R, n.add(.205, n.mul(t, .07)))); star = n.math('ABSOLUTE', n.sub(R, n.add(.055, n.mul(t, .10))))
        for d in (zig, star): c = n.mix(n.step(d, .0018, .0034, .85, 0.), c, gold)
        return n.mix(n.mul(band(n, t, .435, .452, .004), dash), c, gold), r, m
    l = leather(color='#e4ded2', own=0., size=.2, contrast=.8, wear=.25, worn='#c7a47c', dirt=.38, rough=.5, coat=coat); pip = leather(color='#8c3222', own=0., wear=.3, dirt=.35)
    o = turned([(0, .150), (.035, .148), (.09, .157), (.15, .156), (.21, .140), (.255, .112), (.286, .072), (.300, .030), (.302, 0), (.300, -.030), (.286, -.072), (.255, -.112), (.21, -.140), (.15, -.156), (.09, -.157), (.035, -.148), (0, -.150)], l, 72, 80); S_ = lambda a: abs(sin(a * n_ / 2))
    def puff(v): r = math.hypot(v.y, v.z); a = math.atan2(v.y, v.z); k = min(1, r / .1); f = 1 + .016 * k * (S_(a) ** .6 - 1) + .006 * nz.noise(v * 12); return Vector((v.x * (1 + .045 * k * (S_(a) ** .6 - 1) + .03 * nz.noise(v * 9 + Vector((3, 0, 0)))), v.y * f, v.z * f))
    warp(o, puff)
    with detail(): torus(.2995, .0062, (0, 0, 0), pip, 'x', 72, 8)
    for s in (-1, 1): ball(.026, (s * .150, 0, 0), pip, (.45, 1, 1), 14, 8)
    done('pouffe', 900, 384, sharp=60, cage=.009)


@thing
def stationclock():
    g = paint(color='#2f4a40', rough=.35, wear=.35, rust=.12, dirt=.4); br = brass(dirt=.5); bk = paint(color='#1b1816', wear=0, dirt=.05, rough=.5); red = paint(color='#b02a1e', wear=0, dirt=.05); C, H_ = .010, .055
    def dial(n, c, r, m, k): x, y, z, R, a = pol(n); q = n.step(n.add(R, n.mul(k['mid'], .09)), .24, .31); c = lay(n, n.mul(q, .45), c, '#8a6a3a'); return lay(n, n.math('MAXIMUM', band(n, R, .2445, .2470, .0008), band(n, R, .2300, .2320, .0008)), c, '#1b1816'), r, m
    d = china(color='#e9e0c8', rough=.3, dirt=.12, wear=0, coat=dial)
    turned([(.302, -.027), (.302, .047)], g, 44)
    for s in (-1, 1):
        X = lambda h: C + s * h
        turned([(.300, X(.036)), (.3045, X(.044)), (.294, X(.055)), (.279, X(.052)), (.271, X(.0375))], br, 44, 60); turned([(0, X(.0385)), (.274, X(.0385))], d, 44)
        with detail():
            for i in range(60): a = i / 60 * TAU; big = i % 5 == 0; on(boxy((.0085 if big else .0030, .0160, .001), (.2380 * sin(a), .2380 * cos(a), 0), bk, (0, 0, -math.degrees(a)), 0), X(.0390), s)
            for i in range(12): a = i / 12 * TAU; word('?' if i == 7 else str(i or 12), .058, X(.0390), s, bk, .190 * sin(a), .190 * cos(a) - .003, 0, SERIF, .0005)
            word('DUSTON', .038, X(.0390), s, bk, 0, -.080, 0, SERIF, .0005); word('JUNCTION', .025, X(.0390), s, bk, 0, -.114, 0, SERIF, .0005)
            for a, P, m, h in ((-54, [(-.010, -.045), (-.006, .10), (-.013, .112), (0, .150), (.013, .112), (.006, .10), (.010, -.045)], bk, .0400), (32, [(-.008, -.055), (-.0045, .19), (0, .224), (.0045, .19), (.008, -.055)], bk, .0408), (98, [(-.004, -.07), (-.0015, .215), (.0015, .215), (.004, -.07)], red, .0414)): on(slab(P, .001, (0, 0, 0), m, 'z', 0, rot=(0, 0, -a)), X(h), s)
            on(cyl(.014, .003, (0, 0, 0), br, 'z', 20, .0008), X(.0420), s)
    boxy((.052, .060, .022), (C, 0, .305), g, r=.004, seg=1); torus(.021, .0055, (C, 0, .330), br, 'y', 16, 6)
    done('stationclock', 1000, 384, cage=.004)


@thing
def roundsign():
    def hole(n, c, d, k): c = lay(n, n.mul(n.step(n.add(d, n.mul(k['mid'], .02)), .022, .036, 1., 0.), .85), c, '#6b3517'); c = lay(n, n.step(d, .0095, .0115, 1., 0.), c, '#a9a49b'); return lay(n, n.step(d, .0065, .0080, 1., 0.), c, '#0b0908')
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); c = lay(n, n.step(R, .2245, .2265, 1., 0.), c, n.mix(k['big'], lin('#e9e2d0'), lin('#cfc3a4'))); st = n.mul(n.step(n.noise(.035, 7., 4., .6, (1, 3., .35)), .56, .72), n.step(z, .15, -.25)); c = lay(n, n.mul(st, .5), c, '#7a4a28')
        for u, v in ((.135, .150), (-.185, .035), (-.09, -.185)): c = hole(n, c, n.math('SQRT', n.add(n.math('POWER', n.sub(y, u), 2.), n.math('POWER', n.sub(z, v), 2.))), k)
        return c, r, m
    p = paint(color='#b32b20', rough=.45, wear=.3, rust=.22, dirt=.3, coat=coat); g = zinc(); bk = paint(color='#1f1c1a', wear=0, dirt=.2); blu = paint(color='#27416e', wear=0, dirt=.1)
    o = turned([(0, .0165), (.09, .0165), (.18, .0165), (.262, .0165), (.284, .017), (.292, .020), (.298, .019), (.300, .014), (.300, -.014), (.298, -.019), (.292, -.020), (.284, -.017), (.262, -.0165), (.18, -.0165), (.09, -.0165), (0, -.0165)], p, 48, 50)
    def bend(v): r = math.hypot(v.y, v.z); v.x += .006 * math.exp(-((v.y - .19) ** 2 + (v.z - .20) ** 2) / .006) + .0025 * sin(v.y * 9) * (r > .1); return v
    warp(o, bend)
    for s in (-1, 1):
        for z in (-.20, .19): bolt((s * .0163, 0, z), 'x' if s > 0 else '-x', .0095, g, .006)
        with detail(): word('40', .300, s * .0172, s, bk, 0, .032, 0, FAT, .002, bold=.002); word('ish', .110, s * .0174, s, blu, .075, -.128, 8, HAND, .002)
    done('roundsign', 620, 416)


@thing
def bikewheel():
    def tread(n, c, r, m, k): x, y, z, R, a = pol(n); w = band(n, n.math('ABSOLUTE', x), .0135, .0155, .001); return lay(n, n.mul(w, .7), c, '#a08a62'), r, m
    t = rubber(color='#2a2928', dust=0., dirt=.45, wear=.35, worn='#6a655c', coat=tread); ch = chrome(rough=.24, rust=.22, dirt=.4); al = steel(rust=.12); sp = steel(color='#b9bbba', rough=.3, dirt=.25, rust=.08, wear=0)
    turned([(.304, -.012), (.312, -.0175), (.324, -.0165), (.334, -.009), (.338, 0), (.334, .009), (.324, .0165), (.312, .0175), (.304, .012)], t, 40, 80); turned([(.305, -.0125), (.300, -.0155), (.290, -.010), (.290, .010), (.300, .0155), (.305, .0125)], ch, 40, 60)
    turned([(0, -.040), (.0052, -.040), (.0052, -.031), (.011, -.031), (.012, -.0265), (.022, -.026), (.022, -.0225), (.010, -.019), (.010, .019), (.022, .0225), (.022, .026), (.012, .0265), (.011, .031), (.0052, .031), (.0052, .040), (0, .040)], al, 12, 40); [cyl(.0095, .005, (s * .0345, 0, 0), al, 'x', 6, 0) for s in (-1, 1)]
    for i in range(24):
        a = (i + .5) / 24 * TAU; s = 1 if i % 2 else -1; b = a + (.95 if i % 4 < 2 else -.95)
        if i != 9: rod((s * .0245, .0195 * cos(b), .0195 * sin(b)), (s * .003, .2895 * cos(a), .2895 * sin(a)), .0019, sp)
    rod((.0245, .019, -.004), (.040, .120, .085), .0019, sp); rod((0, .291, 0), (0, .262, 0), .0036, brass(), 6)
    boxy((.016, .030, .066), (0, -.080, .160), plastic(color='#d2591c', rough=.2, wear=.1, dirt=.2), (-26.6, 0, 0), .003, 1)
    done('bikewheel', 2000, 256, cull=False, ao_dist=.03)


@thing
def lifering():
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); return lay(n, n.step(n.math('SINE', n.mul(R, 900.)), .8, 1., 0., .10), c, '#2a1510'), r, m
    can = cloth(color='#cc451f', own=0., size=.10, rough=.75, bump=.45, wear=.3, worn='#e0b9a0', dirt=.35, coat=coat); wh = cloth(color='#e8e0cc', own=.05, size=.09, rough=.8, bump=.45, wear=.1, dirt=.4); rp = cloth(color='#c4ab78', own=.1, size=.03, dirt=.4, coat=lambda n, c, r, m, k: (shade(n, c, n.step(n.math('SINE', n.mul(n.add(n.add(pol(n)[0], pol(n)[3]), n.mul(pol(n)[4], .30)), 520.)), -.7, .5, .45, 1.1)), r, m))
    sec = lambda g=0.: [(.247 + (.071 + g) * cos(i / 10 * TAU), -(.070 + g) * sin(i / 10 * TAU)) for i in range(11)]; o = lathe(sec(), (0, 0, 0), can, 'x', 40, 80); lumps(o, .09, .0025, 3)
    for i in range(4):
        with detail(): b = lathe(sec(.0035), (0, 0, 0), wh, 'x', 6, 80, arc=30)
        apply(b); b.data.transform(Matrix.Rotation(i * PI / 2 + PI / 4 - math.radians(15), 4, 'X')); a0 = PI / 4 + i * PI / 2
        A = lambda t, r, x=0.: (x, r * cos(a0 + t), r * sin(a0 + t)); tube([A(.0, .318), A(.22, .326), A(.50, .338), A(PI / 4, .343 if i % 2 else .336), A(PI / 2 - .5, .338), A(PI / 2 - .22, .326), A(PI / 2, .318)], .0075, rp, 6, 2)
        with detail():
            for t in (-.235, .235): tube([(p[1], p[0] * cos(a0 + t), p[0] * sin(a0 + t)) for p in sec(.0045)], .0010, rp, 6, 2)
    for s in (-1, 1):
        for w, low in (('S.S. DUSTY', 0), ('NO SEA', 1)): hug(arc(w, .070, .224 if not low else .270, 0, s, paint(color='#f2ead6', wear=0, dirt=0, scratch=0), bool(low), depth=.0009, bold=.0008), lambda r: s * (.0016 + .070 * math.sqrt(max(0, 1 - ((r - .247) / .071) ** 2))))
    done('lifering', 960, 352, cage=.008, sharp=60)


@thing
def logslice():
    from mathutils import noise as nz
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); y1, z1 = n.add(y, -.022), n.add(z, .016); q = n.math('SQRT', n.add(n.mul(y1, y1), n.mul(n.mul(z1, z1), 1.10))); a1 = n.math('ARCTAN2', y1, z1); w = n.add(q, n.add(n.mul(n.sub(n.noise(.11, 3., 3.), .5), .030), n.mul(n.sub(k['mid'], .5), .004))); u = n.math('POWER', n.math('MAXIMUM', w, .001), .85)
        g = n.math('POWER', n.math('FRACT', n.mul(u, 58.)), 2.2); c = shade(n, c, n.lerp(g, 1.12, .55)); c = lay(n, n.mul(n.step(w, .10, .19, 1., 0.), .45), c, '#7a4422'); c = lay(n, n.step(w, .004, .008, 1., 0.), c, '#2a170c')
        t = n.math('ABSOLUTE', n.math('SINE', n.add(n.mul(a1, 4.5), n.mul(n.sub(n.noise(.06, 8.), .5), .8)))); ck = n.mul(n.step(n.math('DIVIDE', n.mul(t, q), 1.), .0008, .0022, 1., 0.), n.step(n.add(q, n.mul(k['big'], .12)), .10, .14)); c = lay(n, n.mul(ck, .85), c, '#20120a')
        saw = n.step(n.math('SINE', n.mul(n.add(y, n.mul(z, .35)), 700.)), .6, 1.); return shade(n, c, n.lerp(saw, 1., .86)), r, m
    w = surface('endgrain', '#bc9060', rough=.85, bump=.35, wear=.1, worn='#d8b184', worn_metal=0., dirt=.3, blotch=.3, scratch=0., coat=coat); bk = surface('bark', '#5b4232', 'pine_bark', .30, .45, 1.1, .95, bump=1.6, wear=.2, worn='#8a6a4c', worn_metal=0., worn_rough=.95, dirt=.35, scratch=0.)
    F = lambda a: 1 + .016 * sin(2 * a + 1) + .011 * sin(3 * a + 2.2) + .007 * sin(7 * a); grow = lambda v: Vector((v.x, v.y * F(math.atan2(v.y, v.z)), v.z * F(math.atan2(v.y, v.z))))
    a = turned([(0, .078), (.10, .078), (.20, .0785), (.279, .078), (.279, -.078), (.20, -.0785), (.10, -.078), (0, -.078)], w, 64); b = turned([(.276, .076), (.284, .080), (.293, .075), (.297, .050), (.298, .02), (.298, -.02), (.297, -.050), (.293, -.075), (.284, -.080), (.276, -.076)], bk, 96, 60)
    warp(a, grow)
    def rough(v): v = grow(v); r = math.hypot(v.y, v.z); t = math.atan2(v.y, v.z); d = .010 * (abs(nz.noise(Vector((t * 9, v.x * 5, 1)))) - .3) + .004 * nz.noise(Vector((t * 26, v.x * 22, 4))); k = 1 + (d if r > .28 else 0) / r; return Vector((v.x, v.y * k, v.z * k))
    warp(b, rough)
    wedge = lambda: slab([(.034, .008), (.150, .1535), (.250, .226), (.232, .248), (.140, .1615)], .4, (0, 0, 0), surface('split', '#6e4526', rough=.9, wear=0, dirt=.6, scratch=0), 'x', 0); cut(a, wedge()); cut(b, wedge()); done('logslice', 820, 416, sharp=50)


@thing
def gong():
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); v = n.voronoi(.021, 3.); h = n.step(v, .15, .75, 1.16, .82); mid = band(n, R, .088, .268, .003); c = n.mix(mid, lay(n, .72, c, '#2c1c10'), shade(n, c, h)); r = n.lerp(mid, .62, n.clamp(n.add(r, n.mul(v, .15)))); ln = 0.
        for q in (.091, .096, .176, .259, .265): ln = n.math('MAXIMUM', ln, band(n, R, q - .0012, q + .0012, .0008))
        return lay(n, n.mul(ln, .8), c, '#33200e'), r, n.lerp(mid, .55, m)
    b = brass(color='#bd964a', rough=.30, dirt=.15, wear=0, scratch=.2, coat=coat); red = cloth(color='#9c2a1f', own=0., size=.03, dirt=.3, coat=lambda n, c, r, m, k: (shade(n, c, n.step(n.math('SINE', n.mul(n.add(pol(n)[1], pol(n)[2]), 420.)), -.5, .5, .5, 1.1)), r, m))
    o = turned([(0, .033), (.030, .031), (.052, .022), (.066, .011), (.085, .007), (.17, .006), (.262, .003), (.300, -.001), (.318, -.007), (.328, -.018), (.330, -.029), (.327, -.030), (.323, -.019), (.314, -.011), (.298, -.005), (.262, -.001), (.17, .002), (.085, .003), (.062, .007), (.048, .018), (.028, .027), (0, .029)], b, 48, 60)
    lumps(o, .05, .0016, 2); [tube([(-.030, s * .094, .268), (-.012, s * .095, .272), (.007, s * .095, .278), (.012, s * .092, .298), (.004, s * .080, .336), (.0, s * .040, .382), (0, 0, .399)], .0065, red, 6, 3) for s in (-1, 1)]; ball(.012, (0, 0, .397), red, (1, 1.3, .85), 10, 6); [ball(.011, (-.018, s * .094, .268), red, (.8, 1, 1), 10, 6) for s in (-1, 1)]
    done('gong', 900, 400, cage=.004, sharp=50)


@thing
def hugecog():
    def oil(n, c, r, m, k): x, y, z, R, a = pol(n); q = n.mul(n.step(n.add(R, n.mul(n.sub(k['mid'], .5), .05)), .268, .300), n.sub(1., n.mul(k['edge'], .9))); w = n.step(n.add(k['big'], n.mul(k['mid'], .5)), .60, .80); return lay(n, n.mul(q, n.lerp(w, .75, .3)), c, '#14100c'), n.lerp(q, r, .28), m
    irn = castiron(color='#6c665f', rust=.34, wear=.55, worn='#a7a39b', dirt=.5, coat=oil); hub = castiron(color='#6a665f', rust=.25, wear=.5, dirt=.6); n = 22; p = TAU / n; P = []
    for i in range(n):
        tip = .309 if i == 5 else .335; P += [(r * cos((i + f) * p), r * sin((i + f) * p)) for f, r in ((-.33, .287), (-.25, .298), (-.19, (.298 + tip) / 2 + .003), (-.115, tip), (.115, tip - (.004 if i == 5 else 0)), (.19, (.298 + tip) / 2 + .003), (.25, .298), (.33, .287))]
    slab(P, .104, (0, 0, 0), irn, 'x', 0, 1, holes=[round_(36, .246)]); slab(round_(40, .250), .034, (0, 0, 0), irn, 'x', 0, 1, holes=[round_(16, .050, (.162 * cos(i / 5 * TAU + .3), .162 * sin(i / 5 * TAU + .3))) for i in range(5)] + [round_(16, .05)])
    r = apply(boxy((.074, .014, .182), (0, 0, .158), irn, r=.004, seg=1)); r.data.transform(Matrix.Rotation(.3 + PI / 5 - PI / 2, 4, 'X')); ring(r, 5, 'x')
    turned([(.032, .055), (.060, .055), (.066, .050), (.074, .012), (.074, -.012), (.066, -.050), (.060, -.055), (.032, -.055), (.032, .055)], hub, 26)
    with detail():
        for s in (-1, 1): boxy((.001, .013, .014), (s * .0552, 0, .038), darksteel(color='#0c0a09', wear=0, metal=0.), r=0)
    done('hugecog', 1150, 384, cage=.004)


@thing
def silverplatter():
    def coat(n, c, r, m, k):
        x, y, z, R, a = pol(n); w = n.math('SINE', n.mul(a, 16.)); w2 = n.math('SINE', n.mul(a, 8.)); wa = n.math('ABSOLUTE', w2); ln = n.math('MAXIMUM', band(n, R, .1835, .1850, .0007), band(n, R, .2045, .2060, .0007))
        for lo, h, s in ((.150, .024, wa), (.143, .024, wa), (.030, .045, wa), (.024, .034, wa), (.224, .009, w), (.224, -.009, w)): ln = n.math('MAXIMUM', ln, n.step(n.math('ABSOLUTE', n.sub(R, n.add(lo, n.mul(s, h)))), .0006, .0019, 1., 0.))
        c = lay(n, n.mul(ln, .75), c, '#2e2a24'); ta = n.mul(n.step(n.add(k['big'], n.mul(k['cavity'], .4)), .52, .85), .4); return lay(n, ta, c, '#7d6a4c'), n.clamp(n.add(r, n.mul(ln, .3))), m
    s = chrome(color='#c3c6c9', rough=.16, dirt=0, wear=0, scratch=.6, worn='#9a9890', coat=coat)
    o = turned([(0, -.005), (.184, -.005), (.206, .008), (.244, .013), (.264, .018), (.264, .010), (.244, .009), (.206, .003), (.188, -.010), (.178, -.0085), (0, -.0085)], s, 60, 55)
    def rim(v): r = math.hypot(v.y, v.z); a = math.atan2(v.y, v.z); e = max(0, (r - .240) / .025); q = 1 + (.012 * abs(sin(a * 10)) - .012) * e; v.x += .0012 * sin(a * 40) * e; return Vector((v.x, v.y * q, v.z * q))
    warp(o, rim); dent(o, (.09, -.07, .03, .002), (-.05, .11, .025, .0015))
    with detail(): word('S', .055, -.0047, 1, darksteel(color='#4a4438', wear=0), 0, 0, 0, FONT % 'georgiaz', .0004); arc('SILVER - ISH', .016, .150, -.0088, -1, darksteel(color='#4a4438', wear=0), True, SERIF, .0004); [on(boxy((.011, .014, .0008), (u, -.105, 0), darksteel(color='#5a5346', wear=0), r=.0003, seg=1), -.0087, -1) for u in (-.018, 0, .018)]
    done('silverplatter', 960, 384)


run()
