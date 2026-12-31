import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car import _raw as _raw_
from car_shiv import loft, letters, stitch, screw, cushion, piping, sew, instead
import car as _c


# small things are plain: nobody counts the edges of a clip
def box(size, at_, mat, rot=(0, 0, 0), r=.004, seg=1, taper=1.):
    r = 0 if max(size) < .07 or sorted(size)[1] < .026 else r; return take_(F.boxy((size[0], size[2], size[1]), mat=mat, r=min(r, min(size) * .45), seg=seg, taper=taper), 100 if r else 42, at_, rot)
def take_(o, sharp, at_=None, rot=(0, 0, 0)): o['sharp'] = sharp; return take(turn(o, at_, rot) if at_ is not None else o)
ROT = {'y': (0, 0, 0), 'x': (0, 0, -90), 'z': (90, 0, 0), '-z': (-90, 0, 0)}
def tube(pts, rad, mat, seg=8, res=5, closed=False, smooth_=True, radii=None):
    q = F.S.detail; F.S.detail = True; o = few(F.tube, [g(p) for p in pts], rad, mat, seg=min(seg, 4 if rad < .005 else 5 if rad < .0095 else 6 if rad < .0145 else 8), res=min(res, 3 if rad > .007 else 2) if len(pts) < 9 else 1, closed=closed, smooth=smooth_, radii=radii); F.S.detail = q; return take_(o, 100 if rad < .03 else 50)
def rod(a, b, rad, mat, seg=8): return tube([a, b], rad, mat, seg=seg, res=1, smooth_=False)
def plate(pts, t, at_, mat, rot=(0, 0, 0), r=.0015, holes=()): return take_(F.slab([(x, y) for x, y in pts], t, mat=mat, axis='y', r=r, holes=holes), 100 if r else 42, at_, rot)
def lathe(pts, at_, mat, axis='y', rot=None, seg=20, smooth_=50): m = max(p[0] for p in pts); return take_(few(F.lathe, pts, mat=mat, seg=min(seg, 7 if m < .016 else 10 if m < .042 else 14 if m < .10 else seg), smooth=smooth_), max(smooth_, 75 if m < .03 else 0), at_, rot or ROT[axis])
def cyl(rad, h, at_, mat, axis='y', rot=None, top=None, r=.002, seg=16): r = 0 if rad < .03 else r; return take_(few(F.cyl, rad, h, mat=mat, top=top, r=r, seg=min(seg, 6 if rad < .010 else 8 if rad < .025 else 14), bseg=1), 100 if r else 62, at_, rot or ROT[axis])
def ring(R, r, at_, mat, axis='y', rot=None, seg=24, n=6): return take_(few(F.torus, R, r, mat=mat, seg=min(seg, 9 if R < .025 else 18), n=min(n, 4 if r < .007 else 5)), 100, at_, rot or ROT[axis])
def ball(rad, at_, mat, scale=(1, 1, 1), seg=14): return take_(few(F.ball, rad, mat=mat, scale=(scale[0], scale[2], scale[1]), seg=min(seg, 8 if rad < .02 else 12), rings=max(5, seg // 2)), 80, at_)


# ------------------------------------------------------------------ helpers of this file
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


def _h(*a): v = math.sin(sum(x * k for x, k in zip(a, (127.1, 311.7, 74.7)))) * 43758.5453; return v - math.floor(v)
def noise(x, y, z=0.):
    i, j, k = math.floor(x), math.floor(y), math.floor(z); f = [t * t * (3 - 2 * t) for t in (x - i, y - j, z - k)]
    return sum(_h(i + a, j + b, k + c) * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2]) for a in (0, 1) for b in (0, 1) for c in (0, 1))
def mix(a, b, t): return '#' + ''.join('%02x' % int(clamp(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), t), 0, 255)) for i in (1, 3, 5))
def grime(p, n):
    """the paint of a slab: patchy, mud below, rust running down from the slits"""
    k = .16 * noise(p[0] * 3 + p[2] * 3, p[1] * 1.6, p[2]) + .34 * (1 - smooth(1.0, 1.42, p[1])) + .22 * smooth(.62, .8, noise(p[2] * 7 + p[0] * 7, p[1] * .9, 4)) * smooth(1.8, 1.2, p[1]); return mix('#ffffff', '#8a6446', clamp(k))
def rusty(a, b, s=5.): return lambda p, n: mix(a, b, smooth(.42, .78, noise(p[0] * s, p[1] * s, p[2] * s)))
def crete(p, n): return mix('#8d877b', '#5f594f', noise(p[0] * 23, p[1] * 23, p[2] * 23))
X, Y, Z = 'x', 'y', 'z'
def place(ax, base, sg): return {X: lambda a, b, o: (base + sg * o, b, a), Z: lambda a, b, o: (a, b, base + sg * o), Y: lambda a, b, o: (a, base + sg * o, b)}[ax]      # a, b: along the slab, o: outwards. x: a = z, b = y.  z: a = x, b = y.  y: a = x, b = z
def out_(ax, sg): return {X: (sg, 0, 0), Y: (0, sg, 0), Z: (0, 0, sg)}[ax]
def lines(a, b, step, more=()):
    l = sorted({a, b, *[m for m in more if a < m < b]}); r = [l[0]]
    for q in l[1:]: n = max(1, round((q - r[-1]) / step)); o = r[-1]; r += [lerp(o, q, i / n) for i in range(1, n + 1)]
    return r
def rect(a0, a1, b0, b1, r=.012): return [((a0 + a1) / 2 + x, (b0 + b1) / 2 + y) for x, y in round_rect(a1 - a0, b1 - b0, r, 2)]
def panel(ax, base, sg, a0, a1, b0, b1, mat, off, deep=.026, holes=(), back=None, step=.21, r=.004):
    """one steel plate, with rolled edges and rectangular openings"""
    P = place(ax, base, sg); H = [((h[0] - .02 * k, h[1] + .02 * k, h[2] - .02, h[3] + .02), rect(*h)) for h in holes for k in [(h[1] - h[0]) / (h[3] - h[2])]]; A = lines(a0, a1, step, [v for h, _ in H for v in h[:2]]); B = lines(b0, b1, step, [v for h, _ in H for v in h[2:]])
    holed(lambda a, b: P(a, b, off), A, B, H, out_(ax, sg), mat, r=r, deep=deep, back=back)
def band(ax, base, sg, a0, a1, b0, b1, inner=False, step=.30):
    """the concrete that shows at an edge, a little uneven, between the two steels"""
    P = place(ax, base, sg); c = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]; L = []
    for i in range(4): p, q = c[i], c[(i + 1) % 4]; n = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / step)); L += [(lerp(p[0], q[0], k / n), lerp(p[1], q[1], k / n)) for k in range(n)]
    d = 1 if inner else -1; e = lambda q, lo, hi: -1 if abs(q - lo) < 1e-6 else 1 if abs(q - hi) < 1e-6 else 0; A = [(e(a, a0, a1), e(b, b0, b1)) for a, b in L]; J = [.0015 + .006 * _h(a * 9, b * 7, base) for a, b in L]
    sweep([P(a + d * j * x, b + d * j * y, 0) for (a, b), (x, y), j in zip(L, A, J)], [(-.016, -.050), (0, -.050), (0, .050), (-.016, .050)], CON, out=lambda i, p: v3(P(A[i][0] * -d, A[i][1] * -d, 0)) - v3(P(0, 0, 0)), closed=True, sharp=25)
def slab(ax, base, sg, a0, a1, b0, b1, holes=(), paint=None, step=.36):
    """steel, a hand of concrete, steel"""
    panel(ax, base, sg, a0, a1, b0, b1, paint or M('paint', grime), .065, holes=holes, step=step); panel(ax, base, -sg, a0, a1, b0, b1, RAW, .062, deep=.018, holes=holes, step=.6); band(ax, base, sg, a0, a1, b0, b1); [band(ax, base, sg, *h, True) for h in holes]
def weld(a, b, rad=.010, step=.22, mat=None):
    """a bead laid by somebody in a hurry"""
    a, b = v3(a), v3(b); n = max(2, round(float(np.linalg.norm(b - a)) / step)); pts = [a + (b - a) * i / n + (v3([_h(i, 1, a[1]), _h(i, 2, a[2]), _h(i, 3, a[0])]) - .5) * .006 for i in range(n + 1)]; tube(pts, rad, mat or WELD, seg=3, res=1, smooth_=False, radii=[.75 + .5 * _h(i, 5, a[0] + a[2]) for i in range(n + 1)])
def _nut(V):
    bm = bmesh.new(); v = [bm.verts.new(g(q)) for q in V]; n = (len(V) - 1) // 2
    for i in range(n): j = (i + 1) % n; bm.faces.new((v[i], v[j], v[n + j], v[n + i])); bm.faces.new((v[n + i], v[n + j], v[2 * n]))
    return bm
def nut_way(p, ax): return 1 if CUR_WAY[0] is None else CUR_WAY[0]
CUR_WAY = [None]
def nut(p, ax, rad=.021, two=False):
    """a bolt head on a washer"""
    p = v3(p); e, a, b = {X: ((1, 0, 0), (0, 0, 1), (0, 1, 0)), Y: ((0, 1, 0), (1, 0, 0), (0, 0, 1)), Z: ((0, 0, 1), (1, 0, 0), (0, 1, 0))}[ax]; e, a, b = v3(e), v3(a), v3(b); D_ = lambda n, r, h, k: [p + e * h * k + (a * cos(t) + b * sin(t)) * r for t in span(.3, TAU + .3, n)[:-1]]
    for k in ((1, -1) if two else (nut_way(p, ax),)): take_(F._obj(_nut(D_(7, rad * 1.3, -.002, k) + D_(7, rad * .85, .010, k) + [p + e * .014 * k]), STL if rad > .012 else IRN, (0, 0, 0), (0, 0, 0), 100), 100)
def patch(ax, base, sg, pts, off, t, mat, bead=True, nuts=(), rad=.016, bev=.005):
    """a second plate laid on the first, cut to any outline, welded all round"""
    P = place(ax, base, sg); ca, cb = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); inn = [(a - bev * (1 if a > ca else -1), b - bev * (1 if b > cb else -1)) for a, b in pts]; loft([[P(a, b, off - .004) for a, b in pts], [P(a, b, off + t - bev) for a, b in pts], [P(a, b, off + t) for a, b in inn]], mat, sharp=25)
    if bead: [weld(P(*pts[i], off + .002), P(*pts[(i + 1) % len(pts)], off + .002), .009, .16) for i in range(len(pts))]
    for a, b in nuts: nut(P(a, b, off + t + .003), ax, rad)
def octa(a0, a1, b0, b1, c, d=None): d = d or c; return [(a0 + c, b0), (a1 - c, b0), (a1, b0 + d), (a1, b1 - d), (a1 - c, b1), (a0 + c, b1), (a0, b1 - d), (a0, b0 + d)]
def angle(a, b, out, mat, w=.055, t=.009): sweep([a, b], [(-t, -t), (w, -t), (w, 0), (0, 0), (0, w), (-t, w)], mat, out=out, sharp=30)
def channel(a, b, out, mat, w=.07, h=.045): sweep([a, b], [(-.004, -w / 2), (h, -w / 2), (h, -w / 2 + .010), (h - .024, -w / 2 + .012), (h - .024, w / 2 - .012), (h, w / 2 - .010), (h, w / 2), (-.004, w / 2)], mat, out=out, sharp=30)
def beam(pts, w, h, mat, out=(0, 1, 0), r=.018): sweep(pts, round_rect(h, w, r, 2), mat, out=out)
def chain_(pts, mat, rad=.0042, size=.030):
    """links along a line, every second one turned"""
    P = [v3(p) for p in pts]; L = [0.]
    for p, q in zip(P, P[1:]): L.append(L[-1] + float(np.linalg.norm(q - p)))
    A = lambda l: v3([np.interp(l, L, [p[i] for p in P]) for i in range(3)]); n = max(2, round(L[-1] / (size * .72)))
    for i in range(n):
        c, d = A((i + .5) / n * L[-1]), unit(A(min(L[-1], (i + .9) / n * L[-1])) - A(max(0, (i + .1) / n * L[-1]))); o = unit(np.cross(d, v3([.3, .2, 1]))); s = o if i % 2 else np.cross(d, o); tube([c + d * x * size * .5 + s * y * size * .27 for x, y in ((1, .0), (.62, .9), (-.62, .9), (-1, 0), (-.62, -.9), (.62, -.9))], rad, mat, seg=4, res=1, closed=True)
def caged(p, ax, sg, rad=.050, high=.085):
    """a lamp of a ship: cast foot, glass, four wires"""
    P = place(ax, 0, sg); e = v3(P(0, 0, 1)); rot = {X: (0, 0, -90 * sg), Y: (0, 0, 0) if sg > 0 else (180, 0, 0), Z: (90 * sg, 0, 0)}[ax]; p = v3(p); lathe([(rad * 1.25, 0), (rad * 1.25, .012), (rad * 1.05, .020), (rad * .8, .022), (.001, .022)], p, IRN, rot=rot, seg=16); lathe([(rad * .74, .018), (rad * .72, high * .6), (rad * .45, high * .92), (.001, high)], p, M('glass', '#d9d2b4', 'lens'), rot=rot, seg=14); lathe([(rad * .2, .020), (rad * .34, high * .4), (rad * .2, high * .68), (.001, high * .72)], p, M('matte', '#efe3bd'), rot=rot, seg=8)
    a, b = v3(P(1, 0, 0)) - v3(P(0, 0, 0)), v3(P(0, 1, 0)) - v3(P(0, 0, 0))
    for k in range(3): t = k * PI / 3 + .3; q = a * cos(t) + b * sin(t); tube([p + q * rad + e * .016, p + q * rad + e * high * .75, p + e * (high + .010), p - q * rad + e * high * .75, p - q * rad + e * .016], .0035, IRN, seg=5, res=2)
    tube([p + e * high * .55 + (a * cos(t) + b * sin(t)) * (rad + .002) for t in span(0, TAU, 12)[:-1]], .0035, IRN, seg=5, res=1, closed=True)
