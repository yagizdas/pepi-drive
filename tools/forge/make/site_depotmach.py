"""The machines of a cargo depot, first half: the belt, the platform with the goods for sale, the round plate, the scanner hoop (src/art/depot/belt.js), and the clerk CLAUSE (src/art/depot/clerk.js)

Axes are those of robots.js: the floor at y .06, x towards the wall with the hatch. Each part says where its origin is.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
YEL, TEAL, ORANGE, RED, DARK, INK, IRON, WORN = '#cf9a2b', '#4f756d', '#c4622c', '#9f3b2a', '#35322e', '#211f1d', '#8d8f88', '#a9a8a0'


# ------------------------------------------------------------------ cheap shapes (the first two as in site_depotfit.py)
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


def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTFK', tf=None, c=0):
    """a box with only some of its faces. F +z, K -z, T up, B down, L -x, R +x. tf: f(point) -> point, to turn it. c: that much of its front (F) edges is broken"""
    t = tf or (lambda p: p); P = lambda *q: [t(v3(p)) for p in q]; m = t(v3([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])); e = z1 - c
    f = {'F': P((x0 + c, y0 + c, z1), (x1 - c, y0 + c, z1), (x1 - c, y1 - c, z1), (x0 + c, y1 - c, z1)), 'K': P((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), 'T': P((x0, y1, z0), (x1, y1, z0), (x1, y1, e), (x0, y1, e)), 'B': P((x0, y0, z0), (x1, y0, z0), (x1, y0, e), (x0, y0, e)), 'L': P((x0, y0, z0), (x0, y0, e), (x0, y1, e), (x0, y1, z0)), 'R': P((x1, y0, z0), (x1, y0, e), (x1, y1, e), (x1, y1, z0))}; q = [f[s] for s in sides]
    if c: a, b = f['F'], P((x0, y0, e), (x1, y0, e), (x1, y1, e), (x0, y1, e)); q += [[a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]] for i in range(4)]
    return patch([(p, sum(p) / len(p) - m) for p in q], mat, 20)
def spin(axis, deg, at_=(0, 0, 0)):                                      # for tf: turns about an axis through at_
    a = math.radians(deg); c, s = cos(a), sin(a); o = v3(at_); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    def f(p): q = v3(p) - o; r = q.copy(); r[i] = q[i] * c - q[j] * s; r[j] = q[i] * s + q[j] * c; return r + o
    return f


def post(a, b, w, d, mat, c=.018, side=(1, 0, 0), caps=''):
    """a beam from a to b, w wide (along side) and d deep, its four edges broken by c: 16 triangles. caps: 'a', 'b' or 'ab'"""
    a, b = v3(a), v3(b); t = unit(b - a); u = unit(v3(side) - t * v3(side).dot(t)); v = np.cross(t, u); w, d = w / 2, d / 2; S = [(w, d - c), (w - c, d), (c - w, d), (-w, d - c), (-w, c - d), (c - w, -d), (w - c, -d), (w, c - d)]; n = len(S); A, B = [[p + u * x + v * y for x, y in S] for p in (a, b)]
    patch([([A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]], (A[i] + A[(i + 1) % n]) / 2 - a) for i in range(n)] + ([(A, -t)] if 'a' in caps else []) + ([(B, t)] if 'b' in caps else []), mat, 25)


def pipe(P, rad, mat, k=5, caps=True):
    """a hose or rod through the points, k sides, exact normals: 2 k triangles a piece"""
    P = [v3(p) for p in P]; n = len(P); t = [unit((P[min(i + 1, n - 1)] - P[i]) + (P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (0, 1, 0) if abs(t[0][1]) < .9 else (1, 0, 0))); V, N, I = [], [], []
    for i in range(n):
        u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u)
        for j in range(k): a = j / k * TAU; q = u * cos(a) + w * sin(a); V.append(P[i] + q * rad); N.append(q)
        if i: o = (i - 1) * k; I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + j, o + k + (j + 1) % k, o + k + j)]
    if caps:
        for e, s in ((0, -1), (n - 1, 1)):
            o = len(V); V += [V[e * k + j] for j in range(k)]; N += [t[e] * s] * k
            for j in range(1, k - 1): I += [o, o + j + 1, o + j] if s < 0 else [o, o + j, o + j + 1]
    K._raw(V, N, I, mat)
def bow(P, n=3):                                                        # a smooth line through points, n steps each
    P = [v3(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; r = [P[0]]
    for i in range(1, len(Q) - 2):
        for k in range(1, n + 1): s = k / n; a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return r


def stud(p, n, rad, mat, k=6, high=.45):
    """the head of a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    K._raw([t] + c, [n] + [unit(n + (q - p) / rad * .9) for q in c], [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)


def turned(pts, at_, mat, axis='y', seg=12, sharp=35, colors=None):
    """[(radius, height), ...] turned about an axis ('x', 'y', 'z'), only what is drawn, seen from outside when the points go upwards. colors: [material, ...] in turn round it"""
    i, j, k = {'y': (2, 0, 1), 'x': (1, 2, 0), 'z': (0, 1, 2)}[axis]; o = v3(at_); by = {}
    def p(r, h, a): q = np.zeros(3); q[i] = r * cos(a); q[j] = r * sin(a); q[k] = h; return q + o
    for s in range(seg):
        a, b = s / seg * TAU, (s + 1) / seg * TAU
        for (r0, h0), (r1, h1) in zip(pts, pts[1:]):
            f = [p(r0, h0, a), p(r0, h0, b), p(r1, h1, b), p(r1, h1, a)]
            if r0 < 1e-6: f = f[1:]
            elif r1 < 1e-6: f = f[:3]
            n = np.zeros(3); m = (a + b) / 2; n[i] = cos(m) * (h1 - h0); n[j] = sin(m) * (h1 - h0); n[k] = r0 - r1; by.setdefault(s % len(colors) if colors else 0, []).append((f, n))
    for q, l in by.items(): patch(l, colors[q] if colors else mat, sharp)


def stripes(x0, x1, y0, y1, f, n, a, b, w=.11, lean=1.):
    """a flat field painted in slanting bands. f(x, y): where that is, n: where it looks"""
    A = [[], []]; k0 = math.floor((x0 - lean * y1) / w) - 1; k1 = math.ceil((x1 - lean * y0) / w) + 1
    for k in range(k0, k1):
        q = [(k * w + lean * y0, y0), ((k + 1) * w + lean * y0, y0), ((k + 1) * w + lean * y1, y1), (k * w + lean * y1, y1)]
        for lim, s in ((x0, 1), (x1, -1)):
            r = []
            for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
                d0, d1 = (ax - lim) * s, (bx - lim) * s
                if d0 >= 0: r.append((ax, ay))
                if d0 * d1 < 0: t = d0 / (d0 - d1); r.append((lim, ay + (by - ay) * t))
            q = r
            if not q: break
        if len(q) > 2: A[k % 2].append(([f(x, y) for x, y in q], n))
    for l, m in zip(A, (a, b)):
        if l: patch(l, m, 20)


def frame4(x0, x1, y0, y1, z, w, high, mat, tf=lambda p: p, n=(0, 0, 1)):
    """a flat frame round a label: four faces in front, four inside"""
    o = [(x0 - w, y0 - w), (x1 + w, y0 - w), (x1 + w, y1 + w), (x0 - w, y1 + w)]; i = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; F = []; c = v3([(x0 + x1) / 2, (y0 + y1) / 2, z])
    for k in range(4): j = (k + 1) % 4; a = [(*o[k], z + high), (*o[j], z + high), (*i[j], z + high), (*i[k], z + high)]; F.append(([tf(p) for p in a], n)); b = [(*o[k], z), (*o[j], z), (*o[j], z + high), (*o[k], z + high)]; m = sum(v3(p) for p in b) / 4 - c; F.append(([tf(p) for p in b], m))
    patch(F, mat, 20)


# ------------------------------------------------------------------ the belt. Origin: in the middle of BELT (x 8.3, z 2.2), y as in the depot. Its upper side is at y .502, the ribs on it end at .52
LX, R0, CY = 2.28, .102, .40                                            # the drums stand at +-LX, the belt goes round them with this radius, this high
@part
def frame():
    y, t, d, b, i = M('steel', YEL), M('steel', TEAL), M('steel', DARK), M('bare', WORN), M('steel', '#5b5852')
    P = [(.30, .525), (.62, .525), (.62, .60), (.60, .60), (.60, .542), (.32, .542), (.32, .60), (.30, .60)]; N = [(0, -1), (1, 0), (0, 1), (-1, 0), (0, 1), (1, 0), (0, 1), (-1, 0)]
    for s in (-1, 1):
        web = 4; F = []
        for k in range(8):
            (a, u), (c, v) = P[k], P[(k + 1) % 8]; x0 = -1.9 if k == web else -2.4
            F.append(([(x0, a, s * u), (2.4, a, s * u), (2.4, c, s * v), (x0, c, s * v)], (0, N[k][0], s * N[k][1])))
        for x in (-2.4, 2.4): F += [([(x, .30, s * .525), (x, .62, s * .525), (x, .62, s * .542), (x, .30, s * .542)], (x, 0, 0))] + [([(x, q, s * .542), (x, q, s * .60), (x, q + .02, s * .60), (x, q + .02, s * .542)], (x, 0, 0)) for q in (.30, .60)]
        patch(F, y, 20); stripes(-2.4, -1.9, .32, .60, lambda x, v: (x, v, s * .542), (0, 0, s), y, M('steel', INK), .1)
        crate(-LX, LX, .455, .488, *sorted((s * .462, s * .526)), d, 'T')                              # closes the gap beside the belt
        for x in (-1.95, 0, 1.95):
            crate(x - .04, x + .04, .066, .302, *sorted((s * .53, s * .598)), t, 'LR' + ('FK')); crate(x - .085, x + .085, .06, .078, *sorted((s * .47, s * .66)), t, 'LRT' + ('F' if s > 0 else 'K'))
        for x in (-LX, LX):                                             # bearings
            crate(x - .085, x + .085, CY - .05, CY + .05, *sorted((s * .542, s * .588)), i, 'LRTB' + ('F' if s > 0 else 'K'))
            if x < 0 or s > 0: turned([(.034, 0), (.026, .03), (0, .03)] if s > 0 else [(0, -.03), (.026, -.03), (.034, 0)], (x, CY, s * .588), b, 'z', 6)
    # the motor hangs under it, a belt in a guard drives the drum at the hatch
    mx, my = 1.74, .190; crate(mx - .14, mx + .175, .084, .100, -.56, .56, t, 'TLRFK'); turned([(.05, -.50), (.05, -.27), (.088, -.25), (.088, .12), (.06, .15), (0, .15)], (mx, my, 0), M('steel', '#56707c'), 'z', 9); crate(mx - .045, mx + .045, my + .07, my + .135, -.12, 0, d, 'LRTFK')
    a = math.atan2(CY - my, LX - mx); A = [(mx + .085 * cos(q), my + .085 * sin(q)) for q in span(a + PI / 2, a + PI * 1.5, 3)] + [(LX + .115 * cos(q), CY + .115 * sin(q)) for q in span(a - PI / 2, a + PI / 2, 4)]; z0, z1, e = -.602, -.672, .012; c = v3([(mx + LX) / 2, (my + CY) / 2, 0]); n = len(A); o = M('steel', ORANGE)
    B = [(mx + (x - mx) * (1 - e / .09), my + (v - my) * (1 - e / .09)) if k < 4 else (LX + (x - LX) * (1 - e / .115), CY + (v - CY) * (1 - e / .115)) for k, (x, v) in enumerate(A)]
    patch([([(*B[k], z1) for k in range(n)], (0, 0, -1))] + [q for k in range(n) for j in [(k + 1) % n] for m in [v3([(A[k][0] + A[j][0]) / 2, (A[k][1] + A[j][1]) / 2, 0]) - c] for q in (([(*A[k], z0), (*A[j], z0), (*A[j], z1 + e), (*A[k], z1 + e)], m), ([(*A[k], z1 + e), (*A[j], z1 + e), (*B[j], z1), (*B[k], z1)], m + v3([0, 0, -.5])))], o, 40)
    stud((LX, CY, z1), (0, 0, -1), .022, b, 5)
    # the red button for when it eats a sleeve
    crate(-1.12, -1.0, .40, .55, -.63, -.542, M('steel', '#d0a53a'), 'LRTBK'); turned([(0, -.042), (.036, -.036), (.042, 0)], (-1.06, .475, -.63), M('plastic', '#a8261c'), 'z', 8)
@part
def band():                                                             # the rubber: two flat runs and the ends round the drums
    L = [(LX, CY + R0), (-LX, CY + R0)] + [(-LX - R0 * sin(q), CY + R0 * cos(q)) for q in span(0, PI, 5)][1:-1] + [(-LX, CY - R0), (LX, CY - R0)] + [(LX + R0 * sin(q), CY - R0 * cos(q)) for q in span(0, PI, 5)][1:-1]; n = len(L)
    patch([([(*L[k], -.47), (*L[j], -.47), (*L[j], .47), (*L[k], .47)], (L[k][0] + L[j][0] - 2 * clamp(L[k][0], -LX, LX), L[k][1] + L[j][1] - 2 * CY, 0)) for k in range(n) for j in [(k + 1) % n]], M('plastic', '#3a3633'), 50)


def rib(c):                                                             # one rib on the rubber, an arrow in the direction it runs (+x). y 0 the surface of the belt; the game sets a row of them on it
    m = M('plastic', c); h, w, l = .018, .026, .44
    for s in (-1, 1): a, b = -.13, 0; patch([([(a - w, -.001, s * l), (b - w, -.001, 0), (b, h, 0), (a, h, s * l)], (-1, 1, 0)), ([(a, h, s * l), (b, h, 0), (b + w, -.001, 0), (a + w, -.001, s * l)], (1, 1, 0))], m, 20)
@part
def cleat(): rib('#6b645b')
@part
def cleat2(): rib('#dca93a')
@part
def wheel():                                                            # sits on the end of the drum at the plate, outside the frame on the -z side: one sees from it that the belt runs
    a, b = M('steel', '#d9a52e'), M('steel', INK); turned([(0, -.030), (.078, -.026), (.084, 0)], (0, 0, 0), None, 'z', 12, 30, [a, a, a, b, b, b])
@part
def roller(): turned([(.034, -.47), (.034, .47)], (0, 0, 0), M('bare', IRON), 'z', 6, 70)
@part
def strip():                                                            # hangs from y 0
    m = M('plastic', '#564b40'); Y = [0, -1.1, -1.80]; X = [0, .004, -.018]; l = lambda p, n: '#4b4139' if p[1] > -1 else '#54493d' if p[1] > -1.6 else '#85755e'; m = M('plastic', l)
    for s in (-1, 1): patch([([(x0 + s * .007, a, -.135), (x1 + s * .007, b, -.135), (x1 + s * .007, b, .135), (x0 + s * .007, a, .135)], (s, 0, 0)) for a, b, x0, x1 in zip(Y, Y[1:], X, X[1:])] + ([([(X[-1] - .007, -1.8, -.135), (X[-1] + .007, -1.8, -.135), (X[-1] + .007, -1.8, .135), (X[-1] - .007, -1.8, .135)], (0, -1, 0))] if s > 0 else []), m, 60)
@part
def board():                                                            # behind the word DELIVERED: z 0 the wall, y 0 the lower edge
    d = M('sheet', '#37342f'); crate(-1.03, 1.03, 0, .50, 0, .10, d, 'LRTBF'); frame4(-.97, .97, .03, .47, .10, .05, .018, M('steel', YEL))


# ------------------------------------------------------------------ the platform: a pallet of 3.2 x 5.4, its boards end at y .3. Origin in its middle on the ground
@part
def pallet():
    w = ('#a9804f', '#9a7446', '#b08a5a', '#94703f', '#a27a4c', '#8a6a42'); n = 14; p = 5.4 / n; h = lambda k, s: (math.sin(k * 127.1 + s * 311.7) * 43758.5453) % 1
    for k in range(n):
        z = -2.7 + (k + .5) * p; a, b = -1.6 + h(k, 1) * .025, 1.6 - h(k, 2) * .025; t = .300 - h(k, 3) * .005; crate(a, b, .262, t, z - p / 2 + .014, z + p / 2 - .014, M('wood', w[int(h(k, 4) * 6)], 'a' if k < n / 2 else 'b'), 'LRTFK')
    for x in (-1.42, 0, 1.42):
        crate(x - .06, x + .06, .16, .262, -2.66, 2.66, M('wood', '#6d5230', 'c'), 'LRFK')
        for z in (-2.56, 0, 2.56):
            if x or z: crate(x - .07, x + .07, .06, .16, z - .1, z + .1, M('wood', '#7a5c38', 'c'), 'LRFK')
    crate(-1.66, -1.62, .068, .292, -.78, .78, M('wood', '#5f4527', 'd'), 'LTFKB')                     # what the words hang on


# ------------------------------------------------------------------ the round plate where goods are judged. Origin on its axis, y as in the depot, its steel at PLATE[1]
@part
def stand():
    d, y = M('steel', '#3b3a37'), M('steel', YEL); turned([(.80, .06), (.80, .10), (.70, .15), (.70, .46)], (0, 0, 0), d, 'y', 16, 30); crate(-.90, -.86, .07, .335, -.36, .36, d, 'LTFK'); crate(-.86, -.68, .17, .23, -.04, .04, d, 'TFK')
@part
def disc():
    y, k = M('steel', YEL), M('steel', INK); turned([(.65, 0), (0, 0)], (0, 0, 0), M('bare', '#9c9b93'), 'y', 16); turned([(.735, -.05), (.735, .016), (.668, .020), (.65, 0)], (0, 0, 0), None, 'y', 16, 30, [y, k])


# ------------------------------------------------------------------ the scanner hoop: origin on the ground in its middle, runs along z
@part
def hoop():
    b, d, y, s, k = M('steel', '#4a6785'), M('steel', DARK), M('steel', YEL), M('bare', WORN), M('steel', INK)
    for e in (-1, 1):
        post((e * 2.15, .19, 0), (e * 2.15, 3.64, 0), .16, .30, b, .03); crate(*sorted((e * 1.99, e * 2.31)), .075, .20, -.34, .34, d, 'LRTFK'); crate(*sorted((e * 2.045, e * 2.255)), .20, .30, -.19, .19, d, 'LRTFK')
        for z in (-.07, .07): crate(*sorted((e * 2.02, e * 2.072)), .28, 3.5, z - .02, z + .02, d, ('L' if e > 0 else 'R') + ('F' if z > 0 else 'K'))
        patch([([(e * 2.07, 3.25, z), (e * 2.07, 3.64, z), (e * 1.68, 3.64, z)], (0, 0, z)) for z in (-.1, .1)] + [([(e * 2.07, 3.25, -.1), (e * 2.07, 3.25, .1), (e * 1.68, 3.64, .1), (e * 1.68, 3.64, -.1)], (-e, -1, 0))], y, 20)
    post((-2.27, 3.75, 0), (2.27, 3.75, 0), .24, .34, b, .03, (0, 1, 0), 'ab'); crate(-.46, .46, 3.87, 4.06, -.15, .15, y, 'LRT')
    for s_ in (-1, 1): stripes(-.46, .46, 3.87, 4.06, lambda x, v: (x, v, s_ * .15), (0, 0, s_), y, k, .13)
    turned([(.05, 4.06), (.042, 4.17), (0, 4.19)], (.30, 0, 0), M('plastic', '#d2691f'), 'y', 7); pipe([(-.46, 3.96, 0), (-1.0, 3.90, .05), (-1.9, 3.89, .06), (-2.10, 3.89, .08)], .018, k, 4, False)


# ------------------------------------------------------------------ CLAUSE. Origin on the floor in the middle of the cabinet, the front looks to +z
W0 = .44
def body_side(x, f): return [(x, *p) for p in f]
@part
def clause():
    t, d, k, s, b = M('steel', TEAL), M('steel', DARK), M('plain', '#12100f'), M('bare', WORN), M('steel', '#a98f4a'); t2 = M('steel', '#5d877e')
    S = [(.12, -.30), (.12, .32), (.97, .32), (1.0, .309), (1.19, .215), (1.222, .175), (1.285, -.24), (1.275, -.285), (1.24, -.30)]; n = len(S); e = .022; cy, cz = .66, 0; I = [(y + (e if y < .2 else -e * .9), z * (1 - e / .31)) for y, z in S]      # the sheet: a profile pulled along x, its edges round
    F = [([(-W0 + e, *S[i]), (W0 - e, *S[i]), (W0 - e, *S[j]), (-W0 + e, *S[j])], (0, S[i][0] + S[j][0] - 2 * cy, S[i][1] + S[j][1])) for i in range(1, n) for j in [(i + 1) % n]]
    for x in (-1, 1): F += [([(x * (W0 - e), *S[i]), (x * (W0 - e), *S[j]), (x * W0, *I[j]), (x * W0, *I[i])], (x, S[i][0] + S[j][0] - 2 * cy, S[i][1] + S[j][1])) for i in range(1, n) for j in [(i + 1) % n]] + [([(x * W0, *p) for p in I], (x, 0, 0))]
    patch(F, t, 50); crate(-.48, .48, 0, .12, -.33, .35, d, 'LRTFK'); z = .32
    # upper field: a dark plate with the counter, the slot for the paper, the gauge
    crate(-.42, .42, .645, .985, z - .01, z + .010, d, 'LRTBF', c=.006); frame4(-.40, .08, .66, .80, z + .010, .014, .030, s); crate(-.38, .06, .895, .965, z, z + .034, s, 'LRTBF', c=.008); crate(-.345, .025, .918, .934, z, z + .0355, k, 'F')
    turned([(.145, 0), (.142, .034), (.118, .040)], (.29, .82, z + .008), b, 'z', 14, 30)
    # the drawer that is always open: pays out. Left and right of it and below the others
    crate(-.43, .11, .255, .62, z - .012, z + .010, d, 'LRTBF', c=.005); crate(-.385, .065, .40, .595, z, z + .0112, k, 'F'); x0, x1, z1 = -.40, .08, .55
    patch([([(x0, .262, z), (x1, .262, z), (x1, .262, z1), (x0, .262, z1)], (0, -1, 0)), ([(x0 + .012, .275, z), (x1 - .012, .275, z), (x1 - .012, .275, z1 - .012), (x0 + .012, .275, z1 - .012)], (0, 1, 0)), ([(x0, .262, z1), (x1, .262, z1), (x1, .375, z1 + .012), (x0, .375, z1 + .012)], (0, 0, 1)), ([(x0, .375, z1), (x1, .375, z1), (x1, .375, z1 + .012), (x0, .375, z1 + .012)], (0, 1, 0)), ([(x0, .275, z1 - .012), (x1, .275, z1 - .012), (x1, .375, z1), (x0, .375, z1)], (0, 0, -1))] + [q for a, c, m in ((x0, x0 + .012, -1), (x1, x1 - .012, 1)) for q in (([(a, .262, z), (a, .262, z1), (a, .375, z1 + .012), (a, .395, z)], (m, 0, 0)), ([(c, .275, z), (c, .275, z1 - .012), (c, .375, z1), (c, .395, z)], (-m, 0, 0)), ([(a, .395, z), (c, .395, z), (c, .375, z1), (a, .375, z1)], (0, 1, 0)))], t2, 20)
    def drawer(x0, x1, y0, y1, lab=None, hy=.03):
        crate(x0, x1, y0, y1, z - .012, z + .020, t2, 'LRTBF', c=.007); m = (x0 + x1) / 2; h = y0 + hy; w = .05; q = z + .020; patch([([(m - w, h + .022, q), (m + w, h + .022, q), (m + w - .008, h + .014, q + .026), (m - w + .008, h + .014, q + .026)], (0, 1, .3)), ([(m - w + .008, h + .014, q + .026), (m + w - .008, h + .014, q + .026), (m + w - .004, h - .014, q + .020), (m - w + .004, h - .014, q + .020)], (0, 0, 1))] + [([(m + a * w, h + .022, q), (m + a * (w - .008), h + .014, q + .026), (m + a * (w - .004), h - .014, q + .020), (m + a * w, h - .014, q)], (a, 0, 0)) for a in (-1, 1)], s, 40)
        if lab: frame4(m - lab[0], m + lab[0], lab[1], lab[2], q, .012, .010, s)
    drawer(.145, .425, .400, .632, (.072, .480, .620), .040); drawer(.145, .425, .140, .385, (.100, .222, .372), .042); drawer(-.43, .11, .140, .240, None, .050)
    # slits on the left and the back
    for i in range(4): y = .52 + i * .05; patch([([(-W0, y, -.17), (-W0, y, .13), (-W0 - .012, y - .030, .13), (-W0 - .012, y - .030, -.17)], (-1, .5, 0)), ([(-W0 - .012, y - .030, -.17), (-W0 - .012, y - .030, .13), (-W0, y - .030, .13), (-W0, y - .030, -.17)], (0, -1, 0))], d, 20)
    # paper on its holder, and the strip that goes in
    px, py, pz, pr = .15, 1.392, .03, .112; p = M('plain', '#e6dcc2'); turned([(.030, -.17), (pr, -.17), (pr, .17), (.030, .17)], (px, py, pz), p, 'x', 12, 40)
    for a in (-1, 1): x = px + a * .195; L = [(1.235, pz - .055), (1.235, pz + .065), (py, pz + .030), (py + .030, pz), (py, pz - .030)]; patch([([(x + e_ * .007, *q) for q in L], (e_, 0, 0)) for e_ in (-1, 1)] + [([(x - .007, *L[i]), (x + .007, *L[i]), (x + .007, *L[(i + 1) % 5]), (x - .007, *L[(i + 1) % 5])], (0, L[i][0] + L[(i + 1) % 5][0] - 2 * (py - .05), L[i][1] + L[(i + 1) % 5][1] - 2 * pz)) for i in range(1, 5)], s, 20)
    pipe([(px - .215, py, pz), (px + .215, py, pz)], .016, d, 6); patch([([(px - .155, py - .02, pz + pr), (px + .155, py - .02, pz + pr), (px + .155, 1.228, .145), (px - .155, 1.228, .145)], (0, 0, 1))], p); crate(px - .18, px + .18, 1.20, 1.236, .128, .160, d, 'LRTFK')
    # the foot of the goose neck, the post of the arm and what ties it to the cabinet
    turned([(.105, 0), (.098, .022), (.055, .035)], (-.24, 1.245, -.12), d, 'y', 9, 30); y_ = M('steel', YEL); PX = .68
    turned([(.150, .0), (.140, .035), (.094, .05), (.092, .50)], (PX, 0, 0), d, 'y', 10, 30); turned([(.092, .50), (.078, 2.09)], (PX, 0, 0), y_, 'y', 10); turned([(.078, 2.09), (.116, 2.11), (.116, 2.20)], (PX, 0, 0), d, 'y', 10, 30)
    for y in (.42, 1.02): crate(.43, .62, y - .03, y + .03, -.045, .045, d, 'TBFK')
    pipe(bow([(.40, 1.20, -.16), (.52, 1.34, -.15), (.60, 1.62, -.07), (.605, 1.98, -.04), (.63, 2.14, -.03)], 2), .014, M('plastic', '#1d1b1a'), 4, False)


@part
def ring():                                                             # one of six in the goose neck: the next one sits at y .16
    turned([(.044, -.01), (.062, .040), (.060, .105), (.043, .172)], (0, 0, 0), M('steel', '#55524c'), 'y', 7, 62)
@part
def horn():                                                             # sounds to +z
    r, i, d = M('steel', RED), M('steel', '#b9523c'), M('steel', DARK); n = 14
    turned([(.062, .02), (.070, .16), (.118, .32), (.215, .430), (.345, .49)], (0, 0, 0), r, 'z', n, 50); turned([(.345, .49), (.362, .500), (.338, .508)], (0, 0, 0), M('bare', '#9c8350'), 'z', n, 60); turned([(.338, .508), (.200, .435), (.100, .310), (.050, .16)], (0, 0, 0), i, 'z', n, 50); turned([(.050, .16), (0, .16)], (0, 0, 0), M('plain', '#15110f'), 'z', n)
    turned([(0, -.165), (.07, -.155), (.13, -.125), (.13, 0), (.060, .025)], (0, 0, 0), d, 'z', 8, 30)
@part
def arm():                                                              # origin where it turns about y, the stamp slides at z 1.8
    y, d, s, i = M('steel', YEL), M('steel', DARK), M('bare', WORN), M('steel', '#5b5852'); turned([(.112, -.10), (.112, .12), (.05, .15), (0, .15)], (0, 0, 0), d, 'y', 10, 30)
    a, b = .085, 1.74; U = lambda z: (0, .075 - .018 * (z - a), z); L = lambda z: (0, -.075 + .018 * (z - a), z)
    for f in (U, L): pipe([f(a), f(b)], .030, y, 6, False)
    Z = span(.16, 1.66, 6)
    for k in range(6): p, q = (U, L) if k % 2 else (L, U); pipe([p(Z[k]), q(Z[k + 1])], .014, y, 3, False)
    turned([(.045, -.10), (.083, -.09), (.083, .09), (.045, .105)], (0, 0, 1.8), d, 'y', 8, 30)
    post((0, 0, -.08), (0, 0, -.42), .19, .25, i, .035, (1, 0, 0), 'b')
    pipe(bow([(.03, .10, .05), (.05, .06, .5), (.045, .02, 1.0), (.05, .03, 1.5), (.05, .10, 1.72)], 2), .010, M('plastic', '#1d1b1a'), 3, False)
@part
def stamp():                                                            # hangs from the arm, its rod slides through the sleeve; the rubber ends at y -.21
    s, d, w, b = M('bare', '#b5b4ac'), M('steel', DARK), M('wood', '#8b5a34'), M('bare', '#b09a62'); pipe([(0, .10, 0), (0, 1.45, 0)], .034, s, 7)
    turned([(.066, .125), (.060, .155), (.034, .16)], (0, 0, 0), d, 'y', 7, 30); q = [(.046, .125)]
    for k in range(3): h = .125 - k * .034; q += [(.062, h - .012), (.044, h - .034)]
    turned(q[::-1], (0, 0, 0), M('bare', '#77756e'), 'y', 6, 25); turned([(.085, -.075), (.050, -.035), (.072, .0), (.040, .030)], (0, 0, 0), w, 'y', 9, 60)
    crate(-.18, .18, -.160, -.075, -.14, .14, w, 'LRTFK'); crate(-.184, .184, -.118, -.100, -.144, .144, b, 'LRFK'); crate(-.17, .17, -.21, -.160, -.13, .13, M('plastic', '#a5281e'), 'LRFKB')


if __name__ == '__main__': run('depotmach')                             # site_depotmach2.py takes its shapes from here
