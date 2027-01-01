"""What one opens, turns or grips in the garage: the big roller shutter and its gate, steel windows, door leaves, winch, chain hoist (src/art/workshop/fittings.js puts them up)

Walls break here, so a frame is posts, head, sill and sash, each gone with the piece of wall (or the glass) it is fixed to.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
DARK, IRON, WORN, INK = '#35322e', '#8d8f88', '#a3a29a', '#26221e'
H, D = 2.02, .044                                                        # a door leaf


# ------------------------------------------------------------------ surfaces made of few faces (the same as in site_fillfit.py)
def patch(fs, mat, sharp=50):
    """[(corners, roughly where it looks), ...]: corners in the same place are one, so edges flatter than `sharp` are shaded round"""
    V, at_, I = [], {}, []
    for p, n in fs:
        p = [v3(q) for q in p]; k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); p = p if k.dot(v3(n)) > 0 else p[::-1]; f = []
        for q in p:
            key = tuple(np.round(q, 5)); f.append(at_.setdefault(key, len(V)))
            if f[-1] == len(V): V.append(tuple(map(float, q)))
        I.append(f)
    if FLIP[0]: V = [(x, y, -z) for x, y, z in V]; I = [f[::-1] for f in I]
    me = bpy.data.meshes.new('p'); me.from_pydata([g(v) for v in V], [], I); o = bpy.data.objects.new('p', me); F.put(o, mat); o['sharp'] = sharp; me.polygons.foreach_set('use_smooth', [True] * len(I)); return take(o)      # not mesh(): that turns open surfaces round
FLIP = [0]                                                              # 1: what patch() makes looks the other way, z turned round


def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTF', sharp=50, zt=None):
    """a box with only some of its faces. F +z, K -z, T up, B down. zt: z of the front at the top, when it slopes"""
    a = z1; b = z1 if zt is None else zt; f = {'F': ([(x0, y0, a), (x1, y0, a), (x1, y1, b), (x0, y1, b)], (0, 0, 1)), 'K': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'T': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, b), (x0, y1, b)], (0, 1, 0)), 'B': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, a), (x0, y0, a)], (0, -1, 0)),
        'L': ([(x0, y0, z0), (x0, y0, a), (x0, y1, b), (x0, y1, z0)], (-1, 0, 0)), 'R': ([(x1, y0, z0), (x1, y0, a), (x1, y1, b), (x1, y1, z0)], (1, 0, 0))}; return patch([f[s] for s in sides], mat, sharp)


def stud(p, n, rad, mat, k=6, high=.35):
    """the head of a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    N = [unit(n + (q - p) / rad * .9) for q in c]; K._raw([t] + c, [n] + N, [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)


def dish(f, z, s, steps, mat, floor=True):
    """a field pressed into a face that looks to s: steps [(how far inwards, how deep), ...]"""
    x0, x1, y0, y1 = f; q = [(0, 0)] + steps; F = []; c = lambda i, d: [(x0 + i, y0 + i, z - s * d), (x1 - i, y0 + i, z - s * d), (x1 - i, y1 - i, z - s * d), (x0 + i, y1 - i, z - s * d)]
    for (i0, d0), (i1, d1) in zip(q, q[1:]):
        a, b = c(i0, d0), c(i1, d1); m = d1 - d0
        for k, n in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))): j = (k + 1) % 4; F.append(([a[k], a[j], b[j], b[k]], (n[0] * m, n[1] * m, s * (i1 - i0))))
    if floor: F.append((c(*q[-1]), (0, 0, s)))
    patch(F, mat)


def holed(x0, x1, y0, y1, z, holes, mat, s=1):
    """a flat field that looks to s * z, with openings [(x0, x1, y0, y1)]"""
    ys = sorted({y0, y1, *(v for h in holes for v in h[2:])}); fs = []
    for a, b in zip(ys, ys[1:]):
        c = x0
        for h in sorted(h for h in holes if h[2] <= a and h[3] >= b) + [(x1, x1, 0, 0)]:
            if h[0] - c > 1e-6: fs.append(([(c, a, z), (h[0], a, z), (h[0], b, z), (c, b, z)], (0, 0, s)))
            c = h[1]
    return patch(fs, mat)


def lid(x0, x1, y0, y1, z, t, mat, s=1, e=.006):
    """a plate on a face, its edges broken"""
    a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; b = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]
    patch([([(*p, z + s * t) for p in b], (0, 0, s))] + [([(*a[i], z), (*a[(i + 1) % 4], z), (*b[(i + 1) % 4], z + s * t), (*b[i], z + s * t)], n) for i, n in enumerate(((0, -1, .3 * s), (1, 0, .3 * s), (0, 1, .3 * s), (-1, 0, .3 * s)))], mat, 25)


def smooth_line(P, n):
    """n + 1 points at even steps on a curve through P"""
    P = [v3(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; C = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): C += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in span(0, .95, 19)]
    C.append(P[-1]); l = [0]
    for a, b in zip(C, C[1:]): l.append(l[-1] + float(np.linalg.norm(b - a)))
    return [tuple(map(float, C[min(range(len(l)), key=lambda i: abs(l[i] - t))])) for t in span(0, l[-1], n)]


