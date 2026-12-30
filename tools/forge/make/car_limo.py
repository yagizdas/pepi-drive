import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_nettle import pressed, seal, pane, rounded, noseuv, ACROSS, spot, cant, surround, bowl
CARS.pop('nettle', None)
SMOKE = '#656c6f'


def line(pts, mat, w=.010, out=(1, 0, 0), h=.007):
    """a bright strip: a low half round"""
    sweep(pts, [(-.005, -w), (h * .7, -w * .8), (h, 0), (h * .7, w * .8), (-.005, w)], mat, out=out)


def plate_long(s, text_, y, w=.42, x=0., lift=.03):
    """like number_plate, but the letters are squeezed until they fit"""
    p = v3(s.on('tail', x, y)); z = p[2] - lift; h = w / 4.4; box((w, h, .006), (x, y, z), M('matte', '#e9dcb6'), r=.003); sweep([(x + a, y + b, z - .003) for a, b in round_rect(w - .012, h - .012, .008, 2)], round_rect(.003, .005, .0014, 1), M('matte', '#2b2320'), out=(0, 0, -1), closed=True)
    from mathutils import Matrix
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = text_; cu.size = h * .74; cu.extrude = .0012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = .0012; cu.resolution_u = 1; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('x', me); F.put(o, M('matte', '#2b2320')); k = min(1, (w - .045) / max(.01, max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices))); me.transform(Matrix(((k, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); take(turn(o, (x, y, z - .0045), (0, 180, 0)))
    box((w + .03, .012, .03), (x, y + h / 2 + .012, z + .004), M('metal', CHROME), r=.004, seg=2)
    for k in (1, -1): bolt((x + k * w * .47, y, z - .004), M('metal', STEEL), .004, 'z')


@car
def limo():
    """a state car, about 1961: seven metres of black lacquer, one crease from lamp to lamp, a temple of a grille, curtains"""
    s = Form('limo', corner=.13, round=.46, flare=.010, flareW=.13, roll=2.7, drop=.060, swage=[(.845, .010, .10)], np=4.2, nm=2.1, gutter=.114, roofE=.66, roofP=3.4, roofQ=2.1, bowF=.055, bowR=.05, bowG=.085)
    c = s.c; H = s.H; dF, dB = s.doors['L']; af, ab = s.arches; CH = M('metal', CHROME); BR = M('metal', '#b8923f'); zs = c['seam']; RED = '#5a1c22'; WOOD = '#5b2f18'; W1, W2 = M('plastic', WOOD), M('plastic', '#7a4424'); LEA = M('plastic', RED); N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o])
    for z in ('windscreen', 'rearwindow', 'lens'): MATS[('glass', '#c2d8d4', z)] = (M('glass', SMOKE if z != 'lens' else '#c3d8d4', z), 0, 0, 0)      # smoked glass in the library's own screens
    ends(s); roofpanel(s, liner='#c9b793', gutter=CH); cant(s, '#a8803f'); surround(s, '#2a1013'); underside(s); wipers(s); screen(s, 'windscreen', seal=.013); cabin(s, carpet='#32171a', wood='#6e3a1c')
    g0, g1 = dB['z1'], dF['z0']; yg = s.yg
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf, step=.3); flank(s, 'midL', g0, g1, step=.4, back=None); flank(s, 'quarterL', s.zr, dB['z0'], step=.3, back='#2a1719')
        for a in s.arches: arch(s, a, mat=CH, lip=.010, lining='#1d1b1b')
        rocker(s, ab[0] + ab[2] - .03, af[0] - af[2] + .03, CH)
        for y in (.268, .302): sweep([(s.hw(z, s.sill) + .0015, y, z) for z in span(ab[0] + ab[2], af[0] - af[2], 3)], [(-.002, -.0025), (.002, -.0025), (.002, .0025), (-.002, .0025)], M('rubber', RUBBER))                      # two dark grooves in the bright sill
        pillarA(s, w=.046, d=.056); line([(s.up(s.zA(y), max(y, s.belt)) - .006, y, s.zA(y) - .012) for y in span(s.ft(s.zc) + .02, yg, 3)], CH, .006, out=(1, 0, .8), h=.005)
        # behind the last door: a broad leather-smooth pillar with an S of bright iron
        zE = lambda y: max(dB['z0'] - .004, s.zR(y) + .085); post(s, lambda y: s.zR(y) + .012, zE, s.ft(dB['z0']) - .03, yg + .004); tube([(s.up(s.zR(y), y) - .024, y, s.zR(y) + .012) for y in span(s.ft(s.zd) - .02, yg, 3)], .024, PAINT(), seg=8, res=1)
        S = lambda t: (lambda y: (s.up(s.zR(y), y) + .010, y, s.zR(y) + .046 - .030 * sin(t * TAU) * (1 - .15 * t)))(lerp(s.belt + .055, yg - .055, t)); tube([S(t) for t in span(0, 1, 12)], .0065, CH, seg=6, res=1)
        for t in (0, 1): ball(.0125, S(t), CH, seg=6)
        jamb(s, g1 + .03, w=.05); jamb(s, g0 - .03, w=.05); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        # the long middle: two panes, a post of two halves between them
        for za, zb, n in ((g0 + .004, zs - .0015, 'windowLB'), (zs + .0015, g1 - .004, 'windowL')):
            ya, yb = s.ft(0) - .025, yg + .006; f = lambda u, v, za=za, zb=zb: (lambda y: [s.up(lerp(za, zb, u), max(y, s.belt)), y, lerp(za, zb, u)])(lerp(ya, yb, v)); ea = .060 if n.endswith('B') else .042; eb = .042 if n.endswith('B') else .060
            L = [((z - za) / (zb - za), (y - ya) / (yb - ya)) for z, y in rounded([(za + ea, s.belt + .034), (za + ea, yg - .032), (zb - eb, yg - .032), (zb - eb, s.belt + .034)], .035, 3)]; o = (1, .15, 0); pressed(f, 6, [0, .06, .3, .6, .92, 1], o, PAINT(), holes=[L], deep=.028, lip=.018, r=.003, back=LEA); seal(f, L, .010, CH, out=o); pane(f, L, n, .012, SMOKE, out=o)
            y0, y1 = s.belt - .01, yg - .040; sheet(lambda u, v, a=za + .03, b=zb - .03: (lambda y, z: [s.up(z, y) - .064 + sin(u * TAU * 9) * .011 * (.75 + .25 * v), y, z])(lerp(y0, y1, v), lerp(a, b, u)), 36, [0, 1], (1, 0, 0), M('matte', '#6a2229'), r=.002, deep=.004, back=M('matte', '#5a1b21'))
            sweep([(s.up(z, yg - .035) - .066, yg - .032, z) for z in (za + .02, zb - .02)], round_rect(.012, .012, .005, 1), BR); sweep([(s.up(z, 1.16) - .068, 1.10, z) for z in (za + .05, zb - .05)], round_rect(.030, .012, .004, 1), BR)                                 # rod, and the cord that holds the pleats
        # lining of the middle: buttoned leather, a wooden rail, an armrest
        inn = lambda z, y, o=.062: s.hw(z, y) - o - .010 * smooth(s.belt, s.sill + .1, y); sheet(lambda u, v: (lambda z, y: [inn(z, y) - .006 * abs(sin(u * PI * 14)) ** .5, y, z])(lerp(g1 - .01, g0 + .01, u), lerp(s.floor, s.belt - .03, v)), 28, [0, 1], (-1, 0, 0), LEA, r=.004, deep=.01)
        sweep([(inn(z, .9) - .006, s.belt - .035, z) for z in span(g0 + .005, g1 - .005, 4)], round_rect(.075, .030, .010, 2), W1); pad((.070, .050, .62), (inn(-.9, .72) - .030, .71, -.92), LEA, r=.4, n=2); lathe([(.001, .010), (.030, .008), (.036, 0)], (inn(-.55, .8) - .002, .80, -.55), BR, rot=(0, 0, 90), seg=16)
        # bright lines: from lamp to lamp, and along the waist
        for a, b in ((dF['z1'] + .008, 2.52), (3.00, s.zf - .045), (g0 + .008, zs - .0015), (zs + .0015, g1 - .008), (ab[0] + .24, dB['z0'] - .008), (s.zr + .045, ab[0] - .24)): line([(s.hw(z, .70) + .001, .70, z) for z in span(a, b, max(2, int(abs(b - a) / .28)))], CH, .008)
        for a, b in ((g0 + .006, zs - .0015), (zs + .0015, g1 - .006)): line([(lambda p: (p[0], p[1] - .003, z))(s.edge(z, .70)) for z in span(a, b, 4)], CH, .007, out=(.4, 1, 0), h=.005)
        # the lamps sit in deep bright rings, a small light of the same kind on the wing above
        x, y, z = s.S['lampL']['at']; q = s.on('nose', x, y); lathe([(.128, q[2] - z - .030), (.126, -.016), (.120, -.006), (.112, -.002), (.106, -.010), (.104, -.06)], (x, y, z), PAINT(), 'z', seg=24, smooth_=60); lathe([(.119, -.004), (.116, .004), (.109, .005), (.104, -.006)], (x, y, z), CH, 'z', seg=24, smooth_=60)
        p = N(.72, .565, -.002); pad((.085, .032, .034), p, CH, r=.5, n=2); pad((.070, .020, .034), p + v3([0, 0, .006]), M('plastic', '#c98a34'), r=.5, n=2)
        z = 3.30; x = .70; y = s.top(x, z); lathe([(.016, -.004), (.015, .006), (.008, .012), (.0055, .020), (.0045, .20), (.001, .20)], (x, y, z), CH, 'y', seg=7); ball(.011, (x, y + .205, z), CH, seg=8)                  # poles for the little flags
    # the rear wall of the roof with a small window
    lo, hi, d = edges(s, 'rearwindow'); up_ = lambda q: v3(s.roof(q * .985, 0)) + v3([0, -.003, .006]); fr = lambda u, v: (lambda q: lerp(lo(q) - v3([0, .02, 0]), up_(q), v) + v3([0, .004, -.022]) * (4 * v * (1 - v)) * (1 - q ** 4))(1 - 2 * u); L = [((1 - x) / 2, v) for x, v in rounded([(.64, .24), (.60, .86), (-.60, .86), (-.64, .24)], .09, 6)]
    pressed(fr, ACROSS, [0, .06, .2, .4, .6, .8, .94, 1], (0, .3, -1), PAINT(), holes=[L], deep=.028, lip=.020, back=M('matte', '#c9b793')); seal(fr, L, .012, CH, out=(0, .3, -1)); pane(fr, L, 'rearwindow', .012, SMOKE, n=8, out=(0, .3, -1))
    # the grille: a bright temple with a low gable, upright bars, a flame in a ball on top
    zt = lambda v: s.zf + .092 - .016 * v; ft = lambda u, v: (lambda q: [q * lerp(.290, .306, v), lerp(.452, .905 + .046 * (1 - abs(q) ** 1.25), v), zt(v)])(u * 2 - 1); U = lambda q: (q + 1) / 2; L = [(U(q), v) for q, v in rounded([(-.86, .075), (.86, .075), (.86, .895), (-.86, .895)], .045, 3)]
    pressed(ft, [U(q) for q in (-1, -.97, -.9, -.5, -.1, 0, .1, .5, .9, .97, 1)], [0, .03, .5, .93, .97, 1], (0, 0, 1), CH, holes=[L], r=.012, deep=.105, lip=.050); skin(lambda u, v: v3(ft(lerp(.05, .95, u), lerp(.05, .92, v))) - v3([0, 0, .046]), 8, 1, (0, 0, 1), M('matte', '#0c0b0b'))
    for i in range(17): q = lerp(-.80, .80, i / 16); a, b = v3(ft(U(q), .06)), v3(ft(U(q), .905)); sweep([a - v3([0, 0, .026]), b - v3([0, 0, .026])], [(-.018, -.005), (.012, -.005), (.018, 0), (.012, .005), (-.018, .005)], CH, out=(0, 0, 1))
    sweep([v3(ft(U(q), .48)) - v3([0, 0, .034]) for q in (-.88, .88)], round_rect(.012, .008, .002, 1), CH, out=(0, 0, 1)); pad((.050, .030, .008), v3(ft(.5, .962)) + v3([0, -.004, .002]), M('matte', RED), r=.7, n=2)
    lathe([(.001, 0), (.030, 0), (.030, .004), (.016, .010), (.009, .024), (.022, .038), (.027, .051), (.020, .066), (.010, .078), (.013, .090), (.008, .106), (.001, .118)], (0, .946, s.zf + .030), CH, 'y', seg=10, smooth_=50)
    for k in (1, -1): spot(k * .475, .695, N(.475, .695)[2] + .036, .066, col='#1a1819', rim=CH)
    for k in (1, -1): line([N(k * lerp(.325, .60, t), .560, -.002) for t in (0, .3, .6, 1)], CH, .007, out=(0, 0, 1)); line([N(k * lerp(.325, .60, t), .535, -.002) for t in (0, .3, .6, 1)], CH, .007, out=(0, 0, 1))
    # the back
    tail_lamp(s, [(k * .68, .735, .085, .215) for k in (1, -1)]); T = lambda x, y, o=0.: v3(s.on('tail', x, y)) - v3([0, 0, o]); line([T(x, .835, -.002) for x in span(-.60, .60, 6)], CH, .008, out=(0, 0, -1)); plate_long(s, 'LONGFELLOW', .665)
    with half():
        for y in (.60, .575): line([T(x, y, -.002) for x in span(.27, .60, 2)], CH, .006, out=(0, 0, -1))
    # boot: carpet, sides, the spare wheel under its cover
    z0, z1 = s.zr + .05, s.zd - .05; CA = M('matte', '#32171a'); skin(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(z0, z1, v), .45) - .04), .42, lerp(z0, z1, v)], 4, 4, (0, 1, 0), CA); skin(lambda u, v: [(1 - 2 * u) * .78, .405, lerp(z0, z1, v)], 2, 2, (0, -1, 0), M('part', '#3b322c')); lathe([(.29, .001), (.29, .022), (.275, .032), (.10, .036), (.095, .030), (.001, .030)], (0, .42, (z0 + z1) / 2 + .02), M('plastic', '#241012'), 'y', seg=28); box((.05, .010, .20), (0, .458, (z0 + z1) / 2 + .02), M('plastic', '#a8803f'), r=.003)
    # inside: the wooden wall behind the driver with its slit, and the bar on its back
    zp = .50; xw = lambda y: s.hw(zp, y) - .075; yb = s.belt + .06; sheet(lambda u, v: [(1 - 2 * u) * xw(min(lerp(s.floor, yb, v), s.belt)), lerp(s.floor, yb, v), zp + .012 + .010 * abs(sin(u * PI * 5)) ** .5], 20, 2, (0, 0, 1), LEA, r=.004, deep=.022); sheet(lambda u, v: [(2 * u - 1) * xw(min(lerp(s.floor, yb, v), s.belt)), lerp(s.floor, yb, v), zp - .016], 3, 2, (0, 0, -1), W1, r=.004, deep=.02)
    with half(): sheet(lambda u, v: (lambda y: [lerp(.42, s.up(zp, y) - .030, u), y, zp + .010])(lerp(yb - .01, H - .085, v)), 2, 3, (0, 0, 1), LEA, r=.004, deep=.026, back=W1); sweep([(.420, y, zp - .002) for y in (yb, H - .10)], round_rect(.040, .022, .006, 2), W2, out=(0, 0, 1))
    sweep([(x, H - .115, zp - .002) for x in (-.44, .44)], round_rect(.040, .055, .008, 2), W2, out=(0, 0, 1)); sweep([(x, yb + .004, zp - .002) for x in (-.60, .60)], round_rect(.050, .028, .008, 2), W2, out=(0, 0, 1)); skin(lambda u, v: [(1 - 2 * u) * .41, lerp(yb, yb + .16, v), zp], 2, 1, (0, 0, 1), M('glass', SMOKE, 'divider'))
    fl = s.floor; zz = zp - .175; box((1.30, .44, .26), (0, fl + .235, zz), W1, r=.008); box((1.37, .028, .31), (0, fl + .470, zz - .006), W2, r=.010, seg=2); box((1.24, .05, .20), (0, fl + .02, zz + .01), M('matte', '#1c0f0a'), r=0)
    for x in (-.42, 0, .42):
        box((.385, .335, .012), (x, fl + .240, zz - .134), W2, r=.005); sweep([(x + a, fl + .240 + b, zz - .141) for a, b in round_rect(.32, .27, .02, 1)], [(-.002, -.005), (.003, 0), (-.002, .005)], W1, out=(0, 0, -1), closed=True); lathe([(.001, -.022), (.010, -.020), (.012, -.012), (.006, -.006), (.012, 0)], (x + .150, fl + .245, zz - .142), BR, 'z', seg=8)
    ty = fl + .484
    for x, col, hh, r in ((-.42, '#3f5a2c', .22, .034), (-.33, '#7a3a16', .18, .036), (-.24, '#c9d6d2', .24, .030), (-.15, '#2a1a10', .20, .032)): lathe([(.001, 0), (r, .002), (r, hh * .56), (r * .85, hh * .66), (r * .38, hh * .76), (r * .36, hh), (.001, hh)], (x, ty, zz + .03), M('plastic', col), 'y', seg=10, smooth_=40); lathe([(r * 1.012, hh * .16), (r * 1.012, hh * .46)], (x, ty, zz + .03), M('matte', '#e0d3ae'), 'y', seg=10)
    tray = (.26, ty + .004, zz); lathe([(.001, .001), (.150, .001), (.162, .012), (.165, .012), (.158, 0)], (tray[0], ty, zz), CH, 'y', seg=16)
    for dx, dz in ((-.07, .03), (.02, .06), (.08, -.01), (0, -.05)): lathe([(.001, .003), (.023, .004), (.029, .078), (.027, .078), (.022, .010), (.001, .010)], (tray[0] + dx, ty + .003, zz + dz), M('glass', '#d5e4e4', 'lens'), 'y', seg=9)
    for z in (-.36, -1.55): yy = s.roof(0, .5)[1] - .046; lathe([(.112, .004), (.110, -.010), (.098, -.016), (.092, -.012)], (0, yy, z), BR, 'y', seg=16); lathe([(.093, -.010), (.070, -.026), (.001, -.034)], (0, yy, z), M('plastic', '#eadfbd'), 'y', seg=16)
    for z in (-1.40, .10): box((1.2, .006, .012), (0, fl + .006, z), BR, r=0)
    # doors: wood on the sill, pulls, a chrome foot plate
    for sl, dd in (('doorL', dF), ('doorBL', dB)):
        door(s, sl, vent=sl == 'doorL', strip=None, step=.3)
        with at(sl):
            a, b = dd['z0'] + .006, dd['z1'] - .006; line([(s.hw(z, .70) + .001, .70, z) for z in span(a, b, 4)], CH, .008); line([(lambda p: (p[0], p[1] - .003, z))(s.edge(z, .70)) for z in span(a, b, 4)], CH, .007, out=(.4, 1, 0), h=.005); hy = s.belt - .15; m = lambda z, y: s.hw(z, y) - .074 - .010 * smooth(s.belt - .02, s.sill + .1, y)
            sheet(lambda u, v: (lambda z, y: [m(z, y), y, z])(lerp(a + .035, b - .035, u), lerp(hy + .012, s.belt - .070, v)), 3, 1, (-1, 0, 0), W2, r=.004, deep=.008); box((.010, .060, b - a - .10), (m((a + b) / 2, s.sill + .05) + .004, s.sill + .050, (a + b) / 2), CH, r=.002)
    lid(s, 'hood', step=.25, crease=lambda q, w: .014 * math.exp(-(q / .045) ** 2) + .010 * math.exp(-((abs(q) - .60) / .06) ** 2)); lid(s, 'trunk', crease=lambda q, w: .010 * math.exp(-(q / .05) ** 2))
    with at('hood'): zz = lambda w: lerp(s.F['z0'], s.F['z1'], w); line([(0, s.top(0, zz(w)) + .0155, zz(w)) for w in span(.02, .93, 8)], CH, .005, out=(0, 1, 0), h=.005)
    with at('trunk'): z = s.B['z0'] + .10; y = s.top(0, z) + .012; line([(0, s.top(0, q) + .0115, q) for q in span(s.B['z0'] + .2, s.B['z1'] - .03, 5)], CH, .005, out=(0, 1, 0), h=.005); pad((.17, .020, .034), (0, y + .012, z), CH, r=.5, n=3); lathe([(.001, .006), (.013, .005), (.017, 0)], (0, y + .002, z + .045), CH, 'y', seg=14)
    for q in ('bumperF', 'bumperB'):
        w, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; fb = bar(s, q, [(d * .06, -h * .62), (d * .34, -h * .58), (d * .50, -h * .44), (d * .56, -h * .20), (d * .50, -h * .02), (d * .44, h * .06), (d * .50, h * .14), (d * .52, h * .28), (d * .42, h * .44), (d * .20, h * .54), (d * .04, h * .55)], CH, wrap=.20, power=9, w=1.87)
        with at(q, half=True):
            pad((.066, h * 1.45, .088), (w * .21, y + .004, z + e * d * .56), CH, r=.5, n=3); pad((.040, h * .95, .020), (w * .21, y + .004, z + e * (d * .56 + .042)), M('rubber', RUBBER), r=.5, n=2); box((.05, .055, .13), (w * .27, y, z - e * d * .35), M('part', IRON), r=.004)
        with at(q, half=True): pad((.036, h * 1.17, .105), (.920, y - .006, z - e * .128), CH, r=.45, n=2)
        with at(q): qs = [(a + 1) / 2 for a in (-.985, -.95, -.89, -.8, -.66, -.45, -.2, 0, .2, .45, .66, .8, .89, .95, .985)]; skin(lambda u, v: v3(fb(np.interp(u * 14, range(15), qs), lerp(.475, .535, v))) + v3([0, 0, e * .0025]), 14, 1, (0, 0, e), M('rubber', RUBBER))
    headlamp(s, 'lampL', .100); bowl(s, .100); mirror(s, 'round'); seat(s, 'seatL', 'bench', RED, '#2a1013', 7)


if __name__ == '__main__': run()
