"""Bodies of the cars and the parts that come off them, modelled in Blender.   How to use it: the part "Cars" in tools/forge/README.md

Everything here is in the axes of the GAME: x to the left of the car, y up, z forward, ground at y = 0, metres. (forge.py alone uses Blender's.)
A car gets no picture: its corners carry colour and shade, and the game puts its own paint, rust and dirt on top. So paint, dents and holes go on working.
"""
import json, os, math, sys, time, zlib, base64
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy, bmesh
import forge as F
from forge import PI, TAU, sin, cos, bevel, apply, S

OUT = os.environ.get('FORGE_OUT') or F.REPO + '/src/art/bodies'
NUM = json.load(open(os.environ['FORGE_CARS']))                         # cardata.js and LOOK of cars.js, written by run.mjs
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0., b=1.: a if x < a else b if x > b else x
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def v3(p): return np.array(p, float)
def unit(v): l = float(np.linalg.norm(v)); return v / l if l > 1e-12 else v * 0
def span(a, b, n): return [lerp(a, b, i / n) for i in range(n + 1)]
def shade(c, k): return '#' + ''.join('%02x' % int(clamp(int(c[i:i + 2], 16) * k, 0, 255)) for i in (1, 3, 5))


def curve(pts):
    """a smooth line through [(x, y), ...], flat beyond its ends (the same as in cars.js)"""
    P = [tuple(p) for p in pts]; n = len(P)
    def f(x):
        if x <= P[0][0]: return P[0][1]
        if x >= P[-1][0]: return P[-1][1]
        i = 0
        while x > P[i + 1][0]: i += 1
        h = P[i + 1][0] - P[i][0]; t = (x - P[i][0]) / h; d = (P[i + 1][1] - P[i][1]) / h
        m0 = (d + (P[i][1] - P[i - 1][1]) / (P[i][0] - P[i - 1][0])) / 2 if i else d; m1 = (d + (P[i + 2][1] - P[i + 1][1]) / (P[i + 2][0] - P[i + 1][0])) / 2 if i < n - 2 else d
        a = t * t; b = a * t; return (2 * b - 3 * a + 1) * P[i][1] + (b - 2 * a + t) * h * m0 + (3 * a - 2 * b) * P[i + 1][1] + (b - a) * h * m1
    return f


# ------------------------------------------------------------------ what a piece belongs to
class at:
    """with at('doorL'): ...            part: 'shell' or the slot of a part. name: the mesh it ends up in (paint: the zone, as in cars.js). half=True: only the left side is modelled, the right one is its mirror image"""
    def __init__(s, part=None, name=None, half=None): s.n = (part, name, half)
    def __enter__(s): s.old = (CUR.part, CUR.name, CUR.half); p, n, h = s.n; CUR.part = p or CUR.part; CUR.name = n if n is not None else CUR.name; CUR.half = CUR.half if h is None else h
    def __exit__(s, *a): CUR.part, CUR.name, CUR.half = s.old
class CUR: part = 'shell'; name = None; half = False
half = lambda: at(half=True)
MATS = {}; BINS = {}
USUAL = {'paint': 'frame', 'matte': 'body', 'metal': 'trim', 'chrome': 'trim', 'rubber': 'rubber', 'plastic': 'plastic', 'leather': 'leather', 'cloth': 'cloth', 'plaid': 'plaid', 'cord': 'cord', 'carpet': 'carpet', 'wood': 'wood', 'part': 'iron', 'glass': 'windows', 'glow': 'glow'}


def M(kind, color='#ffffff', name=None):
    """a surface. kind: paint (colour of the car; '#ffffff' = as it is) | leather (grain, creases) | cloth (herringbone wool) | plaid (checked) | cord (ribbed velvet) | carpet (loops) | wood (varnished) | matte (painted iron, tin) | plastic (vinyl, leather, bakelite) | part (castings, dirty iron) | metal (chrome, bright steel) | rubber | glass | glow. color may be f(p, n) -> '#rrggbb'"""
    if kind == 'metal' and color == CHROME: kind = 'chrome'
    k = (kind, color if isinstance(color, str) else id(color), name)
    if k not in MATS: m = bpy.data.materials.new(kind); m['k'] = len(MATS); MATS[k] = (m, kind, color, name); BYK[m['k']] = MATS[k]
    return MATS[k][0]
BYK = {}
PAINT = lambda k=1., name=None: M('paint', '#ffffff' if k == 1 else shade('#ffffff', k), name)


def _bin(kind, name): return BINS.setdefault((CUR.part, name or CUR.name or USUAL[kind], kind, bool(CUR.half)), [])


def _raw(P, N, I, mat, UV=None):
    """triangles that are finished: points, normals, corner numbers"""
    m, kind, color, name = BYK[mat['k']]; P = np.asarray(P, float); N = np.asarray(N, float)
    if callable(color): C = np.array([F.lin(color(p, n)) for p, n in zip(P, N)])
    else: C = np.tile(np.array(F.lin(color)), (len(P), 1))
    _bin(kind, name).append((P, N, C, np.asarray(UV, float) if UV is not None else None, np.asarray(I, int).reshape(-1, 3)))


def take(o, mat=None):
    """an object of Blender (its axes) goes into the car. All shapes below end here"""
    mat = mat or o.data.materials[0]; apply(o); me = o.data; me.set_sharp_from_angle(angle=math.radians(o.get('sharp', 42)))
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; t = o.modifiers.new('t', 'TRIANGULATE'); t.keep_custom_normals = True; apply(o); me = o.data; nl = len(me.loops)
    P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); L = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', L); Q = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', Q); fl = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
    P = fl(P.reshape(-1, 3))[L]; Q = fl(Q.reshape(-1, 3)); _raw(P, Q, np.arange(nl), mat); bpy.data.objects.remove(o); return P


def g(p): return (p[0], -p[2], p[1])                                    # a point of the game in Blender
def turn(o, at_=(0, 0, 0), rot=(0, 0, 0)):
    """turns (degrees about the game's x, y, z) and moves"""
    from mathutils import Matrix, Euler
    R = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); E = Euler([math.radians(a) for a in rot]).to_matrix(); apply(o); o.matrix_basis = Matrix.Translation(g(at_)) @ (R @ E @ R.inverted()).to_4x4(); return o


# ------------------------------------------------------------------ shapes. size (x, y, z), at: middle, rot: degrees about x, y, z of the game
def box(size, at_, mat, rot=(0, 0, 0), r=.004, seg=1, taper=1.): return take(turn(F.boxy((size[0], size[2], size[1]), mat=mat, r=min(r, min(size) * .45), seg=seg, taper=taper), at_, rot))
def pad(size, at_, mat, rot=(0, 0, 0), r=.35, n=2, puff=0., bend=None):
    """a stuffed or moulded lump: r 0 = box, 1 = egg. puff: how much its faces swell (metres). bend: f(Vector in the game's axes, before it is turned) -> Vector"""
    o = F.boxy((size[0], size[2], size[1]), mat=mat, r=0, cut=n + 1); h = (size[0] / 2, size[2] / 2, size[1] / 2); k = 2 + 14 * (1 - r) ** 2
    def f(v):
        q = [v[i] / h[i] for i in range(3)]; m = max(map(abs, q)); l = sum(abs(a) ** k for a in q) ** (1 / k) or 1; q = [a * m / l for a in q]; s = [(1 - q[(i + 1) % 3] ** 2) * (1 - q[(i + 2) % 3] ** 2) * puff * (1 if q[i] > 0 else -1) * (abs(q[i]) > .6) for i in range(3)]; p = Vector([q[i] * h[i] + s[i] for i in range(3)])
        if bend: b = bend(Vector((p.x, p.z, -p.y))); p = Vector((b[0], -b[2], b[1]))
        return p
    F.warp(o, f); o['sharp'] = 60; return take(turn(o, at_, rot))
