"""The bank that fell down round its vault (src/art/bank.js puts it up): columns, architrave, heaps of rubble, the strong room of riveted steel, its door, its deposit boxes"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K, random

STONE, DARKST, BRICKS, STEEL, STRAP, BRIGHT, BRASS, DARK, BLACK, BOXES, WOOD = [(lambda a: lambda: M(*a))(a) for a in (('concrete', '#ffffff', 'stone'), ('concrete', '#b8b0a4', 'stone'), ('brick', '#a8674a'), ('steel', '#ffffff', 'steel'), ('steel', '#ffffff', 'strap'), ('bare', '#9da09b'), ('plastic', '#b08a3e', 'brass'), ('steel', '#54544f'), ('plain', '#15120f'), ('plastic', '#a5823f', 'brass'), ('wood', '#ffffff', 'wood'))]
H_ = lambda i, j=0: (sin(i * 127.1 + j * 311.7) * 43758.5453) % 1          # dice that always fall the same way

def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def face(c, out, mat):
    """one flat face, its normal worked out, looking towards `out`"""
    n = np.cross(v3(c[1]) - v3(c[0]), v3(c[2]) - v3(c[0])); n = n if float(n.dot(v3(out))) > 0 else -n; quads([(c, n)], mat)
def prof(sec, mat, a=-.5, b=.5, ends=()):
    """a moulding along x: section [(z, y), ...] from below, round the front, to the top"""
    Q = [([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], (0, -(z1 - z0), y1 - y0)) for (z0, y0), (z1, y1) in zip(sec, sec[1:])]; quads(Q + [([(a if e < 0 else b, y, z) for z, y in sec], (e, 0, 0)) for e in ends], mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def round_(pts, mat, n=12, at_=(0, 0), ax='y', soft=True, a0=0.):
    """a turned piece through [(radius, along), ...] without ends, exact normals. ax: y or z"""
    P, N, I = [], [], []; T = (lambda u, v, w: (at_[0] + u, v, at_[1] + w)) if ax == 'y' else (lambda u, v, w: (at_[0] + u, at_[1] + w, v)); V = (lambda u, v, w: (u, v, w)) if ax == 'y' else (lambda u, v, w: (u, w, v))
    for (r0, y0), (r1, y1) in zip(pts, pts[1:]):
        k = unit(v3((y1 - y0, r0 - r1)))
        for i in range(n):
            a, b = a0 + TAU * i / n, a0 + TAU * (i + 1) / n; m = (a + b) / 2; c = [T(r0 * cos(a), y0, r0 * sin(a)), T(r0 * cos(b), y0, r0 * sin(b)), T(r1 * cos(b), y1, r1 * sin(b)), T(r1 * cos(a), y1, r1 * sin(a))]; q = [V(k[0] * cos(t), k[1], k[0] * sin(t)) for t in ((a, b, b, a) if soft else (m, m, m, m))]; o = len(P)
            if r0 < 1e-5: c, q = c[1:], q[1:]
            elif r1 < 1e-5: c, q = c[:3], q[:3]
            P += c; N += q; f = float(np.cross(v3(c[1]) - v3(c[0]), v3(c[2]) - v3(c[0])).dot(v3(q[0]) + v3(q[1]))) > 0
            for j in range(1, len(c) - 1): I += [o, o + j, o + j + 1] if f else [o, o + j + 1, o + j]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def rivets(l, mat, r=.027, h=.022, n=v3((0, 0, 1))):
    """heads of rivets at the points l, flat pyramids with round shading: 4 triangles each. n: where they look"""
    n = unit(v3(n)); u = unit(np.cross(n, v3((0, 1, 0)) if abs(n[1]) < .9 else v3((1, 0, 0)))); w = np.cross(n, u); P, N, I = [], [], []
    for p in l:
        p = v3(p); o = len(P)
        for i in range(4): d = u * cos(PI / 4 + i * PI / 2) + w * sin(PI / 4 + i * PI / 2); P.append(tuple(p + d * r)); N.append(tuple(unit(d + n * .25)))
        P.append(tuple(p + n * h)); N.append(tuple(n)); I += [k for i in range(4) for k in (o + i, o + (i + 1) % 4, o + 4)]
    c = np.cross(v3(P[1]) - v3(P[0]), v3(P[4]) - v3(P[0])); I = I if float(c.dot(v3(N[0]))) > 0 else [I[i + j] for i in range(0, len(I), 3) for j in (0, 2, 1)]; K._raw(P, N, I, mat() if callable(mat) else mat)
def row(a, b, step, ends=.5):
    """points from a to b, about `step` apart"""
    a, b = v3(a), v3(b); n = max(1, round(float(np.linalg.norm(b - a)) / step)); return [tuple(a + (b - a) * (i + ends) / n) for i in range(n if ends else n + 1)]


# ---------------------------------------------------------------- columns: r .27 below, .23 above, fourteen flutes
NF = 14
def fluted(rows, y=lambda p: p, top=None, deep=.13):
    """a fluted shaft through [(radius, height)]. y turns a point to where it lies; top: f(angle) -> how high it is there, broken off"""
    m = M('concrete', lambda p, n: shade('#ffffff', 1), 'stone'); P, N, I = [], [], []; pt = lambda r, h, i: (r * (1 if i % 2 == 0 else 1 - deep) * cos(PI * i / NF), h, r * (1 if i % 2 == 0 else 1 - deep) * sin(PI * i / NF))
    for k, ((r0, h0), (r1, h1)) in enumerate(zip(rows, rows[1:])):
        for i in range(NF * 2):
            g_ = (lambda j, h: top(j % (NF * 2))) if top and k == len(rows) - 2 else (lambda j, h: h); q = [pt(r0, h0, i), pt(r0, h0, i + 1), pt(r1, g_(i + 1, h1), i + 1), pt(r1, g_(i, h1), i)]; a = PI * (i + .5) / NF; quads([([y(p) for p in q], v3(y((cos(a), .0, sin(a)))) - v3(y((0, 0, 0))))], M('concrete', '#ffffff' if i % 2 else '#d8d4cc', 'stone'))
def base():                                                              # attic base on its plinth, y 0 = top of the plinth
    round_([(.335, .0), (.345, .04), (.295, .085), (.31, .125), (.272, .165)], STONE, 14)
def capital(y=0.):                                                       # ionic, .385 high: necking, egg, two scrolls that run through from front to back, slab on top
    round_([(.232, y), (.252, y + .025), (.235, y + .05), (.30, y + .17)], STONE, 12); blk(-.25, .25, y + .17, y + .285, -.235, .235, STONE, 'zZxXy')
    for s in (-1, 1):
        x, cy_ = s * .255, y + .165; round_([(.115, -.258), (.085, 0), (.115, .258)], STONE, 9, (x, cy_), 'z')
        for k in (-1, 1): round_([(.115, k * .258), (.084, k * .262), (.072, k * .240)], STONE, 9, (x, cy_), 'z', False); round_([(.072, k * .240), (.036, k * .240)], DARKST, 9, (x, cy_), 'z', False); round_([(.036, k * .240), (.030, k * .268), (.0001, k * .268)], STONE, 6, (x, cy_), 'z', False)
    prof([(.285, y + .285), (.315, y + .315), (.315, y + .385), (-.315, y + .385), (-.315, y + .315), (-.285, y + .285), (.285, y + .285)], STONE, -.315, .315, (-1, 1))
@part
def plinth():                                                           # .8 x .2 x .8, a corner knocked off
    c = [(-.4, -.4), (.4, -.4), (.4, .24), (.27, .4), (-.4, .4)]; n = len(c); top = [(x * .965, z * .965) for x, z in c]
    quads([([(x, .2, z) for x, z in top], (0, 1, 0))], STONE)
    for i in range(n): a, b, A, B = c[i], c[(i + 1) % n], top[i], top[(i + 1) % n]; d = ((a[0] + b[0]), .0, (a[1] + b[1])); face([(a[0], -.02, a[1]), (b[0], -.02, b[1]), (b[0], .175, b[1]), (a[0], .175, a[1])], d, STONE); face([(a[0], .175, a[1]), (b[0], .175, b[1]), (B[0], .2, B[1]), (A[0], .2, A[1])], (d[0], 1, d[2]), STONE)
@part
def column():                                                           # stands on its plinth (y .2 from the floor), 2.8 high with it
    lift(base, .2); fluted([(.272, .36), (.262, 1.25), (.232, 2.41)]); capital(2.405)
def lift(f, dy):
    """f() a bit higher"""
    old = K._raw; K._raw = lambda P, N, I, mat, UV=None: old([(p[0], p[1] + dy, p[2]) for p in P], N, I, mat); f(); K._raw = old
@part
def stump():                                                            # the one that broke: 1.1 high with its plinth
    lift(base, .2); t = lambda i: .82 + .22 * sin(PI * i / NF + 2.2) + .10 * (H_(i, 3) - .5); fluted([(.272, .36), (.268, 1.0)], top=t)
    for i in range(NF * 2):
        p = lambda j: (.268 * (1 if j % 2 == 0 else .87) * cos(PI * j / NF), t(j % (NF * 2)), .268 * (1 if j % 2 == 0 else .87) * sin(PI * j / NF)); q = lambda j: (.13 * cos(PI * j / NF), .80 + .15 * sin(PI * j / NF + 2.2) + .05 * (H_(j // 4, 9) - .5), .13 * sin(PI * j / NF))
        if i % 2 == 0: face([p(i), p(i + 1), p(i + 2), q(i + 2), q(i)], (0, 1, 0), DARKST); face([q(i), q(i + 2), (0, .83, .02)], (0, 1, 0), DARKST)
def drum_(broken):                                                       # lies along x, .84 long, y 0 = where it touches the ground
    Y = lambda p: (p[1] - .42, p[0] + .262, p[2]); t = (lambda i: .70 + .13 * sin(PI * i / NF + .6) + .07 * (H_(i, 5) - .5)) if broken else None; fluted([(.262, 0), (.25, .84)], Y, t)
    P = lambda r, h, i: Y((r * (1 if i % 2 == 0 else .87) * cos(PI * i / NF), h, r * (1 if i % 2 == 0 else .87) * sin(PI * i / NF)))
    for i in range(0, NF * 2, 2):
        face([P(.262, 0, i), P(.262, 0, i + 1), P(.262, 0, i + 2), P(.05, 0, i + 2), P(.05, 0, i)], (-1, 0, 0), DARKST)
        h = t if t else (lambda j: .84); e = (.72 if t else .84); face([P(.25, h(i), i), P(.25, h(i + 1), i + 1), P(.25, h((i + 2) % (NF * 2)), i + 2), P(.05, e, i + 2), P(.05, e, i)], (1, 0, 0), DARKST)
    for s, x in ((-1, -.418), (1, (.72 if broken else .84) - .422)): quads([([(x, .262 + .06 * cos(a), .06 * sin(a)) for a in span(0, TAU, 6)[:-1]], (s, 0, 0))], BLACK)      # the hole for the dowel
@part
def drum(): drum_(False)
@part
def drumbroken(): drum_(True)

ARCH = [(.118, 0), (.118, .05), (.135, .055), (.135, .40), (.150, .415), (.178, .455), (.178, .5)]      # two steps, a smooth field for the letters, a cornice. z, y
def beam_(x0, x1, seed, back=-.15):
    """a length of architrave between two broken ends, z 0 = its middle"""
    sec = ARCH + [(back, .5), (back, 0)]; prof(ARCH, STONE, x0, x1); quads([([(x0, .5, ARCH[-1][0]), (x1, .5, ARCH[-1][0]), (x1, .5, back), (x0, .5, back)], (0, 1, 0)), ([(x0, 0, back), (x1, 0, back), (x1, .5, back), (x0, .5, back)], (0, 0, -1))], STONE); quads([([(x0, 0, back), (x1, 0, back), (x1, 0, .118), (x0, 0, .118)], (0, -1, 0))], DARKST)
    for s, x in ((-1, x0), (1, x1)):                                     # broken: a rough face round a point that stands out
        m = (x + s * (.05 + .05 * H_(seed, s + 2)), .2 + .12 * H_(seed, 7), .02); n = len(sec)
        for i in range(n): a, b = sec[i], sec[(i + 1) % n]; face([(x, a[1], a[0]), (x, b[1], b[0]), m], (s, 0, 0), DARKST)
@part
def architrave():                                                       # the long piece that fell: solid 3 x .5 x .3. The letters go on its field (z .135)
    beam_(-1.47, 1.47, 1)
@part
def archbit():                                                          # what the column still carries: .44 high over the capital, 1.35 long, half a metre deep
    beam_(-.62, .72, 4, -.24)
@part
def step():                                                             # a stone of the step before the columns: 1 wide, z 0 = its back edge, .74 deep, y 0 = its top. Worn hollow where they all went up
    quads([([(-.494, 0, 0), (.494, 0, 0), (.494, 0, .69), (-.494, 0, .69)], (0, 1, 0)), ([(-.494, 0, .69), (.494, 0, .69), (.494, -.03, .74), (-.494, -.03, .74)], (0, 1, .8)), ([(-.494, -.03, .74), (.494, -.03, .74), (.494, -.45, .74), (-.494, -.45, .74)], (0, 0, 1))], STONE); quads([([(s * .494, 0, 0), (s * .494, 0, .69), (s * .494, -.03, .74), (s * .494, -.45, .74), (s * .494, -.45, 0)], (s, 0, 0)) for s in (-1, 1)], DARKST)


# ---------------------------------------------------------------- rubble that slid down against a wall: z 0 = the wall, x along it
def heap_(seed, w, d, h, k):
    nx, nz = 8, 4; R_ = random.Random(seed); X = lambda i, j: -w + 2 * w * i / nx + (R_.uniform(-.06, .06) if 0 < i < nx and 0 < j < nz else 0); pts = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = 2 * i / nx - 1, j / nz; edge = 1 - abs(u) ** 2.4; z = d * v * (.55 + .45 * edge) + (R_.uniform(-.05, .05) if 0 < j < nz else 0); y = h * max(0, edge) * (1 - v) ** 1.25 * R_.uniform(.72, 1.15); pts.append((X(i, j), -.03 if j == nz or i in (0, nx) else y, max(0.005, z)))
    for j in range(nz):
        for i in range(nx):
            a, b, c, e = [pts[q] for q in (j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)]; m = M('concrete', shade('#ffffff', .62 + .18 * H_(i, j + seed)), 'dust')
            if (i + j) % 2: face([a, b, c], (0, 1, .1), m); face([a, c, e], (0, 1, .1), m)
            else: face([a, b, e], (0, 1, .1), m); face([b, c, e], (0, 1, .1), m)
    def top(x, z): u = clamp(abs(x / w)); v = clamp(z / (d * (.55 + .45 * (1 - u ** 2.4)))); return h * (1 - u ** 2.4) * (1 - v) ** 1.25
    for i in range(k):                                                  # cut stones and lumps of brickwork in it, half buried
        big = i < k * .5; x = R_.uniform(-.8, .8) * w; z = R_.uniform(.12, .8) * d * (1 - .5 * abs(x / w)); a, b, c = (R_.uniform(.24, .44), R_.uniform(.18, .28), R_.uniform(.15, .24)) if big else (R_.uniform(.20, .25), R_.uniform(.10, .12), R_.uniform(.06, .08)); z = max(z, .20 if big else .13)
        q = [v3((sx * a / 2 * R_.uniform(.84, 1), sy * c / 2 * R_.uniform(.8, 1), sz * b / 2 * R_.uniform(.84, 1))) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; from_ = [math.radians(t) for t in (R_.uniform(-28, 28), R_.uniform(0, 180), R_.uniform(-25, 25))]
        from mathutils import Euler
        E = Euler(from_).to_matrix(); o = v3((x, top(x, z) + c * .12, z)); q = [o + v3(E @ Vector(tuple(p))) for p in q]; mat = M('concrete', shade('#ffffff', R_.uniform(.84, 1.)), 'stone') if big else M('plain', shade('#a8674a', R_.uniform(.7, 1.)))
        for f in ((0, 1, 3, 2), (4, 5, 7, 6), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)): p = [q[j] for j in f]; m = sum(p) / 4 - o; face([tuple(t) for t in p], tuple(m), mat)
@part
def heapa(): heap_(3, .98, .90, .52, 18)
@part
def heapb(): heap_(14, .66, .66, .38, 12)


# ---------------------------------------------------------------- the strong room: 4.6 x 4.8 x 2.9 of plates. z 0 = the face of the steel, y 0 the floor
H0 = 2.9
def strapv(x, w, y0=0., y1=H0, t=.022): prof_v(x, w, y0, y1, t)
def prof_v(x, w, y0, y1, t, mat=STRAP, base_=0.): blk(x - w / 2, x + w / 2, y0, y1, base_, base_ + t, mat, 'xXZ')
@part
def vwall():                                                            # a side of it, 4.8 long: six plates, straps over their seams, angle irons below, above and at the corners
    for i in range(3):
        for j in range(2): x = -2.4 + 1.6 * i; quads([([(x, 1.45 * j, .002), (x + 1.6, 1.45 * j, .002), (x + 1.6, 1.45 * (j + 1), .002), (x, 1.45 * (j + 1), .002)], (0, 0, 1))], M('steel', shade('#ffffff', .90 + .14 * H_(i, j + 2)), 'steel'))
    for x in (-.8, .8): prof_v(x, .24, .15, 2.75, .022)
    for s in (-1, 1): blk(min(s * 2.25, s * 2.445), max(s * 2.25, s * 2.445), 0, H0, 0, .034, STRAP, 'xZ' if s > 0 else 'XZ')
    blk(-2.25, 2.25, 0, .15, 0, .034, STRAP, 'YZ'); blk(-2.25, 2.25, 2.75, H0, 0, .034, STRAP, 'yZ')
    for a, b in ((-2.25, -.92), (-.68, .68), (.92, 2.25)): blk(a, b, 1.36, 1.56, 0, .022, STRAP, 'yYZ')
    l = [p for x in (-.8, .8) for e in (-.075, .075) for p in row((x + e, .15, .022), (x + e, 2.75, .022), .31)] + [p for s in (-1, 1) for p in row((s * 2.34, .05, .034), (s * 2.34, 2.85, .034), .31)]
    l += [p for y in (.075, 2.825) for p in row((-2.2, y, .034), (2.2, y, .034), .33)] + [p for a, b in ((-2.25, -.92), (-.68, .68), (.92, 2.25)) for p in row((a, 1.46, .022), (b, 1.46, .022), .31)]; rivets(l, STRAP)
@part
def vfront():                                                           # beside the door, on its left: x -2.3 to -.75. Frame of thick bars, the steel one sees in the doorway
    quads([([(-2.3, 0, .002), (-1.27, 0, .002), (-1.27, H0, .002), (-2.3, H0, .002)], (0, 0, 1)), ([(-1.27, 2.62, .002), (-.75, 2.62, .002), (-.75, H0, .002), (-1.27, H0, .002)], (0, 0, 1))], STEEL); blk(-2.345, -2.15, 0, H0, 0, .034, STRAP, 'XZ'); blk(-2.15, -1.27, 0, .15, 0, .034, STRAP, 'YZ'); blk(-2.15, -.75, 2.75, H0, 0, .034, STRAP, 'yZ'); blk(-2.15, -1.27, 1.36, 1.56, 0, .022, STRAP, 'yYZ')
    blk(-1.27, -.75, 0, 2.62, 0, .06, STEEL, 'xYZ'); blk(-1.27, -1.03, 0, 2.58, .06, .215, STRAP, 'xXZ'); blk(-1.03, -.75, 2.34, 2.58, .06, .215, STRAP, 'yYZ')
    quads([([(-.75, 0, .06), (-.75, 0, -.40), (-.75, 2.2, -.40), (-.75, 2.2, .06)], (1, 0, 0))], BRIGHT); blk(-.768, -.742, .0, 2.2, -.20, -.14, DARK, 'XzZ')
    for y in (.45, 1.1, 1.75): blk(-.751, -.744, y - .05, y + .05, -.10, -.02, BLACK, 'X')      # where the bolts go in
    l = row((-2.25, .05, .034), (-2.25, 2.85, .034), .27) + row((-2.15, .075, .034), (-1.3, .075, .034), .27) + row((-2.15, 2.825, .034), (-.75, 2.825, .034), .28) + row((-2.1, 1.46, .022), (-1.3, 1.46, .022), .27); rivets(l, STRAP)
    rivets(row((-1.15, .0, .215), (-1.15, 2.58, .215), .32) + [(-.89, 2.46, .215)], BRIGHT, .042, .034); rivets(row((-.95, .05, .06), (-.95, 2.3, .06), .32), STRAP)
@part
def vlintel():                                                          # over the door, y 0 = 2.2 over the floor, 1.5 wide, .7 high
    blk(-.75, .75, 0, .42, 0, .06, STEEL, 'YZ'); quads([([(-.75, .42, .002), (.75, .42, .002), (.75, .7, .002), (-.75, .7, .002)], (0, 0, 1))], STEEL); blk(-.75, .75, .14, .38, .06, .215, STRAP, 'yYZ'); blk(-.75, .75, .55, .7, 0, .034, STRAP, 'yZ'); quads([([(-.75, 0, .06), (.75, 0, .06), (.75, 0, -.4), (-.75, 0, -.4)], (0, -1, 0))], BRIGHT)
    rivets(row((-.75, .26, .215), (.75, .26, .215), .32), BRIGHT, .042, .034); rivets(row((-.75, .625, .034), (.75, .625, .034), .28), STRAP)
HY = (.32, 1.90)                                                        # how high the hinges sit
@part
def vhinge():                                                           # the half of a hinge that stays: x 0, z 0 = the pin, y 0 its middle. Lugs to the frame, knuckles as thick as an arm
    for s in (-1, 1): y = s * .205; blk(-.19, 0, y - .07, y + .07, -.07, .07, STRAP, 'yYzZ'); round_([(0, y - .075), (.085, y - .075), (.085, y + .075), (0, y + .075)], STRAP, 9); round_([(.0, s * .28), (.055, s * .28), (.045, s * .325), (0, s * .335)][::1 if s > 0 else -1], BRIGHT, 8)
    blk(-.19, -.13, -.13, .13, -.06, .06, STRAP, 'XzZ')
@part
def vroof():                                                            # its lid: 4.6 x 4.8, .4 thick, y 0 = its lower side
    x, z, o = 2.3, 2.4, .05; quads([([(-x - o, .4, -z - o), (x + o, .4, -z - o), (x + o, .4, z + o), (-x - o, .4, z + o)], (0, 1, 0))], STEEL); blk(-x - o, x + o, 0, .4, -z - o, z + o, STRAP, 'xXzZy')
    for a in (-.75, .75): blk(a - .11, a + .11, .4, .418, -z - o, z + o, STRAP, 'xXzZY')
    for y in (.20,):
        for s in (-1, 1): rivets(row((-x, y, s * (z + o)), (x, y, s * (z + o)), .29), STRAP, n=(0, 0, s)); rivets(row((s * (x + o), y, -z), (s * (x + o), y, z), .29), STRAP, n=(s, 0, 0))
@part
def vceil():                                                            # from below: plates and two joists. y 0 = the underside of the lid
    quads([([(-1.9, -.002, -2), (1.9, -.002, -2), (1.9, -.002, 2), (-1.9, -.002, 2)], (0, -1, 0))], M('steel', '#c8c8c0', 'steel'))
    for z in (-1., 1.): blk(-1.9, 1.9, -.10, 0, z - .05, z + .05, STRAP, 'yzZ')

# ---------------------------------------------------------------- deposit boxes: 1.31 wide, from .06 to 2.64, z 0 = the wall behind. cells: (x, y, w, h)
def cells(): return [(-.655 + .655 * i, .10 + .41 * j, .655, .41) for j in range(2) for i in range(2)] + [(-.655 + 1.31 / 3 * i, .92 + .24 * j, 1.31 / 3, .24) for j in range(7) for i in range(3)]
def safes(opened):
    D = .17; g = .009; blk(-.655, .655, .0, .10, 0, D + .012, DARK, 'ZY'); blk(-.655, .655, 2.60, 2.68, 0, D + .02, DARK, 'yZY')
    for k, (x, y, w, h) in enumerate(cells()):
        a, b, c, d = x + g, x + w - g, y + g, y + h - g
        if k in opened:                                                 # empty: one looks into it, its door hangs on the left
            n = .006; quads([([(a, c, D), (a, c, n), (a, d, n), (a, d, D)], (1, 0, 0)), ([(b, c, D), (b, c, n), (b, d, n), (b, d, D)], (-1, 0, 0)), ([(a, c, D), (b, c, D), (b, c, n), (a, c, n)], (0, 1, 0)), ([(a, d, D), (b, d, D), (b, d, n), (a, d, n)], (0, -1, 0))], M('plain', '#3a3228')); quads([([(a, c, n), (b, c, n), (b, d, n), (a, d, n)], (0, 0, 1))], BLACK)
            t = math.radians(opened[k]); e = v3((cos(t), 0, sin(t))); o = v3((a, 0, D + .006)); u = v3((-sin(t), 0, cos(t))) * .012; l = b - a; P = lambda s, yy, q: tuple(o + e * s + v3((0, yy, 0)) + u * q)
            for q in (0, 1): face([P(0, c, q), P(l, c, q), P(l, d, q), P(0, d, q)], tuple(u * (1 if q else -1)), BOXES if q else M('plastic', '#6d5a34', 'brass'))
            face([P(l, c, 0), P(l, c, 1), P(l, d, 1), P(l, d, 0)], tuple(e), BOXES); face([P(0, d, 0), P(l, d, 0), P(l, d, 1), P(0, d, 1)], (0, 1, 0), BOXES)
        else:
            z, e = D + .012, .011; m = M('plastic', shade('#a5823f', .80 + .34 * H_(k, len(opened) + 1)), 'brass'); quads([([(a + e, c + e, z), (b - e, c + e, z), (b - e, d - e, z), (a + e, d - e, z)], (0, 0, 1)), ([(a, c, D - .004), (a + e, c + e, z), (a + e, d - e, z), (a, d, D - .004)], (-1, 0, .7)), ([(b, c, D - .004), (b - e, c + e, z), (b - e, d - e, z), (b, d, D - .004)], (1, 0, .7)), ([(a, d, D - .004), (b, d, D - .004), (b - e, d - e, z), (a + e, d - e, z)], (0, 1, .7)), ([(a, c, D - .004), (b, c, D - .004), (b - e, c + e, z), (a + e, c + e, z)], (0, -1, .7))], m)
    # the dark between the doors: strips round every row, so that an open box stays open
    xs = {0: (-.655, 0, .655), 1: (-.655, -.2183, .2183, .655)}
    for j, (y, h, k) in enumerate([(.10 + .41 * j, .41, 0) for j in range(2)] + [(.92 + .24 * j, .24, 1) for j in range(7)]):
        blk(-.655, .655, y - g, y + g, D - .006, D - .004, BLACK, 'Z')
        for x in xs[k]: blk(x - g, x + g, y + g, y + h - g, D - .006, D - .004, BLACK, 'Z')
@part
def safesa(): safes({})
@part
def safesb(): safes({8: 72, 13: 100, 17: 58, 24: 118})
@part
def safesend(): quads([([(0, 0, 0), (0, 0, .182), (0, 2.68, .182), (0, 2.68, 0)], (1, 0, 0))], DARK)


# ---------------------------------------------------------------- the door. x 0, z 0 = the pin of its hinges, its middle at x .85, y 1.1; 1.66 x 2.1, two steps behind that go into the doorway
@part
def door():
    X, Y = .855, 1.1; plate(round_rect(1.62, 2.16, .10, 3), .15, (X, Y, -.045), STEEL(), r=.012); plate(round_rect(1.43, 2.13, .05, 2), .12, (X - .005, Y, -.18), BRIGHT(), r=.006); plate(round_rect(1.30, 1.86, .08, 2), .11, (X - .005, Y, -.295), BRIGHT(), r=.006)
    round_([(.79, .03), (.79, .085), (.765, .105), (.645, .105), (.62, .085), (.62, .045)], BRIGHT, 30, (X, Y), 'z'); round_([(.62, .046), (.0001, .046)], M('steel', '#c9c9c0', 'steel'), 30, (X, Y), 'z', False)      # a turned ring, in it a field a little deeper
    for i in range(12): a = TAU * (i + .5) / 12; c_ = (X + .705 * cos(a), Y + .705 * sin(a)); round_([(.040, .105), (.040, .132), (.028, .140), (.0001, .140)], BRASS, 6, c_, 'z', False)
    for i in range(8):                                                  # the bars that hold it shut, out from the hub through their guides
        a = TAU * i / 8; c, s = cos(a), sin(a); u, w = v3((c, s, 0)), v3((-s, c, 0)) * .028; o = v3((X, Y, 0)); q = [o + u * r + w * k + v3((0, 0, z)) for r, k, z in ((.17, -1, .046), (.17, 1, .046), (.63, 1, .046), (.63, -1, .046), (.17, -1, .088), (.17, 1, .088), (.63, 1, .088), (.63, -1, .088))]; face([q[4], q[5], q[6], q[7]], (0, 0, 1), BRIGHT); face([q[0], q[4], q[7], q[3]], tuple(-w), BRIGHT); face([q[1], q[5], q[6], q[2]], tuple(w), BRIGHT)
        m = o + u * .47; g_ = w * 2; q = [m + u * (.045 * i_) + g_ * j_ + v3((0, 0, z)) for z in (.046, .106) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; face([q[4], q[5], q[6], q[7]], (0, 0, 1), BRASS); [face([q[k], q[(k + 1) % 4], q[4 + (k + 1) % 4], q[4 + k]], tuple((q[k] + q[(k + 1) % 4]) / 2 - m - v3((0, 0, .046))), BRASS) for k in range(4)]
    round_([(.20, .046), (.20, .075), (.165, .10), (.10, .11), (.10, .13), (.0001, .13)], BRASS, 18, (X, Y), 'z')
    for a in (PI * .625, PI * 1.625):                                     # two dials with numbers nobody remembers
        c_ = (X + .40 * cos(a), Y + .40 * sin(a)); round_([(.080, .046), (.080, .066), (.064, .076)], BRIGHT, 14, c_, 'z'); round_([(.064, .076), (.036, .078)], BLACK, 14, c_, 'z'); round_([(.036, .078), (.028, .115), (.0001, .118)], BRASS, 8, c_, 'z')
    for y in HY:                                                        # its half of the hinges: a thick strap, the knuckle between the two of the frame
        sec = [(.0, .085), (.10, .10), (.42, .075), (.52, .045), (.52, -.045), (.42, -.075), (.10, -.10), (0, -.085)]; quads([([(x, y + b, .088) for x, b in sec], (0, 0, 1))], STRAP)
        for (x0, b0), (x1, b1) in zip(sec, sec[1:]): face([(x0, y + b0, .03), (x1, y + b1, .03), (x1, y + b1, .088), (x0, y + b0, .088)], ((b0 and 0), (b0 + b1), 0) if abs(b0 - b1) < .05 else (1, 0, 0), STRAP)
        round_([(0, y - .126), (.088, y - .126), (.088, y + .126), (0, y + .126)], STRAP, 12); rivets([(x, y, .088) for x in (.17, .30, .43)], BRIGHT, .034, .026)
    rivets([(X + s * .745, Y + t * .97, .03) for s in (-1, 1) for t in (-1, 1)][2:], BRIGHT, .034, .026)
    # what one sees of it from inside: four bolts a side, the rods between them, a wheel of brass
    for s in (-1, 1): x = X + s * .40; blk(x - .03, x + .03, .30, 1.90, -.40, -.35, STRAP, 'xXyYz')
    for y in (.45, .88, 1.32, 1.75):
        for s in (-1, 1): a, b = sorted((X + s * .36, X + s * .64)); tube([(a, y, -.385), (b, y, -.385)], .034, BRIGHT(), seg=8, res=1, smooth_=False)
    round_([(.17, -.35), (.17, -.385), (.13, -.395), (.0001, -.395)], BRASS, 14, (X, Y), 'z')
@part
def wheel():                                                            # what one turns: its own middle is 0. Like that of a ship
    R_ = .255; tube([(R_ * cos(a), R_ * sin(a), 0) for a in span(0, TAU, 20)[:-1]], .021, BRASS(), seg=6, res=1, closed=True)
    for i in range(6): a = TAU * i / 6 + .2; c, s = cos(a), sin(a); tube([(c * r, s * r, 0) for r in (.05, .27, .33, .39)], .014, BRASS(), seg=6, res=1, radii=[1.1, .85, 1.5, .9])
    round_([(.0001, -.03), (.066, -.03), (.072, .0), (.062, .03), (.03, .046), (.0001, .05)], BRASS, 14, (0, 0), 'z')


# ---------------------------------------------------------------- a window without its wall above: the frame that still stands on the sill, 1 x 1, y 0 = the sill
@part
def winframe():
    w = .035
    for s in (-1, 1): blk(s * .5 - (0 if s < 0 else .07), s * .5 + (.07 if s < 0 else 0), 0, 1, -.045, .045, WOOD, 'xXzZY')
    blk(-.43, .43, .93, 1, -.045, .045, WOOD, 'yYzZ'); blk(-.43, .43, 0, .05, -.05, .05, WOOD, 'YzZ'); blk(-.43, .43, .60, .64, -.025, .025, WOOD, 'yYzZ'); blk(-w / 2, w / 2, .05, .60, -.02, .02, WOOD, 'xXzZ')
@part
def sill(): prof([(.15, -.10), (.205, -.085), (.205, -.02), (.15, .0), (-.15, .005), (-.18, -.005), (-.18, -.045), (-.15, -.05)], STONE, -.5, .5, (-1, 1))


run('bank')
