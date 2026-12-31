import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import forge; from forge import *
# What a wheel is fixed to: brakes, hubs, arms, springs, dampers, axles. One picture for all of it; src/art/running.js cuts the pieces to the measure of each car, joins them to one mesh and moves them.
# Every piece is that of the LEFT side: x points out of the car, y up, z forward (the axes of the game, G() turns them). Its origin is the place it turns about or hangs on:
#   rotor drum plate calliper knuckle stud cap    the middle of the face the wheel is bolted to (x = 0)
#   arm tie shaft tube      the outer end; they run to -x and are stretched in their plain middle (LONG in running.js has the lengths)
#   coil damper leaf        the lower end, the lower eye, the middle of the axle            rod   the upper eye of the damper            diff mount hole   their middle


def spot(i): return G((i % 4 - 1.5) * .62, (i // 4 - 1.5) * .50, 0)          # far apart, or they would darken each other
def at_(o, p): o.location = Vector(o.location) + Vector(p); return o
def sector(pts, a0, a1, n, mat):
    """a solid: the outline (radius, x) turned about the axle from a0 to a1, 0 is up, forward is positive"""
    V, F, m = [], [], len(pts)
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; V += [G(x, r * cos(a), r * sin(a)) for r, x in pts]
    for i in range(n): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple(range(n * m, n * m + m))[::-1]]; me = bpy.data.meshes.new('s'); me.from_pydata([tuple(v) for v in V], [], F); me.update(); bm = bmesh.new(); bm.from_mesh(me); return forge._obj(bm, mat, (0, 0, 0), (0, 0, 0), 35)
def X(pts, mat, seg=28, smooth=35): return lathe([(r, x) for x, r in pts], (0, 0, 0), mat, 'x', seg, smooth)          # turned about the axle, points (x, radius)


class piece:
    """with piece(3, 'drum'): ...   whatever is made inside goes to its own place"""
    def __init__(s, i, name): s.p = spot(i); s.w = part(name, 'off', tuple(s.p))
    def __enter__(s): s.had = set(bpy.data.objects); s.w.__enter__()
    def __exit__(s, *a):
        s.w.__exit__(); bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o not in s.had: o.matrix_world = Matrix.Translation(s.p) @ o.matrix_world


@thing
def running():
    ci = castiron(color='#5a534c', rust=.42, rust_color='#6d3d22', dirt=.45, wear=.4); dr = castiron('drum', color='#4d4944', rust=.30, dirt=.4, wear=.5, worn='#9a958c'); st = steel(color='#a5a39c', rough=.36, dirt=.35, rust=.10, scratch=.7); tr = steel('track', color='#b9b7b0', rough=.26, dirt=.18, scratch=.9, bump=.15)
    bk = paint('frame', color='#4e4a45', rough=.62, rust=.22, dirt=.4, dirt_color='#6b5538', wear=.35); ca = paint('calliper', color='#a8925a', rough=.5, metal=.5, rust=.10, dirt=.45, wear=.3); ru = rubber(color='#35322f', dirt=.45, dirt_color='#7d6a4c', dust=.3); co = paint('coil', color='#c9c5bb', rough=.45, rust=.12, dirt=.35, wear=.3); zn = steel('zinc', color='#b7ab84', rough=.42, metal=.8, dirt=.4, rust=.06); dk = paint('dark', color='#14110f', rust=0., wear=0., dirt=0., scratch=0., rough=.95, bump=0.); br = brass(dirt=.5)

    with piece(0, 'rotor'):
        X([(0, .001), (0, .060), (-.004, .068), (-.026, .071), (-.030, .076)], ci, 28); X([(-.0295, .074), (-.030, .084), (-.030, .128), (-.0325, .130), (-.0475, .130), (-.050, .128), (-.050, .070), (-.046, .062), (-.046, .001)], tr, 40, 30)
        with detail():
            X([(-.0358, .1303), (-.0358, .1306), (-.0442, .1306), (-.0442, .1303)], dk, 90); [boxy((.0090, .0030, .0010), G(-.040, .1306 * cos(a), .1306 * sin(a)), tr, (math.degrees(a), 0, 0), r=0) for a in [TAU * i / 48 for i in range(48)]]       # the gap that lets the air through
            X([(-.0300, .0842), (-.0290, .0850), (-.0300, .0858)], ci, 90); [cyl(.0032, .002, G(-.0300, .106 * cos(a), .106 * sin(a)), dk, 'x', 12, 0) for a in [TAU * (i + .5) / 10 for i in range(10)]]; [cyl(.0038, .002, G(0, .036 * cos(a), .036 * sin(a)), dk, 'x', 12, 0) for a in (.6, .6 + PI)]
    with piece(1, 'drum'):
        X([(0, .001), (0, .062), (-.003, .066), (-.0045, .094), (-.010, .110), (-.018, .1235), (-.026, .1275), (-.029, .133), (-.032, .133), (-.034, .1275), (-.040, .1275), (-.042, .133), (-.045, .133), (-.047, .1275), (-.053, .1275), (-.055, .1345), (-.070, .1345), (-.073, .131), (-.073, .080)], dr, 40, 40)
        with detail(): X([(-.0044, .0700), (-.0036, .0712), (-.0044, .0724)], st, 90); cyl(.007, .002, G(-.0058, .083, 0), dk, 'x', 16, 0); [cyl(.0036, .0022, G(-.0002, .041 * cos(a), .041 * sin(a)), dk, 'x', 12, 0) for a in (1.1, 1.1 + PI)]; X([(-.0725, .1348), (-.0725, .1349), (-.0705, .1349), (-.0705, .1348)], dk, 90)
    with piece(2, 'plate'):                                                                # behind the drum, does not turn
        X([(-.0705, .1385), (-.0745, .1405), (-.0785, .1390), (-.0790, .118), (-.0835, .110), (-.0835, .066), (-.0800, .058), (-.0880, .050), (-.0880, .001)], bk, 36, 40); X([(-.0705, .1385), (-.0720, .1355), (-.0735, .118)], bk, 36)
        o = boxy((.022, .070, .026), G(-.090, .092, 0), ci, r=.006); [bolt(G(-.0835, .055 * cos(a), .055 * sin(a)), '-x', .0072, st) for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)]; cyl(.0085, .020, G(-.101, .092, -.016), zn, 'x', 6, .001)
        tube([G(-.108, .092, -.016), G(-.128, .088, -.030), G(-.135, .050, -.052), G(-.118, .014, -.050)], .0058, ru, 7, 5)
        with detail(): [cyl(.0075, .003, G(-.0838, -.095, z), ru, 'x', 14, .001) for z in (-.022, .022)]; [cyl(.0045, .003, G(-.0800, .127 * cos(a), .127 * sin(a)), st, 'x', 12, .0008) for a in (.9, 2.3, 4.0, 5.4)]; torus(.0085, .0011, G(-.0838, -.070, 0), bk, 'x', 24)
    with piece(3, 'calliper'):                                                             # it sits behind the axle; with it the housing of the bearing
        out = [(.094, -.006), (.128, -.006), (.147, -.012), (.153, -.022), (.153, -.060), (.145, -.069), (.126, -.075), (.092, -.075), (.092, -.0545), (.1335, -.0535), (.1335, -.0265), (.094, -.0255)]; a = -PI / 2
        bevel(sector(out, a - .40, a + .40, 7, ca), .0018, 1); cyl(.025, .026, G(-.082, 0, -.116), ca, 'x', 20, .004); X([(-.040, .001), (-.040, .038), (-.060, .042), (-.086, .044), (-.086, .001)], ci, 22)
        slab([(z, y) for z, y in ((.020, .034), (-.062, .062), (-.106, .060), (-.106, .046), (-.076, .036), (-.076, -.036), (-.106, -.046), (-.106, -.060), (-.062, -.062), (.020, -.034))], .012, G(-.076, 0, 0), ci, r=.0025, rot=(90, 0, -90)); [bolt(G(-.082, y, -.100), '-x', .0075, st) for y in (.052, -.052)]
        tube([G(-.092, .012, -.120), G(-.112, .026, -.118), G(-.124, .050, -.082), G(-.112, .050, -.034)], .0055, ru, 7, 5)
        with detail(): [boxy((.0025, .020, .014), G(-.0052, .114 * cos(b), .114 * sin(b)), ca, (math.degrees(b), 0, 0), r=.001) for b in (a - .2, a + .2)]; cyl(.017, .002, G(-.0955, 0, -.116), ca, 'x', 24, .0008); cyl(.004, .008, G(-.080, .036, -.128), br, 'x', 6, .0005); [boxy((.030, .0012, .046), G(-.041, .1534 * cos(b), .1534 * sin(b)), dk, (math.degrees(b), 0, 0), r=0) for b in (a - .13, a + .13)]
    with piece(4, 'knuckle'):
        X([(-.082, .001), (-.082, .046), (-.092, .048), (-.110, .040), (-.128, .036), (-.130, .001)], ci, 22)
        body = [(-.022, .100), (-.008, .112), (.010, .112), (.022, .100), (.026, .060), (.046, .020), (.046, -.022), (.028, -.052), (.024, -.088), (.010, -.100), (-.010, -.100), (-.024, -.088), (-.028, -.052), (-.046, -.022), (-.046, .020), (-.026, .060)]
        slab([(-z, y) for z, y in body], .030, G(-.106, 0, 0), ci, r=.006, seg=2, rot=(90, 0, -90)); tube([G(-.106, -.020, .030), G(-.106, -.026, .075), G(-.112, -.026, .118)], .0125, ci, 8, 4, radii=[1.35, 1, .95])
        for y, d in ((.112, 1), (-.100, -1)): cyl(.0185, .020, G(-.106, y - d * .004, 0), st, 'z', 16, .003); cyl(.0135, .014, G(-.106, y + d * .010, 0), ru, 'z', 14, .004)
        cyl(.0155, .024, G(-.112, -.026, .118), st, 'z', 14, .003)
    with piece(5, 'arm'):                                                                   # pressed from one sheet, a hole in the middle, bushes at the inner end
        half_ = [(.014, .020), (-.006, .026), (-.055, .034), (-.150, .058), (-.300, .128), (-.352, .134), (-.360, .118), (-.352, .100)]; ins_ = [(-.352, -.100), (-.360, -.118), (-.352, -.134), (-.300, -.128), (-.150, -.058), (-.055, -.034), (-.006, -.026), (.014, -.020)]
        slab(half_ + [(-.300, .088), (-.262, .062), (-.262, -.062), (-.300, -.088)] + ins_, .024, G(0, 0, 0), bk, 'z', r=.006, seg=2, holes=[[(-.100, .012), (-.100, -.012), (-.205, -.052), (-.215, -.040), (-.215, .040), (-.205, .052)]])
        cyl(.0165, .034, (0, 0, 0), st, 'z', 16, .004); [(cyl(.0195, .042, G(-.346, 0, z), ru, 'y', 16, .004), cyl(.0085, .056, G(-.346, 0, z), st, 'y', 10, .001)) for z in (.117, -.117)]
        with detail(): [bolt(G(x, .0125, z), 'z', .0055, st) for x, z in ((.0, .017), (.0, -.017), (-.030, 0))]
    with piece(6, 'coil'):
        n = 4.6; N_ = 38; r = .041; w = .0072; h = .26; pts = [(r * cos(TAU * n * i / N_), r * sin(TAU * n * i / N_), w + .004 + (h - 2 * w - .008) * (lambda k: k if 0 else max(0, min(1, (k * n - .55) / (n - 1.1))))(i / N_)) for i in range(N_ + 1)]
        o = tube(pts, w, co, 4, 1, smooth=False); [lathe([(.001, z), (.050, z), (.053, z + d * .003), (.053, z + d * .008), (.030, z + d * .009)], (0, 0, 0), bk, 'z', 20) for z, d in ((-.002, 1), (h + .002, -1))]
    with piece(7, 'damper'):
        lathe([(.001, .014), (.0205, .014), (.0215, .018), (.0215, .186), (.0190, .192), (.0085, .194), (.0085, .198)], (0, 0, 0), bk, 'z', 16); cyl(.0165, .030, (0, 0, 0), ru, 'x', 14, .003); cyl(.0070, .044, (0, 0, 0), st, 'x', 8, .001)
        with detail(): torus(.0216, .0012, (0, 0, .030), bk, 'z', 40)
    with piece(8, 'rod'):
        cyl(.0070, .205, (0, 0, -.1125), tr, 'z', 10, .0005); lathe([(.001, -.012), (.0240, -.013), (.0255, -.018), (.0255, -.118), (.0240, -.118), (.0235, -.030)], (0, 0, 0), bk, 'z', 16); cyl(.0165, .030, (0, 0, 0), ru, 'x', 14, .003); cyl(.0070, .044, (0, 0, 0), st, 'x', 8, .001)
    with piece(9, 'leaf'):                                                                  # five leaves, clips, two bolts bent round the axle. x is its width, z its length
        for k, L in enumerate((.50, .44, .35, .26, .16)): y0 = .050 - k * .0085 + .034; o = boxy((.052 - k * .0008, 2 * L, .0078), (0, 0, 0), bk, r=.0012, seg=1, cut=0); apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).y) > L], cuts=11 if k < 2 else 7, use_grid_fill=False); bm.to_mesh(o.data); bm.free(); warp(o, lambda p, y0=y0: Vector((p.x, p.y, p.z + y0 + .085 * (p.y / .5) ** 2)))
        [(cyl(.017, .056, G(0, .084 + .085, z), bk, 'x', 14, .002), cyl(.0085, .076, G(0, .084 + .085, z), st, 'x', 8, .001)) for z in (.505, -.505)]; [boxy((.010, .030, .052), G(s * .034, .084 + .100, .505), bk, r=.002) for s in (1, -1)]
        for z in (-.036, .036): tube([G(-.031, .104, z), G(-.031, -.012, z), G(-.020, -.036, z), G(0, -.043, z), G(.020, -.036, z), G(.031, -.012, z), G(.031, .104, z)], .0055, zn, 6, 1, smooth=False)
        boxy((.080, .096, .010), G(0, .094, 0), bk, r=.002); [boxy((.060, .016, .040), G(0, .067 + .085 * (z / .5) ** 2, z), zn, r=.002) for z in (.215, -.215)]; boxy((.066, .100, .016), G(0, .036, 0), ci, r=.003)
        with detail(): [bolt(G(x, .099, z), 'z', .0075, st) for x in (-.031, .031) for z in (-.036, .036)]
    with piece(10, 'tube'):                                                                 # half of a stiff axle
        X([(.004, .001), (.004, .052), (-.008, .055), (-.014, .052), (-.018, .038), (-.050, .034), (-.300, .034), (-.340, .046), (-.360, .050), (-.360, .001)], bk, 18, 40); [bolt(G(-.014, .046 * cos(a), .046 * sin(a)), '-x', .0055, st, washer=False) for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)]
    with piece(11, 'diff'):
        lathe([(.001, .088), (.045, .082), (.078, .062), (.098, .022), (.104, .006), (.104, -.010), (.096, -.030), (.066, -.062), (.044, -.084), (.040, -.150), (.046, -.154), (.046, -.166), (.001, -.166)], (0, 0, 0), ci, 'y', 26, 45)          # its cover to the back, its nose to the front
        [bolt(Vector((.099 * cos(a), .012, .099 * sin(a))), 'y', .0060, st, washer=False) for a in [TAU * i / 10 for i in range(10)]]; X([(-.13, .050), (-.095, .066), (.095, .066), (.13, .050)], ci, 20, 50)
        with detail(): cyl(.010, .006, Vector((0, .078, -.040)), st, 'y', 6, .001); X([(.070, .0665), (.074, .0680), (.078, .0665)], ci, 60)
    with piece(12, 'shaft'):                                                                # drives a wheel that has its own arms
        folds = lambda x0, r0, r1, n, d: [(x0 + d * (.052 * i / (2 * n)), (r0 + (r1 - r0) * i / (2 * n)) + (.0042 if i % 2 else -.0042)) for i in range(2 * n + 1)]
        X([(.010, .001), (.010, .037), (-.004, .038)], st, 18); X([(-.004, .036)] + folds(-.008, .035, .020, 4, -1) + [(-.066, .0135)], ru, 18, 20); X([(-.060, .0125), (-.300, .0125)], bk, 10); X([(-.294, .0135)] + folds(-.300, .020, .035, 4, -1) + [(-.356, .036)], ru, 18, 20); X([(-.356, .038), (-.372, .037), (-.372, .001)], st, 18)
        with detail(): [X([(x - .003, r), (x - .003, r + .0009), (x + .003, r + .0009), (x + .003, r)], st, 60) for x, r in ((-.0055, .0368), (-.0635, .0140), (-.2965, .0140), (-.3545, .0362))]
    with piece(13, 'tie'):
        X([(.004, .001), (-.014, .0125), (-.040, .0110), (-.046, .0080), (-.255, .0080), (-.261, .0110), (-.286, .0125), (-.304, .001)], zn, 10, 40); [cyl(.0145, .026, G(x, 0, 0), st, 'z', 14, .003) for x in (0, -.300)]; [cyl(.0115, .012, G(x, .018, 0), ru, 'z', 12, .004) for x in (0, -.300)]; cyl(.0125, .012, G(-.060, 0, 0), zn, 'x', 6, .0008)
    with piece(14, 'mount'):                                                                # where a spring or damper ends at the car: a plate, a rubber, three screws. It hangs under the metal
        lathe([(.001, 0), (.056, 0), (.056, -.005), (.044, -.008), (.040, -.018), (.028, -.022), (.001, -.022)], (0, 0, 0), bk, 'z', 20); [cyl(.0062, .006, (.049 * cos(a), .049 * sin(a), -.007), st, 'z', 6, .0006) for a in (.4, .4 + TAU / 3, .4 + 2 * TAU / 3)]

    with piece(15, 'hole'):                                                                 # an opening in the wheel house, with a lip of rubber
        E_ = lambda x, k: [Vector((x, .118 * k * cos(TAU * i / 26) * (abs(cos(TAU * i / 26)) ** -.35 if abs(cos(TAU * i / 26)) > .02 else 1), .060 * k * sin(TAU * i / 26) * (abs(sin(TAU * i / 26)) ** -.35 if abs(sin(TAU * i / 26)) > .02 else 1))) for i in range(26)]
        rings = [E_(0, 1.), E_(.006, .97), E_(.006, .89), E_(.0015, .86)]; V = [tuple(v) for r in rings for v in r]; F = [(i * 26 + j, i * 26 + (j + 1) % 26, (i + 1) * 26 + (j + 1) % 26, (i + 1) * 26 + j) for i in range(3) for j in range(26)]; me = bpy.data.meshes.new('h'); me.from_pydata(V, [], F); me.update(); put(bpy.data.objects.new('h', me), ru)
        me = bpy.data.meshes.new('h'); me.from_pydata([tuple(v) for v in E_(.0015, .86)], [], [tuple(range(26))]); me.update(); put(bpy.data.objects.new('h', me), dk)
    with part('stud', 'off', tuple(G(1.25, -.75, 0))): o = G(1.25, -.75, 0); cyl(.0066, .030, o + G(.013, 0, 0), st, 'x', 8, .001); cyl(.0115, .004, o + G(.001, 0, 0), st, 'x', 10, .0005)
    with part('cap', 'off', tuple(G(1.25, -.25, 0))): lathe([(.031, -.002), (.031, .004), (.0255, .006), (.0245, .019), (.020, .0225), (.001, .0235)], tuple(G(1.25, -.25, 0)), zn, 'x', 18)
    with part('hanger', 'off', tuple(G(-1.25, .25, 0))): [slab([(-.024, -.020), (.024, -.020), (.046, .120), (-.046, .120)], .006, G(-1.25 + s * .040, .25, 0), bk, 'x', r=.0012, seg=1) for s in (1, -1)]; cyl(.0085, .100, G(-1.25, .25, 0), st, 'x', 8, .001); boxy((.092, .080, .008), G(-1.25, .250 + .119, 0), bk, r=.001, seg=1)      # it holds an end of the leaves to the frame
    finish('running', tris=2250, tex=512, nor=448, mrt=256, uv='new', cull=False, sharp=40, ao=.65, cage=.004, most=1.0, q=78)


run()
