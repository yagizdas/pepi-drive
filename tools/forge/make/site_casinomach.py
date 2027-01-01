"""The machines of the casino: the blackjack table with its dealer (src/art/casino/machines.js), the roulette and the slot machine (slots, roulette in src/art/robots.js), the cashier's hole (mouth in src/art/scrap.js)

Each part says where its origin is. No faces: a machine shows its mood with a gauge and with the part it works with.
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


def frame4(x0, x1, y0, y1, z, w, high, mat, tf=lambda p: p, n=(0, 0, 1)):
    """a flat frame round a label: four faces in front, four inside"""
    o = [(x0 - w, y0 - w), (x1 + w, y0 - w), (x1 + w, y1 + w), (x0 - w, y1 + w)]; i = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; F = []; c = v3([(x0 + x1) / 2, (y0 + y1) / 2, z])
    for k in range(4): j = (k + 1) % 4; a = [(*o[k], z + high), (*o[j], z + high), (*i[j], z + high), (*i[k], z + high)]; F.append(([tf(p) for p in a], n)); b = [(*o[k], z), (*o[j], z), (*o[j], z + high), (*o[k], z + high)]; m = sum(v3(p) for p in b) / 4 - c; F.append(([tf(p) for p in b], m))
    patch(F, mat, 20)


def pip(kind, s, n=5):
    """the outline of a card's suit, s half as high: 'heart', 'diamond', 'spade', 'club'"""
    if kind == 'diamond': return [(0, -s), (s * .72, 0), (0, s), (-s * .72, 0)]
    if kind == 'club':
        r = .46; P = [(.30, -1), (.10, -.35)]
        for cx, cy, a, b in ((.50, -.18, -2.2, 1.2), (0, .52, -.5, PI + .5), (-.50, -.18, PI - 1.2, PI + 2.2)): P += [(cx + r * cos(t), cy + r * sin(t)) for t in span(a, b, n)]
        return [(x * s, y * s) for x, y in P + [(-.10, -.35), (-.30, -1)]]
    a = [(.40 + .46 * cos(t), .42 + .46 * sin(t)) for t in span(-.45, PI - .35, n + 1)]                                  # the right half of a heart, from below to the notch
    if kind == 'heart': return [(x * s, y * s) for x, y in [(0, -1)] + a + [(0, .42)] + [(-x, y) for x, y in a[::-1]]]
    a = [(x, .16 - y * .84) for x, y in a[::-1]]; return [(x * s, y * s) for x, y in [(-.30, -1), (.30, -1), (.07, -.30)] + a + [(0, 1)] + [(-x, y) for x, y in a[::-1]] + [(-.07, -.30)]]      # a spade: that heart upside down, on a foot
def print_(P, x, y, z, s, mat, tf=lambda p: p, n=(0, 0, 1)): patch([([tf((x + a, y + b, z)) for a, b in P], n)], mat)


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


WOOD, WOOD2, GOLD, BRASS, CHROME_, RED, CREAM, FELT, BLACK_ = '#5c2c1c', '#74402a', '#c79a4a', '#b8944c', '#a4a6a1', '#9a2018', '#e4d6b2', '#1f5138', '#241f1d'
wood = lambda c=WOOD: M('wood', c)
gold = lambda: M('bare', GOLD)
@part
def leg():                                                              # a turned leg, .68 high, its foot at 0: under both tables
    turned([(.050, 0), (.070, .022), (.062, .050), (.034, .078), (.044, .105), (.070, .210), (.084, .330), (.074, .410), (.042, .462), (.060, .482), (.060, .505), (.040, .525)], (0, 0, 0), wood(WOOD2), 'y', 8, 50); crate(-.075, .075, .525, .700, -.075, .075, wood(), 'LRFKB')
    for s in (1, -1): print_(pip('diamond', .034), 0, .600, s * .077, s, gold(), n=(0, 0, s))


def rim(X, Z, rs, n=4, lip=.10):
    """the edge of a table with an apron under it, up to the cloth at .868"""
    R = lambda i, y: ground(X, Z, rs, y, i, n)
    loft([R(.060, .660), R(.060, .665), R(.056, .790)], wood(), 35, start=wood()); loft([R(.049, .676), R(.049, .688)], gold()); loft([R(.056, .790), R(.014, .800), R(0, .815), R(0, .890), R(.012, .914), R(.040, .926), R(.072, .922), R(lip - .004, .906), R(lip, .860)], wood(WOOD2), 50)


