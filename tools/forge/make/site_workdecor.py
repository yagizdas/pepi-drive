"""What hangs, stands and lies in and on the garage: tools, hoses, exhausts, an engine, scrap (src/art/workshop/decor.js puts it up). The letters and the tools over the bench are drawn twice, here with their sides and there as paint: tables GLYPH and TOOLS in decor.js"""
import sys, os, re, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import site_ as ST
from mathutils import Euler
from mathutils.geometry import tessellate_polygon
_js = open(K.F.REPO + '/src/art/workshop/decor.js', encoding='utf8').read(); GLYPH, TOOLS = (json.loads(re.search(n + r' = (\{.*?\});', _js, re.S).group(1)) for n in ('GLYPH', 'TOOLS'))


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


# ------------------------------------------------------------------ signs
@part
def letters():                                                          # those the filling station does not have, made like its own: .42 high, 5 cm deep
    for ch in 'IMWK':
        q = GLYPH[ch]
        with piece('l_' + ch): ls = [[(x * .0042, y * .0042) for x, y in l] for l in q[1:]]; rim(ls[0], .004, .055, TIN('#b9ae94')); flat(ls, .04, TIN('#efe4c8'))


@part
def spanner():                                                          # cut out of tin, 2.2 long, it stands on the tall board: 0 is the middle of its foot
    jaw = [(-.16, -.085), (-.05, -.20), (.09, -.21), (.20, -.13), (.06, -.085), (.02, 0), (.06, .085), (.20, .13), (.09, .21), (-.05, .20), (-.16, .085)]; o = [(x, y + .30) for x, y in [(.90 + a, b) for a, b in jaw] + [(-.90 - a, -b) for a, b in jaw]]; c = TIN('#ffffff', 'light')
    rim(o, -.025, .025, TIN('#b0b0b0', 'light')); flat([o], .025, c)
    with move((0, 0, 0), (0, 180, 0)): flat([o], .025, c)
    [case((.05, .24, .03), (x, .11, 0), IRON('#4d4d4b'), 'tb') for x in (-.55, .55)]


@part
def roundsign():                                                        # the rim of a round sign, .9 across: 0 is its middle
    rim(ngon(20, .45), 0, .02, TIN('#b9ae94'))


# ------------------------------------------------------------------ the wall over the bench. 0 is the nail, the board is z 0
@part
def handtools():                                                        # what looks up is left out: the board hangs high
    C = {'i': ZINC('#b4b5ae'), 'w': W_('#a8824e'), 'r': M('plastic', '#a43b28'), 'k': IRON('#3d4a52'), 'y': IRON('#b08a34')}
    for n, l in TOOLS.items():
        with piece('t_' + n):
            for k, (m, *p) in enumerate(l):
                p = [tabs(q, .01) for q in p]; o = p[0]; z = .016 + k * .003; e = [(a, b) for a, b in zip(o, o[1:] + o[:1]) if a[0] - b[0] < .7 * math.dist(a, b)]; flat(p, z, C[m]); quads([[(*a, z), (*a, .004), (*b, .004), (*b, z)] for a, b in e], C[m])


@part
def rag():                                                              # on a nail
    q = [(-.05, 0, .03), (.05, .01, .03), (.0, .03, .02), (-.13, -.30, .012), (-.04, -.36, .035), (.05, -.33, .012), (.12, -.38, .03), (-.03, -.14, .055), (.06, -.15, .045)]; mesh(q, [(3, 4, 7, 0), (4, 5, 8, 7), (5, 6, 1, 8), (7, 8, 1, 0), (0, 1, 2)], SKIN('#8f4a38'), 80)


