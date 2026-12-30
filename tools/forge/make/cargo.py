import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
from forge import _obj
from mathutils import noise as nz
# Big goods the robots hand out. Origin: the middle of `size` in GOODS (src/mods/cargo.js); its `face` is where the game sticks the label, on both sides: nothing may stand out there.
# <name>_broken is shown from damage stage 2 on. In Blender's axes: front -y
STENCIL = next((f for f in ('C:/Windows/Fonts/STENCIL.TTF', 'C:/Windows/Fonts/impact.ttf') if os.path.exists(f)), None)
INK = lambda c='#2a211b', **k: paint(color=c, **{**dict(wear=0, dirt=0, rust=0, scratch=0, blotch=.3, rough=.85, metal=0.), **k})      # print is all edge and would be worn away
J = lambda k: random.uniform(-k, k)


# ------------------------------------------------------------------ what several of them need
def deal(c, g='x', **k): return timber('d', grain=g, color=c, tex='rough_wood', **{**dict(own=.2, contrast=.8, wear=.3, dirt=.34, worn='#d8b684'), **k})


def woods(*c, **k): return {g: [deal(q, g, **k) for q in c] for g in 'xyz'}


PINE = ('#dcb07a', '#e8c08c', '#cb9f6a')


def jag(l, h, end, n=5):
    """outline of a board snapped off: whole at 0, splintered at l"""
    e = [(l + (J(.5) + (.5 if i % 2 else -.3)) * end, h / 2 - h * i / n) for i in range(n + 1)]; return [(0, -h / 2), (0, h / 2)] + e


def snapped(L, h, t, at, mat, a, b=0., side=1, end=.05):
    """a board along x of which only the ends are left: a metres on the left, b on the right"""
    for k, l in ((1, a), (-1, b)):
        if l: o = slab(jag(l, h, end), t, (0, 0, 0), mat, 'y', .0012, 1); o.matrix_basis = Matrix.Translation((at[0] - k * L / 2, at[1], at[2])) @ (Matrix.Rotation(PI, 4, 'Z') if k < 0 else Matrix()) @ o.matrix_basis


def case(w, h, d, n, W, gap=.006, z=0., t=.018, lid=False, fill=None, miss={}, battens=True, bands=(), nails=True):
    """a nailed crate: n boards high. miss: {('f'|'b'|'l'|'r'|'t', i): what is left of that board on each side, or None}"""
    H = h / n; nail = darksteel('nail', rust=.6); m = lambda g, i: W[g][i % len(W[g])]
    if fill: b = z - h / 2 + t + .001; boxy((w - 2 * t - .001, d - 2 * t - .001, fill[1] - b), (0, 0, (fill[1] + b) / 2), fill[0], r=0)      # what is in it, or just the dark: hides all inner sides
    for i in range(4): boxy((w - .042, (d - .042) / 4 - .006, t), (0, -d / 2 + .021 + (i + .5) * (d - .042) / 4, z - h / 2 + t / 2 + .001), m('x', i), r=0)
    for i in range(n):
        zz = z - h / 2 + (i + .5) * H
        for s, k in ((-1, 'f'), (1, 'b')):
            y = s * (d / 2 - t / 2)
            if (k, i) in miss:
                if miss[k, i]: snapped(w, H - gap, t, (0, y, zz), m('x', i), *miss[k, i])
            else: boxy((w + J(.004), t, H - gap), (J(.001), y + J(.0008), zz), m('x', i + s), (0, J(.35), 0), .0025, 1)
        for s, k in ((-1, 'l'), (1, 'r')):
            if (k, i) not in miss: boxy((t, d - 2 * t - .002, H - gap), (s * (w / 2 - t / 2 + J(.0008)), 0, zz), m('y', i + s), (J(.35), 0, 0), .0025, 1)
    for x in (-1, 1):
        for y in (-1, 1):
            boxy((.034, .034, h - .03), (x * (w / 2 - t - .017), y * (d / 2 - t - .017), z - .002), m('z', 0), r=0)
            if battens: boxy((.052, .015, h - .004), (x * (w / 2 - .048), y * (d / 2 + .0065), z), m('z', x + 1), (0, J(.4), 0), .003, 1)
    if lid:
        for i in range(4):
            y = -d / 2 + (i + .5) * d / 4
            if ('t', i) in miss:
                if miss['t', i]: o = len(bpy.data.objects); snapped(w, t, d / 4 - .006, (0, y, z + h / 2 + t / 2), m('x', i), *miss['t', i])
            else: boxy((w + .004 + J(.004), d / 4 - .006, t), (J(.002), y, z + h / 2 + t / 2 + J(.0006)), m('x', i + 1), (0, 0, J(.35)), .0025, 1)
    with detail():
        if nails:
            for x in (-1, 1):
                for y in (-1, 1):
                    for i in range(n):
                        for q in (-.24, .24): ball(.0042, (x * (w / 2 - .048) + J(.012), y * (d / 2 + (.0145 if battens else .0005)), z - h / 2 + (i + .5 + q) * H), nail, (1, .4, 1), 8, 5); ball(.004, (x * (w / 2 + .0005), y * (d / 2 - .035), z - h / 2 + (i + .5 + q) * H), nail, (.4, 1, 1), 8, 5)
                    if lid:
                        for i in range(4): ball(.004, (x * (w / 2 - .035), -d / 2 + (i + .5) * d / 4 + y * .025, z + h / 2 + t + .0005), nail, (1, 1, .4), 8, 5)
        st = steel('band', color='#8a8c8d', rust=0, wear=0, dirt=.2, metal=.5)
        for b in bands:                                                                  # steel strapping at these heights
            for s in (-1, 1): boxy((w + .002, .0026, .017), (0, s * d / 2, z + b), st, r=0); boxy((.0026, d, .017), (s * w / 2, 0, z + b), st, r=0); boxy((.0036, .036, .021), (s * w / 2, .05 * s, z + b), st, r=0)
    return nail


def side_text(w, lines, ink):
    """stencilled on both ends: [(text, size, height)]"""
    with detail():
        for s, z, h in lines:
            for a in ('x', '-x'): text(s, z, ((w / 2 + .0005) * (1 if a == 'x' else -1), 0, h), ink, a, .0022, font=STENCIL)


def arrows(w, z, ink, k=1., y=.13):
    with detail():
        for s in (-1, 1):
            for q in (-y, y): slab([(q + a * k, b * k) for a, b in ((-.016, -.05), (.016, -.05), (.016, .005), (.038, .005), (0, .05), (-.038, .005), (-.016, .005))], .0026, (s * w / 2, 0, z), ink, 'x', 0)


DARK = lambda: rubber('dark', color='#191512', dust=0, wear=0)
STRAW = lambda: cloth('straw', color='#c0a05c', own=.1, contrast=1.5, dirt=.4, size=.05, soft=0, wear=0)


def wool(w, d, z, seed=0, amp=.018, n=420, nx=11, ny=9, hole=None):
    """wood wool: a lumpy bed with curls of it that only cost pixels. Returns its height at (x, y)"""
    f = lambda x, y: z + amp * 1.6 * nz.noise(Vector((x * 9, y * 9, seed + .5))) + amp * .7 * nz.noise(Vector((x * 24, y * 24, seed + 3.)))
    M = [cloth('wool%d' % i, color=c, own=.1, contrast=1.3, dirt=.25, size=.09, soft=0, wear=0) for i, c in enumerate(('#b0904f', '#d9bd7c', '#c5a562', '#e6d09a'))]; bm = bmesh.new()
    v = [[bm.verts.new((x, y, f(x, y))) for x in (w * (i / nx - .5) for i in range(nx + 1))] for y in (d * (j / ny - .5) for j in range(ny + 1))]
    for a, b in zip(v, v[1:]):
        for i in range(nx): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = bpy.data.meshes.new('bed'); bm.normal_update(); bm.to_mesh(o); bm.free(); o = put(bpy.data.objects.new('bed', o), M[0]); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    R = random.Random(seed)
    with detail():
        for i in range(n):
            x, y, a, r = R.uniform(-.48, .48) * w, R.uniform(-.48, .48) * d, R.uniform(0, TAU), R.uniform(.012, .05); p = []; c = R.uniform(-1, 1) * 2.6
            for k in range(7): q = a + c * k / 6; x += cos(q) * r * .32; y += sin(q) * r * .32; x = max(-w * .49, min(w * .49, x)); y = max(-d * .49, min(d * .49, y)); p.append((x, y, f(x, y) + .0012 + .0012 * sin(k + i)))
            tube(p, .0013, M[1 + i % 3], 4, 1, smooth=False)
    return f


