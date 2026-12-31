import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oldies import *
from car import _raw, _mud


# ------------------------------------------------------------------ helpers of this file
class right:
    """what is drawn inside as a left side lands on the right one. Names and slots are given as those of the right side"""
    def __enter__(s): s.n = {k: len(l) for k, l in BINS.items()}
    def __exit__(s, *a):
        for k, l in BINS.items():
            for i in range(s.n.get(k, 0), len(l)): P, N, C, U, I = l[i]; l[i] = (P * [-1, 1, 1], N * [-1, 1, 1], C, U, I[:, ::-1])


def bead(t): return .5 + .5 * cos(PI * clamp(t, -1, 1))                # a pressed rib across: 0 .. 1 .. 0
def fld(t, a, b, r=.03): return smooth(a, a + r, t) * (1 - smooth(b - r, b, t))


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
    _raw(P, N, T, mat)
    if back: Q = np.array(P[:n0]); M_ = np.array(N[:n0]); _raw(Q - M_ * (deep - .001), -M_, [(a, c, b) for a, b, c in faces], back)


def treadplate(f, nu, nv, mat, l=.026, w=.0075, h=.0022):
    """raised grains, crosswise in turns, on f(u, v): the sheet one stands on"""
    V = []; N = []; I = []
    for i in range(nu):
        for j in range(nv):
            u, v = (i + .5) / nu, (j + .5) / nv; e = 1e-3; p = v3(f(u, v)); du, dv = unit(v3(f(u + e, v)) - v3(f(u - e, v))), unit(v3(f(u, v + e)) - v3(f(u, v - e))); n = unit(np.cross(du, dv)); n = n if n[1] > 0 else -n; k = 1 if (i + j) % 2 else -1; t = unit(du + dv * k); s = unit(np.cross(n, t)); o = len(V)
            V += [p - t * l / 2, p + s * w / 2, p + t * l / 2, p - s * w / 2, p + n * h]; N += [unit(n - t * .3), unit(n + s * .5), unit(n + t * .3), unit(n - s * .5), n]; I += [o, o + 1, o + 4, o + 1, o + 2, o + 4, o + 2, o + 3, o + 4, o + 3, o, o + 4]
    T_ = np.array(I).reshape(-1, 3); A, B = np.array(V), np.array(N); c = np.cross(A[T_[:, 1]] - A[T_[:, 0]], A[T_[:, 2]] - A[T_[:, 0]]); bad = (c * B[T_[:, 0]]).sum(1) < 0; T_[bad] = T_[bad][:, ::-1]; _raw(A, B, T_, mat)
def slot_(ca, cb, w, h, n=6):
    """an opening with round ends, for holed()"""
    r = min(w, h) / 2; return (ca - w / 2 - .004, ca + w / 2 + .004, cb - h / 2 - .004, cb + h / 2 + .004), [(ca + a, cb + b) for a, b in round_rect(w, h, r * .999, n)]
def coil(p, r, h, n, mat, wire=.006): return tube([(p[0] + r * cos(t * TAU * n), p[1] + t * h, p[2] + r * sin(t * TAU * n)) for t in span(0, 1, n * 9)], wire, mat, seg=6, res=1)
def label(txt, T, size=.010, col='#17150f', ground='#d9d0b4', pad_=1.0):
    """a small enamelled plate with words on it"""
    w, h = len(txt) * size * .66 * pad_ + size, size * 1.9; cup(T, round_rect(w, h, h * .2, 2), [(1, -.001), (1, .0012), (.98, .0016), (.02, .0016)], M('matte', ground)); letters(txt, size, frame(T(0, 0, .0017), axes_(T)[2], axes_(T)[1]), M('matte', col), deep=.0003, fat=.0001)


# ------------------------------------------------------------------ the car
TAN, CREAM, GREEN = '#a9683a', '#e8dcbc', '#3f5a48'


@car
def grub():
    """a field crawler of about 1965 on six fat wheels: a steel tub between two long mudguards, the engine in the open behind a pressed radiator shell, a winch at the nose, a drop-side deck, and over the two seats a hoop with a striped awning"""
    s = Form('grub', tail=[[0, 1], [0, 0]]); s.on = lambda end, x, y: [x, y, -1.773]; underside(s); running(s); guards(s); tub(s); front(s); deck(s); awning(s); radio_box(s); bonnet(s); ends_g(s); driver(s); mate(s)


IR_ = lambda: M('part', '#54483f')
DK_ = lambda: M('part', '#2c2825')
ST_ = lambda: M('metal', '#a39c8e')
BL_ = lambda: M('plastic', '#25211e')
TOP = lambda z: 1.0 - .16 * smooth(1.32, 1.72, abs(z)) ** 1.6          # the upper side of the mudguards


def running(s):
    """the frame: two channels with holes in them, struts to the mudguards, cross pieces, steps, the fuel tank"""
    IR, DK, ST = IR_(), DK_(), ST_()
    with half():
        sweep([(.50, .600, z) for z in (-1.74, 1.735)], [(-.040, -.066), (.046, -.066), (.046, -.052), (-.026, -.052), (-.026, .052), (.046, .052), (.046, .066), (-.040, .066)], IR, out=(1, 0, 0), sharp=30)
        for i in range(17): z = lerp(-1.55, 1.55, i / 16); T = frame((.474, .600, z), (1, 0, 0)); cup(T, circle(.026 if i % 2 else .017, 14), [(1.18, 0), (1.10, .005), (1.0, .0022), (.02, .0022)], M('matte', '#171310'))
        for z in (-1.55, .61, 1.50):
            y1 = TOP(z) - .002 - .5 * max(0, abs(z) - 1.45) * .3; sweep([(.53, .64, z), (.60, .80, z), (.70, y1 - .022, z)], [(-.018, -.022), (.018, -.022), (.018, -.014), (-.010, -.014), (-.010, .022), (-.018, .022)], IR, out=(1, .4, 0), sharp=30); box((.14, .010, .05), (.72, y1 - .014, z), IR, rot=(0 if abs(z) < 1 else 16 if z > 0 else -16, 0, 0), r=.002)
            for e in (-.032, .032): bolt((.528, .669, z + e), ST, .008)
        for z in (-1.45, -1.05): sweep([(.50, .665, z), (.50, .925, z)], round_rect(.05, .05, .008, 1), IR); [bolt((.530, .72 + k * .14, z), ST, .008, 'x') for k in (0, 1)]
        # a step between the first two wheels, hung on two chains of links, with a tread of open teeth
        for z in (.545, .675): sweep([(.9655, .925, z), (.9655, .70, z), (.957, .409, z)], round_rect(.007, .026, .002, 1), IR)
        sheet(lambda u, v: [lerp(.80, .975, u), .432, lerp(.525, .695, v)], 2, 2, (0, 1, 0), ST, r=.004, deep=.022, back=IR); treadplate(lambda u, v: [lerp(.808, .968, u), .4322, lerp(.535, .685, v)], 6, 6, ST, l=.022)
    box((1.04, .15, .055), (0, .620, 1.735), IR, r=.010, seg=2); box((1.04, .13, .05), (0, .610, -1.735), IR, r=.010, seg=2)
    for z in (-1.45, -1.05): box((1.28, .045, .06), (0, .915, z), IR, r=.006)
    for k in (1, -1): [bolt((k * x, y, 1.765), ST, .011, 'z') for x in (.40, .46) for y in (.585, .655)]
    # brake pipes and a loom along the left channel, clipped down
    [tube([(.44 - i * .014, .672, 1.60), (.44 - i * .014, .672, .8), (.44 - i * .014, .672, -.7), (.44 - i * .014, .672, -1.60)], .0042, M('metal', '#b0763f'), seg=6, res=1) for i in range(2)]; [box((.050, .008, .016), (.433, .678, z), ST, r=.001) for z in span(-1.4, 1.4, 7)]
    # the fuel tank hangs under the left mudguard, in two straps with bolts
    pad((.115, .22, .44), (.590, .845, -.60), M('part', '#6a5f56'), r=.25, n=3); lathe([(.030, .03), (.034, .010), (.052, .004), (.055, -.004)], (.628, 1.012, -.48), BL_(), rot=(0, 0, -20), seg=20)
    for z in (-.72, -.48): sweep([(.590 + a, .845 + b, z) for a, b in round_rect(.121, .226, .03, 2)], round_rect(.003, .022, .001, 1), ST, out=lambda i, p: (p[0] - .59, p[1] - .845, 0), closed=True); bolt((.590, .728, z), ST, .008)


