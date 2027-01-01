"""What hangs, stands and lies on a filling station: signs, lamps, pipes, goods (src/art/filling/decor.js puts it up). Its letters are drawn twice, here with their sides and there on the lit face: one table, GLYPH in decor.js"""
import sys, os, re, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import site_ as ST
from mathutils import Euler
from mathutils.geometry import tessellate_polygon
GLYPH = json.loads(re.search(r'GLYPH = (\{.*?\});', open(K.F.REPO + '/src/art/filling/decor.js', encoding='utf8').read(), re.S).group(1))


# ------------------------------------------------------------------ shapes that leave out what nobody sees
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
def grid(o, u, v, n, m, mat):
    """a flat face from corner o along u and v, in n x m pieces: for a wall whose corners lie in the dark while its middle does not"""
    o, u, v = v3(o), v3(u), v3(v); w = unit(np.cross(u, v)); P = [o + u * (i / n) + v * (j / m) for j in range(m + 1) for i in range(n + 1)]; I = []
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; I += [a, a + 1, a + n + 2, a, a + n + 2, a + n + 1]
    K._raw(P, [w] * len(P), I, mat)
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


IRON, WORN, BRASS, INK, PAPER = '#8d8f88', '#a3a29a', '#b09a62', '#26221e', '#cfc6ae'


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
def shade(mat, seg=6, r=.15):                                           # a lamp shade that looks down, 0 is its neck
    turned([(r, -.13), (.045, 0), (0, .01)], seg, mat); turned([(.042, -.008), (r - .003, -.13)], seg, M('plain', '#d8d2bd'))


C1 = lambda c='#ffffff': M('sheet', c, 'c1'); C2 = lambda c='#ffffff': M('sheet', c, 'c2'); ST_ = lambda c='#77797a': M('steel', c); ZINC = lambda c='#b4b5ae': M('bare', c); DARK_ = lambda c='#2c2a27': M('plain', c); W_ = lambda c='#8a7352': M('wood', c); CREAM = lambda c='#d9cfb4': M('sheet', c)


# ------------------------------------------------------------------ the signs
@part
def letters():                                                          # of tin, .42 high, hollow, 5 cm deep: 0 is the lower left corner of each
    for ch, q in GLYPH.items():
        with piece('l_' + ch):
            ls = [[(x * .0042, y * .0042) for x, y in l] for l in q[1:]]; rim(ls[0], .004, .055, CREAM('#b9ae94')); [rim(l, .004, .055, CREAM('#8d8470'), True) for l in ls[1:]]; flat(ls, .04, CREAM('#efe4c8'))


@part
def rail():                                                             # what the letters stand on: 1 m, gets stretched
    for y in (.1, .32): case((1, .022, .018), (0, y, .0), ST_('#5b5c5a'), 'klr')


@part
def board():                                                            # the tall one: 2 x 2.4 x .3, 0 is the middle of its foot. Its faces are signs
    o, i = [[(x, y + 1.92) for x, y in round_rect(w, h, r, 3)] for w, h, r in ((2.0, .9, .26), (1.89, .79, .205))]; D = [(.8, 1.5), (-.8, 1.5), (-.8, .07), (-.73, 0), (.73, 0), (.8, .07)]; d = [(.755, 1.5), (-.755, 1.5), (-.755, .085), (-.71, .045), (.71, .045), (.755, .085)]
    rim(o, -.15, .15, C1('#d8d8d8')); rim(D, -.115, .115, C1('#a8a8a8'))
    def f():
        band(o, i, .15, C2()); rim(i, .125, .15, C2('#a0a0a0'), True); quads([[(*D[k], .115), (*D[(k + 1) % 6], .115), (*d[(k + 1) % 6], .115), (*d[k], .115)] for k in range(1, 6)], C2('#e0e0e0')); rim(d, .09, .115, C2('#a0a0a0'), True)
        for y in (1.29, .79): case((.76, .012, .016), (.35, y, .104), ZINC(), 'klr')
    both(f); case((.5, .04, .4), (0, -.02, 0), ST_('#6c6e6d')); case((1.3, .05, .06), (0, 2.39, 0), ST_('#6c6e6d'), 'b')


