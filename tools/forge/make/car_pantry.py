import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from car import *
import car as C_
from car_muckle import *                                                # the tool chest lies there
from car_muckle import _tube, _basis

BLUE, CREAM_, RED_, ASH, MINT = '#5f949b', '#e8dcb8', '#ad3a2c', '#b9854a', '#dfe6d6'      # duck-egg hide, enamel, gingham and awning, varnished ash, the paint of the load room


class right:
    """what is drawn inside as a left side lands on the right one. Names and slots are given as those of the right side"""
    def __enter__(s): s.n = {k: len(l) for k, l in BINS.items()}
    def __exit__(s, *a):
        for k, l in BINS.items():
            for i in range(s.n.get(k, 0), len(l)): P, N, C, U, I = l[i]; l[i] = (P * [-1, 1, 1], N * [-1, 1, 1], C, U, I[:, ::-1])


def crust(p, n):
    """the colour of bread: dark on top, pale in the cuts and below"""
    a, b = (0xb5, 0x72, 0x33), (0xe2, 0xb8, 0x70); t = clamp(.25 + .75 * n[1] + .18 * math.sin(p[0] * 61 + p[2] * 47)); return '#%02x%02x%02x' % tuple(int(lerp(y, x, t)) for x, y in zip(a, b))
def loaf(p, L, w, h, mat, ax='x', cuts=5, nu=20, nv=9, cut=None):
    """a loaf of bread, L long: a round back, scored across. ax: where it points"""
    p = v3(p); X = v3([1, 0, 0]) if ax == 'x' else v3([0, 0, 1]); Z = v3([0, 0, 1]) if ax == 'x' else v3([1, 0, 0])
    def f(u, v):
        t = 2 * u - 1; r = max(0, 1 - abs(t) ** 3.2) ** .5; a = PI * v; s_ = abs(sin((u * cuts + .14 * cos(a)) * PI)) ** .5 if cuts else 1; k = r * (.90 + .10 * s_ * sin(a) ** .5 if cuts else 1); return p + X * t * L / 2 + Z * cos(a) * w / 2 * k + v3([0, sin(a) ** .8 * h * k, 0])
    skin(f, nu, nv, (0, 1, 0), mat)
    if cut:
        for i in range(cuts): u = (i + 1.0) / cuts - .5 / cuts + .5 / cuts; u < .95 and sweep([v3(f(u - .14 / cuts * cos(PI * v), v)) + v3([0, .001, 0]) for v in (.22, .35, .5, .65, .78)], [(-.004, -L * .016), (h * .035, 0), (-.004, L * .016)], cut, out=(0, 1, 0))


def wheat(put, k, mat, n, grains=5, tw=1):
    """an ear of corn: put(x, y) lays it down, it stands along y, k its height. Every grain is a leaf with a ridge"""
    n = v3(n); d = unit(n); V, N, I = [], [], []
    for i in range(grains):
        for q in ((1, -1) if i < grains - 1 else (0,)):
            x, y = q * .085 * k, (.42 + i * .13) * k; a, b = v3(put(x * .35, y - .07 * k)), v3(put(x * 1.5 * tw, y + .11 * k)); t = unit(b - a); w = unit(np.cross(d, t)) * .042 * k; m = lerp(a, b, .45); j = len(V); V += [a, m - w, b, m, m, m + w, a, b]; V[j + 3] = V[j + 4] = m + d * .040 * k; nl, nr = unit(d * .8 - unit(w)), unit(d * .8 + unit(w)); N += [nl, nl, nl, nl, nr, nr, nr, nr]
            for f in ((j, j + 1, j + 3), (j + 1, j + 2, j + 3), (j + 6, j + 4, j + 5), (j + 5, j + 4, j + 7)): I += f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]).dot(d) > 0 else f[::-1]
    C_._raw(V, N, I, mat); painted([put(0, 0), put(0, .5 * k), put(0, .95 * k)], .022 * k, d, mat, .0012)


def fan(P, mat, n):
    """a flat plate with the outline P"""
    n = unit(v3(n)); V = [v3(p) for p in P]; m = len(V); V.append(sum(V) / m); I = []; [I.extend((i, (i + 1) % m, m) if np.cross(V[(i + 1) % m] - V[i], V[m] - V[i]).dot(n) > 0 else ((i + 1) % m, i, m)) for i in range(m)]; C_._raw(V, [n] * (m + 1), I, mat)


@car
def pantry():
    """a baker's van of about 1961: a smiling round nose, a tall box framed in varnished ash, a striped awning over the counter in its side, and a loaf of painted tin on the roof. Inside a kitchen on wheels: enamel, tiles, knobs of a stove, chairs with checked cushions"""
    CR = M('metal', CHROME); ST = M('metal', '#8f8d85'); AL = M('metal', '#c3c3bb'); CREAM = M('matte', CREAM_); RED = M('matte', RED_); WD = M('wood', ASH); TIN = M('matte', MINT); T2 = M('matte', shade(MINT, .86)); DARK_ = M('matte', '#141617'); KP = M('part', '#2b2d2e'); K = M('plastic', '#26292b'); AMB = '#d8792a'; on0 = Form.on
    front = lambda z, y: s.corner * s.round_ * (1 - math.sqrt(max(0, 1 - clamp(1 - (z - s.zr) / s.corner) ** 2))) if z - s.zr < s.corner else 0      # only the nose has round corners, the back is square
    line = curve([(-2.42, .905), (-.5, .915), (1.0, .915), (1.7, .895), (2.39, .850)]); w1 = wave(line, lambda z: .020, .40, .016)
    s = Body('pantry', wing=.030, swell=.010, lines=[lambda z: line(z) - .19, line, lambda z: line(z) + .016], press=w1, snout=(.16, .050), trim='#5f949b', trim2=MINT, dashC=CREAM_, dashTop=BLUE, corner=.19, round=.42, flare=.024, flareW=.10, more=front, roofP=4, roofE=.80, bowR=0, roofR=.035, bowF=.05, tail=[[0, 1], [0, 0]], gutter=.10, bowG=.08, roll=2.6)
    c = s.c; H = s.H; zr = s.zr; yg = s.yg; d0 = s.doors['L'][0]; dB = s.doors['R'][1]; W_ = lambda z, y: s.up(z, y) + .004
    D_ = curve([(0, -.02), (.10, .034), (.32, .066), (.62, .074), (.82, .060), (.94, .030), (1, 0)])
    def nose(q, v): x0 = q * s.xt(s.zf); y = lerp(s.k['low'], s.top(x0, s.zf), v); x = q * s.hw(s.zf, min(y, s.ys(s.zf))); return [x, y, s.zf + D_(v) * (1 - abs(q) ** 3.4) ** (1 / 1.9)]
    s.nose = nose; nx = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o])
    ends(s, tail=False, nose=False); gear_(s); wipers_(s, M('metal', '#34373a')); lo, hi, d = edges(s, 'windscreen'); screen(s, 'windscreen', lo, lambda q: hi(q) - v3([0, .004, 0]), d, chrome=True, seal=.017)
    cabin_(s); load_(s, W_)
    # ---- the frame below
    with half(): sweep([(.36, .30, z) for z in (-2.36, 2.28)], [(.045, -.03), (.045, .03), (-.045, .03), (-.045, -.03)], M('part', '#4b4038'), out=(0, 1, 0), sharp=30); [sweep([(.66, .30 - .012 * k + .08 * (t * L / .5) ** 2, -1.56 + t * L) for t in span(-1, 1, 5)], [(-.006, -.03), (.006, -.03), (.006, .03), (-.006, .03)], KP, out=(0, 1, 0)) for k, L in enumerate((.50, .36, .22))]
    for z in (-2.2, -.9, .3, 1.2): box((.80, .055, .07), (0, .30, z), M('part', '#4b4038'), r=0)
    # ---- the face: a wide smile with three bent bars, a round shield over it, ears of corn at both sides
    lx, ly, lz = s.S['lampL']['at']; mx, my, mw, mh = 0, .775, .94, .215; E = holed(s, [(mx, my, mw, mh, .100, 14, 7)], M('paint', '#ffffff', 'nose'), xs=[k * q for k in (1, -1) for q in (.72, .80, .88)]); well(E[0], .120, DARK_, M('matte', '#0b0c0c')); lip(E[0], [(-.014, -.004), (.008, -.015), (.024, -.013), (.031, 0), (.028, .012), (.012, .022), (-.014, .022)], CR, 80)
    for i in range(3):
        y = my + (i - 1) * .056; w = .468 - .035 * abs(i - 1); by = lambda x: y - .020 * (1 - (x / .47) ** 2) + .010
        for _ in both(): sweep([nx(x, by(x), .004) for x in span(0, w, 5)], [(-.03, -.006), (-.004, -.011), (.010, -.006), (.012, .002), (.0, .010), (-.03, .008)], CR, out=(0, 0, 1), sharp=70)
    for x in span(-.40, .40, 11): rod((x, my - .10, 2.395), (x, my + .10, 2.395), .0035, M('part', '#3a3d3e'), 3)
    by_ = .962; p = nx(0, by_ - .012); nn = unit(v3([0, .42, 1])); lathe([(.001, .020), (.040, .019), (.056, .012)], p, CREAM, rot=(67, 0, 0), seg=20); lathe([(.054, .010), (.060, .020), (.068, .018), (.073, .002), (.073, -.02)], p, CR, rot=(67, 0, 0), seg=22, smooth_=60)
    b_, a_ = unit(v3([0, 1, 0]) - nn * nn[1]), v3([1, 0, 0]); PT = lambda x, y: p + nn * .0195 + a_ * x + b_ * y; [wheat(lambda x, y, g_=g_: PT(x * cos(g_) - y * sin(g_), x * sin(g_) + y * cos(g_) - .040), .078, M('metal', '#c8963a'), nn, 4) for g_ in (-.42, 0, .42)]
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .56) * .94, lerp(.36, .56, v), s.zf - .05 * (1 - v) - .012], 6, 2, (0, 0, 1), M('matte', '#232627'))
    with half():
        q = nx(lx - .03, ly)[2] - lz; lathe([(.060, q - .06), (.098, max(q, -.075)), (.112, -.026), (.1165, .004), (.112, .012)], (lx, ly, lz), PAINT(), 'z', seg=22, smooth_=60); lathe([(.1165, .002), (.117, .011), (.109, .017), (.100, .010), (.096, -.040), (.055, -.075), (.001, -.076)], (lx, ly, lz), CR, 'z', seg=22, smooth_=50)
        # an ear of corn in bright metal from the smile to the lamp; turn lamps like drops below it
        tx, ty = .590, .640; p = nx(tx, ty); pad((.120, .052, .060), (tx, ty, p[2] - .010), CR, (0, 22, 0), r=.45, n=1); lens(v3([tx, ty, p[2] - .010]) + v3([sin(.384), 0, cos(.384)]) * .024, .100, .036, .013, AMB, d=1, ribs=5, ry=22, nv=4)
        same_(s, W_, line)
    side_(s, W_, 'L', line)
    with right(): side_(s, W_, 'R', line)
    with right():                                                      # between front door and sliding door, the strip over the latter, its rails
        flank(s, 'midR', dB['z1'], d0['z0'], back=MINT, deep=.024); post(s, lambda y: dB['z1'] + .004, lambda y: d0['z0'] - .004, 1.165, d0['top'] + .010, wide=.003); post(s, lambda y: dB['z1'] + .004, lambda y: d0['z0'] - .004, d0['top'] + .010, yg + .004, wide=.0025)
        post(s, lambda y: dB['z0'] - .008, lambda y: dB['z1'] + .008, dB['top'] + .004, yg + .004, wide=.003); jamb(s, dB['z1'] + .045, w=.05); jamb(s, dB['z0'] - .035, w=.05); [sweep([(W_(z, y) - .056, y, z) for y in (s.belt - .04, yg)], round_rect(.030, .060, .010, 2), T2) for z in (dB['z1'] + .045, dB['z0'] - .035)]
        for y, z0, z1, X in ((1.085, zr + .05, dB['z0'] - .012, s.hw), (2.205, zr + .05, dB['z1'], W_)): sweep([(X(z, y) + .001, y, z) for z in span(z0, z1, 6)], [(-.004, -.020), (.016, -.020), (.018, -.012), (.008, -.008), (.008, .008), (.018, .012), (.016, .020), (-.004, .020)], AL, sharp=30)
        sweep([(s.hw(z, s.sill) - .02, s.sill + .035, z) for z in (dB['z0'] + .02, dB['z1'] - .02)], round_rect(.07, .016, .004, 1), AL)
    roof_(s, W_); back_(s, W_)
    # ---- what comes off
    HB = M('metal', CHROME); inn = doorshell(s, 'doorL', vent=True, step=.17, handle_='bow', tin=CREAM, rail=WD); card_(s, 'doorL', inn, d0); band_(s, 'doorL', d0['z0'] + .012, d0['z1'] - .012, line)
    with right(): inn = doorshell(s, 'doorBR', step=.22, handle_='bow', tin=CREAM, rail=WD); card_(s, 'doorBR', inn, dB); band_(s, 'doorBR', dB['z0'] + .012, dB['z1'] - .012, line)
    bulge = lambda q, t: .026 * (1 - smooth(.30, .50, abs(q))) * smooth(.0, .12, t) * smooth(1, .80, t); f = lid(s, 'hood', liner='#b7c2b4', crease=bulge, step=.13); F_ = s.F; ytop = lambda x, z: f((1 - x / (s.hx(z) - .006)) / 2, (z - F_['z0'] - .005) / (F_['z1'] - F_['z0'] - .010))[1]
    with at('hood'):
        rail = [(0, ytop(0, z) + .0005, z) for z in span(F_['z0'] + .10, F_['z1'] - .17, 4)]; sweep(rail, [(-.006, -.010), (.005, -.006), (.008, 0), (.005, .006), (-.006, .010)], CR, out=(0, 1, 0), sharp=60)
        z = F_['z1'] - .115; y = ytop(0, z); lathe([(.030, -.006), (.030, .004), (.014, .010), (.011, .022)], (0, y, z), CR, seg=14); C = [(.070 * cos(a), y + .027 + .012 * sin(a), z - .030 + .062 * sin(a)) for a in span(.15, PI - .15, 8)]; _tube(C, .0205, CR, seg=9, res=1, radii=[.25, .62, .80, 1.05, 1.0, 1.05, .80, .62, .25]); [ring(.0205 * k_, .0030, C[i], CR, 'x', seg=10, n=3) for i, k_ in ((3, 1.02), (4, 1.10), (5, 1.02))]      # a bright croissant rides in front
        with half():
            for i in range(3): z = 1.80 + i * .070; sheet(lambda u, v: (lambda x: [x, ytop(x, z) + .001 + .013 * math.sin(clamp(u, .001, .999) * PI) ** .45 * (1 - v), z + .012 - .028 * v])(lerp(.36, .56, u)), [0, .06, .2, .5, .8, .94, 1], 2, (0, 1, .3), PAINT(), hem=False); skin(lambda u, v: (lambda x: [x, ytop(x, z) + .001 + .013 * math.sin(clamp(u, .001, .999) * PI) ** .45 * v, z + .0125])(lerp(.36, .56, u)), [0, .06, .2, .5, .8, .94, 1], 1, (0, 0, 1), DARK_)
    lid_seal(s, CREAM); bumpers_(s); headlamp(s, 'lampL', .092, hood=False); mirror(s, 'box', '#c9cfc9')
    with at('mirror'): x, y, z = s.S['mirror']['at']; sweep([(x + .015 + a, y + e, z - .004) for a, e in round_rect(.182, .152, .030, 3)], HALF(.006, .004), CR, out=lambda i, p: (p[0] - x - .015, p[1] - y, 0), closed=True)
    seats_(s)


