"""The army post and the roadblock (src/art/dugout.js puts the pieces up): walls of sandbags, a camouflage net, a tent, a flag, steel hedgehogs, concrete blocks, a trestle, a lamp on a post"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

grey = lambda k: '#%02x%02x%02x' % ((int(255 * min(1, k)),) * 3)
WOOD = lambda: M('wood', '#6f573b')
STEEL = lambda k=1.: M('steel', grey(k), 'iron')
ROPE = lambda: M('plain', '#8c7a52')


def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat)
def both(c, n, mat): quads([(c, n), ([tuple(v3(p) - unit(v3(n)) * .004) for p in c], tuple(-v3(n)))], mat)      # cloth: seen from both sides
def tub(a, b, r, mat, n=6, r1=None, ends=()):
    """a round bar from a to b, r1: its radius at b"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(np.cross(d, v3((0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))); t = np.cross(d, s); r1 = r if r1 is None else r1; P, N, I = [], [], []
    for i in range(n + 1): k = s * cos(TAU * i / n) + t * sin(TAU * i / n); P += [tuple(a + k * r), tuple(b + k * r1)]; N += [tuple(k)] * 2
    for i in range(n): q = i * 2; I += [q, q + 3, q + 1, q, q + 2, q + 3]
    K._raw(P, N, I, mat)
    for e in ends: c, q = (b, r1) if e > 0 else (a, r); quads([([c + (s * cos(TAU * i / n) + t * sin(TAU * i / n)) * q for i in range(n)], d * e)], mat)


# Every object is a part of its own, so that the editor of the game can take hold of it. It lets go of nothing whose middle side is over 2.3 m: that is why the net is in strips and the tent in its panes

# ---------------------------------------------------------------- sandbags. A wall runs along +x from 0, its middle plane is z 0. Every second course is shifted by half a sack, and what is open at the two ends is closed with sacks laid across
PITCH, SACK = .19, .6
def sack(r, x, y, z, L=.62, D=.40, H=.215, ry=0., cross=False):
    """filled, flat underneath, sewn up at both ends"""
    sec = [(-.40, -.46), (.40, -.46), (.5, -.05), (.33, .42), (-.33, .42), (-.5, -.05)]; a = math.radians(ry + (90 if cross else 0)); V, F_ = [], []; lean = r.uniform(-.02, .02)
    for i, (u, kz, ky, dy) in enumerate(((-.5, .74, .34, -.02), (-.37, 1, .96, 0), (.37, 1, .96, 0), (.5, .74, .34, -.02))):
        kz *= r.uniform(.94, 1.05); ky *= r.uniform(.92, 1.06)
        for p, q in sec: lx, lz = u * L, p * D * kz; V.append((x + lx * cos(a) + lz * sin(a), y + H * .46 + q * H * ky + dy + lean * p, z - lx * sin(a) + lz * cos(a)))
    for i in range(3):
        for j in range(1, 6): F_.append([i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j][::-1])
    F_ += [list(range(6)), [18 + j for j in range(6)][::-1]]; mesh(V, F_, M('plain', grey(r.uniform(.72, 1.0)), 'sack'), 75)
def wall(seed, L, rows, gone=()):
    """gone: sacks that have slipped off the top"""
    r = random.Random(seed); n = max(2, round((L - .28) / SACK)); w = (L - .28) / n
    for j in range(rows):
        odd = j % 2; y = j * PITCH; top = j == rows - 1
        for i in range(n):
            if not (top and i in gone): sack(r, (i + .5) * w + odd * .28, y, r.uniform(-.02, .02), L=w + .02, ry=r.uniform(-4, 4) * (3 if top else 1))
        sack(r, .14 if odd else L - .14, y, r.uniform(-.015, .015), L=.42, D=.30, ry=r.uniform(-5, 5), cross=True)
