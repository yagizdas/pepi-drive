"""Walls' skins, roof, porch, mast of the motel (src/art/motel/shell.js puts them up). Long things are one metre along x (or y) and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, BARE, DARK, LOW, CAP, WALL, TRIM, LINE, EDGE, WOOD, KERB, TAR, GRAVEL = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('bare', '#d9d9d4'), ('steel', '#8f8d86'), ('block', '#ffffff', 'low'), ('concrete', '#ffffff', 'cap'), ('plaster', '#ffffff', 'wall'), ('sheet', '#ffffff', 'trim'), ('sheet', '#ffffff', 'line'), ('sheet', '#ffffff', 'edge'), ('wood', '#ffffff', 'wood'), ('concrete', '#98907f'), ('plastic', '#2f2b27'), ('concrete', '#ffffff', 'gravel'))]      # made when a part asks for them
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


# ---------------------------------------------------------------- on a wall: z 0 its face, y 0 the floor
@part
def wains():                                                            # slump block under the windows, a course of cast sills on it
    prof([(.036, 0), (.036, .672)], LOW); prof([(.036, .668), (.066, .668), (.066, .722), (0, .742)], CAP)
@part
def wainsend(): quads([([(0, 0, 0), (0, 0, .036), (0, .67, .036), (0, .67, 0)], (1, 0, 0)), ([(0, .668, 0), (0, .668, .066), (0, .722, .066), (0, .742, 0)], (1, 0, 0))], CAP)      # where it stops, on its right
@part
def kick(): prof([(.085, -.32), (.085, .03), (.066, .055), (.03, .055)], KERB)      # the concrete under it
@part
def course():                                                           # a painted band under the roof, a thin line below it
    prof([(.016, 2.29), (.016, 2.315)], M('plain', '#ffffff', 'line')); prof([(0, 2.345), (.022, 2.35), (.022, 2.46)], M('plain', '#ffffff', 'band'))
def turn(z, k): return [(0, -k), (z, -k), (z, z), (-k, z), (-k, 0)]      # round a corner (x 0, z 0) on the left
@part
def corner(): prof(turn(.050, .34), LOW, 0, 1, 'y')                       # 1 high
@part
def cornercap(): blk(-.076, .37, .672, .735, -.37, .076, CAP, 'xyYZ')
@part
def cornerkick(): blk(-.095, .37, -.32, .055, -.37, .095, KERB, 'xXYZz')
@part
def pilaster(): prof([(0, -.20), (.050, -.20), (.050, .20), (0, .20)], LOW, 0, 1, 'y')      # 1 high
@part
def breeze():                                                           # ornamental breeze block in a frame, 1.16 x 1.64, y 0 its lower edge: 3 x 4 blocks of .36 with a round eye, drawn flat before the dark behind them
    g, n, m = .36, 3, 4; x0, y0 = -n * g / 2, .10; W_ = lambda: M('concrete', '#ffffff', 'line'); w = .05
    quads([([(x0, y0, .008), (-x0, y0, .008), (-x0, y0 + m * g, .008), (x0, y0 + m * g, .008)], (0, 0, 1))], M('plaster', lambda p, n_: shade('#ffffff', .24 if p[1] > .8 else .40), 'wall'))
    for a, b, c, d in ((x0 - w, x0, y0 - w, y0 + m * g + w), (-x0, -x0 + w, y0 - w, y0 + m * g + w)): blk(a, b, c, d, 0, .060, CAP, 'xXZ')
    for a, b in ((y0 - w, y0), (y0 + m * g, y0 + m * g + w)): blk(x0, -x0, a, b, 0, .060, CAP, 'yYZ')
    for i in range(n):
        for j in range(m):
            X, Y = x0 + g * (i + .5), y0 + g * (j + .5); h = g / 2; r = h * .80; z = .046
            for sx in (-1, 1):
                for sy in (-1, 1):                                       # one corner of the square, outside the circle
                    a = [(r * cos(t), r * sin(t)) for t in (PI * .125, PI * .375)]; c = (h, h); P = [(h, a[0][1]), a[0], a[1], (a[1][0], h)]
                    for p, q in zip(P, P[1:]): quads([([(X + sx * x, Y + sy * y, z) for x, y in (c, p, q)], (0, 0, 1))], W_)
            e = h * .30; quads([([(X - e, Y, z), (X, Y - e, z), (X + e, Y, z), (X, Y + e, z)], (0, 0, 1))], W_)
@part
def wastepipe():                                                        # out of the wall of a bath and down into the sand
    tube([(0, .62, 0), (0, .62, .075), (0, .55, .10), (0, -.20, .10)], .045, M('steel', '#ffffff', 'steel'), seg=5, res=1, smooth_=False); blk(-.075, .075, .545, .695, 0, .016, DARK, 'xXyYZ')
@part
def louvre():                                                           # air for a bath or a loft, .38 x .26, y 0 its middle
    blk(-.19, .19, -.13, .13, 0, .018, LINE, 'xXyYZ'); quads([([(-.155, -.095, .026), (.155, -.095, .026), (.155, .095, .026), (-.155, .095, .026)], (0, 0, 1))], M('plain', '#15120f'))
    for i in range(4): y = -.095 + .0475 * i; quads([([(-.155, y, .050), (.155, y, .050), (.155, y + .034, .030), (-.155, y + .034, .030)], (0, .5, 1))], LINE)
@part
def downpipe():                                                         # from the rain head under the edge of the roof to the sand
    blk(-.11, .11, 2.46, 2.70, 0, .17, STEEL, 'xXZY'); quads([([(-.11, 2.46, 0), (-.11, 2.46, .17), (-.045, 2.34, .10), (-.045, 2.34, .01)], (-1, -.5, 0)), ([(.11, 2.46, 0), (.11, 2.46, .17), (.045, 2.34, .10), (.045, 2.34, .01)], (1, -.5, 0)), ([(-.11, 2.46, .17), (.11, 2.46, .17), (.045, 2.34, .10), (-.045, 2.34, .10)], (0, -.5, 1))], STEEL)
    tube([(0, 2.36, .062), (0, .22, .062), (0, .06, .12), (0, -.02, .24)], .042, STEEL(), seg=5, res=1, smooth_=False)
    for y in (.95, 1.9): blk(-.062, .062, y, y + .035, 0, .112, STEEL, 'xXyYZ')


# ---------------------------------------------------------------- the roof. One plate: x stretched (2.27), 7.9 deep, y 0 = its lower side. Gravel in tar, a seam where two lengths of felt meet
@part
def plate():
    blk(-.5, .5, 0, .18, -3.95, 3.95, M('wood', '#ffffff', 'slab'), 'xXzZy'); quads([([(-.5, .185, -3.95), (.5, .185, -3.95), (.5, .185, 3.95), (-.5, .185, 3.95)], (0, 1, 0))], GRAVEL); prof([(.48, .185), (.477, .205), (.43, .205), (.425, .185)], TAR, -3.9, 3.9, 'z')
@part
def patch():                                                            # felt that was put on later, 1 x 1
    c = [(-.5, -.46), (.47, -.5), (.5, .44), (.1, .5), (-.47, .47)]; quads([([(x, .012, z) for x, z in c], (0, 1, 0))], TAR); quads([([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], .012, b[1]), (a[0], .012, a[1])], ((a[0] + b[0]), 0, (a[1] + b[1]))) for a, b in zip(c, c[1:] + c[:1])], TAR)
@part
def ventpipe():                                                         # of a bath, through the roof, with its hat
    quads([([(-.2, .008, -.2), (.2, .008, -.2), (.2, .008, .2), (-.2, .008, .2)], (0, 1, 0))], BARE); pipe([(.085, 0), (.058, .07), (.058, .42)], BARE, 6); pipe([(.115, .44), (.02, .55)], BARE, 6)
@part
def eave(): prof([(3.93, -.012), (3.975, -.012), (3.975, .185)], TRIM)      # the face of the roof over the porch and at the back, z as in `plate`
@part
def verge():                                                            # the same over the side walls, x along it, z 0 = end of the plate: a soffit, the face, a folded edge of metal on top
    prof([(-.02, -.045), (.066, -.045), (.066, -.008), (.050, 0)], LINE); prof([(.050, 0), (.050, .185)], TRIM); prof([(.050, .182), (.074, .182), (.074, .245), (-.12, .252), (-.12, .184)], EDGE)
@part
def rim(): prof([(.060, .005), (.092, .005), (.092, .04), (.075, .046)], LINE); prof([(.075, .046), (.075, .162)], TRIM); prof([(.075, .16), (.098, .16), (.098, .222), (-.085, .230), (-.085, .16)], EDGE); prof([(-.062, .17), (-.062, 0)], TRIM)      # the raised edge along front and back: z to the outside
@part
def rimend(): blk(-.006, .006, -.19, .164, -.062, .075, TRIM, 'XzZ'); blk(-.012, .012, .16, .226, -.085, .098, EDGE, 'XzZyY')      # closes it on the right, and the face of the plate below it
@part
def gutter(): prof([(0, .0), (.115, .0), (.13, .12), (.115, .12), (.102, .016), (0, .016)], BARE)
@part
def ceil():                                                             # its boards from below in the rooms, 7 long, each with a joint somewhere else
    t = [1, .93, .97, .90, .99, .94, .88, .96, .92, .98]; n = 6; quads([([(-.5, .006, -3.5), (.5, .006, -3.5), (.5, .006, 3.5), (-.5, .006, 3.5)], (0, -1, 0))], M('plain', '#3a342c'))      # what one sees between them
    for i in range(n):
        x, g = -.5 + i / n, .0045; e = (-1.4, 1.9, -.3, 1.1, -2.2, .5, -.9)[i]
        for a, b, k in ((-3.5, e - .005, i), (e + .005, 3.5, i + 3)): quads([([(x + g, 0, a), (x + 1 / n, 0, a), (x + 1 / n, 0, b), (x + g, 0, b)], (0, -1, 0))], M('wood', shade('#ffffff', t[k % 10]), 'board'))


# ---------------------------------------------------------------- the porch. A sixth of its roof: 3.467 wide, z -.95 (the wall) to .95, y 0 = its underside, .13 thick
L6 = 20.8 / 12
FACE = [([(-.05, -.062), (.040, -.062), (.040, -.022), (.026, -.016)], LINE), ([(.026, -.016), (.026, .178)], TRIM), ([(.029, .118), (.029, .138)], LINE), ([(.026, .176), (.052, .176), (.052, .222), (-.07, .232), (-.07, .13)], EDGE)]      # its edge: cream below, the colour, metal on top. z from the end of the roof to the outside
@part
def porch():
    n = 7; t = [1, .92, .97, .88, .95, .90, .98]; z0, z1 = -.95, .90; w = (z1 - z0) / n; quads([([(-L6, .008, z0), (L6, .008, z0), (L6, .008, z1), (-L6, .008, z1)], (0, -1, 0))], M('plain', '#2c2721'))
    for i in range(n):
        z = z0 + i * w; j = (-.9, .4, -.2, 1.0, -.6, .7, .1)[i]
        for a, b, k in ((-L6, j - .004, i), (j + .004, L6, i + 2)): quads([([(a, 0, z + .008), (b, 0, z + .008), (b, 0, z + w), (a, 0, z + w)], (0, -1, 0))], M('wood', shade('#ffffff', t[k % 7]), 'board'))
    for i in range(3): x = -L6 + (i + .5) * L6 * 2 / 3; blk(x - .024, x + .024, -.072, 0, -.95, .69, WOOD, 'xXy')      # joists
    blk(-L6, L6, -.088, 0, .685, .775, WOOD, 'yzZ')                     # the beam the posts carry
    quads([([(-L6, .135, -.95), (L6, .135, -.95), (L6, .135, .90), (-L6, .135, .90)], (0, 1, 0))], GRAVEL); prof([(-.03, .135), (-.026, .150), (.026, .150), (.03, .135)][::-1], TAR, -.95, .88, 'z', (L6 - .035, 0, 0))
    for s, m in FACE: prof(s, m, -L6, L6, at_=(0, 0, .95))
@part
def porchend():                                                         # its right end, from the wall to the front: x 0 = the end of the roof
    for s, m in FACE: prof([(-z, y) for z, y in s[::-1]], m, -.95, .976, 'z')
@part
def post():                                                             # solid .11 x 2.54 x .11, y 0 = the slab: a slender tube, a foot, a collar, two curved brackets under the beam
    c = .034; blk(-c, c, .012, 2.452, -c, c, LINE, 'xXzZ'); blk(-.072, .072, 0, .014, -.072, .072, STEEL, 'xXYzZ'); blk(-.046, .046, .014, .16, -.046, .046, TRIM, 'xXYzZ'); blk(-.050, .050, 1.90, 1.945, -.050, .050, TRIM, 'xXyYzZ')
    R_ = .36; n = 3; w = .022; h = .026; A = [(c + R_ - R_ * cos(PI / 2 * i / n), 2.09 + R_ * sin(PI / 2 * i / n)) for i in range(n + 1)]; B = [(x + h * cos(PI / 2 * i / n), y - h * sin(PI / 2 * i / n)) for i, (x, y) in enumerate(A)]
    for s in (-1, 1):
        for i in range(n):
            p, q, r, k = [(s * x, y) for x, y in (A[i], A[i + 1], B[i + 1], B[i])]; u = (s * (B[i][0] - A[i][0]), B[i][1] - A[i][1] - .004, 0)
            quads([([(*e, z * w / 2) for e in (p, q, r, k)], (0, 0, z)) for z in (-1, 1)] + [([(*k, -w / 2), (*r, -w / 2), (*r, w / 2), (*k, w / 2)], u)], LINE)
@part
def walk():                                                             # a sixth of the slab before the doors: 3.433 wide, z -.9 to .9, top .12. Two fields, a joint after each, its front edge worn round and broken
    L = 20.6 / 12; E = [(0, .012, .020), (.34, .020, .030), (.62, .055, .046), (.80, .016, .022), (1, .014, .022)]; quads([([(-L, .108, -.9), (L, .108, -.9), (L, .108, .86), (-L, .108, .86)], (0, 1, 0))], M('plain', '#191510'))
    for f, tone, flip in ((0, 1.0, False), (1, .90, True)):
        a = -L + f * L + .007; b = a + L - .014; m = M('concrete', shade('#ffffff', tone), 'slab'); e = [((a + (b - a) * (1 - u if flip else u)), d, h) for u, d, h in E]
        if flip: e = e[::-1]
        quads([([(a, .12, -.9), (b, .12, -.9)] + [(x, .12, .9 - d) for x, d, h in e[::-1]], (0, 1, 0))], m)
        for (x, d, h), (X, D, H_) in zip(e, e[1:]): quads([([(x, .12, .9 - d), (X, .12, .9 - D), (X, .12 - H_, .9), (x, .12 - h, .9)], (0, 1, 1)), ([(x, .12 - h, .9), (X, .12 - H_, .9), (X, -.3, .9), (x, -.3, .9)], (0, 0, 1))], M('concrete', shade('#ffffff', tone * .86), 'slab'))
@part
def walkend(): quads([([(0, -.3, -.9), (0, -.3, .9), (0, .095, .9), (0, .12, .86), (0, .12, -.9)], (1, 0, 0))], M('concrete', '#dcdcdc', 'slab'))      # on its right
@part
def step(): prof([(.36, -.3), (.36, .030), (.335, .052), (.01, .052)], M('concrete', '#ffffff', 'slab'), -.5, .5); quads([([(s * .5, y, z) for z, y in ((.36, -.3), (.36, .030), (.335, .052), (.01, .052), (.01, -.3))], (s, 0, 0)) for s in (-1, 1)], M('concrete', '#dddddd', 'slab'))      # a lower one before it, z 0 = its edge, y 0 = the ground


# ---------------------------------------------------------------- the mast: two square tubes with coloured plates between them. Solid .28 x .28 x 5.2; x along the board on it
@part
def mast():
    c = .032
    for s in (-1, 1): x = s * .088; blk(x - c, x + c, .124, 5.06, -c, c, M('steel', '#ffffff', 'line'), 'xXzZ'); both([(s * .12, .124, 0), (s * .21, .124, 0), (s * .12, .40, 0)], (0, 0, 1), STEEL)
    blk(-.23, .23, .10, .124, -.20, .20, STEEL, 'xXYzZ'); bolts(.165, .124, BARE); blk(-.15, .15, 5.06, 5.10, -.07, .07, STEEL, 'xXyzZ')
    blk(-1.35, 1.35, 5.10, 5.20, -.035, .035, STEEL, 'xXyzZ')
    for s in (-1, 1): stick((s * .11, 4.86, 0), (s * .62, 5.115, 0), (0, 0, 1), .05, .04, STEEL)
    for i, y in enumerate((.75, 1.55, 2.35, 3.15, 3.95)): blk(-.056, .056, y, y + .46, -.020, .020, M('sheet', '#ffffff', ('trim', 'two', 'three')[i % 3]), 'yYzZ')


# ---------------------------------------------------------------- in the rooms, on a wall
@part
def skirt(): prof([(.024, .018), (.024, .115), (.010, .130)], M('wood', '#ffffff', 'skirt'))
@part
def dado(): prof([(.032, 0), (.032, .046), (.008, .060)], M('wood', '#ffffff', 'skirt'))
@part
def cove(): prof([(.008, 2.612), (.060, 2.693)], M('wood', '#ffffff', 'cove'))
@part
def cap(): prof([(.024, 0), (.024, .070), (0, .078)], M('tile', '#ffffff', 'cap'))
@part
def flap(): quads([([(-.5, 0, .014), (.5, 0, .014), (.44, -.10, .050), (-.5, -.13, .060)], (0, .3, 1)), ([(-.5, -.13, .060), (.44, -.10, .050), (.36, -.13, .088), (-.42, -.17, .105)], (0, 1, .6)), ([(-.5, 0, .010), (.5, 0, .010), (.44, -.10, .046), (-.5, -.13, .056)], (0, -.3, -1))], M('plain', '#ffffff', 'back'))      # a length of wallpaper that hangs off the wall, 1 wide
@part
def sill(): prof([(.13, .012), (.125, .030), (-.125, .030), (-.13, .012)], M('bare', '#b59a62'))      # a strip of brass in a doorway, on the floor


run('motelshell')
