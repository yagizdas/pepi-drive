import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
from mathutils import noise as nz; from forge import _obj
# Toys and gag things, and the two bottles under pressure. The game's axes: front +z (Blender -y); trumpet, neck and nose of the plane to -z (Blender +y)


# ------------------------------------------------------------------ helpers
def around(s, size, r, z, mat, turn=0., **k):
    """letters round a cylinder that stands on (0, 0), seen from the front"""
    o = apply(text(s, size, (0, 0, z), mat, 'y', **k))
    for v in o.data.vertices: a = v.co.x / r + turn; d = r - v.co.y; v.co.x, v.co.y = d * sin(a), -d * cos(a)
    return o


def drawn(kind, f, **k):
    """a surface with a print: f(n, x, y, z, c, r, met, m) -> (color, rough, metal) or with a fourth, what the game may colour"""
    got = {}

    def coat(n, c, r, met, m):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); o = f(n, *s.outputs, c, r, met, m); got['t'] = o[3] if len(o) > 3 else None; return o[:3]
    m = kind(coat=coat, **k)
    if isinstance(got['t'], bpy.types.NodeSocket): m.node_tree.links.new(got['t'], m.node_tree.nodes['F_tint'].inputs[0])
    elif got['t'] is not None: m.node_tree.nodes['F_tint'].inputs[0].links[0].from_node.outputs[0].default_value = got['t']
    return m


def ink(n, c, mask, color, m, keep=.75):
    """print over a worn surface: gone where that is worn or dirty"""
    for k, a in (('worn', 1.), ('rust', 1.), ('dirt', keep)):
        if k in m: mask = n.mul(mask, n.sub(1., n.mul(m[k], a)))
    return n.mix(mask, c, n.mix(1., lin(color), n.step(m['big'], .25, .75, .78, 1.12), 'MULTIPLY')), mask


def band(n, v, lo, hi, e=.0006): return n.mul(n.step(v, lo - e, lo + e), n.step(v, hi - e, hi + e, 1., 0.))
def far(n, *v): return n.math('SQRT', n.add(n.mul(v[0], v[0]), n.mul(v[1], v[1])))
def angle(n, x, y): return n.math('ARCTAN2', x, n.mul(y, -1.))                      # 0 at the front


def weld(o):
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def sleeve(a, b, z0, z1, mat, seg=28, lip=0.):
    """an open pipe with a real wall, a: inside, b: outside"""
    return weld(lathe([(a, z0), (b, z0), (b + lip, z1), (a + lip, z1), (a, z0)], (0, 0, 0), mat, 'z', seg))


def patch(r, z0, z1, wide, mat, turn=0.):
    """a sticker on a cylinder, wide in metres"""
    a = math.degrees(wide / r); return lathe([(r - .001, z0), (r + .0004, z0), (r + .0004, z1), (r - .001, z1)], (0, 0, 0), mat, 'z', 24, arc=a, rot=(0, 0, -90 - a / 2 + turn))


# ------------------------------------------------------------------ under pressure
@thing
def gasbottle():
    k = dict(color='#bdbdbd', tint=True, dirt=.5, scratch=.5); p = paint(wear=.45, rust=.60, wear_width=.003, **k); thin = paint(name='thin', wear=.16, rust=.12, wear_width=.0012, **k); bead = paint(name='bead', color='#a8a8a8', tint=True, wear=0, rust=0, dirt=.2); w = paint(name='w', color='#e9e2cf', wear=0, dirt=.15, scratch=.1); br = brass(dirt=.5); st = steel(rust=.3); red = paint(name='red', color='#a8281e', wear=.4)
    R = .1495; arc = [i / 6 * PI / 2 for i in range(7)]
    lathe([(R * cos(a), -.165 - .070 * sin(a)) for a in reversed(arc)] + [(R + .0015, -.045)] + [(R * cos(a) if i else R + .001, .098 + .074 * sin(a)) for i, a in enumerate(arc)], (0, 0, 0), p, 'z', 30, 60)
    foot = sleeve(.112, .1155, -.273, -.192, thin, 30, .006); cut(foot, *[cyl(.011, .3, (0, 0, -.247), None, 'y', 12, 0, rot=(90, 0, a)) for a in (35, 125)])
    col = sleeve(.0985, .1025, .150, .247, thin, 30); cut(col, *[boxy((.128, .07, .047), (.1 * sin(a), -.1 * cos(a), .206), None, (0, 0, math.degrees(a)), .012, 2) for a in (0, TAU / 3, -TAU / 3)]); torus(.1005, .0062, (0, 0, .2495), thin, seg=30, n=6)
    # the tap: hexagon, body, outlet to the front with its cap, hand wheel
    cyl(.019, .018, (0, 0, .178), br, seg=6, r=.001, bseg=1); cyl(.0125, .040, (0, 0, .202), br, seg=12, r=.001, bseg=1); cyl(.0095, .030, (0, -.022, .200), br, 'y', 10, .001, bseg=1); cyl(.0135, .013, (0, -.039, .200), br, 'y', 6, .001, bseg=1); cyl(.0045, .018, (0, 0, .228), st, seg=8, r=0)
    lathe([(0, .2335), (.021, .2335), (.0265, .2365), (.0265, .2415), (.021, .2445), (.008, .2425), (0, .2425)], (0, 0, 0), red, 'z', 14)
    with detail():
        torus(R + .0012, .0022, (0, 0, -.045), bead, seg=64, n=8); torus(.1165, .003, (0, 0, -.196), bead, seg=48, n=6)
        around('SOUP GAS', .060, R + .0010, .060, w, bold=.0022); around('KEEP THE HAT ON', .0235, R + .0010, .012, w, bold=.0011)
        patch(R + .001, -.128, -.080, .078, steel(name='plate', wear=0, dirt=.25)); around('No 40 217', .0165, R + .0018, -.095, darksteel(name='d2', wear=0), bold=.0007); around('NOT A STOOL', .0125, R + .0018, -.116, darksteel(name='d3', wear=0), bold=.0005)
        for i in range(8): a = i / 8 * TAU; ball(.0035, (.0245 * cos(a), .0245 * sin(a), .2415), red, (1, 1, .6), 8, 6)
    finish('gasbottle', tris=740, tex=272, nor=176, q=72, cage=.007)


