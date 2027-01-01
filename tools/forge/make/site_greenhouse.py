"""The greenhouse (src/art/greenhouse.js puts it up): white iron, its glazing bars, arch and finials, beds, pipes, and the plants that grow there. Long things are one metre along x and get stretched: they have no ends"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K
import random

IRON = lambda c='#ffffff': M('steel', c, 'iron'); BRICK = lambda c='#ffffff': M('brick', c, 'brick'); STONE = lambda c='#b3a892': M('concrete', c); BAND = lambda: M('sheet', '#ffffff', 'band'); ZINC = lambda c='#9a9d98': M('bare', c); WOOD = lambda c='#ffffff': M('wood', c, 'wood')
GREEN = lambda c='#ffffff': M('plain', c, 'leaf'); STALK = lambda c='#ffffff': M('plain', c, 'stalk'); FRUIT = lambda c='#ffffff': M('plain', c, 'fruit')

# ------------------------------------------------------------------ shapes that leave out what nobody sees (as in site_casinoshell.py)
def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def both(c, n, mat): quads([(c, n), (c, tuple(-v for v in n))], mat)
def prof(sec, mat, a=-.5, b=.5, ends=()):
    """a section [(z, y), ...] pulled along x, its outside on the left of the way it runs seen from the right end"""
    Q = [([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], (0, -(z1 - z0), y1 - y0)) for (z0, y0), (z1, y1) in zip(sec, sec[1:])]
    for e in ends: Q.append(([(a if e < 0 else b, y, z) for z, y in sec], (e, 0, 0)))
    quads(Q, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def stick(a, b, side, w, t, mat, n=4):
    """a flat bar from a to b without ends, w wide towards `side`, t thick: 8 triangles (n 3: a three-sided one, 6)"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); u = np.cross(d, s); s = s * w / 2; u = u * t / 2
    c = [s + u, s - u, -s - u, -s + u] if n == 4 else [s, -s * .6 + u, -s * .6 - u]; quads([([a + p, b + p, b + q, a + q], p + q) for p, q in zip(c, c[1:] + c[:1])], mat)
def bent(P, side, w, t, mat):
    for a, b in zip(P, P[1:]): stick(a, b, side, w, t, mat)
def pipe(pts, mat, n=6, at_=(0, 0), ax='y', turn_=0.):
    """a tube through [(radius, y), ...] without ends"""
    P, N, I = [], [], []; T = {'y': lambda x, y, z: (x, y, z), 'x': lambda x, y, z: (y, x, -z), 'z': lambda x, y, z: (x, -z, y)}[ax]
    for (r0, y0), (r1, y1) in zip(pts, pts[1:]):
        o = len(P); k = unit(v3((y1 - y0, r0 - r1)))
        for i in range(n + 1):
            a = TAU * i / n + turn_; r = [(r0, y0), (r1, y1)]; P += [T(at_[0] + q * cos(a), y, at_[1] + q * sin(a)) for q, y in r]; N += [T(k[0] * cos(a), k[1], k[0] * sin(a))] * 2
        for i in range(n):
            q = o + i * 2
            if r1 > 1e-4: I += [q, q + 1, q + 3]
            if r0 > 1e-4: I += [q, q + 3, q + 2]
    K._raw(P, N, I, mat)
def halo(c, r0, r1, mat, a0=0., a1=TAU, n=8, pl='xy', t=0., sides=(-1, 1)):
    """a flat ring, or a part of one, seen from both sides. t: as thick as that, with its outer edge"""
    T = {'xy': lambda x, y, z: (c[0] + x, c[1] + y, c[2] + z), 'zy': lambda x, y, z: (c[0] + z, c[1] + y, c[2] + x)}[pl]; N = lambda s: {'xy': (0, 0, s), 'zy': (s, 0, 0)}[pl]; Q = []
    for i in range(n):
        u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; q = [(r0, u), (r1, u), (r1, v), (r0, v)]
        for s in sides: Q.append(([T(r * cos(a), r * sin(a), s * t / 2) for r, a in q], N(s)))
        if t:
            m = (u + v) / 2
            for r, s in ((r1, 1), (r0, -1)):
                if r > 1e-4: k = T(s * cos(m), s * sin(m), 0); Q.append(([T(r * cos(a), r * sin(a), e * t / 2) for a, e in ((u, -1), (v, -1), (v, 1), (u, 1))], tuple(v3(k) - v3(c))))
    quads(Q, mat)