def quilt(ax, base, sg, a0, a1, b0, b1, mat, nu, nv, hooks=4):
    """a removal man's blanket on hooks: sewn in lozenges, sagging between its eyes, hanging in shallow folds"""
    P = place(ax, base, sg); w = a1 - a0
    def f(u, v): a = lerp(a0, a1, u); top = b1 - .022 * abs(sin(u * (hooks - 1) * PI)) ** 1.2; b = lerp(b0 + .012 * sin(u * 9), top, v); pf = abs(sin((a + b) / .13 * PI)) * abs(sin((a - b) / .13 * PI)); return P(a, b, .010 + .011 * pf ** .5 + .016 * (1 - v) * (.5 + .5 * sin(u * w * 26)))
    sheet(f, nu, nv, v3(P(0, 0, 1)) - v3(P(0, 0, 0)), mat, r=.004, deep=.009)
    for i in range(hooks): q = f(clamp(i / (hooks - 1), .02, .98), .965); rot = {X: (0, 0, -90 * sg), Z: (90 * sg, 0, 0)}[ax]; lathe([(.010, .006), (.014, .004), (.014, -.004)], q, M('metal', '#a08a55'), rot=rot, seg=10); nut(v3(q) + (v3(P(0, 0, 1)) - v3(P(0, 0, 0))) * .002, ax, .0075)


RAW = WELD = IRN = STL = DRK = CON = None
SLITS = [('0', -.98, .1, -.32), ('1', .1, 1.36, .74), ('2', -2.12, -.98, -1.34)]