@thing
def puffer():
    def look(n, x, y, z, c, r, met, m): c, _ = ink(n, c, band(n, z, .066, .098), '#e8dfc8', m); return c, r, met
    p = drawn(paint, look, color='#2f7354', wear=.42, rust=.52, dirt=.45, scratch=.5); st = steel(rust=.1); blk = paint(name='blk', color='#26272a', wear=.45); rb = rubber(dust=.3); br = brass(); cream = paper(color='#ece4cf', wear=0, dirt=.4); grn = paint(name='grn', color='#23573e', wear=0, dirt=.2, scratch=0); red = plastic(name='pin', color='#b5321f')
    R = .0765; lathe([(0, -.232), (.050, -.232), (.066, -.240), (.074, -.236), (R, -.222), (R, .118), (.074, .140), (.066, .160), (.052, .177), (.034, .188), (.024, .193), (.021, .200), (0, .200)], (0, 0, 0), p, 'z', 26, 50)
    cyl(.024, .013, (0, 0, .2025), br, seg=6, r=.0012, bseg=1); boxy((.030, .034, .034), (0, .002, .2235), br, r=.004, seg=1); cyl(.0085, .014, (.020, 0, .222), br, 'x', 8, .001, bseg=1)
    # grip and lever: pressed steel, reaching away from the gauge
    slab([(-.018, .2385), (.030, .2385), (.060, .2325), (.086, .2215), (.095, .2235), (.094, .230), (.064, .2400), (.032, .246), (-.018, .246)], .021, (0, 0, 0), blk, 'x', .0015, 1); slab([(-.022, .2475), (.012, .252), (.055, .267), (.090, .2745), (.092, .2795), (.052, .2745), (.006, .2615), (-.022, .259)], .021, (0, 0, 0), blk, 'x', .0015, 1); cyl(.0035, .028, (0, -.012, .2485), st, 'x', 8, 0)
    cyl(.0135, .012, (0, -.0195, .2215), st, 'y', 14, .0012, bseg=1)                                               # the gauge
    torus(.0095, .0017, (.0165, .010, .2475), st, 'x', 12, 5, rot=(20, 90, 0))                                    # the pin's ring
    tube([(.022, 0, .222), (.052, -.006, .232), (.086, -.016, .196), (.0945, -.020, .110), (.0945, -.018, .010), (.0945, -.016, -.062)], .0088, rb, 8, 4); lathe([(0, -.055), (.0125, -.057), (.0125, -.073), (.0100, -.080), (.0180, -.142), (.0150, -.142), (.0080, -.085), (0, -.085)], (.0945, -.016, 0), blk, 'z', 12)
    sleeve(R - .001, R + .0020, -.046, -.030, rb, 26); boxy((.018, .026, .016), (.086, -.016, -.038), rb, r=.003, seg=1)
    with detail():
        patch(R, -.165, -.056, .118, cream); around('PUFF', .040, R + .0008, -.090, grn, bold=.0010); around('AIM AWAY FROM SELF', .0088, R + .0008, -.117, grn, bold=.0002)
        around('PULL   PANIC   SQUEEZE', .0088, R + .0008, -.136, grn, bold=.0002)
        for z in (-.0615, -.1595): patch(R + .0010, z - .0015, z + .0015, .110, grn)
        cyl(.0112, .0006, (0, -.0258, .2215), cream, 'y', 24, 0); boxy((.0012, .0006, .009), (.002, -.0262, .2245), red, (0, 28, 0), 0); text('OK', .0045, (0, -.0262, .2165), grn, 'y', .0002); torus(R, .0012, (0, 0, -.212), p, seg=48, n=6)
    finish('puffer', tris=1000, tex=320, q=74)


