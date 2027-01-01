"""Walls' skins, roofs, porch, columns, stage, mast of the casino (src/art/casino/shell.js puts them up). Long things are one metre along x (or y) and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

WALL, TILE, CAP, LINE, GOLD, TRIM, WOOD, DARK, GRAVEL, TAR, KERB, STEEL, CREAM, GOLDIN = [(lambda a: lambda: M(*a))(a) for a in (('plaster', '#ffffff', 'wall'), ('tile', '#ffffff', 'tile'), ('concrete', '#ffffff', 'cap'), ('plaster', '#ffffff', 'line'), ('sheet', '#ffffff', 'gold'), ('sheet', '#ffffff', 'trim'), ('wood', '#ffffff', 'wood'), ('wood', '#ffffff', 'dark'), ('concrete', '#ffffff', 'gravel'), ('plastic', '#2f2b27'), ('concrete', '#8b8172'), ('steel', '#ffffff', 'steel'), ('sheet', '#ffffff', 'line'), ('plain', '#ffffff', 'gold'))]      # made when a part asks for them
AX = {'x': lambda x, y, z: (x, y, z), 'y': lambda x, y, z: (-y, x, z), 'z': lambda x, y, z: (-z, y, x)}      # where the length of a run goes

def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def prof(sec, mat, a=-.5, b=.5, ax='x', at_=(0, 0, 0), close=False, ends=()):
    """a folded sheet or a rolled bar: section [(z, y), ...], out along the bottom, up the front, back over the top, down the back. Two triangles a side. ends: -1 and/or 1, closed there"""
    T = AX[ax]; Q = []; s = lambda p: tuple(v3(p) + v3(at_))
    for (z0, y0), (z1, y1) in zip(sec, sec[1:] + sec[:1] if close else sec[1:]): Q.append(([s(T(a, y0, z0)), s(T(b, y0, z0)), s(T(b, y1, z1)), s(T(a, y1, z1))], T(0, -(z1 - z0), y1 - y0)))
    for e in ends: Q.append(([s(T(a if e < 0 else b, y, z)) for z, y in sec], T(e, 0, 0)))
    quads(Q, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def stick(a, b, side, w, t, mat):
    """a flat bar from a to b without ends, w wide towards `side`, t thick: 8 triangles"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); u = np.cross(d, s); s = s * w / 2; u = u * t / 2
    quads([([a + p, b + p, b + q, a + q], p + q) for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u))], mat)
def pipe(pts, mat, n=10, at_=(0, 0)):
    """an upright tube through [(radius, y), ...] without ends"""
    P, N, I = [], [], []
    for (r0, y0), (r1, y1) in zip(pts, pts[1:]):
        o = len(P); k = unit(v3((y1 - y0, r0 - r1)))
        for i in range(n + 1): a = TAU * i / n; P += [(at_[0] + r * cos(a), y, at_[1] + r * sin(a)) for r, y in ((r0, y0), (r1, y1))]; N += [(k[0] * cos(a), k[1], k[0] * sin(a))] * 2
        for i in range(n): q = o + i * 2; I += [q, q + 1, q + 3, q, q + 3, q + 2]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def both(c, n, mat): quads([(c, n), (c, tuple(-v for v in n))], mat)
def bolts(r, y, mat=STEEL, s=.018):
    for x in (-r, r):
        for z in (-r, r): blk(x - s, x + s, y, y + .032, z - s, z + s, mat, 'xXYzZ')
