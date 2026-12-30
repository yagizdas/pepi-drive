import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Food. The label side is +z in the game (Blender -y). A stage that is partly eaten has the origin of the whole one: apple, apple_bite, apple_core.
R = np.random.RandomState


def food(c, c2=None, size=.012, lo=.42, hi=.62, rough=.5, coat=None, **k):
    """clean stuff to eat. c2: a second colour in blots of `size`; coat as in surface(), it comes after them"""
    def both(n, col, r, m, masks):
        if c2: col = n.mix(n.step(n.noise(size, 3.3), lo, hi), col, lin(c2))
        return coat(n, col, r, m, masks) if coat else (col, r, m)
    return surface('f', **{**dict(color=c, rough=rough, bump=.25, wear=0, dirt=0, scratch=0, blotch=.12, soft=.0006, coat=both), **k})


def far(n, stretch=(1, 1, 1), off=(0, 0, 0)):
    """distance from a point"""
    g = n.new('ShaderNodeNewGeometry').outputs['Position']; s = n.new('ShaderNodeVectorMath', operation='SUBTRACT'); n.put(s.inputs[0], g); s.inputs[1].default_value = off
    m = n.new('ShaderNodeVectorMath', operation='MULTIPLY'); n.put(m.inputs[0], s.outputs[0]); m.inputs[1].default_value = stretch; l = n.new('ShaderNodeVectorMath', operation='LENGTH'); n.put(l.inputs[0], m.outputs[0]); return l.outputs['Value']


def axis(n, i):
    s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return s.outputs[i]


def bites(a, mat, *l, seed=0, rough=.10):
    """takes mouthfuls out: (x, y, z, radius) each, with the marks of teeth round the edge"""
    q = R(seed); c = []
    for x, y, z, r in l:
        c.append(lumps(ball(r, (x, y, z), mat, seg=28, rings=18), r * .5, r * rough, seed))
        for i in range(5): v = Vector(q.normal(size=3)).normalized(); c.append(ball(r * .42, Vector((x, y, z)) + v * r * .68, mat, seg=14, rings=9))
    return cut(a, *c)


def wedge(a0, a1, rad, h, mat, ax='z', cuts=0, bump=0., seed=0):
    """a piece of a pie from a0 to a1 (radians), to be cut away or kept"""
    n = max(2, int(abs(a1 - a0) / .25)); bm = bmesh.new(); A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; top = [[bm.verts.new((0, 0, z))] + [bm.verts.new((rad * cos(a), rad * sin(a), z)) for a in A] for z in (-h / 2, h / 2)]
    for i in range(1, n + 1): bm.faces.new((top[0][0], top[0][i + 1], top[0][i])); bm.faces.new((top[1][0], top[1][i], top[1][i + 1])); bm.faces.new((top[0][i], top[0][i + 1], top[1][i + 1], top[1][i]))
    for i in (1, n + 1): bm.faces.new((top[0][0], top[0][i], top[1][i], top[1][0]))
    if cuts: bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    o = _obj_(bm, mat, ax); return lumps(o, .05, bump, seed) if bump else o


def _obj_(bm, mat, ax):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('w'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('w', me); put(o, mat); M = {'z': Matrix(), 'x': Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))}[ax]; me.transform(M); return o


def done(name, tris, tex, **k): finish(name, tris=tris, tex=tex, **{**dict(ao=.4, ao_dist=.05, uv='new', q=74), **k})


def beads(l, mat, seg=8, rings=6):
    """many small ellipsoids in one mesh: (place, outward, (across, along, out), turned by) each"""
    bm = bmesh.new()
    for p, n, s, spin in l:
        M = Matrix.Translation(Vector(p)) @ Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z') @ Matrix.Diagonal((*s, 1)); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1, matrix=M)
    return _obj_(bm, mat, 'z')


def onto(o, a, at, lift=.0005, way=(0, 1, 0)):
    """lays print on a bulging surface. way: where it is pressed to, at: where its own middle is along that"""
    t = BVHTree.FromObject(a, bpy.context.evaluated_depsgraph_get()); d = Vector(way)
    def f(v): p = v - d * v.dot(d); h = t.ray_cast(p - d, d)[0]; return p + d * ((h.dot(d) if h else at) - lift + v.dot(d) - at)
    return warp(o, f)


def tail(a, mat, x, seed=0, r=.034):
    """bitten off at x, what lies beyond is gone"""
    cut(a, boxy((.5, .5, .5), (x + .25 + r * .28, 0, 0), mat, r=0)); return bites(a, mat, (x + r * .62, -r * .45, r * .25, r * .78), (x + r * .66, r * .5, -r * .1, r * .8), (x + r * .7, 0, -r * .6, r * .72), seed=seed, rough=.08)


def islands(a, *l):
    """keeps only some of the loose pieces of a mesh, counted in the order of their first corner"""
    bm = bmesh.new(); bm.from_mesh(a.data); left = list(bm.verts); seen = set(); n = -1; gone = []
    for v in left:
        if v in seen: continue
        n += 1; todo = [v]; seen.add(v); own = []
        while todo:
            q = todo.pop(); own.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); todo.append(w)
        if n not in l: gone += own
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(a.data); bm.free(); return a


# ------------------------------------------------------------------ apple
def anapple(): return scan('food_apple_01', fit=('z', .092), at=(0, 0, 0), sat=1.08, bright=1.12)
def appleflesh():
    def coat(n, c, r, m, k): core = n.step(far(n, (1, 1, .55)), .010, .017); return n.mix(core, lin('#cdbb74'), c), r, m
    return food('#f2e3ae', '#e3c37c', .016, .5, .7, .42, coat, bump=.5)


@thing
def apple(): anapple(); done('apple', tris=680, tex=256, uv=None)


@thing
def apple_bite():
    f = appleflesh(); a = anapple(); bites(a, f, (.022, -.046, .012, .024), (.000, -.050, -.006, .021), (.040, -.030, -.004, .022), seed=3, rough=.06); done('apple_bite', tris=600, tex=256)


@thing
def apple_core():
    f = appleflesh(); pip = food('#3a1c0c', rough=.3); a = anapple()
    c = lathe([(.10, -.022), (.044, -.024), (.030, -.025), (.0195, -.017), (.0145, -.004), (.0145, .008), (.020, .018), (.032, .025), (.046, .024), (.10, .022), (.10, -.022)], (.001, .001, 0), f, 'z', 40); apply(c); w = c.modifiers.new('s', 'SUBSURF'); w.levels = w.render_levels = 1; w.subdivision_type = 'SIMPLE'; lumps(c, .012, .0035, 4); cut(a, c)
    bites(a, f, (.052, -.004, .010, .024), (-.050, -.020, -.012, .024), (.006, .055, .004, .026), seed=8)
    with detail():
        for x, z, t in ((.0125, .002, 20), (-.012, -.003, -25), (.004, -.006, 8)): ball(.0032, (x, -.0128 if abs(x) < .01 else -.006, z), pip, (.75, .6, 1.5), 12, 8, (0, t, 0))
    done('apple_core', tris=480, tex=208)


# ------------------------------------------------------------------ onion
def anonion(): return scan('yellow_onion', fit=('z', .132), at=(0, 0, .004), sat=1.05, bright=1.12)
def onionflesh():
    def coat(n, c, r, m, k):
        d = n.add(far(n, (1, 1, .92), (0, 0, -.012)), n.mul(n.sub(n.noise(.03, 5.), .5), .004)); w = n.math('PINGPONG', n.math('MULTIPLY', d, 1 / .0072), .5); line = n.step(w, .0, .10); c = n.mix(line, lin('#a9b06a'), c); heart = n.step(d, .006, .020); return n.mix(heart, lin('#d8dc92'), c), n.lerp(line, .5, r), m
    return food('#f7f2dc', '#e9e6c0', .02, .45, .7, .22, coat, bump=.15)


