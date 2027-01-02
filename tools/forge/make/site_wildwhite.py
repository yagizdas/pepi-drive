"""What lies in the salt and in the land of glass (src/art/wild/white.js puts it up)

Origin on the ground, metres, game axes. The name of a surface says what it is made of (AS in src/art/cladding.js); glass has no such word: 'plain'.
A thing that breaks is made of its pieces: part 'strike_a' stands there with 'strike_b' ..., and 'strike_a_in' is what one sees of the break, drawn only once it lies in pieces. '<name>_lo' is the same from afar.
"""
import sys, os, random; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import bpy, bmesh
rnd = lambda *k: random.Random(str(k)).random()
KEEP = []
def mat(f, kind='plain'): KEEP.append(f); return M('plain', f, kind)
def mix(a, b, k): k = clamp(k); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), k)) for i in (1, 3, 5))
_H = {}
def h3(i, j, k, s):
    q = (i, j, k, s)
    if q not in _H: _H[q] = rnd(*q)
    return _H[q]
def noise(x, y, z=0., s=0):
    i, j, k = math.floor(x), math.floor(y), math.floor(z); f, g_, h = x - i, y - j, z - k; f, g_, h = [t * t * (3 - 2 * t) for t in (f, g_, h)]
    return lerp(*[lerp(*[lerp(h3(i, j + b, k + c, s), h3(i + 1, j + b, k + c, s), f) for b in (0, 1)], g_) for c in (0, 1)], h)


class Body:
    """triangles with a tag each; normals are made over all of it, so that no seam shows where it will break"""
    def __init__(s): s.V = []; s.T = []; s.tag = []; s.m = []
    def add(s, V, F, tag, m):
        o = len(s.V); s.V += [tuple(v) for v in V]
        for f in F:
            for i in range(1, len(f) - 1): s.T.append((o + f[0], o + f[i], o + f[i + 1])); s.tag.append(tag); s.m.append(m)
    def emit(s, sharp=34):
        V = np.array(s.V); key = {}; w = [key.setdefault(tuple(np.round(v, 4)), len(key)) for v in V]; X = [np.cross(V[b] - V[a], V[c] - V[a]) for a, b, c in s.T]; U = [unit(x) for x in X]; at_ = {}; lim = cos(math.radians(sharp))
        for i, t in enumerate(s.T):
            for c in t: at_.setdefault((w[c], s.tag[i].split('_in')[0] if '_in' in s.tag[i] else 0), []).append(i)
        out = {}
        for i, t in enumerate(s.T):
            g_ = s.tag[i].split('_in')[0] if '_in' in s.tag[i] else 0; P, N, I, _ = out.setdefault((s.tag[i], s.m[i]['k']), ([], [], [], s.m[i])); o = len(P)
            for c in t: n = sum((X[j] for j in at_[(w[c], g_)] if U[j].dot(U[i]) > lim), v3((0, 0, 0))); P.append(V[c]); N.append(unit(n) if np.linalg.norm(n) > 1e-12 else U[i])
            I += [o, o + 1, o + 2]
        for (tag, _), (P, N, I, m) in out.items():
            with piece(tag): K._raw(P, N, I, m)
        n = {}
        for t in s.tag: n[t] = n.get(t, 0) + 1
        print('  ', n, 'whole', sum(v for k, v in n.items() if '_in' not in k and not k.endswith('_lo')), '  y %.2f..%.2f  x %.2f..%.2f  z %.2f..%.2f' % (V[:, 1].min(), V[:, 1].max(), V[:, 0].min(), V[:, 0].max(), V[:, 2].min(), V[:, 2].max()))


def turnm(rx, ry, rz): from mathutils import Euler; return np.array(Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix())


