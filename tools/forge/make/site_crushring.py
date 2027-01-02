"""The old show ring: cars that were driven flat, ramps of earth, a small stand, a gate, a pay box (src/art/crushring.js puts them up)

Every part is one object with its origin on the ground below its middle, unless it says otherwise. The cars look to +z, as the ones that drive.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
rnd = lambda *k: random.Random(str(k)).random()
KEEP = []
def paint(surf, f, tint=None): KEEP.append(f); return M(surf, f, tint)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
def noise(x, y, s=0):
    i, j = math.floor(x), math.floor(y); f, k = x - i, y - j; f = f * f * (3 - 2 * f); k = k * k * (3 - 2 * k); return lerp(lerp(rnd(s, i, j), rnd(s, i + 1, j), f), lerp(rnd(s, i, j + 1), rnd(s, i + 1, j + 1), f), k)
def bump(x, m, w): return max(0., 1 - abs(x - m) / w)


def quads(Q, mat):
    """[(corners, normal), ...] as they are"""
    P, N, I = [], [], []
    for p, n in Q:
        p = [v3(q) for q in p]; n = unit(v3(n)); o = len(P); P += p; N += [n] * len(p); f = np.cross(p[1] - p[0], p[2] - p[0]).dot(n) > 0
        for i in range(1, len(p) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def stud(p, n, rad, mat, k=6):
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    K._raw([p + n * rad * .5] + c, [n] + [unit(n + (q - p) / rad * .9) for q in c], [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)
def pipe(P, rad, mat, k=6):
    """a tube through the points, k sides"""
    P = [v3(p) for p in P]; n = len(P); t = [unit((P[min(i + 1, n - 1)] - P[i]) + (P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (0, 1, 0) if abs(t[0][1]) < .9 else (1, 0, 0))); V, N, I = [], [], []
    for i in range(n):
        u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u)
        for j in range(k): a = j / k * TAU; q = u * cos(a) + w * sin(a); V.append(P[i] + q * rad); N.append(q)
        if i: o = (i - 1) * k; I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + j, o + k + (j + 1) % k, o + k + j)]
    for e, s in ((0, -1), (n - 1, 1)):
        o = len(V); V += [V[e * k + j] for j in range(k)]; N += [t[e] * s] * k
        for j in range(1, k - 1): I += [o, o + j + 1, o + j] if s < 0 else [o, o + j, o + j + 1]
    K._raw(V, N, I, mat)
def panel(f, us, vs, t, mat, under=None, sharp=28):
    """a sheet of steel: f(u, v) -> point, u to the right and v forwards, seen from above; t thick"""
    nu, nv = len(us), len(vs); A = [tuple(f(u, v)) for v in vs for u in us]; B = [(x, y - t, z) for x, y, z in A]; n = nu * nv
    top = [[j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1] for j in range(nv - 1) for i in range(nu - 1)]; mesh(A, top, mat, sharp)
    e = [i for i in range(nu)] + [j * nu + nu - 1 for j in range(1, nv)] + [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]; m = len(e)
    mesh(A + B, [[e[i], e[(i + 1) % m], n + e[(i + 1) % m], n + e[i]] for i in range(m)], mat, 30); mesh(B, [q[::-1] for q in top], under or mat, sharp)


# ------------------------------------------------------------------ cars that were driven over
AX = 1.27
def wheel(x, y, z, lean, yaw, flat=0):
    """its face looks outwards and up: the axle has gone"""
    s = 1 if x > 0 else -1; a = unit(v3((s * cos(math.radians(lean)) * cos(math.radians(yaw)), sin(math.radians(lean)), cos(math.radians(lean)) * sin(math.radians(yaw))))); u = unit(np.cross(a, (0, 0, 1))); w = np.cross(a, u); c = v3((x, y, z)); n = 10
    for prof, mat in (([(.195, .078), (.285, .080), (.300, -.02), (.27, -.085)], M('plastic', '#25221f')), ([(0, .060), (.10, .030), (.197, .078)], M('bare', '#8f8a7e'))):
        V = []; fs = []
        for r, h in prof:
            for i in range(n): t = i / n * TAU; q = c + a * h + (u * cos(t) + w * sin(t)) * max(r, .001); q[1] = max(q[1], .006); V.append(tuple(q))
        for k in range(len(prof) - 1):
            for i in range(n): f = [k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i]; fs.append(f[1:] if prof[k][0] == 0 and 0 else f)
        q = fs[0]; p = [v3(V[i]) for i in fs[n]]; m = np.cross(p[1] - p[0], p[2] - p[0]); mid = sum(p) / 4 - c; out = m.dot(a if prof[0][0] == 0 else mid) > 0
        mesh(V, fs if out else [f[::-1] for f in fs], mat, 40)


def crushed(seed, kind):
    R = lambda *k: rnd(seed, *k); body = M('steel', '#ffffff', 'paint'); dark = M('plain', '#1b1815'); under = M('steel', '#5e4636'); chrome = M('bare', '#b3ada0'); W = .80
    Z = [-2.02, -1.80, -AX - .32, -AX, -AX + .32, -.50, .05, .58, AX - .32, AX, AX + .32, 1.84, 2.02]
    def top(z): y = float(np.interp(z, [-2.02, -1.8, -1.0, -.6, .5, .9, 1.7, 2.02], [.41, .46, .48, .55, .56, .49, .44, .40])); return y - (.13 if kind == 'pickup' and z < -.75 else 0) + .06 * (noise(z * 2.7, 1, seed) - .5)
    V = []
    for k, z in enumerate(Z):
        yT = top(z); d = min(abs(z - AX), abs(z + AX)); arch = .15 + math.sqrt(max(0, .37 ** 2 - d * d)) * .72 if d < .37 else 0; w = W - .10 * smooth(1.6, 2.02, abs(z)); half = [(0, yT + .012), (.50 * w, yT + .010), (.90 * w, yT - .004), (w + .01, yT - .07), (w + .025, max(.25, arch)), (w - .05, max(.13, arch))]
        for i in range(-5, 6):
            x, y = half[abs(i)]; s = -1 if i < 0 else 1; cr = noise(z * 3.1 + i * .7, i * 1.3, seed) - .5; V.append((s * x + .10 * cr * (abs(i) > 1), max(.06, y + .11 * cr * (abs(i) < 4)), z + .05 * (noise(i * .8, z * 2, seed + 50) - .5)))
    n = 11; mesh(V, [[k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1] for k in range(len(Z) - 1) for i in range(n - 1)], body, 24)
    for k, s in ((0, -1), (len(Z) - 1, 1)): q = [V[k * n + i] for i in range(n)]; c = (0, .28, s * 2.0); quads([([c, q[i], q[i + 1]], (0, 0, s)) for i in range(n - 1)] + [([c, q[0], q[-1]], (0, 0, s))], body)
    # what one sees under it and in its windows
    crate_ = lambda x, y0, y1, z0, z1, m: quads([([(-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)], (0, 0, 1)), ([(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0)], (0, 0, -1)), ([(-x, y0, z0), (-x, y0, z1), (-x, y1, z1), (-x, y1, z0)], (-1, 0, 0)), ([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], (1, 0, 0)), ([(-x, y1, z0), (x, y1, z0), (x, y1, z1), (-x, y1, z1)], (0, 1, 0))], m)
    crate_(.68, .03, .36, -1.9, 1.9, dark); zb, zf = {'saloon': (-.92, .52), 'estate': (-1.78, .56), 'pickup': (-.66, .46)}[kind]; crate_(.67, .40, .585, zb + .08, zf - .02, dark)
    # the roof lies on the doors, folded
    L = zf - zb; fold = .30 + .4 * R('f'); nv = 8 if kind == 'estate' else 6; roll = .05 * (1 if R('r') > .5 else -1)
    def roof(u, v): x = u * .69; r = .17 * bump(v, fold + .10 * u, .24) - .05 * bump(v, fold + .30, .24) - .05 * (1 - u * u) + .03 * bump(u, .35 - .7 * R('g'), .5) + roll * u; return (x + .07 * (noise(v * 4, 0, seed) - .5), max(.625, .70 + r * .85 + .05 * (noise(u * 2 + 3, v * 5, seed) - .5) - .03 * abs(u) ** 3), zb + .05 + v * (L - .12) + .05 * (noise(u * 2, 9, seed) - .5))
    panel(roof, span(-1, 1, 5), span(0, 1, nv), .022, body, under)
    for s in (-1, 1):
        for z, g_ in ((zf + .06, -.16), (zf - L * .48, .10), (zb - .02, .14)) + (((zb + L * .28, .05),) if kind == 'estate' else ()):
            a = v3((s * .735, .53, z)); c = v3(roof(s * .96, clamp((z + g_ - zb) / L, .03, .97))) - v3((0, .012, 0)); m = (a + c) / 2 + v3((s * .07, .01, 0)); pipe([a, m, c], .024, body, 3)
    # the bonnet has folded up in the middle
    h0, h1 = zf + .24, 1.88
    def bonnet(u, v): return (u * .66 * (1 - .06 * v), .575 + .17 * bump(v, .45 + .16 * u * (R('h') - .2), .30) - .06 * v + .05 * (noise(u * 2.2, v * 4, seed + 7) - .5), lerp(h0, h1, v) - .05 * bump(v, .42, .4))
    panel(bonnet, span(-1, 1, 4), [0, .2, .45, .7, 1], .016, body, under)
    if kind == 'saloon':
        def boot(u, v): return (u * .64, .535 + .15 * (1 - v) * (1 - .4 * u) + .02 * (noise(u * 2, v * 3, seed + 9) - .5), lerp(-1.97, zb - .20, v))
        panel(boot, span(-1, 1, 4), span(0, 1, 3), .016, body, under)
    if kind == 'pickup':
        for s in (-1, 1): z = span(-1.98, -.78, 5); P = [(s * (.74 + .09 * noise(q * 2, s, seed)), .59 + .05 * noise(q * 3, s + 4, seed), q) for q in z]; Q = [(s * .76, .38, q) for q in z]; quads([x for i in range(5) for x in (([Q[i], Q[i + 1], P[i + 1], P[i]], (s, .2, 0)), ([(p[0] - s * .05, p[1], p[2]) for p in (Q[i], Q[i + 1], P[i + 1], P[i])], (-s, .1, 0)), ([P[i], P[i + 1], (P[i + 1][0] - s * .05, P[i + 1][1], P[i + 1][2]), (P[i][0] - s * .05, P[i][1], P[i][2])], (0, 1, 0)))], body)
        quads([([(-.68, .445, -1.96), (.68, .445, -1.96), (.68, .46, -.72), (-.68, .46, -.72)], (0, 1, 0))], under); box((1.46, .20, .03), (.02, .48, -2.03), body, (14, 0, 3), r=0)
    # front and back: lamps, grille, bumpers that have bent
    quads([([(-.42, .25, 2.035), (.42, .25, 2.035), (.42, .375, 2.035), (-.42, .375, 2.035)], (0, 0, 1))], dark)
    for y in (.29, .335): box((.84, .014, .016), (0, y, 2.042), chrome, (0, 0, 2 * (R(y) - .5)), r=0)
    for s in (-1, 1): stud((s * .55, .325, 2.032), (s * .1, 0, 1), .068, chrome, 9); stud((s * .55, .327, 2.066), (s * .1, .1, 1), .046, M('plain', '#d9d4c0' if s * (R('l') - .5) > 0 else '#2a2622'), 8); quads([([(s * .46, .26, -2.045), (s * .64, .26, -2.045), (s * .64, .34, -2.045), (s * .46, .34, -2.045)], (0, 0, -1))], M('plain', '#7d2a20'))
    for z, d in ((2.10, 1), (-2.10, -1)): q = .10 * R('b', d); P = [(-.84, .20 + q, z - d * .12), (-.45, .235, z), (.1, .19, z + d * .015), (.5, .225 + q * .3, z), (.83, .17 + q * .5, z - d * .14)]; pipe(P, .042, chrome, 5)
    for i, (x, z) in enumerate(((-1, AX), (1, AX), (-1, -AX), (1, -AX))): wheel(x * .735, .262, z + .03 * (R('w', i) - .5), 14 + 14 * R('k', i), 26 * (R('y', i) - .5) * (1 if z > 0 else .4))
@part
def saloon(): crushed(3, 'saloon')
@part
def estate(): crushed(11, 'estate')
@part
def pickup(): crushed(6, 'pickup')


# ------------------------------------------------------------------ earth
H0, LEN = .635, 4.72                                                     # how high it is at the cars, where it meets the ground
@part
def ramp():                                                             # 0: the edge at the cars; it goes down to +z. Soft at its sides, two lanes pressed in by the truck
    X = [-3.5, -2.9, -2.35, -1.95, -1.56, -1.20, -.84, -.45, .45, .84, 1.20, 1.56, 1.95, 2.35, 2.9, 3.5]; Zs = [-.34, -.14, .05] + span(.30, LEN, 17) + [5.2, 5.9]
    def y(x, z):
        h = H0 * (1 - z / LEN) if z > 0 else H0 - .02; h -= smooth(0, .34, -z) * .5; e = smooth(2.05, 3.4, abs(x)); lane = bump(abs(x), 1.20, .5) * (abs(x) < 1.7); g_ = .07 * (noise(x * 1.7, z * 1.5) - .5) * (.25 + e)
        return lerp(h, -.10, e ** .75) + g_ - .05 * lane + .05 * bump(abs(x), 1.75, .4) - .10 * smooth(LEN - .5, 5.9, z)
    V = [(x + .18 * (noise(z * 1.3, x) - .5) * (abs(x) > 2.1), y(x, z), z) for z in Zs for x in X]; n = len(X)
    def c_(p, _): lane = (abs(abs(p[0]) - 1.2) < .40) * smooth(5.8, 4.6, p[2]); k = .80 + .30 * noise(p[0] * 1.9, p[2] * 1.7, 5) - (.20 + .16 * (round(p[2] / .26) % 2)) * lane - .22 * (p[2] < .1); k = int(255 * clamp(k)); return '#%02x%02x%02x' % (k, k, k)
    mesh(V, [[k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1] for k in range(len(Zs) - 1) for i in range(n - 1)], paint('concrete', c_, 'earth'), 70)


@part
def tyre():                                                             # half of it is in the ground. It looks to +z
    n, prof = 9, [(.155, .07), (.20, .100), (.335, .092), (.375, .04), (.375, -.04), (.335, -.092), (.20, -.100), (.155, -.07)]; V = []; prof = [prof[i] for i in (0, 1, 2, 3, 4, 5, 6)]
    for i in range(n): a = lerp(-.16, PI + .16, i / (n - 1)); V += [(cos(a) * r, sin(a) * r, h) for r, h in prof]
    m = len(prof); mesh(V, [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k][::-1] for i in range(n - 1) for k in range(m)], M('plastic', '#ffffff', 'tyre'), 40)


# ------------------------------------------------------------------ the stand: steel frames with boards on them
STEP, RISE = .72, .40
@part
def frame():                                                            # from the side: z 0 is the middle of the lowest seat
    m = M('steel', '#ffffff', 'iron'); b = lambda y, z, h, d, rx=0, w=.05: box((w, h, d), (0, y, z), m, (rx, 0, 0), r=0); L = math.hypot(3 * STEP + .55, 3 * RISE + .1)
    for i in range(4): y = .42 + i * RISE; z = -i * STEP; b(y / 2 - .012, z - .12, y - .03, .05); b(y - .022, z - .02, .04, .40, 0, .056); b(.18 + i * RISE, z - .40, .04, .30, 0, .046); stud((.026, y - .03, z - .12), (1, 0, 0), .018, M('bare', '#8a8478')); stud((-.026, y - .03, z - .12), (-1, 0, 0), .018, M('bare', '#8a8478'))
    b(.032, -1.12, .05, 2.75, 0, .060); b(.80, -1.30, .05, L, math.degrees(math.atan2(RISE, STEP)), .04)
    box((.20, .03, .20), (0, .012, .18), M('concrete', '#a8a294'), r=0)
@part
def backpost():                                                         # behind a frame, it carries the rails
    box((.052, 2.56, .052), (0, 1.28, 0), M('steel', '#ffffff', 'iron'), r=0); box((.20, .03, .20), (0, .012, 0), M('concrete', '#a8a294'), r=0)
@part
def seat():                                                             # two boards side by side over half the stand, 5.7 m; 0 is their underside
    for i, z in enumerate((-.088, .088)): box((5.69, .045, .165), (0, .0225, z), M('wood', '#ffffff' if i else '#e2dccf', 'board'), (0, .12 * (i * 2 - 1), 0), r=0)
    for x in (-2.75, 1.05, 2.75):
        for z in (-.088, .088): stud((x, .0455, z), (0, 1, 0), .013, M('bare', '#77695a'), 5)
@part
def foot(): box((5.69, .035, .235), (0, .0175, 0), M('wood', '#ffffff', 'board'), r=0)
@part
def handrail():                                                         # behind the highest seat, between two frames (3.6 m)
    for y in (2.53, 2.12): pipe([(-1.8, y, 0), (1.8, y, 0)], .024, M('steel', '#ffffff', 'iron'), 5)


# ------------------------------------------------------------------ lamps, gate, pay box
@part
def post():                                                             # 4.4 m with a cap and a hook
    w = M('wood', '#ffffff', 'pole'); pipe([(0, -.3, 0), (0, 4.38, 0)], .075, w, 8); m = M('steel', '#ffffff', 'iron'); pipe([(0, 4.35, 0), (0, 4.42, 0)], .088, m, 8); pipe([(0, 4.28, .07), (0, 4.28, .12), (0, 4.34, .14)], .010, m, 4)
def socket(): pipe([(0, .002, 0), (0, -.060, 0)], .022, M('plastic', '#2a2622'), 5)
def globe(mat):
    n, pr = 6, [(.018, -.055), (.047, -.100), (.030, -.138)]; mesh([(cos(i / n * TAU) * r, y, sin(i / n * TAU) * r) for r, y in pr for i in range(n)], [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(2) for i in range(n)] + [[2 * n + i for i in range(n)]], mat, 80)
@part
def bulb(): socket(); globe(M('glow', '#ffffff', 'glow'))
@part
def bulbout(): socket(); globe(M('plain', '#5a5046'))


@part
def gatepost():                                                         # 4.9 m, squared timber on a shoe of steel, with a brace to the inside (+x)
    w = M('wood', '#ffffff', 'pole'); box((.18, 5.1, .18), (0, 2.35, 0), w, r=.012); m = M('steel', '#ffffff', 'iron'); box((.20, .42, .20), (0, .17, 0), m, r=0); box((.24, .05, .24), (0, 4.92, 0), m, r=0); a = math.degrees(math.atan2(1, 1)); box((1.0, .09, .07), (.42, 3.28, -.02), w, (0, 0, a), r=0)
    for y in (.08, .27): stud((0, y, .101), (0, 0, 1), .018, M('bare', '#8a8478'))
@part
def beam(): box((6.9, .18, .14), (0, 0, 0), M('wood', '#ffffff', 'pole'), r=.012)
@part
def board():                                                            # the name over the gate, 6.6 x .95, its face is .03 in front. 0: lower edge
    s = M('sheet', '#ffffff', 'rim'); W, H = 6.72, 1.07; box((W - .02, H - .03, .03), (0, .475, 0), s, r=0)
    for y, h in ((-.045, .05), (.995, .05)): box((W, h, .075), (0, y, .012), s, r=0)
    for x in (-3.335, 3.335): box((.05, H - .11, .073), (x, .475, .012), s, r=0)
    for x in (-2.2, 0, 2.2): box((.05, 1.0, .05), (x, .475, -.04), M('steel', '#ffffff', 'iron'), r=0)


@part
def paybox():                                                           # the counter. Its four posts and the roof are pieces of their own
    for i in range(9): p = 1.5 / 9; x = -.75 + (i + .5) * p; w = M('wood', '#ffffff' if i % 3 else '#e6ddd0', 'boards'); quads([([(x - p / 2 + .005, .07, s * .55), (x + p / 2 - .005, .07, s * .55), (x + p / 2 - .005, .957, s * .55), (x - p / 2 + .005, .957, s * .55)], (0, 0, s)) for s in (-1, 1)], w)
    for i in range(6): p = 1.1 / 6; z = -.55 + (i + .5) * p; quads([([(s * .75, .07, z - p / 2 + .005), (s * .75, .07, z + p / 2 - .005), (s * .75, .957, z + p / 2 - .005), (s * .75, .957, z - p / 2 + .005)], (s, 0, 0)) for s in (-1, 1)], M('wood', '#ffffff' if i % 2 else '#e6ddd0', 'boards'))
    box((1.47, .91, 1.07), (0, .50, 0), M('plain', '#2c221a'), r=0); box((1.54, .11, 1.14), (0, .045, 0), M('wood', '#ffffff', 'pole'), r=0)
    for s in (-1, 1):
        for q in (-1, 1): box((.06, .84, .06), (s * .735, .532, q * .535), M('wood', '#ffffff', 'pole'), r=0)
    for z in (-.44, 0, .44): box((1.72, .045, .43), (0, .979, z), M('wood', '#ffffff' if z else '#e2dccf', 'board'), r=.006)
@part
def boxpost(): box((.07, 2.20, .07), (0, 1.10, 0), M('wood', '#ffffff', 'pole'), r=0)      # from the ground through the counter to the roof
@part
def payroof():                                                          # corrugated, a little lower in front; lies on two battens
    m = M('sheet', '#ffffff', 'roof'); ribs(1.9, 1.6, .24, .026, mat=m, at_=(0, .038, 0), flat=True, back=True); [box((1.86, .04, .05), (0, .017, z), M('wood', '#ffffff', 'pole'), r=0) for z in (-.48, .48)]; box((1.92, .09, .02), (0, .02, .80), M('wood', '#ffffff', 'boards'), r=0)

run('crushring')
