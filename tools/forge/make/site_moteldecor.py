"""What hangs, stands and lies in and on the motel: the big sign, letters, numbers, an ice machine, the keys, what is in the rooms and baths (src/art/motel/decor.js puts it up). Letters, arrow and star are drawn twice, here with their sides and there as paint: tables GLYPH, ARROW, PANEL in decor.js"""
import sys, os, re, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import site_ as ST
from mathutils import Euler
from mathutils.geometry import tessellate_polygon
_js = open(K.F.REPO + '/src/art/motel/decor.js', encoding='utf8').read(); GLYPH, ARROW, PANEL = (json.loads(re.search(n + r' = ([\{\[].*?[\}\]]);', _js, re.S).group(1)) for n in ('GLYPH', 'ARROW', 'PANEL')); SLANT = .16

# ------------------------------------------------------------------ shapes that leave out what nobody sees (as in site_filldecor.py)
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


# ------------------------------------------------------------------ the big sign and the letters
@part
def letters():                                                          # .42 high, 5.5 cm deep, they lean forward. Their faces lie back a little
    for ch, q in GLYPH.items():
        ls = [[((x + y * SLANT) * .0042, y * .0042) for x, y in l] for l in q[1:]]
        if ch in '123':
            with piece('n_' + ch): rim(ls[0], 0, .05, C('#8a8a8a')); flat(ls, .05, C())
        else:
            with piece('l_' + ch): rim(ls[0], .0, .055, LIGHT('#b4b0a6')); [rim(l, .0, .055, LIGHT('#8d8a80'), True) for l in ls[1:]]; flat(ls, .036, LIGHT())


@part
def board():                                                            # 0 is the middle of its foot. An arrow sweeps through behind the panel; both have a face on either side
    o = [(x * .01, y * .01) for x, y in PANEL]; n = len(o); cx, cy = 0, .57; i = [(x + (cx - x) * .035 / .66 * .5, y + (cy - y) * .085) for x, y in o]; a, g_ = sz(ARROW['o']), M('sheet', '#ffffff', 'gold')
    rim(o, -.14, .14, M('sheet', '#c8c8c8', 'c1')); rim(a, -.07, .07, M('sheet', '#c4c4c4', 'gold'))
    for e in (0, 180):
        with move((0, 0, 0), (0, e, 0)):
            band(o, i, .14, LIGHT()); rim(i, .118, .14, LIGHT('#a0a0a0'), True); flat([i], .114, M('sheet', '#ffffff', 'c1')); flat([a if not e else [(-x, y) for x, y in a[::-1]]], .055, g_)
    case((.46, .13, .24), (0, .065, 0), IRON('#6c6e6d'), 't')
    [pipe([(x, 1.0, 0), (x, y, 0)], .017, IRON('#4d4d4b'), 5) for x, y in ((-1.10, 1.62), (-.58, 1.52))]
    for x in (-1.04, -.42): case((.03, .36, .012), (x, .0, 0), IRON('#4d4d4b'), 'tb')
    soft((1.04, .34, .12), (-.75, -.31, 0), M('sheet', '#8a8a8a', 'c1'), .016)


@part
def star():                                                             # eight points, .5 to the longest: 0 is its middle
    R = (.50, .25, .40, .25); P = []; c = M('sheet', '#ffffff', 'gold')
    for k in range(8): a = PI / 2 + k * PI / 4; P += [(R[k % 4] * cos(a), R[k % 4] * sin(a)), (.095 * cos(a + PI / 8), .095 * sin(a + PI / 8))]
    for s in (1, -1): quads([[(*P[k], 0), (*P[(k + 1) % 16], 0), (0, 0, s * .055)][::s] for k in range(16)], c)


@part
def plate():                                                            # enamel for a number, .19 x .25
    o = [(.095 * cos(k / 12 * TAU), .125 * sin(k / 12 * TAU)) for k in range(12)]; i = [(x * .84, y * .88) for x, y in o]; rim(o, 0, .010, C('#a0a0a0')); lift(o, .010, i, .014, C()); flat([i], .014, M('tile', '#e9dfc6'))


