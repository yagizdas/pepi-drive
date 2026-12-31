import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oldies import *
from car import _raw


# The rocket engine out of the old silo, in pieces that art/rocket.js puts together. +y is where the fire comes out.
#   core    dome, chamber, two pumps, bell: y .10 (its gimbal) .. 2.10 (mouth, radius .82)
#   frame   the stand of the short one: beams, thrust plate, four tanks, truss, boxes.   plate: the sheet between it and the back of a van
#   nose, seg, joint, tail    the long one in measures of its radius: cap, one stretch of tank (1 high), the ring between two of them, skirt with thrust cone
#   strut (1 long, along y), eye, shoe    what the long one is held to the car with
DARK, STEEL_, COPPER, CREAM, OCHRE, RED = '#3a3632', '#97928a', '#b0703f', '#d3ccb8', '#bf8f2e', '#a5352a'


def up_(n): return (0, 0, 1) if abs(unit(v3(n))[1]) > .9 else (0, 1, 0)
def fr(p, n): return frame(p, n, up_(n))
def spin(T, prof, mat, n=18, sharp=38, arc=None):
    """a turned piece round the axis c of the table T. prof: [(radius, height), ...] along its outside from the bottom to the top (backwards: seen from within). Corners stay sharp, curves stay round"""
    P = [np.array(p, float) for p in prof]; S = [];
    for a, b in zip(P, P[1:]): d = b - a; l = math.hypot(*d) or 1; S.append(np.array((d[1], -d[0])) / l)
    A = arc or (0, TAU); C = [(cos(lerp(*A, i / n)), sin(lerp(*A, i / n))) for i in range(n + 1)]; V = []; N = []; I = []; o = T(); X, Y, Z = axes_(T); k = math.cos(math.radians(sharp))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        na = unit(S[i] + S[i - 1]) if i and S[i].dot(S[i - 1]) > k else S[i]; nb = unit(S[i] + S[i + 1]) if i < len(S) - 1 and S[i].dot(S[i + 1]) > k else S[i]; m = len(V)
        for c, s in C:
            for p, q in ((a, na), (b, nb)): V.append(o + X * p[0] * c + Y * p[0] * s + Z * p[1]); N.append(X * q[0] * c + Y * q[0] * s + Z * q[1])
        for j in range(n):
            w = m + j * 2
            if a[0] > 1e-6: I += [w, w + 2, w + 3]
            if b[0] > 1e-6: I += [w, w + 3, w + 1]
    # the table may be left-handed towards us: turn the faces to their normals
    V, N, I = np.array(V), np.array(N), np.array(I).reshape(-1, 3); c = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); bad = (c * (N[I[:, 0]] + N[I[:, 1]] + N[I[:, 2]])).sum(1) < 0; I[bad] = I[bad][:, ::-1]; _raw(V, N, I, mat)
def arc(cx, cy, r, a0, a1, n=5): return [(cx + r * cos(a), cy + r * sin(a)) for a in span(math.radians(a0), math.radians(a1), n)]
def bolts(T, R, n, r, mat, h=0., a0=0., gap=()):
    for i in range(n):
        a = a0 + i / n * TAU
        if any(lo < math.degrees(a) % 360 < hi for lo, hi in gap): continue
        spin(frame(T(R * cos(a), R * sin(a), h), axes_(T)[2], axes_(T)[1]), [(r, -r * .3), (r, r * .75), (0, r * .75)], mat, 6)
def flange(p, n, R, mat, nb=8, h=.016, bore=0., bm=None):
    """two discs bolted to each other"""
    T = fr(p, n); spin(T, [(bore, -h), (R, -h), (R, -h * .12), (R * .97, 0), (R, h * .12), (R, h), (bore, h)], mat, max(16, round(nb * 1.6))); b = bm or M('metal', '#c3bdae'); r = max(.0045, R * .075); bolts(T, R * .84, nb, r, b, h)
    for i in range(nb if R > .10 else 0): a = i / nb * TAU; spin(frame(T(R * .84 * cos(a), R * .84 * sin(a), -h), -axes_(T)[2], axes_(T)[1]), [(r * .7, 0), (r * .7, r * .8), (0, r * .8)], b, 6)
def pipe(P, r, mat, ends=(1, 1), fm=None, seg=12, res=4, nb=8, k=1.75):
    """a pipe with a flange at either end"""
    tube(P, r, mat, seg=seg, res=res); f = fm or M('metal', STEEL_)
    for i, e in enumerate(ends):
        if e: p = v3(P[-i]) if i else v3(P[0]); q = v3(P[-2]) if i else v3(P[1]); d = unit(q - p); flange(p + d * r * .35, d, r * k, f, nb, h=max(.007, r * .16))
def lagged(P, r, col='#c9bea0', band=.10, seg=12):
    """a pipe wrapped in cloth and tied round every hand's breadth"""
    L, d = along(P, .022); k = max(1, round(band / d)); tube([L[i] for i in range(len(L))], r, M('cloth', col), seg=seg, res=1, radii=[1 + .05 * math.sin(i * 1.9) * (i % 2) - (.10 if i % k == 0 else 0) for i in range(len(L))])
    for i in range(k, len(L) - 1, k): t = unit(L[i + 1] - L[i - 1]); spin(fr(L[i] - t * .005, t), [(r * .93, 0), (r * .99, .002), (r * .99, .008), (r * .93, .010)], M('metal', '#b3ad9f'), 14)
def bellows(p, n, r, l, mat, k=6): spin(fr(p, n), [(r * (1.16 if i % 2 else .95), l * i / (2 * k)) for i in range(2 * k + 1)], mat, 18, sharp=20)
def wheel(p, n, R, col=RED):
    """a hand wheel on its spindle"""
    T = fr(p, n); m = M('part', col); rod(T(0, 0, -.05), T(0, 0, .012), R * .11, M('metal', STEEL_), 8); tube([T(R * cos(a), R * sin(a), 0) for a in span(0, TAU * 17 / 18, 17)], R * .13, m, seg=7, res=1, closed=True); [tube([T(R * .2 * cos(a), R * .2 * sin(a), .004), T(R * .95 * cos(a), R * .95 * sin(a), 0)], R * .09, m, seg=6, res=1) for a in span(0, TAU * 4 / 5, 4)]; spin(T, [(R * .26, -.004), (R * .26, .009), (0, .012)], m, 12)