def set_(objs, at, rot=(0, 0, 0)):
    """a group made round the origin, moved as one"""
    M = Matrix.Translation(at) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    for o in objs: o.matrix_basis = M @ o.matrix_basis
    return objs


def new_since(had): return [o for o in bpy.context.scene.collection.all_objects if o.name not in had]


def group(f, at, rot=(0, 0, 0)): had = {o.name for o in bpy.context.scene.collection.all_objects}; f(); return set_(new_since(had), at, rot)


def rehue(o, hue, near, to, sat=1., val=1.):
    """whatever has this hue in a scan (0..1) gets another one"""
    for m in o.data.materials:
        t = m.node_tree; n = N(t); R = t.nodes['F_color']; C = R.inputs[0].links[0].from_socket; q = n.new('ShaderNodeSeparateColor', mode='HSV'); n.put(q.inputs[0], C); f = n.math('ABSOLUTE', n.sub(q.outputs[0], hue)); k = n.mul(n.step(f, near, near * 1.5, 1., 0.), n.step(q.outputs[1], .12, .25))
        h = n.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = .5 + to - hue; h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; n.put(h.inputs['Color'], C); c = n.mix(k, C, h.outputs[0])
        t.links.new(c, R.inputs[0])
    return o


# ------------------------------------------------------------------ papers: an overfull carton
@thing
def cargo_forms():
    random.seed(11); w, d = .594, .452; cd = card(color='#9d8260', wear=.2, dirt=.6, dirt_size=.12, blotch=.35, bump=.3); cd2 = card('in', color='#ab9270', wear=.3, dirt=.3); ink = INK('#3a3f55'); t = .007; h = .345; z0 = -.2
    for s in (-1, 1):
        o = boxy((w, t, h), (0, s * (d / 2 - t / 2), z0 + h / 2), cd, r=.002, seg=1, cut=5); warp(o, lambda v, s=s: v + Vector((0, s * .004 * sin((v.x / w + .5) * PI), .006 * nz.noise(Vector((v.x * 14, s, 1))) * (v.z > .1))))
        boxy((t, d - .003, h), (s * (w / 2 - t / 2), 0, z0 + h / 2), cd, r=.002, seg=1)
        o = boxy((t * .8, d - .03, .15), (0, 0, -.075), cd2, r=.002, seg=1, cut=3); warp(o, lambda v: v + Vector((.012 * (v.y / d) ** 2, 0, .004 * nz.noise(Vector((v.y * 20, 3, 1)))))); set_([o], (s * (w / 2 + .004), 0, z0 + h - .001), (0, -s * 11, 0))
    boxy((w - .01, d - .01, .008), (0, 0, z0 + .005), cd, r=0)
    P = [paper('p%d' % i, color=c, dirt=.12, wear=0, blotch=.1, coat=lambda n, c, r, m, k: (n.mix(n.mul(n.step(n.noise(.004, 3., 2., .5, (.05, .05, 1)), .42, .62), .5), c, n.mix(1., c, (.35, .31, .25), 'MULTIPLY')), r, m)) for i, c in enumerate(('#e9e2cd', '#dfd3b0'))]; S = [paper('s%d' % i, color=c, dirt=.08, wear=0, blotch=.08) for i, c in enumerate(('#efe9d8', '#e8dba6', '#e2bfae', '#c9d6cf'))]; tw = cloth('twine', color='#a98a55'); ik = INK('#4a4c58', blotch=0)
    for s in (-1, 1):
        z = z0 + .20; x = s * .143
        for i in range(5): k = (.030, .034, .026, .032, .028)[i] + (.006 if s > 0 else 0); boxy((.262 + J(.008), .395 + J(.01), k), (x + J(.006), J(.008), z + k / 2), P[(i + (s > 0)) % 2], (0, 0, J(2.2)), .002, 1); z += k + .0006
        slab([(-.133, -.004), (-.133, .001), (.133, .001), (.133, -.004)], .006, (x, .06, z + .001), tw, 'y', 0); top = z
        with detail():                                                                   # a printed form on top of each pile
            text('FORM 7-B' if s < 0 else 'FORM 7-C', .030, (x - .02, .145, z + .0004), ik, 'z', .001)
            for i in range(8): boxy((.20 if i % 3 else .15, .0022, .0014), (x - (0 if i % 3 else .025), .02 - i * .022, z + .0004), ik, r=0)
            boxy((.05, .03, .0014), (x + .08, .10, z + .0004), INK('#a5402c', blotch=0), r=0); boxy((.044, .024, .0018), (x + .08, .10, z + .0004), P[0], r=0)
    for i, (x, y, a, c) in enumerate(((-.06, -.03, 24, 0), (.12, .06, -33, 2), (.02, -.12, 71, 1), (-.17, .09, -12, 3))):       # loose ones
        o = boxy((.21, .297, .0016), (0, 0, 0), S[c], r=0, cut=3); warp(o, lambda v, i=i: v + Vector((0, 0, .014 * nz.noise(Vector((v.x * 7 + i, v.y * 7, i))) + .035 * max(0, abs(v.y) - .09)))); l = [o]
        with detail():
            for k in range(7): b = boxy((.15 if k % 3 else .10, .0024, .001), (0 if k % 3 else -.025, .09 - k * .026, .0012), ik, r=0, cut=2); warp(b, lambda v, i=i: v + Vector((0, 0, .014 * nz.noise(Vector((v.x * 7 + i, v.y * 7, i))) + .035 * max(0, abs(v.y) - .09)))); l.append(b)
        set_(l, (x, y, top + .010 + i * .004), (J(2), J(2), a))
    side = INK('#3a3f55'); side_text(w, [('FORMS', .12, -.125)], side)
    with detail():                                                                       # gummed tape over the corners and along the bottom
        tp = paper('tape', color='#b9a077', wear=0, dirt=.4)
        for s in (-1, 1):
            boxy((w - .004, .0024, .035), (0, s * d / 2, z0 + .018), tp, r=0)
            for q in (-1, 1): boxy((.030, .0024, h), (s * (w / 2 - .015), q * d / 2, z0 + h / 2), tp, r=0); boxy((.0024, .030, h), (s * w / 2, q * (d / 2 - .015), z0 + h / 2), tp, r=0)
    with detail():
        for s in (-1, 1): boxy((.0024, .05, .10), (s * w / 2, .0, .09), paper(color='#b59a68', wear=0), r=0)
    finish('cargo_forms', tris=1300, tex=512, q=74, cage=.004)


# ------------------------------------------------------------------ mugs in wood wool
def mug(mat, seg=11):
    lathe([(.0, .0), (.036, .0), (.047, .012), (.049, .098), (.0445, .099), (.041, .018), (0, .014)], (0, 0, 0), mat, 'z', seg, 40); tube([(.046, 0, .082), (.066, 0, .084), (.080, 0, .066), (.076, 0, .038), (.045, 0, .022)], .0072, mat, 4, 1, smooth=False)


def shard(mat, a0, a1, z0, z1):
    """a piece of a mug's wall"""
    n = 4; bm = bmesh.new(); q = []
    for r in (.049, .044): q.append([[bm.verts.new((r * cos(a0 + (a1 - a0) * i / n), r * sin(a0 + (a1 - a0) * i / n), z + (.018 * ((i * 7 + 3) % 5 - 2) / 2 if z == z1 else 0))) for i in range(n + 1)] for z in (z0, z1)])
    for i in range(n): bm.faces.new((q[0][0][i], q[0][0][i + 1], q[0][1][i + 1], q[0][1][i])); bm.faces.new((q[1][0][i], q[1][1][i], q[1][1][i + 1], q[1][0][i + 1])); bm.faces.new((q[0][1][i], q[0][1][i + 1], q[1][1][i + 1], q[1][1][i])); bm.faces.new((q[0][0][i], q[1][0][i], q[1][0][i + 1], q[0][0][i + 1]))
    bm.faces.new((q[0][0][0], q[0][1][0], q[1][1][0], q[1][0][0])); bm.faces.new((q[0][0][n], q[1][0][n], q[1][1][n], q[0][1][n])); return _obj(bm, mat, (0, 0, 0), (0, 0, 0), 30)


