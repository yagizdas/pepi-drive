import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import forge; from forge import *
from mathutils import geometry
# Wheels. The axle is x, the pretty side looks to +x. Two models of each: a fine one (all of it `detail`, only baked) and a small one built by hand (Low), so that the
# outline stays round and nothing is thinned out. The small one has its own map: what repeats round the wheel (tread, spokes, inside) shares its place in the picture.
# Sections are lists of (x, radius), walked from the middle of the front over the tread to the middle of the back: so faces look outwards. Angles: 0 is up, clockwise seen from +x.


def P3(x, r, a): return (x, r * sin(a), r * cos(a))
def turn(a, mirror=False): return Matrix(((1, 0, 0), (0, cos(a), sin(a)), (0, -sin(a), cos(a)))) @ (Matrix(((1, 0, 0), (0, -1, 0), (0, 0, 1))) if mirror else Matrix.Identity(3))
def round_(n): return [turn(TAU * i / n) for i in range(n - 1, -1, -1)]                      # the upright one last: it is the one that is seen in the picture
def folded(n): return [turn(TAU / n * (i + i % 2), i % 2 == 1) for i in range(n - 1, -1, -1)]              # every second one mirrored: no seam between them


def fil(pts, rad=.003, n=4):
    """rounds the corners of a section. A point may bring its own radius: (x, r, radius)"""
    P = [np.array(p[:2], float) for p in pts]; R = [p[2] if len(p) > 2 else rad for p in pts]; out = [P[0]]
    for a, b, c, q in zip(P, P[1:], P[2:], R[1:]):
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); d = min(q, lu * .48, lv * .48)
        if d < 1e-5: out.append(b); continue
        p0, p2 = b + u / lu * d, b + v / lv * d; out += [(1 - i / n) ** 2 * p0 + 2 * (i / n) * (1 - i / n) * b + (i / n) ** 2 * p2 for i in range(n + 1)]
    out.append(P[-1]); return [tuple(p) for p in out]


def mesh(V, F, mat, name='o'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new(name, me); put(o, mat)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40)); return o


def grid(X, R, A, mat, closed=True):
    """a fine surface from arrays [along the section, round the wheel]"""
    n, m = X.shape; V = np.stack([X, R * np.sin(A), R * np.cos(A)], -1).reshape(-1, 3).astype(np.float32); i, j = np.meshgrid(np.arange(n - 1), np.arange(m if closed else m - 1), indexing='ij'); k = (j + 1) % m
    F = np.stack([i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j], -1).reshape(-1, 4).astype(np.int32); me = bpy.data.meshes.new('g'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); o = bpy.data.objects.new('g', me); return put(o, mat)


def spin(pts, mat, seg=160):
    """fine turned surface"""
    a = np.arange(seg) / seg * TAU; X = np.array([p[0] for p in pts])[:, None].repeat(seg, 1); R = np.array([max(p[1], 1e-5) for p in pts])[:, None].repeat(seg, 1); o = grid(X, R, a[None].repeat(len(pts), 0), mat); o.data.set_sharp_from_angle(angle=math.radians(50)); return o


class Sec:
    """the section of a tyre without its lugs. half: points from the middle of the tread to the bead; t: metres along it from the middle, + to the outside"""
    def __init__(s, half):
        h = [np.array(p, float) for p in half]; full = [np.array((-p[0], p[1])) for p in h[:0:-1]] + h; q = [2 * full[0] - full[1]] + full + [2 * full[-1] - full[-2]]; c = []
        for a, b, d, e in zip(q, q[1:], q[2:], q[3:]):
            for i in range(24): u = i / 24; c.append(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3))
        c.append(full[-1]); c = np.array(c); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s.t = l - l[-1] / 2; s.x, s.r = c[:, 0], c[:, 1]; d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s.nx, s.nr = -d[:, 1], d[:, 0]; s.T = s.t[-1]
    def at(s, t, h=0.):
        f = lambda a: np.interp(t, s.t, a); return f(s.x) + h * f(s.nx), f(s.r) + h * f(s.nr)
    def of(s, r):
        """t of a radius on the outer wall"""
        k = s.t > 0; return np.interp(-r, -s.r[k], s.t[k])


