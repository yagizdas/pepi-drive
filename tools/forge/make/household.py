import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
from mathutils import noise as nz
# Household junk and what lies by the road. The game's axes: label side +z (Blender -y), nozzles and toes to -z (Blender +y)


def loft(rings, mat=None, smooth=40, caps=True, closed=False):
    """a skin over outlines of the same number of points, one after the other"""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0])
    for a, b in list(zip(R, R[1:])) + ([(R[-1], R[0])] if closed else []):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if caps and not closed: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    return _obj_(bm, mat, smooth)


def _obj_(bm, mat, smooth): import forge; return forge._obj(bm, mat, (0, 0, 0), (0, 0, 0), smooth)


def oval(c, rx, ry, n=24, e=2., axis='z', turn=0.):
    """an outline round c, across the axis. e: 2 an ellipse, 4 nearly a box"""
    l = []
    for i in range(n):
        a = i / n * TAU + turn; x, y = [math.copysign(abs(v) ** (2 / e), v) for v in (cos(a), sin(a))]; x *= rx; y *= ry
        l.append(Vector(c) + {'z': Vector((x, y, 0)), 'y': Vector((x, 0, y)), 'x': Vector((0, x, y))}[axis])
    return l


def picture(name, a):
    """numbers (h, w, 3), 0..1 as seen on a screen, top row first -> the path of a png"""
    h, w = a.shape[:2]; f = f'{CACHE}/made/{name}.png'; os.makedirs(os.path.dirname(f), exist_ok=True); b = bpy.data.images.new(name, w, h, alpha=False); b.pixels.foreach_set(np.concatenate([np.clip(a[::-1], 0, 1), np.ones((h, w, 1))], 2).astype(np.float32).ravel()); b.filepath_raw = f; b.file_format = 'PNG'; b.save(); bpy.data.images.remove(b); return f


def place(n, u, v, w, h, at=(0, 0)):
    """where a print lies: u, v: the axes ('x', 'z') it runs along, w x h metres, its middle"""
    s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); c = n.new('ShaderNodeCombineXYZ'); p = {a: s.outputs['xyz'.index(a)] for a in 'xyz'}
    n.put(c.inputs[0], n.add(n.math('DIVIDE', n.sub(p[u], at[0]), w), .5)); n.put(c.inputs[1], n.add(n.math('DIVIDE', n.sub(p[v], at[1]), h), .5)); return c.outputs[0], p


def fbm(h, w, cell, seed=0, oct=5, stretch=1.):
    """clouds as numbers around 0"""
    r = np.random.default_rng(seed); a = np.zeros((h, w)); k = 1.
    for o in range(oct):
        c = max(1.5, cell / 2 ** o); g = r.standard_normal((int(h / c) + 3, int(w / c / stretch) + 3)); y, x = np.arange(h) / c, np.arange(w) / c / stretch; i, j = y.astype(int), x.astype(int); f, q = y - i, x - j; f, q = f * f * (3 - 2 * f), q * q * (3 - 2 * q); f = f[:, None]
        a += k * ((g[i][:, j] * (1 - q) + g[i][:, j + 1] * q) * (1 - f) + (g[i + 1][:, j] * (1 - q) + g[i + 1][:, j + 1] * q) * f); k *= .55
    return a


@thing
def alarmclock():
    a = scan('alarm_clock_01', drop='hand', fit=('z', .186), at=(0, 0, .006), dirt=.3); t = BVHTree.FromPolygons([v.co for v in a.data.vertices], [p.vertices for p in a.data.polygons]); c = -.013      # the scan's glass is black: a dial of our own lies on it
    y = min(h.y for r in (0, .02, .035, .045) for k in range(8) for h in [t.ray_cast(Vector((r * cos(k * PI / 4), -.2, c + r * sin(k * PI / 4))), Vector((0, 1, 0)))[0]] if h) - .0008; print('  glass at', y)
    face = paper(color='#e6d9b8', dirt=.25, wear=0); ink = plastic(color='#1d1916', wear=0, dirt=0, scratch=0); red = paint(color='#b32a1c', wear=0, dirt=0); cyl(.0575, .0016, (0, y, c), face, 'y', 32, 0)
    with detail():
        for i in range(12): b = i * TAU / 12; text('?' if i == 7 else str(i or 12), .0170, (.0425 * sin(b), y - .001, c + .0425 * cos(b)), ink, depth=.0004, bold=.0004, font='C:/Windows/Fonts/georgiab.ttf')
        for i in range(60): b = i * TAU / 60; boxy((.0011 if i % 5 else .0022, .0006, .0028), (.0535 * sin(b), y - .001, c + .0535 * cos(b)), ink, (0, math.degrees(b), 0), 0)
        for b, l, w, m in ((-60, .024, .0042, ink), (26, .036, .003, ink), (200, .018, .0014, red)): r = math.radians(b); slab([(-w / 2, -.006), (w / 2, -.006), (w * .8, l * .5), (0, l), (-w * .8, l * .5)], .0008, (0, y - .0016, c), m, r=0, rot=(90, 0, 0)).rotation_euler = (PI / 2, r, 0)
        cyl(.0035, .001, (0, y - .002, c), brass(), 'y', 14, .0002)
    finish('alarmclock', tris=880, tex=288, q=72)


@thing
def vase():
    scan('antique_ceramic_vase_01', fit=('z', .325), at=(0, 0, .0025), dirt=.35); finish('vase', tris=700, tex=320)


@thing
def vase_lava():
    # a studio vase of the sixties: matt charcoal, with a thick red glaze that ran and boiled
    def coat(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); z = s.outputs[2]; run = n.noise(.030, 3., 3., .5, (1, 1, .22))
        a = n.mul(n.step(n.add(z, n.mul(n.sub(run, .5), .16)), -.055, -.047), n.step(n.sub(n.mul(n.sub(run, .5), .05), z), -.062, -.056)); bub = n.step(n.voronoi(.011, 5.), .16, .30); k['glaze'] = n.mul(a, n.lerp(.55, 1., bub))
        hot = n.mix(n.step(n.noise(.02, 9.), .35, .65), lin('#a52414'), lin('#d9571f')); c2 = n.mix(n.step(bub, .2, .9), lin('#3a0d08'), hot); return n.mix(a, c, c2), n.lerp(a, r, .16), m
    g = china(color='#2f3336', rough=.62, bump=.5, wear=.1, worn='#8a7a6a', tex='concrete_wall_003', size=.09, contrast=.5, dirt=.25, coat=coat)
    o = lathe([(0, -.158), (.048, -.16), (.054, -.157), (.060, -.146), (.078, -.110), (.093, -.070), (.099, -.030), (.097, .008), (.086, .042), (.066, .070), (.050, .088), (.042, .102), (.0415, .116), (.046, .136), (.0535, .154), (.0565, .162), (.0545, .1652), (.051, .163), (.041, .138), (.035, .112), (.038, .09), (.0, .08)], (0, 0, 0), g, 'z', 40)
    def glazed(p):
        r = math.hypot(p.x, p.y)
        if r < .03 or p.z > .075 or p.z < -.13: return p
        k = nz.noise(Vector((p.x, p.y, p.z * .35)) * 34) * .0028; return Vector((p.x * (1 + k / r), p.y * (1 + k / r), p.z))
    warp(o, glazed); finish('vase_lava', tris=800, tex=320)


def road_picture():
    """the desert road at sunset, loud and cheap, in oils"""
    W, H = 512, 392; y, x = np.mgrid[0:H, 0:W].astype(float); u, v = x / W, y / H; hz = .56; c = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
    P = np.array([c(k) for k in ('#3f8fa8', '#8cc3b4', '#ffd98a', '#ff9d4d', '#f2603c')]); t = np.clip(v / hz, 0, .9999) * 4; i = t.astype(int); im = P[i] + (P[i + 1] - P[i]) * (t - i)[..., None]
    cl = fbm(H, W, 70, 3, 4, 3.) - 5 * np.abs(v - .20); im = mix(im, c('#ff8f7a'), (cl + .05) * 3); im = mix(im, c('#fff0c8'), (np.roll(cl, 9, 0) - .35) * 3); d = np.hypot((u - .50) * W, (v - .47) * H); im = mix(im, c('#ffe28a'), np.exp(-(d / 85) ** 2) * .9); im = mix(im, c('#fff6d0'), (46 - d) / 2)
    for x0, x1, h, s, k, l in ((-.1, .33, .25, .06, '#a8413c', '#e2734a'), (.66, 1.1, .19, .05, '#94406a', '#dd6a5a'), (.40, .47, .07, .015, '#b0607a', '#c8707a')):
        top = hz - h * np.clip(np.minimum(u - x0, x1 - u) / s, 0, 1) ** .7 + .004 * fbm(H, W, 22, int(h * 100), 3); m = (v > top) & (v < hz) & (u > x0) & (u < x1); im = np.where(m[..., None], mix(np.broadcast_to(c(k), im.shape), c(l), np.clip((v - top) / h, 0, 1) * .45 + .12 * np.sin(v * 90 + 2 * fbm(H, W, 60, 7, 2)) + .55 * (fbm(H, W, 16, 9, 2, .35) > .5)), im)
    s = np.clip((v - hz) / (1 - hz), 0, 1); g = mix(np.broadcast_to(c('#f0a04e'), im.shape), c('#c9602c'), s + fbm(H, W, 40, 8, 4, 2.5) * .15); im = np.where((v >= hz)[..., None], g, im); w = .006 + .40 * s ** 1.1; e = np.abs(u - .5) / w; rd = v >= hz
    im = np.where((rd & (e < 1))[..., None], mix(np.broadcast_to(c('#6a5470'), im.shape), c('#43404c'), s), im); im = np.where((rd & (np.abs(e - .92) < .04))[..., None], c('#fff0c8'), im); im = np.where((rd & (e < .06) & ((1.15 / (s + .06)) % 1 < .55))[..., None], c('#ffd23c'), im)
    def cactus(px, by, h, k):
        w = h * .09; o = lambda x0, x1, z0, z1: (u > px + x0 * h) & (u < px + x1 * h) & (v < by - z0 * h) & (v > by - z1 * h); return o(-.09, .09, 0, 1) | o(-.34, -.05, .38, .50) | o(-.34, -.22, .40, .78) | o(.05, .32, .28, .39) | o(.21, .32, .30, .66)
    for q in ((.13, .90, .52, 0), (.86, .74, .30, 0), (.70, .62, .10, 0)): m = cactus(*q); im = np.where(m[..., None], c('#2f6b4a'), im); im = np.where((m & np.roll(m, 3, 1) & ~np.roll(m, -4, 1))[..., None], c('#ffb25a'), im)
    r = np.random.default_rng(5); out = im.copy()                                       # brush strokes: the same again in dabs of paint
    for size, cnt in ((9, 3500), (5, 6000)):
        for _ in range(cnt):
            cy, cx = int(r.integers(0, H)), int(r.integers(0, W)); a = r.normal(0, .2); L, B = size * r.uniform(1.1, 2.2), size * r.uniform(.3, .5); q = int(L) + 1; Y, X = slice(max(0, cy - q), cy + q), slice(max(0, cx - q), cx + q)
            if np.abs(im[Y, X] - im[cy, cx]).max() > .22: continue                         # dabs keep off the outlines
            yy, xx = y[Y, X] - cy, x[Y, X] - cx; p = xx * cos(a) + yy * sin(a); o = -xx * sin(a) + yy * cos(a); out[Y, X] += (im[cy, cx] * r.uniform(.94, 1.06) - out[Y, X]) * np.clip(1.4 - ((p / L) ** 4 + (o / B) ** 2) * 1.4, 0, .8)[..., None]
    return picture('road', out)