def hazard(path, out, lo, hi, f, yel, blk, band=.16, lean=1.):
    """a strip along path [(x, z), ...] (from left to right, seen from outside) painted in slanting bands between lo and hi. f(x, v, z): where that is. out: for every piece of the path where it looks"""
    A, B, u = [], [], 0.
    for (a, b), n in zip(zip(path, path[1:]), out):
        l = math.dist(a, b); k0 = math.floor((lo - max(u, u + l) * lean) / band) - 1; k1 = math.ceil((hi - u * lean) / band) + 1
        for k in range(k0, k1):
            q = [(0, k * band + u * lean), (l, k * band + (u + l) * lean), (l, (k + 1) * band + (u + l) * lean), (0, (k + 1) * band + u * lean)]
            for lim, s in ((lo, 1), (hi, -1)):
                r = []
                for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]):
                    d0, d1 = (y0 - lim) * s, (y1 - lim) * s
                    if d0 >= 0: r.append((x0, y0))
                    if d0 * d1 < 0: t = d0 / (d0 - d1); r.append((x0 + (x1 - x0) * t, lim))
                q = r
                if not q: break
            if len(q) > 2 and max(y for _, y in q) - min(y for _, y in q) > .002: (A if k % 2 else B).append(([f(lerp(a[0], b[0], x / l), y, lerp(a[1], b[1], x / l)) for x, y in q], n))
        u += l
    patch(A, yel, 30); patch(B, blk, 30)


def leaf(W, fields, mat, e=.004, through=False):
    for s in (1, -1):
        z = s * D / 2; holed(-W / 2 + e, W / 2 - e, -H / 2 + e, H / 2 - e, z, fields, mat, s); r = [(-W / 2 + e, -H / 2 + e), (W / 2 - e, -H / 2 + e), (W / 2 - e, H / 2 - e), (-W / 2 + e, H / 2 - e)]; o = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
        patch([([(*r[i], z), (*r[(i + 1) % 4], z), (*o[(i + 1) % 4], z - s * e), (*o[i], z - s * e)], (n[0], n[1], s)) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], mat)
    z = D / 2 - e; patch([([(*o[i], z), (*o[(i + 1) % 4], z), (*o[(i + 1) % 4], -z), (*o[i], -z)], n) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], mat)
    if through:
        for f in fields: x0, x1, y0, y1 = f; patch([([(*a, D / 2), (*b, D / 2), (*b, -D / 2), (*a, -D / 2)], n) for a, b, n in (((x0, y0), (x1, y0), (0, 1, 0)), ((x1, y0), (x1, y1), (-1, 0, 0)), ((x1, y1), (x0, y1), (0, -1, 0)), ((x0, y1), (x0, y0), (1, 0, 0)))], mat)
def hinges(W, ys=(-.76, 0, .76)):
    for y in ys: cyl(.0095, .11, (-W / 2 + .001, y, D / 2 + .006), M('bare', '#77756e'), seg=5, r=0); crate(-W / 2 + .004, -W / 2 + .045, y - .05, y + .05, D / 2 - .001, D / 2 + .0025, M('bare', '#85837b'), 'RBTF')
def grip(x, y0, y1, s, mat, out=.052, rad=.0095):
    z = s * D / 2; k = .030; tube([(x, y0, z), (x, y0 + .004, z + s * out), (x, y1 - .004, z + s * out), (x, y1, z)], rad, mat, seg=6, res=1, smooth_=False)


def post(sec, mat, sharp=40): patch([([(a, 0, z), (b, 0, w), (b, 1, w), (a, 1, z)], (z - w and -abs(z - w) * (1 if (z > w) == (z > 0) else -1), 0, (1 if z + w > 0 else -1) * abs(a - b))) for (a, z), (b, w) in zip(sec, sec[1:])], mat, sharp)


def head(sec, mat, sharp=40): patch([([(-.5, a, z), (-.5, b, w), (.5, b, w), (.5, a, z)], (0, z - w and -abs(z - w) * (1 if (z > w) == (z > 0) else -1), (1 if z + w > 0 else -1) * abs(a - b))) for (a, z), (b, w) in zip(sec, sec[1:])], mat, sharp)


def sill_(sec, mat, ends):
    patch([([(-.5, a[1], a[0]), (-.5, b[1], b[0]), (.5, b[1], b[0]), (.5, a[1], a[0])], (0, abs(b[0] - a[0]) * (-1 if a[1] < 0 and b[1] < 0 else 1), (1 if a[0] > 0 else -1) * abs(b[1] - a[1]))) for a, b in zip(sec, sec[1:])], mat, 30)
    if ends: patch([([(s * .5, y, z) for z, y in sec], (s, 0, 0)) for s in (-1, 1)], mat)


def bar_(r, z, mat, up, w=1):
    for s in (1, -1):
        q = ([([(-r, 0, s * z), (r, 0, s * z), (r, 1, s * z), (-r, 1, s * z)], (0, 0, s))] + [([(k * r, 0, s * .006), (k * r, 0, s * z), (k * r, 1, s * z), (k * r, 1, s * .006)], (k, 0, 0)) for k in (-1, 1)]) if up else ([([(-.5, -r, s * z), (.5, -r, s * z), (.5, r, s * z), (-.5, r, s * z)], (0, 0, s))] + [([(-.5, k * r, s * .006), (-.5, k * r, s * z), (.5, k * r, s * z), (.5, k * r, s * .006)], (0, k, 0)) for k in (-1, 1)])
        patch(q, mat, 30)
class turned_:
    def __enter__(s): FLIP[0] = 1
    def __exit__(s, *a): FLIP[0] = 0


