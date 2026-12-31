import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from person import *
import random


# ---- things several of them share
def flow(s, mat, n=170, low=lambda a: -.02, length=lambda a, u: .09, dirs=None, w=.030, th=.014, lift=.006, seed=1, tris=2600, base='#1b120c', start=0.):
    """a head of hair: locks from all over the skull. a: 0 front .. pi back, u: 0 crown .. 1 lower edge"""
    r = random.Random(seed); L = []; e = lambda a: low(a); s.cowl(s.plain(base, .9, 0.), .005, lambda a: e(a) + .012, tris=320)
    for i in range(n):
        u = start + (1 - start) * ((i + .5) / n) ** .72; an = i * 2.39996 % TAU; a = an if an < PI else TAU - an; lat0 = math.asin(clamp((e(a) - .035) / .11, -.95, .95)); lat = lerp_(PI / 2, lat0, u); d = np.array([sin(an) * cos(lat), sin(lat), cos(an) * cos(lat)]); p, nn = s.ray(d); side = np.array([sin(an), 0, cos(an)]); q = dirs(an, a, u) if dirs else [side * .8 + [0, -.4, 0], side * .15 + [0, -1, 0]]
        L.append((p + d * (lift + .004 * r.random()), [np.array(x, float) + [r.uniform(-.16, .16), r.uniform(-.1, .1), r.uniform(-.16, .16)] for x in q], length(a, u) * r.uniform(.8, 1.15), w * r.uniform(.8, 1.25), th))
    return s.locks(L, mat, tris)
lerp_ = lambda a, b, t: a + (b - a) * t


def moustache(s, mat, w=.036, h=.016, droop=.6, n=11, thick=.012, length=.030):
    L = []
    for i in range(n):
        for k in (1, -1): t = i / (n - 1); p = s.face(k * w * (.06 + .86 * t), s.lipY + .0115 + h * .25 * (1 - t)); L.append((p + [0, .003, .000], [(k * (.35 + t), -.55, .55), (k * (.7 + .3 * t), -droop * (.6 + t), -.25 * t)], length * (.8 + .5 * t), .011, thick))
    s.locks(L, mat, 700, seg=4, sides=5)


def beard(s, mat, length=.09, n=90, up=.030, thick=.014, seed=3, width=.030, tris=1900, high=.055):
    r = random.Random(seed); L = []; H = s.H
    for i in range(n):
        a = (i * .61803) % 1 * 2 - 1; v = ((i + .5) / n); y = lerp_(H['chin'] - .012, s.lipY - .012 + high * abs(a) ** 1.6, v); an = a * 1.45; c = np.array([0, y, H['z'] + .01]); d = Vector((sin(an), 0, cos(an))); h = s.tree.ray_cast(Vector(c) + d * .3, -d, .4)
        if not h[0]: continue
        p = np.array(h[0]); o = np.array([sin(an), 0, cos(an)]); ll = length * (1 - .55 * abs(a)) * (.65 + .5 * (1 - v)) * r.uniform(.8, 1.15); L.append((p + o * .001, [o * .9 + [0, -.7, 0], o * .1 + [0, -1, .05]], ll, width * r.uniform(.8, 1.2), thick))
    s.locks(L, mat, tris, seg=4)


def rim(s, y, off): return [np.array(s.ray((sin(a), 0, cos(a)))[0]) for a in ()]
def oval(s, y, off=.012, n=28):
    """a level line round the skull at height y (from the middle of the head)"""
    P = []
    for i in range(n): a = TAU * i / n; p, _ = s.ray((sin(a) * .11, y - .035, cos(a) * .11)); o = np.array([sin(a), 0, cos(a)]); P.append(np.array([p[0], s.H['y'] + y, p[2]]) + o * off)
    return P


def crown(s, mat, y, off, prof, tris=900, dent=None, tilt=0.):
    """the upper part of a hat: rings over the oval at y; prof [(height, scale), ...] up to the closed top"""
    O = oval(s, y, off, 28); c = np.array([0, 0, s.H['z']]); bm = bmesh.new(); R = []
    for hh, k in prof:
        r = []
        for i, p in enumerate(O): q = np.array([p[0] * k, p[1] + hh + tilt * (p[2] - c[2]), c[2] + (p[2] - c[2]) * k]); q = dent(q, hh, k) if dent else q; r.append(bm.verts.new(g(q)))
        R.append(r)
    for a, b in zip(R, R[1:]):
        for i in range(28): bm.faces.new([a[i], a[(i + 1) % 28], b[(i + 1) % 28], b[i]])
    bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s.own(F._obj(bm, mat, (0, 0, 0), (0, 0, 0), 50), 'head', tris); return O


