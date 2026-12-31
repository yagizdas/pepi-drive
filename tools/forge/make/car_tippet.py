import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oldies import *

TAN, CREAM, OLIVE, BRASS, OAK, THREAD = '#9a6238', '#ddd0ae', '#3b4a35', '#c79a48', '#a87c50', '#efe3c4'
BR = lambda: M('metal', BRASS)
grain = lambda c, k: shade(c, .88 + .24 * ((math.sin(k * 127.1) * 43758.5) % 1))


class right:
    """with right(): ...     what is modelled on the left side comes out on the right one only"""
    def __enter__(s): s.n = {k: len(l) for k, l in BINS.items()}
    def __exit__(s, *a):
        for k, l in BINS.items():
            for i in range(s.n.get(k, 0), len(l)): P, N, C, U, I = l[i]; l[i] = (P * [-1, 1, 1], N * [-1, 1, 1], C, U, I[:, [0, 2, 1]])


def louvre(f, x, z, w, d=.050, h=.017, to=-1, mat=None):
    """a pressed air slot in a lid whose skin is y = f(x, z): its mouth looks to z = to"""
    sheet(lambda u, v: (lambda a, b, e: [a, f(a, b) + .001 + h * math.sin(v * PI / 2) * e, b])(x + (u - .5) * w, z + to * (v - .5) * d, max(0, 1 - abs(2 * u - 1) ** 6) ** .5), [0, .03, .1, .5, .9, .97, 1], 3, (0, 1, -to * .3), mat or PAINT(), r=.0015, deep=.003); e = z + to * d * .44
    skin(lambda u, v: [x + (u - .5) * w * .96, f(x, e) - .001 + (h + .001) * v * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, e], [0, .04, .5, .96, 1], 1, (0, 0, to), M('matte', '#0d0b0a'))


Y0, Y1 = .405, .705      # the wooden field along the sides
def slats(s, a, b, seed=0):
    """five oak planks along the skin between a and b, each lapped over the one below like the side of a boat; a brass strip over them, a ledge under them"""
    lo = lambda z: max(Y0, s.under(z) + .034); Z = s.cols(a, b, .16); n = 5; h = (Y1 - Y0) / n
    for i in range(n):
        ya, yb = Y0 + i * h, Y0 + (i + 1) * h; L = [z for z in sorted({*Z, *[lerp(a, b, k / 40) for k in range(41)]}) if lo(z) < yb - .006]; runs = []
        for z in L:
            if runs and z - runs[-1][-1] < .045: runs[-1].append(z)
            else: runs.append([z])
        for q, r in enumerate(runs):
            if r[-1] - r[0] < .03: continue
            flat = all(lo(z) <= ya for z in r); r = [z for j, z in enumerate(r) if not flat or j in (0, len(r) - 1) or j % 7 == 0]; z0, z1 = r[0], r[-1]
            sheet(lambda u, v: (lambda z: (lambda y0_: (lambda y: [s.hw(z, y) + .0125 - .0070 * (y - ya) / h, y, z])(lerp(y0_, yb + .004, v)))(max(ya, lo(z))))(lerp(z1, z0, u)), [(z1 - z) / (z1 - z0) for z in reversed(r)], 1, (1, 0, 0), M('wood', grain(OAK, i * 3 + q + seed)), r=.0022, deep=.012)
            for z in (z0 + .018, *((z0 + z1) / 2,) * (z1 - z0 > .5), z1 - .018):
                y = (max(ya, lo(z)) + yb) / 2; cup(frame((s.hw(z, y) + .0125 - .0070 * (y - ya) / h, y, z), (1, .16, 0)), circle(.0048, 8), [(1, -.001), (.7, .002), (.02, .0026)], BR())
    zs = [z for z in Z if lo(z) < Y1 - .03]; trim([(s.hw(z, Y1 + .008) - .001, Y1 + .008, z) for z in Z], (1, 0, 0), .016, .016, BR()); trim([(s.hw(z, lo(z)) - .001, lo(z) - .008, z) for z in zs], (1, 0, 0), .016, .018, BR()) if len(zs) > 1 else None


