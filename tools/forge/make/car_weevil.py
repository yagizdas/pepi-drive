import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_grub import holed
from car_foreman import noise, mix, rusty, lines
import car as C_
# The Weevil: a small armoured scout car. Every plate is one call of arm(): four corners, a thickness, holes. The turret is modelled where it stands on the roof ('turret', 'turret:swivel', 'turret:arms'); src/art/cars.js takes it apart


# ------------------------------------------------------------------ helpers of this file
def grime(p, n):
    """old army paint: faded on top, dust below, scratches down to the primer"""
    k = .20 * noise(p[0] * 3, p[1] * 2, p[2] * 3) + .34 * (1 - smooth(.50, 1.05, p[1])) + .30 * smooth(.66, .80, noise(p[0] * 9, p[1] * 5, p[2] * 9)); return mix('#ffffff', '#8d7350', clamp(k))
def arm(q, out, holes=(), mat=None, t=.024, inn=None, step=.24, r=.004, off=0., hem=.010):
    """a steel plate. q: corners (left low, right low, right high, left high), any four in a row. out: roughly where its good side looks. holes: (along, up, width, height[, r]) from the middle of its lower edge, in metres; height 0: round, width is the radius. inn: what its inner side is painted with (None: bare back)"""
    a, b, c, d = map(v3, q); o = v3(out); La = (np.linalg.norm(b - a) + np.linalg.norm(c - d)) / 2; Lb = float(np.linalg.norm((c + d) / 2 - (a + b) / 2)); n = unit(np.cross(b - a, d - a)); n = n if n.dot(o) > 0 else -n
    P = lambda s: lambda u, v: tuple(a + (b - a) * (u / La) * (1 - v / Lb) + (d - a) * (v / Lb) * (1 - u / La) + (c - a) * (u / La) * (v / Lb) + n * s); H = []
    for h in holes:
        x, y, w, hh = h[:4]; x += La / 2
        if hh:                                                           # a long slit needs a longer box round it, or the ring of triangles (holed) misses its long edges
            rr = h[4] if len(h) > 4 else .012; e = min(.022, hh * .2); ex = max(.012, w * e / hh - rr * (1 + 2 * e / hh) + .002); H.append(((x - w / 2 - ex, x + w / 2 + ex, y - hh / 2 - e, y + hh / 2 + e), [(x + p, y + z) for p, z in round_rect(w, hh, rr, 2)])); continue
        e = .022; H.append(((x - w - e, x + w + e, y - w - e, y + w + e), [(x + w * cos(i / 28 * TAU), y + w * sin(i / 28 * TAU)) for i in range(28)]))
    A = lines(0, La, step, [v for h, _ in H for v in h[:2]]); B = lines(0, Lb, step, [v for h, _ in H for v in h[2:]])
    holed(P(off), A, B, H, n, mat or PA(), r=r, deep=t if inn else hem, back=None if inn else IRN)
    if inn: holed(P(off - t), A, B, H, -n, inn, r=.002, deep=.004)
    return n, lambda u, v, s=0.: P(off + s)(u + La / 2, v)
def stud(p, n, rad=.013, h=.010, mat=None): p, n = v3(p), unit(v3(n)); rod(p - n * .004, p + n * h, rad, mat or PA(), 7)
def studs(p, q, k, n, **o): p, q = v3(p), v3(q); [stud(p + (q - p) * (i + .5) / k, n, **o) for i in range(k)]
def bead(a, b, rad=.006, mat=None): tube([a, b], rad, mat or PA(), seg=6, res=1, smooth_=False)
def flap(P, n, w, h, y, deg, mat=None):
    """the cover of a slit, propped open: hinged above it. P: the plate, y: of the hinge along the plate"""
    n = unit(v3(n)); a, b = v3(P(-w / 2, y)), v3(P(w / 2, y)); along = unit(b - a); up = unit(v3(P(0, y + .1)) - v3(P(0, y))); c, s = cos(math.radians(deg)), sin(math.radians(deg)); d = (-up) * c + n * s; o = n * .012
    arm((a + o, b + o, b + o + d * h, a + o + d * h), n * c + up * s, t=.016, inn=IRN, mat=mat, r=.003); rod(a + o, b + o, .010, IRN, 8)
    for k in (.16, .84): m = a + (b - a) * k; box((.034, .018, .034), m + n * .008 + up * .014, PA(), r=.003); tube([m + d * h * .72 + o - n * .012, m + n * .012 - up * (h * .55)], .0045, IRN, seg=6, res=1)