def guards(s):
    """mudguards: one long pressing a side with a wired edge, a bead along it and a deeper apron between the wheels. The right one makes room for the second seat"""
    IR, DK, ST, BL = IR_(), DK_(), ST_(), BL_(); GP = M('part', '#8a8479')
    def guard(right_):
        def x0(z): return .675 if z < -.835 else (.862 if right_ and z < -.325 else .507)
        cut_ = [-.842, -.828] + ([-.332, -.318] if right_ else []); xi = lambda z: next((lerp(x0(a), x0(b), (z - a) / (b - a)) for a, b in zip(cut_[::2], cut_[1::2]) if a < z < b), x0(z)); deep = lambda z: .035 + .075 * math.exp(-((abs(z) - .61) / .17) ** 2)
        def f(z, t):
            y = TOP(z)
            if t <= .46: x = lerp(xi(z), .957, t / .46); return (x, y + .016 * (1 - ((x - .74) / .235) ** 2) + .008 * bead((x - .915) / .020), z)
            if t <= .50: a = (t - .46) / .04 * PI / 2; return (.957 + .026 * sin(a), y + .0025 - .026 * (1 - cos(a)), z)
            return (.983 + .004 * (t - .5) / .1, y - .0235 - deep(z) * (t - .5) / .1, z)
        Z = sorted({-1.72, 1.70, *cut_, *[z for z in span(-1.30, 1.30, 18) if min(abs(z - c) for c in cut_) > .02], *[k * a for k in (1, -1) for a in (.52, .61, .70, 1.36, 1.42, 1.48, 1.54, 1.60, 1.65, 1.685)]}); holed(f, Z, [0, .03, .12, .26, .36, .395, .418, .44, .46, .473, .487, .50, .55, .60], [], (.35, 1, 0), M('paint', _mud(s, .12), 'fenderR' if right_ else 'fenderL'), deep=.014, back=M('matte', PRIMER))
        tube([v3(f(z, .60)) - v3([.003, .002, 0]) for z in Z], .0075, PAINT(.94, 'fenderR' if right_ else 'fenderL'), seg=8, res=1)
        # a sheet with grains to stand on, bent to the mudguard, with countersunk screws
        za, zb = (-.285, .335) if right_ else (-.23, .50); on = lambda x, z, o=0.: v3([x, TOP(z) + .016 * (1 - ((x - .74) / .235) ** 2) + o, z]); g_ = lambda u, v: on(lerp(.885, .535, u), lerp(za, zb, v), .0045); sheet(g_, [0, .2, .4, .6, .8, 1], 2, (0, 1, 0), GP, r=.002, deep=.005); n_ = round((zb - za) / .036); treadplate(lambda u, v: g_(lerp(.03, .97, u), lerp(.02, .98, v)), 9, n_, M('part', '#a39a86'), l=.030, w=.010, h=.0032); [screw(frame(v3(g_(u, v)), (0, 1, 0), (0, 0, 1)), .006, ST) for u in (.045, .955) for v in (.03, .5, .97)]
        # rubber along the edge towards the deck, a small lamp at the tip, a rubber lip behind the last wheel
        z = 1.565; p = v3(f(z, .30)); T = frame(p + v3([0, .052, 0]), (0, 0, 1)); cyl(.011, .05, p + v3([0, .022, 0]), DK, seg=10); lathe([(.028, .020), (.031, .012), (.031, -.006), (.024, -.034), (.012, -.054), (.001, -.060)], p + v3([0, .052, 0]), CR(), 'z', seg=20, smooth_=60); lens(T, circle(.027, 18), .015, M('plastic', '#c98330'), 3, base=.018, glow=('#ffb040', 'glow:front')); cup(frame(p, (0, 1, .25), (0, 0, 1)), circle(.024, 14), [(1.05, -.006), (1, .004), (.8, .007), (.02, .0075)], M('rubber', RUBBER))
        sheet(lambda u, v: [lerp(.968, .69, u), lerp(.845, .705, v), -1.722 - .006 * v], 1, [0, .5, 1], (0, 0, -1), M('rubber', '#2b2724'), r=.003, deep=.008, back=M('rubber', '#2b2724')); trim([(.965, .838, -1.7255), (.69, .838, -1.7255)], (0, 0, -1), .022, .004, ST); [bolt((x, .838, -1.731), ST, .007, 'z') for x in (.73, .83, .93)]
    guard(False)
    with right(): guard(True)
    toolbox(); spade()


def toolbox():
    """a tin chest on the left mudguard: rolled edges, a lid with pressed ribs, two catches and a lock"""
    x0, x1, z0, z1 = .708, .940, -1.42, -.98; y0, y1 = 1.018, 1.140; xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; T_ = PAINT(.93, 'fenderL'); ST = ST_(); O = round_rect(x1 - x0, z1 - z0, .018, 4); O = O + O[:1]; n = len(O) - 1; q = lambda u, k=1.: v3([xm, 0, zm]) + v3([(a := (lambda i, t: (lerp(O[i][0], O[i + 1][0], t), lerp(O[i][1], O[i + 1][1], t)))(min(int(u * n), n - 1), u * n - min(int(u * n), n - 1)))[0] * k, 0, a[1] * k])
    out = lambda p: (p[0] - xm, 0, p[2] - zm); sheet(lambda u, v: q(u) + v3([0, lerp(y0, y1, v), 0]), n, [0, .1, .9, 1], out, T_, hem=False); skin(lambda u, v: q(u, 1.012) + v3([0, lerp(y1 - .022, y1 + .010, v), 0]), n, 1, out, T_)
    lid = lambda u, v: [xm + (u - .5) * (x1 - x0) * 1.012, y1 + .010 + .012 * (1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * v - 1) ** 10) + .004 * max(bead((abs(2 * u - 1) - .5) / .14), 0) * fld(v, .06, .94, .05), lerp(z0 - .0025, z1 + .0025, v)]; sheet(lid, [0, .03, .10, .18, .215, .25, .285, .32, .5, .68, .715, .75, .785, .82, .90, .97, 1], [0, .015, .05, .08, .11, .5, .89, .92, .95, .985, 1], (0, 1, 0), T_, r=.004, deep=.006)
    for z in (z0 + .09, z1 - .09): T = frame((x1 + .003, y1 - .010, z), (1, 0, 0)); cup(T, round_rect(.034, .060, .005, 2), [(1, -.002), (1, .003), (.9, .005), (.02, .005)], ST); sweep([T(0, .018, .005), T(0, .010, .013), T(0, -.018, .011), T(0, -.030, .017)], round_rect(.0035, .020, .001, 1), ST, out=axes_(T)[2])
    T = frame((x1 + .001, y1 - .034, zm), (1, 0, 0)); cup(T, circle(.012, 14), [(1.1, 0), (1, .004), (.7, .006), (.02, .006)], CR()); label('TOOLS', frame((x1 + .0005, y0 + .042, zm), (1, 0, 0)), .018)
    for z in (z0 + .06, z1 - .06): box((.20, .014, .030), (xm, 1.0135, z), DK_(), r=.002)
    for z in (z0 + .08, z1 - .08): hinge((x0 - .002, y1 + .008, z), (0, 0, 1), ST, .06, .006)
def spade():
    """a spade and a crowbar strapped to the right mudguard"""
    ST = M('metal', '#8d857a'); W = M('wood', grain('#8f6237', '#c0925a')); y = 1.050; x = -.800
    tube([(x, y, -1.70), (x, y + .003, -1.40), (x, y, -1.13)], .0165, W, seg=10, res=4); tube([(x - .055, y, -1.745), (x - .045, y, -1.720), (x, y, -1.695), (x + .045, y, -1.720), (x + .055, y, -1.745)], .010, W, seg=8, res=4); rod((x - .060, y, -1.750), (x + .060, y, -1.750), .0135, W, 10); lathe([(.0185, -.09), (.0195, 0), (.024, .06), (.012, .10)], (x, y, -1.115), ST, 'z', seg=12)
    sheet(lambda u, v: (lambda a, b: [x + a * (.088 - .030 * smooth(.72, 1, b)), y - .010 + .020 * a * a * (1 - .4 * b) - .008 * b, lerp(-1.055, -.862, b) - .018 * a * a * smooth(.7, 1, b)])(1 - 2 * u, v), [0, .1, .3, .5, .7, .9, 1], [0, .1, .4, .72, .86, 1], (0, 1, 0), ST, r=.0015, deep=.003, back=ST)
    b = x - .093; tube([(b, y - .012, -1.62), (b, y - .012, -1.2), (b, y - .012, -.95), (b, y - .002, -.90), (b, y + .012, -.875)], .0095, M('part', '#8a322a'), seg=6, res=2)
    for z in (-1.44, -1.20):
        yy = TOP(z) + .010; box((.20, .010, .030), (x - .035, yy + .004, z), DK_(), r=.002); box((.030, max(.01, y - .018 - yy), .026), (x, (y - .016 + yy) / 2, z), DK_(), r=.002); sweep([(x + .022, yy + .008, z), (x + .021, y + .004, z), (x + .010, y + .0195, z), (x - .010, y + .0195, z), (x - .021, y + .004, z), (x - .040, y - .006, z), (b + .012, y + .001, z), (b - .010, y + .001, z), (b - .014, y - .014, z), (b - .014, yy + .008, z)], round_rect(.003, .022, .001, 1), M('leather', '#5b3620'), out=lambda i, p: (p[0] - (x - .03), p[1] - y + .02, 0)); box((.012, .010, .028), (x + .024, y - .006, z), ST_(), r=.002)


