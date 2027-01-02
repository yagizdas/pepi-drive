"""What grows and lies in the snow and in the burnt land (src/art/wild/cold.js puts it together): firs, dead and burnt trees, rocks under snow, a ruin, snow poles and fences, the guard rail

The name of a surface is its kind (AS in src/art/cladding.js). Origin on the ground. @tree: made at half its size, a file holds no piece longer than 9.8 m; the game takes it twice as big.
What breaks has pieces name_0, name_1 ... : the same thing cut apart, with the wood showing at the cut.
"""
import sys, os, random, json; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
rnd = lambda *k: random.Random(str(k)).random()
KEEP = []; F.fresh(); K.T0[0] = time.time()
def S_(kind, f): KEEP.append(f); return M('plain', f, kind)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
def noise(x, y, s=0):
    i, j = math.floor(x), math.floor(y); f, k = x - i, y - j; f = f * f * (3 - 2 * f); k = k * k * (3 - 2 * k); return lerp(lerp(rnd(s, i, j), rnd(s, i + 1, j), f), lerp(rnd(s, i, j + 1), rnd(s, i + 1, j + 1), f), k)
def noise3(x, y, z, s=0): return (noise(x + 3.1, y, s) + noise(y + 7.7, z, s + 1) + noise(z - 2.3, x, s + 2)) / 3


# ------------------------------------------------------------------ finished triangles
def raw(P, N, I, mat):
    """every triangle is turned the way its normals look"""
    P = np.asarray(P, float); N = np.asarray(N, float); J = []
    for a, b, c in np.asarray(I, int).reshape(-1, 3):
        f = np.cross(P[b] - P[a], P[c] - P[a])
        if np.linalg.norm(f) > 1e-10: J += [a, b, c] if f.dot(N[a] + N[b] + N[c]) >= 0 else [a, c, b]
    if J: K._raw(P, N, J, mat)
def flat(T_, mat, out=None):
    """flat triangles or quads; out: a point they look away from, or None: as they are"""
    P, N, I = [], [], []
    for p in T_:
        p = [v3(q) for q in p]; n = unit(np.cross(p[1] - p[0], p[2] - p[0]))
        if out is not None and n.dot(sum(p) / len(p) - v3(out)) < 0: n = -n
        o = len(P); P += p; N += [n] * len(p); I += [x for i in range(1, len(p) - 1) for x in (o, o + i, o + i + 1)]
    raw(P, N, I, mat)
def block(x, y, z, mat, skip='', turn_=0., mid=None):
    """x, y, z: (from, to). skip: faces nobody sees, of l r b t k f"""
    (x0, x1), (y0, y1), (z0, z1) = x, y, z; c = mid or ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); ca, sa = cos(turn_), sin(turn_)
    def q(a, b, d): a -= c[0]; d -= c[2]; return (c[0] + a * ca + d * sa, b, c[2] + d * ca - a * sa)
    F_ = {'l': [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], 'r': [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], 'b': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 't': [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 'k': [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], 'f': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]}
    flat([[q(*p) for p in f] for k, f in F_.items() if k not in skip], mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


# ------------------------------------------------------------------ trunks
class Stem:
    """a trunk. mid(s), rad(s): its middle and how thick it is at s (metres along `up`); lob: how uneven"""
    def __init__(s, mid, rad, up=(0, 1, 0), lob=.06, seed=1): s.mid, s.rad, s.lob, s.seed = mid, rad, lob, seed; s.up = unit(v3(up)); s.u = unit(np.cross(s.up, (0, 0, 1) if abs(s.up[2]) < .9 else (1, 0, 0))); s.w = np.cross(s.u, s.up)
    def out(s, a): return s.u * cos(a) + s.w * sin(a)
    def at(s, y, a, k=1.): return v3(s.mid(y)) + s.out(a) * s.rad(y, a) * (1 + s.lob * sin(a * 2 + s.seed + y * .8)) * k
def jag(k, y, h, seed): return [y + h * (rnd(seed, j) - .5) * (1. if j % 2 else .45) + (h * .55 if j % 2 else -h * .25) for j in range(2 * k)]
def bole(st, ys, k, mat, low=None, high=None, tip=None, inner=None, twist=0.):
    """the trunk from ys[0] to ys[-1] with k sides. low, high: splintered breaks (lists of 2k heights); tip: height of its point. inner: what shows at a break"""
    A = [i / k * TAU for i in range(k)]; B = [i / (2 * k) * TAU for i in range(2 * k)]; P, N, I = [], [], []; R = []
    def ring(hs, an): o = len(P); P.extend(st.at(h, a) for h, a in zip(hs, an)); N.extend(st.out(a) for a in an); return o
    for y in ys: R.append(ring([y] * k, A))
    for a, b in zip(R, R[1:]): I += [x for j in range(k) for x in (a + j, a + (j + 1) % k, b + (j + 1) % k, a + j, b + (j + 1) % k, b + j)]
    for br, r in ((low, R[0]), (high, R[-1])):
        if not br: continue
        o = ring(br, B); I += [x for j in range(k) for x in (r + j, r + (j + 1) % k, o + 2 * j + 1, r + j, o + 2 * j + 1, o + 2 * j, r + (j + 1) % k, o + 2 * j + 1, o + (2 * j + 2) % (2 * k))]
    if tip is not None: o = len(P); P.append(v3(st.mid(tip))); N.append(st.up); I += [x for j in range(k) for x in (R[-1] + j, R[-1] + (j + 1) % k, o)]
    raw(P, N, I, mat)
    for br, s in ((low, -1), (high, 1)):
        if br:                                                           # the wood inside: a bowl of splinters, the same on both pieces
            m = sum(br) / len(br); c = v3(st.mid(m)) + st.up * (m - min(br)) * .5 - st.up * .04; q = [st.at(h, a, .995) for h, a in zip(br, B)]; flat([(c, q[j], q[(j + 1) % (2 * k)]) for j in range(2 * k)], inner, c - st.up * s * 9)
def arm(pts, r0, r1, mat, k=3, blunt=False):
    """a branch of k sides through the points, to a point or broken off"""
    P0 = [v3(p) for p in pts]; n = len(P0); P, N, I = [], [], []; u = None
    for i in range(n if blunt else n - 1):
        t = unit(P0[min(i + 1, n - 1)] - P0[max(i - 1, 0)]); u = unit(np.cross(t, (0, 1, 0) if abs(t[1]) < .95 else (1, 0, 0))) if u is None else unit(u - t * u.dot(t)); w = np.cross(t, u); r = lerp(r0, r1, i / (n - 1))
        for j in range(k): a = (j + .25) / k * TAU; d = u * cos(a) + w * sin(a); P.append(P0[i] + d * r); N.append(d)
        if i: o = (i - 1) * k; I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, o + k + (j + 1) % k, o + j, o + k + (j + 1) % k, o + k + j)]
    o = len(P) - k; e = unit(P0[-1] - P0[-2])
    if blunt: P += P[o:o + k]; N += [e] * k; I += [x for j in range(1, k - 1) for x in (o + k, o + k + j, o + k + j + 1)]
    else: P.append(P0[-1]); N.append(e); I += [x for j in range(k) for x in (o + j, o + (j + 1) % k, len(P) - 1)]
    raw(P, N, I, mat)
