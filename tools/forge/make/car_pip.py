import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oldies import *

TEAL, TEALD, CREAM, TAN, THREAD = '#4f7a74', '#2f4d49', '#dccfae', '#8a5a34', '#efe3c4'
cowl = lambda x: .10 * max(0, 1 - (x / .50) ** 2)


def bend(s, l, a, b, down=False):
    """the joint between cowl and front lid runs round the foot of the bulging window"""
    for i, (P, N, C, U, I) in enumerate(l):
        if not a - .02 < P[:, 2].mean() < b + .02: continue
        Q = P.copy()
        for j, (x, y, z) in enumerate(P): t = clamp((z - a) / (b - a)); t = 1 - t if down else t; z2 = z + cowl(x) * t; Q[j] = (x, y + s.top(x, z2) - s.top(x, z), z2)
        l[i] = (Q, N, C, U, I)


def louvre(s, f, x, z, w, d=.050, h=.017, to=-1, mat=None):
    """a pressed air slot in a lid whose skin is y = f(x, z): its mouth looks to z = to"""
    sheet(lambda u, v: (lambda a, b, e: [a, f(a, b) + .001 + h * math.sin(v * PI / 2) * e, b])(x + (u - .5) * w, z + to * (v - .5) * d, max(0, 1 - abs(2 * u - 1) ** 6) ** .5), [0, .03, .1, .5, .9, .97, 1], 3, (0, 1, -to * .3), mat or PAINT(), r=.0015, deep=.003); e = z + to * d * .44
    skin(lambda u, v: [x + (u - .5) * w * .96, f(x, e) - .001 + (h + .001) * v * max(0, 1 - abs(2 * u - 1) ** 6) ** .5, e], [0, .04, .5, .96, 1], 1, (0, 0, to), M('matte', '#0d0b0a'))


