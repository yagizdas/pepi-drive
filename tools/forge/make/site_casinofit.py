"""What one opens, draws or looks through in the casino: frames, sashes with coloured lozenges, the glass door with its sun, doors of the wing, red curtains under a pelmet (src/art/casino/fittings.js puts them up)

Walls break here, so a frame is posts, cap, soffit and sill, each gone with the piece of wall it is fixed to; the sash goes with the glass, a curtain with the wall beside the window, the pelmet with the wall over it.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
BRASS, GOLD, CREAM, INK, WORN = '#b8944c', '#c79a4a', '#d9cba6', '#26221e', '#a3a29a'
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


def leaf(W, fields, mat, e=.004, through=False, H=H):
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


def pip(kind, s, n=5):
    """the outline of a card's suit, s half as high: 'heart', 'diamond', 'spade', 'club'"""
    if kind == 'diamond': return [(0, -s), (s * .72, 0), (0, s), (-s * .72, 0)]
    if kind == 'club':
        r = .46; P = [(.30, -1), (.10, -.35)]
        for cx, cy, a, b in ((.50, -.18, -2.2, 1.2), (0, .52, -.5, PI + .5), (-.50, -.18, PI - 1.2, PI + 2.2)): P += [(cx + r * cos(t), cy + r * sin(t)) for t in span(a, b, n)]
        return [(x * s, y * s) for x, y in P + [(-.10, -.35), (-.30, -1)]]
    a = [(.40 + .46 * cos(t), .42 + .46 * sin(t)) for t in span(-.45, PI - .35, n + 1)]                                  # the right half of a heart, from below to the notch
    if kind == 'heart': return [(x * s, y * s) for x, y in [(0, -1)] + a + [(0, .42)] + [(-x, y) for x, y in a[::-1]]]
    a = [(x, .16 - y * .84) for x, y in a[::-1]]; return [(x * s, y * s) for x, y in [(-.30, -1), (.30, -1), (.07, -.30)] + a + [(0, 1)] + [(-x, y) for x, y in a[::-1]] + [(-.07, -.30)]]      # a spade: that heart upside down, on a foot
def print_(P, x, y, z, s, mat, zs=None): patch([([(x + a, y + b, z) for a, b in P], (0, 0, s))], mat)


# ------------------------------------------------------------------ round the openings. Wall middle z 0, outside +.1; *_o is seen from outside, *_i from the room; 1 m long, stretched by the game
trim = lambda c='#ffffff': M('wood', c, 'trim')
DOOR = [(.084, .1), (.084, .116), (.074, .126), (.050, .126), (.044, .116), (.010, .114), (.004, .106), (-.046, .106), (-.046, 0)]      # a moulded board, a step towards the hole
MID = [(.0399, .126), (.020, .126), (.012, .116), (.004, .106), (-.046, .106), (-.046, 0)]                                            # between the two leaves: half the post
WIN = [(.074, .1), (.074, .116), (.064, .126), (.042, .126), (.034, .114), (.002, .112), (-.010, .104), (-.010, .036), (-.034, .036)]
CAP = [(.112, .1), (.106, .140), (.092, .140), (.080, .124), (.050, .120), (0, .118), (0, .1)]
def cap(sec): head(sec, trim('#f4f4f4')); patch([([(s * .5, a, z) for a, z in sec], (s, 0, 0)) for s in (-1, 1)], trim('#f4f4f4'))
@part
def door_post_o(): post(DOOR, trim())
@part
def door_post_i(): post(back(DOOR), trim())
@part
def mid_post_o(): post(MID, trim())
@part
def mid_post_i(): post(back(MID), trim())
@part
def deep_post_o(): post([(a, z + .2) for a, z in DOOR[:-1]] + [(-.046, 0)], trim())      # the doors to the wing: two walls stand back to back
@part
def deep_head_o(): head([(a, z + .2) for a, z in DOOR[6:-1]] + [(-.046, 0)], trim())
@part
def door_head_o(): head(DOOR[6:], trim())
@part
def door_head_i(): head(back(DOOR[6:]), trim())
@part
def cap_o(): cap(CAP)
@part
def cap_i(): cap(back([(.096, .1), (.092, .130), (.080, .130), (.072, .120), (0, .116), (0, .1)]))
@part
def win_post_o(): post(WIN, trim())
@part
def win_post_i(): post(back(WIN), trim())
@part
def win_head_o(): head([(a, z + .002 if z < .05 else z) for a, z in WIN[5:]], trim())
@part
def win_head_i(): head(back([(a, z + .002 if z < .05 else z) for a, z in WIN[5:]]), trim())
@part
def win_sill_o(): sill_([(.032, .037), (.034, .024), (.156, .006), (.162, 0), (.162, -.024), (.130, -.032), (.130, -.060), (.1, -.066)], trim('#f0f0f0'), True)
@part
def win_sill_i(): sill_([(-.032, .037), (-.034, .022), (-.130, .022), (-.137, .014), (-.137, 0), (-.114, -.006), (-.114, -.070), (-.1, -.074)], trim('#f0f0f0'), True)
@part
def threshold(): m = M('bare', BRASS); patch([([(-.5, 0, .306), (.5, 0, .306), (.5, .016, .284), (-.5, .016, .284)], (0, 1, 1)), ([(-.5, .016, .284), (.5, .016, .284), (.5, .016, -.084), (-.5, .016, -.084)], (0, 1, 0)), ([(-.5, .016, -.084), (.5, .016, -.084), (.5, 0, -.106), (-.5, 0, -.106)], (0, 1, -1))], m, 20)