def mugs(bad):
    random.seed(3); W = woods(*PINE); w, h, d = .656, .415, .512
    case(w, h, d, 3, W, .034, fill=(STRAW(), .090), miss={('f', 2): (.17, .12), ('l', 2): None} if bad else {}); f = wool(w - .045, d - .045, .10, 5, .02)
    M = [china('m%d' % i, color=c, dirt=.12, blotch=.05) for i, c in enumerate(('#e8e0cc', '#c0573a', '#4f8581', '#d6a93c'))]
    P = [(-.225, -.145, 0), (-.075, -.15, 1), (.080, -.145, 2), (.228, -.15, 0), (-.228, .0, 2), (-.07, .01, 0), (.075, .0, 3), (.225, .01, 1), (-.22, .15, 3), (-.07, .155, 1), (.085, .15, 0), (.228, .15, 2)]
    for i, (x, y, c) in enumerate(P):
        z = f(x, y) - .012
        if bad and i in (0, 1, 2, 5, 6, 8, 11):
            for k in range(2 if i % 2 else 3): group(lambda: shard(M[c], 0, 1.2 + J(.4), 0, .05 + J(.02)), (x + J(.05), y + J(.05), f(x, y) + .012), (J(80), 90 + J(50), J(180)))
            if i == 2: group(lambda: shard(M[c], 0, 1.7, 0, .07), (x + .06, -.285, -.195), (90, 20, 30))
        elif bad and i in (3, 10): group(lambda: mug(M[c]), (x, y, z + .035), (70, 20, J(180)))
        elif i in (4, 10): group(lambda: mug(M[c]), (x, y, z + .098), (180 + J(5), J(5), J(180)))
        elif i == 7: group(lambda: mug(M[c]), (x - .01, y, z + .05), (78, 0, 40))
        else: group(lambda: mug(M[c]), (x, y, z), (J(9), J(9), random.uniform(0, 360)))
    if bad: boxy((.30, .016, .10), (-.10, -.272, -.13), W['x'][1], (12, 24, 4), .002, 1)
    ink = INK(); side_text(w, [('MUGS', .115, .0), ('FRAGILE', .080, -.138)], ink)
    finish('cargo_mugs' + bad, tris=1050 if bad else 1450, tex=416 if bad else 512, q=64 if bad else 68, cage=.004)


@thing
def cargo_mugs(): mugs('')


@thing
def cargo_mugs_broken(): mugs('_broken')


# ------------------------------------------------------------------ a stone bust with a gilt wreath, on its plinth, on a skid
def leaf(l, w, t, mat):
    bm = bmesh.new(); a, b, c, d, e, f = [bm.verts.new(p) for p in ((0, 0, 0), (l * .45, w / 2, 0), (l, 0, t), (l * .45, -w / 2, 0), (l * .45, 0, t), (l * .45, 0, -t * .3))]
    for q in ((a, d, e), (d, c, e), (c, b, e), (b, a, e), (a, f, d), (d, f, c), (c, f, b), (b, f, a)): bm.faces.new(q)
    return _obj(bm, mat, (0, 0, 0), (0, 0, 0), 60)


