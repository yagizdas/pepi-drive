"""Booths, shelters and machines beside the road (src/art/side/posts.js puts them up): the kiosk with its queue of robots, the toll booth, the telephone box, the bus shelter, the lone vending machine, the caravan

Every object is a part of its own, at its own origin. Long ones are one metre and are stretched. The caravan is cut along the joints of its sheets, so that each piece can leave with the wall that breaks.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
DARK, IRON, WORN, BRASS, CREAM, INK, RUBBER = '#35322e', '#6f716c', '#a3a29a', '#b08a48', '#d9cba6', '#211e1b', '#2b2826'
W_ = '#ffffff'


# ------------------------------------------------------------------ surfaces made of few faces
def patch(fs, mat, sharp=50):
    """[(corners, roughly where it looks), ...]: corners in the same place are one, so edges flatter than `sharp` are shaded round"""
    V, at_, I = [], {}, []
    for p, n in fs:
        p = [v3(q) for q in p]; k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); p = p if k.dot(v3(n)) > 0 else p[::-1]; f = []
        for q in p:
            key = tuple(np.round(q, 5)); f.append(at_.setdefault(key, len(V)))
            if f[-1] == len(V): V.append(tuple(map(float, q)))
        I.append(f)
    me = bpy.data.meshes.new('p'); me.from_pydata([g(v) for v in V], [], I); o = bpy.data.objects.new('p', me); F.put(o, mat); o['sharp'] = sharp; me.polygons.foreach_set('use_smooth', [True] * len(I)); return take(o)


def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTF', sharp=50):
    """a box with only some of its faces. F +z, K -z, T up, B down"""
    f = {'F': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), 'K': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'T': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), 'B': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
        'L': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)), 'R': ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0))}; return patch([f[s] for s in sides], mat, sharp)


def exact(quads, mat):
    """[(four points, four normals), ...] with the shading given"""
    P, N, I = [], [], []
    for p, n in quads:
        p = [v3(a) for a in p]; n = [unit(v3(a)) for a in n]; o = len(P); w = np.cross(p[1] - p[0], p[2] - p[0]).dot(n[0] + n[2]) >= 0; P += [tuple(a) for a in p]; N += [tuple(a) for a in n]; I += [o, o + 1, o + 2, o, o + 2, o + 3] if w else [o, o + 2, o + 1, o, o + 3, o + 2]
    K._raw(P, N, I, mat)


def post_(w, h, mat, y0=0., e=.008, caps=''):
    """an upright square tube with broken edges, no ends unless asked for"""
    a = w / 2; b = a - e; s = [(b, -a), (a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a)]; c = [((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2) for p, q in zip(s, s[1:] + s[:1])]
    fs = [([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0 + h, q[1]), (p[0], y0 + h, p[1])], n) for p, q, n in zip(s, s[1:] + s[:1], c)]
    if 'T' in caps: fs.append(([(x, y0 + h, z) for x, z in s], (0, 1, 0)))
    patch(fs, mat, 30)


def pipe_(pts, mat, k=6, caps='ab', sharp=50):
    """a round bar of few faces through [(point, radius), ...]; caps: a the first end, b the last"""
    Q = [v3(q) for q, _ in pts]; n = len(Q); u = None; R = []
    for i, (q, r) in enumerate(pts):
        d = unit(Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]); u = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1))) if u is None else unit(u - d * u.dot(d)); w = np.cross(d, u); R.append([Q[i] + (u * cos((j + .5) / k * TAU) + w * sin((j + .5) / k * TAU)) * r for j in range(k)])
    fs = []
    for i in range(n - 1):
        d = unit(Q[i + 1] - Q[i]); t = (pts[i][1] - pts[i + 1][1]) / max(1e-4, np.linalg.norm(Q[i + 1] - Q[i]))
        for j in range(k): l = (j + 1) % k; c = unit(R[i][j] + R[i][l] + R[i + 1][j] + R[i + 1][l] - 2 * Q[i] - 2 * Q[i + 1]); fs.append(([R[i][j], R[i][l], R[i + 1][l], R[i + 1][j]], c + d * t))
    if 'a' in caps: fs.append((R[0], Q[0] - Q[1]))
    if 'b' in caps: fs.append((R[-1], Q[-1] - Q[-2]))
    patch(fs, mat, sharp)


# ------------------------------------------------------------------ for both booths
@part
def corner():                                                            # of a wooden wall, one metre: origin on the edge
    m = M('wood', W_, 'trim'); a, t = .07, .021; patch([([(-a, y0, t), (t, y0, t), (t, y1, t), (-a, y1, t)], (0, 0, 1)) for y0, y1 in ((0, 1),)] + [([(t, 0, t), (t, 0, -a), (t, 1, -a), (t, 1, t)], (1, 0, 0)), ([(-a, 0, t), (-a, 0, 0), (-a, 1, 0), (-a, 1, t)], (-1, 0, 0)), ([(t, 0, -a), (0, 0, -a), (0, 1, -a), (t, 1, -a)], (0, 0, -1))], m, 20)


@part
def rail():                                                              # along a wall, one metre: a moulding that throws off the rain
    m = M('wood', W_, 'trim'); s = [(-.028, 0), (-.028, .026), (.006, .044), (.028, .03), (.034, 0)]; patch([([(-.5, a, z), (.5, a, z), (.5, b, w), (-.5, b, w)], (0, (z - w), (b - a))) for (a, z), (b, w) in zip(s, s[1:])], m, 25)


@part
def shelf():                                                             # what one puts one's elbows on, one metre, two brackets: origin at the middle of its top, its back at z -.15
    box((1, .036, .3), (0, -.018, 0), M('wood', W_, 'plank'), r=.008)
    for s in (-.36, .36): patch([([(s - .018, -.036, -.15), (s - .018, -.20, -.15), (s - .018, -.036, .08)], (-1, 0, 0)), ([(s + .018, -.036, -.15), (s + .018, -.20, -.15), (s + .018, -.036, .08)], (1, 0, 0)), ([(s - .018, -.20, -.15), (s + .018, -.20, -.15), (s + .018, -.036, .08), (s - .018, -.036, .08)], (0, -1, 1))], M('wood', '#c9c0b0', 'trim'))


@part
def signboard():                                                         # a painted board in a frame, 2 x .4: origin at the middle of its foot, its face at z .03
    plate([(-.985, .012), (.985, .012), (.985, .30), (.90, .388), (-.90, .388), (-.985, .30)], .03, (0, 0, .01), M('wood', W_, 'board'), r=.003)
    f = M('wood', W_, 'edge')
    for a, b in (((-1, 0), (1, 0)), ((1, 0), (1, .306)), ((1, .306), (.905, .405)), ((.905, .405), (-.905, .405)), ((-.905, .405), (-1, .306)), ((-1, .306), (-1, 0))):
        d = math.hypot(b[0] - a[0], b[1] - a[1]); brick((d + .02, .03, .05), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .012), f, (0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
    for s in (-.7, .7): brick((.03, .1, .16), (s, -.01, -.09), M('steel', IRON))


# ------------------------------------------------------------------ the kiosk
@part
def q_roof():                                                            # 2.9 x 2.5, origin at the middle of its underside
    X, Z, e = 1.47, 1.27, .15; crate(-X + .02, X - .02, 0, .01, -Z + .02, Z - .02, M('wood', '#8f8574'), 'B'); crate(-X, X, 0, e, -Z, Z, M('wood', W_, 'trim'), 'LRFK', 30)
    o = .05; a, b, y0, y1 = X + o, Z + o, e, .56; rx = .42; m = M('sheet', W_, 'roof'); E = [(-a, y0, b), (a, y0, b), (a, y0, -b), (-a, y0, -b)]; R0, R1 = (-rx, y1, 0), (rx, y1, 0)
    patch([([E[0], E[1], R1, R0], (0, 1, 1)), ([E[2], E[3], R0, R1], (0, 1, -1)), ([E[1], E[2], R1], (1, 1, 0)), ([E[3], E[0], R0], (-1, 1, 0))], m, 10); patch([([E[i], E[(i + 1) % 4], tuple(v3(E[(i + 1) % 4]) - (0, .03, 0)), tuple(v3(E[i]) - (0, .03, 0))], n) for i, n in enumerate(((0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)))], m, 10); crate(-a, a, y0 - .03, y0 - .03, -b, b, M('wood', '#6f6656'), 'B')
    def seam(p, q): p, q = v3(p), v3(q); d = unit(q - p); s = unit(np.cross(d, (0, 1, 0))); u = np.cross(s, d); w, h = .014, .03; patch([([p - s * w, q - s * w, q + u * h, p + u * h], -s + u), ([p + s * w, q + s * w, q + u * h, p + u * h], s + u)], m, 20)
    for p, q in ((E[0], R0), (E[1], R1), (E[2], R1), (E[3], R0), (R0, R1)): seam(p, q)
    for s in (1, -1):                                                    # the standing seams of the tin
        for x in (-1.0, -.5, 0, .5, 1.0):
             t = 1 if abs(x) < rx else (a - abs(x)) / (a - rx); seam((x, y0, s * b), (x, y0 + (y1 - y0) * t * .985, s * b * (1 - t * .985)))
        for z in (-.6, 0, .6): t = 1 - abs(z) / b; t = min(t, .97); seam((s * a, y0, z), (s * (a - (a - rx) * t), y0 + (y1 - y0) * t, z))
    lathe([(.0, .15), (.035, .125), (.045, .09), (.03, .055), (.014, .04), (.05, .0), (.06, -.02)], (0, y1 + .02, 0), M('steel', W_, 'trim'), seg=8)


@part
def awning():                                                            # 1.9 wide over a window, origin at the wall, at its top: eleven stripes, a scalloped edge, two arms
    n, w = 11, 1.9; d, f = .58, .30; x = lambda i: -w / 2 + w * i / n; Y = lambda t: -f * t - .035 * sin(t * PI) * .8
    for k in (0, 1):
        q = []; m = M('plastic', ('#ffffff', '#d8cba8')[k], 'cloth' if k == 0 else None)
        for i in range(k, n, 2):
            for s in (1, -1):
                for t0, t1 in ((0, .5), (.5, 1)): q.append(([(x(i), Y(t0), d * t0), (x(i + 1), Y(t0), d * t0), (x(i + 1), Y(t1), d * t1), (x(i), Y(t1), d * t1)], [(0, s * 1, s * .5)] * 4))
                xm = (x(i) + x(i + 1)) / 2; h = w / n / 2; e = Y(1); q += [([(xm - h, e, d), (xm + h, e, d), (xm + h, e - .075, d), (xm - h, e - .075, d)], [(0, 0, s)] * 4), ([(xm - h, e - .075, d), (xm + h, e - .075, d), (xm + h * .55, e - .115, d), (xm - h * .55, e - .115, d)], [(0, 0, s)] * 4)]
        exact(q, m)
    i = M('steel', IRON); rod((-w / 2, -f - .004, d), (w / 2, -f - .004, d), .011, i, 6)
    for s in (-1, 1): rod((s * (w / 2 - .01), -.42, .03), (s * (w / 2 - .01), -f - .004, d), .009, i, 5); brick((.03, .09, .02), (s * (w / 2 - .01), -.42, .012), i)


@part
def grille():                                                            # brass in the pane, one speaks through it: origin in the middle
    b = M('bare', BRASS); n = 14; q = lambda r, z: [(r * cos(i / n * TAU), r * sin(i / n * TAU), z) for i in range(n)]; A, B_, C_ = q(.128, .0), q(.118, .018), q(.1, .006); m = lambda i: (cos((i + .5) / n * TAU), sin((i + .5) / n * TAU))
    patch([([X[i], X[(i + 1) % n], Y[(i + 1) % n], Y[i]], (m(i)[0] * s, m(i)[1] * s, .7)) for X, Y, s in ((A, B_, 1), (B_, C_, -.6)) for i in range(n)], b, 40); patch([(C_, (0, 0, 1))], M('plain', INK))
    for i in range(-2, 3): h = math.sqrt(.1 ** 2 - (i * .034) ** 2); crate(-h, h, i * .034 - .005, i * .034 + .005, .006, .014, b, 'TBF')


@part
def card():                                                              # .7 x .32 of card on a string: origin at the middle of its foot, its face at z 0
    crate(-.35, .35, 0, .32, -.006, 0, M('plain', '#d8ceb2'), 'LRTBFK'); s = M('plain', '#6b5c44')
    for k in (-1, 1): rod((k * .26, .31, -.003), (0, .47, -.003), .003, s, 3)


@part
def stanchion():
    pipe_([((0, 0, 0), .15), ((0, .02, 0), .15), ((0, .055, 0), .024), ((0, .85, 0), .02)], M('bare', W_, 'brass'), 9, ''); pipe_([((0, .85, 0), .034), ((0, .89, 0), .03), ((0, .93, 0), .036), ((0, .965, 0), .014)], M('bare', W_, 'brass'), 7, 'ab')
@part
def rope():                                                              # 1.6 from hook to hook, along x from the origin
    n = 7; X = [.07 + (1.6 - .14) * i / n for i in range(n + 1)]; pipe_([((x, -.16 * (1 - (x / .8 - 1) ** 2), 0), .019) for x in X], M('plastic', W_, 'rope'), 4, '', 89)
    for a, b in ((.03, .085), (1.57, 1.515)): pipe_([((a, -.006, 0), .015), ((b, -.03, 0), .026)], M('bare', BRASS), 5)


# ------------------------------------------------------------------ those who wait. One wheel each, they look along +z
def robot(lean=0, nod=0, tilt=0, turn_=0, arms=(0, 0), lid=.25):
    from mathutils import Matrix
    hd, i, d, ink, g_ = M('sheet', W_, 'head'), M('steel', IRON), M('plastic', RUBBER), M('plastic', INK), M('plastic', '#4b4844'); R = .2; A = math.radians(lean)
    pipe_([((x, R, 0), r) for x, r in ((-.045, .13), (-.034, .2), (.034, .2), (.045, .13))], d, 15, '', 60)
    for s in (-1, 1): pipe_([((s * .034, R, 0), .14), ((s * .088, R, 0), .03)], M('bare', WORN), 6, 'b', 30); crate(s * .075 - .007, s * .075 + .007, R - .02, .42, -.025, .025, i, 'LRFK')
    body = lambda p: (p[0], R + (p[1] - R) * cos(A) - p[2] * sin(A), (p[1] - R) * sin(A) + p[2] * cos(A)); vec = lambda p: tuple(v3(body(p)) - v3(body((0, 0, 0))))
    n = 9; P = [[body((r * cos((k + .5) / n * TAU) * 1.07, y, r * sin((k + .5) / n * TAU) * .88)) for k in range(n)] for r, y in ((.15, .395), (.184, .45), (.170, .76), (.075, .845))]
    patch([([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], vec((cos((k + 1) / n * TAU), t, sin((k + 1) / n * TAU)))) for a, b, t in zip(P, P[1:], (-.8, 0, 1.2)) for k in range(n)] + [(P[0], (0, -1, 0))], M('sheet', W_, 'body'), 42)
    def slab(x0, x1, y0, y1, z0, z1, m): F_ = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; patch([([body((*p, z1)) for p in F_], vec((0, 0, 1)))] + [([body((*F_[k], z0)), body((*F_[(k + 1) % 4], z0)), body((*F_[(k + 1) % 4], z1)), body((*F_[k], z1))], vec(((0, 1, 0, -1)[k], (-1, 0, 1, 0)[k], 0))) for k in range(4)], m, 20)
    slab(-.075, .075, .535, .665, .14, .168, M('steel', '#c9bd9c')); flat = lambda x0, x1, y0, y1, m: patch([([body((x, y, .1745)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], vec((0, 0, 1)))], m); flat(-.055, -.01, .60, .645, ink); flat(.022, .052, .61, .64, M('plastic', '#9c3a2a')); flat(-.05, .05, .562, .572, ink)
    pipe_([(body((0, .835, 0)), .05), (body((0, .91, 0)), .045)], g_, 7, '')
    E = Matrix.Rotation(math.radians(turn_), 3, 'Y') @ Matrix.Rotation(math.radians(lean + nod), 3, 'X') @ Matrix.Rotation(math.radians(tilt), 3, 'Z'); O = v3(body((0, .905, 0))); hp = lambda p: tuple(O + v3(tuple(E @ Vector(p)))); hn = lambda p: tuple(E @ Vector(p))
    a, b, c, e = .165, .215, .125, .04                                   # the head: a tin with round edges
    sec = [(-c, 0), (-c, b - e), (e - c, b), (c - e, b), (c, b - e), (c, 0)]; L = [[hp((x, y, z)) for z, y in sec] for x in (-a, a)]; mid = lambda k: ((sec[k][0] + sec[(k + 1) % 6][0]) / 2, (sec[k][1] + sec[(k + 1) % 6][1]) / 2)
    patch([([L[0][k], L[0][(k + 1) % 6], L[1][(k + 1) % 6], L[1][k]], hn((0, mid(k)[1] - .1, mid(k)[0]))) for k in range(6)] + [(L[0], hn((-1, 0, 0))), (L[1], hn((1, 0, 0)))], hd, 50)
    eye = lambda x, y, r, z1, k: pipe_([(hp((x, y, c - .02)), r), (hp((x, y, z1)), r * .93)], ink, k, ''); X, Y = .045, .115; eye(X, Y, .07, c + .05, 9); eye(-.088, .125, .034, c + .022, 6)
    for x, y, r, z, k, m in ((X, Y, .066, c + .05, 9, '#26231f'), (X, Y, .043, c + .053, 7, '#a9cac6'), (-.088, .125, .0317, c + .022, 6, '#c9a75c')): patch([([hp((x + r * cos((j + .5) / k * TAU), y + r * sin((j + .5) / k * TAU), z)) for j in range(k)], hn((0, 0, 1)))], M('bare' if m[1] > '8' else 'plastic', m))
    k = 6; r = .078; U = [(X + r * cos(PI * j / k), Y + r * sin(PI * j / k)) for j in range(k + 1)]; lo = Y + r * (.72 - .9 * lid); patch([([hp((*U[j], c - .01)), hp((*U[j + 1], c - .01)), hp((*U[j + 1], c + .066)), hp((*U[j], c + .066))], hn((cos(PI * (j + .5) / k), sin(PI * (j + .5) / k), 0))) for j in range(k)] + [([hp((x, max(y, lo) if 0 < j < k else lo, c + .066)) for j, (x, y) in enumerate(U)], hn((0, 0, 1)))], hd, 40)
    patch([([hp((x, y, c + .003)) for x, y in ((-.12, .045), (.02, .045), (.02, .055), (-.12, .055))], hn((0, 0, 1)))], ink)
    for s in (-1, 1): pipe_([(hp((s * (a - .005), .11, -.02)), .05), (hp((s * (a + .012), .11, -.02)), .042)], i, 6, 'b')
    pipe_([(hp((-.1, b - .01, -.05)), .006), (hp((-.115, b + .17, -.07)), .004)], i, 3, ''); pipe_([(hp((-.113, b + .15, -.068)), .004), (hp((-.115, b + .172, -.07)), .018), (hp((-.117, b + .194, -.072)), .004)], M('plastic', '#9c3a2a'), 4, '', 89)
    for s, (sh, el) in zip((-1, 1), arms):                               # shoulder forward by sh degrees, elbow bent by el
        S_ = v3(body((s * .175, .735, 0))); a1, a2 = math.radians(sh), math.radians(sh + el); o = v3((s * .05, 0, 0)); u = S_ + o + v3((s * .02, -.19 * cos(a1), .19 * sin(a1))); w = u + v3((-s * .01, -.17 * cos(a2), .17 * sin(a2))); v = unit(w - u); pipe_([(tuple(S_), .05), (tuple(S_ + o * 1.2), .034)], i, 6, 'b'); pipe_([(tuple(S_ + o * .8), .02), (tuple(u), .02), (tuple(w), .02)], g_, 4, '', 89); pipe_([(tuple(w - v * .02), .024), (tuple(w + v * .03), .032), (tuple(w + v * .08), .018)], i, 5, 'ab', 60)


@part
def robot_a(): robot(lean=0, nod=-4, arms=((-4, 14), (-4, 14)), lid=.2)
@part
def robot_b(): robot(lean=-2, nod=4, turn_=32, tilt=-12, arms=((62, 62), (-6, 10)), lid=.3)      # looks past the others, a hand before it
@part
def robot_c(): robot(lean=13, nod=34, arms=((-10, 4), (-16, 6)), lid=.95)      # has given up


# ------------------------------------------------------------------ the toll booth
@part
def t_roof():                                                            # 2.74 x 2.54 and .22 high, round at the corners: origin at the middle of its underside
    o = round_rect(2.74, 2.54, .32, 4); n = len(o); lv = [(.0, .05), (.03, .0), (.19, .0), (.22, .035)]; L = [[(x * (1 - 2 * i / 2.74), y, z * (1 - 2 * i / 2.54)) for x, z in o] for y, i in lv]; C = lambda k: ((o[k][0] + o[(k + 1) % n][0]) / 2, 0, (o[k][1] + o[(k + 1) % n][1]) / 2)
    for (a, b), m, q in (((0, 1), M('sheet', W_, 'trim'), -1), ((1, 2), M('sheet', W_, 'board'), 0), ((2, 3), M('sheet', W_, 'trim'), 2)): patch([([L[a][k], L[a][(k + 1) % n], L[b][(k + 1) % n], L[b][k]], (C(k)[0], q, C(k)[2])) for k in range(n)], m, 40)
    patch([(L[0], (0, -1, 0))], M('wood', '#a89c86')); patch([(L[3], (0, 1, 0))], M('bare', '#8a857b'))


@part
def meter():                                                             # where the current comes in: a box on the wall, its pipe goes into the ground. Origin at the wall, at the height of the ground
    s = M('steel', '#7c8078'); box((.26, .36, .12), (0, 1.3, .062), s, r=.01); brick((.13, .1, .01), (0, 1.38, .125), M('plain', '#c9c3ae')); brick((.02, .05, .02), (.09, 1.2, .128), M('steel', DARK)); cyl(.02, 1.3, (0, .47, .05), M('bare', WORN), seg=7, r=0); brick((.07, .02, .05), (0, .55, .03), M('bare', WORN)); cyl(.02, .8, (0, 1.88, .05), M('bare', WORN), seg=7, r=0)


# ------------------------------------------------------------------ the telephone box: 1.17 over its posts
@part
def p_slab(): crate(-.75, .75, -.30, .09, -.75, .75, M('concrete', '#a29b8c'), 'LRFK'); patch([([(-.75, .09, -.75), (.75, .09, -.75), (.75, .09, .75), (-.75, .09, .75)], (0, 1, 0))], M('concrete', '#a8a192')); crate(-.5, .5, .09, .1, -.5, .5, M('steel', '#5c5a52'), 'LRFKT')
@part
def p_post():                                                            # a corner: round outside, a groove where the panes sit. Origin in its middle; +x +z is outside
    m = M('steel', W_, 'paint'); a = .05; s = [(-a, a), (.012, a), (.036, .036), (a, .012), (a, -a), (-a * .2, -a), (-a * .2, -a * .2), (-a, -a * .2)]; n = len(s); c = [unit(np.cross(v3((q[0] - p[0], 0, q[1] - p[1])), (0, 1, 0))) for p, q in zip(s, s[1:] + s[:1])]
    c = [v if v.dot(v3(((p[0] + q[0]) / 2 + .01, 0, (p[1] + q[1]) / 2 + .01))) > 0 else -v for v, p, q in zip(c, s, s[1:] + s[:1])]; patch([([(p[0], .09, p[1]), (q[0], .09, q[1]), (q[0], 2.36, q[1]), (p[0], 2.36, p[1])], v) for v, p, q in zip(c, s, s[1:] + s[:1])], m, 46)
@part
def p_panel():                                                           # under a pane, .98 x .6, pressed in on both sides: origin at the middle of its foot
    m = M('steel', W_, 'paint'); X = .49
    for s in (-1, 1):
        z = s * .02; r = [(-X, 0), (X, 0), (X, .6), (-X, .6)]; i = [(-.37, .12), (.37, .12), (.37, .49), (-.37, .49)]; j = [(-.345, .145), (.345, .145), (.345, .465), (-.345, .465)]
        patch([([(*r[k], z), (*r[(k + 1) % 4], z), (*i[(k + 1) % 4], z), (*i[k], z)], (0, 0, s)) for k in range(4)], m, 10); patch([([(*i[k], z), (*i[(k + 1) % 4], z), (*j[(k + 1) % 4], z - s * .012), (*j[k], z - s * .012)], (0, 0, s)) for k in range(4)] + [([(*p, z - s * .012) for p in j], (0, 0, s))], m, 10)
    crate(-X, X, .585, .615, -.032, .032, m, 'TFKB')
@part
def p_bars():                                                            # what holds the panes: two across, one upright. Origin where the pane begins
    m = M('steel', W_, 'paint')
    for y in (.50, 1.0): crate(-.49, .49, y - .014, y + .014, -.02, .02, m, 'TBFK')
    crate(-.014, .014, .015, 1.5, -.018, .018, m, 'LRFK'); crate(-.49, .49, 1.49, 1.56, -.03, .03, m, 'BFK')
@part
def p_roof():                                                            # 1.3 wide, its underside at 0, a low dome on it
    m = M('steel', W_, 'paint'); o = round_rect(1.3, 1.3, .12, 2); n = len(o); lv = [(.0, .05), (.03, .0), (.27, .0), (.315, .06), (.39, .34)]; L = [[(x * (1 - i / .65), y, z * (1 - i / .65)) for x, z in o] for y, i in lv]
    q = []
    for j, (a, b) in enumerate(zip(L, L[1:])): q += [([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], (a[k][0] + a[(k + 1) % n][0], (-.5, 0, 1, 3)[j], a[k][2] + a[(k + 1) % n][2])) for k in range(n)]
    patch(q + [(L[-1], (0, 1, 0))], m, 38); patch([(L[0], (0, -1, 0))], M('plain', '#c9bda0'))
    for s in (-1, 1): crate(-.52, .52, .05 if s < 0 else .245, .065 if s < 0 else .26, .65, .664, M('bare', WORN), 'TBF')
    crate(-.16, .16, -.03, 0, -.16, .16, M('bare', WORN), 'LRFKB')
@part
def p_board():                                                           # carries the telephone: on the lower panel at the back. Origin at the middle of its foot
    m = M('steel', '#8b8c84'); crate(-.25, .25, .26, 1.10, -.008, .008, m, 'LRTBFK')
    for s in (-1, 1): crate(s * .17 - .02, s * .17 + .02, 0, .26, -.008, .008, m, 'LRFK')
    box((.5, .022, .2), (0, .24, .11), M('steel', W_, 'paint'), r=.006)
@part
def p_pole():                                                            # 6.4 high, its foot .4 in the ground; the arm runs along x. Origin at the ground
    w = M('wood', '#8d7358'); pipe_([((0, -.4, 0), .115), ((0, 5.94, 0), .085), ((0, 6.0, 0), .04)], w, 7, 'b'); brick((1.4, .1, .09), (0, 5.55, .12), w); i = M('steel', '#5f5a52')
    for s in (-1, 1): pipe_([((s * .42, 5.52, .12), .014), ((s * .05, 5.05, .08), .014)], i, 3, '')
    for x in (-.6, -.25, .6): pipe_([((x, 5.59, .12), .03), ((x, 5.65, .12), .045), ((x, 5.72, .12), .02)], M('tile', '#5f8a80'), 5, 'b')
@part
def tuft():                                                              # dry grass: origin at the ground
    rnd = np.random.RandomState(4); q = []
    for i in range(8): a = i * 2.4; l = .2 + .26 * rnd.rand(); r = .03 + .06 * rnd.rand(); t = .25 + .5 * rnd.rand(); d = v3((cos(a), 0, sin(a))); s = v3((-sin(a), 0, cos(a))); b = d * r; m = b + d * l * .35 * t + v3((0, l * .6, 0)); e = b + d * l * t + v3((0, l, 0)); w = .013; q += [([b - s * w, b + s * w, m + s * w * .8, m - s * w * .8], [d * .4 + v3((0, 1, 0))] * 4), ([m - s * w * .8, m + s * w * .8, e, e], [d * .4 + v3((0, 1, 0))] * 4)]
    exact(q, M('plain', '#a8935c')); exact([(p[::-1], [-v3(n[0]) * .2 + v3((0, .6, 0))] * 4) for p, n in q], M('plain', '#9a8550'))


# ------------------------------------------------------------------ the bus shelter
@part
def s_post(): post_(.07, 1, M('steel', W_, 'steel'))                     # one metre
@part
def s_foot(): crate(-.08, .08, 0, .012, -.08, .08, M('steel', W_, 'steel'), 'LRFKT')
@part
def s_rafter():                                                          # under the roof, z forward
    o = [(-.93, -.055), (.93, -.02), (.93, 0), (-.93, 0)]; m = M('steel', W_, 'steel'); patch([([(s * .025, y, z) for z, y in o], (s, 0, 0)) for s in (-1, 1)] + [([(-.025, a[1], a[0]), (.025, a[1], a[0]), (.025, b[1], b[0]), (-.025, b[1], b[0])], n) for a, b, n in ((o[0], o[1], (0, -1, 0)), (o[1], o[2], (0, 0, 1)), (o[3], o[0], (0, 0, -1)))], m, 20)
def ribbed(w):
    m = M('sheet', W_, 'paint'); ribs(w - .004, .80, .18, .024, .45, .14, m, (0, .06, -.004)); crate(-w / 2 + .002, w / 2 - .002, .06, .86, -.008, -.008, M('sheet', '#b9b4a8', 'paint'), 'K'); f = M('steel', W_, 'steel')
    for y in (.04, .88): crate(-w / 2, w / 2, y - .02, y + .02, -.022, .026, f, 'TBFK')
@part
def s_back(): ribbed(1.65)
@part
def s_side(): ribbed(1.30)
@part
def s_rail(): crate(-.5, .5, -.022, .022, -.022, .022, M('steel', W_, 'steel'), 'TBFK', 30)      # one metre, round the glass
@part
def s_roof():                                                            # 3.9 x 1.95, lying, ribs along z: its middle
    m = M('sheet', W_, 'roof'); ribs(3.84, 1.9, .32, .035, .36, .12, m, (0, .0, 0), flat=True); crate(-1.92, 1.92, -.004, -.004, -.95, .95, M('sheet', '#c9c4b6'), 'B'); f = M('steel', W_, 'paint')
    for s in (-1, 1): crate(-1.95, 1.95, -.05, .06, s * .96 - .018, s * .96 + .018, f, 'LRTBFK'); crate(s * 1.935 - .015, s * 1.935 + .015, -.05, .06, -.94, .94, f, 'LRTB')
@part
def s_shards():                                                          # what is left in a frame of 1.6 x 1, origin at the middle of its foot
    m = M('glass'); T_ = [(-.8, 0), (-.8, .62), (-.72, .30), (-.60, .34), (-.55, .1), (-.38, .06), (-.3, 0)], [(.8, 0), (.8, .36), (.70, .2), (.66, .06), (.5, .05), (.42, 0)], [(-.8, 1), (-.2, 1), (-.36, .9), (-.48, .93), (-.66, .76)], [(.8, 1), (.8, .8), (.62, .94), (.4, 1)]
    for l in T_: patch([([(x, y, .004) for x, y in l], (0, 0, 1))], m)
@part
def s_case():                                                            # a frame for what hangs in it, .5 x .72: origin at the middle of its foot, the sheet at z .03
    crate(-.27, .27, -.02, .74, .0, .022, M('steel', '#4f544e'), 'FK'); f = M('bare', WORN)
    for s in (-1, 1): crate(min(s * .253, s * .283), max(s * .253, s * .283), -.04, .76, 0, .04, f, 'LRTBF'); crate(-.253, .253, .36 + s * .385 - .014, .36 + s * .385 + .014, 0, .039, f, 'TBF')
@part
def s_stop():                                                            # the post of the stop: 2.9 high, a flag to +x. Origin at the ground
    f = M('steel', W_, 'steel'); pipe_([((0, -.1, 0), .03), ((0, 2.77, 0), .03), ((0, 2.80, 0), .012)], f, 8, 'b'); pipe_([((0, -.05, 0), .15), ((0, .03, 0), .14), ((0, .07, 0), .05)], M('concrete', '#9a9486'), 8, 'b')
    o = [(x + .385, y + 2.51) for x, y in round_rect(.66, .48, .05, 1)]; n = len(o); patch([([(x, y, s * .025) for x, y in o], (0, 0, s)) for s in (-1, 1)] + [([(*o[k], -.025), (*o[(k + 1) % n], -.025), (*o[(k + 1) % n], .025), (*o[k], .025)], (o[k][0] + o[(k + 1) % n][0] - .77, o[k][1] + o[(k + 1) % n][1] - 5.02, 0)) for k in range(n)], M('steel', W_, 'paint'), 30); brick((.40, .26, .03), (.25, 1.98, 0), M('steel', '#5b5e58'))
    


# ------------------------------------------------------------------ the lone machine
@part
def v_slab():                                                            # 2.6 x 1.8, its top at .09, one corner gone
    o = [(-1.3, .9), (.82, .9), (.98, .66), (1.3, .52), (1.3, -.9), (-1.3, -.9)]; i = [(x * .985, z * .98) for x, z in o]; n = len(o); m = M('concrete', '#a29b8c'); patch([([(o[k][0], -.25, o[k][1]), (o[(k + 1) % n][0], -.25, o[(k + 1) % n][1]), (o[(k + 1) % n][0], .07, o[(k + 1) % n][1]), (o[k][0], .07, o[k][1])], (o[k][0] + o[(k + 1) % n][0], 0, o[k][1] + o[(k + 1) % n][1])) for k in range(n)] + [([(o[k][0], .07, o[k][1]), (o[(k + 1) % n][0], .07, o[(k + 1) % n][1]), (i[(k + 1) % n][0], .09, i[(k + 1) % n][1]), (i[k][0], .09, i[k][1])], (o[k][0], 2, o[k][1])) for k in range(n)], m, 20); patch([([(x, .09, z) for x, z in i], (0, 1, 0))], m)
@part
def v_lump(): patch([([(-.2, -.1, .12), (.16, -.1, .16), (.12, .09, .1), (-.15, .07, .09)], (0, .3, 1)), ([(.16, -.1, .16), (.2, -.1, -.14), (.13, .08, -.09), (.12, .09, .1)], (1, .3, 0)), ([(.2, -.1, -.14), (-.17, -.1, -.15), (-.12, .1, -.09), (.13, .08, -.09)], (0, .3, -1)), ([(-.17, -.1, -.15), (-.2, -.1, .12), (-.15, .07, .09), (-.12, .1, -.09)], (-1, .3, 0)), ([(-.15, .07, .09), (.12, .09, .1), (.13, .08, -.09), (-.12, .1, -.09)], (0, 1, 0))], M('concrete', '#a29b8c'), 20)
@part
def v_post():                                                            # behind the machine, 2.3 high, an arm that carries the roof. Origin at the slab
    m = M('steel', W_, 'paint'); post_(.06, 2.28, m); crate(-.08, .08, 0, .012, -.08, .08, m, 'LRFKT'); pipe_([((0, 1.72, .02), .018), ((0, 2.33, .62), .018)], m, 5)
@part
def v_roof():                                                            # 1.72 x 1.3: origin at the middle of its back edge, it rises to the front
    m = M('sheet', W_, 'roof'); ribs(1.72, 1.3, .215, .032, .4, .12, m, (0, 0, .65), flat=True); crate(-.86, .86, -.003, -.003, 0, 1.3, M('sheet', '#c4bfb2'), 'B'); f = M('steel', W_, 'paint'); crate(-.87, .87, -.045, .045, 1.295, 1.325, f, 'LRTBFK')
    for z in (.1, .72): crate(-.84, .84, -.048, -.003, z - .02, z + .02, f, 'LRBFK')


# ------------------------------------------------------------------ the caravan. All of its shell in the frame of its middle on the ground: 4.9 long, 2.16 wide, its floor at .55, its roof at 2.67
L, W, Y0, H = 4.9, 2.16, .55, 2.12; DX, DW, DH = .55, .78, 1.74; RT, RB = .5, .16; AX, AY, AR = -.25, .29, .36
WINF, WINB = [(-1.45, 1.5, .7, 1.25), (1.72, .8, .7, 1.25)], [(-.15, 1.2, .6, 1.35), (-1.7, .8, .6, 1.35)]
def around(i, n=5, nb=2):                                                # the outline, i further in: [(x, y, nx, ny)], against the clock from the lower right corner
    out = []
    for sx, top, r, k, a0 in ((1, 0, RB, nb, -PI / 2), (1, 1, RT, n, 0), (-1, 1, RT, n, PI / 2), (-1, 0, RB, nb, PI)):
        cx, cy = sx * (L / 2 - r), Y0 + (H - r if top else r)
        for a in span(a0, a0 + PI / 2, k): out.append((cx + (r - i) * cos(a), cy + (r - i) * sin(a), cos(a), sin(a)))
    return out
def hoop(part_, i0, i1, inner=False):
    """a stretch of what goes round: its edges are round, a strip of bare metal covers the joint"""
    e = .05; sec = [(W / 2, e, 1, 0), (W / 2 - .014, .014, .7, .7), (W / 2 - e, 0, 0, 1)]; O = [around(s[1]) for s in sec]; n = len(O[0]); q, j = [], []
    if inner:
        A = around(e); w = W / 2 - .04
        for k in range(i0, i1): a, b = A[k % n], A[(k + 1) % n]; q.append(([(a[0], a[1], w), (b[0], b[1], w), (b[0], b[1], -w), (a[0], a[1], -w)], [(-a[2], -a[3], 0), (-b[2], -b[3], 0), (-b[2], -b[3], 0), (-a[2], -a[3], 0)]))
        return exact(q, M('plain', W_, 'inner'))
    for k in range(i0, i1):
        for s in (1, -1):
            for u in (0, 1): a, b, c, d = O[u][k % n], O[u][(k + 1) % n], O[u + 1][(k + 1) % n], O[u + 1][k % n]; z0, z1 = s * sec[u][0], s * sec[u + 1][0]; N = lambda p, t: (p[2] * t[3], p[3] * t[3], s * t[2]); j.append(([(a[0], a[1], z0), (b[0], b[1], z0), (c[0], c[1], z1), (d[0], d[1], z1)], [N(a, sec[u]), N(b, sec[u]), N(c, sec[u + 1]), N(d, sec[u + 1])]))
        a, b = O[2][k % n], O[2][(k + 1) % n]; z = W / 2 - e; q.append(([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], -z), (a[0], a[1], -z)], [(a[2], a[3], 0), (b[2], b[3], 0), (b[2], b[3], 0), (a[2], a[3], 0)]))
    exact(q, M('sheet', W_, 'body')); exact(j, M('bare', WORN))
N_ = len(around(0)); R0, R1 = 3, 9                                       # three points of each lower corner, six of each upper one
HOOPS = {'end_r': (0, 6), 'roof_': (6, 12), 'end_l': (12, N_ - 1), 'under': (N_ - 1, N_)}
def hooped(k, inner): return lambda: hoop(k, *HOOPS[k], inner)
for k_ in HOOPS:
    for n_ in (0, 1):
        if k_ == 'under' and n_: continue
        f_ = hooped(k_, n_); f_.__name__ = 'van_' + k_.strip('_') + ('_i' if n_ else '_o'); part(f_)


def arch(n=8): return [(AX + AR * cos(a), AY + AR * sin(a)) for a in span(0, PI, n)]
def flank(s, inner):
    """one side as triangles in its plane, with its openings"""
    bm = bmesh.new(); i = .05; loops = [[(a[0], a[1]) for a in around(i)]]
    if not inner:                                                        # the wheel cuts into it from below
        y = Y0 + i; a = math.asin((y - AY) / AR); cut = [(AX + AR * cos(t), AY + AR * sin(t)) for t in span(PI - a, a, 6)]; loops[0] = loops[0] + cut
    for x, w, h, y in (WINF if s > 0 else WINB): loops.append([(x + p, y + h / 2 + q) for p, q in round_rect(w, h, .09, 3)])
    if s > 0: loops.append([(DX + p, Y0 + .1 + DH / 2 + q) for p, q in round_rect(DW, DH, .05, 2)])
    es = []
    for l in loops: v = [bm.verts.new((x, y, 0)) for x, y in l]; es += [bm.edges.new((v[k], v[(k + 1) % len(v)])) for k in range(len(v))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es); return bm
def sheet_(s, r, inner):
    bm = flank(s, inner); cuts = [((r[0], 0, 0), (1, 0, 0), 1), ((r[1], 0, 0), (-1, 0, 0), 1), ((0, r[2], 0), (0, 1, 0), 1), ((0, r[3], 0), (0, -1, 0), 1)] + ([] if inner else [((0, y, 0), (0, 1, 0), 0) for y in BAND])
    for co, no, clear in cuts: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no, clear_inner=bool(clear), clear_outer=False)
    bins = {}; z = s * (W / 2 - (.04 if inner else 0)); n = (0, 0, -s if inner else s)
    for f in bm.faces:
        c = f.calc_center_median(); k = 'i' if inner else 'band' if BAND[0] < c.y < BAND[1] else 'body'; P, N, I = bins.setdefault(k, ([], [], [])); p = [v3((v.co.x, v.co.y, z)) for v in f.verts]; d = np.cross(p[1] - p[0], p[2] - p[0]).dot(v3(n)) > 0; p = p if d else p[::-1]; o = len(P); P += [tuple(q) for q in p]; N += [n] * len(p)
        for t in range(1, len(p) - 1): I += [o, o + t, o + t + 1]
    low = r[2] < Y0 + .1
    for k, (P, N, I) in bins.items(): K._raw(P, N, I, (M('wood', W_, 'panel') if low else M('plain', W_, 'inner')) if inner else M('sheet', W_, k))
    if not inner:                                                        # mouldings along the painted band
        z = s * W / 2
        for y in BAND:
            if r[2] < y < r[3]: crate(max(r[0], -L / 2 + .05), min(r[1], L / 2 - .05), y - .013, y + .013, min(z, z + s * .012), max(z, z + s * .012), M('bare', WORN), 'TB' + ('F' if s > 0 else 'K'))
BAND = (.80, 1.12); _l, _r = DX - DW / 2, DX + DW / 2; M0, M1, T1 = Y0 + .7, Y0 + 1.4, Y0 + H
FRONT = [(-L / 2, _l, Y0, M0), (-L / 2, _l, M1, T1), (-L / 2, -2.2, M0, M1), (-.7, _l, M0, M1), (_l, _r, Y0 + DH + .1, T1), (_r, L / 2, Y0, M0), (_r, L / 2, M1, T1), (_r, 1.32, M0, M1), (2.12, L / 2, M0, M1)]
BACK = [(-L / 2, L / 2, Y0, Y0 + .8), (-L / 2, L / 2, M1, T1), (-L / 2, -2.1, Y0 + .8, M1), (-1.3, -.75, Y0 + .8, M1), (.45, L / 2, Y0 + .8, M1)]
def sheeted(s, r, inner): return lambda: sheet_(s, r, inner)
for s_, l_, c_ in ((1, FRONT, 'f'), (-1, BACK, 'b')):
    for i_, r_ in enumerate(l_):
        for n_ in (0, 1): f_ = sheeted(s_, r_, n_); f_.__name__ = f'van_{c_}{i_}' + ('_i' if n_ else '_o'); part(f_)


def sash(w, h, r=.09, bar=True):                                         # round an opening: origin at the middle of its foot, in the plane of the sheet; the pane is at z -.02
    o = round_rect(w, h, r, 3); sec = [(.034, .0), (.030, .013), (.004, .015), (-.006, .004), (-.006, -.046), (.026, -.050), (.026, -.040)]; n = len(o); m = M('bare', '#b3b2aa'); c = [v3((x, y + h / 2, 0)) for x, y in o]; out = [unit(v3((cos(a), sin(a), 0))) for a in [a for a0 in (0, PI / 2, PI, PI * 1.5) for a in span(a0, a0 + PI / 2, 3)]]; fs = []
    for k in range(n):
        j = (k + 1) % n
        for (a, z), (b, y) in zip(sec, sec[1:]): d = out[k] + out[j]; fs.append(([c[k] + out[k] * a + v3((0, 0, z)), c[j] + out[j] * a + v3((0, 0, z)), c[j] + out[j] * b + v3((0, 0, y)), c[k] + out[k] * b + v3((0, 0, y))], tuple(unit(d) * -(y - z) * (1 if a > .01 and z <= y else -1) + v3((0, 0, (a - b))))))
    patch(fs, m, 50)
    if bar: crate(-.014, .014, .0, h, -.032, .004, m, 'LRFK')
for n_, w_, h_ in (('van_sash15', 1.5, .7), ('van_sash8', .8, .7), ('van_sash12', 1.2, .6), ('van_sash6', .8, .6)):
    f_ = (lambda w, h: lambda: sash(w, h))(w_, h_); f_.__name__ = n_; part(f_)
@part
def van_doorway(): sash(DW, DH, .05, False); crate(-DW / 2, DW / 2, -.006, .012, -.10, .03, M('bare', WORN), 'TFB')


@part
def van_chassis():                                                       # under the floor, with the axle
    i = M('steel', '#2e2c29')
    for s in (-1, 1): crate(-L / 2 + .25, L / 2 - .1, Y0 - .10, Y0, s * .6 - .03, s * .6 + .03, i, 'LRBFK')
    for x in (-2.0, .9, 2.1): crate(x - .03, x + .03, Y0 - .07, Y0, -.9, .9, i, 'LRBFK')
    rod((AX, AY, -.85), (AX, AY, .85), .035, i, 6)
@part
def van_wheel():                                                         # its axle along z, its face to +z: origin in the middle
    R = .285; lathe([(.155, -.085), (.24, -.088), (.275, -.065), (R, -.03), (R, .03), (.275, .065), (.24, .088), (.155, .085)], (0, 0, 0), M('plastic', RUBBER), 'z', seg=18); m = M('steel', '#a79f8c'); lathe([(.158, .088), (.135, .07), (.12, .035), (.095, .04), (.085, .06)], (0, 0, 0), m, 'z', seg=14); lathe([(.088, .055), (.08, .085), (.045, .105), (0, .11)], (0, 0, 0), M('bare', '#b9b8b0'), 'z', seg=12); cyl(.155, .01, (0, 0, -.07), M('steel', DARK), 'z', seg=10, r=0)
@part
def van_arch():                                                          # the edge of the sheet over the wheel, and the dark behind it. Origin at the axle, in the plane of the sheet
    n = 9; a0 = math.asin((Y0 - AY) / AR); A = span(a0, PI - a0, n); q = []; p = lambda r, a, z: (r * cos(a), r * sin(a), z)
    for a, b in zip(A, A[1:]): m = (a + b) / 2; d = (cos(m), sin(m)); q += [([p(AR, a, .014), p(AR, b, .014), p(AR + .03, b, .014), p(AR + .03, a, .014)], (0, 0, 1)), ([p(AR + .03, a, .014), p(AR + .03, b, .014), p(AR + .03, b, 0), p(AR + .03, a, 0)], (d[0], d[1], 0)), ([p(AR, a, .014), p(AR, b, .014), p(AR, b, -.02), p(AR, a, -.02)], (-d[0], -d[1], 0))]
    patch(q, M('bare', WORN), 40); k = M('plain', '#1b1917'); patch([([p(AR, a, -.02), p(AR, b, -.02), p(AR, b, -.30), p(AR, a, -.30)], (-cos(a), -sin(a), 0)) for a, b in zip(A, A[1:])], k, 60); patch([([p(AR, a, -.30) for a in A], (0, 0, 1))], k)
@part
def van_drawbar():                                                       # from the chassis to the coupling: origin in the middle, like the shell
    i = M('steel', '#3a3632')
    for s in (-1, 1): a, b = v3((L / 2 - .15, Y0 - .06, s * .58)), v3((L / 2 + 1.1, Y0 - .1, s * .03)); d = unit(b - a); k = unit(np.cross(d, (0, 1, 0))) * .025; u = v3((0, .04, 0)); patch([([a + k + u, b + k + u, b + k - u, a + k - u], k), ([a - k + u, b - k + u, b - k - u, a - k - u], -k), ([a + k + u, b + k + u, b - k + u, a - k + u], u), ([a + k - u, b + k - u, b - k - u, a - k - u], -u)], i)
    crate(L / 2 + .42, L / 2 + .47, Y0 - .11, Y0 - .06, -.30, .30, i, 'LRTBFK'); box((.24, .09, .09), (L / 2 + 1.2, Y0 - .09, 0), M('steel', '#7b2f22'), r=.02); rod((L / 2 + 1.12, Y0 - .04, 0), (L / 2 + .93, Y0 + .10, 0), .012, M('bare', WORN), 6); cyl(.045, .05, (L / 2 + 1.28, Y0 - .15, 0), M('bare', WORN), seg=8, r=0)
@part
def van_prop():                                                          # the small leg under the coupling, wound down: origin at the ground
    i = M('bare', WORN); cyl(.028, .46, (0, .33, 0), i, seg=8, r=0); cyl(.019, .2, (0, .16, 0), M('steel', '#8b8f90'), seg=6, r=0); cyl(.07, .016, (0, .098, 0), i, seg=8, r=0); rod((0, .56, 0), (0, .59, .1), .008, i, 4)
@part
def van_chock(): box((.35, .09, .4), (0, .045, 0), M('wood', '#8a6a4a'), r=.008)
@part
def van_leg():                                                           # one of four feet, wound down: origin at the ground, up to .47
    i = M('bare', WORN); crate(-.09, .09, 0, .015, -.07, .07, i, 'LRFKT'); patch([([(x0, .015, z0), (x1, .015, z1), (x1 * .6, .5, z1 - .06), (x0 * .6, .5, z0 - .06)], n) for x0, z0, x1, z1, n in ((-.025, .02, .025, .02, (0, 0, 1)), (-.025, -.02, .025, -.02, (0, 0, -1)), (-.025, .02, -.025, -.02, (-1, 0, 0)), (.025, .02, .025, -.02, (1, 0, 0)))], i)
def step_(h):
    w = M('wood', '#94744f')
    for z in (-.075, .075): box((.8, .035, .142), (0, h - .0175, z), w, r=.006)
    for s in (-1, 1): crate(s * .36 - .018, s * .36 + .018, -.03, h - .035, -.14, .14, w, 'LRFK')
    crate(-.342, .342, h - .035 - .09, h - .035, .10, .13, w, 'FKB')
@part
def van_step(): step_(.2)
@part
def van_step2(): step_(.42)
@part
def van_light(): box((.14, .07, .02), (0, 0, .01), M('bare', WORN), r=.006); pad((.11, .05, .05), (0, 0, .022), M('plastic', W_, 'lens'), r=.5, n=1)
@part
def van_flap(): box((.4, .34, .014), (0, .17, .008), M('sheet', W_, 'body'), r=.004); brick((.05, .025, .02), (0, .3, .02), M('bare', WORN)); brick((.34, .012, .014), (0, .008, .016), M('bare', WORN))
@part
def van_hatch():                                                         # in the roof: a lid, a little open. Origin on the roof
    crate(-.34, .34, -.005, .05, -.24, .24, M('bare', WORN), 'LRFK'); box((.74, .035, .54), (0, .085, .01), M('sheet', W_, 'body'), (-5, 0, 0), r=.014)
@part
def van_flue(): i = M('bare', '#8b8f90'); cyl(.045, .26, (0, .12, 0), i, seg=10, r=0); lathe([(.085, .25), (.09, .28), (.02, .32), (0, .32)], (0, 0, 0), i, seg=10); crate(-.1, .1, -.005, .012, -.1, .1, i, 'LRFKT')
@part
def van_awning():                                                        # 2.56 wide, 1.7 deep: origin at the wall, at its top. It sags a little between its bars
    n, w, d, f = 8, 2.56, 1.70, .23; x = lambda i: -w / 2 + w * i / n; Y = lambda t: -f * t - .05 * sin(t * PI)
    for k in (0, 1):
        q = []; m = M('plastic', ('#ffffff', '#cdc2a2')[k], None if k else 'cloth')
        for i in range(k, n, 2):
            for s in (1, -1):
                for t0, t1 in ((0, .35), (.35, .7), (.7, 1)): q.append(([(x(i), Y(t0), d * t0), (x(i + 1), Y(t0), d * t0), (x(i + 1), Y(t1), d * t1), (x(i), Y(t1), d * t1)], [(0, s, s * (.05 + .1 * t)) for t in (t0, t0, t1, t1)]))
                e = Y(1); q.append(([(x(i), e, d), (x(i + 1), e, d), (x(i + 1) - .012, e - .15, d + .01), (x(i) + .012, e - .15, d + .01)], [(0, 0, s)] * 4))
        exact(q, m)
    i = M('bare', WORN); rod((-w / 2 - .02, .0, .018), (w / 2 + .02, 0, .018), .022, i, 7); rod((-w / 2 - .02, -f, d), (w / 2 + .02, -f, d), .016, i, 6)
@part
def van_pole(): i = M('bare', WORN); cyl(.0175, 1, (0, .5, 0), i, seg=7, r=0)      # one metre
@part
def van_peg(): crate(-.06, .06, 0, .01, -.06, .06, M('bare', WORN), 'LRFKT'); rod((0, .0, 0), (0, .14, 0), .024, M('bare', WORN), 7)


# inside
@part
def van_bed():                                                           # .98 x .34, as long as the caravan is wide; two drawers that do not run, rounded edge. Origin at the floor
    w = M('wood', W_, 'wood'); crate(-.48, .47, 0, .30, -1.0, 1.0, w, 'RF'); box((.98, .04, 2.0), (0, .32, 0), w, r=.01); crate(-.48, .475, 0, .05, -1, 1, M('wood', '#3b2c20'), 'R')
    for s in (-1, 1): box((.014, .2, .86), (.475, .17, s * .46), M('wood', W_, 'front'), r=.005); brick((.02, .018, .14), (.49, .22, s * .46), M('bare', WORN))
@part
def van_stove():                                                         # .5 x .86 x .46: two flames, an oven. Origin at the floor, its face to +z
    m = M('steel', '#cfc7b0'); crate(-.25, .25, .06, .84, -.23, .22, m, 'LRF'); crate(-.24, .24, 0, .06, -.2, .18, M('plain', INK), 'F'); box((.5, .025, .46), (0, .8475, 0), M('steel', '#a9a79d'), r=.006); k = M('steel', INK); crate(-.19, .19, .2, .60, .22, .234, m, 'LRTBF'); crate(-.14, .14, .27, .52, .234, .237, M('plastic', '#17140f'), 'F'); rod((-.16, .575, .255), (.16, .575, .255), .008, M('bare', WORN), 6)
    for x in (-.15, -.05, .05, .15): cyl(.018, .02, (x, .72, .228), k, 'z', seg=8, r=0)
    for x in (-.11, .11): ring(.07, .006, (x, .868, 0), k, 'y', seg=12, n=4); cyl(.03, .008, (x, .864, 0), k, seg=8, r=0)
@part
def van_cupboard():                                                      # 1.9 x .3 x .3 under the roof, three flaps. Origin at the middle of its foot, its face to +z
    w = M('wood', W_, 'wood'); crate(-.95, .95, 0, .3, -.15, .135, w, 'LRBTF')
    for i in (-1, 0, 1): box((.6, .262, .016), (i * .625, .15, .145), M('wood', W_, 'front'), r=.006); rod((i * .625 - .05, .06, .163), (i * .625 + .05, .06, .163), .006, M('bare', WORN), 5)
def seat_(w, d, cut=1):                                                  # a chest one sits on, with its cushion
    m = M('wood', W_, 'wood'); crate(-w / 2, w / 2, 0, .36, -d / 2, d / 2, m, 'LRFK'); box((w, .025, d), (0, .368, 0), m, r=.005); pad((w - .02, .11, d - .02), (0, .433, 0), M('plastic', W_, 'cloth'), r=.16, n=2, puff=.008)
@part
def van_bench(): seat_(1.1, .5)
@part
def van_bench2(): seat_(.5, 1.1)
@part
def van_table():                                                         # .75 x .55, a leg, a hinge on the wall. Origin at the floor
    plate(round_rect(.75, .55, .06, 3), .03, (0, .70, 0), M('wood', W_, 'front'), (90, 0, 0), r=.004); i = M('bare', WORN); cyl(.024, .685, (0, .3425, 0), i, seg=8, r=0); lathe([(.11, 0), (.11, .01), (.03, .03)], (0, 0, 0), i, seg=10)
@part
def van_lamp(): lathe([(.0, 0), (.15, 0), (.15, -.02), (.12, -.035), (0, -.04)], (0, 0, 0), M('bare', WORN), seg=12)
run('sideposts')