def few(o, *a, **k): old = F.round_; F.round_ = lambda n, r, low=8: n; q = o(*a, **k); F.round_ = old; return q      # as many sides as asked for, not as many as forge.py thinks a thing in the hand needs
def cyl(rad, h, at_, mat, axis='y', rot=None, top=None, r=.002, seg=16): return take(turn(few(F.cyl, rad, h, mat=mat, top=top, r=r, seg=seg, bseg=1), at_, rot or {'y': (0, 0, 0), 'x': (0, 0, -90), 'z': (90, 0, 0)}[axis]))
def lathe(pts, at_, mat, axis='y', rot=None, seg=20, smooth_=35): return take(turn(few(F.lathe, pts, mat=mat, seg=seg, smooth=smooth_), at_, rot or {'y': (0, 0, 0), 'x': (0, 0, -90), 'z': (90, 0, 0), '-z': (-90, 0, 0)}[axis]))
def ball(rad, at_, mat, scale=(1, 1, 1), seg=14): return take(turn(few(F.ball, rad, mat=mat, scale=(scale[0], scale[2], scale[1]), seg=seg, rings=max(6, seg // 2)), at_))
def ring(R, r, at_, mat, axis='y', rot=None, seg=24, n=6): return take(turn(few(F.torus, R, r, mat=mat, seg=seg, n=n), at_, rot or {'y': (0, 0, 0), 'x': (0, 0, -90), 'z': (90, 0, 0)}[axis]))
def tube(pts, rad, mat, seg=8, res=5, closed=False, smooth_=True, radii=None): return take(few(F.tube, [g(p) for p in pts], rad, mat, seg=seg, res=min(res, 4) if len(pts) < 9 else 1, closed=closed, smooth=smooth_, radii=radii))
def rod(a, b, rad, mat, seg=8): return tube([a, b], rad, mat, seg=seg, res=1, smooth_=False)
def plate(pts, t, at_, mat, rot=(0, 0, 0), r=.0015, holes=()): return take(turn(F.slab([(x, y) for x, y in pts], t, mat=mat, axis='y', r=r, holes=holes), at_, rot))      # an outline (x, y) seen from the front of the car, t thick
def bolt(p, mat, rad=.008, axis='y'): return cyl(rad, rad * 1.1, p, mat, axis, seg=6, r=rad * .12)
def round_rect(w, h, r, n=4): return [(sx * (w / 2 - r) + r * cos(a), sy * (h / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, PI * 1.5)) for a in span(a0, a0 + PI / 2, n)]
def mesh(verts, faces, mat, sharp=40):
    """any mesh: points of the game and faces"""
    bm = bmesh.new(); vs = [bm.verts.new(g(v)) for v in verts]
    for f in faces:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    return take(F._obj(bm, mat, (0, 0, 0), (0, 0, 0), sharp))


def sweep(path, sec, mat, out=(1, 0, 0), closed=False, sharp=40, caps=True):
    """a profile pulled along a path. sec: [(a, b), ...], a towards `out` (a vector or f(i, p)), b square to it and to the path. Drawn as given, so give it rounded corners (round_rect)"""
    P = [v3(p) for p in path]; n = len(P); m = len(sec); V = []; fs = []
    for i, p in enumerate(P):
        a = P[(i - 1) % n] if closed or i else p; b = P[(i + 1) % n] if closed or i < n - 1 else p; t = unit(b - a); d1, d2 = unit(p - a) if i or closed else t, unit(b - p) if i < n - 1 or closed else t; o = v3(out(i, p) if callable(out) else out); o = unit(o - t * o.dot(t)); s = np.cross(t, o); k = 1 / max(.5, float(t.dot(d1 if np.any(d1) else t)))
        q = unit(d2 - d1); V += [p + o * x * (1 + (k - 1) * abs(o.dot(q))) + s * y * (1 + (k - 1) * abs(s.dot(q))) for x, y in sec]
    for i in range(n if closed else n - 1):
        for j in range(m): a, b = i * m, (i + 1) % n * m; fs.append([a + j, a + (j + 1) % m, b + (j + 1) % m, b + j])
    if caps and not closed: fs += [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    return mesh(V, fs, mat, sharp)


def sheet(f, us, vs, out, mat, r=.0045, deep=.02, back=None, hem=True, eps=1e-3, hole=None):
    """Pressed metal: the surface f(u, v) -> (x, y, z), u and v 0..1, seen from `out` (a vector or f(p)). Its edge is rolled over with radius r and goes `deep` inwards. back: surface of the inner side (None: open)
    hole: (u0, u1, v0, v1), left open; put these numbers into us and vs as well
    us, vs: numbers of steps or lists. Its shading is exact however coarse it is, so spend corners only where it bends"""
    us = span(0, 1, us) if isinstance(us, int) else list(us); vs = span(0, 1, vs) if isinstance(vs, int) else list(vs); nu, nv = len(us), len(vs); q = lambda u, v: v3(f(u, v)); P = np.empty((nv, nu, 3)); N = np.empty((nv, nu, 3)); DU = np.empty((nv, nu, 3)); DV = np.empty((nv, nu, 3))
    for j, v in enumerate(vs):
        for i, u in enumerate(us):
            P[j, i] = q(u, v); du = q(min(1, u + eps), v) - q(max(0, u - eps), v); dv = q(u, min(1, v + eps)) - q(u, max(0, v - eps)); DU[j, i] = unit(du); DV[j, i] = unit(dv); N[j, i] = unit(np.cross(du, dv))
    bad = np.linalg.norm(N, axis=2) < .5
    s = sum(float(N[j, i].dot(v3(out(P[j, i]) if callable(out) else out))) for j in range(nv) for i in range(nu)); w = 1 if s >= 0 else -1; N *= w
    for j, i in zip(*np.nonzero(bad)): N[j, i] = N[min(max(j, 1), nv - 2) if nv > 2 else j, min(max(i, 1), nu - 2) if nu > 2 else i]
    quad = lambda a, b, c, d: [a, b, c, a, c, d] if w > 0 else [a, c, b, a, d, c]; idx = lambda j, i: j * nu + i; I = []; UV = [(u, v) for v in vs for u in us]
    loop = [(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] + [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)]
    P0 = P.copy(); R = []
    if hem:
        for j, i in loop:
            e = np.zeros(3); c = 0
            if i == 0: e -= DU[j, i]; c += 1
            if i == nu - 1: e += DU[j, i]; c += 1
            if j == 0: e -= DV[j, i]; c += 1
            if j == nv - 1: e += DV[j, i]; c += 1
            n = N[j, i]; e = unit(e - n * e.dot(n)); R.append((e, 1.3 if c > 1 else 1.)); P0[j, i] = P[j, i] - e * r * R[-1][1]
    for j in range(nv - 1):
        for i in range(nu - 1):
            if hole and hole[0] < (us[i] + us[i + 1]) / 2 < hole[1] and hole[2] < (vs[j] + vs[j + 1]) / 2 < hole[3]: continue
            I += quad(idx(j, i), idx(j, i + 1), idx(j + 1, i + 1), idx(j + 1, i))
    A = [P0.reshape(-1, 3)]; B = [N.reshape(-1, 3)]; m = len(loop); top = nu * nv; prev = [idx(*l) for l in loop]
    if hem:
        for o, d, a in ((sin(PI / 4) - 1, 1 - cos(PI / 4), PI / 4), (0, 1, PI / 2), (0, deep / r, PI / 2)):
            A.append(np.array([P[l] + e * r * k * o - N[l] * r * d for l, (e, k) in zip(loop, R)])); B.append(np.array([unit(N[l] * cos(a) + e * sin(a)) for l, (e, k) in zip(loop, R)])); UV += [(us[i], vs[j]) for j, i in loop]; cur = list(range(top, top + m)); top += m
            for k in range(m): k2 = (k + 1) % m; I += quad(prev[k], cur[k], cur[k2], prev[k2])
            prev = cur
    _raw(np.concatenate(A), np.concatenate(B), I, mat, UV)
    if back is not None:
        J = []
        for j in range(nv - 1):
            for i in range(nu - 1): J += quad(idx(j, i), idx(j + 1, i), idx(j + 1, i + 1), idx(j, i + 1))
        _raw((P0 - N * (deep - .001)).reshape(-1, 3), -N.reshape(-1, 3), J, back)
    return f


def skin(f, us, vs, out, mat): return sheet(f, us, vs, out, mat, hem=False)      # the bare surface: glass, prints, linings


# ------------------------------------------------------------------ the shape of one car: functions of z and y that every panel is cut from, so that shell, doors and lids always meet
class Form:
    """hw(z, y): half width of the skin below the waist.  up(z, y): of the windows and pillars.  ft(z): height of the upper edge (bonnet, waist, boot).  top(x, z): the upper side.  zA(y), zR(y): where windscreen and rear window stand
    The numbers come from CARS and LOOK. Give others by name: Form('mallow', plan=[...], swage=[(y, depth, width), ...], corner=.10, flare=.02, roll=2.4)"""
    def __init__(s, id, **o):
        c = NUM['cars'][id]; k = {**NUM['look'][id], **o}; s.id, s.c, s.k = id, c, k; s.S = c['slots']; s.H, s.belt = c['H'], c['belt']; s.clear = c['clear']; s.sill = s.clear + .06; c0, c1 = c['cabin']; s.zc = c1; s.zw = c1 - c['rake'][1]; s.zd = k.get('zd', c0); s.zb = k.get('zb', c0 + c['rake'][0]); s.floor = k['floor']; s.drop = k['drop']; s.crown = k['crown']
        L = [dict(n=n, z0=q['at'][2] - q['size'][2] / 2, z1=q['at'][2] + q['size'][2] / 2, w=q['size'][0] / 2) for n in ('hood', 'trunk') if (q := s.S.get(n)) and q['size'][1] < .1]; s.F = next((l for l in L if l['z0'] + l['z1'] > 0), None); s.B = next((l for l in L if l['z0'] + l['z1'] < 0), None)
        s.zf = k.get('zf', s.F['z1'] + .008 if s.F else k['plan'][-1][0]); s.zr = k.get('zr', s.B['z0'] - .008 if s.B else k['plan'][0][0]); s.plan, s.tF, s.tR = curve(k['plan']), curve(k['topF']), curve(k['topR']); s.mid = lerp(s.clear, s.belt, .5); s.lean = c['tuck'] / 2
        s.arches = [(a[1], c['wheelR'], c['wheelR'] + k.get('arch', .065)) for a in c['axles'] if not (len(a) > 2 and a[2] == 0)]; s.corner = k.get('corner', .10); s.round_ = k.get('round', .55); s.flare = k.get('flare', .012); s.flareW = k.get('flareW', .16); s.swage = k.get('swage', []); s.roll = k.get('roll', 2.2); s.yg = s.H - k.get('gutter', .10); s.more = k.get('more')
        fa, fb = s.tF(c1), s.tR(s.zd); qz = (c1 - s.zd) * .3; s.sh = curve([(s.zd, fb), (s.zd + qz, s.belt), (c1 - qz, s.belt), (c1, fa)])
        s.doors = {n: sorted([dict(z0=d[0], z1=d[1], top=(d[2] if len(d) > 2 else {}).get('top') or s.H - .12, slide=(d[2] if len(d) > 2 else {}).get('slide'), only=(d[2] if len(d) > 2 else {}).get('only'), slot='door' + ('B' if i else '') + n) for i, d in enumerate(c.get('doors') or []) if not (d[2] if len(d) > 2 else {}).get('only') or d[2]['only'] == n], key=lambda d: -d['z1']) for n in 'LR'}
        s.trim, s.trim2, s.dashC = k['trim'], k['trim2'], k['dashC']; s.dashTop = k.get('dashTop') or shade(s.dashC, .7)
    def hw(s, z, y):
        k = s.k; w = s.plan(z) - (k['tuckIn'] * ((s.mid - y) / (s.mid - s.clear)) ** 2 if y < s.mid else k['barrel'] * clamp((y - s.mid) / (s.belt - s.mid)) ** 2)
        for e in (s.zf - z, z - s.zr):                                  # the corners of the car are round, seen from above
            if s.corner and e < s.corner: t = clamp(1 - e / s.corner); w -= s.corner * s.round_ * (1 - math.sqrt(max(0, 1 - t * t)))
        for sw in s.swage:                                              # pressed lines along the side: (y or f(z), depth, width), depth > 0 stands out, sharp above and soft below
            yy, d, b = sw[:3]; yy = yy(z) if callable(yy) else yy; e = (y - yy) / b
            if -1 < e < .35: w += d * (smooth(-1, 0, e) if e <= 0 else 1 - smooth(0, .35, e))
        for az, ay, r in s.arches:
            d = math.hypot(z - az, max(0, y - ay)) - r
            if s.flare and -.02 < d < s.flareW and y < s.ft(z): w += s.flare * (1 - smooth(0, s.flareW, max(0, d)))
        return w + (s.more(z, y) if s.more else 0)
    def ft(s, z): return s.tF(z) if z >= s.zc else s.tR(z) if z <= s.zd else s.sh(z)
    def ys(s, z): return s.ft(z) - s.drop                               # where the side starts to roll over
    def xt(s, z): return s.hw(z, s.ys(z))
    def hx(s, z):
        w = s.xt(z) - s.k.get('sill_', .045)
        if z > (s.zc + s.c['cabin'][0]) / 2: return lerp(w, min(s.F['w'] + .008, w - .01), smooth(s.zc - .06, s.F['z0'], z)) if s.F else w - .04
        return lerp(w, min(s.B['w'] + .008, w - .01), smooth(s.zd + .06, s.B['z1'], z)) if s.B else w
    def edge(s, z, a):
        """over the shoulder: a 0 (side) .. 1 (flat on top)"""
        h, w, t = s.hx(z), s.xt(z), a * PI / 2; n = 2 / s.roll; return h + (w - h) * abs(cos(t)) ** n, s.ys(z) + s.drop * abs(sin(t)) ** n
    def top(s, x, z):
        h, a = s.hx(z), abs(x)
        if a <= h: return s.ft(z) + s.crown * (1 - (a / h) ** 2)
        w = max(s.xt(z) - h, .01); return s.ys(z) + s.drop * max(0, 1 - clamp((a - h) / w) ** s.roll) ** (1 / s.roll)
    def up(s, z, y): return s.hw(z, s.belt) - lerp(.04, max(.05, s.lean), clamp((y - s.belt) / (s.H - s.belt)))
    def zA(s, y): y0 = s.ft(s.zc); return lerp(s.zc, s.zw, clamp((y - y0) / (s.H - .04 - y0), -.1, 1.05))
    def zR(s, y): y0 = s.ft(s.zd); return lerp(s.zd, s.zb, clamp((y - y0) / (s.H - .04 - y0), -.1, 1.05))
    def under(s, z, b=None):
        b = s.sill if b is None else b
        for az, ay, r in s.arches:
            d = abs(z - az)
            if d < r: b = max(b, ay + math.sqrt(r * r - d * d))
        return b
    def cols(s, z0, z1, step=.13):
        """steps along the side between z0 and z1, close together where an arch is"""
        n = max(2, math.ceil((z1 - z0) / step)); l = span(z0, z1, n) + [az + r * .9995 * cos(a) for az, _, r in s.arches for a in span(0, PI, 14)] + [e + q for e, q in ((s.zf, -.01), (s.zf, -.03), (s.zf, -.06), (s.zr, .01), (s.zr, .03), (s.zr, .06))]; l = sorted(z for z in l if z0 <= z <= z1); r = [z0]
        for z in l:
            if z - r[-1] > .016 and z1 - z > .016: r.append(z)
        return r + [z1]
    def _end(s, P, dir, ze):
        D = curve([(v, d) for d, v in reversed(P)]); low = s.k['low']; n = s.k.get('np', 3); m = s.k.get('nm', 1.6)
        def f(q, v): x0 = q * s.xt(ze); t = s.top(x0, ze); y = lerp(low, t, v); return [q * s.hw(ze, min(y, s.ys(ze))), y, ze + dir * D(v) * (1 - abs(q) ** n) ** (1 / m)]
        return f
    def nose(s, q, v): return s._end(s.k['nose'], 1, s.zf)(q, v)        # the front panel: q -1..1 across, v 0..1 upwards
    def tail(s, q, v): return s._end(s.k['tail'], -1, s.zr)(q, v)
    def on(s, end, x, y):
        """the point of the front ('nose') or rear ('tail') panel at x, y"""
        z = s.zf if end == 'nose' else s.zr; low = s.k['low']; v = clamp((y - low) / (s.top(x, z) - low)); q = clamp(x / s.hw(z, min(y, s.ys(z))), -1, 1); return getattr(s, end)(q, v)
    # roof: a -1..1 across, b 0 rear .. 1 front
    def roof(s, a, b):
        k = s.k; A = abs(a); zb, zf = s.zR(s.yg) - k.get('roofR', .015), s.zA(s.yg) + k.get('roofF', .02); bow = (1 - A ** 2.2); z = lerp(zb - k.get('bowR', .05) * bow, zf + k.get('bowF', .06) * bow, b); w = s.up(lerp(zb, zf, b), s.yg) + .008
        p = k.get('roofP', 2.8); q = k.get('roofQ', 2.); e = k.get('roofE', .68); return [math.copysign(w * A, a), s.yg + (s.H - s.yg) * max(0, 1 - A ** p) ** (1 / q) * (e + (1 - e) * (1 - abs(2 * b - 1) ** 3)), z]


sides = ((1, 'L'), (-1, 'R'))
DARK, IRON, CHROME, STEEL, RUBBER, PRIMER = '#1a1817', '#4b4542', '#dcd6c8', '#a9a49b', '#23201e', '#8a6a58'


# ------------------------------------------------------------------ pieces of a closed body. All of them draw the left side; call them inside `with half():`
def flank(s, name, z0, z1, back=PRIMER, deep=.02, top=True, rows=None, step=.13, low=None):
    """the side between two z lines, from the sill (or the arch) over the shoulder to the edge of the lid"""
    zs = s.cols(z0, z1, step); us = [(z1 - z) / (z1 - z0) for z in reversed(zs)]; cuts = sorted({*(rows or [0, .03, .1, .22, .36, .5, .64, .78, .9, 1])}); L = [e for sw in s.swage for e in ((sw[0](0) if callable(sw[0]) else sw[0]) + d * sw[2] for d in (-1, -.5, -.12, 0, .12, .35))]
    y0, y1 = s.sill, s.ys((z0 + z1) / 2); cuts = sorted({*cuts, *[round((y - y0) / (y1 - y0), 3) for y in L if .02 < (y - y0) / (y1 - y0) < .98]}); r = [cuts[0]]
    for c in cuts[1:]:
        if c - r[-1] > .012: r.append(c)
    T = .8 if top else 1.; vs = [c * T for c in r] + ([T + (1 - T) * a for a in (.12, .28, .5, .75, 1)] if top else [])
    def f(u, v):
        z = lerp(z1, z0, u); yt = s.ys(z); yb = min(s.under(z, low), yt - .02)
        if v <= T: y = lerp(yb, yt, v / T); return [s.hw(z, y), y, z]
        x, y = s.edge(z, (v - T) / (1 - T)); return [x, y, z]
    sheet(f, us, vs, lambda p: (.9, .45, 0), M('paint', _mud(s), name), deep=deep, back=M('matte', back) if back else None)


def _mud(s, amt=.30):
    """paint, a little browner towards the sills"""
    def c(p, n): m = amt * (1 - smooth(s.clear, s.clear + .28, p[1])); return '#%02x%02x%02x' % tuple(int(255 * (1 - m * k)) for k in (.20, .34, .48))
    return c


def arch(s, a, deep=.2, lip=.012, mat=None, lining='#3a332d'):
    """wheel house: a drum from the skin inwards, its inner wall, and the rolled lip outside. lip 0: none"""
    az, ay, r = a; xi = s.c['track'] / 2 - deep; base = min(ay, max(0, s.clear + .02)); A = [(1 + i) / 18 for i in range(17)]; U = [0, *A, 1] if ay - base > .002 else A
    def P(u, o=.003): k = clamp(u * 18 - 1, 0, 16) / 16 * PI; y = ay + sin(k) * (r + o); return (lerp(base, y, u * 18) if u < 1 / 18 else lerp(y, base, u * 18 - 17) if u > 17 / 18 else y), az + cos(k) * (r + o)      # below the axle its walls stand upright, in line with the edge of the side
    def drum(u, v): y, z = P(u); return [lerp(xi, s.hw(z, y) - .008, v), y, z]
    skin(drum, U, 2, lambda p: (0, min(0, ay - p[1]), az - p[2]), M('matte', lining)); skin(lambda u, v: [xi, lerp(base, P(u)[0], v), P(u)[1]], A, 1, (1, 0, 0), M('matte', lining)); skin(lambda u, v: [xi - .004, lerp(base, P(u)[0], v), P(u)[1]], A, 1, (-1, 0, 0), M('matte', PRIMER))
    skin(lambda u, v: (lambda y, z: [lerp(xi, s.hw(z, y) - .012, v), y, z])(*P(u, .008)), U, 1, lambda p: (0, max(0, p[1] - ay), p[2] - az), M('matte', PRIMER))
    if lip:
        pts = [(s.hw(az + cos(t) * r, ay + sin(t) * r) - .001, ay + sin(t) * r, az + cos(t) * r) for t in span(math.asin(clamp((s.sill - ay) / r, -1, 1)), PI - math.asin(clamp((s.sill - ay) / r, -1, 1)), 22)]
        sweep(pts, [(lip * x, .013 * y) for x, y in ((-.6, -.9), (.7, -.9), (1., -.4), (1., .3), (.6, .8), (-.6, 1.))], mat or PAINT(), sharp=60)


def rocker(s, z0, z1, mat=None):
    """the sill under the doors: a folded box, and the ledge one steps over"""
    x = lambda z: s.hw(z, s.sill); t = .005 if min(abs(s.clear + .074 - (s.floor - o)) for o in (.012, .0155)) < .003 else 0; Z = lambda u: lerp(z0 + .003, z1 - .003, u)      # t: its top goes down where the underside of the floor would lie in the same plane
    sweep([(x(z) - .030, s.clear + .035 - t / 2, z) for z in span(z0, z1, 6)], [(a * 1., b * 1.) for a, b in round_rect(.062, .078 - t, .016, 2)], mat or PAINT(.92)); sheet(lambda u, v: [lerp(x(Z(u)) - .012, x(Z(u)) - .17, v), s.clear + .088 + .006 * sin(v * PI), Z(u)], 5, 2, (0, 1, 0), M('part', '#6d655a'), deep=.03)
    for i in range(5): z = lerp(z0 + .06, z1 - .06, i / 4); box((.10, .004, .02), (x(z) - .085, s.clear + .097, z), M('metal', '#8d877c'), r=.001)


def post(s, za, zb, y0, y1, mat=None, n=5, wide=.0):
    """a pillar of sheet metal in the side: between the lines za(y) and zb(y), za < zb"""
    sheet(lambda u, v: [s.up(lerp(za(lerp(y0, y1, v)), zb(lerp(y0, y1, v)), u), lerp(y0, y1, v)) + wide, lerp(y0, y1, v), lerp(za(lerp(y0, y1, v)), zb(lerp(y0, y1, v)), u)], [0, .5, 1], n, (1, 0, 0), mat or PAINT(), r=.010, deep=.035, back=M('plastic', shade(s.trim2, .9)))


def pillarA(s, w=.052, d=.070, mat=None, y0=None):
    """the post beside the windscreen, from the cowl to the roof: round towards the wind"""
    ya = s.ft(s.zc) - .015 if y0 is None else y0; path = [(s.up(s.zA(y), max(y, s.belt)) - w * .42, y, s.zA(y) - d * .42) for y in span(ya, s.yg + .012, 6)]; sweep(path, round_rect(w, d, .017, 3), mat or PAINT()); inner = [(p[0] - w * .48, p[1], p[2] - .004) for p in path[1:-1]]; sweep(inner, round_rect(.014, d * .8, .005, 1), M('plastic', s.trim2))


def edges(s, zone, n=12):
    """the opening of windscreen or rear window: lower and upper edge as functions of q -1..1"""
    front = zone == 'windscreen'; d = 1 if front else -1; zOf = s.zA if front else s.zR; k = s.k; bow = k.get('bowG', .09 if front else .08); z0 = zOf(s.ft(s.zc if front else s.zd)) + d * .004; w0 = s.up(z0, s.belt) - .040
    def lo(q): z = z0 + d * bow * (1 - q * q); return v3([q * w0, s.top(q * w0, z) + .012, z])
    def hi(q): a = q * .925; p = s.roof(a, 1 if front else 0); return v3([p[0], p[1] - .024, p[2] - d * .020])
    return lo, hi, d


def screen(s, zone, lo=None, hi=None, d=None, belly=.02, chrome=True, seal=.015, shelf=True):
    """bent glass, its rubber seal with a bright strip in it. lo, hi: other edges than those of edges()"""
    if lo is None: lo, hi, d = edges(s, zone)
    f = lambda u, v: lerp(lo(u * 2 - 1), hi(u * 2 - 1), v) + v3([0, belly * .3, d * belly]) * (4 * v * (1 - v)) * (1 - (u * 2 - 1) ** 4)
    skin(f, 12, 5, (0, .4, d), M('glass', '#c2d8d4', zone)); E = [f(u, 0) for u in span(.012, .988, 14)] + [f(1, v) for v in (.03, .3, .6, .97)] + [f(u, 1) for u in span(.988, .012, 14)] + [f(0, v) for v in (.97, .6, .3, .03)]; c = f(.5, .5)
    nrm = lambda i, p: unit(v3([0, .55, d]) + v3([p[0] * .25, 0, 0])); sweep(E, [(seal * a, seal * b) for a, b in ((-.7, -.8), (.55, -.9), (.95, -.35), (.95, .35), (.55, .9), (-.7, .8))], M('rubber', RUBBER), out=nrm, closed=True, sharp=70)
    if chrome: sweep([p + nrm(0, p) * seal * .9 for p in E], [(-.0030, -.0045), (.0002, -.0045), (.0027, -.0032), (.0027, .0032), (.0002, .0045), (-.0030, .0045)], M('metal', CHROME), out=nrm, closed=True, sharp=70)
    return f


def roofpanel(s, liner='#cdd3d6', gutter=None, mid=None):
    """the roof with its lining, and the gutter over the doors"""
    A = [-1, -.997, -.985, -.96, -.91, -.82, -.68, -.45, -.2, 0, .2, .45, .68, .82, .91, .96, .985, .997, 1]; sheet(lambda u, v: s.roof(u * 2 - 1, v), [(a + 1) / 2 for a in A], [0, .02, .08, .25, .5, .75, .92, .98, 1], lambda p: (p[0], 1, 0), M('paint', '#ffffff', 'roof'), r=.006, deep=.020)
    def lin(u, v): p = s.roof((u * 2 - 1) * .965, lerp(.02, .98, v)); return [p[0], min(p[1], s.H - .022) - .024, p[2]]
    skin(lin, [(a + 1) / 2 for a in A[1:-1:2]], 8, (0, -1, 0), M(ins(s, 'roof', 'matte'), liner))
    Q = A[1:-1:2]
    def on(a, b): i = clamp(sum(q <= a for q in Q) - 1, 0, len(Q) - 2); t = (a - Q[i]) / (Q[i + 1] - Q[i]); j = min(7, int(b * 8)); g = [lerp(v3(lin((q + 1) / 2, j / 8)), v3(lin((q + 1) / 2, (j + 1) / 8)), b * 8 - j) for q in Q[i:i + 2]]; return lerp(g[0], g[1], t)      # a point on the lining as it is drawn, in flat pieces
    if gutter is not False:
        with half(): sweep([(s.roof(1, b)[0] + .004, s.yg - .002, s.roof(1, b)[2]) for b in span(0, 1, 14)], [(-.008, -.006), (.012, -.006), (.015, .004), (.012, .007), (.009, .0), (-.008, .001)], gutter or PAINT(.96), sharp=50)
    for i in range(1, 4): z = lerp(s.zb + .1, s.zw - .1, i / 4); b = (z - s.roof(0, 0)[2]) / (s.roof(0, 1)[2] - s.roof(0, 0)[2]); sweep([on(a, clamp(b)) - v3([0, .0026, 0]) for a in (-.93, -.82, -.45, 0, .45, .82, .93)], round_rect(.004, .010, .0018, 1), M('matte', shade(liner, .86)), out=(0, 1, 0))


def ends(s, nose=True, tail=True, valance=True):
    """front and rear panel, the aprons under them, and the strips before the windscreen and behind the rear window"""
    U = [(q + 1) / 2 for q in (-1, -.995, -.975, -.93, -.84, -.68, -.45, -.2, 0, .2, .45, .68, .84, .93, .975, .995, 1)]
    for want, name, dir, ze in ((nose, 'nose', 1, s.zf), (tail, 'tail', -1, s.zr)):
        if not want or name not in s.k: continue
        vs = sorted({0, 1, .03, .97, *[round(b, 3) for a, b in s.k[name]], *[round((a[1] + b[1]) / 2, 3) for a, b in zip(s.k[name], s.k[name][1:])]}); sheet(lambda u, v, n=name, d=dir: getattr(s, n)((u * 2 - 1) * d, v), U, vs, (0, .3, dir), M('paint', '#ffffff', name), back=M('matte', PRIMER), deep=.016)
        if valance: low = s.k['low']; sheet(lambda u, v, d=dir, z=ze: [(u * 2 - 1) * s.hw(z, low) * .965, lerp(s.clear + .05, low + .012, v), z + d * (.018 * (1 - (u * 2 - 1) ** 4) - .025 - .03 * (1 - v))], U[1:-1:2], 2, (0, 0, dir), M('matte', '#2b2725'), deep=.02)
    X = [(q + 1) / 2 for q in (-1, -.97, -.8, -.4, 0, .4, .8, .97, 1)]; strip = lambda a, b: sheet(lambda u, v: [(u * 2 - 1) * s.hx(lerp(a, b, v)) * .999, s.top((u * 2 - 1) * s.hx(lerp(a, b, v)) * .999, lerp(a, b, v)), lerp(a, b, v)], X, 1, (0, 1, 0), PAINT(), deep=.02)
    if s.F:
        strip(s.zc - .05, s.F['z0'] - .003)
        for i in range(-6, 7): x = i * .055; box((.036, .003, .010), (x, s.top(x, s.F['z0'] - .022) + .001, s.F['z0'] - .022), M('matte', '#141210'), r=.001)      # air for the heater
    if s.B and s.zd > s.B['z1']: strip(s.B['z1'] + .003, s.zd + .05)


def wipers(s, n=2, len_=.40, col=None):
    lo, hi, d = edges(s, 'windscreen'); f = lambda q, v: lerp(lo(q), hi(q), v) + v3([0, .006, .016 + .02 * 4 * v * (1 - v)])
    for i in range(n):
        q0 = lerp(-.45, .42, i / max(1, n - 1)) if n > 1 else 0; a = v3(lo(q0)) + v3([0, .002, .045]); b, c = f(q0 + .05, .07), f(clamp(q0 + .43, -.95, .95) if n > 1 else .8, .09); cyl(.011, .050, a - v3([0, .012, 0]), M('metal', col or STEEL), rot=(25, 0, 0)); tube([a + v3([0, .012, .004]), b, lerp(b, c, .5) + v3([0, .004, .004])], .0045, M('metal', col or STEEL), seg=6, res=3); rod(b, c, .0035, M('rubber', RUBBER), 5)


def underside(s, tank=True):
    """rails, cross members, axles, springs, exhaust hangers: what you see lying on your back"""
    c = s.c; y = min(s.clear + .05, s.floor - .0600); x = min(.36, c['W'] * .22); z0, z1 = s.zr + .1, s.zf - .08; I = M('part', '#55493f'); D = M('part', '#3b342f')
    with half():
        sweep([(x, y, z) for z in (z0, z1)], round_rect(.07, .08, .008, 1), I, caps=True)
        for n, z, *one in c['axles']:
            w, yy = c['track'] / 2 - .08, c['wheelR']
            if one and one[0] == 0: rod((.1, yy, z), (.1, yy + .36, z - .1), .022, I); continue
            lathe([(.001, -.028), (.085, -.026), (.085, .02), (.05, .034), (.03, .05)], (w, yy, z), D, 'x', seg=14); up_ = s.floor - .016 if s.zd - .03 < z < s.zc + .045 else 9; [ring(.045, .0085, (w - .18, yy + e, z), M('part', '#6a5f56'), seg=14, n=5) for e in (.06, .10, .14) if yy + e + .009 < up_]; h = min(yy + .23, up_) - yy - .01; h > .04 and cyl(.018, h, (w - .18, yy + .01 + h / 2, z), D, seg=8); tube([(.02, yy, z), (w, yy, z)], .034, D, seg=8, res=1, smooth_=False)
    for z in (z0 + .05, lerp(z0, z1, .36), lerp(z0, z1, .64), z1 - .05): box((x * 2, .055, .07), (0, y, z), I, r=.008, seg=1)
    for n, z, *one in c['axles']:
        if n in c['drive'] and not (one and one[0] == 0): ball(.10, (0, c['wheelR'], z), D, (1, .9, .95), 14)


def jamb(s, z, y0=None, y1=None, w=.07):
    """the post between two doors, below the waist"""
    y0 = s.sill if y0 is None else y0; y1 = s.belt - .02 if y1 is None else y1; box((.05, y1 - y0, w), (s.hw(z, (y0 + y1) / 2) - .10, (y0 + y1) / 2, z), M('part', '#7f6a5a'), r=.008); box((.02, .05, .03), (s.hw(z, .5) - .066, lerp(y0, y1, .62), z + .012), M('metal', STEEL), r=.003)


# ------------------------------------------------------------------ inside
# ------------------------------------------------------------------ the dashboard
# what each car is like inside: surfaces, and the kind of dashboard.   seat: the edges, insert: the middle, card: door linings, field: the field in them, strip: over the field, top: of the dashboard, roof, floor
INSIDE = {
    'mallow': dict(dash='metal', seat='leather', insert='leather', card='leather', field='leather', top='leather', roof='cloth', floor='carpet'),                                                   # family car of the fifties
    'pip': dict(dash='metal', seat='leather', insert='cloth', card='cloth', field='cloth', top='leather', roof='cloth', floor='carpet'),
    'limo': dict(dash='wood', seat='leather', insert='leather', card='leather', field='leather', strip='wood', top='leather', roof='cloth', floor='carpet'),                                         # hide and walnut
    'choir': dict(dash='wood', seat='leather', insert='plaid', card='wood', field='cloth', strip='wood', top='leather', roof='cloth', floor='rubber'),                                              # a coach: boards and plush
    'shiv': dict(dash='sport', seat='leather', insert='plaid', card='leather', field='plaid', top='leather', roof='cloth', floor='carpet'),
    'nettle': dict(dash='sport', seat='leather', insert='cloth', card='leather', field='cloth', top='leather', roof='cloth', floor='carpet'),
    'wattle': dict(dash='pad', seat='cloth', insert='plaid', card='cloth', field='plaid', top='plastic', roof='cloth', floor='carpet'),                                                             # holidays with children
    'muckle': dict(dash='metal', seat='leather', insert='leather', card='plastic', field='work', top='plastic', roof='plastic', floor='rubber'),                                                    # a farm truck: hosed out
    'drover': dict(dash='work', seat='plastic', insert='plaid', card='plastic', field='work', top='plastic', roof='plastic', floor='rubber'),
    'tusker': dict(dash='work', seat='cloth', insert='cloth', card='plastic', field='work', top='plastic', roof='plastic', floor='rubber'),                                                         # canvas, rubber, screws
    'pantry': dict(dash='pad', seat='plastic', insert='cloth', card='plastic', field='work', top='plastic', roof='plastic', floor='rubber'),
}
def ins(s, k, d='plastic'): return INSIDE.get(s.id, {}).get(k, d)
def grain(a='#6b4022', b='#a8703c'):
    """veneer: long streaks across the car"""
    def h(i, j): v = math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - math.floor(v)
    def n(x, y): i, j = math.floor(x), math.floor(y); f, k = x - i, y - j; f = f * f * (3 - 2 * f); return lerp(lerp(h(i, j), h(i + 1, j), f), lerp(h(i, j + 1), h(i + 1, j + 1), f), k)
    def c(p, _): t = clamp(.65 * n(p[0] * 5, p[1] * 85 + 2 * sin(p[0] * 6)) + .35 * n(p[0] * 22, p[1] * 190)); return '#' + ''.join('%02x' % int(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), t)) for i in (1, 3, 5))
    return c
def cluster(c):
    """the dials as cockpit() in cars.js puts them: middle, half width, half height, and local (x, y, towards the driver) -> the car"""
    D = c['dash']; w = {'speed': 1.18, 'rpm': .92}; L = [w.get(d, .62) for d in D['dials']]; n = sum(L) * 2 + .35 * (len(L) - 1); R = min(.058 if D.get('style') == 'slab' else .07, D['w'] / n); X0, Y0, Z0 = D['at']; ct, st = cos(D['tilt']), sin(D['tilt'])
    return X0, (R * n + .07) / 2, max(L) * R + .0425, lambda x, y, z: (X0 - x, Y0 + y * ct + z * st, Z0 + y * st - z * ct), (Y0, Z0, st, ct)
def binnacle(s, col=None, chrome=False, lip=.034, kind='plastic'):
    """the hood round the dials: grows out of the dashboard, its upper edge keeps the sun off"""
    x0, a, b, W, _ = cluster(s.c); m = M('plastic' if s.id in ('mallow', 'pip') else kind, col or s.dashTop); e = 5. if s.c['dash'].get('style') == 'slab' else 3.2; a += .008; b += .008; rows = [(.002, -.010, 0), (.018, -.008, .8), (.028, -.003, 1), (.029, .004, 1), (.022, .011, 1), (.0, .014, .6), (-.05, .017, 0), (-.13, .012, 0)]
    def ring_(u, k): t = u * TAU; c_, s_ = cos(t), sin(t); z, o, up = rows[k]; q = (abs(c_) ** e + abs(s_) ** e) ** (-1 / e); return W(c_ * q * (a + o), -.012 + s_ * q * (b + o), z + lip * up * smooth(-.35, .75, s_))
    def f(u, v): i = min(int(v * 7), 6); t = v * 7 - i; p, q = v3(ring_(u, i)), v3(ring_(u, i + 1)); return p + (q - p) * t
    mid = v3(W(0, -.012, 0)); us = [i / 40 for i in range(41)]
    sheet(f, us, [2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1], lambda p: v3(p) - mid, m, hem=False); sheet(f, us, [0, 1 / 7, 2 / 7], lambda p: mid - v3(p), M('plastic', shade(col or s.dashTop, .62)), hem=False)
    if chrome: tube([v3(ring_(u, 3)) for u in us[:-1]], .0035, M('metal', CHROME), seg=6, res=1, closed=True)


def dashboard(s, style='pad', yd=None, radio=True, glove=None, vents=True, clock=True, switches=0, wood=None):
    """one moulding from the windscreen to the knees. style: metal (pressed, in the colour of the car, about 1955) | wood (veneer between bright lines) | pad (stuffed, a sunk panel in it, about 1975). The dials get a hollow of their own"""
    c = s.c; zc = s.zc; yd = s.belt if yd is None else yd; hx = lambda z: min(s.up(z, s.belt), s.up(z, yd + .02)) - .038; H0 = hx(zc); x0, a, b, W, (Y0, Z0, st, ct) = cluster(c); work = style == 'work'; sport = style == 'sport'; pad_ = style in ('pad', 'work', 'sport'); CH = M('metal', CHROME); DK = M('plastic', DARK)
    sg = -math.copysign(1, c['helm']['at'][0] or 1); ym = yd - (.115 if pad_ else .121); off = abs(c['helm']['at'][0]) > .2; gx = sg * H0 * .60 if glove is None else glove; w = min(.36, c['W'] * .19); cx = 0 if off else gx * .5
    if off and radio:                                                   # beside the hood over the gearbox, or one would not see it
        gb = s.S.get('gearbox'); l_ = max(.105, (abs(gb['at'][0]) + gb['size'][0] / 2 + .017 if gb and abs(gb['at'][0]) < .2 else 0) + .008); cx = sg * (l_ + .106); l_ += .218; r_ = H0 - .155
        if not vents or r_ - l_ < .20: r_ = H0 - .035
        w = min(.34, r_ - l_ - .012); gx = sg * (l_ + w / 2 + .012) if glove is None else glove
    rx, ry = cx, ym      # the radio sits here, between the dials and the glove box
    top = [(zc + .03, max(yd, s.ft(zc) - .024)), (zc - .06, yd + .008), (zc - .15, yd + .011), (zc - .205, yd + .008), (zc - .238, yd - .002), (zc - .256, yd - .018), (zc - .262, yd - .036), (zc - .258, yd - .050), (zc - .246, yd - .058)]
    low = [(zc - .246, yd - .058), (zc - .238, yd - .066), (zc - .236, yd - .085), (zc - .235, yd - .115), (zc - .235, yd - .145), (zc - .238, yd - .160), (zc - .250, yd - .168), (zc - .255, yd - .182), (zc - .246, yd - .200), (zc - .215, yd - .214), (zc - .08, yd - .235)] if pad_ and not work else [(zc - .246, yd - .058), (zc - .2465, yd - .064), (zc - .247, yd - .085), (zc - .247, yd - .11), (zc - .247, yd - .14), (zc - .247, yd - .17), (zc - .247, yd - .196), (zc - .243, yd - .204), (zc - .225, yd - .212), (zc - .15, yd - .222), (zc - .08, yd - .235)] if work else [(zc - .246, yd - .058), (zc - .252, yd - .066), (zc - .259, yd - .085), (zc - .262, yd - .105), (zc - .262, yd - .130), (zc - .257, yd - .155), (zc - .246, yd - .178), (zc - .228, yd - .198), (zc - .200, yd - .212), (zc - .15, yd - .222), (zc - .08, yd - .235)]
    def hollow(p):                                                      # nothing may stand in front of the dials
        x, y, z = p; d = (y - Y0) * st - (z - Z0) * ct + .022; k = 1 - smooth(a + .028, a + .062, abs(x - x0)); low_ = smooth(Y0 - (b + .075) * ct - .05, Y0 - (b + .02) * ct, y); return (x, y - st * max(0, d) * k * low_, z + ct * max(0, d) * k * low_)
    def surf(P): n = len(P) - 1; return lambda q, t: hollow((q * H0, float(np.interp(t, range(n + 1), [p[1] for p in P])), float(np.interp(t, range(n + 1), [p[0] for p in P])) - .022 * (1 - q * q) * smooth(1, 4, t if P is top else 9)))
    Q = sorted({-1, -.985, *span(-.94, .94, 26), .985, 1, *[clamp((x0 + k * (a + o)) / H0, -1, 1) for k in (1, -1) for o in (0, .012, .025, .04, .057)]}); U = [(1 - q) / 2 for q in Q][::-1]
    def moulding(P, m, r, i0=0, i1=None, fine=1):
        f = surf(P); i1 = i1 or len(P) - 1; n = (i1 - i0) * fine; us, vs, hole = U, [i / n for i in range(n + 1)], None
        if radio and P is low and i0 == 0:
            t_ = lambda y: (float(np.interp(-y, [-p[1] for p in low], range(len(low)))) - i0) / (i1 - i0); hole = ((1 - (rx + .0985) / H0) / 2, (1 - (rx - .0985) / H0) / 2, t_(ry + .0345), t_(ry - .0345)); keep = lambda l, a, b: sorted({*[q for q in l if abs(q - a) > .004 and abs(q - b) > .004], a, b}); us, vs = keep(U, *hole[:2]), keep(vs, *hole[2:])
        sheet(lambda u, v: f(1 - 2 * u, lerp(i0, i1, v)), us, vs, (0, .5, -.6), m, r=r, deep=.012, hole=hole)
    T_ = M(ins(s, 'top'), s.dashTop); moulding(top, T_, .005); mat = {'metal': PAINT(.97), 'wood': M('wood', wood or '#7c4522'), 'pad': M('plastic', s.dashC), 'sport': M(ins(s, 'top'), s.dashC), 'work': M('part', s.dashC)}[style]
    if work: moulding(low, mat, .002, 0, 10)
    elif pad_: moulding(low, mat, .002, 0, 5, 2); moulding(low, T_, .002, 5, 10)
    else: moulding(low, mat, .002, 0, 8); moulding(low, M('plastic', shade(s.dashC, .8)), .002, 8, 10)
    F_ = surf(low); on = lambda x, y, o=0.: (lambda p: v3([p[0], y, p[2] - o]))(F_(x / H0, float(np.interp(-y, [-p[1] for p in low], range(len(low))))))      # a place on the panel, o in front of it
    seam = lambda m, y, r, o: sweep([on(q * H0 * .985, y, o) for q in Q[1:-1]], r, m, out=(0, 1, 0))
    if pad_:                                                            # a stitched edge
        f = surf(top); sweep([v3(f(q, 5.6)) + v3([0, .001, -.0012]) for q in Q[1:-1]], round_rect(.0022, .0022, .0008, 1), M('plastic', shade(s.dashTop, 1.55)), out=(0, 1, 0))
    else: seam(CH, yd - .070, round_rect(.007, .007, .003, 2), .001); seam(CH, yd - .176, round_rect(.006, .006, .0025, 2), .001)
    # what is on it, from the middle to the passenger
    free = lambda x, r: abs(x - x0) > a + .03 + r or yd - .12 < Y0 - (b + .075) * ct
    # the lid of the glove box: a dark seam, the lid proud of it, a lock
    lh = .070 if pad_ else .088; loop = round_rect(w, lh, .014, 3); sweep([on(gx + p, ym + q, .0005) for p, q in loop], round_rect(.004, .0045, .001, 1), M('matte', '#12100e'), out=(0, 0, -1), closed=True)
    sheet(lambda u, v: (lambda x, y: on(x, y, .004))(gx + (.5 - u) * (w - .010), ym + (v - .5) * (lh - .010)), 6, 4, (0, 0, -1), mat if not pad_ or work else M(ins(s, 'top'), shade(s.dashC, 1.16)), r=.003, deep=.006); lathe([(.001, .010), (.009, .009), (.012, .004), (.013, 0)], on(gx, ym + lh * .27, .003), CH, '-z', seg=14); box((.0025, .009, .002), on(gx, ym + lh * .27, .0135), M('matte', '#141210'), r=0)
    if not pad_: tube([on(gx - sg * w * .30 + t * w * .22, ym - lh * .18 + .010 * sin(t * 9) * (1 - t * .5), .006) for t in span(0, 1, 9)], .0016, CH, seg=5, res=2)      # a name in bright wire
    def knob(x, y, r=.011, col='#e2d6b8'): lathe([(.001, .020), (r * .8, .019), (r, .014), (r * .92, .006), (r * .55, .004), (r * .55, 0)], on(x, y), M('plastic', col), '-z', seg=14, smooth_=50); lathe([(r * 1.35, .001), (r * 1.25, .003), (r * .6, .003)], on(x, y), CH, '-z', seg=14)
    if radio:
        radio_slot(rx, ry, min(on(rx + a_ * .1, ry + b_ * .036)[2] for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)) - .001, bezel=DK if pad_ else CH)
    kx = cx + sg * (.160 if radio else .02)
    if clock and not work and abs(kx - gx) > w / 2 + .045:                           # it stopped long ago
        lathe([(.040, 0), (.041, .008), (.037, .013), (.033, .010), (.032, .004)], on(kx, ym), CH if not pad_ else DK, '-z', seg=26, smooth_=50); lathe([(.034, .004), (.001, .004)][::-1], on(kx, ym), M('plastic', '#efe4c6' if not pad_ else '#17191a'), '-z', seg=22); ink = M('matte', '#1a1714' if not pad_ else '#e4ddc8')
        skin(lambda u, v: on(kx + .033 * v * cos(u * TAU), ym + .033 * v * sin(u * TAU), .0045), 20, [.01, 1], (0, 0, -1), M('plastic', '#efe4c6' if not pad_ else '#17191a')); [box((.0022, .006, .001), on(kx + .027 * sin(i * PI / 6), ym + .027 * cos(i * PI / 6), .0055), ink, (0, 0, math.degrees(i * PI / 6)), r=0) for i in range(12)]
        for ang, l, t_ in ((130, .016, .0030), (262, .024, .0020)): r_ = math.radians(ang); box((t_, l, .001), on(kx + l * .45 * sin(r_), ym + l * .45 * cos(r_), .0065), ink, (0, 0, ang), r=0)
    if work:                                                            # a plain sheet of steel: screws, switches under a guard, two catches on the lid
        for x in span(-H0 * .95, H0 * .95, 9):
            for y in (yd - .072, yd - .190):
                if free(x, .01): lathe([(.001, .003), (.0045, .0025), (.0055, 0)], on(x, y), M('metal', STEEL), '-z', seg=8)
        for k in (1, -1): box((.016, .024, .008), on(gx + k * w * .36, ym + lh * .30, .006), M('metal', STEEL), r=.002)
        for i in range(4):
            x = cx - sg * (.115 if radio else -.02) - sg * i * .034
            if abs(x - x0) < a + .02 + .012 and i: continue
            lathe([(.010, 0), (.010, .003), (.006, .004)], on(x, ym), M('metal', STEEL), '-z', seg=10); rod(on(x, ym, .003), on(x, ym + (.010 if i % 2 else -.010), .021), .0032, M('metal', '#c9c2b0'), 7); box((.020, .006, .001), on(x, ym - .026, .001), M('matte', '#d8d0b8'), r=0)
    if switches:
        for i in range(switches): x = cx - (i - (switches - 1) / 2) * .036 + (sg * (.125 + (switches - 1) * .018) if radio else 0); box((.026, .038, .006), on(x, ym, .002), DK, r=.002); box((.017, .024, .012), on(x, ym + .002, .008), M('plastic', '#cfcac0' if i % 3 else '#b8402a'), (14 if i % 2 else -14, 0, 0), r=.002)
    # knobs to pull, on the driver's side of the wheel and beside the radio; an ashtray
    for x in [x0 + k * (a + o) for k, o in ((1, .085), (-1, .085), (-1, .125))]:
        if abs(x) < H0 - .06 and abs(x - cx) > (.12 if radio else .05 + switches * .02) and abs(x - kx) > .07 and abs(x - gx) > w / 2 + .03: knob(x, ym, .0095, '#26221f' if pad_ else '#e2d6b8')
    if vents:
        for k in (1, -1):
            vx = k * (H0 - .080)
            if radio and abs(vx - gx) < w / 2 + .06: continue
            if not free(vx, .06): continue
            if pad_:
                box((.108, .058, .008), on(vx, ym, .002), DK, r=.006, seg=2); box((.092, .044, .004), on(vx, ym, .0055), M('matte', '#080808'), r=0); [box((.092, .003, .012), on(vx, ym - .016 + i * .0107, .007), M('plastic', '#4a4540'), (24, 0, 0), r=0) for i in range(4)]; box((.010, .012, .010), on(vx, ym, .013), M('plastic', '#6a645c'), r=.002)
            else:
                lathe([(.036, 0), (.037, .008), (.033, .012), (.029, .008), (.028, .001)], on(vx, ym), CH, '-z', seg=22, smooth_=50); skin(lambda u, v: on(vx + .029 * v * cos(u * TAU), ym + .029 * v * sin(u * TAU), .002), 18, [.01, 1], (0, 0, -1), M('matte', '#0b0a09')); [box((2 * math.sqrt(.028 ** 2 - (i * .0105) ** 2), .0025, .009), on(vx, ym + i * .0105, .006), CH, (20, 0, 0), r=0) for i in (-2, -1, 0, 1, 2)]
    # the tray under it
    sheet(lambda u, v: [(1 - 2 * u) * (H0 - .02), yd - .315 + .018 * smooth(.8, 1, v), lerp(zc - .04, zc - .25, v)], 4, [0, .5, .85, 1], (0, 1, 0), M('matte', shade(s.dashC, .72)), r=.005, deep=.014, back=M('matte', shade(s.dashC, .5)))
    for k in (-1, 0, 1): box((.016, .115, .010), (k * (H0 - .06), yd - .262, zc - .085), M('part', IRON), r=.002)      # what it hangs on
    binnacle(s, POD.get(s.id), chrome=not pad_, kind='part' if work else ins(s, 'top'))
def radio_slot(x, y, z, bezel=None, w=.194, h=.066, d=.135, wires=True):
    """the hole the radio slides into: a frame at z (the front of the dashboard there, seen by the driver), a dark tin box behind it, its plug and wires. The game puts the radio (.19 x .064 x .11) into it, so nothing else may be in there and the dashboard must be open:
    sheet(..., hole=) does that. One for every car"""
    ANCHOR['radio'] = [round(float(q), 4) for q in (x, y, z - .0035)]; D = M('matte', '#1d1b19'); a, b = w / 2 + .002, h / 2 + .002; z1 = z + d
    skin(lambda u, v: [x + (u * 2 - 1) * a, y + (v * 2 - 1) * b, z1], 1, 1, (0, 0, -1), D)
    for k in (1, -1): skin(lambda u, v, k=k: [x + k * a, y + (v * 2 - 1) * b, lerp(z, z1, u)], 2, 1, (-k, 0, 0), D); skin(lambda u, v, k=k: [x + (u * 2 - 1) * a, y + k * b, lerp(z, z1, v)], 1, 2, (0, -k, 0), D); skin(lambda u, v, k=k: [x + k * (a + .002), y + (v * 2 - 1) * (b + .002), lerp(z, z1, u)], 1, 1, (k, 0, 0), D); skin(lambda u, v, k=k: [x + (u * 2 - 1) * (a + .002), y + k * (b + .002), lerp(z, z1, v)], 1, 1, (0, k, 0), D)
    sweep([(x + p, y + q, z) for p, q in round_rect(w + .010, h + .010, .007, 3)], [(-.007, -.0045), (.0015, -.0045), (.0035, -.002), (.0035, .002), (.0015, .0045), (-.007, .0045)], bezel or M('metal', CHROME), out=(0, 0, -1), closed=True, sharp=60)
    if wires:
        for i, c in enumerate(('#a8372a', '#c9a23a', '#2f4a6b')): tube([(x - .05 + i * .012, y + .008, z1), (x - .04 + i * .014, y - .004, z1 - .010), (x - .02 + i * .008, y - b + .006, z1 - .006)], .0022, M('plastic', c), seg=5, res=3)
ANCHOR = {}                                                             # places the game has to know: name -> [x, y, z]
POD = {'mallow': '#d9c9a4', 'pip': '#8f6a42', 'nettle': '#26282a', 'tusker': '#2f2d27', 'limo': '#4b2a18', 'wattle': '#3b4144', 'muckle': '#3b302a', 'drover': '#232728', 'pantry': '#3c4042', 'shiv': '#2c2930', 'tippet': '#7d5230', 'choir': '#5e3022'}


def mats(s, col='#24211e'):
    """rubber on the floor where the feet are, bright strips on the sills"""
    zf = s.zc - .165; z0 = zf - .40; fl = s.floor; m = M('rubber', col)
    for k in (1, -1):
        w = s.hw(z0, fl) - .06; a, b = k * .185, k * min(w, .185 + .42)
        if abs(b - a) < .15: continue
        rib = lambda u, v: .012 + .005 * (abs(((u * 9) % 1) - .5) < .28 and .10 < u < .90 and .08 < v < .92); us = sorted({0, .06, .10, .90, .94, 1, *[clamp((i + q) / 9, .1, .9) for i in range(1, 9) for q in (-.24, -.20, .20, .24)]}); sheet(lambda u, v: [lerp(a, b, u), fl + rib(u, v), lerp(z0, zf, v)], us, [0, .06, .10, .5, .90, .94, 1], (0, 1, 0), m, r=.004, deep=.006)
    for n in 'LR':
        for d in s.doors[n]: k = 1 if n == 'L' else -1; sheet(lambda u, v: [k * (s.hw(lerp(d['z0'] + .05, d['z1'] - .05, v), s.sill) - .020 - .050 * u), s.sill + .008, lerp(d['z0'] + .05, d['z1'] - .05, v)], 1, 4, (0, 1, 0), M('metal', '#8f897e'), r=.002, deep=.006)


def cabin(s, back=None, wall=True, tunnel=True, carpet=None, dashY=None, shelf=True, radio=True, glove=None, vents=True, dash=None, switches=0, clock=True, wood=None, mat=True):
    """floor with its carpet, bulkhead, tunnel, dashboard, visors. The dials, the wheel, the stick and the pedals come from the game (GEAR in cars.js)"""
    zf, zr = s.zc + .045, s.zd - .03 if back is None else back; fl = s.floor; car_ = carpet or shade(s.trim, .5); C = M(ins(s, 'floor', 'matte'), car_)
    skin(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(zr, zf, v), fl) - .025), fl + .006, lerp(zr, zf, v)], 4, 8, (0, 1, 0), C); skin(lambda u, v: [(1 - 2 * u) * (s.hw(lerp(zr, zf, v), fl) - .025), fl - .012, lerp(zr, zf, v)], 2, 4, (0, -1, 0), M('part', '#3f3732'))
    top = lambda z: s.ft(z) - .045
    for d, m in ((1, M('matte', PRIMER)), (-1, C)): skin(lambda u, v, d=d: [(2 * u - 1) * (s.hw(zf, lerp(s.clear + .07, top(zf), v)) - .02), lerp(s.clear + .07, top(zf), v), zf + (.009 * d)], 4, 4, (0, 0, d), m)
    sheet(lambda u, v: [(1 - 2 * u) * (s.hw(zf, fl + .1) - .03), fl + v * .23, zf - .20 + v * .18], 2, 1, (0, 1, -1), C, deep=.01)
    if wall:
        yt = lambda z: min(s.ft(s.zd) - .02, s.belt + .05)
        for d, m in ((1, M('plastic', s.trim)), (-1, M('matte', PRIMER))): skin(lambda u, v, d=d: [(2 * u - 1) * (s.hw(zr, min(lerp(s.clear + .07, yt(0), v), s.belt)) - .03), lerp(s.clear + .07, yt(0), v), zr + .009 * d], 4, 3, (0, 0, d), m)
        if shelf and s.zb - zr > .12: sheet(lambda u, v: [(1 - 2 * u) * (s.up(lerp(zr, s.zb, v), s.belt) - .05), yt(0), lerp(zr - .02, s.zb + .02, v)], 4, 2, (0, 1, 0), M('matte', shade(s.trim, .8)), deep=.03)
    if tunnel: sweep([(0, fl - .02, z) for z in (zr + .02, zf - .10)], [(x, y) for x, y in ((0, -.16), (.05, -.155), (.10, -.125), (.125, -.07), (.125, .07), (.10, .125), (.05, .155), (0, .16))], C, out=(0, 1, 0), sharp=60)
    dashboard(s, dash or ins(s, 'dash', 'metal' if s.c['era'] == 'old' else 'pad'), dashY, radio, glove, vents, clock, switches, wood)
    if mat: mats(s, shade(car_, .62))
    for k in (1, -1):                                                   # sun visors, folded up under the roof
        x = k * s.up(s.zw, s.yg) * .48; zv = s.roof(.5, 1)[2] - .125; pad((.34, .018, .13), (x, s.roof(.45, .97)[1] - .052, zv), M(ins(s, 'top'), shade(s.trim2, .94)), (-7, 0, 0), r=.25); [cyl(.006, .040, (x + q * .135, s.roof(.45, .97)[1] - .032, zv + .050), M('metal', STEEL), seg=8) for q in (1, -1)]
    def foot(z, q=.945): a, b = s.roof(q, 0), s.roof(q, 1); p = s.roof(q, clamp((z - a[2]) / (b[2] - a[2]))); return p[0], min(p[1], s.H - .022) - .021, z
    with half(): tube([(s.up(z, s.yg - .05) - .035, s.yg - .077, z) if a else foot(z) for z, a in ((s.zw - .28, 0), (s.zw - .30, 1), (s.zw - .42, 1), (s.zw - .44, 0))], .008, M('plastic', shade(s.trim2, .8)), seg=7, res=3)     # a strap to hold on to