# ------------------------------------------------------------------ the front
@part
def ac():                                                               # a cooler in the wall under a window, .66 x .38 x .19: 0 is its middle
    c = C(); d = DARK_('#25231f'); soft((.66, .38, .19), (0, 0, .095), c, .018, 'kf'); o, i = rect(.624, .344), rect(.56, .28); band(o, i, .19, c); rim(i, .155, .19, C('#8a8a8a'), True); flat([rect(.56, .28)], .155, d)
    for k in range(6): y = -.105 + k * .042; quads([[(-.28, y - .012, .186), (.12, y - .012, .186), (.12, y + .012, .165), (-.28, y + .012, .165)]], C('#d6d6d6'))
    flat([rect(.155, .28, .2, 0)], .18, C('#b9b9b0')); disc((.2, .05, .197), .034, DARK_(), 6, .017); case((.09, .018, .006), (.2, -.10, .183), ZINC(), 'k')
    for x in (-.27, .27): quads([[(x, -.19, .17), (x, -.19, 0), (x, -.32, 0)]], IRON('#4d4d4b'), True)


@part
def ice():                                                              # a machine for ice, .78 x 1.3 x .6: 0 is the middle of its foot
    c, z = C(), ZINC('#c4c5be'); w = .37; o = [(-.285, .05), (.27, .05), (.285, .07), (.285, .80), (.14, 1.21), (.07, 1.285), (-.24, 1.285), (-.285, 1.24)]; i = [(a * .93, .66 + (b - .66) * .965) for a, b in o]; ext(o, -w, w, c, '')
    for s in (1, -1):
        quads([[(s * w, o[k][1], o[k][0]), (s * w, o[(k + 1) % 8][1], o[(k + 1) % 8][0]), (s * (w + .018), i[(k + 1) % 8][1], i[(k + 1) % 8][0]), (s * (w + .018), i[k][1], i[k][0])][::-s] for k in range(8)], c)
        with move((0, 0, 0), (0, s * 90, 0)): flat([[(-s * a, b) for a, b in i]], w + .018, c)
    case((.70, .06, .50), (0, .03, -.01), DARK_(), 'tb'); case((.745, .022, .014), (0, .785, .289), z, 'k'); case((.745, .016, .012), (0, .375, .289), z, 'k')
    with move((0, 1.008, .2165), (-19.5, 0, 0)):
        soft((.62, .35, .034), (0, 0, .014), C('#f2f2f2'), .012, 'k'); pipe([(-.17, -.115, .03), (-.17, -.115, .068), (.17, -.115, .068), (.17, -.115, .03)], .011, z, 5, .03, 1); [case((.06, .03, .03), (x, .178, .02), z, 'k') for x in (-.2, .2)]
    flat([rect(.60, .22, 0, .235)], .287, DARK_('#211f1c')); band(rect(.66, .28, 0, .235), rect(.60, .22, 0, .235), .293, C('#d0d0d0')); rim(rect(.66, .28, 0, .235), .284, .293, C('#a0a0a0'))
    for k in range(5): y = .152 + k * .042; quads([[(-.30, y - .004, .292), (.30, y - .004, .292), (.30, y + .020, .2865), (-.30, y + .020, .2865)]], C('#c9c9c9'))
    case((.012, .10, .10), (.392, .98, -.02), ZINC('#8d8f88'), 'l'); pipe([(.40, .96, .03), (.405, .70, .05), (.402, .66, .02)], .004, ZINC(), 3); mesh([(.396, .66, -.03), (.396, .66, .07), (.43, .60, .07), (.43, .60, -.03), (.396, .58, .02)], [(0, 1, 2, 3), (1, 4, 2), (3, 2, 4), (0, 3, 4)], ZINC('#9a9c94'))


@part
def planter():                                                          # a box for plants, 2.3 x .46 x .5: 0 is the ground under its middle
    b, c = M('brick', '#ffffff', 'brick'), M('concrete', '#b9b09c'); case((2.24, .40, .44), (0, .20, 0), b, 'bt'); O, I = rect(2.3, .5), rect(2.06, .26)
    with move((0, .46, 0), (-90, 0, 0)): a = rect(2.28, .48); rim(O, -.07, -.008, c); lift(O, -.008, a, 0, c); flat([a, I], 0, c); rim(I, -.08, 0, c, True)
    g_ = M('plain', '#c9a56c'); xs = span(-1.03, 1.03, 5); h = (.40, .43, .405, .425, .40, .415); quads([[(xs[k], h[k] - .01, .13), (xs[k + 1], h[k + 1] - .01, .13), (xs[k + 1], h[k + 1], -.13), (xs[k], h[k], -.13)] for k in range(5)], g_)
    for x, z, r, m in ((-.25, .05, .055, '#8d8371'), (-.12, -.05, .04, '#a08f74'), (.12, .04, .05, '#776c5c'), (.88, -.02, .06, '#8d8371'), (.30, -.06, .035, '#a08f74'), (-.92, .05, .05, '#776c5c')): turned([(r, 0), (r * .75, r * .6), (0, r * .8)], 5, M('plain', m), (x, .405, z))


