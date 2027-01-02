"""Small places beside the road where somebody sat, ate, slept or played (src/art/side/rest.js puts the pieces up): the birthday table, the living room on the sand, the stage of the piano, the fire of the camp, the ball court, the big chair"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

WHITE, CREAM, RED, TEAL, GOLD, PINK = '#efe8da', '#e9dcc0', '#b23a30', '#3f8a86', '#d69a2c', '#d98b86'
WOOD = lambda c='#7a5636': M('wood', c)
ROPE = lambda: M('plain', '#8c7a52')


def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def both(c, n, mat): quads([(c, n), ([tuple(v3(p) - unit(v3(n)) * .004) for p in c], tuple(-v3(n)))], mat)      # cloth: seen from both sides
def tub(a, b, r, mat, n=6, r1=None, ends=()):
    """a round bar from a to b, r1: its radius at b"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(np.cross(d, v3((0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))); t = np.cross(d, s); r1 = r if r1 is None else r1; P, N, I = [], [], []
    for i in range(n + 1): k = s * cos(TAU * i / n) + t * sin(TAU * i / n); P += [tuple(a + k * r), tuple(b + k * r1)]; N += [tuple(k)] * 2
    for i in range(n): q = i * 2; I += [q, q + 3, q + 1, q, q + 2, q + 3]
    K._raw(P, N, I, mat)
    for e in ends: c, q = (b, r1) if e > 0 else (a, r); quads([([c + (s * cos(TAU * i / n) + t * sin(TAU * i / n)) * q for i in range(n)], d * e)], mat)
def line(pts, r, mat, n=3):
    for a, b in zip(pts, pts[1:]): tub(a, b, r, mat, n)
def slab(out, y0, y1, mat, e=.008, under=False):
    """a plate of any outline [(x, z)], lying, its upper edge broken by e"""
    n = len(out); cx, cz = sum(p[0] for p in out) / n, sum(p[1] for p in out) / n; ar = sum(out[i][0] * out[(i + 1) % n][1] - out[(i + 1) % n][0] * out[i][1] for i in range(n)); w = 1 if ar > 0 else -1; D = []
    for i in range(n): a, b = out[i], out[(i + 1) % n]; l = math.hypot(b[0] - a[0], b[1] - a[1]); D.append(((b[1] - a[1]) / l * w, -(b[0] - a[0]) / l * w))
    def inn(i): p, q = D[i - 1], D[i]; k = e / max(.35, 1 + p[0] * q[0] + p[1] * q[1]); return (out[i][0] - (p[0] + q[0]) * k, out[i][1] - (p[1] + q[1]) * k)
    T_ = [inn(i) for i in range(n)]; quads([([(x, y1, z) for x, z in T_], (0, 1, 0))] + ([([(x, y0, z) for x, z in out], (0, -1, 0))] if under else []), mat)
    for i in range(n): j = (i + 1) % n; a, b, c, d = out[i], out[j], T_[j], T_[i]; quads([([(a[0], y1 - e, a[1]), (b[0], y1 - e, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1])], (D[i][0], 1, D[i][1])), ([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1 - e, b[1]), (a[0], y1 - e, a[1])], (D[i][0], 0, D[i][1]))], mat)
def loft(L, mat, cap=True):
    """a square post with broken edges through levels [(y, half width, half depth, cut, dx, dz)]"""
    R = []
    for y, w, d, c, dx, dz in L: R.append([(dx + x, y, dz + z) for x, z in ((w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c), (-w + c, -d), (w - c, -d))])
    Q = []
    for a, b in zip(R, R[1:]):
        for i in range(8): j = (i + 1) % 8; n = np.cross(v3(a[j]) - v3(a[i]), v3(b[i]) - v3(a[i])); m = v3(a[i]) + v3(a[j]) - v3(a[0]) - v3(a[4]); n = n if float(n.dot(m * v3((1, 0, 1)))) > 0 else -n; Q.append(([a[i], a[j], b[j], b[i]], tuple(n)))
    if cap: Q.append((R[-1], (0, 1, 0)))
    quads(Q, mat)


