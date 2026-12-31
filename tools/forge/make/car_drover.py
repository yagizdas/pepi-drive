import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from car import *
import car as C_
from car_muckle import *                                                # the tool chest lies there
from car_muckle import _tube, _basis

GREEN, OCHRE, CREAM_, WALNUT = '#2f4d3b', '#b08a42', '#d9caa0', '#7a4a26'      # inside: bottle green hide, ochre cord, walnut


def brow(s, a, mat, out_=.058, low=None, n=18):
    """a round of black rubber screwed on over a wheel. In the section the first number points out of the car, the second towards the hub"""
    az, ay, r = a; t0 = math.asin(clamp(((low or s.sill) - ay) / r, -1, 1)); X = lambda y, z: s.hw(z, min(y, s.belt)); T = span(t0, PI - t0, n)
    sweep([(X(ay + sin(t) * r, az + cos(t) * r), ay + sin(t) * r, az + cos(t) * r) for t in T], [(-.004, .012), (out_ - .014, .012), (out_, .003), (out_ + .002, -.012), (out_ - .010, -.022), (.014, -.046), (.004, -.066), (-.004, -.066)], mat, out=(1, 0, 0), sharp=50)
    for t in span(t0 + .14, PI - t0 - .14, 6): y, z = ay + sin(t) * (r + .052), az + cos(t) * (r + .052); dot((X(y, z) + .010, y, z), (1, .0, 0), .013, M('metal', '#8f8d85'), .5)


def horns(p, k, mat, n=(0, 0, 1), lift=0., seg=7):
    """the mark of the make: the head of a longhorn. p its middle, k its size (1: horns .30 wide), n where it looks"""
    p = v3(p); n = unit(v3(n)); a = unit(np.cross([0, 1, 0], n)); b = np.cross(n, a); P = lambda x, y, o=0.: p + (a * x + b * y + n * o) * k
    sec = [(.019, .046), (.034, .036), (.026, .008), (.019, -.030), (.015, -.052), (.0, -.060)]; L = [(x, y) for x, y in sec] + [(-x, y) for x, y in sec[-2::-1]] + [(-.012, .050), (.012, .050)]; V = [P(x, y, 0) for x, y in L] + [P(x * .62, y * .86 + .002, .017) for x, y in L] + [P(0, 0, .024)]; m = len(L)
    fs = [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)] + [[m + i, m + (i + 1) % m, 2 * m] for i in range(m)]; q = fs[-1]; fs = fs if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]).dot(n) > 0 else [f[::-1] for f in fs]; mesh(V, fs, mat, 30)
    for q in (1, -1): tube([P(q * .012, .040, .010), P(q * .055, .042, .012), P(q * .105, .034, .014 + lift), P(q * .140, .052, .016 + lift), P(q * .152, .088, .012 + lift)], .0098 * k, mat, seg=seg, res=2 if seg > 5 else 1, radii=[1.25, 1.15, .95, .62, .16]); tube([P(q * .024, .028, .010), P(q * .044, .018, .012), P(q * .056, .010, .010)], .0062 * k, mat, seg=4, res=1, radii=[1, 1.1, .3])