@part
def tile():                                                             # a number on two hooks, .21 x .29: its face is a sign. 0 is its middle, its back hangs at z 0
    case((.21, .29, .02), (0, 0, .01), CREAM('#b9ae94'), 'f'); quads([[(x - .007, .12, .027), (x + .007, .12, .027), (x + .007, .172, .027), (x - .007, .172, .027)] for x in (-.06, .06)], ZINC())


@part
def arm():                                                              # a lamp on a bent pipe over a sign, 0 is where it stands on its upper edge, it leans to +z
    pipe([(0, 0, 0), (0, .2, .02), (0, .30, .28), (0, .24, .47)], .016, ST_('#4d4d4b'), 4, .1, 1)
    with move((0, .24, .47), (-24, 0, 0)): shade(C1('#9a9a9a'))


@part
def plate():                                                            # the sign on the edge of the canopy, 2.3 x .56: 0 is its middle, its back is z 0. Its face is a sign
    o, i = round_rect(2.3, .56, .2, 2), round_rect(2.2, .46, .15, 2); rim(o, 0, .09, C1('#c0c0c0')); band(o, i, .09, C2()); rim(i, .07, .09, C2('#a0a0a0'), True)


@part
def tin():                                                              # the edge of a small sign, 1 x 1 x 1, gets stretched. Its back is z 0
    case((1, 1, 1), (0, 0, .5), CREAM('#a59c86'), 'kf')


@part
def blade():                                                            # a sign that stands out from the wall, both faces are signs: .3 x .3 at z .07 to .37
    case((.018, .3, .3), (0, 0, .22), CREAM('#b9ae94'), 'lr'); [pipe([(0, y, 0), (0, y, .08)], .009, ST_('#4d4d4b'), 4) for y in (-.1, .1)]; case((.05, .3, .012), (0, 0, .006), ST_('#4d4d4b'), 'k')


# ------------------------------------------------------------------ lamps and current
@part
def hood():                                                             # one half of the tin over a fluorescent tube: 0 is the ceiling, middle of the tube, x 0 to .79
    w = M('plain', '#d5d2c4'); t = M('sheet', '#8f9188'); L = .79
    for s in (-1, 1):
        q = [(0, -.004, s * .05), (L, -.004, s * .05), (L, -.085, s * .165), (0, -.085, s * .165)]; r = [(a, b + .006, c + s * .006) for a, b, c in q]; quads([q if s > 0 else q[::-1]], w); quads([r[::-1] if s > 0 else r], t); quads([[q[3], q[2], r[2], r[3]] if s > 0 else [r[3], r[2], q[2], q[3]]], t)
    e = [(L, 0, .05), (L, -.085, .165), (L, -.085, -.165), (L, 0, -.05)]; quads([e[::-1]], w); quads([[(a + .006, b, c) for a, b, c in e]], t); case((.03, .05, .05), (L - .02, -.03, 0), w, 'tr')


@part
def wire():                                                             # a pipe along the underside of the canopy, from its back edge (0) over a box to the lamp at x 1.9, z 2.5
    z = ZINC('#9a9c94'); pipe([(.02, -.014, .2), (1.88, -.014, .2)], .012, z, 4); pipe([(1.88, -.014, .2), (1.88, -.014, 2.52)], .012, z, 4); case((.12, .05, .12), (1.88, -.025, .2), ST_('#7f837b'), 't'); [case((.04, .03, .02), (x, -.014, y), z, 't') for x, y in ((.7, .2), (1.88, 1.3))]


@part
def line():                                                             # the cable from the roof of the shop to the canopy: 0 is where it ends at the back edge of the canopy
    for d, y in ((0, .0), (.05, .05)): pipe([(d, y, 0), (d * .6, y - .16, -.8), (d, y - .34, -1.7), (d, y - .32, -2.5), (d, y - .22, -3.1)], .009, DARK_(), 3)
    case((.16, .03, .03), (.025, .02, -.02), W_('#5b4a36'), 'f'); [turned([(.02, 0), (.024, .03), (.012, .05)], 5, M('tile', '#7d5a42'), (x, .03, -.02)) for x in (-.03, .07)]