# ================================================================ the birthday party
# ---------------------------------------------------------------- the cloth on the table (4.4 x 1.1): checks, its edge hangs down in folds. 0 is the top of the table
@part
def cloth():
    A, B, W = M('plain', RED), M('plain', '#d98f83'), M('plain', WHITE); nx, nz, X, Z, D = 20, 6, 2.25, .605, .15; C_ = {0: [], 1: [], 2: []}; sx, sz = 2 * X / nx, 2 * Z / nz; tone = lambda i, j: (i & 1) + (j & 1)
    for i in range(nx):
        for j in range(nz): x, z = -X + i * sx, -Z + j * sz; C_[tone(i, j)].append(([(x, .006, z), (x + sx, .006, z), (x + sx, .006, z + sz), (x, .006, z + sz)], (0, 1, 0)))
    def side(n, at_, nor, odd):
        r = random.Random(n * 7 + odd); W_ = [(.012 if i & 1 else .042) + r.random() * .012 for i in range(n + 1)]; W_[0] = W_[-1] = .03; low = [D * 2 - r.random() * .03 for _ in range(n + 1)]; low[0] = low[-1] = D * 2 - .012; tan = unit(v3(at_(n)) - v3(at_(0)))
        p = lambda i, k: v3(at_(i)) + tan * (.03 * (0, .6, 1)[k] * ((i == n) - (i == 0))) + v3(nor) * (W_[i] * (0, .6, 1)[k]) - v3((0, (0, D, low[i])[k] - .006, 0))
        for i in range(n):
            for k in (0, 1): q = [p(i, k), p(i + 1, k), p(i + 1, k + 1), p(i, k + 1)]; f = np.cross(q[1] - q[0], q[3] - q[0]); C_[tone(i, k + odd)].append((q, f if float(f.dot(v3(nor))) > 0 else -f))
            q = [p(i, 0), p(i + 1, 0), p(i + 1, 2), p(i, 2)]; f = np.cross(q[1] - q[0], q[3] - q[0]); C_[1].append(([a - v3(nor) * .005 for a in q], -f if float(f.dot(v3(nor))) > 0 else f))
    for s in (-1, 1): side(nx, lambda i: (-X + i * sx, 0, s * Z), (0, 0, s), 1 if s < 0 else 0); side(nz, lambda i: (s * X, 0, -Z + i * sz), (s, 0, 0), 0)
    for k, m in ((0, W), (1, B), (2, A)): quads(C_[k], m)
@part
def tableleg(): loft([(0, .022, .022, .006, 0, 0), (.70, .032, .032, .008, 0, 0)], WOOD('#8a6a48'), False)

# ---------------------------------------------------------------- a place at the table. +z is where the guest sits; 0 is the top of the cloth
@part
def setting():
    P, S = M('plastic', '#9dc3cc'), M('bare', '#b9bcb8'); lathe([(0, .007), (.074, .007), (.120, .020), (.074, .001)], (0, 0, 0), P, seg=10)
    for x, w in ((-.155, .016), (.155, .013)): quads([([(x - w / 2, .006, -.085), (x + w / 2, .006, -.085), (x + w / 2 * .7, .006, .085), (x - w / 2 * .7, .006, .085)], (0, 1, 0))], S)
    quads([([(-.200, .004, -.075), (-.128, .004, -.075), (-.118, .004, .095), (-.205, .004, .090)], (0, 1, 0))], M('plain', '#ffffff', 'cup'))      # the napkin under the fork
    U, W = M('plain', '#ffffff', 'cup'), M('plain', '#f4eee2'); tub((.17, .001, -.15), (.17, .05, -.15), .026, U, 8, .0305); tub((.17, .05, -.15), (.17, .092, -.15), .0305, W, 8, .036); quads([([(.17 + .031 * cos(TAU * i / 8), .07, -.15 + .031 * sin(TAU * i / 8)) for i in range(8)], (0, 1, 0))], M('plain', '#6a3a22')); K._raw([(.17 + .035 * cos(TAU * i / 8), y, -.15 + .035 * sin(TAU * i / 8)) for i in range(9) for y in (.07, .092)], [(-cos(TAU * i / 8), 0, -sin(TAU * i / 8)) for i in range(9) for y in (0, 1)], [k for i in range(8) for k in (i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2)], W)
@part
def partyhat():                                                        # of paper, with a bobble
    tub((0, .012, 0), (0, .075, 0), .066, M('plain', '#ffffff', 'hat'), 8, .044); tub((0, .075, 0), (0, .115, 0), .044, M('plain', WHITE), 8, .030); tub((0, .115, 0), (0, .195, 0), .030, M('plain', '#ffffff', 'hat'), 8, .004); tub((0, .182, 0), (0, .198, 0), .005, M('plain', GOLD), 5, .018); tub((0, .198, 0), (0, .216, 0), .018, M('plain', GOLD), 5, .003)
@part
def cakestand(): lathe([(.092, 0), (.088, .010), (.03, .022), (.022, .06), (.03, .118), (.165, .124), (.172, .140), (0, .138)], (0, 0, 0), M('tile', '#a9cfc0'), seg=10)

