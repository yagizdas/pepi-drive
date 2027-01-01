"""What hangs, stands and lies on a cargo depot: on its roofs, on its walls, in the yard, the boiler (src/art/depot/decor.js puts it up)"""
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
    """flat faces of 3 or 4 points, against the clock seen from outside. both: seen from both sides"""
    P, N, I = [], [], []
    for f in l + ([f[::-1] for f in l] if both else []):
        f = [v3(p) for p in f]; n = unit(np.cross(f[1] - f[0], f[2] - f[0])); o = len(P); P += f; N += [n] * len(f); I += [o, o + 1, o + 2] + ([o, o + 2, o + 3] if len(f) > 3 else [])
    K._raw(P, N, I, mat)


def case(size, at_, mat, skip=''):
    """a sharp box without the faces named in skip: l(eft, -x) r(ight) b(ottom) t(op) k (the back, -z) f(ront)"""
    x, y, z = (s / 2 for s in size); a, b, c = at_; p = lambda i, j, k: (a + i * x, b + j * y, c + k * z); F6 = {'l': ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), 'r': ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), 'b': ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), 't': ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), 'k': ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), 'f': ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))}
    quads([[p(*q) for q in f] for n, f in F6.items() if n not in skip], mat)


def drum(pts, seg, mat, at_=(0, 0, 0)):
    """turned about y: [(radius, height), ...] with the outside to the right of the way one goes (upwards = seen from outside). Round across, bends of more than 35 degrees along it stay sharp. Open at its ends"""
    P, N, I = [], [], []; D = [unit(np.array([b[1] - a[1], a[0] - b[0]], float)) for a, b in zip(pts, pts[1:])]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        na = unit(D[i] + D[i - 1]) if i and D[i].dot(D[i - 1]) > .82 else D[i]; nb = unit(D[i] + D[i + 1]) if i < len(D) - 1 and D[i].dot(D[i + 1]) > .82 else D[i]; o = len(P)
        for k in range(seg + 1):
            c, s = cos(k / seg * TAU), sin(k / seg * TAU)
            for (r, y), n in ((a, na), (b, nb)): P.append((at_[0] + r * c, at_[1] + y, at_[2] - r * s)); N.append((n[0] * c, n[1], -n[0] * s))
        for k in range(seg):
            j = o + k * 2
            if a[0] > 1e-6: I += [j, j + 2, j + 3 if b[0] > 1e-6 else j + 1]
            if b[0] > 1e-6: I += [j, j + 3, j + 1]
    K._raw(P, N, I, mat)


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


def ladder(h, w, mat, rung=.3, seg=4):
    """stands at the middle of its foot, rungs along x"""
    for s in (-1, 1): case((.014, h, .05), (s * w / 2, h / 2, 0), mat, 'b')
    for i in range(int((h - .1) / rung)): pipe([(-w / 2, .22 + i * rung, 0), (w / 2, .22 + i * rung, 0)], .013, mat, seg)


STEEL = lambda c='#ffffff': M('steel', c, 'steel'); RUST = lambda c='#ffffff': M('steel', c, 'rust'); TIN = lambda c='#ffffff': M('sheet', c, 'tin'); YEL = lambda c='#ffffff': M('steel', c, 'yellow')
ZINC = lambda c='#b4b5ae': M('bare', c); CAST = lambda c='#3a3632': M('steel', c); DARK_ = lambda c='#2c2a27': M('plain', c)


# ------------------------------------------------------------------ on the roofs: 0 is the roof
@part
def tank():
    for x in (-.62, .62):
        for z in (-.62, .62): case((.09, 1.02, .09), (x, .53, z), STEEL(), 'bt'); case((.24, .03, .24), (x, .015, z), STEEL('#c0c0c0'), 'b')
    for a in range(4):
        with move((0, 0, 0), (0, a * 90, 0)): pipe([(-.62, .12, .65), (.62, .95, .65)], .014, STEEL(), 3); pipe([(-.62, .95, .66), (.62, .12, .66)], .014, STEEL(), 3); case((1.5, .1, .09), (0, 1.0, .64), STEEL('#d8d8d8'), 'lr')
    drum([(0, 1.05), (1.03, 1.05), (1.03, 1.11), (.9, 1.11)], 16, M('wood', '#6d5a45')); drum([(.95, 1.11), (.95, 2.82)], 16, TIN()); drum([(.95, 2.8), (1.02, 2.8), (1.02, 2.84), (.16, 3.12), (0, 3.13)], 16, RUST('#e0e0e0'))
    for y in (1.45, 2.4): drum([(.966, y), (.966, y + .06)], 16, RUST())
    with move((.5, 2.99, .1), (0, 0, -18)): drum([(.2, 0), (.2, .07), (0, .09)], 10, TIN('#c8c8c8')); case((.16, .02, .03), (.05, .1, 0), CAST(), 'b')
    with move((0, 0, 1.09)): ladder(3.05, .36, STEEL('#c8c8c8')); case((.03, .03, .2), (-.18, 2.7, -.1), STEEL(), 'kf'); case((.03, .03, .2), (.18, 2.7, -.1), STEEL(), 'kf')
    pipe([(-.35, 1.06, .2), (-.35, .5, .2), (-1.25, .5, .2), (-1.25, 0, .2)], .045, RUST(), 6, .1); drum([(.075, 0), (.075, .14)], 6, CAST(), (-.35, .72, .2)); pipe([(-.35, .79, .2), (-.35, .79, .36)], .012, CAST(), 4); case((.16, .03, .02), (-.35, .79, .37), M('steel', '#8a2f26'))
    with move((0, 0, 0), (0, 52, 0)): case((.13, 1.36, .03), (0, 1.97, .955), M('sheet', '#d8d2bd'), 'k'); case((.18, .035, .03), (0, 1.72, .975), M('steel', '#8a2f26'), 'k')


