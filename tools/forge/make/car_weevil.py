import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_foreman import holed, noise, mix, rusty, lines, box, tube, rod, plate, lathe, cyl, ring, ball, nut, weld, chain_, caged, angle, beam, _h, _nut, take_
from car import sweep as sweep_
from car_shiv import loft as loft_, letters, stitch, screw, instead, cushion, piping, sew
import car_foreman as FO
# The Weevil: a small armoured scout car that somebody has lived in. Every plate is one call of arm(): four corners, a thickness, holes; it gives back its outer normal and a function (along, up, out) -> the car, and everything that sits on a plate is put there with it.
# The turret is modelled where it stands on the roof ('turret', 'turret:swivel', 'turret:arms'); src/art/cars.js takes it apart


# ------------------------------------------------------------------ helpers of this file
def loft(secs, mat, closed=False, caps=True, sharp=62): return loft_(secs, mat, closed, caps, max(sharp, 62))      # a bevel is shaded, only a real corner is an edge: half the points
def sweep(path, sec, mat, out=(1, 0, 0), closed=False, sharp=62, caps=True): return sweep_(path, sec, mat, out, closed, max(sharp, 62), caps)
def st3(k): return round(k * 3) / 3
def camo(p, n):
    """three colours put on with a broom: the paint of the car, brown and dark green in big soft patches; dust below, scratches down to the primer"""
    a, b = noise(p[0] * 1.9 + 3, p[1] * 2.4, p[2] * 1.9 + 7), noise(p[0] * 2.1 + 11, p[1] * 2.3 + 5, p[2] * 2.0); c = mix('#ffffff', '#a06f52', st3(smooth(.55, .58, a))); c = mix(c, '#4d6459', st3(smooth(.55, .58, b)) * (1 - st3(smooth(.52, .55, a))))
    return mix(c, '#b39c74', round(clamp(.26 * (1 - smooth(.46, .95, p[1])) + .16 * noise(p[0] * 7, p[1] * 4, p[2] * 7)) * 20) / 20)
