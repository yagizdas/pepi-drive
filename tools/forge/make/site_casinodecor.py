"""Signs, bulbs, letters, the bar, the cashier's cage, the curtain behind the stage of the casino (src/art/casino/decor.js puts them up). Letters and suits are drawn twice, here with their sides and there as paint: tables GLYPH and SUIT in decor.js"""
import sys, os, re, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import site_ as ST
from mathutils import Euler
from mathutils.geometry import tessellate_polygon
_js = open(K.F.REPO + '/src/art/casino/decor.js', encoding='utf8').read(); GLYPH, SUIT = (json.loads(re.search(n + r' = ([\{\[].*?[\}\]]);', _js, re.S).group(1)) for n in ('GLYPH', 'SUIT'))
# ------------------------------------------------------------------ shapes that leave out what nobody sees (as in site_moteldecor.py)
class move:
    """with move((x, y, z), (rx, ry, rz)): ...      everything in it is turned (degrees) and moved"""
    def __init__(s, to=(0, 0, 0), rot=(0, 0, 0)): s.t = np.array(to, float); s.M = np.array(Euler([math.radians(a) for a in rot]).to_matrix(), float).T
    def __enter__(s): s.a, s.b = K._raw, ST._raw; f = lambda P, N, I, mat, UV=None: s.a(np.asarray(P, float) @ s.M + s.t, np.asarray(N, float) @ s.M, I, mat); K._raw = ST._raw = f
    def __exit__(s, *a): K._raw, ST._raw = s.a, s.b


def quads(l, mat, both=False):
    """flat faces of 3 or more points, against the clock seen from outside. both: seen from both sides"""
    P, N, I = [], [], []
    for f in l + ([f[::-1] for f in l] if both else []):
        f = [v3(p) for p in f]; n = sum((np.cross(f[i] - f[0], f[i + 1] - f[0]) for i in range(1, len(f) - 1)), np.zeros(3)); o = len(P); P += f; N += [unit(n)] * len(f); I += [x for i in range(1, len(f) - 1) for x in (o, o + i, o + i + 1)]
    K._raw(P, N, I, mat)


F6 = {'l': ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), 'r': ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), 'b': ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), 't': ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), 'k': ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), 'f': ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))}
def case(size, at_, mat, skip='', only=None, rot=None, inside=False):
    """a sharp box without the faces named in skip: l(eft, -x) r(ight) b(ottom) t(op) k (the back, -z) f(ront). only: just these. inside: seen from within"""
    if rot:
        with move(at_, rot): return case(size, (0, 0, 0), mat, skip, only, None, inside)
    x, y, z = (s / 2 for s in size); a, b, c = at_; p = lambda i, j, k: (a + i * x, b + j * y, c + k * z); l = [[p(*q) for q in f] for n, f in F6.items() if (n in only if only else n not in skip)]; quads([f[::-1] for f in l] if inside else l, mat)
def soft(size, at_, mat, c=.006, skip='', rot=None):
    """a box with its edges broken by c, seen from above and from its sides: 5 faces and the bevels between them (28 triangles). skip: faces as in case()"""
    if rot:
        with move(at_, rot): return soft(size, (0, 0, 0), mat, c, skip)
    x, y, z = (s / 2 for s in size); a, b, d = at_; c = min(c, min(x, y, z) * .8); q = lambda i, j, k: (a + i, b + j, d + k); X, Y, Z = x - c, y - c, z - c; l = []; A = {'l': -1, 'r': 1, 'b': -1, 't': 1, 'k': -1, 'f': 1}
    def face(ps, n): ps = [v3(p) for p in ps]; w = np.cross(ps[1] - ps[0], ps[2] - ps[0]); l.append(ps if w.dot(v3(n)) > 0 else ps[::-1])
    for f in 'lrbtkf':
        if f in skip: continue
        s = A[f]
        if f in 'lr': face([q(s * x, -Y, -Z), q(s * x, -Y, Z), q(s * x, Y, Z), q(s * x, Y, -Z)], (s, 0, 0))
        elif f in 'bt': face([q(-X, s * y, -Z), q(X, s * y, -Z), q(X, s * y, Z), q(-X, s * y, Z)], (0, s, 0))
        else: face([q(-X, -Y, s * z), q(X, -Y, s * z), q(X, Y, s * z), q(-X, Y, s * z)], (0, 0, s))
    E = [('t', 'f'), ('t', 'k'), ('t', 'l'), ('t', 'r'), ('f', 'l'), ('f', 'r'), ('k', 'l'), ('k', 'r'), ('b', 'f'), ('b', 'k'), ('b', 'l'), ('b', 'r')]; ax = {'l': 0, 'r': 0, 'b': 1, 't': 1, 'k': 2, 'f': 2}; H, L = (x, y, z), (X, Y, Z)
    for f, g_ in E:
        if f in skip or g_ in skip: continue
        i, j = ax[f], ax[g_]; k = 3 - i - j; ps = []
        for e, hi, lo in ((-1, i, j), (1, i, j), (1, j, i), (-1, j, i)):
            p = [0, 0, 0]; p[k] = e * L[k]; p[hi] = (A[f] if hi == i else A[g_]) * H[hi]; p[lo] = (A[f] if lo == i else A[g_]) * L[lo]; ps.append(q(*p))
        n = [0, 0, 0]; n[i] = A[f]; n[j] = A[g_]; face(ps, n)
    quads(l, mat)


