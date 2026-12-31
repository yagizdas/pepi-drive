import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from car import *
import car as C_
from car_muckle import *                                                # the tool chest lies there
from car_muckle import _tube, _basis
_raw_ = C_._raw

IVORY, WINE, WALNUT, DARKW, BRASS, LINER, INK = '#eadfbd', '#7a2230', '#94602f', '#5d3a20', '#c49a4a', '#e6dcc0', '#2a1f1a'
ABC.update({'0': (.60, [[(.30, 1), (.08, .88), (0, .60), (0, .40), (.08, .12), (.30, 0), (.52, .12), (.60, .40), (.60, .60), (.52, .88), (.30, 1), (.28, 1)]]), '1': (.30, [[(0, .80), (.28, 1), (.28, 0)]]), '2': (.60, [[(0, .80), (.10, .95), (.30, 1), (.52, .92), (.58, .72), (.46, .48), (0, 0), (.60, 0)]]), '4': (.64, [[(.46, 0), (.46, 1), (0, .30), (.64, .30)]]), '7': (.58, [[(0, 1), (.58, 1), (.18, 0)]]), '8': (.60, [[(.30, .53), (.08, .64), (.08, .88), (.30, 1), (.52, .88), (.52, .64), (.30, .53), (.04, .38), (.04, .12), (.30, 0), (.56, .12), (.56, .38), (.30, .53), (.28, .54)]])})


# ------------------------------------------------------------------ helpers of this file
class right:
    """what is drawn inside as a left side lands on the right one. Names and slots are given as those of the right side"""
    def __enter__(s): s.n = {k: len(l) for k, l in BINS.items()}
    def __exit__(s, *a):
        for k, l in BINS.items():
            for i in range(s.n.get(k, 0), len(l)): P, N, C, U, I = l[i]; l[i] = (P * [-1, 1, 1], N * [-1, 1, 1], C, U, I[:, ::-1])



def openings(f, A, B, holes, out, mat, r=.0045, deep=.03, back=None, sides_=(1, 1, 1, 1)):
    """pressed metal f(a, b) with openings. A, B: lines of the grid. holes: [((a0, a1, b0, b1), [(a, b), ...])], the box (its edges are lines of the grid) and the outline in it. All edges are rolled inwards"""
    e = 1e-3; q = lambda a, b: v3(f(clamp(a, A[0], A[-1]), clamp(b, B[0], B[-1]))); P = []; N = []; T = []; o = v3(out)
    def frame(a, b): du = unit(q(a + e, b) - q(a - e, b)); dv = unit(q(a, b + e) - q(a, b - e)); n = unit(np.cross(du, dv)); return q(a, b), (n if n.dot(o) >= 0 else -n), du, dv
    def add(p, n): P.append(p); N.append(n); return len(P) - 1
    def tri(i, j, k): c = np.cross(P[j] - P[i], P[k] - P[i]); T.append((i, j, k) if c.dot(N[i] + N[j] + N[k]) >= 0 else (i, k, j))
    def quad(a, b, c, d): tri(a, b, c); tri(a, c, d)
    rims = []; G_ = {}
    for j, b in enumerate(B):
        for i, a in enumerate(A):
            p, n, du, dv = frame(a, b); d = v3([0, 0, 0]); d = d + (du if i == len(A) - 1 else -du if i == 0 else 0) + (dv if j == len(B) - 1 else -dv if j == 0 else 0); k = 1.3 if i in (0, len(A) - 1) and j in (0, len(B) - 1) else 1; G_[i, j] = add(p - unit(d) * r * k, n) if np.any(d) else add(p, n); G_[i, j, 'd'] = unit(d) * k
    for j in range(len(B) - 1):
        for i in range(len(A) - 1):
            a, b = (A[i] + A[i + 1]) / 2, (B[j] + B[j + 1]) / 2
            if not any(h[0] < a < h[1] and h[2] < b < h[3] for h, _ in holes): quad(G_[i, j], G_[i + 1, j], G_[i + 1, j + 1], G_[i, j + 1])
    na, nb = len(A), len(B); rims.append([(G_[i, j], G_[i, j, 'd']) for i, j in [(i, 0) for i in range(na)] + [(na - 1, j) for j in range(1, nb)] + [(i, nb - 1) for i in range(na - 2, -1, -1)] + [(0, j) for j in range(nb - 2, 0, -1)]])
    for (a0, a1, b0, b1), loop in holes:
        ca, cb = (a0 + a1) / 2, (b0 + b1) / 2; m = len(loop); inn = []; ou = []; at_ = []
        for i, (a, b) in enumerate(loop):
            p, n, *_ = frame(a, b); t = unit(q(*loop[(i + 1) % m]) - q(*loop[i - 1])); d = np.cross(n, t); d = d if d.dot(q(ca, cb) - p) > 0 else -d; inn.append(add(p - d * r, n)); at_.append((inn[-1], d)); x, y = a - ca, b - cb; k = min((a1 - ca) / max(abs(x), 1e-9), (b1 - cb) / max(abs(y), 1e-9)); u = (ca + x * k, cb + y * k); pp, nn, *_ = frame(*u); ou.append((add(pp, nn), u))
        for i in range(m):
            k = (i + 1) % m; (g0, u0), (g1, u1) = ou[i], ou[k]; quad(inn[i], g0, g1, inn[k])
            for c in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                on = lambda u: (abs(u[0] - c[0]) < 1e-6, abs(u[1] - c[1]) < 1e-6); s0, s1 = on(u0), on(u1)
                if (s0[0] and not s0[1] and s1[1] and not s1[0]) or (s0[1] and not s0[0] and s1[0] and not s1[1]): pp, nn, *_ = frame(*c); tri(g0, add(pp, nn), g1)
        rims.append(at_)
    faces = list(T); n0 = len(P)
    for rim in rims:
        prev = [i for i, _ in rim]; base = [P[i] + d * r for i, d in rim]; Ns = [N[i] for i, _ in rim]
        for k_, d_, a_ in ((sin(PI / 4) - 1, 1 - cos(PI / 4), PI / 4), (0, 1, PI / 2), (0, deep / r, PI / 2)):
            cur = [add(p + d * r * k_ - n * r * d_, unit(n * cos(a_) + d * sin(a_))) for p, (i, d), n in zip(base, rim, Ns)]
            for i in range(len(rim)): quad(prev[i], cur[i], cur[(i + 1) % len(rim)], prev[(i + 1) % len(rim)])
            prev = cur
    _raw_(P, N, T, mat)
    if back: Q = np.array(P[:n0]); M_ = np.array(N[:n0]); _raw_(Q - M_ * (deep - .001), -M_, [(a, c, b) for a, b, c in faces], back)


from car import _raw as _raw_



def fan(P, mat, n):
    """a flat plate with the outline P"""
    n = unit(v3(n)); V = [v3(p) for p in P]; m = len(V); V.append(sum(V) / m); I = []; [I.extend((i, (i + 1) % m, m) if np.cross(V[(i + 1) % m] - V[i], V[m] - V[i]).dot(n) > 0 else ((i + 1) % m, i, m)) for i in range(m)]; _raw_(V, [n] * (m + 1), I, mat)


def arched(m, r, y0, ya, h, n=10, c=.030):
    """the outline of a window with a round head: middle m, half width r, from y0, the arch starts at ya and is h high"""
    return [(m - r, y0 + c), (m - r + c, y0), *([(m - r * .67, y0), (m - r * .33, y0)] if m < -2 else []), (m, y0), (m + r - c, y0), (m + r, y0 + c)] + [(m + r * cos(a), ya + h * sin(a)) for a in span(0, PI, n)]


STAIN = ('#c8862e', '#7d2f3c', '#4f8a78', '#c9a23f', '#4f8a78', '#7d2f3c', '#c8862e')
def church(f, m, r, y0, ya, h, out, name, d=.016, seal=.014, rays=5, turn=None):
    """such a window: clear below, a bar across, over it a half rose of coloured glass set in lead. f(a, b): the wall"""
    o = v3(out); P = lambda a, b, k=d: v3(f(a, b)) - o * k; L = arched(m, r, y0, ya, h); E = [v3(f(a, b)) for a, b in L]; G = lambda c: M('glass', c, name)
    skin(lambda u, v: P(m + r * (2 * u - 1), lerp(y0, ya, v)), 2, 1, out, G('#c2d8d4')); A = lambda t, k, e=0.: P(m + r * k * cos(t), ya + h * k * sin(t), d + e); S = lambda c: M('plastic', c); LD = M('matte', '#3a3630')
    for e, n_ in ((0, o), (.004, -o)):                                    # seen from both sides
        fan([A(PI * i / 6, .42, e) for i in range(7)], S('#e8b04a'), n_); [skin(lambda u, v: A(lerp(PI * i / rays, PI * (i + 1) / rays, u), lerp(.42, 1, v), e), 2, 1, n_, S(STAIN[i % 7])) for i in range(rays)]
        for i in range(1, rays): painted([A(PI * i / rays, .42, e), A(PI * i / rays, 1, e)], .013, v3(n_), LD, .0022)
        painted([A(PI * i / 6, .42, e) for i in range(7)], .013, v3(n_), LD, .0028)
    sweep(E, [(-.022, -seal * .9), (seal * .3, -seal * .9), (seal * .55, 0), (seal * .10, seal * .9)], M('rubber', RUBBER), out=turn or out, closed=True, sharp=85); sweep([P(m - r, ya, d - .004), P(m + r, ya, d - .004)], [(.015, -.010), (.015, .010), (.009, .013), (-.015, .013), (-.015, -.013), (.009, -.013)], M('matte', IVORY), out=out)
    return L


def smooth_(P, k=3):
    """a line of paint through these points, bent softly"""
    P = [v3([*p, 0]) for p in P]; O = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(k): t = j / k; O.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [(p[0], p[1]) for p in O + [P[-1]]]


CLEF = smooth_([(.15, .55), (-.35, .75), (-.45, 1.25), (0, 1.65), (.55, 1.35), (.65, .60), (.15, -.05), (-.55, .10), (-1.0, .80), (-.85, 1.70), (-.20, 2.60), (.35, 3.40), (.45, 4.40), (.20, 5.0), (-.10, 4.60), (-.10, 3.60), (.15, 1.80), (.40, -.60), (.30, -1.20), (-.15, -1.35), (-.45, -1.0)], 2)
def note(put, mat, n, w=.020, stem=.13, flag=True, o=.0010):
    """a note, put(x, y) from the middle of its head: an oval, a stem, a flag"""
    fan([put(w * 1.15 * cos(t) - .25 * w * sin(t), w * .42 * cos(t) + w * .80 * sin(t)) for t in span(0, TAU, 12)[:-1]], mat, n)
    if stem: painted([put(w * .98, w * .3), put(w * .98, stem)], w * .34, v3(n), mat, o * .4)
    if flag: painted([put(w * .98 + a * w, stem - b * w) for a, b in ((0, .2), (.25, 1.0), (1.1, 2.0), (1.35, 3.0), (1.0, 4.0))], w * .5, v3(n), mat, o * .8)