# ------------------------------------------------------------------ the big opening, 4.2 x 3.2. Wall middle z 0, outside +.1; the curtain hangs at z -.2 and is 5 cm short of the edge on both sides
GH, CUT = 3.2, .095
yel, ink, iron = lambda: M('steel', '#ffffff', 'yellow'), lambda: M('steel', INK), lambda: M('steel', '#ffffff', 'iron')
def quad(a, b, y0, y1, n): return ([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], n)


@part
def gate_post_o():                                                      # the right one, x 0 the edge: angle iron painted as a warning up to the chest, steel above
    top = GH + CUT; hi = 1.42; hazard([(-.045, .062), (-.045, .118), (CUT, .118)], [(-1, 0, 0), (0, 0, 1)], 0, hi, lambda x, v, z: (x, v, z), yel(), ink(), .165); i = iron()
    patch([quad((CUT, .118), (CUT, .1), 0, top, (1, 0, 0)), quad((-.045, .062), (-.045, -.145), 0, GH, (-1, 0, 0)), quad((-.045, .118), (-.045, .062), hi, GH, (-1, 0, 0)), quad((-.045, .118), (CUT, .118), hi, top, (0, 0, 1)), quad((-.045, -.145), (-.092, -.145), 0, GH, (0, 0, 1)), quad((-.092, -.145), (-.092, -.157), 0, GH, (-1, 0, 0))], i, 30)
    for y in (1.75, 2.5): stud((.045, y, .118), (0, 0, 1), .017, i, 6, .6)
@part
def guard():                                                            # the iron that keeps wheels off the corner: half a cone against the wall, y 0 the ground in front of the door, z 0 the wall
    n = 5; R = [(0, .104), (.20, .098), (.42, .080), (.50, .050), (.515, 0)]; A = [PI * i / n for i in range(n + 1)]
    for k, ((y0, a), (y1, b)) in enumerate(zip(R, R[1:])): patch([([(a * cos(t), y0, a * sin(t)), (a * cos(u), y0, a * sin(u)), *([(b * cos(u), y1, b * sin(u)), (b * cos(t), y1, b * sin(t))] if b else [(0, y1, 0)])], (cos((t + u) / 2), .3 if k < 2 else .8, sin((t + u) / 2))) for t, u in zip(A, A[1:])], ink() if k == 1 else yel(), 60)
@part
def gate_post_i():                                                      # the channel the curtain runs in, seen from the bay
    i = iron(); x1 = .065; a = -.092; patch([quad((x1, -.1), (x1, -.262), 0, GH, (1, 0, 0)), quad((x1, -.262), (a, -.262), 0, GH, (0, 0, -1)), quad((a, -.262), (a, -.246), 0, GH, (-1, 0, 0)), quad((a, -.246), (-.02, -.246), 0, GH, (0, 0, 1)), quad((-.02, -.246), (-.02, -.157), 0, GH, (-1, 0, 0)), quad((a, -.157), (-.02, -.157), 0, GH, (0, 0, -1))], i, 30)
    for y in (.5, 1.5, 2.5): crate(x1 - .002, x1 + .05, y - .035, y + .035, -.110, -.099, i, 'RTBK'); stud((x1 + .027, y, -.110), (0, 0, -1), .011, M('bare', WORN), 5, .7)
@part
def gate_head_o():                                                      # 1 m, y 0 the edge, up into the wall
    i = iron(); q = lambda a, b, n: ([(-.5, a[0], a[1]), (.5, a[0], a[1]), (.5, b[0], b[1]), (-.5, b[0], b[1])], n); patch([q((CUT, .1), (CUT, .118), (0, 1, 0)), q((CUT, .118), (-.045, .118), (0, 0, 1)), q((-.045, .118), (-.045, -.145), (0, -1, 0))], i, 30); stud((0, .03, .118), (0, 0, 1), .017, i, 6, .6)
BOX = [(-.035, -.262), (-.035, -.455), (.045, -.525), (.335, -.525), (.425, -.435), (.425, -.1)]; LOOK = [(-1, 0), (-.8, -.7), (0, -1), (.7, -.7), (1, 0)]
@part
def rollbox():                                                          # tin over the opening, 1 m of it, the curtain goes up into it
    patch([([(-.5, y0, z0), (.5, y0, z0), (.5, y1, z1), (-.5, y1, z1)], (0, a, b)) for (y0, z0), (y1, z1), (a, b) in zip(BOX, BOX[1:], LOOK)], M('sheet', '#ffffff', 'tin'), 50)
    patch([([(-.5, .03, -.1), (.5, .03, -.1), (.5, .03, -.262), (-.5, .03, -.262)], (0, -1, 0)), ([(-.5, -.035, -.262), (.5, -.035, -.262), (.5, .03, -.262), (-.5, .03, -.262)], (0, 0, 1))], M('steel', '#1d1b19'), 20)
@part
def rollbox_strap():                                                    # where two lengths of it meet, and its ends (x 0)
    S = [(y + (.006 if y > .4 else -.006 if y < 0 else 0), z - (.006 if z < -.3 else 0)) for y, z in BOX]; patch([([(-.025, y0, z0), (.025, y0, z0), (.025, y1, z1), (-.025, y1, z1)], (0, a, b)) for (y0, z0), (y1, z1), (a, b) in zip(S, S[1:], LOOK)], iron(), 50)
