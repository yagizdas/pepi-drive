import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oldies import *

RED, CREAM, BROWN, THREAD = '#7f3a31', '#d9c7a0', '#4a2f27', '#efe3c4'


@car
def mallow():
    """a long sofa of a saloon, about 1958: one low swell from nose to tail in two tones, a wide mouth full of bright teeth, portholes in the wings; inside oxblood and cream hide, a fluted bright panel across the dashboard"""
    hip = lambda z, y: .020 * math.exp(-((z + 1.55) / .50) ** 2) * smooth(.40, .74, y) * smooth(1.0, .84, y) + .012 * math.exp(-((z - 1.75) / .55) ** 2) * smooth(.42, .74, y)
    s = Form('mallow', corner=.16, round=.60, flare=.015, roll=2.3, drop=.085, swage=[(.772, .010, .10)], np=2.6, nm=1.7, gutter=.115, roofE=.62, more=dish_('mallow', .030, more=hip))
    c = s.c; H = s.H; dF, dB = s.doors['L']; aF, aB = s.arches; CH, ST, IR, DK = CR(), M('metal', STEEL), M('part', IRON), M('plastic', DARK); LEA, LEC, LEB = M('leather', RED), M('leather', CREAM), M('leather', BROWN)
    line = lambda z: lerp(.505, .675, smooth(-1.15, 1.30, z) ** 1.15) + .012 * sin(clamp((z + 1.1) / 2.3) * PI) if -1.45 < z < 1.52 else -1; LOW = .62      # the bright line that falls from the front wheel to the rear one; under it the paint is darker
    underside(s); roof2(s, '#d9d4c6', 'leather', seams=(.22, .48, .74), gutter=CH, paint=shade('#ffffff', .60), rail=LEC, thread='#8b9094')

    # ---- front and rear panel, the aprons, the strips round the lids
    pit(s, .096); ends(s, nose=False); MB = (-.76, .76, .40, .765); U = (-1, -.995, -.975, -.93, -.86, -.68, -.52, -.35, -.17, 0, .17, .35, .52, .68, .86, .93, .975, .995, 1); BINS[('shell', 'body', 'matte', False)] = [b for b in BINS[('shell', 'body', 'matte', False)]]; nose_hole(s, 'nose', MB, U=U, V=(.20, .30, .84, .92))
    N = lambda q, v, o=0.: v3(s.nose(q, v)) + v3([0, 0, o]); q0, q1, v0, v1 = MB; qm, vm = 0, (v0 + v1) / 2; sup = lambda k, p=5.: [(qm + (q1 - q0) / 2 * k * a, vm + (v1 - v0) / 2 * (1 + (k - 1) * 3.4) * b) for a, b in oval(2, 2, p, 44)]
    fr_ = [N(q, v) for q, v in sup(.985, 7)]; sweep(fr_, [(-.030, -.012), (-.004, -.016), (.012, -.013), (.021, -.005), (.022, .004), (.015, .013), (.004, .020), (-.004, .021)], CH, out=(0, 0, 1), closed=True, sharp=60)                                 # the lip of the mouth
    B_ = lambda q, v: N(q, v, -.060); gauze(lambda u, v: B_(lerp(q0, q1, u), lerp(v0, v1, v)) - v3([0, 0, .012]), 40, 8, M('part', '#57504a'), w=.0022)
    for (qa, va), (qb, vb_) in (((q0, v0), (q1, v0)), ((q1, v0), (q1, v1)), ((q1, v1), (q0, v1)), ((q0, v1), (q0, v0))): c_ = N(0, vm, -.05); skin(lambda u, v: N(lerp(qa, qb, u), lerp(va, vb_, u), -.004 - .080 * v), 10 if va == vb_ else 2, 2, lambda p: c_ - v3(p) if va != vb_ else (0, 1 if va == v0 else -1, 0), M('matte', '#15120f'))
    for i in range(21):                                                 # the teeth, each a small bright drop
        q = lerp(-.585, .585, i / 20); sweep([N(q, v, -.022 + .012 * sin((v - v0) / (v1 - v0) * PI)) for v in span(v0 + .02, v1 - .02, 3)], [(-.018, -.0040), (.005, -.0052), (.011, 0), (.005, .0052), (-.018, .0040)], M('metal', '#cfc8b8'), out=(0, 0, 1))
    trim([N(q, vm, .000) for q in span(-.60, .60, 18)], (0, 0, 1), .021, .014, CH); T = frame(N(0, vm, .013), (0, 0, 1)); cup(T, oval(.150, .062, 2.3, 30), [(1, -.012), (.98, .006), (.90, .011), (.80, .008), (.78, .005)], CH); cup(T, oval(.150, .062, 2.3, 30), [(.80, .006), (.5, .010), (.02, .011)], M('plastic', '#7a241d')); letters('M', .044, T := frame(T(0, 0, .010), (0, 0, 1)), CH, deep=.0022, lean=.2, fat=.0016)
    with half():                                                       # the side lamps end the mouth: amber glass in a bright bezel
        T = frame(N(.672, vm, -.014), (.06, 0, 1)); cup(T, oval(.084, .084, 2, 26), [(1.06, -.040), (1.04, .010), (.96, .016), (.88, .012), (.86, .006)], CH); lens(T, circle(.036, 22), .020, M('plastic', '#c98330'), 4, base=.006, glow=('#ffb040', 'glow:front'))
        # the lamps sit in long pods that grow out of the wings, with a bright brow
        x, y, z = s.S['lampL']['at']; q = s.on('nose', x, y); dz = q[2] - z; lathe([(.150, dz - .050), (.140, dz - .020), (.130, dz + .012), (.121, -.002), (.112, .010), (.106, .012), (.1025, .006), (.101, -.04)], (x, y, z), PAINT(name='nose'), 'z', seg=34, smooth_=70)
        sweep([(x + .1125 * cos(a), y + .1125 * sin(a), z + .006 + .034 * max(0, sin((a / PI - .04) / .92 * PI)) ** .7) for a in span(PI * .04, PI * .96, 16)], [(-.008, -.030), (.002, -.030), (.005, .004), (.002, .010), (-.005, .010)], CH, out=lambda i, p: (p[0] - x, p[1] - y, 0), sharp=60)
    with half():
        pn = lambda n: (lambda z0, z1, **k: side(s, n, z0, z1, line, LOW, **k)); pn('fenderL')(dF['z1'], s.zf); pn('quarterL')(s.zr, dB['z0'])
        for a in s.arches: arch(s, a, lip=.013)
        sill2(s, aB[0] + aB[2] - .03, aF[0] - aF[2] + .03, PAINT(LOW)); trim([(s.hw(z, s.sill) + .000, s.sill - .010, z) for z in span(aB[0] + aB[2] + .01, aF[0] - aF[2] - .01, 8)], (1, 0, 0), .020, .007, CH); pillarA(s)
        post(s, lambda y: s.zR(y) + .012, lambda y: max(dB['z0'] - .004, s.zR(y) + .085), s.ft(dB['z0']) - .03, s.yg + .004, PAINT(.60)); tube([(s.up(s.zR(y), y) - .022, y, s.zR(y) + .010) for y in span(s.ft(s.zd) - .02, s.yg, 6)], .022, PAINT(.60), seg=9)
        bright(s, dF['z1'] + .008, aF[0], line, .022, .010); bright(s, aB[0], dB['z0'] - .008, line, .022, .010)
        zc_ = next(z for z in span(aB[0] + .2, aB[0] + .45, 60) if line(z) > s.under(z) + .012); ball(.012, (s.hw(zc_, line(zc_)) + .002, line(zc_), zc_), CH, (.6, 1, 1.3), 10)
        for i in range(3):                                             # portholes in the wing
            z = 1.005 + i * .092; y = .752; T = frame((s.hw(z, y) + .001, y, z), (1, .04, 0)); cup(T, oval(.062, .034, 2.6, 24), [(1.08, -.004), (1.06, .006), (.94, .009), (.84, .006), (.80, -.002)], CH); cup(T, oval(.062, .034, 2.6, 24), [(.84, .0012), (.02, .0012)], M('matte', '#0d0b0a'))
        jamb(s, (dF['z0'] + dB['z1']) / 2); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05); z = (dF['z0'] + dB['z1']) / 2; sweep([(s.up(z, y) - .055, y, z) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .062, .012, 3), LEC)
        # small bright rockets on the broad rear pillar
        y = 1.115; z = (s.zR(y) + dB['z0']) / 2 - .012; T = frame((s.up(z, y) + .001, y, z), (1, .26, 0)); cup(T, oval(.052, .052, 2, 24), [(1, -.002), (.98, .004), (.84, .006), (.80, .003), (.02, .005)], CH); letters('M', .030, frame(T(0, 0, .004), axes_(T)[2]), M('plastic', '#7a241d'), deep=.0015, lean=.2)
        tube([(s.up(z, s.yg) * .80, H - .030 + a, z) for z, a in ((-.62, -.010), (-.60, .042), (-.56, .048), (.18, .048), (.22, .042), (.24, -.010))], .0095, CH, seg=10, res=4)
        for z in (-.60, -.20, .22): x = s.up(z, s.yg) * .80; yr = s.roof(.80, .5)[1]; cup(frame((x, yr - .004, z), (.18, 1, 0), (0, 0, 1)), oval(.050, .026, 2.4, 18), [(1.05, -.006), (1, .006), (.7, .011), (.02, .013)], CH); rod((x, yr, z), (x, H + .016, z), .007, CH, 8)
        for z, e in ((aF[0] - aF[2] - .012, 1), (aB[0] - aB[2] - .012, -1)): sheet(lambda u, v: [s.hw(z, .34) - .020 - .16 * u, lerp(.40, .165, v), z - .010 * v], 2, 3, (0, 0, 1), M('rubber', '#2a2725'), r=.003, deep=.007, back=M('rubber', '#2a2725'))      # mud flaps
        # the seams of the shoulder: bright strip under the glass
        for a, b in ((s.zr + .10, dB['z0'] - .004), (dF['z1'] + .004, s.zc + .03)):
            if b - a > .04: pass
    filler_ring(s, CH, .056); wL, wR = (lambda q, v, e=edges(s, 'windscreen'): v3(lerp(e[0](q), e[1](q), v)) + v3([0, .004, .012 + .018 * 4 * v * (1 - v)])), None
    pane(s, 'windscreen'); pane(s, 'rearwindow'); lo, hi, d_ = edges(s, 'windscreen')
    for q in (-.44, .40): a = v3(lo(q)); a = a + v3([0, .008, .014]); wiper(s, a, wL(q + .06, .085), wL(q + .50, .10), 1, CH)
    for e in (1, -1): x = e * .50; [cup(frame((x + e * i * .022, s.top(x, s.zc + .075) + .001, s.zc + .078), (0, 1, .1), (0, 0, 1)), oval(.010, .046, 3, 12), [(1, 0), (.02, .0008)], M('matte', '#0d0b0a')) for i in range(-5, 6)]
    # the aerial on the right wing, a lamp to find the way with is missing: only its foot is left
    x, z = -.806, 1.14; y = s.top(x, z) - .004; cup(frame((x, y - .002, z), (-.3, 1, 0), (0, 0, 1)), circle(.022, 18), [(1.08, -.003), (1, .006), (.6, .014), (.34, .030), (.02, .032)], CH); tube([(x, y + .026, z), (x - .02, y + .30, z - .10), (x - .035, y + .66, z - .27)], .0026, ST, seg=6, res=3, radii=[1.4, 1, .6]); ball(.0055, (x - .035, y + .663, z - .271), CH, seg=8)
    # ---- names: on the wings behind the wheels, on the boot
    for k in (1, -1): z, y = -2.10, .735; T = frame((k * (s.hw(z, y) + .000), y, z), (k, .05, -.10 if k else 0)); script('Mallow', .078, T)

    # ---- the tail: twin lamps in a bright pod on each side, a pressed panel between them
    tq = lambda x, y, o=0.: v3(s.on('tail', x, y)) - v3([0, 0, o])
    with half():
        n = unit(v3([.36, .06, -1])); T = frame(tq(.665, .690, .002), n); P = oval(.232, .118, 2.5, 44); cup(T, P, [(1.10, -.030), (1.08, .004), (1.02, .016), (.955, .018), (.92, .013), (.90, .004)], CH); cup(T, P, [(.91, .006), (.02, .006)], M('part', '#241f1d'))
        for a, r, col, nm in ((-.052, .047, '#8a1d16', 'tail'), (.058, .034, '#8f2c1c', 'stop')):
            J = frame(T(a, 0, .006), n); cup(J, circle(r, 28), [(1.12, -.002), (1.12, .010), (1.05, .015), (.97, .012), (.95, .006)], CH)
            if nm == 'tail': lens(J, circle(r * .96, 28), .026, M('plastic', col), 6, base=.006, ridge=.0014, glow=('#ff3b26', 'glow:tail')); cup(frame(J(0, 0, .0325), n), circle(.012, 6), [(1.1, -.003), (1, .001), (.6, .003), (.02, .0035)], M('plastic', '#c4584a'))      # a reflector in its middle
            else: lens(J, circle(r * .96, 26), .016, M('plastic', col), 5, base=.006, glow=('#ff7a5a', 'glow:stop'))
    for y in (.600, .782): trim([tq(x, y, -.001) for x in span(-.50, .50, 14)], (0, 0, -1), .014, .007, CH)
    [trim([tq(k * .50, y, -.001) for y in span(.600, .782, 4)], (0, 0, -1), .012, .006, CH) for k in (1, -1)]
    skin(lambda u, v: tq((.5 - u) * .985, lerp(.609, .773, v), .0022 + .0022 * abs(sin(v * 11 * PI))), 14, [i / 44 for i in range(45)], (0, 0, -1), M('metal', '#b9b2a2')); plate2(s, 'MALLOW', y=.682, w=.33); 
    # ---- under the rear apron: hanger and clamp for the pipe
    x, y, z = c['exhaust']; box((.018, .15, .004), (x, y + .13, z + .10), IR, r=.001); ring(.054, .006, (x, y, z + .10), IR, 'z', seg=18, n=6); [bolt((x + e * .008, y + .19, z + .10), ST, .006, 'z') for e in (1, -1)]

    # ---- the boot: mat, lined sides, the hump of the axle, straps for the spare
    z0, z1 = s.zr + .045, s.zd - .045; sheet(lambda u, v: [(1 - 2 * u) * .80, .402 + .003 * (abs(((u * 16) % 1) - .5) < .25), lerp(z0, z1, v)], sorted({0, 1, *[clamp((i + q) / 16) for i in range(16) for q in (.25, .75)]}), 3, (0, 1, 0), M('rubber', '#3a332e'), r=.003, deep=.010); skin(lambda u, v: [(1 - 2 * u) * .80, .385, lerp(z0, z1, v)], 2, 2, (0, -1, 0), M('part', '#4b4038'))
    with half(): xw = lambda z: s.hw(z, .6) - .065; sheet(lambda u, v: [xw(lerp(z0, -1.88, u)), lerp(.405, .79, v), lerp(z0, -1.88, u)], [0, .05, .5, .95, 1], [0, .08, .5, .92, 1], (-1, 0, 0), M('carpet', pile('#6d6252')), r=.004, deep=.010)

    # ---- the engine's room: a quilted mat on the bulkhead, looms, a maker's plate
    zf = s.zc + .045; q_ = lambda u, v: [(1 - 2 * u) * .62, lerp(.46, .80, v), zf + .016 + .010 * abs(sin(u * 11 * PI) * sin(v * 5 * PI)) ** .45]; sheet(q_, 22, 10, (0, 0, 1), M('cloth', '#6a5a44'), r=.003, deep=.007); [cup(frame(v3(q_(u, v)) + v3([0, 0, .004]), (0, 0, 1)), circle(.012, 10), [(1, -.004), (.9, .002), (.02, .003)], ST) for u in (.04, .5, .96) for v in (.06, .94)]
    T = frame((-.70, .73, zf + .010), (0, 0, 1)); cup(T, round_rect(.11, .060, .006, 3), [(1, -.002), (1, .0012), (.02, .0012)], M('metal', '#b9a56a')); letters('MALLOW WORKS', .0105, frame(T(0, .014, .001), (0, 0, 1)), M('matte', '#2a2420'), deep=.0005, fat=.0002); letters('No. 4417', .009, frame(T(0, -.006, .001), (0, 0, 1)), M('matte', '#2a2420'), deep=.0005, fat=.0001); [screw(frame(T(a, b, .001), (0, 0, 1)), .0035) for a in (-.048, .048) for b in (-.023, .023)]
    loom([(.76, .82, zf + .014), (.30, .835, zf + .020), (-.30, .835, zf + .020), (-.76, .82, zf + .014)], r=.0085, bands=7)
    with half(): loom([(.768, .80, zf + .024), (.775, .82, 1.30), (.775, .815, 1.80), (.745, .80, 2.22)], r=.0075, bands=7, clips=[((.775, .82, z), (s.hw(z, .82) - .012, .825, z)) for z in (1.35, 1.80)])

    # ---- inside
    floor2(s, s.zd - .03, zf, '#5b4034', tunnel=.13, th=.050); fl = s.floor
    for k in (1, -1): heelpad(k * .43, fl + .006, .70, .36, .22, '#2e2824'); heelpad(k * .43, fl + .006, -.27, .34, .20, '#2e2824')
    with half():
        sillplate(s, dF); sillplate(s, dB); kick = lambda u, v: (lambda z: [s.hw(z, .5) - .046 - .014 * smooth(.0, .15, u) * smooth(1, .85, u) * smooth(0, .1, v) * smooth(1, .9, v), lerp(fl + .010, s.belt - .13, v), z])(lerp(dF['z1'] + .055, zf - .012, u)); sheet(kick, 5, 6, (-1, 0, 0), LEB, r=.004, deep=.010); T = frame(v3(kick(.5, .30)), (-1, 0, 0)); 
        rq = lambda u, v: (lambda z: [s.hw(z, .6) - .050, lerp(max(s.sill, s.under(z)) + .02, s.belt - .10, v), z])(lerp(s.zd - .015, dB['z0'] - .055, u)); sheet(rq, 3, 4, (-1, 0, 0), LEB, r=.004, deep=.012); sweep([(s.up(s.zR(y) + .02, y) - .040, y, s.zR(y) + .050) for y in span(s.belt + .01, s.yg - .02, 5)], round_rect(.018, .085, .008, 2), LEC)
    # the wall behind the rear seats and the shelf over it, with a loudspeaker on each side and a hat box strap
    zr = s.zd - .03; yt = s.ft(s.zd) - .012
    for d, m in ((1, LEB), (-1, M('matte', '#6d6252'))): skin(lambda u, v, d=d: [(2 * u - 1) * (s.hw(zr, min(lerp(fl, yt, v), s.belt)) - .034), lerp(fl, yt, v), zr + .009 * d], 4, 3, (0, 0, d), m)
    sh = lambda u, v: [(1 - 2 * u) * (s.up(lerp(zr - .02, -1.050, v), s.belt) - .052), yt + .004 - .006 * smooth(.92, 1, v), lerp(zr - .02, -1.050, v)]; sheet(sh, [0, .02, .25, .5, .75, .98, 1], [0, .05, .5, .90, .96, 1], (0, 1, 0), M('carpet', pile('#6b4a3b')), r=.006, deep=.020, back=LEB); stitches([v3(sh(u, .90)) + v3([0, .001, 0]) for u in span(.03, .97, 20)], (0, 1, 0), THREAD, .014)
    for k in (1, -1): gille(frame((k * .46, yt + .005, -1.125), (0, 1, 0), (0, 0, 1)), .26, .100, M('metal', '#c4bca9'), n=8)
    yu = s.belt - .236; footwell(s, zf, yu, 1, heater=(-.285, .600, .235, .112, .125), fuse=(.700, .585, zf - .030), lamp_=(.16, s.belt - .2325, s.zc - .115)); treads((((.68, .322, .888), (.20, .322, .888)), ((.68, .493, 1.020), (.20, .493, 1.020))), 0); treads((((-.20, .322, .888), (-.72, .322, .888)), ((-.20, .493, 1.020), (-.72, .493, 1.020))), 0)
    with half(): flap(frame(v3(kick(.52, .42)) + v3([-.002, 0, 0]), (-1, 0, 0)), .070, .085)
    for x, w_ in ((.760, 'BONNET'), (.690, 'AIR')): pull((x, yu + .004, s.zc - .205), w_)
    console(-.004, -.16, .27, fl + .010, .505, .155, LEB, LEA, '#d9b98c')
    dash_mallow(s); visor(s, .42, .36, LEC, '#a08f6c'); visor(s, -.42, .36, LEC, '#a08f6c', mirror=True)
    for k in (1, -1): strap(s, k, -.44, -.62, LEC)
    strap(s, -1, .34, .16, LEC)

    # ---- the parts
    for q in ('doorL', 'doorBL'): door2(s, q, lambda a, b, q=q: (side(s, q, a, b, line, LOW, back=None, deep=.034), bright(s, a + .003, b - .003, line, .022, .010), handle_(s, a, b)), card_mallow(s, q), frame_=PAINT(.60), ext=(-.006, .004) if q == 'doorL' else (.005, -.006), vent=.17 if q == 'doorL' else 0, bead=CH)
    cr = lambda q, w: .016 * math.exp(-(q / .09) ** 2) * smooth(1.0, .93, w) + .010 * smooth(.40, .50, abs(q)) * smooth(.98, .70, abs(q)) * smooth(0, .15, w) * smooth(1.0, .90, w)
    f = lid2(s, 'hood', cr, wool='#6a5a44')
    with at('hood'):                                                    # a spear on the nose of the bonnet and what is left of a flying cushion
        trim([v3(f(0, w)) - v3([0, .001, 0]) for w in span(.03, .80, 14)], (0, 1, 0), .012, .006, CH); p = v3(f(0, .90)); pad((.050, .010, .19), p + v3([0, .004, -.005]), CH, r=.5, n=3); lathe([(.001, .135), (.006, .120), (.014, .080), (.019, .030), (.017, -.030), (.008, -.085), (.001, -.095)], p + v3([0, .026, .0]), CH, 'z', seg=18, smooth_=70)
        for k in (1, -1): sheet(lambda u, v: p + v3([k * (.012 + .100 * u), .028 + .018 * u ** 1.5 + .006 * sin(v * PI) * (1 - u), .045 - .15 * v * (1 - .45 * u) - .075 * u]), [0, .1, .35, .7, .95, 1], [0, .06, .3, .7, 1], (0, 1, 0), CH, r=.0015, deep=.0035, back=CH)
        letters('M A L L O W', .036, frame(v3(f(0, .975)) + v3([0, .003, 0]), (0, 1, .16), (0, .16, -1)), CH, deep=.0016, fat=.0012)
    f = lid2(s, 'trunk', lambda q, w: .010 * math.exp(-(q / .12) ** 2) * smooth(0, .3, w) + .006 * smooth(.45, .55, abs(q)) * smooth(.98, .75, abs(q)))
    with at('trunk'):
        trim([v3(f(0, w)) - v3([0, .001, 0]) for w in span(.04, .84, 12)], (0, 1, 0), .012, .006, CH); p = v3(f(0, .945)); T = frame(p, (0, 1, -.12), (0, 0, 1)); cup(T, oval(.24, .046, 3, 30), [(1.04, -.002), (1.02, .004), (.94, .007), (.7, .008), (.02, .009)], CH); sweep([T(x, -.004 * (1 - (x / .085) ** 2), .010 + .022 * max(0, 1 - abs(x / .088) ** 5) ** .6) for x in span(-.088, .088, 12)], round_rect(.012, .016, .005, 3), CH, out=axes_(T)[2]); J = frame(T(0, -.030, .002), axes_(T)[2], axes_(T)[1]); cup(J, circle(.013, 16), [(1.1, 0), (1, .006), (.8, .008), (.02, .008)], CH); box((.0022, .002, .010), J(0, 0, .0085), M('matte', '#0d0b0a'), r=0)
        for k in (1, -1): hinge(v3(f(k * .70, .02)) + v3([0, .004, 0]), (1, 0, 0), CH, .075, .0065)
    for q in ('bumperF', 'bumperB'):
        h, d = s.S[q]['size'][1:]; m = CH; bumper(s, q, [(d * .02, -h * .44), (d * .26, -h * .47), (d * .42, -h * .42), (d * .52, -h * .30), (d * .545, -h * .15), (d * .50, -h * .02), (d * .455, h * .06), (d * .47, h * .14), (d * .50, h * .24), (d * .47, h * .35), (d * .36, h * .43), (d * .20, h * .46), (d * .02, h * .43)], m, wrap=.045, power=2.2, guards=(.24,), over=m, turn_=(.13, .20))
    lamp(s, 'lampL', .094, bulge=.026); mirror2(s)
    # armchairs like in a parlour: shoulders that hang a little, a roll of oxblood on top with buttons under it, cream flutes, a bright shield where the back is hinged, a skirt down to the carpet
    tp = lambda r: 1 - .035 * smooth(-.2, 1, r) - .030 * smooth(-.3, -1, r); chair(s, 'seatL', RED, CREAM, pat=flutes(8, .010), bol=.090, band=.69, pipe=THREAD, shield=('metal', '#d2cab9'), belt='#3a332e', button=8, shoulder=.040, taper=tp, nose=1.10, thick=1.12, skirt=LEB)
    chair(s, 'seatBL', RED, CREAM, pat=flutes(8, .010), bol=.080, band=.69, pipe=THREAD, x=.392, w=.735, back=None, belt='#3a332e', button=8, lean=13, D=.50, shoulder=.028, nose=1.10, thick=1.10, skirt=LEB, taper=lambda r: 1 - .02 * smooth(-.2, 1, r))


