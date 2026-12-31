import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from car import *
from car_foreman import noise, mix, box, tube, rod, lathe, cyl, ring, ball, chain_, _h
from car_shiv import letters
from car_weevil import loft, sweep, rivet, rivets, lathe_n, lay, face, way, rc, blk, seam, grab, st3
import car_foreman as FO, car_weevil as WV, car as C_
C_.clash = lambda id: None                                                      # no wheel, no dials, no seats: nothing to run into
# The two trailers. Both stand on the same welded frame: channels, cross members with gussets, single planks, leaf springs in shackles, rods to the brakes, a drawbar with a coupling that pushes into a bellows, a wheel on a crank.
# Numbers: cardata.js (TRAILERS): bed.y is the top of the planks, tow the middle of the ball it grips. The part 'leg' folds round LEG (src/art/trailers.js has the same numbers); everything painted is the mesh 'frame', the lights are 'glow:tail' and 'glow:stop'

IRN = STL = RUB = FRM = WHT = REDP = RIM = None
def dust(p, n):
    """paint in the sun: bleached above, mud below"""
    k = .34 * (1 - smooth(.42, .72, p[1])) + .20 * noise(p[0] * 5, p[1] * 6, p[2] * 5); return mix('#ffffff', '#8f7450', st3(clamp(k) * 1.6) / 1.6)
def PA(): return M('paint', dust)
def LEG(c): return .125, c['tow'][1] - .085, c['tow'][2] - .40                  # where the wheel on its crank is hinged


def planks(c, W, zb, zf, y):
    """no board like its neighbour: colours of four different barns, one that is short, screws, knots, a hole with a tin lid nailed over it"""
    n = round(W / .142); w = W / n; L = zf - zb; TOP = lambda u, v, s=0.: (u, y + s, v); up = v3([0, 1, 0]); nz = round(L / .5)
    for i in range(n):
        x = -W / 2 + (i + .5) * w; col = ('#82694a', '#6f5c45', '#8c7656', '#61523f', '#776247')[int(_h(i, 3) * 5)]; short = _h(i, 7) > .84; z0 = zb + (.16 if short else .004 + .012 * _h(i, 5)); m = M('wood', col); tw = (_h(i, 9) - .5) * .004; dy = -.0025 * _h(i, 4)
        sweep([(x + tw * a, y - .013 + dy, lerp(z0, zf - .004, (a + 1) / 2)) for a in (-1, 1)], [(-.013, -w / 2 + .003), (.0095, -w / 2 + .003), (.013, -w / 2 + .008), (.013, w / 2 - .008), (.0095, w / 2 - .003), (-.013, w / 2 - .003)], m, out=(0, 1, 0), sharp=62)
        for j in range(nz + 1):
            z = lerp(zb + .05, zf - .05, j / nz)
            for q in (-.28, .28):
                if _h(i, j, q) > .10 and z > z0: rivet((x + q * w, y + dy - .0005, z), up, .0065, IRN)
        for j in range(2):                                                      # knots and a crack from the end
            a, z = x + (_h(i, j, 1) - .5) * w * .5, lerp(zb + .2, zf - .2, _h(i, j, 2)); r = .008 + .008 * _h(i, j, 3); lay(TOP, up, [(a + r * cos(t), z + r * 1.7 * sin(t)) for t in span(0, TAU, 8)[:-1]], .0016, M('matte', '#4a3624'), s=dy, bev=.0004)
        if _h(i, 12) > .5: z = zf - .01; a = x + (_h(i, 13) - .5) * w * .4; l = .10 + .16 * _h(i, 14); lay(TOP, up, [(a - .0025, z), (a + .0025, z), (a + .001 + .004, z - l), (a - .001 + .004, z - l)], .0016, M('matte', '#2c2118'), s=dy, bev=.0004)
    a, z = -W * .22, zb + L * .30; lay(TOP, up, rc(a, z, .20, .15, .015), .0016, M('metal', '#8a857b'), s=0, bev=.0006, bolts=[(a + p * .085, z + q * .06) for p in (-1, 0, 1) for q in (-1, 1)], rad=.005)


def chassis(c, W, zb, zf, y):
    """two channels, a beam at each end, angle iron across, a gusset in every corner; every joint has its bead"""
    t = y - .028; cy = t - .055; bot = t - .11; C_ = [(0, -.055), (.046, -.055), (.046, -.047), (.008, -.045), (.008, .045), (.046, .047), (.046, .055), (0, .055)]
    with half():
        sweep([(W / 2 - .012, cy, z) for z in (zb + .012, zf - .012)], C_, FRM, out=(-1, 0, 0), sharp=62); seam((W / 2 - .014, cy - .052, zb + .010), (W / 2 - .014, cy + .052, zb + .010), .005); seam((W / 2 - .014, cy - .052, zf - .010), (W / 2 - .014, cy + .052, zf - .010), .005)
    for z, d in ((zf, -1), (zb, 1)): sweep([(x, cy, z) for x in (-W / 2 + .010, W / 2 - .010)], C_, FRM, out=(0, 0, d), sharp=62)
    n = round((zf - zb) / .50)
    for i in range(1, n):
        z = lerp(zb, zf, i / n); sweep([(x, t, z) for x in (-W / 2 + .021, W / 2 - .021)], [(0, -.004), (0, .042), (-.006, .042), (-.006, .003), (-.050, .003), (-.050, -.004)], FRM, out=(0, 1, 0), sharp=62)
        with half():
            for d in (1, -1): a = W / 2 - .020; loft([[(a, h, z + d * .004), (a, h, z + d * .075), (a - .075, h, z + d * .004)][::d] for h in (t - .008, t - .002)], FRM)
            seam((W / 2 - .020, t - .050, z + .005), (W / 2 - .020, t - .004, z + .005), .0045)
    return t, cy, bot


def spring(x, z, half_, yc, ye, n=5, eyes=(1, 1), top=None):
    """a pack of leaves on the axle: the longest rolls round a pin at both ends, clips and U-bolts hold it. Drawn for the left side"""
    for i in range(n): l = half_ * (1 - i * .19); h = lambda q: lerp(yc, ye, (q / half_) ** 2) + i * -.0085; sweep([(x, h(q), z + q) for q in span(-l, l, 9 if i < 2 else 5)], [(-.0035, -.024), (.0035, -.024), (.0035, .024), (-.0035, .024)], IRN, out=(0, 1, 0), sharp=62)
    for d, e in ((1, eyes[0]), (-1, eyes[1])):
        p = (x, ye + .006, z + d * half_); cyl(.0135, .052, p, IRN, 'x', seg=10); rod((x - .046, p[1], p[2]), (x + .046, p[1], p[2]), .008, STL, 7); [cyl(.013, .010, (x + s * .046, p[1], p[2]), STL, 'x', seg=6) for s in (1, -1)]
        if e == 1:                                                              # a hanger, welded on
            for s in (1, -1): loft([[(x + s * .034 + o, p[1] - .022, p[2] - .018), (x + s * .034 + o, p[1] - .022, p[2] + .018), (x + s * .034 + o, top, p[2] + .042), (x + s * .034 + o, top, p[2] - .042)] for o in (-.0035, .0035)], FRM)
        if e == 2:                                                              # a shackle that swings: two links to a pin higher up
            for s in (1, -1): loft([[(x + s * .033 + o, p[1] + a, p[2] + b) for a, b in ((-.018, -.012), (-.018, .012), (.050, .034), (.058, .016))] for o in (-.003, .003)], IRN)
            q = (x, p[1] + .045, p[2] + .021); rod((x - .046, q[1], q[2]), (x + .046, q[1], q[2]), .008, STL, 7); box((.060, max(.02, top - q[1] + .012), .034), (x, (top + q[1] - .012) / 2 + .004, q[2]), FRM, r=0)
    for d in (1, -1): b = z + d * .042; lo = yc - n * .0085 - .055; tube([(x - .030, lo, b), (x - .030, yc + .010, b), (x + .030, yc + .010, b), (x + .030, lo, b)], .006, STL, seg=6, res=1); [cyl(.0105, .010, (x + s * .030, lo + .001, b), STL, 'y', seg=6) for s in (1, -1)]
    box((.088, .008, .11), (x, yc - n * .0085 - .050, z), IRN, r=0); box((.058, .006, .10), (x, yc + .007, z), IRN, r=0)


