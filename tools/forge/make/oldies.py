"""What the round old cars have in common (car_mallow, car_pip, car_tippet, and bits of it for car_grub): trims, lamps, handles, doors, chairs, linings, dashboards.   from oldies import *
Everything in the axes of the game, like car.py. frame(p, n) is a small table standing on a surface: T(a, b, c) = a to its right, b up, c out of it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *
from car import _raw, _mud
import car as K

_shade0, _write0, GONE = K._shade, K.write, {}
def unseen(eye=.055, h=.04, far=1.3):
    """drops the faces nobody can ever see: backs against the shell, the inside of closed hollows, the underside of a carpet. Every part by itself, so whatever comes off or opens (doors, lids, seats, lamps) hides nothing.
    The air round and in the part is cut into cubes, and an eye (a ball of radius `eye`) walks in from outside wherever it fits. A face stays if a straight line leads from it to such a cube without meeting the front of another face (some 1000 lines are tried)"""
    rnd = np.random.default_rng(5); gone = {}
    for part in sorted({k[0] for k in BINS}):
        V = []; T = []; own = []; o = 0; L = [(k, i, m) for k, l in BINS.items() if k[0] == part and k[2] not in ('glass', 'glow') for i in range(len(l)) for m in ((1, -1) if k[3] else (1,))]
        for j, (k, i, m) in enumerate(L): P, I = BINS[k][i][0], BINS[k][i][4]; V.append(P * [m, 1, 1]); T.append((I if m > 0 else I[:, ::-1]) + o); own.append(np.full(len(I), j)); o += len(P)
        if not V: continue
        V, T, own = np.concatenate(V), np.concatenate(T), np.concatenate(own); A = V[T]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); area = np.linalg.norm(n, axis=1); n /= np.maximum(area, 1e-12)[:, None]; tree = BVHTree.FromPolygons(V.tolist(), T.tolist())
        lo = V.min(0) - .22; dim = np.ceil((V.max(0) + .22 - lo) / h).astype(int) + 1; G_ = np.stack(np.meshgrid(*[np.arange(d) for d in dim], indexing='ij'), -1).reshape(-1, 3) * h + lo; free = np.array([tree.find_nearest(Vector(p), eye)[0] is None for p in G_]).reshape(dim); air = np.zeros(dim, bool); air[0] = air[-1] = True; air[:, :, 0] = air[:, :, -1] = True; air[:, -1] = True; air &= free
        while True:
            a = air.copy(); a[1:] |= air[:-1]; a[:-1] |= air[1:]; a[:, 1:] |= air[:, :-1]; a[:, :-1] |= air[:, 1:]; a[:, :, 1:] |= air[:, :, :-1]; a[:, :, :-1] |= air[:, :, 1:]; a &= free
            if a.sum() == air.sum(): break
            air = a
        seen = np.zeros(len(T), bool); t = np.arange(1, int(far / .032) + 1) * .032
        for rays, near in ((10, False), (30, False), (140, True)):
            todo = np.nonzero(~seen & (area > 1e-9))[0]; W = [np.full((len(todo), 3), 1 / 3)]
            if near: W += [np.tile(w, (len(todo), 1)) for w in ((.9, .05, .05), (.05, .9, .05), (.05, .05, .9), (.48, .48, .04), (.04, .48, .48), (.48, .04, .48))]
            for w in W:
                live = ~seen[todo]; q = todo[live]; p = np.einsum('ij,ijk->ik', w[live], A[q]) + n[q] * .0012
                for a in range(0, len(q), 4000):
                    qi = q[a:a + 4000]; pi_ = p[a:a + 4000]; d = rnd.normal(size=(len(qi), rays, 3)); d /= np.linalg.norm(d, axis=2)[..., None]; c = np.einsum('ijk,ik->ij', d, n[qi]); d = np.where((c < 0)[..., None], d - 2 * c[..., None] * n[qi][:, None], d); X = ((pi_[:, None, None] + d[:, :, None] * t[None, None, :, None] - lo) / h + .5).astype(int); out = ((X < 0) | (X >= dim)).any(-1); X = np.clip(X, 0, dim - 1); hit = air[X[..., 0], X[..., 1], X[..., 2]] | out; first = np.where(hit.any(-1), t[hit.argmax(-1)], 9.)
                    for i, f in enumerate(qi):
                        for j in np.argsort(first[i]):
                            r = float(first[i, j])
                            if r > 8: break
                            s = Vector(pi_[i]); v = Vector(d[i, j]); l = r
                            while True:
                                hp, _, k, e = tree.ray_cast(s, v, l)
                                if hp is None: seen[f] = True; break
                                if float(n[k].dot(d[i, j])) > 0: break                    # its front looks at the eye
                                s = hp + v * .0006; l -= e + .0006
                                if l <= 0: seen[f] = True; break
                            if seen[f]: break
        for j, (k, i, m) in enumerate(L): gone.setdefault((k, i), np.zeros(len(BINS[k][i][4]), bool)); gone[(k, i)] |= seen[own == j]
    GONE.clear(); GONE.update(gone); a = b = 0
    for (k, i), ok in gone.items():
        P, N, C, U, I = BINS[k][i]; a += len(I) * (2 if k[3] else 1); b += int(ok.sum()) * (2 if k[3] else 1); BINS[k][i] = (P, N, C, U, I[ok])
    print(f'  unseen: {a - b} of {a} triangles left out')
def _write(id):
    _shade0()
    if not os.environ.get('ALL') and id not in NUM['cars']: unseen()       # the rocket's pieces. Cars lose them afterwards, in lighter.mjs, and much faster; ALL=1 leaves it out
    _write0(id)
K.write = _write
def _lean():
    """after the shading, before writing: rounder numbers, so that the file packs a quarter smaller. Paint, chrome and glass keep their fine normals, they mirror"""
    for (part, name, kind, h), l in BINS.items():
        e = 63 if kind in ('paint', 'glass', 'metal') else 21; g = 63.5 if kind == 'paint' else 31.75
        for P, N, C, U, I in l: P[:] = np.round(P / .0006) * .0006; N[:] = np.round(N * e) / e; C[:] = (np.round(np.sqrt(np.clip(C, 0, 1)) * g) / g) ** 2
K._shade = _lean
CR = lambda: M('metal', CHROME)
def arr(p): return np.array(p, float)
def frame(p, n, up=(0, 1, 0)): p, n = v3(p), unit(v3(n)); r = unit(np.cross(v3(up), n)); u = np.cross(n, r); return lambda a=0., b=0., c=0.: p + r * a + u * b + n * c
def axes_(T): o = T(); return T(1) - o, T(0, 1) - o, T(0, 0, 1) - o
def fine(n): return max(8, round(n * .72)) if n > 8 else n
def circle(R, n=24): n = fine(n); return [(R * cos(i / n * TAU), R * sin(i / n * TAU)) for i in range(n)]
def oval(w, h, p=3., n=32): n = fine(n); return [(math.copysign(abs(cos(a)) ** (2 / p), cos(a)) * w / 2, math.copysign(abs(sin(a)) ** (2 / p), sin(a)) * h / 2) for a in (i / n * TAU for i in range(n))]
def along(P, step):
    """points every `step` on a line"""
    P = [v3(p) for p in P]; L = [0.]
    for p, q in zip(P, P[1:]): L.append(L[-1] + float(np.linalg.norm(q - p)))
    n = max(1, round(L[-1] / step)); X = np.array(P); return [np.array([np.interp(L[-1] * i / n, L, X[:, k]) for k in range(3)]) for i in range(n + 1)], L[-1] / n


# ------------------------------------------------------------------ small things
def off(f, q, v, o=.003, e=.004):
    """a point o over the surface f(q, v) of a cushion"""
    p = v3(f(q, v)); n = unit(np.cross(v3(f(clamp(q + e, -1, 1), v)) - v3(f(clamp(q - e, -1, 1), v)), v3(f(q, min(1, v + e))) - v3(f(q, max(0, v - e))))); c = v3(f(0, .3)) * .5 + v3(f(0, .8)) * .5; return p + n * (o if n.dot(p - c) >= 0 else -o)
def stitches(P, out, col='#e6dabb', step=.012, w=.0017, h=.0010):
    """a sewn seam: every stitch is a tiny ridge (two triangles)"""
    L, d = along(P, max(step, .0165)); V = []; N = []; I = []
    for i in range(len(L) - 1):
        a, b = lerp(L[i], L[i + 1], .16), lerp(L[i], L[i + 1], .84); n = unit(v3(out(a) if callable(out) else out)); t = unit(b - a); s = np.cross(t, n) * w / 2; m = (a + b) / 2 + n * h; o = len(V); V += [a, m + s, m - s, b]; N += [n] * 4; I += [o, o + 1, o + 2, o + 3, o + 2, o + 1]
    if V: _raw(np.array(V), np.array(N), I, M('plastic', col))
def piping(P, m, r=.0040, seg=6): return tube(P, r, m, seg=seg, res=1)
TRIM = [(-.004, -.5), (.62, -.38), (1., 0), (.62, .38), (-.004, .5)]
def trim(P, out, w=.016, h=.006, mat=None, sec=None, sharp=85): return sweep(P, [((a * h if a > 0 else a), b * w) for a, b in (sec or TRIM)], mat or CR(), out=out, sharp=sharp)
def rim(T, shape, sec, mat=None, sharp=66): return sweep([T(a, b) for a, b in shape], sec, mat or CR(), out=axes_(T)[2], closed=True, sharp=sharp)      # sec: [(out of the surface, away from the middle), ...]
def cup(T, shape, prof, mat, inside=False):
    """a round or oval thing: prof [(share of the outline, height), ...] from the edge to the middle"""
    n = axes_(T)[2]; m = len(prof) - 1; k = [p[0] for p in prof]; c = [p[1] for p in prof]; s = len(shape); q = list(shape) + [shape[0]]
    def f(u, v): i = min(int(u * s), s - 1); t = u * s - i; a, b = lerp(q[i][0], q[i + 1][0], t), lerp(q[i][1], q[i + 1][1], t); x = v * m; return T(a * float(np.interp(x, range(m + 1), k)), b * float(np.interp(x, range(m + 1), k)), float(np.interp(x, range(m + 1), c)))
    skin(f, s, m, n, mat); return f
def lens(T, shape, h, mat, rings=4, ridge=.0010, base=0., glow=None):
    """a pressed lens with rings in it; glow: (colour, name) of the light on it"""
    P = [(lerp(1, .02, i / (2 * rings)), base + h * (1 - lerp(1, .02, i / (2 * rings)) ** 2) - (ridge if i % 2 else 0)) for i in range(2 * rings + 1)]; cup(T, shape, P, mat)
    if glow: cup(T, shape, [(lerp(.97, .02, t), base + h * (1 - lerp(.97, .02, t) ** 2) + .0014) for t in span(0, 1, 4)], M('glow', *glow))
def flute(T, w, h, mat, n=12, deep=.0016, puff=.006, r=.25, glow=None):
    """a ribbed lens with corners: ribs stand upright"""
    e = lambda t: max(0, 1 - abs(t) ** 6) ** .5; f = lambda o, k: (lambda u, v: T((u - .5) * w * k, (v - .5) * h * k * (1 - r * abs(2 * u - 1) ** 5), o + puff * e(2 * u - 1) * e(2 * v - 1) - (0 if k < 1 else deep * (.5 + .5 * cos(u * n * TAU)) * e(2 * v - 1)))); us = sorted({0, .012, .988, 1, *[i / (2 * n) for i in range(1, 2 * n)]}); skin(f(0, 1), us, [0, .06, .2, .5, .8, .94, 1], axes_(T)[2], mat)
    if glow: skin(f(.0016, .95), 6, 4, axes_(T)[2], M('glow', *glow))
def screw(T, r=.005, mat=None, slot=True):
    cup(T, circle(r, 8), [(1.05, 0), (.9, r * .5), (.02, r * .62)], mat or M('metal', STEEL))
    if slot: u, v, n = axes_(T); a = .6; P = [T(*(r * .8 * s * cos(a) - t * r * .12 * sin(a), r * .8 * s * sin(a) + t * r * .12 * cos(a)), r * .72) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; _raw(np.array(P), np.array([n] * 4), [0, 1, 2, 0, 2, 3], M('matte', '#151311'))
def letters(txt, size, T, mat, deep=.0016, lean=0., fat=.0010, gap=1.):
    """raised letters standing on the table T, middle at its origin. lean: like handwriting"""
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = txt; cu.size = size; cu.extrude = deep; cu.offset = fat; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 1; cu.shear = lean; cu.space_character = gap; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o = bpy.data.objects.new('x', me); F.put(o, mat); u, v, n = axes_(T); p = T(0, 0, deep + .0006); from mathutils import Matrix; me.transform(Matrix([[*g(u)], [*g(v)], [*g(n)]]).transposed().to_4x4()); me.transform(Matrix.Translation(g(p))); take(o)
def script(txt, size, T, mat=None, tail=True):
    """a name in bright handwriting with a stroke under it"""
    T0 = T; T = lambda a, b, c=0.: T0(a, b, c + .0014); T.__name__ = 'T'; letters(txt, size, lambda a=0., b=0., c=0.: T0(a, b, c + .0014), mat or CR(), deep=.0022, lean=.42, fat=size * .012, gap=.94)
    if tail: w = size * .30 * len(txt); tube([T(-w * .9, -size * .50, .002), T(-w * .2, -size * .60, .0035), T(w * .6, -size * .52, .0035), T(w * 1.0, -size * .36, .002)], size * .035, mat or CR(), seg=6, res=4, radii=[.4, 1, 1.1, .4])
def gauze(f, nu, nv, mat, w=.0016, lift=.0008):
    """woven wire over f(u, v): flat strips, so it costs next to nothing"""
    V = []; N = []; I = []; out = None
    for k, n, m in ((0, nu, 4), (1, nv, 6)):
        for i in range(1, n):
            c = i / n
            for j in range(m):
                a, b = (c, j / m), (c, (j + 1) / m)
                if k: a, b = a[::-1], b[::-1]
                p, q = v3(f(*a)), v3(f(*b)); e = 1e-3; nn = unit(np.cross(v3(f(min(1, a[0] + e), a[1])) - v3(f(max(0, a[0] - e), a[1])), v3(f(a[0], min(1, a[1] + e))) - v3(f(a[0], max(0, a[1] - e))))); s = unit(np.cross(unit(q - p), nn)) * w / 2; l = nn * lift * (1 if (i + j) % 2 else .2); o = len(V); V += [p - s + l, p + s + l, q + s + l, q - s + l]; N += [nn] * 4; I += [o, o + 1, o + 2, o, o + 2, o + 3, ]
    A, B = np.array(V), np.array(N); T_ = np.array(I).reshape(-1, 3); c = np.cross(A[T_[:, 1]] - A[T_[:, 0]], A[T_[:, 2]] - A[T_[:, 0]]); bad = (c * B[T_[:, 0]]).sum(1) < 0; T_[bad] = T_[bad][:, ::-1]; _raw(A, B, T_, mat)
def hinge(p, axis_, mat, l=.07, r=.0085): p = v3(p); a = unit(v3(axis_)); rod(p - a * l / 2, p + a * l / 2, r, mat, 9); [rod(p + a * (k * l / 2 - .002 * k), p + a * (k * l / 2 + .004 * k), r * 1.25, mat, 9) for k in (1, -1)]
def loom(P, col='#1d1b19', r=.008, bands=5, clips=()):
    """wires bound into one string"""
    tube(P, r, M('plastic', col), seg=6, res=3); [rod(a, b, .0045, M('part', IRON), 5) for a, b in clips]; L, _ = along(P, .02)
    for i in range(1, bands): j = int(i * (len(L) - 1) / bands); d = unit(L[j + 1] - L[j]); rod(L[j] - d * .005, L[j] + d * .005, r * 1.42, M('plastic', '#3f3a34'), 7)


# ------------------------------------------------------------------ outside
def dish_(id, depth, r=.062, more=None):
    """for Form(more=): the skin sinks a little round the fuel cap, whose place is fixed"""
    x, y0, z0 = NUM['cars'][id]['fillers']['fuel']['at']; return lambda z, y: (more(z, y) if more else 0) - depth * (1 - smooth(r, r * 1.75, math.hypot(z - z0, y - y0)))
def side(s, name, z0, z1, line=None, low=None, back=PRIMER, deep=.02, step=.17, rows=None, mud=.30):
    """like flank(), and line(z) cuts it in two so that the lower field can have a darker tone (low: 0..1). Both halves are rolled in along the line, a trim covers it"""
    zs = s.cols(z0, z1, step); T = .8; fy, fz = s.c['fillers']['fuel']['at'][1:]; near = z0 < fz < z1 and s.more and s.more.__qualname__.startswith('dish_')
    if near: zs = sorted({z for z in zs if abs(z - fz) > .115} | {fz + e for e in (-.110, -.085, -.062, -.030, 0, .030, .062, .085, .110) if z0 < fz + e < z1})
    pt = getattr(s, 'pits', None) if name == 'fenderL' else None; zs = sorted({*zs, *([z1 - e for e in (.02, .045, .075, .10)] if pt else ())})
    ys = [*(pt[3] if pt else ()), *([fy + e for e in (-.110, -.085, -.062, 0, .062, .085, .110)] if near else ()), *[e for sw in s.swage for e in ((sw[0](0) if callable(sw[0]) else sw[0]) + d * sw[2] for d in (-1, -.4, 0, .15, .35))]]; dark = low if low is not None else 1.
    def paint(k): m_ = _mud(s, mud); return M('paint', (lambda p, n: '#' + ''.join('%02x' % int(int(m_(p, n)[i:i + 2], 16) * k) for i in (1, 3, 5))) if k < 1 else m_, name)
    lo = lambda z: s.under(z); mid = (lambda z: min(max(line(z), lo(z)), s.ys(z) - .03)) if line else lo; zz = (z0 + z1) / 2; y0, y1 = mid(zz), s.ys(zz); cuts = sorted({0, 1, *[round(c, 3) for c in (rows or (.04, .16, .36, .58, .80))], *[round((y - y0) / (y1 - y0), 3) for y in ys if .02 < (y - y0) / (y1 - y0) < .98]}); r = [0]
    for c in cuts[1:]:
        if c - r[-1] > .012: r.append(c)
    if r[-1] < 1: r.append(1)
    vs = [c * T for c in r] + [T + (1 - T) * a for a in (.12, .28, .5, .75, 1)]
    tuck = lambda z: .0032 * (smooth(s.zf - .10, s.zf - .03, z) * (name == 'fenderL') + smooth(s.zr + .10, s.zr + .03, z) * (name == 'quarterL')); inb = lambda z, a, b: smooth(a - .012, a, z) * smooth(b + .012, b, z); dip = lambda z: .0042 * max(inb(z, s.zc - .05, s.k.get('lap', s.F['z0'] - .003)) if s.F else 0, inb(z, s.B['z1'] + .003, s.zd + .05) if s.B else 0)      # there other sheets lie over this one
    def up_(u, v):
        z = lerp(z1, z0, u); yt = s.ys(z); yb = min(mid(z), yt - .02)
        if v <= T: y = lerp(yb, yt, v / T); p = [s.hw(z, y) - tuck(z), y, z]; return pt[0](p) if pt else p
        a = (v - T) / (1 - T); x, y = s.edge(z, a); p = [x - tuck(z) * (1 - a), y - dip(z) * smooth(0, .55, a), z]; return pt[0](p) if pt else p
    us = lambda l: [(z1 - z) / (z1 - z0) for z in reversed(l)]; bk = M('matte', back) if back else None; sheet(up_, us(zs), vs, lambda p: (.9, .45, 0), paint(1), deep=deep)
    def inner(f, u_, v_):
        if bk: i_ = sheet(f, u_, v_, lambda p: (.9, .45, 0), bk, hem=False); P, N, C, U, I = (l := K._bin('matte', None))[-1]; l[-1] = (P - N * (deep - .001), -N, C, U, I[:, ::-1])
    inner(up_, us(zs), [vs[0], *[min(vs, key=lambda v: abs(v - w)) for w in (.13, .40, .64)], T, T + (1 - T) * .5, 1])
    if line:
        ok = [z for z in zs if line(z) > lo(z) + .02]
        if len(ok) > 1:
            a, b = min(ok), max(ok); f = lambda u, v: (lambda z: (lambda y: [s.hw(z, y), y, z])(lerp(lo(z), mid(z), v)))(lerp(b, a, u)); f0 = f; f = lambda u, v: (lambda p: [p[0] - tuck(p[2]), p[1], p[2]])(f0(u, v)); u_ = [(b - z) / (b - a) for z in reversed(ok)]; sheet(f, u_, [0, .06, .3, .65, .94, 1], (1, 0, 0), paint(dark), deep=deep); inner(f, u_, [0, .5, 1])
def bright(s, z0, z1, line, w=.018, h=.008, mat=None, step=.10): zs = [z for z in s.cols(z0, z1, step) if line(z) > s.under(z) + .004]; return trim([(s.hw(z, line(z)) - .001, line(z), z) for z in zs], (1, 0, 0), w, h, mat) if len(zs) > 1 else None
def pit(s, r=.085, back=.080, slot='lampL'):
    """nose and wings step back where the bowl of the lamp sits, or they would show in its glass. nose_hole() and side() ask for it"""
    x0, y0, z0 = s.S[slot]['at']; f = s.nose; v = min(span(0, 1, 200), key=lambda v: abs(f(0, v)[1] - y0)); g = lambda y: min(span(0, 1, 200), key=lambda v: abs(f(0, v)[1] - y)); w = abs(f(1, v)[0]); O = (-r * 1.16, -r * 1.01, -r * .70, 0, r * .70, r * 1.01, r * 1.16)
    s.pits = (lambda p: [p[0], p[1], lerp(p[2], min(p[2], z0 - back), 1 - smooth(r * 1.02, r * 1.14, math.hypot(abs(p[0]) - x0, p[1] - y0)))], [k * (x0 + o) / w for o in O for k in (1, -1) if (x0 + o) / w < .97], [g(y0 + o) for o in O], [y0 + o for o in O])
def nose_hole(s, end, box_, name=None, U=None, V=(), deep=.016):
    """front or rear panel with an opening: box_ (q0, q1, v0, v1) in the measures of s.nose(q, v)"""
    q0, q1, v0, v1 = box_; P = s.k[end]; f0 = getattr(s, end); d = 1 if end == 'nose' else -1; pt = getattr(s, 'pits', None) if end == 'nose' else None; f = (lambda q, v: pt[0](f0(q, v))) if pt else f0; Q = sorted({*(U or (-1, -.995, -.975, -.93, -.84, -.68, -.45, -.2, 0, .2, .45, .68, .84, .93, .975, .995, 1)), q0, q1}); Q = sorted({*[q for q in Q if not pt or min(abs(q - e_) for e_ in pt[1]) > .02], *(pt[1] if pt else ())}); Q = [q for q in Q if q in (q0, q1) or min(abs(q - q0), abs(q - q1)) > .012]; vs = sorted({0, 1, .03, .97, *V, *[round(b, 3) for a, b in P], *[round((a[1] + b[1]) / 2, 3) for a, b in zip(P, P[1:])]}); vs = sorted({*[v for v in vs if not pt or min(abs(v - e_) for e_ in pt[2]) > .02 or v in (0, 1)], *(pt[2] if pt else ())}); vs = sorted({*[v for v in vs if min(abs(v - v0), abs(v - v1)) > .012], v0, v1})
    e = lambda q: (q * d + 1) / 2; us = sorted(e(q) for q in Q); sheet(lambda u, v: f((u * 2 - 1) * d, v), us, vs, (0, .3, d), M('paint', '#ffffff', name or end), back=M('matte', PRIMER), deep=deep, hole=(*sorted((e(q0), e(q1))), v0, v1))
def bumper(s, slot, sec, mat, wrap=.12, power=3.4, guards=(.24,), dy=0., w=None, over=None, turn_=None, shrink=.16):
    """a bumper with a rolled back edge, brackets down to the frame, bolts with domed heads and overriders"""
    S0 = s.S[slot]; W = (w or S0['size'][0]) / 2; h, d = S0['size'][1:]; x0, y0, z0 = S0['at']; e = 1 if z0 > 0 else -1
    if turn_:                                                          # turn_: (across, backwards) of the corner. Its ends get lower there
        rx, rz = turn_; m_ = len(sec) - 1; Q = [(0, 0), (.25, 0), (.5, 0), (.75, 0), (1, 0), *[(1, a) for a in (.12, .25, .4, .55, .7, .85, 1.)]]; Q = [(-a, b) for a, b in Q[:0:-1]] + Q
        def f(u, v):
            i = min(int(u * (len(Q) - 1)), len(Q) - 2); t = u * (len(Q) - 1) - i; a, b = lerp(Q[i][0], Q[i + 1][0], t), lerp(Q[i][1], Q[i + 1][1], t); g_ = b * PI / 2; o = float(np.interp(v * m_, range(m_ + 1), [p for p, _ in sec])); y = float(np.interp(v * m_, range(m_ + 1), [q for _, q in sec])); X = W - rx; bow = wrap * (abs(a) * X / W) ** power; k = math.copysign(1, a); return [k * (abs(a) * X + (rx - .03 + o) * sin(g_)) if b else a * X, y0 + dy + y * (1 - shrink * smooth(.2, 1, b)), z0 + e * (o - bow - (rz + o * .0) * (1 - cos(g_)))]
        n_ = len(Q) - 1
        with at(slot, 'trim'): sheet(f, [i / n_ for i in range(n_ + 1)], [i / m_ for i in range(m_ + 1)], lambda p: (p[0] * .25 if abs(p[0]) < W - rx else p[0] * 1.6, 0, e), mat, r=.004, deep=.012, back=M('part', '#4b4038'))
    else: bar(s, slot, sec, mat, wrap, power, dy=dy, w=w)
    Z = lambda x, b=0.: z0 + e * (np.interp(b, [q for _, q in sec], [a for a, _ in sec]) - wrap * abs(x / W) ** power); I = M('part', IRON)
    with at(slot, half=True):
        for gx in guards:
            x = gx * 2 * W; T = frame((x, y0 + dy, Z(x)), (0, 0, e)); H_ = h * 1.30
            if over is not None:
                f = lambda u, v: (lambda t, a: T(.030 * cos(a) * (1 - .35 * t ** 4) ** .5 * (.75 + .25 * (1 - t * t)), H_ * .5 * t, -.030 + .058 * max(0, 1 - abs(t) ** 3.2) ** .5 * max(.0, sin(a)) ** .75 + .004))(2 * v - 1, u * PI); sheet(f, 12, [0, .03, .08, .16, .3, .5, .7, .84, .92, .97, 1], axes_(T)[2], over, hem=False)
                sweep([T(0, H_ * .5 * t, -.030 + .058 * max(0, 1 - abs(t) ** 3.2) ** .5 + .003) for t in span(-.80, .80, 9)], round_rect(.007, .016, .003, 2), M('rubber', RUBBER), out=axes_(T)[2])
            sweep([(x * .98, y0 + dy - .01, Z(x) - e * .012), (x * .97, y0 - .015, z0 - e * d * .35), (x * .93, y0 - .035, z0 - e * d * 1.15)], round_rect(.010, .046, .003, 1), I, out=(1, 0, 0))
        for x in (W * .62, W * (.80 if turn_ else .86)): cup(frame((x, y0 + dy + .002, Z(x, 0) + e * .001), (.25, 0, e)), circle(.013, 12), [(1.1, 0), (1, .003), (.7, .007), (.02, .0085)], mat)
def lamp(s, slot='lampL', r=.095, mat=None, bulge=.022, peak=0., bars=0, tint='#efe4c4', ribs=9, seat_=True):
    """a sealed old headlamp: bucket, rubber seat, a rim in two steps with its clamp screw, a mirror bowl, the bulb in its holder, glass with upright ribs"""
    x, y, z = s.S[slot]['at']; m = mat or CR(); T = frame((x, y, z), (0, 0, 1)); G = M('glass', '#c2d8d4', 'lens')
    with at(slot):
        lathe([(.001, -.082), (r * .30, -.080), (r * .55, -.066), (r * .84, -.040), (r * .97, -.006), (r * .985, .012)], (x, y, z), M('part', '#3a332e'), 'z', seg=22); dish(r * .90, .066, (x, y, z + .024), seg=26)
        cyl(.016, .016, (x, y, z - .034), M('metal', '#b39a5a'), 'z', seg=12); lathe([(.001, .030), (.006, .028), (.0105, .020), (.0110, .010), (.007, .0), (.006, -.002)], (x, y, z - .024), M('matte', tint), 'z', seg=12, smooth_=60)
        if seat_: rim(T, circle(r * 1.045, 28), [(-.012, -.006), (-.012, .006), (-.004, .0085), (.006, .006), (.006, -.006)], M('rubber', RUBBER))
        rim(T, circle(r, 30), [(.004, -.0100), (.004, .0080), (.012, .0100), (.020, .0085), (.024, .0045), (.029, .0030), (.034, -.0010), (.036, -.0055), (.034, -.0105), (.027, -.0135), (.018, -.0125)], m, sharp=62); screw(frame((x, y - r * .985, z + .0315), (0, -.55, 1)), .0045)
        dome = lambda R, z0, h: (lambda u, v: [x + R * (1 - v) * cos(-u * TAU), y + R * (1 - v) * sin(-u * TAU), z + z0 + h * (1 - (1 - v) ** 2)]); skin(dome(r * .905, .027, bulge), 24, [0, .12, .3, .5, .75, 1], (0, 0, 1), G); skin(dome(r * .86, .022, bulge * .5), 18, [0, .5, 1], (0, 0, 1), M('glow', '#fff1c9', 'glow'))
        for i in range(ribs):
            q = lerp(-.80, .80, i / (ribs - 1)) * r; e = math.sqrt(max(0, (r * .86) ** 2 - q * q)); h_ = lambda b: .027 + bulge * (1 - (q * q + b * b) / (r * .905) ** 2) + .0006; tube([(x + q, y + b, z + h_(b)) for b in (-e, -e * .5, 0, e * .5, e)], .0015, M('glass', '#e6efec', 'lens'), seg=4, res=1)
        for b in ((-.34, .34) if ribs > 5 else ()): e = math.sqrt((r * .84) ** 2 - (b * r) ** 2); tube([(x + a, y + b * r, z + .027 + bulge * (1 - (a * a + (b * r) ** 2) / (r * .905) ** 2) + .0006) for a in (-e, -e * .5, 0, e * .5, e)], .0011, M('glass', '#e6efec', 'lens'), seg=4, res=1)
        if peak: sheet(lambda u, v: (lambda a: [x + (r * 1.03 + .004) * cos(a), y + (r * 1.03 + .004) * sin(a) - .006 * v, z + .010 + (peak + .014) * v * max(0, sin((a / PI - .08) / .84 * PI)) ** .6])(PI * lerp(.08, .92, u)), 18, [0, .3, .7, 1], lambda p: (p[0] - x, p[1] - y, 0), m, r=.002, deep=.004, back=M('metal', '#8d877c'))
        for k in (span(-.5, .5, bars - 1) if bars else ()): e = math.sqrt(1 - k * k); tube([(x + k * r, y - r * e, z + .034), (x + k * r, y - r * e * .5, z + .062), (x + k * r, y + r * e * .5, z + .062), (x + k * r, y + r * e, z + .034)], .0042, m, seg=7, res=3)
        cyl(.018, .030, (x, y, z - .094), M('plastic', '#1c1a19'), 'z', seg=10); tube([(x, y - .004, z - .108), (x, y - .020, z - .125), (x - .02, y - .05, z - .13)], .0045, M('plastic', '#26221f'), seg=6, res=3)
def mirror2(s, r=.071, mat=None, dx=.025):
    """the head of the outside mirror; the glass comes from the game"""
    x, y, z = s.S['mirror']['at']; m = mat or CR()
    with at('mirror'): lathe([(r * .935, -.022), (r * .97, -.0235), (r * 1.0, -.019), (r * 1.005, -.012), (r * .975, -.007), (r * .955, .002), (r * .87, .015), (r * .68, .029), (r * .40, .038), (.001, .042)], (x + dx, y, z), m, 'z', seg=28, smooth_=50); lathe([(.0105, -.010), (.012, 0), (.0095, .012)], (x + .012, y - .073, z + .006), m, seg=12); ball(.0125, (x + .012, y - .062, z + .007), m, seg=10)
def grip(T, m, l=.19, style='bow', key=True):
    """a door handle on the skin. T: a points backwards"""
    T0 = T; T = lambda a=0., b=0., c=0.: T0(a, b, c + .0014)
    R = M('rubber', RUBBER)
    if style == 'bow':
        for a in (-l * .40, l * .40): cup(T_ := frame(T(a), axes_(T)[2]), oval(.040, .030, 2.4, 18), [(1.10, -.004), (1.08, .002), (.98, .0022)], R); cup(T_, oval(.040, .030, 2.4, 18), [(1, .002), (.96, .006), (.7, .0095), (.02, .011)], m)
        f = lambda t: T(t * l * .5, .003 * (1 - t * t), .004 + .034 * max(0, 1 - abs(t) ** 4.5) ** .6); sweep([f(t) for t in (-.92, -.84, -.74, -.6, -.35, 0, .35, .6, .74, .84, .92)], [(a * .0065, b * .0105) for a, b in circle(1, 12)], m, out=axes_(T)[2], sharp=70); cup(frame(T(-l * .40, 0, .010), axes_(T)[2]), circle(.0085, 12), [(1, 0), (.96, .006), (.8, .0075), (.02, .0085)], m)
    elif style == 'lever':
        cup(T, circle(.027, 20), [(1.08, -.004), (1.06, .0025), (.98, .0028)], R); cup(T, circle(.027, 20), [(1, .002), (.96, .007), (.70, .0105), (.62, .018), (.5, .021), (.02, .022)], m); tube([T(0, 0, .018), T(.022, .001, .031), T(l * .35, .001, .034), T(l * .72, -.003, .032)], .0078, m, seg=10, res=4, radii=[1.0, 1.05, 1.15, .85]); ball(.0082, T(l * .72, -.003, .032), m, (1, 1, 1), 10)
    if key:
        T_ = frame(T(-l * .40 if style == 'bow' else 0, -.042), axes_(T)[2]); cup(T_, circle(.0125, 16), [(1.06, 0), (1, .003), (.86, .0055), (.80, .0040), (.02, .0042)], m); P = [T_(a, b, .0048) for a, b in ((-.0011, -.005), (.0011, -.005), (.0011, .005), (-.0011, .005))]; _raw(np.array(P), np.array([axes_(T)[2]] * 4), [0, 1, 2, 0, 2, 3], M('matte', '#0d0b0a'))
def pane(s, zone, seal=.017, m=None, belly=.02, lo=None, hi=None, d=None):
    """screen() with a bright strip that lies clear in its rubber"""
    if lo is None: lo, hi, d = edges(s, zone)
    f = screen(s, zone, lo, hi, d, belly=belly, chrome=False, seal=seal); E = [f(u, 0) for u in span(.012, .988, 14)] + [f(1, v) for v in (.03, .3, .6, .97)] + [f(u, 1) for u in span(.988, .012, 14)] + [f(0, v) for v in (.97, .6, .3, .03)]; nrm = lambda i, p: unit(v3([0, .55, d]) + v3([p[0] * .25, 0, 0])); sweep([p + nrm(0, p) * (seal * .95 + .0004) for p in E], [(-.001, -.0055), (.002, -.0050), (.0036, -.002), (.0036, .002), (.002, .0050), (-.001, .0055)], m or CR(), out=nrm, closed=True, sharp=70); return f
def sill2(s, z0, z1, mat=None, h=.078):
    """the box under the doors with its ledge"""
    x = lambda z: s.hw(z, s.sill); Z = span(z0, z1, 6); y = s.clear + .035; sweep([(x(z), y, z) for z in Z], [(-.075, -h * .5), (-.012, -h * .5), (-.002, -h * .36), (.002, -h * .05), (.001, h * .36), (-.006, h * .47), (-.020, h * .5), (-.075, h * .5)], mat or PAINT(.92), sharp=50); sheet(lambda u, v: [x(lerp(z0, z1, u)) - .070 - .100 * v, s.clear + .078 - .004 * v, lerp(z0, z1, u)], 5, 1, (0, 1, 0), M('part', '#6d655a'), deep=.03)
def console(x, z0, z1, y0, y1, w, m, m2, thread=None, ash=True):
    """a stuffed box between the seats, for an arm; behind it an ashtray for those in the back"""
    zm, l = (z0 + z1) / 2, z1 - z0; f = lambda t, a: (lambda q: [x + q[0], lerp(y0, y1 - .030, t), zm + q[1]])([v * (1 - .10 * t) for v in a]); O = round_rect(w, l, .025, 4); O = O + O[:1]; n = len(O) - 1; sheet(lambda u, v: f(v, lerp(np.array(O[min(int(u * n), n - 1)]), np.array(O[min(int(u * n), n - 1) + 1]), u * n - min(int(u * n), n - 1))), n, [0, .06, .94, 1], lambda p: (p[0] - x, 0, p[2] - zm), m, hem=False)
    pad((w * .98, .056, l * .97), (x, y1 - .024, zm), m2, r=.20, n=4, puff=.007)
    if thread: q = [(x + a, y1 + .0065, zm + b) for a, b in round_rect(w * .72, l * .86, .02, 2)]; stitches(q + q[:1], (0, 1, 0), thread, .013)
    trim([(x + a * .985, y0 + .012, zm + b * .99) for a, b in O], lambda i, p: (p[0] - x, 0, p[2] - zm), .010, .004)
    if ash: T = frame((x, lerp(y0, y1, .60), z0 + l * .025), (0, 0, -1)); rim(T, round_rect(w * .62, .045, .006, 2), [(-.004, -.003), (-.004, .003), (.005, .003), (.006, 0), (.005, -.003)], CR()); sheet(lambda u, v: T((u - .5) * (w * .62 - .008), (v - .5) * .038, .003 + .006 * sin(v * PI)), 3, 4, (0, 0, -1), CR(), r=.002, deep=.004)
def plate2(s, txt, x=0., y=.6, w=.34, end='tail', lift=.024, lamp_=True, mount=None):
    """a pressed number plate in a thin bright frame, bolts, and a lamp with two little windows over it"""
    d = 1 if end == 'nose' else -1; p = v3(mount) if mount else v3(s.on(end, x, y)) + v3([0, 0, d * lift]); T = frame(p, (0, 0, d)); h = w * .25; cup(T, round_rect(w, h, .008, 3), [(1, -lift - .004), (1, .001), (.985, .003), (.02, .003)], M('matte', '#e9dcb6')); rim(T, round_rect(w, h, .008, 3), [(-.004, -.003), (-.004, .003), (.004, .003), (.0052, 0), (.004, -.003)], CR()); rim(T, round_rect(w - .020, h - .020, .006, 2), [(.002, -.0018), (.0042, -.0010), (.0042, .0010), (.002, .0018)], M('matte', '#2b2320')); letters(txt, h * .66, frame(T(0, -.002, .0026), (0, 0, d)), M('matte', '#2b2320'), deep=.0010, fat=.0, gap=1.06)
    for k in (1, -1): screw(frame(T(k * w * .455, h * .30, .003), (0, 0, d)), .0048)
    if lamp_:
        q = T(0, h / 2 + .024, -lift * .5); pad((w * .30, .024, lift * 1.6 + .012), q, CR(), r=.42, n=3); [cup(frame(q + v3([k * w * .07, -.0112, d * .006]), (0, -1, 0), (0, 0, 1)), oval(w * .10, .014, 3, 14), [(1, -.002), (.95, .0014), (.02, .0016)], M('plastic', '#efe4c6')) for k in (1, -1)]
def filler_ring(s, m=None, r=.060):
    """the pressed hollow and bright ring round the fuel cap, which the game draws"""
    F0 = s.c['fillers']['fuel']; k = 1 if F0['at'][0] > 0 else -1; z, y = F0['at'][2], F0['at'][1]; T = frame((k * (s.hw(z, y) + .001), y, z), (k, .16, 0)); cup(T, circle(r, 26), [(1.12, -.001), (1.10, .004), (1.0, .0055), (.94, .003), (.90, -.003)], m or CR())
def wiper(s, a, b, c, d=1, m=None):
    """arm and blade: a the spindle, b..c the blade on the glass"""
    m = m or M('metal', STEEL); a, b, c = v3(a), v3(b), v3(c); n = unit(v3([0, .5, d])); lathe([(.016, -.010), (.0165, .002), (.012, .010), (.007, .013), (.001, .014)], a, m, rot=(28, 0, 0), seg=14); mid = lerp(b, c, .52) + n * .014; tube([a + n * .008, lerp(a, mid, .16) + n * .016, lerp(a, mid, .5) + n * .014, mid], .0042, m, seg=7, res=4, radii=[1.5, 1.2, .95, .8]); sweep([lerp(b, c, .22) + n * .006, mid - n * .002, lerp(b, c, .80) + n * .006], round_rect(.004, .007, .0015, 1), m, out=n); sweep([b + n * .004, lerp(b, c, .5) + n * .005, c + n * .004], round_rect(.005, .005, .0012, 1), m, out=n); sweep([b + n * .0008, lerp(b, c, .5) + n * .0018, c + n * .0008], [(-.003, -.0012), (.003, -.0030), (.003, .0030), (-.003, .0012)], M('rubber', RUBBER), out=n)
def lid2(s, which, crease=None, step=.09, ribs=((-.93, .36, .93), (.055, .5, .945)), liner='#8d8172', wool=None, F_=None, name=None, U=None, hinges=.72, key=None):
    """a lid with a pressed inner sheet: ribs (those along it at q, those across it at w) stand out of it. crease f(q, w); w 0 at the hinge. wool: colour of a quilted mat between the ribs"""
    S0 = s.S[which]; front = S0['at'][2] > 0; L = s.F if front else s.B; a, b = L['z0'] + .005, L['z1'] - .005; cr = crease or (lambda q, w: 0); W = lambda z: s.hx(z) - .006; hz = lambda w: lerp(a, b, w if front else 1 - w)
    def top(q, w): z = hz(w); return v3([q * W(z), s.top(q * W(z), z) + .002 + cr(q, w), z])
    f = F_ or top; qs = U or (-1, -.985, -.94, -.84, -.70, -.55, -.40, -.25, -.12, -.05, 0, .05, .12, .25, .40, .55, .70, .84, .94, .985, 1); n = max(6, math.ceil((b - a) / step)); nm = name or which
    with at(which):
        sheet(lambda u, v: f(1 - 2 * u, v), [(1 - q) / 2 for q in reversed(qs)], sorted({0, .012, .05, *span(0, 1, n), .95, .988, 1}), (0, 1, 0), M('paint', '#ffffff', nm), r=.0055, deep=.021)
        asp = (b - a) / (2 * W((a + b) / 2))
        qr, wr = ribs; qr = sorted({*qr, *[-q for q in qr]}); W0 = W((a + b) / 2); rib = lambda q, w: max(max(1 - smooth(.022, .036, abs(q - c) * W0) for c in qr), max(1 - smooth(.022, .036, abs(w - c) * (b - a)) for c in wr)); fine_ = lambda l, half_, lo, hi: sorted({lo, hi, *[c + e / half_ for c in l for e in (-.037, -.0295, -.021, .021, .0295, .037) if lo < c + e / half_ < hi]}); Qi, Wi = fine_(qr, W0, -.99, .99), fine_(wr, b - a, .006, .994)
        Qi = sorted({*Qi, *[(p + q) / 2 for p, q in zip(Qi, Qi[1:]) if (q - p) * W0 > .15]}); Ui, Vi = [(1 - q / .990) / 2 for q in reversed(Qi)], [(w - .006) / .988 for w in Wi]
        inn = lambda u, v: (lambda q, w: f(q, w) - v3([0, .0175 + .030 * rib(q, w), 0]))((1 - 2 * u) * .990, lerp(.006, .994, v)); sheet(inn, Ui, Vi, (0, -1, 0), M('matte', shade(liner, .94)), hem=False)
        if wool: qu = lambda u, v: (lambda r: inn(u, v) - v3([0, (.024 + .007 * abs(sin(u * 9 * PI) * sin(v * 9 * PI)) ** .5) * (1 - r) - .018 * r, 0]))(rib((1 - 2 * u) * .990, lerp(.006, .994, v))); mid_ = lambda l: sorted({*l, *[clamp((i + k) / 9) for i in range(10) for k in (0, .5)]}); skin(qu, mid_(Ui), mid_(Vi), (0, -1, 0), M('cloth', wool))
        G = M('part', '#5c5148')
        with half(): p = f(hinges, .035) - v3([0, .0482, 0]); e = -1 if front else 1; sweep([p + v3([0, .002, -e * .05]), p + v3([0, 0, 0]), p + v3([0, -.004, e * .030]), p + v3([0, -.022, e * .048])], round_rect(.005, .030, .0015, 1), G, out=(0, 1, 0)); [cyl(.007, .0095, p + v3([0, -.0058, -e * z]), M('metal', STEEL), seg=6, r=.001) for z in (.012, .036)]
        p = f(0, .950) - v3([0, .0490, 0]); box((.075, .006, .040), p, G, r=.002); tube([p + v3([-.016, 0, 0]), p + v3([-.016, -.034, 0]), p + v3([.016, -.034, 0]), p + v3([.016, 0, 0])], .0048, M('metal', STEEL), seg=8, res=3)
    return f


# ------------------------------------------------------------------ inside
def pile(c, k=.10):
    """carpet: no two tufts are quite the same"""
    def f(p, n): v = math.sin(p[0] * 911.3 + p[2] * 677.7 + p[1] * 433.1) * 43758.5; return shade(c, 1 - k + 2 * k * (v - math.floor(v)))
    return f
def roof2(s, liner, mat, seams=(.24, .5, .76), gutter=None, sag=.010, paint=None, rail=None, thread=None, us=None, dome=.42):
    """the roof, a sewn lining stretched over bows, a stuffed rail over the doors, the gutter outside"""
    A = [-1, -.997, -.985, -.96, -.91, -.82, -.68, -.45, -.2, 0, .2, .45, .68, .82, .91, .96, .985, .997, 1]; sheet(lambda u, v: s.roof(u * 2 - 1, v), [(a + 1) / 2 for a in A], [0, .02, .08, .25, .5, .75, .92, .98, 1], lambda p: (p[0], 1, 0), M('paint', paint or '#ffffff', 'roof'), r=.006, deep=.020, back=M('matte', '#8d8172')); m = M(mat, liner); B = [0, *seams, 1]
    def lin(a, b):
        i = next((i for i in range(len(B) - 1) if b <= B[i + 1]), len(B) - 2); t = (b - B[i]) / (B[i + 1] - B[i]); p = v3(s.roof(a * .955, lerp(.03, .97, b))); return v3([p[0], min(p[1], s.H - .022) - .024 - .014 * a ** 6 - sag * (1 - abs(2 * t - 1) ** 2.6) * (1 - a ** 6), p[2]])
    for i in range(len(B) - 1): skin(lambda u, v: lin(u * 2 - 1, lerp(B[i], B[i + 1], v)), [0, .02, .07, .18, .34, .5, .66, .82, .93, .98, 1], [0, .08, .28, .5, .72, .92, 1], (0, -1, 0), m)
    for b in seams: P = [lin(a, b) - v3([0, .0035, 0]) for a in span(-1, 1, 16)]; piping(P, M(mat, shade(liner, .90)), .0045, 5); [stitches([p + v3([0, -.0018, k * .010]) for p in P], (0, -1, 0), thread or shade(liner, 1.15 if liner < '#c' else .72), .020) for k in (1, -1)]
    zA, zR = s.zA(s.yg - .01), s.zR(s.yg - .01); R = rail or M(mat, shade(liner, .86))
    with half():
        P = [(s.up(z, s.yg) - .030, s.yg - .006 + .010 * smooth(.12, 0, min(z - zR, zA - z)), z) for z in (zR + .012, zR + .05, zR + .12, lerp(zR, zA, .3), (zR + zA) / 2, lerp(zR, zA, .7), zA - .12, zA - .05, zA - .012)]; sweep(P, round_rect(.040, .052, .015, 3), R); piping([v3(p) + v3([-.019, .020, 0]) for p in P], M(mat, shade(liner, .78)), .0045)
        sweep([(s.roof(1, b)[0] + .003, s.yg - .002, s.roof(1, b)[2]) for b in span(0, 1, 16)], [(-.008, -.006), (.013, -.007), (.0165, -.003), (.0165, .005), (.013, .0055), (.0115, .0), (-.002, .0005), (-.008, .003)], gutter or PAINT(.96), sharp=50)
    for b in (.018, .982): d = 1 if b > .5 else -1; sweep([v3(s.roof(a * .95, lerp(.03, .97, b))) - v3([0, .028 + .004, -d * .012]) for a in span(-1, 1, 16)], round_rect(.022, .040, .009, 2), R, out=(0, 1, 0))
    if dome:
        T = frame(lin(0, dome) - v3([0, .0005, 0]), (0, -1, 0), (0, 0, 1)); rim(T, oval(.125, .068, 3.2, 28), [(-.003, -.008), (-.003, .006), (.006, .007), (.010, .003), (.010, -.003), (.006, -.008)], M('metal', '#d8d1c2')); flute(T, .118, .062, M('plastic', '#f4ecd2'), n=9, puff=.016, r=.12); box((.012, .006, .016), T(.052, 0, .012), M('plastic', '#2a2624'), r=.002)
    return lin
def visor(s, x, w=.34, m=None, trim_=None, at_b=.965, h=.150, mirror=False):
    """a sun visor on its rod, folded up"""
    p = v3(s.roof(x / s.up(s.zw, s.yg), at_b)); y, z = p[1] - .050, p[2] - .035; k = math.copysign(1, x); pad((w, .018, h), (x, y - .006, z - h / 2 - .004), m, (-6, 0, 0), r=.18, n=4, puff=.002); R = [(x + a, y - .0165 - .012 * b, z - h / 2 - .004 + b * h) for a, b in [(sx * w * .455, t) for sx, t in ((-1, -.42), (1, -.42), (1, .40), (-1, .40))]]; [stitches([R[i], R[(i + 1) % 4]], (0, -1, 0), trim_ or '#e6dabb', .013) for i in range(4)]; rod((x - k * w * .52, y + .004, z), (x + k * w * .54, y + .004, z), .0052, CR(), 8)
    for a in (-.52, .54): q = v3([x + k * w * a, y + .004, z]); rod(q, q + v3([0, .024, .010]), .0050, CR(), 7); cup(frame(q + v3([0, .020, .008]), (0, -1, 0), (0, 0, 1)), oval(.034, .022, 2.6, 14), [(1, -.004), (.95, .004), (.02, .006)], CR())
    if mirror: T = frame((x, y - .0205, z - h / 2), (0, -1, 0), (0, 0, 1)); rim(T, round_rect(.13, .070, .010, 3), [(-.002, -.004), (-.002, .003), (.003, .003), (.004, -.002), (.003, -.004)], CR()); sheet(lambda u, v: T((u - .5) * .124, (v - .5) * .064, .0012), 1, 1, (0, -1, 0), M('chrome', '#eef2f0'), hem=False)
def strap(s, k, za, zb, m, y=None):
    """a loop to hold on to, screwed under the rail"""
    y = s.yg - .040 if y is None else y; X = lambda z, b: k * (s.up(z, y) - .042 - .012 * b); P = [(X(lerp(za, zb, t), sin(t * PI)), y - .030 * max(0, sin(t * PI)) ** .5, lerp(za, zb, t)) for t in (0, .04, .10, .2, .35, .5, .65, .8, .90, .96, 1)]; sweep(P, round_rect(.007, .020, .003, 2), m, out=(k, 0, 0)); [box((.016, .026, .024), (X(z, 0) + k * .0065, y, z), CR(), r=.004, seg=2) for z in (za, zb)]
def floor2(s, zr, zf, carpet, kind='carpet', tunnel=.125, th=.055, binding=None, toe=True, W=None, drum=True):
    """floor pan with a carpet that has a sewn edge, tunnel, toe board and the bulkhead towards the engine"""
    fl = s.floor; W = W or (lambda z, y: s.hw(z, y) - .030); C = M(kind, pile(carpet)); BD = binding or M('leather', shade(carpet, .62)); P_ = M('matte', '#5a5148')
    skin(lambda u, v: [(1 - 2 * u) * (W(lerp(zr, zf, v), fl) + .004), fl - .004, lerp(zr, zf, v)], 4, 8, (0, 1, 0), P_); skin(lambda u, v: [(1 - 2 * u) * (W(lerp(zr, zf, v), fl) + .004), fl - .0275, lerp(zr, zf, v)], 2, 4, (0, -1, 0), M('part', '#3f3732'))
    bend_ = lambda x: th * max(0, 1 - (abs(x) / tunnel) ** 3.2) ** .5 if tunnel and abs(x) < tunnel else 0; zt = zf - .205; X = sorted({-1, 1, -.55, .55, *([k * t * tunnel / .8 for k in (1, -1) for t in (1.0, .97, .90, .78, .6, .3, 0)] if tunnel else (0,))}); f = lambda u, v: (lambda z: (lambda x: [x, fl + .006 + bend_(x), z])((1 - 2 * u) * (W(z, fl) - .004)))(lerp(zr + .012, zt, v)); sheet(f, [(1 + x) / 2 for x in X], [0, .015, .25, .5, .75, .985, 1], (0, 1, 0), C, r=.004, deep=.008)
    e = [(lambda z: (k * (W(z, fl) - .010), fl + .008, z))(lerp(zr + .012, zt, t)) for k in (1,) for t in span(0, 1, 6)]
    for k in (1, -1): sweep([(k * p[0], p[1], p[2]) for p in e], round_rect(.008, .016, .003, 1), BD, out=(0, 1, 0))
    if toe:
        top = lambda z: s.ft(z) - .045; F1 = lambda u, v: (lambda t: [(1 - 2 * u) * (W(lerp(zt, zf, t), fl + .1) - .003), fl + .006 + .235 * t ** 1.25 + bend_((1 - 2 * u) * W(zt, fl)) * (1 - t), lerp(zt - .004, zf - .016, t)])(v); sheet(F1, [(1 + x) / 2 for x in X], [0, .2, .45, .7, 1], (0, 1, -1), C, r=.004, deep=.010)
        for d, m in ((1, M('matte', PRIMER)), (-1, C)): skin(lambda u, v, d=d: [(2 * u - 1) * (s.hw(zf, lerp(s.clear + .07, top(zf), v)) - .026), lerp(s.clear + .07, top(zf), v), zf + .008 * d], 4, 4, (0, 0, d), m)
def heelpad(x, y, z, w=.30, d=.24, col='#2a2725', bars=7, name=None):
    """a rubber mat with raised bars, sewn to the carpet"""
    m = M('rubber', col); sheet(lambda u, v: [x + (.5 - u) * w, y + .0045, z + (v - .5) * d], 1, 1, (0, 1, 0), m, r=.003, deep=.006); [sheet(lambda u, v: (lambda t: [x + (.5 - u) * w * .84, y + .0045 + .0045 * sin(v * PI) ** .5, z + (t + (v - .5) * .55 / bars) * d])((i + .5) / bars * .80 - .40), [0, .02, .98, 1], [0, .2, .5, .8, 1], (0, 1, 0), M('rubber', shade(col, 1.25)), hem=False) for i in range(bars)]
def sillplate(s, d, m=None, txt=None, x=None):
    """a ribbed kick plate on the ledge of a door"""
    z0, z1 = d['z0'] + .05, d['z1'] - .05; X = x or (lambda z: s.hw(z, s.sill) - .020); y = s.sill + .009; f = lambda u, v: [X(z := lerp(z0, z1, v)) - .062 * u, y + .0014 * (abs(((u * 4) % 1) - .5) < .28 and .06 < u < .94), z]; sheet(f, sorted({0, .04, .96, 1, *[clamp((i + q) / 4) for i in range(4) for q in (.20, .80)]}), 2, (0, 1, 0), m or M('metal', '#c4bca9'), r=.0015, deep=.007); [screw(frame((X(z) - k, y, z), (0, 1, 0), (0, 0, 1)), .0045) for z in (z0 + .02, z1 - .02) for k in (.005, .057)]
def door2(s, slot, skin_, card, frame_=None, ext=(.005, .005), vent=0., bead=None, step=.11, hinges=True, glass_seal=True, fr=(.024, .034), latch=True):
    """a left door, drawn where it hangs. skin_(z0, z1): draws its outside. card(d): draws what is on the inside, d has the measures. Window and winder come from the game"""
    d = dict(next(q for q in s.doors[slot[-1]] if q['slot'] == slot)); z0, z1 = d['z0'] + ext[0], d['z1'] - ext[1]; y1 = d['top'] - .012; zF = lambda y: min(z1 - .010, s.zA(y) - .078); zE = lambda y: max(z0 + .010, s.zR(y) + .08); fm = frame_ or PAINT(name='frame'); R = M('rubber', RUBBER)
    low = lambda z: max(s.sill, s.under(z) + .012) + .010; inn = lambda z, y, o=.056: s.hw(z, y) - o - .010 * smooth(s.belt - .02, s.sill + .1, y); hy = s.belt - .15; d.update(a=z0, b=z1, y1=y1, low=low, inn=inn, hy=hy, wz=lerp(d['z0'] + .006, d['z1'] - .006, .66), wy=s.belt - .16, zm=(z0 + z1) / 2, ln=z1 - z0)
    with at(slot):
        skin_(z0, z1); card(d)
        # its own rim of folded sheet, with the rubber that seals it
        I = PAINT(.86); E = [(s.hw(z0 + .012, y) - .0345, y, z0 + .013) for y in span(low(z0) + .01, s.belt - .06, 4)]; E2 = [(s.hw(z1 - .012, y) - .0345, y, z1 - .013) for y in span(low(z1) + .01, s.belt - .06, 4)]
        for L in (E, E2): sweep(L, round_rect(.048, .014, .004, 1), I); piping([v3(p) + v3([-.012, 0, .009 if L is E2 else -.009]) for p in L], R, .0055)
        sweep([(s.hw(z, low(z)) - .032, low(z) + .001, z) for z in s.cols(z0 + .012, z1 - .012, .14)], round_rect(.040, .012, .004, 1), I)
        sweep([(s.hw(z, s.belt) - .040, s.belt - .037, z) for z in span(z0 + .006, z1 - .006, 5)], round_rect(.050, .022, .007, 2), fm)
        if latch: T = frame((s.hw(z0, hy) - .034, hy + .02, z0 - .001), (0, 0, -1)); box((.030, .070, .006), T(0, 0, 0), M('metal', STEEL), r=.002); box((.012, .020, .014), T(0, .004, .006), M('metal', '#b9b2a2'), r=.003); [screw(frame(T(a, b, .003), (0, 0, -1)), .0045) for a in (-.008, .008) for b in (-.026, .026)]
        if hinges:
            for y in (s.sill + .13, s.belt - .15): x = s.hw(z1, y) - .036; sweep([(x, y, z1 - .040), (x, y, z1 + .004), (x + .002, y, z1 + .018)], round_rect(.010, .052, .003, 1), M('part', '#5c5148'), out=(1, 0, 0)); hinge((x + .002, y, z1 + .019), (0, 1, 0), M('metal', '#7f786c'), .066, .0075)
        X = lambda z, y: s.up(z, y) - .014; yb = lambda z: s.ft(z) - .025; za, ze = zF(y1), zE(y1); q_ = lambda t: (sin(t * PI / 2), 1 - cos(t * PI / 2)); R_ = .045; pts = [(X(zF(y), y), y, zF(y)) for y in span(yb(z1), y1 - R_, 5)]; dz = (zF(y1 - R_) - za)
        pts += [(X(z := za + dz * (1 - t) - R_ * (1 - cos(t * PI / 2)), y := y1 - R_ + R_ * sin(t * PI / 2)), y, z) for t in (.25, .5, .75, 1)]; pts += [(X(z := lerp(za - R_, ze + R_, t), y1 + .004 * sin(t * PI)), y1 + .004 * sin(t * PI), z) for t in (.25, .5, .75)]; dz = ze - zE(y1 - R_); pts += [(X(z := ze - dz * (1 - t) + R_ * (1 - cos(t * PI / 2)), y := y1 - R_ + R_ * sin(t * PI / 2)), y, z) for t in (1, .75, .5, .25)]; pts += [(X(zE(y), y), y, zE(y)) for y in span(y1 - R_, yb(z0), 5)]
        sweep(pts, [(.6 * fr[0], -.36 * fr[1]), (.6 * fr[0], .30 * fr[1]), (.3 * fr[0], .5 * fr[1]), (-.4 * fr[0], .5 * fr[1]), (-.6 * fr[0], .30 * fr[1]), (-.6 * fr[0], -.42 * fr[1]), (-.2 * fr[0], -.5 * fr[1]), (.35 * fr[0], -.5 * fr[1])], fm, sharp=50); mid_ = v3([0, (s.belt + y1) / 2, (za + ze) / 2])
        inw = lambda k: [p + unit(v3([0, *(mid_ - v3(p))[1:]])) * k for p in map(v3, pts)]
        if glass_seal: L = inw(fr[1] * .5 + .0062); [sweep([v3(p) + v3([o, 0, 0]) for p in L[1:-1]], round_rect(.0065, .010, .002, 1), R) for o in (.0058, -.0064)]
        if bead: sweep([v3(p) + v3([fr[0] * .62, 0, 0]) for p in inw(.002)[1:-1]], [(-.002, -.006), (.003, -.005), (.004, 0), (.003, .005), (-.002, .006)], bead, out=(1, 0, 0))
        if vent:
            zv = lambda y: zF(y1) - vent + (zF(y) - zF(y1)) * .18; m = bead or CR(); sweep([(X(zv(y), y) - .001, y, zv(y)) for y in span(s.belt - .02, y1 - .008, 4)], round_rect(.018, .013, .004, 2), m); L = [(X(z, y) + .004, y, z) for y, z in [(s.belt + .012, zv(s.belt) + .014), (y1 - .035, zv(y1 - .03) + .014), (y1 - .024, zv(y1 - .02) + .026), (y1 - .024, zF(y1 - .02) - .062), (y1 - .040, zF(y1 - .04) - .037), (s.belt + .020, zF(s.belt + .02) - .034), (s.belt + .012, zF(s.belt + .012) - .040)]]; sweep(L, round_rect(.010, .008, .0025, 1), m, closed=True); T = frame((X(zv(s.belt + .09), s.belt + .09) - .012, s.belt + .09, zv(s.belt + .09) + .012), (-1, 0, 0)); cup(T, circle(.009, 12), [(1, -.004), (1, .010), (.02, .012)], m); tube([T(0, 0, .008), T(-.012, -.004, .012), T(-.030, -.010, .010)], .0038, m, seg=7, res=3)
        for o in (.006, -.036): sweep([(s.hw(z, s.belt) - .040 + o, s.ft(z) + .001, z) for z in span(z0 + .02, z1 - .02, 5)], [(-.004, -.006), (.005, -.004), (.008, 0), (.005, .004), (-.004, .006)], R, out=(0, 1, 0))
        sweep([(s.hw(z, s.belt) - .020, s.ft(z) + .004, z) for z in span(z0 + .004, z1 - .004, 5)], [(-.006, -.007), (.004, -.007), (.0065, -.003), (.0065, .003), (.004, .006), (-.006, .006)], bead or fm, out=(0, 1, 0))
    return d
def crank_plate(d, m=None): T = frame((d['inn'](d['wz'], d['wy'], .0), d['wy'], d['wz']), (-1, 0, 0)); return T
def armrest(T, l, m, m2=None, w=.058, h=.050, thread='#e6dabb'):
    """a stuffed armrest with a hollow at one end to pull the door by. T on the lining: a forwards"""
    P = [(-1, .0), (-.985, .55), (-.93, .86), (-.80, 1), (-.45, 1), (-.1, .98), (.25, .96), (.50, .98), (.72, .92), (.86, .70), (.95, .40), (1, .0)]; up = lambda t: .012 * smooth(-.2, .8, t); f = lambda u, v: (lambda t, a: (lambda k: T(t * l / 2, h * .5 * -cos(a) * (.55 + .45 * k) + up(t), w * k * max(0, sin(a)) ** .62))(float(np.interp(t, [p[0] for p in P], [p[1] for p in P]))))(2 * u - 1, v * PI); sheet(f, [(p[0] + 1) / 2 for p in P], [0, .05, .13, .25, .4, .55, .7, .84, .93, .98, 1], axes_(T)[2], m, hem=False)
    stitches([f(lerp(.07, .90, t), .80) + axes_(T)[1] * .0006 for t in span(0, 1, 14)], axes_(T)[1], thread, .013)
    if m2: trim([f(lerp(.06, .92, t), .5) - axes_(T)[2] * .001 for t in span(0, 1, 9)], axes_(T)[2], .014, .005, m2)
def inner_handle(T, m):
    """the lever that opens the door from inside, in a dished plate"""
    cup(T, oval(.056, .056, 2.2, 22), [(1, -.002), (.98, .004), (.86, .006), (.70, .004), (.34, .006), (.30, .016), (.02, .018)], m); tube([T(0, 0, .012), T(-.014, .001, .024), T(-.045, .003, .027), T(-.098, .001, .022)], .0060, m, seg=9, res=4, radii=[1.1, 1.0, 1.15, .75]); ball(.0052, T(-.098, .001, .022), m, seg=8)
def gille(T, w, h, m, n=7, slats=None, deep=.006, r=.012):
    """a pressed cover with slots, for a speaker or for air"""
    sheet(lambda u, v: T((u - .5) * w, (v - .5) * h, .006 + .003 * (1 - abs(2 * u - 1) ** 5) * (1 - abs(2 * v - 1) ** 5)), [0, .05, .2, .5, .8, .95, 1], [0, .08, .3, .5, .7, .92, 1], axes_(T)[2], m, r=.003, deep=.010)
    for i in range(n): b = lerp(-.36, .36, i / (n - 1)) * h; w2 = w * .80 * (1 - .22 * abs(2 * i / (n - 1) - 1) ** 2); cup(frame(T(0, b, .0100), axes_(T)[2], axes_(T)[1]), oval(w2, h * .40 / n, 5, 20), [(1, .0008), (.98, .0012), (.02, .0012)], slats or M('matte', '#100e0c')); trim([T(-w2 * .49, b + h * .24 / n, .0105), T(w2 * .49, b + h * .24 / n, .0105)], axes_(T)[2], h * .16 / n, .0025, m)


def flutes(n, deep=.008, soft=.45): return ([2 * (i + k) / n - 1 for i in range(n) for k in (0, .16, .5, .84)] + [1.], lambda q, v: -deep * (1 - abs(sin((q + 1) / 2 * n * PI)) ** soft))
def biscuits(n, rows, deep=.009, w=.018):
    """squares: seams both ways. rows: places 0..1 of the section"""
    g = lambda d: math.exp(-(d / .35) ** 2); return ([2 * (i + k) / n - 1 for i in range(n) for k in (0, .10, .32, .68, .90)] + [1.], lambda q, v: -deep * max(g((abs(((q + 1) / 2 * n + .5) % 1 - .5)) / .16), max((math.exp(-((v - r) / w) ** 2) for r in rows), default=0)))
def plainly(): return ([-1, -.8, -.4, 0, .4, .8, 1], lambda q, v: 0.)
def stuff(prof, W, put, m, mm=None, pat=None, bolster=.0, rise=0., q0=.12, q1=.96, ends_=.30, across=(), groove=.008, belly=.006, skip=None):
    """a cushion out of its section, like loaf() of car.py, but what is sewn into its middle is any pattern: pat = (steps across -1..1, f(q, v) -> how far it stands out). skip: (v0, v1), a part of the section nobody sees"""
    P = [v3((*p, 0)) for p in prof]; L = [0.]
    for p, q in zip(P, P[1:]): L.append(L[-1] + float(np.linalg.norm(q - p)))
    fx, fy = curve([(l / L[-1], p[0]) for l, p in zip(L, P)]), curve([(l / L[-1], p[1]) for l, p in zip(L, P)]); c = (sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)); qb = 1 - 2 * bolster / W if bolster else .955; steps, pf = pat or plainly()
    def f(q, v):
        d, h = fx(v), fy(v); e = 1e-3; tx, ty = fx(min(1, v + e)) - fx(max(0, v - e)), fy(min(1, v + e)) - fy(max(0, v - e)); l = math.hypot(tx, ty) or 1; nx, ny = ty / l, -tx / l
        if (d - c[0]) * nx + (h - c[1]) * ny < 0: nx, ny = -nx, -ny
        E = max(0, 1 - abs(q) ** 14) ** ends_; face = smooth(q0 - .06, q0 + .04, v) * smooth(q1 + .04, q1 - .06, v); o = 0.; A = abs(q)
        if A < qb: o += face * (pf(q / qb, v) + belly * (1 - (q / qb) ** 2))
        elif bolster: k = (A - qb) / (1 - qb); o += rise * face * sin(min(1, k * 1.25) * PI) ** .6 if k < .8 else 0
        for s_ in across: o -= groove * .9 * math.exp(-((v - s_) / .012) ** 2)
        if bolster: o -= groove * face * math.exp(-((A - qb) * W / .010) ** 2)
        return put(q * W / 2, c[1] + (h - c[1]) * E + ny * o * E, c[0] + (d - c[0]) * E + nx * o * E)
    ks = [l / L[-1] for l in L]; vs = sorted({*ks, *[(a + b) / 2 for a, b in zip(ks, ks[1:]) if b - a > .035], *[s_ + k for s_ in across for k in (-.024, -.010, 0, .010, .024)]}); vs = [v for i, v in enumerate(vs) if i == 0 or v - vs[i - 1] > .006]; mid = v3(put(0, c[1], c[0])); out = lambda p: v3(p) - mid
    vv = [vs] if not skip else [[v for v in vs if v <= skip[0]], [v for v in vs if v >= skip[1]]]; us = sorted({round(qb * q, 4) for q in steps}); side_ = [qb, *([lerp(qb, 1, k) for k in (.12, .3, .5, .7, .84, .95)] if bolster else [lerp(qb, 1, k) for k in (.4, .75, .95)]), 1]
    for V in vv:
        if len(V) < 2: continue
        n = lambda v: lerp(V[0], V[-1], v); w_ = [(v - V[0]) / (V[-1] - V[0]) for v in V]; sheet(lambda u, v: f(lerp(us[0], us[-1], u), n(v)), [(q - us[0]) / (us[-1] - us[0]) for q in us], w_, out, mm or m, hem=False)
        for k in (1, -1): l = sorted(k * q for q in side_); sheet(lambda u, v: f(lerp(l[0], l[-1], u), n(v)), [(q - l[0]) / (l[-1] - l[0]) for q in l], w_, out, m, hem=False)
    return f, qb


def chair(s, slot, main, insert, kind='leather', kind2=None, by=None, rest=None, lean=11, pat=None, pat2=None, bol=.075, puff=.012, band=.70, x=None, w=None, across1=(), across2=(), pipe=None, shield=None, back='pocket', legs=True, belt=None, thread='#e6dabb', D=None, thick=1., button=0, rail=True, shoulder=.0, taper=lambda t: 1., nose=1., skirt=None, bandm=None, shellm=None, waist=None):
    """a stuffed armchair in the box of its slot: cushion and back with a sewn pattern between two bolsters, piping, a shell behind it with a pocket and a bar, side shields, a frame on rails with a skirt round it.
    outline of the back: taper(t) its width at the height t -1..1, shoulder: how far its upper corners hang. band: above it the back is of the main stuff again (or bandm)"""
    S0 = s.S[slot]; w0, h, d = S0['size']; x0, y0, z0 = S0['at']; w = w or w0; x0 = x0 if x is None else x; B = y0 - h / 2; by = h * .26 if by is None else by; rest = h * .70 if rest is None else rest; t = math.radians(lean); D = D or d - .085; V, V2 = M(kind, main), M(kind2 or kind, insert); PP = M('plastic', pipe) if pipe else None; ST, IR = M('metal', STEEL), M('part', '#3a3430'); bz = -d / 2 + .088 + sin(t) * rest; R = rest / 2; k_ = thick
    rot = lambda p, c, a: (c[0] + p[0], c[1] + p[1] * cos(a) - p[2] * sin(a), c[2] + p[1] * sin(a) + p[2] * cos(a)); c1, a1 = (x0, B + by, z0 + d / 2 - .010 - D / 2), math.radians(-4); c2 = (x0, B + by + .050 + R * cos(t), z0 + bz - R * sin(t)); on1 = lambda x, y, z: rot((x, y, z), c1, a1)
    def on2(x, y, z): r = clamp(y / R, -1.2, 1.3); a = abs(x) / (w / 2); return rot((x * taper(r), y - shoulder * a ** 3 * smooth(-.1, 1, r), z), c2, -t)
    if kind == (kind2 or kind) and band < 1 and not bandm: ins_ = M(kind, (lambda p, n: insert if (p[1] - c2[1]) * cos(t) - (p[2] - c2[2]) * sin(t) < R * (2 * band - 1) and (p[2] - c2[2]) * cos(t) + (p[1] - c2[1]) * sin(t) > .012 else main))
    else: ins_ = V2
    with at(slot):
        pat = pat or flutes(6); pat2 = pat2 or pat; n_ = nose; f1, q1 = stuff([(-D / 2 + .012, -.066), (-D / 2, -.02), (-D / 2 + .006, .040), (-D / 2 + .045, .060), (-D * .2, .056), (D * .10, .064), (D / 2 - .10, .078 * n_), (D / 2 - .045, .076 * n_), (D / 2 - .012, .054 * n_), (D / 2 - .001, .018), (D / 2 - .004, -.022), (D / 2 - .016, -.054), (D / 2 - .035, -.070)], w, on1, V, V2, pat, bol, puff, across=across1, q0=.20, q1=.86, groove=.007)
        prof2 = [(.018, -R * .99), (.052, -R * .94), (.070 * k_, -R * .62), (.068 * k_, -R * .1), (.060 * k_, R * .40), (.056 * k_, R * .74), (.044, R * .93), (.012, R * 1.0), (-.024, R * .97), (-.046, R * .82), (-.050, R * .3), (-.050, -R * .5), (-.046, -R * .92), (-.028, -R * .99)]; L = [0.]
        for p, q in zip(prof2, prof2[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        at_h = lambda b: float(np.interp(R * (2 * b - 1), [p[1] for p in prof2[1:7]], L[1:7])) / L[-1]; sb = at_h(band) if band < 1 else 2.; vk = L[9] / L[-1], L[12] / L[-1]; f2, q2 = stuff(prof2, w * .985, on2, V, ins_, pat2, bol, puff, across=(*[at_h(a) for a in across2], *((sb,) if band < 1 else ())), q0=.09, q1=.40, skip=vk if back else None)
        if PP:
            for f_, q_, r_ in ((f1, q1, span(.14, .93, 16)), (f2, q2, span(.05, .55, 14))): [piping([off(f_, k * (q_ + .004), v, .0068, .002) for v in r_], PP, .0048, 5) for k in (1, -1)]
            for f_, r_ in ((f1, (.90, .115)), (f2, (.70, .44))): piping([off(f_, q, r_[0], .002) for q in span(-.95, .95, 12)], PP, .0036, 5)
        elif bol:
            for f_, q_, r_ in ((f1, q1 + .022, span(.16, .90, 16)), (f2, q2 + .022, span(.07, .50, 14))): [stitches([off(f_, k * q_, v, .0006) for v in r_], (0, .7, .7), thread, .014) for k in (1, -1)]
        if band < 1: stitches([off(f2, q, sb + .020, .0006) for q in span(-q2 * .97, q2 * .97, 14)], (0, .3, 1), thread, .013)
        for i in range(1, button): ball(.009, v3(f2((2 * i / button - 1) * q2, sb if band < 1 else at_h(.6))), V, (1, 1, .6), 8)
        nb = unit(v3(on2(0, 0, -1)) - v3(on2(0, 0, 0)))
        if back:                                                        # the shell behind it, a pocket with a rubber band, a bright bar for the hands of those behind
            sm = shellm or M(kind, shade(main, .80)); sh = lambda u, v: on2((u - .5) * w * .93, lerp(-R * .92, R * .88, v), -.0465 - .015 * (1 - abs(2 * u - 1) ** 5) * (1 - abs(2 * v - 1) ** 7)); sheet(sh, [0, .04, .15, .5, .85, .96, 1], [0, .04, .15, .5, .85, .96, 1], nb, sm, r=.004, deep=.008); q = [(.05, .06), (.05, .94), (.95, .94), (.95, .06), (.05, .06)]; [stitches([v3(sh(lerp(a0, a1_, t_), lerp(b0, b1, t_))) + nb * .0012 for t_ in span(0, 1, 5)], nb, thread, .015) for (a0, b0), (a1_, b1) in zip(q, q[1:])]
            if back == 'pocket': pk = lambda u, v: v3(sh(lerp(.14, .86, u), lerp(.12, .50, v))) + nb * (.003 + .012 * v ** 2 * (1 - abs(2 * u - 1) ** 4)); sheet(pk, [0, .05, .2, .5, .8, .95, 1], [0, .1, .5, .9, 1], nb, M(kind, shade(main, .66)), r=.004, deep=.006); piping([pk(u, 1) for u in span(0, 1, 8)], M(kind, shade(main, .5)), .0055)
            if rail: tube([v3(sh(.20, .80)), v3(sh(.20, .80)) + nb * .030, v3(sh(.26, .815)) + nb * .036, v3(sh(.74, .815)) + nb * .036, v3(sh(.80, .80)) + nb * .030, v3(sh(.80, .80))], .0068, CR(), seg=8, res=3); [cup(frame(v3(sh(u, .80)) + nb * .001, nb), circle(.014, 12), [(1, 0), (.9, .004), (.5, .006)], CR()) for u in (.20, .80)]
        for k in (1, -1):                                               # shields at the sides: they hide the joint, with a knob to set the back
            T = frame(on1(k * (w / 2 - .003), -.050, -.010), (k, 0, 0)); e = -k; m = M(*shield) if shield else M('plastic', '#2a2725'); O = [(-D * .47, -.030), (-D * .47, .012), (-D * .30, .018), (D * .10, .022), (D * .26, .046), (D * .36, .112), (D * .40, .126), (D * .45, .122), (D * .49, .06), (D * .49, -.010), (D * .44, -.036)]; O = [(e * a, b) for a, b in (O if e < 0 else O[::-1])]; n_ = axes_(T)[2]; c_ = (e * D * .12, .000)
            sweep([T(a, b, .008) for a, b in O], [(-.012, -.004), (.004, -.004), (.0055, 0), (.004, .004), (-.012, .004)], m, out=n_, closed=True); Q_ = [(lerp(a, c_[0], .05), lerp(b, c_[1], .05)) for a, b in O]; mesh([T(*c_, .0135), *[T(a, b, .010) for a, b in Q_]], [[0, i + 1, (i + 1) % len(O) + 1] for i in range(len(O))], m, sharp=60); J = frame(T(e * D * .41, .030, .012), n_); cup(J, circle(.025, 18), [(1, -.006), (.98, .006), (.86, .009), (.80, .006), (.4, .007), (.02, .008)], CR() if shield else M('plastic', '#1c1a19'))
        if skirt:                                                       # a cloth or tin skirt from the cushion to the floor, with a strip along its foot
            yb = s.floor + .012; zb, ze = z0 - d / 2 + .13, z0 + d / 2 - .055; X = w / 2 - .035; L_ = [(X, zb), (X, ze - .03), (X - .010, ze - .010), (X - .03, ze), (-X + .03, ze), (-X + .010, ze - .010), (-X, ze - .03), (-X, zb)]; mesh([(x0 + a, y, z) for a, z in L_ for y in (yb, B + by - .052)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(7)], skirt, sharp=50); mesh([(x0 + a * .98, y, z - .004) for a, z in L_ for y in (yb, B + by - .052)], [[2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i] for i in range(7)], skirt, sharp=50); trim([(x0 + a, yb + .010, z) for a, z in L_], lambda i, p: (p[0] - x0, 0, (p[2] - z0) * 1.2), .012, .004, CR() if shield else M('plastic', '#1c1a19'))
        if legs:
            for k in (1, -1):
                xk = x0 + k * w * .36; box((.034, .018, d * .90), (xk, B + .009, z0), IR, r=.003); box((.020, .014, d * .74), (xk, B + .025, z0 + .01), ST, r=.002)
                for z in (-.13, .13): sweep([(xk, B + .030, z0 + z), (xk, B + by - .072, z0 + z + .02)], [(-.004, -.026), (.004, -.026), (.004, .026), (-.004, .026)], IR, out=(1, 0, 0)); cyl(.008, .014, (xk + k * .006, B + .046, z0 + z), ST, 'x', seg=6, r=.001)
            box((w * .88, .022, D * .86), on1(0, -.076, 0), M('part', '#2b2725'), (-4, 0, 0), r=.006)
            if not skirt:
                for i in range(5): z = lerp(-.36, .36, i / 4) * D; tube([on1(-w * .42, -.088, z), *[on1(lerp(-w * .36, w * .36, j / 8), -.090 + .004 * (j % 2), z + .018 * (1 if j % 2 else -1)) for j in range(9)], on1(w * .42, -.088, z)], .0026, ST, seg=5, res=1)
            tube([on1(w * .10, -.080, D / 2 - .07), on1(w * .12, -.086, D / 2 + .004), on1(w * .30, -.086, D / 2 + .006), on1(w * .32, -.080, D / 2 - .07)], .0055, ST, seg=7, res=3)
        if belt:
            k = -math.copysign(1, x0 or 1); p = v3([x0 + k * (w / 2 - .030), B + by - .030, z0 - d * .24]); q = p + v3([k * .042, .100, .045]); sweep([p, lerp(p, q, .5) + v3([k * .010, 0, 0]), q], round_rect(.004, .040, .001, 1), M('cloth', belt), out=(1, 0, 0)); box((.016, .058, .050), q + v3([k * .004, .028, .012]), CR(), (20, 0, -9 * k), r=.004, seg=2); box((.007, .024, .032), q + v3([k * .013, .030, .013]), M('plastic', '#a8302a'), (20, 0, -9 * k), r=.002)
    return f1, f2, on1, on2


def footwell(s, zf, yu, driver=1, carpet='#5b4034', heater=None, tin='#5d6a63', W=None, name='WARM AIR', fuse=None, lamp_=None):
    """what one finds with one's feet and on one's back under the dashboard: heater with hoses, looms tied up, fuse box, a flap for air, pulls. zf: the bulkhead, yu: underside of the dashboard, driver: +1 left, -1 right"""
    T_ = M('part', tin); R = M('rubber', '#24211f'); W = W or (lambda z, y: s.hw(z, y) - .034); ST = M('metal', STEEL); z0 = zf - .012
    if heater:                                                          # a tin box on the bulkhead: grille with flaps, fan housing, a knob, two hoses with clips
        x, y, w, h, d = heater; z = z0 - d; f = lambda u, v: (lambda a, b: [x + a * w / 2, y + b * h / 2, z - .008 * (1 - abs(a) ** 4) * (1 - abs(b) ** 4)])(1 - 2 * u, 2 * v - 1); sheet(f, [0, .06, .2, .5, .8, .94, 1], [0, .08, .3, .7, .92, 1], (0, 0, -1), T_, r=.012, deep=d - .004); T = frame(v3(f(.5, .40)), (0, 0, -1)); rim(T, round_rect(w * .72, h * .46, .008, 3), [(-.003, -.004), (-.003, .003), (.004, .003), (.005, -.002), (.003, -.004)], CR()); cup(T, round_rect(w * .72, h * .46, .008, 3), [(1, .0008), (.02, .0008)], M('matte', '#0d0b0a'))
        for i in range(4): b = lerp(-.32, .32, i / 3) * h * .46; sheet(lambda u, v: T((u - .5) * w * .68, b + (v - .5) * h * .085, .002 + .008 * v), 1, 1, (0, .4, -1), T_, r=.0008, deep=.0015, back=T_)
        P = frame(v3(f(.5, .82)), (0, 0, -1)); cup(P, round_rect(w * .46, h * .13, .003, 2), [(1, -.002), (1, .002), (.02, .002)], M('metal', '#c4bca9')); letters(name, h * .085, frame(P(0, 0, .002), (0, 0, -1)), M('matte', '#22201d'), deep=.0004, fat=.0002); K_ = frame(v3(f(.90, .82)), (0, 0, -1)); cup(K_, circle(.010, 14), [(.6, 0), (.6, .008), (1, .010), (.94, .018), (.02, .020)], M('plastic', '#7a241d'))
        [screw(frame(v3(f(u, v)), (0, 0, -1)), .0045) for u in (.07, .93) for v in (.09, .91) if (u, v) != (.93, .91)]
        lathe([(.001, .044), (.026, .042), (.040, .032), (.044, .008), (.044, -.02)], (x - driver * w * .5, y, z + d * .5), M('part', shade(tin, .7)), rot=(0, 0, 90 * driver), seg=18)
        for i, dy in enumerate((-.25, .20)): e = x + driver * w * .5; q = [(e - driver * .004, y + dy * h, z + d * .55), (e + driver * .035, y + dy * h, z + d * .55), (e + driver * .060, y + dy * h - .012, z + d * .70), (e + driver * .062, y + dy * h - .020, z0 + .004)]; tube(q, .0125, R, seg=9, res=3); ring(.0135, .0024, lerp(v3(q[0]), v3(q[1]), .45), ST, 'x', seg=12, n=5)
    y = yu - .012; L = [(W(zf - .06, y) - .02, y - .02, zf - .035), (.30, y, zf - .045), (0, y - .012, zf - .035), (-.30, y, zf - .045), (-W(zf - .06, y) + .02, y - .02, zf - .035)]; loom(L, r=.0095, bands=6)
    [tube([(x, y - .004, zf - .042), (x + .02, y - .040, zf - .060), (x + .005, y - .030, zf - .085), (x - .01, y + .030, zf - .11)], .0026, M('plastic', c), seg=5, res=3) for x, c in ((driver * .20, '#a8372a'), (driver * .212, '#c9a23a'), (-driver * .10, '#2f4a6b'), (-driver * .115, '#a8372a'))]
    if fuse:                                                            # a small bakelite box with a glass lid, fuses in it
        T = frame(fuse, (0, .25, -1)); cup(T, round_rect(.115, .060, .006, 3), [(1, -.03), (1, .008), (.96, .010), (.90, .010), (.90, .004), (.02, .004)], M('plastic', '#2a211c'))
        for i in range(5): a = lerp(-.038, .038, i / 4); tube([T(a, -.016, .008), T(a, .016, .008)], .0042, M('plastic', ('#d8d0bb', '#a8372a', '#d8d0bb', '#c9a23a', '#2f4a6b')[i]), seg=7, res=1); [rod(T(a, b, .008), T(a, b * 1.35, .008), .0046, M('metal', '#b39a5a'), 7) for b in (-.015, .015)]
    if lamp_: T = frame(lamp_, (0, -1, 0), (0, 0, 1)); cup(T, circle(.011, 12), [(1, -.004), (1, .006), (.7, .012), (.02, .013)], M('plastic', '#e9dfc2'))
def pull(p, word=None, col='#1c1a19', n=(0, -.25, -1), l=.055, lab='#d8d0bb'):
    """a T-shaped handle on a cable: bonnet, choke, air"""
    T = frame(p, n); m = CR(); cup(T, circle(.012, 12), [(1.1, -.004), (1, .004), (.6, .006)], m); rod(T(0, 0, 0), T(0, 0, .024), .0042, m, 7); pad((l, .016, .018), T(0, 0, .030), M('plastic', col), r=.5, n=2)
    if word: letters(word, .008, frame(T(0, 0, .0395), n), M('matte', lab), deep=.0004, fat=.0002)
def flap(T, w=.13, h=.085, m=None, tin='#5d6a63'):
    """a small door for air in the kick panel"""
    m = m or CR(); rim(T, round_rect(w, h, .012, 3), [(-.003, -.004), (-.003, .003), (.004, .003), (.005, -.001), (.004, -.004)], m); sheet(lambda u, v: T((u - .5) * (w - .012), (v - .5) * (h - .012), .003 + .010 * v), 2, 2, axes_(T)[2], M('part', tin), r=.003, deep=.003); K_ = frame(T(0, h * .28, .011), axes_(T)[2]); cup(K_, circle(.008, 12), [(.6, 0), (.6, .006), (1, .008), (.9, .014), (.02, .015)], M('plastic', '#1c1a19')); gauze(lambda u, v: T((u - .5) * (w - .010), (v - .5) * (h - .010), .0015), 14, 9, m, w=.0012)
def treads(P, W, th=.0045, n=9, col='#24211f', out=(0, 1, -1)):
    """rubber ribs across a sloping board. P: lower and upper line (x left, x right, y, z)"""
    (a, b), (c, d) = P; m = M('rubber', col); f = lambda u, v: lerp(lerp(v3(a), v3(b), u), lerp(v3(c), v3(d), u), v); no = unit(v3(out)); sheet(lambda u, v: f(u, v) + no * .004, 1, 1, out, m, r=.003, deep=.006)
    for i in range(n): v0 = (i + .5) / n; trim([f(u, lerp(.06, .94, v0)) + no * .004 for u in (.05, .95)], out, .011, th, M('rubber', shade(col, 1.3)))


class Board:
    deep = .016
    """a dashboard out of one line: P [(z, y), ...] from the windscreen over the edge to the knees, hx: half its width at the front. It is drawn in strips (part), on(x, y, o) is a place on its face, o in front of it.
    keep: the hollow in front of the dials: (how far beside them, how far under them)"""
    def __init__(s, form, P, i_face, hx=None, bow=.022, keep=(.045, .055), hollow=True, radio=None):
        s.f, s.P, s.i = form, P, i_face; c = form.c; s.H0 = hx or min(form.up(form.zc, form.belt), form.up(form.zc, form.belt + .02)) - .038; s.bow = bow; s.radio = radio; s.x0, s.a, s.b, s.W, (s.Y0, s.Z0, s.st, s.ct) = cluster(c); s.keep, s.hol = keep, hollow
    def dent(s, p):
        x, y, z = p
        if not s.hol: return v3(p)
        d = (y - s.Y0) * s.st - (z - s.Z0) * s.ct + s.deep; k = 1 - smooth(s.a + .010, s.a + .010 + s.keep[0], abs(x - s.x0)); l = smooth(s.Y0 - (s.b + .075) * s.ct - s.keep[1], s.Y0 - (s.b + .02) * s.ct, y); return v3([x, y - s.st * max(0, d) * k * l, z + s.ct * max(0, d) * k * l])
    def at(s, x, t): n = len(s.P) - 1; z, y = (float(np.interp(t, range(n + 1), [p[k] for p in s.P])) for k in (0, 1)); return s.dent([x, y, z - s.bow * (1 - (x / s.H0) ** 2) * smooth(1, 4, t)])
    def t(s, y): P = s.P[s.i:]; return s.i + float(np.interp(-y, [-p[1] for p in P], range(len(P))))
    def Ts(s, x, t, o=0.): e = .02; a, b = s.at(x + .01, t) - s.at(x - .01, t), s.at(x, t + e) - s.at(x, t - e); n = unit(np.cross(a, b)); n = n if n[1] - n[2] * .2 > 0 else -n; return frame(s.at(x, t) + n * o, n, (0, 0, 1))      # a table on its upper side
    def on(s, x, y, o=0.): p = s.at(x, s.t(y)); return v3([x, y, p[2] - o])
    def T(s, x, y, o=0.): e = .004; a, b = s.on(x + e, y) - s.on(x - e, y), s.on(x, y + e) - s.on(x, y - e); n = unit(np.cross(b, a)); n = n if n[2] < 0 else -n; return frame(s.on(x, y) + n * o, n)
    def cols(s, x0, x1, n=26): l = sorted({x0, x1, *[lerp(x0, x1, i / n) for i in range(n + 1)], *[x for k in (1, -1) for o in (.010, .021, .033, .046, .060) if x0 < (x := s.x0 + k * (s.a + o)) < x1]}); r = [l[0]]; [r.append(x) for x in l[1:] if x - r[-1] > .005 or x == x1]; return r
    def part(s, t0, t1, m, r=.003, fine=1, x0=None, x1=None, deep=.012, o=0., n=26, extra=()):
        """the strip between two places of the line; the hole for the radio is left open where it lies in it"""
        x0, x1 = -s.H0 if x0 is None else x0, s.H0 if x1 is None else x1; X = s.cols(x0, x1, n); V = sorted({t0, t1, *extra, *[i / fine for i in range(math.ceil(t0 * fine), math.floor(t1 * fine) + 1)]}); hole = None
        if s.radio:
            rx, ry = s.radio; a, b, c, d = rx - .0985, rx + .0985, s.t(ry + .0345), s.t(ry - .0345)
            if t0 < c and d < t1 and x0 < a and b < x1: near = lambda l, *q: sorted({*[v for v in l if min(abs(v - e) for e in q) > .006], *q}); X = near(X, a, b); V = near(V, c, d); hole = ((x1 - b) / (x1 - x0), (x1 - a) / (x1 - x0), (c - t0) / (t1 - t0), (d - t0) / (t1 - t0))
        nrm = lambda x, t: 0; sheet(lambda u, v: s.at(lerp(x1, x0, u), lerp(t0, t1, v)) - v3([0, 0, o]), [(x1 - x) / (x1 - x0) for x in reversed(X)], [(t - t0) / (t1 - t0) for t in V], (0, .5, -.6), m, r=r, deep=deep, hole=hole)
    def line(s, t, m, w=.007, h=.004, x0=None, x1=None, o=0.): X = s.cols(-s.H0 * .985 if x0 is None else x0, s.H0 * .985 if x1 is None else x1); return trim([s.at(x, t) - v3([0, 0, o]) for x in X], (0, .2, -1), w, h, m)
    def seam(s, t, col, o=.0012, x0=None, x1=None): X = s.cols(-s.H0 * .97 if x0 is None else x0, s.H0 * .97 if x1 is None else x1); stitches([s.at(x, t) + v3([0, o * .7, -o * .7]) for x in X], (0, .7, -.7), col, .012)
    def slot(s, bezel=None): rx, ry = s.radio; z = min(s.on(rx + a * .1, ry + b * .036)[2] for a in (-1, 0, 1) for b in (-1, 0, 1)) - .001; radio_slot(rx, ry, z, bezel=bezel or CR())
    def hood(s, m, m2, lip=.034, out=.008, chrome=None, thread=None, e=3.2):
        """the hood round the dials: grows out of the dashboard, its upper edge keeps the sun off"""
        a, b, W = s.a + .008, s.b + .008, s.W; rows = [(-.020, -.011, 0), (.004, -.010, .3), (.020, -.008, .8), (.029, -.003, 1), (.031, .004, 1), (.026, .011, 1), (.012, .0145, .8), (-.05, .018, 0), (-.13, .013, 0)]
        def ring_(u, k): t = u * TAU; c_, s_ = cos(t), sin(t); z, o, up = rows[k]; q = (abs(c_) ** e + abs(s_) ** e) ** (-1 / e); return v3(W(c_ * q * (a + o), -.012 + s_ * q * (b + o), z + lip * up * smooth(-.35, .75, s_)))
        def f(u, v): v = clamp(v, 0, 8); i = min(int(v), 7); return lerp(ring_(u, i), ring_(u, i + 1), v - i)
        mid = v3(W(0, -.012, 0)); us = [i / 44 for i in range(45)]; sheet(lambda u, v: f(u, 3 + 5 * v), us, 5, lambda p: v3(p) - mid, m, hem=False); sheet(lambda u, v: f(u, 3 * v), us, 3, lambda p: mid - v3(p), m2, hem=False); face = lambda u, v: lerp(ring_(u, 0), v3(W(0, -.012, -.020)), v); n_ = v3(W(0, 0, 1)) - v3(W(0, 0, 0)); skin(face, us, 1, n_, m2)
        if chrome: tube([f(u, 3.5) for u in us[:-1]], .0036, chrome, seg=7, res=1, closed=True)
        if thread: stitches([f(u, 5.4) + (f(u, 5.4) - mid) * .004 for u in span(.0, .5, 30)], lambda p: v3(p) - mid, thread, .012)
    def knob(s, x, y, r=.011, col='#e2d6b8', ring_=None, mark=None):
        T = s.T(x, y); cup(T, circle(r * 1.42, 18), [(1.02, -.002), (.98, .0025), (.74, .0040), (.45, .0040)], ring_ or CR()); cup(T, circle(r, 16), [(.55, .002), (.55, .008), (.98, .010), (1, .013), (.94, .0195), (.72, .0225), (.02, .0215)], M('plastic', col))
        if mark: cup(frame(T(0, 0, .0222), axes_(T)[2]), circle(r * .5, 10), [(1, 0), (.02, .0008)], M('plastic', mark))
    def lidded(s, x, y, w, h, m, o=.004, script_=None, key=True, r=.012, puff=.003):
        """the lid of the glove box: a dark gap, the lid proud of it, a push button with a lock"""
        sweep([s.on(x + a, y + b, max(.0008, o - .0045)) for a, b in round_rect(w, h, r, 3)], round_rect(.0035, .0055, .001, 1), M('matte', '#100e0c'), out=(0, 0, -1), closed=True); sheet(lambda u, v: s.on(x + (.5 - u) * (w - .008), y + (v - .5) * (h - .008), o + puff * (1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * v - 1) ** 6)), [0, .04, .15, .5, .85, .96, 1], [0, .1, .3, .7, .9, 1], (0, 0, -1), m, r=.003, deep=.006); T = s.T(x, y + h * .24, o + puff)
        if key: cup(T, circle(.013, 18), [(1.1, 0), (1.05, .004), (.8, .006), (.74, .003), (.70, .011), (.02, .012)], CR()); box((.0022, .008, .002), T(0, 0, .012), M('matte', '#141210'), r=0)
        if script_: script(script_, h * .40, frame(s.on(x, y - h * .12, o + puff + .0006), (0, 0, -1)), tail=False)
    def dialface(s, x, y, r=.034, face='#efe4c6', ink='#1a1714', m=None, clock_=(130, 262)):
        """a clock that stopped long ago"""
        T = s.T(x, y, .0032); m = m or CR(); rim(T, circle(r, 28), [(-.007, -.002), (-.003, .0061), (-.003, .006), (.005, .007), (.010, .004), (.011, -.001), (.008, -.004), (.003, -.0045)], m); cup(T, circle(r * .98, 26), [(1, .0022), (.02, .0022)], M('plastic', face)); I = M('matte', ink); up_ = axes_(T)[1]; n = axes_(T)[2]; bar_ = lambda a, r0, r1, w, c: (lambda d, e: _raw(np.array([T(*(d * r0 - e * w), c), T(*(d * r0 + e * w), c), T(*(d * r1 + e * w), c), T(*(d * r1 - e * w), c)]), np.array([n] * 4), [0, 1, 2, 0, 2, 3] if np.cross(e, d) > 0 else [0, 2, 1, 0, 3, 2], I))(arr([sin(a), cos(a)]), arr([cos(a), -sin(a)]))
        for i in range(12): bar_(i / 12 * TAU, r * (.66 if i % 3 == 0 else .74), r * .88, .0014 if i % 3 == 0 else .0008, .0028)
        for a, l, w in ((clock_[0], .48, .0014), (clock_[1], .72, .0009)): bar_(math.radians(a), -r * .12, r * l, w, .0034)
        cup(T, circle(.0032, 8), [(1, .003), (.02, .0052)], m)
    def ash(s, x, y, w=.085, h=.034, m=None):
        """an ashtray that slides out"""
        m = m or CR(); T = s.T(x, y); rim(T, round_rect(w, h, .006, 2), [(-.003, -.003), (-.003, .003), (.004, .003), (.005, 0), (.004, -.003)], m); sheet(lambda u, v: T((u - .5) * (w - .010), (v - .5) * (h - .010), .003 + .005 * sin(v * PI)), 4, 5, axes_(T)[2], m, r=.002, deep=.004); trim([T(-w * .22, h * .10, .008), T(w * .22, h * .10, .008)], axes_(T)[2], .007, .007, m)
    def vent(s, x, y, r=.030, m=None):
        T = s.T(x, y); m = m or CR(); rim(T, circle(r, 24), [(-.003, -.002), (-.003, .006), (.006, .007), (.011, .003), (.011, -.002), (.006, -.0045)], m); cup(T, circle(r * .97, 22), [(1, .001), (.02, .001)], M('matte', '#0b0a09')); [trim([T(-e, b, .003), T(e, b, .003)], axes_(T)[2] * .8 + axes_(T)[1] * .6, .0075, .004, m) for b in (r * q for q in (-.62, -.31, 0, .31, .62)) for e in (math.sqrt((r * .95) ** 2 - b * b),)]; cup(frame(T(0, 0, .006), axes_(T)[2]), circle(.0055, 10), [(1, 0), (.9, .005), (.02, .006)], m)
    def tray(s, m, m2, y=None, drop=.090, z=None, w=None, x0=None, x1=None):
        """the shelf under it, with a rolled lip"""
        f = s.f; zc = f.zc; y = s.P[-1][1] - drop if y is None else y; z = z or (zc - .245); w = w or (s.H0 - .014); P = [(zc - .035, y + .004), (zc - .10, y), (z + .05, y), (z + .012, y + .006), (z, y + .022), (z - .003, y + .030)]; n = len(P) - 1; x0, x1 = -w if x0 is None else x0, w if x1 is None else x1; sheet(lambda u, v: [lerp(x1, x0, u), *(float(np.interp(v * n, range(n + 1), [p[k] for p in P])) for k in (1, 0))], [0, .02, .5, .98, 1], n, (0, 1, -.3), m, r=.004, deep=.010, back=m2); [box((.010, abs(s.P[-1][1] - y) + .022, zc - z - .06), (x_, (s.P[-1][1] + y) / 2 + .002, (zc + z) / 2 - .012), m2, r=.003) for x_ in (x0 + .010, x1 - .010)]
