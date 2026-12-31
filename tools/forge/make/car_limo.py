import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
import car_nettle as own
from car_nettle import *
CARS.pop('nettle', None)
SMOKE = '#656c6f'


def line(pts, mat, w=.010, out=(1, 0, 0), h=.007):
    """a bright strip: a low half round"""
    sweep(pts, [(-.005, -w), (h * .7, -w * .8), (h, 0), (h * .7, w * .8), (-.005, w)], mat, out=out)


def plate_long(p, text_, w=.42):
    """a number plate whose letters are squeezed until they fit. p: its middle"""
    from mathutils import Matrix
    x, y, z = p; h = w / 4.4; box((w, h, .006), (x, y, z), M('matte', '#e9dcb6'), r=.003); sweep([(x + a, y + b, z - .003) for a, b in round_rect(w - .012, h - .012, .008, 2)], round_rect(.003, .005, .0014, 1), M('matte', '#2b2320'), out=(0, 0, -1), closed=True)
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = text_; cu.size = h * .74; cu.extrude = .0012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = .0012; cu.resolution_u = 1; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('x', me); F.put(o, M('matte', '#2b2320')); k = min(1, (w - .045) / max(.01, max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices))); me.transform(Matrix(((k, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); take(turn(o, (x, y, z - .0045), (0, 180, 0)))
    for k in (1, -1): bolt((x + k * w * .47, y, z - .004), M('metal', STEEL), .004, 'z')


def tuft(P, w, h, nx, ny, mat, btn=None, deep=.016, out=(0, 0, 1), r=.0055):
    """deep-buttoned stuff: diamonds with a button in every corner. P(a, b, o): a across, b up, o out of it"""
    def f(u, v): A, B = u * nx, v * ny; g = (abs(sin((A + B) * PI)) * abs(sin((A - B) * PI))) ** .5; e = min(1, 12 * u, 12 - 12 * u) * min(1, 12 * v, 12 - 12 * v); return P((u - .5) * w, (v - .5) * h, deep * g * lerp(.4, 1, e))
    sheet(f, [i / (nx * 4) for i in range(nx * 4 + 1)], [i / (ny * 4) for i in range(ny * 4 + 1)], out, mat, hem=False)
    if btn:
        for i in range(1, nx * 2):
            for j in range(1, ny * 2):
                if (i + j) % 2 == 0: p = v3(P((i / nx / 2 - .5) * w, (j / ny / 2 - .5) * h, .002)); n = unit(v3(P((i / nx / 2 - .5) * w, (j / ny / 2 - .5) * h, .012)) - p); a = np.cross(n, v3([.3, .9, .1])); a = unit(a); b = np.cross(n, a); mesh([p + (a * cos(t) + b * sin(t)) * r for t in span(0, TAU, 5)[:-1]] + [p + n * r * .55], [(k, (k + 1) % 5, 5) for k in range(5)], btn, 80)


@car
def limo():
    """a state car, about 1957: seven metres of black lacquer. The wing of the front wheel runs down through the doors like a wave and the rear wing rises to meet it, with one bright line along both; a temple of a grille with a heron on it, a padded roof over the last seats; inside red buttoned leather, walnut, gold and a bar"""
    dFz, dBz = (.84, 1.88), (-2.34, -1.28)
    yF = curve([(-1.30, .300), (-1.05, .385), (-.60, .475), (0, .560), (.70, .655), (1.40, .735), (2.10, .795), (2.76, .826), (3.30, .812), (3.62, .790)]); yB = curve([(-3.62, .800), (-3.20, .826), (-2.74, .832), (-2.30, .800), (-1.95, .735), (-1.65, .630), (-1.42, .500), (-1.27, .375), (-1.18, .300)])
    crest = lambda z: max(yF(z) if z > -1.30 else .30, yB(z) if z < -1.18 else .30); depth_ = lambda z: .008 + .024 * smooth(.835, .70, crest(z))
    def wave(z, y):                                                     # above the line the body lies further in, and comes out again to the waist
        c_ = crest(z); return -depth_(z) * smooth(0, .034, y - c_) * smooth(.918, c_ + .045, y) if c_ < y < .918 else 0
    s = Form('limo', corner=.13, round=.46, flare=.012, flareW=.12, roll=2.7, drop=.060, np=4.2, nm=2.1, gutter=.114, roofE=.66, roofP=3.4, roofQ=2.1, bowF=.055, bowR=.05, bowG=.085, more=wave)
    hx0, sa, sb = s.hx, (s.zc - .05, s.F['z0'] - .003), (s.B['z1'] + .003, s.zd + .05); s.hx = lambda z: next((lerp(hx0(a), hx0(b), (z - a) / (b - a)) for a, b in (sa, sb) if a < z < b), hx0(z))      # beside the strips of ends() the shoulder runs as straight as they do, or the two would lie in one plane
    c = s.c; H = s.H; dF, dB = s.doors['L']; af, ab = s.arches; CH = M('chrome', '#dedbd2'); BR = M('metal', '#c79c45'); ST = M('metal', STEEL); GOLD = M('matte', '#c9a24a'); zs = c['seam']; RED, WINE, CRE = '#8c2830', '#3f1519', '#d3c096'; LEA, DLEA, CLEA = M('leather', RED), M('leather', WINE), M('leather', CRE); WAL, WAL2 = M('wood', '#a8704a'), M('wood', '#7d5238'); BLK = M('plastic', '#101012'); VIN = M('leather', '#17171a'); CARP = '#4d1a1f'; CAR_ = M('carpet', CARP); LIN = '#e9dcc0'; BTN = M('leather', '#e2c98e'); FR, BK = (0, 0, 1), (0, 0, -1); N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); E = lambda x, y, o=0.: v3(s.on('tail', x, y)) - v3([0, 0, o])
    for z in ('windscreen', 'rearwindow', 'lens'): MATS[('glass', '#c2d8d4', z)] = (M('glass', SMOKE if z != 'lens' else '#c3d8d4', z), 0, 0, 0)      # smoked glass in the library's own screens
    LACQ = M('metal', '#6b1019'); seam_ = lambda z: crest(z) + .040 + (s.ys(z) - .006 - crest(z) - .040) * (1 - .62 * smooth(2.95, 3.55, z))      # the hollow above the wave is lacquered in wine red up to here
    def side_(S, name, z0, z1, back=PRIMER, deep=.02, top=True, rows=None, step=.13, low=None, shoulder=(.17, .40, .68, 1)):
        """like flank() of the kit, but in three pieces that follow the wave: black below, red in the hollow, black over the shoulder"""
        ex = [e for e in (*sa, *sb) if z0 + .02 < e < z1 - .02]; zs_ = [z0]; [zs_.append(z) for z in sorted([z for z in S.cols(z0, z1, .19)[1:-1] if all(abs(z - e) > .036 for e in ex)] + ex) if z in ex or z - zs_[-1] > .036]; zs_.append(z1); us = [(z1 - z) / (z1 - z0) for z in reversed(zs_)]; Z = lambda u: lerp(z1, z0, u); out_ = lambda p: (.9, .45, 0); PT = M('paint', '#ffffff', name)
        def low_(u, v): z = Z(u); y = max(lerp(S.sill, crest(z) - .002, v), min(S.under(z, low), S.ys(z) - .02) + .022 * v * .8); return [S.hw(z, y), y, z]
        c_ = (0, .010, .024, .036); n = len(c_) + 1
        def mid_(u, v): z = Z(u); t = v * n; i = min(n - 1, int(t + 1e-9)); Y = [crest(z) - .002 + (q + .002 if q else 0) for q in c_]; Y += [lerp(Y[-1], seam_(z), q) for q in (.4, 1)]; y = lerp(Y[i], Y[i + 1], t - i); return [S.hw(z, y), y, z]
        def top_(u, v):
            z = Z(u)
            if v < .4: y = lerp(seam_(z), S.ys(z), v / .4); return [S.hw(z, y), y, z]
            x, y = S.edge(z, (v - .4) / .6); return [x, y, z]
        sheet(low_, us, [0, .4, .75, 1], out_, PT, r=.003, deep=deep); sheet(mid_, us, [i / n for i in range(n + 1)], out_, LACQ, r=.002, deep=deep); sheet(top_, us, [0, .4] + [.4 + .6 * a for a in shoulder] if top else [0, .4], out_, PT, r=.002, deep=deep)
        if back: skin(lambda u, v: (lambda z: (lambda y: [S.hw(z, y) - deep - .004, y, z])(lerp(min(S.under(z, low), S.ys(z) - .02), S.ys(z) - .034, v)))(lerp(z1 - .004, z0 + .004, u)), [(z1 - z) / (z1 - z0) for z in reversed(zs_)][::2] + [1] * (len(zs_) % 2 == 0), 4, (-1, 0, 0), M('matte', back)); top and skin(lambda u, v: (lambda z: (lambda p: [p[0] - .010, p[1] - deep - .002, z])(S.edge(z, v)))(lerp(z1 - .004, z0 + .004, u)), 6, 3, (0, -1, 0), M('matte', back))
    own.flank = side_
    def spear(f_, za, zb, off, w, mat, h, n=None):                      # a line that follows the wave at a distance
        z_ = span(za, zb, n or max(2, round((zb - za) / .15))); P = []
        for z in z_: d = (f_(z + .01) - f_(z - .01)) / .02; l = math.hypot(1, d); P.append((z - d / l * off, f_(z) + off / l))
        line([(s.hw(z, y) + .0008, y, z) for z, y in P if za - .001 <= z <= zb + .001 or off == 0], mat, w, h=h)
    coach = lambda a, b: line([(s.hw(z, seam_(z)) + .0004, seam_(z), z) for z in span(a, b, max(2, round((b - a) / .13)))], GOLD, .0026, h=.0022)
    ends(s, nose=False, valance=True); roofpanel(s, liner=LIN, gutter=False); cant(s, LIN); surround(s, '#d8c9a6'); chassis(s); wipers(s, col='#c9c5ba'); wiper_feet(s); screen(s, 'windscreen', seal=.014)
    g0, g1 = dB['z1'], dF['z0']; yg = s.yg; fz = c['fillers']['fuel']['at'][2]
    with half():
        side_(s, 'fenderL', dF['z1'], s.zf); side_(s, 'midL', g0, g1, back=None); side_(s, 'quarterL', s.zr, dB['z0'], back='#2a1719')
        for a in s.arches: arch(s, a, lip=0, lining='#1b1a1a')
        CL = [(-.008, -1.4), (-.010, .2), (-.005, .9), (.004, 1.), (.011, .55), (.013, -.2)]; cladding(s, af, .010, CL, CH, n=12); cladding(s, ab, .010, CL, CH, n=12)
        gutter(s, CH); shut(s, dF['z1']); shut(s, dF['z0']); shut(s, dB['z1']); shut(s, dB['z0']); kick(s, ab, s.zd, CAR_, -1); pillar_trim(s, '#d8c9a6', w=.050, d=.060)
        sweep([(s.hw(z, s.sill) - .030, s.clear + .031, z) for z in span(ab[0] + ab[2] - .03, af[0] - af[2] + .03, 6)], round_rect(.062, .078, .016, 2), CH)
        for y in (.268, .302): sweep([(s.hw(z, s.sill) + .0015, y, z) for z in span(ab[0] + ab[2], af[0] - af[2], 3)], [(-.006, -.0025), (.0036, -.0025), (.0036, .0025), (-.006, .0025)], M('rubber', RUBBER))
        pillarA(s, w=.046, d=.056); line([(s.up(s.zA(y), max(y, s.belt)) - .006, y, s.zA(y) - .012) for y in span(s.ft(s.zc) + .02, yg, 3)], CH, .006, out=(1, 0, .8), h=.005)
        jamb(s, g1 + .03, w=.05); jamb(s, g0 - .03, w=.05); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        # the bright line on the wave, a fine gold one under it
        for f_, a, b in ((yF, dF['z1'] + .006, 3.46), (yF, -1.05, g1 - .006), (yB, s.zr + .06, fz - .115), (yB, fz + .115, dB['z0'] - .006)): spear(f_, a, b, 0, .0085, CH, .010); spear(f_, max(a, -.98) if f_ is yF else a, b, -.026, .0022, GOLD, .0028)
        for a, b in ((dF['z1'] + .006, 3.55), (g0 + .006, zs - .0012), (zs + .0012, g1 - .006), (s.zr + .04, dB['z0'] - .006)):
            coach(a, b)
        # the rear pillar and the roof over the last seats are padded with black leather; an S of gold on it
        zE = lambda y: max(dB['z0'] - .004, s.zR(y) + .085); post(s, lambda y: s.zR(y) + .012, zE, s.ft(dB['z0']) - .03, yg + .004, VIN); tube([(s.up(s.zR(y), y) - .024, y, s.zR(y) + .012) for y in span(s.ft(s.zd) - .02, yg, 3)], .024, VIN, seg=8, res=1)
        S = lambda t: (lambda y: (s.up(s.zR(y), y) + .010, y, s.zR(y) + .046 - .030 * sin(t * TAU) * (1 - .15 * t)))(lerp(s.belt + .055, yg - .055, t)); tube([S(t) for t in span(0, 1, 12)], .0075, BR, seg=6, res=1)
        for t in (0, 1): ball(.0135, S(t), BR, seg=6)
        # the long middle: two panes, a post of two halves between them, behind each a pair of curtains held by gold cords
        for za, zb, n in ((g0 + .004, zs - .0015, 'windowLB'), (zs + .0015, g1 - .004, 'windowL')):
            ya, yb = s.ft(0) - .025, yg + .006; f = lambda u, v, za=za, zb=zb: (lambda y: [s.up(lerp(za, zb, u), max(y, s.belt)), y, lerp(za, zb, u)])(lerp(ya, yb, v)); ea = .060 if n.endswith('B') else .042; eb = .042 if n.endswith('B') else .060
            L = [((z - za) / (zb - za), (y - ya) / (yb - ya)) for z, y in rounded([(za + ea, s.belt + .034), (za + ea, yg - .032), (zb - eb, yg - .032), (zb - eb, s.belt + .034)], .045, 3)]; o = (1, .15, 0); pressed(f, 6, [0, .06, .3, .6, .92, 1], o, PAINT(), holes=[L], deep=.028, lip=.018, r=.003, back=LEA); seal(f, L, .013, CH, out=o); pane(f, L, n, .012, SMOKE, out=o)
            y0, y1 = s.belt - .012, yg - .045; W = curve([(0, .30), (.30, .235), (.42, .27), (.75, .44), (1, .525)]); ln = zb - za - .05
            for e, zo in ((1, za + .025), (-1, zb - .025)): sheet(lambda u, v: (lambda y, w: [s.up(zo, y) - .066 + sin(u * TAU * 5) * lerp(.017, .009, smooth(.2, .5, abs(v - .30) * 2 + .1)), y - .035 * u * smooth(.95, .5, v) * smooth(0, .3, v), zo + e * u * w * ln])(lerp(y0, y1, v), W(v)), 15, [0, .16, .27, .34, .6, 1], (1, 0, 0), M('cloth', '#a33640'), hem=False); sheet(lambda u, v: (lambda y, w: [s.up(zo, y) - .0675 + sin(u * TAU * 5) * lerp(.017, .009, smooth(.2, .5, abs(v - .30) * 2 + .1)), y - .035 * u * smooth(.95, .5, v) * smooth(0, .3, v), zo + e * u * w * ln])(lerp(y0, y1, v), W(v)), 15, [0, .16, .27, .34, .6, 1], (-1, 0, 0), M('cloth', '#a33640'), hem=False); q = lerp(y0, y1, .30); tube([(s.up(zo, q) - .066 + a, q + b, zo + e * d_) for a, b, d_ in ((.004, .012, .002), (.023, .004, .06), (.021, -.020, .235 * ln), (-.021, -.020, .235 * ln), (-.024, .004, .06), (-.006, .012, .002))], .0050, BR, seg=4, res=1); lathe([(.001, -.052), (.012, -.050), (.006, -.014), (.008, -.004), (.004, .006)], (s.up(zo, q) - .087, q - .013, zo + e * .20 * ln), BR, 'y', seg=8)
            for e in (1, -1): sheet(lambda u, v: (lambda y, w: [s.up(zb, y) - .066 + sin(u * TAU * 5) * .010 - .021, y, za + .03 + u * (zb - za - .06)])(lerp(yg - .045, yg - .088 - .014 * abs(sin(u * PI * 5)), v), 0), 30, 1, (e, 0, 0), M('cloth', '#a33640'), hem=False) if e < 0 else None
            sweep([(s.up(z, yg - .035) - .070, yg - .038, z) for z in (za + .02, zb - .02)], round_rect(.016, .014, .005, 1), BR); [box((.060, .012, .012), (s.up(z, yg - .035) - .048, yg - .038, z), BR, r=0) for z in (za + .024, zb - .024)]
            line([(lambda p: (p[0], p[1] - .0010, z))(s.edge(z, .70)) for z in span(za + .004, zb - .001, 4)], CH, .007, out=(.4, 1, 0), h=.005)
        # lining of the middle: buttoned leather between two rails of walnut, an armrest, a lamp, carpet at the feet
        inn = lambda z, y, o=.066: s.hw(z, s.belt) - o - .014 * smooth(s.belt, s.sill + .1, y); zm = (g0 + g1) / 2; sheet(lambda u, v: (lambda z, y: [inn(z, y), y, z])(lerp(g1 - .008, g0 + .008, u), lerp(s.floor, s.belt - .03, v)), 6, 3, (-1, 0, 0), DLEA, r=.004, deep=.01)
        tuft(lambda a, b, o: (lambda z, y: [inn(z, y, .0692) - o, y, z])(zm + a, .765 + b), g1 - g0 - .10, .245, 14, 2, LEA, BTN, .014, (-1, 0, 0))
        for y, h_ in ((s.belt - .036, .036), (.632, .020)): sweep([(inn(z, .9, .070), y, z) for z in span(g0 + .012, g1 - .012, 4)], round_rect(.030 if y < .7 else .062, h_, .008, 2), WAL)
        for y in (.900, .645): sweep([(inn(z, .9, .0735) - (.008 if y < .7 else 0), y, z) for z in (g0 + .03, g1 - .03)], round_rect(.004, .004, .001, 1), BR)
        for z in (g0 + .36, g1 - .48): x = inn(z, .70, .072); pad((.062, .048, .40), (x - .030, .690, z), CLEA, r=.42, n=2); lathe([(.001, .012), (.026, .010), (.032, 0)], (x - .030, .712, z + .150), BR, 'y', seg=16)
        sheet(lambda u, v: (lambda z, y: [inn(z, y, .072), y, z])(lerp(g1 - .02, g0 + .02, u), lerp(s.floor + .012, .56, v)), 3, 1, (-1, 0, 0), CAR_, r=.003, deep=.008); sweep([(inn(z, .56, .073), .563, z) for z in (g0 + .02, g1 - .02)], round_rect(.008, .010, .002, 1), BR)
        # behind the front wheel: a bright comb and a small lamp
        for i in range(4): z = 2.02 + i * .055; y0 = .545; sheet(lambda u, v: (lambda y: [s.hw(z, y) + .001 + .013 * sin(u * PI) * sin(v * PI) ** .4, y, z - .016 + .032 * u - .02 * v])(lerp(y0, y0 + .125, v)), 3, 4, (1, 0, 0), CH, r=.001, deep=.003)
        z = 3.28; x = .822; y = s.top(x, z); lathe([(.016, -.006), (.015, .006), (.008, .012), (.0055, .020), (.0045, .235), (.001, .235)], (x, y, z), CH, 'y', seg=7); ball(.011, (x, y + .240, z), BR, seg=8)                  # flags on the wings
        fl_ = lambda u, v, o=0: [x + .012 * sin(u * 5.5) * u + o, y + .150 + (v - .5) * .115 - .020 * u, z - .004 - u * (.205 - .055 * (1 - abs(2 * v - 1)) * smooth(.6, 1, u))]
        for o, d in ((.0012, 1), (-.0012, -1)): skin(lambda u, v: fl_(u, v * .30, o), 8, 1, (d, 0, 0), M('cloth', '#d8b24e')); skin(lambda u, v: fl_(u, .30 + v * .40, o), 8, 2, (d, 0, 0), M('cloth', '#a5262f')); skin(lambda u, v: fl_(u, .70 + v * .30, o), 8, 1, (d, 0, 0), M('cloth', '#d8b24e'))
        # the lamps sit in deep bright rings under an eyelid, a small amber light on the wing
        x, y, z = s.S['lampL']['at']; q = s.on('nose', x, y); lathe([(.132, q[2] - z - .030), (.130, -.016), (.124, -.004), (.114, .002), (.106, -.008), (.104, -.06)], (x, y, z), PAINT(), 'z', seg=24, smooth_=60); lathe([(.121, -.003), (.119, .006), (.111, .008), (.104, -.004)], (x, y, z), CH, 'z', seg=24, smooth_=60)
        sweep([(x + .121 * cos(a), y + .121 * sin(a), z + .002) for a in span(PI * .06, PI * .94, 12)], [(-.004, -.030), (.005, -.030), (.009, -.004), (.007, .030), (.002, .034), (-.003, .020)], CH, out=lambda i, p: (p[0] - x, p[1] - y, 0), sharp=50)
        p = N(.72, .560, -.002); pad((.095, .034, .034), p, CH, r=.5, n=2); pad((.080, .021, .034), p + v3([0, 0, .006]), M('plastic', '#c98a34'), r=.5, n=2)
    fillerboss(s, CH, wide=.082); P = [(-s.hw(z, yB(z)) - .0008, yB(z), z) for z in (fz - .114, fz, fz + .114)]; line(P, CH, .0085, out=(-1, 0, 0), h=.010)
    # the padded roof: leather with sewn ribs over the last third, a bright band where it ends
    b1 = .315; cov = lambda u, v, o=.004: (lambda a, b: v3(s.roof(a, b)) + v3([a * o * .8 * abs(a) ** 3, o + .005 * sin(clamp(v) * PI) * (1 - abs(a) ** 6), 0]))(u * 2 - 1, lerp(.004, b1, v)); A_ = [-1, -.99, -.96, -.9, -.78, -.58, -.32, 0, .32, .58, .78, .9, .96, .99, 1]; sheet(cov, [(a + 1) / 2 for a in A_], 7, (0, 1, 0), VIN, r=.002, deep=.008)
    sweep([cov((a + 1) / 2, 1, .003) for a in A_], [(-.006, -.010), (.007, -.008), (.010, 0), (.007, .008), (-.006, .010)], CH, out=lambda i, p: (A_[i] ** 5, 1, 0), sharp=40)
    for a in (-.62, -.21, .21, .62): sweep([v3(cov((a + 1) / 2, v)) for v in span(.02, .985, 6)], [(-.003, -.006), (.0035, -.003), (.0035, .003), (-.003, .006)], VIN, out=(a * .3, 1, 0))
    # the rear wall of the roof with a small window
    lo, hi, d = edges(s, 'rearwindow'); up_ = lambda q: v3(s.roof(q * .985, 0)) + v3([0, -.003, .006]); fr = lambda u, v: (lambda q: lerp(lo(q) - v3([0, .02, 0]), up_(q), v) + v3([0, .004, -.022]) * (4 * v * (1 - v)) * (1 - q ** 4))(1 - 2 * u); L = [((1 - x) / 2, v) for x, v in rounded([(.56, .26), (.52, .80), (-.52, .80), (-.56, .26)], .10, 7)]
    pressed(fr, ACROSS, [0, .06, .2, .4, .6, .8, .94, 1], (0, .3, -1), VIN, holes=[L], deep=.028, lip=.020, back=M('leather', CRE)); seal(fr, L, .015, CH, out=(0, .3, -1)); pane(fr, L, 'rearwindow', .012, SMOKE, n=8, out=(0, .3, -1)); sweep([lo(q) + v3([0, .004, -.012]) for q in span(-.98, .98, 14)], [(-.006, -.008), (.006, -.006), (.008, 0), (.006, .006), (-.006, .008)], CH, out=(0, .5, -1))
    # the face: openings with bright wings between grille and lamps, a fog lamp in each
    nf = lambda u, v: s.nose(u * 2 - 1, v); HO = [[noseuv(s, k * x, y) for x, y in rounded([(.330, .592), (.572, .592), (.572, .800), (.330, .800)], .035, 4)] for k in (1, -1)] + [[noseuv(s, x, y) for x, y in rounded([(-.277, .505), (.277, .505), (.277, .885), (-.277, .885)], .02, 2)]]
    pressed(nf, ACROSS, [0, .03, .15, .3, .45, .6, .75, .86, .93, .97, 1], (0, .3, 1), M('paint', '#ffffff', 'nose'), holes=HO, deep=.016, lip=.055, r=.006, back=M('matte', PRIMER)); skin(lambda u, v: [(2 * u - 1) * .285, lerp(.48, .90, v), s.zf + .016], 1, 1, BK, M('matte', PRIMER))
    for k, l in ((1, HO[0]), (-1, HO[1])):
        sweep([v3(nf(*p)) for p in l], [(-.006, -.006), (.004, -.0055), (.007, -.002), (.007, .002), (.003, .006), (-.006, .006)], CH, out=FR, closed=True, sharp=60)
        R_ = [(.586, -.046), *[(.620 + i * .038 + a, o) for i in range(5) for a, o in ((-.010, -.046), (-.007, -.020), (0, -.013), (.007, -.020), (.010, -.046))], (.806, -.046)]; sheet(lambda u, v: (lambda y, o: N(k * lerp(.322, .580, u), y, o))(*[float(np.interp(v * 26, range(27), [r[j] for r in R_])) for j in (0, 1)]), 3, [i / 26 for i in range(27)], FR, M('metal', '#8f8a80'), hem=False)
        spot(k * .452, .696, N(.452, .696)[2] + .012, .070, col='#1a1819', rim=CH)
    # the grille: a temple in three steps, its bars deep inside so that a blow bends them with the rest
    zt = lambda v: s.zf + .096 - .016 * v; ft = lambda u, v: (lambda q: [q * lerp(.292, .310, v), lerp(.452, .905 + .050 * (1 - abs(q) ** 1.15), v), zt(v)])(u * 2 - 1); U = lambda q: (q + 1) / 2; hole = lambda a, b0, b1_, r_: [(U(q), v) for q, v in rounded([(-a, b0), (a, b0), (a, b1_), (-a, b1_)], r_, 3)]; L = hole(.86, .075, .880, .045)
    pressed(ft, [U(q) for q in (-1, -.97, -.9, -.5, -.1, 0, .1, .5, .9, .97, 1)], [0, .03, .5, .93, .97, 1], FR, CH, holes=[L], r=.012, deep=.105, lip=.074); back_ = lambda q, v, o: v3(ft(U(q), v)) - v3([0, 0, o])
    for w_, o_, sz, e_ in ((.80, .012, .010, 0), (.755, .026, .008, .028)): sweep([back_(q, v, o_) for q, v in ((-w_, .085 + e_), (-w_, .865 - e_), (w_, .865 - e_), (w_, .085 + e_))], [(-.030, -sz), (.004, -sz), (.008, -sz * .3), (.004, sz), (-.030, sz)], CH, out=FR, closed=True, sharp=50)
    bars = [(-.77, .064), *[(lerp(-.70, .70, i / 14) + a, o) for i in range(15) for a, o in ((-.030, .064), (-.022, .034), (0, .024), (.022, .034), (.030, .064))], (.77, .064)]; nb = len(bars) - 1
    def grid(u, v): t = u * nb; i = min(nb - 1, int(t + 1e-9)); return back_(lerp(bars[i][0], bars[i + 1][0], t - i), v, lerp(bars[i][1], bars[i + 1][1], t - i) + .012 * abs(2 * v - .95) ** 6)
    for i in range(nb):                                                 # bars and hollows share their corners, so that a blow folds them together
        if i % 5 == 0: skin(lambda u, v, i=i: grid((i + u) / nb, v), 1, [.075, .27, .47, .67, .88], FR, M('matte', '#0c0b0b'))
        elif i % 5 == 1: skin(lambda u, v, i=i: grid((i + u * 4) / nb, v), 4, [.075, .27, .47, .67, .88], FR, CH)
    for v in (.36, .62): sweep([back_(q, v, .026) for q in (-.74, -.38, 0, .38, .74)], [(-.020, -.004), (.004, -.004), (.006, 0), (.004, .004), (-.020, .004)], BR, out=FR)
    p = back_(0, .945, 0); lathe([(.001, .006), (.026, .005), (.032, 0), (.033, -.008)], p, BR, 'z', seg=22); lathe([(.001, .0085), (.021, .0080), (.024, .004)], p, M('plastic', '#a5262f'), 'z', seg=18); words('L', .032, p + v3([0, 0, .0088]), CH, .0012, bold=.0010)
    # on top a heron that leans into the wind
    q = v3([0, .948, s.zf + .032]); lathe([(.001, 0), (.034, 0), (.034, .005), (.018, .010), (.010, .020), (.008, .046)], q, CH, 'y', seg=14, smooth_=50); tube([q + v3(p) for p in ((0, .026, -.045), (0, .048, -.018), (0, .056, .014), (0, .074, .034), (0, .092, .034), (0, .100, .044), (0, .098, .072))], .010, CH, seg=8, res=3, radii=[.35, 1.25, 1.3, .60, .42, .62, .10])
    with half(): sheet(lambda u, v: q + v3([.006 + .080 * u, .054 + .030 * u - .012 * u * u, .020 - .050 * v - .055 * u * u + (.010 * math.floor(v * 3.99) / 4) * u]), 5, 4, (0, 1, 0), CH, r=.001, deep=.004)
    # the back: a comb of bright ribs from lamp to lamp, the plate in its middle
    sheet(lambda u, v: E((1 - 2 * u) * .575, lerp(.590, .808, v), .003), 12, 3, BK, BLK, r=.002, deep=.010)
    for i in range(8): y = .604 + i * .0272; sweep([E(x, y, .003) for x in span(-.565, .565, 10)], [(-.003, -.0065), (.006, -.0045), (.009, 0), (.006, .0045), (-.003, .0065)], CH, out=BK)
    sweep([E(x, y, .003) for x, y in [(k * a, b) for a, b, k in ((.575, .586, 1), (.3, .586, 1), (0, .586, 1), (.3, .586, -1), (.575, .586, -1), (.575, .7, -1), (.575, .812, -1), (.3, .812, -1), (0, .812, 1), (.3, .812, 1), (.575, .812, 1), (.575, .7, 1))]], [(-.004, -.008), (.010, -.007), (.013, 0), (.010, .007), (-.004, .008)], CH, out=BK, closed=True)
    p = E(0, .694, .022); box((.48, .150, .020), p + v3([0, .006, .010]), BLK, r=.006, seg=2); sweep([p + v3([a, b + .006, 0]) for a, b in round_rect(.47, .140, .012, 3)], [(-.004, -.006), (.006, -.005), (.008, 0), (.006, .005), (-.004, .006)], CH, out=BK, closed=True); plate_long(p + v3([0, -.004, -.004]), 'LONGFELLOW'); pad((.16, .016, .030), p + v3([0, .062, -.012]), CH, r=.45, n=2)
    with half():
        T = lamp_block(s, .680, .722, .092, .200, [(.40, '#8a231b', 'tail', '#ff3b26'), (.34, '#9a2c20', 'stop', '#ff7a5a'), (.26, '#d8d2c2', None, None)], CH, ry=-14, rim=CH, lift=.020, deep=.045); q = T(0, .118, .006); pad((.100, .040, .060), q, CH, (18, -14, 0), r=.5, n=2); ball(.011, T(0, .144, .012), BR, seg=8); pad((.100, .030, .050), T(0, -.112, .006), CH, (0, -14, 0), r=.5, n=2)
    # boot: carpet, sides, the spare wheel under its cover, a case with straps
    z0, z1 = s.zr + .05, s.zd - .05; skin(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(z0, z1, v), .45) - .04), .42, lerp(z0, z1, v)], 4, 4, (0, 1, 0), CAR_); skin(lambda u, v: [(1 - 2 * u) * .78, .405, lerp(z0, z1, v)], 2, 2, (0, -1, 0), M('part', '#3b322c')); zq = (z0 + z1) / 2 + .02; lathe([(.29, .001), (.29, .022), (.275, .032), (.10, .036), (.095, .030), (.001, .030)], (0, .42, zq), DLEA, 'y', seg=26); ring(.283, .006, (0, .450, zq), BR, 'y', seg=26, n=5); lathe([(.001, .012), (.034, .010), (.040, 0)], (0, .450, zq), BR, 'y', seg=16)
    for k in (1, -1): box((.024, .040, .80), (k * .62, .440, zq), WAL, r=.006); box((.004, .006, .76), (k * .6085, .447, zq), BR, r=0)
    # ---- inside. in front: walnut from door to door
    back = s.zd - .03; room(s, back, CARP, mats_='#651f27', rib=False, bind=M('leather', '#d8b466'), sill=BR); footwell(s, CAR_, CARP, kick_=LEA, col='#241013', flap='#e6d8b8')
    RAD = (-.268, s.belt - .079); D = Dash(s, [(-.030, .012), (.030, .018), (.080, .026), (.130, .027), (.172, .018), (.194, .000), (.192, -.018), (.178, -.026), (.180, -.030), (.192, -.128), (.184, -.133), (.200, -.140), (.224, -.156), (.232, -.180), (.218, -.204), (.150, -.216), (.080, -.224)], [(0, 7, DLEA, 1), (7, 10, WAL, 1), (10, 16, LEA, 1)], 7, RAD, xs=(-.42, -.74), bezel=BR, bow=.020)
    stitches([v3(D.f(q, 4.1)) + v3([0, .002, -.001]) for q in span(-.96, .96, 14)], M('plastic', '#e2c98e')); stitches([v3(D.f(q, 12.6)) + v3([0, .001, -.002]) for q in span(-.96, .96, 14)], M('plastic', '#e2c98e')); binnacle(s, WINE, lip=.030, kind='leather', chrome=True, seam='#e2c98e')
    for y in (s.belt - .0345, s.belt - .1235): D.line(y, .002, [(-.002, -.0028), (.002, -.002), (.0026, 0), (.002, .002), (-.002, .0028)], BR)
    glovebox(D, -.580, s.belt - .079, .300, .070, WAL2, handle=BR); p = D.at(-.580, s.belt - .079, .0052); p.frame(.255, .042, .010, [(-.002, -.0012), (.0012, -.0010), (.0012, .0010), (-.002, .0012)], GOLD); words('Longfellow', .030, p(0, -.004, .0012), BR, .0010, rot=(p.deg, 180, 0), bold=.0006)
    vent_round(D.at(-.792, s.belt - .079), .029, BR, slat='#3a3230'); p = D.at(-.060, s.belt - .064); gauge(p, .0285, face='#efe6cf', ink='#2a241c', hand='#8c2830', turn_=60, second=305, rim=BR)
    for x in (-.108, -.076, -.044, -.012): pull(D.at(x, s.belt - .1105), .0085, CRE)
    y = s.belt - .176; p = D.at(-.268, y); p.box((.110, .022, .005), 0, 0, .001, BLK, r=.002); p.frame(.116, .028, .006, BEAD(.002, .003), BR); p.box((.034, .006, .012), 0, .002, .006, BR, r=.002)            # ash tray
    for i, x in enumerate((-.040, -.082, -.124)): rocker_(D.at(x, y), .022, .024, '#241013', CRE, on_=i == 1)
    pts = [D.on(lerp(-.46, -.70, t), y + .004, .004 + .030 * min(1, 5 * t, 5 - 5 * t)) for t in span(0, 1, 8)]; tube(pts, .0095, CLEA, seg=8, res=1); [lathe([(.016, 0), (.015, .006), (.010, .009)], D.on(x, y + .004, 0), BR, '-z', seg=12) for x in (-.46, -.70)]
    x0, x1 = -.17, -.80; zS = lambda v: lerp(s.zc - .03, s.zc - .205, v); yS = s.belt - .325; sheet(lambda u, v: [lerp(x0, x1, u), yS + .034 * smooth(.86, 1, v), zS(v)], [0, .02, .5, .98, 1], [0, .5, .85, .93, 1], (0, 1, 0), DLEA, r=.004, deep=.010); sweep([(x, yS + .038, zS(1) - .001) for x in span(x0, x1, 6)], round_rect(.012, .018, .004, 2), WAL, out=(0, 1, 0)); [box((.010, .140, .16), (x, yS + .060, s.zc - .11), DLEA, r=.003) for x in (x0, x1)]; [rod((x, .715, s.zc - .038), (x, s.belt, s.zc - .030), .006, BLK) for x in (.20, .72)]; box((.15, .018, .09), (-.42, yS + .014, s.zc - .13), M('leather', '#e2d3b0'), (0, 8, 0), r=.004); box((.10, .030, .06), (-.62, yS + .014, s.zc - .13), M('matte', '#d8b466'), (0, -6, 0), r=.004)      # a shelf with a wooden lip: gloves, sweets
    # between the front seats a console of leather with a walnut lid, chrome cups; the brake beside it
    yc = ridge_box(s, .60, 1.375, .245, lambda z: .170, DLEA, ramp=.05); sheet(lambda u, v: [(v - .5) * .200, yc(1) + .009 + .006 * sin(v * PI), lerp(.665, 1.000, u)], [0, .05, .5, .95, 1], [0, .08, .3, .5, .7, .92, 1], (0, 1, 0), WAL, r=.005, deep=.014); sweep([(x, yc(1) + .003, z) for x, z in ((-.103, .661), (.103, .661), (.103, 1.004), (-.103, 1.004))], round_rect(.008, .006, .002, 1), BR, out=(0, 1, 0), closed=True)
    for k in (1, -1): lathe([(.030, -.001), (.034, .002), (.0345, .010), (.031, .011), (.029, .004), (.001, .003)], (k * .048, yc(1), 1.290), BR, seg=16)
    handbrake((0, yc(1) + .004, 1.070), l=.20, deg=20, grip=CRE, boot=WINE)
    # the wall behind the driver: buttoned leather in front, walnut behind, a pane in a brass frame that slides
    zp = .50; xw = lambda y: s.hw(zp, s.belt) - .078; yb = s.belt + .06; sheet(lambda u, v: [(1 - 2 * u) * xw(0), lerp(s.floor, yb, v), zp + .010], 2, 2, FR, DLEA, r=.004, deep=.022); tuft(lambda a, b, o: [a, .800 + b, zp + .012 + o], 1.56, .40, 8, 3, LEA, BTN, .015, FR); sheet(lambda u, v: [(2 * u - 1) * (xw(0) - .006), lerp(s.floor + .004, yb - .006, v), zp - .016], 3, 2, BK, WAL, r=.004, deep=.02)
    with half():
        sheet(lambda u, v: (lambda y: [lerp(.42, s.up(zp, y) - .034, u), y, zp + .010])(lerp(yb - .01, H - .088, v)), 2, 3, FR, LEA, r=.004, deep=.026, back=WAL); sweep([(.420, y, zp - .002) for y in (yb, H - .10)], round_rect(.040, .022, .006, 2), WAL2, out=FR)
        q = v3([.60, 1.24, zp - .018]); lathe([(.001, .006), (.022, .004), (.026, 0)], q, BR, '-z', seg=16); tube([q, q + v3([0, .012, -.030]), q + v3([0, .040, -.040])], .0055, BR, seg=6, res=2); lathe([(.024, .038), (.036, .100), (.034, .100), (.022, .038)], q + v3([0, 0, -.040]), M('cloth', '#f0dcae'), 'y', seg=14); rod(q + v3([-.034, .058, -.040]), q + v3([.034, .058, -.040]), .003, BR); ball(.012, q + v3([0, .052, -.040]), M('matte', '#fff0c8'), seg=8)                                                                         # a lamp with a shade on each side
    sweep([(x, H - .115, zp - .002) for x in (-.44, .44)], round_rect(.040, .055, .008, 2), WAL2, out=FR); sweep([(x, yb + .004, zp - .002) for x in (-.62, .62)], round_rect(.050, .028, .008, 2), WAL2, out=FR); skin(lambda u, v: [(1 - 2 * u) * .41, lerp(yb, H - .14, v * .55), zp], 2, 1, FR, M('glass', SMOKE, 'divider')); y = lerp(yb, H - .14, .55); sweep([(x, y, zp) for x in (-.405, .405)], round_rect(.016, .012, .003, 1), BR, out=FR); pad((.07, .016, .030), (0, y - .012, zp - .012), BR, r=.4, n=2)
    # the bar on its back: a curved front of walnut, a small round-cornered screen in its middle, a rail of brass round bottles and glasses
    fl = s.floor; zz = zp - .175; bow = lambda x: zz - .128 - .030 * (1 - (x / .66) ** 2); top = fl + .470
    sheet(lambda u, v: (lambda x: [x, lerp(fl + .05, top - .012, v), bow(x)])((1 - 2 * u) * .650), 10, 2, BK, WAL2, r=.004, deep=.02); [box((.018, .43, .275), (k * .650, fl + .245, zz + .008), WAL2, r=.004) for k in (1, -1)]; sheet(lambda u, v: (lambda x: [x, top, lerp(zp - .020, bow(x) - .020, v)])((1 - 2 * u) * .690), 10, [0, .5, .94, 1], (0, 1, 0), WAL, r=.008, deep=.026); sheet(lambda u, v: (lambda x: [x, lerp(fl + .004, fl + .055, v), bow(x) + .022])((1 - 2 * u) * .630), 8, 1, BK, BLK, r=.002, deep=.02)
    sweep([(x, top - .016, bow(x) - .021) for x in span(-.688, .688, 10)], round_rect(.006, .008, .002, 1), BR, out=BK)
    for k in (1, -1):
        X = k * .415; sheet(lambda u, v: (lambda x: [x, lerp(fl + .085, top - .045, v), bow(x) - .006])(X + (.5 - u) * .385), 4, 2, BK, WAL, r=.004, deep=.008); sweep([(lambda x: (x, fl + .2575 + b, bow(x) - .0075))(X + a) for a, b in round_rect(.325, .285, .020, 2)], [(-.002, -.0025), (.0018, -.002), (.0018, .002), (-.002, .0025)], GOLD, out=BK, closed=True); x = X - k * .150; lathe([(.001, .024), (.010, .022), (.013, .014), (.006, .006), (.013, 0)], (x, fl + .258, bow(x) - .007), BR, '-z', seg=10)
        t = lambda a, b, o: (lambda x: [x, fl + .258 + b, bow(x) - .0065 - o])(X + a); [skin(lambda u, v: t(.055 * v * cos(a0 + (u - .5) * .55), .085 * v * sin(a0 + (u - .5) * .55), .0012), 2, [.12, .6, 1], BK, M('wood', '#e2bd8a')) for a0 in span(0, TAU, 8)[:-1]]            # a star in lighter wood
    bz = bow(0); sheet(lambda u, v: [(1 - 2 * u) * .188, lerp(fl + .085, top - .040, v), bz - .008], 1, 1, BK, BLK, r=.006, deep=.012); y = fl + .285; skin(lambda u, v: (lambda a, b: [a * .125 * (1 - .10 * b * b), y + b * .088 * (1 - .10 * a * a), bz - .010 - .016 * (1 - .5 * a * a - .5 * b * b)])(1 - 2 * u, 2 * v - 1), 8, 6, BK, M('plastic', '#23312f')); sweep([(a, y + b, bz - .0125) for a, b in round_rect(.262, .190, .045, 4)], [(-.004, -.007), (.006, -.006), (.012, -.001), (.010, .006), (-.004, .007)], BR, out=BK, closed=True)
    for x in (-.10, -.05, .05, .10): lathe([(.001, .020), (.010, .018), (.012, .004), (.014, 0)], (x, fl + .130, bz - .0085), CLEA if abs(x) < .07 else BR, '-z', seg=10)
    words('REGAL', .020, (0, fl + .130, bz - .0090), BR, .0010, rot=(0, 180, 0), bold=.0006, wide=.9); ty = top + .0005
    for z_, x_ in ((None, 1),): sweep([(x, ty + .045, bow(x) - .004) for x in span(-.655, .655, 10)], round_rect(.008, .008, .003, 1), BR, out=(0, 1, 0)); [cyl(.0045, .046, (x, ty + .022, bow(x) - .004), BR, seg=6) for x in (-.65, -.43, -.215, 0, .215, .43, .65)]
    for x, col, hh, r in ((-.54, '#3f5a2c', .22, .034), (-.45, '#8a4a1a', .18, .037), (-.355, '#c9d6d2', .24, .031), (-.27, '#5a1c22', .20, .033)): lathe([(.001, 0), (r, .002), (r * 1.04, hh * .30), (r, hh * .56), (r * .85, hh * .66), (r * .38, hh * .76), (r * .36, hh * .97), (.001, hh * .97)], (x, ty, zz + .02), M('plastic', col), 'y', seg=12, smooth_=40); lathe([(r * 1.075, hh * .18), (r * 1.09, hh * .30), (r * 1.070, hh * .46)], (x, ty, zz + .02), M('matte', '#e9dcb6'), 'y', seg=12); lathe([(r * .46, hh * .92), (r * .46, hh * 1.02), (r * .30, hh * 1.06), (.001, hh * 1.07)], (x, ty, zz + .02), BR, 'y', seg=10)
    tray = (.40, ty, zz); lathe([(.001, .002), (.150, .002), (.162, .012), (.166, .012), (.158, 0)], tray, CH, 'y', seg=22)
    for dx, dz in ((-.07, .03), (.02, .06), (.08, -.01), (0, -.05)): lathe([(.001, .003), (.023, .004), (.029, .078), (.027, .078), (.022, .010), (.001, .010)], (tray[0] + dx, ty - .0015, zz + dz), M('glass', '#d5e4e4', 'lens'), 'y', seg=9)
    x = .16; lathe([(.001, 0), (.036, .002), (.040, .03), (.040, .13), (.030, .165), (.016, .180), (.016, .20), (.020, .205), (.018, .225), (.001, .230)], (x, ty, zz + .02), M('plastic', '#7fa3a0'), 'y', seg=14, smooth_=50); tube([(x, ty + .205, zz + .02), (x, ty + .215, zz - .025), (x, ty + .185, zz - .035)], .006, CH, seg=6, res=2); rod((x, ty + .222, zz + .02), (x - .005, ty + .228, zz + .070), .005, CH, 6)                                    # soda water
    # along the tunnel behind: a console with a telephone, a lid of walnut, gold edges
    yr = ridge_box(s, -2.44, -.66, .245, lambda z: .165, DLEA, ramp=.05, n=4)
    for a, b in ((-1.36, -.74), (-2.38, -1.72)): sheet(lambda u, v: [(v - .5) * .200, yr(0) + .009 + .006 * sin(v * PI), lerp(a, b, u)], [0, .03, .5, .97, 1], [0, .08, .3, .5, .7, .92, 1], (0, 1, 0), WAL, r=.005, deep=.014); sweep([(x, yr(0) + .003, z) for x, z in ((-.103, a - .004), (.103, a - .004), (.103, b + .004), (-.103, b + .004))], round_rect(.008, .006, .002, 1), BR, out=(0, 1, 0), closed=True)
    q = v3([0, yr(0), -1.54]); pad((.190, .050, .200), q + v3([0, .024, 0]), M('plastic', CRE), r=.35, n=3); lathe([(.001, .010), (.030, .010), (.052, .006), (.056, 0)], q + v3([0, .050, .025]), BR, rot=(8, 0, 0), seg=20); [cyl(.007, .003, q + v3([.042 * cos(a), .0580 + .006 * sin(a) * -.0, .025 + .042 * sin(a)]), M('matte', '#2a1013'), seg=7) for a in span(.6, 5.6, 9)]
    for k in (1, -1): cyl(.006, .035, q + v3([k * .050, .062, -.060]), BR, seg=6); lathe([(.001, -.006), (.026, -.004), (.030, .010), (.018, .022), (.001, .026)], q + v3([k * .085, .080, -.060]), M('plastic', CRE), 'y', seg=12)
    tube([q + v3([-.085, .096, -.060]), q + v3([-.04, .108, -.060]), q + v3([.04, .108, -.060]), q + v3([.085, .096, -.060])], .012, M('plastic', CRE), seg=8, res=2); tube([q + v3([.085 + .004 * sin(t * 2.4), .076 - .022 * min(1, t * .12) * 2.0, -.045 + .006 * t + .004 * cos(t * 2.4)]) for t in span(0, 16, 24)], .0025, M('plastic', '#d8c9a6'), seg=4, res=1)
    # the last wall, a shelf with a rail
    yt = s.belt + .036
    for d_, m in ((1, DLEA), (-1, M('matte', PRIMER))): skin(lambda u, v, d=d_: [(2 * u - 1) * (s.hw(back, min(lerp(s.clear + .07, yt, v), s.belt)) - .03), lerp(s.clear + .07, yt, v), back + .009 * d], 4, 3, (0, 0, d_), m)
    sheet(lambda u, v: [(1 - 2 * u) * (s.up(back, s.belt) - .055), yt, lerp(back - .02, back + .085, v)], 4, [0, .9, 1], (0, 1, 0), CAR_, deep=.024); sweep([(x, yt + .002, back + .086) for x in (-.80, .80)], round_rect(.022, .016, .005, 2), WAL, out=FR)
    b = lambda x, z: s.roof(x / s.up(z, yg), clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))[1]
    for z in (-.36, -1.62): y = b(0, z) - .042; lathe([(.112, .004), (.110, -.010), (.098, -.016), (.092, -.012)], (0, y, z), BR, 'y', seg=20); lathe([(.093, -.010), (.070, -.026), (.001, -.034)], (0, y, z), M('plastic', '#f0e4c4'), 'y', seg=18); lathe([(.001, -.044), (.010, -.040), (.014, -.032), (.006, -.028)], (0, y, z), BR, 'y', seg=10)
    dome((0, b(0, 1.02) - .042, 1.02), r=.052, rim=BR); visors(s, CLEA, clip='#d8c9a6', card='#d8b466')
    for z in (-1.10, .10, .72): sweep([(q * s.up(z, yg) * .90, b(q * .90 * s.up(z, yg), z) - .0440, z) for q in span(-1, 1, 14)], [(-.002, -.006), (.004, -.004), (.004, .004), (-.002, .006)], M('leather', '#cfbf9b'), out=(0, -1, 0))
    with half(): handle_over(s, 1.30, col='#d8c9a6')
    # doors: buttoned leather, a cap and a band of walnut, cream arms, gold lines, carpet and a bright plate where the shoes knock
    for sl, d_ in (('doorL', dF), ('doorBL', dB)):
        L_ = Leaf(s, sl, capping=WAL, w=.026); L_.calm = lambda z, y: 0; za, zb = d_['z0'], d_['z1']; front = sl == 'doorL'; hy, zm = L_.hy, L_.zm; o0 = .0668
        with at(sl):
            f_ = yF if front else yB; a0, b0 = za + .006, zb - .006
            if front: spear(yF, a0, b0, 0, .0085, CH, .010); spear(yF, a0, b0, -.026, .0022, GOLD, .0028)
            else: spear(yB, a0, -1.292, 0, .0085, CH, .010, n=14); spear(yB, a0, -1.40, -.026, .0022, GOLD, .0028)
            coach(a0, b0); line([(lambda p: (p[0], p[1] - .0010, z))(s.edge(z, .70)) for z in span(a0, b0, 4)], CH, .007, out=(.4, 1, 0), h=.005); bow_handle(s, za + .125, .862, CH, l=.15)
            P_ = [v3(p) for p in L_.pts]; mid = v3([0, 1.2, (P_[0][2] + P_[-1][2]) / 2]); sweep([p + v3([.0140, 0, 0]) + unit(v3([0, *(mid - p)[1:]])) * .004 for p in P_[1:-1]], [(-.004, -.006), (.003, -.005), (.0045, 0), (.003, .005), (-.004, .006)], CH, out=(1, 0, 0))                                                                                    # a bright line round the window
            if front: zv = L_.zF(L_.y1) - .16; sweep([(s.up(zv, y) - .014, y, zv) for y in span(s.belt - .02, L_.y1 - .01, 3)], round_rect(.016, .014, .004, 1), CH)
            else: cladding(s, ab, .010, CL, CH, n=6, zlo=dB['z0'] + .006)
            L_.board(DLEA, o=.064); lo_ = max(L_.low(za + .06), L_.low(zb - .06)); t0, t1 = hy - .150, hy + .070
            tuft(lambda a, b, o: (lambda z, y: [L_.inn(z, y, o0) - o, y, z])(zm + a, (t0 + t1) / 2 + b), zb - za - .10, t1 - t0, 7, 2, LEA, BTN, .012, (-1, 0, 0)); L_.rail(hy + .086, round_rect(.012, .020, .003, 1), WAL, o=.068); L_.rail(t0 - .012, round_rect(.010, .010, .002, 1), BR, o=.070)
            L_.arm(CLEA, zm - .20, zm + .12, hy - .070, deep=.064, h=.050, o=.073); L_.rose(BR); L_.lever(za + .150, hy + .045, mat=BR, cup=DLEA, o=.0765)
            lk = max(L_.low(za + .05), L_.low(zb - .05)) if front else L_.low(zm); sheet(lambda u, v: (lambda z: (lambda y: [L_.inn(z, y, .070), y, z])(lerp(L_.low(z) + .006, max(L_.low(z) + .05, t0 - .035), v)))(lerp(za + .035, zb - .035, u)), 8, 2, (-1, 0, 0), CAR_, r=.003, deep=.008)
            pa, pb = (za + .06, zb - .30) if front else (za + .36, zb - .06); y_ = lambda v: lerp(max(L_.low(pa), L_.low(pb)) + .025, max(L_.low(pa), L_.low(pb)) + .135, v); sheet(lambda u, v: (lambda z: [L_.inn(z, y_(v), .078) - .034 * smooth(0, .05, u) * smooth(1, .95, u) * (.7 + .3 * v), y_(v), z])(lerp(pa, pb, u)), [0, .02, .05, .3, .7, .95, .98, 1], [0, .3, .7, 1], (-1, 0, 0), LEA, r=.003, deep=.008); sweep([(L_.inn(z, y_(1), .078) - .034, y_(1) + .002, z) for z in span(pa + .02, pb - .02, 4)], round_rect(.010, .012, .003, 1), BR, out=(-1, 0, 0))
            if front: L_.speaker(zb - .150, t0 - .110, .050, col='#241013', rim=BR, o=.078)
    # lids: a ridge with a bright line on the bonnet, the shape of a wheel pressed into the boot
    cr = lambda q, w: .014 * math.exp(-(q / .045) ** 2) + .012 * math.exp(-((abs(q) - lerp(.76, .40, w)) / .045) ** 2); lid(s, 'hood', ribs=False, crease=cr, liner='#2f2c2b'); underlid(s, 'hood', '#5a1f25', '#4a4644', cells=(7, 4), crease=cr); bay(s, plate_='#c9b27a')
    rq = lambda q, w: math.hypot(q * .75, (w - .47) * .98); ct = lambda q, w: .016 * smooth(.345, .30, rq(q, w)) - .008 * smooth(.235, .20, rq(q, w)); lid(s, 'trunk', ribs=False, crease=ct, liner='#2f2c2b'); underlid(s, 'trunk', '#5a1f25', '#4a4644', cells=(6, 3), crease=lambda q, w: -.0015 - .009 * smooth(.93, .80, abs(q)) * smooth(.07, .20, w) * smooth(.93, .80, w), front=False, stay=False)
    with at('hood'): zz_ = lambda w: lerp(s.F['z0'], s.F['z1'], w); line([(0, s.top(0, zz_(w)) + .0155, zz_(w)) for w in span(.02, .93, 8)], CH, .006, out=(0, 1, 0), h=.006); [line([(k * lerp(.76, .40, w) * .76, s.top(.4, zz_(w)) + .0125, zz_(w)) for w in span(.06, .92, 6)], CH, .004, out=(0, 1, 0), h=.004) for k in (1, -1)]
    with at('trunk'):
        zq = lerp(s.B['z1'], s.B['z0'], .47); lathe([(.001, .010), (.034, .008), (.044, .001), (.046, -.006)], (0, s.top(0, zq) + .012, zq), CH, 'y', seg=20); lathe([(.001, .0125), (.022, .0115), (.025, .008)], (0, s.top(0, zq) + .012, zq), M('plastic', '#a5262f'), 'y', seg=16); z = s.B['z0'] + .070; y = s.top(0, z) + .004; pad((.20, .022, .036), (0, y + .012, z), CH, r=.5, n=3); lathe([(.001, .006), (.013, .005), (.017, 0)], (.15, y + .001, z), CH, 'y', seg=14)
    for q in ('bumperF', 'bumperB'):
        w, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; fb = bar(s, q, [(d * .06, -h * .62), (d * .34, -h * .58), (d * .50, -h * .44), (d * .56, -h * .20), (d * .50, -h * .02), (d * .44, h * .06), (d * .50, h * .14), (d * .52, h * .28), (d * .42, h * .44), (d * .20, h * .54), (d * .04, h * .55)], CH, wrap=.20, power=9, w=1.87)
        with at(q, half=True):
            xb = w * (.235 if e > 0 else .30); lathe([(.052, -.045), (.052, .000), (.046, .022), (.032, .046), (.014, .062), (.001, .066)] if e > 0 else [(.040, -.045), (.040, .010), (.032, .026), (.001, .034)], (xb, y + h * .10, z + e * d * .48), CH, 'z' if e > 0 else '-z', seg=20, smooth_=60); lathe([(.054, -.004), (.054, .006), (.050, .008)] if e > 0 else [(.042, .000), (.042, .010), (.038, .012)], (xb, y + h * .10, z + e * d * .48), M('rubber', RUBBER), 'z' if e > 0 else '-z', seg=20); box((.05, .055, .16), (w * .27, y, z - e * d * .22), M('part', IRON), r=.004)      # bullets of chrome with a ring of rubber
        with at(q, half=True): pad((.036, h * 1.17, .105), (.920, y - .006, z - e * .128), CH, r=.45, n=2)
        with at(q): qs = [(a + 1) / 2 for a in (-.985, -.95, -.89, -.8, -.66, -.45, -.2, 0, .2, .45, .66, .8, .89, .95, .985)]; skin(lambda u, v: v3(fb(np.interp(u * 14, range(15), qs), lerp(.475, .535, v))) + v3([0, 0, e * .0025]), 14, 1, (0, 0, e), M('rubber', RUBBER))
    headlamp(s, 'lampL', .100, rim=CH); mirror(s, 'round', '#dedbd2')
    # the seats: buttoned like an old armchair, cream cords, a folding table of walnut on their backs, a lace cloth where the head rests
    C = Chair(s, w=.590, rest=.72, lean=11); tb = curve([(-1, .92), (-.6, .97), (0, 1.), (.55, .98), (.85, .92), (1, .86)])
    with at('seatL'):
        C.cushion(LEA, LEA, taper=curve([(-1, .80), (-.7, .90), (-.3, .97), (.3, 1.), (1, .99)]), pleats=5, bolster=.075, rise=.014, across=(.60,), groove=.010, thick=1.10); C.back(LEA, LEA, taper=tb, w=.575, wrap=.022, pleats=0, bolster=.085, rise=.020, q0=.09, q1=.41); C.piping(CLEA, r2=(.05, .42), r=.0042)
        g_ = lambda a, b, o: v3(C.f2(a / (C.W * 1.0) * 2 * .98, lerp(.095, .345, b + .5))) + C.fw * (o + .0012); tuft(lambda a, b, o: g_(a, b, o), C.W - .185, 1, 4, 3, LEA, BTN, .017, tuple(C.fw), r=.0065)
        lace = lambda u, v, o=.0112: (lambda q, t: (lambda p, c_: p + unit(p - c_) * o)(v3(C.f2(q * .60, t)), C.on2(0, C.R * .72, 0)))(2 * u - 1, lerp(.350 + .008 * abs(sin(u * PI * 7)), .585, v)); sheet(lace, 14, 11, lambda p: tuple(unit(v3(p) - C.on2(0, C.R * .70, 0))), M('cloth', '#cbbd9c'), r=.001, deep=.0050)
        C.shell(DLEA, -.86, .74, bulge=.010); W, R, T = C.W, C.R, C.T2; t_ = lambda a, b, o: C.on2(a, b * R, -.0725 - o)
        sheet(lambda u, v: t_((u - .5) * .400, lerp(.02, .52, v), .008), [0, .03, .5, .97, 1], [0, .05, .5, .95, 1], BK, WAL, r=.005, deep=.018); sweep([t_(a, .27 + b / R, .009) for a, b in round_rect(.350, .115, .012, 2)], [(-.002, -.002), (.0015, -.0016), (.0015, .0016), (-.002, .002)], GOLD, out=BK, closed=True); pad((.050, .014, .016), t_(0, .49, .014), BR, (-11, 0, 0), r=.4, n=2); [pad((.018, .060, .016), t_(e * .206, .06, .004), BR, (-11, 0, 0), r=.4, n=2) for e in (1, -1)]
        sheet(lambda u, v: t_((u - .5) * .400, lerp(-.70, -.12, v), .002 + .022 * sin(v * PI / 2) * (1 - abs(2 * u - 1) ** 4)), 6, 4, BK, LEA, r=.004, deep=.012); tube([t_((q - .5) * .400, -.12, .005 + .022 * (1 - abs(2 * q - 1) ** 4)) for q in span(.02, .98, 6)], .0045, CLEA, seg=5, res=1); tube([t_(a, b, o) for a, b, o in ((-.15, .62, -.026), (-.15, .62, .030), (.15, .62, .030), (.15, .62, -.026))], .008, BR, seg=8, res=3)
        C.runners(col='#2a2321', dx=.27, hinge='#241013', knob=BR); C.buckle('#241013')
        for e in (1, -1): sheet(lambda u, v: C.on1(e * (C.w / 2 * C.T1(lerp(-.80, .86, u)) - .010), lerp(-.150, -.040, v), lerp(-.80, .86, u) * C.D / 2), 5, 1, (e, 0, 0), DLEA, r=.003, deep=.010); sweep([C.on1(e * (C.w / 2 * C.T1(d_) - .009), -.128, d_ * C.D / 2) for d_ in (-.78, -.4, 0, .4, .84)], [(-.002, -.005), (.004, -.004), (.005, 0), (.004, .004), (-.002, .005)], BR, out=(e, 0, 0))
        sheet(lambda u, v: C.on1((.5 - u) * C.w * .90, lerp(-.150, -.050, v), C.D / 2 - .030), 3, 1, FR, DLEA, r=.003, deep=.010)


if __name__ == '__main__': run()      # with LIGHT=2.3: left alone the lighter goes one step further for the last 200 triangles