def valve(p, ax, out, r, col=RED):
    """a body on a pipe with its bonnet and wheel"""
    m = M('part', '#7c776d'); T = fr(p, out); ball(r * 1.55, p, m, seg=14); [flange(v3(p) + unit(v3(ax)) * r * 1.9 * k, ax, r * 1.8, m, 6, h=r * .18) for k in (1, -1)]; spin(T, [(r * .9, r * .8), (r * .8, r * 2.1), (r * 1.15, r * 2.1), (r * 1.15, r * 2.5), (r * .5, r * 2.5), (r * .4, r * 3.4), (0, r * 3.4)], m, 14); wheel(T(0, 0, r * 4.2), out, r * 1.7, col)
def clip_(p, n, r, mat): T = fr(p, n); spin(T, [(r * 1.02, -.007), (r * 1.16, -.006), (r * 1.16, .006), (r * 1.02, .007)], mat, 14)
def sign(lines, T, w, h, col='#e9dfc4', ground=RED, size=None, hold=True):
    """an enamelled plate, words on it, four rivets"""
    cup(T, round_rect(w, h, h * .10, 3), [(1, -.004), (1, .0016), (.985, .0026), (.02, .0026)], M('matte', ground)); rim(T, round_rect(w * .94, h * .84, h * .07, 2), [(.0024, -.0014), (.0040, -.0008), (.0040, .0008), (.0024, .0014)], M('matte', col)); n = len(lines); z = size or h * .60 / n
    for i, t in enumerate(lines): letters(t, z, frame(T(0, (n - 1) / 2 * z * 1.18 - i * z * 1.18, .0026), axes_(T)[2], axes_(T)[1]), M('matte', col), deep=.0008, fat=.0003)
    if hold: [spin(frame(T(a * w * .485, b * h * .46, .001), axes_(T)[2], axes_(T)[1]), [(.005, 0), (.0042, .0025), (0, .0032)], M('metal', '#c3bdae'), 7) for a in (1, -1) for b in (1, -1)]
def heat(p, _):
    """what fire does to steel: grey, straw, brown, violet, blue, grey again towards the mouth"""
    S = [(.50, '#b5afa4'), (.70, '#a89f94'), (.86, '#8a93ab'), (.98, '#5f78ad'), (1.10, '#6f6aa6'), (1.20, '#94688c'), (1.30, '#b57a5c'), (1.44, '#d09a52'), (1.60, '#dbbd80'), (1.78, '#cfc8ba'), (1.98, '#bdb8ae'), (2.10, '#7d756b')]; w = .035 * sin(p[0] * 7 + p[2] * 5) + .03 * sin(p[2] * 13 - p[0] * 3); y = clamp(p[1] + w, .5, 2.0999); i = next(i for i in range(len(S) - 1) if S[i][0] <= y <= S[i + 1][0]); t = (y - S[i][0]) / (S[i + 1][0] - S[i][0]); a, b = S[i][1], S[i + 1][1]; return '#' + ''.join('%02x' % int(lerp(int(a[j:j + 2], 16), int(b[j:j + 2], 16), t)) for j in (1, 3, 5))
def soot(p, _): t = clamp((p[1] - 1.0) / 1.1); a, b = (0x15, 0x12, 0x10), (0x4a, 0x3d, 0x33); k = .85 + .3 * abs(sin(math.atan2(p[2], p[0]) * 9 + p[1] * 4)); return '#' + ''.join('%02x' % int(clamp(lerp(x, y, t * t) * k, 0, 255)) for x, y in zip(a, b))
def wall(y):
    """outside of chamber and bell: radius at the height y"""
    if y <= .76: return .250
    if y <= .99: return .250 - .080 * smooth(.76, .99, y)
    u = (y - .99) / 1.11; return .17 + .635 * (.92 * (1 - (1 - u) ** 1.85) + .08 * u)


