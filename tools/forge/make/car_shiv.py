import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *


def lidz(s, which, **k):
    """lid() of car.py takes the bonnet for the front one. Here it is the lid over the engine, behind: ask for the other one and rename it"""
    o = 'trunk' if which == 'hood' else 'hood'; S = s.S; s.S = {**S, o: S[which]}; keep = {q: BINS.pop(q) for q in list(BINS) if q[0] == o}; f = lid(s, o, **k); s.S = S
    for q in [q for q in BINS if q[0] == o]: BINS[(which, which if q[1] == o else q[1], *q[2:])] = BINS.pop(q)
    BINS.update(keep); return f


def lining(s, liner='#2f2b33'):
    """the inner side of the roof over the doors, which roofpanel() leaves open"""
    with half(): skin(lambda u, v: v3(s.roof(lerp(1, .90, v), lerp(.005, .995, u))) - v3([.007, .001 + .010 * v, 0]), 12, [0, .02, .06, .15, .3, .5, .75, 1], (-1, -.6, 0), M('matte', shade(liner, .9)))
    with half(): za = s.zA(s.yg + .012); zz = s.zR(s.yg) + .02; sweep([(s.up(z, s.yg) - .024 - o, s.yg + .010 - d, z) for z, o, d in ((za + .012, 0, .008), (za - .030, 0, .004), (za - .10, .002, 0), (lerp(za, zz, .5), .002, 0), (zz, .002, 0))], round_rect(.044, .038, .012, 2), PAINT())      # the rail over the doors, from post to post


