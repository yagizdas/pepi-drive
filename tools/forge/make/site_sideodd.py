"""Strange places beside the road: a fallen satellite, a car under the sand, a tower with nothing on it, a heap of tyres, a fence of doors (src/art/side/odd.js puts them up)

Every part is one object with its origin on the ground below its middle, unless it says otherwise.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
rnd = lambda *k: random.Random(str(k)).random()
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
def quads(Q, mat, two=False):
    """[(corners, where they look), ...] as they are, flat"""
    P, N, I = [], [], []
    for p, d in Q:
        p = [v3(q) for q in p]; n = unit(np.cross(p[1] - p[0], p[2] - p[0])) if len(p) == 3 else unit(np.cross(p[2] - p[0], p[3] - p[1])); f = n.dot(v3(d)) > 0; n = n if f else -n
        for s in (1, -1) if two else (1,):
            o = len(P); P += [q - n * .002 * (s < 0) for q in p]; N += [n * s] * len(p)
            for i in range(1, len(p) - 1): I += [o, o + i, o + i + 1] if f == (s > 0) else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)

_sh = K._shade
def softer():      # the sunk parts of a door lie only a centimetre deep: less shade there than in the corners of bigger things
    d = {k: BINS.pop(k) for k in list(BINS) if k[0].startswith('d_')}; _sh(); r = dict(BINS); BINS.clear(); BINS.update(d); _sh(dark=.42); BINS.update(r)
K._shade = softer


# ------------------------------------------------------------------ the satellite. Eight sides, two of them look out at +z
GOLD = ['#d39a2c', '#c88e26', '#dca636', '#bd8320', '#d09630']
ap = lambda r, a, y: (sin(a) * r, y, cos(a) * r)
@part
def sat_body():
    """the frame, what is in it, and gold foil round it that has torn on two sides"""
    R, n = .84, 8; al = M('bare', '#9a9b95'); dk = M('plain', '#2b2a27'); A = [(i - .5) / n * TAU for i in range(n)]
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]; m = (a + b) / 2 if i < n - 1 else a + TAU / 16; d = (sin(m), 0, cos(m)); quads([([ap(R - .16, a, .06), ap(R - .16, b, .06), ap(R - .16, b, 1.66), ap(R - .16, a, 1.66)], d)], dk)
        rod(ap(R - .05, a, .03), ap(R - .05, a, 1.72), .022, al, seg=4)
        for y in (.02, .86, 1.70): rod(ap(R - .05, a, y), ap(R - .05, b, y), .02, al, seg=4)
    quads([([ap(R - .03, a, 0) for a in A], (0, -1, 0)), ([ap(R - .03, a, 1.72) for a in A], (0, 1, 0))], al)
    for s in (-1, 1): lathe([(.03, 0), (.06, -.05), (.12, -.2), (.15, -.24)], (s * .3, 0, 0), M('bare', '#5b5148'), seg=10)
    # foil: small flat faces, each a little askew, so that it glitters like a crumpled sheet
    nu, nv = 4, 9; torn = {0: lambda u, v: (u - .55) ** 2 / .16 + (v - .52) ** 2 / .07 < 1 + .5 * rnd('t', int(u * 4), int(v * 9)), 1: lambda u, v: v > .55 and u < .55, 5: lambda u, v: (u - .4) ** 2 / .1 + (v - .3) ** 2 / .05 < 1}
    F_ = {c: [] for c in GOLD}
    def p(i, u, v):
        a, b = v3(ap(1, A[i], 0)), v3(ap(1, A[(i + 1) % n], 0)); q = a * (1 - u) + b * u; h = i * nu + round(u * nu); h %= n * nu; k = R + (0 if u in (0, 1) else .062 * (rnd('f', h, round(v * nv)) - .35)) ; return v3((q[0] * k, 1.71 * v + (0 if v in (0, 1) else .07 * (rnd('y', h, round(v * nv)) - .5)), q[2] * k))
    for i in range(n):
        for a in range(nu):
            for c in range(nv):
                u, v, U, V = a / nu, c / nv, (a + 1) / nu, (c + 1) / nv
                if i in torn and torn[i]((u + U) / 2, (v + V) / 2): continue
                q = [p(i, u, v), p(i, U, v), p(i, U, V), p(i, u, V)]; m = q[0] + q[2]; d = (m[0], 0, m[2]); k = rnd('c', i, a, c); F_[GOLD[int(k * 5)]].append(([q[0], q[1], q[2]], d)); F_[GOLD[int(k * 50) % 5]].append(([q[0], q[2], q[3]], d))
    for c, l in F_.items(): quads(l, M('bare', c))
    # rags of it that hang out
    for i, u, v, w, h, o in ((0, .18, .72, .2, -.30, .16), (0, .86, .62, .18, -.34, .22), (0, .5, .25, .26, -.22, .2), (1, .3, .56, .26, -.3, .26), (1, .62, .78, .16, -.26, .17), (5, .4, .45, .24, -.26, .18)):
        a = v3(p(i, max(0, u - w / 2), v)); b = v3(p(i, min(1, u + w / 2), v)); m = unit(v3((a[0] + b[0], 0, a[2] + b[2]))); c = (a + b) / 2 + m * o + v3((0, h * .45, 0)); e = (a + b) / 2 + m * o * .9 + v3((.04, h, 0)); quads([([a, b, c], m), ([a, c, e], m), ([b, e, c], m)], M('bare', GOLD[i % 3]), two=True)
    # boxes and wires in the open side
    for x, y, w, h, c in ((-.14, .50, .28, .3, '#6d7468'), (.17, .66, .2, .42, '#8a8f8c'), (-.1, .9, .24, .2, '#9d7b3c'), (.15, 1.18, .24, .16, '#55606a')): bar((w, h, .12), (x, y, .69), M('steel', c), r=.008)
    tube([(-.2, .66, .76), (-.1, .8, .9), (.08, .7, .93), (.12, .5, .78)], .012, M('plastic', '#8c2f22'), seg=4, res=3); tube([(-.05, 1.0, .76), (.02, .86, .88), (.1, .58, .97), (.02, .3, .93)], .010, M('plastic', '#d2c9b0'), seg=4, res=3)
    lathe([(.86, 1.72), (.80, 1.80), (.50, 2.06), (.34, 2.10), (.30, 2.18), (0, 2.18)], (0, 0, 0), M('steel', '#d9d3c2'), seg=8, smooth_=10)
    for i in (1, 3, 5, 7): a = i / 8 * TAU; lathe([(.015, .0), (.03, .02), (.06, .10)], (sin(a) * .70, 1.84, cos(a) * .70), M('bare', '#6a5f52'), seg=6)


@part
def sat_dish():
    """origin: where it sits on the body. One side of it is folded in"""
    R = 1.08; nu, nv = 20, 4
    def f(u, v, o=0.):
        a = u * TAU; r = .05 + (R - .05) * v; k = math.exp(-((a - 2.3) / .42) ** 2) * smooth(.35, 1, v); r *= 1 - .24 * k; return (sin(a) * r, .07 + .42 * (r / R) ** 2 + .30 * k + .015 * sin(a * 3) * v - o, cos(a) * r)
    skin(f, nu, nv, lambda p: (-p[0] * .5, 1, -p[2] * .5), M('steel', '#dcd6c6')); skin(lambda u, v: f(u, v, .018), nu, nv, lambda p: (p[0] * .5, -1, p[2] * .5), M('steel', '#a9a493'))
    tube([f(i / nu, 1, .008) for i in range(nu)], .016, M('bare', '#9a9b95'), seg=4, closed=True); cyl(.10, .12, (0, .03, 0), M('bare', '#8b8c86'), seg=8)
    for i in range(3): a = i / 3 * TAU + .3; p = f(a / TAU, .72); rod(p, (sin(a) * .05, .70, cos(a) * .05), .010, M('bare', '#8b8c86'), seg=4)
    lathe([(0, .58), (.09, .60), (.05, .68), (.05, .74), (.02, .76), (.02, .80), (0, .80)], (0, 0, 0), M('steel', '#c9c2ae'), seg=8)


def cells(x0, x1, nx, miss=()):
    l = []; w = (x1 - x0) / nx; d = 1.24 / 5; D = []
    for i in range(nx):
        for j in range(5):
            a, b, c, e = x0 + i * w + .010, x0 + (i + 1) * w - .010, -.62 + j * d + .010, -.62 + (j + 1) * d - .010; q = [(a, .0205, c), (b, .0205, c), (b, .0205, e), (a, .0205, e)]
            if (i, j) in miss: D.append(((q[0], q[1], q[3]), (0, 1, 0)))
            else: l.append((q, (0, 1, 0)))
    return l, D
def wingpart(x0, x1, nx, miss=()):
    brick((x1 - x0, .032, 1.3), ((x0 + x1) / 2, 0, 0), M('bare', '#b9b8ae')); a, b = cells(x0, x1, nx, miss); quads(a, M('plastic', '#0f2c7c'));
    if b: quads(b, M('plastic', '#16233c'))
    for z in (-.4, .4): brick((x1 - x0 - .06, .03, .04), ((x0 + x1) / 2, -.030, z), M('bare', '#86867d'))
@part
def sat_panel():
    """one leaf of a wing, 1 m along x, its cells up. Origin: its middle"""
    wingpart(-.5, .5, 4, ((2, 1),))
    for z in (-.45, .45): brick((.10, .05, .07), (-.53, 0, z), M('bare', '#77776f'))
@part
def sat_panel_b():
    """the same, folded across and with half of its cells gone"""
    for s in (-1, 1):
        n = len(BINS.get((CUR.part, CUR.name, 'bare', bool(CUR.half)), [])); q = {k: len(v) for k, v in BINS.items()}; wingpart(-.5 if s < 0 else 0, 0 if s < 0 else .5, 2, ((1, 0), (0, 2), (1, 3)) if s > 0 else ((1, 1), (0, 4)))
        for k, v in BINS.items():
            for i in range(q.get(k, 0), len(v)):
                P, N, C, U, I = v[i]; a = -s * .42; c, e = cos(a), sin(a); R = np.array([[c, -e, 0], [e, c, 0], [0, 0, 1]]); v[i] = (P @ R.T, N @ R.T, C, U, I)
    rod((-.01, -.03, -.66), (.02, .0, .66), .018, M('bare', '#77776f'), seg=4)
@part
def sat_arm():
    """from the body (origin) out along x to the first leaf"""
    m = M('bare', '#9a9b95'); rod((-.12, 0, 0), (.12, 0, 0), .05, m, seg=8)
    for s in (-1, 1): rod((.06, 0, 0), (.15, 0, s * .45), .018, m, seg=4)
@part
def sat_tank():
    """a tank for gas, half in the ground"""
    lathe([(.335, -.05), (.335, .06), (.30, .19), (.20, .29), (.08, .335), (0, .34)], (0, 0, 0), M('bare', lambda p, n: mix('#4a4038', '#c9c4b4', (p[0] + .25) * 1.6 + .4 * rnd('k', round(p[0], 2), round(p[2], 2)))), seg=14); ring(.338, .018, (0, .06, 0), M('bare', '#7d6b52'), seg=14, n=4); cyl(.035, .10, (0, .38, 0), M('bare', '#8b7a55'), seg=6)
def rag(seed, w, d, h):
    nx, nz = 5, 4; p = lambda i, j: ((i / nx - .5) * w + .08 * (rnd(seed, 'x', i, j) - .5), .012 + h * rnd(seed, 'y', i, j) ** 2, (j / nz - .5) * d + .08 * (rnd(seed, 'z', i, j) - .5)); L = {}
    for i in range(nx):
        for j in range(nz):
            if (i in (0, nx - 1) and j in (0, nz - 1)) or rnd(seed, i, j) < .08: continue
            L.setdefault(GOLD[int(rnd(seed, 'c', i, j) * 5)], []).extend([((p(i, j), p(i + 1, j), p(i + 1, j + 1)), (0, 1, 0)), ((p(i, j), p(i + 1, j + 1), p(i, j + 1)), (0, 1, 0))])
    for c, l in L.items(): quads(l, M('bare', c), two=True)
@part
def sat_rag_a(): """a sheet of foil on the ground"""; rag(3, 1.1, .7, .16)
@part
def sat_rag_b(): rag(8, .7, .55, .12)


# ------------------------------------------------------------------ a car that the sand has nearly covered. It looks to -x, y 0 is where the sand is
@part
def car():
    """only what one can still see of it: roof, windows, the upper side of bonnet and boot"""
    pa = lambda f=1.: M('steel', shade('#ffffff', f), 'paint'); ch = M('bare', '#a9a69b'); rub = M('plastic', '#23211e')
    def deck(u, v):      # from the nose to the tail, across
        x = lerp(-2.14, 2.10, u); t = abs(v * 2 - 1); e = min(1, (x + 2.14) / .22, (2.10 - x) / .16); w = .82 - .10 * (1 - e) ** 2; y = .27 - .03 * abs(x) / 2 - .05 * (1 - e) ** 2; z = (v * 2 - 1); rim = max(0, (t - .78) / .22)
        return (x, y + .035 * (1 - t ** 2) - .05 * rim ** 2 + (.022 if .70 < t < .9 else 0), z * w)
    skin(deck, [0, .025, .06, .18, .30, .72, .80, .92, .97, 1], [0, .05, .11, .18, .5, .82, .89, .95, 1], (0, 1, 0), pa())
    for s in (-1, 1): skin(lambda u, v: (deck(u, (s + 1) / 2)[0], lerp(-.34, deck(u, (s + 1) / 2)[1], v), deck(u, (s + 1) / 2)[2] + s * .03 * sin(v * PI)), [0, .025, .06, .30, .72, .92, .97, 1], [0, .5, .85, 1], (0, 0, s), pa())
    for e in (0, 1): skin(lambda u, v: (deck(e, u)[0] + (e * 2 - 1) * .02 * sin(v * PI), lerp(-.34, deck(e, u)[1], v), deck(e, u)[2]), 6, 2, (e * 2 - 1, 0, 0), pa(.92))
    # nose: two lamps and the upper bars of the grille, a bumper that the sand holds
    for s in (-1, 1): lathe([(.105, 0), (.105, .03), (.085, .035), (.08, .02), (.04, .034), (0, .04)], (-2.14, .11, s * .60), ch, rot=(0, 0, 90), seg=12)
    brick((.02, .13, .86), (-2.155, .10, 0), M('plain', '#1d1b19'))
    for y in (.065, .105, .145): brick((.02, .012, .84), (-2.168, y, 0), ch)
    for x in (-2.24, 2.20): sweep([(x + (.10 if x < 0 else -.10), .0, -.85), (x, .0, -.74), (x, .0, .74), (x + (.10 if x < 0 else -.10), .0, .85)], [(-.03, -.05), (.03, -.05), (.035, .03), (-.03, .05)], ch)
    for s in (-1, 1): bar((.02, .07, .22), (2.125, .13, s * .62), M('plastic', '#8e2a1e'), r=.006)
    for s in (-1, 1):      # lines of the lids
        quads([(((-2.06, deck(.019, .5 + s * .36)[1] + .006, s * .575), (-2.06, .258, s * .59), (-.90, .296, s * .59), (-.90, .296, s * .575)), (0, 1, 0))], M('plain', '#1f1c1a'))
    # the glass house: dark panes, sand behind them up to half their height
    lo = [(-.92, .275, .72), (1.22, .275, .72)]; hi = [(-.38, .665, .585), (.84, .665, .585)]; gl = M('plastic', '#2b3836'); sa = M('plain', '#d8d4cc', 'sand'); at_ = lambda a, b, k: tuple(lerp(a[i], b[i], k) for i in range(3)); fl = lambda p: (p[0], p[1], -p[2])
    def pane(a, b, A, B, d, k0, k1): quads([((a, b, at_(b, B, k1), at_(a, A, k0)), d)], sa); quads([((at_(a, A, k0), at_(b, B, k1), B, A), d)], gl)
    for s, f in ((1, lambda p: p), (-1, fl)): pane(f(lo[0]), f(lo[1]), f(hi[0]), f(hi[1]), (0, .3, s), .30 if s > 0 else .62, .55 if s > 0 else .40)
    pane(lo[0], fl(lo[0]), hi[0], fl(hi[0]), (-1, .5, 0), .2, .35); pane(lo[1], fl(lo[1]), hi[1], fl(hi[1]), (1, .5, 0), .5, .3)
    for f in (lambda p: p, fl):
        for a, b in zip(lo, hi): tube([f(a), f(at_(a, b, .5)), f(b)], .036, pa(.96), seg=6, res=1)
        rod(f((.20, .27, .728)), f((.22, .665, .592)), .026, pa(.96), seg=4); rod(f(at_(lo[0], lo[1], .02)), f(at_(lo[0], lo[1], .98)), .014, ch, seg=4)
    def roof(u, v): x = lerp(-.47, .93, u); t = v * 2 - 1; e = 1 - min(1, min(u, 1 - u) / .2); return (x, .672 + .052 * (1 - t ** 4) - .035 * e * e + .012, t * (.63 - .035 * e * e))
    skin(roof, [0, .07, .2, .5, .8, .93, 1], [0, .06, .18, .5, .82, .94, 1], (0, 1, 0), pa()); quads([([roof(0, 0), roof(1, 0), roof(1, 1), roof(0, 1)], (0, -1, 0))], M('plain', '#3a352e'))
    tube([roof(0, .06), roof(.07, 0), roof(.5, 0), roof(.93, 0), roof(1, .06), roof(1, .94), roof(.93, 1), roof(.5, 1), roof(.07, 1), roof(0, .94)], .014, ch, seg=4, closed=True, smooth_=False)
    for s in (-1, 1): bar((.03, .07, .13), (-.70, .37, s * .80), ch, r=.008); rod((-.72, .29, s * .74), (-.70, .35, s * .79), .009, ch, seg=4)
@part
def rack():
    """of steel and boards, for the roof. Its upper side is at y 0"""
    m = M('steel', '#3a3631'); w = M('wood', '#9a7a52')
    for s in (-1, 1): rod((-.52, -.045, s * .50), (.52, -.045, s * .50), .014, m, seg=5)
    for x in (-.45, .45):
        for s in (-1, 1): brick((.04, .075, .03), (x, -.085, s * .50), m)
    for i in range(6): brick((.10, .022, 1.08), (-.45 + i * .18, -.011, 0), w)
@part
def aerial():
    """a whip with a red rag, so that somebody finds the car again. Origin: where it is screwed on"""
    cyl(.022, .05, (0, .02, 0), M('bare', '#8b8c86'), seg=6); tube([(0, .03, 0), (.01, .55, 0), (.10, 1.18, .02)], .006, M('bare', '#6f6d66'), seg=4, res=2)
    p = [(.085, 1.15, .018), (.07, .98, .012), (.20, 1.13, .06), (.19, .95, .03), (.33, 1.08, -.01), (.31, .93, .02)]; r = M('plain', '#b8382b'); quads([((p[0], p[1], p[3], p[2]), (0, 0, 1)), ((p[2], p[3], p[5], p[4]), (0, 0, 1))], r, two=True)
@part
def parasol():
    """planted in the sand, 2.3 m, a torn strip of cloth"""
    rod((0, -.3, 0), (0, 2.34, 0), .022, M('wood', '#cbb995'), seg=8); cyl(.03, .07, (0, 2.34, 0), M('bare', '#a9a69b'), seg=6); cyl(.035, .05, (0, 1.88, 0), M('bare', '#a9a69b'), seg=6); n = 8; top = (0, 2.27, 0)
    for i in range(n):
        a, b = i / n * TAU, (i + 1) / n * TAU; m = (a + b) / 2; c = M('plain', '#dfa63a' if i % 2 else '#eadfc6'); P = lambda t, r, y: (sin(t) * r, y, cos(t) * r); q = [P(a, .62, 2.14), P(m, .58, 2.125), P(b, .62, 2.14)]; e = [P(a, 1.08, 1.90), P(m, 1.01, 1.88), P(b, 1.08, 1.90)]; d = (sin(m) * .4, 1, cos(m) * .4); v = (sin(m), 0, cos(m))
        l = [((top, q[0], q[1]), d), ((top, q[1], q[2]), d)]
        if i != 5: l += [((q[0], e[0], e[1], q[1]), d), ((q[1], e[1], e[2], q[2]), d), ((e[0], P(a, 1.09, 1.80), P(m, 1.02, 1.76), e[1]), v), ((e[1], P(m, 1.02, 1.76), P(b, 1.09, 1.80), e[2]), v)]
        else: l += [((q[0], e[0], P(a + .2, .90, 1.93)), d), ((q[1], q[2], P(b - .1, .84, 1.78)), d)]
        quads(l, c, two=True); rod(P(a, .03, 2.25), P(a, 1.07, 1.89), .008, M('bare', '#77746a'), seg=4); rod(P(a, .03, 1.89), P(a, .60, 2.13), .006, M('bare', '#77746a'), seg=4)
@part
def stake():
    """a post driven into the ground, 1.2 m, with a rope round it"""
    bar((.10, 1.5, .09), (0, .45, 0), M('wood', '#96724a'), r=.012); brick((.115, .05, .105), (0, 1.12, 0), M('bare', '#6b5b4a'))
    for y in (.20, .235, .27): ring(.072, .014, (0, y, 0), M('plain', '#b59a6a'), rot=(rnd(y) * 6, 0, 4), seg=8, n=4)
@part
def hook():
    """a stand for coats, driven into the ground"""
    rod((0, -.3, 0), (0, 1.72, 0), .026, M('wood', '#8a623c'), seg=8); lathe([(.02, 0), (.045, .05), (0, .09)], (0, 1.70, 0), M('wood', '#8a623c'), seg=6)
    for i in range(4): a = i * PI / 2 + .4; tube([(sin(a) * .02, 1.56, cos(a) * .02), (sin(a) * .13, 1.55, cos(a) * .13), (sin(a) * .17, 1.66, cos(a) * .17)], .010, M('wood', '#8a623c'), seg=4, res=1)


# ------------------------------------------------------------------ the tower
@part
def log():
    """a round timber, 1 m up from the origin, stretched in the game"""
    cyl(.085, 1, (0, .5, 0), M('wood', '#ffffff', 'wood'), seg=7, r=0, top=.075)
@part
def lath(): """a board on edge, 1 m up, without its ends"""; x, z = .05, .017; quads([(((a, 0, b), (c, 0, d), (c, 1, d), (a, 1, b)), (a + c, 0, b + d)) for a, b, c, d in ((x, -z, x, z), (x, z, -x, z), (-x, z, -x, -z), (-x, -z, x, -z))], M('wood', '#ffffff', 'wood'))
@part
def footing():
    """a block of concrete that a leg stands in; its upper side is 14 cm over the ground"""
    box((.50, .74, .50), (0, -.23, 0), M('concrete', '#aaa395'), r=.03, taper=.86); brick((.24, .02, .24), (0, .148, 0), M('bare', '#6d5a48'))
@part
def deck():
    """boards on joists, 2 m square. Its upper side is at y 0"""
    for i in range(9): brick((.205, .035, 2.0 + .10 * rnd('b', i)), (-.90 + i * .225, -.0175, .03 * (rnd('c', i) - .5)), M('wood', shade('#ffffff', .82 + .25 * rnd('d', i)), 'wood'))
    for z in (-.86, 0, .86): brick((2.04, .085, .07), (0, -.078, z), M('wood', '#c9c9c9', 'wood'))
@part
def railing():
    """one side of it, 1.9 m along x, 1 m high"""
    w = M('wood', '#ffffff', 'wood')
    for x in (-.93, .93): brick((.07, 1.02, .07), (x, .50, 0), w)
    brick((1.98, .04, .10), (0, 1.03, 0), w); brick((1.80, .09, .03), (0, .55, 0), w); brick((1.80, .09, .03), (0, .12, 0), w)
@part
def railing_s():
    """the same for the sides: it runs from the post of the one behind (-x) to a post of its own"""
    w = M('wood', '#ffffff', 'wood'); brick((.07, 1.02, .07), (.93, .50, 0), w); brick((1.855, .04, .10), (.05, 1.03, 0), w)
    for y in (.55, .12): brick((1.81, .09, .03), (0, y, 0), w)
@part
def ladder():
    """3.2 m of a ladder, ten rungs"""
    m = M('steel', '#ffffff', 'paint')
    for s in (-1, 1): brick((.022, 3.2, .055), (s * .25, 1.6, 0), m)
    for i in range(10): y = .3 + i * .32; c = [(y - .017, 0), (y, .017), (y + .017, 0), (y, -.017)]; quads([(((-.24, *c[k]), (.24, *c[k]), (.24, *c[(k + 1) % 4]), (-.24, *c[(k + 1) % 4])), (0, c[k][0] + c[(k + 1) % 4][0] - 2 * y, c[k][1] + c[(k + 1) % 4][1])) for k in range(4)], M('bare', '#a89a80'))
@part
def laddertop():
    """where one holds on when one climbs over the edge"""
    for s in (-1, 1): tube([(s * .25, 0, 0), (s * .26, .75, 0), (s * .31, .98, -.06), (s * .33, 1.0, -.30), (s * .33, .80, -.36)], .020, M('steel', '#ffffff', 'paint'), seg=5, res=1)
@part
def ladderfoot():
    for s in (-1, 1): brick((.022, .5, .055), (s * .25, -.25, 0), M('steel', '#ffffff', 'paint'))
@part
def signpost():
    """a post with a board, 1.48 m wide. The face of it is at z .062, its middle at y 1.15"""
    brick((.10, 1.66, .08), (0, .53, 0), M('wood', '#8d6440')); brick((1.48, .36, .03), (0, 1.15, .046), M('wood', '#d9cfb4'))
    for x in (-.03, .03): cyl(.009, .006, (x, 1.15, .064), M('bare', '#77746a'), 'z', seg=6)


# ------------------------------------------------------------------ tyres
def tyre_(white):
    n = 12; R = [(.190, .150), (.285, .190)] + ([(.322, .184)] if white else []) + [(.356, .158), (.356, .036), (.285, .0), (.190, .045)]; rub = '#ffffff'
    def strip(pr, mat):
        V = [(cos(i / n * TAU) * r, y, sin(i / n * TAU) * r) for r, y in pr for i in range(n)]; c = v3((0, .095, 0)); P, N, I = [], [], []
        ns = []
        for k, (r, y) in enumerate(pr): a, b = pr[max(0, k - 1)], pr[min(len(pr) - 1, k + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); ns.append((-dy / l, dx / l))
        for k, (r, y) in enumerate(pr):
            nr, ny = ns[k]
            if (r - .27) * nr + (y - .095) * 1.5 * ny < 0: nr, ny = -nr, -ny
            for i in range(n): t = i / n * TAU; P.append((cos(t) * r, y, sin(t) * r)); N.append((cos(t) * nr, ny, sin(t) * nr))
        for k in range(len(pr) - 1):
            for i in range(n):
                a, b, c_, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i; f = np.cross(v3(P[b]) - v3(P[a]), v3(P[c_]) - v3(P[a])).dot(v3(N[a]) + v3(N[c_])) > 0; I += [a, b, c_, a, c_, d] if f else [a, c_, b, a, d, c_]
        K._raw(P, N, I, mat)
    m = M('plastic', '#ffffff', 'rubber')
    if white: strip(R[:2], m); strip(R[1:3], M('plastic', '#cfc6b0')); strip(R[2:], m); strip([R[-1], R[0]], M('plain', '#8a8a8a', 'rubber'))
    else: strip(R[:2], m); strip(R[1:4], m); strip(R[3:], m); strip([R[-1], R[0]], M('plain', '#8a8a8a', 'rubber'))
@part
def tyre(): """lying, 19 cm high"""; tyre_(False)
@part
def tyre_w(): """with a white ring"""; tyre_(True)
@part
def tyresign():
    """two posts and a board behind the heap; its face is at z .057, its middle at y 1.95"""
    for x in (-.62, .62): bar((.09, 2.72, .08), (x, .96, 0), M('wood', '#8d6440'), r=.01)
    bar((1.66, .66, .03), (0, 1.95, .041), M('wood', '#ffffff', 'board'), r=.006); brick((1.5, .07, .04), (0, 1.35, -.06), M('wood', '#8d6440'))


# ------------------------------------------------------------------ doors, .83 x 1.94, origin: middle of the lower edge. Both sides are alike
W, H, TH = .83, 1.94, .042
PT = lambda f=1.: M('wood', shade('#ffffff', f), 'paint')
def flat(w, h, t, x, y, mat, lips=False):
    """a board of which one only sees its two faces (lips: and its upper and lower edge)"""
    a, b, c, d = x - w / 2, x + w / 2, y - h / 2, y + h / 2; Q = [(((a, c, s * t / 2), (b, c, s * t / 2), (b, d, s * t / 2), (a, d, s * t / 2)), (0, 0, s)) for s in (-1, 1)]
    if lips: Q += [(((a, e, -t / 2), (b, e, -t / 2), (b, e, t / 2), (a, e, t / 2)), (0, k, 0)) for e, k in ((c, -1), (d, 1))]
    quads(Q, mat)
def knob(y=.98, x=.34):
    for s in (-1, 1): lathe([(.014, 0), (.030, .045), (0, .068)], (x, y, s * TH / 2), M('bare', '#a89a6c'), axis='z' if s > 0 else '-z', seg=6)
def frame(rails, lo=0):
    for s in (-1, 1): brick((.11, H, TH), (s * (W / 2 - .055), H / 2, 0), PT())
    for y, h in rails: flat(W - .22, h, TH - .002, 0, y, PT(), True)
def leaf(y0, y1, t=.016, f=.90, x=0, w=W - .22): flat(w, y1 - y0, t, x, (y0 + y1) / 2, PT(f))
@part
def d_four():
    """four sunk panels"""
    frame([(.11, .22), (.93, .16), (1.88, .12)]); flat(.10, 1.7, TH - .006, 0, .98, PT()); leaf(.20, 1.84); knob()
    for s in (-1, 1): flat(.155, .50, .028, s * .177, .535, PT(.96)); flat(.155, .68, .028, s * .177, 1.415, PT(.96))
@part
def d_six():
    frame([(.10, .20), (.70, .10), (1.34, .10), (1.88, .12)]); leaf(.18, 1.84)
    for a, b in ((.28, .57), (.83, 1.21), (1.47, 1.74)):
        for s in (-1, 1): flat(.17, b - a - .03, .030, s * .165, (a + b) / 2, PT(.96))
    flat(.09, 1.7, TH - .006, 0, .98, PT())
    knob(1.02)
@part
def d_pane():
    """a window in its upper half, the glass is gone"""
    frame([(.11, .22), (.90, .16), (1.88, .12)]); leaf(.20, .84); brick((.03, .86, .026), (0, 1.40, 0), PT()); flat(W - .22, .03, .024, 0, 1.40, PT(), True); flat(.42, .46, .030, 0, .52, PT(.96)); knob(.96)
@part
def d_plank():
    """boards and two ledges"""
    for i in range(5): brick((.158, H - .03 * rnd('p', i), .024), (-.332 + i * .166, H / 2 - .015 * rnd('p', i), 0), PT(.84 + .2 * rnd('q', i)))
    for y in (.30, 1.62):
        for s in (-1, 1): brick((.76, .13, .018), (0, y, s * .021), PT(.9))
    brick((.10, 1.34, .012), (0, .96, .018), PT(.86), rot=(0, 0, -26)); knob(1.0)
@part
def d_round():
    """smooth, a round hole for a window"""
    plate([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], TH, (0, 0, 0), PT(), r=0, holes=[[(cos(i / 10 * TAU) * .17, 1.46 + sin(i / 10 * TAU) * .17) for i in range(10)]])
    for s in (-1, 1): quads([([(cos(a) * r, 1.46 + sin(a) * r, s * (TH / 2 + .008)) for a, r in ((i / 10 * TAU, .162), ((i + 1) / 10 * TAU, .162), ((i + 1) / 10 * TAU, .21), (i / 10 * TAU, .21))], (0, 0, s)) for i in range(10)], M('bare', '#a9a69b'))
    flat(.70, .22, TH + .016, 0, .16, M('bare', '#a39e90'))
    knob()
@part
def d_iron():
    """of a workshop: sheet steel, a bar across, a slot of a window"""
    w0, w1, y0, y1 = -.10, .24, 1.34, 1.62; s_ = M('sheet', '#ffffff', 'paint')
    for a, b, c, d in ((-W / 2, W / 2, 0, y0), (-W / 2, W / 2, y1, H), (-W / 2, w0, y0, y1), (w1, W / 2, y0, y1)): brick((b - a, d - c, TH - .008), ((a + b) / 2, (c + d) / 2, 0), s_) if b - a > .8 else flat(b - a, d - c, TH - .008, (a + b) / 2, (c + d) / 2, s_)
    for y in (.14, 1.84): flat(.79, .05, TH + .012, 0, y, M('steel', '#dddddd', 'paint'), True)
    for s in (-1, 1): brick((.60, .035, .045), (.03, 1.02, s * (TH / 2 + .018)), M('bare', '#a39e90'))
    for x in (.0, .14): flat(.012, .28, .012, x, 1.48, M('bare', '#77746a'))
@part
def fencepost(): brick((.12, 2.42, .14), (0, .91, 0), M('wood', '#8a6340')); brick((.17, .05, .19), (0, 2.145, 0), M('wood', '#9a7450'))
@part
def fencerail(): """along the top, from post to post"""; brick((1.78, .075, .09), (0, .0375, 0), M('wood', '#8a6340'))
@part
def lintel():
    """over the gate"""
    bar((1.78, .30, .05), (0, .17, .025), M('wood', '#a8824f'), r=.008); brick((1.92, .05, .16), (0, .345, .01), M('wood', '#8a6340')); brick((1.78, .075, .09), (0, -.02, 0), M('wood', '#8a6340'))
run('sideodd')
