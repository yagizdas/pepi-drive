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


def text_(s, size, at_, mat, flip=False, deep=.0012):
    """raised letters that look forward (flip: backward)"""
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = s; cu.size = size; cu.extrude = deep; cu.offset = .0012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 1; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o = bpy.data.objects.new('x', me); F.put(o, mat); me.transform(__import__('mathutils').Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); take(turn(o, at_, (0, 180 if flip else 0, 0)))


# ------------------------------------------------------------------ the car
@car
def grub():
    """a field crawler of about 1965 on six fat wheels: a steel tub between two long mudguards, the engine in the open behind a pressed radiator shell, a drop-side deck, a hoop with a sheet of ribbed tin against the sun"""
    s = Form('grub', tail=[[0, 1], [0, 0]]); c = s.c; fl = s.floor; s.on = lambda end, x, y: [x, y, -1.75]; IR, DK, ST = M('part', '#54483f'), M('part', '#2c2825'), M('metal', '#8f887b'); BL = M('plastic', '#25211e'); WOOD = '#8c7a5c'
    underside(s)

    # ---- the frame: two channels, struts to the mudguards, cross pieces
    with half():
        sweep([(.50, .600, z) for z in (-1.74, 1.735)], [(-.040, -.066), (.046, -.066), (.046, -.052), (-.026, -.052), (-.026, .052), (.046, .052), (.046, .066), (-.040, .066)], IR, out=(1, 0, 0), sharp=30)
        for z in (-1.55, -.61, .61, 1.50):
            y1 = .998 - .16 * smooth(1.32, 1.72, abs(z)) ** 1.6 - .5 * max(0, abs(z) - 1.45) * .3; sweep([(.53, .64, z), (.60, .80, z), (.70, y1 - .022, z)], [(-.018, -.022), (.018, -.022), (.018, -.014), (-.010, -.014), (-.010, .022), (-.018, .022)], IR, out=(1, .4, 0), sharp=30); box((.14, .010, .05), (.72, y1 - .014, z), IR, rot=(0 if abs(z) < 1 else 16 if z > 0 else -16, 0, 0), r=.002)
            for e in (-.03, .03): cyl(.010, .010, (.545, .60 + e, z), ST, 'x', seg=6, r=.001)
        for z in (-1.45, -1.05): sweep([(.50, .665, z), (.50, .925, z)], round_rect(.05, .05, .008, 1), IR)
    box((1.04, .15, .055), (0, .620, 1.735), IR, r=.010, seg=2); box((1.04, .13, .05), (0, .610, -1.735), IR, r=.010, seg=2)
    for z in (-1.45, -1.05): box((1.28, .045, .06), (0, .915, z), IR, r=.006)

    # ---- mudguards: one long pressing a side, rolled down outside, deeper between the wheels. The right one makes room for the second seat
    def guard(right_):
        def x0(z): return .675 if z < -.835 else (.862 if right_ and z < -.325 else .507)
        cut_ = [-.842, -.828] + ([-.332, -.318] if right_ else []); xi = lambda z: next((lerp(x0(a), x0(b), (z - a) / (b - a)) for a, b in zip(cut_[::2], cut_[1::2]) if a < z < b), x0(z))
        top = lambda z: 1.0 - .16 * smooth(1.32, 1.72, abs(z)) ** 1.6; deep = lambda z: .035 + .075 * math.exp(-((abs(z) - .61) / .17) ** 2)
        def f(z, t):
            y = top(z)
            if t <= .46: x = lerp(xi(z), .957, t / .46); return (x, y + .016 * (1 - ((x - .74) / .235) ** 2) + .007 * bead((x - .915) / .022) * (abs(z) < 1.60), z)
            if t <= .50: a = (t - .46) / .04 * PI / 2; return (.957 + .026 * sin(a), y + .0025 - .026 * (1 - cos(a)), z)
            return (.983 + .004 * (t - .5) / .1, y - .0235 - deep(z) * (t - .5) / .1, z)
        Z = sorted({-1.72, 1.70, *cut_, *span(-1.70, 1.69, 24), *[k * a for k in (1, -1) for a in (.52, .61, .70)]}); holed(f, Z, [0, .03, .12, .26, .36, .395, .418, .44, .46, .473, .487, .50, .55, .60], [], (.35, 1, 0), M('paint', _mud(s, .12), 'fenderR' if right_ else 'fenderL'), deep=.014, back=M('matte', PRIMER))
        for z in span(-.28 if right_ else -.24, .48, 6): sweep([(x, 1.0 + .016 * (1 - ((x - .74) / .235) ** 2) + .002, z) for x in span(.55, .875, 4)], [(-.004, -.013), (.005, -.009), (.005, .009), (-.004, .013)], M('rubber', '#2f2b27'), out=(0, 1, 0))      # strips to stand on
        # a step hanging between the first two wheels
        for z in (.545, .675): sweep([(.978, .925, z), (.972, .70, z), (.955, .435, z)], round_rect(.007, .026, .002, 1), IR)
        sheet(lambda u, v: [lerp(.80, .975, u), .432, lerp(.525, .695, v)], 2, 2, (0, 1, 0), ST, r=.004, deep=.022, back=IR); [box((.15, .005, .010), (.888, .435, z), IR, r=0) for z in span(.545, .675, 4)]
    guard(False)
    with right():
        guard(True)
        # the tray under the second seat, pressed from one sheet, open to the tub
        def tray(u, v):
            k = min(1, 4 * min(v, 1 - v)); z = lerp(-.812, -.345, v) if k < 1 else lerp(-.790, -.367, (v - .25) / .5); return [lerp(.852, .50, u) - .03 * (1 - u) * k, lerp(1.0, .765, k), z]
        sheet(tray, [0, .02, .5, 1], [0, .125, .25, .5, .75, .875, 1], (0, 1, 0), PAINT(.96, 'fenderR'), deep=.012, r=.003, back=M('matte', PRIMER)); skin(lambda u, v: [lerp(.852, .822, v), lerp(1.0, .765, v), lerp(lerp(-.812, -.79, v), lerp(-.345, -.367, v), u)], 1, 1, (-1, 0, 0), PAINT(.94, 'fenderR')); skin(lambda u, v: [lerp(.854, .824, v), lerp(1.0, .765, v), lerp(lerp(-.812, -.79, v), lerp(-.345, -.367, v), u)], 1, 1, (1, 0, 0), M('matte', PRIMER))
    # the fuel tank hangs under the left one
    pad((.115, .22, .44), (.590, .845, -.60), M('part', '#6a5f56'), r=.25, n=3); lathe([(.030, .03), (.034, .010), (.052, .004), (.055, -.004)], (.628, 1.012, -.48), BL, rot=(0, 0, -20), seg=16)
    for z in (-.72, -.48): sweep([(.590 + a, .845 + b, z) for a, b in round_rect(.121, .226, .03, 2)], round_rect(.003, .022, .001, 1), ST, out=lambda i, p: (p[0] - .59, p[1] - .845, 0), closed=True)

    # ---- the tub: ribbed floor, sides with a pressed field, the wall towards the engine that carries the dials
    skin(lambda u, v: [(1 - 2 * u) * .50, fl, lerp(-.64, .60, v)], 4, 5, (0, 1, 0), M('part', '#8a8378')); skin(lambda u, v: [(1 - 2 * u) * .50, fl - .022, lerp(-.64, .60, v)], 1, 2, (0, -1, 0), DK)
    for z in span(-.56, .50, 12): sweep([(x, fl, z) for x in (-.43, .43)], [(-.003, -.016), (.006, -.007), (.006, .007), (-.003, .016)], ST, out=(0, 1, 0), caps=False)
    fld = lambda t, a, b, r=.03: smooth(a, a + r, t) * (1 - smooth(b - r, b, t))
    def wall(z0, z1): Zs = sorted({z0, z1, z0 + .05, z0 + .065, z0 + .08, z1 - .05, z1 - .065, z1 - .08, (z0 + z1) / 2}); Ys = [.625, .69, .705, .72, .82, .90, .915, .93, .995]; holed(lambda z, y: (.503 - .012 * fld(z, z0 + .05, z1 - .05) * fld(y, .69, .93), y, z), Zs, Ys, [], (1, 0, 0), PAINT(), deep=.016, back=PAINT(.92))
    wall(-.635, .615)
    with right(): wall(-.322, .615)
    sheet(lambda u, v: [(1 - 2 * u) * .497, lerp(.625, .93, v), -.640], [0, .1, .5, .9, 1], 2, (0, 0, -1), PAINT(), deep=.018, back=PAINT(.92))
    wB = lambda y: .497 - .185 * smooth(1.0, 1.10, y) - .05 * max(0, (y - 1.31) / .055) ** 2.5; vs = [.625, .80, .98, 1.0, 1.02, 1.05, 1.08, 1.10, 1.20, 1.31, 1.33, 1.35, 1.365]; U = [0, .04, .2, .5, .8, .96, 1]
    sheet(lambda u, v: (lambda y: [(1 - 2 * u) * wB(y), y, .600 - .010 * smooth(1.05, 1.2, y)])(lerp(.625, 1.365, v)), U, [(y - .625) / .74 for y in vs], (0, 0, -1), PAINT(.96), deep=.045, back=M('part', '#4a413a'))
    with half():
        for y, x in ((.70, .46), (.94, .46), (1.16, .275), (1.29, .275)): bolt((x, y, .597), ST, .009, 'z')
    pad((.34, .075, .02), (0, 1.135, .583), BL, r=.2, n=2); [cyl(.013, .018, (x, 1.135, .567), M('plastic', col), 'z', seg=12) for x, col in ((-.12, '#b8382c'), (-.06, '#d8d0bb'), (.06, '#d8d0bb'), (.12, '#3d5a4c'))]      # switches
    tube([(-.40, .66, .592), (-.40, .86, .585), (-.33, .98, .575), (-.20, 1.09, .575)], .010, BL, seg=6, res=3)

    # ---- the radiator shell with its grille, rails that carry the bonnet
    wS = lambda y: .472 - .13 * (1 - math.sqrt(max(0, 1 - max(0, (y - 1.235) / .1301) ** 2))); f = lambda a, y: (a * wS(y) / .472, y, 1.778 - .030 * (a / .472) ** 4 - .02 * smooth(1.28, 1.365, y)); G_ = round_rect(.50, .50, .045, 4); L = [(a, 1.040 + b) for a, b in G_]
    holed(f, [-.472, -.46, -.43, -.36, -.27, 0, .27, .36, .43, .46, .472], [.695, .72, .77, .90, 1.04, 1.18, 1.31, 1.335, 1.35, 1.36, 1.365], [((-.27, .27, .77, 1.31), L)], (0, 0, 1), PAINT(), deep=.030, back=M('matte', PRIMER))
    sweep([v3(f(a, y)) for a, y in L], [(-.004, -.006), (.007, -.006), (.009, .003), (.004, .009), (-.004, .009)], BL, out=(0, 0, 1), closed=True, sharp=30)
    for i in range(-5, 6): x = i * .0445; sweep([(x, y, 1.768 + .004 * (abs(i) % 2)) for y in (.798, 1.282)], [(-.012, -.003), (.010, -.005), (.013, 0), (.010, .005), (-.012, .003)], M('part', '#3a332e'), out=(0, 0, 1), caps=False)
    pad((.27, .070, .022), (0, 1.045, 1.792), BL, r=.25, n=3); text_('GRUB', .058, (0, 1.045, 1.8035), M('metal', '#d8cfae')); [bolt((k * .117, 1.045, 1.803), ST, .006, 'z') for k in (1, -1)]
    with half():
        x, y, z = s.S['lampL']['at']; lathe([(.084, -.012), (.094, -.004), (.098, .006), (.092, .014), (.083, .010)], (x, y, 1.772), PAINT(), 'z', seg=22, smooth_=60); lathe([(.085, 0), (.001, 0)], (x, y, 1.7785), M('matte', '#14100f'), 'z', seg=16)
        for i in range(4):                                             # gills under the lamps
            y = .800 + i * .070; skin(lambda u, v: v3(f(lerp(.305, .425, u), y - .004 + v * .03)) + v3([0, 0, .0015]), 2, 1, (0, 0, 1), M('matte', '#0f0d0c')); skin(lambda u, v: v3(f(lerp(.300, .430, u), y + v * .040)) + v3([0, 0, .002 + .020 * (1 - v * v) * min(1, 9 * u, 9 * (1 - u))]), [0, .11, .5, .89, 1], [0, .5, 1], (0, .3, 1), PAINT())
        tube([(.30, .66, 1.755), (.30, .74, 1.835), (.295, .90, 1.842), (.24, .965, 1.842), (0, .972, 1.842)], .017, BL, seg=9, res=4)      # a bow that keeps bushes out of the grille
        tube([(.405, 1.345, 1.745), (.415, 1.355, 1.45), (.40, 1.355, 1.20), (.305, 1.355, 1.00), (.295, 1.352, .64)], .012, DK, seg=7, res=4); rod((.44, .665, .98), (.40, 1.352, 1.20), .013, DK, 7)
        for z in (.70, 1.70): cyl(.022, .012, (.405 if z > 1 else .297, 1.368, z), M('rubber', RUBBER), seg=10)

    # ---- the deck: boards, drop sides with pressed fields, stakes at the corners
    nb = 7
    for i in range(nb): x = -.64 + (i + .5) * 1.28 / nb; sheet(lambda u, v: [x + (.5 - u) * (1.28 / nb - .007), .960, lerp(-1.745, -.860, v)], 1, [0, .33, .66, 1], (0, 1, 0), M('matte', shade(WOOD, .86 + .26 * (i * 5 % 4) / 3)), r=.003, deep=.022, back=M('matte', shade(WOOD, .6)))
    def board(n, p, q, out):
        """a side of the deck from p to q (x, z)"""
        ln = math.hypot(q[0] - p[0], q[1] - p[1]); o = v3(out); g_ = lambda a, y: tuple(v3([lerp(p[0], q[0], a / ln), y, lerp(p[1], q[1], a / ln)]) - o * .007 * fld(a, .05, ln - .05, .016) * fld(y, .975, 1.075, .014)); holed(g_, [0, .05, .058, .066, ln * .35, ln * .65, ln - .066, ln - .058, ln - .05, ln], [.945, .975, .982, .989, 1.025, 1.061, 1.068, 1.075, 1.094], [], out, PAINT(), deep=.018, back=PAINT(.92)); sweep([(lerp(p[0], q[0], t) - out[0] * .009, 1.096, lerp(p[1], q[1], t) - out[2] * .009) for t in (0, 1)], round_rect(.018, .030, .006, 2), PAINT(.96), out=(0, 1, 0))
    with half(): board(0, (.668, -1.745), (.668, -.865), (1, 0, 0)); [box((.045, .185, .045), (.660, 1.020, z), PAINT(.92), r=.007, seg=2) for z in (-1.755, -.855)]; [(box((.012, .10, .024), (.676, 1.01, z), IR, r=.002), cyl(.010, .03, (.684, .958, z), ST, 'z', seg=7)) for z in (-1.55, -1.08)]
    board(1, (-.635, -1.772), (.635, -1.772), (0, 0, -1)); board(2, (-.635, -.842), (.635, -.842), (0, 0, 1))
    with half(): tube([(.655, 1.085, -1.785), (.60, 1.105, -1.795), (.545, 1.080, -1.785)], .007, ST, seg=6, res=3); box((.05, .024, .03), (.45, .945, -1.775), IR, r=.004)
    tail_lamp(s, [(k * .575, 1.022, .078, .078) for k in (1, -1)], z=-.022); number_plate(s, 'GRUB', y=1.022, w=.28, lift=.026)
    sweep([(0, .60, -1.76), (0, .60, -1.85)], round_rect(.07, .05, .010, 2), IR, out=(0, 1, 0)); cyl(.014, .13, (0, .605, -1.835), ST, seg=9)

    # ---- the hoop, its stays, the tin over the head
    tube([(.50, .985, -.50), (.50, 1.55, -.50), (.44, 1.90, -.50), (.20, 1.998, -.50), (-.20, 1.998, -.50), (-.44, 1.90, -.50), (-.50, 1.55, -.50), (-.50, .985, -.50)], .029, PAINT(), seg=12, res=4)
    with half():
        rod((.485, 1.74, -.50), (.515, 1.095, -.842), .018, PAINT(), 9); box((.09, .012, .10), (.50, .998, -.50), PAINT(.94), r=.003); [bolt((.50 + a, 1.008, -.50 + b), ST, .009) for a in (-.032, .032) for b in (-.036, .036)]; ball(.028, (.488, 1.735, -.505), PAINT(.96), (1.1, 1.1, 1.1), 8)
        tube([(.30, 1.985, -.50), (.30, 1.988, -.30), (.30, 1.970, -.02)], .012, BL, seg=7, res=2)
    TN = [-.36 + i * .06 for i in range(13)]; tin = lambda u, v: [(u - .5) * .74, 2.030 - .030 * (2 * u - 1) ** 2 - .035 * v ** 2 + .006 * cos(u * 12 * PI), lerp(-.56, .02, v)]; sheet(tin, [i / 24 for i in range(25)], [0, .02, .5, .8, .98, 1], (0, 1, 0), M('part', '#4a4640'), r=.002, deep=.004, back=M('part', '#38342f'))
    sweep([v3(tin(u, 1)) + v3([0, -.002, .001]) for u in span(0, 1, 8)], round_rect(.016, .014, .004, 1), BL, out=(0, 1, 0))

    # ---- what the driver's seat stands on
    lathe([(.13, 0), (.13, .010), (.075, .022), (.066, .052), (.001, .052)], (0, fl + .001, -.10), DK, seg=20)
    tube([(.50, 1.01, .10), (.50, 1.12, .10), (.50, 1.15, .16), (.50, 1.15, .36), (.50, 1.12, .42), (.50, 1.01, .42)], .013, BL, seg=8, res=3)       # a bow to hold on to
    with right(): tube([(.52, 1.01, -.24), (.52, 1.12, -.24), (.52, 1.15, -.18), (.52, 1.15, .06), (.52, 1.12, .12), (.52, 1.01, .12)], .013, BL, seg=8, res=3)

    # ---- parts
    with at('hood'):
        W = lambda z: lerp(.340, .455, smooth(1.00, 1.22, z)); za, zb = .636, 1.724
        def f(u, v): z = lerp(za, zb, v); a = 1 - 2 * u; return [a * W(z), 1.424 - .010 * a * a - .040 * abs(a) ** 9 + .010 * math.exp(-(a * W(z) / .045) ** 2) - .022 * smooth(1.50, 1.724, z) ** 2, z]
        Us = [(1 - a) / 2 for a in (1, .985, .955, .91, .84, .72, .5, .22, .14, .07, 0, -.07, -.14, -.22, -.5, -.72, -.84, -.91, -.955, -.985, -1)]; sheet(f, Us, sorted({0, .02, .15, .30, .345, .39, .44, .49, .535, .60, .75, .86, .93, .98, 1}), (0, 1, 0), M('paint', '#ffffff', 'hood'), r=.005, deep=.020, back=M('matte', '#8d8172'))
        for i in range(5):
            for k in (1, -1):
                z = 1.10 + i * .105; w = W(z); a0, a1 = k * .11 / w, k * (.27 if i == 0 else .335) / w; P = lambda t, zz: v3(f((1 - lerp(a0, a1, t)) / 2, (zz - za) / (zb - za))); skin(lambda u, v: P(u, z - .030 + .036 * v) + v3([0, .0015, 0]), 2, 1, (0, 1, 0), M('matte', '#100e0c')); skin(lambda u, v: P(u, z - .034 + .055 * v) + v3([0, .002 + .020 * (1 - v * v) * min(1, 9 * u, 9 * (1 - u)), 0]), [0, .11, .5, .89, 1], [0, .4, .75, 1], (0, 1, -.3), PAINT())
        for zz in (za + .05, 1.25, zb - .05): sweep([v3(f(u, (zz - za) / (zb - za))) - v3([0, .026, 0]) for u in span(.06, .94, 8)], round_rect(.016, .045, .005, 1), M('matte', '#7f7466'), out=(0, 1, 0))
        with half(): box((.05, .016, .09), (.24, 1.394, za + .035), M('part', '#5c5148'), r=.004); cyl(.009, .07, (.24, 1.392, za - .002), ST, 'x', seg=8); tube([(.33, 1.405, zb - .03), (.33, 1.405, zb + .012), (.33, 1.375, zb + .020), (.33, 1.350, zb + .014)], .006, ST, seg=6, res=3)      # hinges, spring clips
        pad((.13, .020, .035), (0, 1.432 - .012, zb - .055), ST, r=.45, n=3)
    for q in ('bumperF', 'bumperB'):                                   # blocks cut from old tyres, bolted to a channel, and a red shackle
        w, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; n = 7; p = w / n
        with at(q):
            sweep([(k * w * .485, y, z - e * d * .20) for k in (-1, 1)], [(-.020, -.060), (.026, -.060), (.026, .060), (-.020, .060)], IR, out=(0, 0, e), sharp=30)
            for i in range(n):
                xx = (i - 3) * p; col = '#322e2b' if i % 2 else '#3d3834'
                sheet(lambda u, v: (lambda a, b: [xx + (u - .5) * (p - .010), y + b * h * .49, z + e * (d * .12 + a * d * .36 - (.010 if abs(abs(u - .5) - .17) < .055 else 0) * a - .012 * abs(2 * u - 1) ** 6)])(max(0, 1 - abs(2 * v - 1) ** 5), 2 * v - 1), [0, .06, .27, .29, .37, .39, .61, .63, .71, .73, .94, 1], [0, .02, .08, .22, .5, .78, .92, .98, 1], (0, 0, e), M('rubber', col), r=.004, deep=.012)
                box((p - .014, h * .96, .05), (xx, y, z + e * d * .02), M('rubber', shade(col, .8)), r=.004, seg=1); bolt((xx, y, z + e * (d * .485)), ST, .013, 'z')
            for k in (1, -1): box((.018, .06, .05), (k * .034, y - .01, z + e * d * .50), IR, r=.004)
            cyl(.010, .10, (0, y + .004, z + e * d * .55), ST, 'x', seg=8); tube([(0 + .040 * cos(a), y - .038 + .046 * sin(a), z + e * (d * .55 + .004)) for a in span(-PI * 1.32, PI * .32, 10)], .0115, M('part', '#a8322a'), seg=8, res=2)
    headlamp(s, 'lampL', .080, rim=M('part', '#33302c'), bars=True); mirror(s, 'round', '#cfc7b8')
    # the seat: a pressed pan with a pad on it, on two springs and a pair of links
    w, h, d = s.S['seatL']['size']; x0, y0, z0 = s.S['seatL']['at']; B = y0 - h / 2; py = B + .225; V = M('plastic', '#2f2d2a'); PN = M('part', '#5a554c')
    with at('seatL'):
        def pan(u, v): a, b = 2 * u - 1, v; return [x0 + a * (w * .47 - .035 * smooth(.6, 1, b) - .02 * (1 - smooth(0, .25, b))), py + .045 * abs(a) ** 3 * (1 - .6 * b) + .075 * (1 - smooth(0, .30, b)) ** 1.5 - .018 * smooth(.80, 1, b) + .010 * math.exp(-(a / .16) ** 2) * smooth(.45, .9, b), z0 - d / 2 + .055 + b * (d - .10)]
        sheet(pan, [0, .04, .14, .27, .4, .5, .6, .73, .86, .96, 1], [0, .04, .10, .17, .25, .4, .6, .8, .92, 1], (0, 1, 0), PN, r=.006, deep=.012, back=PN)
        for k in (1, -1): pad((w * .37, .040, d * .60), (x0 + k * w * .195, py + .026, z0 + .045), V, (0, 0, k * 5), r=.45, n=4, puff=.006); [ball(.009, (x0 + k * w * .195, py + .049, z0 + zz), V, (1, .4, 1), 6) for zz in (-.02, .11)]
        def back_(u, v): a = 2 * u - 1; return [x0 + a * (w * .42 - .05 * v ** 3), py + .10 + .235 * v, z0 - d / 2 + .062 - .045 * v + .060 * a * a]
        sheet(back_, [0, .05, .2, .35, .5, .65, .8, .95, 1], [0, .08, .5, .92, 1], (0, 0, 1), PN, r=.006, deep=.012, back=PN)
        for i in range(4): a = (i - 1.5) / 2; pad((w * .195, .165, .034), v3(back_(.5 + a / 2 * .82, .56)) + v3([0, 0, .015]), V, (-10, -a * 26, 0), r=.4, n=2, puff=.004)
        for k in (1, -1):
            sweep([(x0 + k * .105, py - .005, z0 - .12), (x0 + k * .105, py + .02, z0 - d / 2 + .045), (x0 + k * .105, py + .14, z0 - d / 2 + .040)], round_rect(.008, .034, .002, 1), DK, out=(0, 0, 1)); tube([(x0 + k * .085 + .034 * cos(t * TAU * 4), B + .030 + t * .165, z0 - .06 + .034 * sin(t * TAU * 4)) for t in span(0, 1, 32)], .0060, ST, seg=5, res=1); sweep([(x0 + k * .150, B + .020, z0 - .13), (x0 + k * .150, py - .022, z0 + .13)], round_rect(.008, .022, .002, 1), IR, out=(1, 0, 0)); sweep([(x0 + k * .162, B + .020, z0 + .13), (x0 + k * .162, py - .022, z0 - .13)], round_rect(.008, .022, .002, 1), IR, out=(1, 0, 0))
        box((w * .74, .016, d * .66), (x0, B + .012, z0), DK, r=.004); box((w * .74, .014, d * .60), (x0, py - .018, z0), DK, r=.004); cyl(.008, .34, (x0, (B + py) / 2, z0), ST, 'x', seg=8)


from car import _mud
if __name__ == '__main__': run()
