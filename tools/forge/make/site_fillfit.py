"""What hands use at a filling station: pumps, door leaves, the frames round doors and windows, the air machine, the awning (src/art/filling/fittings.js and src/art/pumps.js put them up)

Walls break here, so a frame is four pieces: posts, head, sill, mullions, each modelled 1 m long, stretched by the game, gone with the piece of wall it is fixed to.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
DARK, IRON, WORN, INK, CHROME_, ALU = '#35322e', '#8d8f88', '#a3a29a', '#26221e', '#d2d4cf', '#a6aaa5'


# ------------------------------------------------------------------ surfaces made of few faces (the same as in site_depotfit.py)
# ------------------------------------------------------------------ surfaces made of few faces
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


def round_hole(w, h, sec, up, flat=None, shut=False):
    """A profile [(a, z), ...] led round an opening w x h that stands on y 0, mitred: a is how far outside the edge of the hole. shut: along the sill as well"""
    c = lambda s, t, a, z: (s * (w / 2 + a), h + a if t else -a if shut else 0, z); U, L = [], []
    for (a0, z0), (a1, z1) in zip(sec, sec[1:]):
        n, m = z1 - z0, a0 - a1
        for s in (-1, 1): U.append(([c(s, 0, a0, z0), c(s, 1, a0, z0), c(s, 1, a1, z1), c(s, 0, a1, z1)], (s * n, 0, m)))
        L.append(([c(-1, 1, a0, z0), c(1, 1, a0, z0), c(1, 1, a1, z1), c(-1, 1, a1, z1)], (0, n, m)))
        if shut: L.append(([c(-1, 0, a0, z0), c(1, 0, a0, z0), c(1, 0, a1, z1), c(-1, 0, a1, z1)], (0, -n, m)))
    if flat: patch(U, up); patch(L, flat)
    else: patch(U + L, up)


def stud(p, n, rad, mat, k=6, high=.35):
    """the head of a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    N = [unit(n + (q - p) / rad * .9) for q in c]; K._raw([t] + c, [n] + N, [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)


# ------------------------------------------------------------------ doors: origin in the middle of the leaf, hinge at -x, both faces
W, H, D = .88, 2.02, .044
def dish(f, z, s, steps, mat, floor=True):
    """a field pressed into a face that looks to s: steps [(how far inwards, how deep), ...]"""
    x0, x1, y0, y1 = f; q = [(0, 0)] + steps; F = []; c = lambda i, d: [(x0 + i, y0 + i, z - s * d), (x1 - i, y0 + i, z - s * d), (x1 - i, y1 - i, z - s * d), (x0 + i, y1 - i, z - s * d)]
    for (i0, d0), (i1, d1) in zip(q, q[1:]):
        a, b = c(i0, d0), c(i1, d1); m = d1 - d0
        for k, n in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))): j = (k + 1) % 4; F.append(([a[k], a[j], b[j], b[k]], (n[0] * m, n[1] * m, s * (i1 - i0))))
    if floor: F.append((c(*q[-1]), (0, 0, s)))
    patch(F, mat)


# ------------------------------------------------------------------ round shapes
def section(w, d, r, n=2):
    """a rectangle with round corners, seen from above: (x, z), from +x to +z to -x to -z. Its quad n -> n + 1 is the front, 2n + 1 the left side, 3n + 2 the back, 4n + 3 the right side"""
    return [(sx * (w / 2 - r) + r * cos(a), sz * (d / 2 - r) + r * sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, PI * 1.5)) for a in span(a0, a0 + PI / 2, n)]
def loft(rows, mat, n=2, skip=(), cap=True, sharp=40):
    """rows [(y, w, d, r), ...] from below to above. skip: {(row, side)} left open, for holes"""
    S = [(y, section(w, d, r, n), w) for y, w, d, r in rows]; m = 4 * n + 4; fs = []
    for k, ((y0, a, w0), (y1, b, w1)) in enumerate(zip(S, S[1:])):
        for i in range(m):
            if (k, i) in skip: continue
            j = (i + 1) % m; x, z = a[j][0] - a[i][0], a[j][1] - a[i][1]; fs.append(([(a[i][0], y0, a[i][1]), (a[j][0], y0, a[j][1]), (b[j][0], y1, b[j][1]), (b[i][0], y1, b[i][1])], (z, math.hypot(x, z) * (w0 - w1) / 2 / max(1e-4, y1 - y0), -x)))
    if cap: y, c, _ = S[-1]; fs.append(([(x, y, z) for x, z in c], (0, 1, 0)))
    return patch(fs, mat, sharp)


