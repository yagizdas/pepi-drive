import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *
import car as C_


# ---- helpers of this file
_tube = C_.tube
def tube(pts, rad, mat, seg=8, res=5, closed=False, smooth_=True, radii=None):
    """like the one of the library, but a bend gets three pieces instead of five (two in thin wire)"""
    if smooth_ and res > 1 and 2 < len(pts) < 9 and not closed:
        P = [v3(p) for p in pts]; n = len(P); R = radii or [1] * n; T_ = [unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) for i in range(n)]; k = 2 if rad < .009 else 3; Q, W = [P[0]], [R[0]]
        for i in range(n - 1):
            l = float(np.linalg.norm(P[i + 1] - P[i]))
            for j in range(1, k + 1): t = j / k; a, b = t * t, t * t * t; Q.append((2 * b - 3 * a + 1) * P[i] + (b - 2 * a + t) * l * T_[i] + (3 * a - 2 * b) * P[i + 1] + (b - a) * l * T_[i + 1]); W.append(lerp(R[i], R[i + 1], t))
        return _tube(Q, rad, mat, seg=seg, res=1, smooth_=False, radii=W)
    return _tube(pts, rad, mat, seg=seg, res=res, closed=closed, smooth_=smooth_, radii=radii)
C_.tube = tube


def corner_in(x, y, w, h, r):
    """a point of the edge of a box pulled onto the same box with round corners"""
    ax, ay = w / 2 - r, h / 2 - r; ex, ey = abs(x) - ax, abs(y) - ay
    if ex <= 0 or ey <= 0: return x, y
    l = math.hypot(ex, ey) or 1; return math.copysign(ax + ex / l * r, x), math.copysign(ay + ey / l * r, y)