@car
def pip():
    """a bread bin on casters, about 1957: two seats of bent tube, a motorcycle engine behind them, a canvas lid in the roof, eyes on the corners and a smile between them"""
    s = Form('pip', corner=.055, round=.5, flare=.020, flareW=.10, roll=2.0, drop=.085, crown=.045, swage=[(.668, .012, .10)], gutter=.115, roofE=.50, roofP=2.5, bowG=.05, arch=.055, more=dish_('pip', .034, .056))
    c = s.c; H = s.H; d = s.doors['L'][0]; aF, aB = s.arches; CH, ST, IR, DK = CR(), M('metal', STEEL), M('part', IRON), M('plastic', DARK); V, VC, VT = M('leather', TEAL), M('leather', CREAM), M('leather', TEALD); CD = M('cord', TEAL)
    line = lambda z: .452 + .020 * sin(clamp((z + .52) / 1.1) * PI) if -.80 < z < .86 else -1; LOW = .60
    # ---- shell: roof, panels, the bulging window
    lin = roof2(s, '#d8d2c2', 'leather', seams=(.12, .90), gutter=CH, paint=shade('#ffffff', .62), rail=VC, thread='#9a927e', dome=None, sag=.006); underside(s)
    pit(s, .080); ends(s, nose=False); vy = lambda y, f=s.nose: min(span(0, 1, 200), key=lambda v: abs(f(0, v)[1] - y)); qx = lambda x, v: x / max(1e-3, abs(s.nose(1, v)[0])); V0, V1 = vy(.458), vy(.566); vm = vy(.512); Q = qx(.262, vm); MB = (-Q, Q, V0, V1); nose_hole(s, 'nose', MB, U=(-1, -.995, -.975, -.93, -.84, -.70, -.55, -.35, -.17, 0, .17, .35, .55, .70, .84, .93, .975, .995, 1))
    s.k['np_'] = 0
    for k in (('shell', 'frame', 'paint', False), ('shell', 'body', 'matte', False)): bend(s, BINS[k], s.zc - .05, s.F['z0'] - .003)
    pane(s, 'windscreen'); s.k['bowG'] = .022; pane(s, 'rearwindow', belly=.01); s.k['bowG'] = .05
    with half():
        for n, a, b in (('fenderL', d['z1'], s.zf), ('quarterL', s.zr, d['z0'])): side(s, n, a, b, line, LOW)
        for a in s.arches: arch(s, a, lip=.012)
        za, zb = aB[0] + aB[2], aF[0] - aF[2]; sill2(s, za - .03, zb + .03, PAINT(LOW), h=.063); trim([(s.hw(z, s.sill), s.sill - .008, z) for z in span(za + .01, zb - .01, 7)], (1, 0, 0), .018, .007, CH); pillarA(s, w=.046, d=.068)
        post(s, lambda y: s.zR(y) + .012, lambda y: max(d['z0'] - .004, s.zR(y) + .085), s.ft(d['z0']) - .03, s.yg + .004); tube([(s.up(s.zR(y), y) - .024, y, s.zR(y) + .010) for y in span(s.ft(s.zd) - .02, s.yg, 6)], .024, PAINT(), seg=9)
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .035, w=.05); bright(s, d['z1'] + .006, zb + .02, line, .018, .008); bright(s, za - .02, d['z0'] - .006, line, .018, .008)
        for y in (.420, .640):                                          # the doors hang on plain hinges outside, like on a cupboard
            z = d['z1'] + .003; x = s.hw(z, y); hinge((x + .009, y, z), (0, 1, 0), PAINT(.92), .075, .0095); box((.006, .050, .052), (x + .003, y, z + .030), PAINT(.96), r=.002); [bolt((s.hw(z + .036, y + e) + .009, y + e, z + .038), ST, .006, 'x') for e in (.014, -.014)]
        for i in range(3):                                              # three little scoops: the engine breathes through them
            y = .560 + i * .052; z = -.448; T = frame((s.hw(z, y) + .001, y, z), (1, .06, 0)); cup(T, oval(.074, .032, 2.8, 22), [(1.10, -.004), (1.07, .006), (.94, .009), (.86, .005), (.82, -.001)], CH); cup(T, oval(.074, .032, 2.8, 22), [(.86, .0012), (.02, .0012)], M('matte', '#0d0b0a'))
        for z, e in ((zb - .012, 1), (aB[0] - aB[2] - .012, -1)): sheet(lambda u, v: [s.hw(z, .32) - .018 - .15 * u, lerp(.34, .130, v), z - .010 * v], 2, 3, (0, 0, 1), M('rubber', '#2a2725'), r=.003, deep=.007, back=M('rubber', '#2a2725'))
        # eyes: the lamps sit in long pods that run back into the wings, with bright lids over them
        x, y, z = s.S['lampL']['at']; pod = [(.004, -.25), (.030, -.232), (.0575, -.185), (.0815, -.12), (.0965, -.05), (.1035, .000), (.1035, .010), (.099, .015), (.0935, .013), (.092, -.05)]; pf = lambda u, v: (lambda r, b: [x + r * cos(-u * TAU) + .10 * min(0, b) * -.2, y + r * sin(-u * TAU) - .030 * clamp(-b / .20) ** .8, z + b])(*[float(np.interp(v * 9, range(10), [p[k] for p in pod])) for k in (0, 1)]); skin(pf, 30, 9, lambda p: (p[0] - x, p[1] - y + .030 * clamp((z - p[2]) / .20) ** .8, .3 if p[2] > z else -.1), PAINT(name='nose'))
        sweep([(x + .1015 * cos(a), y + .1015 * sin(a), z + .006 + .034 * max(0, sin((a / PI - .06) / .88 * PI)) ** .7) for a in span(PI * .06, PI * .94, 14)], [(-.007, -.030), (.002, -.030), (.005, .004), (.002, .009), (-.004, .009)], CH, out=lambda i, p: (p[0] - x, p[1] - y, 0), sharp=60); 0
        p = v3(s.on('nose', .375, .462)); T = frame(p + v3([0, 0, .001]), unit(v3([.25, 0, 1]))); cup(T, circle(.030, 22), [(1.08, -.010), (1.06, .008), (.98, .012), (.90, .009), (.88, .004)], CH); lens(T, circle(.0262, 20), .016, M('plastic', '#c98330'), 3, base=.004, glow=('#ffb040', 'glow:front'))
        tube([(s.up(z, s.yg) * .80, H - .030 + a, z) for z, a in ((-.33, -.02), (-.31, .022), (.35, .022), (.37, -.02))], .009, CH, seg=8, res=3)
        for z in (-.31, .02, .35): xr = s.up(z, s.yg) * .80; yr = s.roof(.80, .5)[1]; cup(frame((xr, yr - .004, z), (.18, 1, 0), (0, 0, 1)), oval(.044, .024, 2.4, 16), [(1.05, -.006), (1, .006), (.7, .010), (.02, .012)], CH); rod((xr, yr, z), (xr, H - .010, z), .006, CH, 7)
    filler_ring(s, CH, .054)
    # ---- the smile: a bright mouth with five bars in it, a ball in the middle
    N = lambda q, v, o=0.: v3(s.nose(q, v)) + v3([0, 0, o]); sup = lambda k, p=6.: [(Q * k * a, (V0 + V1) / 2 + (V1 - V0) / 2 * (1 + (k - 1) * 2.6) * b) for a, b in oval(2, 2, p, 44)]
    sweep([N(q, v) for q, v in sup(.985)], [(-.024, -.010), (-.002, -.013), (.010, -.011), (.017, -.004), (.018, .003), (.012, .010), (.003, .016), (-.003, .017)], CH, out=(0, 0, 1), closed=True, sharp=60); gauze(lambda u, v: N(lerp(-Q, Q, u), lerp(V0, V1, v), -.052), 26, 6, M('part', '#57504a'), w=.0020)
    for (qa, va), (qb, vb) in (((-Q, V0), (Q, V0)), ((Q, V0), (Q, V1)), ((Q, V1), (-Q, V1)), ((-Q, V1), (-Q, V0))): c_ = N(0, vm, -.05); skin(lambda u, v: N(lerp(qa, qb, u), lerp(va, vb, u), -.004 - .058 * v), 8 if va == vb else 2, 1, lambda p: c_ - v3(p) if va != vb else (0, 1 if va == V0 else -1, 0), M('matte', '#15120f'))
    skin(lambda u, v: N(lerp(-Q, Q, u), lerp(V0, V1, v), -.060), 6, 2, (0, 0, 1), M('matte', '#0b0a09'))
    for i in range(5): v = lerp(V0, V1, (i + .75) / 5.5); e = Q * (1 - .06 * abs(i - 2) ** 1.6); sweep([N(q, v, -.012 + .012 * (1 - (q / Q) ** 2)) for q in span(-e, e, 8)], [(-.019, -.0045), (.003, -.0045), (.0060, 0), (.003, .0045), (-.019, .0045)], M('metal', '#d2cbbb'), out=(0, .1, 1))
    T = frame(N(0, vm, .004), (0, 0, 1)); cup(T, circle(.034, 26), [(1, -.02), (1, .010), (.94, .017), (.84, .015), (.82, .011)], CH); cup(T, circle(.034, 26), [(.83, .012), (.5, .0165), (.02, .0175)], M('plastic', '#8d3a2c')); letters('P', .034, frame(T(0, 0, .0160), (0, 0, 1)), CH, deep=.0022, lean=.15, fat=.0012)
    # ---- the tail: a drop of red over one of amber on each side, two meshed mouths under the lid
    tq = lambda x, y, o=0.: v3(s.on('tail', x, y)) - v3([0, 0, o])
    with half():
        n = unit(v3([.22, .06, -1])); T = frame(tq(.440, .600, .001), n); P = oval(.092, .172, 2.4, 36); cup(T, P, [(1.13, -.020), (1.11, .006), (1.03, .015), (.95, .016), (.90, .010), (.88, .003)], CH); cup(T, P, [(.89, .005), (.02, .005)], M('part', '#241f1d'))
        for b, r, col, nm, g in ((.034, .037, '#8a1d16', 'glow:tail', '#ff3b26'), (-.044, .027, '#a9641f', 'glow:stop', '#ff7a5a')): J = frame(T(0, b, .005), n); cup(J, circle(r, 24), [(1.10, -.002), (1.10, .008), (1.03, .012), (.96, .010), (.94, .004)], CH); lens(J, circle(r * .95, 24), r * .55, M('plastic', col), 5, base=.004, glow=(g, nm))
        J = tq(.205, .628, .003); T = frame(J, (0, .05, -1)); rim(T, round_rect(.235, .062, .026, 5), [(-.004, -.004), (-.004, .004), (.004, .005), (.007, 0), (.004, -.004)], CH); cup(T, round_rect(.235, .062, .026, 5), [(1, .003), (.02, .003)], M('matte', '#0b0a09')); gauze(lambda u, v: T((u - .5) * .222, (v - .5) * .052, .0045), 18, 5, M('metal', '#8d877c'), w=.0016)
    plate2(s, 'PIP', y=.500, w=.25, lift=.022); x, y, z = c['exhaust']; box((.018, .12, .004), (x, y + .10, z + .10), IR, r=.001); ring(.046, .006, (x, y, z + .10), IR, 'z', seg=18, n=6)
    # ---- the roof: a peak over the window like that of a cap; brown canvas between two bright rails, its bundle at the back; inside the same stuff, with a catch
    R_ = lambda a, b, o=0.: v3(s.roof(a, b)) + v3([0, o, 0]); sheet(lambda u, v: R_((u * 2 - 1) * .93, 1.) + v3([0, .001 - .022 * v - .010 * v * v, -.012 + .098 * v * (1 - .55 * abs(2 * u - 1) ** 3)]), [0, .03, .12, .3, .5, .7, .88, .97, 1], [0, .15, .5, .85, 1], (0, 1, .2), PAINT(.62, name='roof'), r=.003, deep=.006, back=M('matte', '#5f6b52')); trim([R_((u * 2 - 1) * .93, 1.) + v3([0, -.031, -.012 + .098 * (1 - .55 * abs(2 * u - 1) ** 3)]) for u in span(.01, .99, 14)], (0, 0, 1), .009, .005, CH)
    cv = M('cloth', '#a5835c'); g0, g1, w = .22, .86, .60; sheet(lambda u, v: R_((u * 2 - 1) * w, lerp(g0, g1, v), .008 + .008 * abs(sin(v * PI * 4)) ** .6), [0, .02, .25, .5, .75, .98, 1], 24, (0, 1, 0), cv, r=.002, deep=.012)
    for k in (1, -1): sweep([R_(k * (w + .015), b, .007) for b in span(g0 - .03, g1 + .02, 8)], round_rect(.012, .016, .004, 2), CH, out=(0, 1, 0)); T0 = R_(k * .36, g0 + .01, .022); ring(.038, .005, T0, VT, 'x', seg=14, n=5); box((.016, .010, .022), T0 + v3([0, .038, .004]), CH, r=.003)
    for r, o, b in ((.024, .020, g0 - .01), (.019, .040, g0 + .035)): tube([R_(a, b, o) for a in span(-w + .01, w - .01, 6)], r, M('cloth', '#94724d'), seg=10, res=2); [cup(frame(R_(k * (w - .008), b, o), (k, 0, 0)), circle(r, 10), [(1, 0), (.6, .006), (.02, .002)], M('cloth', '#7d5f3f')) for k in (1, -1)]
    tube([R_(a, g1 + .012, .010) for a in span(-w, w, 6)], .008, CH, seg=8, res=2)
    for a, b in ((.24, .86),): sheet(lambda u, v: lin((1 - 2 * u) * .60, lerp(a, b, v)) - v3([0, .006 + .006 * abs(sin(v * PI * 4)) ** .5, 0]), [0, .02, .25, .5, .75, .98, 1], 24, (0, -1, 0), cv, r=.003, deep=.008); [sweep([lin(k * .615, lerp(a - .01, b + .01, t)) - v3([0, .009, 0]) for t in span(0, 1, 8)], round_rect(.010, .018, .003, 2), CH, out=(0, 1, 0)) for k in (1, -1)]
    p = lin(0, .872) - v3([0, .012, 0]); sweep([lin(x, .872) - v3([0, .009, 0]) for x in span(-.60, .60, 8)], round_rect(.010, .024, .003, 2), CH, out=(0, 1, 0)); T = frame(p, (0, -1, 0), (0, 0, 1)); cup(T, circle(.017, 16), [(1.1, 0), (1, .007), (.7, .011), (.02, .012)], CH); sweep([T(0, 0, .010), T(.030, .004, .015), T(.066, .006, .013)], round_rect(.006, .014, .002, 2), CH, out=(0, -1, 0))
    # ---- names, wiper, aerial
    a = v3(edges(s, 'windscreen')[0](-.12)) + v3([0, .006, .012]); e = edges(s, 'windscreen'); wL = lambda q, v: v3(lerp(e[0](q), e[1](q), v)) + v3([0, .004, .012 + .018 * 4 * v * (1 - v)]); wiper(s, a, wL(-.02, .10), wL(.66, .20), 1, CH)
    x, z = -.500, .80; y = s.top(x, z) - .004; cup(frame((x, y, z), (-.3, 1, 0), (0, 0, 1)), circle(.018, 16), [(1.08, -.003), (1, .006), (.6, .013), (.34, .026), (.02, .028)], CH); tube([(x, y + .022, z), (x - .02, y + .28, z - .08), (x - .035, y + .58, z - .22)], .0024, ST, seg=6, res=3, radii=[1.4, 1, .6]); ball(.005, (x - .035, y + .583, z - .221), CH, seg=8)
    # ---- the boot in front: ribbed mat; the engine's room behind: quilted wall, maker's plate, loom
    sheet(lambda u, v: [(1 - 2 * u) * .325, .276 + .003 * (abs(((u * 9) % 1) - .5) < .25), lerp(.84, 1.19, v)], sorted({0, 1, *[clamp((i + q) / 9) for i in range(9) for q in (.25, .75)]}), 2, (0, 1, 0), M('rubber', '#3a332e'), r=.003, deep=.008, back=M('part', '#4b4038'))
    zr = s.zd - .03; q_ = lambda u, v: [(2 * u - 1) * .36, lerp(.36, .70, v), zr - .016 - .010 * abs(sin(u * 7 * PI) * sin(v * 5 * PI)) ** .45]; sheet(q_, 14, 10, (0, 0, -1), M('cloth', '#8a765a'), r=.003, deep=.007); [cup(frame(v3(q_(u, v)) - v3([0, 0, .003]), (0, 0, -1)), circle(.011, 10), [(1, -.004), (.9, .002), (.02, .003)], ST) for u in (.05, .5, .95) for v in (.06, .94)]
    T = frame((-.44, .66, zr - .0145), (0, 0, -1)); cup(T, round_rect(.10, .055, .005, 2), [(1, -.004), (1, .0012), (.02, .0012)], M('metal', '#b9a56a')); letters('PIP No. 212', .0115, frame(T(0, 0, .001), (0, 0, -1)), M('matte', '#2a2420'), deep=.0005, fat=.0002)
    loom([(.49, .73, zr - .02), (.20, .735, zr - .022), (-.20, .735, zr - .022), (-.49, .73, zr - .02)], r=.0075, bands=5)
    inside(s, lin)

    # ---- parts
    door2(s, 'doorL', lambda a, b: (side(s, 'doorL', a, b, line, LOW, back=None, deep=.034), bright(s, a + .003, b - .003, line, .018, .008), grip(frame((s.hw(a + .085, .700) + .0005, .700, a + .085), (1, 0, 0)), CH, .20, 'lever')), card_pip(s), hinges=False, bead=CH, ext=(.005, .005))
    keep = set(BINS); cr = lambda q, w: .010 * math.exp(-(q / .30) ** 4) * smooth(0, .15, w) * smooth(1.0, .88, w)
    f = lid2(s, 'trunk', cr, ribs=((-.92, .40, .92), (.10, .90)), hinges=.60)
    with at('trunk'): trim([v3(f(0, w)) - v3([0, .001, 0]) for w in span(.10, .82, 8)], (0, 1, 0), .012, .007, CH); p = v3(f(0, .90)); T = frame(p, (0, 1, .1), (0, 0, 1)); cup(T, oval(.13, .034, 3, 24), [(1.04, -.002), (1.02, .004), (.9, .008), (.02, .010)], CH); sweep([T(x, -.004, .008 + .020 * max(0, 1 - abs(x / .050) ** 5) ** .6) for x in span(-.050, .050, 10)], round_rect(.010, .014, .004, 2), CH, out=axes_(T)[2])
    [bend(s, l, s.F['z0'], s.F['z1'], True) for k, l in BINS.items() if k[0] == 'trunk']
    f = lid2(s, 'hood', ribs=((-.94, 0, .94), (.06, .94)), hinges=.62)
    with at('hood', 'hood'):
        for i in range(6): [louvre(s, lambda a, b: s.top(a, b) + .002, k * .215, -.675 - i * .072, .335 - i * .008) for k in (1, -1)]
    with at('hood'):
        trim([v3(f(0, w)) - v3([0, .001, 0]) for w in span(.05, .86, 9)], (0, 1, 0), .014, .007, CH); p = v3(f(0, .955)); T = frame(p, (0, 1, -.12), (0, 0, 1)); cup(T, oval(.16, .036, 3, 26), [(1.04, -.002), (1.02, .004), (.9, .007), (.02, .009)], CH); sweep([T(x, 0, .008 + .020 * max(0, 1 - abs(x / .058) ** 5) ** .6) for x in span(-.058, .058, 10)], round_rect(.010, .014, .004, 2), CH, out=axes_(T)[2])
        [hinge(v3(f(k * .62, .02)) + v3([0, .004, 0]), (1, 0, 0), CH, .070, .0065) for k in (1, -1)]
    # bumpers: a stout bent tube, a thin one over it, loops and rubber balls. The rear one is the same
    w, h, dd = s.S['bumperF']['size']; x, y, z = s.S['bumperF']['at']; Z = lambda q: z + dd * (.42 - 1.35 * abs(q) ** 4.2)
    with at('bumperF', 'trim'):
        tube([(q * w * .5, y - .018 + .004 * abs(q), Z(q)) for q in span(-1, 1, 20)], .0250, CH, seg=12, res=1, radii=[.55, .92] + [1] * 17 + [.92, .55]); tube([(q * w * .5, y + .048, Z(q) - .004) for q in span(-.80, .80, 16)], .0105, CH, seg=9, res=1); [ball(.0125, (k * .80 * w * .5, y + .048, Z(.80) - .004), CH, seg=10) for k in (1, -1)]
    with at('bumperF', half=True):
        for q in (.10, .72): tube([(q * w * .5, y - .018, Z(q)), (q * w * .5, y + .048, Z(q) - .004)], .0085, CH, seg=8, res=1)
        lathe([(.001, .075), (.026, .070), (.044, .046), (.050, .010), (.044, -.030), (.026, -.056), (.001, -.060)], (w * .24, y, Z(.48) + .008), M('rubber', RUBBER), seg=16, smooth_=60); ring(.049, .0050, (w * .24, y + .006, Z(.48) + .008), CH, seg=20, n=6); cup(frame((w * .24, y + .006, Z(.48) + .056), (0, 0, 1)), circle(.012, 12), [(1.1, -.004), (1, .003), (.02, .005)], CH)
        sweep([(w * .24, y - .004, Z(.48) - .01), (w * .235, y - .008, z - dd * .4), (w * .22, y - .012, z - dd * 1.05)], round_rect(.034, .012, .003, 1), IR, out=(1, 0, 0)); [bolt((w * .24 + .007, y - .006 + e, z - dd * .30), ST, .006, 'x') for e in (.009, -.009)]
    lamp(s, 'lampL', .085, bulge=.026, ribs=8); mirror2(s, .066); cot(s, 'seatL')


