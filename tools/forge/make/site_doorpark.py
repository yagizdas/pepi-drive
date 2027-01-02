"""The Park of Doors: a frame for every kind of door, their leaves, the gate, the kiosk's roof, lamp and chain (src/art/doorpark.js puts them up)

A frame is two posts and a head, each the size of the solid it leaves with. *_post is the LEFT one (the game mirrors it for the right); x 0 the middle of the door, y 0 the ground, z 0 the door. The leaf is .92 x 2.10, from y .07.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
BRASS, IRON, DARK, INK = '#c29a4c', '#3c403e', '#2a2c2a', '#141210'
H, D = 2.10, .044                                                       # a door leaf


# ------------------------------------------------------------------ surfaces made of few faces (the same as in site_motelfit.py)
def patch(fs, mat, sharp=50):
    """[(corners, roughly where it looks), ...]: corners in the same place are one, so edges flatter than `sharp` are shaded round"""
    V, at_, I = [], {}, []
    for p, n in fs:
        p = [v3(q) for q in p]; k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); p = p if k.dot(v3(n)) > 0 else p[::-1]; f = []
        for q in p:
            key = tuple(np.round(q, 5)); f.append(at_.setdefault(key, len(V)))
            if f[-1] == len(V): V.append(tuple(map(float, q)))
        I.append(f)
    if FLIP[0]: V = [(x, y, -z) for x, y, z in V]; I = [f[::-1] for f in I]
    me = bpy.data.meshes.new('p'); me.from_pydata([g(v) for v in V], [], I); o = bpy.data.objects.new('p', me); F.put(o, mat); o['sharp'] = sharp; me.polygons.foreach_set('use_smooth', [True] * len(I)); return take(o)      # not mesh(): that turns open surfaces round
FLIP = [0]                                                              # 1: what patch() makes looks the other way, z turned round



def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTF', sharp=50, zt=None):
    """a box with only some of its faces. F +z, K -z, T up, B down. zt: z of the front at the top, when it slopes"""
    a = z1; b = z1 if zt is None else zt; f = {'F': ([(x0, y0, a), (x1, y0, a), (x1, y1, b), (x0, y1, b)], (0, 0, 1)), 'K': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'T': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, b), (x0, y1, b)], (0, 1, 0)), 'B': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, a), (x0, y0, a)], (0, -1, 0)),
        'L': ([(x0, y0, z0), (x0, y0, a), (x0, y1, b), (x0, y1, z0)], (-1, 0, 0)), 'R': ([(x1, y0, z0), (x1, y0, a), (x1, y1, b), (x1, y1, z0)], (1, 0, 0))}; return patch([f[s] for s in sides], mat, sharp)


def stud(p, n, rad, mat, k=6, high=.35):
    """the head of a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    N = [unit(n + (q - p) / rad * .9) for q in c]; K._raw([t] + c, [n] + N, [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)


def dish(f, z, s, steps, mat, floor=True):
    """a field pressed into a face that looks to s: steps [(how far inwards, how deep), ...]"""
    x0, x1, y0, y1 = f; q = [(0, 0)] + steps; F = []; c = lambda i, d: [(x0 + i, y0 + i, z - s * d), (x1 - i, y0 + i, z - s * d), (x1 - i, y1 - i, z - s * d), (x0 + i, y1 - i, z - s * d)]
    for (i0, d0), (i1, d1) in zip(q, q[1:]):
        a, b = c(i0, d0), c(i1, d1); m = d1 - d0
        for k, n in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))): j = (k + 1) % 4; F.append(([a[k], a[j], b[j], b[k]], (n[0] * m, n[1] * m, s * (i1 - i0))))
    if floor: F.append((c(*q[-1]), (0, 0, s)))
    patch(F, mat)


def holed(x0, x1, y0, y1, z, holes, mat, s=1):
    """a flat field that looks to s * z, with openings [(x0, x1, y0, y1)]"""
    ys = sorted({y0, y1, *(v for h in holes for v in h[2:])}); fs = []
    for a, b in zip(ys, ys[1:]):
        c = x0
        for h in sorted(h for h in holes if h[2] <= a and h[3] >= b) + [(x1, x1, 0, 0)]:
            if h[0] - c > 1e-6: fs.append(([(c, a, z), (h[0], a, z), (h[0], b, z), (c, b, z)], (0, 0, s)))
            c = h[1]
    return patch(fs, mat)


def lid(x0, x1, y0, y1, z, t, mat, s=1, e=.006):
    """a plate on a face, its edges broken"""
    a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; b = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]
    patch([([(*p, z + s * t) for p in b], (0, 0, s))] + [([(*a[i], z), (*a[(i + 1) % 4], z), (*b[(i + 1) % 4], z + s * t), (*b[i], z + s * t)], n) for i, n in enumerate(((0, -1, .3 * s), (1, 0, .3 * s), (0, 1, .3 * s), (-1, 0, .3 * s)))], mat, 25)


def leaf(W, fields, mat, e=.004, through=False):
    for s in (1, -1):
        z = s * D / 2; holed(-W / 2 + e, W / 2 - e, -H / 2 + e, H / 2 - e, z, fields, mat, s); r = [(-W / 2 + e, -H / 2 + e), (W / 2 - e, -H / 2 + e), (W / 2 - e, H / 2 - e), (-W / 2 + e, H / 2 - e)]; o = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
        patch([([(*r[i], z), (*r[(i + 1) % 4], z), (*o[(i + 1) % 4], z - s * e), (*o[i], z - s * e)], (n[0], n[1], s)) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], mat)
    z = D / 2 - e; patch([([(*o[i], z), (*o[(i + 1) % 4], z), (*o[(i + 1) % 4], -z), (*o[i], -z)], n) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], mat)
    if through:
        for f in fields: x0, x1, y0, y1 = f; patch([([(*a, D / 2), (*b, D / 2), (*b, -D / 2), (*a, -D / 2)], n) for a, b, n in (((x0, y0), (x1, y0), (0, 1, 0)), ((x1, y0), (x1, y1), (-1, 0, 0)), ((x1, y1), (x0, y1), (0, -1, 0)), ((x0, y1), (x0, y0), (1, 0, 0)))], mat)
def hinges(W, ys=(-.76, 0, .76)):
    for y in ys: cyl(.0095, .11, (-W / 2 + .001, y, D / 2 + .006), M('bare', '#77756e'), seg=5, r=0); crate(-W / 2 + .004, -W / 2 + .045, y - .05, y + .05, D / 2 - .001, D / 2 + .0025, M('bare', '#85837b'), 'RBTF')