def brim(s, mat, O, width, shape, tris=800, t=.005, tilt=0.):
    """the brim round the oval O: width(a), shape(a, u) -> height; a 0 = front"""
    bm = bmesh.new(); R = []; n = len(O); z0 = s.H['z']
    for j in range(5):
        u = j / 4; r = []
        for i, p in enumerate(O): a = TAU * i / n; o = np.array([sin(a), 0, cos(a)]); q = p + o * (width(a) * u - .004 * (j == 0)); r.append(bm.verts.new(g(q + [0, shape(a, u) + tilt * (q[2] - z0), 0])))
        R.append(r)
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = F._obj(bm, mat, (0, 0, 0), (0, 0, 0), 60); F.solid(o, t, 0); F.bevel(o, .0016, 1); s.own(o, 'head', tris)


def glasses(s, frame, lens, w=.026, h=.020, y=None, round_=1., r=.0024, z=.006):
    y = s.eye[1] - .002 if y is None else y; fr = s.plain(frame, .4, 0.); le = lens and s.plain(lens, .2, 0.); x = abs(s.eyePts[:, 0]).mean() + .001; zz = max(s.eyePts[:, 2].max(), s.face(x, y + .022)[2]) + z
    for k in (1, -1):
        P = [(k * x + w * math.copysign(abs(cos(a)) ** round_, cos(a)), y + h * math.copysign(abs(sin(a)) ** round_, sin(a)), zz - abs(k * x + w * cos(a) * k * k - k * x) * .12) for a in [TAU * i / 18 for i in range(18)]]; s.own(F.tube([g(p) for p in P], r, fr, seg=6, res=1, closed=True, smooth=False), 'head', 220, 1.2)
        if lens: bm = bmesh.new(); bm.faces.new([bm.verts.new(g((p[0], p[1], p[2]))) for p in P]); o = F._obj(bm, le, (0, 0, 0), (0, 0, 0), 60); F.solid(o, .0025, 0); s.own(o, 'head', 60)
        ear, _ = s.ray((k, -.18, -.15)); s.own(F.tube([g((k * (x + w), y + h * .35, zz)), g((k * (s.H['x'] + .006), y + .002, s.H['z'] + .03)), g((ear[0] + k * .004, y - .005, s.H['z'] - .02))], r * .9, fr, seg=5, res=3), 'head', 60)
    s.own(F.tube([g((-x + w, y + h * .2, zz)), g((0, y + h * .42, zz + .003)), g((x - w, y + h * .2, zz))], r, fr, seg=6, res=3), 'head', 50)


def scarf(s, mat, y=None, r=.016, drop=.0, tris=700, wide=.0, tail=True):
    """cloth round the neck. It hangs from the nape and lies on the chest, 17 degrees down: straight under the chin it went through the mouth of whoever looked at the ground"""
    c, si = cos(.297), sin(.297); lay = lambda p, wx=1.: np.array([p[0] * wx, s.J['head'][1] - .012 + (p[1] - s.J['head'][1] + .012) * c - (p[2] + .04) * si, ((p[1] - s.J['head'][1] + .012) * si + (p[2] + .04) * c) * .92 - .04])
    J = s.J; y = J['head'][1] - .035 if y is None else y; P = []
    for i in range(14):
        a = TAU * i / 14; o = Vector((sin(a), 0, cos(a))); s.ray((0, 0, 1)); h = s.tree.ray_cast(Vector((0, y, J['head'][2])) + o * .4, -o, .5); p = np.array(h[0]) if h[0] else np.array([o.x * .07, y, J['head'][2] + o.z * .07]); P.append(p + np.array(o) * (r * .55 + wide) + [0, -.022 * cos(a) - drop * max(0, cos(a)), 0])
    s.own(F.tube([g(lay(p, 1.14)) for p in P], r, mat, seg=8, res=2, closed=True, radii=[1 + .22 * sin(i * 2.3) for i in range(14)]), 'chest', tris)
    if tail:
        p = P[0]
        for k in (1, -1): s.own(F.tube([g(lay(p + q)) for q in ([k * .004, .0, .004], [k * .022, -.035, .016], [k * .034, -.085, .012])], r * .9, mat, seg=6, res=3, radii=[.6, 1.1, .5]), 'chest', 90)