# ------------------------------------------------------------------ the engine itself
def core():
    ST, DK, CU, BR_, IR = M('metal', STEEL_), M('part', DARK), M('metal', COPPER), M('metal', '#b99548'), M('part', '#78736a'); A = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); H = M('metal', heat); B_ = M('metal', '#c3bdae')
    # the joint it swings in: a yoke below, a cross, a yoke above
    box((.24, .035, .24), (0, .118, 0), IR, r=.006, seg=2); [bolt((a * .095, .140, b * .095), B_, .012) for a in (1, -1) for b in (1, -1)]
    for k in (1, -1): plate([(-.055, 0), (.055, 0), (.055, .07), *arc(0, .075, .055, 0, 180, 8), (-.055, .07)], .022, (0, .135, k * .072), IR, r=.002); cyl(.030, .016, (0, .212, k * .092), ST, 'z', seg=16); bolt((0, .212, k * .102), B_, .016, 'z'); plate([(-.055, 0), (.055, 0), (.055, -.07), *arc(0, -.075, .055, 0, -180, 8), (-.055, -.07)], .022, (k * .072, .300, 0), IR, rot=(0, 90, 0), r=.002); cyl(.030, .016, (k * .092, .222, 0), ST, 'x', seg=16); bolt((k * .102, .222, 0), B_, .016, 'x')
    box((.118, .066, .118), (0, .217, 0), ST, r=.012, seg=2); cyl(.024, .17, (0, .212, 0), ST, 'z', seg=14); cyl(.024, .17, (0, .222, 0), ST, 'x', seg=14)
    # dome, bolted ring, chamber and bell with their cooling pipes, one beside the other
    spin(A, [(0, .300), (.120, .300), (.128, .312), (.128, .322), *[(.236 * sin(a), .455 - .125 * cos(a)) for a in span(.62, PI / 2, 7)], (.236, .470)], M('metal', '#aaa498'), 36); [sweep([(.125 * cos(a), .318, .125 * sin(a)), (.19 * cos(a), .372, .19 * sin(a)), (.232 * cos(a), .455, .232 * sin(a))], round_rect(.030, .009, .002, 1), IR, out=lambda i, p: (p[0], -.12, p[2])) for a in span(PI / 8, PI / 8 + TAU * 7 / 8, 7)]
    spin(A, [(.20, .468), (.302, .468), (.302, .490), (.296, .494), (.302, .498), (.302, .522), (.20, .522)], ST, 44); bolts(A, .280, 22, .0105, B_, .522); bolts(frame((0, .468, 0), (0, -1, 0), (0, 0, 1)), .280, 22, .0105, B_)
    nt = 52; ys = [.520, .60, .70, .76, .82, .88, .94, .99, 1.04, 1.10, 1.18, 1.27, 1.37, 1.48, 1.60, 1.73, 1.87, 1.98, 2.080]; f = lambda u, v: (lambda y, a: (lambda R: [R * cos(a), y, R * sin(a)])(wall(y) + .30 * wall(y) * PI / nt * abs(sin(u * nt * PI)) ** .7))(lerp(ys[0], ys[-1], v), -u * TAU)
    skin(f, [i / (nt * 3) for i in range(nt * 3 + 1)], [(y - ys[0]) / (ys[-1] - ys[0]) for y in ys], lambda p: (p[0], 0, p[2]), H)
    spin(A, [(wall(y) - .020, y) for y in (2.092, 1.95, 1.80, 1.65, 1.50, 1.36, 1.24, 1.14, 1.06, .99, .93, .86, .78)] + [(0, .72)], M('matte', soot), 48)
    for y in (1.215, 1.335, 1.655, 1.775, 1.895): R = wall(y); e = .010; spin(A, [(wall(y - .022) + e * .6, y - .022), (R + e + .012, y - .014), (R + e + .016, y - .008), (R + e + .016, y + .008), (R + e + .012, y + .014), (wall(y + .022) + e * .6, y + .022)], H, 48, sharp=25)
    spin(A, [(.792, 2.088), *[(.812 + .024 * cos(a), 2.076 + .024 * sin(a)) for a in span(-PI * 1.1, PI * .72, 12)]], M('metal', '#7d766c'), 60)       # the collecting pipe round the mouth
    spin(A, [(.18, .955), (.262, .945), (.270, .955), (.270, .985), (.262, .995), (.20, 1.005)], IR, 36); bolts(A, .245, 16, .008, B_, .993)
    tr = lambda y, r, w, m, n=40: tube([((wall(y) + r + w) * cos(a), y, (wall(y) + r + w) * sin(a)) for a in span(0, TAU * (n - 1) / n, n - 1)], r, m, seg=12, res=1, closed=True)
    tr(1.090, .040, .008, CU, 36)                                      # fuel comes in here and runs through the wall
    for i in range(14): a = (i + .5) / 14 * TAU; R = wall(1.09) + .048; d = v3([cos(a), 0, sin(a)]); tube([d * (R - .01) + v3([0, 1.125, 0]), d * (R + .004) + v3([0, 1.155, 0]), d * (wall(1.19) + .006) + v3([0, 1.180, 0])], .011, CU, seg=7, res=3)
    # the fat collar with the breath of the turbine, thick where it enters, thin at the far side
    yc = 1.495; th = lambda a: .074 - .040 * abs(a) / PI; f = lambda u, v: (lambda a, t: (lambda R: [R * cos(a), yc + th(a) * 1.05 * sin(t), R * sin(a)])(wall(yc) + .012 + th(a) * (.92 + cos(t))))((u * 2 - 1) * PI, v * TAU)
    skin(f, 48, 12, lambda p: (lambda a: v3([p[0], p[1] - yc, p[2]]) - v3([cos(a), 0, sin(a)]) * (wall(yc) + .012 + th(a) * .92))(math.atan2(p[2], p[0])), M('metal', '#8d7a68'))
    for a in (-2.4, -1.6, -.8, .8, 1.6, 2.4): t = th(a) * 1.05; c = v3([cos(a), 0, sin(a)]) * (wall(yc) + .012 + th(a) * .92) + v3([0, yc, 0]); clip_(c, (-sin(a), 0, cos(a)), t, ST)
    # two pumps, one for each juice, each on three legs; they are cousins, not twins
    for k in (1, -1):
        x, z = k * .505, 0; T = frame((x, 0, z), (0, 1, 0), (0, 0, 1)); big = k > 0; body = M('metal', '#7f8a90' if big else '#968c78'); r = .118 if big else .102
        spin(T, [(.062, .245), (.062, .262), (.080, .270), (r * .92, .315), (r * .95, .345), (r * 1.22, .350), (r * 1.22, .372), (r, .376), (r, .400)], body, 28); flange((x, .245, z), (0, 1, 0), .108, ST, 10)
        vol = lambda u, v, y0, R0, w0: (lambda a, t: (lambda q: [x + (R0 + q * cos(t)) * cos(a), y0 + q * 1.05 * sin(t), z + (R0 + q * cos(t)) * sin(a)])(w0 * (.45 + .55 * u)))(k * (u * TAU * .96 + .7), v * TAU)
        for y0, R0, w0, m in ((.445, r * .82, .058, body), (.660, r * .78, .050, M('metal', '#8f7f66'))):
            skin(lambda u, v: vol(u, v, y0, R0, w0), 22, 9, lambda p, y0=y0, R0=R0: (lambda a: v3(p) - v3([x + R0 * cos(a), y0, z + R0 * sin(a)]))(math.atan2(p[2] - z, p[0] - x)), m); spin(T, [(0, y0 - w0 * .75), (R0 + .004, y0 - w0 * .75), (R0 + .004, y0 + w0 * .75), (0, y0 + w0 * .75)], m, 24)
        spin(T, [(r * .70, .48), (r * .70, .535), (r * 1.05, .540), (r * 1.05, .552), (r * 1.01, .555), (r * 1.05, .558), (r * 1.05, .570), (r * .74, .575), (r * .74, .62)], ST, 26); bolts(T, r * .92, 9, .0085, B_, .570)
        spin(T, [(r * .74, .70), (r * .74, .735), (r * 1.30, .742), (r * 1.34, .752), (r * 1.34, .775), (r * 1.30, .778), (r * 1.34, .781), (r * 1.34, .804), (r * 1.28, .812), (r * 1.10, .850), (r * .80, .878), (r * .52, .886), (r * .52, .905), (0, .905)], M('metal', '#8a7568'), 30); bolts(T, r * 1.20, 11, .009, B_, .806)
        for a in span(0, TAU * 2 / 3, 2): b = a + (.5 if big else 1.2); q = T(r * 1.15 * cos(b), r * 1.15 * sin(b), .361); w = v3([k * .245, .5, math.copysign(.06, q[2])]); rod(q, w, .0125, ST, 8) if abs(q[0]) < abs(x) else None
        [spin(frame(T(r * .30 * cos(a), r * .30 * sin(a), .905), (0, 1, 0), (0, 0, 1)), [(.012, 0), (.012, .016), (.007, .016), (.007, .030), (0, .030)], BR_, 10) for a in span(0, TAU * 2 / 3, 2)]
        # out of the lower house into the dome, out of the upper one into the ring round the throat
        e = k * .7; q = v3(vol(1, 0, .445, r * .82, 0)); out = v3([-sin(k * (TAU * .96 + .7)) * k, 0, cos(k * (TAU * .96 + .7)) * k]); q1 = q + out * .09
        if big: pipe([q, q1, q + out * .15 + v3([-.05, -.02, 0]), (.300, .405, q1[2] + .035), (.205, .400, .115)], .044, M('metal', '#8d8f8c'), (0, 1), k=1.55)
        else: pipe([q, q1, q + out * .15 + v3([.05, .0, 0]), (-.340, .400, q1[2] + .02), (-.205, .400, .115)], .036, M('metal', '#8d8f8c'), (0, 1), k=1.6)
        q = v3(vol(1, 0, .660, r * .78, 0)); lagged([q, q + out * .075, q + out * .13 + v3([-k * .05, .08, 0]), (k * .400, .90, q[2] + out[2] * .12), (k * .330, 1.02, q[2] + out[2] * .06), (k * .245, 1.088, .175)], .034); flange(q + out * .03, out, .060, ST, 8, h=.009)
        # the breath of the turbine goes to the collar
        if big: p0 = v3([x + .10, .840, 0]); P = [(x + .05, .835, .02), (x + .145, .870, .04), (x + .115, .985, .035), (x + .015, 1.090, .0), (x + .060, 1.24, -.02), (wall(yc) + .085, 1.40, 0), (wall(yc) + .070, 1.47, 0)]; tube(P, .054, M('metal', heat), seg=16, res=4); bellows((x + .022, 1.145, -.005), (.18, 1, -.05), .058, .09, ST, 5); flange((x + .13, .925, .040), (-.12, 1, 0), .092, ST, 10, h=.012)
        else: tube([(x - .05, .835, -.02), (x - .125, .870, -.05), (x - .08, .985, -.10), (x + .02, 1.09, -.12), (-.545, 1.30, -.13), (-.600, 1.42, -.13), (-.585, 1.48, -.13)], .036, M('metal', heat), seg=12, res=4); flange((x - .112, .925, -.075), (.2, 1, -.35), .064, ST, 8, h=.010)
        # rods that turn the bell
        a, b = v3([k * .150, .155, k * .335]), v3([k * .200, .905, k * .275]); d = unit(b - a); rod(a + d * .05, a + d * .44, .030, IR, 14); [spin(fr(a + d * q_, d), [(.0305, 0), (.037, .004), (.037, .024), (.0305, .028)], ST, 16) for q_ in (.06, .22, .40)]; rod(a + d * .43, b - d * .03, .0155, M('chrome', '#e6e2d8'), 12); ball(.026, b, ST, seg=12); ball(.030, a + d * .035, ST, seg=12); box((.07, .07, .07), a - v3([0, .025, 0]), IR, r=.006); rod(a, (k * .150, .110, k * .335), .018, IR, 8); tube([a + d * .10 + v3([0, 0, k * .03]), a + d * .12 + v3([k * .05, 0, k * .07]), a + d * .30 + v3([k * .06, 0, k * .06]), a + d * .36 + v3([0, 0, k * .03])], .0085, M('rubber', '#26221f'), seg=7, res=4); box((.05, .06, .05), (k * .215, .905, k * .245), IR, r=.006); rod((k * .110, .905, k * .135), (k * .215, .905, k * .245), .020, IR, 10)
    # the ball where fuel is lit for the turbines, with its pipes and a plug
    c = v3([.0, .745, -.355]); ball(.062, c, M('metal', '#9a7f5a'), seg=18); spin(fr(c, (0, 0, 1)), [(.066, -.010), (.076, -.008), (.076, .008), (.066, .010)], ST, 24); bolts(fr(c, (0, 0, 1)), .070, 12, .0045, B_, .008); [tube([c + v3([k * .05, .02, 0]), c + v3([k * .16, .045, .01]), c + v3([k * .30, .040, .12]), (k * .425, .790, -.115)], .024, M('metal', heat), seg=10, res=4) for k in (1, -1)]; rod(c, (0, .72, -.24), .020, IR, 8); spin(fr(c + v3([0, .02, -.058]), (0, .3, -1)), [(.016, -.01), (.016, .012), (.010, .014), (.010, .045), (0, .045)], M('plastic', '#e6dfcc'), 10); tube([c + v3([0, .036, -.10]), c + v3([.03, .10, -.12]), c + v3([.09, .08, -.02]), (.16, .60, -.262), (.20, .535, -.245)], .0055, M('plastic', '#a83a2a'), seg=6, res=4)
    # thin pipes along the chamber, clipped to it, and looms
    for i, (a, m) in enumerate(((1.15, CU), (1.32, CU), (1.50, BR_), (4.2, CU), (4.36, ST), (5.3, BR_))): P = [(lambda R: (R * cos(a + b), y, R * sin(a + b)))(wall(y) + (.030 if y > .54 else .062)) for y, b in ((.47, 0), (.545, 0), (.66, .02), (.78, .02), (.90, .10), (.985, .10))]; P += [(.33 * cos(a + .16), 1.05, .33 * sin(a + .16))]; tube(P, .0072, m, seg=7, res=3); [clip_(P[j], (0, 1, 0), .0075, ST) for j in (2, 3)]
    loom([(.265, .60, .10), (.20, .62, .215), (.03, .60, .292), (-.16, .62, .245), (-.262, .60, .10)], r=.0125, bands=7); tube([(.03, .60, .292), (.05, .70, .32), (.10, .80, .30), (.14, .94, .24), (.24, 1.05, .30)], .006, M('plastic', '#c9a23a'), seg=6, res=4)
    sign(['HOT END', 'THIS WAY'], frame((0, .660, .2735), (0, 0, 1)), .17, .085, ground='#2d3a34')