def axle(c, z, W, xs, r):
    """a square beam, a drum with its lever on each end, the rod that pulls it"""
    t = c['track'] / 2; box((2 * t - .30, .046, .046), (0, r, z), FRM, r=.004)
    with half():
        cyl(.022, .10, (t - .13, r, z), STL, 'x', seg=12); lathe_n((t - .125, r, z), (1, 0, 0), [(.0004, -.004), (.050, -.004), (.108, .0), (.112, .006), (.112, .012), (.104, .014), (.104, .040), (.095, .050), (.060, .052)], IRN, 18); [rivet((t - .129, r + .040 * cos(a), z + .040 * sin(a)), (-1, 0, 0), .008, STL) for a in span(0, TAU, 5)[:-1]]
        box((.010, .075, .020), (t - .138, r + .085, z + .03), STL, (12, 0, 0), r=0); rod((t - .138, r + .118, z + .036), (.05, r + .098, z + .24), .0045, STL, 6)
    return


def guard(x0, x1, path, w0, stays, bot, flapz):
    """a mudguard along (z, y), crowned, its edges rolled; stays, a flap of rubber on a strip of iron"""
    L = [0]; [L.append(L[-1] + math.dist(p, q)) for p, q in zip(path, path[1:])]; us = [l / L[-1] for l in L]; P_ = lambda u: (lambda i: tuple(lerp(a, b, (u - us[i]) / (us[i + 1] - us[i])) for a, b in zip(path[i], path[i + 1])))(max(0, min(len(us) - 2, next((j for j, a in enumerate(us) if a > u), len(us)) - 1)))
    cz, cy = sum(p[0] for p in path) / len(path), min(p[1] for p in path)
    def f(u, v): z, y = P_(u); d = unit(v3([0, y - cy + .10, z - cz])); return v3([lerp(x0, x1, v), y, z]) - d * .020 * (2 * v - 1) ** 4
    sheet(f, us, [0, .12, .5, .88, 1], lambda p: (0, p[1] - cy + .1, p[2] - cz), PA(), r=.004, deep=.010, back=IRN); [tube([tuple(v3(f(u, v)) * [1, 1, 1]) for u in us], .0062, PA(), seg=6, res=1, smooth_=False) for v in (0, 1)]
    for z in stays: u = min(us, key=lambda q: abs(P_(q)[0] - z)); zz, yy = P_(u); tube([(w0, bot + .045, zz * .7 + z * .3), *[tuple(v3(f(u, v_)) - unit(v3([0, yy - cy + .10, zz - cz])) * .015) for v_ in (.14, .5, .86)]], .0085, IRN, seg=6, res=2); [rivet(f(u, v_), (0, yy - cy + .10, zz - cz), .010, STL) for v_ in (.25, .75)]; box((.018, .050, .050), (w0 + .004, bot + .045, zz * .7 + z * .3), FRM, r=0)
    z, y = path[-1]; sheet(lambda u, v: [lerp(x1 - .012, x0 + .012, u), y + .010 - .155 * v, z - .008 - .030 * v ** 2], 2, 3, (0, 0, -1), RUB, r=.002, deep=.006, back=RUB); sweep([(x0 + .012, y + .004, z - .010), (x1 - .012, y + .004, z - .010)], [(-.003, -.011), (.004, -.011), (.004, .011), (-.003, .011)], IRN, out=(0, 0, -1)); [rivet((lerp(x0, x1, q), y + .004, z - .014), (0, 0, -1), .007, STL) for q in (.2, .5, .8)]


def wheel(p, n, r, w, mat=None):
    """a spare: ribs round the tyre, a pressed disc with slots, five nuts"""
    k = r / .30; lathe_n(p, n, [(r * .60, -w * .36), (r * .66, -w * .48), (r * .84, -w * .50), (r * .95, -w * .42), (r, -w * .34), (r, -w * .17), (r * .975, -w * .15), (r * .975, -w * .09), (r, -w * .07), (r, w * .07), (r * .975, w * .09), (r * .975, w * .15), (r, w * .17), (r, w * .34), (r * .95, w * .42), (r * .84, w * .50), (r * .66, w * .48), (r * .60, w * .36)], RUB, 28, 40)
    lathe_n(p, n, [(r * .52, -w * .40), (r * .62, -w * .42), (r * .62, w * .42), (r * .585, w * .44), (r * .56, w * .30), (r * .50, w * .05), (r * .40, w * .16), (r * .30, w * .20), (r * .22, w * .16), (r * .10, w * .16), (.0004, w * .16)], mat or RIM, 22, 40)
    n = unit(v3(n)); a = unit(np.cross(n, v3([.31, .22, .93]))); b = np.cross(n, a); [lathe_n(v3(p) + n * w * .175 + (a * cos(t) + b * sin(t)) * r * .26, n, [(.012, 0), (.012, .008), (.006, .012), (.0004, .012)], STL, 6) for t in span(0, TAU, 6)[:-1]]; [lathe_n(v3(p) + n * w * .118 + (a * cos(t) + b * sin(t)) * r * .445, n, [(.016 * k, .0), (.0004, .001)], M('matte', '#16130f'), 8) for t in span(.3, TAU + .3, 9)[:-1]]