# ------------------------------------------------------------------ the bay. What hangs has the wall at z 0
@part
def reel():                                                             # a hose for air: 0 is the middle of the reel
    r, h = TIN('#9c3527'), RUB('#2e2a27'); case((.10, .46, .02), (0, .02, .01), IRON('#4d4d4b'), 'k'); disc((0, 0, .06), .21, r, 10); lying([(.172, .06), (.172, .165)], 10, h); disc((0, 0, .178), .21, r, 12, .012, TIN('#7e2c21')); lying([(.09, .178), (.03, .195), (0, .195)], 8, TIN('#b9ae94'))
    pipe([(.168, .02, .12), (.172, -.60, .10), (.12, -.78, .08), (.03, -.78, .08), (-.02, -.60, .07), (-.02, -.38, .06)], .013, h, 4, .06, 1); case((.03, .10, .03), (-.02, -.35, .06), ZINC('#8d8f88'), 'b'); case((.026, .03, .09), (-.02, -.312, .085), ZINC('#8d8f88'), 'k'); pipe([(0, .5, .03), (0, .2, .03)], .013, ZINC(), 4)


@part
def compressor():                                                       # it stands on the loft: .95 x .42, 0 is the floor under its middle
    c, d = TIN('#5f7a74'), IRON('#3f4442'); along([(0, -.45), (.12, -.43), (.175, -.34), (.175, .34), (.12, .43), (0, .45)], 9, c, (0, .27, 0)); [case((.05, .14, .30), (x, .07, 0), d, 'tb') for x in (-.28, .28)]; case((.72, .03, .26), (0, .45, 0), d, 'b')
    along([(0, -.36), (.10, -.36), (.105, -.10)], 7, IRON('#6c706c'), (0, .575, 0)); case((.17, .20, .17), (.17, .56, 0), d, 'b'); [case((.20, .016, .20), (.17, .675 + i * .045, 0), ZINC('#8d8f88'), 'b' if i else '') for i in range(3)]
    with move((0, 0, .14)): disc((.17, .58, 0), .155, TIN('#9c3527'), 10, .03); disc((-.10, .575, 0), .07, TIN('#9c3527'), 7, .03)
    quads([[(-.10, .645, .134), (-.10, .630, .134), (.17, .715, .134), (.17, .735, .134)], [(-.10, .505, .134), (.17, .425, .134), (.17, .445, .134), (-.10, .52, .134)]], RUB()); pipe([(.27, .70, 0), (.37, .70, 0), (.37, .40, 0)], .014, M('bare', '#a98a4c'), 4); disc((-.32, .53, .075), .045, SKIN('#d8d3c0'), 7, .08, ZINC())


def hook(x=0, y=0, d=.11): case((.05, .09, .008), (x, y, .004), IRON('#4d4d4b'), 'k'); pipe([(x, y, .004), (x, y - .01, d), (x, y + .03, d + .012)], .007, IRON('#4d4d4b'), 4)
@part
def exhaust():                                                          # a new one: on a hook, 1.55 long
    z = .085; turned([(.02, -1.0), (.072, -.95), (.072, -.50), (.02, -.45)], 8, ZINC('#9a9c94'), (0, 0, z)); pipe([(.10, .0, z), (0, -.10, z), (0, -.46, z)], .024, ZINC(), 5, caps='a'); pipe([(0, -1.0, z), (0, -1.38, z), (-.12, -1.50, z)], .022, ZINC(), 5, caps='b'); hook(.05, -.085)
@part
def exhaust2():                                                         # an old one, with a flat box
    z = .085; c = IRON('#7d5a44'); soft((.20, .50, .11), (0, -.52, z), c, .03, 'k'); pipe([(.05, .02, z), (.05, -.28, z)], .024, c, 5, caps='a'); pipe([(-.04, -.76, z), (-.04, -1.12, z), (.07, -1.24, z)], .022, c, 5, caps='b'); hook(.05, -.075)


@part
def cap():                                                              # a hubcap, 0 is its middle
    lying([(.175, .004), (.155, .03), (.07, .03), (0, .055)], 10, ZINC('#c4c5be'))
@part
def cap2():
    lying([(.165, .004), (.145, .032)], 11, ZINC('#b0b1aa')); lying([(.145, .032), (.08, .014)], 11, TIN('#ffffff', 'c')); lying([(.08, .014), (.04, .045), (0, .048)], 7, ZINC('#c4c5be'))


