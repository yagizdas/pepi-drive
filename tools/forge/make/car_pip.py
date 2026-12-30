import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *


def lidz(s, which, **k):
    """lid() of car.py takes the bonnet for the front one. Here it is the lid over the engine, behind: ask for the other one and rename it"""
    o = 'trunk' if which == 'hood' else 'hood'; S = s.S; s.S = {**S, o: S[which]}; keep = {q: BINS.pop(q) for q in list(BINS) if q[0] == o}; f = lid(s, o, **k); s.S = S
    for q in [q for q in BINS if q[0] == o]: BINS[(which, which if q[1] == o else q[1], *q[2:])] = BINS.pop(q)
    BINS.update(keep); return f


def louvre(s, x, z, w, d=.050, h=.017, to=-1, mat=None):
    """a pressed air slot: its mouth looks to z = to"""
    y = lambda a, b: s.top(a, b) + .0025; f = lambda u, v: (lambda a, b, e: [a, y(a, b) + h * math.sin(v * PI / 2) * e, b])(x + (u - .5) * w, z + to * (v - .5) * d, max(0, 1 - abs(2 * u - 1) ** 6) ** .5)
    sheet(f, [0, .03, .1, .5, .9, .97, 1], 3, (0, 1, -to * .3), mat or PAINT(), r=.0015, deep=.003); e = z + to * d * .44
    skin(lambda u, v: [x + (u - .5) * w * .96, y(x, e) - .001 + (h + .001) * v * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, e], [0, .04, .5, .96, 1], 1, (0, 0, to), M('matte', '#0d0b0a'))


def lining(s, n=3, liner='#cfc2a2'):
    """what roofpanel() leaves open: the inner side of the roof over the doors, and the bows once more (its own drown in a round roof)"""
    l = BINS[('shell', 'body', 'matte', False)]; del l[-3:]
    for i in range(1, n + 1):
        b = lerp(.08, .92, i / (n + 1)); P = [s.roof(a, lerp(.02, .98, b)) for a in span(-.90, .90, 18)]; tube([(p[0], min(p[1], s.H - .022) - .028, p[2]) for p in P], .0065, M('matte', shade(liner, .84)), seg=6, res=1)
    with half(): skin(lambda u, v: v3(s.roof(lerp(1, .90, v), lerp(.005, .995, u))) - v3([.007, .001 + .012 * v, 0]), 12, [0, .02, .06, .15, .3, .5, .75, 1], (-1, -.6, 0), M('matte', shade(liner, .9)))
    with half(): za = s.zA(s.yg + .012); zz = s.zR(s.yg) + .02; sweep([(s.up(z, s.yg) - .024 - o, s.yg + .010 - d, z) for z, o, d in ((za + .012, 0, .008), (za - .030, 0, .004), (za - .10, .002, 0), (lerp(za, zz, .5), .002, 0), (zz, .002, 0))], round_rect(.044, .038, .012, 2), PAINT())      # the rail over the doors, from post to post