def tub(s):
    """where the driver sits: floor with ribs and a mat, sides with a pressed field, the wall towards the engine with the cowl of the dials and the switches"""
    fl = s.floor; IR, DK, ST, BL = IR_(), DK_(), ST_(), BL_()
    skin(lambda u, v: [(1 - 2 * u) * .50, fl, lerp(-.64, .60, v)], 4, 5, (0, 1, 0), M('part', '#8a8378')); skin(lambda u, v: [(1 - 2 * u) * .50, fl - .022, lerp(-.64, .60, v)], 1, 2, (0, -1, 0), DK)
    treadplate(lambda u, v: [lerp(.47, -.47, u), fl + .0002, lerp(-.60, .10, v)], 22, 17, M('part', '#99917f'), l=.030, w=.009); heelpad(0, fl + .0005, .30, w=.60, d=.36, bars=9); trim([(x, fl + .001, .105) for x in (.44, -.44)], (0, 1, 0), .020, .005, ST); [screw(frame((x, fl + .004, .105), (0, 1, 0), (0, 0, 1)), .005) for x in (.41, .2, 0, -.2, -.41)]
    for x in (.36, -.36): T = frame((x, fl, -.50), (0, 1, 0), (0, 0, 1)); cup(T, circle(.022, 14), [(1.2, 0), (1.1, .003), (1, .0018), (.02, .0018)], M('matte', '#120f0d'))
    def wall(z0, z1): Zs = sorted({z0, z1, z0 + .05, z0 + .065, z0 + .08, z1 - .05, z1 - .065, z1 - .08, (z0 + z1) / 2}); Ys = [.625, .69, .705, .72, .82, .90, .915, .93, .995]; holed(lambda z, y: (.503 - .012 * fld(z, z0 + .05, z1 - .05) * fld(y, .69, .93), y, z), Zs, Ys, [], (1, 0, 0), PAINT(), deep=.016, back=PAINT(.92))
    wall(-.635, .615)
    with right(): wall(-.322, .615)
    xe = -.285                                                         # behind the second seat the wall steps back
    sheet(lambda u, v: [lerp(.497, xe, u), lerp(.625, .93, v), -.640], [0, .1, .5, .9, 1], 2, (0, 0, -1), PAINT(), deep=.018, back=PAINT(.92)); sweep([(.485, .932, -.632), (xe, .932, -.632)], round_rect(.020, .024, .008, 2), BL, out=(0, 1, 0))
    g_ = lambda u, v: [lerp(.622, xe - .004, u), .938 + .0 * v, lerp(-.836, -.646, v)]; GP = M('part', '#8a8479'); sheet(g_, 2, 1, (0, 1, 0), GP, r=.003, deep=.012, back=IR); treadplate(lambda u, v: g_(lerp(.02, .98, u), lerp(.08, .92, v)), 22, 4, M('part', '#99917f'), l=.030, w=.009, h=.0028); [screw(frame((x, .938, z), (0, 1, 0), (0, 0, 1)), .006, ST) for x in (.60, .16, -.26) for z in (-.825, -.657)]
    # the box the second seat lies in
    with right():
        P2 = PAINT(.95); bk = M('matte', PRIMER); X0, X1, Z0, Z1, YB = -xe, .852, -.812, -.338, .760
        skin(lambda u, v: [lerp(X1, X0, u), YB, lerp(Z0, Z1, v)], 2, 1, (0, 1, 0), P2); skin(lambda u, v: [lerp(X1, X0, u), YB - .012, lerp(Z0, Z1, v)], 1, 1, (0, -1, 0), bk); sheet(lambda u, v: [lerp(X0, .500, u), lerp(fl + .002, YB + .012, v), Z1], 2, 2, (0, 0, 1), P2, deep=.014, r=.004); sheet(lambda u, v: [X0, lerp(.70, .985, v), lerp(-.640, Z0, u)], 2, 2, (-1, 0, 0), P2, deep=.016, r=.005, back=P2); skin(lambda u, v: [X0, lerp(fl, YB, v), lerp(-.640, Z1, u)], 1, 1, (-1, 0, 0), P2)
        sheet(lambda u, v: [lerp(X1 + .008, X0 - .010, u), lerp(YB, .992, v), Z0 - .004], 3, 2, (0, 0, 1), P2, deep=.014, r=.005, back=bk)
        sheet(lambda u, v: [lerp(X1 + .008, .505, u), lerp(YB, 1.0, v), Z1], 2, 2, (0, 0, -1), P2, deep=.010, r=.003, back=bk)
        sheet(lambda u, v: [X1 + .0145, lerp(YB, .998, v), lerp(Z0, Z1, u)], 2, 2, (-1, 0, 0), P2, deep=.008, r=.003, back=bk)
    # the wall in front of the driver
    wB = lambda y: .497 - .185 * smooth(1.0, 1.10, y) - .035 * max(0, (y - 1.31) / .062) ** 2.5; vs = [.625, .80, .98, 1.0, 1.02, 1.05, 1.08, 1.10, 1.20, 1.31, 1.33, 1.35, 1.372]; U = [0, .04, .2, .5, .8, .96, 1]
    sheet(lambda u, v: (lambda y: [(1 - 2 * u) * wB(y), y, .600 - .010 * smooth(1.05, 1.2, y)])(lerp(.625, 1.372, v)), U, [(y - .625) / .747 for y in vs], (0, 0, -1), PAINT(.96), deep=.045, back=M('part', '#4a413a'))
    with half():
        for y, x in ((.70, .46), (.94, .46), (1.16, .285)): bolt((x, y, .597), ST, .009, 'z')
    cowl(s)
    # the panel with switches, turned up a little
    T = frame((0, 1.075, .566), (0, .22, -1)); e = axes_(T)[2]; sheet(lambda u, v: T((u - .5) * .60, (v - .5) * .105, .004), [0, .04, .5, .96, 1], [0, .15, .85, 1], e, M('part', '#7f7a70'), r=.006, deep=.040)
    for i, (w, x) in enumerate((('LAMPS', .235), ('HORN', .165), ('FAN', .095), ('START', -.245))):
        J = frame(T(-x, .010, .004), e); cup(J, circle(.0135, 6), [(1, 0), (.96, .004), (.6, .005)], CR()); label(w, frame(T(-x, -.030, .0045), e), .0095)
        if w == 'START': cup(J, circle(.020, 20), [(1.1, 0), (1.05, .012), (.92, .013), (.86, .006), (.84, .010), (.6, .014), (.02, .015)], M('plastic', '#a8302a'))
        else: ball(.0055, J(0, .001, .007), CR(), seg=8); rod(J(0, 0, .006), J(0, .012 * (-1) ** i, .026), .0036, CR(), 7); ball(.0048, J(0, .012 * (-1) ** i, .027), CR(), seg=8)
    for x, c in ((-.100, '#b98a2c'), (-.140, '#2f6a44'), (-.180, '#9a2c24')): J = frame(T(-x, .014, .004), e); cup(J, circle(.0100, 14), [(1.15, 0), (1.05, .004), (.95, .004)], CR()); cup(J, circle(.0095, 14), [(1, .003), (.8, .008), (.02, .010)], M('plastic', c))
    [screw(frame(T(a, b, .004), e), .0045) for a in (-.285, .285) for b in (-.038, .038)]
    loom([(-.40, .66, .586), (-.40, .86, .582), (-.33, .98, .578), (-.24, 1.030, .578)], r=.010, bands=5, clips=[((-.40, .76, .583), (-.40, .76, .600)), ((-.37, .92, .580), (-.37, .92, .600))]); tube([(.36, 1.03, .578), (.42, .96, .584), (.445, .80, .586), (.445, .66, .586)], .007, BL, seg=7, res=4)
    T = frame((0, .876, .594), (0, .45, -1)); cup(T, oval(.095, .115, 2.4, 22), [(1.05, -.012), (1, .004), (.80, .006), (.62, .018), (.50, .020), (.47, .012)], M('rubber', RUBBER))        # a boot round the steering column
    label('GRUB  SIX WHEEL CRAWLER', frame((.26, .945, .5995), (0, 0, -1)), .0125); label('ONE SITS, ONE HOLDS ON', frame((-.17, .945, .5995), (0, 0, -1)), .0125, col='#efe4c6', ground='#8a2c24')
    # sides: a stuffed pad for the right knee, a canvas pocket with tools, a bottle against fire, bows to hold on to
    f = lambda u, v: [-.4742 + .016 * max(0, 1 - abs(2 * u - 1) ** 6) ** .5 * max(0, 1 - abs(2 * v - 1) ** 6) ** .5 * (1 - .32 * math.exp(-((((u * 5 + .5) % 1) - .5) / .10) ** 2)), lerp(.810, .965, v), lerp(-.24, .54, u)]; skin(f, sorted({0, .01, .03, .97, .99, 1, *[i / 5 + k for i in range(1, 5) for k in (-.05, -.02, 0, .02, .05)]}), [0, .03, .1, .3, .7, .9, .97, 1], (1, 0, 0), M('leather', TAN))
    pk = lambda u, v: [-.4742 + .001 + .030 * v ** 1.5 * (1 - abs(2 * u - 1) ** 4), lerp(.660, .785, v), lerp(.16, .46, u)]; C_ = M('cloth', '#8d8566'); sheet(pk, [0, .06, .2, .5, .8, .94, 1], [0, .15, .5, .85, 1], (1, 0, 0), C_, r=.002, deep=.004, back=M('cloth', '#6f684f')); piping([pk(u, 1) for u in span(0, 1, 10)], M('leather', TAN), .0045); stitches([v3(pk(.5, v)) + v3([.0008, 0, 0]) for v in span(.02, .95, 6)], (1, 0, 0), CREAM)
    for z, c, h in ((.24, '#a8322a', .10), (.30, '#c9a23a', .075), (.39, '#a8322a', .09)): rod((-.462, .72, z), (-.460, .785 + h * .35, z + .004), .0042, ST, 6); lathe([(.001, .05), (.010, .046), (.0115, .03), (.008, .006), (.010, 0), (.001, -.002)], (-.460, .785 + h * .3, z + .004), M('plastic', c), seg=10)
    b = (.435, 0, -.44); lathe([(.001, .268), (.012, .266), (.013, .245), (.030, .232), (.046, .206), (.047, .012), (.040, .001), (.001, 0)], (b[0], fl + .004, b[2]), M('plastic', '#a92c22'), seg=22, smooth_=50); label('FIRE', frame((b[0] - .0465, fl + .13, b[2]), (-1, 0, 0)), .016); [sweep([(.492, fl + y, b[2] + .030), (b[0], fl + y, b[2] + .049), (b[0] - .049, fl + y, b[2]), (b[0], fl + y, b[2] - .049), (.492, fl + y, b[2] - .030)], round_rect(.003, .018, .001, 1), ST, out=lambda i, p: (p[0] - b[0], 0, p[2] - b[2])) for y in (.050, .185)]; box((.012, .020, .066), (b[0], fl + .285, b[2] + .012), BL, (14, 0, 0), r=.003); tube([(b[0], fl + .262, b[2] + .010), (b[0], fl + .262, b[2] + .045), (b[0] - .010, fl + .20, b[2] + .060), (b[0] - .010, fl + .11, b[2] + .056)], .008, M('rubber', RUBBER), seg=8, res=4)
    lathe([(.13, 0), (.13, .010), (.075, .022), (.066, .052), (.001, .052)], (0, fl + .001, -.10), DK, seg=24); [bolt((.108 * cos(a), fl + .015, -.10 + .108 * sin(a)), ST, .009) for a in span(0, TAU * 5 / 6, 5)]
    def bow(x, za, zb):
        tube([(x, 1.01, za), (x, 1.12, za), (x, 1.15, za + .06), (x, 1.15, zb - .06), (x, 1.12, zb), (x, 1.01, zb)], .013, ST, seg=10, res=4); tube([(x, 1.15, z) for z in span(za + .09, zb - .09, 4)], .0175, M('rubber', '#2a2623'), seg=10, res=1); [cup(frame((x, 1.012, z), (0, 1, 0), (0, 0, 1)), circle(.026, 14), [(1, -.002), (.96, .004), (.6, .006)], ST) for z in (za, zb)]; [ring(.0165, .003, (x, 1.15, z), M('rubber', '#2a2623'), 'z', seg=10, n=5) for z in span(za + .10, zb - .10, 5)]
    bow(.53, .11, .43)
    with right(): bow(.53, -.24, .12)