box_ = lambda x0, x1, y0, y1, z, mat, sides='LRTFK': crate(x0, x1, y0, y1, -z, z, mat, sides)      # the same before and behind
def ext(sec, y0, y1, mat, top=False, sharp=40):
    """a section [(x, z), ...], closed, pulled up from y0 to y1"""
    A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(sec, sec[1:] + sec[:1])); k = 1 if A > 0 else -1
    patch([([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (k * (b[1] - a[1]), 0, -k * (b[0] - a[0]))) for a, b in zip(sec, sec[1:] + sec[:1])] + ([([(x, y1, z) for x, z in sec], (0, 1, 0))] if top else []), mat, sharp)
def arc(cx, cy, R, a0, a1, n): return [(cx + R * cos(math.radians(a)), cy + R * sin(math.radians(a))) for a in span(a0, a1, n + 1)]
def band(I_, O, z, mat, io='IO', sharp=40, ends=False):
    """between two lines of as many points, z thick to both sides. io: whether its inner and outer edge are there"""
    fs = []; c = np.mean(np.array(I_ + O), axis=0)
    for i in range(len(I_) - 1):
        a, b, p, q = I_[i], I_[i + 1], O[i], O[i + 1]; n = ((p[0] + q[0] - a[0] - b[0]), (p[1] + q[1] - a[1] - b[1]))
        for s in (1, -1): fs.append(([(*a, s * z), (*b, s * z), (*q, s * z), (*p, s * z)], (0, 0, s)))
        if 'I' in io: fs.append(([(*a, -z), (*b, -z), (*b, z), (*a, z)], (-n[0], -n[1], 0)))
        if 'O' in io: fs.append(([(*p, -z), (*q, -z), (*q, z), (*p, z)], (n[0], n[1], 0)))
    if ends:
        for k, j in ((0, 1), (-1, -2)): a, p = I_[k], O[k]; fs.append(([(*a, -z), (*a, z), (*p, z), (*p, -z)], (a[0] - I_[j][0], a[1] - I_[j][1], 0)))
    patch(fs, mat, sharp)
def board(pts, z, mat, sides=True):
    """an outline (x, y) as a board, z thick to both sides"""
    A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])); k = 1 if A > 0 else -1
    patch([([(*p, s * z) for p in pts], (0, 0, s)) for s in (1, -1)] + ([([(*a, -z), (*b, -z), (*b, z), (*a, z)], (k * (b[1] - a[1]), -k * (b[0] - a[0]), 0)) for a, b in zip(pts, pts[1:] + pts[:1])] if sides else []), mat, 30)