def frame_():
    """the stand: beams with holes, thrust plate, four tanks in straps, a truss up to a ring, boxes with wires"""
    ST, DK, CU, IR, B_ = M('metal', STEEL_), M('part', DARK), M('metal', COPPER), M('part', '#6d675d'), M('metal', '#c3bdae'); A = frame((0, 0, 0), (0, 1, 0), (0, 0, 1))
    Ib = [(-.050, -.050), (-.038, -.050), (-.038, -.008), (.038, -.008), (.038, -.050), (.050, -.050), (.050, .050), (.038, .050), (.038, .008), (-.038, .008), (-.038, .050), (-.050, .050)]
    for k in (1, -1):
        sweep([(-.875, .052, k * .80), (.875, .052, k * .80)], Ib, DK, out=(0, 1, 0), sharp=30); sweep([(k * .80, .052, -.752), (k * .80, .052, .752)], Ib, DK, out=(0, 1, 0), sharp=30)
        for a in span(-.62, .62, 6):
            for o in (1, -1): cup(frame((a, .052, k * .80 + o * .0085), (0, 0, o)), circle(.024, 14), [(1.15, 0), (1.05, .003), (1, .0012), (.02, .0012)], M('matte', '#15120f'))
        for z in (1, -1): box((.17, .012, .17), (k * .80, .108, z * .80), IR, (0, 0, 0), r=.004); [bolt((k * .80 + a, .120, z * .80 + b), B_, .013) for a in (-.055, .055) for b in (-.055, .055)]
        T = [(k * .72, .052, .72), (k * .30, .052, .30)]; sweep(T, Ib, DK, out=(0, 1, 0), sharp=30); sweep([(k * .72, .052, -.72), (k * .30, .052, -.30)], Ib, DK, out=(0, 1, 0), sharp=30)
    spin(A, [(.36, .004), (.47, .004), (.47, .020), (.455, .024), (.455, .092), (.47, .096), (.47, .108), (0, .108)], IR, 44); bolts(A, .435, 20, .013, B_, .108); [plate([(.115, 0), (.40, 0), (.40, .012), (.13, .085), (.115, .085)], .012, (0, .106, 0), IR, rot=(0, math.degrees(a), 0), r=.001) for a in span(PI / 8, PI / 8 + TAU * 7 / 8, 7)]
    # tanks: two long ones in quilted jackets, two corners with a pair of balls each
    seam = M('metal', '#aaa494')
    for a in (1, -1):
        b = a; x, z = a * .60, b * .60; T = frame((x, 0, z), (0, 1, 0), (0, 0, 1)); J = M('cloth', '#d2c6a4'); R = .245
        def q(u, v): t = u * TAU; y = lerp(.27, .72, v); return [x + (R + .010 * abs(sin(t * 6)) ** .5 * abs(sin(v * 4 * PI)) ** .5) * cos(-t), y, z + (R + .010 * abs(sin(t * 6)) ** .5 * abs(sin(v * 4 * PI)) ** .5) * sin(-t)]
        skin(q, sorted({(i + o) / 12 for i in range(12) for o in (0, .12, .5, .88)} | {1.}), sorted({(i + o) / 4 for i in range(4) for o in (0, .12, .5, .88)} | {1.}), lambda p: (p[0] - x, 0, p[2] - z), J)
        spin(T, [(0, .128), *[(R * sin(t), .27 - .142 * cos(t)) for t in span(.15, PI / 2, 8)]], M('matte', OCHRE), 32); spin(T, [*[(R * cos(t), .72 + .150 * sin(t)) for t in span(0, 1.42, 8)], (0, .872)], M('matte', OCHRE), 32)
        for y in (.262, .495, .728): spin(T, [(R, y - .022), (R + .016, y - .020), (R + .016, y + .020), (R, y + .022)], ST, 32); p = T((R + .020) * cos(.785 * 5 if a > 0 else .785), (R + .020) * sin(.785 * 5 if a > 0 else .785), y); box((.045, .030, .045), p, IR, (0, 45, 0), r=.004); bolt(p + v3([0, .017, 0]), B_, .010)
        # the other corner: a big ball and a smaller one over it, polished, with weld seams
        x2, z2 = a * .60, -b * .60; T2 = frame((x2, 0, z2), (0, 1, 0), (0, 0, 1))
        for y, r, c in ((.385, .238, CREAM), (.795, .160, '#b9bab4')):
            spin(T2, [(r * sin(t), y - r * cos(t)) for t in span(0, PI, 14)], M('matte' if r > .2 else 'metal', c), 30); spin(T2, [(r * .999, y - .008), (r + .004, y - .005), (r + .004, y + .005), (r * .999, y + .008)], seam, 30); tilt = unit(v3([a * .4, .0, -b * 1.])); C_ = v3([x2, y, z2])
            for d in (v3([1, 0, 0]), v3([0, 0, 1])): tube([C_ + (d * cos(t) + v3([0, 1, 0]) * sin(t)) * (r + .001) for t in span(0, TAU * 27 / 28, 27)], .0035, seam, seg=6, res=1, closed=True)
            spin(T2, [(r * .52, y + r * .855), (r * .54, y + r * .90), (r * .30, y + r * 1.0), (r * .30, y + r * 1.06), (0, y + r * 1.06)], ST, 18); bolts(T2, r * .42, 8, .0065, B_, y + r * .945)
        spin(T2, [(.175, .100), (.185, .100), (.150, .200), (.140, .200)], IR, 24); [sweep([(x2 + .262 * cos(t), .100, z2 + .262 * sin(t)), (x2 + .262 * cos(t), .47, z2 + .262 * sin(t)), (x2 + .172 * cos(t), .66, z2 + .172 * sin(t)), (x2 + .170 * cos(t), .80, z2 + .170 * sin(t))], round_rect(.012, .034, .003, 1), IR, out=(cos(t), 0, sin(t))) for t in (.785 if a * -b > 0 else -.785, .785 + PI if a * -b > 0 else PI - .785, )]; spin(T2, [(.1625, .775), (.180, .778), (.180, .812), (.1625, .815)], ST, 30); spin(T2, [(.241, .365), (.270, .368), (.270, .402), (.241, .405)], ST, 32)
        # from the tanks to the pumps
        pipe([(x, .868, z), (x, .925, z), (x - a * .02, .985, z - b * .06), (x - a * .055, .960, z - b * .17), (x - a * .045, .80, z - b * .235)], .030, M('metal', '#a59f92'), (1, 0)); valve((x - a * .048, .74, z - b * .240), (0, 1, 0), (a * .9, .2, -b * .5), .026, RED if a > 0 else '#2f5d6b'); tube([(x - a * .050, .69, z - b * .242), (x - a * .055, .50, z - b * .262), (x - a * .070, .25, z - b * .30), (x - a * .085, .165, z - b * .42), (x - a * .095, .165, 0), (x - a * .095, .205, 0)], .030, M('metal', '#a59f92'), seg=12, res=4); bellows((x - a * .065, .32, z - b * .286), (.02 * a, 1, .08 * b), .034, .10, ST, 6)
        tube([(x2, .975, z2), (x2, 1.010, z2), (x2 - a * .05, 1.02, z2 + b * .05), (x2 - a * .20, .97, z2 + b * .16), (a * .30, .84, -b * .325), (a * .195, .72, -b * .235), (a * .165, .660, -b * .185)], .0135, CU, seg=9, res=4); spin(fr((x2, .975, z2), (0, 1, 0)), [(.024, -.02), (.024, .018), (.018, .022), (.016, .022)], ST, 6)
    # the truss to the ring that keeps the bell from swinging too far
    Rr, yr = .610, 1.055; tube([(Rr * cos(a), yr, Rr * sin(a)) for a in span(0, TAU * 43 / 44, 43)], .030, M('part', '#8b7f6a'), seg=12, res=1, closed=True)
    for i in range(8):
        a = PI / 4 * (i // 2 * 2 + 1); s_ = 1 if i % 2 else -1; e = a + s_ * .34; q = v3([Rr * cos(e), yr, Rr * sin(e)]); p = v3([math.copysign(.80, cos(a)), .11, math.copysign(.28, sin(a))]) if abs(cos(e)) > abs(sin(e)) else v3([math.copysign(.28, cos(a)), .11, math.copysign(.80, sin(a))]); d = unit(q - p); rod(p + d * .02, q - d * .02, .0165, M('part', '#8b7f6a'), 10); spin(fr(p, (0, 1, 0)), [(.040, -.006), (.040, .008), (.024, .012), (.020, .040), (0, .044)], IR, 14); clip_(q, (-sin(e), 0, cos(e)), .031, IR); [spin(fr(p + d * k_, d), [(.0170, 0), (.0225, .003), (.0225, .020), (.0170, .023)], ST, 12) for k_ in (.10, .84)]
    for i in range(4): a = PI / 4 + i * PI / 2; d = v3([cos(a), 0, sin(a)]); p = d * Rr + v3([0, yr, 0]); q = d * (wall(yr + .10) + .012) + v3([0, yr + .10, 0]); rod(p, q, .011, ST, 8); ball(.018, q, M('rubber', RUBBER), seg=10)
    # the brain: a box with a lid, plugs, gauges; a smaller one across; wires to everything
    z = .845; T = frame((0, .345, z), (0, 0, 1)); bx = M('matte', '#5d6b58'); box((.33, .25, .10), (0, .345, z - .055), bx, r=.012, seg=2); box((.345, .012, .115), (0, .474, z - .055), bx, r=.004); sheet(lambda u, v: T((u - .5) * .285, (v - .5) * .205, .004), 1, 1, (0, 0, 1), M('matte', '#6b7965'), r=.006, deep=.008); [screw(frame(T(a, b, .004), (0, 0, 1)), .007) for a in (-.127, .127) for b in (-.088, .088)]
    for i, (a, c) in enumerate(((-.082, 215), (.0, 150), (.082, 80))): J = frame(T(a, .045, .004), (0, 0, 1)); cup(J, circle(.032, 22), [(1.12, 0), (1.12, .010), (1.0, .013), (.94, .008)], M('chrome', '#e6e2d8')); cup(J, circle(.031, 20), [(1, .006), (.02, .006)], M('matte', '#ece4cb')); g_ = math.radians(c); P = [J(-.0016 * sin(g_), .0016 * cos(g_), .0085), J(.0016 * sin(g_), -.0016 * cos(g_), .0085), J(.024 * cos(g_), .024 * sin(g_), .0085)]; _raw(np.array(P), np.array([[0, 0, 1.]] * 3), [0, 1, 2], M('matte', '#b03023')); [_raw(np.array([J(.022 * cos(t) - .001 * sin(t), .022 * sin(t) + .001 * cos(t), .0075), J(.022 * cos(t) + .001 * sin(t), .022 * sin(t) - .001 * cos(t), .0075), J(.029 * cos(t), .029 * sin(t), .0075)]), np.array([[0, 0, 1.]] * 3), [0, 1, 2], M('matte', '#1a1714')) for t in span(-.6, PI + .6, 8)]
    for a, c in ((-.10, '#b0342a'), (-.06, '#c59a2c'), (-.02, '#3f7a4c')): J = frame(T(a, -.045, .004), (0, 0, 1)); cup(J, circle(.012, 12), [(1.2, 0), (1.1, .006), (1, .006)], ST); cup(J, circle(.0115, 12), [(1, .004), (.8, .010), (.02, .013)], M('plastic', c))
    sign(['MOTH IV', 'NO. 0013'], frame(T(.075, -.045, .004), (0, 0, 1)), .105, .055, col='#2a2622', ground='#cfc3a0', hold=False)
    for i in range(5): x = -.12 + i * .06; spin(fr((x, .480, z - .055), (0, 1, 0)), [(.017, 0), (.017, .012), (.013, .014), (.013, .034), (.010, .038), (.0, .038)], M('metal', '#b99548'), 12); c = ('#1d1b19', '#a8372a', '#1d1b19', '#c9a23a', '#2f4a6b')[i]; tube([(x, .505, z - .055), (x, .56, z - .055), (x * .9 + .01, .60, z - .13), (x * .8, .60, .50), (x * .7, .56, .36), (x * .9, .565, .285)], .0085, M('plastic', c), seg=7, res=4)
    [box((.030, .125, .040), (a, .160, .79), IR, r=.004) for a in (-.11, .11)]
    pad((.20, .15, .10), (0, .30, -.825), M('matte', '#b2402c'), r=.16, n=3); box((.10, .140, .05), (0, .165, -.80), IR, r=.005); cyl(.018, .04, (.05, .395, -.825), M('metal', '#b99548'), seg=12); tube([(.05, .41, -.825), (.05, .47, -.81), (.09, .52, -.65), (.06, .56, -.48), (.02, .69, -.40)], .009, M('plastic', '#1d1b19'), seg=7, res=4); [bolt((a, .37, -.877), B_, .007, 'z') for a in (-.075, .075)]; sign(['SPARKS'], frame((0, .30, -.8755), (0, 0, -1)), .13, .045)
    # plates for people who do not know better
    for k in (1, -1): sign(['DANGER'], frame((k * .52, .052, k * .815), (0, 0, k)), .24, .070, size=.044); sign(['THIS SIDE TO THE CAR'], frame((k * .815, .052, k * .30), (k, 0, 0)), .30, .055, size=.022, col='#26221f', ground='#d0a63a')
    for k in (1, -1): tube([(k * .800, .052, -.10), (k * .848, .052, -.095), (k * .848, .052, .095), (k * .800, .052, .10)], .011, IR, seg=8, res=2)


def plate_():
    """the sheet that carries it at the back of a van"""
    IR = M('part', '#6d675d'); f = lambda u, v: [(u - .5) * 1.74, .000, (v - .5) * 1.74]; sheet(f, [0, .02, .5, .98, 1], [0, .02, .5, .98, 1], (0, -1, 0), M('part', '#5a5a54'), r=.006, deep=.024, back=M('part', '#5a5a54'))
    for z in (-.865, .865): sweep([(-.85, .012, z), (.85, .012, z)], round_rect(.020, .034, .005, 1), IR, out=(0, 0, 1))
    for i in range(12): x = -.80 + i * 1.6 / 11; [spin(fr((x, .022, z), (0, 1, 0)), [(.013, 0), (.013, .010), (0, .010)], M('metal', '#c3bdae'), 6) for z in (-.868, .868)]


# ------------------------------------------------------------------ the long one, in measures of its radius
def nose_():
    A = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); Y, W, D = M('matte', OCHRE), M('matte', CREAM), M('matte', '#2f2b27'); ST = M('metal', STEEL_)
    R = lambda y: math.sin(math.acos(clamp(1 - y / .95, 0, 1)) ** 1.0) ** .92 if y < .95 else 1.; ys = [.055, .08, .12, .18, .27, .36]; spin(A, [(R(y), y) for y in ys], Y, 40, sharp=60); spin(A, [(R(.35) - .01, .348), (R(.36) + .010, .356), (R(.40) + .012, .396), (R(.40) - .01, .404)], D, 40); spin(A, [(R(y), y) for y in (.39, .48, .58, .70, .82, .95)], W, 40, sharp=60)
    spin(A, [(0, -.30), (.012, -.295), (.016, -.12), (.050, -.02), (.090, .015), (R(.05) + .012, .046), (R(.05) + .010, .066), (R(.075) - .04, .085)], ST, 24)        # a brass thorn at the tip
    for i in range(20): a = i / 20 * TAU; r = R(.44) + .001; spin(frame((r * cos(a), .435, r * sin(a)), (cos(a), -.35, sin(a))), [(.012, 0), (.009, .006), (0, .008)], ST, 7)
    for i in range(6): a = i / 6 * TAU + .3; f = lambda u, v: (lambda y: [(R(y) + .004 + .012 * sin(PI * u) * sin(PI * v)) * cos(a + (u - .5) * .22), y, (R(y) + .004 + .012 * sin(PI * u) * sin(PI * v)) * sin(a + (u - .5) * .22)])(lerp(.56, .84, v)); sheet(f, [0, .15, .5, .85, 1], [0, .15, .5, .85, 1], (cos(a), 0, sin(a)), W if i % 2 else D, r=.006, deep=.010)