# ------------------------------------------------------------------ parts that come off
def door(s, slot, card=None, frame=True, vent=False, handle='pull', arm=True, strip=None, step=.16, chrome=True):
    """a left door, drawn where it hangs. The window and its winder come from the game. frame False: no frame round the window"""
    d = next(q for q in s.doors[slot[-1]] if q['slot'] == slot); z0, z1 = d['z0'] + .005, d['z1'] - .005; y1 = d['top'] - .012; card = card or s.trim; c2 = s.trim2; zF = lambda y: min(z1 - .010, s.zA(y) - .078); zE = lambda y: max(z0 + .010, s.zR(y) + .08)
    with at(slot):
        flank(s, slot, z0, z1, back=None, deep=.034, step=step); hy = s.belt - .15
        inn = lambda z, y, o=.056: s.hw(z, y) - o - .010 * smooth(s.belt - .02, s.sill + .1, y)      # the lining
        sheet(lambda u, v: [inn(lerp(z0, z1, u), lerp(max(s.sill, s.under(lerp(z0, z1, u)) + .012) + .012, s.belt - .045, v)), lerp(max(s.sill, s.under(lerp(z0, z1, u)) + .012) + .012, s.belt - .045, v), lerp(z0, z1, u) * .985 + (z0 + z1) / 2 * .015], [(z - z0) / (z1 - z0) for z in s.cols(z0, z1, .3)], [0, .1, .2, .28, .3, .4, .5, .6, .72, .74, .87, 1], (-1, 0, 0), M(ins(s, 'card') if ins(s, 'card') != 'wood' else 'leather', card), r=.006, deep=.018)
        kc, kf, ks = ins(s, 'card'), ins(s, 'field'), ins(s, 'strip'); work = kf == 'work'; old = s.c['era'] == 'old' and not work; low_ = lambda z: max(s.sill, s.under(z) + .012) + .015; ya, yb_ = max(hy - .235, s.sill + .20), hy - .008; za_, ze_ = z0 + .035, z1 - .035; nf = max(4, round((ze_ - za_) / (.052 if old else .085)))
        if work:                                                         # hard and plain: pressed ribs, screws
            sheet(lambda u, v: [inn(lerp(za_, ze_, u), y := lerp(ya, yb_, v), .061 + .007 * max(0, sin(v * 3 * PI)) ** .5 * smooth(0, .05, u) * smooth(1, .95, u)), y, lerp(za_, ze_, u)], [0, .025, .05, .5, .95, .975, 1], [i / 18 for i in range(19)], (-1, 0, 0), M('plastic', shade(card, 1.10)), r=.003, deep=.006)
            [cyl(.0055, .004, (inn(z, y, .062), y, z), M('metal', STEEL), 'x', seg=8, r=0) for z in (za_ + .012, (za_ + ze_) / 2, ze_ - .012) for y in (ya + .008, yb_ - .006)]
        elif old:                                                        # flutes, sewn; the lighter strip above them
            fl_ = lambda t: .062 + .0075 * abs(sin(t * nf * PI)) ** .6; sheet(lambda u, v: [inn(lerp(za_, ze_, u), y := lerp(ya, yb_, v), fl_(u) - .003 * (abs(2 * v - 1) ** 8)), y, lerp(za_, ze_, u)], sorted({0, 1, *[clamp((i + q) / nf) for i in range(nf + 1) for q in (0, .07, .22, .5, .78, .93)]}), [0, .05, .5, .95, 1], (-1, 0, 0), M(kf, shade(card, 1.12)), r=.003, deep=.006)
            for y in (ya - .006, yb_ + .006): sweep([(inn(z, y, .066), y, z) for z in span(za_, ze_, 5)], round_rect(.006, .007, .002, 1), M('metal', CHROME), out=(1, 0, 0))
        else:                                                            # one pressed field with stitches along its edge
            sheet(lambda u, v: [inn(lerp(za_, ze_, u), y := lerp(ya, yb_, v), .062 + .008 * smooth(0, .06, u) * smooth(1, .94, u) * smooth(0, .12, v) * smooth(1, .88, v)), y, lerp(za_, ze_, u)], [0, .03, .06, .3, .5, .7, .94, .97, 1], [0, .06, .12, .5, .88, .94, 1], (-1, 0, 0), M(kf, shade(card, 1.14) if kf != 'plaid' else s.trim2), r=.003, deep=.006); st_ = M('plastic', shade(c2, 1.1)); e_ = [(lerp(za_, ze_, a_), lerp(ya, yb_, b_)) for a_, b_ in ((.05, .10), (.95, .10), (.95, .90), (.05, .90))]
            for (p0, q0), (p1, q1) in zip(e_, e_[1:] + e_[:1]):
                k_ = max(2, round(math.hypot(p1 - p0, q1 - q0) / .022)); [box((.0015, .0016 if q0 == q1 else .010, .010 if q0 == q1 else .0016), (inn(lerp(p0, p1, (i + .5) / k_), lerp(q0, q1, (i + .5) / k_), .0705), lerp(q0, q1, (i + .5) / k_), lerp(p0, p1, (i + .5) / k_)), st_, r=0) for i in range(k_)]
        sheet(lambda u, v: [inn(lerp(z0, z1, u), y := lerp(hy + .004, s.belt - .062, v), .064), y, lerp(z0 + .03, z1 - .03, u)], 3, 1, (-1, 0, 0), M(ks, '#7c4522' if ks == 'wood' else c2), r=.004, deep=.008)      # a lighter strip
        sheet(lambda u, v: [inn(z := lerp(z0 + .02, z1 - .02, u), y := lerp(low_(z), low_(z) + .085, v), .060), y, z], [i / 6 for i in range(7)], 1, (-1, 0, 0), M(ins(s, 'floor', 'matte'), shade(card, .45)), r=.002, deep=.006)      # carpet where the shoes knock
        for a, b, o in ((s.belt - .05, 0, .012),): sweep([(s.hw(z, s.belt) - .040, s.belt - .036, z) for z in span(z0 + .004, z1 - .004, 4)], round_rect(.052, .020, .007, 2), M('plastic', shade(card, .8)))
        zm, ln = (z0 + z1) / 2, z1 - z0
        if arm:                                                          # an armrest with a hollow to pull the door by
            zl, y_ = ln * .44, hy - .085; ax = lambda t: .058 * (1 - abs(2 * t - 1) ** 5) ** .35; at_z = lambda t: zm - .04 + (t - .5) * zl
            sheet(lambda u, v: (lambda t, w_: [inn(at_z(t), y_, .064) - ax(t) * (sin(w_ * PI) ** .55), y_ + .026 * cos(w_ * PI) - .010 * smooth(.35, 0, t) + .006 * smooth(.6, 1, t), at_z(t)])(u, v), [0, .02, .06, .14, .3, .5, .7, .86, .94, .98, 1], [0, .06, .16, .32, .5, .68, .84, .94, 1], (-1, 0, 0), M('plastic', c2), hem=False)
            if s.c['era'] == 'old': sweep([(inn(at_z(t), y_, .064) - ax(t) - .001, y_ - .004, at_z(t)) for t in span(.10, .90, 6)], round_rect(.004, .008, .0015, 1), M('metal', CHROME), out=(1, 0, 0))
        sheet(lambda u, v: [inn(zm, s.sill + .2) - .020 - .016 * sin(v * PI / 2), lerp(max(s.sill + .03, s.under(lerp(zm - ln * .26, zm + ln * .34, u)) + .05), s.sill + .21, v), lerp(zm - ln * .26, zm + ln * .34, u)], 4, 3, (-1, 0, 0), M('plastic', shade(card, .72)), r=.005, deep=.02)      # map pocket
        zh = z0 + .11 if not d['slide'] else z1 - .12; xo = s.hw(zh, hy + .035); lathe([(.001, .010), (.020, .009), (.024, .003), (.024, 0)], (inn(zh, hy + .05) - .002, hy + .05, zh + .06), M('metal', CHROME), rot=(0, 0, 90), seg=14); tube([(inn(zh, hy + .05) - .012, hy + .05, zh + .06), (inn(zh, hy + .05) - .026, hy + .052, zh + .09), (inn(zh, hy + .05) - .026, hy + .047, zh + .15)], .0055, M('metal', CHROME), seg=7, res=3)      # inner handle
        H = M('metal', CHROME) if chrome else M('plastic', '#22252a')
        if handle == 'pull':                                             # a bow on two feet, a button, a dished plate behind it
            pad((.010, .040, .185), (xo + .002, hy + .035, zh), H, r=.6, n=2); tube([(xo + .004, hy + .035, zh - .078), (xo + .032, hy + .037, zh - .062), (xo + .036, hy + .037, zh), (xo + .032, hy + .037, zh + .062), (xo + .004, hy + .035, zh + .078)], .0085, H, seg=8, res=3, radii=[1.1, 1, 1.15, 1, 1.1]); cyl(.009, .014, (xo + .010, hy + .010, zh + .066), H, 'x', seg=10)
        elif handle == 'flap': box((.012, .046, .150), (xo - .001, hy + .035, zh), M('plastic', '#191a1c'), r=.006, seg=3); box((.012, .024, .130), (xo + .008, hy + .044, zh), H, (0, 0, -14), r=.005, seg=3)
        elif handle == 'lever': lathe([(.001, .02), (.016, .018), (.022, .004), (.024, 0)], (xo, hy + .03, zh + .05), H, 'x', seg=14); tube([(xo + .018, hy + .03, zh + .05), (xo + .034, hy + .03, zh + .03), (xo + .034, hy + .026, zh - .075)], .008, H, seg=8, res=3)
        if strip: sweep([(s.hw(z, strip) + .004, strip, z) for z in s.cols(z0 + .006, z1 - .006, .2)], [(-.006, -.010), (.004, -.009), (.007, 0), (.004, .009), (-.006, .010)], M('metal', CHROME))
        for y in (s.sill + .13, s.belt - .13):                           # hinges
            box((.030, .062, .034), (s.hw(z1, y) - .040, y, z1 + .004), M('part', '#5c5148'), r=.004); cyl(.008, .075, (s.hw(z1, y) - .036, y, z1 + .018), M('metal', '#7f786c'), seg=8)
        box((.022, .062, .012), (s.hw(z0, hy) - .040, hy + .02, z0 - .002), M('metal', STEEL), r=.003)
        if frame:
            X = lambda z, y: s.up(z, y) - .014; yb = lambda z: s.ft(z) - .025; pts = [(X(zF(y), y), y, zF(y)) for y in span(yb(z1), y1 - .035, 4)]; za, ze = zF(y1), zE(y1); pts += [(X(za - .012, y1 - .010), y1 - .010, za - .012), (X(za - .045, y1), y1, za - .045), (X((za + ze) / 2, y1 + .003), y1 + .003, (za + ze) / 2), (X(ze + .045, y1), y1, ze + .045), (X(ze + .012, y1 - .010), y1 - .010, ze + .012)] + [(X(zE(y), y), y, zE(y)) for y in span(y1 - .035, yb(z0), 4)]
            sweep(pts, round_rect(.026, .034, .009, 2), PAINT(name='frame')); mid_ = v3([0, (s.belt + y1) / 2, (za + ze) / 2]); inw = [p + unit(v3([0, *(mid_ - v3(p))[1:]])) * .016 for p in map(v3, pts)]; sweep(inw, round_rect(.018, .012, .003, 1), M('rubber', RUBBER))
            if vent: zv = za - .16; yb_ = s.belt - .02; sweep([(X(zv, y), y, zv) for y in span(yb_, y1 - .01, 3)], round_rect(.016, .014, .004, 1), M('metal', CHROME) if chrome else M('plastic', '#26282a'))
        for o in (.006, -.034): sweep([(s.hw(z, s.belt) - .040 + o, s.ft(z) + .003, z) for z in span(z0 + .02, z1 - .02, 4)], round_rect(.008, .012, .003, 1), M('rubber', RUBBER))      # the slot the glass goes into