@part
def bags53(): wall(3, 5.3, 5, (2, 3, 7))
@part
def bags77(): wall(8, 7.7, 5, (1, 6, 7, 11))
@part
def bags57(): wall(21, 5.7, 4, (3, 7, 8))
@part
def bags39(): wall(11, 3.9, 4, (4,))
@part
def bags21(): wall(14, 2.1, 4, (2,))


# ---------------------------------------------------------------- the net. One half strip of it, 3.7 x 1.88 m: x from its outer edge (-3.7) to the middle (0); z -4.7 to -2.82 (the end), to -.94 (the next), to .94 (the middle). It hangs from posts at x -3.3, z -4.1 and 0
def hang(x, z):
    X, Z = abs(x), abs(z); y = 3.29 - .22 * (1 - min(1, X / 3.3) ** 2) - .16 * sin(PI * min(1, Z / 4.1)) ** 2 * (.4 + .6 * X / 3.3); return y - 1.5 * max(0, X - 3.3) ** 1.15 - 1.3 * max(0, Z - 4.1) ** 1.15
def net(seed, z0, z1, edge):
    r = random.Random(seed); cols = [M('plain', c) for c in ('#5f5c38', '#4a4a2e', '#7c6c46', '#69643e', '#544530')]; cord = M('plain', '#4a452e'); x0 = -3.7
    def up(x, z): e = .05; return unit(np.cross(v3((0, hang(x, z + e) - hang(x, z - e), 2 * e)), v3((2 * e, hang(x + e, z) - hang(x - e, z), 0))))
    def line(pts, w):
        for p, q in zip(pts, pts[1:]):
            d = unit(v3(q) - v3(p)); s = np.cross(d, v3((0, 1, 0))); s = unit(s) * w; both([tuple(v3(p) - s), tuple(v3(p) + s), tuple(v3(q) + s), tuple(v3(q) - s)], (0, 1, 0), cord)
    nx, nz = 6, 3; X = [x0 + (0 - x0) * i / nx for i in range(nx + 1)]; Z = [z0 + (z1 - z0) * i / nz for i in range(nz + 1)]
    for i, x in enumerate(X[:-1]): zs = [z0 + (z1 - z0) * k / 2 for k in range(3)]; line([(x, hang(x, z), z) for z in zs], .014 if i == 0 else .008)
    for j, z in enumerate(Z[:-1]): xs = [x0, -3.3, -2.2, -1.1, 0]; line([(x, hang(x, z), z) for x in xs], .014 if edge and j == 0 else .008)
    # strips of cloth knotted into it, in rows so that no hole gets too big
    nu, nv = 10, 5
    for i in range(nu):
        for j in range(nv):
            if r.random() < .13: continue
            x = x0 + (0 - x0) * (i + .5 + r.uniform(-.35, .35)) / nu; z = z0 + (z1 - z0) * (j + .5 + r.uniform(-.35, .35)) / nv; n = v3(up(x, z)) + v3((r.uniform(-.25, .25), 0, r.uniform(-.25, .25))); n = unit(n); a = r.uniform(0, TAU); s = unit(np.cross(n, v3((cos(a), 0, sin(a))))); t = np.cross(n, s); L, W = r.uniform(.19, .36), r.uniform(.055, .125); o = v3((x, hang(x, z) - r.uniform(.0, .035), z))
            e0, e1 = (v3((r.uniform(-.05, .05), -r.uniform(.03, .17), r.uniform(-.05, .05))) for _ in 'ab'); m = r.choice(cols); w0, w1 = r.uniform(.35, .9), r.uniform(.35, .9); A, B = o + t * W, o - t * W      # knotted in the middle, both ends hang
            for q, d, w in ((-1, e0, w0), (1, e1, w1)): c = [A, B, o + s * L * q * 1.0 - t * W * w + d, o + s * L * q * .86 + t * W * w + d]; both([tuple(k) for k in c], tuple(np.cross(c[1] - c[0], c[2] - c[1]) * (1 if np.dot(np.cross(c[1] - c[0], c[2] - c[1]), n) > 0 else -1)), m)
    # and what hangs down at the edges
    def rag(p, along, out):
        if r.random() < .22: return
        l, w = r.uniform(.08, .36) * r.uniform(.6, 1.2), r.uniform(.03, .085); a = v3(p) - v3(along) * w; b = v3(p) + v3(along) * w; d = v3((0, -l, 0)) + v3(out) * .05; both([tuple(a), tuple(b), tuple(b + d * r.uniform(.5, 1) - v3(along) * w * r.uniform(0, .9)), tuple(a + d + v3(along) * w * r.uniform(-.3, .7))], out, r.choice(cols))
    for k in range(10): z = z0 + (z1 - z0) * (k + r.uniform(.1, .9)) / 10; rag((x0, hang(x0, z), z), (0, 0, 1), (-1, 0, 0))
    if edge:
        for k in range(20): x = x0 + (0 - x0) * (k + r.uniform(.1, .9)) / 20; rag((x, hang(x, z0), z0), (1, 0, 0), (0, 0, -1))