@part
def silo():
    drum([(1.38, 0), (1.38, .1), (1.27, .2)], 16, M('concrete', '#98917f')); drum([(1.25, .16), (1.25, 3.42)], 16, TIN())
    for i in range(3): y = .9 + i * .9; drum([(1.25, y - .05), (1.285, y), (1.25, y + .05)], 16, TIN('#c4c4c4'))
    drum([(1.24, 3.43), (1.36, 3.36), (.2, 4.1)], 16, RUST('#e4e4e4')); drum([(.22, 4.06), (.22, 4.2), (0, 4.22)], 10, TIN('#b0b0b0'))
    for a in range(9):
        with move((0, 0, 0), (0, a * 40 + 10, 0)): quads([[(1.35, 3.372, .02), (.2, 4.115, .02), (.24, 4.13, 0), (1.36, 3.40, 0)][::-1], [(1.36, 3.40, 0), (.24, 4.13, 0), (.2, 4.115, -.02), (1.35, 3.372, -.02)][::-1]], RUST())
    with move((0, 0, 1.43)):
        ladder(3.75, .4, STEEL('#d0d0d0'))
        for y in (.7, 2.2, 3.3): [case((.03, .03, .2), (s * .2, y, -.08), STEEL(), 'kf') for s in (-1, 1)]
    pipe([(0, 4.1, 0), (0, 4.62, 0), (-1.5, 4.5, 0), (-1.5, 0, 0)], .085, ZINC(), 6, .22); [drum([(.11, y), (.11, y + .07)], 6, ZINC('#8c8d86'), (-1.5, 0, 0)) for y in (.45, 2.3)]; case((.2, .04, .05), (-1.34, 2.33, 0), ZINC('#8c8d86'), 'lr')
    with move((0, 0, 0), (0, 40, 0)): case((.6, .66, .09), (0, .62, 1.24), TIN('#a8a8a8'), 'kb'); pipe([(-.12, .62, 1.3), (-.12, .62, 1.34), (.12, .62, 1.34), (.12, .62, 1.3)], .012, CAST(), 4)


@part
def stack():
    case((1.02, .1, 1.02), (0, .05, 0), ZINC('#8f9089'), 'b'); case((.86, 2.34, .86), (0, 1.17, 0), M('brick', '#8d6450'), 'bt'); case((.95, .13, .95), (0, 2.12, 0), M('brick', '#8d6450')); case((1.04, .1, 1.04), (0, 2.32, 0), M('brick', '#7d5a4a'))
    t, u = .54, .36; quads([[(s * t, 2.37, t), (t * s, 2.37, -t), (s * t, 2.44, -t), (s * t, 2.44, t)][::s or 1] for s in (1, -1)] + [[(-t, 2.37, t), (t, 2.37, t), (t, 2.44, t), (-t, 2.44, t)], [(t, 2.37, -t), (-t, 2.37, -t), (-t, 2.44, -t), (t, 2.44, -t)]] + [[(a * t + b * t, 2.44, b * t - a * t), (b * t - a * t, 2.44, -a * t - b * t), (b * u - a * u, 2.54, -a * u - b * u), (a * u + b * u, 2.54, b * u - a * u)] for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))] + [[(-u, 2.54, u), (u, 2.54, u), (u, 2.54, -u), (-u, 2.54, -u)]], M('concrete', '#a29b8e'))
    drum([(.2, 2.5), (.175, 3.02), (.215, 3.05), (.215, 3.12), (.15, 3.12), (.15, 2.9)], 12, M('plain', '#7a4636')); drum([(0, 3.27), (.29, 3.25), (.29, 3.27), (.06, 3.4), (0, 3.4)], 12, RUST('#b8b8b8')); [pipe([(cos(a) * .17, 3.05, sin(a) * .17), (cos(a) * .22, 3.27, sin(a) * .22)], .012, CAST(), 3) for a in (.3, 2.4, 4.5)]
    case((.34, .4, .04), (0, .42, .445), CAST(), 'k'); case((.03, .08, .03), (.1, .42, .47), ZINC(), 'k')
    with move((.48, .1, 0), (0, 90, 0)): ladder(2.1, .36, RUST())


