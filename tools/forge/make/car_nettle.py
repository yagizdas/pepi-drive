import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from mathutils.geometry import delaunay_2d_cdt


# ------------------------------------------------------------------ helpers for the hatchbacks and the limousine (car_wattle.py and car_limo.py take them from here)
def inside(p, L):
    c = False
    for i in range(len(L)):
        a, b = L[i - 1], L[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def area(L): return sum(L[i - 1][0] * L[i][1] - L[i][0] * L[i - 1][1] for i in range(len(L))) / 2
def rounded(pts, r, n=5):
    """a polygon with round corners"""
    o = []
    for i, p in enumerate(pts):
        a, b, p = np.array(pts[i - 1], float), np.array(pts[(i + 1) % len(pts)], float), np.array(p, float); d, e = a - p, b - p; rr = min(r, np.linalg.norm(d) * .45, np.linalg.norm(e) * .45); A, B = p + unit(d) * rr, p + unit(e) * rr
        for t in span(0, 1, n): o.append(tuple(A * (1 - t) ** 2 + p * 2 * t * (1 - t) + B * t * t))
    return o


def pressed(f, us, vs, out, mat, holes=(), r=.0045, deep=.02, lip=None, back=None, eps=1e-3, hem=True):
    """like sheet(), but with holes: loops of (u, v). The edge of a hole is rolled inwards, `lip` deep"""
    us = span(0, 1, us) if isinstance(us, int) else sorted(us); vs = span(0, 1, vs) if isinstance(vs, int) else sorted(vs); q = lambda u, v: v3(f(u, v)); SU = max(.05, np.linalg.norm(q(1, .5) - q(0, .5))); SV = max(.05, np.linalg.norm(q(.5, 1) - q(.5, 0))); H = [list(h) if area(h) < 0 else list(h)[::-1] for h in holes]
    rim = [(u, vs[0]) for u in us] + [(us[-1], v) for v in vs[1:]] + [(u, vs[-1]) for u in us[-2::-1]] + [(us[0], v) for v in vs[-2:0:-1]]; pts = list(rim); loops = [list(range(len(rim)))]
    for h in H: loops.append(list(range(len(pts), len(pts) + len(h)))); pts += h
    near = lambda p: any(inside(p, h) or min(math.hypot((p[0] - x) * SU, (p[1] - y) * SV) for x, y in h) < .012 for h in H)
    pts += [(u, v) for u in us[1:-1] for v in vs[1:-1] if not near((u, v))]
    E = [(l[i - 1], l[i]) for l in loops for i in range(len(l))]; co, _, fa, ov, _, _ = delaunay_2d_cdt([Vector((u * SU, v * SV)) for u, v in pts], E, [], 0, 1e-6); W = {i: k for k, l in enumerate(ov) for i in l}; sn = lambda x: 0. if x < 1e-5 else 1. if x > 1 - 1e-5 else x; UV = [(sn(c[0] / SU), sn(c[1] / SV)) for c in co]; n = len(UV)
    P = np.empty((n, 3)); N = np.empty((n, 3)); DU = np.empty((n, 3)); DV = np.empty((n, 3))
    for i, (u, v) in enumerate(UV): du = q(min(1, u + eps), v) - q(max(0, u - eps), v); dv = q(u, min(1, v + eps)) - q(u, max(0, v - eps)); P[i] = q(u, v); DU[i] = unit(du); DV[i] = unit(dv); N[i] = unit(np.cross(du, dv))
    w = 1 if sum(float(N[i].dot(v3(out(P[i]) if callable(out) else out))) for i in range(n)) >= 0 else -1; N *= w; T = []
    for t in fa:
        c = [sum(UV[i][k] for i in t) / 3 for k in (0, 1)]
        if any(inside(c, h) for h in H): continue
        s = area([(co[i][0], co[i][1]) for i in t])
        if abs(s) < 1e-9: continue
        T.append([t[0], t[1], t[2]] if (s > 0) == (w > 0) else [t[0], t[2], t[1]])
    P0 = P.copy(); A = [P0]; B = [N]; top = n; I = [i for t in T for i in t]; UVs = list(UV); quad = lambda a, b, c, d: [a, b, c, a, c, d] if w > 0 else [a, c, b, a, d, c]
    for k, l in enumerate(loops if hem else []):
        ix = [W[i] for i in l]; m = len(ix); R = []; mid = P[ix].mean(0)
        for j, i in enumerate(ix):
            e = np.zeros(3); c = 1
            if k == 0:
                u, v = UV[i]; c = 0
                for z, D in ((u < 1e-6, -DU[i]), (u > 1 - 1e-6, DU[i]), (v < 1e-6, -DV[i]), (v > 1 - 1e-6, DV[i])):
                    if z: e = e + D; c += 1
            else: t = P[ix[(j + 1) % m]] - P[ix[j - 1]]; e = np.cross(N[i], t); e = e if e.dot(mid - P[i]) > 0 else -e
            e = unit(e - N[i] * e.dot(N[i])); R.append((e, 1.3 if c > 1 else 1.)); P0[i] = P[i] - e * r * R[-1][1]
        dp = deep if k == 0 or lip is None else lip; prev = ix
        for o, d, a, join in rolled(r, dp):
            A.append(np.array([P[i] + e * r * g_ * o - N[i] * r * d for i, (e, g_) in zip(ix, R)])); B.append(np.array([unit(N[i] * cos(a) + e * sin(a)) for i, (e, g_) in zip(ix, R)])); UVs += [UV[i] for i in ix]; cur = list(range(top, top + m)); top += m
            for j in range(m if join else 0): I += quad(prev[j], cur[j], cur[(j + 1) % m], prev[(j + 1) % m])
            prev = cur
    _raw_(np.concatenate(A), np.concatenate(B), I, mat, UVs)
    if back is not None:                                                 # the inner side, with half as many steps
        half_ = lambda l: [x for i, x in enumerate(l) if i % 2 == 0 or i == len(l) - 1]
        def g(u, v): du = q(min(1, u + eps), v) - q(max(0, u - eps), v); dv = q(u, min(1, v + eps)) - q(u, max(0, v - eps)); return q(u, v) - unit(np.cross(du, dv)) * w * (deep - .001)
        pressed(g, half_(us), half_(vs), (lambda p: -v3(out(p))) if callable(out) else -v3(out), back, holes=[h[::2] for h in holes], hem=False)
import car as _car
_raw_ = lambda *a: _car._raw(*a)


def seal(f, loop, sz=.011, chrome=None, out=(0, 0, 1), col=RUBBER):
    """the rubber round a pane: loop of (u, v) on f, thinned out"""
    E = [v3(f(*p)) for p in loop]; sweep(E, [(sz * a, sz * b) for a, b in ((-.7, -.8), (.45, -.9), (.75, -.35), (.75, .35), (.45, .9), (-.7, .8))], M('rubber', col), out=out, closed=True, sharp=70)
    if chrome: sweep([p + unit(v3(out(0, p) if callable(out) else out)) * sz * .7 for p in E], [(-.0025, -.0045), (.0015, -.0040), (.0030, 0), (.0015, .0040), (-.0025, .0045)], chrome, out=out, closed=True, sharp=70)
def pane(f, loop, name, depth=.012, col='#c2d8d4', n=4, out=(0, 0, 1)):
    """glass a little behind the sheet, larger than its hole"""
    a = min(p[0] for p in loop) - .008; b = max(p[0] for p in loop) + .008; c = min(p[1] for p in loop) - .008; d = max(p[1] for p in loop) + .008; o = lambda p: unit(v3(out(0, p) if callable(out) else out)); skin(lambda u, v: (lambda p: p - o(p) * depth)(v3(f(lerp(a, b, u), lerp(c, d, v)))), n, 3, out if not callable(out) else (lambda p: out(0, p)), M('glass', col, name))


class Rear:
    """the back of a hatchback: at(q, y), q -1..1 across. rake: z of its outer edge over y, depth: how far the middle stands out"""
    def __init__(k, s, rake, depth, n=4., m=2.): k.s, k.z, k.d, k.n, k.m = s, curve(rake), curve(depth), n, m
    def w(k, y):
        s = k.s; z = s.zr; a, b = s.ys(z), s.ft(z)
        if y <= a: return s.hw(z, y)
        lo, hi = s.hx(z), s.up(k.z(y), max(y, s.belt)); e = lo + (s.xt(z) - lo) * max(0, 1 - clamp((y - a) / s.drop) ** s.roll) ** (1 / s.roll); return e if y < b - .012 else lerp(e, hi, smooth(b - .012, b + .012, y))
    def at(k, q, y): return [q * k.w(y), y, k.z(y) - k.d(y) * max(0, 1 - abs(q) ** k.n) ** (1 / k.m)]
    def x(k, x, y): return k.at(clamp(x / k.w(y), -1, 1), y)


def cladding(s, a, over, prof, mat, zlo=None, zhi=None, n=18, deep=.010):
    """the moulding round a wheel arch. prof: (radius from the opening, out of the skin). zlo, zhi: where it is cut (the edge of a door)"""
    az, ay, r = a; k = span(0, 1, len(prof) - 1); dr = lambda v: np.interp(v, k, [p[0] for p in prof]); dx = lambda v: np.interp(v, k, [p[1] for p in prof])
    def f(u, v):
        q = r + dr(v); e = math.asin(clamp((s.sill - .012 - ay) / q, -1, 1)); a0 = e if zhi is None else max(e, math.acos(clamp((zhi - az) / q, -1, 1))); a1 = PI - e if zlo is None else min(PI - e, math.acos(clamp((zlo - az) / q, -1, 1))); t = lerp(a0, a1, u); y, z = ay + sin(t) * q, az + cos(t) * q; return [s.hw(z, min(y, s.ys(z))) + over * dx(v), y, z]
    sheet(f, n, k, (1, 0, 0), mat, r=.0025, deep=deep)


def kick(s, a, zlim, mat, side=1, y0=None):
    """carpet over the part of a wheel house that reaches into the cabin. side 1: what is behind zlim (front wheels), -1: before it"""
    az, ay, r = a; xi = s.c['track'] / 2 - .2 - .010; r += .016; al = math.acos(clamp((zlim - az) / r, -1, 1)); e = math.asin(clamp((s.floor - ay) / r, -1, 1)); a0, a1 = (al, PI - e) if side > 0 else (e, al); base = s.floor
    skin(lambda u, v: [lerp(xi, s.hw(az + cos(lerp(a0, a1, u)) * r, ay + sin(lerp(a0, a1, u)) * r) - .022, v), ay + sin(lerp(a0, a1, u)) * r, az + cos(lerp(a0, a1, u)) * r], 14, 1, lambda p: (0, p[1] - ay, p[2] - az), mat); skin(lambda u, v: [xi, lerp(base, max(base, ay + sin(lerp(a0, a1, u)) * r), v), az + cos(lerp(a0, a1, u)) * r], 14, 1, (-1, 0, 0), mat)


def corner_lamp(x, y, z, w, h, d, bez, parts, ry=0):
    """a tail lamp that goes round the corner. parts from the top: (share of the height, colour, name of the light or None, its colour)"""
    B = lambda o: (x + o[0], y + o[1], z + o[2]); pad((w + .014, h + .016, d), (x - .004, y, z + .012), bez, (0, ry, 0), r=.30, n=3); yy = h / 2
    for k, col, gl, lit in parts:
        hh = h * k; c = yy - hh / 2; yy -= hh; pad((w, hh - .005, d), B((0, c, 0)), M('plastic', col), (0, ry, 0), r=.22, n=2)
        for i in (-1, 0, 1): box((w * .86, .0025, .004), B((-.002, c + i * hh * .24, -d / 2 - .001)), M('plastic', shade(col, .72)), (0, ry, 0), r=.0006)
        if gl: pad((w + .003, hh - .004, d + .010), B((0, c, 0)), M('glow', lit, 'glow:' + gl), (0, ry, 0), r=.22, n=2)


def valance(s, dir=1, col='#2b2725'):
    low = s.k['low']; z = s.zf if dir > 0 else s.zr; sheet(lambda u, v: [(u * 2 - 1) * s.hw(z, low) * .965, lerp(s.clear + .05, low + .012, v), z + dir * (.018 * (1 - (u * 2 - 1) ** 4) - .025 - .03 * (1 - v))], [0, .02, .08, .25, .5, .75, .92, .98, 1], 2, (0, 0, dir), M('matte', col), deep=.02)
def noseuv(s, x, y, end='nose'):
    z = s.zf if end == 'nose' else s.zr; low = s.k['low']; return (clamp(x / s.hw(z, min(y, s.ys(z))), -1, 1) + 1) / 2, clamp((y - low) / (s.top(x, z) - low))
def spot(x, y, z, r, col='#1f2022', glow='glow:front', rim=None):
    """an extra lamp: a black pot, a pale bowl, ribbed glass"""
    lathe([(.001, -.050), (r * .55, -.046), (r * .92, -.022), (r, .016)], (x, y, z), M('plastic', col), 'z', seg=20, smooth_=50); lathe([(r, .014), (r * 1.05, .026), (r * 1.02, .038), (r * .92, .038), (r * .90, .026)], (x, y, z), rim or M('plastic', col), 'z', seg=20, smooth_=50); lathe([(r * .92, .024), (r * .6, .006), (.001, -.002)], (x, y, z), M('matte', '#d9d5c6'), 'z', seg=18); ball(.011, (x, y, z + .006), M('matte', '#efe6c8'), seg=8)
    lathe([(r * .92, .031), (r * .5, .037), (.001, .039)], (x, y, z), M('glass', '#c2d8d4', 'lens'), 'z', seg=18); lathe([(r * .86, .027), (r * .5, .033), (.001, .035)], (x, y, z), M('glow', '#fff1c9', glow), 'z', seg=14); box((.014, .05, .014), (x, y - r - .012, z), M('part', IRON), r=.002)
    for i in (-1, 0, 1): q = i * r * .45; e = math.sqrt(max(0, (r * .88) ** 2 - q * q)); rod((x + q, y - e, z + .0375), (x + q, y + e, z + .0375), .0012, M('glass', '#e6efec', 'lens'), 4)
def cant(s, col):
    """the inside of the roof edge, between its lining and the gutter"""
    with half(): sheet(lambda u, v: (lambda a, b: lerp(a, b, v))(v3(s.roof(.94, u)) * [1, 0, 1] + v3([0, min(s.roof(.94, u)[1], s.H - .022) - .030, 0]), v3([s.roof(1, u)[0] - .006, s.yg - .008, s.roof(1, u)[2]])), 14, [0, .5, 1], (-1, -1, 0), M('plastic', col), r=.002, deep=.006)
def surround(s, col):
    """inside, round the windscreen: closes the way from its rubber to the lining of the roof and to the pillars"""
    lo, hi, d = edges(s, 'windscreen'); m = M('plastic', col); top = lambda q: (lambda p: v3([p[0], min(p[1], s.H - .022) - .0335, p[2]]))(s.roof(q * .965, .965)); sheet(lambda u, v: (lambda q: lerp(hi(q) + v3([0, .006, -.012]), top(q), v))(u * 2 - 1), 12, 1, (0, -1, -.4), m, r=.002, deep=.006)
    with half():
        y0, y1 = s.ft(s.zc) + .01, s.yg; sheet(lambda u, v: (lambda y: lerp(lerp(lo(1.), hi(1.), v) + v3([-.012, 0, -.012]), v3([s.up(s.zA(y), max(y, s.belt)) - .022, y + .010 * v, s.zA(y) - .040]), u))(lerp(y0, y1, v)), 1, 5, (-.4, 0, -1), m, r=.002, deep=.006)
def bowl(s, r, col='#d9d5c6'):
    """a pale reflector in a lamp of the library"""
    x, y, z = s.S['lampL']['at']
    with at('lampL'): lathe([(r * .85, .0235), (r * .7, -.008), (r * .4, -.030), (.001, -.036)], (x, y, z), M('matte', col), 'z', seg=20)
ACROSS = [(q + 1) / 2 for q in (-1, -.995, -.975, -.93, -.84, -.68, -.45, -.2, 0, .2, .45, .68, .84, .93, .975, .995, 1)]


def hatch(s, R, y0, y1, w, win, rwin=.05, liner='#2f3234', creases=None, mat=None, rows=(), xs=()):
    """the tailgate as a whole: a pressed sheet with its window, frame inside, struts. w(y): half width. win: half width below, above, y below, above"""
    dz = creases or (lambda x, y: 0); f = lambda u, v: (lambda p: [p[0], p[1], p[2] - dz(p[0], p[1])])((lambda y: R.x((1 - 2 * u) * w(y), y))(lerp(y0, y1, v))); uv = lambda x, y: ((1 - x / w(y)) / 2, (y - y0) / (y1 - y0)); a, b, c, d = win; L = [uv(*p) for p in rounded([(a, c), (b, d), (-b, d), (-a, c)], rwin)]; ys = sorted({y0, y1, y0 + .01, y1 - .01, s.belt - .06, s.belt - .02, *np.linspace(y0 + .05, s.belt - .08, 6), *np.linspace(c + .06, d, 4), *rows})
    with at('trunk'):
        pressed(f, [(1 - q) / 2 for q in sorted({1, .985, .95, .88, .75, .5, .25, 0, -.25, -.5, -.75, -.88, -.95, -.985, -1, *xs, *[-x for x in xs]})], [(y - y0) / (y1 - y0) for y in ys], (0, .1, -1), M('paint', '#ffffff', 'trunk'), holes=[L], deep=.034, lip=.020, back=M('plastic', liner)); seal(f, L, .012, out=(0, .15, -1)); pane(f, L, 'window', .012, out=(0, .15, -1), n=6); return f, L, uv


def quarter_window(s, za, R, y0, hole, r=.05, name='windowL', back='#5a5e60', chrome=None, sz=.011, edge=None):
    """the side behind the last door, above the waist, with its pane. hole: corners (z, y)"""
    y1 = s.yg + .006; e = edge or (lambda y: R.z(y)); zz = lambda u, y: lerp(za, e(y), u); f = lambda u, v: (lambda y: [s.up(zz(u, y), max(y, s.belt)), y, zz(u, y)])(lerp(y0, y1, v)); uv = lambda z, y: ((z - za) / (e(y) - za), (y - y0) / (y1 - y0)); L = [uv(*p) for p in rounded(hole, r)]
    pressed(f, [0, .02, .1, .3, .5, .7, .85, .92, .96, .98, 1], [0, .05, .3, .6, .9, 1], (1, .1, 0), PAINT(), holes=[L], deep=.030, lip=.02, back=M('plastic', back)); seal(f, L, sz, chrome, out=(1, .15, 0)); pane(f, L, name, .012, out=(1, .15, 0)); return f


def hatch_body(s, R, y0, w, back, lo):
    """what stands round the tailgate: the panel below it, the corners, the bar under the roof, the frame one sees when it is open"""
    T = M('paint', '#ffffff', 'tail'); S = s.S['trunk']; y1 = S['at'][1] + S['size'][1] / 2; g_ = .006
    sheet(lambda u, v: R.at(1 - 2 * u, lerp(lo, y0 - g_, v)), ACROSS, [0, .06, .3, .6, .94, 1], (0, 0, -1), T, deep=.03, back=M('matte', back))
    def cor(u, v): y = lerp(y0 - .004, y1 + .02, v); a = (w(y) + g_) / R.w(y); return R.at(lerp(a, 1, 1 - (1 - u) ** 2), y)
    with half():
        sheet(cor, [0, .2, .45, .7, .88, 1], [(y - y0 + .004) / (y1 + .024 - y0) for y in (y0 - .004, y0 + .02, .70, *[s.ys(s.zr) + t * s.drop for t in (-.3, .1, .4, .66, .86, .97)], s.ft(s.zr) + .013, s.ft(s.zr) + .05, 1.12, y1 - .1, y1 + .02)], (.3, 0, -1), T, r=.003, deep=.03, back=M('plastic', back))
        sweep([(w(y) + .012, y, R.x(w(y), y)[2] + .040) for y in span(y0 - .01, y1 + .01, 6)], round_rect(.05, .045, .008, 1), PAINT(.92)); sweep([(w(y) - .008, y, R.x(w(y) - .01, y)[2] + .046) for y in span(y0, y1 - .01, 6)], round_rect(.014, .016, .005, 2), M('rubber', RUBBER))
    def head(u, v): a = 1 - 2 * u; p = v3(s.roof(a, 0)); b = v3(R.x(p[0], min(y1 + .002, p[1] - .002))); b[1] = min(y1 + .004, p[1] - .001); return lerp(b, p + v3([0, -.002, -.004]), v)
    sheet(head, ACROSS, 2, (0, .2, -1), PAINT(), r=.004, deep=.03, back=M('plastic', back)); sweep([(x, y1 + .012, R.x(x, y1)[2] + .045) for x in span(-w(y1), w(y1), 8)], round_rect(.045, .04, .008, 1), PAINT(.92)); sheet(lambda u, v: [(1 - 2 * u) * (w(y0) - .01), y0 - .010, R.x((1 - 2 * u) * (w(y0) - .02), y0)[2] + .012 + v * .09], 6, 1, (0, 1, 0), M('part', '#6d655a'), deep=.02)
    cyl(.02, .05, (0, y0 + .004, R.x(0, y0)[2] + .05), M('metal', STEEL), seg=10)


def struts(s, w, y1, z, y0):
    for k in (1, -1): rod((k * (w(y1) - .045), y1 - .10, z), (k * (w(.9) - .070), lerp(y1, y0, .52), z - .012), .009, M('part', '#24262a'), 8); rod((k * (w(.9) - .070), lerp(y1, y0, .50), z - .012), (k * (w(.9) - .050), y0, z - .022), .005, M('metal', STEEL), 6)


# ------------------------------------------------------------------ what my four cars are furnished with (car_wattle.py, car_limo.py and car_tusker.py take it from here as well)
def words(t, size, p, mat, thick=.0012, rot=(0, 0, 0), bold=.0, wide=1., space=1.1):
    """raised letters that face the front; rot turns them"""
    from mathutils import Matrix
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = t; cu.size = size; cu.extrude = thick; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = bold; cu.resolution_u = 2 if size > .06 else 1; cu.space_character = space; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('x', me); _car.F.put(o, mat); o.data.transform(Matrix(((wide, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return take(turn(o, p, rot))


ROUGH = [0]
def plain(f):
    """for what few people ever see (under the car, under the dashboard, round the engine): no round edges, fewer corners"""
    def g(*a, **o):
        ROUGH[0] += 1
        try: return f(*a, **o)
        finally: ROUGH[0] -= 1
    g.__doc__ = f.__doc__; return g


# ---- the shapes of the library with no more corners than one can see. They take the place of its own as well (only these four cars run with this file)
_box, _cyl, _lathe, _tube, _ball, _pad, _sweep, _ring, _loaf = box, cyl, lathe, tube, ball, pad, sweep, ring, loaf
def thin(P, tol, most=.30, closed=False):
    """which points of a line are needed: what is left out lies nearer than tol, and no gap is longer than `most` (the shade is kept in the corners)"""
    P = [v3(p) for p in P]; n = len(P); keep = {0, n - 1}
    def go(a, b):
        if b - a < 2: return
        d = P[b] - P[a]; l = float(d.dot(d)); D = [float(np.linalg.norm(P[i] - P[a] - d * (clamp(float((P[i] - P[a]).dot(d)) / l) if l > 1e-12 else 0))) for i in range(a + 1, b)]; i = int(np.argmax(D))
        if D[i] > tol or l > most * most: k = a + 1 + i if D[i] > tol * .5 else (a + b) // 2; keep.add(k); go(a, k); go(k, b)
    if closed: keep.add(n // 2); go(0, n // 2); go(n // 2, n - 1)
    else: go(0, n - 1)
    return sorted(keep)
def bent(P, closed=False, n=6):
    """the round line that Blender draws through the points, in small steps, and where on it (in points) each step is"""
    P = [v3(p) for p in P]; m = len(P); H = []
    for i, p in enumerate(P):
        a, b = P[i - 1] if i or closed else None, P[(i + 1) % m] if i < m - 1 or closed else None; a = 2 * p - b if a is None else a; b = 2 * p - a if b is None else b; la, lb = float(np.linalg.norm(p - a)) or 1, float(np.linalg.norm(b - p)) or 1; t = (b - p) / lb + (p - a) / la; k = (float(np.linalg.norm(t)) or 1) * 2.5614; H.append((p - t * la / k, p + t * lb / k))
    o, q = [], []
    for i in range(m if closed else m - 1):
        a, b, c, d = P[i], H[i][1], H[(i + 1) % m][0], P[(i + 1) % m]
        for j in range(n): t = j / n; o.append(a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3); q.append(i + t)
    return (o, q) if closed else (o + [P[-1]], q + [m - 1.])
def tube(pts, rad, mat, seg=8, res=5, closed=False, smooth_=True, radii=None):
    o, q = bent(pts, closed) if smooth_ and res > 1 and len(pts) > 2 else ([v3(p) for p in pts], [float(i) for i in range(len(pts))])
    if len(o) > 2: K = thin(o + [o[0]] if closed else o, .0004 + .04 * rad, .30, closed); K = [i for i in K if i < len(o)] if not radii else range(0, len(o), 2) if len(o) > len(pts) else range(len(o)); radii = [float(np.interp(q[i], range(len(radii)), radii)) for i in K] if radii else None; o = [o[i] for i in K]
    return _tube(o, rad, mat, min(seg, 5 if ROUGH[0] else 9, 4 if rad < .0042 else 5 if rad < .0052 else 6 if rad < .0125 else 8), 1, closed, False, radii)
def rod(a, b, rad, mat, seg=8): return tube([a, b], rad, mat, seg=seg, res=1, smooth_=False)
def sweep(path, sec, mat, out=(1, 0, 0), closed=False, sharp=40, caps=True):
    P = [v3(p) for p in path]; sec = [sec[i] for i in thin([(*p, 0) for p in [*sec, sec[0]]], .0006, 9, True) if i < len(sec)]      # corners of a millimetre are left sharp
    if len(P) > 3 and not (callable(out) and not closed): K = [i for i in thin(P + [P[0]] if closed else P, .0002, .30, closed) if i < len(P)]; o_ = (lambda i, p: out(K[i], p)) if callable(out) else out; return _sweep([P[i] for i in K], sec, mat, o_, closed, sharp, caps)
    return _sweep(path, sec, mat, out, closed, sharp, caps)
def box(size, at_, mat, rot=(0, 0, 0), r=.004, seg=1, taper=1.): return _box(size, at_, mat, rot, r=0 if min(size) < .011 or ROUGH[0] else r, seg=min(seg, 1 if min(size) < .03 else 2), taper=taper)      # small pieces without round edges: nobody sees them, and there are many
def cyl(rad, h, at_, mat, axis='y', rot=None, top=None, r=.002, seg=16): return _cyl(rad, h, at_, mat, axis, rot, top, 0 if rad < .013 or ROUGH[0] else r, min(seg, 8 if ROUGH[0] else 12 if rad < .020 else 16))
def lathe(pts, at_, mat, axis='y', rot=None, seg=20, smooth_=35):
    """round enough for its size, with a point in its middle instead of a tiny hole"""
    R = max(p[0] for p in pts); pts = [(0 if p[0] < .0016 and i in (0, len(pts) - 1) else p[0], p[1]) for i, p in enumerate(pts)]; pts = [pts[i] for i in thin([(*p, 0) for p in pts], min(.0006, R * .03), 9)] if len(pts) > 4 else pts; return _lathe(pts, at_, mat, axis, rot, min(seg, 10 if ROUGH[0] else 99, 7 if R < .009 else 9 if R < .016 else 12 if R < .032 else 16 if R < .055 else 20 if R < .09 else 26), smooth_)
def ball(rad, at_, mat, scale=(1, 1, 1), seg=14): return _ball(rad, at_, mat, scale, min(seg, 6 if rad < .012 else 10))
def ring(R, r, at_, mat, axis='y', rot=None, seg=24, n=6): return _ring(R, r, at_, mat, axis, rot, min(seg, 16 if R < .05 else 20 if R < .09 else 24), min(n, 4 if r < .004 else 6))
def pad(size, at_, mat, rot=(0, 0, 0), r=.35, n=2, puff=0., bend=None): m = sorted(size); return _pad(size, at_, mat, rot, r, n if bend or puff or m[0] > .055 else min(n, 1 if m[1] < .055 else 2), puff, bend)


def sheet(f, us, vs, out, mat, r=.0045, deep=.02, back=None, hem=True, eps=1e-3, hole=None):
    """like the one of the library. A small edge is rolled over in one step instead of two, a very small one is simply folded; the inner side gets half as many steps"""
    us = span(0, 1, us) if isinstance(us, int) else list(us); vs = span(0, 1, vs) if isinstance(vs, int) else list(vs); nu, nv = len(us), len(vs); q = lambda u, v: v3(f(u, v)); P, N, DU, DV = (np.empty((nv, nu, 3)) for _ in range(4))
    for j, v in enumerate(vs):
        for i, u in enumerate(us): du = q(min(1, u + eps), v) - q(max(0, u - eps), v); dv = q(u, min(1, v + eps)) - q(u, max(0, v - eps)); P[j, i] = q(u, v); DU[j, i] = unit(du); DV[j, i] = unit(dv); N[j, i] = unit(np.cross(du, dv))
    bad = np.linalg.norm(N, axis=2) < .5; w = 1 if sum(float(N[j, i].dot(v3(out(P[j, i]) if callable(out) else out))) for j in range(nv) for i in range(nu)) >= 0 else -1; N *= w
    for j, i in zip(*np.nonzero(bad)): N[j, i] = N[min(max(j, 1), nv - 2) if nv > 2 else j, min(max(i, 1), nu - 2) if nu > 2 else i]
    quad = lambda a, b, c, d: [a, b, c, a, c, d] if w > 0 else [a, c, b, a, d, c]; idx = lambda j, i: j * nu + i; UV = [(u, v) for v in vs for u in us]; P0 = P.copy(); R = []
    loop = [(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] + [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)]
    for j, i in loop if hem else ():
        E = [D for z, D in ((i == 0, -DU[j, i]), (i == nu - 1, DU[j, i]), (j == 0, -DV[j, i]), (j == nv - 1, DV[j, i])) if z]; n = N[j, i]; e = sum(E); e = unit(e - n * e.dot(n)); R.append((e, 1.3 if len(E) > 1 else 1.)); P0[j, i] = P[j, i] - e * (r if r > .0016 else 0) * R[-1][1]
    gap = lambda i, j, i2, j2: hole and hole[0] < (us[i] + us[i2]) / 2 < hole[1] and hole[2] < (vs[j] + vs[j2]) / 2 < hole[3]
    I = [k for j in range(nv - 1) for i in range(nu - 1) if not gap(i, j, i + 1, j + 1) for k in quad(idx(j, i), idx(j, i + 1), idx(j + 1, i + 1), idx(j + 1, i))]; A, B = [P0.reshape(-1, 3)], [N.reshape(-1, 3)]; m = len(loop); top = nu * nv; prev = [idx(*l) for l in loop]
    for o, d, a, join in rolled(r, deep) if hem else ():
        A.append(np.array([P[l] + e * r * k * o - N[l] * r * d for l, (e, k) in zip(loop, R)])); B.append(np.array([unit(N[l] * cos(a) + e * sin(a)) for l, (e, k) in zip(loop, R)])); UV += [(us[i], vs[j]) for j, i in loop]; cur = list(range(top, top + m)); top += m
        if join: I += [x for k in range(m) for x in quad(prev[k], cur[k], cur[(k + 1) % m], prev[(k + 1) % m])]
        prev = cur
    _raw_(np.concatenate(A), np.concatenate(B), I, mat, UV)
    if back is not None:
        half_ = lambda l: [i for i in range(len(l)) if i % 2 == 0 or i == len(l) - 1] if len(l) > 4 else list(range(len(l))); a, b = half_(us), half_(vs); _raw_((P0 - N * (deep - .001)).reshape(-1, 3), -N.reshape(-1, 3), [x for j, j2 in zip(b, b[1:]) for i, i2 in zip(a, a[1:]) for x in quad(idx(j, i), idx(j2, i), idx(j2, i2), idx(j, i2))], back)
    return f
def rolled(r, deep):
    """how an edge is rolled over: [(outwards, down, angle of its normal, joined to the one before)], in radii"""
    return [(0, 0, PI / 2, False), (0, deep / r, PI / 2, True)] if r <= .0016 else [(0, 1, PI / 2, True), (0, deep / r, PI / 2, True)] if r < .0055 else [(sin(PI / 4) - 1, 1 - cos(PI / 4), PI / 4, True), (0, 1, PI / 2, True), (0, deep / r, PI / 2, True)]
def skin(f, us, vs, out, mat): return sheet(f, us, vs, out, mat, hem=False)


def loaf(prof, W, put, m, mm=None, pleats=6, bolster=.0, rise=0., groove=.008, across=(), q0=.12, q1=.96, ends_=.30, start=0):
    """the stuffed cushion of the library, the same shape with a third of its corners: the channels are only drawn where they are, and along the section it has steps where it bends"""
    keep, _car.sheet = _car.sheet, lambda *a, **k: None
    try: f, qb = _loaf(prof, W, put, m, mm, pleats, bolster, rise, groove, across, q0, q1, ends_, start)
    finally: _car.sheet = keep
    mid = (sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)); c = v3(put(0, mid[1], mid[0])); out = lambda p: v3(p) - c; n = max(1, pleats); top = qb / n if pleats and n % 2 == 0 else 0; X = span(0, 1, 160); K = [X[i] for i in thin([f(top, v) for v in X], .0016, .11)]
    seams_ = [s_ + k for s_ in across for k in (-.019, -.0065, .0065, .019)]; vs = sorted({*[v for v in K if v in (0, 1) or min([abs(v - s_) for s_ in across] + [9]) > .030], *seams_}); a, b = max(0, q0 - .06), min(1, q1 + .04); face = sorted({a, b, *[v for v in vs if a + .012 < v < b - .012]}); qs = sorted({round(qb * (2 * (i + k) / n - 1), 4) for i in range(n) for k in ((0, .14, .5, .86, 1) if pleats else (0, .25, .5, .75, 1))}); few_ = qs[::4] if pleats else qs
    def part(q, v, mat_, under=None): skin(lambda s_, t: (lambda q_, w_: v3(f(q_, w_)) + (unit(v3(put(q_ * W / 2, mid[1], mid[0])) - f(q_, w_)) * .004 if under is not None and min(abs(w_ - under), abs(q_ - under)) < 1e-6 else 0))(lerp(q[0], q[-1], s_), lerp(v[0], v[-1], t)), [(x - q[0]) / (q[-1] - q[0]) for x in q], [(x - v[0]) / (v[-1] - v[0]) for x in v], out, mat_)
    part(qs, face, mm or m)
    if a > 0: part(few_, [v for v in vs if v < a - .008] + [a, a + .008], mm or m, a + .008)      # it goes on a little under the fine part
    if b < 1: part(few_, [b - .008, b] + [v for v in vs if v > b + .008], mm or m, b - .008)
    side = [qb, *[lerp(qb, 1, k) for k in ((.14, .42, .68, .87, .96) if bolster else (.4, .72, .92))], 1]; vs = sorted({*[v for v in K if min(abs(v - a), abs(v - b)) > .012 or v in (0, 1)], a, b})      # no seams across the bolsters
    lap = round(qb - .016, 4) if qb > .3 else qb
    for k in (1, -1): part(sorted({k * lap, *[k * q for q in side]}), vs, m, k * lap if lap < qb else None)      # with a strip under the face, or one could see in between the two
    if math.dist(prof[0], prof[-1]) > .004: a_, b_ = v3(f(0, 0)), v3(f(0, 1)); skin(lambda u, v: v3(f(2 * u - 1, 1)) * (1 - v) + v3(f(2 * u - 1, 0)) * v, [0, .03, .1, .5, .9, .97, 1], 1, out, m)
    f.__dict__['rows'] = vs; return f, qb
for _n in ('box', 'cyl', 'lathe', 'tube', 'rod', 'sweep', 'ball', 'ring', 'pad', 'sheet', 'skin', 'loaf'): setattr(_car, _n, globals()[_n])


def wiper_feet(s, n=2, col='#1c1d1f'):
    """rubber sockets on which the wipers of the library stand"""
    lo = edges(s, 'windscreen')[0]
    for i in range(n): a = v3(lo(lerp(-.45, .42, i / max(1, n - 1)) if n > 1 else 0)) + v3([0, .002, .045]); y = s.top(a[0], a[2]); lathe([(.026, -.010), (.026, -.004), (.021, .004), (.014, max(.008, a[1] - y - .004)), (.001, max(.009, a[1] - y))], (a[0], y, a[2]), M('rubber', col), seg=12); b = v3(lo(lerp(-.45, .42, i / max(1, n - 1)) if n > 1 else 0)); rod(a - v3([0, .012, 0]), b + v3([0, -.004, -.012]), .010, M('rubber', col), 6)


class Place:
    """a flat spot to put things on: base, and the axes a (left), b (up along it), o (out of it, towards the eyes). deg: how far it leans back"""
    def __init__(k, base, deg=0., yaw=0.): t = math.radians(deg); k.p, k.deg, k.yaw = v3(base), deg, yaw; k.A = v3([1, 0, 0]); k.B = v3([0, cos(t), sin(t)]); k.O = v3([0, sin(t), -cos(t)])
    def __call__(k, a=0., b=0., o=0.): return k.p + k.A * a + k.B * b + k.O * o
    def box(k, size, a, b, o, mat, r=.002, lean=0., roll=0., seg=1): return box(size, k(a, b, o), mat, (k.deg + lean, 0, roll), r=r, seg=seg)
    def lathe(k, pts, a, b, o, mat, seg=16, smooth_=45): return lathe(pts, k(a, b, o), mat, rot=(k.deg - 90, 0, 0), seg=seg, smooth_=smooth_)
    def frame(k, w, h, r, sec, mat, a=0., b=0., o=0., n=3): return sweep([k(a + x, b + y, o) for x, y in round_rect(w, h, r, n)], sec, mat, out=k.O, closed=True, sharp=50)
    def face(k, w, h, a, b, o, mat): return skin(lambda u, v: k(a + (u - .5) * w, b + (v - .5) * h, o), 1, 1, k.O, mat)
    def disc(k, r, a, b, o, mat, seg=20): return skin(lambda u, v: k(a + r * v * cos(u * TAU), b + r * v * sin(u * TAU), o), seg, [.01, 1], k.O, mat)
BEAD = lambda w, h: [(-.002, -w), (h * .7, -w), (h, -w * .4), (h, w * .4), (h * .7, w), (-.002, w)]


class Dash:
    """a dashboard of one's own. rows: its section [(behind the foot of the windscreen, above yd), ...] from there to the knees; bands: [(first row, last row, stuff, how much finer)]; front: the first row of the upright part.
    radio: (x, y) of the hole. more(x, i): how far the place x of row i stands out towards the people; xs: x where that begins and ends"""
    def __init__(k, s, rows, bands, front, radio, yd=None, bow=.022, more=None, xs=(), bezel=None, lean=.0):
        c = s.c; k.s = s; k.yd = yd = s.belt if yd is None else yd; zc = s.zc; k.H = H0 = min(s.up(zc, s.belt), s.up(zc, yd + .02)) - .038 - lean; P = [(zc - a, yd + b) for a, b in rows]; n = len(P) - 1; x0, a, b, W, (Y0, Z0, st, ct) = cluster(c); k.x0, k.a, k.P, k.front = x0, a, P, front; more = more or (lambda x, i: 0)
        def hollow(p): x, y, z = p; d = (y - Y0) * st - (z - Z0) * ct + .016; e = 1 - smooth(a + .010, a + .050, abs(x - x0)); l = smooth(Y0 - (b + .075) * ct - .05, Y0 - (b + .02) * ct, y); return (x, y - st * max(0, d) * e * l, z + ct * max(0, d) * e * l)
        ix = range(n + 1); py, pz = [p[1] for p in P], [p[0] for p in P]; bg = s.k.get('bowG', .09)
        def f(q, t):
            y, z = float(np.interp(t, ix, py)), float(np.interp(t, ix, pz)) - bow * (1 - q * q) * smooth(1, front, t) - more(q * H0, t)
            if t < 1: z1 = zc + bg * (1 - q * q) - .014; e = 1 - t; z = lerp(z, z1, e); y = lerp(y, s.top(q * H0, z1) + .006, e)      # it reaches the foot of the glass, over the sheet metal
            if z > zc - .110: y = max(y, lerp(y, s.top(q * H0, min(z, zc + .12)) + .012, smooth(zc - .110, zc - .060, z)))
            return hollow((q * H0, y, z))
        k.f = f
        Q = sorted({-1, -.985, *span(-.93, .93, 10), .985, 1, *[clamp(q, -1, 1) for q in [(x0 + e * (a + o)) / H0 for e in (1, -1) for o in (0, .012, .030, .050)] + [x / H0 for x in xs]]}); k.Q = Q = [q for i, q in enumerate(Q) if i == 0 or q - Q[i - 1] > .002]
        rx, ry = radio
        for i0, i1, m, fine in bands:
            vs = span(0, 1, (i1 - i0) * fine); us = [(1 - q) / 2 for q in reversed(Q)]; hole = None
            if i0 <= k.t(ry) <= i1: hole = ((1 - (rx + .0985) / H0) / 2, (1 - (rx - .0985) / H0) / 2, (k.t(ry + .0345) - i0) / (i1 - i0), (k.t(ry - .0345) - i0) / (i1 - i0)); keep = lambda l, a, b, e: sorted({*[q for q in l if abs(q - a) > e and abs(q - b) > e or q in (0, 1)], a, b}); us, vs = keep(us, *hole[:2], .006), keep(vs, *hole[2:], .02)
            sheet(lambda u, v, i0=i0, i1=i1: f(1 - 2 * u, lerp(i0, i1, v)), us, vs, (0, .5, -.6), m, r=.003, deep=.012, hole=hole)
        radio_slot(rx, ry, min(k.on(rx + p * .1, ry + q * .036)[2] for p in (-1, 0, 1) for q in (-1, 0, 1)) - .001, bezel=bezel or M('plastic', DARK))
    def t(k, y): n = len(k.P); ys_ = [p[1] for p in k.P[k.front:]]; return k.front + float(np.interp(-y, [-q for q in ys_], range(len(ys_))))
    def on(k, x, y, o=0.): p = v3(k.f(x / k.H, k.t(y))); return v3([x, y, p[2] - o])
    def at(k, x, y, o=0.): a, b = k.on(x, y + .012), k.on(x, y - .012); return Place(k.on(x, y, o), math.degrees(math.atan2(a[2] - b[2], .024)))
    def line(k, y, o, sec, mat, x0=None, x1=None, n=16): x0, x1 = (-k.H * .985 if x0 is None else x0), (k.H * .985 if x1 is None else x1); sweep([k.on(x, y, o) for x in span(x0, x1, n)], sec, mat, out=(0, .1, -1))
    def ridge(k, t, up, sec, mat, x0=None, x1=None, n=20): x0, x1 = (-k.H * .98 if x0 is None else x0), (k.H * .98 if x1 is None else x1); sweep([v3(k.f(x / k.H, t)) + v3([0, up, 0]) for x in span(x0, x1, n)], sec, mat, out=(0, 1, -.2))       # along a place t of the section



def planked(s, za, zb, y0, y1, wood, frame, gap=.040, bar_=.034, o=.0035, thick=.011, posts=()):
    """a side in wood: a field of veneer in a frame of sticks, cut out round the wheel arches. za, zb: from, to; posts: z of upright sticks in the field"""
    A = [(a[0], a[1], a[2] + gap) for a in s.arches]; arc = lambda a, y: math.sqrt(max(0, a[2] ** 2 - (y - a[1]) ** 2)) if abs(y - a[1]) < a[2] else -9; zm = (za + zb) / 2
    lo = lambda y: max([za] + [a[0] + arc(a, y) for a in A if a[0] < zm]); hi = lambda y: min([zb] + [a[0] - arc(a, y) for a in A if a[0] > zm]); X = lambda z, y, e: s.hw(z, y) + e
    n = 9; sheet(lambda u, v: (lambda y: (lambda z: [X(z, y, o), y, z])(lerp(lo(y), hi(y), u)))(lerp(y0, y1, v)), 7, n, (1, 0, 0), wood, r=.001, deep=.004); b = bar_ / 2; sec = lambda t: [(-.004, -b), (t - .003, -b), (t, -b + .004), (t, b - .004), (t - .003, b), (-.004, b)]
    for y in (y0 + b * .4, y1 - b * .4): sweep([(X(z, y, o), y, z) for z in span(lo(y) - b * .3, hi(y) + b * .3, 7)], sec(thick), frame, out=(1, 0, 0), sharp=50)
    for f, e in ((lo, 1), (hi, -1)): sweep([(X(f(y) + e * b * .8, y, o), y, f(y) + e * b * .8) for y in span(y0 + b * .8, y1 - b * .8, 8)], [(max(p[0], -.0025), p[1]) for p in sec(thick - .0018)], frame, out=(1, 0, 0), sharp=50)
    for z in posts: sweep([(X(z, y, o), y, z) for y in span(y0 + b, y1 - b, 4)], [(max(p[0], -.0025), p[1]) for p in sec(thick - .0018)], frame, out=(1, 0, 0), sharp=50)
    for y in (y0 + b * .4, y1 - b * .4): [cyl(.0065, .004, (X(z, y, o + thick), y, z), M('metal', STEEL), 'x', seg=7) for z in (lo(y) + b * .8, hi(y) - b * .8, *posts)]



def band(s, za, zb, y0, y1, mat, gap=.018, o=.0032, step=.14):
    """a flat strip on the side between two heights, cut out round the wheel arches"""
    A = [(a[0], a[1], a[2] + gap) for a in s.arches]; arc = lambda a, y: math.sqrt(max(0, a[2] ** 2 - (y - a[1]) ** 2)) if abs(y - a[1]) < a[2] else -9; zm = (za + zb) / 2
    lo = lambda y: max([za] + [a[0] + arc(a, y) for a in A if a[0] < zm]); hi = lambda y: min([zb] + [a[0] - arc(a, y) for a in A if a[0] > zm]); sheet(lambda u, v: (lambda y: (lambda z: [s.hw(z, y) + o, y, z])(lerp(lo(y), hi(y), u)))(lerp(y0, y1, v)), max(2, round((zb - za) / step)), max(2, round((y1 - y0) / .035)), (1, 0, 0), mat, r=.0015, deep=.004)


def stitches(P, mat, l=.013, gap=.030, r=.0012):
    """a sewn seam: short threads along a line"""
    P = [v3(p) for p in P]; L = [0.]; [L.append(L[-1] + float(np.linalg.norm(b - a))) for a, b in zip(P, P[1:])]; at_ = lambda d: v3([float(np.interp(d, L, [p[i] for p in P])) for i in range(3)]); d = gap / 2; V, fs = [], []
    while d + l < L[-1]:
        a, b = at_(d), at_(d + l); t = unit(b - a); u = unit(np.cross(t, v3([.3, .9, .2]))); w = np.cross(t, u); i = len(V); V += [a, (a + b) / 2 + u * r, (a + b) / 2 - u * r * .5 + w * r, (a + b) / 2 - u * r * .5 - w * r, b]; fs += [(i, i + 1, i + 2), (i, i + 2, i + 3), (i, i + 3, i + 1), (i + 4, i + 2, i + 1), (i + 4, i + 3, i + 2), (i + 4, i + 1, i + 3)]; d += gap
    if fs: mesh(V, fs, mat, 80)


def vent(p, w=.105, h=.052, n=4, frame=None, slat='#4a4743', knob='#8d877c'):
    """an opening for air: a frame, a dark box, slats that lean, a little wheel to turn them"""
    p.frame(w, h, .008, BEAD(.0045, .005), frame or M('plastic', DARK)); p.face(w - .004, h - .004, 0, 0, .0024, M('matte', '#070707')); [p.box((w - .012, .0022, .012), 0, (i - (n - 1) / 2) * (h - .010) / n, .004, M('plastic', slat), r=0, lean=24) for i in range(n)]; p.box((.010, .012, .012), 0, 0, .009, M('plastic', knob), r=.002)
def vent_round(p, r=.036, frame=None, n=5, slat='#4a4743'):
    """an air nozzle one can turn: ring, ball, slats"""
    p.lathe([(r * 1.14, 0), (r * 1.16, .006), (r * 1.04, .011), (r * .92, .007), (r * .90, -.001)], 0, 0, 0, frame or M('plastic', DARK), 22, 50); p.disc(r * .94, 0, 0, .0026, M('matte', '#070707'), 18); [p.box((2 * math.sqrt((r * .88) ** 2 - q * q), .0022, .010), 0, q, .005, M('plastic', slat), r=0, lean=20) for q in [(i - (n - 1) / 2) * r * 1.6 / n for i in range(n)]]; p.lathe([(.001, .014), (r * .20, .013), (r * .24, .006)], 0, 0, 0, frame or M('plastic', DARK), 10)
def toggle(p, up=True, guard=None, lamp=None):
    """a switch of a machine: nut, lever with a ball end; guard: colour of the flap that keeps one from touching it"""
    p.lathe([(.0095, 0), (.0095, .003), (.006, .0045), (.006, .007)], 0, 0, 0, M('metal', STEEL), 8); e = 1 if up else -1; rod(p(0, 0, .005), p(0, e * .009, .021), .0026, M('metal', '#d6d1c2'), 7); ball(.0038, p(0, e * .0098, .022), M('metal', '#d6d1c2'), seg=7)
    if guard:
        for k in (1, -1): p.box((.002, .034, .020), k * .011, .004, .010, guard, r=.0008)
        p.box((.024, .026, .002), 0, .014, .0205, guard, r=.0008, lean=-8)
    if lamp: p.lathe([(.001, .006), (.004, .005), (.0055, .001), (.0065, 0)], 0, -.024, 0, M('plastic', lamp), 9)
def pull(p, r=.011, col='#e2d6b8', ring_=True, ink=None):
    """a knob to pull"""
    p.lathe([(.001, .022), (r * .8, .021), (r, .015), (r * .92, .007), (r * .5, .004), (r * .5, 0)], 0, 0, 0, M('plastic', col), 14)
    if ring_: p.lathe([(r * 1.4, 0), (r * 1.3, .003), (r * .6, .003)], 0, 0, 0, M('metal', CHROME), 14)
    if ink: p.disc(r * .5, 0, 0, .0224, M('matte', ink), 10)
def rocker_(p, w=.020, h=.032, col='#26282a', mark='#d8d0b8', on_=False):
    """a flat switch that tips"""
    p.box((w + .007, h + .007, .005), 0, 0, .001, M('plastic', '#141516'), r=.002); p.box((w, h, .012), 0, 0, .0045, M('plastic', col), r=.0025, lean=9 if on_ else -9); p.box((w * .5, .0025, .001), 0, h * .26, .0118 + (.002 if on_ else -.0005), M('matte', mark), r=0, lean=9 if on_ else -9)
def gauge(p, r=.036, face='#17191a', ink='#e4ddc8', rim=None, hand='#ff7a3a', n=12, turn_=130, second=None, seg=22):
    """a small round instrument that no longer works: rim, face, strokes, one or two hands"""
    p.lathe([(r * 1.10, 0), (r * 1.12, .008), (r * 1.02, .012), (r * .93, .009), (r * .91, .003)], 0, 0, 0, rim or M('metal', CHROME), seg, 50); p.disc(r * .95, 0, 0, .0035, M('plastic', face), seg)
    for i in range(n): a = i * TAU / n; p.box((.0018 if i % 3 else .003, r * .16, .0008), r * .78 * sin(a), r * .78 * cos(a), .0042, M('matte', ink), r=0, roll=math.degrees(-a))
    for g_, l, w in ((turn_, .60, .0022), *(((second, .44, .0034),) if second is not None else ())): a = math.radians(g_); p.box((w, r * l, .0008), r * l * .40 * sin(a), r * l * .40 * cos(a), .0052, M('matte', hand if second is None else ink), r=0, roll=-g_)
    p.lathe([(.001, .008), (r * .08, .007), (r * .09, .004)], 0, 0, 0, M('metal', STEEL), 8)
def glovebox(k, x, y, w, h, mat, lock=True, r=.012, proud=.004, handle=None):
    """the lid of a glove box: dark seam, lid, a lock"""
    P = [k.on(x + a, y + b, .0004) for a, b in round_rect(w, h, r, 3)]; sweep(P, round_rect(.004, .0045, .001, 1), M('matte', '#0d0b0a'), out=(0, 0, -1), closed=True); sheet(lambda u, v: k.on(x + (.5 - u) * (w - .010), y + (v - .5) * (h - .010), proud), 6, 3, (0, 0, -1), mat, r=.003, deep=.007)
    if lock: p = k.at(x, y + h * .24, proud); p.lathe([(.001, .010), (.009, .009), (.012, .004), (.013, -.001)], 0, 0, 0, handle or M('metal', CHROME), 14); p.box((.0025, .009, .002), 0, 0, .0103, M('matte', '#141210'), r=0)



def binnacle(s, col=None, chrome=False, lip=.034, kind='plastic', e=None, seam=None):
    """the hood round the dials, like the one of the library: grows out of the dashboard, its upper edge keeps the sun off. seam: colour of a sewn line along it"""
    x0, a, b, W, _ = cluster(s.c); m = M(kind, col or s.dashTop); e = e or (5. if s.c['dash'].get('style') == 'slab' else 3.2); a += .008; b += .008; rows = [(.002, -.010, 0), (.018, -.008, .8), (.028, -.003, 1), (.029, .004, 1), (.022, .011, 1), (.0, .014, .6), (-.05, .017, 0), (-.13, .012, 0)]
    def ring_(u, k, o_=0): t = u * TAU; c_, s_ = cos(t), sin(t); z, o, up = rows[k]; o += o_; q = (abs(c_) ** e + abs(s_) ** e) ** (-1 / e); return W(c_ * q * (a + o), -.012 + s_ * q * (b + o), z + lip * up * smooth(-.35, .75, s_))
    def f(u, v): i = min(int(v * 7 + 1e-6), 6); t = v * 7 - i; p, q = v3(ring_(u, i)), v3(ring_(u, i + 1)); return p + (q - p) * t
    mid = v3(W(0, -.012, 0)); us = [i / 36 for i in range(37)]; sheet(f, us, [2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1], lambda p: v3(p) - mid, m, hem=False); sheet(f, us, [0, 1 / 7, 2 / 7], lambda p: mid - v3(p), M('plastic', shade(col or s.dashTop, .62)), hem=False)
    if chrome: tube([v3(ring_(u, 3)) for u in us[:-1]], .0035, M('chrome', '#dcd9cf'), seg=5, res=1, closed=True)
    if seam: stitches([v3(ring_(u, 5, .0012)) for u in span(.03, .47, 16)], M('plastic', seam))



def arch(s, a, deep=None, lip=0, mat=None, lining='#3a332d'):
    """the wheel house, closed all the way down to the sill before and behind the wheel (the one of the library ends at the axle, and one looks past the wheel into the body)"""
    deep = deep or deep_(s, a); az, ay, r = a; xi = s.c['track'] / 2 - deep; base = max(.02, s.clear + .02); e = math.asin(clamp((base - ay) / r, -.96, 0)); T = lambda u: lerp(e, PI - e, u); P = lambda u, o: (ay + sin(T(u)) * (r + o), az + cos(T(u)) * (r + o)); X = lambda y, z: s.hw(z, max(y, s.sill)) - .010; L_, B_ = M('matte', lining), M('matte', PRIMER)
    skin(lambda u, v: (lambda y, z: [lerp(xi, X(y, z), v), y, z])(*P(u, .003)), 20, 2, lambda p: (0, ay - p[1], az - p[2]), L_); skin(lambda u, v: (lambda y, z: [lerp(xi, X(y, z) - .004, v), y, z])(*P(u, .008)), 16, 1, lambda p: (0, p[1] - ay, p[2] - az), B_)
    for d, m in ((1, L_), (-1, B_)): skin(lambda u, v, d=d: (lambda y, z: [xi + .003 * d, lerp(base, y, v), z])(*P(u, .003)), 20, 1, (d, 0, 0), m)


def fillerboss(s, rim=None, wide=.100, k=1.):
    """the skin swells up round the filler cap of the game, so that the cap lies in a recess with a rim. Only on the side where the cap is"""
    f = s.c['fillers']['fuel']; n = unit(v3(f['n'])); c = v3(f['at']) + n * f.get('out', 0); h = 0
    while c[0] - n[0] * h > s.hw(c[2], c[1] - n[1] * h) and h < .12: h += .001
    top = h + .012; T = lambda pts, m, sg: _lathe(pts, c - n * h, m, rot=(0, 0, -90 + math.degrees(math.atan2(n[1], n[0]))), seg=sg, smooth_=60); T([(wide * 1.20, -.030), (wide * 1.08, -.004), (wide * .90, top * .42), (wide * .76, top * .84), (wide * .66, top), (wide * .60, top - .001)], PAINT(), 30); T([(wide * .67, top - .002), (wide * .655, top + .004), (wide * .60, top + .005), (wide * .565, top + .001), (wide * .55, top - .010)], rim or M('chrome', '#dedbd2'), 28); T([(wide * .56, top - .004), (wide * .53, top - .026), (.001, top - .028)], M('matte', '#141312'), 20)


def gutter(s, mat, k=1., pillar=True):
    """a rolled gutter along the edge of the roof, with a drip lip (for `with half():`)"""
    sec = [(-.010, -.011), (.006, -.013), (.015, -.010), (.0195, -.003), (.019, .004), (.0145, .008), (.010, .006), (.0085, .001), (.004, -.001), (-.010, .003)]; P = [(s.roof(1, b)[0] + .002, s.yg - .002, s.roof(1, b)[2]) for b in span(0, 1, 12)]; sweep(P, [(a * k, b * k) for a, b in sec], mat, sharp=60)


def shut(s, z, y0=None, y1=None, w=.030, deep=.041):
    """black behind the gap between two doors: it reads as a deep line (for `with half():`)"""
    y0 = max(s.sill, s.under(z)) + .004 if y0 is None else y0; y1 = s.ft(z) - .040 if y1 is None else y1; sweep([(s.hw(z, y) - deep, y, z) for y in span(y0, y1, 7)], [(-.004, -w / 2), (.002, -w / 2), (.002, w / 2), (-.004, w / 2)], M('matte', '#0b0b0b'), sharp=30)


def bead(f, loop, out, mat=None, o=.0102, k=1.):
    """a bright line in the rubber round a pane"""
    sweep([v3(f(*p)) + unit(v3(out)) * o for p in loop], [(-.0025 * k, -.0045 * k), (.0015 * k, -.0040 * k), (.0030 * k, 0), (.0015 * k, .0040 * k), (-.0025 * k, .0045 * k)], mat or M('chrome', '#dedbd2'), out=out, closed=True, sharp=70)


def flank(s, name, z0, z1, back=PRIMER, deep=.02, top=True, rows=None, step=.13, low=None, shoulder=(.17, .40, .68, 1)):
    """the side between two z lines like the one of the library, but its rows run level: a fold stays straight above the wheel arch"""
    zs = [z0]; [zs.append(z) for z in s.cols(z0, z1, step)[1:-1] if z - zs[-1] > .024 or z in getattr(s, 'folds', ())]; zs.append(z1); us = [(z1 - z) / (z1 - z0) for z in reversed(zs)]; ym = min(s.ys(z) for z in zs); L = sorted({s.sill, *(rows or getattr(s, 'rows', (.34, .46, .60, .72))), *[(sw[0](0) if callable(sw[0]) else sw[0]) + d * sw[2] for sw in s.swage for d in (-1, -.5, -.1, .12, .35)]}); Y = [L[0]]
    for y in L[1:]:
        if y - Y[-1] > .009 and s.sill < y < ym - .012: Y.append(y)
    Y.append(ym); n = len(Y) - 1; T = .8 if top else 1.; vs = [T * i / n for i in range(n + 1)] + ([T + (1 - T) * a for a in shoulder] if top else [])
    def f(u, v):
        z = lerp(z1, z0, u); yt = s.ys(z)
        if v > T: x, y = s.edge(z, (v - T) / (1 - T)); return [x, y, z]
        t = v / T * n; i = min(n - 1, int(t)); y = lerp(Y[i], yt if i == n - 1 else Y[i + 1], t - i); y = max(y, min(s.under(z, low), yt - .02) + .022 * v); return [s.hw(z, y), y, z]
    sheet(f, us, vs, lambda p: (.9, .45, 0), M('paint', _car._mud(s), name), deep=deep)
    if back:                                                             # its inner side, seen by few: coarser
        lo = lambda z: min(s.under(z, low), s.ys(z) - .02); skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) - deep - .004, y, z])(lerp(lo(z), s.ys(z) - .034, v)))(lerp(z1 - .004, z0 + .004, u)), [(z1 - z) / (z1 - z0) for z in reversed(zs)][::2] + [1] * (len(zs) % 2 == 0), 3, (-1, 0, 0), M('matte', back))
        if top: skin(lambda u, v: (lambda z: (lambda p: [p[0] - .010, p[1] - deep - .002, z])(s.edge(z, v)))(lerp(z1 - .004, z0 + .004, u)), 6, 3, (0, -1, 0), M('matte', back))
