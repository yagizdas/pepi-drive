"""The steel, sheets and mouldings of a cargo depot (src/art/depot/shell.js puts them up). Long things are one metre along x (trusses: their real length) and get stretched: they have no ends, something always covers these"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, YELLOW, RUST, BAND, TRIM, WALL, LOW, FOOT = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('steel', '#ffffff', 'yellow'), ('steel', '#ffffff', 'rust'), ('sheet', '#ffffff', 'band'), ('sheet', '#ffffff', 'trim'), ('plaster', '#ffffff', 'wall'), ('plaster', '#ffffff', 'low'), ('concrete', '#a39b8d'))]      # made when a part asks for them
AX = {'x': lambda x, y, z: (x, y, z), 'y': lambda x, y, z: (-y, x, z), 'z': lambda x, y, z: (-z, y, x)}      # where the length of a run goes


def quads(Q, mat):
    """flat faces [(four corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def prof(sec, mat, a=-.5, b=.5, ax='x', at_=(0, 0, 0), close=False, ends=()):
    """a folded sheet or a rolled bar: section [(z, y), ...], up the front, back over the top, down the back. Two triangles a side. ends: -1 and/or 1, closed there"""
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
def pipe(r, y0, y1, mat, n=10, at_=(0, 0)):
    """an upright tube without ends"""
    P, N, I = [], [], []
    for i in range(n + 1): a = TAU * i / n; P += [(at_[0] + r * cos(a), y, at_[1] + r * sin(a)) for y in (y0, y1)]; N += [(cos(a), 0, sin(a))] * 2
    for i in range(n): o = i * 2; I += [o, o + 1, o + 3, o, o + 3, o + 2]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def foot(w, h, c=.035):
    """the concrete a post stands in, its upper edges broken"""
    a, b = w / 2, w / 2 - c; q = lambda r, y: [(r, y, r), (-r, y, r), (-r, y, -r), (r, y, -r)]; L, U, T = q(a, 0), q(a, h - c), q(b, h); E = [(0, 0, 1), (-1, 0, 0), (0, 0, -1), (1, 0, 0)]
    quads([([L[i], L[(i + 1) % 4], U[(i + 1) % 4], U[i]], E[i]) for i in range(4)] + [([U[i], U[(i + 1) % 4], T[(i + 1) % 4], T[i]], (E[i][0], 1, E[i][2])) for i in range(4)] + [(T, (0, 1, 0))], FOOT)
def H(w, h, tf, tw): return [(h / 2, -w / 2), (h / 2, w / 2), (h / 2 - tf, w / 2), (h / 2 - tf, tw / 2), (-h / 2 + tf, tw / 2), (-h / 2 + tf, w / 2), (-h / 2, w / 2), (-h / 2, -w / 2), (-h / 2 + tf, -w / 2), (-h / 2 + tf, -tw / 2), (h / 2 - tf, -tw / 2), (h / 2 - tf, -w / 2)]
def I(w, h, tf, tw): return [(w / 2, -h / 2), (w / 2, -h / 2 + tf), (tw / 2, -h / 2 + tf), (tw / 2, h / 2 - tf), (w / 2, h / 2 - tf), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - tf), (-tw / 2, h / 2 - tf), (-tw / 2, -h / 2 + tf), (-w / 2, -h / 2 + tf), (-w / 2, -h / 2)]


# ---------------------------------------------------------------- corrugated sheet, three ribs to a piece: every piece has a shade of its own in the game
def corr(h, deep, n, mat, back=False, shade_=None):
    p = 1 / n; prf = [(-.5, 0)]
    for i in range(n): x = -.5 + i * p; prf += [(x + p * .22, 0), (x + p * .34, deep), (x + p * .66, deep), (x + p * .78, 0)]
    prf.append((.5, 0)); Q = []
    for (x0, z0), (x1, z1) in zip(prf, prf[1:]):
        for s in ((1, -1) if back else (1,)): Q.append(([(x0, 0, z0), (x1, 0, z1), (x1, h, z1), (x0, h, z0)], (s * -(z1 - z0), 0, s * (x1 - x0))))
    return Q
@part
def clad(): quads(corr(1, .035, 3, None), M('sheet', lambda p, n: shade('#ffffff', (1 - .38 * p[1] ** 2) * (1 if p[2] > .02 else .74)), 'wall'))      # on a wall, 1 x 1. Darker above, where it ends under the eaves, and in its grooves
@part
def roof(): quads([([(x, z, y - .5) for x, y, z in c], (n[0], n[2], n[1])) for c, n in corr(1, .045, 3, None, True)], M('bare', lambda p, n: shade('#ffffff', (1 if p[1] > .02 else .74) if n[1] > 0 else .58 if p[1] > .02 else 1), 'sheet'))      # lying, ribs along z, both sides, darker in the grooves of each
@part
def pane(): quads([([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)], (0, 1, 0))], M('glass', '#ffffff', 'glass'))
@part
def shards():                                                           # what is left in the frame of a broken one
    quads([([(x, 0, z) for x, z in l], (0, 1, 0)) for l in ([(-.5, -.5), (-.1, -.5), (-.32, -.34), (-.5, -.05)], [(.5, .5), (.5, .2), (.36, .38), (.05, .5)], [(.5, -.5), (.5, -.3), (.28, -.5)], [(-.5, .5), (-.28, .5), (-.5, .33)])], M('glass', '#ffffff', 'glass'))