def drawbar(c, W, zf, y, bot):
    """two tubes that meet, the head that pushes into its bellows when the car brakes, a lever for the hand, a chain, the cable; and the wheel it stands on alone ('leg')"""
    _, ty, tz = c['tow']; H = tz - .42; Z0 = zf - .34; x0 = W / 2 - .11; ya = bot - .037
    with half():
        P = [(.060, ty, H - .02), (lerp(.060, x0, (H - .05 - zf) / (H - .12 - Z0)), ya, zf + .03), (x0, ya, Z0 + .10), (x0, ya, Z0 - .06)]; sweep(P, round_rect(.070, .050, .008, 2), FRM, out=(0, 1, 0), sharp=62)
        lathe_n((x0, ya, Z0 - .060), (0, 0, -1), [(.024, 0), (.018, .004), (.0004, .005)], RUB, 8)
        for z in (Z0 + .02, zf - .035): k = clamp((z - Z0 - .10) / (H - Z0 - .12)); xx, yy = lerp(x0, .060, k), ya; tube([(xx - .029, bot + .022, z), (xx - .029, yy - .040, z), (xx + .029, yy - .040, z), (xx + .029, bot + .022, z)], .0065, STL, seg=6, res=1); box((.095, .008, .040), (xx, bot + .010, z), STL, r=0); [cyl(.011, .010, (xx + s * .029, bot + .019, z), STL, 'y', seg=6) for s in (1, -1)]      # bolts round the tubes
    q = lambda z: lerp(.060, x0, (H - .02 - z) / (H - .12 - Z0)); zg = H - .24; loft([[(q(H) - .0 + .02, h, H), (-q(H) - .02, h, H), (-q(zg) - .02, h, zg), (-q(zg) + .05, h, zg - .0), (0, h, zg + .09), (q(zg) - .05, h, zg), (q(zg) + .02, h, zg)] for h in (ty + .024, ty + .046)], FRM); [seam((k * (q(H) + .02), ty + .044, H), (k * (q(zg) + .02), ty + .044, zg), .005) for k in (1, -1)]
    # the housing, the bellows, the head
    loft([[(a, ty + b, z) for a, b in round_rect(.092, .088, .012, 2)] for z in (H - .13, H + .075)], FRM); seam((-.045, ty + .046, H - .01), (.045, ty + .046, H - .01), .005); [lathe_n((k * .047, ty + e, H + g_), (k, 0, 0), [(.012, 0), (.012, .007), (.006, .010), (.0004, .010)], STL, 6) for k in (1, -1) for e in (-.022, .022) for g_ in (-.05, .05)]
    lathe_n((0, ty, H + .072), (0, 0, 1), [(.044, 0), (.046, .008)] + [(r_, .012 + i * .0085) for i, r_ in enumerate((.034, .046, .033, .044, .031, .042, .030, .039, .029, .036))] + [(.036, .105), (.028, .108)], RUB, 14)
    lathe_n((0, ty, tz - .245), (0, 0, 1), [(.024, 0), (.024, .06)], STL, 12); S_ = lambda w_, h_, d, e: [(a, ty + d + b, tz + e) for a, b in round_rect(w_, h_, min(w_, h_) * .30, 3)]
    CST = M('part', '#5c5a57'); loft([S_(.066, .066, .002, -.200), S_(.074, .070, .002, -.190), S_(.074, .070, .002, -.120), S_(.062, .058, .010, -.090), S_(.074, .056, .014, -.045), S_(.092, .058, .014, -.010), S_(.088, .056, .014, .022), S_(.058, .044, .014, .046), S_(.020, .024, .012, .052)], CST, sharp=62); lathe_n((0, ty - .016, tz), (0, 1, 0), [(.040, 0), (.050, .0), (.050, .010)], CST, 16); lathe_n((0, ty - .0155, tz), (0, 1, 0), [(.040, 0), (.0004, .001)], M('matte', '#100e0c'), 12)
    [lathe_n((k * .037, ty, tz - .155), (k, 0, 0), [(.013, 0), (.013, .008), (.007, .011), (.0004, .011)], STL, 6) for k in (1, -1)]
    HR = M('part', '#a8362a'); loft([[(a, ty + h + b, tz + e) for a, b in round_rect(w_, .012, .005, 2)] for w_, h, e in ((.030, .046, -.022), (.034, .062, -.050), (.036, .078, -.100), (.036, .088, -.150), (.030, .088, -.180), (.016, .084, -.190))], HR, sharp=62); [box((.008, .040, .044), (k * .022, ty + .044, tz - .046), CST, (18, 0, 0), r=0) for k in (1, -1)]; rod((-.030, ty + .052, tz - .046), (.030, ty + .052, tz - .046), .006, STL, 7)
    rod((-.034, ty + .060, tz - .100), (.034, ty + .060, tz - .100), .0042, STL, 6); ring(.012, .0028, (.044, ty + .054, tz - .100), STL, 'z', seg=9, n=4); chain_([(.044, ty + .042, tz - .100), (.052, ty + .010, tz - .130), (.040, ty + .034, tz - .165)], STL, .0018, .013)
    # the brake for the hand: a toothed quarter, a lever, the rod under the floor
    A = lambda t, r_, x: (x, ty + .030 + r_ * sin(t), H - .070 + r_ * cos(t)); QD = [A(t, r_, -.058) for t, r_ in [(lerp(.25, 1.75, i / 16), .112 if i % 2 else .104) for i in range(17)]] + [A(1.75, .070, -.058), A(1.0, .062, -.058), A(.25, .070, -.058)]; loft([[(x + o, b, e) for x, b, e in QD] for o in (-.003, .003)], STL); box((.012, .070, .060), (-.053, ty + .050, H - .070), FRM, r=0)
    a_ = .62; B = lambda r_, o=0.: v3(A(a_, r_, -.068)) + v3([o, 0, 0]); loft([[tuple(B(r_, o) + v3([0, cos(a_), -sin(a_)]) * h) for r_, h in ((-.03, -.014), (.13, -.012), (.27, -.008), (.27, .008), (.13, .012), (-.03, .014))] for o in (-.0035, .0035)], IRN); lathe_n(B(.24), B(1) - B(0), [(.013, 0), (.015, .01), (.014, .10), (.010, .108), (.0004, .109)], M('rubber', '#1c1a17'), 9); lathe_n(B(0, -.006), (-1, 0, 0), [(.014, -.002), (.014, .008), (.006, .012), (.0004, .012)], STL, 6); rod(B(.34), B(.362), .005, REDP, 6)
    # chain and cable
    pts = lambda a, b, d, n: [tuple(lerp(p, q_, i / n) - (d * sin(PI * i / n) if k == 1 else 0) for k, (p, q_) in enumerate(zip(a, b))) for i in range(n + 1)]
    chain_(pts((-.052, ty - .040, H - .02), (-.050, ty - .030, tz - .165), .115, 10), M('metal', '#8a857b'), .0040, .030); tube([(-.050, ty - .030, tz - .165), (-.060, ty - .045, tz - .14), (-.050, ty - .062, tz - .125), (-.036, ty - .048, tz - .135)], .0055, STL, seg=6, res=3)
    tube([(-x0 + .02, bot + .02, zf - .05), (-x0 + .03, ya + .055, zf + .02), (-.115, ty + .055, H - .10), (-.088, ty + .062, H + .02), (-.100, ty + .120, H + .075), (-.082, ty + .150, H + .02), (-.075, ty + .105, H - .025), (-.074, ty + .072, H + .000)], .0078, M('rubber', '#1b1a18'), seg=7, res=4); lathe_n((-.074, ty + .092, H), (0, -1, 0), [(.012, 0), (.020, .006), (.020, .034), (.024, .036), (.024, .052), (.018, .054)], M('plastic', '#23211f'), 12); box((.056, .010, .060), (-.066, ty + .034, H), FRM, r=0); [box((.006, .020, .006), (-.074 + a, ty + .096, H + b), REDP, r=0) for a, b in ((.018, 0),)]
    # the wheel on its crank. LEG is where it is hinged
    px, py, pz = LEG(c); box((.080, .050, .050), (.082, py + .025, pz), FRM, r=.003); lathe_n((px, py - .012, pz), (0, 1, 0), [(.034, 0), (.036, .004), (.036, .066), (.034, .070), (.025, .070)], FRM, 14); tube([(px + .036, py + .02, pz), (px + .060, py + .02, pz), (px + .066, py + .02, pz + .035)], .006, STL, seg=6, res=2)
    with at('leg'):
        lathe_n((px, py - .10, pz), (0, 1, 0), [(.0205, 0), (.0245, .0), (.0245, .285), (.020, .292), (.012, .296), (.012, .325), (.0004, .326)], M('metal', '#9b968c'), 14); lathe_n((px, .155, pz), (0, 1, 0), [(.0195, 0), (.0195, py - .10 - .150)], STL, 12); lathe_n((px, py + .165, pz), (0, 1, 0), [(.028, 0), (.028, .020), (.024, .024)], M('part', '#a8362a'), 12)
        tube([(px, py + .218, pz), (px + .020, py + .222, pz), (px + .100, py + .222, pz)], .0065, STL, seg=6, res=2); lathe_n((px + .098, py + .222, pz), (0, 1, 0), [(.0055, -.002), (.012, .006), (.014, .03), (.012, .055), (.0004, .060)], M('wood', '#7a4a2c'), 9)
        box((.076, .008, .040), (px, .158, pz), IRN, r=0); [box((.006, .100, .034), (px + k * .036, .110, pz), IRN, r=0) for k in (1, -1)]; rod((px - .046, .078, pz), (px + .046, .078, pz), .007, STL, 7); lathe_n((px, .078, pz), (1, 0, 0), [(.030, -.028), (.060, -.028), (.074, -.018), (.078, 0), (.074, .018), (.060, .028), (.030, .028)], RUB, 20); lathe_n((px, .078, pz), (1, 0, 0), [(.0004, -.026), (.012, -.026), (.030, -.020), (.050, -.026), (.050, .026), (.030, .020), (.012, .026), (.0004, .026)], M('metal', '#8b867c'), 14)