# ------------------------------------------------------------------ rubber
@thing
def duck():
    a = scan('rubber_duck_toy', fit=('z', .186), at=(0, 0, .019))
    for m in a.data.materials:                                                         # its yellow is left to the game, beak and eyes are not
        t = m.node_tree; n = N(t); C, T = t.nodes['F_color'].inputs[0], t.nodes['F_tint'].inputs[0]; c = C.links[0].from_socket; q = n.new('ShaderNodeSeparateColor', mode='HSV'); n.put(q.inputs[0], c); h, s, v = q.outputs
        mask = n.mul(n.mul(n.step(h, .025, .045), n.step(h, .30, .40, 1., 0.)), n.mul(n.step(s, .25, .45), n.step(v, .05, .12))); g = n.math('MINIMUM', n.mul(v, .54), .8); w = n.new('ShaderNodeCombineColor'); [n.put(i, g) for i in w.inputs]
        grime = n.mul(n.step(n.add(n.mul(n.sub(1., n.ao(.03)), .9), n.mul(n.noise(.03, 3.), .5)), .45, .95), .45); c = n.mix(mask, c, w.outputs[0]); t.links.new(n.mix(grime, c, lin('#3a2a18')), C); t.links.new(mask, T)
    P = np.array([v.co for v in a.data.vertices]); top = P[P[:, 2] > P[:, 2].max() - .004].mean(0); y = top[1]; z = top[2]; print('  top of the head', top, P.min(0), P.max(0))
    felt = cloth(color='#3b5a2a', size=.05, wear=.2, dirt=.3); rib = cloth(name='rib', color='#c9b27a', size=.03, dirt=.3)
    lathe([(0, -.004), (.034, -.008), (.0385, -.0045), (.037, -.002), (.0265, -.002), (.0255, .012), (.0235, .0215), (.019, .0245), (.008, .0215), (0, .0215)], (top[0], y, z - .001), felt, 'z', 20, 50, rot=(7, -6, 0)); sl = sleeve(.024, .0272, -.0015, .0055, rib, 20); sl.location = (top[0], y, z - .001); sl.rotation_euler = (math.radians(7), math.radians(-6), 0)
    finish('duck', tris=900, tex=288, q=76, uv='new', ao_dist=.04)


@thing
def bouncer():
    def look(n, x, y, z, c, r, met, m):
        w = n.math('SINE', n.add(n.mul(n.math('ARCTAN2', y, x), 6.), n.add(n.mul(z, 38.), n.mul(n.sub(n.noise(.05, 2.), .5), 1.1)))); s = n.mul(n.step(w, -.05, .05), n.step(n.math('ABSOLUTE', z), .0660, .0666, 1., 0.)); s = n.math('MAXIMUM', s, n.step(n.math('ABSOLUTE', z), .0695, .0701)); keep = n.sub(1., n.mul(m['dirt'], .8)); return c, r, met, n.mul(s, keep)
    b = drawn(rubber, look, color='#d2cbb8', rough=.5, wear=0, dirt=.55, dirt_color='#5a4632', scratch=.35, dust=.1, bump=.25)
    ball(.075, (0, 0, 0), b, (1, 1, .99), 26, 16, (22, 14, 0))
    with detail():
        torus(.0751, .0011, (0, 0, 0), b, seg=72, n=6, rot=(22, 14, 0)); cyl(.0045, .001, (0, -.0750, 0), rubber(color='#77705f', wear=0), 'y', 16, 0)
    finish('bouncer', tris=780, tex=256, mrt=320, ao_dist=.03)


def cushion_z(x, y, fine=1.):
    r = math.hypot(x, y); k = min(1, r / .0925); a = math.atan2(x, y); h = .0355 * (1 - k ** 2.3) ** .72 if k < 1 else 0; neck = math.exp(-(a / .55) ** 2)
    rip = sin(a * 19 + 2.2 * sin(a * 3)) * (.10 + .09 * neck) * max(0, (k - .45) / .55) ** 1.3; return h * (1 + rip * fine - .10 * math.exp(-((x + .02) ** 2 + (y + .015) ** 2) / .0011))


@thing
def rudecushion():
    rb = rubber(color='#9a2140', rough=.5, worn='#c85a72', wear=.06, dirt=.4, dust=.06, scratch=.2, dirt_color='#4a2024'); dk = rubber(name='ink', color='#4c1220', wear=0, dirt=0, dust=0)

    def bag(seg, n, grow):
        pr = [.0925 * sin(i / n * PI / 2) for i in range(n + 1)]; o = lathe([(r, 1) for r in pr] + [(.0955, .4), (.1035, .4), (.1035, -.4), (.0955, -.4)] + [(r, -1) for r in reversed(pr)], (0, 0, 0), rb, 'z', seg, 50)

        def f(v):
            r = math.hypot(v.x, v.y); s = 1 if v.z > 0 else -1
            if abs(v.z) < .9: a = math.atan2(v.x, v.y); return Vector((v.x, v.y - .02, s * .0016 + .0011 * sin(a * 9)))
            return Vector((v.x, v.y - .02, s * (.0014 + cushion_z(v.x, v.y) * grow)))
        return warp(o, f)
    bag(38, 5, .985)
    m = lathe([(.017, .060), (.0150, .080), (.0135, .096), (.0140, .108), (.0175, .124), (.0225, .1385), (.0215, .1400), (.0190, .1390), (.0130, .118), (.0100, .100), (0, .098)], (0, 0, 0), rb, 'y', 16, 60); warp(m, lambda v: Vector((v.x * 1.15, v.y, v.z * .50)))
    with detail():
        bag(152, 28, 1.); torus(.1000, .0012, (0, -.02, 0), rb, seg=90, n=6)
        for s, size, y in (('LE PARP', .030, -.012), ('PLEASE BE SEATED', .0098, -.040), ('* * *', .016, .016)):
            t = apply(text(s, size, (0, y, 0), dk, 'z', bold=.0004 if size > .02 else .0001)); bmx = bmesh.new(); bmx.from_mesh(t.data); bmesh.ops.triangulate(bmx, faces=bmx.faces); bmesh.ops.subdivide_edges(bmx, edges=[e for e in bmx.edges if e.calc_length() > .003], cuts=3); bmx.to_mesh(t.data); bmx.free(); warp(t, lambda v: Vector((v.x, v.y - .02, .0014 + cushion_z(v.x, v.y) + .0005 + v.z * .3)))
    finish('rudecushion', tris=860, tex=288, ao_dist=.03)