def lid(s, which, ribs=True, liner='#8d8172', crease=None, step=.18):
    """bonnet or boot lid of a car with a flat one: outer sheet, pressed frame inside, hinges, catch. crease: f(q, w) -> height added, q -1..1 across, w 0 at the windscreen side .. 1 at the end of the car"""
    S0 = s.S[which]; L = s.F if S0['at'][2] > 0 else s.B; a, b = L['z0'] + .005, L['z1'] - .005; front = a + b > 0; W = lambda z: s.hx(z) - .006; cr = crease or (lambda q, w: 0)
    def f(u, v): z = lerp(a, b, v); q = 1 - 2 * u; x = q * W(z); return [x, s.top(x, z) + .002 + cr(q, v if front else 1 - v), z]
    U = [(q + 1) / 2 for q in (-1, -.985, -.93, -.8, -.62, -.42, -.2, 0, .2, .42, .62, .8, .93, .985, 1)]; n = max(4, math.ceil((b - a) / step))
    with at(which):
        sheet(f, U, sorted({0, .015, .06, *span(0, 1, n), .94, .985, 1}), (0, 1, 0), M('paint', '#ffffff', which), r=.005, deep=.018, back=M('matte', liner))
        P = lambda q, w, d=.030: (lambda p: (p[0], p[1] - d, p[2]))(f((1 - q) / 2, w)); rr = round_rect(.018, .055, .007, 2); I = M('matte', shade(liner, .92))
        if ribs:
            sweep([P(q, .06) for q in span(-.9, .9, 8)], rr, I, out=(0, 1, 0)); sweep([P(q, .94) for q in span(-.9, .9, 8)], rr, I, out=(0, 1, 0))
            with half(): sweep([P(.90, w) for w in span(.05, .95, 6)], rr, I, out=(0, 1, 0)); sweep([P(lerp(.12, .78, t), lerp(.08, .92, t), .033) for t in span(0, 1, 6)], rr, I, out=(0, 1, 0))
        hw_ = 0 if (S0['hinge']['at'][2] < 0) else 1
        with half(): p = P(.70, .02 if hw_ == 0 else .98, .040); box((.040, .020, .11), (p[0], p[1], p[2]), M('part', '#5c5148'), r=.004)
        p = P(0, .97 if hw_ == 0 else .03, .045); box((.055, .040, .022), p, M('metal', STEEL), r=.004); tube([(p[0] - .014, p[1] - .015, p[2]), (p[0] - .014, p[1] - .045, p[2]), (p[0] + .014, p[1] - .045, p[2]), (p[0] + .014, p[1] - .015, p[2])], .004, M('metal', STEEL), seg=6, res=2)
    return f