# ------------------------------------------------------------------ sashes: x 0 the middle, y 0 the lower edge of the hole, the pane is z -.01 to .01
paint = lambda: M('wood', '#5a2c20')
def hoop(x0, x1, y0, y1, t, out, mat):
    """a light frame round a pane on both its sides: t wide, `out` before it"""
    for s in (1, -1):
        z = s * out; o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; u = [(x0 + t, y0 + t), (x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t)]; F_ = []
        for k, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))): j = (k + 1) % 4; F_ += [([(*o[k], z), (*o[j], z), (*u[j], z), (*u[k], z)], (0, 0, s)), ([(*u[k], s * .009), (*u[j], s * .009), (*u[j], z), (*u[k], z)], (-n[0], -n[1], 0))]
        patch(F_, mat, 30)
def rail(x0, x1, y0, y1, z, mat):
    """a slim bar on both sides of the pane, along its longer side"""
    for s in (1, -1):
        w = s * z; long = ([([(x0, y, s * .009), (x1, y, s * .009), (x1, y, w), (x0, y, w)], (0, n, 0)) for y, n in ((y0, -1), (y1, 1))] if x1 - x0 > y1 - y0 else [([(x, y0, s * .009), (x, y1, s * .009), (x, y1, w), (x, y0, w)], (n, 0, 0)) for x, n in ((x0, -1), (x1, 1))])
        patch([([(x0, y0, w), (x1, y0, w), (x1, y1, w), (x0, y1, w)], (0, 0, s))] + long, mat, 30)
def lozenges(x0, x1, y0, y1, n, z=.016, w=.008):
    """a row of n lozenges of coloured glass between leads"""
    d = (x1 - x0) / n; m = (y0 + y1) / 2; lead = M('bare', '#a98c55')
    for s in (1, -1):
        F_ = []
        for i in range(n):
            a = x0 + i * d; c = a + d / 2
            for (px, py), (qx, qy) in (((a, m), (c, y1)), ((c, y1), (a + d, m)), ((a + d, m), (c, y0)), ((c, y0), (a, m))): l = math.hypot(qx - px, qy - py); nx, ny = -(qy - py) / l * w, (qx - px) / l * w; F_.append(([(px + nx, py + ny, s * z), (qx + nx, qy + ny, s * z), (qx - nx, qy - ny, s * z), (px - nx, py - ny, s * z)], (0, 0, s)))
        patch(F_, lead)
    for i in range(n): a = x0 + i * d; c = a + d / 2; patch([([(a, m, e), (c, y0, e), (a + d, m, e), (c, y1, e)], (0, 0, 1)) for e in (.0125, -.0125)], M('glass', ('#d8200c', '#f09a10')[i % 2]))      # twice: one alone is too pale
def sash(w, h, n, posts, t=.038, top=.34):
    a = w / 2 - .030; m = paint(); hoop(-a, a, .030, h - .030, t, .030, m); y = h - .030 - top; rail(-a + t, a - t, y - .018, y + .018, .030, m); lozenges(-a + t, a - t, y + .018, h - .030 - t, n)
    for x in posts: rail(x - .014, x + .014, .030 + t, y - .018, .026, m)