def handle_(s, a, b): zh = a + .13; y = s.belt - .118; grip(frame((s.hw(zh, y) + .0005, y, zh), (1, 0, 0)), CR(), .20)


def card_mallow(s, slot):
    """oxblood flutes under a cream field that sweeps down to the back, bright strips between them"""
    def f(d):
        a, b, inn, low = d['a'] + .012, d['b'] - .012, d['inn'], d['low']; front = slot == 'doorL'; yt = s.belt - .047; Z = lambda u: lerp(a, b, u); sw = lambda z: lerp(.585, .690, smooth(0, 1, (z - d['a']) / d['ln'])); out = (-1, 0, 0); zs = s.cols(a, b, .10); us = [(z - a) / (b - a) for z in zs]; LEA, LEC, LEB = M('leather', RED), M('leather', CREAM), M('leather', BROWN)
        X = lambda z, y, o: [inn(z, y, .058 + o), y, z]; yb = lambda z: min(max(low(z) + .115, .405), sw(z) - .015)
        sheet(lambda u, v: X(z := Z(u), lerp(sw(z) + .003, yt, v), .006 + .010 * smooth(0, .12, v) * smooth(1, .85, v)), us, [0, .04, .12, .3, .5, .7, .86, .95, 1], out, LEC, r=.005, deep=.018)
        n = round((b - a) / .062); U = sorted({0, 1, *[clamp((i + q) / n) for i in range(n + 1) for q in (0, .10, .5, .90)]}); sheet(lambda u, v: X(z := Z(u), lerp(yb(z), sw(z) - .003, v), .003 + .013 * abs(sin(u * n * PI)) ** .55 * (1 - abs(2 * v - 1) ** 8)), U, [0, .04, .14, .5, .86, .96, 1], out, LEA, r=.004, deep=.018)
        sheet(lambda u, v: X(z := Z(u), lerp(low(z), yb(z) - .004, v), .001), us, [0, .05, .5, .95, 1], out, M('carpet', pile('#4a342b')), r=.004, deep=.014)
        for g_, w in ((sw, .011), (yb, .009)): trim([X(z, g_(z) - (.002 if g_ is yb else 0), .004) for z in zs], out, w, .010, CR())
        for o in (.016,): stitches([X(z, yt - o, .0085) for z in zs], out, '#a98d5f', .013); stitches([X(z, sw(z) + .018, .0085) for z in zs], out, '#a98d5f', .013)
        T = lambda z, y, o: frame(X(z, y, o), out); zm = d['zm']; armrest(T(zm - .03, .665, .010), min(.40, d['ln'] * .44), LEC, CR(), w=.056); T_ = T(d['wz'], d['wy'], .008); cup(T_, circle(.036, 26), [(1.04, 0), (1, .005), (.86, .007), (.80, .004), (.30, .005)], CR()); inner_handle(T(d['a'] + .20, .785, .012), CR())
        if front: gille(T(b - .16, .500, .0145), .19, .135, M('metal', '#c4bca9'), n=8, slats=M('matte', '#1b1512'))
        zp = zm - .10; w = d['ln'] * .44; P = lambda u, v: X(z := zp + (u - .5) * w, lerp(max(low(z) + .02, .33), .47 - .012 * (1 - abs(2 * u - 1) ** 3), v), .010 + (.010 + .022 * v) * (1 - abs(2 * u - 1) ** 4) ** .5); sheet(P, [0, .02, .08, .25, .5, .75, .92, .98, 1], [0, .15, .5, .9, 1], out, LEB, r=.004, deep=.012); piping([P(u, 1) for u in span(.02, .98, 12)], LEC, .005)
        box((.012, .022, .040), X(d['a'] + .045, .43, .008), M('plastic', '#a8302a'), r=.004); [screw(frame(X(z, y, .002), out), .0045) for z in (a + .02, b - .02) for y in (low(a) + .03 if z < zm else low(b) + .03,)]
    return f