FR_ = [(-.004, -.027), (.007, -.027), (.012, -.021), (.012, .021), (.007, .027), (-.004, .027)]      # a rib of ash


def band_(s, slot, za, zb, line):
    """along the lower side: a cream band under the crease, and a strip of ribbed bright metal with a rubber heart that takes the knocks"""
    with at(slot):
        n = max(1, round((zb - za) / .24)); skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) + .0022, y, z])(line(z) - lerp(.125, .035, v)))(lerp(za, zb, u)), n, 2, (1, 0, 0), M('matte', BLUE)); skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) + .0022, y, z])(line(z) - lerp(.150, .138, v)))(lerp(za, zb, u)), n, 1, (1, 0, 0), M('matte', RED_))
        P = [(s.hw(z, .545) + .001, .545, z) for z in span(za, zb, n)]; sweep(P, [(-.004, -.026), (.007, -.024), (.010, -.014), (.010, .014), (.007, .024), (-.004, .026)], M('metal', CHROME), sharp=50); sweep([v3(p) + v3([.009, 0, 0]) for p in P], HALF(.011, .006), M('rubber', '#1f2122'))


def same_(s, W_, line):
    """what both sides share"""
    d0 = s.doors['L'][0]; flank(s, 'fenderL', d0['z1'], s.zf, step=.18); [arch(s, a, lip=.017, lining='#3a3632') for a in s.arches]; rocker(s, s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s)
    post(s, lambda y: d0['z0'] - .008, lambda y: s.zA(y) - .025, d0['top'] + .004, s.yg + .004, wide=-.0005); jamb(s, d0['z1'] + .035, w=.05); jamb(s, d0['z0'] - .035, w=.05); sweep([(W_(d0['z0'] - .035, y) - .056, y, d0['z0'] - .035) for y in (s.belt - .04, s.yg)], round_rect(.030, .060, .010, 2), M('matte', shade(MINT, .86)))
    line_ = line; za, zb = 2.050, 2.235; skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) + .0050, y, z])(line_(z) - lerp(.125, .035, v)))(lerp(d0['z1'] + .006, zb, u)), 8, 2, (1, 0, 0), M('matte', BLUE)); skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) + .0050, y, z])(line_(z) - lerp(.150, .138, v)))(lerp(d0['z1'] + .006, zb, u)), 8, 1, (1, 0, 0), M('matte', RED_))
    p = v3([s.hw(2.18, .80) + .002, .985, 2.13]); p[0] = s.hw(p[2], p[1]) + .001; pad((.016, .046, .100), p, M('metal', CHROME), r=.45, n=1); pad((.020, .030, .078), p + v3([.007, 0, 0]), M('plastic', '#d8792a'), r=.45, n=1)