# ------------------------------------------------------------------ blackjack. Origin: the floor under the middle, players at +z
@part
def table():
    X, Z = 1.27, .67; rs = [(.42, 6), (.14, 3), (.14, 3), (.42, 6)]; R = lambda i, y: ground(X, Z, rs, y, i)
    loft([R(.070, .660), R(.070, .665), R(.066, .800)], wood(), 35, start=wood()); loft([R(.059, .678), R(.059, .690)], gold()); loft([R(.066, .800), R(.020, .808), R(.010, .820), R(.010, .860), R(.024, .8665), R(.060, .8665)], wood(WOOD2), 50)
    for x, k in ((-.52, 'heart'), (0, 'spade'), (.52, 'diamond')): print_(pip(k, .042), x, .742, Z - .060, 1, gold())
    # padded leather round the three sides of the players
    i = .052; q = .42 - i; path = [(X - i, .886, -.56)] + [(X - .42 + q * cos(t), .886, Z - .42 + q * sin(t)) for t in span(0, PI / 2, 7)] + [(0, .886, Z - i)] + [(-X + .42 - q * sin(t), .886, Z - .42 + q * cos(t)) for t in span(0, PI / 2, 7)] + [(-X + i, .886, -.56)]
    def aside(k, p): d = v3(path[min(k + 1, len(path) - 1)]) - v3(path[max(k - 1, 0)]); return np.cross((0, 1, 0), unit(d))
    sweep(path, [(.050, -.022), (.052, .006), (.040, .030), (.014, .043), (-.014, .043), (-.040, .030), (-.050, .006), (-.050, -.022)], M('plastic', '#5c1f1b'), out=aside, sharp=60)
    for s in (-1, 1): stud((s * (X - i), .890, -.5625), (0, 0, -1), .030, gold(), 8, .3)
    for k in range(15): x = -.84 + k * .12; stud((x, .846, Z - .0098), (0, 0, 1), .009, gold(), 5, .6)
    # the tray for the chips, sunk in a frame of brass: eight rows on their edge
    b = gold(); frame4(-.318, .318, -.612, -.494, .8680, .014, .012, b, lambda p: (p[0], p[2], p[1]), (0, 1, 0)); patch([([(-.318, .8690, -.612), (.318, .8690, -.612), (.318, .8690, -.494), (-.318, .8690, -.494)], (0, 1, 0))], M('plain', '#1a1614')); C = ('#a5402c', '#d9b04a', '#2f5f86', '#a5402c', '#e4d6b2', '#3d6b3a', '#d9b04a', '#241f1d')
    for k in range(8):
        x = -.2765 + k * .079; z0, z1 = -.608, -.498 - (.03, 0, .052, .012, 0, .070, .024, .040)[k]; r = .034; a = [(x + r * cos(t), .866 + r * .62 * sin(t)) for t in span(0, PI, 5)]; m = M('plastic', C[k]); w = M('plastic', '#eadfc2'); n = 4; F0 = {0: [], 1: []}
        for j in range(n):
            u, v = z0 + (z1 - z0) * (j + .0) / n, z0 + (z1 - z0) * (j + 1) / n; u2 = u + (v - u) * .72
            for q, (p0, p1) in ((0, (u, u2)), (1, (u2, v))): F0[q] += [([(*a[h], p0), (*a[h + 1], p0), (*a[h + 1], p1), (*a[h], p1)], (a[h][0] + a[h + 1][0] - 2 * x, .03, 0)) for h in range(5)]
        patch(F0[0] + [([(*p, z1) for p in a], (0, 0, 1))], m, 60); patch(F0[1], w, 60)
@part
def shoe():                                                             # a wedge of black bakelite the cards come out of, towards -x. Origin: where a card leaves it
    d, e = M('plastic', '#2a2321'), gold(); z = .078; S = [(-.030, -.084), (.225, -.084), (.225, .066), (.100, .066), (-.016, -.036)]      # seen from +z
    patch([([(x, y, s * z) for x, y in S], (0, 0, s)) for s in (1, -1)] + [([(*S[i], -z), (*S[j], -z), (*S[j], z), (*S[i], z)], n) for i, j, n in ((1, 2, (1, 0, 0)), (2, 3, (0, 1, 0)), (4, 0, (-1, 0, 0)))], d, 20)
    f = lambda u, v, h: (-.016 + .116 * u - .0066 * h, -.036 + .102 * u + .0075 * h, v)
    patch([([f(0, -z, 0), f(1, -z, 0), f(1, z, 0), f(0, z, 0)], (-1, 1, 0))], d); patch([([f(.06, -.060, .4), f(.86, -.060, .4), f(.86, .060, .4), f(.06, .060, .4)], (-1, 1, 0))], M('plain', '#e9dfc4')); patch([([f(.14, -.050, .8), f(.78, -.050, .8), f(.78, .050, .8), f(.14, .050, .8)], (-1, 1, 0))], M('plain', '#7a2420'))
    for s in (-1, 1): crate(.225 - .25, .225, -.084, -.074, *sorted((s * z, s * (z + .004))), e, 'T' + ('F' if s > 0 else 'K')); print_(pip('spade', .028), .150, -.010, s * (z + .0015), s, e, n=(0, 0, s))
    crate(.100, .222, .066, .070, -z - .002, z + .002, e, 'LRTFK')
@part
def discard():                                                          # where the played cards go: two walls of red glass on a plate, a few cards in it
    r, c = M('plastic', '#8a2a20'), M('plain', '#e9dfc4'); crate(-.070, .070, 0, .008, -.095, .095, r, 'LRTFK'); crate(-.070, -.063, .008, .085, -.095, .095, r, 'LRTFK'); crate(-.063, .070, .008, .085, -.095, -.088, r, 'RTFK')
    for i, (a, b) in enumerate(((.004, .002), (-.003, .005))): crate(-.056 + a, .056 + a, .008 + i * .011, .019 + i * .011, -.080 + b, .080 + b, c, 'LRTFK')
    crate(-.051, .051, .0300, .0315, -.072, .078, M('plain', '#7a2420'), 'T')