TREES = {}
def half_():                                                            # the part that was just made, at half its size
    for k, l in BINS.items():
        if k[0] == CUR.part: l[:] = [(P * .5, N, C, U, I) for P, N, C, U, I in l]
def timber(name, st, ys, k, mat, inner, arms, cuts, tip=None, top=None, lo=None, foot=-.45, half=True, h=.5, more=None):
    """a tree without leaves: the whole one, its pieces name_0, name_1 ... cut at `cuts`, and lo. arms: [height, points, r0, r1, sides, blunt]; those of a piece fall with it. top: height of a broken top"""
    end = dict(tip=tip) if top is None else dict(high=jag(k, top, h * .6, name + 't'), inner=inner)
    def put(n, f):
        with piece(n):
            f()
            if half: half_()
    def whole():
        bole(st, ys, k, mat, **end); [arm(p, a, b, mat, q, e) for _, p, a, b, q, e in arms]
        if more: more()
    put(name, whole); J = [jag(k, c, h, f'{name}{i}') for i, c in enumerate(cuts)]; E = [-99] + list(cuts) + [99]
    for i in range(len(E) - 1):
        def bit(i=i):
            y = [v for v in ys if E[i] + h * .75 < v < E[i + 1] - h * .75]
            if not i: y = [foot] + [v for v in y if v > foot + .1]
            if i: y = [E[i] + h * .95] + y
            if i < len(cuts): y = y + [E[i + 1] - h * .85]
            o = dict(inner=inner)
            if i: o['low'] = J[i - 1]
            if i < len(cuts): o['high'] = J[i]
            else: o.update(end)
            bole(st, sorted(y), k, mat, **o); [arm(p, a, b, mat, q, e) for y_, p, a, b, q, e in arms if E[i] < y_ <= E[i + 1]]
        put(f'{name}_{i}', bit)
    if lo: put(name + '_lo', lo)
def flare(y, a, amt=.6, high=.8, n=3, ph=0.): return 1 + amt * max(0., 1 - max(0, y + .15) / high) ** 2 * (1 + .5 * cos(n * a + ph))
def tab(x, X, Y): return float(np.interp(x, X, Y))
PALE = lambda st: S_('wood', lambda p, n: mix('#c49a66', '#8d6a44', 2.2 * rnd(round(p[0] * 90), round(p[2] * 90), 3) - .5))


# ------------------------------------------------------------------ the fir in the snow: only its trunk, the boughs are cards
def fir():
    st = Stem(lambda y: (.05 * sin(y * .5), y, .05 * sin(y * .37 + 1) - .04), lambda y, a: tab(y, [-.6, 1, 4, 8, 11.2], [.27, .235, .175, .085, .012]) * flare(y, a, .55, .8, 3, 1), seed=2); m = S_('bark', lambda p, n: mix('#2a211a', '#5d4f43', p[1] / 14 + .35 * noise(p[0] * 9, p[1] * 2, 4) - .15))
    timber('fir', st, [-.6, .15, 1.0, 4.4, 8.2], 5, m, PALE(st), [], [.78, 4.6], tip=11.2)
fir()
def small():                                                            # the pine of the older roads, 5.7 m
    st = Stem(lambda y: (.03 * sin(y * .9), y, .03 * sin(y * .7 + 2)), lambda y, a: tab(y, [-.4, .8, 3, 5.3], [.19, .15, .085, .01]) * flare(y, a, .4, .5), seed=5); m = S_('bark', lambda p, n: mix('#45362c', '#7a6654', p[1] / 5))
    timber('pine', st, [-.4, .1, 1.4, 3.4], 5, m, PALE(st), [], [.5, 2.3], tip=5.3, half=False, h=.34, foot=-.35)
small()


