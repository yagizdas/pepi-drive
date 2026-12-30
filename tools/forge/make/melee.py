import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Things to hit with. All stand upright, the hand closes round the origin (game y = .06, the left one at .20), the side that hits looks to the game's +z (Blender -y).
from mathutils import noise as nz
rnd = lambda *a: (sin(sum(v * k for v, k in zip(a, (127.1, 311.7, 74.7, 269.5))) + 1.3) * 43758.5453) % 1.


# ------------------------------------------------------------------ shapes this family needs
def _curve(xs, ys, mono):
    """a smooth line through the points; mono: never past them"""
    xs, ys = np.array(xs, float), np.array(ys, float); h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1): m[i] = (0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])) if mono else (d[i - 1] * h[i] + d[i] * h[i - 1]) / (h[i - 1] + h[i])
    def f(x): i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)); t = (x - xs[i]) / h[i]; return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (3 * t * t - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]
    return f


def loft(secs, mat, seg=18, sub=4, f=None, smooth=40, turn=0., caps=True):
    """a skin over cross-sections (x, y, z, half width along x, half width across, power): power 2 is an oval, 4 a rounded rectangle, 8 nearly a box. The path should stay in the y-z plane.
    sub: rings between two sections (1: straight). f(angle, height) -> factor of the radius"""
    q = [(*s, 2)[:6] for s in secs]; s = [0.]
    for a, b in zip(q, q[1:]): s.append(s[-1] + math.dist(a[:3], b[:3]) + .5 * (abs(a[3] - b[3]) + abs(a[4] - b[4])) + 1e-6)
    F = [_curve(s, [a[i] for a in q], i > 2) for i in range(6)] if sub > 1 else [lambda x, i=i: float(np.interp(x, s, [a[i] for a in q])) for i in range(6)]
    T = [a + (b - a) * i / sub for a, b in zip(s, s[1:]) for i in range(sub)] + [s[-1]]; R = [[g(t) for g in F] for t in T]; C = [Vector(r[:3]) for r in R]; bm = bmesh.new(); rings = []; t0 = None; D = []
    for i in range(len(C)): d = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]; D.append(d.normalized() if d.length > 2e-5 else None)
    first = next(d for d in D if d); D = [d or None for d in D]
    for i, d in enumerate(D):
        t0 = d or t0 or first; U = Vector((1, 0, 0)); U = (U - t0 * U.dot(t0)).normalized(); W = t0.cross(U); a, b, p = R[i][3:]; l = []
        for j in range(seg): w = (j + turn) / seg * TAU; c, k = cos(w), sin(w); m = f(w, C[i].z) if f else 1; l.append(bm.verts.new(C[i] + U * (a * m * math.copysign(abs(c) ** (2 / p), c)) + W * (b * m * math.copysign(abs(k) ** (2 / p), k))))
        rings.append(l)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    if caps: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return _obj(bm, mat, (0, 0, 0), (0, 0, 0), smooth)


from forge import _obj


class Skin:
    """feels its way round an upright thing: at(angle, z, off) is the point `off` above its surface"""
    def __init__(s, *obs):
        P, F = [], []
        for o in obs: apply(o); n = len(P); P += [v.co.copy() for v in o.data.vertices]; F += [[i + n for i in p.vertices] for p in o.data.polygons]
        s.t = BVHTree.FromPolygons(P, F); s.c = {}
    def mid(s, z):
        k = round(z, 3)
        if k not in s.c:
            c = Vector((0, 0, z))
            for _ in range(2):
                l = [s.t.ray_cast(c + d * .3, -d)[0] for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)))]
                if all(l): c = Vector(((l[0].x + l[1].x) / 2, (l[2].y + l[3].y) / 2, z))
            s.c[k] = c
        return s.c[k]
    def at(s, a, z, off=0.):
        c = s.mid(z).copy(); c.z = z; d = Vector((cos(a), sin(a), 0)); h = s.t.ray_cast(c + d * .3, -d)[0]; return (h or c + d * .01) + d * off