bolt = lambda p, mat, rad=.008, axis='y': cyl(rad, rad * 1.1, p, mat, axis, seg=6, r=0)


def pillar_trim(s, col, w=.052, d=.070, kind='plastic'):
    """a cover over the inner side of the posts of the windscreen"""
    sweep([(s.up(s.zA(y), max(y, s.belt)) - w * .42 - .014, y, s.zA(y) - d * .42 - .013) for y in span(s.ft(s.zc) + .01, s.yg + .015, 5)], round_rect(w, d - .004, .012, 2), M(kind, col))


class Leaf:
    """a door without its lining: sheet, frame, hinges, lock, rubbers. low(z): the lower edge of the lining, inn(z, y, o): a place on it, o from the skin. The window and its winder (at zw, yw) come from the game"""
    def __init__(k, s, slot, frame=None, step=.16, w=.026, capping=None, hinges=True, glass=None):
        d = next(q for q in s.doors[slot[-1]] if q['slot'] == slot); k.s, k.d, k.slot = s, d, slot; z0, z1 = k.z0, k.z1 = d['z0'] + .0062, d['z1'] - .0062; y1 = d['top'] - .012; k.hy = s.belt - .15; k.zw, k.yw = lerp(d['z0'] + .006, d['z1'] - .006, .66), s.belt - .16; k.zm, k.ln = (z0 + z1) / 2, z1 - z0; zF = lambda y: min(z1 - .010, s.zA(y) - .078); zE = lambda y: max(z0 + .010, s.zR(y) + .08); FR = frame or PAINT(name='frame'); STL = M('metal', STEEL)
        with at(slot):
            flank(s, slot, z0, z1, back=None, deep=.034, step=step)
            for y in (s.sill + .13, s.belt - .13):
                y = max(y, s.under(z1) + .06); x = s.hw(z1, y); box((.032, .066, .036), (x - .040, y, z1 - .012), M('part', '#5c5148'), r=.004); cyl(.008, .080, (x - .036, y, z1 + .006), STL, seg=8); [bolt((x - .061, y + e, z1 - .016), STL, .006, 'x') for e in (-.018, .018)]
            box((.024, .070, .014), (s.hw(z0, k.hy) - .040, k.hy + .02, z0 + .003), STL, r=.003); tube([(s.hw(z0, k.hy) - .050, k.hy + .040, z0 - .002), (s.hw(z0, k.hy) - .050, k.hy + .040, z0 - .014), (s.hw(z0, k.hy) - .050, k.hy + .005, z0 - .014), (s.hw(z0, k.hy) - .050, k.hy + .005, z0 - .002)], .0035, STL, seg=6, res=1, smooth_=False)
            X = lambda z, y: s.up(z, y) - .014; yb = lambda z: s.ft(z) - .025; za, ze = zF(y1), zE(y1); pts = [(X(zF(y), y), y, zF(y)) for y in span(yb(z1), y1 - .035, 4)] + [(X(za - .012, y1 - .010), y1 - .010, za - .012), (X(za - .045, y1), y1, za - .045), (X((za + ze) / 2, y1 + .003), y1 + .003, (za + ze) / 2), (X(ze + .045, y1), y1, ze + .045), (X(ze + .012, y1 - .010), y1 - .010, ze + .012)] + [(X(zE(y), y), y, zE(y)) for y in span(y1 - .035, yb(z0), 4)]
            sweep(pts, round_rect(w, .034, .009, 1), FR, sharp=60); P_ = [v3(p) for p in pts]; n_ = len(P_); IN = [unit(np.cross(v3([1, 0, 0]), unit(P_[min(i + 1, n_ - 1)] - P_[max(i - 1, 0)]))) for i in range(n_)]; P_ = [v3([p[0], max(p[1], s.ft(p[2]) + .012), p[2]]) for p in P_]; IN = [q * (1 if q.dot(v3([0, (s.belt + y1) / 2, (za + ze) / 2]) - p) > 0 else -1) for p, q in zip(P_, IN)]; sweep([p + q * .0195 for p, q in zip(P_, IN)], round_rect(.013, .011, .003, 1), M('rubber', RUBBER)); k.pts = pts; k.zF, k.zE, k.y1 = zF, zE, y1
            zs = span(z0 + .004, z1 - .004, 5); CP = capping or M('plastic', '#2a2b2c')                       # the capping under the window: two halves with the slot for the glass between them
            sweep([(s.hw(z, s.belt) - .0685, s.belt - .036, z) for z in zs], [(-.015, .010), (-.012, .015), (.010, .015), (.013, .012), (.013, -.020), (-.015, -.020)], CP, sharp=50); sweep([(s.hw(z, s.belt) - .0525, s.ft(z) - .012, z) for z in zs], round_rect(.006, .016, .002, 1), M('rubber', '#141312')); sweep([(s.hw(z, s.belt) - .0325, s.ft(z) + .004, z) for z in zs], round_rect(.007, .012, .003, 1), M('rubber', RUBBER))
    def inn(k, z, y, o=.062): s = k.s; m, s.more = s.more, k.calm if hasattr(k, 'calm') else s.more; w = s.hw(z, y); s.more = m; return w - o - .010 * smooth(s.belt - .02, s.sill + .1, y)
    def low(k, z): s = k.s; return max(s.sill, s.under(z) + .012) + .014
    def board(k, mat, o=.056, top=None):
        """the lining as a whole, down to the wheel arch"""
        s, z0, z1 = k.s, k.z0, k.z1; top = s.belt - .050 if top is None else top; sheet(lambda u, v: (lambda z: (lambda y: [k.inn(z, y, o), y, lerp(z, k.zm, .018)])(lerp(k.low(z), top, v)))(lerp(z0, z1, u)), [(z - z0) / (z1 - z0) for z in s.cols(z0, z1, .22)], [0, .2, .4, .6, .8, 1], (-1, 0, 0), mat, r=.005, deep=.016)
    def pad(k, za, zb, ya, yb, mat, o=.0575, puff=.010, nu=None, nv=None, wave=None, r=.003, edge=.05):
        """something stuffed on it. wave(u, v): what it swells more. ya: a height or f(z)"""
        Y = lambda z, v: lerp(ya(z) if callable(ya) else ya, yb(z) if callable(yb) else yb, v); us, vs = nu or [0, .025, .06, .5, .94, .975, 1], nv or [0, .08, .2, .8, .92, 1]; g_ = lambda a: smooth(0, edge, a) * smooth(1, 1 - edge, a); w = wave or (lambda u, v: 0)
        sheet(lambda u, v: (lambda z: (lambda y: [k.inn(z, y, o + puff * g_(u) * g_(v) + w(u, v)), y, z])(Y(z, v)))(lerp(za, zb, u)), us, vs, (-1, 0, 0), mat, r=r, deep=.007)
    def rail(k, y, sec, mat, za=None, zb=None, o=.060, n=5): za, zb = k.z0 + .008 if za is None else za, k.z1 - .008 if zb is None else zb; sweep([(k.inn(z, y, o), y, z) for z in span(za, zb, n)], sec, mat, out=(-1, 0, 0))
    def arm(k, mat, za, zb, y, deep=.060, h=.052, o=.060, core=None):
        """an armrest: thick in front, thin behind, with a hollow under it for the fingers"""
        f = lambda t: (1 - abs(2 * t - 1) ** 5) ** .4; S = [(0, .5), (.55, .5), (.86, .40), (1, .15), (.98, -.12), (.80, -.34), (.52, -.42), (.40, -.30), (.16, -.38), (0, -.5)]; n = len(S) - 1
        def g_(u, v): t = v * n; i = min(n - 1, int(t)); d, q = lerp(S[i][0], S[i + 1][0], t - i), lerp(S[i][1], S[i + 1][1], t - i); z = lerp(za, zb, u); return [k.inn(z, y, o) - deep * d * f(u), y + h * q * lerp(.80, 1.1, u) * (.35 + .65 * f(u)), z]
        sheet(g_, [0, .02, .07, .2, .5, .8, .93, .98, 1], [i / n for i in range(n + 1)], (-1, 0, 0), mat, hem=False)
    def rose(k, mat=None):
        """the plate behind the winder"""
        cyl(.024, .006, (k.inn(k.zw, k.yw, .064), k.yw, k.zw), mat or M('plastic', '#1a1a1b'), 'x', seg=16)
    def speaker(k, z, y, r=.062, col='#1b1c1d', rim=None, o=.060):
        T = lambda a: k.inn(z, y, o); x = T(0) + .001; lathe([(r * 1.08, 0), (r * 1.08, .007), (r, .010), *[(r * q, .0080 if i % 2 else .0040) for i, q in enumerate((.90, .74, .58, .42, .26))], (.001, .008)], (x, y, z), M('plastic', col), rot=(0, 0, 90), seg=20, smooth_=30)
        if rim: ring(r * 1.05, .003, (x - .009, y, z), rim, 'x', seg=24, n=5)
        [bolt((x - .009, y + r * .98 * sin(a), z + r * .98 * cos(a)), M('metal', STEEL), .004, 'x') for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4)]
    def lever(k, z, y, mat=None, cup=None, o=.062):
        """the handle inside, in a dished plate"""
        m = mat or M('metal', CHROME); x = k.inn(z, y, o); w, h = .135, .044; sheet(lambda u, v: [x - .004 + .010 * max(0, sin(u * PI) * sin(v * PI)) ** .7, y + (v - .5) * h, z + (u - .5) * w], 6, 4, (-1, 0, 0), cup or M('plastic', '#141415'), r=.003, deep=.005); tube([(x - .001, y, z - .045), (x - .010, y, z - .040), (x - .013, y, z), (x - .013, y - .002, z + .040)], .0055, m, seg=7, res=2); ball(.0065, (x - .013, y - .002, z + .042), m, seg=7)