def cot(s, slot):
    """a garden chair for the road: one bent bright tube runs round the back, under the cushion and along the floor; thin corduroy cushions with cream piping hang in it on rubber straps"""
    x0, y0, z0 = s.S[slot]['at']; w, h, d = s.S[slot]['size']; B = y0 - h / 2; t = math.radians(13); D = d - .085; R = .252; w2 = w - .044; CH = CR(); C1, C2, PP = M('cord', TEAL), M('leather', CREAM), M('plastic', THREAD); RB = M('rubber', '#2a2725')
    c1 = (x0, B + .205, z0 + d / 2 - .010 - D / 2); a1 = math.radians(-5); c2 = (x0, B + .245 + R * cos(t), z0 - d / 2 + .125 + sin(t) * R); rot = lambda p, c, a: (c[0] + p[0], c[1] + p[1] * cos(a) - p[2] * sin(a), c[2] + p[1] * sin(a) + p[2] * cos(a)); on1 = lambda x, y, z: rot((x, y, z), c1, a1); on2 = lambda x, y, z: rot((x * (1 - .06 * smooth(.2, 1.1, y / R)), y, z), c2, -t)
    with at(slot):
        pat = biscuits(4, (.30, .47, .64, .80), .010, .014); f1, q1 = stuff([(-D / 2 + .010, -.040), (-D / 2, -.010), (-D / 2 + .010, .030), (-D / 2 + .050, .042), (-D * .1, .040), (D / 2 - .10, .054), (D / 2 - .040, .050), (D / 2 - .008, .026), (D / 2 - .002, -.004), (D / 2 - .016, -.036), (D / 2 - .036, -.044)], w2, on1, C2, C1, pat, .034, .006, q0=.16, q1=.90, groove=.005)
        f2, q2 = stuff([(.010, -R * .97), (.040, -R * .92), (.052, -R * .60), (.050, 0), (.046, R * .55), (.038, R * .86), (.014, R * .97), (-.010, R * .92), (-.018, R * .6), (-.018, -R * .6), (-.010, -R * .94)], w2 - .010, on2, C2, C1, biscuits(4, (.13, .24, .35, .46), .010, .014), .034, .006, q0=.08, q1=.55, groove=.005)
        for f_, q_, r_ in ((f1, q1, span(.14, .94, 14)), (f2, q2, span(.06, .58, 14))): [piping([off(f_, k * (q_ + .004), v, .0055, .002) for v in r_], PP, .0044, 5) for k in (1, -1)]
        for i in range(1, 4): [cup(frame(off(f_, (2 * i / 4 - 1) * q_, v, -.004), unit(v3(off(f_, (2 * i / 4 - 1) * q_, v, .01)) - v3(f_((2 * i / 4 - 1) * q_, v)))), circle(.0085, 9), [(1, 0), (.9, .005), (.5, .008), (.02, .009)], C2) for f_, q_, vs in ((f1, q1, (.47, .64)), (f2, q2, (.24, .35))) for v in vs]
        # the tube. Upwards from the hinge, round the top, down again; the lower one: cushion frame, front legs, runners, back legs
        X = w / 2 - .006; rc = .085; back = [(X, -R * 1.02, -.004), (X, -R * .3, -.004), *[(X - rc + rc * cos(a), R * 1.075 - rc + rc * sin(a), -.004 - .006 * sin(a)) for a in span(0, PI / 2, 6)], (0, R * 1.085, -.012)]; back = back + [(-a, b, c_) for a, b, c_ in back[-2::-1]]; tube([on2(*p) for p in back], .0110, CH, seg=9, res=2)
        yf = s.floor + .020; zf, zb = z0 + d / 2 - .045, z0 - d / 2 + .060
        for k in (1, -1):
            p1, p2 = v3(on1(k * X, -.020, D / 2 - .012)), v3(on1(k * X, -.020, -D / 2 + .010)); tube([p2, lerp(p2, p1, .5), p1 - v3([0, 0, .030]), p1 + v3([0, -.020, -.004]), (x0 + k * X, yf + .035, zf + .006), (x0 + k * X, yf, zf - .030), (x0 + k * X, yf, zb + .03), (x0 + k * X, yf + .030, zb), v3(on1(k * X, -.040, -D / 2 + .05))], .0110, CH, seg=9, res=3); J = frame(v3(on2(k * (X + .010), -R * .98, -.004)), (k, 0, 0)); cup(J, circle(.021, 16), [(1, -.022), (1, .004), (.86, .009), (.5, .010), (.02, .012)], M('plastic', '#1c1a19')); box((.030, .006, .26), (x0 + k * X, yf - .009, (zf + zb) / 2), M('part', IRON), r=.002); [bolt((x0 + k * (X - .001), yf - .008, z_), M('metal', STEEL), .006, 'y') for z_ in (zf - .06, zb + .06)]
        for z in (D / 2 - .035, -D / 2 + .03): tube([on1(-X, -.032, z), on1(X, -.032, z)], .0085, CH, seg=8, res=1)
        for i in range(5): z = lerp(-.36, .30, i / 4) * D; sweep([on1(a * X, -.030 - .024 * (1 - a * a) ** .4, z) for a in span(-1, 1, 6)], round_rect(.005, .026, .0015, 1), RB, out=(0, 1, 0))
        for i in range(5): y = lerp(-.66, .74, i / 4) * R; sweep([on2(a * X, y, -.024 - .004 * (1 - a * a)) for a in span(-1, 1, 6)], round_rect(.005, .030, .0015, 1), RB, out=(0, 0, -1)); [cup(frame(v3(on2(k * (X - .001), y, -.028)), (0, .2, -1)), circle(.0065, 9), [(1, 0), (.02, .004)], CH) for k in (1, -1)]
        pk = lambda u, v: v3(on2((u - .5) * w * .72, lerp(-R * .62, -R * .02, v), -.036 - .022 * v ** 1.5 * (1 - abs(2 * u - 1) ** 4))); gauze(pk, 13, 8, M('cloth', '#d8c9a2'), w=.0026); tube([pk(u, 1) for u in span(0, 1, 8)], .0042, VT_ := M('leather', TEALD), seg=6, res=2)      # a string bag for maps
        k = -1 if x0 > 0 else 1; p = v3([x0 + k * (w / 2 - .020), B + .170, z0 - d * .24]); q = p + v3([k * .034, .100, .045]); sweep([p, lerp(p, q, .5) + v3([k * .010, 0, 0]), q], round_rect(.004, .038, .001, 1), M('cloth', '#3a332e'), out=(1, 0, 0)); box((.016, .056, .046), q + v3([k * .004, .028, .012]), CH, (20, 0, -9 * k), r=.004, seg=2); box((.007, .022, .030), q + v3([k * .013, .030, .013]), M('plastic', '#a8302a'), (20, 0, -9 * k), r=.002)