@thing
def onion(): anonion(); done('onion', tris=720, tex=288, uv=None)


@thing
def onion_half():
    f = onionflesh(); a = anonion(); c = lumps(boxy((.2, .1, .2), (0, -.0555, 0), f, (0, 0, -8), r=0, cut=10), .06, .0035, 2); cut(a, c); bites(a, f, (.050, -.012, .024, .021), (.054, -.008, -.008, .019), seed=5, rough=.05); done('onion_half', tris=520, tex=256)


@thing
def onion_end():
    f = onionflesh(); a = anonion(); cut(a, lumps(boxy((.2, .1, .2), (0, -.0555, 0), f, (0, 0, -8), r=0, cut=10), .06, .0035, 2), lumps(boxy((.2, .2, .2), (.092, 0, .02), f, (0, -14, 0), r=0, cut=10), .05, .004, 5)); bites(a, f, (-.010, -.004, .050, .024), seed=6, rough=.05); done('onion_end', tris=480, tex=224)


# ------------------------------------------------------------------ bananas
def bunch(): return scan('bananas', keep='bunch', rot=(48, 0, 0), fit=('z', .205), at=(0, 0, -.007))


@thing
def bananas(): bunch(); done('bananas', tris=700, tex=224)


@thing
def bananas_three(): islands(bunch(), 0, 2, 4); done('bananas_three', tris=520, tex=208)


@thing
def bananas_one(): islands(bunch(), 4); done('bananas_one', tris=360, tex=192)


# ------------------------------------------------------------------ prickly pear
def pear():
    def coat(n, c, r, m, k):
        z = n.add(axis(n, 2), n.mul(n.sub(n.noise(.03, 7.), .5), .035)); c = n.mix(n.step(z, .006, -.040), c, lin('#7f9440')); c = n.mix(n.mul(n.step(z, .040, .060), .5), c, lin('#c4637a')); return n.mix(n.mul(n.step(n.noise(.0022, 9., 2.), .60, .72), .3), c, lin('#e0a0b8')), r, m
    sk = food('#9c2160', '#7a1a56', .022, .42, .68, .5, coat, bump=.25); fuzz = food('#c9a469', rough=.95); th = food('#efe3bd', rough=.6); crown = food('#a9935a', '#75743a', .008, rough=.9)
    a = lathe([(0, -.0595), (.012, -.0590), (.021, -.0545), (.031, -.044), (.0385, -.028), (.0428, -.008), (.0436, .012), (.0418, .030), (.0372, .046), (.0335, .0545), (.0305, .0575), (.0265, .0555), (.0190, .0465), (0, .0440)], (0, 0, 0), sk, 'z', 20, 80); lumps(a, .045, .0022, 3); t = BVHTree.FromObject(a, bpy.context.evaluated_depsgraph_get()); q = R(4); knobs = []; at = []
    for row in range(5):
        for i in range(8 if 0 < row < 4 else 6):
            k = 8 if 0 < row < 4 else 6; an = (i + row % 2 * .5) / k * TAU + .2; p, nn, _, _ = t.ray_cast(Vector((.2 * cos(an), .2 * sin(an), -.041 + row * .0225)), Vector((-cos(an), -sin(an), 0)))
            if p: at.append((p, nn))
    for p, nn in at: v = (nn + Vector(q.normal(size=3)) * .22 + Vector((0, 0, .25))).normalized(); cyl(.0010, .0095, p + v * .0040, th, seg=3, r=0, top=.0001, rot=[math.degrees(e) for e in v.to_track_quat('Z', 'Y').to_euler()])
    with detail():
        lathe([(.0262, .0556), (.0190, .0471), (0, .0446)], (0, 0, 0), crown, 'z', 30, 80); beads([(p, nn, (.0036, .0046, .0014), 0) for p, nn in at], fuzz)
        for p, nn in at:
            for j in range(5): v = (nn + Vector(q.normal(size=3)) * .7).normalized(); tube([p, p + v * .0042], .0003, th, 4, 1, smooth=False)
    return a


def pearflesh():
    def coat(n, c, r, m, k): d = far(n, (1, 1, .74)); s = n.step(n.voronoi(.0085, 2.), .24, .20); inn = n.step(d, .036, .031); c = n.mix(n.step(d, .0405, .0385), lin('#e7a6a0'), c); c = n.mix(n.mul(s, inn), c, lin('#2a1512')); return c, n.lerp(n.mul(s, inn), r, .35), m
    return food('#d01f56', '#ea5078', .012, .4, .65, .24, coat, bump=.5)


@thing
def cactusfruit(): pear(); done('cactusfruit', tris=680, tex=256)


@thing
def cactusfruit_bite():
    f = pearflesh(); a = pear(); bites(a, f, (.012, -.040, .046, .027), (-.018, -.034, .056, .022), (.034, -.014, .054, .023), (.0, -.004, .068, .024), seed=2, rough=.07); done('cactusfruit_bite', tris=620, tex=224)


@thing
def cactusfruit_end():
    f = pearflesh(); a = pear(); c = lumps(boxy((.2, .2, .2), (0, 0, .092), f, (14, -10, 0), r=0, cut=10), .03, .005, 5); cut(a, c); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.collection.all_objects) if o is not a and max((o.matrix_basis @ v.co).z for v in o.data.vertices) > -.026 and not (o['detail'] and len(o.data.vertices) > 300)]; bites(a, f, (.012, -.010, .012, .021), (-.012, .006, .010, .019), seed=9, rough=.07); done('cactusfruit_end', tris=420, tex=192)


# ------------------------------------------------------------------ sausage
def link():
    def coat(n, c, r, m, k):
        bar = n.math('PINGPONG', n.add(n.add(axis(n, 0), n.mul(axis(n, 1), .7)), .2), .024); up = n.new('ShaderNodeMath', operation='ABSOLUTE'); n.put(up.inputs[0], n.up()); char = n.mul(n.step(n.add(bar, n.mul(k['mid'], .004)), .0062, .0036), n.step(up.outputs[0], .55, .85))
        c = n.mix(n.mul(n.step(n.voronoi(.0075, 4.), .30, .18), .32), c, lin('#d98a62')); return n.mix(n.mul(char, .85), c, lin('#2a0f08')), n.lerp(char, r, .7), m
    sk = food('#a23d22', '#7c2414', .03, .4, .7, .30, coat, bump=.3); end = food('#8a4a2c', rough=.6); tw = cloth(color='#d8c8a2', dirt=.1)
    a = tube([(-.150, 0, -.004), (-.138, 0, .000), (-.105, 0, .006), (-.055, 0, .012), (0, 0, .014), (.055, 0, .011), (.100, 0, .004), (.132, 0, -.003), (.144, 0, -.007)], .0345, sk, 20, 6, radii=[.2, .66, .97, 1.01, .98, 1.02, .96, .64, .18]); lumps(a, .03, .0016, 2)
    for s, x, z in ((-1, -.151, -.004), (1, .145, -.007)): tube([(x - s * .004, 0, z), (x, 0, z), (x + s * .010, .002, z), (x + s * .022, -.002, z + .003)], .0062, end, 8, 3, radii=[1.1, .7, 1., 1.7]); torus(.0062, .0026, (x + s * .002, 0, z), tw, 'x', 12, 6)
    return a