def face2(pts, z, mat):
    """something flat on both faces"""
    patch([([(*p, s * z) for p in pts], (0, 0, s)) for s in (1, -1)], mat)
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def bar2(a, b, t, z, mat): a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0])) * t / 2; board([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], z, mat)
def strut(a, b, t, mat):
    """a square stick from a to b, without ends"""
    a, b = v3(a), v3(b); d = unit(b - a); u = unit(np.cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 0, 1))); w = np.cross(d, u); c = [u * i * t / 2 + w * j * t / 2 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    patch([([a + c[i], a + c[(i + 1) % 4], b + c[(i + 1) % 4], b + c[i]], c[i] + c[(i + 1) % 4]) for i in range(4)], mat, 30)
def studs2(pts, z, rad, mat, k=5):
    for x, y in pts:
        for s in (1, -1): stud((x, y, s * z), (0, 0, s), rad, mat, k, .6)


# ------------------------------------------------------------------ 1. a white front door with pilasters and a fan light
W_ = lambda c='#efe8d6': M('wood', c, 'trim')
@part
def front_post():
    w = W_(); crate(-.72, -.475, 0, .26, -.135, .135, W_('#e2dac6'), 'LRTFK'); box_(-.715, -.465, 2.05, 2.09, .125, w, 'LRBTFK'); box_(-.735, -.465, 2.12, 2.2, .145, w, 'LRBTFK'); box_(-.70, -.475, 2.09, 2.12, .11, W_('#d8d0bc'), 'LRFK')
    for a, b in ((.26, .40), (.40, 1.90), (1.90, 2.05)): box_(-.70, -.475, a, b, .11, w, 'LRFK')
    for x in (-.635, -.54): face2(rect(x - .020, x + .020, .36, 1.95), .1125, W_('#b9af98'))
@part
def front_head():
    w = W_(); box_(-.75, .75, 2.178, 2.315, .125, w, 'LRBFK'); box_(-.80, .80, 2.315, 2.36, .165, w, 'LRBTFK'); n = 8; c = (0, 2.36); band(arc(*c, .47, 0, 180, n), arc(*c, .60, 0, 180, n), .09, w, 'I'); band(arc(*c, .60, 0, 180, n), arc(*c, .635, 0, 180, n), .115, W_('#e2dac6'), 'O')
    for a in (45, 90, 135): bar2(arc(*c, .15, a, a, 1)[0], arc(*c, .48, a, a, 1)[0], .020, .016, w)
    band(arc(*c, .12, 0, 180, 4), arc(*c, .16, 0, 180, 4), .020, w, ""); board([(-.055, 2.80), (.055, 2.80), (.085, 3.03), (-.085, 3.03)], .135, w)
    patch([([(x, y, 0) for x, y in arc(*c, .48, 0, 180, n)], (0, 0, 1))], M('glass', '#cfe0da'))

# ------------------------------------------------------------------ 2. red lacquer and brass, steps going up
RED = '#8c1712'
@part
def red_post():
    r, b = M('plastic', RED), M('bare', BRASS); ext([(-.475, .09), (-.475, -.09), (-.62, -.09), (-.66, -.06), (-.66, .06), (-.62, .09)], .20, 2.2, r, sharp=60); box_(-.675, -.470, 0, .20, .102, b, 'LRTFK')
    for x in (-.555, -.525): box_(x - .006, x + .006, .24, 2.2, .094, b, 'LRFK')
@part
def red_head():
    r, b = M('plastic', RED), M('bare', BRASS)
    for w, y0, y1, z in ((.70, 2.178, 2.38, .10), (.53, 2.395, 2.53, .085), (.36, 2.545, 2.67, .07)): box_(-w, w, y0, y1, z, r, 'LRBFK' if y0 < 2.3 else 'LRFK'); box_(-w - .012, w + .012, y1, y1 + .015, z + .012, b, 'LRBTFK')
    face2(arc(0, 2.215, .085, 0, 180, 6), .108, b)
    for i in range(7): a = math.radians(14 + i * 25.3); L = .34 - .10 * abs(i - 3) / 3; c, s = cos(a), sin(a); face2([(.11 * c - .010 * s, 2.215 + .11 * s + .010 * c), (.11 * c + .010 * s, 2.215 + .11 * s - .010 * c), (min(.56, L * 1.5) * c, 2.215 + min(.155, L * s))], .104, b)

# ------------------------------------------------------------------ 3. steel, as in a ship under water
NAVY = lambda c='#ffffff': M('steel', c, 'steel')
@part
def hatch_post():
    p, b = NAVY(), M('bare', '#9a9c98'); box_(-.72, -.475, 0, 2.2, .055, p, 'LRFK'); box_(-.535, -.474, 0, 2.2, .115, NAVY('#e6e6e6'), 'LRTFK'); box_(-.735, -.70, 0, 2.2, .085, NAVY('#d8d8d8'), 'LRTFK'); studs2([(-.617, .55 + i * 1.1) for i in range(2)], .055, .024, b, 4)
    for c, a0, y in (((-.300, 2.012), 180, 2.2),):      # the corners of the opening are round
        A_ = arc(*c, .186, 90, 180, 3); k = (-.475, y)
        patch([([(*k, s * .05), (*A_[i], s * .05), (*A_[i + 1], s * .05)], (0, 0, s)) for i in range(3) for s in (1, -1)] + [([(*A_[i], -.05), (*A_[i + 1], -.05), (*A_[i + 1], .05), (*A_[i], .05)], (c[0] - A_[i][0], c[1] - A_[i][1], 0)) for i in range(3)], p, 40)
@part
def hatch_head():
    p, b = NAVY(), M('bare', '#9a9c98'); o = [(-.735, 2.2), (.735, 2.2), (.735, 2.36), (.60, 2.50), (-.60, 2.50), (-.735, 2.36)]; board(o, .055, p); box_(-.535, .535, 2.178, 2.255, .115, NAVY('#e6e6e6'), 'LRBTFK'); I_ = [(-.71, 2.2), (-.71, 2.35), (-.59, 2.475), (.59, 2.475), (.71, 2.35), (.71, 2.2)]; band(I_, [(x * 1.02, y + .012 * (y > 2.2)) for x, y in (o[0], o[5], o[4], o[3], o[2], o[1])], .085, NAVY('#d8d8d8'))
    studs2([(-.60, 2.375), (.60, 2.375)], .055, .024, b, 4)

# ------------------------------------------------------------------ 4. stone, a pointed arch
ST = lambda c='#cbbd9c': M('concrete', c)
@part
def church_post():
    s = ST(); box_(-.80, -.475, 0, .28, .17, ST('#b5a78a'), 'LRTFK'); ext([(-.475, .05), (-.475, -.05), (-.545, -.05), (-.545, -.125), (-.72, -.125), (-.76, -.085), (-.76, .085), (-.72, .125), (-.545, .125), (-.545, .05)], .28, 2.2, s, sharp=20)
    for z in (-.095, .095): cyl(.034, 1.72, (-.510, 1.14, z), ST('#ddd0b0'), seg=6, r=0)
    box_(-.80, -.470, 2.0, 2.06, .155, ST('#ddd0b0'), 'LRBTFK'); box_(-.775, -.474, 2.06, 2.2, .14, s, 'LRFK')
@part
def church_head():
    s, n, y = ST(), 4, 2.30; box_(-.79, .79, 2.178, y, .15, ST('#ddd0b0'), 'LRBTFK')
    half = lambda R, top: [(-p[0], p[1]) for p in arc(-.5, y, R, 0, top, n)]      # left side, from the spring to the point
    def both(R): a = half(R, math.degrees(math.acos(.5 / R))); return a + [(-x, v) for x, v in a[-2::-1]]
    I_, O, Q = both(.97), both(1.22), both(1.28); band(I_, O, .115, s, 'I', 50); band(O, Q, .145, ST('#ddd0b0'), 'O', 50); board(I_, .045, ST('#a5977b'), False)
    c = (0, 2.62); G = ['#8c2a1c', '#274f7c', '#b8842a', '#2e6a4c']; lead = M('steel', '#23241f'); face2(arc(*c, .285, 0, 315, 7), .049, lead)
    for i in range(6): a0, a1 = i * 60 + 32, i * 60 + 88; face2(arc(*c, .105, a0 + 6, a1 - 6, 1) + arc(*c, .255, a1, a0, 1), .054, M('tile', G[i % 3]))
    face2(arc(*c, .075, 0, 300, 5), .054, M('tile', G[3])); face2([(0, 2.935), (-.055, 2.99), (0, 3.045), (.055, 2.99)], .049, M('tile', G[2]))
    Y = Q[n][1]; board([(-.05, Y - .05), (.05, Y - .05), (.035, Y + .07), (.11, Y + .13), (.045, Y + .17), (0, Y + .29), (-.045, Y + .17), (-.11, Y + .13), (-.035, Y + .07)], .045, ST('#ddd0b0'))

# ------------------------------------------------------------------ 5. a garden gate under a small roof
G_ = lambda c='#ffffff': M('wood', c, 'paint')
@part
def garden_post():
    w = G_(); box_(-.62, -.475, .0, 2.2, .07, w, 'LRFK'); box_(-.64, -.470, 0, .16, .09, M('concrete', '#9c917c'), 'LRTFK'); crate(-.59, -.505, 2.2, 2.30, -.50, .50, w, 'LRBTFK')
    for s in (1, -1): strut((-.5475, 1.74, s * .06), (-.5475, 2.215, s * .42), .06, w)
@part
def garden_head():
    w, t = G_(), M('wood', '#8a5138'); box_(-.74, .74, 2.178, 2.31, .06, w, 'LRBTFK'); ye, yr, ze = 2.285, 2.80, .62; n = 4
    for s in (1, -1):
        for i in range(n):
            a, b = i / n, (i + 1) / n; z0, z1 = ze * (1 - a), ze * (1 - b) - .02 * (i < n - 1); y0, y1 = ye + (yr - ye) * a + .030, ye + (yr - ye) * b + .004; m = M('wood', ('#8a5138', '#7c4630', '#945a3e', '#84492f')[i]); patch([([(-.86, y0, s * z0), (.86, y0, s * z0), (.86, y1, s * z1), (-.86, y1, s * z1)], (0, 1, s)), ([(-.86, y0, s * z0), (.86, y0, s * z0), (.86, y0 - .030, s * z0), (-.86, y0 - .030, s * z0)], (0, 0, s))], m, 10)
        patch([([(-.86, ye, s * ze), (.86, ye, s * ze), (.86, yr - .02, 0), (-.86, yr - .02, 0)], (0, -1, -s * .2))], M('wood', '#6f5138'), 10)
        patch([([(x, ye - .05, s * ze), (x, ye + .035, s * ze), (x, yr + .035, 0), (x, yr - .07, 0)], (q, 0, 0)) for x, q in ((.865, 1), (-.865, -1), (.845, -1), (-.845, 1))], w, 10)
        patch([([(s * .66, 2.31, -.50), (s * .66, 2.31, .50), (s * .66, yr - .03, 0)], (q, 0, 0)) for q in (1, -1)], G_('#d8d8d8'), 10)
    box_(-.88, .88, yr - .015, yr + .045, .035, t, 'LRTFK')

# ------------------------------------------------------------------ 6. a hotel door and the piece of corridor it came with
NUT = lambda c='#5a3422': M('wood', c)
@part
def hotel_post():
    n = NUT(); ext([(-.475, .075), (-.475, -.075), (-.50, -.095), (-.585, -.095), (-.60, -.06), (-.60, .06), (-.585, .095), (-.50, .095)], 0, 2.2, n, sharp=20); box_(-.86, -.60, 0, .14, .078, NUT('#4a2a1b'), 'LTFK'); box_(-.86, -.60, .14, .90, .058, NUT('#6b4029'), 'LFK'); box_(-.86, -.60, .90, .95, .080, n, 'LBTFK')
    for i, c in enumerate(('#d8c79c', '#7d2f2c', '#d8c79c', '#7d2f2c', '#d8c79c')): x = -.86 + i * .052; patch([([(x, .95, s * .058), (x + .052, .95, s * .058), (x + .052, 2.45, s * .058), (x, 2.45, s * .058)], (0, 0, s)) for s in (1, -1)], M('plain', c))
    patch([([(-.86, .95, -.058), (-.86, .95, .058), (-.86, 2.45, .058), (-.86, 2.45, -.058)], (-1, 0, 0))], M('plaster', '#b9aa8c'))      # where the saw went
@part
def hotel_lamp():                                                       # on the left post
    b = M('bare', BRASS); strut((-.73, 1.62, .065), (-.73, 1.62, .15), .014, b); lathe([(.085, 0), (.045, .13), (0, .13)], (-.73, 1.60, .15), M('plastic', '#e9d9ae'), seg=6)
@part
def hotel_head():
    n = NUT(); box_(-.60, .60, 2.178, 2.325, .095, n, 'LRBTFK'); N = 12
    for c, k in (('#d8c79c', 0), ('#7d2f2c', 1)): patch([([(x, 2.325, s * .058), (x + .10, 2.325, s * .058), (x + .10, 2.45, s * .058), (x, 2.45, s * .058)], (0, 0, s)) for i in range(N) if i % 2 == k for x in [-.60 + i * .10] for s in (1, -1)], M('plain', c))
    box_(-.875, .875, 2.45, 2.50, .085, n, 'LRBFK'); box_(-.90, .90, 2.50, 2.555, .115, n, 'LRBTFK')

# ------------------------------------------------------------------ 7. the frame of a very large door that has not come yet (x as for the small ones: the left side), and the small one in it
CAS = [(-1.05, .02), (-1.05, .15), (-1.10, .19), (-1.24, .17), (-1.30, .205), (-1.37, .205), (-1.37, .10)]
@part
def large_post():
    sec = CAS + [(x, -z) for x, z in CAS[::-1]]; w = W_(); ext(sec, .42, 3.72, w, sharp=20); box_(-1.40, -1.03, 0, .42, .225, W_('#e2dac6'), 'LRTFK')
@part
def large_head():
    w = W_(); Y = lambda x: 3.72 - (x + 1.05); S_ = [(Y(x), z) for x, z in CAS]; S_ = S_ + [(y, -z) for y, z in S_[::-1]]; X = lambda y: 1.05 + (y - 3.72)
    patch([([(-X(a[0]), a[0], a[1]), (X(a[0]), a[0], a[1]), (X(b[0]), b[0], b[1]), (-X(b[0]), b[0], b[1])], (0, abs(b[1] - a[1]) * (1 if min(a[0], b[0]) > 3.8 else -1) + (-.3 if a[0] == b[0] == 3.72 else 0) + (1 if a[0] == b[0] == S_[6][0] else 0), (b[0] - a[0]) * (1 if a[1] > 0 else -1) * (1 if b[0] > a[0] else 1))) for a, b in zip(S_, S_[1:] + S_[:1])], w, 20)
    for s in (1, -1): patch([([(s * X(y), y, z) for y, z in S_], (s, 0, 0))], w)
    box_(-1.46, 1.46, 4.04, 4.12, .26, w, 'LRBTFK')
@part
def large_hinges():
    b = M('bare', BRASS)
    for y in (.95, 3.15): crate(-1.053, -1.035, y - .21, y + .21, -.02, .13, b, 'RTBFK'); lathe([(.045, -.23), (.045, .23), (0, .29)], (-1.02, y, .155), b, seg=6)
@part
def large_strike(): b = M('bare', BRASS); crate(1.030, 1.053, 1.75, 2.35, -.085, .085, b, 'LTBFK'); crate(1.026, 1.031, 1.90, 2.08, -.04, .04, M('plain', INK), 'L'); crate(1.026, 1.031, 2.16, 2.26, -.03, .03, M('plain', INK), 'L')
@part
def plain_post(): ext([(-.475, .07), (-.475, -.07), (-.49, -.085), (-.565, -.085), (-.58, -.07), (-.58, .07), (-.565, .085), (-.49, .085)], 0, 2.2, W_(), sharp=20)
@part
def plain_head(): box_(-.58, .58, 2.178, 2.31, .085, W_(), 'LRBTFK'); box_(-.60, .60, 2.31, 2.335, .10, W_(), 'LRBTFK')

# ------------------------------------------------------------------ 8. behind somebody's house
RAW = lambda c='#a08a6c': M('wood', c)
@part
def privy_post():
    ext([(-.475, .065), (-.475, -.065), (-.575, -.075), (-.61, .0), (-.58, .07)], 0, 2.2, RAW('#8d7a60'), sharp=20); box_(-.84, -.59, .18, 2.16, .018, RAW('#9c8870'), 'LRTBFK'); face2(rect(-.722, -.714, .18, 2.16), .0195, M('plain', '#3a3026')); box_(-.86, -.56, .42, .52, .040, RAW(), 'LRTBFK'); box_(-.86, -.56, 1.72, 1.82, .040, RAW(), 'LRTBFK')
@part
def privy_head():
    box_(-.86, .86, 2.178, 2.30, .055, RAW(), 'LRBTFK'); y0, y1, z0, z1 = 2.66, 2.36, .46, -.46; t = M('sheet', '#9a8f80'); n = 8; P = [(-.98 + i * 1.96 / n, .030 * (i % 2)) for i in range(n + 1)]
    for s in (1, -1): patch([([(a, y0 + u + s * .003, z0), (b, y0 + v + s * .003, z0), (b, y1 + v + s * .003, z1), (a, y1 + u + s * .003, z1)], (0, s, 0)) for (a, u), (b, v) in zip(P, P[1:])], t, 20)
    for x in (-.70, .70): strut((x, 2.30, .0), (x, 2.60, .36), .05, RAW('#8d7a60')); strut((x, 2.322, -.44), (x, 2.622, .44), .06, RAW('#8d7a60'))

# ------------------------------------------------------------------ 9. a cell
@part
def cell_post():
    s, f = M('block', '#8f8b80'), M('steel', '#6d7671'); ext([(-.50, .14), (-.50, -.14), (-.84, -.14), (-.84, .14)], 0, 2.2, s, sharp=20); box_(-.505, -.474, 0, 2.2, .155, f, 'LRFK'); patch([([(x, 0, s_ * .155), (x + .07, 0, s_ * .155), (x + .07, 2.2, s_ * .155), (x, 2.2, s_ * .155)], (0, 0, s_)) for x in (-.575,) for s_ in (1, -1)], f)
@part
def cell_head():
    box_(-.90, .90, 2.2, 2.52, .15, M('concrete', '#98938a'), 'LRBTFK'); box_(-.575, .575, 2.178, 2.262, .158, M('steel', '#6d7671'), 'LRBTFK'); i_ = M('bare', '#77756e')
    for i in range(5): x = -.76 + i * .38; patch([([(x - .016, 2.52, z * .016), (x + .016, 2.52, z * .016), (x, 2.68, 0)], (0, .1, z)) for z in (1, -1)] + [([(x + q * .016, 2.52, -.016), (x + q * .016, 2.52, .016), (x, 2.68, 0)], (q, .1, 0)) for q in (1, -1)], i_, 10)

# ------------------------------------------------------------------ 10. a saloon without a town
@part
def saloon_post(): w = M('wood', '#9a6238'); lathe([(.085, .34), (.058, .46), (.070, 1.20), (.085, 1.92)], (-.565, 0, 0), w, seg=6, smooth_=40); box_(-.66, -.475, 0, .34, .095, w, 'LRTFK'); box_(-.66, -.475, 1.92, 2.2, .095, w, 'LRBFK')
@part
def saloon_head():
    w, r = M('wood', '#9a6238'), M('wood', '#7c2c1e'); o = [(-.98, 2.2), (.98, 2.2), (.98, 2.66), (.70, 2.66), (.62, 2.80)] + [(x, 2.80 + .17 * cos(x / .62 * PI / 2)) for x in (.32, 0, -.32)] + [(-.62, 2.80), (-.70, 2.66), (-.98, 2.66)]; board(o, .035, r)
    T_ = o[2:]; q = [(x * 1.02, y + .045) for x, y in T_]; band(T_[:], q, .065, w, 'O', 30, True); box_(-1.0, 1.0, 2.178, 2.27, .075, w, 'LRBTFK')

# ------------------------------------------------------------------ 11. a shop with an awning
@part
def shop_post(): box_(-.58, -.475, .0, 2.2, .065, M('steel', '#ffffff', 'paint'), 'LRFK'); box_(-.76, -.58, 0, .75, .075, M('tile', '#d6cdb2'), 'LTFK'); box_(-.765, -.58, .75, .79, .09, M('steel', '#ffffff', 'paint'), 'LBTFK'); box_(-.76, -.725, .79, 2.2, .04, M('steel', '#ffffff', 'paint'), 'LRFK'); crate(-.725, -.58, .79, 2.2, -.003, .003, M('glass', '#c4d6d2'), 'F')
@part
def shop_head():
    p = M('steel', '#ffffff', 'paint'); box_(-.78, .78, 2.178, 2.80, .085, p, 'LRBTFK'); n = 7; w = 1.72 / n
    for c, k in (('#a8382a', 0), ('#e6dabb', 1)):
        fs = []
        for i in range(k, n, 2):
            a, b = -.86 + i * w, -.86 + (i + 1) * w; m = (a + b) / 2
            for s in (1, -1): fs += [([(a, 2.77, .09), (b, 2.77, .09), (b, 2.42, .66 + .001 * s), (a, 2.42, .66 + .001 * s)], (0, s, s * .5)), ([(a, 2.42, .66 + .001 * s), (b, 2.42, .66 + .001 * s), (b, 2.31, .66 + .001 * s), (m, 2.265, .66 + .001 * s), (a, 2.31, .66 + .001 * s)], (0, 0, s))]
        patch(fs, M('plastic', c), 15)
    for x in (-.84, .84): strut((x * .92, 2.24, .085), (x, 2.41, .64), .018, M('bare', '#77756e'))


# ------------------------------------------------------------------ leaves: origin in the middle, hinge at -x, both faces
def knob2(x, y, mat, rad=.030):
    for s in (1, -1): lathe([(rad * .9, 0), (.010, .012), (rad, .042), (0, .060)], (x, y, s * D / 2), mat, 'z' if s > 0 else '-z', seg=7, smooth_=60)
def plate2(x0, x1, y0, y1, mat, t=.004, lift=0.):
    for s in (1, -1): lid(x0, x1, y0, y1, s * (D / 2 + lift), t, mat, s, .003)
def panels(G, mat, deep=.011, edge=.016):
    for s in (1, -1):
        for g_ in G: dish(g_, s * D / 2, s, [(edge, deep)], mat)
P_ = lambda c='#ffffff', s='wood': M(s, c, 'door')
WL = .92
@part
def leaf_front():
    b = M('bare', BRASS); G = [(-.36, -.045, -.10, .93), (.045, .36, -.10, .93), (-.36, -.045, -.90, -.36), (.045, .36, -.90, -.36)]; leaf(WL, G, P_()); panels(G, P_('#e4e4e4')); knob2(.395, -.23, b); plate2(-.13, .13, -.265, -.195, b); face2(rect(-.10, .10, -.238, -.222), D / 2 + .006, M('plain', INK)); plate2(-.43, .43, -1.02, -.93, b, .003)
    stud((0, .60, D / 2), (0, 0, 1), .035, b, 8, .7); ring(.052, .009, (0, .545, D / 2 + .020), b, 'z', seg=9, n=4); hinges(WL, (-.78, 0, .78))
@part
def leaf_red():
    b = M('bare', BRASS); leaf(WL, [], P_('#ffffff', 'plastic')); R_ = .255; z = D / 2
    for s in (1, -1): lathe([(R_, 0), (R_ - .012, .006), (.19, .006), (.165, .014), (0, .016)], (0, .0, s * z), b, 'z' if s > 0 else '-z', seg=12, smooth_=30); ring(.095, .012, (0, -.05, s * (z + .024)), b, 'z', seg=10, n=3)
    studs2([(x, y) for y in (-.65, .65) for x in (-.30, 0, .30)], z, .030, b, 6); plate2(-.43, .43, -1.02, -.94, b, .003); hinges(WL, (-.78, .78))
@part
def leaf_church():
    i_ = M('bare', '#3f403c'); leaf(WL, [], P_()); z = D / 2 + .0015
    for k in range(5): x = -.46 + .1533 * (k + 1); face2(rect(x - .004, x + .004, -1.04, 1.04), z, M('plain', '#241910'))
    for y in (-.72, .70):
        for s in (1, -1): patch([([(*p, s * (z + .006)) for p in ((-.45, y - .030), (.16, y - .020), (.16, y + .020), (-.45, y + .030))], (0, 0, s)), ([(*p, s * (z + .006)) for p in ((.16, y - .055), (.34, y), (.16, y + .055), (.20, y))], (0, 0, s)), ([(*p, s * (z + .006)) for p in ((-.02, y - .025), (.05, y - .11), (.10, y - .09), (.06, y - .022))], (0, 0, s)), ([(*p, s * (z + .006)) for p in ((-.02, y + .025), (.05, y + .11), (.10, y + .09), (.06, y + .022))], (0, 0, s))], i_)
    for s in (1, -1): stud((.34, -.02, s * D / 2), (0, 0, s), .055, i_, 8, .4); ring(.060, .010, (.34, -.075, s * (D / 2 + .024)), i_, 'z', seg=9, n=4)
    face2([(.325, -.26), (.355, -.26), (.348, -.20), (.34, -.185), (.332, -.20)], z + .001, M('plain', INK)); hinges(WL, (-.72, .70))
@part
def leaf_garden():
    p, q = P_(), P_('#e2e2e2'); z = D / 2; T_ = lambda x: .84 + .17 * cos(x / .46 * PI / 2)
    box_(-.46, -.37, -1.05, .96, z, p, 'LRBTFK'); box_(.37, .46, -1.05, .96, z, p, 'LRBTFK'); box_(-.37, .37, -1.05, -.90, z, p, 'BTFK'); box_(-.37, .37, -.06, .06, z, p, 'BTFK'); box_(-.37, .37, .50, .58, z * .8, p, 'BTFK'); face2(rect(-.37, .37, -.90, -.06), .010, q); bar2((-.34, -.88), (.34, -.08), .09, .018, p)
    for x in (-.185, 0, .185): face2(rect(x - .003, x + .003, -.90, -.06), .0115, M('plain', '#241c12'))
    for i in range(5): x = -.296 + i * .148; t = T_(x); board([(x - .030, .06), (x + .030, .06), (x + .030, t - .05), (x, t), (x - .030, t - .05)], .012, p)
    for s in (-1, 1): stud((s * .415, .96, 0), (0, 1, 0), .045, p, 6, 1.1)
    i_ = M('bare', '#4b4c48'); box_(.33, .47, .0, .028, z + .012, i_, 'LRBTFK'); plate2(-.455, -.12, .66 - .12, .66 - .08, i_, .005); plate2(-.455, -.12, -.99, -.95, i_, .005); hinges(WL, (.56, -.97))
@part
def leaf_hotel():
    b = M('bare', BRASS); G = [(-.34, .34, -.02, .93), (-.34, .34, -.91, -.18)]; leaf(WL, G, NUT('#6b3f28')); panels(G, NUT('#7a4a30'), .012, .03); knob2(.395, -.08, b, .027); plate2(.370, .420, -.20, -.14, b); z = D / 2 - .012
    for s in (1, -1): patch([([(.155 * cos(a), .55 + .10 * sin(a), s * (z + .006)) for a in span(0, TAU, 13)[:-1]], (0, 0, s))], b); patch([([(.165 * cos(a), .55 + .11 * sin(a), s * (z + .003)) for a in span(0, TAU, 13)[:-1]], (0, 0, s))], M('bare', '#6b4d1e'))
    for s in (1, -1):                                                      # 214
        F_ = []; X = lambda x: s * x
        for c, L in ((-.075, 'abged'), (0, 'bc'), (.075, 'fgbc')):
            for k in L: u, v, w, h = {'a': (0, .05, .05, .012), 'g': (0, 0, .05, .012), 'd': (0, -.05, .05, .012), 'b': (.019, .025, .013, .062), 'c': (.019, -.025, .013, .062), 'e': (-.019, -.025, .013, .062), 'f': (-.019, .025, .013, .062)}[k]; u += c; F_.append(([(X(u + i * w / 2), .55 + v + j * h / 2, s * (z + .0085)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, s)))
        patch(F_, M('plain', INK))
    studs2([(0, .32)], z, .012, M('plain', INK), 6); hinges(WL, (-.78, 0, .78))
@part
def leaf_hatch():
    p, b = P_('#ffffff', 'steel'), M('bare', '#9a9c98'); r, n = .17, 3; o = [q for cx, cy, a in ((.29, .88, 0), (-.29, .88, 90), (-.29, -.88, 180), (.29, -.88, 270)) for q in arc(cx, cy, r, a, a + 90, n)]; board(o, D / 2, p); k = lambda f: [(x * (1 - f / .46), y * (1 - f / 1.05)) for x, y in o]
    a, b_ = k(.05), k(.10); band(b_ + b_[:1], a + a[:1], D / 2 + .012, P_('#d2d2d2', 'steel'), 'IO')
    for s in (1, -1): lathe([(.155, 0), (.155, .022), (.115, .026), (.110, .004), (0, .004)], (0, .55, s * D / 2), b, 'z' if s > 0 else '-z', seg=12, smooth_=20); patch([([(.112 * cos(t), .55 + .112 * sin(t), s * (D / 2 + .007)) for t in span(0, TAU, 13)[:-1]], (0, 0, s))], M('plastic', '#1f3034'))
    z = D / 2 + .060; w = M('steel', '#a3241a'); ring(.185, .014, (0, -.10, z), w, 'z', seg=14, n=5)
    for a in (0, 60, 120): c, s = .185 * cos(math.radians(a)), .185 * sin(math.radians(a)); strut((-c, -.10 - s, z), (c, -.10 + s, z), .018, w)
    cyl(.035, .085, (0, -.10, D / 2 + .035), b, 'z', seg=8, r=0); cyl(.13, .020, (0, -.10, -D / 2 - .008), b, 'z', seg=10, r=0); strut((-.10, -.10, -D / 2 - .03), (.10, -.10, -D / 2 - .03), .030, w)
    for x, y, u in ((.425, .45, 1), (.425, -.65, 1), (-.425, .45, -1), (-.425, -.65, -1)): box_(min(x, x - u * .15), max(x, x - u * .15), y - .020, y + .020, D / 2 + .030, b, 'LRBTFK')
    hinges(WL, (-.55, .55))
@part
def leaf_cell():
    p, b = P_('#ffffff', 'steel'), M('bare', '#9a9c98'); f = (-.17, .17, .42, .74); leaf(WL, [f], p, through=True); z = D / 2
    for x in (-.11, -.037, .037, .11): cyl(.011, .33, (x, .58, 0), b, seg=5, r=0)
    k = lambda e: rect(f[0] - e, f[1] + e, f[2] - e, f[3] + e) + [(f[0] - e, f[2] - e)]; band(k(.006), k(.05), z + .007, P_('#d2d2d2', 'steel'))
    plate2(-.19, .19, -.20, .02, P_('#c8c8c8', 'steel'), .010); plate2(-.05, .05, -.045, -.025, b, .010, .010); studs2([(x, y) for x in (-.41, .41) for y in (-.92, -.55, -.18, .19, .56, .93)], z, .016, b); plate2(.20, .452, .15, .20, b, .020); plate2(.30, .36, .125, .225, b, .028); plate2(-.43, .43, -1.03, -.86, M('bare', '#85837b'), .003); hinges(WL, (-.75, .0, .75))
@part
def leaf_saloon():
    p, l = P_(), M('wood', '#b0713f'); z = D / 2; lo, hi = -.48, .62
    for x in (-.46, .40): box_(x, x + .06, -1.05, 1.05, z, p, 'LRBTFK')
    box_(-.40, .40, .99, 1.05, z, p, 'BTFK'); box_(-.40, .40, -1.05, -.93, z, p, 'BTFK')
    for s in (-1, 1):
        a, b = sorted((s * .006, s * .40)); t = lambda x: hi - .17 * (1 - ((abs(x) - .0) / .40) ** 2); u = lambda x: lo + .10 * (1 - (abs(x) / .40) ** 2); X = span(a, b, 5); I1 = [(x, u(x)) for x in X]; I2 = [(x, t(x)) for x in X]; n_ = .055
        band([(x, y - n_) for x, y in I2], I2, .020, l, 'IO'); band(I1, [(x, y + n_) for x, y in I1], .020, l, 'IO'); box_(a, a + .05, u(a) + .02, t(a) - .02, .023, l, 'LRFK'); box_(b - .05, b, u(b) + .02, t(b) - .02, .023, l, 'LRFK')
        for i in range(6): y = -.30 + i * .125; patch([([(a + .05, y - .050, .016 * q), (b - .05, y - .050, .016 * q), (b - .05, y + .055, .002 * q), (a + .05, y + .055, .002 * q)], (0, .1, q)) for q in (1, -1)], M('wood', '#9c6034'), 10)
    plate2(.05, .11, -.02, .14, M('bare', BRASS)); crate(-.40, .40, -.93, .99, -.0015, .0015, M('glass', '#cfd8cc'), 'F'); hinges(WL, (-.75, .75))
@part
def leaf_privy():
    p = P_(); z = .016
    for i in range(5): x = -.46 + i * .184; d = (.0, .012, .004, .016, .006)[i]; box_(x + .003, x + .181, -1.05 + d, 1.05 - d * 1.4, z + .002 * (i % 2), P_(('#ffffff', '#e2e2e2', '#f4f4f4', '#d6d6d6', '#ececec')[i]), 'LRBTFK')
    for y in (-.70, .62): box_(-.43, .43, y - .055, y + .055, D / 2, P_('#d0d0d0'), 'LRBTFK')
    bar2((-.36, -.63), (.36, .55), .10, D / 2 - .002, P_('#c4c4c4')); c = (0, .83); M1 = arc(*c, .105, 50, 310, 8); M2 = arc(c[0] + .050, c[1], .085, 68, 292, 8); patch([([(*a, s * (z + .0045)), (*b, s * (z + .0045)), (*e, s * (z + .0045)), (*d, s * (z + .0045))], (0, 0, s)) for a, b, d, e in zip(M1, M1[1:], M2, M2[1:]) for s in (1, -1)], M('plain', INK))
    i_ = M('bare', '#6b5a48'); ring(.045, .008, (.38, -.05, D / 2 + .008), i_, 'z', seg=7, n=3); ring(.045, .008, (.38, -.05, -D / 2 - .008), i_, 'z', seg=7, n=3); hinges(WL, (-.70, .62))
@part
def leaf_small():                                                       # .42 x .84: for whom, nobody asked
    p, b = P_(), M('bare', BRASS); w, h, z = .21, .42, .016; o = rect(-w, w, -h, .24)[:3] + arc(0, .24, .21, 0, 180, 6)[1:-1] + [(-w, .24)]; board(o, z, p)
    for y0, y1 in ((-.34, -.06), (.02, .24)):
        for x0, x1 in ((-.15, -.02), (.02, .15)): face2(rect(x0, x1, y0, y1), z + .001, P_('#b4b4b4'))
    for s in (1, -1): lathe([(.012, 0), (.020, .018), (0, .028)], (.165, -.03, s * z), b, 'z' if s > 0 else '-z', seg=6, smooth_=60)
    plate2(-.03, .03, .285, .305, b, .003, z - D / 2); crate(-.03, .03, -.022, -.004, z, z + .002, M('plain', INK), 'F')
@part
def small_post(): w = W_(); box_(-.294, -.226, 0, .68, .055, w, 'LRFK'); box_(-.32, -.215, 0, .09, .07, W_('#e2dac6'), 'LRTFK')
@part
def small_head(): w = W_(); band(arc(0, .68, .226, 0, 180, 6), arc(0, .68, .294, 0, 180, 6), .055, w); board([(-.03, .91), (.03, .91), (.045, 1.02), (-.045, 1.02)], .07, w)


# ------------------------------------------------------------------ the gate: a door frame for the whole park. x 0 the middle
GR = lambda c='#ffffff': M('wood', c, 'green')
@part
def gate_post():
    g_ = GR(); box_(-1.60, -1.08, 0, .30, .26, ST('#b5a78a'), 'LRTFK'); box_(-1.55, -1.12, .30, .48, .215, g_, 'LRTFK'); ext([(-1.15, .17), (-1.15, -.17), (-1.19, -.17), (-1.21, -.15), (-1.46, -.15), (-1.48, -.17), (-1.52, -.17), (-1.52, .17), (-1.48, .17), (-1.46, .15), (-1.21, .15), (-1.19, .17)], .48, 2.72, g_, sharp=20)
    box_(-1.56, -1.11, 2.72, 2.78, .21, g_, 'LRBTFK'); box_(-1.54, -1.13, 2.78, 2.86, .19, GR('#d8d8d8'), 'LRFK'); box_(-1.60, -1.07, 2.86, 2.93, .25, g_, 'LRBTFK')
RI, RO, CY, AT = 1.40, 1.90, 2.12, 54.5
@part
def gate_arch():
    i_ = M('steel', '#2f3532'); n = 8; t = 90 - AT
    for R_, w in ((RI, .035), (RO, .045)): band(arc(0, CY, R_ - w / 2, 180 - t, t, n), arc(0, CY, R_ + w / 2, 180 - t, t, n), .045, i_, 'IO', 40, True)
    for s in (-1, 1): a = math.radians(t); c, v = s * cos(a), sin(a); bar2(((RI - .02) * c, CY + (RI - .02) * v), ((RO + .02) * c, CY + (RO + .02) * v), .045, .045, i_); strut((s * 1.335, 2.92, 0), (s * 1.335, 3.10, 0), .07, i_)
@part
def gate_hinges():
    b = M('bare', BRASS)
    for y in (.95, 2.35): crate(-1.152, -1.138, y - .15, y + .15, -.02, .09, b, 'RTBFK'); cyl(.030, .32, (-1.125, y, .11), b, seg=6, r=0)
@part
def gate_strike(): b = M('bare', BRASS); crate(1.136, 1.152, 1.05, 1.45, -.055, .055, b, 'LTBFK'); crate(1.133, 1.137, 1.15, 1.27, -.028, .028, M('plain', INK), 'L')

# ------------------------------------------------------------------ iron and stone of the garden
@part
def step(): s = ST('#b9b0a0'); w, d, h, e = .92, .70, .062, .022; patch([([(-w + e, h, -d + e), (w - e, h, -d + e), (w - e, h, d - e), (-w + e, h, d - e)], (0, 1, 0))] + [([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0] * (1 - e / w), h, b[1] * (1 - e / d)), (a[0] * (1 - e / w), h, a[1] * (1 - e / d))], (a[0] + b[0], .3, a[1] + b[1])) for a, b in (((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d)))], s, 20)
@part
def bollard(): lathe([(.060, 0), (.028, .08), (.026, .49), (.046, .56), (0, .625)], (0, 0, 0), M('steel', '#2f3532'), seg=5, smooth_=60)
@part
def chain():                                                            # 1 long, x from 0 to 1, stretched by the game
    n = 5; i_ = M('bare', '#4a4d49'); P = [v3((i / n, .48 - .17 * (1 - (2 * i / n - 1) ** 2), 0)) for i in range(n + 1)]
    for k, (a, b) in enumerate(zip(P, P[1:])): w = (.020, .010) if k % 2 else (.010, .020); c = [np.array((0, w[0], 0)), np.array((0, -w[0], w[1])), np.array((0, -w[0], -w[1]))]; patch([([a + c[i], b + c[i], b + c[(i + 1) % 3], a + c[(i + 1) % 3]], c[i] + c[(i + 1) % 3]) for i in range(3)], i_, 10)