def seg_():
    """one stretch of tank: sheets with pressed ribs, rows of rivets, a covered channel for pipes along one side"""
    A = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); W, Y, D, ST = M('matte', CREAM), M('matte', OCHRE), M('matte', '#2f2b27'), M('metal', '#b8b2a4'); n = 24
    f = lambda u, v: (lambda a, r: [r * cos(a), v, r * sin(a)])(-u * TAU, .985 + .015 * abs(2 * (u * n % 1) - 1) ** 8 + .0); skin(f, sorted({(i + o) / n for i in range(n) for o in (0, .06, .14, .86, .94)} | {1.}), [0, .5, 1], lambda p: (p[0], 0, p[2]), W)
    for i in range(0, n, 2):
        a = (i + .0) / n * TAU
        for y in span(.08, .92, 9): spin(frame((1.0 * cos(a), y, 1.0 * sin(a)), (cos(a), 0, sin(a))), [(.0095, 0), (.007, .005), (0, .0065)], ST, 6)
    # the channel lies on the side, two clamps over it
    for a, w, m in ((PI * .06, .16, Y), (PI * 1.06, .10, D)): T = frame((.985 * cos(a), 0, .985 * sin(a)), (cos(a), 0, sin(a))); sweep([T(0, 0, 0), T(0, 1, 0)], [(.0, -w / 2), (.050, -w / 2 + .012), (.065, -w / 2 + .030), (.065, w / 2 - .030), (.050, w / 2 - .012), (0, w / 2)], m, out=(cos(a), 0, sin(a)), sharp=30); [sweep([T(-w * .62, y, .012), T(-w / 2 - .004, y, .022), T(-w / 2 + .022, y, .069), T(w / 2 - .022, y, .069), T(w / 2 + .004, y, .022), T(w * .62, y, .012)], round_rect(.008, .050, .002, 1), ST, out=(cos(a), 0, sin(a))) for y in (.25, .75)]
    a = PI * 1.55; [tube([(1.004 * cos(a + o), 0, 1.004 * sin(a + o)), (1.004 * cos(a + o), 1, 1.004 * sin(a + o))], .020, M('metal', COPPER), seg=8, res=1) for o in (0, .055)]; T = frame((.985 * cos(a + .027), .5, .985 * sin(a + .027)), (cos(a + .027), 0, sin(a + .027))); box((.15, .05, .03), T(0, 0, .036), ST, (0, 90 - math.degrees(a + .027), 0), r=.004)