def side_(s, W_, n, line):
    """the box: smooth panels between ribs of ash. Left a counter under a striped awning, right the sign"""
    CR = M('metal', CHROME); WD = M('wood', ASH); CREAM = M('matte', CREAM_); RED = M('matte', RED_); d0 = s.doors['L'][0]; dB = s.doors['R'][1]; z0 = s.zr + .002; z1 = (dB if n == 'R' else d0)['z0'] - .004; yg = s.yg
    flank(s, 'quarter' + n, s.zr, z1 + .004, back=None, deep=.024, step=.20); band_(s, 'shell', s.zr + .02, -1.94, line); band_(s, 'shell', -1.18, z1 - .008, line)
    Z = [z0 + .045, -1.72, -.42, z1 - .032] if n == 'L' else [z0 + .045, z1 - .032]; ya, yb = 1.212, 2.150
    cu = lambda z, y: next((.010 * smooth(.030, .090, z - a) * smooth(.030, .090, b - z) * smooth(.030, .085, y - ya) * smooth(.030, .085, yb - y) for a, b in zip(Z, Z[1:]) if a <= z <= b), 0.)
    zs = sorted({z0, z0 + .012, z1, z1 - .012, *[clamp(q + o, z0, z1) for q in Z for o in (-.090, -.050, -.030, .030, .050, .090)], *[(a + b) / 2 for a, b in zip(Z, Z[1:])]}); ys = sorted({1.165, 1.185, ya + .03, ya + .05, ya + .085, (ya + yb) / 2, yb - .085, yb - .05, yb - .03, yg - .02, yg + .006})
    sheet(lambda u, v: (lambda z, y: [W_(z, y) + cu(z, y), y, z])(lerp(z1, z0, u), lerp(ys[0], ys[-1], v)), [(z1 - z) / (z1 - z0) for z in reversed(zs)], [(y - ys[0]) / (ys[-1] - ys[0]) for y in ys], (1, 0, 0), M('paint', '#ffffff', 'wall' + n), deep=.026)
    for y in (ya, yb): sweep([(W_(z, y), y, z) for z in span(z0 + .004, z1 - .004, 4)], FR_, WD, sharp=50)
    for z in Z: sweep([(W_(z, y) - .0004, y, z) for y in (ya + .026, yb - .026)], FR_, UP_(), sharp=50); [dot((W_(z, y) + .0115, y, z + o), (1, 0, 0), .0065, CR, .5) for y in (ya, yb) for o in (-.011, .011)]
    with half() if False else at(): lathe([(.030, -.002), (.044, .003), (.052, 0), (.053, -.022)], (s.hw(-.30, .9686) + .006, .9686, -.30), CR, 'x', seg=18)      # round the filler
    if n == 'L':
        # the counter: a roller shutter in a bright frame, a board on two brackets, the awning
        a, b = -1.655, -.485; yl, yh = 1.355, 2.030; zm = (a + b) / 2; X = lambda z, y: W_(z, y) + .010; ns = 11; sheet(lambda u, v: (lambda z, y: [X(z, y) + .004 + .009 * abs(sin(v * ns * PI)) ** .7, y, z])(lerp(a, b, u), lerp(yl, yh, v)), 2, [(i + q) / ns for i in range(ns) for q in (0, .18, .5, .82)] + [1], (1, 0, 0), CREAM, hem=False); sweep([(X(zm + p, (yl + yh) / 2 + q), (yl + yh) / 2 + q, zm + p) for p, q in round_rect(b - a + .03, yh - yl + .03, .030, 2)], [(-.004, -.016), (.014, -.014), (.020, -.004), (.020, .006), (.012, .014), (-.004, .016)], WD, closed=True, sharp=50)
        for z in (zm - .22, zm + .22): x = X(z, 1.41) + .012; tube([(x, 1.415, z - .045), (x + .022, 1.412, z - .040), (x + .022, 1.412, z + .040), (x, 1.415, z + .045)], .005, CR, seg=6, res=1, smooth_=False)
        lathe([(.016, 0), (.016, .006), (.012, .009), (.001, .0095)], (X(zm, 1.41) + .012, 1.413, zm), CR, 'x', seg=12); slit((X(zm, 1.41) + .0218, 1.413, zm), (1, 0, 0), .009, .0025, ax=(0, 1, 0))
        yc = 1.302; x0 = W_(zm, yc); sheet(lambda u, v: [x0 + .008 + .172 * v, yc, lerp(a - .02, b + .02, u)], [0, .01, .5, .99, 1], [0, .06, .5, .92, 1], (0, 1, 0), WD, r=.008, deep=.020, back=M('matte', '#8a6238')); sweep([(x0 + .182, yc - .010, z) for z in (a - .02, b + .02)], HALF(.009, .004), CR)
        for z in (a + .12, b - .12): tube([(x0 + .150, yc - .022, z), (x0 + .120, yc - .060, z), (x0 + .040, yc - .070, z), (x0 + .012, yc - .056, z)], .0075, CR, seg=6, res=2); box((.150, .008, .022), (x0 + .086, yc - .024, z), CR, r=0)
        n_ = 15; A0, A1 = a - .06, b + .06; yq, yv = 2.128, 2.040; Xo = x0 + .205; W1 = lambda z: W_(z, yq) + .014
        for i in range(n_):
            m = RED if i % 2 == 0 else CREAM; e0, e1 = lerp(A0, A1, i / n_), lerp(A0, A1, (i + 1) / n_); P = lambda u, v: (lambda z: [lerp(W1(z), Xo, v), lerp(yq, yv, v) - .010 * sin(v * PI), z])(lerp(e0, e1, u)); V = lambda u, v: [Xo + .004 * v, yv - v * (.026 + .036 * sin(u * PI) ** .6), lerp(e0, e1, u)]
            for f, o, us, vs in ((P, (.4, 1, 0), 1, 3), (V, (1, 0, 0), [0, .08, .28, .5, .72, .92, 1], 1)): skin(f, us, vs, o, m); skin(lambda u, v: v3(f(u, v)) - v3([.002, .003, 0]), us, vs, tuple(-q for q in o), M('matte', shade(RED_ if i % 2 == 0 else CREAM_, .8)))
        for z in (A0 + .004, A1 - .004): tube([(W1(z), yq - .115, z), (lerp(W1(z), Xo, .5), yq - .098, z), (Xo - .006, yv - .004, z)], .0055, CR, seg=6, res=1, smooth_=False); tube([(W1(z), yq - .004, z), (Xo - .006, yv - .006, z)], .0055, CR, seg=6, res=1, smooth_=False)
        cyl(.022, A1 - A0 + .03, (W_(zm, yq) + .0245, yq + .012, zm), WD, 'z', seg=10); rod((Xo - .003, yv - .004, A0), (Xo - .003, yv - .004, A1), .0055, CR, 6)
        # a slate for the prices behind it
        zc_, yc_, w, h = -2.045, 1.68, .40, .56; P = lambda x, y, o=0.: [W_(zc_ - x, yc_ + y) + .011 + o, yc_ + y, zc_ - x]; skin(lambda u, v: P((u - .5) * w, (v - .5) * h, .004), 1, 2, (1, 0, 0), M('matte', '#26302c')); sweep([P(p, q, .002) for p, q in round_rect(w, h, .012, 1)], [(-.004, -.015), (.012, -.013), (.014, 0), (.010, .013), (-.004, .015)], WD, closed=True, sharp=50)
        CH = M('matte', '#d9ddd6'); [letters(t, hh, hh * .13, (0, 0, 0), CH, .0008, (1, 0, 0), gap=hh * .26, put=lambda x, y, y0=y0: P(x, y0 + y, .0044)) for t, hh, y0 in (('TODAY', .058, .195), ('BUNS', .044, .085), ('RYE', .044, .015), ('PIES', .044, -.055))]; painted([P(-.13 + q * .26, -.125 + .008 * sin(q * 9), .0044) for q in span(0, 1, 7)], .005, v3([1, 0, 0]), CH, .001); wheat(lambda x, y: P(x, y - .235, .0045), .095, CH, (.2, 0, 0), 4)
        # and a round shield before it
        zc_, yc_ = -.045, 1.690; disc_(lambda x, y, o=0.: [W_(zc_ - x, yc_ + y) + .010 + o, yc_ + y, zc_ - x], .235, .235)
    else:
        zc_, yc_ = -1.755, 1.690; P = lambda x, y, o=0.: [W_(zc_ + x, yc_ + y) + .010 + o, yc_ + y, zc_ + x]; disc_(P, .500, .315, text=True)


def disc_(P, a, b, text=False):
    """an enamel sign, oval, laid on a wall: cream in a red rim, ears of corn, a loaf or the words"""
    CREAM, RED, CR, GO = M('matte', CREAM_), M('matte', RED_), M('metal', CHROME), M('matte', '#b98232'); T = span(0, TAU, 33); skin(lambda u, v: P(a * v * cos(u * TAU), b * v * sin(u * TAU), .0045), 32, [.86, 1], (1, 0, 0), CREAM); fan([P(a * .86 * cos(t), b * .86 * sin(t), .0045) for t in T[:-1]], CREAM, (1, 0, 0)); E = lambda k, o: [P(a * k * cos(t), b * k * sin(t), o) for t in T[:-1]]; wr = .035 if text else .028
    skin(lambda u, v: P(a * lerp(1 - wr / a, 1, v) * cos(u * TAU), b * lerp(1 - wr / b, 1, v) * sin(u * TAU), .0066), 32, 1, (1, 0, 0), RED); sweep(E(1, .001), [(-.004, -.006), (.006, -.005), (.009, 0), (.006, .005), (-.004, .006)], CR, out=(1, 0, 0), closed=True, sharp=70)
    put = lambda dx, dy, g: (lambda x, y: P(dx + x * cos(g) - y * sin(g), dy + x * sin(g) + y * cos(g), .0050))
    if text: letters('FRESH', .118, .021, (0, 0, 0), RED, .0022, (1, 0, 0), gap=.034, put=lambda x, y: P(x, y + .100, .0050)); letters('BREAD', .150, .027, (0, 0, 0), RED, .0022, (1, 0, 0), gap=.040, put=lambda x, y: P(x, y - .070, .0050)); [wheat(put(k * .355, -.115, k * -.30), .240, GO, (.35, 0, 0), 5) for k in (1, -1)]; painted([P(x, -.195 - .018 * cos(x * 7), .0050) for x in span(-.20, .20, 7)], .012, v3([1, 0, 0]), RED, .002)
    else:
        BR = M('matte', '#b5753a'); f = lambda u, v: (lambda t, q: P(t * .140, -.030 + q * .055 * (1 - abs(t) ** 3) ** .5, .008 + .026 * (1 - q * q) ** .5 * (1 - abs(t) ** 3) ** .5))(2 * u - 1, sin((v - .5) * PI)); skin(f, 12, 6, (1, 0, 0), BR); [sweep([v3(f(u + o, v)) + v3([.0006, 0, 0]) for v, o in ((.24, -.03), (.5, 0), (.76, .03))], [(-.003, -.008), (.004, 0), (-.003, .008)], M('matte', '#e6c284')) for u in (.27, .42, .57, .72)]
        [wheat(put(k * .012, -.155, k * -.95), .165, GO, (.35, 0, 0), 4) for k in (1, -1)]; letters('PANTRY', .036, .0068, (0, 0, 0), RED, .0025, (1, 0, 0), gap=.012, put=lambda x, y: P(x, y + .105, .0050))


def roof_(s, W_):
    """a smooth roof with rails of ash, a board of lights over the windscreen and a loaf of painted tin on it"""
    H = s.H; yg = s.yg; CR = M('metal', CHROME); WD = M('wood', ASH); CREAM = M('matte', CREAM_); RED = M('matte', RED_); KP = M('part', '#2b2d2e'); bare_roof(s, '#5d4a33'); zl = lambda b: s.roof(0, b)[2]; bz = lambda z: (z - zl(0)) / (zl(1) - zl(0)); top = lambda x, z: s.roof(clamp(x / s.roof(1, bz(z))[0], -1, 1), bz(z))[1]
    # ceiling: narrow boards, over the cab in cream
    lin = lambda a, z, d=.033: (lambda p: v3([p[0], min(p[1], H - .022) - d, z]))(s.roof(a, clamp(bz(z)))); n = 9; A = span(-.93, .93, n)
    for i in range(n): a0, a1 = A[i] + .005, A[i + 1] - .005; skin(lambda u, v: lin(lerp(a1, a0, u), lerp(-2.385, .43, v)), 1, 3, (0, -1, 0), M('matte', shade('#c9a26a', .88 + .20 * rnd(i, 2)))); skin(lambda u, v: lin(lerp(a1, a0, u), lerp(.47, 1.075, v)), 1, 2, (0, -1, 0), M('matte', shade(CREAM_, .93 + .06 * rnd(i, 5))))
    for z in (-2.02, -1.40, -.76, -.10, .45): sweep([lin(a, z, .040) for a in (-.985, -.95, -.80, -.4, 0, .4, .80, .95, .985)], [(-.012, -.022), (.012, -.026), (.012, .026), (-.012, .022)], M('matte', shade(MINT, .92)), out=(0, 1, 0), sharp=30)
    for z in (-1.71, -.43): y = lin(0, z)[1]; lathe([(.078, .010), (.080, -.010), (.066, -.016), (.060, -.010)], (0, y, z), CR, seg=18, smooth_=50); lathe([(.062, -.010), (.050, -.030), (.026, -.042), (.001, -.045)], (0, y, z), M('plastic', '#efe6cf'), seg=16)
    with half():
        cant_ = lambda u, v: (lambda b, z: lerp(v3([s.roof(1, b)[0] - .012, yg - .012, z]), v3([s.roof(.92, b)[0], s.roof(.92, b)[1] - .034, z]), v))(clamp(bz(lerp(-2.38, 1.08, u))), lerp(-2.38, 1.08, u)); skin(cant_, 6, 2, (-1, -1, 0), M('matte', shade(MINT, .92)))
        rod((.60, H - .165, -2.30), (.60, H - .165, .30), .011, CR, 7); [tube([(.60, H - .165, z), (.60, H - .050, z)], .008, CR, seg=5, res=1, smooth_=False) for z in (-2.26, -1.40, -.10, .26)]      # a rail to hold on to
        # rails of ash on bright feet
        zz = (-2.18, .22); x = .665; sweep([(x, H + .058, z) for z in (-2.24, .30)], round_rect(.030, .040, .009, 2), WD, out=(0, 1, 0)); [box((.050, .020, .050), (x, top(x, z) + .008, z), CR, r=0) for z in span(*zz, 4)]; [cyl(.010, .070, (x, top(x, z) + .040, z), CR, seg=8) for z in span(*zz, 4)]; [lathe([(.001, .010), (.014, .008), (.020, 0)], (x, H + .058, z), CR, 'z' if z > 0 else '-z', seg=10) for z in (-2.24, .30)]
    for z in span(-2.10, .16, 6): box((1.34, .016, .070), (0, H + .040, z), WD, r=0)
    # the board: red, letters of bright tin, a row of small lamps
    zb = .985; yb = H + .064; box((1.36, .150, .035), (0, yb, zb), RED, r=.008, seg=2); sweep([(p, yb + q, zb + .017) for p, q in round_rect(1.352, .142, .014, 2)], [(-.004, -.008), (.006, -.006), (.009, 0), (.006, .006), (-.004, .008)], CR, out=(0, 0, 1), closed=True, sharp=60); letters('FRESH BREAD', .086, .0160, (0, yb, zb + .0175), CREAM, .006, (0, 0, 1), gap=.026, wide=1.0)
    for _ in both(): [lathe([(.001, .020), (.011, .015), (.013, .004), (.010, 0)], (x, yb, zb + .017), M('plastic', '#f0d9a0'), 'z', seg=8) for x in (.625,)]; tube([(.50, yb - .04, zb - .016), (.50, H + .02, zb - .16), (.50, top(.5, .74) - .004, zb - .245)], .009, KP, seg=6, res=1, smooth_=False); box((.06, .05, .03), (.45, top(.45, zb) + .012, zb), KP, r=0)
    loaf((0, H + .070, .715), 1.24, .440, .330, M('matte', crust), cuts=6, nu=36, nv=10, cut=M('matte', '#ecca8d')); skin(lambda u, v: [(1 - 2 * u) * .50, H + .069, .715 + (v - .5) * .40], 1, 1, (0, -1, 0), M('matte', '#8a5a2c')); [box((.05, .080, .30), (x, H + .032, .715), CR, r=0) for x in (-.36, .36)]


