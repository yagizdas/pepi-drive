"""The Museum of Petrol (src/art/museum.js puts it up): a small Greek temple that takes itself very seriously. Here is what is round or carved; walls, steps, cornices and floors are flat and made over there"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STONE, GOLD, BRASS, BRONZE, OAK, DARK, VELVET, CORE = [(lambda a: lambda: M(*a))(a) for a in (('concrete', '#ffffff', 'stone'), ('plain', '#ffffff', 'gold'), ('bare', '#ffffff', 'brass'), ('steel', '#ffffff', 'bronze'), ('wood', '#ffffff', 'oak'), ('plain', '#15110d'), ('plain', '#ffffff', 'velvet'), ('concrete', '#c9b79c', 'stone'))]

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
def turned(pts, mat, n=12, at_=(0, 0, 0), soft=True, a0=0., a1=TAU, flat=1.):
    """turned on a lathe: [(radius, y), ...] from below to above, None between two of them: a sharp edge. flat: how deep it is along z"""
    P, N, I = [], [], []; run = [[]]
    for p in pts:
        if p is None: run.append([run[-1][-1]])
        else: run[-1].append(p)
    for r in run:
        k = [unit(v3((b[1] - a[1], a[0] - b[0]))) for a, b in zip(r, r[1:])]; nn = [unit(k[max(0, i - 1)] + k[min(len(k) - 1, i)]) for i in range(len(r))]; o = len(P); m = len(r)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            for (rad, y), q in zip(r, nn): P.append((at_[0] + rad * cos(a), at_[1] + y, at_[2] + rad * sin(a) * flat)); N.append(tuple(unit(v3((q[0] * cos(a), q[1], q[0] * sin(a) / flat)))))
        for i in range(n):
            for j in range(m - 1):
                u = o + i * m + j
                if r[j][0] > 1e-5: I += [u, u + 1, u + m]
                if r[j + 1][0] > 1e-5: I += [u + 1, u + m + 1, u + m]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def snake(pts, rad, mat, n=5, caps=False):
    """a pipe along points that lie in one plane (x, y), its side to the back left out: n faces. rad: a number or one for each point"""
    P, N, I = [], [], []; pts = [v3(p) for p in pts]; m = len(pts); R = rad if isinstance(rad, (list, tuple)) else [rad] * m
    for i, p in enumerate(pts):
        d = unit(pts[min(m - 1, i + 1)] - pts[max(0, i - 1)]); s = unit(v3((-d[1], d[0], 0)))
        for j in range(n + 1): a = PI * (-.12 + 1.24 * j / n); k = s * cos(a) + v3((0, 0, 1)) * sin(a); P.append(tuple(p + k * R[i])); N.append(tuple(k))
    for i in range(m - 1):
        for j in range(n): q = i * (n + 1) + j; I += [q, q + 1, q + n + 1, q + 1, q + n + 2, q + n + 1]
    f = np.cross(v3(P[I[1]]) - v3(P[I[0]]), v3(P[I[2]]) - v3(P[I[0]])).dot(v3(N[I[0]])) > 0
    if not f: I = [I[i + k] for i in range(0, len(I), 3) for k in (0, 2, 1)]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def stick(a, b, side, w, t, mat):
    """a flat bar from a to b without ends, w wide towards `side`, t thick: 8 triangles"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); u = np.cross(d, s); s = s * w / 2; u = u * t / 2
    quads([([a + p, b + p, b + q, a + q], p + q) for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u))], mat)


