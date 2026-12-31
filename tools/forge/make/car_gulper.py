import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from car import *
import car as C_
from car_muckle import *                                                # the tool chest lies there
from car_muckle import _tube, _basis
import oldies as O_; from thin import thin

ORANGE, TOOTH, MAW, YOLK, INK = '#ee7a22', '#efe6cc', '#4a1420', '#f2c230', '#14181a'
AX, HUB = 1.68, .84                                                     # where the axles stand, how high the hubs are
XI = .63                                                                # inner wall of the wheel wells: the springs stand between it and the tyre


def on_side(s, z, y, o): return v3([s.hw(z, y) + o, y, z])
def fan(s, pts, mat, o, mid=None):
    """a flat patch of paint on the left side: its outline [(z, y), ...], filled from its middle"""
    P = [on_side(s, z, y, o) for z, y in pts]; m = on_side(s, *mid, o) if mid else sum(P) / len(P); n = unit(sum((np.cross(P[i] - m, P[(i + 1) % len(P)] - m) for i in range(len(P))), v3([0, 0, 0]))); w = n[0] > 0; n = n if w else -n; k = len(P); C_._raw(P + [m], [n] * (k + 1), [t for i in range(k) for t in ((i, (i + 1) % k, k) if w else ((i + 1) % k, i, k))], mat)


def well_(s, k, za, zb):
    """a wheel house without an outside: a drum over the tyre and its inner wall, cut off where the body ends (za, zb)"""
    az, ay, r = s.arches[k]; lo = s.clear + .01; r += .004; low = lambda z: lo + .125 * smooth(.45, .62, (z - az) * (1 if az > 0 else -1)); A = [az + cos(t) * r for t in span(PI, 0, 22)]; Z = [z for z in A if za < z < zb]; Z = [za, *Z, zb]; Y = lambda z, o=0.: max(lo, ay + math.sqrt(max(0, (r + o) ** 2 - (z - az) ** 2))); LN, BK = M('matte', '#25282a'), M('matte', PRIMER); us = [(z - za) / (zb - za) for z in Z]; z_ = lambda u: lerp(za, zb, u)
    skin(lambda u, v: [lerp(XI, s.hw(z_(u), Y(z_(u))) - .006, v), Y(z_(u)), z_(u)], us, 2, lambda p: (0, ay - p[1], az - p[2]), LN); skin(lambda u, v: [lerp(XI, s.hw(z_(u), Y(z_(u))) - .012, v), Y(z_(u), .010) + .002, z_(u)], us, 1, lambda p: (0, p[1] - ay, p[2] - az), BK)
    skin(lambda u, v: [XI, lerp(low(z_(u)), Y(z_(u)), v), z_(u)], us, 1, (1, 0, 0), LN); skin(lambda u, v: [XI - .005, lerp(low(z_(u)), Y(z_(u)) + .008, v), z_(u)], us, 1, (-1, 0, 0), BK)
    t0 = math.acos(clamp((zb - az) / r, -1, 1)); t1 = math.acos(clamp((za - az) / r, -1, 1)); t1 = min(t1, PI - math.asin((s.sill - ay) / r)); t0 = max(t0, math.asin((s.sill - ay) / r))
    sweep([on_side(s, az + cos(t) * (r - .004), ay + sin(t) * (r - .004), -.001) for t in span(t0, t1, 22)], [(.016 * x, .013 * y) for x, y in ((-.6, -.9), (.7, -.9), (1., -.4), (1., .3), (.6, .8), (-.6, 1.))], M('rubber', '#1a1c1d'), sharp=60)


def maw(s, k, za, zb, n):
    """the arch is a mouth: a dark ring round it, an orange lip, teeth that bite inwards. za, zb: how far along the car it may go"""
    az, ay, r = s.arches[k]; lo = s.sill + .012; P = lambda t, q: (lambda z, y: (clamp(z, za, zb), max(lo, y)))(az + cos(t) * q, ay + sin(t) * q); t0 = max(math.asin((lo - ay) / (r + .10)), math.acos(clamp((zb - az) / (r + .03), -1, 1))); t1 = min(PI - math.asin((lo - ay) / (r + .10)), math.acos(clamp((za - az) / (r + .03), -1, 1)))
    ring_ = lambda a, b, m, o: skin(lambda u, v: on_side(s, *P(lerp(t0, t1, u), lerp(a, b, v)), o), 34, 2, (1, 0, 0), m); ring_(r + .012, r + .092, M('matte', MAW), .0050); ring_(r + .092, r + .112, M('matte', ORANGE), .0054)
    for i in range(n):
        a = lerp(t0, t1, (i + .08) / n); b = lerp(t0, t1, (i + .92) / n); m = lerp(a, b, .5 + .10 * (rnd(i, k) - .5)); deep = r + .020 + .016 * rnd(i, 3 + k); fan(s, [P(a, r + .0915), P(lerp(a, m, .55), lerp(r + .0915, deep, .42)), P(m, deep), P(lerp(b, m, .55), lerp(r + .0915, deep, .42)), P(b, r + .0915), P(m, r + .0915)], M('matte', TOOTH), .0078)


def wave_(s, za, zb, f, w, mat, o=.0050, n=12):
    """a painted lick along the side: f(t) the height, w(t) the half width, t 0..1 from za to zb"""
    skin(lambda u, v: (lambda z: on_side(s, z, clamp(f(u) + (2 * v - 1) * w(u), s.sill + .012, s.ys(z) - .006), o))(lerp(za, zb, u)), n, 2, (1, 0, 0), mat)


