"""What stands in the yard of a cargo depot and is no part of the house: the sign with its number and its posts, the two big boards on the kerb (src/art/depot/yard.js and src/art/notice.js put them up), and what the guns of the depot stand or hang on (src/art/haven.js)"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *


def quads(l, mat):
    """flat faces of 3 or 4 points, against the clock seen from outside"""
    P, N, I = [], [], []
    for f in l:
        f = [v3(p) for p in f]; n = unit(np.cross(f[1] - f[0], f[2] - f[0])); o = len(P); P += f; N += [n] * len(f); I += [o, o + 1, o + 2] + ([o, o + 2, o + 3] if len(f) > 3 else [])
    K._raw(P, N, I, mat)
def case(size, at_, mat, skip='', yaw=0):
    """a sharp box without the faces named in skip: l(eft, -x) r(ight) b(ottom) t(op) k (the back, -z) f(ront). yaw: degrees about y"""
    x, y, z = (s / 2 for s in size); a, b, c = at_; C_, S_ = cos(math.radians(yaw)), sin(math.radians(yaw)); p = lambda i, j, k: (a + i * x * C_ + k * z * S_, b + j * y, c - i * x * S_ + k * z * C_); F6 = {'l': ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), 'r': ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), 'b': ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), 't': ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), 'k': ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), 'f': ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))}
    quads([[p(*q) for q in f] for n, f in F6.items() if n not in skip], mat)
def nut(p, mat, rad=.013, h=.012, axis='y', k=6):
    """the head of a bolt, nothing under it"""
    p = v3(p); n, a, b = {'y': ((0, 1, 0), (1, 0, 0), (0, 0, -1)), 'z': ((0, 0, 1), (1, 0, 0), (0, 1, 0)), '-z': ((0, 0, -1), (-1, 0, 0), (0, 1, 0)), '-y': ((0, -1, 0), (1, 0, 0), (0, 0, 1))}[axis]; n, a, b = v3(n), v3(a), v3(b); c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    quads([[c[i], c[(i + 1) % k], c[(i + 1) % k] + n * h, c[i] + n * h] for i in range(k)], mat); t = [q + n * h for q in c]; quads([[t[0], t[1], t[2], t[3]], [t[0], t[3], t[4], t[5]]], mat)


STEEL = lambda c='#77786f': M('steel', c); BLACK = lambda c='#35332f': M('steel', c); ZINC = lambda c='#a9aaa2': M('bare', c)


# ------------------------------------------------------------------ the sign with the number
@part
def post():                                                             # a pipe on a plate, 0 is the floor under it. Solid: .14 x .14, 3.2 high
    case((.19, .014, .19), (0, .007, 0), STEEL(), 'b'); [nut((x * .068, .014, z * .068), ZINC(), .012, .016) for x in (-1, 1) for z in (-1, 1)]
    cyl(.046, 3.98, (0, 2.0, 0), ZINC(), seg=12, r=.006)
    for a in range(4):
        d = (cos(a * PI / 2 + PI / 4), -sin(a * PI / 2 + PI / 4)); q = [(d[0] * .044, .014, d[1] * .044), (d[0] * .098, .014, d[1] * .098), (d[0] * .044, .13, d[1] * .044)]; quads([q, q[::-1]], STEEL())
@part
def plate():                                                            # 0 is the middle of the board between the posts (they are at x -+.8, z 0), its face is at z .118
    o = round_rect(2.1, 1.75, .09, 3); m = M('sheet', '#ffffff', 'board'); n = len(o); f, b = .118, .094
    inner = round_rect(2.04, 1.69, .07, 3)
    quads([[(*o[i], b), (*o[(i + 1) % n], b), (*o[(i + 1) % n], f - .006), (*o[i], f - .006)] for i in range(n)] + [[(*o[i], f - .006), (*o[(i + 1) % n], f - .006), (*inner[(i + 1) % n], f), (*inner[i], f)] for i in range(n)], M('sheet', '#9a8f78'))
    K._raw([(x, y, f) for x, y in inner], [(0, 0, 1)] * n, [k for i in range(1, n - 1) for k in (0, i, i + 1)], m)
    K._raw([(x, y, b) for x, y in o], [(0, 0, -1)] * n, [k for i in range(1, n - 1) for k in (0, i + 1, i)], M('bare', '#8f9089'))
    for y in (-.56, .56):                                               # two rails behind it, held to the posts by straps
        case((1.96, .07, .044), (0, y, .072), ZINC('#9c9d95'), 'f')
        for x in (-.8, .8):
            case((.13, .05, .018), (x, y, -.052), ZINC('#8c8d86')); [case((.018, .046, .104), (x + s * .055, y, .0), ZINC('#8c8d86'), 'kf') for s in (-1, 1)]; [nut((x + s * .032, y, -.061), ZINC('#77786f'), .010, .012, '-z') for s in (-1, 1)]


# ------------------------------------------------------------------ the boards on the kerb
W, H = 3.5, 2.2
@part
def board():                                                            # the frame, 0 is its middle. Solid: 3.64 x 2.34 x .14. The two painted faces are planes of the game, at z -+.024
    m = BLACK(); d = .096
    for s in (-1, 1): box((W + .14, .075, d), (0, s * (H / 2 + .0325), 0), m, r=.009); box((.075, H - .008, d), (s * (W / 2 + .0325), 0, 0), m, r=.009)
    quads([[(-W / 2, -H / 2, 0), (W / 2, -H / 2, 0), (W / 2, H / 2, 0), (-W / 2, H / 2, 0)], [(W / 2, -H / 2, 0), (-W / 2, -H / 2, 0), (-W / 2, H / 2, 0), (W / 2, H / 2, 0)]], m)      # for the shadow: the faces throw none
    for x in (-1.1, 1.1):                                               # angles that hold it to the bearers below
        for s in (-1, 1): case((.16, .062, .010), (x, -H / 2 - .038, s * .053), ZINC('#8c8d86'), 'k' if s > 0 else 'f'); case((.16, .010, .07), (x, -H / 2 - .0745 + .0095, s * .088), ZINC('#8c8d86'), 'b'); nut((x, -H / 2 - .060, s * .098), ZINC(), .013, .014)
    for x in (-1.2, 0, 1.2): tube([(x, H / 2 + .06, 0), (x, H / 2 + .27, .01), (x, H / 2 + .34, .10), (x, H / 2 + .325, .20)], .015, m, seg=4, res=1, smooth_=False)      # a lamp over the side that one reads in the yard
    sec = [(.13, .272), (.15, .322), (.20, .345), (.27, .338), (.315, .292)]; L = W * .4; Q = []
    for (z0, y0), (z1, y1) in zip(sec, sec[1:]): a, b = [(-L, H / 2 + y0, z0), (L, H / 2 + y0, z0), (L, H / 2 + y1, z1), (-L, H / 2 + y1, z1)], None; Q.append(a[::-1])
    quads(Q, m); quads([q[::-1] for q in Q], M('steel', '#cfc6ae')); quads([[(s * L, H / 2 + y, z) for z, y in (sec[0], sec[1], sec[3], sec[4])][::s] for s in (1, -1)] + [[(s * L, H / 2 + y, z) for z, y in (sec[0], sec[1], sec[3], sec[4])][::-s] for s in (1, -1)], m)
@part
def bearers():                                                          # two channels across the kerb, the board stands on them. In the measures of robots.js for the board at z 5.2: 0 is the top of the kerb (its middle is x -.15) under the middle of the board, which is turned 20 degrees
    m = BLACK('#4a4843'); t = .35
    for u in (-1.1, 1.1):
        x, z = -sin(t) * u, -cos(t) * u; a, b = min(x - .17, -.15 - .20), max(x + .17, -.15 + .20); w = .11; L = b - a; c = (a + b) / 2; s = -1 if u < 0 else 1
        case((L, .010, w), (c, .005, z), m, 't'); case((L, .010, w), (c, .078, z), m); case((L - .004, .070, .010), (c, .0435, z + s * (w / 2 - .008)), m, 'tb')      # a U that lies on its side
        for e in (-1, 1): X = -.15 + e * .14; case((.10, .012, .19), (X, .007, z), ZINC('#8c8d86'), 'b'); [nut((X, .013, z + k * .077), ZINC(), .013, .018) for k in (-1, 1)]


# ------------------------------------------------------------------ what a gun of the depot stands on. They are drawn 1.3 times as big there, so is this: S makes real metres of it
S = 1 / 1.3
def gun(hang):
    """a pedestal from y 0 (the roof, or the steel it hangs on) to .62, where the turning part begins; y looks down when it hangs"""
    d = BLACK(); g_ = STEEL('#6a6c66'); z_ = ZINC('#8c8d86')
    if hang: top = .016; case((.40, .032, .40), (0, .016, 0), d); [nut((x * .165, .032, z * .165), z_, .020, .022) for x in (-1, 1) for z in (-1, 1)]
    else:                                                               # on a roof of sheets: two channels across the ribs with rubber under them, two bars over them
        for x in (-1, 1):
            case((.085, .010, .66), (x * .26, .079, 0), d); case((.085, .010, .66), (x * .26, .019, 0), d); case((.012, .052, .656), (x * .226, .049, 0), d, 'tb')
            for z in (-1, 1): case((.12, .016, .12), (x * .26, .008, z * .26), M('plastic', '#2b2926'), 'b')
        for z in (-1, 1): case((.62, .045, .075), (0, .1065, z * .15), g_); [nut((x * .28, .129, z * .15), z_, .016, .016) for x in (-1, 1)]
        case((.36, .03, .38), (0, .144, 0), d); top = .159
    cyl(.115, .66 - top, (0, (.66 + top) / 2 - .01, 0), g_, seg=12, top=.095, r=0); cyl(.25, .10, (0, .70, 0), d, seg=16, r=0)
    for a in range(4):                                                  # plates between pipe and foot
        c, s = cos(a * PI / 2 + PI / 4), -sin(a * PI / 2 + PI / 4); n = (-s * .006, c * .006); q = [(.095, top), (.185, top), (.185, top + .03), (.105, top + .25), (.095, top + .25)]
        for k in (1, -1): P = [(c * r + n[0] * k, y, s * r + n[1] * k) for r, y in q]; P = P if k < 0 else P[::-1]; quads([P[:4], [P[0], P[3], P[4]]], g_)
        quads([[(c * r0 - n[0], y0, s * r0 - n[1]), (c * r0 + n[0], y0, s * r0 + n[1]), (c * r1 + n[0], y1, s * r1 + n[1]), (c * r1 - n[0], y1, s * r1 - n[1])] for (r0, y0), (r1, y1) in zip(q[1:], q[2:4])], g_)
    tube([(.15, top + .01, .06), (.15, .50, .06), (.12, .60, .05), (.12, .68, .05)], .020, M('plastic', '#23211f'), seg=5, res=1, smooth_=False); case((.13, .17, .07), (0, .40, .135), STEEL('#55564f'), 'k'); case((.05, .008, .012), (0, .43, .176), z_)
@part
def gunfoot(): gun(False)
@part
def gunhang(): gun(True)


run('depotyard')