@part
def sash_wide(): sash(2.8, 1.7, 7, (-.72, .72))
@part
def sash_mid(): sash(2.0, 1.7, 5, (-.46, .46))
@part
def sash_wing(): sash(1.2, .9, 4, (0,), .032, .20)


# ------------------------------------------------------------------ cloth: seen from the room, so the game turns it round. x 0 the edge of the window, the pane on +x; y 0 the foot; z 0 the wall, nothing of it nearer than .05
VELVET, FRINGE = '#8c231d', '#c29a4c'
@part
def curtain():                                                          # 2.83 high, gathered at 1.1 by a cord of brass colour
    R = [(0, -.42, .10, .040), (.09, -.415, .095, .040), (.82, -.37, .02, .034), (1.06, -.345, -.135, .016), (1.14, -.345, -.130, .015), (1.38, -.355, .00, .024), (1.86, -.38, .19, .030), (2.83, -.40, .34, .026)]; n = 9
    r = lambda i: (math.sin(i * 12.9898 + 41.3) * 43758.5453) % 1; u = [0]
    for i in range(n): u.append(u[-1] + .7 + .6 * r(i))
    u = [v / u[-1] for v in u]; P = [[(a + (b - a) * u[i] + .008 * math.sin(i * 2.3 + y * 2), y + (.016 * r(i + 9) if k == 0 else 0) + (-.05 * (u[i] - .5) if k in (3, 4) else 0), .098 + (1 if i % 2 else -1) * amp * (.75 + .5 * r(i + 40))) for i in range(n + 1)] for k, (y, a, b, amp) in enumerate(R)]
    mats = [M('plain', FRINGE)] + [M('plain', VELVET)] * 5 + [M('plain', VELVET)]
    for k, mt in enumerate(mats):
        patch([([P[k][i], P[k][i + 1], P[k + 1][i + 1], P[k + 1][i]], (0, 0, 1)) for i in range(n)], mt, 180)
        j = [i for i in range(n) if k > 3 and max(P[k][i + 1][0], P[k + 1][i + 1][0]) > -.02]
        if j: patch([([(x, y, z - .002) for x, y, z in (P[k][i], P[k][i + 1], P[k + 1][i + 1], P[k + 1][i])], (0, 0, -1)) for i in j], mt, 180)      # from the road
    g_ = M('plain', GOLD); tube([(-.350, 1.115, .052), (-.338, 1.108, .118), (-.240, 1.098, .134), (-.150, 1.090, .122), (-.116, 1.088, .070)], .0125, g_, seg=3, res=1)
    lathe([(0, .03), (.018, 0), (.010, -.016), (.028, -.150), (0, -.150)], (-.190, 1.075, .146), M('plain', FRINGE), seg=5, smooth_=60)
@part
def swag():                                                             # .46 wide, hangs from y 0: a board, a bow of cloth before it, a fringe
    w, n, z = .23, 5, .190; m, g_ = M('plain', VELVET), M('plain', FRINGE); b = lambda i: -.135 - .105 * (1 - (2 * i / n - 1) ** 2) ** .75; X = [-w + 2 * w * i / n for i in range(n + 1)]; Z = lambda i, k: z + (.010 if i % 2 else 0) * k
    patch([([(X[i], -.045, z), (X[i + 1], -.045, z), (X[i + 1], b(i + 1), Z(i + 1, 1)), (X[i], b(i), Z(i, 1))], (0, 0, 1)) for i in range(n)], m, 180); patch([([(X[i], b(i), Z(i, 1)), (X[i + 1], b(i + 1), Z(i + 1, 1)), (X[i + 1], b(i + 1) - .040, Z(i + 1, 1.3)), (X[i], b(i) - .040, Z(i, 1.3))], (0, 0, 1)) for i in range(n)], g_, 180)
    d = M('wood', '#5a2c20'); patch([([(-w, 0, .01), (w, 0, .01), (w, 0, z + .020), (-w, 0, z + .020)], (0, 1, 0)), ([(-w, 0, z + .020), (w, 0, z + .020), (w, -.030, z + .020), (-w, -.030, z + .020)], (0, 0, 1)), ([(-w, -.030, z + .020), (w, -.030, z + .020), (w, -.046, z + .004), (-w, -.046, z + .004)], (0, -1, 1)), ([(-w, -.046, .01), (w, -.046, .01), (w, -.046, z + .004), (-w, -.046, z + .004)], (0, -1, 0))], d, 25)
    c = M('bare', GOLD); stud((-w, -.150, z + .002), (0, 0, 1), .020, c, 4, .7)