def cowl(s):
    """a pressed hood round the dials (the game draws those), with a stuffed brow"""
    cw, ch = [2 * q for q in cluster(s.c)[1:3]]; D = s.c['dash']; y0, z0, a = D['at'][1], D['at'][2], D['tilt']; ca, sa = cos(a), sin(a); W, H = cw / 2 + .016, ch / 2 + .014; T = lambda x, b, c: v3([x, y0 + b * ca + c * sa, z0 + b * sa - c * ca]); R = .055
    O = [(W, -H)] + [(W - R + R * cos(t), H - R + R * sin(t)) for t in span(0, PI / 2, 6)] + [(R - W + R * cos(t), H - R + R * sin(t)) for t in span(PI / 2, PI, 6)] + [(-W, -H)]; O[8:8] = [(W * k, H + .006 * (1 - k * k)) for k in (.5, 0, -.5)]; L = [0.]
    for p, q in zip(O, O[1:]): L.append(L[-1] + math.dist(p, q))
    o = lambda u: (float(np.interp(u * L[-1], L, [p[0] for p in O])), float(np.interp(u * L[-1], L, [p[1] for p in O]))); back = lambda b: (z0 + b * sa - .594) / ca; us = [l / L[-1] for l in L]
    f = lambda u, v: (lambda p: T(p[0], p[1], lerp(back(p[1]), .062, v)))(o(u)); c0 = T(0, 0, 0); sheet(f, us, [0, .5, .92, 1], lambda p: v3(p) - v3([0, c0[1], p[2]]), PAINT(.94), r=.004, deep=.012, back=M('matte', '#23201d'))
    tube([T(*o(u), .066) for u in span(0, 1, 34)], .0135, M('leather', TAN), seg=9, res=1); stitches([T(o(u)[0] * 1.012, o(u)[1] * 1.02, .078) for u in span(.03, .97, 30)], lambda p: (0, .5, -.9), CREAM, .012)
    skin(lambda u, v: T(lerp(W, -W, u) * .985, -H + .0045, lerp(back(-H), .062, v)), 2, 1, (0, -1, 0), PAINT(.90)); tube([T(W, -H, .066), T(-W, -H, .066)], .0085, M('leather', TAN), seg=8, res=1)
    for k in (1, -1): [screw(frame(T(k * (W + .0005), b, -.02), (k, 0, 0)), .005) for b in (-.06, .03)]


def front(s):
    """the radiator shell: drawn to a crease in the middle, round openings for the lamps, bars with wire behind them, a winch and a bow in front"""
    IR, DK, ST, BL = IR_(), DK_(), ST_(), BL_(); wS = lambda y: .472 - .13 * (1 - math.sqrt(max(0, 1 - max(0, (y - 1.235) / .1301) ** 2))); z_ = lambda a, y: 1.764 + .030 * max(0, 1 - abs(a) / .34) ** 1.15 - .026 * (a / .472) ** 6 - .02 * smooth(1.29, 1.365, y); f = lambda a, y: (a * wS(y) / .472, y, z_(a, y))
    x, y, z = s.S['lampL']['at']; G_ = [(0, -.255), (.235, -.250), (.235, .225), (.19, .255), (0, .270), (-.19, .255), (-.235, .225), (-.235, -.250)]; L = [(a, 1.040 + b) for a, b in G_]; gx, gy = .247, (.778, 1.322); Lp = lambda k: [((k * x + .092 * cos(t)) * .472 / wS(y + .092 * sin(t)), y + .092 * sin(t)) for t in span(0, TAU * 23 / 24, 23)]; bx = (.2575, .4635, 1.115, 1.325)
    A = [0, .10, .19, gx, bx[0], .30, .36, .41, bx[1], .468, .472]; holed(f, sorted({k * a for a in A for k in (1, -1)}), [.695, .72, .75, gy[0], .90, 1.0, bx[2], 1.22, gy[1] - .010, bx[3], 1.340, 1.352, 1.36, 1.365], [((-gx, gx, gy[0], gy[1] - .010), L), (bx[:2] + (bx[2], bx[3]), Lp(1)), ((-bx[1], -bx[0], bx[2], bx[3]), Lp(-1))], (0, 0, 1), PAINT(), deep=.030, back=M('matte', PRIMER))
    q = [v3(f(a, b)) for a, b in L]; sweep(q, [(-.004, -.006), (.008, -.007), (.012, .001), (.008, .009), (-.004, .009)], CR(), out=(0, 0, 1), closed=True, sharp=30)
    top = lambda a: float(np.interp(abs(a), [0, .19, .235], [1.306, 1.292, 1.262])); mid = lambda a: 1.764 + .030 * max(0, 1 - abs(a) / .34) ** 1.15
    gauze(lambda u, v: [lerp(.24, -.24, u), lerp(.785, 1.315, v), mid(lerp(.24, -.24, u)) - .026], 26, 28, M('part', '#6a645a'), w=.0022)
    for i in range(-5, 6): a = i * .0385; sweep([(a, b, mid(a) - .010) for b in (.792, top(a) - .002)], [(-.012, -.0035), (.008, -.0055), (.013, 0), (.008, .0055), (-.012, .0035)], PAINT(.97) if i % 2 else M('part', '#35302b'), out=(0, 0, 1), caps=False)
    for b in (.96, 1.13): sweep([(a, b, mid(a) - .016) for a in (.236, .1, 0, -.1, -.236)], round_rect(.008, .012, .002, 1), M('part', '#35302b'), out=(0, 0, 1), caps=False)
    T = frame((0, 1.195, mid(0) + .012), (0, 0, 1)); B_ = M('metal', '#c59a48'); O = [(-.135, -.030), (.135, -.030), (.150, 0), (.135, .030), (-.135, .030), (-.150, 0)]; cup(T, O, [(1, -.030), (1, .003), (.985, .005), (.02, .005)], M('part', '#2c2825')); rim(T, O, [(.004, -.004), (.004, .001), (.0075, .001), (.0075, -.004)], B_); letters('GRUB', .046, frame(T(0, -.001, .005), (0, 0, 1)), B_, deep=.003, gap=1.25); [screw(frame(T(k * .134, 0, .005), (0, 0, 1)), .0045) for k in (1, -1)]
    # the beast itself creeps along the top edge
    for i in range(6): a = lerp(.055, -.055, i / 5); h = .012 * abs(sin(i / 5 * PI * 1.0)) ** 1.0; ball(.0125 + .0025 * sin(i / 5 * PI), (a, 1.3765 + h, 1.748), B_, (.80, 1, 1), 12)
    [tube([(-.062, 1.386, 1.748 + k * .005), (-.069, 1.398, 1.748 + k * .008), (-.073, 1.406, 1.748 + k * .010)], .0016, B_, seg=5, res=2) for k in (1, -1)]
    with half():
        lathe([(.0915, -.012), (.104, -.002), (.108, .010), (.102, .020), (.0935, .016), (.0915, .004)], (x, y, 1.762), PAINT(), 'z', seg=28, smooth_=60); lathe([(.0862, -.004), (.0862, -.070), (.080, -.104), (.001, -.108)], (x, y, 1.758), M('matte', '#1b1715'), 'z', seg=22)
        # cheeks: the shell goes round the corner, with gills in it
        ck = lambda y_, z0: v3([wS(y_) - .0015, y_, z0]); sheet(lambda u, v: ck(lerp(.70, 1.300, v), lerp(1.722, 1.585, u)), 2, [0, .3, .6, .88, .94, 1], (1, 0, 0), PAINT(.98), r=.005, deep=.018, back=M('matte', PRIMER))
        for i in range(6): b = .765 + i * .066; skin(lambda u, v: [.4726, b - .004 + v * .026, lerp(1.705, 1.605, u)], 1, 1, (1, 0, 0), M('matte', '#0f0d0c')); skin(lambda u, v: [.4728 + .018 * (1 - v * v) * min(1, 9 * u, 9 * (1 - u)), b + v * .034, lerp(1.709, 1.601, u)], [0, .11, .5, .89, 1], [0, .5, 1], (1, .3, 0), PAINT())
        for b in (.90, .965, 1.03): fr = lambda u, v: v3(f(lerp(.300, .425, u), b + .036 * (v - .5))) + v3([0, 0, .0015 + .007 * sin(PI * v) * min(1, 8 * u, 8 * (1 - u))]); skin(fr, [0, .125, .5, .875, 1], [0, .2, .5, .8, 1], (0, 0, 1), PAINT())
        tube([(.34, .69, 1.752), (.34, .775, 1.795), (.338, .85, 1.862), (.33, 1.045, 1.868), (.29, 1.095, 1.868), (0, 1.100, 1.868)], .019, ST, seg=12, res=5); rod((.336, .93, 1.866), (.300, .93, 1.775), .011, ST, 8); cup(frame((.300, .93, 1.768), (0, 0, 1)), circle(.022, 14), [(1, 0), (.9, .006), (.4, .007)], ST)      # a bow that keeps bushes out of the grille
        tube([(.405, 1.345, 1.740), (.415, 1.355, 1.45), (.40, 1.355, 1.20), (.305, 1.355, 1.00), (.295, 1.352, .64)], .012, DK, seg=8, res=4); rod((.44, .665, .98), (.40, 1.352, 1.20), .013, DK, 8)
        for zz in (.70, 1.70): cyl(.022, .012, (.405 if zz > 1 else .297, 1.368, zz), M('rubber', RUBBER), seg=12)
    # the winch: drum with wire rope between two cheeks, a gear case, a motor, the hook laid round the bow
    wy, wz = .842, 1.832; box((.56, .012, .115), (0, .774, 1.812), IR, r=.003); R_ = M('part', '#8f8879'); lathe([(.030, -.125), *[(.034 + .0045 * (i % 2), -.118 + i * .0074) for i in range(33)], (.030, .125)], (0, wy, wz), R_, 'x', seg=16, smooth_=70)
    for k in (1, -1): cyl(.052, .010, (k * .130, wy, wz), M('part', '#9a3026'), 'x', seg=24); pad((.075, .118, .100), (k * .178, wy - .004, wz), M('part', '#9a3026'), r=.28, n=3); cyl(.036, .012, (k * .220, wy, wz), ST, 'x', seg=18); [bolt((k * .228, wy + .024 * cos(t), wz + .024 * sin(t)), ST, .005, 'x') for t in span(0, TAU * 4 / 5, 4)]; bolt((k * .250, .784, 1.835), ST, .009)
    tube([(-.05, wy + .034, wz + .010), (-.075, .93, 1.868), (-.085, 1.04, 1.8935), (-.085, 1.085, 1.8935)], .0055, R_, seg=7, res=4); tube([(-.085 + .000, 1.100 + .0275 * sin(t), 1.868 + .0275 * cos(t)) for t in span(-.3, PI * 1.28, 9)], .0075, M('part', '#a8322a'), seg=8, res=2)


