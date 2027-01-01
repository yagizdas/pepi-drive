import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
import forge
# Guns. Forward (the game's -z) is Blender's +y here, up is z, the right side is +x; the fist is at 0. Muzzle, sights and the hinge of `slide` are where mods/items.js has them: { muzzle, sight, slide }


# ------------------------------------------------------------------ helpers
_obj = forge._obj


def loft(secs, mat, n=14, smooth=45):
    """a skin over sections (y, z, angle, width, height, p[, x]) one after the other. angle 0: the section stands upright (height = z), 90: it lies (height = y, for grips). p: 2 an ellipse, 6 nearly a box; (p above, p below)"""
    bm = bmesh.new(); rings = []
    for s in secs:
        y, z, a, w, h, p = s[:6]; x0 = s[6] if len(s) > 6 else 0; a = math.radians(a); pu, pd = p if isinstance(p, tuple) else (p, p); l = []
        for i in range(n):
            t = (i + .5) / n * TAU; c, q = cos(t), sin(t); e = 2 / (pu if q > 0 else pd); u = math.copysign(abs(c) ** e, c) * w / 2; v = math.copysign(abs(q) ** e, q) * h / 2; l.append(bm.verts.new((x0 + u, y + v * sin(a), z + v * cos(a))))
        rings.append(l)
    for a, b in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return _obj(bm, mat, (0, 0, 0), (0, 0, 0), smooth)


def _spline(pts, k):
    if k < 2: return [Vector(p) for p in pts]
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(k): t = i / k; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]