@thing
def painting():
    a = scan('fancy_picture_frame_02', drop='canvas', rot=(0, 90, 0), k=1, dirt=.3, bright=1.1); s = [max(v.co[i] for v in a.data.vertices) * 2 for i in range(3)]; a.data.transform(Matrix.Diagonal((.430 / s[0], .038 / s[1], .350 / s[2], 1))); f = road_picture()
    def coat(n, c, r, m, k): v, _ = place(n, 'x', 'z', .290, .218); return n.image(f, v, box=False, wrap=False).outputs[0], .5, 0.
    boxy((.292, .004, .220), (0, .0065, 0), surface('oil', bump=.1, wear=0, dirt=0, scratch=0, blotch=0, soft=0, coat=coat), r=0)
    finish('painting', tris=800, tex=352, q=72, ao=.2)


@thing
def boot():
    # a worn work boot, one of a pair that is not there. z, heel, toe, half the width in front and behind
    T = [(-.092, -.098, .140, .049, .036), (-.075, -.101, .145, .052, .038), (-.055, -.102, .144, .051, .037), (-.042, -.101, .137, .048, .036), (-.033, -.100, .124, .045, .035), (-.026, -.099, .104, .043, .034), (-.016, -.098, .080, .040, .034), (0, -.096, .058, .037, .034), (.022, -.094, .038, .035, .034), (.050, -.093, .024, .036, .036), (.085, -.095, .018, .040, .040), (.118, -.098, .018, .043, .043), (.140, -.101, .021, .045, .045)]
    def cutat(z, heel, toe, wf, wr, d=0., n=28):
        l = []
        for i in range(n): a = i / n * TAU; q = (toe + heel) / 2 + cos(a) * ((toe - heel) / 2 + d); t = (cos(a) + 1) / 2; w = wr + (wf - wr) * t; l.append(Vector((math.copysign(abs(sin(a)) ** .8, sin(a)) * (w + d), q, z)))
        return l
    def at(z):
        for p, q in zip(T, T[1:]):
            if p[0] <= z <= q[0]: k = (z - p[0]) / (q[0] - p[0]); return [a + (b - a) * k for a, b in zip(p, q)]
        return T[-1]
    def front(x, z, out=0.): _, h, t, wf, _ = at(z); s = min(.98, abs(x) / wf) ** 1.25; return Vector((x * (1 + out / wf), (h + t) / 2 + math.sqrt(1 - s * s) * ((t - h) / 2) + out, z + out * .5))
    sk = leather(color='#7f4d2a', wear=0, worn='#b98a5c', dirt=.45, dust=.25); dk = leather(color='#3c2517', dirt=.6); so = rubber(color='#26211e', wear=.5, dirt=.5, dust=.35); la = cloth(color='#cdb98a', dirt=.35)
    o = loft([cutat(*t) for t in T] + [cutat(.145, *T[-1][1:], d=-.0015), cutat(.144, *T[-1][1:], d=-.006), cutat(.10, *at(.10)[1:], d=-.007), cutat(.02, *at(.02)[1:], d=-.007)], sk, 50)
    warp(o, lambda p: p + Vector((p.x, 0, 0)).normalized() * nz.noise(p * 26) * .0035 * max(0, 1 - abs(p.z - .03) / .1) + Vector((.004 * max(0, p.z - .05) / .1, -.012 * max(0, p.z - .06) / .09, 0)))
    lean = lambda p: p + Vector((.004 * max(0, p.z - .05) / .1, -.012 * max(0, p.z - .06) / .09, 0))
    loft([cutat(-.102, *T[0][1:], d=.0045), cutat(-.090, *T[0][1:], d=.0065), cutat(-.0885, *T[0][1:], d=.0035)], so); h = [p for p in cutat(0, *T[0][1:], d=.004) if p.y < -.018]; slab([(p.x, p.y) for p in h], .021, (0, 0, -.1105), so, 'z', .002)
    for s in (-1, 1): tube([lean(front(s * .013, z, .0012)) for z in (-.004, .03, .07, .11, .137)], .0042, dk, 6, 3)      # the edges of the opening
    zs = [.006 + i * .024 for i in range(6)]
    for i, z in enumerate(zs[:-1]):
        for s in (-1, 1): tube([lean(front(s * .015, z, .004)), lean(front(0, z + .012, .0075 + .002 * s)), lean(front(-s * .015, z + .024, .004))], .0022, la, 5, 2)
    e = lean(front(.015, zs[-1], .004)); tube([e, e + Vector((.018, .014, -.004)), e + Vector((.030, .022, -.045)), e + Vector((.020, .034, -.085)), Vector((.034, .070, -.030))], .0021, la, 5, 3); e = lean(front(-.015, zs[-1], .004)); tube([e, e + Vector((-.016, .016, .002)), e + Vector((-.026, .018, -.030))], .0021, la, 5, 3)
    with detail():
        for z in zs: [ball(.0030, lean(front(s * .0165, z, .0015)), brass(), (1, .7, 1), 10, 6) for s in (-1, 1)]
        for d in (0, .004): tube([front(x, z, .0006) for x, z in [(-.046, -.074 + d), (-.040, -.050), (-.026, -.033 + d), (0, -.0275 + d), (.026, -.033 + d), (.040, -.050), (.046, -.074 + d)]], .0007, la, 6, 6)
    finish('boot', tris=1100, tex=320, q=74)