@car
def tippet():
    """a sentry box on three wheels, about 1952: upright, flat glass, oak boards round its waist, a brass eye on the nose and a lantern on each side; inside a wooden dashboard and chairs of bent plywood"""
    s = Form('tippet', corner=.09, round=.45, flare=.014, flareW=.10, roll=2.2, drop=.07, low=.43, swage=[(.912, .012, .10)], gutter=.115, roofE=.62, roofP=3.4, roofF=.03, bowF=.04, bowG=.055, more=dish_('tippet', .036, .056))
    c = s.c; H = s.H; d = s.doors['L'][0]; za, zy, zr_ = c['axles'][0][1], .23, .30; back = s.arches[0]; s.arches.append((za, zy, zr_)); fl = s.floor; zc = s.zc; CH, ST, IR = BR(), M('metal', STEEL), M('part', IRON); LT, LC, LO = M('leather', TAN), M('leather', CREAM), M('leather', OLIVE)
    roof2(s, '#d8d0ba', 'leather', seams=(.26, .52, .78), gutter=PAINT(.62), paint=shade('#ffffff', .62), rail=LO, thread='#8d8468', dome=.40)
    # ---- nose: a tall brass grille with upright bars
    vy = lambda y, f=s.nose: min(span(0, 1, 200), key=lambda v: abs(f(0, v)[1] - y)); V0, V1 = vy(.555), vy(.742); vm = (V0 + V1) / 2; Q = .104 / abs(s.nose(1, vm)[0]); MB = (-Q, Q, V0, V1); nose_hole(s, 'nose', MB); ends(s, nose=False, tail=True, valance=False)
    N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); Nq = lambda q, v, o=0.: v3(s.nose(q, v)) + v3([0, 0, o]); top_ = lambda a: 0.; sup = [(Q * .985 * a, vm + (V1 - V0) / 2 * .985 * b) for a, b in oval(2, 2, 7, 40)]
    sweep([Nq(q, v) for q, v in sup], [(-.020, -.010), (-.002, -.012), (.009, -.010), (.015, -.003), (.015, .004), (.009, .010), (.001, .014), (-.004, .014)], CH, out=(0, .1, 1), closed=True, sharp=60); skin(lambda u, v: Nq(lerp(-Q, Q, u), lerp(V0, V1, v), -.046), 4, 3, (0, 0, 1), M('matte', '#0b0a09')); gauze(lambda u, v: Nq(lerp(-Q, Q, u), lerp(V0, V1, v), -.038), 12, 12, M('part', '#6a5a3a'), w=.0018)
    for (qa, a_), (qb, b_) in (((-Q, V0), (Q, V0)), ((Q, V0), (Q, V1)), ((Q, V1), (-Q, V1)), ((-Q, V1), (-Q, V0))): c_ = Nq(0, vm, -.03); skin(lambda u, v: Nq(lerp(qa, qb, u), lerp(a_, b_, u), -.004 - .044 * v), 4, 1, lambda p: c_ - v3(p) if a_ != b_ else (0, 1 if a_ == V0 else -1, 0), M('matte', '#15120f'))
    for i in range(7): q = lerp(-.80, .80, i / 6) * Q; sweep([Nq(q, v, -.010) for v in span(V0 + .006, V1 - .006, 5)], [(-.012, -.0035), (.003, -.0045), (.0065, 0), (.003, .0045), (-.012, .0035)], CH, out=(0, 0, 1))
    T = frame(Nq(0, vm, .004), (0, .1, 1)); cup(T, circle(.026, 22), [(1, -.018), (1, .006), (.92, .010), (.86, .008), (.02, .009)], CH); letters('T', .030, frame(T(0, 0, .0085), axes_(T)[2]), M('plastic', '#3b2a1c'), deep=.0018, fat=.0012)
    X = [(q + 1) / 2 for q in (-1, -.97, -.8, -.45, 0, .45, .8, .97, 1)]; F_ = lambda u, v: (lambda z: (lambda x: [x, s.top(x, z), z])((u * 2 - 1) * s.hx(z) * .999))(lerp(zc - .05, s.zf, v)); sheet(F_, X, 8, (0, 1, 0), PAINT(name='nose'), deep=.02, back=M('matte', PRIMER))
    trim([(0, s.top(0, z) + .0005, z) for z in [lerp(zc - .05, s.zf, i / 8) for i in (3, 4, 5, 6)]], (0, 1, 0), .013, .009, CH); y_ = lambda x, z: s.top(x, z) + .003      # a flap for air behind the lamp
    sheet(lambda u, v: [.115 * (1 - 2 * u), y_(.115 * (1 - 2 * u), z := lerp(zc + .055, zc + .135, v)) + .004 + .024 * v, z], [0, .06, .5, .94, 1], [0, .5, 1], (0, 1, .2), PAINT(.62), r=.003, deep=.005, back=M('matte', PRIMER)); skin(lambda u, v: [.105 * (1 - 2 * u), y_(0, zc + .13) - .002 + .024 * v, zc + .131], 2, 1, (0, 0, 1), M('matte', '#0b0a09')); [hinge((k * .075, y_(k * .075, zc + .053) + .006, zc + .053), (1, 0, 0), CH, .040, .0045) for k in (1, -1)]
    s.zf, z_ = .80, s.zf; underside(s); s.zf = z_; pane(s, 'windscreen', m=CH); e_ = edges(s, 'windscreen'); wL = lambda q, v, o=0.: v3(lerp(e_[0](q), e_[1](q), v)) + v3([0, .004 + o * .5, .006 + .018 * 4 * v * (1 - v) + o]); wiper(s, v3(e_[0](.10)) + v3([0, .008, .012]), wL(.16, .10, .006), wL(.82, .14, .006), 1, CH); sweep([wL(0, v, .002) for v in span(.02, .98, 6)], [(-.010, -.006), (.002, -.006), (.006, -.003), (.006, .003), (.002, .006), (-.010, .006)], CH, out=(0, .3, 1))
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zr, .43) * .95, lerp(.27, .475, v), s.zr + .01 + .02 * v], 4, 1, (0, 0, -1), M('matte', '#2b2725')); [box((.030, .070, .040), (k * .30, .455, s.zr + .026), IR, r=.003) for k in (1, -1)]
    with half():
        s.k['lap'] = s.zf; side(s, 'fenderL', d['z1'], s.zf); side(s, 'quarterL', s.zr, d['z0']); arch(s, back, lip=.012); pillarA(s, w=.044, d=.080); sill2(s, back[0] + back[2] - .03, za - zr_ - .01, PAINT(.66), h=.066)
        slats(s, d['z1'] + .008, s.zf - .055, 40); slats(s, s.zr + .050, d['z0'] - .008, 7)
        L = [(s.hw(za + cos(t) * zr_, zy + sin(t) * zr_) - .001, zy + sin(t) * zr_, za + cos(t) * zr_) for t in span(math.acos((s.zf - .012 - za) / zr_), PI - .17, 18)]; sweep(L, [(.010 * x, .013 * y) for x, y in ((-.6, -.9), (.7, -.9), (1., -.4), (1., .3), (.6, .8), (-.6, 1.))], PAINT(), sharp=60)      # rolled lip over the front wheel
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .030, w=.045); sweep([(s.up(d['z0'], y) - .042, y, d['z0'] - .022) for y in span(s.belt - .04, s.yg - .01, 4)], round_rect(.026, .070, .009, 2), LC)
        # the box behind the door: tall sheet with a pressed field and four air slots
        z0 = lambda y: s.zR(y) + .012; z1_ = d['z0'] - .004; bump = lambda y, t: .009 * smooth(.10, .16, t) * (1 - smooth(.84, .90, t)) * smooth(1.10, 1.135, y) * (1 - smooth(1.50, 1.535, y))
        sheet(lambda u, v: (lambda y: (lambda t: (lambda z: [s.up(z, max(y, s.belt)) + bump(y, t), y, z])(lerp(z0(y), z1_, t)))(1 - u))(lerp(s.ft(lerp(s.zd, z1_, 1 - u)) - .03, s.yg + .004, v)), [0, .02, .10, .115, .13, .16, .5, .84, .87, .885, .90, .98, 1], [0, .05, .13, .19, .225, .26, .5, .77, .815, .845, .87, .95, 1], (1, 0, 0), PAINT(), r=.008, deep=.03, back=M('matte', '#6d6252'))
        for i in range(4):
            y = 1.40 + i * .034; f = lambda u, v, y=y: (lambda z, yy: [s.up(z, yy) + .009 + .012 * math.sin((1 - v) * PI / 2) * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, yy, z])(lerp(-.50, -.22, u), y + v * .022); sheet(f, [0, .03, .1, .5, .9, .97, 1], 3, (1, .3, 0), PAINT(), r=.0012, deep=.002); skin(lambda u, v, y=y: (lambda z: [s.up(z, y) + .008 + .012 * v * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, y + .0030, z])(lerp(-.495, -.225, u)), 6, 1, (0, -1, 0), M('matte', '#0d0b0a'))
        # a lantern on the wall of the box, like at the gate of a barracks
        y, z = 1.24, -.355; T = frame((s.up(z, y) + .008, y, z), (1, 0, 0)); cup(T, oval(.052, .100, 3, 18), [(1.05, -.004), (1, .004), (.02, .006)], CH); tube([T(0, .050, .004), T(0, .064, .020), T(0, .058, .036)], .0050, CH, seg=7, res=3); G_ = frame(T(0, -.004, .036), axes_(T)[1], axes_(T)[2])
        cup(G_, circle(.021, 12), [(1.10, -.042), (1.10, -.036), (.94, -.035)], CH); cup(G_, circle(.019, 12), [(.86, -.036), (1, -.020), (1, .024), (.86, .034)], M('plastic', '#e8c987')); cup(G_, circle(.021, 12), [(.90, .032), (1.22, .034), (1.10, .041), (.55, .050), (.40, .062), (.02, .066)], CH); [rod(G_(.0205 * cos(a), .0205 * sin(a), -.036), G_(.0205 * cos(a), .0205 * sin(a), .034), .0018, CH, 5) for a in (k * PI / 2 + .4 for k in range(4))]
        tube([(s.up(s.zR(y), max(y, s.belt)) - .0150, y, s.zR(y) + .008) for y in span(s.ft(s.zd) - .02, s.yg, 6)], .021, PAINT(), seg=10)
        # oak battens on the roof between two brass rails
        zq = lambda t: lerp(-.54, .47, t); xr = lambda z: s.up(z, s.yg) * .80; tube([(xr(z), s.roof(.80, .5)[1] + .010 + a, z) for z, a in ((-.575, -.030), (-.555, .012), (.475, .012), (.495, -.030))], .0085, CH, seg=8, res=3)
        for z in (-.36, -.04, .28): yr = s.roof(.80, .5)[1]; cup(frame((xr(z), yr - .004, z), (.18, 1, 0), (0, 0, 1)), oval(.042, .024, 2.4, 16), [(1.05, -.006), (1, .006), (.7, .010), (.02, .012)], CH); rod((xr(z), yr, z), (xr(z), yr + .022, z), .006, CH, 7)
        for x, y, r, col in ((.182, .625, .024, '#c98330'),): T = frame(N(x, y, .001), unit(v3([.4, 0, 1]))); cup(T, circle(r * 1.15, 20), [(1.10, -.014), (1.08, .008), (.98, .012), (.90, .009), (.88, .004)], CH); lens(T, circle(r, 18), .015, M('plastic', col), 3, base=.004, glow=('#ffb040', 'glow:front'))
        sweep([(.150, .475, 1.30), (.165, .425, 1.345), (.170, .385, 1.385)], round_rect(.030, .016, .004, 1), IR); tube([(.030, .862, 1.335), (.075, .868, 1.365), (.108, .885, 1.405), (.112, .92, 1.425)], .0085, CH, seg=8, res=3); cyl(.015, .022, (.108, .92, 1.425), CH, 'x', seg=12)      # the fork that carries the lamp
        z = back[0] - back[2] - .012; sheet(lambda u, v: [s.hw(z, .32) - .018 - .15 * u, lerp(.36, .140, v), z - .010 * v], 2, 3, (0, 0, 1), M('rubber', '#2a2725'), r=.003, deep=.007, back=M('rubber', '#2a2725'))
        # the tail lamps: brass drums, red over amber
        for y, r, col, nm, g in ((.715, .043, '#8a1d16', 'glow:tail', '#ff3b26'), (.622, .026, '#a9641f', 'glow:stop', '#ff7a5a')): T = frame(v3(s.on('tail', .430, y)) - v3([0, 0, .001]), unit(v3([.12, .04, -1]))); cup(T, circle(r * 1.12, 26), [(1.10, -.016), (1.08, .014), (.98, .022), (.90, .018), (.88, .008)], CH); lens(T, circle(r * .98, 24), r * .5, M('plastic', col), 5, base=.010, glow=(g, nm))
    for i in range(8): zz = -.485 + i * .128; X_ = xr(zz) + .012; sheet(lambda u, v: v3(s.roof((1 - 2 * u) * .80, clamp((zz + (v - .5) * .066 - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))) * [X_ / (.80 * s.up(zz, s.yg)), 1, 1] + v3([0, .012, 0]), [0, .02, .2, .4, .6, .8, .98, 1], 1, (0, 1, 0), M('wood', grain(OAK, i + 70)), r=.003, deep=.010, back=M('wood', grain(OAK, i + 70))); [cup(frame((k * xr(zz), H - .0035, zz), (0, 1, 0), (0, 0, 1)), circle(.0055, 8), [(1, -.001), (.7, .002), (.02, .0026)], CH) for k in ()]
    filler_ring(s, CH, .054); pad((.10, .030, .075), (0, s.top(0, 1.315) - .001, 1.325), CH, (14, 0, 0), r=.4, n=3)
    yw = 1.13; bw = lambda y: lerp(.026, .05, clamp((y - .9) / .23)); wall = lambda q, y, o=0.: [q * (s.up(s.zd, max(y, s.belt)) - .004), y, s.zR(y) - bw(y) * (1 - q * q) - o]
    sheet(lambda u, v: wall(1 - 2 * u, lerp(.885, yw + .008, v)), [0, .03, .15, .35, .5, .65, .85, .97, 1], [0, .15, .5, .85, 1], (0, 0, -1), PAINT(), deep=.02, back=M('matte', '#6d6252')); lo_, hi, dr = edges(s, 'rearwindow'); pane(s, 'rearwindow', m=CH, lo=lambda q: v3(wall(q * .90, yw + .012, -.008)), hi=lambda q: v3(hi(q * .97)), d=dr, belly=.004)
    x, z = -.40, .93; y = s.top(x, z) - .004; cup(frame((x, y, z), (-.2, 1, 0), (0, 0, 1)), circle(.018, 16), [(1.08, -.003), (1, .006), (.6, .013), (.34, .026), (.02, .028)], CH); tube([(x, y + .022, z), (x - .02, y + .30, z - .05), (x - .035, y + .72, z - .13)], .0024, ST, seg=6, res=3, radii=[1.4, 1, .6]); ball(.005, (x - .035, y + .723, z - .131), CH, seg=8)
    plate2(s, 'TIPPET', y=.560, w=.29, lift=.020); x, y, z = c['exhaust']; box((.018, .12, .004), (x, y + .10, z + .10), IR, r=.001); ring(.046, .006, (x, y, z + .10), IR, 'z', seg=18, n=6)
    inside(s, d, za, zy, zr_)

    # ---- the right side has no door: the same sheet, its frame and a pane that does not open
    old = {k: len(l) for k, l in BINS.items()}
    with right():
        door2(s, 'doorL', lambda a, b: (side(s, 'sideR', a, b, deep=.034), slats(s, a + .004, b - .004, 21)), card_tippet(s, False), frame_=PAINT(name='sideR'), hinges=False, latch=False, bead=CH); a, b = d['z0'] + .005, d['z1'] - .005; zF = lambda y: min(b - .010, s.zA(y) - .078); zE = lambda y: max(a + .010, s.zR(y) + .08); y1 = d['top'] - .012
        skin(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) - .0205, y, z])(lerp(zE(y) + .008, zF(y) - .008, u)))(lerp(s.belt - .02, y1 - .008, v)), 3, 3, (1, 0, 0), M('glass', '#c2d8d4', 'windowR'))
    for k in [k for k in BINS if k[0] == 'doorL']: BINS.setdefault(('shell', *k[1:]), []).extend(BINS.pop(k))
    door2(s, 'doorL', lambda a, b: (side(s, 'doorL', a, b, back=None, deep=.034), slats(s, a + .004, b - .004, 21), grip(frame((s.hw(a + .080, .860) + .0005, .860, a + .080), (1, 0, 0)), CH, .18, 'lever')), card_tippet(s, True), bead=CH)
    f = lid2(s, 'hood', ribs=((-.94, 0, .94), (.06, .94)), hinges=.62)
    with at('hood', 'hood'):
        for i in range(6): louvre(lambda a, b: s.top(a, b) + .002, 0, -.90 - i * .080, .72 - i * .012, d=.056)
    with at('hood'):
        for k in (1, -1):
            trim([v3(f(k * lerp(.80, .84, w), w)) - v3([0, .001, 0]) for w in span(.08, .84, 7)], (0, 1, 0), .012, .007, CH); p = v3(f(k * .68, .95)); T = frame(p, (0, 1, -.1), (0, 0, 1)); cup(T, oval(.040, .070, 3, 18), [(1.04, -.002), (1, .005), (.02, .006)], CH); sweep([T(0, .022, .006), T(0, .010, .016), T(0, -.022, .014), T(0, -.030, .007)], round_rect(.006, .018, .002, 2), CH, out=axes_(T)[2])
            hinge(v3(f(k * .60, .02)) + v3([0, .004, 0]), (1, 0, 0), CH, .075, .0065)
    # a bent water pipe with brass ends as bumper, a thin one over it; the same behind
    w, h, dd = s.S['bumperF']['size']; x, y, z = s.S['bumperF']['at']; q0 = [(-.46, -1.0), (-.44, -.60), (-.38, -.10), (-.26, .26), (-.12, .43), (0, .46), (.12, .43), (.26, .26), (.38, -.10), (.44, -.60), (.46, -1.0)]
    with at('bumperF'): tube([(a * w, y - .010 * abs(a), z + dd * b) for a, b in q0], .0235, M('metal', '#b9b2a2'), seg=12); tube([(a * w * .80, y + .062, z + dd * (b * .9 - .03)) for a, b in q0[2:9]], .0100, CH, seg=8); [ball(.0125, (k * .38 * w * .80, y + .062, z + dd * -.12), CH, seg=10) for k in (1, -1)]
    with at('bumperF', half=True):
        lathe([(.001, .010), (.018, .008), (.0265, .0), (.0265, -.040), (.024, -.042)], (w * .46, y - .005, z - dd * 1.02), CH, rot=(-90, 0, 0), seg=14); tube([(.205, y, z + dd * .37), (.185, y + .004, z - dd * .2), (.170, y + .006, z - dd * .92)], .015, IR, seg=8, res=3); [ring(.0245, .0050, (qx * w, y - .010 * qx, z + dd * qz), CH, 'x', seg=16, n=5) for qx, qz in ((.12, .43),)]
        for qa, qb in ((.26, .26), (.12, .43)): tube([(qa * w * .84, y, z + dd * qb), (qa * w * .80, y + .062, z + dd * (qb * .9 - .03))], .0075, CH, seg=7, res=1)
    x, y, z = s.S['lampL']['at']
    with at('lampL'): lathe([(.004, -.150), (.012, -.146), (.016, -.136), (.048, -.112), (.074, -.074), (.090, -.030), (.0965, .010), (.0975, .024)], (x, y, z), CH, 'z', seg=28, smooth_=60); sweep([(0, y + .098 + o, z + a) for a, o in ((-.06, -.016), (-.03, -.002), (.0, .004), (.03, .003))], [(-.004, -.007), (.006, -.003), (.006, .003), (-.004, .007)], CH, out=(0, 1, 0), sharp=60)
    lamp(s, 'lampL', .092, mat=CH, bulge=.024, peak=.030, bars=5, ribs=0, seat_=False); mirror2(s, .070, CH); shellchair(s, 'seatL', TAN); shellchair(s, 'seatBL', '#5e6b45')