def loaf(prof, W, put, m, mm=None, pleats=6, bolster=.0, rise=0., groove=.008, across=(), q0=.12, q1=.96, ends_=.30, start=0):
    """a stuffed cushion in one piece. prof: its section [(d, h), ...] all the way over it, W: width, put(x, h, d) -> the car. mm: another stuff for the middle between two bolsters (bolster: their width, rise: how far they stand out).
    pleats: sewn channels between them (0: smooth), across: seams that run across, at these places 0..1 of the section"""
    P = [v3((*p, 0)) for p in prof]; L = [0.]
    for p, q in zip(P, P[1:]): L.append(L[-1] + float(np.linalg.norm(q - p)))
    fx, fy = curve([(l / L[-1], p[0]) for l, p in zip(L, P)]), curve([(l / L[-1], p[1]) for l, p in zip(L, P)]); c = (sum(p[0] for p in prof) / len(prof), sum(p[1] for p in prof) / len(prof)); qb = 1 - 2 * bolster / W if bolster else .955
    def f(q, v):
        d, h = fx(v), fy(v); e = 1e-3; tx, ty = fx(min(1, v + e)) - fx(max(0, v - e)), fy(min(1, v + e)) - fy(max(0, v - e)); l = math.hypot(tx, ty) or 1; nx, ny = ty / l, -tx / l
        if (d - c[0]) * nx + (h - c[1]) * ny < 0: nx, ny = -nx, -ny
        E = max(0, 1 - abs(q) ** 14) ** ends_; face = smooth(q0 - .06, q0 + .04, v) * smooth(q1 + .04, q1 - .06, v); o = 0.; A = abs(q)
        if A < qb:
            if pleats: o -= groove * face * (1 - abs(sin((q / qb + 1) / 2 * pleats * PI)) ** .45)
            o += .006 * face * (1 - (q / qb) ** 2)
            for s_ in across: o -= groove * .9 * math.exp(-((v - s_) / .012) ** 2)
        elif bolster: k = (A - qb) / (1 - qb); o += rise * face * sin(min(1, k * 1.25) * PI) ** .6 if k < .8 else 0
        if bolster: o -= groove * face * math.exp(-((A - qb) * W / .010) ** 2)
        return put(q * W / 2, c[1] + (h - c[1]) * E + ny * o * E, c[0] + (d - c[0]) * E + nx * o * E)
    vs = sorted({*span(0, 1, 2 * len(prof) + 2), *[s_ + k for s_ in across for k in (-.024, -.010, 0, .010, .024)]}); vs = [v for i, v in enumerate(vs) if i == 0 or v - vs[i - 1] > .004]; mid = v3(put(0, c[1], c[0])); out = lambda p: v3(p) - mid
    n = max(1, pleats); us = sorted({round(qb * (2 * (i + k) / n - 1), 4) for i in range(n) for k in ((0, .10, .28, .5, .72, .90, 1) if pleats else (0, .25, .5, .75, 1))}); side = [qb, *([lerp(qb, 1, k) for k in (.12, .3, .5, .7, .82, .92, .97)] if bolster else [lerp(qb, 1, k) for k in (.35, .65, .85, .95)]), 1]
    sheet(lambda u, v: f(lerp(us[0], us[-1], u), v), [(q - us[0]) / (us[-1] - us[0]) for q in us], vs, out, mm or m, hem=False)
    for k in (1, -1): l = sorted(k * q for q in side); sheet(lambda u, v: f(lerp(l[0], l[-1], u), v), [(q - l[0]) / (l[-1] - l[0]) for q in l], vs, out, m, hem=False)
    if math.dist(prof[0], prof[-1]) > .004: A_ = [-1, -.97, -.92, -.8, *span(-.6, .6, 4), .8, .92, .97, 1]; a_, b_ = v3(f(0, 0)), v3(f(0, 1)); sheet(lambda u, v: v3(f(2 * u - 1, 1)) * (1 - v) + v3(f(2 * u - 1, 0)) * v, [(q + 1) / 2 for q in A_], 1, out, m, hem=False)      # the underside, or one looks into it from the side
    return f, qb


