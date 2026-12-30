import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *
import car as C_


# ---- helpers of this file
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


def holewall(rect, win, P, out, mat, inner, deep=.024, vs=(0, .12, .35, .7, 1), n=10, brk=()):
    """a wall with one opening. rect(a, b): its outline, a and b -1..1; win: (x, y, w, h, r) of the opening; P(x, y): the point in the car"""
    cx, cy, w, h, r = win
    def sq(u): k = u * 4 % 4; i = int(k); t = (k - i) * 2 - 1; return ((t, -1), (1, t), (-t, 1), (-1, -t))[i]
    def f(u, v): a, b = sq(min(u, .99999)); x, y = rect(a, b); p, q = corner_in(a * w / 2, b * h / 2, w, h, r); return P(lerp(x, cx + p, v), lerp(y, cy + q, v))
    E = [i / 4 + q / 4 for i in range(4) for q in ((0, .03, .10, .25, .5, .75, .90, .97) if n < 10 else (0, .02, .08, .16, .3, .5, .7, .84, .92, .98))] + [1]; E = sorted(E + [q for e in brk for q in ((1 + e) / 4, (4 - e) / 4)]); C_.sheet(f, E, list(vs), out, mat, hem=False, deep=deep, back=inner, eps=2e-5); o = unit(v3(out)); c = v3(P(cx, cy))
    skin(lambda u, v: v3(f(u, 1)) - o * deep * v, E[::1], 1, lambda p: c - p, M('rubber', RUBBER)); return f


def black_arch(s, a, mat, out_=.055, n=17):
    """a wheel arch of thick black rubber, screwed on. In the section the first number points out of the car, the second towards the hub"""
    az, ay, r = a; t0 = math.asin(clamp((s.sill - ay) / r, -1, 1)); T = span(t0, PI - t0, n); sweep([(s.hw(az + cos(t) * r, min(s.belt, ay + sin(t) * r)), ay + sin(t) * r, az + cos(t) * r) for t in T], [(-.02, .008), (out_ - .008, .012), (out_, .004), (out_, -.006), (out_ * .72, -.030), (.010, -.070), (-.004, -.074), (-.02, -.070)], mat, out=(1, 0, 0), sharp=35)
    for t in span(t0 + .14, PI - t0 - .14, 6): y, z = ay + sin(t) * (r + .058), az + cos(t) * (r + .058); cyl(.009, .006, (s.hw(z, min(y, s.belt)) + .015, y, z), M('metal', '#6b6a64'), 'x', seg=6, r=0)


