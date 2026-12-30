import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_nettle import pressed, cant, surround, seal, pane, rounded, Rear, cladding, kick, corner_lamp, valance, noseuv, ACROSS, hatch, quarter_window, hatch_body, struts
CARS.pop('nettle', None)


@car
def wattle():
    """a small electric box, an idea of the future from 1974: a cube like a worn piece of soap, a blank face with one black slot, everything flush"""
    ENDZ = -1.830; GREY, DARKG = '#2f3335', '#1d2022'; G = M('plastic', GREY); INK = M('plastic', '#101213')
    s = Form('wattle', zr=ENDZ, corner=.12, round=.42, flare=.008, flareW=.10, roll=2.1, drop=.075, crown=.026, tuckIn=.05, barrel=.022, np=3.4, nm=1.9, nose=[[0, 1], [.030, .955], [.062, .84], [.078, .62], [.074, .35], [.035, 0]], swage=[(.415, .011, .13)], more=lambda z, y: -.010 * math.exp(-((y - .56) / .09) ** 2), gutter=.125, roofE=.66, roofP=3.2, roofQ=2.0, bowF=.06, bowR=.035, roofR=0, bowG=.095, tail=[[.03, 1], [.03, 0]])
    c = s.c; H = s.H; dF, dB = s.doors['L']; af, ab = s.arches; N = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o])
    R = Rear(s, [(.23, ENDZ + .02), (.45, ENDZ), (.95, ENDZ), (1.48, ENDZ + .038), (1.60, ENDZ + .055)], [(.23, .020), (.45, .044), (.9, .052), (1.3, .046), (1.6, .03)], 3.2, 2.)
    ends(s, nose=False, tail=False); valance(s, 1, '#24282a'); valance(s, -1, '#24282a'); roofpanel(s, liner='#b9bfbf', gutter=M('rubber', RUBBER)); underside(s); wipers(s, n=1, col='#1c1d1f'); screen(s, 'windscreen', chrome=False, seal=.014, belly=.03); cant(s, '#b9bfbf'); surround(s, '#a9b0b0')
    cabin(s, back=ENDZ + .03, wall=False, carpet='#33383a', radio=False)
    CL = [(-.008, -1.4), (-.011, .3), (-.007, .85), (.004, 1.), (.020, .9), (.030, .5), (.034, -.15)]
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf, low=.30); flank(s, 'quarterL', s.zr, dB['z0'], back='#4a4f52', low=.30)
        for a in s.arches: arch(s, a, lip=0, lining='#22282a')
        cladding(s, af, .018, CL, G, zlo=dF['z1'] + .004); cladding(s, ab, .018, CL, G, zhi=dB['z0'] - .004); kick(s, af, s.zc + .04, M('matte', '#33383a')); kick(s, ab, s.zr, M('matte', '#4a4f52'), -1)
        rocker(s, ab[0] + ab[2] - .03, af[0] - af[2] + .03, G); pillarA(s, w=.060, d=.070, y0=s.ft(s.zc) - .02)
        f = c['fillers']['fuel']; fx, fy, fz = f['at']; x = s.hw(fz, fy); lathe([(.060, -.02), (.058, .012), (.050, .019), (.044, .015), (.042, .004)], (x - .002, fy, fz), G, rot=(0, 0, -90 + 16), seg=22)
        quarter_window(s, dB['z0'] - .004, R, s.ft(-1.4) - .02, [(-1.635, s.belt + .065), (-1.615, s.yg - .06), (-1.035, s.yg - .06), (-1.035, s.belt + .065)], .085, back='#b9bfbf', sz=.013)
        jamb(s, (dF['z0'] + dB['z1']) / 2); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05); z = (dF['z0'] + dB['z1']) / 2; sweep([(s.up(z, y) - .050, y, z) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .062, .012, 2), M('plastic', '#b9bfbf'))
        # roof rails that lie on the roof
        rx = .60; ry = lambda z: s.roof(rx / s.up(z, s.yg), clamp((z - s.roof(.8, 0)[2]) / (s.roof(.8, 1)[2] - s.roof(.8, 0)[2])))[1]; sweep([(rx, ry(z) + o, z) for z, o in ((-1.50, .004), (-1.44, .030), (-1.34, .040), (-.9, .040), (-.4, .040), (.1, .040), (.26, .040), (.36, .030), (.42, .004))], round_rect(.020, .026, .007, 2), M('plastic', '#3b4144'), out=(0, 1, 0))
        for z in (-1.34, -.55, .26): box((.030, .044, .07), (rx, ry(z) + .015, z), G, r=.008, seg=2)
    # the face: blank, one black slot from side to side, a line of light in it
    y0, y1 = .668, .772; L = [noseuv(s, *p) for p in rounded([(-.728, y0), (.728, y0), (.728, y1), (-.728, y1)], .040, 6)]; nf = lambda u, v: s.nose(u * 2 - 1, v)
    pressed(nf, ACROSS, [0, .02, .08, .18, .30, .42, .52, .60, .72, .82, .90, .95, .985, 1], (0, .3, 1), M('paint', '#ffffff', 'nose'), holes=[L], deep=.016, lip=.066, r=.006, back=M('matte', PRIMER))
    skin(lambda u, v: N((u * 2 - 1) * .735, lerp(y0 - .004, y1 + .004, v), -.062), 16, 2, (0, 0, 1), M('matte', '#0c0d0e')); XS = lambda w: [(q * w) for q in (-1, -.985, -.9, -.7, -.45, -.2, 0, .2, .45, .7, .9, .985, 1)]
    sheet(lambda u, v: N((u * 2 - 1) * .532, lerp(y0 + .004, y1 - .004, v), -.012 - .010 * sin(v * PI)), 14, [0, .2, .4, .6, .8, 1], (0, 0, 1), INK, r=.003, deep=.03)
    sheet(lambda u, v: N((u * 2 - 1) * .505, .7085 + v * .023, -.0165), 14, 1, (0, 0, 1), M('plastic', '#dfe8e8'), r=.003, deep=.008); skin(lambda u, v: N((u * 2 - 1) * .503, .7095 + v * .021, -.0135), 14, 1, (0, 0, 1), M('glow', '#eafcff', 'glow:front'))
    lathe([(.001, .004), (.024, .004), (.030, .0015), (.032, -.004)], N(0, .845, .001), M('metal', '#c4c8c8'), rot=(65, 0, 0), seg=20); lathe([(.001, .006), (.012, .006), (.014, .003)], N(0, .845, .001), INK, rot=(65, 0, 0), seg=14)
    with half(): box((.085, .020, .018), N(.60, .575, -.004), M('plastic', '#c98a34'), (0, 14, 0), r=.006, seg=2)
    # the back
    yb = .58; W = curve([(.58, .700), (.85, .694), (.98, .640), (1.52, .585)]); hatch_body(s, R, yb, W, '#4a4f52', .310)
    with half():
        for yy, hh, gl, col, lit in ((1.235, .20, 'tail', '#7c211b', '#ff3b26'), (1.060, .14, 'stop', '#8a2a20', '#ff7a5a')):                      # tall lamps on the pillars, one above the other
            pts = [(lambda p: (p[0] - .006, p[1], p[2] - .002))(R.at(.955, yy + t * hh / 2)) for t in span(-1, 1, 4)]; sweep([p for p in pts], round_rect(.066, .050, .014, 3), M('plastic', col), out=(1, 0, -.6)); sweep(pts, round_rect(.0715, .0545, .015, 3), M('glow', lit, 'glow:' + gl), out=(1, 0, -.6))
        pts = [(lambda p: (p[0] - .010, p[1], p[2] + .006))(R.at(.955, y)) for y in span(.978, 1.348, 6)]; sweep(pts, round_rect(.076, .056, .014, 3), INK, out=(1, 0, -.6))
    number_plate(s, 'WATTLE', y=.515, w=.30, lift=.052)
    sheet(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(ENDZ + .055, -1.125, v), .85) - .055), .902, lerp(ENDZ + .055, -1.125, v)], [0, .03, .5, .97, 1], [0, .03, .5, .97, 1], (0, 1, 0), M('matte', '#565d60'), deep=.022, back=M('matte', '#3d4345'))
    for i in range(5): box((1.24, .008, .045), (0, .905, -1.22 - i * .125), M('plastic', '#3d4345'), r=.003, seg=2)
    for d, m in ((1, M('plastic', '#565d60')), (-1, M('matte', '#3d4345'))): skin(lambda u, v, d=d: [(1 - 2 * u) * (s.hw(-1.12, .6) - .03), lerp(s.floor, .902, v), -1.12 + d * .008], 2, 2, (0, 0, d), m)
    b = lambda z: s.roof(0, clamp((z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2])))[1]; pad((.040, .050, .13), (0, b(-1.45) + .016, -1.45), G, (6, 0, 0), r=.6, n=3)
    # inside: a pale strip of wood through the whole dashboard, a tray, a lamp under the roof
    zc = s.zc; hx = s.up(zc, s.belt) - .06; sweep([((1 - 2 * u) * hx, s.belt - .046, zc - .262 - .022 * (1 - (1 - 2 * u) ** 2)) for u in span(0, 1, 12)], round_rect(.026, .012, .004, 2), M('matte', '#b08a5a'), out=(0, 1, 0))
    for x in (-.34, -.28, -.22): box((.040, .022, .010), (x, .800, zc - .266), M('plastic', '#d8dcda'), (-6, 0, 0), r=.004, seg=2)
    pad((.22, .022, .12), (0, H - .060, -.10), M('plastic', '#d8dcda'), r=.3, n=3)
    for sl, d in (('doorL', dF), ('doorBL', dB)):
        door(s, sl, handle='none', chrome=False)
        with at(sl):
            zh = d['z0'] + .12; y = s.belt - .115; x = s.hw(zh, y); sheet(lambda u, v: (lambda yy, zz: [s.hw(zz, yy) + .0035 - .010 * sin(u * PI) * sin(v * PI), yy, zz])(lerp(y - .026, y + .026, v), lerp(zh - .070, zh + .070, u)), 5, 4, (1, 0, 0), G, r=.004, deep=.006); pad((.012, .018, .115), (x + .003, y + .012, zh), M('plastic', '#4a5254'), r=.3, n=2)      # a grip in a flat cup
            cladding(s, af if sl == 'doorL' else ab, .018, CL, G, n=8, **({'zhi': dF['z1'] - .006} if sl == 'doorL' else {'zlo': dB['z0'] + .006}))
    lid(s, 'hood', liner='#8f9696', crease=lambda q, w: -.006 * math.exp(-((abs(q) - .80) / .05) ** 2))
    hatch(s, R, yb + .004, 1.516, lambda y: W(y) - .003, (.590, .535, s.belt + .070, 1.440), .085, liner='#565d60', creases=lambda x, y: .012 * math.exp(-((y - .70) / .035) ** 2) * (1 - smooth(.52, .60, abs(x))))
    with at('trunk'):
        zz = R.x(0, .852)[2]; sheet(lambda u, v: R.x((1 - 2 * u) * .16, lerp(.835, .872, v)) + v3([0, 0, -.004 + .010 * sin(u * PI) * sin(v * PI)]), 6, 4, (0, 0, -1), G, r=.004, deep=.006); pad((.27, .014, .014), (0, .868, zz - .006), M('plastic', '#4a5254'), r=.3, n=2); struts(s, W, 1.49, R.x(.56, 1.2)[2] + .055, .95); box((1.20, .24, .012), (0, .715, R.x(0, .7)[2] + .052), M('plastic', '#4a4f52'), r=.008, seg=2)
        rod((0, .990, R.x(0, .99)[2] - .024), (-.36, 1.000, R.x(-.36, 1.)[2] - .020), .005, M('part', '#1c1d1f'), 6); cyl(.018, .034, (0, .990, R.x(0, .99)[2] - .008), G, 'z', seg=14); rod((-.02, .995, R.x(0, .995)[2] - .012), (-.42, 1.006, R.x(-.42, 1.006)[2] - .012), .004, M('rubber', RUBBER), 5)
    for q in ('bumperF', 'bumperB'):
        w_, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1
        bar(s, q, [(-.03, -.115), (.020, -.110), (.046, -.090), (.058, -.055), (.060, -.010), (.054, .025), (.036, .046), (.0, .052)], M('plastic', '#33393b'), wrap=.20, power=6, w=1.74)
        with at(q):
            with half():
                box((.05, .05, .12), (w_ * .27, y, z - e * .06), M('part', IRON), r=.004); pad((.17, .046, .026), (w_ * .29, y - .020, z + e * .052), M('plastic', '#50585a'), r=.30, n=3)
            if e > 0: box((.50, .024, .012), (0, y - .022, z + .056), M('matte', '#141617'), r=.004)
    # lamps: a smoked box with two square eyes that ends the slot
    with at('lampL'):
        xa, xb = .548, .722; F = lambda u, v: N(lerp(xa, xb, u), lerp(y0 + .005, y1 - .005, v), -.005); hole = [(.5 + a / (xb - xa), .5 + b_ / .094) for a, b_ in round_rect(.150, .066, .016, 4)]
        pressed(F, [0, .1, .5, .9, 1], [0, .15, .85, 1], (0, 0, 1), G, holes=[hole], r=.003, deep=.050, lip=.030); skin(lambda u, v: N(lerp(xa, xb, u), lerp(y0 + .008, y1 - .008, v), -.030), 4, 1, (0, 0, 1), M('metal', '#8f9694'))
        for x in (.594, .676):
            p = N(x, .72, -.014); ry = math.degrees(math.atan2(-(N(x + .02, .72)[2] - N(x - .02, .72)[2]), .04)); box((.060, .050, .020), p, M('metal', '#cfd3cf'), (0, ry, 0), r=.006, seg=2); box((.046, .036, .004), p + v3([.010 * sin(math.radians(ry)), 0, .010]), M('matte', '#eee9d6'), (0, ry, 0), r=.001); box((.050, .040, .005), p + v3([.011 * sin(math.radians(ry)), 0, .0115]), M('glow', '#fff1c9', 'glow'), (0, ry, 0), r=0)
        skin(lambda u, v: N(lerp(xa + .008, xb - .008, u), lerp(y0 + .013, y1 - .013, v), -.007), 5, 1, (0, 0, 1), M('glass', '#c2d8d4', 'lens')); box((.10, .05, .03), N(.635, .72, -.05), M('part', '#2b2725'), r=.004)
    mirror(s, 'box', GREY); seat(s, 'seatL', 'bucket', '#5f6c70', '#3a4346', 4, head=True)


if __name__ == '__main__': run()