def pipe(pts, rad, mat, seg=6, r=0., n=2, caps=''):
    """a pipe through the points, round to the eye however few sides it has. r: radius of its bends (n steps each), 0 = mitred. caps: 'a' closes its beginning, 'b' its end"""
    Q = [v3(pts[0])]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        a, p, b = v3(a), v3(p), v3(b); u, v = unit(a - p), unit(b - p); w = math.acos(clamp(float(u.dot(v)), -1, 1))
        if not r or w > 3.1: Q.append(p); continue
        d = min(r / math.tan(w / 2), np.linalg.norm(a - p) * .49, np.linalg.norm(b - p) * .49); A, B = p + u * d, p + v * d; Q += [A * (1 - t) ** 2 + p * 2 * t * (1 - t) + B * t * t for t in span(0, 1, n)]
    Q.append(v3(pts[-1])); T = [unit(b - a) for a, b in zip(Q, Q[1:])]; d = unit(np.cross(T[0], (0, 1, 0) if abs(T[0][1]) < .9 else (0, 0, 1))); P, N, I = [], [], []
    for i, p in enumerate(Q):
        t = T[max(0, i - 1)]; u = T[min(i, len(T) - 1)]; m = unit(t + u); e = np.cross(t, d)
        for k in range(seg):
            a = (k + .5) / seg * TAU; q = d * cos(a) + e * sin(a); P.append(p + rad * (q - t * float(q.dot(m)) / float(t.dot(m)))); N.append(unit(q - m * float(q.dot(m))))
        d = unit(d - u * float(d.dot(u))) if abs(float(d.dot(u))) < .9 else unit(np.cross(u, e))
        if i:
            for k in range(seg): a, b = (i - 1) * seg + k, (i - 1) * seg + (k + 1) % seg; I += [a, b, b + seg, a, b + seg, a + seg]
    for c, i, s in (('a', 0, -1), ('b', len(Q) - 1, 1)):
        if c in caps: o = len(P); P += P[i * seg:i * seg + seg]; N += [T[0] * -1 if s < 0 else T[-1]] * seg; I += [x for k in range(1, seg - 1) for x in ((o, o + k + 1, o + k) if s < 0 else (o, o + k, o + k + 1))]
    K._raw(P, N, I, mat)