# ------------------------------------------------------------------ the car
@car
def choir():
    """a village coach of about 1952 that takes a choir to its songs: the front of a small organ as its mouth, five round-headed windows a side with coloured glass in their heads between fluted pilasters, a stave with notes running along it, a peak over the windscreen, the cases of the players on the roof. Inside walnut, wine-red plush, brass nets, a dashboard with stops and keys"""
    CR = M('metal', CHROME); BR = M('metal', BRASS); IV = M('matte', IVORY); INKm = M('matte', INK); WN = M('matte', WINE); KP = M('part', '#2b2725')
    zr = -3.24; keep = lambda z, y: .055 * (1 - math.sqrt(max(0, 1 - clamp(1 - (z - zr) / .12) ** 2))) if z - zr < .12 else 0      # the corners at the back are less round than those in front
    line = lambda z: 1.130; w1 = wave(line, .018, .36, .016)
    s = Body('choir', lines=[lambda z: .60, line, lambda z: 1.146], press=w1, trim=DARKW, trim2=IVORY, dashC=WALNUT, dashTop='#5a1c26', corner=.12, round=.5, flare=.022, flareW=.13, more=keep, tail=[[0, 1], [0, 0]], gutter=.10, roofP=3.4, roofE=.80, roofR=.03, bowR=.045, bowG=.07, bowF=.075, roll=2.4)
    c = s.c; H = s.H; yg = s.yg; bt = s.belt; dR = s.doors['R'][0]; W_ = lambda z, y: s.up(z, y) + .004; s.quiet = False; lo, hi, d_ = edges(s, 'windscreen')
    ends(s, nose=False, tail=False); gear_(s); wipers_(s, M('metal', '#34373a')); screen(s, 'windscreen')
    with half(): sweep([(.36, .33, z) for z in (-3.12, 3.10)], [(.045, -.03), (.045, .03), (-.045, .03), (-.045, -.03)], M('part', '#4b4038'), out=(0, 1, 0), sharp=30); [sweep([(.66, .36 - .012 * k + .08 * (t * L / .5) ** 2, z + t * L) for t in span(-1, 1, 4)], [(-.006, -.03), (.006, -.03), (.006, .03), (-.006, .03)], KP, out=(0, 1, 0)) for z in (-1.85, 1.95) for k, L in enumerate((.50, .34, .20))]
    for z in (-2.95, -1.2, 0, 1.3, 2.9): box((.80, .055, .07), (0, .33, z), M('part', '#4b4038'), r=0)
    sheet(lambda u, v: (lambda x, z: [x, s.top(x, z), z])((u * 2 - 1) * s.hx(lerp(3.05, 3.199, v)) * .999, lerp(3.05, 3.199, v)), [0, .02, .1, .3, .5, .7, .9, .98, 1], 2, (0, 1, 0), PAINT(), deep=.02)      # the ledge under the windscreen
    mid = [lerp(lo(0), hi(0), v) + v3([0, .006, .02]) * (4 * v * (1 - v)) + v3([0, .002, .008]) for v in (0, .25, .5, .75, 1)]; sweep(mid, round_rect(.030, .030, .008, 2), IV, out=(0, .3, 1)); sweep([p + v3([0, .004, .015]) for p in mid], HALF(.005, .004), BR, out=(0, .3, 1))      # the bar between its two halves
    face_(s, lo, hi); sides_(s, W_); roof_(s, W_); tail_(s, W_); bumpers_(s)
    headlamp(s, 'lampL', .100, rim=CR, hood=False); x, y, z = s.S['lampL']['at']
    with at('lampL'): sheet(lambda u, v: (lambda t, r: [x + r * cos(t), y + r * sin(t), z + lerp(-.030, .062 * sin((t - .35) / (PI - .7) * PI) ** .5 + .012, v)])(lerp(.35, PI - .35, u), .118), 8, 1, (0, 1, 0), CR, r=.002, deep=.004)      # a lid over the lamp
    mirror(s, 'round', CHROME); cabin_(s); room_(s, W_); seats_(s); card_(s, dR)


def face_(s, lo, hi):
    """the front: the case of a small organ with its pipes, whiskers of bright metal, a badge with wings, a peak over the glass"""
    CR = M('metal', CHROME); BR = M('metal', BRASS); IV = M('matte', IVORY); INKm = M('matte', INK); WN = M('matte', WINE); nx = lambda x, y, o=0.: v3(s.on('nose', x, y)) + v3([0, 0, o]); F1 = (0, 0, 1)
    E = holed(s, [(0, .880, .66, .45, .10, 8, 6)], M('paint', '#ffffff', 'nose'), xs=[k * q for k in (1, -1) for q in (.72, .80, .88)]); well(E[0], .110, M('matte', '#141210'), M('matte', '#0b0a09'))
    arc = lambda x, a, y0, h: y0 + h * math.sqrt(max(0, 1 - (x / a) ** 2)); T = span(0, PI, 16); inn = [(.345 * cos(t), .945 + .180 * sin(t)) for t in T]; out = [(.420 * cos(t), .985 + .195 * sin(t)) for t in T]; inn = [(.345, .660)] + inn + [(-.345, .660)]; out = [(.420, .610)] + out + [(-.420, .610)]; n = len(inn) - 1
    skin(lambda u, v: (lambda p, q: nx(lerp(p[0], q[0], v), lerp(p[1], q[1], v), .010))(inn[round(u * n)], out[round(u * n)]), n, 2, F1, IV); skin(lambda u, v: nx(lerp(-.420, .420, u), lerp(.610, .660, v), .010), 10, 1, F1, IV)
    loop = lambda L: [nx(x, y) for x, y in L] ; sweep(loop(out + [(q, .610) for q in (-.2, .0, .2)]), [(-.004, -.010), (.012, -.009), (.020, 0), (.012, .009), (-.004, .010)], CR, out=F1, closed=True, sharp=60); sweep(loop(inn + [(q, .660) for q in (-.2, 0, .2)]), [(-.030, -.007), (.014, -.007), (.018, 0), (.014, .007), (-.030, .007)], BR, out=F1, closed=True, sharp=60)
    for k in (1, -1): note(lambda x, y: nx(k * .372 + x, .700 + y, .0115), WN, F1, .012, .075, True); [dot(nx(k * .382, y, .010), F1, .006, BR, .5) for y in (.635, .845)]
    # eleven pipes, tall in the middle and again at the edges, each with its mouth
    for i in range(-5, 6):
        x = i * .0605; top = min(arc(x, .345, .945, .180) - .012, (1.115, 1.075, 1.030, .985, 1.000, 1.040)[abs(i)]); m = M('metal', ('#ddd8ca', '#c9a45a')[abs(i) % 2]); z = nx(x, .88)[2] - .030; y0 = .650; lathe([(.010, 0), (.0270, .088), (.0270, top - y0), (.0230, top - y0), (.0230, top - y0 - .02)], (x, y0, z), m, seg=9, smooth_=60)
        yy = .762 - .006 * abs(i); slit((x, yy, z + .0278), F1, .030, .013); sweep([(x - .017, yy + .010, z + .0215), (x, yy + .020, z + .0295), (x + .017, yy + .010, z + .0215)], HALF(.0022, .003), m, out=F1)
    sheet(lambda u, v: nx(lerp(-.335, .335, u), .668, lerp(-.075, .006, v)), 6, 1, (0, 1, 0), M('wood', WALNUT), deep=.012, r=.003)
    # the light band round the front, the badge with its wings
    we = s.hw(s.zf, 1.225) * .998; Xs = [k * we for k in (-1, -.994, -.98, -.96, -.93, -.89)] + span(-.70, .70, 8) + [k * we for k in (.89, .93, .96, .98, .994, 1)]; nn = lambda i, p: (lambda x: unit(np.cross(nx(x + .004, 1.225) - nx(x - .004, 1.225), nx(x, 1.235) - nx(x, 1.215))))(clamp(Xs[i], -we + .005, we - .005)); sweep([nx(x, 1.225, .001) for x in Xs], BAND[::-1], IV, out=nn, sharp=30); sweep([nx(x, 1.225, .001) + v3(nn(i, 0)) * .008 for i, x in enumerate(Xs)], HALF(.007, .005), CR, out=nn)
    b = nx(0, 1.205, .010); lathe([(.001, .024), (.052, .021), (.060, .015), (.066, .004), (.064, -.02)], b, CR, 'z', seg=20, smooth_=50); lathe([(.050, .0225), (.001, .0255)], b, WN, 'z', seg=18); painted([b + v3([x * .0135 - .001, (y - 1.85) * .0135, .0245]) for x, y in CLEF], .0058, v3(F1), M('metal', '#e2c67a'), .0014)
    for _ in both(): [skin(lambda u, v: nx(lerp(.058, L, u), 1.205 + dy + (.012 + .020 * (1 - u)) * (v - .5) + .030 * u * u * (1 - i * .4), .016 + .010 * sin(PI * v) * (1 - u * .7)), 4, 2, F1, CR) for i, (L, dy) in enumerate(((.250, .026), (.215, .002), (.175, -.022)))]
    # whiskers from the case to the lamps, the bowls of the lamps, turn lamps like drops, two more lamps on stalks
    lx, ly, lz = s.S['lampL']['at']
    for _ in both():
        for i, y in enumerate((.900, .845, .790)): x1 = lx - math.sqrt(max(.001, .125 ** 2 - (y - ly) ** 2)) + .02; sweep([nx(x, y, .001) for x in span(.432, x1, 4)], [(-.003, -.009), (.007, -.006), (.010, 0), (.007, .006), (-.003, .009)], CR, out=F1, sharp=60)
        q = nx(lx - .02, ly)[2] - lz; lathe([(.070, q - .06), (.112, max(q, -.085)), (.130, -.045), (.136, -.010), (.131, .010), (.118, .014), (.112, .004), (.106, -.055), (.001, -.056)], (lx, ly, lz), PAINT(), 'z', seg=22, smooth_=60)
        p = nx(.640, 1.045); lathe([(.030, -.006), (.031, .004), (.026, .010)], p, CR, 'z', seg=14); lathe([(.026, .006), (.020, .024), (.010, .034), (.001, .037)], p, M('plastic', '#d8792a'), 'z', seg=12)
        z = nx(.545, .70)[2] + .075; rod((.545, .700, z - .09), (.545, .700, z - .03), .010, M('part', '#2b2725'), 6); spots_([(.545, .700, z, .058)], CHROME)
    # the peak
    P = lambda q, v: (lambda p: v3([p[0] * (1 + .01 * v), p[1] + .034 - .062 * v - .02 * v * v, p[2] + .020 + (.165 - .05 * abs(q) ** 3) * v]))(hi(q)); us = [0, .02, .10, .25, .5, .75, .90, .98, 1]; sheet(lambda u, v: P(2 * u - 1, v), us, [0, .3, .65, 1], (0, 1, .2), IV, r=.004, deep=.008, back=M('matte', '#4f6a5c')); sweep([P(2 * u - 1, 1) - v3([0, .004, -.002]) for u in us], HALF(.008, .006), CR, out=(0, 0, 1)); [sweep([P(q, v) + v3([0, .001, 0]) for v in (.02, .5, .98)], HALF(.006, .007), CR, out=(0, 1, 0)) for q in (-.8, -.4, 0, .4, .8)]


RIM = [(-.007, -.004), (.015, .002), (.008, .012), (.012, .030), (-.007, .036)]; IRIM = [(-.002, -.006), (.014, .004), (.009, .018), (-.002, .032)]
BAND = [(-.006, -.036), (.006, -.034), (.010, -.026), (.008, -.012), (.008, .012), (.010, .026), (.006, .034), (-.006, .036)]
Y0 = curve([(-3.24, 1.010), (-2.30, 1.012), (-1.55, .985), (-.70, .860), (-.05, .820), (.60, .860), (1.45, .985), (2.30, 1.012), (3.2, 1.000)]); GAP = .040      # the middle line of the stave
def stave_(s, slot, za, zb):
    with at(slot): n = max(1, round((zb - za) / .21)); [skin(lambda u, v: (lambda z: (lambda y: [s.hw(z, y) + .0046, y, z])(Y0(z) + (i - 2) * GAP + (v - .5) * .011))(lerp(za, zb, u)), n, 1, (1, 0, 0), M('matte', IVORY)) for i in range(5)]