def seat(s, slot='seatL', style='bench', c='#8d4a3d', c2='#dcc59a', pleats=6, head=False, wings=0., piping=True, belt=True):
    """fills its box, looks to +z. Cushion and back are each one stuffed piece with sewn channels and bolsters, piping along the seams, on a frame with runners, springs, a hinge and a lever. style: bench | bucket | sport"""
    S0 = s.S[slot]; w, h, d = S0['size']; x0, y0, z0 = S0['at']; B = y0 - h / 2; V, V2, IR = M(ins(s, 'seat'), c), M(ins(s, 'insert'), c2), M('part', IRON); V3 = M(ins(s, 'seat'), c2); by = h * .26; rest = (h * .52 if head else h * .68); t = math.radians(11); bz = -d / 2 + .09 + sin(t) * rest; bench = style == 'bench'; PP = M('plastic', c2 if c2.lower() != c.lower() else shade(c, 1.5)); ST = M('metal', STEEL)
    def rotp(p, at_, rot): a = math.radians(rot[0]); return (at_[0] + p[0], at_[1] + p[1] * cos(a) - p[2] * sin(a), at_[2] + p[1] * sin(a) + p[2] * cos(a))
    with at(slot):
        D = d - .09; c0 = (x0, B + by, z0 + .045); ct = (x0, B + by + .055 + rest / 2 * cos(t), z0 + bz - rest / 2 * sin(t)); W = w * (1 if bench else .94); bo = 0 if bench else w * (.17 if wings else .14); ri = 0 if bench else .040 if wings else .020
        on1 = lambda x, y, z: rotp((x, y, z), c0, (-4, 0, 0)); on2 = lambda x, y, z: rotp((x, y, z), ct, (-11, 0, 0)); R = rest / 2
        f1, q1 = loaf([(-D / 2 + .01, -.070), (-D / 2, -.02), (-D / 2 + .005, .045), (-D / 2 + .04, .066), (-D * .18, .058), (D * .12, .066), (D / 2 - .10, .080), (D / 2 - .035, .072), (D / 2 - .004, .040), (D / 2, -.005), (D / 2 - .012, -.05), (D / 2 - .03, -.074)], w, on1, V, None if bench else V2, pleats, bo, ri, across=() if bench else (.60,), q0=.20, q1=.86)
        f2, q2 = loaf([(.020, -R * .98), (.050, -R * .93), (.066, -R * .60), (.062, -R * .1), (.052, R * .45), (.048, R * .78), (.034, R * .95), (.0, R * 1.0), (-.034, R * .95), (-.052, R * .75), (-.056, R * .2), (-.056, -R * .5), (-.050, -R * .92), (-.030, -R * .98)], W, on2, V, None if bench else V2, pleats, bo, ri * 1.1, across=(.355,) if bench else (.22,), q0=.10, q1=.40)
        if piping:
            for f_, q_, r_ in ((f1, q1, span(.17, .93, 16)), (f2, q2, span(.05, .56, 14))):
                for k in ((1, -1)): tube([v3(f_(k * q_, v)) for v in r_], .0042, PP, seg=5, res=1)
        if bench:                                                       # buttons where the channels meet the seam
            for i in range(1, pleats): p = v3(f2((2 * i / pleats - 1) * q2, .355)); ball(.0085, p, V3, (1, 1, .6), 8)
        if head:
            for k in (1, -1): rod(on2(k * .055, R - .02, 0), on2(k * .055, R + .06, -.005), .006, ST, 7); cyl(.011, .012, on2(k * .055, R * 1.0 + .002, -.002), M('plastic', DARK), rot=(-11, 0, 0), seg=10)
            hh = h * .17; put = lambda x, y, z: on2(x, R + h * .105 + y, -.01 + z); loaf([(.012, -hh / 2), (.040, -hh * .40), (.047, 0), (.036, hh * .40), (.0, hh / 2), (-.030, hh * .42), (-.040, 0), (-.030, -hh * .42), (-.008, -hh / 2)], w * .54, put, V, None if style == 'bucket' and not wings else V2, 0, w * .06, .004, across=(), q0=.1, q1=.5)
        # under it: pan, springs, frame, runners, the hinge covers, the lever that lets it slide, the knob for the back
        box((w * .90, .030, D * .88), on1(0, -.082, 0), M('part', '#2b2725'), (-4, 0, 0), r=.008); bk = on2(0, 0, -.058)
        sheet(lambda u, v: on2((u - .5) * W * .86, (v - .5) * rest * .84, -.0585 - .004 * (1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * v - 1) ** 6)), 6, 5, (0, 0, -1), M('plastic', shade(c, .62)), r=.004, deep=.012)
        sheet(lambda u, v: on2((u - .5) * W * .62, lerp(-R * .72, -R * .02, v), -.070 - .012 * sin(v * PI / 2) * (1 - abs(2 * u - 1) ** 4)), 6, 4, (0, 0, -1), M('plastic', shade(c, .48)), r=.005, deep=.014)      # a pocket for maps
        for k in (1, -1):
            box((.034, .020, d * .90), (x0 + k * w * .36, B + .010, z0), IR, r=.003); box((.022, .012, d * .70), (x0 + k * w * .36, B + .025, z0 + .01), ST, r=.002)
            for z in (-.14, .16): box((.026, by - .108, .040), (x0 + k * w * .36, B + .028 + (by - .108) / 2, z0 + z), IR, r=.004); cyl(.007, .030, (x0 + k * w * .36, B + .045, z0 + z), ST, 'x', seg=8)
            hz = on2(k * (W / 2 - .004), -R * .86, -.005); hy_ = v3(on1(k * (W / 2 - .004), -.045, -D / 2 + .06)); m_ = (v3(hz) + hy_) / 2; pad((.022, .15, .085), m_, M('plastic', '#2a2725'), (-14, 0, 0), r=.45, n=3); cyl(.022, .012, m_ + v3([k * .013, -.02, 0]), ST if k < 0 else M('plastic', '#1c1a19'), 'x', seg=14)
        for i in range(4): tube([(x0 - w * .30, B + by - .100, z0 - .12 + i * .10), (x0, B + by - .108, z0 - .10 + i * .10), (x0 + w * .30, B + by - .100, z0 - .12 + i * .10)], .0035, ST, seg=5, res=2)
        box((w * .74, .016, .022), (x0, B + by - .098, z0 + d * .30), IR, r=.003); box((w * .74, .016, .022), (x0, B + by - .098, z0 - .20), IR, r=.003)
        tube([(x0 + w * .10, B + by - .10, z0 + d / 2 - .10), (x0 + w * .12, B + by - .10, z0 + d / 2 - .035), (x0 + w * .30, B + by - .10, z0 + d / 2 - .030), (x0 + w * .32, B + by - .10, z0 + d / 2 - .10)], .0055, ST, seg=6, res=3)
        if belt:                                                        # the stalk with the buckle
            k = -math.copysign(1, x0 or 1); p = v3([x0 + k * (w / 2 - .02), B + by - .06, z0 - d * .20]); rod(p, p + v3([k * .012, .10, .03]), .006, M('plastic', '#1c1a19'), 6); box((.018, .058, .034), p + v3([k * .014, .125, .038]), M('plastic', '#1c1a19'), (16, 0, -6 * k), r=.005, seg=2); box((.010, .006, .022), p + v3([k * .017, .154, .046]), M('plastic', '#a8302a'), (16, 0, -6 * k), r=.001)