def back_(s, W_):
    """the rear: corner posts with three round lamps each, a door framed in ash with a wide window and checked half curtains"""
    zr = s.zr; yg = s.yg; H = s.H; CR = M('metal', CHROME); WD = M('wood', ASH); TIN = M('matte', MINT); CREAM = M('matte', CREAM_); RED = M('matte', RED_); AL = M('metal', '#c3c3bb'); A = [-1, -.96, -.85, -.5, 0, .5, .85, .96, 1]
    def corner(name):
        X = lambda y: s.hw(zr, y) if y < s.ys(zr) else s.edge(zr, clamp((y - s.ys(zr)) / s.drop))[0] if y < s.belt else W_(zr, y)
        def f(u, v):
            y = lerp(.31, yg + .004, v); x = X(y); r = .032
            if u < .5: return [lerp(.826, x - r, u * 2), y, -2.458]
            t = (u - .5) * PI; return [x - r + r * sin(t), y, -2.426 - r * cos(t)]
        vs = sorted({(y - .31) / (yg + .004 - .31) for y in (.31, .7, .89, .92, 1.13, 1.145, 1.16, 1.17, 1.1799, 1.185, 1.6, yg + .004)}); sheet(f, [0, .5, .62, .75, .88, 1], vs, (.3, 0, -1), M('paint', '#ffffff', name), deep=.022); skin(lambda u, v: (lambda p, r, k: [lerp(.832, p[0] - r, u * 2), p[1], -2.438] if u < .5 else [p[0] - r + .012 * sin((u - .5) * PI), p[1], -2.426 - .012 * cos((u - .5) * PI)])(f(1, v), .032, 0), [0, .5, .75, 1], vs, (-.3, 0, 1), TIN)
    corner('tail')
    with right(): corner('tail')
    sheet(lambda u, v: (lambda p: [p[0] * .995, lerp(2.256, max(2.262, p[1] - .004), v), -2.449])(s.roof(u * 2 - 1, 0)), [(a + 1) / 2 for a in A], 2, (0, 0, -1), M('paint', '#ffffff', 'tail'), deep=.03, r=.003, back=TIN); box((1.60, .045, .03), (0, 2.232, -2.405), M('matte', shade(MINT, .86)), r=0)
    box((1.70, .075, .06), (0, .305, -2.425), PAINT(.9), r=.012, seg=2); sheet(lambda u, v: [(1 - 2 * u) * .81, .349, lerp(-2.45, -2.36, v)], 6, 2, (0, 1, 0), AL, deep=.02)
    with half():
        box((.022, 1.86, .03), (.835, 1.30, -2.418), M('rubber', RUBBER), r=0); x = .864; z = -2.460; sweep([(x + p, 1.000 + q, z) for p, q in round_rect(.076, .350, .038, 4)], [(-.004, -.004), (.008, -.004), (.011, .001), (.008, .006), (-.004, .006)], CR, out=(0, 0, -1), closed=True, sharp=60); skin(lambda u, v: (lambda t, r: [x + r * .036 * cos(t), 1.000 + r * .036 * sin(t) + (.137 if sin(t) >= 0 else -.137), z - .006])(u * TAU, v), 20, [.01, 1], (0, 0, -1), M('plastic', '#26292b'))
        for y, col, nm, dead in ((1.108, '#ff3b26', 'tail', '#7c211b'), (1.000, '#ff7a5a', 'stop', '#8a2a20'), (.892, '#d8792a', None, None)):
            D = [(.029, -.006), (.026, -.016), (.014, -.023), (.001, -.025)]; q = (x, y, z); lathe([(.034, -.004), (.034, -.012), (.029, -.015), (.028, -.006)], q, CR, 'z', seg=16, smooth_=50); lathe(D, q, M('plastic', dead or col), 'z', seg=14); nm and lathe([(a, b - .0012) for a, b in D], q, M('glow', col, 'glow:' + nm), 'z', seg=12)
        box((.05, .09, .06), (.80, .345, -2.44), CR, r=.004); tube([(.845, 2.10, -2.450), (.845, 2.10, -2.492), (.845, 1.66, -2.492), (.845, 1.66, -2.450)], .0085, CR, seg=7, res=1, smooth_=False)      # a bar beside the door to climb in by
    # the door itself
    with at('trunk'):
        x0, y0, z0 = s.S['trunk']['at']; w, h, _ = s.S['trunk']['size']; w2 = w / 2 - .005; ya, yb = y0 - h / 2 + .005, y0 + h / 2 - .005; za = -2.476; cy, ww, wh, r = 1.800, 1.180, .520, .110; Zd = lambda x: za - .012 * (1 - (x / .82) ** 2); mid = .5
        sq = lambda u: (lambda k: (lambda i, t: ((t, -1), (1, t), (-t, 1), (-1, -t))[i])(int(k), (k - int(k)) * 2 - 1))(u * 4 % 4); yl = 1.42
        def f(u, v): a, b = sq(min(u, .99999)); xo, yo = a * w2, lerp(yl, yb, (b + 1) / 2); xi, yi = corner_in(a * ww / 2, b * wh / 2, ww, wh, r); x, y = lerp(xo, xi, v), lerp(yo, cy + yi, v); return [x, y, Zd(x)]
        E = [i / 4 + q / 4 for i in range(4) for q in (0, .05, .14, .3, .5, .7, .86, .95)] + [1]; PT = M('paint', '#ffffff', 'trunk'); skin(f, E, [0, .5, 1], (0, 0, -1), PT); skin(lambda u, v: v3(f(u, v)) + v3([0, 0, .032]), E, [0, 1], (0, 0, 1), TIN); skin(lambda u, v: v3(f(u, 1)) + v3([0, 0, .032 * v]), E, 1, lambda p: (-p[0], cy - p[1], 0), M('rubber', RUBBER)); pane('window', lambda x, y: [x, cy + y, Zd(x) + .005], (0, 0, -1), ww, wh, r, bright=CHROME)
        fl = lambda x, y: .010 * smooth(.745, .700, abs(x)) * smooth(.030, .075, abs(x)) * smooth(ya + .045, ya + .09, y) * smooth(1.330, 1.285, y); xs = sorted({k * q for k in (1, -1) for q in (0, .030, .075, .38, .70, .745, w2 - .012, w2)}); ys = [ya, ya + .012, ya + .045, ya + .09, .88, 1.285, 1.330, yl]
        g_ = lambda u, v: (lambda x, y: [x, y, Zd(x) - fl(x, y)])(lerp(-w2, w2, u), lerp(ya, yl, v)); skin(g_, [(x + w2) / 2 / w2 for x in xs], [(y - ya) / (yl - ya) for y in ys], (0, 0, -1), PT); skin(lambda u, v: [lerp(-w2, w2, u), lerp(ya, yl, v), za + .032], 2, 1, (0, 0, 1), TIN)
        for k in (1, -1): skin(lambda u, v, k=k: [k * w2, lerp(ya, yb, u), lerp(za, za + .032, v)], 1, 1, (k, 0, 0), PT); skin(lambda u, v, k=k: (lambda x: [x, yb if k > 0 else ya, lerp(Zd(x), za + .032, v)])(lerp(-w2, w2, u)), 8, 1, (0, k, 0), PT)
        fr = lambda P: sweep([v3([x, y, Zd(x) + .0005]) for x, y in P], FR_, UP_() if abs(P[0][0] - P[-1][0]) < .01 else WD, out=(0, 0, -1), sharp=50)
        for y in (ya + .030, 1.375): fr([(x, y) for x in span(-w2 + .006, w2 - .006, 5)])
        for x in (-.775, 0, .775): fr([(x, ya + .056), (x, 1.349)])
        for x in (-.775, .775): fr([(x, 1.401), (x, yb - .040)])
        [dot((x, y, Zd(x) - .0115), (0, 0, -1), .0065, CR, .5) for x in (-.775, 0, .775) for y in (ya + .030, 1.375)]
        # half curtains in red checks on a brass rod, a pelmet with a fringe above
        BR = M('metal', '#b8923e'); GI = M('plaid', '#b0392c'); zc = -2.420; rod((-.62, 1.800, zc), (.62, 1.800, zc), .006, BR, 7); [ball(.013, (k * .625, 1.800, zc), BR, seg=8) for k in (1, -1)]; rod((-.62, 2.074, zc), (.62, 2.074, zc), .005, BR, 5); [box((.014, .016, .040), (k * .612, y, zc - .018), BR, r=0) for k in (1, -1) for y in (1.800, 2.074)]
        for k in (1, -1): cu = lambda u, v: [k * lerp(.030, .600, u), lerp(1.505, 1.822, v), zc + (.013 - .005 * v) * sin(u * 9 * PI)]; us = span(0, 1, 27); skin(cu, us, [0, 1], (0, 0, -1), GI); skin(lambda u, v: v3(cu(u, v)) + v3([0, 0, .002]), us, [0, 1], (0, 0, 1), GI)
        for i in range(9): e0, e1 = lerp(-.60, .60, i / 9), lerp(-.60, .60, (i + 1) / 9); V = lambda u, v: [lerp(e0, e1, u), 2.075 - v * (.040 + .040 * sin(u * PI)), zc]; skin(V, [0, .15, .5, .85, 1], 1, (0, 0, -1), GI); skin(lambda u, v: v3(V(u, v)) + v3([0, 0, .002]), [0, .15, .5, .85, 1], 1, (0, 0, 1), GI)
        plate_('PANTRY', (0, .790, za - .034), .34); box((.30, .05, .024), (0, .790, za - .020), KP_(), r=0)
        lathe([(.040, 0), (.040, .006), (.030, .012), (.001, .013)], (0, 1.12, za - .0215), CR, '-z', seg=18); tube([(-.085, 1.12, za - .012), (-.080, 1.12, za - .052), (.080, 1.12, za - .052), (.085, 1.12, za - .012)], .0100, CR, seg=8, res=2); lathe([(.013, 0), (.013, .010), (.001, .011)], (0, 1.055, za - .022), CR, '-z', seg=12); slit((0, 1.055, za - .0332), (0, 0, -1), .009, .0024, ax=(0, 1, 0))
        letters('SINCE EVER', .046, .0085, (0, 0, 0), RED, .003, (0, 0, -1), gap=.018, put=lambda x, y: (-x - .385, y + 1.03, Zd(x + .385) - fl(x + .385, 1.03) - .0008)); letters('BUNS TO GO', .046, .0085, (0, 0, 0), RED, .003, (0, 0, -1), gap=.018, put=lambda x, y: (-x + .385, y + 1.03, Zd(x - .385) - fl(x - .385, 1.03) - .0008))
        for k in (1, -1): Pw = lambda x, y, k=k: (k * .385 + x, y, Zd(k * .385) - fl(.4, .8) - .0006); [wheat(lambda x, y, g=g: Pw(x * cos(g) - y * sin(g), .610 + x * sin(g) + y * cos(g)), .27, M('matte', '#c08a38'), (0, 0, -.35), 5) for g in (-.40, 0, .40)]; sweep([Pw(x, .725 + .016 * cos(x * 30)) for x in span(-.050, .050, 5)], HALF(.012, .012), RED, out=(0, 0, -1))
        # inside: boards of ash, a strap to pull it down by
        for i in range(5): y = lerp(ya + .10, 1.34, i / 4); sheet(lambda u, v: [lerp(-.76, .76, u), y + (v - .5) * .150, za + .040], [0, .01, .99, 1], [0, .06, .94, 1], (0, 0, 1), M('wood', shade('#c79a5e', .90 + .16 * rnd(i, 3))), r=.004, deep=.008)
        for x in (-.60, .60): sheet(lambda u, v: [x + (u - .5) * .050, lerp(ya + .05, 1.38, v), za + .047], [0, .1, .9, 1], [0, .01, .99, 1], (0, 0, 1), M('metal', '#c3c3bb'), r=.002, deep=.008)
        strap([(0, .62, za + .036), (0, .60, za + .085), (0, .50, za + .100), (0, .43, za + .075), (0, .42, za + .036)], .040, .005, M('leather', '#7a4a2c'), lambda i, p: (0, p[1] - .52, p[2] - za + .02))
        for x in (-.58, .58): box((.10, .050, .026), (x, yb - .034, -2.490), CR, r=.005); cyl(.009, .11, (x, yb - .006, -2.488), M('metal', '#7f786c'), 'x', seg=8)
        for x in (w2 - .055, -w2 + .055): rod((x, yb - .12, -2.425), (x, 1.52, -2.425), .010, M('part', DARK), 8); rod((x, 1.52, -2.425), (x, 1.28, -2.425), .005, M('metal', STEEL), 6)