def shellchair(s, slot, col):
    """bent plywood in one piece from the knees to the shoulders, two stuffed pads on it, brass nails round them, a frame of black iron; a slot in the back to carry it by"""
    x0, y0, z0 = s.S[slot]['at']; w, h, d = s.S[slot]['size']; B = y0 - h / 2; CH = BR(); W1, W2 = M('wood', '#a8703c'), M('wood', '#7d4f2a'); V, IR = M('leather', col), M('part', '#26231f'); X = w / 2 - .008
    P = [(.200, .196), (.192, .214), (.165, .224), (.08, .214), (-.02, .206), (-.075, .212), (-.108, .236), (-.124, .275), (-.136, .33), (-.155, .43), (-.176, .54), (-.192, .63), (-.202, .690), (-.206, .722)]; n = len(P) - 1; lean = math.atan2(.090, .47); fw = 0 if slot == 'seatL' else .020
    wd = lambda v: X * (1 - .10 * smooth(.35, .50, v) * smooth(.75, .55, v)) * (max(0, 1 - max(0, (v * n - (n - 2.6)) / 2.6) ** 3.2)) ** .42 if v < 1 else X * .32
    def sh(u, v): q = 1 - 2 * u; z, y = (float(np.interp(v * n, range(n + 1), [p[k] for p in P])) for k in (0, 1)); e = abs(q) ** 2.4; b = smooth(.42, .60, v); return [x0 + q * wd(min(v, .995)), B + y + .022 * e * (1 - b), z0 + z + .045 * e * b + fw * b]
    with at(slot):
        us = [0, .02, .08, .2, .35, .5, .65, .8, .92, .98, 1]; vs = sorted({*[i / n for i in range(n + 1)], .97, .985}); mid = v3([x0, B + .45, z0 + .12]); sheet(sh, us, vs, lambda p: mid - v3(p), W1, r=.003, deep=.012, back=W2)
        c1 = (x0, B + .212, z0 + .045); on1 = lambda x, y, z: (c1[0] + x, c1[1] + y + .016 * (abs(x) / X) ** 2.4, c1[2] + z); D = .290; f1, q1 = stuff([(-D / 2 + .006, .004), (-D / 2, .016), (-D / 2 + .014, .044), (-D * .2, .050), (D * .2, .056), (D / 2 - .030, .056), (D / 2 - .004, .040), (D / 2, .020), (D / 2 - .008, .004)], w * .82, on1, V, V, biscuits(3, (.36, .52, .68), .012, .018), 0, .006, q0=.16, q1=.84)
        t = lean; c2 = (x0, B + .475, z0 - .163 + fw); R = .185; on2 = lambda x, y, z: (c2[0] + x, c2[1] + y * cos(t) + z * sin(t), c2[2] - y * sin(t) + z * cos(t) + .034 * (abs(x) / X) ** 2.4); f2, q2 = stuff([(.008, -R), (.026, -R * .985), (.052, -R * .82), (.056, -R * .3), (.052, R * .4), (.044, R * .84), (.024, R * .99), (.008, R)], w * .78, on2, V, V, biscuits(3, (.28, .50, .72), .012, .018), 0, .006, q0=.10, q1=.90)
        for i in range(1, 3): [cup(frame(off(f_, (2 * i / 3 - 1) * q_, v, -.005), unit(v3(off(f_, (2 * i / 3 - 1) * q_, v, .01)) - v3(f_((2 * i / 3 - 1) * q_, v)))), circle(.0090, 9), [(1, 0), (.9, .005), (.5, .008), (.02, .009)], CH) for f_, q_, l in ((f1, q1, (.36, .52, .68)), (f2, q2, (.28, .50, .72))) for v in l]
        for k in (1, -1): [cup(frame(p, n_), circle(.0050, 7), [(1, -.002), (.8, .002), (.02, .0032)], CH) for p, n_ in [*[(v3(on1(k * w * .432, .005, z)), (0, 1, 0)) for z in span(-.12, .12, 7)], *[(v3(on2(k * w * .412, y, .006)), (0, .2, 1)) for y in span(-.15, .15, 8)]]]
        # iron: two hoops under the seat, a cross, feet with rubber; a brass knob where one folds the back
        yf = s.floor + .012; zf, zb = z0 + .150, z0 - .130; tube([(x0 - .160, B + .185, zf - .02), (x0 + .160, B + .185, zf - .02)], .0090, IR, seg=8, res=1); tube([(x0 - .160, B + .185, zb + .06), (x0 + .160, B + .185, zb + .06)], .0090, IR, seg=8, res=1)
        for k in (1, -1): tube([(x0 + k * .165, yf, zf + .02), (x0 + k * .162, B + .150, zf - .005), (x0 + k * .160, B + .185, zf - .03), (x0 + k * .160, B + .185, zb + .07), (x0 + k * .162, B + .150, zb + .035), (x0 + k * .165, yf, zb)], .0100, IR, seg=8, res=3); [cup(frame((x0 + k * .165, yf - .006, z_), (0, 1, 0), (0, 0, 1)), circle(.022, 14), [(1, -.004), (1, .004), (.7, .008), (.4, .014)], M('rubber', RUBBER)) for z_ in (zf + .02, zb)]; box((.016, .200, .030), (x0 + k * .150, B + .300, z0 - .131), IR, (-11, 0, 0), r=.003); [cup(frame((x0 + k * .150, y_, z0 - .142 - .018 * i), (0, 0, -1)), circle(.0085, 9), [(1, 0), (.8, .004), (.02, .006)], CH) for i, y_ in enumerate((B + .262, B + .360))]
        O = oval(.110, .030, 2.4, 20); g = lambda a, b: v3(sh(.5 - a / (2 * wd(.93)), .93)) + v3([0, b, .034 * b / .2]); rim(frame(v3(sh(.5, .930)) - v3([0, 0, .006]), (0, .2, -1)), O, [(-.003, -.004), (-.003, .009), (.004, .009), (.006, .006), (.006, -.004)], CH); cup(frame(v3(sh(.5, .930)) - v3([0, 0, .006]), (0, .2, -1)), O, [(1, .0085), (.02, .0085)], M('matte', '#15110d')); cup(frame(v3(sh(.5, .930)) + v3([0, 0, .0035]), (0, .2, 1)), O, [(1.05, -.002), (1.0, .003), (.95, .001), (.02, .001)], M('matte', '#15110d'))
        if slot == 'seatL': k = 1; p = v3([x0 - .165, B + .180, z0 - .06]); q = p + v3([-.030, .110, .045]); sweep([p, lerp(p, q, .5) + v3([-.010, 0, 0]), q], round_rect(.004, .038, .001, 1), M('cloth', '#3a332e'), out=(1, 0, 0)); box((.016, .056, .046), q + v3([-.004, .028, .012]), CH, (20, 0, 9), r=.004, seg=2); box((.007, .022, .030), q + v3([-.013, .030, .013]), M('plastic', '#a8302a'), (20, 0, 9), r=.002)


