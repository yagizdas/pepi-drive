"""The diner (src/art/diner.js, diner/shell.js put it up): a long body of enamel and ribbed steel of the fifties with round ends, a curved awning, a sign in handwriting on the roof, a bar with a ribbed front.
Long things are one metre along x and get stretched, they have no ends unless it says so. <name>_r is the same thing round the right end of a wall: x 0, z 0 is where the two walls would meet, the front looks to +z"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

CHROME_, STEEL, DARK, ACC, WALL, LINE, TWO, FELT, SOFF, TAR = [(lambda a: lambda: M(*a))(a) for a in (('bare', '#ffffff', 'chrome'), ('steel', '#ffffff', 'steel'), ('plain', '#1b1815'), ('sheet', '#ffffff', 'trim'), ('sheet', '#ffffff', 'wall'), ('sheet', '#ffffff', 'line'), ('sheet', '#ffffff', 'two'), ('concrete', '#ffffff', 'felt'), ('plain', '#ffffff', 'soff'), ('plastic', '#2a2724'))]
R, N = .62, 4                                                           # how round the corners of the house are, and in how many steps


# ------------------------------------------------------------------ surfaces made of few faces
def raw(P, N_, I, mat, sh=None):
    """sh: how light every corner is"""
    mat = mat() if callable(mat) else mat; m, kind, color, name = K.BYK[mat['k']]; c = np.tile(np.array(F.lin(color)), (len(P), 1)); K._bin(kind, name).append((np.asarray(P, float), np.asarray(N_, float), c * (np.ones(len(P)) if sh is None else np.asarray(sh, float))[:, None], None, np.asarray(I, int).reshape(-1, 3)))
def quads(Q, mat, sh=None):
    """flat faces [(corners, where it looks)], turned the right way round"""
    P, N_, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N_ += [tuple(n)] * len(c); k = sum((np.cross(c[i] - c[0], c[i + 1] - c[0]) for i in range(1, len(c) - 1)), np.zeros(3)); f = float(k.dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    raw(P, N_, I, mat, None if sh is None else [sh] * len(P))
def grid(rows, mat):
    """a bent surface with exact shading: rows of [(point, normal, how light), ...], all as long"""
    P = [v3(q[0]) for r in rows for q in r]; N_ = [unit(v3(q[1])) for r in rows for q in r]; L = [q[2] if len(q) > 2 else 1 for r in rows for q in r]; m = len(rows[0]); I = []
    for j in range(len(rows) - 1):
        for i in range(m - 1):
            a, b, c, d = j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i; f = float(np.cross(P[b] - P[a], P[d] - P[a]).dot(N_[a] + N_[c])) > 0; I += [a, b, c, a, c, d] if f else [a, c, b, a, d, c]
    raw([tuple(p) for p in P], [tuple(n) for n in N_], I, mat, L)
# a section is a list of faces ((z, y), (z, y), normals (nz, ny) at both, light at both)
def sec(*pts): return [((a, b), (c, d), (d - b, a - c), (d - b, a - c), 1, 1) for (a, b), (c, d) in zip(pts, pts[1:])]
def flutes(y, n, p, z, d, lo=.20):
    """n half round ribs one over the other, p high each, standing out by d: two faces a rib, the lower one dark, the upper one bright: that is what makes steel of it"""
    s = []
    for i in range(n): a = y + i * p; s += [((z, a), (z + d, a + p / 2), (.62, -.8), (1, 0), lo, .58), ((z + d, a + p / 2), (z, a + p), (1, 0), (.62, .8), 1, lo + .36)]
    return s
def along(s, mat, a=-.5, b=.5):
    for (z0, y0), (z1, y1), n0, n1, l0, l1 in s: grid([[((a, y0, z0), (0, n0[1], n0[0]), l0), ((b, y0, z0), (0, n0[1], n0[0]), l0)], [((a, y1, z1), (0, n1[1], n1[0]), l1), ((b, y1, z1), (0, n1[1], n1[0]), l1)]], mat)
def round_(s, mat, rx=R, rz=R, n=N, t0=0, t1=1):
    """the same round a corner, a quarter of an oval"""
    A = [PI / 2 * (t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    for (z0, y0), (z1, y1), n0, n1, l0, l1 in s:
        rows = []
        for z, y, (nz, ny), l in ((z0, y0, n0, l0), (z1, y1, n1, l1)):
            r = []
            for t in A: o = unit(v3((sin(t) / rx, 0, cos(t) / rz))); r.append(((-rx + rx * sin(t) + o[0] * z, y, -rz + rz * cos(t) + o[2] * z), (nz * o[0], ny, nz * o[2]), l))
            rows.append(r)
        grid(rows, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ', sh=None):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat, sh)
def uprights(p, y0, y1, mat=None):
    """ribs that stand upright, through [(x, z, where it looks (0: z, 90 degrees: x)), ...]: in a groove, out on a rib, in again"""
    for i in range(len(p) - 1):
        r = []
        for k in (0, 1): x, z, t = p[i + k]; out = (i + k) % 2; a = t + (0 if out else .7 if i % 2 else -.7); r.append((x, z, a, ((.56, .20), (1, .52))[i % 2][k if i % 2 else 1 - k]))
        grid([[((x, y, z), (sin(a), 0, cos(a)), l) for x, z, a, l in r] for y in (y0, y1)], mat or CHROME_)
def pole(pts, mat, n=8, at_=(0, 0), ends=False):
    """an upright tube through [(radius, y), ...]"""
    for (r0, y0), (r1, y1) in zip(pts, pts[1:]):
        k = (y1 - y0, r0 - r1); grid([[((at_[0] + r * cos(a), y, at_[1] + r * sin(a)), (k[0] * cos(a), k[1], k[0] * sin(a))) for a in [TAU * i / n for i in range(n + 1)]] for r, y in ((r0, y0), (r1, y1))], mat)
def shape(o, z0, z1, front, side, back=None, s=1):
    """a flat thing with the outline [(x, y), ...] (round, no dents), from z0 to z1"""
    n = len(o); w = sum(o[i][0] * o[(i + 1) % n][1] - o[(i + 1) % n][0] * o[i][1] for i in range(n)) > 0
    if front: quads([([(x, y, z1) for x, y in o], (0, 0, 1))], front)
    if back: quads([([(x, y, z0) for x, y in o], (0, 0, -1))], back)
    if side: quads([([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], ((q[1] - p[1]) * (1 if w else -1), (p[0] - q[0]) * (1 if w else -1), 0)) for p, q in zip(o, o[1:] + o[:1])], side)
def rim(a, b, z, mat, s=1): n = len(a); quads([([(*a[i], z), (*a[(i + 1) % n], z), (*b[(i + 1) % n], z), (*b[i], z)], (0, 0, s)) for i in range(n)], mat)
def oval(x, y, rx, ry, n, k=1., a0=0): return [(x + rx * math.copysign(abs(cos(t)) ** k, cos(t)), y + ry * math.copysign(abs(sin(t)) ** k, sin(t))) for t in [a0 + TAU * i / n for i in range(n)]]
def line(pts, m=2):
    """a smooth line through the points, m steps from one to the next"""
    P = [v3(p) for p in pts]; n = len(P); o = []
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]; k = m if n > 2 else 1
        for j in range(k): t = j / k; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
def stroke(p, w, z0, z1, front, side, back=None, taper=None, closed=False):
    """a line w wide that stands out from z0 to z1"""
    p = [v3((q[0], q[1], 0)) for q in p]; n = len(p); E = []
    for i in range(n):
        a = unit(p[i] - p[i - 1]) if i or closed else unit(p[1] - p[0]); b = unit(p[(i + 1) % n] - p[i]) if i < n - 1 or closed else a; t = unit(a + b); k = 1 / max(.7, float(t.dot(a))); E.append(v3((-t[1], t[0], 0)) * (taper(i / (n - 1)) if taper else 1) * w / 2 * k)
    A, B = v3((0, 0, z0)), v3((0, 0, z1)); ix = [(i, (i + 1) % n) for i in range(n if closed else n - 1)]; quads([([p[i] + E[i] + B, p[j] + E[j] + B, p[j] - E[j] + B, p[i] - E[i] + B], (0, 0, 1)) for i, j in ix], front)
    if back: quads([([p[i] + E[i] + A, p[j] + E[j] + A, p[j] - E[j] + A, p[i] - E[i] + A], (0, 0, -1)) for i, j in ix], back)
    if side: quads([([p[i] + s * E[i] + A, p[j] + s * E[j] + A, p[j] + s * E[j] + B, p[i] + s * E[i] + B], tuple(s * (E[i] + E[j]))) for i, j in ix for s in (1, -1)], side)


# ---------------------------------------------------------------- on the walls outside: z 0 their face, y 0 the floor
LOW = [(sec((.014, -.02), (.014, .10)), TAR), (sec((.0, .10), (.030, .10)) + flutes(.10, 4, .125, .020, .036), CHROME_), (sec((.012, .60), (.055, .612), (.055, .648), (.030, .662)), CHROME_), (sec((.030, .662), (.030, .862)), ACC), (sec((.030, .862), (.055, .870), (.055, .906), (0, .925)), CHROME_)]
@part
def low():                                                              # a foot of tar, ribbed steel, a band of enamel between two beads
    for s, m in LOW: along(s, m)
@part
def low_r():
    for s, m in LOW: round_(s, m)
@part
def low_b():                                                            # the same for the back, without ribs
    for i, (s, m) in enumerate(LOW): along(sec((0, .10), (.030, .10), (.030, .60)) if i == 1 else s, WALL if i == 1 else m)
@part
def dent():                                                             # where somebody parked by ear: 1 wide like `low`, its ribs pushed in (up to 7 cm, they stand 2 to 6 cm out)
    n = 6; f = lambda x, y: -.052 * math.exp(-((x + .06) / .17) ** 2 - ((y - .36) / .15) ** 2)
    for (z0, y0), (z1, y1), n0, n1, l0, l1 in LOW[1][0]:
        r = []
        for z, y, (nz, ny), l in ((z0, y0, n0, l0), (z1, y1, n1, l1)): r.append([((x, y, z + f(x, y)), (-(f(x + .01, y) - f(x - .01, y)) * 50 * 1.6, ny - (f(x, y + .01) - f(x, y - .01)) * 50 * 1.2, nz), l * (1 + f(x, y) * 5)) for x in [-.5 + i / n for i in range(n + 1)]])
        grid(r, CHROME_)
    for i in (0, 2, 3, 4): along(*LOW[i])
@part
def bead(): along(sec((0, 2.345), (.030, 2.355), (.030, 2.395), (0, 2.415)), CHROME_)
@part
def bead_r(): round_(sec((0, 2.345), (.030, 2.355), (.030, 2.395), (0, 2.415)), CHROME_)
@part
def batten():                                                           # where two plates of enamel meet: 1 high
    grid([[((x, y, z), (nx, 0, 1), l) for x, z, nx, l in ((-.028, .001, -.8, .5), (0, .018, 0, 1), (.028, .001, .8, .5))] for y in (0, 1)], CHROME_)
@part
def corner():                                                           # the round end between the bands, 1 high: ribs that stand upright
    n = 9; p = [(-R + (R + q) * sin(t), -R + (R + q) * cos(t), t) for t, q in [(PI / 2 * i / (2 * n), .032 if i % 2 else .004) for i in range(2 * n + 1)]]; uprights(p, 0, 1)


# ---------------------------------------------------------------- the edge of the roof. z 0 its face, y 0 the floor. Front: the face stands .39 before the wall, the sides .12
EAVE = [(sec((-.33, 2.742), (0, 2.742)), SOFF), (flutes(2.742, 2, .115, 0, .034), CHROME_), (sec((0, 2.972), (.030, 2.980), (.030, 3.010), (.006, 3.022)), CHROME_), (sec((.006, 3.022), (.006, 3.300)), ACC), ([((.0, 3.300), (.046, 3.325), (.3, -1), (1, -.5), .5, .8), ((.046, 3.325), (.046, 3.420), (1, -.3), (1, .4), .9, 1), ((.046, 3.420), (-.02, 3.482), (1, .4), (.3, 1), 1, 1)] + sec((-.02, 3.482), (-.15, 3.482)), CHROME_), (sec((-.15, 3.482), (-.15, 3.05)), STEEL)]
NEON = sec((.016, 3.052), (.040, 3.063), (.040, 3.090), (.016, 3.101))
@part
def eave():
    for s, m in EAVE: along(s, m)
@part
def eave_f():                                                           # round the corner from the front (.39 before the wall) to the side (.12)
    for s, m in EAVE: round_(s, m, .74, 1.01)
@part
def eave_b():                                                           # and at the back (.27)
    for s, m in EAVE: round_(s, m, .74, .89)
@part
def neon(): along(NEON, M('glow', '#ffffff', 'neon')); along(sec((.016, 3.038), (.016, 3.115)), DARK)
@part
def neon_f(): round_(NEON, M('glow', '#ffffff', 'neon'), .74, 1.01); round_(sec((.016, 3.038), (.016, 3.115)), DARK, .74, 1.01)

# ---------------------------------------------------------------- the awning: one stripe, 1 wide. z 0 the wall
AWN = [((.0, 2.705), (.30, 2.685), (.12, 1), (.16, 1), .8, 1), ((.30, 2.685), (.575, 2.585), (.16, 1), (.55, 1), 1, 1), ((.575, 2.585), (.735, 2.425), (.55, 1), (1, .6), 1, 1)]
@part
def stripe(): along(AWN, M('sheet', '#ffffff', 'one')); along(sec((.735, 2.425), (.742, 2.335)), M('sheet', '#e4e4e4', 'one')); along([((.742, 2.335), (.728, 2.335), (0, -1), (0, -1), .5, .5), ((.728, 2.335), (.728, 2.415), (-1, 0), (-1, 0), .5, .5), ((.728, 2.415), (0, 2.625), (-.3, -1), (-.3, -1), .7, .4)], SOFF)
for i_ in range(5):                                                     # five of them go round the corner
    def f_(i=i_):
        a = dict(n=1, t0=i / 5, t1=(i + 1) / 5); round_(AWN, M('sheet', '#ffffff', 'one'), **a); round_(sec((.735, 2.425), (.742, 2.335)), M('sheet', '#e4e4e4', 'one'), **a); round_([((.742, 2.335), (.728, 2.335), (0, -1), (0, -1), .5, .5), ((.728, 2.335), (.728, 2.415), (-1, 0), (-1, 0), .5, .5), ((.728, 2.415), (0, 2.625), (-.3, -1), (-.3, -1), .7, .4)], SOFF, **a)
        if i == 4: quads([([(z, y, -R) for z, y in ((0, 2.625), (.728, 2.415), (.728, 2.335), (.742, 2.335), (.735, 2.425), (.575, 2.585), (.30, 2.685), (0, 2.705))], (0, 0, -1))], CHROME_)
    f_.__name__ = f'stripe_{i_}'; part(f_)


# ---------------------------------------------------------------- windows: bars of steel that go with the glass. z 0 the glass, y 0 the lower edge of the hole
@part
def bars():                                                             # 1 long, for a hole 1.3 high: below, above, and the line over which a part opens
    for y, h in ((.0, .045), (.90, .030), (1.255, .045)): blk(-.5, .5, y, y + h, -.026, .026, CHROME_, 'yYzZ')
@part
def post_(): blk(-.020, .020, 0, 1, -.030, .030, CHROME_, 'xXzZ')        # 1 high


# ---------------------------------------------------------------- the sign on the roof. Solid 4.8 x 1.6 x .16, y 0 its foot, x 0 its middle
def arrowhead(tip, d, l, w, z0, z1, front, side, back=None):
    d = unit(v3((*d, 0))); s = v3((-d[1], d[0], 0)); t = v3((*tip, 0)); o = [t, t - d * l + s * w / 2, t - d * l - s * w / 2]; shape([(p[0], p[1]) for p in o], z0, z1, front, side, back)
def bulbs(P, z, r=.036, s=1): quads([([(x + r * cos(a), y + r * sin(a), z) for a in [TAU * i / 6 for i in range(6)]], (0, 0, s)) for x, y in P], M('glow', '#ffe3a0'))
@part
def sign():
    o = oval(.18, .74, 2.02, .63, 26, .72); i = oval(.18, .74, 1.95, .565, 26, .72); shape(o, -.07, .05, None, CHROME_, STEEL); rim(o, i, .05, CHROME_); quads([([(x, y, .042) for x, y in i], (0, 0, 1))], M('sheet', '#ffffff', 'deep'))
    p = line([(-1.72, 1.30), (-1.10, 1.50), (-.20, 1.585), (.80, 1.56), (1.62, 1.42), (2.16, 1.16), (2.42, .80), (2.46, .57)], 2); stroke(p, .17, -.03, .045, TWO, CHROME_, STEEL, lambda t: .35 + .65 * min(1, t * 2.2)); arrowhead((2.455, .12), (-.02, -1), .44, .50, -.03, .045, TWO, CHROME_, STEEL)
    q = line([(-1.10, 1.50), (-.20, 1.585), (.80, 1.56), (1.62, 1.42), (2.16, 1.16), (2.42, .78), (2.455, .40)], 2); bulbs([tuple(k[:2]) for k in q], .049)
    for x in (-.75, .45, 1.45): blk(x - .025, x + .025, 1.28, 1.44 if x > 1 else 1.55, -.055, -.032, STEEL, 'xXzZ')
    blk(2.10, 2.40, .78, .83, -.055, -.032, STEEL, 'yYzZ')
    for x in (-1.15, .0, 1.15): blk(x - .035, x + .035, -.42, .30, -.115, -.072, STEEL, 'xXzZY')      # legs, down behind the edge of the roof
@part
def cup():                                                              # the coffee of the house, before the left end of the sign. Its steam is a lamp
    x, y = -1.86, .26; W = M('sheet', '#ffffff', 'line'); o = [(-.40, .62), (-.385, .36), (-.30, .12), (-.17, .0), (.17, .0), (.30, .12), (.385, .36), (.40, .62)]; shape([(x + a, y + b) for a, b in o], .055, .13, W, CHROME_)
    shape(oval(x, y + .62, .40, .085, 14), .055, .145, M('sheet', '#ffffff', 'line'), CHROME_); quads([([(a, b, .150) for a, b in oval(x, y + .62, .345, .058, 14)], (0, 0, 1))], M('plain', '#3a2214'))
    shape(oval(x, y - .015, .56, .065, 14), .055, .160, W, CHROME_); stroke(line([(x - .375, y + .50), (x - .56, y + .52), (x - .63, y + .36), (x - .52, y + .20), (x - .335, y + .17)]), .075, .055, .12, W, CHROME_)
    stroke([(x - .375, y + .365), (x + .375, y + .365)], .07, .128, .136, M('sheet', '#ffffff', 'trim'), None)
    for a, h in ((-.16, .52), (.03, .66), (.21, .50)): stroke(line([(x + a, y + .76), (x + a + .07, y + .76 + h * .3), (x + a - .05, y + .76 + h * .66), (x + a + .04, y + .76 + h)]), .040, .060, .080, M('glow', '#ffffff', 'neon'), None)
# handwriting: height of a small letter 1, where the next one begins, its lines
ABC = {'D': (1.62, [[(.50, 1.42), (.44, .75), (.36, .10)], [(.02, 1.36), (.40, 1.70), (.92, 1.66), (1.36, 1.25), (1.38, .62), (1.02, .12), (.52, -.02), (.16, .14)]]), 'i': (.72, [[(0, .30), (.14, .72), (.24, 1.0), (.22, .35), (.34, .03), (.54, .07), (.72, .30)], [(.29, 1.36), (.33, 1.54)]]), 'n': (1.16, [[(0, .30), (.12, .74), (.20, 1.0), (.16, .0)], [(.17, .42), (.34, .84), (.58, 1.0), (.76, .82), (.74, .34), (.84, .03), (1.0, .07), (1.16, .30)]]), 'e': (.86, [[(0, .30), (.30, .48), (.55, .72), (.50, .95), (.32, 1.0), (.14, .78), (.12, .40), (.26, .08), (.48, .0), (.70, .10), (.86, .30)]]), 'r': (.76, [[(0, .30), (.13, .78), (.22, 1.0), (.18, .0)], [(.19, .46), (.36, .88), (.54, 1.0), (.74, .86)]]),
       'E': (1.18, [[(1.08, 1.46), (.80, 1.72), (.44, 1.62), (.36, 1.26), (.62, 1.0), (.84, .98)], [(.62, 1.0), (.24, .78), (.10, .38), (.34, .03), (.74, .03), (1.14, .38)]]), 'a': (1.08, [[(.74, .82), (.50, 1.0), (.22, .88), (.08, .50), (.16, .14), (.38, .0), (.60, .16), (.76, .56)], [(.78, 1.0), (.74, .34), (.84, .03), (.98, .08), (1.08, .30)]]), 't': (.66, [[(.0, .30), (.20, .86), (.32, 1.62)], [(.32, 1.62), (.24, .40), (.34, .04), (.50, .05), (.70, .32)], [(-.04, 1.08), (.62, 1.16)]]),
       'H': (1.62, [[(.02, 1.42), (.24, 1.70), (.40, 1.62), (.34, .80), (.24, .0)], [(1.28, 1.70), (1.18, .90), (1.16, .20), (1.30, .02), (1.50, .18)], [(.16, .80), (.60, .94), (1.30, .88)]]), 'o': (.90, [[(.50, 1.0), (.22, .88), (.08, .50), (.18, .10), (.42, .0), (.66, .16), (.74, .54), (.62, .88), (.50, 1.0), (.70, .84), (.92, .90)]]), 'S': (1.16, [[(1.04, 1.40), (.84, 1.68), (.48, 1.66), (.28, 1.34), (.46, 1.02), (.80, .76), (.92, .38), (.68, .03), (.32, .03), (.06, .34)]]), 'u': (1.14, [[(.0, .90), (.16, 1.0), (.10, .40), (.22, .03), (.46, .06), (.66, .38), (.78, 1.0)], [(.78, 1.0), (.74, .34), (.84, .03), (1.02, .08), (1.14, .30)]]), 'p': (.96, [[(0, .30), (.14, .76), (.22, 1.0), (.08, -.66)], [(.17, .56), (.34, .90), (.58, 1.0), (.80, .78), (.78, .32), (.54, .0), (.30, .06), (.15, .28)]])}
def word(name, text, h, w=.115):
    """h: height of a small letter in metres. x 0 the middle, y 0 the line it stands on, z 0 its back: painted channels, and in them light"""
    def f():
        L = []; x = 0
        for c in text:
            if c == ' ': x += .50; continue
            a, l = ABC[c]; L += [[((x + p + .22 * q) * h, q * h) for p, q in s] for s in l]; x += a
        m = (min(p[0] for s in L for p in s) + max(p[0] for s in L for p in s)) / 2
        for i, s in enumerate(L): q = [(p[0] - m, p[1]) for p in line(s, 2)]; stroke(q, w, 0, .040 + .002 * (i % 3), M('glow', '#ffffff', 'word'), LINE)
    f.__name__ = name; part(f)
word('w_diner', 'Diner', .50); word('w_eat', 'Eat', .62, .135); word('w_soup', 'Hot Soup', .365, .088)


# ---------------------------------------------------------------- at the road: a pole .28 x 5 x .28, a board 2.4 x 1.1 x .3 on it (y 0 its foot), seen from both sides
@part
def mast():
    pole([(.17, -.02), (.17, .03), (.085, .09)], STEEL, 8)
    for i in range(7): pole([(.078, .09 + i * .7), (.078, .09 + (i + 1) * .7 + .02 * (i == 6))], (M('steel', '#ffffff', 'line'), M('steel', '#ffffff', 'trim'))[i % 2], 8)
@part
def board():
    o = oval(0, .55, 1.25, .58, 22, .62); i = oval(0, .55, 1.17, .50, 22, .62); shape(o, -.11, .11, None, CHROME_); p = line([(-1.36, .36), (-1.44, .86), (-1.02, 1.30), (-.20, 1.44), (.70, 1.40), (1.34, 1.10), (1.50, .74), (1.50, .53)], 2); t = lambda t: .4 + .6 * min(1, t * 2)
    stroke(p, .17, -.05, .05, TWO, CHROME_, TWO, t); arrowhead((1.50, .06), (0, -1), .46, .52, -.05, .05, TWO, CHROME_, TWO); q = [tuple(k[:2]) for k in p[3:]]
    for s in (1, -1): rim(o, i, .11 * s, CHROME_, s); quads([([(x, y, .10 * s) for x, y in i], (0, 0, s))], M('sheet', '#ffffff', 'deep')); bulbs(q, .054 * s, .038, s)
    for x in (-.6, .6): blk(x - .02, x + .02, 1.08, 1.36, -.02, .02, STEEL, 'xXzZ')


# ---------------------------------------------------------------- in the rooms, on a wall
@part
def skirt(): along(sec((.012, .012), (.012, .096), (0, .104)), CHROME_)
@part
def dado(): along(flutes(.755, 2, .062, .010, .022), CHROME_)           # two ribs over the enamel, all round the dining room
@part
def cap(): along(sec((.012, 0), (.026, .005), (.026, .042), (.010, .050)), M('tile', '#ffffff', 'dark'))
@part
def cove(): along(sec((.010, 2.68), (.022, 2.685), (.022, 2.715), (.010, 2.72)), M('plain', '#ffffff', 'trim')); along([((.010, 2.76), (.120, 2.885), (1, -.2), (.2, -1), .8, 1)], M('plain', '#ffffff', 'line'))

@part
def pass_sill():                                                        # the hole to the kitchen: a shelf of steel, 1 long, .40 deep. y 0 the lower edge of the hole, z 0 the middle of the wall
    along(sec((.205, -.030), (.215, .004), (.205, .018), (-.205, .018), (-.215, .004), (-.205, -.030)), CHROME_); along([((.205, -.030), (-.205, -.030), (0, -1), (0, -1), .5, .5)], STEEL)
@part
def pass_head():                                                        # over it, y 0 the upper edge of the hole: a lining, and the rail for the orders on the side of the bar
    along(sec((.085, .045), (.085, -.018), (-.085, -.018), (-.085, .045), (-.06, .048))[:3], CHROME_); along(sec((.085, .052), (.125, .058), (.125, .088), (.060, .096)), CHROME_)
@part
def pass_post(): blk(-.018, .05, 0, 1, -.085, .085, CHROME_, 'xXzZ')      # its left side, 1 high

@part
def clock():                                                             # r .25, y 0 and z 0 its middle on the wall: a ring of neon round its face
    n = 18; o = oval(0, 0, .25, .25, n); i = oval(0, 0, .185, .185, n); shape(o, 0, .055, None, CHROME_); rim(o, oval(0, 0, .232, .232, n), .055, CHROME_); rim(oval(0, 0, .232, .232, n), i, .042, DARK); rim(oval(0, 0, .218, .218, n), oval(0, 0, .200, .200, n), .050, M('glow', '#ffffff', 'neon')); quads([([(x, y, .050) for x, y in i], (0, 0, 1))], LINE)
    for k in range(4): a = k * PI / 2; stroke([(.145 * sin(a), .145 * cos(a)), (.172 * sin(a), .172 * cos(a))], .016, 0, .052, DARK, None)
    stroke([(-.02, -.03), (.055, .085)], .018, 0, .054, DARK, None); stroke([(.03, -.01), (-.142, .05)], .012, 0, .056, M('sheet', '#ffffff', 'trim'), None)
@part
def hood():                                                             # over the stoves. Solid 1.5 x .42 x .72, z 0 its middle, y 0 its foot, to the ceiling .99 higher
    x, z = .76, .36; blk(-x, x, 0, .15, -z, z + .01, CHROME_, 'xXZ'); a = [(-x, -z), (-x, z + .01), (x, z + .01), (x, -z)]; b = [(-.30, -z), (-.30, -.02), (.30, -.02), (.30, -z)]
    quads([([(a[i][0], .15, a[i][1]), (a[j][0], .15, a[j][1]), (b[j][0], .56, b[j][1]), (b[i][0], .56, b[i][1])], n) for i, j, n in ((0, 1, (-1, 1.1, 0)), (1, 2, (0, .9, 1)), (2, 3, (1, 1.1, 0)))], CHROME_); blk(-.30, .30, .56, .985, -z, -.02, CHROME_, 'xXZ'); blk(-.32, .32, .55, .58, -z, .0, CHROME_, 'xXyYZ')
    quads([([(-x, .035, -z), (x, .035, -z), (x, .035, z), (-x, .035, z)], (0, -1, 0))], DARK); blk(-x - .006, x + .006, .045, .100, -z, z + .018, ACC, 'xXyYZ')
    for i in range(3): c = -.46 + i * .46; quads([([(c - .20, .030, -.20), (c + .20, .030, -.20), (c + .20, .012, .18), (c - .20, .012, .18)], (0, -1, 0))], M('bare', '#8a867c'))      # filters, fat


# ---------------------------------------------------------------- the bar. Front: solid 4.9 x 1.16 x .05, z 0 its middle, y 0 the floor. Top: 4.98 x .04 x .78
BW = 4.9
@part
def bar():                                                              # upright ribs of steel, a foot of tar, a band of enamel under the top, its ends go round
    r, z = .16, .025; n = 32; w = BW / 2 - r; L = [(-BW / 2, -.66, -1, 0, .9)]
    for s in (-1, 1):
        q = [(s * (w + r * cos(t)), z - r + r * sin(t), s * cos(t), sin(t), 1 if i % 2 else .45) for i, t in enumerate([PI / 2 * i / 4 for i in range(5)])]; L += q if s < 0 else [(-w + 2 * w * i / (2 * n), z - (0 if i % 2 else .016), 0, 1, 1 if i % 2 else .40) for i in range(1, 2 * n)] + q[::-1]
    L.append((BW / 2, -.66, 1, 0, .9)); uprights([(-w + 2 * w * i / (2 * n), z - (0 if i % 2 else .018), 0) for i in range(2 * n + 1)], .10, .92)
    for s in (-1, 1): uprights([(s * (BW / 2 - (0 if i % 2 else .018)), -.135 - .525 * (i if s > 0 else 12 - i) / 12, s * PI / 2) for i in range(13)], .10, .92)
    for e in (L[1:6], L[-6:-1]): grid([[((x, y, c), (a, 0, b), .8 if abs(a) > .9 else .5 + .5 * b) for x, c, a, b, l in e] for y in (.10, .92)], CHROME_)
    o = [(x, c + (.016 if l < .9 else 0) * (abs(a) < .1), a, b) for x, c, a, b, l in L if abs(a) > .05 or abs(abs(x) - w) < .06]
    for y0, y1, k, m in ((0, .105, -.028, TAR), (.915, .945, .012, CHROME_), (.945, 1.09, .004, ACC), (1.09, 1.12, .012, CHROME_)): grid([[((x + a * k, y, c + b * k), (a, 0, b)) for x, c, a, b in o] for y in (y0, y1)], m)
    grid([[((x + a * k, .945, c + b * k), (0, 1, 0)) for x, c, a, b in o] for k in (.012, .0)], CHROME_); grid([[((x + a * k, .105, c + b * k), (0, -1, 0)) for x, c, a, b in o] for k in (-.02, -.028)], DARK)
    f = [(-2.15, .17, .150), (2.15, .17, .150)]; grid([[((x, .17 + .022 * cos(t), .110 + .022 * sin(t)), (0, cos(t), sin(t))) for x in (-2.2, 2.2)] for t in [TAU * i / 6 for i in range(7)]], CHROME_)      # a rail for the feet
    for x in (-2.14, -1.07, 0, 1.07, 2.14): blk(x - .016, x + .016, .155, .185, .010, .100, CHROME_, 'xXyY')
@part
def bartop():                                                           # y 0 its foot, z 0 its middle
    w, r, a, b = 2.49, .17, -.39, .39; o = [(-w, a, -1, 0)] + [(-w + r - r * cos(t), b - r + r * sin(t), -cos(t), sin(t)) for t in [PI / 2 * i / 4 for i in range(5)]] + [(w - r + r * sin(t), b - r + r * cos(t), sin(t), cos(t)) for t in [PI / 2 * i / 4 for i in range(5)]] + [(w, a, 1, 0)]
    for (z0, y0), (z1, y1), n0, n1, l0, l1 in sec((-.06, -.002), (0, 0)) + flutes(0, 2, .018, 0, .007, .6) + sec((0, .036), (-.006, .041), (-.016, .041)): grid([[((x + c * z, y, q + d * z), (c * k[0], k[1], d * k[0]), l) for x, q, c, d in o] for z, y, k, l in ((z0, y0, n0, l0), (z1, y1, n1, l1))], CHROME_)
    quads([([(x - c * .016, .041, q - d * .016) for x, q, c, d in o], (0, 1, 0))], M('plastic', '#ffffff', 'top')); blk(-w, w, 0, .041, a, a + .001, CHROME_, 'z')


run('diner')