# ---------------------------------------------------------------- outside
@part
def column():                                                           # solid .44 wide, 3.3 high and a plate of .66 x .12 on it. Twelve hollows with sharp edges between them
    n = 12; prof = [(.252, .20), (.238, 1.70), (.203, 3.07)]; P, N, I = [], [], []
    for i in range(n):
        for s0, s1 in ((0, .5), (.5, 1)):
            o = len(P)
            for r, y in prof:
                for s in (s0, s1):
                    a = TAU * (i + s) / n; R = r * (1 if s != .5 else .865); k = a + {0: .80, .5: 0, 1: -.80}[s]; P.append((R * cos(a), y, R * sin(a))); N.append((cos(k), .02, sin(k)))
            for j in range(len(prof) - 1): q = o + j * 2; I += [q, q + 2, q + 1, q + 1, q + 2, q + 3]
    K._raw(P, N, I, STONE())
    blk(-.31, .31, -.02, .07, -.31, .31, STONE, 'xXYzZ'); turned([(.295, .07), (.313, .12), (.262, .19), (.20, .205)], STONE, 12)
    turned([(.215, 3.06), (.222, 3.12), None, (.305, 3.30)], STONE, 10); blk(-.33, .33, 3.30, 3.42, -.33, .33, STONE, 'xXyzZ')

DROP = [(.0, 0), (.11, .02), (.185, .10), (.195, .19), (.15, .30), (.075, .41), (.028, .50), (0, .58)]
@part
def drop(): turned([(r, y) for r, y in DROP], GOLD, 8, a0=0, a1=PI, flat=.42)      # the petrol: z 0 the wall behind it, y 0 its lowest point
@part
def rays():                                                             # round the middle of the drop (y 0), long and short ones, a ridge along each
    Q = []; n = 15
    for i in range(n):
        a = PI * (-.16 + 1.32 * i / (n - 1)); r0, r1, w = .27, (.47 if i % 2 == 0 else .38), .030; d = v3((cos(a), sin(a), 0)); s = v3((-sin(a), cos(a), 0)); b0, b1, t, m = d * r0 + s * w, d * r0 - s * w, d * r1, d * r0 + v3((0, 0, .034))
        Q += [([b0, t, m], s + v3((0, 0, 1))), ([b1, t, m], -s + v3((0, 0, 1)))]
    quads(Q, GOLD)
@part
def nozzle():                                                           # like a sword: the grip at -x, the spout at +x
    snake([(-.62, 0, .015), (-.36, 0, .015), (-.22, .015, .015), (.02, .03, .015), (.13, .05, .015)], [.046, .050, .082, .088, .052], GOLD, 4); snake([(.11, .05, .015), (.44, .075, .015), (.60, .045, .015), (.71, -.045, .015)], [.036, .036, .034, .030], GOLD, 3)
    snake([(-.35, -.03, .01), (-.33, -.17, .01), (-.26, -.215, .01), (-.06, -.215, .01), (.03, -.16, .01), (.05, -.04, .01)], .022, GOLD, 3); snake([(-.24, -.07, .01), (-.02, -.15, .01)], .020, GOLD, 3)
@part
def hose():                                                             # from the grip of the right nozzle into the corner of the gable, as sea serpents did it. In the measures of the gable: x from its middle, y over its lower edge
    P = [(.86, .135), (1.02, .09), (1.20, .17), (1.42, .37), (1.66, .37), (1.86, .17), (2.04, .09), (2.24, .17), (2.46, .29), (2.68, .22), (2.88, .10), (3.20, .08)]
    snake([(x, y, .012) for x, y in P], [.050] * 9 + [.046, .038, .024], BRONZE, 3)
@part
def finial():                                                           # on the top of the gable: a drop on a foot. y 0: the ridge
    blk(-.17, .17, -.10, .10, -.17, .17, STONE, 'xXYzZ'); turned([(.10, .10), (.06, .19)], STONE, 7); turned([(r * .92, y * .95 + .17) for r, y in DROP if y not in (.02, .50)], GOLD, 8)
@part
def palm():                                                             # on its corner: a fan of leaves. y 0 the cornice, looks to +z
    blk(-.17, .17, 0, .10, -.10, .10, STONE, 'xXYzZ'); Q = []
    for i in range(7):
        a = PI * (i + .5) / 7; d = v3((cos(a), sin(a), 0)); s = v3((-sin(a), cos(a), 0)); o = v3((0, .09, 0)); l = .19 + .13 * sin(a) ** 2; w = .050; m = o + d * l * .62
        for z in (1,): k = v3((0, 0, z)); Q += [([o, m + s * w, o + d * l, m + k * .045], s * .6 + k), ([o, m - s * w, o + d * l, m + k * .045], -s * .6 + k)]
    quads(Q, STONE)
