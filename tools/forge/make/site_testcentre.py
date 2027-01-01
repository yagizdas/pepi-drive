"""The driving test centre (src/art/testcentre.js puts them up): enamel panels, the front of the roof with its board, the L, canopy, traffic light, counter, rail, blackboard. Long things are one metre along x and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, BARE, DARK, ENAMEL, LINE, EDGE, WOOD, SLAB, BLACK, RED, TAR = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('bare', '#dcdcd6'), ('steel', '#3a3c3d'), ('sheet', '#ffffff', 'enamel'), ('plain', '#ffffff', 'line'), ('bare', '#ffffff', 'edge'), ('wood', '#ffffff', 'wood'), ('concrete', '#ffffff', 'slab'), ('steel', '#26282a'), ('sheet', '#ffffff', 'red'), ('plastic', '#ffffff', 'tar'))]      # made when a part asks for them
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


def slab(pts, z0, z1, mat, side=None, back=True):
    """a flat plate with the outline [(x, y), ...] against the clock, its face at z1"""
    n = len(pts); m = side or mat; quads([([(x, y, z1) for x, y in pts], (0, 0, 1))] + ([([(x, y, z0) for x, y in pts], (0, 0, -1))] if back else []), mat); quads([([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (b[1] - a[1], a[0] - b[0], 0)) for a, b in zip(pts, pts[1:] + pts[:1])], m)
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------------------------------------------------------------- the front wall: z 0 its face
@part
def panel():                                                            # enamelled steel, 1 x 1, y 0 its lower edge: a cushion with a pressed rim
    a, b = rect(-.487, .487, .018, .982), rect(-.465, .465, .05, .95); z0, z1 = .010, .028; quads([([(*p, z1) for p in b], (0, 0, 1))] + [([(*a[i], z0), (*a[(i + 1) % 4], z0), (*b[(i + 1) % 4], z1), (*b[i], z1)], n) for i, n in enumerate(((0, -1, 2), (1, 0, 2), (0, 1, 2), (-1, 0, 2)))], ENAMEL)
@part
def panelback(): quads([([(x, y, .010) for x, y in rect(-.5, .5, 0, 1)], (0, 0, 1))], M('bare', '#8f9190'))      # what one sees between them
@part
def panelcap(): prof([(.006, -.006), (.036, -.006), (.036, .016), (0, .026)], BARE)
@part
def panelend(): blk(-.014, .014, 0, 1, 0, .034, BARE, 'xXZ')                # an upright strip, 1 high


# ---------------------------------------------------------------- the edge of the roof: solid .66 high, .1 deep, y 0 its foot
@part
def fascia():
    prof([(-.05, .085), (-.05, 0), (.05, 0), (.05, .085)], ENAMEL); prof([(.05, .085), (.058, .085), (.058, .100), (.05, .100)], BARE); prof([(.05, .100), (.05, .585)], LINE); prof([(.05, .585), (.068, .585), (.068, .66), (-.068, .668), (-.068, .585), (-.05, .585)], EDGE); prof([(-.05, .585), (-.05, .085)], LINE)
@part
def fasciaend(): blk(-.006, .006, 0, .59, -.05, .058, LINE, 'XzZy'); blk(-.008, .010, .585, .668, -.070, .070, EDGE, 'XzZyY')      # closes it on the right
@part
def signboard():                                                       # the board of a road sign, 6.6 x .96, its middle at 0, its back at z 0. Two rails hold it
    o = round_rect(6.6, .96, .15, 3); slab(o, .030, .062, M('sheet', '#ffffff', 'enamel'), BARE)
    for y in (-.27, .27): blk(-3.1, 3.1, y - .03, y + .03, 0, .030, STEEL, 'yY')
@part
def lplate():                                                          # solid 1.7 x 2.2 x .12, y 0 the roof: a white square in a red frame, a red L on both faces, two legs with struts to the back
    w, y0, y1 = .85, .50, 2.20; f = .11; white = M('plain', '#ffffff', 'line')
    blk(-w, w, y0, y1, -.030, .030, RED, 'xXyY'); q = []
    for z in (-1, 1):
        quads([([(x, y, z * .022) for x, y in rect(-w + f, w - f, y0 + f, y1 - f)], (0, 0, z))], white)
        for a, b, c, d in ((-w, w, y0, y0 + f), (-w, w, y1 - f, y1), (-w, -w + f, y0 + f, y1 - f), (w - f, w, y0 + f, y1 - f)): quads([([(x, y, z * .030) for x, y in rect(a, b, c, d)], (0, 0, z))], RED)
        a = [(-.40, .76), (.44, .76), (.44, 1.03), (-.10, 1.03), (-.10, 1.94), (-.40, 1.94)]; a = a if z > 0 else [(-x, y) for x, y in a[::-1]]
        quads([([(x, y, z * .046) for x, y in p], (0, 0, z)) for p in ([a[0], a[1], a[2], a[3]], [a[0], a[3], a[4], a[5]])] if z > 0 else [([(x, y, z * .046) for x, y in p], (0, 0, z)) for p in ([a[5], a[4], a[3], a[2]], [a[5], a[2], a[1], a[0]])], RED)
        quads([([(*p, z * .02), (*k, z * .02), (*k, z * .046), (*p, z * .046)], (k[1] - p[1], p[0] - k[0], 0)) for p, k in zip(a, a[1:] + a[:1])], M('sheet', '#b8b8b8', 'red'))
    for s in (-1, 1): x = s * .55; blk(x - .035, x + .035, 0, 2.05, -.095, -.030, STEEL, 'xXzY'); blk(x - .09, x + .09, 0, .014, -.14, .06, STEEL, 'xXYzZ'); stick((x, .02, -.80), (x, 1.25, -.075), (1, 0, 0), .05, .05, STEEL); blk(x - .07, x + .07, 0, .012, -.88, -.72, STEEL, 'xXYzZ')
@part
def canopy():                                                          # a quarter of the roof before the door: 2.96 wide, z 0 (the roof) to 1.55, y 0 its underside, .16 thick
    L = 1.48; quads([([(-L, 0, 0), (L, 0, 0), (L, 0, 1.55), (-L, 0, 1.55)], (0, -1, 0))], M('sheet', '#ffffff', 'soffit')); quads([([(-L, .165, 0), (L, .165, 0), (L, .165, 1.55), (-L, .165, 1.55)], (0, 1, 0))], M('concrete', '#ffffff', 'gravel'))
    for x in (-.74, .74): quads([([(x - .008, -.004, 0), (x + .008, -.004, 0), (x + .008, -.004, 1.55), (x - .008, -.004, 1.55)], (0, -1, 0))], M('plain', '#4a4a46'))
    blk(-.022, .022, -.065, 0, 0, 1.30, STEEL, 'xXy'); blk(-L, L, -.09, 0, 1.30, 1.38, STEEL, 'yzZ')      # a joist, the beam on the posts
@part
def canopyend(): quads([([(0, 0, 0), (0, 0, 1.55), (0, .165, 1.55), (0, .165, 0)], (1, 0, 0))], LINE); blk(0, .012, .10, .175, 0, 1.55, EDGE, 'XyYZz')      # on its right
@part
def post():                                                            # solid .07 x 2.82 x .07, y 0 the slab: a thin tube of steel with a foot and a shoe
    c = .030; blk(-c, c, .012, 2.73, -c, c, LINE, 'xXzZ'); blk(-.065, .065, 0, .012, -.065, .065, STEEL, 'xXYzZ'); blk(-.036, .036, .012, .22, -.036, .036, ENAMEL, 'xXYzZ'); blk(-.09, .09, 2.70, 2.73, -.04, .04, STEEL, 'xXyzZ')
@part
def walk():                                                            # a quarter of the slab: 2.96 wide, 2 deep, top .1. Four fields, one of them lower by a hair
    L = 1.48; quads([([(-L, .088, -1), (L, .088, -1), (L, .088, .97), (-L, .088, .97)], (0, 1, 0))], M('plain', '#221d18')); g = .007
    for i, (a, t, h) in enumerate(((-L, 1, .1), (0, .90, .098))):
        for b, d, k in ((-1, .02, 0), (.02, .97, 1)): quads([([(a + g, h, b + g), (a + L - g, h, b + g), (a + L - g, h, d - g), (a + g, h, d - g)], (0, 1, 0))], M('concrete', shade('#ffffff', t * (.95 if k ^ i else 1)), 'slab'))
        quads([([(a, .1, .97 - g), (a + L, .1, .97 - g), (a + L, .07, 1), (a, .07, 1)], (0, 1, 1)), ([(a, .07, 1), (a + L, .07, 1), (a + L, -.3, 1), (a, -.3, 1)], (0, 0, 1))], M('concrete', shade('#ffffff', t * .86), 'slab'))
@part
def walkend(): quads([([(0, -.3, -1), (0, -.3, 1), (0, .07, 1), (0, .1, .97), (0, .1, -1)], (1, 0, 0))], M('concrete', '#dcdcdc', 'slab'))
@part
def roofbox():                                                          # air for the rooms, on the roof: a low hood with slits
    blk(-.62, .62, .06, .62, -.20, .20, STEEL, 'xXYzZ'); blk(-.67, .67, .62, .67, -.25, .25, STEEL, 'xXyYzZ')
    for x in (-.5, .5): blk(x - .04, x + .04, 0, .06, -.2, .2, DARK, 'xXzZ')
    for z in (-1, 1):
        for i in range(4): y = .14 + i * .11; quads([([(-.52, y, z * .205), (.52, y, z * .205), (.52, y + .06, z * .205), (-.52, y + .06, z * .205)], (0, 0, z))], M('plain', '#1b1a18'))


# ---------------------------------------------------------------- the traffic light. Pole: y 0 the ground, it ends in the box. Box: solid .36 x .95 x .26, y 0 its foot
@part
def pole():
    for i in range(7): pipe([(.048, .02 + i * .2857), (.048, .02 + (i + 1) * .2857)], M('steel', '#ffffff' if i % 2 else '#2b2c2c', 'line' if i % 2 else None), 8)
    pipe([(.10, .0), (.10, .03), (.056, .09)], STEEL, 8); blk(-.19, .19, -.2, .03, -.19, .19, M('concrete', '#a59c8c'), 'xXYzZ')
@part
def head():
    blk(-.145, .145, .02, .93, -.11, .10, BLACK, 'xXyYzZ'); o = round_rect(.46, 1.08, .09, 2); slab([(x, y + .475) for x, y in o], .098, .108, M('steel', '#26282a'), LINE); i = round_rect(.43, 1.05, .08, 2); quads([([(x, y + .475, .1095) for x, y in o], (0, 0, 1))], LINE); quads([([(x, y + .475, .1115) for x, y in i], (0, 0, 1))], BLACK)
    for k, (y, m) in enumerate(((.18, M('plastic', '#1d4a2c')), (.475, M('plastic', '#6a4a12')), (.77, M('glow', '#ff4b32')))):
        n = 12; c = [(.088 * cos(TAU * j / n), y + .088 * sin(TAU * j / n), .118) for j in range(n)]; quads([(c, (0, 0, 1))], m)
        P, r, z0 = [], .102, .1115; a = [PI * (-.12 + 1.24 * j / 8) for j in range(9)]      # a hood over it, open below
        for p, q in zip(a, a[1:]):
            e = lambda t: .30 if .25 * PI < t < .75 * PI else .24
            for s in (1, -1): quads([([(r * cos(p), y + r * sin(p), z0), (r * cos(q), y + r * sin(q), z0), (r * cos(q), y + r * sin(q), e(q)), (r * cos(p), y + r * sin(p), e(p))], (s * cos(p), s * sin(p), 0))], BLACK)


# ---------------------------------------------------------------- in the hall: counter, its window, the rail
@part
def counter():                                                         # solid 2.5 x 1.14 x .05 before two cabinets: wood in five fields, a strip of enamel, a ledge to write on
    blk(-1.25, 1.25, .0, .10, -.025, .012, DARK, 'xXZ'); blk(-1.25, 1.25, .10, 1.14, -.025, .020, M('wood', '#8a8a8a', 'wood'), 'xXZY')
    for i in range(5): x = -1.25 + i * .5; blk(x + .012, x + .488, .115, .86, .020, .034, M('wood', shade('#ffffff', (1, .88, .96, .84, .94)[i]), 'wood'), 'xXyYZ')
    blk(-1.25, 1.25, .875, 1.03, .020, .030, ENAMEL, 'XxyYZ'); blk(-1.27, 1.27, 1.085, 1.115, -.025, .19, WOOD, 'xXyYZ'); blk(-1.27, 1.27, 1.082, 1.118, .19, .198, BARE, 'xXyYZ')
    for x in (-.9, 0, .9): quads([([(x + s * .012, 1.085, .020), (x + s * .012, 1.085, .15), (x + s * .012, .93, .020)], (s, 0, 0)) for s in (-1, 1)], STEEL)
@part
def screen():                                                          # solid 1.24 x .80 x .05 on it: a frame, panes, a gap at the bottom to push papers through, a shelf of brass
    w, h, t = .62, .80, .022; g = .17; a = .20
    for x0, x1, y0, y1 in ((-w, -w + .035, 0, h), (w - .035, w, 0, h), (-w + .035, w - .035, h - .035, h), (-w + .035, -a, g, g + .025), (a, w - .035, g, g + .025), (-a - .025, -a, 0, g), (a, a + .025, 0, g), (-a, a, g, g + .025)): blk(x0, x1, y0, y1, -t, t, M('bare', '#ffffff', 'edge'), 'xXyYzZ')
    for x0, x1, y0, y1 in ((-w + .035, w - .035, g + .025, h - .035), (-w + .035, -a - .025, 0, g), (a + .025, w - .035, 0, g)): quads([([(x, y, 0) for x, y in rect(x0, x1, y0, y1)], (0, 0, 1))], M('glass', '#c6dcd8'))
    blk(-a, a, 0, .010, -.10, .025, M('bare', '#c9a45a'), 'xXYzZ')
@part
def rail():                                                            # solid 1.9 x .95 x .06, y 0 the floor: two tubes on three legs
    for y, r in ((.925, .024), (.52, .016)): prof([(r * cos(TAU * i / 6), y + r * sin(TAU * i / 6)) for i in range(6)][::-1], M('steel', '#ffffff', 'edge' if r > .02 else 'enamel'), -.93, .93, close=True, ends=(-1, 1))
    for x in (-.88, 0, .88): pipe([(.020, .008), (.020, .91)], BARE, 6, (x, 0)); pipe([(.072, 0), (.072, .008), (.022, .020)], STEEL, 8, (x, 0))
@part
def slate():                                                           # one half of a blackboard, 1.38 x 1.24, y 0 its lower edge: wood round it, a ledge for the chalk
    w, h, f = .69, 1.24, .045; quads([([(x, y, .014) for x, y in rect(-w + f, w - f, f, h - f)], (0, 0, 1))], M('plain', '#26382f'))
    for x0, x1, y0, y1 in ((-w, -w + f, 0, h), (w - f, w, 0, h), (-w + f, w - f, 0, f), (-w + f, w - f, h - f, h)): blk(x0, x1, y0, y1, 0, .030, WOOD, 'xXyYZ')
    blk(-w, w, -.018, 0, 0, .075, WOOD, 'xXyYZ')
    for x, l, c in ((-.3, .07, '#e9e6da'), (-.16, .04, '#d9c07a')): blk(x, x + l, 0, .011, .045, .056, M('plain', c), 'xXYzZ')
@part
def ceil():                                                            # acoustic tiles from below, 1 x 7: a white field and its joints
    quads([([(-.5, 0, -3.5), (.5, 0, -3.5), (.5, 0, 3.5), (-.5, 0, 3.5)], (0, -1, 0))], M('plain', '#ffffff', 'board')); m = M('plain', '#77776c')
    quads([([(-.5, -.004, z - .005), (.5, -.004, z - .005), (.5, -.004, z + .005), (-.5, -.004, z + .005)], (0, -1, 0)) for z in [-3.5 + 7 * i / 12 for i in range(1, 12)]] + [([(x - .0025, -.004, -3.5), (x + .0025, -.004, -3.5), (x + .0025, -.004, 3.5), (x - .0025, -.004, 3.5)], (0, -1, 0)) for x in (-.4975, -.25, 0, .25)], m)


# ---------------------------------------------------------------- the driving machine (src/art/simulator.js): coin-operated, 1961. y 0 the floor, one sits at z -.35 and looks along +z. Solids 1.1 x 1.6 x .34 round z .5 and .5 x .5 x .5 round z -.35
def obox(c, a, b, d, mat):
    """a box round c with its three half edges"""
    c, E = v3(c), [v3(a), v3(b), v3(d)]; Q = []
    for i in range(3):
        u, v, w = E[i], E[(i + 1) % 3], E[(i + 2) % 3]
        for s in (-1, 1): Q.append(([c + u * s + v * p + w * q for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], u * s))
    quads(Q, mat)
def rod(a, b, r, mat, n=8, r2=None, ends=()):
    """a round bar from a to b"""
    a, b = v3(a), v3(b); d = unit(b - a); e = unit(np.cross(d, v3((1, 0, 0)) if abs(d[0]) < .9 else v3((0, 1, 0)))); g = np.cross(d, e); r2 = r if r2 is None else r2; P, N, I = [], [], []
    for i in range(n + 1): k = e * cos(TAU * i / n) + g * sin(TAU * i / n); P += [tuple(a + k * r), tuple(b + k * r2)]; N += [tuple(k)] * 2
    for i in range(n): q = i * 2; I += [q, q + 2, q + 3, q, q + 3, q + 1]
    K._raw(P, N, I, mat() if callable(mat) else mat)
    for s in ends: quads([([(a, b)[s] + (e * cos(TAU * i / n) + g * sin(TAU * i / n)) * (r, r2)[s] for i in range(n)], d * (1 if s else -1))], mat)
def ring(c, d, R, r, mat, n=16, m=5):
    """the rim of a wheel round c, its axle along d"""
    c, d = v3(c), unit(v3(d)); e = v3((1, 0, 0)); g = np.cross(d, e); P, N, I = [], [], []
    for i in range(n + 1):
        k = e * cos(TAU * i / n) + g * sin(TAU * i / n)
        for j in range(m + 1): w = k * cos(TAU * j / m) + d * sin(TAU * j / m); P.append(tuple(c + k * R + w * r)); N.append(tuple(w))
    for i in range(n):
        for j in range(m): q = i * (m + 1) + j; u = q + m + 1; I += [q, u, u + 1, q, u + 1, q + 1]
    K._raw(P, N, I, mat() if callable(mat) else mat)
@part
def simulator():
    BLUE, CREAM, VINYL, BLACKP = ENAMEL, M('sheet', '#ffffff', 'cream'), M('plastic', '#ffffff', 'vinyl'), M('plastic', '#1c1c1d'); HOLE = M('plain', '#121110')
    # the lower half: a foot, a body whose desk leans out to the driver
    blk(-.50, .50, 0, .07, .395, .640, DARK); prof([(.36, .60), (.36, .07), (.665, .07), (.665, .90), (.345, .90), (.25, .80), (.25, .70)], BLUE, -.55, .55, close=True, ends=(-1, 1)); blk(-.556, .556, .886, .916, .322, .674, BARE)
    for x in (-1, 1): blk(*sorted((x * .55, x * .557)), .44, .475, .37, .655, BARE, 'yYzZ' + ('X' if x > 0 else 'x'))
    # the upper half: round shoulders, an edge all round
    def arc(d): return [(.55 - d, .91)] + [(.38 + (.17 - d) * cos(PI / 2 * i / 4), 1.43 + (.17 - d) * sin(PI / 2 * i / 4)) for i in range(5)] + [(-.38 - (.17 - d) * sin(PI / 2 * i / 4), 1.43 + (.17 - d) * cos(PI / 2 * i / 4)) for i in range(5)] + [(-.55 + d, .91)]
    R = [(.330, .020, -.85), (.348, 0, -.25), (.652, 0, .25), (.670, .020, .85)]; P, N, I = [], [], []; n = 12
    for z, d, k in R:
        for i, (x, y) in enumerate(arc(d)): a = PI / 2 * (0 if i < 2 else (i - 1) / 4 if i < 6 else 1 + (i - 6) / 4 if i < 11 else 2); h = (1 - k * k) ** .5; P.append((x, y, z)); N.append((cos(a) * h, sin(a) * h, k))
    for j in range(3):
        for i in range(n - 1): q = j * n + i; I += [q, q + 1, q + n + 1, q, q + n + 1, q + n]
    K._raw(P, N, I, CREAM); f = arc(.020); quads([([(x, y, .670) for x, y in f], (0, 0, 1)), ([(x, y, .330) for x, y in f[1:-1]], (0, 0, -1))] + [([(x, y, .330) for x, y in rect(*r)], (0, 0, -1)) for r in ((-.53, .53, .91, 1.02), (-.53, -.43, 1.02, 1.43), (.43, .53, 1.02, 1.43))], CREAM)
    # the screen sits deep in it, a hood over it
    o, s = rect(-.43, .43, 1.02, 1.43), rect(-.40, .40, 1.045, 1.40); quads([([(*o[i], .330), (*o[(i + 1) % 4], .330), (*s[(i + 1) % 4], .452), (*s[i], .452)], m) for i, m in enumerate(((0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0)))] + [([(x, y, .452) for x, y in s], (0, 0, -1))], BLACKP)
    both([(-.45, 1.445, .332), (.45, 1.445, .332), (.45, 1.425, .185), (-.45, 1.425, .185)], (0, 1, 0), BLUE); stick((-.456, 1.425, .185), (.456, 1.425, .185), (0, 0, 1), .018, .014, BARE)
    for x in (-.45, .45): both([(x, 1.01, .332), (x, 1.445, .332), (x, 1.425, .185), (x, 1.01, .290)], (1, 0, 0), BLUE); stick((x, 1.425, .185), (x, 1.01, .290), (0, 0, 1), .018, .014, BARE)
    # where the photo comes out, where the coin goes in and comes back
    blk(-.13, .13, .935, 1.000, .318, .330, BARE, 'xXyYz'); quads([([(x, y, .3165) for x, y in rect(-.10, .10, .962, .978)], (0, 0, -1))], HOLE); blk(-.11, .11, .935, .945, .285, .318, BARE, 'xXyYz')
    blk(-.45, -.29, .24, .56, .345, .36, STEEL, 'xXyYz'); blk(-.42, -.32, .42, .535, .334, .345, BARE, 'xXyYz'); quads([([(x, y, .3325) for x, y in rect(-.374, -.366, .455, .505)], (0, 0, -1)), ([(x, y, .3435) for x, y in rect(-.415, -.325, .275, .355)], (0, 0, -1))], HOLE); blk(-.42, -.32, .262, .280, .305, .345, BARE, 'xXyYz'); rod((-.37, .39, .345), (-.37, .39, .333), .014, BARE, 6, ends=(1,))
    # desk: a dial, two knobs, a key
    u = unit(v3((0, .10, .095))); w = unit(v3((0, .095, -.10))); m = v3((0, .85, .2975))
    for x, r in ((.27, .058),): c = m + v3((x, 0, 0)); rod(c, c + w * .012, r, BARE, 10, r * .94)
    for x in (-.33, -.25): c = m + v3((x, 0, 0)); rod(c, c + w * .024, .017, BLACKP, 6, .013, (1,))
    # column and wheel
    d = unit(v3((0, .155, -.205))); H = v3((0, .905, .055)); rod(v3((0, .748, .262)), H - d * .01, .024, DARK, 8); rod((0, .735, .280), (0, .768, .236), .042, BARE, 8, .030, (1,)); ring(H + d * .012, d, .172, .0125, BLACKP); rod(H - d * .012, H + d * .030, .036, BLACKP, 8, .026, (1,)); e = v3((1, 0, 0)); g = np.cross(d, e); g = g * (1 if g[1] > 0 else -1)
    for k in (e, -e, -g): stick(H + k * .03 + d * .010, H + k * .168 + d * .012, np.cross(d, k), .026, .007, BARE)
    # pedals
    for x, a, b in ((.12, .034, .030), (.0, .034, .030), (-.12, .022, .052)): n_ = unit(v3((0, .55, -.83))); k = unit(v3((0, .83, .55))); c = v3((x, .165, .225)); obox(c, (a, 0, 0), k * b, n_ * .008, BLACKP); stick(c - n_ * .008, (x, .30, .362), (1, 0, 0), .018, .010, STEEL)
    # two rails from the cabinet to under the seat, a plate for the feet, the box with the gear lever
    for x in (-.19, .19): blk(x - .022, x + .022, 0, .045, -.60, .40, STEEL, 'xXyYz'); blk(x - .035, x + .035, 0, .010, -.645, -.60, STEEL, 'xXyYz'); rod((x, .010, -.624), (x, .022, -.624), .013, BARE, 6, ends=(1,))
    blk(-.168, .168, .012, .030, -.59, -.55, STEEL, 'yYzZ'); blk(-.168, .168, .028, .040, -.04, .36, DARK, 'yYz'); blk(-.335, -.212, 0, .26, -.115, .055, BLUE); blk(-.340, -.207, .26, .272, -.120, .060, BARE); rod((-.273, .272, -.03), (-.273, .315, -.035), .040, BLACKP, 8, .014); rod((-.273, .30, -.033), (-.262, .545, -.085), .0085, BARE, 6); rod((-.262, .540, -.084), (-.2605, .562, -.088), .012, RED, 6, .023); rod((-.2605, .562, -.088), (-.2585, .590, -.094), .023, RED, 6, .012, (1,))
    # the seat on its slide
    blk(-.225, .225, .047, .072, -.50, -.18, DARK)
    for x in (-.15, .15):
        for z in (-.46, -.22): stick((x, .07, z), (x, .40, z - .02 if z < -.3 else z + .03), (0, 0, 1), .040, .018, STEEL)
        stick((x, .405, -.53), (x, .78, -.625), (1, 0, 0), .036, .012, STEEL)
    blk(-.20, .20, .395, .412, -.555, -.135, DARK); box((.45, .085, .45), (0, .452, -.345), VINYL, r=.030); box((.43, .36, .075), (0, .745, -.572), VINYL, (-14, 0, 0), r=.030); rod((.17, .38, -.16), (.17, .37, -.08), .007, BARE, 5); rod((.17, .37, -.085), (.17, .367, -.055), .012, RED, 6, ends=(1,))
    # behind: a door to get in by, slits for the lamp's heat
    blk(-.43, .43, .15, .83, .665, .679, M('sheet', '#d2d2d2', 'enamel'), 'xXyYZ'); quads([([(x, y, .6805) for x, y in rect(-.30, .30, .20 + i * .045, .218 + i * .045)], (0, 0, 1)) for i in range(4)] + [([(x, y, .6715) for x, y in rect(-.22, .22, 1.28 + i * .05, 1.300 + i * .05)], (0, 0, 1)) for i in range(4)], HOLE)
    for y in (.25, .70): blk(.425, .455, y - .04, y + .04, .665, .688, STEEL, 'xXyYZ')
    rod((-.37, .49, .679), (-.37, .49, .694), .020, BARE, 6, ends=(1,)); rod((-.44, .11, .665), (-.44, .11, .690), .018, BLACKP, 6, ends=(1,))


run('testcentre')