def ball5(c, r, mat, n=5, sy=1.):
    P = [(c[0], c[1] + r * sy, c[2])] + [(c[0] + r * k * cos(TAU * (i + j * .5) / n), c[1] + y * r * sy, c[2] + r * k * sin(TAU * (i + j * .5) / n)) for j, (k, y) in enumerate(((.88, .47), (.88, -.47))) for i in range(n)] + [(c[0], c[1] - r * sy, c[2])]; I = []; e = len(P) - 1
    for i in range(n): a, b, d, f = 1 + i, 1 + (i + 1) % n, 1 + n + i, 1 + n + (i + 1) % n; I += [0, b, a, a, b, d, b, f, d, d, f, e]
    K._raw(P, [tuple(unit(v3(p) - v3(c))) for p in P], I, mat)
def leaf(L, mat, soft=.75):
    """a leaf through [(middle, half width as a vector, how deep its middle rib lies), ...]; where the width is 0 it ends in a point. Seen from both sides, lit softly from above"""
    R = [(v3(p), v3(w), d) for p, w, d in L]; n = len(R); ax = [unit(R[min(i + 1, n - 1)][0] - R[max(i - 1, 0)][0]) for i in range(n)]; P, N, I = [], [], []
    def add(a, b, c, up):
        m = np.cross(b - a, c - a); l = np.linalg.norm(m)
        if l < 1e-9: return
        m = m / l * (1 if m.dot(up) >= 0 else -1); q = unit(m * (1 - soft) + v3((0, soft, 0)) + .25 * m); f = float(np.cross(b - a, c - a).dot(m)) > 0; o = len(P); P.extend(tuple(x) for x in (a, b, c) * 2); N.extend([tuple(q)] * 3 + [tuple(unit(q * .7 + m * -.35))] * 3); I.extend([o, o + 1, o + 2] if f else [o, o + 2, o + 1]); I.extend([o + 3, o + 5, o + 4] if f else [o + 3, o + 4, o + 5])
    for i in range(n - 1):
        (a, u, d), (b, v, e) = R[i], R[i + 1]; up = np.cross(ax[i], u if np.any(u) else v); up = up * (1 if up[1] >= 0 else -1); w0, w1 = np.any(u), np.any(v); A, B = a - unit(up) * d, b - unit(up) * e
        for s in (-1, 1):
            if w0 and w1: add(A, a + u * s, b + v * s, up); add(A, b + v * s, B, up)
            elif w1: add(a, b + v * s, B, up)
            elif w0: add(A, a + u * s, b, up)
    K._raw(P, N, I, mat)
def blade(at_, a, l, w, lift, droop, mat, k=.45, deep=.12):
    """one leaf of 8 triangles (both sides 4 each; deep 0: flat, half of that): from at_ towards the angle a, l long, w wide, rising by lift, its tip droops"""
    c, s = cos(a), sin(a); p = v3(at_); m = p + v3((c * l * k, lift, s * l * k)); t = p + v3((c * l, lift - droop, s * l))
    if not deep:
        h = v3((-s * w / 2, 0, c * w / 2)); q = unit(v3((-c * (lift - droop) / l, 1, -s * (lift - droop) / l))); d = q * .6 + v3((c * .3, .2, s * .3)); K._raw([tuple(x) for x in (p, m - h, t, m + h) * 2], [tuple(unit(d))] * 4 + [tuple(unit(d - q * .9))] * 4, [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7], mat); return
    leaf([(p, (0, 0, 0), 0), (m, (-s * w / 2, 0, c * w / 2), w * deep), (t, (0, 0, 0), 0)], mat)
HI, MID, LO = '#ffffff', '#c8d2b8', '#93a084'