def grab(a, b, n, h=.045, rad=.0085, mat=None): a, b, n = v3(a), v3(b), unit(v3(n)); d = unit(b - a) * h * .5; tube([a, a + n * h * .8 + d * .2, a + n * h + d, b + n * h - d, b + n * h * .8 - d * .2, b], rad, mat or IRN, seg=7, res=3); [stud(q, n, .014, .005) for q in (a, b)]
def fold(pts, k, w0, w1, mat, t=.016):
    """a mudguard: a strip of sheet bent along (z, y), from x w0 to w1 on side k, with its outer edge turned down"""
    L = [0]; [L.append(L[-1] + math.dist(p, q)) for p, q in zip(pts, pts[1:])]; us = [l / L[-1] for l in L]
    def f(u, v): i = max(0, min(len(us) - 2, next((j for j, a in enumerate(us) if a > u), len(us)) - 1)); e = (u - us[i]) / (us[i + 1] - us[i]); z, y = lerp(pts[i][0], pts[i + 1][0], e), lerp(pts[i][1], pts[i + 1][1], e); return [k * lerp(w0, w1, v), y, z]
    m = sorted({*us, *[clamp(a + e) for a in us[1:-1] for e in (-.03, .03)]}); sheet(f, m, [0, .5, 1], (0, 1, 0), mat, deep=t, back=M('part', '#40382f')); sweep([(k * w1, y - .012, z) for z, y in pts], [(-.006, -.034), (.004, -.034), (.004, .006), (-.006, .006)], mat, out=(k, 0, 0), sharp=30)


IRN = RAW = INN = None
def PA(): return M('paint', grime)
Xl, Xh, Xs = .74, .90, .68                                                # half width: at the floor, at the waist, at the roof
Yf, Yb, Yr = .44, 1.24, 1.88                                              # floor, waist, roof
TU, EY = (0, 1.88, -.14), .48                                             # the ring, and how high over it the gunner's eyes are (cardata.js: turret, gunner)