def holed(s, holes, mat, deep=.016):
    """the front panel with real openings. holes: [(x, y, w, h, r, steps across, steps up), ...]   gives back their edges: [(points, normals), ...]"""
    low, ze = s.k['low'], s.zf; f = lambda u, v: s.nose(u * 2 - 1, v); U = [(q + 1) / 2 for q in (-1, -.995, -.975, -.93, -.84, -.68, -.45, -.2, 0, .2, .45, .68, .84, .93, .975, .995, 1)]; V = [0, .03, *[round(b, 3) for a, b in s.k['nose']][1:-1], .97, 1]; m = .016; hu, hv = [], []
    uv = lambda x, y: ((clamp(x / s.hw(ze, min(y, s.ys(ze))), -1, 1) + 1) / 2, (y - low) / (s.top(x, ze) - low)); R = []
    for x, y, w, h, r, nx, ny in holes:
        a, b = uv(x - w / 2 - m, y)[0], uv(x + w / 2 + m, y)[0]; c, d = max(.012, max(uv(x + e * w / 2, y - h / 2 - m)[1] for e in (-1, 1)) - .004), min(.985, min(uv(x + e * w / 2, y + h / 2 + m)[1] for e in (-1, 0, 1)) + .012); R.append((a, b, c, d)); hu += span(a, b, nx); hv += span(c, d, ny)
    def mix(base, own):
        own = sorted(own); l = [own[0]]
        for q in own[1:]:
            if q - l[-1] > 1e-5: l.append(q)
        return sorted(l + [q for q in base if min(abs(q - o) for o in l) > .011])
    us, vs = mix(U, hu), mix(V, hv); nu, nv = len(us), len(vs); sheet(f, us, vs, (0, .3, 1), mat, back=M('matte', PRIMER), deep=deep); A = C_._bin('paint', C_.BYK[mat['k']][3]); B = C_._bin('matte', None); near = lambda l, q: min(range(len(l)), key=lambda i: abs(l[i] - q)); drop = set(); out = []; parts = []
    def pn(u, v, e=1e-3): du = v3(f(u + e, v)) - v3(f(u - e, v)); dv = v3(f(u, v + e)) - v3(f(u, v - e)); n = unit(np.cross(du, dv)); return v3(f(u, v)), n if n[2] > 0 else -n
    for (x, y, w, h, r, nx, ny), (a, b, c, d) in zip(holes, R):
        i0, i1, j0, j1 = near(us, a), near(us, b), near(vs, c), near(vs, d); drop |= {(j, i) for j in range(j0, j1) for i in range(i0, i1)}
        loop = [(j0, i) for i in range(i0, i1)] + [(j, i1) for j in range(j0, j1)] + [(j1, i) for i in range(i1, i0, -1)] + [(j, i0) for j in range(j1, j0, -1)]; O = [(us[i], vs[j]) for j, i in loop]
        W = [corner_in(((i - i0) / (i1 - i0) - .5) * w, ((j - j0) / (j1 - j0) - .5) * h, w, h, r) for j, i in loop]; Q = [uv(x + p, y + q) for p, q in W]; n = len(loop); rows = [[(lerp(o[0], q[0], t), lerp(o[1], q[1], t)) for o, q in zip(O, Q)] for t in (0, .5, 1)]; PN = [pn(*p) for l in rows for p in l]; I = []
        for k in range(2):
            for e in range(n): p, q = k * n + e, k * n + (e + 1) % n; I += [p, q, q + n, p, q + n, p + n]
        parts.append(([p for p, _ in PN], [q for _, q in PN], [p for l in rows for p in l], I)); out.append(([p for p, _ in PN[2 * n:]], [q for _, q in PN[2 * n:]]))
    keep = [t for k in range(2 * (nu - 1) * (nv - 1)) for t in [k] if (k // 2 // (nu - 1), k // 2 % (nu - 1)) not in drop]; full = 2 * (nu - 1) * (nv - 1)
    for L, back in ((A, False), (B, True)):
        P, N, C, T, I = L[-1]; I = np.concatenate([I[keep], I[full:]]); T = T if T is not None else np.zeros((len(P), 2))
        for p, q, t, i in parts:
            p, q, i = np.array(p), np.array(q), np.array(i).reshape(-1, 3); g_ = np.cross(p[i[0][1]] - p[i[0][0]], p[i[0][2]] - p[i[0][0]]); i = i if (g_.dot(q[i[0][0]]) > 0) != back else i[:, ::-1]
            if back: p = p - q * (deep - .001); q = -q
            I = np.concatenate([I, i + len(P)]); P = np.concatenate([P, p]); N = np.concatenate([N, q]); C = np.concatenate([C, np.tile(C[0], (len(p), 1))]); T = np.concatenate([T, np.array(t)])
        L[-1] = (P, N, C, T if not back else None, I)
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


def black_arch(s, a, mat, out_=.055, back=.03, low=None, n=24):
    """a bolted-on wheel arch, thick and round. In the section the first number points out of the car, the second towards the hub"""
    az, ay, r = a; t0 = math.asin(clamp(((low or s.sill) - ay) / r, -1, 1)); T = span(t0, PI - t0, n); sweep([(s.hw(az + cos(t) * r, min(s.belt, ay + sin(t) * r)), ay + sin(t) * r, az + cos(t) * r) for t in T], [(-.02, .010), (out_ - .012, .010), (out_, .002), (out_, -.012), (out_ - .008, -.024), (.012, -.052), (-.006, -.058), (-.02, -.058)], mat, out=(1, 0, 0), sharp=50)
    for t in span(t0 + .12, PI - t0 - .12, 7): y, z = ay + sin(t) * (r + .040), az + cos(t) * (r + .040); cyl(.010, .012, (s.hw(z, min(y, s.belt)) + .022, y, z), M('metal', '#7b7a74'), rot=(0, 0, -90), seg=6, r=.001)


@car
def drover():
    """a lorry that a field tractor would be afraid of: a tall ribbed cab, three broad bars in a black mouth, a winch, black arches over six wheels and a long steel bed"""
    s = Form('drover', corner=.10, round=.6, more=lambda z, y: -.06 * (1 - math.sqrt(max(0, 1 - clamp(1 - (z - .37) / .10) ** 2))), flare=0, roll=2.7, swage=[(1.60, .014, .10)], gutter=.112, roofP=4.2, roofE=.74, bowR=0, roofR=.006, bowF=.05)
    c = s.c; H = s.H; b = c['bed']; y0, z0, z1, w = b['y'], b['z0'], b['z1'], b['w'] / 2; top = y0 + b['wall']; dF = s.doors['L'][0]; BLK = '#26292b'; K = M('plastic', BLK); KP = M('part', '#2b2d2e'); FR = M('part', '#4d443d'); ST = M('metal', '#8f8d85'); AMB = M('plastic', '#d8792a'); OCH = '#86683a'; on0 = Form.on
    s.on = lambda e, x, y: [x, y, z0 - .022] if e == 'tail' else on0(s, e, x, y)
    ends(s, nose=False); roofpanel(s, liner='#8a8d88'); cant(s, '#8a8d88'); wipers(s, col='#2b2d2e', len_=.5); screen(s, 'windscreen', chrome=False, seal=.018); cabin(s, back=.405, carpet='#2f3233', shelf=False); backwall(s, 2.205, 1.42, .55, .09, .66, M('plastic', '#7b7e79'))
    sc, sr = s.clear, s.zr; s.clear, s.zr = .75, z0; rg = C_.ring; C_.ring = lambda *a, **k: None; underside(s); C_.ring = rg; s.clear, s.zr = sc, sr      # no coils: it has leaves
    # the nose: a black mouth, three broad bars, the horns above
    lx, ly, lz = s.S['lampL']['at']; mx, my, mw, mh = 0, 1.215, 1.20, .40; E = holed(s, [(mx, my, mw, mh, .055, 10, 5)], M('paint', '#ffffff', 'nose')); well(E[0], .075, M('matte', '#17191a'), M('matte', '#0b0c0c')); lip(E[0], [(-.014, -.006), (.012, -.014), (.030, -.008), (.034, .004), (.030, .026), (.022, .034), (-.014, .036)], K)
    nx = lambda x, y, o=0.: v3(on0(s, 'nose', x, y)) + v3([0, 0, o])
    for i in (-1, 0, 1):
        y = my + i * .122; sweep([nx(x, y, .010) for x in span(-.592, .592, 10)], [(-.030, -.048), (.006, -.048), (.018, -.040), (.024, -.010), (.024, .010), (.018, .040), (.006, .048), (-.030, .048)], PAINT(), out=(0, 0, 1), sharp=40); sweep([nx(x, y, .0345) for x in span(-.56, .56, 8)], round_rect(.004, .014, .0018, 1), M('matte', '#1a1c1d'), out=(0, 0, 1))
    for x in (-.40, 0, .40): sweep([nx(x, my + q, -.026) for q in (-.2, 0, .2)], round_rect(.02, .022, .004, 1), KP, out=(0, 0, 1))
    p = nx(0, 1.478); lathe([(.001, .010), (.040, .010), (.046, .012), (.054, .008), (.056, -.004)], p, ST, 'z', seg=26); lathe([(.001, .0125), (.038, .0115)], p, M('matte', '#7e2f22'), 'z', seg=22)
    for k in (1, -1): tube([p + v3([0, -.012, .014]), p + v3([k * .013, -.004, .015]), p + v3([k * .025, .004, .015]), p + v3([k * .024, .020, .015])], .0042, ST, seg=6, res=3, radii=[1.3, 1.2, 1, .5])
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .82) * .95, lerp(.62, .812, v), s.zf + .012 - .05 * (1 - v)], 6, 2, (0, 0, 1), M('matte', '#232627'))
    with half():
        rw = [0, .04, .2, .42, .64, .85, 1]; flank(s, 'fenderL', dF['z1'], s.zf, rows=rw, step=.2); flank(s, 'quarterL', s.zr, dF['z0'], step=.04, rows=rw); arch(s, s.arches[0], lip=0); rocker(s, s.zr + .01, s.arches[0][0] - s.arches[0][2] + .03, PAINT(.9)); pillarA(s, w=.064, d=.074); black_arch(s, s.arches[0], K)
        zq = lambda y: max(s.zd, s.zR(y)); sheet(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) if y >= s.belt else s.hw(z, y), y, z])(lerp(zq(y), max(dF['z0'] - .004, s.zR(y) + .085), u)))(lerp(s.ft(.4) - .055, s.yg + .004, v)), [0, .08, .2, .35, .5, .75, 1], 4, (1, 0, -.4), PAINT(), r=.008, deep=.03, back=M('plastic', '#7b7e79'))
        jamb(s, dF['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        # lamp cups that stand clear of the sheet
        q = on0(s, 'nose', lx, ly); lathe([(.085, q[2] - lz - .05), (.118, -.055), (.124, -.010), (.124, .004), (.118, .010), (.111, .002), (.106, -.045), (.060, -.085), (.001, -.086)], (lx, ly, lz), K, 'z', seg=26, smooth_=50)
        # a grid in the wing that lets the heat out
        za, zb, ya, yb = 2.00, 2.56, 1.31, 1.455; X = lambda z, y, o=0.: [s.hw(z, y) + o, y, z]
        sheet(lambda u, v: X(lerp(za, zb, u), lerp(ya, yb, v), .005), 3, 1, (1, 0, 0), M('matte', '#111313'), r=.003, deep=.012); fr = [X((za + zb) / 2 + a, (ya + yb) / 2 + e, .004) for a, e in round_rect(zb - za + .012, yb - ya + .012, .025, 3)]; sweep(fr, [(-.01, -.008), (.005, -.008), (.010, 0), (.005, .008), (-.01, .008)], K, closed=True, sharp=60)
        for i in range(5): y = lerp(ya, yb, (i + .5) / 5); sweep([X(z, y, .008) for z in span(za + .012, zb - .012, 3)], [(-.006, -.008), (.010, -.010), (.012, -.006), (-.002, .010), (-.006, .010)], PAINT(), sharp=40)
        # steps up to the door: folded treads with holes, on flat irons
        for y, xa, xb in ((.592, 1.075, 1.215), (.335, 1.00, 1.205)):
            sheet(lambda u, v: [lerp(xa, xb, v), y, lerp(.86, 1.62, u)], 1, 1, (0, 1, 0), KP, r=.006, deep=.032)
            for i in range(9): box((xb - xa - .035, .009, .014), (lerp(xa, xb, .5), y + .003, .92 + i * .080), M('metal', '#6f6f69'), r=0)
        for z in (.90, 1.58): sweep([(1.02, .70, z), (1.05, .56, z), (1.075, .325, z)], round_rect(.012, .045, .003, 1), KP, out=(1, 0, 0)); sweep([(1.05, .572, z), (1.20, .572, z)], round_rect(.02, .035, .003, 1), KP, out=(0, 1, 0))
        tube([(s.up(.46, 1.86) + .0, 1.86, .455), (s.up(.46, 1.86) + .050, 1.885, .455), (s.up(.46, 2.1) + .052, 2.10, .455), (s.up(.46, 2.32) + .050, 2.315, .458), (s.up(.46, 2.34), 2.34, .458)], .013, K, seg=9, res=3)
    # ---- the chassis: two riveted channels from end to end
    with half():
        sweep([(.445, .80, z0 + .03), (.445, .80, .60), (.445, .80, 3.26)], [(.10, -.0), (.10, .055), (.088, .055), (.088, .012), (-.088, .012), (-.088, .055), (-.10, .055), (-.10, 0)], FR, out=(0, 1, 0), sharp=30)
        for i in range(8): z = -3.2 + i * .48; [lathe([(.014, 0), (.010, .008), (.001, .010)], (.445, .80 + e, z), FR, 'x', seg=6) for e in (-.055, .055)]
        sweep([(.445, y0 - .150, z0 + .02), (.445, y0 - .150, z1)], round_rect(.12, .07, .008, 1), FR, out=(0, 1, 0))
        for z in (-3.2, -2.2, -1.55, -.75, .05): box((.012, .30, .10), (.488, .96, z), KP, r=.004)
        for k, L in enumerate((.67, .56, .45, .33)): sweep([(.60, .63 + .022 * k + .07 * (1 - (t * L / .67) ** 2), -1.89 + t * L) for t in span(-1, 1, 8)], [(-.009, -.042), (.009, -.042), (.009, .042), (-.009, .042)], FR, out=(0, 1, 0))      # one pack of springs carries both rear axles
        cyl(.075, .16, (.58, .62, -1.89), KP, 'x', seg=16); lathe([(.001, .03), (.030, .03), (.055, .015), (.06, 0)], (.66, .62, -1.89), FR, 'x', seg=14)
        for k, L in enumerate((.50, .40, .30, .20)): sweep([(.62, .60 - .020 * k + .11 * (t * L / .5) ** 2, 2.5 + t * L) for t in span(-1, 1, 8)], [(-.008, -.038), (.008, -.038), (.008, .038), (-.008, .038)], FR, out=(0, 1, 0))
        for az, ay, r in s.arches[1:]: guard(az, ay, .650, .765, 1.155, 1.148, K, M('matte', '#1b1d1e'), a0=.05, a1=PI - .05, drop=.07, n=15); [rod((.46, 1.03, az + e), (.78, 1.09, az + e), .014, KP, 6) for e in (-.30, .30)]
        box((.36, .40, .012), (.955, .52, -3.235), M('rubber', '#232526'), (-3, 0, 0), r=.004); box((.37, .035, .018), (.955, .715, -3.222), KP, r=.003); box((.26, .030, .004), (.955, .60, -3.245), M('matte', '#c9c2a8'), (-3, 0, 0), r=.001); box((.012, .30, .04), (.80, .86, -3.21), KP, r=.003)
    for z in (-3.3, -1.89, -.45, .5): box((.90, .13, .08), (0, .80, z), FR, r=.008)
    for a, e in (((0, .86, 1.1), (0, .60, -1.12)), ((0, .60, -1.32), (0, .60, -2.46))): rod(a, e, .036, FR, 10); [ball(.055, q, KP, seg=8) for q in (a, e)]
    # the tank on the left, a chest for chains on the right
    TK = M('part', '#8b9290'); sweep([(.885, .945, z) for z in (-.395, -.375, .215, .235)], round_rect(.42, .42, .085, 4), TK, sharp=50)
    for z in (-.27, .11): sweep([(.885 + a, .945 + e, z) for a, e in round_rect(.434, .434, .09, 3)], round_rect(.007, .045, .002, 1), K, out=lambda i, p: (p[0] - .885, p[1] - .945, 0), closed=True); box((.03, .05, .06), (1.108, .77, z), ST, r=.004)
    for z in (-.08,): sweep([(.885 + a, .945 + e, z) for a, e in round_rect(.424, .424, .087, 3)], round_rect(.006, .018, .002, 1), TK, out=lambda i, p: (p[0] - .885, p[1] - .945, 0), closed=True)
    box((.42, .38, .60), (-.88, .955, -.08), KP, r=.012, seg=2); sheet(lambda u, v: [-1.094, lerp(.80, 1.115, v), lerp(-.355, .195, u)], 1, 1, (-1, 0, 0), M('plastic', '#33373a'), r=.008, deep=.010); fr = [(-1.0965, .9575 + e, -.08 + a) for a, e in round_rect(.44, .20, .03, 3)]; sweep(fr, [(-.004, -.010), (.004, -.004), (.004, .004), (-.004, .010)], M('plastic', '#33373a'), out=(-1, 0, 0), closed=True, sharp=60)
    for z in (-.23, .07): box((.012, .06, .045), (-1.100, 1.085, z), ST, r=.004); box((.014, .03, .06), (-1.098, .797, z), KP, r=.003)
    for k in (1, -1): box((.40, .05, .05), (k * .68, .725, -.25), KP, r=.005); box((.40, .05, .05), (k * .68, .725, .09), KP, r=.005)
    # breathes behind the cab, high above the dust
    ax, az = 1.0, .272; lathe([(.001, 1.42), (.036, 1.42), (.050, 1.44), (.052, 1.50), (.052, 1.86), (.040, 1.90), (.034, 1.92), (.034, 2.30), (.040, 2.31), (.060, 2.325), (.064, 2.34), (.064, 2.40), (.052, 2.425), (.001, 2.435)], (ax, 0, az), K, seg=18, smooth_=50); [ring(.0535, .004, (ax, y, az), ST, seg=18, n=4) for y in (1.55, 1.80)]; [ring(.0645, .004, (ax, y, az), M('matte', '#111313'), seg=16, n=3) for y in (2.355, 2.38)]
    # ---- the bed: a floor of pressed steel with ribs along it
    def dirty(base, k=1., s_=.45):
        def f(p, n_): i = rnd(int(p[2] * 3.1) + int((p[0] + 9) * 4.3) * 17, 1); q = clamp((i - .55) * 2) * s_; a = [int(base[j:j + 2], 16) for j in (1, 3, 5)]; r_ = (0x7a, 0x52, 0x38); return '#%02x%02x%02x' % tuple(int(clamp(lerp(x, y, q) * k, 0, 255)) for x, y in zip(a, r_))
        return f
    nr = 11; us = sorted({0, 1, *[clamp((i + q) / nr) for i in range(nr) for q in (.10, .18, .82, .90)]}); ribs = lambda u: (lambda q: smooth(.10, .18, q) * (1 - smooth(.82, .90, q)))((u * nr) % 1)
    skin(lambda u, v: [(1 - 2 * u) * w, y0 - .011 + .013 * ribs(u), lerp(z0, z1, v)], us, 9, (0, 1, 0), M('part', dirty('#777b77'))); skin(lambda u, v: [(1 - 2 * u) * w, y0 - .036, lerp(z0, z1, v)], 1, 1, (0, -1, 0), FR); box((2 * w, .035, .012), (0, y0 - .020, z0 + .004), KP, r=.002)
    for z in (z0 + .06, -1.89, -.50, z1 - .07): box((2 * w + .02, .095, .065), (0, y0 - .085, z), FR, r=.006)
    for z in (-2.9, -2.4, -1.4, -.95): box((1.42, .095, .065), (0, y0 - .085, z), FR, r=.006)
    with half():
        gr = lambda v: sum(math.exp(-((v - q) / .030) ** 4) for q in (.26, .50, .74)); sheet(lambda u, v: [w + .034 - .016 * gr(v), lerp(y0 - .03, top, v), lerp(z1, z0, u)], [0, .005, .12, .25, .375, .5, .625, .75, .88, .995, 1], sorted({0, .03, .1, .97, 1, *[q + e for q in (.26, .50, .74) for e in (-.045, -.032, -.018, .018, .032, .045)]}), (1, 0, 0), M('paint', '#ffffff', 'bedL'), deep=.022, back=M('matte', OCH))
        sweep([(w + .040, y0 - .062, z0 + .01), (w + .040, y0 - .062, z1 + .01)], [(-.034, .02), (-.034, -.020), (-.026, -.026), (.026, -.026), (.034, -.020), (.034, .02)], K, out=(0, 1, 0), sharp=50)
        for i in range(5):
            z = lerp(z0 + .08, z1 - .06, i / 4); sweep([(w + .036, y0 - .10, z), (w + .036, top + .010, z)], [(-.006, -.038), (.030, -.030), (.036, -.024), (.036, .024), (.030, .030), (-.006, .038)], K, out=(1, 0, 0), sharp=40); [lathe([(.012, 0), (.011, .004), (.006, .007), (.001, .008)], (w + .071, y, z), ST, 'x', seg=6) for y in (y0 + .06, y0 + .40)]
            if i < 4: zz = z + .43; box((.012, .05, .075), (w + .072, y0 - .062, zz), KP, r=.003); tube([(w + .078, y0 - .055, zz - .022), (w + .094, y0 - .060, zz - .030), (w + .092, y0 - .115, zz - .022), (w + .090, y0 - .126, zz), (w + .092, y0 - .115, zz + .022), (w + .094, y0 - .060, zz + .030), (w + .078, y0 - .055, zz + .022)], .0065, ST, seg=5, res=1, smooth_=False)      # rings for ropes
        tube([(w + .020, top + .010, z0 + .015), (w + .020, top + .010, z1 + .02)], .023, K, seg=10, res=1, smooth_=False)
        for z in (-2.0, -.55, -3.30): box((.010, .040, .085), (w + .076, y0 - .062, z - .02), KP, r=.003); box((.016, .028, .070), (w + .083, y0 - .062, z - .02), AMB, r=.004)
        box((.055, .46, .05), (w - .012 + .02, y0 + .24, z0 + .022), KP, r=.005)
    # the wall at its front, and the cage that keeps the load out of the rear window
    yh = top + .04; sheet(lambda u, v: [(1 - 2 * u) * (w + .03), lerp(y0 - .03, yh, v), z1 + .034 - .014 * gr(v)], [0, .01, .25, .5, .75, .99, 1], sorted({0, .03, .97, 1, *[q + e for q in (.26, .50, .74) for e in (-.045, -.032, -.018, .018, .032, .045)]}), (0, 0, 1), M('paint', '#ffffff', 'headboard'), deep=.024, back=M('matte', OCH))
    zg = z1 + .018; yt = H - .10; tube([(-.90, y0 + .02, zg), (-.90, yt - .10, zg), (-.875, yt - .025, zg), (-.80, yt, zg), (0, yt, zg), (.80, yt, zg), (.875, yt - .025, zg), (.90, yt - .10, zg), (.90, y0 + .02, zg)], .024, K, seg=10, res=2, smooth_=False); tube([(-w - .02, yh + .006, zg), (w + .02, yh + .006, zg)], .022, K, seg=10, res=1, smooth_=False)
    for i in range(7): x = -.66 + i * .22; rod((x, yh, zg), (x, yt, zg), .0085, K, 6)
    rod((-.90, 2.17, zg), (.90, 2.17, zg), .0085, K, 6)
    # the tail beam: lamps in boxes, the plate
    sweep([(-1.02, 1.035, z0 + .012), (1.02, 1.035, z0 + .012)], [(-.085, .03), (-.085, -.030), (-.075, -.034), (.075, -.034), (.085, -.030), (.085, .03)], K, out=(0, 1, 0), sharp=40); [box((.05, .14, .05), (k * .62, 1.13, z0 + .03), KP, r=.005) for k in (1, -1)]
    tail_lamp(s, [(k * .86, 1.035, .235, .115) for k in (1, -1)], rim=KP); number_plate(s, 'DROVER', x=.20, y=1.035, w=.34, lift=.004)
    with half(): pad((.05, .06, .020), (.70, 1.035, z0 - .026), AMB, r=.35, n=2); tube([(.80, .955, z0 - .035), (.86, .950, z0 - .060), (.95, .952, z0 - .058), (.99, .965, z0 - .03)], .007, KP, seg=6, res=2)
    # on the roof: ribs, four lamps on a rail, horns, beacons
    zf, zb = s.roof(0, 1)[2], s.roof(0, 0)[2]
    for a in (-.62, -.31, 0, .31, .62): sweep([v3(s.roof(a, t)) + v3([0, -.002, 0]) for t in (.10, .13, .3, .5, .7, .80, .83)], [(-.006, -.030), (.004, -.026), (.011, -.012), (.011, .012), (.004, .026), (-.006, .030)], PAINT(), out=(0, 1, 0), sharp=70)
    zl = s.zw - .02; tube([(-.80, H - .05, zl - .045), (-.80, H + .005, zl - .045), (-.76, H + .012, zl - .045), (.76, H + .012, zl - .045), (.80, H + .005, zl - .045), (.80, H - .05, zl - .045)], .014, K, seg=8, res=2, smooth_=False); spots([(x, H + .095, zl, .078) for x in (-.6, -.2, .2, .6)], body=BLK)
    for x, L in ((-.07, .36), (.07, .30)):
        lathe([(.001, 0), (.030, .002), (.032, .02), (.012, .034), (.011, .06), (.013, L * .6), (.020, L * .82), (.036, L * .95), (.050, L), (.047, L), (.030, L * .94), (.001, L * .8)], (x, H + .060, zl - .42), M('metal', '#c9c6ba'), 'z', seg=18, smooth_=50); [box((.018, .055, .022), (x, H + .026, zl - .42 + q), KP, r=.003) for q in (.05, L * .62)]
    with half(): lathe([(.001, 0), (.060, 0), (.060, .014), (.052, .024), (.001, .024)], (.70, H - .018, .62), KP, seg=16); lathe([(.046, 0), (.048, .012), (.045, .060), (.036, .082), (.018, .092), (.001, .094)], (.70, H + .006, .62), AMB, seg=16, smooth_=60); [ring(.0485, .002, (.70, H + y, .62), M('plastic', '#c06a22'), seg=16, n=3) for y in (.034, .054)]
    # ---- what comes off
    door(s, 'doorL', handle='pull', chrome=False, card='#45494a')
    with at('doorL', 'frame'):
        zm, yy = (dF['z0'] + dF['z1']) / 2, 1.04; bead = [(s.hw(zm + a, yy + e) + .001, yy + e, zm + a) for a, e in round_rect(.90, .56, .07, 4)]; sweep(bead, [(-.008, -.016), (.004, -.012), (.009, 0), (.004, .012), (-.008, .016)], PAINT(), closed=True, sharp=70)
    lid(s, 'hood', liner='#8a7a5a', crease=lambda q, t: .028 * (1 - smooth(.44, .60, abs(q))) * smooth(.0, .10, t) * (1 - .35 * smooth(.7, 1, t)))
    F_ = s.F; cr = lambda q, t: .028 * (1 - smooth(.44, .60, abs(q))) * smooth(.0, .10, t) * (1 - .35 * smooth(.7, 1, t)); hy = lambda x, z: s.top(x, z) + .002 + cr(x / (s.hx(z) - .006), (z - F_['z0'] - .005) / (F_['z1'] - F_['z0'] - .01))
    with at('hood', 'frame', half=True):
        for i in range(5): z = 2.12 + i * .085; box((.24, .004, .026), (.19, hy(.19, z) + .001, z), M('matte', '#111313'), r=.001); sweep([(x, hy(x, z) + .003 + .014 * (1 - abs((x - .19) / .13) ** 4), z + .013) for x in span(.065, .315, 6)], [(-.008, -.018), (.002, -.016), (.005, .0), (.001, .014), (-.008, .016)], PAINT(), out=(0, 1, 0), sharp=60)
        z = F_['z1'] - .16; tube([(.62, hy(.62, z - .08) - .002, z - .08), (.62, hy(.62, z) + .032, z - .065), (.62, hy(.62, z) + .032, z + .065), (.62, hy(.62, z + .08) - .002, z + .08)], .010, K, seg=8, res=3)
    X, Y, Z = s.S['trunk']['at']; W, HH, _ = s.S['trunk']['size']
    with at('trunk'):
        a, e = Y - HH / 2 + .008, Y + HH / 2 - .012; sheet(lambda u, v: [(2 * u - 1) * (W / 2 - .004), lerp(a, e, v), Z - .024 + .014 * gr(v)], [0, .008, .2, .5, .8, .992, 1], sorted({0, .03, .97, 1, *[q + d for q in (.26, .50, .74) for d in (-.045, -.032, -.018, .018, .032, .045)]}), (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.024, back=M('matte', OCH)); tube([(-W / 2 + .004, e + .004, Z - .006), (W / 2 - .004, e + .004, Z - .006)], .021, K, seg=10, res=1, smooth_=False)
        for x in (-.80, 0, .80): sweep([(x, a - .004, Z - .022), (x, e, Z - .022)], [(-.006, -.044), (.018, -.036), (.024, -.028), (.024, .028), (.018, .036), (-.006, .044)], K, out=(0, 0, -1), sharp=40); cyl(.020, .11, (x, a + .004, Z - .026), KP, 'x', seg=10)
        for k in (1, -1):
            cyl(.014, .060, (k * (W / 2 - .016), e - .07, Z - .004), ST, 'x', seg=8); box((.07, .10, .012), (k * (W / 2 - .07), e - .09, Z - .030), KP, r=.004); tube([(k * (W / 2 - .07), e - .06, Z - .036), (k * (W / 2 - .07), e - .065, Z - .058), (k * (W / 2 - .07), e - .17, Z - .062)], .009, ST, seg=7, res=2); tube([(k * (W / 2 - .19), Y - .02, Z - .020), (k * (W / 2 - .19), Y - .02, Z - .055), (k * (W / 2 - .34), Y - .02, Z - .055), (k * (W / 2 - .34), Y - .02, Z - .020)], .009, K, seg=7, res=2)
    # front: a beam as thick as a sleeper, winch in the middle
    x, y, z = s.S['bumperF']['at']; w_, h, d_ = s.S['bumperF']['size']; hh = .125; sec = [(-.03, -hh), (.045, -hh), (.060, -hh + .012), (.066, -hh + .05), (.066, hh - .05), (.056, hh - .010), (.045, hh), (-.03, hh)]
    with at('bumperF', 'body'):
        end = lambda q: -.13 * smooth(.76, 1, abs(q)); sweep([(q * w_ / 2, y - .005, z + end(q)) for q in (-1, -.96, -.88, -.80, -.74, -.4, 0, .4, .74, .80, .88, .96, 1)], sec[::-1], K, out=(0, 0, 1), sharp=40); D = M('matte', '#0f1111')
        sheet(lambda u, v: [(1 - 2 * u) * .30, y + lerp(-.082, .082, v), z + .0675], 1, 1, (0, 0, 1), D, r=.003, deep=.006)
        cyl(.052, .40, (0, y, z + .072), M('metal', '#7d7c76'), 'x', seg=18); [ring(.054, .0062, (q, y, z + .072), M('metal', '#8d8c85'), 'x', seg=14, n=4) for q in span(-.150, .150, 13)]
        for k in (1, -1): cyl(.080, .030, (k * .205, y, z + .064), KP, 'x', seg=18); cyl(.060, .06, (k * .245, y, z + .058), KP, 'x', seg=14)
        tube([(.05, y - .05, z + .105), (.05, y - .085, z + .118), (.02, y - .125, z + .105)], .006, ST, seg=6, res=3); tube([(.02, y - .120, z + .105), (.005, y - .150, z + .105), (.02, y - .180, z + .105), (.045, y - .168, z + .105)], .010, M('part', '#b8582a'), seg=7, res=3)
        for k in (1, -1):
            lathe([(.026, -.004), (.030, .004), (.026, .010), (.001, .011)], (k * .88, y + .04, z + .064 + end(.88 / (w_ / 2))), AMB, 'z', seg=14); box((.07, .10, .014), (k * .56, y, z + .070), M('part', '#7d2a20'), r=.004); tube([(k * .56, y + .030, z + .072), (k * .56, y + .045, z + .115), (k * .56, y + .005, z + .142), (k * .56, y - .040, z + .125), (k * .56, y - .046, z + .095)], .0145, M('part', '#a8322a'), seg=8, res=3, radii=[1.2, 1.1, 1.1, 1, .7]); box((.09, .10, .16), (k * .445, y - .02, z - .08), KP, r=.006)
            [bolt((k * .40 + e, y + q, z + .068), ST, .013, 'z') for e in (-.03, .03) for q in (-.07, .07)]
        for q in range(-7, 8):
            if abs(q) > 1: box((.10, .006, .035), (q * .115, y + hh - .004, z + .008 + end(q * .115 / (w_ / 2))), M('metal', '#5b5c58'), r=.002)
    x, y, z = s.S['bumperB']['at']
    with at('bumperB', 'body'):
        sweep([(q * w_ / 2, y - .005, z + .06 * smooth(.8, 1, abs(q))) for q in (-1, -.96, -.88, -.80, 0, .80, .88, .96, 1)], sec, K, out=(0, 0, -1), sharp=40)
        for k in (1, -1):
            sheet(lambda u, v: [k * lerp(.42, .868, u), y + lerp(-.055, .055, v), z - .0675 + (.06 * smooth(.8, 1, lerp(.42, .868, u) / (w_ / 2)))], 4, 1, (0, 0, -1), M('matte', '#d9cda4'), r=.002, deep=.004)
            for i in range(4): q = .455 + i * .115; skin(lambda u, v: [k * (q + lerp(-.045, .003, v) + .057 * u), y + lerp(-.054, .054, v), z - .0695 + .06 * smooth(.8, 1, (q + .03 * v + .02) / (w_ / 2))], 2, 1, (0, 0, -1), M('matte', '#a03b2a'))
            tube([(k * .24, y + .030, z - .070), (k * .24, y + .045, z - .112), (k * .24, y + .005, z - .138), (k * .24, y - .040, z - .122), (k * .24, y - .046, z - .092)], .0145, M('part', '#a8322a'), seg=8, res=3, radii=[1.2, 1.1, 1.1, 1, .7]); box((.07, .10, .014), (k * .24, y, z - .069), M('part', '#7d2a20'), r=.004); box((.09, .10, .16), (k * .445, y - .02, z + .08), KP, r=.006)
        lathe([(.052, 0), (.052, .016), (.030, .018), (.028, .006)], (0, y, z - .064), KP, '-z', seg=18); tube([(0, y + .01, z - .07), (0, y + .015, z - .12), (0, y - .02, z - .135), (0, y - .05, z - .115)], .013, FR, seg=8, res=3)
        for q in range(-6, 7): box((.10, .006, .05), (q * .13, y + hh - .004, z - .008), M('metal', '#5b5c58'), r=.002)
    headlamp(s, 'lampL', .100, rim=K, bars=True); mirror(s, 'box', '#24272a'); seat(s, 'seatL', 'bucket', '#4c5254', '#2d3031', 5, head=True, wings=.1, piping=False)


run()