@part
def lamp():                                                             # its light is at y 4.72
    i_ = M('steel', '#ffffff', 'green'); lathe([(.24, .09), (.20, .18), (.19, .52), (.095, .70), (.062, .84), (.048, 3.9), (.085, 4.0), (.042, 4.10), (.16, 4.43)], (0, 0, 0), i_, seg=6, smooth_=40); strut((-.34, 4.0, 0), (.34, 4.0, 0), .03, i_)
    C = lambda r, y: [(r * cos(a), y, r * sin(a)) for a in span(PI / 4, PI / 4 + TAU, 5)[:-1]]; a, b, c, d = C(.155, 4.43), C(.27, 4.97), C(.32, 4.97), C(.09, 5.16)
    for k in range(4): strut(a[k], b[k], .026, i_)
    patch([([c[k], c[(k + 1) % 4], d[(k + 1) % 4], d[k]], v3(c[k]) + v3(c[(k + 1) % 4]) * 1. - np.array((0, 9.0, 0))) for k in range(4)] + [(c, (0, -1, 0))], i_, 20); lathe([(.09, 5.155), (.03, 5.20), (.05, 5.25), (0, 5.36)], (0, 0, 0), i_, seg=6)
    patch([([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], np.array((a[k][0] + a[(k + 1) % 4][0], 0, a[k][2] + a[(k + 1) % 4][2]))) for k in range(4)], M('glass', '#f0e2bc'))