def lamps(c, W, zb, cy, plate_, txt, xl):
    """a row of three lenses in a box with a peak, a red triangle, a number with its little lamp"""
    for k in (1, -1):
        n, P = face(((xl + .11, cy - .045, zb), (xl - .11, cy - .045, zb), (xl - .11, cy + .045, zb), (xl + .11, cy + .045, zb)), (0, 0, -1)) if k > 0 else face(((-xl + .11, cy - .045, zb), (-xl - .11, cy - .045, zb), (-xl - .11, cy + .045, zb), (-xl + .11, cy + .045, zb)), (0, 0, -1)); o = lambda u: u * k      # u > 0: outside on both
        side = -1 if k > 0 else -1; S_ = lambda u: -u * k                      # along the plate runs to -x
        blk(P, 0, .045, -.002, .205, .092, .034, M('rubber', '#232120'), bev=.008); lay(P, n, rc(0, .097, .215, .008, .002), .050, IRN)
        for u, w_, col, lit, nm in ((.062, .062, '#8d1f14', '#ff3b26', 'glow:tail'), (.0, .054, '#8d1f14', '#ff7a5a', 'glow:stop'), (-.060, .058, '#b5701f', None, None)):
            blk(P, S_(u), .045, .031, w_, .070, .017, M('plastic', col), bev=.006); [blk(P, S_(u) + a * w_ * .23, .045, .0475, .0035, .058, .0020, M('plastic', mix(col, '#ffffff', .18)), bev=.001) for a in (-1, 0, 1)]
            if nm: q = lambda a, b, s=0.: P(S_(u) + a, .045 + b, .0515 + s); skin(lambda i, j: q((i - .5) * (w_ - .012), (j - .5) * .058), 1, 1, tuple(n), M('glow', lit, nm))
        [lathe_n(P(a, .045 + b, .033), n, [(.004, 0), (.0035, .002), (.0004, .0022)], STL, 6) for a, b in ((-.096, .038), (.096, -.038))]
        T_ = lambda r_, h: [(P(S_(-.165) + r_ * sin(t), .040 + r_ * cos(t), h)) for t in (0, TAU / 3, 2 * TAU / 3)]; loft([T_(.048, -.002), T_(.048, .008), T_(.043, .010)], M('metal', '#8a857b')); loft([T_(.036, .008), T_(.036, .012), T_(.028, .014)], M('plastic', '#a3241a'))
    x, y = plate_; n, P = face(((x + .14, y - .05, zb), (x - .14, y - .05, zb), (x - .14, y + .05, zb), (x + .14, y + .05, zb)), (0, 0, -1)); lay(P, n, rc(0, .05, .27, .092, .006), .010, WHT, bolts=[(a * .122, .05) for a in (1, -1)], rad=.005, bmat=STL); letters(txt, P(0, .048, .0108), .062, M('matte', '#23211d'), (0, 180, 0), .0006, space=1.04); lay(P, n, rc(0, .106, .070, .014, .003), .040, IRN); lay(P, n, rc(0, .0975, .05, .004, .001), .034, M('plastic', '#d9cfa8'))


def ball_(c, cy, bot):
    """for the next one: a tongue of flat iron with a ball"""
    y, z = c['tow'][1], -c['L'] / 2 - .12; zb = c['bed']['z0']; sweep([(0, y - .052, z - .028), (0, y - .052, zb - .060), (0, bot - .010, zb - .004), (0, bot - .010, zb + .56)] if bot - y > .02 else [(0, y - .052, z - .028), (0, y - .052, zb + .52)], [(-.008, -.040), (.008, -.040), (.008, .040), (-.008, .040)], FRM, out=(0, 1, 0))
    lo = y - .046 if bot - y <= .02 else bot - .004; n = round((c['bed']['z1'] - zb) / .5); zc = lerp(zb, c['bed']['z1'], 1 / n); [box((.010, bot + .062 - lo, .060), (k * .0335, (bot + .062 + lo) / 2, zc - .004), FRM, r=0) for k in (1, -1)]
    if bot - y <= .02: [box((.010, bot - lo + .006, .13), (k * .0335, (bot + lo + .004) / 2, zb + .050), FRM, r=0) for k in (1, -1)]
    else: [loft([[(k * .0335 + o, y - .046, zb - .115), (k * .036 + o, y - .046, zb - .055), (k * .036 + o, bot - .004, zb + .005), (k * .036 + o, bot - .004, zb - .030)] for o in (-.004, .004)], FRM) for k in (1, -1)]
    lathe_n((0, y - .046, z), (0, 1, 0), [(.024, 0), (.024, .008), (.014, .014), (.013, .024), (.020, .030), (.0265, .044), (.026, .054), (.018, .066), (.008, .0725), (.0004, .073)], M('chrome', '#d8d6cf'), 14); lathe_n((0, y - .060, z), (0, -1, 0), [(.018, 0), (.018, .012), (.010, .012), (.010, .022), (.0004, .023)], STL, 6); [rivet((k * .026, y - .043, zb + .055), (0, 1, 0), .010, STL) for k in (1, -1)]


def common(id):
    global IRN, STL, RUB, FRM, WHT, REDP, RIM
    IRN = M('part', '#3d3934'); STL = M('metal', '#8f887c'); RUB = M('rubber', '#24221e'); FRM = M('part', '#57514a'); WHT = M('plastic', '#d6d0bb'); REDP = M('plastic', '#a92f20'); RIM = M('part', '#a49a82'); WV.IRN, WV.STL, WV.PA, WV.RUB, WV.BRS = IRN, STL, PA, RUB, M('metal', '#a8894e'); FO.IRN, FO.STL, FO.WELD = IRN, STL, M('part', '#4d453b')
    c = NUM['cars'][id]; b = c['bed']; return c, b['w'], b['z0'], b['z1'], b['y'], b['wall']


def tin(a, b, y, h, out, seams, dents=3):
    """a wall of tin from a to b (x, z), two swages pressed along it, seen from both sides, its top rolled round a wire"""
    a, b = v3([a[0], 0, a[1]]), v3([b[0], 0, b[1]]); o = v3([out[0], 0, out[1]]); L = float(np.linalg.norm(b - a)); m = unit(b - a)
    def f(u, v): s = .012 * sum(smooth(q - .080, q - .040, v) * smooth(q + .080, q + .040, v) for q in seams) - .005 * sum(math.exp(-((u - _h(i, L)) * L / .12) ** 2 - ((v - .75) / .3) ** 2) for i in range(dents)); return a + (b - a) * u + o * s + v3([0, y + h * v, 0])
    vs = sorted({0, 1, *[clamp(q + e) for q in seams for e in (-.080, -.040, .040, .080)]}); sheet(f, max(3, round(L / .22)), vs, tuple(o), PA(), r=.002, deep=.003, back=PA()); tube([tuple(a + v3([0, y + h, 0])), tuple((a + b) / 2 + v3([0, y + h - .003, 0])), tuple(b + v3([0, y + h, 0]))], .0125, PA(), seg=8, res=1); return f
def corners(W, zb, zf, y, hf, hb):
    """angle iron up every corner, a rubber buffer at the two behind"""
    with half():
        for z, d, h in ((zf, 1, hf), (zb, -1, hb)): sweep([(W / 2 + .011, y - .006, z + d * .011), (W / 2 + .011, y + h, z + d * .011)], [(-.048, -.005), (-.048, .0), (.0, .0), (.0, .043), (.005, .043), (.005, -.005)] if d > 0 else [(-.048, .005), (-.048, .0), (.0, .0), (.0, -.043), (.005, -.043), (.005, .005)], IRN, out=(1, 0, 0)); [(rivet((W / 2 + .015, y + e, z - d * .012), (1, 0, 0), .007, STL), rivet((W / 2 - .015, y + e, z + d * .015), (0, 0, d), .007, STL)) for e in ((.05, h - .05) if h > .2 else (h * .5,))]
        blk(face(((W / 2 - .01, y - .13, zb), (W / 2 - .07, y - .13, zb), (W / 2 - .07, y - .04, zb), (W / 2 - .01, y - .04, zb)), (0, 0, -1))[1], 0, .045, -.002, .050, .085, .030, RUB, bev=.010)