# ---------------------------------------------------------------- between the two posts, one half of each: from 0 in the middle up to the post at x 3.4
@part
def bunting():
    f = lambda x: .40 * (x / 3.4) ** 2; line([(x, f(x), 0) for x in span(0, 3.37, 8)], .007, ROPE()); cs = [RED, CREAM, TEAL, GOLD, PINK, CREAM, RED, TEAL, GOLD]; r = random.Random(4)
    for i in range(9): x = .19 + i * .375; w = .135; d = (r.random() - .5) * .14; a, b, c = (x - w, f(x - w), 0), (x + w, f(x + w), 0), (x + .02 * d, f(x) - .33, d); n = np.cross(v3(b) - v3(a), v3(c) - v3(a)); both([a, b, c], n if n[2] > 0 else -n, M('plain', cs[i]))
@part
def candypole():
    n = 9; h = 2.4 / n; tub((0, -.3, 0), (0, 0, 0), .036, M('plain', WHITE), 6)
    for i in range(n): tub((0, i * h, 0), (0, (i + 1) * h, 0), .036, M('plain', (RED, WHITE)[i & 1]), 6)
    lathe([(.036, 2.40), (.055, 2.43), (0, 2.485)], (0, 0, 0), M('plain', GOLD), seg=6)
@part
def balloons():                                                        # three on strings, tied to the top of a post at 0
    for (x, y, z), c, r in (((-.20, .74, .06), 'a', .165), ((.21, .64, -.05), 'b', .155), ((.02, 1.06, 0), 'c', .175)): m = M('plastic', '#ffffff', c); lathe([(.006, -r * 1.25), (r * .62, -r * .88), (r * .97, -r * .22), (r * .92, r * .5), (r * .48, r * 1.0), (0, r * 1.14)], (x, y, z), m, seg=8, smooth_=80); tub((x, y - r * 1.34, z), (x, y - r * 1.2, z), .022, m, 4, .006); line([(0, -.02, 0), (x, y - r * 1.2, z)], .0035, M('plain', WHITE))
# ---------------------------------------------------------------- the foot of the seesaw
@part
def plinth(): box((.5, .14, .7), (0, -.01, 0), M('concrete', '#a29b8e'), r=.018)
@part
def cheek():
    plate([(-.15, 0), (.15, 0), (.065, .50), (.03, .545), (-.03, .545), (-.065, .50)], .05, (0, .04, 0), M('steel', RED), r=0); tub((0, .53, .025), (0, .53, .05), .04, M('bare', '#8d8f88'), 7, ends=(1,))
# ---------------------------------------------------------------- what lies on the ground: 0 is the ground
def border(x, z, mats, y):
    """rings [(width, mat), ...] from outside to inside, nothing lies over another. Gives back what is left"""
    for w, m in mats: quads([([(-x, y, -z), (x, y, -z), (x, y, -z + w), (-x, y, -z + w)], (0, 1, 0)), ([(-x, y, z), (x, y, z), (x, y, z - w), (-x, y, z - w)], (0, 1, 0)), ([(-x, y, -z + w), (-x + w, y, -z + w), (-x + w, y, z - w), (-x, y, z - w)], (0, 1, 0)), ([(x, y, -z + w), (x - w, y, -z + w), (x - w, y, z - w), (x, y, z - w)], (0, 1, 0))], m); x -= w; z -= w
    return x, z
def edge(x, z, y, mat): quads([([(s * x, -.05, -z), (s * x, -.05, z), (s * x, y, z), (s * x, y, -z)], (s, 0, 0)) for s in (-1, 1)] + [([(-x, -.05, s * z), (x, -.05, s * z), (x, y, s * z), (-x, y, s * z)], (0, 0, s)) for s in (-1, 1)], mat)
@part
def picnicrug():
    A, B = M('plain', '#8f2c20'), M('plain', '#d6c29c'); x, z = border(3.2, 1.8, [(.07, A)], .03); edge(3.2, 1.8, .03, A); n = 17; s = 2 * x / n; W = [A, B]
    for k in (0, 1): quads([([(-x + i * s, .03, -z), (-x + (i + 1) * s, .03, -z), (-x + (i + 1) * s, .03, z), (-x + i * s, .03, z)], (0, 1, 0)) for i in range(n) if i % 2 == k], W[1 - k])