def holed(x0, x1, y0, y1, z, holes, mat, s=1):
    """a flat field that looks to s * z, with openings [(x0, x1, y0, y1)]"""
    ys = sorted({y0, y1, *(v for h in holes for v in h[2:])}); fs = []
    for a, b in zip(ys, ys[1:]):
        c = x0
        for h in sorted(h for h in holes if h[2] <= a and h[3] >= b) + [(x1, x1, 0, 0)]:
            if h[0] - c > 1e-6: fs.append(([(c, a, z), (h[0], a, z), (h[0], b, z), (c, b, z)], (0, 0, s)))
            c = h[1]
    return patch(fs, mat)
def louvres(x0, x1, y0, y1, n, z, mat, s=1, out=.008):
    """slits for air: little roofs pressed out of a sheet"""
    d = (y1 - y0) / n; fs = []
    for i in range(n): y = y1 - i * d; b = y - d * .62; fs += [([(x0, y, z), (x1, y, z), (x1, b, z + s * out), (x0, b, z + s * out)], (0, .5, s))]
    patch(fs, mat, 20); patch([([(x0, y1 - i * d - d * .62, z + s * out), (x1, y1 - i * d - d * .62, z + s * out), (x1, y1 - i * d - d * .66, z), (x0, y1 - i * d - d * .66, z)], (0, -1, 0)) for i in range(n)], M('steel', '#1d1b19'), 20)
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


# ------------------------------------------------------------------ the pump: y 0 its foot, front +z. The number drums stand behind the window at y 1.37, the liquid in the niche on the right
PW, PD, PR = .58, .40, .065
WIN, NICHE = (-.20, .20, 1.235, 1.485), (.080, .205, .60, 1.02)
@part
def pump():
    p, d, k = M('steel', '#ffffff', 'body'), M('steel', '#c4c4c4', 'body'), M('steel', '#3b3833'); cream = M('steel', '#ffffff', 'cream'); f = PD / 2; X = PW / 2 - PR
    loft([(0, .62, .46, .05), (.045, .62, .46, .05), (.055, .60, .44, .045), (.055, .53, .36, .05), (.115, .53, .36, .05)], k, 1, cap=False)           # frame on the ground, the cabinet stands back on it
    loft([(.115, PW - .03, PD - .03, PR - .015), (.130, PW, PD, PR), (1.085, PW, PD, PR)], p, skip={(1, 2)}, cap=False); holed(-X, X, .130, 1.085, f, [NICHE], p)
    loft([(1.085, PW, PD, PR), (1.515, PW, PD, PR), (1.570, PW - .022, PD - .022, PR), (1.612, PW - .075, PD - .075, PR - .005), (1.632, PW - .16, PD - .16, PR - .025)], cream, skip={(0, 2)}); holed(-X, X, 1.085, 1.515, f, [WIN], cream)
    # the window: a cream face with the figures behind a dark mask
    dish(WIN, f, 1, [(0, .032)], k, False); x0, x1, y0, y1 = WIN; z = f - .032; round_(.372, .084, [(0, z), (0, z + .007), (.011, z + .007), (.011, z)], k, 1.328); dish((-.186, .186, 1.328, 1.412), z, 1, [(0, .05)], M('plain', '#141210'))
    # the niche of the glass
    dish(NICHE, f, 1, [(0, .055)], M('steel', '#b5b5b5', 'body'), False)
    # the lid of the works, in front and behind
    for s, b, t, l0 in ((1, .17, .54, 0), (-1, .17, .98, 1)):
        z = s * f; lid(-.205, .205, b, t, z, .007, d, s); louvres(-.13, .13, b + .05, b + .17, 4, z + s * .007, d, s)
        for x in (-.175, .175) if s > 0 else ():
            for y in (b + .03, t - .03): stud((x, y, z + s * .007), (0, 0, s), .008, M('bare', WORN), 5)
        stud((0, t - .05, z + s * .007), (0, 0, s), .014, M('bare', WORN), 6, .6)
    lid(-.20, .20, 1.19, 1.49, -f, .007, cream, -1); lid(-.185, .045, .865, .965, f, .006, k, 1); lid(-.185, .045, .62, .80, f, .006, k, 1); patch([([(-.165, .665, f + .008), (.025, .665, f + .008), (.025, .755, f + .008), (-.165, .755, f + .008)], (0, 0, 1))], M('plain', '#171513'))
    # the head: a round sign, white glass once
    w = M('plastic', '#e9dfc2'); patch([([(.152 * cos(a), 1.875 + .152 * sin(a), s * .058) for a in span(0, TAU, 20)[:-1]], (0, 0, s)) for s in (1, -1)], w); lathe([(.090, 1.628), (.050, 1.660), (.060, 1.728)], (0, 0, 0), cream, seg=10)
    # right: where the crank goes in. left: the boot of the nozzle, the elbow of the hose
    lathe([(.060, -.002), (.050, .012), (.024, .034)], (PW / 2, 1.04, 0), k, 'x', seg=8); boot(k)
    lathe([(.036, 0), (.019, .014), (.019, .042)], (-PW / 2, 1.2, .075), M('bare', WORN), rot=(0, 0, 90), seg=6)
    tube(smooth_line(HOSE, 14), .0135, M('plastic', '#1b1917'), seg=5, res=1)