@part
def agave():                                                            # dead for years, 1.1 across: 0 is the earth
    P = [(k * 137.5, .34 + .24 * ((k * 7) % 5) / 4, 74 - k * 5.2) for k in range(12)]; cs = [M('plain', c) for c in ('#8d8350', '#a08a58', '#7a7a4c')]
    for k, (a, l, e) in enumerate(P):
        a, e = math.radians(a), math.radians(max(e, 14)); d, s = v3((cos(a), 0, sin(a))), v3((-sin(a), 0, cos(a))); up = v3((0, 1, 0)); w = .042 + .012 * (k % 3); q = lambda r, y, t, f: d * r + up * (y + f) + s * t
        r1, y1 = l * .55 * cos(e), max(.10, .02 + l * .55 * sin(e)); e2 = e - .55 - .1 * (k % 4); r2, y2 = r1 + l * .5 * cos(e2), max(.09, y1 + l * .5 * sin(e2)); A = [q(.02, .0, t, f) for t, f in ((-w * .8, .012), (0, 0), (w * .8, .012))]; B = [q(r1, y1, t, f) for t, f in ((-w, .018), (0, 0), (w, .018))]; T = q(r2, y2, 0, 0)
        quads([[A[0], A[1], B[1], B[0]], [A[1], A[2], B[2], B[1]], [B[0], B[1], T], [B[1], B[2], T]], cs[k % 3], True)


@part
def cactus():                                                           # a column and a small round one, both dried up: 0 is the earth under the first
    def ribbed(L, n, at_, c, k=.72):
        P = []; F = []; m = 2 * n
        for (x, y, r) in L: P += [(at_[0] + x + r * (k if j % 2 else 1) * cos(j / m * TAU), at_[1] + y, at_[2] + r * (k if j % 2 else 1) * sin(j / m * TAU)) for j in range(m)]
        for i in range(len(L) - 1): F += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
        F.append(tuple(range((len(L) - 1) * m, len(L) * m))[::-1]); mesh(P, F, M('plain', c), 25)
    ribbed([(0, -.02, .075), (.01, .30, .088), (.045, .60, .078), (.07, .70, .03)], 5, (0, 0, 0), '#8a8058'); ribbed([(0, 0, .035), (.05, .07, .045), (.07, .25, .02)], 4, (.07, .30, .0), '#868a5e'); ribbed([(0, -.03, .09), (0, .06, .125), (.0, .15, .07)], 6, (-.28, 0, .02), '#8f8a5c', .8)


@part
def mailbox():                                                          # .25 x .32, 12 cm deep: 0 is its middle
    c = C(); o = [(-.125, -.16), (.125, -.16), (.125, .08), (.09, .137), (.03, .16), (-.03, .16), (-.09, .137), (-.125, .08)]; slab(o, 0, .11, c); i = [(x * .84, -.01 + y * .84) for x, y in o]; lift(i, .110, [(x * .96, y * .97) for x, y in i], .118, c); flat([[(x * .96, y * .97) for x, y in i]], .118, C('#e4e4e4'))
    case((.16, .022, .012), (0, .065, .122), ZINC(), 'k'); flat([rect(.13, .009, 0, .063)], .1295, DARK_('#171614')); disc((0, -.09, .124), .013, BRASS(), 6, .006); case((.006, .13, .02), (.131, .02, .05), IRON('#4d4d4b'), 'l'); case((.007, .05, .07), (.1325, .085, .078), TIN('#a5301f'), 'l')


@part
def ash():                                                              # a dish for ash on the wall, .16 across
    z = IRON('#77746a'); case((.05, .10, .008), (0, 0, .004), z, 'k'); turned([(.035, -.05), (.08, .0), (.066, -.005), (0, -.03)], 6, z, (0, 0, .085)); [pipe([(x, -.028, .085 + d), (x + .035, .0, .085 + d * 1.7)], .005, SKIN('#d8d0b4'), 3) for x, d in ((-.02, .01), (.01, -.012))]


