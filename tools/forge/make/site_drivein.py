"""The drive-in cinema (src/art/drivein.js puts it up): the screen in its curved frame, the painting on its back, the steel that holds it, the shooting star at the road, the snack hut, the projector. Long things are one metre along x and get stretched"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

STEEL, BARE, DARK, NIGHT, PINK, TURQ, CREAM, GOLD, POST, CONC = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'steel'), ('bare', '#d9d9d4'), ('plain', '#1b1a1c'), ('sheet', '#ffffff', 'night'), ('sheet', '#ffffff', 'pink'), ('sheet', '#ffffff', 'turq'), ('sheet', '#ffffff', 'cream'), ('sheet', '#ffffff', 'gold'), ('steel', '#ffffff', 'post'), ('concrete', '#a79c88'))]
AX = {'x': lambda x, y, z: (x, y, z), 'y': lambda x, y, z: (-y, x, z), 'z': lambda x, y, z: (-z, y, x)}
mt = lambda m: m() if callable(m) else m

def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mt(mat))
def prof(sec, mat, a=-.5, b=.5, ax='x', at_=(0, 0, 0)):
    """a folded sheet: section [(z, y), ...], out along the bottom, up the front, back over the top"""
    T = AX[ax]; Q = []; s = lambda p: tuple(v3(p) + v3(at_))
    for (z0, y0), (z1, y1) in zip(sec, sec[1:]): Q.append(([s(T(a, y0, z0)), s(T(b, y0, z0)), s(T(b, y1, z1)), s(T(a, y1, z1))], T(0, -(z1 - z0), y1 - y0)))
    quads(Q, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def both(c, n, mat): quads([(c, n), (c, tuple(-v for v in n))], mat)
def side(l, z0, z1, mat, shut=True):
    """the edge of an outline [(x, y), ...] against the clock, from z0 to z1"""
    p = list(zip(l, l[1:] + l[:1])) if shut else list(zip(l, l[1:])); quads([([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (b[1] - a[1], a[0] - b[0], 0)) for a, b in p], mat)
def noise(i, j, k=0): s = math.sin(i * 12.9898 + j * 78.233 + k * 37.719) * 43758.5453; return s - math.floor(s)
def soft(x, y, k=0):
    i, j = math.floor(x), math.floor(y); f, g_ = x - i, y - j; f = f * f * (3 - 2 * f); g_ = g_ * g_ * (3 - 2 * g_); n = lambda a, b: noise(i + a, j + b, k); return (n(0, 0) * (1 - f) + n(1, 0) * f) * (1 - g_) + (n(0, 1) * (1 - f) + n(1, 1) * f) * g_
rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
hx = lambda c: '#' + ''.join('%02x' % max(0, min(255, round(v))) for v in c)
mixc = lambda a, b, k: [x + (y - x) * k for x, y in zip(a, b)]


# ================================================================ the screen. Seven panels 2 m wide, y 0 = their foot (2.6 over the ground), 6.4 high, z 0 their middle. The film floats at z .17, y .15 to 6.20, x to 6.75
def cut(P, a, b, keep):
    """the part of a convex outline on one side of the line a b (keep 1: left of it)"""
    d = lambda p: ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) * keep; o = []
    for p, q in zip(P, P[1:] + P[:1]):
        e, f = d(p), d(q)
        if e >= -1e-9: o.append(p)
        if (e > 1e-9 and f < -1e-9) or (e < -1e-9 and f > 1e-9): t = e / (e - f); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    r = []
    for p in o:
        if not r or math.hypot(p[0] - r[-1][0], p[1] - r[-1][1]) > 1e-4: r.append(p)
    if len(r) > 1 and math.hypot(r[0][0] - r[-1][0], r[0][1] - r[-1][1]) < 1e-4: r.pop()
    return r
area = lambda P: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2 if len(P) > 2 else 0
ART = []
def paint(P, c):
    """a convex patch of paint over what is there already; nothing lies on top of anything. c: a colour, or f(the colour before)"""
    global ART
    if area(P) < 0: P = P[::-1]
    new = []; hole = []
    for Q, k in ART:
        rem = Q; parts = []
        for a, b in zip(P, P[1:] + P[:1]):
            o = cut(rem, a, b, -1)
            if area(o) > 2e-4: parts.append(o)
            rem = cut(rem, a, b, 1)
            if area(rem) < 2e-4: rem = None; break
        if rem is None: new.append((Q, k)); continue
        new += [(o, k) for o in parts]
        if callable(c): new.append((rem, c(k)))
    ART = new + ([] if callable(c) else [(P, rgb(c))])
def disc(x, y, r, n=12, k=1., a=0): return [(x + r * cos(a + TAU * i / n), y + r * k * sin(a + TAU * i / n)) for i in range(n)]
def box2(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def mirror2(P, c): paint(P, c); paint([(-x, y) for x, y in P], c)
def picture():
    """seen from behind: a road into the sun and a car on it. x to the right"""
    Y0 = 2.25
    for a, b, c in ((5.55, 6.4, '#22345a'), (4.75, 5.55, '#454a7c'), (4.0, 4.75, '#8d5a88'), (3.3, 4.0, '#cf7a88'), (2.75, 3.3, '#ec9c7c'), (Y0, 2.75, '#f6c17c')): ART.append((box2(-7, 7, a, b), rgb(c)))
    S = (0, 2.55)
    for i in range(7):
        a = PI * (i + .28) / 7; d = .11; f = lambda t: (S[0] + 9 * cos(t), S[1] + 9 * sin(t)); paint([S, f(a - d), f(a + d)], lambda k: mixc(k, [250, 205, 150], .26))
    paint(disc(*S, 1.52, 20), lambda k: mixc(k, [255, 222, 140], .6)); paint(disc(*S, 1.2, 18), '#fbe6a0')
    for P, c in (([(-7, Y0), (-7, 3.25), (-6.1, 3.3), (-5.2, 2.85), (-4.4, Y0)], '#8a5480'), ([(-4.9, Y0), (-4.3, 2.75), (-3.1, 2.72), (-2.5, Y0)], '#a2607f'), ([(3.0, Y0), (3.7, 3.0), (4.8, 3.08), (5.6, 2.6), (6.1, Y0)], '#8a5480'), ([(5.3, Y0), (6.1, 2.72), (7, 2.8), (7, Y0)], '#a2607f')): paint(P, c)
    paint(box2(-7, 7, 1.45, Y0), '#cf7a62'); paint(box2(-7, 7, 0, 1.45), '#a9574f')
    paint([(-.16, Y0), (.16, Y0), (2.6, 0), (-2.6, 0)], '#39415f'); mirror2([(-.13, Y0), (-.10, Y0), (-2.2, 0), (-2.38, 0)], '#e9d9b0')
    for x, s in ((-4.1, 1.), (4.35, .8), (-5.1, .55)):                 # cactuses
        w = .17 * s; y = .75; c = '#3c6a66'
        for P in (box2(x - w, x + w, y, y + 2.3 * s), box2(x - .62 * s, x - w, y + .8 * s, y + 1.06 * s), box2(x - .62 * s, x - .36 * s, y + 1.06 * s, y + 1.75 * s), box2(x + w, x + .6 * s, y + 1.1 * s, y + 1.35 * s), box2(x + .36 * s, x + .6 * s, y + 1.35 * s, y + 1.9 * s)): paint(P, c)
        paint([(x - w, y + 2.3 * s), (x + w, y + 2.3 * s), (x + w * .5, y + 2.44 * s), (x - w * .5, y + 2.44 * s)], c)
    # the car from behind: two heads, fins, round lights, a bumper
    paint([(-1.5, .30), (1.5, .30), (1.35, .42), (-1.35, .42)], '#20263c'); mirror2(box2(.78, 1.16, .32, .66), '#17161d'); mirror2(box2(.86, .92, 1.30, 1.84), '#e9e2cc'); paint(box2(-.92, .92, 1.80, 1.88), '#e9e2cc'); paint(box2(-.86, .86, 1.3, 1.8), lambda k: mixc(k, [190, 225, 220], .3))
    for x, c, h in ((-.38, '#4a2d2a', '#d9b48c'), (.36, '#c9a04a', '#d9b48c')): paint(disc(x, 1.66, .17, 8), c); paint(box2(x - .07, x + .07, 1.3, 1.5), h)
    paint(box2(-.84, .84, 1.22, 1.42), '#d98a94'); paint([(-1.22, .55), (1.22, .55), (1.3, .95), (1.12, 1.24), (-1.12, 1.24), (-1.3, .95)], '#58aca4'); mirror2([(1.02, 1.0), (1.34, .92), (1.44, 1.52), (1.34, 1.5)], '#6fc0b6'); paint([(-.86, .66), (.86, .66), (.78, 1.16), (-.78, 1.16)], '#79c6bc'); mirror2(disc(1.15, .94, .13, 8), '#e9e2cc'); mirror2(disc(1.15, .94, .09, 8), '#c8362a'); paint(box2(-1.36, 1.36, .44, .60), '#d9d2bd'); paint(box2(-.3, .3, .66, .84), '#f0e3b4')
    for x, y, r in ((-6.2, 5.9, .13), (-4.0, 6.15, .09), (-5.0, 5.35, .07), (-1.2, 6.15, .08), (.9, 5.98, .11), (3.1, 6.2, .08), (4.9, 6.0, .13), (6.3, 5.5, .09)): paint([(x - r * 1.5, y), (x, y - r * .5), (x + r * 1.5, y), (x, y + r * .5)], '#efe3c0')
picture()
def backside(i):
    x0 = -6 + 2 * i; Q, C = [], []
    for P, c in ART:
        q = cut(cut(P, (-x0 - 1, 0), (-x0 - 1, 9), -1), (-x0 + 1, 0), (-x0 + 1, 9), 1)
        if area(q) < 2e-4: continue
        Q.append(([(-u - x0, v, -.085) for u, v in q], (0, 0, -1)))
        for u, v in q: n = soft(u * .9 + 20, v * .8, 3); run = soft(u * 3.1 + 50, v * .25, 5); C.append(hx([a * (.80 + .22 * n) * (1 - .22 * max(0, run - .55) * 2) for a in mixc(c, [196, 176, 148], .10 + .26 * n + .10 * (1 - v / 6.4))]))
    it = iter(C); quads(Q, M('sheet', lambda p, n: next(it))); quads([([(-1, .0, .08), (1, .0, .08), (1, 6.3, .08), (-1, 6.3, .08)], (0, 0, 1))], M('sheet', '#57433a'))      # its front: nobody was meant to see it
for i_ in range(7): exec(f"@part\ndef back_{i_}(): backside({i_})")

def cloth(x0, x1, k, f0=None, f1=None):
    """screen cloth, seamed every two metres; water has run down it. f0, f1(y): where its left and right edge are"""
    NX, NY = 2, 7; Z = .115; P, N, C, I = [], [], [], []; ys = [.12 + 6.16 * j / NY for j in range(NY + 1)]
    for y in ys:
        a, b = f0(y) if f0 else x0, f1(y) if f1 else x1
        for i in range(NX + 1): P.append((a + (b - a) * i / NX, y, Z)); N.append((0, 0, 1))
    def col(p, n):
        r = soft(p[0] * 2.3 + k * 9, p[1] * .18 + k, 1); s = soft(p[0] * .8 + k * 4, p[1] * .7, 2); low = max(0, 1 - p[1] / 1.6); return hx(mixc([222, 214, 194], [138, 112, 82], min(.8, max(0, r - .52) * 1.3 + max(0, s - .6) * .8 + low * .35)))
    for j in range(NY):
        for i in range(NX): a = j * (NX + 1) + i; I += [a, a + 1, a + NX + 2, a, a + NX + 2, a + NX + 1]
    K._raw(P, N, I, M('plain', col)); return col
def seam(x): quads([([(x - .012, .2, .121), (x + .012, .2, .121), (x + .012, 6.2, .121), (x - .012, 6.2, .121)], (0, 0, 1))], M('plain', '#8f8570'))
for n_, k_ in (('a', 0), ('b', 1), ('c', 2)): exec(f"@part\ndef cloth_{n_}(): cloth(-1, 1, {k_}); seam(.985)")
YS = [.12 + .88 * j for j in range(8)]; GAP = lambda y: float(np.interp(y, YS, [0, 0, 0, .0, .07, .11, .27, .36]))      # the seam that gave way, from the top down
def curl(e):
    Q = []
    for j in range(3, 7): y0, y1 = YS[j], YS[j + 1]; a, b = GAP(y0), GAP(y1); p = lambda g_, y, k, z: (e * (1 - g_ - k * g_), y, z); Q.append(([p(a, y0, 0, .117), p(b, y1, 0, .117), p(b, y1, (.9, .5)[j % 2], .155), p(a, y0, (.5, .9)[j % 2], .155)], (-e * .3, 0, 1)))
    quads(Q, M('plain', '#b3a78c'))
@part
def cloth_l(): cloth(-1, 1, 3, None, lambda y: 1 - GAP(y)); curl(1)
@part
def cloth_r(): cloth(-1, 1, 4, lambda y: -1 + GAP(y), None); curl(-1); seam(.985)
@part
def cloth_corner():                                                    # the upper corner on the right came off its laces and hangs
    cloth(-1, 1, 5, None, lambda y: 1 if y < 4.0 else 1 - 1.02 * (y - 4.0) / 2.28); W_ = '#c6baa0'
    A = [(1, 4.0, .118), (.66, 4.76, .118), (.32, 5.52, .118), (-.02, 6.26, .118)]; B = [(.80, 3.55, .165), (.42, 4.05, .215), (.12, 4.55, .22), (-.16, 5.3, .20)]; E = [(.56, 3.05, .15), (.22, 3.35, .225), (-.10, 3.95, .20), (-.24, 4.8, .165)]
    for U, V in ((A, B), (B, E)):
        for i in range(3): c = [U[i], U[i + 1], V[i + 1], V[i]]; n = np.cross(v3(c[1]) - v3(c[0]), v3(c[3]) - v3(c[0])); n = n if n[2] > 0 else -n; both(c, tuple(n), M('plain', (W_, '#a89a7e', '#bcb096')[(i + (U is B)) % 3]))

# ---- the frame, as in a theatre
def arch(x): return 6.78 + 1.12 * (1 - (x / 7.35) ** 2)
def foot_(a, b): prof([(-.16, -.24), (.44, -.24), (.44, -.02)], PINK, a, b); prof([(.44, -.02), (.38, .02), (.38, .10)], CREAM, a, b); prof([(.38, .10), (.30, .14), (.30, .22), (.22, .28), (.12, .28)], TURQ, a, b); quads([([(a, -.24, -.16), (b, -.24, -.16), (b, .0, -.16), (a, .0, -.16)], (0, 0, -1)), ([(a, 0, -.16), (b, 0, -.16), (b, 0, -.08), (a, 0, -.08)], (0, 1, 0))], PINK)
@part
def foot(): foot_(-1, 1)
@part
def foot_e(): foot_(-1.35, 1); blk(-1.35, -1.349, -.24, .0, -.16, .44, PINK, 'x')
def crown(x0, a, b, n):
    prof([(.12, 6.04), (.22, 6.04), (.30, 6.10), (.30, 6.20)], TURQ, a, b); prof([(.30, 6.20), (.38, 6.24), (.38, 6.38), (.24, 6.42)], CREAM, a, b); X = [a + (b - a) * i / n for i in range(n + 1)]; f, g_, t, c, u = [], [], [], [], []
    for p, q in zip(X, X[1:]):
        h, k = arch(p + x0), arch(q + x0); s = (h - k, q - p, 0)
        f.append(([(p, 6.42, .24), (q, 6.42, .24), (q, k, .24), (p, h, .24)], (0, 0, 1))); g_.append(([(p, 6.36, -.16), (q, 6.36, -.16), (q, k, -.16), (p, h, -.16)], (0, 0, -1)))
        u.append(([(p, h, .24), (q, k, .24), (q, k, .36), (p, h, .36)], tuple(-v for v in s))); c.append(([(p, h, .36), (q, k, .36), (q, k + .11, .36), (p, h + .11, .36)], (0, 0, 1))); c.append(([(p, h - .02, -.16), (q, k - .02, -.16), (q, k + .11, -.16), (p, h + .11, -.16)], (0, 0, -1))); t.append(([(p, h + .11, .36), (q, k + .11, .36), (q, k + .11, -.16), (p, h + .11, -.16)], s))
    quads(f, NIGHT); quads(g_, NIGHT); quads(u + c, PINK); quads(t, CREAM); quads([([(a, 6.36, -.16), (b, 6.36, -.16), (b, 6.36, -.08), (a, 6.36, -.08)], (0, -1, 0))], NIGHT)
@part
def crown_0(): crown(-6, -1.35, 1, 4); blk(-1.35, -1.349, 6.3, arch(-7.35) + .11, -.16, .36, PINK, 'x')
@part
def crown_1(): crown(-4, -1, 1, 3)
@part
def crown_2(): crown(-2, -1, 1, 3)
@part
def crown_3(): crown(0, -1, 1, 4)
@part
def jamb():                                                            # the left side with its two round corners
    a, b = -.0, 6.4; prof([(.12, .60), (.22, .60), (.30, .68), (.30, .80)], TURQ, .2, 6.1, 'y'); prof([(.30, .80), (.38, .84), (.38, .96)], CREAM, .05, 6.3, 'y'); prof([(.38, .96), (.44, 1.0), (.44, 1.35), (-.16, 1.35), (-.16, 1.0), (-.08, 1.0)], PINK, -.02, 6.4, 'y')
    for y0, s in ((.25, 1), (6.07, -1)):
        r = .85; c = (-.63 + r, y0 + s * r); A = [(c[0] - r * cos(t), c[1] - s * r * sin(t)) for t in span(0, PI / 2, 5)]
        quads([([(-.63, y0, .235), (*p, .235), (*q, .235)], (0, 0, 1)) for p, q in zip(A, A[1:])], TURQ); quads([([(*p, .235), (*q, .235), (*q, .118), (*p, .118)], (c[0] - (p[0] + q[0]) / 2, c[1] - (p[1] + q[1]) / 2, 0)) for p, q in zip(A, A[1:])], CREAM)

# ---- what holds it
def lattice(L, r, n, leg):
    for x in (-1, 1):
        for z in (-1, 1): a, b = sorted((x * r, x * (r - leg))), sorted((z * r, z * (r - leg))); blk(*a, 0, L, *b, POST, 'xXzZ')
    h = L / n; w = leg * .75
    for f in range(4):
        ca, sa = cos(f * PI / 2), sin(f * PI / 2); T = lambda u, y, v: (u * ca + v * sa, y, -u * sa + v * ca); v = r - leg * .5
        for i in range(n):
            s = 1 if (i + f) % 2 else -1; y0, y1 = i * h, (i + 1) * h; u = (r - leg) * s; quads([([T(-u, y0, v), T(-u, y0 + w * 1.9, v), T(u, y1, v), T(u, y1 - w * 1.9, v)], T(0, 0, 1))], POST)      # seen from outside only
@part
def col():                                                             # solid .30 x 8.6 x .30
    lattice(8.6, .15, 8, .036); blk(-.21, .21, .10, .124, -.21, .21, POST, 'xXYzZ'); blk(-.15, .15, 8.58, 8.6, -.15, .15, POST, 'xXYzZ')
    for y in (3.0, 5.6, 8.3): blk(-.05, .05, y, y + .08, .15, .415, POST, 'xXyY')      # to the panels
@part
def pad(): blk(-.40, .40, -.45, .10, -.40, .40, CONC, 'xXzZ'); quads([([(-.40, .10, -.40), (.40, .10, -.40), (.40, .10, .40), (-.40, .10, .40)], (0, 1, 0))], CONC)
@part
def strut(): lattice(7.56, .11, 8, .032)                                # from the ground (y 0) up to the post
@part
def girt():                                                            # under the painting from post to post, 2 m
    z = -.29
    for y in (-.58, -.26): blk(-1, 1, y, y + .045, z - .05, z, POST, 'yzZ')
    for i in range(4): s = 1 if i % 2 else -1; x = -1 + .5 * i; both([(x, -.535 if s < 0 else -.26, z - .025), (x + .04, -.535 if s < 0 else -.26, z - .025), (x + .5, -.26 if s < 0 else -.535, z - .025), (x + .46, -.26 if s < 0 else -.535, z - .025)], (0, 0, 1), POST)
    blk(-.03, .03, -.3, -.2, -.29, -.1, POST, 'xXy')

# ---------------------------------------------------------------- letters: the sides only, 1 high, their faces are pictures. The same tables are in drivein.js
LET = {'L': [(0, 0), (58, 0), (58, 22), (25, 22), (25, 100), (0, 100)], 'I': [(0, 0), (25, 0), (25, 100), (0, 100)], 'T': [(21, 0), (45, 0), (45, 78), (66, 78), (66, 100), (0, 100), (0, 78), (21, 78)], 'H': [(0, 0), (25, 0), (25, 39), (45, 39), (45, 0), (70, 0), (70, 100), (45, 100), (45, 61), (25, 61), (25, 100), (0, 100)],
  'E': [(0, 0), (58, 0), (58, 22), (25, 22), (25, 39), (50, 39), (50, 61), (25, 61), (25, 78), (58, 78), (58, 100), (0, 100)], 'A': [(0, 0), (25, 0), (25, 26), (49, 26), (49, 0), (74, 0), (74, 74), (54, 100), (20, 100), (0, 74)], 'S': [(0, 0), (52, 0), (66, 15), (66, 47), (52, 61), (24, 61), (24, 78), (62, 78), (62, 100), (14, 100), (0, 85), (0, 53), (14, 39), (42, 39), (42, 22), (0, 22)],
  'G': [(14, 0), (70, 0), (70, 56), (36, 56), (36, 36), (46, 36), (46, 22), (25, 22), (25, 78), (66, 78), (66, 100), (14, 100), (0, 85), (0, 15)], 'D': [(0, 0), (52, 0), (70, 20), (70, 80), (52, 100), (0, 100)], 'R': [(0, 0), (25, 0), (25, 34), (34, 34), (45, 0), (70, 0), (57, 38), (70, 50), (70, 84), (55, 100), (0, 100)], 'V': [(24, 0), (48, 0), (72, 100), (47, 100), (36, 42), (25, 100), (0, 100)],
  'N': [(0, 0), (24, 0), (24, 52), (48, 0), (72, 0), (72, 100), (48, 100), (48, 48), (24, 100), (0, 100)], '_': [(0, 40), (36, 40), (36, 62), (0, 62)]}
def letter(c): side([(x / 100, y / 100) for x, y in LET[c]], 0, .1, M('sheet', '#ffffff', 'rim'))
for c_ in LET: exec(f"@part\ndef l_{c_}(): letter('{c_}')")

# ---------------------------------------------------------------- at the road: a blade of a post, the white board, and a shooting star that goes round it. Board: solid 3.2 x 2 x .3, y 0 its foot
@part
def blade():                                                           # solid .28 x 5 x .28
    blk(-.12, .12, .1, 5, -.07, .07, NIGHT, 'xXzZ')
    for s in (-1, 1): a, b = sorted((s * .12, s * .155)); blk(a, b, .1, 5, -.085, .085, CREAM, 'xXzZ')
    blk(-.24, .24, .1, .126, -.19, .19, STEEL, 'xXYzZ')
    for i in range(5):
        y = 1.0 + .72 * i
        for s in (-1, 1): quads([([(-.07, y, s * .078), (.07, y, s * .078), (.07, y + .42, s * .078), (-.07, y + .42, s * .078)], (0, 0, s))], (PINK, TURQ)[i % 2])
def tail(t):
    """the way of the star: from (-1.30, 2.85) over the top and down on the right"""
    P = ((-1.30, 2.86), (.35, 3.95), (2.45, 2.75), (1.98, .25)); q = lambda a, b: tuple(x + (y - x) * t for x, y in zip(a, b)); a, b, c = q(P[0], P[1]), q(P[1], P[2]), q(P[2], P[3]); d, e = q(a, b), q(b, c); p = q(d, e); g_ = unit(v3((e[0] - d[0], e[1] - d[1], 0))); return p, (-g_[1], g_[0])
@part
def board():
    o = [(-1.6, .14), (-1.46, 0), (1.46, 0), (1.6, .14), (1.6, 1.86), (1.46, 2), (-1.46, 2), (-1.6, 1.86)]; side(o, -.15, .15, CREAM)
    for s in (-1, 1): quads([([(x, y, s * .15) for x, y in o], (0, 0, s))], M('sheet', '#ffffff', 'night'))
    blk(-1.25, 1.35, 2.0, 2.62, -.11, .11, NIGHT, 'xXzZ'); blk(-1.28, 1.38, 2.62, 2.66, -.13, .13, CREAM); blk(-.3, .3, -.06, 0, -.11, .11, STEEL, 'xXyzZ')
    n = 8
    for z0, k0, k1, m in ((.05, .5, .18, PINK), (.065, .18, -.18, CREAM), (.05, -.18, -.5, TURQ)):
        for i in range(n):
            (p, u), (q, v) = tail(i / n), tail((i + 1) / n); w0, w1 = .62 * (1 - .78 * i / n), .62 * (1 - .78 * (i + 1) / n); c = [(p[0] + u[0] * w0 * k0, p[1] + u[1] * w0 * k0), (q[0] + v[0] * w1 * k0, q[1] + v[1] * w1 * k0), (q[0] + v[0] * w1 * k1, q[1] + v[1] * w1 * k1), (p[0] + u[0] * w0 * k1, p[1] + u[1] * w0 * k1)]
            quads([([(*e, s * z0) for e in c], (0, 0, s)) for s in (-1, 1)], m)
            if m is not CREAM: j = (0, 1) if m is PINK else (3, 2); f = 1 if m is PINK else -1; a, b = c[j[0]], c[j[1]]; quads([([(*a, -z0), (*b, -z0), (*b, z0), (*a, z0)], ((u[0] + v[0]) * f, (u[1] + v[1]) * f, 0))], CREAM)
    (p, u) = tail(1); blk(p[0] - .09, p[0] + .09, p[1] - .02, p[1], -.065, .065, CREAM, 'xXyzZ')
@part
def star():                                                            # five points, 1 = its radius, facets on both sides
    A = [((1 if i % 2 == 0 else .44) * sin(TAU * i / 10), (1 if i % 2 == 0 else .44) * cos(TAU * i / 10)) for i in range(10)]
    for s in (-1, 1):
        for i in range(10): p, q = A[i], A[(i + 1) % 10]; c = [(0, 0, s * .17), (*p, s * .05), (*q, s * .05)]; n = np.cross(v3(c[1]) - v3(c[0]), v3(c[2]) - v3(c[0])); n = n * s * (1 if n[2] > 0 else -1); quads([(c, tuple(n))], M('sheet', '#ffffff' if i % 2 == (s > 0) else '#d8cdbd', 'gold'))
    side(A[::-1], -.05, .05, PINK)

# ---------------------------------------------------------------- a post with two speakers. Solid .08 x 1.1 x .08
def speaker(s):
    x, y, z = s * .155, .80, .0; blk(x - .075, x + .075, y, y + .17, z - .045, z + .045, TURQ, 'xXyzZ'); quads([([(x - .075, y + .17, z - .045), (x + .075, y + .17, z - .045), (x + .045, y + .215, z - .02), (x - .045, y + .215, z - .02)], (0, 1, -1)), ([(x - .075, y + .17, z + .045), (x + .075, y + .17, z + .045), (x + .045, y + .215, z + .02), (x - .045, y + .215, z + .02)], (0, 1, 1)), ([(x - .045, y + .215, z - .02), (x + .045, y + .215, z - .02), (x + .045, y + .215, z + .02), (x - .045, y + .215, z + .02)], (0, 1, 0))] + [([(x + e * .075, y + .17, z - .045), (x + e * .075, y + .17, z + .045), (x + e * .045, y + .215, z + .02), (x + e * .045, y + .215, z - .02)], (e, .6, 0)) for e in (-1, 1)], TURQ)
    for i in range(2): a = y + .050 + i * .046; quads([([(x - .055, a, z + .0465), (x + .055, a, z + .0465), (x + .055, a + .018, z + .0465), (x - .055, a + .018, z + .0465)], (0, 0, 1))], DARK)
    quads([([(x - .018, y + .012, z + .049), (x + .018, y + .012, z + .049), (x + .018, y + .034, z + .049), (x - .018, y + .034, z + .049)], (0, 0, 1))], CREAM)
    for a, b in (((x, y), (s * .10, y - .24)), ((s * .10, y - .24), (s * .03, y - .06))): both([(a[0] - .009, a[1], .01), (a[0] + .009, a[1], .01), (b[0] + .009, b[1], .03), (b[0] - .009, b[1], .03)], (0, 0, 1), M('plain', '#24211f'))
@part
def sound():
    prism_ = [(.045 * cos(TAU * i / 6), .045 * sin(TAU * i / 6)) for i in range(6)]; quads([([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0] * .8, 1.0, b[1] * .8), (a[0] * .8, 1.0, a[1] * .8)], (a[0] + b[0], 0, a[1] + b[1])) for a, b in zip(prism_, prism_[1:] + prism_[:1])], CREAM)
    quads([([(a[0] * 4, 0, a[1] * 4), (b[0] * 4, 0, b[1] * 4), (b[0], .13, b[1]), (a[0], .13, a[1])], (a[0] + b[0], .16, a[1] + b[1])) for a, b in zip(prism_, prism_[1:] + prism_[:1])], CONC)
    blk(-.235, .235, .985, 1.02, -.02, .02, STEEL); blk(-.06, .06, .94, 1.1, -.045, .045, NIGHT, 'xXyzZ'); quads([([(-.06, 1.1, .045 * e), (.06, 1.1, .045 * e), (0, 1.15, 0)], (0, 1, e)) for e in (-1, 1)] + [([(e * .06, 1.1, -.045), (e * .06, 1.1, .045), (0, 1.15, 0)], (e, 1, 0)) for e in (-1, 1)], PINK)
    for s in (-1, 1): speaker(s)

# ---------------------------------------------------------------- the hut. On a wall: z 0 its face, y 0 the floor
@part
def band(): prof([(0, .86), (.030, .868), (.030, .937), (0, .945)], M('bare', '#d8d8d4'))
@part
def kick(): prof([(.075, -.32), (.075, .03), (.012, .06)], CONC)
@part
def turn():                                                            # a round corner on the left (x 0, z 0), 1 high
    r = .10; c = (r - .02, -r + .02); A = [(c[0] - r * cos(t), c[1] + r * sin(t)) for t in span(0, PI / 2, 4)]; A = [(A[0][0], -.16)] + A + [(.16, A[-1][1])]; quads([([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 1, b[1]), (a[0], 1, a[1])], (-(b[1] - a[1]), 0, b[0] - a[0]) if b[0] - a[0] > 1e-6 else (-1, 0, 0)) for a, b in zip(A, A[1:])], M('sheet', '#ffffff', 'cream'))
@part
def eave(): prof([(-.02, -.03), (.035, -.03), (.035, .02)], CREAM); prof([(.035, .02), (.035, .19)], M('sheet', '#ffffff', 'night')); prof([(.035, .19), (.055, .19), (.055, .25), (-.10, .255), (-.10, .195)], CREAM)      # z 0, y 0: the lower edge of the roof
W0, W1, W2, W3 = (-1.90, .0), (.60, 1.13), (.66, .88), (.03, -.20)        # the wing on the roof, (z, y) from the upper front edge of the roof
@part
def wing():
    quads([([(-.5, W0[1], W0[0]), (.5, W0[1], W0[0]), (.5, W1[1], W1[0]), (-.5, W1[1], W1[0])], (0, W1[0] - W0[0], W0[1] - W1[1]))], M('sheet', '#ffffff', 'turq')); prof([(W2[0] - .05, W2[1]), W2, (W2[0] + .02, W2[1] + .05), (W1[0] + .05, W1[1]), (W1[0] + .02, W1[1] + .03), (W1[0] - .1, W1[1] - .005)], CREAM)
@part
def visor(): quads([([(-.5, W3[1], W3[0]), (.5, W3[1], W3[0]), (.5, W2[1], W2[0] - .02), (-.5, W2[1], W2[0] - .02)], (0, -(W2[0] - W3[0]), W2[1] - W3[1]))], NIGHT); prof([(-.03, -.21), (.05, -.21), (.075, -.16), (.055, -.14)], M('sheet', '#ffffff', 'pink'))
@part
def cheek():                                                           # its side, on the right
    o = [W0, W3, (W2[0] - .02, W2[1]), W1]; n = 6; quads([([(0, y, z) for z, y in o], (1, 0, 0))], M('sheet', '#ffffff', 'pink'))
    for a, b in ((W0, W1), (W3, W2), (W0, W3)): d = unit(v3((b[0] - a[0], b[1] - a[1], 0))); m = (-d[1] * .07, d[0] * .07); m = m if (a, b) != (W0, W1) else (-m[0], -m[1]); quads([([(.012, a[1], a[0]), (.012, b[1], b[0]), (.012, b[1] + m[1], b[0] + m[0]), (.012, a[1] + m[1], a[0] + m[0])], (1, 0, 0))], CREAM)
@part
def awning():                                                          # over the hatch, a half of it: six stripes, 1.3 wide. y 0 = where it is fixed
    n = 6; w = 1.3 / n; A, B = [], []
    for i in range(n):
        a, b = -.65 + w * i, -.65 + w * (i + 1); L = A if i % 2 else B; q = [(a, 0, 0), (b, 0, 0), (b, -.28, .60), (a, -.28, .60)]; L += [(q, (0, .6, .28)), (q, (0, -.6, -.28))]; m = (a + b) / 2; v = [(a, -.28, .60), (a, -.36, .605), (a + w * .25, -.41, .605), (b - w * .25, -.41, .605), (b, -.36, .605), (b, -.28, .60)]; L += [(v, (0, 0, 1)), (v, (0, 0, -1))]
    quads(A, M('plain', '#ffffff', 'turq')); quads(B, M('plain', '#ffffff', 'cream'))
@part
def awnside(): both([(0, 0, 0), (0, -.28, .60), (0, -.34, .60), (0, -.34, 0)], (1, 0, 0), M('plain', '#ffffff', 'cream'))
@part
def hatch():                                                           # the counter under it: solid 2.36 x .05 x .40, y 0 its lower side
    blk(-1.18, 1.18, 0, .05, -.20, .17, M('sheet', '#ffffff', 'pink'), 'xXyY'); prof([(.17, 0), (.20, .010), (.20, .040), (.17, .05)], BARE, -1.18, 1.18)
    for x in (-.9, 0, .9): both([(x, 0, -.198), (x, 0, .12), (x, -.05, .12), (x, -.30, -.198)], (1, 0, 0), STEEL); blk(x - .03, x + .03, -.34, 0, -.199, -.185, STEEL, 'xXyZ')
@part
def ladder():                                                          # h 3.07 and .9 more, foot at y 0
    for s in (-1, 1): x = s * .24; blk(x - .022, x + .022, 0, 3.95, -.022, .022, STEEL, 'xXzZY')
    for i in range(9): y = .3 + .32 * i; blk(-.22, .22, y, y + .028, -.014, .014, STEEL, 'yYzZ')
@part
def pipe():                                                            # a conduit, 1 high
    blk(-.011, .011, 0, 1, 0, .022, BARE, 'xXZ')
@part
def bulbrow(): blk(-.5, .5, -.055, .055, 0, .025, CREAM, 'yYZ')

# ---------------------------------------------------------------- the heart of it: looks along +z, its lens 1.60 over the floor. Solids .46 x 1.15 x .50 and .42 x .62 x 1.2 on top
@part
def projector():
    G, N, C, B = M('steel', '#ffffff', 'body'), M('steel', '#ffffff', 'night'), M('bare', '#cfcfca'), M('plain', '#1d1b1b')
    blk(-.21, .21, 0, .05, -.33, .29, G, 'xXYzZ'); box((.24, 1.02, .28), (0, .56, -.10), G, r=0, taper=.82); blk(-.15, .15, 1.06, 1.16, -.45, .33, G)
    o_ = [(-.18, 1.24), (-.13, 1.19), (.13, 1.19), (.18, 1.24), (.18, 1.60), (.13, 1.65), (-.13, 1.65), (-.18, 1.60)]; side(o_, -.81, -.19, N); quads([([(x, y, z) for x, y in o_], (0, 0, e)) for z, e in ((-.81, -1), (-.19, 1))], N); blk(-.11, .11, 1.65, 1.695, -.72, -.28, G, 'xXYzZ'); cyl(.07, .15, (0, 1.765, -.56), G, seg=8); cyl(.095, .03, (0, 1.855, -.56), G, seg=8)      # the house of the lamp and its chimney
    quads([([(e * .183, 1.30 + i * .06, -.66), (e * .183, 1.30 + i * .06, -.44), (e * .183, 1.33 + i * .06, -.44), (e * .183, 1.33 + i * .06, -.66)], (e, 0, 0)) for i in range(4) for e in (-1, 1)], B)
    cyl(.05, .03, (.19, 1.52, -.30), C, 'x', seg=8)
    box((.24, .44, .30), (0, 1.48, .06), G, r=0); blk(.118, .130, 1.36, 1.62, -.025, .165, C, 'XyYzZ')      # the head, its door with the two wheels
    for y, z in ((1.57, .02), (1.41, .12)): cyl(.034, .03, (.143, y, z), B, 'x', seg=6)
    cyl(.055, .17, (0, 1.60, .28), C, 'z', seg=8); cyl(.082, .10, (0, 1.60, .40), B, 'z', seg=10); quads([([((.084 if k in (0, 3) else .060) * cos(TAU * (i + k // 2) / 10), 1.60 + (.084 if k in (0, 3) else .060) * sin(TAU * (i + k // 2) / 10), .456) for k in range(4)], (0, 0, 1)) for i in range(10)], C); quads([([(.06 * cos(TAU * i / 10), 1.60 + .06 * sin(TAU * i / 10), .454) for i in range(10)], (0, 0, 1))], M('plain', '#e9efff'))
    for y, z in ((2.02, .10), (.80, .21)):                               # the drums with the film, one window in each
        cyl(.245, .085, (0, y, z), N, 'x', seg=14)
        for s in (-1, 1):
            quads([([(s * .0475, y + .055 * cos(TAU * i / 6), z + .055 * sin(TAU * i / 6)) for i in range(6)], (s, 0, 0))], C)
            for k in range(3): a = TAU * k / 3 + .5; c, e = (y + .145 * cos(a), z + .145 * sin(a)), (.05 * cos(a), .05 * sin(a)); d = [(c[0] + e[0], c[1] + e[1]), (c[0] - e[1] * 1.1, c[1] + e[0] * 1.1), (c[0] - e[0], c[1] - e[1]), (c[0] + e[1] * 1.1, c[1] - e[0] * 1.1)]; quads([([(s * .0455, p, q) for p, q in d], (s, 0, 0))], M('plain', '#c9a45c'))
    blk(-.03, .03, 1.69, 1.80, .07, .13, G, 'xXzZ'); blk(-.03, .03, 1.02, 1.27, .17, .24, G, 'xXzZ')

run('drivein')