# ---------------------------------------------------------------- presents, real things that one can take: paper and ribbon have the colours the game gives
def gift(w, h, d):
    P, R = M('plain', '#ffffff', 'paper'), M('plain', '#ffffff', 'ribbon'); box((w, h, d), (0, h / 2, 0), P, r=.004); t = .004; q = .034
    quads([([(-q / 2, h + t, -d / 2 - t), (q / 2, h + t, -d / 2 - t), (q / 2, h + t, d / 2 + t), (-q / 2, h + t, d / 2 + t)], (0, 1, 0)), ([(-w / 2 - t, h + t, -q / 2), (w / 2 + t, h + t, -q / 2), (w / 2 + t, h + t, q / 2), (-w / 2 - t, h + t, q / 2)], (0, 1.0001, 0))] + [([(-q / 2, 0, s * (d / 2 + t)), (q / 2, 0, s * (d / 2 + t)), (q / 2, h + t, s * (d / 2 + t)), (-q / 2, h + t, s * (d / 2 + t))], (0, 0, s)) for s in (-1, 1)] + [([(s * (w / 2 + t), 0, -q / 2), (s * (w / 2 + t), 0, q / 2), (s * (w / 2 + t), h + t, q / 2), (s * (w / 2 + t), h + t, -q / 2)], (s, 0, 0)) for s in (-1, 1)], R)
    for s in (-1, 1):
        L = [(s * (.052 - .052 * cos(a)), h + .006 + .034 * sin(a) * (1 - .25 * cos(a)) + .018 * (1 - cos(a)) / 2) for a in span(0, TAU, 7)]
        for (x0, y0), (x1, y1) in zip(L, L[1:]): n = (-(y1 - y0), x1 - x0, 0); both([(x0, y0, -q / 2), (x1, y1, -q / 2), (x1, y1, q / 2), (x0, y0, q / 2)], n, R)
        both([(0, h + .010, -.012), (s * .03, h + .010, .012), (s * .085, h + .008, .078), (s * .055, h + .008, .088)], (0, 1, 0), R)
    box((.03, .024, .038), (0, h + .018, 0), R, r=.008)
@part
def gift0(): gift(.44, .30, .36)
@part
def gift1(): gift(.28, .34, .28)
@part
def gift2(): gift(.26, .13, .20)

# ================================================================ the living room on the sand
@part
def carpet():                                                          # 3.6 x 3.25
    R_, N_, W, G = M('plain', '#74160f'), M('plain', '#101d38'), M('plain', '#cdb588'), M('plain', '#9c5f18'); X, Z, y = 1.8, 1.625, .04; edge(X, Z, y, R_); x, z = border(X, Z, [(.10, R_), (.05, W), (.24, N_), (.03, W), (.05, R_), (.03, G)], y); O = [(-x, -z), (x, -z), (x, z), (-x, z)]; E = [(0, -z), (x, 0), (0, z), (-x, 0)]
    quads([([(a, y, b) for a, b in (E[i - 1], O[i], E[i])], (0, 1, 0)) for i in range(4)], N_)
    def rho(k0, k1, m): quads([([(a * k, y, b * k) for (a, b), k in ((E[i], k0), (E[(i + 1) % 4], k0), (E[(i + 1) % 4], k1), (E[i], k1))], (0, 1, 0)) for i in range(4)], m)
    rho(1, .95, W); rho(.95, .55, R_); rho(.55, .50, W); rho(.50, .26, N_); rho(.26, .22, G); quads([([(a * .22, y, b * .22) for a, b in E], (0, 1, 0))], R_)
    for s in (-1, 1): quads([([(s * X, y * .7, -Z + .03 + i * .13), (s * X, y * .7, -Z + .09 + i * .13), (s * (X + .08), .014, -Z + .095 + i * .13 + (i % 3) * .012), (s * (X + .08), .014, -Z + .035 + i * .13 - (i % 2) * .012)], (s * .4, 1, 0)) for i in range(25)], W)
