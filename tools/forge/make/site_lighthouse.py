"""The lighthouse in the desert (src/art/lighthouse.js puts it up): a tenth of the tower for every storey, windows, portal, gallery, lantern, dome, lens, the boat, what belongs to the keeper's cottage

Pieces of the tower have their origin on its axis and look along +z; they reach 18 degrees to either side. A storey is made for the first one over the door (foot at radius RO, 2.267 high); the game makes it smaller for those above (Q a storey).
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K
from mathutils.geometry import delaunay_2d_cdt

RO, RI, Q, HS, H0 = 3.06, 2.83, .934, 6.8 / 3, 2.6
PAINT, WASH, STONE, PALE, IRON, BARE, BRASS, GLASS, WOOD, DARK = [(lambda a: lambda: M(*a))(a) for a in (('block', '#ffffff', 'paint'), ('plaster', '#ffffff', 'wash'), ('block', '#8b7f6d'), ('concrete', '#b9ae99'), ('steel', '#ffffff', 'iron'), ('bare', '#c4c2ba'), ('bare', '#c99a4a'), ('glass', '#bfe0d2'), ('wood', '#ffffff', 'wood'), ('plain', '#17130f'))]
AX = {'x': lambda x, y, z: (x, y, z), 'y': lambda x, y, z: (-y, x, z), 'z': lambda x, y, z: (-z, y, x)}
mk = lambda m: m() if callable(m) else m

# ---------------------------------------------------------------- shapes of few faces (as in site_motelshell.py)
def quads(Qs, mat):
    P, N, I = [], [], []
    for c, n in Qs:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mk(mat))
def face(c, mat, to=None):
    """flat face, its own normal, turned towards `to`"""
    a = [v3(p) for p in c]; n = sum((np.cross(a[i] - a[0], a[i + 1] - a[0]) for i in range(1, len(a) - 1)), np.zeros(3)); quads([(c, n if to is None or n.dot(v3(to)) > 0 else -n)], mat)
def prof(sec, mat, a=-.5, b=.5, ax='x', at_=(0, 0, 0), close=False, ends=()):
    T = AX[ax]; L = []; s = lambda p: tuple(v3(p) + v3(at_))
    for (z0, y0), (z1, y1) in zip(sec, sec[1:] + sec[:1] if close else sec[1:]): L.append(([s(T(a, y0, z0)), s(T(b, y0, z0)), s(T(b, y1, z1)), s(T(a, y1, z1))], T(0, -(z1 - z0), y1 - y0)))
    for e in ends: L.append(([s(T(a if e < 0 else b, y, z)) for z, y in sec], T(e, 0, 0)))
    quads(L, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def stick(a, b, side, w, t, mat, flat=False):
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); u = np.cross(d, s); s = s * w / 2; u = u * t / 2
    quads([([a + p, b + p, b + q, a + q], p + q) for p, q in (((s + u, -u), (-u, -s + u), (-s + u, s + u)) if flat else ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u)))], mat)
def turned(pts, mat, n=12, at_=(0, 0, 0), a0=0., a1=TAU, smooth=False, flip=1):
    """through [(radius, y), ...] round the axis y, from a0 to a1 (0 = +z). Smooth round it; over its edges too if asked. flip -1: seen from inside"""
    P, N, I = [], [], []; S = [unit(v3((y1 - y0, r0 - r1))) for (r0, y0), (r1, y1) in zip(pts, pts[1:])]
    for j, ((r0, y0), (r1, y1)) in enumerate(zip(pts, pts[1:])):
        o = len(P); k0 = unit(S[j] + S[j - 1]) if smooth and j else S[j]; k1 = unit(S[j] + S[j + 1]) if smooth and j < len(S) - 1 else S[j]
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            for r, y, k in ((r0, y0, k0), (r1, y1, k1)): P.append((at_[0] + r * sin(a), at_[1] + y, at_[2] + r * cos(a))); N.append((flip * k[0] * sin(a), flip * k[1], flip * k[0] * cos(a)))
        for i in range(n):
            q = o + i * 2; t = [[q, q + 2, q + 3], [q, q + 3, q + 1]]
            if r0 < 1e-6: t = t[1:]
            if r1 < 1e-6: t = [[q, q + 2, q + 1]]
            for x in t: I += x if flip > 0 else x[::-1]
    K._raw(P, N, I, mk(mat))
def inside(p, q):
    c = False; n = len(q)
    for i in range(n):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % n]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: c = not c
    return c
def curved(r, v0, v1, nf, mat, patches=(), holes=(), inw=False, u0=-18., u1=18.):
    """a piece of a cone. r(v): its radius. u in degrees. patches: [(outline [(u, v), ...], material)], cut out of it without a step; the last one counts. nf flat strips, smoothly shaded"""
    k = math.radians(1) * 3; V = []; E = []
    def line(pts, close=False):
        o = len(V); V.extend(Vector((u * k, v)) for u, v in pts); n = len(pts); E.extend((o + i, o + (i + 1) % n) for i in range(n if close else n - 1))
    line([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], True)
    for i in range(1, nf): u = u0 + (u1 - u0) * i / nf; line([(u, v0), (u, v1)])
    for p, _ in patches: line(p, True)
    for h in holes: line(h, True)
    W, _, T_ = delaunay_2d_cdt(V, E, [], 0, 1e-5)[:3]; B = {}; dr = (r(v1) - r(v0)) / (v1 - v0); s = -1 if inw else 1
    for t in T_:
        c = (sum(W[i].x for i in t) / 3 / k, sum(W[i].y for i in t) / 3)
        if c[0] < u0 or c[0] > u1 or c[1] < v0 or c[1] > v1 or any(inside(c, h) for h in holes): continue
        m = mat
        for p, q in patches:
            if inside(c, p): m = q
        B.setdefault(id(m), (m, []))[1].append(t)
    for m, l in B.values():
        P, N, I, at_ = [], [], [], {}
        for t in l:
            f = []
            for i in t:
                if i not in at_:
                    at_[i] = len(P); u, v = W[i].x / k, W[i].y; a = math.radians(u); w0 = (u1 - u0) / nf; j = min(nf - 1, max(0, int((u - u0) / w0))); a_, b_ = math.radians(u0 + j * w0), math.radians(u0 + (j + 1) * w0); R_ = r(v) * cos((b_ - a_) / 2) / cos(a - (a_ + b_) / 2); n = unit(v3((sin(a), -dr, cos(a)))); P.append((R_ * sin(a), v, R_ * cos(a))); N.append(tuple(n * s))
                f.append(at_[i])
            p = [v3(P[i]) for i in f]; I += f if float(np.cross(p[1] - p[0], p[2] - p[0]).dot(v3(N[f[0]]))) > 0 else f[::-1]
        K._raw(P, N, I, mk(m))
def blot(u, v, w, h, seed, n=9):
    """where the paint has come off: ragged, mostly along the joints of the stones"""
    q = random.Random(seed); l = []
    for i in range(n): a = TAU * i / n + .55 * q.random(); k = (.42 if i % 3 == 1 else .78) + .36 * q.random(); l.append((max(-17.2, min(17.2, u + w * cos(a) * k)), v + h * sin(a) * k))
    return l
def stone(c): return lambda: M('block', c)
OLD = [stone('#8d806c'), stone('#7a6f5f'), stone('#9a8c76')]


# ---------------------------------------------------------------- the tower, storeys over the first
ro = lambda v: RO * (1 + (Q - 1) * v / HS)
ri = lambda v: RI * (1 + (Q - 1) * v / HS)
def storey(seed, spots): curved(ro, 0, HS, 4, PAINT, [(blot(*s, seed * 9 + i), OLD[(seed + i) % 3]) for i, s in enumerate(spots)])
@part
def w_a(): storey(1, [(-9, 1.55, 5.6, .40), (10, .55, 4.4, .24)])
@part
def w_b(): storey(2, [(7, 1.35, 7.5, .55)])
@part
def w_c(): storey(3, [(-5, .62, 8.5, .30), (12, 1.72, 3.6, .24)])
@part
def w_d(): storey(4, [(1, 1.72, 4.2, .16)])
@part
def i_up():                                                             # inside: lime wash, a line of paint at every storey
    L = [(-18, 0), (18, 0), (18, .08), (-18, .08)]; curved(ri, 0, HS, 3, WASH, [(L, M('plaster', '#ffffff', 'line'))], inw=True)
WX, W0, W1 = 5.9, .66, 1.58
HOLE = [(-WX, W0), (WX, W0), (WX, W1), (-WX, W1)]
@part
def w_win():
    curved(ro, 0, HS, 4, PAINT, [(blot(12, .5, 4, .3, 77), OLD[0])], [HOLE])
    x = .305; z0, z1 = 2.70, 3.045; r0 = 2.80                            # jambs, a sloping sill, a hood that throws the water off
    for s in (-1, 1):
        a, b = sorted((s * (x - .02), s * (x + .15))); blk(a, b, W0 - .03, W1, r0, z1 - .01, PALE, 'xXZ')
    prof([(2.72, W0 - .17), (z1 + .07, W0 - .17), (z1 + .08, W0 - .06), (2.70, W0 + .03)], PALE, -.47, .47, ends=(-1, 1))
    for s in (-1, 1): face([(s * .50, W1, z1 + .09), (0, W1 + .12, z1 + .13), (0, W1 + .34, z1 + .13), (s * .50, W1 + .17, z1 + .09)], PALE, (0, 0, 1)); face([(s * .50, W1 + .17, z1 + .09), (0, W1 + .34, z1 + .13), (0, W1 + .34, 2.72), (s * .50, W1 + .17, 2.72)], PALE, (0, 1, 0)); face([(s * .50, W1, z1 + .09), (0, W1 + .12, z1 + .13), (0, W1 + .12, 2.72), (s * .50, W1, 2.72)], PALE, (0, -1, 0)); face([(s * .50, W1, z1 + .09), (s * .50, W1 + .17, z1 + .09), (s * .50, W1 + .17, 2.72), (s * .50, W1, 2.72)], PALE, (s, 0, 0))
    face([(-x, W1, 2.72), (x, W1, 2.72), (x, W1, 3.0), (-x, W1, 3.0)], PALE, (0, -1, 0))
    z = 2.80; stick((-x, W0 + .05, z), (x, W0 + .05, z), (0, 1, 0), .07, .04, IRON); stick((-x, W1 - .02, z), (x, W1 - .02, z), (0, 1, 0), .07, .04, IRON); stick((0, W0, z), (0, W1, z), (1, 0, 0), .035, .035, IRON)
    for s in (-1, 1): stick((s * (x - .02), W0, z), (s * (x - .02), W1, z), (1, 0, 0), .06, .04, IRON)
    stick((-x, 1.13, z), (x, 1.13, z), (0, 1, 0), .03, .034, IRON); quads([([(-x, W0, z), (x, W0, z), (x, W1, z), (-x, W1, z)], (0, 0, 1))], GLASS)
@part
def i_win():                                                            # the same hole seen from inside: a deep splay
    U = 8.2; h = [(-U, W0 - .12), (U, W0 - .12), (U, W1 + .06), (-U, W1 + .06)]; L = [(-18, 0), (18, 0), (18, .08), (-18, .08)]; curved(ri, 0, HS, 3, WASH, [(L, M('plaster', '#ffffff', 'line'))], [h], inw=True)
    p = lambda u, v, d=0: (ri(v) * sin(math.radians(u)), v, ri(v) * cos(math.radians(u)) - d); A = [p(*q, .012) for q in h]; x = .305; B_ = [(-x, W0, 2.79), (x, W0, 2.79), (x, W1, 2.79), (-x, W1, 2.79)]
    for i, n in enumerate(((0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0))): j = (i + 1) % 4; face([A[i], A[j], B_[j], B_[i]], M('plaster', '#e8e4da', 'wash') if i else M('concrete', '#b9ae99'), n)


# ---------------------------------------------------------------- the ground floor: y 0 = the floor
rf = lambda v: 3.185 - .03 * v
rw = lambda v: 3.075 - .006 * v
T1 = [(-18, .50), (-12, .525), (-3, .485), (8.9, .515), (18, .50)]
T2 = [(-18, .59), (-14, .625), (-5, .58), (4, .63), (8.9, .60), (18, .59)]
SALT, WEED = lambda: M('block', '#d8d3c4'), lambda: M('block', '#5d5a48')
def foot(u0=-18., u1=18., nf=4):
    cut = lambda l: [(max(u0, min(u1, u)), v) for u, v in l if u0 - .01 <= u <= u1 + .01]
    def at(l, u):
        for (a, p), (b, q) in zip(l, l[1:]):
            if a <= u <= b: return p + (q - p) * (u - a) / (b - a)
    def under(l): return [(u0, -.12), (u1, -.12)] + ([(u1, at(l, u1))] + [p for p in l[::-1] if u0 < p[0] < u1] + [(u0, at(l, u0))])
    curved(rf, -.12, .95, nf, STONE, [(under(T2), SALT), (under(T1), WEED)], u0=u0, u1=u1)
    turned([(rf(.95), .95), (rw(1.03), 1.03)], PALE, nf, a0=math.radians(u0), a1=math.radians(u1))
def ground(seed, spots): foot(); curved(rw, 1.03, H0, 4, PAINT, [(blot(*s, seed * 9 + i), OLD[(seed + i) % 3]) for i, s in enumerate(spots)])
@part
def g_a(): ground(5, [(-7, 1.85, 6.5, .42)])
@part
def g_b(): ground(6, [(9, 1.55, 5, .26)])
@part
def g_c(): ground(7, [(0, 2.0, 7.5, .34)])
@part
def i_g():                                                              # inside: a painted foot, as on a ship
    curved(lambda v: RI, 0, H0, 3, WASH, [([(-18, 0), (18, 0), (18, 1.18), (-18, 1.18)], M('plaster', '#ffffff', 'dado')), ([(-18, 1.18), (18, 1.18), (18, 1.24), (-18, 1.24)], M('plaster', '#ffffff', 'line'))], inw=True)
@part
def plinth(): turned([(3.38, -.62), (3.34, .12), (3.15, .12)], STONE, 4, a0=-PI / 10, a1=PI / 10)
@part
def gate_side():                                                        # right of the door: 9 to 18 degrees, the jamb of the portal
    foot(8.9, 18., 1); curved(rw, 1.03, H0, 1, PAINT, [], u0=8.9, u1=18.)
    for i in range(5): y = i * .42; w = .73 if i % 2 else .645; blk(.47, w, y + (.005 if i else 0), y + .415, 2.94, 3.245 - .012 * (i % 2), PALE, 'xXyYZ')
@part
def gate_top():
    curved(rw, 2.1, H0, 2, PAINT, [], u0=-9.1, u1=9.1)
    for s in (-1, 1): face([(s * .76, 2.10, 3.25), (s * .12, 2.10, 3.25), (s * .15, 2.38, 3.25), (s * .76, 2.38, 3.25)], PALE, (0, 0, 1)); blk(*sorted((s * .7599, s * .76)), 2.10, 2.38, 2.90, 3.25, PALE, 'X' if s > 0 else 'x')
    quads([([(-.76, 2.10, 2.9), (.76, 2.10, 2.9), (.76, 2.10, 3.25), (-.76, 2.10, 3.25)], (0, -1, 0))], PALE); face([(-.12, 2.08, 3.28), (.12, 2.08, 3.28), (.16, 2.42, 3.28), (-.16, 2.42, 3.28)], PALE, (0, 0, 1))
    for s in (-1, 1): face([(s * .12, 2.08, 3.28), (s * .16, 2.42, 3.28), (s * .16, 2.42, 3.2), (s * .12, 2.08, 3.2)], PALE, (s, 0, 0))
    prof([(2.9, 2.38), (3.31, 2.40), (3.33, 2.46), (2.9, 2.56)], PALE, -.84, .84, ends=(-1, 1))
@part
def gate_step(): blk(-.66, .66, -.5, .012, 2.80, 3.44, PALE, 'xXYZ'); blk(-.84, .84, -.5, -.065, 3.44, 3.72, PALE, 'xXYZ')
def niche(s):                                                           # the wall inside, beside the door: flat, so that the switch has a place
    z = 2.795; a = math.radians(18); D_, L_, W_ = [(lambda n: lambda: M('plaster', '#ffffff', n))(n) for n in ('dado', 'line', 'wash')]
    for y0, y1, m in ((0, 1.18, D_), (1.18, 1.24, L_), (1.24, H0, W_)): face([(s * .49, y0, z), (s * .86, y0, z), (s * .86, y1, z), (s * .49, y1, z)], m, (0, 0, -1)); face([(s * .86, y0, z), (s * RI * sin(a), y0, RI * cos(a)), (s * RI * sin(a), y1, RI * cos(a)), (s * .86, y1, z)], m, (-s, 0, 0))
    face([(s * .49, 0, z), (s * .49, 2.1, z), (s * .49, 2.1, 2.95), (s * .49, 0, 2.95)], W_, (-s, 0, 0))
@part
def gate_in(): niche(1)
@part
def gate_intop(): face([(-.49, 2.1, 2.795), (.49, 2.1, 2.795), (.49, H0, 2.795), (-.49, H0, 2.795)], WASH, (0, 0, -1)); face([(-.49, 2.1, 2.795), (.49, 2.1, 2.795), (.49, 2.1, 2.95), (-.49, 2.1, 2.95)], WASH, (0, -1, 0))


# ---------------------------------------------------------------- the gallery. y 0 = underside of its floor
RT = RO * Q ** 3
@part
def corbel():                                                           # a tenth: a moulding, two brackets of stone
    turned([(RT + .055, -.72), (RT + .045, -.61), (RT, -.60)], PALE, 4, a0=-PI / 10, a1=PI / 10); turned([(RT + .01, -.22), (RT + .17, -.002)], PALE, 4, a0=-PI / 10, a1=PI / 10)
    S = [(RT + .02, -.60), (RT + .20, -.52), (RT + .46, -.20), (RT + .62, -.15), (RT + .62, -.004)]; w = .115
    for a in (-9, 9):
        c, s = cos(math.radians(a)), sin(math.radians(a)); T = lambda x, y, z: (x * c + z * s, y, -x * s + z * c)
        quads([([T(-w, y0, z0), T(w, y0, z0), T(w, y1, z1), T(-w, y1, z1)], T(0, -(z1 - z0), y1 - y0)) for (z0, y0), (z1, y1) in zip(S, S[1:])], PALE)
        for e in (-1, 1): quads([([T(e * w, y, z) for z, y in S + [(RT - .02, -.004)]], T(e, 0, 0))], PALE)
@part
def rail():                                                             # an eighteenth of the railing: a post with a knob, two rails, three bars. y 0 = the floor
    a = TAU / 18; p = v3((0, 0, 3.05)); q = v3((3.05 * sin(a), 0, 3.05 * cos(a))); up = lambda v, y: tuple(v + v3((0, y, 0)))
    stick((0, 0, 3.05), (0, .96, 3.05), (1, 0, 0), .042, .042, IRON); turned([(.0, .95), (.046, .99), (0, 1.04)], IRON, 4, at_=(0, 0, 3.05), smooth=True)
    stick(up(p, .93), up(q, .93), (q - p)[::-1] * v3((1, 0, -1)), .055, .022, IRON); stick(up(p, .50), up(q, .50), (0, 1, 0), .028, .028, IRON)
    for i in (1, 2): m = p + (q - p) * i / 3; stick(up(m, 0), up(m, .93), q - p, .018, .018, IRON)


# ---------------------------------------------------------------- the lantern. y 0 = its floor; eight posts at radius 2.5
RP = 2.5; AP = RP * cos(PI / 8); BW = RP * sin(PI / 8)
@part
def mast():                                                             # a post, on the axis z
    turned([(.085, 0), (.045, .20), (.045, 2.22), (.085, 2.42)], IRON, 4, at_=(0, 0, RP))
@part
def beam_(): blk(-BW, BW, 2.22, 2.42, AP - .035, AP + .035, IRON, 'yzZ')
@part
def bay():                                                              # glass between two posts, bars that cross
    w = BW - .05; blk(-w, w, .02, .52, AP - .02, AP + .02, IRON, 'zZ'); blk(-w, w, .52, .58, AP - .05, AP + .05, IRON, 'yYzZ'); blk(-w, w, 0, .07, AP - .04, AP + .04, IRON, 'YzZ')
    for s in (-1, 1): blk(-.30 + s * .44, .30 + s * .44, .14, .45, AP - .032, AP + .032, IRON, 'zZ')
    y0, y1 = .58, 2.22; h = y1 - y0; u = h * .5
    for s in (-1, 1):
        for k in (-1.5, -.5, .5, 1.5):                                     # lines x = s * (c + (y - y0) * m), cut at the sides
            m = w / h * 1.5; c = k * w - .5 * m * h; l = []
            for y in (y0, y1): l.append([c + (y - y0) * m, y])
            for p, q in ((0, 1), (1, 0)):
                if abs(l[p][0]) > w: X = math.copysign(w, l[p][0]); l[p] = [X, y0 + (X - c) / m]
            if y0 - 1e-6 <= l[0][1] < l[1][1] <= y1 + 1e-6 and l[1][1] - l[0][1] > .1: stick((s * l[0][0], l[0][1], AP), (s * l[1][0], l[1][1], AP), (0, 0, 1), .05, .030, IRON, flat=True)
    quads([([(-w, y0, AP), (w, y0, AP), (w, y1, AP), (-w, y1, AP)], (0, 0, 1))], GLASS)
DOME = [(2.74, 2.50), (2.32, 2.95), (1.48, 3.37), (.36, 3.58)]
@part
def dome():
    turned([(2.48, 2.40), (2.84, 2.40), (2.86, 2.51), (2.70, 2.53)], IRON, 16); turned(DOME, IRON, 16, smooth=True)
    for i in range(16):
        a = TAU * i / 16; c, s = cos(a), sin(a); T = lambda x, y, z: (x * c + z * s, y, -x * s + z * c); L = [(r + .034, y + .038) for r, y in DOME]; w = .040
        for (r0, y0), (r1, y1), (R0, Y0), (R1, Y1) in zip(DOME, DOME[1:], L, L[1:]):
            quads([([T(0, Y0, R0), T(e * w, y0 - .01, r0 - .01), T(e * w, y1 - .01, r1 - .01), T(0, Y1, R1)], T(e, .7 * (r0 - r1), .7 * (y1 - y0))) for e in (-1, 1)], IRON)
@part
def dome_in(): turned([(2.50, 2.41), (1.70, 3.02), (.50, 3.36), (0, 3.38)], M('sheet', '#ffffff', 'line'), 12, flip=-1, smooth=True)
@part
def vent():                                                             # the ball the hot air of the lamp went out by, the vane, the rod that takes the lightning
    turned([(.40, 3.54), (.26, 3.66), (.24, 3.86), (.36, 3.91), (.15, 4.02)], IRON, 8); turned([(.15, 4.00), (.29, 4.12), (.29, 4.34), (.13, 4.48), (.0, 4.50)], BRASS, 8, smooth=True)
    turned([(.024, 4.46), (0, 5.80)], BARE, 4); stick((-.34, 4.74, 0), (.34, 4.74, 0), (0, 1, 0), .022, .022, BARE); stick((0, 4.74, -.34), (0, 4.74, .34), (0, 1, 0), .022, .022, BARE)
    y = 5.16; a = math.radians(32); T = lambda x, v: (x * cos(a), y + v, x * sin(a)); both = lambda l: [quads([([T(*p) for p in l], (s * -sin(a), 0, s * cos(a)))], BARE) for s in (-1, 1)]
    both([(-.42, -.012), (.34, -.012), (.34, .012), (-.42, .012)]); both([(.34, -.06), (.50, 0), (.34, .06)]); both([(-.30, .01), (.22, .01), (.30, .09), (-.36, .09)]); both([(-.02, .11), (.22, .11), (-.02, .37)]); both([(-.06, .11), (-.06, .31), (-.26, .11)])      # a little ship


# ---------------------------------------------------------------- the lens on its iron table. Solid .9 x .7 x .9; y 0 = the floor
@part
def table_():
    turned([(.47, 0), (.47, .06), (.31, .16), (.30, .50), (.46, .61), (.47, .70), (.0, .70)], IRON, 10); turned([(.305, .31), (.335, .35), (.305, .39)], BRASS, 10)
    for i in range(6): a = TAU * (i + .5) / 6; c, s = cos(a), sin(a); T = lambda x, y, z: (x * c + z * s, y, -x * s + z * c); quads([([T(e * .014, .06, .44), T(e * .014, .10, .29), T(e * .014, .56, .29), T(e * .014, .60, .42), T(e * .014, .30, .315)], T(e, 0, 0)) for e in (-1, 1)], IRON)
@part
def lens():                                                             # y 0 = the table's top; the light stands at .28. Rings of glass, each a wedge, held by brass
    turned([(.475, 0), (.475, .07), (.40, .07)], BRASS, 10); P_ = [(.08, .435), (.17, .455), (.40, .455), (.52, .436), (.64, .405), (.76, .362), (.88, .308), (.99, .24)]
    L = []
    for (y0, r0), (y1, r1) in zip(P_, P_[1:]): L += [(r0 + .024, y0 + .006), (r1 + (.010 if y1 - y0 < .2 else .024), y1 - .012)]
    turned(L, GLASS, 10)
    for (y0, r0) in (P_[1], P_[2]): turned([(r0 + .016, y0 - .012), (r0 + .040, y0 - .003), (r0 + .016, y0 + .006)], BRASS, 10)
    for i in range(8):
        a = TAU * (i + .5) / 8; c, s = cos(a), sin(a); T = lambda x, y, z: (x * c + z * s, y, -x * s + z * c); w = .010
        for (y0, r0), (y1, r1) in ((P_[0], P_[2]), (P_[2], P_[4]), (P_[4], P_[7])): quads([([T(-w, y0, r0 + .036), T(w, y0, r0 + .036), T(w, y1, r1 + .036), T(-w, y1, r1 + .036)], T(0, r0 - r1, y1 - y0))] + [([T(e * w, y0, r0 + .036), T(e * w, y0, r0), T(e * w, y1, r1), T(e * w, y1, r1 + .036)], T(e, 0, 0)) for e in (-1, 1)], BRASS)
    turned([(.29, .985), (.28, 1.03), (.08, 1.10), (.06, 1.18), (.0, 1.20)], BRASS, 8)


# ---------------------------------------------------------------- the ladder: as high as it is, a length of 1.28 with four rungs; rungs at .30 + .32 i. z 0 = the rungs, seen from +z
@part
def rungs():
    for s in (-1, 1): x = s * .24; blk(x - .010, x + .010, -.30, .98, -.032, .032, IRON, 'xXzZ')
    for i in range(4): y = i * .32; quads([([(-.235, y + .017 * cos(TAU * j / 4), .017 * sin(TAU * j / 4)), (.235, y + .017 * cos(TAU * j / 4), .017 * sin(TAU * j / 4)), (.235, y + .017 * cos(TAU * (j + 1) / 4), .017 * sin(TAU * (j + 1) / 4)), (-.235, y + .017 * cos(TAU * (j + 1) / 4), .017 * sin(TAU * (j + 1) / 4))], (0, cos(TAU * (j + .5) / 4), sin(TAU * (j + .5) / 4))) for j in range(4)], BARE)
@part
def ladderend():                                                        # the last of it: two rungs more, y 0 = the first of them
    for s in (-1, 1): x = s * .24; blk(x - .010, x + .010, -.30, .14, -.032, .032, IRON, 'xXzZ')
    quads([([(-.235, .017 * cos(TAU * j / 4), .017 * sin(TAU * j / 4)), (.235, .017 * cos(TAU * j / 4), .017 * sin(TAU * j / 4)), (.235, .017 * cos(TAU * (j + 1) / 4), .017 * sin(TAU * (j + 1) / 4)), (-.235, .017 * cos(TAU * (j + 1) / 4), .017 * sin(TAU * (j + 1) / 4))], (0, cos(TAU * (j + .5) / 4), sin(TAU * (j + .5) / 4))) for j in range(4)], BARE)
@part
def horns():                                                            # what one holds on to over the edge: y 0 = the floor above
    for s in (-1, 1): L = [(s * .24, -.02, 0), (s * .24, .86, -.03), (s * .24, .86, -.17), (s * .24, .0, -.20)]; [stick(a, b, (1, 0, 0), .034, .034, IRON) for a, b in zip(L, L[1:])]


# ---------------------------------------------------------------- the boat: clinker-built, bow in +z, 4.1 long. Solids: a floor at .24, sides at +-.64
SH = lambda t: .62 + .16 * t * t
def sec(t, j):
    w = .72 * max(0, 1 - max(0, t) ** 2.6) ** .8 * (1 - .22 * t * t if t < 0 else 1); a = j * PI / 2; y = SH(t); return (w * sin(a) * (1 - .06 * cos(a)), y - cos(a) ** .55 * (y - .04 - .2 * max(0, t) ** 4))
BT = [-1, -.6, -.05, .38, .66, .86, 1]
bp = lambda t, j, o=0.: (lambda p: (p[0] + o * (1 if t < .99 else .4), p[1] - o * .3, t * 2.05))(sec(t, j))
@part
def boat_side():                                                        # the right half: six strakes, each lapped over the one below
    n = 5; J = [0, .32, .55, .74, .88, 1]; HULL, TOP = lambda: M('wood', '#ffffff', 'hull'), lambda: M('wood', '#ffffff', 'strake')
    for k in range(n):
        P, N, I = [], [], []
        for t in BT:
            a, b = v3(bp(t, J[k], .020)), v3(bp(t, J[k + 1], .002)); d = 1e-2; e = v3(bp(min(1, t + d), J[k], .02)) - v3(bp(max(-1, t - d), J[k], .02)); m = unit(np.cross(b - a, e)); m = m if m[0] > 0 or abs(m[0]) < .02 and m[1] < 0 else -m; P += [tuple(a), tuple(b)]; N += [tuple(m)] * 2
        for i in range(len(BT) - 1):
            q = i * 2; p = [v3(P[x]) for x in (q, q + 1, q + 3)]; I += [q, q + 1, q + 3, q, q + 3, q + 2] if float(np.cross(p[1] - p[0], p[2] - p[0]).dot(v3(N[q]))) > 0 else [q, q + 3, q + 1, q, q + 2, q + 3]
        K._raw(P, N, I, mk(TOP if k == n - 1 else HULL))
        if k: quads([([bp(t0, J[k], .020), bp(t1, J[k], .020), bp(t1, J[k], 0), bp(t0, J[k], 0)], (.2, -1, 0)) for t0, t1 in zip(BT, BT[1:])], M('wood', '#9a9a9a', 'hull'))
    for j0, j1 in ((.30, .68), (.68, 1)):                               # inside
        for t0, t1 in zip(BT, BT[1:]): face([bp(t0, j0, -.02), bp(t1, j0, -.02), bp(t1, j1, -.02), bp(t0, j1, -.02)], M('wood', '#8f7a5c'), (-1, .6, 0))
    for t0, t1 in zip(BT, BT[1:]):                                       # the rail on top of it
        A = [(sec(t, 1)[0] + o, SH(t) + h, t * 2.05) for t in (t0, t1) for o, h in ((-.045, .0), (-.045, .035), (.035, .035), (.035, -.03))]
        quads([([A[i], A[i + 1], A[i + 5], A[i + 4]], n_) for i, n_ in ((0, (-1, 0, 0)), (1, (0, 1, 0)), (2, (1, 0, 0)))], TOP)
    for t in (-.05, .38):                                     # ribs
        for j0, j1 in ((.36, .66), (.66, .97)):
            a, b = bp(t, j0, -.046), bp(t, j1, -.046); c, d = bp(t, j0, -.014), bp(t, j1, -.014); w = .022; z = lambda p, e: (p[0], p[1], p[2] + e * w)
            face([z(a, -1), z(a, 1), z(b, 1), z(b, -1)], M('wood', '#6f5c43'), (-1, .6, 0))
            for e in (-1, 1): face([z(a, e), z(b, e), z(d, e), z(c, e)], M('wood', '#6f5c43'), (0, 0, e))
@part
def boat():                                                             # keel, stem, stern, rudder, the boards one stands on
    TIM = lambda: M('wood', '#5b4a37'); o = [(s * (sec(-1, j)[0] + .012), sec(-1, j)[1]) for s, js in ((-1, (1, .77, .46, .2)), (1, (.2, .46, .77, 1))) for j in js]
    for z, n_ in ((-2.056, -1), (-2.0, 1)): face([(x, y, z) for x, y in o], M('wood', '#ffffff' if n_ < 0 else '#b9a98c', 'hull' if n_ < 0 else None), (0, 0, n_))
    face([(-.60, SH(-1) + .037, -2.075), (.60, SH(-1) + .037, -2.075), (.60, SH(-1) + .037, -1.98), (-.60, SH(-1) + .037, -1.98)], M('wood', '#ffffff', 'strake'), (0, 1, 0))
    blk(-.03, .03, -.05, .06, -2.06, 1.6, TIM, 'xXyz'); stick((0, -.02, 1.58), (0, .30, 2.03), (1, 0, 0), .06, .09, TIM); stick((0, .28, 2.02), (0, .86, 2.10), (1, 0, 0), .06, .10, TIM); blk(-.036, .036, .84, .885, 2.03, 2.17, TIM, 'xXYzZ')
    blk(-.022, .022, .02, .74, -2.30, -2.07, M('wood', '#ffffff', 'strake'), 'xXyYz')
    for i in range(4): x = -.36 + i * .24; quads([([(x - .11, .245, -1.72), (x + .11, .245, -1.72), (x + .11, .245, 1.25 - abs(x) * .6), (x - .11, .245, 1.25 - abs(x) * .6)], (0, 1, 0))], M('wood', shade('#a08a68', (.9, 1, .85, .96)[i])))
    quads([([(-.5, .236, -1.72), (.5, .236, -1.72), (.4, .236, 1.2), (-.4, .236, 1.2)], (0, 1, 0))], DARK)
@part
def thwart(): blk(-.5, .5, 0, .04, -.13, .13, M('wood', '#ffffff', 'strake'), 'yYzZ')
@part
def bollard():                                                          # solid .16 x .9 x .16; cast iron, set in a stone
    blk(-.24, .24, -.3, .05, -.24, .24, PALE, 'xXYzZ'); turned([(.14, .05), (.085, .15), (.080, .47), (.155, .55), (.15, .61), (0, .68)], IRON, 7)


# ---------------------------------------------------------------- the cottage
@part
def arch():                                                             # one half of a jamb, 1 high, on the right of an opening (x 0 = its edge): the board on the wall, half the lining
    prof([(0, 0), (.118, 0), (.118, -.085), (.10, -.085)], WOOD, 0, 1, 'y')
@part
def archtop(): prof([(0, -.0), (.118, .0), (.118, .085), (.10, .085)], WOOD)      # over it, 1 wide
@part
def sill(): prof([(0, -.05), (.10, -.09), (.20, -.09), (.20, -.045), (.02, .006)], PALE, ends=(-1, 1))
@part
def lintel(): prof([(.10, .07), (.145, .07), (.145, .30), (.10, .30)], PALE, ends=(-1, 1))
@part
def board(): prof([(0, .004), (.19, .004), (.19, .034), (0, .034)], WOOD, ends=(-1, 1))      # the window board inside
def sash(w, h, nx, ny):
    t = .05; z = .022
    for a, b, c, d in ((-w / 2 + .02, w / 2 - .02, .02, .02 + t), (-w / 2 + .02, w / 2 - .02, h - .02 - t, h - .02), (-w / 2 + .02, -w / 2 + .02 + t, .07, h - .07), (w / 2 - .02 - t, w / 2 - .02, .07, h - .07)): blk(a, b, c, d, -z, z, WOOD, 'xXyYzZ')
    for i in range(1, nx): x = -w / 2 + w * i / nx; blk(x - .018, x + .018, .07, h - .07, -.018, .018, WOOD, 'xXzZ')
    for i in range(1, ny): y = h * i / ny; blk(-w / 2 + .07, w / 2 - .07, y - .012, y + .012, -.016, .016, WOOD, 'yYzZ')
@part
def sash_w(): sash(1.7, 1.1, 4, 2)
@part
def sash_s(): sash(1., .9, 2, 2)
@part
def shutter():                                                          # .44 x 1.1, flat on the wall, hung on its left
    for i in range(3): x = .01 + i * .145; c = (.94, 1, .9)[i]; blk(x, x + .138, 0, 1.1, .012, .036, M('wood', shade('#ffffff', c), 'wood'), 'xXYZ')
    for y in (.16, .84): blk(.02, .42, y, y + .10, .036, .058, WOOD, 'yYZ'); blk(-.03, .20, y + .035, y + .065, .058, .066, M('steel', '#4a4540'), 'YZ')
@part
def chimney():                                                          # solid .55 x 2.1 x .55, y 0 = its foot; the slates meet it at 1.1
    blk(-.275, .275, .6, 1.84, -.275, .275, M('block', '#ffffff', 'wash'), 'xXzZ'); blk(-.33, .33, 1.84, 1.98, -.33, .33, PALE, 'xXyYzZ'); blk(-.295, .295, 1.60, 1.66, -.295, .295, PALE, 'xXyYzZ')
    turned([(.12, 1.98), (.10, 2.30), (.08, 2.30), (.07, 2.1), (0, 2.1)], M('plain', '#9a5636'), 7)
ND = 9
@part
def slates():                                                           # a slope, 1 wide, from the eave (z 0) up to the ridge (z -3.79): nine courses, each on the next. y 0 = its plane
    L = 3.79; d = L / ND; t = [1, .9, .97, .86, .95, .9, 1, .88, .94]
    for i in range(ND): z = -i * d; prof([(z, -.02), (z, .030), (z - d, .006)], M('block', shade('#ffffff', t[i]), 'slate'))
    quads([([(-.5, -.05, 0), (.5, -.05, 0), (.5, -.05, -L), (-.5, -.05, -L)], (0, -1, 0))], M('wood', '#8f7a5c')); prof([(.004, -.05), (.004, .028)], WOOD)
@part
def verge():                                                            # the board along its right end, and what closes the gable: y 0 and z 0 at the eave
    L = 3.79
    quads([([(.03, -.15, .03), (.03, .06, .03), (.03, .06, -L), (.03, -.15, -L)], (1, 0, 0)), ([(.03, -.15, .03), (.03, -.15, -L), (-.02, -.15, -L), (-.02, -.15, .03)], (0, -1, 0)), ([(.03, .06, .03), (.03, .06, -L), (-.03, .06, -L), (-.03, .06, .03)], (0, 1, 0)), ([(.03, -.15, .03), (.03, .06, .03), (-.03, .06, .03), (-.03, -.15, .03)], (0, 0, 1)), ([(-.03, -.15, .03), (-.03, .06, .03), (-.03, .06, -L), (-.03, -.15, -L)], (-1, 0, 0))], WOOD)
@part
def ridge(): prof([(.16, -.055), (.05, .03), (-.05, .03), (-.16, -.055)], M('concrete', '#6c6a66'), ends=(-1, 1))
@part
def gutter(): prof([(.0, .0), (.02, -.055), (.08, -.07), (.13, -.03), (.135, .02)], M('bare', '#9a978c')); prof([(.135, .02), (.122, .02), (.118, -.02), (.075, -.055), (.03, -.045), (.012, .0)], M('bare', '#77746a'))
@part
def pipe_(): tube([(0, 2.86, .565), (0, 2.72, .50), (0, 2.42, .07), (0, .25, .07), (0, .08, .16)], .038, M('bare', '#9a978c'), seg=4, res=1, smooth_=False); blk(-.06, .06, 1.2, 1.235, 0, .115, M('steel', '#4a4540'), 'xXyYZ')

run('lighthouse')