@part
def bowl(): turned([(.13, 0), (.055, .06), (.055, .12), (.24, .22), (.31, .33), None, (.285, .335), None, (.20, .25)], BRONZE, 8); turned([(.20, .252), (0, .262)], DARK, 6)      # for the eternal flame
@part
def console():                                                          # under the little roof over the door: y 0 its top, z 0 the wall
    S_ = [(0, -.34), (.05, -.32), (.07, -.20), (.15, -.10), (.19, 0)]; w = .07
    quads([([(-w, y, 0), (-w, y, z), (-w, Y, Z), (-w, Y, 0)], (-1, 0, 0)) for (z, y), (Z, Y) in zip(S_, S_[1:])] + [([(w, y, 0), (w, y, z), (w, Y, Z), (w, Y, 0)], (1, 0, 0)) for (z, y), (Z, Y) in zip(S_, S_[1:])] + [([(-w, y, z), (w, y, z), (w, Y, Z), (-w, Y, Z)], (0, -(Z - z), Y - y)) for (z, y), (Z, Y) in zip(S_, S_[1:])], STONE)
@part
def chunk():                                                            # the corner of the cornice, where it fell. .95 long, lies with its broken side up. Solid .8 x .42 x .5
    S_ = [(-.24, .0), (.24, .0), (.27, .10), (.25, .22), (.20, .24), (.17, .36), (-.20, .40), (-.27, .20)]; n = len(S_); e = [(-.46, 1.), (-.18, 1.02), (.14, .99), (.42, .90)]; J = lambda i, k: .05 * sin(i * 7.3 + k * 4.1); R_ = [[(x + (J(i, k) * 1.6 if i in (0, 3) else 0), y * s, z * s) for k, (z, y) in enumerate(S_)] for i, (x, s) in enumerate(e)]
    for a, b in ((0, 1), (1, 2), (2, 3)):
        Q = []
        for k in range(n):
            p, q = S_[k], S_[(k + 1) % n]; Q.append(([R_[a][k], R_[b][k], R_[b][(k + 1) % n], R_[a][(k + 1) % n]], (0, -(q[0] - p[0]), q[1] - p[1])))
        quads(Q, STONE)
    quads([(R_[0], (-1, 0, 0)), (R_[3], (1, 0, 0))], CORE)
@part
def bits():                                                             # smaller ones round it, half in the sand
    for x, z, s, a in ((.62, .22, .15, .4), (-.58, .34, .12, 1.3), (.30, .52, .10, 2.2), (-.15, .46, .07, .9)):
        c, t = [(cos(a + TAU * i / 5) * s * (1 + .25 * sin(i * 3.1 + a)), sin(a + TAU * i / 5) * s) for i in range(5)], [(cos(a + .2 + TAU * i / 5) * s * .62, sin(a + .2 + TAU * i / 5) * s * .6) for i in range(5)]; h = s * .8
        quads([([(x + c[i][0], -.06, z + c[i][1]), (x + c[(i + 1) % 5][0], -.06, z + c[(i + 1) % 5][1]), (x + t[(i + 1) % 5][0], h, z + t[(i + 1) % 5][1]), (x + t[i][0], h, z + t[i][1])], (c[i][0] + c[(i + 1) % 5][0], .05, c[i][1] + c[(i + 1) % 5][1])) for i in range(5)] + [([(x + p, h, z + q) for p, q in t], (0, 1, 0))], CORE)
def crack_(P, w):
    Q = []
    for i, ((x, y), (X, Y)) in enumerate(zip(P, P[1:])):
        a, b = w * sin(PI * (i + .15) / len(P)), w * sin(PI * (i + 1) / len(P)) if i < len(P) - 2 else 0; Q.append(([(x - a, y, 0), (x + a, y, 0), (X + b, Y, 0), (X - b, Y, 0)], (0, 0, 1)))
    quads(Q, M('plain', '#3a3027', 'crack'))
