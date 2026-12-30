import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
from forge import _obj
# Things that hold liquid. The game's axes: label side +z (Blender -y), spout at -z


# ------------------------------------------------------------------ what several of them need
def picture_of(m):
    """the colour picture of a scan's material, linear, as rows of r g b"""
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); im = b.inputs['Base Color'].links[0].from_node.image; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[::7, :3]; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def recolour(o, hue, near=.03, sat=.35, to=.38, contrast=.8, blank=None, rust=0.):
    """the paint of a scan (all that has this hue, 0..1) becomes a light grey the game can tint; rust, metal, caps keep their own. blank(n, x, y, z) -> mask: print to paint over. rust 0..1: more of it than the scan has"""
    for m in o.data.materials:
        a = picture_of(m); hi, lo = a.max(1), a.min(1); d = np.maximum(hi - lo, 1e-6); h = np.where(hi == a[:, 0], ((a[:, 1] - a[:, 2]) / d) % 6, np.where(hi == a[:, 1], (a[:, 2] - a[:, 0]) / d + 2, (a[:, 0] - a[:, 1]) / d + 4)) / 6
        off = np.abs((h - hue + .5) % 1 - .5); l = a @ np.array([.2126, .7152, .0722]); s = (off < near) & (d / np.maximum(hi, 1e-6) > sat); mid = float(np.median(l[s])); print('  paint: %.0f %% of the picture, brightness %.3f' % (s.mean() * 100, mid))
        n = N(m.node_tree); R = {k: m.node_tree.nodes['F_' + k] for k in ('color', 'rough', 'metal', 'tint')}; C, Ro, Me = (R[k].inputs[0].links[0].from_socket for k in ('color', 'rough', 'metal'))
        q = n.new('ShaderNodeSeparateColor', mode='HSV'); n.put(q.inputs[0], C); f = n.math('ABSOLUTE', n.sub(n.math('FRACT', n.add(q.outputs[0], 1.5 - hue)), .5)); mask = n.mul(n.step(f, near, near * 1.7, 1., 0.), n.step(q.outputs[1], sat * .7, sat * 1.1))
        g = n.mul(n.math('POWER', n.math('DIVIDE', n.lum(C), mid), contrast), to); grey = n.new('ShaderNodeCombineColor'); [n.put(i, n.math('MINIMUM', g, .95)) for i in grey.inputs]; grey = grey.outputs[0]
        if blank:
            p = n.new('ShaderNodeSeparateXYZ'); n.put(p.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); b = blank(n, *p.outputs); v = n.mul(n.step(n.noise(.03, 3.), .3, .7, .8, 1.2), to); w = n.new('ShaderNodeCombineColor'); [n.put(i, v) for i in w.inputs]
            grey = n.mix(b, grey, w.outputs[0]); mask = n.math('MAXIMUM', mask, b); Ro = n.lerp(b, Ro, .5); Me = n.lerp(b, Me, 0.)
        c = n.mix(mask, C, grey)
        if rust: r = n.step(n.add(n.noise(.09, 6., 8., .68), n.mul(n.sub(1., n.ao(.02)), .30)), .80 - rust * .34, .86 - rust * .34); c = n.mix(r, c, n.mix(n.step(n.noise(.008, 9.), .35, .65), lin('#4a2412'), lin('#8a4a22'))); mask = n.mul(mask, n.sub(1., r)); Ro = n.lerp(r, Ro, .92); Me = n.lerp(r, Me, 0.)
        for k, v in (('color', c), ('rough', Ro), ('metal', Me), ('tint', mask)): m.node_tree.links.new(v, R[k].inputs[0])
    return o


def within(n, v, lo, hi, e=.003): return n.mul(n.step(v, lo - e, lo + e), n.step(v, hi - e, hi + e, 1., 0.))


def stretch(o, k, move=(0, 0, 0)):
    for v in apply(o).data.vertices: v.co = Vector(a * b + c for a, b, c in zip(v.co, k, move))
    return o


def around(s, size, r, z, mat, turn=0., **k):
    """letters round a cylinder that stands on (0, 0), seen from the front"""
    o = apply(text(s, size, (0, 0, z), mat, 'y', **k))
    for v in o.data.vertices: a = v.co.x / r + turn; d = r - v.co.y; v.co.x, v.co.y = d * sin(a), -d * cos(a)
    return o


def ribbon(pts, w, t, mat, across=(0, 1, 0), r=.0006):
    """a strap through the points, w wide along `across`, t thick"""
    bm = bmesh.new(); A = Vector(across); P = [Vector(p) for p in pts]; rows = []
    for i, p in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = A.cross(d).normalized(); rows.append([bm.verts.new(p + A * a * w / 2 + n * b * t / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(rows, rows[1:]): [bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])) for i in range(4)]
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); return bevel(_obj(bm, mat, (0, 0, 0), (0, 0, 0), 40), r, 1, 60)