@part
def mast():
    L = lambda a, y: (cos(a) * lerp(.2, .06, y / 4.4), y, sin(a) * lerp(.2, .06, y / 4.4)); A = (.2, .2 + TAU / 3, .2 + TAU * 2 / 3); case((.56, .05, .56), (0, .025, 0), M('concrete', '#98917f'), 'b'); y = [0, .5, .98, 1.44, 1.88, 2.3, 2.7, 3.08, 3.44, 3.78, 4.1, 4.4]
    for i, a in enumerate(A):
        pipe([L(a, .03), L(a, 4.4)], .015, M('steel', '#a34a33'), 4)
        for k in range(len(y) - 1): pipe([L(a, y[k]), L(A[(i + 1) % 3], y[k + 1])] if (k + i) % 2 else [L(A[(i + 1) % 3], y[k]), L(a, y[k + 1])], .009, M('steel', '#b9b3a4'), 3)
    pipe([(0, 4.1, 0), (0, 5.2, 0)], .024, ZINC(), 6, caps='b'); drum([(.075, 4.34), (.075, 4.42), (0, 4.43)], 6, CAST())
    for a in (.2, .2 + TAU / 3, .2 + TAU * 2 / 3): e = (cos(a) * 2.3, .06, sin(a) * 2.2); pipe([L(a, 3.78), e], .008, CAST('#4a4844'), 3); case((.16, .08, .16), (e[0], .04, e[2]), CAST(), 'b')
    pipe([(-.62, 4.72, .03), (.72, 4.72, .03)], .014, ZINC(), 4); [pipe([(-.55 + i * .24, 4.74, .03 - l), (-.55 + i * .24, 4.74, .03 + l)], .009, ZINC(), 3) for i, l in enumerate((.48, .44, .36, .33, .3, .28))]
    pipe([(0, 4.98, -.34), (0, 4.98, .34)], .012, ZINC(), 4); [pipe([(0, 4.98, s * .34), (0, 5.5, s * .34)], .009, ZINC(), 3) for s in (-1, 1)]; case((.24, .32, .16), (.02, .62, .16), M('sheet', '#8d8f86'), ''); pipe([(.02, .46, .16), (.02, .03, .2), (.7, .03, .5)], .012, CAST(), 4)


@part
def ducts():
    T = lambda: TIN(); G = lambda: TIN('#b4b4b4'); case((3.5, .52, .58), (.05, .66, 0), T(), 'lr')
    for i in range(6): case((.045, .6, .66), (-1.5 + i * .62, .66, 0), G())
    case((.72, 1.14, .74), (-2.02, .57, 0), T(), 'b'); case((.8, .05, .82), (-2.02, 1.165, 0), G()); case((.66, .8, .7), (2.02, .4, 0), T(), 'b')
    drum([(.2, .78), (.2, 1.3)], 12, T(), (2.02, 0, 0)); drum([(.2, 1.3), (.34, 1.22), (.34, 1.3), (.12, 1.46), (0, 1.47)], 12, G(), (2.02, 0, 0))
    case((.56, .66, .03), (-2.02, .6, .375), G(), 'k'); [quads([[(-2.26, .36 + i * .12, .40), (-1.78, .36 + i * .12, .40), (-1.78, .45 + i * .12, .37), (-2.26, .45 + i * .12, .37)], ], ZINC('#77786f')) for i in range(5)]
    for x in (-.9, .9): case((.07, .42, .07), (x, .21, .24), STEEL(), 'bt'); case((.07, .42, .07), (x, .21, -.24), STEEL(), 'bt'); case((.06, .07, .72), (x, .38, 0), STEEL())
    case((.3, .24, .2), (.55, 1.04, 0), CAST('#55564f'), 'b'); pipe([(.55, 1.1, -.1), (.55, 1.1, -.5), (.55, 0, -.5)], .02, ZINC(), 6, .08)


@part
def skids():                                                            # the two units of station.js stand on them, at x -1.1 and 1
    for x in (-1.1, 1):
        for z in (-.14, .14): case((1.84, .06, .05), (x, .445, z), STEEL())
        for s in (-.72, .72): case((.16, .03, .5), (x + s, .015, 0), DARK_(), 'b'); [case((.05, .4, .05), (x + s, .22, z), STEEL(), 'bt') for z in (-.14, .14)]
    pipe([(-.25, .62, .1), (-.05, .62, .1), (-.05, .06, .1), (-.05, .06, -1.2)], .03, M('plain', '#5a5852'), 6, .08); pipe([(-.25, .55, .05), (.03, .55, .05), (.03, .04, .05), (.03, .04, -1.2)], .018, M('bare', '#a06a48'), 6, .08); case((.3, .16, .24), (0, .08, -1.25), ZINC('#8c8d86'), 'b')