@part
def swag_end():                                                         # closes the pelmet at +x
    d = M('wood', '#5a2c20'); patch([([(0, 0, .01), (0, 0, .210), (0, -.030, .210), (0, -.046, .194), (0, -.046, .01)], (1, 0, 0))], d); patch([([(-.002, -.046, .05), (-.002, -.046, .190), (-.002, -.135, .190), (-.002, -.135, .05)], (1, 0, 0))], M('plain', VELVET)); patch([([(-.002, -.135, .05), (-.002, -.135, .190), (-.002, -.175, .190), (-.002, -.175, .05)], (1, 0, 0))], M('plain', FRINGE))


# ------------------------------------------------------------------ door leaves: origin in the middle, hinge at -x, both faces
def knob(x, s, y=0, shaft=True):
    z = s * D / 2; b = M('bare', BRASS); lathe([(0, .059), (.018, .056), (.0265, .043), (.010, .021), (.012, .005), (.028, 0)], (x, y, z), b, 'z' if s > 0 else '-z', seg=8, smooth_=60)
    if shaft: lid(x - .020, x + .020, y - .105, y - .040, z, .004, b, s, .003); patch([([(x + u, y - .072 + v, z + s * .0055) for u, v in ((-.0035, -.012), (.0035, -.012), (.0025, .002), (.005, .009), (0, .014), (-.005, .009), (-.0025, .002))], (0, 0, s))], M('plain', '#0e0d0c'))
@part
def door_glass():                                                       # 1.06 x 2.27: a tall pane, three bars, a grip at the free edge, and below a quarter of a sun: both leaves together show half of it
    W, H = 1.06, 2.27; p, q, b = M('wood', '#7a3a28'), M('wood', '#5f1f1a'), M('bare', '#ffffff', 'door'); G = (-W / 2 + .095, W / 2 - .095, -.520, H / 2 - .105); B = (G[0], G[1], -H / 2 + .150, -.625); leaf(W, [G, B], p, H=H); x0, x1, y0, y1 = G
    patch([([(*a, D / 2), (*c, D / 2), (*c, -D / 2), (*a, -D / 2)], n) for a, c, n in (((x0, y0), (x1, y0), (0, 1, 0)), ((x1, y0), (x1, y1), (-1, 0, 0)), ((x1, y1), (x0, y1), (0, -1, 0)), ((x0, y1), (x0, y0), (1, 0, 0)))], p); crate(x0, x1, y0, y1, -.003, .003, M('glass', '#c4d6d2'), 'FK')
    for s in (1, -1):
        z = s * D / 2; e = .016
        for a, c in (((x0, y0, x1, y0 + e), 0), ((x0, y1 - e, x1, y1), 0), ((x0, y0 + e, x0 + e, y1 - e), 0), ((x1 - e, y0 + e, x1, y1 - e), 0)): lid(a[0], a[2], a[1], a[3], z - s * .004, .009, b, s, .004)      # a bead of brass round the pane
        dish(B, z, s, [(.012, .012)], q); X, Y = B[1] - .012, B[2] + .012; L, T = B[0] + .012, B[3] - .012; zz = z - s * .007; F_ = []
        hitw = lambda t: min((X - L) / max(1e-6, cos(t)), (T - Y) / max(1e-6, sin(t)))
        for i in range(7): t = (i + .5) / 7 * PI / 2; d = .052 if i % 2 == 0 else .034; r0, r1 = .135, hitw(t) * (1 if i % 2 == 0 else .80) - .02; F_.append(([(X - r0 * cos(t - d), Y + r0 * sin(t - d), zz), (X - r1 * cos(t - d * .45), Y + r1 * sin(t - d * .45), zz), (X - r1 * cos(t + d * .45), Y + r1 * sin(t + d * .45), zz), (X - r0 * cos(t + d), Y + r0 * sin(t + d), zz)], (0, 0, s)))
        F_.append(([(X, Y, zz)] + [(X - .112 * cos(t), Y + .112 * sin(t), zz) for t in span(0, PI / 2, 6)], (0, 0, s))); patch(F_, b)
        for y in (-.085, -.155, -.225): zb = z + s * .034; tube([(x0 - .030, y, zb), (x1 - .060, y, zb)], .0095, b, seg=5, res=1, smooth_=False)
        for x in (x0 - .022, x1 - .070): crate(x - .009, x + .009, -.250, -.060, *sorted((z, z + s * .026)), b, 'LRTB' + ('F' if s > 0 else 'K'))
        x = W / 2 - .046; tube([(x, -.40, z), (x, -.385, z + s * .048), (x, -.34, z + s * .058), (x, .24, z + s * .058), (x, .285, z + s * .048), (x, .30, z)], .0125, b, seg=6, res=1)
        for y in (-.40, .30): lid(x - .024, x + .024, y - .034, y + .034, z, .005, b, s, .003)
        lid(-W / 2 + .03, W / 2 - .03, -H / 2 + .020, -H / 2 + .130, z, .003, b, s, .003); print_(pip('spade', .060), x0 + .15, y1 - .16, s * .0065, s, M('plain', '#e2cf9a')); print_(pip('diamond', .060), x1 - .15, y1 - .16, s * .0065, s, M('plain', '#a8382a')); print_(pip('heart', .060), x1 - .15, y0 + .16, s * .0065, s, M('plain', '#a8382a')); print_(pip('club', .060), x0 + .15, y0 + .16, s * .0065, s, M('plain', '#e2cf9a'))
    hinges(W, (-.90, 0, .90))