def bust(bad):
    random.seed(8); W = woods('#a98254', '#b98f5e', '#96704a'); st = surface('marble', color='#cfc9ba', tex='concrete_wall_003', size=.5, contrast=.5, own=.15, rough=.45, bump=.15, wear=.15, worn='#e2ddd0', worn_metal=0, dirt=.4, dirt_color='#5d5140', scratch=.05, blotch=.25, soft=.003); raw = surface('raw', color='#d9d3c6', tex='concrete_wall_003', size=.12, rough=.9, bump=1., wear=0, dirt=.15, scratch=0)
    for y in (-.19, 0, .19): boxy((.515, .13, .022), (0, y, -.511), W['x'][int(y > 0)], (0, 0, J(.6)), .003, 1)
    for x in (-.2, 0, .2): boxy((.07, .515, .076), (x, 0, -.561), W['y'][int(x > 0) + 1], r=.003, seg=1)
    for s in (-1, 1): boxy((.46, .034, .034), (0, s * .234, -.484), W['x'][2], r=.003, seg=1); boxy((.034, .43, .034), (s * .234, 0, -.484), W['y'][0], r=.003, seg=1)
    base = boxy((.43, .43, .05), (0, 0, -.476), st, r=.008); die = boxy((.396, .396, .36), (0, 0, -.285), st, r=.004, seg=1); strip = boxy((.42, .42, .016), (0, 0, -.103), st, r=.006); capm = boxy((.455, .455, .034), (0, 0, -.079), st, r=.007, seg=1, cut=3)
    a = scan('marble_bust_01', fit=('z', .655), at=(0, .01, .268), dirt=.25); P = np.array([v.co for v in a.data.vertices]); g = brass('gilt', color='#c39a3c', dirt=.45, wear=.25, rough=.3); r = P[np.abs(P[:, 2] - .475) < .012]; c, e = (r.max(0) + r.min(0)) / 2, (r.max(0) - r.min(0)) / 2; had = {o.name for o in bpy.context.scene.collection.all_objects}
    print('  head at', c, e)
    for s in (-1, 1):                                                                    # two twigs that meet over the forehead
        rim = lambda q: Vector((c[0] + s * (e[0] + .006) * sin(q), c[1] - (e[1] + .006) * cos(q), .475 + .030 * cos(q)))
        tube([rim(.05 + i * .36) for i in range(8)], .0045, g, 5, 1, smooth=False)
        for i in range(12 if not bad else 8):
            q = .16 + i * .215; p, u = rim(q), rim(q - .1) - rim(q); out = Vector((p.x - c[0], p.y - c[1], 0)).normalized(); up = Vector((0, 0, 1)); x = (u.normalized() + up * (.75 if i % 2 else -.55) + out * .35).normalized(); y = out.cross(x).normalized(); z = x.cross(y); l = leaf(.088, .044, .012, g); l.matrix_basis = Matrix.Translation(p + out * .004) @ Matrix((x, y, z)).transposed().to_4x4()
    wreath = new_since(had); nail = darksteel(rust=.5)
    if bad:
        # split across the face, the upper piece slid off; one corner of the plinth gone
        a.data.materials.append(raw); no = Vector((.42, .12, 1)).normalized(); co = Vector((0, 0, .395)); b = copy(a)
        for o, inner in ((a, False), (b, True)):
            bm = bmesh.new(); bm.from_mesh(o.data); q = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=not inner, clear_inner=inner); ed = [x for x in q['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]; new = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ed)['geom']
            for x in new:
                if isinstance(x, bmesh.types.BMFace): x.material_index = len(o.data.materials) - 1; x.smooth = False; x.normal_update(); (x.normal.dot(no) * (-1 if inner else 1) < 0) and x.normal_flip()
            bm.to_mesh(o.data); bm.free()
        M = Matrix.Translation((.036, -.010, -.004)) @ Matrix.Translation(co) @ Matrix.Rotation(math.radians(9), 4, 'Y') @ Matrix.Rotation(math.radians(-13), 4, no) @ Matrix.Translation(-co); b.matrix_basis = M @ b.matrix_basis; T_ = Matrix.Translation((.004, -.02, -.012)) @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(13), 4, 'Y') @ Matrix.Translation(-Vector(c))
        for o in wreath: o.matrix_basis = M @ T_ @ o.matrix_basis
        for o, p, k in ((capm, (.23, -.23, -.07), .085), (die, (-.21, -.21, -.44), .075), (strip, (.23, -.23, -.09), .095), (die, (.2, -.21, -.13), .06)):
            q = ball(k, p, raw, (1, 1, 1.2), 9, 6, (20, 30, 10)); lumps(q, .04, .02, 2); cut(o, q)
        for p, k in (((.20, -.215, -.468), .030), ((-.215, .10, -.47), .022), ((-.13, -.225, -.485), .016)): lumps(ball(k, p, raw, (1.3, 1, .7), 8, 5, (10, 20, 40)), .02, .012, 4)
        dk = INK('#3b342b', blotch=0)
        with detail():
            for l in ([(.19, -.12), (.15, -.15), (.155, -.20), (.10, -.235), (.115, -.30), (.05, -.35), (.06, -.42), (.03, -.46)], [(.10, -.235), (.04, -.225), (-.02, -.26)], [(-.19, -.38), (-.12, -.36), (-.09, -.30)]): tube([(x, -.198, z) for x, z in l],   .0034, dk, 4, 1, smooth=False, radii=[1.3 - i * .1 for i in range(len(l))])
    with detail():
        for x in (-.2, 0, .2):
            for y in (-.23, -.15, -.04, .04, .15, .23): ball(.0045, (x + J(.01), y, -.4995), nail, (1, 1, .4), 8, 5)
        for a_ in ('x', '-x', '-y'): text('ANON.', .062, {'x': (.1985, 0, -.27), '-x': (-.1985, 0, -.27), '-y': (0, .1985, -.27)}[a_], INK('#6d6352'), a_, .0014)
    finish('cargo_bust' + bad, tris=3400 if bad else 4600, tex=512 if bad else 640, q=68 if bad else 72, ao=.7)


@thing
def cargo_bust(): bust('')


@thing
def cargo_bust_broken(): bust('_broken')


# ------------------------------------------------------------------ live cables: the game's five tails come up out of the coils
@thing
def cargo_cables():
    random.seed(5); W = woods('#a48c66', '#b39a70', '#947d5a', worn='#b59b72'); w, h, d = .592, .49, .592; case(w, h, d, 4, W, .008, fill=(DARK(), .10), bands=(-.185,))
    C = [rubber('c%d' % i, color=c, rough=.55, dirt=.35, dust=.12, scratch=.2) for i, c in enumerate(('#24252a', '#8e3026', '#cba733', '#39597a'))]
    for i, (x, y, R, z, a, b, c) in enumerate(((-.02, .01, .225, .125, 3, -4, 0), (.06, .05, .165, .148, -7, 5, 2), (-.09, -.05, .150, .158, 6, 8, 1), (.09, -.10, .125, .172, -9, -6, 3), (-.06, .10, .125, .180, 9, -5, 0))):
        p = [(R * cos(q) * (1 + .07 * sin(3 * q + i)), R * sin(q) * (1 + .07 * cos(2 * q + i)), .008 * sin(2 * q + i)) for q in (j / 20 * TAU for j in range(20))]; set_([tube(p, .0165, C[c], 6, 1, True, False)], (x, y, z), (a, b, 0))
    ye, bk = INK('#d3a52c'), INK('#1f1d1c')
    with detail():                                                                       # hazard stripes on the top boards
        for s in (-1, 1):
            boxy((w - .15, .0024, .10), (0, s * d / 2, .184), ye, r=0); boxy((.0024, d - .03, .10), (s * w / 2, 0, .184), ye, r=0)
            for i in range(5): x = -.19 + i * .095; q = [(x - .042, -.05), (x - .006, -.05), (x + .042, .05), (x + .006, .05)]; slab(q, .0036, (0, s * d / 2, .184), bk, 'y', 0); slab([(a * 1.15, b) for a, b in q], .0036, (s * w / 2, 0, .184), bk, 'x', 0)
            slab([(-.085, -.075), (.085, -.075), (0, .075)], .0026, (s * w / 2, 0, -.02), ye, 'x', 0); slab([(.012, .040), (-.030, -.018), (-.004, -.014), (-.016, -.060), (.030, .002), (.004, -.002)], .0038, (s * w / 2, 0, -.018), bk, 'x', 0)
    finish('cargo_cables', tris=1600, tex=512, q=70, cage=.004)


# ------------------------------------------------------------------ a school globe off its stand
LAND = [[(-168, 66), (-162, 60), (-150, 60), (-140, 60), (-131, 54), (-124, 47), (-124, 40), (-117, 32), (-110, 23), (-105, 20), (-95, 16), (-88, 13), (-83, 8), (-78, 9), (-83, 15), (-88, 16), (-87, 21), (-91, 19), (-97, 22), (-97, 27), (-90, 30), (-83, 29), (-81, 25), (-80, 32), (-75, 36), (-70, 42), (-65, 44), (-60, 47), (-66, 50), (-56, 52), (-62, 58), (-70, 61), (-78, 62), (-78, 55), (-82, 53), (-88, 57), (-94, 60), (-92, 66), (-82, 68), (-95, 72), (-115, 69), (-128, 70), (-141, 70), (-156, 71)],
    [(-45, 60), (-53, 66), (-55, 70), (-68, 76), (-60, 82), (-30, 83), (-20, 76), (-24, 70), (-38, 65)], [(-77, 8), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-35, -6), (-39, -14), (-41, -22), (-48, -27), (-54, -34), (-58, -38), (-65, -42), (-68, -50), (-67, -55), (-74, -52), (-73, -40), (-70, -20), (-76, -14), (-81, -5), (-79, 2)],
    [(-17, 15), (-16, 23), (-9, 32), (-5, 36), (10, 37), (11, 33), (20, 31), (32, 31), (35, 27), (38, 20), (43, 12), (51, 12), (44, 2), (40, -5), (40, -15), (35, -21), (32, -28), (26, -34), (18, -34), (13, -22), (13, -10), (9, 0), (8, 4), (-5, 5), (-13, 9)],
    [(-9, 37), (-9, 43), (-1, 44), (-4, 48), (2, 51), (8, 54), (11, 57), (13, 54), (21, 55), (24, 59), (29, 60), (22, 61), (24, 65), (18, 62), (17, 57), (12, 56), (10, 59), (5, 60), (12, 66), (20, 70), (30, 71), (41, 67), (35, 64), (45, 67), (60, 69), (70, 73), (85, 74), (104, 78), (115, 74), (140, 73), (160, 70), (180, 69), (178, 64), (163, 60), (163, 55), (157, 51), (156, 58), (142, 59), (136, 54), (141, 50), (131, 43), (128, 40), (129, 35), (126, 35), (125, 40), (118, 39), (122, 37), (119, 34), (122, 30), (117, 23), (108, 21), (109, 13), (105, 9), (100, 13), (103, 2), (100, 6), (98, 16), (94, 17), (89, 22), (80, 15), (78, 8), (73, 17), (70, 22), (61, 25), (57, 26), (50, 30), (52, 24), (59, 22), (52, 16), (44, 13), (39, 21), (35, 28), (36, 36), (27, 37), (28, 41), (40, 41), (38, 46), (30, 46), (28, 43), (23, 40), (23, 36), (19, 41), (13, 45), (18, 40), (16, 38), (9, 44), (3, 42), (0, 39), (-5, 36)],
    [(114, -22), (114, -34), (124, -33), (132, -32), (138, -35), (146, -39), (153, -32), (153, -25), (146, -19), (142, -11), (140, -17), (136, -12), (130, -12), (122, -18)], [(44, -25), (50, -15), (49, -12), (44, -17)], [(-5, 50), (1, 51), (0, 53), (-2, 57), (-5, 58), (-4, 54)], [(131, 32), (140, 36), (142, 43), (141, 45), (139, 39), (133, 35)], [(109, 1), (117, 7), (119, 1), (115, -4)], [(95, 5), (105, -5), (103, -1)], [(131, -1), (141, -3), (150, -10), (141, -9)], [(173, -35), (178, -38), (168, -46), (167, -44)], [(-62, 66), (-80, 73), (-88, 73), (-70, 63), (-65, 62)], [(-24, 64), (-15, 64), (-14, 66), (-22, 66)], [(-84, 22), (-75, 20), (-78, 22)], [(120, 18), (126, 7), (122, 10)]]


