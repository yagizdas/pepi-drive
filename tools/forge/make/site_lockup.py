"""The lone garage of the fast car: a small house of brick under render, a corrugated roof, a roller shutter that hangs crooked (src/art/lockup.js puts it up)

The roof is made as its right half, 0 is the line of the ridge; the other half is its mirror.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
T = math.tan(math.radians(12)); EAVE, LONG, N_, DEEP, UNDER = 3.2, 7.9, 40, .03, .022      # slope, half its width, its length, ribs, their height, how thick it looks
rnd = lambda *k: random.Random(str(k)).random()


def quads(Q, mat):
    """[(corners, normal), ...] as they are"""
    P, N, I = [], [], []
    for p, n in Q:
        p = [v3(q) for q in p]; n = unit(v3(n)); o = len(P); P += p; N += [n] * len(p)
        f = np.cross(p[1] - p[0], p[2] - p[0]).dot(n) > 0
        for i in range(1, len(p) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTF'):
    q = {'F': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), 'K': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'T': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), 'B': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), 'L': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)), 'R': ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0))}
    quads([q[s] for s in sides], mat)

def stud(p, n, rad, mat, k=6):                                            # the head of a screw: a low cone and nothing behind it
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    K._raw([p + n * rad * .5] + c, [n] + [unit(n + (q - p) / rad * .9) for q in c], [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)


def profile():                                                          # of one sheet, along z: (z, height)
    p = LONG / N_; r = []
    for i in range(N_): z = -LONG / 2 + i * p; r += [(z, 0), (z + p * .2, 0), (z + p * .32, DEEP), (z + p * .68, DEEP), (z + p * .8, 0)]
    return r + [(LONG / 2, 0)]
PROF = profile(); Y = lambda x: -T * x
def tin(x0, x1, z0, z1, off, up, mat):
    Q = []
    for (a, h), (b, k) in zip(PROF, PROF[1:]):
        if a < z0 - 1e-6 or b > z1 + 1e-6 or b - a < 1e-6: continue
        n = (T, 1, -(k - h) / (b - a)); Q.append(([(x0, Y(x0) + h - off, a), (x1, Y(x1) + h - off, a), (x1, Y(x1) + k - off, b), (x0, Y(x0) + k - off, b)], n if up else tuple(-v for v in n)))
    quads(Q, mat)
RZ = -12


@part
def roof_o():
    p = LONG / N_; z = [-LONG / 2, -LONG / 2 + 15 * p, -LONG / 2 + 25 * p, LONG / 2]
    for i, name in enumerate(('zinc', 'rusty', 'zinc2')): tin(0, EAVE, z[i], z[i + 1], 0, 1, M('sheet', '#ffffff', name))
    m = M('sheet', '#c9c6bd', 'zinc'); tin(2.84, EAVE, -LONG / 2, LONG / 2, UNDER, 0, m)
    for a, b in ((-LONG / 2, -LONG / 2 + 2 * p), (LONG / 2 - 2 * p, LONG / 2)): tin(0, 2.84, a, b, UNDER, 0, m)
    quads([([(EAVE, Y(EAVE) + h - UNDER, a), (EAVE, Y(EAVE) + k - UNDER, b), (EAVE, Y(EAVE) + k, b), (EAVE, Y(EAVE) + h, a)], (1, 0, 0)) for (a, h), (b, k) in zip(PROF, PROF[1:])], M('sheet', '#8f8c84', 'zinc'))
    wood = M('wood', '#ffffff', 'trim')
    for s in (-1, 1): L = EAVE / cos(math.radians(12)) - .01; box((L, .15, .028), (EAVE / 2 - .012, Y(EAVE / 2) - .055, s * (LONG / 2 + .014)), wood, (0, 0, RZ), r=.004)


@part
def roof_i():
    p = LONG / N_; tin(0, 2.84, -LONG / 2 + 2 * p, LONG / 2 - 2 * p, UNDER, 0, M('sheet', '#ffffff', 'inner'))
    for x in (.42, 1.45, 2.48): box((.055, .08, 7.1), (x - .012, Y(x) - UNDER - .042, 0), M('wood', '#ffffff', 'beam'), (0, 0, RZ), r=0)


@part
def truss():                                                            # steel angles with plates at the knots, all of it
    m = M('steel', '#ffffff', 'iron'); top = lambda x: Y(x) - UNDER - .084; LOW = -.70; L = 2.70 / cos(math.radians(12))
    box((5.394, .065, .012), (0, LOW, 0), m, r=0); box((5.394, .012, .055), (0, LOW - .039, .027), m, r=0); box((.05, .56, .012), (0, -.40, .0125), m, r=0)
    for s in (-1, 1):
        box((L, .065, .012), (s * 1.35, top(1.35) - .034, 0), m, (0, 0, s * RZ), r=0); box((L, .012, .055), (s * 1.35, top(1.35) + .005, .027), m, (0, 0, s * RZ), r=0)
        for a, b in (((.05, LOW + .02), (1.1, top(1.1) - .03)), ((1.1, top(1.1) - .03), (1.45, LOW + .02))): d = math.hypot(b[0] - a[0], b[1] - a[1]); box((d, .05, .010), (s * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .012 + .0015 * s), m, (0, 0, s * math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), r=0)
        for x, y, w, h in ((1.1, top(1.1) - .07, .22, .12), (1.45, LOW + .04, .2, .12)): box((w, h, .008), (s * x, y, -.010), m, r=0)
    for y, h in ((LOW + .05, .15), (top(.1) - .05, .13)): box((.36, h, .008), (0, y, -.010), m, r=0)


@part
def ridge():                                                            # the cap over the line where both halves meet
    m = M('sheet', '#ffffff', 'zinc'); L = LONG / 2 + .035
    for s in (-1, 1): quads([([(0, .052, -L), (s * .21, .052 - T * .21, -L), (s * .21, .052 - T * .21, L), (0, .052, L)], (s * T, 1, 0)), ([(s * .21, .052 - T * .21, -L), (s * .21, .052 - T * .21, L), (s * .21, .016 - T * .21, L), (s * .21, .016 - T * .21, -L)], (s, 0, 0))] + [([(0, .052, e * L), (s * .21, .052 - T * .21, e * L), (s * .21, -.02 - T * .21, e * L), (0, -.02, e * L)], (0, 0, e)) for e in (-1, 1)], m)


@part
def gutter():                                                           # under the edge of the roof, 7.9 m
    m = M('sheet', '#ffffff', 'pipe'); R = .062; cx, cy = EAVE + .035, Y(EAVE) - UNDER - .012; A = span(PI, TAU, 6); Q = []
    for r, s in ((R, 1), (R - .006, -1)):
        for a, b in zip(A, A[1:]): k = (a + b) / 2; Q.append(([(cx + r * cos(a), cy + r * sin(a), -LONG / 2), (cx + r * cos(b), cy + r * sin(b), -LONG / 2), (cx + r * cos(b), cy + r * sin(b), LONG / 2), (cx + r * cos(a), cy + r * sin(a), LONG / 2)], (s * cos(k), s * sin(k), 0)))
    for e in (-1, 1): Q.append(([(cx + R * cos(a), cy + R * sin(a), e * LONG / 2) for a in A], (0, 0, e)))
    quads(Q, m)
    for i in range(6): z = -LONG / 2 + .4 + i * (LONG - .8) / 5; crate(cx - R - .003, cx + R, cy - R - .008, cy - R + .004, z - .012, z + .012, M('steel', '#b9b6ac', 'pipe'), 'LRBFK'); crate(cx + R + .001, cx + R + .008, cy - R - .006, cy + .004, z - .012, z + .012, M('steel', '#b9b6ac', 'pipe'), 'RFKT')


@part
def downpipe():                                                         # on a wall that looks to +z; the gutter is .335 in front of it
    m = M('sheet', '#ffffff', 'pipe'); tube([(0, 2.80, .335), (0, 2.66, .335), (0, 2.52, .075), (0, 2.40, .075), (0, .26, .075), (0, .15, .16)], .038, m, seg=7, res=1, smooth_=False)
    for y in (2.2, 1.3, .5): box((.13, .035, .09), (0, y, .045), M('steel', '#a9a69c', 'pipe'), r=0)


# ------------------------------------------------------------------ walls
TOP = 2.9 * T                                                            # how high the gable rises over the wall
def gable(z0, z1, mat): out = z1 > z0; P = [(-2.9, 0), (2.9, 0), (2.9, .03), (0, TOP + .03), (-2.9, .03)]; quads([([(x, y, z1) for x, y in P], (0, 0, 1 if out else -1))], mat)
@part
def gable_o(): gable(-.1, 0, M('plaster', '#ffffff', 'wall'))
@part
def gable_i(): gable(-.1, -.2, M('brick', '#ffffff', 'inside'))


@part
def quoin():                                                            # the corner of bare brick, +x +z; made 1 m high. Toothed: that is what the render ends at
    m = M('brick', '#ffffff', 'brick'); h = .018; n = 12
    for i in range(n): w = .42 if i % 2 else .30; y0, y1 = i / n, (i + 1) / n; d = .30 if i % 2 else .42; quads([([(-w, y0, h), (h, y0, h), (h, y1, h), (-w, y1, h)], (0, 0, 1)), ([(h, y0, h), (h, y0, -d), (h, y1, -d), (h, y1, h)], (1, 0, 0)), ([(-w, y0, 0), (-w, y0, h), (-w, y1, h), (-w, y1, 0)], (-1, 0, 0)), ([(0, y0, -d), (h, y0, -d), (h, y1, -d), (0, y1, -d)], (0, 0, -1))], m)
    for i in range(1, n): s = 1 if i % 2 else -1; y = i / n; quads([([(-.42, y, 0), (-.30, y, 0), (-.30, y, h), (-.42, y, h)], (0, -s, 0)), ([(0, y, -.42), (h, y, -.42), (h, y, -.30), (0, y, -.30)], (0, s, 0))], m)


@part
def low():                                                              # the painted foot, 1 x .7
    crate(-.5, .5, 0, .7, 0, .010, M('plaster', '#ffffff', 'low'), 'F'); crate(-.5, .5, .7, .735, 0, .018, M('plaster', '#d8d4cc', 'low'), 'FTB')


# ------------------------------------------------------------------ the shutter
W3 = 3.72
@part
def curtain():                                                          # what hangs out of the box, with its handle. 0: its lower edge
    m = M('steel', '#ffffff', 'slat'); S, n = .074, 7
    for s in (1, -1):
        P, N, I = [], [], []
        for i in range(n):
            y0 = .055 + i * S
            for k in range(4):
                t = k / 3; a = (t - .5) * 1.9; o = len(P)
                for x in (-W3 / 2, W3 / 2): P.append((x, y0 + t * (S - .004), s * .004 + .014 * cos(a))); N.append(unit(v3((0, sin(a) * .8, 1))) * s)
                if k: I += [o - 2, o - 1, o + 1, o - 2, o + 1, o] if s > 0 else [o - 2, o + 1, o - 1, o - 2, o, o + 1]
        K._raw(P, N, I, m)
    box((W3, .06, .042), (0, .03, .006), M('steel', '#b4b0a6', 'slat'), r=.004); tube([(-.07, .03, .024), (-.07, .03, .055), (.07, .03, .055), (.07, .03, .024)], .007, M('bare', '#a9a69c'), seg=5, res=1, smooth_=False)


SEC = [(0, 0), (.30, 0), (.34, .05), (.34, .25), (.24, .42), (0, .44)]      # (z, y) of the box
@part
def hood():                                                             # with both its ends
    m = M('sheet', '#ffffff', 'hood'); L = 1.96; g = lambda k: [(.16 + (z - .16) * k, .22 + (y - .22) * k) for z, y in SEC]; B = g(1.05)
    for (z0, y0), (z1, y1) in zip(SEC, SEC[1:]): quads([([(-L, y0, z0), (L, y0, z0), (L, y1, z1), (-L, y1, z1)], (0, -(z1 - z0), y1 - y0))], m)
    for s in (-1, 1): quads([([(s * (L + .006), y, z) for z, y in B], (s, 0, 0))] + [([(s * (L + .006), y0, z0), (s * (L + .006), y1, z1), (s * (L - .03), y1, z1), (s * (L - .03), y0, z0)], (0, -(z1 - z0), y1 - y0)) for (z0, y0), (z1, y1) in zip(B, B[1:])], M('sheet', '#e6e2d8', 'hood'))
@part
def rail():                                                             # the right one: a channel, open to the left. 2.42 high
    m = M('steel', '#ffffff', 'hood'); channel(2.42, [(-.045, 0), (.035, 0), (.035, .100), (-.045, .100), (-.045, .088), (.023, .088), (.023, .012), (-.045, .012)], (0, 1.21, 0), m, (-90, 0, 0))
    for y in (.3, 1.2, 2.1): box((.05, .07, .008), (.055, y, .005), m, r=0); stud((.062, y, .0092), (0, 0, 1), .012, M('bare', '#8f8b82'))


@part
def board():                                                            # a plank over the window, a nail at each end
    box((1.8, .15, .026), (0, 0, 0), M('wood', '#ffffff', 'plank'), r=.004)
    for x in (-.77, .77): stud((x, .01, .0132), (0, 0, 1), .013, M('bare', '#6b5a4a'))


@part
def number(): plate(round_rect(.48, .48, .05, 2), .016, (0, 0, .008), M('steel', '#ffffff', 'dark'), r=0); [stud((x, y, .0162), (0, 0, 1), .011, M('bare', '#a9a69c')) for x in (-.20, .20) for y in (-.20, .20)]


# ------------------------------------------------------------------ the floor
def noise(x, y):
    i, j = math.floor(x), math.floor(y); f, k = x - i, y - j; f = f * f * (3 - 2 * f); k = k * k * (3 - 2 * k); return lerp(lerp(rnd('n', i, j), rnd('n', i + 1, j), f), lerp(rnd('n', i, j + 1), rnd('n', i + 1, j + 1), f), k)
OIL = lambda p, n: (lambda k: '#' + ''.join('%02x' % int(lerp(a, b, k)) for a, b in ((0x2c, 0x93), (0x28, 0x8e), (0x22, 0x84))))(clamp((math.hypot(p[0], p[2]) - .10) / .34))
@part
def oil():                                                              # dark in the middle, as the floor round its edge
    n = 18; P, N, I = [(0, .001, 0)], [], []
    for k, r in enumerate((.17, .30, .56)):
        for i in range(n): q = r * (.86 + .28 * noise(cos(i / n * TAU) * 2 + 9, sin(i / n * TAU) * 2 + k * .3)) if k < 2 else r; P.append((cos(i / n * TAU) * q, .001, sin(i / n * TAU) * q))
    for i in range(n): I += [0, 1 + (i + 1) % n, 1 + i]
    for k in range(2):
        for i in range(n): a, b = 1 + k * n + i, 1 + k * n + (i + 1) % n; I += [a, b, b + n, a, b + n, a + n]
    K._raw(P, [(0, 1, 0)] * len(P), I, M('concrete', OIL))


@part
def cloth():                                                            # the sheet that lay over the car, in a heap: soft ridges that cross, a hem that lies flat
    nu, nv = 44, 9
    def f(i, j):
        a = i / nu * TAU; t = j / nv; w = a + .5 * sin(a * 2 + 1) + .9 * t; f1 = abs(sin(w * 3.5)) ** .7; f2 = abs(sin(w * 5.5 + 2)) ** .8; lob = .46 + .16 * noise(cos(a) * 1.3 + 4, sin(a) * 1.3 + 7)
        R = lob * (1 + .16 * (f1 - .5) * t + .10 * (f2 - .5) * t); top = .30 + .05 * sin(a * 2); h = top * (1 - t) ** 1.25 + (.075 * f1 + .05 * f2) * sin(min(1, t * 1.05) * PI) ** .8 + .05 * noise(a * 3, t * 5) * (1 - t)
        return (R * t * cos(a) * 1.3 + .06 * (1 - t), max(.008, h + .010), R * t * sin(a) - .04 * (1 - t))
    V = [f(i, j) for j in range(1, nv + 1) for i in range(nu)] + [f(0, 0)]; c = len(V) - 1; fs = [[c, (i + 1) % nu, i] for i in range(nu)] + [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu)]
    mesh(V, fs, M('plain', '#ffffff', 'cloth'), 80)


@part
def stone():                                                            # of the row along the drive, painted white once
    n = 10; L = ((.10, .165), (.19, .12), (.235, .03), (.22, -.07)); V = [(.01, .175, 0)] + [(cos(i / n * TAU) * r * (.88 + .3 * noise(i * .9, k * .4)), y + .02 * noise(i * .8, k + 5), sin(i / n * TAU) * r * .86 * (.88 + .3 * noise(i * .9, k * .4))) for k, (r, y) in enumerate(L) for i in range(n)]
    mesh(V, [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)] + [[1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k + 1) * n + (i + 1) % n, 1 + (k + 1) * n + i] for k in range(3) for i in range(n)], M('concrete', '#ffffff', 'stone'), 80)

run('lockup')