# ------------------------------------------------------------------ things that make a noise
@thing
def airhorn():
    def look(n, x, y, z, c, r, met, m):
        a = angle(n, x, y); wave = n.add(-.066, n.mul(n.math('SINE', n.mul(a, 2.)), .008)); on = band(n, z, -.096, -.008); c, k = ink(n, c, on, '#d9b527', m, .5); c, _ = ink(n, c, n.mul(on, n.step(n.sub(z, wave), -.0003, .0003, 1., 0.)), '#a82a1c', m, .5); return c, n.lerp(k, r, .36), n.lerp(k, met, .1)
    can = drawn(steel, look, color='#b9bab8', wear=.25, dirt=.35, scratch=.5); red = plastic(color='#b8301f', rough=.36, worn='#d98a78', wear=.12, dirt=.4); bell = plastic(name='bell', color='#b8301f', rough=.36, wear=0, dirt=.45); blk = plastic(name='blk', color='#1f2022'); w = paint(name='w', color='#f3ecd8', wear=0, dirt=.15, scratch=0); al = steel(name='al', dirt=.3)
    lathe([(0, -.0985), (.028, -.1005), (.0315, -.105), (.0345, -.1035), (.0340, -.100), (.0340, -.006), (.0350, -.0045), (.0345, -.002), (.030, .004), (.022, .009), (.0205, .0125), (0, .0125)], (0, 0, 0), can, 'z', 22, 40)
    lathe([(.0205, .008), (.0235, .010), (.0235, .021), (.0190, .026), (0, .026)], (0, 0, 0), red, 'z', 16)
    slab([(-.0205, .022), (.018, .022), (.023, .040), (.030, .044), (.030, .066), (.016, .073), (-.017, .073), (-.0225, .066), (-.0235, .040)], .029, (0, 0, 0), red, 'x', .004, 2)
    lathe([(0, .015), (.0125, .015), (.0130, .040), (.0155, .062), (.0215, .086), (.0320, .107), (.0455, .1205), (.0495, .1225), (.0500, .1250), (.0480, .1255), (.0430, .1215), (.0290, .1060), (.0185, .0850), (.0115, .0600), (.0080, .048), (0, .046)], (0, 0, .055), bell, 'y', 22, 50)
    lathe([(0, .070), (.0115, .070), (.0115, .081), (.0100, .0835), (.004, .0825), (0, .0825)], (0, -.006, 0), blk, 'z', 14)
    with detail():
        around('HONK', .030, .0343, -.034, w, bold=.0011); around('IN A CAN', .0125, .0343, -.082, w, bold=.0004)
        for r, y in ((.0140, .046), (.0148, .055)): torus(r, .0011, (0, y, .055), red, 'y', 32, 6)
        for i in range(5): boxy((.0305, .0014, .024), (0, -.013 + i * .0062, .047), red, r=.0004, seg=1)
        torus(.0342, .0009, (0, 0, -.099), al, seg=40, n=6)
    finish('airhorn', tris=840, tex=288, q=76, ao_dist=.04)