@part
def jackstand():                                                        # .34 high
    c = TIN('#a8762c'); a, b = .11, .035; q = lambda s, y: [(-s, y, s), (s, y, s), (s, y, -s), (-s, y, -s)]; A, B = q(a, .02), q(b, .24); quads([[A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]] for i in range(4)] + [B], c); case((.24, .02, .24), (0, .01, 0), c, 'b'); case((.032, .09, .032), (0, .28, 0), ZINC(), 'tb'); case((.05, .025, .10), (0, .33, 0), ZINC(), '')


@part
def creeper():                                                          # one lies on it under a car. It leans at the wall: 0 is the floor, the wall is z 0
    with move((0, .0, .15), (-7.5, 0, 0)):
        c = W_('#7a5c3c'); [case((.13, .96, .018), (x, .50, 0), c if x else W_('#8a6a48'), 'k') for x in (-.14, 0, .14)]; [case((.42, .05, .03), (0, y, -.024), W_('#5d452d'), 'k') for y in (.1, .88)]; case((.30, .17, .04), (0, .87, .03), RUB('#4a2f28'), 'k'); [case((.03, .05, .05), (x, y, -.055), IRON('#4d4d4b'), 'kf') for x in (-.18, .18) for y in (.1, .88)]


@part
def engine():                                                           # taken out of somebody's car, on two timbers: .62 x .42, 0 is the floor. Its front is +z
    i, g_, d = IRON('#5a5a54'), IRON('#6d7f78'), IRON('#35342f'); [case((.66, .08, .09), (0, .04, z), W_('#75624a'), 'b') for z in (-.12, .12)]
    with move((0, .08, 0)):
        quads([[(-.20, 0, .08), (.20, 0, .08), (.24, .13, .12), (-.24, .13, .12)], [(.20, 0, .08), (.20, 0, -.08), (.24, .13, -.12), (.24, .13, .12)], [(-.20, 0, -.08), (-.20, 0, .08), (-.24, .13, .12), (-.24, .13, -.12)]], d)
        soft((.50, .24, .27), (0, .23, 0), i, .012, 'bk'); case((.50, .09, .23), (0, .395, 0), ZINC('#8d8a80'), 'bk'); soft((.44, .095, .12), (0, .465, -.02), g_, .022, 'b'); turned([(.028, 0), (.028, .03), (0, .034)], 6, d, (-.14, .505, -.02))
        for k in range(4): x = -.18 + k * .12; pipe([(x, .385, .11), (x, .375, .165), (x + .02, .31, .185)], .020, IRON('#7d5a44'), 4); case((.018, .018, .05), (x + .03, .43, .135), SKIN('#d8d3c0'), 'k')
        pipe([(-.20, .30, .19), (.20, .30, .19), (.24, .20, .19)], .027, IRON('#7d5a44'), 5, caps='ab'); along([(.10, .25), (.10, .285), (0, .285)], 9, d, (0, .20, 0)); along([(0, -.30), (.16, -.30), (.17, -.25)], 9, IRON('#6c6a62'), (0, .22, 0)); pipe([(.14, .22, .13), (.14, .22, .20)], .042, TIN('#a04a32'), 7, caps='b')


@part
def oils():                                                             # a shelf .95 wide with an oiler and a funnel: 0 is the wall, its upper side. Its tins are filldecor/can
    w = W_('#7d6748'); case((.95, .025, .13), (0, -.0125, .065), w, 'k'); case((.95, .014, .008), (0, .035, .126), w, 'lr'); [case((.012, .05, .012), (x, .02, .122), w, 'bk') for x in (-.469, .469)]; [quads([[(x, -.15, 0), (x, -.025, .10), (x, -.025, 0)]], IRON('#4d4d4b'), True) for x in (-.36, .36)]
    turned([(.045, 0), (.05, .02), (.012, .10)], 7, M('bare', '#a98a4c'), (.17, 0, .065)); pipe([(.17, .09, .065), (.19, .16, .065), (.27, .215, .075)], .006, M('bare', '#a98a4c'), 3)
    with move((.02, -.13, .085), (180, 0, 0)): turned([(.075, -.06), (.018, .03), (.010, .12)], 7, TIN('#8d8f88')); case((.006, .006, .09), (0, -.03, .04), DARK_(), 'kf')