def meat():
    def coat(n, c, r, m, k): return n.mix(n.step(n.voronoi(.0065, 2.), .30, .20), c, lin('#f0cfb6')), r, m
    return food('#c2614c', '#a8452f', .009, .45, .65, .4, coat, bump=.8)


def over_x(x):
    for o in list(bpy.context.scene.collection.all_objects):
        if o.type == 'MESH' and min((o.matrix_basis @ v.co).x for v in o.data.vertices) > x: bpy.data.objects.remove(o)


@thing
def sausage(): link(); done('sausage', tris=640, tex=288)


@thing
def sausage_bite(): a = link(); over_x(.1); tail(a, meat(), .045, 3); done('sausage_bite', tris=560, tex=256)


@thing
def sausage_end(): a = link(); over_x(.1); tail(a, meat(), -.0565, 11); done('sausage_end', tris=420, tex=208)


# ------------------------------------------------------------------ loaf
def batard():
    def slash(x, y): u = x - .8 * y + .086; return (u + .043) % .086 - .043
    def coat(n, c, r, m, k):
        u = n.add(n.sub(axis(n, 0), n.mul(axis(n, 1), .8)), .086 + .86); d = n.math('PINGPONG', u, .043); ends = n.step(n.math('ABSOLUTE', axis(n, 0)), .145, .125); top = n.mul(n.mul(n.step(axis(n, 2), .020, .042), ends), n.step(n.add(d, n.mul(n.sub(k['fine'], .5), .006)), .0135, .0095)); c = n.mix(top, c, n.mix(n.step(k['fine'], .35, .65), lin('#e8c184'), lin('#d29a52')))
        fl = n.mul(n.mul(n.step(n.up(), .3, .9), n.step(k['fine'], .48, .62)), n.sub(1., top)); return n.mix(n.mul(fl, .45), c, lin('#efe0c2')), n.lerp(fl, r, .9), m
    a = ball(1, (0, 0, 0), food('#b4692a', '#8a4617', .045, .4, .68, .62, coat, bump=.5), (.174, .083, .083), 112, 70)
    def f(v):
        k = 1 + .10 * (1 - abs(v.x / .174) ** 3) * (abs(v.x) / .174); x, y, z = v.x, v.y * k, v.z * k
        if z < -.048: z = -.048 + (z + .048) * .55
        if z > .02 and abs(x) < .142: u = slash(x, y); w = min(1, (z - .02) / .025) * min(1, (.142 - abs(x)) / .02); z += w * (-.0065 * math.exp(-(u / .009) ** 2) + .0034 * math.exp(-((u - .017) / .007) ** 2))
        return Vector((x, y, z))
    warp(a, f); return lumps(a, .06, .004, 6)


def crumb():
    def coat(n, c, r, m, k): h = n.step(n.add(n.voronoi(.011, 3.), n.mul(k['mid'], .25)), .34, .26); return n.mix(n.mul(h, .75), c, lin('#c79a5c')), r, m
    return food('#f4e3bd', '#ead09c', .02, .45, .7, .9, coat, bump=1.)


@thing
def loaf(): batard(); done('loaf', tris=760, tex=320)


@thing
def loaf_half(): a = batard(); tail(a, crumb(), .050, 4, .080); done('loaf_half', tris=620, tex=256)


@thing
def loaf_end(): a = batard(); tail(a, crumb(), -.060, 12, .080); done('loaf_end', tris=440, tex=224)


# ------------------------------------------------------------------ corn
def corn(upto):
    """kernels up to that height, the bare cob above"""
    ys = [food(c, d, .02, rough=.32, bump=.05) for c, d in (('#eebb34', '#e2a520'), ('#f3cb52', '#e9b32c'), ('#c98420', '#6b3a12'))]; bare = food('#d9bd82', '#b98c4c', .006, .42, .62, .85, lambda n, c, r, m, k: (n.mix(n.step(n.voronoi(.0062, 1.), .38, .22), c, lin('#8d5f2c')), r, m), bump=1.)
    out = lambda z: .0285 - .0045 * max(0, z / .09) - .0135 * max(0, (z - .055) / .04) ** 2; q = R(5); pr = [(0, -.088), (.012, -.088)]
    for i in range(15): z = -.075 + i * .0119; pr.append(((out(z) - (0 if z <= upto else .0068)) * min(1, .72 + i * .14), z))
    lathe(pr + [(0, .0945)], (0, 0, 0), bare if upto < .08 else ys[0], 'z', 22, 80); l = ([], [], [])
    for i in range(14):
        for j in range(26):
            a = i / 14 * TAU; z = -.052 + j * .0057 + (i % 2) * .0028 + q.rand() * .0008; r = out(z) - .0006; h = abs(math.sin(i * 12.9 + j * 78.2) * 43758.5) % 1
            if z > upto + .006 * math.sin(i * 1.9) - (.012 if q.rand() < .12 and upto < .08 else 0) or z > .090: continue
            l[2 if h > .93 else h > .55].append(((r * cos(a), r * sin(a), z), (cos(a), sin(a), .15 + max(0, z - .06) * 14), (r * TAU / 14 * .56, .0033, .0032), 0))
    with detail(): [beads(x, y, 8, 6) for x, y in zip(l, ys) if x]
    lf = food('#a9b566', '#8a9c49', .01, .4, .7, .75, lambda n, c, r, m, k: (n.mix(n.mul(n.step(n.noise(.004, 2., stretch=(1, 1, .06)), .45, .65), .5), c, lin('#d9d49c')), r, m), bump=.4)
    for i, (a, ln, fl) in enumerate(((.3, .085, .012), (1.35, .070, .020), (2.5, .090, .010), (3.6, .075, .022), (4.6, .088, .013), (5.55, .066, .026))):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=5, y_segments=8, size=.5)
        for v in bm.verts: u, t = v.co.x, v.co.y + .5; w = .040 * (sin(PI * min(1, t * .8 + .18)) ** .7) * (1 - max(0, t - .7) * 2.6) + .001; r = .015 + .0165 * min(1, t * 3.2) + fl * t ** 3 + .0012 * (i % 2); an = a + u * w / .030; v.co = Vector((r * cos(an), r * sin(an), -.092 + ln * t + .004 * abs(u)))
        solid(_obj_(bm, lf, 'z'), .0011, 0)
    cyl(.0095, .040, (0, 0, -.105), lf, seg=12, r=.001, top=.013)


@thing
def corncob(): corn(1); done('corncob', tris=700, tex=272, cage=.004, ao_dist=.03)


@thing
def corncob_half(): corn(.026); done('corncob_half', tris=660, tex=224, cage=.004, ao_dist=.03)


@thing
def corncob_core(): corn(-.034); done('corncob_core', tris=560, tex=208, cage=.004, ao_dist=.03)


