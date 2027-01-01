"""The machine in the yard of the grinder (src/art/crusher.js): a shredder of about 1955. Origin on the ground in the middle of the trough, +z is where the ramp comes up; the right side is +x

What one bumps into stands in src/mods/scrap.js: walls at x +-1.75 .. 1.95, 2.6 high, z +-3.45; the front 1.44 high at z 3.25 .. 3.39, the back 2.8 high; slopes inside; the drive behind it up to y 1.4 and z -4.2; the slide on the right at z -.9
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
YEL, GREEN, RED, DARK, INK, IRON, WORN, OILY = '#c48b2c', '#6b7d6e', '#8a3826', '#55514a', '#1d1b18', '#77746b', '#aaa69a', '#2b2722'


# ------------------------------------------------------------------ cheap shapes (as in site_depotmach.py)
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
def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTFK', tf=None):
    """a box with only some of its faces. F +z, K -z, T up, B down, L -x, R +x. tf: f(point) -> point, to turn it"""
    t = tf or (lambda p: p); P = lambda *q: [t(v3(p)) for p in q]; m = t(v3([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]))
    f = {'F': P((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 'K': P((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), 'T': P((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), 'B': P((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), 'L': P((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), 'R': P((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0))}
    return patch([(f[s], sum(f[s]) / 4 - m) for s in sides], mat, 20)
def spin(axis, deg, at_=(0, 0, 0)):
    a = math.radians(deg); c, s = cos(a), sin(a); o = v3(at_); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    def f(p): q = v3(p) - o; r = q.copy(); r[i] = q[i] * c - q[j] * s; r[j] = q[i] * s + q[j] * c; return r + o
    return f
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
def bow(P, n=3):
    P = [v3(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; r = [P[0]]
    for i in range(1, len(Q) - 2):
        for k in range(1, n + 1): s = k / n; a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return r
def stud(p, n, rad, mat, k=4, high=.5):
    """the head of a rivet or a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    K._raw([t] + c, [n] + [unit(n + (q - p) / rad * .9) for q in c], [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)
def turned(pts, at_, mat, axis='y', seg=12, sharp=35):
    """[(radius, height), ...] turned about an axis, only what is drawn, seen from outside when the points go upwards"""
    i, j, k = {'y': (2, 0, 1), 'x': (1, 2, 0), 'z': (0, 1, 2)}[axis]; o = v3(at_); l = []
    def p(r, h, a): q = np.zeros(3); q[i] = r * cos(a); q[j] = r * sin(a); q[k] = h; return q + o
    for s in range(seg):
        a, b = s / seg * TAU, (s + 1) / seg * TAU
        for (r0, h0), (r1, h1) in zip(pts, pts[1:]):
            f = [p(r0, h0, a), p(r0, h0, b), p(r1, h1, b), p(r1, h1, a)]
            if r0 < 1e-6: f = f[1:]
            elif r1 < 1e-6: f = f[:3]
            n = np.zeros(3); m = (a + b) / 2; n[i] = cos(m) * (h1 - h0); n[j] = sin(m) * (h1 - h0); n[k] = r0 - r1; l.append((f, n))
    patch(l, mat, sharp)
def stripes(x0, x1, y0, y1, f, n, mats, w=.26, lean=1.):
    """a flat field painted in slanting bands. f(x, y): where that is, n: where it looks. mats(k): what band k is made of"""
    A = {}; k0 = math.floor((x0 - lean * y1) / w) - 1; k1 = math.ceil((x1 - lean * y0) / w) + 1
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
        if len(q) > 2: m = mats(k); A.setdefault(m, []).append(([f(x, y) for x, y in q], n))
    for m, l in A.items(): patch(l, m, 20)
def dirty(c, foot=.55, k=.45):
    """paint with dirt and oil climbing up from the ground. The same function for the same numbers, or every piece would be a material of its own"""
    key = (c, foot, k)
    if key not in DIRT:
        r0 = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        def f(p, n): s = 1 - k * max(0., 1 - float(p[1]) / foot) ** 1.2; return '#' + ''.join(f'{int(v * (1 - (1 - s) * (1, 1.08, 1.2)[i])):02x}' for i, v in enumerate(r0))
        DIRT[key] = f
    return DIRT[key]
DIRT = {}


W, D = 1.75, 3.3
@part
def body():
    rnd = random.Random(4); y, yd, dk, ir, br, ink = M('steel', dirty(YEL)), M('steel', dirty('#a8762a')), M('steel', dirty(DARK, .5, .3)), M('steel', IRON), M('bare', WORN), M('steel', INK); scr = M('bare', '#c2beb2')
    gn, gd = M('steel', dirty('#6b7d6e', .6, .45)), M('steel', dirty('#5f7062', .6, .45))
    worn = lambda a, b, every: lambda k: br if (k * 7919 + every) % 5 == 0 else (a if k % 2 else b)
    ZR = [-3.3 + 1.1 * i for i in range(7)]; OUT = (-1.46, -.34, .70, 1.54)                 # ribs; the hole where the cubes come out (z0, z1, y0, y1)
    for s in (-1, 1):
        X = lambda x: s * x; cr = lambda x0, x1, *q, **k: crate(*sorted((s * x0, s * x1)), *q, **k); o_ = 'R' if s > 0 else 'L'; i_ = 'L' if s > 0 else 'R'
        # the plates outside, one between two ribs, with a seam at half height
        for i in range(6):
            a, b = ZR[i] + (0 if i else -.15), ZR[i + 1] + (0 if i < 5 else .15); m = (y, yd)[(i * 5 + (s > 0)) % 3 == 0]
            if s > 0 and i in (1, 2): continue
            patch([([(X(1.9), 1.30, a), (X(1.9), 1.30, b), (X(1.9), 2.5, b), (X(1.9), 2.5, a)], (s, 0, 0))], m); patch([([(X(1.9), .14, a), (X(1.9), .14, b), (X(1.9), 1.30, b), (X(1.9), 1.30, a)], (s, 0, 0))], (gn, gd)[(i * 3 + (s > 0)) % 2])
        if s > 0:                                                       # round the hole
            z0, z1, y0, y1 = OUT; a, b = ZR[1], ZR[3]; q = lambda a, b, c, d: ([(1.9, c, a), (1.9, c, b), (1.9, d, b), (1.9, d, a)], (1, 0, 0)); patch([q(a, z0, 1.3, 2.5), q(z1, b, 1.3, 2.5), q(z0, z1, y1, 2.5)], y); patch([q(a, z0, .14, 1.3), q(z1, b, .14, 1.3), q(z0, z1, .14, y0)], gn)
            patch([([(1.9, y0, z0), (1.9, y1, z0), (1.77, y1, z0), (1.77, y0, z0)], (0, 0, 1)), ([(1.9, y0, z1), (1.9, y1, z1), (1.77, y1, z1), (1.77, y0, z1)], (0, 0, -1)), ([(1.9, y1, z0), (1.9, y1, z1), (1.77, y1, z1), (1.77, y1, z0)], (0, -1, 0)), ([(1.77, y0, z0), (1.77, y0, z1), (1.77, y1, z1), (1.77, y1, z0)], (1, 0, 0))], M('plain', '#0c0b0a'))
        for z in (-3.45, 3.45): crate(*sorted((X(1.76), X(1.9))), .1, 2.5, *sorted((z, z - math.copysign(.02, z))), y, 'F' if z > 0 else 'K')
        # ribs: a web with a flange on it, a foot that gets wider, rivets left and right
        for i, z in enumerate(ZR):
            hole = s > 0 and i == 2; y0 = 1.72 if hole else .14; cr(1.9, 1.995, y0, 2.48, z - .016, z + .016, dk, sides='FK' + ('B' if hole else '')); cr(1.995, 2.02, y0, 2.48, z - .065, z + .065, dk, sides=o_ + i_ + 'FK' + ('B' if hole else ''))
            if not hole: patch([([(X(1.9), .14, z + e * .016), (X(2.02), .14, z + e * .15), (X(2.02), .42, z + e * .066), (X(1.9), .42, z + e * .016)], (0, .3, e)) for e in (-1, 1)] + [([(X(2.021), .14, z + e * .15), (X(2.021), .14, z + e * .06), (X(2.021), .42, z + e * .065)], (s, 0, 0)) for e in (-1, 1)], dk)
            for v in ((1.9, 2.25) if hole else (.5, .82, 1.12, 1.52, 1.86, 2.2)):
                for e in (-1, 1):
                    if not (s > 0 and OUT[0] - .2 < z + e * .1 < OUT[1] + .2 and OUT[2] - .2 < v < OUT[3] + .2): stud((X(1.9), v, z + e * .1), (s, 0, 0), .024, ir, 5)
        for i in range(6):                                              # an angle lies between the ribs, over the seam
            if s > 0 and i in (1, 2): continue
            a, b = ZR[i] + .068, ZR[i + 1] - .068; cr(1.9, 1.96, 1.30, 1.34, a, b, dk, sides=o_ + 'TB')
        cr(1.80, 2.06, .02, .14, -3.46, 3.46, dk, sides=o_ + 'TFK')                               # the skid it stands on
        # the rail on top: paint in stripes, worn to the metal where things have come over it
        cr(1.72, 1.985, 2.48, 2.62, -3.5, 3.5, ir, sides='FKB'); stripes(-3.5, 3.5, 2.48, 2.62, lambda z, v: (X(1.985), v, z), (s, 0, 0), worn(y, ink, 2), .29); patch([([(X(1.985), 2.62, a), (X(1.985), 2.62, b), (X(1.72), 2.62, b), (X(1.72), 2.62, a)], (0, 1, 0)) for a, b in zip(span(-3.5, 3.5, 5), span(-3.5, 3.5, 5)[1:])], br); patch([([(X(1.72), 2.48, -3.5), (X(1.72), 2.48, 3.5), (X(1.72), 2.62, 3.5), (X(1.72), 2.62, -3.5)], (-s, 0, 0))], br)
        for z in ZR: stud((X(1.855), 2.62, z + .05), (0, 1, 0), .028, ir, 5)
        # inside: paint above, a ragged edge, then plates of bare steel, scraped bright, on bolts
        zs = span(-3.25, 3.45, 13); h = [2.02 + .22 * rnd.random() - (.20 if 3 < i < 10 else 0) for i in range(14)]
        patch([([(X(1.76), h[i], zs[i]), (X(1.76), h[i + 1], zs[i + 1]), (X(1.76), 2.48, zs[i + 1]), (X(1.76), 2.48, zs[i])], (-s, 0, 0)) for i in range(13)], M('steel', '#a9792c')); patch([([(X(1.76), 1.2, zs[i]), (X(1.76), 1.2, zs[i + 1]), (X(1.76), h[i + 1], zs[i + 1]), (X(1.76), h[i], zs[i])], (-s, 0, 0)) for i in range(13)], M('steel', '#7d6a50'))
        for a, b in ((-3.22, -1.12), (-1.08, 1.08), (1.12, 3.22)):
            cr(1.735, 1.76, 1.235, 1.80, a, b, scr, sides=i_ + 'TFK')
            for z in (a + .14, (a + b) / 2, b - .14):
                for v in (1.34, 1.69): stud((X(1.735), v, z), (-s, 0, 0), .035, ir, 5)
        # the slope down to the rollers, strips welded on it, and fingers that reach in between the teeth
        L = lambda x, h=0: (X(x - .41 * h), .93 + (x - 1.13) * .4466 + .91 * h); a, b = 1.765, .90; patch([([(*L(a), -3.25), (*L(a), 3.25), (*L(b), 3.25), (*L(b), -3.25)], (-s * .4, 1, 0)), ([(*L(b), -3.25), (*L(b), 3.25), (*L(b, -.07), 3.25), (*L(b, -.07), -3.25)], (-s, 0, 0))], scr)
        for z in (-2.4, -.8, .8, 2.4): patch([([(*L(1.72, .022), z - .05), (*L(1.72, .022), z + .05), (*L(.94, .022), z + .05), (*L(.94, .022), z - .05)], (-s * .4, 1, 0)), ([(*L(.94), z - .05), (*L(.94), z + .05), (*L(.94, .022), z + .05), (*L(.94, .022), z - .05)], (-s, 0, 0))] + [([(*L(1.72), z + e * .05), (*L(.94), z + e * .05), (*L(.94, .022), z + e * .05), (*L(1.72, .022), z + e * .05)], (0, 0, e)) for e in (-1, 1)], ir)
        off = .25 if s > 0 else 0
        for i in range(13):
            z = -3.1 + .5 * i + .25 + off
            if z > 3.2: z = -3.1 + .0
            p = [(.90, .815), (.66, .70), (.68, .60), (.90, .70)]; z0, z1 = z - .085, z + .085; patch([([(X(p[i][0]), p[i][1], z0), (X(p[i][0]), p[i][1], z1), (X(p[i + 1][0]), p[i + 1][1], z1), (X(p[i + 1][0]), p[i + 1][1], z0)], ((-s * .4, 1, 0), (-s, -.2, 0))[i]) for i in (0, 1)] + [([(X(a), b, q) for a, b in p], (0, 0, e)) for q, e in ((z0, -1), (z1, 1))], br)
    patch([([(-.9, .2, -3.25), (.9, .2, -3.25), (.9, .2, 3.25), (-.9, .2, 3.25)], (0, 1, 0)), ([(-.9, .2, -3.25), (-.9, .2, 3.25), (-.9, .75, 3.25), (-.9, .75, -3.25)], (1, 0, 0)), ([(.9, .2, -3.25), (.9, .2, 3.25), (.9, .75, 3.25), (.9, .75, -3.25)], (-1, 0, 0))], M('plain', '#15120f'))
    # the front: low, a steel nose where cars go over it. Behind the nose the plate is bare
    crate(-1.76, 1.76, .1, 1.40, 3.25, 3.385, y, 'F'); patch([([(-1.76, .2, 3.25), (1.76, .2, 3.25), (1.76, .9, 3.25), (-1.76, .9, 3.25)], (0, 0, -1))], M('steel', '#5f5343')); patch([([(-1.76, .9, 3.25), (1.76, .9, 3.25), (1.76, 1.38, 3.25), (-1.76, 1.38, 3.25)], (0, 0, -1))], scr); patch([([(-1.76, 1.38, 3.225), (1.76, 1.38, 3.225), (1.76, 1.425, 3.225), (-1.76, 1.425, 3.225)], (0, 0, -1)), ([(-1.76, 1.425, 3.225), (1.76, 1.425, 3.225), (1.76, 1.45, 3.26), (-1.76, 1.45, 3.26)], (0, 1, -1)), ([(-1.76, 1.45, 3.26), (1.76, 1.45, 3.26), (1.76, 1.45, 3.40), (-1.76, 1.45, 3.40)], (0, 1, 0))], br, 50)
    for i in range(7): stud((-1.5 + .5 * i, 1.14, 3.25), (0, 0, -1), .035, ir, 5)
    # the back: high, stripes above, two eyes to lift it by
    a = span(-1.76, 1.76, 9); h = [1.72 + .3 * rnd.random() - .25 * (2 < i < 7) for i in range(10)]; patch([([(a[i], h[i], -3.25), (a[i + 1], h[i + 1], -3.25), (a[i + 1], 2.66, -3.25), (a[i], 2.66, -3.25)], (0, 0, 1)) for i in range(9)], M('steel', '#b07f2d')); patch([([(a[i], .2, -3.25), (a[i + 1], .2, -3.25), (a[i + 1], h[i + 1], -3.25), (a[i], h[i], -3.25)], (0, 0, 1)) for i in range(9)], M('steel', '#7d6a50')); crate(-1.6, 1.6, .82, 1.5, -3.25, -3.225, scr, 'FTLR')
    for x in (-1.45, -.5, .5, 1.45): stud((x, 1.40, -3.225), (0, 0, 1), .035, ir, 5); stud((x, .98, -3.225), (0, 0, 1), .035, ir, 5)
    crate(-1.9, 1.9, .1, 2.66, -3.39, -3.25, y, 'K'); crate(-1.9, 1.9, 2.5, 2.66, -3.39, -3.25, y, 'LR'); crate(-2.0, 2.0, 2.66, 2.81, -3.44, -3.20, ir, 'LRBK'); crate(-2.0, 2.0, 2.66, 2.81, -3.44, -3.20, br, 'T'); stripes(-2.0, 2.0, 2.66, 2.81, lambda x, v: (x, v, -3.20), (0, 0, 1), worn(y, ink, 3), .29)
    for x in (-1.5, 0, 1.5): crate(x - .05, x + .05, 1.42, 2.66, -3.47, -3.39, dk, 'LRKB')
    for x in (-1.62, 1.62): plate([(-.13, 0), (.13, 0), (.13, .10), (.07, .22), (-.07, .22), (-.13, .10)], .035, (x, 2.81, -3.32), ir, r=0, holes=[[(x_ * .05, .12 + y_ * .05) for x_, y_ in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))]])
    drive(); outlet(); post_()


