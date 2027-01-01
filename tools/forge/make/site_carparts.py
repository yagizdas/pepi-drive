"""The dealer for car parts (src/art/carparts.js puts it up): enamelled panels, the folded roof over the front, the fin with its cog, letters, the tall sign, the counter. Long things are one metre along x (or y) and get stretched.
The letters are drawn twice, here with their sides and there as paint: table GLYPH in carparts.js"""
import sys, os, re, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K
GLYPH = json.loads(re.search(r'GLYPH = (\{.*?\n\});', open(K.F.REPO + '/src/art/carparts.js', encoding='utf8').read(), re.S).group(1))
T_ = lambda surf, tint, c='#ffffff': (lambda: M(surf, c, tint))
PANEL, TRIM, MAIN, CREAM, KERB, STEEL, ALU, SOFFIT, TOP, WOOD, DARK = T_('sheet', 'c'), T_('sheet', 'trim'), T_('sheet', 'main'), T_('sheet', 'cream'), T_('concrete', 'kerb'), T_('steel', 'steel'), T_('bare', None, '#b9bab2'), T_('plain', 'soffit'), T_('concrete', 'top'), T_('wood', 'wood'), T_('steel', None, '#2c2a27')


def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); k = sum((np.cross(c[i] - c[0], c[i + 1] - c[0]) for i in range(1, len(c) - 1)), np.zeros(3)); f = float(k.dot(n)) > 0; n = unit(k) * (1 if f else -1); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c)
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def prof(sec, mat, a=-.5, b=.5):
    """a folded sheet along x: section [(z, y), ...], out along the bottom, up the front, back over the top"""
    quads([([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], (0, -(z1 - z0), y1 - y0)) for (z0, y0), (z1, y1) in zip(sec, sec[1:])], mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def beam4(a, b, side, w, t, mat, ends=()):
    """a flat bar from a to b, w wide towards `side`, t thick"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); u = np.cross(d, s); s = s * w / 2; u = u * t / 2
    quads([([a + p, b + p, b + q, a + q], p + q) for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u))] + [([(a, b)[e] + k for k in (s + u, s - u, -s - u, -s + u)], d * (1 if e else -1)) for e in ends], mat)
def loft(L, mat, top=False):
    """a square post through the levels [(half width x, half width z, y), ...]"""
    r = lambda l: [(l[0], l[2], l[1]), (-l[0], l[2], l[1]), (-l[0], l[2], -l[1]), (l[0], l[2], -l[1])]; n = ((0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0)); Q = []
    for a, b in zip(L, L[1:]): A, B = r(a), r(b); Q += [([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], (n[i][0], .001 if b[2] > a[2] else (1 if a[0] > b[0] else -1) * 9, n[i][2])) for i in range(4)]
    if top: Q.append((r(L[-1]), (0, 1, 0)))
    quads(Q, mat)


# ---------------------------------------------------------------- on the walls: z 0 their face, y 0 the floor
@part
def panel():                                                            # one plate of enamel, 1 x 1, y 0 = its foot
    e, z = .014, .024; a = [(-.5, 0), (.5, 0), (.5, 1), (-.5, 1)]; b = [(-.5 + e, e), (.5 - e, e), (.5 - e, 1 - e), (-.5 + e, 1 - e)]; n = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    quads([([(*q, z) for q in b], (0, 0, 1))] + [([(*a[i], .002), (*a[(i + 1) % 4], .002), (*b[(i + 1) % 4], z), (*b[i], z)], (*n[i], .7)) for i in range(4)], PANEL)
@part
def plinth(): prof([(.05, -.5), (.05, .095), (.026, .125), (0, .13)], KERB)
@part
def corner(): quads([([(-.036, 0, .036), (.055, 0, .036), (.055, 1, .036), (-.036, 1, .036)], (0, 0, 1)), ([(-.036, 0, .036), (-.036, 0, -.055), (-.036, 1, -.055), (-.036, 1, .036)], (-1, 0, 0)), ([(.055, 0, .036), (.055, 0, 0), (.055, 1, 0), (.055, 1, .036)], (1, 0, 0)), ([(-.036, 0, -.055), (0, 0, -.055), (0, 1, -.055), (-.036, 1, -.055)], (0, 0, -1))], ALU)      # on the left, 1 high
@part
def coping():                                                           # the low wall round the roof, .5 high and .14 thick, z to the outside
    prof([(-.07, 0), (.07, 0), (.07, .36)], MAIN); prof([(.07, .36), (.105, .375), (.105, .48), (.085, .505), (-.085, .525), (-.085, .46)], CREAM); prof([(-.07, .5), (-.07, 0)], MAIN)


# ---------------------------------------------------------------- the folded roof: one fold, 1 wide, its middle at 0. y 0 = the foot of its solid, back end z -.96
@part
def fold():
    B, V, T, h, t = -.96, .55, 1.06, .68, .11
    for s in (-1, 1):
        quads([([(s * .5, 0, B), (s * .5, 0, V), (0, h, T), (0, h, B)], (-s * h, -.5, 0))], SOFFIT); quads([([(s * .5, t, B), (s * .5, t, V), (0, h + t, T), (0, h + t, B)], (s * h, .5, 0))], TOP)
        o = .035; a, b = (s * .5, V), (0, T); q = lambda p, y, z: (p[0], (0 if p is a else h) + y, p[1] + z); n = (s * .5, 0, .5)
        quads([([q(a, -.045, o), q(b, -.045, o), q(b, .155, o), q(a, .155, o)], n)], TRIM); quads([([q(a, .155, o + .018), q(b, .155, o + .018), q(b, .225, o + .018), q(a, .225, o + .018)], n), ([q(a, .225, o + .018), q(b, .225, o + .018), q(b, .215, -.04), q(a, .215, -.04)], (0, 1, 0)), ([q(a, .155, o + .018), q(b, .155, o + .018), q(b, .155, o), q(a, .155, o)], (0, -1, 0))], CREAM)
        quads([([q(a, -.045, o), q(b, -.045, o), q(b, -.045, -.03), q(a, -.045, -.03)], (0, -1, 0)), ([q(a, -.045, -.03), q(b, -.045, -.03), q(b, .02, -.03), q(a, .02, -.03)], (-n[0], 0, -1)), ([q(a, .215, -.04), q(b, .215, -.04), q(b, .08, -.04), q(a, .08, -.04)], (-n[0], 0, -1))], TRIM)
@part
def foldend(): blk(-.014, .004, -.01, .13, -.96, .519, TRIM, 'xYy'); blk(-.014, .004, -.045, .225, .52, .603, TRIM, 'xYy')      # where the row ends, on the left


# ---------------------------------------------------------------- the fin, seen from the side: x of the solid its thickness, y 0 = its foot
FF, FB = [(.0, .75), (5.55, 1.40)], [(.42, -1.23), (5.55, -.05)]          # front and back edge (y, z)
@part
def fin():
    (a, b), (c, d) = [[(y, z) for y, z in e] for e in (FF, FB)]
    for s in (-1, 1): quads([([(s * .13, *a), (s * .13, *b), (s * .13, *d), (s * .13, *c)], (s, 0, 0))], MAIN)
    for e, k in ((FF, 1), (FB, -1)): beam4((0, *e[0]), (0, *e[1]), (1, 0, 0), .34, .07, CREAM, (0, 1))
    beam4((0, *a), (0, *c), (1, 0, 0), .30, .05, CREAM); beam4((0, 5.55, 1.43), (0, 5.55, -.08), (1, 0, 0), .36, .08, CREAM, (0, 1))
def wheel(r0, r1, hole, n, t, mat):
    P = []
    for i in range(n):
        for u, r in ((.06, r0), (.20, r1), (.46, r1), (.60, r0)): a = TAU * (i + u) / n; P.append((r * cos(a), r * sin(a)))
    m = n * 2; H = [(hole * cos(TAU * (i + .33) / m * 2), hole * sin(TAU * (i + .33) / m * 2)) for i in range(n)]; plate(P, t, (0, 0, 0), mat(), r=0, holes=[H])
@part
def cog():                                                              # the sign of the house, .78 from its middle to its teeth, looks to z and -z
    wheel(.62, .78, .43, 10, .17, TRIM)
    for i in range(5): a = TAU * i / 5 + TAU / 4; beam4((.10 * cos(a), .10 * sin(a), 0), (.45 * cos(a), .45 * sin(a), 0), (-sin(a), cos(a), 0), .085, .07, CREAM)
    n = 10
    for s in (-1, 1):
        R = lambda r, z: [(r * cos(TAU * i / n), r * sin(TAU * i / n), s * z) for i in range(n)]; A, B, C_ = R(.17, .0), R(.17, .085), R(.09, .115)
        for p, q, m in ((A, B, CREAM), (B, C_, CREAM)): quads([([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]], (p[i][0] + p[(i + 1) % n][0], p[i][1] + p[(i + 1) % n][1], s * .01 if p is A else s * .2)) for i in range(n)], m)
        quads([(C_, (0, 0, s))], TRIM)


# ---------------------------------------------------------------- letters, 1 high, 0 at their lower left, and the rail they stand on
for _k, _g in GLYPH.items():
    def _f(g=_g): plate([(x / 100, y / 100) for x, y in g[1]], .15, (0, 0, .075), M('sheet', '#ffffff', 'trim'), r=0, holes=[[(x / 100, y / 100) for x, y in h] for h in g[2:]])
    _f.__name__ = 'l_' + _k; part(_f)
@part
def rail(): blk(-.5, .5, -.06, 0, -.03, .17, STEEL, 'yYzZ'); blk(-.5, .5, .66, .71, -.05, 0, STEEL, 'yYzZ')
@part
def railpost(): blk(-.045, .045, 0, 1.5, -.045, .045, STEEL, 'xXzZY'); blk(-.11, .11, .0, .03, -.11, .11, STEEL, 'xXzZY')


# ---------------------------------------------------------------- the tall sign: a post of 7.6 m and a leaning board of 3 x 1.7 x .3
@part
def pole():
    loft([(.42, .42, -.35), (.42, .42, .12), (.36, .36, .18)], KERB, True)
    for y0, y1, w0, w1, m in ((.18, 2.3, .150, .140, MAIN), (2.3, 2.48, .165, .165, CREAM), (2.48, 5.2, .125, .115, MAIN), (5.2, 5.38, .140, .140, CREAM), (5.38, 7.6, .100, .090, MAIN)): loft([(w0, w0, y0), (w1, w1, y1)], m, m is CREAM or w0 > .14)
@part
def board():
    P = [(-1.5, .10), (-1.42, 0), (1.26, 0), (1.34, .08), (1.5, 1.60), (1.42, 1.7), (-1.26, 1.7), (-1.34, 1.62)]; plate(P, .28, (0, 0, 0), TRIM(), r=0); blk(-.06, .06, 1.69, 1.80, -.06, .06, STEEL, 'xXzZ')
@part
def boardarm(): blk(-.35, .35, -.10, .01, -.05, .05, STEEL, 'xXyzZ')


# ---------------------------------------------------------------- in the shop
@part
def counter():                                                          # 1.7 x .89 x .58, y 0 = the floor, z to the customer
    blk(-.81, .81, 0, .12, -.27, .22, DARK, 'xXZ'); blk(-.85, .85, .12, .89, -.29, .29, MAIN, 'xXZzy')
    for x in (-.566, 0, .566):
        blk(x - .245, x + .245, .20, .80, .29, .306, CREAM, 'xXYZ')
        for i in (-1, 0, 1): blk(x + i * .15 - .035, x + i * .15 + .035, .25, .75, .306, .322, TRIM, 'xXYZ')
    blk(-.86, .86, .835, .865, .28, .312, ALU, 'xXyYZ')
@part
def countertop():                                                       # 1.86 x .06 x .78, a band of metal round it, worn in the middle
    X = (-.93, -.45, .1, .55, .93); Y = (.060, .058, .052, .057, .060)
    for i in range(4): quads([([(X[i], Y[i], .375), (X[i + 1], Y[i + 1], .375), (X[i + 1], .060, -.02), (X[i], .060, -.02)], (0, 1, 0)), ([(X[i], .060, -.02), (X[i + 1], .060, -.02), (X[i + 1], .060, -.37), (X[i], .060, -.37)], (0, 1, 0))], WOOD)
    blk(-.935, .935, 0, .056, -.39, .39, ALU, 'xXyzZ')
@part
def trough():                                                           # over a long lamp, 1.9 along x. y 0 = its tube, hangs on two rods from .2
    S = [(.13, -.015), (.05, .055), (-.05, .055), (-.13, -.015)]; prof(S, CREAM, -.95, .95); quads([([(-.95, y0 - .006, z0), (.95, y0 - .006, z0), (.95, y1 - .006, z1), (-.95, y1 - .006, z1)], (0, -abs(z0 - z1), -(z0 + z1) * .9)) for (z0, y0), (z1, y1) in zip(S, S[1:])], CREAM)
    for x in (-.6, .6): blk(x - .008, x + .008, .05, .22, -.008, .008, DARK, 'xXzZ')


run('carparts')