def sides_(s, W_):
    """low panels with a stave of five lines, flaps for the bags, ribbed tin along the foot; above it the wall of a small chapel"""
    CR = M('metal', CHROME); BR = M('metal', BRASS); IV = M('matte', IVORY); INKm = M('matte', INK); AL = M('metal', '#c3c3bb'); zr = s.zr; bt = s.belt; yg = s.yg; dR = s.doors['R'][0]; n = 5; z0 = zr - .008; w = (1.98 - z0) / n; r = w / 2 - .118; ya, h, yw = 1.870, .355, 1.405; INNER = M('matte', LINER)
    band = lambda a, b, step=.6: (lambda Z: (sweep([(s.hw(z, 1.225) + .001, 1.225, z) for z in Z], BAND, IV, sharp=30), sweep([(s.hw(z, 1.225) + .009, 1.225, z) for z in Z], HALF(.007, .005), CR)))(Zs(a, b))
    Zs = lambda a, b: [z for z in (lambda C: [q for i, q in enumerate(C) if i in (0, len(C) - 1) or (min(q - C[0], C[-1] - q) > .02 and (q < -2.5 or q > 2.45 or i % 4 == 0))])([a, *[z for z in s.cols(zr, -.65, .36) + s.cols(-.65, 1.996, .36)[1:] + s.cols(1.996 if a < 2.5 else dR['z1'], s.zf, .26)[1:] if a + .008 < z < b - .008], b])]; foot = lambda a, b: (lambda Z: (sweep([(s.hw(z, .485) + .001, .485, z) for z in Z], [(-.004, -.085), (.004, -.084), *[(o, -.070 + i * .035 + e) for i in range(5) for e, o in ((-.010, .003), (0, .009), (.010, .003))], (.004, .084), (-.004, .085)], AL, sharp=30), [sweep([(s.hw(z, y) + .001, y, z) for z in Z], HALF(.010, .010), CR) for y in (.392, .580)]))([a, b])
    NW = lambda i, p: unit(v3([1, 0, -(W_(min(p[2] + .02, 3.0), p[1]) - W_(min(p[2] + .02, 3.0) - .04, p[1])) / .04])); f = lambda z, y: (W_(z, y), y, z); at_z = [z0 + (i + .5) * w for i in range(n)]
    def wall(q):
        hs = []; A = [z0 + .004]
        for m in at_z: hs.append(((m - r - .02, m + r + .02, 1.385, 2.245), arched(m, r, yw, ya, h))); A += [m - r - .02, m, m + r + .02]
        openings(f, A + [1.992], [bt - .012, 1.385, 1.8, 2.245, yg + .004], hs, (1, 0, 0), M('paint', '#ffffff', 'wall' + q), deep=.034, back=INNER); [church(f, m, r, yw, ya, h, (1, 0, 0), 'window%s%d' % (q, i), turn=NW) for i, m in enumerate(at_z)]
    def side():                                                          # drawn once, both sides have it
        for a, b, q in ((zr, -.65, 'quarterL'), (-.65, 1.996, 'midL')): flank(s, q, a, b, back=None, step=.36, rows=[0, .05, .16, .34, .56, .80, 1])
        for a in s.arches: arch(s, a, lip=.018, lining='#39302a')
        ra, rb = s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03; sweep([(s.hw(z, s.sill) - .030, s.clear + .035, z) for z in span(ra, rb, 4)], round_rect(.062, .078, .016, 1), PAINT(.92)); skin(lambda u, v: (lambda z: [s.hw(z, s.sill) - lerp(.012, .17, u), s.clear + .090, z])(lerp(ra, rb, v)), 1, 4, (0, 1, 0), M('part', '#6d655a')); pillarA(s); band(zr + .006, 1.994); stave_(s, 'shell', zr + .03, 1.990); foot(-1.36, 1.46); wall('L')
        sweep([(s.hw(z, 1.137) + .001, 1.137, z) for z in Zs(zr + .01, 1.99)], HALF(.006, .006), CR)
        # frames of the arches with a keystone, fluted pilasters between them, a frieze
        for m in at_z:
            L = arched(m, r + .021, yw - .021, ya, h + .021); sweep([v3(f(a, b)) + NW(0, f(a, b)) * .0035 for a, b in L], RIM, IV, out=NW, closed=True, sharp=50); box((.026, .070, .050), (W_(m, 2.25) + .0125, ya + h + .038, m), IV, r=0); dot((W_(m, 2.25) + .022, ya + h + .038, m), (1, 0, 0), .012, BR, .6)
        for i in range(n + 1):
            z = z0 + i * w + (.050 if i == 0 else -.036 if i == n else 0); sweep([(W_(z, y) + .001, y, z) for y in (1.408, 1.460, 2.160, 2.213)], [(-.003, -.036), (.013, -.034), (.013, -.020), (.004, -.010), (.013, 0), (.004, .010), (.013, .020), (.013, .034), (-.003, .036)], IV, out=NW, sharp=80, caps=False); [box((.030, hh, ww), (W_(z, y) + .008, y, z), IV, r=0) for y, hh, ww in ((1.392, .030, .092), (2.226, .024, .092))]; box((.024, .010, .082), (W_(z, 2.208) + .008, 2.208, z), BR, r=0)
        Z = [z0 + .02, -3.04, -2.82, -2.60, *span(-1.9, 1.985, 4), 2.40, 2.78]; sweep([(W_(z, 2.345) + .004, 2.345, z) for z in Z], [(-.003, -.052), (.007, -.052), (.009, -.046), (.005, -.040), (.005, .040), (.009, .046), (.007, .052), (-.003, .052)], IV, sharp=30)
        # two flaps for the bags, under the stave; a lamp at the foot
        for zc in (-.92, .10, 1.06)[:3]:
            hw_ = .30 if zc != -.92 else .24; ylo, yhi = .612, (.735 if zc != .10 else .700); loop = [(s.hw(zc + a, (ylo + yhi) / 2 + b) + .0034, (ylo + yhi) / 2 + b, zc + a) for a, b in round_rect(2 * hw_, yhi - ylo, .018, 1)]; sweep(loop, [(-.001, -.003), (.0012, -.003), (.0012, .003), (-.001, .003)], M('matte', '#1b1512'), closed=True); yq = (ylo + yhi) / 2; lathe([(.020, 0), (.018, .006), (.001, .008)], (s.hw(zc, yq), yq, zc), CR, 'x', seg=12); box((.012, .012, .060), (s.hw(zc, yq) + .012, yq, zc), CR, r=0); [box((.012, .016, .046), (s.hw(zc + e, yhi) + .003, yhi + .002, zc + e), CR, r=0) for e in (-hw_ * .7, hw_ * .7)]
        for z in (-2.95, .62): box((.012, .026, .050), (s.hw(z, .66) + .004, .66, z), CR, r=0); box((.010, .018, .040), (s.hw(z, .66) + .010, .66, z), M('plastic', '#d8792a'), r=0)
    with half(): side(); sweep([(W_(1.994, y) - .042, y, 1.994) for y in (bt, yg)], round_rect(.018, .060, .006, 1), INNER)
    # the windows and panels of the right side carry their own names
    for k in [k for k in BINS if k[3] and k[1] and (k[1].startswith('windowL') or k[1] == 'wallL')]: pass
    # what differs in front: a window beside the driver, the door on the other side
    flank(s, 'fenderL', 1.996, s.zf, back=None, step=.26); band(1.996, s.zf - .003); stave_(s, 'shell', 1.990, 2.96); sweep([(s.hw(z, 1.137) + .001, 1.137, z) for z in Zs(1.996, 3.17)], HALF(.006, .006), CR)
    La = 1.05; g = lambda a, y: (lambda z: (W_(z, y), y, z))(1.996 + a / La * (s.zA(y) - .040 - 1.996)); L = [(.545 + x, 1.80 + y) for x, y in round_rect(.80, .80, .10, 4)]; openings(g, [0, .12, .545, .97, La], [bt - .012, 1.38, 1.6, 1.8, 2.0, 2.22, yg + .004], [((.12, .97, 1.38, 2.22), L)], (1, 0, 0), M('paint', '#ffffff', 'wallL'), deep=.034, back=INNER); X1 = v3([1, 0, 0]); E = [v3(g(a, b)) for a, b in L]
    skin(lambda u, v: (lambda b: v3(g(.545 + (2 * u - 1) * (.40 - .10 + math.sqrt(max(0, .01 - max(0, abs(b) - .30) ** 2))), 1.80 + b)) - X1 * .016)((v - .5) * .80), 2, [0, .02, .06, .125, .5, .875, .94, .98, 1], X1, M('glass', '#c2d8d4', 'windowL')); sweep(E, [(-.022, -.013), (.004, -.013), (.008, 0), (.004, .013), (-.022, .013)], M('rubber', RUBBER), out=NW, closed=True, sharp=60); sweep([v3(g(.545 + x, 1.80 + y)) for x, y in round_rect(.846, .846, .115, 3)], RIM, IV, out=NW, closed=True, sharp=50); sweep([v3(g(.545 + x, 1.80 + y)) - X1 * .040 for x, y in round_rect(.825, .825, .11, 3)], IRIM, M('matte', WALNUT), out=-X1, closed=True, sharp=50); sweep([v3(g(.60, y)) - X1 * .014 for y in (1.405, 2.195)], round_rect(.018, .022, .004, 1), CR)
    with right():
        flank(s, 'fenderR', dR['z1'], s.zf, back=None, step=.26); band(dR['z1'] + .004, s.zf - .003); post(s, lambda y: 1.996, lambda y: s.zA(y) - .025, dR['top'] + .004, yg + .004, wide=.003); post(s, lambda y: min(dR['z1'] + .002, s.zA(y) - .070), lambda y: s.zA(y) - .022, bt - .012, dR['top'] + .010, wide=.002); jamb(s, dR['z0'] - .035, w=.05); jamb(s, dR['z1'] + .04, w=.05)
    # words on the frieze, clef and notes on the stave: they must be read from left to right on either side
    for k in (1, -1):
        n_ = (k, 0, 0); S = lambda z, y, o: v3([k * (s.hw(z, y) + o), y, z]); letters('SONGS OVER THE HILLS', .056, .0100, (0, 0, 0), M('matte', WINE), .0010, n_, gap=.034, wide=1.05, put=lambda x, y: (lambda z: v3([k * (W_(z, 2.345 + y) + .0115), 2.345 + y, z]))(-.62 - k * x))
        zc = 2.74 if k > 0 else -2.86; painted([S(zc - k * x * GAP, Y0(zc) + (y - 2) * GAP, .0058) for x, y in CLEF], .0145, v3(n_), INKm, .0008)
        Zs = (1.30, .93, .74, .36, .02, -.34, -.53, -1.42, -2.42, -2.62, -2.98) if k > 0 else (-2.46, -1.42, -1.10, -.76, -.57, -.20, .16, .52, .71, 1.12, 1.38); Ks = (1, 2.5, 3, 1.5, 0, 2, 2.5, 1, 1.5, 2, 1)
        for i, (z, kk) in enumerate(zip(Zs, Ks)): beam = i in (1, 5, 8) and k > 0 or i in (3, 7) and k < 0; pair = i in (2, 6, 9) and k > 0 or i in (4, 8) and k < 0; y_ = Y0(z) + (kk - 2) * GAP; note(lambda x, y: S(z - k * x, y_ + y, .0062), INKm, n_, .0205, .118, not beam and not pair and i % 2 == 0)
        for i in ((1, 5, 8) if k > 0 else (3, 7)): e = lambda j: S(Zs[j] - k * .020, Y0(Zs[j]) + (Ks[j] - 2) * GAP + .112, .0062); painted([e(i), e(i + 1)], .016, v3(n_), INKm, .0010)