@part
def rollbox_end(): patch([([(0, y, z) for y, z in BOX + [(-.035, -.1)]], (1, 0, 0))], iron())                                   # the right one
@part
def sill_gate():                                                        # a worn plate in the gateway, bent down over the edge of the floor: y 0 the floor of the house, 1 m, z as in the wall
    P = [(-.045, .172), (.010, .172), (.018, .160), (.018, -.240), (.004, -.255)]; patch([([(-.5, a[0], a[1]), (.5, a[0], a[1]), (.5, b[0], b[1]), (-.5, b[0], b[1])], (0, a[1] - b[1], b[0] - a[0])) for a, b in zip(P, P[1:])], M('bare', '#8f8d84'), 20)


# ------------------------------------------------------------------ the curtain, 4.1 x 3.2, origin in the middle: slats, TYRES on a band of old paint, a dent, a bar below painted as a warning
@part
def shutter():
    w, h, n, foot = 4.1, 3.2, 24, .135; y0 = -h / 2 + foot; p = (h - foot) / n; S = {}; band, text = range(12, 19), range(13, 18)
    W_, T = .37, .115; c0, c1 = W_ / 2 - T / 2, W_ / 2 + T / 2; full, left = (0, W_, 0, W_), (0, T, 0, T)      # a letter: five rows from above, runs (x0, x1 at the lower edge, x0, x1 at the upper one)
    L = {'T': [[full]] + [[(c0, c1, c0, c1)]] * 4, 'E': [[full], [left], [(0, .30, 0, .30)], [left], [full]], 'S': [[(0, W_, .05, W_)], [left], [(.05, W_, 0, W_ - .05)], [(W_ - T, W_, W_ - T, W_)], [(0, W_ - .05, 0, W_)]], 'R': [[(0, W_, 0, W_ - .05)], [left, (W_ - T, W_, W_ - T, W_)], [(0, W_ - .05, 0, W_)], [left, (.165, .30, .125, .26)], [left, (.215, W_, .165, .30)]],
         'Y': [[(.055, .055 + T, 0, T), (W_ - T - .055, W_ - .055, W_ - T, W_)], [(.11, W_ / 2, .055, .055 + T), (W_ / 2, W_ - .11, W_ - T - .055, W_ - .055)], [(c0, c1, .11, W_ - .11)], [(c0, c1, c0, c1)], [(c0, c1, c0, c1)]]}
    runs = {i: [] for i in range(n)}; x = -(5 * W_ + 4 * .13) / 2
    for ch in 'TYRES':
        for r, l in enumerate(L[ch]): runs[text[-1] - r] += [(a + x, b + x, c + x, d + x) for a, b, c, d in l]
        x += W_ + .13
    bare, cream, red = M('bare', '#ffffff', 'slat'), M('steel', '#c9bf9f'), M('steel', '#7c3a2a'); dent = lambda x: .017 * max(0, 1 - abs(x - 1.34) / .3)
    def put(k_, m, q, back=False):                                      # q: corners (x, y, z, nx, ny) from the lower left one, against the clock as seen from in front
        P, N, I = S.setdefault(k_, (m, [], [], []))[1:]; o = len(P); k = -1 if back else 1
        for X, Y, Z, a, b in q: l = math.sqrt(a * a + b * b + 1); P.append((X, Y, Z)); N.append((a / l, b / l, k / l))
        I.extend([o, o + 2, o + 1, o, o + 3, o + 2] if back else [o, o + 1, o + 2, o, o + 2, o + 3])
    f = lambda a, b, t: a + (b - a) * t
    for i in range(n):
        y = y0 + i * p; base = ('c', cream) if i in band else ('b', bare); cut = (-w / 2, -w / 2); seg = []; bent = abs(y + p / 2 + .62) < .17
        for a, b, c, d in runs[i]: seg += [(base, *cut, a, c), (('r', red), a, c, b, d)]; cut = (b, d)
        if bent: seg += [(base, *cut, 1.04, 1.04), (base, 1.04, 1.04, 1.34, 1.34), (base, 1.34, 1.34, 1.64, 1.64)]; cut = (1.64, 1.64)
        seg.append((base, *cut, w / 2, w / 2))
        for (k_, m), xb, xt, Xb, Xt in seg:
            nx = 0 if not bent or not (1 < (xb + Xb) / 2 < 1.7) else -.30 if (xb + Xb) / 2 < 1.34 else .30
            for t0, t1, z0, z1, n0, n1 in ((0, .5, 0, .019, -.95, 0), (.5, 1, .019, 0, 0, .95)):
                put(k_, m, [(X, y + p * t, z - (dent(X) if bent else 0), nx, ny) for X, t, z, ny in ((f(xb, xt, t0), t0, z0, n0), (f(Xb, Xt, t0), t0, z0, n0), (f(Xb, Xt, t1), t1, z1, n1), (f(xb, xt, t1), t1, z1, n1))])
        put('k', M('bare', '#8c8b86', 'slat'), [(-w / 2, y, -.018, 0, -.5), (w / 2, y, -.018, 0, -.5), (w / 2, y + p, -.018, 0, .5), (-w / 2, y + p, -.018, 0, .5)], True)
    for m, P, N, I in S.values(): K._raw(P, N, I, m)
    k, g_, b, z = M('steel', '#5a5852'), M('bare', WORN), -h / 2, .027; hazard([(-w / 2, z), (w / 2, z)], [(0, 0, 1)], b + .012, b + foot - .008, lambda X, v, q: (X, v, q), M('steel', '#c99a2c'), M('steel', INK), .36, 1.)
    crate(-w / 2, w / 2, b, b + .012, -z, z, k, 'FB'); patch([([(-w / 2, b + foot - .008, z), (w / 2, b + foot - .008, z), (w / 2, b + foot + .010, .002), (-w / 2, b + foot + .010, .002)], (0, 1, .5)), ([(-w / 2, b, -z), (w / 2, b, -z), (w / 2, b + foot, -z), (-w / 2, b + foot, -z)], (0, 0, -1)), ([(-w / 2, b + foot, -z), (w / 2, b + foot, -z), (w / 2, b + foot, -.016), (-w / 2, b + foot, -.016)], (0, 1, 0))], k, 30)
    for s in (1, -1):
        for X in (-.62, .62) if s > 0 else (0,):                        # handles
            crate(X - .11, X + .11, b + .056, b + .078, *sorted((s * (z + .022), s * (z + .036))), g_, ('F' if s > 0 else 'K') + 'TB')
            for e in (-.1, .1): crate(X + e - .010, X + e + .010, b + .056, b + .078, *sorted((s * z, s * (z + .024))), g_, 'LR')
    crate(-.07, .07, b + foot + .004, b + foot + .125, .016, .028, k, 'LRTF'); stud((0, b + foot + .065, .028), (0, 0, 1), .020, M('bare', '#b09a62'), 8, .4)      # the lock