@part
def console():                                                         # a television set from when they were furniture. Its screen looks along +z; 0 is under its feet
    W, D_, L = WOOD('#6e4327'), M('plastic', '#211d1b'), M('wood', '#57351f'); w, h0, h1, d = .41, .17, .75, .20
    for s in (-1, 1):
        for e in (-1, 1): tub((s * .37, 0, e * .19), (s * .32, h0, e * .14), .013, L, 5, .022)
    quads([([(s * w, h0, -d), (s * w, h0, d), (s * w, h1, d), (s * w, h1, -d)], (s, 0, 0)) for s in (-1, 1)] + [([(-w, h1, -d), (w, h1, -d), (w, h1, d), (-w, h1, d)], (0, 1, 0)), ([(-w, h0, -d), (w, h0, -d), (w, h0, d), (-w, h0, d)], (0, -1, 0))], W)
    for s in (-1, 1): brick((.04, h1 - h0 + .016, .05), (s * (w - .012), (h0 + h1) / 2, d + .005), W); brick((2 * w - .064, .038, .05), (0, (h0 + h1) / 2 + s * ((h1 - h0) / 2 - .011), d + .005), W)
    x0, x1, y0, y1, z = -w + .03, w - .03, h0 + .03, h1 - .03, d + .008; s1 = x1 - .20; quads([([(s1, y0, z), (x1, y0, z), (x1, y1, z), (s1, y1, z)], (0, 0, 1))], M('plain', '#a98b58')); quads([([(x0, y0, z - .004), (s1, y0, z - .004), (s1, y1, z - .004), (x0, y1, z - .004)], (0, 0, 1))], D_)
    c = ((x0 + s1) / 2, (y0 + y1) / 2); q = round_rect(.50, .42, .07, 3); glass = M('glow', '#9fd0cc'); quads([([(c[0] + a, c[1] + b, z + .012), (c[0] + e, c[1] + f, z + .012), (c[0], c[1], z + .026)], (a + e, b + f, 2)) for (a, b), (e, f) in zip(q, q[1:] + q[:1])], glass); K._raw([p for (a, b) in q + q[:1] for p in ((c[0] + a, c[1] + b, z + .012), (c[0] + a * 1.08, c[1] + b * 1.08, z))], [(a, b, .25) for (a, b) in q + q[:1] for _ in (0, 1)], [k for i in range(len(q)) for k in (i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2)], M('plastic', '#8f8a80'))
    for i, y in enumerate((.66, .56)): tub(((s1 + x1) / 2, y, z), ((s1 + x1) / 2, y, z + .028), .034, M('bare', '#c9b27a'), 8, .028, (1,))
    quads([([(s1 + .03, .25 + i * .035, z + .004), (x1 - .03, .25 + i * .035, z + .004), (x1 - .03, .265 + i * .035, z + .004), (s1 + .03, .265 + i * .035, z + .004)], (0, 0, 1)) for i in range(5)], D_)
    # the back: a cover of pressed board with slots, where the tube is it bulges
    quads([([(-w, h0, -d), (w, h0, -d), (w, h1, -d), (-w, h1, -d)], (0, 0, -1))], M('plain', '#5e4a38')); B = M('plain', '#4a3a2d'); a_, b_ = .27, .17; quads([([(-a_, .30, -d), (a_, .30, -d), (b_, .37, -d - .07), (-b_, .37, -d - .07)], (0, -1, -1)), ([(-a_, .68, -d), (a_, .68, -d), (b_, .61, -d - .07), (-b_, .61, -d - .07)], (0, 1, -1)), ([(-a_, .30, -d), (-a_, .68, -d), (-b_, .61, -d - .07), (-b_, .37, -d - .07)], (-1, 0, -1)), ([(a_, .30, -d), (a_, .68, -d), (b_, .61, -d - .07), (b_, .37, -d - .07)], (1, 0, -1)), ([(-b_, .37, -d - .07), (b_, .37, -d - .07), (b_, .61, -d - .07), (-b_, .61, -d - .07)], (0, 0, -1))], B)
    quads([([(-.12, .41 + i * .045, -d - .074), (.12, .41 + i * .045, -d - .074), (.12, .425 + i * .045, -d - .074), (-.12, .425 + i * .045, -d - .074)], (0, 0, -1)) for i in range(4)], D_)
    brick((.13, .03, .08), (.05, h1 + .015, -.02), D_)      # the aerial
    for s in (-1, 1): tub((.05 + s * .02, h1 + .03, -.02), (.05 + s * .27, h1 + .46, -.07), .005, M('bare', '#c4c6c2'), 4, .003)
@part
def streetlamp():                                                      # 4.7 m, its arm reaches out along +z: bulb at 4.56, 1.0
    S = M('steel', '#56645f'); tub((0, -.3, 0), (0, .55, 0), .085, S, 9); tub((0, .55, 0), (0, .60, 0), .085, S, 9, .062); tub((0, .60, 0), (0, 4.2, 0), .066, S, 9, .042)
    tube([(0, 4.19, 0), (0, 4.50, .03), (0, 4.72, .14), (0, 4.85, .36), (0, 4.87, .66), (0, 4.80, .92), (0, 4.76, 1.0)], .034, S, seg=6, res=1); lathe([(.034, .20), (.05, .12), (.205, -.02)], (0, 4.60, 1.0), S, seg=10); lathe([(.205, -.02), (.05, .11), (0, .115)], (0, 4.60, 1.0), M('plain', '#e6dcc2'), seg=10)
    brick((.11, .17, .035), (0, 1.3, .07), S)                    # where the switch sits
@part
def flex():                                                            # the wire of the television, round the carpet to the lamp. 0 is the middle of the place
    tube([(.05, .34, 1.52), (.12, .10, 1.62), (.30, .012, 1.70), (.85, .012, 1.64), (1.35, .012, 1.78), (1.86, .012, 1.52), (2.02, .012, .85), (1.94, .012, .1), (2.08, .012, -.75), (2.0, .012, -1.35), (2.0, .10, -1.408)], .010, M('plastic', '#1f1c1a'), seg=4, res=2)