@part
def vent():
    case((.44, .08, .44), (0, .04, 0), ZINC('#8f9089'), 'b'); drum([(.13, .06), (.13, .46)], 10, TIN()); drum([(.13, .44), (.27, .36), (.27, .42), (.12, .56), (0, .58)], 10, TIN('#c8c8c8'))


@part
def flue():
    case((.44, .06, .44), (0, .03, 0), ZINC('#8f9089'), 'b'); drum([(.1, .04), (.1, 1.25)], 10, ZINC('#9a958a')); drum([(.1, 1.14), (.14, 1.16), (.14, 1.28), (.1, 1.28)], 10, RUST()); drum([(0, 1.42), (.2, 1.4), (.2, 1.42), (0, 1.54)], 10, RUST('#a8a8a8')); [pipe([(cos(a) * .12, 1.25, sin(a) * .12), (cos(a) * .14, 1.42, sin(a) * .14)], .01, CAST(), 3) for a in (.3, 2.4, 4.5)]


@part
def hatch():
    case((1.0, .24, .9), (0, .12, 0), M('concrete', '#8f887b'), 'b'); box((1.1, .07, 1.0), (0, .275, 0), TIN('#b8b8b8'), r=.012); pipe([(-.12, .3, .36), (-.12, .36, .36), (.12, .36, .36), (.12, .3, .36)], .012, CAST(), 4); [case((.1, .05, .06), (s * .34, .28, -.52), CAST(), 'f') for s in (-1, 1)]


# ------------------------------------------------------------------ the name over the hall: looks to +z, 0 is the middle of the lower edge of the board
@part
def sign():
    case((7.8, 1.98, .05), (0, 1, .035), M('sheet', '#2f2c29'), 'btk'); case((7.8, 1.98, .05), (0, 1, .035), ZINC('#77776f'), 'btflr'); W = M('sheet', '#d6d6d6', 'trim')
    for y in (.035, 1.975): case((7.94, .09, .2), (0, y, .0), W)
    for s in (-1, 1): case((.09, 1.85, .2), (s * 3.925, 1.005, 0), W, 'bt')
    for y in (.5, 1.5): case((7.7, .07, .05), (0, y, -.015), STEEL('#c0c0c0'), 'lrf')
    for x in (-3.3, -1.1, 1.1, 3.3):
        case((.09, 2.16, .08), (x, .8, -.08), STEEL(), 'bt'); case((.24, .025, .24), (x, -.268, -.08), STEEL('#b0b0b0'), 'b'); pipe([(x, 1.78, -.11), (x, -.27, -1.38)], .035, STEEL(), 4); case((.22, .025, .26), (x, -.268, -1.4), STEEL('#b0b0b0'), 'b'); pipe([(x, .72, -.1), (x, .48, -.9)], .022, STEEL('#c0c0c0'), 4)
    for s in (-1, 1): pipe([(s * 3.3, 1.75, -.13), (s * 1.1, -.2, -.13)], .012, CAST(), 3); pipe([(s * 3.3, -.2, -.14), (s * 1.1, 1.75, -.14)], .012, CAST(), 3)
    for x in (-2.5, 0, 2.5):
        pipe([(x, 1.98, -.04), (x, 2.3, -.04), (x, 2.36, .5), (x, 2.28, .56)], .018, STEEL(), 4)
        with move((x, 2.24, .57), (18, 0, 0)): drum([(.045, .1), (0, .1)], 8, TIN('#8f8f8f')); drum([(.15, -.07), (.045, .1)], 8, TIN('#8f8f8f')); drum([(.045, .095), (.145, -.07)], 8, M('plain', '#d8d2bd'))


# ------------------------------------------------------------------ on the walls: 0 is the floor or the ground, the wall is z = 0
def fallpipe(top, low=.14, rad=.045, mat=None, hopper=True, shoe=True, out=.15):
    """rain pipe: close to the wall where one walks, further out over the band and the sheets"""
    m = mat or M('sheet', '#ffffff', 'pipe'); pipe(([(0, low, .2), (0, low + .12, .068)] if shoe else [(0, low, .068)]) + [(0, 2.62, .068), (0, 2.9, out), (0, top, out)], rad, m, 6)
    for y, z in ((.62, .068), (1.95, .068), (3.9, out)):
        if y < top: drum([(rad + .012, y), (rad + .012, y + .06)], 6, m, (0, 0, z)); case((.13, .03, z), (0, y + .03, z / 2), m, 'kf')
    if hopper: case((.24, .2, .2), (0, top + .06, out - .02), m, 'k'); case((.18, .07, .13), (0, top - .07, out - .01), m, 'kt')