def world(W=1536):
    """a school map of the world, countries made up, as a picture (0..360 by 180 degrees)"""
    H = W // 2; X, Y = np.meshgrid((np.arange(W) + .5) / W * 360 - 180, (np.arange(H) + .5) / H * 180 - 90); R = np.random.default_rng(4); wob = lambda k, a: sum(a / (i + 1) * np.sin(X * f + p) * np.cos(Y * g + q) for i, (f, g, p, q) in enumerate(R.uniform((.15 * k, .15 * k, 0, 0), (.6 * k, .6 * k, 6, 6), (5, 4)))); x, y = X + wob(1.4, 1.1), Y + wob(1.4, .9); land = np.zeros_like(X, bool)
    for P in LAND:
        q = np.zeros_like(land)
        for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
            if b != d: q ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / (d - b) + a)
        land |= q
    land |= y < -71 + 5 * np.sin(np.radians(X * 2 + 40)); S = np.stack([R.uniform(-180, 180, 190), np.degrees(np.arcsin(R.uniform(-.99, .99, 190)))], 1); best = np.full(X.shape, 1e9); snd = best.copy(); who = np.zeros(X.shape, int); k = np.cos(np.radians(Y)); xx, yy = X + wob(3, 1.3), Y + wob(3, 1.)
    for i, (a, b) in enumerate(S): d = np.hypot(((xx - a + 180) % 360 - 180) * k, yy - b); near = d < best; snd = np.where(near, best, np.minimum(snd, d)); who = np.where(near, i, who); best = np.where(near, d, best)
    pal = np.array([lin(c) for c in ('#d9bd6a', '#c98a5b', '#a9b06a', '#d6a08f', '#c7b48b', '#8fa67d', '#cf9c4e')]); im = np.where(land[..., None], pal[who % 7], np.array(lin('#6f9fa3'))); edge = land & ((snd - best) < .5); im[edge] = lin('#7d5b43'); im[land & (np.abs(Y) > 74)] = lin('#e4e0d2')
    e = land ^ np.roll(land, 1, 0) | land ^ np.roll(land, 1, 1); e |= np.roll(e, 1, 0) | np.roll(e, 1, 1); im[e] = lin('#3f5f66'); halo = ~land
    for s in (2, 5, 8): halo &= ~(np.roll(land, s, 0) | np.roll(land, -s, 0) | np.roll(land, s, 1) | np.roll(land, -s, 1))
    im[~land & ~halo & ~e] = lin('#8fb7b4'); line = (np.abs((X + 7.5) % 15 - 7.5) * k < .16) & (np.abs(Y) < 76) | (np.abs((Y + 7.5) % 15 - 7.5) < .16); im[line] = im[line] * .72; im[np.abs(Y) < .55] = lin('#b5432f'); f = f'{CACHE}/world_{os.getpid()}.png'; g = np.ones((H, W, 4), np.float32); g[..., :3] = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055); b = bpy.data.images.new('world', W, H); b.pixels.foreach_set(g.ravel()); b.filepath_raw = f; b.file_format = 'PNG'; b.save(); return f


def globe(bad):
    pic = world(); R = .398

    def coat(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); x, y, z = s.outputs; q = n.math('SQRT', n.add(n.add(n.mul(x, x), n.mul(y, y)), n.mul(z, z))); u = n.add(n.math('DIVIDE', n.math('ARCTAN2', x, n.mul(y, -1.)), TAU), .5 - 32 / 360); v = n.add(n.math('DIVIDE', n.math('ARCSINE', n.math('DIVIDE', z, q)), PI), .5)
        p = n.new('ShaderNodeCombineXYZ'); n.put(p.inputs[0], u); n.put(p.inputs[1], v); i = n.image(pic, p.outputs[0], box=False).outputs[0]; i = n.mix(1., i, n.mix(1., c, 1.9, 'MULTIPLY'), 'MULTIPLY'); scuff = n.mul(n.step(n.add(k['mid'], n.mul(n.sub(k['big'], .5), .8)), .70, .74), .75); return n.mix(scuff, i, lin('#cfc6ad')), n.lerp(scuff, r, .85), m
    skin = surface('map', color='#c0bdb2', rough=.38, bump=.06, wear=0, dirt=.3, dirt_color='#5a4630', scratch=.12, worn='#e0d8c4', worn_metal=0, blotch=.2, soft=0, coat=coat); br = brass(dirt=.5); inn = card('pulp', color='#8b7a60', dirt=.5, wear=0, bump=.6); torn = card('torn', color='#d8ccb0', wear=0, dirt=.1)
    b = ball(R, (0, 0, 0), skin, seg=40, rings=22)
    if bad:
        hit = Vector((.52, -.52, .55)).normalized(); two = Vector((-.75, -.3, -.35)).normalized()

        def dent(v):
            for c, k, a in ((hit, .27, .075), (two, .30, .075)):
                q = (v - c * R).length / k
                if q < 1: v = v - c * a * (1 - q * q) ** 1.5 + v.normalized() * .010 * nz.noise(v * 30) * (1 - q)
            return v
        warp(b, dent); inner = ball(R - .009, (0, 0, 0), inn, seg=28, rings=16); warp(inner, dent); hole = ball(.115, hit * (R - .03), torn, (1.25, .85, 1), 9, 6, (15, 25, 30)); lumps(hole, .05, .05, 6); cut(b, inner, hole)
        dk = INK('#4a3a2a', blotch=0); s1 = hit.orthogonal().normalized(); s2 = hit.cross(s1)
        with detail():
            for i, a in enumerate((.3, 1.7, 2.6, 4.1, 5.2)):
                p = []
                for k in range(8): r = .10 + k * .024; q = a + .18 * sin(k * 2.1 + i); v = (hit * R + (s1 * cos(q) + s2 * sin(q)) * r).normalized() * R; p.append(dent(v))
                tube(p, .0022, dk, 4, 1, smooth=False, radii=[1.4 - .14 * k for k in range(8)])
    for s in (-1, 1): lathe([(.030, -.004), (.030, .004), (.022, .0065), (.009, .0075), (.0085, -.002), (0, -.002)], (0, 0, s * R), br, 'z', 16, rot=(0, 0, 0) if s > 0 else (180, 0, 0))
    finish('cargo_globe' + bad, tris=1400 if bad else 1700, tex=352 if bad else 448, q=64 if bad else 74, cage=.006 if bad else .003, ao=.5)


@thing
def cargo_globe(): globe('')


@thing
def cargo_globe_broken(): globe('_broken')


# ------------------------------------------------------------------ a drum of antifreeze
def drum():
    a = scan('barrel_03', at=(0, 0, 0)); P = np.array([v.co for v in a.data.vertices]); lo, hi = P.min(0), P.max(0); k = [.584 / (hi[0] - lo[0]), .584 / (hi[1] - lo[1]), .855 / (hi[2] - lo[2])]
    for v in a.data.vertices: v.co = Vector(p * q for p, q in zip(v.co, k))
    rehue(a, .58, .10, .465, .82, 1.1); finish('cargo_soup', tris=1500, tex=448, q=76)


def dented():
    """the same drum built anew, with enough corners to be dented"""
    def spill(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); x, y, z = s.outputs; w = n.math('ABSOLUTE', n.add(n.sub(x, .05), n.mul(n.sub(n.noise(.05, 2., stretch=(1, 1, .3)), .5), .10))); q = n.mul(n.mul(n.step(w, .018, .032, 1., 0.), n.step(z, -.155, -.145, 1., 0.)), n.step(y, -.1, -.12, 1., 0.) if 0 else n.math('LESS_THAN', y, -.1)); return n.mix(q, c, lin('#45c8b4')), n.lerp(q, r, .12), n.lerp(q, m, 0.)
    pt = paint(color='#4b726f', metal=.1, wear=.55, worn='#8b8f8c', rust=.10, dirt=.45, blotch=.3, coat=spill); st = steel(rust=.2); R, H = .278, .4275; p = [(0, -H + .02), (R * .96, -H + .02), (R * .97, -H), (R + .008, -H + .002), (R + .009, -H + .014), (R, -H + .022)]
    for i in range(1, 44):
        z = -H + .022 + i / 44 * (2 * H - .044); p.append((R + .012 * max(math.exp(-((z - q) / .010) ** 2) for q in (-.143, .143)), z))
    p += [(R, H - .022), (R + .009, H - .014), (R + .008, H - .002), (R * .97, H), (R * .96, H - .02)] + [(R * k, H - .02) for k in (.7, .4)] + [(0, H - .02)]; o = lathe(p, (0, 0, 0), pt, 'z', 56, 50); g = [cyl(.034, .012, (-.13, .10, H - .015), st, 'z', 12, .002, bseg=1), cyl(.017, .010, (.16, -.10, H - .016), st, 'z', 10, .001, bseg=1)]

    def dent(v):
        for c, r, d, tw in ((Vector((.24, -.22, .28)), .25, .085, .5), (Vector((-.30, -.02, -.06)), .26, .085, 2.), (Vector((.05, -.30, -.27)), .16, .035, 0), (Vector((-.12, .27, .20)), .24, .07, 1.2)):
            q = (v - c).length / r
            if q < 1: e = v - c; fold = abs(e.z * cos(tw) + e.dot(Vector((-c.y, c.x, 0)).normalized()) * sin(tw)) / r; v = v - Vector((c.x, c.y, .2 * c.z)).normalized() * d * (1 - q * q) * (1.15 - .75 * fold)      # with a crease across
        return v
    warp(o, dent); [warp(x, dent) for x in g]
    with detail(): set_([boxy((.085, .012, .007), (0, 0, 0), INK('#12100e', blotch=0), r=.002, seg=1)], dent(Vector((.05, -.273, -.150))), (0, 14, 0))
    finish('cargo_soup_broken', tris=1100, tex=448, q=68, cage=.005)