def card_tippet(s, opens):
    """hide above, oak boards below, brass between; a strap with a buckle to pull it shut, a canvas bag"""
    def f(d):
        a, b, inn, low = d['a'] + .012, d['b'] - .012, d['inn'], d['low']; yt = s.belt - .047; ym = .730; out = (-1, 0, 0); zs = s.cols(a, b, .11); us = [(z - a) / (b - a) for z in zs]; Z = lambda u: lerp(a, b, u); CH = BR(); LC, LT = M('leather', CREAM), M('leather', TAN); X = lambda z, y, o=0.: [inn(z, y, .058 + o), y, z]; T = lambda z, y, o=0.: frame(X(z, y, o), out)
        sheet(lambda u, v: X(z := Z(u), lerp(ym + .004, yt, v), .004 + .014 * smooth(0, .12, v) * smooth(1, .85, v)), us, [0, .04, .12, .3, .6, .85, .95, 1], out, LC, r=.005, deep=.016); [stitches([X(z, y, .0102) for z in zs], out, '#a08f6c', .014) for y in (ym + .022, yt - .016)]
        n = 5
        for i in range(n): sheet(lambda u, v: X(z := Z(u), lerp(lerp(low(z) + .004, ym - .004, i / n) + .0012, lerp(low(z) + .004, ym - .004, (i + 1) / n) - .0012, v), .004), [us[0], *us[1:-1:2], us[-1]], [0, 1], out, M('wood', grain(OAK, i + 90)), r=.003, deep=.012)
        trim([X(z, ym, .002) for z in zs], out, .016, .012, CH); trim([X(z, low(z) + .018, .002) for z in zs], out, .020, .010, CH)
        if opens: cup(T(d['wz'], d['wy'], .014), circle(.036, 22), [(1.04, -.006), (1, .005), (.86, .007), (.80, .004), (.30, .005)], CH); inner_handle(T(d['a'] + .20, .895, .018), CH)
        P0 = [X(z, .815 - .014 * sin(clamp((z - .19) / .24) * PI), .022 + .026 * sin(clamp((z - .19) / .24) * PI) ** .6) for z in span(.19, .43, 10)] if opens else [X(z, .850 - .014 * sin(clamp((z - .16) / .30) * PI), .022 + .026 * sin(clamp((z - .16) / .30) * PI) ** .6) for z in span(.16, .46, 10)]; sweep(P0, round_rect(.007, .030, .003, 2), LT, out=out); [cup(frame(p + v3([.004, 0, 0]), out), circle(.017, 14), [(1.05, -.010), (1, .006), (.7, .010), (.02, .011)], CH) for p in (v3(P0[0]), v3(P0[-1]))]
        za, zb = d['zm'] - .20, d['zm'] + .20; P = lambda u, v: X(z := lerp(za, zb, u), lerp(low(z) + .045, .600 - .014 * (1 - abs(2 * u - 1) ** 3), v), .012 + (.006 + .030 * v) * (1 - abs(2 * u - 1) ** 6) ** .5); sheet(P, [0, .02, .08, .25, .5, .75, .92, .98, 1], [0, .15, .5, .9, 1], out, M('cloth', '#b5a06f'), r=.004, deep=.010); piping([P(u, 1) for u in span(.01, .99, 12)], LT, .0055); sweep([v3(P(.5, v)) + v3([-.003, 0, 0]) for v in (.30, .7, 1)] + [X((za + zb) / 2, .625, .020)], round_rect(.004, .030, .001, 1), LT, out=out); box((.006, .030, .036), v3(P(.5, .66)) - v3([.006, 0, 0]), CH, r=.002)
    return f