def bar(s, slot, sec, mat, wrap=.12, power=3.4, n=16, w=None, dy=0.):
    """a bumper: the section [(z out, y), ...] from the lower edge to the upper one, bent back at both ends by `wrap`"""
    S0 = s.S[slot]; W = (w or S0['size'][0]) / 2; x0, y0, z0 = S0['at']; d = 1 if z0 > 0 else -1; m = len(sec) - 1; q = lambda v: (np.interp(v * m, range(m + 1), [a for a, _ in sec]), np.interp(v * m, range(m + 1), [b for _, b in sec]))
    qs = [-1, -.985, -.95, -.89, -.8, -.66, -.45, -.2, 0, .2, .45, .66, .8, .89, .95, .985, 1]
    with at(slot, 'trim' if BYK[mat['k']][1] in ('metal', 'chrome') else 'body'): return sheet(lambda u, v: [(u * 2 - 1) * W, y0 + dy + q(v)[1], z0 + d * (q(v)[0] - wrap * abs(u * 2 - 1) ** power)], [(a + 1) / 2 for a in qs], [i / m for i in range(m + 1)], (0, 0, d), mat, r=.004, deep=.012, back=M('part', '#4b4038'))


def dish(R, deep, at_, col='#f2efe6', seg=22):
    """the bright bowl behind a lamp glass: always seen from the front (a lathe that is open turns its good side away, and one looks through the lamp at the body)"""
    x, y, z = at_; skin(lambda u, v: [x + R * v * cos(-u * TAU) + 1e-5, y + R * v * sin(-u * TAU), z - deep * (1 - v * v)], seg, [.02, .3, .55, .75, .9, 1], (0, 0, 1), M('chrome', col))


def headlamp(s, slot='lampL', r=.095, rim=None, hood=False, bars=False, bowl='#f2efe6'):
    """round: a bowl, a bright rim, a ribbed glass with the light behind it. The game shows 'glow' when it is on"""
    x, y, z = s.S[slot]['at']; rim = rim or M('metal', CHROME)
    with at(slot):
        lathe([(.001, -.075), (r * .45, -.070), (r * .80, -.045), (r * .98, .0), (r * 1.00, .020)], (x, y, z), M('part', '#3a332e'), 'z', seg=18); dish(r * .87, .062, (x, y, z + .024), bowl); lathe([(r * .84, .022), (r * .86, .034), (r * .92, .040), (r * 1.02, .034), (r * 1.06, .018), (r * 1.04, -.004), (r * .98, -.010)], (x, y, z), rim, 'z', seg=26, smooth_=50); cyl(.009, .046, (x, y, z - .026), M('metal', STEEL), 'z', seg=10); ball(.014, (x, y, z - .004), M('matte', '#efe6c8'), seg=8)
        dome = lambda R, z0, h: (lambda u, v: [x + R * (1 - v) * cos(-u * TAU), y + R * (1 - v) * sin(-u * TAU), z + z0 + h * (1 - (1 - v) ** 2)]); skin(dome(r * .86, .030, .022), 20, [0, .25, .5, .75, 1], (0, 0, 1), M('glass', '#c2d8d4', 'lens')); skin(dome(r * .82, .024, .010), 16, [0, .5, 1], (0, 0, 1), M('glow', '#fff1c9', 'glow'))
        for i in range(-3, 4): q = i * r * .22; e = math.sqrt(max(0, (r * .82) ** 2 - q * q)); tube([(x + q, y - e, z + .031), (x + q, y, z + .031 + .021 * (1 - (q / r) ** 2)), (x + q, y + e, z + .031)], .0012, M('glass', '#e6efec', 'lens'), seg=4, res=2)
        if hood: sweep([(x + r * 1.05 * cos(a), y + r * 1.05 * sin(a), z + .044) for a in span(PI * .10, PI * .90, 10)], [(0, -.030), (.004, -.030), (.004, .030), (0, .030)], rim, out=lambda i, p: (p[0] - x, p[1] - y, 0))
        if bars:
            for k in (-.5, 0, .5): tube([(x + k * r, y - r * .98, z + .04), (x + k * r, y, z + .085), (x + k * r, y + r * .98, z + .04)], .0045, M('metal', IRON), seg=6, res=3)
        cyl(.014, .05, (x, y, z - .09), M('part', '#2b2725'), 'z', seg=8)


def mirror(s, style='round', col=CHROME):
    """the head only: its arm belongs to the body, the glass comes from the game. The middle of the part is s.S['mirror']['at']"""
    x, y, z = s.S['mirror']['at']; m = M('metal', col) if style == 'round' else M('plastic', col)
    with at('mirror'):
        if style == 'round': lathe([(.0665, -.022), (.070, -.019), (.071, -.010), (.066, .006), (.052, .022), (.030, .032), (.001, .036)], (x + .025, y, z), m, 'z', seg=22, smooth_=60); cyl(.008, .032, (x + .012, y - .073, z + .006), m, seg=8)
        else: h = .14 if style == 'box' else .09; pad((.178, h + .008, .060), (x + .015, y, z + .003), m, r=.30, n=3); cyl(.012, .026, (x + .012, y - h / 2 - .006, z + .006), m, seg=8)


def tail_lamp(s, pts, z=0., rim=None):
    """lenses in the shell and the lights behind them. pts: [(x, y, w, h), ...] on the rear panel; each has a red half for the tail light and one for the brakes"""
    for x, y, w, h in pts:
        rnd = abs(w - h) < .005; p = v3(s.on('tail', x, y)) + v3([0, 0, z]); q = v3(s.on('tail', x + .04, y)) - v3(s.on('tail', x - .04, y)); ry = math.degrees(math.atan2(-q[2], q[0])); T = lambda a, b, c: tuple(p + v3([a * cos(math.radians(ry)) + c * sin(math.radians(ry)), b, -a * sin(math.radians(ry)) + c * cos(math.radians(ry))]))
        if rnd:
            R = w / 2; lathe([(R * 1.22, .004), (R * 1.24, -.010), (R * 1.12, -.018), (R * .98, -.012)], T(0, 0, 0), rim or M('metal', CHROME), 'z', seg=20, smooth_=60)
            for n, a, b, col, dead in (('tail', .56, 1, '#ff3b26', '#7c211b'), ('stop', .001, .52, '#ff7a5a', '#8a2a20')): dome = [(max(.001, R * lerp(a, b, t)), -.012 - .012 * (1 - lerp(a, b, t) ** 2)) for t in span(0, 1, 3)]; lathe(dome, T(0, 0, 0), M('plastic', dead), 'z', seg=18); lathe([(r_, z_ - .0012) for r_, z_ in dome], T(0, 0, 0), M('glow', col, 'glow:' + n), 'z', seg=14)
        else:
            sweep([T(a, b, -.006) for a, b in round_rect(w + .012, h + .012, min(w, h) * .3, 3)], [(-.006, -.008), (.004, -.008), (.008, 0), (.004, .006), (-.006, .006)], rim or M('metal', CHROME), out=lambda i, q_: (0, 0, -1), closed=True)
            for n, k, col, dead in (('tail', 1, '#ff3b26', '#7c211b'), ('stop', -1, '#ff7a5a', '#8a2a20')):
                hh = h * .47; yy = k * h * .25; pad((w * .96, hh, .026), T(0, yy, -.006), M('plastic', dead), (0, ry, 0), r=.22, n=2); o = box((w * .9, hh * .84, .003), T(0, yy, -.0215), M('glow', col, 'glow:' + n), (0, ry, 0), r=0)


def spots(list_, body='#22231f', guard=False):
    """extra lights that come on with the lamps: [(x, y, z, radius), ...], z of the back"""
    for x, y, z, r in list_:
        lathe([(.001, -.050), (r * .55, -.046), (r * .92, -.022), (r, .016), (r * 1.05, .026), (r * 1.02, .036), (r * .90, .036)], (x, y, z), M('plastic', body), 'z', seg=20, smooth_=50); lathe([(r * .90, .030), (r * .5, .036), (.001, .038)], (x, y, z), M('metal', '#d9d5c6'), 'z', seg=18); lathe([(r * .88, .0325), (r * .5, .0385), (.001, .0405)], (x, y, z), M('glow', '#fff1c9', 'glow:front'), 'z', seg=14); box((.014, .05, .014), (x, y - r - .012, z), M('part', IRON), r=.002)
        if guard:
            for k in (-.5, 0, .5): tube([(x + k * r, y - r, z + .03), (x + k * r, y, z + .058), (x + k * r, y + r, z + .03)], .003, M('metal', IRON), seg=5, res=2)