def roof_(s, W_):
    """the roof: a sign with a round head, a rail of brass, on it the cases of the players and a drum; inside boards in ivory under ribs of walnut, bowls of milk glass"""
    H = s.H; yg = s.yg; CR = M('metal', CHROME); BR = M('metal', BRASS); IV = M('matte', IVORY); INKm = M('matte', INK); WN = M('matte', WINE); WD = M('wood', WALNUT); bare_roof(s, '#6b4a30'); zl = lambda b: s.roof(0, b)[2]; bz = lambda z: (z - zl(0)) / (zl(1) - zl(0)); top = lambda x, z: s.roof(clamp(x / s.roof(1, bz(z))[0], -1, 1), bz(z))[1]
    lin = lambda a, z, d=.033: (lambda p: v3([p[0], min(p[1], H - .022) - d, z]))(s.roof(a, clamp(bz(z)))); m = 9; A = span(-.93, .93, m)
    for i in range(m): a0, a1 = A[i] + .005, A[i + 1] - .005; skin(lambda u, v: lin(lerp(a1, a0, u), lerp(-3.17, 2.80, v)), 1, 6, (0, -1, 0), M('matte', shade(LINER, .92 + .08 * rnd(i, 2))))
    z0 = s.zr - .008; w = (1.98 - z0) / 5
    for z in (z0 + .10, *[z0 + i * w for i in range(1, 5)], 1.95, 2.72): sweep([lin(a, z, .040) for a in (-.985, -.95, -.80, -.4, 0, .4, .80, .95, .985)], [(-.014, -.024), (.012, -.028), (.012, .028), (-.014, .024)], M('matte', WALNUT), out=(0, 1, 0), sharp=30)
    sweep([lin(0, z, .038) for z in (-3.1, 2.7)], [(-.010, -.030), (.002, -.036), (.002, .036), (-.010, .030)], M('wood', WALNUT), out=(0, 1, 0), sharp=30)
    for z in (z0 + 1.5 * w, z0 + 3.5 * w): y = lin(0, z)[1] - .012; lathe([(.030, .012), (.034, -.012), (.014, -.020), (.012, -.030), (.070, -.040), (.074, -.050), (.068, -.054)], (0, y, z), BR, seg=16, smooth_=50); lathe([(.070, -.050), (.074, -.075), (.056, -.105), (.020, -.120), (.001, -.121)], (0, y, z), M('plastic', '#f4ead0'), seg=16)
    with half(): skin(lambda u, v: (lambda b, z: lerp(v3([s.roof(1, b)[0] - .050, yg - .012, z]), v3([s.roof(.92, b)[0], s.roof(.92, b)[1] - .034, z]), v))(clamp(bz(lerp(-3.17, 2.80, u))), lerp(-3.17, 2.80, u)), 10, 1, (-1, -1, 0), M('matte', WALNUT))
    # the sign: a board with a round head on two stays
    zb, yb = 2.700, H + .050; pts = [(-.54, 0), (.54, 0), (.54, .130), (.50, .165), (.20, .165)] + [(.17 * cos(t), .165 + .10 * sin(t)) for t in span(.10, PI - .10, 8)] + [(-.20, .165), (-.50, .165), (-.54, .130)]; pl = lambda o: [(x, yb + y, zb + o) for x, y in pts]; C_.plate(pts, .060, (0, yb, zb), WN, r=.004); SG = M('plastic', '#f4ead0'); [skin(lambda u, v: [lerp(a, b, u), yb + lerp(c_, e, v), zb + .0325], nu, nv, (0, 0, 1), SG) for a, b, c_, e, nu, nv in ((-.522, .522, .014, .150, 9, 3), (-.170, .170, .150, .180, 3, 1))]; fan([(.150 * cos(t), yb + .178 + .084 * sin(t), zb + .0325) for t in span(0, PI, 9)], SG, (0, 0, 1)); [box((.05, .06, .03), (k * .30, yb - .024, zb), CR, r=0) for k in (1, -1)]
    sweep(pl(.030), [(-.004, -.008), (.006, -.007), (.010, 0), (.006, .007), (-.004, .008)], CR, out=(0, 0, 1), closed=True, sharp=60); letters('ALL VOICES', .100, .0185, (0, yb + .080, zb + .0325), WN, .0016, (0, 0, 1), gap=.032, wide=.95); note(lambda x, y: v3([x - .010, yb + .182 + y, zb + .0335]), WN, (0, 0, 1), .017, .066, True)
    for _ in both(): tube([(.42, yb + .10, zb - .028), (.42, yb + .09, zb - .06), (.42, top(.42, zb - .24) + .002, zb - .24)], .009, CR, seg=6, res=1, smooth_=False); [lathe([(.001, .018), (.010, .013), (.012, .003)], (x, yb + .080, zb + .030), M('plastic', '#f0d9a0'), 'z', seg=8) for x in (.505,)]
    # rails, slats, a step to climb up
    za, ze = -2.72, .62
    for _ in both():
        x = .74; Z = span(za + .06, ze - .06, 4); [tube([(x, top(x, z) - .004, z), (x, H + .115, z)], .010, BR, seg=6, res=1, smooth_=False) for z in Z]; [lathe([(.026, -.004), (.024, .006), (.010, .012)], (x, top(x, z), z), BR, seg=8) for z in Z]; tube([(x - .12, H + .115, ze), (x, H + .115, ze - .03), (x, H + .115, za + .03), (x - .12, H + .115, za)], .0125, BR, seg=7, res=2)
    for z in (za, ze): rod((-.62, H + .115, z), (.62, H + .115, z), .0125, BR, 7)
    for z in span(za + .14, ze - .14, 7): box((1.46, .016, .075), (0, H + .030, z), WD, r=0)
    y0 = H + .040; ST = M('leather', '#6b4226'); cello_(( -.33, y0, -.62)); case_((.36, y0, -.18), (.52, .20, .74), '#8a5a34', ST); case_((.38, y0, -1.02), (.50, .24, .66), '#6d2a30', ST); case_((.36, y0 + .245, -.98), (.40, .16, .50), '#4f6a5c', ST)
    p = (.30, y0 + .235, -1.98); lathe([(.001, -.215), (.225, -.215), (.232, -.205), (.232, .205), (.225, .215), (.001, .215)], p, M('matte', WINE), seg=18, smooth_=40); [lathe([(.232, y - .018), (.242, y - .014), (.242, y + .014), (.232, y + .018)], p, BR, seg=20, smooth_=40) for y in (-.195, .195)]; lathe([(.222, .216), (.001, .2175)], p, M('matte', '#efe6cd'), seg=18); _tube([(p[0] + .240 * cos(t), p[1] + (.165 if i % 2 else -.165), p[2] + .240 * sin(t)) for i, t in enumerate(span(0, TAU, 18)[:-1])], .0045, IV, seg=4, res=1, closed=True, smooth_=False)      # the big drum


def case_(p, size, col, strapm):
    """a suitcase lying on the rack: a lid line, corners, two straps, its handle"""
    x, y, z = p; w, h, d = size; m = M('leather', col); BR = M('metal', BRASS); box((w, h, d), (x, y + h / 2, z), m, r=.020, seg=1); sweep([(x + a, y + h * .62, z + b) for a, b in round_rect(w + .004, d + .004, .03, 2)], HALF(.008, .006), BR, out=lambda i, q: (q[0] - x, 0, (q[2] - z) * w / d), closed=True)
    for e in (-.27, .27): sweep([(x - w / 2 - .003, y + .01, z + e * d), (x - w / 2 - .003, y + h + .001, z + e * d), (x + w / 2 + .003, y + h + .001, z + e * d), (x + w / 2 + .003, y + .01, z + e * d)], [(-.001, -.017), (.006, -.015), (.006, .015), (-.001, .017)], strapm, out=lambda i, q: ((q[0] - x), (.4 if q[1] > y + h * .8 else 0), 0)); box((.012, .030, .044), (x + w / 2 + .007, y + h * .62, z + e * d), BR, r=0)
    tube([(x + w / 2, y + h * .42, z - .06), (x + w / 2 + .030, y + h * .42, z - .05), (x + w / 2 + .030, y + h * .42, z + .05), (x + w / 2, y + h * .42, z + .06)], .009, strapm, seg=6, res=2)


def cello_(p):
    """the case of a cello on its back: two round bodies, a neck, clasps, a strap"""
    x, y, z = p; m = M('matte', '#23392f'); BR = M('metal', BRASS); R = curve([(-1.02, .02), (-1.00, .11), (-.86, .245), (-.62, .285), (-.40, .240), (-.24, .195), (-.08, .205), (.08, .235), (.24, .205), (.36, .115), (.44, .080), (.80, .078), (.92, .092), (.98, .070), (1.0, .02)]); hh = lambda t: .135 * min(1, (1 - min(1, abs(t)) ** 14)) + .055 * smooth(.42, .10, t)
    T = [-1.0, -.985, -.95, -.88, -.78, -.62, -.48, -.36, -.24, -.12, 0, .10, .20, .28, .34, .40, .46, .62, .80, .90, .95, .985, 1.0]; L = .98
    def f(u, v): t = float(np.interp(u * (len(T) - 1), range(len(T)), T)); a = PI * v; r = R(t); e = 1 if abs(t) < .99 else .3; return [x + r * math.copysign(abs(cos(a)) ** .55, cos(a)), y + .012 + hh(t) * e * sin(a) ** .55 * (.92 + .08 * sin(a)), z + t * L]
    skin(f, len(T) - 1, [0, .05, .14, .3, .5, .7, .86, .95, 1], (0, 1, 0), m); sweep([(x + k * (R(t) + .002), y + .075, z + t * L) for k, l in ((1, T[1:-1]), (-1, T[-2:0:-1])) for t in l], HALF(.007, .006), BR, out=lambda i, q: (q[0] - x, 0, .001), closed=True)
    [box((.018, .036, .040), (x + k * (R(t) + .004), y + .078, z + t * L), BR, r=0) for k in (1, -1) for t in (-.62, .10, .62)]; [sweep([(x + a * (R(t) + .004), y + .012 + (hh(t) + .003) * b, z + t * L) for a, b in ((-1, .0), (-1, .55), (-.86, .90), (-.5, 1), (.5, 1), (.86, .90), (1, .55), (1, 0))], [(-.001, -.020), (.006, -.018), (.006, .018), (-.001, .020)], M('leather', '#6b4226'), out=lambda i, q: (q[0] - x, max(.05, q[1] - y - .05) * 1.6, 0)) for t in (-.62, .08)]


def tail_(s, W_):
    """the back: three narrow round-headed windows, the flap of the engine with pipes pressed into it, pods with three lamps"""
    CR = M('metal', CHROME); BR = M('metal', BRASS); IV = M('matte', IVORY); INNER = M('matte', LINER); zr = s.zr; yg = s.yg; bt = s.belt; Bk = (0, 0, -1); Zt = lambda x: -3.25 - .05 * (1 - min(1, abs(x)) ** 2); NB = lambda i, p: unit(v3([.1 * p[0], 0, -1]))
    def X(y):
        if y <= s.ys(zr): return s.hw(zr, y) - .004
        if y < bt: t = (y - s.ys(zr)) / s.drop; h, o = s.hx(zr), s.xt(zr); return max(h + (o - h) * max(0, 1 - t ** s.roll) ** (1 / s.roll), W_(zr, bt)) - .004
        return W_(zr, y) - .004
    f = lambda a, b: (lambda x, y: (x, y, Zt(x)))(a * X(min(b, yg)), b if b < yg else yg + (b - yg) / .1 * max(.0005, s.roof(a, 0)[1] - yg - .003)); xw = X(1.9); q = lambda L: [(x / xw, y) for x, y in L]; wins = ((0, .185, 1.590, 1.950, .185), (.460, .160, 1.590, 1.860, .160), (-.460, .160, 1.590, 1.860, .160)); g = lambda a, b: f(a / xw, b)
    openings(f, [-1, -.985, -.93, *[v / xw for v in (-.645, -.460, -.275, -.225, 0, .225, .275, .460, .645)], .93, .985, 1], [1.258, 1.27, 1.285, 1.30, 1.313, 1.3195, 1.33, 1.45, 1.570, 1.75, 1.95, 2.160, 2.27, 2.36, yg, yg + .05, yg + .1], [(((m - r - .024 if m else -.225) / xw if m > -.1 else -.645 / xw, (.225 if not m else .645 if m > 0 else -.275) / xw, 1.570, 2.160), q(arched(m, r, a, b, h, 12))) if m <= 0 else ((.275 / xw, .645 / xw, 1.570, 2.160), q(arched(m, r, a, b, h, 12))) for m, r, a, b, h in wins], Bk, M('paint', '#ffffff', 'tail'), deep=.03, back=INNER)
    for m, r, a, b, h in wins: church(g, m, r, a, b, h, Bk, 'rearwindow', rays=5, turn=NB); sweep([v3(g(x, y)) for x, y in arched(m, r + .020, a - .020, b, h + .020, 10)], RIM, IV, out=NB, closed=True, sharp=50)
    low = lambda: sheet(lambda u, v: (lambda y: (lambda x: [x, y, Zt(x)])(lerp(.806, X(y), u)))(lerp(.335, 1.254, v)), [0, .5, .9, 1], [0, .1, .3, .6, .85, 1], Bk, M('paint', '#ffffff', 'tail'), deep=.03, back=M('matte', PRIMER)); low()
    with right(): low()
    box((1.62, .07, .05), (0, .345, -3.262), M('part', '#2b2725'), r=.010); sweep([(x, 1.300, Zt(x) - .001) for x in span(-.80, .80, 8)], BAND, IV, out=Bk, sharp=30); sweep([(x, 1.300, Zt(x) - .009) for x in span(-.80, .80, 8)], HALF(.007, .005), CR, out=Bk); plate_('CHOIR', (0, 1.435, Zt(0) - .012), .32); box((.26, .05, .012), (0, 1.435, Zt(0) - .004), M('part', '#2b2725'), r=0)
    for _ in both():
        x, y = .600, 1.430; z = Zt(x) - .004; tr = lambda a, b, o=0.: (a, b, Zt(a) - .009 - o); sweep([tr(x + a, y + b) for a, b in round_rect(.330, .094, .046, 4)], [(-.004, -.012), (.012, -.010), (.017, 0), (.010, .010), (-.004, .012)], CR, out=Bk, closed=True, sharp=60); fan([tr(x + a, y + b, .012) for a, b in round_rect(.326, .090, .044, 4)], CR, Bk)
        for dx, col, nm, dead in ((.100, '#d8792a', None, None), (0, '#ff3b26', 'tail', '#7c211b'), (-.100, '#ff7a5a', 'stop', '#8a2a20')): p = tr(x + dx, y, .008); D = [(.034, -.003), (.030, -.016), (.016, -.024), (.001, -.026)]; lathe([(.039, 0), (.039, -.008), (.034, -.010), (.033, -.002)], p, CR, 'z', seg=12, smooth_=50); lathe(D, p, M('plastic', dead or col), 'z', seg=10); nm and lathe([(a, b - .0012) for a, b in D], p, M('glow', col, 'glow:' + nm), 'z', seg=12)
        p = tr(.832, .80); lathe([(.001, -.012), (.018, -.010), (.024, -.004), (.025, .004)], p, M('plastic', '#a8352a'), 'z', seg=10); ring(.026, .004, p, CR, 'z', seg=12, n=4)
        tube([tr(.745, 1.66, -.006), tr(.745, 1.66, .040), tr(.745, 2.10, .040), tr(.745, 2.10, -.006)], .0095, BR, seg=6, res=1, smooth_=False)
    with at('hood'):
        y0 = s.S['hood']['at'][1]; w2, ya, yb = .794, y0 - .425, y0 + .425; h = lambda x, y: (x, y, Zt(x) - .010 - .009 * smooth(.735, .705, abs(x)) * smooth(ya + .055, ya + .085, y) * smooth(yb - .055, yb - .085, y)); PT = lambda x, y, o=0.: v3(h(x, y)) - v3([0, 0, o])
        openings(h, [-w2, -w2 + .03, -.735, -.705, -.45, -.2, 0, .2, .45, .705, .735, w2 - .03, w2], [ya, ya + .03, ya + .055, ya + .085, .8, yb - .085, yb - .055, yb - .03, yb], [], Bk, M('paint', '#ffffff', 'hood'), deep=.020, back=M('matte', '#8d8172'))
        T = span(0, PI, 14); arch_ = [(.655, .560)] + [(.655 * cos(t), .800 + .330 * sin(t)) for t in T] + [(-.655, .560)]; sweep([PT(x, y) for x, y in arch_ + [(q, .560) for q in (-.3, 0, .3)]], [(-.004, -.013), (.008, -.012), (.013, 0), (.008, .012), (-.004, .013)], IV, out=Bk, closed=True, sharp=50)
        for i in range(-4, 5):
            x = i * .134; t1 = .800 + .330 * math.sqrt(1 - ((abs(x) + .05) / .66) ** 2) - .040; sheet(lambda u, v: PT(x + .046 * cos(PI * (1 - u)) * (1 if v < .9 else 1), lerp(.600, t1, v), .002 + .030 * sin(PI * u)), [0, .12, .3, .5, .7, .88, 1], 1, Bk, PAINT(), hem=False); fan([PT(x + .046 * cos(a), t1, .002 + .030 * sin(a)) for a in span(0, PI, 6)], M('matte', '#120f0d'), (0, 1, 0)); ym = .700; slit(PT(x, ym, .0325), Bk, .062, .030); sweep([PT(x - .040, ym + .020, .016), PT(x, ym + .034, .036), PT(x + .040, ym + .020, .016)], HALF(.004, .005), CR, out=Bk)
        p = PT(0, .470); lathe([(.001, -.016), (.022, -.014), (.030, -.003), (.031, 0)], p, BR, 'z', seg=14); tube([p + v3([a, 0, -d]) for a, d in ((0, .012), (0, .030), (.045, .036), (.10, .034))], .0095, BR, seg=7, res=2); lathe([(.010, 0), (.010, -.006), (.001, -.007)], PT(-.07, .470), CR, 'z', seg=10); slit(PT(-.07, .470, .0066), Bk, .008, .002, ax=(0, 1, 0))
        for k in (1, -1): box((.10, .045, .024), (k * .53, yb - .024, Zt(.53) - .016), CR, r=.005); cyl(.009, .11, (k * .53, yb - .002, Zt(.53) - .016), M('metal', '#7f786c'), 'x', seg=8); sweep([(k * .62, y, Zt(.62) + .016) for y in (.46, 1.17)], round_rect(.024, .05, .006, 1), M('matte', '#7f7466'), out=(0, 0, 1))
        for y in (.46, 1.17): sweep([(x, y, Zt(x) + .011) for x in span(-.66, .66, 4)], round_rect(.022, .05, .006, 1), M('matte', '#7f7466'), out=(0, 0, 1))