def card_pip(s):
    """cream above, a pressed tin edge, and under it one big pocket for bread and maps in ribbed velvet, a strap to pull the door by"""
    def f(d):
        a, b, inn, low = d['a'] + .012, d['b'] - .012, d['inn'], d['low']; yt = s.belt - .047; ym = .575; out = (-1, 0, 0); zs = s.cols(a, b, .10); us = [(z - a) / (b - a) for z in zs]; Z = lambda u: lerp(a, b, u); CH = CR(); VC, VT, CD = M('leather', CREAM), M('leather', TEALD), M('cord', TEAL); X = lambda z, y, o=0.: [inn(z, y, .058 + o), y, z]
        sheet(lambda u, v: X(z := Z(u), lerp(ym + .002, yt, v), .004 + .012 * smooth(0, .15, v) * smooth(1, .8, v)), us, [0, .05, .15, .35, .6, .8, .94, 1], out, VC, r=.005, deep=.016); [stitches([X(z, y, .0078) for z in zs], out, '#a08f6c', .014) for y in (ym + .020, yt - .016)]
        sheet(lambda u, v: X(z := Z(u), lerp(low(z), ym - .002, v), -.006), us, [0, .06, .5, .94, 1], out, VT, r=.004, deep=.012)
        # the pocket: open on top, its wall leans inwards, a bent bright edge on it
        za, zb = a + .06, b - .05; n = 9; P = lambda u, v: X(z := lerp(za, zb, u), lerp(low(z) + .020, .492 - .018 * (1 - abs(2 * u - 1) ** 4), v), (.004 + .044 * v ** .8) * (1 - abs(2 * u - 1) ** 10) ** .5 + .005 * abs(sin(u * n * PI)) ** .6 * sin(v * PI) ** .5); sheet(P, sorted({0, .01, .03, .97, .99, 1, *[(i + q) / n for i in range(n) for q in (0, .15, .5, .85)]}), [0, .08, .3, .6, .9, 1], out, CD, r=.004, deep=.010); sweep([P(u, 1) for u in span(.004, .996, 16)], round_rect(.014, .011, .003, 2), CH, out=(0, 1, 0))
        trim([X(z, ym, .002) for z in zs], out, .012, .009, CH); T = lambda z, y, o=0.: frame(X(z, y, o), out); cup(T(d['wz'], d['wy'], .010), circle(.036, 24), [(1.04, -.004), (1, .005), (.86, .007), (.80, .004), (.30, .005)], CH); inner_handle(T(d['a'] + .20, .735, .015), CH)
        P0 = [X(z, .700 - .012 * sin(clamp((z - .02) / .22) * PI), .014 + .030 * sin(clamp((z - .02) / .22) * PI) ** .6) for z in span(.02, .24, 10)]; sweep(P0, round_rect(.007, .028, .003, 2), VT, out=out); [(cup(T(z, .700, .018), circle(.017, 14), [(1.05, -.006), (1, .004), (.7, .008), (.02, .009)], CH)) for z in (.02, .24)]
        [screw(T(z, y, .011), .0045) for z in (a + .02, b - .02) for y in (yt - .030, ym + .035)]
    return f