KP_ = lambda: M('part', '#2b2d2e'); UP_ = lambda: M('matte', '#b98443')      # ash that stands upright: the picture of the planks lies along the car


def bumpers_(s):
    """bright bars with a plank of ash let into them, and two horns with rubber noses; behind a step of ribbed tin"""
    CR = M('metal', CHROME); WD = M('wood', ASH); KP = KP_()
    for q in ('bumperF', 'bumperB'):
        bw, bh, bd = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; hh = bh * .5; en = lambda t: -.130 * abs(t) ** 3.4 if e > 0 else .030 * abs(t) ** 6; T = [0, .25, .45, .62, .76, .87, .95, 1]; TT = [-t for t in T[:0:-1]] + T; sec = [(-.012, -hh), (.014, -hh), (.030, -hh * .70), (.034, -hh * .30), (.022, -hh * .22), (.022, hh * .22), (.034, hh * .30), (.030, hh * .70), (.014, hh), (-.012, hh)]
        with at(q, 'trim'):
            sweep([(t * bw / 2, y, z + e * en(t)) for t in TT], sec, CR, out=(0, 0, e), sharp=50)
        with at(q, 'body'):
            sweep([(t * bw / 2 * .985, y, z + e * (en(t) + .0250)) for t in TT], [(-.004, -hh * .19), (.008, -hh * .16), (.008, hh * .16), (-.004, hh * .19)], WD, out=(0, 0, e), sharp=50)
            for _ in both(): xg = .36 if e > 0 else .62; pad((.056, bh * 1.55, .070), (xg, y + .006, z + e * (.030 + en(xg * 2 / bw))), CR, r=.42, n=2); pad((.034, bh * 1.10, .020), (xg, y + .010, z + e * (.068 + en(xg * 2 / bw))), M('rubber', '#1f2122'), r=.4, n=1); box((.045, .05, .14), (.40, y, z - e * .08), KP, r=0); [dot((t * bw / 2, y, z + e * (en(t) + .029)), (0, 0, e), .008, CR, .5) for t in (.12, .62, .88)]
            if e < 0: sheet(lambda u, v: [lerp(-.50, .50, u), y + hh + .004 + .002 * (int(v * 12) % 2), z + lerp(-.030, .050, v)], [0, .01, .99, 1], [0, .05, .2, .35, .5, .65, .8, .95, 1], (0, 1, 0), M('metal', '#c3c3bb'), r=.002, deep=.010)