@part
def gaskets():                                                          # paper and copper on two nails: .5 x .7, 0 is the upper nail
    g_, c = SKIN('#6d6455'), M('bare', '#a8744a')
    with move((0, -.27, .008), (0, 0, 91)): o = [(-.27, -.075), (.27, -.075), (.28, .06), (.25, .08), (-.27, .08)]; flat([[(a + .012, b + .012) for a, b in o]], 0, g_); flat([o] + [ngon(7, .047, -.19 + i * .125, 0) for i in range(4)], .008, c)
    for x, y, r, m, z in ((.22, -.07, .09, c, .012), (.235, -.10, .07, g_, .02)): flat([ngon(8, r, x, y), ngon(6, r * .78, x, y)], z, m)
    with move((.20, -.34, .01), (0, 0, 84)): flat([[(-.12, -.05), (.12, -.05), (.12, .05), (-.12, .05)], ngon(6, .03, -.055, 0), ngon(6, .03, .055, 0)], 0, g_)


@part
def radio():                                                            # on a little board of its own
    case((.40, .022, .15), (0, -.011, .075), W_('#6f5335'), 'k'); [quads([[(x, -.13, 0), (x, -.022, .12), (x, -.022, 0)]], IRON('#4d4d4b'), True) for x in (-.14, .14)]; soft((.32, .206, .11), (0, .087, .07), W_('#8a4f30'), .016, 'bk'); z = .1262; quads([[(-.14, .025, z), (.04, .025, z), (.04, .165, z), (-.14, .165, z)]], SKIN('#b8a67c')); quads([[(-.14, .042 + i * .025, z + .002), (.04, .042 + i * .025, z + .002), (.04, .048 + i * .025, z + .002), (-.14, .048 + i * .025, z + .002)] for i in range(5)], W_('#5d3a24'))
    disc((.098, .118, z + .004), .036, SKIN('#d8d0b4'), 9); quads([[(.095, .118, z + .006), (.101, .118, z + .006), (.118, .145, z + .006), (.114, .147, z + .006)]], SKIN('#8f2b1f')); [case((.022, .022, .014), (x, .05, z + .007), RUB('#2e2a27'), 'k') for x in (.075, .122)]; pipe([(-.13, .185, .03), (-.28, .52, .03)], .003, ZINC(), 3); pipe([(.15, .03, .03), (.22, .02, .012), (.24, -.35, .012)], .005, DARK_(), 3)


@part
def mask():                                                             # a welder's: on a hook
    c = M('plastic', '#3a3b38'); n = 4; A = [(-PI / 2 + PI * i / n) for i in range(n + 1)]; f = lambda y, r, d: [(r * sin(a), y, .015 + d * cos(a)) for a in A]; L = [f(.05, .07, .06), f(-.02, .115, .115), f(-.20, .115, .12), f(-.33, .07, .06)]; V = [p for l in L for p in l]; m = n + 1; mesh(V, [[j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1] for j in range(3) for i in range(n)], c, 50)
    case((.12, .065, .03), (0, -.09, .128), IRON('#6c6e6d'), 'k'); quads([[(-.045, -.11, .1445), (.045, -.11, .1445), (.045, -.07, .1445), (-.045, -.07, .1445)]], SKIN('#1f2f26')); case((.006, .006, .07), (0, .05, .035), DARK_(), 'k')


@part
def broom():                                                            # leans at the wall: 0 is the floor, the wall is z 0
    with move((0, .0, .10), (-4, 0, 0)): pipe([(0, .10, 0), (.0, 1.45, 0)], .013, W_('#b08a55'), 5, caps='b'); case((.34, .045, .06), (0, .105, 0), W_('#7a5b3a')); quads([[(-.16, .083, .025), (-.19, 0, .035), (.18, .0, .035), (.16, .083, .025)], [(.16, .083, -.025), (.18, 0, -.035), (-.19, 0, -.035), (-.16, .083, -.025)], [(.16, .083, .025), (.18, 0, .035), (.18, 0, -.035), (.16, .083, -.025)], [(-.16, .083, -.025), (-.19, 0, -.035), (-.19, 0, .035), (-.16, .083, .025)]], SKIN('#8a6a3c'))