@part
def pump_face():                                                        # what lies deep behind glass: a part of its own, or the shade of its corners makes all of it dark
    f = PD / 2; x0, x1, y0, y1 = WIN; holed(x0, x1, y0, y1, f - .032, [(-.186, .186, 1.328, 1.412)], M('plain', '#cbbf9d')); x0, x1, y0, y1 = NICHE; holed(x0, x1, y0, y1, f - .055, [], M('plain', '#bdb291'))
    for i in range(7): y = .675 + i * .045; w = .022 if i % 2 else .034; patch([([(x1 - .004 - w, y, f - .051), (x1 - .004, y, f - .051), (x1 - .004, y + .004, f - .051), (x1 - .004 - w, y + .004, f - .051)], (0, 0, 1))], M('plain', INK))
HOSE = [(-.325, 1.200, .075), (-.385, 1.196, .074), (-.418, 1.140, .070), (-.424, .90, .085), (-.424, .55, .110), (-.420, .30, .075), (-.410, .19, -.030), (-.398, .28, -.135), (-.385, .60, -.170), (-.370, .93, -.140), (-.362, 1.035, -.055), (-.360, 1.008, .040)]


def round_(w, h, sec, mat, y=0, x=0):
    """round_hole() at a height, along all four sides"""
    sec = list(sec); c = lambda s, t, a, z: (x + s * (w / 2 + a), y + (h + a if t else -a), z); U = []
    for (a0, z0), (a1, z1) in zip(sec, sec[1:]):
        n, m = z0 - z1, a1 - a0
        for s in (-1, 1): U.append(([c(s, 0, a0, z0), c(s, 1, a0, z0), c(s, 1, a1, z1), c(s, 0, a1, z1)], (s * n, 0, m)))
        for t in (0, 1): U.append(([c(-1, t, a0, z0), c(1, t, a0, z0), c(1, t, a1, z1), c(-1, t, a1, z1)], (0, (1 if t else -1) * n, m)))
    return patch(U, mat, 40)