def flap_handle(s, z, y, col='#191a1c', flap=None, lock=True):
    """a handle of about 1980: a cup sunk in the skin, a flap in it, the lock beside it"""
    x = lambda q, e: s.hw(q, e); P = lambda u, v, o: (lambda q, e: [x(q, e) + o, e, q])(lerp(z - .075, z + .075, u), lerp(y - .024, y + .024, v)); sheet(lambda u, v: P(u, v, .0058 - .014 * max(0, sin(u * PI) * sin(v * PI)) ** .6), 8, 5, (1, 0, 0), M('plastic', col), r=.003, deep=.006); sheet(lambda u, v: P(lerp(.05, .74, u), lerp(.42, .96, v), .0095 + .003 * sin(v * PI)), 3, 3, (1, 0, 0), flap or M('plastic', '#2b2d2f'), r=.003, deep=.007)
    if lock: lathe([(.001, .007), (.0085, .006), (.0105, .002), (.0105, -.004)], P(.87, .5, .002), M('metal', STEEL), 'x', seg=12, rot=(0, 0, -90)); box((.002, .008, .002), P(.87, .5, .0095), M('matte', '#141210'), r=0)
def bow_handle(s, z, y, mat=None, l=.17, press=True):
    """a bright bow on two rosettes with a push button and a lock"""
    m = mat or M('metal', CHROME); x = lambda q: s.hw(q, y); e = l / 2
    for k in (1, -1): lathe([(.001, .009), (.013, .008), (.019, .003), (.020, -.004)], (x(z + k * e), y, z + k * e), m, rot=(0, 0, -90), seg=14)
    tube([(x(z - e) + .002, y, z - e), (x(z) + .026, y + .001, z - e * .86), (x(z) + .036, y + .002, z - e * .3), (x(z) + .036, y + .002, z + e * .3), (x(z) + .026, y + .001, z + e * .86), (x(z + e) + .002, y, z + e)], .0085, m, seg=8, res=3, radii=[1, 1, 1.2, 1.2, 1, 1]); sheet(lambda u, v: (lambda q, h: [s.hw(q, h) + .0052 - .0030 * max(0, sin(u * PI) * sin(v * PI)), h, q])(z + (u - .5) * l * .80, y + (v - .5) * .040), 5, 3, (1, 0, 0), m, r=.002, deep=.004)
    if press: lathe([(.001, .020), (.008, .019), (.0095, .012), (.0095, 0)], (x(z + e), y, z + e), m, rot=(0, 0, -90), seg=12); lathe([(.001, .006), (.009, .005), (.012, 0)], (s.hw(z + e, y - .034), y - .034, z + e), m, rot=(0, 0, -90), seg=12)