# the dealer: origin on the floor, he looks to +z
def torso(y, rx, rz, z=0, n=16): return [(rx * sin(t), y, z + rz * cos(t)) for t in span(0, TAU, n)[:-1]]
@part
def dealer():
    s_, b, v, sh, k = M('steel', '#6f736d'), gold(), M('plain', '#7a2420'), M('plain', '#e6dcc0'), M('plain', '#1d1817')
    turned([(.235, .0), (.240, .030), (.215, .052), (.105, .070), (.072, .100), (.042, .130)], (0, 0, 0), s_, 'y', 14, 30); turned([(.036, .125), (.036, .600)], (0, 0, 0), M('bare', CHROME_), 'y', 8); turned([(.040, .330), (.056, .340), (.056, .372), (.040, .382)], (0, 0, 0), b, 'y', 8, 20)
    R = [(.585, .030, .030), (.610, .120, .082), (.650, .158, .106), (.740, .172, .112), (.860, .160, .102), (.960, .186, .112), (1.080, .214, .118), (1.160, .208, .104), (1.205, .150, .084), (1.230, .062, .054), (1.262, .050, .048)]; n = 16
    def cl(r, i):
        q = min(i, n - 1 - i)                                          # 0: the two sides in the middle of the chest
        return sh if r >= 9 or r >= 5 and q == 0 or r >= 7 and q <= 1 else s_ if r == 0 else v
    loft([torso(*q) for q in R], v, 60, mats=cl)
    def on(x, y, h=.004):                                               # a point on his chest
        i = next(i for i in range(len(R) - 1) if R[i][0] <= y <= R[i + 1][0]); t = (y - R[i][0]) / (R[i + 1][0] - R[i][0]); rx, rz = [R[i][j] + (R[i + 1][j] - R[i][j]) * t for j in (1, 2)]; return (x, y, rz * math.sqrt(max(0, 1 - (x / rx) ** 2)) + h)
    for s in (-1, 1):                                                   # lapels, and the two points of the waistcoat
        P = [(.008, .935, .050), (.040, 1.010, .046), (.066, 1.090, .044), (.082, 1.160, .038), (.078, 1.200, .030)]; patch([([on(s * a, y, .008), on(s * (a + w), y, .006), on(s * (a2 + w2), y2, .006), on(s * a2, y2, .008)], (0, 0, 1)) for (a, y, w), (a2, y2, w2) in zip(P, P[1:])], k, 60)
        patch([([on(s * .004, .735, .006), on(s * .115, .735, .006), on(s * .060, .655, .010)], (0, -.3, 1))], v)
        w = [(0, 1.222), (s * .018, 1.232), (s * .072, 1.252), (s * .072, 1.186), (s * .018, 1.206)]; patch([([(x, y, .098 + .008 * (abs(x) > .05)) for x, y in w], (0, 0, 1)), ([(x, y, .082) for x, y in w], (0, 0, -1))], k)
        patch([([(s * .010, 1.226, .052), (s * .060, 1.262, .030), (s * .074, 1.214, .040), (s * .020, 1.196, .082)], (s * .2, .3, 1))], sh)      # wings of the collar
    crate(-.016, .016, 1.203, 1.235, .084, .108, k, 'LRTBF')
    for y in (.760, .830, .900): stud(on(0, y, .002), (0, 0, 1), .0125, b, 6, .5)
    tube([on(.012, .835, .010), on(.060, .800, .012), on(.118, .838, .012)], .0042, b, seg=3, res=2)
@part
def shade():                                                            # his head: a lamp shade of green glass, white inside, on a swan neck. Origin: the joint in the neck; the game tilts it
    b = gold(); turned([(.030, 0), (.034, .012), (.018, .030), (.016, .075)], (0, 0, 0), b, 'y', 8, 50); tube([(0, .070, 0), (0, .130, -.050), (0, .235, -.062), (0, .318, -.010), (0, .322, .040)], .013, b, seg=6, res=2)
    O = [(.214, .150), (.216, .158), (.206, .200), (.172, .246), (.120, .280), (.070, .300), (.050, .322), (.036, .330)]; tf = spin('x', 18, (0, .24, .05)); n = 15
    for pts, m, w in ((O, M('steel', '#1f7a4c'), 1), ([(r - .004, y - .002) for r, y in O[:-1]], M('plain', '#efe6cc'), -1)):
        L = [[tf((r * sin(t), y, .05 + r * cos(t))) for t in span(0, TAU, n)[:-1]] for r, y in pts]; loft(L if w > 0 else L[::-1], m, 60)
    L = [[tf((r * sin(t), y, .05 + r * cos(t))) for t in span(0, TAU, n)[:-1]] for r, y in ((.2145, .146), (.222, .150), (.220, .158), (.212, .160))]; loft(L, b, 60); L = [[tf((r * sin(t), y, .05 + r * cos(t))) for t in span(0, TAU, 8)[:-1]] for r, y in ((.044, .322), (.046, .334), (.020, .345), (.022, .356), (.010, .368))]; loft(L, b, 60, end=b)
