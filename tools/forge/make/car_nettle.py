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
        for o, d, a in ((sin(PI / 4) - 1, 1 - cos(PI / 4), PI / 4), (0, 1, PI / 2), (0, dp / r, PI / 2)):
            A.append(np.array([P[i] + e * r * g_ * o - N[i] * r * d for i, (e, g_) in zip(ix, R)])); B.append(np.array([unit(N[i] * cos(a) + e * sin(a)) for i, (e, g_) in zip(ix, R)])); UVs += [UV[i] for i in ix]; cur = list(range(top, top + m)); top += m
            for j in range(m): I += quad(prev[j], cur[j], cur[(j + 1) % m], prev[(j + 1) % m])
            prev = cur
    _raw_(np.concatenate(A), np.concatenate(B), I, mat, UVs)
    if back is not None: _raw_(P0 - N * (deep - .001), -N, [i for t in T for i in (t[0], t[2], t[1])], back)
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
    for i in range(-2, 3): q = i * r * .3; e = math.sqrt(max(0, (r * .88) ** 2 - q * q)); rod((x + q, y - e, z + .0375), (x + q, y + e, z + .0375), .0012, M('glass', '#e6efec', 'lens'), 4)
def cant(s, col):
    """the inside of the roof edge, between its lining and the gutter"""
    with half(): sheet(lambda u, v: (lambda a, b: lerp(a, b, v))(v3(s.roof(.94, u)) * [1, 0, 1] + v3([0, min(s.roof(.94, u)[1], s.H - .022) - .030, 0]), v3([s.roof(1, u)[0] - .006, s.yg - .008, s.roof(1, u)[2]])), 14, [0, .5, 1], (-1, -1, 0), M('plastic', col), r=.002, deep=.006)
def surround(s, col):
    """inside, round the windscreen: closes the way from its rubber to the lining of the roof and to the pillars"""
    lo, hi, d = edges(s, 'windscreen'); m = M('plastic', col); top = lambda q: (lambda p: v3([p[0], min(p[1], s.H - .022) - .028, p[2]]))(s.roof(q * .965, .965)); sheet(lambda u, v: (lambda q: lerp(hi(q) + v3([0, .006, -.012]), top(q), v))(u * 2 - 1), 12, 1, (0, -1, -.4), m, r=.002, deep=.006)
    with half():
        y0, y1 = s.ft(s.zc) + .01, s.yg; sheet(lambda u, v: (lambda y: lerp(lerp(lo(1.), hi(1.), v) + v3([-.012, 0, -.012]), v3([s.up(s.zA(y), max(y, s.belt)) - .022, y + .010 * v, s.zA(y) - .040]), u))(lerp(y0, y1, v)), 1, 5, (-.4, 0, -1), m, r=.002, deep=.006)
def bowl(s, r, col='#d9d5c6'):
    """a pale reflector in a lamp of the library"""
    x, y, z = s.S['lampL']['at']
    with at('lampL'): lathe([(r * .85, .0235), (r * .7, -.008), (r * .4, -.030), (.001, -.036)], (x, y, z), M('matte', col), 'z', seg=20)
ACROSS = [(q + 1) / 2 for q in (-1, -.995, -.975, -.93, -.84, -.68, -.45, -.2, 0, .2, .45, .68, .84, .93, .975, .995, 1)]