@part
def rain(): fallpipe(5.3)                                                # a wing, from under the small roof
@part
def rainhall(): fallpipe(6.95, rad=.055)
@part
def rainfront():                                                        # of the hall, in front: up on the buttress at the end of the row of windows (0), lower down beside it
    m = M('sheet', '#ffffff', 'pipe'); x, w, o = -.3, .068, .18; pipe([(x, .14, .2), (x, .26, w), (x, 4.1, w), (0, 4.42, o), (0, 6.95, o)], .055, m, 6)
    for a, y, z in ((x, .62, w), (x, 1.95, w), (x, 3.9, w), (0, 5.75, o)): drum([(.067, y), (.067, y + .06)], 6, m, (a, 0, z)); case((.13, .03, z), (a, y + .03, z / 2), m, 'kf')
    case((.24, .2, .2), (0, 7.01, o - .02), m, 'k'); case((.18, .07, .13), (0, 6.88, o - .01), m, 'kt')
@part
def soil(): fallpipe(5.28, .0, .052, hopper=False, shoe=False)


@part
def gutter():                                                           # one metre, stretched
    r = .075; A = [(.11 + r * cos(a), r * sin(a)) for a in span(0, -PI, 4)]; m = M('sheet', '#ffffff', 'pipe')
    quads([[(-.5, y0, z0), (.5, y0, z0), (.5, y1, z1), (-.5, y1, z1)] for (z1, y1), (z0, y0) in zip(A, A[1:])], m, True); quads([[(s * .5, y, z) for z, y in A[:3]] for s in (1, -1)] + [[(s * .5, A[0][1], A[0][0]), (s * .5, A[2][1], A[2][0]), (s * .5, A[4][1], A[4][0])] for s in (1, -1)], m, True)


@part
def climb():                                                            # up to the roof, out of reach of children. 0 is the ground
    with move((0, 2.5, .2)): ladder(4.4, .42, STEEL('#d0d0d0'))
    for s in (-1, 1): [case((.05, .03, .2), (s * .21, y, .1), STEEL(), 'kf') for y in (2.7, 4.3, 5.5)]; pipe([(s * .21, 6.85, .2), (s * .21, 7.0, .05), (s * .21, 6.85, -.3), (s * .21, 6.05, -.3)], .02, STEEL('#d0d0d0'), 4)


def _wires(s, l, clamps):                                               # the front of the hall: from the power box to lamps, sign and trusses. In two halves: one step between two corners of a piece may not be longer than 9.8 m
    m = lambda: ZINC('#9a9c94'); w = .05; end = l[0][0]; pipe([(end, 3.2, w)] + [(p + s * d, 3.2, z) for p in ((6, 3.6) if s > 0 else (-1.2,)) for d, z in ((.23, w), (.17, .094), (-.17, .094), (-.23, w))] + [(0, 3.2, w)], .02, m()); [pipe([(x, 3.2, w), (x, y, w)], .014, m()) for x, y in l if y]
    pipe([(s * 3.6, 3.2, .1), (s * 3.6, 6.76, .1), (s * 3, 6.76, .1), (s * 3, 6.76, .9)], .02, m(), 6, .1); case((.2, .26, .12), (s * 3.6, 3.2, .06), M('steel', '#7f837b'), 'k'); [case((.1, .03, .11), (s * 3.6, y, .055), m(), 'k') for y in (3.9, 5.6)]
    for x, y in l: case((.14, .14, .09), (x, 3.2, .045), M('steel', '#7f837b'), 'k')
    for x in clamps: case((.03, .09, .075), (x, 3.2, .0375), m(), 'k')


@part
def wires(): _wires(1, [(6.6, 0), (5.6, 2.75), (2.2, 2.66)], (4.6, .8)); pipe([(6.6, 1.7, .05), (6.6, 3.2, .05)], .026, ZINC('#9a9c94')); case((.1, .03, .08), (6.6, 2.4, .04), ZINC('#9a9c94'), 'k')
@part
def wires2(): _wires(-1, [(-6.35, 2.75)], (-.9, -2.3, -5.1))


@part
def lampwire(): pipe([(0, 2.58, .045), (0, 3.1, .045)], .014, ZINC('#9a9c94')); case((.12, .12, .08), (0, 3.08, .04), M('steel', '#7f837b'), 'k')


@part
def warn():                                                             # an enamel plate: mind the current. 0 is its middle
    t = lambda r, z: [(0, r, z), (-r * .9, -r * .62, z), (r * .9, -r * .62, z)]; quads([t(.17, .012)], M('plain', '#26231f')); quads([t(.135, .0135)], M('sheet', '#d2a32c')); quads([[(.012, .075, .015), (-.038, -.006, .015), (.004, .002, .015)], [(.022, .006, .015), (-.018, -.004, .015), (.002, -.07, .015)]], M('plain', '#26231f'))