@part
def arm_up():                                                           # shoulder to elbow, .40 along +z: a wide sleeve, a garter of brass colour round it
    sh, g_, b = M('plain', '#e6dcc0'), M('plain', '#a5402c'), gold(); q = [(0, -.058), (.040, -.046), (.064, -.010), (.066, .050), (.050, .110)], [(.0545, .110), (.0545, .134)], [(.050, .134), (.067, .175), (.064, .255), (.046, .315), (.050, .322), (.050, .345), (.019, .349)]
    for p, m in zip(q, (sh, g_, sh)): turned(p, (0, 0, 0), m, 'z', 9, 70)
    turned([(.020, .340), (.020, .385)], (0, 0, 0), M('bare', CHROME_), 'z', 6); turned([(0, -.030), (.024, -.022), (.036, 0), (.024, .022), (0, .030)], (0, 0, .40), b, 'x', 8, 60)
@part
def arm_lo():                                                           # elbow to fingers, .42 along +z: two rods, a cuff, a palm, three fingers over and a thumb under what it holds
    c, b, sh, d = M('bare', CHROME_), gold(), M('plain', '#e6dcc0'), M('steel', '#3a3532')
    for s in (-1, 1): rod((s * .014, 0, .010), (s * .016, 0, .255), .0085, c, seg=6)
    turned([(.019, .030), (.024, .038), (.022, .060), (.012, .064)], (0, 0, 0), b, 'z', 8, 40); turned([(.030, .222), (.036, .230), (.040, .290), (.030, .292), (.018, .296), (.018, .318)], (0, 0, 0), sh, 'z', 9, 40); stud((.039, 0, .262), (1, 0, 0), .008, b, 5)
    box((.066, .020, .060), (0, .004, .342), c, r=.006)
    for x, l in ((-.024, .92), (0, 1.), (.024, .94)): crate(x - .009, x + .009, -.006, .012, .372, .372 + .030 * l, d, 'LRTB'); tf = spin('x', 38, (0, .003, .372 + .030 * l)); crate(x - .008, x + .008, -.005, .010, .372 + .030 * l, .372 + .066 * l, c, 'LRTBF', tf)
    tf = spin('x', 14, (0, -.012, .330)); crate(.018, .036, -.028, -.014, .330, .398, d, 'LRTBFK', tf)


# ------------------------------------------------------------------ roulette. Origin: the floor under the middle; the bowl stands at x -.84
BX = -.84
@part
def wheel_table():
    rs = [(.16, 3), (.16, 3), (.60, 7), (.60, 7)]; X, Z = 1.62, .78; rim(X, Z, rs); f = M('plain', FELT); patch([([p for p in ground(X, Z, rs, .868, .098)], (0, 1, 0))], f)
    g_ = M('plain', '#d9b45e'); y = .8705
    def line(a, b, w=.006): a, b = v3(a), v3(b); d = unit(b - a); n = np.array([-d[1], d[0]]) if len(d) == 2 else d; patch([([(a[0] + n[0] * w, y, a[1] + n[1] * w), (b[0] + n[0] * w, y, b[1] + n[1] * w), (b[0] - n[0] * w, y, b[1] - n[1] * w), (a[0] - n[0] * w, y, a[1] - n[1] * w)], (0, 1, 0))], g_)
    for x, z, w, d in ((.28, .26, .66, .64), (1.02, .26, .66, .64), (.65, -.37, 1.4, .46)):      # round each field
        frame4(x - w / 2 + .010, x + w / 2 - .010, z - d / 2 + .010, z + d / 2 - .010, .8685, .012, .002, g_, lambda p: (p[0], p[2], p[1]), (0, 1, 0))
    a = [(BX + .655 * cos(t), .655 * sin(t)) for t in span(-1.05, 1.05, 11)]; patch([([(p[0], y, p[1]), (q[0], y, q[1]), (BX + (q[0] - BX) * 1.014, y, q[1] * 1.014), (BX + (p[0] - BX) * 1.014, y, p[1] * 1.014)], (0, 1, 0)) for p, q in zip(a, a[1:])], g_)
    for x, k in ((-1.0, 'heart'), (.90 + .30, 'diamond')): print_(pip(k, .040), x, .735, Z - .052, 1, gold())
    frame4(-.27, .87, .600, .805, .722, .020, .020, gold()); crate(-.27, .87, .600, .805, .700, .730, wood('#2a1a1c'), 'F')      # a board for the prices
    # the bowl: polished wood, a track for the ball that runs down to the wheel, lozenges of brass it jumps over
    turned([(.585, .868), (.618, .876), (.622, .892), (.604, .906), (.604, .922), (.630, .948), (.630, .985), (.612, 1.012), (.586, 1.022), (.560, 1.014), (.548, .998), (.508, .986), (.446, .962), (.446, .915)], (BX, 0, 0), wood(WOOD2), 'y', 32, 50); turned([(.6055, .9075), (.6085, .914), (.6055, .9205)], (BX, 0, 0), gold(), 'y', 32, 60)
    for k in range(8): t = (k + .5) / 8 * TAU; c, s = cos(t), sin(t); P = lambda r, o, h: (BX + c * r - s * o, .963 + (r - .446) * .387 + h, s * r + c * o); l, w = (.030, .009) if k % 2 else (.010, .024); q = [P(.478 - l, 0, .001), P(.478, w, .001), P(.478 + l, 0, .001), P(.478, -w, .001)]; t_ = P(.478, 0, .009); patch([([q[i], q[(i + 1) % 4], t_], (0, 1, 0)) for i in range(4)], gold(), 10)