def joint_():
    """the ring between two stretches: two flanges bolted together, a painted band"""
    A = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); D, ST, B_ = M('matte', OCHRE), M('metal', STEEL_), M('metal', '#c3bdae'); spin(A, [(.98, -.13), (1.004, -.128), (1.004, -.052), (1.018, -.048), (1.050, -.040), (1.050, -.004), (1.042, 0), (1.050, .004), (1.050, .040), (1.018, .048), (1.004, .052), (1.004, .128), (.98, .13)], D, 48); bolts(A, 1.030, 30, .013, B_, .040); bolts(frame((0, -.040, 0), (0, -1, 0), (0, 0, 1)), 1.030, 30, .013, B_)


def tail_():
    """the skirt, open below: ribs inside, a thrust cone, pipes to the pumps. y -1.31 is where the tank ends"""
    A = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); W, D, ST, IR, CU, B_ = M('matte', CREAM), M('matte', '#2f2b27'), M('metal', STEEL_), M('part', '#6d675d'), M('metal', COPPER), M('metal', '#c3bdae'); y0, k = -1.3125, 1.366; Y = lambda y: 1.4 - (2.10 - y) * k
    spin(A, [(1.0, y0 - .01), (1.0, y0 + .30), (1.012, y0 + .305), (1.012, y0 + .345), (1.0, y0 + .350), (.975, y0 + .350), (.965, y0 + .04), (.80, y0 + .012), (0, y0 + .012)], W, 48); n = 10
    for i in range(n): a = i / n * TAU + .2; f = lambda u, v: [(1.004 + .014 * sin(PI * u) ** .5 * sin(PI * v) ** .5) * cos(a - (u - .5) * .36), y0 + .06 + .20 * v, (1.004 + .014 * sin(PI * u) ** .5 * sin(PI * v) ** .5) * sin(a - (u - .5) * .36)]; sheet(f, [0, .1, .3, .7, .9, 1], [0, .15, .5, .85, 1], (cos(a), 0, sin(a)), D if i % 2 else M('matte', OCHRE), r=.005, deep=.010)
    for s_ in (1, -1): sign(['HOT END', 'THIS WAY'], frame((s_ * 1.022, y0 + .158, 0), (s_, 0, 0), (0, 0, 1)), .36, .175); box((.03, .15, .30), (s_ * 1.004, y0 + .158, 0), D, r=.004)
    bolts(frame((0, y0 + .350, 0), (0, 1, 0), (0, 0, 1)), .988, 30, .010, B_)
    spin(A, [(.62, y0 + .010), (.60, y0 + .030), (.24, Y(.100) - .012), (.24, Y(.100) + .008), (0, Y(.100) + .008)], IR, 32); [plate([(0, 0), (.36, 0), (0, .20)], .018, (.250 * cos(a), y0 + .014, -.250 * sin(a)), IR, rot=(0, math.degrees(a), 0), r=.001) for a in span(.39, .39 + TAU * 7 / 8, 7)]
    for s_ in (1, -1):
        x = s_ * .505 * k; pipe([(x, y0 + .012, 0), (x, Y(.245) - .004, 0)], .080, M('metal', '#a59f92'), (1, 0), res=1); bellows((x, y0 + .055, 0), (0, 1, 0), .090, .10, ST, 4)
        for z in (1, -1): a = math.atan2(z * .62, s_ * .62); p = v3([.80 * cos(a), y0 + .20, .80 * sin(a)]); spin(fr(p - v3([0, .19, 0]), (0, 1, 0)), [*[(.15 * sin(t), .15 - .15 * cos(t)) for t in span(0, PI / 2, 6)], *[(.15 * cos(t), .27 + .15 * sin(t)) for t in span(0, PI / 2, 6)]], M('metal', '#b9bab4') if s_ * z > 0 else M('matte', RED), 20); spin(fr(p + v3([0, .02, 0]), (0, 1, 0)), [(.150, -.02), (.162, -.018), (.162, .018), (.150, .02)], ST, 22); tube([p + v3([0, .22, 0]), p + v3([0, .30, 0]), (.62 * cos(a), y0 + .56, .62 * sin(a)), (.42 * cos(a), Y(.62), .42 * sin(a)), (.36 * cos(a), Y(.68), .36 * sin(a))], .020, CU, seg=8, res=4); box((.10, .05, .10), (.93 * cos(a), y0 + .20, .93 * sin(a)), IR, (0, -math.degrees(a), 0), r=.006)
    loom([(.70, y0 + .33, .55), (.50, Y(.45), .45), (.30, Y(.52), .32), (.12, Y(.56), .42)], r=.020, bands=5)