# ------------------------------------------------------------------ steel windows. Posts, head and sill stretch; the sash goes with the glass
WINO = [(.022, .1), (.022, .107), (-.008, .107), (-.008, .040), (-.030, .040), (-.030, .006)]; WINI = [(.055, -.1), (.055, -.112), (-.006, -.112), (-.006, -.034), (-.030, -.034), (-.030, -.006)]
def lift(sec): return [(a, z + (.002 if z > 0 else -.002) if abs(z) < .05 else z) for a, z in sec]
@part
def win_post_o(): post(WINO, iron())
@part
def win_post_i(): post(WINI, iron())
@part
def win_head_o(): head(lift(WINO), iron())
@part
def win_head_i(): head(lift(WINI), iron())
@part
def win_sill_o(): sill_([(.006, .034), (.040, .034), (.040, .026)], iron(), False); sill_([(.038, .026), (.160, .006), (.166, 0), (.160, -.052), (.1, -.044)], M('concrete', '#c9c2b0'), True)
@part
def win_sill_i(): sill_([(-.006, .034), (-.034, .034), (-.034, .026)], iron(), False); sill_([(-.032, .026), (-.140, .026), (-.146, .020), (-.146, -.004), (-.1, -.012)], M('concrete', '#b5ae9c'), True)
def sash(w, h, xs, ys, vent):
    """bars of a window w x h with y 0 its lower edge; vent (x0, x1, y0, y1): the part that tilts, in a frame of its own"""
    i = iron()
    for s in (1, -1):
        V = []; L = []; z = s * .026; r = .010
        for x in xs: V += [([(x - r, .03, z), (x + r, .03, z), (x + r, h - .03, z), (x - r, h - .03, z)], (0, 0, s))] + [([(x + k * r, .03, s * .008), (x + k * r, .03, z), (x + k * r, h - .03, z), (x + k * r, h - .03, s * .008)], (k, 0, 0)) for k in (-1, 1)]
        z = s * .023
        for y in ys: L += [([(-w / 2 + .03, y - r, z), (w / 2 - .03, y - r, z), (w / 2 - .03, y + r, z), (-w / 2 + .03, y + r, z)], (0, 0, s))] + [([(-w / 2 + .03, y + k * r, s * .008), (-w / 2 + .03, y + k * r, z), (w / 2 - .03, y + k * r, z), (w / 2 - .03, y + k * r, s * .008)], (0, k, 0)) for k in (-1, 1)]
        patch(V, i, 30); patch(L, i, 30); x0, x1, y0, y1 = vent; o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; e = .030; u = [(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)]; z = s * .038; F = []
        for k, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))): j = (k + 1) % 4; F += [([(*o[k], z), (*o[j], z), (*u[j], z), (*u[k], z)], (0, 0, s)), ([(*o[k], s * .02), (*o[j], s * .02), (*o[j], z), (*o[k], z)], (*n, 0)), ([(*u[k], s * .008), (*u[j], s * .008), (*u[j], z), (*u[k], z)], (-n[0], -n[1], 0))]
        patch(F, i, 30)
    X = (vent[0] + vent[1]) / 2; y = vent[3] - .015; crate(X - .012, X + .012, y - .13, y + .01, -.052, -.037, M('bare', '#8a7c52'), 'LRBK')      # its catch
@part
def sash_low(): sash(1.4, 1., (-.35, 0, .35), (.335, .665), (-.352, .352, .333, .957))
@part
def sash_high(): sash(2., .7, (-.5, 0, .5), (.35,), (-.502, .502, .042, .352))


# ------------------------------------------------------------------ round the inner wooden doors: a board on the wall, a lining. x 0 the edge of the hole
WOODO = [(.075, .1), (.075, .122), (.006, .122), (.006, .112), (-.046, .112), (-.046, 0)]
@part
def wood_post(): post(WOODO, M('wood', '#ffffff', 'trim'))
@part
def wood_head(): head(WOODO, M('wood', '#f2f2f2', 'trim'))


