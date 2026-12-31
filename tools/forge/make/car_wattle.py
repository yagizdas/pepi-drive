import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_nettle import *
CARS.pop('nettle', None)


@car
def wattle():
    """a small electric box, an idea of the future from 1974 that a family took on holiday: a cube like a worn piece of soap with wood on its sides, round eyes at the ends of a line of light, a smile, an awning on the roof; inside mustard checks, cream and walnut"""
    ENDZ = -1.830; DARKG = '#1d2022'; G = M('plastic', '#2f3335'); INK = M('plastic', '#101213'); CH = M('chrome', '#dedbd2'); ST = M('metal', STEEL); WAL = M('wood', '#a8764c'); WAL2 = M('wood', '#8a6a52'); ASH = M('wood', '#e2bd8a'); TIM = M('matte', '#d3aa70'); CRE = '#e4d8bb'; MUS = '#d49a45'; OLI = '#4c5642'; BRO = '#6d543c'; CREL = M('leather', CRE); PLA = M('plaid', MUS); LIN = '#e6dcc4'; CAR_ = M('carpet', BRO)
    s = Form('wattle', zr=ENDZ, corner=.12, round=.42, flare=.008, flareW=.10, roll=2.1, drop=.075, crown=.026, tuckIn=.05, barrel=.022, np=3.4, nm=1.9, nose=[[0, 1], [.030, .955], [.062, .84], [.078, .62], [.074, .35], [.035, 0]], swage=[(.832, .015, .026), (.415, .011, .10)], gutter=.125, roofE=.66, roofP=3.2, roofQ=2.0, bowF=.06, bowR=.035, roofR=0, bowG=.095, tail=[[.03, 1], [.03, 0]])
    c = s.c; H = s.H; dF, dB = s.doors['L']; af, ab = s.arches; N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); FR = (0, 0, 1)
    R = Rear(s, [(.23, ENDZ + .02), (.45, ENDZ), (.95, ENDZ), (1.48, ENDZ + .038), (1.60, ENDZ + .055)], [(.23, .020), (.45, .044), (.9, .052), (1.3, .046), (1.6, .03)], 3.2, 2.); E = lambda x, y, o=0.: v3(R.x(x, y)) - v3([0, 0, o])
    ends(s, nose=False, tail=False); valance(s, 1, '#24282a'); valance(s, -1, '#24282a'); roofpanel(s, liner=LIN, gutter=False); chassis(s, pipe=False); wipers(s, n=1, col='#1c1d1f'); wiper_feet(s, 1); screen(s, 'windscreen', chrome=True, seal=.016, belly=.03); cant(s, LIN); surround(s, '#cfc3a6')
    CL = [(-.008, -1.4), (-.011, .3), (-.007, 1.), (.006, 1.15), (.013, .7), (.015, -.3)]
    with half():
        pillar_trim(s, '#cfc3a6', w=.058); gutter(s, CH); shut(s, (dF['z0'] + dB['z1']) / 2); shut(s, dF['z1']); shut(s, dB['z0']); flank(s, 'fenderL', dF['z1'], s.zf, low=.30); flank(s, 'quarterL', s.zr, dB['z0'], back='#4a4f52', low=.30)
        for a in s.arches: arch(s, a, lip=0, lining='#22282a')
        cladding(s, af, .014, CL, CH, zlo=dF['z1'] + .004, n=13); cladding(s, ab, .014, CL, CH, zhi=dB['z0'] - .004, n=13); kick(s, af, s.zc + .04, CAR_); kick(s, ab, s.zr, CAR_, -1)
        rocker(s, ab[0] + ab[2] - .03, af[0] - af[2] + .03, G); pillarA(s, w=.060, d=.070, y0=s.ft(s.zc) - .02); y = s.sill + .012; sweep([(s.hw(z, y) + .004, y, z) for z in span(ab[0] + ab[2] + .02, af[0] - af[2] - .02, 6)], [(-.006, -.010), (.004, -.007), (.006, 0), (.004, .007), (-.006, .010)], CH, sharp=30)
        fz = c['fillers']['fuel']['at'][2]
        for za, zb in ((s.zr + .10, fz - .118), (fz + .118, dB['z0'] - .006), (dF['z1'] + .006, s.zf - .12)):                                        # the upper stick goes on from nose to tail
            sweep([(s.hw(z, .795) + .0035, .795, z) for z in s.cols(za, zb, .16)], [(-.004, -.017), (.008, -.017), (.011, -.013), (.011, .013), (.008, .017), (-.004, .017)], ASH, sharp=50); [cyl(.0065, .003, (s.hw(z, .795) + .0145, .795, z), ST, 'x', seg=7) for z in (za + .02, zb - .02)]
        quarter_window(s, dB['z0'] - .004, R, s.ft(-1.4) - .02, [(-1.635, s.belt + .065), (-1.615, s.yg - .06), (-1.035, s.yg - .06), (-1.035, s.belt + .065)], .085, back='#d8ccb0', sz=.013, chrome=CH)
        jamb(s, (dF['z0'] + dB['z1']) / 2); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05); z = (dF['z0'] + dB['z1']) / 2; sweep([(s.up(z, y) - .050, y, z) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .062, .012, 2), M('plastic', '#cfc3a6'))
        x = lambda y, z: s.up(z, y)
        for i in range(5): y = 1.36 - i * .030; za = R.z(y) + .070; box((.007, .010, .040 + .010 * i * 0), (x(y, za) + .002, y, za), CH, (0, 0, 8), r=.002)                 # air out of the cabin
        for a in (af, ab): z = a[0] - a[2] - .006; sheet(lambda u, v: [.67 + .175 * u, .325 - .150 * v, z - .010 - .030 * v * v], 1, [0, .5, 1], FR, M('rubber', '#1b1b1c'), r=.003, deep=.006, back=M('rubber', '#1b1b1c')); box((.17, .020, .010), (.755, .318, z - .008), M('part', IRON), r=.002); lathe([(.001, .004), (.018, .003), (.020, 0)], (.755, .235, z - .022), M('plastic', '#c04a30'), '-z', seg=12)
    fillerboss(s, CH)
    # the roof: bright rails with dark feet, a rolled awning in stripes on the left one, a lamp under it
    rx = .60; b = lambda z: s.roof(0, clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))[1]; ry = lambda z: s.roof(rx / s.up(z, s.yg), clamp((z - s.roof(.8, 0)[2]) / (s.roof(.8, 1)[2] - s.roof(.8, 0)[2])))[1]
    with half():
        sweep([(rx, ry(z) + o, z) for z, o in ((-1.52, .008), (-1.46, .040), (-1.36, .052), (-.9, .052), (-.4, .052), (.1, .052), (.26, .052), (.36, .040), (.42, .008))], round_rect(.018, .024, .008, 2), CH, out=(0, 1, 0))
        for z in (-1.44, -.90, -.35, .20, .37): box((.030, .044 if -1.4 < z < .3 else .030, .060), (rx, ry(z) + (.022 if -1.4 < z < .3 else .010), z), G, r=.007, seg=2)
    def awn(u, v): t = v * TAU; z = lerp(-1.30, .22, u); r_ = .046 * (1 - .10 * abs(sin(u * 3 * PI)) ** .3 * 0); return [rx + .078 + r_ * cos(t), ry(-.5) + .052 + r_ * sin(t), z]
    nA = 19
    for i in range(nA): skin(lambda u, v, i=i: awn((i + u) / nA, v), 1, 14, lambda p: (p[0] - rx - .078, p[1] - ry(-.5) - .052, 0), M('cloth', '#f0e6cc' if i % 2 else '#c8633a'))
    ax, ay_ = rx + .078, ry(-.5) + .052
    for z, d_ in ((-1.30, -1), (.22, 1)): lathe([(.050, -.012), (.050, .010), (.040, .016), (.001, .017)], (ax, ay_, z), G, 'z' if d_ > 0 else '-z', seg=18)
    for z in (-1.05, -.54, -.03): ring(.0485, .0045, (ax, ay_, z), M('leather', '#6a4327'), 'z', seg=18, n=5); box((.050, .010, .030), (rx + .020, ay_ + .008, z), G, r=.002); box((.022, .008, .018), (ax + .018, ay_ + .046, z), CH, (0, 0, -22), r=.002)
    # the face: round eyes at the ends of a line of light, below it a mouth that smiles
    y0, y1 = .632, .806; up_ = lambda x: .572 - .020 * (1 - (x / .34) ** 2); lo_ = lambda x: .500 + .040 * abs(x / .30) ** 2.4; mouth = [(x, up_(x)) for x in span(-.33, .33, 12)] + [(x, lo_(x)) for x in span(.30, -.30, 12)]
    nf = lambda u, v: s.nose(u * 2 - 1, v); L = [noseuv(s, *p) for p in rounded([(-.735, y0), (.735, y0), (.735, y1), (-.735, y1)], .080, 8)]; L2 = [noseuv(s, *p) for p in mouth]
    pressed(nf, ACROSS, [0, .02, .08, .18, .30, .42, .52, .60, .72, .82, .90, .95, .985, 1], (0, .3, 1), M('paint', '#ffffff', 'nose'), holes=[L, L2], deep=.016, lip=.060, r=.006, back=M('matte', PRIMER))
    skin(lambda u, v: N((u * 2 - 1) * .742, lerp(y0 - .004, y1 + .004, v), -.056), 16, 2, FR, M('matte', '#0c0d0e')); skin(lambda u, v: N((u * 2 - 1) * .36, lerp(.49, .59, v), -.050), 6, 2, FR, M('matte', '#0c0d0e'))
    for l, w_ in ((L, .0062), (L2, .0045)): sweep([v3(nf(*p)) for p in l], [(-.006, -w_), (.004, -w_ * .9), (.007, -w_ * .3), (.007, w_ * .4), (.003, w_), (-.006, w_)], CH, out=FR, closed=True, sharp=60)
    for i in range(3): sweep([N(x, lerp(lo_(x), up_(x), (i + 1) / 4), -.018) for x in span(-.27 - .012 * i, .27 + .012 * i, 8)], round_rect(.018, .0055, .002, 1), CH, out=FR)
    for x in (-.18, 0, .18): sweep([N(x, y, -.030) for y in (.502, .568)], round_rect(.02, .006, .002, 1), INK, out=FR)
    sheet(lambda u, v: N((u * 2 - 1) * .528, lerp(y0 + .030, y1 - .030, v), -.014 - .010 * sin(v * PI)), 14, [0, .2, .4, .6, .8, 1], FR, INK, r=.003, deep=.03)
    for y in (y0 + .042, y1 - .042): sweep([N(x, y, -.0155) for x in span(-.526, .526, 12)], [(-.004, -.0035), (.003, -.0030), (.004, 0), (.003, .0030), (-.004, .0035)], CH, out=FR, sharp=30)
    sheet(lambda u, v: N((u * 2 - 1) * .500, .7025 + v * .033, -.0150), 14, 1, FR, M('plastic', '#dfe8e8'), r=.003, deep=.008); skin(lambda u, v: N((u * 2 - 1) * .498, .7040 + v * .030, -.0118), 14, 1, FR, M('glow', '#eafcff', 'glow:front')); [sweep([N(x, y, -.0130) for y in (.703, .735)], round_rect(.003, .003, .001, 1), INK, out=FR) for x in span(-.45, .45, 12)]
    for x in (-.32, .32): box((.03, .05, .040), N(x, .72, -.0425), INK, r=0)
    p = N(0, .858, .001); lathe([(.001, .006), (.026, .006), (.034, .0025), (.036, -.006)], p, CH, rot=(62, 0, 0), seg=22); lathe([(.001, .0078), (.021, .0076), (.023, .005)], p, M('plastic', '#c04a30'), rot=(62, 0, 0), seg=18); words('W', .030, p + v3([0, .0040, .0078]), CH, .0010, rot=(-28, 0, 0), bold=.0012)                                 # an enamel button
    with half(): q = N(.625, .556, .002); pad((.090, .036, .024), q, CH, (0, 14, 0), r=.4, n=3); pad((.078, .026, .026), q + v3([.0008, 0, .003]), M('plastic', '#d08a34'), (0, 14, 0), r=.4, n=3)
    # the back: three round lenses one above the other on each corner
    yb = .58; W = curve([(.58, .700), (.85, .694), (.98, .640), (1.52, .585)]); hatch_body(s, R, yb, W, '#4a4f52', .310)
    with half():
        C_ = lambda y, o=0.: (lambda p, n_: p + n_ * o)(v3(R.at(.948, y)), unit(v3([.62, 0, -.78]))); ry_ = math.degrees(math.atan2(.62, -.78)); ends_ = [C_(y, .004) for y in span(.612, .912, 12)]; sweep(ends_, [(-.030, -.048), (.004, -.046), (.010, -.038), (.010, .038), (.004, .046), (-.030, .048)], INK, out=(.62, 0, -.78), sharp=50)
        for y, col, gl, lit in ((.856, '#c9822c', None, None), (.762, '#8a231b', 'tail', '#ff3b26'), (.668, '#9a2c20', 'stop', '#ff7a5a')):
            p = C_(y, .012); rt = (90, ry_, 0); T = lambda pts, m, sg=20: lathe(pts, p, m, rot=(90, ry_, 0), seg=sg, smooth_=50); T([(.0445, -.004), (.0445, .006), (.040, .010), (.0365, .006)], CH, 22); T([(.037, .005), (.034, .013), (.024, .019), (.012, .021), (.001, .0215)], M('plastic', col)); [T([(r_, .0205 - .0002 * i), (r_ - .003, .0225 - .0045 * i * i / 4)], M('plastic', shade(col, .72))) for i, r_ in ((0, .012), (1, .022))]
            if gl: T([(.0375, .007), (.0345, .015), (.024, .021), (.012, .023), (.001, .0235)], M('glow', lit, 'glow:' + gl))
    on_ = s.on; s.on = lambda e, x, y: list(R.x(x, y)) if e == 'tail' else on_(e, x, y); number_plate(s, 'WATTLE', y=.505, w=.30, lift=.022); q = E(0, .505); box((.27, .060, .030), (0, .500, q[2] + .002), G, r=.003); box((.05, .020, .044), (0, .562, q[2] - .004), CH, r=.003); s.on = on_
    with half(): q = E(.52, .505); pad((.10, .034, .014), q + v3([0, 0, -.003]), M('plastic', '#7c211b'), (0, -6, 0), r=.3, n=2)
    # boot: a slatted deck in ash, two blankets rolled up in their straps, a wall of cream behind the seats
    yD = .894; sheet(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(ENDZ + .055, -1.125, v), .85) - .055), yD, lerp(ENDZ + .055, -1.125, v)], [0, .03, .5, .97, 1], [0, .03, .5, .97, 1], (0, 1, 0), CAR_, deep=.022, back=M('matte', '#3d3328'))
    for i in range(6): box((1.30 - .015 * i, .010, .050), (0, yD + .005, -1.185 - i * .098), ASH, r=.003)
    for i, (z, col, r_) in enumerate(((-1.36, '#c98a4a', .062), (-1.485, '#7a8f7a', .056))):
        lathe([(.001, -.310), (r_ * .5, -.312), (r_ * .94, -.300), (r_, -.27), (r_, -.10), (r_ * .97, 0), (r_, .10), (r_, .27), (r_ * .94, .300), (r_ * .5, .312), (.001, .310)], (.02 - .05 * i, yD + .010 + r_, z), M('plaid', col), 'x', seg=18); [ring(r_ * 1.0, .0045, (.02 - .05 * i + k * .17, yD + .010 + r_, z), M('leather', '#6a4327'), 'x', seg=18, n=5) for k in (1, -1)]
    tube([(.19, yD + .134, -1.36), (.17, yD + .165, -1.40), (-.10, yD + .165, -1.42), (-.15, yD + .134, -1.37)], .007, M('leather', '#6a4327'), seg=6)
    for d, m in ((1, CREL), (-1, CAR_)): skin(lambda u, v, d=d: [(1 - 2 * u) * (s.hw(-1.12, .6) - .07), lerp(s.floor, yD - .006, v), -1.12 + d * .008], 2, 2, (0, 0, d), m)
    pad((.040, .050, .13), (0, b(-1.45) + .016, -1.45), G, (6, 0, 0), r=.6, n=3)
    # ---- inside
    room(s, ENDZ + .03, BRO, mats_='#54402d', rib=False, bind=M('leather', '#c9a56a'), sill=M('metal', '#c9c5b8')); footwell(s, CAR_, BRO, kick_=CREL, col='#6a6455', flap='#c04a30')
    CON = M('leather', '#d9cba9'); yc = ridge_box(s, -.42, .415, .250, lambda z: .175 - .045 * smooth(.05, .24, z), CON, ramp=.05)            # between the seats a box with a lid of walnut, before it a tray and two cups
    sheet(lambda u, v: [(v - .5) * .205, yc(-.15) + .010 + .006 * sin(v * PI), lerp(-.345, .025, u)], [0, .05, .5, .95, 1], [0, .08, .3, .5, .7, .92, 1], (0, 1, 0), WAL, r=.005, deep=.014); sweep([(x, yc(-.15) + .003, z) for x, z in ((-.106, -.349), (.106, -.349), (.106, .029), (-.106, .029))], round_rect(.008, .006, .002, 1), CH, out=(0, 1, 0), closed=True); pad((.030, .012, .040), (0, yc(-.15) + .012, .036), CH, r=.4, n=2)
    for k in (1, -1): lathe([(.030, -.001), (.034, .002), (.0345, .010), (.031, .011), (.029, .004), (.001, .003)], (k * .048, yc(.32), .335), INK, seg=16)
    handbrake((0, yc(.17) + .004, .115), l=.21, deg=20, grip='#3b2a1c')
    RAD = (-.262, .845); D = Dash(s, [(-.030, .012), (.030, .014), (.080, .018), (.140, .018), (.186, .010), (.206, -.006), (.208, -.022), (.196, -.030), (.198, -.034), (.207, -.116), (.200, -.120), (.216, -.126), (.236, -.140), (.246, -.166), (.238, -.196), (.214, -.216), (.150, -.230), (.080, -.238)], [(0, 7, M('leather', OLI), 1), (7, 10, WAL, 1), (10, 17, CREL, 1)], 7, RAD, xs=(-.40, -.70), bezel=CH, bow=.020)
    stitches([v3(D.f(q, 4.1)) + v3([0, .002, -.001]) for q in span(-.96, .96, 14)], M('plastic', '#d8c48c')); stitches([v3(D.f(q, 13.5)) + v3([0, .001, -.002]) for q in span(-.96, .96, 14)], M('plastic', '#a8794a')); binnacle(s, OLI, lip=.030, kind='leather', chrome=True, seam='#d8c48c')
    for y in (.8865, .8035): D.line(y, .002, [(-.002, -.0028), (.002, -.002), (.0026, 0), (.002, .002), (-.002, .0028)], CH)
    glovebox(D, -.560, .845, .270, .066, WAL); vent(D.at(.040, .846), .118, .050, 4, CH, slat='#3a3a36', knob='#e4d8bb'); vent(D.at(.722, .846), .070, .050, 4, CH, slat='#3a3a36', knob='#e4d8bb'); gauge(D.at(-.098, .846), .034, face='#efe6cf', ink='#2a241c', hand='#c04a30', turn_=60, second=305, rim=CH)
    p = D.at(-.742, .846); vent(p, .044, .050, 4, CH, slat='#3a3a36', knob='#e4d8bb')
    y = .766; p = D.at(.030, y); p.box((.150, .030, .004), 0, 0, .001, INK, r=.003); [(p.box((.128, .003, .002), 0, e, .0035, M('matte', '#d8d0b8'), r=0), p.box((.010, .012, .012), a, e, .006, M('plastic', c_), r=.002)) for a, e, c_ in ((-.034, .007, '#3d6f9a'), (.028, -.007, '#c04a30'))]       # warm and cold
    for i, (x, col) in enumerate(((-.085, CRE), (-.125, CRE), (-.165, '#c04a30'))): rocker_(D.at(x, y), .024, .026, '#3b3a35', col, on_=i == 1)
    p = D.at(-.262, y + .004); p.frame(.110, .024, .006, BEAD(.002, .003), CH); p.box((.104, .020, .004), 0, 0, .001, M('plastic', '#3b3a35'), r=.002); p.box((.030, .006, .010), 0, .002, .006, CH, r=.002)            # ash tray
    p = D.at(-.560, y + .002); pts = [D.on(x, y + .002, -.004 - .030 * min(1, 5 * t, 5 - 5 * t) * -1) for t in span(0, 1, 8) for x in (lerp(-.44, -.68, t),)]; tube(pts, .0095, CREL, seg=8, res=1); [lathe([(.016, 0), (.015, .006), (.010, .009)], D.on(x, y + .002, 0), CH, '-z', seg=12) for x in (-.44, -.68)]
    p = D.at(.70, y); [pull(D.at(x, y), .011, CRE) for x in (.63, .70)]
    x0, x1 = -.17, -.74; zS = lambda v: lerp(s.zc - .03, s.zc - .215, v); yS = s.belt - .338; sheet(lambda u, v: [lerp(x0, x1, u), yS + .036 * smooth(.86, 1, v), zS(v)], [0, .02, .5, .98, 1], [0, .5, .85, .93, 1], (0, 1, 0), CREL, r=.004, deep=.010, back=M('matte', '#4a4032')); sweep([(x, yS + .040, zS(1) - .001) for x in span(x0, x1, 6)], round_rect(.012, .016, .004, 2), TIM, out=(0, 1, 0)); [box((.010, .080, .16), (x, yS + .030, s.zc - .11), CREL, r=.003) for x in (x0, x1)]          # a shelf with a wooden lip
    box((.17, .012, .11), (-.40, yS + .010, s.zc - .13), M('plastic', '#c8b98a'), (0, 8, 0), r=.002); box((.15, .010, .10), (-.41, yS + .021, s.zc - .13), M('matte', '#a8452f'), (0, -5, 0), r=.002); box((.10, .001, .02), (-.41, yS + .0265, s.zc - .12), M('matte', '#efe6cf'), (0, -5, 0), r=0)                                    # a map and a book of games
    visors(s, M('leather', '#d9cba9'), clip='#cfc3a6', card='#b8d0c0'); lz = -.12; dome((0, b(lz) - .046, lz), r=.056)
    for z in (-1.02, -.52, .30): sweep([(q * s.up(z, s.yg) * .90, s.roof(q * .90, clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))[1] - .0440, z) for q in span(-1, 1, 10)], [(-.002, -.006), (.004, -.004), (.004, .004), (-.002, .006)], M('leather', '#cfbf9b'), out=(0, -1, 0))
    with half(): handle_over(s, -.46, col='#cfc3a6'); handle_over(s, .50, col='#cfc3a6')
    for sl, d in (('doorL', dF), ('doorBL', dB)):
        L_ = Leaf(s, sl, capping=WAL, w=.028); L_.calm = None; za, zb = d['z0'], d['z1']; front = sl == 'doorL'; hy = L_.hy; zm = L_.zm
        with at(sl):
            planked(s, za + .010, zb - .010, .435, .795, WAL2, ASH, posts=(zm + (.0 if front else .05),)); bow_handle(s, za + .125, .855 if s.ft(za) > .90 else .845, l=.15)
            cladding(s, af if front else ab, .014, CL, CH, n=7, **({'zhi': dF['z1'] - .006} if front else {'zlo': dB['z0'] + .006})); X = lambda z, y: s.up(z, y)
            L_.board(CREL); L_.pad(za + .030, zb - .030, lambda z: max(hy - .185, L_.low(z) + .09), hy + .070, PLA, puff=.012, nu=[0, .02, .06, .25, .5, .75, .94, .98, 1], nv=[0, .07, .3, .5, .7, .93, 1]); L_.rail(hy + .078, [(-.002, -.0035), (.003, -.002), (.003, .002), (-.002, .0035)], CH, za + .028, zb - .028)
            L_.arm(CREL, zm - .19, zm + .12, hy - .066, deep=.062, h=.050, o=.070); L_.rose(CH); L_.lever(za + .150, hy + .030, cup=M('plastic', '#3b3a35'), o=.068)
            lo = max(L_.low(zm - .2), L_.low(zm + .1)); pa, pb = za + .05, (zb - .30 if front else zb - .05); pa = pa if front else za + .32; y_ = lambda v: lerp(max(L_.low(pa), L_.low(pb)) + .012, max(L_.low(pa), L_.low(pb)) + .115, v)                                           # a bin for picture books, with a wooden edge
            sheet(lambda u, v: (lambda z: [L_.inn(z, y_(v), .066) - .034 * smooth(0, .05, u) * smooth(1, .95, u) * (.75 + .25 * v), y_(v), z])(lerp(pa, pb, u)), [0, .02, .05, .3, .7, .95, .98, 1], [0, .3, .7, 1], (-1, 0, 0), CREL, r=.003, deep=.008, back=M('leather', '#a89a78')); sweep([(L_.inn(z, y_(1), .066) - .036, y_(1) + .002, z) for z in span(pa + .02, pb - .02, 4)], round_rect(.010, .014, .003, 1), TIM, out=(-1, 0, 0))
            if front: L_.speaker(zb - .135, max(hy - .245, L_.low(zb - .135) + .05), .045, col='#3b3a35', rim=CH, o=.060)
    lid(s, 'hood', ribs=False, liner='#8f9696', crease=(cr := lambda q, w: -.006 * math.exp(-((abs(q) - .80) / .05) ** 2) + .010 * (1 - smooth(.30, .40, abs(q))) * smooth(0, .12, w))); underlid(s, 'hood', '#5a5348', '#b9b5a4', cells=(6, 3), crease=cr); bay(s)
    # tailgate: wood in a frame, a bow to lift it, a pane with a bright line
    f, L, uv2 = hatch(s, R, yb + .004, 1.516, lambda y: W(y) - .003, (.590, .535, s.belt + .070, 1.440), .085, liner='#8a7c62')
    with at('trunk'):
        BK = (0, 0, -1); sheet(lambda u, v: E((1 - 2 * u) * .615, lerp(.605, .858, v), .0035), 12, 5, BK, WAL2, r=.001, deep=.004); sec = [(-.004, -.017), (.008, -.017), (.011, -.013), (.011, .013), (.008, .017), (-.004, .017)]
        for y in (.612, .852): sweep([E(x, y, .0035) for x in span(-.632, .632, 12)], sec, ASH, out=BK, sharp=50); [cyl(.0065, .003, E(x, y, .0150), ST, 'z', seg=7) for x in (-.61, -.215, .215, .61)]
        for x in (-.616, -.215, .215, .616): sweep([E(x, y, .0017) for y in (.628, .70, .77, .836)], sec, ASH, out=BK, sharp=50)
        q = E(0, .732, .006); tube([q + v3(p_) for p_ in ((-.085, 0, .004), (-.075, .002, -.026), (0, .006, -.036), (.075, .002, -.026), (.085, 0, .004))], .0085, CH, seg=8, res=3); [lathe([(.001, .010), (.014, .008), (.019, 0)], q + v3([k * .085, 0, .002]), CH, '-z', seg=14) for k in (1, -1)]; lathe([(.001, .010), (.012, .009), (.015, 0)], E(0, .675, .003), CH, '-z', seg=14)
        words('Wattle', .060, E(.41, .735, .0050), CH, .0020, rot=(0, 180, 0), bold=.0012); words('electric', .034, E(-.41, .735, .0050), CH, .0014, rot=(0, 180, 0), bold=.0008); sweep([v3(f(*p)) + v3([0, 0, -.0102]) for p in L], [(-.0025, -.0045), (.0015, -.0040), (.0030, 0), (.0015, .0040), (-.0025, .0045)], CH, out=BK, closed=True, sharp=70); struts(s, W, 1.49, R.x(.56, 1.2)[2] + .055, .95)
        sheet(lambda u, v: (lambda x, y: [x, y, R.x(x, y)[2] + .044 + .010 * smooth(0, .1, u) * smooth(1, .9, u) * smooth(0, .15, v) * smooth(1, .85, v)])((1 - 2 * u) * .60, lerp(.620, .880, v)), [0, .05, .1, .5, .9, .95, 1], [0, .08, .16, .84, .92, 1], FR, CREL, r=.004, deep=.010); tube([(k * .09, .74, R.x(0, .74)[2] + .054 + e) for k, e in ((-1, 0), (-.9, .026), (.9, .026), (1, 0))], .009, M('leather', '#6a4327'), seg=6)
        rod((0, .990, R.x(0, .99)[2] - .024), (-.36, 1.000, R.x(-.36, 1.)[2] - .020), .005, M('part', '#1c1d1f'), 6); cyl(.018, .034, (0, .990, R.x(0, .99)[2] - .008), G, 'z', seg=14); rod((-.02, .995, R.x(0, .995)[2] - .012), (-.42, 1.006, R.x(-.42, 1.006)[2] - .012), .004, M('rubber', RUBBER), 5)
    # bumpers: bright, with a dark band of rubber and two horns
    for q in ('bumperF', 'bumperB'):
        w_, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; O = (0, 0, e)
        B_ = bar(s, q, [(-.02, -.066), (.022, -.062), (.044, -.046), (.056, -.022), (.058, .004), (.052, .030), (.036, .048), (.010, .056), (-.02, .056)], CH, wrap=.20, power=6, w=1.74); fz = lambda x, v: v3(B_((x / .87 + 1) / 2, v))
        with at(q):
            sweep([fz(t * .82, 3.6 / 8) for t in (-1, -.98, -.95, -.9, -.85, -.8, -.65, -.4, 0, .4, .65, .8, .85, .9, .95, .98, 1)], [(-.006, -.015), (.008, -.014), (.013, -.008), (.013, .008), (.008, .014), (-.006, .015)], M('rubber', '#1b1b1c'), out=O, sharp=50)
            with half():
                box((.05, .05, .16), (w_ * .27, y, z - e * .045), M('part', IRON), r=.004); pad((.046, .150, .050), (w_ * .24, y + .004, z + e * .048), CH, r=.45, n=3); pad((.030, .090, .030), (w_ * .24, y + .006, z + e * .066), M('rubber', '#1b1b1c'), r=.4, n=2)
    headlamp(s, 'lampL', .074, rim=CH)
    with half(): x, y, z = s.S['lampL']['at']; q = N(x, y); lathe([(.092, q[2] - z - .050), (.090, -.012), (.084, -.004), (.080, -.012), (.078, -.05)], (x, y, z), CH, 'z', seg=26, smooth_=60)
    mirror(s, 'box', '#d8d5cc')
    # seats: thick soft cushions in checks between cream sides, a head rest like a cushion on two bright tubes
    C = Chair(s, w=.480, rest=.70, lean=11); tb = curve([(-1, .86), (-.6, .96), (0, 1.), (.6, .97), (1, .86)])
    with at('seatL'):
        C.cushion(CREL, PLA, taper=curve([(-1, .70), (-.7, .84), (-.35, .95), (.2, 1.), (1, .99)]), pleats=3, bolster=.075, rise=.016, across=(.36, .52, .68), groove=.010, thick=1.08); C.back(CREL, PLA, taper=tb, w=.470, wrap=.018, pleats=3, bolster=.075, rise=.016, across=(.17, .245, .32), groove=.010, q0=.09, q1=.40)
        C.piping(M('leather', '#a8794a'), r2=(.05, .42)); C.shell(CREL, -.86, .80, bulge=.012, net=M('leather', '#c4a878')); C.runners(col='#8a8577', dx=.27, hinge='#6a6455', knob=CH); C.buckle('#3b3a35')
        for e in (1, -1): rod(C.on2(e * .085, C.R * .90, 0), C.on2(e * .085, C.R + .105, .004), .0065, CH, 8); lathe([(.013, -.004), (.013, .004), (.008, .007)], C.on2(e * .085, C.R * 1.0, 0), CH, rot=(-11, 0, 0), seg=10)
        h = lambda x, y_, z: C.on2(x, C.R + .112 + y_, .004 + z); loaf([(.030, -.050), (.040, -.020), (.040, .025), (.026, .052), (0, .060), (-.026, .052), (-.036, .020), (-.036, -.025), (-.024, -.052)], .300, lambda x, y_, d_: h(x, y_, d_), CREL, PLA, pleats=0, bolster=.050, rise=.004, q0=.02, q1=.42)


if __name__ == '__main__': run()