def bumpers_(s):
    """two bright bars one over the other with a dark gap between them, horns with rubber noses"""
    CR = M('metal', CHROME); KP = M('part', '#2b2725'); RB = M('rubber', '#1f2122')
    for q in ('bumperF', 'bumperB'):
        bw, bh, bd = s.S[q]['size']; x, y, z = s.S[q]['at']; e = 1 if z > 0 else -1; en = lambda t: -(.125 if e > 0 else .090) * abs(t) ** 3.4; T = [0, .25, .45, .62, .76, .87, .95, 1]; TT = [-t for t in T[:0:-1]] + T; bar_ = [(-.012, -.034), (.012, -.034), (.026, -.024), (.031, 0), (.026, .024), (.012, .034), (-.012, .034)]
        with at(q, 'trim'): [sweep([(t * bw / 2, y + dy, z + e * (en(t) + .012)) for t in TT], bar_, CR, out=(0, 0, e), sharp=50) for dy in (-.047, .047)]
        with at(q, 'body'):
            sweep([(t * bw / 2 * .99, y, z + e * en(t)) for t in TT], [(-.006, -.030), (.010, -.030), (.010, .030), (-.006, .030)], KP, out=(0, 0, e), sharp=30); sweep([(t * bw / 2 * .985, y + .047, z + e * (en(t) + .0450)) for t in TT], [(-.003, -.008), (.006, -.006), (.006, .006), (-.003, .008)], RB, out=(0, 0, e), sharp=30)
            for _ in both(): xg = .40; pad((.060, bh * 1.30, .074), (xg, y + .004, z + e * (.038 + en(xg * 2 / bw))), CR, r=.42, n=2); pad((.036, bh * .95, .020), (xg, y + .008, z + e * (.077 + en(xg * 2 / bw))), RB, r=.4, n=1); box((.045, .05, .14), (.44, y, z - e * .08), KP, r=0); [dot((t * bw / 2, y - .047, z + e * (en(t) + .041)), (0, 0, e), .008, M('metal', STEEL), .5) for t in (.14, .62, .88)]


def room_(s, W_):
    """the room of the coach: panelled walls, frames of walnut, racks of brass with what the singers brought, rails with rings, a bench on the box of the engine"""
    c = s.c; fl = s.floor; bt = s.belt; zr = s.zr; BR = M('metal', BRASS); WD = M('wood', WALNUT); WM = M('matte', WALNUT); DW = M('matte', DARKW); LW = M('wood', '#b9854a'); HI = M('leather', WINE); INNER = M('matte', LINER); n = 5; z0 = zr - .008; w = (1.98 - z0) / n; r = w / 2 - .118; at_z = [z0 + (i + .5) * w for i in range(n)]; s.quiet = True; xi = c['track'] / 2 - .2; IV = M('plastic', IVORY)
    X = lambda z, y: s.hw(z, y) - .030; LOW = lambda z: max([fl] + [ay + math.sqrt(max(0, (ar + .02) ** 2 - (z - az) ** 2)) for az, ay, ar in s.arches if abs(z - az) < ar + .02])
    # floor: dark boards, a runner of red loops with a light edge, held by rods of brass; strips of brass where the bags stand
    floorpan(s, -2.385, s.zc + .045, fl, M('wood', '#94683c'), M('part', '#3f3732'))
    for i in range(-5, 6):
        x = i * .160 + .08
        if abs(x) < xi: skin(lambda u, v: [x + (.5 - u) * .005, fl + .0022, lerp(-2.36, 3.0, v)], 1, 1, (0, 1, 0), M('matte', INK))
    skin(lambda u, v: [(1 - 2 * u) * .235, fl + .008, lerp(-1.28, 1.72, v)], 1, 1, (0, 1, 0), M('carpet', WINE)); [skin(lambda u, v: [k * .205 + (.5 - u) * .014, fl + .0105, lerp(-1.27, 1.71, v)], 1, 1, (0, 1, 0), M('carpet', '#c9a552')) for k in (1, -1)]; [box((.50, .012, .024), (0, fl + .012, z), BR, r=0) for z in (-1.28, 1.72)]
    for x in (-.60, -.30, 0, .30, .60): box((.030, .006, .92), (x, fl + .004, -1.835), BR, r=0)
    for _ in both(): [(lathe([(.022, 0), (.020, .008), (.001, .009)], (.45, fl + .001, z), BR, seg=8), ring(.018, .0035, (.45, fl + .013, z + .012), BR, seg=10, n=3)) for z in (-2.28, -1.36)]
    def side(k_, za, zb, bays):
        skin(lambda u, v: (lambda z: (lambda y: [X(z, y), y, z])(lerp(LOW(z), 1.300, v)))(lerp(za, zb, u)), sorted({0, 1, *[clamp((q - za) / (zb - za)) for q in s.cols(za, zb, .45)]}), [0, .5, 1], (-1, 0, 0), M('matte', '#6b4426'))
        for a, b in bays:                                                # a field with a round head in a frame
            zc, hw_ = (a + b) / 2, (b - a) / 2 - .050; yb = max(fl + .115, *[LOW(z) + .045 for z in span(zc - hw_, zc + hw_, 6)]); ht = .13; L = [(zc + hw_, yb), *[(zc + hw_ * cos(t), 1.225 - ht + ht * sin(t)) for t in span(0, PI, 6)], (zc - hw_, yb)]; F_ = lambda p, o: v3([X(*p) - o, p[1], p[0]]); fan([F_(p, .005) for p in L], LW, (-1, 0, 0)); sweep([F_(p, 0) for p in L], FR_, WM, out=(-1, 0, 0), closed=True, sharp=50)
        Z = [za, *[z for z in (-2.05, -1.2, .2, 1.4, 2.5, 2.8) if za + .1 < z < zb - .1], zb]; sweep([(W_(z, bt + .025) - .066, bt + .010, z) for z in Z], round_rect(.088, .024, .009, 2), WD); sweep([(W_(z, bt + .025) - .1105, bt + .010, z) for z in Z], HALF(.007, .005), BR, out=(-1, 0, 0))
        for a, b in s_floor(s, za, zb): sweep([(X(z, fl + .05) - .012, fl + .050, z) for z in span(a, b, 4 if b - a > 1 else 1)], round_rect(.018, .090, .005, 1), DW)
    bays = [(a, b) for a, b in zip([-2.375, -1.78, -1.20, -.45, .30, .95, 1.45], [-1.78, -1.20, -.45, .30, .95, 1.45, 1.985])]
    with half():
        side(1, -2.385, 1.990, bays)
        for m in at_z: L = arched(m, r + .012, 1.393, 1.870, .367); sweep([(W_(z, y) - .036, y, z) for z, y in L], IRIM, WM, out=(-1, 0, 0), closed=True, sharp=50)
        for i in range(1, n): z = z0 + i * w; sweep([(W_(z, y) - .036, y, z) for y in (1.345, 2.30)], [(-.002, -.034), (.012, -.030), (.012, .030), (-.002, .034)], WM, out=(-1, 0, 0), sharp=30)
        for z in (z0 + 2 * w, z0 + 4 * w): p = v3([W_(z, 1.98) - .050, 1.98, z]); lathe([(.024, 0), (.022, -.008), (.001, -.010)], p, BR, 'x', seg=10); tube([p, p + v3([-.045, -.010, 0]), p + v3([-.050, .020, 0])], .006, BR, seg=6, res=2); lathe([(.012, .016), (.030, .030), (.036, .060), (.030, .090), (.042, .110)], p + v3([-.050, 0, 0]), M('plastic', '#f4ead0'), seg=12)      # a tulip of milk glass
        # the rack: three rods and slats on brackets, over the windows
        ra, rb = -2.60, 1.86; xo = lambda z: W_(z, 2.3) - .040; [rod((q, y, ra), (q, y, rb), t, BR, 5) for q, y, t in ((.690, 2.352, .010), (.705, 2.292, .007), (.800, 2.280, .005), (.885, 2.280, .005))]
        for i in range(1, n): z = z0 + i * w + .001; tube([(xo(z), 2.250, z), (xo(z) - .04, 2.274, z), (.705, 2.284, z), (.690, 2.352, z)], .0085, BR, seg=6, res=1, smooth_=False); rod((xo(z), 2.170, z), (.80, 2.276, z), .007, BR, 5)
        rod((.655, 2.190, ra), (.655, 2.190, rb), .012, BR, 8); [tube([(.655, 2.190, z), (.655, 2.250, z + .001), (.705, 2.284, z)], .0075, BR, seg=5, res=1, smooth_=False) for z in (z0 + w * i for i in range(1, n))]
        for i in range(5): z = -2.05 + i * .85; box((.005, .115, .026), (.655, 2.130, z), HI, r=0); box((.008, .020, .030), (.655, 2.205, z), HI, r=0); ring(.043, .0078, (.655, 2.034, z), IV, 'x', seg=10, n=3)
    # what lies in the racks: song books, a fiddle in its case, a hat, a scarf
    y = 2.288; [box((.17, .026, .23), (.80 + .006 * rnd(i), y + .013 + .027 * i, .62), M('matte', (WINE, '#2f4d5c', '#4f6a5c')[i % 3]), (0, 8 * (rnd(i, 2) - .5), 0), r=0) for i in range(4)]; [box((.16, .018, .22), (-.80, y + .010 + .020 * i, -.74), M('matte', ('#2f4d5c', WINE, '#c0a262')[i % 3]), (0, 10 * (rnd(i, 4) - .5), 0), r=0) for i in range(5)]
    pad((.19, .095, .74), (-.80, y + .048, .46), M('leather', '#3a2a22'), r=.35, n=3, bend=lambda p: type(p)((p.x * (1 - .35 * smooth(-.02, .30, p.z)), p.y, p.z))); [box((.200, .012, .020), (-.80, y + .050, z), BR, r=0) for z in (.28, .52)]
    q = (.80, y, -.60); q = (.80, y + .006, -.60); lathe([(.105, 0), (.110, .006), (.072, .010), (.070, .070), (.001, .088)], q, M('cloth', '#6a5a48'), seg=12, smooth_=50); lathe([(.0725, .012), (.0725, .030)], q, M('matte', WINE), seg=16); pad((.17, .075, .34), (.80, y + .036, -1.72), M('plaid', '#4f6a5c'), r=.45, n=2)
    # the end: a box over the engine with doors in it, a bench with buttons on it
    zb = -2.392; skin(lambda u, v: [(1 - 2 * u) * .985, lerp(fl - .02, 1.215, v), zb], 1, 1, (0, 0, 1), M('wood', '#7d5029')); D_ = lambda x0, x1, y0, y1: [(x1, y0), (x1, y1 - .06), ((x0 + x1) / 2 + (x1 - x0) * .36, y1 - .015), ((x0 + x1) / 2, y1), ((x0 + x1) / 2 - (x1 - x0) * .36, y1 - .015), (x0, y1 - .06), (x0, y0)]
    for i, (a, b) in enumerate(((-.93, -.50), (-.45, -.02), (.02, .45), (.50, .93))): L = D_(a + .02, b - .02, .56, 1.13); fan([(x, y_, zb + .003) for x, y_ in L], LW, (0, 0, 1)); sweep([(x, y_, zb) for x, y_ in L], [(-.002, -.010), (.010, -.008), (.013, 0), (.007, .007), (-.002, .010)], WM, out=(0, 0, 1), closed=True, sharp=40); [slit(((a + b) / 2, .64 + j * .030, zb + .0035), (0, 0, 1), .22, .010) for j in range(4)]; lathe([(.014, 0), (.008, .010), (.013, .018), (.001, .024)], ((a if i % 2 else b) + (.05 if i % 2 else -.05), .86, zb + .003), BR, 'z', seg=8)
    sweep([(x, 1.214, zb - .010) for x in (-.975, .975)], round_rect(.034, .060, .010, 2), WD, out=(0, 1, 0)); skin(lambda u, v: [(1 - 2 * u) * lerp(.97, .84, v), 1.214, lerp(zb, -3.20, v)], 2, 2, (0, 1, 0), DW); skin(lambda u, v: [(1 - 2 * u) * lerp(.97, .84, v), 1.196, lerp(zb, -3.20, v)], 1, 1, (0, -1, 0), DW)
    P = Pillow(lambda x, h, d: v3([x, 1.222 + d, -2.99 + h]), 1.76, .60, [(0, .050), (.10, .075), (.50, .078), (.60, .066)], HI, r=.06, r0=.03, roll=.034, bulge=.012, base=.0, rows=2, welt=M('plastic', '#c9a552'), welt2=False, zones=[(-1, 1, HI)]); diamonds(lambda u, v: (lambda p: [p[0], p[1] + .004, p[2]])(P.P(lerp(-.93, .93, u), lerp(.05, .55, v))), 9, 2.5, (0, 1, 0), M('cord', WINE), .012, buttons=BR, rim=0)
    diamonds(lambda u, v: [lerp(.80, -.80, u) * lerp(1, .97, v), lerp(1.255, 1.535, v), lerp(-3.085, -3.170, v)], 9, 1.5, (0, .2, 1), HI, .018, buttons=BR); sweep([(x, 1.548, -3.170) for x in (-.80, .80)], round_rect(.030, .045, .010, 2), WD, out=(0, 1, 0)); skin(lambda u, v: [(1 - 2 * u) * .80, lerp(1.535, 1.555, v), lerp(-3.185, -3.21, v)], 1, 1, (0, 1, 0), DW)
    with half(): skin(lambda u, v: (lambda z: [min(s.hw(z, 1.25) - .030, W_(z, bt + .03) - .040), lerp(1.20, 1.33, v), z])(lerp(-3.19, -2.385, u)), 6, 1, (-1, 0, 0), M('wood', '#7d5029')); sweep([(W_(z, bt + .025) - .074, bt + .012, z) for z in span(-3.16, -2.385, 5)], round_rect(.070, .022, .008, 1), WD)
    s.quiet = False