def deck(s):
    """boards with steel between them, drop sides with pressed fields and ribs, posts, catches on chains, lamps in steel cages"""
    IR, DK, ST, BL = IR_(), DK_(), ST_(), BL_(); nb = 7; w = 1.28 / nb
    for i in range(nb): x = -.64 + (i + .5) * w; sheet(lambda u, v: [x + (.5 - u) * (w - .012), .960, lerp(-1.745, -.860, v)], 1, [0, .33, .66, 1], (0, 1, 0), M('wood', grain('#7d5c39', '#a98457') if i % 2 else grain('#6f5132', '#9a774c')), r=.003, deep=.022, back=M('wood', '#5d452b')); [cup(frame((x + k * .05, .960, z), (0, 1, 0), (0, 0, 1)), circle(.0075, 8), [(1, 0), (.7, .002), (.02, .0025)], ST) for k in (1, -1) for z in (-1.45, -1.05)]
    for i in range(1, nb): x = -.64 + i * w; sweep([(x, .958, z) for z in (-1.745, -.860)], [(-.010, -.0085), (.004, -.0085), (.0062, -.004), (.0062, .004), (.004, .0085), (-.010, .0085)], ST, out=(0, 1, 0), sharp=70)
    def board(p, q, out):
        ln = math.hypot(q[0] - p[0], q[1] - p[1]); o = v3(out); g_ = lambda a, y: tuple(v3([lerp(p[0], q[0], a / ln), y, lerp(p[1], q[1], a / ln)]) - o * .007 * fld(a, .05, ln - .05, .016) * fld(y, .975, 1.075, .014)); holed(g_, [0, .05, .058, .066, ln * .35, ln * .65, ln - .066, ln - .058, ln - .05, ln], [.945, .975, .982, .989, 1.025, 1.061, 1.068, 1.075, 1.094], [], out, PAINT(), deep=.018, back=PAINT(.92)); sweep([(lerp(p[0], q[0], t) - out[0] * .009, 1.096, lerp(p[1], q[1], t) - out[2] * .009) for t in (0, 1)], round_rect(.018, .030, .006, 2), PAINT(.96), out=(0, 1, 0)); n = 5 if ln > 1 else 4
        for i in range(1, n + 1): t = i / (n + 1); sweep([(lerp(p[0], q[0], t) - out[0] * .008, y, lerp(p[1], q[1], t) - out[2] * .008) for y in (.976, 1.074)], [(0, -.012), (.007, -.007), (.0085, 0), (.007, .007), (0, .012)], PAINT(.98), out=out, sharp=60)
    with half():
        board((.668, -1.745), (.668, -.865), (1, 0, 0)); [box((.045, .185, .045), (.660, 1.020, z), PAINT(.92), r=.007, seg=2) for z in (-1.755, -.855)]; [cup(frame((.660, 1.1125, z), (0, 1, 0), (0, 0, 1)), circle(.012, 8), [(1, -.001), (.8, .006), (.02, .007)], ST) for z in (-1.755, -.855)]
        for z in (-1.66, -.945): box((.012, .10, .024), (.676, 1.01, z), IR, r=.002); cyl(.010, .03, (.684, .958, z), ST, 'z', seg=8)
        for z in (-1.60, -1.30, -1.00): tube([(.646, 1.040, z - .018), (.632, 1.030, z - .014), (.628, 1.012, z), (.632, 1.030, z + .014), (.646, 1.040, z + .018)], .0045, ST, seg=6, res=3)      # rings for ropes
        T = frame((.655, 1.070, -1.781), (0, 0, -1)); cup(T, round_rect(.034, .050, .006, 2), [(1, -.004), (1, .003), (.9, .005), (.02, .005)], ST); sweep([T(0, .014, .006), T(0, .020, .018), T(0, -.030, .014), T(0, -.046, .022)], round_rect(.004, .018, .001, 1), ST, out=axes_(T)[2]); [ring(.0062, .0016, (.628 - i * .009, 1.040 - .012 * sin((i + .5) / 7 * PI), -1.786), ST, 'z' if i % 2 else 'y', seg=8, n=5) for i in range(7)]; box((.05, .024, .03), (.45, .945, -1.775), IR, r=.004)
        for x, r, c, nm, g in ((.545, .040, '#8a1d16', 'glow:tail', '#ff3b26'), (.455, .029, '#a9641f', 'glow:stop', '#ff7a5a')):
            T = frame((x, 1.022, -1.775), (0, 0, -1)); lathe([(r * 1.16, .004), (r * 1.18, -.024), (r * 1.10, -.030), (r * 1.0, -.026), (r * .98, -.016)], (x, 1.022, -1.773), CR(), 'z', seg=24, smooth_=60); lens(T, circle(r * .98, 24), r * .45, M('plastic', c), 5, base=.018, glow=(g, nm)); [tube([T(a, b, .026), T(a * .5, b * .5, .026 + r * .55), T(0, 0, .030 + r * .60), T(-a * .5, -b * .5, .026 + r * .55), T(-a, -b, .026)], .0026, DK, seg=5, res=2) for a, b in ((r * 1.08, 0), (0, r * 1.08))]
    board((-.635, -1.772), (.635, -1.772), (0, 0, -1)); board((-.635, -.842), (.635, -.842), (0, 0, 1)); plate2(s, 'GRUB', y=1.018, w=.27, lift=.002)
    sweep([(0, .60, -1.76), (0, .60, -1.85)], round_rect(.07, .05, .010, 2), IR, out=(0, 1, 0)); cyl(.014, .13, (0, .605, -1.835), ST, seg=12); tube([(.010, .655, -1.835), (.05, .65, -1.845), (.08, .60, -1.855), (.07, .545, -1.850), (.02, .535, -1.837)], .0025, ST, seg=5, res=3)