@part
def head():                                                             # where it leaves the roof: a pipe with a hook, 0 is the roof
    turned([(.09, 0), (.09, .02), (.03, .05)], 6, ZINC('#8f9089')); pipe([(0, .02, 0), (0, .86, 0), (0, .92, .07), (0, .84, .11)], .024, ZINC(), 5, .05, 1, 'b'); case((.2, .035, .035), (.02, .74, .035), W_('#5b4a36'))


@part
def lampwire():                                                         # over a lamp on the wall: 0 is the top of the lamp, goes up .34
    case((.1, .1, .05), (0, .03, .03), ST_('#7f837b'), 'k'); pipe([(0, .07, .022), (0, .36, .022)], .011, ZINC('#9a9c94'), 4); case((.05, .02, .036), (0, .22, .018), ZINC('#9a9c94'), 'k')


@part
def meter():                                                            # behind the house: 0 is the ground
    z = ZINC('#9a9c94'); soft((.34, .46, .1), (0, 1.6, .06), ST_('#8a8d84'), .012, 'k'); case((.36, .02, .13), (0, 1.84, .065), ST_('#7a7d75'), 'k'); disc((0, 1.68, .12), .085, M('bare', '#b9b8ae'), 10, .01); disc((0, 1.68, .1225), .066, M('plain', '#d8d3c0'), 10)
    quads([[(-.05, 1.66, .125), (.05, 1.66, .125), (.05, 1.685, .125), (-.05, 1.685, .125)]], DARK_()); case((.14, .09, .012), (0, 1.48, .114), ST_('#a33a2a'), 'k')
    pipe([(.09, 1.84, .05), (.09, 2.9, .05)], .018, z, 5); pipe([(-.09, -.25, .05), (-.09, 1.38, .05)], .022, z, 5); [case((.1, .025, .06), (x, y, .03), z, 'k') for x, y in ((.09, 2.4), (-.09, .9))]


# ------------------------------------------------------------------ on the roof: 0 is the roof
@part
def stand():                                                            # one unit of the air conditioner stands on it
    for z in (-.13, .13): case((.62, .035, .035), (0, .24, z), ST_('#8b8d88'))
    for x in (-.24, .24):
        for z in (-.13, .13): case((.035, .225, .035), (x, .11, z), ST_('#8b8d88'), 'tb')
        case((.07, .02, .42), (x, .01, 0), W_('#6b5a42'), 'b')


@part
def aerial():                                                           # its wires reach 1 m to the sides and 1.7 along
    z = ZINC('#a5a69d'); turned([(.11, 0), (.11, .03), (.03, .06)], 6, ST_('#55564f')); pipe([(0, .03, 0), (0, 3.1, 0)], .02, z, 5, caps='b'); pipe([(-.55, 2.9, 0), (.62, 2.9, 0)], .011, z, 4)
    for i, l in enumerate((.46, .42, .34, .31, .28)): pipe([(-.5 + i * .26, 2.915, -l), (-.5 + i * .26, 2.915, l)], .006, z, 3)
    for x, y in ((-.95, 1.3), (.95, 1.3), (0, -1.7)): pipe([(0, 2.1, 0), (x, .02, y)], .005, DARK_('#3c3a36'), 3); case((.06, .05, .06), (x, .025, y), ST_('#55564f'), 'b')
    pipe([(.02, 2.7, .02), (.03, .3, .03), (.3, .012, .5), (.45, .012, 2.6)], .007, DARK_(), 3)


@part
def cowl():
    turned([(.14, 0), (.1, .03), (.1, .34)], 8, ZINC('#9a9c94')); turned([(.1, .33), (.2, .28), (.2, .33), (.09, .44), (0, .45)], 8, ZINC('#a5a69d'))


@part
def planks():                                                           # left over from some repair
    for s, x, y, z, a in ((1.9, 0, .02, 0, 4), (1.6, .2, .02, .23, -3), (1.75, .05, .06, .1, 9)): case((s, .035, .17), (x, y, z), W_('#8d7454'), 'b', rot=(0, a, 0))


