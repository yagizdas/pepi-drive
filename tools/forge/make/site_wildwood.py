"""What grows and lies in the forest and the marsh: trunks with their limbs, a drowned tree, a mossy log and rock, mushrooms, water lilies, a bend of pipe (src/art/wild/wood.js puts them up and hangs the leaves on)

Every part stands with its origin on the ground. The live trees are half as big here, a file holds no more than 9.8 m: the game draws them at 2. The name after the surface is what it is made of (AS in src/art/cladding.js).
<name>: the whole thing. <name>_a, _b, _c: stump, log and top, what is left when a car has been through. <name>_lo: from far away
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
from mathutils import noise as mn
SC = [1.]
rnd = lambda *k: random.Random(str(k)).random()
def lin(c): return np.array(F.lin(c))
def mix(a, b, k): k = clamp(k); return lin(a) * (1 - k) + lin(b) * k
def unit3(v): return unit(v3(v))


def put(V, Fs, col, kind, sharp=180):
    """points, faces (seen from the side they turn against the clock), colour of every point (linear): faces that meet at less than `sharp` degrees run into each other"""
    V = np.array(V, float); T = [(f[0], f[i], f[i + 1]) for f in Fs for i in range(1, len(f) - 1)]; T = [t for t in T if np.linalg.norm(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])) > 1e-9]
    N = [np.cross(V[b] - V[a], V[c] - V[a]) for a, b, c in T]; at_ = {}; key = [tuple(np.round(v * 2000).astype(int)) for v in V]; lim = math.cos(math.radians(sharp)) - 1e-6
    for i, t in enumerate(T):
        for j in t: at_.setdefault(key[j], []).append(i)
    U = [unit(n) for n in N]; P, Q, C = [], [], []; col = [col] * len(V) if isinstance(col, str) else col
    for i, t in enumerate(T):
        for j in t: n = sum((N[f] for f in at_[key[j]] if U[f].dot(U[i]) >= lim), v3((0, 0, 0))); P.append(V[j] * SC[0]); Q.append(unit(n) if np.linalg.norm(n) > 1e-12 else U[i]); C.append(lin(col[j]) if isinstance(col[j], str) else col[j])
    K._bin('plain', kind).append((np.array(P), np.array(Q), np.array(C), None, np.arange(len(P)).reshape(-1, 3)))


def frames(P):
    n = len(P); t = [unit((P[min(i + 1, n - 1)] - P[i]) + (P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < .9 else (1, 0, 0))); o = []
    for i in range(n): u = unit(u - t[i] * u.dot(t[i])); o.append((t[i], u, np.cross(u, t[i])))
    return o
def tube(P, R, n, col, kind='bark', lobe=None, seed=0, a=None, b=None, sharp=180, stripe=.35):
    """a trunk or a limb through the points P, R thick, n sides; a radius of 0 at its end is a tip. lobe(i, j): how much thicker at ring i, side j. a, b: how its ends are broken: length of the splinters"""
    P = [v3(p) for p in P]; f = frames(P); V, C, Fs = [], [], []; tip = R[-1] == 0; m = len(P) - tip
    for i in range(m):
        for j in range(n):
            w = j / n * TAU + .3 * rnd(seed, 'turn'); k = (lobe(i, j) if lobe else 1) * (.92 + .16 * rnd(seed, i, j)); d = f[i][1] * cos(w) + f[i][2] * sin(w); q = P[i] + d * R[i] * k
            if i == 0 and a: q = q - f[i][0] * a * (rnd(seed, 'a', j) ** 1.5 if j % 2 else rnd(seed, 'a', j) * .25)
            if i == m - 1 and b: q = q + f[i][0] * b * (rnd(seed, 'b', j) ** .7 if j % 2 else rnd(seed, 'b', j) * .25)
            V.append(q); C.append(col(q) * (1 - stripe / 2 + stripe * rnd(seed, 'c', j, i // 2)) * (.82 if k < .95 else 1))
    for i in range(m - 1): Fs += [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for j in range(n)]
    if tip: V.append(P[-1]); C.append(col(P[-1])); Fs += [[(m - 1) * n + j, len(V) - 1, (m - 1) * n + (j + 1) % n] for j in range(n)]
    put(V, Fs, C, kind, sharp)
    for e, l, s in ((0, a, -1), (m - 1, b, 1)):                          # pale wood where it broke
        if l: r = V[e * n:e * n + n]; c = P[e] - f[e][0] * s * l * .15; W = r + [c]; k = [mix('#b08a55', '#d9b985', rnd(seed, 'w', j)) for j in range(n)] + [mix('#8a6238', '#a87c48', .5)]; put(W, [[j, n, (j + 1) % n][::s] if s < 0 else [j, n, (j + 1) % n] for j in range(n)], k, 'wood', 25)
def cut(P, R, y0, y1):
    """the part of a trunk between two heights"""
    P = [v3(p) for p in P]; o = []
    def at_(y):
        for i in range(len(P) - 1):
            if P[i][1] <= y <= P[i + 1][1]: t = (y - P[i][1]) / (P[i + 1][1] - P[i][1]); return P[i] * (1 - t) + P[i + 1] * t, lerp(R[i], R[i + 1], t)
    if y0 > P[0][1]: o.append(at_(y0))
    o += [(p, r) for p, r in zip(P, R) if y0 < p[1] < y1 or p[1] == P[0][1] == y0 or p[1] <= y0 == -9]
    if y1 < P[-1][1]: o.append(at_(y1))
    elif (len(o) == 0 or o[-1][0][1] < P[-1][1]): o.append((P[-1], R[-1]))
    return [q[0] for q in o], [q[1] for q in o]


def tree(name, P, R, n, lobes, limbs, col, lcol, y1, y2, seed, jag=.3, more=None):
    """limbs: [(points, radii, sides), ...]. Writes the whole and its three pieces"""
    lobe = lambda P0: lambda i, j: 1 + lobes(P0[i][1]) * ((1 if j % 2 else -.62) + .5 * (rnd(seed, 'l', j) - .5))
    with piece(name):
        tube(P, R, n, col, lobe=lobe(P), seed=seed)
        for i, (p, r, k) in enumerate(limbs): tube(p, r, k, lcol, seed=seed * 10 + i)
        if more: more(-9, 99)
    for s, lo, hi, a, b in (('_a', -9, y1, None, jag), ('_b', y1, y2, jag, jag * .8), ('_c', y2, 99, jag * .6, None)):
        with piece(name + s):
            p, r = cut(P, R, lo, hi); tube(p, r, n + 2, col, lobe=lobe(p), seed=seed, a=a, b=b)
            if more: more(lo, hi)
            for i, (q, t, k) in enumerate(limbs):
                if lo <= q[0][1] < hi: tube(q, t, k, lcol, seed=seed * 10 + i)


# ------------------------------------------------------------------ the live trees
def trees():
    SC[0] = .5; grow = lambda lo, hi, h, g=None: lambda p: mix(lo, hi, p[1] / h) * (1 - .25 * clamp(.5 - p[1])) + (mix('#000000', g, clamp(1.1 - p[1] * .5) * .5) if g else 0)
    g_ = grow('#3d3023', '#6b5239', 6, '#343d18'); c = lambda p: g_(p) * (1 - .72 * smooth(2., 4.2, p[1]))
    P = [(0, -.6, 0), (0, 0, 0), (.02, .6, .01), (.09, 4.2, .04), (0, 13.05, 0)]; tree('spruce', P, [.62, .44, .255, .19, 0], 6, lambda y: .42 * smooth(.7, 0, y), [], c, c, .8, 4.6, 3)
    c = grow('#40352a', '#857358', 5, '#3d481c'); d = lambda p: mix('#5f4f3c', '#75624a', rnd(round(p[1], 1)))
    P = [(0, -.5, 0), (0, 0, 0), (.05, .75, .02), (.20, 2.3, .07), (.08, 4.0, -.04), (-.12, 6.4, .10), (.10, 9.2, 0)]
    L = [([(.14, 3.2, .02), (1.35, 4.9, .55), (2.5, 7.0, 1.1)], [.20, .12, 0], 3), ([(.12, 3.5, 0), (-1.05, 5.1, .75), (-2.1, 7.3, 1.6)], [.19, .11, 0], 3), ([(.08, 4.1, 0), (.35, 6.0, -1.0), (.55, 8.4, -1.9)], [.16, .10, 0], 3), ([(.19, 2.45, .05), (-1.1, 3.35, -1.0), (-2.8, 4.7, -2.1)], [.15, .10, 0], 3), ([(.18, 2.75, .05), (1.5, 3.7, -.95), (3.0, 5.3, -1.8)], [.16, .10, 0], 3), ([(.05, 4.5, 0), (.3, 5.2, 1.5), (.4, 6.3, 2.9)], [.12, .08, 0], 3)]
    tree('oak', P, [.70, .54, .375, .315, .25, .15, 0], 6, lambda y: .40 * smooth(1.1, 0, y) + .08, L, c, d, .9, 2.4, 11)
    c = lambda p: mix('#8d8a7e', '#dedbd0', .25 + p[1] * .6) * (mix('#3a352f', '#ffffff', clamp(p[1] * 1.6 + .25))); d = lambda p: mix('#55504a', '#8d877c', rnd(round(p[1], 1)))
    P = [(0, -.5, 0), (0, 0, 0), (.09, 1.1, .03), (.02, 3.4, .13), (.30, 6.3, .02), (.18, 10.7, .10)]; R = [.26, .205, .150, .128, .088, 0]
    L = [([(.03, 3.5, .12), (.75, 4.6, .5), (1.45, 5.0, 1.0)], [.055, .03, 0], 3), ([(.07, 4.2, .1), (-.75, 5.5, -.1), (-1.55, 6.0, -.3)], [.055, .03, 0], 3), ([(.18, 5.2, .06), (.6, 6.5, -.8), (.8, 7.0, -1.5)], [.05, .03, 0], 3), ([(.27, 6.1, .02), (-.5, 7.9, .9)], [.045, 0], 3), ([(.28, 6.9, .02), (1.3, 8.6, .1)], [.04, 0], 3)]
    def eyes(lo, hi):                                                    # dark scars, as if the trunk looked back
        for i in range(13):
            y = .35 + 5.6 * (i / 12) ** 1.15
            if not lo + .05 <= y < hi - .15: continue
            p, r = cut(P, R, y, 99); a = i * 2.4 + rnd('e', i); d_ = v3((cos(a), 0, sin(a))); t = v3((-sin(a), 0, cos(a))); w = r[0] * (.75 + .5 * rnd('w', i)); h = .016 + .05 * rnd('h', i) ** 2; m = p[0] + d_ * (r[0] * 1.03 + .012); put([m - t * w - d_ * w * .45, m - (0, h, 0), m + t * w - d_ * w * .45, m + (0, h * 1.6, 0)], [[1, 0, 3, 2]], '#26221e', 'bark', 1)
    tree('birch', P, R, 5, lambda y: .25 * smooth(.5, -.2, y), L, c, d, .75, 3.9, 13, .22, eyes)
    c = grow('#35322a', '#8f8870', 6, '#3a4420'); d = lambda p: mix('#3a3626', '#5f5a45', rnd(round(p[1], 1)))
    P = [(0, -1, 0), (0, -.1, 0), (.05, 1.0, .02), (.20, 2.7, .10), (-.05, 5.2, 0), (.22, 7.7, .10)]; L = []
    for i in range(7): a = i * 2.4 + .4; y = 3.7 + i * .56; l = 2.75 - .17 * i; x0, z0 = lerp(.1, .15, i / 7), .05; L.append(([(x0, y, z0), (x0 + sin(a) * l * .5, y + .75, z0 + cos(a) * l * .5), (x0 + sin(a) * l, y + .95, z0 + cos(a) * l)], [.115 - .008 * i, .065, 0], 3))
    def knees(lo, hi):                                                   # cypresses breathe through them
        if lo < 0:
            for i, (x, z, h) in enumerate(((1.35, .35, .62), (-.9, 1.05, .45), (.2, -1.45, .78))): tube([(x, -.9, z), (x * .97, h, z * .97)], [.24, 0], 4, c, seed=90 + i)
    tree('mosstree', P, [1.05, .82, .50, .34, .235, .10], 7, lambda y: .38 * smooth(1.9, .2, y), L, c, d, 1.35, 4.5, 31, .4, knees); SC[0] = 1.
def sapling():
    with piece('sapling'): tube([(0, -.15, 0), (.06, .8, .02), (0, 1.75, .05)], [.032, .020, 0], 3, lambda p: mix('#3a2f22', '#6a5a42', p[1]))


# ------------------------------------------------------------------ a tree that has stood in the water for years
def drowned():
    c = lambda p: mix('#2b281b', '#a89f88', smooth(.1, 2.2, p[1]) * .7 + p[1] * .04) + mix('#000000', '#4a5424', smooth(1.5, .7, p[1]) * smooth(.15, .6, p[1])) * .8
    P = [(0, -.5, 0), (0, 0, 0), (.07, .8, .04), (.33, 2.5, .12), (.46, 4.5, -.10), (.92, 6.5, .05), (1.06, 7.2, .1)]; R = [.60, .45, .315, .255, .195, .125, .085]; n = 7; lobe = lambda P0: lambda i, j: 1 + .36 * smooth(.9, 0, P0[i][1]) * ((1 if j % 2 else -.6) + .4 * rnd('d', j)) + .07 * (rnd('dd', i, j) - .5); A = []
    for i, (y, a, up, l, r) in enumerate(((2.35, .5, .55, 1.75, .115), (3.15, 3.5, .30, 1.9, .125), (3.95, 5.4, .75, 1.45, .10), (4.7, 1.9, .50, 1.5, .095), (5.45, 4.1, .8, 1.1, .075), (6.0, .2, .6, .95, .06))):
        b = cut(P, R, y, 99)[0][0]; d = v3((cos(a), 0, sin(a))); s = v3((-sin(a), 0, cos(a))); k = .5 * (rnd('k', i) - .5); q = [b, b + d * l * .38 + (0, l * up * .30, 0) + s * k * .3, b + d * l * .68 + (0, l * up * .85, 0) - s * k, b + d * l + (0, l * up * .80, 0) + s * k * .6]; A.append((q, [r, r * .72, r * .45, 0], [(q[1], unit(d * .5 + s * (.9 if i % 2 else -.9) + (0, .7, 0)), l * .42, r * .36), (q[2], unit(d * .6 - s * (.7 if i % 2 else -.7) + (0, .9, 0)), l * .33, r * .30)]))
    def arms(lo, hi, sides=4):
        for i, (q, r, tw) in enumerate(A):
            if lo <= q[0][1] < hi:
                tube(q, r, sides, c, seed=70 + i)
                for j, (o, d, l, rr) in enumerate(tw): tube([o, o + d * l], [rr, 0], 3, c, seed=170 + i * 2 + j)
    def roots():
        for i, a in enumerate((.3, 1.7, 3.1, 4.6)): l = .95 + .4 * rnd('r', i); d = v3((cos(a), 0, sin(a))); tube([d * .22 + (0, .35, 0), d * .62 + (0, .10, 0), d * l + (0, -.45, 0)], [.15, .11, 0], 4, c, seed=50 + i)
    with piece('drowned'): tube(P, R, n, c, lobe=lobe(P), seed=27, b=.5); arms(-9, 99); roots()
    for s, lo, hi, a, b in (('_a', -9, .95, None, .35), ('_b', .95, 4.2, .35, .3), ('_c', 4.2, 99, .25, .5)):
        with piece('drowned' + s):
            p, r = cut(P, R, lo, hi); tube(p, r, 9, c, lobe=lobe(p), seed=27, a=a, b=b); arms(lo, hi)
            if lo < 0: roots()
    with piece('drowned_lo'):
        tube([P[0], P[2], P[4], P[6]], [.5, .33, .2, .04], 4, c, seed=27)
        for i, (q, r, tw) in enumerate(A[:5]): tube([q[0], (q[1] + q[2]) / 2 + (0, .06, 0), q[3]], [r[0], r[1] * .8, 0], 2 if 0 else 3, c, seed=70 + i) if i < 2 else tube([q[0], q[3]], [r[0], 0], 3, c, seed=70 + i)


# ------------------------------------------------------------------ rock: weathered along its joints, rounded where the water ran
def boulder(size, mid, seed, tris, planes, rough=.10, turn_=0., wash=('#4c4e40', '#96967f')):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); r = random.Random(seed); N = [(unit3(p[:3]), p[3]) for p in planes]; o = Vector((seed * 3.1, seed * 1.7, 5.))
    for v in bm.verts:
        d = v3(v.co); k = 1.
        for n, h in N:                                                   # a joint split it here; edges were rounded since
            q = d.dot(n)
            if q > .05: e = h / q; k = -math.log(math.exp(-k * 22) + math.exp(-e * 22)) / 22
        x = Vector(d * k); w = mn.fractal(x * 1.5 + o, 1., 2.1, 4); f = mn.noise(x * 2.1 + o * 2); crack = max(0., 1 - abs(f) / .055); bed = mn.noise(Vector((x.x * .6, x.y * 5.5, x.z * .6)) + o)
        k *= 1 + rough * w - .085 * crack + rough * .45 * bed; v.co = Vector(d * k)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / len(me.polygons) * 1.0); m.use_collapse_triangulate = True; apply(ob); me = ob.data
    V = [v3(v.co) for v in me.vertices]; c, s = cos(turn_), sin(turn_); W = [v3((p[0] * size[0] * c + p[2] * size[2] * s, p[1] * size[1], p[2] * size[2] * c - p[0] * size[0] * s)) + v3(mid) for p in V]
    C = [mix(wash[0], wash[1], .30 + p[1] * .38 + .5 * mn.noise(Vector(p * 2.3) + o)) * (.8 + .35 * clamp(np.linalg.norm(p))) for p in V]; put(W, [list(f.vertices) for f in me.polygons], C, 'rock', 33); bpy.data.objects.remove(ob)
def mossrock():
    A = [(.15, 1, .1, .80), (.9, .35, .2, .84), (-.75, .5, .45, .78), (-.3, .25, -.9, .76), (.5, .1, .85, .86), (.55, .75, -.5, .88), (-.9, -.1, -.2, .9)]; B = [(0, 1, .2, .7), (.8, .3, -.5, .78), (-.6, .4, .6, .8)]
    for s, a, b in (('', 210, 52), ('_lo', 30, 10)):
        with piece('mossrock' + s): boulder((1.10, .92, .98), (-.08, .04, .04), 17, a, A, .12); boulder((.42, .36, .36), (.90, .04, -.52), 48, b, B, .12, .7)


# ------------------------------------------------------------------ a log that the moss has found
def mosslog():
    bark = lambda p: mix('#54442f', '#a89070', p[1] * 1.5 + .1 * sin(p[0] * 5)); X = [-2.6, -2.05, -1.1, -.1, .9, 1.9, 2.68]; axis = lambda x: v3((x, .25 + .06 * cos(x * .9) - .02 * x, .10 * sin(x * .8 + .6))); rad = lambda x: lerp(.37, .27, (x + 2.6) / 5.3) * (1 + .05 * sin(x * 4)); n = 8
    def shell(i, a, off=0.): x = X[i]; r = rad(x) * (1 + .11 * (rnd('log', i, round(a * 4)) - .5)) + off; return axis(x) + v3((0, sin(a) * r * .95, cos(a) * r))
    V = [shell(i, j / n * TAU) for i in range(7) for j in range(n)]
    for j in range(n): V[j] = V[j] - (.34 * (rnd('e', j) ** 1.3 if j % 2 else .1), 0, 0)
    C = [bark(p) * (.72 + .5 * rnd('c', i % n)) for i, p in enumerate(V)]
    with piece('mosslog'):
        put(V, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(6) for j in range(n)], C, 'bark')
        c = axis(-2.6) + (.05, 0, 0); put(V[:n] + [c], [[j, n, (j + 1) % n] for j in range(n)], [mix('#8a683f', '#c09a63', rnd('h', j)) for j in range(n)] + [lin('#5d4326')], 'wood', 25)
        e = V[-n:]; m = axis(2.68); I = [m + (p - m) * (.70 + .1 * rnd('i', j)) - (.03, 0, 0) for j, p in enumerate(e)]; put(e + I, [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)], [lin('#a98656')] * n + [lin('#7c5c38')] * n, 'wood', 25); put(I + [m - (.32, 0, 0)], [[j, (j + 1) % n, n] for j in range(n)], [lin('#3a2a1a')] * n + [lin('#0c0906')], 'wood', 40)      # hollow
        S = []; SCl = []; cols = 5                                       # the moss: a blanket over its back with torn edges
        for i in range(7):
            x = X[i] + (.16 if i == 0 else -.14 if i == 6 else 0)
            for k in range(cols):
                edge = k in (0, cols - 1); a = PI / 2 + (k / (cols - 1) - .5) * (1.75 + 1.1 * rnd('m', i)) + .25 * sin(i * 1.7); r = rad(x) * 1.03 + (-.012 if edge or i in (0, 6) else .040 + .03 * rnd('mm', i, k)); p = axis(x) + v3((.12 * (rnd('mx', i, k) - .5), sin(a) * r * .95, cos(a) * r)); S.append(p); SCl.append(mix('#37451a', '#7f8c38', .25 + .6 * rnd('mc', i, k) + (-.25 if edge else .1)))
        put(S, [[i * cols + k, i * cols + k + 1, (i + 1) * cols + k + 1, (i + 1) * cols + k][::-1] for i in range(6) for k in range(cols - 1)], SCl, 'rock')
        for i, (x, a, l, r) in enumerate(((-1.45, 1.0, .62, .075), (.65, 2.2, .78, .085), (1.55, 1.25, .5, .06))): o = axis(x) + v3((0, sin(a), cos(a))) * rad(x) * .8; d = unit3((.25, sin(a), cos(a))); tube([o, o + d * l * .55, o + d * l + (.10, .02, 0)], [r, r * .7, r * .42], 4, bark, seed=20 + i, b=.09)
        for i, (x, a, w) in enumerate(((-.62, .12, .15), (-.42, .42, .12), (-.20, .05, .17), (1.18, 2.95, .14))):      # bracket fungus
            d = v3((0, sin(a), cos(a))); o = axis(x) + d * rad(x) * .93; f = v3((0, 0, 1 if cos(a) > 0 else -1)); R = [o + v3((cos(t) * w, .004, 0)) + f * sin(t) * w * .8 for t in span(0, PI, 4)]; s = f[2] > 0; top = [o + (0, .055, 0)] + R; F1 = [[0, k, k + 1] for k in range(1, 5)]; put(top, [q if s else q[::-1] for q in [[a_, c_, b_] for a_, b_, c_ in F1]][::1] if 0 else [[q[0], q[2], q[1]] if not s else q for q in F1], [lin('#8a5a34')] + [lin('#e0cda0')] * 5, 'plain'); put([o - (0, .03, 0)] + R, [[q[0], q[2], q[1]] if s else q for q in F1], [lin('#a8926a')] * 6, 'plain')
    with piece('mosslog_lo'):
        m = 5; W = [axis(x) + v3((0, sin(a) * (rad(x) + .03) * .97, cos(a) * (rad(x) + .01))) for x in (-2.7, .1, 2.68) for a in [PI / 2 + j / m * TAU for j in range(m)]]; G = [mix('#4d5c20', '#74823a', rnd('g', i)) if i % m == 0 else mix('#3c3a20', '#4c4a2a', .5) if i % m in (1, 4) else bark(p) * .9 for i, p in enumerate(W)]
        put(W, [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(2) for j in range(m)] , G, 'bark'); put(W[:m], [list(range(m))[::-1]], '#9a7647', 'wood', 20); put(W[-m:], [list(range(m))], '#3a2a1a', 'wood', 20); tube([axis(.65) + (0, .2, 0), axis(.65) + (.1, .85, -.45)], [.07, 0], 3, bark, seed=3)


# ------------------------------------------------------------------ small things
def mushrooms():
    L = [(0, 0, .215, .125, 6, .10), (.20, .10, .150, .100, 6, -.2), (-.16, .17, .120, .085, 5, .25), (-.24, -.18, .165, .105, 5, .1), (.13, -.25, .085, .062, 4, 0)]
    with piece('mushrooms'):
        for i, (x, z, h, w, n, lean) in enumerate(L):
            t = v3((x + lean * .25, h, z + .03)); tube([(x, -.05, z), t], [.028 * w / .1, .017 * w / .1], 3, lambda p: mix('#a9987a', '#efe6cf', p[1] * 7), 'plain', seed=i)
            red = i in (0, 3); hue = ('#6e150c', '#a82c18', '#c4583a') if red else ('#4a2512', '#7e4522', '#b07c48'); V = [t + (0, w * .62, 0)]; C = [lin(hue[0]) * 1.2]
            for r, y, c in ((.66, .42, hue[1]), (1., -.08, hue[2])): V += [t + v3((cos(j / n * TAU + i + .2 * y) * w * r * (.93 + .14 * rnd('cap', i, j)), w * (y + .07 * rnd('y', i, j)), sin(j / n * TAU + i + .2 * y) * w * r)) for j in range(n)]; C += [lin(c)] * n
            put(V, [[0, 1 + (j + 1) % n, 1 + j] for j in range(n)] + [[1 + j, 1 + (j + 1) % n, 1 + n + (j + 1) % n, 1 + n + j] for j in range(n)], C, 'plain')
    with piece('mushrooms_lo'):
        for i, (x, z, h, w, n, lean) in enumerate(L[:4]): t = v3((x + lean * .25, h, z + .03)); red = i in (0, 3); put([t + (0, w * .6, 0)] + [t + v3((cos(j * PI / 2 + i) * w, -w * .1, sin(j * PI / 2 + i) * w)) for j in range(4)], [[0, 1 + (j + 1) % 4, 1 + j] for j in range(4)], ['#8a2212' if red else '#5e3219'] + ['#b8452c' if red else '#98643a'] * 4, 'plain')
def lily():
    pads = [(0, 0, .40, .5), (.62, .22, .33, 2.2), (-.48, .42, .36, 4.1), (.18, -.66, .31, .1), (-.66, -.34, .27, 3.0), (.38, .82, .25, 5.3), (1.0, -.28, .21, 1.1)]
    for s, n in (('', 8), ('_lo', 4)):
        with piece('lily' + s):
            for i, (x, z, r, a) in enumerate(pads[:7 if n > 4 else 6]):
                y = .030 + .005 * i; T_ = span(a + .22, a + TAU - .22, n); V = [v3((x + cos(a) * r * .12, y - .006, z + sin(a) * r * .12))] + [v3((x + cos(t) * r * (.94 + .1 * rnd('p', i, k)), y + (.028 * rnd('q', i, k) if n > 4 else .01), z + sin(t) * r * (.94 + .1 * rnd('p', i, k)))) for k, t in enumerate(T_)]
                old = rnd('old', i) > .72; C = [mix('#7d8f42', '#a3a556', .4)] + [mix('#35501f', '#6f8a38', (k % 2) * .5 + .4 * rnd('c', i, k)) if not old else mix('#6d6a2a', '#9a6f34', rnd('c', i, k)) for k in range(n + 1)]; put(V, [[0, k + 1, k] for k in range(1, n + 1)], C, 'plain', 60)
            for i, (x, z, s_) in enumerate(((.30, .26, 1.), (-.60, .02, .8))):
                if n == 4: put([(x - .07 * s_, .06, z), (x + .06 * s_, .06, z - .05), (x + .01, .06, z + .07 * s_), (x, .16, z)], [[0, 3, 1], [1, 3, 2], [2, 3, 0]], '#efdfe2', 'plain', 20); continue
                for ring, m, l, up in ((0, 6, .125, .045), (1, 4, .085, .085)):
                    for k in range(m): t = k / m * TAU + ring * .5 + i; d = v3((cos(t), 0, sin(t))); q = v3((-sin(t), 0, cos(t))); o = v3((x, .052, z)); w = l * .34; V = [o, o + d * l * .55 * s_ + q * w * s_ + (0, up * .55, 0), o + d * l * s_ + (0, up, 0), o + d * l * .55 * s_ - q * w * s_ + (0, up * .55, 0)]; put(V, [[0, 1, 2, 3]] , ['#d9a9b4', '#f2e6e6', '#fbf6f2', '#f2e6e6'], 'plain', 30)
                put([(x - .018, .075, z - .012), (x + .018, .075, z - .012), (x, .075, z + .02), (x, .115, z)], [[0, 3, 1], [1, 3, 2], [2, 3, 0]], '#d9a02c', 'plain', 80)
def pipe():
    c = lambda p: mix('#4a392f', '#94806f', p[1] * .75 + .12 * sin(p[0] * 7)); R, r = 1.1, .30
    def arc(n, k, rr, a0=0., a1=PI, m=c, sh=180):
        V = [v3((cos(a) * (R + cos(b) * rr), .10 + sin(a) * (R + cos(b) * rr), sin(b) * rr)) for a in span(a0, a1, n) for b in [j / k * TAU for j in range(k)]]; put(V, [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(n) for j in range(k)], [m(v) for v in V], 'iron', sh)
    def disc(x, y0, y1, ra, k, m, top): V = [v3((x + cos(j / k * TAU) * q, y, sin(j / k * TAU) * q)) for q, y in ((ra, y0), (ra, y1), (.29, y1)) for j in range(k)]; put(V, [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(1 + top) for j in range(k)], m, 'iron', 30)
    with piece('pipe'):
        arc(8, 10, r)
        for s in (-1, 1):
            tube([(s * R, -.55, 0), (s * R, .12, 0)], [r, r], 10, c, 'iron', stripe=0., seed=5); disc(s * R, .10, .165, .425, 10, '#6a5646', 0); disc(s * R, .175, .24, .425, 10, '#7a6655', 1)
            for i in range(6): a = i * PI / 3 + .2; x, z = s * R + cos(a) * .365, sin(a) * .365; V = [v3((x + cos(t) * .034, y, z + sin(t) * .034)) for y in (.235, .285) for t in [j * PI / 2 + i for j in range(4)]]; put(V, [[j, 4 + j, 4 + (j + 1) % 4, (j + 1) % 4] for j in range(4)] + [[4, 7, 6, 5]], '#8a7460', 'iron', 30)
        for a in (PI / 4, PI * 3 / 4): arc(1, 10, r + .014, a - .016, a + .016, lambda p: lin('#3c2e26'))      # where the bends were welded
    with piece('pipe_lo'): arc(5, 5, r); [tube([(s * R, -.5, 0), (s * R, .24, 0)], [.40, .40], 5, c, 'iron', stripe=0.) for s in (-1, 1)]


for f in (trees, sapling, drowned, mossrock, mosslog, mushrooms, lily, pipe): SETS.setdefault('_', []).append(f)
run('wildwood')
