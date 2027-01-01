"""The yard of the grinder (src/art/grinder.js): ramp, posts, trusses and roof, the letters on it, the crane, pressed cars, the hut of the operator, the sign by the road. What one bumps into: src/art/grinder.js"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
YEL, DARK, INK, IRON, WORN, OXIDE, KERB = '#bd8529', '#3d3a35', '#1d1b18', '#77746b', '#aaa69a', '#7a4632', '#98907f'

# ------------------------------------------------------------------ cheap shapes (as in site_crusher.py)
def patch(fs, mat, sharp=50):
    """[(corners, roughly where it looks), ...]: corners in the same place are one, so edges flatter than `sharp` are shaded round"""
    V, at_, I = [], {}, []
    for p, n in fs:
        p = [v3(q) for q in p]; k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); p = p if k.dot(v3(n)) > 0 else p[::-1]; f = []
        for q in p:
            key = tuple(np.round(q, 5)); f.append(at_.setdefault(key, len(V)))
            if f[-1] == len(V): V.append(tuple(map(float, q)))
        I.append(f)
    me = bpy.data.meshes.new('p'); me.from_pydata([g(v) for v in V], [], I); o = bpy.data.objects.new('p', me); F.put(o, mat); o['sharp'] = sharp; me.polygons.foreach_set('use_smooth', [True] * len(I)); return take(o)
def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTFK', tf=None):
    """a box with only some of its faces. F +z, K -z, T up, B down, L -x, R +x. tf: f(point) -> point, to turn it"""
    t = tf or (lambda p: p); P = lambda *q: [t(v3(p)) for p in q]; m = t(v3([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]))
    f = {'F': P((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 'K': P((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), 'T': P((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), 'B': P((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), 'L': P((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), 'R': P((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0))}
    return patch([(f[s], sum(f[s]) / 4 - m) for s in sides], mat, 20)
def spin(axis, deg, at_=(0, 0, 0)):
    a = math.radians(deg); c, s = cos(a), sin(a); o = v3(at_); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    def f(p): q = v3(p) - o; r = q.copy(); r[i] = q[i] * c - q[j] * s; r[j] = q[i] * s + q[j] * c; return r + o
    return f
def pipe(P, rad, mat, k=5, caps=True):
    """a hose or rod through the points, k sides, exact normals: 2 k triangles a piece"""
    P = [v3(p) for p in P]; n = len(P); t = [unit((P[min(i + 1, n - 1)] - P[i]) + (P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (0, 1, 0) if abs(t[0][1]) < .9 else (1, 0, 0))); V, N, I = [], [], []
    for i in range(n):
        u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u)
        for j in range(k): a = j / k * TAU; q = u * cos(a) + w * sin(a); V.append(P[i] + q * rad); N.append(q)
        if i: o = (i - 1) * k; I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + j, o + k + (j + 1) % k, o + k + j)]
    if caps:
        for e, s in ((0, -1), (n - 1, 1)):
            o = len(V); V += [V[e * k + j] for j in range(k)]; N += [t[e] * s] * k
            for j in range(1, k - 1): I += [o, o + j + 1, o + j] if s < 0 else [o, o + j, o + j + 1]
    K._raw(V, N, I, mat)
def bow(P, n=3):
    P = [v3(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; r = [P[0]]
    for i in range(1, len(Q) - 2):
        for k in range(1, n + 1): s = k / n; a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3))
    return r
def stud(p, n, rad, mat, k=4, high=.5):
    """the head of a rivet or a screw: a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); t = p + n * rad * high; c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    K._raw([t] + c, [n] + [unit(n + (q - p) / rad * .9) for q in c], [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)
def turned(pts, at_, mat, axis='y', seg=12, sharp=35):
    """[(radius, height), ...] turned about an axis, only what is drawn, seen from outside when the points go upwards"""
    i, j, k = {'y': (2, 0, 1), 'x': (1, 2, 0), 'z': (0, 1, 2)}[axis]; o = v3(at_); l = []
    def p(r, h, a): q = np.zeros(3); q[i] = r * cos(a); q[j] = r * sin(a); q[k] = h; return q + o
    for s in range(seg):
        a, b = s / seg * TAU, (s + 1) / seg * TAU
        for (r0, h0), (r1, h1) in zip(pts, pts[1:]):
            f = [p(r0, h0, a), p(r0, h0, b), p(r1, h1, b), p(r1, h1, a)]
            if r0 < 1e-6: f = f[1:]
            elif r1 < 1e-6: f = f[:3]
            n = np.zeros(3); m = (a + b) / 2; n[i] = cos(m) * (h1 - h0); n[j] = sin(m) * (h1 - h0); n[k] = r0 - r1; l.append((f, n))
    patch(l, mat, sharp)
def stripes(x0, x1, y0, y1, f, n, mats, w=.26, lean=1.):
    """a flat field painted in slanting bands. f(x, y): where that is, n: where it looks. mats(k): what band k is made of"""
    A = {}; k0 = math.floor((x0 - lean * y1) / w) - 1; k1 = math.ceil((x1 - lean * y0) / w) + 1
    for k in range(k0, k1):
        q = [(k * w + lean * y0, y0), ((k + 1) * w + lean * y0, y0), ((k + 1) * w + lean * y1, y1), (k * w + lean * y1, y1)]
        for lim, s in ((x0, 1), (x1, -1)):
            r = []
            for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
                d0, d1 = (ax - lim) * s, (bx - lim) * s
                if d0 >= 0: r.append((ax, ay))
                if d0 * d1 < 0: t = d0 / (d0 - d1); r.append((lim, ay + (by - ay) * t))
            q = r
            if not q: break
        if len(q) > 2: m = mats(k); A.setdefault(m, []).append(([f(x, y) for x, y in q], n))
    for m, l in A.items(): patch(l, m, 20)
def dirty(c, foot=.55, k=.45):
    """paint with dirt and oil climbing up from the ground. The same function for the same numbers, or every piece would be a material of its own"""
    key = (c, foot, k)
    if key not in DIRT:
        r0 = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        def f(p, n): s = 1 - k * max(0., 1 - float(p[1]) / foot) ** 1.2; return '#' + ''.join(f'{int(v * (1 - (1 - s) * (1, 1.08, 1.2)[i])):02x}' for i, v in enumerate(r0))
        DIRT[key] = f
    return DIRT[key]
DIRT = {}


def both(c, n, mat): patch([(c, n), (c, tuple(-v for v in n))], mat, 20)
def stick(a, b, side, w, t, mat):
    """a flat bar from a to b without ends, w wide towards `side`, t thick: 8 triangles; t 0: a strip seen from both sides, 4"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); u = np.cross(d, s); s = s * w / 2; u = u * t / 2
    if not t: return [both([a - s, b - s, b + s, a + s], tuple(np.cross(d, s)), mat)]
    patch([([a + p, b + p, b + q, a + q], p + q) for p, q in ((s + u, s - u), (s - u, -s - u), (-s - u, -s + u), (-s + u, s + u))], mat, 20)


# ------------------------------------------------------------------ the roof and what carries it
@part
def pad():
    """under a post: .5 x .12 x .5"""
    c, d = M('concrete', KERB), M('steel', DARK); a, b = .25, .225; patch([([(-a, -.1, a), (a, -.1, a), (a, .09, a), (-a, .09, a)], (0, 0, 1)), ([(-a, -.1, -a), (a, -.1, -a), (a, .09, -a), (-a, .09, -a)], (0, 0, -1)), ([(a, -.1, -a), (a, -.1, a), (a, .09, a), (a, .09, -a)], (1, 0, 0)), ([(-a, -.1, -a), (-a, -.1, a), (-a, .09, a), (-a, .09, -a)], (-1, 0, 0)), ([(-b, .12, -b), (b, .12, -b), (b, .12, b), (-b, .12, b)], (0, 1, 0))] + [([(a * x0, .09, a * z0), (a * x1, .09, a * z1), (b * x1, .12, b * z1), (b * x0, .12, b * z0)], (x0 + x1, 1, z0 + z1)) for x0, z0, x1, z1 in ((-1, 1, 1, 1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, -1, -1, 1))], c)
    crate(-.19, .19, .12, .145, -.17, .17, d, 'LRTFK')
    for x in (-.15, .15):
        for z in (-.125, .125): stud((x, .145, z), (0, 1, 0), .026, M('bare', WORN), 5, .9)
@part
def post():
    """6.05 high from the top of its foot: two channels with flat bars zigzag between them, riveted"""
    m, d, r = M('steel', '#ffffff', 'iron'), M('steel', '#d8d4cc', 'iron'), M('steel', '#b8b2a6', 'iron'); H = 6.05
    for s in (-1, 1):
        patch([([(s * .11, 0, -.085), (s * .11, 0, .085), (s * .11, H, .085), (s * .11, H, -.085)], (s, 0, 0)), ([(s * .098, 0, -.075), (s * .098, 0, .075), (s * .098, H, .075), (s * .098, H, -.075)], (-s, 0, 0))] + [([(s * .11, 0, e * .085), (s * .045, 0, e * .085), (s * .045, H, e * .085), (s * .11, H, e * .085)], (0, 0, e)) for e in (-1, 1)] + [([(s * .098, 0, e * .075), (s * .045, 0, e * .075), (s * .045, H, e * .075), (s * .098, H, e * .075)], (0, 0, -e)) for e in (-1, 1)], m, 20)
        plate([(0, 0), (.075, 0), (.0, .24)] if s > 0 else [(0, 0), (.0, .24), (-.075, 0)], .014, (s * .11, 0, 0), m, r=0)
    for e in (-1, 1):
        crate(-.105, .105, 0, .30, *sorted((e * .085, e * .094)), d, 'TLR' + ('F' if e > 0 else 'K')); crate(-.105, .105, H - .34, H, *sorted((e * .085, e * .094)), d, 'BLR' + ('F' if e > 0 else 'K'))
        y = .34; k = 1
        while y < H - .40: both([(-k * .078, y, e * .087), (-k * .078 + .0, y + .045, e * .087), (k * .078, y + .465, e * .087), (k * .078, y + .42, e * .087)], (0, 0, e), d); y += .455; k = -k
        for v in (.07, .24):
            for x in (-.078, .078): stud((x, v, e * .094), (0, 0, e), .016, r)
        for v in (.58, 1.035, 1.49, 1.945):
            for x in (-.078, .078): stud((x, v, e * .087), (0, 0, e), .014, r)
    crate(-.14, .14, H, H + .025, -.13, .13, m, 'LRFKB')
@part
def brace():
    """from a post up to the truss: origin at the face of the post, goes .62 along x and .62 up"""
    stick((.0, 0, 0), (.62, .62, 0), (0, 0, 1), .07, .05, M('steel', '#ffffff', 'iron')); plate([(0, -.10), (.16, .05), (.10, .16), (0, .12)], .012, (0, 0, 0), M('steel', '#d8d4cc', 'iron'), r=0)
TY = lambda x: .135 + .05 * x                                            # the under side of the roof over the top of the posts
@part
def truss():
    """between two posts. Origin: the top of the posts, in the middle; it hangs .62 down, its upper side leans with the roof"""
    m, d, r = M('steel', '#ffffff', 'iron'), M('steel', '#d8d4cc', 'iron'), M('steel', '#b8b2a6', 'iron'); w = 2.90
    for a, b in (((-3.55, TY(-3.55) - .06, 0), (3.55, TY(3.55) - .06, 0)), ((-2.79, -.60, 0), (2.79, -.60, 0))): stick(a, b, (0, 1, 0), .10, .09, m)
    xs = span(-2.72, 2.72, 8)
    for i in range(8): a, b = (xs[i], -.58), (xs[i + 1], TY(xs[i + 1]) - .08); a, b = ((xs[i], TY(xs[i]) - .08), (xs[i + 1], -.58)) if i % 2 else (a, b); stick((*a, .0), (*b, .0), (0, 0, 1), .055, .035, m)
    for i in range(1, 8, 2):
        x = xs[i]; plate([(x - .17, TY(x) - .03), (x + .17, TY(x) - .03), (x + .10, TY(x) - .24), (x - .10, TY(x) - .24)], .11, (0, 0, 0), d, r=0)
    for i in range(0, 9, 2):
        x = xs[i]; plate([(x - .16 * (i > 0), -.635), (x + .16 * (i < 8), -.635), (x + .09 * (i < 8), -.44), (x - .09 * (i > 0), -.44)], .11, (0, 0, 0), d, r=0)
@part
def purlin():
    """one metre along z, a Z of steel, its upper side at y 0"""
    m = M('steel', '#ffffff', 'iron'); patch([([(x0, y0, -.5), (x0, y0, .5), (x1, y1, .5), (x1, y1, -.5)], n) for x0, y0, x1, y1, n in ((.0, 0, .0, -.13, (1, 0, 0)), (.0, 0, .0, -.13, (-1, 0, 0)), (.0, -.13, .05, -.13, (0, -1, 0)), (.0, -.13, .05, -.13, (0, 1, 0)))], m)
@part
def sheet1():
    """a sheet of the roof, 1.06 wide along x and one metre long; the game lays it down"""
    ribs(1.075, 1, .53, .05, .36, .08, M('sheet', '#ffffff', 'tin'), (0, 0, 0), True, True)
@part
def fascia():
    """the board along the edge of the roof, 1 m: origin at the under side of the sheets, it stands out towards +z"""
    m, t = M('sheet', '#ffffff', 'band'), M('sheet', '#ffffff', 'trim'); patch([([(-.5, -.25, .03), (.5, -.25, .03), (.5, .12, .03), (-.5, .12, .03)], (0, 0, 1)), ([(-.5, -.25, .015), (.5, -.25, .015), (.5, .12, .015), (-.5, .12, .015)], (0, 0, -1))], m); patch([([(-.5, y0, .03), (.5, y0, .03), (.5, y0, .06), (-.5, y0, .06)], (0, -1, 0)) for y0 in (-.27, .09)] + [([(-.5, y0, .06), (.5, y0, .06), (.5, y0 + .05, .06), (-.5, y0 + .05, .06)], (0, 0, 1)) for y0 in (-.27, .09)] + [([(-.5, y0 + .05, .06), (.5, y0 + .05, .06), (.5, y0 + .05, .0), (-.5, y0 + .05, .0)], (0, 1, 0)) for y0 in (-.27, .09)], t)


# ------------------------------------------------------------------ the letters, 1.2 high, and the wheel with the teeth behind them
S_ = .25                                                                # how wide a stroke is
def letter(boxes, w):
    """strokes as convex fields [(x, y), ...]: sides and back of steel, in front a field of light in a dark rim"""
    st, rim, lit = M('steel', '#ffffff', 'rim'), M('steel', '#ffffff', 'edge'), M('glow', '#ffb348'); z0, z1 = -.10, .10; seen = {}
    for p in boxes:
        for a, b in zip(p, p[1:] + p[:1]): k = tuple(sorted((tuple(np.round(a, 3)), tuple(np.round(b, 3))))); seen[k] = seen.get(k, 0) + 1
    F_, L_, G_ = [], [], []
    for p in boxes:
        m = sum(v3((*q, 0)) for q in p) / len(p); F_.append(([(*q, z1) for q in p], (0, 0, 1))); G_.append(([(*q, z0) for q in p], (0, 0, -1))); q_ = []
        n = len(p); inner = []
        for i in range(n):                                              # the field of light is drawn in from the outer edges only
            a, b, c = p[i - 1], p[i], p[(i + 1) % n]; o = np.zeros(2)
            for u, v in ((a, b), (b, c)):
                if seen[tuple(sorted((tuple(np.round(u, 3)), tuple(np.round(v, 3)))))] == 1: d = np.array([v[0] - u[0], v[1] - u[1]]); l = math.hypot(*d); N = np.array([-d[1], d[0]]) / l; o += N * .042 * (1 if N.dot(np.array([m[0] - u[0], m[1] - u[1]])) > 0 else -1)
            inner.append((b[0] + o[0], b[1] + o[1]))
        L_.append(([(*q, z1 + .012) for q in inner], (0, 0, 1)))
        for a, b in zip(p, p[1:] + p[:1]):
            if seen[tuple(sorted((tuple(np.round(a, 3)), tuple(np.round(b, 3)))))] == 1: d = v3((b[0] - a[0], b[1] - a[1], 0)); N = v3((-d[1], d[0], 0)); N = N if N.dot(v3((*a, 0)) - m) > 0 else -N; G_.append(([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], N))
    patch(F_, rim, 20); patch(G_, st, 20); patch(L_, lit, 20)
H_, W_, C_ = 1.2, .78, .15                                               # high, wide, how much of a corner is cut
LETTERS = {
    'G': [[(0, C_), (S_, S_ + .0), (S_, H_ - S_), (0, H_ - C_)], [(0, H_ - C_), (S_, H_ - S_), (W_ - S_ * .2, H_ - S_), (W_, H_ - C_), (W_ - C_, H_), (C_, H_)], [(0, C_), (C_, 0), (W_, 0), (W_, S_), (S_, S_)], [(W_ - S_, S_), (W_, S_), (W_, .64), (W_ - S_, .64)], [(W_ - S_ - .15, .44), (W_ - S_, .44), (W_ - S_, .64), (W_ - S_ - .15, .64)]],
    'R': [[(0, 0), (S_, 0), (S_, .42), (0, .42)], [(0, .42), (S_, .42), (S_, .64), (0, .64)], [(0, .64), (S_, .64), (S_, H_ - S_), (0, H_ - S_)], [(0, H_ - S_), (S_, H_ - S_), (W_ - S_, H_ - S_), (W_, H_ - C_), (W_ - C_, H_), (0, H_)], [(W_ - S_, .64), (W_, .64 - .07), (W_, H_ - C_), (W_ - S_, H_ - S_)], [(S_, .42), (W_ - .2, .42), (W_, .57), (W_ - S_, .64), (S_, .64)], [(W_ - .24, 0), (W_ + .02, 0), (W_ - .2, .42), (W_ - .46, .42)]],
    'I': [[(0, 0), (S_ + .02, 0), (S_ + .02, H_), (0, H_)]],
    'N': [[(0, 0), (S_, 0), (S_, H_ - .44), (S_, H_), (0, H_)], [(W_ - S_ + .04, .44), (W_ - S_ + .04, 0), (W_ + .04, 0), (W_ + .04, H_), (W_ - S_ + .04, H_)], [(S_, H_ - .44), (W_ - S_ + .04, .0), (W_ - S_ + .04, .44), (S_, H_)]],
    'D': [[(0, 0), (S_, 0), (S_, S_), (S_, H_ - S_), (S_, H_), (0, H_)], [(S_, H_ - S_), (W_ - S_, H_ - S_), (W_, H_ - C_ - .08), (W_ - C_ - .08, H_), (S_, H_)], [(S_, 0), (W_ - C_ - .08, 0), (W_, C_ + .08), (W_ - S_, S_), (S_, S_)], [(W_ - S_, S_), (W_, C_ + .08), (W_, H_ - C_ - .08), (W_ - S_, H_ - S_)]],
    'E': [[(0, 0), (S_, 0), (S_, S_), (S_, .48), (S_, .70), (S_, H_ - S_), (S_, H_), (0, H_)], [(S_, 0), (W_ - .06, 0), (W_ - .06, S_), (S_, S_)], [(S_, .48), (W_ - .16, .48), (W_ - .16, .70), (S_, .70)], [(S_, H_ - S_), (W_ - .06, H_ - S_), (W_ - .06, H_), (S_, H_)]],
}
for k_, l_ in LETTERS.items():
    def f_(l=l_): letter(l, W_)
    f_.__name__ = 'l_' + k_; part(f_)
def teeth(R, n, t, y0, mat, edge, seg_=1):
    """the upper part of a wheel with hooks, cut off at y0 (its middle is 0): a flat plate t thick"""
    o = []
    for k in range(n):
        a = -k / n * TAU
        for r, b in ((.84, .02), (1.0, -.02), (.985, -.13), (.86, -.30)): o.append((R * r * cos(a + b), R * r * sin(a + b)))
    q = []
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        if ay >= y0: q.append((ax, ay))
        if (ay - y0) * (by - y0) < 0: u = (ay - y0) / (ay - by); q.append((ax + (bx - ax) * u, y0))
    def col(p, n_): r = math.hypot(float(p[0]), float(p[1])) / R; return '#d0c9b8' if r > .95 else '#ffffff'
    plate(q, t, (0, 0, 0), M('steel', col, 'wheel'), r=0)
@part
def wheel():
    """behind the letters: 1.75 big, its middle at y 0, open below -.45"""
    teeth(1.78, 14, .09, -.45, None, None); d = M('steel', '#ffffff', 'edge'); a = span(-.25, PI + .25, 16); r0, r1 = 1.16, 1.30; patch([([(r0 * cos(p), r0 * sin(p), .052), (r1 * cos(p), r1 * sin(p), .052), (r1 * cos(q), r1 * sin(q), .052), (r0 * cos(q), r0 * sin(q), .052)], (0, 0, 1)) for p, q in zip(a, a[1:])], d)
    for i in range(7): b = (i + .5) / 7 * PI; stud((1.23 * cos(b), 1.23 * sin(b), .052), (0, 0, 1), .05, M('steel', '#ffffff', 'rim'), 6, .4)
@part
def wheel2():
    """on the sign by the road: the same, small, seen from both sides. Its middle is at y 0, open below"""
    teeth(.78, 12, .10, .0, None, None)
    for e in (-1, 1): a = span(0, PI, 10); patch([([(.44 * cos(p), .44 * sin(p), e * .052), (.53 * cos(p), .53 * sin(p), e * .052), (.53 * cos(q), .53 * sin(q), e * .052), (.44 * cos(q), .44 * sin(q), e * .052)], (0, 0, e)) for p, q in zip(a, a[1:])], M('steel', '#ffffff', 'edge'))
@part
def scaffold():
    """behind the letters, 6.3 wide: two rails, legs down to the roof (y 0 the under side of the letters, the roof .35 .. .7 lower), stays to the back"""
    m = M('steel', '#ffffff', 'iron')
    for y in (.12, .98): stick((-3.15, y, -.14), (3.15, y, -.14), (0, 1, 0), .08, .06, m)
    for i, x in enumerate((-2.9, -1.45, 0, 1.45, 2.9)): yb = -.52 + .05 * x; stick((x, yb, -.20), (x, 1.05, -.20), (1, 0, 0), .07, .06, m); stick((x, .95, -.22), (x, yb, -1.25), (1, 0, 0), .05, .04, m); crate(x - .11, x + .11, yb - .02, yb + .01, -1.36, -1.12, m, 'TF')
    for a, b in ((-2.9, -1.45), (1.45, 2.9)): stick((a, -.4, -.235), (b, .9, -.235), (0, 1, 0), .05, 0, m); stick((a, .9, -.235), (b, -.4, -.235), (0, 1, 0), .05, 0, m)
@part
def swag():
    """two metres of wire with three bulbs"""
    f = lambda t: (-1 + 2 * t, -.22 * (1 - (2 * t - 1) ** 2), 0); pipe([f(t) for t in span(0, 1, 4)], .009, M('plastic', '#26231f'), 3, False)
    for t in (.167, .5, .833): x, y, _ = f(t); turned([(.022, -.075), (.022, .01)], (x, y, 0), M('plastic', '#3a342c'), 'y', 3); turned([(.0, -.165), (.042, -.125), (.022, -.075)], (x, y, 0), M('glow', '#ffd48a'), 'y', 5)


# ------------------------------------------------------------------ the ramp. Origin: under its upper end, in the middle; it runs 9.3 m towards +z
DECK = lambda z: 1.4397 - .15208 * z
@part
def ramp():
    rnd = random.Random(9); st, br, dk, ink, y = M('steel', DARK), M('bare', WORN), M('concrete', '#5d564b'), M('steel', INK), M('steel', YEL); L = 9.27; zs = span(0, 8.95, 8); tone = [.88 + .2 * rnd.random() for _ in range(12)]
    def col(p, n):                                                      # dark where tyres went, darker where something dripped
        x, z = float(p[0]), float(p[2]); k = tone[min(7, max(0, int(z / L * 8)))] * (1 - .42 * max(0, 1 - abs(abs(x) - .76) / .40)) * (1 - .30 * max(0, 1 - abs(x - .2) / .9) * max(0, 1 - z / 2.5)); return '#' + ''.join(f'{int(min(255, v * k)):02x}' for v in (150, 142, 126))
    top, xs = M('concrete', col), (-1.62, -1.16, -.98, -.54, -.36, .36, .54, .98, 1.16, 1.62); patch([([(a, DECK(z0), z0), (b, DECK(z0), z0), (b, DECK(z1), z1), (a, DECK(z1), z1)], (0, 1, .15)) for z0, z1 in zip(zs, zs[1:]) for a, b in zip(xs, xs[1:])], top)
    for z in zs[2:-1:2]: patch([([(-1.62, DECK(z - .016) + .004, z - .016), (1.62, DECK(z - .016) + .004, z - .016), (1.62, DECK(z + .016) + .004, z + .016), (-1.62, DECK(z + .016) + .004, z + .016)], (0, 1, .15))], M('plain', '#2e2a24'))      # joints
    for i in range(13):                                                 # flat bars for tyres to hold on to, two are gone
        z = .55 + i * .62
        if i in (4, 9): continue
        patch([([(-1.5, DECK(a) + h, a), (1.5, DECK(a) + h, a), (1.5, DECK(b) + k, b), (-1.5, DECK(b) + k, b)], n) for a, b, h, k, n in ((z - .035, z - .022, .002, .016, (0, 1, -1)), (z - .022, z + .022, .016, .016, (0, 1, .15)), (z + .022, z + .035, .016, .002, (0, 1, 1)))], br)
    crate(-1.62, 1.62, 1.32, 1.452, -.005, .10, br, 'T'); patch([([(-1.62, .0, L), (1.62, .0, L), (1.62, DECK(8.95) + .008, 8.95), (-1.62, DECK(8.95) + .008, 8.95)], (0, 1, .1))], br)
    # a steel channel along both edges, striped, with rivets, bent where somebody missed
    for s in (-1, 1):
        X = lambda x, z: s * (x + (.05 if 5.1 < z < 6.3 else 0)); Z = [0, 1.9, 3.8, 5.0, 5.7, 6.4, 7.7, L]; t = lambda z: max(.05, DECK(z) + .085); b = lambda z: max(.0, DECK(z) - .13)
        for a, c in zip(Z, Z[1:]): patch([([(X(1.62, a), t(a), a), (X(1.78, a), t(a), a), (X(1.78, c), t(c), c), (X(1.62, c), t(c), c)], (0, 1, 0)), ([(X(1.62, a), b(a), a), (X(1.62, c), b(c), c), (X(1.62, c), t(c), c), (X(1.62, a), t(a), a)], (-s, 0, 0))], br)
        stripes(0, L, 0, 1, lambda z, v: (X(1.78, z), b(z) + (t(z) - b(z)) * v, z), (s, 0, 0), lambda k: br if (k * 7919 + s) % 6 == 0 else y if k % 2 else ink, .42, .2)
        for z in [.3 + 1.05 * i for i in range(8)]: stud((X(1.70, z), t(z), z), (0, 1, 0), .022, st, 5)
        # the side: poured between boards, pillars, a foot
        K = lambda z: max(.02, DECK(z) - .13); g0 = M('concrete', '#857d6f'); zz = [0, 1.55, 3.1, 4.65, 6.2, 8.3]; patch([([(s * 1.70, -.1, a), (s * 1.70, -.1, c), (s * 1.70, K(c), c), (s * 1.70, K(a), a)], (s, 0, 0)) for a, c in zip(zz, zz[1:])], g0)
        for z in (.12, 1.55, 3.1, 4.65, 6.2): h = K(z + .12); crate(*sorted((s * 1.70, s * 1.77)), -.1, h, z - .12, z + .12, M('concrete', KERB), ('R' if s > 0 else 'L') + 'FK')
        for z in (.85, 2.3, 3.85): h = K(z) * .5; patch([([(s * 1.704, h, z - .35), (s * 1.704, h, z + .35), (s * 1.704, h + .03, z + .35), (s * 1.704, h + .03, z - .35)], (s, 0, 0))], dk)


# ------------------------------------------------------------------ cars that were pressed: 1.6 x .935 x 1.15, origin under the middle
def bale(seed, folds):
    """one car, one paint: three flat bands as the press left them, two long folds round it where the metal is bare, a few torn lips"""
    rnd = random.Random(seed); hx, hz = .80, .575; u = lambda a, b: a + (b - a) * rnd.random(); m0, m1 = u(-.35, -.12), u(-.3, .3)
    R = [(-hx, hz, 1, 1), (m0, hz, 0, 1), (m0 + .55, hz, 0, 1), (hx, hz, 1, 1), (hx, u(-.2, .2), 1, 0), (hx, -hz, 1, 1), (m1, -hz, 0, 1), (-hx, -hz, 1, 1), (-hx, u(-.2, .2), 1, 0)]; n = len(R); L = []
    at = lambda i, y, d: (R[i][0] - math.copysign(d, R[i][0]) * R[i][2], y, R[i][1] - math.copysign(d, R[i][1]) * R[i][3]); out = [u(.0, .012) if R[i][2] + R[i][3] == 1 else u(.008, .05) for i in range(n)]
    L.append([at(i, 0, out[i] + .02) for i in range(n)])
    for y in folds:                                                     # its lower lip, how deep, its upper lip: it wanders a little
        w = [y + u(-.065, .065) for i in range(n)]; g = [u(.010, .046) for i in range(n)]; L += [[at(i, w[i] - g[i], out[i] + u(-.004, .016)) for i in range(n)], [at(i, w[i], out[i] + u(.035, .085)) for i in range(n)], [at(i, w[i] + g[i], out[i] + u(-.004, .016)) for i in range(n)]]
    L.append([at(i, .942 - u(0, .010), out[i] + u(.005, .05)) for i in range(n)])
    paint = [M('steel', c, 'paint') for c in ('#ffffff', '#f1eee8', '#e4e0d8')]; rust, bare = M('steel', '#6b4632'), M('bare', '#8d7a66'); A = {}; add = lambda f, m, lk: A.setdefault(m, []).append((f, lk))
    for j in range(7):
        for i in range(n):
            k = (i + 1) % n; s = (0, 0, 0, 1, 1, 2, 2, 3, 3)[i]; lk = ((0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0))[s]; fold = j % 3; m = paint[(s + j // 3 * 2 + seed) % 3] if not fold else (rust if fold == 1 else bare) if (i * 2 + j + seed) % 7 else paint[2]; add([L[j][i], L[j][k], L[j + 1][k], L[j + 1][i]], m, (lk[0], (0, .8, -.8)[fold], lk[2]))
    mid = (m0 * .3, .930, .04)
    for i in range(n): add([L[7][i], L[7][(i + 1) % n], mid], paint[i // 5], (0, 1, 0))
    for i in range(1, n - 1): add([L[0][0], L[0][i], L[0][i + 1]], rust, (0, -1, 0))      # the one on top of another hangs over a little
    for m, l in A.items(): patch(l, m, 24)
    for x, e in ((m0 - .22, 1), (m1 + .2, -1)): stick((x, .946, e * .10), (x + .1, .948, e * .48), (1, 0, 0), .035, .0, bare)      # creases of the roof
    for i in range(4):                                                  # torn lips hang out of the folds
        l, v = u(.16, .34), folds[i // 3] + .012; o = u(-.45, .45) if i < 2 else u(-.25, .25); p = (lambda x, y, d: (x, y, hz - .012 + d), lambda x, y, d: (x, y, -hz + .012 - d), lambda x, y, d: (hx - .012 + d, y, x), lambda x, y, d: (-hx + .012 - d, y, x))[i]; both([p(o - l / 2, v + .03, -.01), p(o + l / 2, v + .03, -.01), p(o + l / 2 - .05, v - .035, .035), p(o - l / 2 + .03, v - .02, .028)], ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))[i], (bare, rust)[i % 2])
def oval(x, y, z, rx, ry, rows, mat, n=12, flip=1):
    """something round that was pressed flat on a side +z: rows [(how big, how far out), ...]"""
    a = span(0, TAU, n); patch([([(x + rx * k0 * cos(p), y + ry * k0 * sin(p), z + flip * o0), (x + rx * k0 * cos(q), y + ry * k0 * sin(q), z + flip * o0), (x + rx * k1 * cos(q), y + ry * k1 * sin(q), z + flip * o1), (x + rx * k1 * cos(p), y + ry * k1 * sin(p), z + flip * o1)][:4 if k1 else 3], (cos((p + q) / 2) * (o1 - o0) * 9, sin((p + q) / 2) * (o1 - o0) * 9, flip * abs(k1 - k0))) for p, q in zip(a, a[1:]) for (k0, o0), (k1, o1) in zip(rows, rows[1:])], mat, 40)
def wheel_(x, y):
    """a wheel, pressed flat, in the back of a cube"""
    z = -.575 + .02; oval(x, y, z, .33, .25, [(1.0, .0), (.95, .075), (.60, .055)], M('plastic', '#2a2725'), 10, -1); oval(x, y, z, .33, .25, [(.62, .055), (.0, .085)], M('bare', '#c9c3b4'), 7, -1)
def window(c, lk):
    """a squeezed window: dark, in a frame of chrome. c: its four corners, lk: which way it looks"""
    o = [v3(p) for p in c]; mid = sum(o, v3((0, 0, 0))) / 4; l = v3(lk); inn = [p + (mid - p) * .16 for p in o]; f = lambda p, d: tuple(p + l * d); patch([([f(p, .010) for p in inn], lk)], M('plain', '#1b1a18')); patch([([f(o[i], .008), f(o[(i + 1) % 4], .008), f(inn[(i + 1) % 4], .024), f(inn[i], .024)], lk) for i in range(4)], M('bare', '#c6c0b1'), 60)
@part
def baleA(): bale(3, (.27, .63))
@part
def baleB(): bale(8, (.33, .70))
@part
def faceA():
    """on a cube: its grille and one lamp, a wheel in its back, a strip of chrome round its end"""
    hx, hz = .80, .575; ch = M('bare', '#cfcabc'); patch([([(-.55, .36, hz + .010), (.18, .33, hz + .010), (.20, .60, hz + .010), (-.53, .64, hz + .010)], (0, 0, 1))], M('plain', '#171513'))
    for i in range(5): v = .375 + i * .060; y0, y1 = v, v - .030 + .004 * i; patch([([(-.57, y0 - .014, hz + .026), (.20, y1 - .014, hz + .026), (.20, y1 + .014, hz + .026), (-.57, y0 + .014, hz + .026)], (0, 0, 1)), ([(-.57, y0 + .014, hz + .026), (.20, y1 + .014, hz + .026), (.20, y1 + .014, hz - .005), (-.57, y0 + .014, hz - .005)], (0, 1, 0))], ch)
    oval(.46, .49, hz - .01, .145, .115, [(1.0, .0), (.84, .06)], ch, 9); oval(.46, .49, hz - .01, .145, .115, [(.84, .06), (.0, .035)], M('plain', '#77807c'), 9)
    wheel_(-.28, .42); stick((hx + .004, .46, -.48), (hx + .004, .50, .46), (0, 1, 0), .07, .03, ch)
@part
def faceB():
    """on a cube: its door with a squeezed window, a bumper round the corner, a wheel in the back"""
    hx, hz = .80, .575; ch = M('bare', '#cfcabc'); P = [(-.64, .17, hz + .018), (.34, .15, hz + .022), (.795, .17, hz + .010), (hx + .018, .19, .30), (hx + .012, .22, -.34)]
    for a, b in zip(P, P[1:]): stick(a, b, (0, 1, 0), .11, .03, ch)
    window([(-.50, .50, hz), (.16, .48, hz), (.10, .76, hz), (-.34, .78, hz)], (0, 0, 1)); stick((.26, .42, hz + .022), (.42, .415, hz + .022), (0, 1, 0), .03, .02, ch); patch([([(hx + .012, .46, .22), (hx + .012, .46, -.16), (hx + .012, .60, -.15), (hx + .012, .60, .23)], (1, 0, 0))], M('steel', '#cfc08c')); wheel_(.30, .40)
@part
def faceC():
    """on a cube: its windscreen, two lamps and a plate at the end, a side window at the other"""
    hx, hz = .80, .575; ch, red = M('bare', '#cfcabc'), M('plastic', '#9a2f22'); window([(-.58, .42, hz), (.56, .40, hz), (.44, .74, hz), (-.47, .77, hz)], (0, 0, 1)); window([(.50, .44, -hz), (-.34, .46, -hz), (-.18, .76, -hz), (.40, .74, -hz)], (0, 0, -1))
    for z in (-.43, .41): crate(hx - .02, hx + .035, .42, .58, z - .065, z + .065, red, 'TBFKR')
    stick((hx + .016, .20, -.52), (hx + .016, .22, .50), (0, 1, 0), .11, .03, ch); patch([([(hx + .012, .42, .19), (hx + .012, .42, -.19), (hx + .012, .56, -.18), (hx + .012, .56, .20)], (1, 0, 0))], M('steel', '#cfc08c')); stick((-hx - .004, .48, -.50), (-hx - .004, .45, .48), (0, 1, 0), .07, .03, ch)


# ------------------------------------------------------------------ the crane. Origin on top of its tower; the boom goes 5.55 out along +z and 5 up
@part
def tower():
    """.62 x .62, 5.6 high, origin at its foot: four angles with bars between them, a ladder"""
    m, d = M('steel', '#ffffff', 'crane'), M('steel', '#d4d0c8', 'crane'); H = 5.6; a = .29
    for x in (-1, 1):
        for z in (-1, 1): patch([([(x * u, 0, z * a), (x * u, 0, z * (a - .09)), (x * u, H, z * (a - .09)), (x * u, H, z * a)], (e * x, 0, 0)) for e, u in ((1, a + .006), (-1, a - .008))] + [([(x * a, 0, z * u), (x * (a - .09), 0, z * u), (x * (a - .09), H, z * u), (x * a, H, z * u)], (0, 0, e * z)) for e, u in ((1, a + .006), (-1, a - .008))], m); crate(*sorted((x * (a - .11), x * (a + .07))), 0, .03, *sorted((z * (a - .11), z * (a + .07))), d, 'TLRFK')
    n = 5; h = (H - .1) / n
    for i in range(n):
        y0, y1 = .08 + i * h, .08 + (i + 1) * h; k = 1 if i % 2 else -1
        for e in (-1, 1): both([(-k * a, y0, e * a), (-k * a, y0 + .06, e * a), (k * a, y1, e * a), (k * a, y1 - .06, e * a)], (0, 0, e), d); both([(e * a, y0, -k * a), (e * a, y0 + .06, -k * a), (e * a, y1, k * a), (e * a, y1 - .06, k * a)], (e, 0, 0), d)
    for s in (-1, 1): stick((s * .17, .3, -a - .06), (s * .17, H, -a - .06), (0, 0, 1), .035, .02, d)
    for i in range(13): pipe([(-.17, .45 + i * .40, -a - .06), (.17, .45 + i * .40, -a - .06)], .012, M('bare', WORN), 3, False)
@part
def crane():
    m, d, br, dk, yl = M('steel', '#ffffff', 'crane'), M('steel', '#d4d0c8', 'crane'), M('bare', WORN), M('steel', DARK), M('steel', '#ffffff', 'cab'); rope = M('plastic', '#2b2826')
    turned([(.42, -.02), (.42, .12)], (0, 0, 0), dk, 'y', 12); crate(-.46, .46, .12, .24, -1.55, .55, dk)
    # the engine house with the winch, the weight behind it
    crate(-.52, .52, .24, 1.06, -1.50, -.42, yl, 'LRFK'); patch([([(-.58, 1.06, -1.56), (.58, 1.06, -1.56), (.58, 1.22, -.36), (-.58, 1.22, -.36)], (0, 1, -.1)), ([(-.58, 1.05, -1.56), (.58, 1.05, -1.56), (.58, 1.21, -.36), (-.58, 1.21, -.36)], (0, -1, 0)), ([(-.58, 1.05, -.36), (.58, 1.05, -.36), (.58, 1.22, -.36), (-.58, 1.22, -.36)], (0, 0, 1)), ([(-.52, 1.06, -.42), (.52, 1.06, -.42), (.52, 1.20, -.42), (-.52, 1.20, -.42)], (0, 0, 1))], dk)
    for e in (-1, 1):
        for i in range(3): v = .54 + i * .12; patch([([(e * .521, v, -1.25), (e * .521, v, -.68), (e * .545, v - .05, -.68), (e * .545, v - .05, -1.25)], (e, 1, 0))], dk)
    crate(-.56, .56, .08, .92, -2.05, -1.58, M('concrete', KERB)); crate(-.60, .60, .36, .46, -2.07, -1.56, dk, 'LRTBFK'); turned([(.0, -.40), (.24, -.40), (.24, -.34), (.15, -.34), (.15, .34), (.24, .34), (.24, .40), (.0, .40)], (0, .46, .10), br, 'x', 7)
    for s in (-1, 1): stick((s * .47, .22, .40), (s * .16, 2.3, -.55), (0, 0, 1), .09, .06, m); stick((s * .47, 1.1, -1.35), (s * .16, 2.3, -.55), (0, 0, 1), .07, .05, m)      # the frame its ropes go over
    turned([(.0, -.11), (.13, -.11), (.13, .11), (.0, .11)], (0, 2.3, -.55), br, 'x', 8)
    # the boom: four thin bars, a lattice round them, pointed at both ends
    A, B = v3((0, .30, .42)), v3((0, 5.05, 5.55)); t = unit(B - A); u = v3((1, 0, 0)); w = np.cross(t, u); l = float(np.linalg.norm(B - A)); rad = lambda s: .10 + .20 * min(1, s / .22, (1 - s) / .30); at2 = lambda s, x, y: A + t * l * s + (u * x + w * y) * rad(s); C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); S4 = [0, .22, .70, 1]
    for x, y in C4:
        for a, b in zip(S4, S4[1:]): stick(at2(a, x, y), at2(b, x, y), (1, 0, 0), .055, .055, m)
    L_ = span(0.02, .98, 9)
    for i, (a, b) in enumerate(zip(L_, L_[1:])):
        for (x0, y0), (x1, y1) in zip(C4, C4[1:] + C4[:1]): p, q = ((x0, y0), (x1, y1)) if i % 2 else ((x1, y1), (x0, y0)); e = (x0 + x1, y0 + y1); n_ = u * e[0] + w * e[1]; a0, b0 = at2(a, *p), at2(b, *q); v = unit(np.cross(n_, b0 - a0)) * .022; both([a0 - v, b0 - v, b0 + v, a0 + v], tuple(n_), d)
    turned([(.0, -.07), (.20, -.07), (.16, .0), (.20, .07), (.0, .07)], B, br, 'x', 9)
    for s in (-.12, .12): pipe([(s, 2.42, -.55), (s * .9, 5.16, 5.42)], .014, rope, 3, False)
    pipe([(0, .62, .10), (0, 2.42, -.50), (0, 5.24, 5.50)], .012, rope, 3, False)
    # the rope down, the block, the magnet on three chains
    z = 5.55 + .18; pipe([(0, 5.05, z), (0, .62, z)], .016, rope, 4, False); crate(-.09, .09, .30, .64, z - .13, z + .13, yl); turned([(.0, -.11), (.12, -.11), (.12, .11), (.0, .11)], (0, .47, z), dk, 'x', 8)
    for i in range(3): a = i / 3 * TAU + .5; pipe([(0, .32, z), (.40 * cos(a), -.22, z + .40 * sin(a))], .016, br, 4, False)
    turned([(.0, -.50), (.34, -.50), (.36, -.46), (.57, -.46), (.60, -.30), (.24, -.20), (.0, -.20)], (0, 0, z), M('steel', '#ffffff', 'magnet'), 'y', 12); turned([(.335, -.505), (.0, -.505)][::-1], (0, 0, z), br, 'y', 10)
@part
def cranefoot():
    """1.4 x .55 x 1.4"""
    c = M('concrete', KERB); a, b = .70, .60; patch([([(-a, -.2, a * s), (a, -.2, a * s), (a, .42, a * s), (-a, .42, a * s)], (0, 0, s)) for s in (-1, 1)] + [([(a * s, -.2, -a), (a * s, -.2, a), (a * s, .42, a), (a * s, .42, -a)], (s, 0, 0)) for s in (-1, 1)] + [([(-b, .55, -b), (b, .55, -b), (b, .55, b), (-b, .55, b)], (0, 1, 0))] + [([(a * x0, .42, a * z0), (a * x1, .42, a * z1), (b * x1, .55, b * z1), (b * x0, .55, b * z0)], (x0 + x1, 1, z0 + z1)) for x0, z0, x1, z1 in ((-1, 1, 1, 1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, -1, -1, 1))], c)


# ------------------------------------------------------------------ sheets behind the machine, the sign by the road
@part
def back():
    """1.18 wide, one metre high: seen from both sides"""
    ribs(1.19, 1, .58, .05, .42, .09, M('sheet', '#ffffff', 'tin'), (0, 0, 0), False, True)
@part
def rail():
    """1 m along x: an angle the sheets are nailed on, behind them"""
    crate(-.5, .5, -.035, .035, -.05, .0, M('steel', '#ffffff', 'iron'), 'TBKF')
@part
def mast():
    """5.4 high: two channels, collars with bolts, stiff plates below"""
    m, d = M('steel', '#ffffff', 'iron'), M('steel', '#d8d4cc', 'iron'); H = 5.4
    for s in (-1, 1): crate(*sorted((s * .045, s * .14)), .02, H, -.10, .10, m, 'LRFK')
    for y in (.55, 1.9, 3.3, 4.7):
        crate(-.155, .155, y, y + .12, -.115, .115, d, 'LRTBFK')
        for e in (-1, 1):
            for x in (-.1, .1): stud((x, y + .06, e * .115), (0, 0, e), .02, M('bare', WORN), 5)
    for a in range(4): q = spin('y', a * 90); patch([([q(v3(p)) for p in ((.13, .02, e * .01), (.34, .02, e * .01), (.13, .50, e * .01))], tuple(q(v3((0, 0, e))))) for e in (-1, 1)], d)
    crate(-.38, .38, .0, .03, -.38, .38, d, 'LRTFK')
    for x in (-.3, .3):
        for z in (-.3, .3): stud((x, .03, z), (0, 1, 0), .034, M('bare', WORN), 6, .9)
@part
def board():
    """3 x 1.2 x .3, origin in the middle below: a box of sheet with a field on both sides, a rim of bulbs"""
    bd, tr, gl = M('sheet', '#ffffff', 'band'), M('sheet', '#ffffff', 'trim'), M('glow', '#ffd48a'); crate(-1.5, 1.5, 0, 1.2, -.13, .13, tr, 'LRTB')
    for e in (-1, 1):
        n = (0, 0, e); z = e * .13; f = lambda a, b, c, d, zz, m: patch([([(a, c, zz), (b, c, zz), (b, d, zz), (a, d, zz)], n)], m); f(-1.5, 1.5, 0, 1.2, z * .78, bd)
        for a, b, c, d in ((-1.5, 1.5, 0, .09), (-1.5, 1.5, 1.11, 1.2), (-1.5, -1.41, .09, 1.11), (1.41, 1.5, .09, 1.11)): f(a, b, c, d, z * 1.16, tr)
        patch([([(-1.41, .09, z * .78), (1.41, .09, z * .78), (1.41, .09, z * 1.16), (-1.41, .09, z * 1.16)], (0, 1, 0)), ([(-1.41, 1.11, z * .78), (1.41, 1.11, z * .78), (1.41, 1.11, z * 1.16), (-1.41, 1.11, z * 1.16)], (0, -1, 0)), ([(-1.5, 1.2, z), (1.5, 1.2, z), (1.5, 1.2, z * 1.16), (-1.5, 1.2, z * 1.16)], (0, 1, 0)), ([(-1.5, 0, z), (1.5, 0, z), (1.5, 0, z * 1.16), (-1.5, 0, z * 1.16)], (0, -1, 0))], tr)
        for i in range(8):
            for v in (.045, 1.155): stud((-1.435 + i * .41, v, z * 1.16), n, .032, gl, 4, 1.)


# ------------------------------------------------------------------ the hut
@part
def clap():
    """a board of the wall, 1 m long and .2 high, over the next one below"""
    m = M('wood', '#ffffff', 'wall'); patch([([(-.5, 0, .011), (.5, 0, .011), (.5, .2, .003), (-.5, .2, .003)], (0, .1, 1)), ([(-.5, 0, 0), (.5, 0, 0), (.5, 0, .011), (-.5, 0, .011)], (0, -1, 0))], m, 20)
@part
def corner():
    """one metre high, over the ends of the boards: origin in the outer corner, x and z from -.1 to .045"""
    m = M('wood', '#ffffff', 'trim'); patch([([(-.10, 0, .05), (.05, 0, .05), (.05, 1, .05), (-.10, 1, .05)], (0, 0, 1)), ([(.05, 0, -.10), (.05, 0, .05), (.05, 1, .05), (.05, 1, -.10)], (1, 0, 0)), ([(-.10, 0, 0), (-.10, 0, .05), (-.10, 1, .05), (-.10, 1, 0)], (-1, 0, 0)), ([(0, 0, -.10), (.05, 0, -.10), (.05, 1, -.10), (0, 1, -.10)], (0, 0, -1))], m)
@part
def hutroof():
    """on the plate of 4.5 x .2 x 3.7: a board round it, higher in front"""
    b = M('wood', '#ffffff', 'trim'); w, l = 2.25, 1.85; f = lambda z: .22 + .07 * (z + l)
    for s in (-1, 1): patch([([(s * w, .0, -l), (s * w, .0, l), (s * w, f(l), l), (s * w, f(-l), -l)], (s, 0, 0))], b)
    patch([([(-w, 0, l), (w, 0, l), (w, f(l), l), (-w, f(l), l)], (0, 0, 1)), ([(-w, 0, -l), (w, 0, -l), (w, f(-l), -l), (-w, f(-l), -l)], (0, 0, -1)), ([(-w, 0, -l), (w, 0, -l), (w, 0, l), (-w, 0, l)], (0, -1, 0))], b)
@part
def hutsheet():
    """the sheets on it, leaning: 4.62 x 3.9, and a pipe of a stove that is not there any more"""
    t = M('sheet', '#ffffff', 'tin')
    n = 11; w = 4.62; p = w / n; l = 1.95; f = lambda z: .222 + .07 * (z + 1.85); pr = []
    for i in range(n): x0 = -w / 2 + i * p; pr += [(x0, 0), (x0 + p * .28, 0), (x0 + p * .38, .035), (x0 + p * .70, .035), (x0 + p * .80, 0)]
    pr.append((w / 2, 0)); patch([([(a, f(-l) + c, -l), (b, f(-l) + d, -l), (b, f(l) + d, l), (a, f(l) + c, l)], (-(d - c), b - a, 0)) for (a, c), (b, d) in zip(pr, pr[1:])], t, 20); patch([([(-w / 2, f(-l) - .004, -l), (w / 2, f(-l) - .004, -l), (w / 2, f(l) - .004, l), (-w / 2, f(l) - .004, l)], (0, -1, 0))], t)
    d = M('steel', '#5a4a3e'); turned([(.13, .36), (.085, .46), (.085, 1.25), (.10, 1.25), (.10, 1.30), (.085, 1.30)], (-1.35, 0, -1.1), d, 'y', 8); turned([(.17, 1.38), (.0, 1.50)], (-1.35, 0, -1.1), d, 'y', 8); turned([(.0, 1.38), (.17, 1.38)], (-1.35, 0, -1.1), d, 'y', 8)
    for a in (0, 2.1, 4.2): pipe([(-1.35 + .085 * cos(a), 1.28, -1.1 + .085 * sin(a)), (-1.35 + .12 * cos(a), 1.40, -1.1 + .12 * sin(a))], .008, d, 3, False)
@part
def console():
    """below the window that looks at the machine, on the wall: 1.2 long, .30 deep, its top at .27. Origin at the wall, in the middle below"""
    gn, dk, br, cr = M('steel', '#5b6f63'), M('steel', DARK), M('bare', WORN), M('plain', '#d8cfb4'); S = [(0, .0), (.22, .0), (.30, .08), (.30, .13), (.10, .27), (0, .27)]
    patch([([(-.6, a[1], a[0]), (.6, a[1], a[0]), (.6, b[1], b[0]), (-.6, b[1], b[0])], (0, -(b[0] - a[0]), b[1] - a[1])) for a, b in zip(S, S[1:])] + [([(s * .6, y, z) for z, y in S], (s, 0, 0)) for s in (-1, 1)], gn, 20); n = unit(v3((0, .20, .14))); q = lambda x, s, h=0: v3((x, .13 + .14 * s, .30 - .20 * s)) + n * h
    def disc(x, s, r, h, mat, k=10): a = unit(v3((0, .14, -.20))); c = q(x, s, h); patch([([c + v3((r * cos(t), 0, 0)) + a * r * sin(t) for t in span(0, TAU, k)[:-1]], n)], mat)
    for x, t in ((-.44, 2.2), (-.22, .9)):                              # dials
        disc(x, .5, .088, .004, br, 12); disc(x, .5, .074, .008, cr, 12); a = unit(v3((0, .14, -.20))); e = v3((cos(t), 0, 0)) + a * sin(t); v = v3((-sin(t), 0, 0)) + a * cos(t); c = q(x, .5, .011); patch([([c - v * .006, c + e * .062, c + v * .006], n)], M('plain', '#8f2a20'))
    for x, c in ((.0, '#8f2f22'), (.12, '#3f6a48'), (.24, '#b98a30')):
        p = q(x, .55); stud(p, n, .034, br, 8, .25); stud(p + n * .006, n, .022, M('plastic', c), 8, 1.)
    for x in (.40, .50): pipe([q(x, .45), q(x, .45, .10)], .009, br, 5, False); stud(q(x, .45, .095), n, .020, M('plastic', INK), 6, 1.2); disc(x, .45, .028, .003, dk, 8)
    for x in (-.5, .5): pipe([(x, .0, .05), (x, -.80, .05)], .018, dk, 6, False)


run('grinder')