# ------------------------------------------------------------------ the reception
@part
def desk():                                                             # the guest's side of the counter, 2.5 x 1.2: 0 is the floor, the middle of its board (5 cm thick)
    w, w2 = W_('#7d5a3a'), W_('#96714a'); case((2.5, 1.10, .03), (0, .55, -.010), w, 'kbt'); xs = [-1.205 + i * .482 for i in range(6)]; [case((.09, .80, .022), (x * .999, .59, .016), w2, 'ktb') for x in xs]; [case((2.5, h, .024), (0, y, .017), w2, 'k') for y, h in ((1.045, .11), (.175, .07))]
    for i in range(5):
        x = (xs[i] + xs[i + 1]) / 2
        if i % 2: ribs(.392, .78, .078, .018, .5, .2, W_('#86643f'), (x, .21, .007))
        else: cushion(.37, .74, x, .60, .006, .017, .03, M('plain', '#ffffff', 'c'))
    case((2.5, .14, .034), (0, .07, .018), ZINC('#8d8f88'), 'kb'); ext([(-.055, 1.10), (.055, 1.10), (.075, 1.113), (.083, 1.142), (.075, 1.172), (.055, 1.187), (-.055, 1.19)], -1.26, 1.26, M('plastic', '#4a3a30')); case((2.525, .014, .012), (0, 1.142, .085), ZINC('#c4c5be'), 'k')


@part
def rack():                                                             # keys on hooks, letters in boxes over them: .72 x .66, 0 is its middle
    w, d = W_('#8a6540'), W_(OAK); case((.70, .64, .014), (0, 0, .007), d, 'k'); D = .12; [case((.724, .018, D), (0, y, D / 2), w, 'k') for y in (.33, .18, .03)]; [case((.016, .29, D - .004), (x * .996, .18, D / 2), w, 'ktb') for x in (-.352, -.176, 0, .176, .352)]
    for x, y, t, c in ((-.26, .25, 12, '#d6cdb5'), (.09, .24, -9, '#c9b98d'), (.25, .245, 6, '#d8d3c0'), (-.08, .09, -14, '#cfc3a4')): leaf(.11, .10, (x, y, .075), SKIN(c), t)
    b = BRASS(); tag = ['#a5301f', '#3f6f6b', '#d6cdb5', '#b8913f']
    for i in range(12):
        x, y = -.275 + i % 6 * .11, -.045 - i // 6 * .135; stud((x, y, .014), (0, 0, 1), .007, b, 4, 2.5)
        if i in (0, 1, 2, 7, 10): continue
        leaf(.014, .05, (x + .003, y - .028, .024), b, 4 - i % 3 * 4); flat([[(x - .002 + .021 * cos(a), y - .075 + .027 * sin(a)) for a in (k / 6 * TAU for k in range(6))]], .027, SKIN(tag[i * 3 % 4]))


@part
def fish():                                                             # somebody was proud of it: .95 long, 0 is the middle of its board
    o = [(.47 * cos(k / 12 * TAU), .17 * sin(k / 12 * TAU)) for k in range(12)]; i = [(x * .94, y * .86) for x, y in o]; w = W_('#6a4428'); rim(o, 0, .016, w); lift(o, .016, i, .026, w); flat([i], .026, w)
    S = [(-.40, .03, .018, .02, .012), (-.33, .035, .035, .035, .035), (-.22, .035, .060, .06, .060), (-.05, .025, .078, .078, .075), (.12, .01, .062, .066, .055), (.26, .015, .032, .032, .028), (.33, .03, .022, .022, .012)]; z = .030; P = []
    for x, y, u, l, b in S: P += [(x, y + u, z), (x, y + u * .62, z + b * .85), (x, y, z + b), (x, y - l * .62, z + b * .8), (x, y - l, z)]
    q = lambda r: [(a * 5 + k + 1, a * 5 + k, a * 5 + k + 5, a * 5 + k + 6) for a in range(6) for k in r]; mesh(P, [f[::-1] for f in q((0, 1))], M('plastic', '#4f6a52'), 60); mesh(P, [f[::-1] for f in q((2, 3))], M('plastic', '#c2b48c'), 60); mesh([P[k] for k in range(5)], [(0, 1, 2, 3, 4)], M('plastic', '#7a3b30'), 60)
    f = M('plastic', '#6a7a54'); quads([[(.31, .035, .04), (.45, -.06, .05), (.415, .03, .045), (.46, .14, .05)], [(-.14, .09, .035), (.10, .065, .035), (.13, .10, .04), (-.02, .165, .045), (-.12, .15, .04)], [(-.10, -.05, .07), (-.03, -.055, .075), (.02, -.13, .10), (-.05, -.14, .11)]], f, True)
    disc((-.315, .050, .068), .016, SKIN('#d8d3c0'), 7, .02); disc((-.317, .050, .070), .008, DARK_('#171614'), 5)


