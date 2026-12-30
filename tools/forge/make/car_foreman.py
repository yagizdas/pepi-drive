import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_grub import holed, text_
import random


# ------------------------------------------------------------------ helpers of this file
def _h(*a): v = math.sin(sum(x * k for x, k in zip(a, (127.1, 311.7, 74.7)))) * 43758.5453; return v - math.floor(v)
def noise(x, y, z=0.):
    i, j, k = math.floor(x), math.floor(y), math.floor(z); f = [t * t * (3 - 2 * t) for t in (x - i, y - j, z - k)]
    return sum(_h(i + a, j + b, k + c) * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2]) for a in (0, 1) for b in (0, 1) for c in (0, 1))
def mix(a, b, t): return '#' + ''.join('%02x' % int(clamp(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), t), 0, 255)) for i in (1, 3, 5))
def grime(p, n):
    """the paint of a slab: patchy, mud below, rust running down from the slits"""
    k = .16 * noise(p[0] * 3 + p[2] * 3, p[1] * 1.6, p[2]) + .30 * (1 - smooth(1.0, 1.35, p[1])) + .22 * smooth(.62, .8, noise(p[2] * 7 + p[0] * 7, p[1] * .9, 4)) * smooth(1.8, 1.2, p[1]); return mix('#ffffff', '#8a6446', clamp(k))
def rusty(a, b, s=5.): return lambda p, n: mix(a, b, smooth(.42, .78, noise(p[0] * s, p[1] * s, p[2] * s)))
def crete(p, n): return mix('#8d877b', '#5f594f', noise(p[0] * 23, p[1] * 23, p[2] * 23))
X, Y, Z = 'x', 'y', 'z'
def place(ax, base, sg): return {X: lambda a, b, o: (base + sg * o, b, a), Z: lambda a, b, o: (a, b, base + sg * o), Y: lambda a, b, o: (a, base + sg * o, b)}[ax]      # a, b: along the slab, o: outwards. x: a = z, b = y.  z: a = x, b = y.  y: a = x, b = z
def out_(ax, sg): return {X: (sg, 0, 0), Y: (0, sg, 0), Z: (0, 0, sg)}[ax]
def lines(a, b, step, more=()):
    l = sorted({a, b, *[m for m in more if a < m < b]}); r = [l[0]]
    for q in l[1:]: n = max(1, round((q - r[-1]) / step)); o = r[-1]; r += [lerp(o, q, i / n) for i in range(1, n + 1)]
    return r
def rect(a0, a1, b0, b1, r=.012): return [((a0 + a1) / 2 + x, (b0 + b1) / 2 + y) for x, y in round_rect(a1 - a0, b1 - b0, r, 2)]
def panel(ax, base, sg, a0, a1, b0, b1, mat, off, deep=.026, holes=(), back=None, step=.21, r=.004):
    """one steel plate, with rolled edges and rectangular openings"""
    P = place(ax, base, sg); e = .035; H = [((h[0] - e, h[1] + e, h[2] - e, h[3] + e), rect(*h)) for h in holes]; A = lines(a0, a1, step, [v for h, _ in H for v in h[:2]]); B = lines(b0, b1, step, [v for h, _ in H for v in h[2:]])
    holed(lambda a, b: P(a, b, off), A, B, H, out_(ax, sg), mat, r=r, deep=deep, back=back)
def rim(ax, base, sg, a0, a1, b0, b1, inner=False):
    """the concrete that shows at an edge: a rough band between the two steels"""
    P = place(ax, base, sg); c = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; L = []
    for i in range(4):
        p, q = c[i], c[(i + 1) % 4]; n = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / .11)); L += [(lerp(p[0], q[0], k / n), lerp(p[1], q[1], k / n)) for k in range(n)]
    d = 1 if inner else -1; ca, cb = (a0 + a1) / 2, (b0 + b1) / 2; pts = []
    for i, (a, b) in enumerate(L): j = .010 * _h(a * 9, b * 7, base); pts.append(P(a + d * j * (1 if a > ca else -1) * (abs(a - a0) < 1e-6 or abs(a - a1) < 1e-6), b + d * j * (1 if b > cb else -1) * (abs(b - b0) < 1e-6 or abs(b - b1) < 1e-6), 0))
    mid = v3(P(ca, cb, 0)); s = 1 if inner else -1
    def away(i, p):
        a, b = L[i]; v = v3(P(ca + ((a > ca) * 2 - 1) * (abs(a - a0) < 1e-6 or abs(a - a1) < 1e-6), cb + ((b > cb) * 2 - 1) * (abs(b - b0) < 1e-6 or abs(b - b1) < 1e-6), 0)) - mid; return unit(v) * s
    sweep(pts, [(0, -.045), (.028, -.045), (.028, .045), (0, .045)], M('matte', crete), out=away, closed=True, sharp=25)
def slab(ax, base, sg, a0, a1, b0, b1, holes=(), paint=None, off=.065, step=.21):
    """steel, a hand of concrete, steel"""
    g_ = .012; panel(ax, base, sg, a0, a1, b0, b1, paint or M('paint', grime), off, holes=holes, step=step); panel(ax, base, -sg, a0 + .006, a1 - .006, b0 + .006, b1 - .006, RAW, .062, deep=.018, holes=holes, step=step * 1.5); rim(ax, base, sg, a0 + g_, a1 - g_, b0 + g_, b1 - g_); [rim(ax, base, sg, h[0] - .008, h[1] + .008, h[2] - .008, h[3] + .008, True) for h in holes]
def weld(a, b, rad=.011, step=.042, mat=None):
    """a bead laid by somebody in a hurry"""
    a, b = v3(a), v3(b); n = max(2, round(float(np.linalg.norm(b - a)) / step)); pts = [a + (b - a) * i / n + (v3([_h(i, 1, a[1]), _h(i, 2, a[2]), _h(i, 3, a[0])]) - .5) * .008 for i in range(n + 1)]; tube(pts, rad, mat or WELD, seg=5, res=1, smooth_=False, radii=[.75 + .5 * _h(i, 5, a[0] + a[2]) for i in range(n + 1)])
def around(ax, base, sg, a0, a1, b0, b1, off, **k): P = place(ax, base, sg); c = [P(a0, b0, off), P(a1, b0, off), P(a1, b1, off), P(a0, b1, off)]; [weld(c[i], c[(i + 1) % 4], **k) for i in range(4)]
def nut(p, ax, rad=.021):
    """a bolt head on a washer"""
    cyl(rad * 1.45, .007, p, IRN, ax, seg=10, r=0); cyl(rad, .030, p, STL, ax, seg=6, r=.003)
