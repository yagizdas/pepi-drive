"""What lies about in the scrap land: pressed cubes, stacks of crushed cars, heaps of parts, drums, tyres, sheets, wire and the crane (src/art/wild/scrap.js puts them up)

Every part stands where it stands on the whole thing, its ground at y 0; what is below that holds it on slopes. <name>_lo is the same from 140 m on.
The name of a surface is what the game makes of it: paint (flakes, rust), iron, concrete, plain, glaze.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
from mathutils import Euler
rnd = lambda *k: random.Random(str(k)).random()
DONE = {}; DUSK = '#1c1714'
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(clamp(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k), 0, 255)) for i in (1, 3, 5))
def noise(x, y, s=0):
    i, j = math.floor(x), math.floor(y); f, k = x - i, y - j; f = f * f * (3 - 2 * f); k = k * k * (3 - 2 * k); return lerp(lerp(rnd(s, i, j), rnd(s, i + 1, j), f), lerp(rnd(s, i, j + 1), rnd(s, i + 1, j + 1), f), k)
def bump(x, m, w): return max(0., 1 - abs(x - m) / w)
def W(kind, c, seed=None, dark=.30):
    """a surface of the game. seed: its colour changes a little from place to place and is browner low down"""
    if seed is None: return M('plain', c, kind)
    if (kind, c, seed, dark) in DONE: return M('plain', DONE[kind, c, seed, dark], kind)
    def f(p, n): k = noise(p[0] * 1.7 + p[1] * 1.1, p[2] * 1.7 - p[1] * .8, seed); return mix(mix(c, '#3a2a20', dark * (1 - k)), '#d8c8aa', .16 * k * max(0, n[1]))
    DONE[kind, c, seed, dark] = f; return M('plain', f, kind)

# everything drawn inside `with put(...)` is turned and moved together
STACK = []; _was = K._raw
class put:
    """put(at, rot in degrees, size) or put(matrix 3x3, at)"""
    def __init__(s, at_=(0, 0, 0), rot=(0, 0, 0), k=1., R=None): s.R = np.array(Euler([math.radians(a) for a in rot], 'XYZ').to_matrix()) * k if R is None else np.array(R); s.t = v3(at_)
    def __enter__(s): STACK.append(s); return s
    def __exit__(s, *a): STACK.pop()
def _raw(P, N, I, mat, UV=None):
    P = np.asarray(P, float); N = np.asarray(N, float)
    for s in STACK[::-1]: P = P @ s.R.T + s.t; N = N @ s.R.T
    N = N / np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]; _was(P, N, I, mat)
K._raw = _raw


# ------------------------------------------------------------------ shapes that count their triangles
def mesh(V, faces, mat, sharp=40):
    """points and faces as they are turned (that of car.py turns open sheets the way it likes). Edges below `sharp` degrees are round"""
    V = [v3(p) for p in V]; T = []
    for f in faces:
        if len(f) == 4 and np.linalg.norm(V[f[1]] - V[f[3]]) < np.linalg.norm(V[f[0]] - V[f[2]]) * .999: f = f[1:] + f[:1]
        T += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
    key = lambda i: tuple(np.round(V[i] * 5000).astype(int)); at_ = {}; N = []; L = []
    for a, b, c in T:
        n = np.cross(V[b] - V[a], V[c] - V[a]); l = np.linalg.norm(n)
        if l < 1e-9: continue
        for i in (a, b, c): at_.setdefault(key(i), []).append(len(N))
        N.append(n); L.append((a, b, c))
    U = [unit(n) for n in N]; lim = cos(math.radians(sharp)); P = [V[i] for t in L for i in t]; Q = [unit(sum(N[k] for k in at_[key(i)] if U[k].dot(U[j]) > lim)) for j, t in enumerate(L) for i in t]
    if P: K._raw(P, Q, list(range(len(P))), mat)
def quads(Q, mat, two=False):
    """[(corners, normal), ...] as they are. two: seen from behind as well"""
    P, N, I = [], [], []
    for p, n in Q:
        p = [v3(q) for q in p]
        for s in (1, -1) if two else (1,):
            m = unit(v3(n)) * s; o = len(P); P += p; N += [m] * len(p); f = np.cross(p[1] - p[0], p[2] - p[0]).dot(m) > 0
            for i in range(1, len(p) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def grid(f, us, vs, mat, out, sharp=28, two=False, back=None):
    """a sheet f(u, v), seen from `out`. two: from both sides"""
    us = span(0, 1, us) if isinstance(us, int) else us; vs = span(0, 1, vs) if isinstance(vs, int) else vs; nu, nv = len(us), len(vs); A = [tuple(f(u, v)) for v in vs for u in us]; q = [[j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i] for j in range(nv - 1) for i in range(nu - 1)]
    s = sum(float(np.cross(v3(A[a[1]]) - v3(A[a[0]]), v3(A[a[3]]) - v3(A[a[0]])).dot(v3(out))) for a in q); q = q if s > 0 else [a[::-1] for a in q]; mesh(A, q, mat, sharp)
    if two: mesh(A, [a[::-1] for a in q], back or mat, sharp)
def pipe(P, rad, mat, k=6, caps=True, rads=None, hole=None):
    """a tube through the points, k sides. hole: its ends are dark"""
    P = [v3(p) for p in P]; n = len(P); t = [unit((P[min(i + 1, n - 1)] - P[i]) + (P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (0, 1, 0) if abs(t[0][1]) < .9 else (1, 0, 0))); V, N, I = [], [], []
    for i in range(n):
        u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u); r = rads[i] if rads else rad
        for j in range(k): a = j / k * TAU; q = u * cos(a) + w * sin(a); V.append(P[i] + q * r); N.append(q)
        if i: o = (i - 1) * k; I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + j, o + k + (j + 1) % k, o + k + j)]
    K._raw(V, N, I, mat)
    for e, s in ((0, -1), (n - 1, 1)) if caps else (): c = [V[e * k + j] for j in range(k)]; quads([(c, t[e] * s)], hole or mat)
def ringy(prof, n, mats, sharp=40, a0=0., f=None, arc=None):
    """a wheel, drum, lid: [(radius, height), ...] round y, n sides. mats: one for every step of prof; f(a, r, h) -> r: dents"""
    for i in range(len(prof) - 1):
        if mats[i] is None: continue
        j0 = i
        if i and mats[i] is mats[i - 1]: continue
        while i < len(prof) - 1 and mats[i] is mats[j0]: i += 1
        V = []; fs = []; L = prof[j0:i + 1]
        for r, h in L:
            for j in range(n): a = a0 + j / n * TAU; q = f(a, r, h) if f else r; V.append((cos(a) * q, h, sin(a) * q))
        for k in range(len(L) - 1):
            for j in range(n): q = [k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j]; fs.append(q[::-1] if 1 else q)
        fs = [q if L[int(q[0] // n)][0] > 1e-6 and L[int(q[2] // n)][0] > 1e-6 else q for q in fs]; mesh(V, fs, mats[j0], sharp)
def disc(r, h, n, mat, up=1, a0=0., f=None, mid=0.):
    c = [(cos(a0 + j / n * TAU) * (f(a0 + j / n * TAU, r, h) if f else r), h, sin(a0 + j / n * TAU) * (f(a0 + j / n * TAU, r, h) if f else r)) for j in range(n)]
    if mid: V = c + [(0, h + mid, 0)]; mesh(V, [[j, (j + 1) % n, n][::-1 if up > 0 else 1] for j in range(n)], mat, 60)
    else: quads([(c, (0, up, 0))], mat)
def brick_(x0, x1, y0, y1, z0, z1, mat, no=''):
    """a box without the sides in `no`: x X y Y z Z (small: the lower one)"""
    Q = {'x': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)), 'X': ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0)), 'y': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), 'Y': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), 'z': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'Z': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1))}; quads([q for k, q in Q.items() if k not in no], mat)
def flat(a, b, w, mat, out, two=True):
    """a flat bar from a to b, seen along `out`"""
    a, b = v3(a), v3(b); s = unit(np.cross(b - a, v3(out))) * w / 2; quads([([a + s, b + s, b - s, a - s], np.cross(b - a, s) * (1 if np.cross(b - a, s).dot(v3(out)) > 0 else -1))], mat, two)
def tyre_(R, w, n=12, lo=True, pile=False):
    """lies flat, from y 0 to w"""
    rb = R * .58; side = W('plain', '#433d38', 7, .2); tread = W('plain', '#2e2a27'); ins = W('plain', '#1b1917'); P = [(rb + .04, .30 * w), (rb, .10 * w), (R * .90, .0), (R, .20 * w), (R, .80 * w), (R * .90, w), (rb, (.985 if pile else .90) * w), (rb + .04, .70 * w)]; m = [ins, side, side, tread, side, side, ins]
    if not lo: P, m = P[1 if pile != 1 else 2:], m[1 if pile != 1 else 2:]      # the lowest lies on the ground; of the others one sees the underside from down the slope
    if pile: P, m = P[:-1], m[:-1]      # something lies on it: no inside
    def lug(a, r, h): return r - (.012 if r > R * .99 and round(a / TAU * n) % 2 else 0)
    ringy(P, n, m, 34, f=lug)
def rimm(r, w, n, mat, y=.0, hole=True):
    """a pressed steel wheel, seen from above: flange, well, dish with a hub"""
    ringy([(r, y + .9 * w), (r * .86, y + .70 * w), (r * .80, y + .45 * w), (r * .42, y + .66 * w), (r * .34, y + .78 * w)], n, [mat] * 4, 30); disc(r * .34, y + .78 * w, n, W('iron', '#57483c'))
def drum_(c, seed, n=12, open_=0., lie=False, sink=.02, band=None, dents=(), holes=(), foot=-.30):
    """an oil drum, 0.86 high, its middle at 0. foot: how far it goes into the ground"""
    R = .285; w = W('paint', c, seed, .25); b = W('paint', band, seed, .25) if band else w
    def d(a, r, h): return r - sum(k * math.exp(-(math.atan2(sin(a - q), cos(a - q)) / u) ** 2 - ((h - y) / .17) ** 2) for q, y, k, u in dents) + .006 * sin(2 * a)
    top = .86; P = [(R, 0 if lie else foot), (R, .262), (R + .020, .285), (R, .308), (R, .552), (R + .020, .575), (R, .598), (R + .010, .846), (R - .010, top)]; ringy(P, n, [w, w, w, b, b, b, w, w], 24, f=d)
    if open_: ringy([(R - .010, top), (R - .02, open_)], n, [W('plain', '#2a1a14')], f=d); disc(R - .02, open_, n, W('concrete', '#8a5a3c', 3), 1, 0, d, .07)
    else:
        ringy([(R - .010, top), (R - .016, .835)], n, [w], f=d); disc(R - .016, .835, n, w, 1, 0, d, -sink)
        for x, z, r in ((.17, .05, .034), (-.15, -.09, .022)):
            with put((x, .842, z)): disc(r, 0, 6, W('iron', '#9d9078'))
    if lie: disc(R, 0, n, w, -1, 0, d)
    for a, y, r in holes:
        q = d(a, R, y) + .005; quads([([(cos(a + u * r / R) * q, y + v * r, sin(a + u * r / R) * q) for u, v in ((-1, -.3), (-.35, -1), (.7, -.8), (1, .25), (.2, 1), (-.8, .7))], (cos(a), 0, sin(a)))], W('plain', '#150e0b'))


# ------------------------------------------------------------------ cars that went under the press: the roof is down on the doors, the bonnet has buckled, glass and wheels are gone
def hub(mat, n=7): ringy([(.14, 0), (.13, .09)], n, [mat], 40); disc(.13, .09, n, W('iron', '#6a5546'))
def worn_wheel(r=.30, w=.17, n=9):
    """a wheel that stayed on: few triangles, seen from its outer side only"""
    ringy([(r, .02), (r, w * .8), (r * .88, w), (r * .60, w * .9)], n, [W('plain', '#2e2a27'), W('plain', '#433d38', 7, .2), W('plain', '#433d38', 7, .2)], 34); c = W('iron', '#8f8678'); ringy([(r * .60, w * .9), (r * .5, w * .45), (r * .20, w * .75)], n, [c, c], 30); disc(r * .20, w * .75, n, W('iron', '#57483c'))
def crushed(seed, kind, c, wheels=()):
    R = lambda *k: rnd(seed, *k); body = W('paint', c, seed, .35); under = W('iron', '#4a3326'); dark = W('plain', DUSK); chrome = W('iron', '#a59d8d'); AX = 1.30; wd = .84
    Z = [-2.14, -2.0, -AX - .39, -AX - .25, -AX + .25, -AX + .39, -.30, .25, AX - .39, AX - .25, AX + .25, AX + .39, 2.0, 2.14]
    def deck(z): return float(np.interp(z, [-2.14, -2.0, -1.2, -.7, .55, .95, 1.7, 2.0, 2.14], [.55, .61, .64, .66, .67, .63, .58, .54, .49])) + .06 * (noise(z * 2.3, 1, seed) - .5)
    V = []
    for z in Z:
        y = deck(z); d = min(abs(z - AX), abs(z + AX)); arch = .47 if d < .3 else .15 if d < .45 else .13; w = wd - .08 * smooth(1.6, 2.14, abs(z)); h = [(0, y + .02), (.80 * w, y - .004), (w, y - .085), (w + .035, max(.34, arch + .02)), (w - .03, arch)]
        for i in range(-4, 5):
            x, y_ = h[abs(i)]; s = -1 if i < 0 else 1; q = noise(z * 2.7 + i * .7, i * 1.3, seed) - .5; side = abs(i) > 1; V.append((s * x + .15 * q * side * (1 if y_ > .2 else .3), y_ + .10 * q * (abs(i) < 3), z + .07 * (noise(i * .8, z * 1.7, seed + 50) - .5)))
    n = 9; mesh(V, [[k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1] for k in range(len(Z) - 1) for i in range(n - 1)], body, 27)
    for k, s in ((0, -1), (len(Z) - 1, 1)): q = [V[k * n + i] for i in range(n)]; m = (0, .30, s * 2.15); quads([([m, q[i], q[i + 1]], (0, 0, s)) for i in range(n - 1)] + [([m, q[0], q[-1]], (0, 0, s))], body)
    quads([([(-.80, .14, -2.1), (.80, .14, -2.1), (.80, .14, 2.1), (-.80, .14, 2.1)], (0, -1, 0))], under); brick_(-.72, .72, .15, .50, -1.9, 1.9, dark, 'yYzZ')
    # the cabin: dark slits between the doors and the roof, and the roof itself, folded in
    zb, zf = {'saloon': (-1.02, .62), 'estate': (-1.92, .66), 'coupe': (-.86, .46)}[kind]; L = zf - zb; brick_(-.66, .66, .60, .80, zb + .08, zf - .05, dark, 'yY'); fold = .3 + .35 * R('f'); up = .03 * (1 if R('r') > .5 else -1)
    def roof(u, v): x = u * 2 - 1; r = .10 * bump(v, fold + .12 * x, .24) - .10 * (1 - x * x) * bump(v, .64, .6) + up * x; return (x * .72 + .05 * (noise(v * 4, 0, seed) - .5), max(.825, .885 + r + .04 * (noise(x * 2 + 3, v * 5, seed) - .5) - .035 * abs(x) ** 3), zb + .03 + v * (L - .06) + .07 * (noise(x * 2, 9, seed) - .5))
    nu, nv = 4, 5 if kind == 'estate' else 4; grid(roof, nu, nv, body, (0, 1, 0), 24)
    E = [(i / nu, 0) for i in range(nu)] + [(1, j / nv) for j in range(nv)] + [(1 - i / nu, 1) for i in range(nu)] + [(0, 1 - j / nv) for j in range(nv)]; down = lambda e: v3(roof(*e)) - v3((0, .035, 0)); quads([([roof(*E[i]), roof(*E[(i + 1) % len(E)]), down(E[(i + 1) % len(E)]), down(E[i])], ((E[i][0] + E[(i + 1) % len(E)][0] - 1), 0, (E[i][1] + E[(i + 1) % len(E)][1] - 1)) if 0 else {0: (0, 0, -1), 1: (1, 0, 0), 2: (0, 0, 1), 3: (-1, 0, 0)}[0 if i < nu else 1 if i < nu + nv else 2 if i < 2 * nu + nv else 3]) for i in range(len(E))], body)      # its edge, turned down
    for s in (-1, 1):
        for z, g_, w_ in ((zf + .08, -.10, .09), (lerp(zb, zf, .47), .03, .11), (zb - .06, .12, .16)) + (((lerp(zb, zf, .22), .04, .08),) if kind == 'estate' else ()):
            e = lambda dz: v3(roof(.5 + s * .485, clamp((z + g_ + dz - zb) / L))) - v3((0, .02, 0)); a0, a1 = v3((s * .775, .60, z - w_ / 2)), v3((s * .775, .60, z + w_ / 2)); b0, b1 = e(-w_ / 2), e(w_ / 2); k = v3((s * .05, .012, 0)); m0, m1 = (a0 + b0) / 2 + k, (a1 + b1) / 2 + k; quads([([a0, a1, m1, m0], (s, -.25, 0)), ([m0, m1, b1, b0], (s, .6, 0))], body)
        for z0, z1, o in (((-.42, .58, .032),) if kind == 'coupe' else ((-.02, .74, .036), (-.84, -.07, .016 + .05 * R('d', s)))):      # doors: they stand off a little, dark in the gap, each with its handle
            f = lambda u, v, q=0: (s * (wd + .050 + o + .05 * (noise(u * 2 + z0, v * 2, seed + s) - .5) - .10 * v * (v > .5) - q), lerp(.18, .625, v), lerp(z0, z1, u) + .02 * (v - .5)); grid(f, 1, [0, .55, 1], body, (s, 0, 0), 20); E2 = [(0, 0), (1, 0), (1, .55), (1, 1), (0, 1), (0, .55)]; quads([([f(*E2[i]), f(*E2[(i + 1) % 6]), f(*E2[(i + 1) % 6], .07), f(*E2[i], .07)], ((0, -1, 0), (0, 0, 1), (0, 0, 1), (0, 1, 0), (0, 0, -1), (0, 0, -1))[i]) for i in range(6)], dark); h = f(.18, .78); quads([([(h[0] + s * .022, h[1] + a, h[2] + b) for a, b in ((-.014, -.07), (-.014, .07), (.014, .07), (.014, -.07))], (s, .2, 0))], chrome)
    # the bonnet has come up in the middle, the boot lid stands open a hand's breadth
    h0, h1 = zf + .20, 1.99; grid(lambda u, v: ((u * 2 - 1) * .70 * (1 - .05 * v), .675 + .13 * bump(v, .46 + .2 * (u - .5) * (R('h') - .3), .36) - .085 * v + .05 * (noise(u * 3.1, v * 4, seed + 7) - .5), lerp(h0, h1, v) - .05 * bump(v, .46, .4)), 3, [0, .26, .50, 1], body, (0, 1, 0), 26, True, under)
    if kind != 'estate': grid(lambda u, v: ((u * 2 - 1) * .68, .67 + .12 * (1 - v) * (1 - .3 * u) * (.5 + R('b')) + .03 * (noise(u * 3, v * 3, seed + 9) - .5), lerp(-2.06, zb - .14, v)), 2, 1, body, (0, 1, 0), 26, True, under)
    # face and back: grille, lamps, bumpers that have bent
    quads([([(-.46, .25, 2.19), (.46, .25, 2.19), (.44, .46, 2.18), (-.44, .46, 2.18)], (0, 0, 1))], dark); quads([([(-.47, y, 2.20), (.47, y + .01, 2.20), (.47, y + .035, 2.20), (-.47, y + .025, 2.20)], (0, 0, 1)) for y in (.29, .36, .43)], chrome); blind = 1 if R('l') > .5 else -1
    for s in (-1, 1):
        o = [(s * .615 + cos(i / 7 * TAU) * .105, .385 + sin(i / 7 * TAU) * .095, 2.14) for i in range(7)]; p = [(s * .615 + (q[0] - s * .615) * .80, .385 + (q[1] - .385) * .80, 2.20) for q in o]; quads([([o[i], o[(i + 1) % 7], p[(i + 1) % 7], p[i]], (o[i][0] + o[(i + 1) % 7][0] - s * 1.23, o[i][1] + o[(i + 1) % 7][1] - .77, .12)) for i in range(7)], chrome); quads([(p, (0, 0, 1))], W('plain', '#17120f') if s == blind else W('glaze', '#b9b3a2')); quads([([(s * .56, .33, -2.185), (s * .74, .33, -2.165), (s * .74, .48, -2.165), (s * .56, .48, -2.185)], (0, 0, -1))], W('glaze', '#6d2f26'))
    for z, d in ((2.25, 1), (-2.25, -1)): q = .09 * (R('b', d) - .3); pipe([(-.88, .22 + q, z - d * .20), (-.30, .20, z + d * .02), (.45, .23 - q * .5, z), (.86, .20 - q, z - d * .16)], .060, chrome, 4)
    for x, z in ((-1, AX), (1, AX), (-1, -AX), (1, -AX)):              # where the wheels were: brake drums. One or two have stayed
        with put((x * .70, .27, z), (0, 0, -90 * x)): worn_wheel() if (x, z > 0) in wheels else hub(W('iron', '#5b4434'))
def heapfoot(r, top, mat, n=9):
    """earth under it: on flat ground nobody sees it, on a slope it holds up the lower side"""
    q = lambda a, p: math.copysign(abs(a) ** p, a); V = [(0, top, 0)]
    for k, y in ((1, top), (1.22, -1.9)): V += [(q(cos((j + .5) / n * TAU), .5) * r[0] * k * (1 + (k - 1) * rnd(j)), y, q(sin((j + .5) / n * TAU), .5) * r[1] * k * (1 + (k - 1) * rnd(j, 1))) for j in range(n)]
    mesh(V, [[0, 1 + (j + 1) % n, 1 + j] for j in range(n)] + [[1 + j, 1 + (j + 1) % n, 1 + n + (j + 1) % n, 1 + n + j] for j in range(n)], mat, 50)
CARS3 = (((.02, -.05, .06), (1, 3, 1), (1, 'saloon', '#99896b', ((-1, True),))), ((-.06, .745, .10), (1.5, 174, -1), (2, 'estate', '#65777a', ((1, False),))), ((.07, 1.535, -.02), (-1.5, 9, 1.5), (5, 'coupe', '#83503f', ((1, True), (-1, False)))))
@part
def carstack():
    for a, r, o in CARS3:
        with put(a, r): crushed(*o)
    heapfoot((.88, 2.12), .03, W('concrete', '#7c4c33'), 8)
@part
def carstack_lo():
    for (x, y, z), (a, b, c), (seed, kind, col, _) in CARS3:
        with put((x, y, z), (a, b, c)):
            m = W('paint', mix(col, '#3a2a20', .12)); d = W('plain', '#241d19'); S = [(-.84, .14), (-.88, .38), (-.76, .64), (.76, .64), (.88, .38), (.84, .14)]; zs = (-2.16, 2.16); V = [(px, py - (.06 if k and py > .5 else 0), z) for k, z in enumerate(zs) for px, py in S]; mesh(V, [[i, 6 + i, 7 + i, 1 + i] for i in range(5)], m, 20); quads([(V[:6], (0, 0, -1)), (V[6:], (0, 0, 1))], m); zb, zf = {'saloon': (-1.02, .62), 'estate': (-1.92, .66), 'coupe': (-.80, .42)}[kind]; brick_(-.70, .70, .62, .80, zb, zf, d, 'yY'); quads([([(-.72, .84, zb), (.72, .84, zb), (.72, .88, zf), (-.72, .88, zf)], (0, 1, 0))], m, True)
    heapfoot((.88, 2.12), .03, W('concrete', '#7c4c33'), 4)


# ------------------------------------------------------------------ a cube from the press: sheet metal in folds, and in it what it once was
PAL = ('#9a5a3e', '#8a5038', '#a8764e', '#979a94', '#6f8a90', '#c2b698', '#9c4c3e', '#a68f60', '#7c5d48', '#64888e')
@part
def bale():
    X, Zh, H, B = .645, .615, 1.20, -.50; r = random.Random(23); nu, nv = 5, 8; N4 = nu * 4; V = {}
    rows = [B, .10, .22, .40, .52, .71, .84, 1.03, H]
    def side(i, j):
        """round the block: column i (0 .. 4 nu), row j. Every second row stands out, so the sheets lie in folds"""
        i %= N4; s, u = divmod(i, nu); c = u / nu * 2 - 1; h = lambda q: rnd('b', i, j, q); corner = u == 0; out = (.035 if j % 2 else -.055) * (.5 + .9 * h(1)) * (0 < j < nv); out = -.045 * h(1) if corner else out; c = c + (0 if corner else (h(2) - .5) * .16); y = rows[j] + .11 * sin(i * .55 + j * .4) * (0 < j < nv) + (h(3) - .5) * .05 * (j > 0); y = min(y, H + .02) if j < nv else H - .05 * h(4) - .04 * corner
        g = -out if corner else 0; return {0: (c * X + g, y, Zh + out), 1: (X + out, y, -c * Zh - g), 2: (-c * X - g, y, -Zh - out), 3: (-X - out, y, c * Zh + g)}[s]
    L = {}; col = PAL[0]; left = 0
    def give(q, c): L.setdefault(c, []).append(q)
    for j in range(nv):
        col = PAL[r.randrange(10)]; left = r.randrange(2, 6)
        for i in range(N4):
            if left <= 0: col = r.choice([p for p in PAL if p != col]); left = r.randrange(2, 7)
            left -= 1; a, b, c, d = side(i, j), side(i + 1, j), side(i + 1, j + 1), side(i, j + 1); k = mix(col, '#241812', .22 * (j % 2 == 0) + .12 * r.random()); give([a, b, c] if (i + j) % 2 else [a, b, d], k); give([a, c, d] if (i + j) % 2 else [b, c, d], k)
    # the top: two sheets folded over each other
    def topp(i, j):
        if j == 0: return side(i, nv)
        if j == nu: return side(nu * 3 - i, nv)
        if i == 0: return side(N4 - j, nv)
        if i == nu: return side(nu + j, nv)
        a, b = v3(side(i, nv)), v3(side(nu * 3 - i, nv)); p = lerp(a, b, j / nu); return (p[0] + .10 * (rnd(i, j, 5) - .5), H + .10 * (rnd(i, j, 6) - .45) + .05 * (j % 2) - .03, p[2] + .10 * (rnd(i, j, 7) - .5))
    for j in range(nu):
        for i in range(nu): k = mix(PAL[(3, 5, 9, 1)[(i + j // 2 + (j > 2) * 2) // 2 % 4]], '#241812', .22 * rnd(i, j, 8)); give([topp(i, j), topp(i + 1, j), topp(i + 1, j + 1), topp(i, j + 1)], k)
    for k, q in L.items():
        V = [p for t in q for p in t]; fs = []; o = 0
        for t in q: fs.append(list(range(o, o + len(t)))); o += len(t)
        P = [v3(p) for p in V]
        quads([([P[i] for i in f], (lambda n, m: n if n.dot(m) > 0 else -n)(unit(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])), (lambda m: v3((0, 1, 0)) if all(P[i][1] > H - .12 for i in f) and abs(m[0]) < X - .1 and abs(m[2]) < Zh - .1 else v3((m[0], 0, m[2])))(sum(P[i] for i in f) / len(f)))) for f in fs], W('paint', k))
    chrome = W('iron', '#aaa294'); dark = W('plain', DUSK)
    # one side: a wheel, pressed flat. Next to it a strip of the bumper, bent round the corner
    with put((-.20, .46, Zh - .055), (90, 0, 8), 1.): tyre_(.27, .13, 11, lo=False); rimm(.160, .13, 11, W('iron', '#9a9182'))
    S = [(.10, .80, Zh + .035), (.42, .84, Zh + .055), (X + .03, .80, Zh + .03), (X + .055, .76, .30), (X + .045, .72, -.12)]; w = .075
    for a, b in zip(S, S[1:]):
        o = unit(v3(((a[0] + b[0]) / 2 - .2, 0, (a[2] + b[2]) / 2 - .1))) if a[0] < X - .1 and b[0] > X - .1 else v3((0, 0, 1)) if b[0] < X else v3((1, 0, 0)); u = v3((0, w / 2, 0)); a, b = v3(a), v3(b); quads([([a - u, b - u, b + o * .022, a + o * .022], o - v3((0, .8, 0))), ([a + o * .022, b + o * .022, b + u, a + u], o + v3((0, .8, 0)))], chrome)
    # the face of a car: grille with one lamp
    with put((-X - .035, .66, .02), (0, -90, 5)):
        quads([([(-.34, -.11, 0), (.22, -.10, .0), (.22, .11, 0), (-.34, .10, .0)], (0, 0, 1))], dark); quads([([(-.35, y, .014), (.23, y + .01, .014), (.23, y + .03, .014), (-.35, y + .02, .014)], (0, 0, 1)) for y in (-.11, -.045, .025, .085)], chrome)
        o = [(.36 + cos(i / 8 * TAU) * .115, sin(i / 8 * TAU) * .11, -.03) for i in range(8)]; p = [(.36 + cos(i / 8 * TAU) * .085, sin(i / 8 * TAU) * .08, .03) for i in range(8)]; quads([([o[i], o[(i + 1) % 8], p[(i + 1) % 8], p[i]], (cos((i + .5) / 8 * TAU), sin((i + .5) / 8 * TAU), .7)) for i in range(8)], chrome); quads([(p, (0, 0, 1))], W('glaze', '#a9a594'))
    # behind: the end of an exhaust, a door with its handle, folded in
    with put((0, 0, 0), (0, 180, 0)):
        pipe([(-.30, .34, Zh - .06), (-.27, .32, Zh + .07), (-.16, .30, Zh + .13)], .032, W('iron', '#6a4a36'), 6, True, None, dark); c = W('paint', '#56757a', 4); f = lambda u, v: (lerp(-.10, .52, u) + .05 * v, lerp(.44, .96, v) + .05 * u, Zh + .05 + .035 * sin(u * 5 + v * 4) + .02 * (v < .1)); grid(f, 3, 2, c, (0, 0, 1), 16, True); h = f(.3, .72); quads([([(h[0] - .07, h[1] - .015, h[2] + .03), (h[0] + .07, h[1] - .008, h[2] + .03), (h[0] + .07, h[1] + .018, h[2] + .03), (h[0] - .07, h[1] + .012, h[2] + .03)], (0, .2, 1))], chrome)
    for s, x, y, l, w_, c in ((0, .34, .30, .13, .17, 4), (1, -.10, .44, .12, .22, 5), (1, .30, .98, .13, .15, 0), (3, -.42, .95, .10, .14, 9), (2, .36, 1.02, .12, .18, 2)):      # edges the press did not catch
        with put((0, 0, 0), (0, 90 * s, 0)): d = (Zh, X, Zh, X)[s]; quads([([(x - w_, y, d - .05), (x + w_, y + .04, d - .05), (x + w_ * .6, y - .05, d + l), (x - w_ * .7, y + .07, d + l * .8)], (0, 1, .25))], W('paint', PAL[c]), True)
@part
def bale_lo():
    X, Zh, Y = .67, .64, (-.50, .28, .76, 1.19); c = (('#64402e', '#71726c', '#7b5238', '#55696c'), ('#8a7656', '#6b4030', '#5c6f71', '#6f4434'), ('#5f4434', '#85643f', '#743e33', '#8c8068'))
    for j in range(3): quads([(q, n) for s in range(4) for q, n in [(lambda e: ([e(-1, Y[j]), e(1, Y[j]), e(1, Y[j + 1]), e(-1, Y[j + 1])], e(0, 0)))(lambda u, y: ((u * X, y, Zh), (X, y, -u * Zh), (-u * X, y, -Zh), (-X, y, u * Zh))[s])] if s % 2 == 0], W('paint', c[j][0])); quads([(q, n) for s in range(4) for q, n in [(lambda e: ([e(-1, Y[j]), e(1, Y[j]), e(1, Y[j + 1]), e(-1, Y[j + 1])], e(0, 0)))(lambda u, y: ((u * X, y, Zh), (X, y, -u * Zh), (-u * X, y, -Zh), (-X, y, u * Zh))[s])] if s % 2], W('paint', c[j][1]))
    quads([([(-X, Y[3], -Zh), (X, Y[3], -Zh), (X, Y[3], .05), (-X, Y[3], -.05)], (0, 1, 0))], W('paint', '#7e7a6c')); quads([([(-X, Y[3], -.05), (X, Y[3], .05), (X, Y[3], Zh), (-X, Y[3], Zh)], (0, 1, 0))], W('paint', '#6f4434')); quads([([(-.42, .30, .648), (.02, .30, .648), (.02, .68, .648), (-.42, .68, .648)], (0, 0, 1))], W('plain', '#35302b'))


# ------------------------------------------------------------------ drums: each is a part of its own, they fly apart one by one
DRUMS = (((0, 0, 0), (1, 10, 0), dict(c='#7d4a3a', seed=1, dents=((.9, .44, .07, .5), (3.9, .7, .05, .4)))), ((.62, 0, .12), (0, 69, -1.5), dict(c='#586a6a', seed=2, open_=.5, dents=((-.4, .6, .06, .6), (2.2, .2, .05, .4)), holes=((.5, .16, .06), (1.0, .42, .035), (3.6, .2, .05)))), ((.25, 0, -.62), (-1, 149, 1), dict(c='#8a7a55', seed=3, band='#7f7967', sink=0, dents=((1.9, .42, .05, .4), (4.9, .44, .10, .6)))), ((-.72, .265, -.42), (90, 12, 0), dict(c='#7d6a52', seed=4, lie=True, sink=.035, dents=((0, .43, .08, .7), (2, .7, .05, .5)), holes=((3.9, .44, .055),))))
for i_, (a_, r_, o_) in enumerate(DRUMS):
    def one(i=i_, a=a_, r=r_, o=o_):
        with piece(f'drum{i}'), put(a, r): drum_(**o)
    part(one); one.__name__ = f'_d{i_}'
@part
def drums_lo():
    for (x, y, z), r, o in DRUMS:
        with put((x, y, z), r): c = W('paint', mix(o['c'], '#3a2a20', .15)); ringy([(.295, 0 if o.get('lie') else -.3), (.295, .85)], 6, [c], 70); disc(.295, .85, 6, W('plain', '#2a1a14') if o.get('open_') else c)


# ------------------------------------------------------------------ tyres
TYRES = []; y_ = -.03
for i_, (R_, w_) in enumerate(((.375, .20), (.36, .185), (.375, .20), (.335, .17), (.36, .19))): TYRES.append(((.10 * (rnd('t', i_) - .5), y_, .10 * (rnd('t', i_, 1) - .5)), (2.0 * (rnd('t', i_, 2) - .5), 360 * rnd('t', i_, 3), 2.0 * (rnd('t', i_, 4) - .5)), dict(R=R_, w=w_))); y_ += w_ - .003
TYRES.append(((.60, .300, .09), (0, 8, -68), dict(R=.345, w=.17)))
for i_, (a_, r_, o_) in enumerate(TYRES):
    def one(i=i_, a=a_, r=r_, o=o_):
        with piece(f'tyre{i}'), put(a, r):
            tyre_(**o, lo=i == 5, n=12, pile=0 if i > 3 else 1 if i == 0 else 2)
            if i == 4: disc(.24, .13, 12, W('concrete', '#8a5c3f', 2), 1, 0, None, .04)
        with piece(f'tyrebit{i}'), put(a, r): tyre_(**o, n=12)        # once it flies one sees all of it
    part(one); one.__name__ = f'_t{i_}'
@part
def tyres_foot():
    m = W('concrete', '#6b4630', 5); V = [(0, .0, 0)] + [(cos(j / 7 * TAU) * (.62 + .12 * rnd(j, 't')), -.42, sin(j / 7 * TAU) * (.58 + .12 * rnd(j, 'u'))) for j in range(7)]; mesh(V, [[0, 1 + (j + 1) % 7, 1 + j] for j in range(7)], m, 60)
@part
def tyres_lo():
    d = W('plain', '#37322e'); e = W('plain', '#4b453f'); ringy([(.37, -.3), (.37, .44)], 7, [d], 70); ringy([(.355, .44), (.355, .90)], 7, [e], 70); disc(.355, .90, 7, W('concrete', '#7a5842'))
    with put(TYRES[5][0], TYRES[5][1]): ringy([(.34, 0), (.34, .17)], 7, [d], 70); disc(.34, .17, 7, e); disc(.34, 0, 7, e, -1)


# ------------------------------------------------------------------ wire as it came off the drum
@part
def coil():
    col = ('#8c4626', '#a4552c', '#6b5a4c'); n = 12
    def loop(t, R, y, dx, dz, w=0., m=n): return [(cos(i / m * TAU + t) * (R + .02 * sin(i / m * TAU * 2 + t)) + dx, y + .012 + w * max(0, sin(i / m * TAU + t * 3)), sin(i / m * TAU + t) * (R * .94) + dz) for i in range(m)]
    def turn_(L, c, rad=.013, shut=True):
        P = [v3(p) for p in L]; m = len(P); V = []; N = []; I = []
        for i, p in enumerate(P):
            t = unit(P[(i + 1) % m] - P[i - 1]) if shut else unit(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]); s = unit(np.cross((0, 1, 0), t)); u = np.cross(t, s)
            for j in range(3): a = j / 3 * TAU + .5; q = s * cos(a) + u * sin(a); V.append(p + q * rad); N.append(q)
            if i < m - (0 if shut else 1): k = (i + 1) % m; I += [x for j in range(3) for x in (i * 3 + j, k * 3 + (j + 1) % 3, i * 3 + (j + 1) % 3, i * 3 + j, k * 3 + j, k * 3 + (j + 1) % 3)]
        I = np.array(I).reshape(-1, 3); p = [v3(V[a]) for a in I[0]]; I = I if np.cross(p[1] - p[0], p[2] - p[0]).dot(N[I[0][0]]) > 0 else I[:, ::-1]; K._raw(V, N, I, mat=W('iron', c))
    # many turns lie below as one bundle, those on top are single wires
    def bund(a, r, h): return r + .018 * sin(a * 2 + r * 30) + .012 * sin(a * 5 + h * 90)
    b = W('iron', '#6b341f'); ringy([(.472, -.03), (.465, .045), (.40, .082), (.345, .05), (.335, -.03)], n, [b] * 4, 20, .1, bund)
    turn_(loop(.3, .43, .078, .012, -.01, .05), col[1]); turn_(loop(1.4, .385, .075, -.02, .015, .035), col[0]); turn_(loop(2.9, .49, .012, .01, .02, .05), col[2])
    turn_([(.44, .09, .0), (.47, .11, .18), (.40, .06, .36), (.22, .012, .50), (-.04, .02, .56)], col[1], shut=False); turn_([(-.40, .03, -.18), (-.36, .05, -.36), (-.18, .012, -.50), (.05, .03, -.55)], col[2], shut=False)
    for a in (.5, 2.6, 4.7): c, s = cos(a), sin(a); o = lambda r, y, w: (c * r - s * w, y, s * r + c * w); k = [(.51, .0), (.49, .10), (.33, .10), (.315, .0)]; quads([([o(*k[j], .02), o(*k[j], -.02), o(*k[j + 1], -.02), o(*k[j + 1], .02)], (c * (1, 0, -1)[j], (.2, 1, .2)[j], s * (1, 0, -1)[j])) for j in range(3)], W('iron', '#8b8073'))
@part
def coil_lo(): ringy([(.50, -.03), (.42, .095), (.32, -.03)], 8, [W('iron', '#7f4426')] * 2, 50)


# ------------------------------------------------------------------ sheets off a roof
def waves(w, l, n, h, mat, bend=0., rag=.05, two=False, k=0, rows=2):
    """corrugated iron, its waves run along z"""
    f = lambda u, v: ((u - .5) * w, (h / 2 if round(u * n) % 2 else -h / 2) + bend * (1 - (2 * v - 1) ** 2) - .25 * bend * (2 * u - 1) ** 2, (v - .5) * l + rag * (rnd('w', k, round(u * n), v > .5) - .5) * (v in (0, 1))); grid(f, n, rows, mat, (0, 1, 0), 89, two)
@part
def sheets():
    with put((-.24, .045, .10), (1.5, -41, 1)): waves(1.25, .92, 12, .05, W('iron', '#8d9290', 3), .03)
    with put((.50, .06, -.22), (-1, 143, -2)): waves(.8, .76, 8, .048, W('paint', '#587885', 5), .07, k=1)
    with put((.40, .035, .60), (0, 40, 0)): grid(lambda u, v: (lerp(-.45, .42, u), (.0, .05, .05, .19)[round(u * 3)] * (1 - .2 * v) - .02, lerp(-.28, .28, v) * (1 - .15 * u)), 3, 1, W('paint', '#978a6e', 8), (0, 1, 0), 26, True)
    with put((-.50, .02, -.60), (0, 49, 2)): grid(lambda u, v: (lerp(-.42, .42, u) + .05 * (v - .5) * (u - .5), (0, .07, .0)[round(u * 2)], lerp(-.26, .24, v)), 2, 1, W('iron', '#7d6a5c'), (0, 1, 0), 10)
    pipe([(-.66, .05, .60), (.64, .10, -.16)], .042, W('iron', '#7d6a5c'), 5, True, None, W('plain', '#1b1411'))
@part
def sheets_lo():
    with put((-.24, .05, .10), (1.5, -41, 1)): quads([([(-.62, 0, -.46), (.62, 0, -.46), (.62, 0, .46), (-.62, 0, .46)], (0, 1, 0))], W('iron', '#7e8280'))
    with put((.50, .09, -.22), (-1, 143, -2)): quads([([(-.4, 0, -.38), (.4, 0, -.38), (.4, 0, .38), (-.4, 0, .38)], (0, 1, 0))], W('paint', '#54707b'))
    with put((.40, .08, .60), (0, 40, 9)): quads([([(-.44, 0, -.27), (.42, 0, -.25), (.42, 0, .25), (-.44, 0, .27)], (0, 1, 0))], W('paint', '#978a6e'), True)
    with put((-.50, .04, -.60), (0, 49, 2)): quads([([(-.42, 0, -.26), (.42, 0, -.26), (.42, 0, .24), (-.42, 0, .24)], (0, 1, 0))], W('iron', '#7d6a5c'))


# ------------------------------------------------------------------ a heap: everything that came off and was worth too little to fetch
def hill(x, z):
    q = math.hypot(x / 2.42, z / 2.2); e = max(0., 1 - q * q); h = lambda a, b, r: math.exp(-((x - a) ** 2 + (z - b) ** 2) / r)
    return e ** .7 * (.80 + .5 * (noise(x * .9, z * .9, 6) - .5) + .50 * h(.45, -.35, .45) + .34 * h(-.95, .25, .30) - .26 * h(-.15, .95, .22) - .22 * h(-.3, -.85, .2)) - max(0., q - 1) * 3      # two tops and a hollow on each side
def on(x, z, yaw=0, tip=0, lift=0., roll=0, k=1.):
    """lying on the slope at x, z: yaw turns it, tip lifts its far end"""
    e = .3; N = unit(v3((hill(x - e, z) - hill(x + e, z), 2 * e, hill(x, z - e) - hill(x, z + e)))); a = unit(np.cross((0, 0, 1) if abs(N[2]) < .9 else (1, 0, 0), N)); a = unit(np.cross(N, (0, 0, 1))) if abs(N[2]) < .9 else a; b = np.cross(a, N); B = np.stack([a, N, b], 1); E = np.array((Euler([0, math.radians(yaw), 0]).to_matrix() @ Euler([math.radians(-tip), 0, math.radians(roll)]).to_matrix())); return put(v3((x, hill(x, z), z)) + N * lift, R=B @ E * k)
def door(c, seed):
    """the skin of a door with the frame of its window, lying on its back"""
    m = W('paint', c, seed); d = W('iron', '#4d3729'); f = lambda u, v: (lerp(-.50, .52, u) - .05 * v * (u < .4), .05 + .05 * sin(v * 2.8) + .012 * (rnd(seed, round(u * 9), round(v * 9)) - .5) - .06 * bump(u, .3, .25) * bump(v, .5, .4), lerp(.40, -.28, v) + .05 * u * (v < .1)); grid(f, 4, 3, m, (0, 1, 0), 24, True, d)
    pipe([(-.52, .05, -.26), (-.30, .05, -.66), (.36, .05, -.70), (.51, .05, -.27)], .026, m, 4, False); quads([([(.28, .125, .0), (.44, .125, .0), (.44, .125, .035), (.28, .125, .035)], (0, 1, 0))], W('iron', '#a59d8d'))
def lidd(c, seed, w=1.25, l=1.15, buck=.2):
    """a bonnet: a ridge along its middle, its front rolled down, a corner bent up, buckled across"""
    f = lambda u, v: ((u - .5) * w * (1 - .10 * v), .07 * (1 - (2 * u - 1) ** 2) + .05 * (abs(u - .5) < .05) - .14 * max(0, v - .8) * 5 * .6 + .22 * max(0, u - .6) * max(0, .5 - v) * 4 + buck * bump(v, .42 + .16 * (u - .5), .36) * (1.1 - .5 * u) + .05 * (rnd(seed, round(u * 9), round(v * 9)) - .5), (.5 - v) * l * -(1 - .25 * buck)); grid(f, [0, .25, .5, .75, 1], [0, .22, .44, .8, 1], W('paint', c, seed), (0, 1, 0), 24, True, W('iron', '#55392a'))
def wing(c, seed):
    """a front wing, lying with its outside up: the arch, the round upper edge, the hole for the lamp"""
    a = [(-.72, .14), (-.40, .14), (-.31, -.10), (-.08, -.23), (.16, -.12), (.27, .14), (.66, .14)]; top = [(-.72, -.24), (-.45, -.34), (-.25, -.385), (0, -.40), (.25, -.40), (.48, -.36), (.66, -.26)]; rows = [[(x, .15, z) for x, z in a], [(x, .17, z) for x, z in top], [(x * .98, .06, z - .07) for x, z in top], [(x * .96, -.10, z - .06) for x, z in top]]; grid(lambda u, v: rows[round(v * 3)][round(u * 6)], 6, 3, W('paint', c, seed), (0, 1, 0), 40, True, W('iron', '#4a3326')); quads([([(.668, .04 + .10 * sin(i / 7 * TAU), -.06 + .10 * cos(i / 7 * TAU)) for i in range(7)], (1, 0, 0))], W('plain', DUSK))
def engine():
    """an old V8: block, two heads with their covers, sump, pulleys, a stub of the manifold"""
    b = W('iron', '#4f463e', 4); g = W('paint', '#5f6f58', 6); d = W('iron', '#37302a'); brick_(-.19, .19, -.14, .20, -.32, .32, b, 'yY'); quads([([(-.19, .20, -.32), (.19, .20, -.32), (.19, .20, .32), (-.19, .20, .32)], (0, 1, 0))], d)
    for s in (-1, 1):
        with put((s * .19, .17, 0), (0, 0, -s * 42)): brick_(-.09, .09, -.05, .13, -.31, .31, b, 'y'); brick_(-.07, .07, .13, .20, -.28, .28, g, 'y')
        for z in (-.2, 0, .2): quads([([(s * .285, .03, z - .05), (s * .285, .03, z + .05), (s * .285, .11, z + .05), (s * .285, .11, z - .05)], (s, -.3, 0))], W('plain', DUSK))
    pipe([(0, .20, .05), (0, .30, .05)], .085, W('iron', '#6a6058'), 6)
    for x, y, r in ((0, -.02, .12), (.12, .17, .06)):
        with put((x, y, .33), (90, 0, 0)): ringy([(r, -.02), (r, .05)], 7, [W('iron', '#6f6258')]); disc(r, .05, 7, d)
def radiator():
    brick_(-.30, .30, -.24, .24, -.035, .035, W('iron', '#4b443c'), 'yY'); brick_(-.32, .32, .22, .31, -.05, .05, W('iron', '#6b5738'), ''); brick_(-.32, .32, -.30, -.22, -.05, .05, W('iron', '#6b5738'), ''); quads([([(x - .012, -.22, .038), (x + .012, -.22, .038), (x + .012, .22, .038), (x - .012, .22, .038)], (0, 0, 1)) for x in (-.2, -.1, 0, .1, .2)], W('iron', '#7b6e5e'))
def exhaust():
    m = W('iron', '#7a4a30', 2); pipe([(-1.15, .03, .10), (-.72, .05, .02), (-.50, .04, 0)], .036, m, 4, True, None, W('plain', DUSK)); pipe([(-.52, .05, 0), (-.47, .05, 0), (.02, .05, 0), (.07, .05, 0)], .1, W('iron', '#8a6a52', 5), 7, True, [.05, .105, .105, .05]); pipe([(.05, .05, 0), (.34, .05, 0), (.52, .17, .08), (.74, .17, .10), (.95, .06, .02)], .036, m, 4, True, None, W('plain', DUSK))
def axle():
    m = W('iron', '#5b4436', 3); pipe([(-.68, 0, 0), (-.16, 0, 0), (0, 0, 0), (.16, 0, 0), (.68, 0, 0)], .05, m, 6, True, [.04, .05, .17, .05, .04])
    for s in (-1, 1):
        with put((s * .66, 0, 0), (0, 0, -90 * s)): ringy([(.15, 0), (.15, .09), (.05, .12)], 8, [W('iron', '#73563f')] * 2); disc(.05, .12, 8, m); disc(.15, 0, 8, m, -1)
def helm():
    m = W('plain', '#2b2623'); n = 10; ringy([(.182, .008), (.20, -.018), (.212, .012), (.182, .008)], n, [m] * 3, 89)
    for a in (.3, 2.4, 4.5): flat((0, -.04, 0), (cos(a) * .19, 0, sin(a) * .19), .035, W('iron', '#8f8576'), (0, 1, 0))
    with put((0, -.05, 0)): ringy([(.045, 0), (.035, .03)], 7, [m]); disc(.035, .03, 7, m)
def spring():
    n = 15; pipe([(cos(i / 4.6 * TAU) * .075, i * .024, sin(i / 5.2 * TAU) * .075) for i in range(n)], .013, W('paint', '#8a4a30', 3), 3)
def bentbar():
    c = W('iron', '#b0a899'); pipe([(-.95, .0, -.16), (-.80, .02, .02), (-.2, .03, .06), (.15, .16, .05), (.62, .05, .03), (.78, .03, -.14)], .062, c, 4)
    for x in (-.42, .5): brick_(x - .035, x + .035, -.07, .17, .02, .14, c, 'yz')
def girder(l, c):
    m = W('iron', c, 3); Z = l / 2
    for y in (-.08, .08): brick_(-.075, .075, y - .008, y + .008, -Z, Z, m, '')
    quads([([(0, -.075, -Z), (0, .075, -Z), (0, .075, Z), (0, -.075, Z)], (1, 0, 0))], m, True)
def torn(w, l, kind, c, seed):
    grid(lambda u, v: ((u - .5) * w + .12 * (rnd(seed, u, v) - .5), .18 * (noise(u * 3 + seed, v * 3, seed) - .5) * w, (v - .5) * l + .14 * (rnd(seed, v, u, 1) - .5)), 3, 2, W(kind, c, seed), (0, 1, 0), 18, True)
def crumple(w, l, kind, c, seed, a1=55, a2=-30, n=(3, 3), two=True):
    """a piece of sheet metal as the grab let it fall: folded twice on slanting lines, dented, its edge torn"""
    R = lambda *k: rnd(seed, *k); q1, q2 = R('a') * 3.1, R('a') * 3.1 + 1.1 + R('b'); o1, o2 = .22 * (R('c') - .5), .18 + .14 * R('d')
    def f(u, v):
        e = (u in (0, 1)) + (v in (0, 1)); k = 1 - .22 * R(u, v, 'k') * (e > 0) - .16 * (e > 1) * R(u, v, 'm'); p = v3(((u - .5) * w * k, .16 * min(w, l) * (R(u, v) - .5), (v - .5) * l * k))
        for q, o, a in ((q1, o1, a1), (q2, o2, a2)):
            d = v3((cos(q), 0, sin(q))); s = p.dot(d) - o * (w + l) / 2
            if s > 0: p = p - d * s * (1 - cos(math.radians(a))) + v3((0, s * sin(math.radians(a)), 0))
        return p
    us = lambda m, t: [0] + [(i + .5 * (R(t, i) - .5)) / m for i in range(1, m)] + [1]; grid(f, us(n[0], 'u'), us(n[1], 'v'), W(kind, c, seed), (0, 1, 0), 20, two, W('iron', mix('#5a3c2b', c, .25)))
def bentpipe():
    pipe([(-.05, -.25, -.1), (0, .28, 0), (.07, .58, .02), (.30, .72, .10), (.72, .66, .20), (.84, .50, .22)], .048, W('iron', '#8a6a50', 3), 5, True, None, W('plain', DUSK))
def washer():
    c = W('paint', '#b9b8ad', 6, .2); brick_(-.30, .30, 0, .78, -.27, .27, c, 'y')
    with put((0, .40, .27), (90, 0, 0)): ringy([(.20, 0), (.20, .035), (.15, .035), (.14, -.06 + .09)], 9, [W('iron', '#9d968a')] * 3, 30); disc(.14, .012, 9, W('plain', DUSK))
    quads([([(-.27, .66, .275), (.27, .66, .275), (.27, .75, .275), (-.27, .75, .275)], (0, 0, 1))], W('plain', '#4a4742'))
def flatdrum(c, seed):
    """a drum that something heavy rolled over, lying"""
    w = W('paint', c, seed, .3); q = lambda a, r, h: r * (1 - .10 * bump(h, .45, .5)); 
    with put((0, .17, -.43), (90, 0, 0), 1, np.array(Euler([math.radians(90), 0, 0]).to_matrix()) @ np.diag([1.2, 1, .58])): ringy([(.285, 0), (.285, .27), (.31, .29), (.285, .31), (.285, .56), (.31, .58), (.285, .60), (.295, .86)], 8, [w] * 7, 24, 0, q); disc(.285, .845, 8, W("iron", "#6a4630")); disc(.285, 0, 8, w, -1)
def PARTS():
    BIG = []
    def at_(x, z, r, *a): BIG.append((x, z, r)); return on(x, z, *a)
    # below, from +x round over +z: door, bonnet, wheel, wing, corrugated iron, drum, engine, door
    with at_(1.50, .10, .55, 84, -38, .15, 8): door('#628a92', 7)
    with at_(1.02, 1.12, .55, 46, 14, .02, 10): lidd('#b3aa8e', 3, 1.10, .95, .24)
    with at_(.02, 1.55, .36, 20, 22, -.04, 10): worn_wheel(.335, .19, 9)
    with at_(-1.02, 1.28, .48, 205, 16, .04, -8): wing('#a8523f', 4)
    with at_(-1.72, .25, .42, 66, 18, .10, 14): waves(.85, 1.0, 8, .07, W('paint', '#9aa1a0', 3), .18, two=True, k=2, rows=2)
    with at_(-1.36, -.95, .52, 34, 8, -.13, 6): flatdrum('#b39a5e', 6)
    with at_(-.24, -1.50, .42, 195, 12, .02, 14): engine()
    with at_(.92, -1.25, .55, 140, -42, .17, -8): door('#a59a80', 12)
    # above: what was thrown on last
    with at_(.22, .55, .42, 170, 16, .05, -12): lidd('#94493c', 9, 1.0, .85, .30)
    with at_(.62, -.45, .30, 130, 38, -.34, 16): washer()
    with on(-.62, .10, 14, 6, .16): exhaust()
    with on(.10, .02, 20, 30, .26): girder(1.8, '#8a4a30')
    with on(.95, -.02, 112, 14, .06, 20): girder(1.15, '#6f5a48')
    with at_(-1.02, -.20, .26, 10, 20, -.02, 14): worn_wheel(.28, .15, 9)
    with on(.50, 1.72, 78, 6, .08): bentbar()
    with on(-.62, .62, 200, 0, .0): bentpipe()
    # between them and under them: crushed panels of every size, half sunk in
    PAL_ = (('paint', '#5f8690'), ('paint', '#b3aa8e'), ('iron', '#8a5236'), ('paint', '#93452f'), ('paint', '#7f8a74'), ('iron', '#77706a'), ('paint', '#a68f60'), ('paint', '#8f9496'), ('iron', '#9a5f3c'), ('paint', '#6e4a38')); N_ = 46
    for i in range(N_):
        a = i * 2.39996 + .3 * rnd(i, 'pa'); q = .08 + .95 * ((i + .5) / N_) ** .56; x, z = cos(a) * 2.42 * q, sin(a) * 2.2 * q; kind, c = PAL_[(i * 3 + i // 10) % 10]; free = all(math.hypot(x - X, z - Z) > r + .12 for X, Z, r in BIG); w_ = .62 + .46 * rnd(i, 'w'); l_ = .55 + .50 * rnd(i, 'l')
        if free and i % 5 < 2:      # stands out
            with on(x, z, 360 * rnd(i, 'y'), 30 + 32 * rnd(i, 't'), .10, 44 * (rnd(i, 'r') - .5)): crumple(w_ * .85, l_ * .9, kind, c, i, 50 + 35 * rnd(i, 1), -35, (3, 2))
        else:                       # lies over what is under it, its edges go in
            with on(x, z, 360 * rnd(i, 'y'), (26 if free else 10) * (rnd(i, 't') - .5), .12 if free else .03, (26 if free else 10) * (rnd(i, 'r') - .5)): crumple(w_, l_, kind, c, i, -18 - 30 * rnd(i, 1), -14 - 26 * rnd(i, 2), (2, 2), q > .74)
@part
def heap():
    n = 15; rs = (.22, .48, .72, .90, 1.02); core = (W('concrete', '#6b452f', 5, .5), W('concrete', '#4a3226', 5, .5), W('iron', '#3b2c24', 5, .5), W('concrete', '#57392a', 5, .5)); V = [(0.04, hill(.04, 0) - .08, 0)]      # what lies inside: broken, dark, in pieces
    for i, f in enumerate(rs):
        for j in range(n): a = (j + .5 * (i % 2)) / n * TAU; q = f * (1 + .24 * (rnd('h', i, j) - .5)); x, z = cos(a) * 2.42 * q, sin(a) * 2.2 * q; V.append((x, -1.25 if i == 4 else -.03 if i == 3 else hill(x, z) - .10 + .26 * (rnd('k', i, j) - .62), z))
    F_ = [[0, 1 + (j + 1) % n, 1 + j] for j in range(n)] + [[1 + k * n + j, 1 + k * n + (j + 1) % n, 1 + (k + 1) * n + (j + 1) % n, 1 + (k + 1) * n + j] for k in range(4) for j in range(n)]
    for m in range(4): mesh(V, [q for i, q in enumerate(F_) if int(rnd('m', i) * 4) == m], core[m], 8)
    PARTS()
@part
def heap_lo():
    n = 7; V = [(0, 1.38, 0)] + [(cos(j / n * TAU) * 1.35, .85 + .25 * (rnd('o', j) - .5), sin(j / n * TAU) * 1.2) for j in range(n)] + [(cos(j / n * TAU) * 2.72, -1.25, sin(j / n * TAU) * 2.5) for j in range(n)]; mesh(V, [[0, 1 + (j + 1) % n, 1 + j] for j in range(n)] + [[1 + j, 1 + (j + 1) % n, 1 + n + (j + 1) % n, 1 + n + j] for j in range(n)], W('concrete', '#5f4130', 5, .4), 25)
    for x, z, yaw, tip, lift, w, l, c in ((1.35, .78, 62, 4, .2, 1.2, 1.1, '#a39a80'), (-.72, 1.42, 200, 8, .2, 1.3, .55, '#8d4a3a'), (-1.62, .62, 70, 3, .2, 1.2, 1.0, '#7e8482'), (.72, -1.35, 158, 5, .2, 1.0, .75, '#56757a'), (.25, .62, 150, 6, .3, 1.0, .85, '#7a3f34'), (-1.5, -.72, 20, 0, .4, .55, .85, '#8c7a50')):
        with on(x, z, yaw, tip, lift): quads([([(-w / 2, 0, -l / 2), (w / 2, .05, -l / 2), (w / 2, 0, l / 2), (-w / 2, .03, l / 2)], (0, 1, 0))], W('paint', c))
    with on(.06, .02, 24, 26, .28): flat((0, 0, -.95), (0, 0, .95), .16, W('iron', '#7c4028'), (1, 0, 0))
    with on(-.46, -1.50, 200, 10, .15): brick_(-.3, .3, -.1, .3, -.32, .32, W('iron', '#413a33'), 'y')


# ------------------------------------------------------------------ the crane, in pieces of less than ten metres. The mast is one length of 4.1 m, four times
YEL_ = lambda: W('paint', '#a87d3a', 11, .30); HM = 4.1
def rod3(a, b, r, mat, k=3): pipe([a, b], r, mat, k, False)
@part
def mast():
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                  # its legs are angles, open to the inside
        for u, w_ in ((-x, 0), (0, -z)): e = .19; n = (0, 0, z) if u else (x, 0, 0); quads([([(x, 0, z), (x + u * e, 0, z + w_ * e), (x + u * e, HM, z + w_ * e), (x, HM, z)], n)], YEL_(), True)
    for i in range(2):
        for s in (-1, 1): y = i * HM / 2 + .1; t = y + HM / 2; u = 1 if i else -1; flat((s, y, -u), (s, t, u), .11, YEL_(), (s, 0, 0)); flat((-u, y, s), (u, t, s), .11, YEL_(), (0, 0, s)); flat((s, y, -.95), (s, y, .95), .11, YEL_(), (s, 0, 0)); flat((-.95, y, s), (.95, y, s), .11, YEL_(), (0, 0, s))
    l = W('iron', '#7a6a56')                                           # the ladder inside
    for x in (-.2, .2): flat((x, 0, -.72), (x, HM, -.72), .05, l, (0, 0, 1))
    for i in range(9): flat((-.2, .22 + i * HM / 9, -.72), (.2, .22 + i * HM / 9, -.72), .035, l, (0, 0, 1))
@part
def mast_lo():
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): flat((x * .94, 0, z * .94), (x * .94, HM, z * .94), .22, YEL_(), (x, 0, z))
    for s in (-1, 1): flat((s, 0, -s), (s, HM, s), .11, YEL_(), (1, 0, 0)); flat((s, 0, s), (-s, HM, s), .11, YEL_(), (0, 0, 1))
JZ = lambda i: lerp(.9, 13.3, i / 12); JY = lambda z: 17.75 - ((z - .9) / 12) ** 2 * .55; JH = lambda z: lerp(1.0, .55, (z - .9) / 12)
def jib(i0, i1, lo=False):
    """two rails below, one above, laced on all sides, from bay i0 to bay i1. Drawn from y 17 and its own beginning"""
    z0 = JZ(i0); c = W('paint', '#9a4a30', 12) if i0 > 7 else YEL_(); P = lambda s, z: (s * .45, JY(z) - 17, z - z0); Q_ = lambda z: (0, JY(z) + JH(z) - 17, z - z0); a, b = JZ(i0), JZ(i1)
    if lo:
        for s in (-1, 1): flat(P(s, a), P(s, b), .11, c, (s, .6, 0))
        flat(Q_(a), Q_(b if i1 < 12 else b - .5), .12, c, (1, 0, 0)); st = 2
        for i in range(i0, i1, st): m = min((JZ(i) + JZ(i + st)) / 2, 12.8); flat(P(0, JZ(i)), Q_(m), .09, c, (1, 0, 0)); flat(Q_(m), P(0, JZ(i + st)), .09, c, (1, 0, 0))
        return
    for s in (-1, 1): rod3(P(s, a), P(s, b), .07, c, 4)
    rod3(Q_(a), Q_(b if i1 < 12 else b - .5), .075, c, 4)
    for i in range(i0, i1):
        u, w_ = JZ(i), JZ(i + 1); m = min((u + w_) / 2, 12.8)
        for s in (-1, 1): flat(P(s, u), Q_(m), .07, c, (s, .4, 0)); flat(Q_(m), P(s, w_), .07, c, (s, .4, 0))
        flat(P(-1 if i % 2 else 1, u), P(1 if i % 2 else -1, w_), .07, c, (0, 1, 0))
for n_, a_, b_ in (('jib', 0, 8), ('tip', 8, 12)):
    def one(n=n_, a=a_, b=b_):
        with piece(n): jib(a, b)
        with piece(n + '_lo'): jib(a, b, True)
    part(one); one.__name__ = '_' + n_
WIRE_ = lambda: W('iron', '#3d332c'); GREYC_ = lambda: W('concrete', '#857d72', 6, .4)
@part
def head():
    """the turning part, drawn from y 16: ring, platform, peak, the short arm, winch and weights"""
    d = W('iron', '#5c493b', 3); m = W('paint', '#8a5a30', 8); brick_(-1.1, 1.1, .4, .62, -1.1, 1.1, d); ringy([(.86, .62), (.86, .78), (.95, .78), (.95, 1.0)], 12, [d] * 3, 30); brick_(-.62, .62, 1.0, 1.72, -1.15, 1.05, m)
    for s in (-1, 1):
        rod3((s * .5, 1.7, .9), (s * .5, 1.85, -4.7), .085, YEL_(), 4); rod3((s * .5, 1.8, .75), (0, 4.4, -.1), .07, YEL_(), 4); rod3((s * .5, 1.8, -.95), (0, 4.4, -.1), .07, YEL_(), 4); rod3((0, 4.35, -.1), (s * .5, 1.87, -4.1), .028, WIRE_()); flat((s * .5, 1.78, -1.2), (s * -.5, 1.82, -2.9), .08, YEL_(), (0, 1, 0))
        for z in (-1.4, -2.3, -3.1): flat((s * .58, 1.78, z), (s * .58, 2.72, z), .045, YEL_(), (s, 0, 0))
        for y in (2.25, 2.70): flat((s * .58, y, -1.35), (s * .58, y, -3.15), .045, YEL_(), (s, 0, 0))
    flat((-.28, 3.1, .33), (.28, 3.1, .33), .1, YEL_(), (0, .5, 1)); flat((-.28, 3.1, -.52), (.28, 3.1, -.52), .1, YEL_(), (0, .5, -1))
    with put((0, 4.38, -.1), (0, 0, 90)): ringy([(.16, -.06), (.16, .06)], 9, [d]); disc(.16, .06, 9, d); disc(.16, -.06, 9, d, -1)
    with put((0, 2.12, -2.35), (0, 0, 90)): ringy([(.30, -.40), (.30, -.34), (.20, -.34), (.20, .34), (.30, .34), (.30, .40)], 10, [d, d, W('iron', '#4a3c32'), d, d], 30); disc(.30, .40, 10, d); disc(.30, -.40, 10, d, -1)
    brick_(-.45, .45, 1.84, 1.98, -2.75, -1.95, d)
    for a, b, h in ((-4.75, -4.30, 1.75), (-4.22, -3.77, 1.75), (-3.69, -3.26, 1.35)): brick_(-.62, .62, 1.95 - h, 2.1, a, b, GREYC_())
@part
def cab():
    """the driver's box beside the mast, drawn from y 16: posts, broken panes, a door that hangs open"""
    m = W('paint', '#9a4a32', 9, .4); d = W('plain', '#201b18'); x0, x1, z0, z1 = .68, 1.76, .05, 1.72; zb = z1 - .32
    V = [(x, y, z) for x in (x0, x1) for y, z in ((.75, z0), (.75, zb), (1.32, z1), (2.2, z1 + .10), (2.2, z0))]; quads([([V[0], V[5], V[6], V[1]], (0, -1, 0)), ([V[1], V[6], V[7], V[2]], (0, -.4, 1)), ([V[3], V[8], V[9], V[4]], (0, 1, 0))], m, True); quads([([(x0, .75, z0), (x0, .75, zb), (x0, 1.32, z1), (x0, 1.32, z0)], (-1, 0, 0)), ([(x1, .75, z0), (x1, .75, zb), (x1, 1.32, z1), (x1, 1.32, z0)], (1, 0, 0)), ([(x0, .75, z0), (x1, .75, z0), (x1, 1.32, z0), (x0, 1.32, z0)], (0, 0, -1))], m, True)
    for x in (x0 + .03, x1 - .03):
        flat((x, 1.3, z0), (x, 2.2, z0), .08, m, (1, 0, 0)); flat((x, 1.3, z1), (x, 2.2, z1 + .09), .07, m, (0, 0, 1)); flat((x, 1.3, .85), (x, 2.2, .85), .07, m, (1, 0, 0))
    g = W('glaze', '#2c3638'); quads([([(x0 + .05, 1.33, z1 - .01), (x1 - .05, 1.33, z1 - .01), (x1 - .30, 1.72, z1 + .03), (x0 + .05, 2.15, z1 + .08)], (0, 0, 1)), ([(x1 - .01, 1.33, .9), (x1 - .01, 1.33, z1), (x1 - .01, 2.18, z1), (x1 - .01, 1.9, .9)], (1, 0, 0))], g, True)
    brick_(x0 + .3, x1 - .3, .80, 1.25, .30, .75, d, 'y'); brick_(x0 + .3, x1 - .3, 1.25, 1.75, .22, .34, d, 'y'); brick_(x0 - .05, x1 + .08, 2.2, 2.26, z0 - .08, z1 + .22, W('paint', '#7c3a26', 4)); flat((x1 + .02, .80, .1), (x1 + .5, .86, -.35), .02, m, (0, 1, 0)); quads([([(x1, .8, z0), (x1 + .45, .84, -.42), (x1 + .45, 1.9, -.42), (x1, 1.92, z0)], (1, 0, 1))], m, True)