@part
def leaflets():                                                         # a rack for what nobody wants to see, .42 x .56: 0 is its middle
    w = W_('#7d6748'); case((.425, .565, .012), (0, 0, .006), w, 'k'); cs = ['#a5301f', '#d9b04a', '#3f6f6b', '#d6cdb5', '#6d7f4c', '#35566a']; n = 0
    for r in range(3):
        y = -.27 + r * .175; case((.42, .012, .06), (0, y, .036), w, 'k'); case((.42, .055, .008), (0, y + .034, .066), w, 'k')
        for k in range(4):
            n += 1
            if n in (3, 8, 9): continue
            x = -.153 + k * .102; quads([[(x - .042, y + .01, .05), (x + .042, y + .01, .05), (x + .042, y + .155, .022), (x - .042, y + .155, .022)]], SKIN(cs[n * 5 % 6])); quads([[(x - .03, y + .105, .034), (x + .03, y + .105, .034), (x + .03, y + .125, .030), (x - .03, y + .125, .030)]], SKIN(cs[(n * 5 + 3) % 6]))


# ------------------------------------------------------------------ the rooms. 0 is the middle of a thing, the wall is z 0
@part
def head1():                                                            # stuffed and buttoned, 1.3 wide, .9 high
    w = W_('#6f4c30'); o = [(-.65, -.45), (.65, -.45), (.65, .30), (.52, .40), (.25, .45), (-.25, .45), (-.52, .40), (-.65, .30)]; slab(o, 0, .022, w)
    for k in range(4): x = -.435 + k * .29; h = .78 if k in (1, 2) else .68; cushion(.275, h, x, -.41 + h / 2, .022, .046, .045, M('plain', '#ffffff', 'c')); [stud((x, y, .046), (0, 0, 1), .011, BRASS(), 5, .5) for y in (-.18, .10)]
@part
def head2():                                                            # half a wheel of a wagon, as it was the fashion
    w, d = W_('#8a6238'), W_('#5d4128'); n = 8; arc = lambda r: [(r * cos(k / n * PI), -.33 + r * sin(k / n * PI)) for k in range(n + 1)]; a, b = arc(.64), arc(.55); rim(a + b[::-1], 0, .045, w); quads([[(*a[k], .045), (*a[k + 1], .045), (*b[k + 1], .045), (*b[k], .045)] for k in range(n)], w)
    for k in range(1, 6): t = k / 6 * PI; c, s = cos(t), sin(t); p = lambda r, e, z: (r * c - e * s, -.33 + r * s + e * c, z); quads([[p(.10, -.022, .034), p(.56, -.016, .034), p(.56, .016, .034), p(.10, .022, .034)], [p(.10, -.022, 0), p(.56, -.016, 0), p(.56, -.016, .034), p(.10, -.022, .034)], [p(.10, .022, .034), p(.56, .016, .034), p(.56, .016, 0), p(.10, .022, 0)]], w)
    with move((0, -.33, 0)): h = [(.13 * cos(k / 6 * PI), .13 * sin(k / 6 * PI)) for k in range(7)]; slab(h, 0, .055, d)
    case((1.34, .12, .05), (0, -.39, .025), d, 'k')
@part
def head3():                                                            # plywood with a shape of its time
    w = W_('#a07a4c'); o = [(-.65, -.45), (.65, -.45), (.65, .12), (.58, .36), (.40, .44), (.10, .33), (-.20, .30), (-.46, .36), (-.60, .33), (-.65, .18)]; slab(o, 0, .03, w); b = M('plain', '#ffffff', 'c')
    flat([[(-.47, .06), (-.30, .16), (.02, .15), (-.02, .24), (-.34, .25), (-.52, .15)]], .034, b); slab([(.08, .0), (.30, .02), (.50, .22), (.50, .33), (.44, .33), (.26, .13), (.08, .10)], .03, .042, W_('#5d4128')); [case((1.3, .012, .006), (0, y, .032), W_('#5d4128'), 'k') for y in (-.06, -.20)]


