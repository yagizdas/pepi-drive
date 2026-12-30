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


def text_(s, size, at_, mat, flip=False, deep=.0012):
    """raised letters that look forward (flip: backward)"""
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = s; cu.size = size; cu.extrude = deep; cu.offset = .0012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 1; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o = bpy.data.objects.new('x', me); F.put(o, mat); me.transform(__import__('mathutils').Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); take(turn(o, at_, (0, 180 if flip else 0, 0)))


def arched(m, r, y0, ya, h, n=14, c=.045):
    """the outline of a window with a round head: middle m, half width r, from y0, the arch starts at ya and is h high"""
    return [(m - r + c - c * cos(a), y0 + c - c * sin(a)) for a in span(0, PI / 2, 3)] + [(m + r - c + c * sin(a), y0 + c - c * cos(a)) for a in span(0, PI / 2, 3)] + [(m + r * cos(a), ya + h * sin(a)) for a in span(0, PI, n)]


# ------------------------------------------------------------------ the car
@car
def choir():
    """a village bus of about 1955: five round-headed windows a side, a cream line that dips into a V on the face, a mouth like the pipes of a small organ, varnished wood and brass inside"""
    CREAM, WOOD, WOOD2, BRASS, RED = '#e6d7ae', '#8a5f3a', '#6b4629', '#b8924a', '#6d2f2a'; Cr = M('matte', CREAM); Br = M('metal', BRASS)
    zr = -3.24; keep = lambda z, y: .055 * (1 - math.sqrt(max(0, 1 - clamp(1 - (z - zr) / .12) ** 2))) if z - zr < .12 else 0      # the corners at the back are less round than those in front
    s = Form('choir', corner=.12, round=.5, flare=.022, flareW=.13, swage=[(.60, .012, .15)], more=keep, tail=[[0, 1], [0, 0]], gutter=.10, roofP=3.4, roofE=.80, roofR=.03, bowR=.045, bowG=.07, bowF=.075, roll=2.4)
    c = s.c; H = s.H; yg = s.yg; bt = s.belt; dR = s.doors['R'][0]; W_ = lambda z, y: s.up(z, y) + .004; INNER = '#cbb98c'
    ends(s, tail=False); roofpanel(s, liner='#dccfa8'); underside(s); wipers(s); screen(s, 'windscreen'); cabin(s, back=-2.385, wall=False, tunnel=False, carpet='#5f4a33', glove=-.55, radio=True, wood='#8a5030', mat=False); nofloor(s); floorpan(s, -2.385, s.zc + .045, s.floor, M('matte', '#6b5236'), M('part', '#3f3732'))
    sheet(lambda u, v: [(u * 2 - 1) * s.hx(lerp(3.03, 3.199, v)) * .999, s.top((u * 2 - 1) * s.hx(lerp(3.03, 3.199, v)) * .999, lerp(3.03, 3.199, v)), lerp(3.03, 3.199, v)], [0, .02, .1, .3, .5, .7, .9, .98, 1], 2, (0, 1, 0), PAINT(), deep=.02)      # the ledge under the windscreen
    lo, hi, _ = edges(s, 'windscreen'); mid = [lerp(lo(0), hi(0), v) + v3([0, .006, .02]) * (4 * v * (1 - v)) + v3([0, .002, .008]) for v in (0, .25, .5, .75, 1)]; sweep(mid, round_rect(.030, .034, .009, 2), Cr, out=(0, .3, 1))      # the bar between its two halves

    # ---- sides: low panels with a riveted joint, the wall of windows
    n = 5; z0 = zr - .008; w = (1.98 - z0) / n; r = w / 2 - .085
    band = lambda a, b, step=.5: sweep([(s.hw(z, 1.225) + .001, 1.225, z) for z in span(a, b, max(1, round((b - a) / step)))], [(-.006, -.036), (.006, -.034), (.011, -.024), (.008, -.014), (.013, 0), (.008, .014), (.011, .024), (.006, .034), (-.006, .036)], Cr, sharp=30)
    def side(q='L'):                                                   # what both sides share; the left one has a window more in front, the right one the door
        FR = [0, .05, .28, .85, 1]; flank(s, 'quarter' + q, zr, -.65, back=WOOD, step=.32, rows=FR); flank(s, 'mid' + q, -.65, 1.996, back=WOOD, step=.32, rows=FR)
        for z in (-.65,):                                                                                       # a flat strip with rivets over the joint
            sweep([(s.hw(z, y) + .001, y, z) for y in span(s.under(z) + .03, 1.18, 5)], [(-.004, -.020), (.003, -.019), (.004, 0), (.003, .019), (-.004, .020)], PAINT(.95)); [box((.006, .009, .009), (s.hw(z, y) + .004, y, z + e), PAINT(.9), r=0) for y in span(s.under(z) + .06, 1.15, 5) for e in (-.012, .012)]
        for a in s.arches: arch(s, a, lining='#39302a')
        rocker(s, s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s); band(zr + .006, 1.994)
        f = lambda z, y: (W_(z, y), y, z); hs = []; A = [z0 + .004]
        for i in range(n): m = z0 + (i + .5) * w; hs.append(((m - r - .02, m + r + .02, 1.355, 2.275), arched(m, r, 1.375, 1.85, .39))); A += [m - r - .02, m, m + r + .02]
        holed(f, A + [1.992], [bt - .012, 1.355, 1.8, 2.275, yg + .004], hs, (1, 0, 0), M('paint', '#ffffff', 'wall' + q), deep=.034, back=M('matte', INNER))
        for i, (_, L) in enumerate(hs): pane(f, L, (1, 0, 0), 'window%s%d' % (q, i), d=.016, seal=.015, rim=Cr); sweep([(W_(z, 1.80) - .014, 1.80, z) for z in (L[0][0] + .01, L[-1][0] + 2 * r - .01)], round_rect(.014, .012, .003, 1), M('metal', CHROME))      # the bar the upper half tips on
        # wood inside: boards with grooves, a rail, the sill of the windows
        for z in span(-2.30, 1.90, 25): sweep([(s.hw(z, y) - .0215, y, z) for y in span(max(s.under(z) + .03, s.floor), 1.29, 2)], [(.002, -.004), (-.002, -.003), (-.002, .003), (.002, .004)], M('matte', shade(WOOD, .55)), caps=False)
        e = 1.98; sweep([(s.hw(z, bt) - .072, bt + .010, z) for z in span(-2.38, e, 12)], round_rect(.115, .024, .009, 2), M('matte', WOOD2)); sweep([(s.hw(z, .98) - .028, .98, z) for z in span(-2.38, e, 10)], round_rect(.018, .055, .006, 1), M('matte', WOOD2))
        # the brass rail with its rings
        rod((.86, 2.21, -2.25), (.86, 2.21, 1.90), .012, Br, 8)
        for z in (-2.2, -.9, .45, 1.82): rod((.86, 2.21, z), (.90, 2.37, z), .009, Br, 6)
        for i in range(6): z = -2 + i * .72; box((.006, .10, .026), (.86, 2.155, z), M('plastic', RED), r=0); ring(.046, .0075, (.86, 2.065, z), M('plastic', CREAM), 'x', seg=12, n=5)
    with half(): side(); sweep([(W_(1.994, y) - .042, y, 1.994) for y in (bt, yg)], round_rect(.018, .060, .006, 1), M('matte', INNER))
    flank(s, 'fenderL', 1.996, s.zf, back=WOOD, step=.2, rows=[0, .05, .28, .85, 1]); band(1.996, s.zf - .003); sweep([(s.hw(z, bt) - .072, bt + .010, z) for z in span(1.985, 3.0, 4)], round_rect(.115, .024, .009, 2), M('matte', WOOD2)); sweep([(s.hw(z, .98) - .028, .98, z) for z in span(1.985, 3.0, 4)], round_rect(.018, .055, .006, 1), M('matte', WOOD2))
    for z in (-.65, 1.996): k = -1 if z < 0 else 1; [sweep([(e * (s.hw(z, y) - .024), y, z) for y in span(max(s.under(z) + .03, s.floor), 1.30, 3)], round_rect(.010, .045, .003, 1), M('matte', WOOD2), out=(e, 0, 0)) for e in ((1, -1) if k < 0 else (1,))]      # laths over the joints
    for z in span(2.075, 2.95, 5): sweep([(s.hw(z, y) - .0215, y, z) for y in span(max(s.under(z) + .03, s.floor), 1.29, 2)], [(.002, -.004), (-.002, -.003), (-.002, .003), (.002, .004)], M('matte', shade(WOOD, .55)), caps=False)
    # the window beside the driver: its front edge leans with the windscreen
    La = 1.05; f = lambda a, y: (lambda z: (W_(z, y), y, z))(1.996 + a / La * (s.zA(y) - .040 - 1.996)); L = [(.545 + x, 1.80 + y) for x, y in round_rect(.80, .84, .07, 4)]
    holed(f, [0, .12, .545, .97, La], [bt - .012, 1.36, 1.6, 1.8, 2.0, 2.24, yg + .004], [((.12, .97, 1.36, 2.24), L)], (1, 0, 0), M('paint', '#ffffff', 'wallL'), deep=.034, back=M('matte', INNER)); pane(f, L, (1, 0, 0), 'windowL', d=.016, seal=.015, rim=Cr); sweep([v3(f(.60, y)) - v3([.014, 0, 0]) for y in (1.385, 2.215)], round_rect(.018, .022, .004, 1), M('metal', CHROME))
    with right():
        flank(s, 'fenderR', dR['z1'], s.zf, back=WOOD, step=.2, rows=[0, .05, .28, .85, 1]); band(dR['z1'] + .004, s.zf - .003); post(s, lambda y: 1.996, lambda y: s.zA(y) - .025, dR['top'] + .004, yg + .004, wide=.003); post(s, lambda y: min(dR['z1'] + .002, s.zA(y) - .070), lambda y: s.zA(y) - .022, bt - .012, dR['top'] + .010, wide=.002)
        jamb(s, dR['z0'] - .035, w=.05); jamb(s, dR['z1'] + .04, w=.05); box((.16, .012, dR['z1'] - 2.42), (s.hw(2.6, .46) - .10, s.floor + .008, (2.42 + dR['z1']) / 2), M('metal', '#a08a5c'), r=.004)
        tube([(.58, s.floor, 1.80), (.58, 1.30, 1.80), (.62, 1.36, 1.80), (.92, 1.36, 1.80), (.95, 1.34, 1.80)], .016, Br, seg=9, res=4); rod((.58, 1.30, 1.80), (.58, 2.45, 1.80), .016, Br, 9); lathe([(.045, 0), (.040, .008), (.020, .014), (.017, .03)], (.58, s.floor + .002, 1.80), Br, seg=12); sheet(lambda u, v: [lerp(.60, .95, u), lerp(.60, 1.24, v), 1.80], [0, .08, .5, .92, 1], [0, .05, .5, .95, 1], (0, 0, 1), M('matte', WOOD), deep=.014, back=M('matte', WOOD))      # a pole to hold on to, and a board against the draught
    with half(): tube([(.80, H + a, z) for z, a in ((-2.42, -.04), (-2.40, .028), (2.02, .028), (2.04, -.04))], .011, M('metal', STEEL), seg=8, res=3); [cyl(.009, .05, (.80, H + .002, z), M('part', IRON), seg=6) for z in (-1.3, -.2, .9)]

    # ---- the back: round window, the frame of the engine flap, lamps
    Zt = lambda x: -3.25 - .05 * (1 - min(1, abs(x)) ** 2)
    def X(y):
        if y <= s.ys(zr): return s.hw(zr, y) - .004
        if y < bt: t = (y - s.ys(zr)) / s.drop; h, o = s.hx(zr), s.xt(zr); return max(h + (o - h) * max(0, 1 - t ** s.roll) ** (1 / s.roll), W_(zr, bt)) - .004
        return W_(zr, y) - .004
    def f(a, b): x = a * X(min(b, yg)); y = b if b < yg else yg + (b - yg) / .1 * max(.0005, s.roof(a, 0)[1] - yg - .003); return (x, y, Zt(x))
    L = [(x / .93, y) for x, y in arched(0, .63, 1.60, 1.94, .30, 16)]; holed(f, [-1, -.985, -.93, -.75, -.36, 0, .36, .75, .93, .985, 1], [1.258, 1.27, 1.285, 1.30, 1.313, 1.3195, 1.33, 1.45, 1.57, 1.75, 1.94, 2.10, 2.27, 2.36, yg, yg + .05, yg + .1], [((-.75, .75, 1.57, 2.27), L)], (0, 0, -1), M('paint', '#ffffff', 'tail'), deep=.03, back=M('matte', INNER)); pane(f, L, (0, 0, -1), 'rearwindow', d=.016, seal=.015, rim=Cr)
    low = lambda: sheet(lambda u, v: (lambda y: (lambda x: [x, y, Zt(x)])(lerp(.806, X(y), u)))(lerp(.335, 1.254, v)), [0, .5, .9, 1], [0, .1, .3, .6, .85, 1], (0, 0, -1), M('paint', '#ffffff', 'tail'), deep=.03, back=M('matte', PRIMER))
    low()
    with right(): low()
    box((1.62, .07, .05), (0, .345, -3.262), M('part', '#2b2725'), r=.010); tail_lamp(s, [(k * .845, .98, .074, .074) for k in (1, -1)], z=-.024); number_plate(s, 'CHOIR', y=1.42, lift=.066)
    with half():
        p = (.845, .80, Zt(.845)); lathe([(.001, -.012), (.018, -.010), (.024, -.004), (.025, .004)], p, M('plastic', '#c98a34'), 'z', seg=12); ring(.027, .004, p, M('metal', CHROME), 'z', seg=14, n=5); sweep([(x, 1.262 + .0, Zt(x) - .003) for x in span(0, .84, 6)], round_rect(.012, .014, .004, 1), PAINT(.95), out=(0, 0, -1))
    sweep([(x, 1.545, Zt(x) - .001) for x in span(-.862, .862, 12)], [(-.004, -.016), (.006, -.014), (.010, 0), (.006, .014), (-.004, .016)], Cr, out=(0, 0, -1), sharp=30)

    # ---- the face: the cream line dips to a badge, under it the pipes of an organ, lamps on the corners
    nx = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); we = s.hw(s.zf, 1.225) * .998; dip = lambda x: 1.225 - .175 * (1 - smooth(.04, .74, abs(x)))
    Xs = [k * we for k in (-1, -.994, -.98, -.96, -.93, -.89)] + span(-.70, .70, 18) + [k * we for k in (.89, .93, .96, .98, .994, 1)]; nn = lambda i, p: (lambda x: unit(np.cross(nx(x + .004, dip(x)) - nx(x - .004, dip(x)), nx(x, dip(x) + .01) - nx(x, dip(x) - .01))))(clamp(Xs[i], -we + .005, we - .005))
    sweep([nx(x, dip(x), .001) for x in Xs], [(-.006, -.036), (.006, -.034), (.011, -.024), (.008, -.014), (.013, 0), (.008, .014), (.011, .024), (.006, .034), (-.006, .036)][::-1], Cr, out=nn, sharp=30)
    b = nx(0, 1.055, .012); lathe([(.001, .010), (.052, .009), (.060, .005), (.063, -.004), (.060, -.02)], b, Br, 'z', seg=22); b = b + v3([0, 0, .010]); D = M('matte', '#3b2a1c'); ball(.013, b + v3([.016, -.022, 0]), D, (1.25, .85, .35), 8); rod(b + v3([.003, -.020, .001]), b + v3([.003, .032, .001]), .003, D, 5); tube([b + v3([.003, .032, .001]), b + v3([-.012, .020, .001]), b + v3([-.018, .004, .001])], .0042, D, seg=5, res=3)      # a note on the badge
    ro = .43; arc = lambda x: .70 + .215 * math.sqrt(max(0, 1 - (x / ro) ** 2)); Lg = [(-ro, .635)] + [(ro * -cos(a), arc(ro * cos(a))) for a in span(0, PI, 18)] + [(ro, .635)]
    skin(lambda u, v: nx((u - .5) * 2 * ro * .995, lerp(.637, arc((u - .5) * 2 * ro * .995), v), .004), 14, 3, (0, 0, 1), M('matte', '#0d0b0a')); sweep([nx(x, y, .005) for x, y in Lg], [(-.012, -.011), (.008, -.011), (.017, -.005), (.018, .003), (.010, .011), (-.012, .011)], Cr, out=(0, 0, 1), closed=True, sharp=50)
    for i in range(-6, 7): x = i * .063; y1 = arc(x) - .030 - .022 * (i % 2); tube([nx(x, .645, .010), nx(x, lerp(.645, y1, .5), .012), nx(x, y1, .010)], .0165, M('metal', '#d8c48e' if i % 2 else '#c9ae6c'), seg=7, res=1); box((.018, .016, .006), nx(x, .690, .026), D, r=0)
    with half():
        x, y, z = s.S['lampL']['at']; lathe([(.060, -.125), (.112, -.118), (.130, -.085), (.137, -.03), (.134, .004), (.124, .012), (.114, .004), (.110, -.06)], (x, y, z), PAINT(), 'z', seg=24, smooth_=60); disc_ = lathe([(.111, -.055), (.001, -.055)], (x, y, z), M('matte', '#14100f'), 'z', seg=14)
        p = nx(.60, .82, .0); lathe([(.001, .022), (.020, .019), (.029, .005), (.030, -.006)], p, M('plastic', '#c98a34'), 'z', seg=14); ring(.032, .005, p, M('metal', CHROME), 'z', seg=16, n=5)
    # the sign on the roof
    y = H + .020; pad((.94, .185, .17), (0, y, 2.835), Cr, r=.16, n=4); sweep([(x, y + yy, 2.922) for x, yy in round_rect(.84, .125, .02, 3)], round_rect(.008, .010, .003, 1), D, out=(0, 0, 1), closed=True); text_('ALL VOICES', .105, (0, y, 2.9215), D); sheet(lambda u, v: [(u - .5) * .98, y + .083 + .016 * (1 - (2 * u - 1) ** 4) - .012 * v, lerp(2.80, 2.965, v)], [0, .04, .2, .5, .8, .96, 1], [0, .5, 1], (0, 1, 0), PAINT(), deep=.010, back=Cr)
    with half(): lathe([(.030, -.05), (.040, -.02), (.034, .006), (.020, .016), (.001, .019)], (.60, H - .025, 2.86), M('plastic', '#c98a34'), 'y', rot=(35, 0, 0), seg=12)

    # ---- inside: the engine lives in a wooden box one can sit on; the aisle; what the seats stand on
    bz = -2.390; nb = 12
    for i in range(nb): x = -.94 + (i + .5) * 1.88 / nb; sheet(lambda u, v: [x + (u - .5) * (1.88 / nb - .004), lerp(.47, 1.205, v), bz], 1, 1, (0, 0, 1), M('matte', shade(WOOD, .9 + .22 * (i * 5 % 4) / 3)), r=.004, deep=.016)
    box((1.88, .70, .012), (0, .84, bz - .022), M('matte', shade(WOOD, .6)), r=0); box((1.90, .034, .80), (0, 1.222, -2.782), M('matte', WOOD2), r=.010, seg=2); box((.30, .012, .07), (0, .60, bz + .004), M('metal', BRASS), r=.003)
    for x in (-.49, .49):
        pad((.86, .085, .50), (x, 1.283, -2.72), M('plastic', RED), r=.32, n=4, puff=.010)
        for i in (-1, 0, 1):
            for z in (-2.83, -2.62): ball(.012, (x + i * .26, 1.334, z), M('plastic', shade(RED, .8)), (1, .4, 1), 5)
    ln = lambda x, m, w_: sheet(lambda u, v: [x + (.5 - u) * w_, s.floor + .005, lerp(-2.36, 2.30, v)], 1, 6, (0, 1, 0), m, r=.003, deep=.006); ln(0, M('rubber', '#3a3028'), .56)
    for i in range(-3, 4): sweep([(i * .072, s.floor + .008, -2.34), (i * .072, s.floor + .008, 2.28)], [(-.004, -.012), (.004, -.007), (.004, .007), (-.004, .012)], M('rubber', '#54463a'), out=(0, 1, 0))
    for q in ('seatL', 'seatR', 'seatBL', 'seatBR', 'seatCL', 'seatCR'):
        x, y, z = s.S[q]['at']; h = y - .425 - s.floor; box((.38, h - .004, .40), (x, s.floor + h / 2, z), M('part', '#3b332e'), r=.008, seg=1)

    # ---- parts
    with right():
        door(s, 'doorR', card=WOOD, handle='lever', arm=False); zm = (dR['z0'] + dR['z1']) / 2
        with at('doorR'):                                              # two leaves that fold: a rubber lip where they meet, a post in the window
            band(dR['z0'] + .008, dR['z1'] - .008); sweep([(s.hw(zm, y) + .001, y, zm) for y in span(s.under(zm) + .02, 1.185, 5)], [(-.004, -.014), (.005, -.012), (.006, 0), (.005, .012), (-.004, .014)], M('rubber', RUBBER)); sweep([(s.up(zm, y) - .012, y, zm) for y in span(bt - .02, dR['top'] - .02, 4)], round_rect(.030, .040, .009, 2), PAINT(name='frame'))
            tube([(s.hw(zm, .95) - .058, .82, zm + .10), (s.hw(zm, .95) - .095, .84, zm + .10), (s.hw(zm, .95) - .095, 1.12, zm + .10), (s.hw(zm, .95) - .058, 1.14, zm + .10)], .011, Br, seg=8, res=3)
            [box((.016, .06, .05), (s.hw(zm, y) + .004, y, zm), M('part', IRON), r=.004) for y in (.72 + .14, 1.10)]
    with at('hood'):
        x0, y0, _ = s.S['hood']['at']; w2, ya, yb = .794, y0 - .425, y0 + .425; f = lambda x, y: (x, y, Zt(x) - .010 - .009 * smooth(.735, .705, abs(x)) * smooth(ya + .055, ya + .085, y) * smooth(yb - .055, yb - .085, y))
        holed(f, [-w2, -w2 + .03, -.735, -.72, -.705, -.55, -.35, -.17, 0, .17, .35, .55, .705, .72, .735, w2 - .03, w2], [ya, ya + .03, ya + .055, ya + .07, ya + .085, .65, .85, 1.05, yb - .085, yb - .07, yb - .055, yb - .03, yb], [], (0, 0, -1), M('paint', '#ffffff', 'hood'), deep=.020, back=M('matte', '#8d8172'))
        for i in range(8):
            y = .585 + i * .066
            for a, b in ((.05, .53), (-.53, -.05)):
                skin(lambda u, v: v3(f(lerp(a, b, u), y - .004 + v * .036)) - v3([0, 0, .002]), 2, 1, (0, 0, -1), M('matte', '#0f0d0c')); sheet(lambda u, v: v3(f(lerp(a, b, u), y + v * .040)) - v3([0, 0, .003 + .024 * (1 - v ** 2) * min(1, 12 * u, 12 * (1 - u))]), [0, .083, .5, .917, 1], [0, .5, 1], (0, .3, -1), PAINT(), hem=False)
        sweep([v3(f(x, 1.135)) for x in span(-.69, .69, 8)], [(-.004, -.026), (.005, -.024), (.009, -.012), (.006, 0), (.009, .012), (.005, .024), (-.004, .026)], Cr, out=(0, 0, -1), sharp=30)
        lathe([(.001, .016), (.020, .014), (.028, .003), (.029, 0)], v3(f(0, .515)), Br, '-z', seg=14); tube([v3(f(0, .515)) + v3([a, b, -d]) for a, b, d in ((0, 0, .012), (0, 0, .030), (.045, 0, .036), (.10, 0, .034))], .009, Br, seg=8, res=3)
        for k in (1, -1): box((.10, .045, .024), (k * .53, yb - .024, Zt(.53) - .016), M('part', IRON), r=.005); cyl(.009, .11, (k * .53, yb - .002, Zt(.53) - .016), M('metal', '#7f786c'), 'x', seg=8); sweep([(k * x, y, Zt(x) + .016) for x, y in ((.62, .46), (.62, 1.17))], round_rect(.024, .05, .006, 1), M('matte', '#7f7466'), out=(0, 0, 1))
        for y in (.46, 1.17): sweep([(x, y, Zt(x) + .015) for x in span(-.66, .66, 6)], round_rect(.022, .05, .006, 1), M('matte', '#7f7466'), out=(0, 0, 1))
    for q in ('bumperF', 'bumperB'):                                   # a flat bar painted in slanting stripes
        bw, bh, bd = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; sec = [(.10, -.50), (.38, -.50), (.43, -.42), (.46, 0), (.43, .42), (.38, .50), (.10, .50)]; m = 14; p = bw / m; sl = .055; sx = lambda t: clamp(t, -bw / 2, bw / 2)
        with at(q):
            for i in range(-1, m + 1):
                g_ = lambda u, v: (lambda j, k: (lambda o, yy: (lambda xx: [xx, y + yy * bh, z + e * (o * bd - bd * .85 * abs(xx / bw * 2) ** 3.4)])(sx(-bw / 2 + (i + u) * p + sl * yy)))(sec[j][0], sec[j][1]))(round(v * 6), 0)
                P = [[g_(u, v / 6) for u in (0, .5, 1)] for v in range(7)]
                if abs(P[0][2][0] - P[0][0][0]) + abs(P[6][2][0] - P[6][0][0]) < .004: continue
                mesh([a for row in P for a in row], [([j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3] if e > 0 else [j * 3 + k + 3, j * 3 + k + 4, j * 3 + k + 1, j * 3 + k]) for j in range(6) for k in range(2)], M('matte', CREAM if i % 2 else '#3b332e'), 25)
            sheet(lambda u, v: [(u * 2 - 1) * bw / 2, y + (v - .5) * bh * .98, z + e * (bd * .22 - bd * .85 * abs(u * 2 - 1) ** 3.4)], 14, 1, (0, 0, -e), M('part', '#4b4038'), r=.003, deep=.004)
        with at(q, half=True):
            box((.05, .06, .12), (bw * .28, y, z - e * bd * .22), M('part', IRON), r=.004); cyl(.016, .010, (bw * .28, y, z + e * (bd * .455 - bd * .85 * .56 ** 3.4)), M('metal', STEEL), 'z', seg=8)
            box((.004, bh * .96, .05), (bw / 2 - .001, y, z + e * (bd * .22 - bd * .85)), M('matte', '#3b332e'), r=.001)
    headlamp(s, 'lampL', .100, rim=Cr); x, y, z = s.S['lampL']['at']
    with at('lampL'):
        for a in (0, 90): box((.012, .176, .003), (x, y, z + .0555), M('plastic', '#1d1a18'), rot=(0, 0, a), r=.001)      # tape across the glass
    mirror(s, 'box', '#2b2725')
    # a seat of the bus: striped cloth on a tubular frame, a rail for those behind
    w, h, d = s.S['seatL']['size']; x0, y0, z0 = s.S['seatL']['at']; B = y0 - h / 2; t = math.radians(8); T1, T2 = '#3f6d68', '#d6b25a'; rest = .50; cy = B + .235; Rr = lambda p: (x0 + p[0], cy + .06 + p[1] * cos(t) - p[2] * sin(t), z0 - d / 2 + .145 - p[1] * sin(t) * 1.0 - p[2] * 0 + p[2] * cos(t))
    with at('seatL'):
        k = 7; sw = (w - .02) / k
        for i in range(k): m = M('plastic', T1 if i % 2 == 0 else T2); xx = (i + .5) * sw - (w - .02) / 2; pad((sw * 1.05, .125, d - .08), (x0 + xx, cy, z0 + .03), m, rot=(-3, 0, 0), r=.28, n=2, puff=.004); pad((sw * 1.05, rest, .095), Rr((xx, rest / 2, 0)), m, rot=(-8, 0, 0), r=.24, n=2, puff=.004)
        Cm = M('metal', '#c9c2b0'); tube([Rr((sx_ * (w / 2 - .004), yy, -.030)) for sx_, yy in ((-1, -.10), (-1, rest * .8), (-1, rest + .02), (-.75, rest + .065), (.75, rest + .065), (1, rest + .02), (1, rest * .8), (1, -.10))], .0125, Cm, seg=8, res=3)
        sheet(lambda u, v: Rr(((u - .5) * w * .90, lerp(.02, rest * .95, v), -.052)), [0, .05, .5, .95, 1], [0, .05, .5, .95, 1], (0, 0, -1), M('matte', WOOD), deep=.012); box((w * .92, .024, d - .12), (x0, cy - .072, z0 + .03), M('matte', WOOD2), r=.006, seg=2)
        for sx_ in (1, -1):
            tube([(x0 + sx_ * w * .42, cy - .08, z0 + d / 2 - .06), (x0 + sx_ * w * .42, B + .03, z0 + d / 2 - .05), (x0 + sx_ * w * .42, B + .012, z0 + d / 2 - .08), (x0 + sx_ * w * .42, B + .012, z0 - d / 2 + .10), (x0 + sx_ * w * .42, B + .03, z0 - d / 2 + .07), (x0 + sx_ * w * .42, cy - .08, z0 - d / 2 + .09)], .012, M('part', '#3b332e'), seg=6, res=2)


run()
