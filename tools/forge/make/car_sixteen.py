import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
from car import *
import car as CAR
import oldies, car_shiv as SV                                         # oldies leaves out what no eye can reach
from car_shiv import instead, box, loft, letters, screw, lining
stitch = lambda path, mat, gap=.048, long=.027, **k: SV.stitch(path, mat, gap, long, **k)      # half as many threads as in the Shiv
CAR.CARS.pop('shiv', None)                                              # car_shiv lends its tools, the Shiv itself is not made


NIGHT, CREAM, HIDE, THREAD = '#1c1614', '#e4d8c2', '#8f4f2a', '#d9c39a'
DARKER = .045                                                           # the second colour: what is left of the first one


# ------------------------------------------------------------------ the inside: hide sewn in lozenges, bright metal with a pattern of small whirls
def quilt(i, j, deep=.009): return deep * (abs(sin((i + j) * PI / 4)) * abs(sin((i - j) * PI / 4))) ** .42      # i, j: whole numbers, the lines of a net with four squares to a lozenge, so that the seams lie on its corners


def seams(P, ni, nj, out, col, w=.0024, o=.0011, n=3):
    """the same lozenges as sewn lines on a plain panel, a few triangles each. P(u, v): the panel, ni, nj: as in quilt()"""
    V, Nn, I = [], [], []
    for k in (1, -1):
        for c in range(0 if k > 0 else -4 * (nj // 4), ni + (nj if k > 0 else 0) + 1, 4):                # i + k j = c
            a, b = max(0, c - nj if k > 0 else c), min(ni, c if k > 0 else c + nj)
            if b - a < .5: continue
            L = [v3(P(i / ni, clamp((c - i) * k / nj))) for i in span(a, b, n)]
            for i, p in enumerate(L):
                t = unit(L[min(i + 1, n)] - L[max(i - 1, 0)]); m = unit(v3(out)); m = unit(m - t * m.dot(t)); q = np.cross(m, t) * w / 2; V += [p + m * o - q, p + m * o + q]; Nn += [m, m]
                if i: j = len(V); I += [[j - 4, j - 2, j - 1], [j - 4, j - 1, j - 3]]
    I = [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]).dot(Nn[f[0]]) > 0 else f[::-1] for f in I]; CAR._raw(np.array(V), np.array(Nn), I, M('leather', col))


def whirls(P, n, x0, x1, l0, l1, skip=lambda x, l: False, R=.0165, col=('#a6a9ab', '#97999c', '#b0b3b5')):
    """turned metal: small round whirls in rows, each half over the next. P(x, l): the place on the panel, n(l): where it looks. Every spoke of a whirl leans another way, so that it glitters"""
    V, Nn, Cc = [], [], []; step = R * 1.42; rows = int((l1 - l0) / step) + 1; K = 6; bins = {c: ([], [], []) for c in col}; i_ = 0
    for r in range(rows):
        for q in range(int((x1 - x0) / step) + 1):
            x, l = x0 + q * step, l0 + r * step; i_ += 1
            if skip(x, l): continue
            c, m = v3(P(x, l)), unit(v3(n(l))); a = unit(np.cross([0, 1, 0] if abs(m[1]) < .8 else [0, 0, 1], m)); b = np.cross(m, a); vs, ns, fs = bins[col[(q + 2 * r) % len(col)]]; o = m * (.0006 + .0003 * ((q + r) % 2) + .00045 * (r % 2)); k = len(vs); vs.append(c + o); ns.append(m)
            for j in range(K): t = TAU * j / K; e = a * cos(t) + b * sin(t); vs.append(c + o + e * R); ns.append(unit(m + e * .42 * cos(2 * t + (q % 2) * PI / 2)))
            fs += [[k, k + 1 + j, k + 1 + (j + 1) % K] for j in range(K)]
    for c, (vs, ns, fs) in bins.items():
        if vs: CAR._raw(np.array(vs), np.array(ns), fs, M('metal', c))


def nozzle(x, y, z, r=.034, tilt=0):
    """a round outlet for air: bright ring, a cross of blades, a knob in its middle"""
    AL, DK = M('metal', '#b4b7b9'), M('plastic', '#151314'); lathe([(r * 1.16, 0), (r * 1.18, .006), (r * 1.08, .012), (r * .95, .010), (r * .92, -.004)], (x, y, z), AL, '-z', seg=18, smooth_=50); skin(lambda u, v: [x + r * .94 * v * cos(u * TAU), y + r * .94 * v * sin(u * TAU), z + .004], 20, [.01, 1], (0, 0, -1), M('matte', '#070606'))
    for i in (-2, -1, 0, 1, 2): h = math.sqrt(max(0, (r * .90) ** 2 - (i * r * .34) ** 2)); box((2 * h, .0022, .010), (x, y + i * r * .34, z - .002), DK, (18, 0, 0), r=0)
    box((.0025, r * 1.76, .008), (x, y, z - .004), DK, r=0); lathe([(.001, .014), (.006, .013), (.0075, .008), (.0075, 0)], (x, y, z - .004), AL, '-z', seg=12)