class Chair:
    """a seat of one's own, in the box of the car's seats. on1(x, up, forward): from the middle of the cushion, on2: from the middle of the back, which leans by `lean`"""
    def __init__(k, s, lean=11, by=.26, rest=.68, w=None, slot='seatL', thin=.0):
        S0 = s.S[slot]; W, h, d = S0['size']; k.w = w or W - .02; k.h, k.d = h, d; x0, y0, z0 = k.at = S0['at']; k.B = y0 - h / 2; k.by = h * by; R = k.R = h * rest / 2; t = math.radians(lean); bz = -d / 2 + .09 + sin(t) * 2 * R; k.D = d - .09; k.foot = max(k.B, s.floor + .010); c0 = (x0, k.B + k.by, z0 + .045); ct = (x0, k.B + k.by + .055 + R * cos(t), z0 + bz - R * sin(t)); k.lean = lean
        def rot(p, a_, g_): a = math.radians(g_); return v3([a_[0] + p[0], a_[1] + p[1] * cos(a) - p[2] * sin(a), a_[2] + p[1] * sin(a) + p[2] * cos(a)])
        k.on1 = lambda x, y, z: rot((x, y, z), c0, -4); k.on2 = lambda x, y, z: rot((x, y, z), ct, -lean); k.fw = unit(k.on2(0, 0, 1) - k.on2(0, 0, 0)); k.up = unit(k.on1(0, 1, 0) - k.on1(0, 0, 0)); k.slot = slot
    def cushion(k, V, V2, taper=None, w=None, thick=1., **o):
        """taper(d): width at the place d, -1 behind .. 1 in front"""
        D, T = k.D, taper or (lambda d: 1); P = [(-D / 2 + .01, -.070), (-D / 2, -.02), (-D / 2 + .005, .045), (-D / 2 + .04, .066), (-D * .18, .058), (D * .12, .066), (D / 2 - .10, .080), (D / 2 - .035, .072), (D / 2 - .004, .040), (D / 2, -.005), (D / 2 - .012, -.05), (D / 2 - .03, -.074)]; o = {'q0': .20, 'q1': .86, **o}
        k.f1, k.q1 = loaf([(d, h if h < 0 else h * thick) for d, h in P], w or k.w, lambda x, h, d: k.on1(x * T(d / D * 2), h, d), V, V2, **o); k.T1 = T; return k.f1
    def back(k, V, V2, taper=None, w=None, prof=None, wrap=0., **o):
        """taper(h): width at the height h, -1 .. 1. prof: its section in shares of the half height, wrap: how far the sides reach forward"""
        R, T = k.R, taper or (lambda h: 1); W = k.W = w or k.w * .96; P = prof or [(.020, -.98), (.050, -.93), (.066, -.60), (.062, -.1), (.052, .45), (.048, .78), (.034, .95), (0, 1), (-.034, .95), (-.052, .75), (-.056, .2), (-.056, -.5), (-.050, -.92), (-.030, -.98)]; o = {'q0': .10, 'q1': .40, **o}
        k.f2, k.q2 = loaf([(d, h * R) for d, h in P], W, lambda x, h, d: k.on2(x * T(h / R), h, d + wrap * (abs(x) / W * 2) ** 2.5), V, V2, **o); k.T2 = T; return k.f2
    def piping(k, mat, r1=(.20, .84), r2=(.09, .40), r=.0036):
        """a sewn cord in the seam between middle and bolster: it follows the stuff closely, or it dives in and out of it"""
        for f, q, a in ((k.f1, k.q1, r1), (k.f2, k.q2, r2)):
            c = np.mean([v3(f(0, v)) for v in span(0, 1, 12)], 0); nr = lambda qq, v: (lambda w: w if w.dot(v3(f(qq, v)) - c) > 0 else -w)(unit(np.cross(v3(f(qq + .03, v)) - v3(f(qq - .03, v)), v3(f(qq, v + .01)) - v3(f(qq, v - .01))))); [_tube([v3(f(e * q, v)) + nr(e * q, v) * .0030 for v in [a[0], *[v for v in f.rows if a[0] + .012 < v < a[1] - .012], a[1]]], r, mat, 4, 1, False, False) for e in (1, -1)]
    def shell(k, mat, h0=-.80, h1=.80, z=-.0585, w=.86, bulge=.006, net=None):
        """what one sees from behind"""
        W, R, T = k.W, k.R, k.T2; sheet(lambda u, v: (lambda h: k.on2((u - .5) * W * w * T(h), h * R, z - bulge * (1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * v - 1) ** 6)))(lerp(h0, h1, v)), [0, .08, .35, .65, .92, 1], [0, .08, .35, .65, .92, 1], (0, 0, -1), mat, r=.004, deep=.014)
        if net: sheet(lambda u, v: (lambda h: k.on2((u - .5) * W * w * .74 * T(h), h * R, z - bulge - .003 - .014 * sin(v * PI / 2) * (1 - abs(2 * u - 1) ** 4)))(lerp(-.70, -.05, v)), 6, 4, (0, 0, -1), net, r=.004, deep=.012); tube([k.on2((q - .5) * W * w * .74 * T(-.05), -.05 * R, z - bulge - .010 - .012 * (1 - abs(2 * q - 1) ** 4)) for q in span(.02, .98, 6)], .004, M('plastic', '#141415'), seg=5, res=1)
    def runners(k, col=IRON, span_=.15, dx=.33, lever=True, hinge='#2a2725', knob=None):
        """pan, frame, rails on the floor, the lever that lets it slide, the hinges of the back"""
        x0, y0, z0 = k.at; w, D = k.w, k.D; I, ST = M('part', col), M('metal', STEEL); T = k.T1; sheet(lambda u, v: (lambda d: k.on1((.5 - u) * w * .92 * T(d), -.068, d * D / 2))(lerp(-.93, .93, v)), 2, 4, (0, -1, 0), M('part', '#2b2725'), r=.004, deep=.012); y1 = k.B + k.by - .080
        for e in (1, -1):
            x = x0 + e * w * dx; box((.034, .014, span_ * 2 + .10), (x, k.foot + .006, z0), I, r=.003); box((.020, .012, span_ * 2 + .02), (x, k.foot + .017, z0 + .01), ST, r=.002)
            for z in (-span_, span_): a = k.foot + .020; b = k.B + k.by - .066 - math.tan(math.radians(4)) * 0; box((.026, max(.02, b - a), .036), (x, (a + b) / 2, z0 + z), I, r=.004)
            p = (k.on2(e * (k.W / 2 * k.T2(-.86) - .002), -k.R * .86, -.005) + k.on1(e * (w / 2 * T(-.8) - .002), -.045, -D / 2 + .06)) / 2; pad((.020, .15, .080), p, M('plastic', hinge), (-14, 0, 0), r=.45, n=3); cyl(.020, .012, p + v3([e * .012, -.02, 0]), knob or ST, 'x', seg=14)
        for z in (-span_, span_): rod((x0 - w * dx, y1 - .010, z0 + z), (x0 + w * dx, y1 - .010, z0 + z), .010, I, 7)
        if lever: tube([(x0 + w * .10, y1, z0 + D / 2 - .07), (x0 + w * .12, y1, z0 + D / 2 + .030), (x0 + w * .30, y1, z0 + D / 2 + .034), (x0 + w * .32, y1, z0 + D / 2 - .07)], .0055, ST, seg=6, res=2)
    def buckle(k, col='#1c1a19'):
        e = -math.copysign(1, k.at[0] or 1); p = k.on1(e * (k.w / 2 * k.T1(-.5) + .006), -.03, -k.D * .24); rod(p, p + v3([e * .004, .10, .03]), .006, M('plastic', col), 6); box((.018, .058, .034), p + v3([e * .005, .125, .038]), M('plastic', col), (16, 0, -4 * e), r=.005, seg=2); box((.010, .006, .022), p + v3([e * .006, .154, .047]), M('plastic', '#a8302a'), (16, 0, -4 * e), r=.001)