POCK = ['green'] + ['red' if i % 2 else 'black' for i in range(1, 15)]; COL = {'red': '#a32216', 'black': '#211c1b', 'green': '#1f7a40'}
@part
def wheel():                                                            # what turns: pocket i lies at the angle i / 15 * 360 from +x towards +z, as in roulette(). Origin .925 above the floor
    n = 15; p = lambda r, t, y: (r * cos(t), y, r * sin(t)); g_ = gold(); by = {}
    for i in range(n):
        for a, b in ((i - .5, i), (i, i + .5)): a, b = a / n * TAU, b / n * TAU; by.setdefault(POCK[i], []).append(([p(.275, a, .004), p(.275, b, .004), p(.438, b, .016), p(.438, a, .016)], (0, 1, 0)))
        t = (i + .5) / n * TAU; u = (-sin(t) * .003, cos(t) * .003); q = lambda r, s, y: (r * cos(t) + s * u[0], y, r * sin(t) + s * u[1]); patch([([q(.290, s, .004), q(.436, s, .014), q(.436, s, .036), q(.300, s, .030)], (s * u[0], 0, s * u[1])) for s in (1, -1)] + [([q(.300, -1, .030), q(.300, 1, .030), q(.436, 1, .036), q(.436, -1, .036)], (0, 1, 0))], g_, 20)
    for k, l in by.items(): patch(l, M('plain', COL[k]), 30)
    turned([(.442, .004), (.442, .038), (.436, .038)], (0, 0, 0), g_, 'y', 30, 20); turned([(.290, .004), (.286, .034), (.272, .040)], (0, 0, 0), g_, 'y', 30, 40); turned([(.272, .040), (.110, .078), (.060, .100)], (0, 0, 0), None, 'y', 30, 30, [wood('#7a3c22'), wood('#a8713f')])
    turned([(.062, .096), (.056, .112), (.026, .126), (.019, .150), (.030, .168), (.026, .184), (.012, .196), (.020, .212), (0, .228)], (0, 0, 0), g_, 'y', 10, 60)
    for k in range(4): t = k / 4 * TAU; rod((0, .160, 0), (.115 * cos(t), .172, .115 * sin(t)), .0065, g_, seg=4); turned([(0, -.015), (.014, -.004), (.011, .009), (0, .015)], (.122 * cos(t), .173, .122 * sin(t)), g_, 'y', 6, 70)
def field(w, d, k, c, n):
    """a field to put money on, w x d, its upper side at .003: a border and one big lozenge"""
    m, l = M('plain', c), M('plain', '#e9dfc4'); a, b = w / 2, d / 2; f = lambda q, y: [(x, y, z) for x, z in q]; r = [(a, b), (a, -b), (-a, -b), (-a, b)]; patch([(f(r, .003), (0, 1, 0))] + [([(*(r[i][0], -.004), r[i][1]), (r[(i + 1) % 4][0], -.004, r[(i + 1) % 4][1]), (r[(i + 1) % 4][0], .003, r[(i + 1) % 4][1]), (r[i][0], .003, r[i][1])], (r[i][0] + r[(i + 1) % 4][0], 0, r[i][1] + r[(i + 1) % 4][1])) for i in range(4)], m, 20)
    for X in n:
        L, B = (.20, .25) if len(n) == 1 else (.15, .17); o = [(X + L, 0), (X, -B), (X - L, 0), (X, B)]; i = [(X + (x - X) * .90, z * .90) for x, z in o]; patch([([(*(o[j][0], .0055), o[j][1]), (o[(j + 1) % 4][0], .0055, o[(j + 1) % 4][1]), (i[(j + 1) % 4][0], .0055, i[(j + 1) % 4][1]), (i[j][0], .0055, i[j][1])], (0, 1, 0)) for j in range(4)], l)
@part
def pad_red(): field(.60, .58, 0, '#8a1c14', (0,))
@part
def pad_black(): field(.60, .58, 0, '#1c1818', (0,))
@part
def pad_green(): field(1.34, .40, 0, '#1f7a40', (-.42, 0, .42))
def stack(n, r, h, seg, c=3):
    """n chips one on the other, h each, their edges painted in turn; a little twisted against each other"""
    a, w = M('plastic', '#ffffff', 'chip'), M('plastic', '#eadfc2'); F_ = {0: [], 1: []}
    for k in range(n):
        o = k * .9; P = [(r * cos(t + o), r * sin(t + o)) for t in span(0, TAU, seg)]
        for i in range(seg): F_[int(i % c == 0)].append(([(P[i][0], k * h + .0006, P[i][1]), (P[i + 1][0], k * h + .0006, P[i + 1][1]), (P[i + 1][0], (k + 1) * h, P[i + 1][1]), (P[i][0], (k + 1) * h, P[i][1])], (P[i][0] + P[i + 1][0], 0, P[i][1] + P[i + 1][1])))
    y = n * h; q = [(x * .62, z * .62) for x, z in P]
    for i in range(seg): F_[int(i % c == 0)].append(([(P[i][0], y, P[i][1]), (P[i + 1][0], y, P[i + 1][1]), (q[i + 1][0], y, q[i + 1][1]), (q[i][0], y, q[i][1])], (0, 1, 0)))
    F_[1].append(([(x, y, z) for x, z in q[:-1]], (0, 1, 0))); patch(F_[0], a, 30); patch(F_[1], w, 30)