@part
def fire():                                                             # a hose on its reel, 11 cm deep. 0 is the middle of its board
    R = lambda c='#ffffff': M('sheet', c, 'red'); case((.74, .8, .02), (0, 0, .01), R(), 'k'); case((.3, .09, .004), (0, .33, .022), M('plain', '#ddd6c2'), 'k')
    with move((0, -.05, 0), (90, 0, 0)): drum([(.235, .03), (.262, .065), (.25, .085), (.15, .09)], 14, M('plastic', '#4a3a2c')); drum([(.285, .088), (.285, .104), (.235, .104)], 14, R('#c8c8c8')); drum([(.06, .02), (.06, .108), (0, .11)], 8, ZINC())
    case((.48, .035, .012), (0, -.05, .1), R('#c8c8c8'), 'klr'); case((.035, .48, .012), (0, -.05, .1005), R('#c8c8c8'), 'kbt')
    pipe([(.2, -.14, .07), (.3, -.2, .07), (.31, -.34, .06)], .02, M('plastic', '#4a3a2c'), 6, .05); pipe([(.31, -.3, .06), (.31, -.46, .06)], .016, M('bare', '#b08a4a'), 6, caps='b'); pipe([(-.3, -.05, .05), (-.3, -1.38, .05)], .022, R(), 6); drum([(.036, -.5), (.036, -.44)], 6, R('#a8a8a8'), (-.3, 0, .05))


# ------------------------------------------------------------------ in front of the rooms: 0 is the floor in the middle of the room, or where it says so
@part
def awning():                                                           # its solid is 3.9 x .05 x 1.3, 0 is the middle of its underside (the game tilts it)
    ribs(3.9, 1.3, pitch=.43, deep=.04, mat=M('sheet', '#ffffff', 'band'), at_=(0, .018, 0), flat=True, back=True); case((3.96, .075, .03), (0, .03, .655), M('sheet', '#c8c8c8', 'band'))
    for s in (-1, 1): case((.03, .07, 1.3), (s * 1.955, .03, 0), M('sheet', '#c8c8c8', 'band'), 'kf')
    for z in (-.42, .1, .52): case((3.9, .05, .04), (0, -.012, z), STEEL('#9a9a9a'), 'tlr')


@part
def arms():                                                             # what carries it: 0 is where it meets the wall
    for s in (-1, 1): case((.09, .74, .02), (s * 1.75, -.28, .01), STEEL(), 'k'); pipe([(s * 1.75, .05, .02), (s * 1.75, -.135, 1.12)], .022, STEEL(), 4, caps='b'); pipe([(s * 1.75, -.57, .02), (s * 1.75, -.14, .98)], .02, STEEL(), 4)


@part
def canopy():                                                           # a tin lid over a door. 0 is where its upper edge meets the wall
    m = M('sheet', '#ffffff', 'band'); quads([[(-.64, -.14, .47), (.64, -.14, .47), (.64, 0, 0), (-.64, 0, 0)], [(-.64, -.02, 0), (.64, -.02, 0), (.64, -.16, .47), (-.64, -.16, .47)], [(-.64, -.215, .475), (.64, -.215, .475), (.64, -.14, .47), (-.64, -.14, .47)], [(.64, -.215, .474), (-.64, -.215, .474), (-.64, -.15, .469), (.64, -.15, .469)], [(.64, -.215, .475), (.64, -.02, 0), (.64, 0, 0), (.64, -.14, .47)], [(-.64, -.02, 0), (-.64, -.215, .475), (-.64, -.14, .47), (-.64, 0, 0)]], m)
    for s in (-1, 1): case((.045, .34, .014), (s * .54, -.16, .007), STEEL(), 'k'); pipe([(s * .54, -.3, .01), (s * .54, -.15, .4)], .013, STEEL(), 4)


@part
def blind():                                                            # a striped canvas over the counter, above everybody's head. 0 is where it meets the wall
    n = 9; w = 2.34 / n
    for i in range(n):
        x0, x1 = -1.17 + i * w, -1.17 + (i + 1) * w; y = -.27 if i % 2 else -.3; quads([[(x0, -.17, .5), (x1, -.17, .5), (x1, .06, 0), (x0, .06, 0)], [(x0 + w * .12, y - .02, .515), (x1 - w * .12, y - .02, .515), (x1, -.17, .5), (x0, -.17, .5)]], M('plain', '#f2f2f2', 'trim') if i % 2 else M('plain', '#ffffff', 'band'), True)
    for s in (-1, 1): pipe([(s * 1.14, -.12, .01), (s * 1.14, -.185, .49)], .012, STEEL(), 4)
    pipe([(-1.17, -.19, .478), (1.17, -.19, .478)], .014, STEEL(), 4); case((2.36, .05, .05), (0, .06, .025), M('wood', '#8a7a5e'), 'k')