@car
def drover():
    """a heavy lorry of the long roads, about 1971: a bright grille in a prow, a painted peak over the windscreen, a pair of long horns, cream bands along its sides, polished tank and bumper, a steel bed over six wheels. Inside bottle green hide sewn in diamonds, walnut and switches"""
    CR = M('metal', CHROME); AL = M('metal', '#c3c3bb'); ST = M('metal', '#8f8d85'); BLK = '#232527'; K = M('plastic', BLK); KP = M('part', '#2b2d2e'); FR = M('part', '#5a3b30'); AMB = '#d8792a'; CREAM = M('matte', CREAM_); DARK_ = M('matte', '#141617'); on0 = Form.on
    line = curve([(.3, 1.505), (1.0, 1.505), (1.7, 1.500), (2.4, 1.450), (3.0, 1.390), (3.34, 1.340)]); w1 = wave(line, lambda z: .022 * smooth(3.36, 3.0, z), .46, .018)
    s = Body('drover', wing=.030, swell=.012, lines=[lambda z: line(z) - .17, line, lambda z: line(z) + .018], press=w1, snout=(.20, .050), trim='#2b4334', trim2='#b8aa84', dashC='#22332a', dashTop='#22332a', corner=.20, round=.30, more=lambda z, y: -.06 * (1 - math.sqrt(max(0, 1 - clamp(1 - (z - .37) / .10) ** 2))), flare=.022, flareW=.12, roll=2.4, gutter=.112, roofP=4.2, roofE=.74, bowR=0, roofR=.006, bowF=.05)
    c = s.c; H = s.H; b = c['bed']; y0, z0, z1, w = b['y'], b['z0'], b['z1'], b['w'] / 2; top = y0 + b['wall']; dF = s.doors['L'][0]
    D_ = curve([(0, .04), (.25, .085), (.70, .085), (.86, .068), (.95, .036), (1, 0)]); prow = lambda a, v: .042 * (1 - smooth(.612, .668, a)) * smooth(1, .86, v)
    def nose(q, v): x0 = q * s.xt(s.zf); y = lerp(s.k['low'], s.top(x0, s.zf), v); x = q * s.hw(s.zf, min(y, s.ys(s.zf))); return [x, y, s.zf + D_(v) * (1 - abs(q) ** 4) ** (1 / 1.8) + prow(abs(x), v)]
    s.nose = nose; s.on = lambda e, x, y: [x, y, z0 - .022] if e == 'tail' else on0(s, e, x, y); nx = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o])
    ROOF = '#cbbd94'; ends(s, nose=False)
    bare_roof(s, ROOF); cant(s, ROOF); wipers_(s, M('metal', '#34373a')); lo, hi, d = edges(s, 'windscreen')
    screen(s, 'windscreen', lo, lambda q: hi(q) - v3([0, .006, 0]), d, chrome=True, seal=.018)
    cabin_(s, .405)
    backwall(s, 2.205, 1.42, .55, .09, .66, M('leather', '#a5966c'))
    weather(s)
    gear_(s)                                                             # its chassis and springs are its own
    # ---- the face: a prow, in it a wide grille of polished slats before a dark mesh, the name over it
    lx, ly, lz = s.S['lampL']['at']; mx, my, mw, mh = 0, 1.180, 1.10, .380; E = holed(s, [(mx, my, mw, mh, .060, 14, 7)], M('paint', '#ffffff', 'nose'), xs=[k * q / s.hw(s.zf, 1.2) for k in (1, -1) for q in (.600, .616, .640, .664, .680, .30, .10)])
    well(E[0], .150, DARK_, M('matte', '#0b0c0c')); lip(E[0], [(-.014, -.004), (.010, -.016), (.030, -.014), (.038, .0), (.034, .016), (.014, .028), (-.014, .026)], CR)
    for i in range(6): y = my + (i - 2.5) * .061; [sweep([nx(x, y, -.004) for x in span(0, .546, 3)], [(-.040, -.004), (-.010, -.015), (.010, -.012), (.017, -.004), (.014, .007), (-.004, .013), (-.040, .005)], AL, out=(0, 0, 1), sharp=50) for _ in both()]
    for x in span(-.51, .51, 14): rod((x, my - mh / 2 + .01, 3.335), (x, my + mh / 2 - .01, 3.335), .0032, M('part', '#3a3d3e'), 3)
    for x in both(.36): sweep([nx(x, my + q, -.026) for q in (-.184, 0, .184)], round_rect(.02, .020, .004, 1), KP, out=(0, 0, 1))
    sweep([nx(0, my + q, .012 + .012 * (1 - (q / .2) ** 2)) for q in (-.195, -.12, 0, .12, .195)], [(-.050, -.030), (.0, -.030), (.012, -.020), (.016, 0), (.012, .020), (.0, .030), (-.050, .030)], PAINT(), out=(0, 0, 1), sharp=60); horns(nx(0, my + .012, .038), .92, CR)
    nn = unit(v3([0, .40, 1])); letters('DROVER', .050, .0110, (0, 0, 0), M('plastic', '#1b1d1f'), .013, nn, gap=.046, wide=1.25, put=lambda x, y: nx(x, 1.441 + y * .93, -.007))
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .82) * .95, lerp(.62, .812, v), s.zf + .012 - .05 * (1 - v)], 6, 2, (0, 0, 1), M('matte', '#232627'))
    with half():
        # lamps in painted pods with a bright ring, turn lamps over them
        q = nx(lx - .02, ly)[2] - lz; lathe([(.070, q - .06), (.108, max(q, -.085)), (.124, -.030), (.1285, .006), (.124, .014)], (lx, ly, lz), PAINT(), 'z', seg=24, smooth_=60); lathe([(.1285, .004), (.129, .013), (.120, .019), (.110, .012), (.106, -.045), (.060, -.085), (.001, -.086)], (lx, ly, lz), CR, 'z', seg=24, smooth_=50)
        tx, ty = .800, 1.342; p = nx(tx, ty); pad((.172, .074, .080), (tx, ty, p[2] - .006), K, (0, 24, 0), r=.28, n=1); d_ = v3([sin(math.radians(24)), 0, cos(math.radians(24))]); lens(v3([tx, ty, p[2] - .006]) + d_ * .036, .150, .054, .014, AMB, d=1, ribs=6, ry=24, nv=4)
        flank(s, 'fenderL', dF['z1'], s.zf, step=.32)
        flank(s, 'quarterL', s.zr, dF['z0'], step=.10); jamb(s, dF['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        arch(s, s.arches[0], lip=0); rocker(s, s.zr + .01, s.arches[0][0] - s.arches[0][2] + .03, PAINT(.9))
        pillarA(s, w=.064, d=.074)
        brow(s, s.arches[0], M('rubber', '#1f2122'))
        zq = lambda y: max(s.zd, s.zR(y)); sheet(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) if y >= s.belt else s.hw(z, y), y, z])(lerp(zq(y) + .004, max(dF['z0'] - .004, s.zR(y) + .085), u)))(lerp(s.ft(.4) - .055, s.yg + .004, v)), [0, .08, .2, .35, .5, .75, 1], 4, (1, 0, -.4), PAINT(), r=.008, deep=.03, back=M('leather', '#a5966c'))
        band_(s, dF['z1'] + .006, 3.120, 11, CREAM, line); band_(s, .478, dF['z0'] - .005, 1, CREAM, line)
        # gills behind the front wheel: a bright frame, four bent blades, dark behind them
        za, zb, ya, yb = 1.755, 2.075, 1.262, 1.392; X = lambda z, y, o=0.: [s.hw(z, y) + o, y, z]; skin(lambda u, v: X(lerp(za, zb, u), lerp(ya, yb, v), .0022), 3, 2, (1, 0, 0), DARK_); sweep([X((za + zb) / 2 + a, (ya + yb) / 2 + e, .001) for a, e in round_rect(zb - za + .010, yb - ya + .010, .018, 2)], [(-.006, -.007), (.006, -.006), (.009, 0), (.006, .006), (-.006, .007)], CR, closed=True, sharp=60)
        for i in range(4): y = lerp(ya, yb, (i + .55) / 4); sweep([X(z, y, .003) for z in span(za + .006, zb - .006, 3)], [(-.003, -.012), (.011, -.014), (.013, -.010), (.001, .012), (-.003, .012)], PAINT(), sharp=40)
        # two steps of chequered aluminium between bent side plates
        for i, (y, xa, xb) in enumerate(((.600, 1.060, 1.190), (.345, 1.035, 1.200))):
            sheet(lambda u, v: [lerp(xa, xb, v), y, lerp(.80, 1.56, u)], [0, .02, .98, 1], [0, .08, .92, 1], (0, 1, 0), AL, r=.006, deep=.040); [dot((lerp(xa, xb, (j + .5) / 3), y, .85 + (k_ + .5 * (j % 2)) * .100), (0, 1, 0), .011, ST, .30, 4) for j in range(3) for k_ in range(7)]; sweep([(xb + .004, y - .020, .80), (xb + .004, y - .020, 1.56)], HALF(.012, .006), M('rubber', '#1f2122'))
        for z in (.80, 1.56): sheet(lambda u, v: [lerp(1.02 + .010 * v, 1.075 + .125 * smooth(.95, .30, v), u), lerp(.305, .72, v), z + (.006 if z > 1 else -.006)], [0, .5, 1], [0, .15, .4, .65, .95, 1], (0, 0, 1 if z > 1 else -1), KP, r=.003, deep=.010)
        # a long bright rail to climb up by
        x_ = s.up(.46, 2.1); tube([(x_ + .004, 1.86, .455), (x_ + .050, 1.880, .455), (x_ + .052, 2.10, .455), (x_ + .050, 2.320, .457), (x_ - .012, 2.345, .457)], .0125, CR, seg=7, res=2); [lathe([(.024, 0), (.022, .006), (.012, .009)], (s.up(.46, y) + .001, y, .456), CR, 'x', seg=12) for y in (1.862, 2.342)]
    # ---- the chassis: two riveted channels from end to end
    with half():
        sweep([(.445, .80, z0 + .03), (.445, .80, .60), (.445, .80, 3.26)], [(.10, -.0), (.10, .055), (.088, .055), (.088, .012), (-.088, .012), (-.088, .055), (-.10, .055), (-.10, 0)], FR, out=(0, 1, 0), sharp=30)
        for i in range(8): z = -3.2 + i * .48; [dot((.446, .80 + e, z), (1, 0, 0), .014, FR) for e in (-.055, .055)]
        sweep([(.445, y0 - .150, z0 + .02), (.445, y0 - .150, z1)], round_rect(.12, .07, .008, 1), FR, out=(0, 1, 0))
        for z in (-3.2, -.75, .05): box((.012, .30, .10), (.488, .96, z), KP, r=.004); [dot((.494, y, z + e), (1, 0, 0), .013, ST, .6) for y, e in ((.86, .025), (.86, -.025), (1.06, 0))]
        for k, L in enumerate((.67, .53, .38)): sweep([(.60, .63 + .0215 * k + .07 * (1 - (t * L / .67) ** 2), -1.89 + t * L) for t in span(-1, 1, 5)], [(-.0095, -.042 + .001 * k), (.0095, -.042 + .001 * k), (.0095, .042 - .001 * k), (-.0095, .042 - .001 * k)], KP, out=(0, 1, 0))      # one pack of springs carries both rear axles
        cyl(.075, .16, (.58, .62, -1.89), KP, 'x', seg=12); lathe([(.001, .03), (.030, .03), (.055, .015), (.06, 0)], (.66, .62, -1.89), FR, 'x', seg=10)
        for k, L in enumerate((.50, .38, .25)): sweep([(.62, .60 - .0215 * k + .11 * (t * L / .5) ** 2, 2.5 + t * L) for t in span(-1, 1, 5)], [(-.0085, -.038 + .001 * k), (.0085, -.038 + .001 * k), (.0085, .038 - .001 * k), (-.0085, .038 - .001 * k)], KP, out=(0, 1, 0))
        tandem_(s, K, CR); [rod((.46, 1.03, z), (.82, 1.120, z), .014, KP, 6) for z in (-.98, -1.89, -2.80)]
        box((.36, .40, .012), (.955, .52, -3.235), M('rubber', '#232526'), (-3, 0, 0), r=.004); box((.37, .035, .018), (.955, .715, -3.222), AL, r=.003); box((.34, .055, .006), (.955, .352, -3.2505), AL, (-3, 0, 0), r=.001); box((.012, .30, .04), (.80, .86, -3.222), KP, r=.003); rod((.42, .82, -3.21), (.80, .82, -3.21), .014, KP, 6); [box((.10, .104, .10), (.430, .946, z), M('rubber', '#1c1e1f'), r=.006) for z in (.62, 1.62)]; box((.18, .15, .10), (.495, .73, -1.89), KP, r=.006)
    for k in both(): horns((k * .955, .51, -3.2425), 1.05, CREAM, (0, -.05, -1), seg=4)
    for z in (-3.3, -1.89, -.45, .5): box((.90, .13, .08), (0, .80, z), FR, r=.008)
    for a, e in (((0, .86, 1.1), (0, .60, -1.12)), ((0, .60, -1.32), (0, .60, -2.46))): rod(a, e, .036, KP, 6)
    # the tank on the left: polished, held by two bands; on the right a chest with a chequered lid
    TK = M('metal', '#b9bbb5'); SQ = lambda a, r, x, y, z: [(x + p, y + q, z) for p, q in round_rect(a, a, r, 3)]; sweep([(.885, .945, z) for z in (-.395, -.375, .215, .235)], round_rect(.42, .42, .085, 4), TK, sharp=50); sweep([(.885, .945, z) for z in (.232, .240)], round_rect(.34, .34, .06, 3), TK)
    for z in (-.27, .11): sweep(SQ(.434, .09, .885, .945, z), [(-.0035, -.0225), (.0035, -.021), (.0035, .021), (-.0035, .0225)], CR, out=lambda i, p: (p[0] - .885, p[1] - .945, 0), closed=True); box((.03, .05, .05), (1.108, .77, z), KP, r=.004); nut((1.108, .738, z), (0, -1, 0), .012, ST, .6); box((.40, .05, .05), (.68, .725, z), KP, r=.005)
    for z in (-.375, .215): sweep(SQ(.424, .087, .885, .945, z), [(-.003, -.006), (.003, 0), (-.003, .006)], TK, out=lambda i, p: (p[0] - .885, p[1] - .945, 0), closed=True)
    CH_ = M('part', '#3b3f40'); box((.42, .345, .60), (-.88, .935, -.08), CH_, r=.012, seg=2); sheet(lambda u, v: [lerp(-.660, -1.106, v), 1.124 + .006 * sin(v * PI), lerp(-.388, .228, u)], [0, .03, .5, .97, 1], [0, .04, .5, .96, 1], (0, 1, 0), AL, r=.006, deep=.030); [dot((-.72 - .075 * i, 1.128 + .004 * sin((i + 1) / 6 * PI), -.34 + (j + .5 * (i % 2)) * .068), (0, 1, 0), .012, ST, .25, 4) for i in range(5) for j in range(8)]
    sheet(lambda u, v: [-1.094, lerp(.79, 1.070, v), lerp(-.350, .190, u)], [0, .03, .97, 1], [0, .06, .94, 1], (-1, 0, 0), M('part', '#34383a'), r=.008, deep=.010); sweep([(-1.0965, .93 + e, -.08 + a) for a, e in round_rect(.44, .18, .03, 3)], [(-.004, -.010), (.004, -.004), (.004, .004), (-.004, .010)], M('part', '#34383a'), out=(-1, 0, 0), closed=True, sharp=60)
    for z in (-.25, .09): box((.012, .080, .036), (-1.104, 1.070, z), CR, r=.003); tube([(-1.112, 1.095, z - .010), (-1.124, 1.080, z - .010), (-1.124, 1.045, z), (-1.124, 1.080, z + .010), (-1.112, 1.095, z + .010)], .0035, CR, seg=5, res=1, smooth_=False); box((.40, .05, .05), (-.68, .725, z), KP, r=.005)
    # it breathes behind the cab, high above the dust: a painted drum, a bright pipe, a cap like a mushroom
    ax, az = 1.0, .272; lathe([(.001, 1.42), (.036, 1.42), (.050, 1.44), (.054, 1.48), (.054, 1.84), (.044, 1.88), (.034, 1.90)], (ax, 0, az), PAINT(), seg=16, smooth_=50); lathe([(.034, 1.895), (.034, 2.30), (.040, 2.31)], (ax, 0, az), CR, seg=16); lathe([(.040, 2.305), (.066, 2.320), (.069, 2.335), (.064, 2.385), (.046, 2.420), (.001, 2.434)], (ax, 0, az), K, seg=14, smooth_=60); [ring(.0555, .0045, (ax, y, az), CR, seg=14, n=3) for y in (1.53, 1.79)]
    for i in range(9): a_ = i / 9 * TAU; slit((ax + .0672 * cos(a_), 2.356, az + .0672 * sin(a_)), (cos(a_), .10, sin(a_)), .034, .010, DARK_, (0, 1, 0))
    # ---- the bed
    def dirty(base, s_=.45):
        def f(p, n_): i = rnd(int(p[2] * 3.1) + int((p[0] + 9) * 4.3) * 17, 1); q = clamp((i - .55) * 2) * s_; a = [int(base[j:j + 2], 16) for j in (1, 3, 5)]; r_ = (0x7a, 0x52, 0x38); return '#%02x%02x%02x' % tuple(int(clamp(lerp(x, y, q), 0, 255)) for x, y in zip(a, r_))
        return f
    GAL = M('part', '#8f948f'); nr = 10; us = sorted({0, 1, *[clamp((i + q) / nr) for i in range(nr) for q in (.10, .18, .82, .90)]}); ribs = lambda u: (lambda q: smooth(.10, .18, q) * (1 - smooth(.82, .90, q)))((u * nr) % 1); ZA, ZB = z1 - .30, z0 + .30
    skin(lambda u, v: [(1 - 2 * u) * w, y0 - .013 + .013 * ribs(u), lerp(ZB - .01, ZA + .01, v)], us, 6, (0, 1, 0), M('part', dirty('#858a86'))); skin(lambda u, v: [(1 - 2 * u) * w, y0 - .036, lerp(z0, z1, v)], 1, 1, (0, -1, 0), FR); box((2 * w, .035, .012), (0, y0 - .020, z0 + .004), KP, r=.002)
    for a, e in ((ZA, z1 - .002), (z0 + .008, ZB)):                       # chequered plates at both ends, where the load comes aboard
        sheet(lambda u, v: [(1 - 2 * u) * (w - .003), y0 + .0016, lerp(a, e, v)], [0, .02, .5, .98, 1], [0, .06, .94, 1], (0, 1, 0), AL, r=.002, deep=.012); [dot((-.93 + (i + .5 * (j % 2)) * .130, y0 + .0012, lerp(a, e, (j + .7) / 3.4)), (0, 1, 0), .020, ST, .16, 4) for i in range(15) for j in range(3)]
    with half():                                                         # rings to tie the load to, on plates between the ribs
        for z in (ZA - .16, -1.62, ZB + .16): x = w - .1575; box((.100, .004, .110), (x, y0 + .0035, z), GAL, r=.001); ring(.026, .0050, (x, y0 + .0085, z), CR, seg=10, n=3); box((.014, .012, .060), (x + .025, y0 + .008, z), KP, r=.002); [dot((x + e, y0 + .004, z + g_), (0, 1, 0), .009, ST, .45, 4) for e in (-.036, .036) for g_ in (-.042, .042)]
    for z in (z0 + .06, -1.89, -.50, z1 - .07): box((2 * w + .02, .095, .065), (0, y0 - .085, z), FR, r=.006)
    for z in (-2.9, -2.4, -1.4, -.95): box((1.42, .095, .065), (0, y0 - .085, z), FR, r=.006)
    POSTS = [lerp(z0 + .08, z1 - .06, i / 4) for i in range(5)]
    def fields(z):                                                       # between the posts every side has a sunk field with round shoulders
        for a, e in zip(POSTS, POSTS[1:]):
            if a <= z <= e: return smooth(.058, .085, z - a) * smooth(.058, .085, e - z)
        return 0.
    with half():
        uz = sorted({z0, z0 + .006, z1, z1 - .006, *[clamp(q + o, z0, z1) for q in POSTS for o in (-.085, -.058, .058, .085)]}); vs = [0, .02, .12, .20, .465, .5, .535, .80, .88, .98, 1]; hv = lambda v: smooth(.12, .20, v) * smooth(.12, .20, 1 - v)
        sheet(lambda u, v: (lambda z: [w + .038 - (.017 - .013 * math.exp(-((v - .5) / .020) ** 2)) * fields(z) * hv(v), lerp(y0 - .03, top, v), z])(lerp(z0, z1, u)), [(z - z0) / (z1 - z0) for z in uz], vs, (1, 0, 0), M('paint', '#ffffff', 'bedL'), deep=.018); skin(lambda u, v: [w + .014, lerp(y0 - .02, top - .004, v), lerp(z0 + .004, z1 - .004, u)], 6, 2, (-1, 0, 0), M('part', dirty('#8d928d', .30)))
        for y in (y0 + .115, y0 + .265, y0 + .415): m = M('matte', '#a07c4e' if y < 1.4 else '#96744a'); sweep([(w + .0065, y, z) for z in (z1 - .012, -.9, -2.3, z0 + .014)], [(-.010, -.040), (.0045, -.040), (.0075, -.035), (.0075, .035), (.0045, .040), (-.010, .040)], m, out=(-1, 0, 0), sharp=30); [dot((w - .001, y, z), (-1, 0, 0), .010, GAL) for z in POSTS]      # boards of ash the load may rub against
        sweep([(w + .044, y0 - .062, z0 + .01), (w + .044, y0 - .062, z1 + .01)], [(-.034, .02), (-.034, -.020), (-.026, -.026), (.026, -.026), (.034, -.020), (.034, .02)], K, out=(0, 1, 0), sharp=50); sweep([(w + .068, y0 - .062, z0 + .03), (w + .068, y0 - .062, z1 - .01)], HALF(.008, .004), CR)
        sweep([(w + .022, top + .004, z0 + .012), (w + .022, top + .004, z1 + .02)], [(-.026, -.0215), (.012, -.0225), (.020, -.018), (.024, -.010), (.024, .010), (.020, .018), (.012, .0225), (-.026, .0215)], AL, out=(0, 1, 0), sharp=40)
        for i, z in enumerate(POSTS):
            sweep([(w + .040, y0 - .10, z), (w + .040, top + .010, z)], [(-.006, -.040), (.022, -.036), (.034, -.026), (.034, .026), (.022, .036), (-.006, .040)], K, out=(1, 0, 0), sharp=30); pad((.050, .020, .082), (w + .052, top + .018, z), CR, r=.4, n=1); [dot((w + .073, y, z), (1, 0, 0), .013, ST, .6) for y in (y0 + .05, y0 + .16)]
            if 0 < i < 4:                                                  # a catch that snaps over, with a red finger plate
                box((.012, .090, .030), (w + .078, top - .095, z), CR, r=.004); tube([(w + .080, top - .060, z - .012), (w + .092, top - .020, z - .012), (w + .086, top + .010, z - .010), (w + .086, top + .010, z + .010), (w + .092, top - .020, z + .012), (w + .080, top - .060, z + .012)], .004, CR, seg=5, res=1, smooth_=False); box((.007, .050, .034), (w + .088, top - .125, z), M('plastic', '#a5322a'), (0, 0, -8), r=.002)
            if i < 4: zz = z + .435; [cyl(.012, .070, (w + .082, y0 - .018, zz + e), ST, 'z', seg=6) for e in (-.24, .24)]; [box((.050, .070, .054), (w + .052, y0 + .012, zz + e), KP, r=0) for e in (-.24, .24)]; tube([(w + .074, y0 - .060, zz - .040), (w + .100, y0 - .066, zz - .040), (w + .104, y0 - .100, zz), (w + .100, y0 - .066, zz + .040), (w + .074, y0 - .060, zz + .040)], .0065, ST, seg=4, res=1)      # hinges of the side and hooks for ropes
        for z in (-3.20, -2.0, -.62): box((.010, .044, .095), (w + .074, y0 - .062, z), CR, r=.003); lens2_((w + .079, y0 - .062, z), .080, .030, AMB)
        box((.055, .46, .05), (w - .012 + .02, y0 + .24, z0 + .022), KP, r=.005)
    # the wall at its front, and bars before the rear window with a spade strapped to them
    yh = top + .06; sheet(lambda u, v: (lambda x: [x, lerp(y0 - .03, yh, v), z1 + .038 - .014 * smooth(.030, .055, abs(x) if abs(x) > .02 else .02) * smooth(w + .02, w - .03, abs(x)) * smooth(.10, .16, v) * smooth(.10, .16, 1 - v)])((1 - 2 * u) * (w + .03)), [0, .005, .02, .035, .25, .45, .474, .486, .514, .526, .55, .75, .965, .98, .995, 1], [0, .02, .10, .13, .16, .84, .87, .90, .98, 1], (0, 0, 1), M('paint', '#ffffff', 'headboard'), deep=.020); skin(lambda u, v: [(1 - 2 * u) * w, lerp(y0 - .02, yh - .004, v), z1 + .014], 2, 2, (0, 0, -1), GAL)
    for i, y in enumerate(span(y0 + .10, yh - .10, 3)): sweep([(x, y, z1 + .0065) for x in (-w + .01, -.4, .4, w - .01)], [(-.008, -.050), (.0045, -.050), (.0075, -.045), (.0075, .045), (.0045, .050), (-.008, .050)], M('matte', ('#a07c4e', '#8f6e46', '#a5835a', '#96744a')[i]), out=(0, 0, -1), sharp=30); [dot((x, y, z1 - .001), (0, 0, -1), .010, GAL) for x in (-.95, -.32, .32, .95)]
    zg = z1 + .024; yt = H - .10; [tube([(0, yt, zg), (.50, yt, zg), (.77, yt, zg), (.88, yt - .045, zg), (.92, yt - .16, zg), (.92, 1.9, zg), (.92, y0 + .02, zg)], .024, K, seg=8, res=2) for _ in both()]; sweep([(-w - .02, yh + .004, zg - .002), (w + .02, yh + .004, zg - .002)], round_rect(.058, .014, .004, 1), AL, out=(0, 0, 1))
    for y in (1.95, 2.09, 2.23, 2.37): [rod((0, y, zg), (.92, y, zg), .0095, K, 6) for _ in both()]
    for x in both(.46): rod((x, yh, zg + .002), (x, yt, zg + .002), .012, K, 6)
    sy, sz = 2.02, zg + .034; lathe([(.001, -.62), (.017, -.615), (.0165, .30), (.019, .33), (.014, .40)], (.05, sy, sz), M('matte', '#a07c4e'), 'x', seg=8); lathe([(.022, 0), (.024, .10), (.012, .18)], (.36, sy, sz), M('part', '#5b5f60'), 'x', seg=8); sheet(lambda u, v: [lerp(.50, .78, u) + .03 * (1 - (2 * v - 1) ** 2) * u, sy + (v - .5) * .21 * (1 - .10 * u), sz + .010 * (2 * v - 1) ** 2], [0, .1, .5, .9, 1], 4, (0, 0, -1), M('part', '#676b6b'), r=.002, deep=.004, back=M('part', '#5b5f60')); tube([(-.57, sy - .055, sz), (-.62, sy - .05, sz), (-.64, sy, sz), (-.62, sy + .05, sz), (-.57, sy + .055, sz)], .010, KP, seg=6, res=2); rod((-.57, sy - .058, sz), (-.57, sy + .058, sz), .012, M('matte', '#a07c4e'), 6)
    for x in (-.20, .33): ring(.030, .0055, (x, sy, sz - .012), M('leather', '#5a3a22'), 'x', seg=12, n=4)
    with half():                                                         # lamps that shine on the load
        p = v3([.68, yt + .050, zg]); rod(p - v3([0, .05, 0]), p, .009, K, 6); lathe([(.001, .044), (.030, .040), (.050, .016), (.054, -.012), (.057, -.016), (.052, -.024), (.046, -.022)], p + v3([0, .030, 0]), AL, 'z', rot=(78, 0, 0), seg=16, smooth_=50); lathe([(.047, -.020), (.022, -.028), (.001, -.030)], p + v3([0, .030, 0]), M('plastic', '#ded9c6'), 'z', rot=(78, 0, 0), seg=14)
    # ---- the tail: a beam, three glasses in a cast box on each side, the plate
    sweep([(-1.03, 1.035, z0 + .012), (1.03, 1.035, z0 + .012)], [(-.085, .03), (-.085, -.030), (-.075, -.034), (.075, -.034), (.085, -.030), (.085, .03)], K, out=(0, 1, 0), sharp=40); [box((.05, .14, .05), (k * .62, 1.13, z0 + .03), KP, r=.005) for k in both()]; sweep([(-1.02, 1.112, z0 - .024), (1.02, 1.112, z0 - .024)], HALF(.006, .003), CR, out=(0, 0, -1))
    for k in both():
        pad((.400, .128, .052), (k * .79, 1.035, z0 - .034), K, r=.22, n=1); sweep([(k * .79 + a, 1.035 + e, z0 - .058) for a, e in round_rect(.398, .126, .024, 3)], [(-.004, -.004), (.004, -.003), (.004, .003), (-.004, .004)], CR, out=(0, 0, -1), closed=True)
        for x, wd, col, n_, dead in ((.900, .125, '#ff3b26', 'tail', '#7c211b'), (.770, .115, '#ff7a5a', 'stop', '#8a2a20'), (.655, .090, AMB, None, None)): lens((k * x, 1.035, z0 - .0565), wd, .092, .014, col, n_, ribs=4, dead=dead, puff=.012, nv=4)
        tube([(k * .60, 1.00, z0 - .030), (k * .55, .965, z0 - .036), (k * .52, .93, z0 + .0)], .008, KP, seg=6, res=2)
    plate_('DROVER', (.20, 1.035, z0 - .030), .34); lens((-.28, 1.035, z0 - .026), .150, .060, .012, '#ded9c6', ribs=4, nv=4); sweep([(-.28 + a, 1.035 + e, z0 - .025) for a, e in round_rect(.158, .068, .014, 2)], round_rect(.006, .006, .002, 1), CR, out=(0, 0, -1), closed=True)
    # ---- on the roof: ribs, a painted peak, five small lamps, two big ones, a pair of long horns, beacons
    for a in both(.105, .315, .62): sweep([v3(s.roof(a, t)) + v3([0, -.002, 0]) for t in (.10, .13, .3, .5, .66, .69)], [(-.006, -.030), (.004, -.026), (.011, -.012), (.011, .012), (.004, .026), (-.006, .030)], PAINT(), out=(0, 1, 0), sharp=70)
    zf_ = lambda q: v3(s.roof(q * .93, 1)); cv = lambda q: 1 - .30 * abs(q) ** 3.2; peak = lambda q, v: zf_(q) * v3([1 + .012 * v, 1, 1]) + v3([0, .014 - .022 * v - .062 * v * v, -.012 + .230 * v * cv(q)])
    sheet(lambda u, v: peak(1 - 2 * u, v), [0, .01, .05, .15, .3, .5, .7, .85, .95, .99, 1], [0, .25, .5, .75, .94, 1], (0, 1, .3), PAINT(), r=.005, deep=.010, back=M('matte', '#3a4a3f')); [(sweep([peak(q, 1) + v3([0, -.004, .002]) for q in span(0, .985, 7)], [(-.004, -.008), (.005, -.006), (.005, .006), (-.004, .008)], CR, out=(0, 0, 1)), sweep([peak(q, .72) + v3([0, .0045, 0]) for q in span(0, .94, 6)], [(-.002, -.022), (.003, -.020), (.003, .020), (-.002, .022)], CREAM, out=(0, 1, .4), sharp=30)) for _ in both()]
    with half(): rod(zf_(.80) + v3([0, -.034, .004]), peak(.84, .80) + v3([0, -.012, 0]), .007, KP, 6); [nut(peak(q, .10) + v3([0, .001, 0]), (0, 1, 0), .009, ST, .5) for q in (.2, .55, .9)]
    for i in range(2):
        for x in ((0,) if i else both(.40, .80)): p = peak(x / 1.02, .34); box((.046, .030, .100), p + v3([0, .012, -.004]), CR, (8, 0, 0), r=.008); pad((.034, .026, .060), p + v3([0, .026, .016]), M('plastic', AMB), (8, 0, 0), r=.6, n=1)
    zl = s.zw - .13
    with half(): lathe([(.001, 0), (.040, 0), (.040, .010), (.014, .016), (.012, .036)], (.60, H - .020, zl), K, seg=12)
    [spots_([(x, H + .100, zl, .086)], '#c3c3bb') for x in both(.60)]
    for x, L in ((-.075, .54), (.075, .46)):
        lathe([(.001, 0), (.030, .002), (.033, .02), (.013, .034), (.011, .06), (.014, L * .6), (.022, L * .82), (.040, L * .95), (.058, L), (.055, L + .003), (.034, L * .95), (.001, L * .84)], (x, H + .066, zl - .50), CR, 'z', seg=12, smooth_=60); [box((.016, .066, .020), (x, H + .026, zl - .50 + q), KP, r=.003) for q in (.05, L * .62)]
    box((.19, .012, .30), (0, H - .004, zl - .30), KP, r=.003)
    with half(): lathe([(.001, 0), (.060, 0), (.060, .019), (.052, .029), (.001, .029)], (.70, H - .024, .62), KP, seg=12); lathe([(.046, 0), (.048, .012), (.045, .060), (.036, .082), (.018, .092), (.001, .094)], (.70, H, .62), M('plastic', AMB), seg=14, smooth_=60); ring(.050, .004, (.70, H + .006, .62), CR, seg=14, n=4)
    # ---- what comes off
    card_(s, doorshell(s, 'doorL', vent=True, step=.15, handle_='bow', rail=M('wood', WALNUT))); zm = (dF['z0'] + dF['z1']) / 2
    with at('doorL'):
        band_(s, dF['z0'] + .220, dF['z1'] - .012, 5, CREAM, line); KS = lambda u, v: (lambda z, y: [s.hw(z, y) + .003, y, z])(lerp(dF['z0'] + .03, dF['z1'] - .03, u), lerp(.668, .812, v)); sheet(KS, [0, .01, .5, .99, 1], [0, .04, .5, .96, 1], (1, 0, 0), AL, r=.002, deep=.004); [dot(v3(KS(u, v)) + v3([.001, 0, 0]), (1, 0, 0), .006, ST) for u in span(.02, .98, 7) for v in (.10, .90)]
        # the mark of the make in cream, in an oval (no letters here: the right door is this one in a mirror)
        ov = lambda k_: [(s.hw(zm + .235 * k_ * cos(a), 1.150 + .135 * k_ * sin(a)) + .0012, 1.150 + .135 * k_ * sin(a), zm + .235 * k_ * cos(a)) for a in span(0, TAU, 25)[:-1]]; [sweep(ov(k_), [(-.001, -r_), (.0022, -r_ * .6), (.0022, r_ * .6), (-.001, r_)], CREAM, closed=True, sharp=30) for k_, r_ in ((1, .0050),)]; horns((s.hw(zm, 1.150) + .001, 1.140, zm), 1.22, CREAM, (1, 0, 0), seg=5)
        sweep([(s.up(z, s.belt) + .046, s.belt - .012, z) for z in span(dF['z0'] + .02, dF['z1'] - .02, 5)], [(-.012, -.006), (.004, -.005), (.007, 0), (.004, .005), (-.012, .006)], CR, sharp=60)
        for y in (.90, 1.44): cyl(.011, .070, (s.hw(1.694, y) + .010, y, 1.694), K, seg=10)
    bulge = lambda q, t: .034 * (1 - smooth(.30, .46, abs(q))) * smooth(.0, .10, t) * smooth(1, .78, t); f = lid(s, 'hood', liner='#8a7a5a', crease=bulge, step=.14); F_ = s.F; ytop = lambda x, z: f((1 - x / (s.hx(z) - .006)) / 2, (z - F_['z0'] - .005) / (F_['z1'] - F_['z0'] - .010))[1]
    with at('hood', 'frame'):                                            # a mouth on the bonnet that drinks air
        za, zb, xw = 2.36, 2.80, .185; hs_ = lambda u, v: (lambda x, z: [x, ytop(x, z) + .001 + .066 * (1 - (2 * u - 1) ** 6) ** .5 * smooth(0, .62, v), z])((1 - 2 * u) * xw * lerp(.86, 1, v), lerp(za, zb, v)); U_ = [0, .006, .03, .08, .16, .5, .84, .92, .97, .994, 1]; skin(hs_, U_, [0, .12, .3, .5, .7, 1], (0, 1, 0), PAINT()); skin(lambda u, v: (lambda p: [p[0] * .97, lerp(ytop(p[0], zb) + .002, p[1] - .004, v), zb - .006])(hs_(u, 1)), U_, 1, (0, 0, 1), DARK_); sweep([hs_(u, 1) for u in U_], round_rect(.010, .012, .003, 1), CR, out=(0, 0, 1)); [rod((x, ytop(x, zb) + .004, zb + .001), (x, ytop(x, zb) + .064, zb + .001), .0028, AL, 4) for x in span(-.150, .150, 8)]
    with at('hood', 'frame', half=True):
        for i in range(5): z = 2.10 + i * .080; sheet(lambda u, v: (lambda x: [x, ytop(x, z) + .001 + .016 * math.sin(clamp(u, .001, .999) * PI) ** .45 * (1 - v), z + .014 - .032 * v])(lerp(.42, .64, u)), [0, .06, .2, .5, .8, .94, 1], 2, (0, 1, .3), PAINT(), hem=False); skin(lambda u, v: (lambda x: [x, ytop(x, z) + .001 + .016 * math.sin(clamp(u, .001, .999) * PI) ** .45 * v, z + .0145])(lerp(.42, .64, u)), [0, .06, .2, .5, .8, .94, 1], 1, (0, 0, 1), DARK_)
        z = F_['z1'] - .15; box((.040, .016, .090), (.700, ytop(.700, z) + .005, z), M('rubber', '#1f2122'), r=.005, seg=2); cyl(.012, .044, (.700, ytop(.700, z) + .016, z + .020), CR, 'x', seg=8)      # rubber catches
    with at('hood'):
        rail = [(0, ytop(0, z) + .0005, z) for z in span(2.86, F_['z1'] - .16, 2)]; sweep(rail, [(-.006, -.009), (.005, -.006), (.008, 0), (.005, .006), (-.006, .009)], CR, out=(0, 1, 0), sharp=60)
        z = F_['z1'] - .100; y = ytop(0, z); lathe([(.034, -.006), (.034, .004), (.018, .010), (.012, .018), (.012, .034)], (0, y, z), CR, seg=14); horns((0, y + .074, z), .78, CR, (0, .10, 1), .010)
        [box((.030, .028, .040), (q, ytop(q, zz_) - .052, zz_), M('rubber', '#26221f'), r=.002) for zz_ in (F_['z0'] + .087, F_['z1'] - .087) for q in (-.55, .55)]
    X, Y, Zt = s.S['trunk']['at']; Wt, HH, _ = s.S['trunk']['size']
    with at('trunk'):
        a, e = Y - HH / 2 + .008, Y + HH / 2 - .012; fl_ = lambda u, v: smooth(Wt / 2 - .075, Wt / 2 - .105, abs((2 * u - 1) * Wt / 2)) * smooth(.12, .20, v) * smooth(.12, .20, 1 - v)
        sheet(lambda u, v: [(2 * u - 1) * (Wt / 2 - .004), lerp(a, e, v), Zt - .026 + .016 * fl_(u, v)], [0, .005, .034, .040, .047, .054, .3, .5, .7, .946, .953, .960, .966, .995, 1], [0, .02, .11, .14, .17, .21, .5, .79, .83, .86, .89, .98, 1], (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.018); skin(lambda u, v: [(1 - 2 * u) * (Wt / 2 - .010), lerp(a + .004, e - .004, v), Zt - .004], 2, 2, (0, 0, 1), GAL)
        for i, y in enumerate((a + .10, (a + e) / 2, e - .10)): sweep([(x, y, Zt + .004) for x in (-Wt / 2 + .012, -.4, .4, Wt / 2 - .012)], [(-.008, -.050), (.0045, -.050), (.0075, -.045), (.0075, .045), (.0045, .050), (-.008, .050)], M('matte', ('#96744a', '#a5835a', '#8f6e46')[i]), out=(0, 0, 1), sharp=30); [dot((x, y, Zt + .0112), (0, 0, 1), .010, GAL) for x in (-.92, -.32, .32, .92)]
        sweep([(-Wt / 2 + .004, e + .004, Zt - .008), (Wt / 2 - .004, e + .004, Zt - .008)], [(-.026, -.016), (.018, -.016), (.024, -.010), (.024, .012), (.018, .018), (-.026, .018)], AL, out=(0, 0, -1), sharp=40); letters('DROVER', .200, .034, (0, (a + e) / 2 - .004, Zt - .0100), CREAM, .006, (0, 0, -1), gap=.060, wide=1.0)
        for x in both(.80): sweep([(x, a - .004, Zt - .022), (x, e - .002, Zt - .022)], [(-.004, -.036), (.012, -.032), (.020, -.024), (.020, .024), (.012, .032), (-.004, .036)], K, out=(0, 0, -1), sharp=30)
        for x in both(.27, .80): cyl(.018, .10, (x, a + .002, Zt - .034), KP, 'x', seg=8)
        for k in both():                                                 # latches: a long lever that draws a hook over the post
            x = k * (Wt / 2 - .052); box((.070, .100, .012), (x, e - .085, Zt - .0335), CR, r=.004); cyl(.013, .030, (x, e - .060, Zt - .042), ST, 'z', seg=10); tube([(x, e - .060, Zt - .050), (x - k * .010, e - .110, Zt - .058), (x - k * .030, e - .205, Zt - .056)], .0085, CR, seg=7, res=2, radii=[1.2, 1, 1]); pad((.026, .070, .022), (x - k * .032, e - .215, Zt - .056), M('plastic', '#a5322a'), (0, 0, k * -11), r=.4, n=1); cyl(.012, .060, (k * (Wt / 2 - .016), e - .060, Zt - .020), ST, 'x', seg=8)
        for x in both(.44): tube([(x - .075, a + .045, Zt - .024), (x - .072, a + .048, Zt - .052), (x + .072, a + .048, Zt - .052), (x + .075, a + .045, Zt - .024)], .009, K, seg=7, res=2)
    front_(s); rear_(s); headlamp(s, 'lampL', .100, hood=True); mirror(s, 'box', '#1f2224')
    with at('mirror'): x, y, z = s.S['mirror']['at']; sweep([(x + .015 + a, y + e, z - .004) for a, e in round_rect(.182, .152, .030, 3)], HALF(.006, .004), CR, out=lambda i, p: (p[0] - x - .015, p[1] - y, 0), closed=True)
    seats_(s)


def band_(s, za, zb, n, mat, line, y0=.030, y1=.096):
    """a painted band along the side with a thin line over it"""
    f = lambda a, b: (lambda u, v: (lambda z: (lambda y: [s.hw(z, y) + .0022, y, z])(line(z) + lerp(a, b, v)))(lerp(za, zb, u))); skin(f(y0, y1), n, 2, (1, 0, 0), mat); skin(f(y1 + .012, y1 + .019), n, 1, (1, 0, 0), M('matte', '#5c1f18'))


def lens2_(p, w, h, col):
    """a small glass on the left side, its long side along the car"""
    p = v3(p); skin(lambda u, v: p + v3([.007 * (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4), (v - .5) * h, (u - .5) * w]), [0, .1, .3, .5, .7, .9, 1], [0, .2, .8, 1], (1, 0, 0), M('plastic', col))


def tandem_(s, mat, bright):
    """one mudguard over both rear wheels, flat between them because the bed is close; a bright edge along it"""
    (za, ay, _), (zb, _, _) = s.arches[1:]; R = .650; top = 1.150; a1 = math.asin((top - ay) / R); P = [(min(top, ay + sin(a) * R), za + cos(a) * R) for a in span(.06, a1, 5)] + [(top, za), (top, (za + zb) / 2), (top, zb)] + [(min(top, ay + sin(a) * R), zb - cos(a) * R) for a in span(a1, .06, 5)]
    n = len(P); mid = (ay, (za + zb) / 2); T = [unit(v3([0, P[min(i + 1, n - 1)][0] - P[max(i - 1, 0)][0], P[min(i + 1, n - 1)][1] - P[max(i - 1, 0)][1]])) for i in range(n)]; N = [np.cross(t, [1, 0, 0]) for t in T]; N = [q if q[1] * (p[0] - mid[0]) + q[2] * (p[1] - mid[1]) > 0 else -q for q, p in zip(N, P)]; S_ = [(.765, 0), (.80, 0), (.95, .006), (1.110, .004), (1.135, -.004), (1.146, -.018), (1.148, -.066)]; k = len(S_)
    V = [v3([x, P[i][0], P[i][1]]) + N[i] * o for i in range(n) for x, o in S_]; F_ = [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(n - 1) for j in range(k - 1)]; q = F_[0]; F_ = F_ if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]).dot(N[0]) > 0 else [q[::-1] for q in F_]
    mesh(V, F_, mat, 40); mesh([p - N[i // k] * .005 - v3([.003, 0, 0]) for i, p in enumerate(V)], [q[::-1] for q in F_], M('matte', '#17191a'), 40); sweep([V[i * k + k - 1] - v3([.001, 0, 0]) for i in range(n)], round_rect(.007, .014, .003, 1), bright, out=(1, 0, 0))


def front_(s):
    """a polished bumper as the big lorries of the plains have it: a winch in its middle, two fog lamps let into it, feelers at its ends"""
    x, y, z = s.S['bumperF']['at']; w_, h, d_ = s.S['bumperF']['size']; AL = M('metal', '#cbcac0'); CR = M('metal', CHROME); ST = M('metal', '#8f8d85'); KP = M('part', '#2b2d2e'); RED = M('part', '#a8322a'); hh = .128; W = w_ / 2; end = lambda q: -.135 * smooth(.74, 1, abs(q) / W)
    sec = [(-.030, -hh), (.030, -hh), (.052, -hh + .012), (.064, -hh + .040), (.066, -.030), (.060, -.012), (.060, .012), (.066, .030), (.064, hh - .040), (.052, hh - .012), (.030, hh), (-.030, hh)]
    with at('bumperF', 'trim'):
        for k in both(): sweep([(k * q, y, z + end(q)) for q in (.315, .45, .60, .74, .82, .88, .94, .99, 1.045, W)], sec, AL, out=(0, 0, 1), sharp=30)
    with at('bumperF', 'body'):
        sweep([(-.32, y, z), (.32, y, z)], [(-.03, -hh + .016), (.010, -hh + .016), (.010, hh - .016), (-.03, hh - .016)], M('matte', '#17191a'), out=(0, 0, 1), sharp=30); sweep([(.312 * a, y + hh * e, z + .018) for a, e in ((1, .94), (-1, .94), (-1, -.94), (1, -.94))], round_rect(.080, .012, .003, 1), KP, out=(0, 0, 1), closed=True)
        grooved((0, y, z + .040), .40, .062, 11, M('metal', '#8b8a82'), d=.16)
        for k in both(): cyl(.084, .026, (k * .205, y, z + .038), RED, 'x', seg=14); cyl(.062, .08, (k * .252, y, z + .038), KP, 'x', seg=10); [dot((k * .219, y + .066 * sin(q), z + .038 + .066 * cos(q)), (k, 0, 0), .010, ST) for q in (.3, 1.9, -1.2)]
        for yy in (y - .100, y + .100): cyl(.013, .62, (0, yy, z + .060), ST, 'x', seg=10)
        for k in both(): cyl(.013, .20, (k * .10, y, z + .080), ST, 'y', seg=10)
        tube([(.03, y - .030, z + .085), (.03, y - .055, z + .125), (.02, y - .110, z + .128)], .006, ST, seg=6, res=2); tube([(.02, y - .108, z + .128), (.004, y - .138, z + .128), (.020, y - .168, z + .128), (.046, y - .156, z + .128), (.044, y - .138, z + .128)], .0105, RED, seg=7, res=2, radii=[1, 1.1, 1.1, 1, .6])
        for k in both():
            xf = .635; zf = z + .066; lathe([(.066, -.010), (.066, .006), (.058, .010), (.052, .004)], (k * xf, y, zf), CR, 'z', seg=20); lathe([(.054, .002), (.030, .010), (.001, .013)], (k * xf, y, zf), M('plastic', '#d9b64a'), 'z', seg=18); [rod((k * xf - math.sqrt(.052 ** 2 - q * q), y + q, zf + .014), (k * xf + math.sqrt(.052 ** 2 - q * q), y + q, zf + .014), .0022, CR, 4) for q in (-.02, 0, .02)]
            xh = .435; box((.070, .13, .012), (k * xh, y, z + .070), KP, r=.004); [dot((k * xh + e, y + g_, z + .075), (0, 0, 1), .012, ST) for e in (-.022, .022) for g_ in (-.050, .050)]; tube([(k * xh, y + .030, z + .072), (k * xh, y + .045, z + .115), (k * xh, y + .005, z + .142), (k * xh, y - .040, z + .125), (k * xh, y - .046, z + .095)], .0145, RED, seg=8, res=2, radii=[1.2, 1.1, 1.1, 1, .7]); box((.09, .10, .16), (k * .445, y - .02, z - .08), KP, r=.006)
            xe = 1.040; ze = z + end(xe) + .020; cyl(.012, .020, (k * xe, y + hh + .008, ze), KP, seg=8); tube([(k * xe, y + hh, ze), (k * (xe + .006), y + .27, ze), (k * (xe + .012), y + .42, ze)], .0045, CR, seg=5, res=1, smooth_=False); ball(.016, (k * (xe + .012), y + .432, ze), M('plastic', '#e4dcc4'), seg=8)
            sheet(lambda u, v: (lambda q: [k * q, y + hh + .003, z + end(q) + lerp(-.024, .030, v)])(lerp(.34, .98, u)), 6, 1, (0, 1, 0), M('rubber', '#1f2122'), r=.002, deep=.005); [dot((k * q, y + hh + .003, z + end(q) + .003 + g_), (0, 1, 0), .009, ST, .3, 4) for i, q in enumerate(span(.38, .94, 9)) for g_ in ((-.014, .014) if i % 2 else (0,))]


def rear_(s):
    """a beam under the bed so that nobody drives in there: striped boards, a hook with a jaw, steps"""
    x, y, z = s.S['bumperB']['at']; w_, h, d_ = s.S['bumperB']['size']; CR = M('metal', CHROME); ST = M('metal', '#8f8d85'); K = M('plastic', '#232527'); KP = M('part', '#2b2d2e'); hh = .110; W = w_ / 2; en = lambda q: .070 * smooth(.80, 1, abs(q) / W); sec = [(-.03, -hh), (.040, -hh), (.058, -hh + .014), (.064, -hh + .040), (.064, hh - .040), (.058, hh - .014), (.040, hh), (-.03, hh)]
    with at('bumperB', 'body'):
        sweep([(q * W, y - .010, z + en(q * W)) for q in (-1, -.96, -.88, -.80, 0, .80, .88, .96, 1)], sec, K, out=(0, 0, -1), sharp=30)
        for k in both():
            a, e = .36, .93; yy = y - .010; sheet(lambda u, v: (lambda q: [k * q, yy + lerp(-.066, .066, v), z - .0740 + en(q)])(lerp(a, e, u)), [0, .02, .5, .8, .98, 1], [0, .05, .95, 1], (0, 0, -1), M('matte', '#ddd2ae'), r=.003, deep=.006)
            for i in range(5): q0 = a + .012 + i * .107; skin(lambda u, v: (lambda q: [k * q, yy + lerp(-.060, .060, v), z - .0712 + en(q)])(min(e - .006, q0 + lerp(0, .058, v) + .054 * u)), 1, 2, (0, 0, -1), M('matte', '#a03b2a'))
            sweep([(k * lerp(a, e, .5) + p, yy + r_, z - .0705 + en(lerp(a, e, .5) + p * k)) for p, r_ in round_rect(e - a + .004, .136, .010, 2)], HALF(.0045, .005), CR, out=(0, 0, -1), closed=True)
            q_ = (k * .280, yy + .030, z - .064); lathe([(.034, 0), (.034, .008), (.028, .010)], q_, CR, '-z', seg=16); lathe([(.030, .006), (.012, .012), (.001, .013)], q_, M('plastic', '#a5322a'), '-z', seg=14)
            box((.09, .10, .16), (k * .445, y - .02, z + .08), KP, r=.006); box((.060, .150, .050), (k * 1.010, yy, z - .064 + en(1.010)), M('rubber', '#1f2122'), (0, k * -14, 0), r=.010, seg=2)
            sheet(lambda u, v: [k * lerp(.36, .90, u), y + hh - .007, z + lerp(-.034, .026, v) + en(lerp(.36, .90, u))], 5, 1, (0, 1, 0), M('metal', '#c3c3bb'), r=.002, deep=.005); [dot((k * q, y + hh - .007, z - .004 + en(q) + g_), (0, 1, 0), .009, ST, .3, 4) for i, q in enumerate(span(.39, .87, 9)) for g_ in ((-.015, .015) if i % 2 else (0,))]
        # the jaw for a drawbar
        box((.200, .170, .016), (0, y - .010, z - .070), KP, r=.006); [nut((e, y - .010 + g_, z - .077), (0, 0, -1), .013, ST) for e in (-.078, .078) for g_ in (-.062, .062)]; lathe([(.048, 0), (.048, .030), (.034, .034), (.030, .016)], (0, y - .010, z - .076), M('part', '#7d2a20'), '-z', seg=16)
        for q in (.030, -.030): box((.090, .018, .085), (0, y - .010 + q, z - .135), M('part', '#a8322a'), r=.005)
        cyl(.012, .130, (0, y - .005, z - .148), ST, seg=10); ring(.018, .0045, (0, y + .072, z - .148), ST, 'x', seg=12, n=4)


def cabin_(s, back):
    """floor and walls from the library; the dashboard is a cliff of walnut between two rolls of green hide"""
    W0 = C_.dashboard; C_.dashboard = lambda *a, **k: None; cabin(s, back=back, carpet='#2a332c', vents=False, shelf=False, mat=False); C_.dashboard = W0; under_(s, back)
    CR = M('metal', CHROME); DK = M('plastic', '#17191a'); LE = M('leather', '#27402f'); WD = M('wood', WALNUT); yd = s.belt; zc = s.zc; IV = '#e2d6b8'; SEW = M('plastic', '#c39d55')
    TOP = [(.03, s.ft(zc) - .034 - yd), (-.030, -.092), (-.085, -.040), (-.150, -.014), (-.215, -.006), (-.256, -.010), (-.276, -.022), (-.281, -.040), (-.268, -.055)]; LOW = [(-.268, -.055), (-.252, -.062), (-.248, -.070), (-.248, -.095), (-.248, -.125), (-.248, -.160), (-.249, -.188), (-.262, -.196), (-.276, -.212), (-.281, -.234), (-.272, -.256), (-.245, -.270), (-.17, -.280), (-.08, -.285)]
    ym = yd - .126; rx = -.118; b = Board(s, TOP, LOW, LE, WD, yd, holes=[(rx, ym, .197, .069)], parts=[(0, 1, LE), (1, 6, WD), (6, 13, LE)], steps=16); on = b.on; x0, a, yl = b.dial
    radio_slot(rx, ym, min(on(rx + p * .1, ym + q * .036)[2] for p in (-1, 0, 1) for q in (-1, 0, 1)) - .001, bezel=CR)
    for y in (yd - .066, yd - .188): b.seam(y, [(-.002, -.0042), (.0034, 0), (-.002, .0042)], CR, .0006)
    f = b.fT; sweep([v3(f(x, 5.55)) + v3([0, .0006, -.0006]) for x in b.XS[1:-1:2]], [(-.001, -.0015), (.0013, 0), (-.001, .0015)], SEW, out=(0, .7, -.7)); sweep([v3(b.fL(x, 8.2)) + v3([0, 0, -.0008]) for x in b.XS[1:-1:2]], [(-.001, -.0015), (.0013, 0), (-.001, .0015)], SEW, out=(0, 0, -1))
    for i in range(-6, 7): slit(v3(f(i * .080, 1.75)), (0, .75, -.6), .046, .012)                    # air for the windscreen
    for k in both(): b.round_vent(k * .940, ym, .038)
    for i in range(4): x = .172 - i * .046; b.toggle(x, ym + .012, i % 3 != 0, guard=i == 0); b.lamp(x, ym + .043, ('#c8402a', '#d99a2a', '#4f8a4a', '#3f6f9a')[i], .0060); slit(on(x, ym - .024), (0, 0, -1), .026, .008, M('matte', IV))
    # the brakes of the air: a red knob with eight corners, a yellow one with four
    for x, n, c_, r in ((-.262, 8, '#a8281f', .023), (-.322, 4, '#d9a52a', .025)):
        p = on(x, ym); lathe([(.016, -.001), (.015, .003), (.007, .004), (.007, .024)], p, CR, '-z', seg=12); q0 = PI / n; plate([(r * cos(q0 + i / n * TAU), r * sin(q0 + i / n * TAU)) for i in range(n)], .016, p + v3([0, 0, -.032]), M('plastic', c_), r=.003); slit(on(x, ym - .044), (0, 0, -1), .034, .007, M('matte', IV))
    b.lid(-.620, ym, .430, .096, WD, up=.005, seam=True); lathe([(.001, .012), (.010, .011), (.014, .005), (.015, 0)], on(-.620, ym + .026, .007), CR, '-z', seg=14); slit(on(-.620, ym + .026, .019), (0, 0, -1), .010, .0026, ax=(0, 1, 0)); horns(on(-.480, ym - .004, .006), .34, CR, (0, 0, -1), seg=4); [box((.050, .014, .006), on(-.620 + k * .15, ym - .046, .008), CR, r=.002) for k in (1, -1)]
    C_.binnacle(s, '#22382b', chrome=True, kind='leather'); hood_back(s, '#0e1713')
    # a compass in a bow, on the top; a set to talk to other lorries under it, its microphone on a hook
    p = v3(f(-.118, 3.3)); lathe([(.040, -.004), (.040, .004), (.030, .010), (.012, .012)], p, DK, seg=16); [tube([p + v3([k * .036, .006, 0]), p + v3([k * .038, .036, 0]), p + v3([k * .030, .040, 0])], .0035, CR, seg=5, res=1, smooth_=False) for k in (1, -1)]; ball(.030, p + v3([0, .040, 0]), M('plastic', '#15181a'), seg=12); ring(.0305, .0030, p + v3([0, .040, 0]), CR, seg=16, n=3); [slit(p + v3([0, .040, 0]) + v3([sin(q), .22, -cos(q)]) * .0302, (sin(q), .22, -cos(q)), .0022, .010, M('matte', IV)) for q in (-.8, -.4, 0, .4, .8)]
    bx, by, bz = -.330, yd - .322, zc - .185; box((.190, .058, .180), (bx, by, bz), M('part', '#2a2d2e'), r=.004); box((.184, .052, .008), (bx, by, bz - .091), M('metal', '#b9b8b0'), r=.002); [box((.012, .050, .090), (bx + k * .101, by + .022, bz), M('part', '#3b3f40'), r=.003) for k in (1, -1)]; zz = bz - .0955; slit((bx + .040, by + .008, zz), (0, 0, -1), .070, .020, M('matte', '#20140c')); [box((.0016, .012, .001), (bx + .014 + i * .013, by + .008, zz - .0018), M('matte', '#d9a04a'), r=0) for i in range(5)]
    [lathe([(.001, .016), (.010, .015), (.0125, .004), (.013, 0)], (bx + x_, by + .008, zz), DK, '-z', seg=12) for x_ in (-.030, -.066)]; [box((.012, .007, .006), (bx + .010 + i * .018, by - .016, zz - .002), M('plastic', IV if i != 2 else '#a5322a'), r=.001) for i in range(4)]
    m = v3([bx - .125, by + .002, bz - .075]); pad((.036, .072, .050), m, DK, (6, 0, 0), r=.35, n=1); box((.034, .012, .022), (bx - .106, by, bz - .075), CR, r=.002); [slit(m + v3([0, .012 - i * .008, -.0262]), (0, .1, -1), .022, .003) for i in range(3)]; R_ = lambda t: v3([lerp(m[0], bx - .02, t), by - .034 - .115 * 4 * t * (1 - t), bz - .070 - .01 * t]); _tube([R_(t) + v3([.0, .0085 * cos(t * 17 * PI), .0085 * sin(t * 17 * PI)]) for t in span(0, 1, 52)], .0026, M('rubber', '#17191a'), seg=3, res=1, smooth_=False)
    # an ochre fringe under the roof before the windscreen, a rail beside each post to pull oneself in by
    lo, hi, d = edges(s, 'windscreen'); hp = lambda q: v3(hi(q * .965)) + v3([0, -.020, -.062]); sweep([hp(q) for q in span(-1, 1, 12)], round_rect(.008, .030, .003, 1), M('cord', OCHRE), out=(0, 0, -1), sharp=60); [dot(hp(q) + v3([0, -.016, 0]), (0, -1, 0), .0095, M('cloth', '#c9a352'), 2.8, 4) for q in span(-.985, .985, 32)]
    with half():
        X = lambda y: s.up(s.zA(y), max(y, s.belt)) - .067; G = lambda y, o=.0: v3([X(y) - o, y, s.zA(y) - .036]); tube([G(1.99), G(2.00, .034), G(2.14, .040), G(2.28, .034), G(2.29)], .0105, CR, seg=8, res=2); [lathe([(.021, 0), (.019, .006), (.010, .008)], G(y, -.002), CR, rot=(0, 0, 90), seg=12) for y in (1.99, 2.29)]
        [box((.022, .055, .024), (s.up(z_, s.yg - .05) - .012, s.yg - .040, z_), M('plastic', shade(s.trim2, .8)), r=.004) for z_ in (s.zw - .28, s.zw - .44)]
    # the ceiling: cream hide in big diamonds with buttons
    lin = lambda u, v: (lambda q: [q[0], min(q[1], s.H - .022) - .0350, q[2]])(s.roof((u * 2 - 1) * .90, lerp(.07, .90, v))); diamonds(lin, 5, 3, (0, -1, 0), M('leather', '#cdbf97'), .020, buttons=M('leather', '#b89c5e'))
    # the wall behind the seats: green diamonds in a cream frame, curtains on a rod, a fire extinguisher
    zb = back + .0225; diamonds(lambda u, v: [(1 - 2 * u) * .955, lerp(1.10, 1.845, v), zb], 7, 3, (0, 0, 1), M('leather', GREEN), .022, buttons=M('leather', '#b89c5e')); sweep([(p_, 1.4725 + q_, zb + .001) for p_, q_ in round_rect(1.93, .765, .04, 3)], [(-.012, -.012), (.006, -.010), (.010, 0), (.006, .010), (-.012, .012)], M('leather', '#b89c5e'), out=(0, 0, 1), closed=True)
    rod((-.93, 2.528, .470), (.93, 2.528, .470), .0065, CR, 7)
    with half():
        cu = lambda u, v: [lerp(.735, .905, u) - .012 * sin(v * PI) * (.5 - u) * 2, lerp(1.880, 2.538, v), .470 + (.020 - .007 * math.exp(-((v - .30) / .05) ** 2)) * sin(u * 7 * PI)]; us = span(0, 1, 15); skin(cu, us, [0, .20, .30, .40, 1], (0, 0, 1), M('cord', OCHRE)); skin(lambda u, v: v3(cu(u, v)) - v3([0, 0, .002]), us, [0, 1], (0, 0, -1), M('cord', shade(OCHRE, .8))); sweep([(x_, 2.078, .470 + o) for x_, o in ((.725, 0), (.735, .024), (.82, .030), (.905, .024), (.915, 0), (.905, -.024), (.82, -.030), (.735, -.024))], round_rect(.004, .028, .001, 1), M('leather', GREEN), out=lambda i, p: (p[0] - .82, 0, (p[2] - .47) * 5), closed=True); box((.030, .030, .050), (.925, 2.528, .450), CR, r=.005)
    ex, ey, ez = 0, 1.565, back + .100; RD = M('plastic', '#a5281f'); lathe([(.001, 0), (.036, .002), (.043, .012), (.044, .20), (.036, .232), (.016, .246), (.014, .262)], (ex, ey, ez), RD, seg=14, smooth_=60); lathe([(.018, .258), (.018, .276), (.008, .282)], (ex, ey, ez), M('metal', '#a08a4a'), seg=10); tube([(ex, ey + .272, ez), (ex + .030, ey + .276, ez + .004), (ex + .052, ey + .24, ez + .006), (ex + .054, ey + .10, ez + .004)], .0055, M('rubber', '#17191a'), seg=6, res=2); box((.012, .010, .080), (ex, ey + .290, ez + .028), DK, (-14, 0, 0), r=.002); [ring(.0455, .0045, (ex, ey + q, ez), CR, seg=14, n=3) for q in (.050, .175)]; [box((.030, .022, .050), (ex, ey + q, ez - .060), CR, r=.003) for q in (.050, .175)]; skin(lambda u, v: [ex + .0447 * sin((u - .5) * 1.7), ey + .085 + v * .065, ez + .0447 * cos((u - .5) * 1.7)], 5, 1, (0, 0, 1), M('matte', '#e2d6b8'))
    # between the seats a walnut chest with a buttoned lid, a tray, two rings for cups, a flask
    cx, ca, cb, ct = 0, .490, .985, 1.355; hw_ = .150; box((2 * hw_, ct - 1.012, cb - ca), (cx, (ct + 1.012) / 2, (ca + cb) / 2), WD, r=.010, seg=2); [sweep([(cx + p_, y, (ca + cb) / 2 + q_) for p_, q_ in round_rect(2 * hw_ + .002, cb - ca + .002, .012, 2)], HALF(.0045, .0035), CR, out=lambda i, p: (p[0] - cx, 0, p[2] - (ca + cb) / 2), closed=True) for y in (1.035, ct - .020)]
    Pillow(lie((cx, ct + .042, ca + .006), 0), .286, .285, [(0, .004), (.14, .014), (.285, .004)], M('leather', GREEN), r=.03, r0=.03, roll=.024, bulge=.016, base=-.040, welt=SEW, rows=3, welt2=False); zt = ca + .392; sheet(lambda u, v: [cx + (u - .5) * .262, ct + .0025, lerp(ca + .302, cb - .012, v)], [0, .05, .95, 1], [0, .08, .92, 1], (0, 1, 0), DK, r=.003, deep=.004)
    for k in both(): lathe([(.044, -.002), (.044, .008), (.038, .011), (.036, .003)], (cx + k * .062, ct + .003, zt), CR, seg=18); lathe([(.037, .001), (.001, .001)][::-1], (cx + k * .062, ct + .003, zt), M('rubber', '#0f1011'), seg=14)
    lathe([(.001, .002), (.033, .003), (.035, .010), (.035, .175), (.027, .190)], (cx - .062, ct + .002, zt), M('plaid', '#a5452f'), seg=16, smooth_=50); lathe([(.030, .186), (.030, .236), (.024, .246), (.001, .248)], (cx - .062, ct + .002, zt), CR, seg=14, smooth_=50); box((.10, .020, .020), (cx, ct - .055, cb + .004), CR, r=.005)


def seats_(s):
    """a captain's chair for each: a high back with wings, ochre cord drawn in by buttons between green hide, a loose head rest on two bright posts, folding arms, on a pillar with rubber bellows that breathes with the road"""
    x0, y0, z0 = s.S['seatL']['at']; B = y0 - .44; GR, OC = M('leather', GREEN), M('cord', OCHRE); WE = M('plastic', '#d2b77c'); CR = M('metal', CHROME); ST = M('metal', STEEL); KP = M('part', '#2b2d2e'); W = .505; bk = M('leather', '#22382b')
    with at('seatL'):
        a = Pillow(tilt((x0, B + .268, z0 - .118), 10), W, .605, [(0, .050), (.13, .074), (.28, .054), (.45, .044), (.605, .034)], GR, r=.125, r0=.035, taper=.022, roll=.036, bulge=.010, base=-.050, zones=[(-1, -.62, GR), (-.62, .62, OC), (.62, 1, GR)], seams=[(lambda q: .485 + .022 * (1 - q * q), .011, .0065)], tufts=[(-.082, .385), (.082, .385), (0, .300), (-.082, .215), (.082, .215), (0, .130)], welt=WE, backm=bk, rows=7, wing=(.034, .60))
        c = Pillow(lie((x0, B + .226, z0 - .160), 4.5), W, .455, [(0, .036), (.10, .044), (.28, .058), (.38, .058), (.455, .030)], GR, r=.070, r0=.035, roll=.032, front=.058, bulge=.014, base=-.070, zones=[(-1, -.62, GR), (-.62, .62, OC), (.62, 1, GR)], seams=[(lambda q: .345 + .014 * (1 - q * q), .011, .0065)], tufts=[(-.082, .110), (.082, .110), (0, .190), (-.082, .270), (.082, .270)], welt=WE, rows=7, wing=(.014, .62), welt2=False)
        for p, h0 in ((a, lambda q: .485 + .022 * (1 - q * q)), (c, lambda q: .345 + .014 * (1 - q * q))): _tube([v3(p.P(q, h0(q))) + v3(p.put(0, 0, .0035)) - v3(p.put(0, 0, 0)) for q in span(-.95, .95, 12)], .0040, WE, seg=5, res=1, smooth_=False)
        T0 = tilt(a.put(0, .650, -.008), 6); Pillow(T0, .285, .145, [(0, .030), (.07, .046), (.145, .028)], GR, r=.045, r0=.035, roll=.028, bulge=.010, base=-.040, zones=[(-1, -.55, GR), (-.55, .55, OC), (.55, 1, GR)], welt=WE, backm=bk, rows=5)
        for k in (1, -1): rod(v3(a.put(k * .070, .560, -.020)), v3(T0(k * .070, .030, -.012)), .0065, CR, 7); lathe([(.013, 0), (.012, .006), (.007, .008)], a.put(k * .070, .603, -.019), CR, rot=(-10, 0, 0), seg=10)
        # its back: a hard shell with a rail and a pocket of cord
        P = lambda x, h, o: a.put(x, h, -.050 - o); sheet(lambda u, v: P((u - .5) * .38, lerp(.08, .30, v), .003 + .016 * sin(clamp(v * 1.1) * PI / 2) * (1 - abs(2 * u - 1) ** 6)), 6, 4, (0, 0, -1), OC, r=.004, deep=.008); tube([P(-.16, .40, 0), P(-.155, .405, .026), P(0, .410, .032), P(.155, .405, .026), P(.16, .40, 0)], .0075, CR, seg=6, res=2)
        # arms that fold up, on round joints
        for k in (1, -1):
            xa = x0 + k * (W / 2 + .034); q = v3([xa, *a.put(0, .205, .012)[1:]]); lathe([(.030, 0), (.030, .008), (.022, .012), (.001, .013)], (x0 + k * (W / 2 - .002), *q[1:]), CR, rot=(0, 0, -90 * k), seg=14); pad((.058, .050, .330), q + v3([0, .012, .150]), GR, (-3, 0, 0), r=.42, n=2, puff=.004); sweep([q + v3([0, .012 + z_ * .052 - .024, .150 + z_]) for z_ in (-.13, 0, .13)], [(-.004, -.018), (.008, -.014), (.008, .014), (-.004, .018)], M('wood', WALNUT), out=(0, -1, 0)); lathe([(.024, 0), (.022, .010), (.001, .013)], q + v3([k * .024, .008, .012]), CR, rot=(0, 0, -90 * k), seg=12); [dot(q + v3([k * .0292, .012 + z_ * .052, .150 + z_]), (k, 0, 0), .0050, CR, .5, 6) for z_ in (-.06, 0, .06, .12)]
        # pan, bellows, foot, the lever for its height, the wheel for the weight of the driver
        yp = B + .150; box((W * .93, .020, .400), c.put(0, .225, -.080), KP, (-4.5, 0, 0), r=.006); sweep([(x0 + p_, yp - .016, z0 + .040 + q_) for p_, q_ in round_rect(.40, .34, .05, 3)], [(-.010, -.010), (.006, -.008), (.010, 0), (.006, .008), (-.010, .010)], CR, out=lambda i, p: (p[0] - x0, 0, p[2] - z0 - .04), closed=True); box((.39, .012, .33), (x0, yp - .014, z0 + .040), KP, r=.004)
        lv = [(r_, t_) for i in range(4) for r_, t_ in ((.128, i * .032), (.150, i * .032 + .016))] + [(.128, .128)]; lathe([(r_, B + .014 + t_) for r_, t_ in lv], (x0, 0, z0 + .040), M('rubber', '#1b1d1e'), seg=20, smooth_=60); box((.40, .016, .40), (x0, B + .006, z0 + .040), KP, r=.005); [nut((x0 + i * .165, B + .013, z0 + .040 + j * .165), (0, 1, 0), .013, ST) for i in (1, -1) for j in (1, -1)]
        zf = z0 + .222; tube([(x0 + .13, yp - .006, zf - .03), (x0 + .13, yp - .006, zf + .030), (x0 + .19, yp - .004, zf + .046)], .0052, ST, seg=6, res=2); ball(.013, (x0 + .197, yp - .004, zf + .047), M('plastic', '#a5322a'), seg=8); lathe([(.026, 0), (.028, .006), (.026, .018), (.018, .021), (.001, .021)], (x0 - .10, yp - .012, zf - .012), M('plastic', '#17191a'), 'z', seg=12); box((.010, .010, .012), (x0 - .10, yp + .006, zf + .012), M('plastic', '#d9caa0'), r=.002)
        # the belt, laid over the cushion
        BE = M('cloth', '#2f2b28'); pts = [v3(c.P(-.45, h)) + v3([0, .0035, 0]) for h in (.035, .10, .17, .235)]; pts[0] = pts[0] + v3([0, .004, -.012]); strap(pts, .044, .003, BE, (0, 1, 0)); p = v3(c.P(-.45, .258)); box((.052, .009, .050), p + v3([0, .0075, 0]), CR, (-4, 0, 0), r=.003); box((.030, .004, .018), p + v3([0, .0130, .004]), M('plastic', '#a5322a'), (-4, 0, 0), r=.001)


def card_(s, inn):
    """the lining of the doors: a walnut cap, green diamonds, a band of ochre cord with a grab bar and a pocket of netting, black rubber below"""
    d = s.doors['L'][0]; a, e = d['z0'] + .040, d['z1'] - .040; GR, OC, WD = M('leather', GREEN), M('cord', OCHRE), M('wood', WALNUT); CR = M('metal', CHROME); RB = M('rubber', '#1f2122'); s.quiet = True; zA = lambda u: lerp(a, e, u); L = [0, .03, .25, .5, .75, .97, 1]
    with at('doorL'):
        sheet(lambda u, v: [inn(zA(u), y := lerp(1.655, 1.722, v), .056 + .012 * sin(v * PI) ** .6), y, zA(u)], [0, .02, .3, .7, .98, 1], [0, .06, .25, .5, .75, .94, 1], (-1, 0, 0), WD, r=.004, deep=.010); ya, yb = 1.330, 1.640
        diamonds(lambda u, v: [inn(zA(u), y := lerp(ya, yb, v), .058), y, zA(u)], 6, 2, (-1, 0, 0), GR, .018); [sweep([(inn(z, y, .059), y, z) for z in span(a, e, 4)], HALF(.0055 if y > 1.5 else .0135, .0055), CR, out=(-1, 0, 0)) for y in (1.648, 1.318)]
        sheet(lambda u, v: [inn(zA(u), y := lerp(1.020, 1.306, v), .056 + .006 * (1 - (2 * u - 1) ** 10) * (1 - (2 * v - 1) ** 8)), y, zA(u)], L, [0, .05, .2, .5, .8, .95, 1], (-1, 0, 0), OC, r=.005, deep=.010); sweep([(inn(z, 1.008, .058), 1.008, z) for z in span(a, e, 4)], HALF(.0055, .0045), CR, out=(-1, 0, 0))
        n = 9; yl = s.sill + .030; ry = sorted({0, 1, *[(i + q) / n for i in range(n) for q in (.08, .45, .55, .92)]}); sheet(lambda u, v: [inn(zA(u), y := lerp(yl, .998, v), .0545 + .006 * (abs((v * n) % 1 - .5) < .3)), y, zA(u)], [0, .02, .98, 1], ry, (-1, 0, 0), RB, r=.003, deep=.006)
        # a long bar to pull the door shut with, wound with hide in the middle
        zz = (.74, .76, .88, 1.00, 1.12, 1.14); y = 1.255; G = lambda z, o, y_=y: (inn(z, y_, .062) - o, y_, z); tube([G(zz[0], -.004), G(zz[1], .046), G(zz[2], .056), G(zz[3], .056), G(zz[4], .046), G(zz[5], -.004)], .0115, CR, seg=8, res=2); pad((.040, .040, .230), G(.94, .056), GR, r=.45, n=2); [lathe([(.024, 0), (.022, .006), (.012, .009)], G(z, -.002), CR, rot=(0, 0, 90), seg=12) for z in (zz[0], zz[5])]
        # a pocket: a net on a bright bow, a map and a paper in it
        P = lambda u, v: v3([inn(z := lerp(1.20, 1.60, u), y := lerp(1.045, 1.215, v), .066 + (.004 + .030 * v ** .7) * (1 - (2 * u - 1) ** 6)), y, z]); net(P, 8, 4, M('cloth', '#d9caa0'), .0021); tube([P(0, 1) + v3([.010, 0, 0]), P(.03, 1), P(.25, 1), P(.75, 1), P(.97, 1), P(1, 1) + v3([.010, 0, 0])], .0045, CR, seg=6, res=1, smooth_=False); box((.008, .165, .20), (inn(1.36, 1.15, .078), 1.150, 1.36), M('matte', '#cdbf97'), (0, 0, -5), r=.002); box((.006, .150, .13), (inn(1.50, 1.13, .076), 1.130, 1.50), M('matte', '#7d2f24'), (6, 0, -5), r=.002)
        # the voice of the radio in a walnut frame
        sz, sy = .690, 1.130; sx = inn(sz, sy, .0660); sweep([(sx, sy + q, sz + p) for p, q in round_rect(.150, .150, .022, 3)], [(-.004, -.010), (.006, -.008), (.009, 0), (.006, .008), (-.004, .010)], WD, out=(-1, 0, 0), closed=True, sharp=60); skin(lambda u, v: [sx - .0014, sy + (v - .5) * .140, sz + (u - .5) * .140], 1, 1, (-1, 0, 0), M('cloth', '#2a241c')); [box((.005, .140, .0045), (sx - .003, sy, sz + i * .017), CR, r=.001) for i in range(-3, 4)]
        box((.006, .040, .110), (inn(a + .09, .80, .0625), .80, a + .09), M('plastic', '#a5322a'), r=.002)
        for z, y_ in ((a + .014, 1.034), (e - .014, 1.034), (a + .014, 1.292), (e - .014, 1.292)): dot((inn(z, y_, .060), y_, z), (-1, 0, 0), .0060, CR, .5, 8)
    pull(s, 'doorL', inn(.800, 1.500, .070), 1.500, .800, CR); s.quiet = False; winder_plate(s, 'doorL', inn, .070, CR)


def under_(s, back):
    """all that is low down: thick carpet bound in hide, a chequered plate for the heels, a quilted front wall, air pipes in red and blue, wires, a bright strip over the sill"""
    fl, zc = s.floor, s.zc; zf = zc + .045; CR = M('metal', CHROME); ST = M('metal', STEEL); AL = M('metal', '#c3c3bb'); RB = M('rubber', '#1a1c1d'); w = lambda z, y: s.hw(z, y) - .035; s.quiet = True; KP = M('part', '#2b2d2e')
    for k in both():
        a, b_ = k * .185, k * (w(.5, fl) - .040); za, zb = back + .06, zf - .215; sheet(lambda u, v: [lerp(a, b_, u), fl + .0135, lerp(za, zb, v)], [0, .01, .5, .99, 1], [0, .01, .5, .99, 1], (0, 1, 0), M('carpet', '#3f5a42'), r=.004, deep=.006); sweep([((a + b_) / 2 + p, fl + .0125, (za + zb) / 2 + q) for p, q in round_rect(abs(b_ - a) + .004, zb - za + .004, .030, 3)], [(-.010, -.012), (.003, -.012), (.007, -.004), (.007, .004), (.003, .012), (-.010, .012)], M('leather', '#b89c5e'), out=(0, 1, 0), closed=True)
        xm = k * .54; sheet(lambda u, v: [xm + (u - .5) * .40, fl + .0175, lerp(1.24, zb - .030, v)], [0, .03, .97, 1], [0, .04, .96, 1], (0, 1, 0), RB, r=.003, deep=.005); [sweep([(xm - .180, fl + .0172, z), (xm + .180, fl + .0172, z)], [(-.001, -.012), (.004, -.007), (.004, .007), (-.001, .012)], M('rubber', '#2b2e2f'), out=(0, 1, 0), sharp=30) for z in span(1.275, zb - .065, 6)]
    diamonds(lambda u, v: [(1 - 2 * u) * (w(zf, 1.3) - .030), lerp(1.245, 1.500, v), zf - .020], 9, 1, (0, 0, -1), M('leather', GREEN), .016); box((1.96, .016, .006), (0, 1.238, zf - .024), CR, r=.002); [dot((x, 1.238, zf - .027), (0, 0, -1), .005, ST) for x in span(-.90, .90, 9)]
    skin(lambda u, v: [(1 - 2 * u) * 1.03, s.belt - .283, lerp(zc - .09, zf - .012, v)], 1, 1, (0, -1, 0), M('matte', '#17191a'))
    with half():
        x = lambda y: s.hw(zc - .02, y) - .046; ya, yb = fl + .02, 1.485; sheet(lambda u, v: [x(lerp(ya, yb, v)) - .006 * sin(v * PI), lerp(ya, yb, v), lerp(zc - .095, zf - .012, u)], 2, [0, .03, .5, .97, 1], (-1, 0, 0), M('leather', GREEN), r=.004, deep=.010); [dot((x(y) - .006 * sin((y - ya) / (yb - ya) * PI) + .0002, y, zc - .078), (-1, 0, 0), .006, CR, .5, 8) for y in (1.06, 1.25, 1.44)]
        KL = lambda u, v: [s.hw(lerp(.57, 1.65, v), .99) - .012 - .070 * u, fl + .012 + .002 * (abs(u - .5) < .28), lerp(.57, 1.65, v)]; sheet(KL, [0, .2, .24, .76, .80, 1], 3, (0, 1, 0), CR, r=.002, deep=.012)
    t = lambda q: (fl + .055 + q * .135, zf - .170 + q * .1057); sheet(lambda u, v: [lerp(.850, .970, u), t(v)[0], t(v)[1]], [0, .05, .95, 1], [0, .05, .95, 1], (0, 1, -1), AL, r=.003, deep=.018); [dot((.870 + (i + .5 * (j % 2)) * .036, t((j + .6) / 4)[0], t((j + .6) / 4)[1]), (0, .7, -.9), .0085, ST, .25, 4) for i in range(3) for j in range(4)]
    # pipes of the brakes: brass unions, one red and one blue, down to the floor; fuses behind a clear lid; wires
    for x_, c_ in ((.235, '#a5322a'), (.205, '#35597d')): tube([(x_, 1.490, zf - .060), (x_, 1.440, zf - .044), (x_, 1.300, zf - .046), (x_, 1.200, zf - .085), (x_, 1.060, zf - .190)], .0075, M('plastic', c_), seg=5, res=1); [nut((x_, y_, zf - .045), (0, 1, 0), .012, M('metal', '#b39a4e'), 1.3) for y_ in (1.41, 1.33)]
    box((.150, .100, .036), (-.110, 1.385, zf - .050), KP, r=.005, seg=2); box((.132, .082, .004), (-.110, 1.385, zf - .0690), M('plastic', '#b9a778'), r=.001); [box((.008, .030, .005), (-.160 + i * .020, 1.392, zf - .0720), M('plastic', q), r=.001) for i, q in enumerate(('#a5322a', '#d9a52a', '#35597d', '#a5322a', '#e2d6b8', '#4f8a4a'))]; [dot((-.110 + q, 1.350, zf - .0710), (0, 0, -1), .005, CR) for q in (-.055, .055)]
    loom([(.98, 1.470, zf - .046), (.50, 1.462, zf - .048), (.05, 1.468, zf - .048), (-.45, 1.462, zf - .048), (-.98, 1.470, zf - .046)], n=0); loom([(-.110, 1.455, zf - .050), (-.112, 1.445, zf - .052), (-.110, 1.436, zf - .050)], n=3, clips=[])
    s.quiet = False


if __name__ == '__main__': run()
