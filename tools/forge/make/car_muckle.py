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


@car
def muckle():
    """a small farm lorry, about 1953: a cab like a tool chest with rolled shoulders, a barred mouth pressed into a snub nose, a plank bed between iron stakes"""
    s = Form('muckle', corner=.035, round=.5, more=lambda z, y: -.055 * (1 - math.sqrt(max(0, 1 - clamp(1 - (z + .35) / .09) ** 2))), flare=.036, flareW=.085, roll=2.5, swage=[(.985, .011, .12)], gutter=.112, roofP=3.6, roofE=.72, bowR=0, roofR=.006, bowF=.05, bowG=.06)
    c = s.c; H = s.H; b = c['bed']; y0, z0, z1, w = b['y'], b['z0'], b['z1'], b['w'] / 2; top = y0 + b['wall']; dF = s.doors['L'][0]; BLK = '#2b2725'; IR = M('part', '#4b433d'); RUST = M('part', '#5d4c40'); on0 = Form.on
    s.on = lambda e, x, y: [x, y, z0 - .035] if e == 'tail' else on0(s, e, x, y)
    ends(s, nose=False); roofpanel(s, liner='#a88f63'); cant(s, '#a88f63'); underside(s); wipers(s, col='#3a3531'); lo, hi, d = edges(s, 'windscreen'); screen(s, 'windscreen', chrome=False)
    mid = [lerp(lo(0), hi(0), t) + v3([0, .006 * 4 * t * (1 - t), .012 + .02 * 4 * t * (1 - t)]) for t in span(.005, .995, 5)]; sweep(mid, [(-.012, -.013), (.003, -.013), (.008, -.007), (.008, .007), (.003, .013), (-.012, .013)], PAINT(.95), out=(0, .5, 1), sharp=60)                    # the screen is in two halves
    cabin(s, back=-.312, carpet='#3b302a', radio=False, vents=False, shelf=False, glove=-.50); backwall(s, 1.415, 1.24, .39, .07, s.sill, M('plastic', '#8b7550'))
    for i in range(3): x = -.10 + i * .055; cyl(.011, .016, (x, s.belt - .115, s.zc - .276), M('plastic', '#d8cfae'), 'z', seg=10)      # three knobs, no radio
    # the nose: a pressed mouth with standing bars, a lamp in each corner
    lx, ly, lz = s.S['lampL']['at']; mx, my, mw, mh = 0, .822, .98, .29; E = holed(s, [(mx, my, mw, mh, .075, 18, 7), (lx, ly, .208, .208, .104, 7, 7), (-lx, ly, .208, .208, .104, 7, 7)], M('paint', '#ffffff', 'nose'))
    well(E[0], .055, M('matte', '#1d1917'), M('matte', '#0c0b0a')); lip(E[0], [(-.012, -.004), (.004, -.012), (.013, -.008), (.016, .002), (.010, .012), (-.004, .016), (-.012, .012)], PAINT())
    for e in E[1:]: well(e, .085, M('part', '#2f2926'), M('part', '#1c1917'), taper=.45); lip(e, [(-.010, -.010), (.006, -.012), (.014, -.004), (.014, .006), (.006, .014), (-.010, .012)], PAINT())
    for i in range(11):
        x = (i - 5) * .083; hh = mh / 2 + .004 - (.028 if abs(i) in (0, 10) else 0) * 1; pts = [v3(s.nose(x / s.hw(s.zf, .8), (y - s.k['low']) / (s.top(x, s.zf) - s.k['low']))) + v3([0, 0, -.004 + .014 * (1 - (abs(y - my) / hh) ** 3)]) for y in span(my - hh, my + hh, 5)]
        sweep(pts, [(-.020, -.017), (.002, -.018), (.010, -.010), (.012, 0), (.010, .010), (.002, .018), (-.020, .017)], PAINT(), out=(0, 0, 1), sharp=50)
    p = v3(s.on('nose', 0, 1.018)); ell = [(.095 * cos(a), .031 * sin(a)) for a in span(0, TAU, 22)[:-1]]; plate(ell, .008, p + v3([0, 0, .006]), M('metal', '#b9a77c'), r=.002); plate([(x * .86, y * .80) for x, y in ell], .008, p + v3([0, 0, .0082]), M('matte', '#43281f'), r=.0008); words('MUCKLE', .030, p + v3([0, .000, .0128]), M('metal', '#dcc99a'), .0008)      # a badge
    skin(lambda u, v: [(u * 2 - 1) * s.hw(s.zf, .5) * .95, lerp(.36, .512, v), s.zf - .012 - .03 * (1 - v)], 6, 2, (0, 0, 1), M('matte', '#2b2725'))
    with half():
        flank(s, 'fenderL', dF['z1'], s.zf); flank(s, 'quarterL', s.zr, dF['z0'], step=.03); arch(s, s.arches[0], lip=.010); rocker(s, s.zr + .01, s.arches[0][0] - s.arches[0][2] + .03); pillarA(s, w=.056)
        zq = lambda y: max(s.zd, s.zR(y)); sheet(lambda u, v: (lambda y: (lambda z: [s.up(z, max(y, s.belt)) if y >= s.belt else s.hw(z, y), y, z])(lerp(zq(y), max(dF['z0'] - .004, s.zR(y) + .085), u)))(lerp(s.ft(-.3) - .045, s.yg + .004, v)), [0, .08, .2, .35, .5, .75, 1], 4, (1, 0, -.4), PAINT(), r=.008, deep=.03, back=M('plastic', shade(s.trim2, .9)))     # the rear corner of the cab, rounded
        jamb(s, dF['z0'] - .03, w=.05); jamb(s, dF['z1'] + .035, w=.05)
        for i in range(3): z = 1.005 - i * .052; y = .86; x = s.hw(z, y); box((.012, .135, .016), (x - .003, y, z), M('matte', '#141110'), r=.002); sweep([(x + .001 + .009 * math.sin(t * PI) ** .5, lerp(y - .072, y + .072, t), z + .012) for t in span(0, 1, 6)], [(-.010, -.013), (.004, -.010), (.007, .004), (.002, .010), (-.010, .010)], PAINT(), sharp=60)      # gills that let the heat out
        # a running board with rubber on it
        xb = .952; zb0, zb1 = -.33, 1.03; sheet(lambda u, v: (lambda q: [lerp(.80, xb, min(1, q / .8)) + (.0 if q < .8 else .008 * sin((q - .8) / .2 * PI / 2)), .318 - (0 if q < .8 else .042 * (q - .8) / .2), lerp(zb0, zb1, u)])(v), [0, .03, .5, .97, 1], [0, .4, .78, .82, .88, 1], (.3, 1, 0), M('part', '#3b3531'), r=.004, deep=.012)
        for i in range(5): box((.012, .006, zb1 - zb0 - .10), (.838 + i * .024, .3205, (zb0 + zb1) / 2), M('rubber', '#2e2a27'), r=.002)
        for z in (-.2, .35, .9): sweep([(.60, .33, z), (.94, .300, z)], round_rect(.03, .045, .006, 1), IR, out=(0, 1, 0))
    # ---- the chassis behind the cab
    with half():
        sweep([(.36, .37, -.10), (.36, .37, -.30), (.36, .60, -.62), (.36, .60, z0 + .03)], [(-.062, -.03), (-.062, .03), (-.050, .03), (-.050, -.018), (.050, -.018), (.050, .03), (.062, .03), (.062, -.03)], RUST, out=(0, 1, 0), sharp=30)
        sweep([(.36, .70, z1 - .02), (.36, .70, z0 + .02)], round_rect(.072, .055, .008, 1), M('matte', '#5b4833'), out=(0, 1, 0))      # bearers of hardwood
        for z in (z1 - .16, -1.0, -1.85, z0 + .12): tube([(.402, .52, z), (.402, .745, z), (.315, .745, z), (.315, .52, z)], .008, IR, seg=6, res=1, smooth_=False)
        for k, R in enumerate((.42, .36, .29, .21)): sweep([(.52, .415 + k * .0 + .010 * k + .10 * (t * R / .42) ** 2, -1.42 + t * R) for t in span(-1, 1, 8)], round_rect(.0085, .062, .002, 1), RUST, out=(0, 1, 0))      # leaf springs
        for e in (-1, 1): rod((.36, .58, -1.42 + e * .42), (.55, .518, -1.42 + e * .42), .014, IR); 
        tube([(.52, .46, -1.42 - .05), (.52, .33, -1.42 - .05), (.52, .33, -1.42 + .05), (.52, .46, -1.42 + .05)], .008, IR, seg=6, res=1, smooth_=False); lathe([(.001, -.06), (.022, -.06), (.022, .03), (.030, .03), (.030, .20), (.018, .21), (.018, .25)], (.60, .40, -1.30), M('part', '#6a5648'), rot=(14, 0, 12), seg=10)
        guard(-1.42, .39, .478, .655, .962, .782, M('matte', BLK), M('matte', '#1c1917'), a0=.16, a1=PI - .02, drop=.055)
        for z in (-1.42 - .38, -1.42 + .38): rod((.50, .72, z), (.70, .74, z), .011, IR, 6)
        box((.24, .22, .010), (.80, .285, -1.905), M('rubber', '#2a2624'), (-5, 0, 0), r=.004); box((.25, .03, .014), (.80, .392, -1.892), IR, r=.003)
    for z in (-.62, -1.1, -1.75, z0 + .06): box((.70, .09, .055), (0, .60, z), RUST, r=.006)
    rod((0, .46, .2), (0, .42, -1.32), .030, M('part', '#5a4d43'), 10)
    # left the tank, right a chest for tools
    lathe([(.001, -.20), (.085, -.20), (.122, -.185), (.132, -.165), (.132, .165), (.122, .185), (.085, .20), (.001, .20)], (.575, .555, -.70), M('part', '#3a3431'), 'z', seg=22)
    for z in (-.80, -.60): ring(.134, .006, (.575, .555, z), M('metal', '#7f776b'), 'z', seg=22, n=4)
    box((.36, .235, .40), (-.60, .56, -.70), M('matte', '#6a5138'), r=.010, seg=2); sheet(lambda u, v: [-.795 + .030 * v, .682, lerp(-.49, -.91, u)], 1, 1, (0, 1, 0), IR, deep=.008); box((.012, .205, .35), (-.784, .555, -.70), M('matte', '#785c40'), r=.005); box((.012, .05, .035), (-.794, .645, -.70), M('metal', '#8d877c'), r=.004); ring(.016, .0035, (-.803, .612, -.70), M('metal', '#8d877c'), 'x', seg=10, n=4)
    for z in (-.86, -.54): box((.375, .245, .022), (-.60, .56, z), IR, r=.003)
    # ---- the bed: planks with iron strips between them
    n = 9; pw = 2 * w / n; zm, ln = (z0 + z1) / 2, z1 - z0; WD = ['#8f7450', '#83694a', '#99805c', '#7b6346']
    def grain(base, i, e0, e1, ax=2):
        def f(p, n_): t = (p[ax] - e0) / (e1 - e0); k = .80 + .24 * smooth(0, .10, t) * smooth(0, .10, 1 - t) + .10 * (rnd(int(t * 7) + i * 13, 2) - .5) + .06 * (rnd(i, 5) - .5); return shade(base, k)
        return f
    for i in range(n):
        x = -w + (i + .5) * pw; m = M('matte', grain(WD[(i * 5 + 1) % 4], i, z0, z1)); zz = [z1 - .004, *[lerp(z1, z0, t) for t in (.12, .3, .5, .7, .88)], z0 + .004 + .012 * rnd(i, 7)]; sweep([(x, y0 - .0175, z) for z in zz], [(-pw / 2 + .006, -.0165), (pw / 2 - .006, -.0165), (pw / 2 - .006, .0135), (pw / 2 - .010, .0165), (-pw / 2 + .010, .0165), (-pw / 2 + .006, .0135)], m, out=(1, 0, 0), sharp=30)
        if i: xs = -w + i * pw; box((.030, .005, ln - .05), (xs, y0 + .001, zm), M('metal', '#8b8378'), r=.0015); [cyl(.007, .004, (xs, y0 + .0045, z), M('metal', '#6e675d'), seg=6, r=.001) for z in span(z0 + .12, z1 - .12, 4)]
    skin(lambda u, v: [(1 - 2 * u) * w, y0 - .036, lerp(z0, z1, v)], 1, 1, (0, -1, 0), M('matte', '#5a4630'))
    for z in (z0 + .10, -1.9, zm, -.95, z1 - .10): sweep([(-w - .02, y0 - .072, z), (w + .02, y0 - .072, z)], [(-.036, -.022), (-.030, -.022), (-.030, .016), (.030, .016), (.030, -.022), (.036, -.022), (.036, .022), (-.036, .022)], IR, out=(0, 1, 0), sharp=30)
    with half():
        def side(u, v): z, y = lerp(z1, z0, u), lerp(y0 - .035, top, v); g_ = math.exp(-((v - .515) / .022) ** 2); q = max(0, 1 - ((abs((v - .515)) - .24) / .19) ** 2); return [w + .034 + .010 * (1 - (2 * v - 1) ** 8) - .012 * g_, y, z]
        sheet(side, [0, .01, .25, .5, .75, .99, 1], [0, .03, .10, .3, .46, .49, .515, .54, .57, .75, .93, .97, 1], (1, 0, 0), M('paint', '#ffffff', 'bedL'), deep=.010, back=None)
        for j, (a, e) in enumerate(((y0 + .004, y0 + .172), (y0 + .180, top - .004))): m = M('matte', grain(WD[j * 2 + 1], 31 + j, z0, z1)); sweep([(w + .015, (a + e) / 2, z) for z in [z1 - .004, *[lerp(z1, z0, t) for t in (.15, .35, .6, .85)], z0 + .006]], round_rect(.026, e - a, .005, 1), m, out=(1, 0, 0), sharp=30)
        sweep([(w + .022, top + .004, z0 + .012), (w + .022, top + .004, z1 - .004)], [(-.030, -.012), (-.026, -.012), (-.026, .003), (.030, .003), (.030, -.026), (.034, -.026), (.034, .007), (-.030, .007)], M('metal', '#8a8073'), out=(1, 0, 0), sharp=30)
        for z in (z0 + .12, -1.75, -1.1, z1 - .10):                       # iron stakes in their pockets
            sweep([(w + .046, y0 - .11, z), (w + .046, top + .012, z)], [(-.012, -.029), (.010, -.029), (.014, -.025), (.014, .025), (.010, .029), (-.012, .029)], M('part', '#2f2a27'), out=(1, 0, 0), sharp=50); box((.036, .055, .078), (w + .044, y0 - .068, z), IR, r=.004)
            for y in (y0 + .09, y0 + .27): lathe([(.013, 0), (.012, .004), (.007, .007), (.001, .008)], (w + .060, y, z), M('metal', '#7b7267'), 'x', seg=8)
        for z in (-1.42, -.78, -2.06): tube([(w + .044, y0 - .008, z + .03), (w + .064, y0 - .012, z + .028), (w + .070, y0 - .040, z), (w + .064, y0 - .012, z - .028), (w + .044, y0 - .008, z - .03)], .006, M('metal', '#8a8073'), seg=6, res=3)      # hooks for ropes
        box((.05, .32, .05), (w - .012 + .02, y0 + .19, z0 + .020), IR, r=.004)
    # the front wall of the bed, higher than its sides, with a slatted guard
    yh = top + .12; sheet(lambda u, v: [(1 - 2 * u) * (w + .03), lerp(y0 - .03, yh, v), z1 + .030 + .008 * (1 - (2 * v - 1) ** 8) - .011 * math.exp(-((v - .5) / .025) ** 2)], [0, .01, .25, .5, .75, .99, 1], [0, .04, .2, .44, .48, .5, .52, .56, .8, .96, 1], (0, 0, 1), M('paint', '#ffffff', 'headboard'), deep=.010)
    for j in range(3): a = lerp(y0 + .004, yh, j / 3); m = M('matte', grain(WD[(j * 3 + 2) % 4], 51 + j, -w, w, 0)); sweep([(x, a + (yh - y0) / 6 - .003, z1 + .012) for x in (-w + .01, -w * .6, 0, w * .6, w - .01)], round_rect(.026, (yh - y0) / 3 - .008, .005, 1), m, out=(0, 0, 1), sharp=30)
    sweep([(-w - .03, yh + .004, z1 + .02), (w + .03, yh + .004, z1 + .02)], round_rect(.046, .012, .004, 1), M('metal', '#8a8073'), out=(0, 0, 1))
    for x in (-.80, -.27, .27, .80): box((.055, yh - y0 + .10, .014), (x, (yh + y0) / 2 - .04, z1 - .006), M('part', '#2f2a27'), r=.004)
    # the tail: an iron beam, round lamps in tin cups, the plate
    sweep([(-w - .02, .762, z0 + .006), (w + .02, .762, z0 + .006)], [(-.050, .024), (-.050, -.024), (-.043, -.024), (-.043, .015), (.043, .015), (.043, -.024), (.050, -.024), (.050, .024)], IR, out=(0, 1, 0), sharp=30)
    with half(): lathe([(.001, .040), (.040, .038), (.062, .022), (.066, -.006)], (.76, .742, z0 - .030), M('part', '#332d2a'), 'z', seg=18)
    tail_lamp(s, [(k * .76, .742, .104, .104) for k in (1, -1)], rim=M('metal', '#8a8073')); number_plate(s, 'MUCKLE', x=.30, y=.752, w=.32, lift=.004)
    for x in (-.5, .55): box((.05, .12, .06), (x, .70, z0 + .03), IR, r=.005)
    # over the windscreen a tin peak against the sun
    zf = lambda q: s.roof(q * .9, 1); sheet(lambda u, v: (lambda p: [p[0] * (1 - .02 * v), p[1] + .012 - .030 * v - .03 * v * v, p[2] - .006 + .125 * v * (1 - .25 * abs(1 - 2 * u) ** 3)])(zf(1 - 2 * u)), [0, .03, .12, .3, .5, .7, .88, .97, 1], [0, .3, .7, 1], (0, 1, .3), PAINT(), r=.004, deep=.007, back=M('matte', '#6d655a'))
    with half():
        rod(v3(zf(.62)) + v3([0, -.030, .008]), v3(zf(.62)) + v3([0, -.020, .085]), .006, IR, 6); tube([(.56, H - .055 + a, z) for z, a in ((-.12, 0), (-.10, .055), (.36, .058), (.38, 0))], .010, M('metal', '#7f776b'), seg=8, res=3)
    # ---- what comes off
    door(s, 'doorL', vent=True, handle='lever', card='#5b4a3a')
    with at('doorL', 'frame'): zz = [z for z in span(dF['z0'] + .05, dF['z1'] - .05, 6)]; [sweep([(s.hw(z, y) + .001, y, z) for z in zz], [(-.008, -.013), (.002, -.010), (.006, 0), (.002, .010), (-.008, .013)], PAINT(), sharp=60) for y in (.50, .58)]
    lid(s, 'hood', liner='#6d5b49', crease=lambda q, t: .020 * (1 - smooth(.30, .50, abs(q))) * smooth(.02, .20, t) + .004 * math.exp(-(q / .03) ** 2))
    F_ = s.F
    with at('hood', 'frame', half=True):
        for i in range(6):                                              # louvres pressed into the lid
            z = lerp(F_['z0'], F_['z1'], .22 + i * .075); y = s.top(.50, z) + .004; box((.20, .004, .020), (.52, y + .001, z), M('matte', '#141110'), r=.001); sweep([(x, s.top(x, z) + .004 + .012 * (1 - ((x - .52) / .11) ** 4), z + .010) for x in span(.41, .63, 6)], [(-.008, -.016), (.002, -.014), (.004, .0), (.001, .012), (-.008, .014)], PAINT(), out=(0, 1, 0), sharp=60)
        z = F_['z1'] - .13; box((.05, .018, .045), (.655, s.top(.655, z) + .012, z), M('metal', '#8a8073'), r=.004); tube([(.66, s.top(.66, z) + .022, z - .012), (.705, s.top(.70, z) + .016, z - .010), (.715, s.top(.71, z) + .006, z)], .005, M('metal', '#8a8073'), seg=6, res=3)
    with at('hood'): z = F_['z1'] - .035; pad((.15, .018, .030), (0, s.top(0, z) + .014, z), M('metal', '#8a8073'), r=.45, n=2)
    X, Y, Z = s.S['trunk']['at']; W, HH, _ = s.S['trunk']['size']
    with at('trunk'):
        a, e = Y - HH / 2 + .008, Y + HH / 2 - .006; sheet(lambda u, v: [(2 * u - 1) * (W / 2 - .004), lerp(a, e, v), Z - .016 - .010 * (1 - (2 * v - 1) ** 8) + .010 * math.exp(-((v - .5) / .018) ** 2) * 0], [0, .008, .2, .5, .8, .992, 1], [0, .03, .1, .5, .9, .97, 1], (0, 0, -1), M('paint', '#ffffff', 'trunk'), deep=.012)
        for j in range(2): y = lerp(a, e, (j + .5) / 2); m = M('matte', grain(WD[j + 1], 71 + j, -W / 2, W / 2, 0)); sweep([(x, y, Z + .012) for x in (-W / 2 + .008, -.5, 0, .5, W / 2 - .008)], round_rect(.026, (e - a) / 2 - .006, .005, 1), m, out=(0, 0, 1), sharp=30)
        words('MUCKLE', .185, (0, Y + .002, Z - .0285), M('matte', '#dccba0'), .0035, rot=(0, 180, 0), bold=.0015); sweep([(-W / 2 + .002, e + .004, Z - .004), (W / 2 - .002, e + .004, Z - .004)], round_rect(.050, .012, .004, 1), M('metal', '#8a8073'), out=(0, 0, 1))
        for x in (-.62, .62):
            box((.060, HH - .012, .010), (x, Y, Z - .030), M('part', '#2f2a27'), r=.003); cyl(.017, .085, (x, a + .004, Z - .032), IR, 'x', seg=10); [lathe([(.013, 0), (.012, .004), (.007, .007), (.001, .008)], (x, y, Z - .035), M('metal', '#7b7267'), '-z', seg=8) for y in (Y - .10, Y + .10)]
        for k in (1, -1): cyl(.011, .045, (k * (W / 2 - .012), e - .06, Z - .004), M('metal', '#8a8073'), 'x', seg=8); tube([(k * (W / 2 - .07), e - .055, Z - .030), (k * (W / 2 - .07), e - .060, Z - .046), (k * (W / 2 - .05), e - .11, Z - .046), (k * (W / 2 - .07), e - .115, Z - .044), (k * (W / 2 - .085), e - .10, Z - .044), (k * (W / 2 - .075), e - .060, Z - .044)], .005, M('metal', '#8a8073'), seg=6, res=2)
    # one channel of iron, bored out, with two red hooks
    x, y, z = s.S['bumperF']['at']; w_, h, d_ = s.S['bumperF']['size']; BR = M('part', '#66564b')
    with at('bumperF'):
        zc = lambda x: -.035 * abs(x / (w_ / 2)) ** 3; xs = [w_ / 2 * q for q in (-1, -.9, -.75, -.5, 0, .5, .75, .9, 1)]; t = .012; sweep([(q, y, z + .035 + zc(q)) for q in xs], [(0, h / 2), (0, -h / 2), (-.085, -h / 2), (-.085, -h / 2 + t), (-t, -h / 2 + t), (-t, h / 2 - t), (-.085, h / 2 - t), (-.085, h / 2)][::-1], BR, out=(0, 0, 1), sharp=30)
        for q in (-.66, -.33, .33, .66): lathe([(.036, -.002), (.040, .003), (.034, .004), (.031, -.001)], (q, y, z + .036 + zc(q)), M('metal', '#7b7267'), 'z', seg=16); cyl(.032, .002, (q, y, z + .036 + zc(q)), M('matte', '#120f0e'), 'z', seg=16, r=0)
        for k in (1, -1):
            box((.05, .08, .012), (k * .16, y, z + .042), M('part', '#8f2a20'), r=.003); tube([(k * .16, y + .02, z + .045), (k * .16, y + .035, z + .085), (k * .16, y + .005, z + .112), (k * .16, y - .035, z + .098), (k * .16, y - .040, z + .070)], .011, M('part', '#a8322a'), seg=8, res=3, radii=[1.2, 1.1, 1.1, 1, .7])
            box((.055, .06, .12), (k * w_ * .2, y - .01, z - .015), IR, r=.004); [bolt((k * w_ * .2 + e, y + .055, z + .037), M('metal', '#7b7267'), .011, 'z') for e in (-.022, .022)]
    headlamp(s, 'lampL', .094, rim=M('plastic', '#2b2826')); mirror(s, 'box', '#26231f'); seat(s, 'seatL', 'bench', '#6a4b32', '#3f2e22', 5)


run()