def stud(p, n, rad, mat, k=6, high=.35):
    """the head of a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    N = [unit(n + (q - p) / rad * .9) for q in c]; K._raw([t] + c, [n] + N, [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)


def disc(p, rad, mat, seg=10, deep=0., rim=None):
    """a round plate that looks to +z, its edge goes back by deep"""
    c = [(p[0] + rad * cos(i / seg * TAU), p[1] + rad * sin(i / seg * TAU), p[2]) for i in range(seg)]; quads([c], mat)
    if deep: P, N, I = [], [], []; [(P.extend([q, (q[0], q[1], p[2] - deep)]), N.extend([(cos(i / seg * TAU), sin(i / seg * TAU), 0)] * 2), I.extend([2 * i, 2 * i + 1, (2 * i + 3) % (2 * seg), 2 * i, (2 * i + 3) % (2 * seg), (2 * i + 2) % (2 * seg)])) for i, q in enumerate(c)]; K._raw(P, N, I, rim or mat)
def turned(pts, seg, mat, at_=(0, 0, 0)):
    """turned about y: [(radius, height), ...] with the outside to the right of the way one goes. Open at its ends"""
    P, N, I = [], [], []; D = [unit(np.array([b[1] - a[1], a[0] - b[0]], float)) for a, b in zip(pts, pts[1:])]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        na = unit(D[i] + D[i - 1]) if i and D[i].dot(D[i - 1]) > .6 else D[i]; nb = unit(D[i] + D[i + 1]) if i < len(D) - 1 and D[i].dot(D[i + 1]) > .6 else D[i]; o = len(P)
        for k in range(seg + 1):
            c, s = cos(k / seg * TAU), sin(k / seg * TAU)
            for (r, y), n in ((a, na), (b, nb)): P.append((at_[0] + r * c, at_[1] + y, at_[2] - r * s)); N.append((n[0] * c, n[1], -n[0] * s))
        for k in range(seg):
            j = o + k * 2
            if a[0] > 1e-6: I += [j, j + 2, j + 3 if b[0] > 1e-6 else j + 1]
            if b[0] > 1e-6: I += [j, j + 3, j + 1]
    K._raw(P, N, I, mat)


def rim(o, z0, z1, mat, inside=False):
    """the edge of an outline [(x, y), ...] (against the clock) from z0 to z1. inside: that of a hole"""
    n = len(o); E = [unit(np.array([o[(i + 1) % n][1] - o[i][1], o[i][0] - o[(i + 1) % n][0], 0.])) for i in range(n)]; P, N, I = [], [], []
    for i in range(n):
        j = (i + 1) % n; na = unit(E[i] + E[i - 1]) if E[i].dot(E[i - 1]) > .8 else E[i]; nb = unit(E[i] + E[j]) if E[i].dot(E[j]) > .8 else E[i]; k = len(P); s = -1 if inside else 1
        P += [(*o[i], z1), (*o[i], z0), (*o[j], z0), (*o[j], z1)]; N += [na * s, na * s, nb * s, nb * s]; I += [k, k + 2, k + 1, k, k + 3, k + 2] if inside else [k, k + 1, k + 2, k, k + 2, k + 3]
    K._raw(P, N, I, mat)
def band(o, i, z, mat): quads([[(*o[k], z), (*o[(k + 1) % len(o)], z), (*i[(k + 1) % len(o)], z), (*i[k], z)] for k in range(len(o))], mat)      # between two outlines
def flat(ls, z, mat):
    """a flat face with holes, looks to +z"""
    V = [(*p, z) for l in ls for p in l]; I = []
    for a, b, c in tessellate_polygon([[Vector((*p, 0)) for p in l] for l in ls]): w = np.cross(np.subtract(V[b], V[a]), np.subtract(V[c], V[a]))[2]; I += [a, b, c] if w > 0 else [a, c, b]
    K._raw(V, [(0, 0, 1)] * len(V), I, mat)
def both(f):
    f()
    with move((0, 0, 0), (0, 180, 0)): f()


IRON = lambda c='#8b8d88': M('steel', c); ZINC = lambda c='#a5a69d': M('bare', c); DARK_ = lambda c='#2c2a27': M('plain', c); W_ = lambda c='#8a7352': M('wood', c); TIN = lambda c='#ffffff', n=None: M('sheet', c, n); RUB = lambda c='#35302b': M('plastic', c); SKIN = lambda c: M('plain', c)
def tabs(pts, k=1.): return [(x * k, y * k) for x, y in pts]
def ngon(n, r, x=0, y=0, a0=.5): return [(x + r * cos((i + a0) / n * TAU), y + r * sin((i + a0) / n * TAU)) for i in range(n)]
def slab(o, z0, z1, mat, holes=(), edge=None): rim(o, z0, z1, edge or mat); [rim(h, z0, z1, edge or mat, True) for h in holes]; flat([o, *holes], z1, mat)      # cut out of a sheet, looks to +z, nothing behind
def lying(pts, seg, mat, at_=(0, 0, 0)):                               # turned about z (out of the wall): [(radius, height over the wall), ...] from the rim inwards
    with move(at_, (90, 0, 0)): turned(pts, seg, mat)
def along(pts, seg, mat, at_=(0, 0, 0)):                               # turned about x: [(radius, x), ...] from left to right
    with move(at_, (0, 0, -90)): turned(pts, seg, mat)


def sz(l): return [(x * .01, y * .01) for x, y in l]
def ccw(o): return o if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1])) > 0 else o[::-1]
def ext(o, x0, x1, mat, caps='lr', end=None):
    """an outline [(z, y), ...] pulled along x. end: what its ends are made of"""
    with move((0, 0, 0), (0, 90, 0)):
        q = ccw([(-z, y) for z, y in o]); rim(q, x0, x1, mat)
        if 'r' in caps: flat([q], x1, end or mat)
    if 'l' in caps:
        with move((0, 0, 0), (0, -90, 0)): flat([ccw(o)], -x0, end or mat)
def leaf(w, h, at_, mat, tilt=0.): c, s = cos(math.radians(tilt)), sin(math.radians(tilt)); quads([[(at_[0] + x * c - y * s, at_[1] + x * s + y * c, at_[2]) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]], mat)
def rect(w, h, x=0, y=0): return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
def lift(a, za, b, zb, mat): quads([[(*a[k], za), (*a[(k + 1) % len(a)], za), (*b[(k + 1) % len(a)], zb), (*b[k], zb)] for k in range(len(a))], mat)      # between two outlines at two heights
def cushion(w, h, x, y, z0, z1, e, mat): a, b = rect(w, h, x, y), rect(w - 2 * e, h - 2 * e, x, y); lift(a, z0, b, z1, mat); flat([b], z1, mat)
BRASS = lambda c='#a98a4c': M('bare', c); OAK, PINE = '#6f5236', '#8f7048'; C = lambda c='#ffffff': M('sheet', c, 'c'); LIGHT = lambda c='#ffffff': M('sheet', c, 'light')

GOLD = lambda c='#ffffff': M('sheet', c, 'gold'); RED = lambda c='#ffffff': M('sheet', c, 'red'); DARKW, MIDW = '#6e4028', '#96603a'; VELVET = lambda c='#ffffff': M('plain', c, 'red')
def inset(o, d):
    """an outline with right angles (against the clock), every edge moved inwards by d"""
    n = len(o); r = []
    for k in range(n):
        a, p, b = o[k - 1], o[k], o[(k + 1) % n]; u = unit(np.array([p[0] - a[0], p[1] - a[1]], float)); v = unit(np.array([b[0] - p[0], b[1] - p[1]], float)); m = np.array([-u[1], u[0]]) + np.array([-v[1], v[0]]); r.append((p[0] + m[0] * d, p[1] + m[1] * d))
    return r
def steps(w, h, e, f): w /= 2; return [(-w, f), (-w + e, f), (-w + e, 0), (w - e, 0), (w - e, f), (w, f), (w, h - f), (w - e, h - f), (w - e, h), (-w + e, h), (-w + e, h - f), (-w, h - f)]      # a plate with a step in each corner
def grid(P, mat, back=False):
    """a cloth: rows of points, shaded smoothly, seen from the side where rows run up and points to the right"""
    P = np.array(P, float); m, n, _ = P.shape; du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); I = []
    for j in range(m - 1):
        for i in range(n - 1): a = j * n + i; I += [a, a + 1, a + n + 1, a, a + n + 1, a + n]
    K._raw(P.reshape(-1, 3), N.reshape(-1, 3), I, mat)
    if back: K._raw(P.reshape(-1, 3), -N.reshape(-1, 3), [I[k + q] for k in range(0, len(I), 3) for q in (0, 2, 1)], mat)


# ------------------------------------------------------------------ letters and suits: 1 high, 10 cm deep, with a raised edge. 0 is the lower left corner of a letter, the middle of a suit
@part
def letters():
    for ch, q in GLYPH.items():
        ls = [[(x * .01, y * .01) for x, y in l] for l in q[1:]]
        with piece('l_' + ch): rim(ls[0], 0, .1, M('sheet', '#b0aca4', 'side')); [rim(l, 0, .1, M('sheet', '#8c8880', 'side'), True) for l in ls[1:]]; flat(ls, .03, M('sheet', '#ffffff', 'face'))
@part
def suits():
    for k, q in SUIT.items():
        o = [(x * .01, y * .01) for x, y in q]; i = [(x * .84, y * .84 + (-.0 if k != 'heart' else .01)) for x, y in o]; c = M('sheet', '#ffffff', 'c')
        with piece('s_' + k): rim(o, 0, .05, M('sheet', '#a0a0a0', 'c')); lift(o, .05, i, .1, c); flat([i], .1, c)


# ------------------------------------------------------------------ the sign on the roof and the one at the road
def blade(c, a, w, r0, r1, sx, sy, z, mat, sides=(1, -1)):
    """a ray of a sun with a ridge"""
    p = lambda r, e: (c[0] + sx * r * cos(a + e), c[1] + sy * r * sin(a + e)); A, B, T, m = p(r0, -w), p(r0, w), p(r1, 0), p(r0 * 1.02, 0)
    for s in sides: quads([[(*A, 0), (*T, 0), (*m, s * z)][::s], [(*m, s * z), (*T, 0), (*B, 0)][::s]], mat)
def face(o, z1, t, deep, e):
    i = inset(o, t); band(o, i, z1, GOLD()); rim(i, z1 - deep, z1, GOLD('#8c8c8c'), True); flat([i], z1 - deep, RED('#d8d8d8'))
@part
def panel():                                                            # 8.4 x 1.45: 0 is the middle of its foot. Its words and bulbs are signs
    o = steps(8.4, 1.45, .18, .16); rim(o, -.15, .15, GOLD('#c4c4c4')); face(o, .15, .045, .10, 0)
    with move((0, 0, 0), (0, 180, 0)): flat([o], .15, RED('#7c7c7c')); [case((8.2, .06, .03), (0, y, .165), IRON('#5b5c5a'), 'k') for y in (.34, 1.10)]
@part
def sun_():                                                             # rises behind the panel
    c = (0, 1.34)
    for k in range(11): a = math.radians(10 + k * 16); blade(c, a, .15, .26, 1. if k % 2 == 0 else .76, 1.75, .86, .07, GOLD('#ffffff' if k % 2 == 0 else '#d6d6d6'))
    d = [(.56 * cos(k / 10 * PI), c[1] + .40 * sin(k / 10 * PI)) for k in range(11)] + [(-.56, 1.25), (.56, 1.25)]; d2 = [(x * .86, c[1] + (y - c[1]) * .86) for x, y in d]
    for e in (0, 180):
        with move((0, 0, 0), (0, e, 0)): rim(d, 0, .07, GOLD('#b0b0b0')); band(d, d2, .07, GOLD()); flat([d2], .064, RED())
@part
def medal():                                                            # a coin for a suit to lie on, .5 in radius
    o, i = ngon(18, .5), ngon(18, .43); rim(o, 0, .05, GOLD('#a8a8a8')); band(o, i, .05, GOLD()); flat([i], .035, M('sheet', '#ffffff', 'light'))
@part
def pole():                                                             # 1 high, gets stretched
    channel(1, [(-.065, -.065), (.065, -.065), (.065, -.05), (.012, -.05), (.012, .05), (.065, .05), (.065, .065), (-.065, .065), (-.065, .05), (-.012, .05), (-.012, -.05), (-.065, -.05)], (0, .5, 0), IRON('#77786f'), (90, 0, 0))
@part
def polefix():                                                          # 0 is the middle of the pole on the roof: a foot, a strut to the back, two plates to the sign
    c = IRON('#6c6d66'); case((.30, .03, .30), (0, .015, 0), c, 'b'); pipe([(0, 1.75, -.06), (0, .06, -1.35)], .024, c, 5); case((.16, .05, .2), (0, .025, -1.36), c, 'b'); [case((.20, .10, .03), (0, y, .078), c, '') for y in (1.29, 2.05)]
@part
def board():                                                            # 3.4 x 1.15, two faces: 0 is the middle of its foot, the top of the mast
    o = steps(3.4, 1.15, .11, .10); rim(o, -.15, .15, GOLD('#c4c4c4')); both(lambda: face(o, .15, .035, .06, 0)); case((.36, .20, .36), (0, -.06, 0), IRON('#6c6d66'), 't')
@part
def card():                                                             # .46 x .64, 2 cm thick: 0 is its middle
    a, b, r = .23, .32, .045; o = [(a - r, -b), (a, -b + r), (a, b - r), (a - r, b), (-a + r, b), (-a, b - r), (-a, -b + r), (-a + r, -b)]; w = M('sheet', '#efe6cc'); rim(o, -.01, .01, w); both(lambda: flat([o], .01, w))


# ------------------------------------------------------------------ bulbs, the front
@part
def chan():                                                             # a gutter for bulbs, 1 long and .15 high
    ext([(0, -.075), (.055, -.075), (.055, -.062), (.018, -.062), (.018, .062), (.055, .062), (.055, .075), (0, .075)], -.5, .5, GOLD())
@part
def fan():                                                              # half of a rising sun, to the right of 0: .95 x .38
    for k in range(5): a = math.radians(9 + k * 18); blade((0, .035), a, .125, .30, 1. if k % 2 == 0 else .80, .95, .36, .05, GOLD('#ffffff' if k % 2 == 0 else '#cfcfcf'), (1,))
    d = [(0, .03)] + [(.26 * sin(k / 5 * PI / 2), .03 + .20 * cos(k / 5 * PI / 2)) for k in range(6)]; d = ccw(d); rim(d, 0, .05, GOLD('#a8a8a8')); flat([d], .05, RED()); case((.97, .035, .045), (.485, .0175, .0225), GOLD('#dcdcdc'), 'kl')
def gilt(w, h, t, c):
    o, a, b, i = (rect(w - 2 * d, h - 2 * d) for d in (0, t * .3, t * .7, t)); rim(o, 0, .022, c); lift(o, .022, a, .036, c); lift(a, .036, b, .020, c); lift(b, .020, i, .014, c)
@part
def frames():                                                           # gilded. What lies in them is .1 smaller
    g_ = M('wood', '#ffffff', 'frame')
    for n, w, h in (('wide', .98, .70), ('high', .66, .90), ('small', .46, .36)):
        with piece('f_' + n): gilt(w, h, .05 if n != 'small' else .035, g_)
@part
def case_():                                                            # the house rules beside the door, .80 x 1.06, with a small roof: 0 is its middle
    w = W_(MIDW); o, i = rect(.80, 1.06), rect(.68, .94); rim(o, 0, .05, w); lift(o, .05, i, .03, w); quads([[(-.45, .50, .11), (.45, .50, .11), (.45, .60, 0), (-.45, .60, 0)], [(-.45, .48, .11), (.45, .48, .11), (.45, .50, .11), (-.45, .50, .11)], [(-.45, .48, 0), (.45, .48, 0), (.45, .48, .11), (-.45, .48, .11)], [(-.45, .48, .11), (-.45, .50, .11), (-.45, .60, 0), (-.45, .48, 0)], [(.45, .48, 0), (.45, .60, 0), (.45, .50, .11), (.45, .48, .11)]], RED('#c8c8c8'))


# ------------------------------------------------------------------ the bar. z 0 is the front of its body, y 0 the floor
@part
def bar_bay():                                                          # .9 wide, eight of them
    w, d, b = W_(MIDW), W_(DARKW), BRASS('#b08d4a'); case((.9, 1.01, .02), (0, .505, -.01), d, 'kbtlr'); case((.9, .11, .022), (0, .055, .011), b, 'kblr'); case((.9, .075, .03), (0, .9725, .015), w, 'ktlr')
    o, i = rect(.70, .74, 0, .525), rect(.66, .70, 0, .525); rim(o, 0, .024, GOLD('#b8b8b8')); lift(o, .024, i, .008, GOLD())
    for c in range(3):
        for r in range(2): cushion(.22, .35, -.22 + c * .22, .35 + r * .35, .004, .030, .05, M('plastic', '#ffffff', 'red'))
    for x in (-.11, .11): stud((x, .525, .010), (0, 0, 1), .012, b, 5, .7)
@part
def bar_pil():
    w = W_(MIDW); case((.13, .82, .030), (0, .52, .015), w, 'kbt'); case((.045, .62, .008), (0, .52, .034), W_(DARKW), 'kbt'); cushion(.15, .07, 0, .90, .03, .05, .012, GOLD()); cushion(.15, .07, 0, .145, .03, .046, .012, GOLD('#d0d0d0')); rim(rect(.15, .07, 0, .90), 0, .03, GOLD('#b0b0b0')); rim(rect(.15, .07, 0, .145), 0, .03, GOLD('#b0b0b0'))
@part
def bar_top():                                                          # 1 long, .78 deep, gets stretched: 0 is the middle of its underside
    ext([(-.39, 0), (.37, 0), (.388, .012), (.392, .030), (.388, .048), (.365, .06), (-.37, .06), (-.39, .048)], -.5, .5, W_('#8a4e30')); case((1, .010, .006), (0, .030, .3935), BRASS('#c09a50'), 'klr')
@part
def bar_rear():                                                         # the keeper's side, 1.8 wide: open shelves, seen from behind (+z)
    w, d = W_(MIDW), DARK_('#1c1310'); o, a, b = rect(1.8, 1.01, 0, .505), rect(.80, .74, -.43, .53), rect(.80, .74, .43, .53); flat([o, a, b], 0, w)
    for q in (a, b): rim(q, -.06, 0, W_(DARKW), True); flat([q], -.06, d)
    [case((.80, .025, .055), (x, .52, -.03), w, 'klr') for x in (-.43, .43)]
@part
def bar_side():                                                         # .58 wide
    w = W_(MIDW); flat([rect(.58, 1.01, 0, .505)], 0, W_(DARKW)); cushion(.44, .74, 0, .53, 0, .018, .03, w); case((.58, .11, .018), (0, .055, .009), BRASS('#b08d4a'), 'kblr')
@part
def rail_(): pipe([(-.5, 0, 0), (.5, 0, 0)], .021, BRASS('#c9a252'), 6, caps='ab')      # for feet, 1 long
@part
def railfoot(): b = BRASS('#a98a4c'); pipe([(0, -.05, 0), (0, -.03, .07), (0, .0, .10)], .012, b, 4); disc((0, -.05, .006), .03, b, 6, .006); ring(.026, .006, (0, 0, .10), b, 'x', seg=6, n=3)


# ------------------------------------------------------------------ the wall behind it. z 0 is the wall
@part
def bb_tile(): case((1, 1, .018), (0, .5, .009), M('tile', '#ffffff', 'tile'), 'kbtlr')
@part
def bb_pil():                                                           # 1.80 high
    w = W_(MIDW); case((.13, 1.62, .045), (0, .90, .0225), w, 'kbt'); [case((.016, 1.40, .008), (x, .90, .049), W_(DARKW), 'kbt') for x in (-.035, 0, .035)]; z = .0
    for y, h, t in ((1.755, .09, .075), (.05, .10, .07)): rim(rect(.17, h, 0, y), 0, t - .02, GOLD('#b0b0b0')); cushion(.17, h, 0, y, t - .02, t, .018, GOLD())
@part
def bb_cor(): ext([(0, 0), (.06, 0), (.06, .05), (.10, .07), (.10, .10), (.15, .15), (.15, .18), (0, .18)], -.5, .5, W_(MIDW)); case((1, .022, .008), (0, .025, .064), GOLD(), 'klr')      # 1 long
@part
def bb_shelf():                                                         # 2.3 x .035 x .24: 0 is the middle of its underside
    case((2.3, .035, .236), (0, .0175, -.002), W_(MIDW), 'k'); case((2.3, .024, .005), (0, .0175, .1185), BRASS('#c09a50'), 'k')
    for x in (-.95, 0, .95): slab_ = [(-.12, 0), (-.12, -.15), (-.09, -.145), (-.06, -.06), (.02, -.03), (.09, -.02), (.09, 0)]; ext(slab_, x - .012, x + .012, BRASS('#a98a4c'))
@part
def mframe():                                                           # round the mirror: inside .78 x 1.17
    o, i = rect(.90, 1.27), rect(.78, 1.17); rim(o, 0, .045, GOLD('#b0b0b0')); lift(o, .045, rect(.86, 1.23), .062, GOLD()); lift(rect(.86, 1.23), .062, i, .035, GOLD()); rim(i, 0, .035, GOLD('#8c8c8c'), True)
@part
def barsign():                                                          # 1.8 x .66: 0 is the middle of its foot
    o = steps(1.8, .66, .07, .06); rim(o, 0, .09, GOLD('#b0b0b0')); i = inset(o, .025); band(o, i, .09, GOLD()); rim(i, .05, .09, GOLD('#8c8c8c'), True); flat([i], .05, RED('#c0c0c0'))


# ------------------------------------------------------------------ what hangs
@part
def shade():                                                            # of red glass with a fringe: 0 is its lower edge, the lamp is .08 over it
    c, g_ = M('plastic', '#ffffff', 'red'), GOLD(); n = 11; turned([(.300, .035), (.245, .155), (.045, .25)], n, c); turned([(.045, .24), (.290, .035)], n, M('plain', '#e9c48c')); turned([(.298, .0), (.302, .05)], n, g_); turned([(.290, .05), (.294, .0)], n, GOLD('#9c8a68')); turned([(.05, .245), (.045, .285), (.008, .315)], 6, BRASS('#b08d4a')); turned([(.0, .10), (.035, .15), (.02, .25)], 5, BRASS('#8d7340'))
@part
def cord(): pipe([(0, 0, 0), (0, 1, 0)], .007, M('plastic', '#5a2a24'), 4)
@part
def rose(): turned([(.065, -.03), (.065, 0)], 7, BRASS('#a98a4c')); turned([(0, -.045), (.065, -.03)], 7, BRASS('#a98a4c'))      # where a cord leaves the ceiling
@part
def pendant():                                                          # over a table, 1.5 x .44: 0 is the middle of its foot. Two faces
    o = steps(1.5, .44, .06, .05); i = inset(o, .025); rim(o, -.03, .03, GOLD('#b0b0b0')); both(lambda: (band(o, i, .03, GOLD()), rim(i, .018, .03, GOLD('#8c8c8c'), True), flat([i], .018, RED('#c0c0c0')))); case((.10, .05, .05), (0, .465, 0), BRASS('#a98a4c'), 'b')


# ------------------------------------------------------------------ the cashier. z 0 is the wall, y 0 the floor
@part
def cage():                                                             # beside the machine, to the right of 0: .46 wide, 2.3 high, 12 cm deep
    w, d, b = W_(MIDW), W_(DARKW), BRASS('#c09a50')
    for x in (.035, .425): case((.07, 2.3, .07), (x, 1.15, .08), w, 'bt'); cushion(.09, .09, x, 1.10, .115, .125, .012, GOLD())
    case((.32, 1.02, .03), (.23, .51, .065), d, 'kblrt'); cushion(.26, .74, .23, .55, .08, .098, .03, w); [case((.32, .05, .05), (.23, y, .08), w, 'klr') for y in (1.06, 2.27)]; case((.32, .02, .02), (.23, 1.98, .08), b, 'klr')
    for k in range(5): pipe([(.095 + k * .0675, 1.08, .08), (.095 + k * .0675, 2.25, .08)], .008, b, 4)
    for k in range(4): x = .129 + k * .0675; quads([[(x - .022, 2.06, .084), (x, 2.02, .084), (x + .022, 2.06, .084), (x, 2.10, .084)]], GOLD())
@part
def cashhead():                                                         # the board over it, 1 long, .62 high
    ext([(0, 0), (.30, 0), (.315, .02), (.315, .05), (.27, .07), (.27, .50), (.31, .52), (.36, .575), (.36, .62), (0, .62)], -.5, .5, W_(MIDW)); case((1, .012, .006), (0, .506, .30), GOLD(), 'klr'); flat([rect(1, .40, 0, .285)], .276, RED('#b8b8b8'))


# ------------------------------------------------------------------ the stage
@part
def lip(): case((1, .04, .022), (0, -.018, .011), BRASS('#c09a50'), 'klr'); case((1, .012, .018), (0, -.175, .009), GOLD(), 'klr')      # its edge, 1 long: 0 is the edge itself
@part
def folds():                                                            # a curtain, 1 wide and 1 high, hangs along a wall, at most 5 cm deep
    n = 40; r = [[(-.5 + i / n, y, .030 + .024 * sin(i / n * TAU * 10) * (.85 + .15 * y)) for i in range(n + 1)] for y in (0, 1)]; grid(r, VELVET())
@part
def drape():                                                            # drawn to the side and tied, to the right of 0: 2.75 high
    rows = []; n = 11
    for y, w, s in ((0, .44, 0), (.55, .36, 0), (1.05, .17, 0), (1.18, .15, 0), (1.45, .25, .02), (2.1, .48, .03), (2.75, .62, .0)): rows.append([(s * 0 + w * i / n, y, .065 + (.030 if w > .2 else .018) * sin(i / n * TAU * 3.5) + .012 * (w < .2)) for i in range(n + 1)])
    grid(rows, VELVET('#d8d8d8')); case((.19, .07, .05), (.082, 1.115, .085), GOLD(), 'k'); pipe([(.12, 1.10, .11), (.12, 1.04, .115)], .008, GOLD('#d0d0d0'), 4); turned([(.034, -.13), (.028, -.05), (.008, 0)], 6, GOLD(), (.12, 1.05, .115))
@part
def pelmet():                                                           # over the curtain, 1 long: 0 is its upper edge
    case((1, .05, .16), (0, -.025, .08), GOLD('#d0d0d0'), 'klr'); n = 10; low = lambda x: -.30 - .07 * abs(cos(x * TAU)); xs = [-.5 + i / n for i in range(n + 1)]; grid([[(x, low(x), .145 + .010 * sin(i * TAU * .4)) for i, x in enumerate(xs)], [(x, -.05, .140) for x in xs]], VELVET()); grid([[(x, low(x) - .045, .152 + .010 * sin(i * TAU * .4)) for i, x in enumerate(xs)], [(x, low(x) + .01, .152 + .010 * sin(i * TAU * .4)) for i, x in enumerate(xs)]], GOLD())


# ------------------------------------------------------------------ current
@part
def tube1(): pipe([(0, 0, .024), (0, 1, .024)], .011, ZINC('#9a9c94'), 4)       # 1 high, on a wall, gets stretched
@part
def clip(): case((.05, .018, .040), (0, 0, .020), ZINC('#8d8f88'), 'k')
@part
def jbox(): case((.11, .11, .05), (0, 0, .025), IRON('#77786f'), 'k'); stud((0, 0, .05), (0, 0, 1), .01, ZINC(), 4)
@part
def socket():
    soft((.085, .125, .055), (0, 0, .0275), M('plastic', '#cfc3a0'), .008, 'k')
    for y in (-.03, .03): disc((0, y, .0565), .022, M('plastic', '#b8ab86'), 8); quads([[(x - .003, y - .007, .058), (x + .003, y - .007, .058), (x + .003, y + .007, .058), (x - .003, y + .007, .058)] for x in (-.008, .008)], DARK_())


run('casinodecor')