@thing
def maraca():
    def look(n, x, y, z, c, r, met, m):
        a = angle(n, x, y); d = n.sub(z, .075); zig = lambda k, amp, z0, w: n.step(n.math('ABSOLUTE', n.sub(n.sub(d, z0), n.mul(n.sub(n.math('ABSOLUTE', n.sub(n.math('FRACT', n.add(n.mul(a, k / TAU), 5.)), .5)), .25), amp * 4))), w, w + .0006, 1., 0.); ln = lambda z0, w: n.step(n.math('ABSOLUTE', n.sub(d, z0)), w, w + .0006, 1., 0.)
        for mask, col in ((n.step(d, .0195, .0201), '#a82f1f'), (band(n, d, -.0125, .0195), '#d2a02a'), (n.step(d, -.0131, -.0125, 1., 0.), '#23694a')): c, _ = ink(n, c, mask, col, m)
        c, _ = ink(n, c, zig(12, .0052, .0035, .0034), '#1f4a56', m); cutin = n.math('MAXIMUM', n.math('MAXIMUM', ln(.0195, .0012), ln(-.0128, .0012)), n.math('MAXIMUM', zig(12, .0052, .0035, .0007), n.math('MAXIMUM', zig(9, .005, .036, .0008), zig(9, .005, -.030, .0008))))      # carved through the paint
        return n.mix(cutin, c, lin('#c79a62')), n.lerp(cutin, r, .75), met
    g = drawn(paint, look, color='#b98a52', rough=.34, wear=.38, worn='#b98a52', worn_metal=0., worn_rough=.6, dirt=.4, scratch=.3); wd = timber(grain='z', color='#b98550', size=.14); cord = cloth(color='#b79b68', size=.03, dirt=.5)
    lumps(lathe([(0, .0135), (.012, .0135), (.022, .020), (.035, .034), (.0445, .053), (.0485, .072), (.0475, .090), (.041, .108), (.029, .1225), (.014, .1315), (.005, .1340), (0, .1355)], (0, 0, 0), g, 'z', 24, 70), .05, .0022, 3)
    lathe([(0, .020), (.0125, .020), (.0120, .004), (.0095, -.012), (.0105, -.045), (.0128, -.080), (.0115, -.106), (.0100, -.112), (.0150, -.118), (.0165, -.125), (.0145, -.133), (.008, -.136), (0, -.136)], (0, 0, 0), wd, 'z', 14, 50)
    for i in range(4): torus(.0128 - i * .0007, .0022, (0, 0, .0125 - i * .0040), cord, seg=14, n=5)
    finish('maraca', tris=840, tex=272, q=76, ao_dist=.03)


# ------------------------------------------------------------------ the shelf
@thing
def snowglobe():
    wd = timber(color='#8a5233', grain='x', size=.16, rough=.62, wear=.35); br = brass(wear=0, dirt=.35); snow = china(color='#e6eaec', rough=.8, bump=.6, dirt=.08, wear=0, scratch=0); red = paint(color='#b5301f', wear=.15, dirt=.15); blue = china(name='win', color='#7fb0c0', wear=0); blk = plastic(color='#1c1c1e', wear=0); gr = paint(name='cactus', color='#3f7a48', wear=0, dirt=.2); wood = timber(name='post', color='#d3ab76', wear=0)
    lathe([(0, -.075), (.0600, -.075), (.0620, -.0725), (.0620, -.0660), (.0585, -.0630), (.0555, -.0580), (.0540, -.0500), (.0555, -.0440), (.0565, -.0390), (.0550, -.0355), (.0470, -.0340), (0, -.0340)], (0, 0, 0), wd, 'z', 26, 40); torus(.0475, .0022, (0, 0, -.0335), br, seg=26, n=5)
    lathe([(.0625 * cos(a), .0625 * sin(a)) for a in [-.92 + i / 11 * (PI / 2 + .92) for i in range(12)]], (0, 0, .0145), glass(color='#cfe6ee', opacity=.17, rough=.04), 'z', 26, 80)
    lumps(lathe([(.0452, -.0365), (.0440, -.0290), (.034, -.0270), (.018, -.0250), (0, -.0245)], (0, 0, 0), snow, 'z', 26, 70), .02, .0014, 2)
    # a car snowed in, a cactus with a hat of snow, a sign post
    T = lambda x, y, z: (x * cos(.45) - y * sin(.45), x * sin(.45) + y * cos(.45) - .004, z); R = (0, 0, math.degrees(.45)); boxy((.044, .019, .0095), T(0, 0, -.0165), red, R, .0025, 1); boxy((.021, .0165, .0095), T(-.002, 0, -.0080), blue, R, .002, 1, taper=.78); boxy((.0195, .0165, .0036), T(-.002, 0, -.0022), snow, R, .0016, 1); boxy((.011, .016, .0024), T(.0155, 0, -.0114), snow, R, .0011, 1)
    for x in (-.013, .013):
        for s in (-1, 1): o = cyl(.0047, .003, T(x, s * .0098, -.0205), blk, 'y', 8, 0, rot=(-90, 0, math.degrees(.45)))
    tube([(-.026, .012, -.028), (-.026, .012, .012)], .0040, gr, 8, 2, smooth=False); tube([(-.026, .012, -.008), (-.0345, .012, -.007), (-.0345, .012, .002)], .0026, gr, 6, 2, smooth=False); tube([(-.026, .012, -.013), (-.018, .012, -.012), (-.018, .012, -.002)], .0024, gr, 6, 2, smooth=False); ball(.0050, (-.026, .012, .0125), snow, (1, 1, .7), 8, 5)
    boxy((.0024, .0024, .036), (.021, .020, -.012), wood, r=0); boxy((.021, .002, .010), (.021, .0185, .0035), wood, (0, -7, 0), .0006, 1); boxy((.021, .003, .002), (.021, .0185, .0093), snow, (0, -7, 0), .0008, 1)
    with detail():
        lathe([(.050, -.0565), (.0562, -.0565), (.0552, -.0445), (.050, -.0445)], (0, 0, 0), br, 'z', 24, arc=58, rot=(0, 0, -119)); around('NOWHERE', .0088, .0566, -.0505, blk, bold=.0003); text('HERE', .0065, (.021, .0173, .0035), blk, rot=(90, -7, 0), depth=.0002, bold=.0001)
        for s in (-1, 1): ball(.0016, T(.0222, s * .006, -.0155), snow, seg=8, rings=6)
    finish('snowglobe', tris=900, tex=256, q=74, ao_dist=.02)