def awning(s):
    """a wide hoop that stands on the mudguards outside both seats, a frame on it, striped canvas laced to the frame, with scallops all round"""
    P1 = PAINT(); BL, ST = BL_(), ST_(); zh = -.50; post = [(.905, 1.020, zh), (.865, 1.16, zh), (.70, 1.72, zh), (.655, 1.88, zh), (.58, 1.945, zh), (.40, 1.953, zh)]; tube([*post, *[(-x, y, z) for x, y, z in post[::-1]]], .027, P1, seg=14, res=4)
    on = lambda y: float(np.interp(y, [p[1] for p in post], [p[0] for p in post])); FY, FX, za, zb = 1.980, .612, -.62, .235
    with half():
        box((.090, .012, .11), (.905, 1.026, zh), PAINT(.94), r=.003); [bolt((.905 + a, 1.036, zh + b), ST, .009) for a in (-.032, .032) for b in (-.040, .040)]; [sweep([(on(1.10) + 0, 1.105, zh + k * .024), (.905, 1.034, zh + k * .044)], round_rect(.030, .006, .001, 1), PAINT(.94), out=(1, 0, 0)) for k in (1, -1)]
        rod((on(1.60), 1.60, zh), (.905, 1.032, -.915), .015, P1, 10); ball(.024, (on(1.60), 1.60, zh - .004), PAINT(.96), (1.1, 1.1, 1.1), 10); box((.070, .010, .080), (.905, 1.024, -.915), PAINT(.94), r=.002); [bolt((.905 + a, 1.032, -.915 + a * 1.2), ST, .008) for a in (-.024, .024)]
        rod((on(1.70), 1.70, zh), (.596, FY - .004, -.10), .012, P1, 9)
    tube([(FX, FY, za), (FX, FY, zb), (-FX, FY, zb), (-FX, FY, za)], .013, ST, seg=9, res=1, closed=True, smooth_=False)
    crown = lambda x, z: 2.026 - .022 * (x / FX) ** 2 - .008 * ((z - (za + zb) / 2) / .43) ** 2
    for z in (-.50, -.20, .05): tube([(x, crown(x, z) - .0125 - .004 * (abs(x) > .5), z) for x in span(FX - .01, -FX + .01, 8)], .0075, ST, seg=7, res=1)
    [rod((x, 1.955, zh), (x, crown(x, zh) - .018, zh), .010, P1, 8) for x in (.40, -.40, 0)]
    n = 9; w = 2 * (FX + .016) / n; col = lambda i: CREAM if i % 2 else GREEN; X = lambda i: FX + .016 - i * w; m = {c: M('matte', c) for c in (CREAM, GREEN)}; und = {c: M('matte', shade(c, .74)) for c in (CREAM, GREEN)}
    for i in range(n): sheet(lambda u, v: (lambda x, z: [x, crown(x, z), z])(lerp(X(i), X(i + 1), u), lerp(za - .016, zb + .016, v)), 2, [0, .03, .3, .6, .97, 1], (0, 1, 0), m[col(i)], r=.0012, deep=.0025, back=und[col(i)]); stitches([(X(i) - .006, crown(X(i) - .006, z) + .0004, z) for z in span(za, zb, 12)], (0, 1, 0), '#b9ac88', .016) if i else None
    def flap_(p, q, out, c):
        """one scallop from p to q (x, z), hanging from the edge of the canvas"""
        o = v3(out); g_ = lambda u, v: v3([lerp(p[0], q[0], u), 0, lerp(p[1], q[1], u)]) + v3([0, lerp(lerp(crown(p[0], p[1]), crown(q[0], q[1]), u) + .0005, 1.942 - .026 * sin(PI * u) ** .7, v), 0]) + o * (.004 * sin(v * PI) + .005 * v * sin(u * TAU)); skin(g_, 6, [0, .5, 1], out, m[c]); skin(lambda u, v: v3(g_(u, v)) - o * .0015, 6, [0, .5, 1], -o, und[c]); piping([v3(g_(u, 1)) - o * .0008 for u in span(0, 1, 6)], M('matte', shade(GREEN, .8) if c == CREAM else CREAM), .0034, 4)
    for i in range(n): flap_((X(i), zb + .0165), (X(i + 1), zb + .0165), (0, 0, 1), col(i)); flap_((X(i), za - .0165), (X(i + 1), za - .0165), (0, 0, -1), col(i))
    k_ = 6; l = (zb - za + .033) / k_
    for i in range(k_): [flap_((k * (FX + .0165), zb + .0165 - i * l), (k * (FX + .0165), zb + .0165 - (i + 1) * l), (k, 0, 0), col(i)) for k in (1, -1)]
    # a lamp to work by at the back, its wire tied to the hoop; foam round the left post
    lp = v3([.36, 1.905, zh - .062]); T = frame(lp, (0, -.25, -1)); lathe([(.001, .050), (.026, .046), (.046, .020), (.052, -.008), (.055, -.016), (.050, -.022), (.046, -.016)], lp, BL, rot=(76, 0, 0), seg=22, smooth_=60); lens(T, circle(.047, 20), .010, M('glass', '#d6dfd9', 'lens'), 4, base=.012); box((.014, .050, .012), lp + v3([0, .038, .030]), ST, r=.002)
    a, b = 1.24, 1.56; tube([(on(y), y, zh) for y in span(a, b, 3)], .041, M('leather', TAN), seg=14, res=1); stitches([(on(y) - .0405, y, zh) for y in span(a + .01, b - .01, 10)], (-1, 0, 0), CREAM, .015); [ring(.041, .004, (on(y), y, zh), BL, rot=(0, 0, 16), seg=16, n=6) for y in (a + .02, b - .02)]


def radio_box(s):
    """a tin house for the radio on the right mudguard, its door to the driver: a lid against rain, wing bolts, rubber feet, a wire along the mudguard. The place is fixed in cardata.js"""
    x, y, z = s.c['radio']; zf = z + .0035; w, h, d = .250, .108, .165; T_ = PAINT(.95, 'fenderR'); ST, BL = ST_(), BL_(); yb = y - .046; radio_slot(x, y, zf - .001, bezel=CR(), wires=True)
    f = lambda u, v: [x + (.5 - u) * w, yb + v * h, zf]; sheet(f, sorted({0, .06, .5 - .098 / w, .5, .5 + .098 / w, .94, 1}), sorted({0, (y - .035 - yb) / h, .5, (y + .035 - yb) / h, 1}), (0, 0, -1), T_, r=.005, deep=.012, hole=(.5 - .098 / w, .5 + .098 / w, (y - .035 - yb) / h, (y + .035 - yb) / h))
    for k in (1, -1): sheet(lambda u, v: [x + k * w / 2, lerp(yb, yb + h, v), lerp(zf + .014, zf + d, u)], 2, 2, (k, 0, 0), T_, r=.004, deep=.010); [sweep([(x + k * (w / 2 + .001), yb + .030 + i * .018, zf + .05), (x + k * (w / 2 + .001), yb + .030 + i * .018, zf + .13)], [(0, -.0045), (.005, -.002), (.005, .002), (0, .0045)], M('matte', '#1a1714'), out=(k, 0, 0)) for i in range(4)]
    skin(lambda u, v: [x + (u - .5) * w, lerp(yb, yb + h, v), zf + d], 1, 1, (0, 0, 1), T_)
    lid = lambda u, v: [x + (.5 - u) * (w + .024), yb + h + .004 + .010 * (1 - (2 * u - 1) ** 4) - .010 * smooth(.25, 0, v) - .004 * smooth(.8, 1, v) + .004 * bead((abs(2 * u - 1) - .55) / .12) * fld(v, .15, .95, .08), lerp(zf - .045, zf + d + .008, v)]; sheet(lid, [0, .03, .10, .16, .20, .225, .25, .28, .5, .72, .75, .775, .80, .84, .90, .97, 1], [0, .06, .15, .19, .25, .5, .86, .92, .97, 1], (0, 1, 0), T_, r=.004, deep=.010, back=M('matte', '#5b5146'))
    piping([v3(lid(u, 0)) + v3([0, -.006, -.002]) for u in span(0, 1, 10)], M('rubber', RUBBER), .0055, 7)
    for k in (1, -1):
        e = x + k * (w / 2 + .018); box((.040, .006, .110), (e, yb - .003, zf + .085), DK_(), r=.001); [(bolt((e + k * .006, yb + .003, zf + zz), ST, .008), box((.026, .012, .004), (e + k * .006, yb + .012, zf + zz), ST, r=.001)) for zz in (.050, .120)]
    [cyl(.013, .016, (x + a, yb - .009, zf + b), M('rubber', RUBBER), seg=10) for a in (-.09, .09) for b in (.03, .14)]
    loom([(x + .10, yb + .030, zf + d), (x + .11, yb - .002, zf + d + .030), (x + .16, yb - .006, zf + d + .045), (x + .205, yb - .010, zf + d + .035), (x + .243, yb - .030, zf + d + .030)], r=.0055, bands=3); label('NO RAIN', frame((x, yb + h - .0145, zf - .0004), (0, 0, -1)), .0085)