def cabin_(s):
    """a kitchen: enamel, a strip of tiles, four knobs of a stove, an egg timer, a shelf of ash with a rolling pin"""
    W0 = C_.dashboard; C_.dashboard = lambda *a, **k: None; cabin(s, back=-2.38, wall=False, tunnel=False, carpet='#4a6a6c', vents=False, shelf=False, mat=False); C_.dashboard = W0
    for k, l in BINS.items():                                            # the plain floor of the library would lie in the wheel houses
        if k[0] == 'shell': l[:] = [x for x in l if not (np.ptp(x[0][:, 1]) < .01 and s.floor - .04 < x[0][:, 1].mean() < s.floor + .02 and np.ptp(x[0][:, 2]) > 1)]
    CR = M('metal', CHROME); HI = M('leather', BLUE); EN = M('plastic', CREAM_); WD = M('wood', ASH); DK = M('plastic', '#1c2022'); yd = s.belt; zc = s.zc; IV = '#efe6cf'; xi = s.c['track'] / 2 - .2; fl = s.floor; z0, zf = .40, zc + .045
    az, ay, ar = s.arches[0]; za_ = az - math.sqrt(ar * ar - (fl - ay) ** 2) - .012; PF = M('part', '#3f3732')
    for a, b, w in ((z0, za_, .755), (za_, zf, xi)): skin(lambda u, v: [(1 - 2 * u) * w, fl, lerp(a, b, v)], 2, 1, (0, 1, 0), M('matte', '#39494a')); skin(lambda u, v: [(1 - 2 * u) * w, fl - .028, lerp(a, b, v)], 2, 1, (0, -1, 0), PF)
    # tiles on the floor, light and dark
    n, m = 12, 7; t_ = 1.74 / n
    for i in range(n):
        for j in range(m):
            x, z = -.87 + i * t_, .435 + j * t_ * .985
            if z + t_ > za_ and max(abs(x), abs(x + t_)) > xi + .01: continue
            skin(lambda u, v: [x + t_ - .002 - u * (t_ - .004), fl + .0075, z + .002 + v * (t_ - .004)], 1, 1, (0, 1, 0), M('rubber', '#d9d0b4' if (i + j) % 2 else '#40666a'))
    with half():                                                         # the wheel houses in hide
        dr = lambda u, v: (lambda t: [lerp(xi - .012, .905, v), max(fl, ay + sin(t) * (ar + .016)), az + cos(t) * (ar + .016)])(lerp(PI * .985, PI * .46, u)); skin(dr, 9, 1, lambda p: (0, p[1] - ay, p[2] - az), HI); skin(lambda u, v: (lambda t: [xi - .012, lerp(fl, max(fl, ay + sin(t) * (ar + .016)), v), az + cos(t) * (ar + .016)])(lerp(PI * .985, PI * .46, u)), 9, 1, (-1, 0, 0), HI); sweep([dr(u, 0) for u in span(0, 1, 8)], [(-.003, -.004), (.004, 0), (-.003, .004)], M('plastic', IV), out=lambda i, p: (-.6, p[1] - ay, p[2] - az))
    TOP = [(.03, s.ft(zc) - .036 - yd), (-.040, -.006), (-.110, -.008), (-.170, -.010), (-.204, -.018), (-.221, -.034), (-.221, -.050), (-.208, -.062)]; LOW = [(-.208, -.062), (-.199, -.068), (-.198, -.095), (-.199, -.120), (-.201, -.158), (-.202, -.205), (-.216, -.211), (-.226, -.224), (-.224, -.238), (-.205, -.248), (-.08, -.254)]
    ym = yd - .114; rx = .020; b = Board(s, TOP, LOW, HI, EN, yd, holes=[(rx, ym, .197, .069)], parts=[(0, 5, EN), (5, 10, WD)], steps=16); on = b.on; radio_slot(rx, ym, min(on(rx + p * .1, ym + q * .036)[2] for p in (-1, 0, 1) for q in (-1, 0, 1)) - .001, bezel=CR)
    b.seam(yd - .066, [(-.002, -.0045), (.0036, 0), (-.002, .0045)], CR, .0006); f = b.fT; sweep([v3(f(x, 4.4)) + v3([0, .0006, -.0006]) for x in b.XS[1:-1:2]], [(-.001, -.0018), (.0016, 0), (-.001, .0018)], M('plastic', IV), out=(0, .8, -.6))
    nt = 46; x0 = -b.H0 * .985; w = -2 * x0 / nt; yt0, yt1 = yd - .201, yd - .160
    for i in range(nt):
        x = x0 + i * w
        if yt0 < b.dial[2] - .002 and abs(x + w / 2 - b.dial[0]) < 0: continue
        skin(lambda u, v: on(x + .0015 + u * (w - .003), lerp(yt0, yt1, v), .0016), 1, 1, (0, 0, -1), M('plastic', '#f1ead4' if i % 2 else '#3f757f'))
    for y in (yt0 - .001, yt1 + .002): b.seam(y, [(-.002, -.0025), (.0030, 0), (-.002, .0025)], CR, .0006)
    for i in range(-7, 8): slit(v3(f(i * .078, .9)), (0, 1, -.2), .056, .010)
    # knobs of a stove, each on a white dial with marks and a small light above
    for i, x in enumerate((-.140, -.206, -.272, -.338)):
        p = on(x, ym - .008); lathe([(.027, -.001), (.026, .003), (.001, .0035)], p, M('plastic', '#fbf6e6'), '-z', seg=16); lathe([(.0185, .003), (.0175, .016), (.015, .019), (.001, .019)], p, DK, '-z', seg=14, smooth_=50); g_ = (-.7, .4, 0, 1.3)[i]; box((.0075, .036, .012), v3(p) + v3([0, 0, -.021]), DK, (0, 0, math.degrees(g_)), r=0); box((.0022, .015, .0012), v3(p) + v3([-.010 * sin(g_), .010 * cos(g_), -.0274]), M('plastic', IV), (0, 0, math.degrees(g_)), r=0)
        [dot(v3(p) + v3([.0228 * sin(q), .0228 * cos(q), -.0034]), (0, 0, -1), .0015, M('plastic', RED_), .4, 4) for q in span(-2.2, 2.2, 4)]; b.lamp(x, ym + .032, ('#c8402a', '#d99a2a', '#4f8a4a', '#3f6f9a')[i], .0045)
    # an egg timer, and the lid of the passenger with a handle like a drawer
    x = -.432; p = v3(on(x, ym)); lathe([(.042, -.001), (.043, .010), (.038, .014), (.036, .008)], p, CR, '-z', seg=22, smooth_=50); lathe([(.037, .008), (.001, .0085)], p, M('plastic', '#fbf6e6'), '-z', seg=20); [box((.0016, .007 if i % 3 == 0 else .004, .001), p + v3([.031 * sin(i / 12 * TAU), .031 * cos(i / 12 * TAU), -.0090]), DK, (0, 0, -i * 30), r=0) for i in range(12)]; box((.0026, .026, .0012), p + v3([-.008, .009, -.0098]), M('plastic', RED_), (0, 0, 42), r=0); lathe([(.006, .008), (.005, .013), (.001, .014)], p, CR, '-z', seg=8)
    b.lid(-.665, ym - .001, .330, .078, EN, up=.005, seam=True); q = on(-.665, ym, .008); tube([v3(q) + v3([-.045, 0, .004]), v3(q) + v3([-.042, -.004, -.016]), v3(q) + v3([.042, -.004, -.016]), v3(q) + v3([.045, 0, .004])], .0050, CR, seg=6, res=2); letters('PANTRY', .016, .0030, (0, 0, 0), M('plastic', RED_), .0015, (0, 0, -1), gap=.012, put=lambda x, y: on(-.665 - x, ym + .024 + y, .0078))
    for k in (1, -1): b.round_vent(k * .838, ym + .002, .024)
    C_.binnacle(s, '#5f949b', chrome=True, kind='leather'); hood_back(s, '#15282b')
    # the shelf below: ash with a lip, on it a rolling pin and a bag of rolls
    xa, xb = -.850, -.175; ys = .848; sheet(lambda u, v: [lerp(xb, xa, u), ys, lerp(zc - .215, zc + .030, v)], [0, .02, .98, 1], [0, .05, .95, 1], (0, 1, 0), WD, r=.004, deep=.014, back=M('matte', '#8a6238')); sweep([(x, ys + .014, zc - .212) for x in (xa, xb)], round_rect(.052, .014, .005, 1), WD, out=(0, 1, 0)); sweep([(x, ys + .043, zc - .212) for x in (xa, xb)], round_rect(.007, .018, .002, 1), CR, out=(0, 1, 0)); [box((.014, .130, .200), (x, ys + .060, zc - .085), WD, r=0) for x in (xa + .006, xb - .006)]
    lathe([(.001, -.245), (.013, -.240), (.017, -.215), (.012, -.170), (.010, -.160), (.030, -.158), (.032, -.150), (.032, .150), (.030, .158), (.010, .160), (.012, .170), (.017, .215), (.013, .240), (.001, .245)], (-.425, ys + .033, zc - .150), M('wood', '#d0a468'), 'x', seg=12, smooth_=50); pad((.17, .105, .10), (-.735, ys + .054, zc - .120), M('matte', '#b48a58'), (0, 12, 0), r=.25, n=2, puff=.006); [ball(.034, (-.775 + i * .040, ys + .112, zc - .120 + .012 * (i % 2)), M('matte', crust), (1.1, .8, 1), 8) for i in range(3)]
    under_(s, b)


def under_(s, b):
    """all that is low down in the cab: a padded front wall, side panels, sills, a rest for the foot, pipes and wires, the ovens under the seats, the half wall behind the driver"""
    fl, zc = s.floor, s.zc; zf = zc + .045; CR = M('metal', CHROME); ST = M('metal', STEEL); HI = M('leather', BLUE); WD = M('wood', ASH); EN = M('plastic', CREAM_); AL = M('metal', '#c3c3bb'); xi = s.c['track'] / 2 - .2; s.quiet = True; TIN = M('matte', MINT)
    diamonds(lambda u, v: [(1 - 2 * u) * (xi - .016), lerp(.500, .905, v), zf - .016], 7, 2.5, (0, 0, -1), HI, .015); sheet(lambda u, v: [(1 - 2 * u) * (xi - .016), lerp(fl + .004, .492, v), lerp(zf - .150, zf - .016, v)], 1, [0, .04, .96, 1], (0, 1, -1), M('carpet', '#4a6a6c'), r=.004, deep=.006); box((1.17, .012, .010), (0, .496, zf - .022), CR, r=0)
    skin(lambda u, v: [(1 - 2 * u) * .87, s.belt - .252, lerp(zc - .09, zf - .010, v)], 1, 1, (0, -1, 0), M('matte', '#17191a'))
    with half():
        x = lambda y: s.hw(zc - .02, y) - .040; sheet(lambda u, v: (lambda y: [x(y), y, lerp(zc - .110, zf - .010, u)])(lerp(.715, .925, v)), 1, [0, .04, .96, 1], (-1, 0, 0), HI, r=.004, deep=.008)
        KL = lambda u, v: [s.hw(lerp(.47, 1.20, v), .33) - .012 - .060 * u, fl + .010 + .002 * (abs(u - .5) < .28), lerp(.47, 1.20, v)]; sheet(KL, [0, .2, .24, .76, .80, 1], 2, (0, 1, 0), CR, r=.002, deep=.010)
        # under each front seat a bread oven: an enamel box with a lid, a bright handle, a dial
        cx, cz = .48, .740; box((.440, .160, .420), (cx, fl + .069, cz), EN, r=.012, seg=2); sheet(lambda u, v: [cx + (u - .5) * .340, fl + .080 + (v - .5) * .100, cz + .2115], [0, .04, .96, 1], [0, .1, .9, 1], (0, 0, 1), M('plastic', '#f7f1dd'), r=.005, deep=.004); tube([(cx - .10, fl + .108, cz + .212), (cx - .095, fl + .110, cz + .234), (cx + .095, fl + .110, cz + .234), (cx + .10, fl + .108, cz + .212)], .0055, CR, seg=6, res=1, smooth_=False); [slit((cx + (i - 2.5) * .040, fl + .062, cz + .2160), (0, 0, 1), .028, .007) for i in range(6)]
    t = lambda q: (fl + .050 + q * .130, zf - .185 + q * .095); sheet(lambda u, v: [lerp(.500, .590, u), t(v)[0], t(v)[1]], [0, .05, .95, 1], [0, .05, .95, 1], (0, 1, -1), M('rubber', '#1f2425'), r=.003, deep=.016); [sweep([(.512, *t(q)), (.578, *t(q))], [(-.001, -.006), (.004, 0), (-.001, .006)], M('rubber', '#3a4243'), out=(0, .7, -.7)) for q in span(.15, .85, 4)]
    loom([(.84, .905, zf - .040), (.40, .898, zf - .042), (-.10, .902, zf - .042), (-.82, .905, zf - .040)], n=0); tube([(.30, .915, zf - .03), (.30, .80, zf - .036), (.285, .60, zf - .036), (.26, .50, zf - .040), (.24, .36, zf - .14)], .007, M('metal', '#b0703c'), seg=5, res=1); nut((.293, .70, zf - .036), (0, 1, 0), .012, M('metal', '#b39a4e'), 1.3)
    # the half wall behind the driver: boards in cream, a rail and a net above, hooks with a whisk and a cloth
    za = .362; n = 6
    for i in range(n): a, e = lerp(.130, .835, i / n), lerp(.130, .835, (i + 1) / n); sheet(lambda u, v: [lerp(a + .002, e - .002, u), lerp(.43, 1.075, v), za + .008], [0, .06, .94, 1], [0, .01, .99, 1], (0, 0, 1), M('matte', shade(CREAM_, .92 + .08 * rnd(i, 7))), r=.004, deep=.006); sheet(lambda u, v: [lerp(a + .002, e - .002, u), lerp(.43, 1.075, v), za - .008], [0, .06, .94, 1], [0, .01, .99, 1], (0, 0, -1), M('wood', shade('#c79a5e', .88 + .18 * rnd(i, 4))), r=.004, deep=.006)
    sweep([(x, 1.088, za) for x in (.120, .845)], round_rect(.030, .040, .008, 2), WD, out=(0, 1, 0)); tube([(.125, .42, za), (.125, 1.30, za), (.170, 1.375, za), (.78, 1.375, za), (.835, 1.31, za), (.835, .42, za)], .0135, CR, seg=8, res=6); [rod((x, 1.10, za), (x, 1.375, za), .0055, CR, 5) for x in span(.215, .745, 5)]
    x = .30; tube([(x, 1.090, za - .024), (x, 1.082, za - .046), (x, 1.060, za - .050), (x, 1.050, za - .034)], .0035, CR, seg=5, res=1); rod((x, 1.052, za - .044), (x, .950, za - .050), .0055, WD, 6); [tube([(x, .950, za - .050), (x + .022 * cos(q), .915, za - .050 + .022 * sin(q)), (x + .026 * cos(q), .875, za - .050 + .026 * sin(q)), (x, .840, za - .050)], .0013, CR, seg=3, res=2) for q in span(0, TAU, 7)[:-1]]
    sheet(lambda u, v: [lerp(.47, .69, u), lerp(.78, 1.108, v), za - .026 - .010 * abs(sin(u * 4 * PI)) * (1 - v)], span(0, 1, 13), [0, .5, 1], (0, 0, -1), M('plaid', '#b0392c'), r=.002, deep=.004, hem=False); skin(lambda u, v: [lerp(.47, .69, u), 1.108 + .002, lerp(za - .028, za + .024, v)], 1, 1, (0, 1, 0), M('plaid', '#b0392c'))
    s.quiet = False


