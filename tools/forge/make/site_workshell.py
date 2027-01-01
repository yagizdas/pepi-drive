"""Walls' skins, roof, trusses, loft, lift, mast of the garage (src/art/workshop/shell.js puts them up). Long things are one metre along x (or y) and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, IRON, BARE, DARK, BAND, TRIM, BRICK, LOW, LINE, KERB, TIN, YELLOW, BLACK, WOOD = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('steel', '#ffffff', 'iron'), ('bare', '#d9d9d4'), ('steel', '#8f8d86'), ('sheet', '#ffffff', 'band'), ('sheet', '#ffffff', 'trim'), ('brick', '#ffffff', 'brick'), ('plaster', '#ffffff', 'low'), ('plaster', '#ffffff', 'line'), ('concrete', '#98907f'), ('sheet', '#ffffff', 'tin'), ('steel', '#ffffff', 'lift'), ('steel', '#26241f'), ('wood', '#ffffff', 'wood'))]      # made when a part asks for them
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
def cut(poly, a, b, c):
    """what of a flat polygon is where a x + b y <= c"""
    o = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        f, g_ = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if f <= 0: o.append(p)
        if f * g_ < 0: t = f / (f - g_); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return o
def stripes(w, y0, y1, put, n, one, two, step=.12, k=.7):
    """slanting stripes on a field w wide. put(x, y) -> the point, n its normal"""
    i = int(y0 // step)
    while i * step < y1 + k * w:
        p = cut(cut([(0, y0), (w, y0), (w, y1), (0, y1)], -k, 1, i * step + step - k * w), k, -1, -(i * step) + k * w)
        if len(p) > 2: quads([([put(*q) for q in p], n)], one if i % 2 else two)
        i += 1


# ---------------------------------------------------------------- on a wall: z 0 its face, y 0 the floor
@part
def low():                                                              # the painted foot and the line over it
    prof([(.016, .05), (.016, 1.13)], LOW); prof([(.016, 1.13), (.016, 1.185), (0, 1.19)], LINE)
@part
def kick(): prof([(.078, -.32), (.078, .03), (.058, .055), (0, .055)], KERB)      # the concrete under it
@part
def brick(): blk(-.5, .5, 0, 1, 0, .03, BRICK, 'xXZ')                     # 1 x 1, stretched
@part
def ledge(): prof([(0, -.02), (.065, -.02), (.065, .045), (0, .08)], KERB)
def corr(n, deep=.036, base=.014):
    p = 1 / n; c = [(-.5, base)]
    for i in range(n): x = -.5 + i * p; c += [(x + p * .24, base), (x + p * .36, base + deep), (x + p * .64, base + deep), (x + p * .76, base)]
    c.append((.5, base)); return [([(x0, 0, z0), (x1, 0, z1), (x1, 1, z1), (x0, 1, z0)], (-(z1 - z0), 0, x1 - x0)) for (x0, z0), (x1, z1) in zip(c, c[1:])]
SHEET = lambda: M('sheet', lambda p, n: shade('#ffffff', (1 - .34 * p[1] ** 2) * (1 if p[2] > .04 else .80)), 'tin')
@part
def tin3(): quads(corr(3), SHEET())                                       # 1 x 1, stretched: darker above, under the eaves, and in its grooves
@part
def tin4(): quads(corr(4), SHEET())
@part
def frontcorner(): prof([(0, -.34), (.055, -.34), (.055, .055), (-.24, .055), (-.24, 0)], BRICK, 0, 1, 'y')      # a pillar round a corner (x 0, z 0) on the left, 1 high
@part
def frontfoot(): blk(-.085, .38, -.32, .21, -.27, .085, KERB, 'xXYzZ'); prof([(.085, .21), (.055, .235)], KERB, -.055, .38)
@part
def backcorner(): prof([(.03, 0), (.03, .03), (-.21, .03)], BRICK, 0, 1, 'y')
@part
def flashing(): prof([(0, -.10), (.056, -.10), (.056, .056), (-.32, .056), (-.32, 0)], TIN, 0, 1, 'y')
@part
def ledgecorner(): blk(-.065, .0, -.02, .05, -.22, .065, KERB, 'xXyYzZ')
@part
def pier(): prof([(0, -.17), (.055, -.17), (.055, .17), (0, .17)], BRICK, 0, 1, 'y')      # beside the big opening
@part
def pierfoot(): blk(-.20, .20, -.32, .21, 0, .085, KERB, 'xXYZ')
@part
def piercap(): blk(-.20, .20, 0, .10, 0, .105, KERB, 'xXyYZ')
@part
def lintel(): prof([(0, 0), (.10, 0), (.10, .02), (.03, .02), (.03, .27), (.10, .27), (.10, .29), (0, .29)], IRON)
@part
def lintelend(): blk(-.008, .008, 0, .29, 0, .10, IRON, 'xXyYZ')
@part
def splice():                                                           # where two lengths of it are bolted together
    blk(-.15, .15, .04, .25, .03, .046, IRON, 'xXyYZ')
    for x in (-.10, .10):
        for y in (.085, .205): blk(x - .014, x + .014, y - .014, y + .014, .046, .064, IRON, 'xXyYZ')
@part
def ramp(): prof([(.56, -.30), (.56, -.095), (.52, -.072), (.12, -.012), (.06, -.012), (.06, -.30)], KERB, ends=(-1, 1))      # where one drives in
@part
def downpipe():
    tube([(0, 4.27, .31), (0, 4.10, .31), (0, 3.88, .115), (0, .24, .115), (0, .12, .22)], .042, STEEL(), seg=6, res=1, smooth_=False)
    for y in (.8, 2.2, 3.5): blk(-.06, .06, y, y + .035, 0, .165, STEEL, 'xXyYZ')


# ---------------------------------------------------------------- the long board. 0 = its painted field, y 0 = lower edge of its solid (.7 high). Soffit back to the wall, cover over the edge of the roof
@part
def signedge(): prof([(-.34, -.03), (.03, -.03), (.03, .035), (0, .045)], TRIM); prof([(0, .655), (.034, .665), (.034, .725), (-.30, .70), (-.30, .34)], TRIM)
@part
def signfield(): prof([(0, .045), (0, .655)], BAND)
@part
def signribs():                                                         # four ribs along it
    c = [(0, .045)]; p = .61 / 4
    for i in range(4): y = .045 + i * p; c += [(0, y + p * .18), (.022, y + p * .32), (.022, y + p * .74), (0, y + p * .88)]
    prof(c + [(0, .655)], M('sheet', lambda p, n: shade('#ffffff', 1 if p[2] > .01 else .72), 'band'))
@part
def signpost(): prof([(0, -.032), (.030, -.026), (.030, .026), (0, .032)], TRIM, .035, .665, 'y')
@part
def cheek(): blk(-.03, .03, -.045, .74, -.345, .045, TRIM)


# ---------------------------------------------------------------- the roof. One plate: x stretched (2.4), 9.5 deep, y 0 = its lower side
@part
def plate():
    blk(-.5, .5, 0, .18, -4.75, 4.75, M('wood', '#ffffff', 'slab'), 'xXzZy'); n = 6; c = [(-.5, 0)]
    for i in range(n): x = -.5 + i / n; c += [(x + .30 / n, 0), (x + .40 / n, .032), (x + .60 / n, .032), (x + .70 / n, 0)]
    c.append((.5, 0)); quads([([(x0, .183 + h0, -4.72), (x1, .183 + h1, -4.72), (x1, .183 + h1, 4.72), (x0, .183 + h0, 4.72)], (-(h1 - h0), x1 - x0, 0)) for (x0, h0), (x1, h1) in zip(c, c[1:])], M('bare', lambda p, n_: shade('#ffffff', .95 if p[1] > .2 else .68), 'roof'))
@part
def ceil():                                                             # its boards from below, 8.64 long, each with a joint somewhere else
    t = [1, .84, .93, .78, .97, .88, .80, .95, .90, .99, .82, .94]; quads([([(-.5, .006, -4.33), (.5, .006, -4.33), (.5, .006, 4.33), (-.5, .006, 4.33)], (0, -1, 0))], M('plain', '#15110d'))      # what one sees between them
    for i in range(7):
        x, g = -.5 + i / 7, .006; e = (-1.4, 2.1, -.3, 1.2, -2.4, .6, -1.0)[i]
        for a, b, k in ((-4.32, e - .006, i), (e + .006, 4.32, i + 5)): quads([([(x + g, 0, a), (x + 1 / 7, 0, a), (x + 1 / 7, 0, b), (x + g, 0, b)], (0, -1, 0))], M('wood', shade('#ffffff', t[k]), 'board'))
@part
def purlins():                                                          # across under it. Not where lamps hang (z 2.5, -2.9)
    for z in (3.85, 2.05, .55, -1.0, -2.35, -3.9): prof([(.035, -.075), (.035, 0)], WOOD, at_=(0, 0, z)); prof([(-.035, 0), (-.035, -.075), (.035, -.075)], WOOD, at_=(0, 0, z))
@part
def truss():                                                            # along z, y 0 = the boards it carries
    blk(-.045, .045, -.14, -.078, -4.34, 4.34, IRON, 'xXy'); blk(-.045, .045, -.48, -.425, -3.35, 3.35, IRON, 'xXyY')
    for s in (-1, 1): stick((0, -.452, s * 3.34), (0, -.115, s * 4.33), (1, 0, 0), .09, .05, IRON)
    N = [-3.35 + 6.7 * i / 12 for i in range(13)]
    for i, (a, b) in enumerate(zip(N, N[1:])): stick((0, -.44 if i % 2 == 0 else -.11, a), (0, -.11 if i % 2 == 0 else -.44, b), (1, 0, 0), .05, .028, IRON)
    for s in (-1, 1): quads([([(s * .047, -.48, z - .11), (s * .047, -.48, z + .11), (s * .047, -.36, z + .07), (s * .047, -.36, z - .07)], (s, 0, 0)) for z in (-1.117, 1.117)], IRON)      # where its halves are joined
@part
def crane(): prof([(-.05, -.16), (.05, -.16), (.05, -.146), (.008, -.146), (.008, -.09), (.05, -.09), (.05, -.076), (-.05, -.076), (-.05, -.09), (-.008, -.09), (-.008, -.146), (-.05, -.146)], IRON, -4.32, 4.32, 'z', close=True)      # the beam the chain hoist hangs on


# ---------------------------------------------------------------- the loft: 3.74 x 8.58, .12 thick, its middle 0, the bay on the left
@part
def loft():
    n = 33; p = 8.58 / n; t = [1, .80, .92, .74, .96, .86, .70, .90]
    for i in range(n):
        z = -4.29 + i * p; w = lambda k: M('wood', shade('#ffffff', t[(i * k + i // 5) % 8]), 'top' if k == 3 else 'under'); quads([([(-1.87, .12, z + .012), (1.87, .12, z + .012), (1.87, .12, z + p), (-1.87, .12, z + p)], (0, 1, 0))], w(3)); quads([([(-1.87, .112, z), (1.87, .112, z), (1.87, .112, z + .012), (-1.87, .112, z + .012)], (0, 1, 0))], M('plain', '#14100c'))
        if i % 2 == 0: quads([([(-1.87, 0, z), (1.87, 0, z), (1.87, 0, min(4.29, z + 2 * p)), (-1.87, 0, min(4.29, z + 2 * p))], (0, -1, 0))], w(5))
@part
def joists():                                                           # under it in the rooms: short of their lamps and walls
    for z in (3.75, 3.15, 2.25, 1.55, .40, -.85, -2.15, -3.5): blk(-1.70, 1.86, -.10, 0, z - .03, z + .03, WOOD, 'yzZ')
@part
def loftedge(): prof([(-.075, -.035), (.016, -.035), (.016, .13), (-.05, .13)], IRON, -4.29, 4.29, 'z', (-1.87, 0, 0)); prof([(-.05, .13), (-.05, .12)], IRON, -4.29, 4.29, 'z', (-1.87, 0, 0))
@part
def railpost(): blk(-.022, .022, .008, .93, -.022, .022, IRON, 'xXzZ'); blk(-.055, .055, 0, .010, -.055, .055, IRON, 'xXYzZ')
@part
def railrun():                                                          # one metre of it, along z
    b = lambda x, y, w, h: prof([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], IRON, ax='z', close=True); b(0, .935, .024, .018); b(0, .50, .008, .022); b(-.005, .065, .010, .055)
@part
def ladder():                                                           # faces +z, 3.55 high
    for s in (-1, 1): blk(s * .24 - .011, s * .24 + .011, 0, 3.55, -.032, .032, IRON, 'xXYzZ'); blk(s * .24 - .05, s * .24 + .05, 0, .01, -.05, .05, IRON, 'xXYzZ'); stick((s * .24, 2.64, 0), (s * .24, 2.64, -.10), (0, 1, 0), .05, .02, IRON)
    for i in range(8):
        y = .3 + .32 * i; c = [(.016 * cos(TAU * k / 5), .016 * sin(TAU * k / 5)) for k in range(5)]; P, N, I = [], [], []
        for k in range(6): z, h = c[k % 5]; P += [(-.23, y + h, z), (.23, y + h, z)]; N += [(0, h / .016, z / .016)] * 2
        for k in range(5): o = k * 2; I += [o, o + 3, o + 1, o, o + 2, o + 3]
        K._raw(P, N, I, BARE())


# ---------------------------------------------------------------- the lift: one post of it, the car stands at +x. Solid .3 x 3.1 x .36, 0 = the floor; its foot .46 x .06 x 1.1
@part
def liftfoot():
    IR = lambda: M('steel', '#4c4942'); blk(-.23, .23, 0, .026, -.55, .55, IR, 'xXYzZ')
    for z in (-.44, .44):
        for x in (-.15, .15): blk(x - .02, x + .02, .026, .056, z - .02, z + .02, IR, 'xXYzZ')
@part
def liftpost():
    C = [(.11, .15), (-.13, .15), (-.13, -.15), (.11, -.15), (.11, -.07), (.096, -.07), (.096, -.136), (-.116, -.136), (-.116, .136), (.096, .136), (.096, .07), (.11, .07)]; prism(C, .02, 3.06, YELLOW); blk(-.15, .13, 3.06, 3.085, -.17, .17, DARK, 'xXyYzZ')
    one, two = YELLOW, BLACK; e = .006; stripes(.30, .10, .92, lambda x, y: (-.13 - e, y, x - .15), (-1, 0, 0), one, two)
    for s in (-1, 1): stripes(.24 + 2 * e, .10, .92, lambda x, y: (x - .13 - e, y, s * (.15 + e)), (0, 0, s), one, two)
    for s in (-1, 1): both([(-.02, .026, s * .15), (-.02, .026, s * .33), (-.02, .26, s * .15)], (1, 0, 0), YELLOW)      # what keeps it upright
    both([(-.13, .026, 0), (-.22, .026, 0), (-.13, .22, 0)], (0, 0, 1), YELLOW)
    pipe([(.030, .03), (.030, 3.06)], BARE, 6, (-.03, 0)); blk(-.09, .10, .04, .30, -.06, .06, DARK, 'XYzZ')      # the screw it climbs on
@part
def carriage():                                                         # and its two arms, let down
    blk(.075, .165, .16, .78, -.125, .125, YELLOW, 'xXyYzZ'); blk(-.08, .08, .20, .72, -.11, .11, DARK, 'XyY'); blk(.10, .30, .065, .16, -.17, .17, YELLOW)
    for s in (-1, 1):
        a, b = v3((.235, .112, s * .11)), v3((1.18, .112, s * .62)); m = a + (b - a) * .58; beam4(a, m, .095, .085, YELLOW); beam4(m - (b - a) * .02, b, .068, .060, DARK); blk(.20, .27, .16, .19, s * .11 - .035, s * .11 + .035, DARK, 'xXYzZ'); cyl(.062, .030, (1.18, .156, s * .62), M('plastic', '#1d1b19'), seg=8, r=0)
@part
def liftbeam():                                                         # half of what joins the two above: 1.8 from the middle of the post to the middle of the lift
    y = 3.085; prof([(-.05, y), (.05, y), (.05, y + .014), (.007, y + .014), (.007, y + .126), (.05, y + .126), (.05, y + .14), (-.05, y + .14), (-.05, y + .126), (-.007, y + .126), (-.007, y + .014), (-.05, y + .014)], YELLOW, -.14, 1.80, 'x', close=True, ends=(-1,)); stick((.10, 2.72, 0), (.50, y + .01, 0), (0, 0, 1), .09, .03, YELLOW)
    for s in (-1, 1): blk(1.63, 1.80, y + .03, y + .11, min(s * .007, s * .02), max(s * .007, s * .02), DARK, 'xyY' + ('Z' if s > 0 else 'z')); blk(1.70, 1.73, y + .055, y + .085, min(s * .02, s * .036), max(s * .02, s * .036), BARE, 'xXyY' + ('Z' if s > 0 else 'z'))
    tube([(-.02, 3.16, .075), (1.80, 3.16, .075)], .014, BLACK(), seg=5, res=1, smooth_=False)
@part
def liftmotor():                                                        # on top of one of them, with its switch at the height of a hand
    y = 3.225; blk(-.14, .14, y, y + .11, -.13, .13, DARK, 'xXYzZ'); cyl(.105, .23, (0, y + .22, 0), YELLOW(), seg=10, r=0); cyl(.115, .03, (0, y + .125, 0), DARK(), seg=10, r=0); cyl(.085, .035, (0, y + .35, 0), DARK(), seg=10, r=0)
    blk(-.055, .055, y + .15, y + .29, .09, .165, DARK, 'xXyYZ'); tube([(.03, y + .16, .14), (.03, y - .05, .20), (.03, y - .16, .175), (.03, 1.60, .165)], .012, BLACK(), seg=4, res=1, smooth_=False)
    blk(-.055, .065, 1.34, 1.60, .15, .215, DARK, 'xXyYZ')
    for h, c in ((1.53, '#2f6b3a'), (1.47, '#8a2a1e'), (1.41, '#26241f')): blk(-.012, .022, h - .016, h + .016, .215, .228, M('plastic', c), 'xXyYZ')


# ---------------------------------------------------------------- the mast: four angles and what is riveted between them. Solid .28 x .28 x 5
@part
def mast():
    a, w = .13, .05
    for x in (-1, 1):
        for z in (-1, 1): both([(x * a, .10, z * a), (x * (a - w), .10, z * a), (x * (a - w), 4.93, z * a), (x * a, 4.93, z * a)], (0, 0, z), STEEL); both([(x * a, .10, z * a), (x * a, .10, z * (a - w)), (x * a, 4.93, z * (a - w)), (x * a, 4.93, z * a)], (x, 0, 0), STEEL)
    n = 8; e = a - .006; d = a - .025; q = .02
    for i in range(n):
        y0, y1 = .16 + i * 4.7 / n, .16 + (i + 1) * 4.7 / n; f = 1 if i % 2 else -1
        for s in (-1, 1): both([(-f * d, y0 - q, s * e), (-f * d, y0 + q, s * e), (f * d, y1 + q, s * e), (f * d, y1 - q, s * e)], (0, 0, s), STEEL); both([(s * e, y0 - q, f * d), (s * e, y0 + q, f * d), (s * e, y1 + q, -f * d), (s * e, y1 - q, -f * d)], (s, 0, 0), STEEL)
    blk(-.20, .20, .10, .125, -.20, .20, STEEL, 'xXYzZ'); bolts(.165, .125, BARE); blk(-.17, .17, 4.93, 4.96, -.17, .17, STEEL, 'xXyYzZ'); blk(-.06, .06, 4.96, 5.0, -.06, .06, STEEL, 'xXzZ')
@part
def board():                                                            # solid 2.6 x 1 x .3; its fields stand at z +-.145, a frame round them to +-.165
    O, N = round_rect(2.6, 1, .16, 3), round_rect(2.49, .89, .11, 3); n = len(O); S = [(x, y + .5) for x, y in O]; T_ = [(x, y + .5) for x, y in N]
    for s in (-1, 1):
        quads([([(x, y, s * .145) for x, y in T_], (0, 0, s))], BAND); quads([([(*T_[i], s * .145), (*T_[(i + 1) % n], s * .145), (*S[(i + 1) % n], s * .165), (*S[i], s * .165)], (-T_[i][0] * .1, -(T_[i][1] - .5) * .1, s)) for i in range(n)], TRIM)
    P, N_, I = [], [], []
    for i in range(n): c = unit(v3((S[i][0] - max(-1.14, min(1.14, S[i][0])), S[i][1] - .5 - max(-.34, min(.34, S[i][1] - .5)), 0))); P += [(*S[i], -.165), (*S[i], .165)]; N_ += [tuple(c)] * 2
    for i in range(n): a, b = i * 2, (i + 1) % n * 2; I += [a, b, b + 1, a, b + 1, a + 1]
    K._raw(P, N_, I, TRIM())
    for s in (-1, 1): stick((s * .09, -.42, 0), (s * .78, .02, 0), (0, 0, 1), .07, .05, STEEL)
    blk(-.9, .9, -.035, .0, -.05, .05, STEEL, 'xXyzZ')


# ---------------------------------------------------------------- in the rooms
@part
def paint(): prof([(.010, .02), (.010, 1.34)], LOW); prof([(.010, 1.34), (.010, 1.39), (0, 1.392)], LINE)      # the bay
@part
def paint2(): prof([(.010, 0), (.010, 1)], LOW)                           # stretched
@part
def skirt(): prof([(.022, .02), (.022, .11), (.008, .122)], M('wood', '#ffffff', 'skirt'))
@part
def dado(): prof([(.008, 0), (.030, .006), (.030, .046), (.008, .058)], M('wood', '#ffffff', 'skirt'))
@part
def grate():                                                            # a length of drain, .9 x .24, lies on the floor
    quads([([(-.45, .002, -.10), (.45, .002, -.10), (.45, .002, .10), (-.45, .002, .10)], (0, 1, 0))], M('plain', '#0c0a08'))
    for s in (-1, 1): prof([(s * .12, 0), (s * .12, .012), (s * .095, .012), (s * .095, .003)][::s], DARK, -.45, .45)
    for i in range(12): x = -.45 + .0375 + i * .075; quads([([(x - .016, .010, -.096), (x + .016, .010, -.096), (x + .016, .010, .096), (x - .016, .010, .096)], (0, 1, 0))], DARK)


run('workshell')