class Tin(Board):
    """its top runs out into the bulge of the window"""
    deep = .032
    def at(s, x, t): p = Board.at(s, x, t); p[2] += .50 * cowl(x) * max(0, 1 - t / 2.6); return p


def inside(s, lin):
    """floor, walls, dashboard, luggage"""
    zf, zr = s.zc + .045, s.zd - .03; fl = s.floor; d = s.doors['L'][0]; CH, ST, IR = CR(), M('metal', STEEL), M('part', IRON); V, VC, VT = M('leather', TEAL), M('leather', CREAM), M('leather', TEALD); aF = s.arches[0]; PT = PAINT(.97)
    W = lambda z, y: s.hw(z, y) - .030 - (s.hw(z, y) - .030 - .322) * (1 if z > aF[0] - aF[2] - .012 else 0); floor2(s, zr, zf, '#4b4a40', tunnel=0, W=W)
    with half():                                                        # the wheels stand far into the room: houses covered with carpet, a wooden rest for the foot
        az, ay, r = aF; dr = lambda u, v: (lambda a: [lerp(.324, min(s.hw(z := az - cos(a) * (r + .010), ay + sin(a) * (r + .010)), s.hw(z, .5)) - .030, v), max(fl, ay + sin(a) * (r + .010)), z])(lerp(.02, PI * .46, u)); sheet(dr, 8, [0, .06, .5, 1], lambda p: (0, p[1] - ay, p[2] - az), M('carpet', pile('#4b4a40')), r=.004, deep=.006); wl = lambda u, v: (lambda a: [.3225, lerp(fl, max(fl + .002, ay + sin(a) * (r + .010)), v), az - cos(a) * (r + .010)])(lerp(.02, PI * .46, u)); skin(wl, 8, 2, (-1, 0, 0), M('carpet', pile('#4b4a40'))); piping([dr(t, .012) for t in span(0, 1, 9)], VT, .0052)
        sillplate(s, d); rq = lambda u, v: (lambda z: [s.hw(z, .6) - .050, lerp(max(s.sill, s.under(z)) + .02, s.belt - .06, v), z])(lerp(zr + .015, d['z0'] - .055, u)); sheet(rq, 3, 4, (-1, 0, 0), VT, r=.004, deep=.012); sweep([(s.up(s.zR(y) + .02, y) - .040, y, s.zR(y) + .050) for y in span(s.belt + .01, s.yg - .02, 5)], round_rect(.018, .085, .008, 2), VC)
        kk = lambda u, v: (lambda z: [s.hw(z, .6) - .046, lerp(max(s.sill, ay + math.sqrt(max(0, (r + .010) ** 2 - (z - az) ** 2)) + .012), s.belt - .13, v), z])(lerp(d['z1'] + .055, zf - .012, u)); sheet(kk, 5, 4, (-1, 0, 0), VT, r=.004, deep=.010); heelpad(.215, fl + .006, .42, .20, .22, '#2a2725', bars=6)
    # behind the seats: a buttoned wall, a shelf with a rolled rug on it in two straps
    yt = s.ft(s.zd) - .036; ww = lambda y: s.hw(zr, min(y, s.belt)) - .034; pat = lambda u, v: .012 * abs(sin(u * 8 * PI)) ** .5 * (1 - abs(2 * v - 1) ** 10); skin(lambda u, v: [(2 * u - 1) * ww(lerp(fl, yt, v)), lerp(fl, yt, v), zr + .010 + pat(u, v)], sorted({*[(i + q) / 8 for i in range(8) for q in (0, .15, .5, .85)], 1}), [0, .06, .5, .94, 1], (0, 0, 1), V); skin(lambda u, v: [(2 * u - 1) * ww(lerp(fl, yt, v)), lerp(fl, yt, v), zr - .009], 4, 3, (0, 0, -1), M('matte', '#6d6252'))
    ys, zs_ = .770, zr + .165; sheet(lambda u, v: [(1 - 2 * u) * (s.hw(zr + .1, s.belt) - .052), ys + .010 * smooth(.88, 1, v), lerp(zr + .006, zs_, v)], [0, .02, .5, .98, 1], [0, .06, .88, .95, 1], (0, 1, 0), M('carpet', pile('#4b4a40')), r=.005, deep=.016, back=VT); tube([(x, ys + .008, zs_) for x in span(-s.hw(zr + .1, s.belt) + .055, s.hw(zr + .1, s.belt) - .055, 6)], .0075, CH, seg=8, res=1)
    rg = M('plaid', '#b8573c'); yb, zb = ys + .064, zr + .080; tube([(x, yb, zb) for x in (-.30, -.29, -.15, 0, .15, .29, .30)], .060, rg, seg=16, res=1, radii=[.80, .97, 1.02, 1, 1.02, .97, .80])
    for k in (1, -1): tube([(k * .300, yb + r_ * sin(a) * .060, zb + r_ * cos(a) * .060) for r_, a in ((.12 + .82 * i / 26, i * .62) for i in range(27))], .0032, M('plaid', '#8f3f2c'), seg=5, res=1); ring(.0625, .0052, (k * .165, yb, zb), M('leather', TAN), 'x', seg=20, n=6); box((.022, .012, .028), (k * .165, yb + .060, zb + .022), CH, (-22, 0, 0), r=.003)
    cup(frame(v3([0, s.yg + .055, s.zb + .055]), unit(v3([0, -.55, 1]))), circle(.030, 20), [(1.1, -.012), (1.06, .006), (.96, .010), (.90, .006), (.6, .014), (.02, .018)], M('plastic', '#f0e7cc'))
    dash_pip(s); yu = s.belt - .215; footwell(s, zf, yu, 1, heater=(-.02, .560, .200, .100, .110), W=lambda z, y: s.hw(z, y) - .05, name='WARM', fuse=(.24, .575, zf - .030)); treads((((.300, .315, .815 - .185), (.13, .315, .815 - .185)), ((.300, .455, .760), (.13, .455, .760))), 0) if 0 else None
    [pull((x, yu + .004, s.zc - .165), w_, l=.045) for x, w_ in ((.450, 'BOOT'), (-.440, 'AIR'))]; visor(s, .25, .30, VC, '#a08f6c', h=.120); visor(s, -.25, .30, VC, '#a08f6c', h=.120, mirror=True); strap(s, -1, .30, .14, VC)