AX, MX = (.55, 1.0), (-.85, 1.80)                                        # the axle of the flywheel, that of the motor
def loop(r0, r1, n0=6, n1=13):
    """a belt round both: the small one with radius r0, the big one with r1, against the clock"""
    d = math.hypot(AX[0] - MX[0], AX[1] - MX[1]); t = math.atan2(AX[1] - MX[1], AX[0] - MX[0]); b = math.acos((r0 - r1) / d)
    return [(AX[0] + r1 * cos(a), AX[1] + r1 * sin(a)) for a in span(t - b, t + b, n1)] + [(MX[0] + r0 * cos(a), MX[1] + r0 * sin(a)) for a in span(t + b, t + TAU - b, n0)]
def drive():
    gr, gd, ir, br, dk, red, blk = M('steel', dirty(GREEN, .7, .55)), M('steel', dirty('#5a6b5d', .7, .5)), M('steel', IRON), M('bare', WORN), M('steel', dirty(DARK, .4, .4)), M('steel', RED), M('plain', OILY)
    crate(-1.35, 1.35, .02, .20, -4.18, -3.40, dk, 'LRTK')
    for x in (-1.2, -.3, .3, 1.2): stud((x, .20, -4.10), (0, 1, 0), .032, ir, 6)
    # the gearbox: a casting in two halves, a flange with bolts between them at the height of the rollers
    plate([(-1.02, .0), (1.10, .0), (1.14, .80), (1.02, 1.05), (.78, 1.17), (.34, 1.17), (.08, 1.0), (-.86, 1.0), (-1.02, .88)], .60, (0, .20, -3.72), gr, r=.022)
    crate(-1.09, 1.20, .43, .50, -4.09, -3.42, gd, 'LRTBK')
    for x in (-1.0, -.72, -.14, .14, .74, 1.04): stud((x, .50, -4.055), (0, 1, 0), .026, ir, 6, .8)
    for x in (-.44, .44):                                               # where the rollers end
        turned([(.0, -.09), (.10, -.09), (.13, -.06), (.20, -.055), (.235, .0)], (x, .46, -4.02), gd, 'z', 12)
        for i in range(6): stud((x + .165 * cos(i / 6 * TAU + .3), .46 + .165 * sin(i / 6 * TAU + .3), -4.078), (0, 0, -1), .020, ir, 5)
    turned([(.10, -.17), (.14, -.15), (.20, -.02), (.26, .0)], (*AX, -4.02), gd, 'z', 12); turned([(.0, -.30), (.055, -.30), (.055, -.10)], (*AX, -4.02), br, 'z', 8)
    for x in (-.80, .0, 1.02): crate(x - .02, x + .02, .55, 1.12 if x else 1.10, -4.075, -4.02, gd, 'LRK')
    crate(-.66, -.20, .64, 1.02, -4.045, -4.02, ir, 'LRTBK')              # a lid to look at the wheels
    for x in (-.61, -.25):
        for v in (.69, .97): stud((x, v, -4.045), (0, 0, -1), .017, br, 5)
    turned([(.0, -.03), (.03, -.03), (.045, -.01), (.045, .0)], (-.92, .62, -4.02), br, 'z', 8); pipe([(.94, .24, -4.02), (.94, .24, -4.10)], .03, br, 6); patch([([(.70, .005, -4.22), (1.25, .005, -4.30), (1.15, .005, -4.66), (.78, .005, -4.52)], (0, 1, 0))], blk)
    # a motor on a stand: ribs along it, a cap on both ends, a box for its wires
    crate(-1.28, -.42, 1.20, 1.38, -4.06, -3.44, dk, 'LRTKF'); mx, my = MX; turned([(.0, -.40), (.10, -.40), (.16, -.37), (.315, -.33), (.345, -.29), (.345, -.25), (.30, -.24), (.30, .24), (.345, .25), (.345, .30), (.26, .33), (.0, .33)], (mx, my, -3.74), gr, 'z', 16)
    for i in range(18):
        a = (i + .5) / 18 * TAU
        if sin(a) < -.86: continue
        f = lambda r, t, z: (mx + r * cos(a) - t * sin(a), my + r * sin(a) + t * cos(a), z); z0, z1 = -3.97, -3.50; u = (cos(a), sin(a), 0); t = (-sin(a), cos(a), 0); patch([([f(.29, e * .013, z0), f(.29, e * .013, z1), f(.342, e * .008, z1), f(.342, e * .008, z0)], v3(t) * e) for e in (-1, 1)] + [([f(.342, -.008, z0), f(.342, .008, z0), f(.342, .008, z1), f(.342, -.008, z1)], u)], gd)
    for x in (-.24, .24): crate(mx + x - .07, mx + x + .07, 1.38, 1.60, -3.98, -3.50, gd, 'LRFK')
    crate(mx + .28, mx + .44, my - .06, my + .16, -3.86, -3.62, gd, 'RTBFK'); pipe(bow([(mx + .36, my - .06, -3.74), (mx + .38, 1.50, -3.70), (mx + .52, 1.40, -3.50), (mx + .56, 1.60, -3.43), (mx + .56, 2.2, -3.43)], 2), .022, M('plastic', '#26231f'), 5)
    turned([(.0, -.15), (.05, -.15), (.05, -.07), (.165, -.07), (.175, .0), (.165, .07), (.05, .07), (.05, .16)], (mx, my, -4.28), ir, 'z', 12)
    # the belt, flat, of leather, and the cage round belt and wheel
    P = loop(.180, .788); n = len(P); q = [(a, P[(i + 1) % n]) for i, a in enumerate(P)]; z0, z1 = -4.335, -4.225; lt = M('plastic', '#4f3a27'); I = loop(.170, .778); patch([([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], ((a[1] - b[1]) * -1, (b[0] - a[0]) * -1, 0)) for a, b in q], lt, 40); patch([([(*a, z0), (*b, z0), (*I[(i + 1) % n], z0), (*I[i], z0)], (0, 0, -1)) for i, (a, b) in enumerate(q)], lt); k = n - 1
    for i in (n - 1, len(span(0, 1, 13)) - 1): a, b, c, d = P[i], P[(i + 1) % n], I[i], I[(i + 1) % n]; patch([([(*c, z0), (*d, z0), (*d, z1), (*c, z1)], ((c[1] - d[1]), (d[0] - c[0]), 0))], lt)
    G = loop(.27, .875, 5, 12); n = len(G); gy = M('steel', YEL); H = loop(.235, .838, 5, 12); out = lambda a, b: (b[1] - a[1], a[0] - b[0], 0); z0, z1 = -4.43, -4.20
    patch([([(*G[i], z0), (*G[(i + 1) % n], z0), (*G[(i + 1) % n], z1), (*G[i], z1)], out(G[i], G[(i + 1) % n])) for i in range(n)], gy, 40); patch([([(*H[i], z0), (*H[(i + 1) % n], z0), (*H[(i + 1) % n], z1), (*H[i], z1)], v3(out(G[i], G[(i + 1) % n])) * -1) for i in range(n)], M('steel', '#8d6726'), 40); patch([([(*G[i], z0), (*G[(i + 1) % n], z0), (*H[(i + 1) % n], z0), (*H[i], z0)], (0, 0, -1)) for i in range(n)], gy)
    for v in (.42, .72, 1.0, 1.28, 1.56):                               # bars before the wheel
        t = (v - AX[1]) / .85; x1 = AX[0] + .85 * cos(math.asin(t)); x0 = AX[0] - .85 * cos(math.asin(t))
        if v > 1.2: x0 = {1.28: -.50, 1.56: -1.00}[v]
        pipe([(x0, v, -4.415), (x1, v, -4.415)], .011, gy, 4, False)
    for x in (-.15, 1.22): crate(x - .03, x + .03, .18, .62 if x > 1 else .48, -4.40, -4.10 if x < 1 else -4.17, gy, 'LRKT')