@part
def hook():
    """trolley, ropes and the round magnet, drawn from the trolley down"""
    d = W('iron', '#54443a', 2); brick_(-.5, .5, -.16, 0, -.4, .4, d)
    for x in (-.42, .42):
        for z in (-.28, .28):
            with put((x, .03, z), (0, 0, 90)): ringy([(.09, -.03), (.09, .03)], 6, [d]); disc(.09, .03 if x < 0 else -.03, 6, d, 1 if x < 0 else -1)
    for s in (-1, 1): rod3((s * .14, -.1, -.08), (s * .09, -5.35, 0), .018, WIRE_()); rod3((s * .14, -.1, .10), (s * .09, -5.35, 0.04), .018, WIRE_())
    brick_(-.16, .16, -5.85, -5.35, -.08, .12, YEL_()); pipe([(0, -5.85, .02), (0, -6.0, .02), (.12, -6.12, .02), (.05, -6.26, .02), (-.09, -6.2, .02)], .04, d, 4)
    with put((0, -7.05, .02)):
        ringy([(.56, -.12), (.62, -.08), (.62, .10), (.26, .22), (.2, .30)], 11, [W('paint', '#7d6a3a', 7)] * 4, 36); disc(.2, .30, 11, d); disc(.56, -.12, 11, W('iron', '#6e675e'), -1)
        for i in range(3): a = i / 3 * TAU + .3; rod3((cos(a) * .44, .19, sin(a) * .44), (0, .84, 0), .020, W('iron', '#4a3c32'))
