"""Orchard and solar field: what stands and lies there (src/art/wild/farm.js puts it together)

Every part lies where it is on the standing thing, origin on the ground. The names of the surfaces are those of AS in src/art/cladding.js. What ends in _b is only seen once the thing is broken.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
rnd = lambda *k: random.Random(str(k)).random()
KEEP = []
def S_(kind, c='#ffffff'):
    if callable(c): KEEP.append(c)
    return M('plain', c, kind)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
def noise(x, y, s=0):
    i, j = math.floor(x), math.floor(y); f, k = x - i, y - j; f = f * f * (3 - 2 * f); k = k * k * (3 - 2 * k); return lerp(lerp(rnd(s, i, j), rnd(s, i + 1, j), f), lerp(rnd(s, i, j + 1), rnd(s, i + 1, j + 1), f), k)
LIGHT = '#d9b27c'                                                       # wood that was inside


def faces(Q, mat):
    """[(corners, normal), ...] as they are"""
    P, N, I = [], [], []
    for p, n in Q:
        p = [v3(q) for q in p]; n = unit(v3(n)); o = len(P); P += p; N += [n] * len(p); f = np.cross(p[1] - p[0], p[2] - p[0]).dot(n) > 0
        for i in range(1, len(p) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def turned(rot):
    from mathutils import Euler
    E = Euler([math.radians(a) for a in rot]).to_matrix(); return lambda p: np.array(E @ Vector([float(q) for q in p]))
def slab(size, at_, mat, rot=(0, 0, 0), skip=''):
    """a box without the faces named in skip: l r (-x x) d u (-y y) b f (-z z)"""
    x, y, z = [s / 2 for s in size]; T = turned(rot); o = v3(at_); Q = []
    for k, n, c in (('l', (-1, 0, 0), [(-x, -y, -z), (-x, -y, z), (-x, y, z), (-x, y, -z)]), ('r', (1, 0, 0), [(x, -y, -z), (x, -y, z), (x, y, z), (x, y, -z)]), ('d', (0, -1, 0), [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)]), ('u', (0, 1, 0), [(-x, y, -z), (x, y, -z), (x, y, z), (-x, y, z)]), ('b', (0, 0, -1), [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z)]), ('f', (0, 0, 1), [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])):
        if k not in skip: Q.append(([T(p) + o for p in c], T(n)))
    faces(Q, mat)
def way(pts, k):
    """k points for every step of a smooth line through pts"""
    P = [v3(p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        for j in range(k): t = j / k; a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]
def pipe(P, R, mat, n=5, lump=0., caps='', shape=None, tip=False, seed=0):
    """a branch, a pipe through points, R: radius or one for each. caps: a (first) z (last). tip: it ends in a point. shape(i, angle): factor"""
    P = [v3(p) for p in P]; m = len(P); R = [R] * m if not hasattr(R, '__len__') else R; t = [unit((P[min(i + 1, m - 1)] - P[i]) + (P[i] - P[max(i - 1, 0)])) for i in range(m)]; u = unit(np.cross(t[0], (1, 0, 0) if abs(t[0][1]) > .8 else (0, 1, 0))); V, N, I = [], [], []
    for i in range(m):
        u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u); dr = (R[max(i - 1, 0)] - R[min(i + 1, m - 1)]) / max(1e-6, np.linalg.norm(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]))
        if tip and i == m - 1: V += [P[i]] * n; N += [unit((u * cos((j + .5) / n * TAU) + w * sin((j + .5) / n * TAU)) + t[i] * .3) for j in range(n)]
        else:
            for j in range(n): a = j / n * TAU; q = u * cos(a) + w * sin(a); k = (shape(i, a) if shape else 1) * (1 + lump * (rnd(seed, i, j) * 2 - 1)); V.append(P[i] + q * R[i] * k); N.append(unit(q + t[i] * dr))
        if i:
            o = (i - 1) * n
            for j in range(n):
                I += [o + j, o + (j + 1) % n, o + n + (j + 1) % n] if not (tip and i == m - 1) else [o + j, o + (j + 1) % n, o + n + j]
                if not (tip and i == m - 1): I += [o + j, o + n + (j + 1) % n, o + n + j]
    for e, s in ((0, -1), (m - 1, 1)):
        if 'az'[e > 0] not in caps: continue
        o = len(V); V += [V[e * n + j] for j in range(n)]; N += [t[e] * s] * n
        for j in range(1, n - 1): I += [o, o + j + 1, o + j] if s < 0 else [o, o + j, o + j + 1]
    K._raw(V, N, I, mat)
def splint(p, d, r, l, mat, n=5, seed=0):
    """where wood has broken: spikes of unequal length round p, along d"""
    p, d = v3(p), unit(v3(d)); u = unit(np.cross(d, (1, 0, 0) if abs(d[0]) < .8 else (0, 0, 1))); w = np.cross(d, u); Q = []
    at_ = lambda a, q, h: p + (u * cos(a) + w * sin(a)) * r * q + d * h
    for i in range(n):
        a0, a1 = i / n * TAU, (i + 1) / n * TAU; m = (a0 + a1) / 2; h = l * (.25 + .75 * rnd(seed, i)); top = at_(m, .72, h); A, B, C = at_(a0, 1, 0), at_(a1, 1, 0), at_(m, 0, l * .12)
        for q in ((A, B, top), (B, C, top), (C, A, top)): g_ = np.cross(q[1] - q[0], q[2] - q[0]); Q.append((q, g_ if g_.dot(sum(q) / 3 - (A + B + C) / 3) > 0 else -g_))
    faces(Q, mat)


# ------------------------------------------------------------------ fruit trees: pruned into the form of a cup, whitewashed, left alone for years. They are drawn with the leaves (M.brush), which has no bark of its own: the cracks are in the colours
CUT = .50
def bark(p, n, wash=1.22, s=0):
    a = math.atan2(p[2], p[0]); g_ = noise(a * 5 + 9, p[1] * 2.1, s); b = mix('#3a2c22', '#7b6650', .15 + g_ * .75 + .12 * n[1]); e = wash + .22 * (noise(a * 2.2 + 4, 1, s) - .5); w = smooth(e + .05, e - .05, p[1]) * smooth(.02, .16, p[1] + .1 * noise(a * 3, 7, s)); return mix(b, mix('#b9ad98', '#ece5d4', .2 + g_), w * (.72 + .28 * g_)) if math.hypot(p[0], p[2]) < .45 else b
def roots(s):
    return lambda i, a: 1 + (.34, .20, .05, 0, 0, 0, 0, 0)[i] * (max(0, cos(a * 2 + s)) + .7 * max(0, cos(a * 3 - s * 2))) + .05 * sin(a * 3 + i)
ANCH = {}
def tree(name, seed, H, R, lean, arms, wash, subs, tag_side=0):
    """H: where it forks. arms: [(angle, out, up, thick, how many sides)]"""
    m = S_('bark', lambda p, n: bark(p, n, wash, seed)); inn = S_('wood', lambda p, n: mix(LIGHT, '#a87c48', rnd(round(p[0] * 90), round(p[2] * 90)))); Y = [-.34, .04, .22, CUT, .86, wash, H]; rad = [R * k for k in (1.55, 1.34, 1.06, .98, .92, .90, 1.05)]
    c = lambda y: v3((lean[0] * (y / H) ** 2 + .025 * sin(y * 4 + seed), y, lean[1] * (y / H) ** 2 + .025 * cos(y * 3 + seed)))
    shp = roots(seed); lo = Y[:4]; hi = Y[3:]
    # both halves get the normals of the whole: the seam is not seen
    with piece(name + '_lo'): pipe([c(y) for y in lo], rad[:4], m, 7, .03, shape=shp, seed=seed)
    with piece(name + '_hi'): pipe([c(y) for y in hi], [rad[3]] + rad[4:], m, 7, 0, shape=lambda i, a: shp(i + 3, a), seed=seed)
    with piece(name + '_lo_b'): splint(c(CUT) - v3((0, .01, 0)), (0, 1, 0), rad[3] * .97, .34, inn, 6, seed)
    with piece(name + '_hi_b'): splint(c(CUT) + v3((0, .01, 0)), (0, -1, 0), rad[3] * .97, .22, inn, 6, seed + 1)
    top = c(H); A = ANCH[name] = []
    for i, (ang, out, up, th, n) in enumerate(arms):
        d = v3((sin(ang), 0, cos(ang))); z = v3((cos(ang), 0, -sin(ang))); k = lambda q: rnd(seed, i, q) - .5
        pts = [top - v3((0, .10, 0)) + d * .01, top + d * out * .30 + v3((0, up * .20, 0)) + z * k(1) * .2, top + d * out * .68 + v3((0, up * .58, 0)) + z * k(2) * .35, top + d * out + v3((0, up, 0)) + z * k(3) * .5]
        L = way(pts, 2 if i != 1 else 2); q = len(L); rr = [lerp(th, th * .22, (j / (q - 1)) ** .8) for j in range(q)]; who = name + ('_limb' if i == 0 else '_hi')
        with piece(who): pipe(L, rr, m, n, .05, seed=seed + i, tip=True)
        if i == 0:
            with piece(name + '_limb_b'): splint(L[0], L[0] - L[1], th * 1.05, .20, inn, 5, seed + 7)
        A.append((i, L[-1], unit(L[-1] - L[-2])))
        for j in range(subs):
            s = 2 + (j * 2 + i) % (q - 3); b = L[s]; e = unit(L[s + 1] - L[s]); v = unit(e * .7 + z * (1 if (i + j) % 2 else -1) * (.5 + .5 * rnd(seed, i, j, 5)) + v3((0, .55 * rnd(seed, i, j, 6), 0))); l = out * (.42 + .35 * rnd(seed, i, j, 7)) + .25; mid = b + v * l * .5 + v3((0, .07, 0)); end = b + v * l + v3((0, .22 * rnd(seed, i, j, 8), 0))
            with piece(who): pipe([b, mid, end], [rr[s] * .62, rr[s] * .40, 0], m, 3, 0, tip=True)
            A += [(i, mid, v), (i, end, unit(end - mid))]
    return A
@part
def trees():                                                            # their pieces have names of their own: fruit_lo, fruit_hi, fruit_limb ...
    tree('fruit', 7, 1.34, .145, (.10, -.06), [(.9, 1.00, 1.30, .082, 5), (2.3, .78, 1.55, .078, 5), (3.6, 1.05, 1.15, .080, 5), (4.7, .72, 1.75, .074, 5), (5.9, .95, 1.42, .076, 5)], 1.14, 2)
    tree('fruit2', 18, 1.18, .165, (-.16, .08), [(.3, 1.10, 1.05, .094, 5), (1.9, .62, 1.70, .086, 5), (3.4, 1.00, 1.38, .090, 5), (4.9, .92, .95, .080, 5)], 1.02, 2)
@part
def prop():                                                             # a pole with a fork, set against the heavy limb of the first tree
    w = S_('wood', lambda p, n: mix('#6f5636', '#b2935f', p[1] / 2.3 + .2 * rnd(round(p[1] * 9)))); a = ANCH_LIMB; f = v3((a[0] + .76, -.34, a[2] + .44)); L = [f, (f + a) / 2 + v3((.03, 0, .02)), a - v3((0, .05, 0))]; pipe(L, [.036, .032, .026], w, 5, .04); d = unit(a - f); s = unit(np.cross(d, (0, 1, 0)))
    for k in (-1, 1): pipe([L[2] - d * .02, L[2] + d * .10 + s * k * .06, L[2] + d * .20 + s * k * .075], [.022, .018, .012], w, 3, caps='z')
_d = (sin(.9), cos(.9)); ANCH_LIMB = v3((.10 + _d[0] * .60, 1.34 + .58, -.06 + _d[1] * .60))
@part
def fruit_far(): pipe([(0, -.2, 0), (.10, 1.34, -.06)], [.19, .14], S_('bark', lambda p, n: mix('#8f8470', '#ddd5c2', p[1] + .6)), 3); [pipe([(.10, 1.25, -.06), (.10 + sin(a) * o, 1.34 + u, -.06 + cos(a) * o)], [.085, 0], S_('bark', '#4d3d30'), 3, tip=True) for a, o, u in ((1.5, .75, 1.3), (3.5, .85, 1.0), (5.4, .75, 1.45))]
@part
def fruit2_far(): pipe([(0, -.2, 0), (-.16, 1.18, .08)], [.21, .16], S_('bark', lambda p, n: mix('#8f8470', '#ddd5c2', p[1] + .6)), 3); [pipe([(-.16, 1.1, .08), (-.16 + sin(a) * o, 1.18 + u, .08 + cos(a) * o)], [.10, 0], S_('bark', '#4d3d30'), 3, tip=True) for a, o, u in ((.3, 1.05, 1.0), (1.9, .6, 1.65), (3.4, .95, 1.35), (4.9, .9, .9))]
@part
def apple():                                                            # one that nobody picked. 0: its middle
    faces([([v3((cos(a) * .042, 0, sin(a) * .042)), v3((cos(b) * .042, 0, sin(b) * .042)), v3((0, y, 0))], (cos((a + b) / 2), y * 18, sin((a + b) / 2))) for a, b in ((i / 4 * TAU, (i + 1) / 4 * TAU) for i in range(4)) for y in (.036, -.040)], S_('plain', '#ffffff'))


# ------------------------------------------------------------------ a stump: sawn from behind until it tore at the front. Roots run out of it
def stump_(n, Y, mat, top):
    def r(y, a):
        k = clamp((.34 - y) / .42); f = .245 + .03 * k; s = 0
        for b, w, l in ((.2, .34, .50), (2.05, .42, .34), (3.5, .30, .46), (4.9, .46, .26)): d = (a - b + PI) % TAU - PI; s = max(s, l * math.exp(-(d / w) ** 2) * k ** 2.6)
        return (f + s) * (1 + .035 * sin(a * 5 + y * 3) + .03 * (noise(a * 3 + 2, y * 4) - .5))
    V = []; h = lambda a: .455 + .035 * cos(a - .8)
    for i, y in enumerate(Y):
        for j in range(n): a = j / n * TAU; q = r(y, a); V.append((cos(a) * q, y if i < len(Y) - 1 else h(a), sin(a) * q))
    mesh(V, [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(Y) - 1) for j in range(n)], mat, 75)
    e = V[-n:]; c = v3((0, .455, 0)); faces([([c, e[j], e[(j + 1) % n]], (0, 1, 0)) for j in range(n)], top)
TOPC = lambda: S_('ring', lambda p, n: mix('#a88a60', '#8d6d47', rnd(round(p[0] * 30), round(p[2] * 30))))
STC = lambda: S_('bark', lambda p, n: mix('#4b3c30', '#93806a', p[1] + .30 + .25 * noise(p[0] * 6, p[2] * 6)))
@part
def stump():
    stump_(16, [-.14, -.02, .09, .24, .45], STC(), TOPC())
    for i, (x, z, h) in enumerate(((.17, .10, .10), (.20, .02, .15), (.15, -.07, .07))): pipe([(x, .44, z), (x + .01, .46 + h, z + .005)], [.040, 0], S_('wood', LIGHT), 3, tip=True)      # what tore
@part
def stump_lo(): stump_(8, [-.14, .09, .45], STC(), TOPC())


# ------------------------------------------------------------------ a basket with what was picked last. half: -1, 1 or 0 for all of it
def basket_(half=0, ruin=0):
    w = S_('wicker', lambda p, n: mix('#8a6236', '#bb9157', p[1] * 2 + .15)); rim = S_('wicker', '#a1793f'); dk = S_('plain', '#33271f'); n = 16; R = lambda y: .255 + .215 * y ** .9 - .02 * sin(y / .4 * PI); J = range(n) if not half else range(0, n // 2) if half > 0 else range(n // 2, n); pt = lambda j, y, d=0: (cos(j / n * TAU) * (R(y) + d), y, sin(j / n * TAU) * (R(y) + d)); top = lambda j: .40 if not ruin else .40 - .16 * rnd(ruin, j % n) * (min(j - J[0], J[-1] + 1 - j) < 3)
    P, N, I = [], [], []
    for j in J:
        for d, s in ((0, 1),) + (((-.012, -1),) if half else ()):
            for y0, y1 in ((.0, .2), (.2, None)):
                o = len(P); ya, yb = y1 or top(j), y1 or top(j + 1); P += [pt(j, y0, d), pt(j + 1, y0, d), pt(j + 1, yb, d), pt(j, ya, d)]; N += [unit(v3((cos(q / n * TAU) * s, -.35 * s, sin(q / n * TAU) * s))) for q in (j, j + 1, j + 1, j)]; I += [o, o + 2, o + 1, o, o + 3, o + 2] if s > 0 else [o, o + 1, o + 2, o, o + 2, o + 3]
    K._raw(P, N, I, w)
    if not half: pipe([(cos(j / 12 * TAU) * .345, .40, sin(j / 12 * TAU) * .345) for j in range(13)], .022, rim, 4)
    elif not ruin or 1: pipe([pt(j, .40 - .02 * (k in (0, 1)), .005) for k, j in enumerate(list(J)[1:-1:2] + [J[-1]])], .022, rim, 4, caps='az')
    for s in ((-1, 1) if not half else (half,)): pipe([(x, y, s * z) for x, y, z in ((-.10, .375, .33), (-.085, .455, .352), (0, .500, .362), (.085, .455, .352), (.10, .375, .33))], .011, rim, 3)
    if half: faces([([(0, .004, 0), pt(j, .004), pt(j + 1, .004)], (0, 1, 0)) for j in J] + [([(0, 0, 0), pt(j, 0), pt(j + 1, 0)], (0, -1, 0)) for j in J], dk)
    else: faces([([(0, .37, 0), pt(j, .335), pt(j + 2, .335)], (0, 1, 0)) for j in range(0, n, 2)], dk)
def picked(i, n=6):
    a = i * 2.4; d = 0 if not i else .12 + .09 * rnd(i, 1); s = .070 + .020 * rnd(i, 2); c = v3((cos(a) * d, .415 + .03 * rnd(i, 3) - d * .18, sin(a) * d)); T = turned((40 * rnd(i, 4), 90 * rnd(i, 5), 50 * (rnd(i, 6) - .5))); hue = ('#7c2f20', '#4a332a', '#8b5a2c', '#6a2a1f')[i % 4]; pr = [(.25, .74), (.78, .66), (1.0, .02), (.62, -.70)]
    mesh([tuple(T((cos(j / n * TAU) * r * s, y * s * .92, sin(j / n * TAU) * r * s)) + c) for r, y in pr for j in range(n)], [[k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n][::-1] for k in range(3) for j in range(n)] + [list(range(n))[::-1]], S_('plain', lambda p, q: mix(hue, '#c08a4c', .15 + .45 * max(0, q[1]) * rnd(i, 9))), 180)
@part
def basket(): basket_(); [picked(i) for i in range(6)]
@part
def basket_a(): basket_(1, 5)
@part
def basket_b(): basket_(-1, 9)
@part
def fruits_a(): picked(0); picked(3); picked(6)
@part
def fruits_b(): picked(1); picked(4)
@part
def fruits_c(): picked(2); picked(5)
@part
def basket_lo():
    n = 7; pr = [(.255, 0), (.345, .40)]; w = S_('wicker', '#a67d48'); V = [(cos(j / n * TAU) * r, y, sin(j / n * TAU) * r) for r, y in pr for j in range(n)]; mesh(V, [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)], w, 80); faces([([(0, .47, 0), V[n + j], V[n + (j + 1) % n]], (cos((j + .5) / n * TAU) * .3, 1, sin((j + .5) / n * TAU) * .3)) for j in range(n)], S_('plain', '#5f382a'))


# ------------------------------------------------------------------ the ladder of the pickers: two rails that come together, one leg behind, so it stands by itself
RAIL = lambda s, y: v3((s * lerp(.31, .13, y / 2.9), y, lerp(.44, .02, y / 2.9))); LEG = lambda y: v3((0, y, lerp(-.95, -.03, y / 2.86)))
def stick(a, b, w, d, mat, out=(0, 0, 1), skip=()):
    """a squared piece of wood from a to b"""
    a, b = v3(a), v3(b); t = unit(b - a); u = unit(np.cross(v3(out), t)); v = np.cross(t, u); c = [(u * x * w + v * y * d) / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; faces([([a + c[i], a + c[(i + 1) % 4], b + c[(i + 1) % 4], b + c[i]], c[i] + c[(i + 1) % 4]) for i in range(4)] + [([a + q for q in c], -t), ([b + q for q in c], t)], mat)
def wd(a, b, s=0): return S_('wood', lambda p, n: mix(a, b, .25 + .6 * noise(p[1] * 3 + s, p[0] * 4 + s)))
STEPS = [(.34 + i * .34) for i in range(8)]
def steps(l, cut=0):
    for i in l: y = STEPS[i]; a, b = RAIL(-1, y), RAIL(1, y); slab((b[0] - a[0] + .05, .028, .085), (0, y, a[2] + .005), wd('#8a6a42', '#b4925c', i), (0, 0, 1.5 * (rnd(i) - .5)))
def rails(y0, y1, s): stick(RAIL(s, y0), RAIL(s, y1), .034, .066, wd('#8f6f45', '#b99862', s))
def hinge():
    i = S_('iron', '#7d766c'); slab((.34, .05, .075), (0, 2.90, .005), wd('#8f6f45', '#b99862', 3)); pipe([(-.17, 2.83, .02), (.17, 2.83, .02)], .011, i, 5, caps='az'); slab((.060, .11, .05), (0, 2.80, -.045), i)
B1, B2 = 1.18, 1.62
@part
def ladder_up(): [rails(B, 2.93, s) for s, B in ((-1, B1), (1, B2))]; steps([4, 5, 6, 7]); hinge()
@part
def ladder_l(): rails(-.10, B1, -1); steps([1])
@part
def ladder_r(): rails(-.10, B2, 1); steps([0, 3])
@part
def ladder_s(): steps([2])
@part
def ladder_leg(): stick(LEG(-.10), LEG(2.84), .050, .045, wd('#8a6a42', '#b4925c', 5))
@part
def ladder_up_b(): [splint(RAIL(s, B), (0, -1, 0), .030, .16, S_('wood', LIGHT), 3, s) for s, B in ((-1, B1), (1, B2))]
@part
def ladder_l_b(): splint(RAIL(-1, B1), (0, 1, 0), .030, .20, S_('wood', LIGHT), 3, 4)
@part
def ladder_r_b(): splint(RAIL(1, B2), (0, 1, 0), .030, .18, S_('wood', LIGHT), 3, 5)
@part
def ladder_lo():
    w = S_('wood', '#a08050')
    for s in (-1, 1): pipe([RAIL(s, -.1), RAIL(s, 2.93)], .034, w, 3)
    pipe([LEG(-.1), LEG(2.9)], .034, w, 3); faces([([(-x, y - .02, z), (x, y - .02, z), (x, y + .02, z), (-x, y + .02, z)], (0, .3, d)) for y in STEPS[::2] for d in (1, -1) for x, z in ((RAIL(1, y)[0], RAIL(1, y)[2]),)], w)


# ------------------------------------------------------------------ solar tables that follow the sun. Everything above y 1.9 turns about the z axis at y 2.1 (M.panel): nothing may hang across that line
GALV, ALU = '#9d9a92', '#b9b7ae'
IR = lambda c, k=.16: S_('iron', lambda p, n: mix(c, '#5d5850', (.5 - .3 * p[1] if p[1] < 1.6 else 0) + k * noise(p[2] * 2.3 + p[0] * 3, p[1] * 3)))
def post_(z, n=1):
    """a rolled beam, flanges along z"""
    m = IR(GALV); h, w, t = .15, .13, .014; y0, y1 = -.15, 1.90; Q = []
    for s in (-1, 1): x = s * h / 2; Q += [([(x, y0, z - w / 2), (x, y0, z + w / 2), (x, y1, z + w / 2), (x, y1, z - w / 2)], (s, 0, 0)), ([(x - s * t, y0, z - w / 2), (x - s * t, y0, z + w / 2), (x - s * t, y1, z + w / 2), (x - s * t, y1, z - w / 2)], (-s, 0, 0))] + [([(x - s * t, y0, z + q * w / 2), (x, y0, z + q * w / 2), (x, y1, z + q * w / 2), (x - s * t, y1, z + q * w / 2)], (0, 0, q)) for q in (-1, 1)]
    Q += [([(-h / 2, y0, z + q * .005), (h / 2, y0, z + q * .005), (h / 2, y1, z + q * .005), (-h / 2, y1, z + q * .005)], (0, 0, q)) for q in (-1, 1)]; faces(Q, m)
    slab((.34, .09, .32), (0, .02, z), S_('iron', '#8b857a'), skip='d')
    pipe([(0, 2.1, z - .075), (0, 2.1, z + .075)], .195, S_('iron', '#8b867c'), 8, caps='az')      # the bearing, round, so that nobody sees it turn
@part
def post_a(): post_(-2.4); slab((.19, .26, .17), (.17, 1.66, -2.4), S_('iron', '#6f7a70')); pipe([(.17, 1.53, -2.4), (.17, .62, -2.37)], .018, S_('iron', '#4d4a45'), 4)
@part
def post_b(): post_(2.4)
@part
def rod_():                                                             # it drives the second post: what a car meets between the two
    pipe([(0, .56, -2.34), (0, .56, 2.34)], .038, IR('#8e8a80'), 6); [slab((.15, .17, .15), (0, .56, z), S_('iron', '#6f7a70')) for z in (-2.33, 2.33)]
@part
def axle(): pipe([(0, 2.1, -3.69), (0, 2.1, 3.69)], .066, IR('#a7a69f', .05), 6, caps='az')
ZM = [-3.05 + i * 1.22 for i in range(6)]
def purlins(l):
    for z in l:
        m = S_('iron', '#a3a29b'); slab((3.1, .055, .05), (0, 2.188, z), m, skip='u')
def module(i, crack=0):
    """a frame with two lips, glass a little below its edge, a box with the wires under it"""
    z = ZM[i]; X, Z = 1.75, .585; y0, y1, yg = 2.216, 2.262, 2.252; b = .034; fr = S_('iron', ALU); Q = []
    for s in (-1, 1): Q += [([(s * X, y0, z - Z), (s * X, y0, z + Z), (s * X, y1, z + Z), (s * X, y1, z - Z)], (s, 0, 0)), ([(-X, y0, z + s * Z), (X, y0, z + s * Z), (X, y1, z + s * Z), (-X, y1, z + s * Z)], (0, 0, s)), ([(s * X, y1, z - Z), (s * X, y1, z + Z), (s * (X - b), y1, z + Z), (s * (X - b), y1, z - Z)], (0, 1, 0)), ([(-X + b, y1, z + s * Z), (X - b, y1, z + s * Z), (X - b, y1, z + s * (Z - b)), (-X + b, y1, z + s * (Z - b))], (0, 1, 0))]
    faces(Q, fr); faces([([(-X, y0, z - Z), (X, y0, z - Z), (X, y0, z + Z), (-X, y0, z + Z)], (0, -1, 0))], S_('iron', '#aeaca3')); faces([([(-X + b, yg, z - Z + b), (X - b, yg, z - Z + b), (X - b, yg, z + Z - b), (-X + b, yg, z + Z - b)], (0, 1, 0))], S_('cell', '#16305a' if i % 2 else '#1b3868'))
    slab((.20, .035, .13), (.62, y0 - .017, z + .1), S_('iron', '#3a3835'), skip='u')
    if crack: cracks((1.1 * (rnd(i, 1) - .5), yg, z + .5 * (rnd(i, 2) - .5)), X - b, Z - b, z, i)
def cracks(c, X, Z, zm, seed, n=11, T=lambda p: p, lift=.002):
    """glass that was hit: a white star, its rays run on to the frame, two rings round it"""
    c = v3(c); Q = []; w = S_('plain', '#c9d3d2'); E = []
    for j in range(n):
        a = (j + .6 * rnd(seed, j)) / n * TAU; d = v3((cos(a), 0, sin(a))); l = min((X * (1 if d[0] > 0 else -1) - c[0]) / (d[0] or 1e-6), (zm + Z * (1 if d[2] > 0 else -1) - c[2]) / (d[2] or 1e-6)) * (1 if rnd(seed, j, 3) < .7 else .55); s = v3((-d[2], 0, d[0])); m = c + d * l * .5 + s * l * .07 * (rnd(seed, j, 4) - .5); u = v3((0, lift, 0)); e = c + d * l; E.append((d, l))
        Q += [([T(c + u - s * .004), T(c + u + s * .004), T(m + u + s * .006), T(m + u - s * .006)], T(v3((0, 1, 0))) - T(v3((0, 0, 0)))), ([T(m + u - s * .006), T(m + u + s * .006), T(e + u)], T(v3((0, 1, 0))) - T(v3((0, 0, 0))))]
    for r in (.10, .24):
        for j in range(n):
            if rnd(seed, j, r) < .45: continue
            k0, k1 = (r * (.75 + .6 * rnd(seed, q, r, 1)) for q in (j, (j + 1) % n)); a, b = c + E[j][0] * k0, c + E[(j + 1) % n][0] * k1; q = unit(b - a); s = v3((-q[2], 0, q[0])) * .0045; u = v3((0, lift, 0)); Q.append(([T(a + u - s), T(a + u + s), T(b + u + s), T(b + u - s)], T(v3((0, 1, 0))) - T(v3((0, 0, 0)))))
    faces(Q, w)
@part
def table(): purlins([-2.9, -.9, .9, 2.9]); [module(i) for i in range(6)]
@part
def table_a(): purlins([-2.9]); module(0, 1); module(1, 1)
@part
def table_b(): purlins([-.9]); module(2, 1); module(3, 1)
@part
def table_c(): purlins([2.9]); module(4, 1); module(5, 1)
# from 44 m on. The gaps between the modules, the edge, the posts and the rod are what one still sees from there
CELLC = '#19325f'
def far_(near):
    y = 2.258; X, Z = 1.75, 3.64; fr = S_('iron', ALU); e = .034
    if near:
        slab((3.5, .05, 7.28), (0, 2.235, 0), S_('iron', '#aeaca3'), skip='u'); faces([([(-X, y, -Z), (X, y, -Z), (X, y, Z), (-X, y, Z)], (0, 1, 0))], S_('cell', CELLC)); faces([([(-X, y + .004, z - e), (X, y + .004, z - e), (X, y + .004, z + e), (-X, y + .004, z + e)], (0, 1, 0)) for z in [v + .61 for v in ZM[:-1]] + [-Z + e / 2, Z - e / 2]] , fr)
        for z in (-2.4, 2.4): pipe([(0, -.1, z), (0, 2.0, z)], .085, IR(GALV), 3)
        pipe([(0, 2.13, -3.6), (0, 2.13, 3.6)], .075, IR('#a7a69f'), 3); pipe([(0, .56, -2.34), (0, .56, 2.34)], .045, IR('#8e8a80'), 3)
    else:
        faces([([(-X, y, -Z), (X, y, -Z), (X, y, Z), (-X, y, Z)], (0, 1, 0))], S_('cell', '#1d3661')); faces([([(-X, 2.21, -Z), (X, 2.21, -Z), (X, 2.21, Z), (-X, 2.21, Z)], (0, -1, 0))], S_('iron', '#aeaca3'))
        for z in (-2.4, 2.4): pipe([(0, 2.1, z), (0, -.1, z)][::-1], [.11, .05], IR(GALV), 3, tip=True)
@part
def panelfar(): far_(1)
@part
def panel_lo(): far_(0)


# ------------------------------------------------------------------ one that came down long ago: a single long module with its frame bent, on the stump of its post
DT = turned((11.5, 0, 13.7)); DP = lambda p: DT((p[0], p[1] + .10 * (p[0] / 1.7) ** 2 * (p[0] < 0) - .05 * max(0, p[0]) ** 2 + .03 * p[2] * p[0], p[2])) + v3((0, .36, 0))
def dead(x0, x1, crack=0):
    X = [x for x in (-1.70, -.9, -.1, .7, 1.70) if x0 <= x <= x1]; Z = .58; fr = S_('iron', '#99978e'); gl = S_('cell', lambda p, n: mix('#1a2c48', '#575b5c', .35 + .6 * noise(p[0] * 2, p[2] * 2))); up = DT((0, 1, 0))
    for a, b in zip(X, X[1:]):
        faces([([DP((a, .03, -Z + .035)), DP((b, .03, -Z + .035)), DP((b, .03, Z - .035)), DP((a, .03, Z - .035))], up)], gl)
        faces([([DP((a, -.03, -Z)), DP((b, -.03, -Z)), DP((b, -.03, Z)), DP((a, -.03, Z))], -up)] + [([DP((a, .04, s * Z)), DP((b, .04, s * Z)), DP((b, .04, s * (Z - .035))), DP((a, .04, s * (Z - .035)))], up) for s in (-1, 1)] + [([DP((a, -.03, s * Z)), DP((b, -.03, s * Z)), DP((b, .04, s * Z)), DP((a, .04, s * Z))], DT((0, 0, s))) for s in (-1, 1)], fr)
    for x, s in ((-1.70, -1), (1.70, 1)):
        if x in X: faces([([DP((x, -.03, -Z)), DP((x, -.03, Z)), DP((x, .04, Z)), DP((x, .04, -Z))], DT((s, 0, 0))), ([DP((x, .041, -Z)), DP((x, .041, Z)), DP((x - s * .035, .041, Z)), DP((x - s * .035, .041, -Z))], up)], fr)
    if crack: cracks((.35, .030, -.12), 1.66, .54, 0, 21, 12, DP, .006)
@part
def dead_a(): dead(-1.70, -.1)
@part
def dead_b(): dead(-.1, 1.70)
@part
def dead_x(): cracks((.35, .030, -.12), 1.66, .54, 0, 21, 12, DP, .006)
@part
def dead_post():                                                        # the post it fell from, bent over, and the beam that came down with it
    m = S_('iron', lambda p, n: mix('#8f8b82', '#5b4636', .3 + .5 * noise(p[0] * 5, p[1] * 5 + p[2]))); top = DP((.86, -.03, .1)); pipe([(.98, -.25, .18), (.97, .22, .16), top - v3((0, .055, 0))], [.065, .065, .055], m, 6, .04, caps='z'); pipe([(-1.25, .035, .95), (-.2, .05, .86), (.62, .17, .80)], [.045, .045, .045], m, 4, caps='az')
@part
def dead_lo():
    Z = .58; up = DT((0, 1, 0)); X = (-1.7, 0, 1.7)
    for a, b in zip(X, X[1:]): faces([([DP((a, .04, -Z)), DP((b, .04, -Z)), DP((b, .04, Z)), DP((a, .04, Z))], up)], S_('cell', '#3c4a58')); faces([([DP((a, -.03, -Z)), DP((b, -.03, -Z)), DP((b, -.03, Z)), DP((a, -.03, Z))], -up)] + [([DP((a, -.03, s * Z)), DP((b, -.03, s * Z)), DP((b, .04, s * Z)), DP((a, .04, s * Z))], DT((0, 0, s))) for s in (-1, 1)], S_('iron', '#99978e'))
    pipe([(.98, -.2, .18), DP((.86, -.03, .1))], .07, S_('iron', '#756a5c'), 3)


# ------------------------------------------------------------------ the fence: 4 m from post to post, z 0 to 4. Stretched a little in z, so nothing round along it
PO = lambda a=0: S_('wood', lambda p, n: mix('#5f594f', '#aaa494', .1 + p[1] * .45 + .2 * noise(p[0] * 30 + a, p[1] * 4)))
WY = (.34, .76, 1.16, 1.52); WI = lambda: S_('iron', '#8b8a84'); POSTCUT = .62
def line(pts, r=.0065): pipe(pts, r, WI(), 3)
def barbs(y, z0, z1, n, dy=0):
    for i in range(n): z = z0 + (i + .5) / n * (z1 - z0); a = 2.1 * i; c = v3((.058, y, z)); d = v3((cos(a), sin(a), .35)) * .030; e = v3((-sin(a), cos(a), 0)) * .006; faces([([c - d - e, c + d, c - d + e], k * np.cross(d, e)) for k in (1, -1)], WI())
@part
def fpost_lo(): slab((.11, POSTCUT + .30, .11), (0, POSTCUT / 2 - .15, 0), PO(), skip='du')
@part
def fpost_hi():
    m = PO(); h = .055; y0, y1, yt = POSTCUT, 1.66, 1.72; faces([([(-h, y0, s * h), (h, y0, s * h), (h, y1, s * h), (-h, y1, s * h)], (0, 0, s)) for s in (-1, 1)] + [([(s * h, y0, -h), (s * h, y0, h), (s * h, y1, h), (s * h, y1, -h)], (s, 0, 0)) for s in (-1, 1)] + [([(-h, y1, -h), (-h, y1, h), (0, yt, h * .4), (0, yt, -h * .4)], (-.8, .7, 0)), ([(h, y1, -h), (h, y1, h), (0, yt, h * .4), (0, yt, -h * .4)], (.8, .7, 0))] + [([(-h, y1, s * h), (h, y1, s * h), (0, yt, s * h * .4)], (0, .6, s)) for s in (-1, 1)], m)
    for y in WY[1:]: slab((.012, .03, .034), (.058, y, 0), WI(), skip='l')
@part
def fpost_lo_b(): splint((0, POSTCUT - .01, 0), (0, 1, 0), .070, .24, S_('wood', LIGHT), 4, 3)
@part
def fpost_hi_b(): splint((0, POSTCUT + .01, 0), (0, -1, 0), .070, .16, S_('wood', LIGHT), 4, 8)
@part
def fend(): slab((.07, 1.85, .07), (0, .69, 3.985), PO(3), skip='d')      # stands inside the next post; where there is none, it ends the fence
@part
def wires():
    for y in WY[:3]: line([(.058, y, 0), (.058, y, 4)])
    line([(.058, WY[3], 0), (.058, WY[3] - .05, 1.35), (.058, WY[3] - .05, 2.65), (.058, WY[3], 4)]); barbs(WY[2], 0, 4, 9); barbs(WY[3] - .04, .5, 3.5, 8)
    for z in (1.36, 2.64): pipe([(.066, .28, z), (.064, 1.50, z)], .008, S_('iron', '#77736b'), 3)
def coil(y0, seed, a, b):                                               # torn off and sprung back
    P = []; n = 15
    for i in range(n + 1): t = i / n; r = .30 * sin(t * PI) ** .7; P.append((.10 + r * cos(t * 9 + seed), max(.03, y0 + r * sin(t * 9 + seed)), lerp(a, b, t)))
    pipe(P, .0075, WI(), 3, caps='az')
@part
def wire_a(): coil(1.1, 1, .2, 2.2); coil(.8, 2.4, .1, 1.7)
@part
def wire_b(): coil(.7, 4, 1.9, 3.9); coil(1.2, 5.5, 2.3, 3.9); pipe([(.066, .28, 2.64), (.10, .9, 2.66), (.064, 1.50, 2.64)], .010, S_('iron', '#77736b'), 3)
@part
def fence_lo():
    pipe([(0, -.2, 0), (0, 1.68, 0)], .07, S_('wood', lambda p, n: mix('#5f594f', '#aaa494', p[1] * .6)), 3, caps='z'); faces([([(.058, y - .008, 0), (.058, y - .008, 4), (.058, y + .008, 4), (.058, y + .008, 0)], (k, .2, 0)) for y in (WY[1], WY[3]) for k in (1, -1)], WI())


# ------------------------------------------------------------------ the cabinet of a row of tables, and the transformer
PC = lambda p, n: mix('#8c8779', '#ccc5ae', p[1] + .35 + .15 * n[1])
def frame_(w, h, d, y, mat, skip='', t=.03): slab((w, h, d), (0, y, 0), mat, skip=skip)
@part
def cab_base():
    m = S_('concrete', '#9a9385'); mesh([(sx * (.43 - e), y, sz * (.33 - e)) for y, e in ((-.14, 0), (.03, 0), (.055, .025)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[k * 4 + i, (k + 1) * 4 + i, (k + 1) * 4 + (i + 1) % 4, k * 4 + (i + 1) % 4] for k in (0, 1) for i in range(4)] + [[8, 11, 10, 9]], m, 30)
    pipe([(.24, .30, .285), (.24, .08, .30), (.27, .00, .42), (.45, -.06, .62)], .030, S_('plain', '#2f2a27'), 6)
@part
def cab_body():
    p = S_('paint', PC); slab((.70, .90, .48), (0, .50, 0), p, skip='fd'); slab((.64, .84, .02), (0, .50, -.20), S_('paint', '#5d5a50'), skip='lrdub')
    faces([([(s * .32, .08, -.2), (s * .32, .08, .24), (s * .32, .92, .24), (s * .32, .92, -.2)], (-s, 0, 0)) for s in (-1, 1)], S_('paint', '#6b675b')); faces([([(-.35, .06, .24), (.35, .06, .24), (.35, .10, .24), (-.35, .10, .24)], (0, 0, 1)), ([(-.35, .90, .24), (.35, .90, .24), (.35, .95, .24), (-.35, .95, .24)], (0, 0, 1))] + [([(s * .35, .1, .24), (s * .32, .1, .24), (s * .32, .9, .24), (s * .35, .9, .24)], (0, 0, 1)) for s in (-1, 1)], p)
@part
def cab_in():                                                           # only seen when the doors are gone
    g_ = S_('glaze', '#8f7a5a'); d = S_('plain', '#2b2826'); [slab((.13, .17, .07), (x, .70, -.15), d) for x in (-.18, 0, .18)]; slab((.50, .05, .04), (0, .47, -.17), g_); [pipe([(x, .60, -.13), (x * 1.2, .52, -.09), (x * .7, .44, -.13)], .010, S_('plain', c), 4) for x, c in ((-.18, '#7c2f26'), (0, '#2f2a27'), (.18, '#43503a'))]; slab((.20, .18, .08), (.05, .25, -.15), S_('paint', '#8f8a78'))
def door_(x0, x1, hand):
    p = S_('paint', PC); slab((x1 - x0 - .01, .80, .022), ((x0 + x1) / 2, .50, .252), p); m = (x0 + x1) / 2; q = 1 if hand > 0 else -1
    for i in range(4): y = .24 + i * .045; faces([([(m - .11, y, .264), (m + .11, y, .264), (m + .11, y + .032, .280), (m - .11, y + .032, .280)], (0, -.3, 1)), ([(m - .11, y + .032, .264), (m + .11, y + .032, .264), (m + .11, y + .032, .280), (m - .11, y + .032, .280)], (0, 1, 0))], p)
    for y in (.20, .80): pipe([(x0 + .02 if hand > 0 else x1 - .02, y - .04, .270), (x0 + .02 if hand > 0 else x1 - .02, y + .04, .270)], .012, S_('iron', '#77736b'), 5, caps='z')
@part
def cab_door_l(): door_(-.325, 0, 1)
@part
def cab_door_r(): door_(0, .325, -1); pipe([(.035, .45, .275), (.035, .45, .305), (.035, .58, .305)], .010, S_('iron', '#8f8a80'), 5, caps='z'); slab((.05, .05, .02), (.20, .74, .272), S_('glaze', '#d9482f'))
@part
def cab_roof():
    mesh([(sx * (.395 - e), y, sz * (.30 - e) + .01) for y, e in ((.945, 0), (.975, 0), (1.03, .16)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[k * 4 + i, (k + 1) * 4 + i, (k + 1) * 4 + (i + 1) % 4, k * 4 + (i + 1) % 4] for k in (0, 1) for i in range(4)] + [[8, 11, 10, 9], [0, 1, 2, 3]], S_('paint', '#b9b29c'), 30)
@part
def cab_lo(): slab((.84, .18, .64), (0, -.04, 0), S_('concrete', '#9a9385'), skip='d'); slab((.70, .9, .49), (0, .50, 0), S_('paint', PC), skip='du'); slab((.79, .06, .60), (0, .98, .01), S_('paint', '#b9b29c'), skip='d')


TP = lambda p, n: mix('#626d60', '#a7b09d', .40 + p[1] * .25 + n[1] * .2)
@part
def transformer():
    p = S_('paint', TP); c = S_('concrete', '#8d897e'); i = S_('iron', '#77746b'); slab((1.74, .30, 1.34), (0, 0, 0), c, skip='d')
    for z in (-.34, .34): slab((1.30, .09, .10), (0, .195, z), i, skip='d')
    x, z, e = .66, .40, .07; ring_ = [(-x + e, -z), (x - e, -z), (x, -z + e), (x, z - e), (x - e, z), (-x + e, z), (-x, z - e), (-x, -z + e)]; mesh([(a, y, b) for y in (.24, 1.36) for a, b in ring_], [[j, 8 + j, 8 + (j + 1) % 8, (j + 1) % 8] for j in range(8)], p, 30)
    mesh([(a * k, y, b * k2) for y, k, k2 in ((1.36, 1.06, 1.09), (1.41, 1.06, 1.09), (1.44, .98, .98)) for a, b in ring_], [[q * 8 + j, (q + 1) * 8 + j, (q + 1) * 8 + (j + 1) % 8, q * 8 + (j + 1) % 8] for q in (0, 1) for j in range(8)] + [[16 + j for j in range(8)][::-1], list(range(8))], p, 30)
    for s in (-1, 1):                                                   # ribs that cool it, a pipe above and below
        for j in range(8): a = -.49 + j * .14; slab((.026, .86, .20), (a, .80, s * .53), p, skip='f' if s < 0 else 'b')
        for y in (.50, 1.12): slab((1.06, .05, .05), (0, y, s * .44), p, skip='f' if s < 0 else 'b')
    for a in (-.40, -.05, .30):                                         # porcelain in three skirts
        n = 7; pr = [(.085, 1.43), (.055, 1.48), (.098, 1.53), (.048, 1.57), (.085, 1.62), (.032, 1.73)]; mesh([(a + cos(j / n * TAU) * r, y, sin(j / n * TAU) * r) for r, y in pr for j in range(n)], [[k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n] for k in range(len(pr) - 1) for j in range(n)], S_('glaze', '#7d4a33'), 50); pipe([(a, 1.73, 0), (a, 1.90, 0)], .020, S_('iron', '#b0a894'), 5, caps='z')
    pipe([(.52, 1.56, -.30), (.52, 1.56, .34)], .125, p, 9, caps='az'); [slab((.10, .14, .05), (.52, 1.46, q), i, skip='du') for q in (-.18, .22)]; pipe([(.52, 1.45, .02), (.52, 1.42, .02)], .03, i, 5)      # the drum with the oil
    pipe([(-.67, .36, .1), (-.74, .36, .1)], .035, i, 6, caps='z'); pipe([(-.74, .36, .1), (-.77, .36, .1)], .062, S_('paint', '#8a3b2a'), 6, caps='az'); pipe([(-.705, 1.28, -.2), (-.715, .30, -.2), (-.80, .12, -.22)], .022, S_('plain', '#2f2a27'), 4)
@part
def transformer_lo():
    p = S_('paint', TP); slab((1.74, .30, 1.34), (0, 0, 0), S_('concrete', '#8d897e'), skip='d'); slab((1.35, 1.2, .82), (0, .84, 0), p, skip='d'); [slab((1.06, .86, .20), (0, .80, s * .5), S_('paint', '#6f7a6c'), skip=('f' if s < 0 else 'b') + 'd') for s in (-1, 1)]
    for a in (-.40, -.05, .30): pipe([(a, 1.43, 0), (a, 1.88, 0)], [.09, 0], S_('glaze', '#7d4a33'), 3, tip=True)
    pipe([(.52, 1.56, -.30), (.52, 1.56, .34)], .125, p, 5, caps='az')

run('wildfarm')
if os.environ.get('ANCH'): json.dump({k: [[i] + [round(float(v), 2) for v in (*p, *d)] for i, p, d in l] for k, l in ANCH.items()}, open(os.environ['ANCH'], 'w'))