def dash_mallow(s):
    """a stuffed roll of oxblood hide, under it a body coloured cove with a band of fluted bright metal: clock, radio, glove box in it; knobs like sweets"""
    zc = s.zc; yd = s.belt; CH = CR(); LEA, LEC = M('leather', shade(RED, .80)), M('leather', CREAM); rx, ry = -.300, yd - .118
    P = [(zc + .035, s.ft(zc) - .010), (zc - .05, yd + .010), (zc - .13, yd + .022), (zc - .19, yd + .024), (zc - .235, yd + .014), (zc - .262, yd - .008), (zc - .268, yd - .030), (zc - .258, yd - .048), (zc - .240, yd - .056), (zc - .234, yd - .062), (zc - .236, yd - .078), (zc - .242, yd - .090), (zc - .244, yd - .118), (zc - .242, yd - .148), (zc - .238, yd - .160), (zc - .244, yd - .176), (zc - .243, yd - .196), (zc - .225, yd - .214), (zc - .18, yd - .226), (zc - .09, yd - .236)]
    b = Board(s, P, 9, keep=(.045, .030), radio=(rx, ry)); PT = PAINT(.97); b.part(0, 9, LEA, r=.004); b.part(9, 19, PT, r=.002)
    b.seam(3.6, '#d9b98c'); b.seam(7.2, '#d9b98c'); piping([b.at(x, 8.7) - v3([0, 0, .002]) for x in b.cols(-b.H0 * .985, b.H0 * .985)], LEC, .0045)
    # the bright band: fluted, from the hood of the dials to the door
    x0, x1 = -b.H0 + .018, .112; yb, yt = yd - .161, yd - .076; f = lambda x, y, o=0.: b.on(x, y, o); Y = [yb + (yt - yb) * i / 30 for i in range(31)]; h0, h1 = (rx - .1035, rx + .1035), (ry - .0395, ry + .0395); al = M('metal', '#cfc8b8')
    def band(xa, xb, ya, yb_): n = max(1, round((yb_ - ya) / .00245)); skin(lambda u, v: f(lerp(xb, xa, u), lerp(ya, yb_, v), .0016 + .0020 * abs(sin(lerp(ya, yb_, v) / .0073 * PI))), max(2, round((xb - xa) / .06)), n, (0, 0, -1), al)
    band(x0, h0[0], yb, yt); band(h0[1], x1, yb, yt)
    trim([f(x, y, 0) for x, y in [(x0, yb), (x0, yt)]], (0, 0, -1), .010, .005, CH)
    for y in (yb, yt): trim([f(x, y, 0) for x in b.cols(x0 - .004, x1 + .004)], (0, .1, -1), .009, .006, CH)
    b.slot(CH); b.lidded(-.605, ry, .30, .066, PT, o=.0080, script_='Mallow'); b.dialface(-.150, ry, .031); b.ash(.030, ry + .002, .100, .036, CH)
    for i, x in enumerate((-.045,)): b.knob(x, ry + .018, .0085, '#e9dcc0'); b.knob(x, ry - .018, .0085, '#7a241d')
    yk = yd - .186; [b.knob(x, yk, .0105, col, mark='#7a241d' if col != '#7a241d' else None) for x, col in ((.085, '#e9dcc0'), (.030, '#e9dcc0'), (-.10, '#e9dcc0'), (.735, '#e9dcc0'))]
    trim([b.at(x, 15.4) for x in b.cols(-b.H0 * .985, .10)], (0, 0, -1), .006, .004, CH)
    b.hood(M('leather', shade(RED, .80)), M('leather', '#2e1d19'), lip=.036, chrome=CH, thread='#d9b98c'); b.tray(M('carpet', pile('#4a342b')), LEA, y=yd - .325, x1=-.425)
    # loudspeaker on top, warm air for the glass, a bar for the passenger's hands
    gille(b.Ts(-.32, 2.45, .001), .30, .080, M('metal', '#c4bca9'), n=6); [cup(b.Ts(x, 1.35, .0015), oval(.17, .018, 4, 20), [(1.04, 0), (1.0, .003), (.95, .003), (.93, .0006), (.02, .0006)], M('plastic', '#1a1615')) for x in (.52, .20, -.60)]
    T = lambda x: b.at(x, 5.6); tube([T(-.735), T(-.735) + v3([0, -.004, -.034]), T(-.70) + v3([0, -.006, -.042]), T(-.48) + v3([0, -.006, -.042]), T(-.445) + v3([0, -.004, -.034]), T(-.445)], .0080, CH, seg=10, res=4); [cup(frame(T(x) + v3([0, 0, -.001]), (0, .1, -1)), circle(.017, 16), [(1, -.004), (.95, .004), (.6, .007)], CH) for x in (-.735, -.445)]


if __name__ == '__main__': run()
