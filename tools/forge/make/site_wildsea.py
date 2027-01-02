"""What lies in the lava and on the dry bed of the sea: columns of basalt, clinkers, a vent, black and pale rocks; a wrecked trawler, a whale, an anchor, corals, shells (src/art/wild/sea.js puts them up)

Every part stands on the ground, its origin below its middle. name_lo: the same from far away. ship_* and whale_* are sections of one thing: where each belongs stands in SECTIONS at the end of this file and in sea.js
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
from mathutils import noise as NZ
rnd = lambda *k: random.Random(str(k)).random()
KEEP = []; F.fresh(); T0[0] = time.time()
def S(kind, f): KEEP.append(f); return M('plain', f, kind)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
def nz(p, f=1., s=0.): return NZ.noise(Vector((p[0] * f + s * 7.31, p[1] * f + s * 3.17, p[2] * f - s * 5.7)))       # -1..1

# a thing is drawn as it was built; TURN lays it down, OFF is where its section begins
TURN = [np.eye(3), np.zeros(3)]; OFF = [np.zeros(3)]; SIZE = [1.]; _r1 = K._raw
def _raw2(P, N, I, mat, UV=None):
    _r1(P, N, I, mat); _, kind, _, name = BYK[mat['k']]; l = K._bin(kind, name); p, n, c, u, i = l[-1]; l[-1] = ((p @ TURN[0].T + TURN[1] - OFF[0]) * SIZE[0], n @ TURN[0].T, c, u, i)
K._raw = _raw2
class section:
    """size: baked smaller than it is, the game draws it larger again. For what is too long in one piece"""
    def __init__(s, name, off, size=1.): s.p = piece(name); s.o = v3(off); s.k = size
    def __enter__(s): s.was = OFF[0]; OFF[0] = s.o; SIZE[0] = s.k; s.p.__enter__()
    def __exit__(s, *a): OFF[0] = s.was; SIZE[0] = 1.; s.p.__exit__(*a)


def skin_(V, fs, mat, sharp, mid=None, wall=False):
    """faces whose order nobody has to think about: they look away from mid (a point or f(centre of the face) -> point)"""
    o = []
    for f in fs:
        p = [v3(V[i]) for i in f]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)); c = sum(p) / len(p); m = v3(mid(c)) if callable(mid) else v3(mid); o.append(f if n.dot(c - m) > 0 else f[::-1])
    if not wall: return mesh(V, o, mat, sharp)
    bm = bmesh.new(); vs = [bm.verts.new(g(v)) for v in V]      # an open wall: Blender turns it to the outside by itself, here it is turned back
    for f in o: bm.faces.new([vs[k] for k in f])
    a = F._obj(bm, mat, (0, 0, 0), (0, 0, 0), sharp); p = [v3(g(V[k])) for k in o[0]]; n = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(p) > 3 else 0)
    if n.dot(v3(a.data.polygons[0].normal)) < 0: a.data.flip_normals()
    return take(a)
def strip(rows, mat, out, sharp=30):
    """a grid of points, seen from `out` (a direction)"""
    n = len(rows[0]); V = [tuple(p) for r in rows for p in r]; fs = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(rows) - 1) for i in range(n - 1)]; o = v3(out)
    return skin_(V, fs, mat, sharp, lambda c: c - o, True)
def loft(rings, mat, sharp=50, a=True, b=True):
    """rings of points, one behind the other, closed at the ends. A ring of one point is a tip"""
    V, at_, fs, mids = [], [], [], []
    for r in rings: at_.append(len(V)); V += [tuple(p) for p in r]; mids.append(sum(v3(p) for p in r) / len(r))
    for (o, r), (q, s) in zip(zip(at_, rings), zip(at_[1:], rings[1:])):
        k = max(len(r), len(s))
        for i in range(k): f = [o + i % len(r), o + (i + 1) % len(r), q + (i + 1) % len(s), q + i % len(s)]; f = list(dict.fromkeys(f)); fs.append((f, (v3(mids[at_.index(o)]) + mids[at_.index(q)]) / 2)) if len(f) > 2 else None
    if a and len(rings[0]) > 2: fs.append((list(range(len(rings[0]))), mids[1]))
    if b and len(rings[-1]) > 2: fs.append(([at_[-1] + i for i in range(len(rings[-1]))], mids[-2]))
    o = []
    for f, m in fs: p = [v3(V[i]) for i in f]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)); o.append(f if n.dot(sum(p) / len(p) - m) > 0 else f[::-1])
    return mesh(V, o, mat, sharp)
def rod_(pts, rad, mat, k=4, flat=1., up=(0, 0, 1), a=True, b=True, sharp=60, turn_=0.):
    """through the points; rad: one number or one each (0 = a tip). flat: how thick it is across `up`, measured by its width along `up`"""
    P = [v3(p) for p in pts]; n = len(P); rad = rad if isinstance(rad, (list, tuple)) else [rad] * n; R_ = []
    for i in range(n):
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); u = v3(up); u = unit(u - t * u.dot(t)) if abs(unit(u).dot(t)) < .97 else unit(np.cross(t, (1, .2, 0))); w = np.cross(t, u)
        R_.append([P[i]] if rad[i] == 0 else [P[i] + u * cos(j / k * TAU + turn_) * rad[i] + w * sin(j / k * TAU + turn_) * rad[i] * flat for j in range(k)])
    return loft(R_, mat, sharp, a, b)
def plank(a, b, w, t, mat, up=(0, 1, 0), sharp=30):
    """a board from a to b, w wide, t thick, its flat side towards `up`"""
    a, b = v3(a), v3(b); d = unit(b - a); u = v3(up); u = unit(u - d * u.dot(d)); s = np.cross(d, u); r = lambda p: [p + s * w / 2 + u * t / 2, p - s * w / 2 + u * t / 2, p - s * w / 2 - u * t / 2, p + s * w / 2 - u * t / 2]; return loft([r(a), r(b)], mat, sharp)


# ------------------------------------------------------------------ rocks
def lump(f, tris, mat, at_=(0, 0, 0), rot=(0, 0, 0), floor=None, sharp=30, fine=4):
    """f(unit vector) -> point of the finished rock. Worked out finely, then thinned to so many triangles: edges stay where the rock has some. Nothing is made below `floor`"""
    from mathutils import Euler
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=1); E = Euler([math.radians(a) for a in rot]).to_matrix()
    for v in bm.verts: q = v.co.normalized(); p = E @ Vector(f(v3((q.x, q.z, -q.y)))) + Vector(at_); v.co = g(p)
    if floor is not None: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, floor), plane_no=(0, 0, 1), clear_inner=True)
    o = F._obj(bm, mat, (0, 0, 0), (0, 0, 0), sharp); n = sum(len(p.vertices) - 2 for p in o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / n); m.use_collapse_triangulate = True; o['sharp'] = sharp; return take(o)
def broken(seed, size, cuts=12, lo=.62, hi=.90, big=.20, small=.05, down=.75):
    """a stone that has split along planes: each plane takes a slice off, what is left is a little rough"""
    C = []
    for i in range(cuts): a = rnd(seed, i, 'a') * TAU; y = rnd(seed, i, 'y') * 1.7 - down; q = math.sqrt(max(0, 1 - y * y)); C.append((v3((cos(a) * q, y, sin(a) * q)), lerp(lo, hi, rnd(seed, i, 'd'))))
    def f(v):
        p = v * (1.1 + big * nz(v, 1.4, seed))
        for n, d in C:
            e = p.dot(n) - d
            if e > 0: p = p - n * e * .96
        p = p * (1 + small * nz(p, 4.2, seed)); return p * v3(size)
    return f
def stone(dark, light, h, mossy=None, s=0):
    """darker below and in what looks down, pale where the sun lies"""
    def c(p, n): k = .30 + p[1] / h * .34 + n[1] * .26 + nz(p, 1.7, s) * .22 + nz(p, 6, s) * .10; return mix(dark, light, k)
    return c

BLACK = ('#131112', '#57504b')
def black(part_, a, b):
    with piece(part_):
        c = S('rock', stone(*BLACK, 1.1, s=4)); main = broken(44, (1.05, 1.12, .98), 13, .58, .88, .24, .06); slab = broken(47, (.34, .78, .74), 10, .6, .86, .2, .06)
        def spine(v): p = main(v); k = clamp(p[1] / 1.0); return p + v3((.18 * k, .22 * max(0, k - .35) * (1 + nz(p, 2.4, 3)), -.10 * k))      # it leans, its top is torn up
        lump(spine, a, c, (-.16, .12, 0), floor=-.62); lump(slab, b, c, (.88, .05, .22), (0, 24, -17), floor=-.55)
black('blackrock', 165, 68); black('blackrock_lo', 24, 10)

PALE = ('#7c7059', '#d6caab')
def pale(part_, a, b):
    with piece(part_):
        base = broken(45, (1.38, .98, 1.16), 9, .70, .92, .22, .03); c0 = stone(*PALE, .9, s=6)
        def beds(v):                                                    # layers of the old sea floor: hard ones stand out, soft ones are eaten back, the top is flat
            p = base(v); y = p[1] + .05 * nz(p, 1.3, 5); q = (y + 1.2) / .30; i = math.floor(q); f = q - i; w = 1 + (.07 if rnd('bed', i) > .45 else -.06) - .10 * (f < .20) - .16 * smooth(.25, -.15, y) * smooth(-.6, -.25, y); return v3((p[0] * w, min(p[1], .66 + .05 * nz(p, 2.2, 8) + .05 * p[0]), p[2] * w))
        c = S('rock', lambda p, n: mix(c0(p, n), '#6d5f48', .55 * (math.sin((p[1] + .05 * nz(p, 1.3, 5)) / .30 * TAU) > .55) * (abs(n[1]) < .6)))
        lump(beds, a, c, (0, .05, 0), floor=-.62, sharp=34, fine=5); lump(broken(46, (.40, .26, .34), 9, .62, .9), b, c, (1.28, -.02, .74), (0, 30, 8), floor=-.35)
pale('palerock', 220, 26); pale('palerock_lo', 30, 6)


def clinkers(part_, L, tris, k):
    with piece(part_):
        c0 = stone('#171414', '#463c37', .3, s=9); c = S('rock', lambda p, n: mix(c0(p, n), '#5a2f22', .5 * max(0, nz(p, 1.9, 12))))
        for i, (x, z, r, h, y) in enumerate(L): lump(broken(60 + i, (r, h * 1.7, r * (.62 + .3 * rnd(i, 'z'))), 8, .55, .85, .3, .08), max(k, round(tris * r / .3)), c, (x, y - .09, z), (14 * (rnd(i, 1) - .5), 360 * rnd(i, 2), 22 * (rnd(i, 3) - .5)), floor=-.26, sharp=26, fine=3)
CL = [(-.10, .10, .52, .20, .05), (.66, -.34, .34, .17, .05), (-.74, -.50, .26, .20, .05), (.42, .68, .22, .13, .03), (-.62, .76, .15, .11, .03), (1.02, .34, .12, .09, .02)]
clinkers('clinkers', CL, 13, 8); clinkers('clinkers_lo', CL[:3], 4, 6)


# ------------------------------------------------------------------ columns: cells of one net, so that they stand side by side as they cooled
def column_net(R=.315):
    """{(i, j): (middle, six corners)}: the corners belong to three cells each and are all a little off their place"""
    o = {}
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, z = R * math.sqrt(3) * (i + j / 2), R * 1.5 * j; C = []
            for k in range(6): a = math.radians(60 * k + 30); X, Z = x + R * cos(a), z + R * sin(a); key = (round(X, 2), round(Z, 2)); C.append((X + .17 * R * 2 * (rnd(key, 'x') - .5) * 1.6, Z + .17 * R * 2 * (rnd(key, 'z') - .5) * 1.6))
            o[i, j] = ((sum(c[0] for c in C) / 6, sum(c[1] for c in C) / 6), C)
    return o
def basalt():
    net = column_net(); near = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]; H = {}
    for (i, j), ((x, z), _) in net.items():
        d = math.hypot(x - .12, z + .08)
        if d > 1.52 or rnd('no', i, j) < (.30 if d > 1.05 else 0): continue
        H[i, j] = max(.22, (3.5 - 1.75 * d - .25 * d * d) * lerp(.66, 1.16, rnd('h', i, j))) if d > .2 else 3.45
    def col(y0):
        def c(p, n):
            if n[1] > .7: return mix('#4a443f', '#7a7269', .5 + .6 * nz(p, 3, 2))
            return mix('#1a1716', '#625850', .18 + .17 * p[1] + .16 * nz(p, 1.5, y0) + .14 * abs(n[0]))
        return c
    with piece('basalt'):
        for (i, j), h in sorted(H.items()):
            (x, z), C = net[i, j]; lean = (x * .010, z * .010); top_ = .05 * (rnd('t', i, j) - .5), .05 * (rnd('u', i, j) - .5); m = S('rock', col(rnd(i, j) * 9)); nb = [H.get((i + a, j + b), 0) for a, b in near]
            at2 = lambda k, y, s: (x + (C[k % 6][0] - x) * s + lean[0] * y, y, z + (C[k % 6][1] - z) * s + lean[1] * y)
            brk = h * (.35 + .35 * rnd('b', i, j)) if h > 1.3 else None; off = (.035 * (rnd('o', i, j) - .5) * 2, .035 * (rnd('p', i, j) - .5) * 2)
            up_ = lambda k, d=0, s=.95: (lambda q: (q[0], h - d + (q[0] - x) * top_[0] * 4 + (q[2] - z) * top_[1] * 4, q[2]))(at2(k, h, s)); V, fs = [], []
            for k in range(6):                                          # side k lies between corner k and k + 1; its neighbour hides what is lower than that one's top
                a = math.radians(60 * k + 60); nn = min(range(6), key=lambda q: abs(((math.degrees(math.atan2(near[q][1] * 1.5, math.sqrt(3) * (near[q][0] + near[q][1] / 2))) - math.degrees(a) + 180) % 360) - 180)); hn = nb[nn]
                if hn >= h - .02: continue
                y0 = max(-.75, hn - .55) if hn else -.75; rows = [y0] + ([brk] if brk and brk > y0 + .15 else []) + [h - .045]; o = len(V)
                for y in rows[:-1]: q = (off if brk and y == brk else (0, 0)); V += [tuple(v3(at2(k, y, .985)) + v3((q[0], 0, q[1]))), tuple(v3(at2(k + 1, y, .985)) + v3((q[0], 0, q[1])))]
                V += [up_(k, .045, .985), up_(k + 1, .045, .985), up_(k, 0, .87), up_(k + 1, 0, .87)]; n = len(rows) + 1; fs += [[o + 2 * r, o + 2 * r + 1, o + 2 * r + 3, o + 2 * r + 2] for r in range(n - 1)]
            o = len(V); V += [up_(k, 0, .87) for k in range(6)]; fs.append([o + k for k in range(6)]); skin_(V, fs, m, 24, lambda c: (x + lean[0] * c[1], min(c[1], h - .3), z + lean[1] * c[1]))
        for n, (x, z, yaw, l, r, tip) in enumerate([(1.46, .60, 52, .95, .27, 9), (-1.22, 1.10, 128, .66, .27, -14), (.35, -1.56, 8, .55, .27, 20)]):      # pieces that have come down
            d = v3((cos(math.radians(yaw)) * cos(math.radians(tip)), math.sin(math.radians(tip)), math.sin(math.radians(yaw)) * cos(math.radians(tip)))); c = v3((x, .0, z)); rod_([c - d * l / 2, c + d * l / 2], r, S('rock', col(n + 20)), 6, .93, (0, 1, 0), sharp=24, turn_=.35)
    with piece('basalt_lo'):
        for x, z, r, h in ((.10, -.05, .50, 3.45), (-.62, .34, .46, 2.35), (.58, .62, .48, 1.75), (.10, -.95, .52, 1.45)): loft([[(x + r * cos(a) + .03 * x * y, y, z + r * sin(a)) for a in (i / 5 * TAU + x * 3 for i in range(5))] for y in (-.7, h)], S('rock', col(h)), 24, a=False)
basalt()


def vent(part_, n, rings, blobs):
    with piece(part_):
        def skin2(a, r, y):
            k = smooth(-.3, .5, y) * smooth(.30, .6, r); run = math.sin(a * 5 + 1.3 * math.sin(a * 2 + y)) * .5 + math.sin(a * 3 - 1) * .5; r2 = r * (1 + .13 * run * k + .10 * nz((cos(a) * r, y, math.sin(a) * r), 1.6, 3)); low = .30 * max(0, cos(a - .7)) ** 3 * smooth(.75, 1.3, y); return (cos(a) * r2, y - low + .07 * nz((cos(a) * 2, r * 2, math.sin(a) * 2), 1.5, 7) * (r > .35), math.sin(a) * r2)
        V = [skin2(i / n * TAU + (j % 2) * .5 / n * TAU, *q) for j, q in enumerate(rings) for i in range(n)]; out, hot = [], []
        for j in range(len(rings) - 1):
            for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n; (hot if j >= blobs[0] else out).extend([[a, b, c], [b, d, c]] if j % 2 == 0 else [[a, b, d], [a, d, c]])
        rock_ = stone('#161213', '#5a4c43', 1.5, s=3); m = S('rock', lambda p, n_: mix(rock_(p, n_), '#7a3018', .75 * smooth(.95, 1.35, p[1]) + .3 * max(0, nz(p, 2.4, 5)))); skin_(V, out, m, 30, lambda c: (0, min(c[1] - .5, .4), 0) if math.hypot(c[0], c[2]) > .2 else c - v3((0, 1, 0)))
        o = (len(rings) - 1) * n; hot.append([o + i for i in range(n)]); skin_(V, hot, S('plain', lambda p, n_: mix('#ff6a18', '#3a140a', (p[1] - .62) / .62)), 40, lambda c: c * v3((2, 1, 2)) - v3((0, .6, 0)))
        for i, (a, r, y, s, t) in enumerate(blobs[1]): lump(broken(80 + i, (s, s * .62, s * .8), 6, .7, .95, .2, .05), t, m, (cos(a) * r, y, math.sin(a) * r), (0, 70 * i, 20 * cos(a)), floor=-.3, sharp=34, fine=3)
vent('vent', 13, [(2.2, -.34), (1.72, .10), (1.28, .42), (.94, .84), (.66, 1.22), (.47, 1.44), (.36, 1.24), (.27, .62)], (5, [(.5, 1.62, .16, .30, 16), (2.6, 1.15, .52, .26, 14), (4.3, 1.9, .04, .24, 12)])); vent('vent_lo', 7, [(2.15, -.34), (1.25, .45), (.55, 1.38), (.30, .9)], (2, []))


# ------------------------------------------------------------------ the sea that was here
def coral(part_, stems, k, near):
    """antlers of chalk: every stem forks twice, its ends are pale"""
    with piece(part_):
        m = S('plain', lambda p, n: mix('#b98f7c', '#fff3e4', .10 + p[1] * 1.7 + .14 * nz(p, 7, 3)))
        for i in range(stems):
            a = i / stems * TAU + .9 * (rnd(i, 'a') - .5); o = lerp(.38, .80, rnd(i, 'o')); h = lerp(.46, .68, rnd(i, 'l')); d = unit(v3((cos(a) * o, 1, math.sin(a) * o))); b = v3((cos(a) * .09, -.10, math.sin(a) * .09)); side = unit(np.cross(d, (0, 1, .01))); j1 = b + d * (.14 + .42 * h); r0 = .054 if near else .066
            up = lambda p, q, l, r, bend=.55: rod_([p, p + unit(q) * l * bend, p + unit(q) * l * bend + unit(q * .45 + v3((0, .8, 0))) * l * (1 - bend)] if near else [p, p + unit(q + v3((0, .5, 0))) * l], [r, r * .8, 0] if near else [r, 0], m, k, up=(0, 1, 0), a=False, turn_=i + l)
            if not near: up(b, d + side * .30, h * 1.35, r0); up(b + d * .12, d * .8 - side * .8, h * 1.05, r0 * .9); continue
            rod_([b, j1], [r0, r0 * .86], m, k, up=(0, 1, 0), a=False, b=False, turn_=i); up(j1 - d * .02, d * .6 + side * .95, h * .62, r0 * .84); up(j1 - d * .02, d * .8 - side * .75, h * .70, r0 * .84)
            q0 = j1 + unit(d * .8 - side * .75) * h * .22; rod_([q0, q0 + unit(d * 1.1 + v3((.7 * math.sin(i * 2.1), .2, .7 * cos(i * 2.1)))) * h * .34], [r0 * .6, 0], m, k, up=(0, 1, 0), a=False, turn_=i); q1 = b + d * (.10 + .18 * h); rod_([q1, q1 + unit(d * .5 + side * (-1) ** i + v3((0, .5, 0))) * h * .36], [r0 * .7, 0], m, k, up=(0, 1, 0), a=False, turn_=i)
coral('coral', 5, 3, True); coral('coral_lo', 4, 3, False)

def brain(part_, a, b):
    with piece(part_):
        def f(s): return lambda v: v * (.96 + .10 * nz(v, 1.5, s) + .03 * nz(v, 4, s + 3)) * (1 - .24 * smooth(-.10, -.5, v[1]))
        q_ = .80 if part_.endswith('_lo') else 1; c = S('plain', lambda p, n: mix(*(('#5c4f3b', '#b9af99') if q_ < 1 else ('#8d7a5a', '#fbf1da')), .25 + .9 * smooth(-.15, .75, p[1]) + .15 * nz(p, 1.5, 3)))
        for s, size, at_, t in ((2, (1.05, .80, .98), (0, .24, 0), a), (9, (.38, .30, .35), (.96, .02, .62), b)): lump(lambda v, g_=f(s): g_(v) * v3(size), t, c, at_, floor=-.42, sharp=70, fine=3)
brain('braincoral', 270, 44); brain('braincoral_lo', 34, 6)

def shells():
    with piece('shell'):
        def fan(x, z, yaw, r, tip, c1, c2, n=8):                        # one half of a scallop, its hollow side down
            m = S('plain', lambda p, n_: mix(c2, c1, .25 + .9 * abs(math.sin(math.atan2(p[2] - z, p[0] - x) * 9)) * .5 + .25 * n_[1])); V = [(0, .015, 0)]
            for q, h in ((.62, .20), (1., .0)): V += [(r * q * math.sin(a) * (1 + .03 * (i % 2)), r * h * (1 - .35 * abs(a) / 1.2) - .012 + .028 * r * (i % 2) * 2, r * q * cos(a)) for i, a in enumerate(span(-1.25, 1.25, n))]
            Y, T = math.radians(yaw), math.radians(tip); W = []
            for p in V: y, zz = p[1] * cos(T) + p[2] * math.sin(T), p[2] * cos(T) - p[1] * math.sin(T); W.append((x + p[0] * cos(Y) + zz * math.sin(Y), y + .005, z + zz * cos(Y) - p[0] * math.sin(Y)))
            fs = [[0, 1 + i, 2 + i] for i in range(n)] + [[1 + i, n + 2 + i, n + 3 + i, 2 + i] for i in range(n)]; skin_(W, fs, m, 24, lambda c: c - v3((0, 1, 0)))
        fan(-.05, -.12, 20, .30, 7, '#f0dcc4', '#b98a70', 8); fan(.40, .26, 205, .21, 16, '#efe6d2', '#a58f78', 6)
        m = S('plain', lambda p, n_: mix('#8d6a52', '#e9d8bc', .5 + .5 * math.sin(p[0] * 62 + p[2] * 20))); rod_([(-.52, .05, .22), (-.40, .068, .28), (-.34, .062, .31), (-.17, .03, .40)], [.030, .078, .060, 0], m, 5, .92, (0, 1, 0), b=False, sharp=30)
shells()


def anchor(part_, lo):
    """an old anchor as it comes to rest: on its crown, one arm and one end of its stock. Built standing (shank along z, arms along x, stock along y), then laid down"""
    k = 1.16; A, B, C = v3((.99, 0, .68)) * k, v3((0, -.98, 2.02)) * k, v3((0, 0, -.16)) * k; n = unit(np.cross(B - C, A - C)); n = n if n[0] < 0 else -n; z = unit(v3((0, 0, 1)) - n * n[2]); x = np.cross(n, z); R_ = np.array([x, n, z]); TURN[0] = R_; TURN[1] = -(R_ @ C) + v3((0, .01, -1.05)); cen = R_ @ v3((0, 0, 1.)) ; TURN[1][0] -= (R_ @ v3((0, 0, .8 * k)))[0]
    if not lo: [print('  anchor', n_, np.round(R_ @ (v3(p) * k) + TURN[1], 2)) for n_, p in (('crown', (0, 0, -.1)), ('ring', (0, 0, 2.3)), ('arm', (1, 0, .6)), ('arm2', (-1, 0, .6)), ('stock', (0, -1, 2.02)), ('stock2', (0, 1, 2.1)))]
    rust = S('iron', lambda p, n_: mix('#3b2117', '#8d5533', .42 + .30 * nz(p, 2.2, 3) + .22 * nz(p, 7, 1))); q = lambda *p: v3(p) * k
    with piece(part_):
        arc = [q(math.sin(a) * 1.02, 0, .98 - cos(a) * 1.10) for a in span(-1.28, 1.28, 4 if lo else 6)]; s4 = 4; rod_([q(0, 0, -.05), q(0, 0, 1.2), q(0, 0, 2.28)][:: 2 if lo else 1], [.125, .10, .075][:: 2 if lo else 1], rust, s4, .8, (1, 0, 0), sharp=40, turn_=PI / 4, a=False)
        rod_(arc, [.06, .12, .14, .12, .06] if lo else [.055, .105, .125, .15, .125, .105, .055], rust, 3 if lo else 4, .8, (0, 0, 1) if not lo else (0, 1, 0), sharp=40, turn_=0 if lo else PI / 4)
        for s in (-1, 1):                                               # the palms: plates on the inner side of the arms
            e = q(s * .99, 0, .68); d = unit(q(s * .30, 0, .95)); i_ = unit(np.cross(d, (0, 1, 0))) * s; i_ = i_ if i_[0] * s < 0 else -i_; P = [e - d * .34 + v3((0, .10, 0)), e - d * .30 + v3((0, .22, 0)), e + d * .06 + v3((0, .17, 0)), e + d * .24, e + d * .06 - v3((0, .17, 0)), e - d * .30 - v3((0, .22, 0)), e - d * .34 - v3((0, .10, 0))]
            if lo: P = [P[1], P[3], P[5]]; skin_([tuple(p + i_ * .05) for p in P], [[0, 1, 2]], rust, 30, lambda c: c - i_); skin_([tuple(p + i_ * .045) for p in P], [[0, 1, 2]], rust, 30, lambda c: c + i_)
            else: loft([[p + i_ * .035 for p in P], [p + i_ * .085 for p in P]], rust, 30)
        if lo: rod_([q(0, -1, 2.02), q(0, 1, 2.02)], .07, rust, 3, up=(1, 0, 0), a=False, b=False); TURN[0] = np.eye(3); TURN[1] = np.zeros(3); return
        rod_([q(0, -1.0, 2.02), q(0, 0, 2.02), q(0, .86, 2.02), q(0, .98, 2.10), q(0, 1.0, 2.24)], [.045, .066, .050, .046, .042], rust, 5, up=(1, 0, 0), sharp=50); 
        for y, zz in ((-1.02, 2.02), (1.0, 2.28)): lump(lambda v: v * .088, 20, rust, tuple(q(0, y, zz)), fine=2, sharp=60)
        loft([[q(.10 * a, y, 2.02 + .10 * b) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for y in (-.09, .09)], rust, 30)
        ring_ = lambda c, u, w, R1, R2, r, n_, kk: [(lambda a: (c + u * cos(a) * R1 + w * math.sin(a) * R2, unit(u * cos(a) / max(R1, .01) + w * math.sin(a) / max(R2, .01))))(i / n_ * TAU) for i in range(n_)]
        def link(c, u, w, R1, R2, r, n_=8, kk=3):
            c, u, w = v3(c), unit(v3(u)), unit(v3(w)); ax = np.cross(u, w); V = []
            for p, o in ring_(c, u, w, R1, R2, r, n_, kk): V += [tuple(p + o * r * cos(j / kk * TAU) + ax * r * math.sin(j / kk * TAU)) for j in range(kk)]
            fs = [[i * kk + j, i * kk + (j + 1) % kk, (i + 1) % n_ * kk + (j + 1) % kk, (i + 1) % n_ * kk + j] for i in range(n_) for j in range(kk)]
            def mid(f): d = f - c; a = math.atan2(d.dot(w) / R2, d.dot(u) / R1); return c + u * cos(a) * R1 + w * math.sin(a) * R2
            skin_(V, fs, rust, 60, mid)
        link(q(0, 0, 2.36), (0, 0, 1), (.5, 1, 0), .15, .15, .032, 8, 3)
        ringat = TURN[0] @ q(0, 0, 2.46) + TURN[1]; TURN[0] = np.eye(3); TURN[1] = np.zeros(3); p = ringat + v3((.02, 0, .02)); hang = [(p[0] + .02, p[1] - .10, p[2] + .05)]
        y = p[1] - .22; i = 0; x, z_ = p[0] + .04, p[2] + .08
        L = [];
        while y > .12 and i < 9: L.append(((x, y, z_), (0, 1, .15), (1, 0, 0) if i % 2 else (0, .1, 1))); y -= .25; z_ += .02; i += 1
        for j in range(2): a = .5 + j * .5; x += .235 * math.sin(a); z_ += .235 * cos(a); L.append(((x, .045, z_), (math.sin(a), 0, cos(a)), (cos(a), .15 if j % 2 else 1, -math.sin(a))))
        for c, u, w in L: link(c, u, w, .160, .085, .030, 6, 3)
anchor('anchor', False); anchor('anchor_lo', True)


# ------------------------------------------------------------------ the whale: its back is a bow from the skull to the tail, carried by the ribs. Two gaps in them, one across from the other: a car fits through there, under the spine
def bone(p, n): return mix('#7d6b4b', '#ece2ca', .36 + .26 * n[1] + .26 * smooth(-.1, 1.5, p[1]) + .26 * nz(p, 2.1, 4) + .14 * nz(p, 7, 2))
BONE = S('plain', bone); PITH = S('plain', lambda p, n: '#6e5c43')
back = curve([(-7.8, -.20), (-6.4, .16), (-4.6, .86), (-2.4, 1.92), (-.4, 2.52), (1.6, 2.66), (3.6, 2.42), (5.2, 1.84), (6.6, 1.28)])
RIBZ = [-1.9 + .84 * i for i in range(9)]; RIBW = [1.35, 1.72, 1.98, 2.12, 2.18, 2.16, 2.02, 1.78, 1.42]; GONE = {1: (2, 3, 4), -1: (2, 3, 4)}
def ribpath(i, s, a0, a1, n):
    z, W = RIBZ[i], RIBW[i]; Y = back(z) + .10; H_ = Y + .10; lean = .30 + .05 * (rnd(i, s, 'l') - .5)
    return [(s * W * math.sin(a) ** .86, Y - H_ * (1 - cos(a)) ** 1.05, z - lean * (1 - cos(a)) * 1.2 + .03 * s * math.sin(3 * a + i)) for a in (math.radians(d) for d in span(a0, a1, n))]
def vertebra(z, r, tall, wide, mat, tilt=0., move=(0, 0, 0), roll=0.):
    y = back(z); t = unit(v3((0, back(z + .1) - back(z - .1), .2))); u = np.cross(t, (1, 0, 0)); u = u if u[1] > 0 else -u; x = v3((1, 0, 0)); R_ = math.radians(roll); x, u = x * cos(R_) + u * math.sin(R_), u * cos(R_) - x * math.sin(R_); c = v3((0, y, z)) + v3(move); r *= 1.12; l = max(r * 1.3, .52 if r > .22 else .40); tall *= .74
    loft([[c + t * q * l * .5 + x * cos(a) * r * 1.06 * e + u * math.sin(a) * r * .94 * e for a in (i / 6 * TAU + PI / 6 for i in range(6))] for q, e in ((-1, 1.), (1, 1.))], mat, 50)
    if tall: loft([[c + u * (r * .75) + t * a * r * .55 + x * b * r * .20 for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))], [c + u * (r + tall * (1 - .1 * (a < 0))) - t * .42 * tall + t * a * r * .34 for a in (1, -1)]], mat, 40, a=False)
    if wide:
        for s in (-1, 1): loft([[c + x * s * r * .8 + t * a * r * .42 + u * b * r * .16 for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [c + x * s * (r + wide) - t * r * .15 - u * .10 * wide + t * a * r * .30 for a in (1, -1)]], mat, 40, a=False)
SPINE = [(-5.72, .13, .08, 0), (-5.28, .15, .12, 0), (-4.80, .17, .20, 0), (-4.30, .185, .28, .20), (-3.78, .20, .36, .28), (-3.24, .21, .42, .32), (-2.70, .22, .46, .30), (-2.14, .225, .50, .22), (-1.50, .23, .52, .16), (-.84, .23, .52, .16), (-.18, .23, .52, .16), (.48, .23, .50, .16), (1.14, .23, .48, .16), (1.80, .23, .46, .16), (2.46, .225, .42, .16), (3.10, .22, .38, .16), (3.72, .215, .34, .16), (4.30, .21, .28, 0), (4.86, .205, .20, 0), (5.38, .20, .12, 0), (5.86, .20, .08, 0)]
def whale():
    for name, off, take_ in (('whale_t', (0, 0, -6), lambda z: z < -2.5), ('whale_m', (0, 1, 1.5), lambda z: -2.5 <= z < 6)):
        with section(name, off):
            for z, r, h, w in SPINE:
                if take_(z): vertebra(z, r, h, w, BONE, roll=6 * (rnd(z) - .5))
            if name == 'whale_t':
                for x, y, z, r, yaw in ((.10, .03, -6.15, .125, 8), (-.16, .0, -6.66, .11, 40), (.22, -.02, -7.15, .095, -25), (.05, -.03, -7.62, .08, 70)): d = v3((math.sin(math.radians(yaw)), .05, cos(math.radians(yaw)))); rod_([v3((x, y, z)) - d * r * .6, v3((x, y, z)) + d * r * .6], r, BONE, 6, .9, (0, 1, 0), sharp=50)
                rod_([(-1.5, .05, -4.9), (-1.2, .12, -4.1), (-1.25, .10, -3.3), (-1.6, .02, -2.7)], [.05, .085, .09, .05], BONE, 4, .6, (1, 0, 0), sharp=60)      # a rib that fell down
                continue
            for i in range(9):
                for s in (-1, 1):
                    if i in GONE[s]:
                        if (i + s) % 2: P = ribpath(i, s, 7, 44, 2); rod_(P, [.06, .095, .085], BONE, 4, .62, (0, 0, 1), b=False); rod_([P[-1], v3(P[-1]) + (v3(P[-1]) - v3(P[-2])) * .10], [.085, .03], PITH, 4, .62, (0, 0, 1), a=False)
                        continue
                    P = ribpath(i, s, 7, 101, 4); rod_(P, [.06, .10, .115, .10, .065], BONE, 4, .62, (0, 0, 1), a=False, b=False)
            for s in (1,): P = [(s * 2.55, .02, 2.95), (s * 2.95, .10, 3.55), (s * 3.02, .12, 4.25), (s * 2.72, .06, 4.95), (s * 2.3, .0, 5.35)]; rod_(P, [.05, .09, .10, .09, .05], BONE, 4, .62, (0, 1, 0))
            s = -1; B_ = [(-2.62, .02, 2.55), (-2.95, .06, 3.10), (-3.35, .03, 2.72), (-3.52, -.02, 2.10), (-3.05, -.01, 1.95), (-2.70, .0, 2.10)]; loft([[v3(p) + v3((0, h, 0)) for p in B_] for h in (-.04, .05)], BONE, 30)      # a shoulder blade
    with section('whale_s', (0, .5, 9)):
        skull(BONE)
def skull(mat):
    # cross sections from the back of the head to the tip: z, half its width, top, bottom, how deep the furrow along the top is
    Z = [(6.15, .34, 1.50, .98, 0), (6.34, .86, 1.72, .62, .02), (6.78, 1.06, 1.66, .46, .05), (7.20, .84, 1.42, .44, .16), (7.75, .60, 1.16, .42, .20), (8.60, .50, .98, .34, .17), (9.60, .36, .74, .20, .12), (10.50, .20, .44, .05, .06), (11.15, .07, .20, -.05, .0)]; R_ = []
    for z, w, t, b, f in Z: h = t - b; R_.append([(0, t - f, z), (-w * .34, t, z + .02), (-w * .80, t - h * .22, z), (-w, t - h * .55, z), (-w * .55, b + h * .05, z), (0, b, z), (w * .55, b + h * .05, z), (w, t - h * .55, z), (w * .80, t - h * .22, z), (w * .34, t, z + .02)])
    loft(R_, mat, 42)
    for s in (-1, 1):
        rod_([(s * .62, 1.18, 6.95), (s * 1.12, 1.04, 7.22), (s * 1.50, .84, 7.16)], [.20, .17, .11], mat, 5, .55, (0, 0, 1), a=False, sharp=40)      # over the eye
        rod_([(s * .88, .95, 6.55), (s * 1.22, .62, 6.50), (s * 1.30, .30, 6.62)], [.24, .20, .15], mat, 4, .8, (0, 0, 1), a=False, sharp=40)      # where the jaw hangs
        J = [(s * 1.24, .26, 6.62), (s * 1.62, .30, 7.25), (s * 1.86, .22, 8.20), (s * 1.74, .14, 9.25), (s * 1.28, .07, 10.30), (s * .62, .02, 11.10), (s * .20, -.02, 11.42)]
        if s < 0: J = [(x - .28 - .05 * i, y - .03 * (i > 3), z + .12) for i, (x, y, z) in enumerate(J)]      # this one has come loose
        rod_(J, [.17, .20, .165, .15, .135, .11, .06], mat, 5, .66, (0, 1, 0), sharp=55)
whale()
def whale_lo():
    for zs in ((-7.6, -5.6, -4., -2.4, -.2, 2., 4.4, 6.3),):
        with section('whale_lo', (0, 0, 2), .5):
            rod_([(0, back(z), z) for z in zs], [.09 if z < -6 else .2 if z < -5 else .24 for z in zs], BONE, 3, .9, (0, 1, 0), a=False, b=False, turn_=PI); Q = [z for z in zs]
            for a, b in zip(Q, Q[1:]):
                if a < -5: continue
                for s in (-1, 1): skin_([(0, back(a) + .15, a), (0, back(b) + .15, b), (0, back(b) + .62, b - .2), (0, back(a) + .62, a + .1)], [[0, 1, 2, 3]], BONE, 30, lambda c: c - v3((s, 0, 0)))
            for i in (0, 1, 5, 6, 8):
                for s in (-1, 1): P = ribpath(i, s, 10, 98, 2); rod_(P, [.10, .14, .10], BONE, 3, .7, (0, 0, 1), a=False, b=False)
    with section('whale_lo', (0, 0, 2), .5):
        loft([[(w * cos(a), (t + b) / 2 + (t - b) / 2 * math.sin(a), z) for a in (i / 5 * TAU + PI / 2 for i in range(5))] for z, w, t, b in ((6.2, .5, 1.5, .7), (6.8, 1.15, 1.7, .4), (7.7, .62, 1.15, .4), (11.1, .08, .2, -.05))], BONE, 42)
        for s in (-1, 1): rod_([(s * 1.28, .28, 6.6), (s * 1.9, .2, 8.4), (s * .25, 0, 11.3)], [.18, .17, .08], BONE, 3, .7, (0, 1, 0), a=False, b=False)
whale_lo()


# ------------------------------------------------------------------ the ship: a wooden trawler of 24 m, heeled over. Built upright (bow to +z, keel at y 0), then laid on her side
LEN = 24.; HEEL = math.radians(16.5)
half_ = curve([(0, 1.62), (.05, 2.20), (.16, 2.74), (.32, 3.04), (.5, 3.12), (.66, 3.02), (.79, 2.52), (.89, 1.66), (.95, .92), (1, .10)]); top_ = curve([(0, 4.45), (.2, 3.86), (.4, 3.66), (.6, 3.84), (.8, 4.48), (1, 5.55)]); keel_ = curve([(0, 2.55), (.05, 1.75), (.11, .75), (.17, .16), (.24, .05), (.8, .05), (.92, .16), (1, .75)]); full = curve([(0, .62), (.1, .98), (.22, .80), (.4, .54), (.6, .54), (.78, .78), (.92, 1.05), (1, 1.)])
def hull(t, a, out=0.):
    w = half_(t) * math.sin(clamp(a, 0, 1.06) * PI / 2) ** full(t) if a > 0 else 0; y = lerp(keel_(t), top_(t), a ** 1.5); z = (t - .5) * LEN - 2.3 * smooth(.74, 1, t) * (1 - min(a, 1)) ** 1.25 + .9 * smooth(.10, 0, t) * (1 - min(a, 1)); p = v3((w, y, z))
    if out: d = .004; e = unit(np.cross(hull(min(t + d, 1), a) - hull(max(t - d, 0), a), hull(t, a + d) - hull(t, max(a - d, .001)))); e = e if e[0] > 0 else -e; p = p + e * out
    return p
NS = 10; _a = span(0, 1, 200); _p = [hull(.45, a) for a in _a]; _l = np.concatenate([[0], np.cumsum([np.linalg.norm(q - p) for p, q in zip(_p, _p[1:])])]); EDGE = [float(np.interp(i / NS * _l[-1], _l, _a)) for i in range(NS + 1)]      # planks of the same width amidships
ST = [0, .06, .13, .22, .33, .44, .56, .67, .77, .86, .93, 1.]
TEAL, RED, GREY, PALEW = '#4f7076', '#7c3526', '#8d8271', '#b5aa94'
def board(key, wet=True):
    """what is left of the paint: every plank has kept another share of it"""
    k0, k1 = rnd(key, 'k'), rnd(key, 's')
    def c(p, n):
        base = mix('#6c6153', '#a59a86', .3 + .5 * k1 + .3 * nz(p, 1.1, k1 * 9)); paint = RED if p[1] < 1.95 + .05 * nz(p, 2, 1) else '#cfc6b0' if abs(p[1] - 2.08) < .10 else TEAL; left_ = smooth(.28, .62, .30 + .42 * k0 + .42 * nz(p, .9, 7) + .22 * nz(p, 3.1, 2)); return mix(base, paint, left_ * .92)
    return c
DARK = S('wood', lambda p, n: mix('#2a241f', '#4d4338', .5 + .4 * nz(p, 1.3, 2))); BEAM = S('wood', lambda p, n: mix('#4a4036', '#8b7e6b', .5 + .5 * nz(p, 1.2, 5))); IRON = S('iron', lambda p, n: mix('#3d2318', '#80492c', .5 + .5 * nz(p, 1.6, 3)))
# what is missing: side, plank: from t to t
HOLES = {(1, 3): (.455, .535), (1, 4): (.415, .575), (1, 5): (.395, .605), (1, 6): (.43, .625), (1, 7): (.455, .560), (1, 2): (.60, .64), (1, 8): (.77, .83), (-1, 7): (.63, .745), (-1, 8): (.655, .72), (-1, 9): (.60, .70), (-1, 5): (.20, .245), (1, 9): (.30, .385)}
def secs(t): return 0 if t < .335 else 1 if t < .665 else 2
SECTIONS = (('ship_a', (0, 2, -8)), ('ship_b', (0, 2, 0)), ('ship_c', (0, 2.5, 8))); BONES = [(n[:5] + 'f' + n[5:], o) for n, o in SECTIONS]       # planks that run along her; frames, iron and masts
def mirror_(p, s): return (p[0] * s, p[1], p[2])
def lie():
    c, s = cos(HEEL), math.sin(HEEL); TURN[0] = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); TURN[1] = v3((.50, -1.25, 0))
def deckat(t, d=.80):
    y = top_(t) - d; a = clamp((y - keel_(t)) / (top_(t) - keel_(t))) ** (1 / 1.5); return y, hull(t, a)[0], a
def dz(z): return z / LEN + .5
def dk(x, z): t = dz(z); y, w, _ = deckat(t); return y + .14 * (1 - (x / max(w, .1)) ** 2)

def planks():
    for s in (-1, 1):
        for j in range(NS):
            cuts = [0., *((.27, .64), (.33, .62), (.30, .66), (.285, .63))[(j * 2 + j // 2 + (s > 0)) % 4], 1.]; h = HOLES.get((s, j)); L = []
            for a, b in zip(cuts, cuts[1:]):
                if h and a < h[1] and b > h[0]: L += [(a, h[0], 0, 1)] if h[0] - a > .012 else []; L += [(h[1], b, 1, 0)] if b - h[1] > .012 else []
                else: L.append((a, b, 0, 0))
            for a, b, ea, eb in L:
                T_ = [a] + [t for t in ST if a + .012 < t < b - .012] + [b]; lo_ = [mirror_(hull(t, EDGE[j], .055), s) for t in T_]; up = [mirror_(hull(t, EDGE[j + 1] + (.012 if j < NS - 1 else 0), .012), s) for t in T_]
                if all((TURN[0] @ v3(p) + TURN[1])[1] < -1.15 for p in lo_ + up): continue
                n = secs((a + b) / 2)
                with section(*SECTIONS[n]):
                    m = S('wood', board((s, j, round(a, 2)))); strip([lo_, up], m, (s, .01, 0), 26)
                    see = j >= 8 or (b > .30 and a < .74)               # where one can look at it from inside
                    if see: Ti = [t for t in T_ if j >= 8 or .30 < t < .76]; Ti = Ti if len(Ti) > 1 else T_; strip([[mirror_(hull(t, EDGE[j], -.02), s) for t in Ti], [mirror_(hull(t, EDGE[j + 1], -.02), s) for t in Ti]], S('wood', lambda p, n_: mix('#3a322a', '#7d705e', .35 + .5 * smooth(2.6, 3.6, p[1]) + .35 * nz(p, 1.4, j))), (-s, 0, 0), 26)
                    for t, e in ((a, ea), (b, eb)):
                        if e: q = [mirror_(hull(t, EDGE[j], .055), s), mirror_(hull(t, EDGE[j + 1], .012), s), mirror_(hull(t, EDGE[j + 1], -.02), s), mirror_(hull(t, EDGE[j], -.02), s)]; skin_(q, [[0, 1, 2, 3]], S('wood', lambda p, n_: '#b09a78'), 30, lambda c: c - v3((0, 0, 1 if t == b else -1)))
    with section(*SECTIONS[0]):                                         # the flat stern
        for j in range(3, NS): P = [mirror_(hull(0, EDGE[i], 0), s) for i, s in ((j, -1), (j, 1), (j + 1, 1), (j + 1, -1))]; skin_(P, [[0, 1, 2, 3]], S('wood', board(('st', j))), 30, lambda c: c + v3((0, 0, 1)))
        P = [mirror_(hull(0, EDGE[i]), s) for i, s in ((8, -1), (8, 1), (10, 1), (10, -1))]; skin_([(x, y, z + .05) for x, y, z in P], [[0, 1, 2, 3]], DARK, 30, lambda c: c - v3((0, 0, 1)))

def frames():
    for s, L in ((1, [(.405, 1), (.44, 1), (.475, .93), (.51, 1), (.545, .78), (.58, 1), (.615, 1)]), (-1, [(.45, 1), (.53, 1), (.60, 1), (.66, .9), (.72, 1)])):
        for t, e in L:
            with section(*BONES[secs(t)]):
                A = [a for a in (.22, .46, .72, .98) if a < e] + ([e] if e < .98 else []); w = .055; out = [mirror_(hull(t, a, -.01), s) for a in A]; inn = [mirror_(hull(t, a, -.19), s) for a in A]; z = v3((0, 0, w)); R_ = [[v3(o) + z, v3(o) - z, v3(i) - z, v3(i) + z] for o, i in zip(out, inn)]; loft(R_, BEAM, 30, a=False, b=e < .98)
    for s in (-1, 1):                                                   # the posts of the bulwark, and the rail on them
        for t in (.07, .16, .25, .34, .77, .84, .91):
            y, w, a = deckat(t)
            with section(*BONES[secs(t)]): P, Q = v3(mirror_(hull(t, a - .03, -.02), s)), v3(mirror_(hull(t, 1, -.02), s)); z = v3((0, 0, .05)); i = v3((-s * .12, 0, 0)); loft([[P + z, P - z, P - z + i, P + z + i], [Q + z, Q - z, Q - z + i, Q + z + i]], BEAM, 30, a=False, b=False)
        for (a, b) in ((0, .335), (.335, .605), (.70, .84), (.84, 1)) if s < 0 else ((0, .30), (.385, .665), (.665, .84), (.84, 1)):
            T_ = [a] + [t for t in ST if a + .01 < t < b - .01] + [b]
            with section(*BONES[secs((a + b) / 2)]): loft([[v3(mirror_(hull(t, 1, .0), s)) + v3((s * x, y, 0)) for x, y in ((.09, .0), (.09, .07), (-.14, .07), (-.14, .0))] for t in T_], S('wood', lambda p, n: mix('#6f6455', '#b3a58e', .5 + .4 * nz(p, 1, 3))), 30, a=a in (.385, .70), b=b in (.30, .605))

def stem():
    with section(*BONES[2]):
        R_ = []
        for a in (.10, .35, .62, .85, 1.04): p = hull(1, a); w = .11; R_.append([(w, p[1], p[2] - .10), (w, p[1] + .03, p[2] + .16), (-w, p[1] + .03, p[2] + .16), (-w, p[1], p[2] - .10)])
        loft(R_, BEAM, 30)
    with section(*BONES[0]):
        loft([[(x, y, z) for x, z in ((.10, -9.75), (.10, zf), (-.10, zf), (-.10, -9.75))] for y, zf in ((.0, -6.2), (.55, -6.9), (1.3, -8.4))], BEAM, 30, a=False)
        loft([[(x, y, z) for x, z in ((.045, -10.05), (.045, z1), (-.045, z1), (-.045, -10.05))] for y, z1 in ((.05, -11.05), (1.1, -11.15), (2.1, -10.75))], IRON, 30)      # the rudder
        rod_([(0, .95, -9.70), (0, .95, -10.02)], [.13, .07], IRON, 6, 1, (0, 1, 0), a=False)
        for i in range(3):
            a = i / 3 * TAU + .5; u, w = v3((cos(a), math.sin(a), 0)), v3((-math.sin(a), cos(a), 0)); c = v3((0, .95, -9.86)); P = [c + u * r + w * b * .5 + v3((0, 0, z)) for r, b, z in ((.1, -.10, -.04), (.45, -.36, -.08), (.68, -.14, -.05), (.68, .14, .05), (.45, .36, .08), (.1, .10, .04))]
            for q in (-1, 1): skin_([tuple(p + v3((0, 0, .008 * q))) for p in P], [list(range(6))], S('iron', lambda p, n: mix('#4e4a2c', '#8a6a3c', .5 + .5 * nz(p, 3, 3))), 30, lambda f: f - v3((0, 0, q)))

def deck():
    X = [-.98, -.66, -.34, -.02, .32, .66, .98]; Z = [-11.6, -10.3, -8.6, -6.6, -4.6, -2.6, -.9, .8, 2.6, 4.0, 6.2, 8.0, 9.3]; gone = {(2, 6), (3, 6), (2, 7), (3, 7), (4, 6), (4, 7), (1, 7), (4, 8), (5, 5), (5, 6), (3, 10), (0, 9)}
    def at_(i, z, d=0): t = dz(z); y, w, _ = deckat(t); x = X[i] * (w - .03); return (x, y + .14 * (1 - (x / w) ** 2) - d, z)
    for i in range(6):
        runs, r = [], []
        for k in range(len(Z) - 1):
            if (i, k) in gone or secs(dz((Z[k] + Z[k + 1]) / 2)) != (secs(dz((Z[r[0]] + Z[r[0] + 1]) / 2)) if r else secs(dz((Z[k] + Z[k + 1]) / 2))): runs.append(r); r = []
            if (i, k) not in gone: r.append(k)
        runs.append(r)
        for r in runs:
            if not r: continue
            zz = [Z[k] for k in r] + [Z[r[-1] + 1]]; jag = lambda q: .35 * (rnd(i, q, 'j') - .5) * ((i, r[-1] + 1) in gone if q == zz[-1] else (i, r[0] - 1) in gone if q == zz[0] else 0); gap = lambda p, e: (p[0] + e, p[1], p[2])
            with section(*SECTIONS[secs(dz((zz[0] + zz[-1]) / 2))]):
                ck = rnd(i, r[0]); strip([[gap(at_(i, z + jag(z)), .012) for z in zz], [gap(at_(i + 1, z + jag(z)), -.012) for z in zz]], S('wood', lambda p, n: mix('#6a5f50', '#a4977f', .25 + .5 * ck + .4 * nz(p, 1.1, i))), (0, 1, 0), 30)
                if any(3 < k < 10 for k in r): strip([[at_(i, z + jag(z), .06) for z in zz], [at_(i + 1, z + jag(z), .06) for z in zz]], DARK, (0, -1, 0), 30)
    for z in (-2.3, -1.1, .2, 1.5, 2.8):                                # beams under it
        with section(*BONES[1]): y, w, _ = deckat(dz(z)); x0, x1 = (-w, w) if z not in (.2,) else (-w, -.5); loft([[(x, y - .02 + .14 * (1 - (x / w) ** 2) - h_, z + q) for h_, q in ((0, .06), (0, -.06), (.17, -.06), (.17, .06))] for x in ([x0, 0, x1] if x1 > 0 else [x0, x1])], BEAM, 30)
    with section(*BONES[1]):                                         # the frame of the hatch, one side of it has gone
        m = S('wood', lambda p, n: mix('#5c5144', '#9a8b73', .5 + .5 * nz(p, 1.3, 8))); W_ = .07
        for a, b in (((-1.18, -2.45), (-1.18, 2.75)), ((-1.18, -2.45), (1.20, -2.45)), ((-1.18, 2.75), (.55, 2.95))): loft([[(x + (W_ if a[0] == b[0] else 0) * q, dk(x, z) + h_, z + (0 if a[0] == b[0] else W_) * q) for q, h_ in ((-1, -.1), (1, -.1), (1, .36), (-1, .36))] for x, z in (a, b)], m, 30)

def house():
    """the wheelhouse: boards, windows without glass, the door has gone"""
    x0, x1, z0, z1 = -1.42, 1.42, -8.5, -4.5; y0 = 2.95; y1 = 5.50; t_ = .07; paintd = S('wood', lambda p, n: mix(mix('#7d7160', '#a39782', .5 + .5 * nz(p, 1.2, 4)), '#e6dfcb', smooth(-.25, .25, nz(p, .8, 11) + .25 * nz(p, 3, 1) + .12 * (p[1] - 4.2)))); dark = S('wood', lambda p, n: mix('#2e2822', '#5a5044', .5 + .4 * nz(p, 1.6, 2)))
    def wall(o, d, L, holes, sill, head, door=None):
        """o: a corner, d: which way it runs, L long. holes: [(a, b), ...] between sill and head"""
        o, d = v3(o), v3(d); nrm = np.cross((0, 1, 0), d); nrm = nrm if nrm.dot(o + d * L / 2 - v3((0, 4, -6.5))) > 0 else -nrm; P = lambda u, y, q: o + d * u + v3((0, y - o[1], 0)) - nrm * q; R_ = []; E = [0] + [e for h in holes for e in h] + [L]
        bot = y0 - .0
        if door: R_ += [(0, door[0], bot, y1), (door[1], L, bot, y1), (door[0], door[1], 4.95, y1)]
        else: R_ += [(0, L, bot, sill), (0, L, head, y1)] + [(E[i], E[i + 1], sill, head) for i in range(0, len(E), 2)]
        for a, b, c, e in R_:
            for q, m, k in ((0, paintd, 1), (t_, dark, -1)): skin_([P(a, c, q), P(b, c, q), P(b, e, q), P(a, e, q)], [[0, 1, 2, 3]], m, 30, lambda f: f - nrm * k)
        for a, b in ([door] if door else holes):
            lo_, hi = (bot, 4.95) if door else (sill, head)
            for (u0, v0), (u1, v1) in (((a, lo_), (a, hi)), ((b, lo_), (b, hi)), ((a, hi), (b, hi))) + ((((a, lo_), (b, lo_)),) if not door else ()): skin_([P(u0, v0, 0), P(u1, v1, 0), P(u1, v1, t_), P(u0, v0, t_)], [[0, 1, 2, 3]], paintd, 30, lambda f: 2 * f - P((a + b) / 2, (lo_ + hi) / 2, t_ / 2))
    with section('ship_h', (0, 4, -7)):
        wall((x0, y0, z1), (1, 0, 0), 2.84, [(.18, .94), (1.06, 1.78), (1.90, 2.66)], 4.28, 5.05); wall((x0, y0, z0), (1, 0, 0), 2.84, [], 4.2, 5, door=(.30, 1.05))
        for x in (x0, x1): wall((x, y0, z0), (0, 0, 1), 4.0, [(1.15, 1.85), (2.45, 3.70)] if x > 0 else [(.60, 1.35), (2.45, 3.70)], 4.28, 5.05)
        roof = S('wood', lambda p, n: mix('#5d4a3c', '#93806a', .5 + .5 * nz(p, 1.1, 6))); R1 = lambda x, z: 5.60 + .10 * (1 - (x / 1.7) ** 2) - .10 * smooth(-7.2, -8.9, z) * (x > 0) - .05 * nz((x, 0, z), .9, 3); xs, zs = [-1.72, -.6, .55, 1.72], [-8.86, -7.4, -5.9, -4.10]
        C_ = [(i, k) for i in range(3) for k in range(3) if (i, k) != (2, 0)]
        for i, k in C_:
            q = [(xs[i], zs[k]), (xs[i + 1], zs[k]), (xs[i + 1], zs[k + 1]), (xs[i], zs[k + 1])]
            for h_, m, d in ((0, roof, 1), (-.09, dark, -1)): skin_([(x, R1(x, z) + h_, z) for x, z in q], [[0, 1, 2, 3]], m, 30, lambda f: f - v3((0, d, 0)))
            for e, (di, dk_) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if (i + di, k + dk_) not in C_: a, b = q[e], q[(e + 1) % 4]; skin_([(a[0], R1(*a), a[1]), (b[0], R1(*b), b[1]), (b[0], R1(*b) - .09, b[1]), (a[0], R1(*a) - .09, a[1])], [[0, 1, 2, 3]], roof, 30, lambda f: f - v3((di, 0, dk_)))
        # the funnel behind it, an air pipe
        n = 8; c = (.55, -9.35); rr = [(2.95, .46), (5.45, .43), (5.55, .47), (5.68, .47)]; tint = S('iron', lambda p, n_: mix(mix('#54291d', '#7c3a27', .5 + .5 * nz(p, 1.5, 2)), '#c9bda2', .55 * (4.75 < p[1] < 5.15)))
        rg = [[(c[0] + r * cos(a), y, c[1] + r * math.sin(a) - .06 * (y - 3)) for a in (i / n * TAU for i in range(n))] for y, r in rr]; rg = rg[:1] + [[(x, 4.75, z) for x, _, z in [tuple((v3(a) * .28 + v3(b) * .72)) for a, b in zip(rg[0], rg[1])]]] + rg[1:]; loft(rg, tint, 40, a=False, b=False); inn = [[(c[0] + .38 * cos(a), y, c[1] + .38 * math.sin(a) - .06 * (y - 3)) for a in (i / n * TAU for i in range(n))] for y in (5.68, 5.0)]
        V = [p for r in inn for p in r]; skin_(V + [p for p in rg[-1]], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[2 * n + i, 2 * n + (i + 1) % n, (i + 1) % n, i] for i in range(n)], S('iron', lambda p, n_: '#2a1c15'), 40, lambda f: (2 * f[0] - c[0], f[1] - .25, 2 * f[2] - c[1] + .16)); skin_(inn[1], [list(range(n))], S('plain', lambda p, n_: '#0d0b0a'), 40, lambda f: f - v3((0, 1, 0)))

def gear():
    MZ = 4.05; y = dk(0, MZ); MAST = S('wood', lambda p, n: mix('#54463a', '#9c8d77', .45 + .4 * nz(p, 1.5, 6))); ROPE = S('plain', lambda p, n: mix('#3a322b', '#6b5d4c', .5 + .5 * nz(p, 2, 1)))
    head = v3((.05, y + 6.9, MZ - .22))
    with section('ship_m', (-1.6, 6, 3)):
        rod_([(0, y - .1, MZ), (.02, y + 3.4, MZ - .10), (.05, y + 7.15, MZ - .24)], [.165, .135, .085], MAST, 6, 1, (0, 0, 1), a=False, sharp=60); rod_([(-.85, y + 5.6, MZ - .18), (.85, y + 5.72, MZ - .18)], .055, MAST, 4, 1, (0, 1, 0), sharp=30, turn_=PI / 4)
        rod_([(.0, y + 1.0, MZ - .20), (-.15, y + 2.7, MZ - 2.4), (-.35, y + 4.1, MZ - 4.5)], [.085, .095, .06], MAST, 6, 1, (1, 0, 0), sharp=60); rod_([head - v3((0, .25, 0)), (-.35, y + 4.1, MZ - 4.5)], .02, ROPE, 3, a=False, b=False)
        for w in (.9,): loft([[(cos(a) * r, y + w + h_, MZ - .06 + math.sin(a) * r) for a in (i / 6 * TAU for i in range(6))] for h_, r in ((-.05, .185 - w * .012), (.05, .185 - w * .012))], IRON, 40)
        for s, z, up in ((1, 2.9, 5.6), (1, 4.9, 5.6), (-1, 2.9, 5.6)): p = mirror_(hull(dz(z), 1), s); rod_([(s * .8, y + up, MZ - .18), (p[0] - s * .05, p[1], z)], .021, ROPE, 3, a=False, b=False)
        rod_([(-.8, y + 5.6, MZ - .18), (-.98, y + 4.2, MZ + .1), (-.90, y + 2.9, MZ + .12)], .018, ROPE, 3, a=False, b=False)      # this one has parted
    with section(*BONES[2]):
        z = 6.3; y = dk(0, z); ax = y + .55                              # the winch
        for x in (-.75, .75): loft([[(x + q, h_, z + d) for q, d in ((-.05, w), (.05, w), (.05, -w), (-.05, -w))] for h_, w in ((y - .02, .48), (y + .80, .20))], IRON, 30, a=False)
        rod_([(-1.20, ax, z), (1.20, ax, z)], .06, IRON, 5, 1, (0, 1, 0), sharp=60); rod_([(-.66, ax, z), (.66, ax, z)], .21, S('iron', lambda p, n: mix('#4a3626', '#7b6242', .5 + .5 * math.sin(p[0] * 46))), 6, 1, (0, 1, 0), a=False, b=False)
        for x in (-.66, 0, .62): rod_([(x, ax, z), (x + .05, ax, z)], .40, IRON, 7, 1, (0, 1, 0), sharp=40)
        for s in (-1, 1): rod_([(s * .86, ax, z), (s * 1.14, ax, z)], [.13, .17], IRON, 6, 1, (0, 1, 0), sharp=50)
    with section(*BONES[1]):                                         # the iron bow over which the net went out
        t0, t1 = dz(-3.9), dz(-5.0); w = [hull(t, 1)[0] - .22 for t in (t0, t1)]; y0 = [dk(x, z) for x, z in ((w[0], -3.9), (w[1], -5.0))]; rod_([(-w[1], y0[1], -5.0), (-w[1] - .12, y0[1] + 2.0, -4.85), (-w[1] - .22, y0[1] + 2.55, -4.45), (-w[0] - .12, y0[0] + 2.0, -4.05), (-w[0], y0[0], -3.9)], .075, IRON, 4, 1, (1, 0, 0), a=False, b=False, sharp=30, turn_=PI / 4)

def litter():
    """planks that came off and lie beside her: drawn where they lie, not heeled"""
    was = TURN[:]; TURN[0], TURN[1] = np.eye(3), np.zeros(3)
    with section(*SECTIONS[1]):
        for i, (a, b, w, up) in enumerate((((3.9, .03, -2.9), (4.5, .05, .9), .30, (.05, 1, 0)), ((3.35, .55, .2), (5.0, .02, 1.9), .28, (-.3, 1, .1)), ((4.5, .05, 1.9), (3.9, .09, 3.7), .30, (-.1, 1, 0)))): plank(a, b, w, .055, S('wood', board(('l', i))), up)
    TURN[:] = was
lie(); planks(); frames(); stem(); deck(); house(); gear(); litter()

def ship_lo():
    T_ = [0, .10, .26, .50, .74, .90, 1.]; A = [.15, .50, .80, 1.]; col = S('wood', lambda p, n: mix(RED if p[1] < 1.9 else TEAL, '#94887a', .42 + .3 * nz(p, .8, 7))); ins = S('wood', lambda p, n: mix('#4b4238', '#80735f', .5)); wood = S('wood', lambda p, n: '#857a68')
    for Ts in (T_,):
        with section('ship_lo', (0, 0, 0), .4):
            for s in (-1, 1):
                strip([[mirror_(hull(t, a), s) for t in Ts] for a in A], col, (s, .01, 0), 40); strip([[mirror_(v3(hull(t, 1)) - v3((.05, 0, 0)), s) for t in Ts], [(s * deckat(t)[1], deckat(t)[0], (t - .5) * LEN) for t in Ts]], ins, (-s, .2, 0), 40)
            strip([[(s * deckat(t)[1], deckat(t)[0] + .03, (t - .5) * LEN) for t in Ts] for s in (-1, 1)], wood, (0, 1, 0), 40); hole = S('plain', lambda p, n: '#1a1613')
            P = [mirror_(hull(0, a), s) for a in (.3, 1) for s in (-1, 1)]; skin_(P, [[0, 1, 3, 2]], col, 30, lambda c: c + v3((0, 0, 1)))
            strip([[hull(t, a, .07) for t in (.42, .50, .59)] for a in (EDGE[3], EDGE[5], EDGE[7])], hole, (1, 0, 0)); strip([[(x, dk(0, z) + .12, z) for z in (-1.8, 2.6)] for x in (-1.1, .7)], hole, (0, 1, 0))
    with section('ship_lo', (0, 0, 0), .4):
        pw = S('wood', lambda p, n: '#c9c0ab'); dk2 = S('plain', lambda p, n: '#241f1b')
        for y0, y1, m in ((2.9, 4.28, pw), (4.28, 5.05, dk2), (5.05, 5.6, pw)): loft([[(x, y, z) for x, z in ((-1.42, -8.5), (1.42, -8.5), (1.42, -4.5), (-1.42, -4.5))] for y in (y0, y1)], m, 30, a=False, b=False)
        plank((0, 5.63, -8.86), (0, 5.63, -4.1), 3.44, .10, S('wood', lambda p, n: '#7b6a57')); loft([[(.55 + .46 * cos(a), y, -9.45 + .46 * math.sin(a)) for a in (i / 5 * TAU for i in range(5))] for y in (2.9, 5.65)], S('iron', lambda p, n: '#6a3323'), 40, a=False)
    with section('ship_lo', (0, 0, 0), .4): y = dk(0, 4.05); m = S('wood', lambda p, n: '#7b6e5d'); rod_([(0, y, 4.05), (.05, y + 7.1, 3.8)], [.17, .10], m, 4, a=False, b=False); rod_([(0, y + 1, 3.85), (-.35, y + 4.1, -.45)], [.09, .07], m, 3, a=False, b=False); rod_([(-.85, y + 5.6, 3.87), (.85, y + 5.7, 3.87)], .06, m, 3, a=False, b=False)
ship_lo()
if os.environ.get('CLASH'):                                             # how wide she is where a car can touch her: for the bodies in sea.js
    for y0, y1 in ((.2, .9), (1., 1.8)):
        for z in range(-12, 13, 2):
            X = [q[0] for q in (TURN[0] @ v3(mirror_(hull(t, a), s)) + TURN[1] for s in (-1, 1) for a in span(.02, 1, 40) for t in span(0, 1, 60)) if abs(q[2] - z) < .5 and y0 < q[1] < y1]; print('  hull at y', y0, 'z', z, 'x', *([round(min(X), 2), round(max(X), 2)] if X else []))
TURN[0], TURN[1] = np.eye(3), np.zeros(3)
for k, l in BINS.items(): P = np.concatenate([[[0, 0, 0]]] + [x[0] for x in l]); assert (P.max(0) - P.min(0)).max() < 9.8, f'{k[0]} is too long: {P.min(0)} {P.max(0)} ' + str([(round(x[0][:, 2].min(), 1), round(x[0][:, 2].max(), 1)) for x in l if np.ptp(x[0][:, 2]) > 6])
K.ANCHOR.clear(); K.ANCHOR['radio'] = 0; write('wildsea')