@part
def grille():                                                           # 1.6 x 1.2, 0 is the middle of its lower edge
    case((1.56, 1.16, .01), (0, .6, .008), M('plain', '#171614'), 'klrtb')
    for s in (-1, 1): case((.07, 1.2, .07), (s * .765, .6, .035), ZINC('#a2a39b'), 'kbt'); case((1.606, .07, .078), (0, .6 + s * .565, .039), ZINC('#a2a39b'), 'k')
    for i in range(9): y = .1 + i * .119; quads([[(-.73, y, .062), (.73, y, .062), (.73, y + .085, .02), (-.73, y + .085, .02)], [(-.73, y - .012, .05), (.73, y - .012, .05), (.73, y, .062), (-.73, y, .062)], [(-.73, y + .075, .014), (.73, y + .075, .014), (.73, y - .012, .05), (-.73, y - .012, .05)]], ZINC('#8f9089'))
    case((.05, 1.06, .012), (0, .6, .066), ZINC('#a2a39b'), 'kbt')


@part
def louvre():                                                           # a small one, 0 is its middle
    case((.42, .3, .03), (0, 0, .015), M('sheet', '#ffffff', 'trim'), 'k'); [quads([[(-.17, y, .055), (.17, y, .055), (.17, y + .05, .031), (-.17, y + .05, .031)], [(-.17, y, .031), (.17, y, .031), (.17, y, .055), (-.17, y, .055)]], M('sheet', '#b8b8b8', 'trim')) for y in (-.115, -.055, .005, .065)]


@part
def bollard():
    case((.24, .02, .24), (0, .01, 0), STEEL(), 'b'); drum([(.052, .02), (.052, .9), (.034, .945), (0, .95)], 10, YEL()); [drum([(.0545, y), (.0545, y + .11)], 10, M('steel', '#2f2c29')) for y in (.46, .7)]


# ------------------------------------------------------------------ the plant room
@part
def boiler():                                                           # 0 is the floor under it, its door looks to +z
    case((.98, .13, .98), (0, .065, 0), M('brick', '#8d6450'), 'b'); drum([(.47, .13), (.5, .16), (.5, 1.84), (.43, 1.99), (.24, 2.07), (0, 2.1)], 18, M('steel', '#ffffff', 'body'))
    for y in (.3, 1.02, 1.74): drum([(.512, y), (.512, y + .055)], 18, CAST('#4f4a42'))
    case((.46, .44, .1), (0, .76, .49), CAST(), 'k'); box((.36, .33, .05), (0, .76, .555), CAST('#4a4540'), r=.012); [case((.06, .05, .03), (-.17, .76 + s * .1, .57), CAST(), 'k') for s in (-1, 1)]; pipe([(.12, .76, .58), (.12, .76, .625), (.12, .66, .635)], .012, ZINC(), 6, caps='b')
    case((.34, .14, .07), (0, .41, .495), CAST(), 'k'); case((.24, .075, .02), (0, .41, .535), CAST('#221f1c'), 'k'); case((.26, .11, .004), (0, 1.24, .512), M('bare', '#b59a58'), 'k')
    pipe([(0, 1.48, .48), (0, 1.48, .55)], .016, ZINC(), 6)
    with move((0, 1.55, .54), (90, 0, 0)): drum([(.085, -.03), (.085, .025), (.07, .025), (.07, .015)], 12, M('bare', '#a98a4c')); drum([(.071, .015), (0, .015)], 12, M('plain', '#e2dcc8'))
    quads([[(-.006, 1.535, .557), (.006, 1.535, .557), (.036, 1.6, .557)]], M('plain', '#a02a20'))
    with move((0, 0, 0), (0, 48, 0)): [pipe([(0, y, .48), (0, y, .57)], .018, M('bare', '#a98a4c'), 6, caps='b') for y in (1.2, 1.62)]; pipe([(0, 1.2, .555), (0, 1.62, .555)], .011, M('plastic', '#8fb0a8'), 6)