# ------------------------------------------------------------------ iron. A wall: x along it, y 0 the floor, z towards outside; posts are 2.4 high, glass from .6 to 2.4
@part
def post():
    m = IRON(); blk(-.052, .052, -.04, .62, -.078, .078, m, 'xXzZ'); quads([([(-.052, .62, .078), (.052, .62, .078), (.034, .70, .034), (-.034, .70, .034)], (0, 1, 2)), ([(-.052, .62, -.078), (.052, .62, -.078), (.034, .70, -.034), (-.034, .70, -.034)], (0, 1, -2)), ([(.052, .62, -.078), (.052, .62, .078), (.034, .70, .034), (.034, .70, -.034)], (2, 1, 0)), ([(-.052, .62, -.078), (-.052, .62, .078), (-.034, .70, .034), (-.034, .70, -.034)], (-2, 1, 0))], m)
    pipe([(.046, .70), (.027, .77), (.025, 1.98), (.054, 2.12)], m, 5); blk(-.040, .040, 2.12, 2.36, -.050, .050, m, 'xXyzZ')
@part
def bracket():                                                                              # from a post inwards to the rafter: a quarter of an arch and a ring in its corner
    m = IRON(); P = [(0, 1.56 + 1.17 * sin(PI / 2 * i / 4), -.035 - .83 * (1 - cos(PI / 2 * i / 4))) for i in range(5)]; [stick(a, b, (1, 0, 0), .034, .050, m, 3) for a, b in zip(P, P[1:])]; halo((0, 2.285, -.130), .056, .090, IRON('#e8e8e8'), n=7, pl='zy')
@part
def tie():                                                                                  # under the ridge (y 0): a rod across, one down from the ridge, a drop
    m = IRON(); stick((-1.52, -.70, 0), (1.52, -.70, 0), (0, 1, 0), .026, .022, m); stick((0, -.74, 0), (0, -.06, 0), (1, 0, 0), .026, .026, m); pipe([(0, -.90), (.036, -.82), (.016, -.72)], m, 5)
@part
def head():                                                                                 # fills the corners over one light, 1 wide (x) and .20 high, so that it ends in an arch
    m = IRON(); q = [(.5 * cos(PI * i / 4), .20 * sin(PI * i / 4)) for i in range(5)]
    for s in (-1, 1): c = (s * .5, .20); l = [(s * abs(x), y) for x, y in q[:3]]; [both([(*c, 0), (*a, 0), (*b, 0)], (0, 0, 1), m) for a, b in zip(l, l[1:])]
@part
def bar_(): prof([(.5, 0), (.5, 1), (-.5, 1), (-.5, 0), (.5, 0)][::1], IRON())                # 1 x 1 x 1, y from 0: for everything straight
@part
def thin(): prof([(.5, 0), (0, 1), (-.5, 0), (.5, 0)], IRON())                               # the same with three sides, a glazing bar
@part
def eave(): prof([(.03, -.07), (.075, -.07), (.085, -.02), (.135, .03), (.135, .075), (.115, .075), (.09, .01), (.03, .0), (-.055, .0), (-.055, -.07), (.03, -.07)], IRON())      # beam and gutter along the sides, y 0 is 2.4 over the floor
@part
def beam(): prof([(-.055, -.07), (.055, -.07), (.055, .0), (.085, .025), (.085, .06), (-.055, .06), (-.055, -.07)], IRON())      # the same across the ends
@part
def fringe():                                                                               # teeth of cast iron under the gutter: 8 a metre
    m = IRON('#f2f2f2')
    both([(-.5, -.02, 0), (.5, -.02, 0), (.5, -.085, 0), (-.5, -.085, 0)], (0, 0, 1), m)
    for i in range(8): a, b = -.5 + i / 8, -.5 + (i + 1) / 8; both([(a + .012, -.085, 0), ((a + b) / 2, -.155, 0), (b - .012, -.085, 0)], (0, 0, 1), m)
@part
def ridge(): prof([(.085, -.055), (.095, -.005), (.035, .035), (-.035, .035), (-.095, -.005), (-.085, -.055), (.085, -.055)], IRON())
@part
def crest():                                                                                # .611 of the row on the ridge, along x: a finial and two bows, one in the other
    m = IRON(); pipe([(.010, .03), (.036, .125), (.012, .18), (.026, .22), (0, .36)], m, 4); halo((.3055, .03, 0), .148, .185, m, 0, PI, 4)