# ------------------------------------------------------------------ simit
def aring(keep=1.):
    dough = food('#a8602a', '#7c3d16', .03, .4, .7, .42, bump=.3); cr = food('#f3dfb4', '#dfbf85', .008, rough=.9, bump=.9); N_ = 96; q = R(1); C = []; rs = .0170; off = .0125
    for s in (0, PI): C.append([((.075 + off * cos(8 * i / N_ * TAU / 2 + s)) * cos(i / N_ * TAU), (.075 + off * cos(8 * i / N_ * TAU / 2 + s)) * sin(i / N_ * TAU), off * sin(8 * i / N_ * TAU / 2 + s)) for i in range(N_)])
    l = [lumps(tube(c, rs, dough, 12, 1, True, smooth=False), .03, .0012, 3) for c in C]; b = []
    while len(b) < (1300 if keep == 1 else 900 if keep > .5 else 420):
        s, i = q.randint(2), q.randint(N_); p = Vector(C[s][i]); t = (Vector(C[s][(i + 1) % N_]) - p).normalized(); v = Vector(q.normal(size=3)); v = (v - t * v.dot(t)).normalized(); w = p + v * rs
        if (w - Vector(C[1 - s][i])).length < rs * 1.02 or v.z < -.55 or keep < 1 and not -keep * TAU + .06 < math.atan2(w.y, w.x) - (TAU if w.y > 0 else 0) < -.06: continue
        b.append((w, v, (.0013, .0024, .0008), q.rand() * 6))
    with detail(): beads(b[::3] + b[1::3], food('#f0d9a4', rough=.55), 7, 5); beads(b[2::3], food('#cf9a52', rough=.55), 7, 5)
    if keep < 1:
        for o in l: cut(o, wedge(0, (1 - keep) * TAU, .2, .1, cr, cuts=3, bump=.006, seed=2))


@thing
def simit(): aring(); done('simit', tris=700, tex=240)


@thing
def simit_part(): aring(.68); done('simit_part', tris=560, tex=240)


@thing
def simit_end(): aring(.30); done('simit_end', tris=360, tex=192)


# ------------------------------------------------------------------ egg in its cup
def egg(open_=False):
    cup = china(color='#3a78b4', dirt=0, wear=0, coat=lambda n, c, r, m, k: (n.mix(n.mul(n.step(axis(n, 2), -.0035, -.0030), n.step(axis(n, 2), .0035, .0030)), c, lin('#efe6d0')), r, m)); sh = food('#e3bd93', '#d9ab7c', .03, .4, .7, .55, lambda n, c, r, m, k: (n.mix(n.mul(n.step(n.noise(.0026, 5., 2.), .66, .72), .5), c, lin('#a8713f')), r, m), bump=.1)
    lathe([(0, -.050), (.0262, -.050), (.0278, -.0475), (.0255, -.0440), (.0140, -.0375), (.0100, -.0290), (.0135, -.0215), (.0265, -.0125), (.0335, -.0010), (.0360, .0105), (.0354, .0125), (.0338, .0118), (.030, .0), (0, -.010)], (0, 0, 0), cup, 'z', 30, 60)
    a = ball(1, (0, 0, .0215), sh, (.0338, .0338, .0440), 40, 30); warp(a, lambda v: Vector((v.x * (1 - 1.9 * (v.z - .0215)), v.y * (1 - 1.9 * (v.z - .0215)), v.z)))
    if open_:
        w = food('#fbf5e6', '#f3ead2', .01, rough=.28, bump=.1); y = food('#ef9a1c', '#f7b93a', .008, .45, .7, .16, bump=.15); q = R(2); c = lumps(cyl(.05, .06, (0, 0, .066), w, seg=48, r=0), .012, .0022, 3); cut(a, c)
        cut(a, ball(1, (.001, -.001, .0395), w, (.0205, .0205, .0085), 28, 16)); ball(1, (.001, -.001, .0318), y, (.0188, .0188, .0062), 28, 14)
        with detail(): torus(.0300, .0010, (0, 0, .0357), sh, seg=40, n=6)


@thing
def boiledegg(): egg(); done('boiledegg', tris=620, tex=256)


@thing
def boiledegg_open(): egg(True); done('boiledegg_open', tris=760, tex=256)


# ------------------------------------------------------------------ crisps
def bag(open_=False):
    def coat(n, c, r, m, k):
        z = axis(n, 2); wave = n.mul(n.math('SINE', n.mul(axis(n, 0), 42.)), .007); c = n.mix(n.step(n.add(z, wave), -.0745, -.0755), c, lin('#efb02c')); c = n.mix(n.step(n.add(z, wave), -.0855, -.0865), c, lin('#8f2418')); foil = n.math('MAXIMUM', n.step(z, .1225, .1230), n.step(z, -.1225, -.1230)); return n.mix(foil, c, lin('#c9c4b8')), n.lerp(foil, r, .32), n.lerp(foil, .12, .8)
    sk = food('#cf3d25', '#c03520', .06, rough=.36, coat=coat, bump=.12, soft=0); inn = food('#c4c1b8', rough=.38, metal=.7, bump=.2); H_ = .098 if open_ else .14; nr, nc = 46, 64; bm = bmesh.new(); rows = []
    for j in range(nr + 1):
        z = -.14 + (H_ + .14) * j / nr; e = max(0, 1 - (abs(z) / .1225) ** 2.4) ** .60; e = max(e, .036); wd = .115 - .011 * e; row = []
        if open_ and z > .02: e = max(e, .36)
        for i in range(nc):
            a = i / nc * TAU; cx, sx = cos(a), sin(a); x = wd * math.copysign(abs(cx) ** .62, cx); y = .0300 * e * math.copysign(abs(sx) ** .85, sx); g = max(0, (abs(z) - .035) / .088); fold = .0050 * g * math.sin(x * 95 + math.copysign(1.3, z) + 2 * math.sin(x * 31)) * abs(sx) * (e > .05); zz = z + (.007 * math.sin(i * 1.7) * math.sin(i * .6) if open_ and j == nr else 0); row.append(bm.verts.new((x, y + math.copysign(fold, y), zz)))
        rows.append(row)
    for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % nc], q[(i + 1) % nc], q[i])) for i in range(nc)]
    bm.faces.new(rows[0][::-1])
    if not open_: bm.faces.new(rows[-1])
    a = _obj_(bm, sk, 'z'); apply(a); ref = copy(a); apply(ref)
    if open_:
        solid(a, .0012); a.data.materials.append(inn); a.modifiers[-1].material_offset = 1; ch = food('#ecc053', '#d89b32', .012, .45, .7, .6, bump=.5); q = R(7)
        for x, z, r1, r2 in ((-.058, .098, 70, 20), (-.022, .108, 98, -25), (.016, .101, 80, 40), (.052, .106, 100, 10), (.034, .092, 60, -30), (-.040, .088, 110, 60)):
            o = cyl(.026, .0022, (0, 0, 0), ch, seg=18, r=0); o = warp(subsurf(o, 1), lambda v: Vector((v.x * 1.15, v.y, v.z + 9 * v.x ** 2 - 6 * v.y ** 2))); o.location = (x, q.uniform(-.004, .004), z); o.rotation_euler = (math.radians(r1), math.radians(r2 / 3), math.radians(r2))
    with detail():
        cr = food('#fbeecb', rough=.4); ye = food('#f1b834', rough=.4); go = food('#e9bb52', '#cf8d2c', .010, rough=.5); dk = food('#7d1c12', rough=.4)
        for dx, dz, m, d in ((.0028, -.0028, dk, -.0302), (0, 0, ye, -.0310)): onto(text('AIR', .078, (dx, d, .034 + dz), m, bold=.0022), ref, -.031)
        for x, z, an in ((-.036, -.038, 14), (.004, -.030, -10), (.042, -.040, 22)): ht = BVHTree.FromObject(ref, bpy.context.evaluated_depsgraph_get()).ray_cast(Vector((x, -.2, z + .008)), Vector((0, 1, 0))); beads([(ht[0], ht[1], (.0255, .0165, .0022), math.radians(an))], go, 28, 8)
        onto(text('+ 4 CRISPS', .0175, (0, -.0312, -.0620), cr, bold=.0004), ref, -.031); onto(text('NET 9 g', .008, (.066, -.0312, .082 if not open_ else .068), cr), ref, -.031)
        for k in ((-1, 1), (-1,))[open_]: [boxy((.226, .0050, .0011), (0, 0, k * (.1245 + i * .0032)), food('#8f8b80', rough=.4, metal=.6), r=0) for i in range(5)]
    bpy.data.objects.remove(ref)


