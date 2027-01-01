"""What one opens, draws or looks through in the motel: frames, sliding windows, doors with a lozenge, curtains, blinds, shower curtain, switch (src/art/motel/fittings.js puts them up)

Walls break here, so a frame is posts, cap, soffit and sill, each gone with the piece of wall it is fixed to; the sash goes with the glass, curtains and blinds with the wall over the window.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
DARK, IRON, WORN, BRASS, CHROME_, CREAM, INK = '#35322e', '#8d8f88', '#a3a29a', '#b8944c', '#c9cbc6', '#d9cba6', '#26221e'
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


def leaf(W, fields, mat, e=.004, through=False):
    for s in (1, -1):
        z = s * D / 2; holed(-W / 2 + e, W / 2 - e, -H / 2 + e, H / 2 - e, z, fields, mat, s); r = [(-W / 2 + e, -H / 2 + e), (W / 2 - e, -H / 2 + e), (W / 2 - e, H / 2 - e), (-W / 2 + e, H / 2 - e)]; o = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
        patch([([(*r[i], z), (*r[(i + 1) % 4], z), (*o[(i + 1) % 4], z - s * e), (*o[i], z - s * e)], (n[0], n[1], s)) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], mat)
    z = D / 2 - e; patch([([(*o[i], z), (*o[(i + 1) % 4], z), (*o[(i + 1) % 4], -z), (*o[i], -z)], n) for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)))], mat)
    if through:
        for f in fields: x0, x1, y0, y1 = f; patch([([(*a, D / 2), (*b, D / 2), (*b, -D / 2), (*a, -D / 2)], n) for a, b, n in (((x0, y0), (x1, y0), (0, 1, 0)), ((x1, y0), (x1, y1), (-1, 0, 0)), ((x1, y1), (x0, y1), (0, -1, 0)), ((x0, y1), (x0, y0), (1, 0, 0)))], mat)
def hinges(W, ys=(-.76, 0, .76)):
    for y in ys: cyl(.0095, .11, (-W / 2 + .001, y, D / 2 + .006), M('bare', '#77756e'), seg=5, r=0); crate(-W / 2 + .004, -W / 2 + .045, y - .05, y + .05, D / 2 - .001, D / 2 + .0025, M('bare', '#85837b'), 'RBTF')

def post(sec, mat, sharp=40): patch([([(a, 0, z), (b, 0, w), (b, 1, w), (a, 1, z)], (z - w and -abs(z - w) * (1 if (z > w) == (z > 0) else -1), 0, (1 if z + w > 0 else -1) * abs(a - b))) for (a, z), (b, w) in zip(sec, sec[1:])], mat, sharp)


def head(sec, mat, sharp=40): patch([([(-.5, a, z), (-.5, b, w), (.5, b, w), (.5, a, z)], (0, z - w and -abs(z - w) * (1 if (z > w) == (z > 0) else -1), (1 if z + w > 0 else -1) * abs(a - b))) for (a, z), (b, w) in zip(sec, sec[1:])], mat, sharp)


def sill_(sec, mat, ends):
    patch([([(-.5, a[1], a[0]), (-.5, b[1], b[0]), (.5, b[1], b[0]), (.5, a[1], a[0])], (0, abs(b[0] - a[0]) * (-1 if a[1] < 0 and b[1] < 0 else 1), (1 if a[0] > 0 else -1) * abs(b[1] - a[1]))) for a, b in zip(sec, sec[1:])], mat, 30)
    if ends: patch([([(s * .5, y, z) for z, y in sec], (s, 0, 0)) for s in (-1, 1)], mat)


back = lambda sec: [(a, -z) for a, z in sec]
class turned_:
    def __enter__(s): FLIP[0] = 1
    def __exit__(s, *a): FLIP[0] = 0


# ------------------------------------------------------------------ round the openings. Wall middle z 0, outside +.1; *_o is seen from outside, *_i from the room; 1 m long, stretched by the game
trim = lambda c='#ffffff': M('wood', c, 'trim')
DOOR = [(.072, .1), (.072, .114), (.062, .118), (.010, .114), (.004, .106), (-.046, .106), (-.046, 0)]                                 # flat boards, a little thinner towards the hole
WIN = [(.062, .1), (.062, .116), (.002, .113), (-.010, .104), (-.010, .036), (-.034, .036)]
CAP = [(.096, .1), (.091, .128), (.076, .128), (.070, .118), (0, .118), (0, .1)]                                                       # the board across, wider than the opening, a strip on it against the rain
def cap(sec):
    head(sec, trim('#f4f4f4')); patch([([(s * .5, a, z) for a, z in sec], (s, 0, 0)) for s in (-1, 1)], trim('#f4f4f4'))
@part
def door_post_o(): post(DOOR, trim())
@part
def door_post_i(): post(back(DOOR), trim())
@part
def door_head_o(): head(DOOR[4:], trim())
@part
def door_head_i(): head(back(DOOR[4:]), trim())
@part
def cap_o(): cap(CAP)
@part
def cap_i(): cap(back([(.080, .1), (.080, .114), (.074, .118), (0, .118), (0, .1)]))
@part
def win_post_o(): post(WIN, trim())
@part
def win_post_i(): post(back(WIN), trim())
@part
def win_head_o(): head([(a, z + .002 if z < .05 else z) for a, z in WIN[2:]], trim())
@part
def win_head_i(): head(back([(a, z + .002 if z < .05 else z) for a, z in WIN[2:]]), trim())
@part
def win_sill_o(): sill_([(.032, .037), (.034, .024), (.148, .006), (.154, 0), (.154, -.020), (.1, -.026)], trim('#f0f0f0'), True)
@part
def win_sill_i(): sill_([(-.032, .037), (-.034, .022), (-.130, .022), (-.136, .016), (-.136, 0), (-.112, -.004), (-.112, -.058), (-.1, -.062)], trim('#f0f0f0'), True)
@part
def threshold(): m = M('wood', '#8a6f50'); patch([([(-.5, 0, .104), (.5, 0, .104), (.5, .018, .076), (-.5, .018, .076)], (0, 1, 1)), ([(-.5, .018, .076), (.5, .018, .076), (.5, .018, -.076), (-.5, .018, -.076)], (0, 1, 0)), ([(-.5, .018, -.076), (.5, .018, -.076), (.5, 0, -.104), (-.5, 0, -.104)], (0, 1, -1))], m, 20)      # worn wood between two floors


# ------------------------------------------------------------------ sashes: x 0 the middle, y 0 the lower edge of the hole, the pane is z -.01 to .01
def hoop(x0, x1, y0, y1, t, out, in_, mat, edges='LRBT'):
    """a light frame round a pane: t wide, `out` before it, `in_` behind it. edges: where its outer side is seen"""
    for s, z in ((1, out), (-1, -in_)):
        o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; u = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]; F_ = []
        for k, (n, e) in enumerate((((0, -1), 'B'), ((1, 0), 'R'), ((0, 1), 'T'), ((-1, 0), 'L'))):
            j = (k + 1) % 4; F_ += [([(*o[k], z), (*o[j], z), (*u[j], z), (*u[k], z)], (0, 0, s)), ([(*u[k], s * .009), (*u[j], s * .009), (*u[j], z), (*u[k], z)], (-n[0], -n[1], 0))]
            if e in edges: F_.append(([(*o[k], s * .009), (*o[j], s * .009), (*o[j], z), (*o[k], z)], (*n, 0)))
        patch(F_, mat, 30)
def rail(x0, x1, y0, y1, z, mat):
    """a slim bar on both sides of the pane, along its longer side"""
    for s in (1, -1):
        w = s * z; long = ([([(x0, y, s * .009), (x1, y, s * .009), (x1, y, w), (x0, y, w)], (0, n, 0)) for y, n in ((y0, -1), (y1, 1))] if x1 - x0 > y1 - y0 else [([(x, y0, s * .009), (x, y1, s * .009), (x, y1, w), (x, y0, w)], (n, 0, 0)) for x, n in ((x0, -1), (x1, 1))])
        patch([([(x0, y0, w), (x1, y0, w), (x1, y1, w), (x0, y1, w)], (0, 0, s))] + long, mat, 30)
paint = lambda: M('wood', '#ffffff', 'sash')
@part
def sash_room():                                                        # 1.7 x 1.2: two halves that slide past each other, each with two slim bars
    a, h = .85 - .030, 1.2; m = paint()
    for s, out, in_ in ((-1, .034, .018), (1, .018, .034)):
        x0, x1 = (-a, .020) if s < 0 else (-.020, a); hoop(x0, x1, .030, h - .030, .040, out, in_, m, 'R' if s < 0 else 'L')
        for y in (.41, .79): rail(x0 + .040, x1 - .040, y - .009, y + .009, .016, m)
    crate(.022 - .040, .022 - .004, .56, .64, -.046, -.034, M('bare', '#a98c55'), 'LRTBK')
@part
def sash_shop():                                                        # 2 x 1.25: one wide pane between two narrow lights with bars
    a, h = .970, 1.25; m = paint(); q = .50
    hoop(-a, a, .030, h - .030, .034, .030, .030, m, '')
    for s in (-1, 1):
        rail(s * q - .022, s * q + .022, .064, h - .064, .034, m); x0, x1 = sorted((s * (q + .022), s * (a - .034)))
        for y in (.345, .625, .905): rail(x0, x1, y - .009, y + .009, .018, m)
@part
def sash_bath():                                                        # .5 x .4: hung at the top, a stay with holes to hold it open
    m = paint(); hoop(-.220, .220, .030, .370, .034, .028, .028, m, ''); b = M('bare', '#a98c55'); crate(-.014, .014, .040, .060, -.050, -.028, b, 'LRTBK'); crate(-.006, .006, .052, .155, -.056, -.050, b, 'LRTK')


# ------------------------------------------------------------------ cloth
def drape(w, rows, n, amp, seed, mats, tear=None, flare=.0, top=None):
    """a curtain, x 0 its middle, y 0 its foot, seen from both sides. rows: heights from below; mats: one for each row between them; n: folds; amp(t): how deep they are; tear: {column: how much is missing below}; top: {column: how far it sags}"""
    r = lambda i: (math.sin(i * 12.9898 + seed * 78.233) * 43758.5453) % 1; m = 2 * n; u = [0]
    for i in range(m): u.append(u[-1] + .75 + .5 * r(i))
    u = [v / u[-1] - .5 for v in u]; h = rows[-1]; P = []
    for k, y in enumerate(rows):
        t = y / h; P.append([(u[i] * w * (1 + flare * (1 - t)) + .012 * (1 - t) * math.sin(i * 2.1 + seed), max(y, (tear or {}).get(i, 0) + .012 * k if i in (tear or {}) and k < 3 else 0) - ((top or {}).get(i, 0) if k == len(rows) - 1 else 0), (1 if i % 2 else -1) * amp(t) * (.7 + .6 * r(i + 40))) for i in range(m + 1)])
    for s in (1, -1):
        for k in range(len(rows) - 1): patch([([(x, y, z + s * .0015) for x, y, z in (P[k][i], P[k][i + 1], P[k + 1][i + 1], P[k + 1][i])], (0, 0, s)) for i in range(m)], mats[k], 180)
cloth = lambda c='#ffffff': M('plastic', c, 'cloth')
band = lambda: M('plastic', '#cbbd98')
ROWS = [0, .085, .205, 1.45]
@part
def curtain(): drape(.50, ROWS, 5, lambda t: .032 - .014 * t, 3, [cloth(), band(), cloth('#ffffff')], {3: .05, 4: .15, 5: .04}, .06, {6: .035, 7: .050, 8: .020})      # the left one: a tear in the hem, a ring too few
@part
def curtain_r(): drape(.50, ROWS, 5, lambda t: .032 - .014 * t, 8, [cloth(), band(), cloth('#ffffff')], {7: .03}, .05)
@part
def curtain_wide(): drape(1.02, ROWS, 9, lambda t: .026 - .010 * t, 5, [cloth(), band(), cloth('#ffffff')], {2: .03, 12: .07, 13: .02}, -.03, {12: .045, 13: .030})
def loop(x, y, z, rad, l, mat, n=5):
    """a ring round a rod, seen from outside only"""
    a = [(rad * cos(t), rad * sin(t)) for t in span(0, TAU, n + 1)]; patch([([(x - l, y + p[0], z + p[1]), (x + l, y + p[0], z + p[1]), (x + l, y + q[0], z + q[1]), (x - l, y + q[0], z + q[1])], (0, p[0] + q[0], p[1] + q[1])) for p, q in zip(a, a[1:])], mat, 80)
@part
def rod_curtain():                                                      # 2.3 long, y 0 its middle, z 0 the wall behind it, .07 before it: two arms, a knob at both ends
    b = M('bare', '#a98c55'); cyl(.0095, 2.3, (0, 0, .070), b, 'x', seg=6, r=0)
    for s in (-1, 1): lathe([(.010, 0), (.023, .016), (0, .038)], (s * 1.15, 0, .070), b, rot=(0, 0, -90 * s), seg=6, smooth_=70); crate(s * .78 - .008, s * .78 + .008, -.012, .012, 0, .064, b, 'LRB'); crate(s * .78 - .014, s * .78 + .014, -.034, .030, 0, .006, b, 'LRTBF')
@part
def rings():                                                            # four for one curtain, x 0 its middle
    for x in (-.215, -.075, .060, .210): loop(x, -.004, .070, .020, .0035, M('bare', '#a98c55'), 4)
@part
def blind():                                                            # .93 wide, y 0 the top: half down, its cord slipped on the right
    w, n, p, d = .93, 15, .043, .023; c, c2 = M('plastic', '#cfc3a2'), M('plastic', '#b3a583'); crate(-w / 2, w / 2, -.034, 0, -.026, .026, M('steel', '#cfc3a2'), 'LRBFK')
    Y = lambda x, i: -.050 - i * p * (1 - .24 * (x / w + .5) - (.10 if i > 8 else 0) * (x / w + .5)); F_ = {1: [], -1: []}; G_ = {1: [], -1: []}
    for i in range(n):
        x0, x1 = -w / 2 + .004 * (i % 3), w / 2 - .005 * (i % 2); t = .016; l = [(x0, x1, 0, 0)]
        if i == 6: l = [(x0, .10, 0, 0), (.10, .34, 0, -.030)]          # one is broken
        for a, b, ya, yb in l:
            for s in (1, -1): (G_ if i % 4 == 2 else F_)[s].append(([(a, Y(a, i) + ya - t, d), (b, Y(b, i) + yb - t, d), (b, Y(b, i) + yb + t, -d), (a, Y(a, i) + ya + t, -d)], (0, s, s)))
    for s in (1, -1): patch([([(x, y + s * .001, z) for x, y, z in q], m) for q, m in F_[s]], c, 10); patch([([(x, y + s * .001, z) for x, y, z in q], m) for q, m in G_[s]], c2, 10)
    a, b = Y(-w / 2, n), Y(w / 2, n); patch([([(-w / 2, a - .012, s * .016), (w / 2, b - .012, s * .016), (w / 2, b + .012, s * .016), (-w / 2, a + .012, s * .016)], (0, 0, s)) for s in (1, -1)] + [([(-w / 2, a + e * .012, -.016), (w / 2, b + e * .012, -.016), (w / 2, b + e * .012, .016), (-w / 2, a + e * .012, .016)], (0, e, 0)) for e in (1, -1)], c2, 30)
    for x in (-.32, .32): patch([([(x - .003, -.03, s * .0245), (x + .003, -.03, s * .0245), (x + .003, Y(x, n), s * .0245), (x - .003, Y(x, n), s * .0245)], (0, 0, s)) for s in (1, -1)], band())
@part
def blind_up():                                                         # the same pulled up: a pack of slats, its cord
    w = .93; c, c2 = M('plastic', '#cfc3a2'), M('plastic', '#b3a583'); crate(-w / 2, w / 2, -.034, 0, -.026, .026, M('steel', '#cfc3a2'), 'LRBFK')
    for i in range(4): crate(-w / 2 + .004 * (i % 2), w / 2 - .005 * (i % 2), -.056 - i * .020 + .004, -.040 - i * .020, -.024, .024, c2 if i % 2 else c, 'LRBFK', 20)
    rod((w / 2 - .07, -.03, -.029), (w / 2 - .066, -.62, -.029), .0028, band(), seg=3); lathe([(.003, 0), (.009, -.028), (0, -.032)], (w / 2 - .066, -.61, -.029), M('plastic', '#8d3b2a'), seg=5)


# ------------------------------------------------------------------ the shower: x 0 the side wall, z 0 the back wall, +x into the room, y 0 the rail
CX, CZ = .79, .95
@part
def rail_shower():
    c = M('bare', CHROME_); tube([(0, 0, CZ), (CX - .25, 0, CZ)] + [(CX - .25 + .25 * sin(t), 0, CZ - .25 + .25 * cos(t)) for t in span(0, PI / 2, 4)[1:]] + [(CX, 0, 0)], .0105, c, seg=5, res=1)
    stud((0, 0, CZ), (1, 0, 0), .032, c, 9, .9); stud((CX, 0, 0), (0, 0, 1), .032, c, 9, .9)
    for x in (.085, .190, .300, .410): loop(x, -.006, CZ, .020, .003, c, 4)
@part
def curtain_shower(): w = lambda c: M('plastic', c, 'cloth'); drape(.42, [0, .30, 1.80], 6, lambda t: .030 - .012 * t, 11, [w('#c9b795'), w('#ffffff')], {2: .03, 8: .10, 9: .02}, .10, {4: .05, 5: .03})      # oilcloth, yellow at the foot


# ------------------------------------------------------------------ door leaves: origin in the middle, hinge at -x, both faces
def knob(x, s, y=0, china=False, shaft=True):                                # a rose, a knob, a plate with the key hole
    z = s * D / 2; b = M('bare', BRASS); lathe([(0, .059), (.018, .056), (.0265, .043), (.010, .021), (.012, .005), (.028, 0)], (x, y, z), M('tile', '#e6decb') if china else b, 'z' if s > 0 else '-z', seg=8, smooth_=60)
    if shaft: lid(x - .013, x + .013, y - .098, y - .046, z, .004, b, s, .003); patch([([(x + u, y - .072 + v, z + s * .0052) for u, v in ((-.0035, -.012), (.0035, -.012), (.0025, .002), (.005, .009), (0, .014), (-.005, .009), (-.0025, .002))], (0, 0, s))], M('plain', '#0e0d0c'))
def kick(W, s, h=.18, c='#a8976c'): z = s * D / 2; lid(-W / 2 + .03, W / 2 - .03, -H / 2 + .025, -H / 2 + .025 + h, z, .003, M('bare', c), s, .003)
def lozenge(x, y, a, b, t, z, s, hi, mat, lo=0.):
    """four strips round a lozenge that is a to the side and b up, t wide, hi high"""
    l = math.hypot(a, b); c = lambda d: [(x + (a - d * l / b) * u, y + (b - d * l / a) * v) for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))]; o, p, q, r = c(0), c(.004), c(t - .004), c(t); F_ = []
    for i in range(4):
        j = (i + 1) % 4; n = (o[i][0] + o[j][0] - 2 * x, o[i][1] + o[j][1] - 2 * y); n = (n[0] * b * b, n[1] * a * a)
        F_ += [([(*o[i], z), (*o[j], z), (*p[j], z + s * hi), (*p[i], z + s * hi)], (*n, 0)), ([(*p[i], z + s * hi), (*p[j], z + s * hi), (*q[j], z + s * hi), (*q[i], z + s * hi)], (0, 0, s)), ([(*q[i], z + s * hi), (*q[j], z + s * hi), (*r[j], z + s * lo), (*r[i], z + s * lo)], (-n[0], -n[1], 0))]
    patch(F_, mat, 30); return r
@part
def door_room():                                                        # a smooth door of 1962: a window like a playing card's diamond, a long one of wood under it, brass
    W = .88; p, l, b = M('wood', '#ffffff', 'door'), M('wood', '#e3d7b6'), M('bare', BRASS); leaf(W, [], p)
    for s in (1, -1):
        z = s * D / 2; r = lozenge(0, .535, .135, .200, .024, z, s, .012, l, .002); patch([([(*q, z + s * .002) for q in r], (0, 0, s))], M('plastic', '#4f4a33')); (rx, ry), (tx, ty) = r[0], r[1]
        patch([([(rx * .1, .535 + .09, z + s * .0035), (rx * .30, .535 + .075, z + s * .0035), (-rx * .35, .535 - .055, z + s * .0035), (-rx * .52, .535 - .035, z + s * .0035)], (0, 0, s))], M('plastic', '#8f8a66'))      # light in the glass
        r = lozenge(0, -.235, .300, .500, .022, z, s, .009, l, .004); patch([([(*q, z + s * .004) for q in r], (0, 0, s))], M('wood', '#c6c6c6', 'door')); r = lozenge(0, -.235, .115, .192, .016, z, s, .010, l, .004)
        kick(W, s); knob(W / 2 - .062, s)
    z = -D / 2; lid(-.335, -.215, .30, .47, z, .003, M('plastic', '#d8cba9'), -1, .002)      # inside: what a night costs, and a chain
    for i, w in enumerate((.08, .055, .070, .045, .062)): y = .445 - i * .026; patch([([(-.222 - .012, y - .0045, z - .0045), (-.222 - .012 - w, y - .0045, z - .0045), (-.222 - .012 - w, y + .0045, z - .0045), (-.234, y + .0045, z - .0045)], (0, 0, -1))], M('plain', '#8a3a2a' if i == 0 else '#4a4338'))
    lid(W / 2 - .105, W / 2 - .012, .290, .318, z, .008, b, -1, .004); C = [(W / 2 - .095, .304, z - .012), (W / 2 - .101, .235, z - .010), (W / 2 - .093, .150, z - .008)]; tube(C, .0035, b, seg=3, res=1)
    hinges(W, (-.74, 0, .74))
@part
def door_inner():                                                       # five panels one over the other, a knob of white china
    W = .88; p, q = M('wood', '#ffffff', 'door'), M('wood', '#f0f0f0', 'door'); x = W / 2 - .105; n = 5; lo, hi = -H / 2 + .19, H / 2 - .105; e = .075; h = (hi - lo - (n - 1) * e) / n; G = [(-x, x, lo + i * (h + e), lo + i * (h + e) + h) for i in range(n)]; leaf(W, G, p)
    for s in (1, -1):
        for g_ in G: dish(g_, s * D / 2, s, [(.010, .011)], q)
        knob(W / 2 - .050, s, G[2][2] - .038, True); kick(W, s, .13, '#9c9788')
    z = -D / 2; b = M('bare', BRASS); y = G[4][2] - .038; lid(-.030, .030, y - .022, y + .022, z, .005, b, -1, .003)      # a hook for the towel
    for u in (-.016, .016): tube([(u, y, z - .004), (u * 1.3, y - .030, z - .030), (u * 1.9, y - .010, z - .052)], .0045, b, seg=4, res=1)
    hinges(W, (-.76, .76))
@part
def door_glass():                                                       # .9 wide: one pane with cut corners, three strips of chrome under it, a wide handle outside, a plate to push inside
    W = .90; p, c = M('wood', '#ffffff', 'door'), M('bare', CHROME_); G = (-W / 2 + .095, W / 2 - .095, -.215, H / 2 - .095); B = (G[0], G[1], -H / 2 + .25, -.345); x0, x1, y0, y1 = G
    for s in (1, -1):
        z = s * D / 2; e = .004; holed(-W / 2 + e, W / 2 - e, -H / 2 + e, H / 2 - e, z, [G, B], p, s); o = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]; r = [(x * (1 - e / (W / 2)), y * (1 - e / (H / 2))) for x, y in o]
        patch([([(*r[i], z), (*r[(i + 1) % 4], z), (*o[(i + 1) % 4], z - s * e), (*o[i], z - s * e)], (*n, s)) for i, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0)))], p)
        K_ = .11; cut = [(x0 + K_, y0), (x1 - K_, y0), (x1, y0 + K_), (x1, y1 - K_), (x1 - K_, y1), (x0 + K_, y1), (x0, y1 - K_), (x0, y0 + K_)]; i8 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        patch([([(*i8[k], z), (*cut[2 * k], z), (*cut[2 * k - 1], z)], (0, 0, s)) for k in range(4)], p)      # the corners
        m = [((x0 + x1) / 2, (y0 + y1) / 2)] * 8; u = [(x + (.012 if x < 0 else -.012) * (1 if abs(x) > x1 - .01 or abs(x) > .2 else 0), y + (.012 if y < m[0][1] else -.012)) for x, y in cut]
        patch([f for k in range(8) for j, n in (((k + 1) % 8, (m[0][0] - cut[k][0] - cut[(k + 1) % 8][0] + m[0][0], 2 * m[0][1] - cut[k][1] - cut[(k + 1) % 8][1])),) for f in (([(*cut[k], z + s * .006), (*cut[j], z + s * .006), (*u[j], z + s * .006), (*u[k], z + s * .006)], (0, 0, s)), ([(*cut[k], z + s * .006), (*cut[j], z + s * .006), (*cut[j], z), (*cut[k], z)], (-n[0], -n[1], 0)), ([(*u[k], z + s * .006), (*u[j], z + s * .006), (*u[j], s * .004), (*u[k], s * .004)], (*n, 0)))], c, 30)
        dish(B, z, s, [(.010, .011)], M('wood', '#dcdcdc', 'door'))
        for i in range(3): y = (B[2] + B[3]) / 2 + (i - 1) * .085; crate(B[0] + .03, B[1] - .03, y - .010, y + .010, *sorted((z - s * .011, z + s * .003)), c, 'LRTB' + ('F' if s > 0 else 'K'))
        kick(W, s, .17, '#b3b3ab')
    o = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]; z = D / 2 - .004; patch([([(*o[i], z), (*o[(i + 1) % 4], z), (*o[(i + 1) % 4], -z), (*o[i], -z)], (*n, 0)) for i, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0)))], p)
    z = D / 2; y = -.280      # outside: a bar as wide as the door, bowed, on two feet
    sweep([(x0 + .01, y, z), (x0 + .05, y, z + .040), (-.15, y, z + .058), (.15, y, z + .058), (x1 - .05, y, z + .040), (x1 - .01, y, z)], [(-.017, -.0045), (.017, -.0045), (.017, .0045), (-.017, .0045)], c, out=(0, 1, 0), caps=False)
    lid(x0 + .02, x1 - .02, y - .042, y + .042, -z, .004, c, -1, .004)
    cyl(.017, .010, (W / 2 - .045, -.085, z + .004), M('bare', BRASS), 'z', seg=8, r=0); knob(W / 2 - .047, -1, .02, False, False); hinges(W, (-.74, 0, .78))
    crate(x0, x1, y0, y1, -.003, .003, M('glass', '#c4d6d2'), 'FK')
    def disc(x, y, rad, z, m, s, n=14): patch([([(x + rad * cos(a), y + rad * sin(a), z) for a in span(0, TAU, n + 1)[:-1]], (0, 0, s))], m)
    X, Y, R_ = -.20, .66, .078; disc(X, Y, R_, .0065, M('plain', '#a33a28'), 1); disc(X, Y, R_ * .84, .0085, M('plain', '#e0d3ae'), 1); disc(X, Y, R_, -.0065, M('plain', '#cfc4a6'), -1)      # a sticker: the sun over two lines
    patch([([(X + .036 * cos(a), Y + .002 + .036 * sin(a), .0105) for a in span(0, PI, 7)], (0, 0, 1))] + [([(X - w, Y - v - .006, .0105), (X + w, Y - v - .006, .0105), (X + w, Y - v + .006, .0105), (X - w, Y - v + .006, .0105)], (0, 0, 1)) for w, v in ((.048, .014), (.034, .034))], M('plain', '#c07a2c'))
@part
def door_store():                                                       # sheet steel pressed in four wide fields, slits for air at the top, a lever, a hasp
    W = .88; p, b = M('steel', '#ffffff', 'door'), M('bare', IRON); X = .345; G = [(-X, X, -.72 + i * .385, -.72 + i * .385 + .315) for i in range(4)]; A = (-.20, .20, .845, .935); leaf(W, G, p)
    for s in (1, -1):
        z = s * D / 2
        for g_ in G: dish(g_, z, s, [(.008, .012), (.030, .012), (.052, .001)], p)
        for i in range(3): y = .935 - i * .034; patch([([(-.20, y, z), (.20, y, z), (.20, y - .020, z + s * .010), (-.20, y - .020, z + s * .010)], (0, .5, s))], p); patch([([(-.20, y - .020, z + s * .010), (.20, y - .020, z + s * .010), (.20, y - .024, z + s * .0005), (-.20, y - .024, z + s * .0005)], (0, -1, 0))], M('steel', '#1d1b19'))
        lid(-W / 2 + .025, W / 2 - .025, -H / 2 + .025, -H / 2 + .235, z, .004, M('bare', '#a0a098'), s, .004)
        for x in (-.38, .38): stud((x, -H / 2 + .205, z + s * .004), (0, 0, s), .009, b, 5, .6)
        x = W / 2 - .048; lid(x - .023, x + .023, -.125, .075, z, .007, b, s, .004); cyl(.011, .030, (x, 0, z + s * .022), b, 'z', seg=5, r=0); box((.125, .021, .013), (x - .050, 0, z + s * .044), b, r=0); stud((x, -.080, z + s * .007), (0, 0, s), .008, M('plain', '#171513'), 6, .05)
    z = D / 2; lid(.30, W / 2 - .004, .160, .205, z, .010, M('bare', '#7c7a72'), 1, .004); ring(.016, .004, (.365, .175, z + .018), b, 'y', seg=7, n=3); hinges(W, (-.74, .02, .78))


# ------------------------------------------------------------------ small things: z 0 the wall
@part
def switch():                                                           # a plate of brass with a stepped edge, a ring of cream bakelite
    b = M('bare', BRASS); lid(-.040, .040, -.060, .060, 0, .0055, b, 1, .005); lathe([(0, .0120), (.018, .0125), (.024, .0095), (.026, .005)], (0, 0, 0), M('plastic', '#dccfaa'), 'z', seg=10, smooth_=50); crate(-.0055, .0055, -.015, .015, 0, .0132, M('plain', '#0e0d0c'), 'F')
    for y in (-.046, .046): stud((0, y, .0055), (0, 0, 1), .0055, M('bare', WORN), 5)
@part
def toggle(): lathe([(.0045, 0), (.006, .016), (.0098, .027), (.007, .034), (0, .036)], (0, 0, 0), M('plastic', '#3a2a22'), 'z', seg=7, smooth_=60)
@part
def bell():                                                             # beside the glass door: an oval of brass, a white button
    b = M('bare', BRASS); a = span(0, TAU, 13)[:-1]; o = [(.030 * cos(t), .046 * sin(t)) for t in a]; i = [(.024 * cos(t), .040 * sin(t)) for t in a]; patch([([(*o[k], 0), (*o[(k + 1) % 12], 0), (*i[(k + 1) % 12], .008), (*i[k], .008)], (*o[k], .01)) for k in range(12)] + [([(*q, .008) for q in i], (0, 0, 1))], b, 30); stud((0, .004, .008), (0, 0, 1), .015, M('plastic', '#e9dfc6'), 8, .6)


K.clash = lambda id: None                                                # that test is for cars
run('motelfit')