@part
def lamp_():                                                            # beside the bed, dead: 0 is where it is screwed on
    b = BRASS(); lying([(.045, 0), (0, .022)], 7, b); pipe([(0, 0, .02), (0, -.01, .10), (0, .05, .13)], .008, b, 4, .03, 1); s = M('plain', '#ffffff', 'c')
    turned([(.105, -.02), (.062, .13)], 8, s, (0, .03, .13)); turned([(.060, .13), (.103, -.02)], 8, SKIN('#d8cba8'), (0, .03, .13)); turned([(.0, -.0), (.022, .03), (.012, .07)], 4, SKIN('#cfc8b4'), (0, .03, .13))


@part
def hooks():                                                            # .8 wide
    soft((.80, .09, .02), (0, 0, .01), W_('#8a6540'), .005, 'k'); [pipe([(x, -.01, .018), (x, -.022, .062), (x, .025, .074)], .008, BRASS(), 3) for x in (-.30, .0, .30)]
@part
def hat():                                                              # hangs on the second hook of `hooks`
    c = M('plain', '#8a6a44')
    with move((0, -.055, .055), (74, 0, 0)): turned([(.0, .0), (.15, .002), (.175, .03)], 8, SKIN('#5d4630')); turned([(.177, .032), (.148, .010), (.085, .012), (.075, .10), (0, .105)], 8, c)
@part
def bag():                                                              # of cloth, with a strap, for the same board
    c = M('plain', '#ffffff', 'c'); quads([[(-.006, .0, .05), (.006, .0, .05), (.10, -.26, .05), (.085, -.26, .05)], [(-.006, .0, .045), (.006, .0, .045), (-.085, -.26, .045), (-.10, -.26, .045)]], SKIN('#5d4630'), True); cushion(.27, .27, 0, -.38, .012, .09, .045, c); quads([[(-.13, -.25, .07), (-.12, -.36, .097), (.12, -.36, .097), (.13, -.25, .07)]], M('plain', '#c8c8c8', 'c')); stud((0, -.345, .096), (0, 0, 1), .012, BRASS(), 5)


def frame(w, h, t, m, d=.026): o, i = rect(w, h), rect(w - 2 * t, h - 2 * t); rim(o, 0, d, m); lift(o, d, i, .012, m)
@part
def frames():                                                           # with room for a picture: wide .66 x .48, high .42 x .54. What lies in them is .04 smaller all round
    with piece('wide'): frame(.66, .48, .035, M('wood', '#ffffff', 'c'))
    with piece('high'): frame(.42, .54, .032, M('wood', '#ffffff', 'c'))


@part
def sun():                                                              # a mirror with rays, .64 across
    b = BRASS('#b8954e'); n = 12; o, i = ngon(n, .175), ngon(n, .145); lift(o, .022, i, .014, b); rim(o, .0, .022, b); flat([i], .014, M('bare', '#c9d3d0'))
    for k in range(16): a = k / 16 * TAU; r = .32 if k % 2 == 0 else .25; c, s = cos(a), sin(a); p = lambda q, e: (q * c - e * s, q * s + e * c, .010); quads([[p(.16, -.014), p(r, -.004), p(r, .004), p(.16, .014)]], b)


@part
def coin():                                                             # a radio that wants money, .34 x .20
    soft((.34, .20, .10), (0, 0, .05), C('#ffffff'), .018, 'k'); z = .1015; flat([rect(.15, .13, -.075, 0)], z, SKIN('#b8a67c')); quads([[(-.142, y, z + .002), (-.008, y, z + .002), (-.008, y + .009, z + .002), (-.142, y + .009, z + .002)] for y in (-.045, 0, .045)], SKIN('#4a3426'))
    disc((.07, .035, z + .006), .036, SKIN('#d8d0b4'), 8); quads([[(.067, .035, z + .008), (.073, .035, z + .008), (.090, .060, z + .008), (.085, .062, z + .008)]], SKIN('#8f2b1f')); disc((.045, -.05, z + .012), .016, RUB(), 5, .012); case((.045, .07, .012), (.125, -.045, .106), ZINC(), 'k'); flat([rect(.006, .03, .125, -.035)], .1125, DARK_('#171614')); pipe([(-.10, -.10, .02), (-.11, -.30, .008), (-.02, -.62, .008)], .004, DARK_(), 3)


