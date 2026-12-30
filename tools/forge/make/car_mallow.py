import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *


@car
def mallow():
    """a long sofa of a saloon, about 1958: one low swell from nose to tail, thick rounded sills, a wide slot mouth"""
    s = Form('mallow', corner=.16, round=.62, flare=.016, roll=2.3, drop=.085, swage=[(.655, .011, .16)], np=2.6, nm=1.7, gutter=.115, roofE=.62)
    c = s.c; H = s.H; dF, dB = s.doors['L']
    ends(s); roofpanel(s); underside(s); wipers(s); screen(s, 'windscreen'); screen(s, 'rearwindow')
    cabin(s, carpet='#4d3a2f')
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf); flank(s, 'quarterL', s.zr, dB['z0'])
        for a in s.arches: arch(s, a)
        rocker(s, s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s)
        post(s, lambda y: s.zR(y) + .012, lambda y: max(dB['z0'] - .004, s.zR(y) + .085), s.ft(dB['z0']) - .03, s.yg + .004)                     # the broad rear pillar
        tube([(s.up(s.zR(y), y) - .022, y, s.zR(y) + .010) for y in span(s.ft(s.zd) - .02, s.yg, 6)], .022, PAINT(), seg=9)
        jamb(s, (dF['z0'] + dB['z1']) / 2); jamb(s, dB['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05); z = (dF['z0'] + dB['z1']) / 2; sweep([(s.up(z, y) - .055, y, z) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .060, .010, 2), M('plastic', s.trim2))
        for a, b in ((dF['z1'] + .008, s.arches[0][0] - .36), (s.arches[1][0] + .36, dB['z0'] - .008)):                                           # the bright line goes on over the wings
            if abs(b - a) > .05: sweep([(s.hw(z, .60) + .004, .60, z) for z in span(min(a, b), max(a, b), 4)], [(-.006, -.010), (.004, -.009), (.007, 0), (.004, .009), (-.006, .010)], M('metal', CHROME))
        # behind the lamps: a deep bright pod growing out of the wing
        x, y, z = s.S['lampL']['at']; q = s.on('nose', x, y); lathe([(.135, q[2] - z - .045), (.128, -.030), (.114, .000), (.106, .012), (.100, .006), (.098, -.05)], (x, y, z), PAINT(), 'z', seg=26, smooth_=60)
        p = v3(s.on('nose', .50, .50)); lathe([(.001, .020), (.022, .017), (.030, .004), (.031, -.004)], p, M('plastic', '#c98a34'), 'z', seg=16); ring(.033, .005, p, M('metal', CHROME), 'z', seg=18, n=5)                                                                    # side lights
    # the mouth: a slot with a bright lip, thin bars and dark behind them
    nx = lambda t, o=0.: v3(s.on('nose', t[0], t[1])) + v3([0, 0, o]); R = round_rect(.98, .118, .055, 5); my = .635
    skin(lambda u, v: nx(((u * 2 - 1) * .485, my + (v - .5) * .112), .004), 12, 3, (0, 0, 1), M('matte', '#0b0a09')); sweep([nx((a, my + b), .006) for a, b in R], [(-.012, -.012), (.006, -.012), (.017, -.004), (.019, .004), (.010, .012), (-.012, .010)], M('metal', CHROME), out=(0, 0, 1), closed=True, sharp=60)
    for i in (-1, 0, 1): sweep([nx((a, my + i * .029), .014) for a in span(-.47, .47, 14)], round_rect(.018, .007, .003, 1), M('metal', '#c9c2b2'), out=(0, 0, 1))
    for a in (-.24, 0, .24): sweep([nx((a, my + b), .010) for b in (-.05, 0, .05)], round_rect(.012, .010, .003, 1), M('metal', '#b3ab9b'), out=(0, 0, 1))
    tail_lamp(s, [(k * .66, .70, .20, .105) for k in (1, -1)]); number_plate(s, 'MALLOW', y=.60)
    for k in (1, -1): cyl(.012, .03, (k * .15, H + .000, .02), M('part', IRON), seg=8)
    with half(): tube([(s.up(z, s.yg) * .80, H - .030 + a, z) for z, a in ((-.62, 0), (-.60, .045), (.22, .045), (.24, 0))], .010, M('metal', STEEL), seg=8, res=3)                                                             # roof rails
    # the boot: floor, sides, a mat and the arches one sees in it
    t = s.S['trunk']; z0, z1 = s.zr + .05, s.zd - .05; skin(lambda u, v: [(1 - 2 * u) * .80, .40, lerp(z0, z1, v)], 2, 3, (0, 1, 0), M('matte', '#4a4038')); skin(lambda u, v: [(1 - 2 * u) * .80, .385, lerp(z0, z1, v)], 2, 2, (0, -1, 0), M('part', '#4b4038'))
    door(s, 'doorL', vent=True, strip=.60); door(s, 'doorBL', strip=.60)
    lid(s, 'hood', crease=lambda q, w: .012 * math.exp(-(q / .10) ** 2) + .006 * math.exp(-((abs(q) - .55) / .10) ** 2))
    with at('hood'):                                                                                                                              # a bright spear on the nose of the bonnet
        zz = lambda w: lerp(s.F['z0'], s.F['z1'], w); sweep([(0, s.top(0, zz(w)) + .016 + o, zz(w)) for w, o in ((.55, -.004), (.60, .004), (.75, .008), (.90, .011), (.965, .008), (.985, -.002))], [(-.004, -.011), (.006, -.008), (.011, 0), (.006, .008), (-.004, .011)], M('metal', CHROME), out=(0, 1, 0), sharp=60)
    lid(s, 'trunk')
    with at('trunk'): z = s.B['z0'] + .055; y = s.top(0, z); pad((.20, .022, .040), (0, y + .012, z), M('metal', CHROME), r=.45, n=3); cyl(.010, .014, (0, y + .008, z - .034), M('metal', '#8d877c'), rot=(-60, 0, 0), seg=10)
    for q in ('bumperF', 'bumperB'):
        w, h, d = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; bar(s, q, [(d * .10, -h * .50), (d * .40, -h * .44), (d * .54, -h * .22), (d * .56, 0), (d * .50, h * .22), (d * .36, h * .40), (d * .10, h * .48)], M('metal', '#d8d1c2'), wrap=.15)
        with at(q, half=True): pad((.055, h * 1.25, .062), (w * .22, y, z + e * d * .56), M('metal', '#d8d1c2'), r=.55, n=3); box((.045, .055, .10), (w * .27, y, z - e * d * .15), M('part', IRON), r=.004)
    headlamp(s, 'lampL', .095, hood=True); mirror(s, 'round')
    for q in ('seatL',): seat(s, q, 'bench', '#8d4a3d', '#dcc59a', 5)


run()
