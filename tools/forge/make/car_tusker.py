import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car import tube as horn      # the round one of the library, before the next line puts one with fewer sides in its place
from car_nettle import *
import car as C_
CARS.pop('nettle', None)


# ---- helpers of this file
def corner_in(x, y, w, h, r):
    """a point of the edge of a box pulled onto the same box with round corners"""
    ax, ay = w / 2 - r, h / 2 - r; ex, ey = abs(x) - ax, abs(y) - ay
    if ex <= 0 or ey <= 0: return x, y
    l = math.hypot(ex, ey) or 1; return math.copysign(ax + ex / l * r, x), math.copysign(ay + ey / l * r, y)


def holewall(rect, win, P, out, mat, inner, deep=.024, vs=(0, .12, .35, .7, 1), n=10, brk=()):
    """a wall with one opening. rect(a, b): its outline, a and b -1..1; win: (x, y, w, h, r) of the opening; P(x, y): the point in the car"""
    cx, cy, w, h, r = win
    def sq(u): k = u * 4 % 4; i = int(k); t = (k - i) * 2 - 1; return ((t, -1), (1, t), (-t, 1), (-1, -t))[i]
    def f(u, v): a, b = sq(min(u, .99999)); x, y = rect(a, b); p, q = corner_in(a * w / 2, b * h / 2, w, h, r); return P(lerp(x, cx + p, v), lerp(y, cy + q, v))
    E = [i / 4 + q / 4 for i in range(4) for q in ((0, .03, .10, .25, .5, .75, .90, .97) if n < 10 else (0, .02, .08, .16, .3, .5, .7, .84, .92, .98))] + [1]; E = sorted(E + [q for e in brk for q in ((1 + e) / 4, (4 - e) / 4)]); C_.sheet(f, E, list(vs), out, mat, hem=False, deep=deep, back=inner, eps=2e-5); o = unit(v3(out)); c = v3(P(cx, cy))
    skin(lambda u, v: v3(f(u, 1)) - o * deep * v, E[::1], 1, lambda p: c - p, M('rubber', RUBBER)); return f




def dense(L, n=9):
    """more points on the long sides of a loop: the wall is not quite flat"""
    o = []
    for a, b in zip(L, L[1:] + L[:1]): k = n if math.hypot(a[0] - b[0], a[1] - b[1]) > .3 else 1; o += [(lerp(a[0], b[0], i / k), lerp(a[1], b[1], i / k)) for i in range(k)]
    return o