def hatch(s, R, y0, y1, w, win, rwin=.05, liner='#2f3234', creases=None, mat=None):
    """the tailgate as a whole: a pressed sheet with its window, frame inside, struts. w(y): half width. win: half width below, above, y below, above"""
    dz = creases or (lambda x, y: 0); f = lambda u, v: (lambda p: [p[0], p[1], p[2] - dz(p[0], p[1])])((lambda y: R.x((1 - 2 * u) * w(y), y))(lerp(y0, y1, v))); uv = lambda x, y: ((1 - x / w(y)) / 2, (y - y0) / (y1 - y0)); a, b, c, d = win; L = [uv(*p) for p in rounded([(a, c), (b, d), (-b, d), (-a, c)], rwin)]; ys = sorted({y0, y1, y0 + .01, y1 - .01, s.belt - .06, s.belt - .02, *np.linspace(y0 + .05, s.belt - .08, 6), *np.linspace(c + .06, d, 4)})
    with at('trunk'):
        pressed(f, [(1 - q) / 2 for q in (1, .985, .95, .88, .75, .5, .25, 0, -.25, -.5, -.75, -.88, -.95, -.985, -1)], [(y - y0) / (y1 - y0) for y in ys], (0, .1, -1), M('paint', '#ffffff', 'trunk'), holes=[L], deep=.034, lip=.020, back=M('plastic', liner)); seal(f, L, .012, out=(0, .15, -1)); pane(f, L, 'window', .012, out=(0, .15, -1), n=6); return f, L, uv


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
        sheet(cor, [0, .15, .35, .55, .72, .86, .95, 1], [(y - y0 + .004) / (y1 + .024 - y0) for y in (y0 - .004, y0 + .02, .70, *[s.ys(s.zr) + t * s.drop for t in (-.3, 0, .25, .45, .62, .76, .88, .97)], s.ft(s.zr) + .013, s.ft(s.zr) + .05, 1.12, y1 - .1, y1 + .02)], (.3, 0, -1), T, r=.003, deep=.03, back=M('plastic', back))
        sweep([(w(y) + .012, y, R.x(w(y), y)[2] + .040) for y in span(y0 - .01, y1 + .01, 6)], round_rect(.05, .045, .008, 1), PAINT(.92)); sweep([(w(y) - .008, y, R.x(w(y) - .01, y)[2] + .046) for y in span(y0, y1 - .01, 6)], round_rect(.014, .016, .005, 2), M('rubber', RUBBER))
    def head(u, v): a = 1 - 2 * u; p = v3(s.roof(a, 0)); b = v3(R.x(p[0], min(y1 + .002, p[1] - .002))); b[1] = min(y1 + .004, p[1] - .001); return lerp(b, p + v3([0, -.002, -.004]), v)
    sheet(head, ACROSS, 2, (0, .2, -1), PAINT(), r=.004, deep=.03, back=M('plastic', back)); sweep([(x, y1 + .012, R.x(x, y1)[2] + .045) for x in span(-w(y1), w(y1), 8)], round_rect(.045, .04, .008, 1), PAINT(.92)); sheet(lambda u, v: [(1 - 2 * u) * (w(y0) - .01), y0 - .010, R.x((1 - 2 * u) * (w(y0) - .02), y0)[2] + .012 + v * .09], 6, 1, (0, 1, 0), M('part', '#6d655a'), deep=.02)
    cyl(.02, .05, (0, y0 + .004, R.x(0, y0)[2] + .05), M('metal', STEEL), seg=10)


def struts(s, w, y1, z, y0):
    for k in (1, -1): rod((k * (w(y1) - .045), y1 - .10, z), (k * (w(.9) - .070), lerp(y1, y0, .52), z - .012), .009, M('part', '#24262a'), 8); rod((k * (w(.9) - .070), lerp(y1, y0, .50), z - .012), (k * (w(.9) - .050), y0, z - .022), .005, M('metal', STEEL), 6)