@part
def bucket():                                                           # sawdust for what has dripped, and a scoop
    c = TIN('#6f6a5c'); turned([(.115, 0), (.155, .285)], 9, c); turned([(.155, .285), (.142, .23)], 9, c); turned([(.142, .23), (0, .275)], 9, M('plaster', '#b8935c')); pipe([(-.152, .27, 0), (-.13, .30, .10), (.13, .30, .10), (.152, .27, 0)], .005, ZINC(), 3); case((.07, .012, .16), (.03, .285, -.03), ZINC(), 'b', rot=(28, 35, 0)); pipe([(-.01, .32, -.09), (-.07, .385, -.18)], .012, W_('#a8824e'), 4, caps='b')


@part
def driptray():                                                         # under two barrels: 1 x 1, gets stretched, 7 cm high
    c = IRON('#5b5247'); k, h = .5, .07; i = k - .012; O = [(-k, k), (k, k), (k, -k), (-k, -k)]; q = lambda a, b: [[(*a[j], 0), (*a[(j + 1) % 4], 0), (*b[(j + 1) % 4], h), (*b[j], h)] for j in range(4)]; I = [(x / k * i, z / k * i) for x, z in O]; T = lambda f: [(x, y, z) for x, z, y in f]
    quads([T(f) for f in q(O, O)] + [T(f)[::-1] for f in q(I, I)] + [[(O[j][0], h, O[j][1]), (O[(j + 1) % 4][0], h, O[(j + 1) % 4][1]), (I[(j + 1) % 4][0], h, I[(j + 1) % 4][1]), (I[j][0], h, I[j][1])] for j in range(4)], c); quads([[(-i, .032, i), (i, .032, i), (i, .032, -i), (-i, .032, -i)]], SKIN('#211c17'))


# ------------------------------------------------------------------ rooms
@part
def fan():                                                              # on the wall, looks to +z and down: 0 is where it is screwed on
    c = TIN('#8fa39c'); lying([(.06, 0), (.055, .03), (0, .035)], 7, c); pipe([(0, 0, .03), (0, .01, .10), (0, .10, .13)], .014, c, 4)
    def hoop(r, z, n=10): a, b = ([(*p, z) for p in ngon(n, q)] for q in (r, r - .008)); quads([[a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]] for k in range(n)], w, True)
    with move((0, .13, .15), (14, 0, 0)):
        lying([(.055, -.09), (.065, 0), (.03, .03), (0, .03)], 7, c); w = ZINC('#b9bab2'); hoop(.17, .025); hoop(.17, .10); hoop(.10, .125, 8)
        for k in range(3):
            with move((0, 0, .065), (0, 0, k * 120)): quads([[(-.02, .02, -.01), (.03, .02, .012), (.085, .13, .016), (-.03, .145, -.016)]], SKIN('#6f8a84'), True)
        for k in range(6):
            with move((0, 0, 0), (0, 0, k * 60)): quads([[(-.003, .17, .025), (.003, .17, .025), (.003, .17, .10), (-.003, .17, .10)], [(-.003, .17, .10), (.003, .17, .10), (.003, 0, .135), (-.003, 0, .135)]], w, True)
        disc((0, 0, .137), .03, TIN('#9c3527'), 7, .008)
    pipe([(0, -.02, .02), (.02, -.3, .012), (0, -.75, .012)], .005, DARK_(), 3)


@part
def sacks():                                                            # two of them: .5 x .32, 0 is the floor and the wall
    def bag(w, h, d, c): e = h * .30; soft((w, h + e, d), (0, (h - e) / 2, 0), M('plaster', c), e, 'b'); quads([[(s * w * .5, h * .30, -d * .2), (s * w * .5, h * .30, d * .2), (s * (w * .5 + .045), h * .55, d * .25), (s * (w * .5 + .045), h * .55, -d * .25)][::-s] for s in (-1, 1)], M('plaster', c), True)
    with move((0, 0, .17), (0, 3, 0)): bag(.50, .17, .30, '#a08c64')
    with move((.02, .155, .165), (0, -6, 1)): bag(.48, .16, .28, '#8f7c58')