@part
def linen():                                                            # a shelf with what the three beds need: .95 wide
    w = W_('#8f7a5c'); case((.95, .024, .30), (0, -.012, .15), w, 'k'); [quads([[(x, -.19, 0), (x, -.024, .24), (x, -.024, 0)]], IRON('#4d4d4b'), True) for x in (-.36, .36)]; cs = ['#c9c2ae', '#8fa09a', '#b89a8a', '#c9c2ae', '#a8a07c']
    n = 0
    for x, k in ((-.31, 5), (.0, 3), (.30, 4)):
        for i in range(k): n += 1; h = .05; case((.25 - .012 * (n % 3), h - .005, .24), (x + .008 * (n % 2), .0 + h / 2 + i * h, .14), M('plain', cs[n * 3 % 5]), 'kb')


# ------------------------------------------------------------------ the baths
@part
def rail():                                                             # with a towel over it: .62 wide, 0 is the middle of the rail
    z = ZINC('#b9bab2'); [pipe([(a, 0, .07), (c, 0, .07)], .010, z, 4) for a, c in ((-.31, -.198), (.218, .31))]; [lying([(.024, 0), (.012, .082)], 5, z, (x, 0, 0)) for x in (-.31, .31)]; t = M('plain', '#ffffff', 'c'); s = M('plain', '#d8cfb8'); X = (-.20, -.10, .02, .13, .22); Z = (.0, .014, -.002, .013, .002)
    f = lambda y, d, k=1.: [(x * k, y, .088 + d + w) for x, w in zip(X, Z)]; L = [f(.0, -.002), f(-.34, .012, .97), f(-.42, .014, .96), f(-.47, .015, .96)]
    for j in range(3): quads([[L[j + 1][k], L[j + 1][k + 1], L[j][k + 1], L[j][k]] for k in range(4)], s if j == 1 else t)
    quads([[(X[0], 0, .086), (X[-1], 0, .086), (X[-1], .014, .070), (X[0], .014, .070)], [(X[0], .014, .070), (X[-1], .014, .070), (X[-1], -.01, .052), (X[0], -.01, .052)], [(X[-1], 0, .09), (X[-1] * .97, -.34, .10), (X[-1] * .97, -.30, .045), (X[-1], 0, .052)], [(X[0], 0, .088), (X[0], 0, .052), (X[0] * .97, -.30, .045), (X[0] * .97, -.34, .10)]], t)


@part
def ledge():                                                            # of glass, under the mirror: .48 wide, with a mug
    z = ZINC('#b9bab2'); case((.48, .012, .11), (0, 0, .062), M('tile', '#d4e4dd'), 'k'); [case((.02, .03, .05), (x, -.012, .025), z, 'kt') for x in (-.19, .19)]; case((.47, .008, .008), (0, .035, .112), z, 'klr'); [case((.008, .036, .008), (x, .018, .112), z, 'ktb') for x in (-.231, .231)]
    turned([(.028, .006), (.033, .088)], 6, M('tile', '#ffffff', 'c'), (-.12, 0, .062)); turned([(.031, .07), (0, .07)], 6, DARK_('#3a3632'), (-.12, 0, .062)); pipe([(-.135, .03, .055), (-.10, .155, .07)], .004, M('plastic', '#a5301f'), 3)
    turned([(.024, .006), (.024, .085), (.010, .10), (.010, .125)], 5, M('plastic', '#6a5a34'), (.11, 0, .06)); case((.06, .022, .04), (.02, .017, .065), SKIN('#c9b0a0'), 'bk')


@part
def cabinet():                                                          # for medicine, .32 x .42 x .12. Its door stands open a little
    w = C('#e6e1d2'); case((.32, .42, .10), (0, 0, .05), w, 'kf'); flat([rect(.32, .42)], .012, C('#a8a496'))
    for y in (-.05, .07): case((.30, .008, .085), (0, y, .05), w, 'kb')
    for x, y, h, c in ((-.09, -.046, .07, '#7a4a2c'), (.06, -.046, .085, '#3f6f6b'), (-.07, -.205, .09, '#d6cdb5'), (.02, -.205, .06, '#a5301f')): turned([(.018, 0), (.018, h), (0, h + .012)], 4, M('plastic', c), (x, y, .05))
    with move((-.16, 0, .10), (0, -38, 0)): case((.32, .42, .014), (.16, 0, .007), w, ''); flat([rect(.24, .33, .16, 0)], .0155, M('bare', '#b9c4c0')); flat([rect(.035, .10, .16, 0)], .0175, TIN('#a5301f')); flat([rect(.10, .035, .16, 0)], .0185, TIN('#a5301f')); stud((.295, 0, .014), (0, 0, 1), .01, ZINC(), 5, 1.2)