@part
def plumbing():                                                         # round it. 0 is the floor in the middle of the room's front, the boiler stands at 1.2, -4.5
    drum([(.115, 2.02), (.115, 2.95)], 10, ZINC('#8c857a'), (1.2, 0, -4.5)); drum([(.145, 2.0), (.145, 2.09), (.115, 2.1)], 10, CAST(), (1.2, 0, -4.5)); drum([(.115, 2.86), (.19, 2.9), (.19, 2.95)], 10, CAST(), (1.2, 0, -4.5)); pipe([(1.07, 2.5, -4.5), (1.0, 2.5, -4.42), (.93, 2.5, -4.42)], .012, CAST(), 4)
    P, S_ = RUST(), ZINC('#a6a79e'); pipe([(.94, 1.9, -4.62), (.94, 2.55, -4.62), (.94, 2.55, -5.44), (-1.93, 2.55, -5.44), (-1.93, 2.55, -3.1), (-1.93, 2.95, -3.1)], .055, P, 6, .13)
    for x in (.3, -.9): case((.05, .15, .15), (x, 2.55, -5.44), P); case((.03, .03, .2), (x + .1, 2.48, -5.52), CAST(), 'kf')
    case((.15, .15, .05), (-1.93, 2.55, -4.1), P); case((.24, .03, .03), (-2.04, 2.48, -3.5), CAST(), 'lr')
    pipe([(1.62, .5, -4.5), (1.99, .5, -4.5), (1.99, .5, -3.6), (1.99, 2.7, -3.6), (1.99, 2.7, -1.6), (1.99, 2.95, -1.6)], .038, S_, 6, .1)
    drum([(.06, 1.09), (.06, 1.12), (.045, 1.13), (.07, 1.19), (.07, 1.31), (.045, 1.37), (.06, 1.38), (.06, 1.41)], 8, M('steel', '#7c3a30'), (1.99, 0, -3.6)); pipe([(1.96, 1.25, -3.6), (1.89, 1.25, -3.6)], .03, M('steel', '#7c3a30'), 6, caps='b')
    for y, z in ((.75, -3.6), (2.1, -3.6), (2.7, -2.6)): case((.22, .03, .05), (2.08, y, z), CAST(), 'r')


# ------------------------------------------------------------------ the yard: 0 is the ground
@part
def barrier():                                                          # 4.4 x .66 x .4 and a steel cap in black and yellow: signs stand on it
    C_ = M('concrete', '#a29b8e'); z, c = .2, .05; X = [-2.2, -1.5, -.95, .95, 1.5, 2.2]; q = lambda a, b, y0, y1: [(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)]
    f = [q(-2.2, 2.2, .1, .67)] + [q(a, b, 0, .1) for a, b in ((-2.2, -1.5), (-.95, .95), (1.5, 2.2))]; f += [[(-x, y, -w) for x, y, w in p] for p in f]; quads(f + [[(s * 2.2, 0, s * z), (s * 2.2, 0, -s * z), (s * 2.2, .67, -s * z), (s * 2.2, .67, s * z)] for s in (-1, 1)] + [[(x, .1, z), (x, .1, -z), (x + .55, .1, -z), (x + .55, .1, z)] for x in (-1.5, .95)], C_)
    quads([[(x, .0, s * z), (x, 0, -s * z), (x, .1, -s * z), (x, .1, s * z)] for x, s in ((-1.5, 1), (.95, 1), (-.95, -1), (1.5, -1))], C_); n = 10; w = 4.44 / n; k = .07; y0, y1, e = .655, .76, .222
    for m, r in ((YEL(), 0), (M('steel', '#2f2c29'), 1)):
        l = []
        for i in range(r, n, 2):
            a, b = -2.22 + i * w, -2.22 + (i + 1) * w; a0, a1 = (a - k if i else a), (a + k if i else a); b0, b1 = (b - k if i < n - 1 else b), (b + k if i < n - 1 else b); l += [[(a0, y0, e), (b0, y0, e), (b1, y1, e), (a1, y1, e)], [(a1, y1, e), (b1, y1, e), (b1, y1, -e), (a1, y1, -e)], [(b0, y0, -e), (a0, y0, -e), (a1, y1, -e), (b1, y1, -e)]]
            if i == 0: l.append([(a, y0, -e), (a, y0, e), (a, y1, e), (a, y1, -e)])
            if i == n - 1: l.append([(b, y0, e), (b, y0, -e), (b, y1, -e), (b, y1, e)])
        quads(l, m)


@part
def island():                                                           # what the pumps stand on, 6.6 x .16 x 1.3: a kerb of steel round concrete
    o = lambda x, z, c, y: [(x - c, y, z), (x, y, z - c), (x, y, -z + c), (x - c, y, -z), (-x + c, y, -z), (-x, y, -z + c), (-x, y, z - c), (-x + c, y, z)]; A, B, C_, D = o(3.31, .66, .16, 0), o(3.31, .66, .16, .15), o(3.29, .64, .155, .172), o(3.22, .57, .13, .172); n = len(A)
    quads([[L[i], L[(i + 1) % n], H[(i + 1) % n], H[i]] for L, H in ((A, B), (B, C_), (C_, D)) for i in range(n)], YEL()); E = o(3.22, .57, .13, .164); quads([[E[7], E[0], E[3], E[4]], [E[0], E[1], E[2], E[3]], [E[4], E[5], E[6], E[7]]], M('concrete', '#a29b8e'))


@part
def rods():                                                             # a lamp under the hall roof hangs on them, 0 is the top of the lamp
    for s in (-1, 1): pipe([(s * .6, -.02, 0), (s * .6, .79, 0)], .01, ZINC('#8c8d86'), 4); case((.05, .03, .12), (s * .6, .01, 0), ZINC('#8c8d86'), 'b')
    case((.13, .08, .13), (0, .1, 0), M('steel', '#7f837b'))


run('depotdecor')