def outlet():
    y, dk, ir, br, rub, ink = M('steel', YEL), M('steel', DARK), M('steel', IRON), M('bare', '#c2beb2'), M('plastic', '#2a2622'), M('steel', INK); z0, z1, y0, y1 = -1.46, -.34, .70, 1.54
    for a, b, c, d in ((z0 - .10, z0, y0 - .06, y1 + .1), (z1, z1 + .10, y0 - .06, y1 + .1), (z0, z1, y1, y1 + .1)): crate(1.9, 1.99, c, d, a, b, dk, 'RTBFK')
    for z in (z0 - .05, z1 + .05):
        for v in (.82, 1.1, 1.38): stud((1.99, v, z), (1, 0, 0), .024, ir, 5)
    # a hood over it
    h = lambda x, dy=0: 1.70 - (x - 1.9) * .62 + dy; stripes(z0 - .12, z1 + .12, 0, .46, lambda z, t: (1.9 + t, h(1.9 + t), z), (.6, 1, 0), lambda k: y if k % 2 else ink, .2); patch([([(1.9, h(1.9, -.02), z0 - .12), (1.9, h(1.9, -.02), z1 + .12), (2.36, h(2.36, -.02), z1 + .12), (2.36, h(2.36, -.02), z0 - .12)], (-.6, -1, 0)), ([(2.36, h(2.36), z0 - .12), (2.36, h(2.36), z1 + .12), (2.36, h(2.36, -.06), z1 + .12), (2.36, h(2.36, -.06), z0 - .12)], (1, 0, 0))], dk)
    for z in (z0 - .12, z1 + .12): patch([([(1.9, h(1.9), z), (2.36, h(2.36), z), (1.9, h(1.9) - .30, z)], (0, 0, e)) for e in (-1, 1)], dk)
    for i in range(6): a = z0 + .02 + i * .182; l = (.05, .09, .03, .07, .10, .04)[i]; patch([([(1.955 - i % 2 * .018, 1.56, a), (1.955 - i % 2 * .018, 1.56, a + .172), (1.965 + l, .78 + l * .5, a + .172), (1.965 + l, .78 + l * .5, a)], (e, 0, 0)) for e in (1, -1)], rub)
    # the slide: steel worn bright in the middle, sides, a leg
    t = lambda p: spin('z', math.degrees(-.5), (2.47, .62, 0))((p[0] + 2.47, p[1] + .62, p[2] - .9)); Q = lambda *q: [t(v3(p)) for p in q]
    patch([(Q((-.48, .065, a), (.50, .065, a), (.50, .065, b), (-.48, .065, b)), (.5, 1, 0)) for a, b in ((-.53, 0), (0, .53))], br); patch([(Q((-.48, .0, -.55), (.50, .0, -.55), (.50, .0, .55), (-.48, .0, .55)), (-.5, -1, 0)), (Q((.50, .0, -.55), (.50, .0, .55), (.50, .065, .55), (.50, .065, -.55)), (1, 0, 0))], dk)
    for e in (-1, 1): a, b = sorted((e * .53, e * .57)); crate(-.50, .52, -.02, .25, a, b, y, 'LRTFKB', lambda p: t(p))
    for z in (-1.38, -.42): crate(2.66, 2.72, .02, .46, z - .03, z + .03, dk, 'LRFK'); crate(2.60, 2.78, .02, .035, z - .07, z + .07, dk, 'LRFKT')
    crate(2.67, 2.71, .20, .24, -1.35, -.45, dk, 'LRTB')