class Oak(Board):
    """a plank, bowed a little like the window over it"""
    deep = .026
    def at(s, x, t): p = Board.at(s, x, t); p[2] += .050 * (1 - (x / s.H0) ** 2) * max(0, 1 - t / 2.2); return p


def inside(s, d, za, zy, zr_):
    """floor and the round hump over the front wheel that one rests the feet on; walls, dashboard, nets"""
    CH, ST, IR = BR(), M('metal', STEEL), M('part', IRON); LT, LC, LO = M('leather', TAN), M('leather', CREAM), M('leather', OLIVE); fl = s.floor; zc = s.zc; C = M('carpet', pile('#6a5a3a')); D = M('matte', '#3a332d'); zb = s.zd - .03; z1 = za - math.sqrt(zr_ ** 2 - (fl - zy) ** 2); W = lambda z, y: s.hw(z, y) - .026; zk = zc + .045; a0 = math.acos((za - z1) / zr_); a1 = math.acos((za - zk) / zr_)
    sheet(lambda u, v: [(1 - 2 * u) * W(lerp(zb + .02, z1, v), fl), fl + .004, lerp(zb + .02, z1, v)], [0, .01, .5, .99, 1], [0, .02, .25, .5, .75, 1], (0, 1, 0), C, r=.004, deep=.008); skin(lambda u, v: [(1 - 2 * u) * W(lerp(zb, z1, v), fl), fl - .028, lerp(zb, z1 - .02, v)], 2, 4, (0, -1, 0), M('part', '#3f3732'))
    hump = lambda a, r: (zy + sin(a) * r, za - cos(a) * r); xw = lambda z, y: W(min(z, s.zf - .02), max(y, .30)); skin(lambda u, v: (lambda p: [(1 - 2 * u) * xw(p[1], p[0]), p[0], p[1]])(hump(lerp(a0, a1, v), zr_ + .004)), 4, 5, (0, 1, -1), C)
    skin(lambda u, v: (lambda p: [(1 - 2 * u) * xw(p[1], p[0]), max(p[0], .23), p[1]])(hump(lerp(.05, PI - .55, v), zr_ - .006)), 6, 18, lambda p: (0, zy - p[1], za - p[2]), D); yh = hump(a1, zr_)[0]; top = s.ft(zk) - .045
    for e, m in ((1, M('matte', PRIMER)), (-1, LO)): skin(lambda u, v, e=e: [(2 * u - 1) * W(zk, lerp(yh - .01, top, v)), lerp(yh - .01, top, v), zk + .008 * e], 4, 4, (0, 0, e), m)
    for i in range(9): z = lerp(-.60, .655, i / 8); sheet(lambda u, v: [(1 - 2 * u) * (.40 - .08 * smooth(.2, .7, z)), fl + .017, z + (v - .5) * .070], [0, 1], [0, 1], (0, 1, 0), M('wood', grain('#94683c', i + 30)), r=.003, deep=.012)       # a grating of boards to stand on
    for k in (1, -1): trim([(k * (.41 - .08 * smooth(.2, .7, z)), fl + .004, z) for z in span(-.64, .69, 6)], (0, 1, 0), .016, .015, CH)
    for i in range(5): y, z = hump(lerp(a0 + .28, a1 - .20, i / 4), zr_ + .004); n = unit(v3([0, y - zy, z - za])); trim([v3([x, y, z]) for x in (-.24, .24)], n, .016, .008, M('rubber', '#24211f'))
    # back wall: quilted hide to the edge of the shelf, oak rail, a net for hats under the window
    yt = .915; ww = lambda y: s.hw(zb, y) - .034; skin(lambda u, v: [(2 * u - 1) * ww(lerp(fl, yt, v)), lerp(fl, yt, v), zb + .010 + .012 * abs(sin(u * 9 * PI)) ** .5 * (1 - abs(2 * v - 1) ** 10)], sorted({*[(i + q) / 9 for i in range(9) for q in (0, .15, .5, .85)], 1}), [0, .06, .5, .94, 1], (0, 0, 1), LO); skin(lambda u, v: [(2 * u - 1) * (s.hw(zb, lerp(.29, .91, v)) - .03), lerp(.29, .91, v), zb - .009], 4, 3, (0, 0, -1), M('matte', PRIMER))
    X_ = s.up(zb + .06, s.belt) - .050; sweep([(x, yt + .008, zb + .049) for x in span(-X_, X_, 8)], round_rect(.026, .040, .008, 3), M('wood', '#8a5a30'), out=(0, 1, 0)); bk = lambda u, v: [(1 - 2 * u) * (s.up(s.zd, 1.0) - .055), lerp(yt + .02, 1.115, v), s.zR(lerp(yt + .02, 1.115, v)) + .036 - .028 * (1 - (1 - 2 * u) ** 2)]; sheet(bk, 6, [0, .05, .5, .95, 1], (0, 0, 1), LC, r=.004, deep=.008)
    with half():
        # the tall walls behind the door: hide over oak, a brass hook, a belt reel; the kick panel in front
        a, b = lambda y: s.zR(y) + .045, d['z0'] - .062; up_ = lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) - .034 - .008 * (1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * v - 1) ** 8), y, z])(lerp(a(y), b, u)))(lerp(.965, s.yg - .035, v)); sheet(up_, [0, .04, .15, .5, .85, .96, 1], [0, .03, .1, .5, .9, .97, 1], (-1, 0, 0), LC, r=.004, deep=.010); q = [(.06, .04), (.94, .04), (.94, .96), (.06, .96), (.06, .04)]; [stitches([v3(up_(lerp(p[0], r[0], t), lerp(p[1], r[1], t))) - v3([.001, 0, 0]) for t in span(0, 1, 5)], (-1, 0, 0), '#a08f6c', .016) for p, r in zip(q, q[1:])]
        dn = lambda u, v: (lambda z: [s.hw(z, .7) - .040, lerp(max(fl + .02, s.under(z) + .02), .945, v), z])(lerp(zb + .02, b + .02, u)); sheet(dn, 5, 3, (-1, 0, 0), M('wood', '#8f5d33'), r=.004, deep=.010); trim([v3(up_(u, 0)) + v3([-.001, -.006, 0]) for u in span(0, 1, 5)], (-1, 0, 0), .016, .010, CH)
        p = v3(up_(.62, .90)); cup(frame(p, (-1, 0, 0)), circle(.017, 14), [(1.05, -.003), (1, .004), (.7, .007), (.02, .008)], CH); tube([p, p + v3([-.030, -.004, 0]), p + v3([-.042, -.022, 0]), p + v3([-.036, -.040, 0]), p + v3([-.050, -.052, 0])], .0052, CH, seg=7, res=3); ball(.0075, p + v3([-.050, -.053, 0]), CH, seg=8)
        kk = lambda u, v: (lambda z: [s.hw(z, .7) - .048, lerp(max(.56, s.under(z) + .02), s.belt - .13, v), z])(lerp(d['z1'] + .055, zk - .010, u)); sheet(kk, 3, 3, (-1, 0, 0), LO, r=.004, deep=.010); sillplate(s, d, CH)
    # nets on both walls over the seats behind
    for k in (1, -1): nt = lambda u, v: (lambda z, y: [k * (s.up(z, y) - .048 - .040 * sin(v * PI * .5 + .0) * (1 - abs(2 * u - 1) ** 6)), y, z])(lerp(-.58, -.20, u), lerp(1.02, 1.13, v)); gauze(nt, 18, 6, M('cloth', '#d8c9a2'), w=.0028); tube([nt(u, 1) for u in span(0, 1, 7)], .0050, LT, seg=6, res=1); tube([nt(u, 0) for u in span(0, 1, 5)], .0040, LT, seg=6, res=1)
    dash_tippet(s); yu = s.belt - .176; footwell(s, zk, yu, -1, heater=(.335, .640, .200, .100, .105), W=lambda z, y: s.hw(z, y) - .06, name='WARM', tin='#5b5a3a', fuse=(-.330, .720, zk - .030)); visor(s, .24, .32, LT, THREAD, h=.120); visor(s, -.24, .32, LT, THREAD, h=.120, mirror=True)
    [pull((x, yu + .005, zc - .125), w_, l=.045) for x, w_ in ((.250, 'CHOKE'), (.150, 'AIR'))]