@thing
def crisps(): bag(); done('crisps', tris=640, tex=320, ao_dist=.03)


@thing
def crisps_open(): bag(True); done('crisps_open', tris=760, tex=288, ao_dist=.03)


# ------------------------------------------------------------------ chocolate
def slabs(x1=None):
    ch = food('#4a2514', '#3b1b0d', .03, rough=.32, bump=.08); ins = food('#5e3420', '#3f1d10', .004, rough=.75, bump=.8); foil = food('#cfcbc0', '#b0aca2', .01, rough=.28, metal=.85, bump=.3); pu = food('#5a2f63', '#512a59', .05, rough=.42, bump=.08, blotch=.06); gold = food('#e0ad48', rough=.35, metal=.4); a = boxy((.198, .076, .0085), (0, 0, -.0027), ch, r=.0012)
    for i in range(8):
        for s in (-1, 1): boxy((.0236, .0365, .0072), (-.0867 + i * .02475, s * .0188, .0047), ch, r=.0011, taper=.84)
    if x1 is not None:
        l = [o for o in bpy.context.scene.collection.all_objects]
        for o in l:
            apply(o); X = [v.co.x for v in o.data.vertices]
            if min(X) > x1 + .012: bpy.data.objects.remove(o)
            elif max(X) > x1 - .012: cut(o, boxy((.4, .3, .1), (x1 + .2 + .012, 0, 0), ins, r=0)); bites(o, ins, (x1 + .012, -.024, 0, .0185), (x1 + .015, .006, 0, .0195), (x1 + .013, .032, 0, .017), (x1 + .030, -.01, 0, .022), (x1 + .030, .024, 0, .022), seed=4, rough=.04)
    q = R(3); pts = [(-.104, -.0405), (-.004, -.0405)] + [(-.004 + .011 + q.uniform(-.006, .006), -.0405 + .081 * i / 14) for i in range(1, 14)] + [(-.004, .0405), (-.104, .0405)]; f = slab(pts, .0176, (0, 0, .0002), foil, 'z', .0012); boxy((.0985, .0835, .0186), (-.0555, 0, .0002), pu, r=.0022)
    with detail():
        for y, h in ((-.034, .0022), (.034, .0022)): boxy((.0985, h, .0006), (-.0555, y, .0096), gold, r=0)
        text('CHOCO', .0265, (-.0555, .0085, .0096), gold, 'z', .0003, bold=.0009); text('SLAB', .0165, (-.0555, -.0125, .0096), food('#f0e2c8', rough=.4), 'z', .0003, bold=.0003); text('2% choco', .0072, (-.0555, -.0265, .0096), gold, 'z', .0003)
        for y in (-.012, .012): boxy((.0985, .0006, .0006), (-.0555, y, -.0092), food('#3c1d43', rough=.4), r=0)


@thing
def chocobar(): slabs(); done('chocobar', tris=760, tex=320, ao_dist=.02)


@thing
def chocobar_bite(): slabs(.040); done('chocobar_bite', tris=640, tex=256, ao_dist=.02)


@thing
def chocobar_end(): slabs(.012); done('chocobar_end', tris=480, tex=256, ao_dist=.02)


# ------------------------------------------------------------------ birthday cake. What is left of round things runs from an angle on; the cuts are where the old drawing had them
def cake(keep=1.):
    sp = food('#b97a40', '#935a2a', .010, .4, .65, .85, lambda n, c, r, m, k: (n.mix(n.mul(n.step(n.voronoi(.0060, 1.), .26, .16), .55), c, lin('#5f3516')), r, m), bump=1.); cr = food('#f7ead8', '#efd9c0', .02, rough=.5, bump=.25); ic = food('#ea93aa', '#e27f9b', .04, rough=.34, bump=.06); wh = food('#fbf1e8', '#f3e0da', .02, rough=.45, bump=.05); chy = food('#b5162a', '#7d0c1c', .02, rough=.12, bump=0)
    plate = china(color='#e9e4d6', dirt=0, wear=0, coat=lambda n, c, r, m, k: (n.mix(n.mul(n.step(far(n, (1, 1, 0)), .1255, .1262), n.step(far(n, (1, 1, 0)), .1335, .1328)), c, lin('#a8432f')), r, m)); Q = -PI / 2; e = keep * TAU; q = R(2)
    lathe([(0, -.0600), (.080, -.0600), (.083, -.0575), (.112, -.0545), (.138, -.0485), (.1395, -.0468), (.137, -.0460), (.110, -.0510), (.080, -.0525), (0, -.0525)], (0, 0, 0), plate, 'z', 40, 60)
    l = [lumps(lathe([(0, z0), (.1050, z0), (.1085, z0 + .004), (.1090, (z0 + z1) / 2), (.1075, z1), (0, z1)], (0, 0, 0), sp, 'z', 30), .03, .0022, 2 + i) for i, (z0, z1) in enumerate(((-.0535, .0020), (.0100, .0640)))]
    l.append(lumps(lathe([(0, .0), (.106, .0), (.1105, .0030), (.1115, .0060), (.1105, .0095), (.106, .012), (0, .012)], (0, 0, 0), cr, 'z', 30, 60), .02, .0028, 5)); D = [(i * TAU / 12 + q.uniform(-.09, .09), q.uniform(.012, .034)) for i in range(12)]
    top = lathe([(0, .0520), (.1050, .0540), (.1125, .0630), (.1140, .0690), (.1120, .0755), (.1060, .0790), (.09, .0800), (0, .0795)], (0, 0, 0), ic, 'z', 30, 60); l.append(top)
    for a, h in D:
        o = tube([(.1085 * cos(a), .1085 * sin(a), .070), (.1110 * cos(a), .1110 * sin(a), .063), (.1105 * cos(a), .1105 * sin(a), .062 - h * .6), (.1100 * cos(a), .1100 * sin(a), .062 - h)], .0052, ic, 6, 1, radii=[1.3, 1.25, .85, 1.1])
        if keep < 1 and not .05 < (a - Q) % TAU < e - .05: bpy.data.objects.remove(o)
    if keep < 1: [cut(o, wedge(Q + e, Q + TAU, .3, .4, None)) for o in l]
    star = [(.0130, 0), (.0150, .0035), (.0115, .0085), (.0050, .0130), (0, .0150)]
    for i in range(8):
        a = Q + (i + .5) / 8 * TAU
        if keep < 1 and not .1 < (a - Q) % TAU < e - .1: continue
        o = lathe(star, (0, 0, 0), wh, 'z', 10, 80); warp(o, lambda v: Vector((v.x * (1 + .12 * cos(5 * math.atan2(v.y, v.x))), v.y * (1 + .12 * cos(5 * math.atan2(v.y, v.x))), v.z))); o.location = (.091 * cos(a), .091 * sin(a), .0790)
        if i % 2: ball(.0085, (.091 * cos(a), .091 * sin(a), .0945), chy, seg=8, rings=6)
    cyl(.0042, .050, (.02, -.02, .104), food('#6db3d6', rough=.4, bump=0, coat=lambda n, c, r, m, k: (n.mix(n.step(n.math('SINE', n.add(n.mul(axis(n, 2), 480.), n.mul(axis(n, 0), 420.))), .2, .35), c, lin('#f6f1e4')), r, m)), seg=10, r=.0006); cyl(.0008, .008, (.02, -.02, .131), food('#2a1d14', rough=.9), seg=5, r=0)
    with detail():
        if keep == 1: text('HAPPY', .036, (-.012, .034, .0798), chy, 'z', .0012, bold=.0016); text('DAY', .036, (-.020, -.046, .0798), chy, 'z', .0012, bold=.0016)
        beads([((r * cos(a), r * sin(a), .0798), (0, 0, 1), (.0009, .0032, .0009), a * 7) for a, r in zip(q.uniform(Q + .1, Q + e - .1, int(70 * keep)), .078 * np.sqrt(q.uniform(.05, 1, 70)))], food('#f5c542', '#4f9fc9', .012, .49, .51, rough=.4), 6, 4)


