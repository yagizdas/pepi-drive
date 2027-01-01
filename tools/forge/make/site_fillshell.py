"""Canopy, walls' trims, roof edges and mast of a filling station (src/art/filling/shell.js puts them up). Long things are one metre along x and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, BARE, DARK, BAND, TRIM, EDGE, WALL, LOW, RAIL, KERB, YELLOW, CREAM = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('bare', '#d9d9d4'), ('steel', '#8f8d86'), ('sheet', '#ffffff', 'band'), ('sheet', '#ffffff', 'trim'), ('sheet', '#ffffff', 'edge'), ('plaster', '#ffffff', 'wall'), ('plaster', '#ffffff', 'low'), ('wood', '#ffffff', 'rail'), ('concrete', '#98907f'), ('concrete', '#b98a24'), ('steel', '#ffffff', 'trim'))]      # made when a part asks for them
POST = lambda: M('steel', '#ffffff', 'band')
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
def gussets(r, R, y, h, mat, dirs=((1, 0), (-1, 0), (0, 1), (0, -1))):
    for a, c in dirs: both([(a * r, y, c * r), (a * R, y, c * R), (a * r, y + h, c * r)], (c, 0, -a), mat)
def block_(w, y0, y1, h, c, top, side=KERB):
    """concrete something stands in: w wide, painted from y1 up, its upper edges broken by c"""
    a, b = w / 2, w / 2 - c; q = lambda r, y: [(r, y, r), (-r, y, r), (-r, y, -r), (r, y, -r)]; E = [(0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0)]; r4 = range(4); nx = lambda i: (i + 1) % 4
    L, V, U, T = q(a, y0), q(a, y1), q(a, h - c), q(b, h); quads([([L[i], L[nx(i)], V[nx(i)], V[i]], E[i]) for i in r4], side); quads([([V[i], V[nx(i)], U[nx(i)], U[i]], E[i]) for i in r4] + [([U[i], U[nx(i)], T[nx(i)], T[i]], (E[i][0], 1, E[i][2])) for i in r4], top); quads([(T, (0, 1, 0))], side)


# ---------------------------------------------------------------- the edge of the roof over the pumps. 0 = the plane of its painted field, y 0 = lower edge of its solid
STRIPES = [(.005, .06, BAND), (.06, .15, TRIM), (.15, .18, BAND), (.18, .205, TRIM), (.205, .43, BAND)]
def fascia_(field):
    prof([(-.125, .085), (-.125, -.055), (.022, -.055), (.022, -.008), (0, .005)], TRIM)
    for a, b, m in field: prof([(0, a), (0, b)], m)
    prof([(0, .43), (.026, .44), (.026, .495), (-.185, .508), (-.185, .22)], TRIM)
@part
def fascia(): fascia_(STRIPES)
@part
def fasciaplain(): fascia_([(.005, .43, BAND)])                          # where the name is painted
R = .16
def turned(strips, n=3):
    """profile [(a, y), (a, y), material] round a quarter of a circle, x and z both forward; 0 is its middle"""
    for (a0, y0), (a1, y1), mat in strips:
        P, N, I = [], [], []; k = unit(v3((y1 - y0, a0 - a1)))
        for i in range(n + 1): t = PI / 2 * i / n; P += [((R + a) * cos(t), y, (R + a) * sin(t)) for a, y in ((a0, y0), (a1, y1))]; N += [(k[0] * cos(t), k[1], k[0] * sin(t))] * 2
        for i in range(n): o = i * 2; I += [o, o + 1, o + 3, o, o + 3, o + 2]
        K._raw(P, N, I, mat())
@part
def fasciacorner(): turned([((-.125, -.055), (.022, -.055), TRIM), ((.022, -.055), (.022, -.008), TRIM), ((.022, -.008), (0, .005), TRIM)] + [((0, a), (0, b), m) for a, b, m in STRIPES] + [((0, .43), (.026, .44), TRIM), ((.026, .44), (.026, .495), TRIM), ((.026, .495), (-R, .508), TRIM)])


# ---------------------------------------------------------------- one plate of that roof: x stretched, z as it is (5.2), y 0 = its lower side
def ribbed(n, deep, z0, z1, y, mat):
    p = 1 / n; pr = [(-.5, 0)]
    for i in range(n): x = -.5 + i * p; pr += [(x + p * .30, 0), (x + p * .38, deep), (x + p * .62, deep), (x + p * .70, 0)]
    pr.append((.5, 0)); quads([([(x0, y + h0, z0), (x1, y + h1, z0), (x1, y + h1, z1), (x0, y + h0, z1)], (-(h1 - h0), x1 - x0, 0)) for (x0, h0), (x1, h1) in zip(pr, pr[1:])], mat)
@part
def deck():
    n, g = 6, .012; Q = []; D = lambda p, n_: shade('#ffffff', .45 if p[1] > .01 else 1)
    for i in range(n): x = -.5 + i / n; m = x + 1 / n; Q += [([(x + g, 0, -2.6), (m - g, 0, -2.6), (m - g, 0, 2.6), (x + g, 0, 2.6)], (0, -1, 0)), ([(x, .022, -2.6), (x + g, 0, -2.6), (x + g, 0, 2.6), (x, .022, 2.6)], (-.5, -1, 0)), ([(m - g, 0, -2.6), (m, .022, -2.6), (m, .022, 2.6), (m - g, 0, 2.6)], (.5, -1, 0))]
    quads(Q, M('sheet', D, 'ceil')); blk(-.5, .5, 0, .17, -2.6, 2.6, DARK, 'xXzZ'); ribbed(5, .035, -2.5, 2.5, .165, M('bare', lambda p, n_: shade('#ffffff', .95 if p[1] > .18 else .7), 'roof'))
    for s in (-1, 1): quads([([(-.5, .27, s * 2.52), (.5, .27, s * 2.52), (.5, .202, s * 2.34), (-.5, .202, s * 2.34)], (0, 1, -s * .35))], BARE)      # where the sheet ends at the edge: a strip that throws the water back
@part
def beam():                                                             # along z over a post, hangs under a plate: y 0 = that, deepest over the post
    P = [(-2.46, -.10), (-.22, -.29), (.22, -.29), (2.46, -.10)]; w, t = .075, .016
    both([(0, 0, P[0][0])] + [(0, y, z) for z, y in P] + [(0, 0, P[3][0])], (1, 0, 0), STEEL)
    for (z0, y0), (z1, y1) in zip(P, P[1:]):
        quads([([(-w, y0 - t, z0), (w, y0 - t, z0), (w, y1 - t, z1), (-w, y1 - t, z1)], (0, -1, 0))] + [([(s * w, y0 - t, z0), (s * w, y0, z0), (s * w, y1, z1), (s * w, y1 - t, z1)], (s, 0, 0)) for s in (-1, 1)], STEEL)
    for s in (-1, 1): quads([([(-w, -.116, s * 2.46), (w, -.116, s * 2.46), (w, 0, s * 2.46), (-w, 0, s * 2.46)], (0, 0, s))], STEEL)
    for z in (-.2, .2):
        for s in (-1, 1): both([(s * .004, -.285, z), (s * .07, -.285, z), (s * .07, 0, z), (s * .004, 0, z)], (0, 0, 1), STEEL)


# ---------------------------------------------------------------- posts
@part
def post():                                                             # solid .24 x .24, 0 to 4.1; its foot is .3 high, the beam over it starts at 3.794
    blk(-.09, .09, -.3, .30, -.09, .09, DARK, 'xXzZ'); blk(-.17, .17, .30, .322, -.17, .17, STEEL); bolts(.135, .322); gussets(.10, .165, .322, .20, POST)
    pipe([(.108, .322), (.108, 1.24)], POST); pipe([(.108, 1.235), (.124, 1.26), (.104, 1.30)], STEEL); pipe([(.104, 1.30), (.104, 3.77)], CREAM); blk(-.16, .16, 3.768, 3.794, -.18, .18, STEEL, 'xXyYzZ')
    for s in (-1, 1): stick((s * .09, 3.34, 0), (s * .70, 4.07, 0), (0, 0, 1), .06, .05, CREAM); blk(s * .70 - .09, s * .70 + .09, 4.075, 4.10, -.06, .06, STEEL, 'xXyzZ')
@part
def drain():                                                            # the water of the roof, down the corner of one of them
    tube([(-.125, 4.10, -.125), (-.125, .44, -.125), (-.17, .36, -.17), (-.25, .34, -.25)], .032, STEEL(), seg=6, res=1, smooth_=False)
    for y in (.95, 2.3, 3.5): stick((-.05, y, -.05), (-.165, y, -.165), (0, 1, 0), .035, .085, STEEL)
@part
def foot(): block_(.7, -.3, .17, .30, .045, YELLOW)
@part
def mast():                                                             # solid .28 x .28, 0 to 6; the board on it is 2 m long in z
    blk(-.21, .21, .10, .124, -.21, .21, STEEL, 'xXYzZ'); bolts(.168, .124); gussets(.12, .20, .124, .26, POST)
    pipe([(.128, .124), (.128, 1.5)], POST); pipe([(.128, 1.5), (.142, 1.53), (.112, 1.60)], STEEL); pipe([(.112, 1.60), (.112, 5.86)], STEEL)
    prof([(.06, 0), (.06, .014), (.008, .014), (.008, .086), (.06, .086), (.06, .10), (-.06, .10), (-.06, .086), (-.008, .086), (-.008, .014), (-.06, .014), (-.06, 0)], STEEL, -.86, .86, 'z', (0, 5.895, 0), True); blk(-.15, .15, 5.86, 5.893, -.18, .18, STEEL)
    for s in (-1, 1):
        stick((0, 5.05, s * .10), (0, 5.90, s * .74), (1, 0, 0), .07, .05, STEEL); quads([([(x, y, s * .86) for x, y in ((-.06, 5.895), (.06, 5.895), (.06, 5.995), (-.06, 5.995))], (0, 0, s))], STEEL); blk(-.13, .13, 5.995, 6.012, s * .6 - .07, s * .6 + .07, STEEL, 'xXyYzZ')
    blk(.108, .128, .62, .86, -.055, .055, STEEL, 'XyYzZ')      # a clamp, and the lid where its cable comes out
@part
def pad(): block_(.95, -.4, .05, .10, .03, KERB)


# ---------------------------------------------------------------- the island of the pumps: 5.4 x 1.15, round at both ends, top at .16
@part
def island():
    r, L, n = .575, 2.125, 6; line = [(-L + (2 * L) * i / 9, r) for i in range(10)] + [(L + r * sin(PI * i / n), r * cos(PI * i / n)) for i in range(1, n)] + [(L - (2 * L) * i / 9, -r) for i in range(10)] + [(-L - r * sin(PI * i / n), -r * cos(PI * i / n)) for i in range(1, n)]
    m = len(line); inn = lambda p, d: (p[0] - d * (max(-1, min(1, (p[0] - clamp(p[0], -L, L)) / r))), p[1] * (r - d) / r); Y, D = M('concrete', '#b78a26'), M('concrete', '#39352f')
    for i in range(m):
        a, b = line[i], line[(i + 1) % m]; a1, b1, a2, b2 = inn(a, .03), inn(b, .03), inn(a, .15), inn(b, .15); o = ((a[0] + b[0]) / 2 - clamp((a[0] + b[0]) / 2, -L, L), (a[1] + b[1]) / 2)
        quads([([(a[0], -.12, a[1]), (b[0], -.12, b[1]), (b[0], .125, b[1]), (a[0], .125, a[1])], (o[0], 0, o[1])), ([(a[0], .125, a[1]), (b[0], .125, b[1]), (b1[0], .158, b1[1]), (a1[0], .158, a1[1])], (o[0], .55, o[1])), ([(a1[0], .158, a1[1]), (b1[0], .158, b1[1]), (b2[0], .160, b2[1]), (a2[0], .160, a2[1])], (0, 1, 0))], Y if i % 2 else D)
    c = [inn(p, .15) for p in line]; quads([([(c[i][0], .160, c[i][1]), (c[i + 1][0], .160, c[i + 1][1]), (c[i + 1][0], .160, -c[i + 1][1]), (c[i][0], .160, -c[i][1])], (0, 1, 0)) for i in range(9)], KERB)
    for s in (-1, 1): quads([([(s * (L + (r - .15) * sin(PI * i / n)), .160, (r - .15) * cos(PI * i / n)) for i in range(n + 1)], (0, 1, 0))], KERB)


# ---------------------------------------------------------------- on a wall: z 0 its face, y 0 the floor
@part
def kick(): prof([(.078, -.32), (.078, .03), (.058, .055), (0, .055)], KERB, ends=(-1, 1))
@part
def low(): prof([(.016, .05), (.016, .60)], LOW)                         # the painted foot
@part
def rail(): prof([(0, .60), (.034, .60), (.034, .645), (0, .66)], RAIL)
@part
def quoin(): prof([(.0, -.185), (.026, -.185), (.026, .026), (-.16, .026), (-.16, 0)], WALL, 0, 1, 'y')      # round a corner (x 0, z 0) on the left, 1 high
@part
def quoinlow(): prof([(.0, -.19), (.042, -.19), (.042, .042), (-.165, .042), (-.165, 0)], LOW, 0, 1, 'y')
@part
def quoinkick(): blk(-.21, .085, -.32, .05, -.185, .085, KERB, 'xXYzZ')
@part
def quoinrail(): blk(-.20, .058, .60, .662, -.188, .058, RAIL, 'xXyYzZ')
@part
def step():                                                             # in front of a door: a ramp of concrete, 1 wide
    c = [(.07, -.012), (.12, -.012), (.46, -.045), (.48, -.07), (.48, -.3)]; quads([([(-.5, y0, z0), (.5, y0, z0), (.5, y1, z1), (-.5, y1, z1)], (0, z1 - z0, y0 - y1)) for (z0, y0), (z1, y1) in zip(c, c[1:])] + [([(s * .5, y, z) for z, y in c + [(.07, -.3)]], (s, 0, 0)) for s in (-1, 1)], KERB)
@part
def downpipe():                                                         # from the gutter (z .31, y 2.95) to the sand
    tube([(0, 2.97, .31), (0, 2.80, .31), (0, 2.58, .085), (0, .22, .085), (0, .10, .17)], .038, STEEL(), seg=6, res=1, smooth_=False)
    for y in (.75, 2.3): blk(-.055, .055, y, y + .035, 0, .13, STEEL, 'xXyYZ')


# ---------------------------------------------------------------- the board over the front. 0 = its painted field, y 0 = lower edge of its solid. Its soffit reaches back to the wall, its cover over the edge of the roof
SIGN = [(.042, .09, BAND), (.09, .18, TRIM), (.18, .21, BAND), (.21, .235, TRIM), (.235, .585, BAND)]
def board_(field):
    prof([(-.40, -.03), (.022, -.03), (.022, .032), (0, .042)], TRIM)
    for a, b, m in field: prof([(0, a), (0, b)], m)
    prof([(0, .585), (.028, .595), (.028, .655), (-.30, .605), (-.30, .33)], TRIM)
@part
def sign(): board_(SIGN)
@part
def signplain(): board_([(.042, .585, BAND)])
@part
def cheek(): blk(-.075, .075, -.04, .675, -.41, .04, TRIM)
@part
def seam(): prof([(0, -.03), (.014, -.022), (.014, .022), (0, .03)], BAND, .042, .585, 'y')
@part
def seamstripe():                                                       # the same for a board with stripes
    for a, b, m in SIGN: prof([(0, -.03), (.014, -.022), (.014, .022), (0, .03)], m, a, b, 'y')


# ---------------------------------------------------------------- the roof of the shop. One plate: x stretched, 6.7 deep, y 0 = its lower side
@part
def plate(): blk(-.5, .5, 0, .18, -3.35, 3.35, M('wood', '#ffffff', 'slab'), 'xXyzZ'); ribbed(4, .03, -3.3, 3.3, .183, M('bare', lambda p, n_: shade('#ffffff', .95 if p[1] > .2 else .7), 'roof'))
@part
def verge():                                                            # its edge over a wall: x along it, z 0 = end of the plate
    prof([(0, -.07), (.05, -.07), (.062, -.05), (.062, .19)], EDGE); prof([(.062, .185), (.085, .185), (.085, .24), (-.10, .255), (-.10, .18)], TRIM)
@part
def rim(): prof([(.062, 0), (.062, .16)], EDGE); prof([(.062, .155), (.085, .155), (.085, .215), (-.085, .225), (-.085, .155), (-.062, .155)], TRIM); prof([(-.062, .16), (-.062, 0)], EDGE)
RIMEND = [(-.088, -.08), (-.088, .224), (.088, .224), (1.0, .074), (1.0, -.08)]
@part
def rimend():                                                           # its end: comes down along the edge at the side
    c = RIMEND; quads([([(x, y, z) for z, y in c], (s, 0, 0)) for x, s in ((-.06, -1), (.052, 1))], EDGE); prof(c[1::-1], EDGE, -.06, .052)
@part
def rimendcap(): c = RIMEND; prof([(-.10, .205), (-.10, .235), (.092, .235), (1.0, .085), (1.0, .055), (.088, .205)], TRIM, -.075, .07, ends=(-1, 1))
@part
def rimbare(): blk(-.5, .5, 0, .20, -.06, .06, EDGE)                      # under the cover of the board
@part
def gutter(): prof([(0, .0), (.115, .0), (.13, .12), (.115, .12), (.102, .016), (0, .016)], BARE); prof([(0, .12), (0, .016)], BARE)
@part
def gutterend(): quads([([(0, .0, 0), (0, .0, .115), (0, .12, .13), (0, .12, 0)], (1, 0, 0))], BARE)
@part
def ceil():                                                             # under it, in the rooms: boards of pressed fibre and the laths that hold them. 5.8 deep, seen from below
    tone = [1, .96, .90, .99, .93, .97, .88, 1, .95, .78]
    for i in range(10): x, z = -.5 + (i % 2) * .5, -2.9 + (i // 2) * 1.16; quads([([(x, 0, z), (x + .5, 0, z), (x + .5, 0, z + 1.16), (x, 0, z + 1.16)], (0, -1, 0))], M('plain', shade('#ffffff', tone[i]), 'board'))
    L = lambda: M('wood', '#ffffff', 'lath')
    for x in (0, .5): quads([([(x - .012, -.018, -2.9), (x + .012, -.018, -2.9), (x + .012, -.018, 2.9), (x - .012, -.018, 2.9)], (0, -1, 0))], L())
    for i in range(1, 5): z = -2.9 + i * 1.16; quads([([(-.5, -.011, z - .024), (.5, -.011, z - .024), (.5, -.011, z + .024), (-.5, -.011, z + .024)], (0, -1, 0))], L())


# ---------------------------------------------------------------- in the rooms, on a wall
@part
def skirt(): prof([(.024, .024), (.024, .105), (.012, .118)], M('wood', '#ffffff', 'skirt'))
@part
def tiles(): prof([(.012, 0), (.012, 1)], M('tile', '#ffffff', 'tile'))       # stretched
@part
def cap(): prof([(.0, 0), (.026, 0), (.026, .032), (0, .042)], M('tile', '#ffffff', 'cap'))
@part
def paint(): prof([(.010, .024), (.010, 1.0), (0, 1.0)], M('plaster', '#ffffff', 'low'))


run('fillshell')