def prism(sec, y0, y1, mat, top=True):
    """an upright bar with the outline [(x, z), ...] (any way round), closed above"""
    n = len(sec); s = sum(sec[i][0] * sec[(i + 1) % n][1] - sec[(i + 1) % n][0] * sec[i][1] for i in range(n)); w = 1 if s > 0 else -1; quads([([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (w * (b[1] - a[1]), 0, -w * (b[0] - a[0]))) for a, b in zip(sec, sec[1:] + sec[:1])], mat)
def beam4(a, b, w, h, mat, ends=(0, 1)):
    """a box section from a to b, w wide and h high, closed at its ends"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(np.cross(d, v3((0, 1, 0)))) * w / 2; u = np.cross(s, d); u = unit(u) * h / 2; quads([([a + p, b + p, b + q, a + q], p + q) for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u))] + [([(a, b)[e] + k for k in (s + u, s - u, -s - u, -s + u)], d * (1 if e else -1)) for e in ends], mat)

def wrap(sec, mat, L=.2):
    """the same section [(z, y), ...] round the corner at x 0, z 0 on the left of a wall, L back along its end: fits on a run of prof() that stops at x 0"""
    Q = []
    for (z0, y0), (z1, y1) in zip(sec, sec[1:]):
        Q += [([(0, y0, z0), (-z0, y0, z0), (-z1, y1, z1), (0, y1, z1)], (0, -(z1 - z0), y1 - y0)), ([(-z0, y0, z0), (-z0, y0, -L), (-z1, y1, -L), (-z1, y1, z1)], (-(y1 - y0), -(z1 - z0), 0))]
    quads(Q, mat)
def loft(L, mat, cut=0, top=False):
    """a square post (its corners cut off by `cut`) through the levels [(half width, y), ...]"""
    def ring(h): return [(h, h), (-h, h), (-h, -h), (h, -h)] if not cut else [(h, h - cut), (h - cut, h), (cut - h, h), (-h, h - cut), (-h, cut - h), (cut - h, -h), (h - cut, -h), (h, cut - h)]
    Q = []
    for (h0, y0), (h1, y1) in zip(L, L[1:]):
        A, B = ring(h0), ring(h1); n = len(A)
        for i in range(n):
            j = (i + 1) % n; mx, mz = A[i][0] + A[j][0] + B[i][0] + B[j][0], A[i][1] + A[j][1] + B[i][1] + B[j][1]; l = math.hypot(mx, mz); Q.append(([(A[i][0], y0, A[i][1]), (A[j][0], y0, A[j][1]), (B[j][0], y1, B[j][1]), (B[i][0], y1, B[i][1])], (mx / l * (y1 - y0), h0 - h1, mz / l * (y1 - y0)) if y1 - y0 > 1e-6 else (0, h0 - h1, 0)))
    if top: Q.append(([(x, L[-1][1], z) for x, z in ring(L[-1][0])], (0, 1, 0)))
    quads(Q, mat)
# the four signs of the cards, 2 high, as fans of corners: (first corner = where the fan starts)
HEART = [(0, -.95), (.80, .05), (.90, .58), (.44, .88), (0, .44), (-.44, .88), (-.90, .58), (-.80, .05)]
def suit(k):
    st = [(0, -.15), (-.30, -.95), (.30, -.95)]; disc = lambda x, y, r: [(x + r * cos(a * TAU / 6 + .52), y + r * sin(a * TAU / 6 + .52)) for a in range(6)]
    return {'heart': [HEART], 'spade': [[(-x, -y * .88 + .12) for x, y in HEART], st], 'diamond': [[(0, -.98), (.68, 0), (0, .98), (-.68, 0)]], 'club': [disc(0, .46, .45), disc(-.46, -.20, .45), disc(.46, -.20, .45), st]}[k]


# ---------------------------------------------------------------- on the walls outside: z 0 its face, y 0 the floor
PLINTH = [(.062, -.50), (.062, .05), (.040, .075), (.040, .70)]; COURSE = [(.040, .70), (.075, .70), (.075, .752), (0, .785)]; BAND = [(0, 2.975), (.030, 2.985), (.030, 3.09), (0, 3.11)]; CORN = [(0, 3.90), (.030, 3.905), (.030, 3.955), (.055, 3.975), (.055, 4.03), (.15, 4.13), (.15, 4.195)]
def run3(f):
    f(PLINTH[:3], KERB); f(PLINTH[2:], TILE); f(COURSE, CAP)
def corn(f): f(CORN[:3], GOLD); f(CORN[2:], LINE)
@part
def plinth(): run3(prof)
@part
def plinthturn(): run3(wrap)
@part
def band(): prof(BAND, LINE)
@part
def bandturn(): wrap(BAND, LINE)
@part
def cornice(): corn(prof)
@part
def corniceturn(): corn(wrap)
def turn(z, k): return [(0, -k), (z, -k), (z, z), (-k, z), (-k, 0)]      # round a corner (x 0, z 0) on the left
@part
def pier(): prof(turn(.034, .52), WALL, 0, 1, 'y')                        # at the corners of the house, 1 high
@part
def pierhead():                                                         # its head, y 0 = where the cornice begins
    for y0, y1, o, m in ((-.30, -.27, .046, GOLD), (-.13, -.09, .050, LINE), (-.09, 0, .064, LINE)): quads([([(-o, y0, o), (.52 + o - .034, y0, o), (.52 + o - .034, y1, o), (-o, y1, o)], (0, 0, 1)), ([(-o, y0, o), (-o, y0, -.52), (-o, y1, -.52), (-o, y1, o)], (-1, 0, 0)), ([(-o, y0, o), (.52 + o - .034, y0, o), (.52, y0, 0), (0, y0, 0)], (0, -1, 0)), ([(.52 + o - .034, y0, 0), (.52 + o - .034, y0, o), (.52 + o - .034, y1, o), (.52 + o - .034, y1, 0)], (1, 0, 0))], m)
@part
def pilaster(): prof([(0, -.5), (.034, -.5), (.034, .5), (0, .5)], WALL, 0, 1, 'y')      # 1 wide and 1 high
@part
def pilhead():                                                          # 1 wide
    for y0, y1, o, d, m in ((-.30, -.27, .046, .04, GOLD), (-.13, -.09, .050, .05, LINE), (-.09, 0, .064, .09, LINE)): blk(-.5 - d, .5 + d, y0, y1, 0, o, m, 'yZ' if y0 < -.2 else 'xXyZ' if y0 > -.1 else 'xXZ')
for _k in ('heart', 'spade', 'diamond', 'club'):
    def _f(k=_k):                                                       # one of them raised out of the plaster, 2 high (to be made smaller)
        for P in suit(k):
            n = len(P); quads([([(x, y, .10) for x, y in P], (0, 0, 1))], GOLD); s = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); w = 1 if s > 0 else -1
            if k != 'club': quads([([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], .10), (a[0], a[1], .10)], (w * (b[1] - a[1]), -w * (b[0] - a[0]), 0)) for a, b in zip(P, P[1:] + P[:1])], M('sheet', '#9a9a9a', 'gold'))
    _f.__name__ = _k; part(_f)
@part
def downpipe():                                                         # from a hopper under the cornice into the sand
    blk(-.12, .12, 3.62, 3.84, 0, .17, STEEL, 'xXZY'); quads([([(-.12, 3.62, 0), (-.12, 3.62, .17), (-.045, 3.48, .11), (-.045, 3.48, .02)], (-1, -.5, 0)), ([(.12, 3.62, 0), (.12, 3.62, .17), (.045, 3.48, .11), (.045, 3.48, .02)], (1, -.5, 0)), ([(-.12, 3.62, .17), (.12, 3.62, .17), (.045, 3.48, .11), (-.045, 3.48, .11)], (0, -.5, 1))], STEEL)
    tube([(0, 3.50, .10), (0, .22, .10), (0, .06, .15), (0, -.04, .28)], .045, STEEL(), seg=5, res=1, smooth_=False)
    for y in (1.3, 2.6): blk(-.065, .065, y, y + .04, 0, .150, STEEL, 'xXyYZ')


# ---------------------------------------------------------------- the roofs. Edge of a plate: z 0 = its end, y 0 = its underside
EDGE = [(-.10, -.012), (.022, -.012), (.022, .045), (.008, .055), (.008, .20)]
@part
def eave(): prof(EDGE, LINE)
@part
def eaveturn(): wrap(EDGE, LINE, .3)
# the low wall round it, .8 high, its middle z 0, .14 thick, z to the outside
LIP = [(.072, 0), (.100, .005), (.100, .055), (.072, .070)]; LIPTOP = [(.072, .60), (.094, .61), (.094, .65), (.072, .665)]; LIPCAP = [(.072, .745), (.115, .755), (.115, .825), (-.095, .845), (-.095, .765), (-.070, .765)]
@part
def lip(): prof(LIP, GOLD); prof([(.072, .070), (.072, .75)], TRIM); prof(LIPTOP, GOLD); prof(LIPCAP, CREAM); prof([(-.070, .77), (-.070, 0)], TRIM)
@part
def lipend():                                                           # the end of the long ones, on the left: round to the face of the short ones
    for s, m in ((LIP, GOLD), ([(.072, .070), (.072, .75)], TRIM), (LIPTOP, GOLD), (LIPCAP[:3], CREAM)): wrap([(z - .072, y) for z, y in s], m, .169)
    quads([([(-.043, .825, .043), (0, .825, .043), (0, .845, -.167), (-.043, .845, -.167)], (0, 1, 0))], CREAM)
@part
def fin(): blk(-.055, .055, .070, .60, .072, .096, TRIM, 'xXZ'); blk(-.020, .020, .665, .745, .072, .098, GOLD, 'Z')      # what divides it into fields
@part
def liplow(): prof([(.072, 0), (.072, .24)], TRIM); prof([(.072, .235), (.105, .245), (.105, .315), (-.090, .330), (-.090, .25), (-.070, .25), (-.070, 0)], CREAM)      # that of the wing, .3 high
@part
def liplowend(): wrap([(0, 0), (0, .24)], TRIM, .169); wrap([(0, .235), (.033, .245), (.033, .315)], CREAM, .169); quads([([(-.033, .315, .033), (0, .315, .033), (0, .330, -.162), (-.033, .330, -.162)], (0, 1, 0))], CREAM)


# ---------------------------------------------------------------- the porch: 7.6 x .3 x 3.5, y 0 = its underside, its middle at 0. Front and sides stay smooth between .05 and .25: there go the bulbs
@part
def porch():
    W_, Z = 3.8, 1.75; S = [([(-.14, .030), (-.14, -.030), (.026, -.030), (.026, .034), (0, .046)], GOLD), ([(0, .046), (0, .254)], TRIM), ([(0, .254), (.032, .264), (.032, .318), (-.10, .326), (-.10, .27)], GOLD)]
    for s, m in S:
        Q = []
        for (o0, y0), (o1, y1) in zip(s, s[1:]):
            Q.append(([(-W_ - o0, y0, Z + o0), (W_ + o0, y0, Z + o0), (W_ + o1, y1, Z + o1), (-W_ - o1, y1, Z + o1)], (0, -(o1 - o0), y1 - y0)))
            for e in (-1, 1): Q.append(([(e * (W_ + o0), y0, Z + o0), (e * (W_ + o0), y0, -Z + .05), (e * (W_ + o1), y1, -Z + .05), (e * (W_ + o1), y1, Z + o1)], (e * (y1 - y0), -(o1 - o0), 0)))
        quads(Q, m)
    quads([([(-W_ + .1, .285, -Z), (W_ - .1, .285, -Z), (W_ - .1, .285, Z - .1), (-W_ + .1, .285, Z - .1)], (0, 1, 0))], GRAVEL); quads([([(-W_ + .13, .030, -Z), (W_ - .13, .030, -Z), (W_ - .13, .030, Z - .13), (-W_ + .13, .030, Z - .13)], (0, -1, 0))], M('plain', '#ffffff', 'soffit'))
    # its underside: three fields with a lozenge in each, and the beams between them
    for x in (-1.25, 1.25): blk(x - .07, x + .07, -.030, .03, -Z, Z - .14, DARK, 'xXy')
    for X in (-2.45, 0, 2.45):
        r, g, t = .86, 1.16, .045; C = lambda a: [(X, .018, -.05 - g * a), (X + r * a, .018, -.05), (X, .018, -.05 + g * a), (X - r * a, .018, -.05)]; A, B = C(1), C(1 - t); quads([([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], (0, -1, 0)) for i in range(4)], GOLDIN); quads([(C(.30), (0, -1, 0))], GOLDIN)
@part
def leg():                                                              # solid .09 x 3.02, y 0 = the ground, in the foot up to .3
    pipe([(.052, .30), (.052, .37), (.035, .41), (.030, 2.72), (.060, 3.0)], CREAM, 6); pipe([(.044, .47), (.044, .52)], GOLD, 6); pipe([(.030, 2.64), (.046, 2.66), (.046, 2.71), (.030, 2.73)], GOLD, 6)
@part
def legs():                                                             # between two of them: x 0 = the middle, they stand at +-.15. Lozenges, one over the other
    for y in (.95, 1.45, 1.95): both([(0, y - .21, 0), (.118, y, 0), (0, y + .21, 0), (-.118, y, 0)], (0, 0, 1), TRIM)
    for y in (1.2, 1.7): both([(0, y - .06, 0), (.024, y, 0), (0, y + .06, 0), (-.024, y, 0)], (0, 0, 1), GOLD)
    blk(-.125, .125, .66, .69, -.012, .012, STEEL, 'yYzZ'); blk(-.125, .125, 2.21, 2.24, -.012, .012, STEEL, 'yYzZ')
@part
def foot():                                                             # .7 x .3 x .42
    blk(-.35, .35, -.3, .235, -.21, .21, TILE, 'xXzZ'); a, b = (.365, .225), (.31, .17); quads([([(s * a[0], .265, -a[1]), (s * a[0], .265, a[1]), (s * b[0], .30, b[1]), (s * b[0], .30, -b[1])], (s * .5, 1, 0)) for s in (-1, 1)] + [([(-a[0], .265, s * a[1]), (a[0], .265, s * a[1]), (b[0], .30, s * b[1]), (-b[0], .30, s * b[1])], (0, 1, s * .5)) for s in (-1, 1)] + [([(-b[0], .30, -b[1]), (b[0], .30, -b[1]), (b[0], .30, b[1]), (-b[0], .30, b[1])], (0, 1, 0))], CAP); blk(-.365, .365, .22, .265, -.225, .225, CAP, 'xXzZ')
@part
def doorstep():                                                         # before the door, worn in the middle: z 0 = the wall, y 0 = the ground
    P = [(-1.55, .060), (-.9, .058), (0, .048), (.9, .058), (1.55, .060)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]): quads([([(x0, y0 + .03, .05), (x1, y1 + .03, .05), (x1, y1 + .03, .50), (x0, y0 + .03, .50)], (0, 1, 0)), ([(x0, y0 + .03, .50), (x1, y1 + .03, .50), (x1, y1 + .008, .53), (x0, y0 + .008, .53)], (0, 1, 1)), ([(x0, -.3, .53), (x1, -.3, .53), (x1, y1 + .008, .53), (x0, y0 + .008, .53)], (0, 0, 1))], CAP)
    quads([([(s * 1.55, -.3, .05), (s * 1.55, -.3, .53), (s * 1.55, .068, .53), (s * 1.55, .09, .50), (s * 1.55, .09, .05)], (s, 0, 0)) for s in (-1, 1)], CAP)


# ---------------------------------------------------------------- the post of the tall sign: solid .28 x .28 x 6. Eight sides, thinner from ring to ring
@part
def mast():
    loft([(.30, -.3), (.30, .16), (.26, .20), (.20, .20)], CAP, .09)
    for y0, y1, r0, r1 in ((.20, 2.10, .140, .130), (2.10, 4.05, .112, .104), (4.05, 5.98, .088, .082)):
        pipe([(r0, y0), (r1, y1)], M('sheet', '#ffffff', 'trim'), 8); pipe([(r0 + .016, y0), (r0 + .034, y0 + .03), (r0 + .034, y0 + .09), (r0 + .006, y0 + .13)], GOLD, 8); pipe([(r1 + .010, y1 - .30), (r1 + .010, y1 - .22)], CREAM, 8)
    pipe([(.085, 5.84), (.16, 5.94), (.16, 5.99)], GOLD, 8)


# ---------------------------------------------------------------- in the rooms, on a wall
@part
def skirt(): prof([(.026, .012), (.026, .122), (.010, .138)], M('wood', '#ffffff', 'wood'))
@part
def rail(): prof([(.030, 1.035), (.037, 1.045), (.037, 1.085), (.026, 1.100), (.008, 1.108)], WOOD)
@part
def picrail(): prof([(.010, 3.37), (.034, 3.385), (.034, 3.415), (.010, 3.435)], GOLDIN)
@part
def cove(): prof([(.010, 3.86), (.030, 3.865), (.030, 3.90)], GOLDIN); prof([(.030, 3.90), (.050, 3.925), (.050, 3.965), (.135, 4.075), (.135, 4.20)], WOOD)
@part
def tilecap(): prof([(.024, 0), (.024, .070), (0, .078)], M('tile', '#ffffff', 'cap'))
@part
def column():                                                           # solid .34 x .34 from the floor to the beam (4.0 over the floor)
    loft([(.235, 0), (.235, .17), (.190, .26)], DARK); loft([(.200, .255), (.200, .285)], GOLDIN)
    loft([(.165, .26), (.160, 3.30)], WOOD, .045); loft([(.182, .96), (.182, .99)], GOLDIN, .050)
    loft([(.160, 3.30), (.188, 3.32), (.166, 3.39)], GOLDIN, .045); loft([(.166, 3.39), (.222, 3.72)], WOOD, .045); loft([(.225, 3.72), (.242, 3.73), (.242, 3.77)], GOLDIN); loft([(.242, 3.77), (.270, 3.83), (.270, 4.0)], DARK)
@part
def rose():                                                             # on the ceiling over a chandelier, y 0 = its face: a star of sixteen, a knob, the rod down to the chain
    n = 16; P = [((.46 if i % 2 == 0 else .27) * cos(TAU * i / n), (.46 if i % 2 == 0 else .27) * sin(TAU * i / n)) for i in range(n)]
    quads([([(0, -.030, 0), (*(P[i][0], -.006, P[i][1]),), (*(P[(i + 1) % n][0], -.006, P[(i + 1) % n][1]),)], ((P[i][0] + P[(i + 1) % n][0]) * .12, -1, (P[i][1] + P[(i + 1) % n][1]) * .12)) for i in range(n)], GOLDIN); pipe([(.022, -.155), (.11, -.04)], M('bare', '#a07a3a'), 8); pipe([(.011, -.245), (.011, -.15)], M('bare', '#a07a3a'), 5)
@part
def canopy(): pipe([(.014, -.088), (.062, -.030), (.062, 0)], M('bare', '#a07a3a'), 6)      # where the cord of a lamp goes into the ceiling
@part
def stage():                                                            # 3.3 x .2 x 3.3, its middle at 0, y 0 = the floor. The sides to the walls (right, front) stay open
    n = 11; t = [1, .88, .95, .82, .97, .90, .99, .85, .93, .87, .96]; h = 1.65; quads([([(-h, .190, -h), (h, .190, -h), (h, .190, h), (-h, .190, h)], (0, 1, 0))], M('plain', '#14100c'))
    for i in range(n):
        x0, x1 = -h + 2 * h * i / n, -h + 2 * h * (i + 1) / n; j = (-.5, .9, -1.0, .2, 1.1, -.2, .6, -.9, .0, .8, -.6)[i]
        for a, b, k in ((-h, j - .003, i), (j + .003, h, i + 4)): quads([([(a, .2, x0 + .004), (b, .2, x0 + .004), (b, .2, x1 - .003), (a, .2, x1 - .003)], (0, 1, 0))], M('wood', shade('#ffffff', t[k % 11]), 'board'))
    pass
@part
def stageside():                                                        # one side: nosing, riser with fields, 1 long, z 0 = its edge
    prof([(.004, .152), (.030, .158), (.042, .180), (.036, .2045), (-.03, .2045)], GOLDIN); prof([(.022, .008), (.022, .046), (.004, .056), (.004, .156)], DARK)
@part
def strip(): prof([(.13, .012), (.125, .030), (-.125, .030), (-.13, .012)], M('bare', '#b59a62'))      # a strip of brass on the floor


run('casinoshell')