@car
def gulper():
    """a show truck, about 1978 on a cab of 1953: a small round pick-up with a grin, teeth round its wheels, standing on orange tubes over four tractor tyres"""
    CR = M('metal', CHROME); AL = M('metal', '#c3c3bb'); ST = M('metal', '#8f8d85'); K = M('plastic', '#1c1f20'); KP = M('part', '#2b2d2e'); FR = M('plastic', ORANGE); DARK_ = M('matte', '#141617'); LINER = '#2a2523'; on0 = Form.on
    line = lambda z: 2.150 - .010 * smooth(1.2, 2.3, z); s = Body('gulper', wing=.034, swell=.034, lines=[lambda z: line(z) - .15, line, lambda z: line(z) + .02], press=wave(line, .012, .40, .024), snout=(.24, .060), corner=.24, round=.34, more=lambda z, y: 0, flare=.012, flareW=.07, roll=2.3, gutter=.112, roofP=2.9, roofE=.60, bowR=0, roofR=.006, bowF=.05, bowG=.05)
    s.arches = [(AX, 1.22, .885), (-AX, 1.22, .885)]; c = s.c; H = s.H; b = c['bed']; y0, z0, z1, w = b['y'], b['z0'], b['z1'], b['w'] / 2; top = y0 + b['wall']; dF = s.doors['L'][0]; ZT = -2.335
    s.zr = ZT                                                            # its sides run on over the bed; the cab ends at zd
    D_ = curve([(0, .006), (.10, .030), (.35, .052), (.62, .054), (.82, .044), (.94, .022), (1, 0)]); yt = lambda x: s.top(x, s.zf); lowS = s.under(s.zf)
    def nose(q, v):                                                      # the face: narrow below, between the tyres, as wide as the wings above
        x0 = q * s.xt(s.zf); lo = lerp(s.k['low'], lowS, smooth(XI - .03, XI + .015, abs(x0))); y = lerp(lo, yt(x0), v); return [q * s.hw(s.zf, min(y, s.ys(s.zf))), y, s.zf + D_((y - s.k['low']) / (yt(x0) - s.k['low'])) * (1 - abs(q) ** 4.5) ** (1 / 2.)]
    s.nose = nose; s.on = lambda e, x, y: [x, y, ZT - .004] if e == 'tail' else on0(s, e, x, y); nx = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o])
    s.zr = -.50; ends(s, nose=False, valance=False); bare_roof(s, LINER); cant(s, LINER); wipers_(s, CR); lo, hi, d = edges(s, 'windscreen'); screen(s, 'windscreen', lo, lambda q: hi(q) - v3([0, .006, 0]), d, chrome=True)
    backwall(s, 2.620, 1.20, .42, .10, s.sill, M('leather', '#2a2624')); weather(s, M('leather', '#2a2624')); s.zr = ZT; cabin_(s, -.472); s.zr = ZT
    face_(s, nx, CR, FR)
    # ---- the skin
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf, step=.16); flank(s, 'quarterL', -.500, dF['z0'], step=.07, top=True); pillarA(s, w=.056)
        rocker(s, -.50, s.arches[0][0] - s.arches[0][2] + .025, PAINT(.9)); jamb(s, dF['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        zq = lambda y: max(s.zd, s.zR(y)); sheet(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) if y >= s.belt else s.hw(z, y), y, z])(lerp(zq(y) + .004, max(dF['z0'] - .004, s.zR(y) + .085), u)))(lerp(s.ft(-.45) - .055, s.yg + .004, v)), [0, .08, .2, .35, .5, .75, 1], 4, (1, 0, -.4), PAINT(), r=.008, deep=.03, back=M('leather', '#2a2624'))
        well_(s, 0, .83, s.zf - .006); well_(s, 1, ZT + .012, -.83); maw(s, 0, dF['z1'] + .012, s.zf - .030, 17); maw(s, 1, ZT + .030, -.560, 17)
    s.zr = ZT; bed_(s, y0, z0, z1, w, top, ZT, CR, K, KP, FR); tail_(s, ZT, y0, w, top, CR, K); frame_(s, FR, KP, ST, AL, CR); steps_(s, FR, AL, ST, KP); legs_(CR, KP, ST, AL)
    # ---- on the roof: a bar with five lamps, a horn with three mouths
    yb = H + .070; zb_ = s.zw - .10; tube([(s.roof(.93, .72)[0] - .02, s.roof(.93, .72)[1] - .01, zb_), (.70, yb - .02, zb_), (.62, yb, zb_), (0, yb + .012, zb_), (-.62, yb, zb_), (-.70, yb - .02, zb_), (-s.roof(.93, .72)[0] + .02, s.roof(.93, .72)[1] - .01, zb_)], .018, FR, seg=8, res=3)
    for x in (-.52, -.26, 0, .26, .52): spots_([(x, yb + .105, zb_ + .012, .078)], '#c3c3bb'); rod((x, yb + .005, zb_), (x, yb + .040, zb_), .010, KP, 6)
    for x, L in ((-.10, .30), (0, .40), (.10, .34)): zz = zb_ - .20; yy = H + .045; lathe([(.001, 0), (.020, .002), (.022, .018), (.009, .030), (.011, L * .62), (.020, L * .84), (.044, L), (.040, L + .002), (.001, L * .80)], (x, yy, zz + .26), CR, '-z', seg=12, smooth_=60)
    box((.27, .012, .10), (0, H + .010, zb_ - .02), KP, r=.003); [box((.016, .040, .020), (x, H + .025, zb_ - .02), KP, r=.003) for x in (-.10, 0, .10)]
    # ---- what comes off
    hood_(s, CR, AL, K); card_(s, doorshell(s, 'doorL', vent=True, step=.14, handle_='lever'))
    with at('doorL'):                                                    # a big eye behind the front wheel, and licks of colour running back from it
        ez, ey = .40, 1.905; cir = lambda r_, n=20, k_=1.: [(ez + r_ * cos(t), ey + r_ * k_ * sin(t)) for t in span(0, TAU, n)[:-1]]; s.quiet = False
        for f, w_, m in ((lambda t: 1.70 + .10 * sin(t * 3.6 + .3), lambda t: .050 * (1 - t) ** .7 + .012, ORANGE), (lambda t: 1.83 + .12 * sin(t * 3.4 + .2), lambda t: .042 * (1 - t) ** .7 + .010, YOLK), (lambda t: 1.955 + .10 * sin(t * 3.2 + .1), lambda t: .034 * (1 - t) ** .7 + .008, TOOTH)): wave_(s, .30, dF['z0'] + .012, f, w_, M('matte', m))
        fan(s, cir(.150, 24, .92), M('matte', INK), .0064, (ez, ey)); fan(s, cir(.134, 24, .92), M('matte', TOOTH), .0082, (ez, ey)); fan(s, cir(.100), M('matte', YOLK), .0100, (ez, ey)); fan(s, [(ez + .022 * cos(t) * (1 if abs(sin(t)) < .99 else 0), ey + .088 * sin(t)) for t in span(0, TAU, 12)[:-1]], M('matte', INK), .0118, (ez, ey)); fan(s, [(ez + .045 + .018 * cos(t), ey + .042 + .018 * sin(t)) for t in span(0, TAU, 8)[:-1]], M('matte', '#ffffff'), .0134)
        skin(lambda u, v: (lambda a, q: on_side(s, ez + cos(a) * q, ey + sin(a) * q * .92, .0136))(lerp(.35, 2.5, u), lerp(.098 + .05 * abs(2 * u - 1) ** 2, .158, v)), 10, 1, (1, 0, 0), M('matte', MAW))      # the lid hangs half over it
    with half():
        for f, w_, m in ((lambda t: 1.70 + .10 * sin(3.9 + t * .6), lambda t: .012, ORANGE), (lambda t: 1.83 + .12 * sin(3.6 + t * .6), lambda t: .010, YOLK), (lambda t: 1.955 + .10 * sin(3.3 + t * .6), lambda t: .008, TOOTH)): wave_(s, dF['z0'] - .008, -.492, f, w_, M('matte', m), n=3)
    headlamp(s, 'lampL', .098, hood=False); mirror(s, 'round'); seats_(s); bumpers_(s, CR, KP)


def face_(s, nx, CR, FR):
    """a grin between the front wheels: a wide mouth with crooked teeth above and below, a dark throat with a screen, lamps for eyes in round pods, the name over it"""
    my, mw, mh = 1.880, 1.100, .330; E = holed(s, [(0, my, mw, mh, .150, 16, 9)], M('paint', '#ffffff', 'nose'), xs=[k * q / s.hw(s.zf, 1.9) for k in (1, -1) for q in (.560, .595, .612, .628, .650, .680, .30, .10)]); T = M('matte', TOOTH)
    well(E[0], .150, M('matte', MAW), None, taper=.04); lip(E[0], [(-.014, -.004), (.012, -.018), (.030, -.016), (.040, .002), (.034, .018), (.014, .028), (-.014, .026)], M('matte', ORANGE))
    hy = lambda x: mh / 2 - .150 + math.sqrt(max(0, .150 ** 2 - max(0, abs(x) - (mw / 2 - .150)) ** 2)); n = 9
    for up_ in (1, -1):
        for i in range(n if up_ > 0 else n - 1):
            x = (i - (n - 1) / 2 + (0 if up_ > 0 else .5)) * .114; hh = hy(x); L = (.150 if up_ > 0 else .118) * (.80 + .35 * rnd(i, 4 + up_)) * min(1, hh / .13); wd = .050; ln = (rnd(i, 9) - .5) * .02; yb = my + up_ * (hh + .012); z_ = nx(x, my + up_ * hh * .8)[2] - .006
            V = [v3([x + a * wd * q + ln * t, yb - up_ * L * t, z_ + e]) for t, q in ((0, 1), (.45, .86), (.80, .46)) for a, e in ((-1, -.030), (-.55, .004), (0, .016), (.55, .004), (1, -.030))] + [v3([x + ln, yb - up_ * L, z_ - .004])]; fs = [[r_ * 5 + j, r_ * 5 + j + 1, r_ * 5 + j + 6, r_ * 5 + j + 5] for r_ in range(2) for j in range(4)] + [[10 + j, 11 + j, 15] for j in range(4)]; q_ = fs[1]; fs = fs if np.cross(V[q_[1]] - V[q_[0]], V[q_[2]] - V[q_[0]])[2] > 0 else [f[::-1] for f in fs]; mesh(V, fs, T, 60)
    zg = s.zf - .070; G_ = M('part', '#3a3d3e'); [rod((x, my - hy(x) * .97, zg), (x, my + hy(x) * .97, zg), .0028, G_, 3) for x in span(-.50, .50, 20)]; [rod((-.52, y, zg), (.52, y, zg), .0028, G_, 3) for y in span(my - .10, my + .10, 5)]
    letters('GULPER', .062, .0130, (0, 0, 0), CR, .012, unit(v3([0, .30, 1])), gap=.040, wide=1.15, put=lambda x, y: nx(x, 2.128 + y * .95, -.004))
    lx, ly, lz = s.S['lampL']['at']
    with half():
        q = nx(lx, ly)[2] - lz; lathe([(.080, q - .07), (.118, min(q, -.02) - .02), (.126, -.010), (.128, .012), (.122, .018)], (lx, ly, lz), PAINT(), 'z', seg=26, smooth_=60); lathe([(.128, .010), (.128, .020), (.116, .026), (.106, .012), (.100, -.05)], (lx, ly, lz), CR, 'z', seg=26, smooth_=50)
        # cheeks: the sides of the narrow part, bent back into the wheel house
        ya, yb = s.k['low'], s.under(s.zf) + .02; sheet(lambda u, v: [XI + .010, lerp(ya, yb, v), lerp(s.zf - .16, s.zf + .010 + .030 * v, u)], [0, .9, 1], 3, (1, 0, 0), PAINT(.9), r=.004, deep=.012)
        p = nx(.700, 1.888, .0); 
    skin(lambda u, v: [(u * 2 - 1) * (XI - .004), lerp(s.clear + .02, s.k['low'] + .02, v), s.zf - .004 - .06 * (1 - v)], 4, 2, (0, 0, 1), M('matte', '#1d2021'))


def hood_(s, CR, AL, K):
    """the bonnet with a hole for the blower to stand out of, a black lip round it, licks of paint on both sides"""
    F_ = s.F; a, b = F_['z0'] + .005, F_['z1'] - .005; W = lambda z: s.hx(z) - .006; f = lambda u, v: (lambda z: (lambda x: v3([x, s.top(x, z) + .002, z]))((1 - 2 * u) * W(z)))(lerp(a, b, v)); hx, ha, hb = .250, 1.215, 1.705; wz = W((ha + hb) / 2); u0, u1, v0, v1 = (1 - hx / wz) / 2, (1 + hx / wz) / 2, (ha - a) / (b - a), (hb - a) / (b - a)
    us = sorted({0, .008, .035, .10, .19, .27, u0, (u0 + .5) / 2, .5, (u1 + .5) / 2, u1, .73, .81, .90, .965, .992, 1}); vs = sorted({0, .015, .06, .15, v0, .36, .46, v1, .72, .82, .90, .95, .985, 1}); LN = M('matte', '#3a3431'); y_ = lambda x, z: s.top(x, z)
    with at('hood'):
        sheet(f, us, vs, (0, 1, 0), M('paint', '#ffffff', 'hood'), r=.005, deep=.018, hole=(u0, u1, v0, v1))
        Q = [(clamp(x, -hx, hx), clamp(z, ha, hb)) for x, z in ((p, (ha + hb) / 2 + q) for p, q in round_rect(2 * hx, hb - ha, .012, 2))]; sweep([(x, y_(x, z) + .003, z) for x, z in Q], [(-.026, -.012), (.014, -.014), (.024, -.004), (.022, .010), (-.026, .012)], M('rubber', '#17191a'), out=(0, 1, 0), closed=True, sharp=60)
        sheet(lambda u, v: f(u, v) - v3([0, .017, 0]), us, vs, (0, -1, 0), LN, hem=False, hole=(u0, u1, v0, v1)); rr = round_rect(.018, .055, .007, 2); P = lambda x, z, d=.030: v3([x, y_(x, z) - d, z])
        for z in (a + .085, 1.165, 1.755, b - .085): sweep([P(q * W(z) * .90, z) for q in span(-1, 1, 8)], rr, LN, out=(0, 1, 0))
        for k in both(): sweep([P(W(z) * .90, z, .034) for z in span(a + .06, b - .06, 5)], rr, LN, out=(0, 1, 0)); sweep([P(hx + .055, z, .034) for z in span(1.165, 1.755, 3)], rr, LN, out=(0, 1, 0)); box((.040, .020, .11), P(W(a) * .70, a + .03, .040), M('part', '#5c5148'), r=.004)
        for k in both():                                                 # rubber catches, a bead along the edge
            z = b - .12; x = W(z) - .045; box((.040, .016, .090), (x, y_(x, z) + .008, z), M('rubber', '#1f2122'), r=.005, seg=2); cyl(.012, .046, (x, y_(x, z) + .019, z + .020), CR, 'x', seg=8)
        for k in both():
            for x0, w_, m, e in ((.335, .030, ORANGE, .0), (.420, .024, YOLK, .06), (.490, .018, TOOTH, .12)):
                X = lambda t: x0 + .050 * sin(t * 4.6 + e * 9) + .03 * t; ww = lambda t: w_ * (1 - t) ** .6 + .003; za, zb = b - .02, a + .16 + e; skin(lambda u, v: (lambda x, z: [x, y_(x, z) + .0068, z])(X(u) + (2 * v - 1) * ww(u), lerp(za, zb, u)), 14, 1, (0, 1, 0), M('matte', m))
        box((.055, .040, .022), P(0, b - .045, .045), M('metal', STEEL), r=.004); tube([P(-.014, b - .045, .060), P(-.014, b - .045, .090), P(.014, b - .045, .090), P(.014, b - .045, .060)], .004, M('metal', STEEL), seg=6, res=2)


def bed_(s, y0, z0, z1, w, top, ZT, CR, K, KP, FR):
    """the short bed: outer skins over the wheels, inner walls beside the springs, a ribbed floor, a cage of tubes over it"""
    GAL = M('part', '#8f948f'); nr = 6; us = sorted({0, 1, *[clamp((i + q) / nr) for i in range(nr) for q in (.10, .18, .82, .90)]}); ribs = lambda u: (lambda q: smooth(.10, .18, q) * (1 - smooth(.82, .90, q)))((u * nr) % 1); Yt = lambda z: s.ft(z); zf = -.548
    skin(lambda u, v: [(1 - 2 * u) * w, y0 - .013 + .013 * ribs(u), lerp(z0, z1, v)], us, 5, (0, 1, 0), GAL); skin(lambda u, v: [(1 - 2 * u) * w, y0 - .034, lerp(z0, z1, v)], 1, 1, (0, -1, 0), KP)
    for z in (z0 + .06, -1.7, -1.1, z1 - .07): box((2 * w, .060, .060), (0, y0 - .062, z), KP, r=.006)
    with half():
        # the outer skin, its shoulder rolled inwards to the rail
        zs = s.cols(ZT, zf, .16); L = s.lines; vs = [0, .10, .30, .50, .64, .70, .76, .82, .85, .89, .93, .97, 1]; e_ = lambda z, a: (lambda t: (s.hw(z, s.belt) - .050 * (1 - cos(t)), s.belt - .050 + .050 * sin(t)))(a * PI / 2)
        def out_(u, v):
            z = lerp(zf, ZT, u); yb = min(s.under(z), 2.13)
            if v > .82: x, y = e_(z, (v - .82) / .18); return [x, y, z]
            y = lerp(yb, s.belt - .050, v / .82); return [s.hw(z, y), y, z]
        sheet(out_, [(zf - z) / (zf - ZT) for z in reversed(zs)], vs, lambda p: (.9, .4, 0), M('paint', '#ffffff', 'bedL'), deep=.016, back=None)
        xt = lambda z: s.hw(z, s.belt) - .050; skin(lambda u, v: (lambda z: [lerp(xt(z) + .001, w - .004, v), s.belt - .001 + .004 * sin(v * PI), z])(lerp(zf, ZT, u)), 6, 2, (0, 1, 0), PAINT(.96))
        sheet(lambda u, v: [w, lerp(y0 - .02, s.belt, v), lerp(z1 + .004, ZT, u)], [0, .01, .5, .99, 1], [0, .02, .30, .34, .38, .7, .98, 1], (-1, 0, 0), PAINT(.86), deep=.006, r=.003)
        for z in (-.95, -1.95): ring(.024, .0045, (w - .010, y0 + .30, z), CR, 'x', seg=10, n=3); box((.006, .05, .05), (w - .003, y0 + .30, z), KP, r=.001)
        # front side of the bed and its lower edge behind the cab
        sheet(lambda u, v: (lambda y: [lerp(w, s.hw(zf, min(y, s.belt - .05)) - .004, u), y, zf + .002])(lerp(s.sill + .01, s.belt - .004, v)), 3, 3, (0, 0, 1), PAINT(.9), deep=.010); sweep([(s.hw(z, s.sill) - .030, s.clear + .040, z) for z in (zf, -.70, -.80)], round_rect(.062, .078, .016, 2), PAINT(.9))
    sheet(lambda u, v: [(1 - 2 * u) * w, lerp(y0 - .03, s.belt, v), z1 + .010], [0, .01, .5, .99, 1], [0, .02, .98, 1], (0, 0, -1), PAINT(.86), deep=.012); skin(lambda u, v: [(1 - 2 * u) * w, lerp(y0 - .03, s.belt, v), z1 + .030], 2, 2, (0, 0, 1), PAINT(.8)); skin(lambda u, v: [(1 - 2 * u) * w, s.belt + .0005, lerp(z1 + .008, z1 + .032, v)], 1, 1, (0, 1, 0), PAINT(.9))
    # the cage: a hoop behind the cab, legs back to the corners, a cross; a mast lamp on each side
    yh = s.H + .02; zh = z1 - .080; R_ = .030; [tube([(0, yh, zh), (.40, yh, zh), (.53, yh - .035, zh), (.565, yh - .16, zh), (.565, 2.2, zh), (.565, y0, zh)], R_, FR, seg=9, res=3) for _ in both()]
    with half():
        tube([(.500, yh - .050, zh - .02), (.520, yh - .16, zh - .24), (.560, 2.20, -1.98), (.565, y0 + .36, -2.10), (.565, y0, -2.14)], R_, FR, seg=9, res=2); [lathe([(.060, 0), (.060, .008), (.034, .014), (.032, .03)], (.550, y0 + .001, z), KP, seg=12) for z in (zh, -2.14)]; rod((.545, 2.26, zh - .02), (.548, 2.33, -1.78), .020, FR, 7)
        spots_([(.40, yh + .110, zh + .02, .086)], '#c3c3bb'); rod((.40, yh + .02, zh), (.40, yh + .05, zh), .012, KP, 6)
    rod((-.55, 2.22, zh), (.52, yh - .06, zh), .021, FR, 7); rod((-.540, 2.40, -1.68), (.540, 2.40, -1.68), .021, FR, 7)
    # it breathes over the cab: two bright stacks, the right one is the part that comes off
    x, y, z = s.S['exhaust']['at'];
    for k in (1, -1): lathe([(.050, y0 - .01), (.050, 2.275), (.056, 2.280), (.056, 2.305), (.040, 2.310)], (k * abs(x), 0, z), M('metal', '#9a8a78'), seg=14); lathe([(.075, y0 + .001), (.075, y0 + .010), (.052, y0 + .014)], (k * abs(x), 0, z), KP, seg=12)
    lathe([(.044, 2.30), (.044, 2.96), (.052, 3.02), (.060, 3.06), (.056, 3.06), (.048, 3.02), (.001, 2.90)], (abs(x), 0, z), CR, seg=16, smooth_=50); lathe([(.060, 2.40), (.060, 2.88)], (abs(x), 0, z), M('metal', '#b9b5aa'), seg=16); [slit((abs(x) + .0605 * sin(a), 2.46 + i * .055, z + .0605 * cos(a)), (sin(a), 0, cos(a)), .030, .012, DARK_S()) for a in span(0, TAU, 9)[:-1] for i in range(8)]


def DARK_S(): return M('matte', '#141617')


def tail_(s, ZT, y0, w, top, CR, K):
    """the ends of the wings beside the gate with three round glasses each, the gate with the name in big letters"""
    with half():
        lo = lambda x: s.under(ZT + .004) ; sheet(lambda u, v: (lambda y: [lerp(w + .004, s.hw(ZT, min(y, s.belt - .05)) - .006, u), y, ZT - .002 - .014 * sin(u * PI) ** .5])(lerp(lo(0), s.belt - .006, v)), [0, .06, .2, .5, .8, .94, 1], 4, (0, 0, -1), M('paint', '#ffffff', 'tail'), deep=.012, back=M('matte', PRIMER))
        for y, col, n_, dead in ((2.195, '#ff3b26', 'tail', '#7c211b'), (2.085, '#ff7a5a', 'stop', '#8a2a20'), (1.975, '#e08a2a', None, None)):
            x = .770; lathe([(.050, -.012), (.052, .006), (.046, .012), (.040, .006)], (x, y, ZT - .016), CR, '-z', seg=18, smooth_=50); lathe([(.041, .004), (.028, .016), (.001, .021)], (x, y, ZT - .016), M('plastic', dead or col), '-z', seg=16, smooth_=60)
            if n_: lathe([(.040, .0055), (.028, .0175), (.001, .0225)], (x, y, ZT - .016), M('glow', col, 'glow:' + n_), '-z', seg=14)
    plate_('GULP 1', (0, 1.590, ZT - .020), .32); box((.34, .10, .010), (0, 1.590, ZT - .012), K, r=.002); box((.05, .06, .30), (0, 1.590, ZT + .13), K, r=.004)
    X, Y, Zt = s.S['trunk']['at']; Wt, HH, _ = s.S['trunk']['size']
    with at('trunk'):
        a, e = Y - HH / 2 + .008, Y + HH / 2 + .020; fl_ = lambda u, v: smooth(Wt / 2 - .050, Wt / 2 - .080, abs((2 * u - 1) * Wt / 2)) * smooth(.10, .17, v) * smooth(.10, .17, 1 - v)
        sheet(lambda u, v: [(2 * u - 1) * (Wt / 2 - .008), lerp(a, e, v), Zt - .026 + .014 * fl_(u, v)], [0, .006, .035, .045, .055, .068, .3, .5, .7, .932, .945, .955, .965, .994, 1], [0, .02, .10, .13, .17, .5, .83, .87, .90, .98, 1], (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.018); skin(lambda u, v: [(1 - 2 * u) * (Wt / 2 - .012), lerp(a + .004, e - .004, v), Zt - .006], 2, 2, (0, 0, 1), M('part', '#8f948f'))
        letters('GULPER', .260, .050, (0, (a + e) / 2 - .004, Zt - .0125), M('matte', TOOTH), .009, (0, 0, -1), gap=.044, wide=.72); letters('GULPER', .260, .066, (0, (a + e) / 2 - .012, Zt - .0125), M('matte', MAW), .0040, (0, 0, -1), gap=.028, wide=.70)
        for k in both(): pad((.070, .034, .020), (k * (Wt / 2 - .10), e - .045, Zt - .030), CR, r=.4, n=1); cyl(.016, .09, (k * .45, a + .004, Zt - .026), M('part', '#2b2d2e'), 'x', seg=8)


def frame_(s, FR, KP, ST, AL, CR):
    """the frame of tubes the body stands on, the gearbox that hands the work to both axles, the towers of the springs, tank and battery box, the hook"""
    RT = .034; top_ = lambda x, y, z: v3([x, y, z])
    with half():
        tube([(.41, 1.470, -2.26), (.41, 1.470, -.9), (.41, 1.470, .9), (.41, 1.470, 2.22)], RT, FR, seg=9, res=1, smooth_=False); tube([(.41, 1.450, -1.26), (.38, 1.12, -.78), (.38, 1.10, -.70), (.38, 1.10, .70), (.38, 1.12, .78), (.41, 1.450, 1.26)], RT, FR, seg=9, res=1, smooth_=False)
        for z in (-.70, 0, .70): rod((.41, 1.47, z), (.38, 1.10, z), .022, FR, 7)
        for a, e in ((-.70, -.35), (.70, .35), (0, -.35), (0, .35)): rod((.38, 1.10, a), (.41, 1.47, e), .019, FR, 7)
        for az in (AX, -AX):                                             # the towers
            tube([(.41, 1.470, az - .46), (.60, 1.72, az - .36), (.690, 1.945, az - .30), (.700, 1.985, az - .22), (.700, 1.985, az + .22), (.690, 1.945, az + .30), (.60, 1.72, az + .36), (.41, 1.470, az + .46)], .026, FR, seg=8, res=1, smooth_=False); rod((.44, 1.49, az), (.700, 1.985, az), .020, FR, 7)
            for q in (-.21, .21): box((.050, .064, .034), (.715, 1.965, az + q), KP, r=.004)
        for z, x in ((.74, .90), (-.28, .90), (-.66, .88)): rod((.41, 1.470, z), (x, 1.475, z), .024, FR, 7)
        for z in (.55, -.55): box((.060, .070, .070), (.36, 1.10, z), KP, r=.004)          # where the long arms of the axles are bolted on
        for z in (.55, -.55): box((.050, .070, .060), (.30, 1.44, z), KP, r=.004)
    for z in (-2.20, -1.26, 1.26, 2.18): rod((-.41, 1.47, z), (.41, 1.47, z), .026, FR, 8)
    for z in (-.70, 0, .70): rod((-.38, 1.10, z), (.38, 1.10, z), .024, FR, 8)
    rod((-.41, 1.47, -1.26), (.41, 1.47, -2.20), .020, FR, 7)
    # the transfer box, a shaft from above, a plate under it
    pad((.30, .28, .26), (0, 1.18, 0), AL, r=.22, n=2); [lathe([(.080, 0), (.080, .02), (.050, .03), (.046, .07)], (0, 1.12, k * .12), KP, 'z' if k > 0 else '-z', seg=14) for k in (1, -1)]; [nut((.075 * cos(a), 1.12 + .066 * sin(a), k * .142), (0, 0, k), .008, ST) for k in (1, -1) for a in span(0, TAU, 6)[:-1]]; [box((.32, .012, .016), (0, 1.18 + q, 0), AL, r=.002) for q in (-.06, 0, .06)]; tube([(0, 1.30, .06), (0, 1.40, .26), (0, 1.52, .44)], .038, KP, seg=9, res=1, smooth_=False); box((.62, .010, .60), (0, 1.036, 0), AL, r=.003); [rod((k * .30, 1.040, q), (k * .36, 1.10, q), .012, KP, 6) for k in (1, -1) for q in (-.24, .24)]
    # left a round tank of bright metal, right the box for the battery
    TK = M('metal', '#c9cac4'); ty, tz, tx, L = 1.215, -.46, .830, .270; lathe([(.001, -L - .016), (.12, -L - .012), (.180, -L + .012), (.196, -L + .045), (.196, L - .045), (.180, L - .012), (.12, L + .012), (.001, L + .016)], (tx, ty, tz), TK, 'z', seg=26, smooth_=50)
    for z in (tz - .16, tz + .16): ring(.198, .007, (tx, ty, z), KP, 'z', seg=26, n=4); rod((.41, 1.47, z), (tx - .06, ty + .185, z), .016, KP, 6); rod((.38, 1.10, z), (tx - .185, ty - .05, z), .016, KP, 6)
    f = v3(s.c['fillers']['fuel']['at']); n = unit(v3(s.c['fillers']['fuel']['n'])); p = f - n * .060; ax_ = v3([-n[1], n[0], 0]); tube([p, f - n * .012], .050, AL, seg=14, res=1, smooth_=False); tube([p - n * .008, p + n * .004], .070, KP, seg=16, res=1, smooth_=False)
    bx, by, bz = s.S['battery']['at']; box((.50, .014, .30), (bx, by - .135, bz), KP, r=.003); [box((.50, .05, .012), (bx, by - .11, bz + k * .146), KP, r=.002) for k in (1, -1)]; [box((.012, .05, .30), (bx + k * .246, by - .11, bz), KP, r=.002) for k in (1, -1)]; [rod((-.41, 1.47, bz + k * .13), (bx + .235, by - .10, bz + k * .13), .014, KP, 6) for k in (1, -1)]; [rod((bx - .235, by - .11, bz + k * .13), (bx - .10, 1.47, bz + k * .13), .010, KP, 6) for k in (1, -1)]
    # the hook, low enough for any trailer, on a drop bar
    zb = -s.c['L'] / 2 - .14; box((.075, .075, .50), (0, 1.38, -2.05), KP, r=.006); box((.075, .92, .060), (0, .955, -2.330), KP, r=.008); [rod((k * .30, 1.45, -2.20), (k * .035, .62, -2.32), .018, FR, 7) for k in (1, -1)]; box((.075, .040, .17), (0, .505, zb + .080), KP, r=.005); [nut((.040, y, -2.33), (1, 0, 0), .013, ST) for y in (.60, .72, 1.34)]


def steps_(s, FR, AL, ST, KP):
    """ladders of chequered metal: under both doors, before the bonnet, behind the bed. People stand on them, nothing else feels them (walk in cardata.js)"""
    def tread(x0, x1, y, z0, z1):
        m = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; tube([(lerp(x0, x1, .5) + a, y - .012, lerp(z0, z1, .5) + b) for a, b in round_rect(x1 - x0, z1 - z0, .04, 2)], .013, FR, seg=7, res=1, closed=True, smooth_=False); sheet(lambda u, v: [lerp(x0 + .010, x1 - .010, v), y, lerp(z0 + .010, z1 - .010, u)], [0, .02, .98, 1], [0, .02, .98, 1], (0, 1, 0), AL, r=.003, deep=.010, back=KP); nx_, nz = max(2, round((x1 - x0) / .10)), max(2, round((z1 - z0) / .10)); [dot((lerp(x0, x1, (i + .5) / nx_), y, lerp(z0, z1, (j + .5 + .25 * (i % 2 * 2 - 1)) / nz)), (0, 1, 0), .013, ST, .30, 4) for i in range(nx_) for j in range(nz)]
    with half():
        tread(.97, 1.35, .855, -.02, .46); tread(1.30, 1.54, .435, .0, .44)
        for z in (.0, .44): tube([(.90, 1.475, z), (.985, 1.20, z), (.990, .845, z)], .014, FR, seg=7, res=1, smooth_=False); rod((1.335, .845, z), (.93, 1.46, z), .011, FR, 6); tube([(1.335, .845, z), (1.35, .62, z), (1.36, .425, z)], .012, FR, seg=6, res=1, smooth_=False)
    for d, hw, z0, z1 in ((1, .42, 2.36, 2.81), (-1, .53, -2.83, -2.40)):
        tread(-hw, hw, .815, z0, z1); zi, zo = (z0, z1) if d > 0 else (z1, z0); tread(-.27, .27, .415, *sorted((zo - d * .01, zo + d * .20)))
        for k in (1, -1): tube([(k * .41, 1.47, d * 2.20), (k * .41, 1.36, d * 2.30), (k * (hw - .02), .95, zi + d * .02), (k * (hw - .015), .81, zi + d * .02)], .020, FR, seg=8, res=2); rod((k * (hw - .015), .81, zo - d * .02), (k * (hw * .97), 1.02, zi + d * .02), .013, FR, 6); rod((k * .24, .81, zo - d * .01), (k * .25, .41, zo + d * .08), .012, FR, 6)


def legs_(CR, KP, ST, AL):
    """what moves with the wheels, each round its own origin; art/legs.js hangs them in the car. axle: middle between two wheels, its nose to the rear. coil, link, shaft: from y 0 to 1. ram: foot at 0, rod: head at 0, both upright"""
    GD = M('part', '#c98a2a'); BK = M('part', '#26282a')
    with at('axle', 'axle'):
        y = 0; pad((.40, .40, .34), (0, y, 0), BK, r=.75, n=3); lathe([(.001, .200), (.070, .198), (.130, .180), (.165, .150), (.172, .120)], (0, y, 0), GD, 'z', seg=14, smooth_=60); lathe([(.186, .100), (.186, .126), (.160, .134)], (0, y, 0), AL, 'z', seg=16); [nut((.174 * cos(a), .174 * sin(a), .128), (0, 0, 1), .011, ST) for a in span(0, TAU, 8)[:-1]]
        lathe([(.115, .10), (.085, .19), (.062, .23), (.062, .29), (.078, .295), (.078, .315), (.001, .318)], (0, y, 0), BK, '-z', seg=10)
        for k in both(): lathe([(.110, .14), (.086, .22), (.080, .72), (.112, .735), (.112, .775), (.150, .780), (.150, .90), (.118, .92), (.112, 1.180), (.190, 1.195), (.190, 1.218), (.075, 1.222), (.070, 1.232), (.001, 1.232)], (0, y, 0), BK, 'x', seg=9, smooth_=40); lathe([(.152, .800), (.152, .875)], (0, y, 0), GD, 'x', seg=14); [nut((1.214, .160 * cos(a), .160 * sin(a)), (1, 0, 0), .014, ST) for a in span(0, TAU, 8)[:-1]]
        for k in both():
            tube([(.0, .235, 0), (.10, .225, 0), (.62, .110, 0), (.70, .075, 0)], .020, GD, seg=7, res=1, smooth_=False); rod((.30, .185, 0), (.24, .07, 0), .013, GD, 6); rod((.30, .185, 0), (.40, .07, 0), .013, GD, 6)      # a truss over it
            for q in (-.17, .17): box((.090, .024, .080), (.765, .095, q), KP, r=.004); rod((.765, .095, q), (.70, .02, q * .45), .020, KP, 7); cyl(.011, .090, (.765, .118, q), ST, 'x', seg=6)
            box((.050, .070, .110), (.56, -.060, -.105), KP, r=.005); box((.05, .06, .10), (.15, .205, -.060), KP, r=.005)
            cyl(.026, .10, (.800, .0, .215), KP, 'y', seg=10); tube([(.80, .03, .10), (.80, .03, .17), (.80, .03, .22)], .022, KP, seg=7, res=1, smooth_=False)
        rod((-.80, 0, .245), (.80, 0, .245), .021, AL, 8); cyl(.042, .52, (.18, .075, .235), KP, 'x', seg=7); rod((-.60, .075, .235), (.44, .075, .235), .016, CR, 8); [cyl(.047, .022, (.18 + q, .075, .235), GD, 'x', seg=8) for q in (-.26, .26)]; [rod((.18 + q, .075, .235), (.18 + q, .02, .10), .016, KP, 6) for q in (-.20, .20)]; rod((-.60, .075, .235), (-.62, .0, .245), .016, KP, 6)      # it steers with a ram
    with at('coil', 'coil'): n = 7; tn = 8; _tube([(.066 * cos(i / tn * TAU), clamp(.012 + (i / (n * tn)) * .976, .012 + .010 * min(1, i / tn), .988), .066 * sin(i / tn * TAU)) for i in range(n * tn + 1)], .0130, M('plastic', YOLK), seg=4, res=1)
    with at('ram', 'ram'): lathe([(.001, -.01), (.022, -.01), (.040, .03), (.040, .47), (.034, .49), (.018, .495)], (0, 0, 0), M('metal', '#9a9c98'), seg=9, smooth_=40); lathe([(.078, .030), (.080, .042), (.040, .046)], (0, 0, 0), KP, seg=9); cyl(.028, .040, (0, -.012, 0), KP, 'x', seg=7); lathe([(.001, .20), (.024, .205), (.024, .42), (.001, .425)], (0, 0, .100), M('metal', '#c3a24a'), seg=7); [box((.030, .014, .075), (0, q, .060), KP, r=.002) for q in (.25, .38)]
    with at('rod', 'rod'): lathe([(.001, .0), (.0165, -.0), (.0165, -.62), (.001, -.622)][::-1], (0, 0, 0), CR, seg=7); lathe([(.040, -.050), (.080, -.044), (.080, -.032), (.030, -.026)], (0, 0, 0), KP, seg=9); cyl(.028, .040, (0, .008, 0), KP, 'x', seg=7)
    with at('link', 'link'): tube([(0, 0, 0), (0, .06, 0), (0, .94, 0), (0, 1, 0)], .027, M('plastic', ORANGE), seg=7, res=1, smooth_=False, radii=[.55, 1, 1, .55]); [cyl(.034, .046, (0, q, 0), KP, 'x', seg=7) for q in (0, 1)]
    with at('shaft', 'shaft'): lathe([(.001, .0), (.030, .0), (.030, .10), (.044, .13), (.044, .52), (.036, .54), (.036, .87), (.030, .90), (.030, 1.0), (.001, 1.0)], (0, 0, 0), M('metal', '#8d8f8b'), seg=9, smooth_=40); [box((.095, .055, .038), (0, q, 0), KP, r=.006) for q in (.05, .95)]; [box((.038, .055, .095), (0, q, 0), KP, r=.006) for q in (.075, .925)]


def bumpers_(s, CR, KP):
    """a short bright bar between the front wheels, the same behind"""
    for sl, hw in (('bumperF', .60), ('bumperB', .60)):
        x, y, z = s.S[sl]['at']; d = 1 if z > 0 else -1; hh = .068; sec = [(-.020, -hh), (.012, -hh), (.034, -hh * .72), (.040, -hh * .25), (.032, 0), (.040, hh * .25), (.034, hh * .72), (.012, hh), (-.020, hh)]; q_ = lambda t: -.085 * smooth(.55, 1, abs(t)) ** 1.4
        with at(sl, 'bar'):
            sweep([(t * hw, y, z + d * q_(t)) for t in (-1, -.97, -.90, -.80, -.68, -.5, 0, .5, .68, .80, .90, .97, 1)], sec, CR, out=(0, 0, d), sharp=30)
            for k in (1, -1): pad((.060, .180, .066), (k * .26, y + .004, z + d * .036), CR, r=.5, n=2); box((.050, .080, .13), (k * .36, y - .01, z - d * .075), KP, r=.005)


def cabin_(s, back):
    """bare and loud: black crackle paint and orange tubes, rows of switches with red covers, a handle that kills it all, rubber on the floor, quilted hide only where one leans"""
    W0 = C_.dashboard; C_.dashboard = lambda *a, **k: None; cabin(s, back=back, carpet='#26221f', vents=False, shelf=False, mat=False); C_.dashboard = W0
    CR = M('metal', CHROME); DK = M('plastic', '#17191a'); BK = M('part', '#2c2f31'); LE = M('leather', '#26221f'); FR = M('plastic', ORANGE); yd = s.belt; zc = s.zc; IV = M('matte', TOOTH); AL = M('metal', '#b9b8b0'); SEW = M('plastic', ORANGE); RB = M('rubber', '#1b1d1e')
    TOP = [(.03, s.ft(zc) - .034 - yd), (-.030, -.052), (-.080, -.022), (-.140, -.008), (-.180, -.010), (-.200, -.022), (-.206, -.040), (-.198, -.052)]; LOW = [(-.198, -.052), (-.190, -.058), (-.188, -.070), (-.188, -.110), (-.188, -.150), (-.188, -.200), (-.190, -.232), (-.198, -.240), (-.192, -.252), (-.12, -.262), (-.05, -.268)]
    ym = yd - .128; rx = -.100; b = Board(s, TOP, LOW, LE, BK, yd, holes=[(rx, ym, .197, .069)], parts=[(0, 1, LE), (1, 10, BK)], steps=16); on = b.on; f = b.fT
    radio_slot(rx, ym, min(on(rx + p * .1, ym + q * .036)[2] for p in (-1, 0, 1) for q in (-1, 0, 1)) - .001, bezel=CR)
    for y in (yd - .066, yd - .226): b.seam(y, [(-.002, -.0042), (.0034, 0), (-.002, .0042)], FR, .0006)
    sweep([v3(f(x, 4.55)) + v3([0, .0006, -.0006]) for x in b.XS[1:-1:2]], [(-.001, -.0015), (.0013, 0), (-.001, .0015)], SEW, out=(0, .7, -.7)); [slit(v3(f(i * .070, 1.8)), (0, .8, -.5), .040, .010) for i in range(-6, 3)]
    # switches: a row of six under the radio, a panel of eight before the passenger's knees, lamps over them, a name plate under each
    for i in range(5): x = .000 - i * .050; b.toggle(x, ym - .066, i % 2 == 0, guard=i in (1,)); slit(on(x, ym - .091), (0, 0, -1), .028, .007, IV)
    px, pw = -.420, .300; b.lid(px, ym - .010, pw, .150, AL, up=.004, crown=.0); [dot(on(px + k * (pw / 2 - .012), ym - .010 + q * .062, .0052), (0, 0, -1), .0048, CR, .5, 6) for k in (1, -1) for q in (1, -1)]
    for j in range(2):
        for i in range(5): x = px + (i - 2) * .054; y = ym + .022 - j * .070; b.toggle(x, y, (i + j) % 3 != 0, guard=(i, j) in ((0, 0), (3, 1))); slit(on(x, y - .025, .0045), (0, 0, -1), .030, .007, M('matte', '#1b1d1e')); b.lamp(x, y + .024, ('#c8402a', '#d99a2a', '#4f8a4a', '#3f6f9a', '#d99a2a')[i], .0050) if j == 0 else None
    # the handle that stops everything: a red mushroom on a yellow plate
    p = on(-.235, ym + .008); slit(on(-.235, ym + .004), (0, 0, -1), .062, .110, M('matte', YOLK)); lathe([(.001, .036), (.018, .034), (.024, .026), (.022, .018), (.009, .014), (.009, 0)], p + v3([0, .006, 0]), M('plastic', '#b3261c'), '-z', seg=14, smooth_=60); letters('KILL', .014, .0032, (0, 0, 0), M('matte', '#17191a'), .0006, (0, 0, -1), gap=.003, put=lambda x, y: on(-.235 - x, ym - .036 + y, .0012))
    # two big dials of its own on the top: pressure of the blower, volts; a bow in front of them
    for k, (x, c_) in enumerate(((-.050, '#c8402a'), (-.165, '#4f8a4a'))):
        q = v3(f(x, 3.2)) + v3([0, .040, -.010]); lathe([(.036, -.050), (.040, -.010), (.043, .004), (.040, .010), (.036, .006)], q, BK, '-z', rot=(0, 0, 0), seg=18); skin(lambda u, v: [q[0] + .037 * v * cos(u * TAU), q[1] + .037 * v * sin(u * TAU), q[2] - .004], 18, [.001, 1], (0, 0, -1), M('matte', '#ece4cf')); [slit(q + v3([.030 * cos(a), .030 * sin(a), -.0050]), (0, 0, -1), .0022, .008, M('matte', c_ if i > 6 else '#17191a'), ax=(-sin(a), cos(a), 0)) for i, a in enumerate(span(-.7, PI + .7, 10))]; rod(q + v3([0, 0, -.006]), q + v3([.022 * (1 - 2 * k), .016, -.006]), .0016, M('plastic', '#b3261c'), 4); lathe([(.006, .010), (.001, .011)], q, DK, '-z', seg=8); box((.024, .030, .030), q + v3([0, -.044, .016]), BK, r=.003)
    C_.binnacle(s, '#241d19', chrome=False, kind='part'); hood_back(s, '#141210')
    # a tube across for the passenger to hold on to, with padding
    y = yd - .036; tube([on(-.300, y - .02, -.004), on(-.300, y - .012, .050), on(-.330, y - .010, .062), on(-.510, y - .010, .062), on(-.540, y - .012, .050), on(-.540, y - .02, -.004)], .0125, FR, seg=8, res=2); cyl(.020, .15, on(-.420, y - .010, .062), RB, 'x', seg=10); [ring(.0205, .0022, on(-.420 + q, y - .010, .062), RB, 'x', seg=10, n=3) for q in (-.05, -.025, 0, .025, .05)]
    # rubber over the whole floor with a raised pattern, a plate of chequered metal at the feet
    fl = s.floor; zf = zc - .165
    with half():
        w1 = s.hw(0, fl) - .05; n = 11; us = sorted({0, 1, *[clamp((i + q) / n) for i in range(n) for q in (.10, .20, .80, .90)]}); sheet(lambda u, v: [lerp(.150, w1, u), fl + .011 + .005 * (.15 < (u * n) % 1 < .85), lerp(back + .04, zf - .02, v)], us, [0, .02, .98, 1], (0, 1, 0), RB, r=.004, deep=.004)
        sheet(lambda u, v: [lerp(.170, w1 - .03, u), fl + .020 + .0 * v, lerp(zf - .30, zf - .03, v)], [0, .03, .97, 1], [0, .04, .96, 1], (0, 1, 0), AL, r=.003, deep=.004); [box((.026, .0022, .006), (lerp(.20, w1 - .06, (i + .5) / 6), fl + .0208, zf - .275 + j * .045), AL, (0, 40 if (i + j) % 2 else -40, 0), r=0) for i in range(6) for j in range(6)]
        d = s.doors['L'][0]; sheet(lambda u, v: [s.hw(lerp(d['z0'] + .05, d['z1'] - .05, v), s.sill) - .020 - .050 * u, s.sill + .008, lerp(d['z0'] + .05, d['z1'] - .05, v)], 1, 4, (0, 1, 0), AL, r=.002, deep=.006)
    # tubes inside as well: a hoop behind the seats, one along each edge of the roof, one down each post, padding where a head may hit
    R_ = .021; zh = back + .085; yr = s.H - .078
    with half():
        xw = lambda y, z, o=.052: (s.up(z, y) if y > s.belt else s.hw(z, y)) - o; tube([(0, yr, zh), (.40, yr, zh), (xw(yr - .05, zh), yr - .055, zh), (xw(yr - .16, zh), yr - .16, zh), (.835, s.belt - .02, zh), (.835, fl + .01, zh)], R_, FR, seg=8, res=2); za = s.zw - .075; tube([(xw(yr - .06, zh), yr - .06, zh + .01), (xw(yr - .05, 0) - .004, yr - .048, 0), (xw(yr - .05, za - .06) - .004, yr - .052, za - .06)], R_, FR, seg=8, res=2)
        cyl(.034, .34, (xw(yr - .05, .02) - .004, yr - .050, .06), RB, 'z', seg=12); lathe([(.045, 0), (.045, .008), (.024, .012)], (.835, fl + .010, zh), BK, seg=10)
    rod((-.80, 2.10, zh), (.80, 2.10, zh), R_, FR, 8)
    # quilted pads on the wall behind, a fire bottle between the seats, the box with fuses, a jumble of wires tied to the tube
    zb = back + .0185
    with half(): diamonds(lambda u, v: [lerp(.80, .12, u), lerp(fl + .10, 2.07, v), zb], 3, 2, (0, 0, 1), LE, .018)
    ex, ey, ez = .0, fl + .055, zh - .010; RD = M('plastic', '#a5281f'); lathe([(.001, 0), (.040, .002), (.047, .012), (.048, .28), (.040, .312), (.016, .328), (.014, .344)], (ex, ey, ez), RD, seg=14, smooth_=60); lathe([(.018, .340), (.018, .358), (.008, .364)], (ex, ey, ez), M('metal', '#a08a4a'), seg=10); box((.012, .010, .080), (ex, ey + .372, ez + .028), DK, (-14, 0, 0), r=.002); tube([(ex, ey + .352, ez), (ex + .030, ey + .356, ez + .004), (ex + .056, ey + .32, ez + .006), (ex + .058, ey + .14, ez + .004)], .0055, RB, seg=6, res=2); [ring(.0495, .0045, (ex, ey + q, ez), CR, seg=14, n=3) for q in (.07, .24)]; [box((.030, .024, .034), (ex, ey + q, ez - .062), CR, r=.003) for q in (.07, .24)]; skin(lambda u, v: [ex + .0487 * sin((u - .5) * 1.7), ey + .115 + v * .085, ez + .0487 * cos((u - .5) * 1.7)], 5, 1, (0, 0, 1), IV); box((.10, .012, .12), (ex, ey - .012, ez), BK, r=.003)
    tube([(-.30, 2.105, zh + .028), (-.10, 2.092, zh + .030), (.10, 2.100, zh + .030), (.30, 2.094, zh + .028)], .0065, RB, seg=6, res=2); [ring(.030, .0030, (x, 2.100, zh + .008), M('plastic', '#d9d3bd'), 'x', seg=10, n=3) for x in (-.24, 0, .24)]
    # a tooth on a string hangs at the windscreen
    lo_, hi_, d_ = edges(s, 'windscreen'); t0 = v3(hi_(-.42)) + v3([0, -.050, -.060]); rod(t0, t0 - v3([0, .10, 0]), .0014, M('cord', '#8a5a34'), 4); lathe([(.001, 0), (.012, .004), (.013, .014), (.008, .036), (.001, .056)], t0 - v3([0, .10, 0]), M('plastic', TOOTH), rot=(180, 0, 0), seg=9, smooth_=70)


def seats_(s):
    """a shell of one piece with high cheeks, black hide with a ribbed middle in orange cloth, a harness of four red straps with a round lock on the cushion"""
    x0, y0, z0 = s.S['seatL']['at']; B = y0 - .46; LE, OC = M('leather', '#28241f'), M('cloth', '#c9641e'); WE = M('plastic', '#d8cfb4'); CR = M('metal', CHROME); KP = M('part', '#2b2d2e'); SH = M('plastic', '#1f7f7a'); RED_ = M('cloth', '#a3261d'); W = .455
    with at('seatL'):
        a = Pillow(tilt((x0, B + .200, z0 - .108), 13), W, .660, [(0, .040), (.14, .060), (.30, .044), (.48, .036), (.66, .040)], LE, r=.105, r0=.035, taper=.030, roll=.034, bulge=.010, base=-.045, zones=[(-1, -.60, LE), (-.60, .60, OC), (.60, 1, LE)], seams=[(lambda q: .470, .011, .0065)], pleats=(5, .54, lambda q: .06, lambda q: .455, .010), welt=WE, rows=9, wing=(.050, .58))
        c = Pillow(lie((x0, B + .172, z0 - .150), 7), W, .440, [(0, .030), (.10, .038), (.28, .050), (.37, .052), (.440, .026)], LE, r=.065, r0=.035, roll=.032, front=.055, bulge=.012, base=-.060, zones=[(-1, -.60, LE), (-.60, .60, OC), (.60, 1, LE)], seams=[(lambda q: .345, .010, .0065)], pleats=(5, .54, lambda q: .05, lambda q: .335, .010), welt=WE, rows=8, wing=(.030, .60), welt2=False)
        # the shell: one bent sheet from the knees up to the shoulders, painted like the truck
        sec = [(.215, .098), (.120, .092), (-.060, .108), (-.130, .150), (-.170, .230), (-.215, .420), (-.262, .620), (-.300, .800)]; ww = [.225, .235, .240, .240, .242, .246, .238, .200]; up_ = [.030, .060, .085, .080, .070, .075, .060, .030]
        def shell_(u, v):
            t = v * (len(sec) - 1); ii = range(len(sec)); z = float(np.interp(t, ii, [p[0] for p in sec])); y = float(np.interp(t, ii, [p[1] for p in sec])); q = 2 * u - 1; w_ = float(np.interp(t, ii, ww)); h_ = float(np.interp(t, ii, up_)); r_ = max(0, abs(q) - .80) / .20; k_ = smooth(2.0, 4.2, t); lift = h_ * r_ ** 1.6; return v3([x0 + math.copysign(w_ * (min(abs(q), .80) / .80 + .08 * r_), q), B + y + lift * (1 - k_), z0 + z + lift * k_])
        sheet(shell_, [0, .03, .07, .10, .3, .5, .7, .90, .93, .97, 1], [0, .04, .14, .28, .36, .43, .5, .57, .71, .86, .97, 1], lambda p: (0, -1, -.6), SH, r=.004, deep=.009, back=LE)
        [slit(v3(a.put(k * .085, .580, .046)), (0, .2, 1), .060, .022, M('matte', '#141210')) for k in (1, -1)]
        T0 = tilt(a.put(0, .640, .004), 10); Pillow(T0, .250, .130, [(0, .022), (.06, .034), (.130, .020)], LE, r=.04, r0=.03, roll=.024, bulge=.008, base=-.034, welt=WE, backm=LE, rows=5)
        # frame, runners, its lever
        for k in (1, -1): box((.030, .070, .360), (x0 + k * .170, B + .040, z0 - .010), KP, r=.004); box((.040, .014, .420), (x0 + k * .170, B + .008, z0), M('metal', STEEL), r=.002); [rod((x0 + k * .170, B + .06, z0 + q), (x0 + k * .150, B + .105, z0 + q), .012, KP, 6) for q in (-.10, .13)]
        rod((x0 - .17, B + .050, z0 + .15), (x0 + .17, B + .050, z0 + .15), .011, KP, 7); tube([(x0 + .10, B + .040, z0 + .15), (x0 + .10, B + .036, z0 + .235), (x0 - .06, B + .036, z0 + .235), (x0 - .06, B + .040, z0 + .15)], .0055, M('metal', STEEL), seg=6, res=1)
        # the harness: over both shoulders and round the hips to a lock
        lk = v3(c.P(0, .120)) + v3([0, .020, .0])
        for k in (1, -1):
            S_ = [v3(a.put(k * .085, .592, .030)), v3(a.put(k * .085, .560, .062)), v3(a.put(k * .082, .44, .060)), v3(a.put(k * .075, .28, .070)), v3(a.put(k * .055, .12, .092)), lk + v3([k * .026, .008, -.012])]; strap(S_, .046, .0035, RED_, (0, .3, 1)); m_ = a.put(k * .0785, .360, .066); box((.058, .034, .010), m_, CR, (-13, 0, 0), r=.003); box((.052, .012, .004), v3(m_) + v3([0, .002, .007]), M('part', '#2b2d2e'), (-13, 0, 0), r=.001)
            pad((.056, .150, .014), v3(a.put(k * .083, .490, .068)), M('cloth', '#1d1f20'), (-13, 0, 0), r=.45, n=2)
            H_ = [v3([x0 + k * .236, B + .185, z0 - .110]), v3([x0 + k * .200, B + .262, z0 - .070]), v3(c.P(k * .55, .120)) + v3([0, .008, 0]), lk + v3([k * .024, -.004, 0])]; strap(H_, .046, .0035, RED_, (0, 1, .2))
        lathe([(.034, 0), (.036, .006), (.034, .016), (.022, .020), (.020, .026), (.001, .027)], lk + v3([0, -.004, 0]), CR, rot=(35, 0, 0), seg=16); box((.034, .006, .010), lk + v3([0, .018, .016]), M('plastic', '#b3261c'), (35, 0, 0), r=.002)


def card_(s, inn):
    """the lining of the doors: a flat sheet of bright metal with a rubber edge, a quilted pad at the elbow, a loop of webbing, a pocket of netting with a spanner in it"""
    d = s.doors['L'][0]; a, e = d['z0'] + .040, d['z1'] - .040; LE, AL, RB = M('leather', '#28241f'), M('metal', '#b4b2a8'), M('rubber', '#1b1d1e'); CR = M('metal', CHROME); OC = M('plastic', ORANGE); s.quiet = True; zA = lambda u: lerp(a, e, u); y0 = s.sill + .030; yt = s.belt - .040
    with at('doorL'):
        L = [0, .03, .25, .5, .75, .97, 1]; sheet(lambda u, v: [inn(zA(u), y := lerp(y0, 1.905, v), .056), y, zA(u)], L, [0, .04, .3, .6, .96, 1], (-1, 0, 0), AL, r=.003, deep=.006); [dot((inn(z, y, .0572), y, z), (-1, 0, 0), .0055, CR, .5, 6) for y in (y0 + .018, 1.888) for z in span(a + .02, e - .02, 5)]
        diamonds(lambda u, v: [inn(zA(u), y := lerp(1.925, 2.140, v), .058), y, zA(u)], 6, 1, (-1, 0, 0), LE, .016); [sweep([(inn(z, y, .058), y, z) for z in span(a, e, 4)], HALF(.0055, .005), OC, out=(-1, 0, 0)) for y in (1.915, 2.150)]
        sheet(lambda u, v: [inn(zA(u), y := lerp(2.160, yt, v), .056 + .010 * sin(v * PI) ** .6), y, zA(u)], [0, .02, .3, .7, .98, 1], [0, .1, .5, .9, 1], (-1, 0, 0), LE, r=.004, deep=.010)
        P = lambda u, v: v3([inn(z := lerp(-.02, .36, u), y := lerp(1.640, 1.800, v), .064 + (.004 + .032 * v ** .7) * (1 - (2 * u - 1) ** 6)), y, z]); net(P, 8, 4, M('cloth', '#d9caa0'), .0021); tube([P(0, 1) + v3([.010, 0, 0]), P(.03, 1), P(.25, 1), P(.75, 1), P(.97, 1), P(1, 1) + v3([.010, 0, 0])], .0045, CR, seg=6, res=1, smooth_=False)
        q0 = v3([inn(.06, 1.70, .082), 1.665, .06]); rod(q0, q0 + v3([0, .19, .16]), .0075, M('metal', '#a5a49c'), 6); ring(.017, .0065, q0 + v3([0, .205, .172]), M('metal', '#a5a49c'), 'x', seg=8, n=4); box((.008, .150, .16), (inn(.24, 1.72, .076), 1.725, .24), M('matte', '#cdbf97'), (0, 0, -5), r=.002)
        strap([v3([inn(z, 1.985 - .035 * (1 - q * q), .082 + .030 * (1 - q * q)), 1.985 - .035 * (1 - q * q), z]) for q in span(-1, 1, 7) for z in (.02 + q * .12,)], .032, .004, M('cloth', '#a3261d'), (-1, 0, 0)); [box((.010, .046, .022), (inn(z, 1.985, .082), 1.985, z), CR, r=.002) for z in (-.105, .145)]
        sz, sy = .560, 1.735; sx = inn(sz, sy, .0590); lathe([(.074, 0), (.074, .007), (.066, .010), (.060, .004)], (sx, sy, sz), OC, rot=(0, 0, 90), seg=20); skin(lambda u, v: [sx - .004, sy + .062 * v * sin(u * TAU), sz + .062 * v * cos(u * TAU)], 16, [.001, 1], (-1, 0, 0), M('cloth', '#1d1f20'))
    pull(s, 'doorL', inn(.470, 2.045, .074), 2.045, .470, CR); s.quiet = False; winder_plate(s, 'doorL', inn, .070, CR)


def light(id):
    """nobody may pay for this truck with pictures a second: when the hidden faces are gone every part is thinned out to so many triangles"""
    O_._shade0()
    if not os.environ.get('ALL'): O_.unseen()
    thin({'shell': 34000, 'seatL': 3600, 'doorL': 3400, 'hood': 2200, 'axle': 1900, 'lampL': 900, 'trunk': 900, 'bumperF': 480, 'bumperB': 480}); O_._write0(id)


if __name__ == '__main__': C_.write = light; run()
