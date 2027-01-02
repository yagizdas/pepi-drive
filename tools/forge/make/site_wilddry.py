"""What grows and lies in the scrub and the canyon: rocks worn by wind, the cactus and what it breaks into, twigs for the bushes, the drip stand (src/art/wild/dry.js puts them together)

Rocks are cut out of a field of numbers (below 0: stone): joints, layers, cracks. Then as many triangles are taken away as they may have; the far version is the same stone with still fewer.
A cactus says on a second part, <name>_uv, where its ribs run: x = rib / 10, y = metres along it, corner by corner in the same order.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
KEEP = []
def paint(f, kind): KEEP.append(f); return K.M('plain', f, kind)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))

# ------------------------------------------------------------------ stone
TAB = np.random.RandomState(7).rand(32, 32, 32)
def noise(x, y, z, s=0):                                                # -1 .. 1
    x, y, z = (np.asarray(a, float) + s * o for a, o in ((x, 7.31), (y, 3.77), (z, 5.13))); i, j, k = (np.floor(a).astype(int) for a in (x, y, z)); f, g_, h = x - i, y - j, z - k; f, g_, h = (a * a * (3 - 2 * a) for a in (f, g_, h)); q = lambda a, b, c: TAB[(i + a) & 31, (j + b) & 31, (k + c) & 31]
    r = lambda c: (q(0, 0, c) * (1 - f) + q(1, 0, c) * f) * (1 - g_) + (q(0, 1, c) * (1 - f) + q(1, 1, c) * f) * g_
    return (r(0) * (1 - h) + r(1) * h) * 2 - 1
def smax(a, b, k=.05): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def smin(a, b, k=.05): return -smax(-a, -b, k)
def turned(X, Y, Z, at_=(0, 0, 0), ry=0, rx=0, rz=0):                   # the same point seen from a stone that lies at at_ and is turned
    x, y, z = X - at_[0], Y - at_[1], Z - at_[2]; c, s = cos(math.radians(ry)), sin(math.radians(ry)); x, z = x * c - z * s, x * s + z * c; c, s = cos(math.radians(rx)), sin(math.radians(rx)); y, z = y * c + z * s, -y * s + z * c; c, s = cos(math.radians(rz)), sin(math.radians(rz)); return x * c + y * s, -x * s + y * c, z
def block(x, y, z, size, seed, cuts=7, k=.07, lo=.62, hi=.95, up=.9):
    """a piece that came out of a bed along its joints: a box with its corners knocked off"""
    a, b, c = (v / 2 for v in size); r = np.random.RandomState(seed); d = smax(smax(np.abs(x) - a, np.abs(y) - b, k), np.abs(z) - c, k)
    for i in range(cuts): t = (i + r.rand() * .8) / cuts * TAU; e = r.rand() * (up + .35) - .35; n = unit(v3((cos(t) / a, e / b, sin(t) / c))); m = lo + (hi - lo) * r.rand(); far = abs(n[0]) * a + abs(n[1]) * b + abs(n[2]) * c; d = smax(d, x * n[0] + y * n[1] + z * n[2] - far * m, k)
    return d
def solid_(f, lo, hi, step):
    """the skin of f < 0 between lo and hi: one corner in every cell it runs through"""
    ax = [np.arange(a - step, b + step * 2, step) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); D = f(X, Y, Z); D[:, :, [0, -1]] = D[:, [0, -1], :] = D[[0, -1], :, :] = 1.; n = D.shape; S = D < 0
    S_ = [S[a:n[0] - 1 + a, b:n[1] - 1 + b, c:n[2] - 1 + c] for a in (0, 1) for b in (0, 1) for c in (0, 1)]; cnt = sum(s.astype(int) for s in S_); act = (cnt > 0) & (cnt < 8); ID = np.full(act.shape, -1); ID[act] = np.arange(act.sum()); W = np.zeros((act.sum(), 3)); N = np.zeros(act.sum()); base = np.argwhere(act)
    C = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    for p in C:
        for e in range(3):
            if p[e]: continue
            q = list(p); q[e] = 1; da = D[tuple((base + p).T)]; db = D[tuple((base + q).T)]; on = (da < 0) != (db < 0); t = np.where(on, da / np.where(on, da - db, 1), 0); w = base + np.array(p, float); w[:, e] += t; W[on] += w[on]; N[on] += 1
    V = np.array([a[0] for a in ax]) + W / N[:, None] * step; F_ = []
    for e in range(3):
        u, v = (e + 1) % 3, (e + 2) % 3; A = np.take(S, range(n[e] - 1), e); B = np.take(S, range(1, n[e]), e); at__ = np.argwhere(A != B); at__ = at__[(at__[:, u] > 0) & (at__[:, v] > 0) & (at__[:, u] < n[u] - 1) & (at__[:, v] < n[v] - 1)]; inn = A[tuple(at__.T)]; du = np.eye(3, dtype=int)[u]; dv = np.eye(3, dtype=int)[v]
        q = np.stack([ID[tuple((at__ - o).T)] for o in (du + dv, dv, 0 * du, du)], 1); q[~inn] = q[~inn][:, ::-1]; F_.append(q)
    return V, np.concatenate(F_)
def stone(f, lo, hi, step, floor_, counts, colour, kind, parts, sharp=34, s=1.):
    """writes parts[i] with about counts[i] triangles. What lies lower than floor_ is not there; s: how much smaller it is written than it is"""
    for name, n in zip(parts, counts):
        V, Q = solid_(f, lo, hi, step * (1 if n > 90 else 2.5)); low = V[:, 1] < floor_; Q = Q[~low[Q].all(1)]; V[low, 1] = floor_; used = np.unique(Q); rank = np.full(len(V), -1); rank[used] = np.arange(len(used)); V, Q = V[used], rank[Q]
        me = bpy.data.meshes.new('r'); me.from_pydata([K.g(tuple(float(a) for a in v)) for v in V], [], Q.tolist()); me.update(); o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o)
        have = sum(len(p.vertices) - 2 for p in me.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / have); m.use_collapse_triangulate = True; K.apply(o); me = o.data
        v = [(p.co.x, p.co.z, -p.co.y) for p in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
        T_ = np.array([t for t in fs if len(t) == 3]); P = np.array(v); nn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); a = np.linalg.norm(nn, axis=1); ok = a > 1e-7; T_, nn, a = T_[ok], nn[ok], a[ok]; u = nn / a[:, None]
        by = {}
        for i, t in enumerate(T_):
            for q in t: by.setdefault(int(q), []).append(i)
        lim = cos(math.radians(sharp if n > 90 else 50)); NN = [unit(sum(nn[j] for j in by[int(q)] if u[j].dot(u[i]) > lim)) for i, t in enumerate(T_) for q in t]; PP = P[T_].reshape(-1, 3); key = {}
        C = lambda p, nr: colour(p / s, nr)
        with at(part=name, name='-'): K._raw(PP * s, NN, np.arange(len(PP)), paint(C, kind))


def stone_lo(f, name, levels, n, colour, kind, s=1., a0=0., mid=(0, 0)):
    """the same stone from afar: rings of n corners at these heights, each as far out as the stone goes there, and its top"""
    rs = np.arange(.02, 3.4, .02); V = []; ca = [0, 0]
    for y in levels:
        X, Z = np.meshgrid(np.arange(-3.2, 3.2, .06), np.arange(-3.2, 3.2, .06)); inn = f(X, np.full(X.shape, y), Z) < 0; c = (X[inn].mean(), Z[inn].mean()) if inn.any() else ca; ca = c
        for j in range(n):
            best = .05
            for e in (0,): a = a0 + (j + e) / n * TAU; d = f(c[0] + cos(a) * rs, np.full(rs.shape, y), c[1] + sin(a) * rs); r = rs[d < 0].max() if (d < 0).any() else .05; best = max(best, r) if e else max(best, r)
            a = a0 + j / n * TAU; V.append(v3((c[0] + cos(a) * best * 1.04, y, c[1] + sin(a) * best * 1.04)))
    ys = np.arange(levels[-1], levels[-1] + 1.5, .02); d = f(np.full(ys.shape, ca[0]), ys, np.full(ys.shape, ca[1])); V.append(v3((ca[0], ys[d < 0].max() if (d < 0).any() else levels[-1], ca[1]))); m = len(levels)
    T_ = [q for i in range(m - 1) for j in range(n) for q in ((i * n + j, i * n + n + j, i * n + n + (j + 1) % n), (i * n + j, i * n + n + (j + 1) % n, i * n + (j + 1) % n))] + [((m - 1) * n + j, len(V) - 1, (m - 1) * n + (j + 1) % n) for j in range(n)]; P = np.array(V); T_ = np.array(T_); nn = np.cross(P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]); u = [unit(q) for q in nn]; by = {}
    for i, t in enumerate(T_):
        for q in t: by.setdefault(int(q), []).append(i)
    NN = [unit(sum(nn[j] for j in by[int(q)] if u[j].dot(u[i]) > .6)) for i, t in enumerate(T_) for q in t]; PP = P[T_].reshape(-1, 3)
    with at(part=name, name='-'): K._raw(PP * s, NN, np.arange(len(PP)), paint(lambda p, q: colour(p / s, q), kind))


def scrubrock(seed, dark='#77604a', light='#cbb08c', H=1.3):
    def c(p, n):
        k = .34 + p[1] / H * .30 + n[1] * .26 + float(noise(p[0] * 1.3, p[1] * 1.3, p[2] * 1.3, seed)) * .22; q = mix(dark, light, k); return mix(q, '#8e5f38', .55 * smooth(.15, .6, float(noise(p[0] * .8, p[1] * 1.9, p[2] * .8, seed + 9))) * (1 - max(0, n[1]) * .6))      # rust runs down where water does
    return c
def redrock_(seed, H, dark='#84391f', light='#e2a073'):
    def c(p, n):
        b = float(noise(1.7, p[1] * 2.1 / H * 1.6, .3, seed)); k = .36 + n[1] * .32 + p[1] / H * .10 + b * .24 + float(noise(p[0] * .9, p[1] * .9, p[2] * .9, seed + 4)) * .16; return mix(mix(dark, light, k), '#edc69c', .5 * smooth(.35, .6, float(noise(4.3, p[1] * 3.2 / H * 1.3, .9, seed + 2))) * (1 - abs(n[1])))
    return c


def boulder_(X, Y, Z, far=False):                                                  # split by frost: the slab on its side has come away
    w = .05 * noise(X * 1.7, Y * 1.7, Z * 1.7, 1); x, y, z = turned(X, Y, Z, (-.10, .20, -.02), 14, 4, -5); a = block(x, y, z, (1.72, 1.62, 1.50), 5, 8, .13, .66, .92) + w + .025 * noise(x * 5, y * 5, z * 5, 2) * (not far)
    if far: x, y, z = turned(X, Y, Z, (.92, .02, .26), -24, 0, -17); return smin(a, block(x, y, z, (.34, 1.22, 1.05), 8, 6, .08, .62, .9), .12)
    a = np.maximum(a, -(np.abs(z * .8 - x * .25 + .16 + .05 * noise(y * 2, x * 2, 0, 3)) + .25 - .42 * smoothA(-.1, .75, y)) * 1.0)           # a crack from above, closing downwards
    x, y, z = turned(X, Y, Z, (.92, .02, .26), -24, 0, -17); b = block(x, y, z, (.34, 1.22, 1.05), 8, 6, .08, .62, .9) + w * .7 + .02 * noise(x * 6, y * 6, z * 6, 4)
    x, y, z = turned(X, Y, Z, (.58, -.06, .92), 40, 12, 8); c = block(x, y, z, (.46, .34, .36), 3, 6, .05) + .02 * noise(x * 7, y * 7, z * 7, 5); x, y, z = turned(X, Y, Z, (-.92, -.05, .66), 70, -8, 14); d = block(x, y, z, (.38, .26, .30), 4, 6, .05)
    return np.minimum(np.minimum(a, b), np.minimum(c, d))
def smoothA(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
@part
def rocks():
    stone(boulder_, (-1.25, -.72, -1.1), (1.35, 1.2, 1.25), .045, -.66, (420,), scrubrock(3), 'rock', ('boulder',)); stone_lo(lambda *p: boulder_(*p, True), 'boulder_lo', [-.6, .15, .74, .96], 7, scrubrock(3), 'rock', a0=.3)
def slab_(X, Y, Z, far=False):                                                     # two layers of one bed; the upper one has slid
    w = .035 * noise(X * 1.5, Y * 2, Z * 1.5, 11); x, y, z = turned(X, Y, Z, (.02, -.02, .02), 6, 2, 3); e = .05 * noise(x * 1.2, y * 7, z * 1.2, 15); a = block(x, y, z, (2.78, .74, 1.92), 21, 9, .06, .68, .95, .25) + w + e
    x, y, z = turned(X, Y, Z, (.34, .42, -.10), 17, -2, 5); b = block(x, y, z, (1.95, .24, 1.34), 27, 8, .035, .66, .93, .2) + w + .03 * noise(x * 3, y * 6, z * 3, 12)
    if far: return smin(a, b, .05)
    x, y, z = turned(X, Y, Z, (-1.0, .06, .98), 52, 24, 6); c = block(x, y, z, (.74, .17, .52), 29, 6, .03, .62, .9, .2)
    return np.minimum(np.minimum(a, b), c)
def redrock_f(X, Y, Z, far=False):                                                 # sandstone: hard and soft layers, blown out on one side
    r = noise(.3 + X * .45, Y * 2.1, .7 + Z * .45, 38) * .10 + noise(.9 + X * .2, Y * 5.5, .2 + Z * .2, 32) * .05; w = .09 * noise(X * 1.1, Y * .7, Z * 1.1, 33) + .025 * noise(X * 4, Y * 4, Z * 4, 34)
    x, y, z = turned(X, Y, Z, (-.56, .20, -.16), 9, 3, -4); a = block(x, y, z, (1.80, 2.86, 1.86), 42, 9, .12, .60, .86, 1.2) - r + w * 1.3; x, y, z = turned(X, Y, Z, (.46, -.10, .06), -16, -5, -11); a = np.minimum(a, block(x, y, z, (1.72, 1.92, 2.06), 48, 8, .11, .64, .90, .9) - r * .8 + w)
    if far: return a
    a = np.maximum(a, -(np.sqrt(((x - .75) / 1.1) ** 2 + ((y - .12) / .46) ** 2 + ((z - 1.18) / .58) ** 2) - 1) * .5); a = np.maximum(a, .10 - np.abs(x * .9 + z * .35 + .42 + .08 * noise(y, z, 0, 36)) - .30 * smoothA(1.3, .2, y))
    x, y, z = turned(X, Y, Z, (1.28, -.12, .62), 28, 14, -11); b = block(x, y, z, (.98, .86, .84), 45, 7, .07) + w * .5 - r * .4; x, y, z = turned(X, Y, Z, (-.42, -.40, -.98), 12, -8, 9); c = block(x, y, z, (1.45, 1.06, .78), 46, 7, .08) + w - r * .5
    return np.minimum(np.minimum(a, b), c)
def redslab_f(X, Y, Z):                                                 # a bed that stands out like stairs
    d = np.full(X.shape, 9.)
    for i, (y0, y1, a, c, dx, dz) in enumerate(((-.9, .02, 2.30, 1.24, -.04, .02), (-.5, .15, 2.02, 1.02, .02, -.02), (.12, .40, 2.06, 1.10, .16, -.08), (.3, .52, 1.52, .84, .30, -.10), (.50, .84, 1.60, .90, .40, -.14), (.7, .92, 1.0, .58, .56, -.10), (.90, 1.10, 1.05, .62, .62, -.06))):
        x, y, z = turned(X, Y, Z, (dx, 0, dz), 3 * i - 6, 1.2, 2.6); t = np.arctan2(z / c, x / a); o = 1 + .24 * noise(np.cos(t) * 1.1, i // 2 * 1.7, np.sin(t) * 1.1, 52) + .13 * noise(np.cos(t) * 2.9, i * .9, np.sin(t) * 2.9, 53) + .04 * noise(np.cos(t) * 8, i, np.sin(t) * 8, 54)
        d = np.minimum(d, smax((np.hypot(x / a, z / c) - o) * c * .9, np.maximum(y - y1 - .05 * noise(x * 1.5, i, z * 1.5, 55), y0 - y), .05) + .018 * noise(x * 5, y * 5, z * 5, 57))
    x, y, z = turned(X, Y, Z, (-1.62, .18, .98), 33, 22, 5); return np.minimum(d, block(x, y, z, (.92, .26, .66), 59, 6, .04, .62, .9, .2))
def hoodoo_f(X, Y, Z, far=False):                                                  # a chimney of soft stone under a lid of hard stone, a lower one leans on it
    cx = .28 * np.sin(Y * .42) ; cz = .22 * np.cos(Y * .55) - .1; x, z = X - cx, Z - cz; a = np.arctan2(z, x); R = np.hypot(x, z)
    rad = np.interp(Y, [-1, 0, .9, 1.5, 2.6, 4.2, 5.6, 6.9, 7.7, 8.0], [2.45, 2.2, 1.78, 1.62, 1.55, 1.34, 1.24, 1.16, .96, 1.02]); rad = rad + .17 * noise(.4, Y * 1.25, .6, 61) + .09 * noise(.4, Y * 3.1, .6, 62)
    rad = rad * (1 + .13 * np.cos(a * 4 + .6 * np.sin(Y * .7)) * smoothA(.2, 2, Y)) + .20 * noise(np.cos(a) * 1.5, Y * .5, np.sin(a) * 1.5, 63) + .05 * noise(X * 3, Y * 3, Z * 3, 64); d = np.maximum((R - rad) * .8, Y - 8.15)
    x, y, z = turned(X, Y, Z, (.10, 8.72, -.24), 21, 3, -5); lid = block(x, y, z, (4.3, 1.42, 3.7), 66, 10, .14, .66, .90, 1.0) + .20 * noise(x * .8, y * .8, z * .8, 67) - .06 * noise(.2, y * 4, .3, 68) + .03 * noise(x * 4, y * 4, z * 4, 69); d = np.minimum(d, lid)
    x, y, z = turned(X, Y, Z, (.16, 9.30, -.28), 50, 0, 4); d = np.minimum(d, block(x, y, z, (3.0, .92, 2.5), 71, 8, .10, .62, .88, .9) + .10 * noise(x * 2, y * 2, z * 2, 72))
    q = np.hypot(X + 1.85 + .10 * np.sin(Y), Z - .62 - .07 * np.cos(Y * 1.3)); r2 = np.interp(Y, [-1, 0, 1.2, 2.8, 4.1, 4.75, 5.05], [1.25, 1.06, .82, .70, .54, .46, .18]) + .10 * noise(.7, Y * 2.1, .1, 74) + .10 * noise(X * 1.3, Y * .6, Z * 1.3, 75); d = np.minimum(d, np.maximum((q - r2) * .8, Y - 5.0))
    if far: return d
    for i, (px, pz, s, t) in enumerate(((2.0, .75, .95, 20), (1.15, -1.95, .8, 50), (-.55, 2.05, .9, 75), (-2.25, -.85, .6, 10))): x, y, z = turned(X, Y, Z, (px, -.02, pz), t, 9, -8 + 5 * i); d = np.minimum(d, block(x, y, z, (s * 1.15, s * .72, s * .9), 77 + i, 6, .06) + .03 * noise(x * 3, y * 3, z * 3, 78))
    return d
@part
def rocks2():
    stone(slab_, (-1.6, -.52, -1.25), (1.6, .75, 1.45), .042, -.46, (340,), scrubrock(5, H=.8), 'rock', ('slab',)); stone_lo(lambda *p: slab_(*p, True), 'slab_lo', [-.44, .22, .44], 8, scrubrock(5, H=.8), 'rock', a0=.35)
    stone(redrock_f, (-1.65, -1.06, -1.55), (1.95, 1.75, 1.55), .062, -1.0, (480,), redrock_(6, 1.6), 'sand', ('redrock',)); stone_lo(lambda *p: redrock_f(*p, True), 'redrock_lo', [-.95, .1, .68, 1.0, 1.42], 6, redrock_(6, 1.6), 'sand', a0=.5)
    stone(redslab_f, (-2.5, -.56, -1.4), (2.5, 1.2, 1.6), .055, -.5, (520,), redrock_(8, 1.1), 'sand', ('redslab',)); stone_lo(redslab_f, 'redslab_lo', [-.48, .12, .42, .88], 8, redrock_(8, 1.1), 'sand', a0=.2)
    stone(hoodoo_f, (-3.4, -.82, -3.1), (3.3, 9.95, 3.1), .125, -.75, (1180,), redrock_(10, 8.5, '#8e4127'), 'sand', ('hoodoo',), s=.5); stone_lo(lambda *p: hoodoo_f(*p, True), 'hoodoo_lo', [-.7, 1.6, 4.9, 7.8, 8.25, 9.2], 6, redrock_(10, 8.5, '#8e4127'), 'sand', s=.5, a0=.4)


# small stones, a few corners each: [(x, z, length, height, width, yaw, corners), ...]. Their undersides are not there
def chip(x, z, l, h, w, yaw, n, seed, tilt=0., deep=.04):
    r = np.random.RandomState(seed); A = sorted((i + .7 * r.rand()) / n * TAU for i in range(n)); k = lambda a, s, y, sh: v3((cos(a) * l / 2 * s + sh, y, sin(a) * w / 2 * s)); c, s_ = cos(math.radians(yaw)), sin(math.radians(yaw))
    top = [k(a, .52 + .24 * r.rand(), h * (.80 + .25 * r.rand()), l * .05) for a in A]; low = [k(a, .88 + .2 * r.rand(), -deep, 0) for a in A]; turn_ = lambda p: (x + p[0] * c + p[2] * s_, p[1] + tilt * p[0] * (p[1] > 0), z - p[0] * s_ + p[2] * c); V = [turn_(p) for p in low + top]
    return V, [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)] + [[n + i for i in range(n)][::-1]]
def cobbles(L, colour, kind):                                            # rounder: two rings and a top
    PP, NN = [], []
    for x, z, l, h, w, yaw, n, seed in L:
        r = np.random.RandomState(seed); c, s_ = cos(math.radians(yaw)), sin(math.radians(yaw)); q = lambda a, k, y: v3((x + cos(a) * l / 2 * k * c + sin(a) * w / 2 * k * s_, y, z - cos(a) * l / 2 * k * s_ + sin(a) * w / 2 * k * c)); A = [(i + .55 * r.rand()) / n * TAU for i in range(n)]; V = [q(a, .95, -.04) for a in A] + [q(a + .2, .92 + .2 * r.rand(), h * (.38 + .34 * r.rand())) for a in A] + [q(r.rand() * 6, .22, h)]; mid = v3((x, h * .2, z)); N = [unit((v - mid) * v3((1 / l, .8 / h, 1 / w))) for v in V]
        for i in range(n):
            k = (i + 1) % n
            for t in ((i, n + i, n + k), (i, n + k, k), (n + i, 2 * n, n + k)): f = unit(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])); PP += [V[j] for j in t]; NN += [unit(N[j] * .45 + f * .75) for j in t]
    K._raw(PP, NN, np.arange(len(PP)), paint(colour, kind))
def chips(L, colour, kind, sharp=30):
    PP, NN = [], []
    for c in L:
        V, fs = chip(*c); V = np.array(V); mid = V.mean(0); tri = [(f[0], f[i], f[i + 1]) for f in fs for i in range(1, len(f) - 1)]; n = []
        for t in tri: q = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); n.append(q)
        for i, t in enumerate(tri):
            if n[i].dot(V[list(t)].mean(0) - mid) < 0: tri[i] = t[::-1]; n[i] = -n[i]
        for i, t in enumerate(tri):
            for v in t: PP.append(V[v]); NN.append(unit(sum(n[j] for j in range(len(tri)) if v in tri[j] and unit(n[j]).dot(unit(n[i])) > cos(math.radians(sharp)))))
    K._raw(PP, NN, np.arange(len(PP)), paint(colour, kind))
@part
def pebbles(): cobbles([(.05, -.10, .44, .25, .35, 20, 6, 1), (-.44, .34, .27, .15, .21, 70, 5, 2), (.50, .30, .20, .11, .17, 130, 4, 13), (-.20, -.50, .15, .08, .12, 10, 4, 14)], lambda p, n: mix(mix('#7b6852', '#c9b795', .30 + n[1] * .42 + p[1]), '#a06a45', .5 * (p[0] < -.3)), 'rock')
RED = lambda p, n: mix('#8a3f26', '#dd9a6c', .28 + n[1] * .42 + .35 * float(noise(p[0] * 2.3, 0, p[2] * 2.3, 90)))
CH = [(-.10, .05, .98, .16, .60, 15, 7, 21, .10), (.58, -.34, .66, .12, .44, 80, 6, 22, -.14), (-.78, .46, .58, .10, .40, 130, 6, 23, .12), (.42, .62, .44, .20, .30, 40, 5, 24, .22), (-.50, -.62, .50, .09, .34, 160, 5, 25, -.1), (.98, .26, .30, .09, .22, 20, 5, 26), (-1.02, -.18, .26, .11, .20, 100, 4, 27), (.05, -.86, .24, .07, .17, 60, 4, 28)]
@part
def redchips(): chips(CH, RED, 'rock')
@part
def redchips_lo(): chips([(*c[:6], 4, *c[7:]) for c in CH[:5]], RED, 'rock')


# ------------------------------------------------------------------ the cactus
GREEN = lambda p, n: mix(mix('#526238', '#929f62', .30 + p[1] * .17 + float(noise(p[0] * 2.2, p[1] * 1.4, p[2] * 2.2, 3)) * .22), '#a3a06a', .35 * smooth(.35, .75, float(noise(p[0] * 1.3 + 4, p[1] * .8, p[2] * 1.3, 8))))
def way(P):                                                             # a smooth way through points: length -> (place, direction, side, across, half thickness)
    P = np.array(P, float); n = len(P) - 1; Q = []
    for i in range(n):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n)]
        for t in np.arange(0, 1, .05): Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    Q.append(P[n]); Q = np.array(Q); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]); T_ = np.gradient(Q[:, :3], axis=0); u = v3((0, 0, 1)); U = []
    for t in T_: t = unit(t); u = unit(u - t * u.dot(t)); U.append(u)
    U = np.array(U)
    def f(s): q = [float(np.interp(s, L, Q[:, j])) for j in range(4)]; t = unit(v3([np.interp(s, L, T_[:, j]) for j in range(3)])); u = v3([np.interp(s, L, U[:, j]) for j in range(3)]); u = unit(u - t * u.dot(t)); return v3(q[:3]), t, u, np.cross(t, u), q[3]
    return f, L[-1]
JAG = lambda j, s: .05 * float(noise(j * .9, s * 9, .5, 5)) + .035 * float(noise(j * 2.7, s * 5, .1, 6))
def stem(name, P, ribs, rows, a=None, b=None, dome=True, deep=.20):
    """ribs along the way P. rows: how far along it has corners; a, b: where it is broken off (pale and wet inside), dome: closed at its end"""
    f, L = way(P); m = ribs * 2; V, N, U, I = [], [], [], []; rows = [s for s in rows if (a is None or s > a + .07) and (b is None or s < b - .07) and s < L - .02]; R = ([(a, 1)] if a is not None else []) + [(s, 0) for s in rows] + ([(b, 1)] if b is not None else [(L, 0)])
    R = [(s, k, 1., 0.) for s, k in R]; tip = f(L)[4]
    if b is None and dome: R += [(L, 0, cos(q), sin(q)) for q in (.62, 1.12)]
    edge = {}
    for s, cut, sh, up in R:
        ring_ = []
        for j in range(m):
            p, t, u, w, r = f(clamp(s + (JAG(j, s) if cut else 0), 0, L)); crest = j % 2; an = (j / 2 + .5 * 0) / ribs * TAU; d = u * cos(an) + w * sin(an); e = w * cos(an) - u * sin(an); h = r * sh * ((1 + .035 * float(noise(j * 1.3, s * 2.2, ribs, 7))) if crest else 1 - deep * (1 if sh > .7 else .6)); q = p + d * h + t * up * tip * .98; ring_.append(q); n0 = unit(d * max(sh, .12) + t * up * .9)
            for side in ((0,) if crest else (-1, 1)): o = len(V); V.append(q); N.append(unit(n0 - e * side * .95 * (1 if sh > .7 else .6)) if side else n0); U.append((j / 2 + (ribs if side < 0 and j == 0 else 0), s + up * tip)); edge[(len(edge_rows), j, side)] = o
        edge_rows.append(ring_)
    for i in range(len(R) - 1):
        for j in range(m):
            k = (j + 1) % m; A, B = ((i, j, 1), (i, k, 0)) if j % 2 == 0 else ((i, j, 0), (i, k, -1)); c, d = (i + 1, *A[1:]), (i + 1, *B[1:]); x = [edge[q] for q in (A, B, d, c)]; I += [x[0], x[1], x[2], x[0], x[2], x[3]] if j % 2 else [x[0], x[1], x[3], x[1], x[2], x[3]]
    if b is None and dome:
        p, t, *_ = f(L); i = len(R) - 1
        for j in range(m): A, B = ((i, j, 1), (i, (j + 1) % m, 0)) if j % 2 == 0 else ((i, j, 0), (i, (j + 1) % m, -1)); o = len(V); V.append(p + t * tip * .93); N.append(t); U.append((j / 2 + .25, L + tip)); I += [edge[A], edge[B], o]
    I = [x for i in range(0, len(I), 3) for x in (I[i:i + 3] if np.dot(np.cross(V[I[i + 1]] - V[I[i]], V[I[i + 2]] - V[I[i]]), N[I[i]] + N[I[i + 1]] + N[I[i + 2]]) > 0 else (I[i], I[i + 2], I[i + 1]))]
    return V, N, U, I, [(edge_rows[i], f(R[i][0]), s_) for i, s_ in ((0, -1), (len(R) - 1, 1)) if R[i][1]]
edge_rows = []
def flesh(C):                                                           # the break: green rind, wet flesh, a ring of wood, pith
    for ring_, (p, t, u, w, r), s in C:
        m = len(ring_); K1, K2 = [], []; c = sum(ring_) / m
        for q in ring_: K1.append(c + (q - c) * .86 + t * s * .012); K2.append(c + (q - c) * .42 + t * s * (.03 * float(noise(q[0] * 30, q[2] * 30, s, 4)) - .01))
        W = [(ring_, K1, '#5f7d3c', '#93a862'), (K1, K2, '#93a862', '#b6b27c')]; PP, NN, D = [], [], []
        for A, B, ca, cb in W:
            for j in range(m):
                k = (j + 1) % m
                for q in ((A[j], ca), (A[k], ca), (B[k], cb), (A[j], ca), (B[k], cb), (B[j], cb)): PP.append(q[0]); D.append(q[1])
        for j in range(m): PP += [K2[j], K2[(j + 1) % m], c - t * s * .015]; D += ['#94774c', '#94774c', '#b9ab78']
        PP = np.array(PP)
        for i in range(0, len(PP), 3):
            if np.dot(np.cross(PP[i + 1] - PP[i], PP[i + 2] - PP[i]), t * s) < 0: PP[[i + 1, i + 2]] = PP[[i + 2, i + 1]]; D[i + 1], D[i + 2] = D[i + 2], D[i + 1]
        NN = [unit(t * s + .25 * unit(q - c)) for q in PP]; look = {tuple(np.round(q, 5)) + (i // 3,): d for i, (q, d) in enumerate(zip(PP, D))}; it = iter(D); K._raw(PP, NN, np.arange(len(PP)), paint(lambda p, n, it=it: next(it), 'glaze'))
def cactus(name, *stems, more=None):
    V, N, U, I, C = [], [], [], [], []
    for a, k in stems: edge_rows.clear(); v, n, u, i, c = stem(name, *a, **k); I += [x + len(V) for x in i]; V += v; N += n; U += u; C += c
    with at(part=name, name='-'):
        K._raw(V, N, I, paint(GREEN, 'cactus')); flesh(C); more and more()
    with at(part=name + '_uv', name='-'): K._raw([(u / 10, v, 0) for u, v in U], [(0, 0, 1)] * len(U), I, M('plain', '#ffffff', 'uv'))
TRUNK = [(.0, -.22, .0, .300), (.0, .03, .0, .228), (.01, .50, .01, .212), (-.005, 1.15, .015, .250), (-.02, 1.85, .0, .246), (.01, 2.45, -.01, .222), (.03, 2.72, -.015, .172)]
ARM1 = [(.15, 1.02, .02, .070), (.33, 1.05, .05, .112), (.50, 1.19, .08, .140), (.56, 1.48, .09, .146), (.55, 1.86, .085, .136), (.56, 2.08, .08, .100)]
ARM2 = [(-.15, 1.40, -.05, .062), (-.30, 1.42, -.11, .100), (-.43, 1.54, -.16, .122), (-.47, 1.78, -.17, .122), (-.46, 1.98, -.17, .090)]
BUD = [(.03, 1.70, .20, .05), (.04, 1.74, .30, .075), (.045, 1.82, .345, .070)]
ROWS = [0, .26, .44, .80, 1.20, 1.62, 2.06, 2.44, 2.70]; ROW1 = [0, .17, .34, .50, .78, 1.06]; ROW2 = [0, .15, .28, .42, .62]
def fruit():
    for i in range(6): a = i * 2.4 + .5; d = .05 + .085 * (i % 3) / 2; x, z, y = .03 + cos(a) * d, -.015 + sin(a) * d, 2.885 - d * .55; c = '#8f3a34' if i % 3 else '#c98a4a'; k = 5; s = .030 + .008 * (i % 2); V = [v3((x + cos(j / k * TAU + i) * s, y + .035, z + sin(j / k * TAU + i) * s)) for j in range(k)] + [v3((x + cos(a) * .014, y + .078, z + sin(a) * .014))] + [v3((x + cos(j / k * TAU + i) * s * .5, y - .02, z + sin(j / k * TAU + i) * s * .5)) for j in range(k)]; mid = v3((x, y + .02, z)); K._raw(V, [unit(q - mid) for q in V], [q for j in range(k) for q in (j, 5, (j + 1) % k, j, (j + 1) % k, 6 + (j + 1) % k, j, 6 + (j + 1) % k, 6 + j)], M('plain', c, 'plain'))
@part
def cacti():
    tr = lambda a=None, b=None, r=ROWS: ((TRUNK, 12, r, a, b), {}); arm1 = lambda a=None: ((ARM1, 9, ROW1, a), dict(deep=.19)); arm2 = lambda a=None: ((ARM2, 8, ROW2, a), dict(deep=.18)); bud = ((BUD, 6, [0, .09]), dict(deep=.14))
    cactus('flask', tr(), arm1(), arm2(), bud, more=fruit); A, B = .72, 1.72
    cactus('flask_b0', tr(None, A)); cactus('flask_b1', tr(A, B)); cactus('flask_b2', tr(B), bud, more=fruit); cactus('flask_b3', arm1(.06)); cactus('flask_b4', arm2(.05))
def lo_stem(P, rows, n):
    f, L = way(P); V, N, I = [], [], []
    for s in rows:
        p, t, u, w, r = f(min(s, L)); up = .35 * r if s >= L else 0
        for j in range(n): a = j / n * TAU; d = u * cos(a) + w * sin(a); V.append(p + d * r * .97 * (.86 if up else 1) + t * up); N.append(d)
    for i in range(len(rows) - 1):
        for j in range(n): k = (j + 1) % n; a, b = i * n, i * n + n; I += [a + j, a + k, b + k, a + j, b + k, b + j]
    p, t, u, w, r = f(L); o = len(V); V.append(p + t * r * .9); N.append(t); a = (len(rows) - 1) * n; I += [x for j in range(n) for x in (a + j, a + (j + 1) % n, o)]
    I = [x for i in range(0, len(I), 3) for x in (I[i:i + 3] if np.dot(np.cross(V[I[i + 1]] - V[I[i]], V[I[i + 2]] - V[I[i]]), N[I[i]] + N[I[i + 1]] + N[I[i + 2]]) > 0 else (I[i], I[i + 2], I[i + 1]))]
    K._raw(V, N, I, paint(GREEN, 'cactus'))
@part
def flask_lo(): lo_stem(TRUNK, [.1, 1.5, 9], 6); lo_stem(ARM1, [0, .42, 9], 4); lo_stem(ARM2, [0, .36, 9], 4)


# ------------------------------------------------------------------ twigs, three sides and a point; the drip stand
def twigs(L, mat):
    PP, NN = [], []
    for p in L:                                                         # [point, ..., thickness]: thick at the first, a point at the last
        *W, r = p; W = [v3(w) for w in W]; n = len(W); rings = []
        for i, c in enumerate(W[:-1]): t = unit(W[i + 1] - W[max(i - 1, 0)]); u = unit(np.cross(t, (.3, .1, .9))); w = np.cross(t, u); k = r * (1 - i / n); rings.append([(c + (u * cos(j / 3 * TAU) + w * sin(j / 3 * TAU)) * k, u * cos(j / 3 * TAU) + w * sin(j / 3 * TAU)) for j in range(3)])
        for a, b in zip(rings, rings[1:]):
            for j in range(3):
                for q in (a[j], a[(j + 1) % 3], b[(j + 1) % 3], a[j], b[(j + 1) % 3], b[j]): PP.append(q[0]); NN.append(q[1])
        t = unit(W[-1] - W[-2])
        for j in range(3):
            for q in (rings[-1][j], rings[-1][(j + 1) % 3], (W[-1], t)): PP.append(q[0]); NN.append(q[1])
    PP = np.array(PP)
    for i in range(0, len(PP), 3):
        if np.dot(np.cross(PP[i + 1] - PP[i], PP[i + 2] - PP[i]), NN[i] + NN[i + 1] + NN[i + 2]) < 0: PP[[i + 1, i + 2]] = PP[[i + 2, i + 1]]; NN[i + 1], NN[i + 2] = NN[i + 2], NN[i + 1]
    K._raw(PP, NN, np.arange(len(PP)), mat)
def crooked(seed, n, R, H, r):
    q = np.random.RandomState(seed); L = []
    for i in range(n): a = i * 2.4 + q.rand() * .6; l = R * (.7 + .5 * q.rand()); h = H * (.65 + .5 * q.rand()); b = a + (q.rand() - .5) * 1.1; L.append([(cos(a) * .03, -.06, sin(a) * .03), (cos(a) * l * .45, h * .38, sin(a) * l * .45), (cos(b) * l, h, sin(b) * l), r * (.7 + .5 * q.rand())])
    return L
@part
def sagewood(): twigs(crooked(4, 5, .30, .40, .016), paint(lambda p, n: mix('#57452f', '#8d7a5e', p[1] * 2.4), 'bark'))
@part
def thornwood(): twigs(crooked(6, 6, .78, .95, .024), paint(lambda p, n: mix('#3f3022', '#8a7150', p[1] * .9), 'bark'))
def hose(P, rad, mat, k=4):
    P = [v3(p) for p in P]; n = len(P); V, N, I = [], [], []; u = v3((0, 0, 1))
    for i in range(n):
        t = unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); u = unit(u - t * u.dot(t)); w = np.cross(t, u)
        for j in range(k): a = (j + .5) / k * TAU; q = u * cos(a) + w * sin(a); V.append(P[i] + q * rad); N.append(q)
        if i: o = (i - 1) * k; I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + j, o + k + (j + 1) % k, o + k + j)]
    I = [x for i in range(0, len(I), 3) for x in (I[i:i + 3] if np.dot(np.cross(V[I[i + 1]] - V[I[i]], V[I[i + 2]] - V[I[i]]), N[I[i]] + N[I[i + 1]] + N[I[i + 2]]) > 0 else (I[i], I[i + 2], I[i + 1]))]
    K._raw(V, N, I, mat)
def crate(x, y0, y1, z, w, d, mat, top=None):                           # no underside. top: its lid is as much higher at the back
    X = (x - w / 2, x + w / 2); Zz = (z - d / 2, z + d / 2); b = top or 0; y = lambda q: y1 + (b if q == Zz[0] else 0); Q = [([(X[0], y0, Zz[1]), (X[1], y0, Zz[1]), (X[1], y1, Zz[1]), (X[0], y1, Zz[1])], (0, 0, 1)), ([(X[1], y0, Zz[0]), (X[0], y0, Zz[0]), (X[0], y(Zz[0]), Zz[0]), (X[1], y(Zz[0]), Zz[0])], (0, 0, -1)), ([(X[0], y1, Zz[1]), (X[1], y1, Zz[1]), (X[1], y(Zz[0]), Zz[0]), (X[0], y(Zz[0]), Zz[0])], unit(v3((0, 1, b / d))))] + [([(q, y0, Zz[0]), (q, y0, Zz[1]), (q, y1, Zz[1]), (q, y(Zz[0]), Zz[0])], (s, 0, 0)) for q, s in ((X[0], -1), (X[1], 1))]
    for p, n in Q: p = [v3(q) for q in p]; K._raw(p, [n] * 4, [0, 1, 2, 0, 2, 3] if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), n) > 0 else [0, 2, 1, 0, 3, 2], mat)
IRON = lambda: M('plain', '#8f8a80', 'iron')
def d_box(): crate(-.52, -.08, .035, 0, .36, .28, M('plain', '#9b9284', 'concrete')); crate(-.52, .035, .33, -.01, .23, .15, M('plain', '#c9b98d', 'paint')); crate(-.52, .318, .338, .0, .265, .195, M('plain', '#a8996f', 'paint'), .03); crate(-.52, .07, .29, .066, .18, .012, M('plain', '#d6c79c', 'paint')); crate(-.455, .17, .215, .075, .03, .02, M('plain', '#c9432c', 'paint'))
def d_hose(): hose([(-.98, -.02, .24), (-.80, .022, .17), (-.60, .06, .0)], .020, M('plain', '#3b3a36', 'plain'), 3)
def d_pipe(lo=False):
    hose([(-.40, .02, -.02), (-.40, .78, -.02), (-.34, .95, -.02), (-.20, 1.03, -.01), (-.06, .97, 0), (0, .84, 0)] if not lo else [(-.40, .02, -.02), (-.38, .85, -.02), (-.20, 1.03, -.01), (0, .84, 0)], .021, IRON(), 4 if not lo else 3)
    if lo: return
    n = 7; pr = [(.030, .865), (.074, .845), (.060, .770)]; V = [(cos(i / n * TAU) * r, y, sin(i / n * TAU) * r) for r, y in pr for i in range(n)]; mesh(V, [[k_ * n + i, k_ * n + (i + 1) % n, k_ * n + n + (i + 1) % n, k_ * n + n + i] for k_ in range(2) for i in range(n)] + [[2 * n + i for i in range(n)]], M('plain', '#b5623a', 'concrete'), 50)      # the rose: a small pot with holes
    n = 6; V = [(-.40 + .055 * cos(i / n * TAU), .50 + .055 * sin(i / n * TAU), .006) for i in range(n)]; c = (-.40, .50, .022); K._raw([c] + V, [(0, 0, 1)] * (n + 1), [x for i in range(n) for x in (0, 1 + i, 1 + (i + 1) % n)], M('plain', '#a33a26', 'paint')); K._raw([(-.40, .50, -.002)] + V, [(0, 0, -1)] * (n + 1), [x for i in range(n) for x in (0, 1 + (i + 1) % n, 1 + i)], M('plain', '#a33a26', 'paint'))
@part
def dripper(): d_box(); d_hose(); d_pipe()
@part
def dripper_b0(): d_box(); d_hose()
@part
def dripper_b1(): d_pipe()
@part
def dripper_lo(): crate(-.52, -.08, .33, 0, .27, .17, M('plain', '#c9b98d', 'paint')); d_pipe(True)

run('wilddry')