# ------------------------------------------------------------------ dead for years: grey, without bark, its branches broken at all lengths
def deadpine():
    mid = lambda y: (.05 * y / 3 + .06 * sin(y * .8), y, .05 * sin(y * .55)); st = Stem(mid, lambda y, a: tab(y, [-.3, .6, 2.5, 5, 7], [.20, .17, .135, .08, .035]) * flare(y, a, .45, .7, 3, .6), lob=.10, seed=4)
    m = S_('bark', lambda p, n: mix('#4a3f37', '#a3968a', .12 + p[1] / 6.5 + .45 * (noise(p[0] * 7 + p[2] * 5, p[1] * 1.4, 2) - .45))); A = []; n = 19
    for i in range(n):
        y = 1.15 + 5.5 * (i / (n - 1)) ** .95; a = i * 2.4 + .7 * rnd('a', i); L = lerp(1.55, .42, i / (n - 1)) * (.7 + .5 * rnd('l', i)); short = rnd('s', i) < .32; d = v3((cos(a), 0, sin(a))); o = v3(mid(y)); s = d[[2, 1, 0]] * [1, 0, -1] * (.3 * (rnd('k', i) - .5)); dr = lerp(.52, .05, i / n)
        A.append([y, [o, o + d * L * .30 + v3((0, .02, 0))], .036, .022, 3, True] if short else [y, [o, o + d * L * .55 + s * .4 + v3((0, -.02 - dr * .3, 0)), o + d * L + s + v3((0, -dr + .22 * rnd('u', i), 0))], .040 - .014 * i / n, .018, 3, False])
        if not short and i % 3 == 1: q = A[-1][1][1]; A.append([y, [q, q + d * L * .22 - s * 1.5 + d[[2, 1, 0]] * [1, 0, -1] * L * .26 + v3((0, -.12, 0))], .016, .004, 3, False])
    def snow():                                                         # what has stayed in the forks
        w = S_('snow', lambda p, n: '#eef3f8')
        for i in range(0, n, 3):
            p = A[i][1]; d = v3(p[1]) - v3(p[0]); d[1] = 0; d = unit(d); c = v3(p[0]) + d * (st.rad(p[0][1], 0) * .9) + v3((0, .028, 0)); s = v3((d[2], 0, -d[0])) * .05; e = c + d * .24 - v3((0, .03, 0)); t = c + d * .05 + v3((0, .075, 0)); flat([(c - s, e, t), (c + s, e, t), (c - s * .8 - d * .06, c + s * .8 - d * .06, t)], w, c - v3((0, .3, 0)))
    def lo():
        bole(st, [-.3, .6, 4], 4, m, tip=7.0)
        for y, p, a, b, k, e in A[::2]: arm([p[0], p[-1]], a * 1.3, b, m, 3)
    timber('deadpine', st, [-.3, .12, .7, 2.6, 4.8], 6, m, PALE(st), A, [.8, 3.6], tip=7.02, half=False, h=.44, foot=-.08, lo=lo, more=snow)
deadpine()


# ------------------------------------------------------------------ burnt trees. Where their twigs hang is printed for cold.js
COAL = lambda H: S_('bark', lambda p, n: mix('#0d0b0a', '#6b635b', .06 + .5 * clamp(p[1] / H) ** 1.5 + 1.5 * max(0, noise(p[0] * 9 + p[2] * 7, p[1] * 1.7, 8) - .46)))
def scorched(st): return S_('wood', lambda p, n: mix('#b27c48', '#2a180e', (np.linalg.norm(v3(p)[[0, 2]] - v3(st.mid(p[1]))[[0, 2]]) / st.rad(p[1], 0) - .25) * 1.15))
SPOTS = {}
def charpine():
    mid = lambda y: (.10 * sin(y * .32), y, .08 * sin(y * .41 + .7)); st = Stem(mid, lambda y, a: tab(y, [-.6, .8, 4, 8, 11], [.235, .20, .15, .09, .04]) * flare(y, a, .7, .7, 3), lob=.08, seed=7); m = COAL(11); A = []; n = 15; T_ = []
    for i in range(n):
        y = 2.1 + 8.4 * (i / (n - 1)) ** .92; a = i * 2.4 + .8 * rnd('ca', i); L = lerp(2.0, .6, i / (n - 1)) * (.66 + .44 * rnd('cl', i)); d = v3((sin(a), 0, cos(a))); o = v3(mid(y)); up = lerp(-.20, .12, i / n); w = i % 5
        if w in (1, 4): A.append([y, [o, o + d * L * .38 + v3((0, L * .1 * up, 0))], .050, .030, 3, True])
        elif w == 2 or i > 8: A.append([y, [o, o + d * L * .8 + v3((0, L * up, 0))], .042, .01, 3, False]); T_.append([a, y, L, up])
        else: A.append([y, [o, o + d * L * .5 + v3((0, L * up * .25, 0)), o + d * L + v3((0, L * (up + .05 + .14 * rnd('cu', i)), 0))], .050, .022, 3, False]); T_.append([a, y, L, up])
    timber('charpine', st, [-.6, .3, 4.2, 8.2], 5, m, scorched(st), A, [.85, 5.0], top=10.9, h=.55); SPOTS['charpine'] = T_
charpine()
def chartree():
    mid = lambda y: (.16 * sin(y * .55) + .10 * max(0, y - 5.6) ** 2, y, .14 * sin(y * .48 + 1.1) - .1 - .05 * max(0, y - 4.8) ** 2); st = Stem(mid, lambda y, a: tab(y, [-.6, .9, 3.2, 5.6, 9], [.31, .255, .20, .105, .03]) * flare(y, a, .75, .8, 3, 2), lob=.09, seed=9); m = COAL(9); A = []; T_ = []
    for i, (y, a, L, up) in enumerate(((2.7, .4, 2.7, .62), (3.5, 2.6, 2.5, .75), (4.3, 4.6, 2.3, .85), (5.3, 1.5, 1.9, .8), (6.1, 3.5, 1.6, .9), (7.0, 5.6, 1.2, .9))):
        d = v3((sin(a), 0, cos(a))); s = v3((cos(a), 0, -sin(a))); o = v3(mid(y)); k = .3 * (rnd('tk', i) - .5); p1 = o + d * L * .42 + s * L * k + v3((0, L * up * .30, 0)); p2 = o + d * L * .74 + s * L * k * .5 + v3((0, L * up * .78, 0)); p3 = o + d * L * .98 + s * L * k * 1.3 + v3((0, L * up * 1.28, 0)); r = .115 - .013 * i
        broken = i == 1; A.append([y, [o, p1, p2] if broken else [o, p1, p2, p3] if i < 3 else [o, p1, p3], r, .05 if broken else .02, 3, broken]); T_.append([p2, p3 - p1, L * .62])
        if i < 5: e = p1 + s * L * (.40 if i % 2 else -.40) + d * L * .18 + v3((0, L * .34, 0)); A.append([y, [p1, e], .036, .01, 3, False]); T_.append([p1 * .5 + e * .5, e - p1, L * .5])
    timber('chartree', st, [-.6, .2, 1.5, 3.6, 5.6, 7.1], 5, m, scorched(st), A, [.9, 3.15], tip=8.7, h=.6); SPOTS['chartree'] = T_
chartree()