def load_(s, W_):
    """the room behind: a floor of boards with bright rails and rings, ribbed tin walls, battens, shelves with loaves"""
    c = s.c; TIN = M('matte', MINT); T2 = M('matte', shade(MINT, .86)); WD = M('wood', '#c79a5e'); AL = M('metal', '#c3c3bb'); CR = M('metal', CHROME); xi = c['track'] / 2 - .2; az, ay, ar = s.arches[1]; dz = math.sqrt(ar * ar - (.42 - ay) ** 2) + .006; n = 9; bw = 1.60 / n; PF = M('part', '#3f3732'); d0 = s.doors['L'][0]; dB = s.doors['R'][1]
    cut_ = [-2.40, az - dz - .02, az + dz + .02, .40]
    for i, (a, b) in enumerate(zip(cut_, cut_[1:])): w = xi if i == 1 else .89; skin(lambda u, v: [(1 - 2 * u) * w, .4150, lerp(a, b, v)], 1, 1, (0, 1, 0), M('matte', '#2a241c')); skin(lambda u, v: [(1 - 2 * u) * w, s.floor - .022, lerp(a, b, v)], 2, 1, (0, -1, 0), PF)
    for i in range(n):
        x = -.80 + (i + .5) * bw; m = M('matte', shade('#b08a5a', .82 + .30 * rnd(i, 1)))
        for a, b in (((-2.36, .40),) if abs(x) + bw / 2 <= xi + .01 else ((-2.36, az - dz), (az + dz, .40))): skin(lambda u, v: [x + (.5 - u) * (bw - .007), .42, lerp(a, b, v)], 1, 1, (0, 1, 0), m)
        if abs(x) - bw / 2 < xi < abs(x) + bw / 2 - .01: k = math.copysign(1, x); e0, e1 = k * (abs(x) - bw / 2 + .003), k * (xi - .008); skin(lambda u, v: [lerp(e0, e1, u), .42, lerp(az - dz, az + dz, v)], 1, 1, (0, 1, 0), m)      # a narrow one beside the wheel box
    sheet(lambda u, v: [(1 - 2 * u) * .81, .335 + v * .076, .404], 1, 1, (0, 0, 1), AL, r=.003, deep=.02); sheet(lambda u, v: [(1 - 2 * u) * .82, .4235, lerp(.340, .410, v)], [0, .01, .99, 1], [0, .1, .9, 1], (0, 1, 0), AL, r=.002, deep=.006)
    LOW = lambda z: max(.42, ay + math.sqrt(max(0, (ar + .02) ** 2 - (z - az) ** 2)) if abs(z - az) < ar + .02 else .42)
    def wall_(n_):
        a, b = -2.37, (.385 if n_ == 'L' else dB['z0'] - .02); k = max(4, round((b - a) / .150)); us = sorted({0, 1, *[clamp((i + q) / k) for i in range(k) for q in (.12, .24, .76, .88)]}); rib = lambda u: (lambda q: smooth(.12, .24, q) * (1 - smooth(.76, .88, q)))((u * k) % 1); X = lambda z, y: s.hw(z, y) - .050
        skin(lambda u, v: (lambda z: (lambda y: [X(z, y) - .012 * rib(u), y, z])(lerp(LOW(z), 1.115, v)))(lerp(a, b, u)), us, 1, (-1, 0, 0), M('metal', '#aeb4ad')); sweep([(X(z, 1.125) + .002, 1.125, z) for z in (a, b)], round_rect(.040, .040, .008, 1), WD); skin(lambda u, v: (lambda z, y: [W_(z, y) - .030, y, z])(lerp(a, b, u), lerp(1.14, s.yg, v)), 3, 1, (-1, 0, 0), TIN)
        zs = (-2.34, -1.72, -1.06, -.42) if n_ == 'L' else (-2.34, -1.72)
        for z in zs: sweep([(W_(z, y) - .044, y, z) for y in (1.145, s.yg)], [(.016, -.034), (-.014, -.022), (-.018, -.016), (-.018, .016), (-.014, .022), (.016, .034)], T2, sharp=30)
        for y in (1.300, 1.960): sweep([(W_(z, y) - .070, y, z) for z in (a, b)], [(-.008, -.034), (.008, -.034), (.008, .034), (-.008, .034)], WD, sharp=30); [dot((W_(z, y) - .078, y, z), (-1, 0, 0), .008, M('metal', STEEL)) for z in zs]
        # a shelf of slats with a bright edge, on bent brackets; what the baker carries
        e = -.96 if n_ == 'L' else -1.18; y = 1.640; x1 = lambda z: W_(z, y) - .062; [sweep([(x1(z) - .022 - i * .050, y, z) for z in (-2.34, e)], [(-.007, -.019), (.007, -.019), (.007, .019), (-.007, .019)], WD, out=(0, 1, 0), sharp=30) for i in range(4)]; rod((x1(-2.3) - .200, y + .034, -2.33), (x1(e) - .200, y + .034, e), .0065, CR, 6)
        for z in (-2.30, -1.72, e - .03): tube([(x1(z) - .200, y + .034, z), (x1(z) - .200, y - .012, z), (x1(z) - .10, y - .016, z), (x1(z), y - .016, z), (x1(z), y - .13, z)], .0065, CR, seg=5, res=1, smooth_=False); rod((x1(z), y - .125, z), (x1(z) - .165, y - .016, z), .0055, CR, 5)
        BRD = M('matte', crust); q = [(-2.15, .28, .125, .10, 3), (-1.88, .15, .14, .10, 0), (-1.60, .30, .11, .085, 4), (-1.36, .13, .14, .09, 0), (-1.13, .24, .12, .10, 3)] if n_ == 'L' else [(-2.13, .32, .11, .085, 4), (-1.83, .15, .15, .10, 0), (-1.52, .30, .12, .095, 3)]
        for z, L, w, h, cu in q: loaf((x1(z) - .105, y + .008, z), L, w, h, BRD, 'z', cu, 14 if cu else 8, 6, M('matte', '#ecca8d') if cu else None)
        for z in (-2.05, -1.40) if n_ == 'R' else (-2.05, -.72, -.10): ring(.022, .0040, (W_(z, 1.30) - .086, 1.285, z), CR, 'x', seg=10, n=3); box((.012, .040, .040), (W_(z, 1.30) - .079, 1.306, z), CR, r=0)
    # a string of little flags on the bare side, a print in a frame under it
    F_ = lambda t: v3([W_(-.3, 2.05) - .088, 2.085 - .10 * 4 * t * (1 - t) * .55, lerp(.33, -.93, t)]); _tube([F_(t) for t in span(0, 1, 8)], .0022, M('cloth', '#e6dcc0'), seg=4, res=1)
    for i in range(9): a, b = F_((i + .12) / 9), F_((i + .88) / 9); m = v3((a + b) / 2) - v3([0, .125, 0]); [fan([a + v3([o, 0, 0]), b + v3([o, 0, 0]), m + v3([o, 0, 0])], M('matte', (RED_, '#efe5c9', BLUE)[i % 3]), (k, 0, 0)) for k, o in ((-1, -.0005), (1, .0005))]
    zp, yp, w, h = -.02, 1.690, .34, .44; P = lambda x, y, o=0.: v3([W_(zp, yp + y) - .034 - o, yp + y, zp + x]); skin(lambda u, v: P((u - .5) * w, (v - .5) * h, .004), 2, 2, (-1, 0, 0), M('matte', '#efe5c9')); sweep([P(p, q, .002) for p, q in round_rect(w, h, .008, 1)], [(-.004, -.014), (.012, -.012), (.014, 0), (.010, .012), (-.004, .014)], M('matte', '#a8743c'), out=(-1, 0, 0), closed=True, sharp=50); [wheat(lambda x, y, g=g: P(x * cos(g) - y * sin(g), -.110 + x * sin(g) + y * cos(g), .0050), .25, M('matte', '#b98232'), (-.4, 0, 0), 5) for g in (-.40, 0, .40)]; letters('GOOD', .040, .0075, (0, 0, 0), M('matte', RED_), .001, (-1, 0, 0), gap=.012, put=lambda x, y: P(x, y + .165, .0045)); letters('CRUMBS', .036, .0068, (0, 0, 0), M('matte', RED_), .001, (-1, 0, 0), gap=.010, put=lambda x, y: P(x, y - .170, .0045))
    wall_('L')
    with right(): wall_('R')
    with half():
        P = lambda t, o=0.: (max(.42, ay + sin(t) * (ar + o)), az + cos(t) * (ar + o)); T = span(math.asin((.42 - ay) / ar), PI - math.asin((.42 - ay) / ar), 13); skin(lambda u, v: (lambda p: [xi - .010, lerp(.42, p[0], v), p[1]])(P(T[0] + u * (T[-1] - T[0]), .017)), 12, 1, (-1, 0, 0), T2); skin(lambda u, v: (lambda p: [lerp(xi - .010, .90, v), p[0], p[1]])(P(T[0] + u * (T[-1] - T[0]), .017)), 12, 1, lambda p: (0, p[1] - ay, p[2] - az), T2)
        [skin(lambda u, v: [lerp(.80, .895, u), .4205, lerp(a, b, v)], 1, 1, (0, 1, 0), AL) for a, b in ((-2.37, az - dz), (az + dz, .40))]; sweep([(xi - .012, *P(t, .015)) for t in T[::2]], [(-.003, -.006), (.005, 0), (-.003, .006)], AL, out=lambda i, p: (-.5, p[1] - ay, p[2] - az))
        for a, b in ((-2.32, -2.0), (-1.10, .33)): sweep([(.700, .4245, a), (.700, .4245, b)], [(-.002, -.018), (.005, -.016), (.005, .016), (-.002, .018)], AL, out=(0, 1, 0), sharp=30); [ring(.020, .004, (.700, .428, z), CR, seg=10, n=3) for z in ((a + b) / 2, b - .08)]