# ================================================================ the piano
@part
def stage():                                                           # 4 x 3, .14 high: boards on a frame
    r = random.Random(5); n = 13; d = 3 / n
    for i in range(n): k = .9 + .2 * r.random(); e0, e1 = r.random() * .03, r.random() * .03; a, b, y, z0, z1 = -2 + e0, 2 - e1, .14 - r.random() * .004, -1.5 + d * i + .005, -1.5 + d * (i + 1) - .005; quads([([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], (0, 1, 0))] + [([(a, y - .032, z), (b, y - .032, z), (b, y, z), (a, y, z)], (0, 0, s)) for z, s in ((z0, -1), (z1, 1))] + [([(x, y - .032, z0), (x, y - .032, z1), (x, y, z1), (x, y, z0)], (s, 0, 0)) for x, s in ((a, -1), (b, 1))], WOOD('#%02x%02x%02x' % tuple(int(v * k) for v in (122, 88, 60))))
    for s in (-1, 1): brick((3.9, .26, .05), (0, -.022, s * 1.44), WOOD('#4b3524')); brick((.05, .26, 2.8), (s * 1.92, -.022, 0), WOOD('#4b3524'))
@part
def candles():
    lathe([(0, .010), (.15, .010), (.19, .034), (.15, 0)], (0, 0, 0), M('bare', '#a58a54'), seg=8); W = M('plain', '#e8dcbf')
    for (x, z), h, r in (((0, 0), .36, .034), ((.085, .04), .25, .031), ((-.08, .05), .17, .036)): tub((x, .010, z), (x, .035, z), r * 1.75, W, 7, r * 1.05); tub((x, .035, z), (x, h, z), r, W, 7, r * .9, (1,)); tub((x, h, z), (x, h + .016, z), .003, M('plain', '#1c1816'), 3)
@part
def billboard():                                                       # a post with a framed board, 1.6 x .5 to write on
    loft([(-.3, .045, .035, .01, 0, 0), (1.42, .045, .035, .01, 0, 0), (1.47, .012, .01, .003, 0, 0)], WOOD('#6b4b31')); box((1.68, .58, .03), (0, 1.15, .052), M('plain', CREAM), r=0)
    for s in (-1, 1): brick((1.74, .045, .055), (0, 1.15 + s * .28, .056), WOOD('#7c3329')); brick((.045, .52, .055), (s * .848, 1.15, .056), WOOD('#7c3329'))

# ================================================================ the camp
def rock(r, c, s, mat):
    V = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; Fs = [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)]; P = [v3(v) for v in V]; E = {}; out = []
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: P.append(unit(P[a] + P[b])); E[k] = len(P) - 1
        return E[k]
    for a, b, c_ in Fs: x, y, z = mid(a, b), mid(b, c_), mid(c_, a); out += [(a, x, z), (x, b, y), (z, y, c_), (x, y, z)]
    t = r.random() * TAU; P = [p * (.82 + .3 * r.random()) for p in P]; mesh([(c[0] + (p[0] * cos(t) - p[2] * sin(t)) * s[0], c[1] + p[1] * s[1], c[2] + (p[0] * sin(t) + p[2] * cos(t)) * s[2]) for p in P], out, mat, 48)
@part
def firepit():                                                         # the embers still glow
    r = random.Random(9); n = 9; quads([([(.47 * cos(TAU * i / 10), .012, .47 * sin(TAU * i / 10)) for i in range(10)], (0, 1, 0))], M('plain', '#0e0c0b')); quads([([(.30 * cos(TAU * i / 9) * (.8 + .3 * r.random()), .03, .30 * sin(TAU * i / 9) * (.8 + .3 * r.random())), (.30 * cos(TAU * (i + 1) / 9), .012, .30 * sin(TAU * (i + 1) / 9)), (0, .06, 0)], (cos(TAU * i / 9) * .2, 1, sin(TAU * i / 9) * .2)) for i in range(9)], M('plain', '#2c2724'))
    for i in range(n): a = TAU * i / n + .1; g = .42 + .16 * r.random(); rock(r, (.50 * cos(a), .055, .50 * sin(a)), (.16 + .03 * r.random(), .10 + .03 * r.random(), .135), M('concrete', '#%02x%02x%02x' % tuple(int(255 * g * k) for k in (1, .94, .86))))
    for i in range(5): a = TAU * i / 5 + .35; x, z = cos(a), sin(a); tub((x * .34, .055, z * .34), (x * .07, .20, z * .07), .042, M('wood', '#20150e'), 7, .036, (-1,)); tub((x * .07, .20, z * .07), (-x * .01, .245, -z * .01), .036, M('plain', '#070606'), 6, .026, (1,))
    quads([([(x + .055 * cos(t), .075, z + .055 * sin(t)) for t in (k, k + 2, k + 4)], (0, 1, 0)) for x, z, k in ((.05, .09, 0), (-.10, .02, 1), (.04, -.10, 2), (.14, -.02, 3), (-.04, .15, 4))], M('glow', '#ff6a1c'))