def boot(k):                                                            # the nozzle hangs at (-.36, .92, .2), its nose down and forward: an iron plate, a saddle under it, a shoe for the nose
    x = -PW / 2 - .010; o = [(-.03, .83), (-.03, 1.03), (.01, 1.05), (.13, 1.05), (.30, .945), (.462, .775), (.468, .615), (.452, .600), (.405, .600), (.36, .66), (.12, .76), (.02, .79)]; t = .005
    patch([([(x - t, y, z) for z, y in o], (-1, 0, 0)), ([(x + t, y, z) for z, y in o], (1, 0, 0))] + [([(x - t, a[1], a[0]), (x - t, b[1], b[0]), (x + t, b[1], b[0]), (x + t, a[1], a[0])], (0, b[0] - a[0], -(b[1] - a[1]))) for a, b in zip(o, o[1:] + o[:1])], k, 30)
    u = [(x - t, .470), (-.345, .474), (-.385, .462), (-.398, .436), (-.385, .408), (-.345, .396), (x - t, .400)]; u2 = [(x - t, .458), (-.345, .461), (-.375, .453), (-.384, .436), (-.375, .418), (-.345, .410), (x - t, .412)]; lo, hi = .600, .715; F = []
    for (a, b), (c, d) in zip(zip(u, u[1:]), zip(u2, u2[1:])):
        n = (b[1] - a[1], 0, -(b[0] - a[0])); n = (n[0], 0, n[2]) if n[0] * (a[0] + .345) + n[2] * (a[1] - .435) > 0 else (-n[0], 0, -n[2])
        F += [([(a[0], lo, a[1]), (b[0], lo, b[1]), (b[0], hi, b[1]), (a[0], hi, a[1])], n), ([(c[0], lo, c[1]), (d[0], lo, d[1]), (d[0], hi, d[1]), (c[0], hi, c[1])], (-n[0], 0, -n[2])), ([(a[0], hi, a[1]), (b[0], hi, b[1]), (d[0], hi, d[1]), (c[0], hi, c[1])], (0, 1, 0))]
    F.append(([(x_, lo, z_) for x_, z_ in u], (0, -1, 0))); patch(F, k, 50)
    box((.105, .010, .035), (-.352, .858, .262), M('bare', WORN), (25, 0, 0), r=0); box((.010, .040, .035), (-.402, .876, .254), M('bare', WORN), (25, 0, 0), r=0)


@part
def pump_trim():                                                        # everything that shines: one mesh
    c = M('bare', CHROME_); f = PD / 2
    loft([(y, PW + 2 * v, PD + 2 * v, PR + v) for y, v in ((1.066, -.001), (1.084, .012), (1.102, -.001))], c, cap=False, sharp=30)
    round_(.40, .25, [(-.006, f - .004), (-.004, f + .012), (.012, f + .012), (.018, f)], c, 1.235); round_(.125, .42, [(-.004, f - .004), (-.003, f + .008), (.010, f)], c, .60, .1425)
    lathe([(.146, .064), (.172, .060), (.172, -.060), (.146, -.064)], (0, 1.875, 0), c, 'z', seg=20, smooth_=60)
    x = .1425; z = f - .020
    for a, b, s in ((.602, .645, 1), (1.018, .975, -1)): lathe([(.046, a), (.046, b), (.036, b)], (x, 0, z), c, seg=8)
    round_(.19, .09, [(.000, f + .006), (.001, f + .013), (.011, f + .006)], c, .665, -.07)


@part
def pump_glass():                                                       # one pane over the figures, one tube round the liquid
    g = M('glass', '#cfe0e0'); f = PD / 2; patch([([(-.20, 1.235, f + .004), (.20, 1.235, f + .004), (.20, 1.485, f + .004), (-.20, 1.485, f + .004)], (0, 0, 1))], g); lathe([(.040, .640), (.040, .980)], (.1425, 0, f - .020), g, seg=12)


@part
def crank():                                                            # turns about x
    i = M('bare', '#a9aaa4'); cyl(.021, .064, (.030, 0, 0), i, 'x', seg=7, r=0); sweep([(.049, -.016, 0), (.049, .145, 0)], [(-.007, -.013), (.007, -.013), (.007, .013), (-.007, .013)], i, out=(1, 0, 0)); lathe([(.010, .054), (.018, .078), (.016, .126), (.008, .136), (0, .137)], (0, .130, 0), M('plastic', '#7d2a1f'), 'x', seg=7, smooth_=60)