@thing
def cargo_soup(): drum()


@thing
def cargo_soup_broken(): dented()


# ------------------------------------------------------------------ a horseshoe magnet, poles up, in a tray
def magnet(bad):
    random.seed(9); W = woods(*PINE); w, h, d = .592, .208, .495; case(w, h, d, 2, W, .008, fill=(STRAW(), .0), miss={('f', 1): (.13, .09), ('r', 1): None} if bad else {}); wool(w - .045, d - .045, .012, 9, .016, 380)
    red = paint(color='#962c20', wear=.6, dirt=.5, scratch=.7, worn='#77726b', rust=.2, blotch=.4, soft=.004); st = steel(color='#b5b4ae', dirt=.45, rust=.1, scratch=.7); wh = INK('#e6dcc8'); n = 14; ro, ri, top = .25, .128, .245

    def body():
        A = [PI + i / n * PI for i in range(n + 1)]; slab([(ro * cos(a), ro * sin(a)) for a in A] + [(ro, top - .075)] + [(ri, top - .075)] + [(ri * cos(a), ri * sin(a)) for a in reversed(A)] + [(-ri, top - .075), (-ro, top - .075)], .135, (0, 0, 0), red, 'y', .010, 2)
        for s in (-1, 1): boxy((ro - ri, .135, .082), (s * (ro + ri) / 2, 0, top - .036), st, r=.008); 
        with detail():
            for s, l in ((-1, 'N'), (1, 'S')):
                for a in ('y', '-y'): text(l, .105, (s * .189, -.0675 if a == 'y' else .0675, .105), wh, a, .0022, font=STENCIL)
        nut = steel(color='#7d7a74', rust=.25); ni = steel(color='#8f8d88', rust=.25)
        for x, y, z, a, b, l in ((-.20, .02, top + .010, 20, 80, .10), (-.17, -.03, top + .012, 75, 86, .085), (.17, .0, top + .010, -40, 84, .11), (.21, -.02, top + .020, 60, 70, .09), (-.257, .02, .20, 0, 12, .10), (.257, -.03, .19, 0, -9, .09), (.17, -.075, .20, 20, 6, .085), (-.15, -.074, .215, -70, 8, .10)):
            group(lambda: (cyl(.0035, l, (0, 0, 0), ni, 'z', 5, 0), cyl(.008, .003, (0, 0, l / 2), ni, 'z', 7, 0)), (x, y, z), (0, b, a))
        for x, y, z, r in ((-.215, -.075, .235, (90, 10, 0)), (.215, -.076, .225, (90, 25, 0)), (.20, .03, top + .012, (8, 0, 10)), (-.15, .045, top + .011, (0, 0, 20)), (-.258, -.04, .23, (0, 90, 0))): group(lambda: lathe([(.007, -.008), (.017, -.008), (.017, .008), (.007, .008), (.007, -.008)], (0, 0, 0), nut, 'z', 6, 30), (x, y, z), r)
        group(lambda: (lathe([(0, 0), (.030, 0), (.033, .003), (.032, .006), (0, .004)], (0, 0, 0), brass(), 'z', 14)), (.258, .03, .215), (0, 90, 0))
    group(body, (.02 if bad else 0, 0, .185 if bad else .166), (6, 11, 7) if bad else (0, 0, 0))
    for s in (-1, 1): boxy((.05, .16, .05), (s * .215, 0, -.03), W['y'][0], (0, 35 * s, 0), .003, 1)
    if bad: boxy((.31, .016, .085), (.10, -.262, -.05), W['x'][1], (10, -16, 5), .002, 1)
    side_text(w, [('PULLS', .10, -.05)] if not bad else [], INK()); finish('cargo_magnet' + bad, tris=1130 if bad else 1600, tex=416 if bad else 512, q=64 if bad else 70, cage=.004)


@thing
def cargo_magnet(): magnet('')


@thing
def cargo_magnet_broken(): magnet('_broken')


# ------------------------------------------------------------------ only the pallet: the block of ice stands on it, its bottom at -.23
@thing
def cargo_ice():
    random.seed(2); wet = dict(dirt=.55, rough=.4); W = woods('#8f6f48', '#a08055', '#7f6140', **wet); nail = darksteel(rust=.6)
    for x in (-.26, 0, .26): boxy((.075, .545, .042), (x, .03, -.288), W['y'][int(x > 0)], (0, 0, J(.6)), .003, 1)
    for i in range(5): boxy((.62 + J(.006), .104, .019), (J(.002), .255 - i * .1145, -.2565), W['x'][i % 3], (0, 0, J(.5)), .003, 1)
    boxy((.40, .015, .105), (0, -.298, -.278), W['x'][1], (-math.degrees(.9), 0, 0), .003, 1)      # leans at the front, for the label
    jute = cloth(color='#a5854d', own=.05, dirt=.4, rough=.75, wear=0); w, d = .565, .505; o = boxy((w, d, .005), (0, .025, 0), jute, r=0, cut=13)

    def lie(v):
        a = nz.noise(Vector((v.x * 11, v.y * 11, 2))); e = max(abs(v.x) / (w / 2), abs(v.y - .025) / (d / 2)); k = max(0, e - .84) / .16; q = Vector((v.x, v.y - .025, 0)); return Vector((v.x * (1 + .035 * a * k), (v.y) * (1 + .035 * a * k), v.z - .2415 + k * (.012 * a + .006) + .002 * a))
    warp(o, lie)
    with detail():
        for x in (-.26, 0, .26):
            for i in range(5):
                for q in (-.025, .025): ball(.0045, (x + J(.012), .255 - i * .1145 + q, -.2466), nail, (1, 1, .4), 8, 5)
    finish('cargo_ice', tris=1000, tex=448, q=72, cage=.004)


# ------------------------------------------------------------------ the case for the house of cards: glass and cards are the game's
@thing
def cargo_cards():
    wal = {g: timber('wal', grain=g, color='#6b3f24', own=.25, contrast=.7, rough=.32, dirt=.35, wear=.3, worn='#a5744a', bump=.15) for g in 'xy'}; br = brass(dirt=.4, wear=.3); felt = cloth('felt', color='#7e1f26', own=.05, contrast=.6, bump=.4, dirt=.2, wear=0, size=.06)

    def frame(w, d, h, z, r, wide=.05):
        for s in (-1, 1): boxy((w, wide, h), (0, s * (d / 2 - wide / 2), z), wal['x'], r=r); boxy((wide, d - .002, h), (s * (w / 2 - wide / 2), 0, z), wal['y'], r=r)
    frame(.604, .504, .030, -.341, .007); frame(.584, .484, .036, -.311, .003); frame(.596, .496, .012, -.289, .005, .032); boxy((.55, .45, .02), (0, 0, -.285), felt, r=0)
    for s in (-1, 1):
        for q in (-1, 1): o = slab([(0, 0), (.026, 0), (.026, .003), (.003, .003), (.003, .026), (0, .026)], .618, (0, 0, .024), br, 'z', 0); o.scale = (-s, -q, 1); o.location = (s * .2935, q * .2435, .024); cyl(.018, .010, (s * .262, q * .212, -.3595), rubber(), 'z', 10, 0)
    frame(.600, .500, .014, .325, .004, .036); boxy((.608, .508, .022), (0, 0, .3445), wal['x'], r=.006)
    with detail():
        for s in (-1, 1):
            boxy((.50, .0024, .002), (0, s * .2425, -.325), br, r=0); boxy((.0024, .40, .002), (s * .2925, 0, -.325), br, r=0)
            for q in (-1, 1): boxy((.045, .045, .0024), (s * .2815, q * .2315, .3558), br, r=0); [bolt((s * a, q * b, .357), 'z', .003, br, .0012, False) for a, b in ((.29, .24), (.268, .24), (.29, .218))]
        for a, y in (('y', -.2425), ('-y', .2425)): boxy((.21, .003, .026), (0, y, -.309), br, r=.001); text('NO SNEEZING', .024, (0, y * 1.007, -.309), INK('#2b2016', blotch=0), a, .0012, bold=.0004)
    finish('cargo_cards', tris=1300, tex=512, q=74)