@car
def tusker():
    """a square wagon for bad ground: flat sheet with sharp folds, a wire grille, two tusks on the bumper, rubber arches, a pipe to breathe through, a rack with sand tracks"""
    s = Form('tusker', corner=.055, round=.6, flare=0, roll=3.2, swage=[(1.115, .013, .055)], gutter=.112, roofP=5.5, roofE=.86, bowR=0, roofR=.004, bowF=.03, bowG=.035, zb=-2.283, more=lambda z, y: -.012 * smooth(.95, .55, y) * 0)
    c = s.c; H = s.H; dF, dB = s.doors['L']; BLK = '#2a2926'; K = M('plastic', BLK); KP = M('part', '#302e2a'); R_ = M('rubber', '#2c2a27'); ST = M('metal', '#8b8880'); LIN = '#57503f'; AMB = M('plastic', '#d2812e'); on0 = Form.on; zE = s.zr - .006
    s.on = lambda e, x, y: [x, y, zE] if e == 'tail' else on0(s, e, x, y)
    ends(s, nose=False); roofpanel(s, liner='#8a8370'); cant(s, '#8a8370'); rg = C_.ring; C_.ring = lambda *a, **k: None if a[2][1] > .56 else rg(*a, **{**k, 'seg': 8, 'n': 3}); underside(s); C_.ring = rg; wipers(s, col='#2b2926'); screen(s, 'windscreen', chrome=False, belly=.008, seal=.017); cabin(s, back=-2.272, wall=False, carpet='#38342b')
    nx = lambda x, y, o=0.: v3(on0(s, 'nose', x, y)) + v3([0, 0, o])
    # the nose: a square hole with wire in it, the name on a bar, lamps in square black frames
    lx, ly, lz = s.S['lampL']['at']; mx, my, mw, mh = 0, .930, .98, .33; E = holed(s, [(mx, my, mw, mh, .035, 10, 4), (lx, ly, .212, .212, .106, 5, 5), (-lx, ly, .212, .212, .106, 5, 5)], M('paint', '#ffffff', 'nose')); well(E[0], .060, M('matte', '#1b1a18'), M('matte', '#0c0c0b')); lip(E[0], [(-.010, -.008), (.006, -.014), (.014, -.006), (.014, .004), (.008, .010), (-.010, .010)], K)
    for e in E[1:]: well(e, .085, M('part', '#2b2926'), M('part', '#1c1b19'), taper=.45)
    cl = lambda a, e: [a, e]
    for d in (1, -1):                                                    # woven wire, on the slant
        for i in range(-6, 7):
            x0 = i * .100; pts = []
            for t in (-1, 1): pts.append((x0 + d * t * mh / 2, my + t * mh / 2))
            (xa, ya), (xb, yb) = pts; lim = mw / 2; q0, q1 = sorted(((-lim - xa) / (xb - xa), (lim - xa) / (xb - xa))); q0, q1 = max(0, q0), min(1, q1)
            if q1 - q0 > .06: rod(nx(lerp(xa, xb, q0), lerp(ya, yb, q0), -.012 + d * .003), nx(lerp(xa, xb, q1), lerp(ya, yb, q1), -.012 + d * .003), .0042, M('metal', '#55534d'), 4)
    sweep([nx(x, my, .002) for x in span(-.485, .485, 6)], [(-.014, -.030), (.004, -.030), (.009, -.025), (.009, .025), (.004, .030), (-.014, .030)], K, out=(0, 0, 1), sharp=40); words('TUSKER', .050, nx(0, my, .0125), M('metal', '#d6cfb8'), .0015, bold=.001)
    for k in (1, -1):
        p = nx(k * lx, ly, .003); plate(round_rect(.252, .262, .030, 3), .014, p + v3([0, 0, .003]), K, r=.003, holes=[[(.1065 * cos(a), .1065 * sin(a)) for a in span(0, TAU, 22)[:-1]]]); [cyl(.007, .004, p + v3([a * .108, e * .113, .011]), ST, 'z', seg=6, r=0) for a in (1, -1) for e in (1, -1)]
        p = nx(k * .70, .735, .004); box((.13, .040, .016), p + v3([0, 0, .002]), K, r=.004); box((.075, .028, .010), p + v3([k * .022, 0, .010]), AMB, r=.004); box((.040, .028, .010), p + v3([-k * .038, 0, .010]), M('plastic', '#ddd6c2'), r=.004)
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .59) * .95, lerp(.44, .592, v), s.zf - .008 - .05 * (1 - v)], 6, 2, (0, 0, 1), M('matte', '#262521')); sheet(lambda u, v: [(1 - 2 * u) * .42, lerp(.50, .375, v), lerp(s.zf - .02, s.zf - .42, v)], 2, 2, (0, -1, .4), ST, r=.004, deep=.008)
    rw = [0, .05, .2, .42, .64, .85, 1]
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf, rows=rw, step=.17); flank(s, 'quarterL', s.zr, dB['z0'], rows=rw, back=LIN, step=.17); pillarA(s, w=.056)
        for a in s.arches: arch(s, a, lip=0, lining='#2f2c28'); black_arch(s, a, R_)
        za, zb = s.arches[1][0] + s.arches[1][2] - .03, s.arches[0][0] - s.arches[0][2] + .03; rocker(s, za, zb, PAINT(.85)); jamb(s, -.03); jamb(s, dB['z0'] - .03, y0=.95, w=.05); jamb(s, dF['z1'] + .035, w=.05); sweep([(s.up(-.03, y) - .055, y, -.03) for y in span(s.belt - .04, s.yg - .02, 4)], round_rect(.030, .060, .010, 2), M('plastic', s.trim2))
        # the side behind the doors, with its window
        z0, z1 = s.zd + .002, dB['z0'] - .006; y0, y1 = s.belt - .035, s.yg + .004; win = ((-2.115 - 1.115) / 2, 1.547, 1.00, .545, .055); P = lambda z, y: [s.up(z, max(y, s.belt)), y, z]; holewall(lambda a, e: (lerp(z0, z1, (a + 1) / 2), lerp(y0, y1, (e + 1) / 2)), win, P, (1, 0, 0), PAINT(), M('plastic', '#8a8166')); pane('windowL', lambda x, y: (lambda p: [p[0] + .002, p[1], p[2]])(P(win[0] + x, win[1] + y)), (1, 0, 0), win[2], win[3], win[4], seal=.014)
        sweep([(P(-1.60, y)[0] + .003, y, -1.60) for y in span(1.285, 1.81, 2)], round_rect(.018, .026, .004, 1), K); box((.02, .05, .022), (P(-1.60, 1.5)[0] - .016, 1.50, -1.575), K, r=.004)
        # a square bar to step on and to slide over rocks with
        xs = s.hw(0, s.sill) + .062; tube([(xs - .20, .405, -.90), (xs - .02, .405, -.86), (xs, .405, -.78), (xs, .405, .80), (xs - .02, .405, .88), (xs - .20, .405, .92)], .030, KP, seg=10); [rod((.55, .44, z), (xs, .405, z), .018, KP, 7) for z in (-.62, 0, .62)]; [box((.045, .008, .22), (xs, .435, z), R_, r=.002) for z in (-.45, .45)]
        box((.23, .20, .010), (.845, .36, -2.02), M('rubber', '#262421'), (-4, 0, 0), r=.004)
        # corner of the tail: amber, red, white one above the other
        box((.074, .050, .020), (.878, 1.178, zE - .012), AMB, r=.004); box((.074, .050, .020), (.878, .862, zE - .012), M('plastic', '#ddd6c2'), r=.004); sweep([(.878 + a, 1.02 + e, zE - .002) for a, e in round_rect(.092, .384, .012, 2)], [(-.006, -.006), (.012, -.006), (.014, .0), (.010, .006), (-.006, .006)], K, out=(0, 0, -1), closed=True, sharp=50)
        # catches that hold the bonnet
        x, z = s.hw(1.80, 1.1) - .012, 1.80; box((.012, .085, .040), (x + .012, 1.105, z), K, r=.003); tube([(x + .020, 1.135, z), (x + .032, 1.165, z), (x + .012, 1.198, z), (x - .02, 1.212, z)], .0075, R_, seg=6)
    # ---- the tail: a frame round the gate
    W = lambda y: s.hw(s.zr, y) if y <= s.belt else s.up(s.zr, y); G = s.S['trunk']; X, Y, Z = G['at']; gw, gh, _ = G['size']; rim = lambda a: s.roof(a, 0)[1] - .012
    eb = (s.belt - Y) / (gh / 2 + .007); holewall(lambda a, e: (lambda y: (a * W(y), y))(lerp(.47, s.belt, (e + 1) / (eb + 1)) if e <= eb else lerp(s.belt, rim(a), (e - eb) / (1 - eb)) + 1e-6), (0, Y, gw + .014, gh + .014, .030), lambda x, y: [x, y, s.zr], (0, 0, -1), PAINT(), M('plastic', LIN), deep=.05, vs=(0, .25, .6, 1), brk=[(1 + eb) / 2 + d for d in (-.0002, .0002)]); sweep([(a, Y + e, s.zr - .002) for a, e in round_rect(gw + .010, gh + .010, .030, 3)], round_rect(.014, .014, .005, 1), M('rubber', RUBBER), out=(0, 0, -1), closed=True)
    sweep([(a, Y + e, s.zr + .034) for a, e in round_rect(gw - .012, gh - .012, .030, 2)], [(-.004, -.016), (.004, -.016), (.004, .016), (-.004, .016)], M('rubber', RUBBER), out=(0, 0, -1), closed=True)      # the lip the gate shuts against
    skin(lambda u, v: [(1 - 2 * u) * W(.47) * .96, lerp(.40, .475, v), s.zr + .012], 3, 1, (0, 0, -1), M('matte', '#262521')); tail_lamp(s, [(k * .878, 1.02, .072, .250) for k in (1, -1)], z=-.004, rim=K); number_plate(s, 'TUSKER', y=.745, w=.30, lift=.010)
    # the load floor: ribs, a wall behind the bench, wheel boxes with a rail, eyes to tie things to
    for i in range(5): z = -2.16 + i * .22; sweep([(-.62, s.floor + .002, z), (.62, s.floor + .002, z)], [(-.002, -.018), (.008, -.012), (.008, .012), (-.002, .018)], M('part', '#6d675a'), out=(0, 1, 0), sharp=30)
    box((1.62, .46, .018), (0, .72, -1.17), M('plastic', '#4b463c'), r=.005); [box((1.50, .018, .010), (0, y, -1.181), M('plastic', '#403c33'), r=.003) for y in (.60, .72, .84)]
    for k in (1, -1):
        for z in (-2.16, -1.25): ring(.022, .005, (k * .58, s.floor + .022, z), ST, 'z', seg=10, n=4)
    lathe([(.052, .010), (.060, .006), (.062, -.004)], (s.hw(-1.80, 1.02) - .002, 1.02, -1.80), K, 'x', seg=18)
    # ---- breathes above the dust, on the right
    x = -(s.hw(1.1, 1) + .032); zt = s.zw + .02; pad((.050, .15, .24), (x + .018, .99, 1.24), K, r=.35, n=3)
    for i in range(4): box((.012, .012, .17), (x - .010, .945 + i * .030, 1.24), M('plastic', '#1d1c1a'), r=.002)
    tube([(x, 1.03, 1.20), (x - .004, 1.12, 1.125), (x + .006, 1.24, 1.03), (x + .044, 1.50, .895), (x + .083, 1.80, .755), (x + .090, H - .02, zt - .005), (x + .090, H + .085, zt)], .034, K, seg=12, res=3, radii=[1.25, 1.12, 1, 1, 1, 1, 1.05]); lathe([(.034, -.05), (.044, -.045), (.046, -.01), (.040, .0)], (x + .090, H + .085, zt), K, seg=14)
    pad((.10, .095, .125), (x + .090, H + .135, zt + .014), K, r=.35, n=3); box((.074, .062, .006), (x + .090, H + .137, zt + .078), M('matte', '#0f0e0d'), r=.001); [box((.076, .006, .012), (x + .090, H + .115 + i * .015, zt + .080), K, r=0) for i in range(4)]
    for y, z in ((1.47, .91), (1.80, .755)): t = (y - 1.24) / .56; box((.05, .030, .055), (lerp(x + .006, x + .083, t) + .022, y, z), ST, (-24, 0, 0), r=.004)
    # ---- the roof: pressed ribs, a rack one can stand on
    for a in (-.60, -.20, .20, .60): sweep([v3(s.roof(a, t)) + v3([0, -.002, 0]) for t in (.05, .07, .25, .5, .75, .92, .94)], [(-.006, -.032), (.004, -.026), (.009, -.014), (.009, .014), (.004, .026), (-.006, .032)], PAINT(), out=(0, 1, 0), sharp=70)
    y, z0, z1, X_ = H + .085, -2.02, .33, .70; RK = M('part', '#33322d')
    for yy, d in ((y, 0), (y + .085, .03)): tube([(-X_ - d + .06, yy, z1), (X_ + d - .06, yy, z1), (X_ + d, yy, z1 - .06), (X_ + d, yy, z0 + .06), (X_ + d - .06, yy, z0), (-X_ - d + .06, yy, z0), (-X_ - d, yy, z0 + .06), (-X_ - d, yy, z1 - .06)], .0135, RK, seg=7, res=1, smooth_=False, closed=True)
    for i in range(10): z = lerp(z0 + .10, z1 - .10, i / 9); box((2 * X_, .010, .058), (0, y + .002, z), RK, r=.002)
    with half():
        for z in (z0 + .16, -.85, z1 - .14): xr = s.up(z, s.yg) + .012; tube([(xr, s.yg + .010, z), (xr - .004, H - .012, z), (X_ + .012, H + .030, z), (X_, y, z)], .012, RK, seg=7); box((.022, .040, .055), (xr - .002, s.yg + .012, z), KP, r=.003); rod((X_, y, z), (X_ + .03, y + .085, z), .010, RK, 6)
    for x in (-.35, .35): [rod((x, y, z), (x * 1.04, y + .085, z + d), .010, RK, 6) for z, d in ((z0, -.03 + .03), (z1, 0))]
    spots([(x, H + .125, z1 + .055, .068) for x in (-.51, -.17, .17, .51)], body='#22231f')
    # two sand tracks strapped to the left side of the rack
    TR = M('part', '#a0673a'); o_ = [(a, e) for a, e in round_rect(1.10, .165, .02, 2)]
    for j in (0, 1):
        px = X_ + .052 + j * .022; plate(o_, .005, (px, y + .050, -.95), TR, (0, 90, 0), r=.001, holes=[[(a + .023 * cos(t), e + .023 * sin(t)) for t in span(0, TAU, 8)[:-1]] for a in span(-.45, .45, 6) for e in (-.040, .040)]) if j else box((.005, .165, 1.10), (px, y + .050, -.95), TR, r=.001)
        for e in (-.0835, .0835): box((.020, .006, 1.10), (px + .004, y + .050 + e, -.95), TR, r=.002)
    for z in (-1.30, -.60): sweep([(X_ + .040 + a, y + .050 + e, z) for a, e in round_rect(.092, .190, .012, 2)], round_rect(.004, .035, .001, 1), M('matte', '#4a4636'), out=lambda i, p: (p[0] - X_ - .04, p[1] - y - .05, 0), closed=True); box((.010, .030, .045), (X_ + .090, y + .06, z), ST, r=.002)
    # inside: a bar to hold on to in front of the passenger
    zc = s.zc - .285; tube([(-.72, s.belt - .045, zc + .03), (-.70, s.belt - .040, zc - .018), (-.62, s.belt - .038, zc - .030), (-.40, s.belt - .038, zc - .030), (-.32, s.belt - .040, zc - .018), (-.30, s.belt - .045, zc + .03)], .012, K, seg=8)
    # ---- what comes off
    for q, card in (('doorL', True), ('doorBL', True)):
        door(s, q, handle='flap', chrome=False, step=.24); d = dF if q == 'doorL' else dB
        with at(q): sweep([(s.hw(z, .79), .79, z) for z in (d['z0'] + .008, d['z0'] + .012, (d['z0'] + d['z1']) / 2, d['z1'] - .012, d['z1'] - .008)], [(-.006, -.036), (.008, -.034), (.013, -.026), (.013, .026), (.008, .034), (-.006, .036)], R_, sharp=50); [box((.004, .006, d['z1'] - d['z0'] - .03), (s.hw((d['z0'] + d['z1']) / 2, .79) + .0135, .79 + e, (d['z0'] + d['z1']) / 2), M('rubber', '#1f1d1b'), r=0) for e in (-.012, .012)]
    cr = lambda q, t: -.012 * (1 - smooth(.50, .58, abs(q))) * smooth(.06, .12, t) * (1 - smooth(.86, .92, t)); lid(s, 'hood', liner='#6c6a55', crease=cr); F_ = s.F
    with at('hood', half=True):
        for i in range(3):
            z = 1.36 + i * .060; box((.17, .006, .022), (.20, s.top(.20, z) - .009, z), M('matte', '#121110'), r=.001); sweep([(x, s.top(x, z) - .010 + .011 * (1 - abs((x - .20) / .095) ** 4), z + .012) for x in span(.105, .295, 5)], [(-.008, -.016), (.002, -.014), (.004, .0), (.001, .012), (-.008, .014)], PAINT(name='frame'), out=(0, 1, 0), sharp=60)
        z = F_['z1'] - .20; box((.030, .018, .16), (.66, s.top(.66, z) + .012, z), R_, r=.005); box((.030, .018, .16), (.66, s.top(.66, 1.30) + .012, 1.30), R_, r=.005)      # rubber blocks: things may lie on it
    fz = lambda x: .018 * (1 - (x / (gw / 2)) ** 2); hw_, y_a, y_b = gw / 2 - .005, Y - gh / 2 + .006, Y + gh / 2 - .004; ribs = lambda x, y: .012 * (1 - smooth(.60, .66, abs(x))) * sum(math.exp(-((y - q) / .020) ** 4) for q in (.985, 1.065)); PT = lambda x, y: [x, y, Z - .012 - fz(x) - ribs(x, y)]; win = (0, 1.573, 1.42, .565, .060)
    with at('trunk'):
        f = holewall(lambda a, e: (a * hw_, lerp(y_a + .40, y_b, (e + 1) / 2)), win, PT, (0, 0, -1), M('paint', '#ffffff', 'frame'), M('plastic', LIN), deep=.032, vs=(0, .35, 1))
        sheet(lambda u, v: PT((2 * u - 1) * hw_, lerp(y_a, y_a + .402, v)), [0, .01, .115, .13, .3, .5, .7, .87, .885, .99, 1], sorted({0, .04, .97, 1, *[(q - y_a) / .402 + e for q in (.985, 1.065) for e in (-.055, -.03, .03, .055)]}), (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.032, back=M('plastic', LIN), hem=True)
        for k in (1, -1): box((.012, .72, .030), (k * (hw_ - .004), y_b - .36, Z + .004), PAINT(.9, 'frame'), r=.002)
        box((2 * hw_, .012, .030), (0, y_b - .004, Z + .002), PAINT(.9, 'frame'), r=.002); pane('window', lambda x, y: (lambda p: [p[0], p[1], p[2] - .002])(PT(x, win[1] + y)), (0, 0, -1), win[2], win[3], win[4], seal=.014)
        pad((.20, .038, .030), (0, 1.182, Z - .040), K, r=.35, n=2); cyl(.011, .010, (.125, 1.182, Z - .034), ST, 'z', seg=10); tube([(-.46, .895, Z - .024), (-.45, .895, Z - .062), (-.36, .895, Z - .070), (.36, .895, Z - .070), (.45, .895, Z - .062), (.46, .895, Z - .024)], .011, ST, seg=8)
        for k in (1, -1): x = k * (gw / 2 - .045); rod((x, y_b - .06, Z + .036), (x, 1.46, Z + .036), .006, ST, 6); rod((x, 1.47, Z + .036), (x, 1.20, Z + .036), .011, K, 8); box((.10, .026, .050), (k * .50, y_b - .006, Z - .020), K, r=.004)
        tube([(.05, 1.300, Z - .050), (.20, 1.312, Z - .052), (.42, 1.330, Z - .044)], .005, K, seg=5, res=1, smooth_=False); lathe([(.001, .030), (.022, .028), (.028, .010), (.028, 0)], (.05, 1.292, Z - .026), K, '-z', seg=12)
    # front: a channel, two tusks, a mouth of rollers for the rope
    x, y, z = s.S['bumperF']['at']; w_, h, d_ = s.S['bumperF']['size']; hh = h / 2 + .004; sec = [(-.03, -hh), (.040, -hh), (.052, -hh + .012), (.052, hh - .012), (.040, hh), (-.03, hh)]; HK = M('part', '#a8322a'); IV = M('matte', '#d8ccab')
    with at('bumperF', 'body'):
        end = lambda q: -.10 * smooth(.78, 1, abs(q)); sweep([(q * w_ / 2, y, z + end(q)) for q in (-1, -.97, -.90, -.82, -.76, 0, .76, .82, .90, .97, 1)], sec[::-1], KP, out=(0, 0, 1), sharp=40)
        for k in (1, -1):
            tube([(k * .40, y - .04, z + .062), (k * .405, y + .10, z + .085), (k * .40, y + .24, z + .098), (k * .388, y + .32, z + .095)], .027, KP, seg=10, radii=[1.05, 1.05, 1, .98]); ring(.0245, .005, (k * .388, y + .318, z + .095), ST, rot=(0, 0, k * 12), seg=14, n=5); tube([(k * .389, y + .312, z + .095), (k * .372, y + .375, z + .090), (k * .340, y + .432, z + .077), (k * .296, y + .478, z + .058)], .0225, IV, seg=12, radii=[1.04, .96, .72, .28])
            box((.075, .11, .016), (k * .40, y - .01, z + .058), KP, r=.004); [bolt((k * .40 + e, y - .01 + q, z + .068), ST, .010, 'z') for e in (-.024, .024) for q in (-.040, .040)]
            box((.05, .075, .012), (k * .60, y, z + .057), M('part', '#7d2a20'), r=.003); tube([(k * .60, y + .022, z + .060), (k * .60, y + .034, z + .096), (k * .60, y + .002, z + .118), (k * .60, y - .034, z + .102), (k * .60, y - .038, z + .078)], .0115, HK, seg=8, radii=[1.2, 1.1, 1.1, 1, .7]); box((.06, .07, .13), (k * w_ * .24, y - .01, z - .06), KP, r=.004)
            box((.05, .034, .010), (k * .80, y + .01, z + .056 + end(.80 / (w_ / 2))), AMB, r=.003)
        rod((-.40, y + .235, z + .096), (.40, y + .235, z + .096), .018, KP, 9)
        box((.30, .13, .010), (0, y, z + .056), KP, r=.004); box((.20, .055, .006), (0, y, z + .062), M('matte', '#0e0d0c'), r=.001); [cyl(.015, .22, (0, y + e, z + .078), ST, 'x', seg=12) for e in (-.036, .036)]; [cyl(.015, .060, (k * .098, y, z + .082), ST, seg=12) for k in (1, -1)]; [box((.012, .12, .045), (k * .125, y, z + .075), KP, r=.002) for k in (1, -1)]
        tube([(.02, y, z + .06), (.02, y - .003, z + .115), (.03, y - .03, z + .125)], .006, ST, seg=6); tube([(.03, y - .025, z + .125), (.012, y - .050, z + .125), (.028, y - .080, z + .125), (.052, y - .066, z + .125)], .009, HK, seg=7)
    x, y, z = s.S['bumperB']['at']
    with at('bumperB', 'body'):
        sweep([(q * w_ / 2, y, z + .05 * smooth(.8, 1, abs(q))) for q in (-1, -.97, -.90, -.82, 0, .82, .90, .97, 1)], sec, KP, out=(0, 0, -1), sharp=40); sheet(lambda u, v: [(1 - 2 * u) * .52, y + hh + .003, z - .046 + .070 * v], 1, 1, (0, 1, 0), ST, r=.002, deep=.004)
        for i in range(7): box((.085, .005, .010), (-.42 + i * .14, y + hh + .006, z - .012), M('metal', '#6f6d66'), (0, 28 if i % 2 else -28, 0), r=0)
        for k in (1, -1): box((.05, .075, .012), (k * .52, y, z - .057), M('part', '#7d2a20'), r=.003); tube([(k * .52, y + .022, z - .060), (k * .52, y + .034, z - .096), (k * .52, y + .002, z - .118), (k * .52, y - .034, z - .102), (k * .52, y - .038, z - .078)], .0115, HK, seg=8, radii=[1.2, 1.1, 1.1, 1, .7]); box((.06, .07, .13), (k * w_ * .24, y - .01, z + .06), KP, r=.004); box((.09, .030, .010), (k * .78, y + .015, z - .055 + .05 * smooth(.8, 1, .78 / (w_ / 2))), M('plastic', '#8a2a20'), r=.003)
        box((.10, .06, .09), (0, y - .062, z - .04), KP, r=.005); cyl(.014, .05, (0, y - .022, z - .066), ST, seg=8); ball(.026, (0, y + .014, z - .066), ST, seg=12)
    headlamp(s, 'lampL', .095, rim=K); mirror(s, 'box', '#2b2a26'); seat(s, 'seatL', 'bucket', '#6a5b45', '#3a342b', 5, head=True, piping=False)


run()
