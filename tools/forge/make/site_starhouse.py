"""The observatory: drum of whitewashed brick, dome of copper with its slit and two shutters, the painted sky inside it, the house of the watcher, the telescope (src/art/starhouse.js puts it all up)

The round things stand in the measures of the plan: y 0 is the ground, x and z 0 the middle of the drum, the door in +z. One sector of the wall is made, eleven are put up. What repeats along a wall is 1 m long and stretched.
Dome: Y0 its middle, RO and RI its two skins. The slit has parallel sides, |x| < SW, and goes from the ring in front over the top to TB degrees.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
F0, Y0, RO, RI, SW, TB, RW = .12, 2.92, 3.98, 3.86, .62, 114, 4.02
WHITE, CREAM, STONE, BLUE, NIGHT, BRASS, IRON, DARK, GOLD = '#f2eee2', '#e9e1cc', '#5d6268', '#3a5488', '#31497f', '#c9a14e', '#4d5358', '#2b2e33', '#ffd873'
COPPER = ['#94c9b2', '#a2d2bb', '#8abda2', '#aad7c0', '#90c2b0', '#9dbf9f', '#b0bd98']
rad = math.radians


# ------------------------------------------------------------------ surfaces with exact normals, whatever few corners they have
def quads(fs, mat):
    """[(corners, normals or one for all), ...] in one piece, turned so that they look where their normals do"""
    P, N, I = [], [], []
    for p, n in fs:
        p = [v3(q) for q in p]; n = [v3(q) for q in n] if np.ndim(n) == 2 else [v3(n)] * len(p); o = len(P); k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); up = k.dot(sum(n, np.zeros(3))) > 0
        P += p; N += [unit(q) for q in n]; I += [x for i in range(1, len(p) - 1) for x in ((o, o + i, o + i + 1) if up else (o, o + i + 1, o + i))]
    K._raw(P, N, I, mat)
def at_(r, y, a): return (r * sin(a), y, r * cos(a))
def round_(prof, a0, a1, n, mat):
    """a profile [(r, y), ...] turned about y from a0 to a1 degrees (0 is +z). Going up it looks outwards"""
    fs = []
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, y1 - y0); nr, ny = (y1 - y0) / l, (r0 - r1) / l
        for i in range(n):
            a, b = (rad(a0 + (a1 - a0) * k / n) for k in (i, i + 1)); na, nb = (nr * sin(a), ny, nr * cos(a)), (nr * sin(b), ny, nr * cos(b)); q = [(at_(r0, y0, a), na), (at_(r0, y0, b), nb), (at_(r1, y1, b), nb), (at_(r1, y1, a), na)]; q = [q[j] for j in range(4) if not (j == 1 and r0 < 1e-6) and not (j == 2 and r1 < 1e-6)]; fs.append(([x[0] for x in q], [x[1] for x in q]))
    quads(fs, mat)
def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTF'):
    """a box with only some of its faces: F +z, K -z, T up, B down"""
    f = {'F': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), 'K': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'T': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), 'B': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), 'L': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)), 'R': ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0))}; quads([f[s] for s in sides], mat)
def strip(prof, mat, x0=-.5, x1=.5):
    """a profile [(z, y), ...] along x. Going up it looks to +z"""
    fs = []
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]): fs.append(([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], (0, z0 - z1, y1 - y0)))
    quads(fs, mat)
def starry(p, n, up, r, mat, k=5, deep=.42, high=0.):
    """a flat star (or, with high, one that stands out) at p, looking along n"""
    p, n = v3(p), unit(v3(n)); a = v3(up); a = unit(a - n * a.dot(n)); b = np.cross(n, a); c = [p + (a * cos(i / k * PI) + b * sin(i / k * PI)) * r * (1 if i % 2 == 0 else deep) for i in range(2 * k)]
    if high: quads([([p + n * high, c[i], c[(i + 1) % (2 * k)]], unit(n + unit(c[i] + c[(i + 1) % (2 * k)] - 2 * p) * .5)) for i in range(2 * k)], mat)
    else: K._raw([p] + c, [n] * (2 * k + 1), [x for i in range(2 * k) for x in (0, 1 + i, 1 + (i + 1) % (2 * k))] if np.cross(c[0] - p, c[1] - p).dot(n) > 0 else [x for i in range(2 * k) for x in (0, 1 + (i + 1) % (2 * k), 1 + i)], mat)


# ------------------------------------------------------------------ the drum
def brickwhite(p, n): return shade('#ffffff', .88 + .12 * min(1, max(0, (p[1] - .5) / .8)))
def inside_(r, ys): return [(r, y) for y in ys]                      # rows of corners: a wall whose only corners lie in the angles is dark all over
@part
def foundation(): round_([(4.42, -.5), (4.24, F0), (3.9, F0)], 0, 360, 18, M('concrete', '#8b8880'))
@part
def sector():                                                           # 30 degrees of wall, between two pilasters
    s = M('block', STONE); round_([(4.10, F0), (4.10, .52), (4.04, .60), (4.0, .60)], -15, 15, 2, s); round_(inside_(RW, (.58, .95, 2.1, 2.44)), -15, 15, 2, M('brick', brickwhite, 'wall'))
    c = M('plaster', WHITE, 'wall'); round_([(4.0, 2.38), (4.06, 2.43), (4.06, 2.50), (4.17, 2.57), (4.17, 2.64), (3.88, 2.645)], -15, 15, 2, c)
@part
def sector_i():
    w = M('wood', NIGHT); round_([(3.83, 1.06), (3.83, F0)], -15, 15, 2, w); round_([(3.80, .28), (3.80, F0)], -15, 15, 2, M('wood', '#26365c')); round_([(3.83, .31), (3.80, .28)], -15, 15, 2, M('wood', '#26365c')); o = M('wood', '#8a6a42'); round_([(3.83, 1.13), (3.785, 1.13), (3.785, 1.08), (3.83, 1.05)], -15, 15, 2, o); round_(inside_(3.832, (2.64, 2.25, 1.5, 1.10)), -15, 15, 2, M('plaster', CREAM, 'room'))
    for i in range(2):                                                  # battens over the joints of the boards
        a = rad(-7.5 + i * 15); c, s = cos(a), sin(a)
        quads([([(3.788 * s + x * c, y, 3.788 * c - x * s) for x, y in ((-.016, .29), (.016, .29), (.016, 1.07), (-.016, 1.07))], (-s, 0, -c))], M('wood', '#41609e'))
@part
def pilaster():
    c = M('plaster', WHITE, 'wall'); z = 4.125; s = M('block', STONE); crate(-.215, .215, F0, .55, 3.98, z + .045, s, 'LRF'); strip([(z + .045, .55), (z, .62)], s, -.215, .215); crate(-.18, .18, .55, 2.34, 3.98, z, c, 'LR'); strip([(z, y) for y in (.58, 1.0, 2.3)], c, -.18, .18); crate(-.205, .205, 2.28, 2.35, 4.06, z + .025, c, 'LRFB'); strip([(z, 2.34), (z + .07, 2.45), (z + .07, 2.60), (3.9, 2.65)], c, -.215, .215); crate(-.215, .215, 2.34, 2.62, 4.0, z + .06, c, 'LR')
@part
def portal():                                                           # the flat field with the door in it, a little hood of copper and a star
    b, s, c, x = M('brick', brickwhite, 'wall'), M('block', STONE), M('plaster', WHITE, 'wall'), .97
    for e in (-1, 1): l, r = sorted((e * .50, e * x)); crate(l, r, F0, 2.24, 3.8, 4.0, b, 'F'); crate(*sorted((e * .565, e * x)), F0, .52, 3.9, 4.055, s, 'LRF'); strip([(4.055, .52), (4.0, .60)], s, *sorted((e * .565, e * x)))
    crate(-x, x, 2.20, 2.60, 3.8, 4.0, b, 'F'); round_([(4.0, 2.38), (4.06, 2.43), (4.06, 2.50), (4.17, 2.57), (4.17, 2.64), (3.88, 2.645)], -15, 15, 2, c)
    k = M('sheet', COPPER[0]); d = M('sheet', '#4d7a6c'); n = 6; p = [(-.74 + 1.48 * i / n, 2.262 + .10 * sin(PI * i / n)) for i in range(n + 1)]; fs = [([(x0, y0, 4.0), (x1, y1, 4.0), (x1, y1, 4.40), (x0, y0, 4.40)], [(-(y1 - y0) * 2, 1, 0)] * 4) for (x0, y0), (x1, y1) in zip(p, p[1:])]; quads(fs, k); quads([([q[0][1], q[0][0], q[0][3], q[0][2]], (0, -1, 0)) for q in [([(a[0][0], a[0][1] - .03, a[0][2]) for a in [(pt,) for pt in f[0]]], 0) for f in fs]], M('wood', BLUE)); quads([([(x0, y0 - .04, 4.40), (x1, y1 - .04, 4.40), (x1, y1, 4.40), (x0, y0, 4.40)], (0, 0, 1)) for (x0, y0), (x1, y1) in zip(p, p[1:])], d)
    for e in (-1, 1): quads([([(e * .74 + t, 2.222, 4.0), (e * .74 + t, 2.222, 4.40), (e * .74 + t, 2.264, 4.40), (e * .74 + t, 2.264, 4.0)], (e, 0, 0)) for t in (0,)], d); crate(e * .66 - .02, e * .66 + .02, 2.02, 2.25, 4.0, 4.04, M('steel', DARK), 'LRF'); rod((e * .66, 2.05, 4.02), (e * .66, 2.25, 4.34), .014, M('steel', DARK), 4)
@part
def portal_i():                                                         # from the room: the flat field and the two posts beside it
    w, p, o = M('wood', NIGHT), M('plaster', CREAM, 'room'), M('wood', '#8a6a42')
    for e in (-1, 1): a = sorted((e * .565, e * .98)); crate(*a, F0, 1.06, 3.80, 3.9, w, 'K'); crate(*a, 1.05, 1.13, 3.76, 3.8, o, 'KTB'); crate(*sorted((e * .50, e * .98)), 1.10, 2.24, 3.802, 3.9, p, 'K')
    crate(-.98, .98, 2.20, 2.64, 3.802, 3.9, p, 'K')
@part
def post_i(): crate(-.11, .11, F0, 2.60, 3.70, 3.9, M('wood', NIGHT), 'LRK'); crate(-.125, .125, F0, .32, 3.685, 3.9, M('wood', '#26365c'), 'LRKT'); crate(-.125, .125, 2.46, 2.60, 3.685, 3.9, M('wood', '#26365c'), 'LRKB')
@part
def oculus():                                                           # a round opening with slats, in a ring of stone
    c = M('plaster', WHITE, 'wall'); b = M('wood', BLUE); z = RW; n = 9; p = lambda r, z_, i: (r * cos(i / n * TAU), 1.62 + r * sin(i / n * TAU), z_); k = lambda i: (cos(i / n * TAU), sin(i / n * TAU), 0)
    quads([([p(.33, z - .02, i), p(.33, z - .02, i + 1), p(.31, z + .05, i + 1), p(.31, z + .05, i)], [k(i), k(i + 1), k(i + 1), k(i)]) for i in range(n)], c); quads([([p(.31, z + .05, i), p(.31, z + .05, i + 1), p(.235, z + .05, i + 1), p(.235, z + .05, i)], (0, 0, 1)) for i in range(n)], c); quads([([p(.235, z + .05, i), p(.235, z + .05, i + 1), p(.235, z + .004, i + 1), p(.235, z + .004, i)], [tuple(-v for v in k(j)) for j in (i, i + 1, i + 1, i)]) for i in range(n)], M('wood', '#26365c'))
    for i in range(5): y = -.16 + i * .08; w = math.sqrt(.235 ** 2 - y * y); strip([(z + .04, 1.62 + y - .042), (z + .006, 1.62 + y + .04)], b, -w, w)


# ------------------------------------------------------------------ what the dome turns on
@part
def gear():                                                             # the toothed ring, and the ring of the dome over it
    n = 44; d = M('steel', '#6a6455'); fs = []
    for i in range(n):
        a, b, c = (rad((i + k) * 360 / n) for k in (0, .5, 1)); p, q, r = at_(3.90, 0, a), at_(3.96, 0, b), at_(3.90, 0, c)
        for u, v in ((p, q), (q, r)): fs.append(([(u[0], 2.63, u[2]), (v[0], 2.63, v[2]), (v[0], 2.82, v[2]), (u[0], 2.82, u[2])], (v[2] - u[2], 0, u[0] - v[0]) if (v[2] - u[2]) * u[0] + (u[0] - v[0]) * u[2] > 0 else (u[2] - v[2], 0, v[0] - u[0])))
    quads(fs, d); round_([(3.88, 2.81), (4.09, 2.81), (4.085, 2.95), (3.95, 2.995)], 0, 360, 24, M('sheet', '#7fb3a0'))
@part
def roller():                                                           # one of twelve: it runs under the ring, in a shoe on the wall
    w, s = M('bare', '#9b958a'), M('steel', IRON); n = 7; p = lambda i, z: (.083 * cos(i / n * TAU), 2.727 + .083 * sin(i / n * TAU), z); k = lambda i: (cos(i / n * TAU), sin(i / n * TAU), 0); quads([([p(i, 4.0), p(i + 1, 4.0), p(i + 1, 4.09), p(i, 4.09)], [k(i), k(i + 1), k(i + 1), k(i)]) for i in range(n)] + [([p(i, 4.09) for i in range(n)], (0, 0, 1))], w); crate(-.12, .12, 2.64, 2.662, 3.95, 4.15, s, 'TF'); crate(-.028, .028, 2.66, 2.75, 4.095, 4.125, s, 'F')
@part
def curb_i():
    b = M('steel', '#2c406e'); round_([(3.90, 3.0), (3.72, 2.985), (3.72, 2.66), (3.835, 2.58)], 0, 360, 24, b); round_([(3.712, 2.845), (3.712, 2.82)], 0, 360, 24, M('bare', BRASS))


# ------------------------------------------------------------------ the dome
ROWS = [0, 14, 28, 42, 56, 69, 80, 90]; NG = 24; ZB = RO * cos(rad(TB))  # ZB: how far back the slit goes
def sky(a, e): return v3((cos(rad(e)) * sin(rad(a)), sin(rad(e)), cos(rad(e)) * cos(rad(a))))      # a: degrees round from the door, e: degrees over the ring
def cut(poly, f):
    """the part of a polygon where f(p) >= 0, f linear"""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        a, b = f(p), f(q)
        if a >= 0: out.append(p)
        if (a < 0) != (b < 0): out.append(p + (q - p) * (a / (a - b)))
    return out
def cells(R):
    zb = ZB * R / RO
    for j, (e0, e1) in enumerate(zip(ROWS, ROWS[1:])):
        for i in range(NG):
            a0, a1 = i * 360 / NG, (i + 1) * 360 / NG; p = [sky(a0, e0) * R, sky(a1, e0) * R, sky(a1, e1) * R] + ([sky(a0, e1) * R] if e1 < 90 else [])
            for q in (cut(p, lambda v: v[0] - SW), cut(p, lambda v: -SW - v[0]), cut(cut(cut(p, lambda v: SW - v[0]), lambda v: SW + v[0]), lambda v: zb - v[2])):
                if len(q) > 2 and np.linalg.norm(sum((np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(q) - 1)), np.zeros(3))) > 1e-3: yield i, j, q
UPD = v3((0, Y0, 0)); rnd = lambda i, j: (math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1
def along(c, R, t): r = math.sqrt(R * R - c * c); return v3((c, Y0 + r * sin(rad(t)), r * cos(rad(t))))      # on the sphere R, at x = c, t degrees from the front over the top
def arch(fs, c0, r0, c1, r1, t0, t1, n, want):
    """a strip between two such lines. want(t): where it looks"""
    for i in range(n):
        a, b = (t0 + (t1 - t0) * k / n for k in (i, i + 1)); fs.append(([along(c0, r0, a), along(c0, r0, b), along(c1, r1, b), along(c1, r1, a)], [want(a), want(b), want(b), want(a)]))
out_ = lambda t: (0, sin(rad(t)), cos(rad(t))); in_ = lambda t: (0, -sin(rad(t)), -cos(rad(t)))
@part
def dome():
    by = {}
    for i, j, q in cells(RO): by.setdefault(int(rnd(i, j) * 6.35), []).append(([p + UPD for p in q], [unit(p) for p in q]))
    for k, fs in by.items(): quads(fs, M('sheet', (lambda c: lambda p, n: shade(c, .84 + .16 * min(1, (p[1] - Y0) / 1.5)))(COPPER[k])))
    m = M('sheet', '#7db3a0'); h = .035
    for i in range(NG):                                                 # standing seams; every second one ends before the top
        a = i * 360 / NG; s = v3((cos(rad(a)), 0, -sin(rad(a)))); fs = []
        for e0, e1 in zip(ROWS, ROWS[1:4 if i % 2 else 7]):
            p, q = sky(a, e0), sky(a, e1); hit = [abs(v[0] * RO) < SW + .1 and v[2] * RO > ZB - .05 for v in (p, q)]
            if all(hit): continue
            if any(hit):                                                # as far as the frame of the slit
                lo, hi = (p, q) if hit[1] else (q, p)
                for _ in range(12): mid = unit(lo + hi); lo, hi = (lo, mid) if abs(mid[0] * RO) < SW + .1 and mid[2] * RO > ZB - .05 else (mid, hi)
                p, q = (p, lo) if hit[1] else (lo, q)
            c = lambda v, w, r: v * r + s * w + UPD
            for w in (-1, 1): fs.append(([c(p, w * .022, RO - .004), c(q, w * .022, RO - .004), c(q, 0, RO + h), c(p, 0, RO + h)], [unit(p * .5 + s * w)] * 4))
        if fs: quads(fs, m)
@part
def slit():                                                             # the frame of the slit, the rails and the two shutters, pushed aside
    f, d, r = M('steel', '#5b8078'), M('sheet', '#7db3a0'), M('bare', '#8f8c82'); t0, t1, n = 1, TB, 10
    for e in (-1, 1):
        a, b = e * SW, e * (SW + .09); fs = []; arch(fs, a, RI - .06, a, RO + .075, t0, t1, n, lambda t: (-e, 0, 0)); arch(fs, a, RO + .075, b, RO + .075, t0, t1, n, out_); arch(fs, b, RO + .075, b, RO - .01, t0, t1, n, lambda t: (e, 0, 0)); quads(fs, f)
        x0, x1, R, L0, L1 = e * .74, e * 1.43, RO + .150, 2.5, TB + 5; xm = (x0 + x1) / 2; nn = lambda t: lambda c: tuple(unit(along(c, R, t) - UPD)); fs = []
        for c0, c1 in ((x0, xm), (xm, x1)):
            for i in range(9): a, b = (L0 + (L1 - L0) * k / 9 for k in (i, i + 1)); fs.append(([along(c0, R, a), along(c0, R, b), along(c1, R, b), along(c1, R, a)], [nn(a)(c0), nn(b)(c0), nn(b)(c1), nn(a)(c1)]))
        quads(fs, M('sheet', lambda p, n: shade(COPPER[1], .88 + .12 * min(1, (p[1] - Y0) / 1.5)))); fs = []; arch(fs, x0, R, x0, R - .085, L0, L1, 9, lambda t: (-e, 0, 0)); arch(fs, x1, R, x1, R - .085, L0, L1, 9, lambda t: (e, 0, 0))
        for t, s in ((L0, 1), (L1, -1)): fs += [([along(u, R, t), along(v, R, t), along(v, R - .085, t), along(u, R - .085, t)], (0, -s * cos(rad(t)), s * sin(rad(t)))) for u, v in ((x0, xm), (xm, x1))]
        for t in (42, 80): fs += [([along(u, R + .002, t - w), along(v, R + .002, t - w), along(v, R + .032, t), along(u, R + .032, t)], [unit(v3(out_(t)) + v3((0, cos(rad(t)), -sin(rad(t)))) * (-1.2 if w > 0 else 1.2))] * 4) for w in (.45, -.45) for u, v in ((x0, xm), (xm, x1))]
        quads(fs, d)
    for t, R in ((1.6, RO + .10), (TB + 2.2, RO + .085)): tube([along(x, R, t) for x in (-1.62, -1.1, -.55, 0, .55, 1.1, 1.62)], .021, r, seg=4, res=1)
    for x in (-1.60, -.95, .95, 1.60): box((.05, .09, .10), tuple(along(x, RO + .04, TB + 2.2)), f, (-TB, 0, 0), r=0)
    p = [along(x, r_, t) for x in (-SW, SW) for r_, t in ((RI - .06, TB), (RO + .075, TB), (RO + .075, TB + 2.0), (RI - .06, TB + 2.0))]; c = lambda *i: [p[k] for k in i]; v = v3((0, -cos(rad(TB)), sin(rad(TB)))); quads([(c(0, 4, 5, 1), v), (c(1, 5, 6, 2), out_(TB)), (c(2, 6, 7, 3), -v), (c(3, 7, 4, 0), in_(TB))], f)
    crate(-SW, SW, Y0 + .02, Y0 + .10, 3.78, 4.03, f, 'KTF')
@part
def dome_i():                                                           # the sky somebody painted
    top = lambda p, n: mixed('#4a66a8', '#27386e', min(1, max(0, (p[1] - Y0) / 2.6)))
    quads([([p + UPD for p in q], [-unit(p) for p in q]) for i, j, q in cells(RI)], M('plaster', top, 'sky')); w = M('steel', '#2c406e')
    for e in (-1, 1): a, b = e * SW, e * (SW + .09); fs = []; arch(fs, a, RI - .06, b, RI - .06, 1, TB + 1, 10, in_); arch(fs, b, RI - .06, b, RI + .01, 1, TB + 1, 10, lambda t: (e, 0, 0)); quads(fs, w)
    stars()
def mixed(a, b, k): h = lambda s: [int(s[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(round(x + (y - x) * k) for x, y in zip(h(a), h(b)))
def paint(d, off=.016):
    """where a line from the middle meets the (flat) cells of the inner skin, a little before it"""
    d = unit(v3(d)); a = math.degrees(math.atan2(d[0], d[2])) % 360; e = math.degrees(math.asin(d[1])); i = int(a // (360 / NG)); j = max(k for k in range(len(ROWS) - 1) if ROWS[k] <= e + 1e-9); a0, a1 = i * 360 / NG, (i + 1) * 360 / NG; p, q, r = sky(a0, ROWS[j]), sky(a1, ROWS[j]), sky(a0, ROWS[j + 1]); n = np.cross(q - p, r - p); return d * (RI * n.dot(p) / n.dot(d) - off) + UPD
free = lambda d, m=.16: d[1] > .03 and not (abs(d[0]) * RI < SW + m and d[2] * RI > ZB - m)
# constellations: where (round, over the ring), how big, turned; stars (degrees to the right and up, size), lines
FIG = {
    'hunter': ((181, 33), 2.1, 0, [(-3.6, 7.4, 3), (3.4, 6.6, 2), (.3, 10, 1), (-1.3, -.3, 2), (0, 0, 2), (1.3, .5, 2), (-2.3, -8.4, 2), (4, -7.6, 3), (8, 7.5, 1), (8.6, 4.6, 1), (8, 2, 1), (-.4, -4, 1)], [(0, 2), (2, 1), (0, 3), (1, 5), (3, 4), (4, 5), (3, 6), (5, 7), (6, 7), (1, 9), (8, 9), (9, 10), (4, 11)]),
    'dipper': ((134, 46), 1.9, 14, [(-13, 1, 2), (-7.4, 3.2, 3), (-3.4, 2, 2), (.6, .4, 2), (1.8, -4.4, 2), (8.6, -4.6, 2), (9.2, 1, 3)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]),
    'throne': ((226, 50), 1.9, -12, [(-6, 2.6, 2), (-3, -1.4, 2), (0, 1.6, 3), (3.2, -2, 2), (6, 2.2, 2)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
    'scorpion': ((241, 21), 1.7, 0, [(9, 5, 2), (9.6, 1.6, 2), (8.4, -1.6, 2), (4.6, 1.4, 1), (3, .2, 3), (1.6, -1.4, 1), (-.6, -5, 2), (-.9, -8, 2), (-4, -9, 1), (-7.2, -8.2, 2), (-7.6, -5.4, 1), (-6, -4, 2)], [(0, 3), (1, 3), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11)]),
    'swan': ((97, 27), 1.9, 24, [(0, 8, 3), (0, 3.4, 2), (-.2, -2, 1), (-.3, -9, 2), (6.4, 1, 2), (10, -3, 1), (-5.4, 4.6, 2), (-9, 5, 1)], [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (1, 6), (6, 7)]),
    'lion': ((291, 31), 1.8, 0, [(7, -3.6, 3), (7.2, .4, 1), (5, 2.2, 2), (5.6, 5.2, 1), (8, 6.8, 1), (10, 5.4, 1), (-4, 2, 2), (-9.4, -.6, 3), (-4, -1.8, 1)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (6, 7), (7, 8), (8, 0)]),
    'lyre': ((66, 42), 2.0, 0, [(0, 4, 3), (-1.6, 1.6, 1), (.9, 1.2, 1), (-.6, -3.4, 1), (-2.9, -2.8, 1)], [(0, 2), (1, 2), (2, 3), (3, 4), (4, 1)]),
}
def stars():
    g_, l_ = M('plain', GOLD), M('plain', '#d9b25c'); used = []
    for (a, e), k, turn_, S, L in FIG.values():
        m = sky(a, e); u = unit(np.cross((0, 1, 0), m)) * -1; v = np.cross(m, u) * -1; v = v if v[1] > 0 else -v; c, s = cos(rad(turn_)), sin(rad(turn_)); D = [unit(m + u * math.tan(rad((x * c - y * s) * k)) + v * math.tan(rad((x * s + y * c) * k))) for x, y, _ in S]
        for i, j in L:
            p, q = D[i], D[j]; n = max(1, int(np.linalg.norm(p - q) / .24)); P_ = [unit(p + (q - p) * (.10 + .80 * t / n)) for t in range(n + 1)]; w = unit(np.cross(p, q)) * .011; quads([([paint(x, .013) - w, paint(y, .013) - w, paint(y, .013) + w, paint(x, .013) + w], -unit(x)) for x, y in zip(P_, P_[1:]) if free(x) and free(y)] or [([v3((0, 0, 0))] * 3, (0, 1, 0))], l_)
        for d, (_, _, z) in zip(D, S):
            near = any(abs(d.dot(u)) > .9996 for u in used); used.append(d)
            if near or not free(d): continue
            if z > 1: starry(paint(d, .024), -d, (0, 1, 0), (.064, .092)[z - 2], g_, 4 if z < 3 else 5, .36)
            else: u = unit(np.cross((0, 1, 0), d)); w = np.cross(d, u); p = paint(d, .024); quads([([p + w * .05, p + u * .034, p - w * .05, p - u * .034], -d)], g_)
    fs = []; i = 0                                                      # the many small ones
    while len(fs) < 52 and i < 900:
        i += 1; d = sky(rnd(i, 1) * 360, math.degrees(math.asin(.05 + .93 * rnd(i, 2))))
        if not free(d, .2) or any(d.dot(u) > .9975 for u in used): continue
        used.append(d); p = paint(d, .018); n = -d; u = unit(np.cross(n, (0, 1, .01))); v = np.cross(n, u); r = .012 + .016 * rnd(i, 3) ** 2; fs.append(([p + v * r * 1.3, p + u * r, p - v * r * 1.3, p - u * r], n))
    quads(fs, g_); fs = []                                              # a line with the degrees on it, just over the ring
    for i in range(24):
        a, b = i * 15, i * 15 + 15; p, q = (sky(x, 6.2) for x in (a, b))
        if free(p, .1) and free(q, .1): w = v3((0, .010, 0)); fs.append(([paint(p) - w, paint(q) - w, paint(q) + w, paint(p) + w], -p))
        if free(p, .1): s = unit(np.cross(p, (0, 1, 0))) * .010; t = sky(a, 8.6 if i % 2 == 0 else 7.4); fs.append(([paint(p) - s, paint(p) + s, paint(t) + s, paint(t) - s], -p))
    quads(fs, l_)
    def disc(a, e): m = sky(a, e); u = unit(np.cross(m, (0, 1, 0))); v = np.cross(u, m); return lambda x, y, off=.02: paint(unit(m + u * x / RI + v * y / RI), off), -m
    f, n = disc(329, 34); R = .34; O = [(R * cos(t), R * sin(t)) for t in span(rad(60), rad(300), 9)]; I_ = [(.13 + .285 * cos(t), .285 * sin(t)) for t in span(rad(83), rad(277), 9)]; quads([([f(*p) for p in (a, b, d, c)], n) for a, b, c, d in zip(O, O[1:], I_, I_[1:])], g_)      # the moon
    f, n = disc(31, 31); k = 12; c = [(.17 * cos(i / k * TAU), .17 * sin(i / k * TAU)) for i in range(k)]; quads([([f(0, 0, .03), f(*c[i], .03), f(*c[(i + 1) % k], .03)], n) for i in range(k)] + [([f(*(.20 * cos(t - .19) * 1, .20 * sin(t - .19))), f((.36 if i % 2 else .29) * cos(t), (.36 if i % 2 else .29) * sin(t)), f(.20 * cos(t + .19), .20 * sin(t + .19))], n) for i in range(k) for t in (i / k * TAU,)], g_)      # the sun


# ------------------------------------------------------------------ the floor in the drum: boards, the stone the telescope stands on (not the floor: nobody's step shakes it), the meridian in brass
@part
def floor_d():
    n = 17; R = 3.87
    for i in range(n):
        x0, x1 = (-R + 2 * R * k / n for k in (i, i + 1)); z = lambda x: math.sqrt(max(0, R * R - x * x)); c = M('wood', shade('#a87c50', .80 + .34 * rnd(i, 5))); y = F0 + .012; quads([([(x0, y, -z(x0)), (x1 - .006, y, -z(x1)), (x1 - .006, y, z(x1)), (x0, y, z(x0))], (0, 1, 0))], c)
@part
def floor_b():                                                          # the other way round, so that its grain may be the plain one
    s, b = M('concrete', '#a7a294'), M('bare', BRASS); y = F0 + .012; round_([(.76, y - .005), (.76, y + .012), (0, y + .014)], 0, 360, 16, s); round_([(.84, y + .006), (.77, y + .006)], 0, 360, 16, b)
    for a, c in ((.84, 3.72), (-3.72, -.84)): quads([([(-.016, y + .006, a), (.016, y + .006, a), (.016, y + .006, c), (-.016, y + .006, c)], (0, 1, 0))], b)
    for i in range(8):
        for e in (-1, 1): z = e * (1.1 + i * .34); w = .13 if i % 2 else .07; quads([([(-w, y + .005, z - .008), (w, y + .005, z - .008), (w, y + .005, z + .008), (-w, y + .005, z + .008)], (0, 1, 0))], b)


# ------------------------------------------------------------------ the house. y 0: its floor, z 0: the face of the wall, 1 m long
@part
def h_plinth(): s = M('block', STONE); strip([(.075, -.01), (.075, .38), (.0, .47)], s)
@part
def h_plinth_end(): s = M('block', STONE); quads([([(0, -.01, 0), (0, -.01, .075), (0, .38, .075), (0, .47, 0)], (1, 0, 0))], s)
@part
def h_frieze():                                                         # blue boards under the roof, with a small moulding
    strip([(.022, 2.22), (.022, 2.50)], M('wood', '#ffffff', 'blue')); strip([(.0, 2.17), (.045, 2.185), (.045, 2.215), (.02, 2.235)], M('wood', CREAM))
@part
def h_star(): starry((0, 2.36, .026), (0, 0, 1), (0, 1, 0), .066, M('bare', '#f0c868'), 5, .42, .012)
@part
def h_corner(a=.05, k=.105, h=.075):                                      # a pilaster like those of the drum, in the height of the house: this one goes round the corner, the other ends at it
    c, s = M('plaster', WHITE, 'wall'), M('block', STONE); crate(-a, .24, .40, 2.19, 0, .05, c, 'LRF'); crate(-k, .264, -.01, .42, 0, .105, s, 'LRF'); strip([(.105, .42), (.05, .49)], s, -k, .264); crate(-h, .26, 2.08, 2.19, .04, .075, c, 'LRFB')
@part
def h_corner_s(): h_corner(0, 0, -.002)
@part
def rplate():                                                           # 1 m of roof between front (z 2.75) and back: copper in lanes, boards under the eaves
    c, m = [M('sheet', shade(COPPER[k], .96)) for k in (0, 1, 4)], M('sheet', '#5f9180'); y = .185
    for i in range(4): x0, x1 = -.5 + i * .25, -.25 + i * .25; quads([([(x0, y, -2.72), (x1, y, -2.72), (x1, y, 2.72), (x0, y, 2.72)], (0, 1, 0))], c[i % 3]); quads([([(x0 - .008 * 1, y, a), (x0 - .008, y, b), (x0, y + .035, b), (x0, y + .035, a)], (-1, .6, 0)) for a, b in ((-2.7, 2.7),)] + [([(x0 + .008, y, a), (x0 + .008, y, b), (x0, y + .035, b), (x0, y + .035, a)], (1, .6, 0)) for a, b in ((-2.7, 2.7),)], m)
    w = M('wood', CREAM)
    for e in (-1, 1): crate(-.5, .5, 0, .18, *sorted((e * 2.48, e * 2.74)), w, 'B')
@part
def verge(): strip([(-.02, .245), (.0, .245), (.06, .235), (.06, .03), (.03, .015), (.0, .015)][::-1], M('sheet', '#6a9a88'))      # the edge of it along the sides; here 1 m along x
@part
def rim():                                                              # its edge in front and behind: a gutter of copper on a blue board. y 0: foot of its solid, z 0: its middle
    strip([(.055, -.19), (.078, -.18), (.078, -.02), (.125, .02), (.14, .10), (.13, .205), (.10, .225), (-.06, .21), (-.065, .0)], M('sheet', '#6a9a88')); strip([(.0, -.19), (.055, -.19)], M('wood', CREAM))
@part
def rimend(): quads([([(0, -.19, .0), (0, -.18, .078), (0, -.02, .078), (0, .02, .125), (0, .10, .14), (0, .205, .13), (0, .225, .10), (0, .21, -.06), (0, .0, -.065)], (1, 0, 0))], M('sheet', '#5f9180'))
@part
def ceil(): m = M('plain', '#e6ebee'); quads([([(-.5, 0, -2.3), (.5, 0, -2.3), (.5, 0, 2.3), (-.5, 0, 2.3)], (0, -1, 0))], m); [crate(-.5, .5, -.035, 0, z - .05, z + .05, M('wood', '#8ea3c4'), 'KFB') for z in (-1.55, 0, 1.55)]
@part
def shutter():                                                          # .48 x 1.1, folded back against the wall
    b, d, c = M('wood', '#ffffff', 'blue'), M('wood', '#c2c8d6', 'blue'), M('plain', CREAM); crate(-.235, .235, 0, 1.1, .012, .036, d, 'F')
    for x in (-.205, .205): crate(x - .035, x + .035, 0, 1.1, .0, .052, b, 'LRTBF')
    for y in (.045, .60, 1.055): crate(-.17, .17, y - .044, y + .044, .03, .050, b, 'TBF')
    for i in range(5): y = .14 + i * .083; strip([(.050, y - .036), (.037, y + .040)], b, -.17, .17)
    starry((0, .83, .040), (0, 0, 1), (0, 1, 0), .085, c, 5, .42)
@part
def plaque(): b = M('bare', BRASS); crate(-.17, .17, -.115, .115, 0, .010, b); crate(-.16, .16, -.105, .105, .008, .016, M('bare', '#dbb668')); [crate(x - .007, x + .007, y - .007, y + .007, .016, .020, M('bare', '#8d6f34'), 'F') for x in (-.145, .145) for y in (-.09, .09)]
@part
def vane():                                                             # a moon that catches the wind, a star on the other end
    s, b = M('steel', DARK), M('bare', '#f0c868'); cyl(.10, .03, (0, .015, 0), s, seg=8, r=0); cyl(.021, 1.20, (0, .61, 0), s, seg=6, r=0, top=.014); lathe([(0, .58), (.058, .62), (.058, .66), (0, .70)], (0, 0, 0), b, seg=7); rod((-.60, 1.06, 0), (.46, 1.06, 0), .010, s, 4); lathe([(0, 1.19), (.026, 1.215), (0, 1.27)], (0, 0, 0), b, seg=5)
    O = [(-.50 + .20 * cos(t), 1.06 + .20 * sin(t)) for t in span(rad(55), rad(305), 6)]; I_ = [(-.415 + .155 * cos(t), 1.06 + .155 * sin(t)) for t in span(rad(80), rad(280), 6)]; plate(O + I_[::-1], .014, (0, 0, 0), b, r=0)
    k = [(.50 + r * cos(i * PI / 5), 1.06 + r * sin(i * PI / 5)) for i in range(10) for r in (.12 if i % 2 == 0 else .05,)]; plate(k, .014, (0, 0, 0), b, r=0)
    for x, z in ((.22, 0), (0, .22)): rod((-x, .80, -z), (x, .80, z), .009, s, 3)
# in its rooms
@part
def r_dado(): w = M('wood', '#8ea3c4'); strip([(.012, .09), (.012, .90)], w); d = M('wood', '#50689a'); strip([(.022, -.0), (.022, .10), (.010, .115)], d); strip([(.010, .88), (.036, .90), (.036, .935), (.008, .945)], d)
@part
def r_tile(): strip([(.012, .0), (.012, 1.38)], M('tile', '#e8efec')); strip([(.010, 1.37), (.024, 1.375), (.024, 1.42), (.006, 1.43)], M('tile', '#3a5488'))
@part
def r_floor():                                                          # 4.2 x 4.6
    for i in range(14): x0, x1 = (-2.1 + 4.2 * k / 14 for k in (i, i + 1)); quads([([(x0, 0, -2.3), (x1 - .006, 0, -2.3), (x1 - .006, 0, 2.3), (x0, 0, 2.3)], (0, 1, 0))], M('wood', shade('#a67d55', .80 + .36 * rnd(i, 9))))
@part
def r_tiles():                                                          # 1.95 x 2
    a, b = M('tile', '#dfe5e2'), M('tile', '#40598c'); n = 5; fs = [[], []]
    for i in range(n):
        for j in range(n): x, z, u, v = -.97 + 1.94 * i / n, -1. + 2. * j / n, 1.94 / n, 2. / n; fs[(i + j) % 2].append(([(x, 0, z), (x + u, 0, z), (x + u, 0, z + v), (x, 0, z + v)], (0, 1, 0)))
    quads(fs[0], a); quads(fs[1], b)
@part
def frame_chart():                                                      # round the star map on the wall: 1.5 x 1.05, y 0 its foot
    o = M('wood', '#8a6a42')
    for e in (-1, 1): crate(*sorted((e * .735, e * .80)), -.05, 1.10, 0, .045, o, 'LRTBF')
    for y in (-.05, 1.035): crate(-.74, .74, y, y + .065, 0, .045, o, 'TBF')


# ------------------------------------------------------------------ the telescope. mount: y 0 the floor. tube: 0 where it turns (1.75 over the floor), the sky in +z
BR, BL, ST = lambda c=BRASS: M('bare', c), lambda c='#30363d': M('steel', c), lambda c='#9a9a92': M('bare', c)
@part
def t_mount():
    lathe([(.0, .0), (.37, .0), (.37, .045), (.33, .075), (.235, .105), (.20, .20), (.175, .34), (.155, .90), (.14, 1.20), (.165, 1.30), (.165, 1.37), (0, 1.37)], (0, .02, 0), BL(), seg=14)
    for y, r in ((.36, .186), (1.16, .150)): lathe([(r - .02, -.025), (r, -.018), (r, .018), (r - .02, .025)], (0, .02 + y, 0), BR(), seg=14)
    for i in range(6): a = i / 6 * TAU + .3; cyl(.021, .03, (.30 * cos(a), .105, .30 * sin(a)), BR('#a9853f'), seg=6, r=0)
    box((.70, .085, .17), (0, 1.425, 0), BL(), r=0)
    for e in (-1, 1): plate([(-.085, 1.40), (.085, 1.40), (.055, 1.70), (.06, 1.79), (.035, 1.83), (-.035, 1.83), (-.06, 1.79), (-.055, 1.70)], .055, (e * .305, 0, 0), BL(), (0, 90, 0), r=.006); cyl(.052, .075, (e * .305, 1.75, 0), BR(), 'x', seg=12, r=0)
    # the clock that turned it with the sky: a case with a dial, and the worm under the wheel
    box((.20, .30, .13), (0, .84, -.21), BL('#3c5a58'), r=.014); lathe([(0, .012), (.062, .012), (.068, 0)], (0, .88, -.275), BR(), '-z', seg=12); lathe([(0, .019), (.052, .0165)], (0, .88, -.275), M('plain', '#efe6cc'), '-z', seg=12); rod((0, .88, -.293), (.004, .925, -.293), .004, M('plain', DARK), 3); rod((0, .88, -.293), (.030, .87, -.293), .004, M('plain', DARK), 3)
    rod((.395, .86, -.21), (.395, 1.47, -.05), .010, BR(), 5); rod((.09, .84, -.21), (.40, .86, -.21), .010, BR(), 5); cyl(.030, .15, (.395, 1.468, 0), BR('#a9853f'), 'z', seg=8, r=.003); box((.07, .05, .06), (.355, 1.44, 0), BL(), r=0)
@part
def t_tube():
    Y = .12; t, b, d = BL('#39424c'), BR(), BR('#a9853f'); A = (0, Y, 0)
    lathe([(.0, -1.02), (.10, -1.02), (.165, -.985), (.172, -.90), (.176, -.70)], A, b, 'z', seg=16); lathe([(.172, -.71), (.205, .98)], A, t, 'z', seg=16)      # towards the lens it gets a little wider
    lathe([(.20, .96), (.232, .98), (.240, 1.00), (.240, 1.07), (.222, 1.09), (.222, 1.66), (.243, 1.68), (.247, 1.72), (.243, 1.76), (.215, 1.765), (.205, 1.62), (.19, 1.58)], A, b, 'z', seg=16); quads([([(0, Y, 1.63), (.215 * cos(i / 16 * TAU), Y + .215 * sin(i / 16 * TAU), 1.60), (.215 * cos((i + 1) / 16 * TAU), Y + .215 * sin((i + 1) / 16 * TAU), 1.60)], (0, 0, 1)) for i in range(16)], M('tile', '#5f86ad'))
    for z, r in ((-.70, .176), (-.36, .180), (.36, .193), (.70, .200)): lathe([(r - .01, z - .035), (r + .014, z - .028), (r + .014, z + .028), (r - .01, z + .035)], A, b, 'z', seg=16)
    lathe([(.183, -.16), (.214, -.15), (.214, .15), (.183, .16)], A, t, 'z', seg=16)      # the cradle, and the axle through both arms
    for e in (-1, 1): cyl(.062, .15, (e * .225, 0, 0), BL(), 'x', seg=12, r=0)
    cyl(.030, .11, (.375, 0, 0), ST(), 'x', seg=10, r=0); rod((-.30, 0, 0), (-.80, 0, 0), .024, ST(), 6); cyl(.036, .04, (-.80, 0, 0), b, 'x', seg=8, r=0)
    for x, r, w in ((-.47, .175, .10), (-.60, .175, .10), (-.70, .13, .06)): h = w / 2; lathe([(0, -h), (r - .014, -h), (r, .014 - h), (r, h - .014), (r - .014, h), (.02, h)], (x, 0, 0), BL('#4a525a'), 'x', seg=16)
    # the wheel: 32 teeth, five spokes
    n, x0, x1 = 32, .405, .437; R0, R1, R2 = .262, .284, .225; p = lambda r, a, x: (x, r * sin(a), r * cos(a)); fs = []
    for i in range(n):
        a0, a1, a2 = ((i + k) / n * TAU for k in (0, .5, 1)); m = lambda a: (0, sin(a), cos(a)); q = [(R0, a0), (R1, a1), (R0, a2)]
        for (r0, u), (r1, v) in zip(q, q[1:]): fs.append(([p(r0, u, x0), p(r1, v, x0), p(r1, v, x1), p(r0, u, x1)], m((u + v) / 2)))
        for x, s in ((x0, -1), (x1, 1)): fs.append(([p(R0, a0, x), p(R1, a1, x), p(R0, a2, x)], (s, 0, 0)))
    quads(fs, b); k = 16; fs = []
    for i in range(k):
        a, c = (i / k * TAU, (i + 1) / k * TAU); m = lambda a, s=1: (0, s * sin(a), s * cos(a)); fs.append(([p(R2, a, x0), p(R2, c, x0), p(R2, c, x1), p(R2, a, x1)], [m(a, -1), m(c, -1), m(c, -1), m(a, -1)])); fs += [([p(R2, a, x), p(R2, c, x), p(R0, c, x), p(R0, a, x)], (s, 0, 0)) for x, s in ((x0, -1), (x1, 1))]
    quads(fs, b); cyl(.058, .05, ((x0 + x1) / 2, 0, 0), b, 'x', seg=10, r=0)
    for i in range(5): a = i / 5 * TAU; box((.018, .030, .18), ((x0 + x1) / 2, .143 * sin(a), .143 * cos(a)), b, (-math.degrees(a), 0, 0), r=0)
    # the end one looks into: the drawtube with its rack and two knobs
    lathe([(.0, -1.235), (.066, -1.235), (.074, -1.22), (.074, -1.00)], A, d, 'z', seg=14); cyl(.046, .11, (0, Y, -1.28), ST(), 'z', seg=12, r=0); lathe([(0, -1.405), (.026, -1.405), (.050, -1.425), (.056, -1.41), (.050, -1.36), (.040, -1.32)], A, M('plastic', '#211f1e'), 'z', seg=12); rod((-.13, Y - .085, -1.12), (.13, Y - .085, -1.12), .010, ST(), 6); box((.05, .05, .07), (0, Y - .075, -1.12), d, r=0)
    for e in (-1, 1): cyl(.034, .022, (e * .135, Y - .085, -1.12), b, 'x', seg=8, r=0)
    # the finder on its two rings, a handle under the tail
    x, y = -.13, Y + .262; lathe([(0, -.98), (.016, -.98), (.022, -.88), (.030, -.87), (.030, -.28), (.041, -.25), (.041, -.12), (.0, -.14)], (x, y, 0), b, 'z', seg=8)
    for z in (-.76, -.36): cyl(.042, .025, (x, y, z), t, 'z', seg=8, r=0); rod((x, y - .035, z), (x * .72, Y + .165, z), .013, t, 5)
    tube([(-.05, Y - .165, -.93), (-.05, Y - .235, -.93), (-.05, Y - .235, -.79), (-.05, Y - .165, -.79)], .012, b, seg=4, res=1)


run('starhouse')