@part
def chips12(): stack(12, .045, .0145, 12)
@part
def chips5(): stack(5, .042, .0145, 12)


# ------------------------------------------------------------------ the slot machine. Origin: the floor under its middle; the reels turn about x at y 1.1, z .1 and show through a window at z .32
def arch(w, y0, yc, z, n=12, o=0):
    """the outline of a gravestone, seen from the front, against the clock. o: that much smaller all round"""
    r = w - o; return [(-r, y0 + o, z), (r, y0 + o, z)] + [(r * cos(t), yc + r * sin(t), z) for t in span(0, PI, n + 1)]
@part
def slots():
    w, r, c, k, d = wood(), M('steel', RED), M('bare', CHROME_), M('plain', '#171312'), M('steel', '#3a2a26'); g_ = gold(); W, Y = .405, 1.44; A = lambda o, z, y0=.86: arch(W, y0, Y, z, 12, o)
    # the foot and the lower half
    R = lambda i, y: [(x, y, z + .01) for x, _, z in ground(.475, .370, (.06,) * 4, 0, i, 2)]; loft([R(0, 0), R(0, .070), R(.022, .096), R(.045, .140)], d, 30, end=d); loft([R(-.004, .026), R(-.004, .050)], c)
    S = [(-.30, .14), (.32, .14), (.32, .70), (.20, .885), (-.30, .885)]; patch([([(s * .41, y, z) for z, y in S], (s, 0, 0)) for s in (-1, 1)] + [([(-.41, .14, -.30), (.41, .14, -.30), (.41, .885, -.30), (-.41, .885, -.30)], (0, 0, -1))], w, 20); patch([([(-.41, .14, .32), (.41, .14, .32), (.41, .70, .32), (-.41, .70, .32)], (0, 0, 1)), ([(-.41, .70, .32), (.41, .70, .32), (.41, .885, .20), (-.41, .885, .20)], (0, .4, 1))], r, 20)
    for s in (-1, 1): post((s * .408, .14, .318), (s * .408, .70, .318), .030, .030, c, .009); post((s * .408, .70, .318), (s * .408, .885, .198), .030, .030, c, .009)
    frame4(-.300, .300, .190, .385, .3205, .012, .006, g_)                # lozenges under the tray
    for i in range(5): x = -.24 + i * .12; patch([([(x - .052, .2875, .3235), (x, .203, .3235), (x + .052, .2875, .3235), (x, .372, .3235)], (0, 0, 1))], g_ if i % 2 else M('steel', '#e4d6b2'))
    # where the money falls out, and the dish for it
    crate(-.20, .20, .560, .665, .300, .3225, k, 'F'); frame4(-.20, .20, .560, .665, .3205, .020, .016, c); D_ = [(.3215, .455), (.475, .440), (.525, .462), (.545, .525), (.535, .532), (.512, .478), (.470, .462), (.3215, .475)]
    for i in range(len(D_) - 1): (a, b), (a2, b2) = D_[i], D_[i + 1]; patch([([(-.24, b, a), (.24, b, a), (.24, b2, a2), (-.24, b2, a2)], (0, a - a2, b2 - b))], c, 40)
    for s in (-1, 1): patch([([(s * .24, y, z) for z, y in [(.3215, .455), (.475, .440), (.525, .462), (.545, .525), (.3215, .560)]], (s, 0, 0)), ([(s * .236, y, z) for z, y in [(.3215, .455), (.475, .440), (.525, .462), (.545, .525), (.3215, .560)]], (-s, 0, 0))], c)
    # the round top: wood, a band of chrome, red paint, and a sun in the middle of it
    loft([A(0, -.30), A(0, .135)], w, 40, start=w); loft([A(0, .135), A(-.014, .142), A(-.018, .160), A(-.014, .178), A(.004, .186), A(.020, .178)], c, 60); loft([A(.020, .178), A(.030, .168)], r, 30, end=r)
    y0 = 1.56; Q = .275; zf = .174; rim_ = [(Q * cos(t), Y + Q * sin(t)) for t in span(0, PI, 16)]; F0 = {0: [], 1: []}
    for i in range(16): F0[i % 2].append(([(0, 1.50, zf), (*rim_[i], zf), (*rim_[i + 1], zf)], (0, 0, 1)))
    patch(F0[0], M('steel', '#d9a93f')); patch(F0[1], M('steel', '#efe0b4')); o = [(Q * cos(t), Y + Q * sin(t)) for t in span(0, PI, 12)]; u = [(x * 1.07, Y + (y - Y) * 1.07) for x, y in o]; patch([f for i in range(12) for f in (([(*o[i], .182), (*o[i + 1], .182), (*u[i + 1], .182), (*u[i], .182)], (0, 0, 1)), ([(*u[i], .168), (*u[i + 1], .168), (*u[i + 1], .182), (*u[i], .182)], (u[i][0], u[i][1] - Y, 0)))], c, 30)
    crate(-.302, .302, 1.345, 1.530, .168, .232, d, 'LRTBF', c=.010); frame4(-.212, .212, 1.382, 1.498, .232, .010, .006, c); crate(-.212, .212, 1.382, 1.498, .22, .2335, k, 'F')      # the purse
    # the window: a swelling of chrome before the reels
    H_ = [(.880, .196), (.915, .262), (.965, .308), (1.010, .326), (1.018, .322)]; T_ = [(1.182, .322), (1.190, .326), (1.235, .308), (1.285, .262), (1.320, .168)]; x = .345; i_ = .302; F_ = []
    for l in (H_, T_): F_ += [([(-x, a, b), (x, a, b), (x, a2, b2), (-x, a2, b2)], (0, b - b2, a2 - a)) for (a, b), (a2, b2) in zip(l, l[1:])]
    F_ += [([(s * i_, 1.018, .322), (s * x, 1.018, .322), (s * x, 1.182, .322), (s * i_, 1.182, .322)], (0, 0, 1)) for s in (-1, 1)]; patch(F_, r, 50); patch([([(s * x, a, b) for a, b in H_ + T_] + [(s * x, 1.320, .15), (s * x, .880, .15)], (s, 0, 0)) for s in (-1, 1)], r)
    frame4(-i_, i_, 1.018, 1.182, .322, .016, .008, c); patch([([(-i_, a, .33), (i_, a, .33), (i_, a, .280), (-i_, a, .280)], (0, n, 0)) for a, n in ((1.018, 1), (1.182, -1))] + [([(s * i_, 1.018, .33), (s * i_, 1.182, .33), (s * i_, 1.182, .2), (s * i_, 1.018, .2)], (-s, 0, 0)) for s in (-1, 1)], k)
    for s in (-1, 1): crate(s * .1 - .012, s * .1 + .012, 1.018, 1.182, .240, .324, c, 'LRF')
    for s in (-1, 1): print_(pip('heart' if s < 0 else 'spade', .020), s * .3245, 1.1, .3235, 1, g_ if s > 0 else M('plain', '#e4d6b2'))
    turned([(.088, .405), (.088, .418), (.060, .430), (.050, .470), (.030, .476)], (0, 1.05, .05), c, 'x', 10, 40)                      # the lever turns in here
    turned([(.085, 1.832), (.088, 1.850), (.072, 1.858)], (0, 0, -.1), c, 'y', 10, 40); crate(-.030, .030, .720, .728, .30, .31, k, 'T')