FR_ = [(-.002, -.010), (.012, -.006), (.008, .006), (-.002, .010)]
def s_floor(s, a, b):
    """the pieces of a side between the wheel houses"""
    c = [a]; [c.extend((az - ar - .03, az + ar + .03)) for az, _, ar in sorted(s.arches)]; c.append(b); return [(p, q) for p, q in zip(c[::2], c[1::2]) if q - p > .08]


def floorpan(s, z0, z1, y, top, below, inset=.025, w=None):
    xi = s.c['track'] / 2 - .2; cut_ = sorted({z0, z1, *[z for az, ay, r in s.arches for z in (az - math.sqrt(max(0, r * r - (y - ay) ** 2)), az + math.sqrt(max(0, r * r - (y - ay) ** 2))) if z0 < z < z1]})
    for a, b in zip(cut_, cut_[1:]):
        m = (a + b) / 2; inside = any(abs(m - az) < r for az, _, r in s.arches); W = (lambda z: xi) if inside else (lambda z: (w or s.hw(z, y)) - inset); n = max(1, round((b - a) / .6))
        skin(lambda u, v: [(1 - 2 * u) * W(lerp(a, b, v)), y, lerp(a, b, v)], [0, .12, .5, .88, 1], n, (0, 1, 0), top); skin(lambda u, v: [(1 - 2 * u) * W(lerp(a, b, v)), y - .028, lerp(a, b, v)], 1, n, (0, -1, 0), below)


def cabin_(s):
    """the console of an organ: walnut, stops of ivory in two rows, a row of keys along its edge; a metronome, a board with the numbers of the songs behind the driver"""
    W0 = C_.dashboard; C_.dashboard = lambda *a, **k: None; cabin(s, back=-2.385, wall=False, tunnel=False, carpet='#4a1a22', vents=False, shelf=False, mat=False); C_.dashboard = W0
    for k, l in BINS.items():                                            # the plain floor of the library would lie in the wheel houses
        if k[0] == 'shell': l[:] = [x for x in l if not (np.ptp(x[0][:, 1]) < .01 and s.floor - .04 < x[0][:, 1].mean() < s.floor + .02 and np.ptp(x[0][:, 2]) > 1)]
    CR = M('metal', CHROME); BR = M('metal', BRASS); HI = M('leather', '#5a1c26'); WD = M('wood', WALNUT); DW = M('wood', DARKW); IV = M('plastic', IVORY); BK = M('plastic', '#16130f'); yd = s.belt; zc = s.zc; fl = s.floor; xi = s.c['track'] / 2 - .2; zf = zc + .045
    TOP = [(.03, s.ft(zc) - .036 - yd), (-.040, -.006), (-.110, -.008), (-.170, -.010), (-.204, -.018), (-.221, -.034), (-.221, -.050), (-.208, -.062)]; LOW = [(-.208, -.062), (-.199, -.068), (-.198, -.095), (-.199, -.120), (-.201, -.150), (-.204, -.170), (-.262, -.176), (-.268, -.184), (-.264, -.206), (-.222, -.212), (-.206, -.246), (-.08, -.252)]
    ym = yd - .114; rx = -.004; b = Board(s, TOP, LOW, HI, WD, yd, holes=[(rx, ym, .197, .069)], parts=[(0, 5, WD), (5, 8, BK), (8, 11, DW)], steps=16); on = b.on; radio_slot(rx, ym, min(on(rx + p * .1, ym + q * .036)[2] for p in (-1, 0, 1) for q in (-1, 0, 1)) - .001, bezel=BR); f = b.fT; g = b.fL
    b.seam(yd - .066, [(-.002, -.0045), (.0036, 0), (-.002, .0045)], BR, .0006); sweep([v3(f(x, 4.4)) + v3([0, .0006, -.0006]) for x in b.XS[1:-1:2]], [(-.001, -.0018), (.0016, 0), (-.001, .0018)], M('plastic', '#c9a552'), out=(0, .8, -.6))
    # the keys
    m = 58; x0 = -b.H0 * .975; w = -2 * x0 / m; K = lambda x, t, o: v3(g(x, t)) + v3([0, o, 0])
    for i in range(m):
        x = x0 + i * w; a, e = x + .0009, x + w - .0009; skin(lambda u, v: K(lerp(e, a, u), lerp(5.12, 5.94, 1 - v), .0045) - v3([0, .003 * (v == 0), .0]), 1, 1, (0, 1, -.1), IV); skin(lambda u, v: v3(g(lerp(e, a, u), 5.94)) + v3([0, .0045 - .017 * (1 - v), -.0062]), 1, 1, (0, 0, -1), IV)
        if (i % 7) not in (2, 6) and i < m - 1: p = K(x + w, 5.34, .010); box((w * .52, .012, .034), p, BK, (4, 0, 0), r=0)
    for k in (1, -1): p = K(k * b.H0 * .987, 5.5, .006); box((.018, .032, .066), p, WD, r=0)
    # stops: ivory faces on turned stems, two rows; the names are only lines of ink
    for j, y in enumerate((ym + .021, ym - .021)):
        for i in range(6): x = -.156 - i * .046 - .010 * j; p = on(x, y); lathe([(.0155, 0), (.0065, .008), (.0160, .018), (.0135, .0275)], p, BK, '-z', seg=7, smooth_=70); lathe([(.0135, .0272), (.001, .0285)], p, M('plastic', '#c4392e' if (i, j) == (4, 1) else IVORY), '-z', seg=10); slit(v3(p) + v3([0, .002, -.0275]), (0, 0, -1), .014, .0016, M('matte', INK)); slit(v3(p) + v3([0, -.0025, -.0275]), (0, 0, -1), .009, .0014, M('matte', INK))
    # a clock, the lid of the passenger with an inlaid clef
    x = -.500; p = v3(on(x, ym)); lathe([(.045, -.001), (.046, .010), (.041, .014), (.039, .008)], p, BR, '-z', seg=20, smooth_=50); lathe([(.040, .008), (.001, .0085)], p, M('plastic', '#f7efd8'), '-z', seg=18); [box((.0018, .008 if i % 3 == 0 else .004, .001), p + v3([.033 * sin(i / 12 * TAU), .033 * cos(i / 12 * TAU), -.0090]), BK, (0, 0, -i * 30), r=0) for i in range(12)]; [box((.0024, l, .0010), p + v3([-sin(a) * l * .42, cos(a) * l * .42, -.0098 - .0008 * i]), BK, (0, 0, math.degrees(a)), r=0) for i, (a, l) in enumerate(((1.1, .022), (-.5, .030)))]
    b.lid(-.700, ym - .001, .290, .080, WD, up=.005, seam=True); q = on(-.700, ym, .0085); tube([v3(on(-.700 + a, ym - .022, .005)) + v3([0, 0, -d]) for a, d in ((.035, 0), (.032, .016), (-.032, .016), (-.035, 0))], .0042, BR, seg=6, res=1); painted([v3(on(-.700 - X_ * .0072, ym + .010 + (Y_ - 1.85) * .0072, .0085)) for X_, Y_ in CLEF], .0030, v3([0, 0, -1]), M('metal', '#e2c67a'), .0008); [painted([on(-.700 + d_ * e_, ym + .010, .0082) for e_ in (.028, .115)], .003, v3([0, 0, -1]), M('metal', '#e2c67a'), .0008) for d_ in (1, -1)]
    for i in range(-7, 3): slit(v3(f(i * .078, .9)), (0, 1, -.2), .056, .010)
    had = {k: len(l) for k, l in BINS.items()}; C_.binnacle(s, WINE, chrome=True, kind='leather'); hood_back(s, '#1d0d10')
    for k, l in BINS.items():                                            # the hood of the dials reaches the post of the windscreen: it keeps inside of it
        for P_ in (q[0] for q in l[had.get(k, 0):] if k[0] == 'shell'): P_[:, 0] = np.minimum(P_[:, 0], [s.up(z, max(y, s.belt + .03)) - .058 for x, y, z in P_])
    # a metronome on the dashboard, screwed down
    p = v3(f(-.46, 2.0)); n_ = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; V = [p + v3([a * .040, 0, d * .034]) for a, d in n_] + [p + v3([a * .018, .135, d * .016]) for a, d in n_]; mesh(V, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], WD); box((.092, .012, .080), p + v3([0, .006, 0]), M('matte', DARKW), r=0); a_ = lambda t, x_=0.: p + v3([x_ * (1 - t * .5), .135 * t, lerp(-.0375, -.0195, t)]); fan([a_(.16, .022), a_(.94, .022), a_(.94, -.022), a_(.16, -.022)], IV, (0, .1, -1)); painted([a_(.12), a_(.98, -.020)], .0040, unit(v3([0, .13, -1])), BR, .0030); lathe([(.001, -.004), (.010, -.002), (.010, .002), (.001, .004)], a_(.66, -.014) + v3([0, 0, -.005]), BR, 'z', seg=8)
    under_(s, b)