def angle(a, b, out, mat, w=.055, t=.009): sweep([a, b], [(-t, -t), (w, -t), (w, 0), (0, 0), (0, w), (-t, w)], mat, out=out, sharp=30)
def beam(pts, w, h, mat, out=(0, 1, 0), r=.018): sweep(pts, round_rect(h, w, r, 2), mat, out=out)


RAW = WELD = IRN = STL = DRK = None
SLITS = [('0', -.98, .1, -.32), ('1', .1, 1.36, .74), ('2', -2.12, -.98, -1.34)]


@car
def foreman():
    """a bulldozer walled in with slabs of steel and concrete, in a shed, by people who had one winter. Every slab is a part of its own ('piece:...'): the wave takes them off one by one (mods/escape.js)"""
    global RAW, WELD, IRN, STL, DRK
    s = Form('foreman'); c = s.c; fl = s.floor; RAW = M('part', rusty('#6d675e', '#5b3a28', 3.2)); WELD = M('part', rusty('#6f655b', '#4a3326', 14)); IRN = M('part', '#3d3732'); STL = M('metal', '#8f887c'); DRK = M('part', '#282523'); YEL = M('part', rusty('#c9982a', '#6e4322', 4)); YE2 = M('part', '#c9982a'); BLK = M('part', '#1d1916'); RUB = M('rubber', '#24211f'); HOSE = M('rubber', '#1b1918'); BRT = M('metal', '#b9b4aa')

    # ---- what is under it all
    with at('piece:belly'):
        underside(s, tank=False)
        skin(lambda u, v: [(1 - 2 * u) * .69, fl - .045, lerp(-2.13, 1.34, v)], 4, 9, (0, 1, 0), RAW); skin(lambda u, v: [(1 - 2 * u) * .69, fl - .075, lerp(-2.13, 1.34, v)], 2, 4, (0, -1, 0), DRK)
        for i in range(17):                                            # tread plate: short ribs, alternately
            for j in range(5): box((.10, .006, .016), ((j - 2) * .25 + (i % 2) * .06 - .03, fl - .042, -2.02 + i * .20), M('part', '#7d756a'), rot=(0, 45 if (i + j) % 2 else -45, 0), r=0)
        with half():
            sheet(lambda u, v: [.70 + .012 * bead_(v), lerp(fl - .06, 1.02, v), lerp(-2.13, 1.34, u)], 10, [0, .2, .3, .4, .6, .7, .8, 1], (-1, 0, 0), RAW, deep=.02)
            for z in span(-1.95, 1.15, 7): angle((.692, fl - .03, z), (.692, 1.01, z), (-1, 0, 0), IRN, w=.04)
            tube([(.66, .70, -2.05), (.66, .70, -.6), (.655, .74, .2), (.64, .86, 1.0), (.56, .95, 1.30)], .014, HOSE, seg=7, res=3); [box((.03, .045, .03), (.675, .70, z), IRN, r=.004) for z in (-1.7, -1.1, -.5)]
        sheet(lambda u, v: [(1 - 2 * u) * .69, lerp(fl - .06, 1.38, v), 1.35], 5, 4, (0, 0, -1), RAW, deep=.025, back=M('part', '#4a413a'))
        for x in (-.45, 0, .45): box((.05, .70, .02), (x, 1.0, 1.328), IRN, r=.004)

    # ---- the sides: three slabs each, a slit at every seat, a small port under it
    for i, z0, z1, m in SLITS:
        with at(f'piece:side{i}L'):
            h = (m - .3, m + .3, 1.79, 1.99); slab(X, 1.10, 1, z0 + .004, z1 - .004, 1.005, 2.58, [h])
            f = 1.168                                                  # a frame of flat iron round the slit, a roof over it against the rain
            for y in (1.765, 2.015): box((.022, .034, .70), (f + .008, y, m), IRN, r=.005)
            for k in (1, -1): box((.022, .22, .034), (f + .008, 1.89, m + k * .325), IRN, r=.005)
            sheet(lambda u, v: [f + .004 + .075 * v, 2.052 - .030 * v, lerp(m - .36, m + .36, u)], [0, .5, 1], [0, 1], (0, 1, 0), RAW, r=.003, deep=.010, back=RAW); weld((f, 2.058, m - .34), (f, 2.058, m + .34), .008)
            for a, b in ((z0 + .13, 1.13), (z1 - .13, 1.13), (z0 + .13, 1.62), (z1 - .13, 1.62), (z0 + .13, 2.46), (z1 - .13, 2.46), (m, 2.46)): nut((f + .006, b, a), X)
            box((.014, 1.52, .07), (f + .004, 1.79, z0 + .038), M('paint', shade('#ffffff', .86)), r=.004); weld((f, 1.03, z0 + .080), (f, 2.55, z0 + .080)); [nut((f + .014, y, z0 + .038), X, .013) for y in span(1.10, 2.50, 7)]      # a strip over the joint
            lathe([(.001, .030), (.030, .030), (.034, .024), (.034, .012), (.058, .010), (.062, 0)], (f, 1.52, m), IRN, 'x', rot=(0, 0, -90), seg=16); box((.012, .085, .05), (f + .034, 1.525, m), RAW, r=.006, rot=(8, 0, 0)); nut((f + .034, 1.575, m + .012), X, .009)
            for z in (z0 + .06, z1 - .06): angle((1.030, 1.05, z), (1.030, 2.54, z), (-1, 0, 0), IRN, w=.05)      # inside: irons that hold it up, a rail for the hands
            tube([(1.035, 1.70, m - .26), (.985, 1.70, m - .26), (.985, 1.70, m + .26), (1.035, 1.70, m + .26)], .012, BLK, seg=7, res=2)
    with at('piece:side0L'):                                            # a second plate where the first was not enough
        f = 1.170; panel(X, f, 1, -.66, -.12, 1.10, 1.40, M('paint', lambda p, n: mix(grime(p, n), '#c08a5c', .30)), .022, deep=.024, step=.18); around(X, f, 1, -.665, -.115, 1.095, 1.405, .002); [nut((f + .026, y, z), X, .015) for y in (1.15, 1.35) for z in (-.60, -.18)]
    with at('piece:side1L'):                                            # steps
        for j in range(3): y = 1.10 + j * .20; tube([(1.165, y + .05, .26), (1.245, y, .26), (1.245, y, .50), (1.165, y + .05, .50)], .013, IRN, seg=7, res=2); box((.030, .012, .20), (1.246, y + .013, .38), STL, r=.003)
        cyl(.045, .026, (1.176, 2.28, 1.10), IRN, X, seg=14); tube([(1.18, 2.28, 1.10), (1.215, 2.28, 1.10), (1.215, 2.28, .55), (1.18, 2.28, .55)], .013, IRN, seg=7, res=2)
    with at('piece:side2L'):
        f = 1.170; box((.016, .30, .24), (f + .004, 1.30, -1.62), M('paint', shade('#ffffff', .8)), r=.006); [cyl(.010, .10, (f + .014, y, -1.742), IRN, Y, seg=8) for y in (1.21, 1.39)]; box((.020, .05, .016), (f + .018, 1.30, -1.53), STL, r=.004)
        lathe([(.052, .000), (.056, .016), (.045, .022), (.040, .012), (.040, 0)], (f, 1.34, -1.95), IRN, X, seg=18)

    # ---- the face: one long slit, and the visor over it
    with at('piece:face'):
        slab(Z, 1.42, 1, -1.16, 1.16, 1.385, 1.70, step=.24)
        with half(): slab(Z, 1.42, 1, 1.05, 1.16, 1.70, 2.06, step=.2); slab(Z, 1.42, 1, .955, 1.16, 1.03, 1.385, step=.2); angle((1.172, 1.03, 1.492), (1.172, 2.06, 1.492), (0, 0, -1), IRN, w=.06); box((.012, 1.03, .15), (1.168, 1.545, 1.420), M('paint', grime), r=.003); weld((1.173, 1.04, 1.350), (1.173, 2.05, 1.350)); [nut((1.09, y, 1.496), Z, .015) for y in (1.12, 1.30, 1.80, 1.98)]
        box((2.10, .030, .13), (0, 1.712, 1.44), IRN, r=.006); [nut((x, 1.54, 1.494), Z) for x in (-.95, -.48, 0, .48, .95)]; weld((-1.12, 1.392, 1.488), (1.12, 1.392, 1.488))
        rod((0, 1.70, 1.45), (0, 2.06, 1.45), .017, BLK, 10); [cyl(.030, .020, (0, y, 1.45), IRN, Y, seg=10) for y in (1.735, 2.045)]
        with half(): box((.05, .34, .012), (1.045, 1.88, 1.485), IRN, r=.003)
    with at('piece:visor'):
        slab(Z, 1.42, 1, -1.16, 1.16, 2.06, 2.58, step=.24)
        sheet(lambda u, v: [(1 - 2 * u) * 1.17, 2.165 - .075 * v, 1.485 + .30 * v], 8, [0, .5, 1], (0, 1, .2), M('paint', grime), r=.004, deep=.016, back=RAW); weld((-1.15, 2.172, 1.488), (1.15, 2.172, 1.488))
        with half():
            mesh([(1.172, 2.16, 1.485), (1.172, 2.09, 1.785), (1.172, 2.30, 1.485), (1.160, 2.16, 1.485), (1.160, 2.09, 1.785), (1.160, 2.30, 1.485)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], RAW, 30); mesh([(.012, 2.165, 1.485), (.012, 2.10, 1.76), (.012, 2.27, 1.485), (0, 2.165, 1.485), (0, 2.10, 1.76), (0, 2.27, 1.485)], [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], RAW, 30)
            angle((1.172, 2.06, 1.492), (1.172, 2.58, 1.492), (0, 0, -1), IRN, w=.06); box((.012, .52, .15), (1.168, 2.32, 1.420), M('paint', grime), r=.003); weld((1.173, 2.07, 1.350), (1.173, 2.57, 1.350)); [nut((x, 2.51, 1.494), Z) for x in (.34, .72, 1.07)]
        stripes(lambda a, v: (lerp(-1.10, 1.10, a), lerp(2.315, 2.450, v), 1.4875), 2.20, .135, 17, 1, 1)
    # ---- the back, with the door they welded shut behind them
    with at('piece:back'):
        slab(Z, -2.18, -1, -1.16, 1.16, .925, 2.58, [(-.58, .58, 1.79, 1.99)], step=.26)
        f = -2.246
        for y in (1.768, 2.012): box((1.26, .034, .022), (0, y, f - .008), IRN, r=.005)
        with half(): box((.034, .22, .022), (.612, 1.89, f - .008), IRN, r=.005); angle((1.172, .94, -2.252), (1.172, 2.57, -2.252), (-1, 0, 0), IRN, w=.06); box((.012, 1.64, .15), (1.168, 1.755, -2.180), M('paint', grime), r=.003); weld((1.173, .95, -2.110), (1.173, 2.56, -2.110)); [nut((1.02, y, f - .006), Z) for y in (1.12, 1.45, 2.14, 2.47)]
        sheet(lambda u, v: [(1 - 2 * u) * .66, 2.052 - .030 * v, f - .002 - .075 * v], [0, .5, 1], [0, 1], (0, 1, 0), RAW, r=.003, deep=.010, back=RAW)
        panel(Z, f, -1, -.44, .44, .99, 1.72, M('paint', lambda p, n: mix(grime(p, n), '#b98a62', .22)), .030, deep=.032, step=.2); around(Z, f, -1, -.455, .455, .975, 1.735, .002)
        for y in (1.12, 1.58): cyl(.024, .16, (-.468, y, f - .024), IRN, Y, seg=12); box((.20, .05, .012), (-.35, y, f - .036), IRN, r=.004); [nut((x, y, f - .042), Z, .011) for x in (-.40, -.30)]
        ring(.098, .012, (.20, 1.36, f - .095), STL, Z, seg=24, n=7); cyl(.018, .08, (.20, 1.36, f - .06), STL, Z, seg=10); ball(.024, (.20, 1.36, f - .098), IRN, seg=10); [rod((.20, 1.36, f - .096), (.20 + .095 * cos(a), 1.36 + .095 * sin(a), f - .095), .008, STL, 6) for a in (PI / 2, PI * 7 / 6, PI * 11 / 6)]
        for y in (1.20, 1.52): box((.30, .035, .020), (.30, y, f - .046), STL, r=.005); box((.045, .075, .040), (.475, y, f - .024), IRN, r=.006); box((.035, .065, .036), (.22, y, f - .042), IRN, r=.006)
        text_('FOREMAN', .155, (0, 2.27, f - .002), M('part', '#1c1916'), flip=True, deep=.0022)
        with half(): ring(.082, .010, (.8, 1.02, -2.285), IRN, Z, seg=18, n=6); [rod((.8 + a, .945, -2.29), (.8 + a, 1.095, -2.29), .005, IRN, 5) for a in (-.035, .035)]; [rod((.8 + .08 * cos(a), 1.02 + .08 * sin(a), -2.286), (.8 + .08 * cos(a), 1.02 + .08 * sin(a), -2.245), .007, IRN, 5) for a in (PI / 4, PI * 3 / 4, PI * 5 / 4, PI * 7 / 4)]
        sweep([(0, .94, -2.235), (0, .94, -2.33)], round_rect(.07, .10, .012, 2), IRN, out=(0, 1, 0)); cyl(.020, .16, (0, .95, -2.30), STL, seg=10)

    # ---- the roof: two slabs, the hatch, what was put on top
    def lifting(x, z): tube([(x - .06, 2.725, z), (x - .055, 2.795, z), (x + .055, 2.795, z), (x + .06, 2.725, z)], .012, IRN, seg=7, res=3)
    with at('piece:roofF'):
        slab(Y, 2.655, 1, -1.18, 1.18, -.375, 1.46, step=.26); weld((-1.16, 2.722, -.372), (1.16, 2.722, -.372)); [nut((x, 2.727, z), Y) for x in (-1.06, -.36, .36, 1.06) for z in (-.24, 1.34)]; lifting(.9, .5); lifting(-.98, .5)
        lathe([(.40, 0), (.40, .012), (.365, .020), (.350, .085), (.335, .092), (.325, .085)], (-.5, 2.720, .4), IRN, seg=28); [nut((-.5 + .382 * cos(a), 2.742, .4 + .382 * sin(a)), Y, .010) for a in span(0, TAU, 12)[:-1]]
        lathe([(.001, .050), (.12, .048), (.27, .034), (.335, .012), (.345, -.002), (.335, -.012)], (-.5, 2.822, .4), M('paint', grime), seg=28, smooth_=60)
        ring(.10, .012, (-.5, 2.925, .4), STL, Y, seg=20, n=7); rod((-.5, 2.86, .4), (-.5, 2.93, .4), .016, STL, 8); [rod((-.5, 2.922, .4), (-.5 + .098 * cos(a), 2.925, .4 + .098 * sin(a)), .008, STL, 5) for a in (0, TAU / 3, TAU * 2 / 3)]
        for k in (1, -1): box((.05, .07, .13), (-.5 + k * .10, 2.795, .015), IRN, r=.008)
        cyl(.016, .30, (-.5, 2.815, .0), STL, X, seg=9)
    with at('piece:roofB'):
        slab(Y, 2.655, 1, -1.18, 1.18, -2.25, -.385, step=.26); [nut((x, 2.727, z), Y) for x in (-1.06, -.36, .36, 1.06) for z in (-2.12, -.52)]; lifting(-.98, -1.4); box((2.34, .014, .10), (0, 2.728, -.38), M('paint', shade('#ffffff', .84)), r=.004); [nut((x, 2.737, z), Y, .012) for x in span(-1.08, 1.08, 6) for z in (-.41, -.35)]
        TIN = M('part', rusty('#b3ada0', '#7d6752', 3)); pad((.74, .30, .56), (.55, 2.885, -1.5), TIN, r=.10, n=2); box((.80, .03, .62), (.55, 2.742, -1.5), IRN, r=.006)      # the box that keeps six people from boiling
        lathe([(.20, 0), (.205, .012), (.19, .018), (.185, .004)], (.55, 3.033, -1.5), IRN, seg=24); lathe([(.186, .0), (.001, .0)], (.55, 3.036, -1.5), DRK, seg=20); [ring(q, .004, (.55, 3.050, -1.5), STL, Y, seg=20, n=4) for q in (.05, .10, .15)]; [rod((.55 - .19 * cos(a), 3.050, -1.5 - .19 * sin(a)), (.55 + .19 * cos(a), 3.050, -1.5 + .19 * sin(a)), .004, STL, 4) for a in (0, PI / 3, PI * 2 / 3)]
        for i in range(5): y = 2.80 + i * .042; sheet(lambda u, v: [lerp(.86, .24, u), y + .030 * (1 - v), -1.783 - .022 * v], 1, 1, (0, .5, -1), IRN, r=.002, deep=.004)
        tube([(.30, 2.80, -1.24), (.16, 2.77, -1.12), (-.04, 2.76, -.98), (-.10, 2.74, -.90)], .024, HOSE, seg=8, res=4); lathe([(.05, 0), (.05, .016), (.034, .028), (.026, .028)], (-.10, 2.72, -.89), IRN, seg=14)
        lathe([(.028, 0), (.028, .02), (.014, .05), (.008, .10)], (-1.0, 2.72, -2.02), BLK, seg=10); tube([(-1.0, 2.80, -2.02), (-1.0, 3.25, -2.05), (-1.0, 3.62, -2.14)], .0055, BLK, seg=5, res=3)
    with at('piece:eyes'):                                              # three cameras, each in its little bunker
        for x, z, a in ((.45, 1.2, 0), (-1.0, 1.1, 40), (1.0, -.1, 90)):
            R = math.radians(a); W = lambda p: (x + p[0] * cos(R) + p[2] * sin(R), p[1], z - p[0] * sin(R) + p[2] * cos(R)); bx = lambda size, p, m, r=.005, rx=0: box(size, W(p), m, rot=(rx, a, 0), r=r)
            bx((.20, .012, .28), (0, 2.734, 0), IRN); [bx((.016, .17, .26), (k * .092, 2.822, 0), RAW) for k in (1, -1)]; bx((.20, .17, .016), (0, 2.822, -.122), RAW); bx((.235, .016, .33), (0, 2.914, .015), IRN); bx((.17, .035, .014), (0, 2.755, .122), RAW)
            bx((.11, .10, .18), (0, 2.825, -.005), BLK, .012); lathe([(.036, 0), (.044, .020), (.040, .032), (.034, .026), (.001, .020)], W((0, 2.828, .085)), BLK, rot=(90, a, 0) if a == 0 else None, axis='z' if a == 0 else 'x' if a == 90 else 'z', seg=16) if a != 40 else ball(.040, W((0, 2.828, .088)), BLK, seg=12)
            ball(.030, W((0, 2.828, .108)), M('metal', '#5d8794'), (1, 1, 1), 12); [nut(W((k * .075, 2.924, zz)), Y, .008) for k in (1, -1) for zz in (-.10, .13)]
            tube([W((0, 2.80, -.12)), W((0, 2.76, -.20)), W((.02, 2.735, -.30))], .010, HOSE, seg=6, res=3)
    with at('piece:beacon'):
        lathe([(.115, 0), (.115, .018), (.095, .030), (.090, .050), (.001, .050)], (.1, 2.722, -.75), BLK, seg=22); lathe([(.078, .048), (.080, .10), (.074, .165), (.050, .200), (.001, .212)], (.1, 2.722, -.75), M('plastic', '#e8741c'), seg=22, smooth_=60)
        for k in range(4): a = k * PI / 2 + .4; tube([(.1 + .10 * cos(a), 2.745, -.75 + .10 * sin(a)), (.1 + .10 * cos(a), 2.90, -.75 + .10 * sin(a)), (.1 + .05 * cos(a), 2.955, -.75 + .05 * sin(a)), (.1, 2.965, -.75)], .006, IRN, seg=5, res=2)
        ring(.100, .006, (.1, 2.85, -.75), IRN, Y, seg=20, n=5)

    # ---- the engine is behind plates too
    with at('piece:noseL'):
        panel(X, .92, 1, 1.50, 2.61, .885, 1.385, M('paint', grime), .050, deep=.03, step=.19); panel(X, .92, -1, 1.52, 2.60, .90, 1.375, RAW, .030, deep=.02, step=.3); rim(X, .93, 1, 1.512, 2.598, .897, 1.373)
        [nut((.975, y, z), X) for y in (.97, 1.30) for z in (1.62, 2.48)]
        for i in range(5): z = 1.84 + i * .105; box((.004, .27, .050), (.971, 1.135, z), DRK, r=0); sheet(lambda u, v: [.972 + .030 * (1 - v) * min(1, 7 * u, 7 * (1 - u)), lerp(.995, 1.275, u), z + .035 - .062 * v], [0, .14, .5, .86, 1], [0, .5, 1], (1, 0, -.4), M('paint', grime), r=.002, deep=.003)
        weld((.972, .892, 1.53), (.972, .892, 2.58)); box((.05, .06, .20), (.935, .862, 1.72), IRN, r=.008); box((.05, .06, .20), (.935, .862, 2.40), IRN, r=.008)
    with at('piece:grille'):
        with half():
            panel(Z, 2.62, 1, .555, .96, .67, 1.385, M('paint', grime), .035, deep=.045, step=.18); [nut((.88, y, 2.657), Z, .017) for y in (.76, 1.28)]; box((.045, .68, .10), (.56, 1.03, 2.63), IRN, r=.008); weld((.590, .69, 2.660), (.590, 1.37, 2.660), .009)
        for i in range(6): sheet(lambda u, v: [(1 - 2 * u) * .545, .725 + i * .115 + .075 * v, 2.665 - .070 * v], [0, .25, .5, .75, 1], [0, 1], (0, 1, 1), M('part', rusty('#6a635a', '#5f3b28', 6)), r=.005, deep=.016, back=IRN)
        [box((.022, .66, .024), (x, 1.03, 2.605), IRN, r=.004) for x in (-.27, 0, .27)]; sweep([(-.95, 1.395, 2.615), (.95, 1.395, 2.615)], round_rect(.045, .085, .010, 2), RAW, out=(0, 1, 0)); box((1.10, .05, .09), (0, .675, 2.62), IRN, r=.008)

    # ---- the blade, its arms and rams
    with at('piece:blade'):
        zb = lambda y: 2.895 + .145 * (2 * (y - .14) / 1.14 - 1) ** 2
        def board(u, v): y = lerp(.235, 1.28, v); return [(1 - 2 * u) * 1.475, y, zb(y)]
        scr = lambda p, n: mix(mix('#6b6054', '#54362a', noise(p[0] * 4, p[1] * 7, 1)), '#a39b8e', smooth(.60, .22, p[1]) * .75); sheet(board, 18, 8, (0, 0, 1), M('part', scr), r=.004, deep=.03, back=M('part', rusty('#5e564d', '#4b3125', 3)))
        stripes(lambda a, v: (lambda y: (lerp(-1.47, 1.47, a), y, zb(y) + .0035))(lerp(.565, 1.262, v)), 2.94, .70, 11, 4, 5, worn=True)
        for i in range(6):                                              # the cutting edge: bolted lengths, ground bright
            x = (i - 2.5) * .492; box((.486, .175, .034), (x, .165, zb(.20) + .010), M('metal', shade('#9d968a', .92 + .12 * _h(i, 3))), rot=(-9, 0, 0), r=.006); [cyl(.020, .012, (x + k * .15, .195, zb(.20) + .030), IRN, rot=(81, 0, 0), seg=8, r=.002) for k in (1, -1)]
        sweep([(-1.48, 1.292, zb(1.28) - .012), (1.48, 1.292, zb(1.28) - .012)], round_rect(.055, .075, .012, 2), M('part', rusty('#5f574d', '#54362a', 5)), out=(0, 1, 0))
        for y in (.50, 1.05): beam([(-1.42, y, zb(y) - .075), (1.42, y, zb(y) - .075)], .10, .12, IRN)
        for i in range(11): x = (i - 5) * .27; sweep([(x, 1.30, zb(1.28) - .012), (x, 1.44, zb(1.28) + .004)], round_rect(.030, .018, .004, 1), IRN, out=(1, 0, 0))      # a fence that keeps rubble off the bonnet
        tube([(-1.38, 1.445, zb(1.28) + .004), (1.38, 1.445, zb(1.28) + .004)], .016, IRN, seg=8, res=1, smooth_=False)
        with half():
            plate([(-.14, .13), (.075, .13), (.125, .30), (.10, .70), (.135, 1.20), (.10, 1.33), (-.10, 1.33), (-.17, 1.05), (-.17, .40)], .040, (1.495, 0, 2.965), M('part', rusty('#6a6055', '#5a3827', 4)), rot=(0, -90, 0), r=.005); [nut((1.518, y, z), X, .017) for y in (.32, .74, 1.16) for z in (2.89, 3.02)]
            for x in (.45, 1.0): plate([(-.05, .30), (.06, .30), (.055, 1.22), (-.02, 1.22), (-.10, .75)], .030, (x, 0, 2.835), IRN, rot=(0, -90, 0), r=.004)
            beam([(1.36, .47, .22), (1.36, .465, 1.5), (1.36, .44, 2.80)], .115, .185, YEL); beam([(1.36, .47, 1.42), (1.36, .463, 1.62)], .135, .205, M('part', shade('#c9982a', .8)))      # push arm with a mended place
            lathe([(.001, .095), (.055, .095), (.060, .085), (.060, .060), (.135, .055), (.142, .045), (.142, -.045), (.135, -.055), (.001, -.055)], (1.345, .46, .22), IRN, X, seg=22); [nut((1.402, .46 + .10 * sin(a), .22 + .10 * cos(a)), X, .010) for a in span(0, TAU, 6)[:-1]]
            box((.17, .22, .07), (1.36, .45, 2.79), IRN, r=.012); cyl(.030, .22, (1.36, .45, 2.75), STL, X, seg=12)
            tube([(1.36, .57, 1.30), (1.36, .66, 1.36), (1.36, .92, 2.55), (1.36, .98, 2.72)], .030, YE2, seg=9, res=1, smooth_=False); box((.09, .10, .10), (1.36, .565, 1.29), IRN, r=.010)      # brace
            rod((.80, 1.10, 2.58), (.752, 1.035, 2.745), .062, YE2, 14); lathe([(.066, 0), (.070, .012), (.070, .034), (.036, .040)], (.752, 1.035, 2.735), IRN, 'z', seg=16); rod((.752, 1.035, 2.75), (.70, .95, 2.875), .034, BRT, 12); ball(.052, (.70, .945, 2.86), IRN, seg=12)
            tube([(.80, 1.165, 2.60), (.84, 1.25, 2.68), (.90, 1.24, 2.62), (.90, 1.16, 2.56)], .013, HOSE, seg=6, res=4)
            tube([(1.05 + .045 * cos(a), 1.10 + .06 * sin(a), 2.76) for a in span(0, TAU, 10)[:-1]], .012, IRN, seg=6, res=1, closed=True)

    # ---- the crawlers: frame, rollers, sprocket behind, idler in front. The chain itself is one link, drawn sixty times
    with at('piece:trackL'):
        x = 1.165; sweep([(x, .50, z) for z in (-1.36, -.7, 0, .7, 1.36)], [(a, b) for a, b in round_rect(.24, .115, .020, 2)], YEL, out=(0, 1, 0)); box((.02, .14, 1.5), (x + .062, .50, .0), M('part', rusty('#b98a26', '#6b4122', 6)), r=.005); [nut((x + .075, y, z), X, .014) for y in (.455, .545) for z in span(-.68, .68, 4)]
        for i in range(6):
            z = -1.2 + i * .48; lathe([(.001, .058), (.030, .058), (.034, .046), (.062, .044), (.070, .034), (.128, .032), (.134, .024), (.134, -.004), (.118, -.010), (.118, -.040), (.001, -.040)], (x + .035, .168, z), IRN, X, seg=20); cyl(.020, .020, (x + .096, .168, z), STL, X, seg=8); plate([(-.055, .12), (.055, .12), (.075, .40), (-.075, .40)], .016, (x + .072, 0, z), M('part', '#8f6b22'), rot=(0, 90, 0), r=.003)
        for z in (-.7, .7): lathe([(.001, .05), (.035, .048), (.075, .040), (.078, .0), (.060, -.010), (.060, -.040)], (x + .03, .825, z), IRN, X, seg=16); box((.05, .24, .07), (x - .01, .70, z), YE2, r=.008)
        for z, tooth in ((1.75, 0), (-1.75, 1)):
            if tooth:                                                  # the sprocket: teeth that reach between the links, holes against mud
                n = 17; pts = []
                for i in range(n): a = TAU * i / n; pts += [(R_ * cos(a + d * TAU / n), R_ * sin(a + d * TAU / n)) for d, R_ in ((-.30, .385), (-.13, .435), (.13, .435), (.30, .385))]
                plate(pts, .050, (x, .475, z), M('part', rusty('#5e564d', '#54362a', 5)), rot=(0, 90, 0), r=.004, holes=[[(.27 * cos(a) + .055 * cos(b), .27 * sin(a) + .055 * sin(b)) for b in span(0, TAU, 9)[:-1]] for a in span(0, TAU, 6)[:-1]])
            else: lathe([(.001, .030), (.20, .030), (.30, .018), (.350, .034), (.405, .034), (.412, .024), (.412, -.024), (.405, -.034), (.350, -.034), (.001, -.030)], (x, .475, z), M('part', rusty('#5e564d', '#54362a', 5)), X, seg=36)
            lathe([(.001, .085), (.070, .085), (.082, .074), (.090, .050), (.165, .040), (.172, .020), (.172, 0)], (x + .012, .475, z), YEL, X, seg=24); [nut((x + .060, .475 + .130 * sin(a), z + .130 * cos(a)), X, .012) for a in span(0, TAU, 8)[:-1]]
        beam([(x, .50, 1.32), (x + .055, .49, 1.52), (x + .070, .475, 1.76)], .030, .13, YE2); beam([(x, .50, -1.32), (x + .055, .49, -1.52), (x + .070, .475, -1.76)], .030, .13, YE2); rod((x - .02, .50, 1.30), (x - .02, .49, 1.50), .036, BRT, 12)
        sheet(lambda u, v: [lerp(.685, 1.262, u), 1.036 - .10 * smooth(1.55, 1.80, abs(lerp(-1.84, 1.76, v))) , lerp(-1.84, 1.76, v)], [0, .33, .66, 1], [0, .04, .08, .14, .3, .5, .7, .86, .92, .96, 1], (0, 1, 0), RAW, r=.004, deep=.030, back=IRN)      # the mudguard
        for z in span(-1.45, 1.40, 7): sweep([(1.18, .905, z), (1.18, 1.02, z)], round_rect(.10, .014, .003, 1), IRN, out=(1, 0, 0))
    with at('link', 'link'):                                            # laid round the middle of its own plate: up = outwards. All of one kind of surface
        L = M('part', rusty('#6b645b', '#54382a', 9)); G_ = M('part', '#8e877c'); K_ = M('part', '#3a3531')
        mesh([(sx * .27, y, z) for sx in (1, -1) for z, y in ((-.078, -.012), (-.078, .010), (-.055, .017), (.030, .017), (.040, .062), (.056, .062), (.062, .017), (.078, .010), (.078, -.012))], [tuple(range(9)), tuple(range(17, 8, -1))] + [(i, 9 + i, 9 + (i + 1) % 9, (i + 1) % 9) for i in range(9)], L, 25)
        box((.50, .003, .012), (0, .0625, .048), G_, r=0)
        for k in (1, -1): mesh([(k * (.195 + d), y, z) for d in (-.016, .016) for z, y in ((-.082, -.012), (-.082, -.050), (-.050, -.066), (.045, -.066), (.082, -.050), (.082, -.012))], [(0, 1, 2, 3, 4, 5), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], K_, 30); [cyl(.011, .008, (k * q, .020, -.018), G_, Y, seg=6, r=0) for q in (.13, .235)]

    # ---- the desk: what they see by. The wheel, the dials, the stick and the pedals come from the game
    with at('piece:desk'):
        sheet(lambda u, v: [(1 - 2 * u) * 1.0, 1.398, lerp(1.345, 1.115, v)], [0, .25, .5, .75, 1], 2, (0, 1, 0), RAW, r=.006, deep=.05, back=IRN); [mesh([(x, 1.35, 1.34), (x, 1.35, 1.14), (x, 1.13, 1.34), (x + .012, 1.35, 1.34), (x + .012, 1.35, 1.14), (x + .012, 1.13, 1.34)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], IRN, 30) for x in (-.95, -.35, .20, .95)]
        for i, (x, a) in enumerate(((-.16, 17), (-.56, 0), (-.92, -14))):                 # three old picture tubes, one to a camera
            R = math.radians(a); W = lambda p: (x + p[0] * cos(R) + p[2] * sin(R), 1.545 + p[1], 1.235 - p[0] * sin(R) + p[2] * cos(R)); CASE = M('plastic', ('#2d2b29', '#4a443a', '#2f3230')[i])
            panel_ = [(-.170, .125), (.170, .125), (.170, -.125), (-.170, -.125)]; box((.345, .255, .085), W((0, 0, -.035)), CASE, rot=(0, a, 0), r=.012, seg=2); pad((.27, .19, .16), W((0, .0, .06)), CASE, rot=(0, a, 0), r=.25, n=2); box((.22, .02, .16), W((0, -.137, 0)), IRN, rot=(0, a, 0), r=.004)
            box((.285, .205, .006), W((-.018, .010, -.0785)), BLK, rot=(0, a, 0), r=.002)
            scr_ = lambda u, v: W((-.018 + (u - .5) * .262, .010 + (v - .5) * .184, -.084 - .010 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2))); far = [.52, .47, .55][i]
            skin(scr_, [j / 10 for j in range(11)], [0, .15, .3, .42, .50, .56, .62, .8, 1], (-sin(R), 0, -1), M('glow', (lambda W=W, far=far, x=x, R=R: lambda p, n: (lambda v, q: mix('#1c3a2c', '#8fc7a0', clamp((.75 if v > far + .06 * sin(q * 14 + i) else .32) + .10 * _h(round(v * 14)))))((p[1] - 1.555) / .184 + .5, (p[0] - x) / .262 + .5))()))
            [cyl(.008, .012, W((.150, y, -.082)), M('plastic', '#cfc4a8'), Z, seg=10) for y in (.07, .03)]; tube([W((0, -.02, .14)), W((0, -.06, .19)), (x, 1.44, 1.34)], .010, HOSE, seg=6, res=3)
        lathe([(.001, 0), (.030, 0), (.034, .010), (.034, .10), (.028, .112), (.001, .112)], (.88, 1.40, 1.20), M('metal', '#7d8a86'), seg=16)       # somebody's flask
        for x in (.18, ): lathe([(.055, .0), (.055, .012), (.018, .020), (.012, .10)], (x, 1.40, 1.24), BLK, seg=14); ring(.062, .005, (x, 1.545, 1.21), STL, 'z', seg=18, n=5); [box((.050, .003, .022), (x + .028 * cos(a), 1.545 + .028 * sin(a), 1.212), M('plastic', '#c9b88a'), rot=(24, 0, math.degrees(a)), r=0) for a in (.5, .5 + TAU / 3, .5 + TAU * 2 / 3)]; cyl(.014, .05, (x, 1.545, 1.232), BLK, 'z', seg=10)      # and a fan

    # ---- what stays when all is gone: two rails, cross pieces, pans to bolt the seats to
    with at('keep'):
        with half():
            sweep([(.5, .735, z) for z in (-1.77, .93)], [(-.035, -.035), (.035, -.035), (.035, -.026), (-.026, -.026), (-.026, .026), (.035, .026), (.035, .035), (-.035, .035)], IRN, out=(1, 0, 0), sharp=30)
            for z in (.56, -.46, -1.48): sheet(lambda u, v: [.5 + (.5 - u) * .42, .795, z + (v - .5) * .42], 2, 2, (0, 1, 0), RAW, r=.006, deep=.022, back=IRN); [nut((.5 + a, .80, z + b), Y, .011) for a in (-.17, .17) for b in (-.17, .17)]
        for z in (.56, -.46, -1.48): box((1.30, .055, .08), (0, .755, z), IRN, r=.008)
        rod((.5, .75, .9), (.5, 1.39, 1.06), .024, IRN, 12); lathe([(.060, 0), (.060, .014), (.034, .050), (.026, .070)], (.5, .765, .904), IRN, rot=(14, 0, 0), seg=16)

    # ---- parts
    w, h, d = s.S['hood']['size']; hx, hy, hz = s.S['hood']['at']
    with at('hood'):
        F_ = lambda q, z: [q * (w / 2 - .004), hy + .022 + .010 * (1 - q * q), z]; za, zb_ = hz - d / 2 + .006, hz + d / 2 - .006
        Hs = [((k * .42 - .285, k * .42 + .285, hz + .40 - i * .16 - .038, hz + .40 - i * .16 + .038), rect(k * .42 - .25, k * .42 + .25, hz + .40 - i * .16 - .018, hz + .40 - i * .16 + .018, .015)) for k in (1, -1) for i in range(5)]
        holed(lambda x, z: F_(x / (w / 2 - .004), z), lines(-w / 2 + .004, w / 2 - .004, .22, [v for q, _ in Hs for v in q[:2]]), lines(za, zb_, .2, [v for q, _ in Hs for v in q[2:]]), Hs, (0, 1, 0), M('paint', lambda p, n: mix('#ffffff', '#a98a6c', .5 * noise(p[0] * 4, p[2] * 4, 2)), 'hood'), r=.004, deep=.026, back=M('part', rusty('#7d766b', '#5b3f2e', 4)))
        for z in (za + .06, hz - .36, zb_ - .06): sweep([(k * (w / 2 - .05), hy - .015, z) for k in (-1, 1)], [(-.02, -.025), (.02, -.025), (.02, .025), (-.02, .025)], IRN, out=(0, 1, 0))
        with half(): tube([(.62, hy + .030, zb_ - .10), (.62, hy + .085, zb_ - .10), (.40, hy + .088, zb_ - .10), (.40, hy + .034, zb_ - .10)], .011, IRN, seg=7, res=2); [nut((w / 2 - .06, hy + .028, z), Y, .017) for z in (za + .08, hz, zb_ - .06)]; cyl(.017, .22, (.55, hy + .020, za + .002), IRN, X, seg=10); box((.16, .012, .10), (.55, hy + .036, za + .055), IRN, r=.004)
    headlamp(s, 'lampL', .098, rim=BLK, bars=True); x, y, z = s.S['lampL']['at']
    with at('lampL'): box((.030, .13, .030), (x, y - .115, z - .03), IRN, r=.005); box((.10, .012, .08), (x, y - .168, z - .03), IRN, r=.003); tube([(x, y - .02, z - .10), (x - .01, y - .10, z - .12), (x - .03, y - .16, z - .10)], .008, HOSE, seg=6, res=3); sweep([(x + .108 * cos(a), y + .108 * sin(a), z + .03) for a in span(.12 * PI, .88 * PI, 9)], [(0, -.045), (.006, -.045), (.006, .05), (0, .05)], IRN, out=lambda i, p: (p[0] - x, p[1] - y, 0))
    # the seat: a machinery seat on a box of springs, yellow vinyl, a lap belt
    w, h, d = s.S['seatL']['size']; x0, y0, z0 = s.S['seatL']['at']; B = y0 - h / 2; V = M('plastic', '#c79a2c'); V2 = M('plastic', '#9c7620'); cu_ = B + .33
    with at('seatL'):
        box((w * .74, .018, d * .72), (x0, B + .010, z0), IRN, r=.004); box((w * .74, .016, d * .72), (x0, cu_ - .075, z0), IRN, r=.004)
        for k in (1, -1):
            for q in (1, -1): rod((x0 + k * w * .31, B + .02, z0 + q * d * .28), (x0 + k * w * .31, cu_ - .08, z0 - q * d * .28), .011, STL, 7)
            tube([(x0 + k * .09 + .034 * cos(t * TAU * 5), B + .025 + t * (cu_ - B - .11), z0 + .034 * sin(t * TAU * 5)) for t in span(0, 1, 34)], .0055, STL, seg=5, res=1)
        def pan(u, v): a = 2 * u - 1; return [x0 + a * w * .47, cu_ - .045 + .050 * abs(a) ** 3 + .10 * (1 - smooth(0, .22, v)) ** 1.6 - .02 * smooth(.85, 1, v), z0 - d * .42 + v * d * .90]
        sheet(pan, [0, .06, .2, .35, .5, .65, .8, .94, 1], [0, .06, .14, .22, .5, .8, .93, 1], (0, 1, 0), BLK, r=.006, deep=.014, back=IRN)
        pad((w * .82, .085, d * .72), (x0, cu_ + .005, z0 + .045), V, r=.45, n=5, puff=.010); [pad((.012, .090, d * .70), (x0 + q * w * .20, cu_ + .006, z0 + .045), V2, r=.4, n=2, puff=.008) for q in (-1, 0, 1)]
        t = h * .5; pad((w * .80, t, .085), (x0, cu_ + .10 + t / 2, z0 - d * .37), V, rot=(-9, 0, 0), r=.42, n=5, puff=.010, bend=lambda p: (p.x, p.y, p.z + .9 * p.x * p.x)); sheet(lambda u, v: (lambda a, b: [x0 + a * w * .43, cu_ + .06 + b * (t + .06), z0 - d * .42 - .012 - .16 * b * t + .9 * (a * w * .43) ** 2])(2 * u - 1, v), [0, .08, .3, .5, .7, .92, 1], [0, .1, .5, .9, 1], (0, 0, -1), BLK, r=.006, deep=.014, back=IRN)
        [pad((.012, t * .96, .088), (x0 + q * w * .20, cu_ + .10 + t / 2, z0 - d * .37 + .004 + .9 * (q * w * .20) ** 2), V2, rot=(-9, 0, 0), r=.4, n=2, puff=.007) for q in (-1, 0, 1)]
        for k in (1, -1): sweep([(x0 + k * w * .42, cu_ - .02, z0 - d * .30), (x0 + k * w * .36, cu_ + .055, z0 - d * .12), (x0 + k * w * .16, cu_ + .070, z0 + d * .02), (x0 + k * .02, cu_ + .068, z0 + d * .05)], round_rect(.004, .045, .0015, 1), M('plastic', '#2b2a2c'), out=(0, 1, 0))
        box((.055, .016, .050), (x0, cu_ + .072, z0 + d * .05), BRT, r=.004)


def bead_(v): return -(1 if .2 < v < .4 or .6 < v < .8 else 0)
def stripes(P, w, h, n, nu, nv, worn=False):
    """slanting stripes, yellow and black. P(a, v) -> point, a 0..1 across, v 0..1 upwards"""
    yel, blk = '#c79a2a', '#1b1715'
    for i in range(n):
        c0 = yel if i % 2 else blk; col = (lambda p, n_, c0=c0: mix(c0, '#7d7164', .85 * smooth(.60, .85, noise(p[0] * 5, p[1] * 9, 3) + .35 * smooth(.95, .55, p[1])))) if worn else (lambda p, n_, c0=c0: mix(c0, '#6b5a48', .45 * noise(p[0] * 9, p[1] * 9, 7)))
        k = h / w; sheet(lambda u, v, i=i: P(lerp(clamp(i / n * (1 + k) - k * (1 - v)), clamp((i + 1) / n * (1 + k) - k * (1 - v)), u), v), nu, nv, (0, 0, 1), M('part', col), hem=False)


if __name__ == '__main__': run()