def strip(pts, w, t, mat, k=3, x=0., wide=None):
    """a flat bar bent in the plane of the gun through (y, z), w wide (across), t thick: trigger guards, triggers, springs. wide: factor of w at every point"""
    P = _spline([(*p, 0) for p in pts], k); bm = bmesh.new(); r = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); m = Vector((-d.y, d.x, 0)) * t / 2; f = i / (len(P) - 1) * (len(pts) - 1); j = min(int(f), len(pts) - 2); ww = w / 2 * (1 if not wide else wide[j] + (wide[j + 1] - wide[j]) * (f - j)); r.append([bm.verts.new((x + sx * ww, p.x + s * m.x, p.y + s * m.y)) for sx, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(r, r[1:]):
        for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(r[0]); bm.faces.new(r[-1]); return _obj(bm, mat, (0, 0, 0), (0, 0, 0), 40)


def checker(o, side, poly, mat, pitch=.0026, h=.0006):
    """cut checkering: little pyramids on the side (1 right, -1 left) of o inside the outline (y, z). A detail"""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); tree = BVHTree.FromBMesh(bm); bm.free(); bm = bmesh.new(); ys, zs = [p[0] for p in poly], [p[1] for p in poly]
    def inside(y, z):
        k = False
        for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
            if (b > z) != (d > z) and y < (c - a) * (z - b) / (d - b) + a: k = not k
        return k
    for i in range(int((max(ys) - min(ys)) / pitch) + 1):
        for j in range(int((max(zs) - min(zs)) / pitch * 2) + 1):
            y = min(ys) + (i + (j % 2) * .5) * pitch; z = min(zs) + j * pitch / 2 * 1.3
            if not inside(y, z): continue
            c, n, _, _ = tree.ray_cast(Vector((side * .2, y, z)), Vector((-side, 0, 0)))
            if c is None: continue
            u = Vector((0, 1, 0)); u = (u - n * u.dot(n)).normalized(); v = n.cross(u); q = [bm.verts.new(c + d - n * .0001) for d in (u * pitch * .46, v * pitch * .6, -u * pitch * .46, -v * pitch * .6)]; t = bm.verts.new(c + n * h)
            for a, b in zip(q, q[1:] + q[:1]): bm.faces.new((a, b, t))
    q = _obj(bm, mat, (0, 0, 0), (0, 0, 0), 10); q['detail'] = True; return q


def screw(at, axis, r, mat, turn=None):
    """a slotted head, only in the picture"""
    neg = -1 if axis[0] == '-' else 1; a = axis[-1]; d = Vector({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[a]) * neg; turn = (sum(at) * 9e4) % 180 if turn is None else turn
    with detail(): cyl(r * 1.18, .0008, Vector(at) + d * .0001, BLACK(), a, 16, 0); cyl(r, .0016, Vector(at) + d * .0003, mat, a, 16, .0003); boxy({'x': (.0004, r * 2, r * .34), 'y': (r * 2, .0004, r * .34), 'z': (r * 2, r * .34, .0004)}[a], Vector(at) + d * .0011, BLACK(), {'x': (turn, 0, 0), 'y': (0, turn, 0), 'z': (0, 0, turn)}[a], 0)


def BLACK():
    if 'hole' not in bpy.data.materials: surface('hole', '#0b0a09', rough=.9, bump=0, wear=0, dirt=0, scratch=0, blotch=0, soft=0)
    return bpy.data.materials['hole']


def barrel(y0, y1, z, r0, r1, bore, mat, x=0., seg=16, steps=(), crown=.0012):
    """a turned barrel, muzzle at y1, bored: one can look into it. steps: more (y, r) between"""
    b = lathe([(r0, y0), *[(r, y) for y, r in steps], (r1, y1 - crown), (r1 - crown, y1), (bore + .0008, y1), (bore, y1 - .0010)], (x, 0, z), mat, 'y', seg); lathe([(bore + .0004, y1 - .0006), (bore * .97, y1 - .022), (0, y1 - .022)], (x, 0, z), BLACK(), 'y', seg); return b


def binding(y0, y1, z, w, h, p, mat, r=.0011, n=14, thick=None, slant=0.):
    """wire or cord wound round something: a sleeve, the single turns are only in the picture"""
    t = thick or r * 1.6; loft([(y0, z, 0, w + t * 1.4, h + t * 1.4, p), (y0 + .0008, z, 0, w + t * 2, h + t * 2, p), (y1 - .0008, z, 0, w + t * 2, h + t * 2, p), (y1, z, 0, w + t * 1.4, h + t * 1.4, p)], mat, n, 60); m = max(1, round((y1 - y0) / (r * 2.05))); st = (y1 - y0) / m; pts = []
    for i in range(m * 20 + 1): a = i / 20 * TAU; c, q = cos(a), sin(a); e = 2 / p; pts.append((math.copysign(abs(c) ** e, c) * (w / 2 + t - r * .45), y0 + st * (.5 + (i / 20) * (m - 1) / m) + slant * q, z + math.copysign(abs(q) ** e, q) * (h / 2 + t - r * .45)))
    with detail(): tube(pts, r, mat, 8, 1, smooth=False)


def done(name, tris, tex, cage=.0018, **k): finish(name, tris=tris, tex=tex, nor=int(tex * .56), mrt=int(tex * .42), cage=cage, **{'q': 72, **k})


def on(o, side, pts, k=5):
    """points (y, z) laid on the side of o, with a curve through them"""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); tree = BVHTree.FromBMesh(bm); bm.free(); l = []
    for p in _spline([(*p, 0) for p in pts], k):
        c = tree.ray_cast(Vector((side * .2, p.x, p.y)), Vector((-side, 0, 0)))[0]
        if c: l.append(c)
    return l


def thin(o, n):
    """a scan with fewer triangles before it is joined to the rest, so that it does not eat them all"""
    apply(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / forge._count(o.data)); return apply(o)


def wrapped(secs, mat, turns, t=.0016, n=14):
    """tape or cloth wound round a loft: its sections a little thicker, and the edges of the turns in the picture"""
    g = lambda s, d: (*s[:3], s[3] + d * 2, s[4] + d * 2, *s[5:]); loft([g(secs[0], t * .5), *[g(s, t) for s in secs], g(secs[-1], t * .5)], mat, n, 60)
    def at(f): f *= len(secs) - 1; i = min(int(f), len(secs) - 2); return tuple(a + (b - a) * (f - i) for a, b in zip(secs[i], secs[i + 1]))
    with detail():
        for i in range(turns): s = at((i + .15) / turns); q = at((i + .85) / turns); d = 3 * (-1) ** i; loft([g((s[0], s[1], s[2] + d, *s[3:]), t + .0009), g((q[0], q[1], q[2] + d, *q[3:]), t + .0002)], mat, n, 60)


# ------------------------------------------------------------------ surfaces
def walnut(name='walnut', **k): return timber(name, **{**dict(color='#a8683c', tex='wood_table_001', size=.22, own=.12, contrast=1.05, rough=.48, bump=.25, wear=.22, worn='#a8784a', dirt=.3, grain='y', scratch=.35), **k})
def grooved(wd):
    """the same wood for what is cut into it: its many edges are not worn white"""
    return walnut('cut', color=wd, wear=0, dirt=.45)
def blued(name='blued', **k): return darksteel(name, **{**dict(color='#4a4b4e', rough=.38, metal=.85, wear=.5, worn='#a19d94', worn_rough=.3, dirt=.3, scratch=.45, rust=.06, blotch=.25), **k})
def nickel(name='nickel', **k): return steel(name, **{**dict(color='#bdb8ac', rough=.22, metal=.95, wear=.34, worn='#76695a', worn_rough=.5, dirt=.42, scratch=.45, rust=.08, blotch=.15), **k})
def bright(name='bright', **k): return steel(name, **{**dict(color='#b4b2ac', rough=.28, wear=.25, dirt=.3), **k})


# ------------------------------------------------------------------ the guns
@thing
def snub():
    ni = nickel(); dk = blued('case', color='#4a4540', rust=.12); wd = walnut(color='#96592f', size=.16, grain='z'); br = brass(); ct = grooved('#96592f')
    # frame with the window for the drum, the back of the grip is part of it
    slab([(.078, .0725), (.0805, .068), (.0805, .030), (.077, .019), (.066, .0105), (.004, .0105), (-.002, .002), (-.0055, -.012), (-.012, -.040), (-.0185, -.070), (-.022, -.0835), (-.0535, -.0835), (-.055, -.076), (-.0475, -.050), (-.0400, -.020), (-.0375, .000), (-.0400, .016), (-.0415, .028), (-.036, .046), (-.026, .058), (-.017, .068), (-.008, .0755)], .0155, (0, 0, 0), ni, 'x', .0016, 2, holes=[[(.0185, .0165), (.0715, .0165), (.0715, .0668), (.0185, .0668)]])
    lathe([(0, -.0015), (.010, -.001), (.0185, .006), (.0208, .012), (.0208, .0178), (0, .0178)], (0, 0, .042), ni, 'y', 18)                    # recoil shield
    # drum
    d = lathe([(0, .0195), (.0205, .0195), (.0232, .0222), (.0236, .026), (.0236, .0655), (.0215, .0700), (.0125, .0706), (0, .0706)], (0, 0, .042), blued('drum', wear=.55), 'y', 30); fl = []
    for i in range(6): a = i / 6 * TAU + PI / 6; fl.append(lathe([(0, .036), (.0040, .0375), (.0066, .0425), (.0070, .049), (.0070, .080), (0, .080)], (.0278 * cos(a), 0, .042 + .0278 * sin(a)), None, 'y', 12))
    cut(d, *fl)
    with detail():
        for i in range(6): a = i / 6 * TAU + PI / 2; c = (.0148 * cos(a), .0707, .042 + .0148 * sin(a)); cyl(.0052, .0006, c, BLACK(), 'y', 14, 0); q = a + .12; boxy((.0036, .0060, .0008), (.0236 * cos(q), .0275, .042 + .0236 * sin(q)), BLACK(), (0, 90 - math.degrees(q), 0), .0003, 1)
    # barrel, its rib, the rod under it
    barrel(.078, .158, .0565, .0104, .0094, .0050, ni, steps=[(.086, .0098)]); slab([(.080, .058), (.153, .058), (.1535, .0690), (.080, .0705)], .0062, (0, 0, 0), ni, 'x', .0008, 1); slab([(.079, .037), (.112, .037), (.119, .042), (.119, .052), (.079, .052)], .0112, (0, 0, 0), ni, 'x', .0022, 2)
    cyl(.0030, .020, (0, .124, .0425), dk, 'y', 8, 0); cyl(.0046, .0075, (0, .133, .0425), dk, 'y', 10, .001, bseg=1)
    slab([(.122, .068), (.1505, .068), (.1505, .0800), (.1475, .0818), (.144, .0812)], .0034, (0, 0, 0), dk, 'x', .0005, 1)                   # front sight
    for s in (-1, 1): boxy((.0044, .009, .0075), (s * .0046, -.0025, .0772), ni, r=.0008, seg=1)                                          # and the notch
    # hammer, trigger and its guard, thumb latch
    slab([(-.014, .050), (-.019, .066), (-.024, .0725), (-.036, .0770), (-.0445, .0765), (-.0450, .0740), (-.0385, .0710), (-.0335, .0640), (-.0320, .050)], .0072, (0, 0, 0), dk, 'x', .0010, 1)
    with detail(): [boxy((.0070, .0006, .0008), (0, -.0365 - i * .0016, .0772), BLACK(), r=0) for i in range(5)]
    strip([(.067, .0125), (.0675, -.004), (.0575, -.0175), (.038, -.0225), (.017, -.0195), (.0025, -.009), (-.004, -.003)], .0082, .0026, ni, 3); strip([(.024, .013), (.0265, .002), (.0325, -.0085), (.0410, -.0135)], .0062, .0040, dk, 3, wide=[1.1, 1, .9, .8])
    boxy((.0050, .013, .0085), (-.0100, -.010, .047), dk, (14, 0, 0), .0012, 1)
    # grip: two halves of walnut on the frame
    g = loft([(-.0165, .0115, 90, .0225, .0290, 3), (-.0170, .0060, 90, .0280, .0345, 2.6), (-.0190, -.012, 90, .0300, .0330, 2.4), (-.0245, -.036, 90, .0290, .0325, 2.3), (-.0315, -.060, 90, .0305, .0350, 2.4), (-.0355, -.076, 90, .0320, .0365, 2.6), (-.0365, -.0825, 90, .0270, .0325, 3)], wd, 18)
    for s in (-1, 1): checker(g, s, [(-.008, -.014), (-.032, -.010), (-.0355, -.030), (-.0435, -.058), (-.0205, -.062)], ct, .0025); screw((s * .0148, -.0225, .0005), 'x' if s > 0 else '-x', .0032, br); screw((s * .0079, .061, .0135), 'x' if s > 0 else '-x', .0026, dk); screw((s * .0079, -.024, .040), 'x' if s > 0 else '-x', .0028, dk)
    with detail(): tube([(.0079, .012, .014), (.0079, -.004, .030), (.0079, -.012, .045), (.0079, -.014, .058), (.0079, .010, .0685)], .0004, BLACK(), 6, 4); text('SPECIAL .38', .0052, (-.0098, .118, .0575), BLACK(), '-x', .0003); text('No 417', .0050, (-.0079, .046, .0135), BLACK(), '-x', .0003)
    torus(.0055, .0011, (0, -.040, -.0885), dk, 'x', 14, 5); done('snub', 1550, 384, .0016)


def fade(o):
    """the bright blue tape of the scan: old and nearly black"""
    for m in o.data.materials:
        n = N(m.node_tree); r = m.node_tree.nodes['F_color']; c = r.inputs[0].links[0].from_socket; p = n.new('ShaderNodeSeparateColor'); n.put(p.inputs[0], c); w = n.step(n.sub(p.outputs[2], p.outputs[0]), .02, .10); k = n.add(.45, n.mul(p.outputs[2], 1.6)); n.put(r.inputs[0], n.mix(w, c, n.mix(1., lin('#2b3138'), k, 'MULTIPLY')))


@thing
def deskpistol():
    k = 1.25; bore = .067; at = (0, .213 - .174 * k, bore - .2106 * k); dk = blued(); st = bright(); br = brass()
    o = scan('service_pistol', keep='pistol_b$|hammer_b|trigger_b', rot=(0, 0, 90), k=k, at=None, bright=1.25); o.location = at; fade(o)
    with part('slide', 'off'):
        s = scan('service_pistol', keep='slide_b', rot=(0, 0, 90), k=k, at=None, bright=1.25); s.location = at
        boxy((.0215, .024, .0075), (.0, -.014, .0828), dk, r=.001, seg=1); slab([(-.0095, .080), (.0095, .080), (.0105, .0995), (.0030, .0995), (.0030, .0925), (-.0030, .0925), (-.0030, .0995), (-.0105, .0995)], .0032, (0, -.0235, 0), dk, 'y', .0004, 1)      # the tall sight somebody made for it
        for x in (-.0075, .0075): screw((x, -.010, .0866), 'z', .0026, st)
        cyl(.0032, .0030, (.0120, -.0225, .0905), st, 'x', 10, .0004, bseg=1)
    c = lathe([(.0112, .204), (.0128, .2052), (.0128, .2285), (.0118, .2295), (.0072, .2295), (.0066, .2285), (.0066, .214), (0, .214)], (0, 0, bore), dk, 'y', 20); cut(c, *[boxy((.0060, .0045, .02), (0, y, bore + .014), None, r=0) for y in (.2125, .2205)])
    slab([(.1860, .079), (.2085, .079), (.2075, .0990), (.2050, .1000), (.2025, .0990)], .0036, (0, 0, 0), dk, 'x', .0005, 1); ball(.0021, (0, .2025, .0982), br, seg=8, rings=5)
    boxy((.0265, .050, .0065), (0, -.0205, -.0800), dk, (-3, 0, 0), .0015, 1); done('deskpistol', 4400, 512, .002)


def ywhere(n, lo, hi, soft=.01, noise=.02, off=9.):
    """1 where y (along the barrel) is between lo and hi, with a ragged border"""
    p = n.new('ShaderNodeSeparateXYZ'); n.put(p.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); y = n.add(p.outputs[1], n.mul(n.sub(n.noise(.03, off), .5), noise * 2)); return n.mul(n.step(y, lo - soft, lo + soft), n.sub(1., n.step(y, hi - soft, hi + soft)))


@thing
def fencerifle():
    def hewn(n, c, r, m, k): w = ywhere(n, -.165, -.030); return n.mix(n.mul(w, .75), c, n.mix(1., lin('#c08a52'), n.mix(.55, n.mul(n.lum(c), 2.2), 1.), 'MULTIPLY')), n.lerp(w, r, .6), m
    post = timber('post', color='#c4b89c', tex='rough_wood', size=.30, own=.15, contrast=.9, rough=.85, bump=.9, wear=.3, worn='#d3c4a4', dirt=.22, grain='y', scratch=.1, coat=hewn); dk = blued(rust=.22); st = bright(); wire = steel('wire', color='#9d9a92', rust=.35, dirt=.5); tin = steel('tin', color='#8d8a83', rust=.5, dirt=.5); rb = rubber(dust=.3); Z = .050
    b = loft([(-.336, -.0120, 0, .0440, .112, 7), (-.255, -.0080, 0, .0450, .106, 7), (-.185, -.0025, 0, .0445, .094, 6), (-.150, -.0020, 0, .0420, .078, 4), (-.120, -.0020, 0, .0375, .060, 2.8), (-.090, -.0030, 0, .0350, .053, 2.4), (-.060, .0040, 0, .0375, .058, 3), (-.040, .0110, 0, .0420, .062, 4.5), (.060, .0135, 0, .0450, .061, 6), (.130, .0130, 0, .0440, .056, 7), (.290, .0125, 0, .0420, .048, 7), (.420, .0125, 0, .0405, .043, 7)], post, 18); lumps(b, .045, .0016, 3)
    # what the post was before: cracks, staples with the end of the old wire, nail holes
    with detail():
        for s, l in ((1, [(-.334, -.018), (-.27, -.021), (-.22, -.017), (-.17, -.020)]), (1, [(.42, .012), (.35, .015), (.27, .012), (.20, .014)]), (-1, [(-.334, .010), (-.28, .013), (-.21, .009)]), (-1, [(.02, -.006), (.10, -.002), (.19, -.004), (.27, .001)])): tube([(s * .0216, y, z) for y, z in l], .0011, BLACK(), 6, 5, radii=[1.3, 1, .7, .2][:len(l)])
        for p in ((.0222, -.30, .022), (.0222, -.245, -.040), (-.0222, -.255, -.030), (.0215, .115, .002)): cyl(.0026, .001, p, BLACK(), 'x', 10, 0)
    for y, z in ((.235, .006), (-.232, .010)): tube([(-.0195, y, z - .010), (-.0255, y, z - .009), (-.0255, y, z + .009), (-.0195, y, z + .010)], .0013, tin, 6, 3)
    tube([(-.0243, .200, .003), (-.0243, .235, .006), (-.0250, .275, .007), (-.0275, .290, .014), (-.0265, .300, .010)], .0011, wire, 6, 4)
    for a in (0, 90): tube([(-.0243 + .004 * cos(math.radians(a)) * 0, .262, .000 if a else .006), (-.0275, .264, .0065), (-.0225 if a else -.029, .266, .013)], .0010, wire, 5, 3)
    boxy((.0440, .010, .112), (0, -.3395, -.012), rb, r=.0025, seg=1)
    with detail(): [boxy((.050, .0045, .0024), (0, -.3440, -.060 + i * .012), rb, (0, 12 * (-1) ** i, 0), .0004) for i in range(9)]; [screw((0, -.3447, z), '-y', .0040, tin) for z in (-.052, .028)]
    # the old action: tube open at the right for the bolt
    q = lathe([(.0095, -.052), (.0130, -.050), (.0130, .076), (.0145, .080), (.0145, .118), (.0125, .124), (0, .124)], (0, 0, Z), dk, 'y', 20); cut(q, boxy((.020, .068, .0135), (.0075, .036, Z + .0092), None, r=0)); boxy((.018, .155, .012), (0, .035, Z - .012), dk, r=.0015, seg=1)
    cyl(.0088, .130, (0, .012, Z), st, 'y', 14, .0008, bseg=1); lathe([(.0055, -.078), (.0088, -.076), (.0088, -.066), (.0065, -.062), (.0065, -.050)], (0, 0, Z), dk, 'y', 14); lathe([(0, -.093), (.0060, -.092), (.0078, -.088), (.0078, -.080), (.0050, -.077), (0, -.077)], (0, 0, Z), st, 'y', 12)
    tube([(.005, -.040, Z + .001), (.022, -.041, Z + .0005), (.036, -.0435, Z - .006), (.050, -.0465, Z - .017)], .0047, st, 8, 3, radii=[1.25, 1, .85, .9]); ball(.0092, (.0555, -.0475, Z - .0215), st, seg=12, rings=8)
    barrel(.115, .740, Z, .0118, .0088, .0042, dk, steps=[(.150, .0112), (.250, .0100)], seg=14)
    # sights
    boxy((.0140, .052, .0070), (0, .118, Z + .0140), dk, r=.0008, seg=1); strip([(.140, .0685), (.120, .0740), (.098, .0805)], .0105, .0018, dk, 2); slab([(-.0085, .078), (.0085, .078), (.0085, .0880), (.0065, .0900), (.0022, .0900), (0, .0862), (-.0022, .0900), (-.0065, .0900), (-.0085, .0880)], .0024, (0, .0975, 0), dk, 'y', .0003, 1); cyl(.0118, .014, (0, .722, Z), dk, 'y', 14, .0008, bseg=1)
    slab([(.7050, .058), (.7300, .058), (.7280, .0800), (.7265, .0915), (.7240, .0918), (.7200, .0800)], .0032, (0, 0, 0), dk, 'x', .0004, 1, holes=[[(.7135, .063), (.7245, .063), (.7238, .0745), (.7210, .0745)]])
    # wire and tin that hold it in the post, magazine, trigger
    binding(.165, .186, .0225, .0425, .064, 3.6, wire, .0013); binding(.372, .386, .0225, .0405, .060, 3.6, wire, .0013)
    boxy((.0270, .078, .016), (0, .062, -.0215), dk, r=.0015, seg=1, taper=1.05); strip([(.024, -.0215), (.0215, -.036), (.0080, -.0455), (-.0140, -.0445), (-.0300, -.0335), (-.0450, -.0220), (-.066, -.0265)], .0105, .0022, dk, 3); strip([(-.006, -.018), (-.0035, -.026), (.0010, -.033), (.0070, -.0375)], .0060, .0034, st, 3)
    for y in (.090, -.057): screw((0, y, -.0295 if y > 0 else -.0265), '-z', .0036, st)
    done('fencerifle', 1750, 448, .002)


@thing
def sewinggun():
    # the arm of a sewing machine is the body, a reel the front grip, a bobbin the bolt handle, a leg of the treadle the stock
    bl = paint('enamel', color='#17181a', rough=.2, wear=.3, worn='#6d6a66', dirt=.2, scratch=.3, blotch=.1); go = paint('gold', color='#d0a24a', rough=.35, metal=.5, wear=0, dirt=0, soft=0, bump=0, scratch=0); ch = nickel(rust=.04); dk = blued(); irn = castiron(color='#34322f', rust=.18); wd = walnut(color='#b07044', grain='z', size=.16); red = cloth('thread', color='#8f2e25', tex=None, wear=0, dirt=.25, bump=.3)
    a = loft([(-.082, .060, 0, .036, .056, 3), (-.074, .057, 0, .050, .078, 3.4), (-.045, .056, 0, .052, .082, 3.6), (-.010, .061, 0, .048, .070, 3.4), (.050, .064, 0, .044, .062, 3.2), (.130, .064, 0, .044, .062, 3.2), (.165, .058, 0, .050, .080, 3.6), (.212, .056, 0, .052, .086, 3.8), (.224, .057, 0, .040, .070, 3)], bl, 18)
    with detail():
        for s in (-1, 1):
            for l in ([(-.066, .088), (.0, .088), (.060, .089), (.150, .089), (.205, .092)], [(-.066, .026), (-.02, .030), (.030, .038), (.120, .038), (.170, .026), (.205, .020)], [(-.058, .056), (-.045, .070), (-.028, .062), (-.036, .050), (-.047, .056), (-.040, .061)], [(-.028, .062), (.000, .070), (.018, .060), (.008, .051), (.000, .057)], [(.150, .050), (.130, .045), (.112, .052), (.120, .062), (.130, .056)]):
                q = on(a, s, l); tube(q, .0009, go, 6, 1, smooth=False) if len(q) > 1 else None
        for s in (-1, 1): text('No 9', .021, (s * .0222, .068, .061), go, 'x' if s > 0 else '-x', .0009, bold=.0008)
        strip([(.0, .0778), (.066, .0778)], .0010, .0045, BLACK(), 1, x=.0215)
    boxy((.0030, .050, .070), (-.0262, .190, .057), ch, r=.0012, seg=1); [screw((-.0277, .190, z), '-x', .0036, dk) for z in (.031, .083)]
    with detail(): torus(.014, .0007, (-.0278, .190, .057), dk, 'x', 20, 5); torus(.009, .0007, (-.0278, .190, .057), dk, 'x', 20, 5)
    for i in range(3): cyl(.0100 - i * .0022, .0035, (.0275 + i * .0033, .190, .066), ch, 'x', 12, .0006, bseg=1)                          # thread tension
    # barrel in its cooling sleeve
    lathe([(.0230, .220), (.0230, .230), (.0205, .232), (.0205, .336), (.0160, .340)], (0, 0, .06), dk, 'y', 18); barrel(.334, .365, .06, .0125, .0125, .0056, ch, steps=[(.340, .0165), (.352, .0165), (.353, .0125)], seg=14)
    with detail(): [cyl(.0052, .001, (.0205 * cos(q), .246 + i * .0185, .06 + .0205 * sin(q)), BLACK(), 'z', 12, 0, rot=(0, 90 - math.degrees(q), 0)) for i in range(5) for q in [j / 6 * TAU + (i % 2) * .52 for j in range(6)]]
    # sights: a needle and a needle's eye
    lathe([(.0060, .094), (.0045, .099), (.0018, .101), (.0013, .114), (0, .1145)], (0, .205, 0), ch, 'z', 8); torus(.0085, .0017, (0, -.020, .114), ch, 'y', 16, 5); cyl(.0032, .016, (0, -.020, .098), ch, 'z', 8, 0)
    with part('slide', 'off', hinge=(.032, .060, .078)): lathe([(.0035, -.016), (.0035, -.006), (.0085, -.0055), (.0085, -.0040), (.0042, -.0030), (.0042, .0065), (.0085, .0075), (.0085, .0095), (0, .0105)], (.032, .060, .078), ch, 'x', 12)
    # grip, trigger, magazine with a tailor's tape round it
    loft([(-.020, .018, 90, .030, .046, 4), (-.024, .002, 90, .030, .042, 3), (-.030, -.030, 90, .034, .043, 2.5), (-.040, -.070, 90, .034, .045, 2.5), (-.046, -.104, 90, .038, .050, 2.7), (-.047, -.110, 90, .032, .044, 3)], wd, 14); boxy((.034, .150, .016), (0, .040, .014), dk, r=.002, seg=1)
    strip([(.058, .008), (.056, -.014), (.040, -.025), (.018, -.024), (.002, -.012), (-.006, .000)], .010, .0026, ch, 3); strip([(.022, .008), (.025, -.002), (.032, -.013)], .0065, .0036, ch, 3); boxy((.036, .052, .026), (0, .100, .006), dk, r=.002, seg=1)
    loft([(.100, .004, 90, .026, .042, 8), (.100, -.060, 90, .026, .042, 8), (.104, -.120, 90, .026, .042, 8), (.111, -.180, 90, .026, .042, 8)], dk, 12)
    wrapped([(.1012, -.090, 90, .026, .042, 6), (.1035, -.118, 90, .026, .042, 6)], cloth('tape', color='#d8b74a', tex=None, wear=0, dirt=.25), 2, .0012)
    with detail():
        for s in (-1, 1): [boxy((.0006, .0007, .006 if i % 5 else .010), (s * .0149, .084 + i * .0036, -.099 - (i % 2) * 0), BLACK(), r=0) for i in range(11)]
    lathe([(0, .014), (.019, .014), (.0205, .010), (.0205, .004), (.0165, .001), (.0185, -.012), (.0195, -.032), (.0185, -.054), (.0165, -.067), (.0205, -.070), (.0205, -.077), (.018, -.080), (0, -.080)][::-1], (0, .210, 0), wd, 'z', 16)
    lathe([(.0172, -.066), (.0197, -.054), (.0207, -.032), (.0197, -.012), (.0172, .000)], (0, .210, 0), red, 'z', 16)
    with detail(): [torus(.0200 - .0022 * abs(i - 9.5) / 10, .0011, (0, .210, -.064 + i * .0033), red, 'z', 20, 5) for i in range(20)]
    # hand wheel and the cast iron leg
    lathe([(0, -.104), (.007, -.104), (.0085, -.096), (.018, -.094), (.022, -.100), (.0270, -.099), (.0285, -.092), (.0270, -.086), (.020, -.085), (0, -.085)], (0, 0, .060), ch, 'y', 20)
    for l, w in (([(-.096, .070), (-.150, .080), (-.200, .078), (-.250, .084)], .010), ([(-.096, .050), (-.140, .030), (-.190, .010), (-.250, -.012)], .010), ([(-.120, .072), (-.150, .066), (-.160, .048), (-.146, .040), (-.138, .052), (-.146, .057)], .007), ([(-.246, .066), (-.215, .062), (-.190, .040), (-.202, .022), (-.219, .030), (-.212, .042)], .007), ([(-.160, .048), (-.175, .050), (-.190, .040)], .007)): strip(l, w, .0062, irn, 3)
    strip([(-.246, -.024), (-.252, .008), (-.252, .060), (-.246, .092)], .036, .0075, irn, 3); done('sewinggun', 1950, 416)


@thing
def ranchcarbine():
    dk = blued(color='#43464a', rust=.10); st = bright(); wd = walnut(color='#ac6438'); ru = rubber(); le = leather(color='#6b4026', wear=.05); Z = .068
    # receiver: bent sheet, riveted, a ribbed lid on it
    loft([(-.070, .052, 0, .044, .070, (4, 9)), (-.064, .054, 0, .046, .078, (4, 9)), (.222, .054, 0, .046, .078, (4, 9)), (.230, .054, 0, .044, .074, (4, 9))], dk, 16); slab([(-.060, .088), (.150, .088), (.150, .0955), (-.045, .0985), (-.058, .094)], .032, (0, 0, 0), dk, 'x', .004, 2)
    for i in range(6): boxy((.0355, .0060, .010), (0, .000 + i * .026, .0925), dk, r=.0015, seg=1)
    with detail():
        boxy((.001, .072, .021), (.0229, .062, .070), BLACK(), r=.002, seg=1); boxy((.001, .070, .006), (.0229, .012, .077), BLACK(), r=.001, seg=1)
        for s in (-1, 1): [ball(.0030, (s * .0225, y, z), st, (.5, 1, 1), 10, 6) for y, z in ((-.050, .030), (-.050, .050), (.095, .026), (.165, .026), (.205, .045), (.205, .030), (.010, .024))]; tube([(s * .0231, -.055, .090), (s * .0231, .215, .090)], .0007, BLACK(), 6, 1, smooth=False)
        text('RANCH 2', .010, (-.0231, .110, .050), BLACK(), '-x', .0004)
    slab([(-.020, .040), (.0, .046), (.072, .033), (.074, .027), (-.004, .030), (-.020, .032)], .0030, (.0245, 0, 0), dk, 'x', .0006, 1); cyl(.0052, .005, (.0245, -.010, .038), dk, 'x', 10, .0008, bseg=1)
    with part('slide', 'off', hinge=(.034, .030, .076)): tube([(.020, .030, .076), (.033, .030, .076), (.0400, .027, .077), (.0445, .023, .078)], .0055, st, 8, 2, radii=[.8, .9, 1.05, 1.1]); boxy((.0025, .068, .015), (.0238, .064, .070), st, r=.0004, seg=1)
    # wood in front, gas tube, barrel, brake
    loft([(.228, .050, 0, .044, .050, 4), (.240, .048, 0, .050, .054, 3.6), (.340, .049, 0, .052, .052, 3.4), (.440, .052, 0, .046, .044, 3.6), (.452, .053, 0, .040, .038, 4)], wd, 16); loft([(.232, .092, 0, .036, .028, 3), (.330, .092, 0, .038, .030, 3), (.424, .091, 0, .032, .025, 3)], wd, 12)
    with detail(): [boxy((.0010, .034, .0050), (s * .0258, .300 + i * .050, .053), BLACK(), r=.002, seg=1) for i in range(3) for s in (-1, 1)]
    wrapped([(.246, .049, 0, .0505, .055, 3.6), (.290, .049, 0, .0515, .054, 3.6)], le, 4, .0016, 16)
    cyl(.0085, .130, (0, .485, .090), dk, 'y', 10, .0005, bseg=1); boxy((.024, .020, .046), (0, .552, .080), dk, r=.004, seg=1); boxy((.040, .010, .050), (0, .455, .062), dk, r=.004, seg=1); barrel(.450, .702, Z, .0112, .0160, .0048, dk, steps=[(.646, .0100), (.648, .0165)], seg=16)
    with detail(): [boxy((.0010, .0060, .015), (s * .0162, .660 + i * .012, Z), BLACK(), r=.001, seg=1) for i in range(3) for s in (-1, 1)]
    # sights
    cyl(.0145, .022, (0, .600, Z), dk, 'y', 12, .001, bseg=1); slab([(.588, .078), (.612, .078), (.604, .116), (.596, .116)], .0060, (0, 0, 0), dk, 'x', .0008, 1); torus(.0118, .0020, (0, .600, .1270), dk, 'y', 16, 5); cyl(.0011, .013, (0, .600, .1205), st, 'z', 6, 0)
    boxy((.026, .034, .012), (0, -.010, .102), dk, r=.002, seg=1); slab([(-.012, .104), (.012, .104), (.012, .125), (.009, .1285), (.0035, .1285), (.0030, .1215), (-.0030, .1215), (-.0035, .1285), (-.009, .1285), (-.012, .125)], .0040, (0, -.012, 0), dk, 'y', .0005, 1)
    # the bent magazine
    q = [(.125, .020, 90, .028, .062, 8), (.127, -.020, 84, .028, .062, 8), (.134, -.060, 76, .028, .061, 8), (.147, -.100, 67, .028, .060, 8), (.166, -.142, 58, .028, .058, 8)]; loft(q, dk, 14); loft([(.1645, -.139, 58, .032, .063, 8), (.167, -.145, 58, .032, .063, 8)], dk, 14)
    with detail():
        for s in (-1, 1): [tube([(s * .0141, y + d, z) for y, z, *_ in q[1:]], .0013, dk, 6, 4) for d in (-.014, 0, .014)]
    # grip, trigger, stock with the mark of the ranch burnt in
    loft([(-.054, .022, 80, .032, .046, 4), (-.062, .000, 74, .031, .042, 2.8), (-.074, -.030, 70, .034, .042, 2.5), (-.088, -.066, 70, .034, .044, 2.6), (-.096, -.090, 70, .036, .048, 3), (-.097, -.095, 70, .030, .042, 3)], wd, 14)
    strip([(.064, .014), (.060, -.010), (.042, -.024), (.012, -.026), (-.014, -.020), (-.040, .000), (-.046, .014)], .011, .0026, dk, 3); strip([(.012, .014), (.014, .002), (.020, -.008), (.026, -.013)], .0065, .0038, st, 2)
    b = loft([(-.060, .050, 0, .036, .054, 4), (-.090, .046, -4, .034, .048, 3), (-.150, .036, -4, .036, .060, 2.8), (-.240, .014, -2, .040, .090, 3), (-.326, -.004, 0, .042, .112, 3.4)], wd, 16); loft([(-.324, -.004, 0, .043, .114, 3.6), (-.337, -.005, 0, .043, .114, 3.6), (-.340, -.005, 0, .038, .108, 3.6)], ru, 14)
    with detail():
        for s in (-1, 1): tube(on(b, s, [(-.255 + .017 * cos(i / 12 * TAU), .010 + .017 * sin(i / 12 * TAU)) for i in range(13)], 2), .0014, BLACK(), 6, 1, smooth=False); tube(on(b, s, [(-.286, .010), (-.224, .010)], 5), .0014, BLACK(), 6, 1, smooth=False)
    torus(.0060, .0011, (0, -.268, -.036), st, 'x', 10, 5); boxy((.0030, .026, .030), (0, -.268, -.056), plastic('tag', color='#e0ae2c', wear=.1, dirt=.3), (0, 6, 0), .0012, 1)
    with detail(): [text('27', .015, (s * .0018, -.268, -.057), BLACK(), 'x' if s > 0 else '-x', .0006, bold=.0006) for s in (-1, 1)]
    done('ranchcarbine', 2050, 416)


@thing
def drainpipe():
    ol = paint('olive', color='#4b4e37', rough=.62, wear=.42, worn='#a07a4e', worn_metal=0., worn_rough=.7, dirt=.3, scratch=.4); zi = steel('zinc', color='#a9aeac', rough=.5, metal=.75, wear=.2, worn='#cdd0cc', dirt=.4, rust=.10, blotch=.4); dk = blued(); st = bright(); Z = .078; bk = paint('black', color='#26282a', rough=.5, wear=.4, dirt=.25); ru = rubber()
    b = loft([(-.398, -.004, 0, .044, .126, 4), (-.330, .004, 0, .044, .112, 4), (-.240, .018, 0, .042, .088, 3.6), (-.160, .024, 0, .038, .066, 3), (-.100, .028, 0, .042, .060, 3.6), (-.060, .034, 0, .050, .066, 5), (.120, .034, 0, .052, .068, 5), (.250, .036, 0, .050, .060, 4), (.330, .042, 0, .046, .046, 4), (.340, .044, 0, .040, .038, 4)], ol, 16); loft([(-.396, -.004, 0, .045, .128, 4), (-.411, -.004, 0, .045, .128, 4), (-.415, -.004, 0, .039, .120, 4)], ru, 14)
    loft([(-.036, .012, 80, .036, .054, 4), (-.046, -.014, 74, .034, .046, 2.8), (-.056, -.040, 72, .037, .046, 2.5), (-.068, -.074, 72, .037, .048, 2.6), (-.074, -.092, 72, .034, .046, 3)], ol, 14)
    strip([(.052, .006), (.050, -.014), (.034, -.027), (.012, -.028), (-.010, -.016), (-.020, -.006)], .011, .0026, dk, 3); strip([(.014, .006), (.017, -.006), (.024, -.017)], .0065, .0036, st, 3); boxy((.032, .082, .062), (0, .118, -.012), dk, r=.003, seg=1)
    # receiver and the bolt in it
    r = lathe([(.0110, -.082), (.0180, -.080), (.0180, .118), (.0205, .122), (.0205, .140), (0, .140)], (0, 0, Z), dk, 'y', 18); cut(r, boxy((.020, .072, .018), (.012, .062, Z + .009), None, r=0)); boxy((.038, .190, .014), (0, .020, Z - .014), dk, r=.0015, seg=1)
    with part('slide', 'off', hinge=(0, -.070, Z)):
        cyl(.0092, .150, (0, .030, Z), st, 'y', 14, .0006, bseg=1); lathe([(0, -.118), (.0075, -.116), (.0098, -.110), (.0098, -.090), (.0085, -.086), (.0092, -.050)], (0, 0, Z), st, 'y', 14); tube([(.004, -.086, Z), (.024, -.087, Z - .004), (.040, -.084, Z - .013), (.053, -.080, Z - .023)], .0050, st, 8, 3, radii=[1.3, 1, .85, .9]); ball(.0100, (.0560, -.079, Z - .0255), bk, seg=12, rings=8)
    # the pipe: zinc sheet with a folded seam, a socket where two lengths meet, held by wall brackets, open in front
    lathe([(.0205, .136), (.0232, .137), (.0232, .372), (.0262, .378), (.0262, .418), (.0232, .421), (.0232, .690), (.0262, .696), (.0262, .734), (.0232, .737), (.0232, .905), (.0268, .910), (.0268, .954), (.0255, .957), (.0236, .957), (.0222, .954), (.0222, .925), (0, .925)], (0, 0, Z), zi, 'y', 22); barrel(.920, .952, Z, .0105, .0105, .0066, dk, seg=12)
    slab([(.140, .099), (.900, .099), (.900, .1032), (.140, .1032)], .0050, (0, 0, 0), zi, 'x', .0008, 1)
    with detail():
        for a in range(6): q = a / 6 * TAU + .52; boxy((.0050, .022, .001), (.0268 * cos(q), .932, Z + .0268 * sin(q)), BLACK(), (0, 90 - math.degrees(q), 0), .002, 1)
        for y in (.372, .420, .690, .736): torus(.0236, .0012, (0, y, Z), BLACK(), 'y', 22, 5)
    for y in (.285, .560): lathe([(.0235, -.009), (.0252, -.009), (.0252, .009), (.0235, .009)], (0, y, Z), dk, 'y', 18, 30); [(boxy((.014, .016, .0060), (s * .0305, y, Z), dk, r=.001, seg=1), bolt((s * .0325, y, Z + .003), 'z', .0040, st, washer=False)) for s in (-1, 1)]
    wrapped([(.455, Z, 0, .0464, .0464, 2), (.500, Z, 0, .0464, .0464, 2)], cloth('cloth', color='#8b7a55'), 3, .0016, 18)
    # telescope
    T_ = .142; gl = paint('lens', color='#1c3a48', rough=.05, wear=0, dirt=0, scratch=0, metal=.3, bump=0)
    lathe([(.0200, -.116), (.0235, -.115), (.0240, -.108), (.0240, -.072), (.0165, -.056), (.0165, .000), (.0165, .176), (.0278, .216), (.0278, .247), (.0268, .250), (.0240, .250), (.0240, .242)], (0, 0, T_), bk, 'y', 18); cyl(.0242, .002, (0, .243, T_), gl, 'y', 18, 0); cyl(.0202, .002, (0, -.115, T_), gl, 'y', 18, 0)
    cyl(.0105, .024, (0, .050, T_ + .021), bk, 'z', 12, .001, bseg=1); cyl(.0100, .022, (.021, .050, T_), bk, 'x', 12, .001, bseg=1); cyl(.0195, .034, (0, .050, T_), bk, 'y', 16, .002, bseg=1)
    for y in (-.022, .122): boxy((.018, .018, .034), (0, y, .111), dk, r=.002, seg=1); cyl(.0190, .015, (0, y, T_), dk, 'y', 16, .001, bseg=1); [boxy((.009, .014, .008), (s * .0205, y, T_), dk, r=.001, seg=1) for s in (-1, 1)]; [screw((s * .0205, y, T_ + .004), 'z', .0028, st) for s in (-1, 1)]
    # a piece of blanket for the cheek
    bl = cloth('blanket', color='#9a7f58', dirt=.3); loft([(-.352, .060, 0, .040, .026, 3), (-.344, .061, 0, .050, .032, 3), (-.300, .063, 0, .052, .034, 3), (-.250, .063, 0, .050, .030, 3), (-.242, .062, 0, .040, .024, 3)], bl, 12)
    for y in (-.322, -.272): binding(y - .004, y + .004, .012 if y > -.3 else .009, .0480, .128 if y < -.3 else .118, 5, cloth('string', color='#c9b892', tex=None), .0011)
    done('drainpipe', 2000, 416)


@thing
def heavygun():
    """the big one in the turret of the Weevil: spade grips, a square receiver, a fat jacket full of holes"""
    dk = blued(color='#3f4344', rust=.12); gr = paint('olive', color='#4d5040', rough=.5, wear=.5, worn='#a5a39b', dirt=.35); st = bright(); br = brass(dirt=.25); wd = walnut(color='#8a5230', grain='z', size=.16); Z = .070
    slab([(-.225, .000), (-.205, -.010), (.120, -.010), (.140, .004), (.140, .118), (.120, .128), (-.205, .128), (-.225, .112)], .092, (0, 0, 0), gr, 'x', .0030, 1); slab([(-.120, .126), (.095, .126), (.104, .134), (.090, .150), (-.100, .146), (-.120, .138)], .098, (0, 0, 0), gr, 'x', .0030, 1)
    for y in (-.105, .088): cyl(.0100, .112, (0, y, .134), st, 'x', 10, .001, bseg=1)
    for i in range(5): boxy((.070, .010, .007), (0, -.070 + i * .034, .1490), gr, r=.002, seg=1)
    with detail():
        for s in (-1, 1):
            for i in range(9): [ball(.0044, (s * .0460, -.200 + i * .040, z), st, (.5, 1, 1), 10, 6) for z in (.004, .114)]
        boxy((.001, .150, .014), (.0462, -.060, .084), BLACK(), r=.002, seg=1); text('KEEP DRY', .012, (-.0462, -.100, .052), BLACK(), '-x', .0004)
    lathe([(.0480, .130), (.0480, .156), (.0415, .160), (.0415, .660), (.0470, .664), (.0470, .690), (.0250, .700)], (0, 0, Z), dk, 'y', 22); barrel(.690, 1.045, Z, .0215, .0300, .0110, dk, steps=[(.930, .0205), (.936, .0290), (1.000, .0290), (1.006, .0260)], seg=18)
    with detail():
        for i in range(9): [cyl(.0120, .001, (.0415 * cos(q), .200 + i * .050, Z + .0415 * sin(q)), BLACK(), 'z', 14, 0, rot=(0, 90 - math.degrees(q), 0)) for q in [j / 6 * TAU + (i % 2) * .52 for j in range(6)]]
        for j in range(4): q = j / 4 * TAU + .4; [boxy((.0100, .012, .001), (.0290 * cos(q), y, Z + .0290 * sin(q)), BLACK(), (0, 90 - math.degrees(q), 0), .002, 1) for y in (.950, .968, .986)]
    slab([(.660, .100), (.695, .100), (.684, .152), (.680, .166), (.675, .166), (.670, .152)], .0060, (0, 0, 0), dk, 'x', .0008, 1); boxy((.020, .020, .034), (0, -.170, .140), dk, r=.0015, seg=1); torus(.0150, .0026, (0, -.170, .165), dk, 'y', 20, 6)
    for s in (-1, 1): tube([(s * .036, -.222, .090), (s * .062, -.262, .098), (s * .070, -.285, .092)], .0080, dk, 8, 3); tube([(s * .036, -.222, .010), (s * .062, -.262, -.012), (s * .070, -.285, -.008)], .0080, dk, 8, 3); lathe([(.0080, -.050), (.0155, -.046), (.0180, -.020), (.0180, .020), (.0155, .046), (.0080, .050)], (s * .070, -.287, .042), wd, 'z', 14)
    boxy((.078, .012, .100), (0, -.226, .052), dk, r=.003, seg=1); boxy((.034, .010, .030), (0, -.238, .058), st, r=.003, seg=1); boxy((.060, .080, .040), (0, .060, -.022), dk, r=.004, seg=1)
    with part('slide', 'off', hinge=(.058, -.020, .084)): boxy((.026, .022, .013), (.052, -.020, .084), st, r=.0015, seg=1); lathe([(.0065, 0), (.0110, .006), (.0110, .028), (.0085, .034), (0, .034)], (.062, -.020, .084), dk, 'x', 10)
    a = thin(scan('ammo_box', rot=(0, 0, 0), at=None, bright=2.0), 420); lo = [min(v.co[i] for v in a.data.vertices) for i in range(3)]; hi = [max(v.co[i] for v in a.data.vertices) for i in range(3)]; k = (.130 / (hi[0] - lo[0]), .230 / (hi[1] - lo[1]), .170 / (hi[2] - lo[2]))
    for v in a.data.vertices: v.co = Vector([(v.co[i] - (lo[i] + hi[i]) / 2) * k[i] for i in range(3)]) + Vector((-.1250, .000, -.030))
    for i in range(7):
        u = i / 6; x = -.124 + u * .080; z = .074 + sin(u * PI) * .036 + u * .016; lathe([(0, -.040), (.0086, -.040), (.0086, .022), (.0060, .032), (.0060, .042), (.0040, .056), (0, .064)], (x, 0, z), br, 'y', 8); boxy((.0135, .016, .0180), (x, -.006, z), st, (0, 40 - u * 80, 0), .001, 1)
    done('heavygun', 2300, 416)


@thing
def beltgun():
    dk = blued(color='#474b4c', rust=.10); gr = paint('grey', color='#50564f', rough=.5, wear=.45, worn='#a5a39b', dirt=.3); st = bright(); br = brass(dirt=.25); co = copper(dirt=.2); wd = walnut(color='#a0603a', grain='z', size=.16); Z = .070
    # receiver: riveted plates, a lid on a hinge
    slab([(-.178, .014), (-.160, .008), (.205, .008), (.222, .020), (.222, .104), (.205, .110), (-.165, .110), (-.180, .096)], .080, (0, 0, 0), gr, 'x', .0030, 1); slab([(-.085, .108), (.150, .108), (.158, .115), (.145, .128), (-.070, .124), (-.085, .118)], .086, (0, 0, 0), gr, 'x', .0030, 1)
    for y in (-.072, .140): cyl(.0085, .096, (0, y, .117), st, 'x', 10, .001, bseg=1)
    for i in range(4): boxy((.058, .010, .006), (0, -.030 + i * .036, .1275), gr, r=.002, seg=1)
    with detail():
        for s in (-1, 1):
            for i in range(9): ball(.0036, (s * .0400, -.160 + i * .046, .020), st, (.5, 1, 1), 10, 6); ball(.0036, (s * .0400, -.160 + i * .046, .099), st, (.5, 1, 1), 10, 6) if i not in (4, 5, 6, 7) else None
        boxy((.001, .130, .012), (-.0402, .010, .075), BLACK(), r=.002, seg=1); boxy((.001, .080, .026), (-.0402, .110, .070), BLACK(), r=.002, seg=1); text('PROPERTY OF NOBODY', .0085, (-.0402, -.060, .046), BLACK(), '-x', .0004)
    # barrel in its jacket
    lathe([(.0370, .216), (.0370, .232), (.0325, .234), (.0325, .608), (.0365, .610), (.0365, .628), (.0200, .634)], (0, 0, Z), dk, 'y', 20); barrel(.630, .923, Z, .0168, .0245, .0080, dk, steps=[(.838, .0160), (.842, .0185), (.862, .0190)], seg=16)
    with detail():
        for i in range(8): [cyl(.0092, .001, (.0325 * cos(q), .262 + i * .046, Z + .0325 * sin(q)), BLACK(), 'z', 14, 0, rot=(0, 90 - math.degrees(q), 0)) for q in [j / 6 * TAU + (i % 2) * .52 for j in range(6)]]
        for j in range(6): q = j / 6 * TAU; boxy((.0060, .034, .001), (.0205 * cos(q), .888, Z + .0205 * sin(q)), BLACK(), (0, 90 - math.degrees(q), 0), .002, 1)
    # sights
    slab([(.640, .084), (.672, .084), (.662, .150), (.659, .166), (.655, .166), (.651, .150)], .0050, (0, 0, 0), dk, 'x', .0008, 1); cyl(.0195, .022, (0, .655, Z), dk, 'y', 14, .001, bseg=1); boxy((.016, .016, .044), (0, -.130, .130), dk, r=.0015, seg=1); torus(.0125, .0024, (0, -.130, .165), dk, 'y', 18, 6)
    # what holds it: two grips behind, one below, a handle to carry it by
    for s in (-1, 1): tube([(s * .030, -.176, .052), (s * .056, -.215, .060), (s * .066, -.244, .050)], .0068, dk, 8, 3); tube([(s * .030, -.176, .020), (s * .056, -.215, -.050), (s * .066, -.244, -.048)], .0068, dk, 8, 3); lathe([(.0070, -.052), (.0135, -.048), (.0160, -.020), (.0160, .020), (.0135, .048), (.0070, .052)], (s * .066, -.246, .001), wd, 'z', 12)
    boxy((.074, .010, .060), (0, -.182, .052), dk, r=.002, seg=1); loft([(-.086, .014, 90, .034, .050, 4), (-.092, -.004, 82, .032, .044, 2.8), (-.100, -.040, 78, .036, .044, 2.5), (-.110, -.080, 78, .036, .046, 2.6), (-.114, -.100, 78, .032, .042, 3)], wd, 12)
    strip([(-.010, .010), (-.014, -.014), (-.030, -.026), (-.052, -.026), (-.072, -.012)], .012, .0030, dk, 3); strip([(-.046, .010), (-.043, -.004), (-.036, -.015)], .0070, .0040, st, 3); tube([(-.030, .180, .108), (-.030, .176, .150), (-.030, .160, .164), (-.030, .080, .164), (-.030, .064, .150), (-.030, .060, .108)], .0062, dk, 8, 2); cyl(.0125, .070, (-.030, .120, .164), wd, 'y', 12, .003, bseg=1); boxy((.046, .066, .048), (0, .270, .012), dk, r=.004, seg=1)
    with part('slide', 'off', hinge=(-.050, -.020, .075)): boxy((.022, .018, .011), (-.045, -.020, .075), st, r=.0015, seg=1); lathe([(.0055, 0), (.0095, .005), (.0095, .022), (.0075, .027), (0, .027)], (-.054, -.020, .075), dk, 'x', 10, rot=(0, -90, 0))
    # the box with the belt coming out of it
    a = thin(scan('ammo_box', rot=(0, 0, 0), at=None, bright=2.4), 420); lo = [min(v.co[i] for v in a.data.vertices) for i in range(3)]; hi = [max(v.co[i] for v in a.data.vertices) for i in range(3)]; k = (.110 / (hi[0] - lo[0]), .190 / (hi[1] - lo[1]), .135 / (hi[2] - lo[2]))
    for v in a.data.vertices: v.co = Vector([(v.co[i] - (lo[i] + hi[i]) / 2) * k[i] for i in range(3)]) + Vector((.1020, .030, -.018))
    for i in range(7):
        u = i / 6; x = .100 - u * .064; z = .072 + sin(u * PI) * .032 + u * .014; lathe([(0, .008), (.0066, .008), (.0066, .054), (.0045, .062), (.0045, .070), (.0030, .082), (0, .088)], (x, 0, z), br, 'y', 8); boxy((.0110, .014, .0150), (x, .034, z), st, (0, -40 + u * 80, 0), .001, 1)
    with detail(): [lathe([(.0046, .0700), (.0034, .080), (0, .0886)], (.100 - i / 6 * .064, 0, .072 + sin(i / 6 * PI) * .032 + i / 6 * .014), co, 'y', 8) for i in range(7)]
    done('beltgun', 1900, 416)


@thing
def pumpgun():
    dk = blued(color='#44484b'); st = bright(); br = brass(dirt=.3); wd = walnut(color='#a5633a'); red = plastic('hull', color='#a5301f', wear=.1, dirt=.25); ct = grooved('#a5633a'); Z = .078
    b = slab([(-.066, .034), (-.056, .016), (.050, .012), (.172, .014), (.186, .022), (.186, .092), (.176, .0965), (-.030, .0965), (-.052, .088), (-.066, .066)], .044, (0, 0, 0), dk, 'x', .0060, 2)
    with detail():
        boxy((.001, .076, .024), (.0221, .064, .072), BLACK(), r=.004, seg=2); boxy((.0012, .066, .016), (.0222, .066, .073), st, r=.003, seg=1); boxy((.024, .090, .001), (0, .070, .0119), BLACK(), r=.004, seg=1)
        text('12 BORE', .0095, (-.0221, .100, .074), BLACK(), '-x', .0004); tube([(-.0221, .150, .030), (-.0221, .120, .036), (-.0221, .110, .028), (-.0221, .090, .034), (-.0221, .070, .028)], .0007, BLACK(), 6, 4)
    for s in (-1, 1): [screw((s * .0221, y, z), 'x' if s > 0 else '-x', .0040, st) for y, z in ((-.036, .040), (.160, .026))]
    barrel(.182, .693, Z, .0175, .0150, .0100, dk, steps=[(.200, .0165)], seg=16); lathe([(.0145, .180), (.0145, .596), (.0175, .598), (.0175, .618), (.0140, .622), (0, .622)], (0, 0, .041), dk, 'y', 14)
    with detail(): [torus(.0176, .0009, (0, .600 + i * .004, .041), BLACK(), 'y', 16, 5) for i in range(5)]
    loft([(.568, .0600, 0, .0360, .0730, 2.6), (.582, .0600, 0, .0360, .0730, 2.6)], dk, 14); bolt((.018, .575, .060), 'x', .0050, st)
    slab([(.655, .0915), (.680, .0915), (.676, .1010), (.662, .1010)], .0050, (0, 0, 0), dk, 'x', .0006, 1); ball(.0028, (0, .669, .1030), br, seg=10, rings=6); boxy((.010, .120, .0030), (0, .080, .0975), dk, r=.0008, seg=1)
    s_ = [(-.052, .040, -8, .040, .056, 4), (-.068, .012, -26, .036, .052, 2.8), (-.095, -.010, -28, .034, .048, 2.4), (-.130, -.018, -14, .035, .052, 2.4), (-.190, -.024, -4, .038, .072, 2.7), (-.280, -.032, -2, .042, .102, 3), (-.356, -.039, 0, .043, .120, 3.4)]; w = loft(s_, wd, 16); loft([(-.354, -.039, 0, .044, .122, 3.6), (-.368, -.040, 0, .044, .122, 3.6), (-.373, -.040, 0, .038, .114, 3.6)], rubber(), 14)
    wrapped([(-.215, -.0258, -3, .0395, .080, 2.8), (-.262, -.0300, -2, .0415, .096, 2.9)], cloth('tape', color='#33352f', tex=None, wear=0, rough=.6, dirt=.2), 3, .0012, 16)
    for s in (-1, 1): checker(w, s, [(-.070, .018), (-.095, .006), (-.135, -.004), (-.130, -.030), (-.100, -.026), (-.080, -.006)], ct, .0030)
    strip([(.052, .012), (.050, -.010), (.034, -.022), (.006, -.023), (-.018, -.012), (-.036, .010)], .012, .0028, dk, 3); strip([(.008, .013), (.010, .000), (.018, -.012)], .0070, .0040, st, 3)
    with part('slide', 'off', hinge=(0, .340, .041)):
        loft([(.272, .040, 0, .036, .036, 2.4), (.278, .040, 0, .046, .046, 2.8), (.340, .039, 0, .050, .049, 3), (.402, .040, 0, .046, .046, 2.8), (.408, .040, 0, .036, .036, 2.4)], wd, 16)
        with detail(): [loft([(.288 + i * .012, .0395, 0, .0475, .0475, 2.9), (.289 + i * .012, .0393, 0, .0515, .0505, 2.9), (.295 + i * .012, .0393, 0, .0515, .0505, 2.9), (.296 + i * .012, .0395, 0, .0475, .0475, 2.9)], ct, 24) for i in range(9)]
    # four spare ones on its left side
    boxy((.005, .114, .024), (-.0240, .020, .054), leather(), r=.001, seg=1)
    for i in range(4): y = -.020 + i * .027; lathe([(0, .026), (.0098, .026), (.0098, .040), (.0092, .041), (.0092, .078), (.0070, .081), (0, .081)], (-.0345, y, 0), red, 'z', 10); lathe([(0, .0255), (.0102, .0255), (.0102, .040), (.0098, .0405)], (-.0345, y, 0), br, 'z', 10)
    boxy((.0030, .112, .014), (-.0445, .020, .058), leather(), r=.0008, seg=1); done('pumpgun', 2000, 416)


@thing
def twinbarrel():
    ca = steel('case', color='#9c968a', rough=.4, wear=.3, worn='#cfcabe', dirt=.45, rust=.12, blotch=.5); dk = blued(color='#4b4a48', rust=.28, worn='#a09a90'); st = bright(); br = brass(dirt=.25); wd = walnut(color='#94552f'); Z = .070
    b = slab([(-.062, .030), (-.057, .019), (-.045, .011), (-.026, .008), (.048, .008), (.060, .014), (.060, .078), (.054, .086), (.040, .087), (.018, .082), (-.008, .077), (-.032, .069), (-.050, .060), (-.062, .051)], .058, (0, 0, 0), ca, 'x', .0060, 2)
    with detail():
        for s in (-1, 1):
            for l in ([(.046, .020), (.020, .030), (.000, .022), (-.010, .034), (.006, .042), (.014, .034)], [(.046, .066), (.024, .060), (.010, .068), (-.012, .058), (-.030, .050), (-.040, .040)], [(-.040, .022), (-.024, .030), (-.028, .044), (-.040, .040)]): tube(on(b, s, l), .0007, BLACK(), 6, 1, smooth=False)
        for x in (-.0195, .0195): cyl(.0022, .001, (x, .0613, Z), BLACK(), 'y', 8, 0)
    # a round shoulder behind every barrel (the barrels are wider than the block), and the bar under them that carries the hinge: broken open, nothing hangs in the air
    for x in (-.0195, .0195): lathe([(0, .016), (.0080, .0175), (.0145, .0225), (.0190, .0310), (.0207, .0420), (.0207, .0602), (.0199, .0610), (0, .0610)], (x, 0, Z), ca, 'y', 18)
    slab([(.050, .010), (.088, .0105), (.100, .0150), (.104, .0240), (.101, .0330), (.092, .0385), (.050, .0420)], .050, (0, 0, 0), ca, 'x', .0025, 2); cyl(.0060, .0530, (0, .092, .0260), st, 'x', 12, .0008)
    for s in (-1, 1): [screw((s * .0291, y, z), 'x' if s > 0 else '-x', .0036, st) for y, z in ((.030, .046), (-.022, .046))]
    # hammers, triggers, the lever that opens it
    for s in (-1, 1): slab([(-.030, .060), (-.024, .078), (-.012, .088), (-.016, .0925), (-.034, .0960), (-.050, .1010), (-.053, .0985), (-.044, .088), (-.044, .062)], .0085, (s * .0185, 0, 0), dk, 'x', .0012, 1); strip([(.014 - s * .012, .010), (.018 - s * .012, -.004), (.026 - s * .012, -.015)], .0055, .0036, st, 3, x=s * .004)
    strip([(.044, .010), (.042, -.012), (.024, -.027), (-.004, -.028), (-.030, -.016), (-.056, .000), (-.082, -.016)], .012, .0028, dk, 3); slab([(-.0045, .046), (.0045, .046), (.0060, .010), (.0090, -.004), (.0, -.010), (-.0060, -.002), (-.0045, .012)], .0045, (0, -.040, .0800), dk, 'z', .0010, 1)
    # stock, mended with cord at the wrist
    w = loft([(-.054, .040, -8, .046, .054, 4), (-.075, .016, -24, .038, .050, 2.8), (-.105, -.004, -24, .034, .046, 2.4), (-.140, -.014, -14, .034, .048, 2.4), (-.200, -.024, -6, .037, .068, 2.7), (-.275, -.036, -3, .041, .096, 3), (-.338, -.045, 0, .043, .118, 3.4)], wd, 16); loft([(-.336, -.045, 0, .044, .120, 3.6), (-.345, -.045, 0, .044, .120, 3.6), (-.347, -.045, 0, .041, .116, 3.6)], dk, 14)
    wrapped([(-.118, -.0085, -20, .0340, .0465, 2.4), (-.140, -.014, -14, .0342, .048, 2.4), (-.166, -.0185, -10, .0350, .055, 2.5)], cloth('cord', color='#a08a5c', tex=None, wear=0, dirt=.35), 14, .0018)
    with detail(): tube(on(w, 1, [(-.100, -.010), (-.180, -.026), (-.230, -.020), (-.262, -.028)]), .0009, BLACK(), 6, 1, smooth=False)
    with part('slide', 'break', hinge=(0, .092, .026)):
        for x in (-.0195, .0195): barrel(.0615, .563, Z, .0205, .0162, .0118, dk, x=x, steps=[(.130, .0190), (.300, .0172)], seg=16); lathe([(.0108, .0616), (.0205, .0616)], (x, 0, Z), dk, 'y', 16); cyl(.0110, .001, (x, .0612, Z), br, 'y', 12, 0); cyl(.0032, .001, (x, .0607, Z), dk, 'y', 8, 0)
        slab([(.062, .070), (.560, .072), (.560, .0880), (.062, .0935)], .0090, (0, 0, 0), dk, 'x', .0010, 1); slab([(.0625, .046), (.555, .054), (.555, .074), (.0625, .074)], .0080, (0, 0, 0), dk, 'x', .001, 1)      # solid between the barrels: no daylight
        slab([(.0640, .060), (.0640, .040), (.074, .030), (.086, .0190), (.098, .0190), (.120, .030), (.120, .060)], .0110, (0, 0, 0), dk, 'x', .0008, 1); ball(.0032, (0, .545, .0905), br, seg=10, rings=6)
        loft([(.1050, .040, 0, .053, .042, 3), (.1120, .040, 0, .056, .044, 3), (.180, .043, 0, .055, .040, 3), (.265, .049, 0, .046, .030, 3), (.280, .052, 0, .036, .022, 3)], wd, 16); screw((0, .170, .0225), '-z', .0050, st)
    done('twinbarrel', 1900, 416, cull=False)


# ------------------------------------------------------------------ boxes of cartridges
def carton(w, h, d, color, title, sub, ink='#f0e6cc'):
    """a thin cardboard box, printed, its lid torn open and standing up behind"""
    c = card('card', color=color, wear=.25, wear_width=.0003, worn='#cbb994', dirt=.2, blotch=.25); k = card('inside', color='#a98f68', wear=0, dirt=.35); p = paper('ink', color=ink, wear=0, dirt=.1, bump=0, soft=0); t = .0022
    for s in (-1, 1): boxy((w, t, h), (0, s * (d - t) / 2, 0), c, r=.0006, seg=1, cut=1); boxy((t, d - t * 2, h), (s * (w - t) / 2, 0, 0), c, r=.0006, seg=1, cut=1)
    boxy((w - .001, d - .001, t), (0, 0, -h / 2 + t / 2), c, r=.0005, seg=1); boxy((w - .003, d - .003, .002), (0, 0, h / 2 - .020), k, r=0)
    l = boxy((w - .002, .0016, .048), (0, d / 2 + .0045, h / 2 + .0215), c, (-14, 0, 0), .0005, 1, cut=4); warp(l, lambda v: v + Vector((0, .0030 * sin(v.x * 34 + v.z * 40), 0)))
    for s in (-1, 1): boxy((.0014, d * .82, .026), (s * (w / 2 + .0045), 0, h / 2 + .0110), c, (0, s * 24, 0), .0004, 1)
    with detail():
        for s, a in ((-1, 'y'), (1, '-y')): y = s * d / 2; boxy((w * .92, .0008, h * .60), (0, y, .003), p, r=0); text(title, h * .32, (0, y + s * .0006, h * .10), BLACK(), a, .0006, bold=.0007); text(sub, h * .15, (0, y + s * .0006, -h * .15), BLACK(), a, .0006, bold=.0002)
    return h / 2


@thing
def ammobox_pistol():
    z = carton(.150, .070, .102, '#93402f', 'PISTOL', 'small bangs  .  24'); br = brass(dirt=.15, scratch=.1); co = copper(dirt=.1, scratch=.1)
    for i in range(24):
        x, y = -.058 + (i % 6) * .0232, -.036 + i // 6 * .024
        if i in (5, 16): continue
        d = .0012 * sin(i * 7); lathe([(.0078, z - .020), (.0078, z + .0028 + d), (.0073, z + .0034 + d)], (x, y, 0), br, 'z', 14); lathe([(.0072, z + .003 + d), (.0070, z + .0075 + d), (.0060, z + .0120 + d), (.0040, z + .0155 + d), (.0018, z + .0169 + d), (0, z + .0172 + d)], (x, y, 0), co, 'z', 14)
    done('ammobox_pistol', 3400, 448, .0022)


@thing
def ammobox_rifle():
    z = carton(.186, .085, .102, '#4d6650', 'RIFLE', 'big bangs  .  15'); br = brass(dirt=.15, scratch=.1); co = copper(dirt=.1, scratch=.1)
    for i in range(15):
        x, y = -.072 + (i % 5) * .036, -.031 + i // 5 * .031
        if i == 3: continue
        d = .002 * sin(i * 5); lathe([(.0102, z - .020), (.0100, z + .002 + d), (.0062, z + .009 + d), (.0062, z + .015 + d), (.0058, z + .0154 + d)], (x, y, 0), br, 'z', 16); lathe([(.0058, z + .015 + d), (.0056, z + .0205 + d), (.0047, z + .0265 + d), (.0032, z + .0325 + d), (.0013, z + .0370 + d), (0, z + .0378 + d)], (x, y, 0), co, 'z', 16)
    done('ammobox_rifle', 3200, 448, .0022)


@thing
def ammobox_shell():
    z = carton(.150, .070, .102, '#97733a', 'SHELLS', '12 bore  .  9'); br = brass(dirt=.15, scratch=.1); red = plastic('hull', color='#8e2c22', wear=.05, dirt=.12)
    for i in range(10):
        x, y = -.054 + (i % 5) * .027, -.022 + i // 5 * .044
        if i == 6: continue
        d = .002 * sin(i * 5)
        if i in (2, 9): lathe([(.0112, z - .020), (.0112, z + .014 + d), (.0124, z + .0145 + d), (.0124, z + .017 + d), (.0112, z + .0176 + d), (.0034, z + .0170 + d), (0, z + .0165 + d)], (x, y, 0), br, 'z', 20)      # head up
        else:
            lathe([(.0112, z - .020), (.0112, z + .018 + d), (.0098, z + .0205 + d), (.0085, z + .0198 + d), (0, z + .0180 + d)], (x, y, 0), red, 'z', 20)
            with detail(): [boxy((.0009, .0150, .0010), (x, y, z + .0196 + d), BLACK(), (0, 0, a), 0) for a in (10, 70, 130)]
    done('ammobox_shell', 2200, 448, .0022)


# ------------------------------------------------------------------ what goes into a gun, for the hands that load it (src/mods/reloads.js). One file, a part each, every one with its origin where it is taken hold of or seated; tips point forward
@thing
def gunbits():
    br = brass(dirt=.2, scratch=.15); co = copper(dirt=.15, scratch=.15); dk = blued(rust=.08); st = bright(); red = plastic('hull', color='#a5301f', wear=.08, dirt=.2); gr = paint('tray', color='#5c5f59', rough=.45, metal=.5, wear=.5, worn='#b5b2a8', dirt=.4); ru = rubber(); sh = blued('sheet', wear=0, rust=0, dirt=.25); rd = plastic('spent hull', color='#a5301f', wear=0, dirt=.35)
    def cartridge(x, y, z, r, l, neck, seg=12):
        """a rifle cartridge standing on its base at y, tip at y + l"""
        lathe([(0, y), (r * .94, y), (r, y + .0008), (r, y + .0022), (r * .84, y + .0030), (r * .84, y + .0040), (r, y + .0050), (r * .96, y + l * .56), (neck, y + l * .655), (neck, y + l * .74), (neck * .94, y + l * .742)], (x, 0, z), br, 'y', seg); lathe([(neck * .94, y + l * .735), (neck * .92, y + l * .80), (neck * .74, y + l * .90), (neck * .40, y + l * .97), (0, y + l)], (x, 0, z), co, 'y', seg)
        with detail(): cyl(r * .42, .0003, (x, y - .0001, z), co, 'y', 12, 0); torus(r * .44, .0002, (x, y - .0001, z), BLACK(), 'y', 14, 4)
    def stub(x, y, z, r, l, seg=12):
        """one for a pistol: short, a round nose"""
        lathe([(0, y), (r * .96, y), (r, y + .0006), (r, y + .0016), (r * .87, y + .0022), (r * .87, y + .0030), (r, y + .0038), (r * .98, y + l * .62)], (x, 0, z), br, 'y', seg); lathe([(r * .92, y + l * .61), (r * .90, y + l * .72), (r * .76, y + l * .86), (r * .44, y + l * .97), (0, y + l)], (x, 0, z), co, 'y', seg)
        with detail(): cyl(r * .42, .0003, (x, y - .0001, z), co, 'y', 12, 0)
    with part('round', 'off', hinge=(0, 0, 0)): cartridge(0, 0, 0, .0058, .064, .0036)
    with part('pround', 'off', hinge=(.05, 0, 0)): stub(.05, 0, 0, .0054, .034)
    def hull(x, l, fresh):
        lathe([(0, 0), (.0100, 0), (.0112, .0006), (.0112, .0020), (.0103, .0026), (.0103, .0165), (.0100, .0172)], (x, 0, 0), br, 'y', 16); lathe([(.0100, .0165), (.0100, l - .003), (.0093, l - .0006), (.0084, l - .0012), (.0030, l - .0022), (0, l - .0030)] if fresh else [(.0100, .0165), (.0100, l - .004), (.0104, l), (.0093, l), (.0090, l - .004), (.0090, l - .020), (0, l - .020)], (x, 0, 0), red if fresh else rd, 'y', 16)
        with detail():
            cyl(.0030, .0003, (x, -.0001, 0), co, 'y', 12, 0); torus(.0031, .0003, (x, -.0001, 0), BLACK(), 'y', 14, 4); [torus(.0101, .0003, (x, y, 0), BLACK(), 'y', 18, 4) for y in (.0172, .0060)]
            if fresh: [boxy((.0008, .0010, .0150), (x, l - .0016, 0), BLACK(), (0, a, 0), 0) for a in (0, 60, 120)]
            else: cyl(.0024, .0004, (x, -.0002, 0), BLACK(), 'y', 10, 0)
    with part('shell', 'off', hinge=(.10, 0, 0)): hull(.10, .062, True)
    with part('hull', 'off', hinge=(.15, 0, 0)): hull(.15, .066, False)
    # holds five cartridges, 12.8 mm apart, the lowest first; origin: base of the lowest
    with part('strip', 'off', hinge=(.25, 0, 0)):
        boxy((.0150, .0014, .068), (.25, -.0022, .0256), st, r=.0003, seg=1)
        for a in (-1, 1): boxy((.0014, .0068, .068), (.25 + a * .0074, .0008, .0256), st, r=.0003, seg=1); boxy((.0030, .0012, .068), (.25 + a * .0062, .0034, .0256), st, r=.0002, seg=1)
    # holds six cartridges in a ring of 14.8 mm, a knob behind; origin: in the middle, where their bases are
    with part('loader', 'off', hinge=(.32, 0, 0)):
        lathe([(0, .0040), (.0070, .0040), (.0070, .0005), (.0212, .0005), (.0224, -.0010), (.0224, -.0120), (.0205, -.0140), (.0100, -.0150), (.0085, -.0170), (.0110, -.0200), (.0118, -.0290), (.0100, -.0330), (0, -.0335)], (.32, 0, 0), ru, 'y', 24)
        with detail(): [boxy((.0012, .0100, .0016), (.32 + .0224 * cos(a), -.0065, .0224 * sin(a)), BLACK(), (0, -math.degrees(a), 0), 0) for a in [i / 24 * TAU for i in range(24)]]; [boxy((.0010, .0080, .0012), (.32 + .0116 * cos(a), -.0250, .0116 * sin(a)), BLACK(), (0, -math.degrees(a), 0), 0) for a in [i / 14 * TAU for i in range(14)]]
    with part('spent', 'off', hinge=(.45, 0, 0)):
        lathe([(0, 0), (.0052, 0), (.0054, .0006), (.0054, .0016), (.0047, .0022), (.0047, .0030), (.0054, .0038), (.0053, .0212), (.0047, .0212), (.0046, .0100), (0, .0100)], (.45, 0, 0), br, 'y', 12)
        with detail(): cyl(.0020, .0003, (.45, -.0001, 0), BLACK(), 'y', 10, 0)
    # magazine of the heavy pistol, straight up; origin: between its lips
    def lipped(x, w, d, z1, h, mat, one):
        """the top of a magazine: walls, lips bent over the uppermost cartridge, open in front"""
        for a in (-1, 1): strip([(-d / 2, z1 - h / 2), (d / 2, z1 - h / 2)], .0014, h, mat, 1, x=x + a * (w / 2 - .0007)); boxy((.0050, d * .62, .0014), (x + a * (w / 2 - .0026), -d * .12, z1 + .0006), mat, (0, a * 24, 0), .0003, 1)
        boxy((w, .0016, h * .96), (x, -d / 2 + .0008, z1 - h / 2), mat, r=.0003, seg=1); boxy((w, .0016, h * .62), (x, d / 2 - .0008, z1 - h * .69), mat, r=.0003, seg=1); boxy((w - .002, d - .002, .003), (x, 0, z1 - h + .0015), BLACK(), r=0); one()
    with part('pmag', 'off', hinge=(.52, 0, 0)):
        lipped(.52, .0200, .0400, 0, .016, sh, lambda: (stub(.5225, -.0175, -.0046, .0054, .034, 10), stub(.5165, -.0175, -.0125, .0054, .034, 8)))
        loft([(0, -.0140, 90, .0200, .0400, 9, .52), (0, -.100, 90, .0200, .0400, 9, .52)], dk, 16); boxy((.0250, .0480, .0070), (.52, .002, -.1030), dk, r=.0015, seg=1)
        with detail():
            for a in (-1, 1): [(cyl(.0022, .0004, (.52 + a * .01005, -.004 + (i % 2) * .008, -.024 - i * .0105), BLACK(), 'x', 10, 0), cyl(.0015, .0006, (.52 + a * .0101, -.004 + (i % 2) * .008, -.024 - i * .0105), br, 'x', 10, 0)) for i in range(7)]
    with part('lips', 'off', hinge=(.60, 0, 0)): lipped(.60, .0260, .0780, 0, .020, sh, lambda: (cartridge(.6035, -.0360, -.0052, .0058, .070, .0036, 10), cartridge(.5955, -.0360, -.0140, .0058, .070, .0036, 8)))
    # under the lid of a machine gun: where the belt runs across, and the bolt behind it
    with part('tray', 'off', hinge=(.72, 0, 0)):
        boxy((.0760, .2300, .0060), (.72, 0, -.0040), gr, r=.0006, seg=1)
        for a in (-1, 1): boxy((.0050, .2300, .0110), (.72 + a * .0355, 0, .0010), gr, r=.0008, seg=1)
        boxy((.0660, .0060, .0100), (.72, .0560, .0035), st, r=.0010, seg=1); boxy((.0660, .0045, .0070), (.72, -.0300, .0020), st, r=.0008, seg=1)
        boxy((.0240, .0700, .0120), (.72, -.0720, .0040), st, r=.0020, seg=2); boxy((.0100, .0560, .0060), (.72, -.0700, .0110), dk, r=.0012, seg=1); cyl(.0060, .0640, (.72, .0870, .0035), st, 'y', 12, .0008)
        for a in (-1, 1): strip([(-.022, .0010), (.005, .0052), (.040, .0070), (.052, .0040)], .0060, .0016, st, 3, x=.72 + a * .0200)
        with detail(): boxy((.0300, .0780, .0006), (.72, .0130, -.0008), BLACK(), r=0); [screw((.72 + a * .0300, y, -.0006), 'z', .0032, dk) for a in (-1, 1) for y in (-.100, .100)]
    done('gunbits', 3600, 512, .0016, cull=False)


run()
