"""What hands use in a cargo depot and what holds it: doors, frames, windows, shutters, valve, switch, the hatch of the belt and the counter (src/art/depot/fittings.js puts them up)

Frames are modelled in one size; the game moves their corners apart (fit() there), so what has a fixed width stays within CORNER of the edge.
Names of colours that end in 2 are the same paint, for wood whose grain runs across.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
DARK, IRON, WORN, BRASS, INK = '#35322e', '#8d8f88', '#a3a29a', '#b09a62', '#26221e'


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
def face(fields, mat, mat2=None, e=.004):
    """both sides of the leaf with holes left for `fields` [(x0, x1, y0, y1)], and its edges. mat2: what lies between two fields one above the other"""
    xs = sorted({-W / 2 + e, W / 2 - e, *(v for f in fields for v in f[:2])}); ys = sorted({-H / 2 + e, H / 2 - e, *(v for f in fields for v in f[2:])}); X0, X1 = min(f[0] for f in fields), max(f[1] for f in fields); A, B = [], {}
    for s in (1, -1):
        z = s * D / 2
        if mat2:                                                        # stiles from floor to top, rails between them
            for x0, x1 in ((xs[0], X0), (X1, xs[-1])): A.append(([(x0, ys[0], z), (x1, ys[0], z), (x1, ys[-1], z), (x0, ys[-1], z)], (0, 0, s)))
            for y0, y1 in zip(ys, ys[1:]):
                if not any(f[2] <= y0 and f[3] >= y1 for f in fields): B.setdefault(y0, []).append(([(X0, y0, z), (X1, y0, z), (X1, y1, z), (X0, y1, z)], (0, 0, s)))
                else:
                    for x0, x1 in zip(xs[1:-1], xs[2:-1]):
                        if not any(f[0] <= x0 and f[1] >= x1 and f[2] <= y0 and f[3] >= y1 for f in fields): A.append(([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, s)))
        else:
            for x0, x1 in ((xs[0], X0), (X1, xs[-1])): A.append(([(x0, ys[0], z), (x1, ys[0], z), (x1, ys[-1], z), (x0, ys[-1], z)], (0, 0, s)))
            for y0, y1 in zip(ys, ys[1:]):
                if not any(f[2] <= y0 and f[3] >= y1 for f in fields): A.append(([(X0, y0, z), (X1, y0, z), (X1, y1, z), (X0, y1, z)], (0, 0, s)))
        r = [(-W / 2 + e, -H / 2 + e), (W / 2 - e, -H / 2 + e), (W / 2 - e, H / 2 - e), (-W / 2 + e, H / 2 - e)]; o = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): j = (i + 1) % 4; A.append(([(*r[i], z), (*r[j], z), (*o[j], z - s * e), (*o[i], z - s * e)], (n[0], n[1], s)))
    for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): j = (i + 1) % 4; z = D / 2 - e; A.append(([(*o[i], z), (*o[j], z), (*o[j], -z), (*o[i], -z)], n))
    patch(A, mat)
    for i, y in enumerate(sorted(B)): patch(B[y], mat2(i))                # a name for every rail: the grain runs along the longest side of what has one name


def dish(f, z, s, steps, mat, floor=True):
    """a field pressed into a face that looks to s: steps [(how far inwards, how deep), ...]"""
    x0, x1, y0, y1 = f; q = [(0, 0)] + steps; F = []; c = lambda i, d: [(x0 + i, y0 + i, z - s * d), (x1 - i, y0 + i, z - s * d), (x1 - i, y1 - i, z - s * d), (x0 + i, y1 - i, z - s * d)]
    for (i0, d0), (i1, d1) in zip(q, q[1:]):
        a, b = c(i0, d0), c(i1, d1); m = d1 - d0
        for k, n in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))): j = (k + 1) % 4; F.append(([a[k], a[j], b[j], b[k]], (n[0] * m, n[1] * m, s * (i1 - i0))))
    if floor: F.append((c(*q[-1]), (0, 0, s)))
    patch(F, mat)


def kick(s, h=.2, studs=True):
    z = s * D / 2; m = M('bare', '#a4a49c'); y = -H / 2 + .03
    t = z + s * .003; q = [(-.40, y), (.40, y), (.40, y + h), (-.40, y + h)]; patch([([(*p, t) for p in q], (0, 0, s))] + [([(*q[i], z), (*q[(i + 1) % 4], z), (*q[(i + 1) % 4], t), (*q[i], t)], n) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], m, 30)
    if studs:
        for x in (-.375, .375):
            for v in (y + .025, y + h - .025): stud((x, v, t), (0, 0, s), .007, M('steel', DARK), 5)


def hinges(ys=(-.76, 0, .76)):
    for y in ys: cyl(.0095, .11, (-W / 2 + .001, y, D / 2 + .006), M('bare', '#77756e'), seg=7, r=0); crate(-W / 2 + .004, -W / 2 + .045, y - .05, y + .05, D / 2 - .001, D / 2 + .0025, M('bare', '#85837b'), 'RBTF')


@part
def door_metal():                                                       # pressed steel, two fields, a lever
    p = M('steel', '#ffffff', 'door'); up, lo = (-.33, .33, .13, .90), (-.33, .33, -.70, -.15); face([lo, up], p)
    for s in (1, -1):
        for f in (up, lo): dish(f, s * D / 2, s, [(.016, .009), (.055, .009), (.066, .005)], p)
        kick(s); lever(s)
    hinges()


@part
def door_vent():                                                        # the same with slits for air below: toilets, the plant
    p = M('steel', '#ffffff', 'door'); up, lo = (-.33, .33, .13, .90), (-.28, .28, -.68, -.32); face([lo, up], p)
    for s in (1, -1):
        dish(up, s * D / 2, s, [(.016, .009), (.055, .009), (.066, .005)], p); dish(lo, s * D / 2, s, [(.006, .016)], M('steel', '#6b6b6b', 'door')); z = s * D / 2; n = 5; d = .36 / n
        for i in range(n): y = lo[3] - i * d; patch([([(-.276, y - .004, z - s * .013), (.276, y - .004, z - s * .013), (.276, y - d * .72, z + s * .007), (-.276, y - d * .72, z + s * .007)], (0, .6, s)), ([(-.276, y - d * .72, z + s * .007), (.276, y - d * .72, z + s * .007), (.276, y - d * .80, z + s * .003), (-.276, y - d * .80, z + s * .003)], (0, -1, 0))], p, 30)
        kick(s); lever(s)
    hinges()


def lever(s):
    x, y, z = W / 2 - .07, 0, s * D / 2; m = M('bare', IRON); box((.046, .19, .007), (x, y - .03, z + s * .003), m, r=.0025); cyl(.0115, .046, (x, y, z + s * .028), m, 'z', seg=8, r=0); cyl(.017, .012, (x, y, z + s * .010), m, 'z', seg=8, r=0)
    box((.128, .020, .013), (x - .052, y, z + s * .050), m, r=.0055); stud((x, y - .075, z + s * .0066), (0, 0, s), .008, M('plain', '#171513'), 6, .02)
    for v in (.045, -.108): stud((x, y + v, z + s * .0066), (0, 0, s), .005, M('steel', DARK), 5)


@part
def door_wood():                                                        # four panels, a knob
    p, p2 = M('wood', '#ffffff', 'door'), lambda i: M('wood', '#f6f6f6', 'door%d' % (i + 2)); q = M('wood', '#ececec', 'door'); a, b = -W / 2 + .115, -.045; F = [(x0, x1, y0, y1) for x0, x1 in ((a, b), (-b, -a)) for y0, y1 in ((-.71, -.13), (.05, .88))]; face(F, p, p2)
    for s in (1, -1):
        for f in F: dish(f, s * D / 2, s, [(.012, .012), (.030, .012), (.062, .004)], q)
        kick(s, .17); x, z, m = W / 2 - .057, s * D / 2, M('bare', BRASS); box((.046, .17, .006), (x, -.045, z + s * .0025), M('bare', IRON), r=.002); lathe([(0, .056), (.018, .054), (.027, .043), (.022, .030), (.010, .021), (.013, 0)], (x, 0, z + s * .005), m, 'z' if s > 0 else '-z', seg=10, smooth_=60); stud((x, -.082, z + s * .0056), (0, 0, s), .008, M('plain', '#171513'), 6, .02)
    hinges((-.72, .72))


# ------------------------------------------------------------------ round the openings: wall middle z 0, outside +.1, standing on y 0. *_o is seen from outside, *_i from the room
class turned_:
    def __enter__(s): FLIP[0] = 1
    def __exit__(s, *a): FLIP[0] = 0
TRIM, TRIM2 = lambda s='steel', c='#e4e4e4': M(s, c, 'trim'), lambda s='wood', c='#e4e4e4': M(s, c, 'trim2')
def step(w, m): patch([([(-w / 2, 0, .112), (w / 2, 0, .112), (w / 2, .022, .088), (-w / 2, .022, .088)], (0, 1, 1)), ([(-w / 2, .022, .088), (w / 2, .022, .088), (w / 2, .022, -.088), (-w / 2, .022, -.088)], (0, 1, 0)), ([(-w / 2, .022, -.088), (w / 2, .022, -.088), (w / 2, .004, -.116), (-w / 2, .004, -.116)], (0, 1, -1))], m, 20)


@part
def steel_o(): round_hole(.98, 2.1, [(.050, .1), (.050, .114), (.044, .120), (-.039, .120), (-.045, .114), (-.045, 0)], TRIM()); step(.89, M('bare', WORN))
@part
def steel_i(): round_hole(.98, 2.1, [(-.045, 0), (-.045, -.118), (.050, -.118), (.050, -.1)], TRIM())
@part
def wood_o(): round_hole(.98, 2.1, [(.080, .1), (.080, .124), (.034, .124), (.020, .112), (-.045, .112), (-.045, 0)], TRIM('wood'), TRIM2()); step(.89, M('wood', '#7a6a55'))
@part
def wood_i(): round_hole(.98, 2.1, [(-.045, 0), (-.045, -.114), (.070, -.120), (.070, -.1)], TRIM('wood'), TRIM2())


@part
def gate_o():                                                           # angle iron round a wide opening, with bolts
    m = TRIM(); round_hole(2.6, 2.7, [(.095, .1), (.095, .112), (-.046, .112), (-.055, .103), (-.055, 0)], m)
    for s in (-1, 1):
        for y in (.35, 1.35, 2.35): stud((s * 1.345, y, .112), (0, 0, 1), .016, m, 6, .6)
@part
def gate_i(): round_hole(2.6, 2.7, [(-.055, 0), (-.055, -.108), (.06, -.108), (.06, -.1)], TRIM())
@part
def lining(): round_hole(2.1, 2.02, [(.05, -.1), (.05, -.108), (-.02, -.108), (-.02, .1)][::-1], M('steel', '#ffffff', 'trim'))


def pane(w, h, bars, beams, m, m2, deep=.045, a=.055):
    """the frame that holds the glass, seen from +z, and its glazing bars"""
    round_hole(w, h, [(0, deep), (-a + .006, deep), (-a, deep - .006), (-a, .008)], m, m2, True); V, L = [], []; x1, y0, y1, d = w / 2 - a, a, h - a, deep - .012
    for x, r in bars: V += [([(x - r, y0, d), (x + r, y0, d), (x + r, y1, d), (x - r, y1, d)], (0, 0, 1))] + [([(x + s * r, y0, .008), (x + s * r, y0, d), (x + s * r, y1, d), (x + s * r, y1, .008)], (s, 0, 0)) for s in (-1, 1)]
    for y, r in beams: L += [([(-x1, y - r, d - .002), (x1, y - r, d - .002), (x1, y + r, d - .002), (-x1, y + r, d - .002)], (0, 0, 1))] + [([(-x1, y + s * r, .008), (-x1, y + s * r, d - .002), (x1, y + s * r, d - .002), (x1, y + s * r, .008)], (0, s, 0)) for s in (-1, 1)]
    V and patch(V, m, 30); L and patch(L, m2, 30)


def sill(w, m, out=.17, over=.07, low=-.06): x = w / 2 + over; patch([([(-x, .036, .012), (x, .036, .012), (x, .004, out), (-x, .004, out)], (0, 1, .2)), ([(-x, .004, out), (x, .004, out), (x, low, out - .006), (-x, low, out - .006)], (0, 0, 1)), ([(-x, low, out - .006), (x, low, out - .006), (x, low + .012, .09), (-x, low + .012, .09)], (0, -1, 0))] + [([(s * x, .018, .09), (s * x, .004, out), (s * x, low, out - .006), (s * x, low, .09)], (s, 0, 0)) for s in (-1, 1)], m, 30)
def lintel(w, h, m, over=.14, high=.15, out=.122): x = w / 2 + over; crate(-x, x, h, h + high, .09, out, m, 'LRTFB')
def board(w, h, m): crate(-w / 2 - .05, w / 2 + .05, 0, .036, -.15, .012, m, 'LRTBK')                # the board inside
def architrave(w, h): round_hole(w, h, [(0, -.04), (0, -.116), (.065, -.116), (.065, -.1)], TRIM())


@part
def win_o():                                                            # shop front of a room, two lights and two small ones over them: 2 x 1.1 to 1.2
    pane(2, 1.15, [(0, .024)], [(.83, .016)], TRIM(), TRIM()); c = M('concrete', '#dddddd', 'trim'); sill(2, c); lintel(2, 1.15, c)
@part
def win_i():
    with turned_(): pane(2, 1.15, [(0, .024)], [(.83, .016)], TRIM(), TRIM(), .03)
    architrave(2, 1.15); board(2, 1.15, TRIM2())
@part
def high_o():                                                           # steel window high up in the hall: 1.9 x 1.05, three panes over three
    m = TRIM(); pane(1.9, 1.05, [(-.317, .014), (.317, .014)], [(.60, .012)], m, m, .03, .05); c = M('concrete', '#d4d4d4', 'trim'); crate(-1.01, 1.01, -.06, .03, .03, .16, c, 'LRTBF', zt=.15)
@part
def high_i():
    m = TRIM(); round_hole(1.9, 1.05, [(-.05, -.02), (0, -.02)], m, None, True); F = []
    for x in (-.317, .317): F.append(([(x - .014, .05, -.018), (x + .014, .05, -.018), (x + .014, 1, -.018), (x - .014, 1, -.018)], (0, 0, -1)))
    F.append(([(-.9, .588, -.016), (.9, .588, -.016), (.9, .612, -.016), (-.9, .612, -.016)], (0, 0, -1))); patch(F, m)
@part
def small_o():                                                          # at the back: 1 x .6
    pane(1, .6, [(0, .018)], [], TRIM(), TRIM()); c = M('concrete', '#dddddd', 'trim'); sill(1, c, .15, .05, -.05)
@part
def small_i():
    with turned_(): pane(1, .6, [(0, .018)], [], TRIM(), TRIM(), .03)
    architrave(1, .6)


# ------------------------------------------------------------------ roller shutters
@part
def shutter():                                                          # the curtain, 2.5 x 2.5, origin in the middle: slats that curve outwards, a heavy bar below
    w, h, n = 2.5, 2.5, 19; y0 = -h / 2 + .10; p = (h - .10) / n; P, N, I = [], [], []; m = M('bare', '#ffffff', 'slat')
    def strip(rows, back):                                              # rows: (y, z, ny, nz)
        o = len(P)
        for y, z, a, b in rows:
            l = math.hypot(a, b)
            for x in (-w / 2, w / 2): P.append((x, y, z)); N.append((0, a / l, b / l))
        for k in range(len(rows) - 1): q = o + 2 * k; I.extend([q, q + 2, q + 3, q, q + 3, q + 1] if back else [q, q + 1, q + 3, q, q + 3, q + 2])
    for i in range(n):
        y = y0 + i * p; strip([(y + p * t, -.004 + .019 * sin(PI * t), -cos(PI * t) * 1.1, 1) for t in (.0, .18, .5, .82)] + [(y + p, -.004, .5, 1)], False); strip([(y, -.006, .3, -1), (y + p * .5, .004, 0, -1), (y + p, -.006, -.3, -1)], True)
    K._raw(P, N, I, m); b = M('steel', '#5a5852'); box((w, .10, .046), (0, -h / 2 + .05, 0), b, r=.008)
    for s in (1, -1):
        for x in (-.55, .55): box((.17, .022, .022), (x, -h / 2 + .062, s * .034), M('bare', WORN), r=.006)      # grips
    crate(-.06, .06, -h / 2 + .115, -h / 2 + .225, 0, .024, M('steel', '#6b6861'), 'LRTBF'); stud((0, -h / 2 + .17, .024), (0, 0, 1), .018, M('bare', BRASS), 8, .3)                  # the lock


@part
def rail():                                                             # guides the curtain, on the right side: 1 m high, x 0 the edge of the curtain, z 0 its middle, the wall at +.1
    m = M('steel', '#ffffff', 'steel'); a, b, z, k = -.05, .055, .045, .012; q = lambda x0, z0, x1, z1, n: ([(x0, 0, z0), (x1, 0, z1), (x1, 1, z1), (x0, 1, z0)], n)
    patch([q(b, .1, b, -z, (1, 0, 0)), q(b, -z, a, -z, (0, 0, -1)), q(a, -z, a, -z + k, (-1, 0, 0)), q(a, -z + k, .01, -z + k, (0, 0, 1)), q(a, z, a, .1, (-1, 0, 0)), q(.01, z, a, z, (0, 0, -1))], m, 30)
@part
def rollbox():                                                          # the tin box the curtain rolls up in: 2.7 wide, y 0 its lower edge, the wall at z 0
    m = M('sheet', '#ffffff', 'steel'); w = 1.35; s = [(.0, 0), (.0, -.22), (.05, -.33), (.16, -.38), (.28, -.36), (.36, -.26), (.36, 0)]
    patch([([(-w, 0, 0), (w, 0, 0), (w, 0, -.22), (-w, 0, -.22)], (0, -1, 0))] + [([(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)], (0, y0 + y1 - .36, z0 + z1 + .2)) for (y0, z0), (y1, z1) in zip(s[1:], s[2:])], m, 55); e = M('steel', '#d0d0d0', 'steel')
    for t in (-1, 1): X = t * (w + .004); patch([([(X, y * 1.03 - .006, z * 1.02) for y, z in s], (t, 0, 0))], e);
    for x in (-.45, .45): patch([([(x - .02, y0 * 1.01, z0 - .004), (x + .02, y0 * 1.01, z0 - .004), (x + .02, y1 * 1.01, z1 - .004), (x - .02, y1 * 1.01, z1 - .004)], (0, y0 + y1 - .36, z0 + z1 + .2)) for (y0, z0), (y1, z1) in zip(s[1:-1], s[2:-1])], e, 55)


# ------------------------------------------------------------------ small things for hands
@part
def valve():                                                            # hand wheel, turns about z
    r, i = M('steel', '#b8382b'), M('steel', '#5c5a54'); ring(.166, .0125, (0, 0, 0), r, 'z', seg=18, n=5)
    for k in range(3): a = PI / 2 + k * TAU / 3; c, s = cos(a), sin(a); sweep([(c * .025, s * .025, -.022), (c * .10, s * .10, -.016), (c * .162, s * .162, 0)], [(-.006, -.010), (.006, -.010), (.006, .010), (-.006, .010)], r, out=(0, 0, 1), caps=False)
    cyl(.030, .030, (0, 0, -.018), r, 'z', seg=8, r=0); cyl(.013, .022, (0, 0, .006), M('bare', WORN), 'z', seg=6, r=0); cyl(.014, .05, (0, 0, -.055), M('bare', WORN), 'z', seg=5, r=0); lathe([(0, -.072), (.028, -.076), (.030, -.098), (.045, -.10), (.045, -.13)], (0, 0, 0), i, 'z', seg=8)


@part
def switch():                                                           # cast iron box, lies on the wall
    i, p = M('steel', '#6a685f'), M('plastic', '#43302a'); box((.092, .142, .020), (0, 0, .0095), i, r=.005); lathe([(0, .0325), (.030, .0325), (.036, .030), (.039, .018)], (0, 0, 0), p, 'z', seg=12, smooth_=60); crate(-.006, .006, -.016, .016, 0, .0337, M('plain', '#0e0d0c'), 'F')
    for y in (-.056, .056): stud((0, y, .0195), (0, 0, 1), .0065, M('bare', BRASS), 6)
    cyl(.013, .03, (0, .083, .014), i, seg=8, r=0)
@part
def toggle(): lathe([(.0045, 0), (.006, .018), (.0095, .031), (.007, .038), (0, .040)], (0, 0, 0), M('plastic', '#d8cba9'), 'z', seg=8, smooth_=60)


# ------------------------------------------------------------------ the hatch of the belt: x 0 its middle, y 0 the ground, the wall at z 0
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


@part
def portal():
    y, k, g = M('steel', '#ffffff', 'yellow'), M('steel', INK), M('steel', '#4a4842'); c = .016
    for s in (-1, 1):
        x0, x1 = s * 1.12 - .1, s * 1.12 + .1; p = [(x0, 0), (x0, .25 - c), (x0 + c, .25), (x1 - c, .25), (x1, .25 - c), (x1, 0)]; o = [(-1, 0, 0), (-1, 0, 1), (0, 0, 1), (1, 0, 1), (1, 0, 0)]
        hazard(p, o, .05, 1.18, lambda x, v, z: (x, v, z), y, k, .17); patch([([(a[0], 1.18, a[1]), (b[0], 1.18, b[1]), (b[0], 2.14, b[1]), (a[0], 2.14, a[1])], n) for a, b, n in zip(p, p[1:], o)], y, 30)
        crate(x0 - .035, x1 + .035, .04, .066, 0, .285, g, 'LRTF')
        for v in (x0 - .012, x1 + .012): stud((v, .066, .262), (0, 1, 0), .014, M('bare', WORN), 6, .7)
        e = s * .935; patch([([(e, .05, .012), (s * 1.02, .05, .012), (s * 1.02, 2.1, .012), (e, 2.1, .012)], (0, 0, 1)), ([(e, .05, .012), (e, 2.1, .012), (e, 2.1, -.03), (e, .05, -.03)], (-s, 0, 0))], y, 30)                # what closes the gap beside the rubber strips
    hazard([(-1.27, .25), (1.27, .25)], [(0, 0, 1)], 2.14, 2.355, lambda x, v, z: (x, v, z), y, k, .17); w = 1.27      # the lintel is a hood: the strip light of the hatch hangs in it
    patch([([(-w, 2.355, .25), (w, 2.355, .25), (w, 2.375, .23), (-w, 2.375, .23)], (0, 1, 1)), ([(-w, 2.375, .23), (w, 2.375, .23), (w, 2.375, 0), (-w, 2.375, 0)], (0, 1, 0)), ([(-w, 2.14, .25), (w, 2.14, .25), (w, 2.14, .235), (-w, 2.14, .235)], (0, -1, 0)), ([(-w, 2.14, .235), (w, 2.14, .235), (w, 2.355, .235), (-w, 2.355, .235)], (0, 0, -1)), ([(-w, 2.355, .235), (w, 2.355, .235), (w, 2.355, 0), (-w, 2.355, 0)], (0, -1, 0))] + [([(s * w, 2.14, 0), (s * w, 2.14, .25), (s * w, 2.355, .25), (s * w, 2.375, .23), (s * w, 2.375, 0)], (s, 0, 0)) for s in (-1, 1)], y, 30)
    crate(-1.02, 1.02, 1.985, 2.14, 0, .045, g, 'BF'); crate(-.99, .99, 2.375, 2.73, 0, .078, M('sheet', '#3a3732'), 'LRTF')                               # the rail of the rubber strips; the board behind DELIVERED


@part
def housing():                                                          # tin over the belt, in the hall: y 0 the floor, z 0 the front of the wall outside. Closed behind
    m, d, e = M('sheet', '#ffffff', 'tin'), M('sheet', '#4a4a48', 'tin'), M('steel', '#a8a8a8', 'tin'); z0, z1, w, h = -.2, -5.45, 1.13, 2.16
    for s in (-1, 1):
        patch([([(s * w, 0, z0), (s * w, 0, z1), (s * w, h, z1), (s * w, h, z0)], (s, 0, 0))], m); patch([([(s * 1.07, 0, z0), (s * 1.07, 0, -3.4), (s * 1.07, 2.1, -3.4), (s * 1.07, 2.1, z0)], (-s, 0, 0))], d)
        crate(*sorted((s * w, s * (w + .03))), 1.02, 1.07, -5.3, z0, e, ('R' if s > 0 else 'L') + 'TB')
    patch([([(-w, h, z0), (w, h, z0), (w, h, z1), (-w, h, z1)], (0, 1, 0)), ([(-w, 0, z1), (w, 0, z1), (w, h, z1), (-w, h, z1)], (0, 0, -1))], m); patch([([(-1.07, 2.1, z0), (1.07, 2.1, z0), (1.07, 2.1, -3.4), (-1.07, 2.1, -3.4)], (0, -1, 0))], d)
    for x0, x1 in ((-1.07, -.5), (.5, 1.07)): crate(x0, x1, 0, .34, -3.4, -.22, d, 'TF')                          # trays beside the belt
    crate(-1.03, 1.03, 0, .022, -.22, -.004, M('bare', '#77756e'), 'TF')
    for i in range(6):                                                  # ribs over it
        z = -.45 - i * .96; a, b, W2, H2 = z - .025, z + .025, w + .042, h + .042
        F = [([(x0, y0, b), (x1, y1, b), (x1, y1, a), (x0, y0, a)], n) for x0, y0, x1, y1, n in ((-W2, 0, -W2, H2, (-1, 0, 0)), (-W2, H2, W2, H2, (0, 1, 0)), (W2, H2, W2, 0, (1, 0, 0)))]
        for v, n in ((a, -1), (b, 1)): F += [([(s * w, 0, v), (s * W2, 0, v), (s * W2, H2, v), (s * w, h, v)], (0, 0, n)) for s in (-1, 1)] + [([(-w, h, v), (-W2, H2, v), (W2, H2, v), (w, h, v)], (0, 0, n))]
        patch(F, e, 30)
    for s in (-1, 1):                                                   # the lid for whoever has to fetch something out of it
        p = lambda x, y, z: (s * (w + x), y, z); q = [(.22, -2.45), (.22, -1.65), (.92, -1.65), (.92, -2.45)]; patch([([p(.014, *c) for c in q], (s, 0, 0))] + [([p(0, *q[i]), p(0, *q[(i + 1) % 4]), p(.014, *q[(i + 1) % 4]), p(.014, *q[i])], n) for i, n in enumerate(((0, -1, 0), (0, 0, 1), (0, 1, 0), (0, 0, -1)))], M('sheet', '#ffffff', 'yellow'), 30)
        for z in (-2.25, -1.85): box((.022, .035, .09), p(.022, .84, z), M('bare', WORN), r=.004)


@part
def belt():                                                             # the end of the belt under it: 1 x .5, z -.2 to -3.2
    r, e, g = M('plastic', '#3d3935'), M('steel', '#5a5852'), M('plastic', '#4c4741'); top, a = .5, .44; n = [(top, -3.2), (top, -.27), (.48, -.222), (.435, -.204), (.39, -.225), (.37, -.27)]
    patch([([(-a, y0, z0), (a, y0, z0), (a, y1, z1), (-a, y1, z1)], (0, y0 + y1 - .86, z0 + z1 + .56)) for (y0, z0), (y1, z1) in zip(n, n[1:])], r, 50); crate(-.5, .5, 0, .37, -3.2, -.26, M('steel', '#3f3d39'), 'F')
    for s in (-1, 1): x = sorted((s * .5, s * a)); crate(*x, 0, .515, -3.2, -.2, e, 'LRTF')
    for i in range(6): z = -.45 - i * .3; patch([([(-a, top, z + .02), (a, top, z + .02), (a, top + .014, z), (-a, top + .014, z)], (0, 1, 1)), ([(-a, top, z - .02), (a, top, z - .02), (a, top + .014, z), (-a, top + .014, z)], (0, 1, -1))], g, 30)


@part
def counter():                                                          # shelf outside the window of the canteen: x 0 its middle, y 0 its lower side, z 0 the wall
    a, b = M('wood', '#8a6a47'), M('wood', '#7f6040'); i = M('steel', '#4a4842'); box((2.2, .045, .172), (0, .024, .105), a, r=.007); box((2.2, .045, .164), (0, .024, .277), b, r=.007)
    for x in (-.8, .8):
        sweep([(x, -.30, .012), (x, -.004, .012), (x, -.004, .33)], [(-.006, -.018), (.006, -.018), (.006, .018), (-.006, .018)], i, out=(0, 0, 1)); sweep([(x, -.27, .014), (x, -.16, .055), (x, -.02, .29)], [(-.006, -.010), (.006, -.010), (.006, .010), (-.006, .010)], i, out=(0, 0, 1), caps=False)
        for y in (-.27, -.08): stud((x, y, .018), (0, 0, 1), .009, M('bare', WORN), 6, .6)


K.clash = lambda id: None                                                # that test is for cars
run('depotfit')