# ------------------------------------------------------------------ door leaves: origin in the middle, hinge at -x, both faces
H, D = 2.02, .044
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


@part
def door_shop():                                                        # .95 wide: one large pane, a bar to push, a plate for the boots
    W = .95; p, b = M('steel', '#ffffff', 'door'), M('bare', ALU); G = (-W / 2 + .078, W / 2 - .078, -H / 2 + .33, H / 2 - .082); leaf(W, [G], p, through=True); x0, x1, y0, y1 = G
    for s in (1, -1):
        z = s * D / 2; round_(x1 - x0 - .024, y1 - y0 - .024, [(.012, z), (.012, z + s * .006), (.002, z + s * .006), (-.004, s * .005)][::1], b, y0 + .012) if s > 0 else beads(G, b)
        lid(-W / 2 + .03, W / 2 - .03, -H / 2 + .03, -H / 2 + .25, z, .003, M('bare', '#b0b0a8'), s, .003)
        for x in (-W / 2 + .05, W / 2 - .05): stud((x, -H / 2 + .23, z + s * .003), (0, 0, s), .007, M('steel', DARK), 5)
        cyl(.0125, x1 - x0 + .05, (0, .02, z + s * .050), b, 'x', seg=6, r=0)
        for x in (x0 - .022, x1 + .022): crate(*((x - .016, x + .016, -.012, .052) + ((z, z + .066) if s > 0 else (z - .066, z))), b, 'LRTB' + ('F' if s > 0 else 'K'))
    grip(W / 2 - .040, .12, .40, 1, b); cyl(.017, .010, (W / 2 - .040, -.085, D / 2 + .004), M('bare', '#b09a62'), 'z', seg=8, r=0); hinges(W, (-.70, 0, .76)); crate(x0, x1, y0, y1, -.003, .003, M('glass', '#c4d6d2'), 'FK')
    X, Y, w, h, n = .145, .30, .20, .27, 4; c, i, r = M('plain', '#d8cdae'), M('plain', '#4a4338'), M('plain', '#8a3a2a'); z = .0075; L = [(0, 1, 1, h, r)]       # a card in the glass: a red field, lines of print
    def strip(a, b_, u, v, m, s=1): patch([([(X + a * w, Y + u, s * z), (X + b_ * w, Y + u, s * z), (X + b_ * w, Y + v, s * z), (X + a * w, Y + v, s * z)], (0, 0, s))], m)
    strip(0, 1, .205, h, r); strip(0, 1, 0, .018, c); strip(0, 1, 0, h, M('plain', '#cfc4a6'), -1)
    for j in range(n):
        k = .0468; y = .018 + j * k; strip(0, .10, y, y + k, c); strip(.10, .46, y, y + .016, i); strip(.46, .56, y, y + k, c); strip(.56, .90 - .08 * (j % 2), y, y + .016, i); strip(.90 - .08 * (j % 2), 1, y, y + k, c); strip(.10, .46, y + .016, y + k, c); strip(.56, .90 - .08 * (j % 2), y + .016, y + k, c)
def beads(G, m):
    with turned_(): round_(G[1] - G[0] - .024, G[3] - G[2] - .024, [(.012, D / 2), (.012, D / 2 + .006), (.002, D / 2 + .006), (-.004, .005)], m, G[2] + .012)
class turned_:
    def __enter__(s): FLIP[0] = 1
    def __exit__(s, *a): FLIP[0] = 0