# ------------------------------------------------------------------ one very large sponge
@thing
def cargo_sponge():
    sp = surface('sponge', color='#dcae40', rough=.92, bump=.35, wear=.25, worn='#ecc968', worn_metal=0, worn_rough=.95, wear_width=.004, dirt=.95, dirt_color='#7c4f12', dirt_size=.2, scratch=0, blotch=.25, soft=0); blue = cloth('web', color='#2f5680', own=.05, contrast=1.2, size=.05, bump=.8, dirt=.3, wear=0); st = steel(rust=.15)
    w, X = .038, .180; core = Vector((.200, .200, .108)); band = lambda x, k: math.exp(-((abs(x) - X) / .040) ** k)

    def skin(v):
        """a swollen block with round edges, laced in by the two straps -> the point, which way is out"""
        q = Vector((v.x * .96, v.y * .96, v.z * .93)); c = Vector(max(-a, min(a, b)) for a, b in zip(core, q)); n = (q - c).normalized() if (q - c).length > 1e-6 else Vector((0, 0, 1)); return c + n * (.034 + .010 * cos(v.x * 7) * (abs(n.y) + abs(n.z)) * (1 - abs(v.x) * 1.5) - .015 * band(v.x, 2) + .004 * nz.noise(v * 8)), n

    def porous(v):
        p, n = skin(v); d1, d2 = nz.voronoi(p / .036)[0], nz.voronoi(p / .014 + Vector((5, 5, 5)))[0]; a = min(1, max(0, (.42 + .22 * nz.noise(p * 14) - d1[0]) / .12)); b = min(1, max(0, (.36 - d2[0]) / .12)); return p + n * (.012 - (.0115 * a + .006 * b * (1 - a))) * (1 - .85 * math.exp(-((abs(v.x) - X) / .026) ** 6))
    warp(boxy((.50, .50, .316), (0, 0, 0), sp, r=0, cut=8), lambda v: skin(v)[0])
    with detail(): warp(boxy((.50, .50, .316), (0, 0, 0), sp, r=0, cut=60 if QUICK else 120), porous)      # the pores are only in the picture; they lie over the plain block
    for s in (-1, 1):
        P = [skin(Vector((s * X, .25 * a, .158 * b)))[0] + skin(Vector((s * X, .25 * a, .158 * b)))[1] * .0135 for a, b in ((-1, -.9), (-1, 0), (-1, .9), (-.93, 1), (-.4, 1), (0, 1), (.4, 1), (.93, 1), (1, .9), (1, 0), (1, -.9), (.93, -1), (0, -1), (-.93, -1))]; bm = bmesh.new(); V = [[bm.verts.new((s * X + q, p.y, p.z)) for q in (-w / 2, w / 2)] for p in P]
        for a, b in zip(V, V[1:] + V[:1]): bm.faces.new((a[0], a[1], b[1], b[0]))
        solid(_obj(bm, blue, (0, 0, 0), (0, 0, 0), 60), .006, -1); z = P[4].z + .003; tube([(s * X - .027, -.075, z), (s * X + .027, -.075, z), (s * X + .027, -.112, z), (s * X - .027, -.112, z)], .0038, st, 4, 1, True, False)
    finish('cargo_sponge', tris=1500, tex=512, q=72, cage=.016, ao=.45, uv='new')


# ------------------------------------------------------------------ alarm clocks
def clock(mat, st, face, ink, bells=2, hour=0.):
    """stands at the origin, looks to -y"""
    R = .073; lathe([(0, .030), (R * .8, .030), (R, .020), (R, -.026), (R * .93, -.031), (R * .86, -.0245), (0, -.0245)], (0, 0, 0), mat, 'y', 16, 40)
    with detail():
        lathe([(0, -.0255), (R * .84, -.0255)], (0, 0, 0), face, 'y', 24)
        for i in range(12): a = i / 12 * TAU; boxy((.005 if i % 3 else .009, .0016, .010 if i % 3 else .016), (.050 * sin(a), -.0258, .050 * cos(a)), ink, (0, math.degrees(a), 0), r=0)
        for a, l, k in ((hour, .032, .010), (hour * 12, .046, .007)): boxy((k, .0018, l), (sin(a) * l / 2, -.0266, cos(a) * l / 2), ink, (0, math.degrees(a), 0), r=0)
        cyl(.005, .003, (0, -.026, 0), st, 'y', 10, 0)
    for s in (-1, 1)[2 - bells:]: a = s * .62; group(lambda: lathe([(.030, 0), (.028, .012), (.017, .022), (0, .026)], (0, 0, 0), st, 'z', 8, 60), (sin(a) * .080, 0, cos(a) * .080), (0, math.degrees(a), 0)); cyl(.004, .012, (sin(a) * .076, 0, cos(a) * .076), st, 'z', 5, 0, rot=(0, math.degrees(a), 0))
    tube([(-.018, 0, .070), (-.016, 0, .112), (.016, 0, .112), (.018, 0, .070)], .003, st, 4, 1, smooth=False)