def sixteen_dash(s, *_, **__):
    """a dark top with a sewn edge, a roll of hide below it, and in the middle a sheet of turned metal that runs down to the gear stick"""
    c = s.c; X0, a, b, W, (Y0, Z0, st, ct) = cluster(c); TOP, HD, DK = M('leather', NIGHT), M('leather', HIDE), M('plastic', '#17151a'); AL, CH, TH = M('metal', '#b4b7b9'), M('metal', CHROME), M('plastic', THREAD); H = min(s.up(.64, s.belt), s.up(.64, .82)) - .030; w = .150
    def hollow(p): x, y, z = p; e = (y - Y0) * st - (z - Z0) * ct + .016; k = (1 - smooth(a + .010, a + .040, abs(x - X0))) * smooth(Y0 - (b + .05) * ct, Y0 - (b + .01) * ct, y); return (x, y - st * max(0, e) * k, z + ct * max(0, e) * k)
    def across(P, x0, x1, xs, m, out=(0, .5, -.7), r=.003, deep=.010, hole=None, hol=True, fine=()):
        n = len(P) - 1; ys, zs = [p[1] for p in P], [p[0] for p in P]; T = lambda y: float(np.interp(-y, [-q for q in ys], range(n + 1))) / n; vs = sorted({*[i / n for i in range(n + 1)], *fine}); h = None; us = sorted({0., 1., *[(x - x0) / (x1 - x0) for x in xs if x0 < x < x1]})
        if hole: h = ((hole[0] - x0) / (x1 - x0), (hole[1] - x0) / (x1 - x0), T(hole[3]), T(hole[2])); us = sorted({*[u for u in us if min(abs(u - q) for q in h[:2]) > .01], *h[:2]}); vs = sorted({*[v for v in vs if min(abs(v - q) for q in h[2:]) > .01], *h[2:]})
        f = lambda u, v: (hollow if hol else tuple)((lerp(x0, x1, u), float(np.interp(v * n, range(n + 1), ys)), float(np.interp(v * n, range(n + 1), zs)))); sheet(f, us, vs, out, m, r=r, deep=deep, hole=h); return lambda x, y, o=0.: v3([x, y, float(np.interp(-y, [-q for q in ys], zs)) - o])
    XS = [*span(-H, H, 9), *[X0 + k * (a + o) for k in (1, -1) for o in (.0, .015, .030, .040)]]
    across([(.950, .760), (.90, .782), (.82, .806), (.72, .8165), (.64, .8170), (.612, .812), (.598, .802), (.592, .788), (.598, .775), (.614, .767)], -H, H, XS, TOP, (0, 1, -.4), r=.004)
    for z, y in ((.655, .8172), (.5965, .799)): stitch([(x, y, z) for x in (-H + .02, X0 - a - .040)], TH, out=(0, 1, -.5))
    for x0, x1 in ((-H, -w), (w, H)):
        dr = x0 > 0; back_ = [(.614, .768), (.630, .760), (.632, .750), (.632, .704), (.628, .698)]; across(back_, x0, x1, XS, M('metal', '#8f9294'), (0, 0, -1))
        if not dr: whirls(lambda x, y: (x, y, .6305), lambda l: (0, 0, -1), -H + .125, -w - .118, .711, .751)
        roll = [(.632, .699), (.602, .695), (.584, .682), (.577, .662), (.578, .636), (.588, .612), (.610, .598), (.68, .590)] if not dr else [(.664, .694), (.632, .690), (.616, .676), (.610, .656), (.612, .634), (.622, .612), (.644, .599), (.70, .592)]; R_ = across(roll, x0, x1, span(-H, H, 8), HD, (0, 0, -1), hol=False, fine=[(i + .5) / 7 for i in range(7)]); skin(lambda u, v: [lerp(x0, x1, u), .586, lerp(.66, .94, v)], 2, 1, (0, -1, 0), M('matte', '#1d1a20'))
        stitch([R_(x, .6855, .0012) for x in span(x0 + .012, x1 - .012, 4)], TH, out=(0, .4, -1)); stitch([R_(x, .615, .0012) for x in span(x0 + .012, x1 - .012, 4)], TH, out=(0, -.4, -1))
        if not dr:                                                       # the lid of the glove box: its seams, a lock, the name
            for x in (-.27, -.68): sweep([R_(x, y, .0008) for y in (.682, .672, .662, .650, .636, .624, .614)], round_rect(.003, .0035, .001, 1), M('matte', '#171419'), out=(0, 0, -1))
            lathe([(.001, .010), (.010, .009), (.013, .004), (.014, 0)], R_(-.32, .650), CH, '-z', seg=16); box((.0025, .010, .002), R_(-.32, .650, .0105), DK, r=0); letters('Sixteen', (-.43, .7305, .6288), .034, M('metal', '#4a2a18'), (0, 180, 0), .0010, shear=.35)
        nozzle((H - .062) * (1 if dr else -1), .727, .628); nozzle((w + .058) * (1 if dr else -1), .727, .628)
    # the sheet of metal in the middle: the radio, a clock between two knobs, five switches on the slope
    tow = [(.644, .808), (.606, .802), (.592, .792), (.586, .776), (.584, .745), (.584, .660), (.578, .628), (.566, .590), (.548, .548), (.520, .505), (.492, .470), (.482, .452), (.478, .436), (.478, .240)]; ry = .707; on = across(tow, -w, w, [-.13, 0, .13, .06, -.06], AL, (0, .4, -1), r=.006, deep=.016, hol=False, hole=(-.0985, .0985, ry - .0345, ry + .0345)); radio_slot(0, ry, .583, bezel=M('metal', '#7f8284'))
    def nrm(y): p, q = on(0, y + .004), on(0, y - .004); return unit(np.cross(p - q, [1, 0, 0])) * (1 if np.cross(p - q, [1, 0, 0])[2] < 0 else -1)
    L_ = [0.]; Ys = span(.790, .456, 60); [L_.append(L_[-1] + float(np.linalg.norm(on(0, q) - on(0, p)))) for p, q in zip(Ys, Ys[1:])]; yl = lambda l: float(np.interp(l, L_, Ys)); ck = .610
    whirls(lambda x, l: on(x, yl(l)), lambda l: nrm(yl(l)), -w + .017, w - .010, .008, L_[-1] - .006, skip=lambda x, l: abs(x) < .122 and abs(yl(l) - ry) < .054 or math.hypot(x, yl(l) - ck) < .032 or math.hypot(abs(x) - .088, yl(l) - ck) < .022)
    for k in (1, -1):
        p = on(k * .088, ck, -.001); lathe([(.026, 0), (.026, .003), (.021, .005), (.019, .020), (.016, .023), (.001, .024)], p, AL, '-z', seg=14, smooth_=40); box((.0022, .015, .003), p + v3([0, .009, -.0235]), M('plastic', '#7d1418'), r=0); [box((.0016, .005, .001), p + v3([.031 * sin(t), .031 * cos(t), -.0035]), M('matte', '#1a1816'), (0, 0, math.degrees(-t)), r=0) for t in span(-2.2, 2.2, 8)]
    p = on(0, ck, -.001); lathe([(.032, 0), (.033, .006), (.029, .009), (.026, .006)], p, CH, '-z', seg=18, smooth_=50); skin(lambda u, v: p + v3([.027 * v * cos(u * TAU), .027 * v * sin(u * TAU), -.0055]), 20, [.01, 1], (0, 0, -1), M('plastic', '#f0ead9')); INK = M('matte', '#1a1714'); [box((.0016, .005, .0008), p + v3([.022 * sin(i * PI / 6), .022 * cos(i * PI / 6), -.0062]), INK, (0, 0, -math.degrees(i * PI / 6)), r=0) for i in range(12)]
    for ang, l, t_ in ((50, .012, .0022), (-70, .019, .0014)): r_ = math.radians(ang); box((t_, l, .0008), p + v3([l * .45 * sin(r_), l * .45 * cos(r_), -.0068]), INK, (0, 0, -ang), r=0)
    for i in range(5): y = .527; q = on((i - 2) * .050, y); m = nrm(y); lathe([(.010, 0), (.010, .003), (.006, .005)], q, CH, rot=(-math.degrees(math.atan2(-m[2], m[1])), 0, 0), seg=10); rod(q, q + unit(m + v3([0, .35 if i % 2 else -.25, 0])) * .024, .0034, CH, 5); ball(.0052, q + unit(m + v3([0, .35 if i % 2 else -.25, 0])) * .025, CH, seg=8); box((.020, .0055, .0008), on((i - 2) * .050, y - .022, .0014), M('matte', '#17151a'), (-38, 0, 0), r=0)
    with half(): n = len(tow); mesh([(w - .001, y, z) for z, y in tow] + [(w - .001, y, .70 if y > .57 else .80) for z, y in tow], [[n + i, n + i + 1, i + 1, i] for i in range(n - 1)], M('leather', '#2b2320'), 25); tube([(w - .001, y, z - .002) for z, y in tow[1:-1]], .0045, HD, seg=8, res=1)
    binnacle(s, '#241d1a', kind='leather', lip=.030); stitch([W((a + .008) * t, b + .0055, -.012) for t in span(-.80, .80, 12)], TH, out=(0, 1, 0))