# ---------------------------------------------------------------- steel
@part
def post():                                                             # of the high hall: H on a concrete foot, its flanges look along z. Solid: .3 x .3, .5 to 7.4
    foot(.62, .5); blk(-.22, .22, .5, .527, -.22, .22, STEEL, 'xXYzZ'); s = H(.28, .28, .026, .02); prof(s, YELLOW, .527, 1.36, 'y', close=True); prof(s, STEEL, 1.36, 7.40, 'y', close=True)
    for x in (-.17, .17):
        for z in (-.17, .17): blk(x - .02, x + .02, .527, .562, z - .02, z + .02, STEEL, 'xXYzZ')
    for s in (-1, 1): quads([([(0, .527, s * .14), (0, .527, s * .21), (0, .70, s * .14)], (1, 0, 0)), ([(0, .527, s * .14), (0, .527, s * .21), (0, .70, s * .14)], (-1, 0, 0))], YELLOW)
    blk(-.15, .15, 6.62, 6.66, -.19, .15, STEEL, 'xXyYzZ'); stick((0, 5.75, -.14), (0, 6.70, -1.05), (1, 0, 0), .07, .06, STEEL)
@part
def prop():                                                             # of the lower roofs: a tube with a plate on its head. Solid: .24 x .24, .5 to 5.1
    foot(.525, .55); blk(-.18, .18, .55, .574, -.18, .18, STEEL, 'xXYzZ'); pipe(.108, .574, 1.34, YELLOW); pipe(.108, 1.34, 5.08, STEEL); blk(-.16, .16, 5.08, 5.118, -.16, .16, STEEL)
    for x in (-1, 1):
        quads([([(x * .10, 4.86, 0), (x * .10, 5.08, 0), (x * .16, 5.08, 0), (x * .16, 5.04, 0)], (0, 0, s)) for s in (-1, 1)], STEEL); stick((x * .09, 4.36, 0), (x * .80, 5.12, 0), (0, 0, 1), .06, .05, STEEL)
        for z in (-1, 1): blk(x * .14 - .017, x * .14 + .017, .574, .604, z * .14 - .017, z * .14 + .017, STEEL, 'xXYzZ')
N, Z0, Z1 = 12, 4.9, -11.
def truss_(i0, i1, o=0):                                                     # along z from the post (4.9) to the wall (-11), y 6.72 to 7.42, in its real place (the one behind: moved by o). In two halves: no corner of a piece may be more than 9.8 m from the last one or from 0 (moulds keep 16 bits)
    z = [lerp(Z0, Z1, i / N) + o for i in range(N + 1)]; T = [(.065, 0), (.065, .014), (.007, .014), (.007, .085), (-.007, .085), (-.007, .014), (-.065, .014), (-.065, 0)]
    for s, y in ((1, 6.72), (-1, 7.42)): prof([(a * s, b * s) for a, b in T], STEEL, z[i1], z[i0] - (.12 if i0 == 0 else 0), 'z', (0, y, 0), True)
    for i in range(i0, i1):
        up = i >= N // 2; a = (0, 7.36 if not up else 6.78, z[i] - (.13 if i == 0 else 0)); b = (0, 6.78 if not up else 7.36, z[i + 1]); stick(a, b, (1, 0, 0), .052, .045, RUST if i % 5 == 3 else STEEL)
        if i: stick((0, 6.78, z[i]), (0, 7.36, z[i]), (1, 0, 0), .052, .04, STEEL)