@part
def door_tin():                                                         # .88 wide: sheet steel with three long ribs, slits for air below, a handle to pull
    W = .88; p, q, b = M('steel', '#ffffff', 'door'), M('steel', '#8a8a8a', 'door'), M('bare', IRON); R = [(x - .115, x + .115, -.26, .90) for x in (-.262, 0, .262)]; A = (-.24, .24, -.66, -.38); leaf(W, R + [A], p)
    for s in (1, -1):
        z = s * D / 2
        for f in R: dish(f, z, s, [(.020, -.008), (.034, -.008)], p)
        dish(A, z, s, [(.006, .014)], q); n = 5; d = (A[3] - A[2]) / n
        for i in range(n): y = A[3] - i * d; patch([([(A[0] + .004, y - .004, z - s * .012), (A[1] - .004, y - .004, z - s * .012), (A[1] - .004, y - d * .74, z + s * .007), (A[0] + .004, y - d * .74, z + s * .007)], (0, .6, s)), ([(A[0] + .004, y - d * .74, z + s * .007), (A[1] - .004, y - d * .74, z + s * .007), (A[1] - .004, y - d * .84, z + s * .002), (A[0] + .004, y - d * .84, z + s * .002)], (0, -1, 0))], p, 30)
        lid(-W / 2 + .03, W / 2 - .03, -H / 2 + .03, -H / 2 + .23, z, .003, M('bare', '#a4a49c'), s, .003); X = W / 2 - .052; lid(X - .026, X + .026, -.13, .17, z + s * .0, .012, b, s, .004); grip(X, .03, .145, s, b, .056, .0085); stud((X, -.075, z + s * .012), (0, 0, s), .010, M('plain', '#171513'), 6)
    hinges(W)


# ------------------------------------------------------------------ round the openings. Wall middle z 0, outside +.1. *_o is seen from outside, *_i from the room; 1 m long, stretched by the game
# post: the right one, x 0 the edge of the hole, +x into the wall. head: y 0 the edge, +y into the wall. Sections [(how far into the wall, z), ...] from the wall outside to the glass
def post(sec, mat, sharp=40): patch([([(a, 0, z), (b, 0, w), (b, 1, w), (a, 1, z)], (z - w and -abs(z - w) * (1 if (z > w) == (z > 0) else -1), 0, (1 if z + w > 0 else -1) * abs(a - b))) for (a, z), (b, w) in zip(sec, sec[1:])], mat, sharp)
def head(sec, mat, sharp=40): patch([([(-.5, a, z), (-.5, b, w), (.5, b, w), (.5, a, z)], (0, z - w and -abs(z - w) * (1 if (z > w) == (z > 0) else -1), (1 if z + w > 0 else -1) * abs(a - b))) for (a, z), (b, w) in zip(sec, sec[1:])], mat, sharp)
back = lambda sec, k=1.: [(a, -z * k) for a, z in sec]
SHOP = [(.024, .1), (.024, .108), (-.010, .108), (-.014, .104), (-.014, .030), (-.050, .030), (-.050, .006)]                          # the big window: a thin lining, slim bars right at the glass
LEAF = [(.040, .1), (.040, .114), (.034, .119), (-.040, .119), (-.046, .113), (-.046, 0)]                                              # round a door
aluS, paintS = lambda: M('bare', ALU), lambda: M('steel', '#ffffff', 'trim')
@part
def win_post_o(): post(SHOP, aluS())
@part
def win_post_i(): post(back(SHOP), aluS())
@part
def win_head_o(): head([(a, z + .002 if z < .05 else z) for a, z in SHOP], aluS())
@part
def win_head_i(): head(back([(a, z + .002 if z < .05 else z) for a, z in SHOP]), aluS())
def sill_(sec, mat, ends):
    patch([([(-.5, a[1], a[0]), (-.5, b[1], b[0]), (.5, b[1], b[0]), (.5, a[1], a[0])], (0, abs(b[0] - a[0]) * (-1 if a[1] < 0 and b[1] < 0 else 1), (1 if a[0] > 0 else -1) * abs(b[1] - a[1]))) for a, b in zip(sec, sec[1:])], mat, 30)
    if ends: patch([([(s * .5, y, z) for z, y in sec], (s, 0, 0)) for s in (-1, 1)], mat)