# ------------------------------------------------------------------ the posts and the ground. 0 is the ground, the middle of the post
@part
def towels():                                                           # a box of paper towels and a bucket with a squeegee, on the side of the post that looks to +x
    C = C2(); [case((.05, .03, .3), (.12, y, 0), ST_('#4d4d4b'), 'l') for y in (1.52, 1.32, .98)]
    quads([[(.14, 1.6, .15), (.14, 1.6, -.15), (.14, 1.25, -.15), (.14, 1.25, .15)], [(.27, 1.25, .15), (.27, 1.25, -.15), (.27, 1.5, -.15), (.27, 1.5, .15)], [(.27, 1.5, .15), (.27, 1.5, -.15), (.14, 1.6, -.15), (.14, 1.6, .15)]] + [[(.14, 1.25, s * .15), (.27, 1.25, s * .15), (.27, 1.5, s * .15), (.14, 1.6, s * .15)][::s] for s in (1, -1)], C); quads([[(.14, 1.25, -.15), (.27, 1.25, -.15), (.27, 1.25, .15), (.14, 1.25, .15)]], DARK_())
    quads([[(.215, 1.245, .1), (.215, 1.245, -.09), (.235, 1.12, -.1), (.23, 1.13, .09)]], M('plain', '#d8d4c6'), True); case((.004, .07, .2), (.272, 1.4, 0), M('sheet', '#3b5c6e'), 'l')
    x = .245; b = M('sheet', '#5d6f74'); turned([(.085, .72), (.11, .97)], 10, b, (x, 0, 0)); turned([(.108, .97), (.098, .88)], 10, b, (x, 0, 0)); turned([(.098, .88), (0, .88)], 10, M('plain', '#3a4544'), (x, 0, 0)); turned([(.0, .72), (.085, .72)], 10, DARK_(), (x, 0, 0))
    turned([(.114, .945), (.118, .972), (.108, .972)], 10, ST_('#4d4d4b'), (x, 0, 0)); pipe([(x - .03, .8, -.03), (x + .05, 1.19, .06)], .01, W_('#b08a55'), 5); case((.03, .035, .2), (x + .053, 1.2, .063), M('plastic', '#3a3632')); case((.012, .03, .19), (x + .06, 1.23, .063), M('plastic', '#a04a32'), 'b')


@part
def fire():                                                             # an extinguisher on the side of the post that looks to +x
    r = M('steel', '#9c2f22'); x = .215; case((.02, .62, .2), (.125, 1.06, 0), M('sheet', '#c9c0a8'), 'l'); turned([(.05, .78), (.068, .80), (.068, 1.14), (.022, 1.22)], 8, r, (x, 0, 0)); [case((.1, .025, .15), (.17, y, 0), ST_('#4d4d4b'), 'l') for y in (.86, 1.08)]
    case((.045, .07, .04), (x, 1.302, 0), M('bare', '#a98a4c')); case((.03, .014, .15), (x, 1.337, .05), ST_('#3a3a38')); case((.03, .012, .13), (x, 1.295, .07), ST_('#3a3a38')); pipe([(x, 1.27, -.02), (x + .02, 1.24, -.1), (x + .02, .95, -.1), (x + .01, .84, -.085)], .011, DARK_(), 4, .05, 1, 'b'); quads([[(.286, .9, .035), (.286, .9, -.035), (.286, 1.04, -.035), (.286, 1.04, .035)]], M('plain', '#d8d0b8'))


@part
def vents():                                                            # of the tanks: two pipes up over the edge of the roof
    for x, h, c in ((-.07, 4.05, '#a5a69d'), (.07, 3.8, '#93958c')): pipe([(x, -.25, .085), (x, h, .085)], .026, ZINC(c), 6); turned([(.055, -.02), (.055, .03), (0, .075)], 6, ZINC('#7d7f78'), (x, h, .085))
    for y in (.95, 2.3): case((.26, .035, .012), (0, y, .117), ST_('#6c6e6d')); case((.03, .03, .115), (0, y, .057), ST_('#6c6e6d'), 'k')