check = lambda n, c, a, b, size: None
def plaid(c2, size=.05, c3='#e8dcc0'):
    """a woven check over the colour below"""
    def f(n, c):
        sp = n.new('ShaderNodeSeparateXYZ'); n.put(sp.inputs[0], n.pos(1 / size)); t = lambda o, w: n.step(n.math('ABSOLUTE', n.sub(n.math('FRACT', o), .5)), w, w - .03); x, z = sp.outputs[0], sp.outputs[2]; c = n.mix(n.mul(t(x, .25), .62), c, lin(c2)); c = n.mix(n.mul(t(z, .25), .62), c, lin(c2)); th = n.math('MAXIMUM', t(n.add(x, .5), .04), t(n.add(z, .5), .04)); return n.mix(n.mul(th, .55), c, lin(c3))
    return f
def zone(f): return lambda n, uv: f(n, (lambda q: (n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']), q)[1])(n.new('ShaderNodeSeparateXYZ')))      # colour by place: f(n, separated position: 0 = x, 1 = -z, 2 = y)
def trunk(n, p, s): return n.step(n.math('ABSOLUTE', p.outputs[0]), s.J['upperL'][0] + .035, s.J['upperL'][0] + .030)      # 1 on trunk and legs, 0 on hanging arms
def updown(s, up, down, y): return zone(lambda n, p: n.mix(n.math('MAXIMUM', n.step(p.outputs[2], y - .004, y + .004), n.sub(1., trunk(n, p, s))), lin(down), lin(up)))
def place(n): q = n.new('ShaderNodeSeparateXYZ'); n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return q
def onTop(s, n, y): p = place(n); return n.math('MAXIMUM', n.step(p.outputs[2], y - .004, y + .004), n.sub(1., trunk(n, p, s)))


# ---- who they are
@person
def rosa():
    """mends whatever stands still: overalls, a red headscarf, grease on the hands"""
    s = Person('Rosa', sex=0, age=.25, muscle=.6, weight=.60, race=dict(caucasian=.6, african=.4), skin='young_caucasian_female', tone='#b97f56', eyes='brownlight', shape={'eyes/*-eye-scale-incr': .9, 'nose/nose-scale-horiz-incr': .7, 'nose/nose-hump-incr': .5, 'head/head-round': .5, 'mouth/mouth-scale-horiz-incr': .3, 'mouth/mouth-upperlip-volume-incr': .7, 'mouth/mouth-lowerlip-volume-incr': .8, 'cheek/*-cheek-bones-incr': .7})
    s.wear('male_worksuit01', zone(lambda n, p: lin('#3f5d86')), 3600, contrast=.9, dust=.6); s.wear('toigo_ankle_boots_male', '#5a3a26', 700, contrast=.8, dust=.6); s.finishSkin(lips='#a34a40', dirt=.6, blush=.6); s.brows('#2a1a12', h=.010, tilt=.3)
    hair = s.strands('#33211a'); flow(s, hair, 54, lambda a: .062 - .135 * (a / PI) ** 1.1, lambda a, u: .055, tris=900, w=.022, start=.90)
    red = s.plain('#b23a2c', .9, .2, lambda n: n.noise(.02, 1.)); s.cowl(red, lambda a, t: .020 + .006 * sin(a * 9 + t * 4) * t, lambda a: .052 - .075 * (a / PI) ** 1.2)
    H = s.H; s.own(F.ball(.030, g((0, H['y'] - .035, H['back'] - .022)), red, scale=(1.2, .8, .9), seg=10, rings=7), 'head', 90)
    for k in (1, -1): s.own(F.tube([g((0, H['y'] - .035, H['back'] - .026)), g((k * .035, H['y'] - .065, H['back'] - .055)), g((k * .055, H['y'] - .13, H['back'] - .045))], .016, red, seg=6, res=3, radii=[.6, 1.2, .5]), 'head', 80)
    s.write('#c9c3b4')


@person
def walt():
    """thirty years behind the wheel: belly, braces, a beard like a hedge, a cap from a company nobody remembers"""
    s = Person('Walt', age=.7, muscle=.45, weight=1., heft=2.6, skin='old_caucasian_male', tone='#cf9271', eyes='blue', shape={'nose/nose-scale-horiz-incr': 1., 'nose/nose-scale-vert-incr': .4, 'nose/nose-point-width-incr': .9, 'head/head-fat-incr': .8, 'eyes/*-eye-bag-incr': .8, 'ears/*-ear-scale-incr': .7, 'stomach/stomach-pregnant-incr': .8, 'stomach/stomach-tone-decr': .8})
    s.wear('male_casualsuit03', updown(s, '#b0402f', '#43536a', s.J['hips'][1] + .075), 3600, contrast=.8, dust=.45, pattern=lambda n, c: n.mix(onTop(s, n, s.J['hips'][1] + .075), c, plaid('#2b2220', .062)(n, c)))
    s.wear('toigo_ankle_boots_male', '#4d3322', 700, contrast=.8, dust=.5); s.finishSkin(blush=1., dirt=.3); w = s.strands('#b9b1a2', 1.35, .5); s.brows('#c9c2b4', h=.013, thick=.010); beard(s, w, .115, 110, high=.075); moustache(s, w, .042, .02, .7, thick=.016, length=.040); flow(s, w, 64, lambda a: .055 - .12 * (a / PI) ** .8, lambda a, u: .055, tris=900, w=.022, start=.86)
    cap = s.plain('#3c5b4a', .9, .35); net = s.plain('#d8cdb0', .9, .35, lambda n: n.voronoi(.004)); O = crown(s, cap, .062, .018, [(-.004, 1.), (.02, 1.02), (.05, .98), (.075, .82), (.092, .52), (.097, .16)]); H = s.H
    brim(s, cap, O, lambda a: .002 + .078 * max(0., (cos(a) - .30) / .70) ** .5, lambda a, u: -.018 * u * u - .030 * abs(sin(a)) * u, 420); q = np.array(O[0]); s.own(F.slab([(-.034, -.002), (.034, -.002), (.030, .044), (-.030, .044)], .004, g(q + [0, .006, -.001]), net, axis='y', r=.004, rot=(-14, 0, 0)), 'head', 60); s.own(F.ball(.006, g((0, q[1] + .098, H['z'])), cap, seg=8, rings=5), 'head', 30)
    for k in (1, -1):
        P = [];
        for t in range(9): y = lerp_(s.J['hips'][1] + .10, s.J['upperL'][1] + .055, t / 8); x = k * lerp_(.085, .075, t / 8); h = s.tree.ray_cast(Vector((x, y, 1.)), Vector((0, 0, -1)), 2.); P.append(np.array([x, y, (h[0].z if h[0] else 0) + .020]))
        s.own(F.tube([g(p) for p in P], .011, s.plain('#c9a03a', .8, .2), seg=6, res=1), lambda p: s.near(p), 160)
    s.write('#a83c2c')


@person
def dolores():
    """has poured more coffee than there is water: uniform, apron, a tower of hair, cat-eye glasses"""
    s = Person('Dolores', sex=0, age=.62, muscle=.4, weight=.66, skin='middleage_caucasian_female', tone='#d39a78', eyes='green', shape={'eyes/*-eye-scale-incr': .7, 'nose/nose-point-up': .7, 'nose/nose-scale-depth-incr': .5, 'chin/chin-triangle': .5, 'cheek/*-cheek-bones-incr': 1., 'mouth/mouth-scale-horiz-incr': .5, 'mouth/mouth-upperlip-volume-incr': .8, 'mouth/mouth-lowerlip-volume-incr': .8})
    y = s.J['hips'][1] + .10; s.wear('toigo_wool_pants', '#3f6a68', 1500, contrast=.7, dust=.3); s.wear('female_elegantsuit01', lambda n, uv: lin('#d98a86'), 2600, contrast=.35, dust=.25, only=lambda P: P[:, 1] > s.J['hips'][1] - .035, hide='all', puff=.004); s.wear('shoes04', '#e6ddcc', 900, contrast=.6, dust=.5); s.under(s.J['footL'][1] + .10, y); s.finishSkin(lips='#b52a30', blush=1., dirt=.12, lid='#3e5f7a'); s.brows('#7a4326', h=.0065, w=.034, up=.004, tilt=-.2)
    hair = s.strands('#b5542c', 1.6, .4); H = s.H; flow(s, hair, 130, lambda a: .052 - .115 * (a / PI) ** .9, lambda a, u: .075, lambda an, a, u: [np.array([sin(an) * .35, .9, cos(an) * .35]), np.array([-sin(an) * .1, .9, -.25]), np.array([-sin(an) * .7, .2, -.5 * cos(an) - .3])], .034, .020, tris=1700, base='#5e2a16')
    s.own(F.warp(F.ball(.088, g((0, H['top'] + .050, H['z'] - .012)), hair, scale=(.95, 1.0, 1.0), seg=22, rings=14), lambda v: v + v.normalized() * .005 * sin(math.atan2(v.x, v.y) * 3 + v.z * 95)), 'head', 620)
    cream = s.plain('#efe4cc', .9, .15); s.own(F.torus(.078, .012, g((0, H['top'] + .012, H['z'] - .004)), cream, seg=26, n=8), 'head', 260)
    P = lambda x, yy, o=.012: (lambda h: np.array([x, yy, (h[0].z if h[0] else .05) + o]))(s.tree.ray_cast(Vector((x, yy, 1.)), Vector((0, 0, -1)), 2.)); bm = bmesh.new(); R = []; top_, bot = y + .01, s.J['shinL'][1] + .13
    zf = max(P(0, y - .03)[2], P(0, y - .10)[2])
    for j in range(7): t = j / 6; yy = lerp_(top_, bot, t); R.append([bm.verts.new(g((x * lerp_(.13, .155, t), yy - .02 * (1 - abs(x) ** 4) * (j == 6), zf + .024 + .012 * t - .055 * abs(x) ** 2.4))) for x in [k / 4 for k in range(-4, 5)]])
    for a, b in zip(R, R[1:]):
        for i in range(8): bm.faces.new([a[i], a[i + 1], b[i + 1], b[i]])
    o = F._obj(bm, cream, (0, 0, 0), (0, 0, 0), 60); F.solid(o, .004); s.own(o, lambda p: (lambda k: {'hips': k, 'thighL': (1 - k) * clamp(.5 + p[0] * 5), 'thighR': (1 - k) * clamp(.5 - p[0] * 5)})(float(smooth(-.10, .03, p[1] - s.J['hips'][1]))), 300)
    glasses(s, '#25201f', None, .029, .019, round_=.75, r=.0032); s.own(F.slab([(-.028, -.009), (.028, -.009), (.028, .009), (-.028, .009)], .004, g(P(.075, s.J['upperL'][1] - .10, .016)), s.plain('#e8d9a8', .5, 0.), axis='y', r=.003), 'chest', 40)
    s.write('#d98a86')


@person
def otto():
    """raced everything with an engine, came second twice: an old open helmet, goggles, a cream suit with a stripe"""
    s = Person('Otto', age=.45, muscle=.62, weight=.42, skin='middleage_caucasian_male', tone='#c78a66', eyes='grey', shape={'nose/nose-hump-incr': 1., 'nose/nose-scale-vert-incr': .8, 'nose/nose-point-down': .5, 'chin/chin-prominent-incr': 1., 'chin/chin-cleft-incr': 1., 'chin/chin-height-incr': .5, 'cheek/*-cheek-volume-decr': .8, 'eyes/*-eye-scale-incr': .4})
    hip = s.J['hips'][1]; suit = zone(lambda n, p: n.mix(n.mul(n.step(n.math('ABSOLUTE', p.outputs[0]), .062, .058), n.step(n.math('ABSOLUTE', p.outputs[0]), .020, .024)), n.mix(n.mul(trunk(n, p, s), n.mul(n.step(p.outputs[2], hip + .065, hip + .069), n.step(p.outputs[2], hip + .115, hip + .111))), lin('#e2d3ae'), lin('#26313c')), lin('#b8432c')))
    s.wear('male_casualsuit01', suit, 3600, contrast=.55, dust=.4); s.wear('toigo_ankle_boots_male', '#2e2723', 700, contrast=.8, dust=.5); s.finishSkin(stubble=.55, blush=.7, dirt=.35); s.brows('#3b2a1e', h=.011, tilt=-.4); moustache(s, s.strands('#3b2a1e'), .040, .012, .25, thick=.010, length=.030)
    H = s.H; shell = s.mat(lambda n: ((lambda p: n.mix(n.step(n.math('ABSOLUTE', p.outputs[0]), .032, .028), n.mix(n.step(n.noise(.02, 2.), .60, .66), lin('#b8432c'), lin('#8f8a7e')), lin('#e8dcc0')))((lambda q: (n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']), q)[1])(n.new('ShaderNodeSeparateXYZ'))), .35)); s.cowl(shell, .028, lambda a: .060 - .045 * (1 - cos(a)) / 2 - .02 * sin(a), tris=900)
    lea = s.plain('#4a2f20', .7, .2); s.cowl(lea, lambda a, t: .013, lambda a: .056 - .080 * float(smooth(.8, 1.4, a)), tris=600)
    y = H['y'] + .085; 
    for k in (1, -1): p = s.face(k * .034, y, .030); s.own(F.lathe([(.001, .010), (.022, .010), (.027, .004), (.029, -.012), (.026, -.014)], g(p), s.plain('#a9a08c', .4, .1), axis='y', seg=18, rot=(90, 0, k * 14)), 'head', 200); s.own(F.lathe([(.001, .0135), (.021, .0115)], g(p), s.plain('#6f8f8c', .15, 0.), axis='y', seg=14, rot=(90, 0, k * 14)), 'head', 50)
    O = oval(s, .080, .034); s.own(F.tube([g(p) for p in O], .008, lea, seg=6, res=1, closed=True, smooth=False), 'head', 330); scarf(s, s.plain('#d9b13c', .9, .15), r=.017)
    s.write('#e2d3ae')


@person
def nils():
    """measures the desert, writes it down, loses the notebook: bucket hat, thick glasses, a nose burnt by the sun"""
    s = Person('Nils', age=.3, muscle=.25, weight=.22, skin='young_caucasian_male', tone='#e0a68a', eyes='lightblue', build=1., shape={'nose/nose-scale-vert-incr': 1., 'nose/nose-scale-depth-incr': 1., 'nose/nose-point-up': .4, 'head/head-oval': .8, 'neck/neck-scale-vert-incr': .8, 'chin/chin-prominent-decr': .8, 'ears/*-ear-wing-incr': 1., 'ears/*-ear-scale-incr': .8, 'eyes/*-eye-scale-incr': .8})
    s.wear('namuhekam_male_polo_shirt', '#c2a45c', 1900, contrast=.7, dust=.3); s.wear('cortu_cargo_pants', '#6e6a4b', 1700, contrast=.7, dust=.5); s.wear('shoes02', '#7a5a3c', 900, contrast=.8, dust=.5); s.finishSkin(stubble=.2, stub_color='#a0683c', blush=1.3, freckles=.8, dirt=.15); r = s.strands('#b8743a'); s.brows('#a9642f', h=.008, up=.005); moustache(s, r, .026, .010, .4, thick=.009, length=.020); flow(s, r, 70, lambda a: .055 - .115 * (a / PI) ** .8, lambda a, u: .055, tris=1000, base='#6b3c1c', w=.022, start=.86)
    hat = s.plain('#a39468', .95, .35, lambda n: n.noise(.004)); O = crown(s, hat, .058, .016, [(-.006, 1.), (.03, .97), (.066, .90), (.076, .82), (.080, .30)]); brim(s, hat, O, lambda a: .058, lambda a, u: -.034 * u - .004 * sin(a * 5) * u, 600); s.own(F.tube([g(np.array(p) + [0, .006, 0]) for p in O], .006, s.plain('#5a4a32', .9, .2), seg=6, res=1, closed=True, smooth=False), 'head', 330)
    glasses(s, '#3a2c22', None, .027, .024, r=.0036); s.own(F.tube([g(s.face(k * .0, s.J['upperL'][1] + .02, 0) * 0 + p) for k, p in ((0, np.array([.055, s.J['upperL'][1] + .05, s.J['chest'][2] + .02])), (0, np.array([.05, s.J['upperL'][1] - .10, .135])), (0, np.array([0, s.J['upperL'][1] - .20, .155])), (0, np.array([-.05, s.J['upperL'][1] - .10, .135])), (0, np.array([-.055, s.J['upperL'][1] + .05, s.J['chest'][2] + .02])))], .0045, s.plain('#3a2a1e', .7, .1), seg=5, res=5), 'chest', 220)
    p = np.array([0, s.J['upperL'][1] - .235, .160]); s.own(F.boxy((.085, .038, .060), g(p), s.plain('#2f2b28', .5, .2), r=.006), 'chest', 60); s.own(F.lathe([(.001, .030), (.017, .030), (.020, .026), (.020, 0)], g(p + [0, 0, .018]), s.plain('#8f8a7e', .4, .1), axis='y', seg=16, rot=(90, 0, 0)), 'chest', 120)
    s.write('#c2a45c')


@person
def june():
    """no luggage, no hurry: a headband, big round sunglasses, long hair the colour of the road"""
    s = Person('June', sex=0, age=.12, muscle=.5, weight=.42, race=dict(asian=.35, caucasian=.65), skin='young_caucasian_female2', tone='#d59a72', eyes='green', shape={'eyes/*-eye-scale-incr': .9, 'nose/nose-scale-horiz-incr': .4, 'mouth/mouth-scale-horiz-incr': .8, 'mouth/mouth-lowerlip-volume-incr': .6, 'head/head-round': .6})
    s.wear('namuhekam_male_polo_shirt', '#d8643a', 1900, puff=.007, contrast=.7, dust=.2, pattern=lambda n, c: (lambda z: n.mix(n.mul(n.step(n.math('ABSOLUTE', n.sub(z, s.J['upperL'][1] - .16)), .040, .036), 1.), c, n.mix(n.step(n.math('ABSOLUTE', n.sub(z, s.J['upperL'][1] - .16)), .014, .010), lin('#e9b64a'), lin('#efe3c6'))))((lambda q: (n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']), q)[1])(n.new('ShaderNodeSeparateXYZ')).outputs[2])); s.wear('cortu_cargo_pants', '#5a7492', 1700, contrast=.9, dust=.5, puff=.002); s.wear('toigo_ankle_boots_male', '#8a5a34', 700, contrast=.8, dust=.4); s.under(s.J['footL'][1] + .10, s.J['chest'][1]); s.finishSkin(lips='#b8584a', blush=.8, freckles=.5, dirt=.15); hair = s.strands('#a8763c', 1.5, .42); s.brows('#7a5228', h=.008, up=.003)
    y0 = s.J['chest'][1]; flow(s, hair, 190, lambda a: .060 - .115 * float(smooth(.5, 1.7, a)), lambda a, u: .10 + .17 * float(smooth(.5, 1.5, a)) * (.55 + .45 * u), lambda an, a, u: [np.array([sin(an) * .55, -.25 - .6 * u, cos(an) * .45 - .15]), np.array([sin(an) * .04, -1, cos(an) * .04 - .03]), np.array([-sin(an) * .06, -1, .03])], .030, .014, tris=3000, base='#5a3a1c')
    band = s.plain('#a83a4a', .9, .1, lambda n: n.noise(.012, 3.)); O = oval(s, .062, .021); s.own(F.warp(F.tube([g(np.array(p) + [0, .010 * cos(TAU * i / 28) * -1, 0]) for i, p in enumerate(O)], .009, band, seg=8, res=1, closed=True, smooth=False), lambda v: v), 'head', 400); glasses(s, '#d8a23a', '#3a2320', .030, .029, r=.0030)
    s.write('#d8643a')


@person
def cass():
    """herds nothing any more, kept the hat: moustache, striped shirt, a scarf against the dust"""
    s = Person('Cass', age=.5, muscle=.7, weight=.5, race=dict(african=.75, caucasian=.25), skin='middleage_african_male', tone='#7d4e33', eyes='brown', shape={'nose/nose-scale-horiz-incr': .6, 'chin/chin-width-incr': .9, 'head/head-rectangular': .8, 'cheek/*-cheek-bones-incr': .8, 'eyes/*-eye-scale-incr': .5, 'mouth/mouth-lowerlip-volume-incr': .5})
    y = s.J['hips'][1] + .075; s.wear('male_casualsuit03', updown(s, '#d6c7a2', '#3c4c63', y), 3600, contrast=.9, dust=.55, pattern=lambda n, c: (lambda q: n.mix(n.mul(onTop(s, n, y), n.step(n.math('ABSOLUTE', n.sub(n.math('FRACT', n.mul(q.outputs[0], 34.)), .5)), .20, .15)), c, lin('#7a3b2a')))((lambda q: (n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']), q)[1])(n.new('ShaderNodeSeparateXYZ'))))
    s.wear('toigo_ankle_boots_male', '#6b3f22', 700, contrast=.8, dust=.4); s.finishSkin(stubble=.6, stub_color='#1c1512', blush=.4, dirt=.3); dk = s.strands('#2a211c', 1.9, .5); s.brows('#1e1612', h=.012); moustache(s, dk, .044, .016, 1., thick=.013, length=.046); flow(s, dk, 64, lambda a: .055 - .11 * (a / PI) ** .8, lambda a, u: .04, tris=800, w=.018, start=.86)
    hat = s.plain('#8a6440', .9, .3, lambda n: n.noise(.006)); dent = lambda q, hh, k: q - [0, .030 * float(smooth(.05, .10, hh)) * math.exp(-(q[0] / .028) ** 2), 0] - [math.copysign(.016, q[0]) * float(smooth(.03, .10, hh)) * float(smooth(-.02, .06, q[2] - s.H['z'])) * min(1, abs(q[0]) / .02), 0, 0]
    O = crown(s, hat, .058, .016, [(-.006, 1.), (.03, .98), (.07, .92), (.105, .84), (.122, .70), (.126, .30)], 1000, dent); brim(s, hat, O, lambda a: .092 + .012 * cos(2 * a), lambda a, u: .052 * u ** 2 * abs(sin(a)) ** 2 - .020 * u * cos(a) ** 2, 800); s.own(F.tube([g(np.array(p) + [0, .010, 0]) for p in O], .009, s.plain('#3a2418', .7, .1), seg=6, res=1, closed=True, smooth=False), 'head', 330); scarf(s, s.plain('#9c2f2a', .9, .2, lambda n: n.noise(.015, 1.)), r=.018, drop=.02)
    b = s.face(0, y - .012, 0); h = s.tree.ray_cast(Vector((0, y - .02, 1.)), Vector((0, 0, -1)), 2.); s.own(F.boxy((.050, .008, .036), g((0, y - .012, h[0].z + .022)), s.plain('#c9a24a', .35, .1), r=.004), 'hips', 40)
    s.write('#cfc09c')


@person
def bo():
    """sleeps under cars, sometimes on purpose: a knitted cap, a padded jacket, a broken nose"""
    s = Person('Bo', age=.2, muscle=.8, weight=.72, race=dict(asian=.8, caucasian=.2), skin='young_asian_male', tone='#c08a5e', eyes='brown', shape={'nose/nose-scale-horiz-incr': .9, 'nose/nose-greek-incr': .4, 'head/head-square': .8, 'head/head-fat-incr': .4, 'chin/chin-width-incr': .8, 'ears/*-ear-scale-incr': .4, 'eyes/*-eye-scale-incr': .3, 'neck/neck-scale-horiz-incr': .6})
    y = s.J['hips'][1] + .02; s.wear('male_casualsuit05', updown(s, '#5b5f3c', '#39393d', y), 3900, contrast=.75, dust=.5); s.wear('shoes03', '#33291f', 900, contrast=.8, dust=.5); s.finishSkin(stubble=.45, stub_color='#231a15', blush=.6, dirt=.5); s.brows('#1c1512', h=.012, tilt=-.3); dk = s.strands('#1e1815', 1.9, .5); flow(s, dk, 56, lambda a: .050 - .10 * (a / PI) ** .8, lambda a, u: .035, tris=600, w=.018, start=.9); beard(s, dk, .022, 60, thick=.008, width=.018, tris=700, high=.03)
    wool = s.mat(lambda n: ((lambda p, st: (n.mix(st, n.mix(1., p, (.55, .5, .45), 'MULTIPLY'), p)))(n.mix(n.step((lambda q: (n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']), q)[1])(n.new('ShaderNodeSeparateXYZ')).outputs[2], s.H['y'] + .090, s.H['y'] + .094), lin('#c98a2e'), lin('#a5442e')), n.step(n.noise(.004, 1., 1., .5, (1, 1, .12)), .35, .6)), .95, n.noise(.004, 1., 1., .5, (1, 1, .12)))); s.cowl(wool, lambda a, t: .017 + .010 * float(smooth(.70, .74, t)), lambda a: .050 - .035 * (a / PI), tris=1000)
    s.own(F.ball(.024, g((0, s.H['top'] + .030, s.H['z'] - .01)), s.plain('#c98a2e', .95, .1, lambda n: n.noise(.005)), seg=10, rings=7), 'head', 130); s.write('#5b5f3c')


run()