@thing
def birthdaycake(): cake(); done('birthdaycake', tris=1080, tex=232)


@thing
def birthdaycake_cut(): cake(7 / 12); done('birthdaycake_cut', tris=1000, tex=256)


@thing
def birthdaycake_slice(): cake(3 / 12); done('birthdaycake_slice', tris=620, tex=256)


# ------------------------------------------------------------------ jelly
def pudding(stage=0):
    def coat(n, c, r, m, k): z = axis(n, 2); c = n.mix(n.step(z, .050, -.030), lin('#7fd65f'), c); edge = n.step(n.ao(.02, True), .95, .55); c = n.mix(n.mul(edge, .55), c, lin('#a8f07c')); return n.mix(n.mul(n.step(n.noise(.0035, 2., 1.), .70, .74), .5), c, lin('#c9f7a8')), r, m
    g = food('#1f9a3e', '#189046', .04, rough=.07, coat=coat, bump=0); p = china(color='#e6ebea', dirt=0, wear=0, coat=lambda n, c, r, m, k: (n.mix(n.mul(n.step(far(n, (1, 1, 0)), .1015, .1020), n.step(far(n, (1, 1, 0)), .1060, .1055)), c, lin('#3b6f9c')), r, m))
    lathe([(0, -.0610), (.066, -.0610), (.069, -.0590), (.092, -.0560), (.1085, -.0500), (.1095, -.0485), (.1080, -.0478), (.090, -.0525), (.068, -.0545), (0, -.0545)], (0, 0, 0), p, 'z', 36, 60)
    a = lathe([(0, -.0555), (.078, -.0555), (.0835, -.0520), (.0845, -.0450), (.0815, -.0300), (.0755, -.0100), (.0735, -.0030), (.0650, .0020), (.0625, .0100), (.0595, .0300), (.0560, .0430), (.0490, .0510), (.0380, .0540), (.0280, .0525), (.0200, .0470), (.0120, .0445), (0, .0440)], (0, 0, 0), g, 'z', 120, 80)
    def f(v): a = math.atan2(v.y, v.x); r = math.hypot(v.x, v.y); lobe = abs(cos(a * (5 if v.z > -.0005 else 7))) ** .6; k = 1 - (.17 if v.z > -.0005 else .10) * (1 - lobe) * min(1, max(0, r - .02) / .03); return Vector((v.x * k + .02 * (v.z + .055) ** 1 * .35, v.y * k, v.z))
    warp(a, f)
    if stage: bites(a, g, (.040, -.040, .042, .036), (.010, -.056, .032, .030), (.062, -.004, .030, .032), seed=3, rough=.05)
    if stage > 1: cut(a, lumps(boxy((.3, .3, .1), (0, 0, .064), g, r=0, cut=10), .03, .006, 2)); bites(a, g, (-.034, -.026, .052, .038), (.012, .024, .058, .040), (-.040, .032, .046, .036), (.066, -.046, .004, .030), (.052, .040, .034, .034), seed=5, rough=.05)


@thing
def jelly(): pudding(); done('jelly', tris=860, tex=256, cage=.005)


@thing
def jelly_half(): pudding(1); done('jelly_half', tris=780, tex=240, cage=.005)


@thing
def jelly_end(): pudding(2); done('jelly_end', tris=600, tex=224, cage=.005)