@part
def truss(): truss_(0, N // 2)
@part
def trussback(): truss_(N // 2, N, 7)
@part
def beam(): prof(I(.15, .30, .02, .016), STEEL, at_=(0, .15, 0), close=True, ends=())      # lies under the low roofs, .3 high
@part
def beamend(): quads([([(0, y, z) for z, y in s], (1, 0, 0)) for s in ([(.075, 0), (.075, .02), (-.075, .02), (-.075, 0)], [(.075, .28), (.075, .3), (-.075, .3), (-.075, .28)], [(.008, .02), (.008, .28), (-.008, .28), (-.008, .02)])], STEEL)
@part
def purlin(): prof([(.03, .012), (.03, 0), (-.03, 0), (-.03, .11), (.03, .11), (.03, .098), (-.018, .098), (-.018, .012)], STEEL, close=True)      # C, .11 high
@part
def tbar(): prof([(-.03, 0), (.03, 0), (.03, .02)], STEEL); prof([(-.03, .02), (-.03, 0)], STEEL)      # under the long edges of the glass: seen from below only
@part
def girt(): prof([(0, 0), (.11, 0), (.11, .02), (.02, .02), (.02, .2), (.11, .2), (.11, .22), (0, .22)], STEEL)      # on the wall, the trusses end on it


@part
def gunarm():                                                           # in its real place. A beam between the two posts in the middle, and across under it an arm that reaches out over the kerb: the gun hangs at z 5.85, y 6.56. Its other end hangs on the first purlin
    prof(I(.12, .20, .016, .012), STEEL, -2.885, 2.885, at_=(0, 6.842, 4.9), close=True); prof(I(.15, .16, .016, .014), STEEL, 3.45, 6.14, 'z', (0, 6.66, 0), True, (-1, 1))
    for s in (-1, 1): blk(s * 2.745 - .008, s * 2.745 + .008, 6.70, 6.985, 4.78, 5.02, STEEL, 'xXyYzZ'); blk(s * .068 - .006, s * .068 + .006, 6.76, 7.50, 3.545, 3.605, STEEL, 'xXzZ'); stick((s * .07, 6.66, 5.0), (s * 1.15, 6.84, 4.9), (0, 0, 1), .05, .05, STEEL)
    blk(-.27, .27, 6.56, 6.58, 5.58, 6.12, STEEL, 'xXyYzZ'); blk(-.14, .14, 6.738, 6.748, 4.80, 5.0, STEEL, 'xXyYzZ')
    for z in (5.66, 6.04):
        for s in (-1, 1): quads([([(s * .008, 6.596, z), (s * .07, 6.596, z), (s * .07, 6.724, z), (s * .008, 6.724, z)], (0, 0, e)) for e in (-1, 1)], STEEL)


# ---------------------------------------------------------------- sheet metal round the edges of the roofs
def fascia_(h):                                                         # like the solid of a board: y 0 to h, .03 to both sides of its plane. Its middle stays flat, signs hang .04 in front
    prof([(-.05, 0), (-.05, -.035), (.010, -.035), (.026, -.012), (.026, h - .05)], BAND); prof([(-.03, h - .05), (-.03, 0), (-.05, 0)], BAND); prof([(.026, h - .055), (.05, h - .055), (.05, h + .012), (-.07, h + .03), (-.07, h - .05), (-.03, h - .05)], TRIM)
@part
def fascia(): fascia_(.78)
@part
def fascialow(): fascia_(.52)
def seam_(h): prof([(.02, -.022), (.036, -.016), (.036, .016), (.02, .022)], BAND, -.03, h - .055, 'y')
@part
def seam(): seam_(.78)
@part
def seamlow(): seam_(.52)
@part
def corner(): blk(-.075, .075, -.05, .78 + .05, -.075, .075, TRIM, 'xXyYzZ')      # covers the ends of two boards
@part
def cornerlow(): blk(-.075, .075, -.05, .52 + .05, -.075, .075, TRIM, 'xXyYzZ')
@part
def eaves(): prof([(-.06, 0), (-.06, -.08), (.02, -.08), (.035, -.05), (.035, .28)], BAND); prof([(.035, .27), (.055, .27), (.055, .33), (-.15, .345), (-.15, .2)], TRIM)      # round a slab of .2: y 0 is its lower side, z 0 its edge
@part
def eavescorner(): blk(-.17, .075, -.095, .36, -.17, .075, TRIM, 'xXyYzZ')
@part
def flash(): prof([(.03, .03), (.03, .215), (-.12, .225)], TRIM)        # where the sheets of the high hall meet the slab behind
@part
def lip(): prof([(.03, -.08), (.03, .07), (-.03, .07), (-.03, -.08)], TRIM, close=True)      # the bare edge of a low roof


# ---------------------------------------------------------------- the walls
@part
def plinth(): prof([(.028, -.1), (.028, .82), (0, .86)], LOW, ends=(-1, 1))      # the dark foot, y 0 = floor. z 0 is the wall, as with all below
@part
def band(): prof([(0, 0), (.055, 0), (.055, .145), (0, .17)], BAND, ends=(-1, 1))
@part
def pier(): prof([(0, -.15), (.08, -.15), (.08, .15), (0, .15)], WALL, 0, 1, 'y')      # a buttress on a wall, 1 high: stretched. Its head goes under a band
@part
def pierfoot(): prof([(0, -.18), (.115, -.18), (.115, .18), (0, .18)], LOW, -.1, .86, 'y'); quads([([(-.18, .86, 0), (-.18, .86, .115), (.18, .86, .115), (.18, .86, 0)], (0, 1, 0))], LOW)
@part
def quoin(): blk(-.28, .08, 0, 1, -.28, .08, WALL, 'xXzZ')               # the same round a corner (x 0, z 0)
@part
def quoinfoot(): blk(-.31, .115, -.1, .86, -.31, .115, LOW, 'xXYzZ')
@part
def quoinband(): blk(-.31, .11, 0, .16, -.31, .11, BAND, 'xXyYzZ')
@part
def edge(): prof([(-.14, 0), (-.14, -.052), (.052, -.052), (.052, .14), (0, .14)], TRIM, 0, 1, 'y')      # folded strip on the corner of two clad walls: stands on z = x = 0
@part
def jamb(): prof([(0, -.04), (.05, -.04), (.05, .04), (0, .04)], TRIM, 0, 1, 'y')      # a flat strip where a clad wall ends


run('depotshell')