@part
def crack(): crack_([(0, 0), (.07, -.16), (.03, -.30), (.15, -.47), (.12, -.62), (.24, -.80), (.22, -.95)], .016); crack_([(.15, -.47), (.27, -.53), (.33, -.66)], .009)      # from above to below, z 0: a little before the wall


# ---------------------------------------------------------------- windows: dark bronze, the glass is made over there. Middle below = 0, 0
def sash(w, h, xs, ys, t=.028):
    a, b = w / 2, t; B = lambda *c: blk(*c, -.022, .022, BRONZE, 'xXyYzZ')
    for s in (-1, 1): blk(min(s * a, s * (a - .055)), max(s * a, s * (a - .055)), 0, h, -.022, .022, BRONZE, 'xzZ' if s > 0 else 'XzZ')
    blk(-a + .055, a - .055, 0, .06, -.022, .022, BRONZE, 'YzZ'); blk(-a + .055, a - .055, h - .055, h, -.022, .022, BRONZE, 'yzZ')
    for x in xs: blk(x - t / 2, x + t / 2, .06, h - .055, -.014, .014, BRONZE, 'xXzZ')
    for y in ys: blk(-a + .055, a - .055, y - t / 2, y + t / 2, -.012, .012, BRONZE, 'yYzZ')
@part
def sash_big(): sash(1.4, 1.6, (-.22, .22), (1.12,))
@part
def sash_low(): sash(1.2, .7, (-.2, .2), ())