@thing
def fuzzydice():
    def die(at, rot, color, dot, seed):
        def fur(n, x, y, z, c, r, met, m): f = n.noise(.0022, seed, 4., .7); return n.mix(1., c, n.step(f, .30, .68, .62, 1.15), 'MULTIPLY'), 1., 0.
        k = dict(bump=.5, wear=0, dirt=.35, dirt_size=.03, scratch=0, tex=None, soft=0, blotch=.25); p, q = drawn(cloth, fur, name='fur%d' % seed, color=color, **k), cloth(name='dot%d' % seed, color=dot, wear=0, dirt=.15, size=.03); M = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()

        def skin(v, h=0.):
            c = v / .04; l = (abs(c.x) ** 5 + abs(c.y) ** 5 + abs(c.z) ** 5) ** .2; s = c / l; d = s * (.0405 + h); i = max(range(3), key=lambda j: abs(s[j])); return d + d.normalized() * .0032 * nz.fractal(d / .022 + Vector((seed * 7.1, seed, 0)), 1., 2., 2)
        lo = boxy((.08, .08, .08), (0, 0, 0), p, r=0, cut=5); warp(lo, lambda v: M @ skin(v, -.0008))
        with detail():
            hi = apply(boxy((.08, .08, .08), (0, 0, 0), p, r=0, cut=70)); hi.data.materials.append(q); mid = [f.center.copy() for f in hi.data.polygons]; warp(hi, lambda v: M @ (skin(v) + v.normalized() * .0016 * nz.noise(v / .0024)))
            def spots(at):
                for c in mid: l, a, b = at(c); yield any(math.hypot(a - x, b - y) < .0078 for x, y in l)
            u = .0185; pips = {1: [(0, 0)], 2: [(-u, u), (u, -u)], 3: [(-u, u), (0, 0), (u, -u)], 4: [(a, b) for a in (-u, u) for b in (-u, u)], 5: [(a, b) for a in (-u, u) for b in (-u, u)] + [(0, 0)], 6: [(a, b) for a in (-u, u) for b in (-u, 0, u)]}
            at = lambda c: next((pips[no], c[a], c[b]) for no, a, b, k, g in ((5, 0, 2, 1, -1), (2, 0, 2, 1, 1), (3, 1, 2, 0, 1), (4, 1, 2, 0, -1), (6, 0, 1, 2, 1), (1, 0, 1, 2, -1)) if max(range(3), key=lambda j: abs(c[j])) == k and c[k] * g > 0)
            for f, dotted in zip(hi.data.polygons, spots(at)): f.material_index = int(dotted)
    die((-.051, .002, -.046), (12, 14, 24), '#c23a63', '#efe9dc', 1); die((.051, -.002, -.014), (-14, -12, 33), '#ddd4bf', '#26252a', 2)
    c = cloth(color='#d8caa6', size=.03, wear=0, dirt=.4); tube([(-.050, .002, -.010), (-.041, .001, .040), (-.018, 0, .082), (-.002, 0, .097)], .0024, c, 6, 4); tube([(.050, -.002, .022), (.040, 0, .058), (.016, 0, .088), (.002, 0, .097)], .0024, c, 6, 4); ball(.0062, (0, 0, .0975), c, (1.1, 1, .85), 9, 6); torus(.0065, .0018, (0, 0, .1055), c, 'y', 10, 5)
    finish('fuzzydice', tris=1060, tex=256, nor=176, mrt=96, q=74, cage=.005, ao_dist=.03)