@part
def netend(): net(4, -4.7, -2.82, True)
@part
def netend2(): net(31, -4.7, -2.82, True)
@part
def netnext(): net(17, -2.82, -.94, False)
@part
def netmiddle(): net(9, -.94, .94, False)
@part
def netpost():
    """a pole, its rope runs out to -x and back to a peg"""
    tub((0, -.3, 0), (.02, 3.30, 0), .062, WOOD(), 7, .05, (1,)); tub((-1.3, .05, -.5), (0, 3.19, 0), .009, ROPE(), 3); tub((-1.27, -.1, -.49), (-1.36, .22, -.53), .025, WOOD(), 5, .03, (1,))
    for y in (3.16, 3.205): ring(.06, .011, (.018, y, 0), ROPE(), seg=8, n=3)


# ---------------------------------------------------------------- a ridge tent, 3.1 m long (z), open at +z
H, HW, HL = 1.48, 1.08, 1.55
def slope(s):
    out, inn = M('plain', grey(1), 'canvas'), M('plain', grey(.62), 'canvas')
    def f(u, v): z = lerp(-HL, HL, u); x = HW * (1 - v); y = .03 + (H - .03) * v; d = .07 * sin(PI * v) * (.5 + .5 * sin(PI * u)) + .018 * sin(PI * 4 * u) * (1 - v); return (s * (x - d * .8), y - d * .55 - .035 * sin(PI * u) * v, z)
    sheet(f, 9, [0, .3, .65, 1], (s, .7, 0), out, r=.004, deep=.014, back=inn)
    for k in range(5): z = lerp(-HL + .05, HL - .05, k / 4); tub((s * (HW + .02), .05, z), (s * (HW + .16), .03, z), .008, ROPE(), 3); tub((s * (HW + .13), -.06, z), (s * (HW + .18), .12, z), .014, WOOD(), 4, .018, (1,))
@part
def tentleft(): slope(-1)
@part
def tentright():
    slope(1)
@part
def tentpoles():
    for e in (-1, 1): tub((0, 0, e * (HL - .06)), (0, H - .05, e * (HL - .06)), .028, WOOD(), 6)
    tub((0, H - .05, -HL - .07), (0, H - .05, HL + .07), .026, WOOD(), 6, None, (-1, 1))
@part
def tentrope(): tub((0, H - .02, HL + .05), (0, .04, HL + 1.15), .008, ROPE(), 3); tub((0, -.06, HL + 1.13), (0, .14, HL + 1.2), .016, WOOD(), 4, .02, (1,))
@part
def tentback():
    out, inn = M('plain', grey(.94), 'canvas'), M('plain', grey(.58), 'canvas'); z = -HL + .03
    for s in (-1, 1): a = [(s * (HW - .05), .02, z), (s * .02, .02, z - .02), (s * .012, H - .06, z)]; quads([(a, (0, 0, -1)), ([(x, y, q + .014) for x, y, q in a], (0, 0, 1))], out if s < 0 else inn)