# ------------------------------------------------------------------ deep frozen fish, head up, back to -z, held at the tail
def fish(stage=0):
    def coat(n, c, r, m, k):
        y = n.add(axis(n, 1), n.mul(n.sub(k['mid'], .5), .03)); c = n.mix(n.step(y, .004, .034), c, lin('#3d5c68')); c = n.mix(n.step(y, -.018, -.046), c, lin('#dfe4dd')); v = n.voronoi(.0078, 1.); sc = n.mul(n.step(v, .30, .62), n.step(axis(n, 2), .445, .425)); c = n.mix(n.mul(sc, .34), c, lin('#33505b')); c = n.mix(n.mul(n.step(n.noise(.016, 8.), .60, .66), n.mul(n.step(y, -.012, .012), .55)), c, lin('#22363f'))
        fr = n.clamp(n.add(n.step(n.add(k['big'], n.mul(k['fine'], .5)), .80, 1.0), n.mul(n.step(k['fine'], .56, .66), .45))); return n.mix(n.mul(fr, .75), c, lin('#e9f3f6')), n.lerp(fr, n.add(.22, n.mul(sc, .12)), .85), m
    sk = food('#9fb3b6', '#8ba2a8', .03, rough=.26, coat=coat, bump=.45); fin = food('#5f7b84', '#4b666f', .02, rough=.5, coat=lambda n, c, r, m, k: (n.mix(n.mul(n.step(k['fine'], .5, .64), .75), n.mix(n.mul(n.step(n.noise(.0045, 3., 1., .5, (1, 1, .12)), .48, .6), .5), c, lin('#2c434c')), lin('#e9f3f6')), .6, m), bump=.5); fl = food('#e59a86', '#d67a6a', .012, .4, .65, .4, lambda n, c, r, m, k: (n.mix(n.mul(n.step(n.math('PINGPONG', n.add(axis(n, 2), n.mul(k['mid'], .012)), .0050), .0012, .0004), .6), n.mix(n.mul(n.step(k['fine'], .54, .66), .5), c, lin('#f6f4f2')), lin('#fae3d8')), r, m), bump=.5)
    T_ = [(.030, .009, .021, -.021), (.060, .0115, .017, -.017), (.095, .0145, .019, -.020), (.140, .0215, .030, -.034), (.200, .0300, .044, -.052), (.270, .0370, .055, -.065), (.340, .0400, .057, -.069), (.400, .0385, .052, -.064), (.440, .0355, .045, -.055), (.475, .0300, .036, -.044), (.505, .0225, .025, -.031), (.526, .0145, .014, -.019), (.538, .0070, .005, -.009)]
    pr = lambda z: [float(np.interp(z, [t[0] for t in T_], [t[i] for t in T_])) for i in (1, 2, 3)]; bm = bmesh.new(); rows = []
    for j in range(57):
        z = .030 + .508 * j / 56; w = [pr(z + d) for d in (-.012, 0, .012)]; w = [sum(x) / 3 for x in zip(*w)] if 2 < j < 54 else pr(z); rows.append([bm.verts.new((w[0] * math.copysign(abs(cos(a)) ** .9, cos(a)), (w[1] if sin(a) > 0 else -w[2]) * sin(a), z)) for a in (i / 32 * TAU for i in range(32))])
    for p, q in zip(rows, rows[1:]): [bm.faces.new((p[i], p[(i + 1) % 32], q[(i + 1) % 32], q[i])) for i in range(32)]
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); a = _obj_(bm, sk, 'z'); dk = food('#4a1f1c', '#2a0f0e', .01, rough=.5)
    cut(a, slab([(-.004, .560), (-.0095, .528), (-.0205, .500), (-.034, .486), (-.0265, .497), (-.0155, .526), (-.0125, .560)], .09, (0, 0, 0), dk, 'x', 0))
    if stage == 1: bites(a, fl, (.020, -.066, .335, .034), (.012, -.070, .290, .036), (.026, -.050, .250, .030), (-.012, -.072, .310, .032), seed=4, rough=.08)
    if stage == 2:
        cut(a, lumps(boxy((.2, .2, .268), (0, 0, .286), fl, r=0, cut=8), .03, .007, 3)); bo = food('#ece0c4', '#d8c59d', .01, rough=.6, bump=.5); tube([(0, .006, .13), (0, .008, .21), (0, .010, .30), (0, .006, .44)], .0058, bo, 8, 4)
        for i in range(10):
            z = .165 + i * .0265; w, u, d = pr(z); cyl(.0078, .0060, (0, .009, z), bo, seg=8, r=0); tube([(0, .010, z), (0, u * .55, z - .010), (0, u * .95, z - .018)], .0021, bo, 4, 1)
            for s in (-1, 1): tube([(0, .006, z), (s * w * .80, -.010, z - .006), (s * w * .72, d * .62, z - .014), (s * w * .30, d * .93, z - .018)], .0020, bo, 4, 2)
    F_ = [([(.012, .075), (.030, .040), (.062, -.018), (.088, -.058), (.060, -.052), (.030, -.036), (.0, -.026), (-.026, -.038), (-.054, -.054), (-.066, -.058), (-.050, -.018), (-.028, .040), (-.012, .075)], .0055, 0), ([(-.034, .155), (-.048, .205), (-.074, .182), (-.082, .160), (-.066, .152), (-.040, .143)], .005, 1), ([(.044, .390), (.078, .402), (.092, .378), (.108, .368), (.106, .345), (.112, .325), (.100, .305), (.098, .282), (.080, .262), (.068, .238), (.046, .225)], .005, 1), ([(.026, .190), (.050, .186), (.058, .165), (.048, .150), (.024, .140)], .005, 1)]
    for pts, t, body in F_:
        if stage == 2 and body: continue
        slab(pts, t, (0, 0, 0), fin, 'x', .0012, 2)
    for s in (-1, 1):
        if stage < 2: slab([(-.012, .418), (.006, .414), (.010, .360), (.000, .335), (-.014, .345), (-.020, .385)], .0045, (s * .0405, -.012, 0), fin, 'x', .0012, 2, rot=(90, 0, 90 + s * 7))
        ball(.0115, (s * .0265, .008, .474), food('#dfe6e2', '#c3cfcc', .008, rough=.12, bump=0, coat=lambda n, c, r, m, k, s=s: (n.mix(n.step(far(n, (0, 1, 1), (0, .008, .475)), .0060, .0050), c, lin('#1c2226')), r, m)), (.62, 1, 1), 14, 10)
    wr = cloth(color='#c9b78f', dirt=.25); tw = cloth(color='#8a6a42', dirt=.2); lumps(lathe([(.0150, .022), (.0190, .024), (.0200, .040), (.0196, .062), (.0202, .084), (.0212, .100), (.0190, .102), (.0140, .101)], (0, 0, 0), wr, 'z', 24, 60), .02, .0014, 3)      # a rag round the tail, or the hand freezes to it
    for z in (.034, .0365, .090, .0925): torus(.0205, .0016, (0, 0, z), tw, seg=16, n=6, rot=(4, 3, 0))
    with detail():
        for s in (-1, 1): onto(tube([(s * .036, .032, .452), (s * .036, .024, .432), (s * .036, .000, .420), (s * .036, -.026, .426), (s * .036, -.042, .444)], .0014, dk, 6, 4), a, s * .036, 0, (-s, 0, 0)) if stage < 3 else None


@thing
def stiffish(): fish(); done('stiffish', tris=1000, tex=304, ao_dist=.03)


@thing
def stiffish_bite(): fish(1); done('stiffish_bite', tris=950, tex=272, ao_dist=.03)


@thing
def stiffish_bones(): fish(2); done('stiffish_bones', tris=1000, tex=240, ao_dist=.03)


# ------------------------------------------------------------------ cheese
def gouda(keep=1.):
    d = lambda n: far(n, (0, 1, 1)); side = lambda n, c, r, m, k: (n.mix(n.step(n.add(d(n), n.mul(n.sub(k['mid'], .5), .006)), .2400, .2425), n.mix(n.mul(n.step(k['fine'], .52, .7), .35), lin('#f0c65a'), lin('#d79f38')), c), n.lerp(n.step(d(n), .240, .2425), .6, r), m)
    wax = food('#d9691f', '#c65514', .06, rough=.30, coat=side, bump=.15); fl = food('#f4cf68', '#eabd4c', .05, rough=.5, bump=.12); ho = food('#dca63a', '#c98f2a', .02, rough=.4, bump=.1); q = R(11)
    a = lathe([(0, -.0735), (.2360, -.0745), (.2430, -.0760), (.2550, -.0720), (.2650, -.0560), (.2690, -.0300), (.2700, 0), (.2690, .0300), (.2650, .0560), (.2550, .0720), (.2430, .0760), (.2360, .0745), (0, .0735)], (0, 0, 0), wax, 'x', 80, 50); lumps(a, .12, .0022, 4); e = keep * TAU
    if keep < 1: cut(a, wedge(PI - TAU, PI - e, .5, .4, fl, 'x', 2, .002, 3))
    b = []; got = []
    for s in (-1, 1):
        n = 0
        while n < 11:
            t, r, h = q.uniform(.16, max(.3, e - .16)), .225 * math.sqrt(q.uniform(.04, 1)), q.uniform(.011, .024)
            if r * min(1, sin(min(PI / 2, t)), sin(min(PI / 2, e - t))) < h + .012 and keep < 1 or any(S_ == s and math.hypot(r * cos(t) - R_ * cos(T_), r * sin(t) - R_ * sin(T_)) < h + H_ + .012 for S_, T_, R_, H_ in got): n += .2; continue
            n += 1; got.append((s, t, r, h)); b.append(ball(h, (s * (.0735 + h * .45), -r * cos(t), r * sin(t)), ho, (.95, 1, 1), 18, 11))
    if keep < 1:
        for t in (0, e):
            for x, r, h in ((-.040, .06, .012), (.030, .085, .018), (-.020, .125, .021), (.040, .150, .012), (.018, .195, .020), (-.045, .185, .013), (-.035, .232, .010)): x = x if t else -x; b.append(ball(h, (x, -r * cos(t), r * sin(t)), ho, (1, 1, 1), 18, 11))
    cut(a, *b)


@thing
def cheesewheel(): gouda(); done('cheesewheel', tris=1500, tex=384, ao_dist=.04)


@thing
def cheesewheel_cut(): gouda(.65); done('cheesewheel_cut', tris=1400, tex=352, ao_dist=.04)


@thing
def cheesewheel_slice(): gouda(.24); done('cheesewheel_slice', tris=800, tex=256, ao_dist=.04)