@thing
def paperplane():
    # a page of an exercise book. The lines run with the folded sheet, so they meet at the keel at a slant
    def look(n, x, y, z, c, r, met, m):
        ax = n.math('ABSOLUTE', x); u = n.add(n.mul(y, .93), n.mul(ax, .55)); l = n.math('ABSOLUTE', n.sub(n.math('FRACT', n.add(n.mul(u, 1 / .0085), 60.)), .5)); c = n.mix(n.mul(n.step(l, .06, .10, 1., 0.), .85), c, lin('#6d8fbc')); v = n.sub(ax, n.mul(n.sub(.14, y), .30)); c = n.mix(n.mul(n.step(n.math('ABSOLUTE', v), .0005, .0009, 1., 0.), .7), c, lin('#c0524a')); return c, r, met
    p = drawn(paper, look, color='#ece5d2', wear=.15, worn='#faf6ea', dirt=.28, soft=0, blotch=.2, bump=.35); W = lambda s, x, y, z: Vector((s * x, y, z))

    def leaf(tri, n=6, t=.0009, bend=0., sd=0., up=0.):
        bm = bmesh.new(); a, b, c = tri; g = {}
        for i in range(n + 1):
            for j in range(n + 1 - i): v = a + (b - a) * (i / n) + (c - a) * (j / n); w = abs(v.x) / .09; v = v + Vector((0, 0, up + bend * w * w + .0011 * nz.noise(v / .03 + Vector((sd, 0, 0))) * min(1, w * 4))); g[i, j] = bm.verts.new(v)
        for i in range(n):
            for j in range(n - i):
                bm.faces.new((g[i, j], g[i + 1, j], g[i, j + 1]))
                if i + j < n - 1: bm.faces.new((g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
        for f in bm.faces: f.normal_update()
        if bm.faces[:][0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        o = solid(_obj(bm, p, (0, 0, 0), (0, 0, 0), 30), t, 0); o.modifiers['t'].use_rim = False; return apply(o)                    # no rim: it would only be a black line

    for s in (-1, 1):
        nose, root, tip, keel = W(s, 0, .14, .001), W(s, .0085, -.110, .010), W(s, .090, -.104 if s > 0 else -.110, .019), W(s, .0006, -.100, -.045)
        leaf((nose, root, tip), 6, .0009, -.007 if s > 0 else .002, s * 3.); leaf((nose, root.lerp(nose, .22), tip.lerp(root, .38).lerp(nose, .25)), 4, .0007, -.004, s * 3., .0009)      # the flap folded in before
        leaf((nose, root, keel), 3, .0010, 0., s)
    finish('paperplane', tris=560, tex=320, cull=False, ao_dist=.02)


@thing
def tinbeetle():
    def shell(n, x, y, z, c, r, met, m):
        ax = n.math('ABSOLUTE', x); d = lambda u, v: far(n, n.sub(ax, u), n.sub(y, v)); line = n.step(ax, .0016, .0021, 1., 0.)
        for u, v, a in ((.029, -.012, .0125), (.025, .034, .0100), (.0125, .058, .0055), (.012, -.050, .0055)):
            q = d(u, v)
            for k, col in ((1., '#c9a23c'), (.86, '#ece0bd'), (.48, '#a8301f')): c, _ = ink(n, c, n.step(q, a * k - .0003, a * k + .0003, 1., 0.), col, m, .5)
        c, _ = ink(n, c, line, '#1c2226', m); c, _ = ink(n, c, n.step(n.math('ABSOLUTE', n.sub(ax, .0033)), .0005, .0009, 1., 0.), '#c9a23c', m); c, _ = ink(n, c, n.step(z, -.0050, -.0044, 1., 0.), '#c9a23c', m); return c, r, met

    def face(n, x, y, z, c, r, met, m):
        ax = n.math('ABSOLUTE', x); d = far(n, n.sub(ax, .0115), n.sub(z, .0035)); front = n.step(y, -.081, -.080, 1., 0.); at = lambda q, a: n.mul(front, n.step(q, a - .0003, a + .0003, 1., 0.)); mouth = far(n, x, n.sub(z, -.0010))
        for q, col in ((at(d, .0068), '#c9a23c'), (at(d, .0060), '#ece0bd'), (at(far(n, n.sub(ax, .0100), n.sub(z, .0028)), .0032), '#15171a'), (n.mul(n.mul(front, band(n, mouth, .0098, .0118, .0003)), n.step(z, -.0072, -.0068, 1., 0.)), '#c03a26')): c, _ = ink(n, c, q, col, m, .4)
        return c, r, met
    g = drawn(paint, shell, color='#24704c', rough=.26, wear=.3, worn='#b9b4a6', dirt=.35, rust=.12, scratch=.45); tin = brass(color='#a58238', dirt=.4); navy = drawn(paint, face, name='navy', color='#1f2a38', rough=.28, wear=.3, scratch=.4); st = steel(); rb = rubber(); blk = paint(name='blk', color='#15171a', wear=0)
    oval = lambda v: Vector((v.x * .9, v.y * 1.25, v.z))
    warp(lathe([(.0585, -.0125), (.0600, -.0120)] + [(.060 * cos(a), -.012 + .057 * sin(a)) for a in [i / 7 * PI / 2 for i in range(1, 8)]], (0, 0, 0), g, 'z', 26, 60), oval); warp(lathe([(0, -.0230), (.050, -.0230), (.0560, -.0195), (.0608, -.0185), (.0615, -.0135), (.0608, -.0110), (.0590, -.0110)], (0, 0, 0), tin, 'z', 26, 40), oval)
    ball(.026, (0, -.073, -.002), navy, (1.1, .9, .82), 16, 10)
    for s in (-1, 1):
        tube([(s * .010, -.080, .015), (s * .019, -.093, .036), (s * .033, -.102, .043)], .0014, tin, 6, 3); ball(.0032, (s * .034, -.1025, .0435), tin, seg=7, rings=5)
        for y in (-.035, .035): cyl(.016, .010, (s * .046, y, -.0345), rb, 'x', 14, .002, bseg=1); cyl(.0085, .0114, (s * .046, y, -.0345), st, 'x', 10, .001, bseg=1); boxy((.012, .010, .014), (s * .034, y, -.027), tin, r=.001, seg=1)
    with part('key', 'spin', (0, .030, .045)):
        cyl(.0038, .034, (0, .030, .055), st, seg=8, r=0); a0 = math.acos(.0132 / .0155); arc = [-(PI - a0) + i / 13 * 2 * (PI - a0) for i in range(14)]; out = [(.0132 + .0155 * cos(a), .0155 * sin(a)) for a in arc]; out = out + [(-x, -z) for x, z in out]; circ = lambda u: [(u + .0078 * cos(i / 10 * TAU), .0078 * sin(i / 10 * TAU)) for i in range(10)]
        slab(out, .0036, (0, .030, .0795), st, 'y', .0008, 1, (circ(.0140), circ(-.0140)))
    cyl(.0075, .004, (0, .030, .0405), tin, seg=12, r=.001, bseg=1)
    with detail():
        for i in range(14): a = (i + .5) / 14 * TAU; boxy((.0065, .0022, .0050), (.0615 * .9 * cos(a), .0615 * 1.25 * sin(a), -.0150), tin, (0, 0, math.degrees(math.atan2(1.25 * cos(a), -.9 * sin(a)))), .0004, 1)
        text('MADE BY SOMEBODY', .0065, (0, 0, -.0232), blk, '-z', .0002)
    finish('tinbeetle', tris=730, tex=256, q=68, ao_dist=.03)


@thing
def skittle():
    def look(n, x, y, z, c, r, met, m):
        c, a = ink(n, c, n.math('MAXIMUM', band(n, z, .0440, .0525), band(n, z, .0590, .0675)), '#a82a1e', m); a_ = angle(n, x, y); crack = n.mul(n.step(n.voronoi(.016, 4., 'DISTANCE_TO_EDGE'), .012, .03, 1., 0.), n.step(m['big'], .42, .62)); c = n.mix(n.mul(crack, .5), c, lin('#6d5334')); hits = n.mul(n.step(n.noise(.013, 9., 4.), .64, .69), band(n, z, -.095, -.030, .01)); c = n.mix(n.mul(hits, .75), c, lin('#3d3a38')); return c, n.lerp(crack, r, .6), met
    p = drawn(china, look, color='#e2d8bd', rough=.20, wear=.42, worn='#b58a58', worn_rough=.65, wear_width=.004, dirt=.38, scratch=.45, blotch=.25, bump=.12); blk = plastic(color='#2a2a2b'); red = paint(name='r', color='#a82a1e', wear=0, dirt=0, scratch=0)
    inch = .298 / 15; prof = [(0, .0), (.95, .0), (1.03, .10), (1.415, .75), (1.953, 2.25), (2.255, 3.375), (2.383, 4.5), (2.282, 5.875), (1.852, 7.25), (1.236, 8.625), (.983, 9.375), (.90, 10.), (.935, 10.875), (1.047, 11.75), (1.203, 12.625), (1.27, 13.4), (1.17, 14.15), (.86, 14.70), (.45, 14.93), (0, 15.)]
    lathe([(r * inch, -.150 + h * inch) for r, h in prof], (0, 0, 0), p, 'z', 24, 60)
    with detail():
        sleeve(.012, .0208, -.1504, -.1485, blk, 30); around('No 7', .021, .0456, -.030, red, bold=.0006); around('ALWAYS LEFT STANDING', .0062, .0469, -.050, red, bold=.0001)
    finish('skittle', tris=900, tex=288, ao_dist=.04)


@thing
def poopswirl():
    w = drawn(plastic, lambda n, x, y, z, c, r, met, m: (n.mix(1., c, n.step(n.noise(.012, 2., 6.), .3, .7, .72, 1.22), 'MULTIPLY'), n.lerp(n.step(n.noise(.02, 5.), .4, .65), .20, .46), 0., 1.), color='#bcbcbc', wear=0, dirt=0, scratch=0, bump=.7, blotch=.4)
    pts, rad, n = [], [], 34; turns = 3.35
    for i in range(n + 1):
        t = i / n; a = .5 + TAU * turns * (1 - (1 - t) ** 1.25); R = .0590 * (1 - t) ** .85; pts.append((R * cos(a) * (1 + .05 * sin(i)), R * sin(a), -.0555 + .105 * t ** 1.05)); rad.append(min(1, .30 + i * .15) * (1 - .64 * t) * (1 + .06 * sin(i * 1.9)))
    pts += [(.004, .002, .066), (.011, .004, .082), (.022, .006, .090), (.028, .007, .086)]; rad += [.30, .22, .13, .05]
    o = lumps(tube(pts, .0300, w, 12, 2, radii=rad), .03, .0028, 4); warp(o, lambda v: Vector((v.x, v.y, max(v.z, -.083 + .001 * nz.noise(v / .02)))))
    warp(o, lambda v: Vector((v.x * 1.18, v.y * 1.18, v.z * 1.11 - .0049)))
    finish('poopswirl', tris=900, tex=256, ao_dist=.03, sharp=80)


run()
