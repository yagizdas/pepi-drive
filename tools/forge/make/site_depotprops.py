"""What stands about in a cargo depot and is no furniture: the cabinet that starts it, tyres, a bench (both used all over the world), what makes its rooms and its yard look used (src/art/depot/starter.js, props.js, art/buildings.js put them up)"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import site_ as ST
from mathutils import Euler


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


# ------------------------------------------------------------------ the cabinet that starts a depot: 0 is the ground under its middle, it opens to +z. A battery stands at 0, .74, .02
GREEN, LIGHT = '#77867a', '#a9aa98'
@part
def starter():
    p, d, i, z, bl = M('steel', GREEN), M('steel', '#4b5850'), M('steel', LIGHT), M('bare', '#9a9b94'), M('plain', '#171614'); X, y0, y1, zb, zf = .40, .17, 1.47, -.21, .198
    for s in (-1, 1):                                                   # edges folded round, so they catch the light
        e = .012; quads([[(s * X, y0, zb + e), (s * X, y1, zb + e), (s * X, y1, zf - e), (s * X, y0, zf - e)][::s], [(s * X, y0, zf - e), (s * X, y1, zf - e), (s * (X - e), y1, zf), (s * (X - e), y0, zf)][::s], [(s * X, y1, zb + e), (s * X, y0, zb + e), (s * (X - e), y0, zb), (s * (X - e), y1, zb)][::s]], p)
        for k in range(5): case((.008, .012, .22), (s * (X + .002), .30 + k * .035, 0), d, only='tr' + 'fk' if s > 0 else 'tlfk'); case((.002, .014, .22), (s * (X + .0006), .285 + k * .035, 0), bl, only='r' if s > 0 else 'l')
    quads([[(X - .012, y0, zb), (-X + .012, y0, zb), (-X + .012, y1, zb), (X - .012, y1, zb)], [(-X, y0, zb), (X, y0, zb), (X, y0, zf), (-X, y0, zf)]], p)
    a, b0, b1 = .352, .222, 1.418; F = lambda x0, x1, v0, v1: [(x0, v0, zf), (x1, v0, zf), (x1, v1, zf), (x0, v1, zf)]; quads([F(-X + .012, -a, y0, y1), F(a, X - .012, y0, y1), F(-a, a, y0, b0), F(-a, a, b1, y1)], p)
    case((a * 2, b1 - b0, .03), (0, (b0 + b1) / 2, zf - .015), d, only='lrtb', inside=True)                       # the folded edge the door lies on, a strip of rubber round it
    for s in (-1, 1): case((.014, b1 - b0 + .03, .006), (s * (a + .012), (b0 + b1) / 2, zf + .003), bl, 'k'); case((a * 2 + .01, .014, .006), (0, (b0 + b1) / 2 + s * ((b1 - b0) / 2 + .008), zf + .003), bl, 'klr')
    w, t0, t1, k = .388, .205, 1.445, zf - .03; grid((-w, t0, zb + .012), (2 * w, 0, 0), (0, t1 - t0, 0), 3, 4, i)                       # inside: light paint
    grid((-w, t0, k), (0, 0, zb + .012 - k), (0, t1 - t0, 0), 2, 4, i); grid((w, t0, zb + .012), (0, 0, k - zb - .012), (0, t1 - t0, 0), 2, 4, i); grid((-w, t0, k), (2 * w, 0, 0), (0, 0, zb + .012 - k), 3, 1, i); grid((-w, t1, zb + .012), (2 * w, 0, 0), (0, 0, k - zb - .012), 3, 1, i)
    W = .432; R = [(-.238, 1.476), (.244, 1.476), (.244, 1.492), (.252, 1.492), (.252, 1.522), (.244, 1.532), (-.238, 1.502)]
    for (z0, h0), (z1, h1) in zip(R, R[1:] + R[:1]): quads([[(-W, h0, z0), (W, h0, z0), (W, h1, z1), (-W, h1, z1)]], p)
    quads([[(s * W, v, u) for u, v in R][::-s] for s in (-1, 1)], p)                       # the little roof: it runs off to the back
    case((.78, .012, .38), (0, 1.473, 0), bl, only='lrfk')
    turned([(.064, 1.508), (.060, 1.538), (.050, 1.552)], 10, d, (.3, 0, .06))                                     # what holds the lamp, a cage over it
    for a in (.4, .4 + PI / 2): pipe([(.3 + .058 * cos(a), 1.535, .06 + .058 * sin(a)), (.3 + .058 * cos(a), 1.60, .06 + .058 * sin(a)), (.3, 1.637, .06), (.3 - .058 * cos(a), 1.60, .06 - .058 * sin(a)), (.3 - .058 * cos(a), 1.535, .06 - .058 * sin(a))], .0035, z, 4)
    for x in (-1, 1):                                                   # feet of angle iron on a frame, bolted down
        for u in (-1, 1): X1, Z1 = x * .362, u * .168 - .006; case((.042, .17, .006), (X1 - x * .002, .085, Z1 + u * .0195), d, 'bt'); case((.006, .17, .046), (X1 + x * .02, .085, Z1), d, 'bt'); case((.10, .008, .09), (X1, .008, Z1), d, 'b'); stud((X1 - x * .03, .012, Z1 - u * .022), (0, 1, 0), .011, z, 6, .8)
        case((.03, .03, .34), (x * .375, .155, -.006), d, 't')
    for u, s in ((.17, 1), (-.19, -1)): case((.72, .035, .006), (0, .152, u), d, 't')
    pipe([(-.14, .18, -.10), (-.14, -.02, -.10)], .030, z, 8); pipe([(-.06, .18, -.12), (-.06, -.02, -.12)], .018, M('plastic', '#24211f'), 6)                                  # what goes into the ground
    case((.772, .018, .345), (0, .731, .0), i, 'k'); case((.772, .05, .004), (0, .714, .1755), i, 'b'); case((.36, .0035, .25), (0, .7412, .02), M('plastic', '#2a2724'), 'kb')                       # the shelf, a rubber mat where the battery stands
    for s in (-1, 1): case((.02, .09, .16), (s * .372, .676, -.03), d, 't')
    with move((0, .205, -.03)):                                          # below it the dynamo's relay box
        c = M('steel', '#5f6a63'); soft((.40, .30, .22), (-.10, .155, -.03), c, .008, 'bk'); case((.14, .07, .002), (-.10, .225, .081), M('steel', '#a8842c'), only='f')
        for q in range(4): case((.26, .010, .006), (-.10, .065 + q * .028, .083), bl, only='f'); case((.26, .004, .012), (-.10, .073 + q * .028, .086), c, only='tf')
        pipe([(.16, .0, -.05), (.16, .30, -.05), (.16, .52, -.05)], .012, z, 6); soft((.10, .13, .08), (.22, .09, -.06), M('plastic', '#3a302a'), .006, 'bk'); pipe([(.10, .24, -.05), (.24, .24, -.05), (.24, .15, -.05)], .008, M('plastic', '#24211f'), 5, .03)
    with move((0, 1.19, -.186)):                                         # the board with the switch: slate, knives of copper
        sl, cu, po = M('plain', '#2b2c2e'), M('bare', '#b8774a'), M('plastic', '#d6cfbc'); soft((.50, .36, .022), (0, .02, .011), sl, .004, 'kb')
        for x in (-.21, .21):
            for y in (-.13, .17): stud((x, y, .022), (0, 0, 1), .009, M('bare', BRASS), 6, .6)
        for x in (-.032, .032):
            for y in (-.075, .085): case((.022, .030, .026), (x, y, .035), cu, 'k')
            case((.007, .165, .020), (x, .01, .052), cu, 'k')
        case((.095, .016, .016), (0, .098, .060), M('plastic', '#3b1d16'), ''); pipe([(0, .098, .060), (0, .115, .115)], .011, M('plastic', '#8d2a1e'), 7, caps='b')
        for x in (-.155, .155):                                          # two fuses in their clips
            soft((.055, .15, .018), (x, .02, .031), po, .004, 'k'); pipe([(x, -.035, .052), (x, .075, .052)], .0135, po, 8, caps='ab')
            for y in (-.035, .075): pipe([(x, y - .013, .052), (x, y + .013, .052)], .016, cu, 8, caps='ab')
        for s, c in ((-1, '#8f2b1f'), (1, '#1f1d1c')):                   # thick leads down to the terminals, each with its clamp
            m = M('plastic', c); pipe([(s * .155, -.075, .045), (s * .165, -.13, .07), (s * .255, -.16, .12), (s * .255, -.235, .17), (s * .165, -.235, .205)], .0125, m, 7, .05, 3)
            with move((s * .158, -.232, .206), (0, 0 if s > 0 else 180, 0)):    # jaws towards the middle
                for v in (-1, 1): quads([[(.02, v * .020, -.012), (.02, v * .020, .012), (-.045, v * .013, .012), (-.045, v * .013, -.012)][::v], [(.02, v * .020, .012), (.02, v * .007, .012), (-.045, v * .003, .012), (-.045, v * .013, .012)][::-v], [(.02, v * .020, -.012), (.02, v * .007, -.012), (-.045, v * .003, -.012), (-.045, v * .013, -.012)][::v]], m); case((.030, .010, .020), (-.058, v * .008, 0), cu, '')
                case((.034, .030, .026), (.037, 0, 0), m, '')


@part
def starter_door():                                                     # 0 is its hinge, at the lower corner: x 0 to .80, y 0 to 1.28, its face at z .018, its back at -.018
    p, d, i, z, bl = M('steel', GREEN), M('steel', '#5b685e'), M('steel', LIGHT), M('bare', IRON), M('plain', '#171614'); W, H, f, b, e = .80, 1.28, .018, -.018, .007
    def rect(x0, x1, v0, v1, z, s=1): q = [(x0, v0, z), (x1, v0, z), (x1, v1, z), (x0, v1, z)]; return q if s > 0 else q[::-1]
    fields = [(.10, .70, .09, .30), (.075, .725, .735, 1.165)]; ys = [e, .09, .30, .735, 1.165, H - e]; L = [rect(e, W - e, ys[0], ys[1], f), rect(e, W - e, ys[2], ys[3], f), rect(e, W - e, ys[4], ys[5], f)]
    for x0, x1, v0, v1 in fields: L += [rect(e, x0, v0, v1, f), rect(x1, W - e, v0, v1, f)]
    q = rect(e, W - e, e, H - e, f); o = rect(0, W, 0, H, f - e); g_ = rect(0, W, 0, H, b); L += [[o[j], o[(j + 1) % 4], q[(j + 1) % 4], q[j]] for j in range(4)] + [[g_[j], g_[(j + 1) % 4], o[(j + 1) % 4], o[j]] for j in range(4)]; quads(L, p)
    def dish(f4, a, dz, m, floor):                                      # a field pressed in
        x0, x1, v0, v1 = f4; A, B = rect(x0, x1, v0, v1, f), rect(x0 + a, x1 - a, v0 + a, v1 - a, f - dz); quads([[A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]] for j in range(4)], m); quads([B], floor)
    dish(fields[1], .010, .010, p, d); dish(fields[0], .006, .012, p, bl)
    for k in range(6): y = .288 - k * .0325; quads([[(.106, y - .0275, f + .008), (.694, y - .0275, f + .008), (.694, y, f - .010), (.106, y, f - .010)], [(.106, y - .0305, f + .002), (.694, y - .0305, f + .002), (.694, y - .0275, f + .008), (.106, y - .0275, f + .008)]], p)
    w = .028; quads([rect(0, W, 0, w, b, -1), rect(0, W, H - w, H, b, -1), rect(0, w, w, H - w, b, -1), rect(W - w, W, w, H - w, b, -1)], p); A, B = rect(w, W - w, w, H - w, b), rect(w, W - w, w, H - w, f - .014); quads([[A[(j + 1) % 4], A[j], B[j], B[(j + 1) % 4]] for j in range(4)], i)                       # its back: a folded edge, the sheet behind it
    with move((W - w, w, f - .014), (0, 180, 0)): grid((0, 0, 0), (W - 2 * w, 0, 0), (0, H - 2 * w, 0), 2, 3, i)
    for x in (.24, .56): case((.05, H - 2 * w - .02, .012), (x, H / 2, f - .020), i, 'ftb')
    case((.17, .24, .0012), (.40, .98, f - .0275), M('plain', PAPER), only='k')                                 # how it is done, on a card
    for k in range(5): case((.13, .010 if k else .020, .001), (.40, 1.065 - k * .038, f - .0288), M('plain', '#4a4238'), only='k')
    rod_ = [(.742, .10, b - .004), (.742, H - .10, b - .004)]; pipe(rod_, .007, z, 5); case((.05, .07, .014), (.742, .56, b - .006), z, 'f')
    for y in (.10, H - .10): case((.045, .022, .008), (.752, y, b - .004), z, '')
    with move((.738, .56, f)):                                            # the handle: a plate, a lever that hangs down
        soft((.052, .15, .006), (0, 0, .003), z, .002, 'k'); pipe([(0, .025, 0), (0, .025, .030)], .012, z, 8, caps='b'); soft((.024, .135, .012), (0, -.022, .034), M('steel', '#2f2d2a'), .004)
        for y in (-.062, .062): stud((0, y, .006), (0, 0, 1), .006, M('bare', BRASS), 6)
        stud((0, -.005, .0061), (0, 0, 1), .007, bl, 6, .05)
    for y in (.16, .64, 1.12): pipe([(-.004, y - .045, .012), (-.004, y + .045, .012)], .0095, z, 7, caps='ab'); case((.046, .076, .003), (.026, y, f + .0015), z, 'k'); [stud((.032, y + v, f + .003), (0, 0, 1), .0055, M('steel', '#35322e'), 5) for v in (-.022, .022)]
    P = [(.345, .665), (.455, .665), (.40, .570)]; c = (.40, .633); quads([[(x, y, f + .0012) for x, y in ((.33, .44), (.47, .44), (.40, .565))]], M('steel', '#1d1b19')); quads([[(x, y, f + .0024) for x, y in ((.3455, .449), (.4545, .449), (.40, .546))]], M('steel', '#b98d2c'))      # mind the current
    quads([[(x, y, f + .0036) for x, y in t] for t in (((.412, .525), (.383, .489), (.402, .493)), ((.399, .497), (.398, .489), (.417, .493)), ((.3985, .458), (.417, .493), (.400, .489)))], M('steel', '#1d1b19'))


# ------------------------------------------------------------------ a tyre: lies on y 0, .64 across and .2 high, stacks at .2
@part
def tyre():                                                             # 18 sides, 252 triangles: as many as the plain ring it replaces
    n = 18; base = '#ffffff'; c = lambda k: M('plastic', '#%02x%02x%02x' % ((int(255 * k),) * 3), 'rubber')
    prof = [(.305, .024, (.55, -.84)), (.320, .052, None), (.320, .146, None), (.305, .174, (.55, .84)), (.186, .188, None), (.212, .099, None), (.186, .010, None)]; m = len(prof); at_ = lambda j, a: (prof[j][0] * cos(a), prof[j][1], prof[j][0] * sin(a))
    look = {0: (.8, -.6), 1: (1, 0), 2: (.8, .6), 3: (0, 1), 4: (-.96, .28), 5: (-.96, -.28), 6: (0, -1)}
    bins = {}
    for i in range(n):
        a0, a1 = i / n * TAU, (i + 1) / n * TAU
        for j in range(m):
            q = [at_(j, a0), at_((j + 1) % m, a0), at_((j + 1) % m, a1), at_(j, a1)]; r, y = look[j]
            N = lambda a, lean=0, twist=0: unit(v3((r * cos(a + twist), y + lean, r * sin(a + twist))))
            if j in (0, 2):                                             # shoulders: blocks and the gaps between them
                for t, k, e in (((0, 1, 2), 1, .0), ((0, 2, 3), .40, .9)): bins.setdefault(k, []).append(([q[v] for v in t], [N((a0, a0, a1, a1)[v], 0, e) for v in t]))
            elif j == 1:                                                # the tread itself
                for t, k, e in (((0, 1, 2), 1, .25), ((0, 2, 3), .62, -.35)): bins.setdefault(k, []).append(([q[v] for v in t], [N((a0, a0, a1, a1)[v], 0, e) for v in t]))
            elif j in (3, 6):                                           # side walls: they swell, so they shine in a ring
                s = 1 if j == 3 else -1; L = [(.62, .78 * s), (-.5, .86 * s)] if j == 3 else [(-.5, .86 * s), (.62, .78 * s)]; nn = [unit(v3((L[w][0] * cos(a), L[w][1], L[w][0] * sin(a)))) for w, a in ((0, a0), (1, a0), (1, a1), (0, a1))]; bins.setdefault(.92, []).append((q, nn))
            else: bins.setdefault(.34, []).append((q, [N(a0), N(a0), N(a1), N(a1)]))
    for k, l in sorted(bins.items()):
        P, N, I = [], [], []
        for q, nn in l: o = len(P); P += q; N += nn; w = np.cross(v3(q[1]) - v3(q[0]), v3(q[2]) - v3(q[0])); I += [x for t in range(1, len(q) - 1) for x in ((o, o + t, o + t + 1) if w.dot(v3(nn[0])) > 0 else (o, o + t + 1, o + t))]
        K._raw(P, N, I, c(k))


# ------------------------------------------------------------------ a bench: 1.6 wide, one sits at .47 looking to +z
@part
def bench():
    w = ['#8c6a48', '#96714b', '#84623f', '#8f6c47', '#87643f']; ir, z = M('steel', '#2f3431'), M('bare', '#8f8c82')
    for k, x in enumerate((-.131, 0, .131)): soft((1.6, .038, .116), (0, .451, x), M('wood', w[k]), .009)
    t = -7.5
    for k, y in enumerate((.655, .83)): soft((1.6, .125, .030), (0, y, -.196 - (y - .655) * .13), M('wood', w[3 + k]), .008, '', (t, 0, 0))
    O = [(.13, 0), (.215, 0), (.212, .022), (.176, .048), (.163, .15), (.172, .30), (.208, .395), (.205, .432), (-.178, .432), (-.196, .56), (-.236, .90), (-.246, .925), (-.262, .92), (-.268, .895), (-.232, .55), (-.212, .40), (-.190, .28), (-.192, .15), (-.214, .048), (-.250, .022), (-.253, 0), (-.168, 0), (-.160, .05), (-.146, .18), (-.118, .30), (-.06, .375), (.03, .385), (.095, .345), (.126, .25), (.130, .12)]
    for x in (-.62, .62):
        h = .021; n = len(O); mesh([(x + s * h, y, u) for s in (-1, 1) for u, y in O], [list(range(n)), list(range(n, 2 * n))[::-1]] + [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)], ir, 40)
        for u in (-.131, 0, .131): stud((x, .470, u), (0, 1, 0), .013, z, 6, .5)
        for y in (.655, .83): stud((x, y + .002, -.181 - (y - .655) * .13), (0, .13, 1), .013, z, 6, .5)
    pipe([(-.62, .22, -.155), (.62, .22, -.155)], .010, ir, 5)


# ------------------------------------------------------------------ the rooms. Plain lengths are 1 m long and get stretched. What hangs on a wall has the wall at z 0 and looks to +z
class scaled:
    """with scaled((x, y, z)): ...      everything in it is squashed"""
    def __init__(s, k): s.k = np.array(k, float)
    def __enter__(s): s.a, s.b = K._raw, ST._raw; K._raw = ST._raw = lambda P, N, I, mat, UV=None: s.a(np.asarray(P, float) * s.k, [unit(n) for n in np.asarray(N, float) / s.k], I, mat)
    def __exit__(s, *a): K._raw, ST._raw = s.a, s.b
def flat(x0, x1, y0, y1, z, mat): quads([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]], mat)
def leaf(w, h, at_, mat, tilt=0.): c, s = cos(math.radians(tilt)), sin(math.radians(tilt)); quads([[(at_[0] + x * c - y * s, at_[1] + x * s + y * c, at_[2]) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]], mat)
PINE, OAK, RED, ZN, STEEL_ = '#9a7a50', '#6f5236', '#8f3026', '#9c9d96', '#6e726b'


@part
def paint(): flat(-.5, .5, 0, 1, 0, M('plaster', '#ffffff', 'paint'))      # the lower half of a wall
@part
def mark(): flat(-.5, .5, 0, 1, 0, M('concrete', '#ffffff', 'paint'))       # a stripe on a floor (laid down by the game)
@part
def skirt(): quads([[(-.5, 0, .016), (.5, 0, .016), (.5, .10, .012), (-.5, .10, .012)], [(-.5, .10, .012), (.5, .10, .012), (.5, .108, 0), (-.5, .108, 0)]], M('wood', '#ffffff', 'wood'))
@part
def beam(): case((1, .15, .20), (0, -.075, 0), M('plain', '#ffffff', 'paint'), 'lrt')      # under a ceiling
@part
def conduit(): pipe([(0, 0, 0), (0, 1, 0)], .0115, M('bare', ZN), 4)
@part
def box_(): case((.09, .09, .05), (0, 0, .025), M('steel', '#7d7f78'), 'k'); stud((0, 0, .05), (0, 0, 1), .012, M('bare', WORN), 6)


def disc_y(r, y): quads([[(r * cos(a), y, -r * 1.15 * sin(a)) for a in (i / 7 * TAU for i in range(7))]], M('plain', '#54422f'))
@part
def coats():                                                            # a board with hooks, somebody's coat and cap: 0 is the middle of the board
    b, h = M('wood', OAK), M('bare', '#a29a86'); soft((1.0, .10, .022), (0, 0, .011), b, .005, 'k')
    for x in (-.38, -.13, .13, .38): pipe([(x, -.01, .02), (x, -.02, .065), (x, .03, .075)], .007, h, 4)
    c = M('plain', '#4a5046')
    with move((.13, 0, .075)):
        with scaled((1, 1, .42)): turned([(.25, -.98), (.215, -.60), (.19, -.17), (.10, -.09), (.045, -.05)], 8, c)
        for s in (-1, 1): pipe([(s * .15, -.16, 0), (s * .215, -.36, .012), (s * .225, -.70, .03)], .050, c, 5)
        quads([[(-.006, -.97, .1075), (.006, -.97, .1075), (.006, -.2, .084), (-.006, -.2, .084)]], M('plain', '#2c2f29'))
    with move((-.38, .0, .078), (64, 0, 0)):
        with scaled((1, 1, 1.15)): turned([(.105, -.02), (.11, .03), (.06, .08)], 7, M('plain', '#54422f'))
        disc_y(.062, .078); quads([[(-.09, -.018, .09), (.09, -.018, .09), (.06, -.03, .175), (-.06, -.03, .175)]], M('plain', '#2b2622'), True)


@part
def map_():                                                             # a road map on two rods: 1.3 x .95, 0 is its middle
    p = M('plain', PAPER); q = lambda l, z, c: quads([[(x, y, z) for x, y in t] for t in l], M('plain', c)); flat(-.64, .64, -.44, .44, .008, p)
    for y in (-.45, .45): pipe([(-.67, y, .012), (.67, y, .012)], .013, M('wood', OAK), 6, caps='ab')
    pipe([(-.45, .455, .006), (0, .56, .004), (.45, .455, .006)], .003, M('plain', '#3a332b'), 3); stud((0, .56, .004), (0, 0, 1), .009, M('bare', WORN), 5)
    q([((-.62, -.10), (-.30, .02), (-.18, .24), (-.34, .42), (-.62, .42)), ((.10, -.42), (.62, -.42), (.62, -.06), (.34, -.12), (.20, -.26))], .0105, '#a8a37c'); q([((-.30, -.42), (-.06, -.42), (.04, -.20), (-.10, -.08), (-.26, -.20))], .0105, '#a98e68'); q([((.20, .10), (.36, .06), (.42, .20), (.30, .28))], .0105, '#7f97a0')
    def way(pts, w, c, z):
        L = []
        for a, b in zip(pts, pts[1:]): a, b = np.array(a), np.array(b); n = np.array((a[1] - b[1], b[0] - a[0])); n = n / np.linalg.norm(n) * w / 2; e = (b - a) / np.linalg.norm(b - a) * w * .3; L.append([tuple(a - e - n), tuple(b + e - n), tuple(b + e + n), tuple(a - e + n)])
        q(L, z, c)
    way([(-.60, -.30), (-.34, -.10), (-.08, .02), (.14, .0), (.30, -.02), (.58, .30)], .016, '#a43b28', .013); way([(-.08, .02), (-.04, .22), (.10, .40)], .008, '#4b443a', .0125); way([(.14, .0), (.18, -.22), (.10, -.42)], .008, '#4b443a', .0125); way([(-.34, -.10), (-.42, .20), (-.60, .30)], .008, '#4b443a', .0125)
    for x, y in ((-.34, -.10), (-.08, .02), (.14, .0), (.58, .30), (.18, -.22)): leaf(.03, .03, (x, y, .0155), M('plain', '#2b2622'), 45)
    flat(-.60, -.34, -.415, -.33, .0115, M('plain', '#e0d8c0')); flat(-.58, -.38, -.385, -.377, .0135, M('plain', '#3a332b'))


def sheets(l):                                                          # papers pinned up: (x, y, w, h, tilt, colour, lines)
    for i, (x, y, w, h, t, c, n) in enumerate(l):
        z = .004 + (i % 3) * .003; leaf(w, h, (x, y, z), M('plain', c), t); a = math.radians(t)
        for k in range(n): v = h * (.34 - k * .68 / max(1, n - 1)); u = w * (.72 if k % 3 else .5); leaf(u, .006 if k else .014, (x - v * sin(a) - (w * .72 - u) / 2, y + v * cos(a), z + .0016), M('plain', '#4a4238'), t)
        stud((x - h * .45 * sin(a), y + h * .45 * cos(a), z), (0, 0, 1), .006, M('bare', BRASS), 5, .8)
@part
def papers(): sheets([(-.30, .02, .21, .30, 2, '#cdc6b0', 6), (-.03, .07, .21, .30, -3, '#c9b98f', 5), (.24, -.02, .22, .16, 1.5, '#c4ccc4', 3), (.25, .18, .17, .13, -4, '#d4c9a4', 2), (-.04, -.24, .28, .20, 3, '#cfc8b4', 4)])
@part
def paper(): sheets([(0, 0, .22, .31, 1.5, '#cdc6b0', 6), (.19, -.06, .12, .16, -5, '#c9b98f', 3)])


@part
def keys():                                                             # the board with the keys: .5 x .36
    soft((.50, .36, .02), (0, 0, .01), M('wood', OAK), .005, 'k'); b, t = M('bare', BRASS), ['#a43b28', '#cdbf9c', '#4f6f7c', '#b28a2e']
    for i in range(3):
        for j in range(5):
            x, y = -.18 + j * .09, .12 - i * .115
            if (i * 5 + j * 3) % 7 == 4: stud((x, y, .02), (0, 0, 1), .006, b, 4, 1.5); continue
            leaf(.016, .042, (x, y - .025, .030), b, (i + j * 2) % 3 * 3 - 3); leaf(.030, .034, (x, y - .060, .032), M('plain', t[(i + j) % 4]), (i * 2 + j) % 3 * 4 - 4)


def shelf(w, d, n, mat):                                                # 0: the wall, its upper side
    soft((w, .028, d), (0, -.014, d / 2), mat, .004, 'k')
    for i in range(n): x = lerp(-w / 2 + .12, w / 2 - .12, i / (n - 1)); m = M('steel', '#4b4d48'); case((.022, .17, .006), (x, -.113, .003), m, 'kt'); quads([[(x - .009, -.19, .006), (x + .009, -.19, .006), (x + .009, -.03, d - .03), (x - .009, -.03, d - .03)][::-1]], m, True)
@part
def binders():                                                          # files on a shelf, 1.2 wide
    shelf(1.2, .25, 2, M('wood', PINE)); c = ['#6a4a34', '#3f4f48', '#8a7a58', '#5c2f26', '#48566a', '#8d8471']; x = -.56
    for i in range(13):
        w = (.07, .055, .08, .065)[i * 7 % 4]; h = (.31, .29, .32)[i * 5 % 3]
        if i == 8: x += .09
        t = (0, 0, 0, 2, 0, 0, 0, 0, 10, 0, 0, 0, 0)[i]; m = M('plain', c[i * 5 % 6])
        with move((x + w / 2, 0, .125), (0, 0, t)): case((w, h, .22), (0, h / 2, 0), m, 'kb' + ('' if i in (0, 8) else 'l') + ('' if i in (7, 8, 12) or h > .3 else 'r')); flat(-w * .32, w * .32, h * .55, h * .82, .1125, M('plain', '#cdc6b0'))
        x += w + .006 + (.05 if i == 8 else 0)
    soft((.30, .09, .20), (.44, .045, .12), M('plain', '#87765a'), .004, 'kb')


@part
def blind():                                                            # slats half let down in a window 2 m wide: 0 is the middle of its upper edge
    m, e = M('sheet', '#b9b59f'), M('sheet', '#8f8b78'); case((1.84, .05, .05), (0, -.025, .03), e, 'k'); n = 9
    for i in range(n): y = -.075 - i * .046; d = .004 * ((i * 7) % 3 - 1); quads([[(-.91, y - .014 + d, .048), (.91, y - .014 - d, .048), (.91, y + .014 - d, .014), (-.91, y + .014 + d, .014)]], m, True)
    case((1.84, .022, .03), (0, -.075 - n * .046, .03), e, '')
    for x in (-.6, .6): case((.006, .44, .002), (x, -.27, .052), e, 'bt')
    pipe([(.84, -.05, .055), (.84, -.70, .055)], .003, M('plain', '#cdc6b0'), 3)
@part
def curtains():                                                         # two of them on a rod over a window 2 m wide, 1.25 long: 0 is the middle of the rod
    c = M('plain', '#ffffff', 'cloth'); pipe([(-1.15, 0, .07), (1.15, 0, .07)], .011, M('bare', BRASS), 6, caps='ab')
    for s in (-1, 1):
        case((.02, .03, .07), (s * 1.08, 0, .035), M('bare', BRASS), 'k'); n = 12; P, N, I = [], [], []
        for k in range(n + 1):
            u = k / n; d = (1 if k % 2 else -1); top, low = s * (1.12 - u * .52), s * (1.14 - u * .40)
            for x, y, z, a in ((top, -.005, .07 + d * .016, .8), (low, -1.27, .075 + d * .032, .8)): P.append((x, y, z)); N.append(unit(np.array((0, .05, 1.))))
        K0 = []
        for k in range(n):
            a = [P[2 * k], P[2 * k + 1], P[2 * k + 3], P[2 * k + 2]]; K0.append(a if s < 0 else a[::-1])
        quads(K0, c, True)


@part
def ledge():                                                            # the pipes behind the kitchen are boxed in: a shelf of 1 m (stretched) on top, .235 deep from the wall
    m = M('wood', '#8d8672'); quads([[(-.5, 0, .25), (.5, 0, .25), (.5, 0, 0), (-.5, 0, 0)][::1], [(-.5, -.035, .25), (.5, -.035, .25), (.5, 0, .25), (-.5, 0, .25)], [(-.5, -.035, .21), (.5, -.035, .21), (.5, -.035, .25), (-.5, -.035, .25)]], m)
@part
def tiles(): flat(-.5, .5, 0, 1, 0, M('tile', '#ffffff', 'tile'))
@part
def crockery():                                                         # stands on it: plates, mugs, jars. 1.5 wide
    w, e = M('tile', '#c9c6b8'), M('plain', '#8b9a94')
    turned([(.06, 0), (.112, .014), (.112, .075), (0, .070)], 9, M('plain', '#c9c6b8'), (-.62, 0, .12)); turned([(.05, 0), (.087, .05), (0, .045)], 9, M('plain', '#b9b6a8'), (-.38, 0, .12))
    for i, (x, z) in enumerate(((-.16, .10), (-.03, .14))): c = M('plain', ('#9c4a34', '#5d7a74')[i]); turned([(.036, 0), (.038, .09), (.030, .05), (0, .05)], 7, c, (x, 0, z)); pipe([(x + .036, .075, z), (x + .066, .048, z), (x + .036, .02, z)], .006, c, 3)
    for i, x in enumerate((.24, .40)): c = ('#7d6a3f', '#a28c5c', '#6b4630')[i]; turned([(.046, 0), (.046, .14), (.036, .15)], 6, M('plain', c), (x, 0, .11)); turned([(.041, .15), (.041, .175), (0, .18)], 6, M('bare', '#a39a84'), (x, 0, .11))
    soft((.17, .22, .11), (.66, .11, .12), M('sheet', '#8a3a2c'), .006, 'b')
@part
def hood():                                                             # tin over the stove, its pipe goes into the ceiling: 0 is the wall, its lower edge, 1.02 to the ceiling
    m, d = M('bare', '#b2b3ac'), M('plain', '#2b2926'); w, D = .42, .56; a, b = .13, .30; y = .10; T = .42
    quads([[(-w, 0, D), (w, 0, D), (w, y, D), (-w, y, D)], [(-w, y, D), (w, y, D), (a, T, b), (-a, T, b)]] + [[(s * w, 0, 0), (s * w, 0, D), (s * w, y, D), (s * w, y, 0)][::-s] for s in (-1, 1)] + [[(s * w, y, 0), (s * w, y, D), (s * a, T, b), (s * a, T, .0)][::-s] for s in (-1, 1)], m); quads([[(-w, .03, D), (w, .03, D), (w, .03, 0), (-w, .03, 0)][::-1]], d)
    turned([(.105, T - .02), (.105, 1.03)], 9, m, (0, 0, .15)); turned([(.118, .72), (.118, .76)], 9, M('bare', '#8d8f88'), (0, 0, .15))
@part
def pans():                                                             # a rail with pans: .9 wide
    i, b = M('steel', '#3b3a37'), M('bare', '#b07a4c'); pipe([(-.45, 0, .04), (.45, 0, .04)], .007, M('bare', ZN), 5, caps='ab')
    for x in (-.40, .40): case((.014, .03, .04), (x, .0, .02), M('bare', ZN), 'k')
    for x, r, l, m in ((-.24, .12, .19, i), (.13, .095, .16, b)):
        pipe([(x, .005, .045), (x, -l, .035)], .009, m, 3); y = -l - r * .95; disc((x, y, .018), r * .86, M('plain', '#1f1e1c'), 9); P, N, I = [], [], []
        for k in range(10): c, s = cos(k / 9 * TAU), sin(k / 9 * TAU); P += [(x + c * r * .86, y + s * r * .86, .018), (x + c * r, y + s * r, .062), (x + c * r * 1.005, y + s * r * 1.005, .062), (x + c * r * .88, y + s * r * .88, .010)]; N += [(-c, -s, .5), (-c, -s, .5), (c, s, .2), (c, s, .2)]
        for k in range(9): o = 4 * k; I += [o, o + 4, o + 5, o, o + 5, o + 1, o + 2, o + 6, o + 7, o + 2, o + 7, o + 3]
        K._raw(P, [unit(v3(n)) for n in N], I, m)
    pipe([(.38, .005, .045), (.38, -.24, .03)], .005, M('bare', ZN), 4); turned([(.0, -.275), (.03, -.262), (.036, -.238)], 7, M('bare', ZN), (.38, 0, .035))
@part
def menu():                                                             # what there is, in chalk: .62 x .85
    soft((.62, .85, .024), (0, 0, .012), M('wood', OAK), .005, 'k'); flat(-.27, .27, -.385, .385, .0255, M('plain', '#22241f')); c = M('plain', '#b9b7a6')
    L = [(-.02, .31, .30, .05)] + [(-.10 - (i * 3 % 4) * .012, .20 - i * .085, .28 - (i * 5 % 3) * .03, .022) for i in range(6)]
    for x, y, w, h in L: leaf(w, h * .55, (x, y, .029), c, .6)
    for i in range(6): leaf(.06, .024, (.21, .20 - i * .085, .029), M('plain', '#a8904f'), 1)
    leaf(.40, .006, (0, .262, .029), c, .8)


@part
def towels():                                                           # a tin box for paper towels, a shelf with soap under it: 0 is its middle
    m = M('steel', '#a3a79d'); soft((.28, .34, .11), (0, .02, .055), m, .012, 'k'); case((.18, .012, .002), (0, -.145, .111), M('plain', '#1d1c1a'), only='f'); leaf(.16, .09, (0, -.19, .09), M('plain', '#cdc9ba'), 2); stud((0, .13, .11), (0, 0, 1), .012, M('bare', BRASS), 6, .4)
@part
def washpipe():                                                         # over the cistern: from the ceiling down, the tap half way. 0 is the wall at the height of the floor
    z = M('bare', ZN); pipe([(0, 2.96, .05), (0, 1.0, .05), (0, .92, .11)], .013, z, 5); case((.02, .02, .05), (0, 1.62, .075), z, 'kf'); case((.065, .014, .014), (0, 1.62, .105), M('steel', '#a43b28'))
    for y in (1.3, 2.2): case((.05, .02, .05), (0, y, .025), z, 'k')
    pipe([(-.34, 2.96, .07), (-.34, 0, .07)], .052, M('steel', '#6f6c62'), 7); turned([(.052, .24), (.062, .25), (.062, .30), (.052, .31)], 7, M('steel', '#6f6c62'), (-.34, 0, .07))


@part
def highshelf():                                                        # planks on brackets, high up: cartons, tins, a case. 2.2 wide, .42 deep, 0 is the wall and its upper side
    shelf(2.2, .42, 3, M('wood', PINE)); c = ['#a2825a', '#97774f', '#ad8d63']
    for i, (x, w, h, d, t) in enumerate(((-.86, .40, .30, .34, 3), (-.43, .36, .24, .30, -4), (-.42, .30, .20, .26, 9), (.90, .34, .34, .36, 2))):
        y = .24 if i == 2 else 0
        with move((x, y, .21), (0, t, 0)): case((w, h, d), (0, h / 2, 0), M('plain', c[i % 3]), 'kb'); flat(-.025, .025, h * .35, h, d / 2 + .003, M('plain', '#c0a878')); quads([[(-.025, h + .003, d / 2), (.025, h + .003, d / 2), (.025, h + .003, -d / 2), (-.025, h + .003, -d / 2)]], M('plain', '#c0a878'))
    for i, (x, z, r, h) in enumerate(((.02, .16, .085, .20), (.21, .22, .085, .20), (.12, .30, .06, .13), (.44, .20, .10, .25))): m = M('steel', ('#4f6a66', '#8a3a2c', '#a8842c', '#6c6a60')[i]); turned([(r, 0), (r, h), (0, h - .006)], 9, m, (x, 0, z))
@part
def rack():                                                             # pipes and planks on three brackets, 2.6 long: 0 is the wall, the lower side of the brackets
    i = M('steel', '#54564f')
    for x in (-1, 0, 1): case((.04, .46, .03), (x, .23, .015), i, 'k'); [case((.04, .035, .30), (x, .03 + k * .24, .165), i, 'k') for k in (0, 1)]
    for k, (z, r, a, e) in enumerate(((.06, .028, -1.28, 1.2), (.125, .036, -1.1, 1.32), (.20, .022, -1.3, 1.0), (.255, .030, -1.0, 1.25))): pipe([(a, .05 + r, z), (e, .05 + r, z)], r, M('bare' if k % 2 else 'steel', '#8f8c82' if k % 2 else '#7a5a44'), 6, caps='ab')
    for k, (y, z, w, t) in enumerate(((.303, .16, .20, .5), (.333, .15, .18, -.7), (.363, .17, .20, .2))): case((2.5 - k * .2, .028, w), (.05 * k - .04, y, z), M('wood', (PINE, '#8b7350', '#a58a61')[k]), 'b' if k else '', rot=(0, t, 0))


@part
def buckets():                                                          # two with sand against fire, on a board: 0 is its middle
    r = M('steel', RED); soft((.66, .09, .02), (0, .22, .01), M('wood', '#5b4630'), .004, 'k')
    for x in (-.17, .17):
        pipe([(x, .22, .02), (x, .21, .15), (x, .235, .155)], .006, M('bare', ZN), 4); turned([(.085, -.20), (.125, .02), (.112, -.02)], 8, r, (x, 0, .145)); turned([(.112, -.02), (0, .0)], 8, M('concrete', '#a08a63'), (x, 0, .145)); pipe([(x - .122, .01, .145), (x - .06, .17, .147), (x, .212, .148), (x + .06, .17, .147), (x + .122, .01, .145)], .005, M('bare', ZN), 3)
@part
def switchgear():                                                       # the current comes in here: .9 x .8, 11 cm deep. 0 is its middle
    m, d, z = M('steel', '#6f776c'), M('plain', '#1c1b19'), M('bare', ZN); soft((.90, .80, .10), (0, 0, .05), m, .010, 'k'); case((.006, .78, .002), (.02, 0, .1005), d, only='f')
    for i, x in enumerate((-.31, -.12)):
        disc((x, .22, .122), .075, M('plain', '#d0c9b4'), 9, .022, M('steel', '#2c2b28')); leaf(.006, .062, (x + (.012, -.016)[i], .225, .125), d, (-35, 28)[i])
        for a in (-50, 0, 50): leaf(.004, .014, (x - .058 * sin(math.radians(a)), .22 + .058 * cos(math.radians(a)), .1245), d, a)
    for i, x in enumerate((-.34, -.215, -.09)):
        case((.085, .20, .035), (x, -.10, .117), M('plastic', '#2b2826'), 'k'); u = (.05, .05, -.05)[i]; case((.012, .016, .05), (x, -.10 + u * .6, .155), z, 'kfb'); case((.045, .028, .022), (x, -.10 + u, .172), M('plastic', '#8d2a1e'), 'k'); leaf(.06, .022, (x, .04, .1022), M('plain', '#cdc6b0'), 0)
    flat(.10, .38, -.30, .26, .104, M('steel', '#7b8377')); quads([[(x, y, .1065) for x, y in ((.16, .03), (.32, .03), (.24, .17))]], M('steel', '#1d1b19')); quads([[(x, y, .109) for x, y in ((.178, .041), (.302, .041), (.24, .150))]], M('steel', '#b98d2c')); stud((.36, -.06, .104), (0, 0, 1), .016, z, 6, 1); leaf(.20, .07, (.24, -.12, .1065), M('plain', '#cdc6b0'), 1)
    for x, r in ((-.32, .020), (-.20, .020), (-.08, .014), (.26, .026)): pipe([(x, .39, .05), (x, 1.9, .05)], r, z, 5)
    for y in (.85, 1.45): case((.72, .02, .03), (-.03, y, .015), z, 'k')
    pipe([(.1, -.39, .05), (.1, -1.9, .05)], .026, z, 5)
@part
def tools():                                                            # a board where everything has its place: .95 x .62
    soft((.95, .62, .016), (0, 0, .008), M('wood', '#8a7350'), .004, 'k'); i, w, g_ = M('bare', '#9a9a92'), M('wood', '#8f6a3e'), M('plain', '#4a3d2b'); z = .026
    case((.022, .26, .018), (-.36, -.03, z), w, 'kb'); case((.12, .034, .030), (-.36, .11, z + .004), i, 'k')                            # a hammer
    quads([[(-.25, .16, z), (-.10, -.16, z), (-.075, -.15, z), (-.13, .17, z)]], i); case((.10, .09, .018), (-.185, .19, z), w, 'k')        # a saw
    for k, (x, l) in enumerate(((.02, .30), (.09, .25), (.15, .20), (.205, .16))): case((.016, l, .008), (x, .17 - l / 2, z), i, 'kbt'); leaf(.036, .036, (x, .17, z + .006), i, 30); leaf(.030, .030, (x, .17 - l, z + .006), i, 20); leaf(.016, .016, (x, .17, z + .0085), g_, 30)
    for k, x in enumerate((.29, .34, .39)): pipe([(x, .17, z), (x, .08, z)], .013, M('plastic', ('#a43b28', '#b28a2e', '#a43b28')[k]), 4, caps='a'); case((.007, .12 - k * .02, .007), (x, .02 + k * .01, z), i, 'kt')
    leaf(.022, .22, (.32, -.20, .0175), g_, 90); leaf(.12, .035, (.215, -.20, .0178), g_, 90)                                              # only its outline is left of this one


def frame_(w, h, m, t=.03): [case(s, p, m, 'k') for s, p in (((w, t, .02), (0, h / 2 - t / 2, .01)), ((w, t, .02), (0, -h / 2 + t / 2, .01)), ((t, h - 2 * t, .02), (-w / 2 + t / 2, 0, .01)), ((t, h - 2 * t, .02), (w / 2 - t / 2, 0, .01)))]
@part
def poster():                                                           # a printed landscape: the road into the sun. .62 x .84
    q = lambda l, z, c: quads([[(x, y, z) for x, y in t] for t in l], M('plain', c)); q([((-.31, -.42), (.31, -.42), (.31, .42), (-.31, .42))], .004, '#cbbf9f'); q([((-.28, -.24), (.28, -.24), (.28, .39), (-.28, .39))], .0065, '#c08a4a'); a = [(.06 + .12 * cos(k / 12 * TAU), .09 + .12 * sin(k / 12 * TAU)) for k in range(12)]; q([a], .009, '#dcc07a')
    q([((-.28, -.02), (-.14, .09), (-.02, .0), (.10, .06), (.28, -.03), (.28, -.12), (-.28, -.12))], .0115, '#7a4a3c'); q([((-.28, -.24), (.28, -.24), (.28, -.03), (.02, -.05), (-.28, -.07))], .014, '#a8653a'); q([((-.10, -.24), (.14, -.24), (.045, -.05), (.03, -.05))], .0165, '#3b3632'); q([((.012, -.24), (.028, -.24), (.040, -.13), (.033, -.13)), ((.034, -.11), (.040, -.11), (.040, -.06), (.038, -.06))], .019, '#cbbf9f')
    leaf(.40, .045, (0, -.305, .0065), M('plain', '#5b2f24'), 0); leaf(.24, .018, (0, -.36, .0065), M('plain', '#5b4a38'), 0)
@part
def poster2():                                                          # a lake in the evening, in a frame. .74 x .54
    frame_(.74, .54, M('wood', OAK)); q = lambda l, z, c: quads([[(x, y, z) for x, y in t] for t in l], M('plain', c)); q([((-.34, -.24), (.34, -.24), (.34, .24), (-.34, .24))], .004, '#c2b48c'); q([[(.10 + .055 * cos(k / 9 * TAU), .125 + .055 * sin(k / 9 * TAU)) for k in range(9)]], .0065, '#e0c98a')
    q([((-.34, .0), (-.34, .07), (-.19, .17), (-.07, .07), (.02, .11), (.20, .03), (.34, .09), (.34, .0))], .009, '#7f8f90'); q([((-.34, .0), (-.34, .05), (-.16, .0)), ((.10, .0), (.34, .045), (.34, .0))], .0115, '#4f5f4c'); q([((-.34, -.24), (.34, -.24), (.34, .0), (-.34, .0))], .0115, '#6f8a8c')
    q([((.05, -.03), (.15, -.03), (.13, -.012), (.07, -.012)), ((.08, -.10), (.13, -.10), (.125, -.085), (.085, -.085))], .014, '#d8c690'); q([((-.34, -.24), (.16, -.24), (-.08, -.17), (-.34, -.13))], .014, '#5b5a38'); q([((-.12, -.055), (-.04, -.055), (-.055, -.072), (-.105, -.072))], .014, '#4a3324'); q([((-.088, -.05), (-.045, -.05), (-.088, .035))], .014, '#d9d2bd')
@part
def tinplate():                                                         # an enamelled plate with a drop on it: .46 across
    disc((0, 0, .010), .23, M('steel', '#ffffff', 'rim'), 14, .010); disc((0, 0, .0135), .20, M('steel', '#cfc4a4'), 14); q = [(.0, .15), (.045, .05), (.075, -.03), (.06, -.09), (.0, -.12), (-.06, -.09), (-.075, -.03), (-.045, .05)][::-1]; quads([[(x, y, .017) for x, y in q]], M('steel', '#ffffff', 'rim')); quads([[(-.045, -.03, .020), (-.030, -.07, .020), (-.020, -.065, .020), (-.030, .0, .020)]], M('steel', '#cfc4a4'))
@part
def prices():                                                           # a tin plate with lines on it: .5 x .7
    soft((.50, .70, .012), (0, 0, .006), M('steel', '#c9bd9a'), .003, 'k'); leaf(.42, .09, (0, .27, .0145), M('steel', '#ffffff', 'rim'), 0); c = M('steel', '#3a332b'); leaf(.26, .028, (0, .27, .017), M('steel', '#d9d0b6'), 0)
    for i in range(6): y = .16 - i * .075; leaf(.20 - (i * 3 % 4) * .02, .016, (-.10 - (i * 3 % 4) * .01, y, .0145), c, 0); leaf(.07, .024, (.16, y, .0145), M('steel', '#8f3026'), 0)


# ------------------------------------------------------------------ the hall behind: 16.8 x 5.4, 7.4 high
@part
def pilaster():                                                         # steel against the wall, 1 m (stretched)
    m = M('steel', '#ffffff', 'steel'); q = lambda x0, z0, x1, z1: [(x0, 0, z0), (x1, 0, z1), (x1, 1, z1), (x0, 1, z0)]; quads([q(-.09, .088, .09, .088), q(-.09, .0, -.09, .012), q(.09, .012, .09, 0), q(-.09, .012, -.008, .012), q(.008, .012, .09, .012), q(-.008, .012, -.008, .076), q(.008, .076, .008, .012), q(-.09, .076, -.09, .088), q(.09, .088, .09, .076)], m)
@part
def foot(): case((.30, .016, .11), (0, .008, .055), M('steel', '#e0e0e0', 'steel'), 'kb')
@part
def rail():                                                             # the track of the crane: 1 m (stretched), 0 is the wall, its upper side
    m = M('steel', '#ffffff', 'steel'); S = [(.06, 0), (.06, -.016), (.114, -.022), (.114, -.184), (.06, -.190), (.06, -.206), (.20, -.206), (.20, -.190), (.126, -.184), (.126, -.022), (.20, -.016), (.20, 0)]; quads([[(-.5, b, a), (-.5, d, c), (.5, d, c), (.5, b, a)][::-1] for (a, b), (c, d) in zip(S[5:] + S[:0], S[6:] + S[:0])] + [[(-.5, 0, .20), (.5, 0, .20), (.5, 0, .06), (-.5, 0, .06)]], m)
@part
def bracket(): m = M('steel', '#e6e6e6', 'steel'); case((.14, .30, .012), (0, -.36, .094), m, 'k'); quads([[(x, -.206, .10), (x, -.50, .10), (x, -.206, .21)][::s] for x, s in ((-.006, 1), (.006, -1))], m); quads([[(-.05, -.212, .24), (.05, -.212, .24), (.05, -.212, 0), (-.05, -.212, 0)][::-1]], m)
@part
def crane():                                                            # a bridge over the whole width with a chain hoist: 0 is the floor under its middle, along z
    y, k, d = M('steel', '#ffffff', 'yellow'), M('steel', '#26221e'), M('steel', '#4a4842'); h = 4.52; L = 2.62
    case((.14, .016, 2 * L), (0, h + .28, 0), y, ''); case((.14, .016, 2 * L), (0, h + .02, 0), y, ''); case((.012, .25, 2 * L), (0, h + .15, 0), y, 'bt')
    for s in (-1, 1): case((1.0, .17, .11), (0, h + .09, s * 2.55), y, ''); [disc_x(x, h + .01, s * 2.55, .07, k) for x in (-.33, .33)]
    with move((0, h - .02, .75)):
        for s in (-1, 1): case((.014, .24, .22), (s * .09, -.03, 0), d, '')
        pipe([(0, -.28, -.20), (0, -.28, .22)], .13, y, 8, caps='ab'); pipe([(0, -.28, .22), (0, -.28, .30)], .09, d, 8, caps='b'); case((.13, .20, .14), (0, -.28, -.27), d, 'f')
        for x in (-.035, .035): case((.010, 1.05, .010), (x, -.90, 0), M('bare', '#77756e'), 'bt')
        case((.12, .16, .07), (0, -1.48, 0), y); pipe([(0, -1.56, 0), (0, -1.62, 0), (.055, -1.68, 0), (.045, -1.75, 0), (-.02, -1.765, 0), (-.05, -1.72, 0)], .015, d, 4)
        pipe([(0, -.25, -.30), (-.10, -1.0, -.42), (-.10, -2.0, -.42)], .008, k, 3); case((.06, .17, .045), (-.10, -2.08, -.42), M('plastic', '#a8842c')); [stud((-.10, -2.08 + v, -.3975), (0, 0, 1), .013, M('plastic', c), 6, .7) for v, c in ((.04, '#3f5f4c'), (-.03, '#8d2a1e'))]
def disc_x(x, y, z, r, m):
    with move((x, y, z), (0, 90, 0)): pipe([(0, 0, -.05), (0, 0, .05)], r, m, 7, caps='ab')


DIG = {'a': (-.10, .10, .68, .80), 'g': (-.10, .10, .34, .46), 'd': (-.10, .10, 0, .12), 'f': (-.24, -.12, .415, .80), 'b': (.12, .24, .415, .80), 'e': (-.24, -.12, 0, .385), 'c': (.12, .24, 0, .385)}
for n_, s_ in (('1', 'bc'), ('2', 'abged'), ('3', 'abgcd'), ('4', 'fgbc')):
    def digit(s_=s_): [flat(*DIG[k], 0, M('plaster', '#ffffff', 'paint')) for k in s_]      # painted through a stencil, .8 high, 0 is the middle of its foot
    digit.__name__ = 'no' + n_; part(digit)


@part
def pallet():                                                           # 1.2 x 1, stands on its long edge against a wall: 0 is the floor and the wall
    a, b = M('wood', '#8d7757'), M('wood', '#77634a')
    with move((0, .005, .030), (-3.5, 0, 0)):
        for i in range(5): case((1.2, .135, .020), (0, .07 + i * .215, .128), a if i % 2 else b, 'k', rot=(0, 0, (0, .4, -.5, .3, 0)[i]))
        for x in (-.555, 0, .555): case((.09, 1.0, .095), (x, .5, .0705), b, 'f' if x else 'fk')
@part
def pigeon():                                                           # pigeonholes for papers: 1.1 x .7, 12 cm deep, 0 is its middle
    m, b = M('wood', PINE), M('wood', '#6b5539'); flat(-.54, .54, -.34, .34, .012, b); W, H, D = 1.1, .70, .12
    for y in (-.34, .34): case((W, .02, D), (0, y, D / 2), m, 'k')
    for x in (-.54, .54): case((.02, H - .04, D), (x, 0, D / 2), m, 'ktb')
    for y in (-.113, .113): case((1.06, .012, D - .01), (0, y, D / 2), m, 'klr')
    for x in (-.27, 0, .27): case((.012, .66, D - .012), (x, 0, D / 2), m, 'ktb')
    for i, (c, r, h, t) in enumerate(((0, 0, .12, 4), (1, 0, .15, -5), (3, 1, .15, -3), (0, 1, .16, 0), (2, 1, .13, 6), (1, 2, .09, 3))):
        with move((-.405 + c * .27, -.333 + r * .227, .07), (0, 0, t)): case((.19, h, .03), (0, h / 2 + .006, 0), M('plain', ('#cdc6b0', '#c9b98f', '#c4ccc4', '#b98d72')[i % 4]), 'kb')
@part
def clock(): disc((0, 0, .05), .20, M('steel', '#3a3c38'), 14, .05); disc((0, 0, .054), .175, M('plain', '#cdc6b0'), 14); [leaf(.010, .03, (-.145 * sin(a), .145 * cos(a), .057), M('plain', '#2b2622'), math.degrees(a)) for a in (i / 12 * TAU for i in range(12))]; leaf(.014, .11, (-.035, .035, .059), M('plain', '#2b2622'), 45); leaf(.009, .15, (.055, .032, .061), M('plain', '#2b2622'), -60)


# ------------------------------------------------------------------ the yard
@part
def chocks():                                                           # two wedges for wheels, tied together: 0 is the ground between them
    m, e = M('wood', '#9a7d3c'), M('wood', '#6b5539')
    for s, a in ((-1, 12), (1, -28)):
        with move((s * .24, 0, .02 * s), (0, a, 0)): W = .075; q = [(-.14, 0), (.14, 0), (.14, .125), (.10, .125)]; quads([[(x, y, z) for x, y in q][::t] for z, t in ((W, 1), (-W, -1))], e); quads([[(-.14, 0, W), (.10, .125, W), (.10, .125, -W), (-.14, 0, -W)], [(.10, .125, W), (.14, .125, W), (.14, .125, -W), (.10, .125, -W)], [(.14, 0, W), (.14, 0, -W), (.14, .125, -W), (.14, .125, W)]], m)
    pipe([(-.13, .06, .03), (-.02, .012, .10), (.08, .012, .04), (.14, .07, .05)], .008, M('plain', '#8a744f'), 4)


K.clash = lambda id: None                                                # that test is for cars
run('depotprops')