@car
def foreman():
    """a bulldozer walled in with slabs of steel and concrete, in a shed, by people who had one winter. Every slab is a part of its own ('piece:...'): the wave takes them off one by one (mods/escape.js)"""
    global RAW, WELD, IRN, STL, DRK, CON
    s = Form('foreman'); c = s.c; fl = s.floor; RAW = M('part', '#635b52'); WELD = M('part', '#5a4c40'); IRN = M('part', '#3d3732'); STL = M('metal', '#8f887c'); DRK = M('part', '#282523'); YEL = M('part', '#b98c2c'); YE2 = M('part', '#c9982a'); BLK = M('part', '#1d1916'); RUB = M('rubber', '#24211f'); HOSE = M('rubber', '#1b1918'); BRT = M('metal', '#b9b4aa'); CON = M('matte', '#77716a')
    MIN = M('part', '#8c4a35'); GRN = M('part', '#4d5f4c'); BLU = M('part', '#556a74'); OAK = lambda k=1.: M('wood', shade('#8a6238', k)); ROPE = M('cloth', '#a08a62'); BRS = M('metal', '#a8894a')
    side = lambda pts: [(z, y) for z, y in pts]

    # ---- what is under it all: the floor, two long boxes over the tracks, a wall before the engine
    with at('piece:belly'):
        with half():                                                    # its own frame: two girders, a skid of ribbed plate, spring boxes, stub axles
            sweep([(.34, .50, z) for z in (-2.10, 2.50)], round_rect(.104, .09, .008, 1), IRN); [box((.40, .09, .12), (.56, .495, z), IRN, r=.008) for z in (-1.75, -.9, 0, .9, 1.75)]; [box((.05, .10, .06), (.34, .560, z), IRN) for z in (-1.9, -.3, 1.2)]; [cyl(.045, .16, (.70, .475, z), DRK, X, seg=12) for z in (-1.75, 0, 1.75)]
        skin(lambda u, v: [(1 - 2 * u) * .31, .464 + .10 * smooth(.93, 1, v) + .08 * smooth(.05, 0, v), lerp(-2.10, 2.52, v)], 2, [0, .03, .06, .3, .6, .92, .96, 1], (0, -1, 0), RAW); [box((.60, .030, .045), (0, .457, z), IRN, r=.004) for z in span(-1.8, 2.1, 7)]; [cyl(.030, .012, (x, .460, z), STL, seg=8) for x in (-.12, .12) for z in (.45, 1.9)]
        skin(lambda u, v: [(1 - 2 * u) * .69, fl - .045, lerp(-2.13, 1.358, v)], 4, 9, (0, 1, 0), RAW); skin(lambda u, v: [(1 - 2 * u) * .69, fl - .066, lerp(-2.13, 1.352, v)], 2, 4, (0, -1, 0), DRK)
        for i in range(4):                                             # boards to walk on, each from another crate, nailed to laths
            for j, (a, b) in enumerate(((-2.09, -.78 - .04 * i), (-.77 - .04 * i, .60))): x = -.195 + i * .130; box((.122, .026, b - a), (x, fl - .016 + .002 * (i % 2), (a + b) / 2), OAK((.62, .78, .7, .55, .82, .66, .58, .74)[i * 2 + j]), rot=(0, .3 * (i - 1.5), 0), r=.004); [cyl(.0055, .010, (x + q, fl - .003, z), STL, seg=6, r=0) for q in (-.035, .035) for z in (a + .04, b - .04) if (i + j) % 2]
        for z in (-2.0, -1.35, -.70, -.05, .52): box((.56, .022, .05), (0, fl - .036, z), OAK(.5), r=.003)
        with half():
            for z0, z1 in ((-2.08, -1.62), (-1.08, -.60), (-.06, .42)): sheet(lambda u, v: [lerp(.665, .29, u), fl - .036 + .008 * (round(u * 22) % 2), lerp(z0, z1, v)], [i / 22 for i in range(23)], 1, (0, 1, 0), RUB, r=.003, deep=.010)      # ribbed mats before the seats behind
            sheet(lambda u, v: [.70 + .012 * bead_(v), lerp(fl - .06, 1.02, v), lerp(-2.13, 1.34, u)], 6, [0, .2, .3, .4, .6, .7, .8, 1], (-1, 0, 0), RAW, deep=.02)
            for z in span(-1.95, 1.15, 5): angle((.694, fl - .03, z), (.694, 1.01, z), (-1, 0, 0), IRN, w=.04)
            for k, r_ in ((0, .013), (1, .009)): tube([(.664 - k * .002, .71 + k * .034, -2.05), (.664, .71 + k * .034, -.6), (.660, .75 + k * .03, .2), (.645, .87 + k * .03, 1.0), (.56, .96 + k * .03, 1.30)], r_, (HOSE, M('rubber', '#5b2a20'))[k], seg=6, res=2)
            [box((.036, .085, .028), (.674, .728, z), IRN, r=.004) for z in (-1.7, -1.1, -.5)]
        sheet(lambda u, v: [(1 - 2 * u) * .69, lerp(fl - .06, 1.38, v), 1.35], 5, 4, (0, 0, -1), RAW, deep=.025, back=M('part', '#4a413a')); [box((.05, .74, .03), (x, .99, 1.338), IRN, r=.004) for x in (-.30, .32)]
        # where the feet go: a ribbed mat, a plate to stem the left foot against, a heel plate; for the one beside, a sloping board
        sheet(lambda u, v: [lerp(.66, .275, u), fl - .034 + .010 * (round(v * 24) % 2), lerp(.68, 1.18, v)], 1, [i / 24 for i in range(25)], (0, 1, 0), RUB, r=.003, deep=.012); box((.26, .010, .14), (.47, fl - .025, .86), STL, r=.003)
        sheet(lambda u, v: [lerp(-.12, -.66, u), lerp(fl - .030, fl + .16, v), lerp(1.02, 1.30, v)], 1, [0, .15, .16, .3, .31, .46, .47, .62, .63, .78, .79, 1], (0, .9, -.5), M('part', '#6b655c'), r=.004, deep=.014, back=IRN); [box((.50, .010, .014), (-.39, lerp(fl - .030, fl + .16, v) + .007, lerp(1.02, 1.30, v) - .004), STL, (-34, 0, 0), r=.002) for v in (.2, .4, .6, .8)]; [rod((x, fl - .04, 1.29), (x, fl + .15, 1.29), .010, IRN, 6) for x in (-.16, -.62)]
        # what they took along, on the boxes over the tracks
        with half(): box((.316, .010, 2.24), (.861, 1.040, -.52), M('part', '#575049'), r=.003); [box((.010, .040, 2.24), (1.018, 1.058, -.52), IRN, r=0)]      # a tray for it
        def crate(p, sz, k, a=0): box(sz, p, OAK(k), (0, a, 0), r=.004); [box((sz[0] + .012, .030, .035), (p[0], p[1] + q * sz[1] * .32, p[2] + e * sz[2] * .42), OAK(k * .8), (0, a, 0), r=.003) for q in (-1, 1) for e in (-1, 1)]
        crate((-.875, 1.124, .34), (.24, .16, .46), .62); [lathe([(.036, 0), (.037, .004), (.035, .008), (.035, .092), (.037, .096), (.036, .100), (.001, .097)], (-.94 + (i % 2) * .085, 1.204, .19 + (i // 2) * .085 + .01 * (i % 2)), M('metal', ('#b9b4aa', '#a59a86', '#c2bcae')[i % 3]), seg=12) for i in range(4)]
        TB = M('part', '#8a3b2c'); box((.21, .12, .46), (.875, 1.105, -.36), TB, r=.006); loft([[(.875 + x, 1.166 + y, -.36 + k * .228) for x, y in ((-.104, 0), (.104, 0), (.055, .045), (-.055, .045))] for k in (-1, 1)], TB, sharp=20); tube([(.875, 1.205, -.44), (.875, 1.245, -.43), (.875, 1.245, -.29), (.875, 1.205, -.28)], .008, STL, seg=7, res=2); [box((.016, .05, .034), (.767, 1.160, z), STL, r=.003) for z in (-.48, -.24)]      # tools
        for i, (y, a, col) in enumerate(((1.085, 3, '#6a6f5c'), (1.158, -2, '#7d4a3a'), (1.226, 5, '#58646e'))): pad((.25, .072, .40), (.865, y, -1.42), M(('cloth', 'plaid', 'cloth')[i], col), (0, a, 0), r=.30, n=2, puff=.006)      # blankets, folded
        for z in (-1.30, -1.54): sweep([(.985, 1.05, z), (.990, 1.24, z), (.955, 1.268, z), (.775, 1.268, z), (.738, 1.24, z), (.742, 1.05, z)], round_rect(.004, .026, .001, 1), M('leather', '#4a3524'), out=lambda i, p: (p[0] - .865, (p[1] - 1.16) * .5, 0))
        for z in (-1.32,): lathe([(.001, .0), (.088, 0), (.092, .010), (.092, .225), (.080, .250), (.030, .262), (.030, .285), (.026, .290), (.001, .290)], (-.875, 1.036, z), M('part', '#5a6a5c'), seg=16); ring(.092, .004, (-.875, 1.13, z), IRN, seg=16, n=4); tube([(-.875, 1.290, z - .055), (-.875, 1.352, z - .045), (-.875, 1.352, z + .045), (-.875, 1.290, z + .055)], .006, STL, seg=6, res=2)      # water

    # ---- the sides: three slabs each, a slit at every seat with a shutter over it. What was laid on top came from anywhere
    def slit(m, f):
        for y in (1.768, 2.012): box((.040, .034, .70), (f + .014, y, m), IRN, r=.005)
        for k in (1, -1): box((.040, .212, .034), (f + .014, 1.89, m + k * .333), IRN, r=.005)
        sheet(lambda u, v: [f + .010 + .112 * v, 2.046 + .052 * v, lerp(m - .34, m + .34, u)], [0, .5, 1], [0, 1], (0, 1, 0), RAW, r=.003, deep=.012, back=IRN); [cyl(.013, .10, (f + .010, 2.046, m + q), STL, Z, seg=8) for q in (-.24, 0, .24)]; [weld((f + .034, 2.058, m + q - .06), (f + .034, 2.058, m + q + .06), .006) for q in (-.24, .24)]
        for k in (1, -1): rod((f + .030, 1.985, m + k * .328), (f + .108, 2.084, m + k * .328), .0065, STL, 6); ball(.011, (f + .030, 1.985, m + k * .328), IRN, seg=8)
        [box((.014, .030, .010), (f + .118, 2.090, m + q), IRN, r=.002) for q in (-.05, .05)]; cyl(.007, .12, (f + .126, 2.084, m), IRN, Z, seg=7)      # its handle
    for i, z0, z1, m in SLITS:
        with at(f'piece:side{i}L'):
            slab(X, 1.10, 1, z0 + .004, z1 - .004, 1.005, 2.58, [(m - .3, m + .3, 1.79, 1.99)]); f = 1.165; slit(m, f)
            for z in ((z0 + .045,) if i != '1' else (z0 + .045, z1 - .062)): channel((f, 1.02, z), (f, 2.565, z), (1, 0, 0), M('paint', shade('#ffffff', .86))); [nut((f + .024, y, z), X, .012) for y in span(1.10, 2.48, 6)]
            for z in (z0 + .06, z1 - .06): angle((1.032, 1.05, z), (1.032, 2.54, z), (-1, 0, 0), IRN, w=.05)      # inside: irons that hold it up, a rail for the hands, a blanket
            tube([(1.040, 1.705, m - .26), (.985, 1.705, m - .26), (.985, 1.705, m + .26), (1.040, 1.705, m + .26)], .012, BLK, seg=7, res=2); [ring(.0110, .0045, (.985, 1.705, m + q), IRN, Z, seg=8, n=4) for q in (-.17, .17)]
            quilt(X, 1.040, -1, z0 + .115, z1 - .115, 1.075, 1.655, {'0': M('cloth', '#5f6f62'), '1': M('cloth', '#6b4a3c'), '2': M('cloth', '#4f5f70')}[i], 10, 6)
            tube([(1.020, 2.50, z0 + .02), (1.020, 2.50, z1 - .02)], .012, M('part', '#8b867c'), seg=6, res=1); [box((.030, .034, .022), (1.028, 2.50, z), IRN, r=.003) for z in (z0 + .13, z1 - .13)]      # a pipe for the wires
    f = 1.165
    with at('piece:side1L'):                                            # in front: a chamfered plate, rungs, a number with a stencil
        patch(X, 1.10, 1, octa(.215, .54, 1.06, 1.70, .07), .065, .022, MIN, nuts=[(.265, 1.16), (.265, 1.60), (.49, 1.16), (.49, 1.60)]); patch(X, 1.10, 1, octa(.585, 1.235, 1.06, 1.64, .10), .065, .026, M('paint', grime), nuts=[(z, y) for z in (.66, 1.16) for y in (1.15, 1.55)] + [(.91, 1.15), (.91, 1.55)])
        for j in range(3): y = 1.13 + j * .20; tube([(1.183, y + .05, .29), (1.262, y, .29), (1.262, y, .47), (1.183, y + .05, .47)], .013, IRN, seg=7, res=2); box((.030, .012, .15), (1.263, y + .013, .38), STL, r=.003)
        tube([(1.155, 2.22, .30), (1.225, 2.22, .30), (1.225, 2.46, .30), (1.155, 2.46, .30)], .013, IRN, seg=7, res=2); letters('7', (f + .028, 1.35, .91), .36, M('part', '#26221e'), (0, 90, 0), .0015)
        for z, y, l, a in ((.76, 2.30, .56, 0),):                       # a shovel in clips
            rod((1.196, 2.32, .52), (1.196, 2.32, .92), .015, OAK(1.), 8); loft([[(1.196 + d + .018 * abs(q) ** 2, 2.32 + q * w_, z_) for q, d in ((-1, -.004), (-.5, -.004), (0, -.004), (.5, -.004), (1, -.004), (1, .002), (.5, .002), (0, .002), (-.5, .002), (-1, .002))] for z_, w_ in ((.90, .025), (.93, .075), (1.08, .082), (1.15, .05), (1.185, .012))], STL, sharp=35); [box((.045, .050, .022), (1.186, 2.32, z_), IRN, r=.004) for z_ in (.58, .84)]
        caged((1.036, 2.28, .42), X, -1)
        box((.040, .13, .10), (1.018, 2.30, .92), M('part', '#5c6256'), r=.006); tube([(1.020, 2.36, .92), (1.020, 2.50, .92)], .008, HOSE, seg=6, res=1); cyl(.012, .020, (.995, 2.32, .92), BLK, X, seg=8); box((.010, .030, .010), (.986, 2.325, .92), M('plastic', '#c23a2a'), (0, 0, 25), r=.002)
    with at('piece:side0L'):                                            # in the middle: the door of some lorry, its own paint still on it; spare links of the chain
        dz = lambda u: lerp(-.875, .015, u); sheet(lambda u, v: [f + .020 + .012 * smooth(.10, .16, u) * smooth(.90, .84, u) * smooth(.12, .20, v) * smooth(.62, .54, v) - .010 * smooth(.76, .80, v) * smooth(.90, .86, v), lerp(1.055, 1.70, v), dz(u)], [0, .04, .10, .16, .35, .5, .65, .84, .90, .96, 1], [0, .05, .12, .20, .37, .54, .62, .70, .76, .80, .86, .90, .96, 1], (1, 0, 0), GRN, r=.010, deep=.030)
        [weld((f + .002, a[1], a[0]), (f + .002, b[1], b[0]), .010, .16) for a, b in (((-.885, 1.045), (.025, 1.045)), ((.025, 1.045), (.025, 1.71)), ((.025, 1.71), (-.885, 1.71)), ((-.885, 1.71), (-.885, 1.045)))]
        lathe([(.034, .002), (.038, .010), (.030, .014), (.026, .008), (.001, .007)], (f + .010, 1.59, -.72), IRN, X, seg=14); box((.016, .022, .13), (f + .030, 1.592, -.68), STL, r=.006); letters('HAUL', (f + .032, 1.30, -.43), .17, M('matte', '#b9ae8c'), (0, 90, 0), .001, space=1.05)
        for j in range(2):                                              # two links under a clamp
            y = 2.215 + j * .180; box((.030, .150, .50), (f + .016, y, -.44), M('part', '#5e564c'), r=.004); box((.038, .024, .50), (f + .046, y + .042, -.44), M('part', '#6e665a'), r=.006); [cyl(.017, .018, (f + .036, y - .030, -.44 + q), IRN, X, seg=8) for q in (-.18, .18)]
        for z in (-.52, -.36): box((.014, .42, .040), (f + .070, 2.305, z), IRN, r=.003); [nut((f + .078, y, z), X, .013) for y in (2.115, 2.490)]; [box((.075, .018, .040), (f + .036, y, z), IRN, r=.003) for y in (2.103, 2.507)]
        CH_ = M('matte', '#cfc8b6'); tick = lambda y, z, dy, dz, x=1.0362: mesh([(x, y - dy, z - dz - .0026), (x, y - dy, z - dz + .0026), (x, y + dy, z + dz + .0026), (x, y + dy, z + dz - .0026)], [(3, 2, 1, 0)], CH_)      # they counted the days
        [tick(2.29 + .004 * _h(i), -.80 + i * .020, .035, .003 * _h(i, 2)) if i % 5 < 4 else tick(2.29, -.80 + i * .020 - .050, .022, .042, 1.0350) for i in range(17)]; [tick(2.18, -.80 + i * .020, .035, .004 * _h(i, 5)) for i in range(3)]
        box((.022, .030, .40), (1.028, 2.40, -.30), OAK(.6), r=.004); [tube([(1.020, 2.40, z), (.985, 2.385, z), (.978, 2.405, z)], .0045, STL, seg=5, res=2) for z in (-.44, -.30, -.16)]
    with at('piece:side2L'):                                            # behind: sheet from a roof, a diagonal strap, a vent, the lid over the filler
        sheet(lambda u, v: [f + .016 + .011 * (0, 1, 1, 0, -1, -1)[round(u * 30) % 6], lerp(2.10, 2.50, v), lerp(-1.90, -1.03, u)], 30, 1, (1, 0, 0), M('part', '#8d8a82'), r=.002, deep=.012); [nut((f + .018, y, z), X, .014) for y in (2.14, 2.46) for z in (-1.86, -1.47, -1.09)]
        patch(X, 1.10, 1, [(-1.80, 1.06), (-1.06, 1.06), (-1.06, 1.42), (-1.24, 1.68), (-1.62, 1.68), (-1.80, 1.50)], .065, .022, BLU, nuts=[(-1.74, 1.13), (-1.12, 1.13), (-1.13, 1.42), (-1.28, 1.61), (-1.58, 1.61), (-1.73, 1.47)])
        for i in range(4): sheet(lambda u, v: [f + .023 + .024 * (1 - v) * clamp(min(6 * u, 6 * (1 - u)), .15, 1), 1.20 + i * .075 + .052 * v, lerp(-1.64, -1.22, u)], [0, .16, .5, .84, 1], [0, .5, 1], (1, -.4, 0), BLU, r=.002, deep=.003)
        lathe([(.062, .000), (.066, .016), (.054, .022), (.049, .012), (.049, 0)], (f, 1.34, -1.95), IRN, X, seg=18); chain_([(f + .010, 1.405, -1.95), (f + .022, 1.465, -1.93), (f + .018, 1.52, -1.945)], STL, .003, .022); nut((f + .008, 1.53, -1.945), X, .009)

    # ---- the face: one long slit, and the visor over it
    with at('piece:face'):
        slab(Z, 1.42, 1, -1.16, 1.16, 1.392, 1.70, step=.3)
        with half():
            slab(Z, 1.42, 1, 1.05, 1.16, 1.706, 2.054, step=.2); slab(Z, 1.42, 1, .955, 1.16, 1.03, 1.386, step=.2); angle((1.172, 1.03, 1.494), (1.172, 2.055, 1.494), (0, 0, -1), IRN, w=.06); box((.022, 1.02, .15), (1.156, 1.545, 1.420), M('paint', grime), r=.003); weld((1.168, 1.04, 1.346), (1.168, 2.05, 1.346)); [nut((1.10, y, 1.490), Z, .015) for y in (1.12, 1.30, 1.80, 1.98)]
            box((.05, .33, .014), (1.045, 1.88, 1.487), IRN, r=.003)
        box((2.092, .030, .13), (0, 1.714, 1.44), IRN, r=.006); [nut((x, 1.545, 1.516), Z) for x in (-.80, -.27, .27, .80)]; patch(Z, 1.42, 1, octa(-.98, .98, 1.445, 1.645, .05), .065, .026, M('paint', shade('#ffffff', .8)))
        rod((0, 1.70, 1.45), (0, 2.06, 1.45), .017, BLK, 10); [cyl(.030, .020, (0, y, 1.45), IRN, Y, seg=10) for y in (1.735, 2.045)]; sheet(lambda u, v: [lerp(1.03, -1.03, u), 1.739 + .005 * sin(u * 40), lerp(1.375, 1.440, v)], 14, 1, (0, 1, 0), M('cloth', '#4a4640'), r=.004, deep=.010)
    with at('piece:visor'):
        slab(Z, 1.42, 1, -1.16, 1.16, 2.06, 2.58, step=.3)
        def brow(u, v): x = (1 - 2 * u) * 1.17; return [x, 2.185 - .095 * v - .012 * abs(x) ** 3, 1.487 + .33 * v]
        sheet(brow, 8, [0, .5, .94, 1], (0, 1, .2), M('paint', grime), r=.004, deep=.016, back=RAW); weld((-1.15, 2.192, 1.490), (1.15, 2.192, 1.490)); sweep([brow(u, 1) for u in span(0, 1, 8)], round_rect(.050, .012, .004, 1), IRN, out=(0, 1, 0))
        with half():
            for x in (.40, .80, 1.15): mesh([(x + d, y, z) for d in (.006, -.006) for y, z in ((2.178, 1.480), (2.097 - .012 * x ** 3, 1.76), (2.33, 1.480))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], RAW, 30)
            angle((1.172, 2.06, 1.494), (1.172, 2.58, 1.494), (0, 0, -1), IRN, w=.06); box((.022, .506, .15), (1.156, 2.32, 1.420), M('paint', grime), r=.003); weld((1.168, 2.07, 1.346), (1.168, 2.57, 1.346)); [nut((x, 2.535, 1.490), Z) for x in (.30, .72, 1.07)]
        box((2.20, .150, .012), (0, 2.405, 1.489), DRK, r=.003); stripes(lambda a, v: (lerp(-1.09, 1.09, a), lerp(2.335, 2.475, v), 1.4965), 2.18, .14, 15, 1, 1)
        for x, y in ((-.72, 2.12), (.72, 2.12)): tube([(x, y, 1.36), (x, y - .02, 1.335), (x - .10, y - .035, 1.332), (x - .20, y - .02, 1.335), (x - .20, y, 1.36)], .010, BLK, seg=6, res=2)
    # ---- the back, with the door they welded shut behind them
    with at('piece:back'):
        slab(Z, -2.18, -1, -1.16, 1.16, .925, 2.58, [(-.58, .58, 1.79, 1.99)], step=.4); f = -2.245
        for y in (1.768, 2.012): box((1.26, .034, .040), (0, y, f - .014), IRN, r=.005)
        with half(): box((.034, .212, .040), (.612, 1.89, f - .014), IRN, r=.005); angle((1.172, .94, -2.254), (1.172, 2.57, -2.254), (-1, 0, 0), IRN, w=.06); box((.022, 1.63, .15), (1.156, 1.755, -2.180), M('paint', grime), r=.003); weld((1.168, .95, -2.106), (1.168, 2.56, -2.106)); [nut((1.03, y, f - .003), Z) for y in (1.45, 2.14, 2.47)]
        sheet(lambda u, v: [(1 - 2 * u) * .64, 2.046 + .052 * v, f - .010 - .112 * v], [0, .5, 1], [0, 1], (0, 1, 0), RAW, r=.003, deep=.012, back=IRN); [cyl(.013, .12, (x, 2.046, f - .010), STL, X, seg=8) for x in (-.46, 0, .46)]; [rod((k * .612, 1.985, f - .030), (k * .612, 2.084, f - .108), .0065, STL, 6) for k in (1, -1)]
        sheet(lambda u, v: [(1 - 2 * u) * .42, lerp(.985, 1.720, v), f - .024 - .014 * smooth(.10, .16, u) * smooth(.90, .84, u) * smooth(.08, .13, v) * smooth(.92, .87, v)], [0, .05, .10, .16, .5, .84, .90, .95, 1], [0, .04, .08, .13, .4, .6, .87, .92, .96, 1], (0, 0, -1), M('paint', lambda p, n: mix(grime(p, n), '#b98a62', .22)), r=.010, deep=.030)
        for a, b in (((-.435, .970), (.435, .970)), ((.435, .970), (.435, 1.735)), ((.435, 1.735), (-.435, 1.735)), ((-.435, 1.735), (-.435, .970))): weld((*a, f - .002), (*b, f - .002), .013, .05)
        for y in (1.12, 1.58): cyl(.024, .16, (-.452, y, f - .024), IRN, Y, seg=12); box((.20, .05, .014), (-.34, y, f - .034), IRN, r=.004); [nut((x, y, f - .044), Z, .011) for x in (-.39, -.29)]
        ring(.098, .012, (.16, 1.36, f - .115), STL, Z, seg=22, n=6); cyl(.018, .11, (.16, 1.36, f - .075), STL, Z, seg=10); ball(.024, (.16, 1.36, f - .118), IRN, seg=10); [rod((.16, 1.36, f - .116), (.16 + .095 * cos(a), 1.36 + .095 * sin(a), f - .115), .008, STL, 6) for a in (PI / 2, PI * 7 / 6, PI * 11 / 6)]
        for y in (1.20, 1.52): box((.32, .035, .020), (.27, y, f - .046), STL, r=.005); box((.050, .075, .056), (.462, y, f - .026), IRN, r=.006); box((.035, .065, .036), (.18, y, f - .046), IRN, r=.006)
        letters('FOREMAN', (0, 2.315, f - .006), .170, M('part', '#2a2521'), (0, 180, 0), .0070, space=1.08); [weld((-.40, y, f - .002), (.40, y, f - .002), .007, .09) for y in (2.215, 2.415)]
        # a can and a rope on brackets
        CAN = M('part', '#5d6a48'); x, y, z = .80, 1.455, f - .092; pad((.31, .40, .125), (x, y - .02, z), CAN, r=.12, n=3); [sweep([(x - k * .115, y + .125, z - .063), (x + k * .115, y - .165, z - .063)], [(-.004, -.012), (.004, -.007), (.004, .007), (-.004, .012)], CAN, out=(0, 0, -1)) for k in (1, -1)]; [tube([(x + .09, y + .175, z + q), (x + .08, y + .225, z + q), (x - .03, y + .225, z + q), (x - .04, y + .175, z + q)], .009, CAN, seg=6, res=2) for q in (-.035, 0, .035)]; lathe([(.026, 0), (.028, .024), (.020, .034), (.001, .034)], (x - .105, y + .165, z), IRN, rot=(0, 0, 18), seg=12)
        box((.36, .016, .17), (x, y - .232, f - .088), IRN, r=.003); box((.36, .060, .012), (x, y - .205, f - .172), IRN, r=.003); [box((.012, .12, .16), (x + k * .175, y - .185, f - .088), IRN, r=.003) for k in (1, -1)]; sweep([(x, y - .22, f - .180), (x, y + .10, f - .164), (x, y + .186, f - .150), (x, y + .186, f - .03), (x, y + .15, f - .002)], round_rect(.004, .030, .001, 1), M('leather', '#4a3524'), out=(0, .3, -1)); box((.044, .034, .010), (x, y + .02, f - .172), BRS, r=.003)
        for i in range(3): ring(.150 - .010 * (i % 2), .015, (-.80, 1.43, f - .020 - .026 * i), ROPE, Z, seg=24, n=6)
        [tube([(x, 1.62, f), (x, 1.605, f - .06), (x, 1.60, f - .115), (x, 1.645, f - .128)], .010, IRN, seg=7, res=2) for x in (-.80,)]; [sweep([(-.80 + .118 * cos(a), 1.43 + .118 * sin(a), f - .002), (-.80 + .118 * cos(a), 1.43 + .118 * sin(a), f - .108)], round_rect(.10, .016, .004, 1), M('leather', '#3a2a1e'), out=(cos(a), sin(a), 0)) for a in (PI * 1.15, PI * 1.85)]
        with half(): ring(.082, .010, (.8, 1.02, -2.287), IRN, Z, seg=18, n=6); [rod((.8 + a, .945, -2.293), (.8 + a, 1.095, -2.293), .005, IRN, 5) for a in (-.035, .035)]; [rod((.8 + .08 * cos(a), 1.02 + .08 * sin(a), -2.286), (.8 + .08 * cos(a), 1.02 + .08 * sin(a), -2.240), .007, IRN, 5) for a in (PI / 4, PI * 3 / 4, PI * 5 / 4, PI * 7 / 4)]
        sweep([(0, .94, -2.235), (0, .94, -2.35)], round_rect(.07, .10, .012, 2), IRN, out=(0, 1, 0)); cyl(.020, .16, (0, .95, -2.32), STL, seg=10)
        # inside: a map, an extinguisher, a tin with a cross, a cup on a hook
        z = -2.1175; quilt(Z, -2.120, 1, -.52, .52, 1.06, 1.66, M('cloth', '#6f6450'), 10, 6); sheet(lambda u, v: [lerp(.50, -.06, u), lerp(2.12, 2.48, v), z + .003 + .006 * (abs(sin(u * 4 * PI)) ** 3 + abs(sin(v * 3 * PI)) ** 3) * .5], 16, 9, (0, 0, 1), M('matte', lambda p, n: mix('#cbb98f', '#8a7a58', clamp(1.6 * abs(noise(p[0] * 7, p[1] * 7, 3) - .5) + .25 * (abs(p[0] - .22) < .02)))), r=.0012, deep=.002)
        tube([(.42, 2.16, z + .009), (.30, 2.25, z + .010), (.26, 2.24, z + .010), (.12, 2.36, z + .010), (.02, 2.42, z + .009)], .0022, M('matte', '#a3342a'), seg=4, res=3); [cyl(.006, .010, (x, y, z + .008), M('plastic', '#c23a2a'), Z, seg=8) for x, y in ((.48, 2.46), (-.04, 2.46), (.48, 2.14), (-.04, 2.14))]
        EX = M('part', '#a83428'); lathe([(.001, 0), (.052, 0), (.055, .008), (.055, .30), (.040, .335), (.018, .345), (.018, .375), (.001, .375)], (-.84, 1.20, z + .080), EX, seg=16); box((.030, .024, .085), (-.84, 1.590, z + .095), BLK, r=.004); tube([(-.80, 1.57, z + .08), (-.765, 1.52, z + .08), (-.770, 1.36, z + .085), (-.785, 1.30, z + .09)], .009, HOSE, seg=6, res=3); [ring(.057, .005, (-.84, y, z + .080), IRN, seg=16, n=4) for y in (1.27, 1.46)]; [box((.06, .03, .034), (-.84, y, z + .012), IRN, r=.003) for y in (1.27, 1.46)]
        box((.26, .19, .09), (.84, 1.40, z + .046), M('part', '#cfc8b8'), r=.010); [box(q, (.84, 1.40, z + .0920), M('matte', '#a8332a'), r=0) for q in ((.10, .030, .003), (.030, .10, .0034))]; box((.03, .036, .014), (.84, 1.486, z + .092), STL, r=.003)

    # ---- the roof: two slabs, the hatch, a rail with what was tied to it. Below it beams, as in a mine
    def lifting(x, z): tube([(x - .06, 2.715, z), (x - .055, 2.795, z), (x + .055, 2.795, z), (x + .06, 2.715, z)], .012, IRN, seg=7, res=3)
    def joist(z, k): box((2.02, .085, .10), (0, 2.553, z), OAK(k), r=.008); [box((.055, .11, .012), (x, 2.545, z + .054), IRN, r=.003) for x in (-.93, .93)]
    with at('piece:roofF'):
        slab(Y, 2.655, 1, -1.18, 1.18, -.375, 1.46, step=.7); weld((-1.16, 2.722, -.372), (1.16, 2.722, -.372)); [nut((x, 2.722, z), Y) for x in (-1.06, .36, 1.06) for z in (-.24, 1.36)]; lifting(.9, .5); lifting(-.98, .5); joist(1.18, .62); joist(.0, .74)
        lathe([(.40, -.004), (.40, .012), (.365, .020), (.350, .085), (.335, .092), (.325, .085)], (-.5, 2.720, .4), IRN, seg=26); [nut((-.5 + .382 * cos(a), 2.742, .4 + .382 * sin(a)), Y, .010) for a in span(0, TAU, 10)[:-1]]
        lathe([(.001, .050), (.12, .048), (.27, .034), (.335, .012), (.345, -.002), (.335, -.014)], (-.5, 2.822, .4), M('paint', grime), seg=26, smooth_=60); [weld((-.5 + .10 * cos(a), 2.873, .4 + .10 * sin(a)), (-.5 + .30 * cos(a), 2.848, .4 + .30 * sin(a)), .012, .06) for a in span(0, TAU, 6)[:-1]]
        ring(.10, .012, (-.5, 2.930, .4), STL, Y, seg=18, n=6); rod((-.5, 2.86, .4), (-.5, 2.935, .4), .016, STL, 8); [rod((-.5, 2.927, .4), (-.5 + .098 * cos(a), 2.930, .4 + .098 * sin(a)), .008, STL, 5) for a in (.4, .4 + TAU / 3, .4 + TAU * 2 / 3)]
        for k in (1, -1): box((.05, .09, .13), (-.5 + k * .10, 2.775, .015), IRN, r=.008)
        cyl(.016, .30, (-.5, 2.815, .0), STL, X, seg=9)
        # below the hatch: its ring, a wheel to lock it, a strap to pull at
        lathe([(.36, 0), (.36, .016), (.30, .016), (.29, 0)], (-.5, 2.594, .4), IRN, rot=(180, 0, 0), seg=26); cyl(.292, .010, (-.5, 2.588, .4), RAW, seg=26); ring(.11, .010, (-.5, 2.540, .4), STL, Y, seg=18, n=5); rod((-.5, 2.59, .4), (-.5, 2.535, .4), .014, STL, 8); rod((-.605, 2.540, .4), (-.395, 2.540, .4), .007, STL, 6); tube([(-.30, 2.585, .52), (-.30, 2.47, .52), (-.30, 2.44, .535), (-.30, 2.47, .55), (-.30, 2.585, .55)], .007, M('leather', '#5a4028'), seg=6, res=2)
        for k, w_ in ((0, .012), (2, .009)): tube([(.62 + k * .026, 2.570, 1.34), (.62 + k * .026, 2.570, 1.25), (.62 + k * .026, 2.500, 1.215), (.62 + k * .026, 2.500, 1.145), (.62 + k * .026, 2.570, 1.10), (.62 + k * .026, 2.570, .06)], w_, (HOSE, M('rubber', '#7a2e22'), M('rubber', '#4a5a4a'))[k], seg=5, res=2)
        [box((.10, .034, .024), (.646, 2.577, z), IRN, r=.002) for z in (.95, .55, .15)]
    with at('piece:roofB'):
        slab(Y, 2.655, 1, -1.18, 1.18, -2.25, -.385, step=.7); [nut((x, 2.722, z), Y) for x in (-1.06, 1.06) for z in (-2.12, -.52)]; box((2.34, .016, .10), (0, 2.722, -.38), M('paint', shade('#ffffff', .84)), r=.004); [nut((x, 2.735, z), Y, .012) for x in span(-1.08, 1.08, 6) for z in (-.41, -.35)]; joist(-.98, .58); joist(-1.90, .70)
        TIN = M('part', '#a19a8c'); pad((.74, .30, .56), (.55, 2.885, -1.5), TIN, r=.10, n=2); box((.80, .03, .62), (.55, 2.736, -1.5), IRN, r=.006)      # the box that keeps six people from boiling
        lathe([(.20, -.004), (.205, .012), (.19, .018), (.185, .004)], (.55, 3.033, -1.5), IRN, seg=22); lathe([(.186, .0), (.001, .0)], (.55, 3.037, -1.5), DRK, seg=18); [ring(q, .004, (.55, 3.047, -1.5), STL, Y, seg=18, n=4) for q in (.05, .10, .15)]; [rod((.55 - .19 * cos(a), 3.050, -1.5 - .19 * sin(a)), (.55 + .19 * cos(a), 3.050, -1.5 + .19 * sin(a)), .004, STL, 4) for a in (0, PI / 3, PI * 2 / 3)]
        for i in range(4): y = 2.80 + i * .042; sheet(lambda u, v: [lerp(.86, .24, u), y + .030 * (1 - v), -1.779 - .022 * v], 1, 1, (0, .5, -1), IRN, r=.002, deep=.004)
        tube([(.30, 2.80, -1.24), (.16, 2.77, -1.12), (-.04, 2.76, -.98), (-.10, 2.74, -.90)], .024, HOSE, seg=8, res=4); lathe([(.05, -.004), (.05, .016), (.034, .028), (.026, .028)], (-.10, 2.722, -.89), IRN, seg=14)
        lathe([(.028, -.004), (.028, .02), (.014, .05), (.008, .10)], (-1.0, 2.722, -2.02), BLK, seg=10); tube([(-1.0, 2.80, -2.02), (-1.0, 3.25, -2.05), (-1.0, 3.62, -2.14)], .0055, BLK, seg=5, res=3)
        # a rail along the edges, a rolled sheet and two boards lashed to it; a stove pipe with its hat
        for k in (1, -1): tube([(k * 1.10, 2.715, -.56), (k * 1.10, 2.83, -.565), (k * 1.10, 2.865, -.60), (k * 1.10, 2.865, -2.08), (k * 1.10, 2.83, -2.115), (k * 1.10, 2.715, -2.12)], .014, IRN, seg=7, smooth_=False); [rod((k * 1.10, 2.715, z), (k * 1.10, 2.865, z), .011, IRN, 6) for z in (-1.08, -1.60)]
        TARP = M('cloth', '#6b6a4e'); loft([[(-.93 + r_ * cos(a) * (1 + .07 * sin(3 * a + z * 9)), 2.822 + r_ * sin(a) * (1 + .05 * sin(5 * a)), z) for a in span(0, TAU, 12)[:-1]] for z, r_ in ((-1.86, .03), (-1.85, .085), (-1.78, .098), (-1.62, .100), (-1.56, .086), (-1.50, .101), (-1.20, .103), (-.94, .100), (-.88, .086), (-.82, .099), (-.68, .096), (-.61, .084), (-.60, .03))], TARP, sharp=60)
        for z in (-1.56, -.88): tube([(-.93 + .092 * cos(a), 2.822 + .092 * sin(a), z) for a in span(0, TAU, 12)[:-1]], .009, ROPE, seg=5, res=1, closed=True); tube([(-1.01, 2.85, z), (-1.10, 2.879, z)], .008, ROPE, seg=5, res=1); ring(.016, .008, (-1.10, 2.865, z), ROPE, Z, seg=10, n=5)
        lathe([(.095, -.004), (.095, .012), (.060, .020), (.056, .30), (.056, .30)], (-.42, 2.722, -1.85), M('part', '#4a4440'), seg=14); lathe([(.12, .30), (.001, .385)], (-.42, 2.722, -1.85), M('part', '#5c4a3e'), seg=14); lathe([(.001, .296), (.12, .296)], (-.42, 2.722, -1.85), IRN, seg=14); lathe([(.062, .10), (.066, .115), (.062, .13)], (-.42, 2.722, -1.85), IRN, seg=14); [rod((-.42 + .052 * cos(a), 3.0, -1.85 + .052 * sin(a)), (-.42 + .070 * cos(a), 3.045, -1.85 + .070 * sin(a)), .005, IRN, 5) for a in (0, TAU / 3, TAU * 2 / 3)]
        caged((0, 2.592, -1.42), Y, -1, .060, .095); tube([(.075, 2.585, -1.42), (.62, 2.585, -1.42), (.646, 2.585, -1.38), (.646, 2.578, -1.30)], .008, HOSE, seg=5, res=2)
        for k, w_ in ((0, .012), (2, .009)): tube([(.62 + k * .026, 2.570, -.41), (.62 + k * .026, 2.570, -.82), (.62 + k * .026, 2.500, -.93), (.62 + k * .026, 2.500, -1.03), (.62 + k * .026, 2.570, -1.12), (.62 + k * .026, 2.570, -1.78)], w_, (HOSE, M('rubber', '#7a2e22'), M('rubber', '#4a5a4a'))[k], seg=5, res=2)
        [box((.10, .034, .024), (.646, 2.577, z), IRN, r=.002) for z in (-.50, -.75, -1.25, -1.70)]
    with at('piece:eyes'):                                              # three cameras, each in its little bunker
        for x, z, a in ((.45, 1.2, 0), (-1.0, 1.1, 40), (1.0, -.1, 90)):
            R = math.radians(a); W = lambda p: (x + p[0] * cos(R) + p[2] * sin(R), p[1], z - p[0] * sin(R) + p[2] * cos(R)); bx = lambda size, p, m, r=0, rx=0: box(size, W(p), m, rot=(rx, a, 0), r=r)
            bx((.21, .020, .29), (0, 2.728, 0), IRN); [bx((.016, .185, .26), (k * .092, 2.822, 0), RAW) for k in (1, -1)]; bx((.17, .185, .016), (0, 2.822, -.124), RAW); bx((.235, .016, .33), (0, 2.919, .015), IRN); bx((.17, .050, .014), (0, 2.755, .122), RAW)
            bx((.11, .11, .18), (0, 2.790, -.005), BLK, .012); bx((.09, .05, .16), (0, 2.866, -.005), M('plastic', '#4a463c')); bx((.075, .075, .02), (0, 2.800, .092), IRN); ball(.030, W((0, 2.800, .108)), M('metal', '#5d8794'), (1, 1, 1), 12); nut(W((0, 2.929, .02)), Y, .012)
            tube([W((0, 2.79, -.08)), W((0, 2.77, -.18)), W((.02, 2.732, -.30))], .010, HOSE, seg=6, res=3); lathe([(.026, -.006), (.026, .010), (.014, .016)], W((.02, 2.725, -.30)), IRN, seg=10); weld(W((-.10, 2.722, .15)), W((.10, 2.722, .15)), .008)
    with at('piece:beacon'):
        lathe([(.115, -.004), (.115, .018), (.095, .030), (.090, .050), (.001, .050)], (.1, 2.722, -.75), BLK, seg=20); lathe([(.078, .048), (.080, .10), (.074, .165), (.050, .200), (.001, .212)], (.1, 2.722, -.75), M('plastic', '#e8741c'), seg=20, smooth_=60)
        for k in range(4): a = k * PI / 2 + .4; tube([(.1 + .10 * cos(a), 2.745, -.75 + .10 * sin(a)), (.1 + .10 * cos(a), 2.90, -.75 + .10 * sin(a)), (.1 + .05 * cos(a), 2.955, -.75 + .05 * sin(a)), (.1, 2.965, -.75)], .006, IRN, seg=5, res=2)
        ring(.100, .006, (.1, 2.85, -.75), IRN, Y, seg=18, n=5)

    # ---- the engine is behind plates too
    with at('piece:noseL'):
        panel(X, .92, 1, 1.50, 2.61, .885, 1.385, M('paint', grime), .050, deep=.03, step=.28); panel(X, .92, -1, 1.52, 2.60, .90, 1.375, RAW, .030, deep=.02, step=.6); sweep([(.930, y, z) for z, y in ((1.520, .910), (2.590, .910), (2.590, 1.364), (1.520, 1.364))], [(-.02, -.036), (.004, -.036), (.004, .036), (-.02, .036)], CON, out=lambda i, p: (0, p[1] - 1.135, (p[2] - 2.055) * .45), closed=True, sharp=25)
        patch(X, .92, 1, octa(1.56, 2.555, .935, 1.340, .07), .050, .018, M('paint', shade('#ffffff', .88)), nuts=[(z, y) for y in (.99, 1.285) for z in (1.63, 2.485)], rad=.018)
        for i in range(6): z = 1.80 + i * .098; box((.004, .27, .046), (.9885, 1.135, z), DRK, r=0); sheet(lambda u, v: [.989 + .034 * (1 - v) * clamp(min(7 * u, 7 * (1 - u)), .15, 1), lerp(.990, 1.280, u), z + .035 - .062 * v], [0, .14, .5, .86, 1], [0, .5, 1], (1, 0, -.4), M('paint', '#ffffff'), r=.002, deep=.003)
        for z in (1.72, 2.40): box((.05, .07, .20), (.935, .866, z), IRN, r=.008); cyl(.020, .15, (.982, 1.372, z), STL, Z, seg=9); box((.010, .070, .13), (.982, 1.345, z), IRN, r=.003)
        cyl(.022, .040, (.995, 1.135, 1.715), IRN, X, seg=10); box((.014, .10, .024), (1.018, 1.115, 1.715), STL, (14, 0, 0), r=.004)
    with at('piece:grille'):
        with half():
            panel(Z, 2.62, 1, .555, .96, .67, 1.385, M('paint', grime), .035, deep=.045, step=.3); patch(Z, 2.62, 1, octa(.605, .925, .72, 1.34, .06), .035, .018, MIN, nuts=[(.66, .79), (.865, .79), (.66, 1.27), (.865, 1.27)], rad=.015); box((.045, .68, .10), (.56, 1.03, 2.63), IRN, r=.008)
            sweep([(.76, 1.02, 2.660), (.76, 1.02, 2.70), (.76, .99, 2.73), (.76, .95, 2.73), (.76, .93, 2.71)], round_rect(.034, .034, .012, 2), YE2, out=(1, 0, 0)); box((.12, .12, .020), (.76, 1.02, 2.678), IRN, r=.005)      # a hook to drag it out with
        for i in range(6): sheet(lambda u, v: [(1 - 2 * u) * .545, .725 + i * .105 + .075 * v, 2.665 - .070 * v], [0, .25, .5, .75, 1], [0, 1], (0, 1, 1), M('part', ('#6a635a', '#5f554b')[i % 2]), r=.005, deep=.016, back=IRN)
        for x in (-.36, -.12, .12, .36): sweep([(x, .70, 2.605), (x, .70, 2.672), (x, 1.30, 2.672), (x, 1.30, 2.605)], round_rect(.022, .030, .004, 1), IRN, out=(1, 0, 0))
        sweep([(-.95, 1.395, 2.615), (.95, 1.395, 2.615)], round_rect(.045, .085, .010, 2), RAW, out=(0, 1, 0)); box((1.10, .05, .09), (0, .675, 2.62), IRN, r=.008); box((.50, .096, .014), (0, 1.335, 2.690), M('part', '#26221f'), r=.004); [box((.03, .05, .05), (x, 1.335, 2.665), IRN, r=.003) for x in (-.20, .20)]; letters('FOREMAN', (0, 1.334, 2.699), .082, BRS, (0, 0, 0), .004, space=1.1)

    # ---- the blade, its arms and rams
    with at('piece:blade'):
        zb = lambda y: 2.895 + .145 * (2 * (y - .14) / 1.14 - 1) ** 2
        def board(u, v): y = lerp(.235, 1.28, v); return [(1 - 2 * u) * 1.470, y, zb(y)]
        scr = lambda p, n: mix(mix('#6b6054', '#54362a', noise(p[0] * 4, p[1] * 7, 1)), '#a39b8e', smooth(.60, .22, p[1]) * .75); sheet(board, 16, 8, (0, 0, 1), M('part', scr), r=.004, deep=.03, back=M('part', '#54453a'))
        stripes(lambda a, v: (lambda y: (lerp(-1.465, 1.465, a), y, zb(y) + .0035))(lerp(.565, 1.262, v)), 2.93, .70, 11, 4, 5, worn=True)
        for x, y, w_, h_ in ((-.92, .42, .34, .22), (.52, .86, .28, .30)): P_ = lambda a, b, o: (x + a, y + b, zb(y + b) + o); loft([[P_(a * w_ / 2, b * h_ / 2, o) for a, b in ((-1, -.7), (-.8, -1), (.8, -1), (1, -.7), (1, .7), (.8, 1), (-.8, 1), (-1, .7))] for o in (-.004, .016)], M('part', '#6a5a4c'), sharp=25); weld(P_(-w_ / 2, -h_ / 2, .004), P_(w_ / 2, -h_ / 2, .004)); weld(P_(-w_ / 2, h_ / 2, .004), P_(w_ / 2, h_ / 2, .004))      # mended
        for i in range(6):                                              # the cutting edge: bolted lengths, ground bright
            x = (i - 2.5) * .490; box((.484, .175, .034), (x, .165, zb(.20) + .010), M('metal', shade('#9d968a', .92 + .12 * _h(i, 3))), rot=(-9, 0, 0), r=.006); [cyl(.020, .012, (x + k * .15, .195, zb(.20) + .030), IRN, rot=(81, 0, 0), seg=8, r=.002) for k in (1, -1)]
        sweep([(-1.48, 1.292, zb(1.28) - .012), (1.48, 1.292, zb(1.28) - .012)], round_rect(.055, .075, .012, 2), M('part', '#5a4a3e'), out=(0, 1, 0))
        for y in (.50, 1.05): beam([(-1.42, y, zb(y) - .075), (1.42, y, zb(y) - .075)], .10, .12, IRN)
        for i in range(11): x = (i - 5) * .27; box((.030, .15, .018), (x, 1.37, zb(1.28) - .004), IRN, (6, 0, 0), r=0)      # a fence that keeps rubble off the bonnet
        tube([(-1.38, 1.445, zb(1.28) + .004), (1.38, 1.445, zb(1.28) + .004)], .016, IRN, seg=8, res=1, smooth_=False)
        with half():
            plate([(-.14, .13), (.075, .13), (.125, .30), (.10, .70), (.135, 1.20), (.10, 1.33), (-.10, 1.33), (-.17, 1.05), (-.17, .40)], .040, (1.4975, 0, 2.965), M('part', '#5f5247'), rot=(0, -90, 0), r=.005); [nut((1.520, y, z), X, .017) for y in (.32, .74, 1.16) for z in (2.89, 3.02)]
            rod((1.495, 1.32, 2.96), (1.495, 1.72, 2.96), .010, IRN, 7); ball(.030, (1.495, 1.735, 2.96), M('plastic', '#c23a2a'), seg=10); box((.030, .05, .05), (1.495, 1.335, 2.96), IRN, r=.004)      # sticks that show the driver where it ends
            for x in (.45, 1.0): plate([(-.05, .30), (.06, .30), (.055, 1.22), (-.02, 1.22), (-.10, .75)], .030, (x, 0, 2.835), IRN, rot=(0, -90, 0), r=.004)
            beam([(1.36, .47, .22), (1.36, .465, 1.5), (1.36, .44, 2.80)], .115, .185, YEL); beam([(1.36, .47, 1.42), (1.36, .463, 1.62)], .135, .205, M('part', shade('#c9982a', .8)))      # push arm with a mended place
            lathe([(.001, .095), (.055, .095), (.060, .085), (.060, .060), (.135, .055), (.142, .045), (.142, -.045), (.135, -.055), (.001, -.055)], (1.345, .46, .22), IRN, X, seg=20); [nut((1.402, .46 + .10 * sin(a), .22 + .10 * cos(a)), X, .010) for a in span(0, TAU, 6)[:-1]]
            box((.17, .22, .07), (1.36, .45, 2.79), IRN, r=.012); cyl(.030, .22, (1.36, .45, 2.75), STL, X, seg=12)
            tube([(1.36, .57, 1.30), (1.36, .66, 1.36), (1.36, .92, 2.55), (1.36, .98, 2.72)], .030, YE2, seg=9, res=1, smooth_=False); box((.09, .10, .10), (1.36, .565, 1.29), IRN, r=.010); box((.09, .12, .10), (1.36, .985, 2.75), IRN, r=.010)      # brace
            rod((.80, 1.10, 2.58), (.752, 1.035, 2.745), .062, YE2, 14); lathe([(.066, 0), (.070, .012), (.070, .034), (.036, .040)], (.752, 1.035, 2.735), IRN, 'z', seg=16); rod((.752, 1.035, 2.75), (.70, .95, 2.875), .034, BRT, 12); ball(.052, (.70, .945, 2.86), IRN, seg=12)
            tube([(.80, 1.140, 2.62), (.84, 1.25, 2.68), (.90, 1.24, 2.62), (.84, 1.13, 2.59)], .013, HOSE, seg=6, res=4)

    # ---- the crawlers: frame, rollers, sprocket behind, idler in front, plates that keep mud off. The chain itself is one link, drawn sixty times
    with at('piece:trackL'):
        x = 1.165; sweep([(x, .50, z) for z in (-1.36, 1.36)], [(a, b) for a, b in round_rect(.24, .115, .020, 1)], YEL, out=(0, 1, 0)); box((.02, .14, 2.60), (x + .064, .50, .0), M('part', '#a57f28'), r=.005); [nut((x + .076, y, z), X, .014) for y in (.455, .545) for z in span(-1.1, 1.1, 4)]
        for i in range(6):
            z = -1.2 + i * .48; lathe([(.001, .058), (.032, .058), (.060, .044), (.130, .032), (.134, .0), (.118, -.010), (.118, -.040)], (x + .030, .168, z), IRN, X, seg=12); cyl(.020, .030, (x + .092, .168, z), STL, X, seg=8); plate([(-.055, .11), (.055, .11), (.075, .47), (-.075, .47)], .014, (x + .080, 0, z), M('part', '#8f6b22'), rot=(0, 90, 0), r=.003)
        for z in (-.7, .7): lathe([(.001, .05), (.072, .042), (.078, .0), (.060, -.040)], (x + .03, .825, z), IRN, X, seg=14); box((.05, .24, .07), (x - .01, .70, z), YE2, r=.008)
        for z, tooth in ((1.75, 0), (-1.75, 1)):
            if tooth:                                                  # the sprocket: teeth that reach between the links, holes against mud
                n = 17; pts = []
                for i in range(n): a = TAU * i / n; pts += [(R_ * cos(a + d * TAU / n), R_ * sin(a + d * TAU / n)) for d, R_ in ((-.30, .385), (-.13, .435), (.13, .435), (.30, .385))]
                plate(pts, .050, (x, .475, z), M('part', '#5e4f43'), rot=(0, 90, 0), r=0, holes=[[(.27 * cos(a) + .055 * cos(b), .27 * sin(a) + .055 * sin(b)) for b in span(0, TAU, 7)[:-1]] for a in span(0, TAU, 6)[:-1]])
            else: lathe([(.001, .030), (.20, .030), (.30, .018), (.345, .034), (.410, .032), (.410, -.032), (.001, -.032)], (x, .475, z), M('part', '#5e4f43'), X, seg=26)
            lathe([(.001, .085), (.074, .083), (.090, .050), (.168, .038), (.172, 0)], (x + .012, .475, z), YEL, X, seg=16); [nut((x + .060, .475 + .130 * sin(a), z + .130 * cos(a)), X, .012) for a in span(0, TAU, 6)[:-1]]
        beam([(x, .50, 1.32), (x + .055, .49, 1.52), (x + .070, .475, 1.76)], .030, .13, YE2); beam([(x, .50, -1.32), (x + .055, .49, -1.52), (x + .070, .475, -1.76)], .030, .13, YE2); rod((x - .02, .50, 1.30), (x - .02, .49, 1.50), .036, BRT, 12)
        sheet(lambda u, v: [lerp(.685, 1.262, u), 1.036 - .10 * smooth(1.55, 1.80, abs(lerp(-1.84, 1.76, v))) , lerp(-1.84, 1.76, v)], [0, .33, .66, 1], [0, .04, .08, .14, .5, .86, .92, .96, 1], (0, 1, 0), RAW, r=.004, deep=.030, back=IRN)      # the mudguard
        for z0, z1, m_ in ((-1.44, -.77, MIN), (-.75, -.07, YE2), (-.05, .63, M('part', '#6d665b')), (.65, 1.32, M('part', '#7d6b3a'))):      # skirts: four plates on hinges, one of them bent
            b = .035 * (z0 == -.75); sheet(lambda u, v: [1.268 + b * u * (1 - v) + .006 * bead_(v), lerp(.735, .995, v), lerp(z0, z1, u)], [0, .5, 1], [0, .19, .28, .59, .68, 1], (1, 0, 0), m_, r=.004, deep=.010, back=IRN); [cyl(.013, .11, (1.268, 1.004, lerp(z0, z1, q)), IRN, Z, seg=8) for q in (.2, .8)]; [box((.006, .05, .07), (1.277, .972, lerp(z0, z1, q)), IRN, r=.002) for q in (.2, .8)]
        for z in (-1.0, 0, 1.0): sweep([(1.215, .53, z), (1.250, .62, z), (1.253, 1.030, z)], round_rect(.010, .07, .003, 1), IRN, out=(1, 0, 0))
        for z in span(-1.45, 1.40, 5): sweep([(1.18, .905, z), (1.18, 1.030, z)], round_rect(.10, .014, .003, 1), IRN, out=(1, 0, 0))
    with at('link', 'link'):                                            # laid round the middle of its own plate: up = outwards. All of one kind of surface
        L = M('part', rusty('#6b645b', '#54382a', 9)); G_ = M('part', '#8e877c'); K_ = M('part', '#3a3531')
        mesh([(sx * .27, y, z) for sx in (1, -1) for z, y in ((-.078, -.012), (-.078, .010), (-.055, .017), (.030, .017), (.040, .062), (.056, .062), (.062, .017), (.078, .010), (.078, -.012))], [tuple(range(9)), tuple(range(17, 8, -1))] + [(i, 9 + i, 9 + (i + 1) % 9, (i + 1) % 9) for i in range(9)], L, 25)
        box((.50, .003, .012), (0, .0625, .048), G_, r=0)
        for k in (1, -1): mesh([(k * (.195 + d), y, z) for d in (-.016, .016) for z, y in ((-.082, -.012), (-.082, -.050), (-.050, -.066), (.045, -.066), (.082, -.050), (.082, -.012))], [(0, 1, 2, 3, 4, 5), (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], K_, 30); [cyl(.011, .008, (k * q, .020, -.018), G_, Y, seg=6, r=0) for q in (.13, .235)]

    # ---- the desk: what they see by. The wheel, the dials, the stick and the pedals come from the game
    with at('piece:desk'):
        zf = lambda x: lerp(1.085, .900, smooth(-.35, -1.0, x)); top_ = lambda u, v: (lambda x: [x, 1.398, lerp(1.352, zf(x), v)])((1 - 2 * u) * 1.01)
        sheet(top_, [0, .2, .4, .5, .6, .7, .8, .9, 1], 2, (0, 1, 0), M('part', '#5a5650'), r=.006, deep=.040, back=IRN); tube([(x, 1.386, zf(x) - .006) for x in (.22, .10, -.05, -.2, -.35, -.5, -.65, -.8, -.92, -1.0)], .013, RUB, seg=7, res=1); [mesh([(x + d, y, z) for d in (0, .012) for y, z in ((1.362, 1.345), (1.362, 1.12), (1.12, 1.345))], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], IRN, 30) for x in (-.98, -.62, -.24, .22, .97)]
        binnacle(s, '#2f2c28', kind='matte')
        # between dials and screens: a box welded from scraps. The radio, five switches, a lamp
        xr, x0, x1, yb, yt, zr = .070, -.046, .186, 1.400, 1.690, 1.150; BOX = M('part', '#4f5a52')
        holed(lambda a, b: (a, b, zr), [x0, xr - .1065, xr, xr + .1065, x1], [yb, yb + .055, 1.6125 - .042, 1.6125 + .042, yt], [((xr - .1065, xr + .1065, 1.6125 - .042, 1.6125 + .042), [(xr + p, 1.6125 + q) for p, q in round_rect(.204, .076, .007, 2)])], (0, 0, -1), BOX, r=.004, deep=.014)
        for x in (x0, x1): skin(lambda u, v: [x, lerp(yb, yt - .011, v), lerp(zr + .0135, 1.335, u)], 1, 1, (1 if x == x1 else -1, 0, 0), BOX)
        sheet(lambda u, v: [lerp(x0, x1, u), yt + .001, lerp(zr + .0135, 1.337, v)], 1, 1, (0, 1, 0), BOX, r=.004, deep=.010); skin(lambda u, v: [lerp(x0, x1, u), lerp(yb, yt - .004, v), 1.336], 1, 1, (0, 0, 1), IRN); weld((x0 + .004, yb + .004, zr - .002), (x1 - .004, yb + .004, zr - .002), .006); [screw((x, y, zr), '-z', .006) for x in (x0 + .014, x1 - .014) for y in (yb + .020, yt - .014)]
        radio_slot(xr, 1.6125, zr - .002, bezel=IRN)
        box((.200, .062, .008), (xr, 1.497, zr - .002), M('part', '#26241f'), r=.003)
        for i, c_ in enumerate(('#c23a2a', '#d8cdb0', '#d8cdb0', '#c98a34', '#d8cdb0')): x = xr - .076 + i * .038; lathe([(.0095, 0), (.0095, .003), (.0055, .005)], (x, 1.492, zr - .005), STL, '-z', seg=10); rod((x, 1.492, zr - .008), (x, 1.492 + (.012 if i % 2 else -.010), zr - .030), .0035, M('plastic', c_), 6); box((.024, .008, .0015), (x, 1.519, zr - .0065), M('matte', '#d8d2be'), r=0)
        lathe([(.013, 0), (.013, .005), (.010, .007)], (x0 + .035, 1.434, zr), STL, '-z', seg=12); ball(.0095, (x0 + .035, 1.434, zr - .006), M('plastic', '#d8452c'), seg=8); box((.11, .022, .0025), (xr + .040, 1.434, zr - .0022), M('metal', '#a8894a'), r=0); letters('WALL', (xr + .040, 1.434, zr - .0038), .016, M('matte', '#1f1a14'), (0, 180, 0), .0002)
        # three screens, one to a camera: a set out of somebody's parlour, a watchman's, and a round one with a green line
        def frame_(x, z, a, y=1.40): R = math.radians(a); return lambda p: (x + p[0] * cos(R) + p[2] * sin(R), y + p[1], z - p[0] * sin(R) + p[2] * cos(R))
        def picture(W, a, w_, h_, x0, y0, zf_, i, far, tone):                 # the image: sky, a far edge, ground; brighter in the middle
            R = math.radians(a); sf = lambda u, v: W((x0 + (u - .5) * w_, y0 + (v - .5) * h_, zf_ - .010 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2))); us, vs = [j / 9 for j in range(10)], [0, .12, .25, .37, .45, .5, .55, .62, .8, 1]; lum = {}
            def col(p, n): q = min(((math.dist(p, sf(u, v)), u, v) for u in us for v in vs)); u, v = q[1], q[2]; return mix(tone[0], tone[1], clamp((.80 if v > far + .06 * sin(u * 9 + i * 2) else .30) + .12 * _h(round(v * 14), i) - .25 * ((2 * u - 1) ** 2 + (2 * v - 1) ** 2) * .5))
            skin(sf, us, vs, (-sin(R), 0, -cos(R)), M('glow', col))
        W = frame_(-.268, 1.205, -10); box((.380, .278, .200), W((0, .143, .045)), M('wood', '#7a4a28'), (0, -10, 0), r=.014, seg=2); box((.352, .250, .010), W((0, .143, -.057)), M('plastic', '#d2c4a0'), (0, -10, 0), r=.006); sweep([W((-.040 + a, .143 + b, -.063)) for a, b in round_rect(.262, .216, .034, 3)], round_rect(.012, .014, .004, 1), M('metal', '#b59a5c'), out=lambda i, p: (0, 0, -1), closed=True); box((.250, .204, .006), W((-.040, .143, -.061)), BLK, (0, -10, 0), r=.002); picture(W, -10, .238, .190, -.040, .143, -.066, 0, .50, ('#1c3a2c', '#9fd0ac'))
        for y in (.200, .140): lathe([(.018, 0), (.018, .010), (.013, .018), (.001, .019)], W((.136, y, -.062)), M('plastic', '#3a2a1e'), rot=(-90, -10, 0), seg=12); box((.003, .016, .003), W((.136, y + .004, -.082)), M('plastic', '#d2c4a0'), (0, -10, 0), r=0)
        [box((.050, .0045, .003), W((.136, .040 + j * .015, -.0625)), M('matte', '#3a2f24'), (0, -10, 0), r=0) for j in range(4)]; [box((.026, .016, .20), W((q, .0, .045)), RUB, (0, -10, 0), r=.004) for q in (-.15, .15)]; [rod(W((.03, .280, .06)), W((.03 + q, .40, .10)), .0028, BRT, 5) for q in (-.09, .10)]
        W = frame_(-.640, 1.170, -26); ORG = M('plastic', '#b5592a'); pad((.290, .230, .210), W((0, .122, .040)), ORG, (0, -26, 0), r=.16, n=3); box((.258, .198, .016), W((0, .124, -.060)), M('plastic', '#23211f'), (0, -26, 0), r=.008); picture(W, -26, .206, .160, -.012, .128, -.0705, 1, .56, ('#20302c', '#a9d2c4')); [cyl(.006, .010, W((.108, y, -.070)), M('plastic', '#cfc4a8'), rot=(90, -26, 0), seg=8) for y in (.17, .145, .12, .095)]; tube([W((-.10, .232, .02)), W((-.10, .268, .02)), W((.10, .268, .02)), W((.10, .232, .02))], .010, M('plastic', '#23211f'), seg=7, res=2); [box((.03, .02, .16), W((q, .004, .04)), RUB, (0, -26, 0), r=.004) for q in (-.1, .1)]
        W = frame_(-.905, 1.010, -46); box((.225, .235, .170), W((0, .125, .060)), M('part', '#59645c'), (0, -46, 0), r=.008); lathe([(.092, -.004), (.094, .012), (.082, .018), (.078, .008), (.001, .007)], W((0, .143, -.025)), IRN, rot=(-90, -46, 0), seg=22)
        Rr = math.radians(-46); ax_, no_ = v3([cos(Rr), 0, -sin(Rr)]), v3([-sin(Rr), 0, -cos(Rr)]); O_ = v3(W((0, .143, -.034))); disc = lambda r_, o: (lambda u, v: O_ + (ax_ * cos(u * TAU) + v3([0, 1, 0]) * sin(u * TAU)) * r_ * (1 - v) + no_ * (o + .006 * (1 - (1 - v) ** 2))); skin(disc(.077, .0), 18, 3, no_, M('glow', '#2c6a44')); [tube([O_ + (ax_ * cos(t) + v3([0, 1, 0]) * sin(t)) * r_ + no_ * .0062 for t in span(0, TAU, 14)[:-1]], .0010, M('glow', '#7fd69a'), seg=4, res=1, closed=True) for r_ in (.026, .052)]; rod(O_ + no_ * .0075, O_ + (ax_ * .72 + v3([0, .66, 0])) * .072 + no_ * .004, .0018, M('glow', '#b6ffcb'), 4); [ball(.0045, O_ + ax_ * a + v3([0, b, 0]) + no_ * .006, M('glow', '#d9ffe2'), seg=6) for a, b in ((.03, .035), (-.045, .01), (.012, -.05))]
        [cyl(.010, .014, W((q, .030, -.030)), M('plastic', '#201e1b'), rot=(90, -46, 0), seg=10) for q in (-.07, -.035, 0)]; [screw(W((q, e, -.025)), '-z', .005) for q in (-.098, .098) for e in (.225, .022)]; box((.030, .012, .15), W((-.08, .003, .06)), RUB, (0, -46, 0), r=.003); box((.030, .012, .15), W((.08, .003, .06)), RUB, (0, -46, 0), r=.003)
        for a, b in (((-.27, 1.50, 1.325), (-.24, 1.402, 1.335)), ((-.60, 1.48, 1.290), (-.55, 1.402, 1.335)), ((-.83, 1.50, 1.150), (-.80, 1.402, 1.300))): tube([a, ((a[0] + b[0]) / 2, 1.44, b[2]), b], .008, HOSE, seg=6, res=3)
        sweep([(-.05, 1.402, 1.12), (-.047, 1.402, 1.345)], round_rect(.004, .004, .001, 1), IRN)
        # left of the wheel: a flask, a cup, a clip with papers; a bar to hold on to
        lathe([(.001, 0), (.030, 0), (.034, .010), (.034, .10), (.028, .112), (.024, .118), (.024, .145), (.001, .147)], (.955, 1.399, 1.26), M('metal', '#7d8a86'), seg=14); lathe([(.001, .006), (.034, .006), (.036, 0), (.040, .085), (.043, .088), (.037, .084), (.033, .010), (.001, .010)], (.905, 1.399, 1.17), M('part', '#c9c4b4'), seg=14); tube([(.945, 1.468, 1.17), (.972, 1.462, 1.17), (.972, 1.424, 1.17), (.942, 1.420, 1.17)], .005, M('part', '#c9c4b4'), seg=6, res=2); sweep([(.99, 1.45, 1.10), (.875, 1.45, 1.10), (.862, 1.45, 1.11), (.862, 1.45, 1.335)], round_rect(.026, .005, .002, 1), IRN, out=(0, 1, 0)); [rod((x, 1.399, z), (x, 1.45, z), .005, IRN, 5) for x, z in ((.985, 1.10), (.862, 1.11), (.862, 1.32))]
        # below: wires in a bundle with ties, a board with fuses, the heater and its hoses
        L_ = [(-.66, 1.30, 1.318), (-.40, 1.285, 1.322), (-.10, 1.305, 1.318), (.15, 1.29, 1.322), (.45, 1.31, 1.312), (.68, 1.33, 1.318)]; tube(L_, .016, HOSE, seg=7, res=3); [tube([(x, y + a, z - .014) for x, y, z in L_], .0045, M('plastic', c_), seg=4, res=3) for a, c_ in ((.013, '#a8372a'), (-.012, '#c9a23a'))]; [ring(.021, .003, p, M('plastic', '#d8d2be'), X, seg=10, n=4) for p in L_[1::2]]; [box((.030, .05, .030), (p[0], p[1] + .030, 1.332), IRN, r=.003) for p in L_[1:-1]]
        box((.30, .17, .018), (.02, 1.175, 1.328), OAK(.7), r=.003); [(box((.020, .11, .022), (.02 + q, 1.175, 1.308), M('part', '#e0dacb'), r=.003), cyl(.0065, .060, (.02 + q, 1.175, 1.294), M('glass', '#cfe0dc', 'lens'), seg=8), [cyl(.0085, .010, (.02 + q, 1.175 + e, 1.294), BRS, seg=8) for e in (-.034, .034)]) for q in (-.09, -.03, .03, .09)]; [tube([(.02 + q, 1.225, 1.305), (.02 + q, 1.262, 1.300), (.02 + q * .7, 1.290, 1.312)], .003, M('plastic', c_), seg=4, res=2) for q, c_ in ((-.09, '#a8372a'), (-.03, '#2f4a6b'), (.03, '#c9a23a'), (.09, '#3f6a4b'))]
        HT = M('part', '#5a6068'); box((.32, .22, .13), (-.47, 1.07, 1.283), HT, r=.012, seg=2); lathe([(.080, 0), (.083, .008), (.076, .013), (.070, .006), (.001, .004)], (-.51, 1.07, 1.218), IRN, '-z', seg=18); [box((.135, .004, .006), (-.51, 1.07 + q, 1.208), STL, (0, 0, a), r=0) for q, a in ((-.036, 0), (-.012, 0), (.012, 0), (.036, 0))]; cyl(.013, .018, (-.365, 1.115, 1.210), M('plastic', '#201e1b'), Z, seg=10); box((.05, .014, .002), (-.365, 1.072, 1.2172), BRS, r=0)
        for k in (0, 1): tube([(-.40 + k * .05, .965, 1.29), (-.39 + k * .05, .90, 1.292), (-.34 + k * .05, .86, 1.325), (-.33 + k * .05, .86, 1.350)], .013, HOSE, seg=7, res=3); ring(.0145, .003, (-.40 + k * .05, .945, 1.29), STL, seg=10, n=4)

    # ---- what stays when all is gone: two rails, cross pieces, pans to bolt the seats to
    with at('keep'):
        with half():
            sweep([(.5, .735, z) for z in (-1.77, .93)], [(-.035, -.035), (.035, -.035), (.035, -.026), (-.026, -.026), (-.026, .026), (.035, .026), (.035, .035), (-.035, .035)], IRN, out=(1, 0, 0), sharp=30)
            for z in (.56, -.46, -1.48): sheet(lambda u, v: [.5 + (.5 - u) * .42, .795, z + (v - .5) * .42], 2, 2, (0, 1, 0), RAW, r=.006, deep=.022, back=IRN); [nut((.5 + a, .80, z + b), Y, .011) for a in (-.17, .17) for b in (-.17, .17)]; [box((.012, .06, .06), (.5 + k * .042, .745, z), IRN, r=.003) for k in (1, -1)]; box((.10, .06, .012), (.5, .690, z + .10), IRN, r=.003)
            for z in (.05, -.97): weld((.462, .772, z - .05), (.462, .772, z + .05), .006)
        for z in (.56, -.46, -1.48): box((1.30, .055, .08), (0, .755, z), IRN, r=.008); [nut((x, .782, z), Y, .012) for x in (-.62, -.20, .20, .62)]
        rod((.5, .75, .9), (.5, 1.39, 1.06), .024, IRN, 12); lathe([(.060, 0), (.060, .014), (.034, .050), (.026, .070)], (.5, .765, .904), IRN, rot=(14, 0, 0), seg=16); rod((.38, .76, .93), (.485, 1.05, .975), .010, IRN, 6); rod((.62, .76, .93), (.515, 1.05, .975), .010, IRN, 6)

    # ---- parts
    w, h, d = s.S['hood']['size']; hx, hy, hz = s.S['hood']['at']
    with at('hood'):
        F_ = lambda q, z: [q * (w / 2 - .004), hy + .022 + .010 * (1 - q * q), z]; za, zb_ = hz - d / 2 + .006, hz + d / 2 - .006; HP = M('paint', lambda p, n: mix('#ffffff', '#a98a6c', .5 * noise(p[0] * 4, p[2] * 4, 2)), 'hood')
        sheet(lambda u, v: F_(1 - 2 * u, lerp(za, zb_, v)), 8, 5, (0, 1, 0), HP, r=.004, deep=.026, back=M('part', '#5f5348')); up = lambda x, z, o=0.: (x, F_(x / (w / 2 - .004), z)[1] + o, z)
        for k in (1, -1):                                               # raised scoops, each over its slot, that look back
            for i in range(5): z = hz + .37 - i * .165; skin(lambda u, v: up(k * .42 + lerp(.24, -.24, u), z + lerp(-.040, .030, v), .0042), 4, 2, (0, 1, 0), DRK); sheet(lambda u, v: up(k * .42 + lerp(.26, -.26, u), lerp(z - .042, z + .050, v), .0050 + .034 * (1 - v) ** .8 * clamp(min(8 * u, 8 * (1 - u)), .12, 1)), [0, .125, .5, .875, 1], [0, .35, .7, 1], (0, 1, -.3), M('paint', shade('#ffffff', .92), 'hood'), r=.002, deep=.004)
            nut(up(k * .42, hz - .46, .004), Y, .014)
        for z in (za + .05, hz - .02, zb_ - .05): box((w - .13, .030, .045), (0, hy - .012, z), IRN, r=.004)
        with half():
            tube([up(.66, zb_ - .07), up(.66, zb_ - .07, .055), up(.42, zb_ - .07, .055), up(.42, zb_ - .07)], .011, IRN, seg=7, res=2); [nut(up(w / 2 - .06, z, .004), Y, .017) for z in (za + .08, hz, zb_ - .06)]; cyl(.017, .22, (.55, hy + .010, za - .006), IRN, X, seg=10); box((.16, .018, .10), up(.55, za + .055, .004), IRN, r=.004); sweep([up(w / 2 - .022, z, .004) for z in (za + .02, zb_ - .02)], round_rect(.014, .036, .004, 1), M('paint', shade('#ffffff', .82), 'hood'), out=(0, 1, 0)); box((.040, .030, .05), (w / 2 - .16, hy - .020, zb_ - .02), STL, r=.004)
        sheet(lambda u, v: up(lerp(.085, -.085, u), lerp(za + .06, zb_ - .06, v), .006), 1, 3, (0, 1, 0), M('paint', shade('#ffffff', .84), 'hood'), r=.003, deep=.008); [nut(up(x, z, .007), Y, .010) for x in (-.065, .065) for z in (za + .10, zb_ - .10)]; letters('HOT', up(0, hz + .02, .0075), .085, M('matte', '#a8332a'), (-90, 90, 0), .0012)
    with instead(tube=lambda p, r, m, seg=8, res=5, t0=_c.tube, **k: t0(p, r, m, seg=4, res=1 if r < .002 else 3, **k)): headlamp(s, 'lampL', .098, rim=BLK, bars=True)
    x, y, z = s.S['lampL']['at']
    with at('lampL'): box((.030, .13, .030), (x, y - .115, z - .03), IRN, r=.005); box((.10, .012, .08), (x, y - .168, z - .03), IRN, r=.003); tube([(x, y - .02, z - .078), (x - .01, y - .08, z - .105), (x - .012, y - .14, z - .085), (x - .008, y - .164, z - .050)], .008, HOSE, seg=6, res=3); sweep([(x + .108 * cos(a), y + .108 * sin(a), z + .03) for a in span(.12 * PI, .88 * PI, 9)], [(-.003, -.045), (.003, -.045), (.003, .05), (-.003, .05)], IRN, out=lambda i, p: (p[0] - x, p[1] - y, 0)); [box((.016, .010, .030), (x + .104 * cos(a), y + .104 * sin(a), z + .015), IRN, (0, 0, math.degrees(a)), r=.002) for a in (.3 * PI, .7 * PI)]

    # ---- seats: every row from somewhere else. In front two from the machine itself: hide mended with tape, a bellows, arms that fold
    w, h, d = s.S['seatL']['size']; HID, HI2, PIP = M('leather', '#2f2a26'), M('leather', '#6b4a2c'), M('plastic', '#a8894a'); TAPE = M('matte', '#8f9290')
    def rotp(p, c_, a): a = math.radians(a); return (c_[0] + p[0], c_[1] + p[1] * cos(a) - p[2] * sin(a), c_[2] + p[1] * sin(a) + p[2] * cos(a))
    x0, y0, z0 = s.S['seatL']['at']; B = y0 - h / 2
    with at('seatL'):
        box((.36, .020, .40), (x0, B + .010, z0), IRN, r=.004)
        for k in (1, -1): sweep([(x0 + k * .15, B + .030, z0 + q) for q in (-.20, .21)], [(-.014, -.012), (.014, -.012), (.014, .012), (-.014, .012)], STL, out=(1, 0, 0))
        box((.32, .016, .34), (x0, B + .040, z0), IRN, r=.003); BE = lambda i: (.150 if i % 2 else .128); loft([[(x0 + px * (BE(i) / .15), B + .040 + i * .0172, z0 + pz * (BE(i) / .15)) for px, pz in round_rect(.30, .30, .05, 2)] for i in range(10)], RUB, sharp=20); box((.35, .016, .38), (x0, B + .204, z0 + .005), IRN, r=.004)
        cyl(.022, .040, (x0, B + .150, z0 + .185), M('plastic', '#201e1b'), Z, seg=12); rod((x0 + .16, B + .034, z0 + .20), (x0 + .16, B + .040, z0 + .255), .007, STL, 6); ball(.014, (x0 + .16, B + .040, z0 + .258), M('plastic', '#c23a2a'), seg=8); rod((x0, B + .150, z0 + .14), (x0, B + .150, z0 + .17), .010, STL, 7)
        c0 = (x0, B + .262, z0 + .025); on1 = lambda x, y, z: rotp((x, y, z), c0, -5); c1 = (x0, B + .300, z0 - .185); on2 = lambda x, y, z: rotp((x, y, z), c1, -9)
        f1, q1, r1, o1 = cushion([(-.225, -.045), (-.235, .0), (-.215, .040), (-.15, .046), (-.02, .040), (.10, .044), (.17, .052), (.215, .040), (.226, .005), (.215, -.040), (.19, -.052)], w * .90, on1, HID, HI2, 3, .075, .022, across=(.40, .56), q0=.24, q1=.88, groove=.008)
        f2, q2, r2, o2 = cushion([(.005, -.015), (.040, .02), (.058, .09), (.056, .17), (.040, .27), (.032, .34), (.026, .372), (-.005, .385), (-.030, .37), (-.040, .30), (-.042, .15), (-.038, .02), (-.02, -.018)], w * .88, on2, HID, HI2, 3, .070, .026, across=(.20, .32), q0=.06, q1=.46, groove=.008)
        for k in (1, -1):
            piping(f1, k * q1, .16, .86, r1, o1, PIP, .0036); piping(f2, k * q2, .05, .50, r2, o2, PIP, .0036)
            plate([(-.20, -.01), (-.15, -.045), (.17, -.030), (.17, -.012), (-.12, .010), (-.165, .14), (-.21, .14)], .006, (x0 + k * w * .458, c0[1] - .010, z0), IRN, rot=(0, -90, 0), r=.002); nut((x0 + k * (w * .458 + .004), c0[1] - .005, z0 - .165), X, .010)
            tube([(x0 + k * .212, B + .440, z0 - .235), (x0 + k * .212, B + .452, z0 - .17), (x0 + k * .212, B + .455, z0 + .04)], .009, STL, seg=6, res=2); pad((.046, .036, .20), (x0 + k * .213, B + .473, z0 - .050), HID, r=.35, n=2, puff=.003); cyl(.017, .022, (x0 + k * .212, B + .440, z0 - .235), IRN, X, seg=10)
        sheet(lambda u, v: v3(on2((1 - 2 * u) * w * .42, lerp(.0, .360, v), -.048 - .010 * (1 - (2 * u - 1) ** 2))), 4, 4, (0, 0, -1), M('part', '#4a4b45'), r=.006, deep=.016); [screw(on2(q * .15, e, -.0545), '-z', .008) for q in (1, -1) for e in (.04, .32)]
        for (a, b), ff, an in (((-.35, .30), f1, 0), ((.30, .24), f2, 0)): T_ = [[v3(ff(a + q * .11, b + e * .05)) for e in (-1, 0, 1)] for q in (-1, 0, 1)]; N_ = unit(np.cross(T_[2][1] - T_[0][1], T_[1][2] - T_[1][0])); N_ = N_ if N_.dot(v3([0, 1, .6])) > 0 else -N_; bi = lambda u, v: (lambda r_: r_[0] * (1 - 2 * v) + r_[1] * 2 * v if v < .5 else r_[1] * (2 - 2 * v) + r_[2] * (2 * v - 1))([(T_[0][j] * (1 - 2 * u) + T_[1][j] * 2 * u if u < .5 else T_[1][j] * (2 - 2 * u) + T_[2][j] * (2 * u - 1)) for j in range(3)]) + N_ * .0045; sheet(bi, [0, .5, 1], [0, .5, 1], N_, TAPE, r=.001, deep=.003)      # tape
        BW = M('cloth', '#1f1d1b'); sweep([on1(x, y, z) for x, y, z in ((.205, .02, -.17), (.190, .075, -.12), (.10, .066, .02), (.03, .058, .055), (-.10, .064, .03), (-.190, .075, -.12), (-.205, .02, -.17))], round_rect(.004, .042, .001, 1), BW, out=(0, 1, .2)); box((.058, .014, .050), on1(.02, .066, .055), BRT, rot=(-5, 0, 0), r=.004); box((.020, .005, .020), on1(.02, .074, .058), M('plastic', '#c23a2a'), (-5, 0, 0), r=.002)
    # in the middle: canvas laced into frames of tube
    x0, y0, z0 = s.S['seatBL']['at']; CV, CV2 = M('cloth', '#8a7a52'), M('leather', '#5a4028')
    with at('seatBL'):
        SP = [[(x0 + k * .205, B + .010, z0 + .19), (x0 + k * .205, B + .300, z0 + .225), (x0 + k * .205, B + .325, z0 + .19), (x0 + k * .205, B + .290, z0 - .16), (x0 + k * .205, B + .330, z0 - .205), (x0 + k * .205, B + .800, z0 - .255)] for k in (1, -1)]
        for p in SP: tube(p, .0135, IRN, seg=8, res=2)
        for k in (1, -1): rod((x0 + k * .205, B + .008, z0 - .19), (x0 + k * .205, B + .295, z0 - .17), .0125, IRN, 8); [lathe([(.030, 0), (.030, .008), (.016, .016)], (x0 + k * .205, B, z0 + q), IRN, seg=10) for q in (.19, -.19)]; rod((x0 + k * .205, B + .08, z0 + .196), (x0 + k * .205, B + .20, z0 - .177), .008, IRN, 6); ball(.018, (x0 + k * .205, B + .805, z0 - .256), RUB, seg=8)
        rod((x0 - .205, B + .060, z0 + .193), (x0 + .205, B + .060, z0 + .193), .010, IRN, 7); tube([(x0 - .205, B + .790, z0 - .254), (x0 - .10, B + .790, z0 - .275), (x0 + .10, B + .790, z0 - .275), (x0 + .205, B + .790, z0 - .254)], .011, IRN, seg=7, res=2); rod((x0 - .205, B + .290, z0 - .16), (x0 + .205, B + .290, z0 - .16), .011, IRN, 7)
        sg_ = lambda a: 1 - a * a; seat_ = lambda u, v: (lambda a, t: [x0 + a * .178, B + lerp(.292, .328, smooth(0, .9, t)) - .030 * sg_(a) * (1 - .4 * abs(2 * t - 1) ** 2) - .05 * smooth(.93, 1, t) ** 2, z0 + lerp(-.150, .222, t)])(1 - 2 * u, v); back_ = lambda u, v: (lambda a, t: [x0 + a * .178, B + lerp(.375, .770, t), z0 + lerp(-.209, -.252, t) - .034 * sg_(a) * (1 - .5 * abs(2 * t - 1) ** 2)])(1 - 2 * u, v)
        for ff, o in ((seat_, (0, 1, 0)), (back_, (0, 0, 1))):
            sheet(ff, 8, [0, .06, .2, .4, .6, .8, .94, 1], o, CV, r=.003, deep=.006, back=CV)
            for k in (.045, .955):
                sew([v3(ff(k + .03 * (1 if k < .5 else -1), v)) + v3(o) * .0005 for v in span(.03, .97, 5)], M('plastic', '#d8cdb0'), out=o)
                for v in (.10, .30, .50, .70, .90): p = v3(ff(.055 if k < .5 else .945, v)); lathe([(.0045, .002), (.0085, .0015), (.0085, -.004)], p, BRS, rot=(0, 0, 0) if o[1] else (90, 0, 0), seg=8)
            for k, X_ in ((.0, .205), (1., -.205)):                      # the lace, round the tube and through the eyes
                Lc = []
                for v in span(.08, .92, 10): p = v3(ff(.03 if k == 0 else .97, v)); Lc.append(p + v3(o) * .004 if len(Lc) % 2 == 0 else v3([x0 + X_ * 1.055, p[1] + (.012 if o[1] else 0), p[2] + (.012 if o[2] else 0)]))
                tube(Lc, .0036, ROPE, seg=5, res=1)
        pad((.30, .045, .30), (x0, B + .327, z0 + .030), M('cord', '#6f4a35'), (-5, 0, 0), r=.45, n=3, puff=.008, bend=lambda p: (p.x, p.y - .3 * (.0225 - p.x * p.x), p.z)); [ball(.009, (x0 + a, B + .336 + abs(a) * .03 - (b < 0) * .004, z0 + .03 + b), CV2, (1, .5, 1), 6) for a in (-.075, .075) for b in (-.07, .07)]
        pad((.30, .105, .045), (x0, B + .720, z0 - .262), CV2, (-6, 0, 0), r=.4, n=3, puff=.006, bend=lambda p: (p.x, p.y, p.z - .3 * (.0225 - p.x * p.x)))
        for k in (1, -1): sweep([(x0 + k * .200, B + .30, z0 - .150), (x0 + k * .185, B + .365, z0 - .10), (x0 + k * .11, B + .362, z0 + .03), (x0 + k * .02, B + .358, z0 + .06)], round_rect(.0035, .036, .001, 1), M('cloth', '#3a4334'), out=(0, 1, 0))
        box((.05, .012, .046), (x0, B + .360, z0 + .062), STL, r=.003)
    # at the back: a kitchen bench sawn in two, a fleece on it
    x0, y0, z0 = s.S['seatCL']['at']; FLC = M('carpet', '#b7a88a')
    with at('seatCL'):
        for k in (1, -1):
            for zz, yh in ((.185, .275), (-.185, .275)): sweep([(x0 + k * .195, B, z0 + zz), (x0 + k * .195, B + yh, z0 + zz)], round_rect(.040, .040, .006, 1), OAK(.66), out=(1, 0, 0)); box((.05, .05, .012), (x0 + k * .195, B + .020, z0 + zz + (.026 if zz > 0 else -.026)), IRN, r=.003); bolt((x0 + k * .195, B + .024, z0 + zz + (.034 if zz > 0 else -.034)), STL, .007, 'z')
            sweep([(x0 + k * .195, B + .255, z0 - .200), (x0 + k * .195, B + .56, z0 - .225), (x0 + k * .195, B + .835, z0 - .262)], round_rect(.030, .036, .005, 1), OAK(.72), out=(1, 0, 0)); box((.024, .055, .36), (x0 + k * .195, B + .235, z0), OAK(.60), r=.004); box((.020, .035, .36), (x0 + k * .195, B + .085, z0), OAK(.56), r=0)
        for i in range(4): box((.450, .024, .098), (x0, B + .288, z0 - .150 + i * .104), OAK((.80, .72, .86, .76)[i]), (0, 0, 0), r=.005); [cyl(.006, .004, (x0 + k * .195, B + .300, z0 - .150 + i * .104), STL, seg=6, r=0) for k in (1, -1)]
        for i, (y, hh) in enumerate(((.40, .060), (.52, .060), (.64, .060), (.775, .100))): zz = float(np.interp(y, (.255, .56, .835), (-.200, -.225, -.262))); box((.450, hh, .020), (x0, B + y, z0 + zz + .026), OAK((.78, .70, .84, .74)[i]), (-6, 0, 0), r=.006)
        fur = lambda u, v: (lambda a, t: [x0 + a * (.205 - .02 * _h(round(t * 9), 3)), B + .318 + .012 * noise(a * 7, t * 9, 2) - .010 * abs(a) ** 6, z0 + lerp(-.170, .215 + .012 * _h(round(a * 6)), t)])(1 - 2 * u, v); sheet(fur, 8, 7, (0, 1, 0), FLC, r=.008, deep=.018); fb = lambda u, v: (lambda a, t: [x0 + a * (.195 - .015 * _h(round(t * 9), 5)), B + lerp(.35, .73, t), z0 + lerp(-.170, -.205, t) + .010 * noise(a * 7, t * 9, 8)])(1 - 2 * u, v); sheet(fb, 8, 6, (0, 0, 1), FLC, r=.008, deep=.016)
        for y in (.44, .66): zz = float(np.interp(y, (.35, .73), (-.170, -.205))); sweep([(x0 + .222, B + y, z0 + zz - .02), (x0 + .205, B + y, z0 + zz + .004), (x0 + .10, B + y, z0 + zz + .011), (x0 - .10, B + y, z0 + zz + .011), (x0 - .205, B + y, z0 + zz + .004), (x0 - .222, B + y, z0 + zz - .02)], round_rect(.0035, .026, .001, 1), M('leather', '#4a3524'), out=(0, 0, 1))
        for k in (1, -1): sweep([(x0 + k * .215, B + .30, z0 - .140), (x0 + k * .200, B + .345, z0 - .10), (x0 + k * .11, B + .345, z0 + .03), (x0 + k * .02, B + .345, z0 + .06)], round_rect(.0035, .036, .001, 1), M('cloth', '#3a4334'), out=(0, 1, 0))
        box((.05, .012, .046), (x0, B + .347, z0 + .062), STL, r=.003)


def bead_(v): return -(1 if .2 < v < .4 or .6 < v < .8 else 0)


def stripes(P, w, h, n, nu, nv, worn=False):
    """slanting stripes, yellow and black. P(a, v) -> point, a 0..1 across, v 0..1 upwards"""
    yel, blk = '#c79a2a', '#1b1715'
    for i in range(n):
        c0 = yel if i % 2 else blk; col = (lambda p, n_, c0=c0: mix(c0, '#7d7164', .85 * smooth(.60, .85, noise(p[0] * 5, p[1] * 9, 3) + .35 * smooth(.95, .55, p[1])))) if worn else (lambda p, n_, c0=c0: mix(c0, '#6b5a48', .45 * noise(p[0] * 9, p[1] * 9, 7)))
        k = h / w; sheet(lambda u, v, i=i: P(lerp(clamp(i / n * (1 + k) - k * (1 - v)), clamp((i + 1) / n * (1 + k) - k * (1 - v)), u), v), nu, nv, (0, 0, 1), M('part', col), hem=False)


if __name__ == '__main__': run()