# ------------------------------------------------------------------ rocks: lumps melted together, worn by f(point, normal) -> metres, then as few triangles as asked for
def hull(P):
    bm = bmesh.new(); [bm.verts.new(p) for p in P]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({e for e in r['geom_interior'] + r['geom_unused'] if isinstance(e, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update()
    o = [tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return o
def lump(c, r, n, seed, flat=.0):
    """a broken block: points thrown on an egg"""
    P = []
    for i in range(n): y = 1 - 2 * (i + .5) / n; a = i * 2.39996 + seed; q = math.sqrt(1 - y * y); k = .82 + .30 * rnd(seed, i); P.append((c[0] + r[0] * q * cos(a) * k, c[1] + r[1] * clamp(y * k, -1, 1 - flat), c[2] + r[2] * q * sin(a) * k))
    return hull(P)
def sculpt(lumps, voxel, wear, ns):
    me = bpy.data.meshes.new('r'); V = []; F_ = []
    for v, f in lumps: o = len(V); V += v; F_ += [[i + o for i in q] for q in f]
    me.from_pydata(V, [], F_); ob = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('m', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; out = []
    def baked(): d = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); return bpy.data.meshes.new_from_object(d)
    bpy.context.view_layer.update(); me = baked(); ob.modifiers.clear(); ob.data = me
    for v, p in [(v, tuple(v.co + v.normal * wear(v.co, v.normal))) for v in me.vertices]: v.co = p
    me.update(); nt = sum(len(p.vertices) - 2 for p in me.polygons)
    for n in ns:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = n / nt; d.use_collapse_triangulate = True; bpy.context.view_layer.update(); q = baked(); ob.modifiers.clear(); out.append(([tuple(v.co) for v in q.vertices], [tuple(p.vertices) for p in q.polygons]))
    bpy.data.objects.remove(ob); return out
def above(V, F_, y): return [f for f in F_ if max(V[i][1] for i in f) > y]            # what nobody can ever see is left out
def girth(V, name):
    V = np.array(V)
    for y in (0, .5, 1., 1.6): q = V[abs(V[:, 1] - y) < .35]; len(q) and print(f'   {name} at {y}: x {q[:, 0].min():.2f}..{q[:, 0].max():.2f} z {q[:, 2].min():.2f}..{q[:, 2].max():.2f}')


@part
def _saltrock():                                                        # a crag of old salt: layers of clay lean through it, rain has cut flutes down from its edges, and it is eaten away just above the ground
    L = [lump((-.7, -.2, -.1), (2.75, 2.75, 2.35), 26, 4, .0), lump((-1.35, .9, .35), (1.15, 1.95, 1.15), 15, 9), lump((.75, .55, -.55), (1.25, 1.55, 1.2), 14, 15), lump((2.45, -.55, .65), (1.35, 1.65, 1.35), 16, 21), lump((-2.3, -.7, 1.3), (1.1, 1.35, 1.0), 13, 33)]
    def lay(p): return p[1] + .28 * p[0] - .14 * p[2]
    def wear(p, n):
        x, y, z = p; a = math.atan2(z + .1, x + .5); l = lay(p); side = 1 - abs(n.y) ** 2
        fl = abs(((a * 3.9 + 1.4 * noise(x * .7, y * .45, z * .7, 3)) % 1) - .5) * 2; d = -.24 * (1 - fl) ** 2 * side * smooth(-.2, .6, y)
        st = (l * 1.55 + .35 * noise(x * .8, 0, z * .8, 5)) % 1; d += side * (.13 * smooth(.0, .16, st) * smooth(1., .62, st) - .07)
        d -= .26 * side * smooth(.60, .28, y) * smooth(2.1, 1.4, x); return d + .22 * (noise(x * .9, y * .9, z * .9, 7) - .5) + .09 * (noise(x * 2.6, y * 2.6, z * 2.6, 8) - .5)
    (V, F_), (W, G_) = sculpt(L, .09, wear, (560, 92)); girth(V, 'saltrock')
    def col(p, n): b = noise(lay(p) * 2.1, .5, .5, 11) ; c = mix('#a8908a', '#fbf3ec', .30 + .62 * b + .25 * max(n[1], 0) + .05 * p[1]); return mix(c, '#7d6a60', .75 * smooth(.45, -.1, p[1]) + .22 * (noise(lay(p) * 3.3, 2, 2, 12) > .66))
    m = mat(col, 'sand'); B = Body(); B.add(V, above(V, F_, -1.3), 'saltrock', m); B.emit(36); B = Body(); B.add(W, above(W, G_, -1.), 'saltrock_lo', m); B.emit(36)


@part
def _goldrock():                                                        # golden sandstone: hard layers stand out, soft ones have been blown away, its top has gone dark in the sun
    L = [lump((.08, .05, -.05), (.98, .90, .86), 20, 3, .12), lump((-.42, -.22, .32), (.60, .52, .55), 14, 8, .1), lump((-.86, -.30, -.42), (.24, .42, .26), 11, 12)]; lay = lambda p: p[1] + .20 * p[0] - .08 * p[2] + .05 * noise(p[0] * 2, 0, p[2] * 2, 2)
    def wear(p, n): x, y, z = p; side = 1 - n.y ** 2; t = (lay(p) * 3.7) % 1; return side * .10 * (smooth(0, .22, t) * smooth(1., .7, t) - .6) + .13 * (noise(x * 2.2, y * 2.2, z * 2.2, 6) - .5)
    (V, F_), (W_, G_) = sculpt(L, .032, wear, (262, 46)); girth(V, 'goldrock')
    m = mat(lambda p, n: mix(mix('#a87428', '#f6cf7c', .25 + .65 * noise(lay(p) * 6, 1, 1, 3) + .15 * max(n[1], 0)), '#6b4a1c', max(.7 * smooth(.20, -.05, p[1]), .45 * smooth(.70, .95, p[1] + .25 * (noise(p[0] * 3, 0, p[2] * 3, 9) - .5)))), 'sand')
    B = Body(); B.add(V, above(V, F_, -.35), 'goldrock', m); B.emit(38); B = Body(); B.add(W_, above(W_, G_, -.35), 'goldrock_lo', m); B.emit(38)


# ------------------------------------------------------------------ salt
SALT = lambda p, n: mix('#d3aea6', '#fffaf5', .42 + .34 * max(n[1], -.15) + .55 * clamp(p[1] / .5) + .25 * (noise(p[0] * 5, p[1] * 5, p[2] * 5, 2) - .5))
def cube(B, c, size, rot, tag, m, hop=0, seed=0, flat=False):
    """a crystal of salt. hop: its upper face has stayed behind its edges in so many steps, as they do when they grow fast. What points into the ground belongs to the break"""
    R = turnm(*rot); h = v3(size) / 2; W = lambda x, y, z: tuple(R @ (v3((x, y, z)) * h) + v3(c)); k = .94 + .05 * rnd(seed); lo = [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]; V = [W(*q) for q in lo] + [W(x * k, 1, z * k) for x, _, z in lo]
    for f in ([0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [0, 1, 2, 3]) + (() if hop else ([4, 7, 6, 5],)):
        n = unit(np.cross(v3(V[f[1]]) - v3(V[f[0]]), v3(V[f[2]]) - v3(V[f[0]]))); dn = n[1] < -.55
        if dn and flat: continue
        B.add(V, [f], tag + ('_in' if dn else ''), m)
    U = V[4:]; f, y = 1., 1.
    for st in range(hop):                                               # step after step, each a little lower and not quite in the middle
        o = .05 * (rnd(seed, st) - .5); g1 = f * .74; y1 = y - .13; o_ = len(U) - 4; U += [W(x * k * g1 + o, y, z * k * g1 - o) for x, _, z in lo] + [W(x * k * g1 * .97 + o, y1, z * k * g1 * .97 - o) for x, _, z in lo]; f, y = g1, y1
        B.add(U, [[o_ + i, o_ + 4 + i, o_ + 4 + (i + 1) % 4, o_ + (i + 1) % 4] for i in range(4)] + [[o_ + 4 + i, o_ + 8 + i, o_ + 8 + (i + 1) % 4, o_ + 4 + (i + 1) % 4] for i in range(4)], tag, m)
    if hop: n = len(U); B.add(U, [[n - 4, n - 1, n - 2, n - 3]], tag, m)
def plate(B, c, r, rot, tag, m, seed, n=5, t=.035, thin=False):
    """a piece of the crust that the salt below has pushed up"""
    R = turnm(*rot); P = [(r * (.78 + .4 * rnd(seed, i)) * cos(i / n * TAU + .5 * rnd(seed, i, 2)), r * (.78 + .4 * rnd(seed, i)) * sin(i / n * TAU + .5 * rnd(seed, i, 2))) for i in range(n)]; V = [tuple(R @ v3((x, y, z)) + v3(c)) for y in (t, -t) for x, z in P]; top = list(range(n))[::-1]
    B.add(V, [top] if thin else [top, list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], tag, m)
@part
def _crystal():
    m = mat(SALT, 'salt'); cr = mat(lambda p, n: mix('#cba89f', '#fdf3ea', .45 + .5 * max(n[1], -.15) + .3 * (noise(p[0] * 6, p[1] * 6, p[2] * 6, 4) - .5)), 'salt'); B = Body()
    cube(B, (-.06, .18, .02), (.54, .50, .50), (17, 24, -13), 'crystal_a', m, 2, 1); cube(B, (.20, .30, .17), (.27, .25, .28), (17, 24, -13), 'crystal_a', m, 0, 2); cube(B, (-.33, .10, .20), (.25, .30, .23), (-22, 51, 12), 'crystal_a', m, 0, 3)
    cube(B, (.44, .10, -.30), (.40, .44, .38), (-14, 63, 21), 'crystal_b', m, 1, 4); cube(B, (.62, .08, -.10), (.21, .24, .20), (10, 12, -27), 'crystal_b', m, 0, 5)
    cube(B, (-.34, .07, -.42), (.33, .36, .31), (24, -20, 16), 'crystal_c', m, 0, 6); cube(B, (-.14, .02, -.53), (.17, .20, .19), (-16, 40, -20), 'crystal_c', m, 0, 7)
    for c, z_, q, g_, i in (((.02, .30, -.24), .17, (17, 24, -13), 'a', 11), ((-.30, .33, -.02), .15, (40, 10, 30), 'a', 12), ((.36, .31, -.38), .15, (-14, 63, 21), 'b', 13), ((-.52, .05, -.30), .15, (5, 30, 32), 'c', 14)): cube(B, c, (z_, z_ * 1.1, z_ * .95), q, 'crystal_' + g_, m, 0, i)
    plate(B, (-.60, .08, .48), .30, (38, -46, 0), 'crystal_d', cr, 3, 5); plate(B, (.46, .07, .56), .31, (30, 40, 0), 'crystal_e', cr, 8, 5); cube(B, (.16, .02, .50), (.15, .17, .14), (12, 33, 20), 'crystal_e', m, 0, 9); B.emit(20)
    B = Body(); cube(B, (-.05, .17, .03), (.62, .52, .56), (17, 24, -13), 'crystal_lo', m, 0, 1, True); cube(B, (.47, .10, -.27), (.46, .44, .40), (-14, 63, 21), 'crystal_lo', m, 0, 4, True); cube(B, (-.31, .06, -.44), (.37, .36, .35), (24, -20, 16), 'crystal_lo', m, 0, 6, True)
    plate(B, (-.60, .08, .48), .30, (38, -46, 0), 'crystal_lo', cr, 3, 5, .035, True); plate(B, (.46, .07, .56), .31, (30, 40, 0), 'crystal_lo', cr, 8, 5, .035, True); B.emit(20)


@part
def _cone():                                                            # a heap of raked salt: steep, its tip not in the middle, rain has run down it, and somebody has taken a few shovels from one side
    m = mat(lambda p, n: mix('#cdbdb6', '#fdf9f3', .50 + p[1] * .36 + .30 * (noise(p[0] * 3, p[1] * 3, p[2] * 3, 3) - .5) + (.25 if .1 < p[1] < .7 and p[0] < -.3 and n[1] < .45 else 0)), 'salt'); tip = (.07, 1.40, -.05)
    def heap(n, L, nm, sharp=46):
        V = []
        for k, (r, y) in enumerate(L):
            for j in range(n):
                a = j / n * TAU + .2; b = smooth(.62, .15, abs(((a - 3.0 + PI) % TAU) - PI)); q = r * (1 + .17 * (noise(cos(a) * 1.6 + 5, sin(a) * 1.6, y * .6, 1) - .5) + (.040 if j % 2 else -.032) * (n > 8) * (k > 0)); q *= 1 - b * (0, .30, .20, .02, 0)[k] if n > 8 else 1; f = y / 1.4
                V.append((cos(a) * q + tip[0] * f, y + .05 * (noise(cos(a) * 3, y, sin(a) * 3, 5) - .5) * (k > 0), sin(a) * q + tip[2] * f))
        N_ = len(L); V.append(tip); B = Body(); B.add(V, [[k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n] for k in range(N_ - 1) for j in range(n)] + [[(N_ - 1) * n + j, N_ * n, (N_ - 1) * n + (j + 1) % n] for j in range(n)], nm, m); return B
    B = heap(14, [(1.34, -.12), (1.16, .10), (.74, .62), (.30, 1.13)], 'cone')
    for i, (x, z, s) in enumerate(((-1.10, .10, .17), (-1.02, -.28, .11), (-1.22, .36, .10), (.72, 1.12, .12))): cube(B, (x, s * .25, z), (s * 1.3, s, s * 1.1), (15 * i, 50 * i, 12 - 9 * i), 'cone', m, 0, i, True)
    B.emit(40); heap(7, [(1.34, -.12), (.74, .62)], 'cone_lo').emit(50)


# ------------------------------------------------------------------ the salt rake: a small motor on two wheels that pushes a bar of tines, a man walks behind it. Front: +z
def tube(B, P, r, k, m, tag, caps=True):
    P = [v3(p) for p in P]; n = len(P); r = r if isinstance(r, (list, tuple)) else [r] * n; t = [unit(unit(P[min(i + 1, n - 1)] - P[i]) + unit(P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (0, 1, 0) if abs(t[0][1]) < .9 else (1, 0, 0))); V = []
    for i in range(n): u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u); V += [P[i] + (u * cos(j / k * TAU) + w * sin(j / k * TAU)) * r[i] for j in range(k)]
    B.add(V, [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(n - 1) for j in range(k)] + ([list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]] if caps else []), tag, m)
def bx(B, c, s, m, tag, rot=(0, 0, 0), tap=1., skip=()):
    R = turnm(*rot); q = [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]; V = [tuple(R @ v3((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) + v3(c)) for x, y, z in q] + [tuple(R @ v3((x * s[0] / 2 * tap, s[1] / 2, z * s[2] / 2 * tap)) + v3(c)) for x, _, z in q]
    B.add(V, [f for i, f in enumerate(([0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0], [0, 1, 2, 3], [4, 7, 6, 5])) if i not in skip], tag, m)
def ring(B, c, s, prof, n, m, tag, a0=0.):                              # round about the x axis; s: which side is outside
    V = [(c[0] + s * x, c[1] + r * sin(a0 + j / n * TAU), c[2] + r * cos(a0 + j / n * TAU)) for x, r in prof for j in range(n)]; f = [[k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j] for k in range(len(prof) - 1) for j in range(n)]; B.add(V, f if s < 0 else [q[::-1] for q in f], tag, m)
@part
def _comb():
    rust = mat(lambda p, n: mix('#6f3d26', '#9a5a36', .35 + .6 * noise(p[0] * 2, p[1] * 3, p[2] * 3, 1)), 'paint'); iron = mat('#6c5a4c', 'iron'); tan = mat(lambda p, n: mix('#7a4a30', '#c4ab7a', .2 + (p[1] - .3) * 1.5 + .2 * n[1]), 'paint'); rub = mat(lambda p, n: mix('#4a433d', '#2a2624', clamp(p[1] * 2.2)), 'plain'); hub = mat('#a5814f', 'paint'); dark = mat('#1d1916', 'plain'); lamp = mat('#d9482f', 'glaze')
    B = Body(); T = 'comb'; bar_ = lambda x: 1.08 + x * .045 + .04 * math.sin(x * 1.3)
    X = (-2.6, -1.0, 1.0, 2.6); tube(B, [(x, bar_(x), .0) for x in X], .105, 4, rust, T); tube(B, [(x, bar_(x) + .16, -.13) for x in (-2.2, 0, 2.2)], .038, 3, iron, T)
    for x in (-2.2, 0, 2.2): bx(B, (x, bar_(x) + .10, -.07), (.07, .22, .16), rust, T, (35, 0, 0))
    for i in range(14):                                                 # spring tines; two have been bent, one has gone
        x = -2.42 + i * .372; y = bar_(x)
        if i == 9: continue
        b = {3: .25, 11: -.34}.get(i, .03 * (rnd(i) - .5)); tube(B, [(x, y - .05, .05), (x + b * .3, y - .50, -.20), (x + b, .02 if abs(b) < .1 else .16, .02 + .03 * rnd(i, 2))], [.022, .021, .012], 3, iron, T, False)
    for s in (-1, 1): tube(B, [(s * .28, .62, -.75), (s * .62, .88, -.38), (s * .95, bar_(s * .95) - .01, -.07)], .042, 3, rust, T, False)          # the arms that carry the bar
    tube(B, [(-.50, .40, -1.18), (.50, .40, -1.18)], .045, 6, iron, T, False)
    for s in (-1, 1):
        c = (s * .46, .40, -1.18); ring(B, c, s, [(-.085, .22), (-.10, .41), (-.05, .45), (.05, .45), (.10, .41), (.085, .24)], 10, rub, T); ring(B, c, s, [(.085, .24), (.04, .08)], 10, hub, T); ring(B, c, s, [(.04, .08), (.10, .065), (.105, 0)], 5, iron, T); ring(B, c, -s, [(.085, .22), (.06, 0)], 10, dark, T)
    bx(B, (0, .44, -1.18), (.44, .10, 1.00), iron, T); bx(B, (0, .70, -1.10), (.50, .42, .74), tan, T, (0, 0, 0), .94, (4,)); bx(B, (0, .935, -1.10), (.56, .05, .80), tan, T, (3, 0, 2)); bx(B, (0, .70, -.728), (.34, .26, .02), dark, T, (-2, 0, 0))
    for i in range(3): bx(B, (0, .62 + i * .085, -.712), (.36, .018, .03), tan, T, (25, 0, 0), 1, (1, 3))
    tube(B, [(.16, .95, -1.32), (.16, 1.26, -1.32), (.24, 1.38, -1.36)], .034, 4, iron, T, False); tube(B, [(-.14, .955, -1.0), (-.14, 1.06, -1.0)], .06, 6, rust, T)
    for s in (-1, 1): tube(B, [(s * .18, .46, -1.60), (s * .25, .84, -1.86), (s * .31, .98, -2.06)], [.026, .026, .032], 3, iron, T)            # handles
    tube(B, [(-.24, .93, -1.86), (.24, .93, -1.86)], .018, 3, iron, T, False); tube(B, [(.30, .48, -1.50), (.42, 1.50, -1.58), (.56, 2.38, -1.60)], [.024, .020, .015], 3, iron, T, False); ring(B, (.56, 2.43, -1.60), 1, [(-.05, 0), (-.05, .05), (.05, .05), (.05, 0)], 6, lamp, T); B.emit(36)
    B = Body(); T = 'comb_lo'; tube(B, [(-2.6, bar_(-2.6), 0), (2.6, bar_(2.6), 0)], .11, 4, rust, T, False)
    for i in range(7): x = -2.3 + i * .76; w = .06; B.add([(x - w, bar_(x), 0), (x + w, bar_(x), 0), (x, .05, -.05)], [[0, 2, 1], [0, 1, 2]], T, iron)
    for s in (-1, 1): ring(B, (s * .46, .40, -1.18), s, [(-.1, .44), (.1, .44), (.09, 0)], 7, rub, T)
    bx(B, (0, .67, -1.12), (.54, .56, .80), tan, T, (0, 0, 0), .95, (4,)); tube(B, [(0, .7, -.7), (.1, 1.08, 0)], .09, 3, rust, T, False); B.add([(.28, .5, -1.5), (.34, .5, -1.5), (.56, 2.45, -1.6)], [[0, 1, 2], [0, 2, 1]], T, iron); B.emit(40)


# ------------------------------------------------------------------ glass
def tone(lo, hi, h, seed=0, foot='#b98f55', dull=.0):
    return mat(lambda p, n: mix(mix(lo, hi, clamp(p[1] / h) ** .8 + .28 * (noise(p[0] * 2.3, p[1] * 1.6, p[2] * 2.3, seed) - .5)), foot, .75 * smooth(.22, -.05, p[1])))
def blade(B, at2, h, w, t, yaw, lean, tags, c, cut, seed, deep=.38):
    """a splinter of a thick pane: two sharp edges where the light gathers, a darker ridge on each face, its top broken off slantwise. Two tags: it breaks in the middle"""
    a = v3((cos(yaw), 0, sin(yaw))); b = v3((-sin(yaw), 0, cos(yaw))); L = v3((lean[0], 1, lean[1])); R = lambda *k: rnd(seed, *k); c0 = v3((at2[0], 0, at2[1])); V = []; rim = []; slope = (.55 + .45 * R(2)) * (1 if R(3) > .5 else -1); bow = .07 * (R(4) - .5) * h; side = .30 * (R(8) - .5) * w
    for k, (y, f) in enumerate(((-deep, 1.0), (h * (.40 + .14 * R(5)), .96 + .16 * R(6)), (h * .80, .62 + .22 * R(7)))):
        c_ = c0 + L * y + b * bow * (k == 1) + a * side * k * .5; rg = .30 * (R(k, 1) - .5)
        for j, (u, v) in enumerate(((-.5, 0), (rg - .06, -.5), (.5, 0), (rg + .06, .5))): V.append(tuple(c_ + a * u * w * f + b * v * t * f + v3((0, (u * slope * w * 2.0 + .10 * (R(k, j) - .5)) * (1 if k == 2 else .22) if k else 0, 0)))); rim.append(j % 2 == 0)
    pts = {tuple(np.round(p, 4)): q for p, q in zip(V, rim)}
    def col(p, n): e = pts.get(tuple(np.round(p, 4)), True); k = clamp(p[1] / h); return mix(mix(mix(c[0], c[1], k * .8 + .25 * (R(p[0], p[2]) - .5)), '#effff8' if e else c[0], .42 if e else .30), '#b98f55', .75 * smooth(.20, -.05, p[1]))
    m = mat(col); f = lambda k: [[k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + (j + 1) % 4, k * 4 + (j + 1) % 4] for j in range(4)]; A, Z = tags[0], tags[-1]; B.add(V, f(0), A, m); B.add(V, f(1), Z, m); B.add(V[8:], [[0, 3, 2, 1]], Z, cut); B.add(V[:4], [[0, 1, 2, 3]], A + '_in', cut)
    if A != Z: B.add(V[4:8], [[0, 3, 2, 1]], A + '_in', cut); B.add(V[4:8], [[0, 1, 2, 3]], Z + '_in', cut)
def far(B, at2, h, w, yaw, lean, tag, m, deep=.3, k=4, thick=.5):
    V = [(at2[0] - lean[0] * deep + cos(yaw + j / k * TAU) * w * (thick if j % 2 else 1), -deep, at2[1] - lean[1] * deep + sin(yaw + j / k * TAU) * w * (thick if j % 2 else 1)) for j in range(k)] + [(at2[0] + lean[0] * h, h, at2[1] + lean[1] * h)]; B.add(V, [[j, k, (j + 1) % k] for j in range(k)], tag, m)
@part
def _shards():
    c1 = ('#2f6a58', '#8fe6c4'); c2 = ('#5c8a5a', '#ffdf98'); cut = mat('#ddfff0'); S = 'shards_'
    L = [((.02, .0), 2.95, .66, .30, .5, (.07, -.05), 'ab', c1), ((.44, .22), 1.85, .46, .26, 1.9, (.34, .10), 'c', c1), ((-.44, .16), 2.15, .54, .22, 2.9, (-.22, .17), 'd', c2), ((.16, -.48), 1.55, .42, .26, .1, (-.10, -.36), 'e', c1), ((-.26, -.40), 1.00, .40, .22, 1.2, (-.44, -.26), 'e', c2), ((-.04, .56), 1.25, .36, .22, .9, (.14, .44), 'f', c1)]
    B = Body(); F2 = Body()
    for i, (q, h, w, t, yaw, lean, tags, c) in enumerate(L): blade(B, q, h, w, t, yaw, lean, [S + k for k in tags], c, cut, i + 3); far(F2, q, h * .97, w * .52, yaw, lean, 'shards_lo', tone(c[0], c[1], h * .9, i), .3, 4, .6)
    g1 = tone(*c1, .5, 3)
    for i, (x, z, s, k) in enumerate(((.66, .30, .20, 'c'), (-.64, .30, .17, 'd'))): far(B, (x, z), s * 1.1, s, i * 2., (.25, .2), S + k, g1, .06, 4, .6)
    B.emit(3); F2.emit(3)


@part
def _spire():                                                           # a stand of dark glass pillars, as the melted ground cracked when it cooled: five and six corners, broken tops, chips out of their edges
    B = Body(); F2 = Body(); cut = mat(lambda p, n: mix('#4f9a7a', '#9fe0c0', .5 + .5 * noise(p[0] * 3, p[1] * 3, p[2] * 3, 4)))
    L = [((0, 0), 6.35, .56, 6, (.02, .01), ('#0b2219', '#2c7358')), ((.78, .25), 3.9, .40, 5, (.13, .05), ('#0b2219', '#3f8a6a')), ((-.80, .05), 3.1, .42, 5, (-.17, .02), ('#0b2219', '#1f5f49')), ((.22, -.72), 2.5, .36, 5, (.05, -.17), ('#0d281d', '#3f8a6a')), ((-.42, .66), 1.9, .33, 5, (-.12, .20), ('#0b2219', '#2c7358')), ((1.42, -.18), 1.5, .30, 5, (.26, -.06), ('#0b2219', '#1f5f49')), ((-1.38, -.36), 1.15, .28, 5, (-.25, -.10), ('#0d281d', '#3f8a6a'))]
    for i, (q, h, r, n, lean, c) in enumerate(L):
        R = lambda *k: rnd(i, *k); m = tone(c[0], c[1], h * 1.05, i, '#6f5a36'); lv = [-.9, h * .30, h * .58, h * .80] if i == 0 else [-.7, h * .45, h * .84]; V = []; sl = R('s') * TAU
        for k, y in enumerate(lv):
            top = k == len(lv) - 1; f = (1.06, .93, .80, .60)[k] if i == 0 else (1.05, .90, .66)[k]
            for j in range(n): a = j / n * TAU + i + .5 * (R(j) - .5); e = r * f * (.86 + .28 * R(j, 1)) * (1 - .20 * (R(j, k, 7) > .72) * (0 < k)); V.append((q[0] + lean[0] * y + cos(a) * e, y + (.42 * r * 2 * cos(a - sl) if top else .30 * (R(j, k) - .5) * (k > 0)), q[1] + lean[1] * y + sin(a) * e))
        nl = len(lv); a = sl; V.append((q[0] + lean[0] * h + cos(a) * r * .30, h + .22 * r, q[1] + lean[1] * h + sin(a) * r * .30)); B.add(V, [[k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n] for k in range(nl - 1) for j in range(n)], 'spire', m); B.add(V, [[(nl - 1) * n + j, nl * n, (nl - 1) * n + (j + 1) % n] for j in range(n)], 'spire', m)
        far(F2, q, h * 1.05, r * 1.08, i, lean, 'spire_lo', m, .5, 5 if i == 0 else 4, 1.)
    for i, (x, z, s) in enumerate(((.98, .92, .34), (-1.05, .95, .26), (-.95, -.98, .30), (.95, -.95, .24), (1.75, .42, .22))): far(B, (x, z), s, s * 1.25, i * 1.3, (.5, -.4), 'spire', tone('#0d281d', '#3f8a6a', .6, i, '#6f5a36'), .12, 5, .75)
    V = np.array(B.V); girth(V, 'spire'); B.emit(22); F2.emit(22)


@part
def _strike():                                                          # where lightning has gone into the sand, and what has grown from it: a rough tube that runs on as lightning runs, a fork at every knee
    sand = '#c9ab72'; skin = mat(lambda p, n: mix(mix('#245444', '#e2fff4', clamp((p[1] - .1) / 3.5) ** .85 + .42 * (noise(p[0] * 5, p[1] * 3, p[2] * 5, 3) - .5)), sand, .85 * smooth(.55, .0, p[1]))); rim = mat('#eafff6'); hole = mat('#1d3a30'); B = Body(); F2 = Body()
    def bolt(P, r0, r1, k, tags, seed, tip=True):
        """tags: one for every stretch"""
        P = [v3(p) for p in P]; n = len(P); t = [unit(unit(P[min(i + 1, n - 1)] - P[i]) + unit(P[i] - P[max(i - 1, 0)])) for i in range(n)]; u = unit(np.cross(t[0], (.3, .1, 1))); V = []; last = n - 1 if tip else n
        for i in range(last):
            u = unit(u - t[i] * u.dot(t[i])); w = np.cross(t[i], u); r = lerp(r0, r1, i / (n - 1)) * (1 + .35 * (rnd(seed, i) - .35)); V += [P[i] + (u * cos(j / k * TAU) + w * sin(j / k * TAU)) * r * (.72 + .60 * rnd(seed, i, j)) for j in range(k)]
        cap = lambda i, s: [V[i * k + j] for j in range(k)] + [P[i] + (V[i * k + j] - P[i]) * .5 for j in range(k)] + [P[i] - t[i] * s * r0 * .8]
        for i in range(last - 1): B.add(V, [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for j in range(k)], tags[i], skin)
        if tip: V.append(P[-1]); B.add(V, [[(last - 1) * k + j, (last - 1) * k + (j + 1) % k, len(V) - 1] for j in range(k)], tags[-1], skin)
        for i in range(last):                                           # where it parts: a light rim, and the hole that runs through it
            for g_, s in (((tags[i], -1),) if i == 0 else ((tags[i - 1], 1), (tags[i], -1)) if i < len(tags) and tags[i] != tags[i - 1] else ()):
                C = cap(i, s); f = lambda q: q if s > 0 else q[::-1]; B.add(C, [f([j, (j + 1) % k, k + (j + 1) % k, k + j]) for j in range(k)], g_ + '_in', rim); B.add(C, [f([k + j, k + (j + 1) % k, 2 * k]) for j in range(k)], g_ + '_in', hole)
        return P
    S = ['strike_' + c for c in 'abcdef']; a_, b_, c_, d_, e_, f_ = S
    T = [(0, -.40, 0), (.02, .16, .0), (.15, .78, -.06), (-.10, 1.42, .07), (.13, 2.08, .02), (.02, 2.62, -.14), (.22, 3.20, -.04), (.12, 3.72, .08), (.26, 4.25, .02)]; bolt(T, .21, .030, 5, [a_, a_, a_, b_, b_, c_, c_, c_], 1)
    def branch(i, P, r, tags, seed, k=4): bolt([T[i]] + [tuple(v3(T[i]) + v3(p)) for p in P], r, .016, k, tags, seed)
    branch(2, [(.42, .36, -.10), (.60, .86, .12), (1.00, 1.20, .02), (1.12, 1.72, .14)], .095, [d_] * 4, 2); branch(3, [(-.40, .34, .16), (-.55, .82, -.05), (-.98, 1.12, .12), (-1.10, 1.66, -.02)], .090, [e_] * 4, 3)
    branch(4, [(.36, .30, .34), (.46, .74, .28), (.82, 1.02, .62)], .065, [b_] * 3, 4); branch(4, [(-.05, .26, -.42), (.12, .70, -.58), (-.05, 1.10, -.95)], .060, [f_] * 3, 5); branch(5, [(-.34, .26, -.10), (-.46, .70, .10), (-.80, .98, .06)], .050, [c_] * 3, 6); branch(6, [(.34, .24, -.14), (.44, .62, -.08)], .038, [c_] * 2, 7, 3); branch(1, [(-.28, .34, -.34), (-.30, .74, -.56), (-.58, 1.02, -.74)], .075, [a_] * 3, 8)
    for i, (p, q, g_) in enumerate((((.75, 1.64, .06), (.30, .40, .42), d_), ((1.15, 1.98, -.04), (.42, .28, -.14), d_), ((-.65, 2.24, .02), (-.16, .46, -.38), e_), ((-1.08, 2.54, .19), (-.38, .24, .26), e_), ((.59, 2.82, .30), (.04, .52, .30), b_), ((.25, 2.78, -.56), (.36, .36, -.20), f_), ((-.44, 3.32, -.04), (-.06, .50, .26), c_), ((-.28, .90, -.56), (.20, .40, -.34), a_), ((.12, 3.72, .08), (-.24, .38, .12), c_))):
        p, q = v3(p), v3(q); w = v3((q[2], 0, -q[0])) * .22; bolt([p, p + q * .45 + w, p + q], .030, .012, 3, [g_] * 2, 20 + i)
    for i in range(5):                                                  # it has gone on sideways just below the sand, here and there it comes out
        a = i * 1.26 + .4 * rnd(i, 'r'); l = 1.15 + .5 * rnd(i, 'l'); p = lambda r, y, s: (cos(a + s) * r, y, sin(a + s) * r); bolt([p(.05, .16, 0), p(.42 * l, .09, .22), p(.72 * l, .03, -.06), p(l, -.14, .16)], .115, .04, 3, [a_] * 3, 40 + i)
    B.emit(8)
    def thin(P, r, k=3):
        P = [v3(p) for p in P]; V = []; n = len(P)
        for i, p in enumerate(P[:-1]): V += [p + v3((cos(j / k * TAU) * r * (1 - .5 * i / n), 0, sin(j / k * TAU) * r * (1 - .5 * i / n))) for j in range(k)]
        V.append(P[-1]); m = n - 1; F2.add(V, [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(m - 1) for j in range(k)] + [[(m - 1) * k + j, m * k, (m - 1) * k + (j + 1) % k] for j in range(k)], 'strike_lo', skin)
    thin([(0, -.3, 0), T[3], T[8]], .19); thin([T[2], (.75, 1.64, .06), (1.27, 2.5, .08)], .09); thin([T[3], (-.65, 2.24, .02), (-1.2, 3.08, .05)], .09); thin([T[4], (.95, 3.1, .64)], .07); thin([T[4], (.08, 3.18, -.93)], .07); thin([T[5], (-.78, 3.6, -.08)], .06); thin([T[1], (-.56, 1.18, -.74)], .08)
    for i in range(3): a = i * 2.1; thin([(0, .16, 0), (cos(a) * 1.3, .0, sin(a) * 1.3)], .12)
    F2.emit(8)


@part
def _puddleglass():                                                     # sand that has run together: a thick rolled edge, a skin with waves on it, blown up in one place, and a flake that came loose
    pool = mat(lambda p, n: mix(mix('#256a55', '#86cfae', math.hypot(p[0], p[2]) / 1.7 + .5 * (noise(p[0] * 2.5, 0, p[2] * 2.5, 2) - .5)), '#c9a662', .55 * smooth(.02, -.06, p[1]))); edge = lambda a: 1.40 * (.80 + .42 * (noise(cos(a) * 1.5 + 4, sin(a) * 1.5, 2, 4)) + .05 * math.sin(a * 5))
    def pond(n, L, nm, mid):
        V = []
        for f, y in L: V += [(cos(j / n * TAU) * edge(j / n * TAU) * f, y + (.025 * (rnd(j, f) - .5) if y > 0 else 0), sin(j / n * TAU) * edge(j / n * TAU) * f) for j in range(n)]
        V.append(mid); m = len(L); B = Body(); B.add(V, [[k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n] for k in range(m - 1) for j in range(n)] + [[(m - 1) * n + j, m * n, (m - 1) * n + (j + 1) % n] for j in range(n)], nm, pool); return B
    B = pond(13, [(1.0, -.10), (.94, .075), (.72, .030)], 'puddleglass', (.25, .085, -.2)); plate(B, (.74, .10, .42), .26, (-24, 30, 12), 'puddleglass', pool, 5, 5, .018); B.emit(50); pond(8, [(1.0, -.10), (.90, .05)], 'puddleglass_lo', (.2, .06, -.15)).emit(50)

run('wildwhite')