@part
def tentflap():
    """one half of the front, rolled back along the slope and tied"""
    m = M('plain', grey(.9), 'canvas'); pts = [(-.10, H - .12, HL - .02), (-.46, .86, HL + .05), (-.80, .42, HL + .06), (-HW + .10, .03, HL + .02)]
    for (p, r0), (q, r1) in zip(zip(pts, (.03, .065, .085, .10)), zip(pts[1:], (.065, .085, .10))): tub(p, q, r0, m, 6, r1)
    ring(.075, .010, (-.47, .85, HL + .05), ROPE(), rot=(0, 0, 36), seg=8, n=3)
@part
def groundsheet(): box((1.86, .012, 2.95), (0, .012, 0), M('plain', '#4d4a33'), r=0)


# ---------------------------------------------------------------- the flag: pole and a tired piece of cloth that hangs away from it along +x
@part
def flagpole(): tub((0, -.3, 0), (0, 4.4, 0), .05, WOOD(), 7, .038, (1,)); ball(.06, (0, 4.45, 0), M('steel', '#8d7a4c'), seg=8); tub((.045, 1.1, 0), (.045, 4.3, 0), .006, ROPE(), 3); bar((.10, .03, .03), (.05, 1.15, 0), M('bare', '#8d8f88')); [ring(.05, .009, (0, y, 0), ROPE(), seg=8, n=3) for y in (3.66, 4.24)]
@part
def flag():
    r = random.Random(2); n = 9; f = lambda u, v: (.05 + u * 1.75, 4.26 - v * (.66 - .06 * u) - .30 * abs(u) ** 1.4, .13 * sin(u * 8.5 + v * .9) * (.25 + u) + .04 * u); end = [1 - .10 * r.random() for _ in range(6)]
    for i in range(3):
        m = M('plain', grey((.95, .62, .86)[i]), 'flag'); v0, v1 = i / 3, (i + 1) / 3; P, N, I = [], [], []
        for s in (1, -1):
            o = len(P)
            for k in range(n + 1):
                for j, v in enumerate((v0, v1)):
                    u = k / n * (end[i * 2 + j] if k == n else 1); e = .01; d = np.cross(v3(f(u + e, v)) - v3(f(u - e, v)), v3(f(u, v - e)) - v3(f(u, v + e))); nn = unit(d) * s; P.append(tuple(v3(f(u, v)) + nn * .003)); N.append(tuple(nn))
            for k in range(n): a = o + k * 2; I += [a, a + 1, a + 3, a, a + 3, a + 2] if s > 0 else [a, a + 3, a + 1, a, a + 2, a + 3]
        K._raw(P, N, I, m)


# ---------------------------------------------------------------- three beams that stand square to each other and hold together in the middle: whichever way it lies, three ends are on the ground
@part
def hedgehog():
    el = math.atan(1 / math.sqrt(2)); D = [v3((cos(el) * cos(a), sin(el), cos(el) * sin(a))) for a in (.3, .3 + TAU / 3, .3 + 2 * TAU / 3)]; L, w, t, k = .94, .07, .013, .07; c = v3((0, L * sin(el) + .07, 0)); sec = [(-w, -w), (w, -w), (w, -w + 2 * t), (t, -w + 2 * t), (t, w - 2 * t), (w, w - 2 * t), (w, w), (-w, w), (-w, w - 2 * t), (-t, w - 2 * t), (-t, -w + 2 * t), (-w, -w + 2 * t)]
    for i in range(3):
        d, p, q = D[i], D[(i + 1) % 3], D[(i + 2) % 3]; o = c + p * k - q * k; n = len(sec); V = [tuple(o + d * s * L + p * u + q * v) for s in (-1, 1) for u, v in sec]; mesh(V, [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))], STEEL((1, .86, .93)[i]), 30)
        a = c + p * .15; g = [a + d * .145, a + d * .34, a + q * .34, a + q * .145]; both([tuple(x) for x in g], tuple(p), STEEL(.8)); [quads([([tuple(a + d * (x + .02 * cos(TAU * j / 5)) + q * (y + .02 * sin(TAU * j / 5)) + p * .012) for j in range(5)], tuple(p))], STEEL(.55)) for x, y in ((.24, .03), (.03, .24))]