@part
def logseat():                                                         # a piece of a trunk to sit on
    lathe([(.205, -.03), (.195, .10), (.185, .30), (.192, .47), (.180, .492)], (0, 0, 0), M('wood', '#5d4632'), seg=11); quads([([(.181 * cos(TAU * i / 11), .492, .181 * sin(TAU * i / 11)) for i in range(11)], (0, 1, 0))], M('plain', '#a98a5e')); quads([([(.10 * cos(TAU * i / 8), .4945, .10 * sin(TAU * i / 8)) for i in range(8)], (0, 1, 0))], M('plain', '#8c6c45'))

# ================================================================ the ball court
# ---------------------------------------------------------------- its slabs, 2.47 x 2.12: whole, torn across, with a corner that came off. 0 is their upper side
CON = lambda: M('concrete', '#ffffff', 'floor')
SX, SZ = 1.2325, 1.057
def crack(a, b, n, r, k):
    """the same torn line twice, k apart"""
    a, b = v3((a[0], 0, a[1])), v3((b[0], 0, b[1])); s = unit(np.cross(b - a, v3((0, 1, 0)))); L = [a + (b - a) * t + s * ((r.random() - .5) * .22 if 0 < t < 1 else 0) for t in span(0, 1, n)]; return [[(p[0] + s[0] * e * k / 2, p[2] + s[2] * e * k / 2) for p in L] for e in (-1, 1)]
@part
def slab0(): slab([(-SX, -SZ), (SX, -SZ), (SX, SZ), (-SX, SZ)], -.14, 0, CON(), .012)
@part
def slab1():
    a, b = crack((-.35, -SZ), (.55, SZ), 6, random.Random(3), .022); w = (a, b) if a[0][0] < b[0][0] else (b, a); slab([(-SX, -SZ)] + w[0] + [(-SX, SZ)], -.14, 0, CON(), .010); slab([(SX, -SZ)] + w[1] + [(SX, SZ)], -.14, -.012, CON(), .010)
@part
def slab2():
    a, b = crack((.25, -SZ), (SX, -.05), 5, random.Random(8), .026); w = (a, b) if a[0][0] < b[0][0] else (b, a); slab([(-SX, -SZ)] + w[0] + [(SX, SZ), (-SX, SZ)], -.14, 0, CON(), .010); slab([(SX - .02, -SZ + .01)] + w[1][::-1], -.14, -.018, CON(), .010)
@part
def fencepost(): tub((0, -.4, 0), (0, 2.66, 0), .034, M('steel', '#7d827c'), 7); ball(.045, (0, 2.665, 0), M('steel', '#7d827c'), (1, .7, 1), seg=6)
@part
def netting():                                                         # 2.5 x 2.5 of wire mesh on a rail
    G, W, H_ = M('bare', '#9a9d98'), 1.21, 2.42; p = .22; y0 = .06; w = .0045; Q = []
    for s in (-1, 1):
        for i in range(-11, 23):
            x0 = -W + i * p; a = [x0 if s > 0 else -x0, y0]; t0, t1 = max(0, -W - x0), min(H_ - y0, W - x0)
            if t1 - t0 < .05: continue
            A, B = (s * (x0 + t0), y0 + t0), (s * (x0 + t1), y0 + t1); nx = w * .707 * s; Q += [([(A[0] - nx, A[1] + w * .7, s * .004), (A[0] + nx, A[1] - w * .7, s * .004), (B[0] + nx, B[1] - w * .7, s * .004), (B[0] - nx, B[1] + w * .7, s * .004)], (0, 0, e)) for e in (-1, 1)]
    quads(Q, G); tub((-1.25, H_ + .02, 0), (1.25, H_ + .02, 0), .021, M('steel', '#7d827c'), 6); line([(-1.22, y0, 0), (1.22, y0, 0)], .006, G); line([(-1.22, 1.24, 0), (1.22, 1.24, 0)], .005, G)
    for s in (-1, 1): line([(s * 1.212, y0, 0), (s * 1.212, H_, 0)], .006, G)
@part
def mast():                                                            # of the two lights: 5.1 m over the ground
    S = M('steel', '#68706a'); tub((0, -.3, 0), (0, 1.1, 0), .075, S, 9); tub((0, 1.1, 0), (0, 1.15, 0), .075, S, 9, .058); tub((0, 1.15, 0), (0, 5.1, 0), .058, S, 9, .042, (1,)); bar((.62, .05, .05), (0, 5.02, -.065), S, r=.006); box((.16, .26, .09), (0, 1.55, .09), M('steel', '#8a8f88'), r=.01)