LX, LZ = 2.55, 4.3
def post_():
    """the post with the lever: foot, column, a cast box with the counter in it, its lamp in a cage"""
    y, dk, ir, br, ink = M('steel', YEL), M('steel', dirty(DARK, .4, .4)), M('steel', IRON), M('bare', WORN), M('plain', '#100f0e')
    box((.34, .03, .34), (LX, .035, LZ), dk, r=.006); turned([(.13, .05), (.075, .13), (.062, .9), (.085, 1.0)], (LX, 0, LZ), dk, 'y', 10)
    for x in (-.13, .13):
        for z in (-.13, .13): stud((LX + x, .05, LZ + z), (0, 1, 0), .022, br, 6, .8)
    box((.44, .56, .26), (LX, 1.28, LZ), y, r=.028, seg=2); box((.48, .03, .31), (LX, 1.565, LZ + .01), dk, r=.008)
    z = LZ + .131; crate(LX - .20, LX + .20, 1.355, 1.485, z, z + .012, ink, 'F')
    for a, b, c, d in ((-.215, .215, 1.485, 1.50), (-.215, .215, 1.34, 1.355), (-.215, -.20, 1.355, 1.485), (.20, .215, 1.355, 1.485)): crate(LX + a, LX + b, c, d, z - .002, z + .026, br, 'LRTBF')
    for x in (-.19, .19): stud((LX + x, 1.04, z - .001), (0, 0, 1), .012, br, 5)
    turned([(.0, .052), (.03, .052), (.045, .04), (.045, .0)], (LX + .11, 1.17, z - .001), M('plastic', '#8f2a20'), 'z', 10)      # a red button nobody trusts any more
    turned([(.115, .0), (.115, .018), (.10, .025), (.0, .025)], (LX + .22, 1.22, LZ), ir, 'x', 12); patch([([(LX + .249, 1.222 + .018 * e, LZ - .09), (LX + .249, 1.222 + .018 * e, LZ + .09), (LX + .249, 1.222 - .018 * e, LZ + .09), (LX + .249, 1.222 - .018 * e, LZ - .09)], (1, 0, 0)) for e in (1,)], ink)
    turned([(.10, 1.58), (.10, 1.595), (.075, 1.60), (.06, 1.612), (.0, 1.612)], (LX, 0, LZ), dk, 'y', 10)
    for i in range(4): a = i / 4 * TAU + .78; pipe([(LX + r * cos(a), v, LZ + r * sin(a)) for r, v in ((.118, 1.58), (.125, 1.70), (.085, 1.79), (.0, 1.815))], .006, br, 4, False)
    pipe([(LX + .125 * cos(a), 1.70, LZ + .125 * sin(a)) for a in span(0, TAU, 10)], .005, br, 4, False)
    pipe(bow([(LX - .05, .30, LZ - .09), (LX - .10, .07, LZ - .22), (2.25, .045, 3.7), (2.13, .045, 3.0), (2.10, .10, 2.55), (2.04, .22, 2.45)], 2), .020, M('plastic', '#26231f'), 5)