@part
def soil():                                                             # from the toilet, up over the roof
    m = ST_('#7d6a5c'); pipe([(0, -.25, .095), (0, 3.75, .095)], .05, m, 6); pipe([(0, .62, .095), (0, .5, -.02)], .045, m, 6); [turned([(.062, y), (.062, y + .07)], 7, m, (0, 0, .095)) for y in (.55, 2.05)]; [case((.16, .03, .1), (0, y, .05), m, 'k') for y in (1.2, 2.7)]; turned([(.05, 3.7), (.075, 3.72), (.075, 3.78), (.05, 3.8)], 7, m, (0, 0, .095))


@part
def tap():                                                              # a water pipe with a tap
    z = ZINC('#8f8f86'); pipe([(0, -.25, .05), (0, .72, .05), (0, .72, .1)], .014, z, 5, .04); case((.05, .05, .06), (0, .72, .08), M('bare', '#a98a4c'), 'k'); pipe([(0, .72, .1), (0, .715, .125), (0, .66, .13)], .011, M('bare', '#a98a4c'), 5, .03); case((.09, .012, .018), (0, .767, .085), ST_('#8f3026')); case((.012, .04, .012), (0, .745, .085), M('bare', '#a98a4c'), 'tb')
    case((.07, .025, .05), (0, .38, .027), z, 'k')


@part
def patch():                                                            # a hole with boards over it: 0 is its middle
    for x, y, w, a in ((.0, -.34, 1.08, 2), (.03, -.11, 1.0, -3), (-.02, .13, 1.1, 1.5), (.02, .36, .98, -1)): case((w, .2, .022), (x, y, .04 + a * .001), W_('#8f7a5c'), 'k', rot=(0, 0, a))
    for x in (-.4, .42): case((.1, .98, .03), (x, .01, .017), W_('#75624a'), 'k')


@part
def louvre():
    case((.38, .28, .004), (0, 0, .006), DARK_('#171614'), 'klrtb'); [case((a, b, .03), (x, y, .016), C2('#c8c8c8'), 'k') for a, b, x, y in ((.05, .34, -.2, 0), (.05, .34, .2, 0), (.35, .04, 0, .149), (.35, .04, 0, -.149))]; quads([[(-.18, y, .034), (.18, y, .034), (.18, y + .05, .01), (-.18, y + .05, .01)] for y in (-.12, -.06, 0, .06)], C2('#b8b8b8'))


@part
def rack():                                                             # for tins of oil: 1.1 wide, .6 high, 11 cm deep. 0 is the middle of its foot
    C = C1('#d0d0d0'); case((1.1, .62, .012), (0, .33, .012), C1('#8a8a8a'), 'klr'); quads([[(s * .55, 0, .0), (s * .55, 0, .115), (s * .55, .56, .115), (s * .55, .64, .03), (s * .55, .64, 0)][::s] for s in (1, -1)], C, True)
    for y in (.02, .31): case((1.1, .02, .1), (0, y, .065), C, 'klr'); case((1.1, .045, .006), (0, y + .025, .113), C, 'lr')


@part
def can():                                                              # a litre of oil
    for r, y0, y1, m in ((.042, 0, .17, M('sheet', '#ffffff', 'c')), (.0435, .05, .12, M('sheet', '#d8cfb4'))):      # its back half is never seen
        P, N, I = [], [], []; n = 4
        for k in range(n + 1): a = PI - k / n * PI; P += [(r * cos(a), y0, r * sin(a)), (r * cos(a), y1, r * sin(a))]; N += [(cos(a), 0, sin(a))] * 2; I += [2 * k, 2 * k + 2, 2 * k + 3, 2 * k, 2 * k + 3, 2 * k + 1] if k < n else []
        K._raw(P, N, I, m)
    quads([[(.042 * cos(k / 6 * TAU), .17, -.042 * sin(k / 6 * TAU)) for k in range(6)]], M('sheet', '#d8d8d8', 'c'))