# ------------------------------------------------------------------ door leaves: origin in the middle, hinge at -x, both faces
def handle(x, s, mat, y=0):                                             # a plate, a spindle, a lever
    z = s * D / 2; lid(x - .024, x + .024, y - .13, y + .07, z, .006, mat, s, .004); cyl(.011, .05, (x, y, z + s * .028), mat, 'z', seg=6, r=0); box((.125, .020, .013), (x - .050, y, z + s * .050), mat, r=0); stud((x, y - .085, z + s * .006), (0, 0, s), .008, M('plain', '#171513'), 6, .05)
@part
def door_iron():                                                        # .88 wide: sheet steel on a frame of flat iron, a brace across each half, a worn plate for the boots
    W = .88; p, q, b = M('steel', '#ffffff', 'door'), M('steel', '#e6e6e6', 'door'), M('bare', IRON); x0, x1 = -W / 2 + .065, W / 2 - .065; lo, up = (x0, x1, -H / 2 + .065, -.065), (x0, x1, .030, H / 2 - .065); leaf(W, [lo, up], p)
    for s in (1, -1):
        z = s * D / 2
        for f, k in ((lo, 1), (up, -1)):                                # the field lies deeper; the brace is as high as the frame
            dish(f, z, s, [(.001, .009)], q); a, c = ((f[0], f[2]), (f[1], f[3])) if k * s > 0 else ((f[1], f[2]), (f[0], f[3])); d = unit(v3((c[0] - a[0], c[1] - a[1], 0))); n = (-d[1] * .026, d[0] * .026); u = [(a[0] + d[0] * .03 + n[0] * t, a[1] + d[1] * .03 + n[1] * t) for t in (1, -1)]; v = [(c[0] - d[0] * .03 + n[0] * t, c[1] - d[1] * .03 + n[1] * t) for t in (1, -1)]; t0 = z - s * .009; t1 = z - s * .001
            patch([([(*u[0], t1), (*u[1], t1), (*v[1], t1), (*v[0], t1)], (0, 0, s))] + [([(*u[i], t0), (*v[i], t0), (*v[i], t1), (*u[i], t1)], (n[0] * m, n[1] * m, 0)) for i, m in ((0, 1), (1, -1))], p, 30)
        lid(-W / 2 + .025, W / 2 - .025, -H / 2 + .025, -H / 2 + .245, z, .005, M('bare', '#a4a49c'), s, .004)
        for x in (-W / 2 + .032, W / 2 - .032):
            for y in (-.60, -.30, .32, .64, .97): stud((x, y, z), (0, 0, s), .012, p, 5, .55)
        X = W / 2 - .052; lid(X - .026, X + .026, -.155, .145, z, .010, b, s, .004); grip(X, .005, .125, s, b, .058, .0085); stud((X, -.095, z + s * .010), (0, 0, s), .011, M('plain', '#171513'), 6, .35)
    hinges(W, (-.74, .02, .78))


@part
def door_board():                                                       # .88 wide: five boards, on the other side held by three ledges and a brace; holes for air
    W = .88; p, l = M('wood', '#ffffff', 'door'), M('wood', '#b4b4b4', 'door'); n = 5; w = W / n; b = M('bare', IRON); k = M('plain', '#171310')
    for s in (1, -1):
        z = s * D / 2; fs = []
        for i in range(n):
            a = -W / 2 + i * w + (.005 if i else 0); c = -W / 2 + (i + 1) * w - (.005 if i < n - 1 else 0); fs.append(([(a, -H / 2, z), (c, -H / 2, z), (c, H / 2, z), (a, H / 2, z)], (0, 0, s)))
            if i < n - 1: m = c + .005; fs += [([(c, -H / 2, z), (m, -H / 2, z - s * .008), (m, H / 2, z - s * .008), (c, H / 2, z)], (1, 0, s)), ([(m, -H / 2, z - s * .008), (m + .005, -H / 2, z), (m + .005, H / 2, z), (m, H / 2, z - s * .008)], (-1, 0, s))]
        patch(fs, p, 20); handle(W / 2 - .060, s, b)
        for i in (1, 2, 3): x = -W / 2 + (i + .5) * w; patch([([(x + .020 * cos(t), .80 + .020 * sin(t), z + s * .0015) for t in span(0, TAU, 7)[:-1]], (0, 0, s))], k)
        lid(-W / 2 + .02, W / 2 - .02, -H / 2 + .02, -H / 2 + .16, z, .003, M('bare', '#9c9a90'), s, .003)
    patch([([(x, -H / 2, -D / 2), (x, -H / 2, D / 2), (x, H / 2, D / 2), (x, H / 2, -D / 2)], (x, 0, 0)) for x in (-W / 2, W / 2)] + [([(-W / 2, y, -D / 2), (W / 2, y, -D / 2), (W / 2, y, D / 2), (-W / 2, y, D / 2)], (0, y, 0)) for y in (-H / 2, H / 2)], p)
    z = -D / 2
    for y in (-.72, .16, .58): lid(-W / 2 + .05, W / 2 - .05 - (.10 if y == .16 else 0), y - .055, y + .055, z, .018, l, -1, .005)
    a, c = (-W / 2 + .10, -.66), (W / 2 - .17, .10); d = unit(v3((c[0] - a[0], c[1] - a[1], 0))); m = (-d[1] * .045, d[0] * .045); q = [(a[0] + m[0], a[1] + m[1]), (a[0] - m[0], a[1] - m[1]), (c[0] - m[0], c[1] - m[1]), (c[0] + m[0], c[1] + m[1])]; t = z - .016
    patch([([(*v, t) for v in q], (0, 0, -1)), ([(*q[0], z), (*q[3], z), (*q[3], t), (*q[0], t)], (m[0], m[1], 0)), ([(*q[1], z), (*q[2], z), (*q[2], t), (*q[1], t)], (-m[0], -m[1], 0))], l, 30); hinges(W, (-.72, .58))


