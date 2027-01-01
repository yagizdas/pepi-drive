"""The reading room (src/art/manuals.js puts it up): what is carved, turned, forged or joined. Walls, roof and floors are flat faces and are made over there"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STONE, STONE2, OAK, OAK2, IRON, SASH, BRASS, DARK, SLATE, GREEN = [(lambda a: lambda: M(*a))(a) for a in (('concrete', '#ffffff', 'stone'), ('concrete', '#c9c9c9', 'stone'), ('wood', '#ffffff', 'oak'), ('wood', '#b4b4b4', 'oak'), ('steel', '#ffffff', 'iron'), ('steel', '#ffffff', 'sash'), ('bare', '#ffffff', 'brass'), ('plain', '#15110d'), ('concrete', '#ffffff', 'slate'), ('plain', '#ffffff', 'leather'))]      # made when a part asks for them

def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def both(c, n, mat): quads([(c, n), (c, tuple(-v for v in n))], mat)
def bent(sec, pts, mat, d=1):
    """a flat bar through pts [(y, z), ...] in the plane x = 0, sec = (half its width, half its thickness)"""
    return sweep([(0, y, z) for y, z in pts], [(-sec[0], -sec[1]), (sec[0], -sec[1]), (sec[0], sec[1]), (-sec[0], sec[1])], mat() if callable(mat) else mat, out=(1, 0, 0), sharp=30)


# ---------------------------------------------------------------- windows: iron frames with small leaded panes. x 0 the middle, y 0 the sill, z 0 the glass
def leaded(w, ys, r, bars=(0,), cross=(), pitch=.235, steep=1.45):
    """w wide, straight up to ys, a round head of radius r on it (0: flat)"""
    h = .022; A = [(-w / 2 + h, h), (w / 2 - h, h)]; A += [((r - h) * cos(a), ys + (r - h) * sin(a)) for a in [PI * i / 10 for i in range(11)]] if r else [(w / 2 - h, ys - h), (-w / 2 + h, ys - h)]
    sweep([(x, y, 0) for x, y in A], [(-.028, -h), (.028, -h), (.028, h), (-.028, h)], SASH(), out=(0, 0, 1), closed=True, sharp=30)
    top = lambda x: ys + (math.sqrt(max(0, r * r - x * x)) if r else 0) - .03
    for x in bars: blk(x - .017, x + .017, .03, top(x), -.024, .024, SASH, 'xXzZ')
    for y in cross: blk(-w / 2 + .03, w / 2 - .03, y - .015, y + .015, -.022, .022, SASH, 'yYzZ')
    inside = lambda x, y: abs(x) < w / 2 - .036 and .036 < y < top(x); H = ys + r; d = unit(v3((1, steep, 0))); q = .0055; n = int((w + H / steep) / pitch) + 2
    for s in (-1, 1):
        for i in range(n):
            x0 = -s * w / 2 - s * H / steep + s * i * pitch; l = [t for t in np.linspace(0, H, 160) if inside(x0 + s * t / steep, t)]
            if len(l) < 4: continue
            a, b = l[0], l[-1]; u = (q * 1.2, 0, 0); p = [(x0 + s * a / steep - u[0], a), (x0 + s * a / steep + u[0], a), (x0 + s * b / steep + u[0], b), (x0 + s * b / steep - u[0], b)]; k = .006 + .001 * s; quads([([(x, y, e * k) for x, y in p], (0, 0, e)) for e in (-1, 1)], SASH)      # a little before the glass, and not in one plane where they cross
@part
def win_tall(): leaded(1.2, 1.4, .6, (0,), (.72, 1.4))
@part
def win_small(): leaded(1.0, .85, .5, (0,), (.85,))
@part
def win_side():                                                         # three lights between posts of stone
    leaded(1.6, 1.1, 0, (), ())
    for x in (-.27, .27): blk(x - .045, x + .045, .0, 1.1, -.07, .07, STONE, 'xXzZ')


# ---------------------------------------------------------------- the porch: a roof of slates on two brackets of oak. y 0 = the lower side of its beams, z 0 the wall
@part
def porch():
    X, D, RISE, E = 1.12, .96, .66, 1.36; up = lambda x: .10 + RISE * (1 - abs(x) / E)
    for s in (-1, 1):
        blk(s * X - .045, s * X + .045, 0, .11, 0, D - .06, OAK, 'xXyYZ'); blk(s * X - .045, s * X + .045, -.56, 0, 0, .075, OAK, 'xXyZ'); blk(s * X - .06, s * X + .06, -.64, -.56, 0, .10, STONE, 'xXyYZ')
        sweep([(s * X, -.50 + .46 * sin(a), .06 + .66 * (1 - cos(a))) for a in [PI / 2 * i / 5 for i in range(6)]], [(-.03, -.035), (.03, -.035), (.03, .035), (-.03, .035)], OAK2(), out=(1, 0, 0), sharp=30)
    blk(-X - .1, X + .1, .015, .115, D - .15, D - .05, OAK, 'xXyYzZ')      # the beam across
    y1 = up(0) - .06; blk(-.04, .04, .115, y1, D - .135, D - .065, OAK, 'xXzZ')
    for s in (-1, 1): quads([([(s * .04, .13, D - .07), (s * .04, .24, D - .07), (s * .52, up(.52) - .06, D - .07), (s * .62, up(.62) - .06, D - .07)], (0, 0, 1)), ([(s * .04, .13, D - .13), (s * .04, .24, D - .13), (s * .52, up(.52) - .06, D - .13), (s * .62, up(.62) - .06, D - .13)], (0, 0, -1))], OAK2)
    n = 5
    for s in (-1, 1):
        N = (s * RISE, E, 0); quads([([(0, up(0) - .03, 0), (0, up(0) - .03, D), (s * E, up(E) - .03, D), (s * E, up(E) - .03, 0)], (-s * RISE, -E, 0))], OAK2)
        for i in range(n):                                               # courses, each lies on the one below
            a, b = E * i / n, E * (i + 1) / n; t = (.86, 1, .92, 1.04, .9)[i]; Q = [([(s * a, up(a) - .004, 0), (s * a, up(a) - .004, D + .03), (s * b, up(b) + .022, D + .03), (s * b, up(b) + .022, 0)], N), ([(s * b, up(b) + .022, 0), (s * b, up(b) + .022, D + .03), (s * b, up(b) - .012, D + .03), (s * b, up(b) - .012, 0)], (s, 0, 0)), ([(s * a, up(a) - .03, D + .03), (s * b, up(b) - .03, D + .03), (s * b, up(b) + .022, D + .03), (s * a, up(a), D + .03)], (0, 0, 1))]; quads(Q, M('concrete', shade('#ffffff', min(1, t)), 'slate'))
        quads([([(0, up(0) - .035, D + .02), (s * E, up(E) - .035, D + .02), (s * (E + .0), up(E) - .17, D + .02), (s * (E - .10), up(E) - .17, D + .02), (0, up(0) - .19, D + .02)], (0, 0, 1)), ([(0, up(0) - .035, D - .02), (s * E, up(E) - .035, D - .02), (s * E, up(E) - .17, D - .02), (s * (E - .10), up(E) - .17, D - .02), (0, up(0) - .19, D - .02)], (0, 0, -1)), ([(0, up(0) - .19, D - .02), (0, up(0) - .19, D + .02), (s * (E - .10), up(E) - .17, D + .02), (s * (E - .10), up(E) - .17, D - .02)], (-s * .6, -1, 0))], OAK)      # the board along its edge
    tube([(0, up(0) + .012, 0), (0, up(0) + .012, D + .04)], .035, M('bare', '#8f9496'), seg=6, res=1, smooth_=False); ball(.055, (0, up(0) + .03, D + .03), IRON(), seg=6)


# ---------------------------------------------------------------- carved: an open book before two crossed spanners. Middle at 0, z 0 the wall
def spanner(l, r, t, at_, mat, rot):
    """an open-ended spanner, l long between its heads"""
    P = []; hl = l / 2
    for e in (1, -1):
        jaw = [(hl + r * cos(a), r * sin(a)) for a in [PI * .80 - i * PI * .1833 for i in range(4)]] + [(hl + r * .78, r * .34), (hl + r * .05, r * .34), (hl + r * .05, -r * .34), (hl + r * .78, -r * .34)] + [(hl + r * cos(a), r * sin(a)) for a in [-PI * .25 - i * PI * .1833 for i in range(4)]]
        P += [(e * x, e * y) for x, y in jaw[::-1]]
    return plate(P[::-1], t, at_, mat, rot, r=0)
@part
def book():
    R_ = .56; quads([([(R_ * cos(TAU * i / 16), R_ * sin(TAU * i / 16), .012) for i in range(16)], (0, 0, 1))], M('concrete', '#8a8a8a', 'stone')); sweep([(R_ * cos(TAU * i / 16), R_ * sin(TAU * i / 16), 0) for i in range(16)], [(0, -.045), (.055, -.035), (.055, .035), (0, .045)], STONE(), out=(0, 0, 1), closed=True, sharp=30)
    for s in (-1, 1): spanner(.72, .105, .030, (0, -.01, .030 + .005 * s), STONE2(), (0, 0, s * 48))
    W_, H_ = .39, .25; pr = [(0, .060), (.05, .098), (.13, .112), (.24, .100), (W_, .066)]
    blk(-W_ - .022, W_ + .022, -H_ - .022, H_ + .022, .03, .060, STONE2, 'xXyYZ')
    for s in (-1, 1):
        for (x0, z0), (x1, z1) in zip(pr, pr[1:]): quads([([(s * x0, -H_, z0), (s * x1, -H_, z1), (s * x1, H_, z1), (s * x0, H_, z0)], (s * (z0 - z1), 0, x1 - x0))], STONE); quads([([(s * x0, y, .05), (s * x1, y, .05), (s * x1, y, z1), (s * x0, y, z0)], (0, y, 0)) for y in (-H_, H_)], STONE2)
        quads([([(s * W_, -H_, .05), (s * W_, H_, .05), (s * W_, H_, .066), (s * W_, -H_, .066)], (s, 0, 0))], STONE2)
@part
def vane():                                                             # on the top step: a spanner shows where the wind comes from. y 0 the stone it stands on
    blk(-.07, .07, 0, .05, -.07, .07, IRON, 'xXYzZ'); rod((0, .04, 0), (0, .98, 0), .014, IRON(), seg=5); ball(.045, (0, .36, 0), M('bare', '#ffffff', 'brass'), seg=6)
    spanner(.66, .10, .016, (0, .82, 0), IRON(), (0, 32, 0))
@part
def knob(): blk(-.13, .13, 0, .06, -.13, .13, STONE, 'xXYzZ'); lathe([(.07, .06), (.05, .10), (.11, .17), (.125, .24), (.09, .32), (.03, .36), (0, .44)], (0, 0, 0), STONE(), seg=6)      # on the shoulders of the gable
def iron(pts): return tube([(x, y, .030) for x, y in pts], .021, IRON(), seg=4, res=1)
def arc(cx, cy, rx, ry, a, b, n): return [(cx + rx * cos(math.radians(a + (b - a) * i / n)), cy + ry * sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
# the ends of the anchors that hold the floor of the loft: figures of iron, .5 high, y 0 their foot
@part
def n1(): iron([(-.09, .40), (.02, .50), (.02, 0)]); blk(-.05, .09, -.01, .03, .0, .05, IRON, 'xXyYZ'); blk(-.02, .06, .20, .28, 0, .02, IRON, 'xXyYZ')
@part
def n9(): iron(arc(0, .35, .115, .14, -60, 300, 9)); iron(arc(-.02, .35, .135, .35, 0, -75, 4)); blk(-.04, .04, .18, .25, 0, .02, IRON, 'xXyYZ')
@part
def n0(): iron(arc(0, .25, .12, .25, 0, 360, 10)); blk(-.14, -.06, .20, .28, 0, .02, IRON, 'xXyYZ')
@part
def n5(): iron([(.11, .50), (-.10, .50), (-.11, .28)]); iron([(-.11, .28)] + arc(-.01, .155, .13, .16, 110, -140, 7)); blk(-.14, -.06, .30, .37, 0, .02, IRON, 'xXyYZ')


# ---------------------------------------------------------------- on the walls
@part
def slot():                                                             # one puts books back through it: a flap of brass, .44 x .17, in a frame. Middle at 0
    blk(-.27, .27, -.145, .145, 0, .016, BRASS, 'xXyYZ'); quads([([(-.215, -.085, .018), (.215, -.085, .018), (.215, .085, .018), (-.215, .085, .018)], (0, 0, 1))], DARK); quads([([(-.21, -.078, .052), (.21, -.078, .052), (.21, .080, .024), (-.21, .080, .024)], (0, .2, 1)), ([(-.21, -.078, .046), (.21, -.078, .046), (.21, -.078, .052), (-.21, -.078, .052)], (0, -1, 0)), ([(-.21, -.078, .046), (.21, -.078, .046), (.21, .080, .018), (-.21, .080, .018)], (0, -.2, -1))], M('bare', '#dddddd', 'brass'))
    rod((-.22, .086, .024), (.22, .086, .024), .010, BRASS(), seg=6)
@part
def hanger():                                                           # a name of brass over a shelf, .98 x .19, y 0 its lower edge, on two irons up to the ceiling
    blk(-.49, .49, 0, .19, -.008, .008, BRASS, 'xXyYzZ')
    for s in (-1, 1): blk(s * .40 - .007, s * .40 + .007, .19, .40, -.007, .007, IRON, 'xXzZ')


# ---------------------------------------------------------------- the lending desk
def panel(x0, x1, y0, y1, z, mat=OAK):
    """a raised field in a frame, on a face that looks to +z"""
    w = .035; a = .012; quads([([(x0, y0, z), (x1, y0, z), (x1 - w, y0 + w, z - a), (x0 + w, y0 + w, z - a)], (0, .3, 1)), ([(x0, y1, z), (x1, y1, z), (x1 - w, y1 - w, z - a), (x0 + w, y1 - w, z - a)], (0, -.3, 1)), ([(x0, y0, z), (x0, y1, z), (x0 + w, y1 - w, z - a), (x0 + w, y0 + w, z - a)], (.3, 0, 1)), ([(x1, y0, z), (x1, y1, z), (x1 - w, y1 - w, z - a), (x1 - w, y0 + w, z - a)], (-.3, 0, 1))], OAK2)
    c = .03; quads([([(x0 + w, y0 + w, z - a), (x1 - w, y0 + w, z - a), (x1 - w - c, y0 + w + c, z), (x0 + w + c, y0 + w + c, z)], (0, -.3, 1)), ([(x0 + w, y1 - w, z - a), (x1 - w, y1 - w, z - a), (x1 - w - c, y1 - w - c, z), (x0 + w + c, y1 - w - c, z)], (0, .3, 1)), ([(x0 + w, y0 + w, z - a), (x0 + w, y1 - w, z - a), (x0 + w + c, y1 - w - c, z), (x0 + w + c, y0 + w + c, z)], (-.3, 0, 1)), ([(x1 - w, y0 + w, z - a), (x1 - w, y1 - w, z - a), (x1 - w - c, y1 - w - c, z), (x1 - w - c, y0 + w + c, z)], (.3, 0, 1)), ([(x0 + w + c, y0 + w + c, z), (x1 - w - c, y0 + w + c, z), (x1 - w - c, y1 - w - c, z), (x0 + w + c, y1 - w - c, z)], (0, 0, 1))], mat)
def frame(x0, x1, y0, y1, z, cells):
    """what is left of a face round its panels: cells = [(x0, x1), ...], all from Y0 to Y1"""
    Y0, Y1 = y0 + .07, y1 - .05; xs = [x0] + [v for c in cells for v in c] + [x1]; R = [(x0, x1, y0, Y0), (x0, x1, Y1, y1)] + [(xs[i], xs[i + 1], Y0, Y1) for i in range(0, len(xs), 2)]
    quads([([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], (0, 0, 1)) for a, b, c, d in R], OAK)
    for a, b in cells: panel(a, b, Y0, Y1, z)
@part
def desk():                                                             # a length of it, .9 wide, .42 deep, .95 high, middle on the floor
    blk(-.45, .45, 0, .09, -.19, .205, OAK2, 'xXZz'); frame(-.44, .44, .09, .88, .185, [(-.38, -.03), (.03, .38)]); blk(-.44, .44, .09, .88, -.19, .185, OAK, 'xXz'); blk(-.45, .45, .88, .95, -.21, .21, OAK, 'xXyYzZ'); quads([([(-.41, .952, -.17), (.41, .952, -.17), (.41, .952, .17), (-.41, .952, .17)], (0, 1, 0))], GREEN)
@part
def altar():                                                            # its middle, .9 x .95 x .9: on this one stands IT
    from mathutils import Matrix
    for a in range(4):
        c, s = (1, 0, -1, 0)[a], (0, 1, 0, -1)[a]; raw = K._raw
        def spun(P, N, I, mat, UV=None): raw([(x * c + z * s, y, -x * s + z * c) for x, y, z in P], [(x * c + z * s, y, -x * s + z * c) for x, y, z in N], I, mat)
        K._raw = spun; frame(-.41, .41, .10, .86, .41, [(-.34, .34)]); blk(-.45, .45, 0, .10, .40, .45, OAK2, 'YZ'); blk(-.45, .45, .86, .95, .40, .45, OAK, 'yZ'); K._raw = raw
    quads([([(-.45, .95, -.45), (.45, .95, -.45), (.45, .95, .45), (-.45, .95, .45)], (0, 1, 0))], OAK); quads([([(-.33, .954, -.24), (.33, .954, -.24), (.33, .954, .24), (-.33, .954, .24)], (0, 1, 0))], GREEN); blk(-.18, .18, .49, .71, .40, .424, BRASS, 'xXyYZ')
@part
def toaster():                                                          # chromium, .42 x .26 x .24, foot at y .955
    for x in (-.16, .16):
        for z in (-.08, .08): cyl(.016, .02, (x, .965, z), DARK(), seg=6, r=0)
    box((.43, .035, .25), (0, .992, 0), M('plastic', '#1d1713'), r=.010); sweep([(-.20, 1.005, 0), (.20, 1.005, 0)], [(-.115, 0), (.115, 0), (.118, .12), (.105, .175), (.075, .205), (-.075, .205), (-.105, .175), (-.118, .12)], M('bare', '#e8ecec'), out=(0, 0, 1), sharp=50)
    for s in (-1, 1):
        plate([(-.118, 0), (.118, 0), (.121, .12), (.108, .178), (.077, .209), (-.077, .209), (-.108, .178), (-.121, .12)], .014, (s * .205, 1.004, 0), M('plastic', '#2a1f18'), (0, 90, 0), r=0); quads([([(-.16, 1.2115, s * .05 - .022), (.16, 1.2115, s * .05 - .022), (.16, 1.2115, s * .05 + .022), (-.16, 1.2115, s * .05 + .022)], (0, 1, 0))], DARK)
        for k in (-1, 0, 1): quads([([(k * .09 - .03, 1.05, s * .1185), (k * .09 + .03, 1.05, s * .1185), (k * .09 + .03, 1.055, s * .1195), (k * .09 - .03, 1.055, s * .1195)], (0, 0, s))], DARK)
    blk(.211, .214, 1.02, 1.17, -.008, .008, DARK, 'X')


# ---------------------------------------------------------------- a leaf of the front door, .9 x 2.34, its middle at 0, hinges on its left
@part
def door():
    w, h, t = .9, 2.34, .022; cells = ((-h / 2 + .24, -.16), ); X0, X1 = -w / 2 + .115, w / 2 - .115
    for s in (-1, 1):
        z = s * t; n = (0, 0, s); f = lambda a, b, c, d: ([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], n)
        quads([f(-w / 2, X0, -h / 2, h / 2), f(X1, w / 2, -h / 2, h / 2), f(X0, X1, -h / 2, -h / 2 + .24), f(X0, X1, -.16, .02), f(X0, X1, h / 2 - .14, h / 2)], OAK)
        for i in range(4):                                               # boards below, glass above
            a = X0 + (X1 - X0) * i / 4; b = X0 + (X1 - X0) * (i + 1) / 4; quads([([(a + .004, -h / 2 + .24, s * .012), (b - .004, -h / 2 + .24, s * .012), (b - .004, -.16, s * .012), (a + .004, -.16, s * .012)], n)], M('wood', shade('#ffffff', (.86, .96, .82, .92)[i]), 'oak'))
        quads([([(X0, -h / 2 + .24, s * .008), (X1, -h / 2 + .24, s * .008), (X1, -.16, s * .008), (X0, -.16, s * .008)], n)], DARK)
        for y0, y1 in ((-h / 2 + .24, -.16), (.02, h / 2 - .14)): quads([([(X0, y0, z), (X0, y1, z), (X0, y1, 0), (X0, y0, 0)], (1, 0, 0)), ([(X1, y0, z), (X1, y1, z), (X1, y1, 0), (X1, y0, 0)], (-1, 0, 0)), ([(X0, y0, z), (X1, y0, z), (X1, y0, 0), (X0, y0, 0)], (0, 1, 0)), ([(X0, y1, z), (X1, y1, z), (X1, y1, 0), (X0, y1, 0)], (0, -1, 0))], OAK2)
        blk(-w / 2 + .03, w / 2 - .03, -h / 2 + .03, -h / 2 + .21, min(z, z * 1.25), max(z, z * 1.25), M('bare', '#dddddd', 'brass'), 'xXyYZ' if s > 0 else 'xXyYz')
        blk(w / 2 - .085, w / 2 - .035, -.16, .06, min(z, z * 1.3), max(z, z * 1.3), BRASS, 'xXyYZ' if s > 0 else 'xXyYz'); ball(.028, (w / 2 - .06, -.02, s * .062), BRASS(), seg=8); cyl(.010, .04, (w / 2 - .06, -.02, s * .042), BRASS(), 'z', seg=6, r=0)
    for s in (-1, 1):
        for y in (-.055, h / 2 - .075): blk(-w / 2 + .005, w / 2 - .20, y - .022, y + .022, min(s * .022, s * .028), max(s * .022, s * .028), IRON, 'xXyYZ' if s > 0 else 'xXyYz')
    quads([([(-w / 2, -h / 2, -t), (-w / 2, -h / 2, t), (-w / 2, h / 2, t), (-w / 2, h / 2, -t)], (-1, 0, 0)), ([(w / 2, -h / 2, -t), (w / 2, -h / 2, t), (w / 2, h / 2, t), (w / 2, h / 2, -t)], (1, 0, 0)), ([(-w / 2, h / 2, -t), (w / 2, h / 2, -t), (w / 2, h / 2, t), (-w / 2, h / 2, t)], (0, 1, 0)), ([(-w / 2, -h / 2, -t), (w / 2, -h / 2, -t), (w / 2, -h / 2, t), (-w / 2, -h / 2, t)], (0, -1, 0))], OAK)
    Y0, Y1 = .02, h / 2 - .14; quads([([(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], (0, 0, s)) for s in (1, -1)], M('glass', '#7fb394'))
    W_, H_ = X1 - X0, Y1 - Y0; st = 1.45; d = .165                       # the same small panes as in the windows
    for s in (-1, 1):
        for i in range(12):
            x0 = -s * W_ / 2 - s * H_ / st + s * i * d; l = [t_ for t_ in np.linspace(0, H_, 160) if abs(x0 + s * t_ / st) < W_ / 2]
            if len(l) < 4: continue
            a, b = l[0], l[-1]; both([(x0 + s * a / st - .006, Y0 + a, .004 * s), (x0 + s * a / st + .006, Y0 + a, .004 * s), (x0 + s * b / st + .006, Y0 + b, .004 * s), (x0 + s * b / st - .006, Y0 + b, .004 * s)], (0, 0, 1), SASH)


run('manuals')