def sixteen_seat(s):
    """a bucket: a hard shell painted like metal, thick cheeks of brown hide, cream lozenges between them, a head rest on two bright posts"""
    slot = 'seatL'; w, h, d = s.S[slot]['size']; x0, _, z0 = s.S[slot]['at']; fl = s.floor + .010; V, V2, IR, ST, AL = M('leather', HIDE), M('leather', CREAM), M('part', IRON), M('metal', STEEL), M('metal', '#a4a7a9'); PP = M('plastic', CREAM); SH = M('plastic', '#26201e'); TH = M('plastic', HIDE)
    def rotp(p, c, a): a = math.radians(a); return (c[0] + p[0], c[1] + p[1] * cos(a) - p[2] * sin(a), c[2] + p[1] * sin(a) + p[2] * cos(a))
    c0 = (x0, fl + .092, z0 + .045); on1 = lambda x, y, z: rotp((x, y, z), c0, -7); c1 = (x0, fl + .115, z0 - .175); on2 = lambda x, y, z: rotp((x, y, z), c1, -14)
    with at(slot):
        f1, q1 = loaf([(-.27, -.050), (-.28, .0), (-.262, .034), (-.20, .036), (.0, .031), (.18, .048), (.235, .044), (.266, .0), (.22, -.066)], w * .98, on1, V, V2, 0, w * .20, .054, across=(), q0=.24, q1=.90, groove=.004)
        f2, q2 = loaf([(.018, -.01), (.050, .03), (.066, .10), (.056, .24), (.040, .43), (.030, .50), (.0, .525), (-.028, .48), (-.036, .12), (-.030, .0)], w * .98, lambda x, y, z: on2(x * (1 - .22 * smooth(.38, .52, y) + .04 * smooth(.22, .34, y) * smooth(.50, .40, y)), y, z - .006 * smooth(.40, .52, y)), V, V2, 0, w * .20, .064, across=(), q0=.05, q1=.42, groove=.004)
        # the lozenges, a sheet of their own on the middle of both cushions
        for f_, qm, r0, r1, nv, n_ in ((f1, q1, .245, .800, 12, (0, 1, .1)), (f2, q2, .055, .440, 12, (0, .15, 1))):
            SP = lambda u, v: v3(f_((2 * u - 1) * (qm - .035), lerp(r0, r1, v))) + v3(n_) * .008; sheet(SP, 4, nv // 2, n_, V2, r=.003, deep=.010); seams(SP, 12, 16, n_, '#a8987c', o=.0016, n=5)
        for f_, q_, r_ in ((f1, q1, span(.22, .92, 10)), (f2, q2, span(.045, .455, 11))):
            for k in (1, -1): tube([v3(f_(k * q_, v)) for v in r_], .0040, PP, seg=4, res=1); stitch([v3(f_(k * (q_ + .045), v)) for v in r_], PP, out=(0, 1, .3))
        # head rest
        with at(slot): [rod(on2(k * .050, .490, -.004), on2(k * .050, .575, -.010), .0065, AL, 10) for k in (1, -1)]
        hr = lambda sx, sy, sz, o, m, r: pad((sx, sy, sz), on2(0, .625, -.006 + o), m, (-14, 0, 0), r=r, n=2, puff=.006); hr(.235, .128, .080, 0, V, .38); sheet(lambda u, v: (lambda a, b: on2(a * .078, .625 + b * .042, .0425 + quilt(a * 4, b * 2, .005) - .006 * a * a))(2 * u - 1, 2 * v - 1), 8, 4, (0, .15, 1), V2, r=.002, deep=.010)
        # shell, rails, lever, hinge covers
        sheet(lambda u, v: on2((u - .5) * w * (.92 - .22 * smooth(.66, .92, v)), lerp(-.03, .500, v), -.050 - .012 * (1 - abs(2 * u - 1) ** 4) * sin(v * PI) + .012 * abs(2 * u - 1) ** 6), [0, .04, .3, .7, .96, 1], [0, .04, .4, .68, .84, .96, 1], (0, 0, -1), AL, r=.008, deep=.012); sheet(lambda u, v: on2((u - .5) * w * .60, lerp(.10, .40, v), -.0660 - .003 * sin(v * PI)), 1, 4, (0, 0, -1), V, hem=False)
        sweep([on1(k * w * .475, -.034, z) for k, z in ((1, -.26), (1, .20), (.96, .245), (-.96, .245), (-1, .20), (-1, -.26))], round_rect(.018, .050, .006, 1), SH, out=lambda i, p: (p[0] - x0, 0, 0) if i in (0, 5) else (p[0] - x0, 0, p[2] - z0))
        for k in (1, -1):
            box((.030, .014, .56), (x0 + k * w * .34, fl + .006, z0), IR, r=0); box((.020, .014, .44), (x0 + k * w * .34, fl + .0185, z0 + .01), ST, r=0); [box((.024, .040, .050), (x0 + k * w * .34, fl + .030, z0 + z), IR, r=0) for z in (-.16, .19)]; [bolt((x0 + k * w * .34, fl + .013, z0 + z), ST, .007) for z in (-.26, .26)]
            m_ = (v3(on1(k * w * .475, -.01, -.235)) + v3(on2(k * w * .475, .05, -.01))) / 2; pad((.024, .13, .11), m_, SH, (-16, 0, 0), r=.45, n=2); lathe([(.001, .010), (.024, .008), (.028, 0)], m_ + v3([k * .011, 0, 0]), AL, rot=(0, 0, -90 * k), seg=12)
        for z in (.19, -.16): box((w * .70, .014, .020), (x0, fl + .036, z0 + z), IR, r=0)
        tube([(x0 - .06, fl + .036, z0 + .20), (x0 - .06, fl + .030, z0 + .285), (x0 + .06, fl + .030, z0 + .285), (x0 + .06, fl + .036, z0 + .20)], .006, ST, seg=5, res=1)
        p = v3([x0 - w / 2 + .035, fl + .06, z0 - .13]); BK = M('plastic', '#1c1a19'); rod(p, p + v3([-.004, .115, .02]), .0065, BK, 7); box((.020, .060, .036), p + v3([-.004, .140, .026]), BK, (10, 0, 0), r=.006, seg=2); box((.012, .006, .022), p + v3([-.004, .1705, .032]), M('plastic', '#a8302a'), (10, 0, 0), r=.001)


def inside(s, d, full):
    H = s.H; HD, CR, NI, TH, CP = M('leather', HIDE), M('leather', CREAM), M('leather', NIGHT), M('plastic', THREAD), M('carpet', '#4a2c1c'); AL, CH, ST, BK = M('metal', '#b4b7b9'), M('metal', CHROME), M('metal', STEEL), M('plastic', '#1c1a1b'); zr, zf, fl = s.zd - .03, s.zc + .045, s.floor
    with instead(dashboard=sixteen_dash): cabin(s, carpet='#4a2c1c', tunnel=False, mat=False, shelf=False)
    sweep([(0, fl - .02, z) for z in (zr + .02, zf - .10)], [(0, -.136), (.08, -.130), (.115, -.105), (.130, -.06), (.130, .06), (.115, .105), (.08, .130), (0, .136)], CP, out=(0, 1, 0), sharp=60)
    for k in (1, -1):                                                    # carpets with a sewn edge
        z0, z1, x0, x1 = .200, .720, .165, .60; sheet(lambda u, v: [k * lerp(x0, x1, u), fl + .0145 + .003 * sin(u * PI) * sin(v * PI), lerp(z0, z1, v)], [0, .05, .5, .95, 1], [0, .04, .5, .96, 1], (0, 1, 0), M('carpet', '#6b4126'), r=.004, deep=.007); tube([(k * lerp(x0, x1, a), fl + .016, lerp(z0, z1, b)) for a, b in ((.03, .025), (.97, .025), (.97, .975), (.03, .975))], .0045, HD, seg=6, res=1, smooth_=False, closed=True)
        if k > 0: sheet(lambda u, v: [lerp(.28, .50, u), fl + .0195 + .0025 * (abs((v * 7) % 1 - .5) < .25), lerp(.44, .63, v)], 1, [i / 28 for i in range(29)], (0, 1, 0), M('metal', '#8b8e90'), r=.002, deep=.004)
    with half():                                                         # the plate one steps over; the belt from its reel over the post to the floor
        sheet(lambda u, v: (lambda z: [s.hw(z, s.sill) - .018 - .062 * u, s.sill + .010 + .002 * (.2 < v < .8), z])(lerp(d['z0'] + .06, d['z1'] - .06, v)), 2, [0, .03, .19, .21, .5, .79, .81, .97, 1], (0, 1, 0), AL, r=.002, deep=.010)
        zb = d['z0'] - .015; X = lambda y: s.up(zb, max(y, s.belt)) - .050 - .02 * smooth(.8, .5, y); sweep([(X(y), y, zb + o) for y, o in ((1.00, .040), (.86, .012), (.70, .0), (.52, -.004), (.34, .004), (.235, .030))], round_rect(.0025, .044, .001, 1), M('cloth', '#2a1c14'), out=(1, 0, 0)); box((.024, .058, .034), (X(1.0) - .002, 1.0, zb + .040), BK, (0, 0, 10), r=.006, seg=2); box((.050, .050, .050), (X(.24) - .006, .240, zb + .026), BK, r=.010, seg=2); box((.007, .042, .030), (X(.62) - .004, .62, zb), ST, r=.002)
    for k in (1, -1): letters('SIXTEEN', (k * (s.hw(.15, s.sill) - .049), s.sill + .0128, .15), .030, M('metal', '#4a2a18'), (-90, 90 * k, 0), .0007, space=1.4)
    # the foot wells: hide on their sides, a drilled rest for the left foot, a plate for the passenger's, warm air, a loom of wires
    LG = M('metal', '#8f9294'); KX = lambda z, y: s.hw(z, y) - .068
    with half(): sheet(lambda u, v: (lambda z, y: [KX(z, y) - .003 - .004 * abs(sin(v * 4 * PI)) ** .5 * smooth(0, .1, u) * smooth(1, .9, u), y, z])(lerp(.840, .960, u), lerp(fl + .02, .540, v)), [0, .10, .5, .90, 1], [(i + q) / 4 for i in range(4) for q in (0, .15, .85)] + [1], (-1, 0, 0), HD, r=.004, deep=.030)
    FR_ = lambda x, v, o=0.: (x, fl + (.035 + .085 * v) * 1.278 + .024 + o * .55, .830 + .085 * v - o * .8); sheet(lambda u, v: FR_(lerp(.605, .735, u), v), 2, 2, (0, .6, -1), LG, r=.003, deep=.008); [box((.012, .014, .02), FR_(x, v, -.012), M('part', IRON), r=.002) for x in (.62, .72) for v in (.1, .9)]
    for i in range(3):
        for j in range(4): lathe([(.0001, .0008), (.010, .0008)], FR_(.636 + i * .034, .17 + j * .22, .001), M('plastic', '#141217'), rot=(-56, 0, 0), seg=10)
    PF = lambda x, v, o=0.: (x, fl + (.030 + .115 * v) * 1.278 + .013 + o * .6, .825 + .115 * v - o * .8); sheet(lambda u, v: PF(-lerp(.24, .66, u), v, .0045 * (abs((v * 6) % 1 - .5) < .22)), [0, .03, .5, .97, 1], sorted({0, 1, *[(i + q) / 6 for i in range(6) for q in (.26, .30, .70, .74)]}), (0, .6, -1), LG, r=.003, deep=.014)
    for k in (1, -1): tube([(k * x, y, z) for x, y, z in ((.17, .560, .800), (.20, .545, .790), (.26, .530, .790), (.30, .505, .800))], .024, BK, seg=9, res=2)
    LM = [(x, .574 - .006 * abs(sin(x * 17)), .840) for x in span(.185, .720, 18)]; tube(LM, .0095, M('rubber', '#191719'), seg=8, res=1); [ring(.0105, .0026, LM[i], M('plastic', '#d9d2c4'), 'x', seg=8, n=3) for i in (2, 6, 10, 14, 17)]; box((.030, .016, .014), (.45, .581, .840), ST, r=.002); box((.075, .055, .026), (.690, .505, .880), BK, r=.005, seg=2); box((.066, .046, .008), (.690, .505, .865), M('plastic', '#8f8878'), r=.003); box((.012, .030, .08), (.690, .505, .925), M('part', IRON), r=.002)
    # behind the seats: lozenges again, two loudspeakers, a narrow shelf
    WL = lambda u, v: [(1 - 2 * u) * .74, lerp(.245, .840, v), zr + .024]; sheet(WL, 2, 2, (0, 0, 1), HD, r=.006, deep=.016); seams(WL, 40, 16, (0, 0, 1), '#4d2712')
    for k in (1, -1): x, y, z = k * .30, .760, zr + .028; lathe([(.058, 0), (.059, .008), (.053, .012), (.048, .007)], (x, y, z), AL, 'z', seg=16, smooth_=50); lathe([(.049, .006), (.025, .011), (.001, .012)], (x, y, z), M('cloth', '#141216'), 'z', seg=20); [ring(r_, .0014, (x, y, z + .0125 - 1. * r_ * r_), ST, 'z', seg=14, n=3) for r_ in (.018, .034)]
    sheet(lambda u, v: [(1 - 2 * u) * .74, .852 + .004 * sin(v * PI), lerp(zr - .01, zr + .075, v)], 4, 4, (0, 1, 0), NI, r=.006, deep=.024, back=M('matte', NIGHT)); stitch([(x, .8545, zr + .062) for x in (-.70, .70)], TH)
    # between the seats: a box to lean on, a tray, the handbrake
    hw_ = .080; loft([[(sx * hw_, y, z) for sx, y in ((1, .29), (1, .376), (.86, .382), (-.86, .382), (-1, .376), (-1, .29))] for z in (-.560, -.050)], HD); pad((.162, .042, .34), (0, .402, -.360), HD, r=.32, n=3, puff=.005); CP_ = lambda u, v: (lambda a, b: [a * .058, .4335 - .004 * a * a, -.360 + b * .13])(2 * u - 1, 2 * v - 1); sheet(CP_, 4, 1, (0, 1, 0), CR, r=.002, deep=.011); seams(CP_, 8, 16, (0, 1, 0), '#a8987c', n=2); box((.030, .010, .016), (0, .398, -.186), CH, r=.003)
    sheet(lambda u, v: [(1 - 2 * u) * .056, .389 - .006 * (abs(2 * u - 1) < .9) * (abs(2 * v - 1) < .9), lerp(-.162, -.067, v)], [0, .04, .08, .5, .92, .96, 1], [0, .04, .08, .5, .92, .96, 1], (0, 1, 0), M('plastic', '#141217'), r=.002, deep=.009)
    rod((.108, .300, -.34), (.108, .405, -.095), .0085, CH, 10); tube([(.108, .387, -.150), (.108, .411, -.075), (.108, .423, -.038)], .0135, HD, seg=10, res=3); ball(.0085, (.108, .4265, -.029), CH, seg=8); pad((.046, .040, .12), (.108, .312, -.31), HD, (12, 0, 0), r=.5)

    # the doors
    inner = lambda z, y, o=.056: s.hw(z, min(y, s.belt)) - o - .010 * smooth(s.belt - .02, s.sill + .1, y)
    def card(z0, z1, inn):
        Z = lambda u: lerp(z0, z1, u); lo = lambda z: max(s.sill, s.under(z) + .012) + .012; ZS = [(z - z0) / (z1 - z0) for z in s.cols(z0, z1, .12)]; zm = (z0 + z1) / 2
        sheet(lambda u, v: (lambda z: (lambda y: [inn(z, y), y, z * .985 + zm * .015])(lerp(lo(z), s.belt - .028, v)))(Z(u)), ZS, [0, .03, .2, .4, .6, .8, .92, 1], (-1, 0, 0), NI, r=.006, deep=.018)
        # a field of lozenges whose upper edge follows the curve of the paint outside
        yh = lambda t: lerp(.560, .490, smooth(.0, 1., t)); yl = lambda t: .325; za, ze = z0 + .05, z1 - .10
        DP = lambda u, v: (lambda z, y: [inn(z, y, .063), y, z])(lerp(za, ze, u), lerp(yl(u), yh(u), v)); sheet(DP, 8, 3, (-1, 0, 0), HD, r=.003, deep=.012); seams(DP, 44, 10, (-1, 0, 0), '#4d2712', n=4)
        tube([(inn(z, y, .0625), y, z) for z, y in [(lerp(za, ze, u), (yl if v == 0 else yh)(u)) for v, l in ((0, span(0, 1, 6)), (1, span(1, 0, 6))) for u in l]], .0036, CR, seg=6, res=1, closed=True)
        AR = lambda t: .072 * (1 - abs(2 * t - 1) ** 6) ** .4; ya = lambda t: lerp(.628, .590, smooth(0, .8, t)); az = lambda u: lerp(z0 + .06, z1 - .30, u); sheet(lambda u, v: [inn(az(u), ya(u), .058) - AR(u) * sin(v * PI) ** .5, ya(u) + .030 * cos(v * PI) - .012 * smooth(.55, .75, u) * smooth(.95, .8, u) * (v < .4), az(u)], [0, .03, .12, .35, .55, .65, .75, .88, .97, 1], [0, .08, .25, .5, .75, .92, 1], (-1, 0, 0), HD, hem=False); stitch([(inn(az(u), ya(u), .058) - AR(u) * .55, ya(u) + .0262, az(u)) for u in span(.08, .52, 6)], TH)
        # a sheet of turned metal above the arm
        yb, yt = .672, .738; sheet(lambda u, v: (lambda z, y: [inn(z, y, .0615), y, z])(lerp(z0 + .03, z1 - .02, u), lerp(yb, yt, v)), ZS, 3, (-1, 0, 0), M('metal', '#8f9294'), r=.004, deep=.010); whirls(lambda z, y: (inn(z, y, .0622), y, z), lambda l: (-1, -.25, 0), z0 + .045, z1 - .034, yb + .013, yt - .010, skip=lambda z, y: z0 + .09 < z < z0 + .255)
        sweep([(s.hw(z, s.belt) - .044, s.belt - .030, z) for z in span(z0 + .004, z1 - .004, 6)], round_rect(.060, .022, .009, 3), NI)      # the ledge under the window
        zk = z0 + .13; yk = .705; xk = inn(zk, yk, .062); pad((.012, .040, .118), (xk - .001, yk, zk + .04), BK, r=.35, n=2); tube([(xk - .006, yk, zk), (xk - .024, yk + .001, zk + .02), (xk - .026, yk, zk + .075), (xk - .020, yk - .001, zk + .086)], .0062, CH, seg=8, res=3); box((.006, .012, .016), (xk - .009, yk - .014, zk + .080), M('plastic', '#b03a2a'), r=.002)
        x, y, z = inn(.62, .255, .058), .262, .600; lathe([(.056, 0), (.057, .008), (.051, .012), (.047, .007)], (x + .003, y, z), AL, rot=(0, 0, 90), seg=16, smooth_=50); lathe([(.048, .006), (.024, .010), (.001, .011)], (x + .003, y, z), M('cloth', '#141216'), rot=(0, 0, 90), seg=14)
        sheet(lambda u, v: (lambda z, y: [inn(z, y, .060) - .024 * sin(v * PI / 2) ** .7, y, z])(lerp(z0 + .08, .45, u), lerp(.225, .300, v)), 6, 4, (-1, 0, 0), M('leather', '#33251d'), r=.004, deep=.016)
        sheet(lambda u, v: (lambda z: (lambda y: [inn(z, y, .0605), y, z])(lo(z) + .002 + .024 * v))(lerp(z0 + .015, z1 - .015, u)), ZS, 2, (-1, 0, 0), CP, r=.002, deep=.005)
    def handle(z0, z1):                                                  # a bright blade lying in the paint, a lock
        zh, y = z0 + .115, .660; P_ = lambda u, v, o: (lambda z, y_: [s.hw(z, y_) + o, y_, z])(lerp(zh - .080, zh + .080, u), lerp(y - .019, y + .019, v)); sheet(lambda u, v: P_(u, v, .0030), 3, 2, (1, 0, 0), M('plastic', '#141217'), r=.003, deep=.006); sheet(lambda u, v: (lambda p: [p[0] + .006 + .008 * v, p[1], p[2]])(P_(lerp(.05, .78, u), lerp(.20, .88, v), 0)), 3, 2, (1, .2, 0), M('metal', '#a4a7a9'), r=.003, deep=.008); lathe([(.001, .006), (.0075, .0055), (.0095, 0)], P_(.90, .5, .003), CH, 'x', seg=14); box((.022, .062, .012), (s.hw(z0, .60) - .034, .610, z0 - .002), ST, r=.003)
    SV.door2(s, 'doorL', inner, card, handle, frame_mat=M('plastic', '#1d1b1c')); sixteen_seat(s)


def nose_boot(s):
    """the boot in the nose: a tub lined with hide and carpet, a sewn edge, two straps, a plate round it up to the edge of the lid"""
    HD, CP, TH, DK, AL, BK = M('leather', HIDE), M('carpet', '#4a2c1c'), M('plastic', THREAD), M('plastic', '#1d1b1c'), M('metal', '#b4b7b9'), M('matte', PRIMER); x1, z0, z1, y0 = .47, 1.075, 1.705, .400; top = lambda x, z: s.top(x, z) - .040
    X = [0, .03, .5, .97, 1]; sheet(lambda u, v: [lerp(x1, -x1, u), y0 + .014, lerp(z0, z1, v)], X, X, (0, 1, 0), CP, r=.004, deep=.010)
    for k in (1, -1): skin(lambda u, v: (lambda z: [k * (x1 + .012 * v), lerp(y0, top(k * x1, z), v), z])(lerp(z0, z1, u)), 6, [0, .06, .5, .94, 1], (-k, 0, 0), HD); skin(lambda u, v: (lambda z: [k * (x1 + .014 + .006 * v), lerp(y0 - .012, top(k * x1, z) - .004, v), z])(lerp(z0, z1, u)), 3, 2, (k, 0, 0), BK)
    for z, d_ in ((z0, 1), (z1, -1)): skin(lambda u, v: [lerp(-x1, x1, u), lerp(y0, top(lerp(-x1, x1, u), z), v), z - d_ * .012 * v], 6, [0, .06, .5, .94, 1], (0, 0, d_), HD); skin(lambda u, v: [lerp(-x1, x1, u), lerp(y0 - .012, top(0, z) - .004, v), z - d_ * .018], 2, 2, (0, 0, -d_), BK)
    skin(lambda u, v: [lerp(-x1 - .014, x1 + .014, u), y0 - .012, lerp(z0 - .014, z1 + .014, v)], 2, 2, (0, -1, 0), BK)
    xo, za, zb = s.hx(1.4) + .015, z0 - .075, z1 + .085; R_ = lambda a, b: (lambda u, v: (lambda x, z: [x, top(x, z), z])(*[lerp(p, q, v) for p, q in zip(a(u), b(u))]))       # the plate between the tub and the edge of the lid
    for a, b in ((lambda u: (x1 + .012, lerp(z0, z1, u)), lambda u: (xo, lerp(za, zb, u))), (lambda u: (-x1 - .012, lerp(z0, z1, u)), lambda u: (-xo, lerp(za, zb, u))), (lambda u: (lerp(-x1, x1, u), z0 - .012), lambda u: (lerp(-xo, xo, u), za)), (lambda u: (lerp(-x1, x1, u), z1 + .012), lambda u: (lerp(-xo, xo, u), zb))): skin(R_(a, b), 6, 2, (0, 1, 0), DK)
    rim = [(k * x1, z) for k, zs in ((1, span(z0, z1, 6)), (-1, span(z1, z0, 6))) for z in zs]; tube([(x, top(x, z) + .003, z) for x, z in rim], .0085, HD, seg=7, res=1, closed=True)
    for k in (1, -1): stitch([(k * (x1 - .003), top(k * x1, z) - .040, z) for z in (z0 + .03, z1 - .03)], TH, out=(-k, 0, 0))
    for z, d_ in ((z0, 1), (z1, -1)): stitch([(x, top(x, z) - .040, z + d_ * .003) for x in (-x1 + .03, x1 - .03)], TH, out=(0, 0, d_))
    for x in (-.24, .24): sweep([(x, y0 + .020, z) for z in (z0 + .035, z1 - .035)], round_rect(.030, .003, .001, 1), M('cloth', '#2a1c14'), out=(1, 0, 0)); [box((.040, .004, .016), (x, y0 + .022, z), AL, r=.001) for z in (z0 + .04, z1 - .04)]
    box((.26, .10, .23), (0, y0 + .055, 1.40), CP, r=.045, seg=3)                 # the hump over what drives the front wheels
    box((.070, .012, .026), (0, y0 + .20, z0 + .008), M('plastic', '#d9d2c4'), r=.003, seg=2); letters('PEPI', (0, y0 + .10, z0 + .004), .030, M('metal', '#4a2a18'), (0, 0, 0), .0010, space=1.3)


@car
def sixteen():
    """the fast one, about 2005: soft and wide as a pebble, bright wings and doors that end in one big curve behind the seats, everything else nearly black, two bright scoops behind the roof, the engine in the open between them"""
    s = Form('sixteen', corner=0, flare=.004, flareW=.20, roll=2.2, gutter=.100, roofE=.60, roofP=2.7, roofQ=2., roofR=-.01, bowR=.03, bowF=.10, bowG=.15); c = s.c; H = s.H; d = s.doors['L'][0]; fa, ra = s.arches
    BLK, COAL, PL = M('matte', '#1b191a'), M('matte', '#0b0a0b'), M('plastic', '#1d1b1c'); AL, CH, ST = M('metal', '#a4a7a9'), M('metal', CHROME), M('metal', STEEL); DK = PAINT(DARKER)
    paint0 = CAR.M; night = lambda kind, color='#ffffff', name=None: paint0(kind, shade('#ffffff', DARKER) if kind == 'paint' else color, name); dark = lambda: instead(M=night)      # with dark(): everything painted takes the second colour

    # ---- the shape: wings that swell over the wheels and rise above the lids
    B = lambda z: .030 * max(0., cos(clamp(abs(z - fa[0]) / .55) * PI / 2)) ** 1.3 + .022 * max(0., cos(clamp(abs(z - ra[0]) / .60) * PI / 2)) ** 1.3
    ys0, top0 = s.ys, s.top; s.ys = lambda z: ys0(z) + B(z)
    def edge(z, a): x, y = Form.edge(s, z, a); return x, y - B(z) * smooth(.15, 1., a)
    def top(x, z):
        h = s.hx(z)
        if abs(x) <= h: return top0(x, z)
        w = max(s.xt(z) - h, .01); a = clamp((abs(x) - h) / w); return max(ys0(z), top0(x, z) - B(z) * smooth(.85, 0., a))
    s.edge, s.top = edge, top
    def wide(z, y, a, k): e = math.hypot(z - a[0], max(0, y - a[1])) - a[2]; return k * smooth(.50, -.02, e) if e > -.03 else 0.
    # the big curve: where the bright side ends behind the door. Behind it the dark one dives inwards: the mouth for the air
    ZE, YC, YR, BU = -.440, .500, .375, .345; arc = lambda y: ZE - BU * math.sqrt(max(0., 1 - ((y - YC) / YR) ** 2))
    dive = lambda z, y: .100 * smooth(-1.03, -.80, z) * smooth(.02, .16, d['z0'] - arc(y)) if z < d['z0'] + .001 and abs(y - YC) < YR else 0.
    swell = lambda z, y: max(wide(z, y, fa, .032), wide(z, y, ra, .055)); s.more = lambda z, y: swell(z, y) - dive(z, y); full = lambda z, y: s.hw(z, y) + dive(z, y)

    with dark(): roofpanel(s, liner='#cbbd9f', gutter=False); ends(s, nose=False, tail=False, valance=False); screen(s, 'windscreen', belly=.012, chrome=False)
    with dark(): lining(s, '#cbbd9f')
    underside(s); wipers(s, 1, len_=.5, col='#1d1b1c')

    # ---- the nose: one soft face with a grille of its own, two mouths and the hollows of the lamps
    low = s.k['low']; q_of = lambda x: x / s.xt(s.zf)
    def N(x, y, o=0.): p = v3(s.on('nose', x, y)); p[2] += o; return p
    GY, GB = .392, .128; ga = lambda y: lerp(.128, .205, clamp((y - GY + GB) / (2 * GB)) ** .8); eG = lambda x, y: (abs(x / ga(y)) ** 3.4 + abs((y - GY) / GB) ** 3.4) ** (1 / 3.4)
    MX, MA, MB = .565, .175, .056; my = lambda x: .315 + (abs(x) - MX) * .16; eM = lambda x, y: (abs((abs(x) - MX) / MA) ** 3 + abs((y - my(x)) / (MB * (1 - .35 * (abs(x) - MX) / MA))) ** 3) ** (1 / 3)
    LX, LA, LB = .655, .128, .066; ly = lambda x: .592 + (abs(x) - LX) * .10; eL = lambda x, y: (abs((abs(x) - LX) / LA) ** 2.3 + abs((y - ly(x)) / LB) ** 2.3) ** (1 / 2.3)
    pocket = lambda x, y: max(.075 * smooth(1.02, .93, eG(x, y)), .070 * smooth(1.03, .92, eM(x, y)), .078 * smooth(1.03, .93, eL(x, y)))
    W0 = s.xt(s.zf); xs = [q * W0 for q in (-1, -.992, -.975, -.955)] + span(-.93 * W0, .93 * W0, 38) + [q * W0 for q in (.955, .975, .992, 1)]; T0_ = lambda x: s.top(x, s.zf)
    def face(u, v): x = u * 2 - 1; x0 = x * W0; p = v3(s.nose(x, v)); p[2] -= pocket(p[0], p[1]); return p
    sheet(face, [(x / W0 + 1) / 2 for x in xs], sorted({0, .02, *span(.05, .95, 16), .98, 1}), (0, .3, 1), M('paint', lambda p, n: '#0c0b0c' if pocket(p[0], p[1]) > .035 else '#ffffff', 'nose'), deep=.016); skin(lambda u, v: v3(s.nose(2 * u - 1, v)) - v3([0, 0, .085]), 10, 5, (0, 0, -1), M('matte', PRIMER))
    def loop(e, cx, cy, rx, ry, n=44):                                   # points on the line e(x, y) = 1, seen from the front, by looking for it along rays
        L = []
        for i in range(n):
            t = TAU * i / n; a, b = 0., 2.
            for _ in range(24): m = (a + b) / 2; a, b = (m, b) if e(cx + rx * m * cos(t), cy(cx) + ry * m * sin(t)) < 1 else (a, m)
            L.append((cx + rx * a * cos(t), cy(cx) + ry * a * sin(t)))
        return L
    def frame(L, sec, mat, F_=N, o=0., dz=1): c0 = v3([sum(p[0] for p in L) / len(L), sum(p[1] for p in L) / len(L), 0]); sweep([F_(x, y, o) for x, y in L], sec, mat, out=lambda i, p: (p[0] - c0[0], p[1] - c0[1], 0), closed=True, sharp=50)
    RIM = lambda w, h: [(-w, -h * 2.2), (w * .8, -h * .4), (w, h * .3), (w * .3, h), (-w, h * .5)]
    frame(loop(eG, 0, lambda x: GY, .21, .14, 34), RIM(.013, .011), AL)
    # its net: bright wires crossing in lozenges, far enough back to lie in the shade; the plate over it
    def net(e, x0, x1, y0, y1, step, o, F_=N, r=.0016, col='#8c8f91', sl=1.):
        for k in (1, -1):
            t0, t1 = y0 - sl * (x1 - x0), y1 + sl * (x1 - x0); n = int((t1 - t0) / step)
            for i in range(n):
                t = t0 + (i + .5) * step; P = [(x, t + k * sl * (x - (x0 + x1) / 2)) for x in span(x0, x1, 46)]; P = [p for p in P if e(*p) < 1.0]
                if len(P) > 2: a = 1.2 * r / math.sqrt(1 + sl * sl); Q3 = (P[0], P[len(P) // 2], P[-1]); mesh([F_(x + q * -k * sl * a, y + q * a, o + (.0012 if k > 0 else 0)) for x, y in Q3 for q in (1, -1)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2][::1 if F_ is N else -1][::-1 if k < 0 and 0 else 1] for i in range(2)], M('metal', col), 60)
    net(eG, -.21, .21, GY - GB, GY + GB, .030, -.030)
    box((.104, .034, .010), N(0, GY + GB + .030, .003), AL, (-32, 0, 0), r=.006, seg=2); letters('PEPI', N(0, GY + GB + .030, .003) + v3([0, .0032, .0050]), .026, M('plastic', '#7d1418'), (-32, 0, 0), .0010, space=1.15)
    with half():
        L = loop(eM, MX, my, .19, .075, 24); frame(L, RIM(.008, .008), PL); net(eM, MX - MA, MX + MA, .24, .40, .026, -.034, col='#5b5d5f'); sweep([N(x, my(x), -.022) for x in span(MX - MA * .93, MX + MA * .93, 8)], [(-.020, -.0015), (.006, -.006), (.012, -.003), (.012, .003), (.006, .006), (-.020, .0015)], AL, out=(0, 0, 1))
        frame(loop(eL, LX, ly, .14, .08, 26), RIM(.007, .006), PL)
    # the dark tongue from the lid down to the grille, lying on the bright face
    yG = GY + GB + .004; xT = lambda t: lerp(.150, s.hx(s.zf) + .002, smooth(0, 1, t) ** .8); tongue = lambda u, v: N((2 * u - 1) * xT(v), lerp(yG, s.top((2 * u - 1) * xT(v), s.zf) - .0005, v), .0045); sheet(tongue, 16, 9, (0, .5, 1), M('paint', shade('#ffffff', DARKER), 'nose'), r=.004, deep=.008)

    # ---- the sides
    with half():
        flank(s, 'fenderL', d['z1'], s.zf, step=.10, back=None, rows=[0, .03, .12, .26, .4, .54, .68, .8, .9, 1]); pillar = lambda: pillarA(s, w=.050, d=.072)
        with dark(): flank(s, 'quarterL', s.zr, d['z0'], step=.066, back=None, rows=[0, .04, .14, .27, .40, .53, .66, .78, .86, .92, 1]); pillar()
        for z0, z1 in ((fa[0] + .02, s.zf - .03), (d['z1'] + .02, fa[0] - .02), (s.zr + .03, ra[0] - .02), (ra[0] + .02, d['z0'] - .02)): skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) - .022 - dive(z, y) * 0, y, z])(lerp(s.under(z) + .02, s.ys(z) - .015, v)))(lerp(z0, z1, u)), 4, 3, (-1, 0, 0), M('matte', PRIMER))      # their inner side, plain
        VV = [0, .03, .10, *span(.2, .8, 7), .90, .97, 1]; bright = lambda u, v: (lambda y: (lambda z: [full(z, y) + .003, y, z])(lerp(d['z0'] - .004, arc(y), u)))(YC + YR * .985 * sin((v - .5) * PI * .93)); sheet(bright, 4, VV, (1, 0, 0), M('paint', CAR._mud(s), 'quarterL'), r=.012, deep=.055, back=BLK)
        sweep([(full(arc(y), y) + .002, y, arc(y) - .003) for y in [YC + YR * .985 * sin(t * PI * .465) for t in span(-1, 1, 20)]], round_rect(.008, .010, .003, 1), AL)      # a bright line along the curve
        for i in range(5): y = .36 + i * .07; sweep([(s.hw(z, y) + .006, y, z) for z in span(-.93, -.80, 2)], [(-.02, -.002), (.010, -.004), (.016, 0), (.010, .004), (-.02, .002)], PL)      # blades in the mouth
        for a in (fa, ra): arch(s, a, deep=.245, lip=.007, mat=None if a is fa else DK, lining='#242122')
        rocker(s, ra[0] + ra[2] - .03, fa[0] - fa[2] + .03, mat=DK); sweep([(s.hw(z, s.sill) + .004, s.sill - .004, z) for z in span(ra[0] + ra[2] + .02, fa[0] - fa[2] - .02, 8)], [(-.02, -.034), (.010, -.036), (.017, -.030), (.017, -.018), (.008, -.012), (-.02, -.010)], AL, sharp=40)
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .032, w=.05); post(s, lambda y: s.zR(y) - .004, lambda y: max(d['z0'] - .004, s.zR(y) + .085), s.ft(d['z0']) - .03, s.yg + .004, mat=DK)

    # ---- behind the roof: the body draws in on both sides of the engine
    e0, e1 = s.zR(s.yg) + .02, -1.42; yt = lambda z: lerp(s.top(.62, z) - .004, s.yg + .035, (1 - smooth(e0, e1, z)) ** 1.35)
    with half():
        xo = lambda z, y: s.up(z, max(y, s.belt)) - .006 - .10 * smooth(e0, e1, z); xi = lambda z: .575
        def sec(z):
            a, b, y0, y1 = xi(z), xo(z, s.belt + .02), s.top(.62, z) - .03, yt(z); h = max(.012, y1 - y0); return [(lerp(a, max(a + .02, xo(z, y0 + h * v)), u), y0 + h * v, z) for u, v in ((1, 0), (1, .25), (1, .5), (.995, .70), (.96, .84), (.86, .95), (.68, 1.0), (.45, 1.0), (.22, .97), (.07, .86), (0, .68), (0, .3), (0, 0))]
        loft([sec(z) for z in span(e0, e1, 14)], M('paint', shade('#ffffff', DARKER), 'quarterL'), sharp=60)
    yw = .905; wall = lambda q, y, o=0.: [q * .60, y, s.zR(y) - .008 - o]; sheet(lambda u, v: wall(1 - 2 * u, lerp(.76, yw + .006, v)), 4, 2, (0, 0, -1), DK, deep=.02, back=M('plastic', s.trim)); lo_, hi, dr = edges(s, 'rearwindow'); screen(s, 'rearwindow', lambda q: v3([q * .57, yw + .012, s.zR(yw) - .012]), lambda q: v3([q * .55, hi(q * .55 / .62)[1], hi(q * .55 / .62)[2]]), dr, belly=.0, chrome=False)
    # the two scoops: bright mouths over the edge of the roof, their backs run down to the engine
    with half():
        def ring_(z, y0, y1, x0, x1, k=.0, n=2.6): return [(lerp(x0, x1, .5 + .5 * math.copysign(abs(cos(t)) ** (2 / n), cos(t))), lerp(y0, y1, .5 + .5 * math.copysign(abs(sin(t)) ** (2 / n), sin(t))), z + k * sin(t)) for t in [TAU * i / 20 for i in range(20)]]
        SEC = [(-.405, 1.095, 1.222, .185, .455), (-.415, 1.090, 1.232, .178, .462), (-.47, 1.050, 1.234, .180, .460), (-.56, .985, 1.206, .190, .450), (-.68, .925, 1.140, .205, .435), (-.80, .900, 1.040, .225, .415), (-.90, .896, .955, .245, .395), (-.945, .895, .915, .26, .38)]
        out_ = [ring_(z, y0, y1, x0, x1, .010) for z, y0, y1, x0, x1 in SEC]; loft(out_, AL, caps=False, sharp=70)
        inn = [ring_(z, y0 + .012, y1 - .012, x0 + .012, x1 - .012, .010) for z, y0, y1, x0, x1 in SEC[:5]]; loft([inn[0]] + inn, M('matte', '#131112'), caps=False, sharp=70); n_ = 20
        mesh([p for p in out_[0]] + [p for p in inn[0]], [[i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i] for i in range(n_)], AL, 60); skin(lambda u, v: (lambda p: [p[0], p[1], -.60])(v3(ring_(-.60, .975, 1.18, .20, .44)[int(round(u * 20)) % 20]) * v + v3([.32, 1.08, 0]) * (1 - v)), 20, [.01, 1], (0, 0, 1), COAL)
        sweep([(x, 1.16, -.44) for x in (.32,)] * 1 + [(.32, 1.16, -.50)], round_rect(.004, .12, .0015, 1), AL, out=(1, 0, 0))      # a blade upright in the mouth

    # ---- the tail
    lowT = .34; tl = s.k['tail']
    def T(x, y, o=0.): p = v3(s.on('tail', x, y)); p[2] -= o; return p
    HX, HY, HA, HB = 0, .625, .365, .088; eH = lambda x, y: (abs(x / HA) ** 5 + abs((y - HY) / HB) ** 4) ** (1 / 4.5); RL = ((.545, .628, .082), (.725, .622, .066)); eR = lambda x, y: min(math.hypot(abs(x) - a, y - b) / r for a, b, r in RL)
    pk = lambda x, y: max(.070 * smooth(1.03, .94, eH(x, y)), .055 * smooth(1.05, .90, eR(x, y)))
    sv = s.k['low']; s.k['low'] = lowT; Wt = s.xt(s.zr); xs = [q * Wt for q in (-1, -.992, -.975, -.955)] + span(-.93 * Wt, .93 * Wt, 38) + [q * Wt for q in (.955, .975, .992, 1)]
    def rear(u, v): p = v3(s.tail(1 - 2 * u, v)); p[2] += pk(p[0], p[1]); return p
    sheet(rear, [(x / Wt + 1) / 2 for x in xs], sorted({0, .02, *span(.05, .95, 15), .98, 1}), (0, .3, -1), M('paint', lambda p, n: '#0c0b0c' if pk(p[0], p[1]) > .028 else shade('#ffffff', DARKER), 'tail'), deep=.016); skin(lambda u, v: v3(s.tail(1 - 2 * u, v)) + v3([0, 0, .080]), 10, 5, (0, 0, 1), M('matte', PRIMER))
    frame(loop(eH, 0, lambda x: HY, .38, .10, 36), RIM(.009, .008), AL, T); net(eH, -.365, .365, HY - HB, HY + HB, .030, -.030, T); letters('SIXTEEN', T(0, HY, .000), .062, AL, (0, 180, 0), .004, space=1.5, fat=.001)
    sweep([T(x, HY, -.0035) for x in (-.20, .20)], round_rect(.004, .012, .001, 1), PL, out=(0, 0, -1)); [box((.012, .012, .036), T(x, HY, -.020), PL, r=0) for x in (-.17, .17)]      # the letters stand on a rail
    with half():
        for i, (x, y, r) in enumerate(RL):
            frame([(x + r * cos(t), y + r * sin(t)) for t in [TAU * j / 22 for j in range(22)]], RIM(.008, .008), AL, T); disc = lambda r0, r1, o, b: (lambda u, v: (lambda a, k: T(x + k * r * cos(a), y + k * r * sin(a), o + b * (1 - k * k)))(u * TAU, lerp(r1, r0, v)))
            sheet(disc(.60, .93, -.018, .0), 20, 1, (0, 0, -1), M('plastic', '#8c1f1a'), hem=False); skin(disc(.62, .91, -.0165, 0.), 20, 1, (0, 0, -1), M('glow', '#ff3b26', 'glow:tail'))
            tube([T(x + r * .56 * cos(t), y + r * .56 * sin(t), -.012) for t in [TAU * j / 18 for j in range(18)]], .005, AL, seg=4, res=1, closed=True)
            skin(disc(.01, .52, -.016, .010), 16, 2, (0, 0, -1), M('plastic', '#a5281f' if i == 0 else '#d9d5cc')); i == 0 and skin(disc(.01, .50, -.0145, .010), 16, 2, (0, 0, -1), M('glow', '#ff7a5a', 'glow:stop'))
    number_plate(s, 'PEPI 16', y=.450, w=.30, lift=.014); s.k['low'] = sv
    # the wing on its two legs
    AF = [(.150, .000), (.138, .014), (.090, .026), (.0, .031), (-.090, .021), (-.150, .004), (-.153, -.003), (-.090, -.001), (.0, .003), (.090, -.004), (.138, -.010)]; Wg = lambda q: (.80 * q, 1.000 - .030 * q ** 4, -1.985 + .070 * q * q)
    with at('shell', 'wing'):
        loft([[(Wg(q)[0], Wg(q)[1] + b * (1 - .5 * abs(q) ** 6), Wg(q)[2] + a * (1 - .30 * abs(q) ** 4)) for a, b in AF] for q in (-1, -.95, -.8, -.45, 0, .45, .8, .95, 1)], M('paint', shade('#ffffff', DARKER), 'wing'), sharp=60)
    with half(): loft([[(.42 + a * k, y, z + b * w) for a, b in ((-.010, -.6), (.010, -.6), (.013, 0), (.008, .6), (-.008, .6), (-.013, 0))] for y, z, k, w in ((.80, -1.90, 1.2, .17), (.88, -1.93, 1, .13), (.96, -1.965, .9, .11), (1.004, -1.975, .9, .13))], AL, sharp=50)

    inside(s, d, full); nose_boot(s)

    # ---- lids
    with dark(): lid(s, 'trunk')
    a, b = s.B['z0'] + .005, s.B['z1'] - .005; Wl = lambda z: s.hx(z) - .006; OX, O0, O1 = .415, -1.610, -.800
    Uo = [0, .004, .02, .06, .12, .1295 + 0, .5, .8705, .88, .94, .98, .996, 1]; ux = (1 - OX / Wl((a + b) / 2)) / 2; Uo = sorted({0, .006, .03, ux * .55, ux, .3, .5, .7, 1 - ux, 1 - ux * .55, .97, .994, 1}); v0, v1 = (O0 - a) / (b - a), (O1 - a) / (b - a); Vo = sorted({0, .03, v0, *span(v0, v1, 3), v1, .97, 1})
    with at('hood'):
        sheet(lambda u, v: (lambda z, q: [q * Wl(z), s.top(q * Wl(z), z) + .002, z])(lerp(a, b, v), 1 - 2 * u), Uo, Vo, (0, 1, 0), M('paint', shade('#ffffff', DARKER), 'hood'), r=.006, deep=.020, back=M('matte', '#3a3635'), hole=(ux, 1 - ux, v0, v1))
        R_ = [(x, z) for x, z in round_rect(2 * OX, O1 - O0, .05, 4)]; zc_ = (O0 + O1) / 2; sweep([(x, s.top(x, z + zc_) + .003, z + zc_) for x, z in R_], [(-.012, -.030), (.006, -.030), (.006, .001), (.013, .003), (.011, .007), (.003, .010), (-.012, .005)], AL, out=lambda i, p: (p[0], 0, p[2] - zc_), closed=True, sharp=50)
        for zb in (-1.07, -1.34): sweep([(x, s.top(x, zb) + .008 + .014 * (1 - (x / OX) ** 2), zb) for x in span(-OX, OX, 12)], round_rect(.010, .034, .004, 1), AL, out=(0, 1, 0))

    # ---- below the faces: a lip in front, a skirt with its blades behind
    n0 = lambda q, y=low + .02: N(q * W0 * .985, y)
    def hoop(end, F_, W1, y0):
        """the line of a face seen from above, moved outwards by a"""
        def P(q, a, y): p = F_(q * W1, y0); e = F_((q + .012) * W1, y0) - F_((q - .012) * W1, y0); n = unit(v3([-e[2], 0, e[0]])); n = n if n[2] * end > 0 or abs(n[2]) < .05 and n[0] * q > 0 else -n; return [p[0] + n[0] * a, y, p[2] + n[2] * a]
        return P
    Q = sorted({k * q for k in (1, -1) for q in (0, .3, .55, .74, .87, .95, 1)}); P = hoop(1, N, W0, low + .015)
    with at('bumperF'):
        SF = [(-.012, .236), (.006, .234), (.012, .226), (.010, .200), (.004, .172)]; f_ = lambda S_: (lambda u, v: P((2 * u - 1), *[float(np.interp(v * (len(S_) - 1), range(len(S_)), [p[i] for p in S_])) for i in (0, 1)])); Qu = [(q + 1) / 2 for q in Q]
        sheet(f_(SF), Qu, len(SF) - 1, lambda p: (p[0] * .5, 0, 1), PAINT(name='frame'), r=.003, deep=.012, back=BLK); SL = [(.000, .176), (.006, .160), (.030, .146), (.036, .138), (.030, .130), (-.12, .126)]; sheet(f_(SL), Qu, len(SL) - 1, lambda p: (p[0] * .5, .1, 1), PL, r=.002, deep=.008, back=PL); sweep([P(q, .034, .139) for q in Q], round_rect(.008, .006, .002, 1), AL, out=(0, 0, 1))
        with half(): box((.05, .05, .12), (.45, .19, 2.10), M('part', IRON), r=.004)
    s.k['low'] = lowT; PT = hoop(-1, T, Wt, lowT + .02); s.k['low'] = lowT
    with at('bumperB'):
        SB = [(-.012, .366), (.006, .362), (.010, .345), (-.004, .30), (-.030, .235)]; f_ = lambda S_: (lambda u, v: PT((1 - 2 * u), *[float(np.interp(v * (len(S_) - 1), range(len(S_)), [p[i] for p in S_])) for i in (0, 1)])); Qu = [(1 - q) / 2 for q in Q[::-1]]
        sheet(f_(SB), Qu, len(SB) - 1, lambda p: (p[0] * .5, 0, -1), M('paint', shade('#ffffff', DARKER), 'frame'), r=.003, deep=.012, back=BLK); SK = [(-.026, .240), (-.040, .215), (-.10, .165), (-.22, .130), (-.34, .118)]; sheet(f_(SK), Qu, len(SK) - 1, lambda p: (p[0] * .4, -.4, -1), PL, r=.002, deep=.008, back=PL)
        for x in (-.60, -.42, -.25, .25, .42, .60): z = PT(x / Wt, 0, 0)[2]; plate([(z + .03, .225), (z + .045, .135), (z + .10, .112), (z + .36, .112), (z + .30, .20)], .007, (x, 0, 0), M('plastic', '#17151a'), (0, 90, 0), r=.002) if 0 else mesh([(x + k * .0035, y, zz) for k in (1, -1) for zz, y in ((z + .020, .228), (z + .036, .135), (z + .10, .112), (z + .36, .112), (z + .30, .19))], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5], *[[i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5] for i in range(5)]], PL)
        with half(): box((.05, .05, .12), (.45, .30, -2.05), M('part', IRON), r=.004)
    # round the corner to the wheel house: the skirt goes on along the side; a black shield closes it to the front
    def corner(t, a, y): p0, p2 = PT(.985, 0, y), [s.hw(-1.76, .36) - .004, y, -1.756]; p1 = [p2[0] - .004, y, p0[2] + .10]; q = [(1 - t) ** 2 * i + 2 * t * (1 - t) * j + t * t * k for i, j, k in zip(p0, p1, p2)]; g = [(1 - t) * (j - i) + t * (k - j) for i, j, k in zip(p0, p1, p2)]; n = unit(v3([g[2], 0, -g[0]])); return [q[0] + n[0] * a, y, q[2] + n[2] * a]
    SC = [(-.014, .372), (.002, .362), (.004, .345), (-.006, .30), (-.030, .235), (-.040, .200), (-.070, .165)]
    with half(): sheet(lambda u, v: corner(u, *[float(np.interp(v * (len(SC) - 1), range(len(SC)), [p[i] for p in SC])) for i in (0, 1)]), 5, len(SC) - 1, (1, 0, -.6), DK, r=.003, deep=.012, back=BLK); sheet(lambda u, v: [lerp(.90, .50, u), lerp(.165, .42, v), -1.752], 2, 2, (0, 0, -1), BLK, hem=False)
    s.k['low'] = sv

    # ---- lamp: a hollow under a clear cover that carries the face of the car on; two round eyes in it
    with at('lampL'):
        L = loop(eL, LX, ly, .14, .08, 40); cL = v3([LX, ly(LX), 0]); at_L = lambda k, i, o: N(LX + (L[i % 40][0] - LX) * k, ly(LX) + (L[i % 40][1] - ly(LX)) * k, o)
        skin(lambda u, v: at_L(lerp(.02, .955, v), int(round(u * 20)) * 2, -.066 + .058 * smooth(.62, 1, v)), 20, [0, .62, .75, .88, 1], (0, 0, 1), M('plastic', '#2a2829'))
        for x, y, r in ((LX - .045, ly(LX - .045), .050), (LX + .058, ly(LX + .058) + .002, .040)):
            z = N(x, y, -.030)[2]; dish(r * .84, r * .55, (x, y, z)); lathe([(r * .80, -.020), (r * .82, .004), (r * .90, .010), (r * 1.0, .004), (r * 1.0, -.030)], (x, y, z), CH, 'z', seg=16, smooth_=50); ball(r * .28, (x, y, z - r * .22), M('matte', '#efe6c8'), seg=6)
            dome = lambda R, z0, h: (lambda u, v, x=x, y=y, z=z: [x + R * (1 - v) * cos(-u * TAU), y + R * (1 - v) * sin(-u * TAU), z + z0 + h * (1 - (1 - v) ** 2)]); skin(dome(r * .80, .001, .010), 14, [0, .5, 1], (0, 0, 1), M('glow', '#fff1c9', 'glow'))
        skin(lambda u, v: at_L(lerp(.985, .02, v), int(round(-u * 20)) * 2, -.003), 20, [0, .5, 1], (0, 0, 1), M('glass', '#c2d8d4', 'lens'))
    x, y, z = s.S['mirror']['at']
    with at('mirror'): lathe([(.0665, -.022), (.070, -.019), (.071, -.010), (.066, .008), (.052, .028), (.030, .042), (.001, .048)], (x + .025, y, z), PAINT(name='frame'), 'z', seg=16, smooth_=60); lathe([(.0672, -.0225), (.0715, -.0205), (.0725, -.014), (.0712, -.011)], (x + .025, y, z), AL, 'z', seg=16); cyl(.011, .034, (x + .012, y - .073, z + .006), PL, seg=10)


if __name__ == '__main__': run()