@part
def degrees():                                                          # a thermometer of tin, .15 x .55
    case((.15, .55, .012), (0, 0, .008), C2(), 'k'); case((.018, .36, .01), (0, .03, .018), M('plain', '#e2dcc8'), 'k'); case((.007, .22, .004), (0, -.03, .026), M('plain', '#a02a20'), 'k'); disc((0, -.17, .028), .018, M('plain', '#a02a20'), 7, .01); quads([[(s * .018, -.1 + i * .05, .017), (s * .05, -.1 + i * .05, .017), (s * .05, -.095 + i * .05, .017), (s * .018, -.095 + i * .05, .017)][::s] for i in range(6) for s in (1, -1)], DARK_())


# ------------------------------------------------------------------ in the rooms. 0 is the middle of the thing on its wall, or what it says
@part
def packs():                                                            # cigarettes behind the counter: 1.2 wide, 0 is the middle of its foot
    w = W_('#6f5335'); D = .12; case((1.2, .78, .012), (0, .39, .008), w, 'klrtb'); [case((.025, .8, D), (s * .6, .4, D / 2), w, 'k') for s in (-1, 1)]; [case((1.18, .02, D - .005), (0, y, D / 2), w, 'klr') for y in (.01, .27, .53, .785)]
    cs = ['#a8402f', '#d6cdb5', '#3f5f6b', '#b8913f', '#55683f', '#cfc3a4', '#7a3b30']; n = 0
    for r, y in enumerate((.02, .28, .54)):
        x = -.57
        for i in range(6):
            n += 1; k = (n * 7 + r * 3) % 5; w_ = (.16, .12, .2, .1, .15)[k]; h = (.19, .12, .17, .21, .09)[(n * 3 + r) % 5]
            if x + w_ > .57: break
            if (n * 5) % 11 != 3: case((w_, h, .07), (x + w_ / 2, y + h / 2, .06), M('plain', cs[(n * 3 + r) % 7]), 'kbl'); case((w_, h * .28, .003), (x + w_ / 2, y + h * .62, .0975), M('plain', cs[(n * 3 + r + 1) % 7]), 'klrtb')
            x += w_ + .025


@part
def keys():                                                             # a board with hooks, .46 x .3
    case((.46, .3, .018), (0, 0, .012), W_('#7a5b3a'), 'k'); tag = ['#b8402f', '#d6cdb5', '#3f6f6b']
    for i in range(8):
        x, y = -.17 + i % 4 * .113, .08 - i // 4 * .13; case((.008, .008, .025), (x, y, .033), ZINC(), 'k')
        if i not in (2, 5, 7): quads([[(x - .012, y - .035, .034), (x + .012, y - .035, .034), (x + .012, y + .004, .034), (x - .012, y + .004, .034)], [(x - .004, y - .075, .034), (x + .006, y - .075, .034), (x + .005, y - .035, .034), (x - .005, y - .035, .034)]], M('bare', '#a98a4c')); quads([[(x + .008, y - .08, .04), (x + .03, y - .075, .04), (x + .025, y - .03, .04), (x + .004, y - .035, .04)]], M('plain', tag[i % 3]))


@part
def belts():                                                            # a rail with fan belts and hoses, 1.15 long: 0 is its middle
    case((1.15, .07, .02), (0, 0, .012), W_('#7a5b3a'), 'k'); m = M('plastic', '#2a2724')
    for i, (x, h, w) in enumerate(((-.47, .62, .05), (-.33, .48, .045), (-.18, .74, .055))):
        case((.014, .014, .08), (x, 0, .06), ZINC(), 'k'); L = h - w * 1.6; o = [(x + w * .6 * cos(a), .021 - w * .6 + w * .6 * sin(a)) for a in span(0, PI, 2)] + [(x + w * cos(a), .012 - L + w * sin(a)) for a in span(PI, TAU, 3)]; n = [(x + (p - x) * .74, q - .011 if q > -.1 else q + .011) for p, q in o]; z = .05 + i % 2 * .012; rim(o, z, z + .02, m); band(o, n, z + .02, m)
    for x, l in ((.16, .5), (.36, .62)): case((.014, .014, .08), (x + .07, 0, .06), ZINC(), 'k'); pipe([(x - .01, -l, .05), (x, -.05, .055), (x + .04, .024, .058), (x + .1, .024, .058), (x + .14, -.05, .055), (x + .13, -l * .85, .05)], .021, M('plastic', '#35302b'), 4)
    case((.014, .014, .08), (.53, 0, .06), ZINC(), 'k'); quads([[(.48, -.17, .06), (.58, -.17, .06), (.58, -.01, .06), (.48, -.01, .06)]], M('plain', '#c9b98d'), True)