@thing
def brick():
    def coat(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Normal']); mo = n.step(n.add(n.noise(.05, 4., 7., .65), n.mul(n.math('ABSOLUTE', s.outputs[2]), .10)), .60, .64); k['mortar'] = mo; grit = n.step(n.voronoi(.007, 2.), .10, .16)
        c = n.mix(n.mul(n.sub(1., grit), .5), c, lin('#5a261a')); c = n.mix(n.mul(n.step(n.noise(.012, 8.), .62, .68), .4), c, lin('#d99a72')); return n.mix(n.mul(mo, .85), c, n.mix(k['fine'], lin('#8f877a'), lin('#c4bbab'))), n.lerp(mo, r, .97), 0.
    clay = surface('clay', color='#8a4430', tex='concrete_wall_003', size=.13, contrast=.7, rough=.93, bump=1.4, wear=.5, worn='#c0694a', worn_metal=0, worn_rough=.95, dirt=.35, dirt_color='#3a2a20', scratch=0, blotch=.35, coat=coat)
    b = boxy((.218, .103, .070), (0, 0, 0), clay, r=.004, cut=22); holes = [cyl(.0165, .2, (x, 0, 0), clay, 'z', 18, 0) for x in (-.062, 0, .062)]; cut(b, *holes)
    def chip(p):
        e = [abs(p[i]) / h for i, h in enumerate((.109, .0515, .035))]; k = sorted(e)[1]; q = max(0, k - .72) / .28; f = nz.fractal(p * 38 + Vector((3, 1, 7)), 1., 2., 4); c = max(0, f * .9 + (.22 if p.x > .07 and p.y < 0 and p.z > 0 else 0)) * q ** 1.6 * .014; return p * (1 - c / max(.02, p.length)) + p.normalized() * nz.noise(p * 90) * .0007
    warp(b, chip); finish('brick', tris=640, tex=288, q=74)


@thing
def roadcone():
    def coat(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); z = s.outputs[2]; f = n.step(z, -.2, .24)      # the sun bleaches the top, tyres blacken the foot
        c = n.mix(n.mul(f, .30), c, lin('#e58a58')); tyre = n.mul(n.step(n.noise(.05, 7., 6., .7, (1, 1, 2.2)), .52, .60), n.step(z, .05, -.19)); return n.mix(n.mul(tyre, .7), c, lin('#2a2321')), n.lerp(tyre, r, .95), m
    o = surface('orange', color='#d2501c', rough=.62, bump=.35, wear=.35, worn='#e9a07a', worn_metal=0, worn_rough=.85, dirt=.45, dirt_color='#4a3423', scratch=.45, blotch=.25, dust=.15, coat=coat)
    def film(n, c, r, m, k):
        cell = n.step(n.voronoi(.0035, 1., 'DISTANCE_TO_EDGE'), .02, .10); gone = n.step(n.add(n.noise(.045, 6., 8., .7), n.mul(k['scratch'], .12)), .585, .61); c = n.mix(n.mul(n.sub(1., cell), .22), c, lin('#8a8a86')); return n.mix(gone, c, lin('#cf6a3c')), n.lerp(gone, r, .8), n.lerp(gone, .12, 0.)
    w = surface('sleeve', color='#d8d5c8', rough=.34, bump=.15, wear=.25, worn='#8f8a7e', worn_metal=0, dirt=.6, dirt_color='#5a452f', scratch=.6, coat=film)
    foot = slab([(x * .170, y * .170) for x, y in [(-1, -.86), (-.97, -.95), (-.9, -1), (.9, -1), (.97, -.95), (1, -.86), (1, .86), (.97, .95), (.9, 1), (-.9, 1), (-.97, .95), (-1, .86)]], .026, (0, 0, -.228), rubber(dust=.5, wear=.6, dirt=.5), 'z', .005, 3)
    for a in range(4): b = boxy((.10, .03, .02), (0, -.170, -.2415), None, r=.002); b.matrix_basis = Matrix.Rotation(a * PI / 2, 4, 'Z') @ b.matrix_basis; cut(foot, b)      # notches between the feet
    R = lambda z: .128 - (z + .205) * (.128 - .0265) / .435
    body = lathe([(.148, -.217), (.1475, -.211), (.139, -.205), (.1305, -.198), (R(-.18), -.18), *[(R(z), z) for z in (-.12, -.06, .0, .05, .10, .15, .19)], (.0285, .222), (.0305, .227), (.0315, .235), (.029, .2405), (.0235, .240), (.0215, .232), (.021, .15), (0, .14)], (0, 0, 0), o, 'z', 36)
    sl = lathe([(R(-.052) + .0002, -.052), (R(-.05) + .0016, -.0505), *[(R(z) + .0018, z) for z in (-.02, .01, .04, .07)], (R(.0925) + .0016, .0925), (R(.094) + .0002, .094)], (0, 0, 0), w, 'z', 36); sl2 = lathe([(R(.128) + .0002, .128), (R(.13) + .0015, .1295), (R(.155) + .0016, .155), (R(.178) + .0014, .1785), (R(.18) + .0002, .18)], (0, 0, 0), w, 'z', 36)
    def sag(p):                                                                           # leans a little, pressed in at one side
        t = (p.z + .217) / .457; a = math.atan2(p.y, p.x); d = max(0, cos(a + 1.1)) ** 3 * math.exp(-((p.z + .045) / .075) ** 2) * .016; r = math.hypot(p.x, p.y); k = 1 - d / max(r, .02); return Vector((p.x * k + .010 * t * t, p.y * k * 1.0 - .006 * t * t + .002 * sin(p.z * 40), p.z))
    for q in (body, sl, sl2): warp(q, sag)
    warp(foot, lambda p: Vector((p.x, p.y, p.z + .010 * max(0, (p.x + p.y) / .34 - .55))))
    finish('roadcone', tris=1100, tex=384)


def moved(M, *l):
    """turned and shifted as one"""
    for o in l: apply(o); o.data.transform(M)
    return l


@thing
def toaster():
    ch = chrome(dirt=.35, scratch=.5); bk = bakelite(color='#1c1614'); hole = plastic(color='#0d0b0a', wear=0, dirt=0)
    b = loft([oval((0, 0, z), x, y, 36, 5, turn=PI / 36) for z, x, y in [(-.070, .131, .074), (-.066, .134, .078), (-.02, .137, .081), (.035, .136, .079), (.066, .131, .073), (.083, .122, .063), (.092, .108, .050), (.0945, .090, .038)]], ch, 60); cut(b, *[boxy((.176, .023, .12), (0, y, .085), hole, r=0) for y in (-.030, .030)])
    loft([oval((0, 0, z), x, y, 36, 5, turn=PI / 36) for z, x, y in [(-.093, .130, .072), (-.090, .138, .080), (-.074, .140, .082), (-.068, .136, .079)]], bk, 50)
    def toast(burn):
        def coat(n, c, r, m, k):
            v, p = place(n, 'x', 'z', 1, 1); e = n.math('MAXIMUM', n.math('DIVIDE', n.math('ABSOLUTE', p['x']), .055), n.math('DIVIDE', n.math('ABSOLUTE', n.sub(p['z'], .09)), .052)); crumb = n.step(n.voronoi(.006, 3.), .15, .4); a = n.mix(crumb, lin('#b9752f'), lin('#e8b768')) if not burn else n.mix(crumb, lin('#120c08'), lin('#4a2a14')); q = n.step(n.add(e, n.mul(n.sub(k['mid'], .5), .3)), .74, 1.0); return n.mix(q, a, lin('#7a3f17' if not burn else '#0c0806')), .95, 0.
        return surface('toast', rough=.95, bump=.9, wear=0, dirt=0, scratch=0, coat=coat)
    for y, z, x, m, t in ((-.030, .092, .006, toast(0), 2.5), (.030, .082, -.008, toast(1), -2)): slab([(-.050, -.045), (.050, -.045), (.049, .018), (.056, .027), (.054, .040), (.042, .048), (-.042, .048), (-.054, .040), (-.056, .027), (-.049, .018)], .0135, (x, y, z), m, r=.003, rot=(90, t, 0))
    boxy((.008, .012, .074), (.1365, 0, .012), hole, r=.001); boxy((.022, .036, .013), (.147, 0, .040), bk, (0, 8, 0), .004); cyl(.0125, .014, (.1405, -.034, -.043), paint(color='#a8281c', wear=.3), 'x', 16, .002)
    with detail():
        for i in range(5):
            for s in (-1, 1): tube([(-.105 + i * .008, s * .0812, -.040 + i * .012), (.105 - i * .008, s * .0812, -.040 + i * .012)], .0016, ch, 8, 2)
        text('WARM', .010, (-.0, -.0826, -.0805), brass(), depth=.0006, bold=.0002); boxy((.0012, .002, .012), (.1482, -.034, -.039), china(), r=0)
    finish('toaster', tris=950, tex=320, q=74)


@thing
def iron():
    ch = chrome(dirt=.35, scratch=.5); so = steel(color='#8f8a80', rust=.15, dirt=.5, scratch=.9); tl = bakelite(color='#1f5a56', wear=.3, worn='#5c9a92'); bk = bakelite()
    def boat(z, k, n=30):
        l = []
        for i in range(n):
            a = i / n * TAU; y = cos(a); q = min(1, max(0, (y + 1) / 2)); w = .056 * abs(sin(a)) ** .55 * (1 if q < .42 else max(0, 1 - ((q - .42) / .58) ** 1.9)) ** .85; l.append(Vector((math.copysign(max(w, 0) * k, sin(a)), .010 + (y * .122) * k + (1 - k) * -.018, z)))
        return l
    loft([boat(z, k) for z, k in ((-.063, .97), (-.0615, 1.), (-.053, 1.), (-.052, .985))], so, 40)
    loft([boat(z, k) for z, k in ((-.052, .955), (-.050, .97), (-.042, .965), (-.026, .90), (-.013, .77), (-.005, .60), (-.001, .40))], ch, 50)
    G = tube([(0, .050, -.010), (0, .058, .022), (0, .056, .058), (0, .036, .082), (0, .0, .0875), (0, -.045, .0845), (0, -.078, .066), (0, -.084, .032), (0, -.074, -.008)], .0135, tl, 12, 3, radii=[1.25, .95, .95, 1.0, 1.1, 1.05, .95, .95, 1.3]); warp(G, lambda p: Vector((p.x * 1.15, p.y, p.z)))
    cyl(.021, .009, (0, -.005, .003), paint(color='#a8281c', wear=.3), 'z', 24, .002); cyl(.013, .008, (0, -.005, .010), bk, 'z', 16, .0015)
    tube([(0, -.086, .048), (0, -.100, .052), (0, -.112, .044)], .0058, rubber(), 8, 3); tube([(0, -.110, .046), (.004, -.120, .020), (.012, -.112, -.010)], .0034, cloth(color='#8a6a4a'), 6, 4)
    with detail():
        for i in range(12): a = i * TAU / 12; boxy((.0012, .005, .0008), (.0172 * sin(a), -.005 + .0172 * cos(a), .0077), china(), (0, 0, -math.degrees(a)), 0)
        for i in range(5): torus(.0060, .0009, (0, -.088 - i * .0045, .049 + (.002 if i in (2, 3) else 0)), rubber(), 'y', 12, 6)
        boxy((.0025, .012, .001), (0, .000, .0142), china(), r=0); tube([(p.x * 1.004, p.y, p.z) for p in boat(-.038, .962)[2:13]], .0008, ch, 6, 3); tube([(p.x * 1.004, p.y, p.z) for p in boat(-.038, .962)[18:29]], .0008, ch, 6, 3)
    finish('iron', tris=950, tex=320, q=74)


@thing
def typewriter():
    g = paint(color='#3f5f58', rough=.5, bump=.4, tex='concrete_wall_003', size=.05, contrast=.25, wear=.3, dirt=.4, scratch=.3); bk = bakelite(); st = steel(dirt=.5, rust=.1); cr = chrome(); well = plastic(color='#141312', wear=0, dirt=.2); key = china(color='#e4d9bd', dirt=.25, wear=.2); ink = plastic(color='#1b1716', wear=0, dirt=0, scratch=0)
    b = slab([(-.180, -.076), (.148, -.076), (.156, -.066), (.150, .036), (.030, .050), (-.040, .006), (-.168, -.045), (-.184, -.056)], .336, (0, 0, 0), g, 'x', .008, 3); cut(b, boxy((.286, .128, .044), (0, -.106, -.012), well, (21, 0, 0), .004))
    c = slab([(-.060, -.004), (-.044, .034), (-.018, .056), (.040, .064), (.052, .050), (.040, .020)], .342, (0, 0, 0), g, 'x', .007, 3); cut(c, cyl(.062, .2, (0, -.052, .070), well, 'z', 24, 0), boxy((.19, .040, .06), (0, .022, .074), well, r=.004))
    slab([(.060 * cos(a), .060 * sin(a) * .62) for a in [i / 14 * PI for i in range(15)]], .008, (0, -.020, .038), st, 'z', .001, rot=(28, 0, 0))                      # the basket the type lies in
    for s in (-1, 1): cyl(.021, .010, (s * .068, .024, .061), bk, 'z', 16, .001); cyl(.008, .006, (s * .068, .024, .068), st, 'z', 10, .001)
    boxy((.372, .034, .016), (0, .086, .064), st, r=.003); cyl(.0205, .352, (0, .086, .096), rubber(color='#201f1f', wear=.3), 'x', 20, .001)
    for s in (-1, 1): cyl(.0185, .020, (s * .199, .086, .096), bk, 'x', 14, .003); boxy((.010, .060, .044), (s * .180, .092, .086), g, r=.004); boxy((.03, .02, .012), (s * .135, -.150, -.080), rubber(), r=.002); boxy((.03, .02, .012), (s * .135, .125, -.080), rubber(), r=.002)
    slab([(-.150, -.03), (.150, -.03), (.142, .034), (-.142, .034)], .003, (0, .121, .118), g, 'y', .001, rot=(72, 0, 0)); tube([(-.176, .066, .112), (0, .064, .114), (.176, .066, .112)], .0024, cr, 5, 1); tube([(-.186, .070, .112), (-.196, .030, .116), (-.200, -.004, .108)], .0036, cr, 6, 3)
    p = boxy((.200, .0012, .165), (0, 0, 0), paper(color='#e9dfc6', dirt=.15, wear=.1), r=0, cut=5); bend = lambda q: Vector((q.x, .1075 + (q.z - .175) * .20 + .9 * max(0, q.z - .19) ** 2 * 3 + q.y + q.x * q.x * .4, q.z)); moved(Matrix.Translation((0, 0, .172)), p); warp(p, bend)
    n = 0; letters = '234567890-QWERTYUIOPASDFGHJKL;ZXCVBNM,.?'
    for r in range(4):
        for i in range(10):
            x, y, z = (i - 4.5) * .0252 + r * .006 - .009, -.066 - r * .0262, .014 - r * .0112; o = cyl(.0088, .0075, (x, y, z), key, 'z', 8, 0, top=.0080); o.rotation_euler = (math.radians(12), 0, 0)
            with detail(): text(letters[r * 10 + i], .0095, (x, y - .0008, z + .0040), ink, 'z', .0003, rot=(12, 0, 0), bold=.0004)
    boxy((.150, .013, .008), (0, -.170, -.034), key, (12, 0, 0), .003)
    with detail():
        for i in range(27): a = PI * (.06 + .88 * i / 26); boxy((.030, .0014, .0014), (.044 * cos(a), -.020 + .044 * sin(a) * .56 - .002, .0445 + .0145 * sin(a)), cr, (28, 0, math.degrees(math.atan2(sin(a) * .62, cos(a)))), 0)
        text('MIRAGE', .015, (0, -.0585, .020), brass(), 'y', .0006, rot=(66, 0, 0), bold=.0003)
        for i, l in enumerate(('Dear whoever,', 'the car is fine.', 'the road is long.', 'please send', 'cheese')): o = text(l, .0165, (-.082, -.0010, .234 - i * .0215 - (.004 if i else 0)), ink, depth=.0003, font='C:/Windows/Fonts/courbd.ttf', align='LEFT', bold=.0002); warp(o, bend)
    finish('typewriter', tris=1600, tex=320, q=70, cage=.0025)


@thing
def dialphone():
    red = plastic(color='#b32c1c', rough=.26, wear=.25, worn='#d8826a', dirt=.4, scratch=.4, dust=.15); dr = plastic(color='#9c2417', rough=.26, wear=.3, worn='#d8826a', dirt=.35); bk = bakelite(); cr = chrome(); cream = china(color='#e6dbc0', dirt=.2); ink = plastic(color='#2a1613', wear=0, dirt=0, scratch=0)
    loft([oval((0, y, z), rx, ry, 32, e, turn=PI / 32) for z, y, rx, ry, e in [(-.056, -.004, .098, .098, 5), (-.050, -.004, .103, .103, 5), (-.034, -.003, .102, .101, 5), (-.012, .010, .093, .086, 4.5), (.012, .024, .085, .068, 4), (.032, .034, .078, .054, 4), (.044, .037, .073, .047, 4), (.050, .037, .065, .040, 4)]], red, 60)
    [boxy((.022, .022, .008), (x, y, -.0585), rubber(), r=.001) for x in (-.07, .07) for y in (-.07, .06)]
    M = Matrix.Translation((0, -.0565, .0065)) @ Matrix.Rotation(math.radians(46), 4, 'X'); l = [lathe([(0, .004), (.036, .004), (.0425, .006), (.0465, .010), (.0495, .009), (.051, .004), (.051, -.012)], (0, 0, 0), bk, 'z', 28), lathe([(.0405, .004), (.0405, .0085), (.039, .0092), (.0175, .0092), (.0165, .0105), (0, .0110)], (0, 0, 0), cr, 'z', 28)]
    with detail():
        for i in range(10): a = math.radians(62 + i * 29.5); q = (.0290 * cos(a), .0290 * sin(a)); l += [cyl(.0063, .0006, (*q, .0095), cream, 'z', 16, 0), torus(.0066, .0007, (*q, .0095), bk, 'z', 16, 6), text(str((i + 1) % 10), .0085, (*q, .0099), ink, 'z', .0002, bold=.0003)]
        l += [cyl(.0150, .0005, (0, 0, .0110), cream, 'z', 24, 0), text('hello?', .0092, (0, 0, .0114), ink, 'z', .0002, font='C:/Windows/Fonts/comicbd.ttf'), slab([(-.002, 0), (.002, 0), (.0012, .010), (-.0012, .010)], .002, (.036, -.0195, .0105), cr, 'z', .0004, rot=(0, 0, 55))]
    moved(M, *l)
    for s in (-1, 1): boxy((.014, .062, .030), (s * .058, .037, .056), red, (0, s * -8, 0), .005, 3); cyl(.004, .010, (s * .040, .037, .053), cr, 'z', 10, .001)
    h = tube([(-.092, .037, .083), (-.074, .037, .0965), (-.035, .037, .1015), (.035, .037, .1015), (.074, .037, .0965), (.092, .037, .083)], .0125, dr, 12, 4, radii=[1.35, 1.1, 1, 1, 1.1, 1.35]); warp(h, lambda p: Vector((p.x, .037 + (p.y - .037) * 1.25, p.z)))
    for s in (-1, 1): moved(Matrix.Translation((s * .101, .037, .083)) @ Matrix.Rotation(math.radians(s * -14), 4, 'Y'), lathe([(0, .021), (.014, .020), (.024, .013), (.0295, .002), (.030, -.010), (.0285, -.017), (.026, -.019), (0, -.017)], (0, 0, 0), dr, 'z', 22))
    P = [Vector(p) for p in ((-.108, .037, .066), (-.140, .026, .022), (-.163, -.004, -.030), (-.148, -.040, -.052), (-.115, -.034, -.053), (-.096, -.010, -.048))]; tube(P, .0052, rubber(color='#191717'), 6, 4)
    with detail():
        for i in range(len(P) - 1):
            for j in range(9): t = (j + .5) / 9; a, b, c_, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; q = b + (c_ - b) * t + ((c_ - a) * (t - 2 * t * t + t ** 3) + (d - b) * (t ** 3 - t * t)) * .45; o = torus(.0053, .0011, (0, 0, 0), rubber(color='#2a2726'), 'z', 12, 6); moved(Matrix.Translation(q) @ (c_ - b).to_track_quat('Z', 'Y').to_matrix().to_4x4(), o)
        text('OUT OF ORDER-ISH', .0065, (0, -.1052, -.043), cream, depth=.0004)
    finish('dialphone', tris=1250, tex=320, q=74)


@thing
def book():
    k = surface('cloth', color='#bcbab2', tex='rough_linen', size=.10, own=0, contrast=.6, rough=.9, bump=.6, wear=.12, wear_width=.0008, worn='#cbbd9e', worn_metal=0, worn_rough=1., dirt=.35, scratch=0, tint=True)
    def leaves(n, c, r, m, q): l = n.noise(.012, 3., 3., .8, (.15, 14, .15)); return n.mix(n.step(l, .35, .62), n.mix(.5, c, lin('#8a744c')), c), r, m
    pg = paper(color='#e2d3ac', wear=.1, dirt=.3, coat=leaves); gold = brass(dirt=.2, wear=0)
    p = boxy((.130, .034, .186), (.003, 0, 0), pg, r=0, cut=3); warp(p, lambda v: Vector((v.x - (.005 * (1 - (v.y / .017) ** 2) if v.x > .06 else 0), v.y, v.z)))
    for s in (-1, 1): boxy((.131, .0032, .200), (.0050, s * .0193, 0), k, (0, 0, s * .4), .0012)
    a = [(-.0590 - .0125 * cos(t), .0212 * sin(t)) for t in [(-1 + i / 5) * PI / 2 for i in range(11)]]; slab(a + [(-.0590 - .0095 * cos(t), .0180 * sin(t)) for t in [(1 - i / 5) * PI / 2 for i in range(11)]], .200, (0, 0, 0), k, 'z', .0006, 1)
    r = boxy((.006, .0008, .030), (.020, .002, -.103), cloth(color='#a02a20'), (0, 12, 0), 0)
    with detail():
        for x, w, h in ((-.0545, .0016, .2), ): [boxy((w, .001, h), (x, s * .0208, 0), k, r=0) for s in (-1, 1)]
        for z in (-.075, -.068, .066, .073, .082): tube([(q[0] - .0003, q[1], z) for q in a], .0007, gold, 6, 2)
        for x, z, w, h in ((.007, .094, .114, .0009), (.007, -.094, .114, .0009), (-.0495, 0, .0009, .189), (.0635, 0, .0009, .189)): boxy((w, .0008, h), (x, -.0212, z), gold, r=0)
    finish('book', tris=420, tex=288, q=74)


@thing
def trophy():
    au = brass(color='#b98a35', wear=.4, worn='#e8cf8c', dirt=.5, scratch=.5); w = timber(color='#2a1a14', own=.1, grain='x', rough=.35, wear=.4, worn='#7a5638'); ink = plastic(color='#2a1f10', wear=0, dirt=0, scratch=0)
    c = lathe([(0, -.038), (.046, -.038), (.047, -.032), (.040, -.026), (.022, -.016), (.0125, -.002), (.0115, .010), (.0195, .016), (.0205, .021), (.0125, .027), (.014, .033), (.034, .044), (.055, .066), (.067, .098), (.0715, .135), (.0755, .160), (.0815, .1715), (.081, .175), (.077, .1735), (.069, .155), (.064, .11), (.048, .068), (0, .052)], (0, 0, 0), au, 'z', 40)
    def flute(p):
        r = math.hypot(p.x, p.y); a = math.atan2(p.y, p.x); k = max(0, 1 - abs(p.z - .062) / .024) * (r > .02) * (1 + .05 * abs(cos(a * 8))) + (1 - (max(0, 1 - abs(p.z - .062) / .024) * (r > .02))); d = max(0, cos(a + 1.9)) ** 8 * math.exp(-((p.z - .125) / .022) ** 2) * .09; return Vector((p.x * k * (1 - d), p.y * k * (1 - d), p.z))
    warp(c, flute)
    for s in (-1, 1): tube([(s * .070, 0, .150), (s * .096, 0, .166), (s * .126, 0, .152), (s * .124, 0, .118), (s * .098, 0, .096), (s * .086, 0, .078), (s * .056, 0, .070)], .0062, au, 8, 3, radii=[1.3, 1, 1, 1.1, .9, .85, 1.3]); ball(.0085, (s * .1275, 0, .160), au, seg=10, rings=6)
    boxy((.118, .118, .066), (0, 0, -.072), w, r=.004, taper=.90); boxy((.132, .132, .020), (0, 0, -.115), w, r=.005); boxy((.096, .096, .006), (0, 0, -.0385), w, r=.002)
    pl = slab([(-.043, -.019), (.043, -.019), (.046, -.016), (.046, .016), (.043, .019), (-.043, .019), (-.046, .016), (-.046, -.016)], .0030, (0, -.0570, -.074), brass(color='#c9a85a', dirt=.25), 'y', .0005, rot=(95, 0, 0))
    with detail():
        text('2nd LAST', .0185, (0, -.0588, -.0675), ink, depth=.0005, rot=(95, 0, 0), bold=.0002, font='C:/Windows/Fonts/georgiab.ttf'); text('CONGRATULATIONS', .0075, (0, -.0599, -.0835), ink, depth=.0005, rot=(95, 0, 0), font='C:/Windows/Fonts/georgiab.ttf')
        for z, r in ((.146, .0733), (.108, .0684)): torus(r, .0011, (0, 0, z), au, 'z', 48, 8)
    finish('trophy', tris=1000, tex=320, q=74)


@thing
def birdcage():
    b = brass(color='#a8823c', wear=.3, dirt=.55, rust=.08); w = timber(grain='x'); wi = lambda p, r=.0019, m=b: tube(p, r, m, 4, 1, smooth=False); R = lambda z: .142 if z < .06 else .142 * math.sqrt(max(0, 1 - ((z - .06) / .132) ** 2))
    lathe([(0, -.180), (.146, -.180), (.151, -.176), (.1515, -.158), (.149, -.156), (.147, -.159), (.146, -.171), (0, -.172)], (0, 0, 0), b, 'z', 28)
    for i in range(16):
        a = (i + .5) * TAU / 16; low = -.160
        if i in (11, 12): wi([(.142 * cos(a), .142 * sin(a), low), (.142 * cos(a), .142 * sin(a), -.112)]); low = .012      # the door's opening, in front
        wi([(R(z) * cos(a), R(z) * sin(a), z) for z in (low, .06, .105, .145, .175, .188)])
    for z in (-.112, .012, .060): lathe([(.1445, z - .0022), (.1445, z + .0022), (.1405, z + .0022), (.1405, z - .0022), (.1445, z - .0022)], (0, 0, 0), b, 'z', 24)
    h = [math.radians(a) for a in (236, 304)]; hx, hy = .1445 * cos(h[0]), .1445 * sin(h[0]); X = lambda t, z: (hx + .96 * t, hy - .28 * t, z)      # the door is ajar
    wi([X(0, -.108), X(.15, -.108), X(.15, .008), X(0, .008), X(0, -.108)]); [wi([X(t, -.108), X(t, .008)], .0014) for t in (.05, .10)]
    lathe([(0, .200), (.010, .200), (.016, .190), (.030, .183), (.031, .180), (0, .182)], (0, 0, 0), b, 'z', 12); torus(.0155, .0028, (0, 0, .2165), b, 'y', 14, 5)
    cyl(.0055, .262, (0, .02, -.045), w, 'x', 6, 0); wi([(-.034, -.01, .150), (-.034, -.01, .065)], .0013); wi([(.034, -.01, .150), (.034, -.01, .065)], .0013); cyl(.0045, .082, (0, -.01, .064), w, 'x', 6, 0); wi([(-.034, -.01, .150), (0, -.01, .184), (.034, -.01, .150)], .0013)
    lathe([(0, -.012), (.018, -.012), (.024, .012), (.021, .012), (.016, -.006), (0, -.006)], (-.108, .03, -.128), china(), 'z', 12); ball(.0125, (.030, -.020, -.1605), china(color='#e6d8b8', rough=.5), (1.3, 1, 1), 12, 8, (0, 0, 30))
    finish('birdcage', tris=2300, tex=224, q=72, ao=.3)


def lattice(P, cell, seed):
    """clouds in space, for points (..., 3)"""
    r = np.random.default_rng(seed).standard_normal((24, 24, 24)); a = 0; k = 1.
    for o in range(4): q = P / cell * 2 ** o + 100.37; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); a = a + k * sum(r[(i[..., 0] + x) % 24, (i[..., 1] + y) % 24, (i[..., 2] + z) % 24] * (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2]) for x in (0, 1) for y in (0, 1) for z in (0, 1)); k *= .55
    return a