@part
def door_inner():                                                       # dark wood: a lozenge in a tall field over two small ones, lines of gold, a knob
    W = .88; p, q, l = M('wood', '#ffffff', 'door'), M('wood', '#dadada', 'door'), M('wood', '#b08a45'); x = W / 2 - .110; A = (-x, x, -.16, .875); G = [A, (-x, -.030, -.845, -.33), (.030, x, -.845, -.33)]; leaf(W, G, p)
    for s in (1, -1):
        z = s * D / 2
        for g_ in G: dish(g_, z, s, [(.014, .012)], q)
        for (X, Y, a, c, t) in ((0, (A[2] + A[3]) / 2, .245, .430, .018),) + tuple(((g_[0] + g_[1]) / 2, (g_[2] + g_[3]) / 2, .095, .175, .013) for g_ in G[1:]):
            u = 1 - t / a; patch([([(X + o[0] * a, Y + o[1] * c, z - s * .006), (X + n[0] * a, Y + n[1] * c, z - s * .006), (X + n[0] * a * u, Y + n[1] * c * u, z - s * .006), (X + o[0] * a * u, Y + o[1] * c * u, z - s * .006)], (0, 0, s)) for o, n in (((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0)))], l)
        print_(pip('spade', .085), 0, (A[2] + A[3]) / 2, z - s * .006, s, l); knob(W / 2 - .055, s, -.02); lid(-W / 2 + .03, W / 2 - .03, -H / 2 + .020, -H / 2 + .145, z, .003, M('bare', BRASS), s, .003)
    hinges(W, (-.76, 0, .76))
@part
def switch():                                                           # a plate of brass with cut corners, a ring of black bakelite
    b = M('bare', BRASS); o = [(-.030, -.062), (.030, -.062), (.042, -.050), (.042, .050), (.030, .062), (-.030, .062), (-.042, .050), (-.042, -.050)]; i = [(x * .88, y * .92) for x, y in o]; patch([([(*o[k], 0), (*o[(k + 1) % 8], 0), (*i[(k + 1) % 8], .006), (*i[k], .006)], (*o[k], .02)) for k in range(8)] + [([(*q, .006) for q in i], (0, 0, 1))], b, 25)
    lathe([(0, .0125), (.019, .0130), (.025, .0100), (.027, .0055)], (0, 0, 0), M('plastic', '#3a2a22'), 'z', seg=10, smooth_=50); crate(-.0055, .0055, -.015, .015, 0, .0137, M('plain', '#0e0d0c'), 'F')
    for y in (-.046, .046): stud((0, y, .006), (0, 0, 1), .0055, M('bare', WORN), 5)
@part
def toggle(): lathe([(.0045, 0), (.006, .016), (.0098, .027), (.007, .034), (0, .036)], (0, 0, 0), M('plastic', '#e0d3ae'), 'z', seg=7, smooth_=60)


K.clash = lambda id: None                                                # that test is for cars
run('casinofit')