@car
def shiv():
    """a doorstop on wheels, about 1974: one folded sheet, crests over the front wheels, a black band across nose and tail, slats over the engine between two flying buttresses"""
    box_ = dict(topF=[[.82, .668], [1.30, .622], [1.83, .530]], nose=[[0, 1], [.050, .93], [.105, .80], [.165, .52], [.125, .22], [.05, 0]])
    s = Form('shiv', corner=.045, round=.5, flare=0, roll=3.2, drop=.035, swage=[(.435, .016, .20)], gutter=.108, roofE=.50, roofP=5, roofQ=2.4, roofR=.0, bowR=.012, bowF=.035, bowG=.045, arch=.045, nm=1.35, **box_)
    c = s.c; H = s.H; d = s.doors['L'][0]; fa, ra = s.arches; BLK = M('matte', '#1b191d'); PL = M('plastic', '#211e25')
    # the crest over the front wheel: the wing rises there, and comes down again to the lid. A soft hump in the middle hides the radiator
    B = lambda z: .092 * max(0., cos(clamp(abs(z - fa[0]) / .47) * PI / 2)) ** 1.1; ys0, ed0, top0 = s.ys, s.edge, s.top; s.ys = lambda z: ys0(z) + B(z); hump = lambda x, z: .060 * smooth(1.15, 1.70, z) * (1 - smooth(.33, .47, abs(x)))
    def edge(z, a): x, y = Form.edge(s, z, a); return x, y - B(z) * smooth(.30, 1., a)
    def top(x, z):
        h = s.hx(z)
        if abs(x) <= h: return top0(x, z) + hump(x, z)
        w = max(s.xt(z) - h, .01); a = clamp((abs(x) - h) / w); return max(ys0(z), top0(x, z) - B(z) * smooth(.75, 0., a) * .9)
    s.edge, s.top = edge, top
    wide = lambda z, y, a: .062 * max(0., 1 - max(0., math.hypot(z - a[0], max(0, y - a[1])) - a[2]) / .11) ** 1.5 * (1 if math.hypot(z - a[0], max(0, y - a[1])) > a[2] - .02 else 0)      # the wings swell over the fat tyres
    s.more = lambda z, y: max(wide(z, y, fa), wide(z, y, ra))

    ends(s); roofpanel(s, liner='#2f2b33', gutter=False); lining(s); underside(s); screen(s, 'windscreen', belly=.006, chrome=False); wipers(s, 1, col='#26242a')
    # the engine wall and the small upright rear window over it
    yw = .875; wall = lambda q, y, o=0.: [q * (s.up(s.zd, max(y, s.belt)) - .006), y, s.zR(y) - .010 * (1 - q * q) - o]; sheet(lambda u, v: wall(1 - 2 * u, lerp(.765, yw + .006, v)), 6, 2, (0, 0, -1), PAINT(), deep=.02, back=M('plastic', s.trim)); lo_, hi, dr = edges(s, 'rearwindow'); screen(s, 'rearwindow', lambda q: v3(wall(q * .90, yw + .010, -.006)), lambda q: v3(hi(q * .96)), dr, belly=.0, chrome=False)
    cabin(s, carpet='#201d22', dashY=.70)
    def house(a, xi):                                                   # wheel house that stays under the lid
        az, ay, r = a; Y = lambda x, t: min(ay + sin(t) * r, s.top(x, az + cos(t) * r) - .022); xo = lambda t: s.hw(az + cos(t) * r, ay + sin(t) * r) - .010; base = max(0, s.clear - .02); Q = lambda u, v: (lambda x: [x, max(base, Y(x, u * PI)), az + cos(u * PI) * r])(lerp(xi, xo(u * PI), v))
        skin(Q, 20, 6, lambda p: (0, ay - p[1], az - p[2]), M('matte', '#2a2628')); skin(lambda u, v: (lambda p: [p[0], p[1] + .005, p[2]])(Q(u, v)), 20, 6, lambda p: (0, p[1] - ay, p[2] - az), M('matte', PRIMER))
        for e, m in ((1, '#2a2628'), (-1, PRIMER)): skin(lambda u, v, e=e: [xi - .002 * (1 - e), lerp(base, max(base, Y(xi, u * PI)), v), az + cos(u * PI) * r], 20, 1, (e, 0, 0), M('matte', m))
        T = span(math.asin(clamp((s.sill - ay) / r, -1, 1)), PI - math.asin(clamp((s.sill - ay) / r, -1, 1)), 26); sweep([(s.hw(az + cos(t) * r, ay + sin(t) * r) - .002, ay + sin(t) * r, az + cos(t) * r) for t in T], [(.012 * x, .013 * y) for x, y in ((-.7, -.9), (.5, -.9), (.8, -.4), (.8, .3), (.4, .8), (-.7, 1.))], PAINT(), sharp=60)
    with half():
        flank(s, 'fenderL', d['z1'], s.zf, step=.10); flank(s, 'quarterL', s.zr, d['z0'], step=.12); house(fa, .60); house(ra, .60); rocker(s, ra[0] + ra[2] - .03, fa[0] - fa[2] + .03); pillarA(s, w=.044, d=.070)
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .032, w=.05); post(s, lambda y: s.zR(y) - .004, lambda y: max(d['z0'] - .004, s.zR(y) + .085), s.ft(d['z0']) - .03, s.yg + .004)
        # flying buttress: from the edge of the roof down to the tail
        yt = lambda z: lerp(s.ft(z) + .012, s.yg + .012, smooth(-1.70, -.50, z) ** .85); z0, z1 = -1.62, -.505; xo = lambda z, y: s.up(z, max(y, s.belt)); xi = lambda z: min(.728, xo(z, yt(z)) - .030) if z < -.68 else lerp(.728, xo(z, yt(z)) - .032, smooth(-.68, -.56, z)); us = span(0, 1, 10)
        sheet(lambda u, v: (lambda z: (lambda y: [xo(z, y), y, z])(lerp(ys0(z) - .004, yt(z), v)))(lerp(z1, z0, u)), us, [0, .3, .7, 1], (1, .1, 0), PAINT(), r=.006, deep=.010); skin(lambda u, v: (lambda z: [xi(z), lerp(s.ft(z) - .01, yt(z) - .001, v), z])(lerp(z1, z0, u)), us, 2, (-1, 0, 0), PAINT()); sheet(lambda u, v: (lambda z: [lerp(xo(z, yt(z)) - .001, xi(z) - .001, v), yt(z) + .0015, z])(lerp(z1, z0, u)), us, 1, (0, 1, 0), PAINT(), r=.004, deep=.008)
        # air for the engine: four slanted slots behind the door, black frame round them
        for i in range(4):
            zz = -.500 - i * .078; f = lambda u, v, o=0., zz=zz: (lambda y: (lambda z: [s.hw(z, y) + o, y, z])(zz - .046 * u - (y - .55) * .28))(lerp(.535, .690, v)); skin(lambda u, v: f(u, v, .0015), 1, 3, (1, 0, 0), M('matte', '#0b0a0c')); L = [f(a, b, .001) for a, b in ((0, 0), (0, .5), (0, 1), (1, 1), (1, .5), (1, 0))]; sweep(L, [(-.004, -.0045), (.005, -.0035), (.006, .0015), (-.004, .0045)], PL, closed=True, sharp=60)
            sheet(lambda u, v, zz=zz: (lambda p: [p[0] - .001 + .016 * (1 - v), p[1], p[2]])(f(.05 + .60 * v, u * .94 + .03)), 3, 1, (1, 0, .4), PAINT(), r=.0015, deep=.003)
        # the crease: a thin black rubber along the fold, over wings and doors
        for a, b in ((d['z1'] + .008, fa[0] - .40), (ra[0] + .40, d['z0'] - .008)): sweep([(s.hw(z, .435) + .002, .435, z) for z in span(min(a, b), max(a, b), 4)], [(-.005, -.014), (.006, -.011), (.009, 0), (.006, .011), (-.005, .014)], PL, sharp=60)
        # side lamps in the wings
        z = 1.735; y = .43; pad((.012, .030, .075), (s.hw(z, y) + .002, y, z), M('plastic', '#c98a34'), (0, 8, 0), r=.25); z = -1.72; pad((.012, .030, .075), (s.hw(z, y) + .002, y, z), M('plastic', '#8a2a20'), (0, -8, 0), r=.25)
        # a black sill with a step in it
        sweep([(s.hw(z, s.sill) + .004, s.sill + .010, z) for z in span(ra[0] + ra[2] + .02, fa[0] - fa[2] - .02, 6)], [(-.02, -.045), (.014, -.045), (.024, -.030), (.012, .014), (-.02, .022)], PL, sharp=50)
        # frames the lamps sit in
        x, y, z = s.S['lampL']['at']; sweep([(x + a, y + b, z - .055) for a, b in round_rect(.226, .118, .018, 3)], [(-.004, -.10), (.008, -.10), (.008, .056), (.004, .062), (-.004, .062)], PL, out=lambda i, p: (p[0] - x, p[1] - y, 0), closed=True, sharp=50); skin(lambda u, v: [x + (u - .5) * .22, y + (v - .5) * .112, z - .066], 1, 1, (0, 0, 1), BLK)
        # wing: two feet on the shoulders
        zz = -1.80; sweep([(.775, .770, -1.775), (.775, .850, -1.850)], round_rect(.018, .090, .007, 2), PL, out=(1, 0, 0))
    N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); T = lambda x, y, o=0.: v3(s.on('tail', x, y)) - v3([0, 0, o])
    # black band across the nose with air slots under it, small badge
    sheet(lambda u, v: N(lerp(-.565, .565, u), lerp(.395, .492, v), .007), 14, [0, .3, .7, 1], (0, 0, 1), PL, r=.004, deep=.012)
    for i in range(3): sweep([N(x, .418 + i * .0255, .009) for x in span(-.545, .545, 12)], round_rect(.010, .008, .003, 1), M('plastic', '#37333c'), out=(0, 0, 1))
    sheet(lambda u, v: N(lerp(-.40, .40, u), lerp(.250, .335, v), .003), 10, 2, (0, 0, 1), M('matte', '#0c0b0c'), r=.003, deep=.006); sweep([N(a, .2925 + b, .004) for a, b in round_rect(.81, .095, .02, 3)], [(-.006, -.006), (.005, -.006), (.010, 0), (.005, .006), (-.006, .006)], PL, out=(0, 0, 1), closed=True, sharp=60)
    for i in range(3): sweep([N(x, .272 + i * .021, .006) for x in span(-.39, .39, 8)], round_rect(.010, .006, .002, 1), M('plastic', '#4a4551'), out=(0, 0, 1))
    pad((.030, .042, .008), tuple(N(0, .535, .004)), M('metal', CHROME), (-24, 0, 0), r=.45, n=2)
    # tail: a black panel full of slots, the lamps lie in it like two slits
    sheet(lambda u, v: T(lerp(.800, -.800, u), lerp(.445, .748, v), .005), 14, [0, .1, .35, .65, .9, 1], (0, 0, -1), PL, r=.005, deep=.012)
    for i in range(5):
        y = .478 + i * .038; sheet(lambda u, v: T(lerp(.775, -.775, u), y + v * .022, .010 + .020 * (1 - v)), 14, 1, (0, .5, -1), PAINT(name='tail'), r=.003, deep=.010)
    for k in (1, -1):
        for n, a, b, col, dead in (('tail', .47, .775, '#ff3b26', '#7c211b'), ('stop', .30, .465, '#ff7a5a', '#8a2a20')):
            P = lambda u, v, o: T(k * lerp(a, b, u), lerp(.682, .732, v), o + .010 * math.sin(v * PI)); sheet(lambda u, v: P(u, v, .012), 5, 4, (0, 0, -1), M('plastic', dead), r=.004, deep=.014); skin(lambda u, v: P(lerp(.03, .97, u), lerp(.12, .88, v), .0145), 5, 4, (0, 0, -1), M('glow', col, 'glow:' + n))
            for i in range(1, 5): sweep([P(i / 5, v, .012) for v in (.05, .35, .65, .95)], round_rect(.004, .004, .001, 1), PL, out=(0, 0, -1))
    number_plate(s, 'SHIV', y=.385, w=.28)
    # the wing itself: thin, hollow below, its ends folded up. The lid passes in front of it
    W = lambda q, v: [q * .855, .862 + .018 * (1 - q * q) + .010 * v, lerp(-1.845, -2.005, v)]; sheet(lambda u, v: W(1 - 2 * u, v), [0, .02, .2, .5, .8, .98, 1], [0, .3, .8, 1], (0, 1, 0), PAINT(), r=.006, deep=.018, back=BLK)
    for k in (1, -1): box((.010, .060, .165), (k * .857, .875, -1.925), PL, r=.004, seg=2)
    # the boot in front, and two struts over the engine
    skin(lambda u, v: [(1 - 2 * u) * .585, .225, lerp(.90, 1.74, v)], 2, 3, (0, 1, 0), M('matte', '#322d34')); skin(lambda u, v: [(1 - 2 * u) * .585, .212, lerp(.90, 1.74, v)], 2, 2, (0, -1, 0), M('part', '#2b272b'))

    door(s, 'doorL', handle='flap', chrome=False)
    with at('doorL'): sweep([(s.hw(z, .435) + .002, .435, z) for z in s.cols(d['z0'] + .012, d['z1'] - .012, .2)], [(-.005, -.014), (.006, -.011), (.009, 0), (.006, .011), (-.005, .014)], PL, sharp=60)
    lidz(s, 'trunk', liner='#6d6470', crease=lambda q, w: -.005 * math.exp(-((abs(q) - .72) / .035) ** 2))
    lidz(s, 'hood', liner='#6d6470')
    with at('hood', 'hood'):                                            # six slats like those of a blind, dark under them
        zs = [-.80 - i * .150 for i in range(6)]; ww = lambda z: s.hx(z) - .115
        for z in zs: sheet(lambda u, v: (lambda x, zz: [x, s.top(x, zz) + .004 + .040 * v ** .8, zz])((2 * u - 1) * ww(z), z - .118 * v), [0, .015, .2, .5, .8, .985, 1], [0, .4, 1], (0, 1, .3), PAINT(), r=.004, deep=.009, back=BLK)
    with at('hood'):
        for z in zs: skin(lambda u, v: (lambda x, zz: [x, s.top(x, zz) + .0035, zz])((2 * u - 1) * (ww(z) - .006), z - .030 - .108 * v), 6, 1, (0, 1, 0), M('matte', '#0b0a0c'))
        with half(): [sheet(lambda u, v, z=z: [ww(z) - .004, s.top(ww(z), z - .118 * u) + .002 + v * .038 * (.02 + u) ** .8, z - .118 * u], 3, 1, (1, 0, 0), PAINT(), r=.001, deep=.004, back=BLK) for z in zs]
    # bumpers of dull plastic: a blade under the nose, a diffuser behind
    w, h, dd = s.S['bumperF']['size']; bar(s, 'bumperF', [(-dd * .55, -h * .52), (dd * .42, -h * .54), (dd * .56, -h * .46), (dd * .52, -h * .36), (dd * .24, -h * .14), (dd * .20, h * .10), (dd * .04, h * .22), (-dd * .5, h * .24)], PL, wrap=.17, power=3.)
    x, y, z = s.S['bumperF']['at']
    with at('bumperF', half=True): box((.05, .05, .13), (w * .28, y - .01, z - dd * .50), M('part', IRON), r=.004); sheet(lambda u, v: [lerp(.30, .62, u), y - h * .30 + v * .038, z + dd * .47 - .17 * (lerp(.30, .62, u) / (w / 2)) ** 3 - v * .035], 5, 1, (0, 0, 1), M('matte', '#0c0b0c'), r=.002, deep=.004)
    bar(s, 'bumperB', [(-dd * .5, -h * .42), (dd * .30, -h * .38), (dd * .42, -h * .20), (dd * .46, h * .06), (dd * .34, h * .24), (-dd * .4, h * .28)], PL, wrap=.10, power=4.)
    x, y, z = s.S['bumperB']['at']
    with at('bumperB', half=True): box((.05, .05, .13), (w * .28, y - .01, z + dd * .50), M('part', IRON), r=.004)
    with at('bumperB'):
        for i in range(-3, 4): plate([(-.085, .02), (.055, .02), (.055, -.03), (.02, -.075), (-.085, -.06)], .008, (i * .135, y - h * .30, z - .015), M('plastic', '#17151a'), (0, 90, 0), r=.002)
    # lamp: two square eyes behind one ribbed glass
    x, y, z = s.S['lampL']['at']
    with at('lampL'):
        pad((.198, .088, .096), (x, y, z - .014), M('plastic', '#22202a'), r=.18, n=3); box((.176, .068, .008), (x, y, z + .034), M('metal', '#8f8b90'), r=.003)
        for k in (1, -1): lathe([(.001, .0385), (.014, .040), (.026, .046), (.030, .046), (.031, .040)], (x + k * .044, y, z), M('metal', CHROME), 'z', seg=18); ball(.008, (x + k * .044, y, z + .040), M('matte', '#efe6c8'), seg=8)
        G_ = lambda sx, sy, o, b: (lambda u, v: [x + (u - .5) * sx, y + (v - .5) * sy, z + o + b * (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4)]); skin(G_(.172, .064, .0475, .002), 4, 4, (0, 0, 1), M('glow', '#fff1c9', 'glow')); skin(G_(.180, .072, .0485, .007), 6, 5, (0, 0, 1), M('glass', '#c2d8d4', 'lens'))
        for i in range(-5, 6): rod((x + i * .0155, y - .031, z + .0535), (x + i * .0155, y + .031, z + .0535), .0010, M('glass', '#e6efec', 'lens'), 4)
        sweep([(x + a, y + b, z + .044) for a, b in round_rect(.188, .080, .012, 3)], [(-.005, -.010), (.006, -.010), (.007, .004), (.002, .009), (-.005, .007)], M('plastic', '#17151a'), out=lambda i, p: (p[0] - x, p[1] - y, 0), closed=True, sharp=60)
    mirror(s, 'flat', col='#2a2333'); seat(s, 'seatL', 'sport', '#3a3342', '#8d79bd', 5, wings=1)


if __name__ == '__main__': run()