@part
def psign():                                                            # post and round shouldered plate for the P: x 0 the post, y 0 the ground, plate 1.3 x 1.3 from y 3.6, looks to z
    i_ = M('steel', '#ffffff', 'green'); lathe([(.16, 0), (.16, .22), (.070, .38), (.055, 3.42), (.10, 3.50), (.05, 3.62)], (0, 0, 0), i_, seg=6, smooth_=40)
@part
def pplate():
    o = round_rect(1.30, 1.30, .22, 2); board(o, .05, M('steel', '#ffffff', 'blue'))
@part
def roof():                                                             # of the kiosk: an eave of 1.80 x 1.90, tin that swings up to a point. y 0 the eave
    t, c = M('sheet', '#ffffff', 'roof'), M('wood', '#e6dcc0'); R_ = [(1.0, .10), (.93, .16), (.70, .42), (.46, .80), (.24, 1.28), (.05, 1.86)]; W0, D0 = 1.82, 1.92; C = lambda k, y: [(x * k * W0, y, z * k * D0) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for (k0, y0), (k1, y1) in zip(R_, R_[1:]): a, b = C(k0, y0), C(k1, y1); patch([([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], (a[i][0] + a[(i + 1) % 4][0], 1.5, a[i][2] + a[(i + 1) % 4][2])) for i in range(4)], t, 35)
    a, b = C(1, .10), C(1, .02); patch([([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], (a[i][0] + a[(i + 1) % 4][0], 0, a[i][2] + a[(i + 1) % 4][2])) for i in range(4)], c, 20); patch([(b, (0, -1, 0))], M('wood', '#cfc5a8'), 10)
    F_ = []                                                                # teeth below the eave
    for k in range(4):
        p, q = v3(b[k]), v3(b[(k + 1) % 4]); n = 5; out = unit(p + q); out[1] = 0
        for i in range(n): u, v = p + (q - p) * i / n, p + (q - p) * (i + 1) / n; m = (u + v) / 2; F_ += [([u + e, v + e, v + e - (0, .05, 0), m + e - (0, .13, 0), u + e - (0, .05, 0)], out * s) for s, e in ((1, np.zeros(3)), (-1, -out * .012))]
    patch(F_, c, 10)
@part
def vane():                                                             # on top of it, y as for the roof
    i_ = M('steel', '#2f3532'); lathe([(.10, 1.84), (.10, 1.90), (.03, 1.96), (.075, 2.04), (.02, 2.12), (.012, 2.72)], (0, 0, 0), i_, seg=6, smooth_=40); board([(.02, 2.24), (.30, 2.24), (.30, 2.68), (.02, 2.68)], .010, M('steel', '#a3241a')); board([(-.24, 2.44), (-.10, 2.38), (-.10, 2.425), (.02, 2.425), (.02, 2.455), (-.10, 2.455), (-.10, 2.50)], .008, i_)
@part
def counter():                                                          # of the ticket window, 1.5 wide, y 0 its top, z 0 the wall
    w = M('wood', '#a8774a'); crate(-.78, .78, -.045, 0, 0, .24, w, 'LRBTF')
    for x in (-.60, .60): patch([([(x - .02 * s, -.045, 0), (x - .02 * s, -.045, .20), (x - .02 * s, -.10, .17), (x - .02 * s, -.30, .02), (x - .02 * s, -.30, 0)], (-s, 0, 0)) for s in (1, -1)] + [([(x - .02, a[0], a[1]), (x + .02, a[0], a[1]), (x + .02, b[0], b[1]), (x - .02, b[0], b[1])], (0, -1, 1)) for a, b in zip([(-.045, .20), (-.10, .17)], [(-.10, .17), (-.30, .02)])], GR(), 20)


K.clash = lambda id: None                                                # that test is for cars
run('doorpark')