@car
def pip():
    """a bread bin on casters, about 1957: two seats, a motorcycle engine behind them, a canvas lid in the roof, eyes on the corners"""
    s = Form('pip', corner=.055, round=.5, flare=.016, flareW=.10, roll=2.0, drop=.085, crown=.045, swage=[(.672, .010, .10), (.40, .007, .05)], gutter=.115, roofE=.50, roofP=2.5, bowG=.05, arch=.055)
    c = s.c; H = s.H; d = s.doors['L'][0]; cowl = lambda x: .10 * max(0, 1 - (x / .50) ** 2)
    def bend(l, a, b, down=False):                                      # the joint between cowl and front lid runs round the foot of the bulging window
        for i, (P, N, C, U, I) in enumerate(l):
            if not a - .02 < P[:, 2].mean() < b + .02: continue
            Q = P.copy()
            for j, (x, y, z) in enumerate(P): t = clamp((z - a) / (b - a)); t = 1 - t if down else t; z2 = z + cowl(x) * t; Q[j] = (x, y + s.top(x, z2) - s.top(x, z), z2)
            l[i] = (Q, N, C, U, I)
    ends(s)
    for k in (('shell', 'frame', 'paint', False), ('shell', 'body', 'matte', False)): bend(BINS[k], s.zc - .05, s.F['z0'] - .003)
    roofpanel(s, gutter=M('metal', '#c4bca9')); lining(s); underside(s); screen(s, 'windscreen'); wipers(s, 1); s.k['bowG'] = .022; screen(s, 'rearwindow', belly=.01); s.k['bowG'] = .05
    cabin(s, carpet='#5d4a35', tunnel=False, dashY=.76, radio=False, vents=False)
    with half():
        flank(s, 'fenderL', d['z1'], s.zf); flank(s, 'quarterL', s.zr, d['z0'])
        for a in s.arches: arch(s, a, lip=.010)
        rocker(s, s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s, w=.046, d=.068)
        post(s, lambda y: s.zR(y) + .012, lambda y: max(d['z0'] - .004, s.zR(y) + .085), s.ft(d['z0']) - .03, s.yg + .004)
        tube([(s.up(s.zR(y), y) - .024, y, s.zR(y) + .010) for y in span(s.ft(s.zd) - .02, s.yg, 6)], .024, PAINT(), seg=9)
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .035, w=.05)
        for y in (.44, .635):                                           # the doors hang on plain hinges outside, like on a cupboard
            z = d['z1'] + .003; x = s.hw(z, y); cyl(.0095, .075, (x + .009, y, z), PAINT(.94), seg=10); box((.006, .050, .052), (x + .003, y, z + .030), PAINT(.96), r=.002); [bolt((s.hw(z + .036, y + e) + .007, y + e, z + .038), M('metal', STEEL), .006, 'x') for e in (.014, -.014)]
        # eyes: the lamps sit in long pods that run back into the wings
        x, y, z = s.S['lampL']['at']; lathe([(.004, -.27), (.030, -.255), (.058, -.21), (.080, -.14), (.092, -.06), (.096, .000), (.093, .014), (.087, .016), (.086, -.05)], (x, y, z), PAINT(), 'z', seg=26, smooth_=60)
        p = v3(s.on('nose', .375, .455)) + v3([0, 0, .002]); lathe([(.001, .020), (.016, .017), (.022, .004), (.023, -.012)], p, M('plastic', '#c98a34'), 'z', seg=14); ring(.024, .0045, p, M('metal', CHROME), 'z', seg=16, n=5)
        tube([(s.up(z, s.yg) * .80, H - .030 + a, z) for z, a in ((-.33, -.02), (-.31, .016), (.35, .016), (.37, -.02))], .009, M('metal', STEEL), seg=8, res=3)
        for z in (-.12, .16): cyl(.007, .05, (s.up(z, s.yg) * .80, H - .008, z), M('metal', STEEL), seg=6)
    # the face: a painted snout with three nostrils, a bright brow over it and a smile under it
    N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); my = .530; R = round_rect(.36, .090, .045, 6)
    sheet(lambda u, v: N((u - .5) * .35, my + (v - .5) * .085, .003 + .020 * max(0, 1 - abs(2 * u - 1) ** 5) ** .5 * max(0, 1 - abs(2 * v - 1) ** 4) ** .5), [0, .02, .08, .2, .35, .5, .65, .8, .92, .98, 1], [0, .06, .2, .5, .8, .94, 1], (0, 0, 1), PAINT(name='nose'), r=.002, deep=.012); sweep([N(a, my + b, .003) for a, b in R], round_rect(.010, .010, .004, 2), M('metal', CHROME), out=(0, 0, 1), closed=True, sharp=60)
    for x in (-.10, 0, .10): p = N(x, my, .020); lathe([(.014, -.02), (.0225, .002), (.0255, .007), (.029, .004), (.030, -.006)], p, M('metal', CHROME), 'z', seg=18, smooth_=60); lathe([(.001, .001), (.0215, .001)], p, M('matte', '#0b0a09'), 'z', seg=12)
    sweep([N(x, .432 + .055 * (x / .26) ** 2, .004) for x in span(-.24, .24, 12)], [(-.006, -.008), (.005, -.006), (.008, 0), (.005, .006), (-.006, .008)], M('metal', CHROME), out=(0, 0, 1), sharp=60)
    p = N(0, .635, .004); lathe([(.001, .010), (.020, .008), (.026, .002), (.026, -.006)], p, M('metal', CHROME), 'z', seg=18); lathe([(.001, .0125), (.017, .0095)], p, M('plastic', '#8d3a2c'), 'z', seg=14)
    tail_lamp(s, [(k * .385, .615, .088, .088) for k in (1, -1)]); number_plate(s, 'PIP', y=.475, w=.26)
    for k in (1, -1): p = v3(s.on('tail', k * .385, .50)); lathe([(.001, .016), (.016, .013), (.021, .003), (.022, -.006)], p, M('plastic', '#a9641f'), '-z', seg=12)
    # a peak over the window, like that of a cap
    P = lambda a, b=1.: v3(s.roof(a, b)); sheet(lambda u, v: P((u * 2 - 1) * .93) + v3([0, .001 - .022 * v - .010 * v * v, -.012 + .098 * v * (1 - .55 * abs(2 * u - 1) ** 3)]), [0, .03, .12, .3, .5, .7, .88, .97, 1], [0, .15, .5, .85, 1], (0, 1, .2), PAINT(name='roof'), r=.003, deep=.006, back=M('matte', '#5f6b52'))
    # the roof rolls up: brown canvas between two bright rails, its bundle at the back
    T = lambda a, b, o: v3(s.roof(a, b)) + v3([0, o, 0]); cv = M('matte', '#8a6846'); q0, q1, w = .22, .86, .60
    sheet(lambda u, v: T((u * 2 - 1) * w, lerp(q0, q1, v), .008 + .007 * abs(math.sin(v * PI * 4)) ** .6), [0, .02, .25, .5, .75, .98, 1], 24, (0, 1, 0), cv, r=.002, deep=.012)
    for k in (1, -1): sweep([T(k * (w + .015), b, .007) for b in span(q0 - .03, q1 + .02, 8)], round_rect(.012, .016, .004, 2), M('metal', '#b9b2a2'), out=(0, 1, 0))
    for r, o, b in ((.024, .020, q0 - .01), (.019, .040, q0 + .035)): tube([T(a, b, o) for a in span(-w + .01, w - .01, 6)], r, M('matte', '#7d5c3c'), seg=9, res=2)
    for k in (.36, -.36): T0 = T(k, q0 + .01, .020); ring(.036, .005, T0, M('plastic', '#4a2f1e'), 'x', seg=14, n=5)
    tube([T(a, q1 + .012, .010) for a in span(-w, w, 6)], .008, M('metal', '#b9b2a2'), seg=8, res=2)
    # a small vase on the dashboard, with what is left of a flower
    x, y, z = -.14, .775, .60; lathe([(.001, 0), (.014, .001), (.017, .012), (.011, .034), (.008, .050), (.012, .060), (.010, .060), (.006, .048)], (x, y, z), M('metal', '#cfd6cf'), seg=14, smooth_=60); tube([(x, y + .04, z), (x + .004, y + .09, z), (x + .016, y + .125, z - .006)], .0016, M('matte', '#77713f'), seg=5, res=3)
    for i in range(6): a = i / 6 * TAU; pad((.012, .004, .020), (x + .018 + .011 * sin(a), y + .128, z - .008 + .011 * cos(a)), M('matte', '#c46a43'), (18 * cos(a), math.degrees(a), -14), r=.6, n=1)
    ball(.006, (x + .018, y + .130, z - .008), M('matte', '#5b3f22'), seg=8)
    # the boot in front: a tray
    skin(lambda u, v: [(1 - 2 * u) * .325, .275, lerp(.84, 1.19, v)], 2, 2, (0, 1, 0), M('matte', '#5a4f45')); skin(lambda u, v: [(1 - 2 * u) * .325, .262, lerp(.84, 1.19, v)], 2, 2, (0, -1, 0), M('part', '#4b4038'))

    door(s, 'doorL', handle='lever')
    lidz(s, 'trunk'); bend_ = [(k, l) for k, l in BINS.items() if k[0] == 'trunk']; [bend(l, s.F['z0'], s.F['z1'] * 1., True) for k, l in bend_]
    with at('trunk'):
        z = 1.165; pad((.090, .016, .030), (0, s.top(0, z) + .009, z), M('metal', CHROME), r=.5, n=3); sweep([(0, s.top(0, z) + .003, z) for z in span(.905, 1.13, 6)], [(-.003, -.010), (.005, -.006), (.007, 0), (.005, .006), (-.003, .010)], M('metal', CHROME), out=(0, 1, 0), sharp=60)
    lidz(s, 'hood')
    with at('hood', 'hood'):
        for i in range(6):
            for k in (1, -1): louvre(s, k * .205, -.69 - i * .072, .325 - i * .008)
    with at('hood'): z = -1.155; pad((.085, .018, .026), (0, s.top(0, z) + .010, z), M('metal', CHROME), r=.5, n=3)
    # bumpers: a bent tube with two rubber balls. The rear one is the same
    w, h, dd = s.S['bumperF']['size']; x, y, z = s.S['bumperF']['at']; Z = lambda q: z + dd * (.42 - 1.35 * abs(q) ** 4.2)
    with at('bumperF', 'trim'): tube([(q * w * .5, y + .004 * abs(q), Z(q)) for q in span(-1, 1, 20)], .0255, M('metal', '#cfc7b8'), seg=12, res=1, radii=[.55, .92] + [1] * 17 + [.92, .55])
    with at('bumperF', half=True):
        lathe([(.001, .062), (.026, .058), (.044, .034), (.049, .0), (.044, -.034), (.026, -.058), (.001, -.062)], (w * .24, y, Z(.48) + .006), M('rubber', RUBBER), seg=14, smooth_=60); ring(.047, .0045, (w * .24, y, Z(.48) + .006), M('rubber', '#3a3633'), seg=16, n=5)
        sweep([(w * .24, y - .004, Z(.48) - .01), (w * .235, y - .008, z - dd * .4), (w * .22, y - .012, z - dd * 1.05)], round_rect(.034, .012, .003, 1), M('part', IRON), out=(1, 0, 0))
    headlamp(s, 'lampL', .085); mirror(s, 'round'); seat(s, 'seatL', 'bucket', '#b5793c', '#e2cfa0', 5)


if __name__ == '__main__': run()