def arm(q, out, holes=(), mat=None, t=.024, inn=None, step=.19, r=.004, off=0., hem=.010, istep=.5, bare=False):
    """a steel plate. q: corners (left low, right low, right high, left high), any four in a row. out: roughly where its good side looks. holes: (along, up, width, height[, r]) from the middle of its lower edge, in metres; height 0: round, width is the radius. inn: what its inner side is painted with (None: bare back)"""
    a, b, c, d = map(v3, q); o = v3(out); La = (np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2; Lb = float(np.linalg.norm((c + d) / 2 - (a + b) / 2)); n = unit(np.cross(b - a, d - a)); n = n if n.dot(o) > 0 else -n
    P = lambda s: lambda u, v: tuple(a + (b - a) * (u / La) * (1 - v / Lb) + (d - a) * (v / Lb) * (1 - u / La) + (c - a) * (u / La) * (v / Lb) + n * s); H = []
    for h in holes:
        x, y, w, hh = h[:4]; x += La / 2
        if hh: e = min(.022, hh * .2); ex = e * w / hh; H.append(((x - w / 2 - ex, x + w / 2 + ex, y - hh / 2 - e, y + hh / 2 + e), [(x + p, y + z) for p, z in round_rect(w, hh, h[4] if len(h) > 4 else .012, 2)])); continue
        e = .022; H.append(((x - w - e, x + w + e, y - w - e, y + w + e), [(x + w * cos(i / 28 * TAU), y + w * sin(i / 28 * TAU)) for i in range(28)]))
    G = lambda st: (lines(0, La, st, [v for h, _ in H for v in h[:2]]), lines(0, Lb, st, [v for h, _ in H for v in h[2:]]))
    holed(P(off), *G(step), H, n, mat or PA(), r=r, deep=t if inn else hem, back=None if inn or bare else IRN)
    if inn: holed(P(off - t - .0012), *G(istep), H, -n, inn, r=.002, deep=.002)
    return n, lambda u, v, s=0.: P(off + s)(u + La / 2, v)
def face(q, out):
    """normal and function of such a plate, without the plate"""
    a, b, c, d = map(v3, q); La = (np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2; Lb = float(np.linalg.norm((c + d) / 2 - (a + b) / 2)); n = unit(np.cross(b - a, d - a)); n = n if n.dot(v3(out)) > 0 else -n
    return n, lambda u, v, s=0.: (lambda i, j: tuple(a + (b - a) * i * (1 - j) + (d - a) * j * (1 - i) + (c - a) * i * j + n * s))((u + La / 2) / La, v / Lb)
def beetle(P, n, x, y, s, mat):
    """the animal it is called after, with its long nose, through a stencil"""
    el = lambda cx, cy, a, b, m=12, r=0., q0=0, q1=TAU: [(x + cx + a * cos(t) * cos(r) - b * sin(t) * sin(r), y + cy + a * cos(t) * sin(r) + b * sin(t) * cos(r)) for t in (span(q0, q1, m)[:-1] if q1 - q0 > 6 else span(q0, q1, m))]
    fl = lambda pts: loft([[P(a, b, s - .001) for a, b in pts], [P(a, b, s + .0010) for a, b in pts]], mat, sharp=25)
    fl(el(-.004, -.030, .030, .046, 9, 0, PI / 2, PI * 1.5)); fl(el(.004, -.030, .030, .046, 9, 0, -PI / 2, PI / 2)); fl(el(0, .030, .022, .014)); fl(el(0, .052, .012, .010, 8)); fl([(x - .004, y + .060), (x + .004, y + .060), (x + .003, y + .092), (x - .003, y + .092)])
    for k in (1, -1):
        for a, b, c, d in ((.024, .022, .050, .044), (.032, -.022, .060, -.018), (.026, -.058, .050, -.086)): m = v3([k * (c - a), d - b, 0]); q = unit(v3([-m[1], m[0], 0])) * .0028; fl([(x + k * a - q[0], y + b - q[1]), (x + k * c - q[0], y + d - q[1]), (x + k * c + q[0], y + d + q[1]), (x + k * a + q[0], y + b + q[1])])
        fl([(x + k * .002, y + .074), (x + k * .022, y + .090), (x + k * .019, y + .093), (x + k * .002, y + .079)])
def way(P, n): o = v3(P(0, 0)); return unit(v3(P(.1, 0)) - o), unit(v3(P(0, .1)) - o), unit(v3(n))      # along, up, out of a plate
def cone_(V):
    bm = bmesh.new(); v = [bm.verts.new(g(q)) for q in V]; [bm.faces.new((v[i], v[(i + 1) % (len(V) - 1)], v[-1])) for i in range(len(V) - 1)]; return bm
def rivet(p, n, rad=.011, mat=None):
    """a round head"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, v3([.31, .22, .93]))); b = np.cross(n, a)
    if mat is not STL or rad < .0095: take_(F._obj(cone_([p - n * .002 + (a * cos(t) + b * sin(t)) * rad * 1.1 for t in span(0, TAU, 6)[:-1]] + [p + n * rad * .72]), mat or PA(), (0, 0, 0), (0, 0, 0), 100), 100); return
    R = lambda r, h: [p + n * h + (a * cos(t) + b * sin(t)) * r for t in span(0, TAU, 6)[:-1]]; take_(F._obj(_nut(R(rad * 1.15, -.002) + R(rad * .80, rad * .55) + [p + n * rad * .85]), mat or PA(), (0, 0, 0), (0, 0, 0), 100), 100)
def rivets(p, q, k, n, **o): p, q = v3(p), v3(q); [rivet(p + (q - p) * (i + .5) / k, n, **o) for i in range(k)]
def lay(P, n, pts, t, mat, s=0., bev=.004, bolts=(), rad=.012, bmat=None):
    """something flat with bevelled edges on a plate: an outline in its (along, up)"""
    ca, cb = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); m = max(max(abs(a - ca), abs(b - cb)) for a, b in pts); k = 1 - bev / m; loft([[P(a, b, s - .003) for a, b in pts], [P(a, b, s + t - bev) for a, b in pts], [P(ca + (a - ca) * k, cb + (b - cb) * k, s + t) for a, b in pts]], mat, sharp=100); [rivet(P(a, b, s + t), n, rad, bmat or IRN) for a, b in bolts]
def rc(a, b, w, h, c=.0): return [(a + x, b + y) for x, y in ([(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)] if c else [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])]
def blk(P, u, v, s, w, h, d, mat, spin=0., bev=.004, taper=1.):
    """a block standing on a plate, its middle at (u, v), its foot at s"""
    c, z = cos(math.radians(spin)), sin(math.radians(spin)); Q = lambda W_, H_, S_: [P(u + x * c - y * z, v + x * z + y * c, S_) for x, y in ((-W_ / 2, -H_ / 2), (W_ / 2, -H_ / 2), (W_ / 2, H_ / 2), (-W_ / 2, H_ / 2))]; b = min(bev, w * .3, h * .3, d * .4); loft([Q(w, h, s - .002), Q(w * taper, h * taper, s + d - b), Q(w * taper - 2 * b, h * taper - 2 * b, s + d)], mat, sharp=25)
def bead(a, b, rad=.006, mat=None): tube([a, b], rad, mat or PA(), seg=6, res=1, smooth_=False)
def seam(a, b, rad=.0065): weld(a, b, rad, .10, M('part', '#4d453b'))
def rock(P, n, u, v, s=0., rad=.034):
    """where something hit it: a bare dimple in a ring of burst paint"""
    A, B, N = way(P, n); p = v3(P(u, v, s)); Q = lambda r, h, k=0.: [tuple(p + N * h + (A * cos(t) + B * sin(t)) * r * (1 + k * _h(i, u * 9, v * 7))) for i, t in enumerate(span(0, TAU, 9)[:-1])]; loft([Q(rad * 1.35, .0022, .5), Q(rad * .8, .0060, .12), Q(rad * .45, .0045), Q(rad * .15, .0028)], M('metal', '#8d857a'), caps=True, sharp=50)
def visor(P, n, w, h, y, deg, x=0., dogs=True):
    """the lid of a slit, propped open: hinged above it, ribbed, with a lip of rubber and two arms with a row of holes. P: the plate, x, y: the middle of its hinge"""
    A, U, N = way(P, n); m0 = v3(P(x, y, 0)); c, s = cos(math.radians(deg)), sin(math.radians(deg)); d = (-U) * c + N * s; e = N * c + U * s; Q = lambda a, l, o: tuple(m0 + N * .016 + A * a + d * l + e * o); k = 1 - .10
    loft([[Q(-w / 2, .006, 0), Q(w / 2, .006, 0), Q(w / 2, h * .8, 0), Q(w / 2 * k, h, 0), Q(-w / 2 * k, h, 0), Q(-w / 2, h * .8, 0)], [Q(-w / 2, .006, .014), Q(w / 2, .006, .014), Q(w / 2, h * .8, .014), Q(w / 2 * k, h, .014), Q(-w / 2 * k, h, .014), Q(-w / 2, h * .8, .014)], [Q(-w / 2 + .006, .012, .019), Q(w / 2 - .006, .012, .019), Q(w / 2 - .006, h * .78, .019), Q(w / 2 * k - .005, h - .006, .019), Q(-w / 2 * k + .005, h - .006, .019), Q(-w / 2 + .006, h * .78, .019)]], PA(), sharp=25)
    loft([[Q(a * (w / 2 - .02), .012, -.0055) for a in (-1, 1)] + [Q(a * (w / 2 - .02), h * .78, -.0055) for a in (1, -1)], [Q(a * (w / 2 - .012), .008, .001) for a in (-1, 1)] + [Q(a * (w / 2 - .012), h * .80, .001) for a in (1, -1)]], RUB, sharp=25)      # the pad that seals it
    q = v3(Q(0, 0, .008)); rod(q - A * (w / 2 + .012), q + A * (w / 2 + .012), .0095, IRN, 8); K = (-.34, 0, .34) if w > .45 else (-.30, .30)
    for a in K: b = v3(Q(a * w, .0, .010)); loft([[tuple(b + A * i + U * j - N * .024) for i, j in ((-.030, -.006), (.030, -.006), (.022, .046), (-.022, .046))], [tuple(b + A * i + U * j + N * .006) for i, j in ((-.030, -.006), (.030, -.006), (.020, .016), (-.020, .016))]], IRN, sharp=25); loft([[Q(a * w + i, l, .017) for i, l in ((-.012, .01), (.012, .01), (.008, h * .72), (-.008, h * .72))], [Q(a * w + i, l, .030) for i, l in ((-.006, .012), (.006, .012), (.005, h * .55), (-.005, h * .55))]], PA(), sharp=25)      # hinge and rib
    if dogs:
        for k_ in (1, -1): a = k_ * (w / 2 - .012); p0, p1 = v3(Q(a, h * .62, -.004)), v3(P(x + a, y - h * .62, .004)); m = p1 - p0; L = float(np.linalg.norm(m)); m = m / L; o = unit(np.cross(m, A)); loft([[tuple(p0 + m * l + o * j + A * .003 * g_) for l, j in ((-.010, -.007), (L, -.007), (L, .007), (-.010, .007))] for g_ in (-1, 1)], IRN, sharp=25); rivet(p1 + A * k_ * .003, A * k_, .009, STL); rivet(p0 + A * k_ * .003, A * k_, .008, STL)
def grab(a, b, n, h=.045, rad=.0085, mat=None):
    a, b, n = v3(a), v3(b), unit(v3(n)); d = unit(b - a) * h * .4; tube([a, a + n * h * .75 + d * .1, a + n * h + d, b + n * h - d, b + n * h * .75 - d * .1, b], rad, mat or IRN, seg=7, res=2); [lathe_n(q, n, [(.018, -.002), (.018, .004), (.010, .010)], mat or IRN, 8) for q in (a, b)]
def lathe_n(p, n, pts, mat, seg=14, sharp=50):
    """a turned thing whose axis is any direction n"""
    p, n = v3(p), unit(v3(n)); m_ = max(r for r, _ in pts); seg = min(seg, 7 if m_ < .016 else 9 if m_ < .034 else 12 if m_ < .06 else seg); a = unit(np.cross(n, v3([.31, .22, .93]))); b = np.cross(n, a); T_ = span(0, TAU, seg)[:-1]; loft([[tuple(p + n * h + (a * cos(t) + b * sin(t)) * max(r, .0004)) for t in T_] for r, h in pts], mat, caps=False, sharp=sharp)
def fold(pts, k, w0, w1, mat, t=.012):
    """a mudguard: a strip of sheet bent along (z, y), from x w0 to w1 on side k, two ribs pressed along it, its outer edge rolled over a wire"""
    L = [0]; [L.append(L[-1] + math.dist(p, q)) for p, q in zip(pts, pts[1:])]; us = [l / L[-1] for l in L]
    def f(u, v): i = max(0, min(len(us) - 2, next((j for j, a in enumerate(us) if a > u), len(us)) - 1)); e = (u - us[i]) / (us[i + 1] - us[i]); z, y = lerp(pts[i][0], pts[i + 1][0], e), lerp(pts[i][1], pts[i + 1][1], e); r = .007 * (smooth(.24, .30, v) * smooth(.42, .36, v) + smooth(.58, .64, v) * smooth(.76, .70, v)) * smooth(0, .05, u) * smooth(1, .95, u); return [k * lerp(w0, w1, v), y + r, z]
    m = sorted({*us, .05, .95, *[clamp(a + e) for a in us[1:-1] for e in (-.02, .02)]}); m = lines(0, 1, .16, m); sheet(f, m, [0, .24, .33, .42, .58, .67, .76, 1], (0, 1, 0), mat, deep=t); skin(lambda u, v: v3(f(u, v)) * [1, 0, 1] + v3([0, f(u, 0)[1] - t + .0035, 0]), us, 1, (0, -1, 0), M('part', '#40382f')); tube([(k * w1, y - .004, z) for z, y in pts], .0095, mat, seg=6, res=1, smooth_=False)
def bag(P, n, u, v, w, h, d, mat, tie, flap_=True):
    """a canvas bag on a plate: soft, its lid held by two straps with buckles"""
    A, U, N = way(P, n); p0 = v3(P(u, v, .002)); f = lambda a, b, s: tuple(p0 + A * a + U * b + N * s); R = [[f(x * (w / 2) * k, -h / 2 + (y + .5) * h * kk, s) for x, y in [(p / .5, q) for p, q in round_rect(1, 1, .22, 3)]] for s, k, kk in ((0, .96, 1), (d * .35, 1.03, 1), (d * .8, .99, .96), (d, .84, .86), (d * 1.05, .4, .42))]; loft(R, mat, sharp=60)
    if flap_: sheet(lambda a, b: f((a - .5) * w * 1.04, h * .5 + .012 - .012 * abs(2 * b - .6) - max(0, b - .30) * h * .80, -.0 + d * 1.10 * smooth(0, .32, b) + .003 * sin(a * 17) * b), 6, [0, .1, .2, .32, .6, 1], N + U * .5, mat, r=.002, deep=.004)
    for k in (-.27, .27): sweep([f(k * w, h * .5 + .015, d * .4), f(k * w, h * .5 + .006, d * .95), f(k * w, h * .30, d * 1.125), f(k * w, -.20 * h, d * 1.115), f(k * w, -.34 * h, d * 1.07)], [(-.001, -.010), (.0025, -.010), (.0025, .010), (-.001, .010)], tie, out=tuple(N), sharp=30); b = [f(k * w + x, -.02 * h + y, d * 1.15) for x, y in ((-.014, -.011), (.014, -.011), (.014, .011), (-.014, .011))]; tube(b, .0022, BRS, seg=4, res=1, closed=True, smooth_=False)
def roll(a, b, rad, mat, tie, n=2, seg=10):
    """a rolled blanket: the end shows its turns"""
    a, b = v3(a), v3(b); m = unit(b - a); L = float(np.linalg.norm(b - a)); o = unit(np.cross(m, v3([0, 1, .1]))); q = np.cross(o, m); C = lambda l, r: [tuple(a + m * l + (o * cos(t) + q * sin(t)) * r * (1 + .05 * noise(t * 1.3 + 9, l * 6, 3))) for t in span(0, TAU, seg)[:-1]]
    S_ = [(0, .15), (.004, .55), (.0, .62), (.008, .95), (.02, 1.0)]; T_ = [(k + .5) / n * L for k in range(n)]; mid = sorted([(t + e, r) for t in T_ for e, r in ((-.03, 1.02), (-.012, .92), (.012, .92), (.03, 1.02))]); loft([C(l, rad * r) for l, r in S_ + mid + [(L - l, r) for l, r in S_[::-1]]], mat, sharp=60)
    for t in T_: sweep([tuple(a + m * t + (o * cos(x) + q * sin(x)) * rad * .955) for x in span(0, TAU, seg)[:-1]], [(0, -.010), (.0035, -.010), (.0035, .010), (0, .010)], tie, out=lambda i, p, t=t: v3(p) - (a + m * t), closed=True, sharp=30); lathe_n(a + m * t + (o * .8 - q * .1) * rad * 1.05, o, [(.012, 0), (.012, .004), (.004, .005)], BRS, 6)
def shell_(p, h=.30, r=.032, ax=(0, 1, 0)): lathe_n(p, ax, [(.004, .0), (r * .9, 0), (r * 1.02, .003), (r * 1.02, .008), (r * .92, .011), (r, .016), (r * .97, h * .60), (r * .72, h * .66), (r * .72, h * .71)], M('metal', '#b9944c'), 12); lathe_n(p, ax, [(r * .70, h * .71), (r * .72, h * .73), (r * .52, h * .88), (r * .16, h), (.0004, h * 1.002)], M('matte', '#5c5f52'), 12)


def LIGHT(): return instead(box=box, tube=tube, rod=rod, lathe=lathe, cyl=cyl, ring=ring, ball=ball)      # the parts of car.py with fewer sides
IRN = RAW = INN = INR = INL = STL = RUB = CAN = WD = BRS = HID = None
def PA(): return M('paint', camo)
Xl, Xh, Xs = .74, .90, .68                                                # half width: at the floor, at the waist, at the roof
Yf, Yb, Yr = .44, 1.24, 1.88                                              # floor, waist, roof
TU, EY = (0, 1.88, -.14), .48                                             # the ring, and how high over it the gunner's eyes are (cardata.js: turret, gunner)
LEAN = math.degrees(math.atan2(Xh - Xs, Yr - Yb)); LEAN0 = math.degrees(math.atan2(Xh - Xl, Yb - Yf))      # how the upper and the lower sides stand


@car
def weevil():
    global IRN, RAW, INN, INR, INL, STL, RUB, CAN, WD, BRS, HID
    s = Form('weevil'); c = s.c; IRN = M('part', '#37342d'); RAW = M('part', rusty('#6d675e', '#5b3a28', 4)); STL = M('metal', '#8f887c'); RUB = M('rubber', '#24221e'); BRS = M('metal', '#a8894e'); HID = M('leather', '#6b3c26'); STR = M('leather', '#4d311d'); BLK = M('matte', '#23221d')
    FO.IRN, FO.STL, FO.WELD, FO.RAW = IRN, STL, M('part', '#4d453b'), RAW
    INR = M('plastic', lambda p, n: mix('#a6c6ea', '#8ba6c0', .5 * st3(noise(p[0] * 5, p[1] * 5, p[2] * 5))))      # under the roof: sand throws brown light up there and cream looked like wood
    INN = M('plastic', lambda p, n: mix(mix('#d3ccae', '#a2977a', .5 * st3(noise(p[0] * 5, p[1] * 5, p[2] * 5))), '#8a7a5c', .35 * st3(smooth(1.45, 1.25, p[1])))); INL = M('plastic', lambda p, n: mix(mix('#6f8068', '#5b6a55', st3(noise(p[0] * 5, p[1] * 5, p[2] * 5))), '#6b5a42', .7 * st3(smooth(.95, .45, p[1]))))
    CAN = M('cloth', lambda p, n: mix('#8b7f58', '#6a5f40', st3(noise(p[0] * 14, p[1] * 14, p[2] * 14)))); CA2 = M('cloth', '#5d6047'); WD = M('wood', lambda p, n: mix('#9b7444', '#6d4a28', noise(p[0] * 30, p[1] * 30, p[2] * 5)))
    WHT = M('plastic', '#d8d2bd'); YEL = M('matte', '#c79a35'); REDP = M('plastic', '#a92f20')
    with LIGHT(): underside(s, tank=False)
    zF, zB = .96, -.88; d0, d1 = -.22, .66                                # the cabin at the waist; the door

    # ---- lower sides
    with half():
        side = lambda z0, z1, **o: arm(((Xl, Yf, z0), (Xl, Yf, z1), (Xh, Yb, z1), (Xh, Yb, z0)), (1, -.2, 0), inn=INL, **o)
        n, P = side(zB, d0 - .004); n2, P2 = side(d1 + .004, zF)
        arm(((.58, Yf + .003, zF), (Xl - .003, Yf + .003, zF), (Xh - .003, Yb - .003, zF), (.58, Yb - .003, zF)), (0, 0, 1), inn=INL, off=.002, step=.3); arm(((.58, Yf + .003, zB), (Xl - .003, Yf + .003, zB), (Xh - .003, Yb - .003, zB), (.58, Yb - .003, zB)), (0, 0, -1), inn=INL, off=.002, step=.3)      # the shoulders behind the wheels
        lay(P, n, rc(-.02, .40, .50, .56, .05), .012, PA(), bolts=[(-.02 + a * .20, .40 + b * .22) for a in (-1, 0, 1) for b in (-1, 1)] + [(-.02 + a * .20, .40) for a in (-1, 1)], rad=.013)      # a second plate, bolted on
        for q, m, u in ((P, n, -.30), (P, n, .30), (P2, n2, .0)): rivets(q(u, .03), q(u, .79), 6, m)
        rivets(P(-.31, .035), P(.31, .035), 5, n)
        for z in (d0 - .035, d1 + .035): sweep([(Xl - .018, Yf, z), (Xh - .018, Yb - .02, z)], [(-.034, -.018), (-.024, -.018), (-.024, .018), (-.034, .018)], INL, out=(1, 0, 0), sharp=30)      # posts of the door
        # a step of bent rod with a tread
        tube([(Xl - .02, .47, .02), (Xl + .05, .36, .03), (Xl + .055, .335, .05), (Xl + .055, .335, .39), (Xl + .05, .36, .41), (Xl - .02, .47, .42)], .011, IRN, seg=8, res=2); box((.075, .008, .32), (Xl + .050, .347, .22), IRN, r=0); [box((.070, .006, .010), (Xl + .050, .353, .22 + (i - 2) * .058), STL, r=0) for i in range(5)]

        # ---- upper sides: lean in, a slit for whoever sits there
        n, P = arm(((Xh, Yb, zB), (Xh, Yb, zF), (Xs, Yr, .58), (Xs, Yr, -.74)), (1, .3, 0), holes=[(-.42, .335, .30, .075), (.42 - .06, .335, .26, .075)], inn=INN)
        for z, w in ((-.42, .36), (.36, .32)): visor(P, n, w, .125, .395, 72, z); lay(P, n, rc(z, .270, w + .03, .030, .008), .016, PA(), bolts=[(z + k * (w / 2 - .015), .270) for k in (1, -1)], rad=.008)
        rivets(P(-.76, .045), P(.76, .045), 11, n); rivets(P(-.76, .635), P(.76, .635), 8, n); seam(P(-.79, -.002, .003), P(.79, -.002, .003))
        lathe_n(P(-.05, .44), n, [(.052, 0), (.052, .008), (.044, .016), (.030, .020), (.026, .030), (.012, .034), (.0004, .035)], PA(), 14); tube([P(-.05, .47, .012), P(-.02, .49, .02), P(.02, .47, .006), P(.05, .49, .012)], .003, IRN, seg=4, res=2); rivet(P(.055, .49, .004), n, .009, STL)      # a round port with its plug on a wire
        grab(P(.02, .53), P(.02, .64), n); None
        # smoke in three short pipes
        A, U, N = way(P, n); f = lambda i, l, k=0: v3(P(.52 + i * .052, .535 - i * .02, .055)) + unit(A * .80 + N * .55 + U * .45) * l; lay(P, n, rc(.575, .515, .20, .10, .015), .014, IRN, bolts=[(.50, .545), (.655, .485)], rad=.008)
        for i in range(3): lathe_n(f(i, -.055), f(i, 1) - f(i, 0), [(.0004, 0), (.022, 0), (.024, .004), (.024, .120), (.027, .124), (.027, .136), (.021, .136), (.020, .020)], PA(), 10); lathe_n(f(i, .050), f(i, 1) - f(i, 0), [(.020, 0), (.012, .006), (.0004, .008)], REDP, 8); tube([f(i, -.055), v3(P(.52 + i * .052, .47, .030)), P(.56, .455, .012)], .0035, RUB, seg=4, res=2)
        tube([P(.505, .535, .05), P(.63, .49, .05)], .010, IRN, seg=6, res=1); [blk(P, .575 + k * .05, .515 - k * .02, .012, .022, .030, .042, IRN) for k in (-1, 1)]
    # what differs from side to side: numbers, tools, bags on a rail
    side_ = lambda k: face(((k * Xh, Yb, zB), (k * Xh, Yb, zF), (k * Xs, Yr, .58), (k * Xs, Yr, -.74)), (k, .3, 0))
    for k in (1, -1):
        n, P = side_(k); lay(P, n, rc(.12, .150, .30, .125, .016), .003, M('plastic', '#3f4536'), bev=.001); letters('W 17', P(.12, .150, .0040), .105, WHT, (-LEAN, 90 * k, 0), .0012, space=1.06)
        tube([P(-.765, .213, .0), P(-.76, .213, .045), P(-.265, .213, .045), P(-.26, .213, .0)], .008, IRN, seg=6, res=1); [blk(P, z, .213, .0, .022, .022, .042, IRN) for z in (-.515,)]      # the rail
    n, P = side_(1); bag(P, n, -.645, .115, .185, .185, .070, CAN, STR); bag(P, n, -.390, .110, .215, .195, .075, CA2, STR)
    n, P = side_(-1); roll(P(-.72, .130, .066), P(-.30, .130, .066), .064, M('cloth', '#6d5f49'), STR, 2); rock(P, n, .36, .19); rock(P, n, .45, .225, 0, .024); rock(P, n, .33, .10, 0, .022)

    # ---- the front: one plate with two long slits
    n, P = arm(((-Xh + .003, Yb, zF), (Xh - .003, Yb, zF), (Xs - .003, Yr - .003, .58), (-Xs + .003, Yr - .003, .58)), (0, .5, 1), off=.002, holes=[(k * .38, .345, .50, .125, .02) for k in (1, -1)], inn=INN)
    for k in (1, -1):
        visor(P, n, .60, .165, .435, 80, k * .38); lay(P, n, rc(k * .38, .252, .60, .034, .010), .020, PA(), bolts=[(k * .38 + e, .252) for e in (-.27, 0, .27)], rad=.009); [lay(P, n, rc(k * .38 + e * .278, .345, .028, .150, .006), .014, PA()) for e in (1, -1)]
        rivets(P(k * .757, .06), P(k * .757, .68), 6, n)
        rod(P(k * .38, .285, -.002), P(k * .38, .285, .030), .008, IRN)
        with at('shell', 'sweepL' if k > 0 else 'sweepR'): tube([P(k * .38, .285, .034), P(k * .38, .345, .034), P(k * .38, .405, .030)], .0035, IRN, seg=5, res=1); tube([P(k * .38, .315, .029), P(k * .38, .408, .027)], .0050, RUB, seg=5, res=1); cyl(.011, .010, P(k * .38, .285, .034), IRN, 'z', seg=8)      # one small wiper to each slit, standing up: passengers.js turns it about its pin
    rivets(P(-.75, .045), P(.75, .045), 11, n); rivets(P(-.75, .700), P(.75, .700), 8, n); seam(P(-.79, -.002, .003), P(.79, -.002, .003)); [seam(P(k * .790, 0, .001), P(k * .790, .742, .001)) for k in (1, -1)]
    lay(P, n, rc(0, .345, .13, .40, .03), .012, PA(), bolts=[(a * .045, .345 + b * .17) for a in (1, -1) for b in (1, -1)], rad=.010)
    TILT = -math.degrees(math.atan2(zF - .58, Yr - Yb)); lay(P, n, rc(0, .10, .34, .078, .012), .008, IRN, bolts=[(k * .155, .10) for k in (1, -1)], rad=.007, bmat=STL); letters('WEEVIL', P(0, .10, .0095), .056, BRS, (TILT, 0, 0), .0016, space=1.12)      # its name, cast
    beetle(P, n, .0, .345, .013, WHT); rock(P, n, -.66, .17, 0, .030); rock(P, n, .60, .12, 0, .022); rock(P, n, .22, .60, 0, .020)
    # ---- the rear plate
    n, P = arm(((-Xh + .003, Yb, zB), (Xh - .003, Yb, zB), (Xs - .003, Yr - .003, -.74), (-Xs + .003, Yr - .003, -.74)), (0, .3, -1), holes=[(0, .35, .34, .075)], inn=INN, off=.002); visor(P, n, .42, .125, .41, 72); lay(P, n, rc(0, .285, .44, .030, .008), .016, PA(), bolts=[(k * .19, .285) for k in (1, -1)], rad=.008); rivets(P(-.75, .045), P(.75, .045), 11, n); rivets(P(-.75, .61), P(.75, .61), 8, n); [rivets(P(k * .757, .09), P(k * .757, .58), 5, n) for k in (1, -1)]; [seam(P(k * .790, 0, .001), P(k * .790, .655, .001)) for k in (1, -1)]
    sweep([P(x, .402, -.044) for x in (-.18, -.172, .172, .18)], [(cos(t) * .020, sin(t) * .024) for t in span(0, TAU, 9)[:-1]], HID, out=tuple(-n), sharp=70); [rivet(P(e * .18, .402, -.044), (e, 0, 0), .011, BRS) for e in (1, -1)]; sweep([P(x, .290, -.025) for x in (-.185, .185)], [(-.002, -.012), (.014, -.006), (.014, .004), (-.002, .006)], INN, out=tuple(-n))
    for x in (-.50, .50): lay(P, n, [(x + .10 * cos(t), .33 + .10 * sin(t)) for t in span(.39, TAU + .39, 8)[:-1]], .012, PA()); lathe_n(P(x, .33, .012), n, [(.055, 0), (.055, .008), (.044, .016), (.026, .020), (.012, .030), (.0004, .031)], IRN, 12); [rivet(P(x + .078 * cos(t), .33 + .078 * sin(t), .012), n, .008, STL) for t in span(.39, TAU + .39, 8)[:-1]]
    # ---- the roof, its ring
    R = .47; arm(((-Xs, Yr, -.74), (Xs, Yr, -.74), (Xs, Yr, .58), (-Xs, Yr, .58)), (0, 1, 0), holes=[(0, TU[2] + .74, R, 0)], inn=INR, step=.18)
    lathe([(R - .004, -.050), (R - .004, .012), (R + .012, .016), (R + .046, .016), (R + .052, .010), (R + .052, 0)], TU, IRN, seg=40, smooth_=30); [rivet((TU[0] + (R + .032) * cos(a), Yr + .016, TU[2] + (R + .032) * sin(a)), (0, 1, 0), .010, STL) for a in span(0, TAU, 18)[:-1]]
    TE = [(TU[0] + r * cos(a), Yr - .050 + .0, TU[2] + r * sin(a)) for i in range(28) for r, a in ((R - .004, i / 28 * TAU), (R - .004, (i + .45) / 28 * TAU), (R - .018, (i + .55) / 28 * TAU), (R - .018, (i + .95) / 28 * TAU))]; loft([TE, [(x, Yr - .030, z) for x, _, z in TE]], STL, sharp=66, caps=False); RR = lambda y: [(TU[0] + (R - .003) * cos((i // 4 + (0, .45, .55, .95)[i % 4]) / 28 * TAU), y, TU[2] + (R - .003) * sin((i // 4 + (0, .45, .55, .95)[i % 4]) / 28 * TAU)) for i in range(112)]; loft([RR(Yr - .050), TE], STL, caps=False, sharp=20)      # its teeth
    with half():
        rivets((Xs - .035, Yr, -.68), (Xs - .035, Yr, .52), 8, (0, 1, 0)); seam((Xs - .001, Yr, -.74), (Xs - .001, Yr, .58)); [tube([(Xs - .10, Yr - .002, z - .035), (Xs - .10, Yr + .045, z - .030), (Xs - .10, Yr + .045, z + .030), (Xs - .10, Yr - .002, z + .035)], .010, IRN, seg=6, res=2) for z in (.44, -.62)]      # eyes to lift it by
    rivets((-Xs + .06, Yr, .545), (Xs - .06, Yr, .545), 9, (0, 1, 0)); rivets((-Xs + .06, Yr, -.705), (Xs - .06, Yr, -.705), 9, (0, 1, 0)); seam((-Xs, Yr, .581), (Xs, Yr, .581)); seam((-Xs, Yr, -.741), (Xs, Yr, -.741))
    box((.16, .020, .13), (.36, Yr + .010, .47), IRN, r=.004); loft([[(.36 + x, Yr + .018, .47 + z) for x, z in round_rect(.12, .09, .012, 2)], [(.36 + x, Yr + .085, .478 + z) for x, z in round_rect(.115, .075, .012, 2)], [(.36 + x, Yr + .092, .478 + z) for x, z in round_rect(.10, .06, .010, 2)]], PA(), sharp=30); box((.092, .034, .004), (.36, Yr + .058, .519), M('glass', '#35504c', 'lens'), r=0); sweep([(.36 + x, Yr + .058, .520) for x in (-.05, .05)], [(-.022, 0), (-.022, .006), (-.018, .006), (-.018, 0)], IRN, out=(0, 1, 0), sharp=30)      # a periscope
    lathe([(.050, 0), (.050, .030), (.075, .034), (.078, .044), (.060, .058), (.030, .066), (.0004, .067)], (-.40, Yr, .47), PA(), seg=14); lathe([(.052, .006), (.052, .026)], (-.40, Yr, .47), M('matte', '#15130f'), seg=14)      # a vent like a mushroom
    # what lies over the empty ring: a lid of two steel halves on hinges, dogged down. Gone while a turret is on
    with at('shell', 'cover'):
        y0 = Yr + .018; lathe([(R + .040, 0), (R + .044, .004), (R + .044, .020), (R + .036, .027), (R - .03, .032), (R * .55, .040), (.0004, .043)], (TU[0], y0, TU[2]), PA(), seg=32, smooth_=40)
        cyl(R + .036, .012, (0, y0 + .004, TU[2]), INR, 'y', seg=28); box((.030, .010, 2 * R - .06), (0, y0 - .006, TU[2]), IRN, r=0); [(box((.20, .012, .030), (0, y0 - .014, TU[2] + z), IRN, r=.003), rod((.08, y0 - .018, TU[2] + z), (.08, y0 - .075, TU[2] + z), .008, IRN, 6)) for z in (-.27, .27)]      # from below: the dogs and their levers
        box((.022, .006, 2 * R + .02), (0, y0 + .043, TU[2]), IRN, r=.002); [rivet(((R - .005) * cos(t), y0 + .029, TU[2] + (R - .005) * sin(t)), (0, 1, 0), .010, STL) for t in span(.16, TAU + .16, 16)[:-1]]
        for k in (1, -1):
            for z in (-.20, .20): box((.13, .012, .050), (k * (R - .010), y0 + .034, TU[2] + z), IRN, r=.003); rod((k * (R + .050), y0 + .030, TU[2] + z - .032), (k * (R + .050), y0 + .030, TU[2] + z + .032), .012, IRN, 8)      # hinges
            tube([(k * .10, y0 + .036, TU[2] - .07), (k * .10, y0 + .078, TU[2] - .06), (k * .10, y0 + .078, TU[2] + .06), (k * .10, y0 + .036, TU[2] + .07)], .008, IRN, seg=6, res=2)      # a handle each
        for z in (-.27, .27): box((.16, .014, .034), (0, y0 + .050, TU[2] + z), IRN, r=.003); cyl(.014, .020, (0, y0 + .060, TU[2] + z), STL, 'y', seg=6)      # dogs across the gap
        letters('W 17', (.24, y0 + .041, TU[2]), .085, WHT, (-90, 90, 0), .0012, space=1.06)

    # ---- the nose between the front wheels: glacis with a hatch, sides, a flat face
    zn, xn = 2.00, .58; q0 = ((-xn, .96, zn - .02), (xn, .96, zn - .02), (xn, Yb, zF), (-xn, Yb, zF)); n, P = arm(q0, (0, 1, .3), off=.002); GT = 90 - math.degrees(math.atan2(.28, 1.02))
    [rivets(P(k * (xn - .035), .05), P(k * (xn - .035), 1.02), 8, n) for k in (1, -1)]; rivets(P(-.5, .035), P(.5, .035), 7, n); [seam(P(k * xn, 0, .001), P(k * xn, 1.05, .001)) for k in (1, -1)]; seam(P(-xn, 0, .001), P(xn, 0, .001))
    lay(P, n, rc(0, .60, .66, .44, .04), .014, PA(), bolts=[(a * .29, .60 + b * .19) for a in (-1, 1) for b in (-1, 0, 1)] + [(0, .41), (0, .79)], rad=.011)
    for k in (-.18, .18): lay(P, n, rc(k, .800, .07, .13, .014), .010, IRN, s=.012, bolts=[(k + a * .02, .765) for a in (-1, 1)] + [(k + a * .02, .840) for a in (-1, 1)], rad=.007, bmat=STL); rod(P(k - .04, .822, .024), P(k + .04, .822, .024), .010, IRN, 8)
    [sheet(lambda u, v, i=i: P((u - .5) * .30, .50 + i * .062 + .05 * v, .014 + .020 * sin(clamp(v * 1.25) * PI * .5) * (1 - smooth(.86, 1, v))), 1, [0, .2, .45, .8, 1], n, PA(), r=.002, deep=.003) for i in range(3)]; grab(P(-.29, .44, .012), P(-.29, .58, .012), n, .035)
    # a net rolled up under two straps, and the rope it is towed by, laid round the hatch
    a, b = P(-.44, .215, .062), P(.44, .215, .062); roll(a, b, .058, M('cloth', lambda p, n: mix('#4f5a3a', '#83714a', smooth(.4, .6, noise(p[0] * 26, p[1] * 26, p[2] * 26)))), STR, 3); [box((.030, .016, .060), P(k * .455, .215, .006), IRN, rot=(90 - GT, 0, 0), r=0) for k in (1, -1)]
    for i in range(16): t = _h(i, 3); e = v3(P(-.40 + .80 * t, .215, .062)); w_ = TAU * _h(i, 9) * .5; A, U, N = way(P, n); m = U * cos(w_) + N * sin(w_); q = e + m * .056; o = unit(A * (_h(i, 4) - .5) + m * .9); r_ = np.cross(o, m); r_ = unit(r_ + A * .3); mesh([tuple(q - r_ * .012), tuple(q + r_ * .012), tuple(q + r_ * .008 + m * .018 + A * .016), tuple(q - r_ * .008 + m * .022 + A * .010)], [[0, 1, 2, 3], [3, 2, 1, 0]], M('cloth', ('#55613d', '#8a7850', '#6d5a3a')[i % 3]))      # rags in the net
    RP = [(-.50, .02, .020), (-.52, .14, .014), (-.52, .40, .016), (-.50, .82, .020), (-.40, .92, .016), (-.10, .94, .018), (.30, .935, .015), (.46, .88, .016), (.52, .70, .018), (.525, .36, .014), (.50, .02, .022)]; tube([P(*q) for q in RP], .0125, M('metal', '#7a7164'), seg=7, res=3); [tube([v3(P(k * .50, .02, .020)) + v3([x, 0, 0]) + v3(way(P, n)[1]) * y for x, y in ((0, .0), (.022, -.03), (.018, -.062), (0, -.072), (-.018, -.062), (-.022, -.03))], .008, STL, seg=6, res=2, closed=True) for k in (1, -1)]; [blk(P, x, y, 0, .040, .020, .032, IRN, sp) for x, y, sp in ((-.52, .40, 0), (.525, .36, 0), (-.10, .94, 90), (.30, .935, 90))]
    q1 = ((-xn, .50, zn - .10), (xn, .50, zn - .10), (xn, .96, zn - .02), (-xn, .96, zn - .02)); n, P = arm(q1, (0, 0, 1), off=.002); arm(((-xn + .004, .44, zF - .02), (xn - .004, .44, zF - .02), (xn - .004, .50, zn - .10), (-xn + .004, .50, zn - .10)), (0, -1, 0))
    rivets(P(-.55, .43), P(.55, .43), 9, n); rivets(P(-.55, .035), P(.55, .035), 9, n)
    lay(P, n, rc(0, .30, .40, .17, .02), .008, BLK); [sheet(lambda u, v, i=i: P((u - .5) * .36, .235 + i * .030 + .026 * v, .010 + .022 * (1 - v)), 1, 1, n, PA(), r=.0015, deep=.004, back=IRN) for i in range(5)]; [lay(P, n, rc(k * .197, .30, .020, .19, .004), .030, PA(), s=.004) for k in (1, -1)]; [lay(P, n, rc(0, .30 + k * .092, .414, .018, .004), .030, PA(), s=.004) for k in (1, -1)]      # air for the crew, behind slats
    lay(P, n, rc(-.40, .375, .20, .085, .006), .006, WHT, bolts=[(-.40 + k * .088, .375) for k in (1, -1)], rad=.005, bmat=STL); letters('WVL 17', P(-.40, .375, .0068), .052, M('matte', '#23211d'), (-10, 0, 0), .0006, space=1.02)      # number plate
    lathe_n(P(.40, .375), n, [(.040, 0), (.040, .010), (.030, .016), (.024, .030), (.016, .034), (.020, .050), (.046, .085), (.050, .088), (.050, .092), (.042, .088), (.012, .052), (.0004, .050)], BRS, 16); tube([P(.40, .345, .010), P(.41, .30, .008), P(.44, .27, .004)], .004, RUB, seg=5, res=2)      # the horn
    with half():
        n, P = arm(((xn, .44, zF), (xn, .50, zn - .10), (xn, .96, zn - .02), (xn, Yb, zF)), (1, 0, 0), off=.002); seam((xn + .001, .50, zn - .10), (xn + .001, .96, zn - .02))
        box((.13, .15, .016), (.36, .665, zn - .0565), IRN, rot=(-10, 0, 0), r=.004); sweep([(.36, .66, zn - .072), (.36, .66, zn + .035)], [(-.036, -.011), (.036, -.011), (.036, .011), (-.036, .011)], IRN, out=(0, 1, 0)); tube([(.36 + x, y, zn + .012 + z) for x, y, z in ((-.030, .66, 0), (-.030, .645, .028), (-.024, .610, .052), (0, .600, .058), (.024, .610, .052), (.030, .645, .028), (.030, .66, 0))], .0085, STL, seg=7, res=2); cyl(.009, .075, (.36, .66, zn + .012), IRN, 'x', seg=8); [rivet((.36 + a * .048, .665 + b * .057, zn - .051 + b * .010), (0, -.17, 1), .009, STL) for a in (1, -1) for b in (1, -1)]      # an eye with its shackle
        # mudguards: ribbed sheet on stays, a flap of rubber
        FG, BG = [(.965, .84), (1.02, 1.03), (1.16, 1.085), (1.76, 1.085), (1.98, .90)], [(-.885, .84), (-.94, 1.03), (-1.08, 1.085), (-1.78, 1.085), (-1.98, .92)]
        fold(FG, 1, xn - .01, .95, PA()); fold(BG, 1, xn - .01, .95, PA())
        for z in (1.25, 1.62, -1.2, -1.65): sweep([(.60, 1.066, z), (.93, 1.066, z)], [(-.005, -.012), (.004, -.012), (.004, .012), (-.005, .012)], IRN, out=(0, 1, 0)); rod((.60, .97, z), (.84, 1.062, z), .009, IRN, 7); rivet((.595, .97, z), (1, 0, 0), .012, STL)
        for (z, y), sg in ((FG[-1], 1), (BG[-1], -1)): sheet(lambda u, v, z=z, y=y, sg=sg: [lerp(.93, .62, u), y - .008 - .15 * v, z - .006 * sg - .03 * sg * v ** 2], 2, 3, (0, 0, sg), RUB, r=.002, deep=.006, back=RUB); sweep([(.62, y - .012, z + .002 * sg), (.93, y - .012, z + .002 * sg)], [(-.004, -.014), (.004, -.014), (.004, .014), (-.004, .014)], IRN, out=(0, 0, sg)); [rivet((x, y - .012, z + .006 * sg), (0, 0, sg), .007, STL) for x in (.66, .775, .89)]
        rod((.925, 1.085, 1.72), (.925, 1.36, 1.72), .004, IRN, 6); ball(.012, (.925, 1.365, 1.72), WHT, seg=8); rivet((.925, 1.086, 1.72), (0, 1, 0), .013)      # a stick with a ball: how wide it is
        box((.07, .012, .07), (.72, 1.090, 1.66), IRN, r=0); loft([[(.72 + x, 1.092, 1.66 + z) for x, z in round_rect(.050, .045, .010, 2)], [(.72 + x, 1.112, 1.668 + z) for x, z in round_rect(.036, .030, .008, 2)]], IRN, sharp=30)      # the foot of the lamp

    # ---- what they carry
    x, y, z = .76, 1.092, -1.30                                             # two cans in a rack, a bin on the other side
    for i in range(2):
        zz = z - .02 - i * .20; m = M('paint', lambda p, n: mix('#dfd6bc', '#7d6a4c', .8 * noise(p[0] * 9, p[1] * 9, p[2] * 9))); S_ = lambda k, yy, r: [(x + p * k, y + yy, zz + q * k) for p, q in round_rect(.30, .150, r, 3)]; loft([S_(.92, .012, .03), S_(1, .028, .035), S_(1, .16, .035), S_(.975, .175, .035), S_(.975, .185, .035), S_(1, .20, .035), S_(1, .345, .035), S_(.90, .368, .03)], m, sharp=45)
        for k in (1, -1): [sweep([(x - a * .095, y + .055, zz + k * .076), (x + a * .095, y + .310, zz + k * .076)], [(-.003, -.009), (.003, -.005), (.003, .005), (-.003, .009)], m, out=(0, 0, k)) for a in (1, -1)]
        for q in (-.040, 0, .040): tube([(x - .105, y + .362, zz + q), (x - .092, y + .405, zz + q), (x + .015, y + .405, zz + q), (x + .028, y + .362, zz + q)], .0075, m, seg=6, res=2)
        cyl(.027, .030, (x + .098, y + .385, zz), IRN, 'y', rot=(0, 0, -20), seg=12); cyl(.031, .012, (x + .105, y + .404, zz), REDP, 'y', rot=(0, 0, -20), seg=12); rod((x + .070, y + .380, zz), (x + .045, y + .410, zz), .004, STL, 5)
    [box((.34, .014, .022), (x, y + .006, zz), IRN, r=0) for zz in (z + .06, z - .12, z - .30)]
    for yy in (.05, .24): tube([(x - .168, y + yy, z + .072), (x + .168, y + yy, z + .072), (x + .168, y + yy, z - .312), (x - .168, y + yy, z - .312)], .008, IRN, seg=6, res=1, closed=True, smooth_=False)
    [rod((x + a * .168, y - .004, z + b), (x + a * .168, y + .24, z + b), .008, IRN, 6) for a in (1, -1) for b in (.072, -.312)]; sweep([(x + .176, y + .02, z - .12), (x + .172, y + .33, z - .12), (x + .15, y + .374, z - .12), (x - .15, y + .374, z - .12), (x - .172, y + .33, z - .12), (x - .176, y + .02, z - .12)], [(-.001, -.013), (.003, -.013), (.003, .013), (-.001, .013)], STR, out=lambda i, p: (p[0] - x, (p[1] - y - .2) * (abs(p[0] - x) < .16), 0), sharp=30)
    BX = lambda x_, y_, z_: (-.765 + x_, 1.215 + y_, -1.42 + z_); rr = round_rect(.32, .56, .020, 2); loft([[BX(p, -.122, q) for p, q in rr], [BX(p, .112, q) for p, q in rr]], PA(), sharp=30); rr = round_rect(.338, .578, .022, 2); loft([[BX(p, .098, q) for p, q in rr], [BX(p, .132, q) for p, q in rr], [BX(p * .97, .142, q * .985) for p, q in rr]], PA(), sharp=30)
    for k in (1, -1): sweep([BX(-.162, y_, k * .15) for y_ in (-.09, .08)], [(-.003, -.02), (.005, -.012), (.005, .012), (-.003, .02)], PA(), out=(-1, 0, 0)); box((.012, .060, .040), BX(-.170, .085, k * .17), IRN, r=0); rivet(BX(-.176, .072, k * .17), (-1, 0, 0), .008, STL)
    box((.016, .040, .032), BX(-.182, .070, 0), BRS, r=.003); tube([BX(-.182, .09, -.011), BX(-.182, .112, -.009), BX(-.182, .112, .009), BX(-.182, .09, .011)], .0032, STL, seg=5, res=2); box((.010, .05, .03), BX(-.170, .115, 0), IRN, r=0)      # a padlock
    roll((-.80, 1.421, -1.70), (-.80, 1.421, -1.14), .066, M('cloth', '#7a6a52'), STR, 2)
    # a spade, and an axe on the other side, each in its clips
    n, P = face(((-Xl, Yf, zB), (-Xl, Yf, d0), (-Xh, Yb, d0), (-Xh, Yb, zB)), (-1, -.2, 0)); rod(P(-.26, .735, .030), P(.10, .735, .030), .015, WD, 8); [tube([P(-.26, .735, .030), P(-.295, .700, .030), P(-.325, .700, .030), P(-.325, .770, .030), P(-.295, .770, .030)], .009, WD, seg=6, res=1, closed=True)]
    loft([[P(.08 + a, .735 + b * k, s_ + .020) for a, b in ((0, -.030), (.03, -.068), (.16, -.064), (.205, -.030), (.215, 0), (.205, .030), (.16, .064), (.03, .068), (0, .030))] for s_, k in ((0, .94), (.006, 1), (.009, .9))], IRN, sharp=30); [blk(P, q, .735, 0, .026, .050, .050, IRN) for q in (-.17, .03)]
    n, P = face(((Xl, Yf, zB), (Xl, Yf, d0), (Xh, Yb, d0), (Xh, Yb, zB)), (1, -.2, 0)); rod(P(-.30, .735, .030), P(.20, .735, .030), .013, WD, 8); loft([[P(.175 + a, .735 + b, s_) for a, b in ((-.018, .040), (.018, .040), (.020, -.02), (.052, -.105), (-.052, -.105), (-.020, -.02))] for s_ in (.016, .044)], IRN, sharp=30); [blk(P, q, .735, 0, .026, .046, .048, IRN) for q in (-.20, .06)]
    # the aerial on its spring, with a rag for a flag
    lathe([(.030, 0), (.030, .012), (.022, .018), (.020, .050), (.012, .058)], (-.56, 1.88, -.60), RUB, seg=12); tube([(-.56 + (.012 - .008 * t / 22) * cos(t), 1.935 + .050 * t / 22, -.60 + (.012 - .008 * t / 22) * sin(t)) for t in span(0, 22, 28)], .003, STL, seg=4, res=1); tube([(-.56, 1.98, -.60), (-.565, 2.45, -.63), (-.58, 2.95, -.70)], .0040, IRN, seg=5, res=3); ball(.009, (-.58, 2.955, -.70), REDP, seg=8)
    sheet(lambda u, v: [-.578 + .012 * sin(u * 7) * u, 2.90 - .012 * u - (1 - 2 * v) * .055 * (1 - .75 * u) - .05, -.694 - .22 * u], 8, 2, (1, 0, 0), M('cloth', '#a8432f'), r=.001, deep=.002, back=M('cloth', '#a8432f'))

    # ---- the engine's box behind
    xe, ye, ze = .60, 1.20, -2.02; h = s.S['hood']; hw, _, hd = h['size']; hx, hy, hz = h['at']; z0, z1 = hz + hd / 2 + .004, hz - hd / 2 - .004
    with half():
        n, P = arm(((xe, .48, ze + .08), (xe, .48, zB), (xe, ye, zB), (xe, ye, ze)), (1, 0, 0), inn=RAW); arm(((hw / 2 + .004, ye, ze), (xe - .004, ye, ze), (xe - .004, ye, zB), (hw / 2 + .004, ye, zB)), (0, 1, 0), step=.3, off=.002); rivets((xe - .040, ye, -1.96), (xe - .040, ye, -.95), 7, (0, 1, 0)); seam((xe, ye, ze), (xe, ye, zB)); seam((xe, .48, ze + .08), (xe, ye, ze))
    arm(((-hw / 2 - .003, ye, z0), (hw / 2 + .003, ye, z0), (hw / 2 + .003, ye, zB), (-hw / 2 - .003, ye, zB)), (0, 1, 0), off=.001); arm(((-hw / 2, ye, ze), (hw / 2, ye, ze), (hw / 2, ye, z1), (-hw / 2, ye, z1)), (0, 1, 0), hem=.006)
    q2 = ((xe - .003, .483, ze + .08), (-xe + .003, .483, ze + .08), (-xe + .003, ye - .003, ze), (xe - .003, ye - .003, ze)); n, P = arm(q2, (0, 0, -1), holes=[(0, .40, .60, .30, .02)], inn=RAW, off=.002); skin(lambda u, v: [(u - .5) * .62, lerp(.70, 1.04, v), ze + .115], 1, 1, (0, 0, -1), M('part', '#1c1a17'))
    for a, b, w_, h__ in ((0, .235, .66, .032), (0, .565, .66, .032)): lay(P, n, rc(a, b, w_, h__, .006), .022, PA(), bolts=[(e, b) for e in (-.29, -.10, .10, .29)], rad=.008)
    [lay(P, n, rc(k * .318, .40, .032, .30, .004), .022, PA()) for k in (1, -1)]
    for i in range(7): y = .742 + i * .044; sheet(lambda u, v, y=y: [(u - .5) * .60, y + .036 * v, ze + .058 - .05 * v + .02 * (1.2 - y)], 2, 1, (0, .6, -1), PA(), r=.002, deep=.005, back=IRN)      # slats of armour before the radiator
    [sweep([(x, .725, ze + .072), (x, 1.045, ze + .040)], [(-.004, -.006), (.004, -.006), (.004, .006), (-.004, .006)], IRN, out=(0, 0, -1)) for x in (-.15, .15)]
    rivets(P(-.55, .675), P(.55, .675), 8, n); rivets(P(-.55, .05), P(.55, .05), 8, n); arm(((-xe, .48, ze + .08), (xe, .48, ze + .08), (xe, Yf, zB), (-xe, Yf, zB)), (0, -1, 0), step=.4, off=.002)
    lay(P, n, rc(.44, .615, .22, .10, .006), .006, WHT, bolts=[(.44 + k * .098, .615) for k in (1, -1)], rad=.005, bmat=STL); letters('WVL 17', P(.44, .615, .0068), .056, M('matte', '#23211d'), (6, 180, 0), .0006, space=1.02); lay(P, n, rc(.44, .688, .09, .026, .006), .036, IRN)
    # a hook that swings, its pin on a chain
    lay(P, n, rc(0, .125, .24, .14, .02), .014, IRN, bolts=[(a * .095, .125 + b * .045) for a in (1, -1) for b in (1, -1)], rad=.012, bmat=STL); [blk(P, 0, .125 + k * .038, .012, .10, .018, .085, IRN) for k in (1, -1)]; rod(P(0, .055, .068), P(0, .205, .068), .010, STL, 8); ring(.016, .004, v3(P(0, .218, .068)), STL, 'x', seg=9, n=5); chain_([P(0, .212, .072), P(.045, .15, .060), P(.085, .172, .018)], STL, .0028, .020)
    with at('shell', 'tail'):
        for k in (1, -1):
            lathe_n(P(k * .485, .40), n, [(.052, 0), (.052, .010), (.044, .016), (.044, .034), (.049, .038), (.049, .046), (.040, .048), (.038, .036)], IRN, 16); lathe_n(P(k * .485, .40), n, [(.039, .034), (.037, .046), (.026, .054), (.010, .057), (.0004, .0575)], M('plastic', '#8d1f14'), 16); None
            sweep([v3(P(k * .485 + .053 * cos(t), .40 + .053 * sin(t), .030)) for t in span(.05 * PI, .95 * PI, 9)], [(-.002, -.032), (.003, -.032), (.003, .032), (-.002, .032)], PA(), out=lambda i, p, k=k: v3(p) - v3(P(k * .485, .40, .030)), sharp=30)      # each under its own eyebrow
            lathe_n(P(k * .485, .275), n, [(.030, 0), (.030, .007), (.025, .009), (.024, .006)], IRN, 12); lathe_n(P(k * .485, .275), n, [(.024, .006), (.012, .010), (.0004, .011)], M('plastic', '#b5651f'), 12)
            lathe_n(P(k * .485, .40), n, [(.0385, .0375), (.0365, .0495), (.026, .0575), (.010, .0605), (.0004, .061)], M('glow', '#ff3b26', 'glow:tail'), 16); lathe_n(P(k * .485, .275), n, [(.0235, .0095), (.012, .0135), (.0004, .0145)], M('glow', '#ff7a5a', 'glow:stop'), 12)
    for k in (1, -1): p = (k * .80, 1.093, 1.70); lathe_n(p, (0, 1, 0), [(.024, 0), (.024, .006), (.010, .012), (.010, .030)], IRN, 10); q = (k * .80, 1.142, 1.70); lathe_n(q, (0, 0, 1), [(.0004, -.030), (.020, -.026), (.030, -.008), (.032, .010), (.029, .014)], IRN, 12); lathe_n(q, (0, 0, 1), [(.029, .008), (.022, .018), (.0004, .022)], M('plastic', '#c98330'), 12); lathe_n(q, (0, 0, 1), [(.0295, .010), (.022, .0205), (.0004, .0245)], M('glow', '#ffb040', 'glow:front'), 12)      # side lamps

    # ================================================================== inside: cream above the waist, green below, everything screwed to something
    fl = M('matte', lambda p, n: mix('#4a4a40', '#6b5b43', .8 * noise(p[0] * 7, 1, p[2] * 7))); arm(((-.726, Yf + .046, zB), (.726, Yf + .046, zB), (.726, Yf + .046, 1.17), (-.726, Yf + .046, 1.17)), (0, 1, 0), mat=fl, hem=.004, step=.3, bare=True)
    
    for k in (1, -1):                                                      # where feet stand: rubber with ribs, in a frame of angle
        for z0_, z1_ in ((.42, 1.10), (-.28, -.05)):
            nn = round((z1_ - z0_) / .045); ZZ = [(z0_ + (i + e) / nn * (z1_ - z0_), h__) for i in range(nn) for e, h__ in ((.02, .496), (.12, .504), (.62, .504), (.72, .496))]; mesh([(k * .385 + a_ * .205, h__, z_) for z_, h__ in ZZ for a_ in (1, -1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(ZZ) - 1)], RUB, sharp=70)
            for x_ in (.180, .590): angle((k * x_, .4915, z0_), (k * x_, .4915, z1_), (0, 1, 0), STL, w=.016, t=.003)
    tn = [(0, -.150), (.045, -.148), (.088, -.125), (.110, -.085), (.118, 0), (.110, .085), (.088, .125), (.045, .148), (0, .150)]; sweep([(0, .486, z) for z in (zB + .036, 1.02)], tn, INL, out=(0, 1, 0), sharp=30)      # over the shaft
    for z in (-.30, .66): sweep([(k_, .486 + h_, z) for h_, k_ in [(a * 1.03 + .002, -b * 1.03) for a, b in tn[1:-1]]], [(-.002, -.016), (.006, -.012), (.006, .012), (-.002, .016)], INL, out=lambda i, p: (p[0], p[1] - .50, 0), sharp=30); [rivet((k * .142, .52, z), (k, .1, 0), .007, STL) for k in (1, -1)]
    # the well for the feet, let into the nose
    with half():
        skin(lambda u, v: [.572, lerp(.486, 1.12, v), lerp(1.31, zF - .030, u)], 2, 3, (-1, 0, 0), INL); sweep([(.578, .486, zF - .0275), (.578, 1.21, zF - .0275)], [(-.008, -.010), (.008, -.010), (.008, .030), (-.008, .030)], INL, out=(0, 0, -1)); rivets((.570, .53, 1.24), (.570, 1.04, 1.24), 5, (-1, 0, 0), mat=INL)
        tube([(.555, .56 + .0, zF + .02), (.555, .56, 1.20), (.555, .64, 1.255), (.555, 1.05, 1.255)], .008, BRS, seg=6, res=2); tube([(.555, .60, zF + .02), (.555, .60, 1.17), (.555, .66, 1.225), (.555, 1.05, 1.225)], .006, RUB, seg=6, res=2); [box((.018, .070, .014), (.562, .58, z), IRN, r=0) for z in (1.0, 1.14)]
    sheet(lambda u, v: [(1 - 2 * u) * .575, lerp(.492, .80, v), lerp(1.13, 1.27, v)], 2, 2, (0, .4, -1), INL, r=.004, deep=.01); skin(lambda u, v: [(1 - 2 * u) * .575, lerp(.79, 1.16, v), lerp(1.268, 1.30, v)], 2, 2, (0, 0, -1), INL)
    for k in (1, -1): [sweep([(k * .38 + x, .54 + i * .043, 1.1475 + i * .0195) for x in (-.15, .15)], [(-.002, -.007), (.006, -.004), (.006, .004), (-.002, .007)], STL, out=(0, .4, -1), sharp=30) for i in range(4)]      # treads on the toe board
    # a heater the size of a loaf between the two, its hose
    loft([[(p, .612 + q, .800 + e) for p, q in round_rect(.22 * k_, .200 * k_, .022, 3)] for e, k_ in ((0, .93), (.010, 1), (.150, 1), (.160, .93))], M('matte', '#3b4038'), sharp=40); lathe([(.066, 0), (.072, .004), (.072, .010), (.062, .012)], (0, .620, .800), STL, '-z', seg=18); lathe([(.062, .003), (.0004, .004)], (0, .620, .800), BLK, '-z', seg=16); [sweep([(.064 * cos(t + e), .620 + .064 * sin(t + e), .797), (.016 * cos(t), .620 + .016 * sin(t), .795)], [(-.001, -.004), (.002, -.004), (.002, .004), (-.001, .004)], STL, out=(0, 0, -1)) for t, e in [(i * TAU / 7, .5) for i in range(7)]]; lathe([(.016, .004), (.012, .012), (.0004, .013)], (0, .620, .802), REDP, '-z', seg=10)
    for k in (1, -1): tube([(k * .10, .68, .90), (k * .15, .72, .93), (k * .19, .80, 1.02), (k * .20, .90, 1.10), (k * .20, 1.02, 1.24)], .017, RUB, seg=8, res=3); [ring(.0195, .003, p, STL, 'z' if j else 'x', seg=9, n=4) for j, p in enumerate(((k * .115, .690, .908), (k * .20, .985, 1.20)))]

    # ---- the board of the dials: bent sheet under a padded roll
    HAM = M('plastic', lambda p, n: mix('#59634f', '#444c3e', st3(noise(p[0] * 9, p[1] * 9, p[2] * 9)))); fz = lambda y: .888 - .022 * (y - .965) / .235; bx_, by_, bz_ = .030, 1.108, fz(1.108) - .006
    u0, u1, v0, v1 = (.80 - bx_ - .102) / 1.6, (.80 - bx_ + .102) / 1.6, (by_ - .0385 - .965) / .235, (by_ + .0385 - .965) / .235
    sheet(lambda u, v: [.80 - 1.6 * u, .965 + .235 * v, .888 - .022 * v], sorted({0, .1, .2, .3, u0, u1, .65, .75, .88, 1}), sorted({0, v0, v1, 1}), (0, 0, -1), HAM, r=.006, deep=.02, hole=(u0, u1, v0, v1))
    radio_slot(bx_, by_, bz_, STL); fr = lambda a, b, w_, h__: loft([[(bx_ + a + x, by_ + b + y, bz_ + e) for x, y in rc(0, 0, w_ - q, h__ - q)] for e, q in ((.008, 0), (.0005, 0), (-.0015, .003))], BLK, sharp=25); [fr(0, k * .0475, .250, .019) for k in (1, -1)]; [fr(k * .1140, 0, .022, .076) for k in (1, -1)]; [screw((bx_ + a * .114, by_ + b * .047, bz_ - .001), '-z', .006) for a in (1, -1) for b in (1, -1)]
    TP = lambda x: .010 * smooth(.62, .80, abs(x)); sweep([(x, 1.2235, .905) for x in span(-.80, .80, 14)], [(-.026, .044), (-.030, .020), (-.026, -.018), (-.014, -.040), (.004, -.050), (.018, -.042), (.024, -.020), (.022, .044)], HID, out=(0, 1, 0), sharp=60)      # leather over horsehair
    [stitch([(x, 1.2475 - .0003, .888) for x in span(a, b, 6)], M('cloth', '#c9b98d'), .045, .024) for a, b in ((-.79, .10),)]; [lathe([(.008, .003), (.006, .0055), (.0004, .007)], (x, 1.205, .859), BRS, '-z', seg=8) for x in span(-.77, .06, 9)]
    with LIGHT(): binnacle(s, '#2e2f27', kind='part')
    # below the radio: a row of switches with their names, one under a red guard
    lay(lambda a, b, s_=0.: (a, b, fz(b) - s_), v3([0, 0, -1]), rc(bx_, 1.017, .250, .046, .006), .004, BLK); T_ = lambda x, y, e=0.: (x, y, fz(y) - .004 - e)
    for i in range(5):
        x = bx_ + .092 - i * .046; lathe([(.009, 0), (.009, .003), (.005, .006)], T_(x, 1.012), STL, '-z', seg=8); rod(T_(x, 1.012, .004), T_(x, 1.012 + (.010 if i % 2 else -.010), .022), .003, STL, 6); ball(.0042, T_(x, 1.012 + (.010 if i % 2 else -.010), .023), STL, seg=7); box((.028, .006, .0024), T_(x, 1.034, .0010), WHT, r=0)
    x = bx_ - .092; [box((.003, .032, .020), T_(x + k * .012, 1.012, .010), REDP, r=0) for k in (1, -1)]; box((.027, .034, .003), T_(x, 1.013, .029), REDP, (8, 0, 0), r=0)
    for i, q in enumerate(('#2f6b46', '#b5701f', '#8a2a1c')): x = bx_ + .075 - i * .034; lathe([(.010, 0), (.010, .005), (.0075, .006)], (x, 1.179, fz(1.179)), STL, '-z', seg=10); lathe([(.0075, .005), (.005, .010), (.0004, .012)], (x, 1.179, fz(1.179)), M('plastic', q), '-z', seg=8)
    lathe([(.018, 0), (.018, .006), (.013, .008), (.013, .004)], (bx_ - .062, 1.179, fz(1.179)), STL, '-z', seg=14); lathe([(.0125, .004), (.0125, .013), (.010, .015), (.0004, .015)], (bx_ - .062, 1.179, fz(1.179)), REDP, '-z', seg=12)
    # a fan for whoever sits on the right, a clock that has stopped, a bar to hold on to
    P0_ = (-.175, 1.150); lathe([(.046, 0), (.050, .004), (.050, .014), (.042, .018), (.040, .010)], (*P0_, fz(1.15)), STL, '-z', seg=20); lathe([(.041, .0078), (.0004, .0078)], (*P0_, fz(1.15)), BLK, '-z', seg=18); [box((.078 * math.sqrt(1 - (i / 3.2) ** 2), .009, .002), (P0_[0], P0_[1] + i * .0125, fz(1.15) - .011), HAM, (35, 0, 0), r=0) for i in range(-2, 3)]
    ck = (-.300, 1.150, fz(1.15)); lathe([(.043, 0), (.046, .003), (.046, .018), (.040, .022), (.037, .020), (.037, .010)], ck, BRS, '-z', seg=22); lathe([(.0375, .010), (.0004, .010)], ck, M('matte', '#e2dcc4'), '-z', seg=20); [box((.0016, .006 if i % 3 else .010, .0008), (ck[0] + sin(i * PI / 6) * .031, ck[1] + cos(i * PI / 6) * .031, ck[2] - .0106), BLK, (0, 0, -i * 30), r=0) for i in range(12)]; [box((w_, l_, .0008), (ck[0] + sin(a) * l_ * .45, ck[1] + cos(a) * l_ * .45, ck[2] - .0118), BLK, (0, 0, -math.degrees(a)), r=0) for a, l_, w_ in ((-.9, .018, .003), (1.15, .027, .002))]; lathe([(.037, .0195), (.020, .0215), (.0004, .022)], ck, M('glass', '#cfd8d2', 'lens'), '-z', seg=16)
    grab((-.145, 1.055, fz(1.055)), (-.345, 1.055, fz(1.055)), (0, 0, -1), .046, .010); T3 = M('cloth', '#2d2b26'); [ring(.0105, .0022, (-.20 - i * .017, 1.055, fz(1.055) - .046), T3, 'x', seg=8, n=4) for i in range(6)]
    # the wireless on the right: a green box on rubber feet, with everything on its face
    wx, wy, wz = -.575, 1.085, .835; W3 = M('matte', '#4d5340'); loft([[(wx + p, wy + q, wz + e) for p, q in round_rect(.30 - k_, .195 - k_, .012, 2)] for e, k_ in ((.050, 0), (-.060, 0), (-.066, .008))], W3, sharp=30); wf = wz - .066
    lay(lambda a, b, s_=0.: (wx + a, wy + b, wf - s_), v3([0, 0, -1]), rc(0, 0, .272, .168, .008), .0025, BLK)
    dl = (wx + .070, wy + .030, wf - .002); lathe([(.042, 0), (.044, .004), (.040, .008), (.038, .003)], dl, STL, '-z', seg=20); lathe([(.0385, .003), (.0004, .003)], dl, M('matte', '#d9cfa4'), '-z', seg=18); [box((.0014, .008, .0006), (dl[0] + sin(a) * .030, dl[1] + cos(a) * .030, dl[2] - .0036), BLK, (0, 0, -math.degrees(a)), r=0) for a in span(-2.2, 2.2, 12)]; box((.0018, .030, .0008), (dl[0] - .008, dl[1] + .010, dl[2] - .0044), REDP, (0, 0, 38), r=0)
    for i in range(5): box((.090, .004, .004), (wx - .065, wy + .055 - i * .010, wf - .0035), W3, r=0)
    for i, (x, r) in enumerate(((.100, .013), (.058, .010), (.022, .010), (-.030, .016), (-.090, .013))): lathe([(r * 1.1, 0), (r * 1.1, .002), (r * .8, .003), (r * .78, .014), (r * .6, .016), (.0004, .016)], (wx + x, wy - .050, wf - .002), M('plastic', '#17160f'), '-z', seg=12); box((.0015, r * .8, .001), (wx + x, wy - .050 + r * .3, wf - .0185), WHT, r=0)
    [tube([(wx + .125 * k, wy + .070, wf - .001), (wx + .125 * k, wy + .070, wf - .026), (wx + .125 * k, wy - .070, wf - .026), (wx + .125 * k, wy - .070, wf - .001)], .005, STL, seg=6, res=2) for k in (1, -1)]
    [cyl(.016, .022, (wx + a * .11, wy - .108, wz + b), RUB, seg=10) for a in (1, -1) for b in (-.045, .03)]; box((.34, .010, .16), (wx, wy - .124, wz + .005), IRN, r=.002); [plate([(0, 0), (.13, 0), (0, -.10)], .006, (wx + k * .150, wy - .128, wz + .075), IRN, (0, 90, 0), r=0) for k in (1, -1)]
    # its telephone in a clip on the wall, on a curly wire
    n, P = face(((-Xh, Yb, zB), (-Xh, Yb, zF), (-Xs, Yr, .58), (-Xs, Yr, -.74)), (-1, .3, 0)); hs = lambda a, b, d: v3(P(.66 + a, .130 + b, -.030 - d)); tube([hs(-.07, .0, .030), hs(-.05, .0, .040), hs(.05, 0, .040), hs(.07, 0, .030)], .011, BLK, seg=8, res=2); [lathe_n(hs(k * .078, 0, .034), -n, [(.020, -.012), (.024, -.006), (.024, .008), (.018, .012), (.0004, .010)], BLK, 12) for k in (1, -1)]; [box((.030, .046, .016), hs(k * .035, 0, .014), IRN, (0, 0, LEAN), r=0) for k in (1, -1)]
    a_, b_ = hs(-.09, -.01, .03), v3([wx - .10, wy + .10, wz - .02]); mid_ = (a_ + b_) / 2 - v3([0, .13, -.02]); CU = [a_ * (1 - t) ** 2 + mid_ * 2 * t * (1 - t) + b_ * t * t for t in span(0, 1, 73)]; tube([p + v3([0, cos(i * PI / 3), sin(i * PI / 3)]) * .0085 for i, p in enumerate(CU)], .0022, BLK, seg=4, res=1, smooth_=False)
    # wires: a bundle under the board, up the pillar, along the roof to two lamps
    for i, q in enumerate(('#26241f', '#8a3527', '#26241f', '#a88a3a')): tube([(-.70 + i * .006, 1.22, .80), (-.735 + i * .008, 1.26, .800), (-.655 + i * .009, 1.60, .640), (-.592 + i * .010, 1.832, .505), (-.59 + i * .010, 1.846, .36), (-.592 + i * .010, 1.846, -.60)], .0042, M('plastic', q), seg=5, res=3); tube([(.50, .985 - i * .009, .905 + i * .004), (.20, .955 - i * .008, .915), (-.10, .957 - i * .008, .910), (-.40, .950 - i * .008, .915), (-.66, .98, .90)], .0045, M('plastic', q), seg=5, res=3)
    [box((.052, .016, .014), p, IRN, r=0) for p in ((-.577, 1.850, .20), (-.577, 1.850, -.30))]; [caged(p, 'y', -1, .040, .062) for p in ((-.575, 1.855, .0), (.575, 1.855, .0))]
    caged((0, 1.075, zB + .036), 'z', 1, .040, .060)
    # ---- the walls inside: posts with holes, leather and canvas
    with half():
        n, P = face(((Xl, Yf, zB), (Xl, Yf, zF), (Xh, Yb, zF), (Xh, Yb, zB)), (1, -.2, 0)); n2, P2 = face(((Xh, Yb, zB), (Xh, Yb, zF), (Xs, Yr, .58), (Xs, Yr, -.74)), (1, .3, 0)); mz = (zB + zF) / 2
        quilt_(P, -n, zB + .075 - mz, d0 - .075 - mz, .13, .74, .0262, M('leather', '#5e3a26'), 7, 0)      # a mat against splinters behind the rear seats' elbows
        sweep([P(z - mz, .795, -.024) for z in (zB, zF)], [(-.002, -.027), (.010, -.022), (.010, .022), (-.002, .027)], INN, out=tuple(-n), sharp=30); rivets(P(zB + .05 - mz, .795, -.034), P(zF - .05 - mz, .795, -.034), 8, -n, rad=.007, mat=INN)      # the belt where the two halves meet
        for u in (-.70, .02, .60): sweep([P2(u, .03, -.0245), P2(u - .02 * (u > .5), .655, -.0245)], [(-.002, -.020), (.022, -.020), (.022, -.016), (.004, -.014), (.004, .014), (.022, .016), (.022, .020), (-.002, .020)], INN, out=tuple(-n2), sharp=30); [lathe_n(P2(u, b, -.0282), -n2, [(.010, .0004), (.0004, .0006)], BLK, 9) for b in (.12, .24, .36, .48)]
        for z, w_ in ((-.42, .32), (.36, .28)):                                  # over every slit a roll for the forehead, under it a ledge for the elbows
            sweep([P2(z + a * w_ / 2, .402, -.040) for a in (-1, -.94, .94, 1)], [(c_ * .020, s_ * .024) for c_, s_ in [(cos(t), sin(t)) for t in span(0, TAU, 9)[:-1]]], HID, out=tuple(-n2), sharp=70); [rivet(P2(z + a * w_ * .5 + a * .004, .402, -.040), way(P2, n2)[0] * a, .010, BRS) for a in (1, -1)]
            sweep([P2(z + a * (w_ / 2 + .005), .285, -.024) for a in (-1, 1)], [(-.002, -.012), (.014, -.006), (.014, .004), (-.002, .006)], INN, out=tuple(-n2), sharp=30)
            lathe_n(P2(z - w_ / 2 - .03, .34, -.024), -n2, [(.016, 0), (.016, .008), (.006, .010), (.006, .020)], IRN, 10); rod(P2(z - w_ / 2 - .03, .34, -.040), P2(z - w_ / 2 - .03, .29, -.046), .005, IRN, 6); ball(.008, P2(z - w_ / 2 - .03, .285, -.046), REDP, seg=7)      # the handle that drops the lid
        tube([P2(-.76, .60, -.024), P2(-.76, .60, -.075), P2(-.30, .60, -.075), P2(-.30, .60, -.024)], .010, STL, seg=7, res=2); tube([P2(.22, .60, -.024), P2(.22, .60, -.070), P2(.50, .60, -.070), P2(.50, .60, -.024)], .010, STL, seg=7, res=2)      # rails under the roof
    n2, P2 = face(((Xh, Yb, zB), (Xh, Yb, zF), (Xs, Yr, .58), (Xs, Yr, -.74)), (1, .3, 0)); m2, Q2 = face(((-Xh, Yb, zB), (-Xh, Yb, zF), (-Xs, Yr, .58), (-Xs, Yr, -.74)), (-1, .3, 0))
    # hanging from the rails: a scarf somebody's mother knitted, field glasses, a mug
    sheet(lambda u, v: v3(P2(-.44 + (u - .5) * .13 + .012 * sin(v * 9), .612 - .30 * abs(v - .42) * 1.0, -.075 + (.0105 if v < .42 else -.0105) * smooth(0, .10, abs(v - .42)) - .004 * sin(u * 25))), 7, [0, .15, .3, .40, .42, .44, .55, .7, .85, 1], tuple(-n2), M('plaid', '#b04a35'), r=.002, deep=.004, back=M('plaid', '#b04a35'))
    q = v3(Q2(-.60, .50, -.080)); tube([v3(Q2(-.60, .600, -.088)), q + v3([.0, .02, -.03]), q + v3([.0, .02, .03]), v3(Q2(-.60, .600, -.088))], .003, STR, seg=4, res=2, closed=False); [lathe([(.0004, -.052), (.022, -.050), (.024, -.030), (.017, -.012), (.018, .030), (.022, .036), (.022, .046), (.0004, .048)], q + v3([.0, -.03, k * .031]), BLK, seg=12) for k in (1, -1)]; [box((.012, .010, .050), q + v3([0, e, 0]), BLK, r=0) for e in (-.045, -.01)]
    q = v3(Q2(-.40, .535, -.082)); lathe([(.032, -.042), (.036, -.038), (.036, .040), (.034, .041), (.033, -.034), (.0004, -.036)], q, M('chrome', '#d8d2c2'), seg=14); tube([q + v3([0, .028, .034]), q + v3([0, .030, .058]), q + v3([0, -.012, .058]), q + v3([0, -.022, .034])], .004, M('chrome', '#d8d2c2'), seg=5, res=2); tube([q + v3([0, .012, .058]), q + v3([.0, .055, .050]), v3(Q2(-.375, .609, -.075))], .0025, STL, seg=4, res=2)
    # ---- behind: a second wall of green sheet with ribs, a rack of brass between the seats, a tin with a cross, an extinguisher
    n, P = arm(((-.72, .485, zB + .034), (.72, .485, zB + .034), (.86, Yb, zB + .034), (-.86, Yb, zB + .034)), (0, 0, 1), mat=INL, step=.4, bare=True, hem=.006); [sweep([P(x, .02, 0), P(x * 1.06, .74, 0)], [(-.002, -.018), (.014, -.010), (.014, .010), (-.002, .018)], INL, out=(0, 0, 1), sharp=30) for x in (-.64, -.20, .20, .64)]; sweep([P(-.84, .72, 0), P(.84, .72, 0)], [(-.002, -.016), (.020, -.012), (.020, .012), (-.002, .016)], INN, out=(0, 0, 1), sharp=30)
    for i in range(3): shell_((-.088 + i * .088, .612, -.760), .345, .036)
    for i in range(2): shell_((-.044 + i * .088, .612, -.655), .345, .036)
    box((.30, .012, .23), (0, .606, -.712), WD, r=0); [box((.30, .055, .012), (0, .625, z), WD, r=.002) for z in (-.600, -.826)]; [box((.012, .055, .23), (k * .146, .625, -.712), WD, r=.002) for k in (1, -1)]
    for yy in (.80,): tube([(-.136, yy, -.846), (-.136, yy, -.71), (-.095, yy, -.603), (.095, yy, -.603), (.136, yy, -.71), (.136, yy, -.846)], .007, STL, seg=6, res=1); sweep([(-.139, yy, -.80), (-.143, yy, -.71), (-.102, yy, -.594), (.102, yy, -.594), (.143, yy, -.71), (.139, yy, -.80)], [(0, -.012), (.003, -.012), (.003, .012), (0, .012)], STR, out=lambda i, p: (p[0], 0, p[2] + .72), sharp=30)
    box((.20, .14, .036), (-.42, 1.165, zB + .052), WHT, r=.008); [box(z, (-.42, 1.165, zB + o_), M('plastic', '#a5342a'), r=0) for z, o_ in (((.066, .022, .004), .0702), ((.022, .066, .004), .0716))]; box((.030, .016, .008), (-.42, 1.236, zB + .066), STL, r=0)
    # ammunition for whoever has to feed the gun, left and right by the wall
    for i in range(2):
        z = -.42 + i * .19; tin(-.628, .486, z, .125, .170, .165)
    # pinned up: a photograph is not needed to know what it says
    n, P = face(((-Xh, Yb, zF), (Xh, Yb, zF), (Xs, Yr, .58), (-Xs, Yr, .58)), (0, .5, 1)); I = lambda a, b, d: P(a, b, -.0255 - d)
    for k in (1, -1):
        sweep([I(k * .38 + x, .433, .018) for x in (-.275, -.262, .262, .275)], [(cos(t) * .022 * (1 if cos(t) > 0 else .8), sin(t) * .026) for t in span(0, TAU, 10)[:-1]], HID, out=tuple(-n), sharp=70); stitch([I(k * .38 + x, .433, .0408) for x in span(-.25, .25, 8)], M('cloth', '#c9b98d'), .024, .014, out=tuple(-n)); [rivet(I(k * .38 + e * .277, .433, .018), (e, 0, 0), .011, BRS) for e in (1, -1)]
        sweep([I(k * .38 + x, .268, 0) for x in (-.27, .27)], [(-.002, -.014), (.018, -.006), (.018, .004), (-.002, .008)], INN, out=tuple(-n), sharp=30); lathe_n(I(k * .38 - k * .30, .34, 0), -n, [(.018, 0), (.018, .008), (.007, .010), (.007, .022)], IRN, 10); rod(I(k * .08, .34, .018), I(k * .08, .275, .026), .006, IRN, 6); ball(.010, I(k * .08, .268, .026), REDP, seg=8)
        sweep([I(k * .74, .06, 0), I(k * .60, .70, 0)], [(-.002, -.018), (.020, -.012), (.020, .012), (-.002, .018)], INN, out=tuple(-n), sharp=30)
    lay(lambda a, b, s_=0.: I(a, b, s_), -n, [(-.040, .065), (.040, .070), (.036, .180), (-.044, .175)], .0012, M('matte', '#d9cda6'), bev=.0004); [lay(lambda a, b, s_=0.: I(a, b, s_), -n, rc(-.004 * (i % 2), .088 + i * .014, .056 - .012 * (i == 0), .0030), .0010, M('matte', '#6a5c46'), s=.0022, bev=.0004) for i in range(6)]; [lathe_n(I(x, .170, .001), -n, [(.006, 0), (.005, .004), (.0004, .005)], REDP, 7) for x in (-.034, .028)]
    lay(lambda a, b, s_=0.: I(a, b, s_), -n, [(.075, .085), (.150, .080), (.153, .128), (.078, .133)], .0012, M('matte', '#cfc6ae'), bev=.0004); lay(lambda a, b, s_=0.: I(a, b, s_), -n, [(.081, .091), (.144, .086), (.147, .122), (.084, .127)], .0010, M('matte', lambda p, n: mix('#8e9a8f', '#5a4a38', smooth(.02, .0, p[1] % .05))), s=.0022, bev=.0004)
    # under the roof: crosswise ribs, canvas between them, straps for the one who stands
    with half(): tube([(.53, 1.853, .36), (.53, 1.74, .33), (.53, 1.66, .315), (.53, 1.74, .30), (.53, 1.853, .27)], .006, STR, seg=5, res=3); ring(.040, .007, (.53, 1.630, .315), M('plastic', '#d2c49a'), 'x', seg=14, n=6)
    sweep([(-.58, 1.853, .46), (.58, 1.853, .46)], [(-.002, -.025), (.020, -.025), (.020, -.020), (.004, -.018), (.004, .018), (.020, .020), (.020, .025), (-.002, .025)], INN, out=(0, -1, 0), sharp=30)
    lathe([(.0004, .0), (.030, .0), (.034, .006), (.034, .040), (.030, .046)], (.36, 1.800, .47), BLK, seg=12); lathe([(.024, -.001), (.0004, -.001)], (.36, 1.800, .47), M('glass', '#35504c', 'lens'), seg=10)      # the lower end of the periscope

    # ---- the door: the lower half of the side, straps for hinges, a lever; inside a bag full of maps
    with at('doorL'):
        n, P = arm(((Xl, Yf + .008, d0), (Xl, Yf + .008, d1), (Xh, Yb - .008, d1), (Xh, Yb - .008, d0)), (1, -.2, 0), inn=INL, t=.028)
        lay(P, n, rc(-.03, .40, .64, .54, .06), .010, PA(), bolts=[(-.03 + a * .28, .40 + b * .22) for a in (-1, 0, 1) for b in (-1, 1)] + [(-.03 + a * .28, .40) for a in (-1, 1)], rad=.012); rivets(P(-.40, .035), P(.40, .035), 6, n); rivets(P(-.40, .77), P(.40, .77), 6, n); letters('17', P(.12, .33, .0122), .20, WHT, (LEAN0, 90, 0), .0012, space=1.02)
        lay(P, n, rc(-.33, .60, .070, .12, .012), .008, IRN, s=.008, bolts=[(-.33 + a * .022, .60 + b * .045) for a in (1, -1) for b in (1, -1)], rad=.006, bmat=STL); lathe_n(P(-.33, .60, .016), n, [(.020, 0), (.020, .012), (.014, .020), (.0004, .021)], IRN, 12); tube([P(-.33, .60, .030), P(-.29, .60, .046), P(-.17, .59, .046)], .010, IRN, seg=8, res=2)
        for y in (.15, .65): lay(P, n, [(.10, y - .016), (.405, y - .032), (.405, y + .032), (.10, y + .016), (.085, y)], .010, IRN, s=.008, bolts=[(x, y) for x in (.13, .22, .31, .38)], rad=.010, bmat=STL); rod(P(.428, y - .055, .012), P(.428, y + .055, .012), .015, IRN, 10)
        # inside
        Z_ = lambda a, b, s_=0.: P(a, b, -.0305 - s_); [sweep([Z_(*a), Z_(*b)], [(-.002, -.014), (.010, -.014), (.010, .014), (-.002, .014)], INL, out=tuple(-n), sharp=30) for a, b in (((-.41, .03), (-.41, .77)), ((.41, .03), (.41, .77)), ((-.40, .03), (.40, .03)), ((-.40, .765), (.40, .765)))]
        bow = lambda u, v: Z_(lerp(-.30, .30, u), lerp(.09, .37 - .02 * sin(u * PI), v), .002 + .058 * smooth(0, .14, u) * smooth(1, .86, u) * (.35 + .65 * sin(min(1, v * 1.1) * PI / 2)) + .004 * sin(u * 21) * v); sheet(bow, [0, .05, .14, .3, .5, .7, .86, .95, 1], 5, tuple(-n), CAN, r=.003, deep=.006); sweep([bow(u, 1) for u in span(.0, 1, 9)], [(-.004, -.010), (.004, -.010), (.004, .006), (-.004, .006)], STR, out=tuple(-n), sharp=40); [lathe_n(bow(u, .06), -n, [(.008, .000), (.007, .004), (.0004, .006)], BRS, 8) for u in (.02, .33, .66, .98)]
        for i, (a, r_, h_, q) in enumerate(((-.20, .020, .47, '#d8cba0'), (-.155, .017, .43, '#cfc4a6'), (-.10, .021, .50, '#b9a77d'))): p0, p1 = v3(Z_(a, .13, .030)), v3(Z_(a + .02 * (i - 1), h_, .034)); d_ = unit(p1 - p0); L_ = float(np.linalg.norm(p1 - p0)); lathe_n(p0, d_, [(r_, 0), (r_, L_), (r_ * .85, L_ + .0005), (r_ * .82, L_ - .02), (r_ * .5, L_ - .02), (r_ * .45, L_), (r_ * .25, L_), (.0004, L_ - .02)], M('matte', q), 10)
        p0 = v3(Z_(.12, .14, .034)); lathe_n(p0, unit(v3(Z_(.12, .5, .034)) - p0), [(.0004, 0), (.030, .0), (.032, .006), (.032, .19), (.026, .225), (.012, .250), (.011, .300), (.013, .302), (.013, .312), (.0004, .314)], M('plastic', '#3a4628'), 12); pad((.10, .13, .030), Z_(.215, .335, .036), M('leather', '#8a5a34'), (0, 90, 0), r=.4, n=2)      # maps, a bottle, somebody's gloves
        lathe_n(Z_(-.33, .60), -n, [(.018, 0), (.018, .010), (.010, .014), (.010, .030)], IRN, 10); tube([Z_(-.33, .60, .026), Z_(-.31, .60, .034), Z_(-.20, .59, .034)], .009, IRN, seg=7, res=2); ball(.013, Z_(-.195, .59, .034), REDP, seg=9); rod(Z_(-.33, .60, .008), Z_(-.40, .60, .008), .010, STL, 8)
        pad((.040, .050, .30), Z_(.02, .665, .022), HID, (0, 0, -LEAN0), r=.35, n=3); [rivet(Z_(.02 + k * .12, .665, .042), -n, .008, BRS) for k in (1, -1)]; tube([Z_(.02 - .12, .64, .03), Z_(.02 - .10, .56, .032), Z_(.02 + .10, .56, .032), Z_(.02 + .12, .64, .03)], .007, STR, seg=6, res=3)      # a rest for the arm and a strap to pull

    # ---- the lid over the engine: two rows of cowls, ribs below
    with at('hood'):
        q = lambda x, z: (x, hy + .006, z); a, b = hw / 2 - .002, hd / 2 - .002
        n, P = arm((q(-a, hz - b), q(a, hz - b), q(a, hz + b), q(-a, hz + b)), (0, 1, 0), holes=[(k * .25, .20 + i * .125, .37, .042, .012) for k in (1, -1) for i in range(5)], hem=.018)
        for k in (1, -1):
            for i in range(5): z = hz - b + .20 + i * .125; sheet(lambda u, v, z=z: [k * .25 + (u - .5) * (.41 - .012 * v), hy + .006 + .034 * sin(v * PI * .5) * smooth(0, .035, u) * smooth(1, .965, u), z + .046 - .088 * v], [0, .035, .965, 1], [0, .33, .66, 1], (0, 1, .4), PA(), r=.002, deep=.005, back=IRN)
        lay(P, n, rc(0, .50, .075, .90, .012), .008, PA()); rivets(P(0, .09, .008), P(0, .91, .008), 8, n); rivets(P(-a + .04, .03), P(a - .04, .03), 6, n); [rivets(P(k * (a - .025), .08), P(k * (a - .025), 2 * b - .08), 8, n) for k in (1, -1)]
        grab(P(-.09, .095), P(.09, .095), n); [(lay(P, n, rc(x, 2 * b - .085, .07, .15, .014), .010, IRN, bolts=[(x, 2 * b - .13), (x, 2 * b - .08)], rad=.010, bmat=STL), rod(P(x - .06, 2 * b - .004, .008), P(x + .06, 2 * b - .004, .008), .013, IRN, 9)) for x in (-.34, .34)]
        [lay(P, n, rc(x, .040, .05, .07, .010), .012, IRN) for x in (-.36, .36)]; [lathe_n(P(x, .045, .012), n, [(.014, 0), (.014, .010), (.008, .014), (.0004, .015)], STL, 9) for x in (-.36, .36)]
        for x in (-.47, 0, .47): sweep([(x, hy - .0135, hz - b + .06), (x, hy - .0135, hz + b - .06)], [(-.022, -.018), (-.018, -.018), (-.004, -.010), (.0, -.018), (.0005, .018), (-.004, .010), (-.018, .018), (-.022, .018)], IRN, out=(0, 1, 0), sharp=30)
        [sweep([(-.46, hy - .0135, z), (.46, hy - .0135, z)], [(-.014, -.014), (.0005, -.014), (.0005, .014), (-.014, .014)], IRN, out=(0, 1, 0), sharp=30) for z in (hz - b + .075, hz + b - .075)]

    # ---- bumpers, lamps, seats
    w, h_, dd = s.S['bumperF']['size']; x, y, z = s.S['bumperF']['at']
    with at('bumperF', 'trim'):
        bz = lambda q: z + .012 - .060 * abs(q) ** 6; sweep([(q * w * .5, y, bz(q)) for q in span(-1, 1, 14)], [(.030, -.062), (.022, -.050), (.022, -.028), (.030, -.016), (.030, .016), (.022, .028), (.022, .050), (.030, .062), (.022, .083), (-.030, .083), (-.030, .072), (.014, .072), (.014, -.072), (-.030, -.072), (-.030, -.083), (.022, -.083)], IRN, out=(0, 0, 1), sharp=30)
        for k in (1, -1): box((.055, .13, .17), (k * .30, y, z - .062), IRN, r=.004); [rivet((k * .30 + a_, y + b_, z + .042), (0, 0, 1), .013, STL) for a_ in (.0,) for b_ in (0,)]; plate([(-.05, 0), (.03, 0), (.03, .10)], .008, (k * .3315, y - .04, z - .055), IRN, (0, 90, 0), r=0)
        for k in (1, -1): [mesh([(k * w * .5 * q0_, y + c0_, bz(q0_) + .0325), (k * w * .5 * q1_, y + c0_, bz(q1_) + .0325), (k * w * .5 * q1_, y + c1_, bz(q1_) + .0325), (k * w * .5 * q0_, y + c1_, bz(q0_) + .0325)], [[0, 1, 2, 3], [3, 2, 1, 0]], WHT) for q0_, q1_, c0_, c1_ in ((.80, .85, -.015, .015), (.88, .93, -.015, .015))]
        lathe([(.022, 0), (.022, .008), (.0004, .010)], (0, y, z + .040), STL, 'z', seg=10); box((.10, .055, .012), (0, y, z + .038), IRN, r=.002)
    with LIGHT(): headlamp(s, 'lampL', .078, rim=IRN, bars=False)
    x, y, z = s.S['lampL']['at']
    with at('lampL'):
        C1 = lambda r_, t, e: (x + r_ * cos(t), y + r_ * sin(t), z + e); [tube([C1(.090, t, .0), C1(.092, t, .055), C1(.055, t, .085), C1(.0, t, .090)], .0042, IRN, seg=5, res=2) for t in (0, PI / 2, PI, PI * 1.5)]; tube([C1(.092, t, .050) for t in span(0, TAU, 20)[:-1]], .0042, IRN, seg=5, res=1, closed=True); tube([C1(.090, t, .0) for t in span(0, TAU, 20)[:-1]], .0065, IRN, seg=5, res=1, closed=True); tube([C1(.054, t, .084) for t in span(0, TAU, 14)[:-1]], .0036, IRN, seg=5, res=1, closed=True)      # a basket before the glass
        sweep([C1(.099, t, .030) for t in span(.10 * PI, .90 * PI, 9)], [(-.004, -.045), (.003, -.045), (.003, .052), (-.004, .052)], PA(), out=lambda i, p: (p[0] - x, p[1] - y, 0), sharp=30)      # and a peak over it
        loft([[(x + p, y - .098, z - .02 + q_) for p, q_ in round_rect(.034, .030, .008, 2)], [(x + p, y - .066, z - .02 + q_) for p, q_ in round_rect(.050, .042, .010, 2)]], IRN, sharp=30); lathe_n((x, y + .02, z - .072), (0, 0, -1), [(.014, -.002), (.014, .010), (.008, .014)], RUB, 9); tube([(x, y + .02, z - .080), (x, y - .01, z - .105), (x + .005, y - .09, z - .06)], .005, RUB, seg=6, res=2)
    w, h_, d = s.S['seatL']['size']; x0, y0, z0 = s.S['seatL']['at']; B = y0 - h_ / 2; OX, OX2, PIP = M('leather', '#6f3526'), M('leather', '#7d4430'), M('leather', '#c7b184'); rotp = lambda p, c_, a: (lambda a: (c_[0] + p[0], c_[1] + p[1] * cos(a) - p[2] * sin(a), c_[2] + p[1] * sin(a) + p[2] * cos(a)))(math.radians(a))
    with at('seatL'):                                                      # a pan of pressed steel on two coils, stuffed leather in it
        [sweep([(x0 + k * .15, B + .0, z0 + q) for q in (-.20, .21)], [(0, -.016), (.026, -.012), (.026, .012), (0, .016)], IRN, out=(0, 1, 0), sharp=30) for k in (1, -1)]; box((.35, .012, .36), (x0, B + .032, z0), IRN, r=.003); rod((x0 + .10, B + .034, z0 + .17), (x0 + .10, B + .040, z0 + .235), .006, STL, 6); ball(.013, (x0 + .10, B + .040, z0 + .240), REDP, seg=8)
        for k in (1, -1): [tube([(x0 + k * .105 + .036 * cos(t), B + .038 + .152 * t / 30, z0 + e + .036 * sin(t)) for t in span(0, 30, 28)], .0052, STL, seg=3, res=1) for e in (.10, -.10)]
        c0 = (x0, B + .235, z0 + .015); on1 = lambda a, b, e: rotp((a, b, e), c0, -5); c1 = (x0, B + .270, z0 - .165); on2 = lambda a, b, e: rotp((a, b, e), c1, -10)
        PN = M('matte', lambda p, n: mix('#4c553f', '#2f3228', smooth(.5, .7, noise(p[0] * 9, p[1] * 9, p[2] * 9)))); sheet(lambda u, v: on1((1 - 2 * u) * .222, -.052 + .062 * smooth(.62, 1, abs(2 * u - 1)) + .030 * smooth(.86, 1, abs(2 * v - 1)), lerp(-.205, .215, v)), [0, .08, .20, .5, .80, .92, 1], [0, .07, .5, .93, 1], (0, -1, 0), PN, r=.004, deep=.006, back=PN)
        f1, q1, r1, o1 = cushion([(-.195, -.040), (-.205, .0), (-.185, .040), (-.12, .050), (-.02, .046), (.09, .050), (.155, .056), (.195, .040), (.205, .005), (.195, -.036)], w * .90, on1, OX, OX2, 5, .055, .012, q0=.17, q1=.86, groove=.010)
        f2, q2, r2, o2 = cushion([(.000, -.005), (.040, .02), (.058, .09), (.058, .17), (.046, .27), (.040, .35), (.030, .395), (.0, .405), (-.022, .39), (-.030, .30), (-.030, .15), (-.024, .02)], w * .86, on2, OX, OX2, 0, .050, .010, across=(.10, .17, .24, .31, .38), q0=.04, q1=.50, groove=.011)
        for k in (1, -1): piping(f1, k * q1, .12, .88, r1, o1, PIP, .0036); piping(f2, k * q2, .02, .485, r2, o2, PIP, .0036)
        sheet(lambda u, v: on2((1 - 2 * u) * .205, lerp(-.02, .385, v), -.031 - .012 * (1 - (2 * u - 1) ** 2)), 4, [0, .33, .66, 1], (0, 0, -1), PN, r=.005, deep=.008, back=PN); [lathe_n(on2(a, b_, -.0445 + .012 * (a / .205) ** 2), v3(on2(0, 0, -1)) - v3(on2(0, 0, 0)), [(.022, .0), (.022, .003), (.018, .0035), (.016, .001), (.0004, .001)], BLK, 9) for a in (-.09, 0, .09) for b_ in (.10, .18, .26)]      # the pan of the back, with holes to make it lighter
        for k in (1, -1): plate([(-.19, -.03), (-.10, -.050), (.06, -.040), (.06, -.022), (-.10, -.005), (-.150, .10), (-.19, .115), (-.212, .06)], .006, (x0 + k * .2145, c0[1] + .010, z0), IRN, rot=(0, -90, 0), r=.0015); rivet((x0 + k * .2175, c0[1] - .012, z0 - .165), (k, 0, 0), .014, STL)
        BW = M('cloth', '#3a3a2c'); sweep([on1(a, b_, e) for a, b_, e in ((.215, .02, -.14), (.200, .070, -.10), (.10, .066, .02), (.03, .062, .05), (-.10, .066, .03), (-.200, .070, -.10), (-.215, .02, -.14))], round_rect(.004, .042, .001, 1), BW, out=(0, 1, .2)); box((.056, .012, .050), on1(.02, .070, .050), BRS, (-5, 0, 0), r=.003); box((.030, .005, .012), on1(.02, .078, .054), STL, (-5, 0, 0), r=0)
    x0, y0, z0 = s.S['seatBL']['at']; GR, GR2 = M('leather', '#4f5a3c'), M('leather', '#5b6646')
    with at('seatBL'):                                                     # a round one that turns, on a screw like a piano stool, for whoever stands up in the ring
        lathe([(.150, 0), (.150, .010), (.130, .016), (.060, .024), (.046, .040), (.046, .115), (.052, .120), (.052, .135), (.030, .138)], (x0, B, z0 + .01), IRN, seg=20); [rivet((x0 + .128 * cos(t), B + .012, z0 + .01 + .128 * sin(t)), (0, 1, 0), .012, STL) for t in span(0, TAU, 7)[:-1]]; [plate([(.044, .02), (.110, .02), (.044, .085)], .006, (x0, B, z0 + .01), IRN, (0, t, 0), r=0) for t in (30, 150, 270)]
        lathe([q_ for i in range(8) for q_ in ((.024, .136 + i * .009), (.0275, .1405 + i * .009))], (x0, B, z0 + .01), STL, seg=10); [rod((x0 + .046 * cos(t), B + .128, z0 + .01 + .046 * sin(t)), (x0 + .105 * cos(t), B + .128, z0 + .01 + .105 * sin(t)), .006, STL, 6) for t in (.6, .6 + PI)]; [ball(.012, (x0 + .108 * cos(t), B + .128, z0 + .01 + .108 * sin(t)), REDP, seg=8) for t in (.6, .6 + PI)]
        lathe([(.0004, .206), (.150, .206), (.186, .214), (.190, .224), (.186, .230)], (x0, B, z0 + .015), IRN, seg=24)
        nr = 32; RO = lambda r_, y_, dip=0.: [(x0 + r_ * cos(i / nr * TAU), B + y_ + dip * (abs(sin(i / nr * TAU * 4)) ** .6 - 1), z0 + .015 + r_ * sin(i / nr * TAU)) for i in range(nr)]; loft([RO(.182, .226), RO(.196, .240), RO(.200, .262), RO(.192, .284, .002), RO(.165, .303, .006), RO(.120, .311, .010), RO(.070, .309, .010), RO(.030, .302, .008), RO(.008, .297)], GR, sharp=75); tube(RO(.199, .247)[::2], .0035, PIP, seg=4, res=1, closed=True); lathe([(.016, .295), (.014, .301), (.0004, .304)], (x0, B, z0 + .015), GR2, seg=10)      # eight wedges sewn to a button
        for k in (1, -1): sweep([(x0 + k * .13, B + .212, z0 - .07), (x0 + k * .165, B + .222, z0 - .155), (x0 + k * .165, B + .30, z0 - .140 - .030), (x0 + k * .168, B + .52, z0 - .142)], [(-.004, -.016), (.004, -.016), (.004, .016), (-.004, .016)], IRN, out=(k, 0, 0), sharp=30)
        AR = lambda t, r_, y_: (x0 + r_ * sin(t), B + y_, z0 - .030 - r_ * .86 * cos(t)); sweep([AR(t, .200, .500) for t in span(-1.15, 1.15, 13)], [(-.006, -.055), (.010, -.066), (.024, -.052), (.030, 0), (.024, .052), (.010, .066), (-.006, .055)], GR, out=lambda i, p: (x0 - p[0], 0, z0 - .03 - p[2]), sharp=70); sweep([AR(t, .2115, .500) for t in span(-1.12, 1.12, 13)], [(-.003, -.052), (.003, -.052), (.003, .052), (-.003, .052)], IRN, out=lambda i, p: (p[0] - x0, 0, p[2] - z0 + .03), sharp=30)
        [tube([v3(AR(t, .1735, .500 + e)) for t in span(-1.13, 1.13, 15)], .003, PIP, seg=5, res=1) for e in (-.054, .054)]; [lathe_n(AR(t, .172, .5), v3([x0, 0, z0 - .03]) - v3([AR(t, .2, 0)[0], 0, AR(t, .2, 0)[2]]), [(.009, 0), (.008, .003), (.0004, .004)], GR2, 8) for t in (-.7, 0, .7)]; [rivet(v3(AR(k * .98, .215, .5)), v3(AR(k * .98, .3, 0)) - v3(AR(k * .98, .2, 0)), .010, STL) for k in (1, -1)]

    turret()


def quilt_(P, n, a0, a1, b0, b1, s, mat, nu, nv):
    """leather over wadding on a plate, sewn in channels, a brass nail at the corners"""
    f = lambda u, v: P(lerp(a0, a1, u), lerp(b0, b1, v), -(s + .003 + (.020 * abs(sin(u * nu * PI)) ** .55 + .004) * smooth(0, .06, v) * smooth(1, .94, v) * (1 - .7 * math.exp(-((v - .5) / .025) ** 2)))); sheet(f, [clamp((i + e) / nu) for i in range(nu) for e in (0, .14, .5, .86)] + [1], [0, .05, .45, .5, .55, .95, 1], tuple(n), mat, r=.004, deep=.004); [lathe_n(f(u, v), n, [(.009, -.001), (.008, .003), (.0004, .005)], BRS, 7) for u in (.03, .97) for v in (.025, .975)]
def tin(x, y, z, w, h, d):
    """a tin for cartridges: a lid with a folded edge, a handle, a clasp"""
    G_ = M('matte', lambda p, n: mix('#585d40', '#7a5a3a', smooth(.62, .78, noise(p[0] * 17, p[1] * 17, p[2] * 17)))); S_ = lambda k, h_: [(x + p * k, y + h_, z + q * k) for p, q in round_rect(w, d, .012, 2)]; loft([S_(.97, .0), S_(1, .006), S_(1, h * .30), S_(1.02, h * .32), S_(1.02, h * .40), S_(1, h * .42), S_(1, h * .86), S_(1.035, h * .865), S_(1.035, h * .97), S_(.98, h)], G_, sharp=35); tube([(x, y + h - .002, z - d * .28), (x, y + h + .024, z - d * .26), (x, y + h + .024, z + d * .26), (x, y + h - .002, z + d * .28)], .005, IRN, seg=5, res=2); box((w * .42, .050, .006), (x, y + h * .82, z + d / 2 + .005), IRN, r=0); box((w * .8, .012, .001), (x, y + h * .55, z + d / 2 + .0012), M('matte', '#c79a35'), r=0)


def turret():
    """eight plates that lean in, open above; it all turns with the gunner ('swivel'), and what goes up and down with the gun ('arms') hangs from pins beside their eyes"""
    ox, oy, oz = TU; ey = oy + EY; A = lambda i, r, y: (ox + r * sin(PI / 8 + i * PI / 4), y, oz + r * cos(PI / 8 + i * PI / 4)); r0, r1, y0, y1 = .555, .462, oy + .030, oy + .345; WHT = M('matte', '#d8d2bd')
    with at('turret'):                                                     # the ring that stays on the roof
        lathe([(.430, .0), (.430, .040), (.448, .044), (.520, .044), (.528, .036), (.528, .0)], (ox, oy + .006, oz), IRN, seg=40, smooth_=30); [rivet((ox + .524 * cos(a), oy + .024, oz + .524 * sin(a)), (cos(a), 0, sin(a)), .010, STL) for a in span(0, TAU, 17)[:-1]]
    with at('turret:swivel'):
        lathe([(.442, .052), (.442, .068), (.545, .068), (.556, .060), (.556, .052)], (ox, oy, oz), IRN, seg=40, smooth_=30)
        for i in range(8):                                                 # plate i stands between corner i-1 and i; plate 0 looks ahead and is cut open for the gun
            a, b, c, d = A(i - 1, r0, y0 + .03), A(i, r0, y0 + .03), A(i, r1, y1), A(i - 1, r1, y1); m = PI / 4 * i; out = (sin(m), .3, cos(m))
            if i == 0:
                for k in (1, -1):
                    x0, x1, x2, x3 = .085 * k, abs(a[0]) * k, abs(c[0]) * k, .085 * k; n, P = arm(((x0, a[1], a[2]), (x1, a[1], a[2]), (x2, c[1], c[2]), (x3, c[1], c[2])), out, inn=INN, t=.022); rod((k * .085, a[1], a[2] + .002), (k * .085, c[1], c[2] + .002), .011, PA(), 8); [rivet((k * q, lerp(a[1], c[1], .5) + e, lerp(a[2], c[2], .5) - e * .30), n, .010) for q, e in ((.125, -.10), (.125, .10))]
                continue
            n, P = arm((a, b, c, d), out, inn=INN, t=.022, holes=[(0, .17, .17, .05, .012)] if i in (2, 6) else ()); rivets(P(-.17, .035), P(.17, .035), 4, n, rad=.010); rivets(P(-.14, .285), P(.14, .285), 3, n, rad=.010)
            if i in (2, 6): visor(P, n, .22, .085, .215, 70, dogs=False); lay(P, n, rc(0, .128, .21, .020, .005), .012, PA())
            if i in (1, 7): lay(P, n, rc(0, .16, .24, .15, .03), .010, PA(), bolts=[(a_ * .09, .16 + b_ * .05) for a_ in (1, -1) for b_ in (1, -1)], rad=.009)
            if i == 4:
                blk(P, 0, .148, 0, .34, .164, .150, PA(), bev=.008, taper=.97); blk(P, 0, .243, 0, .355, .022, .160, PA(), bev=.005); [blk(P, k * .11, .215, .148, .026, .060, .012, IRN) for k in (1, -1)]; roll(P(-.17, .285, .080), P(.17, .285, .080), .034, CAN, M('leather', '#4d311d'), 2, 10); letters('17', P(0, .140, .1515), .10, WHT, (8, 180, 0), .0010)
            if i in (3, 5): grab(P(-.08, .16), P(.08, .16), n); [rivet(P(k * .13, .16), n, .012) for k in (1, -1)]
            sweep([P(-.155, .235, -.0245), P(.155, .235, -.0245)], [(-.002, -.032), (.012, -.030), (.017, 0), (.012, .030), (-.002, .032)], HID, out=tuple(-n), sharp=60)      # leather where a shoulder comes
        [bead(A(i, r0 + .003, y0 + .03), A(i, r1 + .003, y1), .008) for i in range(8)]; tube([A(i, r1 - .010, y1 + .002) for i in range(8)], .011, PA(), seg=6, res=1, smooth_=False)
        for i in (1, 6): p = v3(A(i, r1 - .012, y1 + .004)); tube([p + v3([-.022, 0, 0]), p + v3([-.018, .040, 0]), p + v3([.018, .040, 0]), p + v3([.022, 0, 0])], .007, IRN, seg=6, res=2)
        for k in (1, -1):                                                  # the posts of the pins
            sweep([(k * .335, y0 + .03, oz + .26), (k * .300, oy + .30, oz + .13), (k * .285, ey, oz)], round_rect(.030, .050, .008, 2), IRN, out=(1, 0, 0)); cyl(.034, .036, (k * .285, ey, oz), IRN, 'x', seg=16); cyl(.014, .056, (k * .285, ey, oz), STL, 'x', seg=8); sweep([(k * .335, y0 + .03, oz + .12), (k * .306, oy + .28, oz + .125)], round_rect(.016, .024, .004, 1), IRN, out=(1, 0, 0)); box((.060, .012, .20), (k * .345, y0 + .042, oz + .19), IRN, r=.002); [rivet((k * .345, y0 + .048, oz + .19 + e), (0, 1, 0), .010, STL) for e in (-.085, .085)]
        box((.030, .14, .030), (.372, oy + .13, oz + .20), IRN, r=.004); cyl(.012, .10, (.34, oy + .13, oz + .20), IRN, 'y', seg=8); ring(.055, .009, (.34, oy + .19, oz + .20), IRN, seg=18, n=6); [rod((.34, oy + .188, oz + .20), (.34 + .053 * cos(t), oy + .188, oz + .20 + .053 * sin(t)), .005, IRN, 5) for t in span(0, TAU, 4)[:-1]]; rod((.385, oy + .19, oz + .20), (.385, oy + .235, oz + .20), .010, M('plastic', '#201f19'), 8)      # the wheel that turns it
    with at('turret:arms'):
        W = lambda x, y, z: (ox + x, ey + y, oz + z)
        for k in (1, -1):
            sweep([W(k * .262, 0, 0), W(k * .250, -.10, .14), W(k * .205, -.215, .30), W(k * .100, -.255, .42), W(k * .072, -.255, .56)], round_rect(.022, .040, .006, 2), IRN, out=(1, 0, 0)); cyl(.030, .027, W(k * .262, 0, 0), IRN, 'x', seg=14)
            q = (W(k * .062, -.300, .575), W(k * .235, -.300, .535), W(k * .235, -.075, .500), W(k * .062, -.075, .540)); n, P = arm(q, (k * .2, .1, 1), inn=INN, t=.018); rivets(W(k * .078, -.275, .574), W(k * .215, -.275, .540), 3, n, rad=.009); rivets(W(k * .078, -.100, .546), W(k * .215, -.100, .512), 3, n, rad=.009); lay(P, n, rc(0, .115, .09, .075, .012), .010, PA())
            lathe_n(W(k * .150, -.262, .33), (0, 0, 1), [(.0004, -.02), (.018, -.018), (.020, -.010), (.020, .14), (.013, .146), (.013, .19)], STL, 12); [ring(.0215, .003, W(k * .150, -.262, .33 + e), BRS, 'z', seg=12, n=5) for e in (0, .12)]; box((.10, .016, .030), W(k * .150, -.245, .36), IRN, (0, 0, 0), r=0)      # a damper on each arm
        n, P = arm((W(-.062, -.300, .575), W(.062, -.300, .575), W(.062, -.232, .565), W(-.062, -.232, .565)), (0, 0, 1), inn=INN, t=.018); box((.15, .040, .12), W(0, -.262, .500), IRN, r=.005); [box((.012, .10, .08), W(k * .058, -.205, .500), IRN, r=.004) for k in (1, -1)]; cyl(.009, .15, W(0, -.185, .56), STL, 'x', seg=8)
        (box((.10, .16, .24), W(.190, -.350, .36), M('part', '#5b5e3f'), r=.006), box((.105, .02, .245), W(.190, -.268, .36), M('part', '#484b32'), r=.004), box((.05, .05, .006), W(.190, -.30, .483), IRN, r=0))      # a tin of cartridges on the arm


if __name__ == '__main__': run()