def clocks(bad):
    random.seed(6); W = woods('#cda672', '#dab581', '#bd9564'); w, h, d = .592, .395, .552; case(w, h, d, 3, W, .008, fill=(STRAW(), .06), miss={('f', 2): (.10, .15), ('r', 2): None} if bad else {}, bands=() if bad else (-.135,)); f = wool(w - .045, d - .045, .075, 7, .018, 400)
    M = [paint('k%d' % i, color=c, wear=.2, dirt=.2, rough=.35, scratch=.2) for i, c in enumerate(('#a5372a', '#3f7f7a', '#cfa138', '#d9d1bd'))]; st = chrome(dirt=.3, rough=.22); fc = paper('dial', color='#efe7d0', dirt=.1, wear=0, rough=.5); ink = INK('#1d1a18', blotch=0)
    for i in range(9):
        if bad and i in (6, 7): continue
        x, y = (i % 3 - 1) * .172, (i // 3 - 1) * .158; c = (0, 3, 1, 2, 0, 3, 1, 2, 0)[i]; z = f(x, y) + .035; hr = random.uniform(0, TAU)
        if bad and i in (1, 3, 8): group(lambda: clock(M[c], st, fc, ink, 1, hr), (x + J(.02), y, z + .008), (-75 + J(15), J(30), J(120)))
        elif bad and i == 5: tube([(x - .02 + .022 * cos(q * 1.0) * (1 - q / 26), y + .022 * sin(q) * (1 - q / 26), z - .02 + q * .0075) for q in (k * .75 for k in range(24))], .0028, st, 4, 1, smooth=False); group(lambda: lathe([(.030, 0), (.028, .012), (.017, .022), (0, .026)], (0, 0, 0), st, 'z', 10, 60), (x + .04, y - .04, z - .02), (160, 20, 0))
        else: k = 22 if bad else 5; group(lambda: clock(M[c], st, fc, ink, 2, hr), (x, y, z), (-38 + J(k * .5), J(k), J(k)))
    if bad: group(lambda: clock(M[1], st, fc, ink, 1, 2.), (.05, -.300, -.125), (-14, 25, 6))
    side_text(w, [('CLOCKS', .105, .0)], INK()); finish('cargo_clocks' + bad, tris=850 if bad else 1300, tex=416 if bad else 512, q=62 if bad else 66, cage=.004)


@thing
def cargo_clocks(): clocks('')


@thing
def cargo_clocks_broken(): clocks('_broken')


# ------------------------------------------------------------------ a farmhouse cheese, one piece already gone
@thing
def cargo_cheese():
    def mould(n, c, r, m, k): a = n.step(n.add(n.noise(.055, 21., 7., .7), n.mul(n.sub(k['cavity'], .3), .15)), .53, .64); b = n.step(n.noise(.03, 31., 6., .65), .60, .66); c = n.mix(n.mul(a, .55), c, lin('#d6cdb0')); return n.mix(n.mul(b, .6), c, lin('#7f8560')), r, m
    rind = surface('rind', color='#b98434', tex='concrete_wall_003', size=.16, contrast=.8, rough=.8, bump=.9, wear=.2, worn='#d8b066', worn_metal=0, worn_rough=.85, wear_width=.006, dirt=.5, dirt_color='#5b3a16', scratch=0, blotch=.4, coat=mould); flesh = surface('flesh', color='#e9c66c', rough=.5, bump=.15, wear=.15, worn='#c89a42', worn_metal=0, dirt=.12, dirt_color='#9a6a24', scratch=0, blotch=.15, soft=.002)
    R, h = .357, .12; o = lathe([(0, -h)] + [(R * k, -h) for k in (.3, .6, .84)] + [(R * .93, -h + .006), (R * .975, -h + .026), (R * .998, -h * .55), (R, 0), (R * .990, h * .5), (R * .962, h - .024), (R * .915, h - .005), (R * .84, h), (R * .6, h - .001), (R * .3, h - .001), (0, h - .001)], (0, 0, 0), rind, 'z', 40, 60); lumps(o, .10, .004, 3)
    k = slab([(.185, 0), (.46, -.135), (.52, 0), (.46, .135)], .4, (0, 0, 0), flesh, 'z', 0); k.rotation_euler[2] = math.radians(-22); k.location = (0, 0, 0); cut(o, k)
    q = math.radians(-22); D = lambda x, y: (x * cos(q) - y * sin(q), x * sin(q) + y * cos(q)); hol = surface('hole', color='#c99a42', rough=.5, wear=0, dirt=.5, dirt_color='#7a4f18')
    for i, (l, s, z, r) in enumerate(((.05, -1, .03, .020), (.10, -1, -.05, .026), (.14, -1, .055, .015), (.04, 1, -.03, .022), (.09, 1, .05, .017), (.13, 1, -.045, .024), (.075, 1, -.075, .011))): x, y = D(.185 + l * .898, s * l * .441); cut(o, ball(r, (x, y, z), hol, (1, 1, .85), 9, 6))
    ink = INK('#6b3d1c')
    with detail():                                                                       # the maker's marks, pressed into the side
        for i in range(30):
            a = i / 30 * TAU
            if abs((a - q + PI) % TAU - PI) > .5: ball(.0055, ((R - .0005) * cos(a), (R - .0005) * sin(a), .045), ink, seg=7, rings=5); ball(.0055, ((R - .0005) * cos(a), (R - .0005) * sin(a), -.045), ink, seg=7, rings=5)
        for a0 in (-90, 90, 180):
            for i, ch in enumerate('OLD & LOUD'): a = math.radians(a0 + (i - 4.5) * 5.6); text(ch, .046, ((R - .001) * cos(a), (R - .001) * sin(a), 0), ink, rot=(90, 0, math.degrees(a) + 90), depth=.003, bold=.001)
    finish('cargo_cheese', tris=1500, tex=432, q=74, cage=.005, ao=.5)


# ------------------------------------------------------------------ what the balloons are tied to: strings start at the ring, .2 above the middle
@thing
def cargo_balloons():
    random.seed(12); W = woods('#e6a9b0', '#efb8bc', '#dc9ba5', own=.05, contrast=.7, worn='#d0ab7c', wear=.5, dirt=.35); w, h, d = .412, .312, .412; case(w, h, d, 3, W, .006, z=-.014, lid=True, t=.016, fill=(DARK(), .125)); red = cloth('web', color='#a8283c', own=.05, contrast=1.2, size=.05, bump=.8, dirt=.3, wear=0); st = steel(rust=.25); top = .158
    for s in (-1, 1): boxy((.045, .003, .324), (0, s * (d / 2 + .0015), -.006), red, r=0); boxy((.003, .045, .324), (s * (w / 2 + .0015), 0, -.006), red, r=0)
    boxy((.045, d + .006, .003), (0, 0, top + .0015), red, r=0); boxy((w + .006, .045, .003), (0, 0, top + .003), red, r=0); lathe([(0, 0), (.034, 0), (.034, .004), (.016, .006), (.013, .014), (0, .014)], (0, 0, top + .003), st, 'z', 14); torus(.020, .0046, (0, 0, top + .036), st, 'x', 14, 6)
    arrows(w, .0, INK('#7d1f33'), 1.6, .10); finish('cargo_balloons', tris=1400, tex=384, q=72, cage=.004)


# ------------------------------------------------------------------ a crate on springs, and springs on top
@thing
def cargo_springs():
    random.seed(14); W = woods('#afa06c', '#bdad78', '#a09160', worn='#c5ab78'); w, h, d = .552, .350, .552; case(w, h, d, 3, W, .010, z=-.009, lid=True, fill=(DARK(), .145), bands=(-.115,)); st = steel(color='#8b8f92', rust=.22, dirt=.4, wear=0, bump=.05); ir = castiron(rust=.4)
    for s in (-1, 1):
        for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            z0 = s * .186; n = 20; p = []
            for i in range(n + 1): a = i / n * TAU * 2.75; r = .054 * (1 - .10 * abs(i / n - .5)); p.append((x * .185 + r * cos(a), y * .185 + r * sin(a) * s, z0 + s * (.006 + (i / n) * .100)))
            tube(p, .0095, st, 4, 1, smooth=False); cyl(.066, .006, (x * .185, y * .185, z0 + s * .000), ir, 'z', 12, 0)
    side_text(w, [('SPRINGS', .095, -.008)], INK()); finish('cargo_springs', tris=2600, tex=384, q=68, cage=.004, cull=True)


# ------------------------------------------------------------------ a flag pole, butt to the back. In lengths, so that its picture can be laid out well
@thing
def cargo_pole():
    pt = surface('paint', color='#ddd4bd', tex='rough_wood', size=.5, own=.05, contrast=.5, rough=.5, bump=.35, wear=.55, worn='#9a7448', worn_metal=0, worn_rough=.8, wear_width=.004, dirt=.45, scratch=.4, blotch=.2, coat=lambda n, c, r, m, k: (n.mix(n.step(n.noise(.05, 3., 7., .7, (1, .22, 1)), .60, .64), c, lin('#8f6b43')), r, m)); red = paint(color='#b5392a', metal=0, wear=0, dirt=.2, blotch=.1, scratch=.1, worn='#8f6b43', worn_metal=0); br = brass(dirt=.5); gold = brass('gold', color='#c79a35', wear=.15, dirt=.3, rough=.28); ro = cloth('rope', color='#c2ad7f', dirt=.35); st = steel(rust=.3)
    L, n = 4.16, 6; rad = lambda y: .031 + .0095 * (y + L / 2) / L                       # thicker at the butt (+y)
    for i in range(n): a, b = -L / 2 + i * L / n, -L / 2 + (i + 1) * L / n; lathe([(rad(a), a), (rad(b), b)], (0, 0, 0), pt, None or 'z', 14, 60, rot=(-90, 0, 0))
    for y in (-1.386, 0, 1.386): r = rad(y); lathe([(r - .002, -.07), (r + .0022, -.069), (r + .0022, .069), (r - .002, .07)], (0, y, 0), red, 'z', 14, 60, rot=(-90, 0, 0))
    r = rad(2.08); lathe([(r - .001, -.13), (r + .004, -.128), (r + .004, .012), (r - .006, .022), (0, .022)], (0, 2.08, 0), st, 'z', 14, 40, rot=(-90, 0, 0))
    r = rad(-2.08); lathe([(r - .001, .11), (r + .005, .108), (r + .005, .02), (r + .010, .014), (r + .010, -.012), (.016, -.020), (.014, -.034), (.026, -.042), (.0, -.042)], (0, -2.08, 0), br, 'z', 14, 40, rot=(-90, 0, 0)); ball(.050, (0, -2.158, 0), gold, seg=16, rings=10)
    boxy((.012, .055, .034), (.0, -2.03, .052), br, r=.003, seg=1); cyl(.017, .008, (.011, -2.03, .055), br, 'x', 12, 0)                  # the truck with its pulley
    ys = [-2.02 + i * .62 for i in range(6)]
    for s in (-1, 1):
        for a, b in zip(ys, ys[1:]): q = lambda y: (s * (.0125 + .004 * sin(y * 9 + s)), y, rad(y) + .007 + .003 * sin(y * 5)); tube([q(a), q((a * 2 + b) / 3), q((a + 2 * b) / 3), q(b)], .0058, ro, 5, 1, smooth=False)
    boxy((.016, .115, .012), (0, 1.12, rad(1.12) + .018), br, r=.004, seg=1); boxy((.014, .034, .02), (0, 1.12, rad(1.12) + .006), br, r=.002, seg=1)
    for i, y in enumerate((-.66, .72, 1.12)):                                            # the line is lashed round it
        r = rad(y) + (.013 if i < 2 else .016); lathe([(r - .012, -.034), (r, -.028), (r + .002, 0), (r, .028), (r - .012, .034)], (0, y, 0), ro, 'z', 14, 60, rot=(-90, 0, 0))
        with detail():
            for k in range(5): torus(r + .0005, .0058, (0, y - .023 + k * .0115, 0), ro, 'y', 20, 6, rot=(-90 + 2, 0, 3))
    finish('cargo_pole', tris=1300, tex=448, q=72, cage=.004)


run()