def under_(s, b):
    W_ = lambda z, y: s.up(z, y) + .004
    """all that is low down in front: a sewn front wall, wheel houses in hide, a rest for the foot, a heater, a shelf, pipes; the wall behind the driver, the step at the door"""
    fl, zc = s.floor, s.zc; zf = zc + .045; BR = M('metal', BRASS); CR = M('metal', CHROME); HI = M('leather', WINE); WD = M('wood', WALNUT); WM = M('matte', WALNUT); LW = M('wood', '#b9854a'); AL = M('metal', '#c3c3bb'); s.quiet = True; xi = s.c['track'] / 2 - .2; az, ay, ar = s.arches[0]; IV = M('plastic', IVORY); wf = s.hw(zf, .9) - .045
    diamonds(lambda u, v: [(1 - 2 * u) * wf, lerp(.665, 1.070, v), zf - .016], 8, 2, (0, 0, -1), HI, .015); box((2 * wf, .014, .012), (0, .656, zf - .020), BR, r=0); skin(lambda u, v: [(1 - 2 * u) * .84, s.belt - .252, lerp(zc - .09, zf - .010, v)], 1, 1, (0, -1, 0), M('matte', '#17120f'))
    z0 = az + math.sqrt(ar * ar - (fl - ay) ** 2) + .03; XW = 1.050; sheet(lambda u, v: [(1 - 2 * u) * lerp(s.hw(2.5, fl) - .05, wf, v), fl + .009, lerp(z0, zf - .19, v)], 1, 1, (0, 1, 0), M('rubber', '#2e2320'), r=.003, deep=.006); [sweep([(k * x, fl + .0095, z0 + .02), (k * x, fl + .0095, zf - .20)], [(-.001, -.006), (.004, -.003), (.004, .003), (-.001, .006)], M('rubber', '#43342f'), out=(0, 1, 0)) for x in (.34, .42, .50, .58, .66, .74) for k in (1, -1)]
    with half():
        dr = lambda u, v: (lambda t: [lerp(xi - .012, XW, v), max(fl, ay + sin(t) * (ar + .018)), az + cos(t) * (ar + .018)])(lerp(0.17, PI - .17, u)); skin(dr, 12, 1, lambda p: (0, p[1] - ay, p[2] - az), HI); skin(lambda u, v: (lambda t: [xi - .012, lerp(fl, max(fl, ay + sin(t) * (ar + .018)), v), az + cos(t) * (ar + .018)])(lerp(.17, PI - .17, u)), 12, 1, (-1, 0, 0), HI); sweep([dr(u, 0) for u in span(0, 1, 12)], [(-.003, -.004), (.004, 0), (-.003, .004)], M('plastic', '#c9a552'), out=lambda i, p: (-.6, p[1] - ay, p[2] - az))
        az2 = s.arches[1][0]; d2 = lambda u, v: (lambda t: [lerp(xi - .012, XW, v), max(fl, ay + sin(t) * (ar + .018)), az2 + cos(t) * (ar + .018)])(lerp(.17, PI - .17, u)); skin(d2, 12, 1, lambda p: (0, p[1] - ay, p[2] - az2), M('metal', '#aaa598')); skin(lambda u, v: (lambda t: [xi - .012, lerp(fl, max(fl, ay + sin(t) * (ar + .018)), v), az2 + cos(t) * (ar + .018)])(lerp(.17, PI - .17, u)), 12, 1, (-1, 0, 0), M('metal', '#aaa598')); sweep([d2(u, 0) for u in span(0, 1, 10)], HALF(.012, .006), BR, out=lambda i, p: (0, p[1] - ay, p[2] - az2))
    # the lining beside the driver, and the short piece before the door
    fd = [(2.02, 2.42), (2.44, 2.98)]; X = lambda z, y: s.hw(z, y) - .030; LOW = lambda z: max(fl, ay + math.sqrt(max(0, (ar + .02) ** 2 - (z - az) ** 2)) if abs(z - az) < ar + .02 else fl)
    skin(lambda u, v: (lambda z: (lambda y: [X(z, y), y, z])(lerp(LOW(z), 1.300, v)))(lerp(1.988, 3.138, u)), 8, 2, (-1, 0, 0), M('matte', '#6b4426')); sweep([(W_(z, s.belt + .025) - .066, s.belt + .010, z) for z in span(1.985, 2.86, 3)], round_rect(.088, .024, .009, 2), WD); sweep([(W_(z, s.belt + .025) - .1105, s.belt + .010, z) for z in span(1.985, 2.86, 3)], HALF(.007, .005), BR, out=(-1, 0, 0))
    for a, e in fd: zc_, hw_ = (a + e) / 2, (e - a) / 2 - .030; yb = max(LOW(z) for z in span(zc_ - hw_, zc_ + hw_, 6)) + .045; L = [(zc_ + hw_, yb), *[(zc_ + hw_ * cos(t), 1.095 + .13 * sin(t)) for t in span(0, PI, 6)], (zc_ - hw_, yb)]; F_ = lambda p, o: v3([X(*p) - o, p[1], p[0]]); fan([F_(p, .007) for p in L], LW, (-1, 0, 0)); sweep([F_(p, .002) for p in L], FR_, WM, out=(-1, 0, 0), closed=True, sharp=50)
    with right(): skin(lambda u, v: (lambda z: [X(z, 1.0), lerp(fl, 1.290, v), z])(lerp(2.935, 3.138, u)), 2, 1, (-1, 0, 0), M('matte', '#6b4426')); [sweep([(s.hw(z, y) - .087, y, z) for y in (s.sill + .03, .80, 1.305)], round_rect(.030, .072, .006, 1), M('rubber', RUBBER)) for z in (1.996, 2.902)]      # lips the door closes on
    with right(): sheet(lambda u, v: [s.hw(lerp(2.42, 2.90, v), .46) - .030 - .16 * u, fl + .013, lerp(2.42, 2.90, v)], [0, .04, .96, 1], 1, (0, 1, 0), BR, r=.002, deep=.008); [box((.012, .004, .44), (s.hw(2.66, .46) - .050 - i * .030, fl + .015, 2.66), M('rubber', '#2e2320'), r=0) for i in range(5)]
    # a rest for the foot, the heater with its bow, a shelf with a lip, wires
    t = lambda q: (fl + .040 + q * .130, zf - .205 + q * .095); sheet(lambda u, v: [lerp(.700, .800, u), t(v)[0], t(v)[1]], 1, 1, (0, 1, -1), M('rubber', '#2e2320'), r=.003, deep=.016); [sweep([(.712, *t(q)), (.788, *t(q))], [(-.001, -.006), (.004, 0), (-.001, .006)], M('rubber', '#43342f'), out=(0, .7, -.7)) for q in span(.15, .85, 4)]
    x, y, z = -.21, .800, zf - .090; pad((.250, .200, .130), (x, y, z), M('plastic', '#2c211b'), r=.20, n=2); lathe([(.075, 0), (.078, .010), (.066, .012)], (x, y, z - .062), BR, '-z', seg=18, smooth_=50); skin(lambda u, v: [x + .070 * v * cos(u * TAU), y + .070 * v * sin(u * TAU), z - .066], 14, [.01, 1], (0, 0, -1), M('matte', '#0b0a09')); [box((2 * math.sqrt(.068 ** 2 - (i * .018) ** 2), .004, .010), (x, y + i * .018, z - .070), BR, (25, 0, 0), r=0) for i in range(-3, 4)]; [tube([(x + k * .09, y - .09, z), (x + k * .09, y - .20, z + .010), (x + k * .10, fl + .02, z + .045)], .011, M('metal', '#b0703c'), seg=6, res=2) for k in (1, -1)]
    ys = .960; xa, xb = -.820, -.385; sheet(lambda u, v: [lerp(xb, xa, u), ys, lerp(zc - .185, zf - .030, v)], [0, .02, .98, 1], [0, .05, .95, 1], (0, 1, 0), WD, r=.004, deep=.014, back=M('matte', DARKW)); sweep([(x_, ys + .014, zc - .182) for x_ in (xa, xb)], round_rect(.050, .014, .005, 1), WD, out=(0, 1, 0)); sweep([(x_, ys + .044, zc - .182) for x_ in (xa, xb)], round_rect(.007, .018, .002, 1), BR, out=(0, 1, 0)); [box((.014, .124, .190), (x_, ys + .0565, zc - .075), WD, r=0) for x_ in (xa + .006, xb - .006)]; [box((.21, .024, .15), (-.62 + .01 * i, ys + .014 + .025 * i, zc - .080), M('matte', ('#2f4d5c', WINE)[i % 2]), (0, 6 * i, 0), r=0) for i in range(3)]
    loom([(.82, 1.050, zf - .040), (.40, 1.042, zf - .042), (-.10, 1.046, zf - .042), (-.82, 1.050, zf - .040)], n=0)
    # the wall behind the driver: panels, glass between brass posts, a board with the numbers of the songs
    zp = 1.560; x0, x1 = .375, .985; yb = .880; skin_ = lambda d, m: (skin(lambda u, v: [lerp(x0, xi - .012, u), lerp(fl, yb, v), zp + d * .012], 1, 1, (0, 0, d), m), skin(lambda u, v: [lerp(x0, x1, u), lerp(yb, 1.300, v), zp + d * .012], 1, 1, (0, 0, d), m)); skin_(1, M('wood', '#7d5029')); skin_(-1, M('wood', '#7d5029'))
    for d in (1, -1):
        for a, e, y0, h_ in ((x0 + .035, xi - .045, fl + .06, .86), (x0 + .035, .660, .90, 1.265), (.700, x1 - .035, .90, 1.265)): L = [(e, y0), *[((a + e) / 2 + (e - a) / 2 * cos(t_), h_ - .07 + .07 * sin(t_)) for t_ in span(0, PI, 7)], (a, y0)]; fan([(p, q, zp + d * .0150) for p, q in L], LW, (0, 0, d)); sweep([(p, q, zp + d * .012) for p, q in L], [(-.002, -.009), (.009, -.007), (.012, 0), (.006, .006), (-.002, .009)], WM, out=(0, 0, d), closed=True, sharp=40)
    sweep([(x_, 1.312, zp) for x_ in (x0 - .012, x1)], round_rect(.030, .050, .009, 2), WD, out=(0, 1, 0)); sweep([(x0 - .004, y_, zp) for y_ in (fl, 1.300)], round_rect(.030, .040, .008, 1), WD); [rod((x_, 1.32, zp), (x_, s.H - .055, zp), .0125, BR, 8) for x_ in (x0 + .005,)]; rod((x0 + .005, 1.760, zp), (s.up(zp, 1.76) - .040, 1.760, zp), .0100, BR, 7); [lathe([(.024, -.006), (.022, .008), (.012, .012)], (x0 + .005, y_, zp), BR, seg=10) for y_ in (1.328,)]
    bx, by, bw, bh = .690, 1.540, .30, .38
    for d in (1, -1): sheet(lambda u, v: [bx + (u - .5) * bw, by + (v - .5) * bh, zp + d * .006], [0, .04, .96, 1], [0, .03, .97, 1], (0, 0, d), WD, r=.003, deep=.006)
    tube([(bx - .10, by + bh / 2, zp), (bx - .07, 1.758, zp), (bx + .07, 1.758, zp), (bx + .10, by + bh / 2, zp)], .003, BR, seg=4, res=1, smooth_=False)
    for d in (1, -1):
        letters('SONGS', .036, .0062, (bx, by + .150, zp + d * .0065), M('metal', '#e2c67a'), .0012, (0, 0, d), gap=.014); box((bw - .03, .004, .004), (bx, by + .118, zp + d * .007), BR, r=0)
        for i, t_ in enumerate(('124', '87', '207')): y_ = by + .065 - i * .088; skin(lambda u, v: [bx + (u - .5) * .20, y_ + (v - .5) * .074, zp + d * .0080], 1, 1, (0, 0, d), IV); letters(t_, .056, .0095, (bx, y_, zp + d * .0080), M('matte', INK), .0012, (0, 0, d), gap=.016)
    # the rail and the low wall beside the door
    with right():
        zq = 1.800; tube([(.560, fl, zq), (.560, 1.360, zq), (.600, 1.420, zq), (.900, 1.420, zq), (.950, 1.400, zq)], .0140, BR, seg=8, res=3); rod((.560, 1.36, zq), (.560, s.H - .050, zq), .0140, BR, 8); lathe([(.040, 0), (.036, .008), (.018, .014)], (.560, fl + .002, zq), BR, seg=12)
        for d in (1, -1): sheet(lambda u, v: [lerp(.585, .985, u), lerp(.880, 1.290, v), zq + d * .010], [0, .03, .97, 1], [0, .03, .97, 1], (0, 0, d), M('wood', '#7d5029'), r=.004, deep=.010); L = [(.945, .925), *[(.785 + .160 * cos(t_), 1.175 + .07 * sin(t_)) for t_ in span(0, PI, 7)], (.625, .925)]; fan([(p, q, zq + d * .0125) for p, q in L], LW, (0, 0, d)); sweep([(p, q, zq + d * .010) for p, q in L], [(-.002, -.009), (.009, -.007), (.012, 0), (.006, .006), (-.002, .009)], WM, out=(0, 0, d), closed=True, sharp=40)
        [lathe([(.016, 0), (.016, .012), (.001, .016)], (.572, y_, zq), BR, 'x', seg=8) for y_ in (.93, 1.24)]
    s.quiet = False