def dash_tippet(s):
    """an oak plank between two rolls of hide, brass all round: radio on the left, a cupboard on the right, a clock, a holder for a pass"""
    zc, yd = s.zc, s.belt; CH = BR(); LT, LO = M('leather', TAN), M('leather', OLIVE); rx, ry = .335, yd - .106; oak = M('wood', '#a06a38')
    P = [(zc + .010, yd - .010), (zc - .040, yd - .006), (zc - .090, yd + .000), (zc - .130, yd + .002), (zc - .158, yd - .004), (zc - .174, yd - .018), (zc - .176, yd - .034), (zc - .167, yd - .047), (zc - .156, yd - .051), (zc - .154, yd - .060), (zc - .154, yd - .072), (zc - .153, yd - .106), (zc - .152, yd - .140), (zc - .151, yd - .152), (zc - .156, yd - .156), (zc - .164, yd - .166), (zc - .158, yd - .178), (zc - .140, yd - .184), (zc - .080, yd - .186)]
    b = Oak(s, P, 8, keep=(.040, .030), radio=(rx, ry), bow=.016); b.part(0, 8, LO, r=.004); b.part(8, 14, oak, r=.002); b.part(14, 18, LT, r=.003); b.seam(3.4, THREAD); b.seam(6.6, THREAD); b.line(8.3, CH, .009, .006); b.line(13.6, CH, .009, .006)
    b.slot(CH); b.lidded(-.375, ry, .215, .070, M('wood', '#8a5629'), o=.004); [hinge(b.on(-.375 + k * .075, ry - .037, .007), (1, 0, 0), CH, .030, .0040) for k in (1, -1)]; T = b.T(-.375, ry - .010, .0075); cup(T, oval(.090, .026, 2.6, 18), [(1.05, -.003), (1, .002), (.02, .0022)], CH); letters('Tippet', .015, frame(T(0, 0, .002), axes_(T)[2]), M('matte', '#2a2016'), deep=.0006, fat=.0003)
    for k, x in ((1, .205), (1, .175), (-1, -.205), (-1, -.235)): b.knob(x, ry + .016, .0095, '#e2d6b8' if x in (.205, -.235) else '#1d1a18', CH); b.knob(x, ry - .020, .0095, '#8d3a2c' if x == .205 else '#e2d6b8', CH)
    b.hood(LO, M('leather', '#241f1a'), lip=.032, chrome=CH, thread=THREAD); b.tray(M('wood', '#94602f'), LT, y=.735, z=zc - .150)
    p = b.Ts(.335, 1.9, .0005); gille(p, .165, .042, CH, n=4); q = b.at(-.32, 2.4); tube([q + v3([-.05, .002, 0]), q + v3([-.05, .040, .010]), q + v3([.05, .040, .010]), q + v3([.05, .002, 0])], .0035, CH, seg=6, res=2); sheet(lambda u, v: q + v3([(.5 - u) * .088, .004 + .062 * v, .004 + .016 * v]), 1, 1, (0, .2, -1), M('matte', '#d9cba4'), r=.001, deep=.002, back=M('matte', '#d9cba4')); letters('PASS', .017, frame(q + v3([0, .040, .0120]), (0, .24, -1)), M('matte', '#7a2f22'), deep=.0006, fat=.0003)


if __name__ == '__main__': run()
