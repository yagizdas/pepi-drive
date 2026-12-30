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


class right:
    """with right(): ...     what is modelled on the left side comes out on the right one only"""
    def __enter__(s): s.n = {k: len(l) for k, l in BINS.items()}
    def __exit__(s, *a):
        for k, l in BINS.items():
            for i in range(s.n.get(k, 0), len(l)): P, N, C, U, I = l[i]; l[i] = (P * [-1, 1, 1], N * [-1, 1, 1], C, U, I[:, [0, 2, 1]])


@car
def tippet():
    """a sentry box on three wheels, about 1952: upright, flat glass, a brass eye on the nose, deck chairs inside, the front wheel out in the open"""
    s = Form('tippet', corner=.09, round=.45, flare=.012, flareW=.10, roll=2.2, drop=.07, low=.43, swage=[(.905, .010, .10), (.56, .008, .07)], gutter=.115, roofE=.62, roofP=3.4, roofF=.03, bowF=.04, bowG=.055)
    c = s.c; H = s.H; d = s.doors['L'][0]; za, zy, zr_ = c['axles'][0][1], c['axles'][0][0] and .23, .30; back = s.arches[0]; s.arches.append((za, zy, zr_)); fl = s.floor; zc = s.zc
    ends(s, nose=True, tail=True, valance=False); roofpanel(s, mid=None, liner='#c9bb94'); lining(s, liner='#c9bb94'); s.zf, z_ = .80, s.zf; underside(s); s.zf = z_; screen(s, 'windscreen'); wipers(s, 1)
    X = [(q + 1) / 2 for q in (-1, -.97, -.8, -.45, 0, .45, .8, .97, 1)]; F_ = lambda u, v: (lambda z: (lambda x: [x, s.top(x, z), z])((u * 2 - 1) * s.hx(z) * .999))(lerp(zc - .05, s.zf, v)); sheet(F_, X, 8, (0, 1, 0), PAINT(name='nose'), deep=.02, back=M('matte', PRIMER))
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zr, .43) * .95, lerp(.27, .44, v), s.zr + .01 + .02 * v], 4, 1, (0, 0, -1), M('matte', '#2b2725'))
    # ---- inside: floor, and the round hump over the front wheel that one rests the feet on
    C = M('matte', '#4a4a36'); D = M('matte', '#3a332d'); zb = s.zd - .03; z1 = za - math.sqrt(zr_ ** 2 - (fl - zy) ** 2); W = lambda z, y: s.hw(z, y) - .022; zk = zc + .045; a0 = math.acos((za - z1) / zr_); a1 = math.acos((za - zk) / zr_)
    skin(lambda u, v: [(1 - 2 * u) * W(lerp(zb, z1, v), fl), fl, lerp(zb, z1, v)], 4, 8, (0, 1, 0), C); skin(lambda u, v: [(1 - 2 * u) * W(lerp(zb, z1, v), fl), fl - .026, lerp(zb, z1, v)], 2, 4, (0, -1, 0), M('part', '#3f3732'))
    hump = lambda a, r: (zy + sin(a) * r, za - cos(a) * r); xw = lambda z, y: W(min(z, s.zf - .02), max(y, .30))
    skin(lambda u, v: (lambda p: [(1 - 2 * u) * xw(p[1], p[0]), p[0], p[1]])(hump(lerp(a0, a1, v), zr_)), 4, 4, (0, 1, -1), C)
    skin(lambda u, v: (lambda p: [(1 - 2 * u) * xw(p[1], p[0]), max(p[0], .23), p[1]])(hump(lerp(.05, PI - .55, v), zr_ - .006)), 6, 18, lambda p: (0, zy - p[1], za - p[2]), D)
    yh = hump(a1, zr_)[0]; top = s.ft(zk) - .045
    for e, m in ((1, M('matte', PRIMER)), (-1, C)): skin(lambda u, v, e=e: [(2 * u - 1) * W(zk, lerp(yh - .01, top, v)), lerp(yh - .01, top, v), zk + .008 * e], 4, 4, (0, 0, e), m)
    for i in range(7): z = lerp(-.60, .66, i / 6); box((.62 - .1 * smooth(.2, .7, z), .008, .022), (0, fl + .004, z), M('matte', '#6d5b3c'), r=.002)       # wooden slats to stand on
    # back wall, and the sheet between it and the rear window
    for e, m in ((1, M('plastic', s.trim)), (-1, M('matte', PRIMER))): skin(lambda u, v, e=e: [(2 * u - 1) * (s.hw(zb, lerp(.29, .91, v)) - .03), lerp(.29, .91, v), zb + .009 * e], 4, 3, (0, 0, e), m)
    yw = 1.13; bw = lambda y: lerp(.026, .05, clamp((y - .9) / .23)); wall = lambda q, y, o=0.: [q * (s.up(s.zd, max(y, s.belt)) - .004), y, s.zR(y) - bw(y) * (1 - q * q) - o]
    sheet(lambda u, v: wall(1 - 2 * u, lerp(.885, yw + .008, v)), [0, .03, .15, .35, .5, .65, .85, .97, 1], [0, .15, .5, .85, 1], (0, 0, -1), PAINT(), deep=.02, back=M('plastic', s.trim)); lo_, hi, dr = edges(s, 'rearwindow'); lo = lambda q: v3(wall(q * .90, yw + .012, -.008)); hi2 = lambda q: v3(hi(q * .97)); screen(s, 'rearwindow', lo, hi2, dr, belly=.004)
    # ---- the dashboard: a folded sheet of green iron with a tray under it
    hx = lambda z: s.up(z, 1.02) - .040; G_ = M('matte', '#3f6347'); GD = M('matte', shade('#3f6347', .72)); P = [(zc + .03, .985), (zc - .05, .975), (zc - .150, .968), (zc - .172, .955), (zc - .178, .930), (zc - .172, .855), (zc - .160, .838), (zc - .14, .834)]; n = len(P) - 1; pr = lambda v: [float(np.interp(v * n, range(n + 1), [p[i] for p in P])) for i in (0, 1)]
    sheet(lambda u, v: (lambda p: [(1 - 2 * u) * hx(min(p[0], zc)), p[1], p[0] - .022 * (1 - (1 - 2 * u) ** 2) * smooth(.1, .5, v)])(pr(v)), [0, .02, .2, .5, .8, .98, 1], n, (0, .5, -.6), G_, r=.004, deep=.012, back=GD)
    sweep([((1 - 2 * u) * hx(zc) * .97, .906, zc - .180 - .022 * (1 - (1 - 2 * u) ** 2)) for u in span(0, 1, 10)], round_rect(.008, .012, .003, 2), M('metal', '#c4bca9'), out=(0, 0, -1))
    sheet(lambda u, v: [(1 - 2 * u) * (hx(zc) - .012), .715 + .020 * smooth(.75, 1, v), lerp(zc + .02, zc - .13, v)], 4, [0, .5, .8, 1], (0, 1, 0), GD, r=.004, deep=.012, back=GD)
    for k in (1, -1): box((.012, .14, .14), (k * (hx(zc) - .02), .775, zc - .06), GD, r=.003)
    x = -.255; box((.150, .060, .010), (x, .872, zc - .180), M('matte', '#4a7353'), (-4, 0, 0), r=.005, seg=3); cyl(.008, .018, (x, .890, zc - .192), M('metal', CHROME), 'z', seg=10)
    for i, col in enumerate(('#e2d6b8', '#1d1a18', '#8d3a2c')): p = (.20 + i * .048, .872, zc - .184 + i * .004); lathe([(.001, -.024), (.010, -.022), (.012, -.014), (.007, -.006), (.012, -.002), (.012, .002)][::-1], p, M('plastic', col), 'z', seg=12)
    rod((-.10, .965, zc - .02), (-.10, 1.055, zc - .02), .004, M('metal', STEEL)); ring(.018, .0035, (-.10, 1.07, zc - .02), M('metal', '#b98f45'), 'z', seg=14, n=5)                                    # a holder for a flag or a pass
    pad((.36, .016, .11), (0, s.roof(0, .97)[1] - .058, s.roof(0, 1)[2] - .12), M('plastic', shade(s.trim2, .94)), (-7, 0, 0), r=.25)
    with half():
        flank(s, 'fenderL', d['z1'], s.zf); flank(s, 'quarterL', s.zr, d['z0']); arch(s, back, lip=.010); pillarA(s, w=.044, d=.080); rocker(s, back[0] + back[2] - .03, za - zr_ - .01)
        L = [(s.hw(za + cos(t) * zr_, zy + sin(t) * zr_) - .001, zy + sin(t) * zr_, za + cos(t) * zr_) for t in span(math.acos((s.zf - .012 - za) / zr_), PI - .17, 18)]; sweep(L, [(.010 * x, .013 * y) for x, y in ((-.6, -.9), (.7, -.9), (1., -.4), (1., .3), (.6, .8), (-.6, 1.))], PAINT(), sharp=60)      # rolled lip over the front wheel
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .030, w=.045)
        sweep([(s.up(d['z0'], y) - .042, y, d['z0'] - .022) for y in span(s.belt - .04, s.yg - .01, 4)], round_rect(.026, .070, .009, 2), M('plastic', s.trim2))
        # the box behind the door: tall sheet with a pressed field and four air slots
        z0 = lambda y: s.zR(y) + .012; z1_ = d['z0'] - .004; bump = lambda y, t: .009 * smooth(.10, .16, t) * (1 - smooth(.84, .90, t)) * smooth(1.10, 1.135, y) * (1 - smooth(1.50, 1.535, y))
        sheet(lambda u, v: (lambda y: (lambda t: (lambda z: [s.up(z, max(y, s.belt)) + bump(y, t), y, z])(lerp(z0(y), z1_, t)))(1 - u))(lerp(s.ft(lerp(s.zd, z1_, 1 - u)) - .03, s.yg + .004, v)), [0, .02, .10, .115, .13, .16, .5, .84, .87, .885, .90, .98, 1], [0, .05, .13, .19, .225, .26, .5, .77, .815, .845, .87, .95, 1], (1, 0, 0), PAINT(), r=.008, deep=.03, back=M('plastic', s.trim))
        for i in range(4):
            y = 1.40 + i * .034; f = lambda u, v, y=y: (lambda z, yy: [s.up(z, yy) + .009 + .012 * math.sin((1 - v) * PI / 2) * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, yy, z])(lerp(-.50, -.22, u), y + v * .022); sheet(f, [0, .03, .1, .5, .9, .97, 1], 3, (1, .3, 0), PAINT(), r=.0012, deep=.002); skin(lambda u, v, y=y: (lambda z: [s.up(z, y) + .008 + .012 * v * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, y + .0005, z])(lerp(-.495, -.225, u)), 6, 1, (0, -1, 0), M('matte', '#0d0b0a'))
        tube([(s.up(s.zR(y), max(y, s.belt)) - .020, y, s.zR(y) + .008) for y in span(s.ft(s.zd) - .02, s.yg, 6)], .021, PAINT(), seg=10)
        for x in (.10, .30): sweep([v3(s.roof(x / s.up(0, s.yg), b)) + v3([0, .001, 0]) for b in span(.05, .95, 8)], [(-.004, -.016), (.004, -.010), (.0065, 0), (.004, .010), (-.004, .016)], PAINT(name='roof'), out=(0, 1, 0), sharp=70)       # pressed ribs along the roof
        tube([(s.up(z, s.yg) * .78, H - .030 + a, z) for z, a in ((-.52, -.02), (-.50, .020), (.44, .020), (.46, -.02))], .009, M('metal', STEEL), seg=8, res=3)
        for z in (-.18, .14): cyl(.007, .05, (s.up(z, s.yg) * .78, H - .006, z), M('metal', STEEL), seg=6)
        p = v3(s.on('nose', .150, .62)); lathe([(.001, .018), (.014, .015), (.019, .004), (.020, -.014)], p, M('plastic', '#c98a34'), 'z', seg=14); ring(.021, .004, p, M('metal', '#b98f45'), 'z', seg=16, n=5)
        sweep([(.150, .475, 1.30), (.165, .425, 1.345), (.170, .385, 1.385)], round_rect(.030, .016, .004, 1), M('part', IRON)); tube([(s.up(z, 1.5) - .032, 1.53 - .020 * a, z) for z, a in ((.14, 0), (.12, 1), (.0, 1), (-.02, 0))], .008, M('plastic', '#5b4b30'), seg=7, res=3)
        x, y, z = s.S['lampL']['at']; tube([(.030, .862, 1.335), (.075, .868, 1.365), (.108, .885, 1.405), (.112, .92, 1.425)], .0085, M('part', IRON), seg=8, res=3); cyl(.014, .020, (.108, .92, 1.425), M('metal', '#b98f45'), 'x', seg=12)      # the fork that carries the lamp
    pad((.10, .030, .075), (0, s.top(0, 1.315) - .001, 1.325), M('part', IRON), (14, 0, 0), r=.4, n=3)
    N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o])
    for x in (-.075, 0, .075): p = N(x, .665); lathe([(.014, -.02), (.021, .002), (.0235, .006), (.027, .003), (.028, -.008)], p, M('metal', '#b98f45'), 'z', seg=18, smooth_=60); lathe([(.001, .001), (.020, .001)], p, M('matte', '#0b0a09'), 'z', seg=12)
    sweep([N(0, y, .002) for y in span(.70, .845, 6)], [(-.004, -.014), (.005, -.008), (.008, 0), (.005, .008), (-.004, .014)], PAINT(name='nose'), out=(0, .3, 1), sharp=70); sweep([N(x, .575, .003) for x in span(-.17, .17, 8)], [(-.006, -.008), (.004, -.006), (.007, 0), (.004, .006), (-.006, .008)], M('metal', '#b98f45'), out=(0, 0, 1), sharp=60)
    # ---- the right side has no door: the same sheet, its frame and a pane that does not open
    with right():
        a, b = d['z0'] + .003, d['z1'] - .003; y1 = d['top'] - .012; flank(s, 'sideR', a, b, back=None, deep=.034); zF = lambda y: min(b - .010, s.zA(y) - .072); zE = lambda y: max(a + .010, s.zR(y) + .08); inn = lambda z, y: s.hw(z, s.mid) - .076; U = lambda z: s.sill + .012
        sheet(lambda u, v: [inn(lerp(a, b, u), y := lerp(U(0), s.belt - .03, v)), y, lerp(a, b, u)], 4, [0, .3, .7, 1], (-1, 0, 0), M('plastic', s.trim), r=.006, deep=.018); sheet(lambda u, v: [inn(lerp(a, b, u), .9) - .006, lerp(.79, .93, v), lerp(a + .03, b - .03, u)], 3, 1, (-1, 0, 0), M('plastic', s.trim2), r=.004, deep=.008)
        sheet(lambda u, v: [inn(.3, .5) - .018 - .020 * sin(v * PI / 2), lerp(.34, .58, v), lerp(.02, .56, u)], 4, 3, (-1, 0, 0), M('plastic', shade(s.trim, .72)), r=.005, deep=.02); sweep([(s.hw(z, s.belt) - .040, s.belt - .030, z) for z in span(a, b, 4)], round_rect(.050, .030, .008, 2), M('plastic', shade(s.trim, .8)))
        XX = lambda z, y: s.up(z, y) - .014; yb = lambda z: s.ft(z) - .025; e1, e2 = zF(y1), zE(y1); pts = [(XX(zF(y), y), y, zF(y)) for y in span(yb(b), y1 - .035, 4)] + [(XX(e1 - .012, y1 - .01), y1 - .010, e1 - .012), (XX(e1 - .045, y1), y1, e1 - .045), (XX((e1 + e2) / 2, y1), y1 + .003, (e1 + e2) / 2), (XX(e2 + .045, y1), y1, e2 + .045), (XX(e2 + .012, y1 - .01), y1 - .010, e2 + .012)] + [(XX(zE(y), y), y, zE(y)) for y in span(y1 - .035, yb(a), 4)]
        sweep(pts, round_rect(.026, .034, .009, 2), PAINT(name='sideR')); m_ = v3([0, 1.3, (e1 + e2) / 2]); sweep([p + unit(v3([0, *(m_ - p)[1:]])) * .016 for p in map(v3, pts)], round_rect(.018, .012, .003, 1), M('rubber', RUBBER)); skin(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) - .018, y, z])(lerp(zE(y) + .008, zF(y) - .008, u)))(lerp(s.belt - .02, y1 - .008, v)), 3, 3, (1, 0, 0), M('glass', '#c2d8d4', 'windowL'))
    for k in list(BINS):                                                # it is the right pane
        if k[1] == 'windowL': BINS[(k[0], 'windowR', *k[2:])] = BINS.pop(k)
    tail_lamp(s, [(k * .42, .70, .082, .082) for k in (1, -1)]); number_plate(s, 'TIPPET', y=.60, w=.26)

    door(s, 'doorL', handle='lever'); lidz(s, 'hood')
    with at('hood', 'hood'):
        for i in range(6): louvre(s, 0, -.90 - i * .080, .72 - i * .012, d=.056)
    with at('hood'):
        for k in (1, -1): z = -1.395; pad((.030, .018, .060), (k * .36, s.top(k * .36, z) + .010, z), M('metal', STEEL), r=.4, n=2)          # two toggle catches
    # a bent water pipe as bumper, the same behind
    w, h, dd = s.S['bumperF']['size']; x, y, z = s.S['bumperF']['at']; q0 = [(-.46, -1.0), (-.40, -.45), (-.32, .12), (-.17, .40), (0, .46), (.17, .40), (.32, .12), (.40, -.45), (.46, -1.0)]
    with at('bumperF'): tube([(a * w, y - .010 * abs(a), z + dd * b) for a, b in q0], .0235, M('metal', '#a59f92'), seg=11)
    with at('bumperF', half=True):
        lathe([(.001, .008), (.020, .006), (.0245, .0), (.0245, -.028)], (w * .46, y - .005, z - dd * 1.02), M('rubber', RUBBER), rot=(-90, 0, 0), seg=12); tube([(.205, y, z + dd * .37), (.185, y + .004, z - dd * .2), (.170, y + .006, z - dd * .92)], .015, M('part', IRON), seg=8, res=3); cyl(.028, .010, (.205, y, z + dd * .39), M('part', IRON), 'z', seg=12)
    x, y, z = s.S['lampL']['at']; BR = M('metal', '#c08f3e')
    with at('lampL'): lathe([(.004, -.142), (.020, -.136), (.048, -.112), (.074, -.074), (.090, -.030), (.0965, .010), (.0975, .024)], (x, y, z), BR, 'z', seg=26, smooth_=60); sweep([(0, y + .098 + o, z + a) for a, o in ((-.06, -.016), (-.03, -.002), (.0, .004), (.03, .003))], [(-.004, -.007), (.006, -.003), (.006, .003), (-.004, .007)], BR, out=(0, 1, 0), sharp=60)
    headlamp(s, 'lampL', .092, rim=BR); mirror(s, 'round', col='#c08f3e')
    # a deck chair: bent tube and striped canvas, a little sunk in
    x0, y0, z0 = s.S['seatL']['at']; w, h, dd = s.S['seatL']['size']; B = y0 - h / 2; T = M('metal', '#b4ad9e'); wx = w / 2 - .020; stripe = lambda p, n: '#4e4529' if int(math.floor((p[0] - x0) / w * 9 + 20.5)) % 3 == 0 else '#94824f'
    with at('seatL'):
        for k in (1, -1): tube([(x0 + k * wx, B + .225, z0 + .185), (x0 + k * wx, B + .232, z0 + .05), (x0 + k * wx, B + .222, z0 - .06), (x0 + k * wx, B + .262, z0 - .098), (x0 + k * wx, B + .46, z0 - .138), (x0 + k * wx, B + .690, z0 - .182)], .0115, T, seg=9); tube([(x0 + k * wx, B + .222, z0 + .15), (x0 + k * wx, B + .13, z0 + .175), (x0 + k * wx, B + .014, z0 + .185)], .0105, T, seg=8, res=2); tube([(x0 + k * wx, B + .222, z0 - .05), (x0 + k * wx, B + .12, z0 - .12), (x0 + k * wx, B + .014, z0 - .150)], .0105, T, seg=8, res=2)
        for a, b in ((B + .014, z0 + .185), (B + .014, z0 - .150), (B + .225, z0 + .187), (B + .692, z0 - .182)): tube([(x0 - wx, a, b), (x0 + wx, a, b)], .0105, T, seg=8, res=1, smooth_=False)
        us = [i / 18 for i in range(19)]; sag = lambda u, v, k: k * (1 - (2 * u - 1) ** 2) * math.sin(PI * clamp(v * .9 + .05)); cl = M('matte', stripe); under_ = M('matte', '#6b5e39')
        for f, o in ((lambda u, v: [x0 + (u - .5) * 2 * wx, B + .243 - sag(u, v, .035), lerp(z0 - .085, z0 + .197, v)], (0, 1, 0)), (lambda u, v: [x0 + (u - .5) * 2 * wx, lerp(B + .275, B + .702, v), lerp(z0 - .088, z0 - .172, v) - sag(u, v, .030)], (0, 0, 1))): sheet(f, us, 6, o, cl, r=.003, deep=.010, back=under_)
        pad((w * .62, .085, .040), (x0, B + .640, z0 - .150), M('matte', '#94824f'), (-11, 0, 0), r=.55, n=3, puff=.004)
        for k in (1, -1): pad((.030, .020, .22), (x0 + k * wx, B + .395, z0 + .01), M('matte', '#7d5230'), r=.5, n=3); tube([(x0 + k * wx, B + .385, z0 + .09), (x0 + k * wx, B + .23, z0 + .10)], .007, T, seg=7, res=1); tube([(x0 + k * wx, B + .388, z0 - .09), (x0 + k * wx, B + .39, z0 - .125)], .007, T, seg=7, res=1)


if __name__ == '__main__': run()