# ------------------------------------------------------------------ rocks
def stone(seed, size, n, cuts, mat, rough=.2, sharp=32, up=.0, flat_=None):
    """a ball with dents from which whole slices have broken off, thinned to n triangles. Its points and faces come back"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: d = v.co.normalized(); q = .6 * noise3(d.x * 1.6 + 5, d.y * 1.6 + 5, d.z * 1.6 + 5, seed) + .4 * noise3(d.x * 4 + 9, d.y * 4 + 9, d.z * 4 + 9, seed + 7); v.co = d * (1 + rough * (q - .5) * 2)
    for i in range(cuts):
        y = 1 - 2 * (i + .5) / cuts; a = i * 2.4 + rnd(seed, i) * 1.2; w = math.sqrt(1 - y * y); no = Vector((cos(a) * w, sin(a) * w, y)); d = .70 + .22 * rnd(seed, i, 'd'); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * d, plane_no=no, clear_outer=True); e = [x for x in bm.edges if x.is_boundary]
        if e: bmesh.ops.holes_fill(bm, edges=e, sides=0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[2], v.co.z * size[1] + up))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); o = F._obj(bm, mat, (0, 0, 0), (0, 0, 0), sharp); t = len(o.data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n / t; apply(o); o['sharp'] = sharp; me = o.data; V = [(v.co.x, v.co.z, -v.co.y) for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; take(o, mat); return V, fs
def drape(V, fs, mat, spokes, rings, thick, steep=.42, c=(0, 0), seed=0, lip=.10):
    """snow on top of it: lies where the rock is not too steep, thick in the middle, round at its edge"""
    tree = BVHTree.FromPolygons([tuple(map(float, v)) for v in V], fs); hit = lambda x, z: tree.ray_cast(Vector((x, 9, z)), Vector((0, -1, 0))); R = []
    for i in range(spokes):
        a = i / spokes * TAU; r = .1
        while r < 3:
            p, n = hit(c[0] + cos(a) * r, c[1] + sin(a) * r)[:2]
            if p is None or n.y < steep: break
            r += .03
        R.append(r - .04)
    for _ in range(3): R = [min(R[i] * 1.04, (R[i - 1] + 2 * R[i] + R[(i + 1) % spokes]) / 4) for i in range(spokes)]
    R = [r * (.84 + .22 * noise(i * .8, 3, seed)) for i, r in enumerate(R)]
    def h(x, z):
        q = [hit(x + dx, z + dz)[0] for dx, dz in ((0, 0), (.12, 0), (-.12, 0), (0, .12), (0, -.12))]; q = [v.y for v in q if v is not None]; return (sum(q) / len(q) + max(q)) / 2 if q else None
    G_ = []; H0 = h(*c)
    for k in rings:
        for i in range(spokes):
            a = i / spokes * TAU; x, z = c[0] + cos(a) * R[i] * k, c[1] + sin(a) * R[i] * k; y = h(x, z); y = H0 if y is None else y; G_.append((x, y + thick * max(.0, 1 - k ** 3.2) ** .6 * (.8 + .5 * noise(x * 2 + 4, z * 2 + 4, seed)) + (lip if k == 1 else 0), z))
    low = []
    for i in range(spokes): a = i / spokes * TAU; x, z = c[0] + cos(a) * R[i] * .93, c[1] + sin(a) * R[i] * .93; y = h(x, z); low.append((x, (H0 if y is None else y) - .05, z))
    n = spokes; P = G_ + low + [(c[0], H0 + thick * 1.05, c[1])]; m = len(rings); fs2 = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m) for i in range(n)] + [[(m + 1) * n, (i + 1) % n, i] for i in range(n)]; mesh(P, fs2, mat, 75)
def drift(pts, mat):
    """snow the wind has laid against something: [(inner point, outer point), ...], each with a soft back"""
    P = []; n = len(pts)
    for a, b in pts: a, b = v3(a), v3(b); m = lerp(a, b, .45); m[1] = lerp(a[1], b[1], .30); P += [a, m, b]
    raw(P, [unit(v3((0, 1.2, 0)) + unit(v3(P[i // 3 * 3 + 2]) - v3(P[i // 3 * 3])) * .5)for i in range(3 * n)], [x for i in range(n - 1) for k in (0, 1) for x in (i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k, i * 3 + k + 4, i * 3 + k + 3)], mat)
SNOW = S_('snow', lambda p, n: mix('#c4d3e1', '#ffffff', .55 + .5 * n[1]))
GREY = S_('rock', lambda p, n: mix('#3f434c', '#9499a5', .28 + .35 * n[1] + .5 * (noise3(p[0] * 2, p[1] * 3, p[2] * 2, 5) - .4)))
def snowrock():
    with piece('snowrock'):
        V, fs = stone(23, (1.42, 1.02, 1.18), 150, 15, GREY, up=.18); drape(V, fs, SNOW, 15, (.52, .87, 1), .32, seed=3, lip=.12); tree = BVHTree.FromPolygons([tuple(map(float, v)) for v in V], fs); Q = []
        for i in range(8):                                               # the lee side
            a = .5 + i / 7 * 2.9; d = Vector((cos(a), 0, sin(a))); e = sin(i / 7 * PI); q = tree.ray_cast(d * 4 + Vector((0, -.06 + .34 * e, 0)), -d)[0]; r = Vector((q.x, 0, q.z)).length; Q.append(((d.x * (r - .06), -.06 + .34 * e, d.z * (r - .06)), (d.x * (r + .12 + .62 * e), -.30, d.z * (r + .12 + .62 * e))))
        drift(Q, SNOW)
    with piece('snowrock_lo'): V, fs = stone(23, (1.42, 1.02, 1.18), 26, 15, GREY, up=.18); drape(V, fs, SNOW, 7, (1,), .42, seed=3, steep=.3, lip=.20)
snowrock()


# ------------------------------------------------------------------ what is left of a house of cut stone, two walls of a corner
TONE = ['#8b8f97', '#7b8089', '#9a9ca1', '#6f747e', '#86827d']
def bricks():
    H, D, C_ = .36, .44, [(-1.5, 1.55), (-1.5, 1.46), (-1.5, 1.18), (-1.5, .50), (-1.5, .36), (-1.5, -.22), (-1.5, -.34), (-1.40, -.80)]; zc = -.42; E = [(-.2, 1.30), (-.2, 1.20), (-.2, .42)]
    M_ = [S_('rock', lambda p, n, c=c: shade(c, .86 + .3 * noise3(p[0] * 2.3, p[1] * 2, p[2] * 2, 6) + .1 * n[1])) for c in TONE]
    def course(i, a, b, side, over):                                     # over: how far the course above reaches
        n = max(1, round((b - a) / .84)); cut = [a] + [a + (b - a) * (j + (.5 if i % 2 and n > 1 else 0) + .12 * (rnd(i, j, side) - .5)) / n for j in range(1, n + (1 if i % 2 and n > 1 else 0)) if (j + .5 * (i % 2)) < n] + [b]; y0 = i * H - (.38 if not i else 0); y1 = (i + 1) * H - .012
        if i % 2 and n > 1: cut = sorted(set([a, a + (b - a) * .5 / n] + cut[1:]))
        for j in range(len(cut) - 1):
            p, q = cut[j] + .006, cut[j + 1] - .006; o = .018 * (rnd(i, j, side, 'o') - .5); m = M_[int(rnd(i, j, side, 'm') * 5) % 5]; open_ = q > over + .02; sk = 'b' + ('' if open_ else 't'); last = j == len(cut) - 2; t = .03 * (rnd(i, j, side, 't') - .5) * (3 if last and i > 1 else 1)
            if side: block((-1.5 + o, -1.5 + D + o), (y0, y1), (p, q), m, sk + 'k' + ('' if last else 'f'), t)
            else: block((p, q), (y0, y1), (zc - D / 2 + o, zc + D / 2 + o), m, sk + ('' if j == 0 else 'l') + ('' if last else 'r'), t)
        core = S_('snow', lambda p, n: '#c9d3dd')                         # in the joints
        flat([[(-1.5 + D / 2 + s * .19, y0, a + .02), (-1.5 + D / 2 + s * .19, y0, b - .03), (-1.5 + D / 2 + s * .19, y1 + .012, b - .03), (-1.5 + D / 2 + s * .19, y1 + .012, a + .02)] if side else [(a + .02, y0, zc + s * .19), (b - .03, y0, zc + s * .19), (b - .03, y1 + .012, zc + s * .19), (a + .02, y1 + .012, zc + s * .19)] for s in (-1, 1)], core, (-1.28, y0, .5) if side else (a + .1, y0, zc))
    def cap(a, b, y, side):                                              # snow on a step
        if b - a < .12: return
        h = .10 + .08 * min(1, b - a); P = [(a + .005, -D / 2 - .015, 0), (b + .02, -D / 2 - .015, 0), (b + .02, D / 2 + .015, 0), (a + .005, D / 2 + .015, 0), (a + .04, -.03, h), (b - .10, .05, h * .9)]
        P = [(-1.5 + D / 2 + z, y + k, x) if side else (x, y + k, zc + z) for x, z, k in P]; raw(P, [unit(v3(p) - v3((sum(q[0] for q in P) / 6, y - .12, sum(q[2] for q in P) / 6))) for p in P], [0, 1, 5, 0, 5, 4, 2, 3, 4, 2, 4, 5, 1, 2, 5, 3, 0, 4], SNOW)
    with piece('bricks'):
        for L, side in ((C_, 0), (E, 1)):
            for i, (a, b) in enumerate(L):
                over = L[i + 1][1] if i + 1 < len(L) else a; course(i, a, b, side, over)
                if b - over > .2: cap(over, b, (i + 1) * H - .012, side)
        block((.55, 1.20), (-.25, .20), (.30, .72), M_[1], 'b', .5); block((-.35, .2), (-.25, .10), (.55, .95), M_[3], 'b', -.7); cap(-5, -5, 0, 0)
        drift([((-1.07, .42, .95), (-.3, -.12, 1.5)), ((-1.07, .62, .30), (-.1, -.15, .9)), ((-1.0, .68, -.20), (.1, -.15, .55)), ((-.3, .46, -.20), (.5, -.18, .42)), ((.8, .28, -.20), (1.1, -.2, .35)), ((1.56, .05, -.20), (1.8, -.25, .1))], SNOW)
    with piece('bricks_lo'):
        m = M_[0]
        for a, b, y in ((-1.5, -.75, 2.88), (-.75, -.28, 2.50), (-.28, .44, 1.78), (.44, 1.18, 1.05), (1.18, 1.53, .70)): block((a, b), (-.3, y), (zc - D / 2, zc + D / 2), m, 'btl' if a > -1.4 else 'bt'); flat([[(a, y, zc - D / 2), (a, y, zc + D / 2), (b, y, zc + D / 2), (b, y, zc - D / 2)]], SNOW, (0, -9, 0))
        block((-1.5, -1.06), (-.3, .62), (-.2, 1.25), m, 'bkt'); flat([[(-1.5, .62, -.2), (-1.06, .62, -.2), (-1.06, .62, 1.25), (-1.5, .62, 1.25)]], SNOW, (0, -9, 0))
bricks()


# ------------------------------------------------------------------ along the road in the snow
RED, WHITE = S_('paint', lambda p, n: '#cf4229'), S_('paint', lambda p, n: '#e9e3d4')
def pole(ys, k, r=lambda y: .036 - .004 * y / 2.4, x=lambda y: .018 * sin(y * 1.1), low=None, high=None, first=0):
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        A = [j / k * TAU for j in range(k)]; P = [(x(y) + cos(t) * r(y), y, sin(t) * r(y)) for y in (a, b) for t in A]; raw(P, [(cos(t), 0, sin(t)) for _ in (0, 1) for t in A], [q for j in range(k) for q in (j, (j + 1) % k, k + (j + 1) % k, j, k + (j + 1) % k, k + j)], RED if (i + first) % 2 == 0 else WHITE)
def polecap(y, k, h=.05): flat([((cos(j / k * TAU) * .032 + .018 * sin(y * 1.1), y, sin(j / k * TAU) * .032), (cos((j + 1) / k * TAU) * .032 + .018 * sin(y * 1.1), y, sin((j + 1) / k * TAU) * .032), (.018 * sin(y * 1.1), y + h, 0)) for j in range(k)], RED, (0, 0, 0))
def splinter(y, s, seed):                                                # four long splinters of bright wood: s up or down
    w = S_('wood', lambda p, n: '#c9a06c'); x = .018 * sin(y * 1.1)
    for j in range(4): a = j * 1.57 + rnd(seed, j); arm([(x + cos(a) * .014, y - s * .01, sin(a) * .014), (x + cos(a) * .022, y + s * (.05 + .16 * rnd(seed, j, 1)), sin(a) * .022)], .017, .002, w, 3)
def lamp(y=2.20):                                                        # a tin with a reflector on both sides
    x = .018 * sin(y * 1.1); block((x - .055, x + .055), (y - .055, y + .055), (-.040, .040), S_('iron', lambda p, n: '#4b4a48'), '', 0)
    for s in (-1, 1): flat([[(x - .042, y - .042, s * .0415), (x + .042, y - .042, s * .0415), (x + .042, y + .042, s * .0415), (x - .042, y + .042, s * .0415)]], S_('glaze', lambda p, n: '#f0a52c'), (0, y, 0))
Y_ = [-.55, .42, .82, 1.22, 1.62, 2.02, 2.38]
with piece('stake'): pole(Y_, 6); polecap(2.38, 6); lamp()
with piece('stake_0'): pole([-.05, .42, .62], 6); splinter(.62, 1, 1)
with piece('stake_1'): pole([.62, .82, 1.22, 1.62, 2.02, 2.38], 6, first=1); polecap(2.38, 6); splinter(.62, -1, 2)
with piece('stake_2'): lamp()
with piece('stake_lo'): pole(Y_, 3, r=lambda y: .042)


WOOD = [S_('wood', lambda p, n, c=c: shade(c, .78 + .3 * clamp(p[1] / 1.4))) for c in ('#8f7357', '#a08467', '#7a6049', '#94806a')]
WIRE = S_('iron', lambda p, n: '#77736c'); TIMBER = S_('wood', lambda p, n: mix('#4e3d2f', '#846c55', p[1] / 1.6))
ROWS = (.36, .78, 1.20, 1.54); NS = 30
def slat(i):
    x = -2.05 + (i + .5) * 4.1 / NS + .012 * (rnd('x', i) - .5); w = .025; a = .05 * (rnd('a', i) - .5) * (2.6 if rnd('w', i) < .2 else 1); y0 = .10 + .09 * rnd('0', i); y1 = 1.70 + .10 * (rnd('1', i) - .5)
    if i in (11, 23): y1 = 1.28 - .3 * (i == 23)                           # two have broken off
    q = lambda u, y: (x + u + a * (y - .9), y, .018 * sin(i * 2.1 + y)); k = .010 * (1 if rnd('c', i) > .5 else -1); m = WOOD[int(rnd('m', i) * 4) % 4]; f = [q(-w, y0), q(w, y0 + k), q(w, y1 - k), q(-w, y1 + k)]
    flat([[(p[0], p[1], p[2] + .007) for p in f]], m, (x, 1, -9)); flat([[(p[0], p[1], p[2] - .007) for p in f]], m, (x, 1, 9))
GONE = (17,); LOOSE = (6, 14, 21)
def strand(x0, x1, curl=0):
    for j, y in enumerate(ROWS):
        P = [(x0, y, .016), (x1, y, .016)]
        if curl: P = [(x0 + .18, y - .10 * (j % 2), .16)] + P + [(x1 - .05, y + .08, .20)]
        arm(P, .0055, .0055, WIRE, 3, True)
def post_(x): block((x - .045, x + .045), (-.40, 1.78), (-.115, -.025), TIMBER, 'b'); arm([(x + .02, -.15, -.82), (x + .02, 1.30, -.09)], .046, .046, TIMBER, 4, True)
SIDE = ((-9, 10), (10, 20), (20, 99))
def fence():
    ok = lambda i: i not in GONE
    with piece('fence'):
        [slat(i) for i in range(NS) if ok(i)]; strand(-2.05, 2.05); [post_(x) for x in (-1.025, 1.025)]
        drift([((x, y, .05), (x, -.26, z)) for x, y, z in ((-1.95, -.16, .3), (-1.1, .15, .75), (-.1, .22, 1.0), (.9, .13, .7), (1.9, -.16, .3))], SNOW)
    for j, (a, b) in enumerate(SIDE):
        with piece(f'fence_{j}'): I_ = [i for i in range(NS) if a <= i < b and ok(i) and i not in LOOSE]; [slat(i) for i in I_]; strand(-2.05 + max(a, 0) * 4.1 / NS + .02, -2.05 + min(b, NS) * 4.1 / NS - .02, 1)
    for j, x in enumerate((-1.025, 1.025)):
        with piece(f'fence_{3 + j}'): post_(x)
    with piece('fence_5'):
        for i in LOOSE: slat(i)
    with piece('fence_lo'):
        for i in range(8): x = -2.05 + (i + .5) * .5125; flat([[(x - .10, .14, s * .005), (x + .10, .14, s * .005), (x + .10, 1.69, s * .005), (x - .10, 1.69, s * .005)] for s in (1,)], WOOD[i % 4], (x, 1, -9)); flat([[(x - .10, .14, -.005), (x + .10, .14, -.005), (x + .10, 1.69, -.005), (x - .10, 1.69, -.005)]], WOOD[i % 4], (x, 1, 9))
        for x in (-1.025, 1.025): block((x - .05, x + .05), (-.3, 1.78), (-.115, -.025), TIMBER, 'bt')
fence()


# ------------------------------------------------------------------ the guard rail. -x is the side of the road
W_ = [(-.157, .019), (-.151, .003), (-.117, .066), (-.099, .080), (-.075, .080), (-.057, .066), (-.021, .006)]; W_ = W_ + [(-y, d) for y, d in W_[::-1]]
ZINC = S_('iron', lambda p, n: mix('#8f9088', '#c3c3ba', .5 + .5 * n[1] - .25 * (abs(p[1] - .60) < .03)))
def wave(prof, z0, z1, mat, t=.0035):
    """a little askew: the beginning of one sheet lies in front of the end of the one before it, so that no two faces share a plane"""
    n = len(prof); f = lambda y, d, z: (-.008 - d - .0035 * (1 - (z - z0) / (z1 - z0) * 2), .60 + y, z); T_ = [unit(v3((prof[min(i + 1, n - 1)][1] - prof[max(i - 1, 0)][1], 0, 0)) * -1 + v3((0, prof[min(i + 1, n - 1)][0] - prof[max(i - 1, 0)][0], 0))) for i in range(n)]
    for s in (1, -1):
        P, N = [], []
        for (y, d), q in zip(prof, T_):
            o = v3((-q[1], q[0], 0)) * s
            for z in (z0, z1): P.append(v3(f(y, d, z)) + o * t / 2); N.append(o)
        raw(P, N, [x for i in range(n - 1) for x in (2 * i, 2 * i + 1, 2 * i + 3, 2 * i, 2 * i + 3, 2 * i + 2)], mat)
def nut(p, r, mat, h=.012): p = v3(p); c = [p + v3((0, cos(a), sin(a))) * r for a in (.5, 2.07, 3.64, 5.21)]; flat([(c[i], c[(i + 1) % 4], p - v3((h, 0, 0))) for i in range(4)], mat, p + v3((.05, 0, 0)))
def rail():
    P_ = S_('iron', lambda p, n: mix('#6e6258', '#a5a39a', clamp(p[1] / .5 + .1))); B_ = S_('wood', lambda p, n: '#7d6751'); N_ = S_('iron', lambda p, n: '#85817a')
    with piece('rail'):
        wave(W_, -2.01, 2.13, ZINC)
        for z in (-1, 1):
            # a rolled post, open to one side, and the block of wood that keeps the sheet away from it
            out = [(.118, z + .05), (.118, z - .05), (.198, z - .05), (.198, z + .05)]; I2 = [(.124, z + .05), (.124, z - .044), (.192, z - .044), (.192, z + .05)]
            flat([[(x, y, q) for (x, q), y in ((a, -.45), (b, -.45), (b, .80), (a, .80))] for a, b in zip(out, out[1:])], P_, (.158, .2, z + .01)); flat([[(x, y, q) for (x, q), y in ((a, -.45), (b, -.45), (b, .80), (a, .80))] for a, b in zip(I2, I2[1:])], P_, (.158 * 2 - .158, .2, z + 9) if 0 else None) if 0 else None
            for a, b in zip(I2, I2[1:]): c = v3((.158, .2, z + .02)); m = (v3((a[0], .2, a[1])) + v3((b[0], .2, b[1]))) / 2; flat([[(a[0], -.1, a[1]), (b[0], -.1, b[1]), (b[0], .80, b[1]), (a[0], .80, a[1])]], P_, m * 2 - c)
            block((-.012, .116), (.45, .75), (z - .062, z + .062), B_, 'r'); nut((-.018, .60, z), .020, N_, .016)
        for z in (-1.95, -1.76):
            for y, d in ((-.135, .038), (-.034, .030), (.034, .030), (.135, .038)): nut((-.014 - d, .60 + y, z), .013, N_, .013)
        # the reflector: a folded tin in the trough, amber to whoever comes
        for s in (-1, 1): flat([[(-.020, .565, s * .006), (-.092, .570, s * .006), (-.092, .630, s * .006), (-.020, .635, s * .006)]], S_('glaze', lambda p, n: '#e8912c'), (-.05, .6, -s * 9)) if 0 else flat([[(-.016, .568, s * .05), (-.090, .572, s * .012), (-.090, .628, s * .012), (-.016, .632, s * .05)]], S_('glaze', lambda p, n: '#ea8f2a'), (-.03, .6, 0))
        flat([[(-.090, .572, -.012), (-.090, .572, .012), (-.090, .628, .012), (-.090, .628, -.012)], [(-.016, .632, -.05), (-.016, .632, .05), (-.090, .628, .012), (-.090, .628, -.012)]], N_, (-.03, .6, 0))
    with piece('rail_lo'):
        wave([(-.155, .005), (-.088, .080), (0, .006), (.088, .080), (.155, .005)], -2.01, 2.10, ZINC)
        for z in (-1, 1): block((-.01, .19), (-.40, .78), (z - .05, z + .05), P_, 'bl')
rail()


# ------------------------------------------------------------------ burnt wood on the ground
CHAR = S_('bark', lambda p, n: mix('#14110f', '#85807a', .10 + .55 * max(0, n[1]) * clamp(2.2 * noise(p[0] * 2.1, p[2] * 4, 11) - .45) + .12 * noise(p[0] * 7, p[1] * 7 + p[2] * 5, 3)))
def charlog():
    mid = lambda s: (s, .17 + .05 * cos(s * .9) - .02 * s, .14 * cos(s * .62) - .06); st = Stem(mid, lambda s, a: tab(s, [-2.4, -1.9, -.5, 1, 2.4], [.30, .27, .245, .21, .16]), up=(1, 0, 0), lob=.10, seed=3); core = S_('wood', lambda p, n: mix('#6e4a2c', '#1a120d', (math.hypot(p[1] - mid(p[0])[1], p[2] - mid(p[0])[2]) / .24 - .30) * 1.5))
    with piece('charlog'):
        bole(st, [-2.05, -1.2, -.2, .9, 1.85], 7, CHAR, low=jag(7, -2.28, .42, 'l1'), high=jag(7, 2.20, .36, 'l2'), inner=core)
        for s, a, L, r, e in ((-1.15, .95, .55, .075, True), (-.15, 2.3, .42, .055, True), (.75, .55, .80, .060, False), (1.45, 2.0, .36, .045, True)):
            o = v3(mid(s)); d = v3((.45, sin(a), cos(a) * (1 if s < 1 else -1))); d = unit(d); arm([o + d * .12, o + d * (.2 + L * .5) + v3((0, .02, 0)), o + d * (.2 + L) + v3((.06, .07, 0))] if not e else [o + d * .12, o + d * (.2 + L)], r, r * .5, CHAR, 4, e)
    with piece('charlog_lo'): bole(st, [-2.3, -.2, 2.3], 4, CHAR); flat([[st.at(s, i / 4 * TAU) for i in range(4)] for s in (-2.3,)], core, (0, .2, 0)); flat([[st.at(s, i / 4 * TAU) for i in range(4)] for s in (2.3,)], core, (0, .2, 0)); o = v3(mid(.75)); arm([o, o + v3((.45, .50, .62))], .06, .02, CHAR, 3)
charlog()
def smokestump():
    k = 9; rad = lambda y, a: tab(y, [-.2, .1, .35, .7], [.47, .40, .345, .32]) * (1 + .22 * max(0., 1 - max(0, y) / .35) * cos(a * 5 + .6)); st = Stem(lambda y: (.02 * y, y, .03 * y), rad, lob=.07, seed=6); top = [.50 + .30 * rnd('st', i) * (1 if i % 2 else .5) - .22 * max(0, cos(i / k * TAU - .9)) for i in range(k)]
    A = [i / k * TAU for i in range(k)]; glow = S_('plain', lambda p, n: mix('#ff6a1c', '#3a120a', (math.hypot(p[0], p[2]) - .02) * 5)); wall = S_('bark', lambda p, n: mix('#7a2409', '#0f0c0b', (p[1] - .30) * 3.6))
    with piece('smokestump'):
        bole(st, [-.2, .08, .32], k, CHAR); P = [st.at(.32, a) for a in A] + [st.at(h, a) for h, a in zip(top, A)]; raw(P, [st.out(a) for a in A] * 2, [x for j in range(k) for x in (j, (j + 1) % k, k + (j + 1) % k, j, k + (j + 1) % k, k + j)], CHAR)
        # hollow: the rim has burnt thin, embers at the bottom
        rim = [st.at(h, a) for h, a in zip(top, A)]; inn = [st.at(h - .015, a, .78) for h, a in zip(top, A)]; bot = [st.at(.30, a, .62) for a in A]; c = v3(st.mid(.27)); E = S_('bark', lambda p, n: '#4a443f')
        flat([[rim[j], rim[(j + 1) % k], inn[(j + 1) % k], inn[j]] for j in range(k)], E, (0, -3, 0)); raw(inn + bot, [-st.out(a) for a in A] * 2, [x for j in range(k) for x in (j, (j + 1) % k, k + (j + 1) % k, j, k + (j + 1) % k, k + j)], wall); flat([(bot[j], bot[(j + 1) % k], c) for j in range(k)], glow, (0, -3, 0))
        for i in range(5):
            a = (i * TAU - .6) / 5; d = v3((cos(a), 0, -sin(a))) if 0 else st.out(a); s = v3((-d[2], 0, d[0])) * .16 * (rnd('r', i) - .5) * 2; L = .85 + .3 * rnd('rl', i); arm([d * .26 + v3((0, .17, 0)), d * L * .62 + s * .6 + v3((0, .045, 0)), d * L + s * 1.6 + v3((0, -.13, 0))], .125, .05, CHAR, 4)
    with piece('smokestump_lo'):
        bole(st, [-.2, .30, .58], 5, CHAR); flat([[st.at(.56, i / 5 * TAU) for i in range(5)]], glow, (0, -3, 0)); [arm([st.out(a) * .2 + v3((0, .15, 0)), st.out(a) * 1.0 + v3((0, -.08, 0))], .13, .05, CHAR, 3) for a in (.1, 2.5, 3.9)]
smokestump()
def ashheap():
    ash = S_('concrete', lambda p, n: mix('#4d463f', '#a9a49d', -.10 + clamp(p[1] * 7) * .6 + .7 * noise(p[0] * 3.1 + 4, p[2] * 3.1 + 4, 2) * clamp(p[1] * 20 + .2))); k = 11; co = S_('bark', lambda p, n: mix('#0f0d0c', '#3a3531', n[1]))
    R = lambda a: 1 + .15 * sin(a * 2 + .7) + .10 * sin(a * 3 + 2) + .06 * sin(a * 5); Y = ((.34, .215), (.70, .12), (1.0, -.07))
    with piece('ashheap'):
        P = [(.06, .20, -.04)] + [(cos(j / k * TAU) * R(j / k * TAU) * r * 1.08, y * (.75 + .5 * noise(j * .9, r * 3, 4)) if y > 0 else y, sin(j / k * TAU) * R(j / k * TAU) * r * .95) for r, y in Y for j in range(k)]
        mesh(P, [[0, 1 + (j + 1) % k, 1 + j] for j in range(k)] + [[1 + i * k + j, 1 + i * k + (j + 1) % k, 1 + (i + 1) * k + (j + 1) % k, 1 + (i + 1) * k + j] for i in range(2) for j in range(k)], ash, 80)
        for x, z, a, L, r, up in ((.1, .1, .5, .75, .045, .10), (-.35, -.2, 2.4, .6, .038, .16), (.5, -.25, 4.1, .55, .05, .04)): d = v3((cos(a), 0, sin(a))); o = v3((x, .11, z)); arm([o - d * L * .5 - v3((0, .05, 0)), o + d * L * .5 + v3((0, up, 0))], r, r * .7, co, 4, True)
    with piece('ashheap_lo'): mesh([(.05, .20, 0)] + [(cos(j / 7 * TAU) * R(j / 7 * TAU) * 1.05, -.07, sin(j / 7 * TAU) * R(j / 7 * TAU) * .92) for j in range(7)], [[0, 1 + (j + 1) % 7, 1 + j] for j in range(7)], ash, 80)
ashheap()

for n, l in SPOTS.items(): print('SPOTS', n, json.dumps([[[round(float(v), 2) for v in q] if hasattr(q, '__len__') else round(float(q), 2) for q in t] for t in l], separators=(',', ':')))
for k, l in BINS.items(): P = np.concatenate([x[0] for x in l]); assert (P.max(0) - P.min(0)).max() < 9.8, k
K.ANCHOR.clear(); K.ANCHOR['radio'] = 0; write('wildcold')                # all of it was made on the way here, so this stands for run()
