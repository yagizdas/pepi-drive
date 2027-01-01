"""Radio house (src/art/radiohouse.js puts it up): a front like an old valve radio, its boards, letters, the mast, the mixing desk. Long things are one metre along x (or y) and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, BARE, DARK, WOOD, TRIM, ACC, CAP, LOW, BRASS, CLOTH, BAND, BLACK = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#8d8f8a'), ('bare', '#d9d9d4'), ('steel', '#55534e'), ('wood', '#ffffff', 'wood'), ('wood', '#ffffff', 'trim'), ('sheet', '#ffffff', 'acc'), ('concrete', '#ffffff', 'cap'), ('concrete', '#ffffff', 'low'), ('plastic', '#ffffff', 'brass'), ('plain', '#ffffff', 'cloth'), ('steel', '#ffffff', 'band'), ('plastic', '#24211e'))]      # made when a part asks for them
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



def loft(A, B, NA, NB, mat):
    """a skin between two open outlines with the same number of points, normals given"""
    P, N, I = [], [], []
    for a, b, n, m in zip(A, B, NA, NB): P += [tuple(a), tuple(b)]; N += [tuple(unit(v3(n))), tuple(unit(v3(m)))]
    c = v3(P[2]) - v3(P[0]); d = v3(P[1]) - v3(P[0]); f = float(np.cross(c, d).dot(v3(N[0]))) > 0
    for i in range(len(A) - 1): q = i * 2; I += [q, q + 2, q + 3, q, q + 3, q + 1] if f else [q, q + 3, q + 2, q, q + 1, q + 3]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def arch(w, h, r, n=5, y0=0.):
    """an outline with two round upper corners, from the lower left over the top to the lower right, and the way out of each point"""
    L = [(-w / 2, y0)] + [(-w / 2 + r - r * cos(PI / 2 * i / n), h - r + r * sin(PI / 2 * i / n)) for i in range(n + 1)]; U = [(-1, 0)] + [(-cos(PI / 2 * i / n), sin(PI / 2 * i / n)) for i in range(n + 1)]; return L + [(-x, y) for x, y in L[::-1]], U + [(-x, y) for x, y in U[::-1]]
def fan(P, z, n, mat): quads([([(x, y, z) for x, y in P], (0, 0, n))], mat)


# ---------------------------------------------------------------- on a wall: z 0 its face, y 0 the floor
@part
def plinth(): prof([(.045, -.32), (.045, .24), (0, .275)], LOW)
@part
def plinthend(): blk(-.045, .16, -.32, .27, -.16, .045, LOW, 'xYZ')      # round a corner (x 0, z 0) on the left
@part
def corner(): blk(-.042, .14, 0, 1, -.205, .042, TRIM, 'xXZ')      # 1 high, the same corner
@part
def frieze(): prof([(.040, 2.455), (.040, 2.60)], TRIM); prof([(.018, 2.40), (.046, 2.455)], ACC)      # under the roof
@part
def rim():                                                              # its edge: three round bars like those of a loudspeaker. y 0 to .2, z to the outside, its solid is .12 thick
    for i, m in enumerate((ACC, ACC, ACC)): y = .004 + i * .062; prof([(.062, y), (.094, y + .012), (.106, y + .029), (.094, y + .046), (.062, y + .058)], m)
    prof([(.062, .186), (.112, .186), (.112, .218), (-.075, .228), (-.075, .0)], TRIM)
@part
def rimend(): blk(-.01, .01, -.19, .19, -.062, .100, ACC, 'XzZ'); blk(-.016, .016, .184, .228, -.075, .112, TRIM, 'XZY')      # closes it on the right, and the face of the plate below it


# ---------------------------------------------------------------- the big radio over the door: 2.7 wide, 2.42 high, x 0 its middle, y 0 its foot, z 0 its front, 1.42 deep
RW, RH, RR, RD = 2.70, 2.42, .62, 1.42
@part
def cabinet():                                                          # the box, its back, the frame round the front with a bead of brass
    O, U = arch(RW, RH, RR); k = len(O); N3 = [(x, y, 0) for x, y in U]; W_ = WOOD
    loft([(x, y, -.03) for x, y in O], [(x, y, -RD) for x, y in O], N3, N3, W_)
    A, _ = arch(RW - .06, RH - .03, RR - .03); B, _ = arch(RW - .26, RH - .13, RR - .13, y0=.13); C, _ = arch(RW - .32, RH - .16, RR - .16, y0=.16); D, _ = arch(RW - .36, RH - .18, RR - .18, y0=.18)
    up = [(0, 0, 1)] * k; tilt = [(x, y, 1.) for x, y in U]; inn = [(-x, -y, .6) for x, y in U]
    loft([(x, y, -.03) for x, y in O], [(x, y, 0) for x, y in A], N3, tilt, W_); loft([(x, y, 0) for x, y in A], [(x, y, 0) for x, y in B], up, up, W_)
    loft([(x, y, 0) for x, y in B], [(x, y, .018) for x, y in C], [(x, y, 1.) for x, y in U], up, BRASS); loft([(x, y, .018) for x, y in C], [(x, y, -.085) for x, y in D], inn, inn, BRASS)
    quads([([(-RW / 2 + .03, 0, 0), (RW / 2 - .03, 0, 0), (RW / 2 - .13, .13, 0), (-RW / 2 + .13, .13, 0)], (0, 0, 1))], W_); h = RW / 2
    quads([([(-h + .13, .13, 0), (h - .13, .13, 0), (h - .16, .16, .018), (-h + .16, .16, .018)], (0, -.5, 1)), ([(-h + .16, .16, .018), (h - .16, .16, .018), (h - .18, .18, -.085), (-h + .18, .18, -.085)], (0, 1, .3))], BRASS)
    fan(D, -.085, 1, M('plain', '#ffffff', 'cloth')); fan(O, -RD, -1, M('wood', '#8f8f8f', 'wood'))
    blk(-.62, .62, .98, 1.56, -RD - .03, -RD, DARK, 'xXyYz'); [blk(-.60, .60, 1.06 + i * .15, 1.12 + i * .15, -RD - .055, -RD - .03, STEEL, 'z') for i in range(3)]      # where it breathes, at its back
@part
def ribs_():                                                            # the bars before the cloth, over the strip with the scale
    w, h, r = RW - .36, RH - .18, RR - .18; n = 15
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n; d = abs(x) - (w / 2 - r); top = h - r + (math.sqrt(max(0, r * r - d * d)) if d > 0 else r) + .01; a = .038
        quads([([(x - a, .60, -.085), (x - a * .5, .60, -.035), (x - a * .5, top, -.035), (x - a, top, -.085)], (-1, 0, .4)), ([(x + a, .60, -.085), (x + a * .5, .60, -.035), (x + a * .5, top, -.035), (x + a, top, -.085)], (1, 0, .4)), ([(x - a * .5, .60, -.035), (x + a * .5, .60, -.035), (x + a * .5, top, -.035), (x - a * .5, top, -.035)], (0, 0, 1))], WOOD)
    blk(-w / 2, w / 2, .18, .62, -.085, -.030, WOOD, 'YZ')              # the board with the scale and the knobs
@part
def bezel():                                                            # the ring of the dial, 1.32 across, its middle 0, 0; the face sits at z .012
    lathe([(.660, -.05), (.650, .075), (.600, .105), (.545, .010)], (0, 0, 0), BRASS(), 'z', seg=20)
@part
def slot():                                                             # round the scale: 1.44 x .25
    for a, b, c, d in ((-.72, .72, .125, .155), (-.72, .72, -.155, -.125), (-.75, -.72, -.155, .155), (.72, .75, -.155, .155)): blk(a, b, c, d, 0, .035, BRASS, 'xXyYZ')
@part
def knob(): lathe([(.125, 0), (.092, .04), (.082, .11), (0, .115)], (0, 0, 0), BRASS(), 'z', seg=9); quads([([(-.010, .02, .1165), (.010, .02, .1165), (.010, .078, .1165), (-.010, .078, .1165)], (0, 0, 1))], BLACK)
@part
def sill():                                                             # the edge of the porch the radio stands on: front and both sides. y 0 = its underside, z 0 = the front of its solid, 2.7 wide, 1.75 deep
    S = [(0, -.015), (.035, -.015), (.035, .035), (.060, .050), (.060, .092), (.02, .100), (-.06, .100)]; h = RW / 2; n = len(S)
    for (z0, y0), (z1, y1) in zip(S, S[1:]):
        m = BRASS if y0 > .04 and y1 < .095 and y0 != y1 else TRIM; nz, ny = y1 - y0, -(z1 - z0)
        quads([([(-h - z0, y0, z0), (h + z0, y0, z0), (h + z1, y1, z1), (-h - z1, y1, z1)], (0, ny, nz)), ([(-h - z0, y0, z0), (-h - z0, y0, -1.75), (-h - z1, y1, -1.75), (-h - z1, y1, z1)], (-nz, ny, 0)), ([(h + z0, y0, z0), (h + z0, y0, -1.75), (h + z1, y1, -1.75), (h + z1, y1, z1)], (nz, ny, 0))], m)
    quads([([(-h, .004, -1.75), (h, .004, -1.75), (h, .004, 0), (-h, .004, 0)], (0, -1, 0))], M('plain', '#3a2c20')); k = 6; w = RW / k
    for i in range(k): x = -h + i * w; quads([([(x + .006, -.006, -1.75), (x + w - .006, -.006, -1.75), (x + w - .006, -.006, 0), (x + .006, -.006, 0)], (0, -1, 0))], M('wood', shade('#ffffff', [1, .9, .96, .86, .98, .92][i % 6]), 'board'))
@part
def leg():                                                              # one of its feet, 2.35 high, thin at the ground, with a shoe of brass
    pipe([(.064, .17), (.118, 2.24)], WOOD, 8); pipe([(.054, 0), (.070, .18)], BRASS, 8); blk(-.16, .16, 2.24, 2.35, -.16, .16, TRIM, 'xXyzZ')
BOLT = [(-.10, 0), (.21, .47), (.03, .47), (.16, .86), (-.20, .35), (-.01, .35)]
@part
def spark():                                                            # on top of it: a bolt between rings of waves. y 0 = the roof of the radio
    b = BOLT; quads([([(x, y + .10, z) for x, y in t], (0, 0, z)) for z in (-.045, .045) for t in ([b[0], b[1], b[2], b[5]], [b[2], b[3], b[4], b[5]])] + [([(p[0], p[1] + .10, -.045), (q[0], q[1] + .10, -.045), (q[0], q[1] + .10, .045), (p[0], p[1] + .10, .045)], (q[1] - p[1], -(q[0] - p[0]), 0)) for p, q in zip(b, b[1:] + b[:1])], ACC)
    for s in (-1, 1):
        for R_, a in ((.46, 46), (.70, 42)):
            n = 4; w = .024; A = [math.radians(-a + 2 * a * i / n) for i in range(n + 1)]; c = lambda r, t, z: (s * r * cos(t), .53 + r * sin(t), z)
            for t, u in zip(A, A[1:]): quads([([c(R_ - w, t, z), c(R_ + w, t, z), c(R_ + w, u, z), c(R_ - w, u, z)], (0, 0, z)) for z in (-.022, .022)] + [([c(r, t, -.022), c(r, t, .022), c(r, u, .022), c(r, u, -.022)], (k * s * cos((t + u) / 2), k * sin((t + u) / 2), 0)) for r, k in ((R_ + w, 1),)], BRASS)
            stick((s * R_ * cos(A[1]), 0, 0), (s * R_ * cos(A[1]), .53 + R_ * sin(A[1]), 0), (1, 0, 0), .026, .026, STEEL)
    blk(-.62, .62, 0, .035, -.07, .07, STEEL, 'xXYzZ'); blk(-.09, .03, .03, .13, -.03, .03, STEEL, 'xXzZ')


# ---------------------------------------------------------------- the letters on the roof, 1 high, x 0 their left side, .16 deep. The same table: GLYPH in radiohouse.js
oval = lambda a, b, n=16: [[round(43 + a * cos(TAU * i / n), 1), round(50 + b * sin(TAU * i / n), 1)] for i in range(n)]
EYE = [[25, 53], [40, 53], [48, 62], [48, 71], [40, 80], [25, 80]]
GLYPH = {'R': [74, [[0, 0], [25, 0], [25, 33], [33, 33], [46, 0], [74, 0], [59, 38], [69, 50], [73, 66], [68, 86], [57, 96], [43, 100], [0, 100]], EYE], 'P': [73, [[0, 0], [25, 0], [25, 33], [43, 33], [58, 38], [69, 50], [73, 66], [68, 86], [57, 96], [43, 100], [0, 100]], EYE],
         'A': [88, [[0, 0], [26, 0], [31, 18], [57, 18], [62, 0], [88, 0], [59, 92], [52, 100], [36, 100], [29, 92]], [[37, 38], [51, 38], [44, 65]]], 'D': [80, [[0, 0], [40, 0], [60, 7], [75, 25], [80, 50], [75, 75], [60, 93], [40, 100], [0, 100]], [[25, 21], [38, 21], [50, 31], [55, 50], [50, 69], [38, 79], [25, 79]]],
         'I': [25, [[0, 0], [25, 0], [25, 100], [0, 100]]], 'O': [86, oval(43, 50), oval(17.5, 28)], 'E': [62, [[0, 0], [62, 0], [62, 21], [25, 21], [25, 40], [54, 40], [54, 60], [25, 60], [25, 79], [61, 79], [61, 100], [0, 100]]]}
for _c, (_w, _o, *_h) in GLYPH.items():
    def _f(o=_o, h=_h): plate([(x / 100, y / 100) for x, y in o], .16, (0, 0, .08), ACC(), r=0, holes=[[(x / 100, y / 100) for x, y in q] for q in h])
    _f.__name__ = 'l_' + _c; part(_f)
@part
def gantry():                                                           # what they stand on, 1 wide: two rails and their feet behind them. y 0 = the top of the edge of the roof, z 0 = the back of the letters
    for y in (.06, .46): blk(-.5, .5, y, y + .045, -.045, 0, STEEL, 'yYzZ')
@part
def gantryfoot(): blk(-.022, .022, 0, .54, -.085, -.045, STEEL, 'xXYz'); bar((0, .46, -.07), (0, -.20, -.62), (1, 0, 0), (0, .6, -.8), .045, .03, STEEL)


# ---------------------------------------------------------------- the mast: a quarter of each coloured length. The leg in the corner (+, +), the bracing of the side that looks to +z. y 0 = where the length begins
Y = [.46, 2.2, 4.0, 5.72, 7.36, 8.95, 10.5, 12.0, 13.45, 14.8, 16.05, 17.2, 18.25, 19.2, 20.1, 20.95]; BANDS = [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 15)]; half = lambda y: lerp(1.1, .16, y / 21)
def bar(a, b, side, out, w, d, mat):
    """a thin bar with three sides and no ends: one flat to the outside, two behind it. d 0: flat steel"""
    a, b, s, o = v3(a), v3(b), v3(side) * w / 2, v3(out); k = o * d; quads([([a - s, a + s, b + s, b - s], o), ([a - s, a + s, b + s, b - s], -o)] if not d else [([a - s, a + s, b + s, b - s], o), ([a + s, a - k, b - k, b + s], v3(side) - o), ([a - s, a - k, b - k, b - s], -v3(side) - o)], mat)
for _i, (_a, _b) in enumerate(BANDS):
    def _f(a=_a, e=_b, i=_i):
        y0 = Y[a]; p = lambda k, y: v3((k * half(y), y - y0, half(y))); t = .055 if i < 4 else .045; z = v3((0, 0, .018)); w = .105 if i < 4 else .085; A, B = p(1, Y[a]), p(1, Y[e])
        q, r = v3((w, 0, 0)), v3((0, 0, w)); quads([([A, A - q, B - q, B], (0, 0, 1)), ([A, A - r, B - r, B], (1, 0, 0)), ([A - q, A - r, B - r, B - q], (-1, 0, -1))], BAND)
        for j in range(a, e):
            u, v = Y[j], Y[j + 1]; bar(p(-1, u) - z, p(1, v) - z, (1, 0, 0), (0, 0, 1), t, 0, BAND); bar(p(1, u) - z * 2.2, p(-1, v) - z * 2.2, (1, 0, 0), (0, 0, 1), t, 0, BAND)
            if j == e - 1: bar(p(-1, v) - z, p(1, v) - z, (0, 1, 0), (0, 0, 1), t, .03, BAND)
    _f.__name__ = f'mast{_i}'; part(_f)
@part
def pad(): blk(-.25, .25, 0, .2, -.25, .25, M('concrete', '#a39a88'), 'xXzZ'); quads([([(-.25, .2, -.25), (.25, .2, -.25), (.25, .2, .25), (-.25, .2, .25)], (0, 1, 0))], M('concrete', '#b3aa96'))
@part
def insulator():                                                        # glazed, under each leg
    lathe([(.07, .2), (.12, .29), (.07, .33), (.07, .41)], (0, 0, 0), M('tile', '#6b3a22'), seg=6); blk(-.095, .095, .41, .46, -.095, .095, STEEL, 'xXYzZ')
@part
def platform():                                                         # 2.3 x 2.3, .1 thick: planks in a frame of steel, y 0 = its underside
    h = 1.15; blk(-h, h, -.02, .102, -h, -h + .05, STEEL, 'xXyYzZ'); blk(-h, h, -.02, .102, h - .05, h, STEEL, 'xXyYzZ'); blk(-h, -h + .05, -.02, .102, -h + .05, h - .05, STEEL, 'xXyY'); blk(h - .05, h, -.02, .102, -h + .05, h - .05, STEEL, 'xXyY'); n = 7; w = (h * 2 - .1) / n
    for i in range(n): x = -h + .05 + i * w; quads([([(x + .006, y, -h + .05), (x + w - .006, y, -h + .05), (x + w - .006, y, h - .05), (x + .006, y, h - .05)], (0, s, 0)) for y, s in ((.1, 1),)], M('wood', shade('#b39c7c', [1, .86, .94, .8, .97][i % 5])))
    quads([([(-h + .05, .07, -h + .05), (h - .05, .07, -h + .05), (h - .05, .07, h - .05), (-h + .05, .07, h - .05)], (0, 1, 0))], M('plain', '#1c1712')); quads([([(-h + .05, .045, -h + .05), (h - .05, .045, -h + .05), (h - .05, .045, h - .05), (-h + .05, .045, h - .05)], (0, -1, 0))], M('wood', '#94805f')); blk(-h, h, -.07, -.02, -.03, .03, STEEL, 'xXyzZ')
@part
def rail():                                                             # 2.3 long, .95 high
    for x in (-1.13, 0, 1.13): bar((x, 0, .018), (x, .94, .018), (1, 0, 0), (0, 0, 1), .045, .036, STEEL)
    for y in (.47, .92): bar((-1.13, y, .012), (1.13, y, .012), (0, 1, 0), (0, 0, 1), .045, .030, STEEL)
    bar((-1.148, .05, .016), (1.148, .05, .016), (0, 1, 0), (0, 0, 1), .09, 0, STEEL)
@part
def ladder():                                                           # 7.5 high and its two rails .9 more, z 0 its middle, held by the mast behind it
    for s in (-1, 1): blk(s * .24 - .022, s * .24 + .022, 0, 8.4, -.028, .028, STEEL, 'xXYzZ')
    for i in range(23): y = .3 + .32 * i; bar((-.22, y, 0), (.22, y, 0), (0, 1, 0), (0, 0, 1), .034, 0, BARE)
    for y in (2.2, 4.0, 5.72):
        for s in (-1, 1): bar((s * .24, y, 0), (s * .24, y, half(y) - 1.21 - .02), (1, 0, 0), (0, 1, 0), .035, .025, STEEL)
@part
def crown():                                                            # the top: a plate, the cage of the lamp, arms of the aerial. y 0 = 20.95
    blk(-.24, .24, 0, .03, -.24, .24, STEEL, 'xXyYzZ')
    for s in (-1, 1): bar((s * .19, .03, 0), (s * .19, .42, 0), (0, 0, 1), (s, 0, 0), .025, .02, DARK); bar((0, .03, s * .19), (0, .42, s * .19), (1, 0, 0), (0, 0, s), .025, .02, DARK)
    stick((-.20, .42, 0), (.20, .42, 0), (0, 0, 1), .03, .02, DARK); stick((0, .42, -.20), (0, .42, .20), (1, 0, 0), .03, .02, DARK); stick((0, .42, 0), (0, 1.5, 0), (1, 0, 0), .022, .022, BARE)
@part
def dipole():                                                           # two rods on an arm, z away from the mast
    bar((0, 0, 0), (0, 0, .55), (1, 0, 0), (0, 1, 0), .035, .03, STEEL); bar((0, -.62, .565), (0, .62, .565), (1, 0, 0), (0, 0, 1), .04, .035, BARE)
@part
def feed():                                                             # the thick cable inside the mast, 1 high
    pipe([(.035, 0), (.035, 1)], BLACK, 5)
@part
def beacon(): blk(-.05, .05, -.02, .02, -.05, .05, DARK, 'xXyYzZ'); blk(-.032, .032, .02, .11, -.032, .032, M('plastic', '#c22a18'), 'xXYzZ')
@part
def anchor():                                                           # a block for a rope, .7 x .7, all but .08 of it in the ground: cars roll over it. Its eye leans to +z
    c = .35; blk(-c, c, .1, .5, -c, c, M('concrete', '#ada28e'), 'xXYzZ'); blk(-.03, .03, .5, .56, -.05, .05, BARE, 'xXYzZ')
@part
def buckle():                                                           # a turnbuckle along y, .62 long
    blk(-.03, .03, .12, .50, -.014, .014, STEEL, 'xXyYzZ'); bar((0, 0, 0), (0, .24, 0), (1, 0, 0), (0, 0, 1), .022, .02, BARE); bar((0, .38, 0), (0, .62, 0), (1, 0, 0), (0, 0, 1), .022, .02, BARE)
@part
def egg(): lathe([(0, 0), (.065, .065), (0, .13)], (0, 0, 0), M('tile', '#6b3a22'), seg=5)      # an insulator in a rope, along y
@part
def gland(): blk(-.16, .16, -.13, .13, 0, .025, BARE, 'xXyYZ'); [lathe([(.05, .02), (.018, .16)], (x, 0, 0), M('tile', '#6b3a22'), 'z', seg=5) for x in (-.07, .07)]


# ---------------------------------------------------------------- in the house
@part
def foam():                                                             # wedges that swallow sound: .58 x .58, z 0 the wall
    n = 3; h = .29; w = 2 * h / n; d = .066
    for i in range(n):
        y = -h + i * w; a, b, c = (y, .008), (y + w / 2, d), (y + w, .008); lo, hi = M('plain', lambda p, q: shade('#ffffff', .30 + .70 * min(1, max(0, (p[2] - .008) / (d - .008)))), 'cloth'), None
        quads([([(-h, a[0], a[1]), (h, a[0], a[1]), (h, b[0], b[1]), (-h, b[0], b[1])], (0, -(d - .008), w / 2)), ([(-h, b[0], b[1]), (h, b[0], b[1]), (h, c[0], c[1]), (-h, c[0], c[1])], (0, d - .008, w / 2))], lo); quads([([(s * h, a[0], 0), (s * h, c[0], 0), (s * h, b[0], b[1])], (s, 0, 0)) for s in (-1, 1)], M('plain', '#8a8a8a', 'cloth'))
@part
def airbox():                                                           # round the sign ON AIR: .78 x .28, .13 deep, z 0 the wall
    blk(-.39, .39, -.14, .14, 0, .105, ACC, 'xXyY'); blk(-.39, .39, .115, .14, .105, .13, BRASS, 'xXyYZ'); blk(-.39, .39, -.14, -.115, .105, .13, BRASS, 'xXyYZ')
    for s in (-1, 1): blk(s * .377 - .013, s * .377 + .013, -.115, .115, .105, .13, BRASS, 'xXZ')
    quads([([(-.364, -.115, .100), (.364, -.115, .100), (.364, .115, .100), (-.364, .115, .100)], (0, 0, 1))], BLACK)
@part
def screen_low():                                                       # under the glass between studio and transmitter: 2.75 x .95 x .1, both sides
    for s in (-1, 1):
        quads([([(-1.375, .10, s * .05), (1.375, .10, s * .05), (1.375, .90, s * .05), (-1.375, .90, s * .05)], (0, 0, s))], WOOD); prof([(.07 * s, 0), (.07 * s, .09), (.05 * s, .10)][::s], TRIM, -1.375, 1.375)
        for i in range(4): x = -1.375 + 2.75 * i / 3; x = min(1.335, max(-1.335, x)); blk(x - .04, x + .04, .10, .90, min(s * .05, s * .062), max(s * .05, s * .062), TRIM, 'xXZ' if s > 0 else 'xXz')
    blk(-1.375, 1.375, .90, .955, -.085, .085, TRIM, 'xXyYzZ')
@part
def screen_top():                                                       # over it: .7 high
    blk(-1.375, 1.375, .05, .70, -.05, .05, WOOD, 'xXzZ'); blk(-1.375, 1.375, -.005, .05, -.07, .07, TRIM, 'xXyYzZ')
@part
def screen_post(): blk(-.055, .055, 0, 1, -.07, .07, TRIM, 'xXzZ')     # 1 high
@part
def mixer():                                                            # the desk, solid 1.6 x .95 x .7: whoever works at it stands at +z and looks through the glass
    h = .80; S = [(.35, .74), (.35, .80), (.16, .815), (-.14, .90), (-.14, 1.09), (-.20, 1.13), (-.35, 1.13), (-.35, .74)]      # z, y: from the front edge up over the slope to the bridge with the meters
    for s in (-1, 1): quads([([(s * h, y, z) for z, y in S], (s, 0, 0))], WOOD); blk(s * (h - .03) - .03, s * (h - .03) + .03, 0, .74, -.33, .31, WOOD, 'xXzZ'); blk(s * (h - .03) - .036, s * (h - .03) + .036, 0, .05, -.34, .32, BRASS, 'xXZ')
    prof(S[:2], TRIM, -h, h); prof(S[1:3], TRIM, -h, h); prof(S[2:4], M('sheet', '#ffffff', 'panel'), -h, h); prof(S[3:5], M('sheet', '#ffffff', 'panel'), -h, h); prof(S[4:7], WOOD, -h, h); prof(S[6:8], WOOD, -h, h); prof([(-.35, .74), (.35, .74)], M('wood', '#6a6a6a', 'wood'), -h, h)
    blk(-h + .06, h - .06, .12, .70, -.30, -.27, WOOD, 'yYzZ')           # what closes it at the back
    at_ = lambda x, k, e=0.: (x, lerp(.815, .90, k) + e * .962, lerp(.16, -.14, k) + e * .272)      # a place on the slope: k 0 its front, 1 at the bridge, e over it
    def patch(x0, x1, k0, k1, e, mat): quads([([at_(x0, k0, e), at_(x1, k0, e), at_(x1, k1, e), at_(x0, k1, e)], (0, .962, .272))], mat)
    def cap(x, k, a, b, t, mat):
        P = [at_(x - a, k - b), at_(x + a, k - b), at_(x + a, k + b), at_(x - a, k + b)]; Q = [at_(x - a * .8, k - b * .8, t), at_(x + a * .8, k - b * .8, t), at_(x + a * .8, k + b * .8, t), at_(x - a * .8, k + b * .8, t)]
        quads([(Q, (0, .962, .272)), ([P[0], P[1], Q[1], Q[0]], (0, 0, 1)), ([P[1], P[2], Q[2], Q[1]], (1, 0, 0)), ([P[3], P[0], Q[0], Q[3]], (-1, 0, 0))], mat)
    IV, RED, MUS = (lambda: M('plastic', '#e6d9b8')), (lambda: M('plastic', '#a8341f')), (lambda: M('plastic', '#c48a2c'))
    for i in range(8):
        x = -.385 + i * .11; patch(x - .004, x + .004, .07, .48, .0025, BLACK); cap(x, (.17, .33, .25, .41, .21, .36, .12, .29)[i], .020, .050, .020, (IV, IV, RED, IV, IV, MUS, IV, RED)[i])
        cap(x, .66, .019, .055, .028, BLACK); patch(x - .016, x + .016, .82, .90, .003, (RED, MUS, IV)[i % 3])
    for i in range(0, 9, 2): x = -.44 + i * .11; patch(x - .0015, x + .0015, .04, .95, .002, M('plain', '#1e1b18'))
    for s in (-1, 1):                                                    # a turntable in each end of it: the plate, its mat, the arm
        c = v3(at_(s * .625, .40)); lathe([(.150, 0), (.146, .018), (0, .0185)], tuple(c), BARE(), rot=(15.8, 0, 0), seg=12)
        lathe([(0, 0), (.118, 0)], tuple(c + v3((0, .0222, .0063))), BLACK(), rot=(15.8, 0, 0), seg=10); lathe([(0, 0), (.035, 0)], tuple(c + v3((0, .0252, .0072))), BRASS(), rot=(15.8, 0, 0), seg=6)
        cap(s * .76, .86, .022, .07, .030, IV); stick(at_(s * .76, .84, .034), at_(s * .735, .42, .030), (1, 0, 0), .010, .008, BARE); cap(s * .733, .38, .010, .035, .03, BLACK)


run('radiohouse')