@part
def spire(): pipe([(.050, -.30), (.050, .03), (.022, .08), (.075, .17), (.024, .25), (.022, .33), (.050, .385), (.016, .44), (0, .72)], IRON(), 6)      # at both ends of the ridge
@part
def urn(): blk(-.085, .085, .0, .10, -.085, .085, IRON(), 'xXzZY'); pipe([(.030, .10), (.026, .15), (.070, .22), (.072, .26), (.030, .32), (0, .42)], IRON(), 6)      # on the four corners
@part
def verge():                                                                                # the edge of the roof in front: 3.99 long (x, from the gutter up to the ridge), its teeth hang straight down
    m = IRON(); L = 3.99; blk(0, L, -.05, .075, -.016, .016, m, 'yYzZ'); n = 12; t = math.atan2(1.5, 3.7); d = lambda x, y: (x - y * math.sin(t), y * math.cos(t) - .05)
    for i in range(n): a, b = L * i / n, L * (i + 1) / n; both([(a, -.049, 0), (*d(a + .05, -.02), 0), (*d((a + b) / 2, -.13), 0), (*d(b - .05, -.02), 0), (b, -.049, 0)], (0, 0, 1), m)
@part
def arch():                                                                                 # the name stands on it: half a ring .76 to 1.10, y 0 its middle, and the fan below
    m = IRON(); halo((0, 0, 0), .775, 1.085, BAND(), 0, PI, 10, t=.030)
    for r0, r1 in ((.735, .790), (1.070, 1.125)): halo((0, 0, 0), r0, r1, m, 0, PI, 10, t=.062)
    halo((0, 0, 0), .0, .15, m, 0, PI, 6, t=.05); halo((0, 0, 0), .40, .428, m, 0, PI, 8)
    for i in range(1, 6): a = PI * i / 6; stick((.14 * cos(a), .14 * sin(a), 0), (.75 * cos(a), .75 * sin(a), 0), (0, 0, 1), .030, .022, m, 3)
    for s in (-1, 1): blk(min(s * .74, s * 1.12), max(s * .74, s * 1.12), -.07, .0, -.05, .05, m, 'xXyzZ')
@part
def doorhead():                                                                             # over the door, .99 wide, .30 high, .08 deep: a panel with three rings
    m = IRON(); blk(-.495, .495, 0, .30, -.040, .040, IRON('#dcdcdc'), 'yzZ')
    for x in (-.30, 0, .30):
        for z in (-.046, .046): halo((x, .150, z), .060, .092, m, n=7, sides=(1 if z > 0 else -1,))
    for z in (-.05, .05): prof([(z - .012, .0), (z + .012, .0), (z + .012, .035), (z - .012, .035)], m, -.495, .495)
@part
def vent():                                                                                 # one of the flaps in the roof: hangs at the ridge (x 0), .815 wide (z), .78 long, glass apart
    m = IRON()
    for s in (-1, 1): stick((0, 0, s * .39), (.78, 0, s * .39), (0, 0, 1), .040, .030, m)
    stick((0, 0, 0), (.78, 0, 0), (0, 0, 1), .022, .022, m, 3); stick((.76, 0, -.41), (.76, 0, .41), (1, 0, 0), .045, .030, m); stick((.01, 0, -.41), (.01, 0, .41), (1, 0, 0), .035, .030, m)
@part
def stay(): stick((0, 0, 0), (0, 1, 0), (1, 0, 0), .016, .020, ZINC('#6e645a'), 3)            # holds it open: 1 long
@part
def rose():                                                                                 # a wheel of iron for the gable at the back
    m = IRON(); halo((0, 0, 0), .40, .45, m, n=9, t=.03); halo((0, 0, 0), .0, .09, m, n=6)
    for i in range(6): a = PI * i / 3; stick((.08 * cos(a), .08 * sin(a), 0), (.41 * cos(a), .41 * sin(a), 0), (0, 0, 1), .024, .022, m, 3)