@car
def tusker():
    """a square wagon for bad ground, half machine and half elephant: a ribbed trunk down the middle of its face, two tusks, lids over its eyes, a pale roof against the sun, canvas, straps, tins and a spare wheel; inside bare steel, canvas on tube frames, rubber on the floor"""
    FI = ((.060, .860), (-.800, -.120))
    def press(z, y):                                                    # a sunk field in every door with two ribs in it
        e = max(smooth(a - .011, a + .011, z) * smooth(b + .011, b - .011, z) for a, b in FI)
        if e <= 0 or not .55 < y < 1.0: return 0
        r_ = max(smooth(.030, .016, abs(y - q)) for q in (.690, .835)) * max(smooth(a + .045, a + .070, z) * smooth(b - .045, b - .070, z) for a, b in FI); return -.023 * e * smooth(.566, .588, y) * smooth(.964, .942, y) * (1 - .85 * r_)
    s = Form('tusker', corner=.055, round=.6, flare=0, roll=3.2, swage=[(1.085, .016, .028)], gutter=.112, roofP=5.5, roofE=.86, bowR=0, roofR=.004, bowF=.03, bowG=.035, zb=-2.283, more=press)
    c0_ = s.cols; edges_ = sorted(e + o for a, b in FI for e, k in ((a, 1), (b, -1)) for o in (-.011, .011, k * .045, k * .070))
    def cols(z0, z1, step=.13): return sorted([z for z in c0_(z0, z1, step) if z in (z0, z1) or min(abs(z - e) for e in edges_) > .012] + [e for e in edges_ if z0 + .006 < e < z1 - .006])
    s.cols = cols; s.folds = edges_; s.rows = (.47, .566, .588, .660, .674, .706, .720, .805, .819, .851, .865, .942, .964, 1.02)
    c = s.c; H = s.H; dF, dB = s.doors['L']; af, ab = s.arches; K = M('plastic', '#26251f'); KP = M('part', '#302e2a'); R_ = M('rubber', '#262421'); ST = M('metal', '#8b8880'); AMB = M('plastic', '#d2812e'); CAN = '#94855a'; CANV = M('cloth', CAN); CAND = M('cloth', shade(CAN, .74)); LEA = M('leather', '#74492a'); IV = M('matte', '#d8ccab'); PALE = '#cfc5a6'; RIB = M('rubber', '#23211e'); BRA = M('metal', '#b0904e'); WOOD = M('wood', '#a8764c'); RED = M('part', '#a8322a'); LIN = '#8d8058'; ROWS = (.47, .60, .74, .88, 1.02)
    on0 = type(s).on; zE = s.zr - .006; s.on = lambda e, x, y: [x, y, zE] if e == 'tail' else on0(s, e, x, y); N = lambda x, y, o=0.: v3(on0(s, 'nose', x, y)) + v3([0, 0, o]); FR, BK = (0, 0, 1), (0, 0, -1)
    ends(s, nose=False); chassis(s); wipers(s, col='#2b2926'); wiper_feet(s); screen(s, 'windscreen', chrome=False, belly=.008, seal=.017); cant(s, LIN); surround(s, '#3a382f')
    # ---- the roof: pale against the sun, pressed ribs, canvas on hoops under it
    RA = (.20, .62); rib = lambda a, b: .012 * max(smooth(.045, .028, abs(abs(a) - q)) for q in RA) * smooth(.04, .08, b) * smooth(.96, .92, b); A = sorted({*[k * a for k in (1, -1) for a in (.997, .985, .96, .91, .82, .72, .40, *[q + o for q in RA for o in (-.045, -.028, .028, .045)])], 0, 1, -1})
    sheet(lambda u, v: v3(s.roof(u * 2 - 1, v)) + v3([0, rib(u * 2 - 1, v), 0]), [(a + 1) / 2 for a in A], [0, .02, .04, .08, .25, .5, .75, .92, .96, .98, 1], lambda p: (p[0], 1, 0), M('matte', PALE, 'roof'), r=.006, deep=.018)
    lin = lambda u, v: (lambda p: [p[0], min(p[1], s.H - .022) - .024, p[2]])(s.roof((u * 2 - 1) * .965, lerp(.02, .98, v))); skin(lin, [(a + 1) / 2 for a in (-1, -.98, -.94, -.86, -.7, -.4, 0, .4, .7, .86, .94, .98, 1)], 8, (0, -1, 0), M('cloth', LIN)); bz = lambda z: clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2]))
    for z in (-1.95, -1.42, -.62, .06): tube([v3(lin((a + 1) / 2, bz(z))) - v3([0, .009, 0]) for a in (-.97, -.90, -.75, -.4, 0, .4, .75, .90, .97)], .011, M('part', '#5d5a4c'), seg=7, res=1); [box((.018, .006, .050), v3(lin((a + 1) / 2, bz(z))) - v3([0, .0215, 0]), LEA, r=0) for a in (-.6, -.2, .2, .6)]
    # ---- the face
    TW = lambda y: lerp(.068, .114, smooth(.72, 1.14, y)); TB = lambda y: .056 * smooth(.700, .738, y) * (1 - .55 * smooth(.95, 1.15, y)) - .0075 * (1 - abs(sin((y - .72) * PI / .046)) ** .7) * smooth(.71, .75, y)
    def nf(u, v): p = v3(s.nose(u * 2 - 1, v)); t = abs(p[0]) / TW(p[1]); return p + v3([0, 0, TB(p[1]) * (1 - t * t) ** .55]) if t < 1 else p
    lx, ly, lz = s.S['lampL']['at']; uv = lambda x, y: noseuv(s, x, y); gy0, gy1 = .742, 1.076; hole = lambda k: [uv(k * x, y) for x, y in rounded([(.128, gy0), (.556, gy0), (.556, gy1), (.142, gy1)], .032)]; eye = lambda k: [uv(k * lx + .108 * cos(a), ly + .108 * sin(a)) for a in span(0, TAU, 24)[:-1]]
    X0 = s.hw(s.zf, .95); us = sorted({*[q for q in ACROSS if abs(q - .5) > .10], *[.5 + e * x / X0 / 2 for e in (1, -1) for x in (0, .030, .055, .072, .088, .100, .108, .113, .118)]}); low = s.k['low']; yt = s.top(0, s.zf); vs = sorted({0, .03, .10, .97, 1, *[(.72 + i * .046 + e - low) / (yt - low) for i in range(-1, 10) for e in (0, .008, .038) if .70 < .72 + i * .046 + e < yt - .02]})
    pressed(nf, us, vs, (0, .3, 1), M('paint', '#ffffff', 'nose'), holes=[hole(1), hole(-1), eye(1), eye(-1)], deep=.016, lip=.060, back=M('matte', PRIMER))
    B = [(.116, .064), *[(lerp(.160, .526, i / 7) + a, o) for i in range(8) for a, o in ((-.017, .060), (-.013, .022), (0, .012), (.013, .022), (.017, .060))], (.566, .064)]; nb = len(B) - 1; TEE = M('metal', '#b7b19f')
    for k in (1, -1):
        def grid(u, v, k=k): t = u * nb; i = min(nb - 1, int(t + 1e-9)); return N(k * lerp(B[i][0], B[i + 1][0], t - i), lerp(gy0 - .008, gy1 + .008, v), -lerp(B[i][1], B[i + 1][1], t - i))
        for i in range(nb):                                             # bars and hollows share their corners, so that a blow folds them together
            if i % 5 == 0: skin(lambda u, v, i=i: grid((i + u) / nb, v), 1, 3, FR, M('matte', '#0c0b0b'))
            elif i % 5 == 1: skin(lambda u, v, i=i: grid((i + u * 4) / nb, v), 4, 3, FR, TEE)
        sweep([v3(nf(*p)) for p in hole(k)], [(-.006, -.007), (.004, -.007), (.008, -.002), (.008, .003), (.003, .007), (-.006, .007)], K, out=FR, closed=True, sharp=60)
        for a, y in ((.142, gy0 - .017), (.542, gy0 - .017), (.160, gy1 + .017), (.542, gy1 + .017)): cyl(.007, .005, N(k * a, y, .002), ST, 'z', seg=6, r=0)
    with half():
        q = N(lx, ly); lathe([(.112, q[2] - lz - .070), (.110, q[2] - lz + .004), (.118, q[2] - lz + .010), (.127, q[2] - lz + .005), (.129, q[2] - lz - .006)], (lx, ly, lz), K, 'z', seg=26, smooth_=60)
        sheet(lambda u, v: (lambda a: [lx + (.126 + .004 * v) * cos(a), ly + (.126 + .004 * v) * sin(a), q[2] - .010 + v * (.020 + .066 * sin((a - .25) / (PI - .5) * PI) ** .7)])(lerp(.25, PI - .25, u)), 14, 3, lambda p: (p[0] - lx, p[1] - ly, 0), PAINT(), r=.003, deep=.006, back=PAINT(.7))                 # the lid of the eye
        lamp_block(s, .705, .752, .120, .034, [(1, '#c9822c', None, None)], K, side='nose', deep=.010, lift=.010)
    sheet(lambda u, v: [(1 - 2 * u) * .42, lerp(.50, .375, v), lerp(s.zf - .02, s.zf - .42, v)], 2, 2, (0, -1, .4), ST, r=.004, deep=.008); skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .59) * .95, lerp(.44, .592, v), s.zf - .008 - .05 * (1 - v)], 6, 2, FR, M('matte', '#262521'))
    # ---- the sides
    CL = [(-.010, -.20), (-.013, .10), (-.010, .84), (.002, .92), (.030, 1.), (.052, .92), (.062, .60), (.064, -.06)]
    with half():
        pillar_trim(s, '#3a382f'); gutter(s, K); shut(s, (dF['z0'] + dB['z1']) / 2); shut(s, dF['z1']); shut(s, dB['z0']); flank(s, 'fenderL', dF['z1'], s.zf, rows=ROWS); flank(s, 'quarterL', s.zr, dB['z0'], back='#4c4838', rows=ROWS); pillarA(s, w=.056, y0=s.ft(s.zc) - .02)
        for a in s.arches: arch(s, a, lip=0, lining='#26241f')
        cladding(s, af, .070, CL, R_, zlo=dF['z1'] + .004, n=16); cladding(s, ab, .070, CL, R_, zhi=dB['z0'] - .004, n=16); kick(s, af, s.zc + .04, RIB); kick(s, ab, s.zr, RIB, -1)
        for a, l in ((af, (.10, .55, 1.0, 1.45, 1.9, 2.35, 2.75)), (ab, (1.05, 1.5, 1.95, 2.4, 2.85))):
            for t in l: r_ = a[2] + .034; z, y = a[0] + cos(t) * r_, a[1] + sin(t) * r_; cyl(.0085, .006, (s.hw(z, y) + .070, y, z), ST, 'x', seg=6, r=0)
        za, zb = ab[0] + ab[2] - .03, af[0] - af[2] + .03; sweep([(s.hw(z, s.sill) - .030, s.clear + .033, z) for z in span(za, zb, 6)], round_rect(.062, .068, .016, 2), PAINT(.85)); sheet(lambda u, v: (lambda z: [s.hw(z, s.sill) - lerp(.020, .17, v), s.clear + .0885, z])(lerp(za, zb, u)), 5, 1, (0, 1, 0), KP, deep=.026); jamb(s, -.03); jamb(s, dB['z0'] - .03, y0=.95, w=.05); jamb(s, dF['z1'] + .035, w=.05); sweep([(s.up(-.03, y) - .055, y, -.03) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .060, .010, 2), M('plastic', '#3a382f'))
        for za, zb in ((s.zr + .06, dB['z0'] - .008), (dF['z1'] + .008, s.zf - .09)):                       # a riveted strip from nose to tail
            sweep([(s.hw(z, 1.142) + .0015, 1.142, z) for z in span(za, zb, 8)], [(-.004, -.014), (.002, -.014), (.0035, -.011), (.0035, .011), (.002, .014), (-.004, .014)], M('metal', '#b7b19f'), sharp=40); [cyl(.005, .003, (s.hw(z, 1.142) + .006, 1.142, z), ST, 'x', seg=6, r=0) for z in span(za + .03, zb - .03, 9)]
        x, z = s.hw(2.06, 1.0), 2.06; pad((.022, .040, .085), (x + .004, 1.000, z), K, r=.4, n=2); pad((.018, .026, .066), (x + .012, 1.000, z), AMB, r=.4, n=2)
        for y in (.655, 1.035): box((.010, .058, .050), (s.hw(.965, y) + .003, y, .968), KP, r=.002); [bolt((s.hw(.965, y) + .010, y + e, .972), ST, .006, 'x') for e in (-.017, .017)]
        # behind the doors a window, over it a blind of canvas, rolled up in its straps
        z0, z1 = s.zd + .002, dB['z0'] - .006; y0, y1 = s.belt - .035, s.yg + .004; win = ((-2.115 - 1.115) / 2, 1.530, 1.00, .510, .055); P = lambda z, y: [s.up(z, max(y, s.belt)), y, z]; holewall(lambda a, e: (lerp(z0, z1, (a + 1) / 2), lerp(y0, y1, (e + 1) / 2)), win, P, (1, 0, 0), PAINT(), M('cloth', LIN))
        f = lambda u, v: P(win[0] + (.5 - u) * win[2], win[1] + (v - .5) * win[3]); L = [((.5 - a / win[2]), (.5 + e / win[3])) for a, e in round_rect(win[2], win[3], win[4], 4)]; L = dense(L, 4); seal(f, L, .014, M('metal', '#b7b19f'), out=(1, .1, 0)); pane(f, L, 'windowL', out=(1, .1, 0))
        sweep([(P(-1.60, y)[0] + .003, y, -1.60) for y in (win[1] - .25, win[1] + .25)], round_rect(.018, .022, .004, 1), K); yr = 1.832; xr = P(-1.6, yr)[0] + .026; lathe([(.001, -.530), (.018, -.529), (.030, -.515), (.031, -.30), (.029, -.27), (.031, -.24), (.031, .24), (.029, .27), (.031, .30), (.030, .515), (.018, .529), (.001, .530)], (xr, yr, win[0]), CANV, 'z', seg=12)
        for z in (win[0] - .27, win[0] + .27): ring(.0315, .0045, (xr, yr, z), LEA, 'z', seg=12, n=4); box((.007, .070, .024), (xr + .031, yr - .030, z), LEA, r=.002); box((.005, .020, .030), (xr + .036, yr - .040, z), BRA, r=.001)
        # a tube to step on and to slide over rocks with, mud flaps on their irons
        xs = s.hw(0, s.sill) + .062; tube([(xs - .20, .405, -.90), (xs - .02, .405, -.86), (xs, .405, -.78), (xs, .405, .80), (xs - .02, .405, .88), (xs - .20, .405, .92)], .030, KP, seg=9); [rod((.55, .44, z), (xs, .405, z), .018, KP, 7) for z in (-.62, 0, .62)]
        for z in (-.45, .45): box((.062, .010, .26), (xs, .434, z), ST, r=.002); [box((.050, .004, .010), (xs, .441, z + e), KP, r=0) for e in (-.09, -.045, 0, .045, .09)]
        for a, yf in ((af, .40), (ab, .475)): z = a[0] - a[2] - .012; sheet(lambda u, v: [.71 + .25 * u, yf - (yf - .20) * v, z - .012 - .035 * v * v], 1, [0, .5, 1], FR, M('rubber', '#1f1d1b'), r=.003, deep=.007, back=M('rubber', '#1f1d1b')); box((.205, .030, .018), (.822, yf - .009, z - .006), M('part', IRON), r=.002)
        # the corner of the tail: three round lenses behind an iron frame
        box((.088, .330, .016), (.876, 1.010, zE - .004), KP, r=.004)
        for y, col, gl, lit in ((1.112, '#c9822c', None, None), (1.010, '#8a231b', 'tail', '#ff3b26'), (.908, '#9a2c20', 'stop', '#ff7a5a')):
            T = lambda pts, m, sg=18: lathe(pts, (.876, y, zE - .012), m, '-z', seg=sg, smooth_=50); T([(.0425, -.002), (.0425, .010), (.038, .014), (.035, .009)], K, 20); T([(.0355, .006), (.032, .016), (.020, .022), (.001, .024)], M('plastic', col)); T([(.020, .0225), (.016, .0245), (.012, .0236)], M('plastic', shade(col, .7)))
            if gl: T([(.0350, .0085), (.0325, .0180), (.020, .0245), (.001, .0265)], M('glow', lit, 'glow:' + gl))
        [tube([(.876 + e, .850, zE - .010), (.876 + e, .870, zE - .050), (.876 + e, 1.150, zE - .050), (.876 + e, 1.170, zE - .010)], .004, KP, seg=5, res=1, smooth_=False) for e in (-.018, .018)]
        x, z = s.hw(1.80, 1.1) - .012, 1.80; box((.012, .085, .040), (x + .017, 1.120, z), K, r=.003); tube([(x + .020, 1.140, z), (x + .032, 1.168, z), (x + .012, 1.200, z), (x - .02, 1.214, z)], .0075, R_, seg=6)        # it holds the bonnet
        y = s.top(.60, s.zc + .085); [box((.045, .008, .060), (.60, y + .004, s.zc + .072), KP, r=.002), cyl(.012, .060, (.60, y + .014, s.zc + .040), ST, 'x', seg=8)]                                      # hinge of the windscreen frame
        tube([(s.up(-.03, 1.77) - .078, 1.77, -.050), (s.up(-.03, 1.5) - .082, 1.50, -.060), (s.up(-.03, 1.3) - .100, 1.20, -.070), (.905, .62, -.060)], .004, M('matte', '#23221d'), seg=4, res=1, smooth_=False)
        sweep([(s.up(-.03, 1.77) - .076, 1.77, -.040), (s.up(-.03, 1.5) - .080, 1.50, -.050), (.850, 1.20, -.060), (.862, .60, -.055)], round_rect(.004, .045, .001, 1), M('matte', '#2c2a22')); pad((.022, .060, .060), (s.up(-.03, 1.77) - .076, 1.775, -.040), K, r=.35, n=2); box((.014, .050, .036), (.846, 1.10, -.060), ST, r=.004)
    fillerboss(s, K, wide=.094)
    # ---- the tail: a frame round the gate
    W = lambda y: s.hw(s.zr, y) if y <= s.belt else s.up(s.zr, y); G = s.S['trunk']; X, Y, Z = G['at']; gw, gh, _ = G['size']; rim = lambda a: s.roof(a, 0)[1] - .012
    eb = (s.belt - Y) / (gh / 2 + .007); holewall(lambda a, e: (lambda y: (a * W(y), y))(lerp(.47, s.belt, (e + 1) / (eb + 1)) if e <= eb else lerp(s.belt, rim(a), (e - eb) / (1 - eb)) + 1e-6), (0, Y, gw + .014, gh + .014, .030), lambda x, y: [x, y, s.zr], BK, PAINT(), M('plastic', '#57503f'), deep=.05, vs=(0, .25, .6, 1), brk=[(1 + eb) / 2 + d for d in (-.0002, .0002)])
    sweep([(a, Y + e, s.zr + .034) for a, e in round_rect(gw - .012, gh - .012, .030, 2)], [(-.004, -.011), (.004, -.011), (.004, .011), (-.004, .011)], M('rubber', RUBBER), out=BK, closed=True)      # the lip the gate shuts against
    skin(lambda u, v: [(1 - 2 * u) * W(.47) * .96, lerp(.40, .475, v), s.zr + .012], 3, 1, BK, M('matte', '#262521')); number_plate(s, 'TUSKER', y=.745, w=.30, lift=.010)
    # ---- breathes above the dust, on the right
    x = -(s.hw(1.1, 1) + .034); zt = s.zw + .02; pad((.050, .080, .24), (x + .006, 1.035, 1.24), K, r=.35, n=3); [box((.010, .008, .17), (x - .020, 1.015 + i * .020, 1.24), M('plastic', '#1d1c1a'), r=0) for i in range(3)]
    tube([(x, 1.04, 1.20), (x - .004, 1.12, 1.125), (x + .006, 1.24, 1.03), (x + .044, 1.50, .895), (x + .083, 1.80, .755), (x + .090, H - .02, zt - .005), (x + .090, H + .085, zt)], .034, K, seg=9, res=3, radii=[1.25, 1.12, 1, 1, 1, 1, 1.05]); lathe([(.034, -.05), (.044, -.045), (.046, -.01), (.040, .0)], (x + .090, H + .085, zt), K, seg=12)
    lathe([(.001, .135), (.050, .130), (.066, .112), (.066, .104), (.050, .100), (.050, .040), (.066, .036), (.066, .028), (.040, .004), (.030, 0)], (x + .090, H + .080, zt), K, seg=14); lathe([(.052, .044), (.056, .050), (.056, .092), (.052, .098)], (x + .090, H + .080, zt), M('glass', '#d9c48e', 'lens'), seg=14); lathe([(.045, .046), (.045, .060), (.001, .062)], (x + .090, H + .080, zt), M('matte', '#b08d5a'), seg=12)      # a jar that catches the dust
    for y, z in ((1.47, .91), (1.80, .755)): t = (y - 1.24) / .56; box((.05, .030, .055), (lerp(x + .006, x + .083, t) + .022, y, z), ST, (-24, 0, 0), r=.004)
    # ---- the rack: tubes, boards, lamps in front, a tent, a crate under canvas, sand tracks and a shovel
    y, z0, z1, X_ = H + .085, -2.02, .33, .70; RK = M('part', '#33322d')
    for yy, d in ((y, 0), (y + .085, .03)): tube([(-X_ - d + .06, yy, z1), (X_ + d - .06, yy, z1), (X_ + d, yy, z1 - .06), (X_ + d, yy, z0 + .06), (X_ + d - .06, yy, z0), (-X_ - d + .06, yy, z0), (-X_ - d, yy, z0 + .06), (-X_ - d, yy, z1 - .06)], .0135, RK, seg=7, res=1, smooth_=False, closed=True)
    for i in range(9): box((.095, .014, z1 - z0 - .03), (lerp(-.60, .60, i / 8), y + .010, (z0 + z1) / 2), WOOD, r=.003)
    for z in (z0 + .16, -1.35, -.85, -.35, z1 - .14): rod((-X_, y - .003, z), (X_, y - .003, z), .010, RK, 6)
    with half():
        for z in (z0 + .16, -.85, z1 - .14): xr = s.up(z, s.yg) + .012; tube([(xr, s.yg + .010, z), (xr - .004, H - .012, z), (X_ + .012, H + .030, z), (X_, y, z)], .012, RK, seg=7); box((.022, .040, .055), (xr + .003, s.yg + .012, z), KP, r=.003); rod((X_, y, z), (X_ + .03, y + .085, z), .010, RK, 6)
    for x in (-.35, .35): [rod((x, y, z), (x * 1.04, y + .085, z + d), .010, RK, 6) for z, d in ((z0, 0), (z1, 0))]
    for x in (-.51, -.17, .17, .51): spot(x, H + .125, z1 + .060, .068, col='#22231f', rim=TEE)
    yT = y + .120; lathe([(.001, -.56), (.055, -.562), (.092, -.55), (.103, -.52), (.100, -.31), (.092, -.28), (.100, -.25), (.104, 0), (.100, .25), (.092, .28), (.100, .31), (.103, .52), (.092, .55), (.055, .562), (.001, .56)], (0, yT, -1.86), CANV, 'x', seg=16)
    for x in (-.28, .28): ring(.095, .005, (x, yT, -1.86), LEA, 'x', seg=16, n=5); box((.030, .006, .045), (x, yT + .098, -1.86), BRA, r=.002)
    [ring(r_, .004, (k * .561, yT, -1.86), CAND, 'x', seg=14, n=4) for k in (1, -1) for r_ in (.030, .062)]
    cz, cx = -1.38, -.10; box((.78, .150, .46), (cx, y + .090, cz), WOOD, r=.004); [box((.030, .156, .470), (cx + e, y + .091, cz), M('wood', '#8a6a52'), r=.003) for e in (-.36, .36)]
    sheet(lambda u, v: (lambda a, b: [cx + a * .425, y + .174 + .022 * (1 - a * a) * (1 - b * b) + .006 * sin(a * 9 + b * 5) - .075 * (max(smooth(.935, 1, abs(a)), smooth(.90, 1, abs(b)))), cz + b * .270])(1 - 2 * u, 2 * v - 1), [0, .015, .034, .15, .3, .5, .7, .85, .966, .985, 1], [0, .025, .052, .25, .5, .75, .948, .975, 1], (0, 1, 0), CAND, r=.004, deep=.006, back=CAND)
    for e in (-.22, .20): tube([(cx + e, y + .02, cz - .285), (cx + e, y + .13, cz - .278), (cx + e, y + .188, cz - .215), (cx + e, y + .206, cz), (cx + e, y + .188, cz + .215), (cx + e, y + .13, cz + .278), (cx + e, y + .02, cz + .285)], .007, M('matte', '#c9b27a'), seg=6, res=1)
    TR = M('part', '#a0673a'); o_ = round_rect(1.10, .165, .02, 2); px = X_ + .0805; plate(o_, .006, (px, y + .050, -.95), TR, (0, 90, 0), r=0, holes=[[(a + .023 * cos(t), e + .023 * sin(t)) for t in span(0, TAU, 8)[:-1]] for a in span(-.45, .45, 6) for e in (-.040, .040)])
    for e in (-.0835, .0835): box((.024, .006, 1.10), (px - .0105, y + .050 + e, -.95), TR, r=.002)
    for z in (-1.30, -.60): sweep([(X_ + .040 + a, y + .050 + e, z) for a, e in round_rect(.092, .190, .012, 2)], round_rect(.004, .035, .001, 1), LEA, out=lambda i, p: (p[0] - X_ - .04, p[1] - y - .05, 0), closed=True); box((.010, .030, .045), (X_ + .090, y + .06, z), ST, r=.002)
    q = (-X_ - .050, y + .045); rod((*q, -1.55), (*q, -.62), .0135, M('matte', '#b98d55'), 8); lathe([(.017, 0), (.020, .02), (.020, .11), (.015, .13)], (*q, -.66), KP, 'z', seg=10); tube([(q[0], q[1], -1.54), (q[0], q[1] + .045, -1.60), (q[0], q[1] - .045, -1.60)], .009, M('matte', '#b98d55'), seg=6, res=1, smooth_=False, closed=True); sheet(lambda u, v: (lambda t: [q[0] - .006 - .030 * (1 - (2 * u - 1) ** 2) + .018, q[1] + (u - .5) * .175 * (1 - t ** 3) ** .6, -.55 + .24 * t])(v * .995), 6, [0, .15, .4, .65, .8, .9, .97, 1], (-1, 0, 0), ST, r=.002, deep=.004, back=ST)
    for z in (-1.30, -.75): box((.052, .050, .022), (q[0] + .012, q[1], z), KP, r=.003)
    # ---- the load floor: ribs, a wall of canvas behind the bench, bags on the sides
    room(s, -2.272, '#35322b', side='#4a4636', mats_='#1f1d1a', kind='rubber', sill=M('metal', '#a9a49a')); footwell(s, PAINT(.72), '#35322b', kick_=PAINT(.80), col='#33322b', flap='#a8322a', yb=1.218); [rod((x, 1.022, .980), (x, 1.022, 1.075), .004, ST, 5) for x in (.185, .80)]
    for i in range(5): z = -2.16 + i * .22; sweep([(-.60, s.floor + .0085, z), (.60, s.floor + .0085, z)], [(-.002, -.018), (.008, -.012), (.008, .012), (-.002, .018)], M('part', '#6d675a'), out=(0, 1, 0), sharp=30)
    box((1.62, .46, .018), (0, .72, -1.17), M('part', '#5d5a4c'), r=.005); pad((1.40, .36, .020), (0, .73, -1.183), CANV, r=.2, n=2); [box((.030, .44, .006), (x, .73, -1.1935), LEA, r=.001) for x in (-.45, .45)]
    with half():
        for z in (-1.42, -1.74, -2.04): x = s.hw(z, 1.05) - .036; pad((.050, .180, .250), (x - .018, 1.045, z), CANV, r=.3, n=2); pad((.060, .070, .256), (x - .020, 1.110, z), CAND, r=.35, n=2); box((.006, .060, .022), (x - .051, 1.070, z), LEA, r=.001); box((.004, .016, .026), (x - .055, 1.055, z), BRA, r=0)
    # ---- the dashboard: a steel panel with rivets under a roll of canvas
    RAD = (-.262, 1.092); D = Dash(s, [(-.030, .012), (.030, .014), (.090, .016), (.135, .021), (.170, .024), (.196, .012), (.205, -.008), (.198, -.028), (.186, -.036), (.194, -.176), (.186, -.184), (.150, -.200), (.080, -.210)], [(0, 7, CANV, 1), (7, 8, LEA, 1), (8, 9, PAINT(.94, 'frame'), 5), (9, 12, KP, 1)], 7, RAD, xs=(-.40, -.80), bezel=K, bow=.012)
    y0, y1 = 1.034, 1.158; P_ = [v3(D.f(q, 5.6)) + v3([0, .003, -.004]) for q in span(-.96, .96, 76)]; tube([p + v3([0, .004 * (-1) ** i, .010 * (-1) ** i]) for i, p in enumerate(P_)], .0024, M('matte', '#e0d3a8'), seg=4, res=1, smooth_=False); binnacle(s, '#3a382f', lip=.034, seam='#c9b98c')
    for y in (y0, y1): [cyl(.0052, .004, D.on(x, y, .001), ST, 'z', seg=6, r=0) for x in span(-.86, .10, 9)]
    glovebox(D, -.595, 1.108, .330, .078, PAINT(.80, 'frame')); vent_round(D.at(-.845, 1.096), .033, K); vent_round(D.at(.850, 1.096), .033, K); gauge(D.at(-.108, 1.112), .033, face='#e9dfc4', ink='#2a241c', hand='#a8322a', turn_=40, rim=K); gauge(D.at(-.020, 1.112), .033, face='#17191a', ink='#e4ddc8', hand='#ff7a3a', turn_=-60, rim=K)
    [toggle(D.at(x, 1.056, .001), up=i % 2 == 0, guard=M('plastic', '#a8322a') if i == 0 else None) for i, x in enumerate((-.130, -.092, -.054, -.016, .022))]; pull(D.at(.085, 1.120), .011, '#e2d6b8'); pull(D.at(.085, 1.066), .011, '#a8322a')
    tube([D.on(-.42, 1.044, -.002), D.on(-.425, 1.044, .040), D.on(-.45, 1.044, .052), D.on(-.595, 1.044, .054), D.on(-.74, 1.044, .052), D.on(-.765, 1.044, .040), D.on(-.77, 1.044, -.002)], .0115, K, seg=8, res=2); [lathe([(.020, 0), (.019, .005), (.012, .008)], D.on(x, 1.044, 0), ST, '-z', seg=10) for x in (-.42, -.77)]
    yS = s.belt - .330; zS = lambda v: lerp(s.zc - .03, s.zc - .205, v); sheet(lambda u, v: [lerp(-.17, -.80, u), yS + .040 * smooth(.88, 1, v), zS(v)], [0, .02, .5, .98, 1], [0, .5, .87, .94, 1], (0, 1, 0), PAINT(.80, 'frame'), r=.003, deep=.008, back=KP); [box((.008, .145, .15), (x, yS + .060, s.zc - .11), KP, r=.002) for x in (-.17, -.80)]; skin(lambda u, v: [lerp(-.18, -.79, u), yS + .0025, zS(v * .82)], 1, 1, (0, 1, 0), RIB)
    lathe([(.001, -.17), (.026, -.17), (.028, -.165), (.028, .165), (.026, .17), (.001, .17)], (-.40, yS + .031, s.zc - .10), M('matte', '#d9cda4'), 'x', seg=12); ring(.0285, .003, (-.40, yS + .031, s.zc - .10), M('matte', '#a8322a'), 'x', seg=12, n=4); box((.10, .055, .075), (-.68, yS + .031, s.zc - .10), M('matte', '#d8d2c0'), r=.006, seg=2); [box((a, .0015, b), (-.68, yS + .0595, s.zc - .10), M('matte', '#a8322a'), r=0) for a, b in ((.040, .012), (.012, .040))]
    yc = ridge_box(s, -.465, .245, .230, lambda z: .110 + .045 * smooth(.12, .02, z) * smooth(-.31, -.23, z), PAINT(.76, 'frame'), ramp=.045); pad((.215, .034, .22), (0, yc(-.11) + .012, -.11), CANV, r=.4, n=3); [box((.222, .006, .022), (0, yc(-.11) + .030, z), LEA, r=.001) for z in (-.17, -.05)]        # a tin box with a cushion on it
    for x, col in ((.045, '#a8322a'), (-.045, '#d0a23a')): lathe([(.028, -.004), (.026, .006), (.016, .018), (.017, .026), (.008, .036)], (x, yc(.165), .165), R_, seg=10); rod((x, yc(.165) + .02, .165), (x, yc(.165) + .150, .150), .0055, ST, 6); ball(.017, (x, yc(.165) + .160, .149), M('plastic', col), seg=9)           # low gears, and the lock of the axles
    handbrake((0, yc(-.36) + .002, -.375), l=.22, deg=28, grip='#23221d', boot='#74492a')
    visors(s, CANV, clip='#26251f', card='#d8d2c0'); z = -.28; dome((0, v3(lin(.5, bz(z)))[1] + .002, z), r=.052, rim=K)
    with half(): handle_over(s, -.52, col='#26251f'); handle_over(s, .40, col='#26251f')
    # ---- what comes off
    for sl, d in (('doorL', dF), ('doorBL', dB)):
        L_ = Leaf(s, sl, capping=PAINT(.80, 'frame'), w=.030); L_.calm = None; za, zb = d['z0'], d['z1']; front = sl == 'doorL'; hy = L_.hy; zm = L_.zm; a = af if front else ab
        with at(sl):
            front or cladding(s, a, .070, CL, R_, n=6, zlo=za + .006)
            sweep([(s.hw(z, 1.142) + .0015, 1.142, z) for z in span(za + .008, zb - .008, 5)], [(-.004, -.014), (.002, -.014), (.0035, -.011), (.0035, .011), (.002, .014), (-.004, .014)], TEE, sharp=40); [cyl(.005, .003, (s.hw(z, 1.142) + .006, 1.142, z), ST, 'x', seg=6, r=0) for z in span(za + .035, zb - .035, 7)]
            z, y = za + .120, 1.018; x = s.hw(z, y); sheet(lambda u, v: [s.hw(z, y) + .0068 - .0045 * max(0, sin(u * PI) * sin(v * PI)) ** .6, y + (v - .5) * .058, z + (u - .5) * .165], 6, 4, (1, 0, 0), KP, r=.003, deep=.005); lathe([(.001, .030), (.012, .029), (.013, .012), (.018, .008), (.019, 0)], (x, y, z - .048), ST, rot=(0, 0, -90), seg=12); tube([(x + .023, y, z - .048), (x + .026, y, z + .010), (x + .022, y - .004, z + .068)], .0085, ST, seg=7, res=2, radii=[1.1, 1, .8]); lathe([(.001, .008), (.008, .007), (.010, 0)], (x, y, z + .072), BRA, rot=(0, 0, -90), seg=10)
            for y in (.655, 1.035): x = s.hw(zb - .02, y); cyl(.0115, .072, (x + .012, y, zb - .004), KP, seg=8); box((.010, .058, .046), (x + .003, y, zb - .034), KP, r=.002); [bolt((x + .010, y + e, zb - .038), ST, .006, 'x') for e in (-.017, .017)]
            L_.board(PAINT(.82, 'frame')); L_.rail(hy + .078, [(-.004, -.010), (.006, -.007), (.006, .007), (-.004, .010)], KP); L_.pad(za + .035, zb - .035, hy - .095, hy + .055, CANV, o=.0600, puff=.011, nv=[0, .07, .18, .5, .82, .93, 1], nu=[0, .02, .06, .165, .167, .169, .333, .498, .5, .502, .666, .83, .833, .836, .94, .98, 1], wave=lambda u, v: -.006 * abs(cos(u * 3 * PI)) ** 14)
            za_, zb_ = zm - .16, zm + .13; x = lambda z: L_.inn(z, hy - .075, .075); sweep([(x(za_) + .004, hy - .075, za_), (x(za_) - .020, hy - .080, za_ + .035), (x(zm) - .034, hy - .085, zm), (x(zb_) - .020, hy - .080, zb_ - .035), (x(zb_) + .004, hy - .075, zb_)], round_rect(.007, .034, .002, 1), LEA, out=(-1, 0, 0)); [box((.006, .044, .030), (x(z) - .001, hy - .075, z), ST, r=.002) for z in (za_, zb_)]           # a strap to pull it shut
            L_.rose(KP); L_.lever(za + .150, hy + .030, cup=KP, o=.070); pa, pb = (za + .05, zb - .10) if front else (za + .34, zb - .05); lo = max(L_.low(pa), L_.low(pb)) + .016; top_ = min(lo + .165, hy - .125)
            sheet(lambda u, v: (lambda z, y: [L_.inn(z, y, .062) - .036 * smooth(0, .06, u) * smooth(1, .94, u) * (.7 + .3 * v), y, z])(lerp(pa, pb, u), lerp(lo, top_, v)), [0, .03, .06, .3, .5, .7, .94, .97, 1], [0, .3, .7, 1], (-1, 0, 0), CANV, r=.003, deep=.006, back=CAND)
            for t in (.27, .73): z = lerp(pa, pb, t); sweep([(L_.inn(z, y, .062) - (.0385 if y < top_ + .002 else .004) * (.7 + .3 * clamp((y - lo) / (top_ - lo))), y, z) for y in (lo + .03, top_ - .03, top_ + .001, top_ + .030)], round_rect(.004, .026, .001, 1), LEA, out=(-1, 0, 0)); box((.005, .022, .032), (L_.inn(z, top_ - .05, .062) - .041, top_ - .05, z), BRA, r=.001)
    cr = lambda q, w: .020 * smooth(.42, .24, abs(q)) * smooth(0, .10, w) + .004 * math.exp(-((abs(q) - .82) / .05) ** 2); lid(s, 'hood', ribs=False, liner='#6c6a55', crease=cr); underlid(s, 'hood', '#4a4636', '#8a8468', cells=(6, 3), crease=cr); bay(s); F_ = s.F; zw = lambda w: lerp(F_['z0'] + .005, F_['z1'] - .005, w); wz = lambda z: s.hx(z) - .006; yh = lambda x, z: s.top(x, z) + .002 + cr(x / wz(z), clamp((z - F_['z0']) / (F_['z1'] - F_['z0'])))
    with at('hood', half=True):
        for i in range(5):
            z = zw(.22) + i * .052; box((.17, .014, .020), (.50, yh(.50, z) + .0010, z), M('matte', '#121110'), r=0); sweep([(x, yh(x, z) + .0045 + .012 * (1 - abs((x - .50) / .090) ** 4), z + .012) for x in span(.41, .59, 5)], [(-.008, -.016), (.002, -.014), (.004, .0), (.001, .012), (-.008, .014)], PAINT(name='frame'), out=(0, 1, 0), sharp=60)
        for w in (.62, .90): z = zw(w); box((.034, .030, .11), (.60, yh(.60, z) + .008, z), R_, r=.005); [bolt((.60, yh(.60, z) + .024, z + e), ST, .006) for e in (-.035, .035)]      # rubber blocks: things may lie on it
        z = zw(.04); box((.050, .008, .075), (.42, yh(.42, z) + .006, z), KP, r=.002); [bolt((.42, yh(.42, z) + .011, z + e), ST, .006) for e in (-.02, .02)]
    with at('hood', half=True): [box((.030, .034, .030), (.80 * wz(zw(w)), yh(.80 * wz(zw(w)), zw(w)) - .021, zw(w)), KP, r=0) for w in (.18, .82)]      # clips of the mat
    with at('hood'): z = zw(.950); box((.05, .040, .030), (0, yh(0, z) - .026, z), KP, r=.002); z = zw(.965); tube([(-.055, yh(0, z) - .004, z), (-.045, yh(0, z) + .026, z), (.045, yh(0, z) + .026, z), (.055, yh(0, z) - .004, z)], .007, KP, seg=6, res=1, smooth_=False)
    # the gate: a band of glass, below it the spare wheel in its cover and a tin of water
    fz = lambda x: .018 * (1 - (x / (gw / 2)) ** 2); hw_, y_a, y_b = gw / 2 - .005, Y - gh / 2 + .006, Y + gh / 2 - .004; ym = 1.360; PT = lambda x, y: [x, y, Z - .012 - fz(x) + .010 * smooth(.735, .715, abs(x)) * smooth(.845, .865, y) * smooth(1.345, 1.325, y)]; win = (0, 1.640, 1.42, .420, .055)
    with at('trunk'):
        holewall(lambda a, e: (a * hw_, lerp(ym, y_b, (e + 1) / 2)), win, PT, BK, M('paint', '#ffffff', 'frame'), M('plastic', '#57503f'), deep=.032, vs=(0, .35, 1))
        U = sorted({0, 1, .3, .5, .7, *[(k * x / hw_ + 1) / 2 for k in (1, -1) for x in (.79, .737, .713)]}); sheet(lambda u, v: PT((1 - 2 * u) * hw_, lerp(y_a, ym + .001, v)), U, [(y - y_a) / (ym + .001 - y_a) for y in (y_a, y_a + .01, .843, .867, 1.0, 1.15, 1.323, 1.347, ym + .001)], BK, M('paint', '#ffffff', 'trunk'), deep=.032, back=M('plastic', '#57503f'), hem=True)
        for k in (1, -1): box((.012, .72, .030), (k * (hw_ - .004), y_b - .36, Z + .009), PAINT(.9, 'frame'), r=.002)
        box((2 * hw_, .012, .030), (0, y_b - .003, Z + .009), PAINT(.9, 'frame'), r=.002); g_ = lambda u, v: PT((.5 - u) * win[2], win[1] + (v - .5) * win[3]); L = [(.5 - a / win[2], .5 + e / win[3]) for a, e in round_rect(win[2], win[3], win[4], 4)]; L = dense(L, 8); seal(g_, L, .014, TEE, out=BK); pane(g_, L, 'window', out=BK, n=6)
        for k in (1, -1): x = k * (gw / 2 - .045); rod((x, y_b - .06, Z + .036), (x, 1.46, Z + .036), .006, ST, 6); rod((x, 1.47, Z + .036), (x, 1.20, Z + .036), .011, K, 8); [box((.030, .040, .036), (x, e, Z + .028), KP, r=.003) for e in (y_b - .055, 1.20)]; box((.10, .026, .050), (k * .50, y_b - .006, Z - .020), KP, r=.004)
        x, y, z = .300, 1.105, Z - .018; [box((.30, .040, .030), (x, y + e, z + .002), KP, r=.003) for e in (-.10, .10)]; lathe([(.262, .010), (.292, .022), (.300, .050), (.300, .118), (.288, .140), (.262, .150), (.10, .152), (.001, .152)], (x, y, z), CANV, '-z', seg=30, smooth_=50); lathe([(.296, .006), (.304, .012), (.306, .030), (.298, .040)], (x, y, z), M('rubber', '#1f1d1b'), '-z', seg=28)
        ring(.285, .0045, (x, y, z - .143), LEA, 'z', seg=30, n=5); words('TUSKER', .078, (x, y + .120, z - .1525), M('matte', '#4a3f2a'), .0010, rot=(0, 180, 0), bold=.002); [tube([(x + k * .020, y - .100, z - .1530), (x + k * .075, y - .085, z - .1545), (x + k * .110, y - .030, z - .1550), (x + k * .100, y + .040, z - .1530)], .012, IV, seg=6, res=2, radii=[1.1, 1, .7, .2]) for k in (1, -1)]
        x, y = -.420, 1.090; OLV = M('part', '#66633f'); pad((.340, .420, .130), (x, y, z - .080), OLV, r=.22, n=3); [sweep([(x + k * a * .115, y + a * .145, z - .1445) for a in (-1, -.5, 0, .5, 1)], [(-.004, -.010), (.005, -.005), (.005, .005), (-.004, .010)], OLV, out=BK) for k in (1, -1)]
        for e in (-.075, 0, .075): tube([(x + e, y + .205, z - .045), (x + e, y + .245, z - .050), (x + e, y + .245, z - .110), (x + e, y + .205, z - .115)], .0075, OLV, seg=6, res=1, smooth_=False)
        lathe([(.028, 0), (.028, .020), (.024, .026), (.001, .027)], (x + .130, y + .200, z - .080), ST, 'y', seg=12); box((.370, .030, .150), (x, y - .218, z - .070), KP, r=.003); [box((.016, .200, .150), (x + k * .178, y - .130, z - .070), KP, r=.003) for k in (1, -1)]; box((.372, .034, .005), (x, y + .040, z - .1500), LEA, r=.001); [box((.005, .034, .150), (x + k * .1745, y + .040, z - .074), LEA, r=.001) for k in (1, -1)]; box((.050, .046, .006), (x + .06, y + .040, z - .1535), BRA, r=.001)
        x, y = -.125, 1.05; box((.056, .200, .014), (x, y, z - .004), KP, r=.003); lathe([(.001, .040), (.012, .038), (.013, .010), (.018, 0)], (x, y + .055, z - .008), ST, '-z', seg=10); tube([(x, y + .060, z - .042), (x, y, z - .046), (x, y - .075, z - .040)], .0095, ST, seg=7, res=2, radii=[1.1, 1, .8]); lathe([(.001, .008), (.009, .007), (.011, 0)], (x, y - .080, z - .010), BRA, '-z', seg=10)
        tube([(.05, 1.440, Z - .052), (.20, 1.450, Z - .052), (.42, 1.466, Z - .044)], .005, K, seg=5, res=1, smooth_=False); lathe([(.001, .030), (.022, .028), (.028, .010), (.028, 0)], (.05, 1.434, Z - .026), K, '-z', seg=12)
        pad((1.30, .32, .016), (0, 1.105, Z + .028), CANV, r=.2, n=2); [box((.026, .30, .004), (x, 1.105, Z + .038), LEA, r=0) for x in (-.40, .40)]
    # ---- in front a channel, a winch, two tusks in iron sleeves; behind a step and the hook
    x, y, z = s.S['bumperF']['at']; w_, h, d_ = s.S['bumperF']['size']; hh = h / 2 + .004; sec = [(-.03, -hh), (.040, -hh), (.052, -hh + .012), (.052, hh - .012), (.040, hh), (-.03, hh)]
    def hooks(k, x, z, e): box((.05, .075, .012), (k * x, y, z + e * .057), M('part', '#7d2a20'), r=.003); tube([(k * x, y + .022, z + e * .060), (k * x, y + .034, z + e * .096), (k * x, y + .002, z + e * .118), (k * x, y - .034, z + e * .102), (k * x, y - .038, z + e * .078)], .0115, RED, seg=7, radii=[1.2, 1.1, 1.1, 1, .7])
    with at('bumperF', 'body'):
        end = lambda q: -.10 * smooth(.78, 1, abs(q)); sweep([(q * w_ / 2, y, z + end(q)) for q in (-1, -.97, -.90, -.82, -.76, 0, .76, .82, .90, .97, 1)], sec[::-1], KP, out=FR, sharp=40)
        for k in (1, -1):
            hooks(k, .62, z, 1); box((.06, .07, .13), (k * w_ * .24, y - .01, z - .06), KP, r=.004); box((.05, .034, .010), (k * .82, y + .01, z + .056 + end(.82 / (w_ / 2))), AMB, r=.003)
            box((.120, .120, .014), (k * .335, y, z + .058), KP, r=.004); [bolt((k * .335 + e, y + q, z + .067), ST, .009, 'z') for e in (-.044, .044) for q in (-.044, .044)]
            T = [(.335, -.020, .055), (.350, -.002, .100), (.372, .045, .140), (.392, .130, .172), (.392, .230, .176), (.366, .325, .156), (.318, .400, .122)]; T = [(k * a, y + b, z + e) for a, b, e in T]; horn(T[:4], .040, KP, seg=14, res=3, radii=[1.05, 1.05, 1.02, .98]); horn(T[2:], .0345, IV, seg=14, res=3, radii=[1.0, 1.0, .84, .56, .12]); d_ = unit(v3(T[3]) - v3(T[2])); lathe([(.0385, -.012), (.044, -.008), (.044, .008), (.0365, .012)], T[3], BRA, rot=(math.degrees(math.atan2(d_[2], d_[1])), 0, 0), seg=16)
        box((.36, .13, .010), (0, y, z + .056), KP, r=.004); box((.20, .055, .006), (0, y, z + .062), M('matte', '#0e0d0c'), r=.001); [cyl(.015, .22, (0, y + e, z + .078), ST, 'x', seg=12) for e in (-.036, .036)]; [cyl(.015, .060, (k * .098, y, z + .082), ST, seg=12) for k in (1, -1)]; [box((.012, .12, .045), (k * .125, y, z + .075), KP, r=.002) for k in (1, -1)]
        tube([(.02, y, z + .06), (.02, y - .003, z + .115), (.03, y - .03, z + .125)], .006, ST, seg=6); tube([(.03, y - .025, z + .125), (.012, y - .050, z + .125), (.028, y - .080, z + .125), (.052, y - .066, z + .125)], .009, RED, seg=7)
        for k in (1, -1): sheet(lambda u, v: [k * lerp(.56, .86, u), y + hh + .002, z - .024 + .055 * v + end(lerp(.56, .86, u) / (w_ / 2))], 3, 1, (0, 1, 0), ST, r=.002, deep=.004)
    x, y, z = s.S['bumperB']['at']
    with at('bumperB', 'body'):
        sweep([(q * w_ / 2, y, z + .05 * smooth(.8, 1, abs(q))) for q in (-1, -.97, -.90, -.82, 0, .82, .90, .97, 1)], sec, KP, out=BK, sharp=40); sheet(lambda u, v: [(1 - 2 * u) * .52, y + hh + .003, z - .046 + .070 * v], 1, 1, (0, 1, 0), ST, r=.002, deep=.004); [box((.085, .005, .010), (-.42 + i * .14, y + hh + .006, z - .012), M('metal', '#6f6d66'), (0, 28 if i % 2 else -28, 0), r=0) for i in range(7)]
        for k in (1, -1): hooks(k, .52, z, -1); box((.06, .07, .13), (k * w_ * .24, y - .01, z + .06), KP, r=.004); box((.09, .030, .010), (k * .78, y + .015, z - .055 + .05 * smooth(.8, 1, .78 / (w_ / 2))), M('plastic', '#8a2a20'), r=.003)
        box((.10, .06, .09), (0, y - .062, z - .04), KP, r=.005); cyl(.014, .05, (0, y - .022, z - .066), ST, seg=8); ball(.026, (0, y + .014, z - .066), ST, seg=12)
    headlamp(s, 'lampL', .095, rim=K)
    with at('lampL'):
        for e in (-.048, 0, .048): h_ = math.sqrt(.097 ** 2 - e * e); tube([(lx + e, ly - h_, lz + .026), (lx + e, ly - h_ * .6, lz + .066), (lx + e, ly + h_ * .6, lz + .066), (lx + e, ly + h_, lz + .026)], .0042, KP, seg=5, res=1)
    mirror(s, 'box', '#2b2a26')
    # ---- the seats: canvas laced into a frame of tubes, a rolled-up blanket for the head
    C = Chair(s, w=.470, rest=.68, lean=11); FRM = M('metal', '#9b9588')
    with at('seatL'):
        C.cushion(CANV, CAND, taper=curve([(-1, .80), (-.7, .90), (-.3, .97), (.2, 1.), (1, 1.)]), pleats=4, bolster=.050, rise=.006, across=(.42, .60), groove=.009); C.back(CANV, CAND, taper=curve([(-1, .92), (0, 1.), (1, .94)]), w=.420, pleats=4, bolster=.045, rise=.006, across=(.15, .30), groove=.009, q0=.09, q1=.40); C.piping(LEA, r2=(.05, .42)); R = C.R; w2 = C.W / 2
        tube([C.on2(a * (w2 + .013), b * R, -.012) for a, b in ((-1, -1.05), (-1.02, -.4), (-1.02, .3), (-1, .86))] + [C.on2(a * (w2 + .013), R * 1.05, -.012) for a in (-.84, .84)] + [C.on2(a * (w2 + .013), b * R, -.012) for a, b in ((1, .86), (1.02, .3), (1.02, -.4), (1, -1.05))], .0125, FRM, seg=8, res=2)
        C.shell(CAND, -.72, .82, w=.80, bulge=.004); zz = [C.on2((1 if i % 2 else -1) * (w2 * .78 if (i // 1) % 2 else w2 * .78), lerp(-.76, .74, i / 13) * R, -.0665) for i in range(14)]; tube(zz, .0030, M('matte', '#e0d3a8'), seg=4, res=1, smooth_=False); C.runners(col='#3a382f', dx=.30, hinge='#3a382f', knob=BRA); C.buckle('#26251f')
        for e in (1, -1):
            for h_ in (-.55, .05, .62): tube([C.on2(e * (w2 - .012), h_ * R, .038), C.on2(e * (w2 + .018), h_ * R, .010), C.on2(e * (w2 + .028), h_ * R, -.014), C.on2(e * (w2 + .008), h_ * R, -.034), C.on2(e * (w2 - .030), h_ * R, -.056)], .0052, LEA, seg=5, res=1)
        p = C.on2(0, R * 1.05 + .062, .004); lathe([(.001, -.155), (.030, -.156), (.050, -.146), (.055, -.12), (.053, -.085), (.048, -.075), (.053, -.065), (.055, 0), (.053, .065), (.048, .075), (.053, .085), (.055, .12), (.050, .146), (.030, .156), (.001, .155)], p, M('plaid', '#a8653c'), 'x', seg=14)
        for e in (1, -1): ring(.050, .0050, p + v3([e * .075, 0, 0]), LEA, 'x', seg=14, n=5); box((.026, .070, .008), C.on2(e * .075, R * 1.05 + .010, -.010), LEA, (-11, 0, 0), r=.002)


if __name__ == '__main__': run()