def bonnet(s):
    with at('hood'):
        IR, ST, BL = IR_(), ST_(), BL_(); W = lambda z: lerp(.340, .455, smooth(1.00, 1.22, z)); za, zb = .636, 1.724
        def f(u, v): z = lerp(za, zb, v); a = 1 - 2 * u; return [a * W(z), 1.424 - .010 * a * a - .034 * abs(a) ** 9 + .010 * math.exp(-(a * W(z) / .045) ** 2) + .006 * bead((abs(a) - .80) / .055) * fld(v, .02, .97, .04) - .022 * smooth(1.50, 1.724, z) ** 2, z]
        Us = [(1 - a) / 2 for a in (1, .985, .955, .91, .855, .83, .80, .77, .745, .6, .3, .22, .14, .07, 0, -.07, -.14, -.22, -.3, -.6, -.745, -.77, -.80, -.83, -.855, -.91, -.955, -.985, -1)]; sheet(f, Us, sorted({0, .02, .06, .15, .30, .345, .39, .44, .49, .535, .60, .75, .86, .93, .97, .98, 1}), (0, 1, 0), M('paint', '#ffffff', 'hood'), r=.005, deep=.020, back=M('matte', '#8d8172'))
        for k in (1, -1):                                              # the sides hang down over the rails
            g_ = lambda u, v: (lambda z: [k * (W(z) + .001 + .004 * v), lerp(1.376 - .022 * smooth(1.50, 1.724, z) ** 2, 1.318, v), z])(lerp(1.700, .665, u)); us = sorted({0, 1, .03, .97, *[(1.700 - z) / 1.035 for z in (.80, 1.0, 1.04, 1.08, 1.11, 1.14, 1.18, 1.22, 1.45)]}); sheet(g_, us, [0, .4, .9, 1], (k, 0, 0), M('paint', '#ffffff', 'hood'), r=.004, deep=.008, back=M('matte', '#8d8172'))
            T = frame(v3(g_(.12, .55)), (k, 0, 0)); cup(T, round_rect(.040, .034, .005, 2), [(1, -.001), (1, .003), (.02, .003)], M('rubber', RUBBER)); sweep([T(0, -.036, .006), T(0, .004, .012), T(0, .016, .012)], round_rect(.005, .018, .0015, 1), M('rubber', RUBBER), out=(k, 0, 0)); rod(T(-.014, .012, .012), T(.014, .012, .012), .005, ST, 7)
        for i in range(6):
            for k in (1, -1):
                z = 1.09 + i * .088; w = W(z); a0, a1 = k * .11 / w, k * (.245 if i < 2 else .315) / w; P = lambda t, zz: v3(f((1 - lerp(a0, a1, t)) / 2, (zz - za) / (zb - za))); skin(lambda u, v: P(u, z - .026 + .030 * v) + v3([0, .0015, 0]), 2, 1, (0, 1, 0), M('matte', '#100e0c')); skin(lambda u, v: P(u, z - .030 + .050 * v) + v3([0, .002 + .021 * (1 - v * v) * min(1, 9 * u, 9 * (1 - u)), 0]), [0, .11, .5, .89, 1], [0, .4, .75, 1], (0, 1, -.3), PAINT())
        for zz in (za + .05, 1.25, zb - .05): sweep([v3(f(u, (zz - za) / (zb - za))) - v3([0, .028, 0]) for u in span(.06, .94, 8)], [(-.012, -.024), (-.004, -.012), (.006, -.010), (.006, .010), (-.004, .012), (-.012, .024)], M('matte', '#7f7466'), out=(0, -1, 0))
        with half(): box((.05, .014, .09), (.24, 1.386, za + .035), M('part', '#5c5148'), r=.004); hinge((.24, 1.392, za - .002), (1, 0, 0), ST, .10, .008)
        # a handle with a grip, and the glass that catches dust in front of the engine's breath
        yz = lambda x, z: f((1 - x / W(z)) / 2, (z - za) / (zb - za))[1]; h_ = 1.665; [cup(frame((k * .07, yz(k * .07, h_), h_), (0, 1, 0), (0, 0, 1)), circle(.015, 12), [(1, -.002), (.95, .004), (.6, .006)], ST) for k in (1, -1)]; tube([(.07, yz(.07, h_), h_), (.068, yz(.07, h_) + .026, h_), (.05, yz(0, h_) + .034, h_), (-.05, yz(0, h_) + .034, h_), (-.068, yz(.07, h_) + .026, h_), (-.07, yz(.07, h_), h_)], .0075, ST, seg=9, res=4)
        px, pz = -.205, .905; y0 = yz(px, pz); lathe([(.052, -.002), (.050, .006), (.034, .010), (.030, .014), (.030, .060), (.056, .064), (.060, .070), (.060, .078), (.001, .078)], (px, y0, pz), BL, seg=22, smooth_=40); lathe([(.054, .078), (.058, .084), (.058, .136), (.054, .142)], (px, y0, pz), M('glass', '#c9d6c4', 'lens'), seg=24, smooth_=60); lathe([(.001, .100), (.030, .098), (.053, .088), (.054, .079)], (px, y0, pz), M('matte', '#8a7550'), seg=18); lathe([(.060, .138), (.066, .142), (.072, .150), (.060, .166), (.030, .176), (.012, .178), (.010, .188), (.001, .189)], (px, y0, pz), PAINT(.95), seg=26, smooth_=50); lathe([(.001, .139), (.066, .142)], (px, y0, pz), BL, seg=20); rod((px, y0 + .08, pz), (px, y0 + .14, pz), .006, ST, 7); [box((.003, .014, .020), (px + .060 * cos(t), y0 + .073, pz + .060 * sin(t)), ST, (0, -math.degrees(t), 0), r=.001) for t in (0, PI / 2, PI, PI * 1.5)]


def ends_g(s):
    """bumpers: blocks cut from old tyres on a channel, with steel ends, a pin and a red shackle; lamps with a cage, the mirror"""
    IR, ST = IR_(), ST_()
    for q in ('bumperF', 'bumperB'):
        w, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; n = 7; p = (w - .06) / n
        with at(q):
            sweep([(k * w * .492, y, z - e * d * .20) for k in (-1, 1)], [(-.020, -.060), (.026, -.060), (.026, .060), (-.020, .060)], IR, out=(0, 0, e), sharp=30)
            for i in range(n):
                xx = (i - 3) * p; col = '#322e2b' if i % 2 else '#3d3834'
                sheet(lambda u, v: (lambda a, b: [xx + (u - .5) * (p - .010), y + b * h * .49, z + e * (d * .12 + a * d * .36 - (.010 if abs(abs(u - .5) - .17) < .055 else 0) * a * (1 if i % 2 else .3) - (.008 * (abs((b * 2.5) % 1 - .5) < .16) if not i % 2 else 0) * a - .012 * abs(2 * u - 1) ** 6)])(max(0, 1 - abs(2 * v - 1) ** 5), 2 * v - 1), [0, .06, .27, .29, .37, .39, .61, .63, .71, .73, .94, 1], [0, .02, .08, .16, .18, .28, .30, .37, .39, .49, .51, .58, .60, .70, .72, .82, .92, .98, 1] if not i % 2 else [0, .02, .08, .22, .5, .78, .92, .98, 1], (0, 0, e), M('rubber', col), r=.004, deep=.012)
                box((p - .026, h * .90, .05), (xx, y, z + e * d * .02), M('rubber', shade(col, .8)), r=.004, seg=1); T = frame((xx, y, z + e * (d * .470)), (0, 0, e)); cup(T, circle(.021, 12), [(1, -.004), (.95, .003), (.62, .0035)], ST); bolt(T(0, 0, .008), ST, .012, 'z')
            for k in (1, -1):
                sheet(lambda u, v: [k * (w * .5 - .002), y + (v - .5) * h * 1.04, z + e * lerp(-d * .34, d * .50, u)], 2, 2, (k, 0, 0), PAINT(.9), r=.006, deep=.010, back=IR); box((.030, h * 1.04, .006), (k * (w * .5 - .018), y, z + e * d * .485), PAINT(.9), r=.002); box((.018, .06, .05), (k * .034, y - .01, z + e * d * .50), IR, r=.004)
            cyl(.010, .10, (0, y + .004, z + e * d * .55), ST, 'x', seg=10); ring(.011, .003, (.052, y + .004, z + e * d * .55), ST, 'z', seg=10, n=5); tube([(0 + .040 * cos(a), y - .038 + .046 * sin(a), z + e * (d * .55 + .004)) for a in span(-PI * 1.32, PI * .32, 10)], .0115, M('part', '#a8322a'), seg=9, res=2)
    lamp(s, 'lampL', r=.080, mat=CR(), bars=3, ribs=7, seat_=False); mirror2(s)