@part
def roller():
    """the left one; the right one is its mirror image. 13 cutters with five hooks each, half a metre from one to the next. Turns about z, its teeth reach .51"""
    def col(p, n): r = math.hypot(float(p[0]), float(p[1])); return '#c6c1b4' if r > .47 else '#8d887c' if r > .41 else '#57524a'
    ste, sh = M('bare', col), M('steel', '#4a463f'); cyl(.285, 6.42, (0, 0, .0), sh, 'z', seg=10, r=0)
    for i in range(13):
        o = []
        for k in range(5):
            a = k / 5 * TAU + i * .47
            for r, b in ((.345, .02), (.51, -.05), (.49, .17), (.375, .78)): o.append((r * cos(a + b), r * sin(a + b)))
        plate(o, .20, (0, 0, -3.1 + .5 * i), ste, r=0)
        if i < 12: turned([(.33, -.06), (.33, .06)], (0, 0, -3.1 + .5 * i + .25), sh, 'z', 10)


@part
def fly():
    """the flywheel, turns about z. Its rim is .78"""
    red, br, ir = M('steel', RED), M('bare', WORN), M('steel', IRON)
    turned([(.66, -.07), (.755, -.07), (.776, -.055)], (0, 0, 0), br, 'z', 24); turned([(.776, -.055), (.776, .055), (.755, .07), (.66, .07)], (0, 0, 0), ir, 'z', 24); turned([(.66, .07), (.63, .0), (.66, -.07)], (0, 0, 0), red, 'z', 24)
    turned([(.0, -.13), (.07, -.13), (.07, -.10), (.13, -.095), (.15, -.06), (.15, .07), (.0, .07)], (0, 0, 0), red, 'z', 12)
    for i in range(6):                                                  # spokes, thinner towards the rim
        a = i / 6 * TAU; f = lambda r, t, z: (r * cos(a) - t * sin(a), r * sin(a) + t * cos(a), z); A = [(.06, 0), (.0, -.05), (-.06, 0), (.0, .05)]; B = [(.038, 0), (.0, -.034), (-.038, 0), (.0, .034)]
        patch([([f(.13, *A[k]), f(.13, *A[(k + 1) % 4]), f(.65, *B[(k + 1) % 4]), f(.65, *B[k])], v3(f(0, A[k][0] + A[(k + 1) % 4][0], A[k][1] + A[(k + 1) % 4][1]))) for k in range(4)], red, 20)
    for i in range(6): a = i / 6 * TAU + .5; stud((.105 * cos(a), .105 * sin(a), -.097), (0, 0, -1), .014, br, 5)
    crate(-.12, .12, .54, .655, -.05, .05, ir, 'LRBFK')                   # a weight: one sees it turn


@part
def lever():
    """origin: where it turns, its side -x lies on the box"""
    br, red = M('bare', '#c2beb2'), M('plastic', '#a82a20'); turned([(.055, -.02), (.055, .02), (.04, .03), (.0, .03)], (0, 0, 0), M('steel', IRON), 'x', 10)
    pipe([(0, .03, 0), (0, .18, 0), (.012, .30, 0)], .017, br, 7, False); turned([(.0, .285), (.022, .285), (.026, .31), (.022, .34), (.045, .365), (.052, .40), (.038, .435), (.0, .447)], (.012, 0, 0), red, 'y', 10)


run('crusher')