def room(s, back, carpet, side=None, tunnel=True, mats_='#1b1b1c', tun=None, board=True, heel=None, kind='carpet', rib=True, sill=None, bind=None):
    """floor, bulkhead, tunnel and mats: what cabin() of the library draws below the dashboard"""
    zf, zr, fl = s.zc + .045, back, s.floor; C = M(kind, carpet); X = lambda z, y: s.hw(z, y)
    skin(lambda u, v: [(1 - 2 * u) * (X(lerp(zr, zf, v), fl) - .025), fl + .006, lerp(zr, zf, v)], 2, 6, (0, 1, 0), C); skin(lambda u, v: [(1 - 2 * u) * (X(lerp(zr, zf, v), fl) - .025), fl - .0155, lerp(zr, zf, v)], 2, 3, (0, -1, 0), M('part', '#3f3732')); top = s.ft(zf) - .045; lo = s.clear + .07
    for d, m in ((1, M('matte', side or PRIMER)), (-1, C)): skin(lambda u, v, d=d: (lambda y: [(2 * u - 1) * (X(zf, y) - .02), y, zf + .009 * d])(lerp(lo, top, v)), 2, 2, (0, 0, d), m)
    sheet(lambda u, v: [(1 - 2 * u) * (X(zf, fl + .1) - .03), fl + .004 + v * .23, zf - .20 + v * .18], 2, 1, (0, 1, -1), C, deep=.01)
    if tunnel: sweep([(0, fl - .02, z) for z in (zr + .02, zf - .10)], [(x, y) for x, y in ((0, -.16), (.05, -.155), (.10, -.125), (.125, -.07), (.125, .07), (.10, .125), (.05, .155), (0, .16))], tun or C, out=(0, 1, 0), sharp=60)
    if mats_:                                                           # rubber mats with ribs and a rim
        m = M('rubber', mats_) if rib else M('carpet', mats_); z1 = zf - .215; z0 = z1 - .38; d0 = s.doors['L']; rows = [(z0, z1)] + ([(d0[1]['z0'] + .28, d0[1]['z1'] - .12)] if len(d0) > 1 else [])
        for za, zb in rows:
            with half(): a, b = .182, min(X(za, fl) - .075, .182 + .42); us = sorted({0, .05, .09, .91, .95, 1, *([clamp((i + q) / 6, .1, .9) for i in range(1, 6) for q in (-.2, .2)] if rib else ())}); sheet(lambda u, v: [lerp(a, b, u), fl + .014 + .004 * (1 if u in (0, 1) or v in (0, 1) else abs(((u * 6) % 1) - .5) < .29 and .09 < u < .91 and .08 < v < .92), lerp(za, zb, v)], us, [0, .05, .09, .91, .95, 1], (0, 1, 0), m, r=.003, deep=.010); bind and sweep([(x, fl + .0165, z) for x, z in ((a, za), (b, za), (b, zb), (a, zb))], round_rect(.006, .015, .002, 1), bind, out=(0, 1, 0), closed=True)      # the sewn edge of the mat
    with half():
        for d in s.doors['L']: e = 1; sheet(lambda u, v: (lambda z: [e * (X(z, s.sill) - .024 - .052 * u), s.clear + .1005 + .0022 * (int(u * 6 + .5) % 2), z])(lerp(d['z0'] + .05, d['z1'] - .05, v)), 6, 1, (0, 1, 0), sill or M('metal', '#a9a49a'), r=.002, deep=.010); [bolt((e * (X(z_, s.sill) - .040), s.clear + .1035, z_), M('metal', STEEL), .004) for z_ in (d['z0'] + .07, d['z1'] - .07)]


@plain
def chassis(s, tank=True, pipe=True, plate_=None):
    """underneath: two rails, cross beams, the shaft, a silencer, the tank (axles and springs: src/art/running.js). Unlike the one of the library it stays below the floor"""
    c = s.c; hy = .052; y = s.floor - .018 - hy / 2; x = min(.36, c['W'] * .22); z0, z1 = s.zr + .06, s.zf - .035; I = M('part', '#55493f'); D = M('part', '#3b342f'); r0 = c['wheelR']; k_ = -math.copysign(1, s.S['exhaust']['at'][0]) if 'exhaust' in s.S else 1
    with half():
        sweep([(x, y, z) for z in (z0, z1)], round_rect(.065, hy, .008, 1), I)
    for z in (z0 + .05, lerp(z0, z1, .36), lerp(z0, z1, .64), z1 - .05): box((x * 2, hy * .9, .065), (0, y, z), I, r=.006)
    zs = [q[1] for q in c['axles']]
    e = s.S['engine']; za, zb = min(zs) + .08, (e['at'][2] - e['size'][2] / 2 - .55); yy = s.floor - .075
    if e['at'][2] > 0 and 'B' in c['drive']: rod((0, r0 - .01, za), (0, yy, zb), .024, D, 8); [cyl(.034, .03, lerp(v3([0, r0 - .01, za]), v3([0, yy, zb]), t), I, 'z', seg=8) for t in (.02, .98)]
    if pipe and 'exhaust' in s.S and e['at'][2] > 0: q = v3(s.S['exhaust']['at']); q[2] += s.S['exhaust']['size'][2] / 2; X = -k_ * .19; Y = s.floor - .060; tube([(X, Y + .02, e['at'][2] - .5), (X, Y, .25), (X, Y, q[2] + .55), (q[0], q[1] + .01, q[2] + .10), (q[0], q[1], q[2] - .02)], .021, M('part', '#6a5a4c'), seg=8, res=2); pad((.15, .075, .42), (X, Y - .004, -.02), M('part', '#74675a'), r=.5, n=2)
    if tank: z = z0 + .20; pad((.46, .085, .30), (k_ * .02, s.floor - .062, max(z, min(zs) + .52)), M('part', '#4a443e'), r=.3, n=2)


@plain
def footwell(s, trim, carpet, foot=True, heater=True, loom=True, kick_=None, w=.125, hz=None, col='#2b2d2f', strip=None, yb=None, flap='#b8402a'):
    """the lower half in front: panels beside the feet, a rest for the left foot, the box of the heater with its flaps and hoses, wires tied under the dashboard, a fuse box, the bracket of the steering column"""
    fl = s.floor; zf = s.zc + .036; ST = M('metal', STEEL); d = s.doors['L'][0]; hx_ = s.c['helm']['at'][0]; yt = (s.belt if yb is None else yb) - .238; az, ay, r = s.arches[0]; BK = M('plastic', col)
    with half():                                                        # the side: from the door to the bulkhead, down to the wheel house
        za, zb = d['z1'] - .012, zf - .006; low = lambda z: max(fl + .010, ay + math.sqrt(max(0, (r + .020) ** 2 - (z - az) ** 2)) if abs(z - az) < r + .020 else 0)
        if zb - za > .05:
            X = lambda z, y: s.hw(z, y) - .062; f = lambda u, v: (lambda z: (lambda y: [X(z, y) - .010 * smooth(0, .12, v) * smooth(1, .88, v) * smooth(0, .12, u), y, z])(lerp(min(low(z), yt - .03), yt + .03, v)))(lerp(za, zb, u)); sheet(f, [0, .06, .12, .35, .6, .85, 1], [0, .12, .5, .88, 1], (-1, 0, 0), kick_ or trim, r=.004, deep=.012)
            zm = lerp(za, zb, .45); ym = lerp(low(zm), yt, .62)
            if yt - low(zm) > .17: x = X(zm, ym) - .010; lathe([(.040, 0), (.040, .005), (.034, .009), (.030, .006), (.001, .006)], (x, ym, zm), BK, rot=(0, 0, 90), seg=16); [box((.004, .003, .046), (x - .008, ym + i * .011, zm), M('plastic', '#4a4d4f'), r=0) for i in (-1, 0, 1)]      # a flap for fresh air
    if foot:
        k = 1 if hx_ > 0 else -1; x0 = hx_ + k * .185 if abs(hx_) > .2 else .24; x1 = min(x0 + .10, s.hw(zf - .12, fl + .1) - .075)
        if x1 - x0 > .045 or abs(hx_) <= .2: x1 = max(x1, x0 + .06); sheet(lambda u, v: [k * lerp(x0, x1, u), fl + .030 + .175 * v + (.004 if int(v * 8 + .01) % 2 else 0), zf - .185 + .125 * v], [0, .06, .94, 1], [i / 8 for i in range(9)], (0, .5, -1), M('rubber', '#1b1b1c'), r=.003, deep=.02); [rod((k * lerp(x0, x1, .5), fl + .02 + .17 * v, zf - .175 + .125 * v), (k * lerp(x0, x1, .5), fl + .02 + .17 * v, zf - .01), .008, M('part', IRON), 6) for v in (.35, .85)]
    if heater:
        zb = zf - .012; zz = hz or .15; H1 = yt + .006; H0 = max(fl + .16, H1 - .245); ym = (H0 + H1) / 2; h = H1 - H0; pad((w * 2, h, zz), (0, ym, zb - zz / 2), BK, r=.16, n=2); sweep([(-w * .72, ym + h * .16, zb - zz - .0012), (w * .72, ym + h * .16, zb - zz - .0012)], round_rect(.004, .005, .001, 1), ST, out=(0, 0, -1)); box((.075, .034, .006), (0, ym + h * .30, zb - zz - .001), M('metal', '#b9b6ac'), r=.002); [box((.055, .003, .002), (0, ym + h * .30 + e, zb - zz - .0045), M('matte', '#2b2927'), r=0) for e in (-.008, 0, .008)]
        with half():
            k = 1; box((.012, .070, .085), (k * (w - .002), ym - h * .12, zb - zz * .52), M('plastic', '#17181a'), r=.004); [box((.008, .004, .070), (k * (w + .005), ym - h * .12 + e, zb - zz * .52), M('plastic', '#53575a'), (0, 0, k * 24), r=0) for e in (-.02, 0, .02)]; pts = [(k * w * .55, H0 + .01, zb - .05), (k * w * .60, H0 - .06, zb - .035), (k * w * .75, H0 - .085, zb + .004)]; tube(pts, .016, M('rubber', '#1b1a19'), seg=8, res=2); lathe([(.0175, -.008), (.0185, 0), (.0175, .008)], (k * w * .55, H0 - .012, zb - .048), ST, seg=10)
        x = w * .35; tube([(x, ym - h * .06, zb - zz - .002), (x, ym - h * .06, zb - zz - .022), (x - .05, ym - h * .06, zb - zz - .022)], .0035, ST, seg=6, res=1, smooth_=False); ball(.008, (x - .054, ym - h * .06, zb - zz - .022), M('plastic', flap), seg=8)
    if loom:
        y = yt - .014; z = zf - .075; H_ = s.up(s.zc, s.belt) - .10; W = M('rubber', '#1a1918'); P = [(-H_, y, z), (-H_ * .6, y - .012, z - .01), (-w - .10, y + .002, z), (-w - .02, y - .006, z)]; tube(P, .010, W, seg=7, res=2); tube([(w + .02, y - .006, z), (hx_ * .55, y - .012, z), (hx_, y - .002, z - .01), (H_, y, z)], .010, W, seg=7, res=2); wires = ('#a8372a', '#c9a23a', '#2f4a6b')
        for i, c in enumerate(wires): tube([(-H_ + .02, y + .010, z + .012 + i * .006), (-H_ * .6, y - .002 + i * .004, z + .010), (-w - .10, y + .012, z + .010 + i * .005), (-w - .012, y + .004, z + .008 + i * .006)], .0026, M('plastic', c), seg=4, res=1)
        for x in (-H_ + .06, -H_ * .55, -w - .11, w + .06, H_ - .06): box((.012, .032, .028), (x, y + .004, z), ST, r=0); rod((x, y + .018, z), (x, yt + .05, z + .01), .003, ST, 5)      # clips on their wires
        x = -H_ + .16; box((.11, .042, .045), (x, y - .034, zf - .034), M('plastic', '#d9d3c0'), r=.005, seg=2); [box((.007, .010, .020), (x - .042 + i * .012, y - .034, zf - .058), M('plastic', ('#a8372a', '#2f4a6b', '#c9a23a', '#3f7a4a')[i % 4]), r=0) for i in range(8)]; tube([(x, y - .014, zf - .035), (x + .01, y, z + .01)], .005, W, seg=6, res=1)


def ridge_box(s, z0, z1, w, h, mat, lift=.0, top=None, ramp=.05, r=.35, n=6, y0=None):
    """a console lying on the tunnel: its section is a flat arch, h: height or f(z), both ends run down"""
    y0 = s.floor + .012 if y0 is None else y0; hh = h if callable(h) else (lambda z: h); A = [(-1, 0), (-1, .55), (-.97, .80), (-.86, .955), (-.70, 1), (-.35, 1), (0, 1), (.35, 1), (.70, 1), (.86, .955), (.97, .80), (1, .55), (1, 0)]; m = len(A) - 1; Z = [z0, z0 + ramp * .06, z0 + ramp * .35, z0 + ramp, *span(z0 + ramp, z1 - ramp, n)[1:-1], z1 - ramp, z1 - ramp * .35, z1 - ramp * .06, z1]; e = lambda z: math.sqrt(max(0, 1 - max(0, 1 - (z - z0) / ramp) ** 2)) * math.sqrt(max(0, 1 - max(0, 1 - (z1 - z) / ramp) ** 2))
    def f(u, v): t = v * m; i = min(m - 1, int(t)); a, b = lerp(A[i][0], A[i + 1][0], t - i), lerp(A[i][1], A[i + 1][1], t - i); z = lerp(z0, z1, u); k = .18 + .82 * e(z); return [a * w / 2 * (.96 + .04 * e(z)), y0 + b * hh(z) * k, z]
    sheet(f, [(z - z0) / (z1 - z0) for z in Z], [i / m for i in range(m + 1)], lambda p: (p[0], .12, 0), mat, hem=False)
    if top: sheet(lambda u, v: (lambda z: [(v - .5) * w * .74, y0 + hh(z) + .0015, z])(lerp(z0 + ramp * 1.15, z1 - ramp * 1.15, u)), n, 2, (0, 1, 0), top, r=.003, deep=.006)
    return lambda z: y0 + hh(z)


def handbrake(p, l=.27, deg=22, grip='#1c1c1d', button=CHROME, up=False, boot='#2b2a29'):
    """a lever with a grip and a button at its end, in a leather bag"""
    a = v3(p); t = math.radians(deg); d = v3([0, sin(t), cos(t)]); lathe([(.036, -.004), (.038, .004), (.030, .012), (.031, .020), (.022, .030), (.022, .036), (.012, .046)], a, M('leather', boot), 'y', seg=12); a = a + v3([0, .020, 0]); rod(a, a + d * l * .55, .0075, M('metal', STEEL), 8); rot = (90 - deg, 0, 0); lathe([(.001, 0), (.0135, .002), (.0145, .012), (.0125, .030), (.0135, .060), (.0125, .090), (.0145, .112), (.013, .122), (.0085, .124)], a + d * (l - .124), M('plastic', grip), rot=rot, seg=12); lathe([(.0075, 0), (.0075, .012), (.001, .015)], a + d * (l - .002), M('metal', button), rot=rot, seg=10)


def visors(s, mat, clip='#1c1c1d', w=.35, d=.135, drop=.057, mirror_=True, card=None, x=None):
    """sun visors, folded up: a stuffed board on a bent wire, a clip in the middle; the passenger's has a mirror"""
    with half(): X_ = x or s.up(s.zw, s.yg) * .50; k = 1; visor_ = (X_, s.roof(.5, .97)[1] - drop, s.roof(.5, 1)[2] - .055 - d / 2); X, y, z = visor_; pad((w, .020, d), (X, y, z), mat, (-6, 0, 0), r=.28, n=2); tube([(X + k * (w / 2 + .030), y + .034, z + d / 2 - .008), (X + k * (w / 2 + .024), y + .010, z + d / 2 - .010), (X + k * (w / 2 - .02), y + .006, z + d / 2 - .012)], .0045, M('metal', STEEL), seg=6, res=2); lathe([(.016, .010), (.016, 0), (.001, -.002)], (X + k * (w / 2 + .030), y + .030, z + d / 2 - .008), M('plastic', clip), 'y', seg=10); box((.018, .030, .020), (X - k * (w / 2 + .004), y + .010, z + d / 2 - .012), M('plastic', clip), r=.004)
    for k in (1, -1):
        X, y, z = k * visor_[0], *visor_[1:]
        if 0: X = k * (x or s.up(s.zw, s.yg) * .50); y = s.roof(.5, .97)[1] - drop; z = s.roof(.5, 1)[2] - .055 - d / 2; pad((w, .020, d), (X, y, z), mat, (-6, 0, 0), r=.28, n=3); tube([(X + k * (w / 2 + .030), y + .034, z + d / 2 - .008), (X + k * (w / 2 + .024), y + .010, z + d / 2 - .010), (X + k * (w / 2 - .02), y + .006, z + d / 2 - .012)], .0045, M('metal', STEEL), seg=6, res=2); lathe([(.016, .010), (.016, 0), (.001, -.002)], (X + k * (w / 2 + .030), y + .030, z + d / 2 - .008), M('plastic', clip), 'y', seg=10); box((.018, .030, .020), (X - k * (w / 2 + .004), y + .010, z + d / 2 - .012), M('plastic', clip), r=.004)
        if k < 0 and mirror_: skin(lambda u, v: [X + (u - .5) * .13, y - .0125 + math.tan(math.radians(-6)) * -(v - .5) * .065 * -1, z + (v - .5) * .065], 1, 1, (0, -1, 0), M('chrome', '#e8ecec'))
        if k > 0 and card: box((.075, .0015, .045), (X, y - .0125, z), M('matte', card), (-6, 0, 0), r=0)