def smooth(pts, k=3):
    """k steps from one point to the next, on a round line (Catmull-Rom)"""
    P = [Vector(p) for p in pts]; o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k): t = j / k; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]


def inside(o, z=.4):
    """an open skin seen from within: its faces look towards a point over the middle"""
    apply(o); t = Vector((0, 0, z))
    if sum(p.normal.dot(t - p.center) * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
    return o


def shave(o, y, x0, x1, z0, z1):
    """takes the belly off the front (or the back, y > 0) so that a label lies flat there"""
    for v in o.data.vertices:
        if x0 < v.co.x < x1 and z0 < v.co.z < z1 and v.co.y * (1 if y > 0 else -1) > abs(y): v.co.y = y
    return o


def cap(r, h, at, mat, ribs=30, seg=24, rib=.0011):
    """a screw cap standing on `at`, its ribs only in the picture"""
    x, y, z = at; o = lathe([(r * .80, 0), (r, 0), (r, h * .86), (r * .93, h * .97), (r * .84, h), (r * .78, h * .97), (0, h * .97)], at, mat, 'z', seg)
    with detail(): ring(boxy((rib, rib * 2, h * .74), (x, y - r, z + h * .44), mat, r=rib * .4, seg=1), ribs, 'z', (x, y, z))
    return o


def bands(*l):
    """for coat=: printed bands round a tin. l: (from, to, colour), heights in Blender's z"""
    def coat(n, c, r, me, m):
        z = n.new('ShaderNodeSeparateXYZ'); n.put(z.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); keep = 1.
        for k in ('worn', 'rust'): keep = n.mul(keep, n.sub(1., m[k])) if k in m else keep
        for a, b, q in l: c = n.mix(n.mul(within(n, z.outputs[2], a, b, .0004), keep), c, n.mix(n.mul(m.get('dirt', 0.), .8), lin(q), c))
        return c, r, me
    return coat


# ------------------------------------------------------------------ cans
@thing
def jerrycan():
    # the painted part is left to the game: it takes the colour of the liquid. Rust and bare metal keep theirs: whatever is not near the paint's own red
    a = scan('metal_jerrycan', fit=('z', .50), at=(0, 0, .02), sat=.12, bright=1.5, tint=True); finish('jerrycan', tris=1900, tex=448)


@thing
def flatcan():
    # the spout to -x, the hollow panel for the label to the front
    a = scan('plastic_jerrycan', rot=(0, 0, -90), at=(0, 0, 0)); stretch(a, (1., .90, 1.08), (.030, 0, .0415)); [shave(a, y, -.07, .125, -.045, .066) for y in (-.1155, .1155)]
    recolour(a, 0., .035, .45, blank=lambda n, x, y, z: n.mul(n.step(x, -.09, -.10), within(n, z, -.08, .10))); finish('flatcan', tris=1250, tex=352)


@thing
def fuelCan():
    a = scan('metal_jerrycan_green', rot=(0, 0, 90), at=(0, 0, 0), sat=.9, bright=3.5); stretch(a, (.98, .86, .86), (0, -.005, .036)); finish('fuelCan', tris=1300, tex=352)


@thing
def keg():
    a = scan('barrel_03', at=(0, 0, 0), dirt=.35); stretch(a, (.79, .79, .817), (0, 0, .004)); recolour(a, .59, .06, .3, rust=.55); finish('keg', tris=1472, tex=448)


@thing
def jug():
    # the handle to +x, a cap in the colour of what is in it
    a = scan('plastic_bottle_gallon', rot=(0, 0, 180), at=(0, 0, 0), dirt=.15); stretch(a, (1.42, 1.42, 1.25), (.043, 0, .002)); shave(a, -.0872, -.065, .155, -.150, -.020); p = plastic(color='#7c7a76', tint=True, wear=.2, dirt=.25, worn='#c9c4ba')
    cap(.0315, .034, (-.036, .002, .147), p, 34); finish('jug', tris=1400, tex=368)


@thing
def oilbottle():
    a = scan('multi_cleaner_5_litre', rot=(0, 0, 180), at=(0, 0, 0)); stretch(a, (1.17, 1.17, 1.24), (0, 0, .008))
    recolour(a, .62, .06, .4, blank=lambda n, x, y, z: n.mul(within(n, x, -.095, .095), within(n, z, -.168, .075))); finish('oilbottle', tris=1300, tex=400)


@thing
def drizzler():
    a = scan('small_oil_can_01', rot=(0, 0, 90), at=None); stretch(a, (1, 1, 1), (0, 0, -.070)); recolour(a, 0., .035, .45); finish('drizzler', tris=1250, tex=320)


@thing
def waterJug():
    # a milk churn with its lid on, WATER stencilled round it
    a = scan('metal_jug', at=(0, 0, 0), dirt=.45, bright=.86); stretch(a, (1.3, 1.3, 1.40), (0, 0, .020)); st = steel(color='#a5a59c', dirt=.6, rough=.5, wear=.5)
    lathe([(.0, .196), (.070, .196), (.082, .214), (.099, .219), (.1035, .2235), (.1025, .2275), (.090, .230), (.050, .238), (.016, .2405), (0, .241)], (0, 0, 0), st, 'z', 32); tube([(-.034, 0, .238), (-.031, 0, .256), (-.012, 0, .263), (.012, 0, .263), (.031, 0, .256), (.034, 0, .238)], .0048, st, 8, 4)
    around('WATER', .072, .1285, -.052, paint(color='#2a5a80', dirt=.15, wear=0, scratch=.2, rough=.7), depth=.0016, bold=.0015); finish('waterJug', tris=1600, tex=400)


@thing
def oilTin():
    c = bands((-.092, -.060, '#7c2b1e'), (-.058, -.055, '#7c2b1e'), (.040, .060, '#7c2b1e'), (.035, .038, '#7c2b1e')); p = paint(color='#a8945a', rough=.45, dirt=.6, wear=.5, rust=.3, coat=c); st = steel(dirt=.5, rust=.05, rough=.42)
    lathe([(0, -.104), (.066, -.104), (.069, -.110), (.0745, -.110), (.0752, -.1065), (.0735, -.103), (.0728, -.099), (.0728, .076), (.0735, .080), (.0752, .0835), (.0745, .087), (.070, .087), (.068, .0815), (.060, .080), (.040, .089), (.024, .092), (.0195, .094), (.0190, .112), (0, .112)], (0, 0, 0), p, 'z', 40)
    cap(.0230, .026, (0, 0, .102), st, 36, 24); torus(.0245, .0016, (0, 0, .1035), st, seg=24, n=6)
    tube([(-.0665, 0, .080), (-.070, .004, .096), (-.058, .030, .108), (-.022, .049, .113), (.022, .049, .113), (.058, .030, .108), (.070, .004, .096), (.0665, 0, .080)], .0021, st, 6, 4)       # the wire handle, folded back
    with detail():
        d = paint(color='#3a1d14', dirt=.2, wear=0); w = paint(color='#e9dfc2', dirt=.3, wear=0)
        around('ENGINE', .029, .0728, .0165, d, depth=.0007, bold=.0008); around('OIL', .046, .0728, -.022, d, depth=.0007, bold=.0014); around('THE THICK SORT', .011, .0728, -.076, w, depth=.0007, bold=.0002); around('2 L', .014, .0728, .050, w, depth=.0007, bold=.0002)
        boxy((.0022, .0018, .172), (0, .0728, -.012), p, r=.0008)                                      # the seam at the back
    finish('oilTin', tris=1100, tex=384)


@thing
def bucket():
    p = paint(color='#7b7b78', tint=True, rough=.4, wear=.14, rust=.12, dirt=.2); z = steel(color='#8f938f', tex='metal_plate', size=.25, contrast=.6, rough=.55, metal=.8, dirt=.6, rust=.15); w = steel(color='#6b6a66', dirt=.6, rust=.3); t = timber(grain='x', color='#a97a48')
    lathe([(0, -.112), (.100, -.112), (.106, -.1155), (.1065, -.128), (.1095, -.1285), (.1105, -.112), (.1165, -.076), (.1195, -.073), (.1200, -.069), (.1180, -.064), (.1405, .066), (.1435, .069), (.1445, .073), (.1425, .078), (.1492, .112), (.1535, .1125), (.1575, .1165), (.1585, .1215), (.1560, .1270), (.1515, .1285), (.1478, .1255)], (0, 0, 0), p, 'z', 40)
    inside(lathe([(.1478, .1255), (.1465, .115), (.1055, -.104), (.098, -.108), (0, -.108)], (0, 0, 0), z, 'z', 40))
    for s in (-1, 1):                                                                       # ears, riveted on
        slab([(-.021, -.030), (.021, -.030), (.018, .004), (.009, .017), (-.009, .017), (-.018, .004)], .0028, (s * .1535, 0, .096), w, 'x', .0008, 1, rot=(90, 0, 90)); cyl(.0062, .010, (s * .157, 0, .103), w, 'x', 12, .001)
        for y in (-.012, .012): ball(.0036, (s * .1545, y, .076), w, (.6, 1, 1), 10, 6)
    tube([(-.150, 0, .103), (-.166, 0, .103), (-.1665, -.004, .112), (-.155, -.030, .170), (-.110, -.058, .226), (-.050, -.070, .248), (.050, -.070, .248), (.110, -.058, .226), (.155, -.030, .170), (.1665, -.004, .112), (.166, 0, .103), (.150, 0, .103)], .0032, w, 8, 5)
    lathe([(.0045, -.052), (.0098, -.050), (.0125, -.040), (.0138, -.015), (.0138, .015), (.0125, .040), (.0098, .050), (.0045, .052)], (0, -.070, .248), t, 'x', 16)
    finish('bucket', tris=1300, tex=320)


@thing
def bucket_wood():
    # the same handle place as the steel one: it leans to the front
    a = scan('wooden_bucket_01', at=None); stretch(a, (.72, .72, .72), (0, 0, -.13)); lean = lambda z: max(0., z - .150)
    for v in a.data.vertices:
        if v.co.z > .150: v.co.y -= lean(v.co.z) * .60; v.co.z = .150 + lean(v.co.z) * .86
    finish('bucket_wood', tris=1200, tex=352)


@thing
def oil_tin():
    # not 'oiltin': on Windows that is the same file as the car's oilTin
    # black paint flakes off: the dark of the scan is what the game colours. The wire handle stands up
    a = scan('oil_tin', rot=(0, 0, -90), at=(0, 0, 0)); stretch(a, (1., .90, 1.10), (0, 0, .004)); f = -.0525
    bm = bmesh.new(); bm.from_mesh(a.data); left = set(bm.verts); out = []                       # the scan's own handle lies flat: out
    while left:
        q = [left.pop()]; isle = set(q)
        while q:
            for e in q.pop().link_edges:
                for v in e.verts:
                    if v in left: left.discard(v); isle.add(v); q.append(v)
        X, Y, Z = ([v.co[i] for v in isle] for i in range(3)); w = max(X) - min(X)
        if min(Z) > .08 and w < .13: print('  piece %.3f..%.3f  %.3f..%.3f  %.3f..%.3f' % (min(X), max(X), min(Y), max(Y), min(Z), max(Z)))
        if min(Z) > .10 and .03 < w < .12: out += isle
    bmesh.ops.delete(bm, geom=out, context='VERTS'); bm.to_mesh(a.data); bm.free()
    for v in a.data.vertices:                                                               # an even front for the label
        k = min(1., max(0., (.076 - abs(v.co.x)) / .012)) * min(1., max(0., (.106 - abs(v.co.z)) / .012))
        if v.co.y < -.030: v.co.y += (f - v.co.y) * k * k * (3 - 2 * k)
    for m in a.data.materials:
        n = N(m.node_tree); R = {k: m.node_tree.nodes['F_' + k] for k in ('color', 'rough', 'metal', 'tint')}; C, Ro, Me = (R[k].inputs[0].links[0].from_socket for k in ('color', 'rough', 'metal'))
        l = n.lum(C); p = n.new('ShaderNodeSeparateXYZ'); n.put(p.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); x, y, z = p.outputs; mask = n.mul(n.step(l, .035, .075, 1., 0.), within(n, z, -.104, .104, .002)); g = n.math('MINIMUM', n.add(.27, n.mul(l, 6.)), .6)
        grey = n.new('ShaderNodeCombineColor'); [n.put(i, g) for i in grey.inputs]; c = n.mix(mask, n.mix(1., C, (1.9, 1.85, 1.75), 'MULTIPLY'), grey.outputs[0])
        for k, v in (('color', c), ('rough', n.lerp(mask, Ro, .45)), ('metal', n.lerp(mask, Me, 0.)), ('tint', mask)): m.node_tree.links.new(v, R[k].inputs[0])
    w = steel(color='#77756f', dirt=.5, rust=.05); tube([(.004, 0, .114), (.006, 0, .136), (.020, 0, .1455), (.054, 0, .1455), (.068, 0, .136), (.070, 0, .114)], .0030, w, 8, 4)
    for q in (.004, .070): boxy((.016, .018, .005), (q, 0, .1155), w, r=.0015)
    finish('oil_tin', tris=1050, tex=320)


def clear(pts, mat, seg=24): return lathe(pts, (0, 0, 0), mat, 'z', seg, 70)


@thing
def petbottle():
    # the kind with a loose cup for a foot
    clear([(.050, -.128), (.0545, -.108), (.0545, -.060), (.0528, -.056), (.0545, -.052), (.0545, .012), (.0528, .016), (.0545, .020), (.0545, .050), (.0525, .070), (.0465, .090), (.0360, .110), (.0240, .128), (.0150, .140), (.0136, .146), (.0136, .160)], glass(color='#d4ecee', opacity=.26)); k = plastic(color='#26282b', dirt=.3, wear=0, rough=.4)
    lathe([(0, -.142), (.036, -.144), (.041, -.150), (.049, -.150), (.0545, -.143), (.0563, -.130), (.0563, -.106), (.0555, -.1045), (.0548, -.106), (.0540, -.135), (0, -.1465 + .003)], (0, 0, 0), k, 'z', 24)
    torus(.0152, .0018, (0, 0, .1478), plastic(color='#c8d4d2', wear=.1), seg=20, n=6); cap(.0162, .0225, (0, 0, .1500), plastic(color='#7c7a76', tint=True, wear=0, dirt=.2), 26, 20)
    finish('petbottle', tris=1700, tex=224)


@thing
def glassbottle():
    # a lemonade bottle with a china stopper on a wire
    clear([(0, -.146), (.030, -.150), (.040, -.155), (.0470, -.153), (.0498, -.146), (.0500, .030), (.0485, .050), (.0420, .070), (.0310, .090), (.0220, .110), (.0175, .130), (.0160, .168), (.0195, .170), (.0205, .176), (.0195, .183), (.0150, .184)], glass(color='#5c9a62', opacity=.44)); w = steel(color='#8b8983', dirt=.35, wear=.1); c = china(color='#ded8c8', dirt=.25)
    lathe([(0, .180), (.0125, .180), (.0125, .186), (.0168, .190), (.0172, .200), (.0140, .208), (.0070, .2125), (0, .213)], (0, 0, 0), c, 'z', 20); torus(.0140, .0032, (0, 0, .1865), rubber(color='#a2402c', wear=.1), seg=20, n=6)
    torus(.0178, .0015, (0, 0, .150), w, seg=20, n=6)
    for s in (-1, 1): tube([(s * .0185, .000, .150), (s * .0235, -.010, .154), (s * .0240, -.004, .176), (s * .0205, 0, .199), (s * .010, 0, .2005)], .0014, w, 6, 4)
    tube([(-.0230, -.010, .154), (-.0215, -.022, .138), (-.012, -.0265, .118), (.012, -.0265, .118), (.0215, -.022, .138), (.0230, -.010, .154)], .0014, w, 6, 4)       # the lever hangs over the neck
    finish('glassbottle', tris=2100, tex=192)


@thing
def carboy():
    clear([(0, -.146), (.110, -.150), (.132, -.145), (.144, -.128), (.148, -.100), (.148, .070), (.146, .100), (.140, .128), (.128, .152), (.106, .176), (.076, .196), (.050, .212), (.037, .228), (.034, .245), (.034, .262)], glass(color='#8fc0a4', opacity=.32), 28); torus(.0355, .0042, (0, 0, .250), glass(color='#8fc0a4', opacity=.5), seg=24, n=6)
    p = plastic(color='#7c7a76', tint=True, wear=.25, dirt=.35, worn='#c9c4ba'); cap(.0375, .040, (0, 0, .2585), p, 34, 24)
    A = timber(name='a', grain='x', color='#dcb98a', dirt=.2, own=0, contrast=.5); B = timber(name='b', grain='y', color='#d0ab7a', dirt=.2, own=0, contrast=.5); P = timber(name='p', grain='z', color='#bd9566', dirt=.25, own=0, contrast=.5, wear=.2); st = steel(color='#5f5a52', rust=.5)
    for x in (-1, 1):
        for y in (-1, 1): boxy((.032, .032, .235), (x * .150, y * .150, -.0720), P, (0, 0, 0), .003, 1)
    r = [.3, -.5, .4, -.3, .6, -.4]
    for i, s in enumerate((-1, 1)):
        boxy((.360, .0135, .128), (0, s * .1735, -.085), A, (0, r[i] * .5 if s > 0 else 0, 0), .0025, 1); boxy((.356, .0135, .040), (.001, s * .1735, .018), A, (0, r[i + 2], 0), .0025, 1)
        for z, h in ((-.118, .062), (-.046, .062), (.018, .040)): boxy((.0135, .332, h), (s * .1735, 0, z), B, (r[(i * 3 + int(h * 100)) % 6], 0, 0), .0025, 1)
    for i in range(4): boxy((.330, .078, .013), (0, (i - 1.5) * .083, -.1785), A, r=.002, seg=1)
    for y in (-.13, .13): boxy((.030, .330, .010), (y, 0, -.1865), B, r=.002, seg=1)
    with detail():
        for s in (-1, 1):
            for x in (-.155, .155):
                for z in (-.125, -.045, .018): cyl(.0033, .0012, (x, s * .1806, z), st, 'y', 10, 0); cyl(.0033, .0012, (s * .1806, x, z), st, 'x', 10, 0)
    finish('carboy', tris=2250, tex=352)


@thing
def boost_cone():
    # a tin with a cone for a top
    p = paint(color='#7a7a77', tint=True, rough=.35, wear=.4, dirt=.3); st = steel(dirt=.4, rust=.12)
    lathe([(0, -.1155), (.064, -.1155), (.0655, -.1200), (.0695, -.1200), (.0705, -.1165), (.0692, -.1125), (.0675, -.1105)], (0, 0, 0), st, 'z', 32); lathe([(.0675, -.112), (.0675, .040)], (0, 0, 0), p, 'z', 32)
    lathe([(.0675, .039), (.0692, .0415), (.0708, .0455), (.0695, .0490), (.0660, .0490)], (0, 0, 0), st, 'z', 32); lathe([(.0662, .0480), (.0635, .0500), (.0560, .0660), (.0400, .0900), (.0290, .1050), (.0245, .1130)], (0, 0, 0), p, 'z', 32)
    lathe([(.0250, .1100), (.0275, .1130), (.0275, .1165), (.0235, .1185), (.0225, .130)], (0, 0, 0), st, 'z', 24); cap(.0262, .0300, (0, 0, .1235), st, 34, 24, .0013)
    with detail(): boxy((.0022, .0016, .150), (0, .0675, -.036), p, r=.0007)
    finish('boost_cone', tris=900, tex=288)


@thing
def boost_flask():
    # spun from one piece of aluminium, painted up to the neck
    p = paint(color='#7a7a77', tint=True, rough=.32, wear=.45, dirt=.25, worn='#c4c4c0'); al = steel(color='#b4b4b0', dirt=.3, rough=.4); k = plastic(color='#232427', wear=.35)
    lathe([(0, -.112), (.048, -.114), (.055, -.1195), (.0610, -.1180), (.0662, -.1110), (.0675, -.1020), (.0675, .036), (.0655, .054), (.0590, .070), (.0480, .083), (.0370, .091), (.0300, .096)], (0, 0, 0), p, 'z', 36)
    lathe([(.0305, .0945), (.0275, .0985), (.0262, .1040), (.0285, .1055), (.0285, .1090), (.0255, .1105), (.0245, .122)], (0, 0, 0), al, 'z', 24); cap(.0300, .0270, (0, 0, .1120), k, 22, 24, .0022)
    slab([(-.0170, .1360), (.0170, .1360), (.0150, .1480), (.0090, .1540), (-.0090, .1540), (-.0150, .1480)], .0080, (0, 0, 0), k, 'y', .0018, 2, holes=[[(-.0085, .1415), (-.0070, .1470), (.0070, .1470), (.0085, .1415)]])
    finish('boost_flask', tris=1000, tex=288)


@thing
def boost_jug():
    # enamelled steel, a ring for a finger, a cork
    p = paint(color='#7a7a77', tint=True, rough=.18, wear=.35, worn='#2a2522', worn_metal=.3, worn_rough=.6, dirt=.25, scratch=.1); d = china(color='#1d1c1e', worn='#6a4a36', wear=.3); c = timber(name='cork', color='#b48a5c', tex=None, grain=None, rough=.95, scratch=0., blotch=.4)
    lathe([(0, -.114), (.058, -.114), (.061, -.1195), (.0650, -.1195), (.0675, -.1140)], (0, 0, 0), d, 'z', 32); lathe([(.0672, -.1150), (.0676, -.1080), (.0676, .030), (.0655, .046), (.0580, .063), (.0440, .078), (.0310, .089), (.0245, .099), (.0225, .112)], (0, 0, 0), p, 'z', 32)
    lathe([(.0225, .111), (.0265, .1135), (.0280, .1170), (.0265, .1205), (.0215, .1215), (.0185, .1190)], (0, 0, 0), d, 'z', 24); lathe([(.0180, .1130), (.0205, .1440), (.0195, .1500), (.0150, .1535), (0, .1540)], (0, 0, 0), c, 'z', 18)
    tube([(.0225, 0, .1040), (.0400, 0, .1100), (.0560, 0, .1060), (.0650, 0, .0900), (.0640, 0, .0700), (.0560, 0, .0600)], .0052, d, 8, 4, radii=[1.2, 1., .95, .95, 1., 1.3])
    finish('boost_jug', tris=1000, tex=288)


@thing
def fryerpot():
    a = castalu(color='#8f908d', metal=.8, dirt=.7, wear=.4, tex=None, rough=.45, bump=.2, scratch=.6); i = castalu(name='in', color='#5a3c1c', metal=.2, dirt=.8, tex=None, rough=.4); st = steel(color='#6e6d6a', dirt=.7)
    oil = surface('oil', '#7a4508', rough=.07, bump=.05, wear=0, dirt=.15, scratch=0, blotch=.5, soft=0); crumb = surface('crust', '#4a2608', rough=.8, bump=.6, wear=0, dirt=.3, scratch=0); chip = surface('chip', '#c58a35', rough=.55, bump=.4, wear=.4, worn='#7a4312', worn_metal=0., dirt=.2, scratch=0, blotch=.5)
    lathe([(0, -.1155), (.128, -.1155), (.133, -.1195), (.142, -.1185), (.1515, -.1100), (.1548, -.0980), (.1552, .0960), (.1600, .1020), (.1690, .1050), (.1720, .1090), (.1712, .1140), (.1670, .1160), (.1610, .1140)], (0, 0, 0), a, 'z', 40)
    inside(lathe([(.1610, .1140), (.1530, .1040), (.1500, .0900), (.1495, .0100)], (0, 0, 0), i, 'z', 40)); inside(lathe([(.1505, .0210), (.1470, .0190), (0, .0185)], (0, 0, 0), oil, 'z', 40))
    lumps(torus(.1480, .0034, (0, 0, .0215), crumb, seg=40, n=6), .012, .0025)
    for s in (-1, 1):
        tube([(s * .156, -.052, .066), (s * .176, -.050, .068), (s * .206, -.036, .073), (s * .216, 0, .075), (s * .206, .036, .073), (s * .176, .050, .068), (s * .156, .052, .066)], .0085, st, 8, 4)
        for y in (-.052, .052): cyl(.0165, .006, (s * .1545 * cos(y / .155), .155 * sin(y / .155), .066), st, r=.0015, seg=16, rot=(0, 90, math.degrees(s * y / .155)))
    for x, y, z, r, l in ((.030, -.020, .0230, 25, .062), (-.040, .030, .0235, 100, .070), (-.070, -.048, .0215, 60, .055), (.066, .055, .0220, 150, .064), (.018, .088, .0215, 5, .050), (.092, -.040, .0210, 80, .044), (.024, -.010, .0330, 140, .058)): lumps(boxy((l, .0115, .0105), (x, y, z), chip, (r % 7 - 3, 5, r), .0022, 2, cut=2), .02, .0022, r)
    with detail():
        for j in range(90): q = j * 2.4; w = .02 + .125 * ((j * .618) % 1) ** .5; ball(.0018 + .0022 * ((j * .37) % 1), (w * cos(q), w * sin(q), .0190), crumb if j % 3 else chip, (1, 1, .5), 8, 5)
    finish('fryerpot', tris=1550, tex=352)


@thing
def coolerbottle():
    rib = lambda z: [(.1370, z - .012), (.1315, z - .006), (.1315, z + .006), (.1370, z + .012)]
    clear([(0, -.200), (.060, -.203), (.100, -.210), (.122, -.208), (.1335, -.196), (.1370, -.180), *rib(-.145), (.1370, -.118), (.1370, -.002), *rib(.028), *rib(.080), (.1365, .125), (.1310, .148), (.1130, .172), (.0800, .192), (.0520, .204), (.0400, .212), (.0355, .222), (.0355, .240)], glass(color='#6fb4de', opacity=.34), 28)
    torus(.0375, .0030, (0, 0, .2185), glass(color='#6fb4de', opacity=.5), seg=24, n=6); p = plastic(color='#7c7a76', tint=True, wear=.15, dirt=.2, worn='#c9c4ba')
    lathe([(.0385, .2215), (.0405, .2220), (.0412, .2440), (.0398, .2520), (.0360, .2550), (.0200, .2550), (.0185, .2530), (0, .2530)], (0, 0, 0), p, 'z', 28); boxy((.020, .014, .0035), (0, -.0465, .2245), p, (12, 0, 0), .0012, 2)
    with detail(): torus(.0408, .0009, (0, 0, .2285), p, seg=32, n=6)
    finish('coolerbottle', tris=2500, tex=192)


@thing
def canteen():
    k = cloth(color='#6f7048', dirt=.4, own=.1, size=.10); e = cloth(name='edge', color='#575a38', dirt=.4, own=.1); w = cloth(name='web', color='#75653f', size=.06, dirt=.45, own=.05, wear=0); al = steel(color='#a5a59f', dirt=.45, rough=.42); st = steel(color='#7d7a72', rust=.03)
    lathe([(0, -.0290), (.076, -.0290), (.088, -.0265), (.0965, -.0190), (.1005, -.0080), (.1010, 0), (.1005, .0080), (.0965, .0190), (.088, .0265), (.076, .0290), (0, .0290)], (0, 0, 0), k, 'y', 40); torus(.1010, .0030, (0, 0, 0), e, 'y', 40, 6)
    a = [math.radians(-90 + q) for q in range(-124, 125, 12)]; P = [(.1060 * cos(q), 0, .1060 * sin(q)) for q in a]                     # the strap goes round under the canteen and up to a loop
    L = [(-.116, -.002, .105), (-.127, -.006, .150), (-.112, -.012, .196), (-.066, -.015, .230), (0, -.016, .243), (.066, -.015, .230), (.112, -.012, .196), (.127, -.006, .150), (.116, -.002, .105)]
    ribbon(P + smooth([P[-1]] + L[::-1] + [P[0]])[1:], .022, .0026, w, r=0)
    for q in (-90, -20, 200): u = math.radians(q); boxy((.004, .030, .016), (.1085 * cos(u), 0, .1085 * sin(u)), e, (0, 90 - q - 90, 0), .0015, 1)
    boxy((.0065, .030, .024), (-.1265, -.006, .148), st, (0, 4, 0), .0015, 1)
    lathe([(.0300, .094), (.0290, .102), (.0245, .107), (.0225, .112), (.0225, .128)], (0, 0, 0), al, 'z', 24); cap(.0265, .0270, (0, 0, .1220), plastic(color='#1f2022', wear=.4), 26, 24, .0016)
    tube([(.0262, 0, .128), (.034, -.004, .120), (.0355, -.004, .108), (.030, -.002, .102)], .0016, st, 6, 4)
    with detail():
        for i in range(80): u = i / 80 * TAU; [boxy((.0045, .0009, .0011), (.0915 * cos(u), s * .0246, .0915 * sin(u)), w, (0, 90 - math.degrees(u), 0), 0) for s in (-1, 1)]     # stitches
    finish('canteen', tris=1450, tex=336)


@thing
def teaurn():
    b = brass(color='#9f7f45', dirt=.75, wear=.3, rough=.42); d = brass(name='dark', color='#836436', dirt=.8, rough=.45); t = timber(grain='z', color='#4a2814', dirt=.3, wear=.3); c = china(color='#cfc7b4', dirt=.35); r = china(name='red', color='#a5372b', dirt=.2)
    boxy((.236, .236, .016), (0, 0, -.2185), b, r=.004, seg=1); boxy((.204, .204, .009), (0, 0, -.2075), d, r=.003, seg=1); [ball(.017, (x * .096, y * .096, -.2285), d, (1, 1, .68), 8, 5) for x in (-1, 1) for y in (-1, 1)]
    lathe([(.090, -.204), (.088, -.197), (.070, -.189), (.055, -.176), (.050, -.162), (.060, -.153), (.056, -.145), (.064, -.138)], (0, 0, 0), b, 'z', 24)
    B = [(.060, -.140), (.074, -.133), (.094, -.116), (.112, -.092), (.124, -.064), (.130, -.036)]; lathe(B, (0, 0, 0), b, 'z', 30)
    with detail():                                                                        # raised ribs below
        for i in range(24): u = i / 24 * TAU; tube([(q * cos(u), q * sin(u), z) for q, z in B], .0024, b, 8, 3)
    lathe([(.128, -.040), (.1365, -.036), (.1385, -.030), (.1365, -.024), (.1355, .000), (.1385, .040), (.1375, .070), (.1290, .094), (.1160, .108), (.1080, .114), (.1140, .121), (.1140, .127), (.0880, .134), (.0700, .142), (.0600, .152), (.0620, .158), (.0520, .164), (.0500, .176), (.0600, .184), (.0540, .189), (0, .189)], (0, 0, 0), b, 'z', 30)
    for s in (-1, 1):
        for z in (.074, -.004): tube([(s * .130, 0, z), (s * .152, 0, z + (.012 if z > 0 else -.010)), (s * .176, 0, z + (.010 if z > 0 else -.008)), (s * .194, 0, z + (-.006 if z > 0 else .010)), (s * .196, 0, .058 if z > 0 else .012)], .0062, d, 6, 3); lathe([(.016, 0), (.014, .004), (.008, .007), (0, .007)], (s * .1365, 0, z), d, rot=(0, s * 90, 0), seg=10)
        lathe([(.0080, .008), (.0120, .012), (.0150, .024), (.0165, .035), (.0150, .046), (.0120, .058), (.0080, .062)], (s * .196, 0, 0), t, 'z', 10)
    lathe([(.026, 0), (.025, .005), (.015, .010), (.0115, .018), (.0110, .050), (.0145, .054), (.0145, .072), (.0110, .076), (0, .076)], (0, .130, -.062), b, 'y', 14); tube([(0, .194, -.062), (0, .206, -.064), (0, .211, -.074), (0, .212, -.090)], .0088, b, 8, 3, radii=[1., 1., 1.05, 1.2])      # the tap
    cyl(.0055, .034, (0, .193, -.038), d, 'z', 12, .001); slab([(-.026, -.022), (-.020, -.030), (-.008, -.027), (0, -.022), (.008, -.027), (.020, -.030), (.026, -.022), (.020, -.013), (.008, -.015), (0, -.019), (-.008, -.015), (-.020, -.013)], .005, (0, .193, 0), t, 'y', .0014, 2)
    lathe([(0, .189), (.034, .189), (.036, .1925), (.050, .199), (.0665, .212), (.0700, .226), (.0650, .240), (.0520, .251), (.0400, .256), (.0410, .2585), (.0385, .262), (.0260, .270), (.0120, .2745), (0, .275)], (0, 0, 0), c, 'z', 24); ball(.0098, (0, 0, .2805), r, (1, 1, 1.05), 10, 6)      # the teapot keeps warm on top
    tube([(.062, 0, .214), (.082, 0, .220), (.094, 0, .236), (.106, 0, .254)], .0085, c, 8, 3, radii=[1.5, 1.1, .85, .75]); tube([(-.060, 0, .243), (-.084, 0, .250), (-.098, 0, .238), (-.092, 0, .218), (-.066, 0, .210)], .0052, c, 6, 3)
    with detail():
        lathe([(.0695, .2175), (.0708, .2195), (.0711, .2260), (.0702, .2310), (.0690, .2335)], (0, 0, 0), r, 'z', 40); torus(.0402, .0011, (0, 0, .2585), r, seg=32, n=6)
        for i in range(28): u = i / 28 * TAU; ball(.0042, (.1395 * cos(u), .1395 * sin(u), .052), d, seg=8, rings=6)
        for i in range(16): u = i / 16 * TAU; cyl(.0042, .003, (.0510 * cos(u), .0510 * sin(u), .170), rubber(), r=0, seg=8, rot=(0, 90, math.degrees(u)))
        for z in (.036, .066): torus(.1385, .0011, (0, 0, z), d, seg=48, n=6)
    finish('teaurn', tris=1400, tex=272)


run()