@part
def mat():
    m = M('plastic', '#35302b'); quads([[(-.42, .002, .26), (.42, .002, .26), (.40, .016, .24), (-.40, .016, .24)], [(.42, .002, -.26), (-.42, .002, -.26), (-.40, .016, -.24), (.40, .016, -.24)], [(.42, .002, .26), (.42, .002, -.26), (.40, .016, -.24), (.40, .016, .24)], [(-.42, .002, -.26), (-.42, .002, .26), (-.40, .016, .24), (-.40, .016, -.24)]], m)
    for k, c in ((0, m), (1, M('plastic', '#4a433b'))): quads([[(-.40 + i * .1, .016, .24), (-.30 + i * .1, .016, .24), (-.30 + i * .1, .016, -.24), (-.40 + i * .1, .016, -.24)] for i in range(k, 8, 2)], c)


@part
def tools():                                                            # what hangs on the board in the store, which is a sign of .96 x .78: 0 is its middle
    w = W_('#6f5335'); [case((1.0, .03, .03), (0, s * .4, .015), w, 'k') for s in (-1, 1)]; [case((.03, .77, .03), (s * .485, 0, .015), w, 'k') for s in (-1, 1)]; z = .042
    pipe([(-.34, -.13, z), (-.34, .2, z)], .014, W_('#a8824e'), 5, caps='a'); case((.15, .035, .035), (-.335, .215, z), ST_('#5b5c5a'))                # hammer
    f = lambda o, c: (flat([o], z + .004, c), rim(o, z - .004, z + .004, c)); f([(.02, .10), (.34, .19), (.34, .23), (.02, .24)], M('bare', '#b4b5ae')); f([(-.08, .10), (.02, .10), (.02, .24), (-.07, .25), (-.1, .18)], w)      # saw
    for x, h in ((-.12, .2), (-.03, .17)): f([(x - .012, -.3), (x + .012, -.3), (x + .01, -.3 + h), (x + .03, -.28 + h), (x + .022, -.24 + h), (x, -.262 + h), (x - .022, -.24 + h), (x - .03, -.28 + h), (x - .01, -.3 + h)], M('bare', '#9fa09a'))


@part
def shelf():                                                            # .9 long, 12 cm deep: 0 is the middle of its board, where it meets the wall
    case((.9, .025, .12), (0, 0, .06), W_('#7d6748'), 'k'); [case((.02, .14, .09), (x, -.08, .045), ST_('#4d4d4b'), 'kt') for x in (-.33, .33)]
    turned([(.045, 0), (.045, .13), (0, .135)], 7, M('sheet', '#8f3c2c'), (-.34, .012, .062)); turned([(.05, 0), (.05, .1), (.04, .1), (.04, .08), (0, .08)], 7, ST_('#77746a'), (-.2, .012, .06)); case((.2, .09, .09), (.0, .058, .06), M('plain', '#8d7650'), 'b', rot=(0, 5, 0)); case((.09, .15, .07), (.24, .088, .06), M('plastic', '#6b7f7c'), 'b'); turned([(.018, 0), (.018, .03), (0, .03)], 6, M('plastic', '#a33a2a'), (.24, .163, .06))


@part
def tray():                                                             # a tray for cables under the ceiling, 1 m along z, gets stretched. 0 is the ceiling
    z = ZINC('#9a9c94'); quads([[(-.07, -.1, .5), (.07, -.1, .5), (.07, -.1, -.5), (-.07, -.1, -.5)], [(-.07, -.1, -.5), (-.07, -.1, .5), (-.07, -.05, .5), (-.07, -.05, -.5)], [(.07, -.1, .5), (.07, -.1, -.5), (.07, -.05, -.5), (.07, -.05, .5)]], z, True); [case((.012, .1, .012), (x, -.05, s * .3), z, 'tb') for x in (-.06, .06) for s in (-1, 1)]; pipe([(.02, -.085, .5), (-.02, -.085, 0), (.01, -.085, -.5)], .012, DARK_(), 3)


