"""The machines of a cargo depot, second half: the box that eats scrap (src/art/depot/scrapbox.js, also in garages) and the robot's shop with its arm (src/art/depot/shop.js). Shapes: site_depotmach.py

What the numbers must keep to: the shapes of `sellbox` and `vend` in src/mods/cargo.js, VEND and armTo() in shop.js.
"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_depotmach import *
SETS['_'].clear()
OLIVE, RUST = '#77713f', '#7a4a2c'
S_ = lambda s, a, b: sorted((s * a, s * b))


# ------------------------------------------------------------------ SCRAP ONLY. Origin on the floor in the middle, the front looks to +z
TX, TZ, TY = .78, .69, 1.055                                            # the rim
BX, BZ, BY = .66, .30, .625                                             # the mouth over the rollers
@part
def scrap():
    c, d, k, s, y, ink = M('steel', OLIVE), M('steel', '#45443f'), M('plain', '#14120f'), M('bare', WORN), M('steel', YEL), M('steel', INK); dull = M('bare', '#7c7a72')
    # the funnel: four plates, inside worn bright where things slide down
    def wall(a0, a1, b0, b1, n, w):                                     # a0 a1: the corners at the rim, b0 b1: at the mouth
        a0, a1, b0, b1 = map(v3, (a0, a1, b0, b1)); q = lambda u, v: (b0 * (1 - u) + b1 * u) * (1 - v) + (a0 * (1 - u) + a1 * u) * v; U = span(0, 1, 6); H = [.42, .60, .34, .66, .46, .70, .40]
        patch([([q(U[i], H[i]), q(U[i + 1], H[i + 1]), q(U[i + 1], 1), q(U[i], 1)], n) for i in range(6)], c, 5); patch([([q(U[i], 0), q(U[i + 1], 0), q(U[i + 1], H[i + 1]), q(U[i], H[i])], n) for i in range(6)], dull, 5)
        o = -unit(v3(n)) * .016; patch([([p + o for p in (b0, b1, a1, a0)], -v3(n))], c)
    for e in (-1, 1):
        wall((-TX, TY, e * TZ), (TX, TY, e * TZ), (-BX, BY, e * BZ), (BX, BY, e * BZ), (0, TZ - BZ, -e * (TY - BY)), 6); wall((e * TX, TY, -TZ), (e * TX, TY, TZ), (e * BX, BY, -BZ), (e * BX, BY, BZ), (-e * (TY - BY), TX - BX, 0), 6)
        for x in (-.42, .42):                                           # ribs that hold it from below
            L = [(1.02, .665), (.66, .335), (.50, .43), (.60, .52)]; patch([([(x + i * .012, a, e * b) for a, b in L], (i, 0, 0)) for i in (-1, 1)] + [([(x - .012, *m), (x + .012, *m), (x + .012, *n), (x - .012, *n)], (0, -1, e)) for m, n in [((L[2][0], e * L[2][1]), (L[3][0], e * L[3][1])), ((L[3][0], e * L[3][1]), (L[0][0], e * L[0][1]))]], c, 20)
        L = [(.765, 1.02), (.675, .66), (.60, .48), (.66, .50)]; patch([([(e * a, b, i * .012) for a, b in L], (0, 0, i)) for i in (-1, 1)] + [([(e * L[2][0], L[2][1], -.012), (e * L[2][0], L[2][1], .012), (e * L[3][0], L[3][1], .012), (e * L[3][0], L[3][1], -.012)], (e, -1, 0)), ([(e * L[3][0], L[3][1], -.012), (e * L[3][0], L[3][1], .012), (e * L[0][0], L[0][1], .012), (e * L[0][0], L[0][1], -.012)], (e, -1, 0))], c, 20)
    # the rim: an angle turned outwards, stripes on its upper side and its edge
    o, r = .055, .05
    for e in (-1, 1):
        stripes(-TX - o, TX + o, 0, 1, lambda x, v: (clamp(x, -TX - o * v, TX + o * v), TY + .012, e * (TZ + o * v)), (0, 1, 0), y, ink, .145, .05); stripes(-TX - o, TX + o, 0, r, lambda x, v: (x, TY + .012 - r + v, e * (TZ + o)), (0, 0, e), y, ink, .145, .9 * e)
        patch([([(e * (TX + o * v), TY + .012, w * (TZ + o * v)) for v, w in ((0, -1), (1, -1), (1, 1), (0, 1))], (0, 1, 0)), ([(e * (TX + o), TY + .012 - r, -TZ - o), (e * (TX + o), TY + .012, -TZ - o), (e * (TX + o), TY + .012, TZ + o), (e * (TX + o), TY + .012 - r, TZ + o)], (e, 0, 0)), ([(e * TX, TY - .005, -TZ), (e * TX, TY + .012, -TZ), (e * TX, TY + .012, TZ), (e * TX, TY - .005, TZ)], (-e, 0, 0))], y, 20)
        patch([([(-TX, TY - .005, e * TZ), (TX, TY - .005, e * TZ), (TX, TY + .012, e * TZ), (-TX, TY + .012, e * TZ)], (0, 0, -e))], y)
    # what stands under it: a thick box with four legs of angle steel, its floor dark under the rollers
    crate(-.60, .60, .13, BY + .01, -.43, .43, d, 'LRFK'); patch([([(-.60, .44, -.43), (.60, .44, -.43), (.60, .44, .43), (-.60, .44, .43)], (0, 1, 0))], k); crate(-.69, .69, .0, .13, -.50, .50, M('steel', DARK), 'LRTFK')
    for e in (-1, 1): patch([([(-.60, BY + .01, e * .30), (.60, BY + .01, e * .30), (.60, BY + .01, e * .43), (-.60, BY + .01, e * .43)], (0, 1, 0))], d)
    for e in (-1, 1):
        for i in (-1, 1): crate(*S_(e, .575, .625), .13, .74, *S_(i, .405, .455), c, 'LRFKT')
        crate(*S_(e, .52, .592), .55, .78, -.29, .29, d, 'LRT')                                        # the cheeks the rollers turn in
    for a, b in ((-.36, -.02), (.06, .40)): crate(a, b, .22, .50, .43, .442, c, 'LRTBF', c=.008)           # two lids to get at what is stuck
    for x in (-.33, -.05, .09, .37): stud((x, .25, .442), (0, 0, 1), .014, s, 5); stud((x, .47, .442), (0, 0, 1), .014, s, 5)
    # the drive on the right: gear box, motor, a belt under a guard
    i, g2 = M('steel', '#5d5b55'), M('steel', '#56707c'); crate(.625, .86, .30, .62, -.20, .20, i, 'RTBFK'); crate(.60, .90, .13, .175, -.24, .30, d, 'LRTFK'); turned([(.11, .86), (.095, .895), (.05, .90)], (0, .50, -.02), i, 'x', 10, 30)
    turned([(0, -.06), (.085, -.05), (.10, -.03), (.10, .16), (.06, .18)], (.76, .275, .12), g2, 'z', 10, 30); crate(.72, .80, .36, .42, .13, .23, d, 'LRTFK'); w0, w1 = .905, .965; A = [(.13 * cos(a) + .02, .50 + .13 * sin(a)) for a in span(0, PI, 5)] + [(-.02 + .09 * cos(a) - .0, .255 + .09 * sin(a)) for a in span(PI, TAU, 4)]; n = len(A); m = v3([0, .38, 0])      # (z, y) seen from the right
    B = [(z_ * .86, .38 + (y_ - .38) * .92) for z_, y_ in A]; o_ = M('steel', ORANGE); patch([([(w1, y_, -z_) for z_, y_ in B], (1, 0, 0))] + [q for a in range(n) for b in [(a + 1) % n] for v in [v3([0, (A[a][1] + A[b][1]) / 2 - .38, -(A[a][0] + A[b][0]) / 2])] for q in (([(w0, A[a][1], -A[a][0]), (w0, A[b][1], -A[b][0]), (w1 - .012, A[b][1], -A[b][0]), (w1 - .012, A[a][1], -A[a][0])], v), ([(w1 - .012, A[a][1], -A[a][0]), (w1 - .012, A[b][1], -A[b][0]), (w1, B[b][1], -B[b][0]), (w1, B[a][1], -B[a][0])], v + v3([.1, 0, 0])))], o_, 40)
    for j in range(4): crate(w1 - .002, w1 + .0085, .42 + j * .035, .433 + j * .035, -.075, .035, k, 'R')
    # the sign: two posts behind, a frame round it, the counter in a window of its own
    for e in (-1, 1): crate(*S_(e, .60, .67), .0, 2.20, -.875, -.815, M('steel', '#5e625c'), 'LRTFK'); crate(*S_(e, .56, .71), 0, .03, -.93, -.76, d, 'LRTFK'); pipe([(e * .635, .30, -.815), (e * .635, .46, -.43)], .018, d, 4, False); pipe([(e * .635, 1.35, -.82), (e * .635, 1.02, -.715)], .016, d, 4, False)
    crate(-.75, .75, 1.49, 2.23, -.815, -.752, M('sheet', '#37342f'), 'LRTBFK')
    for a, b, v, h in ((-.78, .78, 2.20, 2.245), (-.78, .78, 1.475, 1.52)): crate(a, b, v, h, -.83, -.715, c, 'LRTBFK')
    for e in (-1, 1): crate(*S_(e, .74, .785), 1.52, 2.20, -.83, -.715, c, 'LRFK')
    frame4(-.20, .20, 1.615, 1.745, -.752, .03, .034, s); crate(-.69, .69, 1.775, 1.79, -.752, -.735, d, 'TBF')
    pipe(bow([(.78, .62, -.10), (.80, .78, -.45), (.74, 1.05, -.80), (.70, 1.55, -.88)], 3), .016, M('plastic', '#1b1918'), 4, False)


@part
def teeth():                                                            # one roller, along z, turns about it. The other one sits half a tooth further, so that they bite between each other
    c, d, t = M('steel', '#34322e'), M('bare', '#77736a'), M('bare', '#b3afa5'); turned([(.108, -.60), (.108, .52)], (0, 0, 0), c, 'z', 9, 60); n = 6; p = 1.02 / n
    for i in range(n):
        z = -.51 + (i + .25) * p; w = p * .21; turned([(.108, z - w), (.134, z - w * .8), (.134, z + w * .8), (.108, z + w)], (0, 0, 0), d, 'z', 9, 40)
        for j in range(4):                                              # hooked teeth
            a = j / 4 * TAU + i * .55; q = lambda r, b, v: (r * cos(a + b), r * sin(a + b), z + v); A, B, C_ = .128, .172, w * .62
            patch([([q(A, -.42, -C_), q(A, -.42, C_), q(B, 0, C_ * .7), q(B, 0, -C_ * .7)], (cos(a - .3), sin(a - .3), 0)), ([q(A, .10, -C_), q(A, .10, C_), q(B, 0, C_ * .7), q(B, 0, -C_ * .7)], (-sin(a), cos(a), 0)), ([q(A, -.42, C_), q(A, .10, C_), q(B, 0, C_ * .7)], (0, 0, 1)), ([q(A, -.42, -C_), q(A, .10, -C_), q(B, 0, -C_ * .7)], (0, 0, -1))], t, 20)


# ------------------------------------------------------------------ the shop. Origin on the floor, x 0 its middle, the customer stands at +z. The goods: see VEND (shelf j ends at 1.721 - .52 j)
W, TOPS = 3.3, [1.721 - .52 * j for j in range(3)]
h1 = lambda k, s=0: (math.sin(k * 127.1 + s * 311.7) * 43758.5453) % 1
WOODS = ('#8b7354', '#7d6142', '#94795a', '#6e5236', '#84694a')
def tinwall(z0, z1, x, y0, y1, n, mat, e):                              # corrugated sheet along z, seen from -e
    p = (z1 - z0) / n; L = []
    for i in range(n): a = z0 + i * p; L += [(a, 0), (a + p * .32, 0), (a + p * .44, .03), (a + p * .84, .03), (a + p * .96, 0)]
    L.append((z1, 0)); patch([([(x - e * d0, y0, a), (x - e * d1, y0, b), (x - e * d1, y1, b), (x - e * d0, y1, a)], (-e, 0, 0)) for (a, d0), (b, d1) in zip(L, L[1:])] + [([(x + e * .012, y0, z0), (x + e * .012, y0, z1), (x + e * .012, y1, z1), (x + e * .012, y1, z0)], (e, 0, 0))], mat, 20)


@part
def shop():
    tin, rust, st, b, d, k = M('sheet', '#6d7468'), M('steel', RUST), M('steel', '#5b6058'), M('bare', WORN), M('steel', DARK), M('plain', '#16130f')
    crate(-1.68, 1.68, 0, .10, -.47, 1.05, M('concrete', '#958e82'), 'LRTFK')
    # walls of tin. One sheet was not enough
    ribs(3.24, 2.28, .2, .03, mat=tin, at_=(0, .10, -.44)); ribs(.80, .98, .2, .03, mat=M('sheet', '#7b5a41'), at_=(.02, 1.34, -.424)); ribs(.60, .70, .2, .03, mat=M('sheet', '#5f6f73'), at_=(-1.22, .74, -.424))
    for e in (-1, 1): tinwall(-.44, .95, e * 1.645, .10, 2.38, 7, tin, e)
    # the frame: posts, beams, knees
    for e in (-1, 1):
        post((e * 1.60, .10, .98), (e * 1.60, 2.43, .98), .09, .09, rust, .012, caps='b'); crate(*S_(e, 1.53, 1.67), .10, .118, .91, 1.05, d, 'LRTF'); post((e * 1.60, 2.38, -.44), (e * 1.60, 2.38, .94), .05, .05, rust, .008)
        patch([([(e * 1.56, 2.10, z), (e * 1.56, 2.34, z), (e * 1.32, 2.34, z)], (0, 0, z - .98)) for z in (.955, 1.0)] + [([(e * 1.56, 2.10, .955), (e * 1.56, 2.10, 1.0), (e * 1.32, 2.34, 1.0), (e * 1.32, 2.34, .955)], (-e, -1, 0))], rust, 20)
    post((-1.56, 2.38, .98), (1.56, 2.38, .98), .09, .09, rust, .012, (0, 1, 0))
    # racks: uprights, boards, a lip of steel in front that carries the prices
    for x in (-1.36, -.68, 0, .68, 1.34):
        for z in (-.375, .055): crate(x - .020, x + .020, .10, 2.16, z - .020, z + .020, st, 'LRTF')
    for j, t in enumerate(TOPS + [.33]):
        for i, (z0, z1) in enumerate(((-.345, -.215), (-.205, -.075), (-.065, .075))): crate(-1.385 + h1(i, j) * .02, 1.366 - h1(j, i + 3) * .02, t - .030, t - h1(i + j * 3, 5) * .004, z0, z1, M('wood', WOODS[(i * 2 + j) % 5], 'r'), 'LRTBF')
        if j < 3: patch([([(-1.39, t - .062, .092), (1.375, t - .062, .092), (1.375, t + .012, .092), (-1.39, t + .012, .092)], (0, 0, 1)), ([(-1.39, t + .012, .080), (1.375, t + .012, .080), (1.375, t + .012, .092), (-1.39, t + .012, .092)], (0, 1, 0)), ([(-1.39, t - .004, .080), (1.375, t - .004, .080), (1.375, t + .012, .080), (-1.39, t + .012, .080)], (0, 0, -1)), ([(-1.39, t - .062, .076), (1.375, t - .062, .076), (1.375, t - .062, .092), (-1.39, t - .062, .092)], (0, -1, 0))] + [([(x, t - .062, .076), (x, t - .062, .092), (x, t + .012, .092), (x, t + .012, .076)], (x, 0, 0)) for x in (-1.39, 1.375)], st, 20)
    # below: crates nobody asks for
    for n, (x, w, h, ry, q) in enumerate(((-1.02, .46, .25, 4, '#8f7a52'), (-.36, .40, .22, -6, '#7a6a4c'), (.36, .52, .24, 2, '#85704c'), (1.02, .40, .26, -3, '#6f6a58'))):
        t = spin('y', ry, (x, 0, -.13)); m = M('wood', q, 'e'); crate(x - w / 2, x + w / 2, .332, .332 + h, -.28, .0, M('wood', shade(q, .55), 'e'), 'LRFT', t)
        for v in (.0, .36, .72): crate(x - w / 2 - .012, x + w / 2 + .012, .332 + h * v, .332 + h * (v + .27), -.0, .012, m, 'TBF', t)
        crate(x - w / 2 - .012, x + w / 2 + .012, .332 + h, .332 + h + .014, -.28, .012, m, 'TF', t)
    # the counter: thick boards with a round nose, an angle of steel where elbows lie, a worn plate where things are laid down
    for i, (z0, z1) in enumerate(((.60, .742), (.748, .888))): crate(-1.64, 1.64, .905, .955 - i * .003, z0, z1, M('wood', WOODS[i * 2], 't'), 'TK' if not i else 'T')
    L = [(.894, .955), (1.010, .955), (1.030, .948), (1.038, .930), (1.030, .910), (1.010, .903), (.98, .903)]; patch([([(-1.64, y0, z0), (1.64, y0, z0), (1.64, y1, z1), (-1.64, y1, z1)], (0, y0 + y1 - 1.86, z0 + z1 - 1.90)) for (z0, y0), (z1, y1) in zip(L, L[1:])], M('wood', '#8a6c49', 't'), 50); patch([([(-1.64, .935, .60), (1.64, .935, .60), (1.64, .935, 1.0), (-1.64, .935, 1.0)], (0, 1, 0))], k)
    x0, x1 = -.80, .10; c = .006; patch([([(x0 + c, .970, .625), (x1 - c, .970, .625), (x1 - c, .970, 1.012), (x0 + c, .970, 1.012)], (0, 1, 0)), ([(x0 + c, .970, 1.012), (x1 - c, .970, 1.012), (x1 - c, .962, 1.044), (x0 + c, .962, 1.044)], (0, 1, .4)), ([(x0 + c, .962, 1.044), (x1 - c, .962, 1.044), (x1 - c, .895, 1.046), (x0 + c, .895, 1.046)], (0, 0, 1))] + [q for x, e in ((x0, -1), (x1, 1)) for q in (([(x, .955, .62), (x - e * c, .970, .625), (x - e * c, .970, 1.012), (x, .955, 1.012)], (e, .5, 0)), ([(x, .955, 1.012), (x - e * c, .970, 1.012), (x - e * c, .962, 1.044), (x - e * c, .895, 1.046), (x, .895, 1.030)], (e, 0, 0)))], M('bare', '#a5a49b'), 30)
    for e, x in ((-1, x0 + .015), (1, x1 - .015)): post((x, .976, .63), (x, .976, 1.005), .020, .030, rust, .006, caps='ab')
    for x in (x0 + .08, (x0 + x1) / 2, x1 - .08): stud((x, .930, 1.0455), (0, 0, 1), .011, d, 5)
    # its front: a frame with three fields, each of something else
    f = M('steel', '#5a4230'); crate(-1.555, 1.555, .10, .225, .955, 1.0, M('sheet', '#4b4a44'), 'TF'); crate(-1.555, 1.555, .835, .903, .955, 1.0, M('wood', '#6b4d31', 'h'), 'BF', c=.008)
    X = [-1.555, -.535, .535, 1.555]
    for n, x in enumerate((-1.51, -.535, .535, 1.51)): crate(x - .045, x + .045, .225, .835, .955, .998, M('wood', WOODS[(n * 3) % 5], 'v%d' % n), 'LRF', c=.008)
    for n, (a, e) in enumerate(((-1.465, -.58), (.58, 1.465))):
        for i in range(4): y = .229 + i * .1515; crate(a - .0, e, y, y + .146, .94, .968 - h1(i, n + 2) * .006, M('wood', shade(WOODS[int(h1(i, n) * 5)], 1.05), 'g%d' % n), 'TBF', c=.007)
    ribs(.98, .61, .098, .022, mat=M('sheet', '#4f756d'), at_=(0, .225, .945)); patch([([(-.49, .225, .93), (.49, .225, .93), (.49, .835, .93), (-.49, .835, .93)], (0, 0, -1))], k); crate(-.36, .36, .415, .665, .967, .982, d, 'LRTBF', c=.005)
    for x in (-.33, .33):
        for y in (.44, .64): stud((x, y, .982), (0, 0, 1), .010, b, 5)
    # the till: an old cash register
    X, r, g_ = 1.18, M('steel', '#7c3b2a'), M('bare', '#b09a62'); L = [(.955, .635), (.955, .940), (1.045, .940), (1.045, .925), (1.205, .925), (1.245, .895), (1.262, .70), (1.245, .650), (1.20, .635)]; n = len(L); m = v3([0, 1.1, .79])
    patch([([(X - .26, *L[i]), (X + .26, *L[i]), (X + .26, *L[i + 1]), (X - .26, *L[i + 1])], (0, L[i][0] + L[i + 1][0] - 2.2, L[i][1] + L[i + 1][1] - 1.58) if i != 2 else (0, 1, 0)) for i in range(1, n - 1)] + [([(X + e * .26, *p) for p in L], (e, 0, 0)) for e in (-1, 1)], r, 30)
    crate(X - .245, X + .245, .972, 1.035, .938, .952, M('steel', '#5d2c20'), 'LRTBF', c=.005); turned([(.014, 0), (.018, .012), (0, .020)], (X, 1.003, .952), g_, 'z', 6, 60); crate(X - .225, X + .225, 1.062, 1.186, .920, .955, d, 'LRTB'); patch([([(X - .225, 1.062, .952), (X + .225, 1.062, .952), (X + .225, 1.186, .952), (X - .225, 1.186, .952)], (0, 0, 1))], k); frame4(X - .215, X + .215, 1.072, 1.176, .952, .018, .030, g_)
    crate(X - .22, X + .22, 1.262, 1.276, .70, .87, d, 'LRTFK', tf=spin('x', 4, (X, 1.262, .70))); turned([(.045, 0), (.045, .018), (.030, .038), (0, .048)], (X + .16, 1.276, .78), g_, 'y', 8, 60)
    pipe([(X + .26, 1.12, .78), (X + .298, 1.12, .78)], .020, d, 6); pipe([(X + .290, 1.12, .78), (X + .290, 1.20, .86)], .010, b, 4); pipe([(X + .285, 1.20, .86), (X + .345, 1.20, .86)], .014, k, 5)
    for i in range(3): crate(-1.28, -1.02, .956 + i * .012, .966 + i * .012, .70, .86, M('plain', ('#cfc4a4', '#b9ac8b', '#d8cfb4')[i]), 'LRTFK', tf=spin('y', i * 9 - 6, (-1.15, 0, .78)))         # old bills
    # the rail of the arm on its brackets, the hose that feeds it, hung up in loops
    L = [(.095, 2.290), (.095, 2.365), (.145, 2.365), (.145, 2.290)]; post((-1.46, 2.33, .12), (1.46, 2.33, .12), .075, .036, rust, .006, (0, 1, 0), 'ab'); crate(-1.46, 1.46, 2.282, 2.294, .078, .162, b, 'LRTBF')
    for x in (-1.40, 1.40): crate(x - .025, x + .025, 2.365, 2.415, -.44, .16, rust, 'LRTBF'); crate(x - .035, x + .035, 2.275, 2.37, .075, .165, d, 'LRF')
    P = [(-1.40, 2.262, .20)]
    for i in range(3): a = -1.40 + i * .25; P += [(a + .25 * t, 2.262 - (.19 - i * .04) * (1 - (2 * t - 1) ** 2), .20) for t in (.12, .32, .5, .68, .88)]
    pipe(P + [(-.65, 2.262, .20)], .010, M('plastic', '#1d1b1a'), 4, False)
    # an awning of tin over the front: stripes, a scalloped edge
    n = 11; w = 3.34 / n
    for i in range(n):
        m = M('sheet', '#9f3b2a' if i % 2 else '#d6caa8'); a, c_ = -1.67 + i * w, -1.67 + (i + 1) * w; y0, z0, y1, z1, y2 = 2.455, .99, 2.335, 1.235, 2.235; e = [(a, y1, z1), (a, y2 + .025, z1), (a + w * .2, y2 + .004, z1), (a + w / 2, y2 - .010, z1), (a + w * .8, y2 + .004, z1), (c_, y2 + .025, z1), (c_, y1, z1)]
        patch([([(a, y0, z0), (c_, y0, z0), (c_, y1, z1), (a, y1, z1)], (0, 1, .5)), (e, (0, 0, 1))], m, 20); patch([([(a, y0 - .01, z0), (c_, y0 - .01, z0), (c_, y1 - .006, z1 - .008), (a, y1 - .006, z1 - .008)], (0, -1, -.5)), ([(x, y, z - .008) for x, y, z in e], (0, 0, -1))], m, 20)
    for e in (-1, 1): patch([([(e * 1.67, 2.455, .99), (e * 1.67, 2.335, 1.235), (e * 1.67, 2.335, .99)], (s, 0, 0)) for s in (-1, 1)], M('sheet', '#8f8a78')); pipe([(e * 1.60, 2.14, 1.02), (e * 1.60, 2.315, 1.225)], .012, d, 4, False)
    # the lamp, on a hook on the left
    pipe(bow([(-1.60, 2.30, .50), (-1.44, 2.30, .50), (-1.38, 2.25, .50), (-1.38, 2.15, .50)], 2), .008, d, 4, False); turned([(.115, 1.995), (.070, 2.075), (.028, 2.10), (.022, 2.155), (0, 2.155)], (-1.38, 0, .50), M('steel', '#3f5a4f'), 'y', 12, 50); turned([(.022, 2.10), (.068, 2.070), (.113, 1.995)][::-1], (-1.38, 0, .50), M('steel', '#d9d0b4'), 'y', 1, 50) if 0 else None
    P = [(.113, 1.995), (.066, 2.070), (.0, 2.09)]; patch([([v3([-1.38, 0, .50]) + v3([r0 * cos(a), h0, r0 * sin(a)]), v3([-1.38, 0, .50]) + v3([r0 * cos(b_), h0, r0 * sin(b_)]), v3([-1.38, 0, .50]) + v3([r1_ * cos(b_), h1_, r1_ * sin(b_)])] + ([v3([-1.38, 0, .50]) + v3([r1_ * cos(a), h1_, r1_ * sin(a)])] if r1_ else []), (-cos(a), -1, -sin(a))) for s in range(12) for a, b_ in [(s / 12 * TAU, (s + 1) / 12 * TAU)] for (r0, h0), (r1_, h1_) in zip(P, P[1:])], M('steel', '#ddd3b6'), 50)
@part
def tag():                                                              # holds a price: origin in its middle, digits at z .010
    crate(-.112, .112, -.050, .050, -.006, .0045, M('steel', '#23201d'), 'LRTBF', c=.006); frame4(-.085, .085, -.036, .036, .0045, .010, .010, M('bare', '#a39e90'))


# ------------------------------------------------------------------ the arm: hinges about x in the middle of round joints, .7 from one to the next
def joint(r, w, m, b):                                                  # a cast drum with a lid and a bolt on both sides
    turned([(r, -w / 2), (r, w / 2)], (0, 0, 0), m, 'x', 12, 60)
    for e in (-1, 1): L = [(r, 0), (r * .62, .005), (r * .50, .020), (0, .020)]; turned([(a, e * (w / 2 + h)) for a, h in L][::e], (0, 0, 0), b, 'x', 12 if r > .05 else 8, 30)
def limb(r, w, w2, c, c2):
    d, b, k = M('steel', DARK), M('bare', WORN), M('plastic', '#1d1b1a'); m, m2 = M('steel', c), M('steel', c2); joint(r, w, m2, b); L = .70; a, e = -r * .7, -L + w2 * .62      # a beam that gets thinner, hollowed out at the sides
    def sec(t, y): x, z = lerp(w * .40, w2 * .30, t), lerp(r * .80, w2 * .46, t); c_ = .008; return [(x, y, z - c_), (x - c_, y, z), (c_ - x, y, z), (-x, y, z - c_), (-x, y, c_ - z), (c_ - x, y, -z), (x - c_, y, -z), (x, y, c_ - z)]
    A, B = sec(0, a), sec(1, e); patch([([A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]], v3(A[i]) * [1, 0, 1] + v3(A[(i + 1) % 8]) * [1, 0, 1]) for i in range(8)], m, 25)
    for s in (-1, 1):                                                   # a web standing out at the sides
        x0, x1 = w * .40, w2 * .30; f = lambda t, z, o: (s * (lerp(x0, x1, t) + o), lerp(a, e, t), z); z0, z1 = r * .34, w2 * .20
        patch([([f(.08, -z0, .012), f(.08, z0, .012), f(.90, z1, .012), f(.90, -z1, .012)], (s, 0, 0)), ([f(.08, z0, 0), f(.08, z0, .012), f(.90, z1, .012), f(.90, z1, 0)], (0, 0, 1)), ([f(.08, -z0, 0), f(.08, -z0, .012), f(.90, -z1, .012), f(.90, -z1, 0)], (0, 0, -1)), ([f(.08, -z0, 0), f(.08, z0, 0), f(.08, z0, .012), f(.08, -z0, .012)], (0, 1, 0)), ([f(.90, -z1, 0), f(.90, z1, 0), f(.90, z1, .012), f(.90, -z1, .012)], (0, -1, 0))], m2, 20)
    zc = r * .80 + .026; pipe([(0, -.13, zc), (0, -.36, zc - .004)], .019, d, 7); pipe([(0, -.36, zc - .004), (0, -.56, zc - .014)], .010, b, 5); crate(-.016, .016, -.145, -.105, r * .6, zc, d, 'LRTBF'); crate(-.014, .014, -.575, -.54, w2 * .4, zc - .002, d, 'LRTBF')      # the piston that bends the next joint
    pipe(bow([(w * .5, .02, -r * .5), (w * .62, -.20, -r * .95), (w * .46, -.48, -r * .85), (w2 * .5, -.68, -w2 * .5)], 3), .009, k, 4, False)
@part
def upper(): limb(.078, .145, .11, RUST, '#5b6058')
@part
def fore(): limb(.062, .115, .085, '#8a5531', '#5b6058')
@part
def cart():                                                             # rolls on the rail. Origin in the middle of the first joint
    m, d, b = M('steel', RUST), M('steel', DARK), M('bare', WORN)
    for e in (-1, 1):
        crate(*S_(e, .088, .112), -.055, .145, -.060, .060, m, 'LRTBFK', c=.008)
        turned([(.032, .050), (.036, .062), (.036, .078), (0, .082)], (e * .060, .112, 0), b, 'z', 8, 30); turned([(0, -.082), (.036, -.078), (.036, -.062), (.032, -.050)], (e * .060, .112, 0), b, 'z', 8, 30)
    crate(-.088, .088, .125, .150, -.060, .060, m, 'TFBK'); crate(-.075, .060, .150, .215, -.045, .040, M('steel', '#56707c'), 'LRTFK', c=.008); turned([(.030, .060), (.030, .120), (0, .125)], (0, .182, -.002), d, 'x', 8, 30); pipe(bow([(-.07, .19, -.03), (-.15, .17, .0), (-.17, .06, .05), (-.10, .0, .03)], 2), .010, M('plastic', '#1d1b1a'), 4, False)
@part
def hand():                                                             # hangs straight down, the claws turn at y -.13, the eye sits at z .06
    m, d, b = M('steel', '#8a5531'), M('steel', DARK), M('bare', WORN); joint(.046, .085, M('steel', '#5b6058'), b); turned([(.030, -.125), (.060, -.115), (.056, -.085), (.036, -.060), (.032, -.035)], (0, 0, 0), m, 'y', 10, 30)
    crate(-.082, .082, -.146, -.114, -.030, .030, d, 'LRTBFK', c=.006); turned([(.030, 0), (.030, .012), (.022, .012)], (0, -.07, .050), d, 'z', 8, 30)
    for e in (-1, 1): stud((e * .06, -.13, .030), (0, 0, 1), .012, b, 6, .6)
@part
def claw():                                                             # the right one; the left one is its mirror image. Turns about z
    m, b = M('steel', RUST), M('bare', WORN); L = [(0, .012), (.040, -.045), (.046, -.100), (.020, -.165), (-.030, -.205)]; R = [(-.012, -.010), (.016, -.052), (.022, -.096), (.002, -.150), (-.034, -.196)]
    for i in range(4):
        q = m if i < 3 else b; w, v = .020 - i * .0015, .020 - (i + 1) * .0015
        patch([([(*L[i], e * w), (*L[i + 1], e * v), (*R[i + 1], e * v), (*R[i], e * w)], (0, 0, e)) for e in (-1, 1)] + [([(*L[i], -w), (*L[i], w), (*L[i + 1], v), (*L[i + 1], -v)], (1, 0, 0)), ([(*R[i], -w), (*R[i], w), (*R[i + 1], v), (*R[i + 1], -v)], (-1, 0, 0))], q, 40)
    patch([([(*L[4], -.014), (*L[4], .014), (*R[4], .014), (*R[4], -.014)], (-.3, -1, 0))], b)


if __name__ == '__main__': run('depotmach2')