def dash_pip(s):
    """painted tin like a kitchen shelf: a thin stuffed edge, a bright ribbed band with the radio in it, a clock, a net underneath"""
    zc, yd = s.zc, s.belt; CH = CR(); VT, VC = M('leather', TEALD), M('leather', CREAM); PT = PAINT(.97); rx, ry = -.150, yd - .108
    P = [(zc + .030, s.ft(zc) - .012), (zc - .045, yd - .004), (zc - .100, yd + .002), (zc - .150, yd + .004), (zc - .182, yd - .002), (zc - .200, yd - .018), (zc - .202, yd - .036), (zc - .192, yd - .050), (zc - .180, yd - .054), (zc - .178, yd - .062), (zc - .180, yd - .074), (zc - .182, yd - .108), (zc - .180, yd - .142), (zc - .178, yd - .154), (zc - .184, yd - .162), (zc - .188, yd - .176), (zc - .182, yd - .190), (zc - .160, yd - .200), (zc - .080, yd - .206)]
    b = Tin(s, P, 8, keep=(.040, .030), radio=(rx, ry)); b.part(0, 3, PT); b.part(3, 8, VT, r=.004); b.part(8, 18, PT, r=.002); b.seam(3.5, THREAD); b.seam(6.6, THREAD); piping([b.at(x, 7.8) - v3([0, 0, .002]) for x in b.cols(-b.H0 * .985, b.H0 * .985)], VC, .0042)
    # ribs pressed into the band, a bright line over and under it
    x0, x1 = -b.H0 + .014, .120; yb, yt = ry - .040, ry + .040; al = M('metal', '#cfc8b8')
    def band(xa, xb): skin(lambda u, v: b.on(lerp(xb, xa, u), lerp(yb, yt, v), .0014 + .0020 * abs(sin(v * 9 * PI))), max(2, round((xb - xa) / .05)), 27, (0, 0, -1), al)
    band(x0, rx - .1035); band(rx + .1035, x1); [trim([b.on(x, y, 0) for x in b.cols(x0 - .004, x1 + .004)], (0, .1, -1), .008, .006, CH) for y in (yb, yt)]
    b.slot(CH); b.dialface(-.345, ry, .032, clock_=(20, 215)); b.ash(-.440, ry, .085, .034, CH) if b.H0 > .49 else None; b.knob(.010, ry + .018, .0095, THREAD); b.knob(.010, ry - .018, .0095, '#8d3a2c'); b.knob(.060, ry + .018, .0095, THREAD); b.knob(.060, ry - .018, .0095, THREAD)
    trim([b.at(x, 15) for x in b.cols(-b.H0 * .985, b.H0 * .985)], (0, 0, -1), .006, .004, CH); b.hood(PT, M('leather', '#22302d'), lip=.034, chrome=CH)
    # a tin tray under it with a rolled lip, a net in front, a vase with what is left of a flower
    y0 = yd - .290; z = zc - .235; sheet(lambda u, v: [lerp(.47, -.47, u), y0 + .012 * smooth(.85, 1, v), lerp(zc - .035, z, v)], [0, .02, .5, .98, 1], [0, .5, .85, .95, 1], (0, 1, 0), M('carpet', pile('#4b4a40')), r=.004, deep=.010, back=PT) if 0 else None
    n0, n1 = -.465, -.105; nt = lambda u, v: [lerp(n1, n0, u), lerp(yd - .198, yd - .300, v), zc - .176 - .030 * sin(v * PI * .9) * (1 - abs(2 * u - 1) ** 6)]; gauze(nt, 22, 7, M('cloth', '#d8c9a2'), w=.0026); sheet(lambda u, v: [lerp(n1, n0, u), yd - .302, lerp(zc - .045, zc - .182, v)], 2, 2, (0, 1, 0), M('carpet', pile('#4b4a40')), r=.003, deep=.008, back=VT); tube([nt(u, 0) for u in span(0, 1, 6)], .0042, VT, seg=6, res=1); tube([(n1, yd - .200, zc - .06), (n1, yd - .306, zc - .06), (n1, yd - .306, zc - .186), (n0, yd - .306, zc - .186), (n0, yd - .306, zc - .06), (n0, yd - .200, zc - .06)], .0058, CH, seg=8, res=2)
    p = b.at(.045, 2.2) + v3([0, 0, 0]); x, y, z = p; lathe([(.001, 0), (.014, .001), (.017, .012), (.011, .034), (.008, .050), (.012, .060), (.010, .060), (.006, .048)], (x, y, z), M('metal', '#cfd6cf'), seg=14, smooth_=60); tube([(x, y + .04, z), (x + .004, y + .09, z), (x + .016, y + .125, z - .006)], .0016, M('matte', '#77713f'), seg=5, res=3)
    for i in range(6): a = i / 6 * TAU; pad((.012, .004, .020), (x + .018 + .011 * sin(a), y + .128, z - .008 + .011 * cos(a)), M('matte', '#c46a43'), (18 * cos(a), math.degrees(a), -14), r=.6, n=1)
    ball(.006, (x + .018, y + .130, z - .008), M('matte', '#5b3f22'), seg=8); gille(b.Ts(-.22, 2.05, .004), .22, .060, al, n=5); T = lambda x: b.at(x, 5.4); tube([T(-.46), T(-.46) + v3([0, -.004, -.030]), T(-.43) + v3([0, -.006, -.038]), T(-.27) + v3([0, -.006, -.038]), T(-.24) + v3([0, -.004, -.030]), T(-.24)], .0070, CH, seg=9, res=3); [cup(frame(T(x) + v3([0, 0, -.001]), (0, .1, -1)), circle(.014, 14), [(1, -.004), (.95, .004), (.6, .006)], CH) for x in (-.46, -.24)]


if __name__ == '__main__': run()
