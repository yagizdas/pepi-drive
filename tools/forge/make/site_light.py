"""One or two pieces each for the places without a job of their own: laundry, coach stop, house on its head, shop for round things, bunker, rest home, car show, ambulance (src/art/light.js and ambulance() in src/art/robots.js put them up)"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
from mathutils.geometry import tessellate_polygon
DARK, STEEL, GLASS = '#2e2b28', '#9a9a92', '#39474a'


# ------------------------------------------------------------------ shapes that leave out what nobody sees
def quads(l, mat):
    """flat faces [(corners, roughly where it looks), ...]"""
    P, N, I = [], [], []
    for f, n in l:
        f = [v3(p) for p in f]; k = sum((np.cross(f[i] - f[0], f[i + 1] - f[0]) for i in range(1, len(f) - 1)), np.zeros(3)); f = f if k.dot(v3(n)) > 0 else f[::-1]; k = unit(k if k.dot(v3(n)) > 0 else -k); o = len(P); P += f; N += [k] * len(f); I += [x for i in range(1, len(f) - 1) for x in (o, o + i, o + i + 1)]
    K._raw(P, N, I, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); q = lambda a, n: ([c(*p) for p in a], n)
    A = dict(x=q([(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], (-1, 0, 0)), X=q([(1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)], (1, 0, 0)), y=q([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (0, -1, 0)), Y=q([(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0)), z=q([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], (0, 0, -1)), Z=q([(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (0, 0, 1))); quads([A[k] for k in f], mat)
AX = {'y': lambda a, h, r: (r * cos(a), h, -r * sin(a)), 'z': lambda a, h, r: (r * cos(a), r * sin(a), h), 'x': lambda a, h, r: (h, r * cos(a), r * sin(a)), '-x': lambda a, h, r: (-h, r * cos(a), -r * sin(a)), '-z': lambda a, h, r: (-r * cos(a), r * sin(a), -h)}
def spin(pts, mat, n=16, axis='z', at_=(0, 0, 0), a0=0.):
    """turned round an axis: [(radius, height), ...], up the outside and then inwards over the top. Round wherever it bends less than 50 degrees"""
    T = AX[axis]; B = [unit(np.array([h1 - h0, r0 - r1, 0.])) for (r0, h0), (r1, h1) in zip(pts, pts[1:])]; P, N, I = [], [], []
    for i, ((r0, h0), (r1, h1)) in enumerate(zip(pts, pts[1:])):
        ends = []
        for j, (r, h) in ((i - 1, (r0, h0)), (i + 1, (r1, h1))): k = B[i]; k = unit(k + B[j]) if 0 <= j < len(B) and k.dot(B[j]) > .64 else k; ends.append((r, h, k))
        o = len(P)
        for m in range(n + 1):
            a = a0 + TAU * m / n
            for r, h, k in ends: P.append(tuple(v3(T(a, h, r)) + v3(at_))); N.append(T(a, k[1], k[0]))
        for m in range(n): q = o + m * 2; I += [q, q + 2, q + 1] if r1 < 1e-6 else [q, q + 3, q + 1] if r0 < 1e-6 else [q, q + 2, q + 1, q + 1, q + 2, q + 3]
    K._raw(P, N, I, mat)
def face(o, z, mat, n=1):
    """a flat outline [(x, y), ...] that looks along z"""
    V = [(x, y, z) for x, y in o]; I = []
    for a, b, c in tessellate_polygon([[Vector((x, y, 0)) for x, y in o]]): w = np.cross(np.subtract(V[b], V[a]), np.subtract(V[c], V[a]))[2] * n; I += [a, b, c] if w > 0 else [a, c, b]
    K._raw(V, [(0, 0, n)] * len(V), I, mat)
def edge(o, z0, z1, mat):
    """the edge of an outline that runs against the clock"""
    quads([([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (b[1] - a[1], a[0] - b[0], 0)) for a, b in zip(o, o[1:] + o[:1])], mat)
def tubes(pts, rad, mat, n=6): tube(pts, rad, mat, seg=n, res=1, smooth_=False)
def disc(r, x, y, z, mat, n=10): K._raw([(x, y, z)] + [(x + r * cos(i / n * TAU), y + r * sin(i / n * TAU), z) for i in range(n)], [(0, 0, 1)] * (n + 1), [k for i in range(n) for k in (0, 1 + i, 1 + (i + 1) % n)], mat)


# ------------------------------------------------------------------ the laundry: the front of a washing machine as large as a cartwheel, and the pipes over the machines
@part
def porthole():
    spin([(.64, 0), (.64, .07), (.60, .10), (.52, .10)], M('steel', '#ffffff', 'ring'), 20); spin([(.52, .10), (.50, .13), (.45, .13), (.42, .05)], M('bare', '#d8d8d2'), 20)
    n = 20; c = [(.42 * cos(i / n * TAU), .42 * sin(i / n * TAU)) for i in range(n)]; face([p for p in c if p[1] > -.05], .05, M('plastic', '#33474c')); face([p for p in c if p[1] < .005], .051, M('plastic', '#7fb0b4'))
    for x, y, r in ((-.16, .07, .055), (.05, .12, .075), (.20, .04, .045)): disc(r, x, y, .056, M('plastic', '#dfeae6'), 8)
    blk(.44, .60, -.05, .05, .10, .165, M('bare', '#c9c9c2'), 'xXyYZ')
@part
def pipes():                                                            # 2.6 long, on a wall: cold and hot, four taps
    for y, k in ((0, '#8fa6b0'), (.13, '#b08a78')): tubes([(-1.3, y, .06), (1.3, y, .06)], .020, M('steel', k))
    for i in range(4): x = -.99 + i * .66; tubes([(x, .0, .06), (x, -.20, .06)], .014, M('bare', '#b9b9b2'), 4); spin([(.035, .010), (0, .020)], M('plastic', '#a5483a' if i % 2 else '#4a7285'), 6, 'z', (x, -.10, .075))
    for x in (-1.2, 0, 1.2): blk(x - .02, x + .02, -.05, .18, 0, .04, M('steel', '#8d8a80'), 'xXyY')


# ------------------------------------------------------------------ the stop: a coach in enamel, 1.7 long, plain behind
@part
def coach():
    o = [(-.85, .10), (.82, .10), (.85, .16), (.84, .36), (.76, .60), (.70, .64), (-.78, .64), (-.85, .58)]; W, B = M('sheet', '#e6dcc0'), M('sheet', '#ffffff', 'paint'); edge(o, -.02, .02, M('steel', '#77756c'))
    for n in (1, -1):
        z = .02 * n; face(o, z, B, n); e = z + .006 * n; f = lambda l, m, e=e: face(l, e, m, n); f([(-.82, .25), (.845, .25), (.845, .31), (-.82, .31)], W)
        if n < 0: continue
        for i in range(5): x = -.77 + i * .265; f([(x, .37), (x + .23, .37), (x + .23, .57), (x, .57)], M('plastic', '#33454a'))
        f([(.57, .37), (.80, .37), (.74, .57), (.57, .57)], M('plastic', '#33454a'))
        for x in (-.50, .52): c = [(cos(i / 10 * TAU), sin(i / 10 * TAU)) for i in range(10)]; f([(x + .13 * a, .10 + .13 * b) for a, b in c], M('sheet', DARK), e + .004 * n); f([(x + .06 * a, .10 + .06 * b) for a, b in c], W, e + .008 * n)
    for x in (-.45, .45): blk(x - .02, x + .02, -.28, .12, -.045, -.022, M('steel', '#5d5a52'), 'xXzZ')


# ------------------------------------------------------------------ round things: a window for a gable, a tyre as tall as a door, a wheel with teeth
@part
def rose():
    F_ = M('wood', '#ffffff', 'trim'); spin([(.46, 0), (.45, .055), (.36, .060), (.35, .012)], F_, 14); disc(.35, 0, 0, .012, M('plastic', GLASS), 14); blk(-.35, .35, -.018, .018, .012, .045, F_, 'yYZ'); blk(-.018, .018, -.35, .35, .012, .045, F_, 'xXZ')
@part
def tyre():
    R = M('plastic', '#35322f'); spin([(.84, -.22), (1.22, -.28), (1.37, -.15), (1.37, .15), (1.22, .28), (.84, .22)], R, 22)
    for s in ('z', '-z'):
        spin([(.84, .22), (.74, .10), (.26, .08), (.20, .16), (0, .17)], M('sheet', '#ffffff', 'disc'), 14, s)
    for s in (-1, 1): quads([([(s * .42, -1.40, -.30), (s * .70, -1.40, -.30), (s * .70, -1.19, -.30)], (0, 0, -1)), ([(s * .42, -1.40, .30), (s * .70, -1.40, .30), (s * .70, -1.19, .30)], (0, 0, 1)), ([(s * .70, -1.40, -.30), (s * .70, -1.40, .30), (s * .70, -1.19, .30), (s * .70, -1.19, -.30)], (s, 0, 0)), ([(s * .42, -1.40, -.30), (s * .42, -1.40, .30), (s * .70, -1.19, .30), (s * .70, -1.19, -.30)], (-s, 1, 0))], M('wood', '#8a7355'))
@part
def cog():
    n = 9; o = []
    for i in range(n): o += [(r * cos((i + k) / n * TAU), r * sin((i + k) / n * TAU)) for r, k in ((.40, -.30), (.50, -.17), (.50, .17), (.40, .30))]
    edge(o, 0, .05, M('sheet', '#a8a498')); face(o, .05, M('sheet', '#ffffff', 'paint')); spin([(.31, .05), (.28, .064)], M('bare', '#c9c6ba'), 16)


# ------------------------------------------------------------------ the bunker: stripes over the door, a hat for the air pipe
@part
def hazard():
    blk(-.66, .66, 0, .17, 0, .03, M('steel', '#c9982a'), 'xXyYZ'); quads([([(x, 0, .033), (x + .10, 0, .033), (x + .20, .17, .033), (x + .10, .17, .033)], (0, 0, 1)) for x in [-.64 + i * .21 for i in range(6)]], M('steel', DARK))
@part
def cowl(): B = M('steel', '#ffffff', 'paint'); spin([(.17, 0), (.17, .05), (.11, .05)], B, 10, 'y'); spin([(.11, .05), (.11, .78)], B, 10, 'y'); spin([(.11, .74), (.31, .69)], M('steel', DARK), 10, 'y'); spin([(.31, .69), (.31, .77), (.20, .90), (0, .95)], B, 10, 'y')


# ------------------------------------------------------------------ the car show: a shell of pressed steel on one foot, bolted down. Its seat is where the box in services.js is (y .42 to .47)
@part
def seat():
    a = [(.25, .405), (.20, .462), (-.10, .445), (-.19, .475), (-.235, .60), (-.285, .93)]; b = [(z - .004, y - .022) if i < 3 else (z - .022, y - .006) for i, (z, y) in enumerate(a)]; S = M('steel', '#ffffff', 'paint'); w = .225; Q = []
    for l, s in ((a, 1), (b, -1)): Q += [([(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)], (0, s * (z0 - z1), s * (y1 - y0))) for (z0, y0), (z1, y1) in zip(l, l[1:])]
    Q += [([(s * w, a[i][1], a[i][0]), (s * w, a[i + 1][1], a[i + 1][0]), (s * w, b[i + 1][1], b[i + 1][0]), (s * w, b[i][1], b[i][0])], (s, 0, 0)) for s in (-1, 1) for i in range(5)]; Q.append(([(-w, a[5][1], a[5][0]), (w, a[5][1], a[5][0]), (w, b[5][1], b[5][0]), (-w, b[5][1], b[5][0])], (0, 1, 0))); quads(Q, S)
    D = M('steel', '#55534c'); spin([(.035, .06), (.035, .43)], D, 6, 'y'); blk(-.14, .14, .036, .062, -.14, .14, D, 'xXYzZ')


# ------------------------------------------------------------------ the ambulance. Measures: VAN in src/art/robots.js (its walls are there, so this has to stay inside them). Nose at +z, floor .5, roof 2.62 to 2.70, axles at z -.95 and 1.62
@part
def van():
    C, CH, T, IN, GR, D = M('steel', '#ddd6c3'), M('bare', '#c6c4bb'), M('plastic', GLASS), M('plain', '#d9d8ca'), M('sheet', '#4e7f58'), M('plain', DARK)
    X, Z0, Z1, FL, TOP = 1.08, -2.35, 1.02, .5, 2.62
    def half(x, top, r, low, n=3): return [(x, low)] + [(x - r + r * cos(a), top - r + r * sin(a)) for a in span(0, PI / 2, n + 1)]
    def arch(z, c, low, r=.41, y=.34): d = r * r - (z - c) ** 2; return max(low, y + math.sqrt(d)) if d > 0 else low
    # the box: a round shouldered tunnel, its front end drawn in
    zs = [Z0, -1.37, -1.30, -1.15, -.95, -.75, -.60, -.53, .94, 1.0, Z1]; ins = {.94: 0, 1.0: .022, Z1: .07}; V, fs = [], []
    for z in zs:
        h = half(X - ins.get(z, 0), 2.70 - ins.get(z, 0), .24, arch(z, -.95, .38)); V += [(x, y, z) for x, y in h] + [(-x, y, z) for x, y in h[::-1]]
    m = len(V) // len(zs); fs = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(zs) - 1) for j in range(m - 1)] + [[(len(zs) - 1) * m + j for j in range(m)]]; P = [v3(p) for p in V]; mid = v3((0, 1.5, -.6))
    shell(P, fs, C, mid, 50)
    # inside, and the face between the two at the back
    w = half(X - .06, TOP, .16, FL); L = [(x, y) for x, y in w] + [(-x, y) for x, y in w[::-1]]; zi = Z1 - .06; G2 = M('sheet', '#8fa892'); k = len(L)
    shell([v3((x, y, z)) for z in (Z0, zi) for x, y in L], [[j, j + 1, k + j + 1, k + j] for j in range(k - 1)], IN, None, 50, v3((0, 1.5, -.6))); quads([([(x, y, zi) for x, y in L], (0, 0, -1))], IN); quads([([(-1.02, FL + .004, Z0), (1.02, FL + .004, Z0), (1.02, FL + .004, zi), (-1.02, FL + .004, zi)], (0, 1, 0))], M('plastic', '#5f7a70'))
    o0 = [(x, y) for x, y in half(X, 2.70, .24, .38)]; o1 = [(x, y) for x, y in w]; o0 = o0 + [(-x, y) for x, y in o0[::-1]]; o1 = o1 + [(-x, y) for x, y in o1[::-1]]; quads([([(*o0[i], Z0), (*o0[i + 1], Z0), (*o1[i + 1], Z0), (*o1[i], Z0)], (0, 0, -1)) for i in range(len(o0) - 1)], C); quads([([(-X, .38, Z0), (X, .38, Z0), (1.02, FL + .004, Z0), (-1.02, FL + .004, Z0)], (0, 0, -1))], C)
    for s in (-1, 1): quads([([(s * 1.014, FL + .004, Z0 + .01), (s * 1.014, FL + .004, zi), (s * 1.014, 1.35, zi), (s * 1.014, 1.35, Z0 + .01)], (-s, 0, 0))], G2)
    quads([([(-1.014, FL, zi - .006), (1.014, FL, zi - .006), (1.014, 1.35, zi - .006), (-1.014, 1.35, zi - .006)], (0, 0, -1))], G2); quads([([(-.40, 1.62, zi - .012), (.40, 1.62, zi - .012), (.40, 2.02, zi - .012), (-.40, 2.02, zi - .012)], (0, 0, -1))], T)
    # the cab: one sheet from the bumper over bonnet, screen and roof, round at both sides
    pr = [(2.27, .46), (2.345, .62), (2.345, .98), (2.30, 1.09), (2.16, 1.155), (1.64, 1.25), (1.57, 1.30), (1.19, 1.90), (1.11, 1.975), (1.0, 2.0)]; hw = .94; cols = [(hw, .075), (hw - .022, .022), (hw - .075, 0)]; cols = cols + [(-x, d) for x, d in cols[::-1]]; V = []; n = len(pr)
    for i, (z, y) in enumerate(pr): a, b = pr[max(0, i - 1)], pr[min(n - 1, i + 1)]; t = unit(np.array([b[0] - a[0], b[1] - a[1], 0.])); nz, ny = t[1], -t[0]; V += [v3((x, y - ny * d, z - nz * d)) for x, d in cols]
    m = len(cols); shell(V, [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n - 1) for j in range(m - 1)], C, v3((0, 1.0, 1.5)), 42)
    for s, c in ((1, 0), (-1, m - 1)):
        up = [(float(V[i * m + c][2]), float(V[i * m + c][1])) for i in range(n)]; ar = [(z, arch(z, 1.62, .42)) for z in (1.0, 1.215, 1.27, 1.42, 1.62, 1.82, 1.97, 2.025)]; o = up + ar; I = tessellate_polygon([[Vector((a, b, 0)) for a, b in o]]); P = [(s * hw, y, z) for z, y in o]; J = []
        for a, b, d in I: q = np.cross(np.subtract(P[b], P[a]), np.subtract(P[d], P[a]))[0] * s; J += [a, b, d] if q > 0 else [a, d, b]
        K._raw(P, [(s, 0, 0)] * len(P), J, C)
        side = lambda l, e, mt: quads([([(s * (hw + e), y, z) for z, y in l], (s, 0, 0))], mt); side([(1.07, 1.24), (1.58, 1.24), (1.21, 1.84), (1.07, 1.84)], .003, D); side([(1.10, 1.27), (1.525, 1.27), (1.195, 1.81), (1.10, 1.81)], .007, T); side([(1.06, .80), (1.075, .80), (1.075, 1.24), (1.06, 1.24)], .003, D); side([(1.07, 1.215), (2.10, 1.095), (2.10, 1.075), (1.07, 1.195)], .004, CH); blk(*sorted((s * hw, s * (hw + .03))), 1.10, 1.125, 1.14, 1.27, CH, ('X' if s > 0 else 'x') + 'yYzZ')
        tubes([(s * .93, 1.33, 1.44), (s * 1.06, 1.36, 1.50)], .011, D, 4); blk(s * 1.08 - .075, s * 1.08 + .075, 1.27, 1.53, 1.49, 1.525, D); quads([([(s * 1.08 - .06, 1.285, 1.488), (s * 1.08 + .06, 1.285, 1.488), (s * 1.08 + .06, 1.515, 1.488), (s * 1.08 - .06, 1.515, 1.488)], (0, 0, -1))], T)
        # wheels: dark houses over them, tyre, dish, hub. The one in front on the left is flat
        for z in (-.95, 1.62):
            xo = X if z < 0 else hw; x0, x1 = sorted((s * .60, s * (xo - .004))); blk(x0, x1, FL - .02 if z < 0 else .76, FL - .02 if z < 0 else .76, z - .41, z + .41, D, 'y'); quads([([(s * .60, .2, z - .45), (s * .60, .2, z + .45), (s * .60, .78, z + .45), (s * .60, .78, z - .45)], (s, 0, 0))] if z > 0 else [([(s * (X - .055), .46, z - .42), (s * (X - .055), .46, z + .42), (s * (X - .055), .78, z + .42), (s * (X - .055), .78, z - .42)], (s, 0, 0))], D)
            xw = .76 if z < 0 else .70; y = .27 if s < 0 and z > 0 else .34; ax = 'x' if s > 0 else '-x'; at_ = (s * xw, y, z); spin([(.33, -.09), (.345, .02), (.32, .10), (.215, .10)], M('plastic', '#32302d'), 14, ax, at_); spin([(.215, .10), (.165, .045), (.085, .06), (0, .12)], CH if z > 0 else M('steel', '#b9b4a4'), 10, ax, at_)
        # the folded back door, its window, hinges and handle
        x0, x1 = sorted((s * (X + .03), s * (X + .07))); f = 'X' if s > 0 else 'x'; blk(x0, x1, .57, 2.42, Z0 + .01, Z0 + .99, C); xo = s * (X + .07); quads([([(xo + s * e, a, b) for a, b in ((y0, z0), (y0, z1), (y1, z1), (y1, z0))], (s, 0, 0)) for e, y0, y1, z0, z1, _ in ((.003, 1.74, 2.28, Z0 + .22, Z0 + .78, 0),)], D); quads([([(xo + s * .007, a, b) for a, b in ((1.78, Z0 + .26), (1.78, Z0 + .74), (2.24, Z0 + .74), (2.24, Z0 + .26))], (s, 0, 0)), ], T)
        quads([([(xo + s * .004, a, b) for a, b in ((.92, Z0 + .01), (.92, Z0 + .99), (1.12, Z0 + .99), (1.12, Z0 + .01))], (s, 0, 0))], GR); blk(*sorted((xo, xo + s * .03)), 1.27, 1.30, Z0 + .74, Z0 + .92, CH, f + 'yYzZ')
        for y in (.80, 1.95): blk(*sorted((s * X, s * (X + .035))), y, y + .10, Z0 - .004, Z0 + .05, CH, 'yYzZ')
        # stripe and cross
        o = s * (X + .005); quads([([(o, a, b) for a, b in ((y0, z0), (y0, z1), (y1, z1), (y1, z0))], (s, 0, 0)) for y0, y1, z0, z1 in ((.92, 1.12, -1.33, .92), (1.55, 2.17, -.20, .0), (1.76, 1.96, -.41, -.20), (1.76, 1.96, 0., .21))], GR)
    # nose: screen, grille, lamps, bumper
    q = lambda x, t, e: (x, 1.30 + (1.90 - 1.30) * t + e * .535, 1.57 + (1.19 - 1.57) * t + e * .845); scr = lambda x, a, b, e, mt: quads([([q(-x, a, e), q(x, a, e), q(x * .985, b, e), q(-x * .985, b, e)], (0, .5, .8))], mt); scr(.80, .07, .97, .005, D); scr(.765, .12, .92, .010, T); quads([([q(-.012, .12, .014), q(.012, .12, .014), q(.012, .92, .014), q(-.012, .92, .014)], (0, .5, .8))], CH)
    quads([([(-.52, .68, 2.350), (.52, .68, 2.350), (.52, .96, 2.350), (-.52, .96, 2.350)], (0, 0, 1))], D)
    for i in range(4): blk(-.54, .54, .69 + i * .075, .715 + i * .075, 2.345, 2.372, CH, 'yYZ')
    for s in (-1, 1): spin([(.125, 0), (.125, .035), (.10, .045)], CH, 12, 'z', (s * .71, .82, 2.345)); spin([(.10, .045), (.06, .065), (0, .072)], M('tile', '#e6e0c8'), 12, 'z', (s * .71, .82, 2.345)); blk(s * .71 - .06, s * .71 + .06, .965, 1.005, 2.33, 2.36, M('plastic', '#c98a3a'), 'xXyYZ')
    box((1.96, .15, .09), (0, .53, 2.395), CH, r=.03); blk(-.55, .55, .24, .38, -2.1, 2.3, D, 'xXyzZ'); blk(-1.07, 1.07, .378, .38, -2.34, .98, D, 'y')
    # behind: step, and the sign with the cross on the roof
    box((1.5, .05, .42), (0, .235, Z0 - .18), M('bare', '#a9a8a0'), r=.012)
    for s in (-1, 1): blk(s * .6 - .025, s * .6 + .025, .225, .34, Z0 - .30, Z0 + .3, D, 'xXz')
    # inside: a bench with a cushion, a cupboard with three doors, a rail for the hands, two lamps
    blk(.67, 1.012, FL + .004, .90, -1.40, .50, M('sheet', '#7d9a8e'), 'xzZ'); box((.37, .07, 1.92), (.833, .935, -.45), M('plastic', '#3c3a36'), r=.02); blk(.73, 1.02, 1.70, 2.20, -1.05, .45, M('sheet', '#cfc9b6'), 'xyYzZ')
    for i in range(3): z = -.80 + i * .5; quads([([(.726, a, b) for a, b in ((1.73, z - .225), (1.73, z + .225), (2.17, z + .225), (2.17, z - .225))], (-1, 0, 0))], M('sheet', '#ece6d4')); blk(.705, .726, 1.90, 2.0, z + .16, z + .18, CH, 'xyYzZ')
    quads([([(.722, a, b) for a, b in l], (-1, 0, 0)) for l in (((1.85, -.335), (1.85, -.265), (2.05, -.265), (2.05, -.335)), ((1.915, -.40), (1.915, -.335), (1.985, -.335), (1.985, -.40)), ((1.915, -.265), (1.915, -.20), (1.985, -.20), (1.985, -.265)))], M('sheet', '#a8402f'))
    tubes([(-.1, TOP - .09, -1.9), (-.1, TOP - .09, .5)], .014, CH, 6)
    for z in (-1.85, -.7, .45): blk(-.108, -.092, TOP - .08, TOP, z - .01, z + .01, CH, 'xXzZ')
    for z, l in ((-1.4, 1.), (.2, .7)): blk(.22, .38, TOP - .03, TOP, z - l / 2 - .02, z + l / 2 + .02, M('steel', '#b9b6aa'), 'xXzZ'); blk(.24, .36, TOP - .034, TOP - .03, z - l / 2, z + l / 2, M('glow', '#dff5df'), 'y')
    spin([(.17, 2.69), (.17, 2.73), (.13, 2.745)], M('plastic', DARK), 9, 'y', (0, 0, .6)); spin([(.125, 2.74), (.12, 2.87), (.085, 2.92), (0, 2.935)], M('glow', '#8df0a0'), 9, 'y', (0, 0, .6))
    r = [(.27 * cos(i / 16 * TAU), 2.70 + .36 + .27 * sin(i / 16 * TAU)) for i in range(16)]; zs = Z0 + .16; edge(r, zs - .02, zs + .02, CH); face(r, zs - .02, M('sheet', '#e9e2cf'), -1); face(r, zs + .02, M('sheet', '#e9e2cf')); blk(-.03, .03, 2.69, 2.82, zs - .015, zs + .015, D, 'xXzZ')
    for w_, h_ in ((.06, .19),): face([(-w_, 3.06 - h_), (w_, 3.06 - h_), (w_, 3.06 - w_), (h_, 3.06 - w_), (h_, 3.06 + w_), (w_, 3.06 + w_), (w_, 3.06 + h_), (-w_, 3.06 + h_), (-w_, 3.06 + w_), (-h_, 3.06 + w_), (-h_, 3.06 - w_), (-w_, 3.06 - w_)], zs - .026, M('glow', '#7fe693'), -1)


def shell(V, fs, mat, mid, sharp, inner=None):
    """a surface out of corners and faces, smooth wherever it bends less than `sharp`. It looks away from mid (or towards inner)"""
    V = [v3(p) for p in V]; n = []; F_ = []
    for f in fs:
        k = sum((np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)), np.zeros(3)); c = sum(V[i] for i in f) / len(f); d = (inner - c) if inner is not None else (c - mid); d = v3((d[0], d[1], 0)) if len(f) == 4 and abs(unit(k)[2]) < .3 else d
        if k.dot(d) < 0: f, k = f[::-1], -k
        F_.append(f); n.append(k)
    by = {}
    for i, f in enumerate(F_):
        for v in f: by.setdefault(v, []).append(i)
    P, N, I = [], [], []; cs = cos(math.radians(sharp))
    for i, f in enumerate(F_):
        u = unit(n[i]); o = len(P)
        for v in f: P.append(V[v]); N.append(unit(sum((n[j] for j in by[v] if unit(n[j]).dot(u) > cs), np.zeros(3))))
        I += [x for j in range(1, len(f) - 1) for x in (o, o + j, o + j + 1)]
    K._raw(P, N, I, mat)


run('light')