@part
def tarp():                                                             # rolled up, 1.7 long along x: 0 is the floor under its middle
    c = M('plaster', '#5f6a4c'); along([(.125, -.85), (.142, -.52), (.126, -.45), (.145, .0), (.126, .45), (.142, .55), (.12, .85)], 7, c, (0, .128, 0)); quads([[(-.84, .02, .10), (.80, .02, .09), (.78, .005, .27), (-.80, .005, .24)]], c)
    for s in (-1, 1):
        with move((s * .845, .128, 0), (0, s * 90, 0)): disc((0, 0, 0), .122, c, 7); disc((0, 0, .003), .06, SKIN('#3a4030'), 6)


@part
def bulb():                                                             # a dead one on its wire: 0 is the ceiling, hangs down .62
    pipe([(0, 0, 0), (.005, -.5, 0)], .005, DARK_(), 3); turned([(.022, -.555), (.018, -.49)], 5, RUB('#2e2a27')); turned([(0, -.66), (.033, -.62), (.014, -.555)], 6, SKIN('#b9b49c'))


# ------------------------------------------------------------------ outside
@part
def scrap():                                                            # what comes off cars, leans at the wall: 1.3 wide, .95 high. 0 is the ground and the wall
    z = ZINC('#b4b5ae'); sec = [(0, -.06), (.04, -.035), (.04, .035), (0, .06)]; q = [(0, 0), (.12, .05), (.50, .075), (.88, .05), (1.0, 0)]
    with move((-.52, .0, .15), (-8, 0, -3)): quads([[(-sec[k][1], q[i][0], q[i][1] + sec[k][0]), (-sec[k + 1][1], q[i][0], q[i][1] + sec[k + 1][0]), (-sec[k + 1][1], q[i + 1][0], q[i + 1][1] + sec[k + 1][0]), (-sec[k][1], q[i + 1][0], q[i + 1][1] + sec[k][0])][::-1] for i in range(4) for k in range(3)], z, True)      # a bumper on its end
    with move((-.02, .0, .17), (-13, 0, -3)):                          # a grille
        o = [(-.36, 0), (.36, 0), (.42, .10), (.36, .38), (-.36, .38), (-.42, .10)]; i = [(x * .88, .20 + (y - .20) * .74) for x, y in o]; slab(o, 0, .03, z, [i]); [case((.018, .30, .016), (-.30 + k * .10, .2, .008), z, 'kbt') for k in range(7)]
    with move((.45, .255, .10), (-9, 0, 0)): lying([(.255, -.05), (.255, .05), (.215, .03), (.15, .0), (.10, .035), (.045, .03)], 11, IRON('#8a5a44')); disc((0, 0, .0), .05, DARK_(), 6)      # a wheel


@part
def cardoor():                                                          # leans at the wall, .95 wide, 1.1 high: 0 is the ground and the wall
    c = TIN('#ffffff', 'c'); o = [(-.47, .0), (.30, .0), (.45, .16), (.48, .58), (.30, 1.04), (.22, 1.08), (-.40, 1.08), (-.47, 1.02)]; h = [(-.39, .63), (.38, .63), (.24, 1.0), (-.39, 1.0)]
    with move((0, .012, .225), (-11, 0, 0)):
        slab(o, -.045, .0, c, [h]); [case((.90, .012, .008), (0, y, .003), TIN('#c0c0c0', 'c'), 'klr') for y in (.20, .585)]; case((.13, .022, .03), (-.36, .52, .018), ZINC('#b4b5ae'), 'k'); stud((-.36, .46, .001), (0, 0, 1), .014, ZINC(), 6, .5)
        quads([[(-.39, .63, -.03), (-.15, .63, -.03), (-.39, .84, -.03)], [(.38, .63, -.03), (.33, .76, -.03), (.16, .63, -.03)]], SKIN('#8fa39c')); flat([o, h], -.046, DARK_('#3a342e'))