def seats_(s):
    """a kitchen chair for each: turned posts and a bent rail of ash with bright pegs, checked cushions edged with duck-egg hide and tied on with ribbons, a roll for the neck"""
    x0, y0, z0 = s.S['seatL']['at']; w, h, d = s.S['seatL']['size']; B = y0 - h / 2; HI = M('leather', BLUE); GI = M('plaid', '#b0392c'); WE = M('plastic', '#f1e7c9'); CR = M('metal', CHROME); WD = M('plastic', '#a8743c'); W = w * .84; HB = h * .56; T = tilt((x0, B + h * .315, z0 - d * .27), 10)
    with at('seatL'):
        a = Pillow(T, W, HB, [(0, .044), (.13, .066), (.27, .050), (.40, .042), (HB, .030)], HI, r=.110, r0=.035, taper=.012, roll=.036, bulge=.012, base=-.022, zones=[(-1, -.74, HI), (-.74, .74, GI), (.74, 1, HI)], tufts=[(-.085, HB * .30), (.085, HB * .30), (-.085, HB * .66), (.085, HB * .66)], welt=WE, rows=7, wing=(.022, .60), welt2=False)
        yc = B + h * .262; c = Pillow(lie((x0, yc, z0 - d * .30), 4), W, d * .82, [(0, .034), (.12, .046), (.28, .052), (d * .82, .028)], HI, r=.070, r0=.035, roll=.032, front=.050, bulge=.016, base=-.020, zones=[(-1, -.74, HI), (-.74, .74, GI), (.74, 1, HI)], tufts=[(-.085, .13), (.085, .13), (-.085, .29), (.085, .29)], welt=WE, rows=7, wing=(.012, .62), welt2=False)
        # the chair of ash: a seat board, turned posts, a bent rail, sticks behind the back
        bd = lie((x0, yc - .017, z0 - d * .33), 4); sheet(lambda u, v: bd((u - .5) * w * .94, v * d * .90, 0), [0, .03, .5, .97, 1], [0, .04, .5, .96, 1], (0, 1, 0), WD, r=.008, deep=.022, back=M('matte', '#8a6238')); px = w * .475
        for k in (1, -1): P = lambda hh, o=-.030: T(k * px, hh, o); _tube([P(q) for q in (-.115, -.06, -.03, 0, .10, .20, .24, .27, .32, .42, HB + .005, HB + .030)], .0165, WD, seg=8, res=1, radii=[1, 1, .72, 1.12, 1.0, .80, 1.25, .80, 1.05, .92, .80, .70]); ball(.021, P(HB + .044), WD, seg=8); [lathe([(.020, -.004), (.021, 0), (.020, .004)], P(q), CR, rot=(-10, 0, 0), seg=10) for q in (.225, HB - .02)]
        rl = lambda q: v3(T(q * px, HB - .010 + .050 * (1 - q * q), -.034 - .040 * (1 - q * q))); sweep([rl(q) for q in span(-1, 1, 10)], [(-.010, -.034), (.008, -.034), (.012, -.026), (.012, .026), (.008, .034), (-.010, .034)], WD, out=(0, 0, -1), sharp=50); [rod(T(x, -.03, -.038), rl(x / px) - v3([0, .030, 0]), .0070, WD, 6) for x in span(-.16, .16, 4)]
        wheat(lambda x, y: rl(0) + v3([x, y - .024, -.0135]), .050, CR, (0, 0, -.6), 3); n0 = T(0, HB + .075, -.006); lathe([(.001, -.135), (.030, -.130), (.043, -.110), (.046, -.05), (.046, .05), (.043, .110), (.030, .130), (.001, .135)], n0, GI, 'x', seg=14, smooth_=80); [lathe([(.0445, -.006), (.0475, 0), (.0445, .006)], v3(n0) + v3([k * .098, 0, 0]), HI, 'x', seg=14) for k in (1, -1)]; [strap([v3(n0) + v3([k * .072, -.042, .012]), v3(n0) + v3([k * .072, -.060, -.020]), rl(k * .3) + v3([0, .020, 0])], .022, .004, HI, (0, .3, 1)) for k in (1, -1)]
        [sweep([T(k * (px - .008), hh, -.028) for k in (1, -1)], [(-.008, -.024), (.009, -.024), (.009, .024), (-.008, .024)], WD, out=(0, 0, 1), sharp=30) for hh in (.13, .36)]      # two slats the back leans on
        for k in (1, -1):
            for hh in (.055, HB - .070): p = v3(T(k * (px - .004), hh, .000)); [_tube([p, p + v3([k * .006, q * .020, .014]), p + v3([k * .010, q * .030, .002]), p], .0032, GI, seg=4, res=1) for q in (1, -1)]; [_tube([p, p + v3([k * .012, -.020, .006]), p + v3([k * .010, -.050, .000 + q])], .0028, GI, seg=4, res=1) for q in (.010, -.008)]
        # legs, a runner, the lever; the belt on the cushion
        for k in (1, -1): [_tube([bd(k * w * .38, q, -.020), v3(bd(k * w * .40, q, 0)) * v3([1, 0, 1]) + v3([0, (B + yc) / 2 - .01, 0]), v3(bd(k * w * .41, q, 0)) * v3([1, 0, 1]) + v3([0, B + .012, 0])], .014, WD, seg=7, res=1, radii=[.8, 1.25, .8]) for q in (.06, d * .80)]; box((.036, .018, d * .86), (x0 + k * w * .41, B + .010, z0 + .02), CR, r=0); rod((x0 + k * w * .40, (B + yc) / 2 - .03, z0 - d * .24), (x0 + k * w * .40, (B + yc) / 2 - .03, z0 + d * .43), .0075, WD, 6)
        rod((x0 - w * .40, (B + yc) / 2 - .03, z0 + d * .10), (x0 + w * .40, (B + yc) / 2 - .03, z0 + d * .10), .0075, WD, 6); BE = M('cloth', '#40666a'); pts = [v3(c.P(-.42, q)) + v3([0, .0035, 0]) for q in (.045, .10, .17, .235)]; strap(pts, .044, .003, BE, (0, 1, 0)); p = v3(c.P(-.42, .258)); box((.052, .009, .050), p + v3([0, .0075, 0]), CR, (-4, 0, 0), r=.003); box((.030, .004, .018), p + v3([0, .0130, .004]), M('plastic', RED_), (-4, 0, 0), r=0)


def card_(s, slot, inn, d):
    """the lining of a door: rolls of duck-egg hide under a cap of ash, a checked field in a bright frame, a basket of wire with a long loaf in it, ribbed rubber below"""
    a, e = d['z0'] + .040, d['z1'] - .040; HI = M('leather', BLUE); GI = M('plaid', '#b0392c'); WD = M('wood', ASH); CR = M('metal', CHROME); RB = M('rubber', '#26302f'); s.quiet = True; zA = lambda u: lerp(a, e, u); L = [0, .02, .5, .98, 1]
    with at(slot):
        sheet(lambda u, v: [inn(zA(u), y := lerp(1.080, 1.130, v), .056 + .012 * sin(v * PI) ** .6), y, zA(u)], L, [0, .06, .3, .7, .94, 1], (-1, 0, 0), WD, r=.004, deep=.010)
        ya, yb = .845, 1.068; n = round((e - a) / .075); us = sorted({0, 1, *[(i + q) / n for i in range(n) for q in (0, .12, .5, .88)]}); sheet(lambda u, v: [inn(zA(u), y := lerp(ya, yb, v), .054 + .014 * abs(sin(u * n * PI)) ** .5 * min(1, 8 * v, 8 * (1 - v)) ** .5), y, zA(u)], us, [0, .07, .5, .93, 1], (-1, 0, 0), HI, r=.003, deep=.008)
        ym0, ym1 = .555, .825; sheet(lambda u, v: [inn(zA(u), y := lerp(ym0, ym1, v), .056), y, zA(u)], [0, .01, .5, .99, 1], [0, .04, .96, 1], (-1, 0, 0), GI, r=.004, deep=.008); [sweep([(inn(z, y, .0610), y, z) for z in span(a, e, 3)], HALF(.0075, .0050), CR, out=(-1, 0, 0)) for y in (.835, .545)]
        yl = s.sill + .030; k = 5; ry = sorted({0, 1, *[(i + q) / k for i in range(k) for q in (.1, .3, .7, .9)]}); sheet(lambda u, v: (lambda z: (lambda y: [inn(z, y, .0545 + .005 * (abs((v * k) % 1 - .5) < .25)), y, z])(lerp(max(yl, s.under(z) + .035), .535, v)))(zA(u)), [0, .01, .3, .6, .8, .99, 1], ry, (-1, 0, 0), RB, r=.003, deep=.006)
        front = slot == 'doorL'; zm = (a + e) / 2
        # an arm of ash with a pad
        z0, z1 = (.62, .98) if front else (zm - .22, zm + .22); y = .862; P = lambda z, o, dy=0.: (inn(z, y, .060) - o, y + dy, z); sweep([P(z0, -.004), P(z0 + .012, .030), P(z0 + .05, .046), P(z1 - .05, .046), P(z1 - .012, .030), P(z1, -.004)], round_rect(.030, .028, .009, 2), WD, out=(0, 1, 0)); pad((.050, .022, (z1 - z0) - .10), P((z0 + z1) / 2, .040, .024), HI, r=.45, n=2)
        # the wire basket and its loaf
        q0, q1 = (1.02, 1.375) if front else (zm - .30, zm + .30); y0, y1 = .600, .745; bx = lambda z, y, o: (inn(z, y, .060) - o, y, z); O = lambda t: .070 * (1 - abs(2 * t - 1) ** 8)
        for y_, k_ in ((y0, .72), (lerp(y0, y1, .5), .88), (y1, 1.0)): _tube([bx(lerp(q0, q1, t), y_, O(t) * k_) for t in (0, .02, .06, .5, .94, .98, 1)], .0034 if y_ == y1 else .0022, CR, seg=5, res=1)
        for t in span(.06, .94, 8): _tube([bx(lerp(q0, q1, t), y1, O(t)), bx(lerp(q0, q1, t), y0, O(t) * .72), bx(lerp(q0, q1, t), y0, 0)], .0020, CR, seg=4, res=1, smooth_=False)
        g0, g1 = v3(bx(q0 + .02, y0 + .045, .036)), v3(bx(q1 - .01, y0 + .120, .036)); _tube([lerp(g0, g1, t) for t in (0, .04, .15, .3, .45, .6, .75, .9, .97, 1)], .029, M('matte', crust), seg=8, res=1, radii=[.15, .60, .95, 1.05, .95, 1.05, .95, 1.0, .60, .15])
        # the voice of the radio behind a round cloth with bright rings; a red lamp in the edge
        if front: sz, sy = .665, .690; sx = inn(sz, sy, .060); lathe([(.078, -.004), (.080, .004), (.074, .009), (.068, .004)], (sx, sy, sz), CR, rot=(0, 0, 90), seg=20, smooth_=50); lathe([(.070, .003), (.001, .0035)], (sx, sy, sz), M('cloth', '#d9cda6'), rot=(0, 0, 90), seg=18); [ring(r, .0028, (sx - .005, sy, sz), CR, 'x', seg=16, n=3) for r in (.022, .046)]
        zr_ = a + .010; box((.006, .034, .016), (inn(zr_, .46, .0625), .46, zr_), M('plastic', RED_), r=0)
    zp = .800 if front else e - .20; pull(s, slot, inn(zp, .985, .072), .985, zp, CR); s.quiet = False; winder_plate(s, slot, inn, .070, CR)


if __name__ == '__main__': run()
