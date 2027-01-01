"""The water tower: a riveted tank on laced legs with somebody's home in it, and its pump house (src/art/tankhouse.js puts them up)

The tank breaks plate by plate: a twelfth of its wall (30 degrees) is one piece and looks to +z here. Pieces that go round are made with their own normals, so few corners look round.
Angles a: 0 is +z, they grow towards +x. Heights count from the walkway.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
RI, RO = 2.635, 2.80                                                     # inner and outer skin of the tank
COURSE = ((0, .9, RO), (.9, 1.8, RO + .015), (1.8, 2.7, RO + .030))      # three rows of plates, each laps over the one below
IRON = '#ffffff'
rnd = lambda *k: random.Random(str(k)).random()
KEEP = []                                                                # colours that are functions: M() knows them by their address


def paint(surf, f, tint=None): KEEP.append(f); return M(surf, f, tint)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
def pol(a, r, y): a = math.radians(a); return (sin(a) * r, y, cos(a) * r)
def val(y, a): return y(a) if callable(y) else y


def round_(As, rows, mat, out=1, smooth=False, at_=(0, 0, 0)):
    """a skin that goes round. As: angles, rows: [(height or f(angle), radius), ...] from below. out -1: seen from inside. smooth: round from row to row as well"""
    n = []
    for (y0, r0), (y1, r1) in zip(rows, rows[1:]): a0 = As[0]; d, h = r1 - r0, val(y1, a0) - val(y0, a0); l = math.hypot(d, h) or 1; n.append((h / l * out, -d / l * out))
    P, N, I = [], [], []
    for k, ((y0, r0), (y1, r1)) in enumerate(zip(rows, rows[1:])):
        o = len(P); e = []
        for j in (0, 1):
            m = n[k]
            if smooth and 0 <= k + j - 1 and k + j < len(n): q = n[k + j - 1]; p = n[k + j]; m = (q[0] + p[0], q[1] + p[1]); l = math.hypot(*m); m = (m[0] / l, m[1] / l)
            e.append(m)
        for a in As:
            for j, (y, r) in enumerate(((y0, r0), (y1, r1))): P.append(pol(a, r, val(y, a))); s, c = sin(math.radians(a)), cos(math.radians(a)); N.append((s * e[j][0], e[j][1], c * e[j][0]))
        for i in range(len(As) - 1): p = o + 2 * i; t = [p, p + 2, p + 3, p, p + 3, p + 1]; I += t if out > 0 else [t[k] for k in (0, 2, 1, 3, 5, 4)]
    K._raw([tuple(v3(p) + v3(at_)) for p in P], N, I, mat)


def patch(fs, mat, sharp=50):
    """[(corners, roughly where it looks), ...]: corners in the same place are one, so edges flatter than `sharp` are shaded round (as in site_workfit.py)"""
    V, at_, I = [], {}, []
    for p, n in fs:
        p = [v3(q) for q in p]; k = sum((np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)), np.zeros(3)); p = p if k.dot(v3(n)) > 0 else p[::-1]; f = []
        for q in p:
            key = tuple(np.round(q, 5)); f.append(at_.setdefault(key, len(V)))
            if f[-1] == len(V): V.append(tuple(map(float, q)))
        I.append(f)
    me = bpy.data.meshes.new('p'); me.from_pydata([g(v) for v in V], [], I); o = bpy.data.objects.new('p', me); F.put(o, mat); o['sharp'] = sharp; me.polygons.foreach_set('use_smooth', [True] * len(I)); return take(o)


def crate(x0, x1, y0, y1, z0, z1, mat, sides='LRBTF'):
    """a box with only some of its faces. F +z, K -z, T up, B down"""
    f = {'F': ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), 'K': ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)), 'T': ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)), 'B': ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
        'L': ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)), 'R': ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0))}; return patch([f[s] for s in sides], mat)


def rivet(p, n, mat, k=4, rad=.021):
    """a low cone with k sides and nothing behind it"""
    p, n = v3(p), unit(v3(n)); a = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0))); b = np.cross(n, a); c = [p + (a * cos(i / k * TAU) + b * sin(i / k * TAU)) * rad for i in range(k)]
    K._raw([p + n * rad * .5] + c, [n] + [unit(n + (q - p) / rad * 1.1) for q in c], [x for i in range(k) for x in (0, 1 + i, 1 + (i + 1) % k)], mat)
def rivr(a, r, y, mat, k=4, out=1): rivet(pol(a, r - .002 * out, y), v3(pol(a, out, 0)), mat, k)


def stick(a, c, rad, mat, k=3, caps=False):
    """a thin rod with k sides, straight, round to the eye"""
    a, c = v3(a), v3(c); t = unit(c - a); u = unit(np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0))); v = np.cross(t, u); P, N, I = [], [], []
    for i in range(k): d = u * cos(i / k * TAU) + v * sin(i / k * TAU); P += [a + d * rad, c + d * rad]; N += [d, d]
    for i in range(k): p, q = 2 * i, 2 * ((i + 1) % k); I += [p, q, q + 1, p, q + 1, p + 1]
    if caps:
        for e, n in ((0, -t), (1, t)):
            o = len(P); P += [P[2 * i + e] for i in range(k)]; N += [n] * k
            for i in range(1, k - 1): I += [o, o + i + 1, o + i] if e == 0 else [o, o + i, o + i + 1]
    K._raw(P, N, I, mat)


def rod_(a, c, rad, mat, k=8, lid='c'):
    """a round piece with k sides and a lid only where one sees it: a, c or both"""
    a, c = v3(a), v3(c); t = unit(c - a); stick(a, c, rad, mat, k); u = unit(np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0))); v = np.cross(t, u)
    for e, p, n in (('a', a, -t), ('c', c, t)):
        if e in lid: o = [i if e == 'c' else -i for i in range(k)]; K._raw([p + (u * cos(i / k * TAU) + v * sin(i / k * TAU)) * rad for i in o], [n] * k, [x for i in range(1, k - 1) for x in (0, i, i + 1)], mat)
def knob(rad, at_, mat, k=6, tall=1.):
    """a small ball"""
    p = v3(at_); R = [(-1, 0), (-.7, .71), (0, 1), (.7, .71), (1, 0)]; P, N, I = [], [], []
    for y, r in R: P += [p + v3((cos(i / k * TAU) * r * rad, y * rad * tall, sin(i / k * TAU) * r * rad)) for i in range(k)]; N += [unit(v3((cos(i / k * TAU) * r, y, sin(i / k * TAU) * r))) for i in range(k)]
    for j in range(4):
        for i in range(k):
            a, b = j * k + i, j * k + (i + 1) % k; c, d = a + k, b + k
            if j < 3: I += [a, c, d]
            if j > 0: I += [a, d, b]
    K._raw(P, N, I, mat)


def flat2(p, n, mat):
    """a thin plate, both of its sides and no edge"""
    p = [v3(q) for q in p]; p = p if np.cross(p[1] - p[0], p[2] - p[0]).dot(v3(n)) > 0 else p[::-1]
    K._raw(list(p) + list(p), [n] * len(p) + [tuple(-x for x in n)] * len(p), [x for i in range(1, len(p) - 1) for x in (0, i, i + 1)] + [x + len(p) for i in range(1, len(p) - 1) for x in (0, i + 1, i)], mat)


# ------------------------------------------------------------------ the tank
RUST = '#8a4f30'
def runs(key, ends=.25):
    """rust that runs down from the seam over every row of plates: where there is some, longer and shorter"""
    def f(p, n):
        a = math.degrees(math.atan2(p[0], p[2])); i = round((a + 15) / 5); c = min(2, int(p[1] / .9 + .001)); c = c if p[1] > c * .9 + .02 or not c else c
        y1 = COURSE[c][1]; s = ends if i in (0, 6) else rnd(key, c, i) ** 1.6; d = y1 - p[1]; base = mix('#ffffff', '#cfc6ba', rnd(key, c) * .6); k = s * (1.25 if d < .05 else .75 if d < .6 else .12); return mix(base, RUST, k)
    return f
LAP = lambda: M('sheet', '#8f857a', 'wall'); RIV = lambda: M('sheet', '#b3a596', 'wall')
AS = [-15, -10, -5, 0, 5, 10, 15]


def shell(v):
    for c, (y0, y1, r) in enumerate(COURSE):
        f = runs((v, c)); round_(AS if c == 1 else [-15, -5, 5, 15] if not c else [-15, -10, 0, 5, 15], [(y0, r), (y1 - .45, r), (y1, r)], paint('sheet', lambda p, n, f=f, y0=y0: f((p[0], max(p[1], y0 + .03), p[2]), n), 'wall'))
        if c: round_([-15, -5, 5, 15], [(y0, r - .02), (y0, r)], LAP())
        a = (4, -8, 9)[(c + v) % 3]; w = .95; patch([([pol(a - w, r + .011, y0), pol(a + w, r + .011, y0), pol(a + w, r + .011, y1), pol(a - w, r + .011, y1)], pol(a, 1, 0))], LAP())      # the seam from top to bottom, one in every plate
        if c < 2:
            for i in range(5): rivr(a, r + .011, y0 + .10 + i * .17, RIV(), 3)
        if c: [rivr(-12.9 + i * 4.3, r, y0 + .045, RIV(), 4 if c == 1 else 3) for i in range(7)]
    round_([-15, 0, 15], [(0, RO + .06), (.07, RO + .06)], M('steel', '#9c8c7c', 'wall')); round_([-15, 0, 15], [(.07, RO + .06), (.07, RO - .03)], M('steel', '#9c8c7c', 'wall'))
@part
def shellA(): shell(0)
@part
def shellB(): shell(1)
@part
def shellC(): shell(2)


def inner(v):
    edge = lambda a: 1.24 + (0 if abs(a) > 14 else .05 * (rnd(v, a) - .5)); B = [-15, -6, 2, 9, 15] if v else [-15, -9, 0, 7, 15]
    round_(B, [(0, RI), (.16, RI), (edge, RI)], paint('sheet', lambda p, n: '#8f877c' if p[1] < .1 else '#ffffff', 'paint'), -1)
    round_(B, [(edge, RI), (1.8, RI)], paint('steel', lambda p, n: '#ffffff' if p[1] < 1.6 else '#a87e60', 'bare'), -1); round_([-15, -7.5, 0, 7.5, 15], [(1.8, RI), (1.8, RI - .015)], M('steel', '#6a5a4e', 'bare'), -1)
    round_([-15, -5, 5, 15], [(1.8, RI - .015), (2.81, RI - .015)], paint('steel', lambda p, n: '#dfd6ca' if p[1] < 2.5 else '#96705a', 'bare'), -1)
    for i in range(4): rivr(-4 if v else 7, RI - .015, 1.99 + i * .2, M('steel', '#b09a88', 'bare'), 3, -1)
    for i in range(5): rivr(-12 + i * 6, RI - .015, 1.85, M('steel', '#b09a88', 'bare'), 3, -1)
@part
def innerA(): inner(0)
@part
def innerB(): inner(1)


@part
def lintel():
    """over the way in"""
    f = runs('lintel'); round_(AS, [(2.19, RO + .03), (2.58, RO + .03), (2.7, RO + .03)], paint('sheet', f, 'wall')); round_([-15, -7.5, 0, 7.5, 15], [(2.19, RI - .015), (2.81, RI - .015)], M('steel', '#b8a492', 'bare'), -1)
    brick((1.40, .05, .34), (0, 2.225, 2.675), M('wood', '#8f7350')); [rivr(-12 + i * 4.8, RO + .03, 2.30, RIV(), 4) for i in range(6)]
@part
def sill(): brick((1.38, .035, .34), (0, .0175, 2.675), M('wood', '#7d6548'))
@part
def jamb():
    """where the plate was cut with a torch: burnt at its edge, planed boards behind. The right one, its neighbour is its mirror image"""
    box((.05, 2.2, .30), pol(14.5, 2.70, 1.1), M('wood', '#8f7350'), rot=(0, 15, 0), r=0)
    ys = [0, .3, .62, .9, 1.25, 1.55, 1.8, 2.1, 2.32]; w = [1.5, 2.1, 1.3, 1.9, 1.5, 2.3, 1.4, 1.8, .9]; P = [(pol(15, RO + .046, y), pol(15 + k * .6, RO + .046, y)) for y, k in zip(ys, w)]; patch([([a[0], a[1], b[1], b[0]], pol(15, 1, 0)) for a, b in zip(P, P[1:])], M('plain', '#5a4234'))


# ------------------------------------------------------------------ the name of the town, letters cut where the plates of the tank end
def letters(text, mid, name):
    W, H, S, K_ = .80, 1.16, .97, .735; L = {
        'P': [[(0, 0), (.22, 0), (.22, H), (0, H)], [(.22, .94), (.54, .94), (.64, H), (.22, H)], [(.54, .94), (.58, .90), (.80, 1.0), (.64, H)], [(.58, .70), (.80, .60), (.80, 1.0), (.58, .90)], [(.54, .66), (.64, .44), (.80, .60), (.58, .70)], [(.22, .44), (.64, .44), (.54, .66), (.22, .66)]],
        'L': [[(0, 0), (.22, 0), (.22, H), (0, H)], [(.22, 0), (.74, 0), (.74, .22), (.22, .22)]], 'E': [[(0, 0), (.22, 0), (.22, H), (0, H)], [(.22, 0), (.76, 0), (.76, .22), (.22, .22)], [(.22, .48), (.66, .48), (.66, .69), (.22, .69)], [(.22, .94), (.76, .94), (.76, H), (.22, H)]],
        'N': [[(0, 0), (.21, 0), (.21, H), (0, H)], [(.59, 0), (.80, 0), (.80, H), (.59, H)], [(.21, .74), (.59, 0), (.59, .42), (.21, H)]], 'T': [[(0, .94), (.80, .94), (.80, H), (0, H)], [(.29, 0), (.51, 0), (.51, .94), (.29, .94)]],
        'Y': [[(.29, 0), (.51, 0), (.51, .46), (.29, .46)], [(.29, .46), (.40, .46), (.40, .74), (.23, H), (0, H)], [(.40, .46), (.51, .46), (.80, H), (.57, H), (.40, .74)]]}
    R = RO + .050; total = len(text) * S - (S - W); deg = lambda x: mid + math.degrees((x - total / 2) * K_ / R); bins = {}
    for i, c in enumerate(text):
        for q in L[c]:
            q = [(deg(x + i * S), 1.20 + y) for x, y in q]
            for k in range(math.floor((min(a for a, _ in q) + 15) / 7.5), math.ceil((max(a for a, _ in q) + 15) / 7.5)):
                r = q
                for lim, s in ((k * 7.5 - 15, 1), (k * 7.5 - 7.5, -1)):
                    o = []
                    for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
                        d0, d1 = (x0 - lim) * s, (x1 - lim) * s
                        if d0 >= 0: o.append((x0, y0))
                        if d0 * d1 < 0: t = d0 / (d0 - d1); o.append((lim, lerp(y0, y1, t)))
                    r = o
                    if not r: break
                if len(r) > 2: bins.setdefault(math.floor(k / 4), []).append(r)
    for k, l in bins.items():
        with piece(f'{name}{k % 12}'):
            P, N, I = [], [], []
            for r in l: o = len(P); P += [pol(a - 30 * k, R, y) for a, y in r]; N += [pol(a - 30 * k, 1, 0) for a, _ in r]; I += [x for i in range(1, len(r) - 1) for x in (o, o + i, o + i + 1)]
            K._raw(P, N, I, paint('sheet', lambda p, n: mix('#ffffff', '#a98c70', clamp((1.75 - p[1]) * .9) * .6), 'name'))
@part
def names(): letters('PLENTY', 67, 'nameR'); letters('PLENTY', -61, 'nameL')


# ------------------------------------------------------------------ roof, floor, belly
SL = .478; RE, YE = 3.0, 2.64                                            # how steep, its edge
up = lambda r: YE + (RE - r) * SL
@part
def roof():
    A = list(range(0, 361, 15)); f = lambda p, n: mix('#ffffff', '#b98a68', (.75 if p[1] > 3.6 else .15 + .5 * rnd(round(math.atan2(p[0], p[2]) * 12), round(p[1] * 3))))
    round_(A, [(up(RE), RE), (up(1.9), 1.9), (up(.32), .32)], paint('sheet', f, 'roof')); m = M('sheet', '#a89a8c', 'roof')
    round_(A, [(YE - .09, RE), (YE, RE)], m); round_(A, [(YE - .09, RO - .03), (YE - .09, RE)], M('sheet', '#6f5f54', 'roof'))
    for i in range(12):                                                  # the seams of its plates
        a = i * 30 + 7.5; w = 1.0; r0, r1 = 2.995, .36; k = r0 / r1; patch([([pol(a - w, r0, up(r0) + .016), pol(a + w, r0, up(r0) + .016), pol(a + w * 3, r1, up(r1) + .016), pol(a - w * 3, r1, up(r1) + .016)], (0, 1, 0))], m)
    a = 33; n = M('sheet', '#d8cfc4', 'roof'); box((.66, .12, .66), v3(pol(a, 1.72, up(1.72) + .03)), m, rot=(25.5, a, 0), r=0); box((.72, .03, .74), v3(pol(a, 1.73, up(1.72) + .10)), n, rot=(25.5, a, 0), r=0); stick(pol(a - 4, 2.0, up(2.0) + .15), pol(a + 4, 2.0, up(2.0) + .15), .012, M('bare', '#9a948a'), 4)
    round_(list(range(0, 361, 36)), [(up(.32) - .03, .34), (up(.32) + .30, .20)], m); ball(.30, (0, up(.32) + .50, 0), M('bare', '#b9b3a6'), scale=(1, .86, 1), seg=8)
    round_(list(range(0, 361, 36)), [(up(.32) + .48, .310), (up(.32) + .52, .310)], M('steel', '#5a5048'))
    stick((0, up(.32) + .74, 0), (0, up(.32) + 1.25, 0), .012, M('bare', '#8a857c'), 4)
@part
def rafters():
    """the roof as one sees it from the bed"""
    A = list(range(0, 361, 15)); round_(A, [(up(2.66) - .03, 2.66), (up(.1) - .03, .1)], paint('sheet', lambda p, n: '#d9cbba' if p[1] < 3.0 else '#a88468', 'bare'), -1); m = M('steel', '#a3866e', 'bare')
    for i in range(8):
        a = i * 45 + 22.5; q = lambda r, s, d: tuple(v3(pol(a, r, up(r) - .03 - d)) + v3(pol(a + 90, s * .028, 0))); patch([([q(2.6, -1, .08), q(2.6, 1, .08), q(.12, 1, .08), q(.12, -1, .08)], (0, -1, 0))] + [([q(2.6, s, 0), q(2.6, s, .08), q(.12, s, .08), q(.12, s, 0)], pol(a + 90, s, 0)) for s in (-1, 1)], m)
    box((5.2, .10, .07), (0, 2.735, 0), m, r=0); rod_((0, 2.69, 0), (0, 2.668, 0), .07, M('steel', '#6c6258'), 7); rod_((0, up(.1) - .06, 0), (0, up(.1) - .17, 0), .16, m, 7)


@part
def deck():
    """15 degrees of the walkway and its plate under the tank, its middle looks to +z"""
    for i in range(3):
        a0 = -7.5 + 5 * i; t = ('#ffffff', '#d3cabd', '#ece4d8')[i]; round_([a0 + .14, a0 + 4.86], [(0, 3.495), (0, 2.76)], M('wood', t, 'board'))
    round_([-7.5, 7.5], [(-.022, 3.48), (-.022, 2.76)], M('plain', '#2c231c')); round_([-7.5, 7.5], [(-.14, 3.495), (.0, 3.495)], M('steel', '#d8cdc0', 'iron')); round_([-7.5, 7.5], [(-.14, 2.40), (-.14, 3.5)], paint('sheet', lambda p, n: '#b9a08a' if math.hypot(p[0], p[2]) > 3 else '#7d6450', 'iron'))
@part
def bracket():
    m = M('steel', '#c9bdb0', 'iron'); flat2([(0, -.62, 2.36), (0, -.24, 3.36), (0, -.14, 3.42), (0, -.14, 2.44)], (1, 0, 0), m); flat2([(-.05, -.62, 2.36), (.05, -.62, 2.36), (.05, -.22, 3.40), (-.05, -.22, 3.40)], unit(v3((0, -1, .38))), m)
@part
def belly():
    def f(p, n): i = round(math.degrees(math.atan2(p[0], p[2])) / 15) % 24; return mix('#ffffff', RUST, (.9 if p[1] > -.2 else .6 if p[1] < -1.1 else .25) * (.3 + .7 * rnd('belly', i)))
    round_(list(range(0, 361, 15)), [(-1.31, .24), (-1.12, 1.35), (-.60, 2.20), (-.13, 2.5)], paint('sheet', f, 'wall'), smooth=True)
    round_(list(range(0, 361, 36)), [(-1.34, .33), (-1.28, .33)], M('steel', '#a3988c', 'iron')); round_(list(range(0, 361, 36)), [(-1.34, .24), (-1.34, .33)], M('steel', '#a3988c', 'iron'))


@part
def rail():
    """the post at 0 degrees and what runs from it to the next one at 15"""
    m = M('steel', '#ffffff', 'iron'); R = 3.42; a, c = v3(pol(0, R, 0)), v3(pol(15, R, 0)); u = lambda p, y: tuple(p + v3((0, y, 0)))
    stick(u(a, 0), u(a, 1.0), .028, m, 3); stick(u(a, .98), u(c, .98), .026, m, 3); stick(u(a, .52), u(c, .52), .016, m, 3); flat2([u(a, .03), u(c, .03), u(c, .14), u(a, .14)], pol(7.5, 1, 0), M('steel', '#c9bdb0', 'iron'))
@part
def railpost(): m = M('steel', '#ffffff', 'iron'); stick((0, 0, 0), (0, 1.0, 0), .026, m, 4, True)


# ------------------------------------------------------------------ legs, struts, pipe, ladder
@part
def leg():
    """two channels and the flat bars laced between them, 7.9 long"""
    m = M('steel', '#ffffff', 'iron'); d = M('steel', '#a3988c', 'iron'); y0, y1, h, f = .2, 7.92, .13, .06
    for s in (-1, 1):
        patch([([(s * h, y0, -h), (s * h, y0, h), (s * h, y1, h), (s * h, y1, -h)], (s, 0, 0))] + [([(s * h, y0, e * h), (s * (h - f), y0, e * h), (s * (h - f), y1, e * h), (s * h, y1, e * h)], (0, 0, e)) for e in (-1, 1)], m, 20); patch([([(s * (h - .012), y0, -h), (s * (h - .012), y0, h), (s * (h - .012), y1, h), (s * (h - .012), y1, -h)], (-s, 0, 0))], d)
    n = 10; w = .022; s0 = (y1 - y0) / n
    for e in (-1, 1):
        for i in range(n): s = 1 if (i + (e > 0)) % 2 else -1; a, b = y0 + i * s0, y0 + (i + 1) * s0; flat2([(-s * (h - f / 2), a - w, e * (h - .003)), (-s * (h - f / 2), a + w, e * (h - .003)), (s * (h - f / 2), b + w, e * (h - .003)), (s * (h - f / 2), b - w, e * (h - .003))], (0, 0, e), d)
@part
def gusset():
    """the plates where struts and rods meet a leg"""
    m = M('steel', '#e0d6ca', 'iron')
    for z in (-.145, .145): patch([([(-.24, -.20, z), (.24, -.20, z), (.24, .16, z), (-.24, .16, z)], (0, 0, z))], m)
    for x in (-.145, .145): patch([([(x, -.20, -.24), (x, -.20, .24), (x, .16, .24), (x, .16, -.24)], (x, 0, 0))], m)
@part
def strut():
    """half a strut, 1 long from the middle towards the leg"""
    m = M('steel', '#ffffff', 'iron'); d = M('steel', '#a3988c', 'iron')
    for y in (-.10, .10): stick((0, y, 0), (1, y, 0), .034, m, 3)
    for i in range(3): s = 1 if i % 2 else -1; a, b = i / 3, (i + 1) / 3; flat2([(a, -s * .10 - .016, 0), (b, s * .10 - .016, 0), (b, s * .10 + .016, 0), (a, -s * .10 + .016, 0)], (0, 0, 1), d)
@part
def tie(): stick((0, 0, 0), (0, 1, 0), .014, M('bare', '#a89e92'), 3)
@part
def buckle(): stick((0, -.16, 0), (0, .16, 0), .032, M('steel', '#8d8378', 'iron'), 4)
@part
def foot():
    m = M('concrete', '#a39b8d'); H = .42; b, t = .50, .34; c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = lambda k, y: [(x * k, y, z * k) for x, z in c]
    lo, hi = P(b, .02), P(t, H); patch([([a[i], a[(i + 1) % 4], e[(i + 1) % 4], e[i]], (n[0], .2, n[1])) for a, e in ((lo, hi),) for i, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0)))] + [(hi, (0, 1, 0))], m, 20)
    crate(-.25, .25, H - .01, H + .028, -.25, .25, M('steel', '#a3988c', 'iron'), 'LRFKT')
    for x, z in c: rod_((x * .20, H, z * .20), (x * .20, H + .075, z * .20), .026, M('bare', '#8a8176'), 3)
@part
def riser():
    """from the ground into the belly of the tank, 6.3 long"""
    m = M('steel', '#e6ddd2', 'wall'); R = .25; A = list(range(0, 361, 30)); round_(A, [(.1, R), (6.3, R)], paint('steel', lambda p, n: mix('#e6ddd2', RUST, rnd(round(math.atan2(p[0], p[2]) * 9), round(p[1])) * .7), 'wall'))
    for y, s in ((.16, 1), (3.1, 1), (3.1, -1)): round_(A, [(y - .045, R + .075), (y + .045, R + .075)], m) if s > 0 else 0; round_(A, [(y + .045, R + .075), (y + .045, R)] if s > 0 else [(y - .045, R), (y - .045, R + .075)], m)
    patch([([(x * .48, -.1, .48), (x * .48 + .96, -.1, .48), (x * .48 + .96, .10, .48), (x * .48, .10, .48)], (0, 0, 1)) for x in (-1,)] + [([(-.48, -.1, -.48), (.48, -.1, -.48), (.48, .10, -.48), (-.48, .10, -.48)], (0, 0, -1)), ([(-.48, -.1, -.48), (-.48, -.1, .48), (-.48, .1, .48), (-.48, .1, -.48)], (-1, 0, 0)), ([(.48, -.1, -.48), (.48, -.1, .48), (.48, .1, .48), (.48, .1, -.48)], (1, 0, 0)), ([(-.48, .1, -.48), (.48, .1, -.48), (.48, .1, .48), (-.48, .1, .48)], (0, 1, 0))], M('concrete', '#a39b8d'), 20)
@part
def ladder():
    """to the walkway at 7.6, its rails bend back to the railing"""
    m = M('steel', '#ffffff', 'iron'); T = 7.6
    for s in (-1, 1): x = s * .24; tube([(x, .02, 0), (x, T + .90, 0), (x, T + .99, -.07), (x, T + .90, -.15), (x, T + .05, -.15)], .020, m, seg=4, res=1, smooth_=False)
    for i in range(23): stick((-.24, .3 + i * .32, 0), (.24, .3 + i * .32, 0), .015, M('bare', '#a59a8e'), 3)
    for y, d in ((2.4, 1.13), (5.0, 1.37)):
        for s in (-1, 1): stick((s * .24, y, 0), (s * .24, y, -d), .014, m, 3)
@part
def gauge():
    """a board with lines, a cord over a wheel and a red ball on it: up means empty. On the plate, which looks to +z"""
    w = M('wood', '#d9d0b8'); k = M('plain', '#3a322b'); box((.20, 2.02, .025), (0, 1.48, .065), w, r=0)
    for i in range(13): y = .55 + i * .155; L = .13 if i % 3 == 0 else .07; crate(-.085, -.085 + L, y - .009, y + .009, .07, .0865, k, 'F')
    for y in (.60, 2.36): bar((.06, .04, .07), (0, y, .020), M('steel', '#8d8378'), r=0)
    rod_((.044, 2.60, .125), (.066, 2.60, .125), .07, M('steel', '#8d8378'), 8, 'ac'); bar((.03, .05, .16), (.02, 2.60, .06), M('steel', '#6d655c'), r=0); stick((.055, 2.60, .195), (.055, 2.20, .195), .006, M('plain', '#4a433a'), 3)
    knob(.085, (.055, 2.13, .195), M('steel', '#a8382a'), 8); stick((.055, .50, .195), (.055, 2.06, .195), .004, M('plain', '#4a433a'), 3); bar((.05, .03, .18), (.055, .50, .12), M('steel', '#6d655c'), r=0)
@part
def chimney():
    """the pipe of the stove: up, out through the plate and up past the roof. Heights from the walkway, the middle of the tank is 0"""
    m = M('steel', '#5d554e'); z = -3.13; tube([(0, .91, -1.95), (0, 2.0, -1.95), (0, 2.14, -2.06), (0, 2.16, -2.25), (0, 2.16, -2.90), (0, 2.18, z + .10), (0, 2.30, z), (0, 3.45, z)], .065, m, seg=6, res=1); stick((0, .912, -1.95), (0, .96, -1.95), .080, m, 8)
    for a, c in ((-2.64, -2.600), (-2.80, -2.868)): rod_((0, 2.16, a), (0, 2.16, c), .17, M('steel', '#7a6a5c'), 9)
    for s in (-1, 1): stick((s * .05, 3.43, z), (s * .05, 3.60, z), .007, m, 3)
    knob(.15, (0, 3.61, z), m, 7, .35)


# ------------------------------------------------------------------ what belongs to the home
@part
def floor():
    R = 2.60; n = 24; w = 2 * R / n; z = lambda x: math.sqrt(max(0, R * R - x * x))
    for i in range(n):
        x0, x1 = -R + i * w, -R + (i + 1) * w; a, b = z(x0), z(x1); k = (rnd('joint', i) - .5) * min(a, b) * 1.1; e = .004; t = lambda j: shade('#ffffff', .74 + .26 * rnd('board', i, j))
        for j, P in ((0, [(x0 + e, -a), (x1 - e, -b), (x1 - e, k - e), (x0 + e, k - e)]), (1, [(x0 + e, k + e), (x1 - e, k + e), (x1 - e, b), (x0 + e, a)])):
            if min(a, b) < .1 and max(a, b) < .1: continue
            patch([([(x, .02, zz) for x, zz in P], (0, 1, 0))], M('wood', t(j), 'board'))
    round_([x * 15 for x in range(25)], [(.008, 2.64), (.008, 0)], M('plain', '#1d1713'))
@part
def rug():
    """plaited out of rags"""
    A = [i * 22.5 for i in range(17)]; C = ['#b9a27c', '#ffffff', '#cdbb98', '#ffffff']; R = [0, .32, .66, .90, 1.22]
    for r0, r1, c in zip(R, R[1:], C): round_(A, [(.028, r1), (.028, r0)], M('plain', c, 'rug' if c == '#ffffff' else None))
    round_(A, [(.0205, 1.23), (.028, 1.22)], M('plain', '#a89a88', 'rug'))
@part
def curtain():
    """a cloth pushed to one side: .6 wide, hangs 2 m from its rod at 0"""
    n = 12; f = lambda i, y: .045 * sin(i * 1.75) * (1 + .35 * y) + .01 * sin(i + y * 4); X = lambda i, y: -.30 + .6 * i / n + .03 * sin(y * 3) * (i / n - .5); P, N, I = [], [], []; ys = [0, -2.0]
    for y in ys:
        for i in range(n + 1): d = (f(i + .01, y) - f(i - .01, y)) / .02 * n / .6; P.append((X(i, y), y - .02, f(i, y))); N.append(tuple(unit(v3((-d, 0, 1)))))
    for k in range(len(ys) - 1):
        for i in range(n): a = k * (n + 1) + i; b = a + n + 1; I += [a, b, b + 1, a, b + 1, a + 1]
    c = paint('plain', lambda p, n: mix('#8a8078', '#ffffff', .5 + p[2] * 11), 'cloth'); K._raw(P, N, I, c); K._raw(P, [tuple(-x for x in q) for q in N], [I[i + k] for i in range(0, len(I), 3) for k in (0, 2, 1)], c)
    stick((-.36, 0, 0), (1.02, 0, 0), .012, M('bare', '#9a948a'), 5)
@part
def bulbs():
    """half a string of bulbs: from a nail at 0 to the middle, .9 to the right and .12 lower. Most of them are out"""
    k = M('plastic', '#26221d'); p = lambda t: (.9 * t, -.16 * (1 - (1 - t) ** 2), 0); [stick(p(i / 4), p((i + 1) / 4), .007, k, 3) for i in range(4)]
    for t, c in ((.28, '#d8c8a0'), (.64, '#b8665a')): x, y, _ = p(t); stick((x, y, 0), (x, y - .05, 0), .016, k, 4); knob(.032, (x, y - .075, 0), M('plastic', c), 5, 1.2)
    x, y, _ = p(1); stick((x, y, 0), (x, y - .05, 0), .018, k, 4)
@part
def bulbpost(): m = M('steel', '#c9bdb0', 'iron'); stick((0, 0, 0), (0, 2.24, 0), .018, m, 4, True)


# ------------------------------------------------------------------ the pump house
@part
def board1():
    """one field of the front, 1 by 1: upright boards"""
    crate(-.5, .5, 0, 1, 0, .010, M('wood', '#ffffff', 'barn'), 'F')
@part
def batten(): crate(-.024, .024, 0, 1, .005, .030, M('wood', '#d8d0c6', 'barn'), 'LRF')
@part
def corner():
    """the board at a corner of the house, 1 high. The corner is at 0, the house to the left of it and behind"""
    m = M('wood', '#ffffff', 'trim'); patch([([(-.11, 0, .045), (.045, 0, .045), (.045, 1, .045), (-.11, 1, .045)], (0, 0, 1)), ([(.045, 0, .045), (.045, 0, -.11), (.045, 1, -.11), (.045, 1, .045)], (1, 0, 0)), ([(-.11, 0, 0), (-.11, 0, .045), (-.11, 1, .045), (-.11, 1, 0)], (-1, 0, 0)), ([(.045, 0, -.11), (0, 0, -.11), (0, 1, -.11), (.045, 1, -.11)], (0, 0, -1))], m, 20)
RL, RW = 2.196, 4.1                                                      # one side of the roof: down the slope (+z), along the ridge (x)
@part
def tinroof():
    ribs(RW, RL, .30, .036, mat=paint('sheet', lambda p, n: mix('#ffffff', '#a9805f', .1 + .75 * rnd('tin', round(p[0] * 2.1), round(p[2]))), 'tin'), at_=(0, .075, 0), flat=True)
    m = M('wood', '#ffffff', 'trim'); w = M('wood', '#c9b594')
    for s in (-1, 1): x = s * (RW / 2 - .02); box((.04, .15, RL), (x, .035, 0), m, r=0)
    crate(-RW / 2, RW / 2, .0, .075, RL / 2 - .05, RL / 2 - .02, M('wood', '#8f7d66'), 'F')
@part
def underroof():
    """boards and rafters under it"""
    w = M('wood', '#c9b594'); crate(-RW / 2 + .04, RW / 2 - .04, 0, .07, -RL / 2, RL / 2 - .05, w, 'B')
    for i in range(4): x = -1.35 + i * .9; crate(x - .03, x + .03, -.09, .001, -RL / 2 + .03, RL / 2 - .32, M('wood', '#a89270'), 'LRB')
@part
def ridge(): w = M('sheet', '#d0c4b6', 'tin'); patch([([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, s)) for s in (-1, 1) for x0, x1, y0, z0, y1, z1 in ((-2.06, 2.06, -.035, s * .17, .022, 0),)], w, 50)
@part
def gable(front=True):
    """the triangle over the front wall, 3.8 wide. Its foot is 0, its outer face z 0"""
    H = .585; B = 1.9; m = M('wood', '#ffffff', 'barn'); y = lambda x: H * (1 - abs(x) / B); patch([([(-B, 0, 0), (B, 0, 0), (0, H, 0)], (0, 0, 1))], m)
    for i in range(-5, 6):
        x = i * .3
        if x and front: patch([([(x - .024, 0, .024), (x + .024, 0, .024), (x + .024, y(x + .024), .024), (x - .024, y(x - .024), .024)], (0, 0, 1))] + [([(x + s * .024, 0, 0), (x + s * .024, 0, .024), (x + s * .024, y(x + s * .024), .024), (x + s * .024, y(x + s * .024), 0)], (s, 0, 0)) for s in (-1, 1)], M('wood', '#d8d0c6', 'barn'))
    crate(-B - .03, B + .03, -.075, .045, -.02, .045, M('wood', '#ffffff', 'trim'), 'FTB')
@part
def gableback(): gable(False)
@part
def gablein(): patch([([(-1.9, 0, -.14), (1.9, 0, -.14), (0, .585, -.14)], (0, 0, -1))], M('wood', '#8f7f66'))
@part
def vent():
    """slats in the gable"""
    m = M('wood', '#ffffff', 'trim'); crate(-.20, .20, 0, .26, .0, .02, M('plain', '#1d1814'), 'F')
    for s in (-1, 1): crate(s * .20 - .025, s * .20 + .025, -.03, .29, 0, .045, m, 'LRTBF')
    for y in (0, .26): crate(-.176, .176, y - .025, y + .025, 0, .042, m, 'TBF')
    for i in range(4): patch([([(-.18, .022 + i * .057, .038), (.18, .022 + i * .057, .038), (.18, .064 + i * .057, .010), (-.18, .064 + i * .057, .010)], (0, .6, 1))], M('wood', '#d8d0c6', 'trim'))
@part
def tiebeam(): bar((3.42, .09, .09), (0, .045, 0), M('wood', '#9a8464'), r=0)


@part
def plinth(): brick((1.24, .17, .70), (0, .085, 0), M('concrete', '#c9c2b4'))
@part
def engine():
    """a pump with one cylinder and a flywheel, all cast iron. Its foot stands on the plinth, .17 high; what one turns is on the right"""
    c = M('steel', '#ffffff', 'cast'); d = M('steel', '#8f8a82', 'cast'); b = M('bare', '#a39c90'); A = list(range(0, 361, 40)); k = M('steel', '#3a342e')
    turned = lambda x, z, rows, mat: round_(A, [(y, r) for r, y in rows], mat, at_=(x, 0, z))
    brick((1.10, .07, .46), (-.02, .205, 0), c)
    turned(-.30, 0, [(.20, .24), (.145, .32), (.145, .60), (.19, .615), (.19, .665), (.155, .67), (.155, .84), (.185, .855), (.185, .885), (.06, .93)], c)      # the cylinder
    turned(-.30, -.02, [(.05, .90), (.05, .955), (.125, 1.06), (.125, 1.21), (.07, 1.30), (0, 1.325)], d)      # the vessel of air on it
    for z in (-.16, .16): patch([([(.02, .24, z + s * .025), (.36, .24, z + s * .025), (.25, .60, z + s * .025), (.13, .60, z + s * .025)], (0, 0, s)) for s in (-1, 1)] + [([(a, .24, z - .025), (a, .24, z + .025), (e, .60, z + .025), (e, .60, z - .025)], (q, .2, 0)) for a, e, q in ((.02, .13, -1), (.36, .25, 1))], c); rod_((.19, .62, z - .0375), (.19, .62, z + .0375), .062, d, 8, 'ac')
    stick((.19, .62, -.12), (.19, .62, .32), .026, b, 6, True); rod_((.19, .62, -.04), (.19, .62, 0), .10, d, 10, 'ac'); stick((.19, .68, .01), (-.12, .755, .01), .020, b, 5, True); stick((-.16, .755, .01), (-.06, .755, .01), .032, b, 6, True)      # shaft, crank and rod
    z = .285; R = .345; sec = [(-.030, -.030), (.022, -.030), (.022, .030), (-.030, .030)]; n = 16; P = [(.19 + cos(i / n * TAU) * R, .62 + sin(i / n * TAU) * R, z) for i in range(n)]; sweep(P, sec, M('steel', '#ffffff', 'wheel'), out=lambda i, p: (p[0] - .19, p[1] - .62, 0), closed=True, sharp=50)      # the wheel
    for i in range(5): a = i / 5 * TAU + .4; stick((.19 + cos(a) * .05, .62 + sin(a) * .05, z), (.19 + cos(a) * .32, .62 + sin(a) * .32, z), .018, M('steel', '#ffffff', 'wheel'), 3)
    rod_((.19, .62, .24), (.19, .62, .33), .060, c, 8)
    stick((-.42, .44, -.02), (-.60, .44, -.02), .05, d, 8); rod_((-.45, .44, -.02), (-.49, .44, -.02), .085, c, 8, 'c'); rod_((-.58, .44, -.02), (-.61, .44, -.02), .085, c, 8, 'ac')      # water out, to the left
    tube([(-.30, .48, -.13), (-.30, .48, -.26), (-.30, .40, -.30), (-.30, -.17, -.30)], .045, d, seg=7, res=1); rod_((-.30, .48, -.16), (-.30, .48, -.19), .08, c, 8, 'c')      # water in, out of the ground behind
    rod_((-.30, .765, .14), (-.30, .765, .185), .075, c, 9); rod_((-.30, .765, .185), (-.30, .765, .192), .060, M('plain', '#d8d0b8'), 9); crate(-.305, -.293, .76, .812, .19, .1995, k, 'F')      # how much it gives
@part
def gate():
    """a gate valve with a red wheel, a pipe of .05 runs through it along x"""
    c = M('steel', '#ffffff', 'cast'); b = M('bare', '#a39c90'); w = M('steel', '#a13a2b'); stick((-.07, 0, 0), (.07, 0, 0), .075, c, 8)
    for s in (-1, 1): rod_((s * .068, 0, 0), (s * .092, 0, 0), .095, c, 8, 'ac')
    rod_((0, .05, 0), (0, .15, 0), .050, c, 6); stick((0, .15, 0), (0, .26, 0), .012, b, 3); ring(.095, .012, (0, .245, 0), w, seg=9, n=3)
    for i in range(2): a = i * PI / 2; stick((-cos(a) * .09, .245, -sin(a) * .09), (cos(a) * .09, .245, sin(a) * .09), .008, w, 3)
@part
def pipe(): stick((0, 0, 0), (1, 0, 0), .05, M('steel', '#ffffff', 'pipe'), 7)
@part
def elbow():
    """from -x round to +y, its corner at 0, .09 long on both sides, with its collars"""
    m = M('steel', '#d8d0c4', 'pipe'); tube([(-.10, 0, 0), (-.045, .006, 0), (-.006, .045, 0), (0, .10, 0)], .060, m, seg=5, res=1)
@part
def saddle(): crate(-.13, .13, -.1, .085, -.10, .10, M('concrete', '#a59d8e'), 'LRTFK')
@part
def valvebody():
    """what the wheel of the tap sits on: it looks to +z, a pipe along x"""
    c = M('steel', '#ffffff', 'cast'); stick((-.08, 0, 0), (.08, 0, 0), .085, c, 9)
    for s in (-1, 1): rod_((s * .078, 0, 0), (s * .102, 0, 0), .10, c, 9, 'ac')
    rod_((0, 0, .04), (0, 0, .16), .055, c, 7); stick((0, 0, .16), (0, 0, .225), .016, M('bare', '#a39c90'), 5)
@part
def slab():
    """the wet place under the tap"""
    brick((1.3, .16, 1.0), (0, -.02, 0), M('concrete', '#a59d8e')); crate(-.16, .16, .0601, .062, .06, .30, M('plain', '#2a2622'), 'T'); [crate(-.14 + i * .07 - .012, -.14 + i * .07 + .012, .061, .068, .05, .31, M('steel', '#6d655c'), 'TLR') for i in range(5)]


run('tankhouse')