def latch(p, k, y):
    """a hook over a pin, its lever, the bit of chain that keeps the pin"""
    x, z = p; box((.008, .070, .10), (x, y, z + .06), IRN, r=0); [rivet((x + k * .004, y + e, z + .085), (k, 0, 0), .008, STL) for e in (-.020, .020)]; tube([(x + k * .012, y, z + .055), (x + k * .016, y + .014, z + .02), (x + k * .016, y + .014, z - .022), (x + k * .010, y - .004, z - .026)], .0062, STL, seg=6, res=2); loft([[(x + k * (.010 + o), y + a, z + b) for a, b in ((-.012, .050), (-.012, .075), (-.095, .068), (-.095, .056))] for o in (0, .006)], M('part', '#a8362a')); lathe_n((x + k * .008, y, z + .062), (k, 0, 0), [(.011, 0), (.011, .010), (.0004, .012)], STL, 7)


@car
def tagalong():
    c, W, zb, zf, y, h = common('tagalong'); t, cy, bot = chassis(c, W, zb, zf, y); planks(c, W - .02, zb + .006, zf - .006, y); drawbar(c, W, zf, y, bot); r = c['wheelR']; z = c['axles'][0][1]; axle(c, z, W, 0, r); xs = W / 2 - .040; hx = W / 2 + .020; ty = c['tow'][1]
    with half():
        spring(xs, z, .34, r + .062, bot - .040, 5, (1, 2), bot + .004); tin((W / 2, zb), (W / 2, zf), y - .004, h, (1, 0), (.22, .50, .78)); guard(.632, .832, [(z + .395 * cos(a), r + .395 * sin(a)) for a in span(-.02, PI + .02, 15)], W / 2 - .01, (z + .26, z - .26), bot, 0)
        for q in (zb + .05, -.60, .40, zf - .05):                                # stakes in their pockets
            sweep([(hx, t - .105, q), (hx, y + h - .014, q)], [(-.006, -.015), (.013, -.015), (.013, .015), (-.006, .015)], IRN, out=(1, 0, 0)); sweep([(hx, t - .095, q), (hx, t - .012, q)], [(-.034, -.030), (-.034, -.019), (-.017, -.019), (.016, -.019), (.016, .019), (-.017, .019), (-.034, .019), (-.034, .030), (.021, .030), (.021, -.030)][::-1], FRM, out=(1, 0, 0)); rivet((hx + .021, t - .054, q), (1, 0, 0), .010, STL); [rivet((hx + .013, y + h * e, q), (1, 0, 0), .009, STL) for e in (.17, .47, .80)]; lathe_n((hx, y + h - .014, q), (0, 1, 0), [(.012, 0), (.008, .004), (.0004, .005)], IRN, 6)
        for q in (-.88, .02, .82): tube([(W / 2 + .010, y + .075, q - .020), (W / 2 + .032, y + .070, q - .020), (W / 2 + .036, y + .045, q - .015), (W / 2 + .036, y + .045, q + .015), (W / 2 + .032, y + .070, q + .020), (W / 2 + .010, y + .075, q + .020)], .0055, STL, seg=6, res=2); box((.006, .045, .070), (W / 2 + .0165, y + .075, q), IRN, r=0)      # eyes for a rope
        latch((W / 2 + .019, zb + .012), 1, y + h * .80); chain_([(W / 2 + .016, y + h - .02, zb + .13), (W / 2 + .024, y + h * .30, zb + .115), (W / 2 + .020, y + .05, zb + .020)], STL, .0032, .024)
        lathe_n((W / 2 + .006, cy, .78), (1, 0, 0), [(.026, -.020), (.026, .004), (.022, .006), (.021, .004)], IRN, 12); lathe_n((W / 2 + .006, cy, .78), (1, 0, 0), [(.021, .004), (.010, .008), (.0004, .009)], M('plastic', '#b5701f'), 12)
    tin((-W / 2 + .010, zf), (W / 2 - .010, zf), y - .004, h + .10, (0, 1), (.20, .42, .64, .86), 2); f = tin((W / 2 - .010, zb), (-W / 2 + .010, zb), y - .004, h, (0, -1), (.13, .87), 0)
    [sweep([(x, y + .0, zf + .009), (x, y + h + .075, zf + .009)], [(-.004, -.020), (.010, -.012), (.010, .012), (-.004, .020)], PA(), out=(0, 0, 1)) for x in (-.46, -.12, .52)]
    for x in (-.40, 0, .40): lay(*face(((x + .1, y - .03, zb), (x - .1, y - .03, zb), (x - .1, y + .07, zb), (x + .1, y + .07, zb)), (0, 0, -1))[::-1], rc(0, .052, .050, .090, .010), .005, IRN, s=.0150, bolts=[(0, .070), (0, .035)], rad=.008, bmat=STL); rod((x - .045, y - .022, zb - .012), (x + .045, y - .022, zb - .012), .0085, STL, 8); box((.034, .040, .016), (x, y - .034, zb - .002), IRN, r=0)
    corners(W, zb, zf, y, h + .09, h - .012)
    letters('TAGALONG', (0, y + h * .50, zb - .0035), .115, WHT, (0, 180, 0), .0008, space=1.10); grab((-.06, y + h - .050, zb - .010), (.06, y + h - .050, zb - .010), (0, 0, -1), .030, .007)
    lamps(c, W, zb - .001, cy - .003, (0, cy - .004), 'TAG 05', .36); ball_(c, cy, bot)
    # a spare on the front wall; a box for the tools on the drawbar; a chock on a hook
    wheel((.24, y + .235, zf + .100), (0, 0, 1), .275, .135); lathe_n((.24, y + .235, zf + .008), (0, 0, 1), [(.060, 0), (.060, .010), (.018, .014), (.018, .125), (.034, .126), (.034, .136), (.012, .142), (.0004, .143)], IRN, 12); tube([(.24 - .050, y + .235, zf + .140), (.24 + .050, y + .235, zf + .140)], .007, STL, seg=6, res=1)
    bx = lambda a, b, d: (-.02 + a, ty + .040 + b, zf + .285 + d); BOX = M('paint', lambda p, n: mix('#ffffff', '#6b5a42', st3(noise(p[0] * 9, p[1] * 9, p[2] * 9)) * .8)); loft([[bx(a, .0, d) for a, d in round_rect(.36, .17, .012, 2)], [bx(a, .120, d) for a, d in round_rect(.36, .17, .012, 2)]], BOX); loft([[bx(a, e, d) for a, d in round_rect(.374 - s, .184 - s, .014, 2)] for e, s in ((.110, 0), (.140, 0), (.150, .02))], BOX); [box((.030, .050, .008), bx(k * .11, .110, .096), IRN, r=0) for k in (1, -1)]; [lathe_n(bx(k * .11, .095, .100), (0, 0, 1), [(.008, 0), (.007, .004), (.0004, .005)], STL, 7) for k in (1, -1)]; tube([bx(-.05, .148, 0), bx(-.045, .172, 0), bx(.045, .172, 0), bx(.05, .148, 0)], .006, IRN, seg=6, res=2); [sweep([bx(k * .15, -.003, -.10), bx(k * .15, -.003, .10)], [(-.004, -.014), (.004, -.014), (.004, .014), (-.004, .014)], FRM, out=(0, 1, 0)) for k in (1, -1)]
    # rope on a hook, a tarpaulin rolled up below the front edge, a plate that says how much
    RO = M('matte', '#a28c5c'); rx, ryy, rz = -.36, y + .20, zf + .020; [tube([(rx + (.085 + .006 * _h(j, 1)) * cos(q_ + j) , ryy - .02 + (.115 + .008 * _h(j, 2)) * sin(q_ + j), rz + .010 + j * .011) for q_ in span(0, TAU, 17)[:-1]], .0078, RO, seg=6, res=1, closed=True) for j in range(4)]; tube([(rx - .012, ryy + .085, rz - .012), (rx - .012, ryy + .083, rz + .055), (rx - .012, ryy + .104, rz + .062)], .006, IRN, seg=6, res=2); tube([(rx + .012, ryy + .11, rz + .05), (rx + .018, ryy + .06, rz + .058), (rx + .005, ryy - .10, rz + .056), (rx - .015, ryy - .165, rz + .050)], .0078, RO, seg=6, res=3); tube([(rx + .0 + .024 * cos(q_), ryy + .062, rz + .028 + .034 * sin(q_)) for q_ in span(0, TAU, 9)[:-1]], .0075, RO, seg=6, res=1, closed=True)
    n, P = face(((-.17, y + .1, zf + .010), (-.05, y + .1, zf + .010), (-.05, y + .3, zf + .010), (-.17, y + .3, zf + .010)), (0, 0, 1)); lay(P, n, rc(-.18, .185, .15, .085, .006), .004, M('metal', '#b9b2a0'), s=.0155, bev=.001, bolts=[(-.18 + a * .066, .185 + b * .034) for a in (1, -1) for b in (1, -1)], rad=.004); letters('750 KG', P(-.18, .198, .0198), .030, M('matte', '#23211d'), (0, 0, 0), .0012); [box((.10 - .03 * i, .0035, .0032), P(-.18, .172 - i * .011, .0198), M('matte', '#23211d'), r=0) for i in range(2)]
    CH = M('plastic', '#c79a35')
    for k in (1, -1): loft([[(k * (W / 2 - .19) + a, bot - .012 + b, .64 + e) for b, e in ((.0, -.06), (.0, .05), (-.085, .05), (-.065, .02), (-.030, -.03))] for a in (-.035, .035)], CH); box((.090, .008, .020), (k * (W / 2 - .19), bot - .018, .67), IRN, r=0); [box((.006, .090, .020), (k * (W / 2 - .19) + s * .042, bot + .022, .67), IRN, r=0) for s in (1, -1)]; box((.20, .006, .030), (k * (W / 2 - .115), bot + .062, .67), IRN, r=0)
    rod((0, ty - .044, c['tow'][2] - .49), (0, r + .098, z + .26), .006, STL, 7); box((.14, .008, .026), (0, r + .098, z + .245), IRN, r=0)