# ------------------------------------------------------------------ the winch. x across, y 0 the ground (base), the foot of a cheek (cheek), the axle (drum)
@part
def winch_base():                                                       # .5 x .1 x .5
    k, p = M('steel', '#4b4843'), M('steel', '#6a675f'); crate(-.225, .225, 0, .076, -.225, .225, k, 'LRFK'); crate(-.25, .25, .076, .100, -.25, .25, p, 'LRFKTB', 30)
    for x in (-.222, .222):
        for z in (-.205, .205): cyl(.021, .004, (x, .102, z), M('bare', WORN), seg=6, r=0); stud((x, .104, z), (0, 1, 0), .015, M('bare', '#8a867b'), 6, 1.)
@part
def winch_cheek():                                                      # .05 x .62 x .3, the right one: a plate cut round the axle, a foot, a rib, the bearing
    c = M('steel', '#ffffff', 'paint'); d = M('steel', '#d5d5d5', 'paint'); a = [(.150, 0), (.150, .055), (.118, .36), (.118, .50), (.075, .585), (0, .615)]; o = a + [(-z, y) for z, y in a[-2::-1]]; t = .008
    patch([([(s * t, y, z) for z, y in o], (s, 0, 0)) for s in (-1, 1)], c); patch([([(-t, p[1], p[0]), (t, p[1], p[0]), (t, q[1], q[0]), (-t, q[1], q[0])], (0, -(q[0] - p[0]), q[1] - p[1])) for p, q in zip(o, o[1:])], c, 50)
    crate(t, .026, 0, .012, -.150, .150, c, 'RTFK'); crate(t, .022, .012, .40, -.007, .007, d, 'RFK'); cyl(.040, .020, (t + .009, .45, 0), d, 'x', seg=9, r=0); cyl(.017, .012, (t + .021, .45, 0), M('bare', WORN), 'x', seg=6, r=0)
    for z in (-.100, .100): stud((.018, .012, z), (0, 1, 0), .011, M('bare', WORN), 5, 1.)
@part
def winch_drum():                                                       # steel rope on a drum, a flange on both sides
    i = M('steel', '#55524b')
    for x in (-.158, .096): lathe([(.030, x - .006), (.130, x - .006), (.134, x), (.130, x + .006), (.060, x + .006)], (0, 0, 0), i, 'x', seg=12)
    n, a, b = 5, -.150, .088; d = (b - a) / n; P = [(.090, a)]
    for k in range(n): P += [(.103, a + (k + .5) * d), (.090, a + (k + 1) * d)]
    lathe(P, (0, 0, 0), M('bare', '#77756d'), 'x', seg=9, smooth_=70); cyl(.022, .36, (0, 0, 0), M('bare', '#8a867b'), 'x', seg=7, r=0)
@part
def winch_gear():                                                       # the wheel the pawl falls into, and the pawl (x 0 the middle of the wheel)
    i = M('steel', '#6d6a61'); n = 12; o = []; t = .010
    for k in range(n): a = k / n * TAU; s = TAU / n; o += [(.118, a), (.143, a + s * .30), (.143, a + s * .62)]
    c = [(r * cos(a), r * sin(a)) for r, a in o]; C = [(.060 * cos(a), .060 * sin(a)) for _, a in o[::3]]; m = len(c); F = []
    for s in (-1, 1):
        for k in range(n): q = [c[3 * k], c[3 * k + 1], c[3 * k + 2], c[(3 * k + 3) % m], C[(k + 1) % n], C[k]]; F.append(([(s * t, y, z) for z, y in q], (s, 0, 0)))
    patch(F, i); patch([([(-t, p[1], p[0]), (t, p[1], p[0]), (t, q[1], q[0]), (-t, q[1], q[0])], (0, p[1] + q[1], p[0] + q[0])) for p, q in zip(c, c[1:] + c[:1])], i, 30); cyl(.060, .030, (0, 0, 0), i, 'x', seg=9, r=0)
    b = M('steel', '#a33a26'); sweep([(0, .035, -.205), (0, .075, -.155), (0, .098, -.108)], [(-.007, -.010), (.007, -.010), (.007, .010), (-.007, .010)], b, out=(1, 0, 0))