def dome(p, r=.05, rim=None, lens='#eadfbd', square=False):
    """the lamp under the roof; p: the place where it meets the lining"""
    x, y, z = p; m = rim or M('metal', CHROME)
    if square: pad((.17, .020, .085), (x, y - .006, z), m, r=.25, n=3); pad((.135, .018, .058), (x, y - .013, z), M('plastic', lens), r=.35, n=2); [box((.120, .002, .003), (x, y - .0228, z + i * .010), M('plastic', shade(lens, .82)), r=0) for i in (-2, -1, 0, 1, 2)]; box((.014, .008, .018), (x + .076, y - .017, z), M('plastic', '#141415'), r=.002)
    else: lathe([(r * 1.25, .006), (r * 1.24, -.006), (r * 1.10, -.013), (r * 1.02, -.010)], (x, y, z), m, 'y', seg=22); lathe([(r * 1.03, -.009), (r * .95, -.018), (r * .80, -.020), (r * .72, -.0235), (r * .5, -.0245), (r * .42, -.028), (.001, -.029)], (x, y, z), M('plastic', lens), 'y', seg=20)


def handle_over(s, z, y=None, col='#1c1c1d', l=.20, cap=None):
    """a handle to hold on to over the door (left side; for `with half():`)"""
    y = s.yg - .030 if y is None else y; x = lambda q: s.up(q, y) - .052; e = l / 2; m = M('plastic', col)
    for k in (1, -1): pad((.050, .080, .040), (x(z + k * e) + .010, y + .032, z + k * e), M('plastic', cap or col), r=.4, n=2)
    tube([(x(z - e), y, z - e), (x(z - e) - .020, y - .026, z - e * .80), (x(z) - .026, y - .030, z), (x(z + e) - .020, y - .026, z + e * .80), (x(z + e), y, z + e)], .0085, m, seg=7, res=3, radii=[.8, 1, 1.2, 1, .8])


@plain
def underlid(s, which='hood', quilt='#3a3834', liner='#8d8172', cells=(7, 4), stay=True, crease=None, front=True):
    """the inside of a bonnet: a pressed frame, a quilted mat with buttons, hinges, the stay in its clip, the catch"""
    L = s.F if front else s.B; a, b = L['z0'] + .005, L['z1'] - .005; W = lambda z: s.hx(z) - .006; cr = crease or (lambda q, w: 0); P = lambda q, w, d=.022: (lambda z: v3([q * W(z), s.top(q * W(z), z) + .002 + cr(q, w) - d, z]))(lerp(a, b, w) if front else lerp(b, a, w)); I = M('matte', shade(liner, .92)); ST = M('metal', STEEL); nx, nz = cells
    with at(which):
        sec = [(-.012, -.034), (.008, -.022), (.010, -.016), (.010, .016), (.008, .022), (-.012, .034)]; down = lambda i, p: (0, -1, 0); sweep([P(q, w, .026) for q, w in [(-.93, .05), (-.5, .05), (0, .05), (.5, .05), (.93, .05), (.94, .35), (.94, .65), (.93, .95), (.5, .95), (0, .95), (-.5, .95), (-.93, .95), (-.94, .65), (-.94, .35)]], sec, I, out=down, closed=True, sharp=50)
        if quilt:
            dq = .029 if front else .023; g_ = lambda u, n: abs(sin(u * n * PI)) ** .5; U = sorted({round((i + q) / nx, 4) for i in range(nx) for q in (0, .2, .8, 1)}); V = sorted({round((i + q) / nz, 4) for i in range(nz) for q in (0, .22, .78, 1)}); sheet(lambda u, v: P(lerp(-.84, .84, u), lerp(.14, .86, v), dq + .012 * g_(u, nx) * g_(v, nz)), U, V, (0, -1, 0), M('cloth', quilt), r=.004, deep=.006)
            for i in range(1, nx, 2):
                for j in range(1, nz): p = P(lerp(-.84, .84, i / nx), lerp(.14, .86, j / nz), dq + .001); lathe([(.001, -.004), (.008, -.003), (.011, .001)], p, ST, 'y', seg=8)
        else: [sweep([P(e * lerp(.16, .80, t), lerp(.10, .90, t), .026) for t in span(0, 1, 5)], sec, I, out=down, sharp=50) for e in (1, -1)]
        with half(): p = P(.70, .02, .0525); [bolt(p + v3([0, 0, e * .03]), ST, .007, 'y') for e in (1, -1)]      # on the hinge that lid() draws
        p = P(0, .950, .043); box((.070, .012, .040), p, ST, r=.003); tube([p + v3(q) for q in ((-.016, -.004, 0), (-.016, -.036, 0), (.016, -.036, 0), (.016, -.004, 0))], .0042, ST, seg=6, res=2)
        if stay: a_, b_ = P(.88, .92, .045), P(-.52, .92, .045); rod(a_, b_, .0045, ST, 6); ball(.009, a_, M('rubber', RUBBER), seg=7); box((.016, .020, .014), b_ + v3([.05, .006, 0]), M('rubber', RUBBER), r=.003); box((.018, .024, .016), a_ + v3([-.03, .008, 0]), M('part', '#5c5148'), r=.003)


@plain
def bay(s, paint=None, plate_='#c9c2b0', loom=True, bottle=True, zt=None):
    """round the engine: turned edges of the wings with their bolts, domes of the springs, a front beam, the loom, a bottle for the washers, a plate with numbers. The mounts and pipes come from the game"""
    F0 = s.F; z0, z1 = F0['z0'] + .02, F0['z1'] - .02; m = paint or PAINT(.86); ST = M('metal', STEEL); xe = lambda z: s.hx(z) - .012; yy = lambda z: s.ft(z) - .034; az, ay, r = s.arches[0]
    with half():
        sheet(lambda u, v: (lambda z: [lerp(xe(z), xe(z) - .055, v), yy(z) - .006 * v, z])(lerp(z0, z1, u)), 6, [0, .3, 1], (0, 1, 0), m, r=.003, deep=.026); [bolt((xe(z) - .028, yy(z) + .0005, z), ST, .008, 'y') for z in span(z0 + .07, z1 - .07, 3)]
        zt_ = clamp(az, z0 + .12, z1 - .12); xt = xe(zt_) - .085; yt = min(yy(zt_) - .055, ay + r + .04); lathe([(.001, .020), (.018, .020), (.020, .012), (.050, .010), (.058, .002), (.066, -.030), (.070, -.07)], (xt, yt, zt_), m, 'y', seg=16); [bolt((xt + .038 * cos(a), yt + .013, zt_ + .038 * sin(a)), ST, .006, 'y') for a in (.5, .5 + TAU / 3, .5 + 2 * TAU / 3)]
    sheet(lambda u, v: (lambda x: [x, s.top(x, z1) - .046 - .004 * v, lerp(z1 + .006, z1 - .050, v)])((1 - 2 * u) * (xe(z1) - .01)), 8, [0, .5, 1], (0, 1, 0), m, r=.003, deep=.028); cyl(.020, .010, (0, s.top(0, z1) - .044, z1 - .02), ST, seg=12); [box((.05, .004, .022), (k * .30, s.top(.3, z1) - .046, z1 - .018), M('matte', plate_), r=.001) for k in (1, -1)]
    zb = s.zc + .0555; yb = s.ft(s.zc) - .16; p = (-.34, yb, zb); box((.12, .055, .003), p, M('metal', plate_), r=.001); [box((.10, .003, .001), (p[0], p[1] + e, p[2] + .002), M('matte', '#3a342d'), r=0) for e in (-.014, 0, .014)]; [bolt((p[0] + a, p[1] + b, p[2] + .002), ST, .003, 'z') for a in (-.054, .054) for b in (-.022, .022)]
    if loom:
        W = M('rubber', '#1d1b1a'); z_ = span(zb, z1 - .10, 5); tube([(.10, yb + .06, zb), (.36, yb + .07, zb + .004)] + [(xe(z) - .068, yy(z) - .030, z) for z in z_[1:]], .009, W, seg=6, res=2); [box((.012, .024, .010), (xe(z) - .066, yy(z) - .024, z), ST, r=.002) for z in z_[1:-1]]
    if bottle: x, z = -(xe(z0 + .1) - .115), z0 + .075; y = yy(z) - .13; pad((.10, .16, .085), (x, y, z), M('plastic', '#d9d6c4'), r=.22, n=3); cyl(.018, .018, (x, y + .088, z), M('plastic', '#2f5f8a'), seg=12); tube([(x, y + .097, z), (x + .05, y + .115, z - .02), (x + .12, y + .06, zb)], .0035, W if loom else M('rubber', RUBBER), seg=5, res=2)


def ribbed(P, w, h, mat, n=8, deep=.004, up=False):
    """a lens with ridges: P(a, b, o), a across, b up, o out"""
    k = 2 * n; g_ = lambda t: deep * (abs(((t * n) % 1) * 2 - 1)); us, vs = ([0, .03, .97, 1], [i / k for i in range(k + 1)]) if not up else ([i / k for i in range(k + 1)], [0, .06, .94, 1]); sheet(lambda u, v: P((.5 - u) * w, (v - .5) * h, g_(v if not up else u)), us, vs, unit(v3(P(0, 0, 1)) - v3(P(0, 0, 0))), mat, r=.002, deep=.008)


def lamp_block(s, x, y, w, h, parts, bez, ry=0., rim=None, side='tail', z=None, deep=.030, lift=.012, inside='#1b1a19'):
    """a lamp in layers: housing, rim, one ribbed lens per part, a screw. parts from the top: (share, colour, light or None, its colour). The light lies on the lens and is seen when it burns"""
    d = -1 if side == 'tail' else 1; p0 = v3(s.on(side, x, y)); p0 = v3([p0[0], p0[1], p0[2] if z is None else z]); c, q = cos(math.radians(ry)), sin(math.radians(ry)); T = lambda a, b, o: p0 + v3([a * c + d * o * q, b, -a * q + d * o * c]); n_ = unit(T(0, 0, 1) - T(0, 0, 0))
    sheet(lambda u, v: T((.5 - u) * (w + .022), (v - .5) * (h + .022), lift - .004), [0, .04, .5, .96, 1], [0, .04, .5, .96, 1], n_, bez, r=.006, deep=deep + lift); yy = h / 2
    if rim: sweep([T(a, b, lift - .003) for a, b in round_rect(w + .014, h + .014, .010, 3)], BEAD(.003, .004), rim, out=n_, closed=True)
    for k, col, gl, lit in parts:
        hh = h * k; e = yy - hh / 2; yy -= hh; ribbed(lambda a, b, o: T(a, e + b, lift + .003 + o), w - .004, hh - .005, M('plastic', col), n=max(2, round(hh / .016)))
        if gl: skin(lambda u, v: T((.5 - u) * (w - .008), e + (v - .5) * (hh - .009), lift + .0085), 3, 2, n_, M('glow', lit, 'glow:' + gl))
    for b in (h / 2 + .005, -h / 2 - .005): cyl(.0035, .004, T(0, b, lift - .002), M('metal', STEEL), 'z', seg=7, r=0)
    return T