@car
def longhaul():
    c, W, zb, zf, y, h = common('longhaul'); t, cy, bot = chassis(c, W, zb, zf, y); planks(c, W - .02, zb + .006, zf - .006, y); drawbar(c, W, zf, y, bot); r = c['wheelR']; z1, z2 = c['axles'][0][1], c['axles'][1][1]; zm = (z1 + z2) / 2; xs = W / 2 - .040; hx = W / 2 + .020; ty = c['tow'][1]; axle(c, z1, W, 0, r); axle(c, z2, W, 0, r); q = r + .058; e = bot - .050
    with half():
        spring(xs, z1, .31, q, e, 5, (1, 0), bot + .004); spring(xs, z2, .31, q, e, 5, (0, 2), bot + .004)
        for s in (1, -1): loft([[(xs + s * .036 + o, a, zm + b) for a, b in ((e + .030, -.05), (e - .012, -.088), (e + .022, -.088), (e + .062, 0), (e + .022, .088), (e - .012, .088), (e + .030, .05))] for o in (-.004, .004)], IRN); loft([[(xs + s * .046 + o, a, zm + b) for a, b in ((e + .020, -.022), (e + .020, .022), (bot + .004, .07), (bot + .004, -.07))] for o in (-.004, .004)], FRM)      # between the two axles: a rocker that shares the load
        lathe_n((xs - .060, e + .042, zm), (1, 0, 0), [(.0004, 0), (.016, .0), (.016, .010), (.011, .012), (.011, .108), (.016, .110), (.016, .120), (.0004, .121)], STL, 8)
        tin((W / 2, zb), (W / 2, zf), y - .004, h, (1, 0), (.42,), 5)
        R = r + .068; guard(.812, 1.022, [(z1 + R * cos(a), r + R * sin(a)) for a in span(.0, PI / 2 - .12, 8)] + [(z2 + R * cos(a), r + R * sin(a)) for a in span(PI / 2 + .12, PI, 8)], W / 2 - .01, (z1 + .24, zm, z2 - .24), bot, 0)
        for i in range(7):
            q_ = lerp(zb + .06, zf - .06, i / 6); sweep([(hx, t - .105, q_), (hx, y + h - .006, q_)], [(-.006, -.032), (-.006, -.020), (.012, -.020), (.012, .020), (-.006, .020), (-.006, .032), (.018, .032), (.018, -.032)][::-1], FRM, out=(1, 0, 0)); box((.030, .080, .058), (W / 2 + .003, t - .060, q_), FRM, r=0); [rivet((hx + .018, a, q_), (1, 0, 0), .009, STL) for a in (t - .080, t - .025, y + h * .62)]
        for i in range(6): q_ = lerp(zb + .06, zf - .06, (i + .5) / 6); box((.012, .055, .080), (W / 2 - .007, t - .040, q_), IRN, r=0); [rivet((W / 2 - .001, t - .040, q_ + d), (1, 0, 0), .007, STL) for d in (-.028, .028)]; tube([(W / 2 + .004, t - .030, q_ - .024), (W / 2 + .010, t - .044, q_ - .030), (W / 2 + .018, t - .078, q_ - .018), (W / 2 + .018, t - .078, q_ + .018), (W / 2 + .010, t - .044, q_ + .030), (W / 2 + .004, t - .030, q_ + .024)], .0062, STL, seg=6, res=2, closed=True); sweep([(W / 2 + .002, t - .026, q_ - .020), (W / 2 + .002, t - .026, q_ + .020)], [(-.006, -.010), (.014, -.008), (.014, .008), (-.006, .010)], IRN, out=(1, 0, 0))      # rings to lash to
        for q_ in (1.48, -1.30): lathe_n((W / 2 + .004, cy - .012, q_), (1, 0, 0), [(.030, -.018), (.030, .006), (.026, .008), (.025, .005)], IRN, 12); lathe_n((W / 2 + .004, cy - .012, q_), (1, 0, 0), [(.025, .005), (.018, .013), (.0004, .016)], M('plastic', '#b5701f'), 12); lathe_n((W / 2 + .004, cy - .012, q_), (1, 0, 0), [(.0245, .0075), (.018, .0155), (.0004, .0185)], M('glow', '#ffb040', 'glow:tail'), 12)      # side lamps
        latch((W / 2 + .019, zb + .012), 1, y + h * .74); chain_([(W / 2 + .016, y + h - .02, zb + .20), (W / 2 + .026, y + .06, zb + .13), (W / 2 + .018, y + .07, zb + .03)], STL, .0032, .024)
    for z, d in ((zf, 1), (zb, -1)): tin((-W / 2 + .010, z) if d > 0 else (W / 2 - .010, z), (W / 2 - .010, z) if d > 0 else (-W / 2 + .010, z), y - .004, h, (0, d), (.42,), 0)
    for x in (-.43, .43): n, P = face(((x + .1, y - .03, zb), (x - .1, y - .03, zb), (x - .1, y + .07, zb), (x + .1, y + .07, zb)), (0, 0, -1)); lay(P, n, rc(0, .052, .050, .090, .010), .005, IRN, s=.0150, bolts=[(0, .070), (0, .035)], rad=.008, bmat=STL); rod((x - .045, y - .022, zb - .012), (x + .045, y - .022, zb - .012), .0085, STL, 8); box((.034, .040, .016), (x, y - .034, zb - .002), IRN, r=0)
    corners(W, zb, zf, y, h - .008, h - .012)
    letters('LONGHAUL', (0, y + h * .42, zb - .0125), .085, WHT, (0, 180, 0), .0008, space=1.14)
    # the head board: a hoop of tube, four boards, a net of rods; before it a winch with its rope
    zh = zf - .035; TB = M('part', '#5d574f'); tube([(-W / 2 + .045, t - .06, zh), (-W / 2 + .045, y + .56, zh), (-W / 2 + .13, y + .645, zh), (W / 2 - .13, y + .645, zh), (W / 2 - .045, y + .56, zh), (W / 2 - .045, t - .06, zh)], .021, TB, seg=10, res=1, smooth_=False); [tube([(-W / 2 + .05, y + a, zh), (W / 2 - .05, y + a, zh)], .014, TB, seg=8, res=1) for a in (.20, .44)]; [rod((x, y + .20, zh), (x, y + .645, zh), .008, TB, 7) for x in span(-.56, .56, 9)]
    for i, a in enumerate((.265, .385, .505)): box((W - .16, .092, .022), (.004 * (i - 1), y + a, zh - .023), M('wood', ('#82694a', '#6a5842', '#8c7656')[i]), (0, 0, .3 * (i - 1)), r=.003); [rivet((k * (W / 2 - .13), y + a + e_, zh - .034), (0, 0, -1), .008, STL) for k in (1, 0, -1) for e_ in (-.022, .022)]
    with half(): sweep([(W / 2 - .045, y + .42, zh + .012), (W / 2 - .045, y + .02, zf + .16)], [(-.012, -.014), (.012, -.014), (.012, .014), (-.012, .014)], FRM, out=(0, 0, 1)); box((.05, .05, .17), (W / 2 - .045, y - .005, zf + .09), FRM, r=0)
    wx, wy, wz = .04, y + .30, zf + .105; [loft([[(wx + k * .075 + o, wy + a, wz + b) for a, b in ((-.105, -.135), (-.105, .05), (.03, .075), (.075, .03), (.075, -.05), (-.04, -.135))] for o in (-.0035, .0035)], M('paint', '#ffffff')) for k in (1, -1)]; lathe_n((wx - .072, wy, wz), (1, 0, 0), [(.066, 0), (.066, .006), (.032, .008), (.032, .136), (.066, .138), (.066, .144)], STL, 16); [ring(.036 + .010 * (j % 2), .0062, (wx - .055 + j * .0115, wy, wz), M('metal', '#7a7164'), 'x', seg=14, n=5) for j in range(10)]
    lathe_n((wx - .096, wy, wz), (1, 0, 0), [(.0004, 0), (.013, 0), (.013, .20), (.0004, .20)], STL, 9); GE = lambda r0, r1, n, o: [(wx + .088 + o, wy + r_ * cos(a), wz + r_ * sin(a)) for i in range(n) for r_, a in ((r1, i / n * TAU), (r1, (i + .4) / n * TAU), (r0, (i + .5) / n * TAU), (r0, (i + .9) / n * TAU))]; loft([GE(.058, .066, 16, -.004), GE(.058, .066, 16, .004)], STL); loft([[(wx + .106 + o, wy + a, wz + b) for a, b in ((-.018, -.015), (-.018, .015), (.170, .012), (.170, -.012))] for o in (-.004, .004)], IRN); lathe_n((wx + .106, wy + .155, wz), (1, 0, 0), [(.006, 0), (.006, .02), (.014, .022), (.016, .06), (.013, .105), (.0004, .108)], M('wood', '#7a4a2c'), 9); loft([[(wx + .070 + o, wy + a, wz + b) for a, b in ((.072, .020), (.086, .010), (.100, .055), (.080, .060))] for o in (.012, .022)], REDP)
    tube([(wx + .02, wy + .040, wz - .02), (wx + .02, wy + .06, zh - .06), (wx + .06, y + .12, zh - .09)], .0058, M('metal', '#7a7164'), seg=5, res=2); tube([(wx + .06, y + .12, zh - .09), (wx + .058, y + .085, zh - .085), (wx + .040, y + .060, zh - .095), (wx + .060, y + .040, zh - .10), (wx + .082, y + .058, zh - .10), (wx + .076, y + .075, zh - .10)], .0085, REDP, seg=7, res=3); box((.20, .012, .19), (wx, wy - .108, wz - .042), FRM, r=0)
    # straps with their ratchets round the hoop, a plate that says how much, stripes for whoever comes from behind
    for x, q_, col in ((.50, .0, '#b5552a'), (.38, .3, '#3c5a6e')): SM = M('cloth', col); lathe_n((x - .022, y + .335, zh + .052), (1, 0, 0), [(.012, 0), (.040, .001), (.046, .003), (.046, .041), (.040, .043), (.012, .044)], SM, 14); sweep([(x, y + .375, zh + .040), (x, y + .458, zh + .020), (x, y + .464, zh), (x, y + .455, zh - .016)], [(-.0015, -.021), (.0015, -.021), (.0015, .021), (-.0015, .021)], SM, out=(0, .3, 1)); sweep([(x, y + .295, zh + .062), (x, y + .235, zh + .055), (x + .004, y + .150, zh + .050)], [(-.0015, -.021), (.0015, -.021), (.0015, .021), (-.0015, .021)], SM, out=(0, .3, 1)); [box((.004, .075, .034), (x + k * .026, y + .185, zh + .058), STL, r=0) for k in (1, -1)]; rod((x - .032, y + .165, zh + .058), (x + .032, y + .165, zh + .058), .008, STL, 7); rod((x - .030, y + .222, zh + .066), (x + .030, y + .222, zh + .066), .007, REDP, 7); tube([(x, y + .15, zh + .052), (x, y + .115, zh + .060), (x, y + .095, zh + .050), (x, y + .108, zh + .038)], .005, STL, seg=6, res=2)
    n, P = face(((.10, y + .02, zf + .006), (.40, y + .02, zf + .006), (.40, y + .14, zf + .006), (.10, y + .14, zf + .006)), (0, 0, 1)); lay(P, n, rc(.27, .062, .16, .085, .006), .004, M('metal', '#b9b2a0'), s=.0155, bev=.001, bolts=[(.27 + a * .070, .062 + b * .034) for a in (1, -1) for b in (1, -1)], rad=.004); letters('2000 KG', P(.27, .075, .0198), .030, M('matte', '#23211d'), (0, 0, 0), .0012); [box((.11 - .03 * i, .0035, .0032), P(.27, .049 - i * .011, .0198), M('matte', '#23211d'), r=0) for i in range(2)]
    for k in (1, -1):
        n, P = face(((k * .60 + .1, y + .02, zb - .001), (k * .60 - .1, y + .02, zb - .001), (k * .60 - .1, y + .12, zb - .001), (k * .60 + .1, y + .12, zb - .001)), (0, 0, -1)); lay(P, n, rc(0, .055, .20, .060, .004), .005, WHT, s=.0155, bev=.001); [lay(P, n, [(a - .022, .0255), (a + .002, .0255), (a + .022, .0845), (a - .002, .0845)], .004, REDP, s=.0200, bev=.0006) for a in (-.066, -.022, .022, .066)]
    # ramps, slid in under the tail and held by a bar
    for k in (1, -1):
        x = k * .345; ry = bot - .0565; [sweep([(x + s * .135, ry, zb + .02), (x + s * .135, ry, zb + 1.44)], [(-.024, -.006), (.024, -.006), (.024, .022), (.018, .022), (.018, 0), (-.018, 0), (-.018, .022), (-.024, .022)] if s < 0 else [(-.024, .006), (.024, .006), (.024, -.022), (.018, -.022), (.018, 0), (-.018, 0), (-.018, -.022), (-.024, -.022)][::-1], M('metal', '#a39d90'), out=(0, 1, 0)) for s in (1, -1)]
        [box((.258, .020, .030), (x, ry + .004, zb + .08 + i * .15), M('metal', '#a39d90'), r=0) for i in range(10)]; [loft([[(x + s * .11 + o, ry + a, zb + b) for a, b in ((-.022, .05), (.018, .05), (.024, -.018), (-.004, -.034), (-.004, -.020), (.010, -.012), (.004, .02), (-.022, .02))] for o in (-.006, .006)], IRN) for s in (1, -1)]; grab((x - .05, ry - .006, zb + .064), (x + .05, ry - .006, zb + .064), (0, 0, -1), .040, .007, REDP)
    for q_ in (zb + .53, zb + 1.06): tube([(-.56, bot + .064, q_), (-.56, bot - .090, q_), (.56, bot - .090, q_), (.56, bot + .064, q_)], .010, FRM, seg=7, res=1, smooth_=False); [rod((x, bot + .062, q_), (x, bot - .088, q_), .008, FRM, 6) for x in (-.14, .14)]
    with half(): tube([(.56, bot - .090, zb + .53), (.585, bot - .092, zb + .53), (.592, bot - .06, zb + .54)], .006, STL, seg=6, res=2); ring(.016, .004, (.592, bot - .045, zb + .54), STL, 'x', seg=9, n=4)
    lamps(c, W, zb - .001, cy - .003, (0, cy - .004), 'LNG 17', .51); ball_(c, cy, bot)
    # what rides along: a spare in front of the hoop, a step of tread plate with a can on it, a chest below the floor on each side
    sx, sy, sz = -.43, y + .365, zf + .105; wheel((sx, sy, sz), (0, 0, 1), .29, .135); [box((.034, .30, .012), (sx + e_, y + .32, zh + .019), IRN, r=0) for e_ in (-.07, .07)]; box((.20, .10, .010), (sx, sy, zh + .028), IRN, r=0); lathe_n((sx, sy, zh + .030), (0, 0, 1), [(.062, 0), (.062, .012), (.018, .016), (.018, .176), (.034, .177), (.034, .187), (.012, .193), (.0004, .194)], IRN, 12); tube([(sx - .055, sy, zh + .212), (sx + .055, sy, zh + .212)], .007, STL, seg=6, res=1)
    TP = M('metal', '#8d887d'); XQ = lambda z_: lerp(.060, W / 2 - .11, clamp((c['tow'][2] - .44 - z_) / (c['tow'][2] - .54 - zf + .34))) + .030; YP = max(ty, bot - .037) + .040; za, zc_ = zf + .012, zf + .335; loft([[(XQ(za), a, za), (XQ(zc_), a, zc_), (-XQ(zc_), a, zc_), (-XQ(za), a, za)] for a in (YP - .006, YP)], TP)
    for i in range(7):
        for j in range(-9, 10):
            px_, pz_ = j * .052 + (i % 2) * .026, za + .030 + i * .044
            if abs(px_) < XQ(pz_ + .02) - .024: s_ = 1 if (i + j) % 2 else -1; loft([[(px_ + a, YP + h_, pz_ + b * s_) for a, b in ((-.013 * k_, -.010 * k_), (-.009 * k_, -.013 * k_), (.013 * k_, .010 * k_), (.009 * k_, .013 * k_))][::s_] for h_, k_ in ((-.001, 1), (.0028, .7))], TP)
    with half(): sweep([(XQ(za) - .002, YP - .0155, za), (XQ(zc_) - .002, YP - .0155, zc_)], [(-.012, -.004), (.012, -.004), (.012, .004), (-.012, .004)], FRM, out=(0, 1, 0))
    cx, cz_ = .235, zf + .150; CAN = M('plastic', lambda p, n: mix('#a5301f', '#5a4030', st3(noise(p[0] * 12, p[1] * 12, p[2] * 12)) * .55)); S_ = lambda h_, k=1., dx=0.: [(cx + a * k + dx, YP + h_, cz_ + b * k) for a, b in round_rect(.29, .135, .030, 3)]; loft([S_(.003, .95), S_(.012), S_(.155), S_(.160, 1.015), S_(.172, 1.015), S_(.177), S_(.290), S_(.318, .93), S_(.326, .84)], CAN, sharp=40); [tube([(cx - .085, YP + .322, cz_ + e_), (cx - .078, YP + .365, cz_ + e_), (cx + .045, YP + .365, cz_ + e_), (cx + .052, YP + .322, cz_ + e_)], .0075, CAN, seg=6, res=2) for e_ in (-.036, 0, .036)]; lathe_n((cx + .098, YP + .315, cz_), (.35, 1, 0), [(.026, 0), (.024, .026), (.030, .028), (.030, .042), (.022, .047), (.0004, .048)], STL, 12)
    with_ = lambda s_: [tube([(cx + s_ * a, YP + b, cz_ + .0665), (cx - s_ * a, YP + b2, cz_ + .0665)], .007, CAN, seg=5, res=1) for a, b, b2 in ((.095, .195, .285),)]; with_(1); with_(-1); letters('FUEL', (cx, YP + .083, cz_ + .0674), .070, WHT, (0, 0, 0), .0016, space=1.12)
    SB = M('cloth', '#4d4a3c'); sweep([(cx + a * 1.03, YP + .166, cz_ + b * 1.04) for a, b in round_rect(.29, .135, .030, 3)], [(-.002, -.012), (.002, -.012), (.002, .012), (-.002, .012)], SB, out=lambda i, p: (p[0] - cx, 0, p[2] - cz_), closed=True, sharp=30); box((.036, .032, .008), (cx + .10, YP + .166, cz_ + .073), STL, r=0); [box((.012, .172, .020), (cx + k * .156, YP + .086, cz_), IRN, r=0) for k in (1, -1)]
    for k in (1, -1):
        BX = lambda a, b, d, k=k: (k * (W / 2 - .13) + a, bot - .012 + b, 1.02 + d); S_ = lambda g_, b: [BX(a, b, d) for a, d in round_rect(.21 - g_, .46 - g_, .015, 2)]; loft([S_(.012, -.200), S_(0, -.192), S_(0, 0)], PA()); lid = [[(k * (W / 2 - .024 + o), bot - .110 + a, 1.02 + b) for a, b in rc(0, 0, .160 - e_, .42 - e_, .012)] for o, e_ in ((-.002, 0), (.006, 0), (.009, .008))]; loft(lid, PA()); [box((.012, .040, .024), (k * (W / 2 - .012), bot - .040, 1.02 + d), IRN, r=0) for d in (-.13, .13)]; tube([(k * (W / 2 - .014), bot - .135, .98), (k * (W / 2 + .004), bot - .140, .985), (k * (W / 2 + .004), bot - .140, 1.055), (k * (W / 2 - .014), bot - .135, 1.06)], .005, STL, seg=6, res=2); [box((.18, .012, .030), BX(0, .004, d), FRM, r=0) for d in (-.17, .17)]
    CH = M('plastic', '#c79a35'); [(loft([[(k * (W / 2 - .15) + a, bot - .006 + b, -1.12 + e_) for b, e_ in ((.0, -.06), (.0, .05), (-.085, .05), (-.065, .02), (-.030, -.03))] for a in (-.035, .035)], CH)) for k in ()]
    rod((0, ty - .044, c['tow'][2] - .49), (0, r + .098, z1 + .26), .006, STL, 7); [box((.14, .008, .026), (0, r + .098, z_ + .245), IRN, r=0) for z_ in (z1, z2)]; rod((0, r + .098, z1 + .245), (0, r + .098, z2 + .245), .006, STL, 7)


if __name__ == '__main__': run()