@part
def winch_brake():                                                      # the brake's lever on the left cheek: x 0 the outer face of the plate, y 0 the foot of the cheek
    i = M('bare', IRON); cyl(.020, .034, (-.016, .20, .085), i, 'x', seg=7, r=0); sweep([(-.024, .17, .078), (-.024, .30, .105), (-.030, .50, .165), (-.030, .60, .190)], [(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], i, out=(1, 0, 0)); rod((-.030, .590, .1865), (-.030, .700, .214), .016, M('plastic', '#8a2c1f'), seg=6)
@part
def winch_crank():                                                      # turns about x: a hub, a flat arm, a wooden grip that stands out to +x at y .3
    i = M('bare', '#6c6d66'); cyl(.028, .080, (0, 0, 0), i, 'x', seg=8, r=0); sweep([(0, -.045, 0), (0, .322, 0)], [(-.008, -.022), (.008, -.022), (.008, .022), (-.008, .022)], i, out=(1, 0, 0)); cyl(.009, .215, (.105, .3, 0), i, 'x', seg=5, r=0); lathe([(.019, .014), (.0285, .050), (.0285, .150), (.022, .172), (.027, .190), (0, .200)], (0, .3, 0), M('wood', '#9a6f45'), 'x', seg=8, smooth_=60)


# ------------------------------------------------------------------ hooks
def bow(k, y, mat, seg=6):
    """a hook whose load hangs under x 0: y the top of its shank, k its size (1: the bow is 9 cm wide)"""
    R = .044 * k; cy = y - .125 * k; P = [(0, y, .78), (0, y - .035 * k, .82), (-.020 * k, y - .066 * k, .95)] + [(R * 1.02 * cos(a), cy + R * sin(a), r) for a, r in zip([math.radians(v) for v in (158, 196, 234, 272, 310, 348)], (1.1, 1.25, 1.38, 1.38, 1.2, .95))] + [(.052 * k, cy + .028 * k, .62), (.066 * k, cy + .050 * k, .34)]
    return tube([(x, v, 0) for x, v, _ in P], .0135 * k, mat, seg=seg, res=1, radii=[r for _, _, r in P])
@part
def winchhook():                                                        # .1 x .24 x .06 round its middle; the rope holds it at y .11
    i, w = M('bare', '#9b9c96'), M('bare', '#b9b7ab'); ring(.017, .0055, (0, .108, 0), w, 'z', seg=9, n=4); cyl(.016, .034, (0, .078, 0), M('steel', '#c08a2a'), seg=8, r=0); bow(1.0, .064, i); rod((-.004, .020, 0), (.046, -.022, 0), .0045, w, seg=4)
DROP, PITCH = 1.7, .1
def chain(n, mat, r=.0085, hx=.021, hy=.0595):
    """n links from y 0 down, every other one turned: six sides, three edges, shaded round"""
    loop = [(0, hy), (hx, hy * .55), (hx, -hy * .55), (0, -hy), (-hx, -hy * .55), (-hx, hy * .55)]; sec = [(1, 0), (-.5, .87), (-.5, -.87)]
    for k in range(n):
        y = -(k + .5) * PITCH; turn_ = (lambda v: (v[2], v[1] + y, v[0])) if k % 2 else (lambda v: (v[0], v[1] + y, v[2])); P, N = [], []; fs = []
        for x, v in loop:
            o = unit(v3((x / hx, v / hy * (.45 if x else 1), 0))); P.append([(x + o[0] * r * a, v + o[1] * r * a, r * q) for a, q in sec]); N.append([(o[0] * a, o[1] * a, q) for a, q in sec])
        for j in range(6):
            i = (j + 1) % 6
            for e in range(3): g_ = (e + 1) % 3; m = [N[j][e][c] + N[i][e][c] + N[i][g_][c] + N[j][g_][c] for c in range(3)]; t = turn_(m); fs.append(([turn_(v) for v in (P[j][e], P[i][e], P[i][g_], P[j][g_])], (t[0], t[1] - y, t[2])))
        patch(fs, mat, 180)
@part
def hook():                                                             # y 0 where it hangs, 1.7 of chain, a block with a wheel between two plates, the hook: one piece, the game stretches the chain if it has to
    y_, b, t = M('steel', '#c08a2a'), M('bare', WORN), -DROP; chain(17, M('bare', '#70716a')); o = [(-.030, t + .052), (-.056, t + .020), (-.056, t - .060), (-.030, t - .100), (.030, t - .100), (.056, t - .060), (.056, t + .020), (.030, t + .052)]
    for s in (1, -1): z0, z1 = s * .026, s * .036; patch([([(x, v, z1) for x, v in o], (0, 0, s)), ([(x, v, z0) for x, v in o], (0, 0, -s))] + [([(*a, z0), (*c, z0), (*c, z1), (*a, z1)], (a[0] + c[0], a[1] + c[1] - 2 * (t - .024), 0)) for a, c in zip(o, o[1:] + o[:1])], y_, 30); stud((0, t - .012, z1), (0, 0, s), .017, b, 6, .6); stud((0, t - .078, z1), (0, 0, s), .010, b, 5, .6)
    cyl(.044, .040, (0, t - .012, 0), M('steel', '#4a4740'), 'z', seg=12, r=0); cyl(.024, .030, (0, t - .108, 0), b, seg=8, r=0); bow(1.35, t - .115, M('bare', '#7c7d76')); rod((-.004, t - .175, 0), (.064, t - .232, 0), .0055, b, seg=4)
@part
def hook_eye():                                                         # what it hangs on: y 0 that point, the ceiling at .15
    i = M('steel', '#5d5a52'); crate(-.13, .13, .132, .152, -.08, .08, i, 'LRFKB'); crate(-.009, .009, .010, .134, -.052, .052, i, 'LRFKB')
    for x in (-.1, .1):
        for z in (-.05, .05): stud((x, .132, z), (0, -1, 0), .012, M('bare', WORN), 5, .8)
    ring(.022, .007, (0, -.004, 0), M('bare', '#8f9088'), 'z', seg=8, n=4)


K.clash = lambda id: None                                                # that test is for cars
run('workfit')