@part
def soap():                                                             # a dish and a grip beside the shower
    t = M('tile', '#d8d2c0'); quads([[(-.07, 0, .07), (.07, 0, .07), (.07, .03, .075), (-.07, .03, .075)], [(-.07, .02, 0), (-.07, .012, .07), (.07, .012, .07), (.07, .02, 0)], [(-.07, -.03, 0), (.07, -.03, 0), (.07, 0, .07), (-.07, 0, .07)], [(.07, -.03, 0), (.07, .03, 0), (.07, .03, .075), (.07, 0, .07)], [(-.07, .03, 0), (-.07, -.03, 0), (-.07, 0, .07), (-.07, .03, .075)]], t); band(rect(.17, .11, 0, .03), rect(.14, .08, 0, .03), .006, t); soft((.07, .022, .042), (.005, .028, .036), SKIN('#b8a07c'), .009, 'bk')


@part
def waste():                                                            # the pipes to basin: two thin ones with taps, and where it goes. 0 is the floor under its middle
    p, z = M('bare', '#9a7a5c'), ZINC('#a5a69d'); [pipe([(x, .0, .035), (x, .70, .035)], .009, p, 4) for x in (-.14, .14)]; [case((.03, .03, .05), (x, .46, .04), z, 'k') for x in (-.14, .14)]; [case((.05, .012, .012), (x, .46, .07), IRON('#8f3026' if x < 0 else '#35566a'), 'k') for x in (-.14, .14)]
@part
def rise():                                                             # from the ceiling down to cistern or shower: 1 m, gets stretched. 0 is its lower end
    pipe([(0, 0, .035), (0, 1, .035)], .011, M('bare', '#9a7a5c'), 4)


# ------------------------------------------------------------------ outside
@part
def drain():                                                            # behind a bath: out of the wall and into the ground
    m = IRON('#7d6a5c'); pipe([(0, .62, -.02), (0, .62, .09), (0, -.1, .09)], .050, m, 6, .07, 1); pipe([(.42, .80, -.02), (.42, .80, .06), (.06, .50, .07)], .024, ZINC('#8f8f86'), 4); turned([(.062, .16), (.062, .23)], 6, m, (0, 0, .09))
@part
def stack():                                                            # its air comes out over the roof
    m = IRON('#7d6a5c'); turned([(.13, 0), (.05, .04), (.05, .48)], 6, m); turned([(.085, .47), (0, .58)], 6, ZINC('#8f8f86'))


@part
def stand():                                                            # under a fan box on the roof: its own pipes are too thin to hold it
    m = IRON('#6f6a62')
    for z in (-.11, .11): case((.66, .03, .035), (0, .275, z), m, '')
    for x in (-.25, .25):
        case((.05, .04, .42), (x, .02, 0), M('wood', '#8a7558'), 'b')
        for z in (-.11, .11): pipe([(x, .035, z), (x, .265, z)], .014, m, 3)


@part
def springs():                                                          # out of a bed, 1.9 x .92, leans at the wall: 0 is the ground and the wall
    r = IRON('#8a5f46'); w, h = .46, 1.88
    with move((0, .02, .40), (-11.5, 0, 2)):
        for z in (0, .15): [pipe([(x, 0, z), (x, h, z)], .013, r, 3) for x in (-w, w)]; [pipe([(-w, y, z), (w, y, z)], .013, r, 3) for y in (.0, h)]
        [case((.02, .02, .15), (x, y, .075), r, 'kf') for x in (-w, w) for y in (.01, h - .01)]
        for i in range(5):
            x = -.34 + i * .17; P = []
            for k in range(13): P.append((x + (.065 if k % 2 else -.065), .05 + k / 12 * (h - .10), .08 + .05 * (k % 2)))
            l = [(a, b, unit(np.array([a[1] - b[1], b[0] - a[0]])) * .011) for a, b in zip(P, P[1:])]; quads([[(a[0] - n[0], a[1] - n[1], a[2]), (b[0] - n[0], b[1] - n[1], b[2]), (b[0] + n[0], b[1] + n[1], b[2]), (a[0] + n[0], a[1] + n[1], a[2])] for a, b, n in l], r)
    quads([[(.50, .0, .30), (.62, .0, .10), (.30, .36, .08), (.18, .30, .22)], [(-.60, 0, .34), (-.40, 0, .52), (-.24, .22, .40), (-.42, .30, .26)]], M('plain', '#8a7a62'), True)


run('moteldecor')