# ---------------------------------------------------------------- in the hall
@part
def plinth():                                                           # of a glass case: solid .74 x .92 x .74, its front with the plate looks to +z
    a = .352; blk(-a, a, .10, .885, -a, a, OAK, 'xXzZ'); b = .37
    quads([([(s * .0 + x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], n) for s, x0, z0, x1, z1, n in ((0, -b, b, b, b, (0, 0, 1)), (0, -b, -b, b, -b, (0, 0, -1)), (0, b, -b, b, b, (1, 0, 0)), (0, -b, -b, -b, b, (-1, 0, 0))) for y0, y1 in ((0, .10),)], M('wood', '#8a8a8a', 'oak'))
    P = [(-b, b), (b, b), (b, -b), (-b, -b)]; p = [(-a, a), (a, a), (a, -a), (-a, -a)]
    for i in range(4): j = (i + 1) % 4; m = (P[i][0] + P[j][0], 1.2, P[i][1] + P[j][1]); quads([([(P[i][0], .10, P[i][1]), (P[j][0], .10, P[j][1]), (p[j][0], .125, p[j][1]), (p[i][0], .125, p[i][1])], m)], OAK)
    from mathutils import Matrix
    for k in range(4):                                                  # a sunk field on every side: its edge is light
        c, s = cos(k * PI / 2), sin(k * PI / 2); T = lambda x, y, z: (x * c + z * s, y, -x * s + z * c); u, l, h = .265, .20, .60
        quads([([T(-u, l, a + .004), T(u, l, a + .004), T(u, h, a + .004), T(-u, h, a + .004)], T(0, 0, 1))], M('wood', '#6f6f6f', 'oak')); quads([([T(-u + .03, l + .03, a + .010), T(u - .03, l + .03, a + .010), T(u - .03, h - .03, a + .010), T(-u + .03, h - .03, a + .010)], T(0, 0, 1))], M('wood', '#e6e6e6', 'oak'))
    c = .385; blk(-c, c, .885, .922, -c, c, BRASS, 'xXyzZ'); d = .335
    for x0, x1, z0, z1 in ((-c, c, d, c), (-c, c, -c, -d), (-c, -d, -d, d), (d, c, -d, d)): blk(x0, x1, .9, .922, z0, z1, BRASS, 'Y')
    quads([([(-d, .9215, -d), (d, .9215, -d), (d, .9215, d), (-d, .9215, d)], (0, 1, 0))], VELVET)
@part
def paneframe():                                                        # one side of the glass: the post on its right and the rail above. z 0 the glass, y 0 the brass below
    s = .012; blk(.34 - s, .34 + s, 0, .655, -s, s, BRASS, 'xXzZ'); blk(-.34 + s, .34 - s, .630, .655, -s, s, BRASS, 'YzZ')
@part
def stand_():                                                           # brass post of the rope, screwed to the floor
    turned([(.125, 0), (.115, .022), (.019, .045), (.019, .87), None, (.038, .88), (.040, .925), (0, .972)], BRASS, 6)
@part
def rope():                                                             # from one to the next, 1.70 long, x 0 its middle, y 0 where it is hooked in
    n = 6; Q = [(x, -.20 * (1 - (x / .82) ** 2), 0) for x in span(-.82, .82, n)]; tube(Q, .021, VELVET(), seg=4, res=1)
    for s in (-1, 1): stick((s * .82, 0, 0), (s * .845, .004, 0), (0, 1, 0), .03, .03, BRASS)
@part
def sun():                                                              # round a lamp on the ceiling (y 0): a flat sun of plaster
    Q = []; n = 10
    for i in range(n):
        a, h = TAU * i / n, PI / n; p = lambda r, t, y: (r * cos(t), y, r * sin(t)); Q += [([p(.16, a - h, -.030), p(.16, a + h, -.030), p(.46, a, -.006)], (0, -1, 0))]
    quads(Q, M('plaster', '#ffffff', 'gold')); turned([(.17, -.001), (.15, -.045), (0, -.055)][::-1], M('plaster', '#ffffff', 'white'), 10)
@part
def piclight():                                                         # over a picture: z 0 the wall, y 0 the upper edge of the frame
    stick((0, .05, .0), (0, .11, .13), (1, 0, 0), .018, .014, BRASS); snake([(-.15, 0, 0), (.15, 0, 0)], .0001, BRASS, 1) if False else None
    Q = []; S_ = [(.10, .085), (.115, .118), (.150, .122), (.172, .09)]
    for (z, y), (Z, Y) in zip(S_, S_[1:]): Q.append(([(-.16, y, z), (.16, y, z), (.16, Y, Z), (-.16, Y, Z)], (0, Z - z, -(Y - y))))
    quads(Q + [([(s * .16, y, z) for z, y in S_], (s, 0, 0)) for s in (-1, 1)], BRASS); quads([([(-.15, .098, .11), (.15, .098, .11), (.15, .098, .165), (-.15, .098, .165)], (0, -1, 0))], M('plain', '#fff0c0'))


# ---------------------------------------------------------------- the last litre: what it stands on (the glass over it and the jar: museum.js)
@part
def altar():                                                            # solid .78 x 1.03: a piece of column with a brass lid and a cushion
    n = 12; P, N, I = [], [], []; prof = [(.315, .16), (.30, .84)]
    for i in range(n):
        for s0, s1 in ((0, .5), (.5, 1)):
            o = len(P)
            for r, y in prof:
                for s in (s0, s1): a = TAU * (i + s) / n; R = r * (1 if s != .5 else .87); k = a + {0: .8, .5: 0, 1: -.8}[s]; P.append((R * cos(a), y, R * sin(a))); N.append((cos(k), 0, sin(k)))
            I += [o, o + 2, o + 1, o + 1, o + 2, o + 3]
    K._raw(P, N, I, STONE()); blk(-.39, .39, 0, .09, -.39, .39, STONE, 'xXYzZ'); turned([(.38, .09), (.385, .12), (.33, .16)], STONE, 16); turned([(.30, .84), (.37, .92), (.372, .95)], STONE, 16); blk(-.39, .39, .95, 1.0, -.39, .39, STONE, 'xXyzZ'); blk(-.39, .39, 1.0, 1.03, -.39, .39, BRASS, 'xXYzZ')
    pad((.36, .075, .36), (0, 1.055, 0), VELVET(), r=.45, n=2, puff=.02)
@part
def dome():                                                             # the edges of the glass over it, .52 x .62
    for x in (-1, 1):
        for z in (-1, 1): blk(x * .255 - .007, x * .255 + .007, 0, .62, z * .255 - .007, z * .255 + .007, BRASS, 'xXzZ')
    for s in (-1, 1): blk(-.262, .262, .606, .62, s * .255 - .007, s * .255 + .007, BRASS, 'yYzZ'); blk(s * .255 - .007, s * .255 + .007, .606, .62, -.248, .248, BRASS, 'xXyY')
    turned([(.022, .62), (.012, .635), (.024, .66), (0, .675)], BRASS, 8)

# ---------------------------------------------------------------- doors. Middle of the leaf = 0, 0, 0; its hinges at -x
def leaf(W, H, fields, knob):
    """a leaf of oak: raised fields [(x0, x1, y0, y1)], a drop of brass, a plate of brass for boots, a knob"""
    D = .022; P, Q_ = M('wood', '#ffffff', 'door'), M('wood', '#c9c9c9', 'door'); blk(-W / 2, W / 2, -H / 2, H / 2, -D, D, P)
    def raised(x0, x1, y0, y1, s, z, b, h, side, top):
        o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; i = [(x0 + b, y0 + b), (x1 - b, y0 + b), (x1 - b, y1 - b), (x0 + b, y1 - b)]; n = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        quads([([(*o[k], s * z), (*o[(k + 1) % 4], s * z), (*i[(k + 1) % 4], s * (z + h)), (*i[k], s * (z + h))], (n[k][0], n[k][1], s * .8)) for k in range(4)], side); quads([([(*p, s * (z + h)) for p in i], (0, 0, s))], top)
    for s in (1, -1):
        for f in fields: raised(*f, s, D, .030, .014, Q_, P)
        raised(-W / 2 + .03, W / 2 - .03, -H / 2 + .02, -H / 2 + .15, s, D, .003, .004, BRASS, BRASS); x0, x1, y0, y1 = fields[0]; X, Y = (x0 + x1) / 2, (y0 + y1) / 2 - .10; d = [(r * .42, y * .42 + Y) for r, y in DROP if y not in (.02, .50)]; z = D + .024
        quads([([(X + r, y, s * z) for r, y in d] + [(X - r, y, s * z) for r, y in d[::-1] if r], (0, 0, s))], BRASS)
        N_ = 6; prof = [(.026, 0), (.011, .012), (.011, .030), (.027, .044), (.022, .062), (0, .066)]; Pk, Nk, Ik = [], [], []
        for a in range(N_ + 1):
            t = TAU * a / N_
            for j, (r, h) in enumerate(prof): Pk.append((W / 2 - .06 + r * cos(t), knob + r * sin(t), s * (D + h))); e, f = prof[max(0, j - 1)], prof[min(len(prof) - 1, j + 1)]; Nk.append(tuple(unit(v3(((f[1] - e[1]) * cos(t), (f[1] - e[1]) * sin(t), -s * (f[0] - e[0]) + 1e-4)))))
        m = len(prof)
        for a in range(N_):
            for j in range(m - 1):
                u = a * m + j; q = [[u, u + m, u + 1], [u + 1, u + m, u + m + 1]] if j < m - 2 else [[u, u + m, u + 1]]
                for t in q: Ik += t if s > 0 else [t[0], t[2], t[1]]
        K._raw(Pk, Nk, Ik, BRASS())
@part
def door(): leaf(.88, 2.02, [(-.33, .33, -.02, .90), (-.33, -.03, -.80, -.14), (.03, .33, -.80, -.14)], -.07)
@part
def door_tall(): leaf(.90, 2.44, [(-.34, .34, .18, 1.10), (-.34, .34, -.42, .06), (-.34, .34, -1.01, -.54)], -.18); [blk(.415, .4592, -1.20, 1.21, min(s * .022, s * .034), max(s * .022, s * .034), M('wood', '#c9c9c9', 'door'), 'xX' + ('Z' if s > 0 else 'z')) for s in (1, -1)]      # the last one: a strip over the gap between the two

run('museum')