# ------------------------------------------------------------------ the car
@car
def nettle():
    """a rally hatchback, about 1983: flat sheets with hard folds, wide bolted arches, four round eyes in a black mask, a wing"""
    ENDZ = -1.872; s = Form('nettle', zr=ENDZ, corner=.055, round=.45, flare=0, roll=3.2, drop=.042, tuckIn=.045, barrel=.026, swage=[(.795, .009, .05), (.455, .008, .07)], np=5, nm=2.2, nose=[[0, 1], [.030, .97], [.060, .86], [.068, .62], [.062, .30], [.030, 0]], gutter=.112, roofE=.80, roofP=5, roofQ=2.4, bowF=.035, bowR=.018, roofR=.0, bowG=.075, tail=[[.02, 1], [.02, 0]])
    c = s.c; H = s.H; dF, dB = s.doors['L']; DK = '#26282a'; BLK = M('plastic', DK); RED = '#b8402a'; af, ab = s.arches; PALE = '#f0e8d6'
    R = Rear(s, [(.28, ENDZ), (.92, ENDZ), (1.40, ENDZ + .062), (1.48, ENDZ + .072)], [(.28, .018), (.55, .026), (.85, .030), (1.4, .026)], 5, 2.2)
    ends(s, nose=False, tail=False); valance(s, 1, '#1f2022'); valance(s, -1, '#1f2022'); roofpanel(s, liner='#5a5e60', gutter=M('plastic', DK)); underside(s); wipers(s, col='#1c1d1f'); screen(s, 'windscreen', chrome=False, seal=.017); cant(s, '#4a4d4f'); surround(s, '#2b2d2f')
    cabin(s, back=ENDZ + .03, wall=False, carpet='#26282a', dashY=.90, radio=False)
    CL = [(-.010, -.90), (-.013, .55), (-.010, .86), (.002, 1.), (.030, 1.), (.052, .95), (.064, .80), (.072, .15), (.073, -.10)]
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf, low=.315); flank(s, 'quarterL', s.zr, dB['z0'], back='#34373a', low=.315)
        for a in s.arches: arch(s, a, lip=0, lining='#1d1c1c')
        cladding(s, af, .052, CL, BLK, zlo=dF['z1'] + .004); cladding(s, ab, .052, CL, BLK, zhi=dB['z0'] - .004)
        for a, l in ((af, (.2, .75, 1.3, 1.85)), (ab, (1.0, 1.45, 2.1, 2.75))):                                    # the screws of the arches
            for t in l: q = a[2] + .034; z, y = a[0] + cos(t) * q, a[1] + sin(t) * q; cyl(.0075, .007, (s.hw(z, y) + .054, y, z), M('metal', '#8d877c'), 'x', seg=6)
        kick(s, af, s.zc + .04, M('matte', '#26282a')); kick(s, ab, s.zr, M('matte', '#2b2d2f'), -1)
        rocker(s, ab[0] + ab[2] - .03, af[0] - af[2] + .03, BLK); pillarA(s, y0=s.ft(s.zc) - .02)
        f = c['fillers']['fuel']; fx, fy, fz = f['at']; p = v3([s.hw(fz, fy), fy, fz]); lathe([(.074, -.02), (.070, .030), (.062, .040), (.052, .036), (.050, .026)], (p[0] - .010, fy, fz), BLK, rot=(0, 0, -90 + 16), seg=22)       # the filler stands in a moulded cup
        quarter_window(s, dB['z0'] - .004, R, s.ft(-1.4) - .02, [(-1.665, s.belt + .055), (-1.625, s.yg - .055), (-1.01, s.yg - .055), (-1.01, s.belt + .055)], .045)
        jamb(s, (dF['z0'] + dB['z1']) / 2); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05); z = (dF['z0'] + dB['z1']) / 2; sweep([(s.up(z, y) - .050, y, z) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .060, .010, 2), BLK)
        for a in (af, ab):                                                                                         # mud flaps on their irons
            z = a[0] - a[2] - .004; sheet(lambda u, v: [.67 + .235 * u, .335 - .175 * v, z - .012 - .035 * v * v], 1, [0, .5, 1], (0, 0, 1), M('rubber', RED), r=.003, deep=.006, back=M('rubber', RED)); box((.21, .022, .010), (.785, .325, z - .010), M('part', IRON), r=.002)
        for k in (.70, .80): bolt((k + .03, .325, af[0] - af[2] + .004), M('metal', STEEL), .007, 'z')
    # the face: a black mask from corner to corner, bars, two lamps of its own, the sockets of the other two
    uv = lambda x, y: noseuv(s, x, y); my0, my1 = .572, .788; hole = [uv(*p) for p in rounded([(-.722, my0 + .012), (.722, my0 + .012), (.716, my1 - .006), (.40, my1), (-.40, my1), (-.716, my1 - .006)], .045)]; low = [uv(*p) for p in rounded([(-.50, .345), (.50, .345), (.52, .470), (-.52, .470)], .03)]
    N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); nf = lambda u, v: s.nose(u * 2 - 1, v)
    pressed(nf, ACROSS, [0, .03, .15, .30, .45, .52, .62, .75, .84, .90, .95, .98, 1], (0, .3, 1), M('paint', '#ffffff', 'nose'), holes=[hole, low], deep=.016, lip=.050, back=M('matte', PRIMER))
    skin(lambda u, v: N((u * 2 - 1) * .735, lerp(my0 - .004, my1 + .004, v), -.046), 16, 2, (0, 0, 1), M('matte', '#141414')); skin(lambda u, v: N((u * 2 - 1) * .53, lerp(.335, .48, v), -.044), 6, 1, (0, 0, 1), M('matte', '#0c0c0b')); L = [v3(nf(*p)) for p in hole]; sweep(L, [(-.006, -.010), (.005, -.008), (.007, 0), (.005, .008), (-.006, .008)], BLK, out=(0, 0, 1), closed=True, sharp=60)
    for i in range(6): y = lerp(my0 + .034, my1 - .034, i / 5); sweep([N(x, y, -.026) for x in span(-.50, .50, 12)], round_rect(.030, .0075, .003, 1), BLK, out=(0, 0, 1))
    for x in (-.18, 0, .18): sweep([N(x, y, -.034) for y in (my0 + .01, my1 - .01)], round_rect(.02, .010, .003, 1), M('plastic', '#1b1c1e'), out=(0, 0, 1))
    for x in span(-.42, .42, 6): box((.012, .13, .02), N(x, .405, -.030), M('plastic', '#1b1c1e'), r=.003)
    for k in (1, -1): spot(k * .375, .678, s.zf + .062, .070)
    with half():
        x, y, z = s.S['lampL']['at']; lathe([(.112, z * 0 - .075), (.110, -.012), (.104, -.002), (.098, -.006), (.096, -.06)], (x, y, z), BLK, 'z', seg=24, smooth_=60); bolt(N(.655, .60, -.036), M('metal', STEEL), .006, 'z')
        box((.05, .075, .012), (.655, .528, N(.655, .528)[2] - .002), M('plastic', '#c98a34'), (0, 25, 0), r=.005)                                                                     # side lights under the mask
    x = .21; pl = N(x, .70, -.006); box((.105, .026, .006), pl, M('metal', '#d8d3c6'), r=.003); box((.030, .020, .004), pl + v3([-.034, 0, .003]), M('matte', RED), r=.001)                                                   # a small badge off the middle
    # the back
    y0 = .57; W = curve([(.57, .715), (.84, .708), (.95, .672), (1.40, .624)]); hatch_body(s, R, y0, W, '#34373a', .325)
    with half(): corner_lamp(.778, .795, ENDZ + .012, .080, .215, .086, BLK, [(.30, '#8a4a1c', None, None), (.40, '#7c211b', 'tail', '#ff3b26'), (.30, '#8a2a20', 'stop', '#ff7a5a')])
    number_plate(s, 'NETTLE', y=.525, w=.30, lift=.042)
    # boot: a cover level with the waist, a wall behind the seats, floor and strap
    sheet(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(ENDZ + .055, -1.075, v), .85) - .055), .885 - .012 * (1 - v), lerp(ENDZ + .055, -1.075, v)], [0, .03, .5, .97, 1], [0, .03, .5, .97, 1], (0, 1, 0), M('matte', '#2f3234'), deep=.022, back=M('matte', '#232527'))
    for z in (-1.30, -1.50, -1.70): sweep([(x, .886 - .012 * (-1.075 - z) / .74, z) for x in (-.66, .66)], round_rect(.006, .02, .002, 1), M('matte', '#3f4346'), out=(0, 1, 0))
    for d, m in ((1, M('matte', '#2f3234')), (-1, M('matte', '#2b2d2f'))): skin(lambda u, v, d=d: [(1 - 2 * u) * (s.hw(-1.07, .6) - .03), lerp(s.floor, .885, v), -1.07 + d * .008], 2, 2, (0, 0, d), m)
    # the roof: a scoop, the wing on three feet, an aerial
    b = lambda z: s.roof(0, clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))[1]
    zf = .24; sheet(lambda u, v: (lambda q, z: [q * .175 * (1 - .10 * v), b(z) - .006 + (.062 * (1 - v ** 1.6)) * (1 - abs(q) ** 4) ** .5, z])(1 - 2 * u, lerp(zf, zf - .30, v)), [0, .01, .05, .14, .3, .5, .7, .86, .95, .99, 1], [0, .04, .2, .4, .6, .8, 1], (0, 1, 0), BLK, r=.004, deep=.008); skin(lambda u, v: (lambda q: [q * .165, b(zf) - .004 + v * .054 * (1 - abs(q) ** 4) ** .5, zf - .030])(1 - 2 * u), 10, 2, (0, 0, 1), M('matte', '#0c0c0b')); box((.006, .046, .05), (0, b(zf) + .02, zf - .02), BLK, r=.002)
    wz = -1.775; W0 = lambda v: (np.interp(v, [0, .12, .3, .5, .62, .8, 1], [.115, .118, .05, -.06, -.125, -.06, .115]), np.interp(v, [0, .12, .3, .5, .62, .8, 1], [-.004, .010, .026, .030, .040, .008, -.004]))
    sheet(lambda u, v: (lambda q, p: [q * .66, H + .058 + p[1] - .022 * q * q, wz + p[0] * (1 - .12 * q ** 4) + .02 * q * q])(1 - 2 * u, W0(v)), [0, .02, .1, .3, .5, .7, .9, .98, 1], [0, .12, .3, .5, .62, .8, 1], lambda p: (0, p[1] - H - .058, 0), BLK, r=.003, deep=.004)
    for k in (1, -1): box((.012, .070, .20), (k * .663, H + .040, wz + .012), BLK, (0, 0, k * 4), r=.005, seg=2); box((.020, .060, .10), (k * .40, H + .024, wz + .02), BLK, (-6, 0, 0), r=.005)
    tube([(-.42, b(.44), .44), (-.42, b(.44) + .03, .435), (-.42, H + .34, .18)], .0028, M('part', '#1c1d1f'), seg=5, res=2); cyl(.014, .022, (-.42, b(.44) + .008, .44), M('rubber', RUBBER), seg=10)
    # inside: a row of switches, a grab bar, an extinguisher at the passenger's feet
    for i in range(5): z = s.zc - .270; x = -.10 - i * .035; box((.024, .034, .008), (x, .790, z), M('plastic', '#1b1c1e'), (-6, 0, 0), r=.002); box((.007, .020, .012), (x, .794, z - .008), M('metal' if i else 'plastic', '#c9c2b0' if i else RED), (18 if i % 2 else -18, 0, 0), r=.002)
    tube([(-.36, .845, s.zc - .262), (-.36, .845, s.zc - .305), (-.64, .845, s.zc - .305), (-.64, .845, s.zc - .262)], .009, M('rubber', '#1b1b1c'), seg=8, res=3); lathe([(.001, 0), (.040, .002), (.046, .012), (.046, .235), (.036, .262), (.016, .272), (.015, .300), (.001, .302)], (-.24, s.floor + .02, .82), M('matte', '#a83224'), rot=(0, 0, 0), seg=16); box((.10, .018, .018), (-.24, s.floor + .20, .82), M('metal', STEEL), r=.004); box((.018, .02, .075), (-.24, s.floor + .325, .80), M('plastic', '#1c1d1f'), (12, 0, 0), r=.004)
    for z, x in ((-.02, 0), ): lathe([(.001, -.022), (.045, -.020), (.055, -.006), (.056, 0)], (x, b(z) - .040, z), M('plastic', '#e8e0cc'), 'y', seg=16)
    # doors with the two stripes
    for sl, d in (('doorL', dF), ('doorBL', dB)):
        door(s, sl, vent=False, handle='flap', chrome=False)
        with at(sl):
            for y, h, m in ((.565, .052, M('matte', PALE)), (.518, .020, M('matte', DK))):
                lo = max(d['z0'] + .007, ab[0] + math.sqrt((ab[2] + .078) ** 2 - (y - ab[1]) ** 2)); hi = min(d['z1'] - .007, af[0] - math.sqrt((af[2] + .078) ** 2 - (y - af[1]) ** 2)); zs = s.cols(lo, hi, .1); sheet(lambda u, v: (lambda z: [s.hw(z, y + v * h) + .0028, y + v * h, z])(lerp(lo, hi, u)), [(z - lo) / (hi - lo) for z in zs], 2, (1, 0, 0), m, r=.0012, deep=.003)
            if sl == 'doorL': cladding(s, af, .052, CL, BLK, zhi=dF['z1'] - .006, n=8)
            else: cladding(s, ab, .052, CL, BLK, zlo=dB['z0'] + .006, n=8)
    # bonnet: a flat hump, two rows of slots, pins with wires
    lid(s, 'hood', liner='#6d6a64', crease=lambda q, w: .016 * (1 - smooth(.30, .40, abs(q))) * smooth(0, .12, w + .06) * (1 - .35 * w) + .005 * math.exp(-((abs(q) - .74) / .05) ** 2))
    with at('hood', half=True):
        F0 = s.F; Z = lambda w_: lerp(F0['z0'], F0['z1'], w_)
        for i in range(5): z = Z(.30 + i * .085); x = .40; y = s.top(x, z); box((.17, .009, .028), (x, y + .002, z), M('plastic', '#1b1c1e'), (-14, 0, 0), r=.003); skin(lambda u, v, z=z, x=x: [x + (u - .5) * .165, s.top(x, z) + .0035, z - .008 + v * .04], 1, 1, (0, 1, 0), M('matte', '#0c0c0b'))
        x, z = .56, Z(.90); y = s.top(x, z) + .004; lathe([(.001, .010), (.010, .009), (.026, .003), (.028, 0)], (x, y, z), M('metal', '#c9c2b0'), 'y', seg=16); rod((x - .018, y + .012, z), (x + .018, y + .012, z), .0028, M('metal', STEEL), 6)
    # tailgate
    TW = (.610, .568, s.belt + .058, 1.335); f, L, uv2 = hatch(s, R, y0 + .004, 1.396, lambda y: W(y) - .003, TW, .05, creases=lambda x, y: .010 * smooth(.735, .725, y) * (1 - smooth(.60, .66, abs(x))) * smooth(.585, .60, y))
    with at('trunk'):
        zz = R.x(0, .845)[2]; pad((.24, .036, .030), (0, .842, zz - .010), BLK, r=.35, n=3); box((.17, .012, .012), (0, .830, zz - .026), M('plastic', '#141414'), r=.003); struts(s, W, 1.38, R.x(.6, 1.2)[2] + .052, .93)
        tube([(.02, .985, R.x(0, .985)[2] - .020), (.15, .982, R.x(.15, .982)[2] - .022), (.33, .985, R.x(.33, .985)[2] - .018)], .005, M('rubber', RUBBER), seg=6, res=3); cyl(.016, .03, (0, .962, R.x(0, .962)[2] - .010), M('plastic', '#1c1d1f'), 'z', seg=12); rod((0, .962, R.x(0, .96)[2] - .022), (.17, .982, R.x(.17, .98)[2] - .026), .005, M('part', '#1c1d1f'), 6)      # the wiper
        box((.15, .024, .004), (.48, .665, R.x(.48, .665)[2] - .012), M('metal', '#d8d3c6'), r=.0015)
        box((1.24, .05, .012), (0, .70, R.x(0, .7)[2] + .044), M('plastic', '#3a3d3f'), r=.004)
    # bumpers: deep dark mouldings
    for q in ('bumperF', 'bumperB'):
        w_, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; hi = .045 if e > 0 else .040
        bar(s, q, [(-.02, -.112), (.030, -.110), (.052, -.080), (.056, -.050), (.046, -.036), (.046, -.012), (.060, 0), (.058, .022), (.044, hi), (.0, hi + .002)], BLK, wrap=.20, power=9, w=1.78)
        with at(q):
            with half(): box((.05, .05, .12), (w_ * .27, y, z - e * .06), M('part', IRON), r=.004)
            if e > 0:
                for i in range(-5, 6): box((.052, .016, .010), (i * .068, y - .024, z + .046), M('matte', '#0c0c0b'), r=.003)
                with half():
                    ring(.030, .0095, (.52, y - .075, z + .060), M('matte', RED), 'z', seg=20, n=8); box((.026, .03, .03), (.52, y - .045, z + .048), M('matte', RED), r=.004)
            else: box((.62, .012, .012), (0, y + .012, z - .058), M('matte', PALE), r=.002)
    headlamp(s, 'lampL', .088, rim=M('plastic', '#1f2022'), bowl='#d9d5c6'); bowl(s, .088); mirror(s, 'box', DK)
    seat(s, 'seatL', 'sport', '#2f3133', RED, 5, wings=1)


if __name__ == '__main__': run()