@part
def conduit():                                                          # a pipe under a ceiling, 1 m along z from 0, gets stretched
    pipe([(0, -.014, 0), (0, -.014, 1)], .011, ZINC('#9a9c94'), 4)


@part
def water():                                                            # from the ceiling to the cistern, 0 is the cistern's height
    p = M('bare', '#9a7a5c'); pipe([(0, 2.0, .04), (0, .14, .04), (-.16, .02, .04)], .014, p, 5, .06); [case((.05, .02, .04), (0, y, .02), p, 'k') for y in (.6, 1.5)]; pipe([(0, .44, .04), (0, .44, .085)], .008, p, 4); case((.05, .05, .01), (0, .44, .088), M('steel', '#8f3026'))


@part
def pipes():                                                            # in the store, on the wall to the toilet: 0 is the floor
    z = ZINC('#9a958a'); pipe([(0, .0, .07), (0, 2.88, .07)], .045, ST_('#7d6a5c'), 6); pipe([(.14, 2.88, .05), (.14, 1.1, .05), (.5, 1.1, .05), (.5, 1.1, -.02)], .016, z, 5, .06); case((.22, .03, .05), (.06, 2.1, .025), ST_('#4d4d4b'), 'k'); case((.07, .07, .06), (.14, 1.7, .05), M('steel', '#7c3a30'), 'k'); case((.02, .02, .05), (.14, 1.7, .1), M('steel', '#7c3a30'), 'k'); case((.12, .016, .012), (.14, 1.7, .128), M('steel', '#7c3a30'))


# the box with the spare cans (b.furnish.cans in buildings.js): every piece is a solid of its own, 0 is the middle of its foot
CAN = lambda c='#a8382b': M('sheet', c)
@part
def boxfloor():
    case((1.3, .05, .6), (0, .075, 0), CAN('#8e3026')); [case((.09, .05, .09), (x, .025, z), ST_('#4a4844'), 'bt') for x in (-.57, .57) for z in (-.23, .23)]


@part
def boxback():
    case((1.24, 1.2, .016), (0, .6, .008), CAN(), 'b'); [soft((.07, 1.1, .018), (x, .6, -.009), CAN('#96332a'), .006, 'f') for x in (-.4, 0, .4)]


@part
def boxside():                                                          # cut in where one reaches inside. The one on the right, its outer face is +x
    L = [(-.3, 0), (.3, 0), (.3, .14), (.235, .24), (.235, .80), (.3, .90), (.3, 1.18), (-.3, 1.215)]; c = CAN(); o, i = .025, .005; flip = lambda l: l[::-1]
    quads([flip([(o, y, z) for z, y in L]), [(i, y, z) for z, y in L]], c); quads([[(i, a[1], a[0]), (i, b[1], b[0]), (o, b[1], b[0]), (o, a[1], a[0])] for a, b in zip(L[1:-1], L[2:])], CAN('#c9705c'), True)
    [case((.014, .022, .24), (o + .007, y, -.06), CAN('#8e3026'), 'l') for y in (.90, .96, 1.02)]


@part
def boxlid():
    c = CAN('#8e3026'); case((1.36, .03, .7), (0, .038, 0), c, 'flr'); case((1.4, .06, .02), (0, .025, .36), c); [case((.02, .05, .71), (x, .03, -.005), c, 'f') for x in (-.69, .69)]; [soft((.05, .018, .66), (x, .057, 0), c, .006, 'b') for x in (-.45, 0, .45)]


@part
def boxshelf():
    s = ST_('#8b8f90'); case((1.2, .016, .50), (0, .030, -.008), s, 'flr'); case((1.2, .04, .014), (0, .02, .25), s); [case((.03, .05, .5), (x, .0, 0), s, 't') for x in (-.58, .58)]


@part
def boxname():                                                          # its face carries the words, 1.2 x .2
    soft((1.21, .2, .014), (0, .1, .007), CAN('#8e3026'), .005)


run('filldecor')