def globe_map():
    """a world nobody knows, printed about 1960"""
    W, H = 720, 360; y, x = np.mgrid[0:H, 0:W].astype(float); lon, lat = (x / W - .5) * TAU, (.5 - y / H) * PI; P = np.stack([np.cos(lat) * np.sin(lon), np.cos(lat) * np.cos(lon), np.sin(lat)], -1); c = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    land = lattice(P, .85, 11) + .9 * np.exp(-((lon + .1) ** 2 + (lat - .1) ** 2) * 1.6) - .22; w = P + .10 * np.stack([lattice(P, .35, s) for s in (1, 2, 3)], -1); C = np.random.default_rng(4).standard_normal((34, 3)); C /= np.linalg.norm(C, axis=1)[:, None]; D = np.stack([((w - q) ** 2).sum(-1) for q in C], -1); o = np.argsort(D, -1); near = np.take_along_axis(D, o[..., :2], -1); pal = np.array([c(k) for k in ('#e9c86a', '#d98a6a', '#a9bf78', '#e0ad84', '#cfa0a0', '#d8c79a')])
    im = np.where((land > 0)[..., None], pal[o[..., 0] % 6], c('#7fb0b4')); im = np.where(((land > -.10) & (land <= 0))[..., None], c('#a5ccc8'), im); im = np.where(((land > 0) & (near[..., 1] - near[..., 0] < .022))[..., None], c('#a5483a'), im); im = np.where((np.abs(land) < .022)[..., None], c('#5c5540'), im); im = np.where((np.abs(lat) > 1.24)[..., None] & (land > -.3)[..., None], c('#f0eadb'), im)
    g = (np.abs((x + W / 48) % (W / 24) - W / 48) < .6) & (np.abs(lat) < 1.4) | (np.abs((y + H / 24) % (H / 12) - H / 24) < .6); im = np.where(g[..., None], im * .82, im); e = np.abs(y - H / 2) < 2.2; im = np.where((e & ((x // 10) % 2 == 0))[..., None], c('#c8281f'), np.where(e[..., None], c('#f3e6c6'), im)); return picture('globe', im * (.97 + .03 * fbm(H, W, 6, 2)[..., None]))


@thing
def globe():
    R = .1185; f = globe_map(); br = brass(dirt=.5); wa = timber(color='#5a3420', own=.25, grain='z', rough=.35, wear=.35); ink = plastic(color='#3a2a22', wear=0, dirt=0, scratch=0); red = paint(color='#c0261c', wear=0, dirt=0)
    def coat(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); x, y, z = s.outputs; q = n.new('ShaderNodeCombineXYZ'); n.put(q.inputs[0], n.add(n.math('DIVIDE', n.math('ARCTAN2', x, n.mul(y, -1.)), TAU), .5)); n.put(q.inputs[1], n.add(n.math('DIVIDE', n.math('ARCSINE', n.math('DIVIDE', z, R + .0002)), PI), .5))
        return n.mix(n.mul(k['dirt'], .5), n.mix(n.mul(n.step(k['big'], .5, .75), .25), n.image(f, q.outputs[0], box=False).outputs[0], lin('#b98f4e')), lin('#5a4426')), .42, 0.
    def onball(o, lon, lat): warp(o, lambda p: (lambda a, b, r: Vector((r * cos(b) * sin(a), -r * cos(b) * cos(a), r * sin(b))))(lon + p.x / R / cos(lat), lat + p.z / R, R - p.y))
    with part('ball', 'spin', (0, 0, 0)):
        ball(R, (0, 0, 0), surface('map', wear=0, dirt=.35, scratch=0, bump=.05, soft=0, coat=coat), seg=30, rings=16)
        with detail():
            for s, z, lon, lat, m in (('you', .017, -.12, .30, red), ('SAND', .017, .22, .52, ink), ('MORE SAND', .011, 1.5, .25, ink), ('ROAD', .015, -1.6, .35, ink), ('SEA, FORMERLY', .010, .45, -.42, ink), ('UNSURE', .013, 2.9, .3, ink), ('NOTHING', .013, -.7, -.62, ink)): onball(text(s, z, (0, -.0004, 0), m, depth=.0003, bold=.0003, font='C:/Windows/Fonts/' + ('comicbd.ttf' if m == red else 'georgiab.ttf')), lon, lat)
            onball(cyl(.0034, .0008, (0, -.0002, 0), red, 'y', 14, 0), -.12, .20)
    A = [math.radians(-90 + i * 9) for i in range(21)]; slab([(.1375 * cos(a), .1375 * sin(a)) for a in A] + [(.1295 * cos(a), .1295 * sin(a)) for a in A[::-1]], .011, (0, 0, 0), br, 'y', .0008, 1)
    cyl(.0045, .020, (0, 0, .1265), br, 'z', 10, 0); lathe([(.0095, .132), (.0100, .136), (.0065, .1405), (0, .1415)], (0, 0, 0), br, 'z', 14); cyl(.0045, .018, (0, 0, -.126), br, 'z', 10, 0)
    lathe([(0, -.180), (.080, -.180), (.0835, -.176), (.082, -.169), (.074, -.165), (.071, -.160), (.052, -.156), (.026, -.152), (.0165, -.146), (.0195, -.141), (.0215, -.137), (.014, -.131), (0, -.130)], (0, 0, 0), wa, 'z', 28)
    with detail(): [boxy((.0045 if i % 3 else .007, .0008, .0007), (.1345 * cos(a), -.0057, .1345 * sin(a)), ink, (0, -math.degrees(a), 0), 0) for i, a in enumerate(math.radians(-80 + j * 8) for j in range(21))]
    finish('globe', tris=1250, tex=352, q=72)


@thing
def hairdryer():
    p = plastic(color='#cf6a90', rough=.32, wear=.3, worn='#ecc0cf', dirt=.35, scratch=.4); bk = plastic(color='#1d1b1c'); cr = chrome(); hole = plastic(color='#0c0a0a', wear=0, dirt=0); Z = .05
    loft([oval((0, y, Z), r, r * 1.02, 28, 2.1, 'y') for y, r in ((.0785, .0300), (.0780, .0340), (.060, .0360), (.020, .0420), (-.015, .0478), (-.040, .0497), (-.058, .0470), (-.068, .0405), (-.071, .0365))], p, 60)
    lathe([(0, .080), (.0265, .080), (.0265, .121), (.0285, .1230), (.0305, .1215), (.0325, .098), (.0350, .080), (.0350, .076)], (0, 0, Z), bk, 'y', 24, rot=(-90, 0, 0)); [(torus(r, .0011, (0, .0835, Z), steel(color='#6d5a50'), 'y', 14, 4), torus(r, .0015, (0, .0838, Z), hot, 'y', 14, 4)) for hot in [glow('hot', '#ff7a36')] for r in (.010, .019)]      # the wires in the nozzle
    lathe([(.0375, -.0690), (.0385, -.0745), (.0360, -.0785), (.0300, -.0800), (0, -.0815)], (0, 0, Z), cr, 'y', 24, rot=(-90, 0, 0))
    h = loft([oval((0, y, z), rx, ry, 18, 2.8) for z, y, rx, ry in ((.018, -.022, .0190, .0270), (.002, -.025, .0165, .0225), (-.030, -.030, .0165, .0215), (-.062, -.035, .0175, .0225), (-.084, -.038, .0180, .0230), (-.092, -.039, .0140, .0185))], p, 50); boxy((.0105, .004, .026), (0, -.0025, -.012), bk, (8, 0, 0), .0012); boxy((.0085, .008, .009), (0, .0000, -.006), cream_ := china(), (8, 0, 0), .0015)
    lathe([(.0075, -.088), (.0070, -.100), (.0045, -.108), (0, -.108)], (0, -.039, 0), bk, 'z', 10); tube([(0, -.039, -.104), (.006, -.040, -.116), (.026, -.045, -.1205), (.047, -.052, -.110), (.046, -.062, -.092)], .0032, bk, 6, 4)
    with detail():
        for i in range(-4, 5): w = math.sqrt(.031 ** 2 - (i * .0066) ** 2) * 2; boxy((w, .002, .0034), (0, -.0806 + .0012 * abs(i) / 4, Z + i * .0066), hole, r=0)
        for s in (-1, 1):
            for i in range(5): boxy((.004, .026, .0034), (s * (.0485 - .0013 * abs(i - 2)), -.034, Z - .012 + i * .006), hole, r=.001)
        for t in (1, -1): tube([(0, y, Z + t * r * 1.021) for y, r in ((.094, .0325), (.060, .0360), (.020, .0420), (-.015, .0478), (-.040, .0497), (-.058, .0470))], .0006, bk, 6, 4)
    finish('hairdryer', tris=950, tex=320, q=72)


@thing
def mop():
    wd = surface('ash', color='#c79a62', rough=.6, bump=.15, wear=.15, worn='#dcbf92', worn_metal=0, dirt=.15, scratch=.2); bl = paint(color='#2f6ea3', wear=.5, rust=.25); st = steel(rust=.3); rn = np.random.default_rng(3)
    def yarn(n, c, r, m, k): z = n.new('ShaderNodeSeparateXYZ'); n.put(z.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return n.mix(n.mul(n.step(z.outputs[2], -.58, -.69), .55), c, lin('#5e5240')), 1., 0.
    y1, y2 = (cloth(color=c, tex=None, bump=1.2, dirt=.4, coat=yarn) for c in ('#cfc6ad', '#a89c82'))
    lathe([(0, -.470), (.0115, -.470), (.0125, -.30), (.0128, .10), (.0122, .55), (.0125, .655), (.0105, .670), (0, .675)], (0, 0, 0), wd, 'z', 12); lathe([(.0155, -.440), (.0165, -.444), (.0165, -.474), (.022, -.484), (.046, -.500), (.048, -.514), (.044, -.516), (0, -.505)], (0, 0, 0), bl, 'z', 20)
    tube([(-.046, 0, -.506), (-.030, -.018, -.494), (0, -.026, -.487), (.030, -.018, -.494), (.046, 0, -.506)], .0025, st, 5, 2); bolt((0, -.0165, -.458), '-y', .0035, st, washer=False)
    for i in range(34):
        a = i * 2.39996; r = .008 + .034 * math.sqrt(i / 34); out = 1.35 + r * 34 + rn.normal(0, .12); e = -.690 + rn.uniform(-.011, .045) * (1.2 - r * 10); d = a + rn.normal(0, .3); q = lambda k, z, b=a: (cos(b) * r * k, sin(b) * r * k, z); tube([q(1, -.508), q(1 + (out - 1) * .6, -.560), q(out, -.625, (a + d) / 2), q(out * 1.05, e, d)], .0062, y1 if i % 3 else y2, 5, 2, radii=[1, 1.05, 1.1, .8])
    finish('mop', tris=1300, tex=288, q=72, sharp=60)


@thing
def heater():
    e = paint(color='#7d9187', rough=.35, wear=.35, rust=.22, dirt=.4); ch = chrome(dirt=.4, scratch=.4); cer = china(color='#cfc3ac', rough=.6, dirt=.4); bk = bakelite(); w = steel(color='#77706a', dirt=.3, rust=.2); hole = plastic(color='#0f0d0c', wear=0, dirt=0)
    rr = lambda a, b, r: [(sx * (a - r) + r * cos(t + q), sz * (b - r) + r * sin(t + q)) for sx, sz, q in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, -PI / 2)) for t in (0, PI / 6, PI / 3, PI / 2)]
    c = slab(rr(.170, .150, .028), .112, (0, .010, 0), e, 'y', .007, 3); k = cyl(1., .278, (0, 0, 0), ch, 'x', 28, 0); apply(k); k.data.transform(Matrix.Translation((0, -.046, .022)) @ Matrix.Diagonal((1, .072, .098, 1))); cut(c, k)
    slab(rr(.147, .108, .012), .006, (0, -.047, .022), ch, 'y', .0015, holes=[rr(.137, .097, .006)])
    for i in range(3):
        z = -.036 + i * .058; cyl(.0072, .270, (0, -.022, z), cer, 'x', 10, 0); cyl(.0090, .236, (0, -.022, z), glow('hot', '#ff7a36'), 'x', 10, 0); [cyl(.0105, .012, (s * .131, -.022, z), cer, 'x', 10, 0) for s in (-1, 1)]
        with detail(): tube([(-.116 + j * .232 / 120, -.022 + .0074 * cos(j * TAU / 5), z + .0074 * sin(j * TAU / 5)) for j in range(121)], .0009, w, 6, 1)
    for i in range(9): x = -.116 + i * .029; tube([(x, -.050, -.080), (x, -.068, -.070), (x, -.071, .022), (x, -.068, .114), (x, -.050, .124)], .0019, ch, 4, 1, smooth=False)
    for z in (-.012, .056): tube([(-.142, -.050, z), (-.128, -.0745, z), (.128, -.0745, z), (.142, -.050, z)], .0022, ch, 4, 1, smooth=False)
    for s in (-1, 1): boxy((.030, .160, .010), (s * .118, 0, -.1700), bk, r=.004); boxy((.020, .060, .022), (s * .118, .010, -.156), w, r=.002)
    cyl(.0165, .014, (.120, -.052, -.116), bk, 'y', 16, .002); tube([(-.060, .066, .080), (-.050, .078, .080), (.050, .078, .080), (.060, .066, .080)], .005, w, 6, 2, smooth=False); cyl(.006, .014, (.10, .071, -.11), rubber(), 'y', 10, .001)
    with detail():
        for i in range(8): boxy((.022, .050, .002), (-.105 + i * .030, .012, .1498), hole, r=.0005)
        boxy((.0018, .002, .012), (.120, -.0590, -.110), china(), r=0); ink = plastic(color='#22201e', wear=0); [text(t, .0085, (.120 + .025 * sin(a), -.0462, -.116 + .025 * cos(a)), ink, depth=.0005, bold=.0003) for t, a in (('0', -1.2), ('1', -.4), ('2', .4), ('3', 1.2))]; text('SUNETTE', .017, (-.075, -.0462, -.117), ch, depth=.0008, bold=.0004)
    finish('heater', tris=1500, tex=320, q=72)


@thing
def cactuspot():
    def clay(n, c, r, m, k): return n.mix(n.mul(n.step(n.noise(.03, 4., 7., .7), .54, .66), .55), c, lin('#d8c4ac')), r, m      # lime blooms on the pot
    t = surface('pot', color='#a85c3c', tex='concrete_wall_003', size=.12, contrast=.4, rough=.9, bump=.6, wear=.3, worn='#cf8c66', worn_metal=0, dirt=.35, scratch=0, coat=clay); so = surface('soil', color='#5a4330', tex='concrete_wall_003', size=.05, contrast=1.2, rough=1., bump=2., wear=.5, worn='#a08a6c', worn_metal=0, scratch=0)
    lathe([(0, -.130), (.053, -.130), (.0555, -.127), (.0725, -.042), (.0735, -.038), (.0830, -.036), (.0850, -.032), (.0855, -.008), (.0835, -.004), (.0775, -.004), (.0755, -.008), (.0745, -.022), (0, -.018)], (0, 0, 0), t, 'z', 28); d = lathe([(.0752, -.022), (.05, -.015), (0, -.011)], (0, 0, 0), so, 'z', 20); lumps(d, .012, .003)
    def green(n, c, r, m, k): return n.mix(n.mul(k['cavity'], .8), c, lin('#1f4630')), r, m
    g = surface('skin', color='#5a8a55', rough=.5, bump=.2, wear=.3, worn='#a9b878', worn_metal=0, worn_rough=.6, dirt=.2, scratch=.1, coat=green); sp = paper(color='#e9dcb8', wear=0, dirt=0); wool = cloth(color='#e4dcc4', tex=None, dirt=0); A = []
    def stem(P, rad, ribs, per):
        P = [Vector(p) for p in P]; rings = []; n = ribs * per
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); q = Vector((0, 0, 1)).rotation_difference(t); rings.append([p + q @ Vector((cos(a), sin(a), 0)) * rad[i] * (1 + .13 * cos(a * ribs)) for a in [j / n * TAU for j in range(n)]])
            if 0 < i < len(P) - 1:
                for j in range(ribs): a = (j + .0) / ribs * TAU; o = (q @ Vector((cos(a), sin(a), 0))); A.append((p + o * rad[i] * 1.13, (o + t * (.35 if rad[i] > .02 else .1)).normalized()))
        loft(rings, g, 75)
    stem([(0, 0, z) for z in (-.02, .005, .032, .059, .086, .113, .138, .160, .176, .186, .190)], [.040, .043, .0455, .047, .047, .0455, .043, .037, .027, .015, .006], 10, 4); stem([(.032, 0, .050), (.056, .002, .054), (.071, .003, .070), (.077, .002, .092), (.079, .001, .114), (.079, 0, .134), (.0785, 0, .148), (.078, 0, .154)], [.016, .0175, .0185, .0190, .0185, .0165, .0110, .004], 7, 3); stem([(-.032, 0, .012), (-.054, -.004, .017), (-.067, -.006, .032), (-.071, -.006, .054), (-.072, -.006, .076), (-.071, -.005, .090), (-.070, -.005, .096)], [.015, .0165, .0175, .0178, .0165, .0110, .004], 7, 3)
    rn = np.random.default_rng(2)
    for i, (p, o) in enumerate(A):
        with detail(): ball(.0022, p - o * .0006, wool, seg=8, rings=5)
        if i % 2 or p.y > .03 and i % 4: continue
        v = (o + Vector(rn.normal(0, .35, 3))).normalized(); s = cyl(.0011, .012, (0, 0, .006), sp, 'z', 3, 0, top=.0001); moved(Matrix.Translation(p - o * .001) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4(), s)
    pk = surface('petal', color='#d8517f', rough=.6, wear=.3, worn='#f3a9c0', worn_metal=0, dirt=0, scratch=0, bump=.1)
    for k, (n, l, tilt) in enumerate(((8, .022, 58), (6, .017, 30))):
        for i in range(n): s = slab([(-.002, 0), (.002, 0), (.0062, l * .6), (.003, l * .95), (0, l), (-.003, l * .95), (-.0062, l * .6)], .0014, (0, 0, 0), pk, 'y', 0); moved(Matrix.Translation((.004, 0, .188)) @ Matrix.Rotation(i / n * TAU + k * .4, 4, 'Z') @ Matrix.Rotation(math.radians(-tilt), 4, 'X'), s)
    ball(.0045, (.004, 0, .193), paint(color='#e8b93c', wear=0), seg=8, rings=5)
    finish('cactuspot', tris=1450, tex=256, q=72)


@thing
def looroll():
    def layers(n, c, r, m, k): v, p = place(n, 'x', 'y', 1, 1); d = n.math('SQRT', n.add(n.mul(p['x'], p['x']), n.mul(p['y'], p['y']))); s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Normal']); a = n.math('SINE', n.mul(n.add(d, n.mul(k['mid'], .0012)), 4200.)); return n.mix(n.mul(n.mul(n.step(a, .2, .9), n.step(n.math('ABSOLUTE', s.outputs[2]), .7, .9)), .30), c, lin('#a89d88')), r, m
    p = paper(color='#e9e5d9', wear=.1, worn='#f5f1e6', dirt=.05, blotch=.12, bump=.5, coat=layers); c = card(color='#9a7348')
    o = lathe([(.0195, -.0495), (.044, -.0505), (.0515, -.049), (.0528, -.045), (.0530, -.015), (.0524, .015), (.0530, .044), (.0518, .0485), (.044, .0495), (.0195, .0485)], (0, 0, 0), p, 'z', 32, 50); warp(o, lambda v: Vector((v.x * (1 + .018 * sin(math.atan2(v.y, v.x) * 2 + 1)), v.y * (1 - .020 * cos(math.atan2(v.y, v.x) * 3)), v.z + .0012 * sin(v.x * 70))))
    lathe([(.0200, -.052), (.0200, .0505), (.0182, .0505), (.0182, -.052), (.0200, -.052)], (0, 0, 0), c, 'z', 20)
    def path(t): return (lambda a: Vector((.0545 * cos(a), .0545 * sin(a), 0)))(.9 - t * .9 / .45) if t < .45 else Vector((.0545 + .010 * (t - .45) ** 2 * 2, -(t - .45) * .118, 0))
    n = 12; s = loft([[path(i / n) + Vector((0, 0, z + .002 * sin(i * 1.1) * (abs(z) > .04))) + Vector((d, 0, 0)) for z, d in ((-.048, 0), (0, 0), (.048, 0), (.048, .0011), (0, .0011), (-.048, .0011))] for i in range(n + 1)], p, 60)
    with detail():
        for a in range(0, 360, 12):
            for z in range(-4, 5): b = math.radians(a + (z % 2) * 6); ball(.0021, (.0528 * cos(b), .0528 * sin(b), z * .0098), p, (1, 1, 1.4), 8, 5)
        for i in range(14): boxy((.0008, .0008, .0035), (.0557, -.024, -.045 + i * .0069), c, r=0)
    finish('looroll', tris=440, tex=256, q=74, ao=.25)


@thing
def scrapplate():
    def coat(n, c, r, m, k): p = n.step(n.add(n.noise(.11, 3., 8., .68), n.mul(k['edge'], .06)), .56, .60); q = n.step(n.add(n.noise(.11, 3., 8., .68), n.mul(k['edge'], .06)), .53, .55); c = n.mix(q, n.mix(n.step(k['fine'], .3, .7), lin('#5f9088'), lin('#86aea2')), lin('#8a5a42')); return n.mix(p, c, n.mix(n.step(k['mid'], .35, .6), lin('#6b3517'), lin('#8d8a84'))), n.lerp(p, .55, .8), n.mul(p, .35)
    t = surface('door', rough=.5, metal=.0, bump=.5, wear=.1, wear_width=.0007, worn='#a5a29b', rust=.25, dirt=.45, scratch=.6, coat=coat); st = steel(color='#8d8b86', rust=.4, dirt=.5)
    e = [(-.200, -.150), (-.110, -.156), (-.040, -.161), (-.020, -.140), (-.012, -.164), (.060, -.166), (.122, -.170), (.150, -.128), (.186, -.090), (.176, -.066), (.211, -.040), (.200, .030), (.184, .096), (.170, .140), (.080, .147), (.030, .153), (.018, .128), (.004, .158), (-.050, .160), (-.088, .134), (-.120, .112), (-.160, .116), (-.211, .120), (-.206, .040), (-.196, .010), (-.207, -.060)]
    p = boxy((.44, .36, .0030), (0, 0, 0), t, r=0, cut=17); cut(p, slab([(x, y) for x, y in e], .05, (0, 0, 0), None, 'z', 0, 1), how='INTERSECT'); cut(p, *[cyl(r, .1, (x, y, 0), None, 'z', 14, 0) for x, y, r in ((.130, .090, .009), (-.160, -.030, .013))])
    def bend(v): z = .004 * math.exp(-((v.y - .055 + v.x * .08) / .010) ** 2) + .0075 * max(0, (v.x + v.y * .5 - .165) / .05) ** 1.5 + .006 * max(0, (-v.x - v.y * .7 - .17) / .06) ** 1.4 - .005 * math.exp(-((v.x + .05) ** 2 + (v.y + .06) ** 2) / .0022) + .0014 * nz.noise(v * 22); return Vector((v.x, v.y, v.z + z))
    warp(p, bend); put(p, None)
    r = boxy((.022, .215, .0065), (.045, -.030, .0040), st, (0, 0, 26), .0018); [bolt(bend(Vector((x, y, .0015))), 'z', .0075, steel(rust=.6)) for x, y in ((-.150, .085), (.125, -.105), (-.165, -.115))]
    with detail(): [cyl(.0045, .0015, (.045 - .438 * d, -.030 + .899 * d, .0075), st, 'z', 12, .0006) for d in (-.09, -.03, .03, .09)]
    finish('scrapplate', tris=800, tex=288, q=74)


@thing
def wirecoil():
    cu = copper(color='#b5622f', wear=.3, dirt=.4, rough=.3); tp = cloth(color='#34312e', tex=None, dirt=.2, wear=0); R, a, b = .0945, .0135, .0345; rn = np.random.default_rng(6)
    wob = lambda t: (R + .002 * sin(2 * t + 1) + .0012 * sin(5 * t), .0016 * sin(3 * t)); sec = lambda t, q, d=0.: (lambda w: Vector(((w[0] + (a + d) * cos(q)) * cos(t), (w[0] + (a + d) * cos(q)) * sin(t), w[1] + (b + d) * math.copysign(abs(sin(q)) ** .85, sin(q)))))(wob(t))
    loft([[sec(i / 36 * TAU, j / 12 * TAU) for j in range(12)] for i in range(36)], copper(color='#5a2c16', dirt=.8), 60, closed=True)
    with detail():
        for j in range(25): q = j / 25 * TAU; f, g = rn.uniform(0, 6), rn.uniform(.02, .07); tube([sec(i / 40 * TAU, q + g * sin(i / 40 * TAU * 2 + f), .0002) for i in range(40)], .0034, cu, 8, 2, closed=True)
    for t0, q0, l in ((.4, 1.1, 1.9), (3.1, 2.2, 1.6), (4.7, .2, 1.5)): tube([sec(t0 + l * i / 7, q0 + .5 * sin(i * .6), .0028 + .0022 * sin(i / 7 * PI)) for i in range(8)], .0029, cu, 6, 2)      # a few turns have come loose
    tube([sec(5.3, .3, .002), sec(5.55, .35, .006), sec(5.8, .5, .013), sec(5.95, .9, .020)], .0029, cu, 6, 3)
    for t0 in (.15, 2.25, 4.3): loft([[sec(t, j / 12 * TAU, .0042 + (.0008 if k in (1, 2) else -.0012)) for j in range(12)] for k, t in enumerate((t0 - .10, t0 - .09, t0 + .09, t0 + .10))], tp, 50, caps=False)
    finish('wirecoil', tris=850, tex=256, q=72, cage=.004)


@thing
def goldbrick():
    lead = '#77767a'
    def coat(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); x, y, z = s.outputs; near = n.sub(.62, n.mul(n.math('SQRT', n.add(n.add(n.math('POWER', n.sub(x, .088), 2.), n.math('POWER', n.add(y, .036), 2.)), n.math('POWER', n.sub(z, .020), 2.))), 9.)); q = n.step(n.add(n.add(near, n.mul(n.sub(n.noise(.018, 3., 7., .7), .5), 1.1)), n.mul(k['edge'], .16)), .46, .49); return n.mix(q, c, n.mix(k['fine'], lin('#4f4e52'), lin('#99989c'))), n.lerp(q, r, .7), n.lerp(q, m, .35)      # gold paint, and what is under it
    g = surface('gold', color='#cf9a2e', rough=.30, metal=.92, bump=.35, wear=.12, worn=lead, worn_metal=.4, worn_rough=.7, dirt=.35, dirt_color='#3a2608', scratch=.5, blotch=.2, coat=coat)
    b = boxy((.194, .087, .070), (0, 0, 0), g, r=0, cut=9)
    def cast(p): k = 1 - (p.z + .035) / .070; q = (.84 + .16 * k, .70 + .30 * k); r = max(abs(p.x) / .097, abs(p.y) / .0435); d = -.0022 * max(0, 1 - r ** 6) * (p.z > .034) + .0006 * nz.noise(p * 45); return Vector((p.x * q[0], p.y * q[1], p.z + d))
    warp(b, cast); bevel(b, .0055, 3, 40)
    with detail():
        for x, y, w, h in ((0, .0215, .118, .0016), (0, -.0215, .118, .0016), (-.059, 0, .0016, .043), (.059, 0, .0016, .043)): boxy((w, h, .0016), (x, y, .0334), g, r=.0004)
        ik = brass(color='#6b4712', rough=.6, wear=0); text('GOLD*', .032, (0, .0045, .0332), ik, 'z', .0011, bold=.0008, font='C:/Windows/Fonts/georgiab.ttf'); text('*paint', .0115, (.032, -.0145, .0332), ik, 'z', .0009, bold=.0002, font='C:/Windows/Fonts/georgiab.ttf'); text('No. 1 of 1', .0075, (-.026, -.0145, .0332), ik, 'z', .0009, bold=.0002)
    finish('goldbrick', tris=420, tex=256, q=76)


@thing
def oddcube():
    # cut from one block with a care nobody has. The light in it comes from looks/household.js: it never goes out
    m = surface('block', color='#23272b', rough=.30, metal=.85, bump=.03, soft=.0006, wear=.06, worn='#7d8488', dirt=.10, scratch=.12, blotch=.10); d = surface('well', color='#0c0e10', rough=.22, metal=.6, bump=0, soft=0, wear=0, dirt=0, scratch=0, blotch=0); s = steel(color='#8f979b', wear=0, dirt=.05, scratch=0, blotch=0); H = .0585; cu = []
    faces = [Matrix.Rotation(math.radians(a), 4, x) for x, a in (('X', 0), ('X', 90), ('X', -90), ('Y', 90), ('Y', -90))]
    b = boxy((H * 2,) * 3, (0, 0, 0), m, r=.0022, seg=2)
    for M in faces: cu += moved(M, lathe([(.0300, H + .01), (.0300, H - .0045), (.0258, H - .0045), (.0258, H + .01), (.0300, H + .01)], (0, 0, 0), d, 'z', 32)); cu += moved(M, lathe([(0, H - .0085), (.0060, H - .0065), (.0105, H + .0005), (.0105, H + .01), (0, H + .01)], (0, 0, 0), d, 'z', 20))
    cut(b, *cu); cut(b, *[(lambda o: o)(slab([(-.07, -.07), (.07, -.07), (.07, .07), (-.07, .07)], .0014, (0, 0, .0385), d, 'z', 0, 1, holes=[[(-.0545, -.0545), (.0545, -.0545), (.0545, .0545), (-.0545, .0545)]]))])      # one seam all the way round
    for M in faces: moved(M, ball(.0052, (0, 0, H - .0040), bakelite(color='#050607', wear=0, dirt=0, dust=0, rough=.06), seg=12, rings=7))
    with detail():
        for f, M in enumerate(faces):
            l = [torus(r, .0003, (0, 0, H + .0001), s, 'z', 64, 6) for r in (.0335, .0215, .0145)]
            for i in range(48): a = i * TAU / 48; k = 1 if i % 6 else 2.6; l.append(boxy((.0012 * k, .0004, .0004), (cos(a) * (.0350 + .0006 * k), sin(a) * (.0350 + .0006 * k), H + .0001), s, (0, 0, math.degrees(a)), 0))
            for q in range(4):
                for j in range(3 + (f * 3 + q * 5) % 6): a = q * PI / 2 + PI / 4; l.append(cyl(.0007, .0004, (cos(a) * .0665 - sin(a) * (j - 3) * .0024, sin(a) * .0665 + cos(a) * (j - 3) * .0024, H + .0001), s, 'z', 8, 0))
            moved(M, *l)
        for i, x in enumerate((-.020, -.0165, -.0140, -.0085, -.0070)): boxy((.0007, .0005, .006 + .003 * (i % 3)), (x, -H - .0001, .0395), steel(color='#c8ccce', dirt=0), (0, 14 - i * 5, 0), 0)      # somebody tried to open it
    finish('oddcube', tris=1100, tex=288, q=76, cage=.002, sharp=30)


run()
