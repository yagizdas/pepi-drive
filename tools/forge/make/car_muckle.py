import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))]
from car import *
import car as C_
import oldies                                                            # leaves out what no eye can reach


# ---- helpers of this file
_ftube, _flathe = C_.F.tube, C_.F.lathe
def _soft(o, least, a, k):
    """thin wires and small turned things have few sides: they are shaded round all the same, which also needs far fewer corners"""
    q = o(*a, **k); q["sharp"] = max(42, least); return q
C_.F.tube = lambda *a, **k: _soft(_ftube, 66, a, k)
_fcyl = C_.F.cyl; C_.F.cyl = lambda *a, **k: _soft(_fcyl, min(62, 360 / k.get("seg", 28) + 2) if k.get("seg", 28) > 6 else 0, a, k)
C_.F.lathe = lambda *a, **k: _soft(_flathe, min(62, 360 / k.get("seg", 28) + 2) if k.get("seg", 28) > 5 else 0, a, k)
def sides(R, asked, off=.0013, least=8): return min(asked, (max(least, math.ceil(PI / math.acos(1 - min(off / max(R, 1e-4), .9)))) + 1) // 2 * 2)      # as many sides as a round thing needs to stray little more than a millimetre from its circle
_sheet, _sweep, _box, _lathe, _ring, _ball, _pad = C_.sheet, C_.sweep, C_.box, C_.lathe, C_.ring, C_.ball, C_.pad
def sheet(f, us, vs, out, mat, r=.0045, deep=.02, back=None, hem=True, eps=1e-3, hole=None):
    """the one of the library, but a thin edge is one slanted strip that is shaded round instead of two"""
    if not hem or r > .0062: return _sheet(f, us, vs, out, mat, r, deep, back, hem, eps, hole)
    m, kind, color, name = C_.BYK[mat['k']]; L = C_._bin(kind, name); i = len(L); _sheet(f, us, vs, out, mat, r, deep, back, hem, eps, hole); nu, nv = [n + 1 if isinstance(n, int) else len(n) for n in (us, vs)]; m = 2 * (nu + nv) - 4; o = nu * nv
    P, N, C, U, I = L[i]; k = len(I) - 6 * m; a = I[k:k + 2 * m].copy(); a[a >= o] += m; L[i] = (P, N, C, U, np.concatenate([I[:k], a, I[k + 4 * m:]])); return f
def sweep(path, sec, mat, out=(1, 0, 0), closed=False, sharp=40, caps=True):
    """the one of the library, but the round edges of a bar (round_rect) are one slanted strip that is shaded round"""
    n = len(sec) // 4 - 1
    if n > 1 and len(sec) % 4 == 0:
        w, h = max(p[0] for p in sec) * 2, max(p[1] for p in sec) * 2; r = h / 2 - sec[0][1]
        if 0 < r < .017 and np.allclose(np.array(sec, float), np.array(round_rect(w, h, r, n)), atol=1e-6): sec = [sec[k * (n + 1) + e] for k in range(4) for e in (0, n)]; sharp = max(sharp, 52)
    return _sweep(path, sec, mat, out, closed, sharp, caps)
def lathe(pts, at_, mat, axis='y', rot=None, seg=20, smooth_=35): return _lathe(pts, at_, mat, axis, rot, sides(max(p[0] for p in pts), seg), smooth_)
def ring(R, r, at_, mat, axis='y', rot=None, seg=24, n=6): return _ring(R, r, at_, mat, axis, rot, sides(R, seg), min(n, 4) if r < .008 else n)
def ball(rad, at_, mat, scale=(1, 1, 1), seg=14): seg = sides(rad, seg, least=6); return take(turn(C_.few(C_.F.ball, rad, mat=mat, scale=(scale[0], scale[2], scale[1]), seg=seg, rings=max(4, seg // 2)), at_))
def pad(size, at_, mat, rot=(0, 0, 0), r=.35, n=2, puff=0., bend=None): return _pad(size, at_, mat, rot, r, min(n, 1 if max(size) < .09 else 2), puff, bend)
C_.sheet, C_.sweep, C_.lathe, C_.ring, C_.ball, C_.pad = sheet, sweep, lathe, ring, ball, pad
_tube0 = C_.tube
def _tube(pts, rad, mat, seg=8, **k): return _tube0(pts, rad, mat, seg=min(seg, 4) if rad < .0048 else seg, **k)
def tube(pts, rad, mat, seg=8, res=5, closed=False, smooth_=True, radii=None):
    """like the one of the library, but a bend gets three pieces instead of five (two in thin wire), and thin wire has four or five sides"""
    seg = min(seg, 4 if rad < .0045 else 5 if rad < .0075 else 6 if rad < .012 else 8)
    if smooth_ and res > 1 and 2 < len(pts) < 9 and not closed:
        P = [v3(p) for p in pts]; n = len(P); R = radii or [1] * n; T_ = [unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) for i in range(n)]; k = 2 if rad < .0125 else 3; Q, W = [P[0]], [R[0]]
        for i in range(n - 1):
            l = float(np.linalg.norm(P[i + 1] - P[i]))
            for j in range(1, k + 1): t = j / k; a, b = t * t, t * t * t; Q.append((2 * b - 3 * a + 1) * P[i] + (b - 2 * a + t) * l * T_[i] + (3 * a - 2 * b) * P[i + 1] + (b - a) * l * T_[i + 1]); W.append(lerp(R[i], R[i + 1], t))
        return _tube(Q, rad, mat, seg=seg, res=1, smooth_=False, radii=W)
    return _tube(pts, rad, mat, seg=seg, res=res, closed=closed, smooth_=smooth_, radii=radii)
C_.tube = tube
_cyl = C_.cyl
def cyl(rad, h, at_, mat, axis='y', rot=None, top=None, r=None, seg=16): return _cyl(rad, h, at_, mat, axis, rot, top, r if r is not None else .002 if min(rad, h) > .016 else 0, sides(max(rad, top or 0), seg))      # small pins need no round edges
C_.cyl = cyl
def box(size, at_, mat, rot=(0, 0, 0), r=.004, seg=1, taper=1.): return _box(size, at_, mat, rot, 0 if min(size) < .020 and seg == 1 else r, 1, taper)      # thin plates need no round edges
C_.box = box


def corner_in(x, y, w, h, r):
    """a point of the edge of a box pulled onto the same box with round corners"""
    ax, ay = w / 2 - r, h / 2 - r; ex, ey = abs(x) - ax, abs(y) - ay
    if ex <= 0 or ey <= 0: return x, y
    l = math.hypot(ex, ey) or 1; return math.copysign(ax + ex / l * r, x), math.copysign(ay + ey / l * r, y)


def holed(s, holes, mat, deep=.016, xs=()):
    """the front panel with real openings. xs: more columns, -1..1. holes: [(x, y, w, h, r, steps across, steps up), ...]   gives back their edges: [(points, normals), ...]"""
    low, ze = s.k['low'], s.zf; f = lambda u, v: s.nose(u * 2 - 1, v); U = [(q + 1) / 2 for q in sorted({-1, -.995, -.975, -.93, -.84, -.68, -.45, -.2, 0, .2, .45, .68, .84, .93, .975, .995, 1, *xs})]; V = [0, .03, *[round(b, 3) for a, b in s.k['nose']][1:-1], .97, 1]; m = .016; hu, hv = [], []
    uv = lambda x, y: ((clamp(x / s.hw(ze, min(y, s.ys(ze))), -1, 1) + 1) / 2, (y - low) / (s.top(x, ze) - low)); R = []
    for x, y, w, h, r, nx, ny in holes:
        a, b = uv(x - w / 2 - m, y)[0], uv(x + w / 2 + m, y)[0]; c, d = max(.012, max(uv(x + e * w / 2, y - h / 2 - m)[1] for e in (-1, 1)) - .004), min(.985, min(uv(x + e * w / 2, y + h / 2 + m)[1] for e in (-1, 0, 1)) + .012); R.append((a, b, c, d)); hu += span(a, b, nx); hv += span(c, d, ny)
    def mix(base, own):
        own = sorted(own); l = [own[0]]
        for q in own[1:]:
            if q - l[-1] > 1e-5: l.append(q)
        return sorted(l + [q for q in base if q in (0, 1) or min(abs(q - o) for o in l) > .011])
    us, vs = mix(U, hu), mix(V, hv); nu, nv = len(us), len(vs); a, b, c, d = R[0]; sheet(lambda u, v: (lambda p: [p[0] * .985, p[1], p[2] - deep - .004])(f(u, v)), sorted({0, .03, a, .5, b, .97, 1}), [0, c, .5, d, 1], (0, 0, -1), M('matte', PRIMER), hem=False, hole=R[0]); sheet(f, us, vs, (0, .3, 1), mat, deep=deep); A = C_._bin('paint', C_.BYK[mat['k']][3]); near = lambda l, q: min(range(len(l)), key=lambda i: abs(l[i] - q)); drop = set(); out = []; parts = []
    def pn(u, v, e=1e-3): du = v3(f(u + e, v)) - v3(f(u - e, v)); dv = v3(f(u, v + e)) - v3(f(u, v - e)); n = unit(np.cross(du, dv)); return v3(f(u, v)), n if n[2] > 0 else -n
    for (x, y, w, h, r, nx, ny), (a, b, c, d) in zip(holes, R):
        i0, i1, j0, j1 = near(us, a), near(us, b), near(vs, c), near(vs, d); drop |= {(j, i) for j in range(j0, j1) for i in range(i0, i1)}
        loop = [(j0, i) for i in range(i0, i1)] + [(j, i1) for j in range(j0, j1)] + [(j1, i) for i in range(i1, i0, -1)] + [(j, i0) for j in range(j1, j0, -1)]; O = [(us[i], vs[j]) for j, i in loop]
        W = [corner_in(((i - i0) / (i1 - i0) - .5) * w, ((j - j0) / (j1 - j0) - .5) * h, w, h, r) for j, i in loop]; Q = [uv(x + p, y + q) for p, q in W]; n = len(loop); rows = [[(lerp(o[0], q[0], t), lerp(o[1], q[1], t)) for o, q in zip(O, Q)] for t in (0, .5, 1)]; PN = [pn(*p) for l in rows for p in l]; I = []
        for k in range(2):
            for e in range(n): p, q = k * n + e, k * n + (e + 1) % n; I += [p, q, q + n, p, q + n, p + n]
        parts.append(([p for p, _ in PN], [q for _, q in PN], [p for l in rows for p in l], I)); out.append(([p for p, _ in PN[2 * n:]], [q for _, q in PN[2 * n:]]))
    keep = [t for k in range(2 * (nu - 1) * (nv - 1)) for t in [k] if (k // 2 // (nu - 1), k // 2 % (nu - 1)) not in drop]; full = 2 * (nu - 1) * (nv - 1)
    for L in (A,):
        P, N, C, T, I = L[-1]; I = np.concatenate([I[keep], I[full:]]); T = T if T is not None else np.zeros((len(P), 2))
        for p, q, t, i in parts:
            p, q, i = np.array(p), np.array(q), np.array(i).reshape(-1, 3); g_ = np.cross(p[i[0][1]] - p[i[0][0]], p[i[0][2]] - p[i[0][0]]); i = i if g_.dot(q[i[0][0]]) > 0 else i[:, ::-1]
            I = np.concatenate([I, i + len(P)]); P = np.concatenate([P, p]); N = np.concatenate([N, q]); C = np.concatenate([C, np.tile(C[0], (len(p), 1))]); T = np.concatenate([T, np.array(t)])
        L[-1] = (P, N, C, T, I)
    return out


def well(edge, d, mat, bottom=None, taper=0.):
    """the inner wall of such an opening, d deep, and what closes it"""
    P, _ = edge; c = sum(P) / len(P); n = len(P); ring_ = P + [P[0]]; f = lambda u, v: (lambda p: p + v3([(c[0] - p[0]) * taper * v, (c[1] - p[1]) * taper * v, -d * v]))(ring_[int(round(u * n))])
    V = [f(i / n, 0) for i in range(n)] + [f(i / n, 1) for i in range(n)]; N = [unit(v3([c[0] - p[0], c[1] - p[1], 0])) for p in P] * 2; I = []
    for i in range(n):
        a, b = i, (i + 1) % n; t = [a, b, b + n, a, b + n, a + n]; q = np.cross(V[b] - V[a], V[b + n] - V[a]); I += t if q.dot(N[a]) > 0 else t[::-1]
    C_._raw(V, N, I, mat)
    if bottom: z = V[n:]; m = sum(z) / n; J = []; [J.extend((i, (i + 1) % n, n) if np.cross(z[(i + 1) % n] - z[i], m - z[i])[2] > 0 else ((i + 1) % n, i, n)) for i in range(n)]; C_._raw(z + [m], [v3([0, 0, 1])] * (n + 1), J, bottom)


def lip(edge, sec, mat, sharp=60): P, N = edge; sweep(P, sec, mat, out=lambda i, p: N[i % len(N)], closed=True, sharp=sharp)


def pane(name, P, nrm, w, h, r, seal=.013, col='#c2d8d4', bright=False):
    """a flat window with round corners. P(x, y): the point of the wall, x and y from the middle of the pane"""
    hw = lambda y: w / 2 - r + math.sqrt(max(0, r * r - max(0, abs(y) - (h / 2 - r)) ** 2)); t = r / h; skin(lambda u, v: P((2 * u - 1) * hw((v - .5) * h), (v - .5) * h), 2, [0, t * .15, t * .5, t, .5, 1 - t, 1 - t * .5, 1 - t * .15, 1], nrm, M('glass', col, name))
    E = [v3(P(a, b)) for a, b in round_rect(w, h, r, 4)]; sweep(E, [(seal * a, seal * b) for a, b in ((-1.1, -.8), (.55, -.9), (.95, -.35), (.95, .35), (.55, .9), (-1.1, .8))], M('rubber', RUBBER), out=nrm, closed=True, sharp=70)
    if bright: sweep([p + unit(v3(nrm)) * seal * .9 for p in E], round_rect(.005, .008, .0022, 1), M('metal', bright), out=nrm, closed=True, sharp=70)


def backwall(s, cy, w, h, r, y0, inner, flat=0.):
    """the upright rear wall of a cab, with the opening of its window"""
    zb = s.zR(s.yg) ; Z = lambda y: max(s.zd, s.zR(y)); W = lambda y: s.hw(s.zd, y) if y <= s.belt else s.up(Z(y), y); top = lambda a: s.roof(a, 0)[1] - .014
    def sq(u): k = u * 4 % 4; i = int(k); t = (k - i) * 2 - 1; return ((t, -1), (1, t), (-t, 1), (-1, -t))[i]
    def f(u, v): a, b = sq(min(u, .99999)); yo = lerp(s.belt, top(a), (b + 1) / 2); xo = a * s.up(Z(yo), yo); xi, yi = corner_in(a * w / 2, b * h / 2, w, h, r); y = lerp(yo, cy + yi, v); return [lerp(xo, xi, v), y, Z(y)]
    E = [i / 4 + q / 4 for i in range(4) for q in (0, .02, .08, .16, .3, .5, .7, .84, .92, .98)] + [1]; C_.sheet(f, E, [0, .3, .65, 1], (0, 0, -1), PAINT(), hem=False, deep=.024, back=inner)
    C_.sheet(lambda u, v: (lambda y: [(2 * u - 1) * W(y), y, Z(y)])(lerp(y0, s.belt - 1e-5, v)), [0, .02, .25, .5, .75, .98, 1], 3, (0, 0, -1), PAINT(), hem=False, deep=.024, back=inner)      # below the waist it is wider
    skin(lambda u, v: (lambda p: [p[0], p[1], p[2] + .024 * v])(f(u, 1)), E, 1, lambda p: (-p[0], cy - p[1], 0), M('rubber', RUBBER)); pane('rearwindow', lambda x, y: [x, cy + y, Z(cy + y) + .004], (0, 0, -1), w, h, r); return Z, W


def words(t, size, p, mat, thick=.0012, rot=(0, 0, 0), bold=.0):
    """raised letters that face the front; rot turns them"""
    from mathutils import Matrix
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = t; cu.size = size; cu.extrude = thick; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = bold; cu.resolution_u = 2; cu.space_character = 1.12; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('x', me); C_.F.put(o, mat); o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); take(turn(o, p, rot))


ABC = {'B': (.66, [[(0, 0), (0, 1), (.38, 1), (.55, .93), (.60, .77), (.55, .60), (.38, .53), (.04, .53)], [(.38, .52), (.58, .44), (.66, .27), (.58, .08), (.40, 0), (.04, 0)]]), 'F': (.56, [[(.56, 1), (0, 1), (0, 0)], [(.04, .52), (.46, .52)]]), 'W': (1.04, [[(0, 1), (.26, 0), (.52, .72), (.78, 0), (1.04, 1)]]), 'M': (.92, [[(0, 0), (0, 1), (.46, .30), (.92, 1), (.92, 0)]]), 'U': (.72, [[(0, 1), (0, .22), (.10, .06), (.26, 0), (.46, 0), (.62, .06), (.72, .22), (.72, 1)]]), 'C': (.68, [[(.68, .84), (.58, .95), (.42, 1), (.27, 1), (.10, .94), (0, .78), (0, .22), (.10, .06), (.27, 0), (.42, 0), (.58, .05), (.68, .16)]]), 'K': (.70, [[(0, 0), (0, 1)], [(.68, 1), (.06, .44)], [(.24, .60), (.70, 0)]]), 'L': (.56, [[(0, 1), (0, 0), (.56, 0)]]), 'E': (.58, [[(.58, 1), (0, 1), (0, 0), (.58, 0)], [(.04, .52), (.48, .52)]]),
       'D': (.72, [[(0, 0), (0, 1), (.40, 1), (.62, .92), (.72, .74), (.72, .26), (.62, .08), (.40, 0), (0, 0), (0, .04)]]), 'R': (.68, [[(0, 0), (0, 1), (.42, 1), (.60, .92), (.66, .76), (.60, .58), (.42, .50), (.04, .50)], [(.36, .48), (.70, 0)]]), 'O': (.76, [[(.38, 1), (.22, .98), (.06, .86), (0, .68), (0, .32), (.06, .14), (.22, .02), (.38, 0), (.54, .02), (.70, .14), (.76, .32), (.76, .68), (.70, .86), (.54, .98), (.38, 1), (.36, 1)]]), 'V': (.80, [[(0, 1), (.40, 0), (.80, 1)]]),
       'P': (.66, [[(0, 0), (0, 1), (.42, 1), (.60, .92), (.66, .74), (.60, .55), (.42, .47), (.04, .47)]]), 'A': (.80, [[(0, 0), (.40, 1), (.80, 0)], [(.17, .33), (.63, .33)]]), 'N': (.76, [[(0, 0), (0, 1), (.76, 0), (.76, 1)]]), 'T': (.70, [[(0, 1), (.70, 1)], [(.35, .97), (.35, 0)]]), 'Y': (.76, [[(0, 1), (.38, .46), (.76, 1)], [(.38, .48), (.38, 0)]]), 'H': (.72, [[(0, 0), (0, 1)], [(.72, 0), (.72, 1)], [(.03, .52), (.69, .52)]]), 'I': (0, [[(0, 0), (0, 1)]]), 'S': (.64, [[(.62, .84), (.52, .96), (.34, 1), (.14, .95), (.04, .78), (.10, .60), (.34, .52), (.56, .42), (.64, .24), (.54, .06), (.32, 0), (.12, .04), (0, .18)]]), 'G': (.72, [[(.68, .84), (.58, .95), (.42, 1), (.27, 1), (.10, .94), (0, .78), (0, .22), (.10, .06), (.27, 0), (.45, 0), (.62, .06), (.72, .20), (.72, .46), (.42, .46)]])}
def letters(t, h, w, p, mat, thick, n=(0, 0, 1), gap=None, wide=.95, put=None):
    """capitals made of flat strokes, as cut out of tin: h high, strokes w wide, p their middle, n where they look. put(x, y): another surface to lay them on"""
    gap = h * .24 if gap is None else gap; hh = h - w; ws = [ABC[c][0] * hh * wide + w if c in ABC else h * .3 for c in t]; x = -(sum(ws) + gap * (len(t) - 1)) / 2; n = unit(v3(n)); a = unit(np.cross([0, 1, 0], n)); b = np.cross(n, a); put = put or (lambda x, y: v3(p) + a * x + b * y)
    for c, wc in zip(t, ws):
        for i, l in enumerate(ABC.get(c, (0, []))[1]): painted([v3(put(x + w / 2 + q * hh * wide, (r - .5) * hh)) for q, r in l], w, n, mat, thick + .0006 * i) if thick <= .0045 else sweep([v3(put(x + w / 2 + q * hh * wide, (r - .5) * hh)) + n * .001 * i for q, r in l], [(-.001, -w / 2), (thick, -w / 2 + thick * .3), (thick, w / 2 - thick * .3), (-.001, w / 2)], mat, out=n, sharp=30)
        x += wc + gap


def plate_(t, p, w, d=-1, h=None, lamp=True):
    """a number plate: enamelled tin with a raised edge, letters, screws, a small lamp over it"""
    x, y, z = p; h = h or w / 4; DK = M('matte', '#2b2320'); box((w, h, .006), (x, y, z), M('matte', '#e9dcb6'), r=.003); sweep([(x + a, y + b, z + d * .0032) for a, b in round_rect(w - .012, h - .012, .008, 2)], [(-.001, -.0022), (.0016, -.0014), (.0016, .0014), (-.001, .0022)], DK, out=(0, 0, d), closed=True); letters(t, h * .52, h * .10, (x, y - .001, z + d * .0032), DK, .0018, (0, 0, d), gap=h * .15); [dot((x + k * (w / 2 - .022), y, z + d * .003), (0, 0, d), .0055, M('metal', STEEL)) for k in (1, -1)]
    if lamp: pad((.090, .022, .036), (x, y + h / 2 + .015, z + d * .002), M('metal', CHROME), r=.4, n=1); box((.030, .012, .014), (x, y + h / 2 + .004, z - d * .008), DK, r=.002); slit((x, y + h / 2 + .0035, z + d * .008), (0, -1, 0), .070, .016, M('plastic', '#e8dfc2'))


def cant(s, col):
    """closes the slit between the lining of the roof and the tops of the doors"""
    f = lambda a, b: s.roof(a, b)
    with half(): skin(lambda u, v: (lambda b: lerp(v3([f(1, b)[0] - .010, s.yg - .012, f(1, b)[2]]), v3([f(.905, b)[0], min(f(.905, b)[1], s.H - .022) - .0255, f(.905, b)[2]]), v))(lerp(.0, 1., u)), 8, 2, (-1, -1, 0), M('matte', col))


def rnd(i, k=0): x = math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - math.floor(x)
def tint(c, i, a=.16): return shade(c, 1 - a / 2 + a * rnd(i, 3))


def guard(az, ay, R, x0, x1, top, mat, inner, a0=.12, a1=PI - .12, drop=.05, n=18):
    """a loose mudguard over a wheel (left side): flat on top where the bed is in the way, its outer edge turned down"""
    A = span(a0, a1, n); S_ = [(x0, 0), (x1 - .03, 0), (x1 - .010, -.004), (x1 - .001, -.014), (x1, -.03), (x1, -drop)]; m = len(S_) - 1
    def P(a): return min(top, ay + sin(a) * R), az + cos(a) * R
    def f(u, v):
        a = lerp(a0, a1, u); y, z = P(a); k = v * m; i = min(m - 1, int(k)); x, d = lerp(S_[i][0], S_[i + 1][0], k - i), lerp(S_[i][1], S_[i + 1][1], k - i); q = unit(v3([0, ay - .02 - y, az - z]) * [0, 1, 1]) if y < top - 1e-6 else unit(v3([0, -1, (az - z) * .35])); return v3([x, y, z]) - q * d
    sheet(f, [(a - a0) / (a1 - a0) for a in A], [i / m for i in range(m + 1)], lambda p: (.6, p[1] - ay, p[2] - az), mat, deep=.008, r=.003, back=inner)


# ---- a small tool chest that drover, pantry and choir use as well
def wave(line, d, below, above):
    """a pressed line that may rise and fall: line(z) its height, d (number or f(z)) how far it stands out, below and above how soon it is gone. Goes into Form(more=...)"""
    def f(z, y): e = y - line(z); q = d(z) if callable(d) else d; return q * (smooth(-below, 0, e) if e <= 0 else 1 - smooth(0, above, e))
    return f


class Body(Form):
    """a Form with wings that stand up beside the bonnet (wing: how high), a bonnet that swells between them (swell), and lines the rows of its sides follow (lines: [f(z), ...] from below upwards), which keeps creases sharp with few corners"""
    def __init__(s, id, wing=0., swell=0., lines=(), press=None, skirt=None, snout=None, **o): s.wing, s.swell, s.lines, s.press, s.skirt, s.snout, s.quiet = wing, swell, list(lines), press, skirt, snout, False; super().__init__(id, **o)
    def ft(s, z):                                                        # snout (how long, how deep): bonnet and wings roll down at the very front instead of ending in an edge
        y = Form.ft(s, z)
        if s.snout and z > s.zf - s.snout[0]: t = clamp(1 - (s.zf - z) / s.snout[0]); y -= s.snout[1] * (1 - math.sqrt(1 - .64 * t * t)) / .4
        return y
    def cols(s, z0, z1, step=.13):
        l = Form.cols(s, z0, z1, step)
        if s.snout: l = sorted(l + [z for z in (s.zf - s.snout[0] * q for q in (.10, .28, .50, .75, 1.)) if z0 < z < z1 and min(abs(z - o) for o in l) > .012])
        return l
    def hw(s, z, y): return Form.hw(s, z, y) + (s.press(z, y) if s.press and not s.quiet else 0)      # press: lines of the outer skin only; while s.quiet is on (linings of the doors) they are left out
    def under(s, z, b=None): y = Form.under(s, z, b); return max(y, s.skirt(z)) if s.skirt else y      # skirt(z): where the lower edge is higher than the sill
    def bump(s, t, z): return s.wing * max(0, sin(PI * clamp(t))) ** .75 * smooth(s.zc + .02, s.zc + .42, z)
    def top(s, x, z):
        y = Form.top(s, x, z)
        if z <= s.zc: return y
        h, a = s.hx(z), abs(x); return y + s.swell * smooth(s.zc + .02, s.zc + .5, z) * (1 - (a / h) ** 2.4) if a <= h else y + s.bump((a - h) / max(.01, s.xt(z) - h), z)
    def edge(s, z, a):
        x, y = Form.edge(s, z, a)
        if z <= s.zc: return x, y
        h = s.hx(z); return x, y + s.bump((x - h) / max(.01, s.xt(z) - h), z)


def flank(s, name, z0, z1, back=PRIMER, deep=.02, top=True, rows=None, step=.13, low=None, cup=None):
    """like the one of the library, but its rows run along s.lines. cup: (z, y, w, h, depth, stuff), a dished recess in it for a handle; its edge gets a bead"""
    L = getattr(s, 'lines', None)
    if not L: return _flank(s, name, z0, z1, back=back, deep=deep, top=top, rows=rows, step=step, low=low)
    zs = s.cols(z0, z1, step); us = [(z1 - z) / (z1 - z0) for z in reversed(zs)]; n = len(L) + 1; T = .82 if top else 1.; vs = sorted({*[(k + q) / n * T for k in range(n) for q in ((0, .30, .65, .92) if n > 3 else (0, .07, .32, .65, .92))], T, *([T + (1 - T) * a for a in (.12, .32, .56, .80, 1)] if top else [])}); q_ = s.quiet if hasattr(s, 'quiet') else False; s.quiet = False
    def f(u, v):
        z = lerp(z1, z0, u); yt = s.ys(z); yb = min(s.under(z, low), yt - .02)
        if v > T: x, y = s.edge(z, (v - T) / (1 - T)); return [x, y, z]
        K = [yb, *[clamp(l(z), yb + .003 * (i + 1), yt - .003 * (n - 1 - i)) for i, l in enumerate(L)], yt]; k = min(n - 1, int(v / T * n)); y = lerp(K[k], K[k + 1], v / T * n - k); return [s.hw(z, y), y, z]
    hole = None
    if cup:
        cz, cy, cw, ch, cd, cm = cup; ua, ub = (z1 - cz - cw / 2) / (z1 - z0), (z1 - cz + cw / 2) / (z1 - z0); um = (ua + ub) / 2; vv = span(0, T, 400); yy = [f(um, v)[1] for v in vv]; va, vb = float(np.interp(cy - ch / 2, yy, vv)), float(np.interp(cy + ch / 2, yy, vv)); hole = (ua, ub, va, vb); us = sorted({*[u for u in us if min(abs(u - ua), abs(u - ub)) > .008], ua, ub}); vs = sorted({*[v for v in vs if min(abs(v - va), abs(v - vb)) > .012], va, vb}); G = [0, .06, .18, .5, .82, .94, 1]; b_ = lambda q: (1 - (2 * q - 1) ** 6) ** .5
        skin(lambda a, b: (lambda p: [p[0] - cd * b_(a) * b_(b), p[1], p[2]])(f(lerp(ua, ub, a), lerp(va, vb, b))), G, G, (1, 0, 0), cm); O = lambda q, k: [(ua, va), (ub, va), (ub, vb), (ua, vb)][k]; C4 = [(ua, va), (ub, va), (ub, vb), (ua, vb)]; sweep([v3(f(lerp(C4[k][0], C4[(k + 1) % 4][0], t), lerp(C4[k][1], C4[(k + 1) % 4][1], t))) for k in range(4) for t in (0, .5)], [(-.003, -.005), (.003, -.0035), (.0042, 0), (.003, .0035), (-.003, .005)], M('metal', CHROME), closed=True, sharp=60)
    sheet(f, us, vs, lambda p: (.9, .45, 0), M('paint', C_._mud(s), name), deep=deep, hole=hole)
    if back: skin(lambda u, v: (lambda p: [p[0] - deep, p[1], p[2]])(f(u, v)), us, [0, .3 * T, .65 * T, T, 1] if top else [0, .5, 1], (-1, 0, 0), M('matte', back))      # its inner side needs fewer corners
    s.quiet = q_
def door_(s, slot, *a, **k): s.quiet = True; door(s, slot, *a, **k); s.quiet = False      # the lining stays flat where the skin has its lines
HALF = lambda r, t=None: [(-.002, -r), ((t or r * .8), -r * .45), ((t or r * .8), r * .45), (-.002, r)]      # a thin strip, four corners
_flank = C_.flank; C_.flank = flank


def _basis(n): n = unit(v3(n)); a = unit(np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0])); return n, a, np.cross(n, a)
def dot(p, n, r, mat, h=.45, seg=6):
    """the round head of a rivet or screw on any surface: six triangles"""
    n, a, b = _basis(n); R = [a * cos(i / seg * TAU) + b * sin(i / seg * TAU) for i in range(seg)]; V = [v3(p) - n * .0008 + q * r for q in R] + [v3(p) + n * r * h]; I = []
    for i in range(seg): j = (i + 1) % seg; t = [i, j, seg]; I += t if np.cross(V[j] - V[i], V[seg] - V[i]).dot(n) > 0 else [j, i, seg]
    C_._raw(V, [unit(q * .8 + n * .6) for q in R] + [n], I, mat)
def nut(p, n, r, mat, h=.7):
    """a hexagon head"""
    n, a, b = _basis(n); V, N, I = [], [], []; R = [a * cos(i / 6 * TAU) + b * sin(i / 6 * TAU) for i in range(6)]; p = v3(p) - n * .001; t = n * (r * h + .001); quad = lambda q, m: (lambda k: (V.extend(q), N.extend([m] * len(q)), I.extend([k, k + 1, k + 2, k, k + 2, k + 3] if np.cross(q[1] - q[0], q[2] - q[0]).dot(m) > 0 else [k, k + 2, k + 1, k, k + 3, k + 2])))(len(V))
    for i in range(6): j = (i + 1) % 6; quad([p + R[i] * r, p + R[j] * r, p + R[j] * r + t, p + R[i] * r + t], unit(R[i] + R[j]))
    k = len(V); V += [p + t + q * r for q in R]; N += [n] * 6; w = np.cross(R[1], R[2]).dot(n) > 0; [I.extend((k, k + i, k + i + 1) if w else (k, k + i + 1, k + i)) for i in range(1, 5)]; C_._raw(V, N, I, mat)


def lens(p, w, h, r, col, name=None, d=-1, ribs=8, puff=.010, dead=None, ry=0., nv=4):
    """a coloured glass of a lamp with upright flutes in it, looking to z = d. name: 'tail', 'stop' or 'front', the light the game puts into it (None: it stays dark). ry: turned round the upright, degrees"""
    p = v3(p); c_, s_ = cos(math.radians(ry)), sin(math.radians(ry)); X, Z = v3([c_, 0, -s_]), v3([s_, 0, c_]); wd = lambda b: w / 2 - r + math.sqrt(max(0, r * r - max(0, abs(b) - (h / 2 - r)) ** 2))
    def f(o, a_): return lambda u, v: (lambda q, b: p + X * q * wd(b) * a_ + v3([0, b * a_, 0]) + Z * d * (o + puff * (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4) - .0011 * cos(u * ribs * TAU)))(2 * u - 1, (v - .5) * h)
    us = span(0, 1, ribs * 2); t = r / h; vs = sorted({0, t * .2, t * .6, t, .5, 1 - t, 1 - t * .6, 1 - t * .2, 1}) if nv > 4 else [0, t * .5, t, 1 - t, 1 - t * .5, 1]
    skin(f(0, 1), us, vs, Z * d, M('plastic', dead or col))
    if name: skin(f(.0014, .97), max(4, ribs), 4, Z * d, M('glow', col, 'glow:' + name))


def slit(P, nrm, w, h, mat=None, ax=(1, 0, 0)):
    """a dark opening lying on a surface: middle, its normal, long side w along ax, short side h"""
    n = unit(v3(nrm)); a = unit(v3(ax) - n * n.dot(v3(ax))); b = np.cross(n, a); p = v3(P) + n * .0012; C_._raw([p - a * w / 2 - b * h / 2, p + a * w / 2 - b * h / 2, p + a * w / 2 + b * h / 2, p - a * w / 2 + b * h / 2], [n] * 4, [0, 1, 2, 0, 2, 3], mat or M('matte', '#0d0b0a'))


def handle(s, slot, z, y, H, kind='lever', dish_=True):
    """on a left door: a plate behind the handle, the lock under it with its keyhole, screws"""
    with at(slot):
        x = lambda z, y: s.hw(z, y); sheet(lambda u, v: (lambda a, b: [x(z + a, y + b) + .0035 + .0025 * (1 - (2 * u - 1) ** 6) * (1 - (2 * v - 1) ** 6), y + b, z + a])((u - .5) * .058, (v - .5) * .125), [0, .12, .5, .88, 1], [0, .06, .5, .94, 1], (1, 0, 0), H, r=.004, deep=.007); lathe([(.0125, 0), (.0125, .006), (.010, .009), (.001, .0095)], (x(z, y - .040) + .005, y - .040, z), H, 'x', seg=14); slit((x(z, y - .040) + .0146, y - .040, z), (1, 0, 0), .009, .0022, ax=(0, 1, 0)); [dot((x(z, y + b) + .006, y + b, z), (1, 0, 0), .004, M('metal', '#8d877c')) for b in (-.054, .054)]


class Board:
    """a dashboard of its own. top, low: its section [(z - zc, y - yd), ...] from the windscreen down to the knees; the dials get their hollow. holes: [(x, y, w, h), ...] in `low` (y in the car), side by side, never one over the other.
    on(x, y, o): a place on the face, o in front of it.  hole(...): an edge round an opening.  tray(...): a box behind it"""
    def __init__(b, s, top, low, mt, ml, yd=None, holes=(), parts=None, bow=.022, H0=None, steps=14):
        b.s = s; zc = s.zc; b.yd = yd = s.belt if yd is None else yd; b.H0 = H0 = H0 or min(s.up(zc, s.belt), s.up(zc, yd + .02)) - .038; x0, a, bb, W, (Y0, Z0, st, ct) = C_.cluster(s.c); b.dial = (x0, a, Y0 - (bb + .075) * ct)
        def hollow(p): x, y, z = p; d = (y - Y0) * st - (z - Z0) * ct + .022; k = 1 - smooth(a + .028, a + .062, abs(x - x0)); l = smooth(Y0 - (bb + .075) * ct - .05, Y0 - (bb + .02) * ct, y); return v3([x, y - st * max(0, d) * k * l, z + ct * max(0, d) * k * l])
        T, L = [(zc + z, yd + y) for z, y in top], [(zc + z, yd + y) for z, y in low]; fr = lambda P, i: 1 if P is L else smooth(1, len(P) - 1.5, i)
        def surf(P): n = len(P); ii = range(n); return lambda x, t: hollow((x, float(np.interp(t, ii, [p[1] for p in P])), float(np.interp(t, ii, [p[0] for p in P])) - bow * (1 - (x / H0) ** 2) * fr(P, t)))
        XS = sorted({*[H0 * q for q in (-1, -.985, *span(-.94, .94, steps), .985, 1)], *[clamp(x0 + k * (a + o), -H0, H0) for k in (1, -1) for o in (0, .012, .025, .04, .057)]}); b.fT, b.fL = surf(T), surf(L); b.nT = len(T) - 1; b.XS = XS
        tt = lambda y: float(np.interp(-y, [-p[1] for p in L], range(len(L)))); b.on = lambda x, y, o=0.: (lambda p: v3([p[0], y, p[2] - o]))(b.fL(x, tt(y)))
        def lay(f, i0, i1, m, holes):
            c = [-H0]; H = sorted((x - w / 2, x + w / 2, tt(y + h / 2), tt(y - h / 2)) for x, y, w, h in holes); [c.extend(q[:2]) for q in H]; c.append(H0)
            for j in range(len(c) - 1):
                l, r_ = c[j], c[j + 1]
                if r_ - l < 1e-6: continue
                xs = [l, *[x for x in XS if l + .004 < x < r_ - .004], r_]; ts = span(i0, i1, i1 - i0); ho = None
                if j % 2: q = H[j // 2]; ts = sorted({*[t for t in ts if abs(t - q[2]) > .05 and abs(t - q[3]) > .05], q[2], q[3], i0, i1}); ho = (-1, 2, (q[2] - i0) / (i1 - i0), (q[3] - i0) / (i1 - i0))
                sheet(lambda u, v: f(lerp(l, r_, u), lerp(i0, i1, v)), [(x - l) / (r_ - l) for x in xs], [(t - i0) / (i1 - i0) for t in ts], (0, .5, -.6), m, hem=False, hole=ho)
        lay(b.fT, 0, len(T) - 1, mt, []); parts = parts or [(0, len(L) - 1, ml)]
        for i0, i1, m in parts: lay(b.fL, i0, i1, m, [q for q in holes if i0 <= tt(q[1]) <= i1])
        with half(): skin(lambda u, v: [H0 - .0005, lerp(yd - .235, yd + .012, v), lerp(zc - .24, zc + .02, u)], 1, 1, (1, 0, 0), M('matte', '#1a1715'))
        b.free = lambda x, r, y=None: abs(x - x0) > a + .03 + r or (y or yd - .12) < b.dial[2]
    def seam(b, y, sec, mat, o=.001, x0=-1., x1=1.): sweep([b.on(x, y, o) for x in [b.H0 * .985 * x0, *[x for x in b.XS if b.H0 * .985 * x0 + .01 < x < b.H0 * .985 * x1 - .01], b.H0 * .985 * x1]], sec, mat, out=(0, 1, 0))
    def frame(b, x, y, w, h, mat, r=.008, t=.006, up=.004, o=0.): sweep([b.on(x + p, y + q, o) for p, q in round_rect(w, h, r, 3)], [(-t * .6, -t), (up * .6, -t), (up, -t * .4), (up, t * .4), (up * .6, t), (-t * .6, t)], mat, out=(0, 0, -1), closed=True, sharp=60)
    def tray(b, x, y, w, h, d, mat, floor=None):
        z = min(b.on(x + a * w / 2, y + c * h / 2)[2] for a in (-1, 0, 1) for c in (-1, 0, 1)); zs = lambda a, c: b.on(x + a * w / 2, y + c * h / 2)[2] - .001; z1 = z + d; W, H = w / 2, h / 2; skin(lambda u, v: [x + (2 * u - 1) * W, y + (2 * v - 1) * H, z1], 1, 1, (0, 0, -1), mat)
        for k in (1, -1): skin(lambda u, v, k=k: [x + k * W, y + (2 * v - 1) * H, lerp(zs(k, 2 * v - 1), z1, u)], 1, 2, (-k, 0, 0), mat); skin(lambda u, v, k=k: [x + (2 * u - 1) * W, y + k * H, lerp(zs(2 * u - 1, k), z1, v)], 3, 1, (0, -k, 0), floor if floor and k < 0 else mat)
    def lid(b, x, y, w, h, mat, up=.005, crown=.003, seam=True, r=.004, col='#12100e'):
        """a lid that lies on the face: a dark gap round it, its edge rolled"""
        if seam: sweep([b.on(x + p, y + q, .0003) for p, q in round_rect(w + .006, h + .006, .012, 3)], round_rect(.003, .005, .001, 1), M('matte', col), out=(0, 0, -1), closed=True)
        return sheet(lambda u, v: b.on(x + (u - .5) * w, y + (v - .5) * h, up + crown * (1 - (2 * u - 1) ** 6) * (1 - (2 * v - 1) ** 6)), [0, .04, .25, .5, .75, .96, 1], [0, .10, .5, .90, 1], (0, 0, -1), mat, r=r, deep=up + .004)
    def knob(b, x, y, col='#e2d6b8', r=.011, ring=True, long=.020, mark=None):
        p = b.on(x, y); lathe([(.001, long), (r * .8, long - .001), (r, long - .006), (r * .92, .008), (r * .5, .005), (r * .5, 0)], p, M('plastic', col), '-z', seg=12, smooth_=50)
        if ring: lathe([(r * 1.5, -.001), (r * 1.4, .003), (r * .6, .0035)], p, M('metal', CHROME), '-z', seg=14)
        if mark: slit(p + v3([0, -r * 2.2, 0]), (0, 0, -1), r * 1.9, .005, M('matte', mark))
    def toggle(b, x, y, up=True, col='#c9c2b0', guard=False):
        lathe([(.011, -.001), (.011, .003), (.007, .0045)], b.on(x, y), M('metal', STEEL), '-z', seg=8); rod(b.on(x, y, .003), b.on(x, y + (.010 if up else -.010), .021), .0033, M('metal', col), 5)
        if guard: tube([b.on(x - .012, y - .016, 0), b.on(x - .012, y - .014, .024), b.on(x - .012, y + .014, .024), b.on(x - .012, y + .016, 0)], .002, M('metal', STEEL), seg=4, res=1); tube([b.on(x + .012, y - .016, 0), b.on(x + .012, y - .014, .024), b.on(x + .012, y + .014, .024), b.on(x + .012, y + .016, 0)], .002, M('metal', STEEL), seg=4, res=1)
    def lamp(b, x, y, col, r=.008): p = b.on(x, y); lathe([(r * 1.35, -.001), (r * 1.3, .004), (r, .005)], p, M('metal', CHROME), '-z', seg=10); lathe([(r, .004), (r * .7, .009), (.001, .011)], p, M('plastic', col), '-z', seg=8)
    def round_vent(b, x, y, r=.036, rim=None, fin=None):
        lathe([(r, -.001), (r * 1.03, .008), (r * .92, .012), (r * .8, .008), (r * .78, .001)], b.on(x, y), rim or M('metal', CHROME), '-z', seg=18, smooth_=50); skin(lambda u, v: b.on(x + r * .8 * v * cos(u * TAU), y + r * .8 * v * sin(u * TAU), .0012), 12, [.01, 1], (0, 0, -1), M('matte', '#0b0a09')); [box((2 * math.sqrt(max(1e-6, (r * .77) ** 2 - (i * r * .29) ** 2)), .0025, .010), b.on(x, y + i * r * .29, .0065), fin or M('metal', CHROME), (22, 0, 0), r=0) for i in (-2, -1, 0, 1, 2)]
    def ear(b, x, y, w, h, n, mat=None, up=True):
        """slots of a loudspeaker"""
        for i in range(n): q = lerp(-.5, .5, (i + .5) / n); slit(b.on(x + q * w, y) if up else b.on(x, y + q * h), (0, 0, -1), h if up else w, w / n * .42 if up else h / n * .42, mat, (0, 1, 0) if up else (1, 0, 0))


def seat_as(s, slot, size, *a, **k): old = s.S[slot]; s.S[slot] = {**old, 'size': size}; seat(s, slot, *a, **k); s.S[slot] = old      # a seat wider or narrower than its place says


def strap(pts, w, t, mat, out): sweep(pts, round_rect(t, w, min(t, w) * .3, 1), mat, out=out, sharp=30)
def chain(a, b, sag, mat, n=14, r=.0022, l=None):
    """links between two points, hanging down by sag"""
    a, b = v3(a), v3(b); P = [lerp(a, b, t) - v3([0, sag * 4 * t * (1 - t), 0]) for t in span(0, 1, n)]
    for i in range(n):
        p, q = P[i], P[i + 1]; d = unit(q - p); side = unit(np.cross(d, [0, 0, 1] if abs(d[2]) < .7 else [1, 0, 0])); side = side if i % 2 else np.cross(d, side); L_ = float(np.linalg.norm(q - p)); m = (p + q) / 2; h_ = L_ * .62; w_ = L_ * .30; sweep([m + d * h_ * cos(k / 6 * TAU) + side * w_ * sin(k / 6 * TAU) for k in range(6)], [(r, 0), (-r * .6, r), (-r * .6, -r)], mat, out=np.cross(d, side), closed=True, sharp=130)


def painted(P, w, n, mat, o):
    """a flat stroke along P, w wide, o over the ground: letters and lines of paint, two corners a point"""
    P = [v3(p) + n * o for p in P]; m = len(P); V = []
    for i in range(m):
        a = unit(P[i] - P[i - 1]) if i else unit(P[1] - P[0]); b = unit(P[i + 1] - P[i]) if i < m - 1 else a; t = unit(a + b) if np.linalg.norm(a + b) > .1 else a; q = unit(np.cross(n, t)); k = 1 / max(.55, float(t.dot(a))); e = (-t if i == 0 else t if i == m - 1 else v3([0, 0, 0])) * w * .10; V += [P[i] - q * w / 2 * k + e, P[i] + q * w / 2 * k + e]
    I = []
    for i in range(m - 1):
        for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1)): I += t if np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]).dot(n) > 0 else t[::-1]
    C_._raw(V, [n] * len(V), I, mat)