# ------------------------------------------------------------------ the car
@car
def nettle():
    """a rally estate, about 1983: folded sheet, square blisters over the wheels, four round eyes behind a red line, a number on the doors; inside a cage, a bare metal dashboard and two rows of bucket seats"""
    ENDZ = -1.872; A0, A1 = 1.27, -1.23; UP = .808
    def blister(z, y):                                                  # the square wheel arches: a flat top with a sharp fold, slanted ends
        if y >= UP: return 0
        k = max(smooth(L + .035, L - .045, abs(z - a)) for a, L in ((A0, .475), (A1, .475))); q = .048 * k * smooth(UP, UP - .030, y) * (1 - .22 * smooth(.62, .30, y)); between = A1 < z < A0; return max(q, .036 * smooth(.478, .452, y) if between else 0) - (.013 * (1 - k) * (1 if between else 0) * smooth(.128, .150, abs(z - .455)) * smooth(.628, .640, y) * smooth(.678, .666, y))      # between the arches a boxed skirt; over the stripe a pressed channel
    s = Form('nettle', zr=ENDZ, corner=.050, round=.45, flare=0, roll=3.6, drop=.040, tuckIn=.052, barrel=.022, swage=[(.850, .017, .026), (.794, 0, .030)], np=5, nm=2.2, nose=[[0, 1], [.030, .97], [.064, .86], [.074, .62], [.066, .30], [.030, 0]], gutter=.112, roofE=.80, roofP=5, roofQ=2.4, bowF=.035, bowR=.018, roofR=.0, bowG=.075, tail=[[.02, 1], [.02, 0]], more=blister)
    c0_ = s.cols; edges_ = [a + e * o for a in (A0, A1) for e in (1, -1) for o in (.430, .455, .478, .510)] + [.455 + o for o in (-.150, -.128, .128, .150)]
    def cols(z0, z1, step=.13):                                         # a step at every fold of the blisters
        l = sorted([z for z in c0_(z0, z1, step) if z in (z0, z1) or min(abs(z - e) for e in edges_) > .012] + [e for e in edges_ if z0 + .006 < e < z1 - .006]); return l
    s.cols = cols; s.folds = edges_; s.rows = (.34, .452, .465, .478, .56, .626, .641, .665, .680, .73); c = s.c; H = s.H; dF, dB = s.doors['L']; DK = '#232527'; BLK = M('plastic', DK); RED = '#c23a28'; REDM = M('matte', RED); af, ab = s.arches; PALE = '#efe7d4'; CREAM = M('matte', PALE); ST = M('metal', STEEL); ALU = M('metal', '#c3c4bf'); LINER = '#a3a298'; TRIM = M('plastic', '#3b3e40')
    R = Rear(s, [(.28, ENDZ), (.92, ENDZ), (1.40, ENDZ + .062), (1.48, ENDZ + .072)], [(.28, .018), (.55, .026), (.85, .030), (1.4, .026)], 5, 2.2)
    ends(s, nose=False, tail=False); valance(s, 1, '#1f2022'); valance(s, -1, '#1f2022'); roofpanel(s, liner=LINER, gutter=False); chassis(s); wipers(s, col='#1c1d1f'); wiper_feet(s); screen(s, 'windscreen', chrome=True, seal=.017); cant(s, LINER); surround(s, '#2b2d2f')
    CH = M('chrome', '#c9c7bf')
    with half(): pillar_trim(s, '#2b2d2f'); gutter(s, BLK); shut(s, (dF['z0'] + dB['z1']) / 2); shut(s, dF['z1']); shut(s, dB['z0'])
    fillerboss(s, BLK, wide=.112)
    CL = [(-.010, -.70), (-.013, .50), (-.010, .86), (.002, 1.), (.018, .95), (.026, .70), (.028, -.10)]
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf, low=.315); flank(s, 'quarterL', s.zr, dB['z0'], back='#34373a', low=.315)
        for a in s.arches: arch(s, a, lip=0, lining='#1d1c1c')
        cladding(s, af, .020, CL, BLK, zlo=dF['z1'] + .004, n=11); cladding(s, ab, .020, CL, BLK, zhi=dB['z0'] - .004, n=11)
        for a, l in ((af, (.2, .62, 1.05, 1.5, 1.92)), (ab, (.95, 1.35, 1.8, 2.25, 2.75))):                       # the screws of the arches
            for t in l: q = a[2] + .015; z, y = a[0] + cos(t) * q, a[1] + sin(t) * q; cyl(.0062, .005, (s.hw(z, y) + .019, y, z), ST, 'x', seg=6)
        kick(s, af, s.zc + .04, M('matte', '#26282a')); kick(s, ab, s.zr, M('matte', '#2b2d2f'), -1)
        rocker(s, ab[0] + ab[2] - .03, af[0] - af[2] + .03, BLK); pillarA(s, y0=s.ft(s.zc) - .02)
        quarter_window(s, dB['z0'] - .004, R, s.ft(-1.4) - .02, [(-1.665, s.belt + .055), (-1.625, s.yg - .055), (-1.01, s.yg - .055), (-1.01, s.belt + .055)], .045, back='#3b3e40', chrome=CH)
        x = lambda y, z: s.up(z, y)                                                                                 # air out of the cabin: a grille on the last pillar
        for i in range(6): y = 1.03 + i * .036; za = R.z(y) + .030; box((.008, .010, .058), (x(y, za + .035) + .002, y, za + .036), BLK, (0, 0, 8), r=.002)
        jamb(s, (dF['z0'] + dB['z1']) / 2); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05); z = (dF['z0'] + dB['z1']) / 2; sweep([(s.up(z, y) - .042, y, z) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.034, .056, .010, 2), BLK)
        for a in (af, ab):                                                                                         # mud flaps on their irons
            z = a[0] - a[2] - .004; sheet(lambda u, v: [.67 + .250 * u, .335 - .185 * v, z - .012 - .035 * v * v], 1, [0, .5, 1], (0, 0, 1), M('rubber', RED), r=.003, deep=.006, back=M('rubber', RED)); box((.23, .022, .010), (.785, .325, z - .010), M('part', IRON), r=.002); box((.10, .022, .018), (.70, .318, z + .004), M('part', IRON), r=.002)
        # a rubber strip along the folded side, a small lamp in the wing, two stripes from nose to tail
        def stripe(za, zb, slot=None):
            for y, h, m in ((.566, .050, CREAM), (.520, .020, M('matte', DK))):
                l = max(za, max(a[0] + math.sqrt(max(0, (a[2] + .024) ** 2 - (y - a[1]) ** 2)) for a in s.arches if a[0] < za + .3) if any(a[0] < za + .3 for a in s.arches) else za); hi = min(zb, min([a[0] - math.sqrt(max(0, (a[2] + .024) ** 2 - (y - a[1]) ** 2)) for a in s.arches if a[0] > zb - .3] or [zb]))
                if hi - l > .03: zs = s.cols(l, hi, .14 if hi - l < .5 else .3); sheet(lambda u, v: (lambda z: [s.hw(z, y + v * h) + .0036, y + v * h, z])(lerp(l, hi, u)), [(z - l) / (hi - l) for z in zs], 1, (1, 0, 0), m, r=.001, deep=.003)
        z = 1.755; stripe(af[0] + .43, s.zf - .02); stripe(s.zr + .03, ab[0] - .43); pad((.014, .034, .070), (s.hw(z, .735) + .003, .735, z - .02), BLK, r=.4, n=2); pad((.012, .022, .056), (s.hw(z, .735) + .007, .735, z - .02), M('plastic', '#c98a34'), r=.4, n=2)
    # the face: a black mask in a red line, bars, two lamps of its own, the sockets of the other two
    uv = lambda x, y: noseuv(s, x, y); my0, my1 = .566, .792; hole = [uv(*p) for p in rounded([(-.722, my0 + .012), (.722, my0 + .012), (.716, my1 - .006), (.40, my1), (-.40, my1), (-.716, my1 - .006)], .045)]; low = [uv(*p) for p in rounded([(-.52, .345), (.52, .345), (.54, .470), (-.54, .470)], .03)]
    N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); nf = lambda u, v: s.nose(u * 2 - 1, v); FR = (0, 0, 1)
    pressed(nf, ACROSS, [0, .03, .15, .30, .45, .52, .62, .75, .84, .90, .95, .98, 1], (0, .3, 1), M('paint', '#ffffff', 'nose'), holes=[hole, low], deep=.016, lip=.060, back=M('matte', PRIMER))
    skin(lambda u, v: N((u * 2 - 1) * .735, lerp(my0 - .004, my1 + .004, v), -.054), 16, 2, FR, M('matte', '#101010')); skin(lambda u, v: N((u * 2 - 1) * .55, lerp(.335, .48, v), -.052), 6, 1, FR, M('matte', '#0c0c0b')); L = [v3(nf(*p)) for p in hole]; sweep(L, [(-.006, -.013), (.004, -.012), (.007, -.004), (.007, .003), (-.006, .003)], BLK, out=FR, closed=True, sharp=60); sweep([p + v3([0, 0, .0085]) for p in L], round_rect(.004, .0055, .0015, 1), REDM, out=FR, closed=True)
    sweep([v3(nf(*p)) for p in low], [(-.006, -.008), (.004, -.007), (.006, 0), (.004, .006), (-.006, .006)], BLK, out=FR, closed=True, sharp=60)
    for i in range(7): y = lerp(my0 + .030, my1 - .030, i / 6); sweep([N(x, y, -.022) for x in span(-.51, .51, 6)], [(-.020, .004), (.010, .0015), (.012, -.0035), (.004, -.0055), (-.020, -.002)], BLK, out=FR, sharp=30)      # slats that lean
    for x in (-.47, -.27, -.09, .09, .27, .47): sweep([N(x, y, -.038) for y in (my0 + .006, my1 - .006)], round_rect(.03, .006, .002, 1), M('plastic', '#17181a'), out=FR)
    for i in range(-8, 9): box((.005, .118, .010), N(i * .060, .407, -.034), M('plastic', '#1d1e20'), r=0)                                                                             # the lower opening: a mesh
    for y in (.378, .407, .436): sweep([N(x, y, -.030) for x in span(-.50, .50, 6)], round_rect(.004, .004, .001, 1), M('plastic', '#1d1e20'), out=FR)
    with half():                                                         # extra lamps: a pot on an iron, yellow glass, a stone guard
        k = 1; q = N(k * .372, .679); spot(k * .372, .679, q[2] + .009, .074, col='#1a1b1d', rim=M('chrome', '#d9d6cc')); [tube([(k * .372 + e, .679 - math.sqrt(.074 ** 2 - e * e), q[2] + .040), (k * .372 + e, .679, q[2] + .054), (k * .372 + e, .679 + math.sqrt(.074 ** 2 - e * e), q[2] + .040)], .0024, M('plastic', '#1a1b1d'), seg=5, res=2) for e in (-.036, 0, .036)]
    with half():
        x, y, z = s.S['lampL']['at']; q = N(x, y); lathe([(.112, q[2] - z - .055), (.110, -.012), (.104, -.002), (.098, -.006), (.096, -.06)], (x, y, z), BLK, 'z', seg=24, smooth_=60); lathe([(.110, -.010), (.108, -.0005), (.1035, .001), (.100, -.004)], (x, y, z), M('metal', CHROME), 'z', seg=24, smooth_=50)
        for a in (.8, 2.35, 4.7): cyl(.0055, .010, (x + .118 * cos(a), y + .100 * sin(a), N(.60, .68)[2] - .030), ST, 'z', seg=6)
        lamp_block(s, .655, .528, .062, .058, [(.62, '#c9822c', None, None), (.38, '#d9d3c2', None, None)], BLK, ry=20, side='nose', deep=.012, lift=.009)                                             # side lights under the mask
    p = N(0, .690, -.002); box((.235, .056, .010), p, M('plastic', '#121314'), r=.004); words('NETTLE', .040, p + v3([-.028, 0, .0055]), M('chrome', '#dcd8cc'), .0014, bold=.0010); box((.036, .036, .004), p + v3([.092, 0, .0055]), REDM, r=.003); words('4', .030, p + v3([.092, 0, .008]), M('chrome', '#dcd8cc'), .001, bold=.0008)     # an enamel badge off the middle
    # the back: lamps round the corner on a black band with the name in it
    y0 = .57; W = curve([(.57, .715), (.84, .708), (.95, .672), (1.40, .624)]); hatch_body(s, R, y0, W, '#34373a', .325); E = lambda x, y, o=0.: v3(R.x(x, y)) - v3([0, 0, o])
    on_ = s.on; s.on = lambda e, x, y: list(R.x(x, y)) if e == 'tail' else on_(e, x, y)
    with half():
        T = lamp_block(s, .7785, .770, .098, .250, [(.24, '#b9691f', None, None), (.30, '#7c211b', 'tail', '#ff3b26'), (.28, '#8a2a20', 'stop', '#ff7a5a'), (.18, '#d9d3c2', None, None)], M('plastic', '#161718'), ry=-16, z=ENDZ - .012, rim=M('metal', '#8e8b84'), lift=.016, deep=.05)
        x = lambda z: s.hw(z, .77) + .004; pad((.012, .240, .10), (x(ENDZ + .07), .770, ENDZ + .070), M('plastic', '#161718'), r=.25, n=2); [box((.006, .010, .074), (x(ENDZ + .07) + .005, .690 + i * .032, ENDZ + .072), M('plastic', '#8a2a20' if i not in (4, 5) else '#b9691f'), r=.002) for i in range(6)]      # it goes on round the corner
        q = E(.60, .520, -.002); pad((.110, .034, .016), q, M('plastic', '#7c211b'), r=.3, n=2); box((.030, .040, .012), E(.52, .475, -.002), BLK, r=.003)      # reflectors
    number_plate(s, 'NETTLE', y=.500, w=.30, lift=.018); q = E(0, .500); box((.26, .060, .020), (0, .496, q[2] - .008), BLK, r=.003); box((.05, .020, .030), (0, .560, q[2] - .008), BLK, r=.003); s.on = on_
    # boot: a cover level with the waist on two rails, a wall behind the seats, floor and strap, the jack in its clip
    sheet(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(ENDZ + .055, -1.075, v), .85) - .055), .878 - .012 * (1 - v), lerp(ENDZ + .055, -1.075, v)], [0, .03, .5, .97, 1], [0, .03, .5, .97, 1], (0, 1, 0), M('carpet', '#565a5d'), deep=.022, back=M('matte', '#232527'))
    for z in (-1.30, -1.50, -1.70): sweep([(x, .879 - .012 * (-1.075 - z) / .74, z) for x in (-.66, .66)], round_rect(.006, .02, .002, 1), M('matte', '#53585b'), out=(0, 1, 0))
    for d, m in ((1, M('carpet', '#565a5d')), (-1, M('carpet', '#565a5d'))): skin(lambda u, v, d=d: [(1 - 2 * u) * (s.hw(-1.07, .6) - .07), lerp(s.floor, .872, v), -1.07 + d * .008], 2, 2, (0, 0, d), m)
    # the roof: a scoop, the wing on three feet with end plates, an aerial
    b = lambda z: s.roof(0, clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))[1]
    zf = .24; sheet(lambda u, v: (lambda q, z: [q * .175 * (1 - .10 * v), b(z) - .006 + (.062 * (1 - v ** 1.6)) * (1 - abs(q) ** 4) ** .5, z])(1 - 2 * u, lerp(zf, zf - .30, v)), [0, .01, .05, .14, .3, .5, .7, .86, .95, .99, 1], [0, .04, .2, .4, .6, .8, 1], (0, 1, 0), BLK, r=.004, deep=.008); skin(lambda u, v: (lambda q: [q * .165, b(zf) - .004 + v * .054 * (1 - abs(q) ** 4) ** .5, zf - .030])(1 - 2 * u), 10, 2, (0, 0, 1), M('matte', '#0c0c0b')); [box((.006, .048, .05), (e, b(zf) + .018, zf - .02), BLK, r=.002) for e in (-.08, 0, .08)]
    with half(): k = 1; [bolt((k * .155, b(z) + .004, z), ST, .006, 'y') for z in (.20, .02)]
    wz = -1.775; WY = H + .072; W0 = lambda v: (np.interp(v, [0, .12, .3, .5, .62, .8, 1], [.125, .128, .05, -.07, -.140, -.07, .125]), np.interp(v, [0, .12, .3, .5, .62, .8, 1], [-.004, .012, .030, .036, .056, .008, -.004]))
    sheet(lambda u, v: (lambda q, p: [q * .68, WY + p[1] - .018 * q * q, wz + p[0] * (1 - .12 * q ** 4) + .02 * q * q])(1 - 2 * u, W0(v)), [0, .02, .1, .3, .5, .7, .9, .98, 1], [0, .12, .3, .5, .62, .8, 1], lambda p: (0, p[1] - WY - .01, 0), BLK, r=.003, deep=.004)
    with half():
        k = 1; plate([(-.150, .045), (-.125, .062), (.120, .030), (.135, .012), (.120, -.055), (.02, -.080), (-.130, -.030)], .008, (k * .687, WY - .012, wz + .01), BLK, (0, 90, 0), r=.002)
        zz = wz + .010; h0 = s.roof(k * .42 / s.up(zz, s.yg), .06)[1]; box((.020, WY - .002 - h0, .11), (k * .42, (WY + h0) / 2 + .001, zz), ALU, (-6, 0, 0), r=.004); box((.045, .008, .13), (k * .42, h0 + .0045, zz), ALU, r=.002); [bolt((k * (.42 + e), h0 + .010, zz + o), ST, .005, 'y') for e in (-.016, .016) for o in (-.05, .05)]
        x_, z_ = k * .62, wz + .012; h0 = s.roof(x_ / s.up(z_, s.yg), .06)[1]; box((.016, WY - h0 + .004, .09), (x_, (WY + h0) / 2 - .008, z_), BLK, (-6, 0, 0), r=.004)
    pad((.12, .016, .020), (0, WY + .038, wz - .098), M('plastic', '#8a2a20'), (-20, 0, 0), r=.3, n=2)                                                                                               # a third eye in it
    tube([(-.42, b(.44) - .004, .44), (-.42, b(.44) + .03, .435), (-.42, H + .34, .18)], .0028, M('part', '#1c1d1f'), seg=5, res=2); lathe([(.001, .030), (.007, .028), (.012, .010), (.020, .004), (.022, -.006)], (-.42, b(.44), .44), M('rubber', RUBBER), seg=12)
    # ---- inside
    room(s, ENDZ + .03, '#4a4d50', mats_='#17181a', sill=M('metal', '#b9bab5')); footwell(s, M('carpet', '#4a4d50'), '#4a4d50', kick_=M('metal', '#a9aaa5'), flap=RED)
    CON = M('leather', '#34383b'); yc = ridge_box(s, -.44, .305, .262, lambda z: .150 + .030 * smooth(-.05, .20, z), CON, ramp=.06); skin(lambda u, v: [(v - .5) * .20, yc(lerp(.02, .25, u)) + .0035, lerp(.02, .25, u)], 2, 1, (0, 1, 0), M('plastic', '#a4a8a6')); [cyl(.0045, .004, (a * .088, yc(z) + .0045, z), ST, seg=6) for a in (1, -1) for z in (.035, .235)]
    p0 = v3([-.030, yc(.15), .150]); box((.034, .012, .11), p0 + v3([0, .004, 0]), M('part', IRON), r=.002); rod(p0 + v3([0, .012, -.02]), p0 + v3([0, .30, -.045]), .0095, M('metal', '#c9c6bc'), 9); rod(p0 + v3([0, .20, -.037]), p0 + v3([0, .318, -.047]), .0150, M('rubber', '#1a1a1b'), 10); cyl(.013, .075, p0 + v3([0, .045, .030]), M('part', '#8f2f24'), 'z', seg=12); tube([p0 + v3([0, .045, .065]), p0 + v3([.01, .020, .085]), p0 + v3([.045, .001, .075])], .004, ST, seg=6)      # the upright handbrake of a rally car, with its pump
    for i, z in enumerate((.055, .115, .175)): q = Place((.055, yc(z) + .001, z), 90); q.box((.030, .022, .010), 0, 0, .002, M('plastic', '#1a1b1c'), r=.002); q.box((.018, .012, .010), 0, 0, .006, M('plastic', (RED, '#cfcac0', '#cfcac0')[i]), r=.002, lean=10)
    lathe([(.030, 0), (.034, .002), (.036, .050), (.033, .052), (.030, .006), (.001, .004)], (0, yc(-.10) - .002, -.10), M('plastic', '#1a1b1c'), 'y', seg=16); box((.10, .014, .085), (0, yc(-.27) + .003, -.27), M('plastic', '#1a1b1c'), r=.004, seg=2); box((.085, .004, .060), (0, yc(-.27) + .011, -.265), ST, r=0)
    PAN = M('plastic', '#a4a8a6'); LEA = M('leather', '#3b3f42'); RAD = (-.262, .797); D = Dash(s, [(-.030, .012), (.022, .012), (.054, .020), (.090, .020), (.160, .014), (.212, .008), (.234, -.006), (.238, -.022), (.226, -.035), (.206, -.040), (.208, -.075), (.211, -.120), (.214, -.166), (.232, -.170), (.244, -.186), (.240, -.206), (.222, -.220), (.150, -.232), (.080, -.238)], [(0, 9, LEA, 1), (9, 12, PAN, 1), (12, 18, LEA, 1)], 9, RAD, xs=(-.38, -.62), bezel=BLK, bow=.014)
    stitches([v3(D.f(q, 6.3)) + v3([0, .002, -.001]) for q in span(-.96, .96, 14)], M('plastic', RED)); stitches([v3(D.f(q, 13.6)) + v3([0, .002, -.002]) for q in span(-.96, .96, 14)], M('plastic', RED)); binnacle(s, '#2b2d2f', lip=.040, kind='leather', seam=RED)
    INK = M('matte', '#1a1a19'); [D.at(x, y).lathe([(.001, .0035), (.005, .003), (.0065, 0)], 0, 0, 0, ST, 8) for x in (-.745, -.60, -.385, -.145, .110) for y in (.848, .746)]
    RG = M('plastic', RED)
    for i in range(5): x = .078 - i * .043; toggle(D.at(x, .824), i % 2 == 0, RG if i in (0, 3) else None, ('#c23a28', '#d8922c', '#3f8a4a', '#c23a28', '#d8922c')[i]); D.at(x, .824).box((.024, .006, .001), 0, .022, .0005, INK, r=0)
    for i in range(7): p = D.at(.082 - i * .031, .762); p.lathe([(.001, .008), (.0055, .008), (.007, .006), (.007, .001), (.009, 0)], 0, 0, 0, M('plastic', '#1a1b1c'), 8); p.box((.016, .003, .001), 0, .0135, .0004, INK, r=0)      # fuses one can reach
    for x in (-.198, -.326): D.at(x, .753).box((.05, .004, .0012), 0, 0, .0010, INK, r=0)
    # before the co-driver: the box that counts the way, a stop watch, a lamp on a neck, a map behind elastic
    p = D.at(-.468, .797); p.box((.158, .092, .016), 0, 0, .006, M('plastic', '#1b1c1e'), r=.005, seg=2); p.frame(.150, .084, .006, BEAD(.002, .002), ST, o=.0135)
    for b_, w_ in ((.018, .094), (-.014, .072)):
        p.box((w_, .024, .003), .016, b_, .014, M('matte', '#0a0a0a'), r=0)
        for i in range(round(w_ / .0155)): p.box((.0125, .019, .002), .016 + w_ / 2 - .009 - i * .0155, b_, .0155, M('matte', '#e8e0c8' if i else RED), r=.0005); p.box((.0035, .011, .001), .016 + w_ / 2 - .009 - i * .0155, b_, .0175, INK if i else CREAM, r=0)
    for i, col in enumerate((RED, '#d9d3c2', '#3a3d40')): p.lathe([(.001, .009), (.006, .008), (.007, .001)], -.056, .022 - i * .021, .014, M('plastic', col), 10)
    gauge(D.at(-.606, .802), .036, hand='#c23a28', face='#efe8d6', ink='#1a1714', turn_=215, second=40, rim=BLK); vent_round(D.at(-.708, .800), .034, slat='#3b3e40'); vent_round(D.at(.722, .800), .032, slat='#3b3e40')
    a = v3(D.f(-.60 / D.H, 3.6)); lathe([(.018, 0), (.016, .010), (.008, .014)], a, BLK, seg=12); tube([a + v3([0, .010, 0]), a + v3([.010, .080, -.004]), a + v3([.050, .125, -.040]), a + v3([.075, .105, -.085])], .0048, BLK, seg=6, res=4); lathe([(.001, -.026), (.010, -.024), (.018, .004), (.0165, .004), (.001, -.004)], a + v3([.078, .098, -.095]), BLK, rot=(200, 0, -20), seg=12)
    x0, x1, y = -.395, -.660, .728; [pad((.030, .036, .030), (x, y, D.on(x, y)[2] - .008), BLK, r=.4, n=2) for x in (x0, x1)]; tube([(x, y - .004 * sin(t * PI), D.on(x, y)[2] - .012 - .030 * min(1, 4 * t, 4 - 4 * t)) for t in span(0, 1, 10) for x in (lerp(x0, x1, t),)], .0105, M('rubber', '#1b1b1c'), seg=8, res=1)                                                                            # a bar to hold on to
    sheet(lambda u, v: [(1 - 2 * u) * (D.H - .03), s.belt - .330 + .024 * smooth(.8, 1, v), lerp(s.zc - .04, s.zc - .225, v)], 4, [0, .5, .85, 1], (0, 1, 0), M('part', '#5d6163'), r=.004, deep=.012, back=M('part', '#3a3d3f'))      # a tray of tin under it
    sheet(lambda u, v: (lambda x: [x, s.floor + .02 + .17 * v, .965 - .10 * (1 - v)])(lerp(-.18, -.66, u)), 1, 1, (0, .5, -1), M('metal', '#a9aaa5'), r=.003, deep=.006); [box((.020, .003, .005), (-.24 - i * .062, s.floor + .045 + j * .036, .965 - .10 * (1 - (.025 + j * .036) / .17) - .003), M('metal', '#cfd0cb'), (0, 0, 40 if (i + j) % 2 else -40), r=0) for i in range(6) for j in range(3)]      # tread plate for the co-driver's feet
    # the cage: tubes with feet, pads where a head may knock
    CG = M('part', '#e4dcc6'); FOAM = M('rubber', '#1c1d1f'); r_ = .0185; zh = -.108; yt = 1.383; X_ = lambda z, y, o: s.up(z, y) - o
    tube([(.752, s.floor + .01, zh), (.752, .84, zh), (.728, 1.02, zh), (.672, 1.300, zh), (.620, 1.368, zh), (.54, yt, zh), (0, yt + .004, zh), (-.54, yt, zh), (-.620, 1.368, zh), (-.672, 1.300, zh), (-.728, 1.02, zh), (-.752, .84, zh), (-.752, s.floor + .01, zh)], r_, CG, seg=9, res=2, smooth_=True)
    with half():
        P = [(.615, 1.374, zh + .008), (.622, 1.374, .30), (.612, 1.360, s.zA(1.360) - .115)] + [(X_(s.zA(y), max(y, s.belt), .098), y, s.zA(y) - .092) for y in (1.30, 1.18, 1.05, .955, .925)]; tube(P, r_ * .95, CG, seg=8, res=2); a_ = P[-1]; y_ = max(a_[1], s.top(a_[0], a_[2]) + .004); lathe([(.034, 0), (.032, .006), (.020, .012)], (a_[0], y_ + .004, a_[2]), M('rubber', RUBBER), seg=12)
        q = [(.628, 1.366, zh - .010), (.655, 1.16, -.62), (.690, .905, -1.165)]; tube(q, r_ * .92, CG, seg=9, res=1, smooth_=False); lathe([(.001, .012), (.036, .010), (.038, 0)], (.690, .884, -1.170), CG, seg=12); [bolt((.690 + .028 * cos(t), .895, -1.170 + .028 * sin(t)), ST, .005) for t in (0, TAU / 3, 2 * TAU / 3)]; box((.085, .012, .085), (.752, s.floor + .022, zh), CG, r=.003); [bolt((.752 + i * .030, s.floor + .031, zh + j * .030), ST, .006) for i in (-1, 1) for j in (-1, 1)]
        for a, b_, n in ((v3([.619, 1.374, .02]), v3([.622, 1.374, .24]), 3), (v3(q[0]) + (v3(q[1]) - q[0]) * .45, v3(q[1]) + (v3(q[2]) - q[1]) * .12, 3)):       # foam with ties
            rod(a, b_, .029, FOAM, 10); d_ = unit(b_ - a); [lathe([(.0300, -.004), (.0305, 0), (.0300, .004)], lerp(a, b_, t), M('plastic', '#d8d2c2'), rot=(math.degrees(math.atan2(d_[2], d_[1])), 0, 0), seg=10) for t in (.12, .88)]
    tube([(x, yt + .003, zh) for x in span(-.30, .30, 6)], .029, FOAM, seg=10, res=1, smooth_=False)
    # an extinguisher in its clamp, the main switch, lamp, visors, a handle for the driver
    x, z = -.215, .735; lathe([(.001, 0), (.040, .002), (.046, .012), (.046, .215), (.036, .242), (.016, .252), (.015, .280), (.001, .282)], (x, s.floor + .007, z), M('matte', '#b03024'), seg=16); [lathe([(.0475, -.008), (.0485, 0), (.0475, .008)], (x, s.floor + e, z), ST, seg=16) for e in (.07, .19)]; box((.055, .20, .006), (x, s.floor + .13, z + .049), ST, r=.002); box((.05, .035, .002), (x, s.floor + .135, z - .0455), CREAM, r=0); box((.018, .02, .075), (x, s.floor + .305, z - .02), M('plastic', '#1c1d1f'), (12, 0, 0), r=.004); tube([(x + .01, s.floor + .29, z), (x + .045, s.floor + .27, z - .02), (x + .052, s.floor + .14, z - .015)], .005, M('rubber', RUBBER), seg=6)
    visors(s, M('leather', '#4a4e50'), card='#d8cfae'); lz = -.46; dome((0, b(lz) - .046, lz), square=True, rim=M('plastic', '#2b2d2f'))
    # doors: black frames, a board with a pressed red field, a strap to pull, a loudspeaker
    for sl, d in (('doorL', dF), ('doorBL', dB)):
        L_ = Leaf(s, sl, frame=M('plastic', DK), capping=M('plastic', '#33373a')); L_.calm = None; za, zb = d['z0'], d['z1']; front = sl == 'doorL'; hy = L_.hy
        with at(sl):
            flap_handle(s, za + .115, hy + .082); stripe(za + .007, zb - .007)
            band(s, za + .0075, zb - .0075, s.sill + .004, .449, M('plastic', '#1d1f21')); sweep([(s.hw(z, .462) + .001, .456, z) for z in span(max(za + .008, A1 + .47), min(zb - .008, A0 - .47), 5)], [(-.004, -.007), (.004, -.005), (.005, 0), (.004, .005), (-.004, .007)], REDM)
            if front: cladding(s, af, .020, CL, BLK, zhi=dF['z1'] - .006, n=8)
            else: cladding(s, ab, .020, CL, BLK, zlo=dB['z0'] + .006, n=8)
            if front:                                                    # the number on its round
                zc_, yc_ = .455, .690; rr = .118; skin(lambda u, v: (lambda y, z: [s.hw(z, y) + .0056, y, z])(yc_ + rr * v * sin(u * TAU), zc_ + rr * v * cos(u * TAU)), 22, [.01, .55, 1], (1, 0, 0), CREAM); tube([(lambda y, z: (s.hw(z, y) + .0050, y, z))(yc_ + rr * sin(t), zc_ + rr * cos(t)) for t in span(0, TAU, 22)[:-1]], .0028, M('matte', DK), seg=4, res=1, closed=True); words('8', .185, (s.hw(zc_, yc_) + .0105, yc_, zc_), M('matte', DK), .0024, rot=(0, 90, 0), bold=.004)
            L_.board(M('leather', '#34383b')); lo = L_.low(L_.zm); FAB = M('cloth', RED)
            L_.pad(za + .034, zb - .034, hy + .038, s.belt - .066, M('leather', '#4a4f52'), puff=.006)
            L_.pad(za + .034, zb - .034, lambda z: max(hy - .200, L_.low(z) + .10), hy + .026, FAB, puff=.012, nu=sorted({0, .025, .06, .94, .975, 1, *span(.06, .94, 6)}), nv=[0, .08, .5, .92, 1])
            stitches([(L_.inn(z, hy + .032, .0575), hy + .032, z) for z in span(za + .040, zb - .040, 4)], M('plastic', PALE)); L_.pad(za + .02, zb - .02, lambda z: L_.low(z) + .004, lambda z: L_.low(z) + .078, M('carpet', '#4a4d50'), o=.0612, puff=.004, nu=[(z - za - .02) / (zb - za - .04) for z in s.cols(za + .02, zb - .02, .22)], nv=[0, .5, 1])
            L_.arm(M('leather', '#2b2e30'), L_.zm - .20, L_.zm + .13, hy - .072, deep=.056); L_.rose(); L_.lever(za + .150, hy + .066, mat=M('metal', '#b9b6ac')); L_.speaker(zb - .165 if front else za + .19, max(hy - .150, L_.low(zb - .165) + .07) if front else hy - .165, .056 if front else .050, rim=REDM, o=.0715)
            tube([(L_.inn(z, hy + .003, .070) - .022 * (1 - abs(2 * t - 1) ** 3), hy + .003, z) for t in span(0, 1, 8) for z in (lerp(L_.zm + .16, L_.zm + .30, t),)], .0075, M('leather', '#1d1e20'), seg=6, res=1) if False else None
    # bonnet: a raised middle in dull black against the glare, slots, pins on wires
    hump = lambda q, w: .034 * (1 - smooth(.29, .345, abs(q))) * smooth(-.01, .12, w) * (1 - .55 * w) + .010 * math.exp(-((abs(q) - .76) / .035) ** 2); lid(s, 'hood', ribs=False, liner='#6d6a64', crease=hump); underlid(s, 'hood', '#33363a', '#6d6a64', crease=hump)
    with at('hood'):
        F0 = s.F; Z = lambda w_: lerp(F0['z0'] + .005, F0['z1'] - .005, w_); Wd = lambda z: s.hx(z) - .006; hu = lambda q, w, o=0.: (lambda z: v3([q * Wd(z), s.top(q * Wd(z), z) + .002 + hump(q, w) + o, z]))(Z(w))
        sheet(lambda u, v: hu((1 - 2 * u) * lerp(.265, .25, v), lerp(.03, .97, v), .0068), [0, .12, .3, .5, .7, .88, 1], 16, (0, 1, 0), M('matte', '#1f2123'), r=.0008, deep=.002)
        for i in range(-3, 4): p = hu(i * .058, .07, .0078); box((.026, .004, .012), p, M('matte', '#0a0a0a'), r=0)
        pass
        zs_ = Z(.86); sheet(lambda u, v: (lambda q, w: hu(q * .17, w, -.004 + .050 * (1 - v ** 1.5) * (1 - abs(q) ** 5) ** .5))(1 - 2 * u, lerp(.80, .42, v)), [0, .01, .04, .12, .3, .5, .7, .88, .96, .99, 1], [0, .05, .2, .4, .6, .8, 1], (0, 1, 0), M('matte', '#1f2123'), r=.003, deep=.008); skin(lambda u, v: (lambda q: hu(q * .163, .775, -.002 + v * .044 * (1 - abs(q) ** 5) ** .5))(1 - 2 * u), 10, 2, (0, 0, 1), M('matte', '#070707')); [box((.006, .038, .04), hu(e, .785, .016), BLK, r=0) for e in (-.08, 0, .08)]      # a scoop that breathes
        with half():
            for i in range(5): w = .26 + i * .095; p = hu(.56, w, .006); box((.17, .011, .034), p, M('plastic', '#1b1c1e'), (-16, 0, 0), r=.004); box((.150, .003, .016), p + v3([0, .0015, -.021]), M('matte', '#070707'), r=0)
            p = hu(.80, .90); lathe([(.001, .012), (.010, .011), (.012, .004), (.026, .003), (.028, 0)], p, M('metal', '#c9c2b0'), 'y', seg=16); rod(p + v3([-.018, .014, 0]), p + v3([.018, .014, 0]), .0028, ST, 6); tube([p + v3([.018, .014, 0]), p + v3([.030, .006, -.030]), p + v3([.010, .004, -.070]), p + v3([-.030, .005, -.080])], .0016, ST, seg=4, res=3)
    bay(s)
    # tailgate
    TW = (.610, .568, s.belt + .058, 1.335); f, L, uv2 = hatch(s, R, y0 + .004, 1.396, lambda y: W(y) - .003, TW, .05, creases=lambda x, y: .017 * smooth(.768, .754, y) * (1 - smooth(.585, .61, abs(x))) * smooth(.606, .620, y), rows=(.606, .620, .754, .768), xs=(.79, .82, .855)); 
    with at('trunk'): bead(f, L, (0, .15, -1), CH)
    with at('trunk'):
        sheet(lambda u, v: E((1 - 2 * u) * .672, lerp(.790, .900, v), .004), [0, .02, .1, .5, .9, .98, 1], [0, .06, .5, .94, 1], (0, 0, -1), M('plastic', '#191a1c'), r=.004, deep=.012); [sweep([E(x, y, .0045) for x in span(-.655, .655, 6)], [(-.002, -.0035), (.003, -.002), (.003, .002), (-.002, .0035)], M('plastic', '#2f3234'), out=(0, 0, -1)) for y in (.803, .819, .871, .887)]
        words('NETTLE', .036, E(.44, .845, .0055), M('metal', '#dcd8cc'), .0014, rot=(0, 180, 0), bold=.0008, space=1.3); words('4 x 4', .030, E(-.47, .845, .0055), REDM, .0014, rot=(0, 180, 0), bold=.0008)
        zz = R.x(0, .845)[2]; pad((.24, .040, .030), (0, .846, zz - .014), BLK, r=.35, n=3); box((.17, .012, .012), (0, .832, zz - .029), M('plastic', '#0f0f10'), r=.003); lathe([(.001, .010), (.011, .009), (.014, .003), (.014, -.004)], (.165, .845, zz - .006), ST, '-z', seg=14); struts(s, W, 1.38, R.x(.6, 1.2)[2] + .052, .93)
        cyl(.016, .034, (0, .962, R.x(0, .962)[2] - .006), M('plastic', '#1c1d1f'), 'z', seg=12); rod((0, .962, R.x(0, .96)[2] - .022), (.17, .984, R.x(.17, .98)[2] - .026), .005, M('part', '#1c1d1f'), 6); rod((.02, .990, R.x(0, .985)[2] - .014), (.33, .990, R.x(.33, .985)[2] - .014), .0042, M('rubber', RUBBER), 5); box((.012, .012, .016), (.17, .986, R.x(.17, .98)[2] - .021), BLK, r=.002)      # the wiper
        for k in (1, -1): sweep([E(k * TW[0] * .93 * .98, y, -.010) for y in (1.0, 1.29)], round_rect(.001, .001, .0004, 1), M('part', '#7a4a34'), out=(0, 0, -1)) if False else None
        sheet(lambda u, v: (lambda x, y: [x, y, R.x(x, y)[2] + .044 + .010 * smooth(0, .1, u) * smooth(1, .9, u) * smooth(0, .15, v) * smooth(1, .85, v)])((1 - 2 * u) * .62, lerp(.610, .855, v)), [0, .05, .1, .5, .9, .95, 1], [0, .08, .16, .84, .92, 1], (0, 0, 1), M('plastic', '#3f4447'), r=.004, deep=.010); box((.14, .020, .018), (0, .70, R.x(0, .7)[2] + .062), BLK, r=.005)      # lining and a pull
        with half(): k = 1; p = E(k * .54, 1.388, -.006); box((.075, .024, .050), p, BLK, r=.004)
        with half(): k = 1; cyl(.014, .012, E(k * .62, .640, -.040), M('rubber', RUBBER), 'z', seg=10)
    # bumpers: deep dark mouldings; lamps, a mouth for air and hooks in front, a plate of aluminium under it
    for q in ('bumperF', 'bumperB'):
        w_, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; hi = .045 if e > 0 else .040; O = (0, 0, e); sec = [(-.02, -.112), (.030, -.110), (.052, -.080), (.056, -.050), (.046, -.036), (.046, -.012), (.060, 0), (.058, .022), (.044, hi), (.0, hi + .002)]
        B_ = bar(s, q, sec, BLK, wrap=.20, power=9, w=1.80); fz = lambda x, v: v3(B_((x / .90 + 1) / 2, v))
        with at(q):
            with half(): box((.05, .05, .18), (w_ * .27, y, z - e * .040), M('part', IRON), r=.004); box((.09, .075, .012), (w_ * .27, y, z - e * .125), M('part', IRON), r=.003); [bolt((w_ * .27 + a, y + b_, z - e * .117), ST, .007, 'z') for a in (-.03, .03) for b_ in (-.02, .02)]
            sweep([fz(x, 6.5 / 9) + v3([0, .002, e * .004]) for x in [t * .845 for t in (-1, -.98, -.96, -.93, -.9, -.85, -.8, -.65, -.5, -.25, 0, .25, .5, .65, .8, .85, .9, .93, .96, .98, 1)]], round_rect(.004, .010, .0015, 1), REDM, out=O)                                    # the red line goes on in the bumper
            if e > 0:
                sweep([(a, y - .062 + b_, fz(a, 2.6 / 9)[2] + .001) for a, b_ in round_rect(.62, .044, .012, 3)], BEAD(.003, .004), M('plastic', '#35383a'), out=O, closed=True); [box((.040, .030, .006), (i * .052, y - .062, fz(i * .052, 2.6 / 9)[2] + .0005), M('matte', '#070707'), r=.004) for i in range(-5, 6)]
                with half():
                    p = fz(.56, 2.3 / 9); ring(.030, .0095, (.52, y - .075, z + .070), M('matte', RED), 'z', seg=20, n=8); box((.026, .034, .040), (.52, y - .042, z + .052), M('matte', RED), r=.004)
                    p = fz(.70, 4 / 9); pad((.125, .040, .020), p + v3([0, 0, .004]), M('plastic', '#c9822c'), (0, 9, 0), r=.25, n=2); [box((.0025, .034, .004), p + v3([i * .017, 0, .0145 - i * .0027]), M('plastic', '#a5661f'), r=0) for i in range(-3, 4)]
                sheet(lambda u, v: [(1 - 2 * u) * lerp(.46, .40, v), lerp(y - .122, .228, v ** 1.3), lerp(z + .030, z - .43, v)], [0, .03, .2, .4, .6, .8, .97, 1], [0, .04, .3, .6, .96, 1], (0, -1, .5), M('metal', '#b9bab5'), r=.004, deep=.012, back=M('metal', '#8d8e8a'))
                for i in range(-3, 4): t = .55; box((.045, .003, .050), (i * .095, lerp(y - .122, .228, t ** 1.3) - .0025, lerp(z + .026, z - .43, t)), M('matte', '#141414'), (-14, 0, 0), r=.001)
                with half(): k = 1; [bolt((k * .40, lerp(y - .122, .228, t ** 1.3) - .004, lerp(z + .026, z - .43, t)), ST, .008) for t in (.12, .85)]
            else:
                with half(): p = fz(.62, 4.2 / 9); pad((.15, .040, .010), p + v3([0, 0, -.003]), M('plastic', '#7c211b'), (0, 4, 0), r=.25, n=2); box((.036, .030, .010), (.30, y - .060, fz(.30, 2.4 / 9)[2] - .001), M('matte', '#0c0c0b'), r=.003)
                ring(.030, .0095, (-.40, y - .078, z - .062), M('matte', RED), 'z', seg=20, n=8); box((.026, .036, .040), (-.40, y - .046, z - .046), M('matte', RED), r=.004)
    headlamp(s, 'lampL', .088, rim=M('metal', CHROME)); mirror(s, 'box', DK)
    with at('mirror'): x, y, z = s.S['mirror']['at']; box((.130, .010, .004), (x + .015, y - .040, z + .0335), REDM, r=.001)
    # the seats: high buckets with holes for the belts, four straps and their lock
    C = Chair(s, w=.470, rest=.76, lean=12); SH = M('leather', '#3a3e41'); INS = M('cloth', RED); tb = curve([(-1, .80), (-.72, .93), (-.30, 1.0), (.22, 1.0), (.50, .90), (.66, .66), (.80, .60), (1, .56)])
    with at('seatL'): C.cushion(SH, INS, taper=curve([(-1, .66), (-.75, .80), (-.40, .94), (.1, 1.), (1, .98)]), pleats=5, bolster=.075, rise=.040, across=(.60,)); C.back(SH, INS, taper=tb, w=.462, wrap=.030, pleats=5, bolster=.080, rise=.030, across=(.20, .33), prof=[(.020, -.98), (.052, -.93), (.066, -.60), (.060, -.1), (.050, .40), (.046, .60), (.054, .74), (.052, .88), (.030, .98), (0, 1), (-.026, .97), (-.046, .84), (-.052, .55), (-.058, .1), (-.056, -.5), (-.050, -.92), (-.030, -.98)], q0=.09, q1=.395)
    with at('seatL'):
        C.piping(M('leather', '#1f2224'), r2=(.10, .30)); C.shell(M('plastic', '#26292b'), -.86, .52, bulge=.010, net=M('cloth', '#4a4f52')); C.runners(dx=.27, knob=M('plastic', RED)); BT = M('cloth', '#bdb292'); BK = M('metal', '#c9c6bc')
        for e in (1, -1):
            q = e * .066 / (C.W / 2); pts = [v3(C.f2(q / C.T2(h), v)) + C.fw * .0065 for v, h in ((.36, .60), (.31, .42), (.25, .10), (.19, -.22), (.13, -.52), (.085, -.75))]; pts += [v3(C.f1(q * .7, .43)) + C.up * .012, v3(C.f1(q * .45, .52)) + C.up * .009]; sweep(pts, round_rect(.0035, .040, .001, 1), BT, out=lambda i, p: C.fw * (1 if i < 6 else 0) + C.up * (0 if i < 5 else 1)); box((.046, .030, .007), pts[2] + C.fw * .003, BK, (-12, 0, 0), r=.002); p = C.on2(e * .066, C.R * .60, .050); pad((.060, .026, .014), p + C.fw * -.002, M('plastic', '#17181a'), (-12, 0, 0), r=.4, n=2)
            side_ = [v3(C.f1(e * .74, .40)) + C.up * .010, v3(C.f1(e * .55, .45)) + C.up * .010, v3(C.f1(e * .16, .52)) + C.up * .010]; sweep(side_, round_rect(.0035, .040, .001, 1), BT, out=lambda i, p: C.up)
        p = v3(C.f1(0, .52)) + C.up * .014; lathe([(.001, .012), (.018, .011), (.026, .004), (.027, -.008)], p, BK, seg=16); box((.034, .004, .010), p + C.up * .012, M('plastic', RED), (-4, 30, 0), r=.001)


if __name__ == '__main__': run()