@part
def win_sill_o(): sill_([(.006, .052), (.032, .052), (.032, .024)], aluS(), False); sill_([(.030, .026), (.168, .004), (.172, -.002), (.168, -.040), (.1, -.032)], M('concrete', '#d5cfc0'), True)
@part
def win_sill_i(): sill_([(-.006, .052), (-.032, .052), (-.032, .034)], aluS(), False); sill_([(-.030, .036), (-.150, .036), (-.156, .030), (-.156, .010), (-.150, .004), (-.1, .004)], M('wood', '#9a7c58'), True)
def bar_(r, z, mat, up, w=1):
    for s in (1, -1):
        q = ([([(-r, 0, s * z), (r, 0, s * z), (r, 1, s * z), (-r, 1, s * z)], (0, 0, s))] + [([(k * r, 0, s * .006), (k * r, 0, s * z), (k * r, 1, s * z), (k * r, 1, s * .006)], (k, 0, 0)) for k in (-1, 1)]) if up else ([([(-.5, -r, s * z), (.5, -r, s * z), (.5, r, s * z), (-.5, r, s * z)], (0, 0, s))] + [([(-.5, k * r, s * .006), (-.5, k * r, s * z), (.5, k * r, s * z), (.5, k * r, s * .006)], (0, k, 0)) for k in (-1, 1)])
        patch(q, mat, 30)
@part
def mullion(): bar_(.020, .034, aluS(), True)
@part
def transom(): bar_(.016, .031, aluS(), False)
@part
def door_post_o(): post(LEAF, paintS())
@part
def door_post_i(): post(back(LEAF), paintS())
@part
def door_head_o(): head(LEAF, paintS())
@part
def door_head_i(): head(back(LEAF), paintS())
@part
def step():                                                             # worn iron underfoot
    m = M('bare', WORN); patch([([(-.5, 0, .112), (.5, 0, .112), (.5, .020, .090), (-.5, .020, .090)], (0, 1, 1)), ([(-.5, .020, .090), (.5, .020, .090), (.5, .020, -.090), (-.5, .020, -.090)], (0, 1, 0)), ([(-.5, .020, -.090), (.5, .020, -.090), (.5, .002, -.114), (-.5, .002, -.114)], (0, 1, -1))], m, 20)
@part
def bars():                                                             # before the small window: .5 x .4, y 0 its lower edge, in the thickness of the wall
    i = M('steel', '#5a564f')
    for x in (-.11, 0, .11): rod((x, .02, .072), (x, .40, .072), .008, i, seg=5)
    crate(-.235, .235, .20, .222, .068, .076, i, 'FTBK')


# ------------------------------------------------------------------ the awning over the shop window: one half, x 0 its middle, y 0 the lower edge at the wall side; tin strips in two colours
AW, AN, AO_, AH = 1.8, 9, .56, .30
@part
def awning():
    w = AW / AN; a, b = M('sheet', '#ffffff', 'one'), M('sheet', '#ffffff', 'two'); under = M('sheet', '#8f8a80'); i = M('steel', '#55524b')
    for k in range(AN):
        m = b if k % 2 else a; x0 = -AW / 2 + k * w; x1 = x0 + w; P = [(.004, AH), (AO_ - .05, .022), (AO_ - .012, -.012), (AO_, -.055)]
        fs = [([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], (0, z1 - z0, y0 - y1)) for (z0, y0), (z1, y1) in zip(P, P[1:])]; z, y = P[-1]; c = [(x0, y), (x1, y), (x1, y - .025), (x1 - w * .2, y - .047), (x0 + w * .2, y - .047), (x0, y - .025)]
        fs.append(([(X, Y, z) for X, Y in c], (0, 0, 1))); patch(fs, m, 50); patch([([(X, Y, z - .003) for X, Y in c], (0, 0, -1))], under)
    patch([([(-AW / 2, y0 - .014, z0), (AW / 2, y0 - .014, z0), (AW / 2, y1 - .014, z1), (-AW / 2, y1 - .014, z1)], (0, -1, -.5)) for (z0, y0), (z1, y1) in zip(P, P[1:])], under, 50)
    for x in (-AW / 2 + .12, AW / 2 - .12): rod((x, .02, .006), (x, .005, AO_ - .03), .009, i, seg=5); crate(x - .02, x + .02, -.03, .07, 0, .010, i, 'LRTBF')