def smooth(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def tyre(sec, mat, height, nth=1200, step=.0018, end=0.):
    """fine tyre: height(t, a) is added to the section, a the angle"""
    t = np.linspace(sec.T - end, -sec.T + end, int(2 * sec.T / step)); a = np.arange(nth) / nth * TAU; T, A = np.meshgrid(t, a, indexing='ij'); X, R = sec.at(T, height(T, A)); return grid(X, R, A, mat)


def lug(L, T, A, r, wall=.004):
    """height of one lug (see Low.lugs) at every point of the fine tyre"""
    t = np.array([q[0] for q in L]); lo, hi, H = (np.interp(T, t, [q[i] for q in L]) for i in (1, 2, 3)); S = ((A + PI) % TAU - PI) * r; d = np.minimum(np.minimum(S - lo, hi - S), np.minimum(T - t[0], t[-1] - T)); return H * smooth(d, -.0005, wall)


def lugs_height(all_, n, r, wall=.004, floor=None):
    """all_: lugs of one pitch; n pitches"""
    def f(T, A):
        a = (A + PI / n) % (TAU / n) - PI / n; h = np.zeros_like(T) if floor is None else floor(T, A)
        for L in all_:
            for k in (-1, 0, 1): h = np.maximum(h, lug(L, T, a + k * TAU / n, r, wall))
        return h
    return f


def poly(c, rad, n=10, a0=0., sx=1.): return [(c[0] * sin(c[1]) + rad * sx * cos(a0 + TAU * i / n) * cos(c[1]) + rad * sin(a0 + TAU * i / n) * sin(c[1]), c[0] * cos(c[1]) - rad * sx * cos(a0 + TAU * i / n) * sin(c[1]) + rad * sin(a0 + TAU * i / n) * cos(c[1])) for i in range(n)]      # a hole: c = (radius, angle), sx: longer along the circle


def grow(p, d):
    """an outline made bigger all round"""
    q = np.array(p); m = q.mean(0); n = np.roll(q, -1, 0) - np.roll(q, 1, 0); n = np.stack([n[:, 1], -n[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; n *= np.sign((n * (q - m)).sum(1))[:, None]; return [tuple(v) for v in q + n * d]


def inside(p, q):
    c = False
    for (x0, y0), (x1, y1) in zip(q, [*q[1:], q[0]]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: c = not c
    return c


def plate(xf, r1, r2, n1, n2, holes=(), fine=0., back=False):
    """a ring of sheet metal, x = xf(radius), with holes (outlines of (y, z)). -> corners, faces"""
    ci = lambda r, n: [(r * sin(TAU * i / n), r * cos(TAU * i / n)) for i in range(n)]; loops = [ci(r2, n2), ci(r1, n1), *holes]; V, E = [], []
    for l in loops: k = len(V); V += l; E += [(k + i, k + (i + 1) % len(l)) for i in range(len(l))]
    if fine:
        r = r1 + fine
        while r < r2 - fine * .5: V += [p for p in ci(r, max(8, int(TAU * r / fine))) if not any(math.dist(p, h) < fine * .5 for l in holes for h in l)]; r += fine
    v, _, f, *_ = geometry.delaunay_2d_cdt([Vector(p) for p in V], E, [], 0, 1e-7); out = []
    for q in f:
        c = sum((v[i] for i in q), Vector((0, 0))) / len(q); d = c.length
        if d < r1 * cos(PI / n1) - 1e-6 and inside(c, loops[1]) or not inside(c, loops[0]) or any(inside(c, h) for h in holes): continue
        a, b, e = (v[i] for i in q[:3]); out.append(tuple(q) if ((b - a).cross(e - a) > 0) != back else tuple(q[::-1]))
    return [(xf(p.length), p.x, p.y) for p in v], out


def rim_of(l, x): return [(x, *p) if not callable(x) else (x(math.hypot(*p)), *p) for p in l]


def sleeve(rings, flip=False):
    """joins outlines of the same number of corners: the wall of a hole"""
    n = len(rings[0]); V = [p for l in rings for p in l]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]; return V, [f[::-1] for f in F] if flip else F


def loft(secs, caps=True):
    """a solid through sections of the same number of corners"""
    n = len(secs[0]); V, F = sleeve(secs); return V, F + ([tuple(range(n))[::-1], tuple(range((len(secs) - 1) * n, len(secs) * n))] if caps else [])


def letters(s, size, r, a, sec, mat, h=.0009, bold=.0004, gap=1.):
    """raised words along the outer wall, their middle at angle a"""
    pale = bpy.data.materials.get('pale') or rubber('pale', color='#77736b', rough=.8, dirt=.3, wear=0., dust=0.); o = text(s, size, (0, 0, 0), pale, 'z', .0012, bold=bold)
    for v in o.data.vertices: u, w, d = v.co; q = r + w; b = a + u * gap / r; x, y = sec.at(sec.of(q), h if d > 0 else -.001); v.co = P3(float(x), float(y), b)
    return o


class Low:
    """the small model. Each piece: corners, faces, its map in metres, and the turns of its copies"""
    def __init__(s): s.g = []; s.glow = None
    def add(s, V, F, U, copies=None, k=1., mat=0): s.g.append((V, F, [[(a * k, b * k) for a, b in f] for f in U], copies or [Matrix.Identity(3)], mat))
    def lathe(s, pts, seg, k=1.):
        """a face: its map is the thing itself seen from the front, steep parts spread out"""
        top = max(range(len(pts)), key=lambda i: pts[i][1])
        if 0 < top < len(pts) - 1 and pts[-1][1] < pts[top][1] * .5: s.lathe(pts[:top + 1], seg, k); s.lathe(pts[top:], seg, k); return
        V, F, U, l = [], [], [], [pts[0][1]]
        for a, b in zip(pts, pts[1:]): l.append(l[-1] + math.dist(a, b))
        if pts[-1][1] < pts[0][1] * .5: l = [pts[-1][1] + l[-1] - q for q in l]
        for x, r in pts: V += [P3(x, r, TAU * j / seg) for j in range(seg)]
        for i in range(len(pts) - 1):
            for j in range(seg):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q[1:] if pts[i][1] < 1e-6 else q[:3] if pts[i + 1][1] < 1e-6 else q; q = q if pts[i][1] >= 1e-6 else [(i, j), (i + 1, j + 1), (i + 1, j)]; F.append(tuple(a * seg + b % seg for a, b in q)); U.append([(l[a] * sin(TAU * b / seg), l[a] * cos(TAU * b / seg)) for a, b in q])
        s.add(V, F, U, None, k)
    def wrap(s, pts, seg, rep=4, k=1., mirror=True, a0=0.):
        """a band: unrolled, one piece of it used `rep` times"""
        n = seg // rep; assert n * rep == seg; V, F, U, l = [], [], [], [0]; m = sum(p[1] for p in pts) / len(pts)
        for a, b in zip(pts, pts[1:]): l.append(l[-1] + math.dist(a, b))
        for x, r in pts: V += [P3(x, r, TAU * j / seg) for j in range(n + 1)]
        for i in range(len(pts) - 1):
            for j in range(n): q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; F.append(tuple(a * (n + 1) + b for a, b in q)); U.append([(TAU * b / seg * m, l[a]) for a, b in q])
        s.add(V, F, U, [turn(a0) @ c for c in (folded(rep) if mirror else round_(rep))], k)
    def lugs(s, sec, all_, n, r, k=1., wall=.003, sink=.001, sides=True):
        """lugs: each a list of cross lines (t, left, right, height), left and right in metres round the wheel at radius r. n pitches. Unfolded like a carton"""
        for L in all_:
            V, F, U = [], [], []; top = lambda i, j: i * 4 + j
            for i, (t, a, b, h) in enumerate(L):
                e = wall if i == 0 else -wall if i == len(L) - 1 else 0
                for q, u, hh in ((a, t, -sink), (a + wall, t + e, h), (b - wall, t + e, h), (b, t, -sink)): x, y = sec.at(u, hh); V.append(P3(float(x), float(y), q / r))
            for i in range(len(L) - 1):
                (t, a, b, h), (t2, a2, b2, h2) = L[i], L[i + 1]
                for j, m0, m1 in ((0, (a - h, a), (a2 - h2, a2)), (1, (a, b), (a2, b2)), (2, (b, b + h), (b2, b2 + h2))): F.append((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4)); U.append([(m0[0], t), (m0[1], t), (m1[1], t2), (m1[0], t2)])
            t, a, b, h = L[0]; F.append((3, 2, 1, 0)); U.append([(b, t - h), (b, t), (a, t), (a, t - h)]); t, a, b, h = L[-1]; m = (len(L) - 1) * 4; F.append((m, m + 1, m + 2, m + 3)); U.append([(a, t + h), (a, t), (b, t), (b, t + h)])
            v = [Vector(p) for p in V]; c = (v[F[1][1]] - v[F[1][0]]).cross(v[F[1][2]] - v[F[1][1]]); 
            if c.y * v[1].y + c.z * v[1].z + c.x * v[1].x * .5 < 0: F = [f[::-1] for f in F]; U = [u[::-1] for u in U]
            s.add(V, F, U, round_(n), k)
    def raw(s, V, F, copies=None, k=1., angle=62):
        """any piece: the map is made by Blender"""
        me = bpy.data.meshes.new('u'); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.uv_layers.new(name='UVMap'); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o); s._ops(o, lambda: (bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.02, area_weight=.3, correct_aspect=True, scale_to_bounds=False), bpy.ops.uv.average_islands_scale())); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(-1, 2); area = 0.
        for p in me.polygons: q = u[list(p.loop_indices)]; area += abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2
        f = math.sqrt(sum(p.area for p in me.polygons) / area); s.add([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], [[tuple(u[i] * f) for i in p.loop_indices] for p in me.polygons], copies, k); bpy.data.objects.remove(o)
    def face(s, V, F, copies=None, k=1., axis=0):
        """a flat piece: its map is the view along the axle"""
        s.add(V, F, [[(V[i][1], V[i][2]) for i in f] for f in F], copies, k)
    def _ops(s, o, f):
        for q in bpy.context.scene.collection.all_objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); f(); bpy.ops.object.mode_set(mode='OBJECT')
    def build(s, mat, tex, margin=3):
        V, F, U = [], [], []; x0 = 0.
        for v, f, u, _, _ in s.g: k = len(V); V += [tuple(p) for p in v]; F += [tuple(i + k for i in q) for q in f]; q = np.array([p for l in u for p in l]); lo, hi = q.min(0), q.max(0); U += [(p[0] - lo[0] + x0, p[1] - lo[1]) for l in u for p in l]; x0 += hi[0] - lo[0] + .01
        me = bpy.data.meshes.new('u'); me.from_pydata(V, [], F); me.update(); w = me.uv_layers.new(name='UVMap'); w.data.foreach_set('uv', np.array(U, np.float32).ravel()); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o)
        s._ops(o, lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin / tex, shape_method='CONCAVE')); u = np.empty(len(me.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); u0 = np.array(U); sc = np.linalg.norm(u[1] - u[0]) / np.linalg.norm(u0[1] - u0[0]); bpy.data.objects.remove(o); print(f'  map: {sc * tex:.0f} px to a metre', 'triangles:', *[sum(len(q) - 2 for q in f) * len(c) for _, f, _, c, _ in s.g])
        V, F, UU, li, M = [], [], [], 0, []
        for v, f, uv, cp, m in s.g:
            n = sum(map(len, f)); part_ = u[li:li + n]; li += n
            for c in cp:
                neg = c.determinant() < 0; k = len(V); V += [tuple(c @ Vector(p)) for p in v]; i = 0
                for q in f: w = part_[i:i + len(q)]; i += len(q); F.append(tuple(x + k for x in (q[::-1] if neg else q))); UU.append(w[::-1] if neg else w); M.append(m)
        me = bpy.data.meshes.new('low'); me.from_pydata(V, [], F); w = me.uv_layers.new(name='UVMap'); w.data.foreach_set('uv', np.clip(np.concatenate(UU), 0, 1).astype(np.float32).ravel()); me.polygons.foreach_set('material_index', M); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('low', me); put(o, mat, detail=False)
        if s.glow: me.materials.append(s.glow)
        o['uvkeep'] = True; o['low'] = True; return o


_copy = forge.copy
def _skip(o, *a, **k):                                                                 # the small model is not baked onto itself
    if not o.get('low'): return _copy(o, *a, **k)
    q = bpy.data.objects.new('none', bpy.data.meshes.new('none')); bpy.context.scene.collection.objects.link(q); return q


def done(name, low, mat, tex=448, tris=3500, **k):
    low.build(mat, tex); forge.copy = _skip
    try: return finish(name, tris=tris, tex=tex, **{**dict(cull=False, sharp=46, cage=.005, ao=.62, q=76, nor=400), **k})
    finally: forge.copy = _copy


# ------------------------------------------------------------------ what they are made of
SAND = '#a98d64'
def radius(n): s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return n.math('SQRT', n.add(n.mul(s.outputs[1], s.outputs[1]), n.mul(s.outputs[2], s.outputs[2]))), s.outputs[0]


def rub(color='#4a4846', r=.3, bead=.2, dusty=.32, white=None, groove=.15, **k):
    """rubber: sand in the hollows, near the tread and at the rim. white: (from, to, colour) a light ring between two radii on the outer wall"""
    def coat(n, c, ro, me, m):
        q, x = radius(n)
        if white: w = n.mul(n.mul(n.step(q, white[0] - .0006, white[0] + .0006), n.sub(1., n.step(q, white[1] - .0006, white[1] + .0006))), n.step(x, 0., .01)); stain = n.mix(n.step(n.add(m['mid'], n.mul(m['big'], .6)), .55, 1.05), lin(white[2]), tuple(v * f for v, f in zip(lin(white[2]), (.62, .52, .38)))); c = n.mix(w, c, n.mix(n.mul(m['cavity'], .8), stain, lin('#6d5c42'))); 
        d = n.add(n.mul(m['cavity'], n.lerp(n.step(q, r - .035, r - .022), 1.1, groove)), n.add(n.mul(n.step(q, r - .035, r - .004), .10), n.mul(n.sub(1., n.step(q, bead, bead + .022)), .35))); d = n.clamp(n.mul(n.step(n.add(d, n.mul(n.sub(n.add(m['mid'], n.mul(m['big'], .7)), .85), 1.1)), -.05, 1.), dusty)); return n.mix(d, c, lin(SAND)), n.lerp(d, ro, .96), me
    return surface('rubber', **{**dict(color=color, rough=.80, bump=.18, wear=.12, worn='#6a665f', worn_metal=0., worn_rough=.9, dirt=.25, dirt_color='#33291e', scratch=.12, blotch=.3, soft=.0012, coat=coat), **k})


def rimpaint(color, dusty=.4, r=.19, **k):
    """paint on a rim: sand lies in the corners and at the edge"""
    def coat(n, c, ro, me, m): d = n.clamp(n.mul(n.step(n.add(n.mul(m['cavity'], 1.1), n.mul(n.sub(n.add(m['mid'], n.mul(m['big'], .8)), .9), .9)), .05, 1.), dusty)); return n.mix(d, c, lin(SAND)), n.lerp(d, ro, .95), n.lerp(d, me, 0.)
    return paint('rim', **{**dict(color=color, rough=.45, rust=.12, dirt=.28, wear=.2, worn='#7d776e', worn_metal=.6, coat=coat), **k})


def inner(color='#453f38', **k): return paint('inner', **{**dict(color=color, rough=.85, rust=.12, rust_color='#4a2d1c', dirt=.6, dirt_color='#2a2118', wear=.1, scratch=.1), **k})


# ------------------------------------------------------------------ pieces most of them have
def nuts(low, n, r, x, rad, mat, h=None, a0=0., stud=True, seat=None, k=1.):
    """wheel nuts with the end of the bolt showing"""
    h = h or rad * 1.5; o = []
    for i in range(n):
        a = a0 + TAU * i / n; c = P3(x, r, a); o.append(cyl(rad * 1.25, h * .22, (x + h * .08, c[1], c[2]), mat, 'x', 18, rad * .12)); t = cyl(rad, h, (x + h * .5, c[1], c[2]), mat, 'x', 6, rad * .10, top=rad * .93, bseg=2, rot=(-math.degrees(a) + (i * 37) % 60, 0, 0)); t.rotation_mode = 'XYZ'; t.matrix_world = Matrix.Translation((x + h * .5, c[1], c[2])) @ Matrix.Rotation(-a, 4, 'X') @ Matrix.Rotation(PI / 2, 4, 'Y')
        if stud: cyl(rad * .5, h * .5, (x + h * 1.05, c[1], c[2]), mat, 'x', 12, rad * .08)
        if seat: spin_at(seat, a, r)
    m = lambda i, xx, q: (xx, r + q * cos(TAU * i / 6), q * sin(TAU * i / 6)); V = [m(i, x - .001, rad) for i in range(6)] + [m(i, x + h, rad * .95) for i in range(6)]; V = [(p[0], p[2], p[1]) for p in V]; F = [(j, (j + 1) % 6, (j + 1) % 6 + 6, j + 6) for j in range(6)] + [tuple(range(6, 12))]; F = [f[::-1] for f in F] if (Vector(V[7]) - Vector(V[6])).cross(Vector(V[8]) - Vector(V[7])).x < 0 else F
    low.raw(V, F, [turn(a0) @ c for c in round_(n)], k)


def valve(low, x, r, a, mat, cap, l=.026, tilt=.35):
    """rubber stem, brass, a cap"""
    d = Vector((cos(tilt), -sin(tilt) * sin(a), -sin(tilt) * cos(a))); p = Vector(P3(x, r, a)); q = lambda k: tuple(p + d * l * k); tube([q(-.2), q(.45), q(.62)], .0044, mat, 10, 3, smooth=False, radii=[1.25, 1, .7]); tube([q(.5), q(.98), q(1.)], .0038, cap, 12, 2, smooth=False, radii=[1, 1, .7])
    u = d.orthogonal().normalized(); w = d.cross(u); ringq = lambda k, s: [tuple(p + d * l * k + (u * cos(TAU * i / 6) + w * sin(TAU * i / 6)) * s) for i in range(6)]; V, F = sleeve([ringq(-.2, .0056), ringq(.5, .0046), ringq(1., .0040)]); F.append(tuple(range(12, 18)))
    if (Vector(V[1]) - Vector(V[0])).cross(Vector(V[7]) - Vector(V[1])).dot(Vector(V[0]) - p) < 0: F = [f[::-1] for f in F]
    low.raw(V, F, None, .8)


def weight(sec_x, r, a, l, mat):
    """a balance weight clipped over the edge of the rim"""
    n = 8; A = [a + (i / n - .5) * l / r for i in range(n + 1)]; V, F = loft([[P3(sec_x + .0005, r - .010, b), P3(sec_x + .0035, r - .009, b), P3(sec_x + .0040, r - .002, b), P3(sec_x + .001, r + .0015, b)] for b in A]); return bevel(mesh(V, F, mat), .0008)


def disc_fine(xf, r1, r2, holes, lip, mat, fine=.006, seg=120):
    """fine ring of sheet with holes; lip: how the edge of a hole runs: [(outwards from the hole, x)], from the sheet to its back"""
    V, F = plate(xf, r1, r2, seg, seg, [grow(h, lip[0][0]) for h in holes], fine); mesh(V, F, mat)
    for h in holes: V, F = sleeve([[(xf(math.hypot(*p)) + dx, *p) for p in grow(h, d)] for d, dx in lip], True); mesh(V, F, mat)


def interp(pts): r = [p[1] for p in pts]; x = [p[0] for p in pts]; return lambda q: float(np.interp(q, r, x))


def side_low(low, sec, ts, seg, cut_, k=1., rep=4, kin=.5, kt=1.15):
    """outer wall as one piece, tread and inner wall in repeats. ts: places along the section from the bead inwards to the middle; cut_: where the tread begins. kt < 1: the ground between lugs; the number of pitches must then divide by rep, or bare ground is taken from under a lug and is black"""
    p = lambda t: tuple(float(v) for v in sec.at(t)); out = [t for t in ts if t >= cut_]; mid = [t for t in ts if t <= cut_]; mid = mid + [-t for t in mid[::-1] if t > 0]; low.lathe([p(t) for t in sorted(out, reverse=True)], seg, k); low.wrap([p(t) for t in sorted(mid, reverse=True)], seg, rep, k * kt, kt >= 1); o = sorted(out); low.wrap([p(-t) for t in (o if len(o) < 5 else [*o[:3], o[-1]])], seg, rep, k * kin)


def solidm(low, secs, copies, mat, bev=.002, k=1., fine=None):
    """a spoke: sections from the hub outwards, both ends buried"""
    def go(S):
        V, F = loft(S); return V, [f[::-1] for f in F] if sum(Vector(V[f[0]]).dot(Vector(V[f[i]]).cross(Vector(V[f[i + 1]]))) for f in F for i in range(1, len(f) - 1)) < 0 else F
    V, F = go(secs); low.raw(V, F[:-2], copies, k); V, F = go(fine or secs)
    with detail(): [bevel(mesh([c @ Vector(v) for v in V], F, mat), bev, 3) for c in copies]


def bar(r, x, w, d, front=.7, a=0., ch=0.):
    """section of a spoke that stands upright at angle a: w wide, d deep, its face at x and front times as wide. ch: bevelled edges"""
    l = [(-w / 2 * front, x), (w / 2 * front, x)] + ([(w / 2, x - ch), (w / 2, x - d), (-w / 2, x - d), (-w / 2, x - ch)] if ch else [(w / 2, x - d), (-w / 2, x - d)]); return [tuple(turn(a) @ Vector((q, s, r))) for s, q in l]


def road(sec, r, N, grooves, amp=.003, depth=.006, wide=.003, sipes=(), side=None, rings=()):
    """a road tread, N pitches: zigzag grooves at these places, sipes from |t| to |t|, side: cuts over the shoulder, rings: raised lines on the wall (radius, half width, height)"""
    def h(T, A):
        s = (A * N / TAU) % 1; z = np.abs(s * 2 - 1) * 2 - 1; g = np.zeros_like(T); a = np.abs(T); u = TAU * r / N; e = np.minimum(s, 1 - s) * u; m = np.abs(s - .5) * u
        for c in grooves: g = np.maximum(g, 1 - smooth(np.abs(T - c - z * amp), wide * .7, wide * 1.3))
        for p, q in sipes: g = np.maximum(g, .6 * (1 - smooth(m, .0007, .0016)) * smooth(a, p, p + .002) * (1 - smooth(a, q - .002, q)))
        if side: g = np.maximum(g, .85 * (1 - smooth(e, .0018, .0036)) * smooth(a, side[0], side[0] + .004) * (1 - smooth(a, side[1] - .006, side[1])))
        return ringed(sec, T, rings) - depth * g
    return h


def ringed(sec, T, rings): q = sec.at(T)[1]; return sum((k * (1 - smooth(np.abs(q - c), w, w + .0012)) for c, w, k in rings), np.zeros_like(T))


def knobs(low, sec, mat, lugs, n, r, words=(), rings=(), wall=.004, k=1., nth=1200, step=.0019):
    """a tyre with lugs of real geometry"""
    with detail(): tyre(sec, mat, lugs_height(lugs, n, r, wall, lambda T, A: ringed(sec, T, rings)), nth, step); [letters(*w[:4], sec, mat, *w[4:]) for w in words]
    low.lugs(sec, lugs, n, r, k, wall * .75)


def flip(L): return [(-t, a, b, h) for t, a, b, h in L[::-1]]
def shift(L, d): return [(t, a + d, b + d, h) for t, a, b, h in L]


def lip(R, x): return [(x - .018, R - .009), (x - .009, R - .0055), (x - .007, R + .0045), (x - .001, R + .0085), (x, R + .0105), (x - .0045, R + .0115)]
def lip_low(R, x): return [(x - .009, R - .0055), (x - .0065, R + .005), (x, R + .010), (x - .004, R + .012)]
def back(l): return [(-x, r) for x, r in l[::-1]]
def lip_back(R, x): return [(-(x - .003), R + .0115), (-(x - .001), R + .0085), (-(x - .009), R - .0055)]


def well(low, R, x, disc, mat, bk, seg=48, x2=None, k=.9):
    """the rim on both sides of a disc that ends at disc = (x, radius)"""
    x2 = x2 or x; f = [disc, (disc[0] + .008, R - .0225), (x - .0245, R - .0185)]; b = [(-(x2 - .0285), R - .019), (disc[0], R - .024), (disc[0] - .004, disc[1])]
    with detail(): spin(fil(f + lip(R, x), .0025), mat); spin(fil(back(lip(R, x2)) + b, .003), bk)
    low.lathe([disc, (x - .0245, R - .0185)] + lip_low(R, x), seg, k); low.wrap(lip_back(R, x2) + [b[0], b[2]], seg, 4, .42)


def open_well(low, R, x, mat, bk, seg=48, x2=None, k=.6, polished=None):
    """the rim behind spokes: open from side to side"""
    x2 = x2 or x; m = [(-(x2 - .030), R - .019), (x - .034, R - .019)]
    with detail(): spin(fil(back(lip(R, x2)) + [m[0], (0, R - .019)], .003), bk); spin(fil([(0, R - .019), m[1]] + lip(R, x), .003), polished or mat)
    low.wrap(lip_back(R, x2) + [m[0], (0, R - .019)], seg, 4, .42); low.wrap([(0, R - .019), m[1]] + lip_low(R, x), seg, 2, k)


def pan(low, pts, mat, bk, hr=None, holes=(), holes_low=(), n0=16, n1=28, n2=40, r=.005, th=.004, rep=1):
    """the disc of a pressed wheel, from the hub to the rim. hr: from which radius to which there are holes; holes_low: the same with few corners, evenly round"""
    xf = interp(pts); a, b = pts[0][1], pts[-1][1]; m = hr or (b, b); q = [p for p in pts if p[1] <= m[0] + 1e-6]
    with detail():
        spin(fil(q, r), mat, 128)
        if hr: disc_fine(xf, hr[0], b, holes, [(.0045, 0), (.003, -.0004), (.0012, -.0016), (0, -.0038), (0, -.0070)], mat)
        V, F = plate(lambda u: xf(u) - th, a, b, 60, 120, holes_low, .007, True); mesh(V, F, bk); spin([(pts[0][0] - th, a), (pts[0][0] - .016, a), (pts[0][0] - .016, 0)], bk, 48)
    if hr:
        low.lathe(q, n1); V, F = plate(xf, hr[0], b, n1, n2, holes_low); low.face(V, F); n = len(holes_low); h = holes_low[0]; V, F = sleeve([[(xf(math.hypot(*p)) + .0005, *p) for p in h], [(xf(math.hypot(*p)) - th - .0005, *p) for p in h]], True); low.raw(V, F, round_(n), .7)
    else: low.lathe(q, n1)
    V, F = plate(lambda u: xf(u) - th, a, b, n0, n1, holes_low, 0, True); low.face(V, F, None, .42); low.lathe([(pts[0][0] - th, a), (pts[0][0] - .016, a), (pts[0][0] - .016, 0)], n0, .35)


def lathed(low, pts, mat, seg=24, r=.0015, k=1., fine=96, lo=None):
    """a turned piece in both models"""
    with detail(): spin(fil(pts, r), mat, fine)
    low.lathe(lo or pts, seg, k)


def holes(n, rc, rad, k=40, a0=0., sx=1.): return [poly((rc, TAU * i / n + a0), rad, k, 0., sx) for i in range(n)]


# ------------------------------------------------------------------ the wheels
@thing
def wheelPlain():
    low = Low(); tr = rub(r=.30, bead=.198); rp = rimpaint('#9b978d', rust=.12); st = steel(color='#8d8a84', rust=.25, dirt=.5); bk = inner(); sec = Sec([(0, .300), (.040, .2990), (.062, .2955), (.075, .286), (.083, .264), (.085, .246), (.082, .226), (.075, .207), (.068, .196)])
    with detail():
        tyre(sec, tr, road(sec, .30, 60, (-.036, -.0125, .0125, .036), .0036, .0066, .0034, ((.017, .030), (.042, .062)), (.052, .080), ((.268, .0012, .0009), (.264, .0008, .0007), (.219, .001, .0009), (.2045, .0022, .0018))))
        letters('PLAIN', .024, .240, 0, sec, tr, .0013, .0007); letters('6.50 - 15', .016, .240, PI, sec, tr, .0011); letters('4 PLY  TUBE TYPE', .008, .240, PI / 2, sec, tr, .0008, .0001); letters('MAX LOAD 410 KG', .008, .240, -PI / 2, sec, tr, .0008, .0001)
    side_low(low, sec, [sec.of(.197), sec.of(.222), sec.of(.250), sec.of(.274), .066, .036, 0], 48, .066)
    pan(low, [(.030, .030), (.030, .073), (.046, .090), (.0465, .099), (.0305, .112), (.0225, .150), (.0145, .163)], rp, bk, (.112, .163), holes(5, .1345, .0195, 40), holes(5, .1345, .0195, 10), 14)
    well(low, .19, .0745, (.0145, .163), rp, bk); lathed(low, [(.0585, 0), (.055, .022), (.036, .029), (.030, .031)], st, 14)
    with detail(): nuts(low, 5, .0535, .0300, .0105, st, .015); valve(low, .036, .158, .31, rubber(color='#2b2a29'), brass()); weight(.0735, .1985, 2.2, .035, steel(color='#7c7d80', metal=.6, rough=.55))
    done('wheelPlain', low, tr)


@thing
def wheelCrumb():
    low = Low(); tr = rub(r=.23, bead=.134, white=(.156, .203, '#d6cbb0')); rp = rimpaint('#cfc6ae', rust=.1); ch = chrome(rust=.12, dirt=.4); st = steel(rust=.2); bk = inner(); sec = Sec([(0, .230), (.028, .2292), (.043, .226), (.052, .2185), (.058, .200), (.060, .182), (.057, .162), (.050, .144), (.045, .134)])
    with detail():
        tyre(sec, tr, road(sec, .23, 52, (-.022, 0, .022), .0028, .005, .0026, ((.006, .017),), (.032, .056), ((.2045, .0008, .0011), (.1545, .0008, .0011), (.143, .0018, .0014))), 1000, .0016)
        letters('CRUMB', .009, .1487, 0, sec, tr, .0008, .0002); letters('4.40 - 10', .009, .1487, PI, sec, tr, .0008, .0002)
    side_low(low, sec, [sec.of(.135), sec.of(.158), sec.of(.182), sec.of(.204), .049, .027, 0], 44, .049)
    pan(low, [(.034, .040), (.034, .050), (.028, .056), (.028, .078), (.018, .091), (.013, .100)], rp, bk, None, (), (), 14, 30)
    well(low, .127, .0515, (.013, .100), rp, bk, 44); lathed(low, [(.0615, 0), (.0600, .014), (.0545, .030), (.0445, .040), (.0385, .044), (.0345, .0455)], ch, 24, .004, 1.1)
    with detail(): nuts(low, 3, .0665, .028, .0085, st, .012, k=1.); valve(low, .030, .096, .5, rubber(color='#2b2a29'), brass(), .022); text('c', .030, (.0616, 0, 0), ch, 'x', .0008, bold=.0008); weight(.0505, .1355, 2.6, .025, steel(color='#7c7d80', metal=.6, rough=.55))
    done('wheelCrumb', low, tr)


@thing
def wheelPillow():
    low = Low(); tr = rub(r=.34, bead=.20, white=(.2085, .309, '#d8ccab'), scratch=.2); rp = rimpaint('#c0b390', rust=.12); ch = chrome(rust=.16, dirt=.45); bk = inner(); red = paint('stripe', color='#8c3a2c', rust=0.); sec = Sec([(0, .340), (.042, .3385), (.068, .333), (.088, .318), (.101, .293), (.105, .270), (.101, .243), (.089, .218), (.079, .200)])
    with detail():
        tyre(sec, tr, road(sec, .34, 64, (-.052, -.031, -.0105, .0105, .031, .052), .003, .006, .0028, ((.014, .027), (.035, .048)), (.066, .100), ((.311, .0010, .0014), (.262, .0010, .0010), (.257, .0010, .0010), (.2075, .0020, .0014))), 1300)
        letters('PILLOW', .022, .283, 0, sec, tr, .0011, .0005); letters('SOFT RIDE', .013, .283, PI, sec, tr, .0010); letters('7.50 - 15', .013, .283, 2.0, sec, tr, .0010); letters('7.50 - 15', .013, .283, -2.0, sec, tr, .0010)
        spin([(.0418, .1455), (.0422, .1465), (.0411, .1500), (.0405, .151)], red)
    side_low(low, sec, [sec.of(.201), sec.of(.230), sec.of(.270), sec.of(.305), .080, .042, 0], 48, .080)
    pan(low, [(.044, .110), (.0445, .138), (.0395, .152), (.026, .163)], rp, bk, None, (), (), 14, 32)
    well(low, .19, .0835, (.026, .163), rp, bk); lathed(low, [(.0905, 0), (.0905, .024), (.0850, .030), (.0830, .048), (.0660, .066), (.0610, .078), (.0680, .094), (.0705, .110), (.0640, .126), (.0520, .1350), (.0440, .1365)], ch, 30, .006, lo=[(.0905, 0), (.0905, .024), (.0835, .038), (.0615, .074), (.0705, .105), (.0640, .126), (.0440, .1365)])
    with detail(): valve(low, .046, .154, .5, rubber(color='#2b2a29'), brass(), .03); text('P', .034, (.0908, 0, 0), red, 'x', .0008, bold=.001); weight(.0825, .1985, 2.4, .035, steel(color='#7c7d80', metal=.6, rough=.55))
    done('wheelPillow', low, tr)


@thing
def wheelLick():
    low = Low(); tr = rub('#434140', r=.31, bead=.223, dusty=.28, groove=.5); al = steel(color='#b6b6b2', rough=.36, dirt=.5, scratch=.6); po = chrome(color='#bdbdba', rough=.22, dirt=.4); dk = steel(color='#807e7a', rough=.6, dirt=.7); st = darksteel(); sec = Sec([(0, .310), (.080, .3095), (.110, .306), (.126, .295), (.134, .276), (.135, .262), (.131, .245), (.124, .231), (.117, .222)])
    def h(T, A):
        y = ringed(sec, T, ((.284, .0008, .0008), (.2315, .0020, .0018))) + .0006 * (1 - smooth(np.abs(T), .0006, .0014)); a = (A + TAU / 48) % (TAU / 24) - TAU / 48
        for c in (-.082, -.041, .041, .082): y -= .003 * (1 - smooth(np.hypot(T - c, a * .31), .0028, .0042))                      # holes to see the wear by
        return y
    with detail(): tyre(sec, tr, h, 1200, .0022); letters('LICK', .026, .258, 0, sec, tr, .0011, .001); letters('LICK', .026, .258, PI, sec, tr, .0011, .001); letters('10.0 / 24 - 17', .011, .258, PI / 2, sec, tr); letters('SOFT 3', .011, .258, -PI / 2, sec, tr)
    side_low(low, sec, [sec.of(.223), sec.of(.244), sec.of(.270), sec.of(.293), .106, .070, 0], 48, .106)
    open_well(low, .2145, .124, al, dk, 48, polished=po, k=.75)
    for s in (-1, 1): solidm(low, [bar(.034, .066, .015, .030, .7, s * .20), bar(.110, .058, .012, .026, .65, s * .165), bar(.198, .050, .013, .030, .7, s * .185)], round_(5), al, .0018)
    lathed(low, [(.070, .022), (.071, .046), (.066, .054), (.030, .056), (.018, .050), (.018, 0)], al, 24, .003); lathed(low, [(.0800, 0), (.0795, .015), (.0770, .019), (.069, .021)], po, 16)
    with detail(): nuts(low, 5, .036, .0705, .0065, st, .011, PI / 5); valve(low, .060, .188, PI / 5, st, brass(), .024); weight(.122, .222, 2.3, .03, steel(color='#7c7d80', metal=.6, rough=.55))
    done('wheelLick', low, tr)


@thing
def wheelCarter():
    low = Low(); w1 = timber(color='#b98d60', grain='z', dirt=.3, wear=.35, own=.12, blotch=.3); w2 = timber(name='felloe', color='#ad8358', grain='y', dirt=.3, wear=.4, own=.12, blotch=.3); ir = castiron(color='#55504a', rust=.26, worn='#96908a', wear=.5); dk = paint('gap', color='#2a2119', rust=0., wear=0.)
    lathed(low, [(-.031, .298), (.031, .298)], w2, 48, k=.5)
    with detail(): spin(fil([(.031, .298), (.031, .3565), (.034, .357)], .003), w2); spin(fil([(-.034, .357), (-.031, .3565), (-.031, .298)], .003), w2); spin(fil([(.031, .3560), (.0385, .3565), (.040, .360), (.039, .3685), (.034, .370), (-.034, .370), (-.039, .3685), (-.040, .360), (-.0385, .3565), (-.031, .3560)], .0015), ir)
    low.lathe([(.031, .298), (.031, .3560), (.040, .3575)], 48); low.wrap([(.040, .3575), (.0385, .369), (0, .3703), (-.0385, .369), (-.040, .3575)], 48, 4); low.wrap([(-.040, .3575), (-.031, .3560), (-.031, .298)], 48, 4, .7)
    f = lambda r, w, d: [tuple((d / 2 * sin(b), w / 2 * cos(b), r)) for b in [TAU * (i + .5) / 6 for i in range(6)]]; g = lambda r, w, d: [tuple((d / 2 * sin(b), w / 2 * cos(b), r)) for b in [TAU * (i + .5) / 18 for i in range(18)]]; q = [(.052, .026, .046), (.085, .034, .046), (.200, .032, .038), (.300, .029, .034)]
    solidm(low, [f(*a) for a in q], round_(12), w1, 0, 1., [g(*a) for a in q])
    nave = [(.050, 0), (.050, .013), (.053, .015), (.053, .030), (.049, .036), (.044, .042), (.040, .050), (.032, .054), (.024, .061), (-.024, .061), (-.034, .052), (-.040, .044), (-.040, 0)]
    with detail(): spin(fil(nave[3:], .002), w1, 96); spin(fil([(.040, .016), (.052, .017), (.054, .021), (.054, .030), (.049, .037), (.044, .038)], .001), ir, 96); [spin(fil([(x + .007, .050), (x + .007, z), (x - .006, z + .004 * s), (x - .006, .050)], .001), ir, 96) for x, z, s in ((.028, .0595, .6), (-.026, .0620, -1.2))]; spin(fil([(.050, 0), (.050, .009), (.046, .0145), (.040, .0165)], .002), ir, 64); cyl(.0075, .012, (.052, 0, 0), ir, 'x', 6, .0008)
    low.lathe([(.056, 0), (.050, .010), (.045, .016), (.053, .019), (.053, .031), (.041, .048), (.034, .053), (.034, .061), (.022, .063), (-.020, .062), (-.032, .062), (-.040, .046), (-.040, 0)], 22, .9)
    with detail():
        for i in range(6):                                                                 # six pieces of wood make the rim: joints, dowels, bolts, a strap over one
            a = TAU * (i + .25) / 6
            for s in (-1, 1): o = boxy((.0012, .0016, .055), (s * .0312, 0, .327), dk, r=0); o.matrix_world = turn(a).to_4x4() @ o.matrix_basis
            o = boxy((.066, .0016, .0012), (0, 0, .2978), dk, r=0); o.matrix_world = turn(a).to_4x4() @ o.matrix_basis
            for d in (-.10, .10):
                for s in (-1, 1): c = P3(s * .0314, .335, a + d); cyl(.0055, .0024, c, ir, 'x', 14, .0008)
                c = P3(0, .3702, a + d); o = cyl(.006, .0012, (0, 0, .3703), ir, 'z', 14, .0004); o.matrix_world = turn(a + d).to_4x4() @ o.matrix_basis
        o = boxy((.0668, .034, .062), (0, 0, .328), ir, r=.002); o.matrix_world = turn(TAU * 1.25 / 6).to_4x4() @ o.matrix_basis
    done('wheelCarter', low, w1, cage=.004)


@thing
def wheelHalo():
    low = Low(); tr = rub(r=.33, bead=.253, dusty=.32); wh = paint('shell', color='#d3d8d5', rough=.30, rust=0., wear=.14, worn='#8e9290', worn_metal=0., dirt=.32, scratch=.3); dk = plastic(color='#26282a', dust=0.); st = steel(rough=.3); bk = inner('#4a4c4c', rust=.05); li = paint('light', color='#8ff5df', rough=.25, wear=0., dirt=0., rust=0., scratch=0., blotch=0.); sec = Sec([(0, .330), (.050, .3285), (.071, .324), (.083, .314), (.089, .298), (.090, .287), (.087, .270), (.081, .257), (.076, .250)])
    with detail():
        tyre(sec, tr, road(sec, .33, 76, (-.028, 0, .028), 0., .006, .0045, ((.008, .022), (.034, .052)), (.045, .074), ((.3015, .0012, .0011), (.261, .0018, .0014))), 1300); letters('HALO', .016, .281, 0, sec, tr, .0010, .0005); letters('175 - 19', .012, .281, PI, sec, tr); letters('TUBELESS', .010, .281, PI / 2, sec, tr); letters('TUBELESS', .010, .281, -PI / 2, sec, tr)
    side_low(low, sec, [sec.of(.251), sec.of(.268), sec.of(.287), sec.of(.307), .066, .036, 0], 52, .066)
    dome = [(.1040, 0), (.1035, .030), (.1010, .080), (.0960, .130), (.0890, .180), (.0800, .2180), (.0720, .2350)]; xf = lambda q: float(np.interp(q, [p[1] for p in F0], [p[0] for p in F0])); F0 = fil(dome, .03, 8)
    lathed(low, [*dome, (.0670, .2370), (.0670, .2400), (.0730, .2420), (.0785, .2490), (.0770, .2555)], wh, 52, .004, 1., 180); low.wrap(lip_back(.2425, .080) + [(-.050, .223), (.040, .222)], 52, 4, .4); low.lathe([(.040, .222), (.050, .10), (.050, 0)], 26, .35)
    with detail():
        spin([(.0666, .2365), (.0676, .2370), (.0676, .2402), (.0666, .2405)], dk); spin(fil(back(lip(.2425, .080)) + [(-.050, .2235), (.040, .222)], .003), bk); spin([(.040, .222), (.050, .10), (.050, 0)], bk)
        def arc(r1, r2, a1, a2, dx, m, n=90): q = [(xf(r1) - .001, r1), (xf(r1) + dx, r1 + .001), (xf((r1 + r2) / 2) + dx, (r1 + r2) / 2), (xf(r2) + dx, r2 - .001), (xf(r2) - .001, r2)]; A = np.linspace(a1, a2, n)[None].repeat(len(q), 0); return grid(np.array([p[0] for p in q])[:, None].repeat(n, 1), np.array([p[1] for p in q])[:, None].repeat(n, 1), A, m, False)
        arc(.155, .191, -.95, .95, .0006, dk); arc(.1615, .1845, -.905, .905, .0014, li); [arc(.1615, .1845, b - .004, b + .004, .0017, dk, 4) for b in (-.45, 0., .45)]                      # the light: a long lens in a black frame
        spin([(xf(.0), 0), (xf(.021) + .0005, .021), (xf(.022), .0222)], dk, 64); cyl(.0185, .003, (.1040, 0, 0), st, 'x', 40, .0008); cyl(.008, .0012, (.1060, 0, 0), dk, 'x', 6, 0); [arc(.0595, .0612, b, b + 1.9, .0003, dk) for b in (.3, 2.4, 4.5)]; [arc(.0625, .2300, b - .0025, b + .0025, .0003, dk, 4) for b in (1.25, 2.4, TAU - 1.25, TAU - 2.4)]; [cyl(.004, .0012, P3(xf(.214) + .0004, .214, b), st, 'x', 14, .0003) for b in (PI / 3, PI, -PI / 3)]; arc(.196, .212, 2.55, 2.64, .0004, dk); arc(.1968, .2112, 2.555, 2.635, .0009, wh)
    low.glow = glow(color='#8dfbe6'); V, F = [], []; n = 14
    for i in range(n + 1): a = -.905 + 1.81 * i / n; V += [P3(xf(.1615) + .0028, .1615, a), P3(xf(.1845) + .0028, .1845, a)]
    for i in range(n): F.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
    low.add(V, F, [[(V[i][1], V[i][2]) for i in f] for f in F], None, .05, 1); done('wheelHalo', low, tr)


@thing
def wheelMudlark():
    low = Low(); R, r = .205, .39; tr = rub(r=r, bead=.21, dusty=.42, groove=1.); rp = rimpaint('#94703e', rust=.12); st = steel(color='#8d8a84', rust=.25, dirt=.5); bk = inner(); sec = Sec([(0, .3765), (.055, .3750), (.088, .3680), (.108, .3520), (.123, .3250), (.125, .3000), (.119, .2650), (.104, .2350), (.094, .2130)]); n = 20
    c = [(.006, -.046, .022, .0135), (.050, -.026, .042, .0135)]; e = [(.060, -.034, .034, .0140), (.098, -.036, .036, .0140), (.136, -.026, .026, .0045)]
    knobs(low, sec, tr, [c, shift(e, .058), shift(flip(c), .061), shift(flip(e), -.006)], n, r, [('MUDLARK', .024, .272, 0, .0013, .0007), ('9.00 - 16', .016, .272, PI, .0012), ('6 PLY', .012, .272, PI / 2), ('6 PLY', .012, .272, -PI / 2)], ((.305, .0014, .0014), (.298, .0010, .0010), (.236, .0012, .0012), (.222, .0024, .002)))
    side_low(low, sec, [sec.of(.213), sec.of(.246), sec.of(.295), sec.of(.340), .092, 0], 40, .092, kt=.6)
    pan(low, [(.026, .046), (.026, .084), (.038, .100), (.036, .110), (.016, .132), (.008, .164), (.004, .178)], rp, bk, (.132, .178), holes(8, .1535, .0125, 32, 0, 1.35), holes(8, .1535, .0125, 8, 0, 1.35), 14, 28)
    well(low, R, .1035, (.004, .178), rp, bk, 40); lathed(low, [(.078, 0), (.078, .020), (.074, .029), (.058, .031), (.056, .040), (.026, .042), (.026, .047)], st, 18, .002)
    with detail(): nuts(low, 8, .0655, .026, .0100, st, .016); [cyl(.004, .004, P3(.0575, .0355, TAU * i / 6), st, 'x', 6, .0004) for i in range(6)]; boxy((.004, .034, .007), (.0785, 0, 0), paint(color='#9c3324'), r=.0015); valve(low, .020, .172, .39, rubber(color='#2b2a29'), brass(), .03); weight(.1025, .2135, 2.2, .04, steel(color='#7c7d80', metal=.6, rough=.55))
    done('wheelMudlark', low, tr)


@thing
def wheelGrubber():
    low = Low(); R, r = .243, .47; tr = rub(r=r, bead=.25, dusty=.48, groove=1.); rp = rimpaint('#bfa52c', rust=.16, wear=.25); st = steel(color='#7d7a74', rust=.35, dirt=.55); bk = inner(); sec = Sec([(0, .4440), (.070, .4415), (.112, .4310), (.136, .4120), (.146, .3800), (.148, .3500), (.143, .3100), (.131, .2760), (.121, .2520)]); n = 16
    e = [(-.014, -.050, -.012, .0265), (.050, -.018, .020, .0265), (.118, .022, .064, .0270), (.168, .044, .084, .0100)]
    knobs(low, sec, tr, [e, shift(flip(e), .5 * TAU * r / n)], n, r, [('GRUBBER', .028, .318, 0, .0015, .0009), ('12.4 - 19', .018, .318, PI, .0013), ('TRACTION', .013, .318, PI / 2), ('TRACTION', .013, .318, -PI / 2)], ((.356, .0014, .0014), (.279, .0014, .0014), (.264, .0026, .0022)), .006, .9, 1400, .0022)
    side_low(low, sec, [sec.of(.252), sec.of(.290), sec.of(.350), sec.of(.400), .110, 0], 44, .110, kt=.5)
    pan(low, [(.006, .050), (.006, .108), (.022, .124), (.022, .136), (-.004, .160), (-.014, .216)], rp, bk, (.160, .216), holes(4, .186, .015, 32, PI / 4, 1.6), holes(4, .186, .015, 10, PI / 4, 1.6), 16, 32)
    well(low, R, .1305, (-.014, .216), rp, bk, 44); lathed(low, [(.050, 0), (.050, .024), (.040, .036), (.012, .044), (.006, .052)], st, 18, .002)
    with detail(): nuts(low, 8, .083, .006, .0125, st, .019); cyl(.009, .010, (.054, 0, 0), st, 'x', 6, .001); valve(low, .004, .208, .4, rubber(color='#2b2a29'), brass(), .034)
    done('wheelGrubber', low, tr, cage=.006)


@thing
def wheelSpoke():
    low = Low(); r = .31; tr = rub(r=r, bead=.215, dusty=.5, groove=1.); ch = chrome(color='#a9a59c', rust=.3, dirt=.5, rough=.25); al = castalu(color='#827d75'); sp = steel(name='wire', color='#a19d94', rust=0., dirt=.35); st = steel(color='#96928a', rust=.2); sec = Sec([(0, .2985), (.018, .2960), (.034, .2875), (.044, .2720), (.0465, .2560), (.043, .2380), (.034, .2230), (.026, .2150)]); n = 32
    c = [(-.013, -.013, .013, .0118), (.013, -.013, .013, .0118)]; e = [(.018, -.013, .011, .0125), (.047, -.010, .008, .0110)]; u = TAU * r / n
    knobs(low, sec, tr, [c, shift(e, u / 2), shift(flip(e), u / 2)], n, r, [('SPOKE', .013, .246, 0, .0010, .0004), ('3.50 - 17', .011, .246, PI, .0009), ('TUBE TYPE', .008, .246, PI / 2), ('TUBE TYPE', .008, .246, -PI / 2)], ((.232, .001, .001), (.226, .001, .001)), .003, 1.15, 1200, .0016)
    side_low(low, sec, [sec.of(.215), sec.of(.236), sec.of(.262), .036, 0], 48, .036, kt=.6)
    rim = [(-.0260, .2160), (-.0285, .2130), (-.0265, .2080), (-.0170, .2040), (-.0085, .1975), (.0085, .1975), (.0170, .2040), (.0265, .2080), (.0285, .2130), (.0260, .2160)]
    with detail(): spin(fil(rim, .0025), ch)
    low.wrap([rim[0], rim[2], rim[4], rim[5], rim[7], rim[9]], 48, 2, .9)
    lathed(low, [(.1040, 0), (.1040, .0075), (.0500, .0085), (.0480, .0140), (.0410, .0160), (.0400, .0460), (.0350, .0480), (.0300, .0460), (.0260, .0290), (-.0080, .0330), (-.0110, .0780), (-.0150, .0820), (-.0380, .0820), (-.0420, .0780), (-.0430, .0300), (-.0580, .0180), (-.0600, .0085), (-.1040, .0075), (-.1040, 0)], al, 16, .0015, .9, lo=[(.1040, 0), (.1040, .0075), (.0500, .0085), (.0410, .0150), (.0400, .0465), (.0310, .0465), (.0260, .0300), (-.0090, .0330), (-.0130, .0800), (-.0400, .0800), (-.0430, .0250), (-.0600, .0085), (-.1040, .0075), (-.1040, 0)])
    with detail(): [cyl(.0135, .009, (s * x, 0, 0), st, 'x', 6, .0008) for s, x in ((1, .062), (-1, .074))]; [cyl(.0028, .0012, P3(.0405, .0385, TAU * i / 16), st, 'x', 10, .0002) for i in range(16)]
    for i, (x0, r0, b0, a0) in enumerate(((.0385, .040, -.62, 0.), (.0325, .040, .62, 1.), (-.0125, .076, -.42, 2.), (-.0400, .076, .42, 3.))):                      # thirty-two, crossed
        a1 = a0 * TAU / 32; p, q = Vector(P3(x0, r0, a1 + b0)), Vector(P3(.004 if x0 > 0 else -.004, .2000, a1)); d = (q - p).normalized(); v = d.orthogonal().normalized(); w = d.cross(v); f = lambda k, m, z: [tuple(k + (v * cos(TAU * j / m) + w * sin(TAU * j / m)) * z) for j in range(m)]
        solidm(low, [f(p, 3, .0027), f(q, 3, .0027)], round_(8), sp, 0, .8, [f(p, 8, .0021), f(q, 8, .0021)])
        with detail(): [tube([tuple(c @ (q - d * .016)), tuple(c @ q)], .0030, st, 8, 1, smooth=False) for c in round_(8)]
    with detail(): valve(low, 0, .199, TAU / 64, st, brass(), .024, PI / 2 - .01)
    done('wheelSpoke', low, tr, cage=.004)


@thing
def wheelGravel():
    low = Low(); R, r = .207, .33; tr = rub(r=r, bead=.215, dusty=.42, groove=.9); wh = paint('white', color='#d9d4c6', rough=.42, rust=0., wear=.35, worn='#a9a79f', worn_metal=.6, dirt=.5, scratch=.4); dk = paint('inside', color='#8d877a', rust=0., dirt=.8, rough=.75); st = steel(color='#8d8a84', rust=.15); sec = Sec([(0, .3190), (.048, .3180), (.074, .3130), (.088, .3010), (.099, .2800), (.100, .2650), (.095, .2430), (.084, .2260), (.078, .2160)]); n = 24; u = TAU * r / n
    c = [(.004, -.032, .020, .0112), (.036, -.022, .030, .0112)]; e = [(.043, -.026, .026, .0118), (.093, -.022, .022, .0070)]
    knobs(low, sec, tr, [c, shift(e, .043), shift(flip(c), u / 2), shift(flip(e), .043 - u / 2)], n, r, [('GRAVEL', .017, .250, 0, .0012, .0006), ('185 - 16', .013, .250, PI, .0010), ('RALLY', .011, .250, PI / 2), ('RALLY', .011, .250, -PI / 2)], ((.268, .0010, .0011), (.2275, .0020, .0016)), .0035, 1., 1300)
    side_low(low, sec, [sec.of(.216), sec.of(.242), sec.of(.268), sec.of(.292), .074, 0], 48, .074, kt=.6)
    open_well(low, R, .0875, wh, dk)
    solidm(low, [bar(.040, .050, .030, .034, .62, 0, .010), bar(.160, .040, .033, .030, .66, 0, .010), bar(.192, .036, .056, .034, .8, 0, .008)], round_(8), wh, .0025)
    lathed(low, [(.050, .026), (.0545, .030), (.0545, .064), (.047, .070), (.016, .072), (.010, .060), (.010, 0)], wh, 18, .003, lo=[(.0545, .028), (.0545, .064), (.047, .070), (.014, .072), (.010, 0)]); lathed(low, [(.0660, 0), (.0655, .019), (.0620, .0245), (.0500, .0265)], steel(color='#77777a'), 16)
    with detail(): nuts(low, 4, .0465, .0540, .0100, st, .016, PI / 4); valve(low, .046, .183, PI / 8, rubber(color='#2b2a29'), brass(), .026); weight(.0865, .2155, 2.2, .035, steel(color='#7c7d80', metal=.6, rough=.55))
    done('wheelGravel', low, tr)


@thing
def wheelTrail():
    low = Low(); R, r = .213, .41; tr = rub(r=r, bead=.222, dusty=.42, groove=1.); bl = paint('black', color='#4a4c4e', rough=.45, rust=.08, wear=.45, worn='#8b8a86', dirt=.45, dirt_color='#7d6a4c'); dk = paint('inside', color='#35332f', rust=.15, dirt=.7, rough=.8); st = steel(color='#a09d96', rust=.12); sec = Sec([(0, .3930), (.062, .3910), (.098, .3830), (.118, .3660), (.133, .3380), (.135, .3130), (.129, .2780), (.114, .2460), (.102, .2220)]); n = 20; u = TAU * r / n
    c = [(-.034, -.050, .012, .0170), (0, -.036, .036, .0170), (.034, -.012, .050, .0170)]; e = [(.046, -.040, .038, .0180), (.102, -.044, .044, .0185), (.146, -.030, .030, .0060)]
    knobs(low, sec, tr, [c, shift(e, .072), shift(flip(e), -.072)], n, r, [('TRAIL', .027, .283, 0, .0014, .0009), ('10.5 - 16', .017, .283, PI, .0012), ('ALL GROUND', .012, .283, PI / 2), ('ALL GROUND', .012, .283, -PI / 2)], ((.318, .0014, .0014), (.310, .0010, .0010), (.247, .0012, .0012), (.233, .0024, .002)), .005, 1., 1300)
    side_low(low, sec, [sec.of(.223), sec.of(.256), sec.of(.308), sec.of(.352), .100, 0], 44, .100, kt=.6)
    open_well(low, R, .1125, bl, dk, 44)
    solidm(low, [bar(.045, .064, .060, .040, .72, 0, .012), bar(.115, .056, .050, .034, .66, 0, .012), bar(.170, .042, .062, .034, .7, 0, .012), bar(.198, .034, .090, .036, .82, 0, .010)], round_(5), bl, .003)
    lathed(low, [(.060, .036), (.068, .040), (.068, .080), (.058, .088), (.012, .090), (.006, .070), (.006, 0)], bl, 20, .004, lo=[(.068, .036), (.068, .080), (.058, .088), (.010, .090), (.006, 0)]); lathed(low, [(.0920, 0), (.0915, .024), (.0880, .0310), (.0600, .0340)], darksteel(color='#4a4a4c'), 18)
    with detail(): nuts(low, 6, .060, .0675, .0100, st, .017); text('T', .026, (.0922, 0, 0), st, 'x', .0008, bold=.001); valve(low, .046, .189, PI / 5, rubber(color='#2b2a29'), brass(), .028); [cyl(.0032, .003, P3(.1085, .2145, TAU * (i + .5) / 20), st, 'x', 10, .0005) for i in range(20)]
    done('wheelTrail', low, tr, cage=.006)


@thing
def wheelHaul():
    low = Low(); R, r = .287, .56; tr = rub(r=r, bead=.295, dusty=.42, groove=1.); rp = rimpaint('#a9a493', rust=.25); st = steel(color='#8d8a84', rust=.3, dirt=.5); hb = paint('hub', color='#7d3226', rust=.2, dirt=.6); bk = inner(); sec = Sec([(0, .5390), (.080, .5365), (.124, .5270), (.147, .5080), (.160, .4720), (.163, .4350), (.157, .3850), (.141, .3400), (.128, .2980)]); n = 16; u = TAU * r / n
    c = [(.006, -.064, .030, .0205), (.062, -.040, .054, .0205)]; e = [(.074, -.050, .050, .0215), (.128, -.054, .054, .0215), (.176, -.040, .040, .0070)]
    knobs(low, sec, tr, [c, shift(e, .084), shift(flip(c), u / 2), shift(flip(e), .084 - u / 2)], n, r, [('HAULER', .038, .398, 0, .0018, .0014), ('11.00 - 22', .024, .398, PI, .0015), ('14 PLY  REGROOVABLE', .014, .398, PI / 2, .0012), ('14 PLY  REGROOVABLE', .014, .398, -PI / 2, .0012)], ((.446, .0018, .0018), (.436, .0012, .0012), (.346, .0014, .0014), (.318, .0034, .0028)), .006, 1., 1500, .0024)
    side_low(low, sec, [sec.of(.298), sec.of(.350), sec.of(.430), sec.of(.490), .126, 0], 48, .126, kt=.55)
    pan(low, [(.030, .098), (.030, .162), (.022, .176), (-.020, .226), (-.034, .260)], rp, bk, (.176, .260), holes(5, .2100, .0200, 40, PI / 5, 1.6), holes(5, .2100, .0200, 10, PI / 5, 1.6), 20, 30, r=.008, th=.006)
    well(low, R, .1395, (-.034, .260), rp, bk, 48)
    with detail(): spin(fil([(.108, .2745), (.1125, .2765), (.1245, .2768), (.1265, .2790)], .001), st); boxy((.016, .004, .006), P3(.118, .2766, 1.9), inner(), r=.0008)                      # lock ring of a split rim
    lathed(low, [(.086, 0), (.086, .046), (.076, .054), (.072, .078), (.050, .084), (.036, .100), (.030, .106)], hb, 22, .003)
    with detail(): nuts(low, 10, .1360, .030, .0150, st, .024, k=.9); [bolt(P3(.0745, .066, TAU * i / 8), 'x', .0062, st) for i in range(8)]; cyl(.012, .008, (.089, 0, 0), st, 'x', 6, .001); valve(low, -.010, .254, .0, st, brass(), .055, .15)
    done('wheelHaul', low, tr, cage=.006)


run()