def number_plate(s, text_, x=0., y=.6, w=.34, end='tail', lift=.03):
    """a pressed plate with raised letters, two bolts and a small light over it"""
    d = 1 if end == 'nose' else -1; p = v3(s.on(end, x, y)); z = p[2] + d * lift; box((w, w / 4, .006), (x, y, z), M('matte', '#e9dcb6'), r=.003); sweep([(x + a, y + b, z + d * .003) for a, b in round_rect(w - .012, w / 4 - .012, .008, 2)], round_rect(.003, .005, .0014, 1), M('matte', '#2b2320'), out=(0, 0, d), closed=True)
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = text_; cu.size = w * .19; cu.extrude = .0012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = .0012; cu.resolution_u = 1; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('x', me); F.put(o, M('matte', '#2b2320')); o.data.transform(__import__('mathutils').Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); take(turn(o, (x, y, z + d * .0045), (0, 180 if d < 0 else 0, 0)))
    for k in (1, -1): box((.026, .030, lift + .012), (x + k * w * .34, y, z - d * (lift / 2 + .004)), M('part', '#3b342f'), r=.002)
    for k in (1, -1): bolt((x + k * w * .40, y + w * .085, z + d * .004), M('metal', STEEL), .005, 'z')
    pad((.09, .022, .035), (x, y + w / 8 + .022, z - d * .002), M('metal', CHROME), r=.4)


# ------------------------------------------------------------------ writing
def _shade(rays=40, far=.42, dark=.80):
    """how much sky every corner sees, up to `far` metres away: put into its colour"""
    dirs = [Vector((math.sqrt(1 - y * y) * cos(a), y, math.sqrt(1 - y * y) * sin(a))) for i in range(rays) for y, a in ((1 - 2 * (i + .5) / rays, i * 2.39996),)]
    for part in {k[0] for k in BINS}:
        V = []; T = []; o = 0
        for k, l in BINS.items():
            if k[0] != part or k[2] in ('glass', 'glow'): continue
            for P, N, C, U, I in l:
                V.append(P); T.append(I + o); o += len(P)
                if k[3]: V.append(P * [-1, 1, 1]); T.append(I + o); o += len(P)
        if not V: continue
        tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist()); seen = {}
        for k, l in BINS.items():
            if k[0] != part or k[2] in ('glass', 'glow'): continue
            for P, N, C, U, I in l:
                for i in range(len(P)):
                    q = tuple(np.round(P[i] * 400).astype(int)) + tuple(np.round(N[i] * 3).astype(int)); a = seen.get(q)
                    if a is None:
                        n = Vector(N[i]); p = Vector(P[i]) + n * .0035; s = t = 0.
                        for d in dirs:
                            c = d.dot(n)
                            if c <= .05: continue
                            h = tree.ray_cast(p, d, far)[3]; t += c; s += c * (1 if h is None else (h / far) ** .7 * .9)
                        a = seen[q] = s / t if t else 1
                    C[i] *= 1 - dark * (1 - a)


def clash(id):
    """what runs into what inside: seats against doors and shell, the wheel, the hood of the gearbox. Prints where (left, up, forward) and how deep the box of the overlap is"""
    c = NUM['cars'][id]; S = c['slots']; skip = ('glass', 'glow'); T = {}
    def tris(part, flip=False, move=(0, 0, 0)):
        V = []; I = []; o = 0
        for k, l in BINS.items():
            if k[0] != part or k[2] in skip: continue
            for P, N, C, U, J in l:
                for m in ((1, -1) if k[3] else (1,)): Q = P * [m * (-1 if flip else 1), 1, 1] + v3(move); V.append(Q); I.append(J + o); o += len(P)
        return (np.concatenate(V), np.concatenate(I)) if V else None
    def tree(t): return BVHTree.FromPolygons(t[0].tolist(), t[1].tolist())
    things = {}; own = {k[0] for k in BINS}
    if 'seatL' in own:
        for n in S:
            if n.startswith('seat'): things[n] = tris('seatL', False, v3(S[n]['at']) - v3(S['seatL']['at']))
    for n in ('doorL', 'doorBL'):
        if n in own: things[n] = tris(n)
    h = c['helm']; ct, st = cos(h['tilt']), sin(h['tilt']); ring_ = [(h['at'][0] - R * cos(a), h['at'][1] + R * sin(a) * ct, h['at'][2] + R * sin(a) * st) for a in span(0, TAU, 32)[:-1] for R in (h['r'] - .015, h['r'] + .015)]; n = len(ring_) // 2
    if h['kind'] not in ('tiller',): things['wheel'] = (np.array(ring_), np.array([t for i in range(n) for t in ((2 * i, 2 * i + 1, (2 * i + 2) % (2 * n)), (2 * i + 1, (2 * i + 3) % (2 * n), (2 * i + 2) % (2 * n)))]))
    G0 = S['gearbox']; w, d = G0['size'][0] / 2 + .017, G0['size'][2] / 2 + .035; top_ = max(c['lever'][1] - .13, G0['at'][1] + G0['size'][1] / 2 + .012); lo = s_floor = NUM['look'][id]['floor'] + .03; X_ = [(G0['at'][0] + a * w, y, G0['at'][2] + b * d) for y in (lo, top_) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; things['gearhood'] = (np.array(X_), np.array([t for i in range(4) for t in ((i, (i + 1) % 4, 4 + i), ((i + 1) % 4, 4 + (i + 1) % 4, 4 + i))] + [(4, 5, 6), (4, 6, 7)]))
    names = list(things); B = {n: tree(things[n]) for n in names}; sh = tris('shell'); bs = tree(sh) if sh else None; out = []
    def say(a, b, ta, pairs):
        if not pairs: return
        P = ta[0][ta[1][sorted({p[0] for p in pairs})]].reshape(-1, 3); lo_, hi_ = P.min(0), P.max(0); out.append((len(pairs), f"{a}/{b} {len(pairs)}: x {lo_[0]:.2f}..{hi_[0]:.2f} y {lo_[1]:.2f}..{hi_[1]:.2f} z {lo_[2]:.2f}..{hi_[2]:.2f}"))
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if not (a.startswith('door') and b.startswith('door')): say(a, b, things[a], B[a].overlap(B[b]))
        if bs and a not in ('gearhood',) and not a.startswith('door'): say(a, 'shell', things[a], B[a].overlap(bs))
    for n, t in sorted(out, reverse=True)[:12]: print('  clash', t)


def _all(part):
    """every piece of a part, as it was drawn: [(points, normals, corners, kind, name)], those of the right side as well"""
    return [(P * [m, 1, 1], N * [m, 1, 1], I[:, ::m], k[2], k[1]) for k, l in BINS.items() if k[0] == part and k[2] not in ('glow',) for P, N, C, U, I in l for m in ((1, -1) if k[3] else (1,)) if len(I)]
def _where(P): a, b = P.min(0), P.max(0); return f"x {a[0]:.2f}..{b[0]:.2f} y {a[1]:.2f}..{b[1]:.2f} z {a[2]:.2f}..{b[2]:.2f}"
def loose(gap=.004):
    """pieces that hang in the air: nothing of the same part is nearer than `gap`"""
    for part in sorted({k[0] for k in BINS}):
        L = _all(part)
        if len(L) < 2: continue
        V = np.concatenate([l[0] for l in L]); o = np.cumsum([0] + [len(l[0]) for l in L]); T = np.concatenate([l[2] + o[i] for i, l in enumerate(L)]); own = np.repeat(np.arange(len(L)), [len(l[2]) for l in L]); tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); up = list(range(len(L)))
        def top(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        for i, l in enumerate(L):
            Q = np.unique(np.round(l[0], 3), axis=0); Q = Q[::max(1, len(Q) // 60)]
            for p in Q:
                for h in tree.find_nearest_range(Vector(p), gap): up[top(i)] = top(int(own[h[2]]))
        if len({top(i) for i in range(len(L))}) > 1:                    # those still alone: do they cross a big face somewhere in its middle?
            for i, l in enumerate(L):
                if sum(1 for j in range(len(L)) if top(j) == top(i)) > len(L) / 2: continue
                for a, b in BVHTree.FromPolygons(l[0].tolist(), l[2].tolist()).overlap(tree):
                    if own[b] != i: up[top(i)] = top(int(own[b]))
        G_ = {}
        for i in range(len(L)): G_.setdefault(top(i), []).append(i)
        S_ = sorted(G_.values(), key=lambda g_: -sum(len(L[i][2]) for i in g_))
        for g_ in S_[1:9]: print(f'  loose {part}: {len(g_)} pieces ({L[g_[0]][3]}) {_where(np.concatenate([L[i][0] for i in g_]))}')
        if len(S_) > 9: print(f'  loose {part}: and {len(S_) - 9} more')
def fights(d=.0009):
    """two faces in the same place, looking the same way: they flicker"""
    for part in sorted({k[0] for k in BINS}):
        L = _all(part); V = np.concatenate([l[0] for l in L]); o = np.cumsum([0] + [len(l[0]) for l in L]); T = np.concatenate([l[2] + o[i] for i, l in enumerate(L)]); own = np.repeat(np.arange(len(L)), [len(l[2]) for l in L]); A = V[T]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); s = np.linalg.norm(n, axis=1); big = np.nonzero(s > 2e-4)[0]; tree = BVHTree.FromPolygons(V.tolist(), T.tolist()); hit = {}
        for i in big:
            for w in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)):
                for co, no, j, _ in tree.find_nearest_range(Vector((A[i] * np.array(w)[:, None]).sum(0) / sum(w)), d):
                    if own[j] != own[i] and s[j] > 0 and float(n[i].dot(n[j])) / (s[i] * s[j]) > .985: hit.setdefault(tuple(sorted((int(own[i]), int(own[j])))), set()).add(int(i))
        for (a, b), q in sorted(hit.items(), key=lambda x: -sum(s[i] for i in x[1]))[:10]: print(f'  flicker {part}: {L[a][3]}/{L[a][4]} on {L[b][3]}/{L[b][4]}, {sum(s[i] for i in q) * 5000:.0f} cm2, {_where(A[sorted(q)].reshape(-1, 3))}')


def write(id):
    if os.environ.get('CLASH'): clash(id); fights()
    if 'radio' not in ANCHOR and NUM['cars'].get(id, {}).get('slots', {}).get('seatL'): print('  NO RADIO SLOT: call radio_slot()')
    loose(); _shade(); q = .0003; out = {'q': q, **({'a': dict(ANCHOR)} if ANCHOR else {}), 'm': []}; total = {}
    for (part, name, kind, half_), l in sorted(BINS.items(), key=lambda x: (x[0][0] != 'shell', x[0][0], x[0][1])):
        P = np.concatenate([x[0] for x in l]); N = np.concatenate([x[1] for x in l]); C = np.concatenate([x[2] for x in l]); uv = all(x[3] is not None for x in l) and len(l) == 1 and kind in ('paint', 'glass'); U = l[0][3] if uv else np.zeros((len(P), 2)); I = []; o = 0
        for x in l: I.append(x[4].ravel() + o); o += len(x[0])
        I = np.concatenate(I); C = np.clip(np.sqrt(np.clip(C, 0, 1)) * 127, 0, 127); rows = np.concatenate([np.round(P / q), np.round(N * 63), np.round(C), np.round(np.clip(U, 0, 1) * 1023)], 1)[I].astype(np.int32)
        uq, inv = np.unique(rows, axis=0, return_inverse=True); inv = inv.ravel(); t = inv.reshape(-1, 3); ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); inv = t[ok].ravel(); first = np.full(len(uq), len(inv)); np.minimum.at(first, inv, np.arange(len(inv))); order = np.argsort(first, kind='stable'); order = order[first[order] < len(inv)]; rank = np.full(len(uq), -1); rank[order] = np.arange(len(order)); uq = uq[order]; inv = rank[inv]
        zz = lambda c: (lambda d: ((d << 1) ^ (d >> 31)))(np.diff(c, prepend=0).astype(np.int32)); two = lambda a: (a & 255).astype(np.uint8).tobytes() + (a >> 8 & 255).astype(np.uint8).tobytes(); topI = np.maximum.accumulate(np.concatenate([[0], inv[:-1] + 1])) if len(inv) else inv
        raw = b''.join(two(zz(uq[:, i])) for i in range(3)) + b''.join(zz(uq[:, i]).astype(np.uint8).tobytes() for i in range(3, 9)) + (b''.join(two(zz(uq[:, i])) for i in (9, 10)) if uv else b'') + two(topI - inv); m = {'p': part, 'n': name, 'k': kind, 'v': len(uq), 'i': len(inv), 'd': base64.b64encode(zlib.compress(raw, 9)[2:-4]).decode()}
        if half_: m['h'] = 1
        if uv: m['u'] = 1
        out['m'].append(m); total[part] = total.get(part, 0) + len(inv) // 3 * (2 if half_ else 1)
    os.makedirs(OUT, exist_ok=True); s = json.dumps(out, separators=(',', ':')); t = f'{OUT}/{id}.{os.getpid()}.tmp'; open(t, 'w', newline='').write(s); os.replace(t, f'{OUT}/{id}.json'); index(); big = sorted(((sum(len(x[4]) for x in l) * (2 if k[3] else 1), k) for k, l in BINS.items()), reverse=True, key=lambda x: x[0]); print('  most: ' + ', '.join(f'{k[0]}/{k[1]} {n}' for n, k in big[:9])); print(f'DONE {id}: {sum(total.values())} triangles, {len(s) // 1024} KB, {time.time() - T0[0]:.0f} s: ' + ', '.join(f'{k} {v}' for k, v in total.items()))


def index():
    l = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json')); s = '// written by tools/forge/car.py: one file per car\n' + ''.join(f"import {n} from './{n}.json';\n" for n in l) + 'export default { ' + ', '.join(l) + ' };\n'; t = f'{OUT}/index.js.{os.getpid()}'; open(t, 'w', newline='').write(s); os.replace(t, f'{OUT}/index.js')


T0 = [0]; CARS = {}
def car(f): CARS[f.__name__] = f; return f
def run():
    for n in F.ARGS or list(CARS):
        if n not in CARS: print('no such car here:', n); continue
        F.fresh(); MATS.clear(); BYK.clear(); BINS.clear(); ANCHOR.clear(); CUR.part, CUR.name, CUR.half = 'shell', None, False; T0[0] = time.time(); CARS[n](); write(n)