def seats_(s):
    """seats of an old coach: a shell of bent walnut, ribbed velvet in wine between rolls of hide with a gold welt, a white cloth over the head, a bow of brass on top for those who stand; behind it a pocket of brass with a song book"""
    x0, y0, z0 = s.S['seatL']['at']; w, h, d = s.S['seatL']['size']; B = y0 - h / 2; HI = M('leather', '#5f1d28'); CO = M('cord', WINE); WE = M('plastic', '#c9a552'); BR = M('metal', BRASS); WD = M('wood', WALNUT); W = w * .94; HB = h * .60; T = tilt((x0, B + h * .300, z0 - d * .25), 10); IV = M('cloth', '#efe7d2'); IR = M('part', '#33291f')
    with at('seatL'):
        a = Pillow(T, W, HB, [(0, .050), (.13, .072), (.27, .056), (.40, .046), (HB, .034)], HI, r=.150, r0=.035, taper=.016, roll=.034, bulge=.010, base=-.020, zones=[(-1, -.70, HI), (-.70, .70, CO), (.70, 1, HI)], welt=WE, rows=8, wing=(.024, .58), welt2=False, seams=[(lambda q: HB * .34 + .030 * (1 - q * q), .008, .009)])
        yc = B + h * .250; c = Pillow(lie((x0, yc, z0 - d * .27), 4), W, d * .80, [(0, .040), (.12, .052), (.28, .058), (d * .80, .032)], HI, r=.080, r0=.035, roll=.034, front=.056, bulge=.016, base=-.020, zones=[(-1, -.70, HI), (-.70, .70, CO), (.70, 1, HI)], welt=WE, rows=7, wing=(.012, .62), welt2=False)
        # the cloth over the head, scalloped, with a small clef
        up = v3(T(0, .1, 1)) - v3(T(0, .1, 0)); CL = lambda u, v: (lambda q: v3(a.P(q, lerp(HB * .70 - .014 * abs(sin(u * 5 * PI)), HB - .004, v))) + up * .0060)(lerp(-.66, .66, u)); skin(CL, 20, [0, .25, .6, .85, 1], up, IV); skin(lambda u, v: (lambda q: lerp(v3(a.P(q, HB - .004)) + up * .0060, v3(T(q * a.half(HB) * 1.0, HB + .0085, -.018)), v))(lerp(-.66, .66, u)), 6, 1, (0, 1, 0), IV); painted([v3(a.P(X_ * .016 / (W * .5), HB * .835 + (Y_ - 1.85) * .0125)) + up * .0066 for X_, Y_ in CLEF], .0052, up, M('matte', WINE), .0012)
        # the shell behind: bent wood with a bright edge
        E = lambda u, v: (lambda q, hh: T(q * (a.half(clamp(hh, .002, HB - .002)) + .008), hh, -.034 - .030 * (1 - q * q)))(2 * u - 1, lerp(-.075, HB + .006, v)); vs = [0, .3, .6, .75, .86, .93, .97, 1]; sheet(E, [0, .06, .25, .5, .75, .94, 1], vs, -up, WD, r=.003, deep=.008, back=M('matte', DARKW))
        for k in (1, -1): _tube([T(k * (a.half(clamp(hh, .002, HB - .002)) + .004), hh, -.026) for hh in (-.075, HB * .3, HB * .6, HB * .75, HB * .86, HB * .94, HB)], .0068, BR, seg=5, res=1)
        P = lambda x, hh, o: T(x, hh, o); tube([P(-.150, HB - .040, -.050), P(-.150, HB + .035, -.054), P(-.118, HB + .066, -.055), P(.118, HB + .066, -.055), P(.150, HB + .035, -.054), P(.150, HB - .040, -.050)], .0105, BR, seg=7, res=3)
        # the pocket behind and its book
        for hh, o in ((.075, .030), (.155, .042)): _tube([P(-.145, hh, -.052), P(-.140, hh, -.060 - o), P(.140, hh, -.060 - o), P(.145, hh, -.052)], .0040, BR, seg=5, res=1, smooth_=False)
        [_tube([P(x, .155, -.102), P(x, .075, -.090), P(x, .065, -.060)], .0030, BR, seg=4, res=1, smooth_=False) for x in (-.09, 0, .09)]; box((.150, .200, .020), P(-.030, .170, -.082), M('matte', '#2f4d5c'), (-10, 0, 0), r=0); box((.140, .192, .014), P(-.026, .173, -.082), M('matte', '#efe7d2'), (-10, 0, 0), r=0)
        # the board under the cushion, legs of cast iron like the scroll of a fiddle, a bar for the feet
        bd = lie((x0, yc - .018, z0 - d * .33), 4); sheet(lambda u, v: bd((u - .5) * w * .93, v * d * .90, 0), [0, .03, .97, 1], [0, .04, .96, 1], (0, 1, 0), WD, r=.006, deep=.024, back=M('matte', DARKW)); sweep([bd((u - .5) * w * .93, d * .90 + .001, -.012) for u in (.02, .98)], HALF(.007, .004), BR, out=(0, 0, 1)); yt = yc - .040
        for k in (1, -1):
            x = x0 + k * w * .37; S_ = [(-.36, .02), (-.30, .30), (-.10, .52), (.10, .52), (.30, .72), (.24, .98), (.02, .96), (.02, .78)]; _tube([(x, lerp(B + .014, yt, b_), z0 + a_ * d) for a_, b_ in smooth_(S_, 2)], .0120, IR, seg=6, res=1); _tube([(x - k * .016, lerp(B + .014, yt, b_), z0 - a_ * d + .02) for a_, b_ in smooth_(S_, 2)], .0120, IR, seg=6, res=1); box((.040, .016, d * .84), (x, B + .009, z0 + .01), IR, r=0); [dot((x, B + .017, z0 + e * d * .38 + .01), (0, 1, 0), .008, BR) for e in (1, -1)]
        rod((x0 - w * .37, B + .075, z0 - d * .27), (x0 + w * .37, B + .075, z0 - d * .27), .0095, BR, 7)
        BE = M('cloth', '#3a2f2a'); pts = [v3(c.P(-.40, q)) + v3([0, .0035, 0]) for q in (.045, .10, .17, .235)]; strap(pts, .044, .003, BE, (0, 1, 0)); p = v3(c.P(-.40, .258)); box((.052, .009, .050), p + v3([0, .0075, 0]), CRm(), (-4, 0, 0), r=.003); box((.030, .004, .018), p + v3([0, .0130, .004]), M('plastic', '#c4392e'), (-4, 0, 0), r=0)
    # what they stand on: boxes of dark wood with a strip of brass
    for q in ('seatL', 'seatR', 'seatBL', 'seatBR', 'seatCL', 'seatCR'):
        x, y, z = s.S[q]['at']; h_ = y - .425 - s.floor; box((.46, h_ - .002, .50), (x, s.floor + (h_ - .002) / 2, z + .005), M('matte', DARKW), r=0); [box((.464, .014, .006), (x, s.floor + h_ - .014, z + .005 + e * .252), M('metal', BRASS), r=0) for e in (1, -1)]
CRm = lambda: M('metal', CHROME)


def card_(s, d):
    """the door that folds: two leaves with a rubber lip between them, outside the stave goes on; inside two panels with round heads and a bow of brass"""
    CR = M('metal', CHROME); BR = M('metal', BRASS); IV = M('matte', IVORY); WD = M('wood', WALNUT); WM = M('matte', WALNUT); LW = M('wood', '#b9854a'); zm = (d['z0'] + d['z1']) / 2; a, e = d['z0'] + .040, d['z1'] - .040; bt = s.belt
    with right():
        inn = doorshell(s, 'doorR', step=.17, handle_='bow', tin=WM, rail=WD); stave_(s, 'doorR', d['z0'] + .008, d['z1'] - .008)
        with at('doorR'):
            Z = span(d['z0'] + .008, d['z1'] - .008, 4); sweep([(s.hw(z, 1.225) + .001, 1.225, z) for z in Z], BAND, IV, sharp=30); sweep([(s.hw(z, 1.225) + .009, 1.225, z) for z in Z], HALF(.007, .005), CR); sweep([(s.hw(z, 1.137) + .001, 1.137, z) for z in Z], HALF(.006, .006), CR)
            for u_ in (-1, 1): sweep([(s.hw(zm, y) + .004, y, zm + u_ * .013) for y in (s.under(zm) + .02, .48, .60, .75, .90, 1.02, 1.128)], [(-.004, -.010), (.004, -.009), (.006, 0), (.004, .009), (-.004, .010)], M('rubber', RUBBER), sharp=50)
            sweep([(s.up(zm, y) - .012, y, zm) for y in (bt - .02, d['top'] - .02)], round_rect(.030, .044, .009, 2), PAINT(name='frame')); [box((.016, .050, .060), (s.hw(zm, y) + .004, y, zm), CR, r=0) for y in (.70, 1.06)]
            s.quiet = True; X = lambda z, y, o: v3([inn(z, y, .050) - o - .008, y, z]); lowy = lambda z: max(s.sill, s.under(z) + .012) + .040
            skin(lambda u, v: (lambda z: (lambda y: X(z, y, .004))(lerp(lowy(z), 1.270, v)))(lerp(a - .02, e + .02, u)), 8, 2, (-1, 0, 0), M('wood', '#7d5029'))
            for za, zb in ((a + .010, zm - .035), (zm + .035, e - .010)): zc, hw_ = (za + zb) / 2, (zb - za) / 2; yb = max(lowy(z) for z in span(za, zb, 5)) + .19; L = [(zc + hw_, yb), *[(zc + hw_ * cos(t), 1.110 + .11 * sin(t)) for t in span(0, PI, 8)], (zc - hw_, yb)]; fan([X(z, y, .008) for z, y in L], LW, (-1, 0, 0)); sweep([X(z, y, .004) for z, y in L], [(-.002, -.010), (.010, -.008), (.013, 0), (.007, .007), (-.002, .010)], WM, out=(-1, 0, 0), closed=True, sharp=40)
            sweep([X(zm, y, .004) for y in (.52, 1.265)], round_rect(.016, .040, .005, 1), WM); sheet(lambda u, v: (lambda z: (lambda y: X(z, y, .013))(lowy(z) + lerp(.005, .150, v)))(lerp(a, e, u)), 8, [0, .05, .95, 1], (-1, 0, 0), BR, r=.002, deep=.005)
            zh = zm - .13; tube([X(zh, .720, .004), X(zh, .735, .060), X(zh, 1.095, .060), X(zh, 1.110, .004)], .0110, BR, seg=7, res=2); [lathe([(.022, 0), (.020, .008), (.010, .012)], X(zh, y, .006), BR, rot=(0, 0, 90), seg=10) for y in (.720, 1.110)]
            lathe([(.052, -.002), (.054, .005), (.048, .010), (.044, .004)], X(zm + .20, .740, .010), BR, rot=(0, 0, 90), seg=16, smooth_=50); fan([X(zm + .20 + .046 * cos(t), .740 + .046 * sin(t), .013) for t in span(0, TAU, 14)[:-1]], M('cloth', '#d9cda6'), (-1, 0, 0))
            s.quiet = False
        zp = d['z0'] + .150; pull(s, 'doorR', inn(zp, .985, .072), .985, zp, CR); winder_plate(s, 'doorR', inn, .070, CR)


if __name__ == '__main__': run()