@part
def coil():                                                             # a garden hose on a hook: 0 is the hook
    m = M('plastic', '#4f6a48'); case((.09, .12, .012), (0, 0, .006), IRON('#4d4d4b'), 'k'); case((.07, .03, .12), (0, 0, .07), IRON('#4d4d4b'), 'k')
    pipe([(w * sin(a), .02 - r + r * cos(a), .045 + .022 * a / PI) for k, (r, w) in enumerate(((.23, .17), (.21, .19), (.245, .16))) for a in [(k + j / 7) * TAU for j in range(7)]] + [(.02, .02, .10), (.17, -.36, .09), (.15, -.66, .07), (.08, -.86, .05)], .015, m, 3)


@part
def whirl():                                                            # turns in the wind on the roof and sucks the fumes out: 0 is the roof, .62 high
    z = ZINC('#a5a69d'); case((.50, .03, .50), (0, .015, 0), ZINC('#8d8f88'), 'b'); turned([(.18, .03), (.17, .22)], 8, ZINC('#8d8f88')); R = [(.20, .22), (.265, .36), (.17, .53)]; n = 11; l = []; d = []; p = lambda r, y, t: (r * cos(t), y, -r * sin(t))
    for k in range(n):
        a, b, c = (k / n * TAU, (k + .62) / n * TAU, (k + 1) / n * TAU)
        for (r0, y0), (r1, y1) in zip(R, R[1:]): l.append([p(r0, y0, a), p(r0 * .93, y0, b), p(r1 * .93, y1, b), p(r1, y1, a)]); d.append([p(r0 * .93, y0, b), p(r0, y0, c), p(r1, y1, c), p(r1 * .93, y1, b)])
    quads(l, z); quads(d, ZINC('#4f504b')); turned([(.18, .525), (0, .58)], 9, z)


@part
def box_():                                                             # a box for wires on a wall, .1 x .1
    case((.10, .10, .05), (0, 0, .025), IRON('#7f837b'), 'k')


@part
def belts():                                                            # fan belts and hoses on a rail, 1.15 long: 0 is its middle
    case((1.15, .07, .02), (0, 0, .012), W_('#7a5b3a'), 'k'); m = RUB('#2a2724')
    for i, (x, h, w) in enumerate(((-.47, .62, .05), (-.33, .48, .045), (-.18, .74, .055), (-.05, .55, .045))):
        z = .05 + i % 2 * .012; o = [(x + w * .6, -.02), (x, .016), (x - w * .6, -.02), (x - w, -h + w), (x, -h), (x + w, -h + w)]; n = [(x + (a - x) * .70, b + (-.013 if b > -.1 else .013)) for a, b in o]; band(o, n, z + .018, m); case((.014, .014, .07), (x, -.005, .035), ZINC(), 'kb')
    for x, l in ((.16, .5), (.36, .62)): pipe([(x - .01, -l, .05), (x, -.05, .055), (x + .035, .02, .058), (x + .105, .02, .058), (x + .14, -.05, .055), (x + .13, -l * .85, .05)], .021, RUB(), 4)
    quads([[(.48, -.17, .03), (.56, -.17, .03), (.56, -.01, .03), (.48, -.01, .03)]], SKIN('#c9b98d'))


@part
def tap():                                                              # out of the ground, for the hose
    b = M('bare', '#a98a4c'); pipe([(0, -.1, .05), (0, .72, .05), (0, .72, .12), (0, .65, .13)], .014, ZINC('#8f8f86'), 4); case((.05, .05, .05), (0, .72, .085), b, 'k'); case((.09, .012, .018), (0, .767, .085), IRON('#8f3026'), 'b'); case((.07, .025, .05), (0, .38, .027), ZINC(), 'k')


@part
def aerial():                                                           # 2.6 high, its wires reach .9
    z = ZINC(); case((.2, .03, .2), (0, .015, 0), IRON('#55564f'), 'b'); pipe([(0, .03, 0), (0, 2.6, 0)], .02, z, 4, caps='b'); pipe([(-.55, 2.45, 0), (.62, 2.45, 0)], .011, z, 3); [pipe([(-.5 + i * .33, 2.465, -l), (-.5 + i * .33, 2.465, l)], .007, z, 3) for i, l in enumerate((.46, .38, .32, .28))]; [pipe([(0, 1.9, 0), (x, .0, y)], .005, DARK_('#3c3a36'), 3) for x, y in ((-.9, .5), (.9, .5), (0, -.9))]


run('workdecor')