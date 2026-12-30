import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *


# ------------------------------------------------------------------ helpers of this file
class right:
    """what is drawn inside as a left side lands on the right one. Names and slots are given as those of the right side"""
    def __enter__(s): s.n = {k: len(l) for k, l in BINS.items()}
    def __exit__(s, *a):
        for k, l in BINS.items():
            for i in range(s.n.get(k, 0), len(l)): P, N, C, U, I = l[i]; l[i] = (P * [-1, 1, 1], N * [-1, 1, 1], C, U, I[:, ::-1])


def bead(t): return .5 + .5 * cos(PI * clamp(t, -1, 1))                # a pressed rib across: 0 .. 1 .. 0
ROWS = (-1, -.5, 0, .5, 1)


def holed(f, A, B, holes, out, mat, r=.0045, deep=.03, back=None, sides_=(1, 1, 1, 1)):
    """pressed metal f(a, b) with openings. A, B: lines of the grid. holes: [((a0, a1, b0, b1), [(a, b), ...])], the box (its edges are lines of the grid) and the outline in it. All edges are rolled inwards"""
    e = 1e-3; q = lambda a, b: v3(f(clamp(a, A[0], A[-1]), clamp(b, B[0], B[-1]))); P = []; N = []; T = []; o = v3(out)
    def frame(a, b): du = unit(q(a + e, b) - q(a - e, b)); dv = unit(q(a, b + e) - q(a, b - e)); n = unit(np.cross(du, dv)); return q(a, b), (n if n.dot(o) >= 0 else -n), du, dv
    def add(p, n): P.append(p); N.append(n); return len(P) - 1
    def tri(i, j, k): c = np.cross(P[j] - P[i], P[k] - P[i]); T.append((i, j, k) if c.dot(N[i] + N[j] + N[k]) >= 0 else (i, k, j))
    def quad(a, b, c, d): tri(a, b, c); tri(a, c, d)
    rims = []; G_ = {}
    for j, b in enumerate(B):
        for i, a in enumerate(A):
            p, n, du, dv = frame(a, b); d = v3([0, 0, 0]); d = d + (du if i == len(A) - 1 else -du if i == 0 else 0) + (dv if j == len(B) - 1 else -dv if j == 0 else 0); k = 1.3 if i in (0, len(A) - 1) and j in (0, len(B) - 1) else 1; G_[i, j] = add(p - unit(d) * r * k, n) if np.any(d) else add(p, n); G_[i, j, 'd'] = unit(d) * k
    for j in range(len(B) - 1):
        for i in range(len(A) - 1):
            a, b = (A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2
            if not any(h[0] < a < h[1] and h[2] < b < h[3] for h, _ in holes): quad(G_[i, j], G_[i + 1, j], G_[i + 1, j + 1], G_[i, j + 1])
    na, nb = len(A), len(B); rims.append([(G_[i, j], G_[i, j, 'd']) for i, j in [(i, 0) for i in range(na)] + [(na - 1, j) for j in range(1, nb)] + [(i, nb - 1) for i in range(na - 2, -1, -1)] + [(0, j) for j in range(nb - 2, 0, -1)]])
    for (a0, a1, b0, b1), loop in holes:
        ca, cb = (a0 + a1) / 2, (b0 + b1) / 2; m = len(loop); inn = []; ou = []; at_ = []
        for i, (a, b) in enumerate(loop):
            p, n, *_ = frame(a, b); t = unit(q(*loop[(i + 1) % m]) - q(*loop[i - 1])); d = np.cross(n, t); d = d if d.dot(q(ca, cb) - p) > 0 else -d; inn.append(add(p - d * r, n)); at_.append((inn[-1], d)); x, y = a - ca, b - cb; k = min((a1 - ca) / max(abs(x), 1e-9), (b1 - cb) / max(abs(y), 1e-9)); u = (ca + x * k, cb + y * k); pp, nn, *_ = frame(*u); ou.append((add(pp, nn), u))
        for i in range(m):
            k = (i + 1) % m; (g0, u0), (g1, u1) = ou[i], ou[k]; quad(inn[i], g0, g1, inn[k])
            for c in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                on = lambda u: (abs(u[0] - c[0]) < 1e-6, abs(u[1] - c[1]) < 1e-6); s0, s1 = on(u0), on(u1)
                if (s0[0] and not s0[1] and s1[1] and not s1[0]) or (s0[1] and not s0[0] and s1[0] and not s1[1]): pp, nn, *_ = frame(*c); tri(g0, add(pp, nn), g1)
        rims.append(at_)
    faces = list(T); n0 = len(P)
    for rim in rims:
        prev = [i for i, _ in rim]; base = [P[i] + d * r for i, d in rim]; Ns = [N[i] for i, _ in rim]
        for k_, d_, a_ in ((sin(PI / 4) - 1, 1 - cos(PI / 4), PI / 4), (0, 1, PI / 2), (0, deep / r, PI / 2)):
            cur = [add(p + d * r * k_ - n * r * d_, unit(n * cos(a_) + d * sin(a_))) for p, (i, d), n in zip(base, rim, Ns)]
            for i in range(len(rim)): quad(prev[i], cur[i], cur[(i + 1) % len(rim)], prev[(i + 1) % len(rim)])
            prev = cur
    _raw_(P, N, T, mat)
    if back: Q = np.array(P[:n0]); M_ = np.array(N[:n0]); _raw_(Q - M_ * (deep - .001), -M_, [(a, c, b) for a, b, c in faces], back)


from car import _raw as _raw_


def pane(f, loop, out, name, d=.012, seal=.010, color='#c2d8d4', rim=None):
    """the glass of such an opening, d behind the sheet, in its rubber"""
    e = 1e-3; o = v3(out); nr = lambda a, b: (lambda n: n if n.dot(o) > 0 else -n)(unit(np.cross(v3(f(a + e, b)) - v3(f(a - e, b)), v3(f(a, b + e)) - v3(f(a, b - e))))); ca, cb = sum(a for a, _ in loop) / len(loop), sum(b for _, b in loop) / len(loop); m = len(loop); P = []; N = []; T = []
    for k in (1.0, .5):
        for a, b in loop: u = (lerp(ca, a, k), lerp(cb, b, k)); n = nr(*u); P.append(v3(f(*u)) - n * d); N.append(n)
    P.append(v3(f(ca, cb)) - nr(ca, cb) * d); N.append(nr(ca, cb))
    for i in range(m): j = (i + 1) % m; T += [(i, j, m + j), (i, m + j, m + i), (m + i, m + j, 2 * m)]
    if np.cross(P[1] - P[0], P[m + 1] - P[0]).dot(N[0]) < 0: T = [(a, c, b) for a, b, c in T]
    _raw_(P, N, T, M('glass', color, name)); E = [v3(f(a, b)) for a, b in loop]; Ns = [nr(a, b) for a, b in loop]; sweep(E, [(seal * a, seal * b) for a, b in ((-1.6, -.9), (.25, -.9), (.5, -.3), (.5, .3), (.25, .9), (-1.6, .9))], M('rubber', RUBBER) if rim is None else rim, out=lambda i, p: Ns[i], closed=True, sharp=60)


def nofloor(s, part='shell'):
    """takes the plain floor of cabin() out again: it would lie in the wheel houses"""
    for k, l in BINS.items():
        if k[0] == part: l[:] = [x for x in l if not (np.ptp(x[0][:, 1]) < .01 and s.floor - .04 < x[0][:, 1].mean() < s.floor + .02 and np.ptp(x[0][:, 2]) > 1)]


def floorpan(s, z0, z1, y, top, below, inset=.025, w=None):
    xi = s.c['track'] / 2 - .2; cut_ = sorted({z0, z1, *[z for az, ay, r in s.arches for z in (az - math.sqrt(max(0, r * r - (y - ay) ** 2)), az + math.sqrt(max(0, r * r - (y - ay) ** 2))) if z0 < z < z1]})
    for a, b in zip(cut_, cut_[1:]):
        m = (a + b) / 2; inside = any(abs(m - az) < r for az, _, r in s.arches); W = (lambda z: xi) if inside else (lambda z: (w or s.hw(z, y)) - inset); n = max(1, round((b - a) / .4))
        skin(lambda u, v: [(1 - 2 * u) * W(lerp(a, b, v)), y, lerp(a, b, v)], 6, n, (0, 1, 0), top); skin(lambda u, v: [(1 - 2 * u) * W(lerp(a, b, v)), y - .028, lerp(a, b, v)], 2, n, (0, -1, 0), below)


# ------------------------------------------------------------------ the car
@car
def pantry():
    """a baker's van of about 1972: a tall square box with pressed ribs, a short sloping nose with square eyes, grey plastic where others have chrome"""
    front = lambda z, y: s.corner * s.round_ * (1 - math.sqrt(max(0, 1 - clamp(1 - (z - s.zr) / s.corner) ** 2))) if z - s.zr < s.corner else 0      # only the nose has round corners, the back is square
    s = Form('pantry', corner=.10, round=.55, flare=.020, flareW=.10, swage=[(.80, .010, .13), (.44, .006, .08)], more=front, roofP=5, roofE=.86, bowR=0, roofR=.035, bowF=.05, tail=[[0, 1], [0, 0]], gutter=.10, bowG=.08, roll=2.6)
    c = s.c; H = s.H; zr = s.zr; yg = s.yg; d0 = s.doors['L'][0]; dB = s.doors['R'][1]; GREY, GREY2, INNER, WOOD = '#3a4043', '#4a5052', '#a9a793', '#8c7a5c'; P_ = M('plastic', GREY); W_ = lambda z, y: s.up(z, y) + .004
    ends(s, tail=False); underside(s); wipers(s, col='#2b2e30'); screen(s, 'windscreen', chrome=False); cabin(s, back=-2.38, wall=False, tunnel=False, carpet='#66645a', glove=-.50, mat=False); nofloor(s); floorpan(s, .38, s.zc + .045, s.floor, M('matte', '#66645a'), M('part', '#3f3732')); floorpan(s, -2.40, .38, s.floor, M('part', '#5b5348'), M('part', '#3f3732'))

    # ---- the lower sides, the box on top of them
    strip = lambda a, b: sweep([(s.hw(z, .565) + .002, .565, z) for z in span(a, b, max(1, round((b - a) / .25)))], [(-.006, -.030), (.006, -.028), (.013, -.018), (.014, .018), (.006, .028), (-.006, .030)], P_, sharp=30)
    BE = [1.335 + i * .125 for i in range(7)]; bw = .026
    def wall(name, z0, z1):
        """the side of the box, with ribs pressed into it"""
        e0, e1 = z0 + .10, z1 - .09; f = lambda z, y: (W_(z, y) + .010 * max(bead((y - b) / bw) for b in BE) * smooth(e0, e0 + .05, z) * (1 - smooth(e1 - .05, e1, z)), y, z)
        zs = sorted({z0, z0 + .03, *[e0 + k for k in (0, .012, .025, .038, .05)], *[e1 - k for k in (0, .012, .025, .038, .05)], z1 - .03, z1, *span(e0 + .05, e1 - .05, max(2, round((z1 - z0) / .42)))}); ys = sorted({1.165, 1.2, 1.26, *[b + k * bw for b in BE for k in ROWS], 2.17, yg + .006}); holed(f, zs, ys, [], (1, 0, 0), M('paint', '#ffffff', name), deep=.028, back=M('matte', INNER))
    inner = lambda z: sweep([(W_(z, y) - .050, y, z) for y in (s.belt - .04, yg)], round_rect(.030, .060, .010, 2), M('matte', shade(INNER, .92)))
    def side(n):
        z0q = dB['z0'] if n == 'R' else d0['z0']; flank(s, 'quarter' + n, zr, z0q, back=INNER, deep=.024); wall('wall' + n, zr + .002, z0q - .004); strip(zr + .02, -1.93); strip(-1.19, z0q - .012)
    def same():                                                        # what both sides share
        flank(s, 'fenderL', d0['z1'], s.zf); strip(1.99, s.zf - .03)
        for a in s.arches: arch(s, a, lining='#3a3632')
        rocker(s, s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s)
        # over the front door: a strip that slopes with the windscreen
        post(s, lambda y: d0['z0'] - .008, lambda y: s.zA(y) - .025, d0['top'] + .004, yg + .004, wide=.003); jamb(s, d0['z1'] + .035, w=.05); jamb(s, d0['z0'] - .035, w=.05); inner(d0['z0'] - .035)
    def ribs(n):
        # ribs of the box, seen from inside, and the wooden battens the shelves once stood on
        zs = (-2.02, -1.40, -.76, -.10) if n == 'L' else (-2.02, -1.40)
        for z in zs: sweep([(s.hw(z, y) - .042, y, z) for y in span(.72 if abs(z - s.arches[1][0]) < s.arches[1][2] else .42, s.belt - .06, 3)] + [(W_(z, y) - .048, y, z) for y in span(s.belt, yg - .01, 3)], [(.020, -.045), (.018, -.026), (-.016, -.022), (-.020, -.016), (-.020, .016), (-.016, .022), (.018, .026), (.020, .045)], M('matte', shade(INNER, .92)), sharp=30)
        for y in (.86, 1.40, 1.96):
            a, b = -2.36, (.38 if n == 'L' else -1.14); sweep([((s.hw(z, y) - .042 if y < s.belt else W_(z, y) - .052) - .024, y, z) for z in span(a, b, 3)], round_rect(.018, .075, .004, 1), M('matte', shade(WOOD, .9 + .2 * (y % .3))))
            for z in zs: cyl(.007, .006, ((s.hw(z, y) - .042 if y < s.belt else W_(z, y) - .052) - .034, y, z), M('metal', STEEL), 'x', seg=6)
    with half(): same()
    side('L'); ribs('L')
    with right(): side('R'); ribs('R')
    with right():                                                      # between front door and sliding door, the strip over the latter, its rails
        flank(s, 'midR', dB['z1'], d0['z0'], back=INNER, deep=.024); post(s, lambda y: dB['z1'] + .004, lambda y: d0['z0'] - .004, 1.165, d0['top'] + .010, wide=.003); post(s, lambda y: dB['z1'] + .004, lambda y: d0['z0'] - .004, d0['top'] + .010, yg + .004, wide=.0025)
        post(s, lambda y: dB['z0'] - .008, lambda y: dB['z1'] + .008, dB['top'] + .004, yg + .004, wide=.003); jamb(s, dB['z1'] + .045, w=.05); jamb(s, dB['z0'] - .035, w=.05); inner(dB['z1'] + .045); inner(dB['z0'] - .035)
        for y, z0, z1, X in ((1.085, zr + .05, dB['z0'] - .012, s.hw), (2.205, zr + .05, dB['z1'], W_)): sweep([(X(z, y) + .001, y, z) for z in span(z0, z1, 6)], [(-.004, -.020), (.016, -.020), (.018, -.012), (.008, -.008), (.008, .008), (.018, .012), (.016, .020), (-.004, .020)], M('metal', '#8d887c'), sharp=30)
        sweep([(s.hw(z, s.sill) - .02, s.sill + .035, z) for z in (dB['z0'] + .02, dB['z1'] - .02)], round_rect(.07, .016, .004, 1), M('metal', '#7f786c'))
    # ---- roof: long ribs, gutters, the lining of the cabin and bare bows behind it
    RB = [-.70, -.42, -.14, .14, .42, .70]; bwr = .045; U = sorted({-1, -.997, -.985, -.96, -.92, -.86, -.80, .80, .86, .92, .96, .985, .997, 1, *[round(b + k * bwr, 4) for b in RB for k in ROWS]})
    def top(a, b): p = s.roof(a, b); p[1] += .009 * max(bead((a - x) / bwr) for x in RB) * smooth(.05, .10, b) * (1 - smooth(.86, .91, b)); return p
    sheet(lambda u, v: top(u * 2 - 1, v), [(a + 1) / 2 for a in U], [0, .01, .04, .05, .063, .076, .088, .10, .25, .45, .65, .86, .872, .885, .898, .91, .95, .985, 1], lambda p: (p[0], 1, 0), M('paint', '#ffffff', 'roof'), r=.006, deep=.02)
    zl = lambda b: s.roof(0, b)[2]; bz = lambda z: (z - zl(0)) / (zl(1) - zl(0)); lin = lambda a, b, d=.026: (lambda p: [p[0], p[1] - d, p[2]])(s.roof(a * .972, b)); A = [-1, -.96, -.85, -.5, 0, .5, .85, .96, 1]
    skin(lambda u, v: lin(u * 2 - 1, lerp(bz(.40), .985, v)), [(a + 1) / 2 for a in A], 4, (0, -1, 0), M('matte', '#b8b6a6')); skin(lambda u, v: lin(u * 2 - 1, lerp(.01, bz(.40), v), .022), [(a + 1) / 2 for a in A], 6, (0, -1, 0), M('matte', INNER))
    for z in (-2.02, -1.40, -.76, -.10, .40): sweep([v3(lin(a, bz(z), .036)) for a in A], [(-.014, -.022), (.014, -.026), (.014, .026), (-.014, .022)], M('matte', shade(INNER, .92)), out=(0, 1, 0), sharp=30)
    with half(): sweep([(s.roof(1, b)[0] + .004, yg - .002, s.roof(1, b)[2]) for b in span(0, 1, 14)], [(-.008, -.006), (.014, -.006), (.018, .006), (.014, .008), (.010, .0), (-.008, .001)], PAINT(.96), sharp=50)
    with half(): tube([(.70, H + a, z) for z, a in ((-1.92, -.02), (-1.90, .030), (.62, .030), (.64, -.02))], .011, M('metal', STEEL), seg=8, res=3); [cyl(.009, .045, (.70, H + .006, z), M('part', IRON), seg=6) for z in (-1.1, -.2)]

    # ---- the back: corner posts, a strip over the door, a sill
    def corner(name):
        X = lambda y: s.hw(zr, y) if y < s.ys(zr) else s.edge(zr, clamp((y - s.ys(zr)) / s.drop))[0] if y < s.belt else W_(zr, y)
        def f(u, v):
            y = lerp(.31, yg + .004, v); x = X(y); r = .032
            if u < .5: return [lerp(.826, x - r, u * 2), y, -2.458]
            t = (u - .5) * PI; return [x - r + r * sin(t), y, -2.426 - r * cos(t)]
        n = [0, .25, .5, .6, .7, .8, .9, 1]; vs = sorted({(y - .31) / (yg + .004 - .31) for y in (.31, .6, .9, 1.13, 1.145, 1.16, 1.17, 1.1799, 1.185, 1.5, 1.9, yg + .004)}); sheet(f, n, vs, (.3, 0, -1), M('paint', '#ffffff', name), deep=.03, back=M('matte', INNER))
    corner('tail')
    with right(): corner('tail')
    sheet(lambda u, v: (lambda p: [p[0] * .995, lerp(2.256, max(2.262, p[1] - .004), v), -2.449])(s.roof(u * 2 - 1, 0)), [(a + 1) / 2 for a in A], 2, (0, 0, -1), M('paint', '#ffffff', 'tail'), deep=.03, r=.003, back=M('matte', INNER)); box((1.60, .045, .03), (0, 2.232, -2.405), M('matte', shade(INNER, .9)), r=.006)
    box((1.70, .075, .06), (0, .305, -2.425), PAINT(.9), r=.012, seg=2); sheet(lambda u, v: [(1 - 2 * u) * .81, .349, lerp(-2.45, -2.36, v)], 6, 2, (0, 1, 0), M('metal', '#8d877c'), deep=.02)
    with half(): box((.022, 1.86, .03), (.835, 1.30, -2.418), M('rubber', RUBBER), r=.005)                                                        # the seal the door closes on
    tail_lamp(s, [(k * .868, 1.0, .050, .30) for k in (1, -1)], z=-.036, rim=P_)

    # ---- the face: a black slot with grey blades between two square pods
    nx = lambda a, y, o=0.: v3(s.on('nose', a, y)) + v3([0, 0, o]); my, hh, ww = .775, .190, 1.06; R = round_rect(ww, hh, .030, 3)
    skin(lambda u, v: nx((u - .5) * ww * .98, my + (v - .5) * hh * .96, .004), 12, 3, (0, 0, 1), M('matte', '#0b0b0b')); sweep([nx(a, my + b, .005) for a, b in R], [(-.012, -.010), (.010, -.010), (.017, -.004), (.017, .005), (.010, .012), (-.012, .012)], P_, out=(0, 0, 1), closed=True, sharp=40)
    for i in range(4): y = my + (i - 1.5) * .042; sweep([nx(a, y, .012) for a in span(-.505, .505, 10)], [(-.008, .010), (-.006, .013), (.011, -.004), (.012, -.012), (.008, -.012), (-.008, .004)], M('plastic', GREY2), out=(0, 0, 1), sharp=30)
    for a in (-.27, 0, .27): sweep([nx(a, my + b, .009) for b in (-.09, 0, .09)], round_rect(.014, .014, .003, 1), P_, out=(0, 0, 1))
    pad((.20, .040, .016), nx(0, .945, .006), M('plastic', '#c8922f'), rot=(-14, 0, 0), r=.25, n=3); pad((.150, .010, .006), nx(0, .945, .0155), M('plastic', '#3a2c18'), rot=(-14, 0, 0), r=.2)      # an enamel badge
    lathe([(.034, -.002), (.046, .003), (.052, 0), (.053, -.012)], (s.hw(-.30, .9686) + .002, .9686, -.30), P_, 'x', seg=18)      # round the filler
    with half():
        x, y, z = s.S['lampL']['at']; q = s.on('nose', x, y); pad((.236, .216, .11), (x, y, q[2] - .022), P_, r=.16, n=4); box((.176, .156, .012), (x, y, q[2] + .034), M('matte', '#0d0d0d'), r=.004)      # the pod the lamp sits in
        for a in (.20, .34): sheet(lambda u, v, a=a: v3(s.on('nose', a - .05 + u * .10, .575 + v * .05)) + v3([0, 0, .002 + .012 * (1 - v)]), 2, 2, (0, .3, 1), PAINT(.97), r=.003, deep=.012)      # two scoops under the grille
        pad((.030, .055, .10), (s.hw(2.18, .86) + .004, .86, 2.18), M('plastic', '#c9782c'), r=.3, n=3); pad((.012, .066, .115), (s.hw(2.18, .86) + .002, .86, 2.18), P_, r=.2, n=2)      # side lights

    # ---- the load floor: boards on a dark sheet, a lashing rail each side, wheel boxes; what stands behind the driver
    xi = c['track'] / 2 - .2; az, ay, ar = s.arches[1]; dz = math.sqrt(ar * ar - (.42 - ay) ** 2) + .006; n = 11; bw_ = 1.60 / n
    for i in range(n):
        x = -.80 + (i + .5) * bw_; m = M('matte', shade(WOOD, .86 + .24 * ((i * 7 % 5) / 4)))
        for a, b in (((-2.36, .40),) if abs(x) + bw_ / 2 <= xi + .01 else ((-2.36, az - dz), (az + dz, .40))): sheet(lambda u, v: [x + (.5 - u) * (bw_ - .005), .42, lerp(a, b, v)], 1, [0, .33, .66, 1] if b - a > 1.6 else 1, (0, 1, 0), m, r=.0025, hem=False)
        if abs(x) - bw_ / 2 < xi < abs(x) + bw_ / 2 - .01: k = math.copysign(1, x); e0, e1 = k * (abs(x) - bw_ / 2 + .002), k * (xi - .006); skin(lambda u, v: [lerp(e0, e1, u), .42, lerp(az - dz, az + dz, v)], 1, 1, (0, 1, 0), m)      # a narrow one beside the wheel box
    for a, b in ((-2.36, az - dz), (az + dz, .40)): skin(lambda u, v: [(1 - 2 * u) * .80, .4155, lerp(a, b, v)], 1, 1, (0, 1, 0), M('matte', '#2a241c'))
    skin(lambda u, v: [(1 - 2 * u) * xi, .4155, lerp(az - dz, az + dz, v)], 1, 1, (0, 1, 0), M('matte', '#2a241c')); sheet(lambda u, v: [(1 - 2 * u) * .81, .335 + v * .088, .404], 1, 1, (0, 0, 1), M('metal', '#8d877c'), r=.003, deep=.02)
    with half():
        sheet(lambda u, v: [xi - .006, lerp(.42, ay + sin(PI * u) * ar, v) if sin(PI * u) * ar + ay > .42 else .42, az + cos(PI * u) * ar], 16, 1, (-1, 0, 0), M('matte', shade(INNER, .95)), hem=False)
        for a, b in ((-2.30, -2.0), (-1.12, .34)): sweep([(.70, .424, a), (.70, .424, b)], round_rect(.010, .035, .003, 1), M('metal', STEEL), out=(0, 1, 0))
        box((.42, .165, .40), (.48, .412, .73), M('part', '#3b3f40'), r=.012, seg=2); box((.36, .010, .34), (.48, .497, .73), M('part', IRON), r=.003)      # the box under the seat
    tube([(.12, .42, .36), (.12, 1.28, .36), (.18, 1.36, .36), (.78, 1.36, .36), (.835, 1.28, .36), (.835, .42, .36)], .016, M('part', '#5d6261'), seg=9, res=5); sheet(lambda u, v: [lerp(.135, .82, u), lerp(.46, 1.06, v), .362], [0, .1, .3, .5, .7, .9, 1], [0, .06, .5, .94, 1], (0, 0, -1), M('matte', '#8f8d7e'), deep=.008, back=M('matte', '#8f8d7e'))      # a half wall behind the driver
    for x in span(.24, .72, 4): rod((x, 1.06, .36), (x, 1.36, .36), .006, M('metal', STEEL), 6)
    for i in range(0, 5, 2):                                           # a rail with hooks for ladles
        z = -1.75 + i * .30; x = W_(z, 1.62) - .062; tube([(x + .008, 1.655, z), (x - .020, 1.65, z), (x - .032, 1.625, z), (x - .020, 1.605, z), (x - .006, 1.615, z)], .0042, M('metal', '#b8a56a'), seg=6, res=3)
    sweep([(W_(z, 1.655) - .052, 1.655, z) for z in (-1.92, -.44)], round_rect(.012, .040, .003, 1), M('matte', shade(WOOD, .8)))
    box((.10, .10, .012), (0, 2.27, -.60), M('plastic', '#d9d5c6'), rot=(90, 0, 0), r=.005, seg=2)                                                 # the lamp over the load

    # ---- parts
    door(s, 'doorL', handle='flap', chrome=False)
    with at('doorL'): strip(d0['z0'] + .012, 1.255)
    with right():
        door(s, 'doorBR', handle='flap', chrome=False, arm=False)
        with at('doorBR'):
            strip(dB['z0'] + .012, dB['z1'] - .012)
            for y, X in ((1.085, s.hw), (2.205 - .085, s.up)): box((.030, .034, .09), (X(dB['z0'], y) + .010, y, dB['z0'] + .05), M('part', IRON), r=.005)      # what runs in the rail
            pad((.040, .040, .26), (s.hw(dB['z1'], .95) - .085, .95, dB['z1'] - .30), P_, r=.4, n=3)
    lid(s, 'hood', crease=lambda q, w: .010 * math.exp(-((abs(q) - .52) / .11) ** 2) * smooth(0, .12, w) * (1 - smooth(.88, 1, w)))
    with at('trunk'):
        x0, y0, z0 = s.S['trunk']['at']; w, h, _ = s.S['trunk']['size']; w2 = w / 2 - .005; ya, yb = y0 - h / 2 + .005, y0 + h / 2 - .005; TB = [.62, .98, 1.10, 1.22, 1.34]; tb = .030
        f = lambda x, y: (x, y, -2.476 - .012 * (1 - (x / .82) ** 2) - .009 * max(bead((y - b) / tb) for b in TB) * smooth(.70, .65, abs(x)))
        LP = [(k * .378 + a, 1.885 + b) for k in (1,) for a, b in round_rect(.62, .40, .055, 4)]; LQ = [(-a, b) for a, b in reversed(LP)]; X_ = sorted({k * a for k in (1, -1) for a in (w2, w2 - .03, .73, .70, .69, .675, .66, .65, .45, .25, .04, 0)})
        holed(f, X_, sorted({ya, ya + .03, *[b + k * tb for b in TB for k in ROWS], .8, 1.44, 1.55, 1.66, 2.11, 2.17, yb - .03, yb}), [((.04, .73, 1.66, 2.11), LP), ((-.73, -.04, 1.66, 2.11), LQ)], (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.034, back=M('matte', '#a7a797'))
        for L in (LP, LQ): pane(f, L, (0, 0, -1), 'window')
        number_plate(s, 'PANTRY', y=.80, lift=.077); pad((.30, .055, .022), (0, 1.525, -2.492), P_, r=.3, n=3); pad((.24, .024, .034), (0, 1.532, -2.512), M('plastic', '#23272a'), r=.35, n=3); cyl(.010, .012, (.185, 1.525, -2.490), M('metal', CHROME), 'z', seg=10)
        with half():
            box((.10, .050, .026), (.58, yb - .034, -2.488), M('part', IRON), r=.005); cyl(.009, .11, (.58, yb - .006, -2.488), M('metal', '#7f786c'), 'x', seg=8); rod((w2 - .055, yb - .12, -2.425), (w2 - .055, 1.52, -2.425), .010, M('part', DARK), 8); rod((w2 - .055, 1.52, -2.425), (w2 - .055, 1.28, -2.425), .005, M('metal', STEEL), 6)
            box((.030, .10, .03), (.30, ya + .07, -2.43), M('metal', STEEL), r=.003)
        sheet(lambda u, v: [lerp(-.66, .66, u), lerp(.46, 1.44, v), -2.434], [0, .03, .25, .5, .75, .97, 1], [0, .04, .5, .96, 1], (0, 0, 1), M('matte', shade(WOOD, 1.05)), r=.004, deep=.006)      # a board on its inside
        for x in (-.62, -.22, .22, .62):
            for y in (.49, 1.41): cyl(.008, .005, (x, y, -2.432), M('metal', STEEL), 'z', seg=6)
    for q in ('bumperF', 'bumperB'):
        bw2, bh, bd = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; bar(s, q, [(bd * .08, -bh * .56), (bd * .40, -bh * .50), (bd * .47, -bh * .36), (bd * .48, -bh * .08), (bd * .38, bh * .0), (bd * .38, bh * .10), (bd * .46, bh * .18), (bd * .42, bh * .44), (bd * .08, bh * .52)], P_, wrap=.13)
        with at(q, half=True):
            box((.045, .06, .11), (bw2 * .27, y, z - e * bd * .10), M('part', IRON), r=.004); bolt((bw2 * .27, y + .006, z + e * (bd * .39)), M('metal', STEEL), .011, 'z')
        if e < 0:
            with at(q): box((.92, .012, .10), (0, y + bh * .53, z - .015), M('part', '#6a7072'), r=.004); [box((.86, .004, .008), (0, y + bh * .57, z - .045 + i * .022), M('part', '#4a5052'), r=.001) for i in range(4)]
    # the lamp: a square lens with a chequered pattern and an amber strip towards the outside
    x, y, z = s.S['lampL']['at']; lw, lh = .186, .166
    with at('lampL'):
        pad((lw, lh, .085), (x, y, z - .022), M('plastic', '#2b2f31'), r=.16, n=4); box((lw * .90, lh * .84, .006), (x, y, z + .020), M('metal', '#cfd3cf'), r=.002); lathe([(.001, .024), (.030, .026), (.052, .033), (.056, .026)], (x - .022, y, z), M('metal', '#e2e4dd'), 'z', seg=18); ball(.012, (x - .022, y, z + .030), M('matte', '#efe6c8'), seg=8)
        sweep([(x + a, y + b, z + .024) for a, b in round_rect(lw * .95, lh * .92, .016, 3)], round_rect(.018, .012, .004, 1), M('plastic', GREY2), out=(0, 0, 1), closed=True); box((lw * .20, lh * .82, .012), (x + lw * .355, y, z + .027), M('plastic', '#c9782c'), r=.003); box((lw * .66, lh * .80, .002), (x - lw * .11, y, z + .0345), M('glow', '#fff1c9', 'glow'), r=0)
        skin(lambda u, v: [x - lw * .455 + u * lw * .705, y + (v - .5) * lh * .84, z + .037 + .004 * sin(u * PI) * sin(v * PI)], 5, 4, (0, 0, 1), M('glass', '#c2d8d4', 'lens'))
        for i in range(1, 8): box((.0016, lh * .80, .0016), (x - lw * .455 + i * lw * .705 / 8, y, z + .0405), M('glass', '#e6efec', 'lens'), r=0)
        cyl(.014, .05, (x, y, z - .075), M('part', '#2b2725'), 'z', seg=8)
    mirror(s, 'box', '#34383a'); seat(s, 'seatL', 'bucket', '#55606b', '#c0763a', 5, head=True, piping=False)


run()
