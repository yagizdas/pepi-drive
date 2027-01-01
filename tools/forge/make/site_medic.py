"""What the hospital works with: the iron bed with its monitor and its drip, and the serum machine (src/art/medic.js)

Each part says where its origin is. No faces: the monitor has a line that beats, the machine a lamp.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *

# ------------------------------------------------------------------ cheap shapes (as in site_depotmach.py)
def patch(fs, mat, sharp=50):
    """[(corners, roughly where it looks), ...]: corners in the same place are one, so edges flatter than `sharp` are shaded round"""
    V, at_, I = [], {}, []
    for p, n in fs:
        p = [v3(q) for q in p]; k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); p = p if k.dot(v3(n)) > 0 else p[::-1]; f = []
        for q in p:
            key = tuple(np.round(q, 5)); f.append(at_.setdefault(key, len(V)))
            if f[-1] == len(V): V.append(tuple(map(float, q)))
        f = [a for k_, a in enumerate(f) if a not in f[:k_]]
        if len(f) > 2: I.append(f)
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


def turned(pts, at_, mat, axis='y', seg=12, sharp=35, colors=None, tf=None):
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
    if tf: by = {q: [([tf(p_) for p_ in f], tf(n)) for f, n in l] for q, l in by.items()}
    for q, l in by.items(): patch(l, colors[q] if colors else mat, sharp)


def frame4(x0, x1, y0, y1, z, w, high, mat, tf=lambda p: p, n=(0, 0, 1)):
    """a flat frame round a label: four faces in front, four inside"""
    o = [(x0 - w, y0 - w), (x1 + w, y0 - w), (x1 + w, y1 + w), (x0 - w, y1 + w)]; i = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; F = []; c = v3([(x0 + x1) / 2, (y0 + y1) / 2, z])
    for k in range(4): j = (k + 1) % 4; a = [(*o[k], z + high), (*o[j], z + high), (*i[j], z + high), (*i[k], z + high)]; F.append(([tf(p) for p in a], n)); b = [(*o[k], z), (*o[j], z), (*o[j], z + high), (*o[k], z + high)]; m = sum(v3(p) for p in b) / 4 - c; F.append(([tf(p) for p in b], m))
    patch(F, mat, 20)


def loft(L, mat, sharp=35, end=None, start=None, mats=None):
    """closed loops of as many points each, against the clock for who looks at the last one; end, start: what closes them. mats: f(ring, side) -> material"""
    by = {}
    for r, (A, B) in enumerate(zip(L, L[1:])):
        n = len(A)
        for i in range(n):
            j = (i + 1) % n; q = [v3(A[i]), v3(A[j]), v3(B[j]), v3(B[i])]; f = []
            for p in q:
                if not any(np.linalg.norm(p - o) < 1e-6 for o in f): f.append(p)
            if len(f) < 3: continue
            k = sum((np.cross(f[h] - f[0], f[h + 1] - f[0]) for h in range(1, len(f) - 1)), np.zeros(3)); m = mats(r, i) if mats else mat; by.setdefault(id(m), (m, []))[1].append((f, k))
    for m, l in by.values(): patch(l, m, sharp)
    for X, e, m in ((L[-1], 1, end), (L[0], -1, start)):
        if m: P = [v3(p) for p in X]; c = sum(P) / len(P); k = sum((np.cross(P[i] - c, P[(i + 1) % len(P)] - c) for i in range(len(P))), np.zeros(3)); patch([(P, k * e)], m)


def ground(X, Z, rs, y, inset=0, n=4):
    """a plan with round corners, seen from above, against the clock. rs: radius (and steps) at +x+z, +x-z, -x-z, -x+z"""
    P = []
    for (sx, sz, a0), r in zip(((1, 1, -PI / 2), (1, -1, 0), (-1, -1, PI / 2), (-1, 1, PI)), rs):
        r, k = r if isinstance(r, tuple) else (r, n)
        for t in span(a0, a0 + PI / 2, k): q = max(.0, r - inset); P.append((sx * (X - max(r, inset)) + q * cos(t), y, sz * (Z - max(r, inset)) - q * sin(t)))
    return P

IRON, CREAM, MINT, GREEN, RED = '#d8d4c2', '#dad0b2', '#7f9f90', '#2f5d4d', '#a8362a'
iron = lambda: M('steel', IRON)
chrome = lambda: M('bare', '#a9aba5')
brass = lambda: M('bare', '#b8944c')
dark = lambda: M('plain', '#2a2624')
def outline(w, h, r, n=3): return [(x, y) for x, y in round_rect(w, h, r, n)]


def cross(x, y, z, a, b, mat, s=1, n=(0, 0, 1)): patch([([(x + p, y + q, z) for p, q in P], n) for P in (((-b, -a), (b, -a), (b, a), (-b, a)), ((-a, -b), (-b, -b), (-b, b), (-a, b)), ((b, -b), (a, -b), (a, b), (b, b)))], mat)


# ------------------------------------------------------------------ the bed. Origin: the floor under its middle, head at +z, 1.86 long and .54 wide
PX, PZ, RY = .250, .915, .330                                           # the posts of both ends, and the height where the frame hangs in them
def castor(x, z, y0=.0):                                                # a wheel of .034 in its fork under a post; what it hangs from begins at y .085
    turned([(0, -.011), (.034, -.0095), (.034, .0095), (0, .011)], (x, y0 + .034, z + .012), M('plastic', '#3a3533'), 'x', 8, 40); c = chrome(); Y = lambda s, o: [(x + s * o, y0 + .028, z + .002), (x + s * o, y0 + .028, z + .024), (x + s * o, y0 + .090, z + .018), (x + s * o, y0 + .090, z - .016)]
    for s in (-1, 1): a, b = Y(s, .0165), Y(s, .0130); patch([(a, (s, 0, 0)), (b, (-s, 0, 0)), ([a[1], b[1], b[2], a[2]], (0, 0, 1)), ([a[0], b[0], b[3], a[3]], (0, 0, -1))], c, 20)
    crate(x - .0165, x + .0165, y0 + .078, y0 + .090, z - .016, z + .018, c, 'TFK')
def hoop(y0, top, z, rails, bars, r=.0165):
    """an end of the bed: one bent tube, rails across, thin bars between two of them"""
    m = iron(); q = .12; up = [(y0, PX)] + [(top - q + q * sin(t), PX - q + q * cos(t)) for t in span(0, PI / 2, 4)]; P = [(x, y, z) for y, x in up] + [(-x, y, z) for y, x in up[::-1]]; pipe(P, r, m, 7)
    for y in rails: pipe([(-PX, y, z), (PX, y, z)], .0115, m, 5, False)
    for s in (-1, 1):
        for y in rails: turned([(r - .001, -.020), (r + .0075, 0), (r - .001, .020)], (s * PX, y, z), m, 'y', 6, 70)
    for x in bars: pipe([(x, rails[-1], z), (x, top, z)], .0065, m, 4, False)
@part
def head():                                                             # stands by itself: the high end on its castors, the pole with the drip, the monitor beside it on a stand of its own
    c, k, m = chrome(), dark(), iron()
    hoop(.086, .965, PZ, (.395, .660), (-.125, 0, .125))
    for s in (-1, 1): castor(s * PX, PZ - .010)
    # the drip: a pole on the left end, a bottle upside down, a red hose that hangs in a bow and is hooked over the rail
    x, z = -.205, PZ; pipe([(x, .640, z + .026), (x, 1.575, z + .026), (x, 1.606, z + .004), (x, 1.606, z - .040), (x, 1.588, z - .060)], .0075, c, 5)
    for y in (.660, .938): crate(x - .014, x + .014, y - .014, y + .014, z + .002, z + .038, k, 'LRTBF')
    b = (x, 0, z - .060); turned([(0, 1.318), (.019, 1.320), (.019, 1.350), (.014, 1.352)], b, M('plastic', '#a8362a'), 'y', 8, 40); turned([(.014, 1.350), (.022, 1.368), (.048, 1.396), (.048, 1.478)], b, M('plastic', '#d9c98c'), 'y', 9, 60); turned([(.048, 1.478), (.048, 1.545), (.036, 1.562), (0, 1.566)], b, M('plastic', '#b9d3c6'), 'y', 9, 60)
    a = [(.0515 * sin(t), .0515 * cos(t)) for t in [-PI / 4.5 * i for i in range(1, 4)]]; patch([([(b[0] + p[0], 1.412, b[2] + p[1]), (b[0] + q[0], 1.412, b[2] + q[1]), (b[0] + q[0], 1.505, b[2] + q[1]), (b[0] + p[0], 1.505, b[2] + p[1])], (p[0] + q[0], 0, p[1] + q[1])) for w in (1, -1) for p, q in zip([(u * w, v) for u, v in a], [(u * w, v) for u, v in a[1:]])], M('plain', '#e9e2cc'), 60)
    pipe([(b[0], 1.562, b[2]), (b[0], 1.592, b[2])], .0035, c, 4, False)
    pipe(bow([(b[0], 1.322, b[2]), (b[0] + .004, 1.120, b[2] + .004), (-.168, .860, z - .056), (-.096, .735, z - .052), (-.030, .770, z - .046), (.004, .690, z - .022), (.010, .675, z - .008)], 2), .0055, M('plastic', '#9c3a30'), 4, False)
    # the stand of the monitor: a foot with rubber shoes that reaches under the bed, a tube, a sleeve that holds the height
    X, Z = -.306, .300; crate(X - .013, X + .013, .020, .044, Z - .190, Z + .190, m, 'LRTFK'); crate(X + .013, X + .300, .020, .044, Z - .013, Z + .013, m, 'RTFK')
    for px, pz in ((X, Z - .172), (X, Z + .172), (X + .280, Z)): crate(px - .016, px + .016, 0, .026, pz - .017, pz + .019, M('plastic', '#3a3533'), 'LRTFK')
    pipe([(X, .040, Z), (X, .720, Z)], .0135, m, 7, False); pipe([(X, .700, Z), (X, 1.150, Z)], .0095, c, 5, False); turned([(.0135, .690), (.0185, .694), (.0185, .732), (.0095, .738)], (X, 0, Z), k, 'y', 7, 40); stud((X + .010, .712, Z), (1, 0, 0), .014, k, 6, 1.4)
    # the monitor looks across the bed (+x): a round-edged case of cream enamel, a round screen, three knobs, a small grille
    cy = 1.315; f = lambda u, v, w: (-.312 + w, cy + v, Z - u); R = lambda i, w: [f(u * (1 - 2 * i / .46), v * (1 - 2 * i / .36), w) for u, v in outline(.46, .36, .055, 2)]; e = M('steel', CREAM)
    loft([R(.018, 0), R(0, .016), R(0, .120), R(.014, .136)], e, 60, start=e); loft([R(.014, .136), R(.021, .1310)], c); patch([(R(.021, .1310), (1, 0, 0))], M('plastic', '#7f9f90'))
    su, sv = -.078, .010; o = f(su, sv, .131); turned([(.135, 0), (.126, .017), (.108, .003)], o, c, 'x', 18, 75); turned([(.110, .004), (.070, .011), (0, .014)], o, M('plastic', '#12301f'), 'x', 14, 80)
    for t in (-.055, 0, .055):                                          # the lines on the glass, each bent once
        h = .090 if t else .102; d = .131 + (.0140 if t else .0165); q = .131 + .0080; w = .0011
        for along in (0, 1):
            P = lambda a, b, z: f(su + a, sv + b, z) if along else f(su + b, sv + a, z)
            patch([([P(s * h, t - w, q), P(0, t - w, d), P(0, t + w, d), P(s * h, t + w, q)], (1, 0, 0)) for s in (-1, 1)], M('plain', '#2f6e49'))
    for i, v in enumerate((.045, -.020, -.085)):                         # knobs, each with a white mark
        p = f(.138, v, .131); turned([(.025, 0), (.018, .022), (0, .025)], p, k, 'x', 8, 40); a = (.5, -.7, 1.4)[i]; u_, v_ = sin(a), cos(a); n_ = .0022; patch([([f(.138 + u_ * r + v_ * g_, v + v_ * r - u_ * g_, z_) for r, g_, z_ in ((.003, -n_, .1590), (.003, n_, .1590), (.017, n_, .1555), (.017, -n_, .1555))], (1, 0, 0))], M('plain', '#efe6cc'))
    turned([(.027, 0), (.023, .009), (.019, .002)], f(.138, .115, .131), c, 'x', 9, 60)      # round the lamp
    for i in range(5): z0 = -.140 + i * .030; patch([([f(z0, -.152, .1335), f(z0 + .018, -.152, .1335), f(z0 + .018, -.146, .1335), f(z0, -.146, .1335)], (1, 0, 0))], k)
    pipe([f(-.060, .176, .060), f(-.056, .204, .064), f(.056, .204, .064), f(.060, .176, .060)], .0070, c, 5, False)      # a handle on top


def cushion(x0, x1, z0, z1, y, h, mat, nu=7, nv=5, pinch=.10):
    """a pillow: thick in the middle, its four corners pulled out"""
    G = []
    for j in range(nv + 1):
        v = sin((-1 + 2 * j / nv) * PI / 2); r = []
        for i in range(nu + 1): u = sin((-1 + 2 * i / nu) * PI / 2); x = u * (1 - pinch * (1 - v * v)); z = v * (1 - pinch * 1.3 * (1 - u * u)); k = max(0., (1 - abs(u) ** 2.6) * (1 - abs(v) ** 2.6)) ** .55; r.append(((x0 + x1) / 2 + x * (x1 - x0) / 2, y + .012 + h * k * (1 - .18 * math.exp(-(u * u + v * v) * 3)), (z0 + z1) / 2 + z * (z1 - z0) / 2))
        G.append(r)
    q = [([G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], (0, 1, 0)) for j in range(nv) for i in range(nu)]; E = G[0] + [r[-1] for r in G[1:]] + G[-1][-2::-1] + [r[0] for r in G[-2:0:-1]]; c = v3(((x0 + x1) / 2, 0, (z0 + z1) / 2)); n = len(E); D = [(p[0] - (p[0] - c[0]) * .03, y, p[2] - (p[2] - c[2]) * .05) for p in E]
    q += [([E[i], E[(i + 1) % n], D[(i + 1) % n], D[i]], (E[i][0] + E[(i + 1) % n][0] - 2 * c[0], 0, E[i][2] + E[(i + 1) % n][2] - 2 * c[2])) for i in range(n)]; patch(q, mat, 80)
@part
def bed():                                                              # everything that sinks when it breaks: frame, mattress, pillow, blanket and the low end above the frame
    m, c, k = iron(), chrome(), dark()
    for s in (-1, 1):
        pipe([(s * .253, RY, -PZ), (s * .253, RY, PZ - .024)], .0125, m, 6, False); turned([(.0155, -.024), (.025, 0), (.0155, .024)], (s * PX, RY, -PZ), m, 'y', 6, 70); crate(s * .253 - .015, s * .253 + .015, RY - .020, RY + .026, PZ - .050, PZ - .0175, c, 'LRTBK')
    for z in (-.60, 0, .60): crate(-.245, .245, RY - .006, RY + .008, z - .012, z + .012, m, 'FKB')
    crate(-.235, .235, RY + .006, RY + .013, -.870, .850, M('plain', '#4b4640'), 'B')
    # the mattress: the ticking below, the sheet tucked over it
    def R0(i):                                                          # its outline, with points along the sides so that the sheet can wave
        P = ground(.250, .880, (.055,) * 4, 0, i, 2); out = []
        for a, b in zip(P, P[1:] + P[:1]):
            out.append(a); n = 5 if abs(a[2] - b[2]) > .5 else 2 if abs(a[0] - b[0]) > .2 else 1
            out += [tuple(a[h] + (b[h] - a[h]) * t / n for h in range(3)) for t in range(1, n)]
        return [(x, y, z - .010) for x, y, z in out]
    R = lambda i, y, w=0.: [(x, y + (w * (sin(j * 2.3) + sin(j * 1.1))), z) for j, (x, _, z) in enumerate(R0(i))]
    loft([R(.014, .342), R(0, .358), R(0, .440)], M('plain', '#8b98a0'), 60, start=M('plain', '#8b98a0'))
    sh = M('plain', '#ddd9cc'); loft([R(-.005, .424, .006), R(-.003, .502), R(.024, .5195), R(.120, .5235)], sh, 70); patch([(R(.120, .5235), (0, 1, 0))], sh)
    cushion(-.215, .215, .515, .830, .5215, .062, M('plain', '#e6e2d6'))
    # the blanket, folded twice, at the foot
    g_, w = M('plain', '#6d8175'), M('plain', '#c4b592'); top = 0
    for i, (x, z0, z1) in enumerate(((.226, -.820, -.440), (.221, -.814, -.452), (.224, -.822, -.446))):
        y = .5225 + i * .0155; B = lambda d, h: [(a, y + h, b + (z0 + z1) / 2) for a, _, b in ground(x, (z1 - z0) / 2, (.018,) * 4, 0, d, 1)]; loft([B(.007, 0), B(0, .005), B(0, .011), B(.007, .0158)], g_, 70); top = y + .0158
        if i == 2: patch([(B(.007, .0158), (0, 1, 0))], g_)
    for z in (-.500, -.545): crate(-.2245, .2245, top - .004, top + .0028, z - .011, z + .011, w, 'T')
    # the low end, and the crank for the back in the middle of it
    hoop(RY - .024, .735, -PZ, (.400, .560), (-.125, 0, .125)); pz = -PZ - .008; W = M('steel', '#e9e3d0')
    o = [(x, y + .480) for x, y in outline(.150, .112, .014, 1)][::-1]; loft([[(x, y, pz + .006) for x, y in o], [(x, y, pz - .006) for x, y in o]], W, 20, end=W); cross(0, .480, pz - .0085, .036, .012, M('plain', RED), n=(0, 0, -1))
    crate(.085, .155, .376, .424, pz - .028, pz + .004, k, 'LRTBK'); pipe([(.120, .400, pz - .028), (.120, .400, pz - .050), (.126, .404, pz - .056), (.192, .440, pz - .056)], .0065, c, 5); turned([(0, -.066), (.012, -.062), (.014, -.018), (.009, -.002), (0, 0)], (.192, .438, pz - .050), M('plastic', '#3a3533'), 'z', 7, 50)
@part
def leg():                                                              # one leg of the low end: hangs from the origin (the frame, .33 above the floor), folds away when it breaks
    pipe([(0, -.022, 0), (0, -RY + .086, 0)], .0135, iron(), 7, False); castor(0, -.010, -RY)
@part
def legshort():                                                         # the same for the ambulance, where the house of a wheel (.24 high) is in the way: a plate screwed to that
    pipe([(0, 0, 0), (0, -.084, 0)], .0135, iron(), 7, False); turned([(.040, -.0885), (.040, -.082), (.016, -.076)], (0, 0, 0), chrome(), 'y', 8, 30)
    for a in (.8, 2.4, 4.0, 5.5): stud((.030 * cos(a), -.0815, .030 * sin(a)), (0, 1, 0), .0055, dark(), 5)

# ------------------------------------------------------------------ the serum machine. Origin: the floor under its middle, it looks to +z. The serum turns over a cushion behind a door of glass
HW, HZ, HY, HC = .270, .205, 1.043, 1.345                                # the hood: half width, its front, its foot, the middle of its round top
def stone(w, y0, yc, z, n=10): return [(-w, y0, z), (w, y0, z)] + [(w * cos(t), yc + w * sin(t), z) for t in span(0, PI, n)]      # the outline of a gravestone, seen from the front
@part
def cabinet():
    e, g_, c, k, b = M('steel', CREAM), M('steel', MINT), chrome(), dark(), brass(); X, Z = .345, .290
    R = lambda i, y, n=3: ground(X, Z, (.060,) * 4, y, i, n)
    loft([R(.030, 0), R(.030, .060)], k, 30); loft([R(.030, .060), R(.006, .064), R(0, .078), R(0, .385)], g_, 50); loft([R(0, .385), R(-.006, .389), R(-.006, .403), R(0, .407)], c, 30)
    # above the strip it is cream, and the front leans back under the price: each ring is cut off by that slope
    def S(i, y):
        zf = Z - i if y <= .845 else Z - i - (y - .845) * .385; return [(x, y, min(z, zf)) for x, _, z in R(i, y)]
    loft([S(0, .407), S(0, .845), S(0, 1.020), S(.008, 1.036), S(.030, 1.044)], e, 25, end=e)
    # a door in the lower half with a lock, and a red cross on it
    frame4(-.235, .235, .118, .345, Z, .006, .003, c); frame4(-.205, .205, .145, .318, Z, .004, .005, M('steel', shade(MINT, .8))); turned([(.020, 0), (.020, .006), (.014, .010), (0, .010)], (.180, .232, Z), c, 'z', 10, 40); crate(.1775, .1825, .222, .242, Z + .009, Z + .0115, k, 'F')
    turned([(.082, 0), (.082, .006), (.076, .010), (0, .010)], (0, .232, Z), M('steel', '#ece6d4'), 'z', 20, 40)
    cross(0, .232, Z + .0130, .056, .019, M('plain', RED))
    frame4(-.245, .245, .530, .700, Z, .012, .010, c)                    # round the name
    for s in (-1, 1):
        for y in (.455, .760): stud((s * .268, y, Z), (0, 0, 1), .008, c, 6)
    # the slope: the price in its window, a plate of brass where the money goes in
    a = math.atan(.385); T = lambda p: v3((p[0], .945 + p[1] * cos(a) + p[2] * sin(a), Z - .0385 - p[1] * sin(a) + p[2] * cos(a))); n = (0, sin(a), cos(a))
    frame4(-.225, .065, -.062, .062, 0, .014, .012, c, T, n); patch([([T((-.225, -.062, .002)), T((.065, -.062, .002)), T((.065, .062, .002)), T((-.225, .062, .002))], n)], M('plain', '#171513'))
    q = [(x + .175, y) for x, y in outline(.130, .150, .020, 3)]; i_ = [(x + .175, y) for x, y in outline(.120, .140, .017, 3)]; loft([[T((x, y, .0)) for x, y in q], [T((x, y, .007)) for x, y in q], [T((x, y, .010)) for x, y in i_]], b, 30, end=b)
    crate(.175 - .024, .175 + .024, .004, .046, .010, .020, b, 'LRTBF', T, .005); crate(.175 - .004, .175 + .004, .009, .041, .019, .0220, k, 'F', T)
    patch([([T((.175 + .022 * cos(t), -.040 + .022 * sin(t), .0125)) for t in span(0, TAU, 10)[:-1]], n)], k); frame_ = [[T((.175 + r * cos(t), -.040 + r * sin(t), z)) for t in span(0, TAU, 10)[:-1]] for r, z in ((.029, .010), (.028, .016), (.022, .016), (.021, .011))]; loft(frame_, c, 40)
    for sx in (-1, 1):
        for sy in (-1, 1): p = T((.175 + sx * .052, sy * .062, .010)); stud(p, n, .0055, k, 5)
    # the hood: one shell, round on top, open in front. Inside white enamel
    W = lambda d, z: stone(HW - d, HY + d * .2 if d < .05 else HY + .055, HC, z)
    loft([W(.016, -.235), W(0, -.220), W(0, HZ - .014), W(.014, HZ), W(.072, HZ), W(.078, HZ - .008), W(.078, -.190)], e, 40, mats=lambda ring, side: e if ring < 4 else c if ring == 4 else M('plain', '#e9ece0'), start=e, end=M('plain', '#e9ece0'))
    loft([stone(HW + d, HY - .014, HC, z) for d, z in ((-.002, -.030), (.008, -.027), (.008, -.003), (-.002, 0))], c, 30)      # a band of chrome round it
    turned([(.095, .234), (.095, .240), (.088, .243), (0, .243)], (0, HC, 0), M('steel', '#ece6d4'), 'z', 16, 40, tf=lambda p: (p[0], p[1], -p[2])); cross(0, HC, -.2455, .064, .021, M('plain', RED), n=(0, 0, -1))
    for i in range(4): crate(-.130, .130, 1.110 + i * .030, 1.119 + i * .030, -.2380, -.234, k, 'K')
    # a cushion on a brass post: there the syringe lies, its lower side at 1.272
    turned([(.080, 1.098), (.074, 1.112), (.020, 1.128), (.017, 1.226), (.060, 1.240)], (0, 0, 0), b, 'y', 12, 40); turned([(.060, 1.239), (.088, 1.243), (.095, 1.253), (.088, 1.265), (.050, 1.2695), (0, 1.2670)], (0, 0, 0), M('plain', '#8e2f3c'), 'y', 14, 70)
    # the lamp over the window: a bent neck from the roof, a shade of green enamel, white inside
    y = HC + HW; turned([(.034, -.012), (.034, .006), (.020, .014)], (0, y, -.090), c, 'y', 10, 40); pipe(bow([(0, y + .010, -.090), (0, y + .130, -.085), (0, y + .195, -.020), (0, y + .200, .080), (0, y + .155, .125)], 3), .0095, c, 7, False)
    l = [(0, .168), (.018, .165), (.030, .162), (.034, .135), (.066, .112), (.098, .078), (.100, .070)]; turned(l[::-1], (0, y, .125), M('steel', GREEN), 'y', 16, 50); turned([(.097, .071), (.094, .078), (.062, .109), (.020, .124), (0, .126)][::-1], (0, y, .125), M('plain', '#efe9d2'), 'y', 16, 60)
@part
def door():                                                             # the window in its frame. Origin: the foot of its hinges, left in front; the opening is .384 wide. The game turns it about y
    c = chrome(); x = .205; w = .205; f = lambda d, z: [(a + x, b, z) for a, b, z in stone(w - d, d * 1., HC - HY - .042, z, 12)]
    loft([f(0, 0), f(0, .010), f(.004, .013), f(.022, .013), f(.026, .008), f(.026, .002)], c, 40); loft([f(.026, .002), f(0, 0)], c)
    crate(.385, .399, .140, .230, .010, .030, c, 'LRTBF', c=.004)
    for y in (.040, .230): pipe([(-.004, y - .018, .008), (-.004, y + .018, .008)], .0075, c, 6)
    o = f(.024, .006); patch([(o, (0, 0, 1))], M('glass', '#d6efe6'))


run('medic')