# ---------------------------------------------------------------- what shuts a lane: a concrete block 1.4 m long in four faded bands, two loops of iron in its top; a striped beam on two legs
@part
def block():
    sec = [(-.33, 0), (.33, 0), (.33, .16), (.20, .36), (.15, .86), (.12, .89), (-.12, .89), (-.15, .86), (-.20, .36), (-.33, .16)]; X = [-.70, -.36, .02, .37, .70]
    for i in range(4):
        m = M('concrete', ('#b5ad9d', '#8c5a4e')[i % 2]); Q = []
        for (z0, y0), (z1, y1) in zip(sec[1:], sec[2:] + sec[:1]): Q.append(([(X[i] - .05 * y0, y0, z0), (X[i + 1] - .05 * y0 * (i < 3), y0, z0), (X[i + 1] - .05 * y1 * (i < 3), y1, z1), (X[i] - .05 * y1, y1, z1)], (0, -(z1 - z0), y1 - y0)))
        quads(Q, m)
        for e in ((-1,) if i == 0 else (1,) if i == 3 else ()): quads([([((X[0] - .05 * y) if e < 0 else X[4], y, z) for z, y in sec], (e, 0, 0))], m)
    for x in (-.36, .36): tube([(x - .09, .86, 0), (x - .08, .99, 0), (x + .08, .99, 0), (x + .09, .86, 0)], .011, M('steel', '#6a4630'), seg=4, res=1)
@part
def trestle():
    for i in range(6): brick((.40, .19, .045), (-1.0 + i * .40, .92, 0), M('wood', ('#c2b8a2', '#8c4536')[i % 2]))
    for s in (-1, 1):
        for e in (-1, 1): box((.07, 1.06, .045), (s * .78, .505, e * .20), WOOD(), (e * -19.5, 0, 0), r=0)
        brick((.05, .07, .52), (s * .78 + .04, .30, 0), WOOD())


# ---------------------------------------------------------------- a post with a lamp under an enamelled shade on an arm towards +z; a squared timber
@part
def lamppost():
    w = WOOD(); box((.13, 3.3, .13), (0, 1.35, 0), w, r=.012); i = STEEL(.55); tube([(0, 2.5, .07), (0, 2.86, .22), (0, 2.90, .50), (0, 2.80, .62)], .016, i, seg=6, res=3)
    lathe([(.018, .10), (.05, .09), (.065, .03), (.17, -.05)], (0, 2.72, .62), M('steel', '#566149'), seg=10); lathe([(.165, -.05), (.06, .025), (0, .05)], (0, 2.718, .62), M('steel', '#d8d2c0'), seg=10); cyl(.022, .05, (0, 2.735, .62), M('steel', '#2b2926'), seg=6)
    for y in (2.47, 2.62): box((.15, .03, .15), (0, y, 0), i, r=0)
    tube([(.07, 2.5, .03), (.075, 1.2, .03), (.07, .1, .03)], .008, M('plastic', '#242220'), seg=4, res=1)
@part
def hanglamp():
    """on a bit of wire from the net, its bulb at y 0"""
    tub((0, .09, 0), (.03, .60, .01), .006, M('plastic', '#242220'), 3); lathe([(.018, .12), (.045, .11), (.06, .05), (.15, -.02)], (0, 0, 0), M('steel', '#566149'), seg=10); lathe([(.145, -.02), (.055, .045), (0, .07)], (0, -.002, 0), M('steel', '#d8d2c0'), seg=10)
@part
def timber(): box((1.7, .16, .2), (0, .08, 0), WOOD(), r=.014)


run('dugout')