# ------------------------------------------------------------------ what it hangs on
def saddle_():
    """a bent band over the back of the tank (+z), in measures of its radius: the feet of the rails stand on it"""
    IR, ST, B_ = M('part', '#6d675d'), M('metal', STEEL_), M('metal', '#c3bdae'); A = 1.16; P = [(lerp(-A, A, i / 24)) for i in range(25)]; sweep([(1.016 * sin(a), 0, 1.016 * cos(a)) for a in P], [(-.012, -.10), (.004, -.10), (.012, -.092), (.012, -.066), (.006, -.058), (.006, .058), (.012, .066), (.012, .092), (.004, .10), (-.012, .10)], IR, out=lambda i, p: (p[0], 0, p[2]), sharp=30)
    for k in (1, -1): T = frame((1.030 * sin(k * A), 0, 1.030 * cos(A)), (k * sin(A), 0, cos(A)), (0, 1, 0)); box((.10, .24, .05), T(0, 0, .0), IR, (0, math.degrees(k * A), 0), r=.01); [bolt(T(0, y, .025), B_, .022, 'x') for y in (-.07, .07)]
    tube([(1.012 * sin(a), 0, 1.012 * cos(a)) for a in [lerp(A, TAU - A, i / 30) for i in range(31)]], .018, ST, seg=8, res=1)