def net(P, nx, ny, mat, r=.0022):
    """crossed cords between the edges of P(u, v), 0..1 each"""
    for i in range(nx + 1): _tube([P(i / nx, t) for t in span(0, 1, max(2, ny // 2))], r, mat, seg=4, res=1, smooth_=False)
    for j in range(ny + 1): _tube([P(t, j / ny) for t in span(0, 1, max(2, nx // 2))], r, mat, seg=4, res=1, smooth_=False)


def wipers_(s, m, dz=.010, qs=((-.45, .02), (.42, .89)), v=.08):
    """two wipers, their spindles on the strip before the glass. qs: where each blade begins and ends, -1..1"""
    lo, hi, d = edges(s, 'windscreen'); f = lambda q, v: lerp(lo(q), hi(q), v) + v3([0, .006, .016 + .02 * 4 * v * (1 - v)])
    for q0, q1 in qs:
        a = v3(lo(q0)); a = v3([a[0], s.top(a[0], a[2] + dz), a[2] + dz]); lathe([(.020, -.004), (.019, .004), (.011, .008), (.010, .020), (.001, .022)], a, m, seg=12); b, c = f(q0 + .05, v), f(q1, v + .01); tube([a + v3([0, .014, .002]), a + v3([.012, .020, .004]), lerp(a + v3([0, .02, 0]), c, .45) + v3([0, .010, .010]), lerp(b, c, .5) + v3([0, .004, .006])], .0042, m, seg=6, res=2); rod(b + v3([0, 0, .001]), c + v3([0, 0, .001]), .0042, M('rubber', RUBBER), 5); rod(lerp(b, c, .22) + v3([0, .003, .0062]), lerp(b, c, .78) + v3([0, .003, .0062]), .0026, m, 5)


def ends_(s, slot, sec, mat, wrap, w=None):
    """closes the open ends of a bumper made with bar(): a cap bent round the corner"""
    S0 = s.S[slot]; W = (w or S0['size'][0]) / 2; x0, y0, z0 = S0['at']; d = 1 if z0 > 0 else -1; c = (-.030, 0.); a_ = lambda t: [(lerp(p[0], c[0], t), lerp(p[1], c[1], t)) for p in sec]; n = len(sec)
    with at(slot, half=True):
        R = [[v3([W - .002 + o, y0 + y, z0 + d * (z - wrap - b)]) for z, y in a_(t)] for t, o, b in ((0, 0, 0), (.10, .008, .006), (.45, .012, .012), (1, .013, .018))]; V = [p + v3([.0026, 0, 0]) for r in R for p in r]; o = v3([1, 0, d * .5]); fs = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(3) for j in range(n - 1)]; mesh(V, [f if sum(float(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]).dot(o)) for f in fs) > 0 else f[::-1] for f in fs], mat, 70)


class Pillow:
    """a stuffed part of a seat with an outline of its own. put(x, h, d) -> the car: x across, h along it (0 .. H), d out of its face. prof: [(h, d), ...] the middle line of the face; r, r0: corner radius at the far and at the near end, taper: how much narrower the far end is.
    roll: how round its edge is, bulge: how much it swells, base: [(h, d), ...] or number, where its back lies.
    zones: [(q0, q1, stuff), ...] across, -1..1; seams: [(f(q) -> h, depth, width), ...] sewn lines across; pleats: (n, q, h0(q), h1(q), depth), channels between them; tufts: [(x, h), ...] buttons pulled in"""
    def __init__(p, put, W, H, prof, m, r=.07, r0=.02, taper=0., roll=.035, bulge=.012, base=-.05, zones=None, seams=(), pleats=None, tufts=(), welt=None, backm=None, rows=12, front=None, wing=None, wr=.0046, welt2=True):
        D = curve(prof); B = curve(base) if isinstance(base, list) else (lambda h: base); p.H, p.put = H, put
        def half(h): w = W / 2 - taper * h / H; t = max(0, h - (H - r)); u = max(0, r0 - h); return w - (r - math.sqrt(max(0, r * r - t * t))) - (r0 - math.sqrt(max(0, r0 * r0 - u * u)))
        def d(x, h):
            w = max(half(h), 1e-6); q = x / w; e = max(0, min(w - abs(x), H - h, h)); R = roll if not front or H - h > min(w - abs(x), h) else front; k = 1 - min(1, e / R); o = D(h) + bulge * (1 - abs(q) ** 3) * (1 - abs(2 * h / H - 1) ** 4) - R * (1 - math.sqrt(max(0, 1 - k * k)))
            if wing: o += wing[0] * smooth(wing[1], min(1, wing[1] + .22), abs(q)) * smooth(0, .3, h / H) * smooth(1.02, .80, h / H)
            for f, dp, wd in seams: o -= dp * math.exp(-((h - f(q)) / wd) ** 2) * smooth(0, .02, e)
            if pleats: n, qa, h0, h1, dp = pleats; o -= dp * (1 - abs(sin((q / qa + 1) / 2 * n * PI)) ** .5) * (abs(q) <= qa) * smooth(h0(q) - .004, h0(q) + .022, h) * smooth(h1(q) + .004, h1(q) - .022, h)
            for z in (zones or [])[1:]: o -= .0035 * math.exp(-((x - z[0] * w) / .006) ** 2)
            for tx, th in tufts: o -= .013 * math.exp(-((x - tx) ** 2 + (h - th) ** 2) / .028 ** 2)
            return o
        p.d, p.half = d, half; P = lambda q, h: put(q * half(h), h, d(q * half(h), h)); p.P = P
        hs = sorted({0, H, *[H - r * (1 - cos(a)) for a in span(0, PI / 2, 3)], *[r0 * (1 - cos(a)) for a in span(0, PI / 2, 2)], *[roll * k for k in (.12, .45, 1)], *[H - (front or roll) * k for k in (.12, .45, 1)], *span(0, H, rows)}); keep = [hs[0]]
        for h in hs[1:]:
            if h - keep[-1] > (.004 if min(h, H - h) < roll else .018) or h == H: keep.append(h)
        zones = zones or [(-1, 1, m)]; rq = roll / (W / 2); edge = [k * (1 - rq * t) for k in (1, -1) for t in (0, .12, .45, 1)]; out = lambda q: v3(put(0, H * .5, 1.)) - v3(put(0, H * .5, 0)); n = pleats[0] if pleats else 0; qa = pleats[1] if pleats else 0
        qs = sorted({*edge, -.5, 0, .5, *[qa * (2 * (i + k) / n - 1) for i in range(n) for k in (0, .22, .78)], *([qa] if n else []), *[z[0] for z in zones], *[(tx + o) / half(H * .5) for tx, _ in tufts for o in (-.03, 0, .03)]})
        for a, b, mt in zones:                                          # rows bend with the seams, so that a seam is a line and not a row of steps
            q_ = [a, *[q for q in qs if a + .006 < q < b - .006], b]; F_ = [f for f, *_ in sorted(seams, key=lambda t: t[0](0))]; K0 = [0, *[f(0) for f in F_], H]
            def warp(q, h):
                for i in range(len(K0) - 1):
                    if h <= K0[i + 1]: L = [0, *[f(q) for f in F_], H]; return lerp(L[i], L[i + 1], (h - K0[i]) / max(1e-9, K0[i + 1] - K0[i]))
                return H
            vs = sorted({*keep, *[clamp(f(0) + o, 0, H) for f in F_ for o in (-.010, 0, .010)], *[clamp(th + o, 0, H) for _, th in tufts for o in (-.03, 0, .03)]}); v2 = [vs[0]]
            for v in vs[1:]:
                if v - v2[-1] > .005 or v == H: v2.append(v)
            sheet(lambda u, v: P(lerp(a, b, u), warp(lerp(a, b, u), v * H)), [(q - a) / (b - a) for q in q_], [v / H for v in v2], out(0), mt, hem=False)
        L = [(-half(h), h) for h in keep[::-1]] + [(q * half(0), 0) for q in (-.5, 0, .5)] + [(half(h), h) for h in keep] + [(q * half(H), H) for q in (.5, 0, -.5)]; Lq = [L[0]]
        for a in L[1:]:
            if math.hypot(a[0] - Lq[-1][0], a[1] - Lq[-1][1]) > .002: Lq.append(a)
        if math.hypot(Lq[0][0] - Lq[-1][0], Lq[0][1] - Lq[-1][1]) < .002: Lq.pop()
        p.edge = Lq; n_ = len(Lq); F1 = [v3(put(x, h, d(x, h))) for x, h in Lq]; B1 = [v3(put(x, h, B(h))) for x, h in Lq]; mid = v3(put(0, H / 2, (D(H / 2) + B(H / 2)) / 2)); at_ = lambda A, u: A[int(round(u * n_)) % n_]
        ax = unit(out(0)); N = []
        for i in range(n_): t = unit(F1[(i + 1) % n_] - F1[i - 1]); q = unit(np.cross(t, ax)); N.append(q if q.dot(F1[i] - mid) > 0 else -q)
        V = [lerp(a_, b_, t) + q * o for t, o in ((0, 0), (.5, .003), (1, 0)) for a_, b_, q in zip(F1, B1, N)]; I = []
        for i in range(n_):
            j = (i + 1) % n_; t = [i, j, j + n_, i, j + n_, i + n_]; t = t if np.cross(V[j] - V[i], V[j + n_] - V[i]).dot(N[i]) > 0 else t[::-1]; I += [k + n_ * r_ for r_ in range(2) for k in t]
        C_._raw(V, N * 3, I, m); C_._raw(B1 + [sum(B1) / n_], [-ax] * (n_ + 1), [k for i in range(n_) for k in ((i, n_, (i + 1) % n_) if np.cross(B1[(i + 1) % n_] - B1[i], sum(B1) / n_ - B1[i]).dot(ax) > 0 else (i, (i + 1) % n_, n_))], backm or m)
        if welt: _tube([q + ax * .0005 for q in F1], wr, welt, seg=4, res=1, closed=True, smooth_=False); welt2 and _tube(B1, wr, welt, seg=3, res=1, closed=True, smooth_=False)
        for tx, th in tufts: dot(put(tx, th, d(tx, th) + .001), ax, .010, zones[len(zones) // 2][2], .5, 8)


def tilt(o, deg):
    """put() of a pillow that stands on o and leans back by deg (90: it lies)"""
    a = math.radians(deg); o = v3(o); return lambda x, h, d: o + v3([x, h * cos(a) + d * sin(a), -h * sin(a) + d * cos(a)])
def lie(o, deg=4.): a = math.radians(deg); o = v3(o); return lambda x, h, d: o + v3([x, h * sin(a) + d * cos(a), h * cos(a) - d * sin(a)])      # of a cushion: h runs forward from its rear edge o, d is up


def weather(s, mat=None):
    """closes the slits a door leaves at the corner behind it: a rubber lip the window frame lies on, and a rounded trim in the corner of the cab"""
    d = s.doors['L'][0]; zq = lambda y: max(s.zd, s.zR(y)); ze = lambda y: max(d['z0'] - .004, s.zR(y) + .085); Y = span(s.belt - .06, s.yg + .012, 6); m = mat or M('leather', shade(s.trim2, .9))
    with half():
        sweep([(s.up(ze(y), max(y, s.belt)) - .043, y, ze(y) + .004) for y in Y], [(-.006, -.030), (.004, -.030), (.008, -.020), (.008, .020), (.004, .030), (-.006, .030)], M('rubber', RUBBER), sharp=60)
        sweep([(s.up(zq(y), max(y, s.belt)) - .047, y, zq(y) + .040) for y in Y], round_rect(.046, .046, .014, 3), m, out=(1, 0, 0), sharp=70)


def doorshell(s, slot, tin=None, vent=False, H=None, handle_='lever', rail=None, step=.16, dark=False, zh=None, cup=None):
    """a left door without its lining: skin, inner tin, window frame with rubber, the slot for the glass, hinges and latch, a handle on a plate with its lock. Gives back inn(z, y, o): the place o inside the skin where a lining lies"""
    d = next(q for q in s.doors[slot[-1]] if q['slot'] == slot); z0, z1 = d['z0'] + .005, d['z1'] - .005; y1 = d['top'] - .012; H = H or M('metal', CHROME); tin = tin or PAINT(.92); zF = lambda y: min(z1 - .010, s.zA(y) - .078); zE = lambda y: max(z0 + .010, s.zR(y) + .08); s.quiet = True
    inn = lambda z, y, o=.050: s.hw(z, y) - o - .010 * smooth(s.belt - .02, s.sill + .1, y); low = lambda z: max(s.sill, s.under(z) + .012) + .012; hy = s.belt - .15
    zc_ = zh or (z0 + .11 if not d['slide'] else z1 - .12)
    with at(slot):
        flank(s, slot, z0, z1, back=None, deep=.034, step=step, cup=None if not handle_ or cup is False else (zc_ - .036, hy + .026, .105, .078, .026, PAINT(.72)) if handle_ == 'lever' else (zc_, hy + .034, .150 if handle_ == 'bow' else .120, .078, .026, PAINT(.72))); sheet(lambda u, v: (lambda z: (lambda y: [inn(z, y), y, z * .985 + (z0 + z1) / 2 * .015])(lerp(low(z), s.belt - .040, v)))(lerp(z0, z1, u)), [(z - z0) / (z1 - z0) for z in s.cols(z0, z1, .3)], [0, .15, .4, .7, 1], (-1, 0, 0), tin, r=.008, deep=.016)
        sweep([(s.hw(z, s.belt) - .040, s.belt - .036, z) for z in span(z0 + .004, z1 - .004, 4)], round_rect(.052, .020, .007, 2), rail or tin)
        for y in (s.sill + .13, s.belt - .13): box((.030, .062, .034), (s.hw(z1, y) - .040, y, z1 + .004), M('part', '#5c5148'), r=.004); cyl(.008, .075, (s.hw(z1, y) - .036, y, z1 + .018), M('metal', '#7f786c'), seg=8); [nut((s.hw(z1, y) - .030 - .025, y + e, z1 + .002), (-1, 0, 0), .006, M('metal', '#7f786c')) for e in (-.018, .018)]
        box((.022, .062, .012), (s.hw(z0, hy) - .040, hy + .02, z0 - .002), M('metal', STEEL), r=.003); box((.012, .022, .010), (s.hw(z0, hy) - .040, hy + .02, z0 - .009), M('metal', '#7f786c'), r=.002)
        X = lambda z, y: s.up(z, y) - .014; yb = lambda z: s.ft(z) - .025; pts = [(X(zF(y), y), y, zF(y)) for y in span(yb(z1), y1 - .035, 4)]; za, ze = zF(y1), zE(y1); pts += [(X(za - .012, y1 - .010), y1 - .010, za - .012), (X(za - .045, y1), y1, za - .045), (X((za + ze) / 2, y1 + .003), y1 + .003, (za + ze) / 2), (X(ze + .045, y1), y1, ze + .045), (X(ze + .012, y1 - .010), y1 - .010, ze + .012)] + [(X(zE(y), y), y, zE(y)) for y in span(y1 - .035, yb(z0), 4)]
        sweep(pts, round_rect(.026, .034, .009, 2), PAINT(name='frame') if not dark else M('plastic', '#26282a')); mid_ = v3([0, (s.belt + y1) / 2, (za + ze) / 2]); inw = [p + unit(v3([0, *(mid_ - v3(p))[1:]])) * .0185 for p in map(v3, pts)]; sweep(inw, round_rect(.0165, .014, .003, 1), M('rubber', RUBBER))
        if vent: zv = za - .16; sweep([(X(zv, y), y, zv) for y in span(s.belt - .02, y1 - .01, 3)], round_rect(.016, .014, .004, 1), H); box((.010, .030, .012), (X(zv + .03, s.belt + .05) - .012, s.belt + .05, zv + .012), H, r=.003); tube([(X(zv, s.belt + .05) - .012, s.belt + .05, zv + .016), (X(zv, s.belt + .05) - .030, s.belt + .052, zv + .022), (X(zv, s.belt + .05) - .032, s.belt + .075, zv + .034)], .004, H, seg=6, res=2)
        for o in (.006, -.034): sweep([(s.hw(z, s.belt) - .040 + o, s.ft(z) + .003, z) for z in span(z0 + .02, z1 - .02, 4)], round_rect(.008, .012, .003, 1), M('rubber', RUBBER))
        if handle_:
            zh = zh or (z0 + .11 if not d['slide'] else z1 - .12); y = hy + .030; xo = s.hw(zh, y + .005)
            if handle_ == 'lever': lathe([(.001, .02), (.016, .018), (.022, .004), (.024, 0)], (xo, y, zh + .05), H, 'x', seg=14); tube([(xo + .018, y, zh + .05), (xo + .034, y, zh + .03), (xo + .034, y - .004, zh - .075)], .008, H, seg=8, res=3); handle(s, slot, zh + .05, y - .004, H)
            elif handle_ == 'bow':                                      # a bow one closes the hand round, a button, a recess behind it
                [pad((.012, .036, .030), (xo + .002, y + .004, zh + q * .092), H, r=.45, n=2) for q in (1, -1)]; tube([(xo - .002, y + .004, zh - .088), (xo + .030, y + .005, zh - .072), (xo + .036, y + .005, zh), (xo + .030, y + .005, zh + .072), (xo - .002, y + .004, zh + .088)], .0085, H, seg=8, res=3, radii=[1.2, 1, 1.25, 1, 1.2]); cyl(.0115, .016, (xo + .001, y - .060, zh + .080), H, 'x', seg=12); slit((xo + .0096, y - .060, zh + .080), (1, 0, 0), .009, .0022, ax=(0, 1, 0))
            elif handle_ == 'grab':                                     # a black one of cast metal, as lorries have: the hand goes under it
                sheet(lambda u, v: (lambda a, b: [xo + .008 + .024 * sin(v * PI) ** .6, y + .034 - .050 * v, zh + (u - .5) * .124])(u, v), [0, .08, .5, .92, 1], [0, .15, .35, .6, .85, 1], (1, 0, 0), M('plastic', '#2b2d30'), r=.004, deep=.006); cyl(.0105, .018, (xo + .006, y - .036, zh + .045), M('metal', STEEL), 'x', seg=12); slit((xo + .0156, y - .036, zh + .045), (1, 0, 0), .010, .0022, ax=(0, 1, 0))
    s.quiet = False; return inn


def winder_plate(s, slot, inn, o, mat):
    """a bright rose on the lining where the window winder of the game sits"""
    d = next(q for q in s.doors[slot[-1]] if q['slot'] == slot); z = lerp(d['z0'] + .005, d['z1'] - .005, .66); y = s.belt - .16; s.quiet = True; x = inn(z, y, o); s.quiet = False
    with at(slot): lathe([(.030, -.004), (.029, .003), (.022, .006), (.001, .0065)], (x, y, z), mat, rot=(0, 0, 90), seg=18)


def pull(s, slot, x, y, z, mat, way=1):
    """the inner handle: a dished rose and a lever that lies along the door"""
    with at(slot): lathe([(.027, -.004), (.026, .004), (.018, .008), (.001, .009)], (x, y, z), mat, rot=(0, 0, 90), seg=18); tube([(x - .006, y, z), (x - .022, y, z + way * .010), (x - .026, y - .002, z + way * .040), (x - .020, y - .008, z + way * .098)], .0062, mat, seg=7, res=3, radii=[1.3, 1.1, 1, 1.25])


def quilt(f, us, vs, out, mat, cells, puff=.010, **k):
    """a stuffed and sewn surface: f(u, v) and its own normal, diamonds or squares. cells = (across, up, 'x' or '+')"""
    a, b, kind = cells
    if kind == 'x': return diamonds(f, a, b, out, mat, puff, **k)
    def h(u, v): p, q = u * a, v * b; p, q = (p + q, p - q) if kind == 'x' else (p, q); return puff * (abs(sin(p * PI) * sin(q * PI)) ** .4) * min(1, 12 * u, 12 * (1 - u), 9 * v, 9 * (1 - v))
    def g(u, v): e = 1e-3; p = v3(f(u, v)); n = unit(np.cross(v3(f(min(1, u + e), v)) - v3(f(max(0, u - e), v)), v3(f(u, min(1, v + e))) - v3(f(u, max(0, v - e))))); n = n if n.dot(v3(out)) > 0 else -n; return p + n * h(u, v)
    return sheet(g, us, vs, out, mat, **k)


def diamonds(f, a, b, out, mat, puff=.010, n=2, buttons=None, rim=.008, **k):
    """hide sewn in diamonds: every one a small cushion of its own, so the seams stay sharp with few corners. a, b: how many across and up (halves are allowed). buttons: stuff for the knobs where the seams meet"""
    out = v3(out); P, N, I = [], [], []; e = 1e-3; base = lambda u, v: v3(f(clamp(u), clamp(v)))
    def nrm(u, v): u, v = clamp(u, e, 1 - e), clamp(v, e, 1 - e); q = unit(np.cross(base(u + e, v) - base(u - e, v), base(u, v + e) - base(u, v - e))); return q if q.dot(out) > 0 else -q
    H = lambda s, t: puff * (max(0., 4 * s * (1 - s)) * max(0., 4 * t * (1 - t))) ** .5; fade = lambda u, v: min(1, 10 * u, 10 * (1 - u), 7 * v, 7 * (1 - v)); g_ = [0, .16, .5, .84, 1] if n > 2 else [0, .22, .78, 1] if n > 1 else [0, .5, 1]
    for j in range(int(2 * b) + 1):
        for i in range(int(2 * a) + 1):
            if (i + j) % 2 == 0: continue
            cu, cv = i / 2 / a, j / 2 / b
            if cu > 1 + 1e-6 or cv > 1 + 1e-6: continue
            q = lambda s, t: (clamp(cu + (s + t - 1) / 2 / a), clamp(cv + (s - t) / 2 / b)); z = lambda s, t: (lambda w: base(*w) + nrm(*w) * H(s, t) * max(0, fade(*w)))(q(clamp(s), clamp(t))); k0 = len(P); m = len(g_); c0 = nrm(cu, cv)
            for t in g_:
                for s_ in g_:
                    p = z(s_, t); d = .10; du, dv = z(min(1, s_ + d), t) - z(max(0, s_ - d), t), z(s_, min(1, t + d)) - z(s_, max(0, t - d)); r = unit(np.cross(du, dv)); r = c0 if float(np.linalg.norm(r)) < .5 else r if r.dot(c0) > 0 else -r; P.append(p); N.append(r)
            for y in range(m - 1):
                for x in range(m - 1):
                    A = [k0 + y * m + x, k0 + y * m + x + 1, k0 + (y + 1) * m + x + 1, k0 + (y + 1) * m + x]
                    for t in ((0, 1, 2), (0, 2, 3)):
                        t = [A[o] for o in t]; w = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
                        if float(np.linalg.norm(w)) > 1e-7: I += t if w.dot(c0) > 0 else t[::-1]
    C_._raw(P, N, I, mat)
    if rim:
        for ed in (lambda t: (t, 0), lambda t: (t, 1), lambda t: (0, t), lambda t: (1, t)): o = base(*ed(.5)) - base(.5, .5); skin(lambda u, v: base(*ed(u)) - nrm(*ed(u)) * rim * v, 6, 1, o, mat)
    if buttons:
        for j in range(1, int(2 * b)):
            for i in range(1, int(2 * a)):
                if (i + j) % 2 == 0 and i / 2 / a < .99 and j / 2 / b < .99: q = (i / 2 / a, j / 2 / b); dot(base(*q) + nrm(*q) * .0005, nrm(*q), .0085, buttons, .7, 5)


def lid_seal(s, body, nose=None):
    """the shelf behind the upper edge of the nose the bonnet closes on, with its black rubber: through the slit one sees it and not the engine"""
    z1 = s.F['z1']; nose = nose or s.nose; E = lambda q: v3(nose(q, 1)); Q = span(-.985, .985, 12); at_ = lambda q, v: (lambda p: [p, v3([p[0], p[1] - .020, p[2] - .012]), v3([p[0] * .985, min(p[1], s.top(p[0] * .95, z1 - .05)) - .030, z1 - .050])][v])(E(q))
    skin(lambda u, v: at_(lerp(-.985, .985, u), round(v * 2)), 12, 2, (0, 1, 0), body); sweep([lerp(at_(q, 1), at_(q, 2), .30) for q in Q], HALF(.011, .013), M('rubber', '#17191a'), out=(0, 1, 0), sharp=60)


def hood_back(s, col):
    '''closes the hood round the dials behind their board, or daylight comes in over it'''
    x0, a, b, W, _ = C_.cluster(s.c); e = 5. if s.c['dash'].get('style') == 'slab' else 3.2; P = []
    for i in range(24): t = i / 24 * TAU; c_, s_ = cos(t), sin(t); q = (abs(c_) ** e + abs(s_) ** e) ** (-1 / e); P.append(v3(W(c_ * q * (a + .023), -.012 + s_ * q * (b + .023), -.040)))
    m = sum(P) / len(P); n = unit(v3(W(0, 0, 1)) - v3(W(0, 0, 0))); I = []; k = len(P)
    for i in range(k): j = (i + 1) % k; I += [i, j, k] if np.cross(P[j] - P[i], m - P[i]).dot(n) > 0 else [j, i, k]
    C_._raw(P + [m], [n] * (k + 1), I, M('plastic', col))
_arch, _ends, _lid = C_.arch, C_.ends, C_.lid
def arch(s, a, deep=None, lip=.012, mat=None, lining='#3a332d'):
    """the wheel house of the library, its drum a little wider than the cut in the side, so that the two edges do not lie in each other"""
    az, ay, r = a; _arch(s, (az, ay, r + .004), deep, 0, None, lining)
    if lip:
        t0 = math.asin(clamp((s.sill - ay) / r, -1, 1)); sweep([(s.hw(az + cos(t) * r, ay + sin(t) * r) - .001, ay + sin(t) * r, az + cos(t) * r) for t in span(t0, PI - t0, 22)], [(lip * x, .013 * y) for x, y in ((-.6, -.9), (.7, -.9), (1., -.4), (1., .3), (.6, .8), (-.6, 1.))], mat or PAINT(), sharp=60)
def ends(s, *a, **k):
    """the strip before the windscreen lies 3.5 mm under the edges of the fenders and its slots"""
    if not s.F: return _ends(s, *a, **k)
    T = s.top; z0, z1 = s.zc - .051, s.F['z0'] - .002; s.top = lambda x, z: T(x, z) - (.0035 if z0 < z < z1 and abs(z - s.F['z0'] + .022) > 1e-6 else 0); _ends(s, *a, **k); del s.top
def lid(s, *a, **k):
    """the ribs along the lid lie a little lower than those across, where they meet"""
    W = C_.sweep; C_.sweep = lambda p, *b, **q: W([v3(o) - v3([0, .004, 0]) for o in p] if C_.CUR.half else p, *b, **q); f = _lid(s, *a, **k); C_.sweep = W; return f
def bare_roof(s, liner):
    """the roof of the library without the ribs of its lining: where an own ceiling hangs under it"""
    W = C_.sweep; R = round_rect(.004, .010, .0018, 1); C_.sweep = lambda p, sec, *a, **k: None if len(sec) == len(R) and np.allclose(np.array(sec, float), np.array(R, float)) else W(p, sec, *a, **k); roofpanel(s, liner=liner); C_.sweep = W
def both(*xs):
    """for k in both(): what is drawn on the left is kept once and mirrored to the right. both(.4, .8): at those places"""
    with half(): yield from (xs or (1,))
def spots_(L, body):
    """extra lights that come on with the lamps, with few corners: [(x, y, z, radius)]"""
    for x, y, z, r in L: lathe([(.001, -.050), (r * .60, -.044), (r * .95, -.018), (r * 1.05, .026), (r * .90, .036)], (x, y, z), M('metal', body), 'z', seg=16, smooth_=50); lathe([(r * .90, .030), (r * .5, .036), (.001, .038)], (x, y, z), M('metal', '#d9d5c6'), 'z', seg=14); lathe([(r * .88, .0325), (.001, .0405)], (x, y, z), M('glow', '#fff1c9', 'glow:front'), 'z', seg=14)
def gear_(s, wide=.10):
    """was: axles and brakes. They move now, src/art/running.js puts them there"""
def grooved(p, L, r, k, mat, ax='x', seg=14, d=.10):
    """a drum wound with rope, or a rubber bellows: k rings on one body"""
    lathe([(r * (1 if i % 2 else 1 - d), -L / 2 + L * i / 2 / k) for i in range(2 * k + 1)], p, mat, ax, seg=seg, smooth_=70)


def loom(pts, mat=None, clips=None, n=3, r=.0045):
    """a bundle of wires in tape, held by clips"""
    m = mat or M('plastic', '#1b1a19'); tube(pts, r * 1.9, m, seg=5, res=2); [tube([v3(p) + v3([.010 * (i - 1), .010, .004]) for p in pts], r * .55, M('plastic', c), seg=3, res=1) for i, c in enumerate(('#9a3a2c', '#c39a35', '#3c5a7d')[:n])]
    for i in (clips or range(1, len(pts) - 1)): p = v3(pts[i]); t = unit(v3(pts[min(i + 1, len(pts) - 1)]) - v3(pts[i - 1])); ring(r * 2.4, .0022, p, M('metal', STEEL), 'x' if abs(t[0]) > .6 else 'y' if abs(t[1]) > .6 else 'z', seg=8, n=3)


@car
def muckle():
    """a small farm lorry, about 1951: wings that run back into the doors, a cream grille like a row of teeth in a shield, lamps in the ends of the wings, a plank bed between round rear wings"""
    CREAM = M('matte', '#dccfa8'); CR = M('metal', CHROME); ZN = M('metal', '#8a8073'); BLK = '#2b2725'; IR = M('part', '#4b433d'); RUST = M('part', '#5d4c40'); ROOF = '#b39a6c'
    line = curve([(-.36, .53), (.0, .60), (.45, .74), (.90, .92), (1.25, 1.02), (1.6, 1.07), (2.4, 1.07)]); w1 = wave(line, lambda z: lerp(.006, .046, smooth(-.35, .65, z)), .52, .045); run_ = lambda z, y: w1(z, y) - .016 * math.exp(-((y - line(z) - .075) / .042) ** 2) * smooth(-.35, .1, z) * smooth(1.35, .9, z)      # the wing goes on into the door and dies there; above it the door is hollowed out a little
    s = Body('muckle', wing=.024, swell=.030, lines=[lambda z: line(z) - .17, line, lambda z: line(z) + .045], press=run_, skirt=lambda z: .36 + .13 * smooth(2.02, 2.30, z), snout=(.20, .046), corner=.17, round=.28, more=lambda z, y: -.055 * (1 - math.sqrt(max(0, 1 - clamp(1 - (z + .35) / .09) ** 2))), flare=.014, flareW=.07, roll=2.3, swage=[(1.09, .006, .05)], gutter=.112, roofP=3.4, roofE=.66, bowR=0, roofR=.006, bowF=.05, bowG=.035)
    c = s.c; H = s.H; b = c['bed']; y0, z0, z1, w = b['y'], b['z0'], b['z1'], b['w'] / 2; top = y0 + b['wall']; dF = s.doors['L'][0]; on0 = Form.on
    D_ = curve([(0, -.012), (.14, .014), (.34, .040), (.55, .052), (.72, .053), (.86, .043), (.95, .022), (1, 0)]); LX, LY = s.S['lampL']['at'][:2]; boss = lambda x, y: .026 * (1 - smooth(.112, .205, math.hypot(abs(x) - LX, (y - LY) * (1.0 if y < LY else .82)))); shield = lambda a, v: .030 * max(0, 1 - (a / .53) ** 2.2) * smooth(.04, .30, v) * smooth(1, .90, v) - .020 * math.exp(-((a - .556) / .020) ** 2) * smooth(.0, .16, v) * smooth(1, .93, v)
    def nose(q, v):                                                      # the face: a shield in the middle, a groove, the round ends of the wings
        x0 = q * s.xt(s.zf); y = lerp(s.k['low'], s.top(x0, s.zf), v); x = q * s.hw(s.zf, min(y, s.ys(s.zf))); return [x, y, s.zf + (D_(v) + shield(abs(x), v) + boss(x, y)) * (1 - abs(q) ** 5) ** (1 / 2.)]
    s.nose = nose; s.on = lambda e, x, y: [x, y, z0 - .035] if e == 'tail' else on0(s, e, x, y)
    ends(s, nose=False); roofpanel(s, liner=ROOF); cant(s, ROOF); s.c = {**c, 'axles': c['axles'][:1]}; underside(s); s.c = c; wipers_(s, M('metal', '#8a8378')); lo, hi, d = edges(s, 'windscreen'); screen(s, 'windscreen', lo, lambda q: hi(q) - v3([0, .006, 0]), d, chrome=True)
    mid = [lerp(lo(0), hi(0), t) + v3([0, .006 * 4 * t * (1 - t), .012 + .02 * 4 * t * (1 - t)]) for t in span(.005, .995, 5)]; sweep(mid, [(-.012, -.013), (.003, -.013), (.008, -.007), (.008, .007), (.003, .013), (-.012, .013)], PAINT(.95), out=(0, .5, 1), sharp=60)
    cw = -.312; cabin_(s, cw); Z, W = backwall(s, 1.415, 1.24, .39, .07, s.sill, M('plastic', '#8b7550'))
    # ---- the face
    lx, ly, lz = s.S['lampL']['at']; mx, my, mw, mh = 0, .800, .92, .340; E = holed(s, [(mx, my, mw, mh, .12, 14, 8), (lx, ly, .208, .208, .104, 7, 7), (-lx, ly, .208, .208, .104, 7, 7)], M('paint', '#ffffff', 'nose'), xs=[k * (.556 + q) / s.hw(s.zf, .8) for k in (1, -1) for q in (-.045, -.016, 0, .016, .045)] + [-.56, -.32, -.10, .10, .32, .56, -.90, .90, -.96, .96])
    well(E[0], .165, M('matte', '#231e1b'), None, taper=.10); lip(E[0], [(-.014, -.006), (.002, -.016), (.016, -.014), (.022, -.004), (.020, .008), (.008, .016), (-.014, .014)], CREAM); lip([[p + v3([0, 0, .0205]) for p in E[0][0]], E[0][1]], HALF(.0045, .003), CR, 30)
    for e in E[1:]: well(e, .085, M('part', '#2f2926'), M('part', '#1c1917'), taper=.45); lip(e, [(-.010, -.010), (.008, -.013), (.018, -.006), (.018, .006), (.008, .016), (-.010, .014)], PAINT())
    R_ = mh / 2; gx = lambda y: mw / 2 - .12 + math.sqrt(max(0, .12 ** 2 - max(0, abs(y - my) - (R_ - .12)) ** 2)); hy = lambda x: R_ - .12 + math.sqrt(max(0, .12 ** 2 - max(0, abs(x) - (mw / 2 - .12)) ** 2))
    for i in range(13):                                                  # teeth, each with a round back and a bright edge
        x = (i - 6) * .0675; hh = hy(x) + .004; zz = lambda y: s.on('nose', x, y)[2] - .006 + .012 * (1 - ((y - my) / hh) ** 4); pts = [(x, y, zz(y)) for y in (my - hh, my - hh * .8, my - hh * .35, my + hh * .35, my + hh * .8, my + hh)]
        sweep(pts, [(-.050, -.005), (-.010, -.013), (.006, -.010), (.0105, 0), (.006, .010), (-.010, .013), (-.050, .005)], CREAM, out=(0, 0, 1), sharp=50)
        sweep([p + v3([0, 0, .0102]) for p in map(v3, pts[1:-1])], HALF(.0032, .0026), CR, out=(0, 0, 1))
    for y in (my - .085, my, my + .085): sweep([(x, y, s.on('nose', x, y)[2] - .062) for x in span(-gx(y) + .004, gx(y) - .004, 6)], round_rect(.010, .014, .003, 1), M('part', '#37302b'), out=(0, 0, 1))
    zg = 2.268; mesh_ = M('part', '#3b3430'); [rod((x, my - hy(x) * .95, zg), (x, my + hy(x) * .95, zg), .0022, mesh_, 3) for x in span(-.42, .42, 18)]; [rod((-gx(y) * .97, y, zg), (gx(y) * .97, y, zg), .0022, mesh_, 3) for y in span(my - .15, my + .15, 7)]      # a screen against flies, and behind it the real radiator
    p = v3(s.on('nose', 0, 1.022)); ell = [(.105 * cos(a), .030 * sin(a)) for a in span(0, TAU, 22)[:-1]]; plate(ell, .008, p + v3([0, 0, .004]), CR, r=.002, rot=(-14, 0, 0)); plate([(x * .88, y * .78) for x, y in ell], .008, p + v3([0, .0005, .0068]), M('matte', '#5a1f18'), r=.0008, rot=(-14, 0, 0)); words('MUCKLE', .030, p + v3([0, .0015, .0118]), M('metal', '#efe2b8'), .0008, rot=(-14, 0, 0))
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .5) * .95, lerp(.36, .512, v), s.zf - .020 - .03 * (1 - v)], 6, 2, (0, 0, 1), M('matte', '#2b2725'))
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf); flank(s, 'quarterL', s.zr, dF['z0'], step=.07); arch(s, s.arches[0], lip=.014); rocker(s, s.zr + .01, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s, w=.056)
        zq = lambda y: max(s.zd, s.zR(y)); sheet(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) if y >= s.belt else s.hw(z, y), y, z])(lerp(zq(y), max(dF['z0'] - .004, s.zR(y) + .085), u)))(lerp(s.ft(-.3) - .045, s.yg + .004, v)), [0, .08, .2, .35, .5, .75, 1], 4, (1, 0, -.4), PAINT(), r=.008, deep=.03, back=M('plastic', shade(s.trim2, .9)))
        jamb(s, dF['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        for i in range(4):                                               # gills that let the heat out, each with its own lip
            z = 1.165 - i * .050; y = .915 + .012 * i; x = lambda q: s.hw(z, q); ha = .060; sheet(lambda u, v: (lambda q, t: [x(q) + .001 + .014 * math.sin(t * PI) ** .5 * (1 - v), q, z + .016 - .030 * v])(lerp(y - ha, y + ha, u), clamp(u, .001, .999)), [0, .06, .2, .5, .8, .94, 1], 2, (1, 0, .3), PAINT(), hem=False); skin(lambda u, v: [x(lerp(y - ha, y + ha, u)) + .001 + .014 * math.sin(clamp(u, .001, .999) * PI) ** .5 * v, lerp(y - ha, y + ha, u), z + .0165], [0, .06, .2, .5, .8, .94, 1], 1, (0, 0, 1), M('matte', '#100d0c'))
        q = v3([s.hw(1.42, .985), .985, 1.42]); [sweep([(s.hw(z, y) + .002, y, z) for z in span(1.20, 1.66 - o, 6)], [(-.004, -.006), (.004, -.004), (.006, 0), (.004, .004), (-.004, .006)], CR) for y, o in ((1.015, 0), (.995, .07))]      # two bright strokes on the wing
        # a small lamp on top of every wing, like a bullet
        zi = 2.17; xi = (s.hx(zi) + s.xt(zi)) / 2; yi = s.top(xi, zi); pad((.034, .040, .105), (xi, yi + .010, zi - .010), CR, r=.6, n=2); lathe([(.001, -.078), (.010, -.066), (.018, -.040), (.0225, -.008), (.0225, .010)], (xi, yi + .030, zi), CR, 'z', seg=14, smooth_=60); lathe([(.0245, .006), (.0245, .014), (.021, .017)], (xi, yi + .030, zi), CR, 'z', seg=14); lathe([(.0205, .013), (.018, .028), (.010, .038), (.001, .041)], (xi, yi + .030, zi), M('plastic', '#d98a26'), 'z', seg=14, smooth_=60)
        # turn lamps under the big ones
        p = v3(s.on('nose', .715, .672)); lathe([(.034, -.012), (.036, .003), (.032, .008), (.027, .006)], p, CR, 'z', seg=18, smooth_=50); lathe([(.028, .003), (.022, .013), (.010, .018), (.001, .019)], p, M('plastic', '#d58425'), 'z', seg=16, smooth_=60)
        # a running board with rubber on it; its front end rises into the wing
        xb = .955; zb0, zb1 = -.335, 1.03; yb = lambda z: .318 + .05 * smooth(.90, 1.06, z); sheet(lambda u, v: (lambda q, z: [lerp(.80, xb, min(1, q / .8)) + (.0 if q < .8 else .010 * sin((q - .8) / .2 * PI / 2)), yb(z) - (0 if q < .8 else .046 * (q - .8) / .2), z])(v, lerp(zb0, zb1, u)), [0, .03, .5, .88, .94, .97, 1], [0, .4, .78, .82, .88, 1], (.3, 1, 0), PAINT(.94), r=.004, deep=.012, back=IR)
        sheet(lambda u, v: [lerp(.822, .938, v), .3225, lerp(-.29, .86, u)], [0, .01, .99, 1], [0, .05, .95, 1], (0, 1, 0), M('rubber', '#2c2926'), r=.003, deep=.005)
        for i in range(7): sweep([(.834 + i * .0153, .3225, -.27), (.834 + i * .0153, .3225, .84)], [(-.001, -.0045), (.005, -.0025), (.005, .0025), (-.001, .0045)], M('rubber', '#383430'), out=(0, 1, 0), sharp=30)
        sweep([(xb + .010, yb(z) - .022, z) for z in (zb0 + .01, 0, .5, .86, .95, 1.02)], HALF(.007, .004), CR); box((.030, .055, .012), (.940, .300, zb0 - .003), CR, r=.004)
        for z in (-.2, .35, .85): sweep([(.60, .2935, z), (.935, .2885, z)], round_rect(.030, .045, .006, 1), IR, out=(0, 1, 0))
        # rain gutter ends, hinge straps of the cab, seams with rivets on the rear corner
        for y in (.62, .86, 1.06): dot((s.hw(-.275, y) + .0002, y, -.275), (1, 0, 0), .006, PAINT(.9))
    weather(s)
    # ---- the chassis behind the cab
    with half():
        sweep([(.36, .37, -.10), (.36, .37, -.30), (.36, .60, -.62), (.36, .60, z0 + .03)], [(-.062, -.03), (-.062, .03), (-.050, .03), (-.050, -.018), (.050, -.018), (.050, .03), (.062, .03), (.062, -.03)], RUST, out=(0, 1, 0), sharp=30)
        sweep([(.36, .698, z1 - .02), (.36, .698, z0 + .02)], round_rect(.074, .055, .008, 1), M('matte', '#5b4833'), out=(0, 1, 0))      # bearers of hardwood
        for z in (z1 - .16, -1.0, -1.85, z0 + .12): tube([(.396, .53, z), (.396, .742, z), (.324, .742, z), (.324, .53, z)], .008, IR, seg=6, res=1, smooth_=False)
        # the rear wings: round and painted like the front ones, hung on the side of the bed
        ay, az = .39, -1.42; Rw = lambda a: .492 + .075 * smooth(PI * .60, PI, a) + .018 * smooth(PI * .35, 0, a); sec = [(.874, .000), (.894, .012), (.916, .016), (.937, .009), (.953, -.008), (.961, -.034), (.960, -.066), (.950, -.080)]; A0, A1 = .10, PI - .02; m = len(sec) - 1
        def rw(u, v): a = lerp(A0, A1, u); k = v * m; i = min(m - 1, int(k)); x, o = lerp(sec[i][0], sec[i + 1][0], k - i), lerp(sec[i][1], sec[i + 1][1], k - i); R = Rw(a) + o; return [x, ay + sin(a) * R * (.965 if a < 0 else 1), az + cos(a) * R]
        sheet(rw, 15, [i / m for i in range(m + 1)], lambda p: (.6, p[1] - ay, p[2] - az), M('paint', C_._mud(s), 'bedL'), deep=.008, r=.003, back=M('matte', '#1c1917'))
        guard(az, ay, .478, .655, .884, .782, M('matte', BLK), M('matte', '#1c1917'), a0=.16, a1=PI - .02, drop=.02, n=9)
        for z in (-1.42 - .38, -1.42 + .38): rod((.36, .72, z), (.70, .735, z), .011, IR, 6)
        box((.215, .235, .010), (.835, .270, -1.985), M('rubber', '#2a2624'), (-3, 0, 0), r=.004); box((.225, .036, .016), (.835, .392, -1.980), IR, r=.003); [dot((x, .392, -1.989), (0, 0, -1), .006, ZN) for x in (.76, .835, .91)]; dot((.835, .20, -1.9868), (0, 0, -1), .020, M('plastic', '#8f2a20'), .2, 10)      # mud flaps with a reflector
        tube([(.375, .60, -1.950), (.50, .55, -1.952), (.70, .400, -1.965), (.93, .394, -1.967)], .010, IR, seg=6, res=2)
    for z in (-.62, -1.1, -1.75, z0 + .06): box((.70, .09, .055), (0, .60, z), RUST, r=.006)
    rod((0, .46, .2), (0, .42, -1.32), .030, M('part', '#5a4d43'), 10); ball(.115, (0, .39, -1.42), M('part', '#3b342f'), (1, .9, .95), 14); rod((-.70, .39, -1.42), (.70, .39, -1.42), .036, M('part', '#3b342f'), 8)
    # left the tank, right a chest for tools
    lathe([(.001, -.20), (.085, -.20), (.122, -.185), (.132, -.165), (.132, .165), (.122, .185), (.085, .20), (.001, .20)], (.575, .555, -.70), M('part', '#3a3431'), 'z', seg=22); rod((.36, .60, -.62), (.48, .60, -.62), .016, IR, 6)
    for z in (-.80, -.60): ring(.134, .006, (.575, .555, z), ZN, 'z', seg=22, n=4); rod((.575, .685, z), (.575, .815, z), .009, ZN, 6)
    box((.36, .235, .40), (-.60, .56, -.70), M('matte', '#6a5138'), r=.010, seg=2); box((.375, .018, .415), (-.602, .684, -.70), IR, r=.004); box((.012, .185, .35), (-.7835, .555, -.70), M('matte', '#785c40'), r=.005); box((.012, .05, .035), (-.792, .655, -.70), ZN, r=.004); ring(.016, .0035, (-.798, .626, -.70), ZN, 'x', seg=10, n=4)
    for z in (-.86, -.54): box((.375, .245, .022), (-.60, .56, z), IR, r=.003); rod((-.60, .69, z), (-.60, .815, z), .009, ZN, 6)
    # ---- the bed: planks with iron strips between them
    n = 9; pw = 2 * w / n; zm, ln = (z0 + z1) / 2, z1 - z0; WD = ['#9a7c54', '#86694a', '#a68a62', '#7f6748']
    def grain(base, i, e0, e1, ax=2):
        def f(p, n_): t = (p[ax] - e0) / (e1 - e0); k = .80 + .24 * smooth(0, .10, t) * smooth(0, .10, 1 - t) + .10 * (rnd(int(t * 7) + i * 13, 2) - .5) + .06 * (rnd(i, 5) - .5); return shade(base, k)
        return f
    for i in range(n):
        x = -w + (i + .5) * pw; m = M('matte', grain(WD[(i * 5 + 1) % 4], i, z0, z1)); zz = [z1 - .004, *[lerp(z1, z0, t) for t in (.12, .3, .5, .7, .88)], z0 + .004 + .012 * rnd(i, 7)]; sweep([(x, y0 - .0175, z) for z in zz], [(-pw / 2 + .006, -.0165), (pw / 2 - .006, -.0165), (pw / 2 - .006, .0135), (pw / 2 - .010, .0165), (-pw / 2 + .010, .0165), (-pw / 2 + .006, .0135)], m, out=(1, 0, 0), sharp=30)
        for z in (z1 - .10, z0 + .10): [dot((x + e, y0 - .001, z), (0, 1, 0), .0045, M('metal', '#5b524a'), .3) for e in (-pw * .28, pw * .28)]
        if i: xs = -w + i * pw; box((.030, .005, ln - .05), (xs, y0 + .001, zm), ZN, r=.0015); [dot((xs, y0 + .0034, z), (0, 1, 0), .007, M('metal', '#6e675d')) for z in span(z0 + .12, z1 - .12, 4)]
    skin(lambda u, v: [(1 - 2 * u) * w, y0 - .036, lerp(z0, z1, v)], 1, 1, (0, -1, 0), M('matte', '#5a4630'))
    for z in (z0 + .10, -1.9, zm, -.95, z1 - .10): sweep([(-w - .02, y0 - .072, z), (w + .02, y0 - .072, z)], [(-.036, -.022), (-.030, -.022), (-.030, .016), (.030, .016), (.030, -.022), (.036, -.022), (.036, .022), (-.036, .022)], IR, out=(0, 1, 0), sharp=30)
    for k in (1, -1):                                                    # rings to tie things to, sunk between the planks
        for z in (z0 + .22, z1 - .22): x = k * (w - .085); box((.060, .005, .080), (x, y0 + .001, z), ZN, r=.002); ring(.022, .0038, (x, y0 + .0060, z), M('metal', '#b0a898'), seg=12, n=4); box((.012, .010, .050), (x + k * .020, y0 + .006, z), ZN, r=.002)
    with half():
        def side(u, v): z, y = lerp(z1, z0, u), lerp(y0 - .035, top, v); g_ = math.exp(-((v - .515) / .022) ** 2); return [w + .034 + .012 * (1 - (2 * v - 1) ** 8) - .014 * g_, y, z]
        sheet(side, [0, .01, .25, .5, .75, .99, 1], [0, .03, .10, .3, .46, .49, .515, .54, .57, .75, .93, .97, 1], (1, 0, 0), M('paint', '#ffffff', 'bedL'), deep=.010, back=None)
        for j, (a, e) in enumerate(((y0 + .004, y0 + .172), (y0 + .180, top - .004))):
            m = M('matte', grain(WD[j * 2 + 1], 31 + j, z0, z1)); sweep([(w + .015, (a + e) / 2, z) for z in [z1 - .004, *[lerp(z1, z0, t) for t in (.15, .35, .6, .85)], z0 + .006]], round_rect(.026, e - a, .005, 1), m, out=(1, 0, 0), sharp=30)
        for z in (z0 + .12, -1.75, -1.1, z1 - .10): box((.004, b['wall'] - .02, .050), (w - .0005, y0 + b['wall'] / 2, z), M('part', '#3b3430'), r=.001); [dot((w - .0025, y0 + q, z), (-1, 0, 0), .009, ZN) for q in (.06, .13, .23, .30)]      # straps and carriage bolts on the inner side
        sweep([(w + .022, top + .004, z0 + .012), (w + .022, top + .004, z1 - .004)], [(-.030, -.012), (-.026, -.012), (-.026, .003), (.030, .003), (.030, -.026), (.034, -.026), (.034, .007), (-.030, .007)], ZN, out=(1, 0, 0), sharp=30)
        for z in (z0 + .12, -1.75, -1.1, z1 - .10):                       # iron stakes in their pockets, a ring at the top
            yl = {-1.75: .845, -1.1: .845}.get(z, y0 - .11); sweep([(w + .046, yl, z), (w + .046, top + .014, z)], [(-.012, -.029), (.010, -.029), (.014, -.025), (.014, .025), (.010, .029), (-.012, .029)], M('part', '#2f2a27'), out=(1, 0, 0), sharp=50)
            if yl < .8: box((.036, .055, .078), (w + .044, y0 - .068, z), IR, r=.004)
            for y in (y0 + .09, y0 + .27): nut((w + .060, y, z), (1, 0, 0), .011, ZN, .6)
            box((.030, .014, .050), (w + .046, top + .018, z), M('part', '#2f2a27'), r=.004); ring(.016, .0036, (w + .046, top + .038, z), ZN, 'z', seg=9, n=3)
        for z in (-.78, -2.13): tube([(w + .040, y0 - .008, z + .03), (w + .064, y0 - .012, z + .028), (w + .070, y0 - .040, z), (w + .064, y0 - .012, z - .028), (w + .040, y0 - .008, z - .03)], .006, ZN, seg=6, res=3)      # hooks for ropes
        box((.05, .32, .05), (w + .008, y0 + .19, z0 + .020), IR, r=.004)
        # the chain that holds the gate, hung on its hook, and the pin on a string
        chain((w + .061, top - .045, z0 + .050), (w + .061, top - .040, z0 + .300), .13, ZN, 10); [tube([(w + .040, top - .035, z), (w + .063, top - .038, z), (w + .067, top - .052, z), (w + .059, top - .058, z)], .004, ZN, seg=6, res=2) for z in (z0 + .050, z0 + .300)]
    # the front wall of the bed, higher than its sides, and iron bars before the rear window
    yh = top + .12; sheet(lambda u, v: [(1 - 2 * u) * (w + .03), lerp(y0 - .03, yh, v), z1 + .030 + .010 * (1 - (2 * v - 1) ** 8) - .013 * math.exp(-((v - .5) / .025) ** 2)], [0, .01, .25, .5, .75, .99, 1], [0, .04, .2, .44, .48, .5, .52, .56, .8, .96, 1], (0, 0, 1), M('paint', '#ffffff', 'headboard'), deep=.010)
    for j in range(3): a = lerp(y0 + .004, yh, j / 3); m = M('matte', grain(WD[(j * 3 + 2) % 4], 51 + j, -w, w, 0)); sweep([(x, a + (yh - y0) / 6 - .003, z1 + .012) for x in (-w + .01, -w * .6, 0, w * .6, w - .01)], round_rect(.026, (yh - y0) / 3 - .008, .005, 1), m, out=(0, 0, 1), sharp=30)
    sweep([(-w - .03, yh + .004, z1 + .02), (w + .03, yh + .004, z1 + .02)], round_rect(.046, .012, .004, 1), ZN, out=(0, 0, 1)); POST = M('part', '#2f2a27')
    for x in (-.80, -.27, .27, .80): box((.055, yh - y0 + .10, .014), (x, (yh + y0) / 2 - .04, z1 - .006), POST, r=.004); [nut((x, y, z1 - .012), (0, 0, -1), .010, ZN) for y in (y0 + .07, y0 + .23, yh - .06)]
    yg = 1.635; zg_ = z1 + .022; tube([(-.72, yh, zg_), (-.72, yg - .06, zg_), (-.69, yg - .015, zg_), (-.64, yg, zg_), (.64, yg, zg_), (.69, yg - .015, zg_), (.72, yg - .06, zg_), (.72, yh, zg_)], .014, POST, seg=8, res=1); [rod((x, yh, zg_), (x, yg, zg_), .0075, POST, 5) for x in span(-.56, .56, 7)]; rod((-.72, 1.47, zg_), (.72, 1.47, zg_), .0095, POST, 6)
    for x in (-.72, .72): box((.05, .012, .045), (x, yh + .012, zg_), POST, r=.003)
    # a rope over the bars, wound up; a lamp that shines on the load
    ROPE = M('cloth', '#c4a873'); Rr = lambda k, t: (.50 + (.066 + .009 * k) * cos(t * TAU), 1.505 + (.094 + .008 * k) * sin(t * TAU) - .035, zg_ - .020 - .006 * (k % 2)); [_tube([Rr(k, i / 12) for i in range(12)], .0085, ROPE, seg=4, res=1, closed=True, smooth_=False) for k in range(4)]; tube([(.50, 1.600, zg_ - .036), (.500, 1.585, zg_ - .038), (.505, 1.54, zg_ - .038), (.49, 1.45, zg_ - .036), (.505, 1.35, zg_ - .034)], .0095, ROPE, seg=6, res=2); tube([(.53, 1.60, zg_ - .010), (.50, 1.602, zg_ - .036), (.465, 1.592, zg_ - .010)], .0095, ROPE, seg=6, res=2)
    xl, yl, zl = -.50, yg + .045, zg_; rod((xl, yg, zl), (xl, yl, zl), .009, POST, 7); lathe([(.001, .044), (.026, .040), (.043, .018), (.047, -.010), (.050, -.014), (.046, -.022), (.040, -.020)], (xl, yl + .028, zl), CREAM, 'z', rot=(78, 0, 0), seg=16, smooth_=50); lathe([(.041, -.018), (.020, -.026), (.001, -.028)], (xl, yl + .028, zl), M('plastic', '#d9d3bd'), 'z', rot=(78, 0, 0), seg=14)
    # ---- the tail: an iron beam, lamps in tin cups, the plate
    sweep([(-w - .02, .762, z0 + .006), (w + .02, .762, z0 + .006)], [(-.050, .024), (-.050, -.024), (-.043, -.024), (-.043, .015), (.043, .015), (.043, -.024), (.050, -.024), (.050, .024)], IR, out=(0, 1, 0), sharp=30)
    with half():
        lathe([(.001, .040), (.040, .038), (.062, .022), (.066, -.006)], (.76, .742, z0 - .030), PAINT(), 'z', seg=16); xb_ = .635; pad((.070, .070, .040), (xb_, .742, z0 - .032), PAINT(), r=.35); lens((xb_, .742, z0 - .054), .056, .056, .012, '#d58425', ribs=6); sweep([(xb_ + a, .742 + e, z0 - .053) for a, e in round_rect(.060, .060, .013, 3)], round_rect(.006, .006, .002, 1), CR, out=(0, 0, -1), closed=True)
        p = (.545, .742, z0 - .028); lathe([(.001, .020), (.026, .018), (.029, -.006), (.024, -.009)], p, CR, 'z', seg=16); lathe([(.024, -.006), (.010, -.010), (.001, -.0105)], p, M('plastic', '#a32a20'), 'z', seg=14)
    tail_lamp(s, [(k * .76, .742, .104, .104) for k in (1, -1)], rim=CR); plate_('MUCKLE', (.16, .752, z0 - .039), .32); [box((.030, .060, .024), (.16 + q, .752, z0 - .026), IR, r=.003) for q in (-.10, .10)]
    for x in (-.5, .55): box((.05, .12, .06), (x, .70, z0 + .03), IR, r=.005)
    # over the windscreen a tin peak against the sun, three small lamps on the roof, ribs pressed into it, a rack for ladders
    zf = lambda q: s.roof(q * .9, 1); sheet(lambda u, v: (lambda p: [p[0] * (1 - .02 * v), p[1] + .012 - .030 * v - .03 * v * v, p[2] - .006 + .125 * v * (1 - .25 * abs(1 - 2 * u) ** 3)])(zf(1 - 2 * u)), [0, .03, .12, .3, .5, .7, .88, .97, 1], [0, .3, .7, 1], (0, 1, .3), PAINT(), r=.004, deep=.007, back=M('matte', '#6d655a')); sweep([v3(zf(q)) + v3([-.02 * zf(q)[0], -.0495, .1248 * (1 - .25 * abs(q) ** 3)]) for q in span(-.98, .98, 10)], round_rect(.007, .010, .003, 1), CR, out=(0, 0, 1))
    for x in (-.42, 0, .42): y = s.roof(x / .75, .80)[1]; z = s.roof(x / .75, .80)[2]; pad((.050, .014, .085), (x, y + .003, z), CR, r=.5, n=1); pad((.036, .034, .060), (x, y + .018, z + .003), M('plastic', '#d98a26'), r=.75, n=1)
    with half():
        rod(v3(zf(.62)) + v3([0, -.030, .008]), v3(zf(.62)) + v3([0, -.022, .085]), .006, IR, 6)
        for a in (.22, .60): sweep([(s.roof(a, t)[0], s.roof(a, t)[1] + .0005, s.roof(a, t)[2]) for t in span(.10, .66, 6)], [(-.008, -.017), (.0055, -.009), (.0065, .009), (-.008, .017)], PAINT(), out=(0, 1, 0), sharp=60)
    # ---- what comes off
    card_(s, doorshell(s, 'doorL', vent=True, step=.13)); zh = dF['z0'] + .115
    with at('doorL'):
        for y in (.62, .99):                                              # strap hinges with three bolts each
            sweep([(s.hw(z, y) + .001, y, z) for z in (.838, .79, .72, .64)], [(-.004, -.017), (.004, -.017), (.006, -.012), (.006, .012), (.004, .017), (-.004, .017)], PAINT(.92), sharp=50); cyl(.0095, .062, (s.hw(.838, y) + .006, y, .838), PAINT(.92), seg=10); [nut((s.hw(z, y) + .0065, y, z), (1, 0, 0), .0065, ZN, .5) for z in (.665, .715, .775)]
        zz = span(dF['z0'] + .02, dF['z1'] - .02, 6); sweep([(s.up(z, s.belt) + .046, s.belt - .012, z) for z in zz], [(-.012, -.006), (.004, -.005), (.007, 0), (.004, .005), (-.012, .006)], CR, sharp=60)
    f = lid(s, 'hood', liner='#6d5b49', step=.13, crease=lambda q, t: (.030 * (1 - smooth(.16, .36, abs(q))) + .012 * math.exp(-(q / .075) ** 2)) * smooth(0, .10, t) * smooth(1, .70, t) - .008 * math.exp(-((abs(q) - .50) / .035) ** 2) * smooth(.05, .16, t) * smooth(1, .90, t)); F_ = s.F; ytop = lambda x, z: f((1 - x / (s.hx(z) - .006)) / 2, (z - F_['z0'] - .005) / (F_['z1'] - F_['z0'] - .010))[1]
    with at('hood', 'frame', half=True):
        for i in range(7):                                              # louvres pressed into the lid
            z = lerp(F_['z0'], F_['z1'], .16 + i * .066); xs = span(.42, .62, 5); sheet(lambda u, v: (lambda x: [x, ytop(x, z) + .001 + .015 * math.sin(clamp(u, .001, .999) * PI) ** .45 * (1 - v), z + .014 - .030 * v])(lerp(.42, .62, u)), [0, .06, .2, .5, .8, .94, 1], 2, (0, 1, .3), PAINT(), hem=False); skin(lambda u, v: (lambda x: [x, ytop(x, z) + .001 + .015 * math.sin(clamp(u, .001, .999) * PI) ** .45 * v, z + .0145])(lerp(.42, .62, u)), [0, .06, .2, .5, .8, .94, 1], 1, (0, 0, 1), M('matte', '#100d0c'))
        z = F_['z1'] - .13; box((.05, .014, .045), (.665, ytop(.665, z) + .004, z), ZN, r=.004); tube([(.668, ytop(.668, z) + .012, z - .012), (.700, ytop(.70, z) + .014, z - .010), (.712, ytop(.71, z) + .004, z)], .005, ZN, seg=6, res=3)
    with at('hood'):
        rail = [(0, ytop(0, z) + .0005, z) for z in span(F_['z0'] + .06, F_['z1'] - .16, 6)]; sweep(rail, [(-.006, -.008), (.004, -.006), (.007, 0), (.004, .006), (-.006, .008)], CR, out=(0, 1, 0), sharp=60)
        z = F_['z1'] - .120; y = ytop(0, z); lathe([(.001, .085), (.008, .080), (.017, .058), (.021, .020), (.018, -.030), (.010, -.075), (.001, -.095)], (0, y + .024, z), CR, 'z', seg=12, smooth_=60); sheet(lambda u, v: [.0035 * (1 - v), y + .030 + .046 * v * smooth(0, .75, u), z + .040 - .150 * u - .020 * v], 5, 2, (1, 0, 0), CR, hem=False); sheet(lambda u, v: [-.0035 * (1 - v), y + .030 + .046 * v * smooth(0, .75, u), z + .040 - .150 * u - .020 * v], 5, 2, (-1, 0, 0), CR, hem=False); box((.018, .024, .075), (0, y + .008, z - .005), CR, r=.004)      # a bright dart with a fin
        [box((.030, .028, .040), (q, ytop(q, zz_) - .024, zz_), M('rubber', '#26221f'), r=.002) for zz_ in (F_['z0'] + .087, F_['z1'] - .087) for q in (-.45, 0, .45)]
        z = F_['z1'] - .028; pad((.15, .018, .030), (0, ytop(0, z) + .008, z), CR, r=.45, n=2)
    X, Y, Zt = s.S['trunk']['at']; Wt, HH, _ = s.S['trunk']['size']
    with at('trunk'):
        a, e = Y - HH / 2 + .008, Y + HH / 2 - .006; fld = lambda u, v: smooth(.055, .075, u) * smooth(.055, .075, 1 - u) * smooth(.16, .23, v) * smooth(.12, .19, 1 - v); sheet(lambda u, v: [(2 * u - 1) * (Wt / 2 - .004), lerp(a, e, v), Zt - .018 - .012 * (1 - (2 * v - 1) ** 8) + .011 * fld(u, v)], [0, .008, .05, .058, .065, .072, .08, .3, .5, .7, .92, .928, .935, .942, .95, .992, 1], [0, .03, .10, .15, .18, .21, .24, .5, .80, .83, .86, .89, .95, .98, 1], (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.012)
        for j in range(2): y = lerp(a, e, (j + .5) / 2); m = M('matte', grain(WD[j + 1], 71 + j, -Wt / 2, Wt / 2, 0)); sweep([(x, y, Zt + .012) for x in (-Wt / 2 + .008, -.5, 0, .5, Wt / 2 - .008)], round_rect(.026, (e - a) / 2 - .006, .005, 1), m, out=(0, 0, 1), sharp=30)
        for x in (-.70, 0, .70): box((.050, HH - .05, .004), (x, Y, Zt + .0265), M('part', '#3b3430'), r=.001); [dot((x, Y + q, Zt + .0285), (0, 0, 1), .009, ZN) for q in (-.13, -.05, .05, .13)]
        letters('MUCKLE', .150, .023, (0, Y + .004, Zt - .0188), CREAM, .005, (0, 0, -1), gap=.036); sweep([(-Wt / 2 + .002, e + .004, Zt - .004), (Wt / 2 - .002, e + .004, Zt - .004)], round_rect(.050, .012, .004, 1), ZN, out=(0, 0, 1))
        for x in (-.55, .55):
            cyl(.017, .110, (x, a + .004, Zt - .032), IR, 'x', seg=10); sweep([(x, a + .002, Zt - .036), (x, a + .045, Zt - .034), (x, a + .085, Zt - .028)], round_rect(.006, .060, .002, 1), IR, out=(0, 0, -1)); nut((x, a + .060, Zt - .034), (0, 0, -1), .009, ZN)
        for k in (1, -1):                                                 # latches: a bolt in a guide, its handle turned down
            x = k * (Wt / 2 - .052); box((.080, .055, .010), (x, e - .058, Zt - .0300), POST, r=.003); cyl(.0085, .105, (x + k * .010, e - .058, Zt - .038), ZN, 'x', seg=10); [box((.014, .030, .024), (x + q, e - .058, Zt - .0395), POST, r=.003) for q in (-.026, .026)]; tube([(x, e - .058, Zt - .040), (x, e - .072, Zt - .056), (x, e - .108, Zt - .054)], .0050, ZN, seg=6, res=2); ball(.009, (x, e - .112, Zt - .054), M('matte', '#8f2a20'), seg=8)
        box((.20, .024, .006), (0, e - .038, Zt - .0325), ZN, r=.002); tube([(-.075, e - .038, Zt - .032), (-.070, e - .038, Zt - .060), (.070, e - .038, Zt - .060), (.075, e - .038, Zt - .032)], .006, ZN, seg=7, res=2)
    # a round bumper of pressed steel, cream, with horns of rubber and bright hooks
    x, y, z = s.S['bumperF']['at']; w_, h, d_ = s.S['bumperF']['size']; bar(s, 'bumperF', [(-.012, -.066), (.020, -.068), (.042, -.056), (.052, -.034), (.050, -.012), (.041, 0), (.050, .012), (.052, .034), (.042, .056), (.020, .068), (-.012, .066)], CREAM, wrap=.115, power=3.0); ends_(s, 'bumperF', [(-.012, -.066), (.020, -.068), (.042, -.056), (.052, -.034), (.050, -.012), (.050, .012), (.052, .034), (.042, .056), (.020, .068), (-.012, .066)], CREAM, .115)
    with at('bumperF'):
        zc = lambda q: -.115 * abs(q / (w_ / 2)) ** 3.0; sweep([(q, y, z + .046 + zc(q)) for q in span(-w_ / 2 * .93, w_ / 2 * .93, 12)], [(-.006, -.007), (.003, -.005), (.005, 0), (.003, .005), (-.006, .007)], CR, out=(0, 0, 1), sharp=60)
        for k in (1, -1):
            pad((.050, .185, .075), (k * .34, y + .004, z + .030), CREAM, r=.45, n=3); pad((.028, .150, .020), (k * .34, y + .004, z + .072), M('rubber', '#26221f'), r=.5)
            box((.055, .08, .16), (k * w_ * .2, y - .004, z - .068), IR, r=.004); [nut((k * .435, y + g_, z + .0505 + zc(.435)), (0, 0, 1), .010, CR) for g_ in (.032, -.032)]
            tube([(k * .16, y - .045, z + .012), (k * .16, y - .066, z + .050), (k * .16, y - .058, z + .092), (k * .16, y - .020, z + .098), (k * .16, y - .006, z + .080)], .0105, M('part', '#a8322a'), seg=8, res=3, radii=[1.3, 1.1, 1.1, 1, .7])
    headlamp(s, 'lampL', .094); mirror(s, 'box', '#26231f'); seats_(s)


def cabin_(s, back):
    """floor, walls and the dashboard of the lorry: pressed steel in the colour of the car, a shelf with a rail, cream knobs, a heater like a small stove"""
    W0 = C_.dashboard; C_.dashboard = lambda *a, **k: None; cabin(s, back=back, carpet='#4a3626', vents=False, shelf=False, mat=False); C_.dashboard = W0; under_(s, back)
    CR = M('metal', CHROME); CREAM = '#e2d6b8'; DK = M('plastic', '#211c19'); BR = M('plastic', '#4a392d'); P_ = PAINT(.97); yd = s.belt; zc = s.zc; TOP = [(.03, s.ft(zc) - .034 - yd), (-.05, -.010), (-.10, .012), (-.165, .011), (-.186, .002), (-.195, -.012), (-.192, -.026), (-.180, -.036)]
    LOW = [(-.180, -.036), (-.186, -.044), (-.212, -.050), (-.236, -.058), (-.250, -.072), (-.256, -.092), (-.257, -.125), (-.256, -.160), (-.250, -.186), (-.236, -.204), (-.205, -.216), (-.14, -.226), (-.08, -.235)]; ym = yd - .126; rx = -.215; b = Board(s, TOP, LOW, BR, P_, yd, holes=[(rx, ym, .197, .069), (-.625, ym - .004, .330, .092)], parts=[(0, 9, P_), (9, 12, DK)]); on = b.on
    radio_slot(rx, ym, min(on(rx + a * .1, ym + e * .036)[2] for a in (-1, 0, 1) for e in (-1, 0, 1)) - .001, bezel=M('metal', CHROME))
    b.tray(-.625, ym - .004, .330, .092, .15, M('matte', '#2b2320'), M('cloth', '#5d4030')); b.frame(-.625, ym - .004, .334, .096, M('plastic', CREAM), r=.014, t=.008, up=.006); sweep([on(x, ym - .030, .004) for x in span(-.788, -.462, 5)], [(-.004, -.012), (.003, -.012), (.006, 0), (.003, .012), (-.004, .012)], CR, out=(0, 0, -1), sharp=60)      # an open shelf with a bright rail
    p = on(-.66, ym); pad((.115, .030, .080), (p[0], ym - .034, p[2] + .070), M('plastic', '#d9cba0'), (0, 14, 0), r=.2); box((.006, .070, .10), (-.545, ym - .0165, p[2] + .070), M('matte', '#7d2f24'), (0, 8, 0), r=.002); box((.012, .062, .10), (-.530, ym - .0205, p[2] + .072), M('matte', '#d8cba6'), (0, 8, 0), r=.002)      # sandwiches in a tin, a road map
    for y in (yd - .066, yd - .1925): b.seam(y, HALF(.0035, .003), CR, .0005)
    f = b.fT; sweep([v3(f(x, 6.3)) + v3([0, 0, -.0006]) for x in b.XS[1:-1]], HALF(.0014, .0012), M('plastic', '#c8b083'), out=(0, 0, -1))
    for i in range(-7, 8): x = i * .056 + .0; slit(v3(f(x, 1.45)), (0, 1, 0), .040, .011)                    # air for the windscreen
    x0, a, yl = b.dial
    for x, mark in ((x0 - a - .055, '#a8322a'), (x0 + a + .055, None)): b.knob(x, ym + .018, CREAM, mark=mark); b.knob(x, ym - .034, '#8f3a2a' if mark else CREAM)
    for i, c in enumerate(('#c8402a', '#d99a2a')): b.lamp(-.365, ym + .020 - i * .040, c)
    # a bar to hold on to, on three feet
    zb = min(b.fL(x, 1.0)[2] for x in (-.4, -.8)) - .040; tube([v3([-.40, yd - .034, zb + .046]), v3([-.405, yd - .036, zb + .008]), v3([-.43, yd - .036, zb]), v3([-.60, yd - .036, zb - .003]), v3([-.77, yd - .036, zb]), v3([-.795, yd - .036, zb + .008]), v3([-.80, yd - .034, zb + .046])], .0085, CR, seg=8, res=2); [lathe([(.016, .0), (.015, .005), (.009, .007)], (x, yd - .034, b.fL(x, 1.)[2] + .002), CR, '-z', seg=12) for x in (-.40, -.80)]
    C_.binnacle(s, '#3b302a', chrome=True, kind='plastic'); hood_back(s, '#15110f')
    # the heater under it, right of the stick: a round tin drum with flaps, two hoses to the front wall
    hx, hy_, hz = -.36, .742, zc - .115; BK = M('matte', '#2a2522'); lathe([(.001, -.092), (.066, -.090), (.086, -.080), (.094, -.060), (.094, .078)], (hx, hy_, hz), BK, 'z', seg=20, smooth_=50); lathe([(.0935, -.054), (.098, -.047), (.0935, -.040)], (hx, hy_, hz), CR, 'z', seg=20); lathe([(.026, -.106), (.028, -.096), (.026, -.088)], (hx, hy_, hz), CR, 'z', seg=12); lathe([(.001, -.1045), (.024, -.103), (.026, -.098)], (hx, hy_, hz), M('plastic', '#8f3a2a'), 'z', seg=16)
    for i in range(8): a_ = i / 8 * TAU + .2; box((.034, .008, .004), (hx + .054 * cos(a_), hy_ + .054 * sin(a_), hz - .0915), CR, (0, 0, math.degrees(a_) + 90), r=.001)
    for k in (1, -1): tube([(hx + k * .045, hy_ + .055, hz + .06), (hx + k * .05, hy_ + .080, hz + .10), (hx + k * .055, hy_ + .085, zc + .034)], .013, M('rubber', '#2a2624'), seg=8, res=3)
    box((.05, .13, .012), (hx, hy_ + .11, hz + .03), BK, r=.003)
    # behind the seats: a stuffed panel, a rolled blanket in two straps, a hook with a cap's worth of room
    n = 13; sheet(lambda u, v: [(1 - 2 * u) * .775, lerp(.62, 1.075, v), back + .016 + .012 * abs(sin(u * n * PI)) ** .6 * (1 - abs(2 * v - 1) ** 8)], sorted({0, 1, *[clamp((i + q) / n) for i in range(n + 1) for q in (0, .22, .78)]}), [0, .06, .94, 1], (0, 0, 1), M('leather', '#7a4a34'), r=.004, deep=.010); [sweep([(x, y, back + .024) for x in (-.785, 0, .785)], round_rect(.010, .016, .003, 1), M('plastic', '#d2bd8e'), out=(0, 0, 1)) for y in (.617, 1.080)]
    rx_, ry_, rz_ = 0, 1.1365, back + .070; lathe([(.001, -.335), (.026, -.340), (.049, -.334), (.057, -.318), (.058, -.16), (.0545, -.150), (.058, -.14), (.058, .14), (.0545, .150), (.058, .16), (.057, .318), (.049, .334), (.026, .340), (.001, .335)], (rx_, ry_, rz_), M('plaid', '#a8503a'), 'x', seg=18, smooth_=60)
    for x in (-.15, .15): ring(.0580, .0055, (x, ry_, rz_), M('leather', '#4a2f20'), 'x', seg=18, n=5); box((.020, .026, .007), (x, ry_ + .012, rz_ + .0610), CR, r=.002)
    sheet(lambda u, v: [(1 - 2 * u) * .78, 1.066 + .016 * smooth(.86, 1, v), lerp(back + .010, back + .140, v)], [0, .02, .5, .98, 1], [0, .5, .86, .93, 1], (0, 1, 0), M('part', '#5a4a3c'), r=.003, deep=.010, back=M('part', '#4b3d32'))      # the shelf it lies on
    with half():
        box((.030, .10, .12), (.55, 1.012, back + .068), M('part', '#5a4a3c'), (0, 0, 0), r=.004)
        [box((.022, .055, .024), (s.up(z_, s.yg - .05) - .012, s.yg - .040, z_), M('plastic', shade(s.trim2, .8)), r=.004) for z_ in (s.zw - .28, s.zw - .44)]      # feet of the strap over the door
        x = s.up(s.zd, 1.60) - .10; tube([(x, 1.655, back + .040), (x, 1.655, back + .085), (x, 1.635, back + .098), (x, 1.62, back + .082)], .0045, CR, seg=6, res=3); lathe([(.016, 0), (.014, .005), (.006, .006)], (x, 1.655, back + .036), CR, 'z', seg=12)


def seats_(s):
    """one bench in two halves: tan pleats under an arched seam, ox-blood all round it, cream piping, on a steel box with a door for tools"""
    x0, y0, z0 = s.S['seatL']['at']; B = y0 - .425; OX, TAN = M('leather', '#6a2b1f'), M('leather', '#a87646'); WE = M('plastic', '#d8c69a'); CR = M('metal', CHROME); ST = M('metal', STEEL); BX = M('part', '#46392f'); W = .765
    with at('seatL'):
        a = Pillow(tilt((x0, B + .262, z0 - .108), 12), W, .53, [(0, .040), (.12, .066), (.27, .052), (.42, .046), (.53, .036)], OX, r=.105, r0=.03, roll=.034, bulge=.014, base=-.045, zones=[(-1, -.76, OX), (-.76, .76, TAN), (.76, 1, OX)], seams=[(lambda q: .375 + .045 * (1 - q * q), .010, .0065)], pleats=(8, .76, lambda q: .05, lambda q: .375 + .045 * (1 - q * q), .011), welt=WE, backm=M('leather', '#4c2219'), rows=9)
        c = Pillow(lie((x0, B + .222, z0 - .150), 4.5), W, .425, [(0, .038), (.10, .046), (.28, .060), (.36, .058), (.425, .034)], OX, r=.055, r0=.03, roll=.030, front=.052, bulge=.016, base=-.068, zones=[(-1, -.76, OX), (-.76, .76, TAN), (.76, 1, OX)], seams=[(lambda q: .325 + .012 * (1 - q * q), .010, .0065)], pleats=(8, .76, lambda q: .02, lambda q: .325 + .012 * (1 - q * q), .011), welt=WE, rows=8, welt2=False)
        for p, h0 in ((a, lambda q: .375 + .045 * (1 - q * q)), (c, lambda q: .325 + .012 * (1 - q * q))): _tube([v3(p.P(q, h0(q))) + v3(p.put(0, 0, .0035)) - v3(p.put(0, 0, 0)) for q in span(-.95, .95, 10)], .0042, WE, seg=4, res=1, smooth_=False)      # the arched line is piped as well
        # the back of the back: a sewn pocket for maps with two buttoned flaps
        P = lambda x, h, o: a.put(x, h, -.045 - o); sheet(lambda u, v: P((u - .5) * .50, lerp(.10, .33, v), .003 + .012 * sin(clamp(v * 1.1) * PI / 2) * (1 - abs(2 * u - 1) ** 6)), 6, 4, (0, 0, -1), M('leather', '#5a291d'), r=.004, deep=.008); [strap([P(x, .36, .001), P(x, .345, .012), P(x, .30, .0165), P(x, .26, .0160)], .030, .004, M('leather', '#3d2015'), (0, 0, -1)) for x in (-.15, .15)]; [dot(P(x, .275, .0185), (0, 0, -1), .007, CR, .5, 8) for x in (-.15, .15)]
        # hinges at both sides, pan, box with a door, runners, the lever with a red knob
        for k in (1, -1): x = x0 + k * (W / 2 + .0025); sweep([v3([x, *c.put(0, .03, -.030)[1:]]), v3([x, *c.put(0, .05, .010)[1:]]), v3([x, *a.put(0, .060, .004)[1:]]), v3([x, *a.put(0, .120, .002)[1:]])], [(-.002, -.014), (.004, -.012), (.004, .012), (-.002, .014)], CR, out=(k, 0, 0), sharp=30); [nut((x + k * .003, *p[1:]), (k, 0, 0), .008, ST, .6) for p in (c.put(0, .045, -.010), a.put(0, .105, .003))]
        box((W * .94, .022, .39), c.put(0, .215, -.078), M('part', '#2b2725'), (-4.5, 0, 0), r=.006); y1 = B + .152; box((.49, .128, .33), (x0, B + .078, z0 + .045), BX, r=.008, seg=2); [box((.030, .022, .42), (x0 + k * .215, B + .0085, z0 + .03), ST, r=.003) for k in (1, -1)]; [box((.046, .020, .046), (x0 + k * .215, B + .004, z0 + z), M('part', IRON), r=.004) for k in (1, -1) for z in (-.15, .21)]
        zf = z0 + .2105; sheet(lambda u, v: [x0 + (u - .5) * .36, lerp(B + .036, B + .122, v), zf + .004 + .003 * (1 - (2 * u - 1) ** 6) * (1 - (2 * v - 1) ** 4)], [0, .04, .5, .96, 1], [0, .12, .5, .88, 1], (0, 0, 1), M('part', '#57483b'), r=.004, deep=.006); cyl(.013, .012, (x0, B + .100, zf + .010), CR, 'z', seg=14); box((.004, .016, .006), (x0, B + .100, zf + .018), CR, r=.001); [box((.040, .014, .010), (x0 + k * .12, B + .036, zf + .006), CR, r=.003) for k in (1, -1)]
        for k in (1, -1): [slit((x0 + k * .2455, B + .05 + i * .022, z0 + .06), (k, 0, 0), .16, .008, ax=(0, 0, 1)) for i in range(4)]
        tube([(x0 + .10, B + .136, z0 + .19), (x0 + .10, B + .140, z0 + .245), (x0 + .16, B + .142, z0 + .262)], .0050, ST, seg=6, res=2); ball(.012, (x0 + .170, B + .142, z0 + .264), M('plastic', '#8f2a20'), seg=8)
        for k in (1, -1): sweep([(x0 + k * (W / 2 + .001), *c.put(0, h, -.040)[1:]) for h in span(.045, .385, 4)], HALF(.006, .004), CR, out=(k, 0, 0))
        # a belt for the lap, laid over the cushion
        BE = M('cloth', '#2f2b28'); pts = [v3(c.P(-.60, h)) + v3([0, .0035, 0]) for h in (.035, .10, .17, .235)]; pts[0] = pts[0] + v3([0, .004, -.012]); strap(pts, .044, .003, BE, (0, 1, 0)); p = v3(c.P(-.60, .258)); box((.052, .009, .050), p + v3([0, .0065, 0]), CR, (-4, 0, 0), r=.003); box((.030, .004, .018), p + v3([0, .0120, .004]), M('plastic', '#8f2a20'), (-4, 0, 0), r=.001)


def card_(s, inn):
    """the lining of the doors: painted tin above, ox-blood hide with a fluted tan field, a sprung pocket, black rubber where the boots knock"""
    d = s.doors['L'][0]; a, e = d['z0'] + .040, d['z1'] - .040; OX, TAN = M('leather', '#6a2b1f'), M('leather', '#a87646'); CR = M('metal', CHROME); RB = M('rubber', '#282421'); s.quiet = True; zA = lambda u: lerp(a, e, u)
    with at('doorL'):
        yt = s.belt - .066; sheet(lambda u, v: [inn(zA(u), y := lerp(.632, yt, v), .056 + .004 * (1 - (2 * u - 1) ** 8)), y, zA(u)], [0, .03, .25, .5, .75, .97, 1], [0, .06, .3, .5, .8, .94, 1], (-1, 0, 0), OX, r=.005, deep=.010)
        n = 13; ya, yb = .660, .858; sheet(lambda u, v: [inn(z := lerp(a + .035, e - .035, u), y := lerp(ya, yb + .018 * sin(u * PI), v), .0635 + .010 * abs(sin(u * n * PI)) ** .6 * (1 - (2 * v - 1) ** 10)), y, z], sorted({0, 1, *[clamp((i + q) / n) for i in range(n) for q in (0, .22, .78)]}), [0, .08, .92, 1], (-1, 0, 0), TAN, r=.003, deep=.006)
        z_ = lambda u: lerp(a + .030, e - .030, u); top = [(z_(u), yb + .006 + .018 * sin(u * PI)) for u in span(0, 1, 9)]; loop = top + [(e - .030, ya - .006), (a + .030, ya - .006)]; sweep([(inn(z, y, .0688), y, z) for z, y in loop], HALF(.0035, .003), CR, out=(-1, 0, 0), closed=True)
        # the black foot of the door, ribbed, with a bright bead over it
        yl = s.sill + .030; ry = sorted({0, 1, *[(i + q) / 6 for i in range(6) for q in (.08, .5, .92)]}); sheet(lambda u, v: [inn(zA(u), y := lerp(yl, .612, v), .0545 + .005 * (abs((v * 6) % 1 - .5) < .3)), y, zA(u)], [0, .02, .5, .98, 1], ry, (-1, 0, 0), RB, r=.003, deep=.006); sweep([(inn(z, .621, .058), .621, z) for z in span(a, e, 4)], HALF(.0045, .0035), CR, out=(-1, 0, 0))
        g = lambda u: 1 - (2 * u - 1) ** 6; sheet(lambda u, v: [inn(z := lerp(.40, .79, u), y := lerp(.425, .600 - .012 * sin(u * PI), v), .058 + (.012 + .026 * v ** .7 + .0025 * sin(u * 30) * smooth(.75, 1, v)) * g(u)), y, z], 12, [0, .2, .5, .8, .93, 1], (-1, 0, 0), M('leather', '#542419'), r=.004, deep=.010); skin(lambda u, v: [inn(z := lerp(.41, .78, u), .582, .058 + .030 * v * g(u)), .580, z], 6, 1, (0, 1, 0), M('matte', '#130f0d')); box((.010, .115, .16), (inn(.60, .575, .070), .575, .60), M('matte', '#cdbf97'), (0, 0, -4), r=.002)      # a map looks out of it
        # the armrest on two bright feet
        zc_, y = .285, .895; xi = inn(zc_, y, .062); pad((.062, .046, .300), (xi - .030, y, zc_), OX, r=.42, n=3, puff=.004); [cyl(.010, .050, (xi - .010, y - .030, zc_ + q), CR, rot=(0, 0, 60), seg=10) for q in (-.10, .10)]; sweep([(xi - .0650, y - .002, zc_ + q) for q in span(-.115, .115, 4)], HALF(.0035, .003), CR, out=(-1, 0, 0))
        for z, y in ((a + .012, yt - .014), (e - .012, yt - .014), (a + .012, .645), (e - .012, .645), ((a + e) / 2, .645)): dot((inn(z, y, .0605), y, z), (-1, 0, 0), .0055, CR, .5, 8)
        sx = inn(.045, .475, .062); lathe([(.066, -.006), (.066, .004), (.060, .008), (.054, .004)], (sx, .475, .045), CR, rot=(0, 0, 90), seg=20); lathe([(.056, .003), (.040, .007), (.001, .008)], (sx, .475, .045), M('cloth', '#3a2c22'), rot=(0, 0, 90), seg=18); [box((.004, .100 if not i else .092, .003), (sx - .0085, .475, .045 + i * .016), CR, r=.001) for i in (-2, -1, 0, 1, 2)]
    pull(s, 'doorL', inn(-.045, 1.000, .060), 1.000, -.045, CR); s.quiet = False; winder_plate(s, 'doorL', inn, .0605, CR)


def under_(s, back):
    """all that is low down: ribbed rubber, coir mats bound in hide, a quilted front wall, side pieces, footrest, wires, the pull for the handbrake"""
    fl, zc = s.floor, s.zc; zf = zc + .045; CR = M('metal', CHROME); ST = M('metal', STEEL); IR = M('part', IRON); w = lambda z, y: s.hw(z, y) - .035; s.quiet = True
    for k in (1, -1):
        us = sorted({0, 1, *[clamp((i + q) / 7) for i in range(7) for q in (.20, .28, .72, .80)]}); sheet(lambda u, v: [k * lerp(.175, w(.3, fl) - .058, u), fl + .010 + .005 * (abs((u * 7) % 1 - .5) < .24), lerp(back + .03, zf - .205, v)], us, [0, 1], (0, 1, 0), M('rubber', '#2b2724'), r=.002, deep=.003)
        a, b = k * .245, k * .725; z0, z1 = .425, zf - .215; sheet(lambda u, v: [lerp(a, b, u), fl + .021 + .003 * (1 - (2 * u - 1) ** 10) * (1 - (2 * v - 1) ** 10), lerp(z0, z1, v)], [0, .02, .5, .98, 1], [0, .03, .5, .97, 1], (0, 1, 0), M('carpet', '#8a6238'), r=.004, deep=.008); sweep([((a + b) / 2 + p, fl + .0205, (z0 + z1) / 2 + q) for p, q in round_rect(abs(b - a) + .006, z1 - z0 + .006, .030, 3)], [(-.010, -.010), (.002, -.010), (.005, -.004), (.005, .004), (.002, .010), (-.010, .010)], M('leather', '#5a2a1c'), out=(0, 1, 0), closed=True)
    sheet(lambda u, v: [.42 + (u - .5) * .24, fl + .0275 + .003 * (abs((v * 6) % 1 - .5) < .25), lerp(.55, .69, v)], [0, .05, .95, 1], sorted({0, 1, *[(i + q) / 6 for i in range(6) for q in (.2, .3, .7, .8)]}), (0, 1, 0), M('rubber', '#191715'), r=.003, deep=.007)      # where the heels stand
    # the front wall, quilted; its lower end is held by a strip
    quilt(lambda u, v: [(1 - 2 * u) * (w(zf, .8) - .030), lerp(.640, 1.02, v), zf - .020], 26, 8, (0, 0, -1), M('leather', '#5b4636'), (6, 2, 'x'), .012, n=1); box((1.62, .016, .006), (0, .634, zf - .024), ST, r=.002); [dot((x, .634, zf - .027), (0, 0, -1), .005, CR) for x in span(-.75, .75, 8)]
    skin(lambda u, v: [(1 - 2 * u) * .84, s.belt - .232, lerp(zc - .09, zf - .012, v)], 1, 1, (0, -1, 0), M('matte', '#1c1815'))
    with half():
        x = lambda y: s.hw(zc - .02, y) - .046; sheet(lambda u, v: [x(lerp(fl + .02, .985, v)) - .006 * sin(v * PI), lerp(fl + .02, .985, v), lerp(zc - .095, zf - .012, u)], 2, [0, .03, .5, .97, 1], (-1, 0, 0), M('leather', '#6a2b1f'), r=.004, deep=.010); [dot((x(y) - .006 * sin((y - fl - .02) / (.965 - fl) * PI) + .0002, y, zc - .078), (-1, 0, 0), .006, CR, .5, 8) for y in (.45, .70, .95)]
        xs = s.hw(.3, s.sill) - .028; sheet(lambda u, v: [s.hw(lerp(-.16, .81, v), s.sill) - .010 - .068 * u, s.sill + .046 + .002 * (abs(u - .5) < .28), lerp(-.16, .81, v)], [0, .2, .24, .76, .80, 1], 4, (0, 1, 0), ST, r=.002, deep=.012); [dot((xs - .02, s.sill + .0485, z), (0, 1, 0), .005, CR, .4) for z in (-.13, .325, .78)]
    # a rest for the left foot; a box of fuses with a tin lid; the wires; two cables in their sleeves
    t = lambda q: (fl + .045 + q * .135, zf - .161 + q * .1057); sheet(lambda u, v: [lerp(.655, .765, u), t(v)[0] + .010 + .004 * (abs((v * 5) % 1 - .5) < .25), t(v)[1] - .012], [0, .06, .94, 1], sorted({0, 1, *[(i + q) / 5 for i in range(5) for q in (.2, .3, .7, .8)]}), (0, 1, -1), M('rubber', '#22201d'), r=.003, deep=.020)
    box((.13, .085, .030), (.175, .800, zf - .045), M('part', '#6a5a48'), r=.005, seg=2); box((.10, .006, .004), (.175, .815, zf - .0615), M('matte', '#d8cba6'), r=.001); [cyl(.007, .006, (.175 + q, .775, zf - .062), CR, 'z', seg=10) for q in (-.045, .045)]
    loom([(.74, .905, zf - .040), (.40, .893, zf - .042), (.18, .892, zf - .040), (-.20, .899, zf - .042), (-.74, .908, zf - .040)], n=0); loom([(.175, .890, zf - .044), (.178, .865, zf - .046), (.175, .842, zf - .044)], n=2, clips=[1])
    [tube([(x0, .905, zf - .10), (x0 + .02, .86, zf - .07), (x0 + .03, .78, zf - .040), (x0 + .03, .70, zf - .034)], .0065, M('rubber', '#1d1b19'), seg=6, res=2) for x0 in (.30, .34)]
    p, q = v3([.165, s.belt - .262, zc - .05]), v3([.165, s.belt - .278, zc - .275]); box((.040, .050, .016), (.165, s.belt - .245, zc - .215), IR, r=.004); rod(p, q, .0085, ST, 8); cyl(.0145, .050, p * .28 + q * .72, M('plastic', '#211d1a'), rot=(90 + 4, 0, 0), seg=12); tube([q + v3([-.050, -.002, .004]), q + v3([-.044, -.010, -.014]), q + v3([0, -.008, -.020]), q + v3([.044, -.010, -.014]), q + v3([.050, -.002, .004])], .0085, M('plastic', '#8f2a20'), seg=8, res=2); [rod(q + v3([k * .046, -.006, -.006]), q + v3([0, .001, .010]), .006, ST, 6) for k in (1, -1)]
    s.quiet = False


if __name__ == '__main__': run()