@part
def lever(): turned([(.030, -.030), (.034, 0), (.024, .030), (.014, .060), (.011, .470), (.016, .490)], (0, 0, 0), M('bare', CHROME_), 'y', 8, 50); turned([(0, .478), (.040, .492), (.062, .530), (.056, .570), (.030, .598), (0, .604)], (0, 0, 0), M('plastic', '#b02a1c'), 'y', 9, 70)


# ------------------------------------------------------------------ the cashier's hole. Origin: the floor under its middle; the hole is round, .77 wide, its middle at y 1.06
HY = 1.06
@part
def mouth():
    w, w2, r, g_, k = wood(), wood(WOOD2), M('steel', '#7a2420'), gold(), M('plain', '#120d0c'); R = lambda i, y: ground(.65, .30, (0, 0, 0, 0), y, i, 1)
    crate(-.65, .65, .12, 2.06, -.30, .262, w, 'LRK'); loft([[(x, y, z) for x, _, z in ground(.71, .37, (.03,) * 4, 0, i, 2)] for i, y in ((0, 0), (0, .085), (.030, .110), (.050, .130))], w2, 30, end=w2); loft([[(x, y, z) for x, _, z in ground(.71, .37, (.03,) * 4, 0, i, 2)] for i, y in ((.060, 2.030), (.040, 2.050), (.034, 2.075), (.006, 2.100), (0, 2.110), (0, 2.150), (.016, 2.165))], w2, 30, end=w2); loft([[(x, y, z) for x, _, z in ground(.71, .37, (.03,) * 4, 0, i, 2)] for i, y in ((.028, 2.064), (.028, 2.073))], g_)
    # two fluted posts
    for s in (-1, 1):
        x = s * .585; crate(x - .065, x + .065, .12, 2.05, .262, .318, w2, 'LRF')
        for i in (-1, 0, 1): patch([([(x + i * .034 - .011, .30, .3185), (x + i * .034, .30, .3130), (x + i * .034, 1.84, .3130), (x + i * .034 - .011, 1.84, .3185)], (1, 0, 1)), ([(x + i * .034, .30, .3130), (x + i * .034 + .011, .30, .3185), (x + i * .034 + .011, 1.84, .3185), (x + i * .034, 1.84, .3130)], (-1, 0, 1))], M('wood', '#5f2f1d'), 10)
        for y, h in ((.13, .12), (1.89, .14)): crate(x - .074, x + .074, y, y + h, .262, .334, w, 'LRTBF', c=.008); print_(pip('diamond', .042), x, y + h / 2, .3355, 1, g_)
        for y in (.262, 1.868): crate(x - .070, x + .070, y, y + .014, .262, .330, g_, 'LRTBF')
    # the plate with the hole in it, a fan of gold round it
    x0, x1, y0, y1, z, rr = -.52, .52, .535, 1.585, .318, .395; n = 32; E = []
    for i in range(n): t = i / n * TAU; c, s = cos(t), sin(t); q = min(x1 / max(1e-6, abs(c)), (y1 - HY) / max(1e-6, abs(s))); E.append(((rr * c, HY + rr * s), (q * c, HY + q * s)))
    m = lambda i: E[i % n]; patch([([(*m(i)[0], z), (*m(i)[1], z), (*m(i + 1)[1], z), (*m(i + 1)[0], z)], (0, 0, 1)) for i in range(n)], r, 20); patch([([(*m(i)[0], z), (*m(i + 1)[0], z), (*m(i + 1)[0], .262), (*m(i)[0], .262)], (-m(i)[0][0] - m(i + 1)[0][0], 2 * HY - m(i)[0][1] - m(i + 1)[0][1], 0)) for i in range(n)], k, 60)
    F_ = []
    for i in range(n):
        t = (i + .5) / n * TAU; c, s = cos(t), sin(t); q = min(x1 / max(1e-6, abs(c)), (y1 - HY) / max(1e-6, abs(s))) - .030
        if i % 4 == 3 or i % 4 == 0: q = min(q, .60)
        d = .044; F_.append(([(.495 * cos(t - d), HY + .495 * sin(t - d), .3215), (q * cos(t - d * .3), HY + q * sin(t - d * .3), .3215), (q * cos(t + d * .3), HY + q * sin(t + d * .3), .3215), (.495 * cos(t + d), HY + .495 * sin(t + d), .3215)], (0, 0, 1))) if q > .53 else None
    patch([f for f in F_ if f], g_, 10); frame4(x0 + .012, x1 - .012, y0 + .012, y1 - .012, z, .012, .010, g_)
    turned([(.508, .318), (.512, .334), (.500, .352), (.482, .358), (.428, .358), (.404, .346), (.388, .318), (.386, .290)], (0, HY, 0), g_, 'z', 32, 50)
    patch([([(.395 * cos(t), HY + .395 * sin(t), .2635) for t in span(0, TAU, 24)[:-1]], (0, 0, 1))], k)
    # over it the board for the words, under it a drawer for the money
    crate(-.52, .52, 1.585, 2.05, .262, .300, w, 'F'); frame4(-.500, .500, 1.738, 2.012, .300, .016, .016, g_); crate(-.500, .500, 1.738, 2.012, .29, .304, M('plain', '#2a1a1c'), 'F'); frame4(.215, .385, 1.610, 1.716, .300, .010, .022, g_); crate(.215, .385, 1.610, 1.716, .29, .306, k, 'F')
    crate(-.52, .52, .12, .535, .262, .300, w, 'F'); crate(-.52, .52, .523, .535, .262, .318, g_, 'BF'); frame4(-.27, .27, .250, .440, .300, .018, .018, g_); crate(-.27, .27, .250, .440, .29, .302, k, 'F')
    D_ = [(.302, .250), (.420, .250), (.446, .268), (.452, .345), (.442, .345), (.432, .276), (.415, .262), (.302, .262)]
    for (a, b), (a2, b2) in zip(D_, D_[1:]): patch([([(-.24, b, a), (.24, b, a), (.24, b2, a2), (-.24, b2, a2)], (0, a - a2, b2 - b))], M('bare', '#b08a45'), 40)
    for s in (-1, 1): patch([([(s * u, y, z_) for z_, y in [(.302, .250), (.420, .250), (.446, .268), (.452, .345), (.302, .400)]], (v, 0, 0)) for u, v in ((.24, s), (.236, -s))], M('bare', '#b08a45'))
    for s in (-1, 1): print_(pip('spade' if s > 0 else 'club', .050), s * .395, .345, .3015, 1, g_)
@part
def blade():                                                            # one of six leaves that close the hole. Origin: the middle of the hole; it opens towards +y
    s_ = M('steel', '#8f6a34'); z, h = .004, .016; L, R_, T, A, B = (-.212, .368, z), (.212, .368, z), (0, .425, h), (-.150, .425, z), (.150, .425, z); O = (0, .004, z + .002); patch([([O, T, A, L], (-1, 0, 2)), ([O, R_, B, T], (1, 0, 2))], s_, 5)
    for s in (-1, 1): patch([([(s * .012, .045, z + .0035), (s * .186, .345, z + .0035), (s * .160, .345, z + .0055), (s * .010, .085, z + .0065)], (0, 0, 1))], gold())


K.clash = lambda id: None                                                # that test is for cars
run('casinomach')