@part
def feet():
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): brick_(x - .42, x + .42, -1.0, .24, z - .42, z + .42, GREYC_(), 'y'); brick_(x - .20, x + .20, .24, .29, z - .20, z + .20, W('iron', '#6a5646'), 'y')
@part
def head_lo():
    d = W('iron', '#5c493b', 3); brick_(-1, 1, .4, 1.0, -1, 1, d); brick_(-.62, .62, 1.0, 1.72, -1.15, 1.05, W('paint', '#8a5a30', 8), 'y'); brick_(-.62, .62, .25, 2.1, -4.75, -3.26, GREYC_()); flat((0, 1.8, .9), (0, 1.9, -3.3), .6, YEL_(), (0, 1, 0)); brick_(.68, 1.76, .8, 2.2, .05, 1.72, W('paint', '#8a4630', 9, .4), 'x')
    flat((0, 1.7, .9), (0, 4.4, -.1), .16, YEL_(), (1, 0, 0)); flat((0, 1.7, -1.0), (0, 4.4, -.1), .16, YEL_(), (1, 0, 0)); flat((0, 4.35, -.1), (0, 1.87, -4.1), .07, WIRE_(), (1, 0, 0))
@part
def hook_lo():
    brick_(-.5, .5, -.16, 0, -.4, .4, WIRE_(), 'Y'); flat((0, -.1, 0), (0, -6.7, 0), .09, WIRE_(), (1, 0, 1)); ringy([(.62, -.12), (.62, .1), (.16, .30)], 6, [W('paint', '#7d6a3a', 7)] * 2, 40)