# ------------------------------------------------------------------ watermelon, lies along x
def melon(keep=1.):
    def coat(n, c, r, m, k):
        a = n.math('ARCTAN2', axis(n, 2), axis(n, 1)); w = n.add(n.mul(n.sub(n.noise(.045, 3., 4., .65), .5), .55), n.mul(n.sub(n.noise(.016, 9., 3.), .5), .32)); s = n.math('SINE', n.mul(n.add(a, w), 10.)); c = n.mix(n.step(s, -.05, .30), c, n.mix(k['mid'], lin('#123a1a'), lin('#1f5726'))); return n.mix(n.mul(n.step(n.noise(.006, 5., 3.), .58, .7), .3), c, lin('#a8c46a')), r, m
    def red(n, c, r, m, k): d = n.add(far(n, (1 / 1.12, 1, 1)), n.mul(n.sub(k['mid'], .5), .006)); c = n.mix(n.step(d, .165, .180), c, lin('#f08a78')); c = n.mix(n.step(d, .178, .184), c, lin('#eef0c4')); return n.mix(n.step(d, .1925, .1965), c, lin('#4f8a3c')), n.lerp(n.step(d, .17, .18), r, .5), m
    sk = food('#7fa650', '#6b9443', .05, rough=.30, coat=coat, bump=.06); fl = food('#dc2c33', '#c91c2a', .025, .4, .65, .20, red, bump=.5); e = keep * TAU; q = R(6)
    a = ball(1, (0, 0, 0), sk, (.224, .2, .2), 64, 40); lumps(a, .16, .005, 2); tube([(.216, 0, 0), (.232, .001, .002), (.244, .007, .008), (.252, .016, .010)], .0055, food('#8a7a42', '#5e6a30', .01, rough=.9), 8, 3, radii=[1.7, 1., .9, 1.2])
    if keep == 1: return
    cut(a, wedge(-PI / 2, 1.5 * PI - e, .5, .8, fl, 'x', 3, .004, 5)); t = BVHTree.FromObject(a, bpy.context.evaluated_depsgraph_get()); l = []
    for an in (-PI / 2, -PI / 2 - e):
        for i in range(34):
            r, u = q.uniform(.085, .150), (i + q.uniform(-.3, .3)) / 34 * PI - PI / 2; p, n, _, _ = t.find_nearest(Vector((sin(u) * r * 1.12, cos(u) * r * cos(an), cos(u) * r * sin(an))))
            if p: l.append((p, n, (.0036, .0062, .0016), q.rand() * 6))
    with detail(): beads(l, food('#1d120c', rough=.25, bump=0), 8, 6)


@thing
def watermelon(): melon(); done('watermelon', tris=900, tex=400)


@thing
def watermelon_cut(): melon(.58); done('watermelon_cut', tris=900, tex=352)


@thing
def watermelon_slice(): melon(.25); done('watermelon_slice', tris=560, tex=256)


# ------------------------------------------------------------------ pizza, the good side looks to +x
def pie(keep=1.):
    d = lambda n: far(n, (0, 1, 1))
    def coat(n, c, r, m, k):
        e = n.add(d(n), n.mul(n.sub(n.noise(.05, 4.), .5), .022)); up = n.new('ShaderNodeSeparateXYZ'); n.put(up.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Normal']); face = n.step(up.outputs[0], .1, .4); inn = n.mul(n.step(e, .218, .212), face)
        ch = n.mix(n.step(n.noise(.05, 6.), .42, .60), lin('#f0c25c'), lin('#f7dd96')); ch = n.mix(n.step(n.noise(.034, 2.), .60, .70), ch, lin('#c4481f')); ch = n.mix(n.mul(n.step(n.noise(.018, 12.), .62, .70), .75), ch, lin('#9a4a1c')); ch = n.mix(n.step(e, .2020, .2100), ch, lin('#b83a1a'))
        c = n.mix(n.mul(n.step(n.noise(.028, 7.), .60, .72), .8), c, lin('#5a2a10')); return n.mix(inn, c, ch), n.lerp(inn, r, .36), m
    do = food('#cf8f48', '#b3702f', .04, rough=.7, coat=coat, bump=.35); cr = food('#f0dcae', '#dcbc82', .008, rough=.9, coat=lambda n, c, r, m, k: (n.mix(n.step(axis(n, 0), .004, .008), c, n.mix(n.step(d(n), .214, .208), c, lin('#e9a94a'))), r, m), bump=.8); e = keep * TAU; q = R(5)
    a = lathe([(0, -.0165), (.236, -.0165), (.2470, -.0125), (.2540, -.0020), (.2555, .0085), (.2510, .0200), (.2420, .0260), (.2320, .0245), (.2230, .0165), (.2130, .0100), (.19, .0092), (.14, .0095), (.09, .0092), (.045, .0095), (0, .0092)], (0, 0, 0), do, 'x', 96, 60); lumps(a, .055, .0055, 3)
    if keep < 1: cut(a, wedge(PI - TAU, PI - e, .5, .4, cr, 'x', 3, .004, 3))
    t = BVHTree.FromObject(a, bpy.context.evaluated_depsgraph_get()); ok = lambda y, z, m: keep == 1 or (lambda th, r: m < r * sin(min(PI / 2, th)) and m < r * sin(min(PI / 2, e - th)))((math.atan2(z, -y)) % TAU, math.hypot(y, z))
    hit = lambda y, z: t.ray_cast(Vector((.2, y, z)), Vector((-1, 0, 0)))[:2]; sa = food('#a82a1c', '#8c1c14', .008, .45, .7, .32, lambda n, c, r, m, k: (n.mix(n.step(n.voronoi(.0055, 3.), .28, .18), c, lin('#d9836a')), r, m), bump=.5); rim = food('#741810', rough=.4); gr = food('#4f8a34', '#3a6f28', .01, rough=.35); ol = food('#2a2226', '#3d3036', .01, rough=.2); placed = []
    for i in range(16):
        r = .188 * math.sqrt((i + .45) / 16); an = i * 2.4 + .3; y, z = r * cos(an), r * sin(an)
        if not ok(y, z, .030): continue
        p, n = hit(y, z)
        if n is None: continue
        placed.append((y, z)); rot = [math.degrees(v) for v in n.to_track_quat('Z', 'Y').to_euler()]; o = lathe([(0, -.002), (.0262, -.002), (.0278, .0026), (.0268, .0044), (.0245, .0036), (.012, .0022), (0, .0020)], p + n * .0015, sa, seg=16, rot=rot)
        with detail(): torus(.0268, .0012, p + n * .0052, rim, seg=24, n=6, rot=rot)
    with detail():
        for i in range(60):
            r = .20 * math.sqrt(q.rand()); an = q.rand() * TAU; y, z = r * cos(an), r * sin(an)
            if not ok(y, z, .016) or any(math.hypot(y - Y, z - Z) < .034 for Y, Z in placed): continue
            p, n = hit(y, z)
            if n is None: continue
            rot = [math.degrees(v) for v in n.to_track_quat('Z', 'Y').to_euler()]
            if i % 2: torus(.0072, .0028, p, ol, seg=18, n=8, rot=rot)
            else: s = q.rand() * 6; tube([p + Vector((.0006, .013 * cos(s + k * .7), .013 * sin(s + k * .7))) - Vector((0, .010 * cos(s), .010 * sin(s))) for k in range(4)], .0021, gr, 8, 3)


@thing
def pizzawheel(): pie(); done('pizzawheel', tris=1100, tex=352, cage=.005, ao_dist=.03)


@thing
def pizzawheel_cut(): pie(.63); done('pizzawheel_cut', tris=900, tex=320, cage=.005, ao_dist=.03)


@thing
def pizzawheel_slice(): pie(.25); done('pizzawheel_slice', tris=560, tex=256, cage=.005, ao_dist=.03)


run()