def sleeve(k, z0, z1, off, mat, seg=18, step=.012, ends=True):
    """a skin `off` above the surface, from z0 to z1"""
    n = max(2, round((z1 - z0) / step)); bm = bmesh.new(); Z = [(z0, .0)] * ends + [(z0 + (z1 - z0) * i / n, off) for i in range(n + 1)] + [(z1, .0)] * ends; R = [[bm.verts.new(k.at(j / seg * TAU, z, o)) for j in range(seg)] for z, o in Z]
    for a, b in zip(R, R[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    return _obj(bm, mat, (0, 0, 0), (0, 0, 0), 50)


def tape(k, z0, z1, mat, w=.019, lap=.62, th=.0011, seed=0, base=.0012, tail=0., n=28, wob=.0016, edge=None):
    """wound from z0 up to z1 in turns that overlap. k: Skin. lap: how much of its width each turn climbs (over 1: gaps between them, then nothing lies under it). tail: angle at which the loose end sticks out, 0 none"""
    if lap < 1: sleeve(k, z0, z1, base, mat)
    else: base = 0
    pitch = w * lap; turns = max(1., (z1 - z0 - w) / pitch); m = int(turns * n); bm = bmesh.new(); rows = []
    for i in range(m + 1):
        a = i / n * TAU; z = z0 + pitch * i / n; j = wob * (nz.noise(Vector((i / n * 2.3, seed * 5.1, 0)))); l = []
        for v, o in ((0, -.0006), (0, th * 1.15), (.08, th * 1.35), (.45, th * .95), (.9, th * .35), (1, th * .1 if lap < 1 else th * 1.1), *([(1, -.0006)] if lap > 1 else [])): l.append(bm.verts.new(k.at(a + seed, min(z1, z + v * w + j), base + max(-.0006, o + (0 if o < 0 else .0003 * nz.noise(Vector((i / n * 7, v * 2, seed + 9))))))))
        rows.append(l)
    for a, b in zip(rows, rows[1:]):
        for q in range(len(a) - 1): bm.faces.new((a[q], b[q], b[q + 1], a[q + 1])).material_index = q < 2

    with detail(): r = _obj(bm, mat, (0, 0, 0), (0, 0, 0), 32); r.data.materials.append(edge or friction(color='#1c1813'))
    if tail:
        e = turns * TAU + seed; p = [k.at(e + t, z1 - w * .5 - .002, base + th + o) for t, o in ((-.5, -.0004), (0, .0006), (tail * .5, .004), (tail, .011))]; bm = bmesh.new(); g = [[bm.verts.new(c + Vector((0, 0, s * w * .5 * q))) for s in (-1, 1)] for c, q in zip(p, (1, 1, .96, .9))]
        for a, b in zip(g, g[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
        solid(_obj(bm, mat, (0, 0, 0), (0, 0, 0), 60), .0012)
    return r


def cord(k, z0, z1, rad, mat, n=16, gap=1.02, seed=0):
    """thin wire or string wound tight, only in the picture"""
    t = (z1 - z0) / (rad * 2 * gap)
    with detail(): return tube([k.at(i / n * TAU + seed, z0 + rad * 2 * gap * i / n, rad * .55) for i in range(int(t * n) + 1)], rad, mat, 6, smooth=False)


def weld(pts, rad, mat, flat=.6, seed=0):
    """a bead of weld along the points: one flat drop over the other"""
    P = [Vector(p) for p in pts]; L = [0.]; [L.append(L[-1] + (b - a).length) for a, b in zip(P, P[1:])]; n = max(2, int(L[-1] / (rad * .62)))
    with detail():
        for i in range(n + 1):
            s = L[-1] * i / n; j = max(0, min(len(P) - 2, int(np.searchsorted(L, s)) - 1)); p = P[j].lerp(P[j + 1], (s - L[j]) / max(1e-6, L[j + 1] - L[j])); q = rad * (.85 + .3 * rnd(i, seed)); ball(q, p + Vector((rnd(i, 1 + seed) - .5, rnd(i, 2 + seed) - .5, rnd(i, 3 + seed) - .5)) * rad * .25, mat, (1, 1, flat if flat < 1 else 1), 10, 6)


def clip(k, z, mat, a=0., h=.010, seg=20):
    """a jubilee clip: the band and, at angle a, the housing with its screw"""
    sleeve(k, z - h / 2, z + h / 2, .0011, mat, seg, h); c = k.mid(z); p = k.at(a, z); r = (p - c).length; d = math.degrees(a); u = Vector((cos(a), sin(a), 0)); t = Vector((-sin(a), cos(a), 0))
    boxy((.0075, .013, h * 1.05), c + u * (r + .0045), mat, (0, 0, d), .0015, 1); cyl(.0036, .021, c + u * (r + .0052) + t * .003, mat, rot=(-90, 0, d), seg=10, r=.0006, bseg=1); cyl(.0046, .005, c + u * (r + .0052) + t * .0135, mat, rot=(-90, 0, d), seg=6, r=.0005, bseg=1)
    with detail(): boxy((.0013, .002, .008), c + u * (r + .0052) + t * .0158, darksteel(wear=0), (0, 0, d), 0); [boxy((.0012, .0016, h * .55), k.at(a + .45 + i * .16, z, .0011), darksteel(wear=0), (0, 0, math.degrees(a + .45 + i * .16)), 0) for i in range(12)]


def loose(o, pick):
    """keeps the separate pieces of a scan of which pick(lowest corner, highest corner) says so"""
    bm = bmesh.new(); bm.from_mesh(o.data); left = set(bm.verts); out = []
    while left:
        s = [left.pop()]; g = list(s)
        while s:
            for e in s.pop().link_edges:
                for w in e.verts:
                    if w in left: left.remove(w); s.append(w); g.append(w)
        P = np.array([v.co for v in g])
        if not pick(P.min(0), P.max(0)): out += g
    bmesh.ops.delete(bm, geom=out, context='VERTS'); bm.to_mesh(o.data); bm.free(); o['uvkeep'] = False; return o


def bare(axis, lo, hi, color='#a9a8a3', rough=.3, metal=.95, ragged=.6, more=None):
    """for coat=: from lo to hi (metres along the axis) the paint gives way to this. lo > hi: the other way round"""
    def f(n, c, r, met, m):
        p = n.new('ShaderNodeSeparateXYZ'); n.put(p.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); a, b = min(lo, hi), max(lo, hi); q = n.add(p.outputs['xyz'.index(axis)], n.mul(n.add(n.sub(m['mid'], .5), n.mul(n.sub(m['fine'], .5), .4)), ragged * (b - a) * 3)); k = n.step(q, a, b, *((0., 1.) if lo < hi else (1., 0.)))
        k = n.mul(k, n.sub(1., n.mul(m['dirt'], .5))) if 'dirt' in m else k; c, r, met = n.mix(k, c, n.mix(1., lin(color), n.step(m['fine'], .3, .7, .7, 1.2), 'MULTIPLY')), n.lerp(k, r, rough), n.lerp(k, met, metal); return more(n, c, r, met, m) if more else (c, r, met)
    return f


def chips(amount=.5, color='#77726a', metal=.7, rough=.45, rim='#54301c', size=.022, more=None, thin=0):
    """for coat=: paint knocked off in flakes, down to the metal, a rusty line round each. thin: for sheets, which would count as all edge"""
    def f(n, c, r, met, m):
        q = n.add(n.add(n.noise(size, 47.3 + amount, 8., .72), n.mul(n.sub(m['big'], .5), .55)), n.mul(m['edge'], 0. if thin else .22)); t = .76 - .24 * amount; a, b = n.step(q, t - .022, t - .008), n.step(q, t, t + .012)
        c = n.mix(b, n.mix(n.mul(a, .8), c, lin(rim)), n.mix(1., lin(color), n.step(m['fine'], .3, .7, .55, 1.25), 'MULTIPLY')); r = n.lerp(b, n.lerp(a, r, .85), rough); met = n.lerp(b, n.lerp(a, met, 0.), metal); return more(n, c, r, met, m) if more else (c, r, met)
    return f


def hide(o, pick):
    """without the corners for which pick(co) is true"""
    apply(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if pick(v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o


ash = lambda **k: timber(**{**dict(color='#c99a5e', grain='z', own=.08, size=.30, dirt=.4, wear=.25, worn='#caa46c', bump=.35, contrast=.8), **k})
friction = lambda **k: rubber(**{**dict(color='#2b2822', rough=.8, dust=.15, wear=0., bump=.25), **k})
clothtape = lambda c, **k: cloth(**{**dict(color=c, size=.05, bump=.35, dirt=.5, wear=0., own=.05), **k})


# ------------------------------------------------------------------ the things
@thing
def bat():
    wd = ash(color='#ffc27a', dirt=.06, wear=.05, blotch=.06, rough=.42, own=0., contrast=.6); red = paint(color='#a8372a', wear=0., rough=.5, coat=chips(.3, '#c99a5e', 0., .7, '#9a7040', thin=1))
    a = lathe([(0, -.170), (.0200, -.170), (.0262, -.167), (.0285, -.160), (.0280, -.152), (.0225, -.144), (.0165, -.134), (.0142, -.115), (.0136, -.05), (.0140, .05), (.0155, .15), (.0190, .25), (.0245, .35), (.0305, .46), (.0340, .56), (.0350, .64), (.0346, .72), (.0325, .748), (.0270, .761), (.0170, .7655), (0, .7665)], (0, 0, 0), wd, seg=26); k = Skin(a)
    for z in (.420, .452): sleeve(k, z - .006, z + .006, .0004, red, 24, .012, False)
    tape(k, -.118, .135, clothtape('#3d6a96'), seed=1, tail=.55); finish('bat', tris=900, tex=384)


@thing
def sledge():
    st = steel(dirt=.4)
    h = loft([(0, 0, -.160, .010, .014), (0, 0, -.156, .0165, .0205), (0, 0, -.135, .0180, .0225), (0, 0, -.05, .0160, .0205), (0, 0, .10, .0155, .0195), (0, 0, .30, .0165, .0215), (0, 0, .55, .0180, .0235), (0, 0, .685, .0185, .0240), (0, 0, .794, .0180, .0230), (0, 0, .801, .0160, .0210)], ash(), 20)
    a = loose(scan('sledgehammer_01', rot=(0, 0, 90), k=1.10, at=(0, 0, .243), bright=1.35), lambda lo, hi: lo[2] > .65); k = Skin(h); tape(k, -.135, .125, friction(), seed=2, tail=.5)
    with detail(): boxy((.0035, .030, .004), (0, 0, .8005), st, r=.0005); boxy((.026, .0014, .003), (0, .006, .8005), darksteel(), r=0)
    finish('sledge', tris=1300, tex=448)


@thing
def spade():
    scan('rusted_spade_01', rot=(180, 0, 0), fit=('z', 1.165), at=(0, 0, .3745), bright=1.35); finish('spade', tris=1500, tex=448)


@thing
def plunger():
    a = scan('plunger', rot=(180, 0, 0), k=1.14, at=(0, 0, .285), bright=1.15); m = np.array([v.co for v in a.data.vertices]); top = m[:, 2].max(); low = m[:, 2].min(); neck = top - .118; s = (neck + .160) / (neck - low)       # the stick is made longer, the cup stays
    warp(a, lambda v: Vector((v.x, v.y, neck + (v.z - neck) * s)) if v.z < neck else v); finish('plunger', tris=1100, tex=384)


@thing
def prybar():
    p = paint(color='#3f6d8c', wear=.55, worn='#8f8b82', rust=.22, dirt=.45, coat=chips(.55, more=bare('y', -.125, -.150, ragged=.2, more=bare('z', -.13, -.165, color='#9b9890', ragged=.25)))); r = .0118
    o = loft([(0, .004, -.191, .0195, .0010, 5), (0, .0035, -.180, .0195, .0022, 5), (0, .001, -.150, .0170, .0060, 3), (0, 0, -.112, r, r), (0, 0, .0, r, r), (0, 0, .22, r, r), (0, 0, .42, r, r), (0, -.003, .490, r, r), (0, -.018, .545, r, r), (0, -.047, .578, r * 1.05, r * .98), (0, -.083, .583, .0145, .0095, 2.5), (0, -.118, .563, .0200, .0058, 3.5), (0, -.146, .534, .0235, .0026, 5), (0, -.155, .522, .0235, .0008, 5)], p, 6, 5, smooth=30); bevel(o, .0016, 2, 28)
    cut(o, slab([(-.0085, -.02), (.0085, -.02), (.0012, .046), (-.0012, .046)], .05, (0, -.152, .526), None, rot=(-35, 0, 0), r=0)); k = Skin(o); tape(k, -.092, .098, rubber(color='#c4952a', wear=0., rough=.6, dirt=.6, dust=.1), seed=3, tail=.5); finish('prybar', tris=1100, tex=384)


@thing
def fireaxe():
    red = paint(color='#96281d', wear=.3, worn='#a4774a', worn_metal=0., worn_rough=.75, dirt=.5, scratch=.5, coat=chips(.35, '#9a7048', 0., .75, '#5e3a22', more=bare('z', .20, .0, color='#94704a', rough=.7, metal=0., ragged=.5))); hd = paint(color='#96281d', wear=.5, dirt=.5, rust=.15, coat=chips(.45, more=bare('y', -.128, -.140, color='#c2c1bc', rough=.22, ragged=.12)))
    h = loft([(0, .012, -.140, .012, .016), (0, .012, -.135, .0170, .0230), (0, .010, -.110, .0180, .0255), (0, .004, -.060, .0155, .0205), (0, -.001, .02, .0148, .0190), (0, -.003, .18, .0150, .0195), (0, .001, .38, .0158, .0215), (0, .002, .55, .0165, .0255), (0, .001, .675, .0160, .0255, 2.4), (0, .001, .688, .0140, .0235, 2.4)], red, 18)
    # the head: eye, cheeks thinning out to the edge, at the back a spike with four sides
    b = loft([(0, .030, .620, .0215, .031, 5), (0, .024, .620, .0245, .034, 5), (0, .0, .620, .0265, .035, 6), (0, -.026, .620, .0235, .034, 6), (0, -.050, .621, .0135, .036, 6), (0, -.085, .622, .0085, .049, 7), (0, -.120, .621, .0058, .068, 8), (0, -.150, .619, .0032, .088, 8), (0, -.163, .618, .0004, .092, 8)], hd, 28, 4); warp(b, lambda v: Vector((v.x, v.y - (.024 * (1 - ((v.z - .619) / .092) ** 2) if v.y < -.05 else 0) * min(1, max(0, (-v.y - .05) / .10)), v.z)))
    s = loft([(0, .020, .622, .0185, .0250, 5), (0, .040, .622, .0150, .0190, 4), (0, .070, .619, .0115, .0135, 4), (0, .110, .611, .0072, .0082, 4), (0, .150, .600, .0028, .0030, 4), (0, .160, .597, .0006, .0006, 4)], paint(color='#96281d', wear=.5, dirt=.5, rust=.15, coat=chips(.45, more=bare('y', .10, .125, ragged=.2))), 12, 3)
    with detail(): boxy((.004, .040, .004), (0, .001, .6875), steel(), r=.0005); cyl(.0042, .003, (.0262, .004, .640), steel(), 'x', 12, .001); cyl(.0042, .003, (-.0262, .004, .640), steel(), 'x', 12, .001)
    k = Skin(h); tape(k, -.095, -.02, friction(), seed=4); finish('fireaxe', tris=1400, tex=448)


def pipe(secs, wall, mat, seg=18, sub=4, inner=None):
    """an open tube: loft() with a wall"""
    o = loft(secs, mat, seg, sub, caps=False)
    if inner: o.data.materials.append(inner)
    m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = wall; m.offset = -1; m.material_offset = 1 if inner else 0; return apply(o)


@thing
def bumperclub():
    ch = chrome(color='#d2d5d8', rust=0., dirt=.22, wear=0., scratch=.35, coat=chips(.16, '#6b4326', .1, .85, '#3f2413', .03, thin=1)); st = steel(color='#84817a', rust=-.45, dirt=.6, wear=0.); inn = steel(color='#6a6058', rust=-.25, metal=.4, rough=.8, wear=0.); y0 = -.010
    pipe([(0, 0, -.124, .0165, .0165), (0, 0, .0, .0165, .0165), (0, 0, .235, .0165, .0165), (0, -.004, .262, .0185, .0110, 3), (0, -.0125, .290, .0225, .0052, 5), (0, -.0135, .330, .0225, .0050, 6), (0, -.0135, .418, .0225, .0050, 6), (0, -.0135, .424, .0190, .0046, 5)], .0025, st, 18, 3)
    # the piece of bumper: a pressed sheet, seen along it like a flat C with a crease in the middle
    pro = [(-.0500, -.024), (-.0500, -.012), (-.0465, -.001), (-.036, .0085), (-.022, .0125), (-.010, .0130), (-.0045, .0100), (.0045, .0100), (.010, .0130), (.022, .0125), (.036, .0085), (.0465, -.001), (.0500, -.012), (.0500, -.024)]
    path = [(y0, .24), (y0, .34), (y0 - .003, .46), (y0 - .005, .58), (y0 - .003, .68), (y0 + .004, .76), (y0 + .020, .825), (y0 + .046, .872), (y0 + .078, .900)]; s = [0.]
    for a, b in zip(path, path[1:]): s.append(s[-1] + math.dist(a, b))
    Y, Z = _curve(s, [q[0] for q in path], False), _curve(s, [q[1] for q in path], False); bm = bmesh.new(); rows = []; N = 44
    for i in range(N + 1):
        t = s[-1] * i / N; d = Vector((0, Y(t + .002) - Y(t - .002), Z(t + .002) - Z(t - .002))).normalized(); W = d.cross(Vector((1, 0, 0))); e = max(0, (t - s[-1] + .055) / .055); k = 1 - .30 * e ** 2.2; dn = .030 * e ** 3; l = []
        for x, u in pro:
            c = Vector((x * k, Y(t), Z(t))) - W * (u * (1 - .25 * e) - dn)
            if i == 0: c.z += .016 * x / .05 + .0022 * (rnd(x * 91) - .5)                                    # sawn off by hand
            c += W * (.010 * math.exp(-((t - .33) / .035) ** 2 - ((x + .028) / .026) ** 2) + .004 * math.exp(-((t - .52) / .02) ** 2 - ((x - .02) / .02) ** 2)); l.append(bm.verts.new(c))    # two dents
        rows.append(l)
    for a, b in zip(rows, rows[1:]):
        for j in range(len(pro) - 1): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    b = _obj(bm, ch, (0, 0, 0), (0, 0, 0), 60); b.data.materials.append(inn)
    if sum(p.normal.y * p.area for p in b.data.polygons) > 0: b.data.flip_normals()
    m = b.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0022; m.offset = -1; m.material_offset = 1; apply(b)
    for z in (.305, .385): ball(.0095, (0, y0 - .010, z), steel(rust=.3), (1, .5, 1), 14, 8); cyl(.013, .0022, (0, -.0075, z), st, 'y', 14, 0); cyl(.0095, .008, (0, -.003, z), st, 'y', 6, .0008, bseg=1); cyl(.0048, .008, (0, .004, z), st, 'y', 8, .0008, bseg=1)
    # the overrider with its strip of rubber
    loft([(0, y0 - .004, .600, .0500, .0290, 3), (0, y0 - .030, .600, .0515, .0290, 3), (0, y0 - .055, .600, .0480, .0245, 3), (0, y0 - .070, .600, .0410, .0180, 3), (0, y0 - .076, .600, .0310, .0110, 3)], ch, 24, 3)
    loft([(0, y0 - .070, .600, .0390, .0085, 4), (0, y0 - .079, .600, .0385, .0082, 4), (0, y0 - .083, .600, .0350, .0055, 3)], rubber(dust=.4), 16, 1)
    # turned round at the end: whoever holds it looks at the chrome, not into the hollow back
    k = Skin(pipe([(0, 0, -.124, .0165, .0165), (0, 0, .24, .0165, .0165)], .002, st, 18, 1)); tape(k, -.108, .228, clothtape('#93372a', dirt=.6), seed=5, tail=.6, w=.024, lap=.6); [apply(o).data.transform(Matrix.Rotation(PI, 4, 'Z')) for o in list(bpy.context.scene.collection.all_objects) if 'part' in o]; finish('bumperclub', tris=1500, tex=384)


@thing
def mufflermaul():
    old = dict(color='#8d8880', tex='concrete_wall_003', contrast=.5, size=.12, metal=.6, rough=.6, rust=.36, dirt=.5, wear=.2, bump=.6); m = steel(**old); bl = steel(**{**old, 'color': '#6e665c', 'rust': -.55, 'wear': 0.}); R = .0200
    pipe([(0, 0, -.120, R, R), (0, 0, .10, R, R), (0, .001, .32, R, R), (0, .006, .43, R, R), (0, .004, .50, R, R), (0, 0, .565, R, R)], .0022, bl, 18, 4)
    pipe([(0, .004, .494, R + .0028, R + .0028), (0, .001, .545, R + .0030, R + .0030), (0, 0, .576, R + .0045, R + .0045)], .002, m, 20, 2)
    # the silencer: a rolled oval drum, both lids folded over its edge
    a, b = .0860, .0740; o = loft([(0, 0, .572, .024, .024), (0, 0, .574, .050, .044, 2.2), (0, 0, .580, a - .010, b - .010, 2.3), (0, 0, .576, a - .004, b - .004, 2.3), (0, 0, .565, a - .001, b - .001, 2.3), (0, 0, .563, a + .003, b + .003, 2.3), (0, 0, .5665, a + .0055, b + .0055, 2.3), (0, 0, .5735, a + .005, b + .005, 2.3), (0, 0, .577, a, b, 2.3), *[(0, 0, z, a + .0012, b + .0012, 2.3) for z in (.60, .63, .66, .69, .72, .75, .78, .81, .84)], (0, 0, .863, a, b, 2.3), (0, 0, .8665, a + .005, b + .005, 2.3), (0, 0, .8735, a + .0055, b + .0055, 2.3), (0, 0, .877, a + .003, b + .003, 2.3), (0, 0, .875, a - .001, b - .001, 2.3), (0, 0, .864, a - .004, b - .004, 2.3), (0, 0, .860, a - .010, b - .010, 2.3), (0, 0, .866, .050, .044, 2.2), (0, 0, .868, .024, .024)], m, 36, 1, smooth=32)
    def dent(v):
        r = math.hypot(v.x, v.y)
        if r < .06 or not .58 < v.z < .86: return v
        w = math.atan2(v.y, v.x); q = 0
        for w0, z0, d, s in ((-1.9, .70, .013, .050), (.6, .78, .008, .035), (-.6, .63, .006, .03)): dw = (w - w0 + PI) % TAU - PI; q += d * math.exp(-((dw * .08) ** 2 + (v.z - z0) ** 2) / s ** 2)
        return Vector((v.x * (1 - q / r), v.y * (1 - q / r), v.z))
    warp(o, dent)
    pipe([(0, 0, .862, R + .002, R + .002), (0, 0, .900, R, R), (0, -.003, .930, R, R), (0, -.016, .958, R, R), (0, -.040, .976, R, R), (0, -.064, .984, R, R)], .0022, bl, 18, 4)
    q = lambda r, z, y=0, n=26: [(r * cos(i / n * TAU), y + r * sin(i / n * TAU), z) for i in range(n + 1)]; wm = steel(color='#7a7168', rust=.45, dirt=.5); weld(q(R + .005, .5735), .0045, wm); weld(q(R + .003, .866), .0045, wm, seed=2)
    with detail():
        boxy((.012, .0022, .272), (.018, .0742, .72), m, r=.0008)                                       # the folded seam along the back
        [cyl(.0032, .002, (.0885 * cos(w), .0765 * sin(w), z), bl, rot=(90, 0, math.degrees(w) + 90), seg=10, r=0) for w in (.35, .35 + PI) for z in (.585, .855)]
    # the clamp that holds the pipe: a U-bolt, its saddle, two nuts
    z = .522; st = steel(color='#8d8a84', rust=.35, dirt=.5); r = R + .0065; tube([(-r, .034, z), (-r, .004, z), *[(-r * cos(i / 8 * PI), .0035 - r * sin(i / 8 * PI), z) for i in range(9)], (r, .004, z), (r, .034, z)], .0034, st, 8, smooth=False)
    pl = slab([(-.036, .012), (-.024, .010), (-.019, .017), (-.010, .0245), (0, .027), (.010, .0245), (.019, .017), (.024, .010), (.036, .012), (.036, .017), (.026, .018), (.016, .028), (0, .0325), (-.016, .028), (-.026, .018), (-.036, .017)], .016, (0, .002, z), st, 'z', .0008, 1)
    for s in (-1, 1): cyl(.0072, .006, (s * r, .0225, z), st, 'y', 6, .0006, bseg=1)
    # the hanger it once hung from
    tube([(-.030, .076, .80), (-.030, .076, .835), (-.026, .086, .850), (-.014, .090, .848), (-.010, .088, .836)], .0036, wm, 8, 4); weld([(-.030, .0775, .795), (-.030, .0775, .825)], .0045, wm, seed=4)
    k = Skin(pipe([(0, 0, -.115, R, R), (0, 0, .24, R, R)], .002, m, 18, 1)); tape(k, -.098, .232, clothtape('#3b4a58', dirt=.6), seed=6, w=.026, lap=.58, tail=.5); finish('mufflermaul', tris=1500, tex=352)


@thing
def gearmace():
    g = steel(color='#77756f', tex='concrete_wall_003', contrast=.35, size=.1, rough=.45, metal=.8, rust=.40, dirt=.75, dirt_color='#17120d', wear=.45, bump=.4); st = steel(color='#8f8c86', rust=.38, dirt=.5); wm = steel(color='#8a8378', rust=.25, dirt=.4); z0 = .600; n = 22; out = []
    for i in range(n):
        a = i / n * TAU + .1; p = TAU / n; tip = .1325 - (.011 if i == 3 else .007 if i == 4 else 0)                                        # two teeth have had it
        for q, r in ((-.42, .1115), (-.27, .1135), (-.20, .121), (-.115, tip - .001), (-.09, tip), (.09, tip), (.115, tip - .001), (.20, .121), (.27, .1135), (.42, .1115)): out.append((r * cos(a + q * p), r * sin(a + q * p)))
    circ = lambda r, m=40, x=0, z=0: [(x + r * cos(-i / m * TAU), z + r * sin(-i / m * TAU)) for i in range(m)]
    slab(out, .044, (0, 0, z0), g, 'y', .0014, 1, [circ(.0935)])
    lathe([(.0960, -.0185), (.0915, -.0165), (.0880, -.0075), (.0840, -.0060), (.0450, -.0060), (.0400, -.0085), (.0370, -.0230), (.0345, -.0250), (.0150, -.0250), (.0150, .0250), (.0345, .0250), (.0370, .0230), (.0400, .0085), (.0450, .0060), (.0840, .0060), (.0880, .0075), (.0915, .0165), (.0960, .0185), (.0960, -.0185)], (0, 0, z0), g, 'y', 40)
    with detail():
        for i in range(5): a = -PI / 2 + (i + 1) / 6 * TAU; [cyl(.0145, .0012, (.064 * cos(a), s * .0062, z0 + .064 * sin(a)), darksteel(color='#0c0a08', wear=0, metal=0, rough=.95), 'y', 18, 0) for s in (-1, 1)]
    # the shaft goes through a hole in the rim up to the hub and is welded wherever it touches
    r = .0165; k0 = cyl(r, .700, (0, 0, .218), st, seg=18, r=.002); cyl(.0245, .016, (0, 0, -.120), st, seg=6, r=.0015); wr = lambda z, rr=r + .001: [(rr * cos(i / 18 * TAU), rr * sin(i / 18 * TAU), z) for i in range(19)]
    weld(wr(z0 - .1140), .0050, wm); weld(wr(-.1105), .0040, wm, seed=1)
    for s in (-1, 1):
        for x in (-1, 1): weld([(x * .0165, s * .0085, .516), (x * .0165, s * .0085, .562)], .0048, wm, seed=3 + s + x * 2)
        bolt((0, s * .0250, z0), 'y' if s > 0 else '-y', .0170, st, .015)
    k = Skin(k0); tape(k, -.100, .235, leather(wear=0., color='#6b4327', dirt=.5), w=.024, lap=1.10, th=.0022, seed=7, wob=.002, edge=leather(color='#3a2415', wear=0.)); cord(k, .236, .246, .0011, cloth(color='#8d7a56', wear=0)); cord(k, -.108, -.100, .0011, cloth(color='#8d7a56', wear=0)); finish('gearmace', tris=1500, tex=336)


@thing
def panpan():
    ir = castiron(color='#2c2a28', rust=.10, dirt=.35, metal=.5, rough=.5, wear=.4, worn='#6e6a64', bump=.35, contrast=.35); fat = castiron(color='#1d1a18', rust=0., dirt=.2, metal=.3, rough=.3, wear=0., bump=.25, contrast=.3); z0 = .440; st = steel(color='#6f6b64', rust=.25, dirt=.5)
    p = lathe([(0, .0165), (.060, .0165), (.098, .0160), (.108, .0125), (.116, .0040), (.146, -.0290), (.1500, -.0325), (.1555, -.0345), (.1600, -.0330), (.1605, -.0300), (.1570, -.0275), (.1525, -.0255), (.1210, .0090), (.1120, .0190), (.1030, .0215), (.050, .0215), (0, .0215)], (0, 0, z0), ir, 'y', 44, 50)
    warp(p, lambda v: v + Vector((math.copysign(.0075, v.x), -.0015, 0)) * math.exp(-((v.z - z0) / .020) ** 2) * min(1, max(0, (abs(v.x) - .118) / .035)) if abs(v.x) > .118 else v)       # a lip to pour on both sides
    with detail(): lathe([(.0, .0160), (.090, .0160), (.099, .0150)], (0, 0, z0), fat, 'y', 40); [torus(r, .0006, (0, .0165, z0), ir, 'y', 40, 6) for r in (.030, .050, .070)]
    # handle: a forged strap riveted to the side, pushed into a wooden grip
    loft([(0, .0232, .352, .0200, .0020, 5), (0, .0232, .346, .0235, .0024, 5), (0, .0205, .332, .0240, .0025, 5), (0, .0095, .3165, .0230, .0027, 5), (0, -.0030, .303, .0190, .0030, 5), (0, -.0075, .284, .0140, .0034, 4), (0, -.0045, .235, .0110, .0036, 4), (0, -.0010, .185, .0115, .0036, 4), (0, 0, .150, .0125, .0036, 4), (0, 0, .120, .0125, .0036, 4)], st, 14, 3)
    [ball(.0056, (x, y, z), st, (1, .7, 1), 10, 6) for x, y, z in ((-.013, .0240, .338), (.013, .0240, .338), (0, .0140, .3185))]
    with detail(): [ball(.0050, (x, y, z), st, (1, .5, 1), 10, 6) for x, y, z in ((-.013, .0150, .340), (.013, .0150, .340))]
    rd = paint(color='#8c2f22', rough=.38, wear=0., dirt=.45, scratch=.4, coat=chips(.42, '#9b7346', 0., .7, '#5e3a22'))
    h = loft([(0, 0, .1530, .0120, .0075, 2.5), (0, 0, .1500, .0150, .0100, 2.5), (0, 0, .130, .0165, .0112, 2.4), (0, 0, .070, .0178, .0122, 2.3), (0, 0, .010, .0168, .0112, 2.3), (0, 0, -.045, .0175, .0112, 2.3), (0, 0, -.066, .0165, .0100, 2.4), (0, 0, -.0770, .0110, .0070, 2.4)], rd, 18, 4)
    cut(h, cyl(.0048, .05, (0, 0, -.058), axis='y', r=0, seg=12)); torus(.0135, .0014, (0, 0, -.0665), st, 'x', 18, 6)
    with detail(): cyl(.0140, .004, (0, 0, .1535), brass(), seg=20, r=.0005); [cyl(.0036, .0008, (0, s * .0120, z), brass(), 'y', 12, .0003) for s in (-1, 1) for z in (.110, .030)]
    # the egg has been in there for a while
    def egg(r, y, mat, seed, th):
        o = lathe([(0, y - th), (r * .55, y - th * .95), (r * .85, y - th * .7), (r * .97, y - th * .3), (r, y + .001)], (.018, 0, z0 + .022), mat, 'y', 30, 80); apply(o)
        def f(v): d = Vector((v.x - .018, 0, v.z - z0 - .022)); w = math.atan2(d.z, d.x); q = 1 + .15 * nz.noise(Vector((cos(w) * 1.6, sin(w) * 1.6, seed))) + .10 * nz.noise(Vector((cos(w) * 4, sin(w) * 4, seed))); return Vector((.018 + d.x * q, v.y, z0 + .022 + d.z * q))
        return warp(o, f)
    egg(.0500, .0162, plastic(color='#8f5a22', rough=.5, wear=0., dirt=.2, scratch=0.), 3, .0018); egg(.0472, .0160, china(color='#e9e3d2', rough=.35, dirt=.08, wear=0., scratch=0., bump=.25, blotch=.15), 3, .0042); ball(.0185, (.024, .0075, z0 + .026), plastic(color='#d98a1c', rough=.18, wear=0., dirt=.05, scratch=0., blotch=.1), (1, .45, 1), 18, 10); finish('panpan', tris=1400, tex=384)


@thing
def nailplank():
    wd = timber(color='#cdb189', grain='z', size=.34, own=.0, contrast=.7, dirt=.28, wear=.3, worn='#c4a67c', bump=.7); ns = steel(color='#7d7872', rust=.5, dirt=.4, wear=.2); hole = darksteel(color='#1a130d', metal=0., rough=1., wear=0.)
    o = slab([(-.025, -.143), (.004, -.144), (.024, -.140), (.0255, -.05), (.027, .06), (.030, .140), (.041, .186), (.062, .222), (.0745, .246), (.0755, .45), (.0740, .700), (.0690, .741), (.0610, .748), (.0545, .772), (.0480, .752), (.0350, .765), (.0260, .784), (.0130, .770), (.0020, .776), (-.0150, .757), (-.0240, .764), (-.0400, .738), (-.0560, .744), (-.0720, .728), (-.0750, .50), (-.0745, .246), (-.0640, .216), (-.0440, .180), (-.0315, .140), (-.0265, .05), (-.0260, -.06)], .026, (0, 0, 0), wd, 'y', .0016, 2)
    warp(o, lambda v: v + Vector((0, .004 * sin((v.z - .1) * 4.) + .003 * (v.x / .07) ** 2, 0)))                                     # warped by the sun
    with detail():
        for x, z, l, t in ((-.030, .690, .120, 1.5), (.022, .720, .100, -1), (.050, .330, .090, 1), (-.052, .300, .070, -2), (.002, .250, .060, .5)):
            for s in (-1, 1): slab([(-.0009, -l / 2), (.0009, -l * .1), (.0012, l / 2), (-.0010, l / 2)], .001, (x, s * .0130 + .004 * sin((z - .1) * 4.), z), hole, 'y', 0, rot=(90, t, 0))
        for x, z, r in ((-.034, .555, .0085), (.040, .640, .0065)):
            for s in (-1, 1): cyl(r, .0012, (x, s * .0128 + .003, z), timber(color='#4d3019', wear=0.), 'y', 16, .0005).scale = (1, 1.5, 1)
    for i in range(9):
        x = -.045 + (i % 3) * .045 + (rnd(i, 5) - .5) * .016; z = .340 + (i // 3) * .150 + (i % 2) * .022 + (rnd(i, 6) - .5) * .02; tx, tz = (rnd(i, 1) - .5) * .30, (rnd(i, 2) - .5) * .34; y = .0165 + .004 * sin((z - .1) * 4.); L = .072 + .016 * rnd(i, 3); bend = i in (2, 6); P = [(x, y, z), (x + tx * .035, y - .045, z + tz * .035), (x + tx * L * .8, -L * .86, z + tz * L * .8), (x + tx * L * (2.2 if bend else 1), -L * (.95 if bend else 1.05), z + tz * L + (.022 if bend else 0))]
        tube(P, .0027, ns, 6 if 0 else 8, 1, smooth=False, radii=[1, 1, .95, .12]); cyl(.0068, .0026, (x, y + .0002, z), ns, rot=(-90 + rnd(i, 8) * 16 - 8, 0, 0), seg=10, r=.0006, bseg=1)
        with detail(): cyl(.0048, .0008, (x + tx * .013, -.0128 + .004 * sin((z - .1) * 4.), z + tz * .013), hole, 'y', 10, 0)
    k = Skin(o); tape(k, -.118, .118, clothtape('#8b867a', dirt=.7), w=.032, lap=.55, th=.0014, seed=8, wob=.004, tail=.7, base=.0016); cord(k, .088, .100, .0013, cloth(color='#5b4a30', wear=0), 24); finish('nailplank', tris=1400, tex=400)


def sheet(out, x, t, mat, n=16, f=None):
    """a flat plate in the y-z plane with corners inside, so that it can be bent"""
    P = np.array(out); lo, hi = P.min(0) - .004, P.max(0) + .004; o = boxy((t, *(hi - lo)), (x, *((lo + hi) / 2)), mat, r=0, cut=n); cut(o, slab(out, t * 6, (x, 0, 0), None, 'x', 0), how='INTERSECT'); return warp(o, f) if f else o


@thing
def bumpaxe():
    # a warning sign ("bump") with its point put through a saw cut in a pick handle, the long side ground sharp
    y1, y0, zc, H2 = -.290, .068, .600, .205; red = '#a5352a'; ed = bare('y', -.262, -.278, color='#b9b7b0', rough=.28, ragged=.14)
    def tri(y1, y0, h, r, nick=0):
        A = [Vector((y1, zc - h)), Vector((y1, zc + h)), Vector((y0, zc))]; o = []
        for i in range(3):
            a, b, c = A[i - 1], A[i], A[(i + 1) % 3]; u, v = (a - b).normalized(), (c - b).normalized(); s = r / math.tan(u.angle(v) / 2); p, q = b + u * s, b + v * s; o += [tuple(p.lerp(b, t).lerp(b.lerp(q, t), t)) for t in (0, .25, .5, .75, 1)]
            if nick and i == 0: o += [(y1 + d, zc + z) for z, d in ((-.118, 0), (-.112, .006), (-.106, .0005), (-.030, 0), (-.024, .0035), (-.018, 0), (.061, .0), (.070, .009), (.076, .001), (.112, 0), (.118, .004), (.123, 0))]
        return o
    def bend(v): q = max(0, (v.z - zc - .085) / .10) * max(0, (-v.y - .15) / .14); w = max(0, (zc - .11 - v.z) / .09) * max(0, (-v.y - .18) / .11); return v + Vector((.030 * q * q - .016 * w + .0025 * sin(v.y * 31) * sin(v.z * 27), 0, 0))
    al = steel(color='#8f918f', rust=-.5, dirt=.5, rough=.5, metal=.7, wear=0.); s = sheet(tri(y1, y0, H2, .030, 1), 0, .0024, paint(color=red, dirt=.22, wear=0., rough=.45, coat=chips(.24, '#7a5a40', .3, .8, more=ed, thin=1)), 22)
    warp(s, bend); holes = [(-.205, .660), (-.118, .553)]
    for y, z in holes: cut(s, cyl(.0052, .08, (0, y, z), darksteel(color='#5a3620', metal=.2, wear=0., rust=.6), 'x', 12, 0))
    ye = paint(color='#dda523', dirt=.22, wear=0., rough=.45, coat=chips(.24, '#7a5a40', .3, .8, more=ed, thin=1)); bk = paint(color='#23201d', wear=0., rough=.5, dirt=.2, coat=chips(.2, '#8b8a84', thin=1))
    with detail():
        sheet(tri(y1 + .030, y0 - .052, H2 - .052, .020), .0013, .0006, ye, 18, bend); sheet(tri(y1, y0, H2, .030, 1), -.0013, .0004, al, 18, bend); u = lambda l: [(-.243 + b, zc + a) for a, b in l]
        sheet(u([(-.098, 0), (.098, 0), (.098, .012), (.070, .014), (.052, .024), (.040, .040), (.026, .048), (.012, .042), (.004, .030), (-.004, .030), (-.012, .042), (-.026, .048), (-.040, .040), (-.052, .024), (-.070, .014), (-.098, .012)]), .0017, .0005, bk, 14, bend)
        for y, z in holes: [lathe([(.0052, 0), (.0062, .0014), (.0095, 0)], (bend(Vector((0, y, z))).x + s * .0014, y, z), rot=(0, 90 * s, 0), mat=steel(color='#70665c', rust=.7), seg=14) for s in (-1, 1)]
    h = loft([(0, .004, -.130, .010, .014), (0, .004, -.126, .0155, .0200), (0, .003, -.105, .0172, .0225), (0, .001, -.04, .0155, .0200), (0, 0, .06, .0150, .0192), (0, 0, .25, .0158, .0205), (0, 0, .42, .0178, .0235), (0, 0, .60, .0190, .0255), (0, 0, .800, .0195, .0262), (0, 0, .813, .0185, .0252), (0, 0, .816, .0165, .0232)], ash(color='#b98a52'), 18); st = steel(color='#8a867e', rust=.35, dirt=.5)
    with detail(): boxy((.0030, .060, .012), (0, 0, .8135), darksteel(color='#120d08', metal=0., wear=0., rough=1.), r=0)
    for z in (.525, .675):
        cyl(.0045, .062, (.001, 0, z), st, 'x', 8, .0006, bseg=1); [cyl(.0135, .0020, (s * .0200, 0, z), st, 'x', 14, 0) for s in (-1, 1)]; cyl(.0085, .0065, (.0240, 0, z), st, 'x', 6, .0006, bseg=1); cyl(.0085, .0075, (-.0245, 0, z), st, 'x', 6, .0006, bseg=1)
    k = Skin(h); cord(k, .755, .795, .0014, steel(color='#7f7b74', rust=.35, wear=0.), 22); cord(k, .405, .432, .0014, steel(color='#7f7b74', rust=.35, wear=0.), 22); tape(k, -.108, .120, friction(), seed=9, tail=.5); finish('bumpaxe', tris=1400, tex=400)


def xyz(n): p = n.new('ShaderNodeSeparateXYZ'); n.put(p.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return p.outputs


@thing
def aerialwhip():
    rb = rubber(dust=.2, wear=0.); ch = chrome(dirt=.25, wear=0., scratch=.3); st = steel(rust=.1)
    lathe([(0, -.100), (.0175, -.100), (.0225, -.097), (.0230, -.090), (.0185, -.085), (.0165, -.078), (.0172, -.02), (.0168, .04), (.0172, .078), (.0250, .084), (.0262, .089), (.0250, .094), (.0140, .097), (.0125, .118), (0, .119)], (0, 0, 0), rb, seg=22); k = Skin(cyl(.0126, .03, (0, 0, .107), rb, r=0)); clip(k, .108, st, -1.2, .009, 16)
    with detail(): [torus(.0172, .0012, (0, 0, -.072 + i * .0072), rb, seg=22, n=6) for i in range(20)]
    lathe([(.0125, .117), (.0135, .119), (.0135, .127), (.0105, .130), (.0095, .146), (.0070, .152), (.0070, .160), (0, .161)], (0, 0, 0), ch, seg=16); cyl(.0118, .006, (0, 0, .1335), ch, seg=6, r=.0006, bseg=1)
    y = lambda z: -.052 * max(0, (z - .16) / .87) ** 2.1; q = lambda z, r: (0, y(z), z, r, r)
    loft([q(z, r) for z, r in ((.155, .0056), (.30, .0056), (.415, .0056), (.417, .0064), (.424, .0064), (.427, .0050), (.56, .0050), (.705, .0050), (.707, .0057), (.713, .0057), (.716, .0042), (.82, .0042), (.93, .0042), (1.03, .0042))], ch, 9, 1)
    ball(.0270, (0, y(1.04), 1.041), rubber(color='#b8352a', rough=.6, wear=0., dirt=.3, dust=.1), seg=20, rings=12); cyl(.0055, .010, (0, y(1.014), 1.013), rb, seg=10); finish('aerialwhip', tris=950, tex=320)


@thing
def sockball():
    c0, R = Vector((0, 0, .530)), .106; d = Vector((0, -sin(.62), cos(.62)))
    def eight(n, c, r, met, m):
        v = n.new('ShaderNodeVectorMath', operation='DISTANCE'); n.put(v.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); v.inputs[1].default_value = c0 + d * R; return n.mix(n.step(v.outputs['Value'], .0375, .0385, 1., 0.), c, lin('#e8e2d0')), r, met
    ball(R, c0, china(color='#17171a', rough=.12, wear=0., dirt=.12, scratch=.3, coat=eight), seg=32, rings=20)
    with detail(): text('8', .052, c0 + d * (R - .0002), china(color='#17171a', wear=0., dirt=0.), rot=(math.degrees(.62), 0, 0), depth=.0022, bold=.0012)
    def bands(n, c, r, met, m):
        z = n.add(xyz(n)[2], n.mul(n.sub(m['mid'], .5), .004)); w = n.math('SINE', n.mul(z, TAU / .092)); return n.mix(n.step(w, -.08, .08), c, n.mix(1., c, (.80, .115, .075), 'MULTIPLY')), r, met
    k = cloth(color='#e6dcc4', size=.05, bump=.6, dirt=.35, wear=0., own=0., coat=bands)
    amp = lambda z: .11 if z < .33 else .11 * max(0, 1 - (z - .33) / .11)
    f = lambda w, z: 1 + amp(z) * sin(5 * w + z * 26) + amp(z) * .35 * sin(9 * w - z * 17 + 1) + (.10 * sin(14 * w) if z < -.128 else 0)
    o = loft([(0, 0, -.150, .030, .028), (0, 0, -.152, .036, .034), (0, 0, -.140, .035, .032), (0, 0, -.122, .021, .020), (0, 0, -.108, .0195, .019), (0, 0, -.085, .0235, .022), (0, -.002, .0, .0225, .0215), (0, -.003, .10, .0235, .0225), (0, 0, .20, .0245, .0235), (0, .002, .29, .0230, .0225), (0, 0, .345, .0215, .0215), (0, 0, .372, .034, .033), (0, 0, .405, .060, .058), (0, 0, .440, .0800, .0785), (0, 0, .480, .0975, .0975), (0, 0, .530, .1100, .1100), (0, 0, .570, .1035, .1035), (0, 0, .598, .0895, .0895), (0, 0, .605, .0870, .0870), (0, 0, .604, .0800, .0800)], k, 40, 3, f, 60)
    def lean(v):                                                                         # the hole in the toe sits a little to the front
        q = min(1, max(0, (v.z - .47) / .10)); q = q * q * (3 - 2 * q); return c0 + Matrix.Rotation(.42 * q, 3, 'X') @ (v - c0) if q else v
    warp(o, lean); bd = Skin(o); tw = cloth(color='#8a7a5c', wear=0., dirt=.4); cord(bd, .338, .356, .0022, tw, 18); cord(bd, -.117, -.107, .0022, tw, 18); finish('sockball', tris=1200, tex=352)


@thing
def brollyspear():
    wd = timber(color='#8a5630', grain='z', own=.0, contrast=.6, rough=.35, dirt=.3, wear=.2); st = steel(rust=.15); br = brass(); a0 = (-.037, -.194)
    loft([(0, 0, .104, .0100, .0100), (0, 0, .098, .0125, .0125), (0, 0, .06, .0130, .0130), (0, 0, -.05, .0125, .0125), (0, 0, -.15, .0120, .0120), *[(0, a0[0] + .037 * cos(t), a0[1] - .037 * sin(t), .0120, .0120) for t in (0, .45, .9, 1.35, 1.8, 2.25, 2.7, PI)], (0, -.0745, -.172, .0118, .0118), (0, -.0750, -.163, .0105, .0105), (0, -.0750, -.160, .0060, .0060)], wd, 14, 2)
    lathe([(.0128, .080), (.0142, .082), (.0142, .098), (.0120, .101), (.0052, .102)], (0, 0, 0), br, seg=18); cyl(.0052, .05, (0, 0, .118), st, seg=10)
    N, tw = 8, 7.0
    def panels(n, c, r, met, m):
        p = xyz(n); a = n.math('ARCTAN2', p[1], p[0]); u = n.math('FRACT', n.add(n.mul(n.sub(a, n.mul(p[2], tw)), N / 2 / TAU), 10.)); k = n.mul(n.step(u, .0, .02), n.step(u, .50, .52, 1., 0.)); return n.mix(k, c, n.mix(1., c, (.055, .30, .42), 'MULTIPLY')), r, met
    cl = cloth(color='#dcae3c', size=.05, bump=.3, dirt=.32, wear=0., own=0., rough=.7, coat=panels)
    def pleat(w, z): u = ((w - z * tw) * N / TAU) % 1; return .86 + .24 * u ** 1.4 if u < .93 else .86 + .24 * (1 - u) / .07
    loft([(0, 0, .128, .012, .012), (0, 0, .120, .030, .030), (0, 0, .117, .0385, .0385), (0, 0, .128, .0440, .0440), (0, 0, .170, .0455, .0455), (0, 0, .240, .0435, .0435), (0, 0, .287, .0395, .0395), (0, 0, .310, .0395, .0395), (0, 0, .360, .0410, .0410), (0, 0, .50, .0340, .0340), (0, 0, .64, .0240, .0240), (0, 0, .75, .0155, .0155), (0, 0, .800, .0100, .0100), (0, 0, .806, .0085, .0085)], cl, 48, 3, pleat, 45)
    for i in range(8): a = i / 8 * TAU + .3; cyl(.0021, .020, (.0365 * cos(a), .0365 * sin(a), .110), st, seg=6, r=0); ball(.0034, (.0365 * cos(a), .0365 * sin(a), .099), st, seg=8, rings=5)
    g = loft([(0, 0, .288, .0400, .0400), (0, 0, .289, .0428, .0428), (0, 0, .309, .0428, .0428), (0, 0, .310, .0400, .0400)], clothtape('#a83a2a'), 24, 1); ball(.0058, (.0, -.0435, .2985), br, (1, .6, 1), 12, 8)
    # the point: a tent peg filed sharp, held to the ferrule with a clip
    f = cyl(.0088, .040, (0, 0, .816), br, seg=16, top=.0080); clip(Skin(f), .818, st, -.9, .009, 14); loft([(0, 0, .828, .0055, .0055), (0, 0, .850, .0055, .0055), (0, 0, .858, .0062, .0062, 4), (0, 0, .893, .0005, .0005, 4)], steel(color='#bcbab4', dirt=.15, wear=0.), 8, 1, smooth=25); finish('brollyspear', tris=1200, tex=304)


@thing
def hedgeblade():
    bk = plastic(color='#26272a', dirt=.35); orr = plastic(color='#c4591c', rough=.42, dirt=.4, worn='#d99a70', scratch=.5); st = steel(color='#a6a6a2', rust=-.55, dirt=.3, wear=0.); dk = darksteel(color='#111112', wear=0., metal=0., rough=.95)
    fing = lambda w, z: 1 + (.07 * sin((z + .02) * TAU / .027) * max(0, -sin(w)) if -.08 < z < .055 else 0)
    loft([(0, .004, -.150, .013, .016, 3), (0, .004, -.146, .0185, .0240, 3), (0, .003, -.118, .0195, .0255, 2.8), (0, .001, -.09, .0170, .0205, 2.4), (0, 0, -.03, .0168, .0195, 2.4), (0, 0, .045, .0168, .0195, 2.4), (0, .001, .085, .0180, .0220, 2.8), (0, .001, .112, .0215, .0280, 3.4)], bk, 20, 8, fing)
    slab([(-.0205, .052), (-.0300, .056), (-.0275, .068), (-.0300, .083), (-.0205, .090), (-.012, .070)], .011, (0, 0, 0), plastic(color='#a8281e'), 'x', .002)
    loft([(0, 0, .098, .0200, .0290, 4), (0, 0, .103, .0270, .0370, 4), (0, 0, .125, .0300, .0420, 4.5), (0, 0, .170, .0300, .0430, 4.5), (0, 0, .205, .0270, .0390, 4.5), (0, 0, .215, .0200, .0320, 4.5)], orr, 28, 3)
    with detail():
        for s in (-1, 1):
            [boxy((.0014, .0030, .034), (s * .0300, -.024 + i * .0085, .150), dk, r=.0006) for i in range(5)]
            for y, z in ((.031, .122), (-.031, .122), (.031, .188), (-.031, .188)): cyl(.0042, .003, (s * .0292, y, z), st, 'x', 12, .0006); boxy((.0034, .0062, .0012), (s * .0295, y, z), dk, r=0)
            text('CUT-O-MAT', .0105, (s * .0296, .001, .1925), china(color='#e4dcc6', wear=0.), 'x' if s > 0 else '-x', .0010, bold=.0004)
        boxy((.066, .0012, .10), (0, .0428, .16), dk, r=0).scale = (.02, 1, 1)
    slab([(-.047, .214), (.047, .214), (.043, .226), (.020, .229), (-.020, .229), (-.043, .226)], .050, (0, 0, 0), st, 'x', .0012, 1)
    def comb(x, off, mat):
        n, p = 11, .0445; z0 = .236 + off; side = []
        for i in range(n): z = z0 + i * p; side += [(.0165, z), (.0490, z + .0090), (.0505, z + .0125), (.0490, z + .0160), (.0165, z + .0250)]
        side = [q for q in side if q[1] < .728]; slab([(-.0165, .205), *[(-a, b) for a, b in side], (-.0150, .738), (.0150, .738), *side[::-1], (.0165, .205)][::-1], .0030, (x, 0, 0), mat, 'x', 0)
    comb(-.0017, 0, st); comb(.0017, .0220, steel(color='#8b8a85', rust=-.45, dirt=.4, wear=0.)); boxy((.0030, .013, .47), (.0046, 0, .465), st, r=.0006, seg=1)
    for i in range(5): bolt((.0061, 0, .262 + i * .100), 'x', .0050, st, .004); cyl(.0055, .003, (-.0044, 0, .262 + i * .100), st, 'x', 8, 0)
    tube([(0, .006, -.146), (0, .010, -.160), (0, .024, -.166), (0, .036, -.156), (0, .041, -.140)], .0038, rubber(), 8, 3); [tube([(x, .041, -.142), (x * 2.2, .042, -.131), (x * 3.5, .040, -.124)], .0014, copper(wear=0., dirt=.2), 6, 2) for x in (-.0013, .0013)]; finish('hedgeblade', tris=1500, tex=352)


@thing
def nineiron():
    ch = chrome(dirt=.3, wear=0., scratch=.4, rust=.05); dk = darksteel(color='#1a1a1a', wear=0., metal=.2, rough=.8)
    sh = loft([(0, 0, .10, .0074, .0074), (0, -.001, .35, .0068, .0068), (0, 0, .55, .0060, .0060), (0, 0, .705, .0054, .0054)], ch, 12, 3)
    with detail(): [torus(.0066 - i * .00015, .0005, (0, -.0006, .30 + i * .042), ch, n=6) for i in range(9)]
    g = lathe([(0, -.150), (.0105, -.150), (.0150, -.147), (.0155, -.140), (.0142, -.12), (.0128, 0), (.0112, .125), (.0095, .134), (.0070, .136)], (0, 0, 0), rubber(color='#26382f', wear=0.), seg=18); tape(Skin(g), -.128, .118, leather(color='#2c4438', wear=0., dirt=.45), w=.021, lap=1.07, th=.0012, seed=3, edge=rubber(color='#101612', wear=0.)); torus(.0098, .0018, (0, 0, .130), clothtape('#a03a2a'), n=6)
    # an iron head, sole upwards: flat face to +x, heavy at the sole, toe forward and up
    def shape(v): q = min(1, max(0, (v.z + .030) / .060)); x = v.x / .01; return Vector((x * (.0030 if x > 0 else .0022 + .0095 * q ** 1.6) + v.z * .62, v.y, v.z))
    Rm = Matrix.Rotation(-.47, 3, 'X'); at = Vector((0, .002, .752)); pos = lambda v: Rm @ shape(v) + at
    o = loft([(0, .006, -.001, .0060, .0060, 2.5), (0, .003, -.001, .0085, .0100, 3), (0, -.010, .000, .0100, .0145, 4), (0, -.030, .000, .0100, .0190, 5), (0, -.052, -.002, .0100, .0245, 5), (0, -.070, -.004, .0100, .0280, 4), (0, -.082, -.005, .0095, .0265, 3), (0, -.089, -.005, .0075, .0185, 2.5), (0, -.091, -.005, .0030, .0090, 2.2)], ch, 28, 3); warp(o, pos)
    with detail():
        for i in range(8): z = -.019 + i * .0048; w = .040 + .016 * (1 - i / 7) - .012; warp(boxy((.0008, w, .0010), (.0102, -.046 - w * .12, z), dk, r=0), pos)
        text('9', .013, pos(Vector((.0000, -.030, .0235))) + Vector((0, 0, .0)), dk, rot=(-27, 0, 0), depth=.002)
    loft([(0, .0005, .690, .0068, .0068), (0, .0005, .693, .0076, .0076), (0, .0010, .725, .0082, .0082), (0, .0010, .744, .0085, .0090), (0, -.002, .756, .0065, .0095)], ch, 16, 3); lathe([(.0062, .678), (.0079, .680), (.0079, .691), (.0062, .692)], (0, 0, 0), dk, seg=14); finish('nineiron', tris=1000, tex=352)


@thing
def rollingpin():
    wd = timber(color='#ffd6a0', grain='z', own=0., contrast=.55, dirt=.05, wear=.08, worn='#d9ab72', blotch=.06); rd = paint(color='#9c3426', wear=0., dirt=.25, rough=.35, coat=chips(.45, '#c99a62', 0., .7, '#6b4526'))
    o = lathe([(0, .0915), (.0290, .0915), (.0335, .0935), (.0355, .0985), (.0360, .110), (.0362, .260), (.0360, .410), (.0355, .4215), (.0335, .4265), (.0290, .4285), (0, .4285)], (0, 0, 0), wd, seg=30)
    P = [(.0085, 0), (.0095, .004), (.0150, .007), (.0158, .012), (.0128, .019), (.0118, .032), (.0135, .055)]
    lathe([(.0085, .094), (.0085, .0885), (.0145, .0870), (.0155, .0820), (.0130, .0750), (.0125, .064), (.0142, .035), (.0162, -.010), (.0168, -.045), (.0155, -.078), (.0120, -.093), (.0060, -.0995), (0, -.100)], (0, 0, 0), rd, seg=20)
    lathe([(.0085, .426), (.0085, .4315), (.0145, .4330), (.0155, .4380), (.0130, .4450), (.0128, .452), (.0150, .472), (.0166, .494), (.0150, .511), (.0100, .5185), (0, .520)], (0, 0, 0), rd, seg=20)
    with detail():
        for i in range(9): a, z = rnd(i) * TAU, .13 + .26 * rnd(i, 2); ball(.0045 + .004 * rnd(i, 3), (.0366 * cos(a), .0366 * sin(a), z), timber(color='#d09a5e', wear=0.), (.25, 1, .6), 10, 6, (0, 0, math.degrees(a)))
        [torus(r, .0009, (0, 0, z), timber(color='#6b4526', wear=0.), n=6) for r, z in ((.0362, .118), (.0362, .402))]
    finish('rollingpin', tris=700, tex=320)


@thing
def tableleg():
    wd = timber(color='#8a5230', grain='z', own=0., contrast=.8, dirt=.35, wear=.4, worn='#b98a58', rough=.42); raw = timber(color='#cfa670', grain='z', own=0., wear=0., dirt=.15); hole = darksteel(color='#140e09', metal=0., rough=1., wear=0.); ns = steel(color='#8d8a84', rust=.3, dirt=.3, wear=.1)
    lathe([(0, -.150), (.0125, -.150), (.0135, -.10), (.0160, .0), (.0175, .055), (.0180, .075), (.0215, .082), (.0245, .090), (.0245, .097), (.0205, .104), (.0180, .110), (.0180, .115), (.0280, .124), (.0305, .134), (.0280, .144), (.0190, .152), (.0180, .158), (.0195, .20), (.0245, .28), (.0320, .37), (.0375, .425), (.0385, .447), (.0350, .468), (.0260, .482), (.0215, .489), (.0215, .496), (.0300, .502), (.0335, .510), (.0310, .519), (.0240, .524), (.0240, .530), (.0330, .537), (.0365, .546), (0, .547)], (0, 0, 0), wd, seg=26, smooth=45)
    lathe([(0, -.160), (.0110, -.160), (.0145, -.157), (.0152, -.150), (.0150, -.118), (.0138, -.116)], (0, 0, 0), brass(dirt=.5), seg=20)
    bl = boxy((.075, .075, .150), (0, 0, .615), wd, r=.0025); cut(bl, *[boxy((.02, .013, .080), (s * .0375, .006, .630), raw, r=0) for s in (-1,)], boxy((.013, .02, .080), (-.006, .0375, .630), raw, r=0))
    # what is left of the rails: torn tenons
    for q in (0, 1):
        o = slab([(-.0055, .592), (.0055, .592), (.0055, .668), (-.0055, .668)], .010, (0, 0, 0), raw, 'y', 0); warp(o, lambda v: v)
        o.data.transform(Matrix.Translation((0, .0330, 0))); q and o.data.transform(Matrix.Rotation(PI / 2, 4, 'Z')); o.location = (-.006, 0, 0) if not q else (0, .006, 0)
        for i in range(6): z = .597 + i * .0132; l = .006 + .012 * rnd(i, q); c = Vector((-.006 + (rnd(i, 4) - .5) * .004, .036 + l / 2, z)) if not q else Vector((-.036 - l / 2, .006 + (rnd(i, 4) - .5) * .004, z)); cyl(.0042, l, c, raw, 'y' if not q else '-x'[1], 5, 0, top=.0006 if not q else None, rot=(-90, 0, 0) if not q else (0, -90, 0))
    lathe([(0, .690), (.012, .6915), (.0125, .6890)], (0, 0, 0), raw, seg=10)
    for i in range(4):                                                                   # nails driven through sideways
        s = 1 if i % 2 else -1; y = (i - 1.5) * .016; z = .572 + i * .028; e = (rnd(i, 7) - .5) * .02; tube([(s * .030, y, z), (s * .062, y + e * .5, z + e * .6), (s * .084, y + e, z + e + (.012 if i == 2 else 0))], .0027, ns, 8, 1, smooth=False, radii=[1, 1, .12]); cyl(.0066, .0026, (-s * .0383, y, z), ns, 'x', 10, .0006, bseg=1)
    finish('tableleg', tris=1300, tex=384)


@thing
def slipper():
    pk = cloth(color='#cf6f8d', size=.05, bump=.6, dirt=.3, wear=0., own=0.); pale = cloth(color='#eccbd2', size=.06, bump=.5, dirt=.3, wear=0., own=0.); fur = cloth(color='#efe4cc', size=.03, bump=1.2, dirt=.25, wear=0., own=0.); so = rubber(color='#b04f6c', rough=.75, wear=0., dirt=.45)
    foot = [(-.004, .0), (-.022, .004), (-.034, .018), (-.0375, .040), (-.0350, .075), (-.0340, .105), (-.0400, .140), (-.0470, .172), (-.0480, .198), (-.0420, .222), (-.0260, .240), (-.0060, .247), (.0160, .243), (.0330, .230), (.0440, .208), (.0480, .182), (.0465, .155), (.0410, .125), (.0365, .095), (.0360, .060), (.0360, .035), (.0300, .015), (.0180, .003)]
    m = len(foot); C = lambda a, b, c, d, t: .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); out = [tuple(C(*[foot[(i + j - 1) % m][q] for j in range(4)], t) for q in (0, 1)) for i in range(m) for t in (0, .5)]; big = [(x * 1.06, (z - .1235) * 1.022 + .1235) for x, z in out]
    slab(big, .0125, (0, .0085, 0), so, 'y', .003, 2); slab(out, .0135, (0, -.0030, 0), pale, 'y', .0055, 3)
    with detail(): tube([(x * .93, -.0092, (z - .1235) * .955 + .1235) for x, z in out[::2]], .0007, cloth(color='#b98a96', wear=0.), 6, 2, True); [boxy((.085, .0016, .0035), (0, .0150, .02 + i * .012), rubber(color='#7d3850', wear=0.), r=0) for i in range(18)]
    P = np.array(big); L, Rr = [q for q in big if q[0] < 0], [q for q in big if q[0] >= 0]; xl = lambda z: float(np.interp(z, *zip(*sorted((b, a) for a, b in L)))); xr = lambda z: float(np.interp(z, *zip(*sorted((b, a) for a, b in Rr))))
    H = _curve([.118, .15, .19, .225, .245, .2495], [.066, .064, .053, .036, .017, .004], True); bm = bmesh.new(); rows = []; n = 20
    for i in range(15):
        z = .118 + (.2495 - .118) * (1 - (1 - i / 14) ** 1.5); a, b = xl(min(z, .2475)), xr(min(z, .2475)); c, w = (a + b) / 2, (b - a) / 2; l = []
        for j in range(n + 1): t = PI * j / n; l.append(bm.verts.new((c - w * 1.01 * math.copysign(abs(cos(t)) ** .8, cos(t)), .006 - (H(z) + .006) * sin(t) ** .8, z + .016 * (1 - sin(t)) * (1 - i / 14) * -1)))
        rows.append(l)
    for p, q in zip(rows, rows[1:]):
        for j in range(n): bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
    v = _obj(bm, pk, (0, 0, 0), (0, 0, 0), 70); v.data.materials.append(pale)
    if sum(p.normal.y * p.area for p in v.data.polygons) > 0: v.data.flip_normals()
    t = v.modifiers.new('t', 'SOLIDIFY'); t.thickness = .005; t.offset = -1; t.material_offset = 1; apply(v)
    a, b = xl(.12), xr(.12); c, w = (a + b) / 2, (b - a) / 2; e = tube([(c - w * 1.02 * math.copysign(abs(cos(t)) ** .8, cos(t)), .006 - .070 * sin(t) ** .8, .118 - .016 * (1 - sin(t))) for t in [PI * i / 12 for i in range(13)]], .0125, fur, 12, 3); lumps(e, .012, .006, 1)
    lumps(ball(.0190, (.002, -.078, .122), cloth(color='#e3b22e', size=.03, bump=1.2, dirt=.15, wear=0., own=0.), seg=24, rings=16), .009, .006, 2); finish('slipper', tris=1050, tex=320)


run()
