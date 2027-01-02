"""Cars, trolleys, letter boxes and boards beside the road (src/art/side/wrecks.js and signs.js put them up)

Every part is one object with its origin on the ground below its middle, unless it says otherwise.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
rnd = lambda *k: random.Random(str(k)).random()
def quads(Q, mat, two=False):
    """[(corners, where they look), ...] as they are, flat"""
    P, N, I = [], [], []
    for p, d in Q:
        p = [v3(q) for q in p]; n = unit(np.cross(p[1] - p[0], p[2] - p[0])) if len(p) == 3 else unit(np.cross(p[2] - p[0], p[3] - p[1])); f = n.dot(v3(d)) > 0; n = n if f else -n
        for s in (1, -1) if two else (1,):
            o = len(P); P += [q - n * .002 * (s < 0) for q in p]; N += [n * s] * len(p)
            for i in range(1, len(p) - 1): I += [o, o + i, o + i + 1] if f == (s > 0) else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def prism(a, b, r, mat, n=4, flat=1., caps=False, turn_=.5):
    """a bar of n sides without ends"""
    a, b = v3(a), v3(b); t = unit(b - a); u = unit(np.cross(t, v3((0, 1, 0)) if abs(t[1]) < .9 else v3((1, 0, 0)))); w = np.cross(u, t); c = [u * math.cos((i + turn_) / n * TAU) * r * flat + w * math.sin((i + turn_) / n * TAU) * r for i in range(n)]
    Q = [([a + c[i], a + c[(i + 1) % n], b + c[(i + 1) % n], b + c[i]], c[i] + c[(i + 1) % n]) for i in range(n)]
    if caps: Q += [([a + k for k in c], -t), ([b + k for k in c], t)]
    quads(Q, mat)


# ------------------------------------------------------------------ a delivery van of the sixties, seen from its nose (+z)
NOSE = [(.46, 2.30), (.62, 2.37), (.95, 2.40), (1.20, 2.37), (1.33, 2.28), (1.98, 1.95), (2.12, 1.84), (2.24, 1.66)]
def wide(y): return .90 if y < 1.28 else lerp(.90, .80, (y - 1.28) / .8) if y < 2.08 else lerp(.80, .60, clamp((y - 2.08) / .16))
def nose(y):
    for (a, p), (b, q) in zip(NOSE, NOSE[1:]):
        if y <= b: return lerp(p, q, (y - a) / (b - a))
    return NOSE[-1][1]
def front(u, v):
    i = v * (len(NOSE) - 1); k = min(int(i), len(NOSE) - 2); y = lerp(NOSE[k][0], NOSE[k + 1][0], i - k); z = lerp(NOSE[k][1], NOSE[k + 1][1], i - k); x = (u - .5) * 2; return (x * wide(y), y, z - .05 * x * x - .17 * max(0, (abs(x) - .68) / .32) ** 2)
def wheel_(x, z, s, flat=0., tyre='#262422'):
    T_, H_ = M('plastic', tyre), M('steel', '#b9b2a0', 'rim'); n = 10; c = .35 - flat; R = [(.20, .11, H_), (.25, .125, T_), (.345, .12, T_), (.345, -.10, T_)]
    def p(r, o, i): a = i / n * TAU; y = c + math.sin(a) * r; low = max(0, .004 - y); return v3((x + s * (o + low * .5), max(.004, y), z + math.cos(a) * r))
    for (r0, o0, _), (r1, o1, m) in zip(R, R[1:]): quads([([p(r0, o0, i), p(r0, o0, i + 1), p(r1, o1, i + 1), p(r1, o1, i)], (s * .6 * (r1 < .34), math.sin((i + .5) / n * TAU), math.cos((i + .5) / n * TAU)) if r0 >= .34 else (s, 0, 0)) for i in range(n)], m)
    quads([([p(.20, .11, i), p(.20, .11, i + 1), p(.11, .07, i + 1), p(.11, .07, i)], (s, 0, 0)) for i in range(n)], H_); quads([([p(.11, .07, i * 2) for i in range(5)], (s, 0, 0))], M('bare', '#a8a59a'))
def drum(x, z, s): cyl(.15, .12, (x, .35, z), M('steel', '#5a4334'), 'x', seg=8); brick((.34, .2, .22), (x - s * .12, .1, z), M('block', '#a59c8c'))
def van(kind):
    P = M('sheet', '#ffffff', 'paint'); Q = M('sheet', '#ffffff', 'low'); D = M('plain', '#1c1a18'); G = M('plastic', '#27302f'); GD = M('plastic', '#756b58'); CH = M('bare', '#b9b6ab'); S_ = M('plain', '#3a342c'); bus = kind == 'a'
    # nose, with a hole for the windscreen
    us = [0, .05, .11, .20, .5, .80, .89, .95, 1]; n = len(NOSE) - 1; vs = [i / n for i in range(n + 1)]
    sheet(front, us, vs, (0, .2, 1), P, hem=False, hole=(.11, .89, 4 / n, 5 / n))
    sheet(lambda u, v: v3(front(u, v)) - v3((0, 0, .03)), [.10, .2, .5, .8, .90], [3.97 / n, 4.25 / n, 5.03 / n], (0, .2, 1), G, hem=False)
    quads([([v3(front(.5 + d, v)) + v3((0, 0, -.004)) for d, v in ((-.014, 4 / n), (.014, 4 / n), (.014, 5 / n), (-.014, 5 / n))], (0, .3, 1))], P)
    # sides: below the belt with arches for the wheels, above it leaning in
    zf = lambda y: nose(y) - .22
    for s in (-1, 1):
        X = .90; low = [(-2.30, .46)]
        for z in (-1.45, 1.45): low += [(z - .46, .46)] + [(z - math.cos(a) * .44, .38 + math.sin(a) * .44) for a in [PI * k / 6 for k in (.6, 1.5, 2.5, 3.5, 4.5, 5.4)]] + [(z + .46, .46)]
        low += [(zf(.46), .46), (zf(.62), .62), (zf(.95), .95)]; top = [(zf(1.20), 1.20), (zf(1.28), 1.28)]
        quads([([(s * X, a[1], a[0]), (s * X, b[1], b[0]), (s * X, .95, b[0]), (s * X, .95, a[0])][:3 if b[1] == .95 else 4], (s, 0, 0)) for a, b in zip(low, low[1:])] + [([(s * X, low[-2][1], low[-2][0]), (s * X, .95, low[-1][0]), (s * X, .95, low[-2][0])], (s, 0, 0))], Q)
        quads([([(s * X, .95, -2.30), (s * X, .95, zf(.95)), (s * X, 1.20, zf(1.2)), (s * X, 1.28, zf(1.28)), (s * X, 1.28, -2.30)], (s, 0, 0)), ([(s * X, 1.28, -2.3), (s * X, 1.28, zf(1.28)), (s * .8, 2.08, zf(2.08)), (s * .8, 2.08, -2.3)], (s, .1, 0))], P)
        up = lambda y, o=.008: s * (wide(y) + o)
        def pane(z0, z1, y0=1.36, y1=1.94, z2=None):
            z2 = z1 if z2 is None else z2; k = (.3); ym = lerp(y0, y1, k); zm = lerp(z1, z2, k); quads([([(up(y0, .006), y0 - .035, z0 - .035), (up(y0, .006), y0 - .035, z1 + .04), (up(y1, .006), y1 + .035, z2 + .035), (up(y1, .006), y1 + .035, z0 - .035)], (s, 0, 0))], S_)
            quads([([(up(ym, .015), ym, z0), (up(ym, .015), ym, zm), (up(y1, .015), y1, z2), (up(y1, .015), y1, z0)], (s, 0, 0))], G); quads([([(up(y0, .015), y0, z0), (up(y0, .015), y0, z1), (up(ym, .015), ym, zm), (up(ym, .015), ym, z0)], (s, 0, 0))], GD)
        pane(.74, 1.78, z2=1.50)
        if bus:
            for z in (-2.02, -1.12, -.22): pane(z, z + .74)
        else:      # two panels pressed into the tin
            for z, l in ((-2.16, 1.62), (-.30, .82)): quads([([(up(1.38), 1.38, z), (up(1.38), 1.38, z + l), (up(1.96), 1.96, z + l), (up(1.96), 1.96, z)], (s, 0, 0))], Q)
        # joints of the door, handle, strip of chrome, gutter
        line = lambda a, b, w=.016: quads([([(s * (wide(a[1]) + .007), a[1] - (0 if a[0] == b[0] else w / 2), a[0] - (w / 2 if a[0] == b[0] else 0)), (s * (wide(a[1]) + .007), a[1] + (0 if a[0] == b[0] else w / 2), a[0] + (w / 2 if a[0] == b[0] else 0)), (s * (wide(b[1]) + .007), b[1] + (0 if a[0] == b[0] else w / 2), b[0] + (w / 2 if a[0] == b[0] else 0)), (s * (wide(b[1]) + .007), b[1] - (0 if a[0] == b[0] else w / 2), b[0] - (w / 2 if a[0] == b[0] else 0))], (s, 0, 0))], D)
        line((.64, .54), (.64, 1.28)); line((.64, 1.28), (.64, 2.05)); line((1.90, 1.0), (1.90, 1.28)); line((.64, .54), (1.0, .54))
        if s < 0 or bus: line((-.42, .54), (-.42, 1.28)); line((-.42, 1.28), (-.42, 2.05))
        brick((.03, .03, .14), (s * .925, 1.12, .78), CH); brick((.02, .035, 4.1), (s * .908, 1.28, -.2), CH); brick((.05, .035, 4.06), (s * .815, 2.085, -.25), P)
        # roof, half of it
        xs = [(.80, 2.08), (.60, 2.24), (.3, 2.29), (0, 2.30)]
        zr = lambda x: 1.66 - .05 * (x / .6) ** 2 - .17 * max(0, (x / .6 - .68) / .32) ** 2
        for (x0, y0), (x1, y1) in zip(xs, xs[1:]): quads([([(s * x0, y0, -2.3), (s * x0, y0, zf(2.08) if x0 > .7 else zr(x0)), (s * x1, y1, zr(x1)), (s * x1, y1, -2.3)], (s * .4, 1, 0))], P)
        quads([([(s * .6, 2.24, zr(.6)), (s * .3, 2.29, zr(.3)), v3(front(.5 + s * .25, 1))], (0, 1, .4)), ([(s * .3, 2.29, zr(.3)), (0, 2.30, 1.66), v3(front(.5, 1)), v3(front(.5 + s * .25, 1))], (0, 1, .4))], P)
        # lamps, wipers, mirror
        L_ = lambda i, r, z: (s * .60 + math.cos(i / 8 * TAU) * r, .84 + math.sin(i / 8 * TAU) * r, z); quads([([L_(i, .125, 2.33), L_(i + 1, .125, 2.33), L_(i + 1, .092, 2.405), L_(i, .092, 2.405)], (math.cos((i + .5) / 8 * TAU), math.sin((i + .5) / 8 * TAU), .5)) for i in range(8)], CH); quads([([L_(i, .092, 2.40) for i in range(8)], (0, 0, 1))], M('tile', '#d8d2bd')); brick((.10, .05, .03), (s * .60, .635, 2.35), M('plastic', '#b8742c'))
        prism((s * .14, 1.37, 2.275), (s * .42, 1.52, 2.20), .007, D, 3); prism((s * .88, 1.42, 1.74), (s * 1.0, 1.50, 1.80), .010, CH, 3); brick((.15, .22, .03), (s * 1.0, 1.56, 1.80), D)
        brick((.09, .26, .035), (s * .78, .86, -2.315), M('plastic', '#8c2f22'))
    # the back: two doors with a window each
    quads([([(-.9, .46, -2.3), (.9, .46, -2.3), (.9, 1.28, -2.3), (-.9, 1.28, -2.3)], (0, 0, -1)), ([(-.9, 1.28, -2.3), (.9, 1.28, -2.3), (.8, 2.08, -2.3), (.6, 2.24, -2.3), (0, 2.30, -2.3), (-.6, 2.24, -2.3), (-.8, 2.08, -2.3)], (0, 0, -1))], P)
    quads([([(x - .008, .56, -2.307), (x + .008, .56, -2.307), (x + .008, 2.14, -2.307), (x - .008, 2.14, -2.307)], (0, 0, -1)) for x in (-.68, 0, .68)], D)
    for s in (-1, 1):
        quads([([(s * .10, 1.38, -2.308), (s * .62, 1.38, -2.308), (s * .60, 1.92, -2.308), (s * .10, 1.92, -2.308)], (0, 0, -1))], S_); quads([([(s * .13, 1.41, -2.316), (s * .59, 1.41, -2.316), (s * .575, 1.89, -2.316), (s * .13, 1.89, -2.316)], (0, 0, -1))], GD if s > 0 else G)
        for y in (.72, 1.2): brick((.05, .09, .03), (s * .70, y, -2.31), P)
    brick((.16, .035, .03), (.11, 1.14, -2.325), CH); brick((.42, .12, .02), (0, .66, -2.312), M('sheet', '#cfc7ae'))
    for z, k in ((2.43, 1), (-2.40, -1)): brick((1.74, .15, .07), (0, .50, z), CH); [brick((.06, .08, .14), (s * .5, .48, z - k * .09), D) for s in (-1, 1)]
    for y in (.74, .82, .90, .98): brick((.66, .03, .02), (0, y, 2.40), CH)
    # what is under it
    brick((1.44, .50, 4.3), (0, .68, 0), D); brick((1.74, .04, 4.2), (0, .97, 0), D)
    for z in (-1.45, 1.45): prism((-.7, .33, z), (.7, .33, z), .05, D, 4)
    fl = {'a': (.0, .05, .0, .03), 'b': (.05, .0, .06, .0), 'c': (.06, .06, .0, None)}[kind]
    for f, (s, z) in zip(fl, ((1, 1.45), (1, -1.45), (-1, 1.45), (-1, -1.45))):
        if f is None: drum(s * .76, z, s)
        else: wheel_(s * .76, z, s, f)
    if kind == 'b':      # a rack on the roof
        R_ = M('steel', '#4d4a44')
        for s in (-1, 1): prism((s * .62, 2.42, -2.0), (s * .62, 2.42, .9), .018, R_, 4); [prism((s * .70, 2.15, z), (s * .62, 2.42, z), .016, R_, 4) for z in (-1.9, -.55, .8)]
        for z in (-2.0, -1.42, -.84, -.26, .32, .9): brick((1.24, .025, .09), (0, 2.425, z), M('wood', '#8a7a62'))
    if kind == 'c': brick((.62, .09, .56), (0, 2.325, -.6), M('steel', '#8d8a80'))
@part
def van_a(): """a small bus"""; van('a')
@part
def van_b(): """a delivery van with a rack"""; van('b')
@part
def van_c(): """a delivery van that has lost a wheel"""; van('c')


# ------------------------------------------------------------------ shopping trolley. It is pushed towards +z
def trolley_(fine, flap=True):
    W = M('bare', '#b4b6b4'); H = M('plastic', '#ffffff', 'grip'); B = M('plastic', '#242322'); w0, w1 = .262, .215      # half as wide at the handle and in front
    top = lambda s, t: v3((s * lerp(w0, w1, t), lerp(.985, .945, t), lerp(-.40, .47, t))); bot = lambda s, t: v3((s * lerp(.235, .19, t), lerp(.53, .59, t), lerp(-.33, .36, t))); sd = lambda s: (s, .1, 0)
    def strip(a, b, w, d, along): along = v3(along) * w / 2; quads([([v3(a) - along, v3(b) - along, v3(b) + along, v3(a) + along], d)], W, two=True)
    def wire(a, b, w, d, along): prism(a, b, w * .5, W, 4) if fine else strip(a, b, w, d, along)
    for s in (-1, 1):
        n = 9 if fine else 11
        for i in range(n): t = (i + .35) / (n - .3); wire(bot(s, t), top(s, t), .012 if fine else .009, sd(s), (0, 0, 1))
        for a, b in ((.5, .5), (.25, .25), (.75, .75)) if fine else ((.34, .34), (.68, .68)): wire(lerp(bot(s, 0), top(s, 0), a), lerp(bot(s, 1), top(s, 1), b), .012 if fine else .009, sd(s), (0, 1, 0))
        wire(top(s, 0), top(s, 1), .024, sd(s), (0, 1, 0))
        prism((s * .25, .13, -.37), (s * .20, .13, .38), .017, W, 6) if fine else prism((s * .25, .13, -.37), (s * .20, .13, .38), .018, W, 3)
        prism((s * .245, .13, -.30), (s * .262, 1.0, -.44), .015, W, 6) if fine else prism((s * .245, .13, -.30), (s * .262, 1.0, -.44), .017, W, 3)
        if fine: prism((s * .215, .13, .22), (s * .20, .575, .12), .012, W, 5)
        for z, x in ((-.34, .25), (.34, .205)):
            n = 10 if fine else 5; r = .06; c = lambda i, o: (s * (x + o), .06 + math.sin((i + .5) / n * TAU) * r - (.011 if not fine else 0), z + math.cos((i + .5) / n * TAU) * r)
            quads([([c(i, -.014), c(i + 1, -.014), c(i + 1, .016), c(i, .016)], (0, math.sin((i + 1) / n * TAU), math.cos((i + 1) / n * TAU))) for i in range(n)] + [([c(i, .016) for i in range(n)], (s, 0, 0))] + ([([c(i, -.014) for i in range(n)], (-s, 0, 0))] if fine else []), B)
            if fine: brick((.045, .05, .05), (s * (x - .005), .115, z), W)
    n = 7 if fine else 6
    for i in range(n): u = (i + .5) / n * 2 - 1; wire((u * .19, .59, .36), (u * .215, .945, .47), .012 if fine else .009, (0, 0, 1), (1, 0, 0))
    for k, w in ((0, .02), (.5, .012), (1, .024)) if fine else ((0, .014), (.5, .009), (1, .02)): wire(lerp(bot(-1, 1), top(-1, 1), k), lerp(bot(1, 1), top(1, 1), k), w, (0, 0, 1), (0, 1, 0))
    if fine:
        for i in range(7): u = (i + .5) / 7 * 2 - 1; prism((u * .235, .53, -.33), (u * .19, .59, .36), .006, W, 4)
        for i in range(4): t = (i + .5) / 4; prism(bot(-1, t), bot(1, t), .006, W, 4)
        for i in range(7): u = (i + .5) / 7 * 2 - 1; prism((u * .235, .53, -.33), (u * .262, .985, -.40), .006, W, 4)
        prism((-.24, .13, -.30), (.24, .13, -.30), .014, W, 6)
    else:
        for i in range(6): u = (i + .5) / 6 * 2 - 1; strip((u * .235, .53, -.33), (u * .19, .59, .36), .009, (0, 1, 0), (1, 0, 0))
        for i in range(4): t = i / 3; strip(bot(-1, t), bot(1, t), .009, (0, 1, 0), (0, 0, 1))
        prism((-.24, .13, -.30), (.24, .13, -.30), .014, W, 3)
    if flap: quads([([(-.15, .74, -.377), (.15, .74, -.377), (.16, .93, -.408), (-.16, .93, -.408)], (0, 0, -1))], H, two=True)
    prism((-.285, 1.005, -.455), (.285, 1.005, -.455), .022, H, 8 if fine else 4, caps=fine)
@part
def trolley(): """for a line of them, seen from the road: few triangles"""; trolley_(0)
@part
def trolley_row(): """the same, pushed into the next one"""; trolley_(0, False)
@part
def trolley_near(): """the one that is yours"""; trolley_(1)


# ------------------------------------------------------------------ stakes and posts
@part
def marker():
    """a white post with a red tin reflector (looks at +z), 1.2 m"""
    wd = M('wood', '#d9d2bf'); box((.085, 1.5, .07), (0, .42, 0), M('wood', '#8a7a66'), r=.006); box((.095, .31, .08), (0, 1.03, 0), wd, r=.006); brick((.055, .13, .008), (0, 1.02, .044), M('tile', '#a8301f')); brick((.055, .13, .008), (0, 1.02, -.044), M('tile', '#c9c3b4'))
@part
def marker_broken():
    """the same, snapped off"""
    box((.085, .9, .07), (0, .12, 0), M('wood', '#8a7a66'), r=.006); mesh([(-.042, .57, -.035), (.042, .57, -.035), (.042, .57, .035), (-.042, .57, .035), (-.03, .76, -.02), (.02, .66, .02)], [[0, 1, 4], [1, 2, 5], [1, 5, 4], [2, 3, 5], [3, 0, 4], [3, 4, 5]], M('wood', '#b59a72'), 20)
@part
def pennant():
    """a thin pole with a red cloth, 2.2 m"""
    cyl(.024, 2.5, (0, .95, 0), M('wood', '#9a8668'), seg=6, r=0); f = lambda u, v: (.02 + u * .62, 2.14 - .36 * v * (1 - .55 * u) - .10 * u * u - .1 * u, .05 * math.sin(u * 6.5 + v) * u); R_ = M('plain', '#a33426'); sheet(f, 7, [0, .5, 1], (0, 0, 1), R_, hem=False); sheet(lambda u, v: v3(f(u, v)) - v3((0, 0, .002)), 7, [0, .5, 1], (0, 0, -1), R_, hem=False)
    ring(.03, .008, (0, 2.1, 0), M('plain', '#c9bb98'), seg=8, n=4); ring(.03, .008, (0, 1.79, 0), M('plain', '#c9bb98'), seg=8, n=4)
@part
def stump():
    """a telegraph pole that somebody drove into: what still stands. It broke towards +x"""
    wd = M('wood', '#77634c'); raw = M('wood', '#c2a678'); n = 10; r = .14; c = lambda i, y, k=1: (math.cos(i / n * TAU) * r * k, y, math.sin(i / n * TAU) * r * k); hi = [1.02, 1.22, 1.06, 1.38, 1.30, 1.62, 1.44, 1.50, 1.12, 1.18]
    quads([([c(i, -.6), c(i + 1, -.6), c(i + 1, hi[(i + 1) % n]), c(i, hi[i])], c(i + .5, 0)) for i in range(n)], wd); quads([([c(i, hi[i]), c(i + 1, hi[(i + 1) % n]), (.01, 1.0, .01)], (-c(i + .5, 0)[0], .8, -c(i + .5, 0)[2])) for i in range(n)], raw)
    for i, y in ((3, 1.5), (5, 1.8), (7, 1.68)): quads([([c(i - .3, 1.2, .8), c(i + .3, 1.2, .8), c(i, y, .75)], c(i, 0))], raw, two=True)
    ring(.147, .012, (0, .42, 0), M('bare', '#8d8a80'), seg=10, n=4)
@part
def pole():
    """the rest of it, lying along +x with its arm flat on the ground: its foot is at 0, its top at 5.2, the middle of it .15 over the ground"""
    wd = M('wood', '#77634c'); raw = M('wood', '#c2a678'); n = 8; c = lambda i, x, r: (x, .15 + math.sin(i / n * TAU) * r, math.cos(i / n * TAU) * r); e = [.10, .32, .18, .0, .26, .06, .22, .36]
    lathe([(.0, 0), (.115, 0), (.14, 4.86), (.0, 4.861)], (5.2, .15, 0), wd, rot=(0, 0, 90), seg=10); quads([([c(i, .36, .138), c(i + 1, .36, .138), c(i + .5, e[i], .10)], v3(c(i + .5, 0, 1)) - v3((0, .15, 0))) for i in range(n)], raw, two=True)
    box((.10, .09, 1.7), (4.65, .31, 0), wd, r=.008)
    for z in (-.72, -.42, .42, .72): cyl(.012, .1, (4.65, .40, z), M('steel', '#55504a'), seg=5, r=0); lathe([(.0, .10), (.035, .095), (.042, .05), (.03, .03), (.045, .0), (.045, -.01)], (4.65, .42, z), M('tile', '#cfd8d2'), seg=7)
def shards(seed, n, R):
    """broken glass on the ground"""
    P = {c: [] for c in ('#cfe0d8', '#9fbab0', '#e4ece6')}; k = list(P)
    for i in range(n):
        a = rnd(seed, i) * TAU; d = R * rnd(seed, i, 1) ** .7; x, z = math.cos(a) * d, math.sin(a) * d * .7; s = .018 + .045 * rnd(seed, i, 2) ** 2; t = rnd(seed, i, 3) * TAU; q = [(x + math.cos(t + j * 2.1 + rnd(seed, i, j, 5)) * s, .012 + .016 * rnd(seed, i, j, 6), z + math.sin(t + j * 2.1 + rnd(seed, i, j, 5)) * s) for j in range(3)]; P[k[i % 3]].append((q, (0, 1, 0)))
    for c, l in P.items(): quads(l, M('tile', c))
@part
def shards_a(): shards(3, 46, .62)
@part
def shards_b(): shards(8, 34, .48)
@part
def strip(): """a torn strip of chrome"""; C_ = M('bare', '#c9c6ba'); [prism(a, b, .018, C_, 4, flat=.4) for a, b in (((-.6, .02, 0), (-.1, .03, .05)), ((-.1, .03, .05), (.22, .12, .02)), ((.22, .12, .02), (.55, .02, -.14)))]


# ------------------------------------------------------------------ letter boxes: origin in the middle of the board they stand on, they open towards +z. The post is one metre, from 0 up
@part
def letterbox():
    c = M('sheet', '#ffffff', 'box'); d = M('sheet', '#c8c8c8', 'box'); r, h, L = .15, .19, .54; n = 8; sec = [(-r, 0), (r, 0)] + [(math.cos(a) * r, h + math.sin(a) * r) for a in [PI * i / n for i in range(n + 1)]]
    box((.26, .03, .50), (0, .002, 0), M('wood', '#8a7557'), r=.004)
    off = .018; m = len(sec); quads([([(sec[i][0], sec[i][1] + off, -L / 2), (sec[(i + 1) % m][0], sec[(i + 1) % m][1] + off, -L / 2), (sec[(i + 1) % m][0], sec[(i + 1) % m][1] + off, L / 2), (sec[i][0], sec[i][1] + off, L / 2)], v3((sec[i][0] + sec[(i + 1) % m][0], sec[i][1] + sec[(i + 1) % m][1] - .36, 0))) for i in range(m)], c)
    quads([([(x, y + off, -L / 2) for x, y in sec], (0, 0, -1))], c)
    big = [(x * 1.06, (y - .16) * 1.05 + .16 + off) for x, y in sec]
    for z in (L / 2 - .02, L / 2 + .012): quads([([(x, y, z) for x, y in big], (0, 0, 1 if z > L / 2 else -1))], d)
    quads([([(*big[i], L / 2 - .02), (*big[(i + 1) % m], L / 2 - .02), (*big[(i + 1) % m], L / 2 + .012), (*big[i], L / 2 + .012)], (big[i][0] + big[(i + 1) % m][0], big[i][1] + big[(i + 1) % m][1] - .36, 0)) for i in range(m)], d)
    for z in (-.14, .05): ring(.153, .006, (0, h + off, z), d, 'z', seg=14, n=4)
    brick((.03, .05, .03), (0, .30 + off, L / 2 + .026), M('bare', '#a8a59a')); brick((.07, .014, .016), (0, .07, L / 2 + .018), M('bare', '#a8a59a'))
    F_ = M('steel', '#b3361f'); brick((.008, .22, .028), (.160, .30, -.02), F_); brick((.012, .075, .12), (.160, .385, .025), F_); cyl(.016, .016, (.160, .205, -.02), M('bare', '#a8a59a'), 'x', seg=6, r=0)
@part
def letterpost(): """1 m, stretched"""; box((.10, 1, .10), (0, .5, 0), M('wood', '#8a7355'), r=.008)
@part
def letterarm(): """holds the board of a letter box: from the post up to it"""; w = M('wood', '#8a7355'); brick((.07, .06, .44), (0, -.045, 0), w); [brick((.05, .24, .05), (0, -.155, s * .125), w, (s * 42, 0, 0)) for s in (-1, 1)]
@part
def fencepost(): w = M('wood', '#8a7a66'); box((.10, 1.3, .10), (0, .25, 0), w, r=.01); mesh([(-.045, .903, -.045), (.045, .903, -.045), (.045, .903, .045), (-.045, .903, .045), (.01, .945, 0)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], w, 20)
@part
def fencerail(): """1 m along +x, stretched"""; box((1, .11, .035), (.5, 0, 0), M('wood', '#93836c'), r=.005)


# ------------------------------------------------------------------ signs on one post. The words are .09 before the middle of it
def signplate(w, h, y, post, z=.055, two=False):
    """a plate of folded tin with its clamps, on a steel post: `post` metres of it over the ground. Looks at +z"""
    st = M('steel', '#6d706c'); pl = M('sheet', '#ffffff', 'plate'); bk = M('bare', '#8e918c'); rim = M('sheet', '#ffffff', 'rim')
    box((.09, post + .5, .07), (0, post / 2 - .25, -.005), st, r=.008); brick((.11, .02, .09), (0, post + .005, -.005), st)
    brick((w, h, .012), (0, y + h / 2, z), pl)
    for s in (-1, 1): brick((.035, h + .05, .05), (s * (w / 2 + .01), y + h / 2, z - .002), rim); brick((w - .01, .035, .05), (0, y + h / 2 + s * (h / 2 + .005), z - .002), rim)
    for yy in (y + h * .24, y + h * .76):
        if not two: brick((w - .04, .05, .022), (0, yy, z - .018), bk)
        brick((.15, .04, .03), (0, yy, -.052 if not two else -.02), bk)
    lathe([(.20, -.06), (.17, .05), (.07, .09)], (0, 0, 0), M('concrete', '#9a9284'), seg=7)
@part
def roadsign(): signplate(1.90, .80, 1.40, 2.14)
@part
def camsign(): signplate(1.10, .70, 1.35, 2.0)
@part
def forksign():
    signplate(1.50, 1.30, 1.50, 2.72)
@part
def cam_post():
    """the speed camera: its post, and the board for the picture of the day that looks at the road (+z)"""
    st = M('steel', '#8b8f90'); wd = M('wood', '#8a6a48'); lathe([(.24, -.08), (.21, .05), (.10, .10)], (0, 0, 0), M('concrete', '#9a9284'), seg=8); box((.13, 1.94, .13), (0, .96, 0), st, r=.012); brick((.15, .5, .02), (0, .72, .07), st)
    for x in (-.30, .0, .30): box((.296, .62, .03), (x, 1.31, .12), wd, r=.004)
    for y in (1.13, 1.49): brick((.90, .05, .025), (0, y, .092), st)
    for s in (-1, 1): brick((.05, .70, .055), (s * .465, 1.31, .122), wd); brick((.88, .05, .055), (0, 1.31 + s * .325, .122), wd)
    brick((1.06, .03, .16), (0, 1.69, .14), M('sheet', '#8f8a7c'), (14, 0, 0)); brick((.34, .20, .012), (0, 1.26, .142), M('plain', '#d8d0ba')); brick((.07, .02, .02), (0, 1.365, .152), M('bare', '#a8a59a'))
@part
def cam_head():
    """its housing, origin in the middle of its foot on the post; the lens looks at +z"""
    st = M('steel', '#c3c6bf'); dk = M('plastic', '#171614'); ye = M('sheet', '#cf9a30'); cyl(.085, .09, (0, -.02, 0), M('steel', '#6d706c'), seg=10)
    box((.50, .56, .42), (0, .30, 0), st, r=.03); box((.60, .035, .60), (0, .605, .05), ye, (5, 0, 0), r=.01); [brick((.03, .12, .44), (s * .275, .545, .05), ye) for s in (-1, 1)]
    lathe([(.0, .0), (.07, .008), (.082, .035), (.092, .085), (.118, .085), (.122, -.01)], (0, .19, .212), dk, 'z', seg=14); cyl(.062, .006, (0, .19, .222), M('tile', '#33455a'), 'z', seg=12, r=0)
    brick((.36, .26, .02), (0, .435, .212), dk); brick((.30, .20, .012), (0, .435, .224), M('tile', '#e6e0cf'))
    for s in (-1, 1): [brick((.012, .022, .24), (s * .252, .2 + i * .05, -.02), dk) for i in range(4)]
    brick((.34, .42, .015), (0, .28, -.213), st); brick((.03, .07, .03), (.12, .30, -.225), M('bare', '#a8a59a')); tube([(-.18, .03, -.16), (-.2, -.1, -.14), (-.06, -.24, -.07)], .014, dk, seg=5, res=3)


# ------------------------------------------------------------------ big boards: origin in the middle of their lower edge, the words .072 before them
def face(w, h, wood='#8b7358', tin='#8f8f86', lines=3, empty=None):
    """sheets of tin on a frame of timber; empty: what colours the sheets had when nobody paints words on them any more"""
    wd = M('wood', wood); n = max(2, round(w / 1.25)); p = (w - .1) / n
    if empty is None:
        for i in range(n): brick((p, h - .08, .04 - .012 * (i % 2)), (-w / 2 + .05 + p * (i + .5), h / 2, .01), M('sheet', K_mix(tin, .86 + .22 * rnd(w, i))))
    else:
        for i in range(n):
            for j in range(3):
                c = empty(i, j); q = (h - .1) / 3
                if c is None: continue
                c, dx, dy, a = c; brick((p - .014, q - .014, .035), (-w / 2 + .05 + p * (i + .5) + dx, .05 + q * (j + .5) + dy, .035 + (.03 if a else 0)), M('sheet', K_mix(c, .85 + .25 * rnd('e', i, j))), (0, 0, a))
        for i in range(n + 1): brick((.06, h - .1, .05), (-w / 2 + .06 + (w - .12) * i / n, h / 2, -.03), wd)
    for s in (-1, 1): bar((.10, h + .02, .13), (s * (w / 2 - .05), h / 2, .035), wd, r=.01); bar((w - .2, .10, .13), (0, h / 2 + s * (h / 2 - .05), .035), wd, r=.01)
    bar((w + .06, .03, .20), (0, h + .022, .03), M('sheet', '#7c7a70'), r=.004)
    for i in range(lines): brick((w - .1, .13, .07), (0, h * (i + .5) / lines, -.046 if empty is None else -.09), wd)
def K_mix(c, k): return '#' + ''.join('%02x' % int(clamp(int(c[i:i + 2], 16) / 255 * k) * 255) for i in (1, 3, 5))
@part
def face_billboard(): face(9, 4)
@part
def face_worn():
    """nobody has paid for it for a long time: sheets in the colours of the last pictures, some gone, one hangs"""
    col = ['#b9b29c', '#8fa39a', '#b58e6c', '#c2b795', '#9f9a8b', '#a9715a']
    def e(i, j):
        if (i, j) in ((5, 2), (1, 0), (4, 2)): return None
        if (i, j) == (2, 2): return (col[1], .05, -.09, 9)
        return (col[int(rnd('c', i, j) * 6)], 0, 0, 0)
    face(9, 4, empty=e)
@part
def face_next(): face(7.4, 3.2, '#6f6253', '#7d7f7a')
@part
def face_ended(): face(3.6, 1.3, '#6f6253', '#7d7f7a', 2)
@part
def face_fork(): """4 % too small, it is stretched in the game"""; face(9.6, 4.8, '#8d6f4c', '#b5ae98', 4)
def leg(w, top, steel=0, foot=1):
    """a post, from -.9 to `top`. Origin on the ground"""
    if steel: s = M('steel', '#6b5f54'); [brick((w, top + .9, .022), (0, top / 2 - .45, z * (w / 2 - .011)), s) for z in (-1, 1)]; brick((.02, top + .9, w - .04), (0, top / 2 - .45, 0), s); brick((w + .02, .02, w + .02), (0, top, 0), s)
    else: box((w, top + .9, w), (0, top / 2 - .45, 0), M('wood', '#7d6850'), r=.014)
@part
def leg_billboard(): leg(.24, 7.2, 1)
@part
def leg_next(): leg(.24, 4.7, 1)
@part
def leg_ended(): leg(.18, 2.62)
@part
def leg_fork(): leg(.22, 4.9)
@part
def pier(): """its foot: concrete, on the ground wherever that is"""; box((.56, .9, .56), (0, -.33, 0), M('concrete', '#a39b8c'), r=.03)
@part
def brace(): """1 m from 0 up, stretched: a strut"""; brick((.13, 1, .13), (0, .5, 0), M('wood', '#7d6850'))
@part
def brace_steel(): s = M('steel', '#6b5f54'); brick((.10, 1, .015), (0, .5, .04), s); brick((.015, 1, .0725), (.0425, .5, -.004), s)
@part
def walk():
    """what the painters stand on: 9 m, its top at 0, its back edge at 0, towards +z"""
    wd = M('wood', '#8b7358'); st = M('steel', '#6b5f54')
    for i in range(4):
        for k in range(3): brick((2.97, .045, .25), (-3 + k * 3 + .01 * (i % 2), -.0225 + (.0 if (i + k) % 2 else -.006), .145 + i * .27), M('wood', K_mix('#8b7358', .85 + .3 * rnd('w', i, k))))
    for z in (.10, 1.0): brick((9, .055, .05), (0, -.078, z), st)
    for x in (-4.3, -1.45, 1.45, 4.3): brick((.05, .05, 1.0), (x, -.13, .54), st)
@part
def console(): """holds it: from a leg (z 0) out to +z 1.0 and up to -.155"""; s = M('steel', '#6b5f54'); brick((.08, .07, 1.0), (0, -.19, .5), s); prism((0, -1.25, .0), (0, -.2, .92), .05, s, 4); brick((.16, 1.3, .02), (0, -.80, -.008), s)
@part
def lamp_arm():
    """a lamp on a bent pipe that lights the board behind it. Origin where it is screwed on, the bulb at (0, -.25, .9)"""
    s = M('steel', '#55524c'); brick((.10, .10, .04), (0, -.02, .0), s); tube([(0, -.02, 0), (0, -.08, .3), (0, -.34, .68), (0, -.40, .92), (0, -.335, .985)], .018, s, seg=6, res=3); q = M('sheet', '#ffffff', 'shade'); pts = [(.03, .11), (.06, .09), (.10, .03), (.15, -.045)]; lathe(pts, (0, -.25, .90), q, rot=(135, 0, 0), seg=12); lathe([(r - .006, y - .008) for r, y in pts][::-1], (0, -.25, .90), M('plain', '#e9e2cc'), rot=(135, 0, 0), seg=12)
@part
def rungs():
    """a steel ladder of 4 m, it reaches 90 cm over what it leads to; climbed from +z"""
    s = M('steel', '#7a7d7a'); [brick((.05, 4.5, .035), (x, 1.77, 0), s) for x in (-.24, .24)]; [prism((-.22, .3 + i * .32, 0), (.22, .3 + i * .32, 0), .016, s, 5) for i in range(9)]; [brick((.04, .04, .14), (x, 3.0, -.07), s) for x in (-.24, .24)]
@part
def cabinet():
    """switches of the lamps: a foot of concrete with a steel box on it, its door looks at +z"""
    box((.50, .5, .50), (0, -.17, 0), M('concrete', '#a39b8c'), r=.02); box((.42, .31, .34), (0, .235, 0), M('steel', '#7f8a7c'), r=.012); brick((.36, .25, .015), (0, .235, .175), M('steel', '#8b9687')); brick((.50, .02, .44), (0, .40, .0), M('steel', '#737d70'), (4, 0, 0)); brick((.03, .06, .025), (.13, .24, .19), M('bare', '#a8a59a'))
@part
def desktop():
    """where the guard of the checkpoint sat: a small steel table that is cast into the ground. He sits at -z. Origin on the ground"""
    s = M('steel', '#6f7a70'); box((.70, .035, .50), (0, .7425, 0), M('steel', '#8a958a'), r=.008); brick((.62, .05, .42), (0, .70, 0), s); brick((.50, .36, .015), (0, .495, .19), s); brick((.70, .05, .018), (0, .785, .241), s)
@part
def deskleg(): brick((.05, 1.0, .05), (0, .20, 0), M('steel', '#6f7a70')); brick((.10, .012, .10), (0, .012, 0), M('steel', '#6f7a70'))
@part
def handsign():
    """three boards on a stake, painted by somebody: 1.8 x .6, its lower edge at 1.1. The words .09 before the middle of the stake"""
    w = M('wood', '#8a7a66'); box((.10, 2.2, .08), (0, .62, 0), w, r=.008)
    for i, (d, l) in enumerate(((.01, 1.86), (-.02, 1.90), (.0, 1.84))): brick((l, .20, .03), (d, 1.20 + i * .205, .058), M('wood', '#d9cfb4'))
    for s in (-1, 1): brick((.07, .58, .03), (s * .66, 1.40, .028), w)


run('sidewrecks')