# ------------------------------------------------------------------ what nobody can see goes: what is buried in the heap, pressed against the next car, turned to the inside
def unseen(parts, rays=56):
    from mathutils.bvhtree import BVHTree
    D = [Vector((math.sqrt(1 - y * y) * cos(i * 2.39996), y, math.sqrt(1 - y * y) * sin(i * 2.39996))) for i in range(rays) for y in (-.55 + 1.53 * (i + .5) / rays,)]
    for part_ in parts:
        L = [(k, i, b) for k, l in BINS.items() if k[0] == part_ for i, b in enumerate(l)]; V = np.concatenate([b[0] for _, _, b in L]); o = np.cumsum([0] + [len(b[0]) for _, _, b in L]); T = np.concatenate([b[4] + o[j] for j, (_, _, b) in enumerate(L)]); tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(b - a, c - a); N /= np.maximum(1e-12, np.linalg.norm(N, axis=1))[:, None]; keep = np.zeros(len(T), bool); last = 0
        for t in range(len(T)):
            n = Vector(N[t])
            if min(a[t][1], b[t][1], c[t][1]) < -1: keep[t] = True; continue      # the earth that shows on a slope
            for u, v in ((1 / 3, 1 / 3), (.8, .1), (.1, .8), (.1, .1)):
                p = Vector(a[t] * (1 - u - v) + b[t] * u + c[t] * v)
                if p.y < -.3: continue
                for q in range(rays):
                    d = D[(q + last) % rays]
                    if d.dot(n) < .02 or d.y < 0 and p.y + d.y / math.hypot(d.x, d.z) * 1.5 < .4: continue
                    at_ = p + n * 2e-4; free = True
                    for _ in range(6):
                        h = tree.ray_cast(at_, d)
                        if h[0] is None: break
                        if N[h[2]].dot(np.array(d)) > 0: free = False; break
                        at_ = h[0] + d * 1e-4
                    if free: keep[t] = True; last = (q + last) % rays; break
                if keep[t]: break
        for j, (k, i, b_) in enumerate(L): first = sum(len(x[2][4]) for x in L[:j]); BINS[k][i] = (*b_[:4], b_[4][keep[first:first + len(b_[4])]])
        print(f'  {part_}: {len(T)} -> {int(keep.sum())} can be seen')
import site_
def write_(id): unseen(('carstack', 'heap', 'bale')); K.write(id)
site_.write = write_
run('wildscrap')