# ------------------------------------------------------------------ what is not iron
@part
def plinth():                                                                               # brick under the glass: 1 wide, .6 high, .1 deep, a sill of stone with a slope
    blk(-.5, .5, -.05, .535, -.050, .050, BRICK(), 'xXzZ'); prof([(.050, .535), (.082, .535), (.082, .562), (.030, .600), (-.030, .600), (-.070, .535)], STONE('#c9c0ac'))
@part
def slab():                                                                                 # the edge of the floor outside: 1 wide, y 0 its top
    prof([(.10, -.45), (.10, -.012), (.088, 0), (-.03, 0)], STONE())
def soil(x, z, y, h, nx, nz, seed):
    """wet earth heaped up in rows, x wide and z long"""
    R = random.Random(seed); P, N, I = [], [], []; f = lambda i, j: y + (0 if i in (0, nx) or j in (0, nz) else h * (.35 + .65 * (i % 2 if nx > 3 else 1)) + R.uniform(-.006, .006)); G = [[v3((-x / 2 + x * i / nx, f(i, j), -z / 2 + z * j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz + 1):
        for i in range(nx + 1): a = G[j][min(i + 1, nx)] - G[j][max(i - 1, 0)]; b = G[min(j + 1, nz)][i] - G[max(j - 1, 0)][i]; P.append(tuple(G[j][i])); N.append(tuple(unit(np.cross(b, a))))
    for j in range(nz):
        for i in range(nx): o = j * (nx + 1) + i; I += [o, o + nx + 1, o + nx + 2, o, o + nx + 2, o + 1]
    K._raw(P, N, I, M('plain', '#ffffff', 'soil'))
@part
def bedbrick():                                                                             # 1.5 x .5 x 2.6, a rim of boards on brick. Its rim is as high as the box one bumps into, the earth a little lower
    blk(-.75, .75, 0, .445, -1.30, 1.30, BRICK('#e2e2e2'), 'xXzZ'); w, t = WOOD(), .055
    for s in (-1, 1): a, b = sorted((s * (.765), s * (.765 - .115))); blk(a, b, .445, .445 + t, -1.315, 1.315, w, 'xXyYzZ'); a, b = sorted((s * 1.315, s * (1.315 - .115))); blk(-.65, .65, .445, .445 + t, a, b, w, 'yYzZ')
    soil(1.30, 2.40, .462, .030, 5, 8, 3)
@part
def bedboard():                                                                             # the same of boards between stakes
    w = WOOD('#e9e9e9')
    for i in range(3):
        y0, y1, o = .0 + i * .166, .160 + i * .166, (.0, .010, .004)[i]; blk(-.735 - o, .735 + o, y0, y1, -1.285 - o, 1.285 + o, WOOD(('#e2e2e2', '#ffffff', '#f2f2f2')[i]), 'xXzZ')
        for s in (-1, 1): a, b = sorted((s * (.735 + o), s * .695)); quads([([(a, y1, -1.285 - o), (b, y1, -1.285 - o), (b, y1, 1.285 + o), (a, y1, 1.285 + o)], (0, 1, 0))], w); a, b = sorted((s * (1.285 + o), s * 1.245)); quads([([(-.695, y1, a), (.695, y1, a), (.695, y1, b), (-.695, y1, b)], (0, 1, 0))], w)
    for s in (-1, 1): quads([([(s * .695, .46, -1.245), (s * .695, .46, 1.245), (s * .695, .492, 1.245), (s * .695, .492, -1.245)], (-s, 0, 0)), ([(-.695, .46, s * 1.245), (.695, .46, s * 1.245), (.695, .492, s * 1.245), (-.695, .492, s * 1.245)], (0, 0, -s))], w)
    for x in (-.77, .77):
        for z in (-.72, .72): blk(x - .025, x + .025, 0, .47, z - .04, z + .04, WOOD('#c4c4c4'), 'xXYzZ')
    soil(1.39, 2.49, .458, .034, 5, 8, 7)
@part
def trellis():                                                                              # over a bed of beans: two poles, a rod between them, strings are with the beans
    w = WOOD('#d8d8d8')
    for z in (-1.15, 1.15): stick((.10, .44, z), (.10, 2.02, z), (1, 0, 0), .035, .035, w)
    stick((.10, 1.985, -1.24), (.10, 1.985, 1.24), (0, 1, 0), .030, .030, w)
@part
def spray():                                                                                # one metre of the pipe under the ridge, y 0 its middle, a sprinkler head in the middle
    z = ZINC(); pipe([(.022, -.5), (.022, .5)], z, 6, ax='x')
@part
def sprinkler(): z = ZINC('#b9a877'); pipe([(.014, -.02), (.016, -.11), (.050, -.150), (0, -.158)], z, 5); stick((0, .02, 0), (0, .26, 0), (1, 0, 0), .010, .010, ZINC('#6e645a'), 3)
@part
def riser():                                                                                # up the wall from the tap to the ridge pipe: y 0 the floor, z 0 the iron it is tied to
    z = ZINC(); pipe([(.022, .0), (.022, 2.30)], z, 6, (0, .05))
    for y in (.75, 1.45, 2.20): blk(-.045, .045, y - .012, y + .012, 0, .078, ZINC('#7a746a'), 'xXyYZ')
    pipe([(.038, 1.02), (.038, 1.13)], ZINC('#b9a877'), 6, (0, .05)); ring(.065, .008, (0, 1.075, .145), M('sheet', '#9c3a2a'), 'z', seg=10, n=4); pipe([(.009, -.145), (.009, -.08)], ZINC('#b9a877'), 4, (0, -1.075), ax='z')
@part
def downpipe():                                                                             # out of the gutter into the water butt: x .0 the gutter, 1.0 further out the butt
    m = IRON('#d5d5d5'); tube([(0, .02, 0), (0, -.10, 0), (.16, -.28, .02), (.72, -.62, .22), (.86, -.80, .28), (.86, -1.34, .28)], .036, m, seg=6, res=1); pipe([(.055, .0), (.040, -.10)], m, 6)
@part
def growlamp():                                                                             # y 0: under its hood, where the light comes from
    h = M('sheet', '#3f4a42'); prof([(-.15, -.035), (-.085, .055), (.085, .055), (.15, -.035)], h, -.32, .32); quads([([(s * .32, -.035, -.15), (s * .32, .055, -.085), (s * .32, .055, .085), (s * .32, -.035, .15)], (s, 0, 0)) for s in (-1, 1)], h)
    prof([(.148, -.035), (.083, .050), (-.083, .050), (-.148, -.035)], M('plain', '#e6dfe8'), -.315, .315); pipe([(.045, .050), (.045, .0), (.03, -.01)], M('plain', '#2b2826'), 6); blk(-.09, .09, .055, .105, -.05, .05, M('sheet', '#33302e'), 'xXYzZ')
    for s in (-1, 1): stick((s * .24, .05, 0), (s * .03, .82, 0), (0, 0, 1), .010, .010, ZINC('#6e645a'), 3)
@part
def bench():                                                                                # the potting bench in the work room: 1.5 x .86 x .55 (z 0 its middle, front +z), pillars of brick, thick boards, a rim at the back
    for x in (-.62, .62): blk(x - .11, x + .11, 0, .80, -.25, .235, BRICK('#e2e2e2'), 'xXZ')
    for i in range(3): z = -.275 + i * .1835; blk(-.75, .75, .80, .86, z + .003, z + .1805, WOOD(('#f4f4f4', '#dcdcdc', '#ffffff')[i]), 'xXyYzZ')
    for i in range(3): z = -.22 + i * .15; blk(-.51, .51, .22, .245, z, z + .12, WOOD('#b8b8b8'), 'yYZ')
    blk(-.75, .75, .86, 1.00, -.275, -.255, WOOD('#d0d0d0'), 'xXYZ')

# ------------------------------------------------------------------ plants: y 0 the earth, nothing below it but the end of a stalk
@part
def tomato():
    R = random.Random(5); stick((.03, -.03, 0), (.03, 1.42, .02), (1, 0, 0), .022, .022, WOOD('#d8c8a0'), 3); stick((0, -.03, .02), (.02, .70, -.01), (1, 0, 0), .018, .018, STALK(), 3); stick((.02, .70, -.01), (.0, 1.40, .02), (1, 0, 0), .014, .014, STALK(), 3)
    for i in range(9):
        a, y = i * 2.4, .17 + i * .138; l = (.36 - .10 * i / 8) * R.uniform(.9, 1.1); u = v3((cos(a), 0, sin(a))); p = v3((0, y, 0)) + u * .02; q = p + u * l * .5 + v3((0, .05, 0)); c = (LO, MID, HI)[min(2, i // 3)]
        blade(q - v3((0, .004, 0)) - u * .06, a, l * .78, .16, .02, .13, GREEN(c), deep=0); [blade(q - u * .02, a + s * 1.25, l * .50, .115, .02, .09, GREEN((MID, HI)[i % 2]), deep=0) for s in (-1, 1)]
    for a, y, r, c in ((.4, .52, .038, '#ffffff'), (.9, .45, .032, '#ffffff'), (3.4, .78, .034, '#d8e88a')): pipe([(0, y - r * .9), (r * .95, y - r * .25), (r * .75, y + r * .6), (0, y + r * .8)], FRUIT(c), 5, (.11 * cos(a), .11 * sin(a)))
@part
def bean():
    R = random.Random(8); stick((.012, .30, .004), (0, 1.52, 0), (1, 0, 0), .008, .008, M('plain', '#b3a27c'), 3); P = [(.022 * cos(y * 9), y, .022 * sin(y * 9)) for y in (-.03, .45, .9, 1.36)]
    for a, b in zip(P, P[1:]): stick(a, b, (1, 0, 0), .012, .012, STALK(), 3)
    for i in range(17): a, y = i * 2.4 + R.uniform(-.3, .3), .08 + i * .085; l = R.uniform(.17, .24) * (1.1 - .25 * i / 16); blade((.02 * cos(a), y, .02 * sin(a)), a, l, l * .88, .035, .11, GREEN((LO, MID, HI, MID)[i % 4]), k=.5, deep=0)
    for a, y in ((1.0, .62), (2.9, .85), (5.2, .50)): x, z = .07 * cos(a), .07 * sin(a); stick((x, y, z), (x * 1.25, y - .15, z * 1.25), (1, 0, 0), .014, .010, FRUIT('#ffffff'), 3)
def big(n, l, w, h, mats, seed, stalk=.4, droop=.5):
    """a clump of large leaves on stalks of their own"""
    R = random.Random(seed)
    for i in range(n):
        a = i * 2.4 + R.uniform(-.2, .2); k = (.62 + .38 * (i / (n - 1))) if n > 1 else 1; out = 1.15 - .55 * i / max(1, n - 1); u = v3((cos(a), 0, sin(a))); s = v3((-sin(a), 0, cos(a))); H = h * k; r = l * out * .5; p = u * r * .45 + v3((0, H * stalk, 0)); L = l * (.85 + .25 * R.random()); W = w * (.85 + .3 * R.random())
        stick(u * .02 - v3((0, .03, 0)), p, s, .020, .014, STALK(), 3); q = p + u * L * .34 * out + v3((0, H * .34, 0)); t = p + u * L * .72 * out + v3((0, H * .36 - droop * .12, 0)); e = p + u * L * out + v3((0, H * .24 - droop * .30, 0))
        leaf([(p, (0, 0, 0), 0), (q, tuple(s * W / 2), W * .13), (t, tuple(s * W * .40), W * .10), (e, (0, 0, 0), 0)], mats[i % len(mats)])
@part
def chard(): big(8, .46, .24, .62, [GREEN(LO), GREEN(MID), GREEN(HI)], 4)
@part
def gourd(): big(7, .50, .40, .44, [GREEN(MID), GREEN(HI), GREEN(LO)], 9, .55, .55)
@part
def dry():                                                                                  # what is left of one nobody watered
    R = random.Random(3); stick((.02, -.03, 0), (.05, .95, .03), (1, 0, 0), .020, .020, WOOD('#c8b890'), 3); stick((0, -.03, 0), (.04, .74, -.03), (1, 0, 0), .014, .014, STALK('#c0b090'), 3)
    for i in range(7): a = i * 2.4; l = R.uniform(.16, .26); y = .12 + i * .085; blade((.02 * cos(a), y, .02 * sin(a)), a, l, .07, .015, l * R.uniform(.7, 1.2), GREEN((MID, HI, LO)[i % 3]), k=.4, deep=0)
@part
def tuft():
    for i in range(7): a = i * 2.4; blade((.015 * cos(a), -.01, .015 * sin(a)), a, .10 + .02 * (i % 3), .030, .13 + .03 * (i % 4), .05, GREEN((HI, MID, LO)[i % 3]), k=.55, deep=0)
@part
def vine():                                                                                 # 1.22 m of a plant that runs along under the roof (x), hangs down some 30 cm
    R = random.Random(12); P = [(-.61 + 1.22 * i / 2, (.0, -.02, .0)[i], (.0, .03, .0)[i]) for i in range(3)]; [stick(a, b, (0, 1, 0), .022, .022, STALK('#a08a68'), 3) for a, b in zip(P, P[1:])]
    for i in range(21): x = -.60 + 1.2 * (i + .5) / 21; a = i * 2.4 + R.uniform(-.4, .4); l = R.uniform(.15, .24); blade((x, .02 - .10 * (i % 4), .02 * sin(a)), a, l, l * .95, .03, .12, GREEN((LO, MID, HI, MID, HI)[i % 5]), k=.45, deep=0)
@part
def ivy():                                                                                  # on a wall, 1 wide and 2.1 high, seen from +z
    R = random.Random(21); P, N, I = [], [], []; cols = {}
    for s, w in ((-.22, .9), (.12, 1.), (.34, .6)): L = [(s + .08 * sin(y * 3 + s * 9), y * w, .012) for y in (-.02, .7, 1.4, 2.05)]; [stick(p, q, (1, 0, 0), .020, .016, STALK('#8a7458'), 3) for p, q in zip(L, L[1:])]
    for i in range(56):
        y = 2.1 * (i + .5) / 56; x = (R.uniform(-.48, .48)) * (1 - .45 * abs(y / 2.1 - .45)); l = R.uniform(.13, .20); a = R.uniform(-.9, .9); c, s = cos(a), sin(a); z = .025 + .0045 * (i * 7 % 16); f = lambda u, v, d: (x + u * c - v * s, y + u * s + v * c, z + d); n = unit(v3((c * .1, .55, .8)))
        m = GREEN((LO, MID, HI, MID)[i % 4]); A, B, C, D = f(0, l * .45, -.015), f(-l * .5, l * .05, .01), f(0, -l * .55, .02), f(l * .5, l * .05, .01); quads([([A, B, C], n), ([A, C, D], unit(n + v3((.25, 0, 0))))], m)
@part
def pumpkin():                                                                              # the heavy one that grew on the floor: .9 across, .72 high with its stalk
    n, lobes, P, N, I = 20, 10, [], [], []; rows = [(-.02, .18), (.07, .36), (.24, .45), (.42, .40), (.54, .24), (.53, .08)]
    for y, r in rows:
        for i in range(n + 1): a = TAU * i / n; k = 1 if i % 2 else .88; P.append((r * k * cos(a), y * (1 if i % 2 or y < .4 else .965), r * k * sin(a)))
    G = np.array(P).reshape(len(rows), n + 1, 3)
    for j in range(len(rows)):
        for i in range(n + 1): u = G[j][(i + 1) % n] - G[j][(i - 1) % n]; v = G[min(j + 1, len(rows) - 1)][i] - G[max(j - 1, 0)][i]; N.append(tuple(unit(np.cross(v, u))))
    for j in range(len(rows) - 1):
        for i in range(n): o = j * (n + 1) + i; I += [o, o + n + 1, o + n + 2, o, o + n + 2, o + 1]
    K._raw(P, N, I, FRUIT()); pipe([(.05, .50), (.028, .58), (.034, .70)], STALK('#b8a878'), 5); quads([([(.034 * cos(TAU * i / 5), .70, .034 * sin(TAU * i / 5)) for i in range(5)], (0, 1, 0))], STALK('#b8a878'))

run('greenhouse')
