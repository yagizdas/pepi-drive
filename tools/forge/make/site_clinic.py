"""The hospital (src/art/clinic.js puts it up): a white house of 1958 with round corners, a fin with a red cross, green tiles.
Long things are one metre along x and get stretched, they have no ends unless it says so. <name>_r is the same thing round the right end of a wall: x 0, z 0 is where the two walls would meet, the front looks to +z"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, BARE, DARK, WALL, TILE, CAP, ACC, LINE, EDGE, SLAB, RED, SOFF = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('bare', '#d9d9d4'), ('plain', '#1b1815'), ('plaster', '#ffffff', 'wall'), ('tile', '#ffffff', 'tile'), ('concrete', '#ffffff', 'cap'), ('sheet', '#ffffff', 'trim'), ('sheet', '#ffffff', 'line'), ('bare', '#f2f0e8'), ('concrete', '#ffffff', 'slab'), ('sheet', '#ffffff', 'red'), ('plain', '#ffffff', 'soff'))]
R, N = .62, 6                                                           # how round the corners of the house are, and in how many steps


# ------------------------------------------------------------------ surfaces made of few faces
def quads(Q, mat):
    """flat faces [(corners, where it looks)], turned the right way round"""
    P, N_, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N_ += [tuple(n)] * len(c); k = sum((np.cross(c[i] - c[0], c[i + 1] - c[0]) for i in range(1, len(c) - 1)), np.zeros(3)); f = float(k.dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N_, I, mat() if callable(mat) else mat)
def grid(rows, mat):
    """a bent surface with exact shading: rows of [(point, normal), ...], all as long"""
    P = [v3(p) for r in rows for p, n in r]; N_ = [unit(v3(n)) for r in rows for p, n in r]; m = len(rows[0]); I = []
    for j in range(len(rows) - 1):
        for i in range(m - 1):
            a, b, c, d = j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i; f = float(np.cross(P[b] - P[a], P[d] - P[a]).dot(N_[a] + N_[c])) > 0; I += [a, b, c, a, c, d] if f else [a, c, b, a, d, c]
    K._raw([tuple(p) for p in P], [tuple(n) for n in N_], I, mat() if callable(mat) else mat)
def along(sec, mat, a=-.5, b=.5):
    """section [(z, y), ...]: out along the bottom, up the front, back over the top"""
    quads([([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], (0, -(z1 - z0), y1 - y0)) for (z0, y0), (z1, y1) in zip(sec, sec[1:])], mat)
def round_(sec, mat, r=R, n=N):
    for (z0, y0), (z1, y1) in zip(sec, sec[1:]):
        ny, nz = -(z1 - z0), y1 - y0; A = [PI / 2 * i / n for i in range(n + 1)]; grid([[((-r + (r + z) * sin(t), y, -r + (r + z) * cos(t)), (nz * sin(t), ny, nz * cos(t))) for t in A] for z, y in ((z0, y0), (z1, y1))], mat)
def shut(sec, x, s, mat): quads([([(x, y, z) for z, y in sec], (s, 0, 0))], mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def lane(w, z0, z1, r, n=5):
    """the edge of a plate seen from above, from its left back corner round the front to the right back corner: [(x, z, nx, nz)], the front corners round"""
    l = [(-w, z0, -1, 0)] + [(-w + r - r * cos(t), z1 - r + r * sin(t), -cos(t), sin(t)) for t in [PI / 2 * i / n for i in range(n + 1)]]; return l + [(-x, z, -a, b) for x, z, a, b in l[::-1]]
def skirted(path, sec, mat):
    """a section [(out, y), ...] led along such an edge"""
    for (o0, y0), (o1, y1) in zip(sec, sec[1:]):
        ny, no = -(o1 - o0), y1 - y0; grid([[((x + a * o, y, z + c * o), (a * no, ny, c * no)) for x, z, a, c in path] for o, y in ((o0, y0), (o1, y1))], mat)
def face(path, y, s, mat, o=0): quads([([(x + a * o, y, z + c * o) for x, z, a, c in path], (0, s, 0))], mat)
def disc(x, y, z, r, mat, s=1, n=20, r0=0):
    a = [TAU * i / n for i in range(n + 1)]; quads([([(x + r * cos(t), y + r * sin(t), z) for t in a[:-1]], (0, 0, s))] if not r0 else [([(x + q * cos(t), y + q * sin(t), z) for q, t in ((r0, t0), (r, t0), (r, t1), (r0, t1))], (0, 0, s)) for t0, t1 in zip(a, a[1:])], mat)
def plus(y, h, w, z0, z1, front, side, s=1, x=0):
    """a cross, h high and its arms w wide, y its middle, standing out from z0 to z1"""
    a, b = h / 2, w / 2; quads([([(x + X, y + Y, z1) for X, Y in q], (0, 0, s)) for q in ([(-b, -a), (b, -a), (b, a), (-b, a)], [(-a, -b), (-b, -b), (-b, b), (-a, b)], [(b, -b), (a, -b), (a, b), (b, b)])], front)
    o = [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)]; quads([([(x + p[0], y + p[1], z0), (x + q[0], y + q[1], z0), (x + q[0], y + q[1], z1), (x + p[0], y + p[1], z1)], (q[1] - p[1], p[0] - q[0], 0)) for p, q in zip(o, o[1:] + o[:1])], side)


# ---------------------------------------------------------------- on the walls outside: z 0 their face, y 0 the floor
BASE = ([(.020, 0), (.020, .780)], [(.020, .775), (.052, .785), (.052, .832), (0, .848)])
@part
def base(): along(BASE[0], TILE); along(BASE[1], CAP)                     # glazed tiles at the foot of the house, a course of cast stone on them
@part
def base_r(): round_(BASE[0], TILE); round_(BASE[1], CAP)
@part
def base_end(): shut([(0, 0), (.020, 0), (.020, .775), (.052, .785), (.052, .832), (0, .848)], 0, 1, CAP)
BROW = ([(0, 2.43), (.21, 2.43)], [(.21, 2.43), (.21, 2.505)], [(.21, 2.505), (.225, 2.505), (.225, 2.525), (0, 2.545)])
@part
def brow(): along(BROW[0], SOFF); along(BROW[1], ACC); along(BROW[2], EDGE)      # a thin ledge over all windows, right round the house
@part
def brow_r(): round_(BROW[0], SOFF); round_(BROW[1], ACC); round_(BROW[2], EDGE)
@part
def brow_end(): shut([(0, 2.43), (.21, 2.43), (.225, 2.505), (.225, 2.525), (0, 2.545)], 0, 1, LINE)
THREE = [[(.018, y), (.018, y + .036)] for y in (2.625, 2.700, 2.775)]
@part
def lines():
    for s in THREE: along(s, M('plain', '#ffffff', 'trim'))
@part
def lines_r():
    for s in THREE: round_(s, M('plain', '#ffffff', 'trim'))
@part
def wall_r(): round_([(0, 0), (0, 1)], WALL)                             # the wall itself, 1 high
@part
def blocks_r():                                                         # bricks of glass in it, from 1.08 to 2.43
    round_([(.014, 1.08), (.014, 2.43)], M('tile', '#ffffff', 'ice')); round_([(0, 1.02), (.045, 1.025), (.045, 1.075), (.012, 1.085)], CAP)
    for t in (0, 1): quads([([(-R - .03, 1.02, .018), (-R + .03, 1.02, .018), (-R + .03, 2.43, .018), (-R - .03, 2.43, .018)], (0, 0, 1))] if not t else [([(.018, 1.02, -R - .03), (.018, 1.02, -R + .03), (.018, 2.43, -R + .03), (.018, 2.43, -R - .03)], (1, 0, 0))], CAP)


# ---------------------------------------------------------------- the edge of the roof. z 0: the face of the plate, y 0: its lower side (edge), its upper side (lip)
RO = R + .25
@part
def edge(): along([(-.002, 0), (0, 0), (0, .20)], LINE)
@part
def edge_r(): round_([(-.002, 0), (0, 0), (0, .20)], LINE, RO)
LIP = [([(0, 0), (.035, .010), (.035, .045), (0, .060)], EDGE), ([(0, .055), (0, .335)], ACC), ([(0, .330), (.030, .340), (.030, .370), (0, .380)], EDGE), ([(0, .375), (0, .460)], LINE), ([(0, .455), (.055, .465), (.055, .530), (-.185, .540), (-.185, .470)], EDGE), ([(-.140, .475), (-.140, 0)], LINE)]
LOW = [([(0, 0), (.030, .010), (.030, .040), (0, .055)], EDGE), ([(0, .050), (0, .205)], ACC), ([(0, .200), (.050, .210), (.050, .260), (-.185, .268), (-.185, .215)], EDGE), ([(-.140, .220), (-.140, 0)], LINE)]
@part
def lip():
    for s, m in LIP: along(s, m)
@part
def lip_r():
    for s, m in LIP: round_(s, m, RO)
@part
def liplow():
    for s, m in LOW: along(s, m)
@part
def liplow_r():
    for s, m in LOW: round_(s, m, RO)
@part
def lip_end(): quads([([(0, y, z) for z, y in ((-.14, 0), (0, 0), (0, .46), (-.14, .46))], (1, 0, 0)), ([(.004, y, z) for z, y in ((-.185, .465), (.055, .465), (.055, .530), (-.185, .540))], (1, 0, 0))], LINE)


# ---------------------------------------------------------------- the way in
@part
def canopy():                                                           # over the door: 4 wide, z -1.15 (the wall) to 1.47. Solid 3.4 x .16 x 2.3, y 0 its foot
    p = lane(2.0, -1.15, 1.45, .80, 6); face(p, 0, -1, SOFF, -.10); skirted(p, [(-.10, 0), (-.10, .025), (0, .025)], LINE); skirted(p, [(0, .025), (0, .070)], LINE); skirted(p, [(0, .070), (.022, .078), (.022, .098), (0, .106)], EDGE); skirted(p, [(0, .104), (0, .190)], ACC); skirted(p, [(0, .186), (.030, .192), (.030, .225), (-.06, .235), (-.06, .205)], EDGE); face(p, .205, 1, SLAB, -.05)
    for z in (-.45, .15, .75):                                           # three round lamps in its underside, long out
        a = [TAU * i / 10 for i in range(11)]; quads([([(q * cos(t), y, z + q * sin(t)) for q, y, t in ((.20, -.012, t0), (.20, -.012, t1), (.155, -.022, t1), (.155, -.022, t0))], (0, -1, 0)) for t0, t1 in zip(a, a[1:])], BARE); quads([([(.157 * cos(t), -.014, z + .157 * sin(t)) for t in a[:-1]], (0, -1, 0))], M('plastic', '#fff6de'))
@part
def leg():                                                              # solid 2.78 high, y 0 = .0 of the ground
    lathe([(.105, 0), (.105, .016), (.058, .03), (.042, .06), (.042, 2.72), (.085, 2.775), (.085, 2.80)], (0, 0, 0), STEEL(), seg=8)
    lathe([(.0425, .62), (.050, .63), (.050, .72), (.0425, .73)], (0, 0, 0), ACC(), seg=8)
@part
def rail():                                                             # beside the ramp. Solid .05 x .95 x 2.2: z -1.1 is at the house
    s = lambda y, z: y - .046 * (z + 1.1); p = [(0, s(.99, -1.06), -1.06), (0, s(.99, .86), .86), (0, s(.96, .98), .98), (0, s(.86, 1.05), 1.05), (0, s(.60, 1.05), 1.05), (0, s(.50, .98), .98), (0, s(.47, .86), .86), (0, s(.47, -1.06), -1.06)]; tube(p, .024, STEEL(), seg=6, res=1)
    for z in (-1.00, -.02, .84): rod((0, .0, z), (0, s(.985, z), z), .020, STEEL(), seg=6); blk(-.055, .055, s(.15, z) - .03, s(.15, z) - .012, z - .055, z + .055, STEEL, 'xXYzZ')
@part
def ramp():                                                             # z 0 at the house to 2.38, top .12 (y 0: the ground)
    w, l = 1.30, 2.38; y = lambda z: .122 - .088 * z / l
    for a, b in ((0, l / 2 - .006), (l / 2 + .006, l)): quads([([(-w, y(a), a), (w, y(a), a), (w, y(b), b), (-w, y(b), b)], (0, 1, 0))], SLAB)
    quads([([(-w, .02, 0), (w, .02, 0), (w, .02, l), (-w, .02, l)], (0, 1, 0))], DARK); quads([([(s * w, -.3, 0), (s * w, -.3, l), (s * w, y(l), l), (s * w, y(0), 0)], (s, 0, 0)) for s in (-1, 1)] + [([(-w, -.3, l), (w, -.3, l), (w, y(l), l), (-w, y(l), l)], (0, 0, 1))], M('concrete', '#c9c9c9', 'slab'))
    for i in range(4): z = l - .16 - i * .11; quads([([(-w + .22, y(z) + .004, z), (w - .22, y(z) + .004, z), (w - .22, y(z + .045) + .004, z + .045), (-w + .22, y(z + .045) + .004, z + .045)], (0, 1, 0))], M('plain', '#c9a13a'))


# ---------------------------------------------------------------- signs
PH = 2.62                                                               # how high the fin is
@part
def fin():                                                              # solid 1.5 x 2.62 x .24. The cross hangs on it
    w, d, r, n = .75, .12, .115, 3; c = [(w - r, d - r, 0), (-w + r, d - r, 90), (-w + r, -d + r, 180), (w - r, -d + r, 270)]; L = [(x + r * sin(math.radians(90 - a0 - 90 * i / n)), z + r * cos(math.radians(90 - a0 - 90 * i / n)), math.radians(90 - a0 - 90 * i / n)) for x, z, a0 in c for i in range(n + 1)]; p = [(x, z, sin(t), cos(t)) for x, z, t in L]; p.append(p[0])
    skirted(p, [(0, 0), (0, PH - .05)], WALL); skirted(p, [(0, PH - .055), (.022, PH - .045), (.022, PH), (-.03, PH + .012)], EDGE); face(p[:-1], PH + .012, 1, EDGE, -.03)
    for i in range(3): y = PH - .20 - i * .115; skirted(p, [(0, y), (.022, y + .004), (.022, y + .052), (0, y + .056)], ACC)
    skirted(p, [(0, .0), (.022, .004), (.022, .10), (0, .11)], ACC)
@part
def cross():                                                            # lit, as long as there is current. y 0 its middle, z 0 the fin
    plus(0, 1.26, .46, 0, .045, LINE, LINE); plus(0, 1.14, .34, .045, .085, M('glow', '#d8402f'), RED)
@part
def board():                                                            # the long sign, 5.3 x .82 x .14, its right end round. y 0 its foot, x 0 its middle
    w, h, r, d = 2.65, .82, .41, .07; n = 8; o = [(-w, 0), (w - r, 0)] + [(w - r + r * sin(t), r - r * cos(t)) for t in [PI * i / n for i in range(1, n)]] + [(w - r, h), (-w, h)]
    f = lambda e: [(x, y) for x, y in o]; q = lambda k: [(-w, k)] + [(w - r + (r - k) * sin(t), r - (r - k) * cos(t)) for t in [PI * i / n for i in range(n + 1)]] + [(-w, h - k)]
    quads([([(x, y, d - .012) for x, y in q(.035)], (0, 0, 1))], ACC); quads([([(x, y, -d) for x, y in q(0)], (0, 0, -1))], STEEL); a, b = q(0), q(.035); quads([([(*a[i], d), (*a[i + 1], d), (*b[i + 1], d), (*b[i], d)], (0, 0, 1)) for i in range(len(a) - 1)], EDGE)
    quads([([(*a[i], -d), (*a[i + 1], -d), (*a[i + 1], d), (*a[i], d)], (a[i + 1][1] - a[i][1], a[i][0] - a[i + 1][0], 0)) for i in range(len(a) - 1)], EDGE); quads([([(*b[i], d), (*b[i + 1], d), (*b[i + 1], d - .012), (*b[i], d - .012)], (b[i][1] - b[i + 1][1], b[i + 1][0] - b[i][0], 0)) for i in range(len(b) - 1)], EDGE)
@part
def prop_():                                                            # carries it: solid .1 x 1.2 x .1 behind the edge of the roof, the arm reaches .34 to the front
    blk(-.035, .035, .10, 1.2, -.035, .035, STEEL, 'xXYzZ'); blk(-.09, .09, .10, .115, -.09, .09, STEEL, 'xXYzZ')
    for y in (.78, 1.06): blk(-.022, .022, y, y + .045, .035, .335, STEEL, 'xXyY')
def stroke(pts, w, closed=False, h=.030):
    """a letter is a line w wide: its front shines, its sides are painted"""
    p = [v3((*q, 0)) for q in pts]; n = len(p); E = []
    for i in range(n):
        a = unit(p[i] - p[i - 1]) if i or closed else unit(p[1] - p[0]); b = unit(p[(i + 1) % n] - p[i]) if i < n - 1 or closed else a; t = unit(a + b); k = 1 / max(.6, float(t.dot(a))); E.append(v3((-t[1], t[0], 0)) * w / 2 * k)
    m = n if closed else n - 1; Z = v3((0, 0, h)); F_, S = [], []
    for i in range(m):
        j = (i + 1) % n; F_.append(([p[i] + E[i] + Z, p[j] + E[j] + Z, p[j] - E[j] + Z, p[i] - E[i] + Z], (0, 0, 1))); S += [([p[i] + s * E[i], p[j] + s * E[j], p[j] + s * E[j] + Z, p[i] + s * E[i] + Z], tuple(s * (E[i] + E[j]))) for s in (1, -1)]
    if not closed: S += [([p[e] + E[e], p[e] - E[e], p[e] - E[e] + Z, p[e] + E[e] + Z], tuple((p[e] - p[f]))) for e, f in ((0, 1), (n - 1, n - 2))]
    quads(F_, M('glow', '#f6ecd0')); quads(S, LINE)
LH, LW = .52, .105                                                      # letters: height, how fat
def arcs(x, y, rx, ry, a, b, n): return [(x + rx * cos(math.radians(a + (b - a) * i / n)), y + ry * sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def L_(ch):
    k = LW / 2; t, c = LH - k, LH / 2; w = .40
    return {'H': [[(k, 0), (k, LH)], [(w - k, 0), (w - k, LH)], [(LW, c), (w - LW, c)]], 'O': [arcs(.25, c, .25 - k, c - k, 0, 342, 19)], 'S': [arcs(.19, LH - k - .117, .19 - k, .117, 20, 270, 9) + arcs(.19, k + .117, .19 - k, .117, 90, -160, 9)[1:]], 'P': [[(k, 0), (k, LH)], [(LW, t), (.22, t)] + arcs(.22, t - .125, .125, .125, 60, -90, 5) + [(LW, t - .25)]], 'I': [[(k, 0), (k, LH)]], 'T': [[(0, t), (.40, t)], [(.20, 0), (.20, t - k)]], 'A': [[(.05, 0), (.225, LH - .03)], [(.40, 0), (.225, LH - .03)], [(.145, .145), (.305, .145)]], 'L': [[(k, 0), (k, LH)], [(LW, k), (.34, k)]]}[ch]
def letter(ch):
    f = lambda: [stroke(p, LW, closed=ch == 'O', h=.030 - .003 * i) for i, p in enumerate(L_(ch))]; f.__name__ = 'l_' + ch; part(f)
for c_ in 'HOSPITAL'[:7] + 'L': letter(c_) if 'l_' + c_ not in [f.__name__ for f in SETS['_']] else None
@part
def mast():                                                             # the pole of the tall sign: solid .28 x 5.2 x .28
    lathe([(.15, .10), (.15, .13), (.085, .16), (.080, .18), (.062, 5.16), (.062, 5.24)], (0, 0, 0), M('steel', '#ffffff', 'line'), seg=10)
    for y in (1.10, 1.24): lathe([(.078, y), (.088, y + .01), (.088, y + .07), (.078, y + .08)], (0, 0, 0), ACC(), seg=10)
@part
def round_sign():                                                       # on it: solid 1.9 x 1.9 x .3, y 0 its foot, looks to both sides
    n, r, y, d = 22, .95, .95, .085; a = [TAU * i / n for i in range(n + 1)]; grid([[((q * cos(t), y + q * sin(t), z), (cos(t), sin(t), 0)) for t in a] for q, z in ((r, -d), (r, d))], EDGE)
    for s in (1, -1):
        disc(0, y, s * d, r, EDGE, s, n, r - .04); disc(0, y, s * (d - .014), r - .04, ACC, s, n, r - .17); disc(0, y, s * (d - .006), r - .17, M('sheet', '#ffffff', 'line'), s, n); plus(y, 1.08, .33, s * (d - .006), s * (d + .016), M('glow', '#d8402f'), RED, s)
@part
def tag():                                                              # a small plate under it, 1.42 x .30 x .05
    blk(-.71, .71, 0, .30, -.085, .085, ACC, 'xXyYzZ')
    for x in (-.45, .45): blk(x - .012, x + .012, .30, .52, -.012, .012, STEEL, 'xXzZ')


# ---------------------------------------------------------------- windows of steel, white once. x 0 the middle, y 0 the lower edge of the hole, glass in z 0
def sash(w, h, cols, side, tr=.70):
    """cols: where the posts stand (0..1). side: fields that open, with two bars across. tr: height of the long bar"""
    m = M('steel', '#ffffff', 'sash'); t, z = .020, .024; X = [-w / 2 + .022] + [-w / 2 + w * c for c in cols] + [w / 2 - .022]
    for y in (.022, h - .022, h * tr): blk(-w / 2, w / 2, y - t, y + t, -z, z, m, 'yYzZ')
    for i, x in enumerate(X): blk(x - t, x + t, 0, h, -z - .002, z + .002, m, 'xXzZ')
    for i in side:
        a, b = X[i] + t, X[i + 1] - t
        for y in (h * tr / 3, h * tr * 2 / 3): blk(a, b, y - .010, y + .010, -.016, .016, m, 'yYzZ')
        blk(b - .012, b + .012, h * tr * .5 - .06, h * tr * .5 + .02, -z - .030, -z, BARE, 'xXyYz')
@part
def sash_wait(): sash(2.6, 1.4, (.26, .74), (0, 2))
@part
def sash_ward(): sash(4.2, 1.15, (.18, .5, .82), (0, 3))
@part
def sash_room(): sash(2.0, 1.15, (.5,), (0, 1))
@part
def sash_bath(): sash(.9, .6, (), (), .5)
@part
def sash_part(): sash(2.4, 1.15, (.5,), (), .76)                         # between two rooms
@part
def sash_part1(): sash(1.2, 1.15, (), (), .76)


# ---------------------------------------------------------------- in the rooms, on a wall
@part
def skirt(): along([(.040, .012), (.016, .035), (.014, .150)], M('tile', '#ffffff', 'dark'))
@part
def tilecap(): along([(.012, 0), (.028, .004), (.028, .034), (.010, .044)], M('tile', '#ffffff', 'dark'))
@part
def cove(): along([(.010, 2.930), (.022, 3.000), (.060, 3.060), (.130, 3.088)], M('plain', '#ffffff', 'cove'))      # no corner for dust up there
@part
def sill(): along([(.15, .010), (.145, .024), (-.145, .024), (-.15, .010)], M('bare', '#c9b77f'))      # brass in a doorway, on the floor


@part
def desk():                                                             # of the reception: solids 3 x .95 x .58 and the top 3.16 x .06 x .78 on it. The front looks to +z
    p = lane(1.5, -.29, .29, .30, 5); skirted(p, [(-.05, 0), (-.05, .10), (0, .105)], M('plastic', '#2a2d28')); skirted(p, [(0, .105), (0, .95)], LINE)
    for y in (.20, .28, .36): skirted(p, [(0, y), (.014, y + .004), (.014, y + .030), (0, y + .034)], EDGE)
    skirted(p, [(.004, .78), (.004, .90)], ACC)
    disc(0, .57, .306, .165, LINE, 1, 16); disc(0, .57, .308, .165, ACC, 1, 16, .145); plus(.57, .20, .065, .306, .316, RED, RED)
    blk(-1.5, 1.5, .02, .95, -.30, -.29, M('wood', '#8a7a5c'), 'z')     # behind it: doors and a shelf
    for i in range(4): x = -1.48 + i * .74; blk(x + .02, x + .72, .10, .70, -.310, -.30, M('wood', '#c9bd9b'), 'xXyYz'); blk(x + .33, x + .41, .62, .635, -.325, -.31, BARE, 'yYz')
@part
def desktop():                                                          # the top of it, y 0 its foot
    t = lane(1.58, -.37, .41, .36, 5); skirted(t, [(-.05, -.004), (0, 0), (0, .050), (-.012, .060)], EDGE); face(t, .060, 1, M('plastic', '#ffffff', 'top'), -.012); face(t, -.003, -1, DARK, -.02)
@part
def curtain():                                                          # 1 wide, 1.83 high, hangs from y 1.83. Seen from both sides
    n = 20; z = lambda u, t: sin(u * TAU * 5) * (.020 + .020 * t) + .012 * sin(u * 9 + t * 3); c = lambda p, n_: shade('#ffffff', .90 + 1.5 * p[2] * (1 if n_[2] > 0 else -1)); m = M('plain', c, 'cloth'); hem = M('plain', lambda p, n_: shade('#ffffff', .66 + 1.2 * p[2] * (1 if n_[2] > 0 else -1)), 'cloth')
    for y0, y1, q in ((.0, .07, hem), (.07, 1.83, m)):
        for s in (1, -1):
            rows = []
            for y in (y0, y1): rows.append([((-.5 + i / n, y + .012 * sin(i * 2.1) * (y == 0), z(i / n, 1 - y / 1.83) + s * .0015), (-s * 2.2 * cos(i / n * TAU * 5) * (.3 + .3 * (1 - y / 1.83)), 0, s)) for i in range(n + 1)])
            grid(rows, q)
@part
def track():                                                            # the rail it hangs on, along x from 0 to 2.55, y 0, with three rods to the ceiling .90 higher
    blk(0, 2.55, 0, .034, -.014, .014, BARE, 'xXyYzZ')
    for x in (.35, 1.45, 2.5): blk(x - .008, x + .008, .034, .90, -.008, .008, BARE, 'xXzZ'); blk(x - .035, x + .035, .885, .90, -.035, .035, BARE, 'xXyzZ')
    for i in range(8): x = .14 + i * .31; blk(x - .006, x + .006, -.022, 0, -.006, .006, BARE, 'xXzZ')
@part
def aid():                                                              # first aid on the wall, .46 x .50 x .16, y 0 its foot, z 0 the wall
    m = M('steel', '#ffffff', 'line'); blk(-.23, .23, 0, .50, 0, .145, m, 'xXyY'); blk(-.235, .235, -.004, .504, .145, .160, m, 'xXyYZ'); plus(.30, .22, .072, .160, .164, RED, RED); blk(.175, .195, .20, .28, .160, .182, BARE, 'xXyYZ'); quads([([(-.15, .07, .1615), (.10, .07, .1615), (.10, .12, .1615), (-.15, .12, .1615)], (0, 0, 1))], ACC)
@part
def reading():                                                          # over the head of a bed: a shelf for the wires, a bell, the number in a ring. .9 x .2, z 0 the wall
    blk(-.45, .45, 0, .14, 0, .045, M('steel', '#ffffff', 'line'), 'xXyYZ'); blk(-.45, .45, .050, .062, .045, .052, ACC, 'yYZ')
    for x in (-.32, -.22, .30): disc(x, .098, .047, .020, DARK, 1, 8); disc(x, .098, .050, .026, BARE, 1, 8, .018)


run('clinic')