def flood(face):
    H_, B = M('steel', '#3f4642'), M('bare', '#8d8f88'); w, h = .29, .19; f, k = [(-w, -h, .10), (w, -h, .10), (w, h, .10), (-w, h, .10)], [(-.16, -.10, -.10), (.16, -.10, -.10), (.16, .10, -.10), (-.16, .10, -.10)]; quads([([f[i], f[(i + 1) % 4], k[(i + 1) % 4], k[i]], ((0, -1, -.3), (1, 0, -.3), (0, 1, -.3), (-1, 0, -.3))[i]) for i in range(4)] + [(k, (0, 0, -1))], H_)
    for s in (-1, 1): brick((2 * w + .03, .025, .035), (0, s * h, .105), H_); brick((.025, 2 * h, .035), (s * w, 0, .105), H_); brick((.02, .24, .035), (s * (w + .035), .05, 0), B)
    brick((2 * w + .09, .025, .035), (0, .18, 0), B); quads([([(-w + .01, -h + .01, .104), (w - .01, -h + .01, .104), (w - .01, h - .01, .104), (-w + .01, h - .01, .104)], (0, 0, 1))], face)
@part
def floodlit(): flood(M('glow', '#ffe9bd'))                            # looks along +z
@part
def flooddead(): flood(M('plain', '#4a4f4c'))
@part
def oildrum():                                                         # open, for rubbish
    S = M('steel', '#ffffff', 'drum'); r = .27; lathe([(r - .02, 0), (r, .012), (r, .25), (r + .012, .265), (r, .28), (r, .52), (r + .012, .535), (r, .55), (r, .79), (r + .01, .80), (r - .008, .805), (r - .012, .79)], (0, 0, 0), S, seg=14); lathe([(r - .012, .79), (r - .014, .40), (0, .40)], (0, 0, 0), M('plain', '#2c211b'), seg=14)

# ================================================================ the big chair: somebody made it five times as big as a chair is
CH = lambda: M('wood', '#ffffff', 'paint')
@part
def frontleg(): loft([(-.3, .19, .19, .035, 0, 0), (1.35, .215, .215, .04, 0, 0), (1.45, .25, .25, .06, 0, 0), (2.10, .235, .235, .05, 0, 0), (4.15, .25, .25, .04, 0, 0)], CH(), False)
@part
def backleg(): loft([(-.3, .19, .19, .035, 0, -.03), (4.3, .25, .25, .045, 0, 0), (8.85, .20, .19, .045, 0, -.05), (8.95, .23, .22, .06, 0, -.05), (9.12, .23, .22, .09, 0, -.05), (9.2, .12, .12, .05, 0, -.05)], CH())
@part
def rung(): loft([(-2.02, .10, .13, .05, 0, 0), (0, .155, .155, .06, 0, 0), (2.02, .10, .13, .05, 0, 0)], CH(), False)      # stands on its end: the game lays it down
@part
def seat():
    slab([(-2.55, -2.55), (2.55, -2.55), (2.62, 2.3), (2.45, 2.62), (-2.45, 2.62), (-2.62, 2.3)], -.30, .03, M('wood', '#d8d8d8', 'paint'), .05, True); n = 5; d = 4.5 / n
    for i in range(n): x = -2.25 + d * (i + .5); slab([(x - d / 2 + .02, -2.25), (x + d / 2 - .02, -2.25), (x + d / 2 - .02, 2.3), (x - d / 2 + .02, 2.3)], .0, .10, CH(), .03)
def slat(h, arch):
    n = 6; X = 2.06; f = lambda x: -.12 * (1 - (x / X) ** 2); up = lambda x: h + arch * (1 - (x / X) ** 2); L = list(span(-X, X, n)); Q = []
    for a, b in zip(L, L[1:]):
        for e in (-1, 1): Q.append(([(a, 0, f(a) + e * .09), (b, 0, f(b) + e * .09), (b, up(b), f(b) + e * .09), (a, up(a), f(a) + e * .09)], (-(f(b) - f(a)) * e, 0, (b - a) * e)))
        Q.append(([(a, up(a), f(a) - .09), (b, up(b), f(b) - .09), (b, up(b), f(b) + .09), (a, up(a), f(a) + .09)], (0, 1, 0))); Q.append(([(a, 0, f(a) - .09), (b, 0, f(b) - .09), (b, 0, f(b) + .09), (a, 0, f(a) + .09)], (0, -1, 0)))
    quads(Q, CH())
@part
def slat0(): slat(.66, .05)
@part
def slat1(): slat(.72, .30)
@part
def steps():                                                           # a ladder of wood, one rises .32. 4.5 up to the seat, its rails go on
    W = WOOD('#8f7350')
    for s in (-1, 1): loft([(-.1, .028, .038, .008, s * .25, 0), (5.3, .028, .038, .008, s * .22, 0)], W)
    for i in range(14): y = .3 + i * .32; tub((-.235, y, .004), (.235, y, .004), .026, W, 3)

run('siderest')