def driver(s):
    """the driver's seat: a cushion with channels between two bolsters, three rolls bent round the back on a tin pan with slots, arm rests, all of it on a rubber bellows between two springs"""
    w, h, d = s.S['seatL']['size']; x0, y0, z0 = s.S['seatL']['at']; B = y0 - h / 2; py = B + .215; V, V2 = M('leather', TAN), M('leather', '#8f5530'); PN = M('part', '#d6caa8'); DK, ST, IR = DK_(), ST_(), IR_(); PP = M('plastic', CREAM); on1 = lambda x, y, z: (x0 + x, py + y * .9985 + z * .052, z0 + .030 + z); D = .40; W = .455
    with at('seatL'):
        # what carries it
        box((.36, .014, .34), (x0, B + .010, z0), IR, r=.004); box((.34, .012, .30), (x0, py - .071, z0), IR, r=.004); O = round_rect(.235, .225, .06, 4); O = O + O[:1]; n = len(O) - 1; nf = 5
        def bel(u, v): i = min(int(u * n), n - 1); a, b = lerp(O[i][0], O[i + 1][0], u * n - i), lerp(O[i][1], O[i + 1][1], u * n - i); k = 1 + .10 * abs(((v * nf) % 1) * 2 - 1) if v < 1 else 1.10; return [x0 + a * k, lerp(B + .017, py - .075, v), z0 + b * k]
        sheet(bel, n, [i / (2 * nf) for i in range(2 * nf + 1)], lambda p: (p[0] - x0, 0, p[2] - z0), M('rubber', '#2b2724'), hem=False)
        for k in (1, -1): coil((x0 + k * .153, B + .018, z0 - .02), .021, py - .095 - B, 6, M('metal', '#b9b2a4'), .0048); [cup(frame((x0 + k * .153, B + .017, z0 - .02), (0, 1, 0), (0, 0, 1)), circle(.029, 14), [(1, 0), (.95, .006), (.7, .007)], ST)]; rod((x0 + k * .135, B + .035, z0 + .13), (x0 + k * .135, py - .070, z0 - .13), .0085, IR, 8); cyl(.013, .010, (x0 + k * .135, (B + py) / 2 - .010, z0), ST, 'x', seg=10)
        T = frame((x0, B + .085, z0 + .131), (0, 0, 1)); cup(T, circle(.030, 18), [(.4, -.02), (.4, .010), (.96, .012), (1, .016), (1, .028), (.92, .032), (.5, .030), (.02, .031)], M('plastic', '#26221f')); label('60  80  100 kg', frame((x0, B + .138, z0 + .1265), (0, 0, 1)), .0095)
        # the cushion in its tin pan
        pan = lambda u, v: (lambda a, b: on1(a * (W / 2 + .004), -.048 + .040 * abs(a) ** 6 + .005 * abs(b) ** 8, b * (D / 2 + .004)))(2 * u - 1, 2 * v - 1); sheet(pan, [0, .02, .06, .15, .5, .85, .94, .98, 1], [0, .02, .08, .5, .92, .98, 1], (0, -1, 0), PN, r=.004, deep=.006)
        f1, q1 = stuff([(-D / 2 + .014, -.036), (-D / 2, -.004), (-D / 2 + .006, .034), (-D / 2 + .045, .050), (-D * .2, .046), (D * .10, .052), (D / 2 - .10, .062), (D / 2 - .045, .060), (D / 2 - .010, .040), (D / 2 + .004, .006), (D / 2 - .008, -.030), (D / 2 - .030, -.040)], W, on1, V, V2, flutes(5, .009), .080, .016, q0=.18, q1=.88)
        [piping([off(f1, k * (q1 + .004), v, .0075, .002) for v in span(.14, .93, 16)], PP, .0045, 6) for k in (1, -1)]; piping([off(f1, q, .955, .002) for q in span(-.95, .95, 12)], PP, .0036, 5)
        # the back: a tin pan with slots in it, bent round, three rolls on its inner side
        RX, RZ, zc = .222, .165, z0 - .035; am = 1.32; ce = lambda a, y, o=0.: v3([x0 + (RX - o) * sin(a), y, zc - (RZ - o) * cos(a)]); yb0, yb1 = py + .055, py + .455
        lean_ = lambda y: -.055 * (y - yb0) / .40; bf = lambda a, y: tuple(ce(a, y - (0 if y < yb1 - .10 else .06 * (abs(a) / am) ** 4 * (y - yb1 + .10) / .10)) + v3([0, 0, lean_(y)])); no = lambda a: v3([-sin(a) / RX, 0, cos(a) / RZ])
        hs = [slot_(a, y, .20, .030) for a in (-.62, 0, .62) for y in (yb0 + .335, yb0 + .085, yb0 + .210)]; A_ = sorted({-am, am, -am + .04, am - .04, *[v for (a0, a1, _, _), _ in hs for v in (a0, a1)], *span(-1.2, 1.2, 8)}); Y_ = sorted({yb0, yb1, yb0 + .02, yb1 - .02, yb1 - .05, *[v for (_, _, b0, b1), _ in hs for v in (b0, b1)]})
        holed(bf, A_, Y_, hs, (0, 0, -1), PN, r=.0035, deep=.005, back=PN)
        for i in range(3):
            yc = yb0 + .085 + i * .125; hh, tt = .064, .040; am2 = 1.20
            def roll(u, v): a = (2 * u - 1) * am2; e = max(0, 1 - abs(2 * u - 1) ** 14) ** .45; t = v * TAU; n_ = unit(no(a)); k = 1 - .15 * math.exp(-(((u * 6 + .5) % 1 - .5) / .055) ** 2) * (0 < round(u * 6) < 6); return ce(a, yc + hh * sin(t) * e * (.90 + .10 * k)) + v3([0, 0, lean_(yc)]) + n_ * (.030 + (tt * cos(t) * k if cos(t) > 0 else .024 * cos(t)) * e)
            us = sorted({0, .004, .015, .04, .96, .985, .996, 1, *[j / 6 + e_ for j in range(1, 6) for e_ in (-.022, -.009, 0, .009, .022)], *[(j + .5) / 6 for j in range(6)]}); sheet(roll, us, [t / TAU for t in span(-PI, PI, 14)], (lambda p, yc=yc: (lambda a: v3(p) - (ce(a, yc) + v3([0, 0, lean_(yc)]) + unit(no(a)) * .030))(math.atan2((p[0] - x0) / RX, -(p[2] - zc - lean_(yc)) / RZ))), V if i != 1 else V2, hem=False)
            piping([v3(roll(u, .25)) + v3([0, .001, 0]) for u in span(.02, .98, 26)], PP, .0032, 5) if i == 2 else None
        for k in (1, -1):
            sweep([on1(k * .11, -.050, -.10), on1(k * .11, -.052, -D / 2 - .010), v3(bf(k * .5, yb0 + .05)) - unit(no(k * .5)) * .007, v3(bf(k * .5, yb0 + .30)) - unit(no(k * .5)) * .007], round_rect(.007, .036, .002, 1), DK, out=lambda i, p: (0, -1, 0) if i == 0 else (0, 0, -1)); [bolt(v3(bf(k * .5, yb0 + b)) - unit(no(k * .5)) * .013, ST, .008, 'z') for b in (.06, .15, .26)]
            p = v3(bf(k * 1.22, yb0 + .165)) + v3([k * .006, 0, 0]); cup(frame(p, (k, 0, 0)), circle(.024, 16), [(1, -.004), (.95, .008), (.6, .011), (.02, .011)], ST); tube([p + v3([k * .006, 0, 0]), p + v3([k * .010, .010, .05]), p + v3([k * .008, .018, .20])], .0085, DK, seg=8, res=3); pad((.046, .034, .235), p + v3([k * .008, .036, .095]), V, (-4, 0, 0), r=.42, n=4, puff=.004); stitches([p + v3([k * .008, .0545 + (z_ - .095) * .07, z_]) for z_ in span(.0, .19, 6)], (0, 1, 0), CREAM, .015)


def mate(s):
    """the second seat: a cushion of canvas in the box of the mudguard, oak slats on two bent irons behind the back, a belt"""
    x0, y0, z0 = [abs(q) if i == 0 else q for i, q in enumerate(s.S['seatR']['at'])]; C_ = M('cord', '#4d6a55'); C2 = M('leather', TAN); ST, IR = ST_(), IR_(); yb, D, W = .764, .415, .505; zc = -.578
    with right(), at('seatR'):
        put = lambda x, y, z: (x0 + x, yb + .048 + y, zc + z); f1, q1 = stuff([(-D / 2 + .010, -.045), (-D / 2, 0), (-D / 2 + .010, .034), (-D / 2 + .05, .044), (0, .046), (D / 2 - .07, .054), (D / 2 - .025, .046), (D / 2, .012), (D / 2 - .004, -.030), (D / 2 - .016, -.045)], W, put, C2, C_, biscuits(4, (.36, .52, .68), .010), .050, .008, q0=.18, q1=.86); [piping([off(f1, k * (q1 + .004), v, .0055, .002) for v in span(.15, .92, 14)], M('plastic', CREAM), .004, 5) for k in (1, -1)]
        for k in (1, -1): sweep([(x0 + k * .165, yb + .003, -.70), (x0 + k * .165, yb + .003, -.785), (x0 + k * .165, yb + .030, -.8025), (x0 + k * .165, yb + .20, -.8015), (x0 + k * .165, yb + .50, -.812)], round_rect(.007, .034, .002, 1), IR, out=lambda i, p: (0, -1, 0) if i < 1 else (0, 0, -1))
        for i in range(4):
            y = yb + .195 + i * .088; hh = .070; zz = -.8025 - .010 * i / 3
            g_ = lambda u, v: (lambda a: [x0 + a * .225, y + (v - .5) * hh - .010 * a * a * (i == 3) , zz + .030 * a * a + .003 * sin(v * PI)])(1 - 2 * u); W_ = M('wood', grain('#8a5a30', '#bd8850')); sheet(g_, [0, .04, .2, .4, .6, .8, .96, 1], [0, .15, .5, .85, 1], (0, 0, 1), W_, r=.004, deep=.011, back=W_); [cup(frame(v3(g_(.5 - k * .165 / .45, .5)) + v3([0, 0, .0005]), (0, 0, 1)), circle(.009, 12), [(1, 0), (.8, .003), (.02, .004)], ST) for k in (1, -1)]
        p = v3([x0 - .215, yb + .103, -.755]); sweep([p + v3([0, -.03, -.02]), p, p + v3([.07, .004, .07]), p + v3([.15, .004, .13])], round_rect(.004, .040, .001, 1), M('cloth', '#6b6048'), out=(0, 1, 0)); box((.050, .012, .044), p + v3([.172, .006, .147]), CR(), (0, 37, 0), r=.004, seg=2)
    with right():
        T = frame((.8615, .90, -.50), (-1, 0, 0)); tube([T(-.09, 0, 0), T(-.088, .004, .030), T(-.05, .006, .038), T(.05, .006, .038), T(.088, .004, .030), T(.09, 0, 0)], .0085, ST, seg=9, res=4); [cup(frame(T(a, 0, 0), (-1, 0, 0)), circle(.017, 12), [(1, 0), (.9, .005), (.5, .006)], ST) for a in (-.09, .09)]


if __name__ == '__main__': run()