def strut_():
    m, ST = M('part', OCHRE), M('metal', STEEL_); rod((0, .02, 0), (0, .98, 0), .026, m, 14); T = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); [spin(T, [(.026, y - .014), (.033, y - .010), (.033, y + .010), (.026, y + .014)], ST, 16) for y in (.12, .5, .88)]
def eye_():
    """the end of a strut: a fork with a pin, the strut comes from +y"""
    IR, ST, B_ = M('part', '#6d675d'), M('metal', STEEL_), M('metal', '#c3bdae'); T = frame((0, 0, 0), (0, 1, 0), (0, 0, 1)); spin(T, [(0, .040), (.030, .040), (.040, .050), (.040, .085), (.029, .092), (.029, .110)], IR, 16); [box((.012, .085, .050), (k * .026, .020, 0), IR, r=.004) for k in (1, -1)]; cyl(.017, .085, (0, 0, 0), ST, 'x', seg=14); [bolt((k * .044, 0, 0), B_, .015, 'x') for k in (1, -1)]; cyl(.030, .036, (0, 0, 0), M('rubber', RUBBER), 'x', seg=16)
def shoe_():
    """the hub every wheel stands on: a disc with bolts, a cap of brass. Axis x"""
    IR, ST, B_ = M('part', '#6d675d'), M('metal', STEEL_), M('metal', '#c3bdae'); T = fr((0, 0, 0), (1, 0, 0)); spin(T, [(0, -.10), (.045, -.10), (.055, -.09), (.055, -.03), (.085, -.02), (.085, .022), (.060, .030), (.052, .085), (.044, .10), (0, .10)], IR, 24); bolts(T, .071, 8, .008, B_, .024); spin(T, [(.030, .10), (.028, .112), (0, .116)], M('metal', '#b99548'), 16)

@car
def rocket():
    for n, f in (('core', core), ('frame', frame_), ('plate', plate_), ('nose', nose_), ('seg', seg_), ('joint', joint_), ('tail', tail_), ('saddle', saddle_), ('strut', strut_), ('eye', eye_), ('shoe', shoe_)):
        with at(n): f()


_clash = K.clash
K.clash = lambda id: None if id == 'rocket' else _clash(id)            # this one has no seats
if __name__ == '__main__': run()