@car
def weevil():
    global IRN, RAW, INN
    s = Form('weevil'); c = s.c; IRN = M('part', '#37342d'); RAW = M('part', rusty('#6d675e', '#5b3a28', 4)); INN = M('part', lambda p, n: mix('#d6d2b8', '#8d8468', .55 * noise(p[0] * 6, p[1] * 6, p[2] * 6) + .4 * smooth(.95, .5, p[1]))); STL = M('metal', '#8f887c'); RUB = M('rubber', '#24221e'); CAN = M('matte', lambda p, n: mix('#7a7150', '#5d5438', noise(p[0] * 14, p[1] * 14, p[2] * 14))); WD = M('matte', lambda p, n: mix('#9b7444', '#6d4a28', noise(p[0] * 30, p[1] * 30, p[2] * 5)))
    underside(s, tank=False)
    zF, zB = .96, -.88                                                    # the cabin at the waist

    # ---- floor and lower sides
    skin(lambda u, v: [(1 - 2 * u) * .72, .500, lerp(zB, zF, v)], 3, 5, (0, 1, 0), M('part', '#5d5846')); [box((.10, .005, .014), ((j - 2.5) * .22 + (i % 2) * .05, .502, -.80 + i * .13), M('part', '#7d785f'), rot=(0, 45 if (i + j) % 2 else -45, 0), r=0) for i in range(13) for j in range(6)]
    arm(((-.72, Yf, zB), (.72, Yf, zB), (.72, Yf, zF), (-.72, Yf, zF)), (0, -1, 0), mat=PA())
    d0, d1 = -.22, .66
    with half():
        side = lambda z0, z1, **o: arm(((Xl, Yf, z0), (Xl, Yf, z1), (Xh, Yb, z1), (Xh, Yb, z0)), (1, -.2, 0), inn=INN, **o)
        side(zB, d0 - .004); side(d1 + .004, zF)
        arm(((.58, Yf, zF), (Xl, Yf, zF), (Xh, Yb, zF), (.58, Yb, zF)), (0, 0, 1), inn=INN); arm(((.58, Yf, zB), (Xl, Yf, zB), (Xh, Yb, zB), (.58, Yb, zB)), (0, 0, -1), inn=INN)      # the shoulders behind the wheels
        for a, b in (((Xl - .01, Yf, d0 - .03), (Xh - .012, Yb - .02, d0 - .03)), ((Xl - .01, Yf, d1 + .03), (Xh - .012, Yb - .02, d1 + .03))): sweep([a, b], [(-.030, -.014), (-.022, -.014), (-.022, .014), (-.030, .014)], IRN, out=(1, 0, 0))
        studs((Xl + .004, Yf + .05, zB + .05), (Xh - .006, Yb - .05, zB + .05), 5, (1, -.2, 0)); studs((Xl + .004, Yf + .05, zF - .05), (Xh - .006, Yb - .05, zF - .05), 5, (1, -.2, 0)); studs((Xl + .008, Yf + .035, zB + .08), (Xl + .008, Yf + .035, zF - .08), 9, (1, -.2, 0))
        # upper sides: lean in, a slit for whoever sits there, a round port under it
        n, P = arm(((Xh, Yb, zB), (Xh, Yb, zF), (Xs, Yr, .58), (Xs, Yr, -.74)), (1, .3, 0), holes=[(-.42, .335, .30, .075), (.42 - .06, .335, .26, .075)], inn=INN)
        for z in (-.42, .36): flap(P, n, .36, .13, .395, 74); [bead(P(z + k * .19, .27), P(z + k * .19, .40), .006) for k in (1, -1)]; bead(P(z - .19, .285), P(z + .19, .285), .006)
        studs(P(-.88, .045, .0), P(.88, .045, .0), 13, n); studs(P(-.64, .635, .0), P(.60, .635, .0), 9, n); bead(P(-.92, -.004, .002), P(.92, -.004, .002), .008)
        lathe([(.001, .020), (.040, .020), (.046, .014), (.046, 0)], P(-.05, .20, 0), PA(), rot=(0, 0, -72), seg=16); grab(P(.02, .46), P(.02, .60), n)
        [pad((.024, .045, .26), P(z, .405, -.038), M('leather', '#5a3a24'), rot=(0, 0, 18), r=.4, n=1) for z in (-.42, .36)]      # leather over every slit, for the forehead

    # ---- the front: one plate with two long slits
    n, P = arm(((-Xh, Yb, zF), (Xh, Yb, zF), (Xs, Yr, .58), (-Xs, Yr, .58)), (0, .5, 1), holes=[(k * .38, .345, .50, .125, .02) for k in (1, -1)], inn=INN)
    for k in (1, -1): flap(lambda x, y, s_=0., k=k, P=P: P(x + k * .38, y, s_), n, .60, .17, .435, 80)
    for k in (1, -1): [bead(P(k * .38 + e * .29, .255), P(k * .38 + e * .29, .44), .007) for e in (1, -1)]; bead(P(k * .38 - .29, .262), P(k * .38 + .29, .262), .007); sweep([P(k * .38 + x, .433, -.030) for x in (-.27, .27)], round_rect(.034, .040, .014, 2), M('leather', '#5a3a24'), out=(0, 0, -1))
    studs(P(-.86, .045), P(.86, .045), 11, n); studs(P(-.64, .690), P(.64, .690), 8, n); [studs(P(k * .855, .09), P(k * .675, .66), 5, n) for k in (1, -1)]; bead(P(-.90, -.004, .002), P(.90, -.004, .002), .008); studs(P(0, .16), P(0, .60), 4, n)
    # the rear plate: a door for the crew's hands, two ports
    n, P = arm(((-Xh, Yb, zB), (Xh, Yb, zB), (Xs, Yr, -.74), (-Xs, Yr, -.74)), (0, .3, -1), holes=[(0, .35, .34, .075)], inn=INN); flap(P, n, .42, .13, .41, 74); studs(P(-.86, .045), P(.86, .045), 11, n); studs(P(-.64, .61), P(.64, .61), 8, n); [studs(P(k * .855, .09), P(k * .690, .58), 5, n) for k in (1, -1)]
    [lathe([(.001, .020), (.040, .020), (.046, .014), (.046, 0)], P(x, .34), PA(), rot=(-78, 0, 0), seg=16) for x in (-.46, .46)]
    # the roof, its ring, two rails
    R = .47; cz = (.58 - .74) / 2; arm(((-Xs, Yr, -.74), (Xs, Yr, -.74), (Xs, Yr, .58), (-Xs, Yr, .58)), (0, 1, 0), holes=[(0, TU[2] + .74, R, 0)], inn=INN)
    lathe([(R - .004, -.050), (R - .004, .012), (R + .012, .016), (R + .046, .016), (R + .052, .010), (R + .052, 0)], TU, IRN, seg=40, smooth_=30); [stud((TU[0] + (R + .032) * cos(a), Yr + .016, TU[2] + (R + .032) * sin(a)), (0, 1, 0), .010, .008, STL) for a in span(0, TAU, 16)[:-1]]
    with half(): studs((Xs - .035, Yr, -.68), (Xs - .035, Yr, .52), 8, (0, 1, 0)); studs((.05, Yr, .545), (Xs - .05, Yr, .545), 4, (0, 1, 0)); studs((.05, Yr, -.705), (Xs - .05, Yr, -.705), 4, (0, 1, 0)); bead((Xs + .001, Yr - .002, -.74), (Xs + .001, Yr - .002, .58), .007)
    bead((-Xs, Yr - .002, .582), (Xs, Yr - .002, .582), .007); bead((-Xs, Yr - .002, -.742), (Xs, Yr - .002, -.742), .007)
    # what lies over the empty ring: boards and a tarpaulin tied down. Gone while a turret is on (mods/turret.js)
    with at('shell', 'cover'):
        for i in range(6): x = -.40 + i * .16; w = 2 * math.sqrt(max(.01, (R + .02) ** 2 - x * x)); box((.150, .022, w), (x, Yr + .029, TU[2]), WD, rot=(0, .8 * (i % 3 - 1), 0), r=.004)
        f = lambda u, v: [(1 - 2 * u) * (R + .06) * (1 - .25 * abs(2 * v - 1) ** 3), Yr + .046 + .016 * noise(u * 7, v * 5) - .030 * max(abs(2 * u - 1), abs(2 * v - 1)) ** 7, TU[2] + (v - .5) * .74 + .02 * sin(u * 9)]; sheet(f, 14, 12, (0, 1, 0), CAN, r=.003, deep=.008)
        for z in (-.24, .24): tube([((R + .10) * k, Yr + (.008 if abs(k) == 1 else .056 + .006 * noise(k * 5, z)), TU[2] + z + .02 * sin(k * 3)) for k in (-1, -.86, -.5, 0, .5, .86, 1)], .008, M('matte', '#a28c5c'), seg=6, res=3)

    # ---- the nose between the front wheels: glacis, sides, a flat face
    zn, xn = 2.00, .58
    n, P = arm(((-xn, .96, zn - .02), (xn, .96, zn - .02), (xn, Yb, zF), (-xn, Yb, zF)), (0, 1, .3)); studs(P(-xn + .04, .05), P(-xn + .04, 1.02), 8, n); studs(P(xn - .04, .05), P(xn - .04, 1.02), 8, n); studs(P(-.5, .04), P(.5, .04), 7, n)
    box((.56, .014, .42), v3(P(0, .55, .010)), PA(), rot=(math.degrees(math.atan2(.28, 1.02)), 0, 0), r=.005); grab(P(-.10, .38, .016), P(.10, .38, .016), n); [box((.07, .02, .05), v3(P(x, .765, .014)), IRN, rot=(15, 0, 0), r=.004) for x in (-.18, .18)]
    arm(((-xn, .50, zn - .10), (xn, .50, zn - .10), (xn, .96, zn - .02), (-xn, .96, zn - .02)), (0, 0, 1)); arm(((-xn, .44, zF - .02), (xn, .44, zF - .02), (xn, .50, zn - .10), (-xn, .50, zn - .10)), (0, -1, 0))
    with half():
        arm(((xn, .44, zF), (xn, .50, zn - .10), (xn, .96, zn - .02), (xn, Yb, zF)), (1, 0, 0)); bead((xn, .962, zn - .02), (xn, Yb, zF), .007); studs((.10, .90, zn - .026), (xn - .02, .90, zn - .026), 4, (0, 0, 1)); studs((.10, .56, zn - .086), (xn - .02, .56, zn - .086), 4, (0, 0, 1))
        sweep([(.36, .70, zn - .08), (.36, .70, zn + .035)], [(-.05, -.010), (.05, -.010), (.05, .010), (-.05, .010)], IRN, out=(0, 1, 0)); ring(.034, .011, (.36, .685, zn + .050), IRN, 'x', seg=16, n=7)      # hooks to pull it by
        # mudguards: bent sheet
        fold([(.965, .84), (1.02, 1.03), (1.16, 1.085), (1.76, 1.085), (1.98, .90)], 1, xn - .01, .95, PA()); fold([(-.885, .84), (-.94, 1.03), (-1.08, 1.085), (-1.78, 1.085), (-1.98, .92)], 1, xn - .01, .95, PA())
        [sweep([(.62, 1.07, z), (.90, 1.07, z)], [(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], IRN, out=(0, 1, 0)) for z in (1.25, 1.62, -1.2, -1.65)]
        box((.05, .06, .05), (.72, 1.110, 1.66), IRN, r=.006)                                    # the foot of the lamp

    # ---- what they carry
    x, y, z = .76, 1.085, -1.30                                             # two cans in a rack, a bin on the other side
    for i in range(2): zz = z - .02 - i * .20; box((.30, .36, .150), (x, y + .195, zz), M('paint', lambda p, n: mix('#d9d2bd', '#7d6a4c', noise(p[0] * 9, p[1] * 9, p[2] * 9))), r=.028, seg=2); [box((.20, .012, .006), (x, y + .195, zz + k * .076), PA(), rot=(0, 0, a), r=0) for k in (1, -1) for a in (52, -52)]; [tube([(x - .10, y + .37, zz + q), (x - .09, y + .41, zz + q), (x + .02, y + .41, zz + q), (x + .03, y + .37, zz + q)], .007, IRN, seg=6, res=2) for q in (-.04, 0, .04)]; cyl(.026, .04, (x + .10, y + .385, zz), IRN, 'y', rot=(0, 0, -20), seg=12)
    for yy in (.05, .24): tube([(x - .165, y + yy, z + .075), (x + .165, y + yy, z + .075), (x + .165, y + yy, z - .315), (x - .165, y + yy, z - .315)], .008, IRN, seg=6, res=1, closed=True, smooth_=False)
    box((.32, .24, .56), (-.765, 1.215, -1.42), PA(), r=.008); box((.335, .030, .575), (-.765, 1.342, -1.42), PA(), r=.006); [box((.05, .05, .012), (-.925, 1.31, -1.42 + k * .18), IRN, rot=(0, 90, 0), r=.003) for k in (1, -1)]; studs((-.927, 1.15, -1.66), (-.927, 1.15, -1.18), 5, (-1, 0, 0), rad=.008)
    tube([(-.80, 1.42, -1.70), (-.80, 1.425, -1.14)], .062, CAN, seg=12, res=2); [ring(.064, .006, (-.80, 1.422, z), M('leather', '#4d311d'), 'z', seg=16, n=5) for z in (-1.58, -1.26)]      # a rolled blanket
    P = lambda z, y: v3([-(lerp(Xl, Xh, (y - Yf) / (Yb - Yf)) + .022), y, z]); rod(P(-.80, 1.10), P(-.06 - .22, 1.10), .016, WD, 8); box((.022, .17, .13), P(-.30, 1.10) + v3([-.004, -.02, .02]), IRN, rot=(0, 0, -11), r=.006)      # a spade
    tube([(-.44, 1.045, 1.72), (-.30, 1.075, 1.74), (.30, 1.075, 1.74), (.47, 1.10, 1.60), (.46, 1.20, 1.20), (.30, 1.235, 1.10), (-.34, 1.235, 1.10), (-.48, 1.20, 1.22), (-.47, 1.12, 1.52)], .013, M('metal', '#7a7164'), seg=7, res=4)      # a rope of steel, laid in a loop on the nose
    rod((-.56, 1.88, -.60), (-.56, 1.95, -.60), .016, IRN, 8); tube([(-.56, 1.95, -.60), (-.565, 2.45, -.63), (-.58, 2.95, -.70)], .0045, IRN, seg=6, res=3); ball(.009, (-.58, 2.955, -.70), IRN, seg=8)

    # ---- the engine's box behind
    xe, ye, ze = .60, 1.20, -2.02; h = s.S['hood']; hw, _, hd = h['size']; hx, hy, hz = h['at']; z0, z1 = hz + hd / 2 + .004, hz - hd / 2 - .004
    with half():
        arm(((xe, .48, ze + .08), (xe, .48, zB), (xe, ye, zB), (xe, ye, ze)), (1, 0, 0), inn=RAW); arm(((hw / 2 + .004, ye, ze), (xe, ye, ze), (xe, ye, zB), (hw / 2 + .004, ye, zB)), (0, 1, 0), step=.4); studs((xe - .040, ye, -1.96), (xe - .040, ye, -.95), 7, (0, 1, 0))
        [sheet(lambda u, v, i=i: [xe + .003 + .022 * v, .98 - .05 * i - .022 * v, lerp(-1.02, -1.36, u) ], 1, 1, (1, .3, 0), PA(), r=.002, deep=.004, back=IRN) for i in range(4)]
    arm(((-hw / 2, ye, z0), (hw / 2, ye, z0), (hw / 2, ye, zB), (-hw / 2, ye, zB)), (0, 1, 0)); arm(((-hw / 2, ye, ze), (hw / 2, ye, ze), (hw / 2, ye, z1), (-hw / 2, ye, z1)), (0, 1, 0), hem=.006)
    arm(((-xe, .48, ze + .08), (xe, .48, ze + .08), (xe, ye, ze), (-xe, ye, ze)), (0, 0, -1), holes=[(0, .40, .60, .30, .02)], inn=RAW); skin(lambda u, v: [(u - .5) * .62, lerp(.70, 1.04, v), ze + .115], 1, 1, (0, 0, -1), M('part', '#1c1a17'))
    for i in range(6): y = .75 + i * .052; sheet(lambda u, v, y=y: [(u - .5) * .60, y + .042 * v, ze + .058 - .05 * v + .02 * (1.2 - y)], 2, 1, (0, .6, -1), PA(), r=.002, deep=.006, back=IRN)      # slats of armour before the radiator
    studs((-.55, 1.15, ze + .004), (.55, 1.15, ze + .004), 8, (0, 0, -1)); studs((-.55, .54, ze + .072), (.55, .54, ze + .072), 8, (0, 0, -1)); arm(((-xe, .48, ze + .08), (xe, .48, ze + .08), (xe, Yf, zB), (-xe, Yf, zB)), (0, -1, 0))
    with at('shell', 'tail'):
        for k in (1, -1): lathe([(.001, .030), (.024, .028), (.030, .018), (.030, 0)], (k * .50, .88, ze + .034), M('plastic', '#8d1f14'), '-z', seg=14); lathe([(.030, .0), (.036, .0), (.038, .022), (.034, .026), (.031, .024)], (k * .50, .88, ze + .034), IRN, '-z', seg=16)

    # ---- inside: pale paint, bare steel, canvas
    sheet(lambda u, v: [(1 - 2 * u) * .80, lerp(.96, 1.235, v), .905 - .035 * v], 6, 2, (0, 0, -1), INN, r=.006, deep=.03)      # the board of the dials
    sheet(lambda u, v: [(1 - 2 * u) * .82, 1.236 + .003 * v, lerp(.872, .945, v)], 4, 1, (0, 1, 0), INN, r=.004, deep=.01); binnacle(s, '#2e2f27', kind='metal')
    for i, x in enumerate((.02, -.06, -.14)): lathe([(.001, .010), (.010, .010), (.012, 0)], (x, 1.17, .876), IRN, '-z', seg=12); rod((x, 1.17, .868), (x, 1.183, .846), .0035, STL, 6); box((.05, .010, .002), (x, 1.140, .884), M('plastic', '#191813'), r=0)
    lathe([(.044, 0), (.050, .004), (.050, .030), (.044, .034), (.001, .034)], (-.34, 1.13, .888), IRN, '-z', seg=20); lathe([(.001, .035), (.041, .035)], (-.34, 1.13, .888), M('plastic', '#d8d3bd'), '-z', seg=20); box((.004, .034, .002), (-.335, 1.142, .851), IRN, rot=(0, 0, -24), r=0)
    box((.24, .13, .10), (-.56, 1.10, .85), M('plastic', '#4b4c38'), r=.010, seg=2); [cyl(.013, .016, (-.50 - i * .055, 1.075, .794), M('plastic', '#17160f'), 'z', seg=12) for i in range(3)]; box((.15, .030, .003), (-.555, 1.125, .799), M('plastic', '#c9c3a4'), r=0); tube([(-.66, 1.15, .82), (-.72, 1.30, .74), (-.66, 1.70, .56), (-.57, 1.86, -.45)], .006, RUB, seg=6, res=5)      # the wireless and its wire
    tube([(.70, 1.18, .84), (.74, 1.21, .4), (.75, 1.21, -.3), (.70, 1.20, -.78)], .011, IRN, seg=6, res=3); [box((.02, .05, .03), (.752, 1.20, z), IRN, r=.003) for z in (.3, -.2)]
    sweep([(0, .47, z) for z in (zB + .02, .84)], [(0, -.13), (.09, -.12), (.13, -.06), (.13, .06), (.09, .12), (0, .13)], M('part', '#5d5846'), out=(0, 1, 0), sharp=30)      # over the shaft
    arm(((-.72, .50, zB + .034), (.72, .50, zB + .034), (.84, Yb, zB + .034), (-.84, Yb, zB + .034)), (0, 0, 1), mat=INN); [box((.02, .70, .03), (x, .87, zB + .048), IRN, r=.003) for x in (-.30, 0, .30)]
    for i in range(2): box((.13, .18, .24), (-.62, .592, -.02 + i * .27 - .50 * 0), M('part', '#5b5e3f'), r=.006); box((.134, .02, .244), (-.62, .682, -.02 + i * .27), M('part', '#484b32'), r=.004)       # tins of cartridges
    with half(): [pad((.30, .05, .030), (.38, 1.13, zB + .055 + k), M('leather', '#5a3a24'), r=.4, n=1) for k in (0,)]; tube([(.56, 1.82, .30), (.56, 1.76, .28), (.56, 1.76, .02), (.56, 1.82, 0)], .010, IRN, seg=7, res=2)
    lathe([(.001, 0), (.034, .0), (.040, .010), (.036, .020)], (.30, Yr - .046, .47), M('part', '#8f8a72'), seg=16)
    # a letter somebody pinned up: a photograph is not needed to know what it says
    box((.075, .100, .002), (-.17, 1.40, .842), M('matte', '#d9cda6'), rot=(-30, 0, 3), r=0); [box((.055, .003, .001), (-.17, 1.375 + i * .012, .8555 - i * .0072), M('matte', '#6a5c46'), rot=(-30, 0, 3), r=0) for i in range(5)]

    # ---- the door: the lower half of the side, a lever, a pocket
    with at('doorL'):
        n, P = arm(((Xl, Yf + .008, d0), (Xl, Yf + .008, d1), (Xh, Yb - .008, d1), (Xh, Yb - .008, d0)), (1, -.2, 0), inn=INN, t=.028); studs(P(-.40, .04), P(.40, .04), 5, n); studs(P(-.40, .76), P(.40, .76), 5, n); studs(P(-.40, .10), P(-.40, .70), 4, n)
        lathe([(.001, .026), (.018, .024), (.026, .008), (.028, 0)], P(-.32, .56), IRN, rot=(0, 0, -102), seg=16); tube([P(-.32, .56, .022), P(-.29, .56, .040), P(-.17, .545, .040)], .010, IRN, seg=8, res=2); tube([P(-.32, .56, -.030), P(-.30, .56, -.060), P(-.18, .56, -.060)], .010, IRN, seg=8, res=2)
        for y in (.16, .62): cyl(.017, .15, v3(P(.435, y, .012)), IRN, 'y', rot=(0, 0, -11), seg=10); arm((P(.26, y - .035, .008), P(.42, y - .055, .008), P(.42, y + .055, .008), P(.26, y + .035, .008)), n, t=.008); [stud(P(x, y, .008), n, .009, .008, STL) for x in (.29, .36)]
        sheet(lambda u, v: v3(P(lerp(-.24, .24, u), lerp(.16, .40, v), -.030 - .035 * sin(v * PI / 2 + .4) * smooth(0, .1, u) * smooth(1, .9, u))), [0, .1, .5, .9, 1], 4, (-1, 0, 0), CAN, r=.003, deep=.010); box((.012, .05, .025), v3(P(-.42, .56, -.04)), STL, r=.003)

    # ---- the lid over the engine
    with at('hood'):
        q = lambda x, z: (x, hy + .006, z); a, b = hw / 2 - .002, hd / 2 - .002
        arm((q(-a, hz - b), q(a, hz - b), q(a, hz + b), q(-a, hz + b)), (0, 1, 0), holes=[(k * .25, .20 + i * .10, .36, .030, .012) for k in (1, -1) for i in range(5)], inn=RAW, t=.018)
        for k in (1, -1):
            for i in range(5): z = hz - b + .20 + i * .10; sheet(lambda u, v, z=z: [k * .25 + (u - .5) * .40, hy + .008 + .026 * sin(v * PI * .5), z + .030 - .055 * v], 1, 4, (0, 1, .4), PA(), r=.002, deep=.004, back=IRN)
        studs(q(-a + .04, hz - b + .03), q(a - .04, hz - b + .03), 6, (0, 1, 0)); [studs(q(k * (a - .035), hz - b + .08), q(k * (a - .035), hz + b - .08), 6, (0, 1, 0)) for k in (1, -1)]; grab(q(-.09, hz - b + .075), q(.09, hz - b + .075), (0, 1, 0)); [cyl(.014, .16, (x, hy + .012, hz + b), IRN, 'x', seg=9) for x in (-.34, .34)]
        [sweep([(x, hy - .020, hz - b + .06), (x, hy - .020, hz + b - .06)], [(-.010, -.02), (.010, -.02), (.010, .02), (-.010, .02)], IRN, out=(0, 1, 0)) for x in (-.46, 0, .46)]

    # ---- bumpers, lamps, seats
    w, h_, dd = s.S['bumperF']['size']; x, y, z = s.S['bumperF']['at']
    with at('bumperF', 'trim'):
        sweep([(q * w * .5, y, z + .012 - .060 * abs(q) ** 6) for q in span(-1, 1, 14)], [(.030, -.075), (.030, .075), (.022, .083), (-.030, .083), (-.030, .072), (.018, .072), (.018, -.072), (-.030, -.072), (-.030, -.083), (.022, -.083)], IRN, out=(0, 0, 1), sharp=30)
        for k in (1, -1): box((.05, .10, .14), (k * .30, y, z - .07), IRN, r=.006); studs((k * .30 - .04, y + .03, z + .040), (k * .30 + .04, y + .03, z + .040), 2, (0, 0, 1), mat=STL)
        [box((.075, .110, .003), (k * (w * .5 - .14), y, z + .040 - .002), M('paint', '#ffffff' if k > 0 else '#f3ead0'), r=0) for k in (1, -1)]
    headlamp(s, 'lampL', .078, rim=IRN, bars=True); x, y, z = s.S['lampL']['at']
    with at('lampL'): box((.028, .06, .028), (x, y - .085, z - .03), IRN, r=.004); sweep([(x + .092 * cos(a), y + .092 * sin(a), z + .02) for a in span(.08 * PI, .92 * PI, 9)], [(0, -.045), (.005, -.045), (.005, .05), (0, .05)], IRN, out=lambda i, p: (p[0] - x, p[1] - y, 0))
    w, h_, d = s.S['seatL']['size']; x0, y0, z0 = s.S['seatL']['at']; B = y0 - h_ / 2
    with at('seatL'):                                                      # canvas on a frame of pipe
        F_ = M('part', '#4b4c38')
        for k in (1, -1): X_ = x0 + k * (w * .46); tube([(X_, B + .012, z0 + d * .40), (X_, B + .20, z0 + d * .42), (X_, B + .235, z0 + d * .36), (X_, B + .215, z0 - d * .30), (X_, B + .26, z0 - d * .36), (X_, B + h_ * .96, z0 - d * .47)], .0125, F_, seg=8, res=3); tube([(X_, B + .225, z0 - d * .10), (X_, B + .012, z0 - d * .40)], .011, F_, seg=8, res=1)
        for z, y in ((z0 + d * .41, B + .012), (z0 - d * .40, B + .012)): box((w * .96, .012, .035), (x0, y - .004, z), F_, r=.003)
        rod((x0 - w * .46, B + h_ * .95, z0 - d * .468), (x0 + w * .46, B + h_ * .95, z0 - d * .468), .0125, F_, 8); rod((x0 - w * .46, B + .225, z0 + d * .40), (x0 + w * .46, B + .225, z0 + d * .40), .0125, F_, 8)
        cv = M('cloth', '#7d7450'); pad((w * .88, .085, d * .80), (x0, B + .262, z0 + .015), cv, rot=(3, 0, 0), r=.45, n=3); pad((w * .86, h_ * .50, .060), (x0, B + h_ * .68, z0 - d * .37), cv, rot=(-9, 0, 0), r=.45, n=3)
        for z in (-.10, .10): sweep([(x0 - w * .47, B + .262, z0 + z), (x0 - w * .40, B + .312, z0 + z), (x0, B + .318, z0 + z), (x0 + w * .40, B + .312, z0 + z), (x0 + w * .47, B + .262, z0 + z)], round_rect(.004, .034, .0015, 1), M('leather', '#4d311d'), out=(0, 1, 0))

    turret(STL, CAN)


def turret(STL, CAN):
    """eight plates that lean in, open above; it all turns with the gunner ('swivel'), and what goes up and down with the gun ('arms') hangs from pins beside their eyes"""
    ox, oy, oz = TU; ey = oy + EY; A = lambda i, r, y: (ox + r * sin(PI / 8 + i * PI / 4), y, oz + r * cos(PI / 8 + i * PI / 4)); r0, r1, y0, y1 = .555, .462, oy + .030, oy + .345
    with at('turret'):                                                     # the ring that stays on the roof
        lathe([(.430, .0), (.430, .040), (.448, .044), (.520, .044), (.528, .036), (.528, .0)], (ox, oy + .006, oz), IRN, seg=40, smooth_=30)
    with at('turret:swivel'):
        lathe([(.442, .046), (.442, .068), (.545, .068), (.556, .060), (.556, .046)], (ox, oy, oz), IRN, seg=40, smooth_=30)
        for i in range(8):                                                 # plate i stands between corner i-1 and i; plate 0 looks ahead and is cut open for the gun
            a, b, c, d = A(i - 1, r0, y0 + .03), A(i, r0, y0 + .03), A(i, r1, y1), A(i - 1, r1, y1); m = PI / 4 * i; out = (sin(m), .3, cos(m))
            if i == 0:
                for k in (1, -1): x0, x1, x2, x3 = .085 * k, abs(a[0]) * k, abs(c[0]) * k, .085 * k; n, P = arm(((x0, a[1], a[2]), (x1, a[1], a[2]), (x2, c[1], c[2]), (x3, c[1], c[2])), out, inn=INN, t=.022); [stud((k * q, lerp(a[1], c[1], .5) + e, lerp(a[2], c[2], .5) - e * .30), n, .010) for q, e in ((.125, -.10), (.125, .10))]
                continue
            n, P = arm((a, b, c, d), out, inn=INN, t=.022, holes=[(0, .17, .17, .05, .012)] if i in (2, 6) else ()); studs(P(-.17, .035), P(.17, .035), 4, n, rad=.010); studs(P(-.14, .285), P(.14, .285), 3, n, rad=.010)
            if i in (2, 6): flap(P, n, .22, .085, .215, 70)
            if i == 4: box((.34, .17, .15), v3(P(0, .15, .085)), PA(), r=.008); box((.355, .022, .165), v3(P(0, .245, .085)), PA(), r=.005)      # a bin on its back
            if i in (3, 5): grab(P(-.08, .16), P(.08, .16), n)
        [bead(A(i, r0 + .003, y0 + .03), A(i, r1 + .003, y1), .008) for i in range(8)]; [rod(A(i, r1 - .010, y1 + .002), A(i + 1, r1 - .010, y1 + .002), .011, PA(), 8) for i in range(7)]
        for k in (1, -1):                                                  # the posts of the pins
            sweep([(k * .335, y0 + .03, oz + .26), (k * .300, oy + .30, oz + .13), (k * .285, ey, oz)], round_rect(.030, .050, .008, 2), IRN, out=(1, 0, 0)); cyl(.034, .030, (k * .285, ey, oz), IRN, 'x', seg=16); cyl(.014, .050, (k * .285, ey, oz), STL, 'x', seg=8)
        [box((.13, .012, .05), (x, oy + .075, oz + z), PA(), r=.003) for x, z in ((.0, -.47),)]; cyl(.012, .10, (.34, oy + .13, oz + .20), IRN, 'y', seg=8); ring(.055, .009, (.34, oy + .19, oz + .20), IRN, seg=18, n=6); rod((.385, oy + .19, oz + .20), (.385, oy + .235, oz + .20), .010, M('plastic', '#201f19'), 8)      # the wheel that turns it
    with at('turret:arms'):
        W = lambda x, y, z: (ox + x, ey + y, oz + z)
        for k in (1, -1):
            sweep([W(k * .262, 0, 0), W(k * .250, -.10, .14), W(k * .205, -.215, .30), W(k * .100, -.255, .42), W(k * .072, -.255, .56)], round_rect(.022, .040, .006, 2), IRN, out=(1, 0, 0)); cyl(.030, .022, W(k * .262, 0, 0), IRN, 'x', seg=14)
            arm((W(k * .062, -.300, .575), W(k * .235, -.300, .535), W(k * .235, -.075, .500), W(k * .062, -.075, .540)), (k * .2, .1, 1), inn=INN, t=.018); studs(W(k * .078, -.275, .574), W(k * .215, -.275, .540), 3, (0, 0, 1), rad=.009); studs(W(k * .078, -.100, .546), W(k * .215, -.100, .512), 3, (0, 0, 1), rad=.009)
        arm((W(-.062, -.300, .575), W(.062, -.300, .575), W(.062, -.232, .565), W(-.062, -.232, .565)), (0, 0, 1), inn=INN, t=.018); box((.15, .040, .12), W(0, -.262, .56), IRN, r=.005); [box((.012, .10, .08), W(k * .058, -.205, .56), IRN, r=.004) for k in (1, -1)]; cyl(.009, .15, W(0, -.185, .56), STL, 'x', seg=8)
        box((.10, .16, .24), W(.190, -.250, .36), M('part', '#5b5e3f'), r=.006); box((.105, .02, .245), W(.190, -.165, .36), M('part', '#484b32'), r=.004)      # a tin of cartridges on the arm


if __name__ == '__main__': run()