# ------------------------------------------------------------------ air and water: box .42 x .95 x .34, y 0 the ground
@part
def air():
    a, c, k = M('steel', '#ffffff', 'body'), M('steel', '#ffffff', 'head'), M('steel', '#3f3c37'); z = .118
    loft([(0, .36, .31, .04), (.050, .36, .31, .04), (.066, .33, .28, .03), (.066, .26, .21, .05)], k, 1, cap=False); loft([(.066, .25, .20, .05), (.555, .25, .20, .05), (.585, .262, .212, .05)], a, cap=False)
    loft([(.575, .26, .21, .05), (.625, .36, .285, .07), (.640, .372, .296, .072), (.845, .372, .296, .072), (.900, .340, .264, .07), (.935, .262, .186, .06), (.948, .16, .10, .04)], c)
    f = .148; lathe([(.100, -.002), (.096, .014), (.086, .016), (.082, .009)], (0, .745, f), M('bare', CHROME_), 'z', seg=18, smooth_=40)
    lid(-.088, .088, .430, .530, .100, .006, k, 1); lid(-.075, .075, .12, .33, .100, .005, a, 1); louvres(-.05, .05, .20, .28, 3, .105, a, 1, .006); stud((0, .15, .105), (0, 0, 1), .009, M('bare', WORN), 6)
    b = M('bare', IRON); cyl(.030, .012, (-.128, .47, 0), b, 'x', seg=8, r=0); tube([(-.125, .47, 0), (-.165, .47, 0), (-.185, .462, 0), (-.190, .425, 0)], .010, b, seg=5, res=1); cyl(.006, .040, (-.160, .492, 0), b, seg=5, r=0); ring(.019, .004, (-.160, .512, 0), M('steel', '#3f6a78'), seg=7, n=3)       # the tap for water
    tube([(.120, .530, 0), (.196, .530, 0), (.204, .552, 0)], .008, b, seg=6, res=1); P, n, R = [], 10, .108       # the hook, three turns of hose on it, its end on the ground
    for i in range(3 * n + 5): t = PI / 2 - i / n * TAU; q = i / (3 * n + 4); r = R + .010 * sin(i * 1.9); P.append((.143 + .046 * q, .418 + r * 1.10 * sin(t) - .004 * (i // n), r * .95 * cos(t)))
    g = M('plastic', '#1d1b19'); tube([(.10, .600, -.03), (.150, .590, -.03), (.150, .565, -.02)] + P[1:], .0105, g, seg=4, res=1)
@part
def air_face():
    f = .148; k = M('steel', '#3f3c37'); patch([([(.085 * cos(a), .745 + .085 * sin(a), f + .010) for a in span(0, TAU, 18)[:-1]], (0, 0, 1))], M('plain', '#d9ceb0'))
    for i in range(9):
        t = math.radians(225 - i * 33.75); u, v = cos(t), sin(t); r0, r1, h = (.050 if i % 2 == 0 else .058), .070, .0028; patch([([(u * r + s * v * h, .745 + v * r - s * u * h, f + .0125) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))], (0, 0, 1))], M('plain', INK if i < 6 else '#8f2f22'))
    t = math.radians(168); u, v = cos(t), sin(t); patch([([(-u * .016 - v * .005, .745 - v * .016 + u * .005, f + .0155), (-u * .016 + v * .005, .745 - v * .016 - u * .005, f + .0155), (u * .062, .745 + v * .062, f + .0155)], (0, 0, 1))], M('plain', '#8f2f22')); cyl(.008, .010, (0, .745, f + .014), k, 'z', seg=6, r=0)
@part
def air_hose():                                                         # y 0 the ground: from the coil down and round in front
    g = M('plastic', '#1d1b19'); r = .0105; tube(smooth_line([(.190, .310, -.052), (.197, .16, -.075), (.205, .05, -.045), (.225, r, .03), (.270, r, .17), (.235, r, .32), (.080, r, .395), (-.070, r, .36), (-.120, r, .455), (-.060, r, .545)], 19), r, g, seg=4, res=1)
    tube([(-.060, .0115, .545), (-.022, .0115, .570), (.006, .014, .588)], .012, M('bare', CHROME_), seg=5, res=1); cyl(.014, .020, (.012, .016, .592), M('bare', '#b09a62'), 'x', seg=6, r=0)


K.clash = lambda id: None                                                # that test is for cars
run('fillfit')