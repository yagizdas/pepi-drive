import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Tools and small gear. The game's axes: label side +z (Blender -y); what points forward (lens, disc, flame) at -z (Blender +y), but the hammer's face, the camera's lens and the torch of the welder at +z


# ------------------------------------------------------------------ helpers for scans
def loose(o):
    """the pieces of a mesh: [(indices, lowest corner, highest corner)]"""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); g = []
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        P = np.array([a.co for a in g]); out.append(({a.index for a in g}, P.min(0), P.max(0)))
    bm.free(); return out


def without(o, f=None, mat=None, face=None):
    """drops whole pieces f(lo, hi, n) -> True, faces of a material (part of its name), or faces face(middle, normal) -> True"""
    gone = set()
    if f:
        for i, lo, hi in loose(o):
            if f(lo, hi, len(i)): gone |= i
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    if gone: bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS')
    if mat: k = [i for i, m in enumerate(o.data.materials) if mat in m.name]; bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.material_index in k], context='FACES')
    if face: bmesh.ops.delete(bm, geom=[q for q in bm.faces if face(q.calc_center_median(), q.normal)], context='FACES')
    bm.to_mesh(o.data); bm.free(); return o


def seated(o, at=(0, 0, 0), size=(1, 1, 1)):
    """stretched, then its middle put there"""
    P = np.array([v.co for v in o.data.vertices]); c = (P.min(0) + P.max(0)) / 2; o.data.transform(Matrix.Translation(Vector(at)) @ Matrix.Diagonal((*size, 1)) @ Matrix.Translation(-Vector(c))); return o


def graft(o, f):
    """the surface of a scan changed: f(n, p, c, r, me, t) -> (color, rough, metal, tint); p = (x, y, z) in Blender's axes"""
    for m in o.data.materials:
        if m.get('only') or 'F_color' not in m.node_tree.nodes: continue
        t = m.node_tree; n = N(t); g = [t.nodes['F_' + k].inputs[0] for k in ('color', 'rough', 'metal', 'tint')]; s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); new = f(n, s.outputs, *[q.links[0].from_socket for q in g])
        for q, v, k in zip(g, new, 'crmt'):
            if not isinstance(v, bpy.types.NodeSocket): e = n.new('ShaderNodeRGB' if k == 'c' else 'ShaderNodeValue'); e.outputs[0].default_value = (*v[:3], 1) if k == 'c' else v; v = e.outputs[0]
            t.links.new(v, q)
    return o


def hsv(n, c): s = n.new('ShaderNodeSeparateColor', mode='HSV'); n.put(s.inputs[0], c); return s.outputs
def shade(n, c, sat=1., val=1., hue=.5): h = n.new('ShaderNodeHueSaturation'); n.put(h.inputs['Hue'], hue); n.put(h.inputs['Saturation'], sat); n.put(h.inputs['Value'], val); n.put(h.inputs['Color'], c); return h.outputs[0]
def far(n, *v): return n.math('SQRT', n.add(n.mul(v[0], v[0]), n.mul(v[1], v[1])))
def both(n, *v):
    r = v[0]
    for q in v[1:]: r = n.mul(r, q)
    return r


def hit(o, x, z, side=-1):
    """how far out the skin of an object is at (x, z), seen from the front (side=-1) or the back"""
    dg = bpy.context.evaluated_depsgraph_get(); h = BVHTree.FromObject(o, dg).ray_cast(Vector((x, side * 2., z)), Vector((0, -side, 0)))[0]; return h.y if h else 0.


def onto(o, q, off=.0006):
    """a flat thing (a sticker, letters) laid on the front of o"""
    apply(q); without(q, face=lambda c, k: k.y > -.5); t = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    for v in q.data.vertices:
        h = t.ray_cast(Vector((v.co.x, -2., v.co.z)), Vector((0, 1, 0)))[0]
        if h: v.co.y = h.y - off
    q.data.update(); return q


def round_(q, R):
    """bent round the upright axis: x becomes the way along the skin of a can, seen from the front"""
    apply(q)
    for v in q.data.vertices: a = v.co.x / R; r = R - v.co.y; v.co = Vector((r * sin(a), -r * cos(a), v.co.z))
    q.data.update(); return q


def moved(l, at=(0, 0, 0), rot=(0, 0, 0)):
    M = Matrix.Translation(Vector(at)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    for o in l: o.matrix_basis = M @ o.matrix_basis
    return l


_pa, _ca = paper, card; paper, card = (lambda **k: _pa(**{'wear': 0, **k})), (lambda **k: _ca(**{'wear': 0, **k}))      # thin things: wear looks for edges from inside: thin things would be nothing but edge


def rrect(w, d, r, n=4): return [(sx * (w / 2 - r) + r * cos(a), sy * (d / 2 - r) + r * sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, .25), (-1, -1, .5), (1, -1, .75)) for a in [(a0 + i / n * .25) * TAU for i in range(n + 1)]]


@thing
def hammer():
    a = scan('wooden_hammer_01', rot=(0, 0, 90), fit=('z', .40), at=(0, 0, -.01))

    def look(n, p, c, r, me, t):
        head = n.step(p[2], .1215, .1235); blot = n.noise(.05, 3.); hand = both(n, n.step(n.add(p[2], n.mul(n.sub(blot, .5), .10)), -.205, -.175), n.step(n.add(p[2], n.mul(n.sub(blot, .5), .16)), -.02, -.10))
        ash = shade(n, c, .72, 1.75); ash = n.mix(n.mul(hand, .78), ash, n.mix(1., ash, lin('#8a6648'), 'MULTIPLY'))                                    # sweat and oil of twenty years
        iron = shade(n, c, .45, 1.9); mark = both(n, n.step(p[0], .012, .013), n.step(p[1], .002, .006), n.step(p[2], .150, .146)); iron = n.mix(mark, iron, lin('#6d6a64'))
        face = n.step(n.mul(p[1], -1.), .0755, .0785); claw = n.step(p[1], .058, .074); bare = n.clamp(n.add(face, n.mul(claw, .75))); iron = n.mix(n.mul(bare, .8), iron, n.mix(1., lin('#c3c1bb'), n.step(n.noise(.008, 7.), .3, .62, .45, 1.1), 'MULTIPLY'))
        return n.mix(head, ash, iron), n.lerp(head, n.lerp(hand, r, .42), n.lerp(bare, .5, .3)), n.mul(head, .9), t
    graft(a, look); finish('hammer', tris=1500, tex=448)


@thing
def wrench():
    a = scan('combination_wrench', rot=(90, 0, 0), fit=('z', .389), at=(0, 0, -.0025)); a.data.transform(Matrix.Diagonal((1.13, 1.08, 1, 1)))

    def look(n, p, c, r, me, t):
        st = shade(n, c, .5, 2.1); x = n.math('ABSOLUTE', p[0]); red = both(n, n.step(x, .0104, .0096), n.step(p[2], -.101, -.099), n.step(p[2], .061, .059), n.step(n.add(n.noise(.02, 5., 8., .7), n.mul(n.noise(.05, 9.), .5)), .60, .66))     # what is left of the red in the hollow
        return n.mix(red, st, n.mix(1., lin('#9a2f22'), n.step(n.noise(.01, 2.), .3, .7, .55, 1.2), 'MULTIPLY')), n.lerp(red, r, .55), n.lerp(red, n.math('MAXIMUM', me, .85), 0.), t
    graft(a, look); st = steel(rough=.4)
    for s, k in ((-1, 'DROP  FORGED'), (1, '32  STEEL')): text(k, .0135, (0, hit(a, 0, -.02, s) + s * .0003, -.02), st, depth=.0007, rot=(90, -90, 0 if s < 0 else 180), bold=.0003)
    finish('wrench', tris=1400, tex=448)


@thing
def screwdriver():
    a = scan('screwdriver', fit=('z', .265), at=(0, 0, .0075)); a.data.transform(Matrix.Diagonal((1.12, 1.12, 1, 1)))

    def look(n, p, c, r, me, t):                                                            # a yellow handle; the print is painted over
        h = hsv(n, c); red = both(n, n.step(h[1], .5, .68), n.step(p[2], .012, .008)); side = n.math('DIVIDE', n.add(n.mul(p[0], .5), n.mul(p[1], -.866)), n.math('MAXIMUM', far(n, p[0], p[1]), .001)); pr = both(n, n.step(side, .82, .88), n.step(p[2], -.112, -.104), n.step(p[2], -.036, -.044)); k = n.math('MAXIMUM', red, pr)
        v = n.lerp(pr, n.step(h[2], .2, .85, .5, 1.05), n.step(n.noise(.01, 4.), .3, .7, .75, 1.)); return n.mix(k, c, n.mix(1., lin('#d59a26'), v, 'MULTIPLY')), n.lerp(k, r, .32), me, t
    graft(a, look); finish('screwdriver', tris=1000, tex=320)


@thing
def torch():
    a = scan('small_plastic_torch', rot=(0, 0, 180)); without(a, lambda lo, hi, n: n in (1808, 596, 194), mat='glass'); a = seated(a, G(0, 0, .0175), (1.3, .945, 1.3))

    def look(n, p, c, r, me, t):
        h = hsv(n, c); pr = both(n, n.step(p[2], .010, .014), n.step(p[1], -.100, -.096), n.step(p[1], .002, -.004)); c = n.mix(pr, c, n.mix(1., lin('#e0c040'), n.step(n.noise(.02, 4.), .3, .7, .8, 1.05), 'MULTIPLY')); y = n.math('MAXIMUM', n.step(h[1], .4, .6), pr)
        w = n.mul(n.step(n.add(n.noise(.05, 6., 8., .7), n.mul(n.noise(.008, 8.), .4)), .72, .95), .5); c = n.mix(y, c, shade(n, c, .95, .8, .485)); return n.mix(n.mul(w, y), c, lin('#4a3a22')), n.lerp(y, r, .5), me, t
    graft(a, look); lathe([(.0246, .0862), (.016, .0880), (0, .0886)], (0, 0, 0), glass(color='#cfdada', opacity=.22), 'y', 20); cyl(.0236, .0008, (0, .0850, 0), glow(color='#fff3cf'), 'y', 20, 0)
    finish('torch', tris=1150, tex=352, q=74)


@thing
def lantern():
    import forge
    K, Z = 1.05, -.1246; at = lambda l, d=0.: [(max(0, r - d) * K, z * K + Z) for r, z in l]; a = scan('Lantern_01', at=None, k=K)
    P = np.array([v.co for v in a.data.vertices]); a.data.transform(Matrix.Translation((0, 0, Z - P[:, 2].min())))
    for m in a.data.materials:
        if 'brass' in m.name: del m['only']; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value = 0; forge._adopt(m, 1, 1.25, None, 0)
    without(a, mat='glass'); wire = (780, 986, 630, 564); big = (2388, 1106, 1040, 944, 832); without(a, lambda lo, hi, n: n in wire)

    def look(n, p, c, r, me, t):                                                            # green enamel on the tank and the hood, bronze where it has gone
        z = n.math('DIVIDE', n.sub(p[2], Z), K); on = n.clamp(n.add(n.step(z, .0415, .041), n.mul(n.step(z, .1485, .149), n.step(z, .1885, .188)))); on = n.mul(on, n.step(n.add(n.noise(.03, 5., 8., .7), n.mul(n.noise(.006, 8.), .25)), .47, .53)); g = n.mix(1., lin('#2d5a44'), n.step(n.lum(c), .0, .16, .6, 1.5), 'MULTIPLY')
        return n.mix(on, c, g), n.lerp(on, r, .38), n.lerp(on, me, .1), t
    graft(a, look); rest = copy(a); without(rest, lambda lo, hi, n: n in big); m = rest.modifiers.new('d', 'DECIMATE'); m.ratio = .075; apply(rest); without(a, lambda lo, hi, n: n not in big); a['detail'] = True
    br = brass(color='#5f4228', dirt=.7)
    lathe(at([(0, 0), (.0478, 0), (.0486, .0011), (.0478, .0040), (.0454, .0139), (.0439, .0228), (.0439, .0293), (.0396, .0336), (.036, .0365), (.0288, .0396), (.0243, .0415), (.0189, .0418), (.0177, .0434), (.0174, .0513), (.0150, .0567), (.0108, .0586), (.0108, .0672), (0, .0672)], .0004), (0, 0, 0), br, seg=24)
    lathe(at([(.0150, .0590), (.0222, .0592), (.0278, .0640), (.0284, .0756), (.0270, .0756), (.0262, .0650), (.0150, .0615)], .0003), (0, 0, 0), br, seg=20)
    lathe(at([(.0240, .1290), (.0274, .1255), (.0265, .1324), (.0213, .1382), (.0211, .1490)], .0004), (0, 0, 0), br, seg=20)
    lathe(at([(.0211, .1560), (.0320, .1494), (.0355, .1493), (.034, .1502), (.0313, .153), (.0278, .159), (.0269, .1619), (.0269, .1705), (.0262, .1836), (.0246, .1872), (.0182, .1886), (.0181, .1906), (.0195, .1918), (.0195, .2047)], .0004), (0, 0, 0), br, seg=22)
    w = brass(color='#6b5134', dirt=.5); p = lambda x, z: (x * K, 0, z * K + Z); tube([p(-.0535, .150), p(-.0535, .165), p(-.0425, .245), p(-.030, .277), p(-.010, .290), p(0, .2925), p(.010, .290), p(.030, .277), p(.0425, .245), p(.0535, .165), p(.0535, .150)], .0017, w, 6, 2)
    tube([p(-.004, .208), p(-.0135, .225), p(0, .2375), p(.0135, .225), p(.004, .208)], .0014, w, 6, 2)
    globe = [(.0240, .0644), (.0267, .0700), (.0305, .0750), (.0331, .0808), (.0341, .0871), (.0333, .1014), (.0313, .1105), (.0272, .1188), (.0245, .1296)]
    for s in (0, 1, 2, 3): tube([((r + .0018) * K * cos(b), (r + .0018) * K * sin(b), z * K + Z) for i, (r, z) in enumerate(globe[::2]) for b in [s * PI / 2 + .3 + (i - 2) * .38]], .0011, w, 4, 1)
    lathe(at(globe), (0, 0, 0), glass(color='#d9dccb', opacity=.20), seg=18); lathe(at([(.0015, .066), (.0052, .072), (.0062, .078), (.0040, .087), (0, .099)]), (0, 0, 0), glow(color='#ffc566'), seg=8)
    finish('lantern', tris=1460, tex=296, q=72)


@thing
def spraycan():
    # one can for twelve colours: the body and what ran down it take the colour from the game
    a = scan('spray_paint_bottles_02'); without(a, lambda lo, hi, n: lo[0] > 0); seated(a, (0, 0, -.001), (.947, .947, .848))
    for v in a.data.vertices:                                                               # the button turns: it sprays forward, the print looks at you
        if v.co.z > .0765: v.co = Matrix.Rotation(math.radians(160), 3, 'Z') @ v.co

    def look(n, p, c, r, me, t):
        h = hsv(n, c); run = both(n, n.step(h[1], .4, .6), n.step(h[0], .68, .74)); body = both(n, n.step(p[2], -.0765, -.0745), n.step(p[2], .0465, .0445)); dark = both(n, body, n.step(n.lum(c), .11, .06), n.step(h[1], .75, .6)); k = n.math('MAXIMUM', run, dark)
        g = n.lerp(run, n.step(n.lum(c), .0, .05, .30, .46), .56); g = n.mul(g, n.step(n.noise(.01, 3.), .3, .7, .85, 1.1)); return n.mix(k, c, n.mix(1., (1, 1, 1), g, 'MULTIPLY')), n.lerp(k, r, .4), n.lerp(k, me, 0.), k
    graft(a, look); R = .0362; pa = paper(color='#d8cfb6', dirt=.5); ink = paper(color='#26221e', dirt=.2); red = paper(color='#a13a26', dirt=.2)
    with detail():
        for w, h, m, d in ((.064, .046, ink, .0002), (.061, .043, pa, .0006)): round_(boxy((w, .0004, h), (0, -d, .013), m, r=0, cut=12), R)
        for s, z, q, m in (('SPRAY', .0135, .024, ink), ('ENAMEL', .0105, .0095, red), ('SHAKE WELL', .0062, -.0018, ink)): round_(text(s, z, (0, -.0012, q), m, depth=.0003, bold=.0002), R)
    finish('spraycan', tris=950, tex=352, uv='new', q=75)


@thing
def multimeter():
    a = scan('retro_multimeter'); without(a, lambda lo, hi, n: n in (1080, 992, 298), mat='glass'); seated(a, (0, -.006, -.0035), (.74, .56, .793))
    graft(a, lambda n, p, c, r, me, t: (n.mix(n.step(n.lum(c), .03, .01), c, lin('#2a2a2b')), r, me, t)); red, blk, st = plastic(color='#a82a20'), rubber(color='#1c1c1d'), steel()
    with detail(): text('OH NO', .0085, (.013, hit(a, .013, .0095) - .0004, .0095), paper(color='#b02a1c', dirt=0), depth=.0002, bold=.0003)
    for s, m in ((1, red), (-1, blk)):
        tube([(s * .0315, -.034, -.098), (s * .036, -.040, -.107), (s * .060, -.034, -.112), (s * .084, -.014, -.088), (s * .086, -.004, -.045), (s * .070, -.004, -.008), (s * .063, -.006, .004)], .0023, m, 6, 3)
        lathe([(.0026, -.006), (.0042, -.002), (.0046, .040), (.0066, .043), (.0066, .046), (.0036, .049), (.0026, .056), (0, .057)], (s * .0605, -.006, .010), m, 'z', 8, rot=(0, s * -3, 0)); cyl(.0011, .026, (s * .0572, -.006, .078), st, 'z', 5, 0, rot=(0, s * -3, 0))
    finish('multimeter', tris=1400, tex=416, q=76)


@thing
def tyrepump():
    a = scan('tire_pump', rot=(0, 0, 180), fit=('z', .534), at=(0, 0, .01)); a.data.transform(Matrix.Diagonal((1.1, 1.1, 1, 1)))

    def look(n, p, c, r, me, t):
        b = both(n, n.step(far(n, p[0], n.add(p[1], .016)), .0186, .0180), n.step(p[2], -.222, -.220), n.step(p[2], .2075, .206)); chip = n.step(n.add(n.noise(.03, 5., 9., .72), n.mul(n.noise(.006, 8.), .35)), .80, .84); red = n.mix(1., lin('#a8301f'), n.step(n.noise(.05, 2.), .3, .7, .6, 1.25), 'MULTIPLY')
        return n.mix(b, shade(n, c, 1., 1.3), n.mix(chip, red, lin('#8b867d'))), n.lerp(b, r, .4), n.lerp(b, me, n.mul(chip, .8)), t
    graft(a, look); br, f, ink = brass(), paper(color='#dcd3ba', dirt=.3), paper(color='#1c1a18', dirt=0); y = -.0485
    cyl(.006, .02, (0, -.036, -.02), br, 'y', 10); lathe([(.0, -.012), (.0255, -.012), (.0275, -.009), (.0275, .003), (.0262, .0045), (.0248, .0030), (0, .0030)], (0, y + .001, -.02), br, rot=(90, 0, 0), seg=22)
    with detail():
        cyl(.0246, .0006, (0, y - .0022, -.02), f, 'y', 28, 0); q = y - .0027
        for i in range(21): b = math.radians(225 - i * 13.5); l = .0052 if i % 5 == 0 else .003; boxy((l, .0004, .0009), ((.0225 - l / 2) * cos(b), q, -.02 + (.0225 - l / 2) * sin(b)), ink, (0, -math.degrees(b), 0), r=0)
        text('BAR', .0058, (0, q, -.034), ink, depth=.0002); boxy((.0195, .0006, .0014), (-.0045, q - .0002, -.0135), paper(color='#a02a1a', dirt=0), (0, 55, 0), r=0); cyl(.0024, .0008, (0, q - .0003, -.02), ink, 'y', 12, 0)
    finish('tyrepump', tris=1400, tex=352, q=76)


@thing
def welder():
    # the bottle stands on the axis; the flame comes out at (0, .158, .118) of the game
    a = scan('propane_torch', at=None); P = np.array([v.co for v in a.data.vertices]); a.data.transform(Matrix.Translation((-(P[:, 0].min() + P[:, 0].max()) / 2 - .005, 0, -P[:, 2].min()))); without(a, lambda lo, hi, n: n in (527, 112)); a.data.transform(Matrix.Translation((0, 0, -.145)) @ Euler((0, 0, math.radians(75))).to_matrix().to_4x4() @ Matrix.Diagonal((1.07, 1.07, .898, 1)))
    graft(a, lambda n, p, c, r, me, t: (n.mix(n.step(p[2], .050, .046), c, shade(n, c, .85, .62, .49)), r, me, t)); br, blk = brass(color='#8a6430', dirt=.7), rubber()
    lathe([(.0095, 0), (.0095, .005), (.0062, .007), (.0062, .016), (.0050, .018), (0, .018)], (0, 0, .058), br, seg=14); tube([(0, 0, .070), (0, 0, .110), (0, -.006, .136), (0, -.028, .154), (0, -.056, .158), (0, -.076, .158)], .0042, br, 8, 3)
    lathe([(.0042, .062), (.0068, .064), (.0068, .070), (.0056, .072), (.0056, .078), (.0098, .083), (.0104, .086), (.0104, .112), (.0112, .1135), (.0112, .118), (.0094, .118), (.0088, .108), (0, .106)], (0, 0, .158), br, rot=(90, 0, 0), seg=16)
    soot = darksteel(wear=0)
    with detail():
        for i in range(6): b = i / 6 * TAU; cyl(.0022, .002, (.0102 * cos(b), -.092, .158 + .0102 * sin(b)), soot, rot=(0, 90 - math.degrees(b), 0), seg=10, r=0)
    for z in (-.095, -.015): lathe([(.0312, -.003), (.0324, -.0024), (.0324, .0024), (.0312, .003)], (0, 0, z), blk, seg=20); torus(.0115, .0019, (0, .0410, z), blk, seg=12, n=5)            # they hold the rods the game puts there
    finish('welder', tris=1350, tex=352, q=76)


@thing
def jack():
    c = paint(color='#c27a1e', rust=.10, wear=.5, wear_width=.0006, dirt=.6); st, irn = steel(dirt=.6, rust=.1), castiron(rust=.3); S.y = 0
    for z, w, d, s in ((-.0865, .200, .120, 1), (.0830, .112, .092, -1)):                   # base and saddle: pressed channels
        boxy((w, d, .006), (0, 0, z), c, r=.0025); [slab([(-w * .36, 0), (w * .36, 0), (w * .20, s * .026), (-w * .20, s * .026)], .0035, (0, y, z), c, r=.0008) for y in ((-.036, .036) if s > 0 else (-.031, .031))]
    for x in (-.075, .075): cyl(.007, .0014, (x, 0, -.0833), irn, 'z', 14, 0)
    for sx in (-1, 1):
        for z0, w in ((-.068, .0305), (.068, .0255)):                                       # four arms, each folded to a U
            p, q = Vector((sx * .020, 0, z0)), Vector((sx * .094, 0, .004)); d = q - p; L = d.length; ang = -math.degrees(math.atan2(d.z, d.x)); m = (p + q) / 2; up = 1 if z0 < 0 else -1; e = [(-L / 2 - .009, -.004), (-L / 2 - .004, -.010), (L / 2 + .006, -.010), (L / 2 + .011, 0), (L / 2 + .006, .010), (-L / 2 - .004, .010), (-L / 2 - .009, .004)]
            for y in (-w, w): slab(e, .0032, (m.x, y, m.z), c, r=.0007, rot=(90, ang, 0))
            o = boxy((L * .74, w * 2, .003), (0, 0, 0), c, r=.0006); o.matrix_basis = Matrix.Translation(m) @ Euler((0, math.radians(ang), 0)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -.0092 * up * sx * (1 if sx > 0 else -1)))
            cyl(.0055, w * 2 + .016, (p.x, 0, p.z), st, 'y', 10, .001); [cyl(.0085, .002, (p.x, s * (w + .005), p.z), st, 'y', 10, 0) for s in (-1, 1)]
        cyl(.0125, .074, (sx * .094, 0, .004), irn, 'y', 16, .0015)
    cyl(.0072, .272, (.022, 0, .004), st, 'x', 10, .001)
    with detail():
        for i in range(56): torus(.0070, .0010, (-.078 + i * .0028, 0, .004), st, 'x', 12, 4)
    cyl(.012, .010, (.112, 0, .004), irn, 'x', 6, .001); cyl(.0105, .012, (.152, 0, .004), irn, 'x', 14, .001)
    tube([(.150, 0, .004), (.190, 0, .004), (.200, 0, .012), (.204, 0, .050), (.212, 0, .060), (.248, 0, .060)], .0052, irn, 8, 3); cyl(.0085, .034, (.232, 0, .060), c, 'x', 12, .002)
    boxy((.094, .074, .014), (0, 0, .0935), rubber(), r=.004); [boxy((.094, .006, .008), (0, y, .1035), rubber(), r=.0018) for y in (-.030, -.015, 0, .015, .030)]
    with detail(): text('MAX 1500 KG', .010, (0, -.0465, .0825), paper(color='#241d16'), depth=.0004)
    finish('jack', tris=1450, tex=352, q=75)


@thing
def sponge():
    def holes(n, c, r, me, m):
        big, small = n.voronoi(.017, 3.), n.voronoi(.0052, 7.); h = n.clamp(n.add(n.step(n.add(big, n.mul(n.noise(.02, 2.), .3)), .42, .30), n.mul(n.step(small, .42, .22), .75))); return n.mix(h, c, n.mix(1., c, lin('#a88246'), 'MULTIPLY')), r, me
    y = cloth(color='#cfa040', tex=None, wear=0, dirt=.35, coat=holes, bump=.9); g = cloth(color='#3a6845', wear=0, dirt=.5, bump=1.)
    b = subsurf(boxy((.148, .098, .058), (0, 0, .0085), y, r=.010, seg=3, cut=5), 1); lumps(b, .035, .0035, 1); b2 = subsurf(boxy((.151, .101, .0145), (0, 0, -.0285), g, r=.004, cut=5), 1); lumps(b2, .03, .002, 3)

    def dent(v): k = max(0., 1 - ((v.x - .030) ** 2 + (v.y + .025) ** 2) / .0016); return Vector((v.x * (1 + .02 * sin(v.y * 40)), v.y, v.z - (k * .007 if v.z > .01 else 0) + .0025 * sin(v.x * 25)))
    warp(b, dent); warp(b2, dent)
    with detail():
        import random; random.seed(4); h = cloth(color='#8a6426', tex=None, dirt=.3, wear=0)
        for i in range(34): x, q, k = random.uniform(-.066, .066), random.uniform(-.042, .042), random.uniform(.0012, .0036); ball(k, (x, q, .0372 + .0022 * sin(x * 25)), h, (1, random.uniform(.6, 1), .35), 10, 6)
    finish('sponge', tris=600, tex=256, cage=.005)


@thing
def polisher():
    blue = paint(color='#3c6a8e', rough=.35, wear=.4, dirt=.5); alu, blk, red = castalu(wear=.5), rubber(), plastic(color='#a8301f')
    b = lathe([(0, .070), (.018, .069), (.030, .062), (.0365, .046), (.0385, .020), (.0385, -.050), (.0365, -.054), (.0365, -.060), (.0385, -.064), (.0370, -.112), (.0300, -.134), (.0190, -.146), (.0165, -.150), (0, -.150)], (0, 0, .060), blue, 'y', 24); warp(b, lambda v: Vector((v.x * .96, v.y, .060 + (v.z - .060) * (1.02 if v.z > .06 else .92))))
    lathe([(0, .052), (.018, .050), (.032, .042), (.040, .028), (.0415, .010), (.047, .004), (.047, -.004), (.0, -.004)], (0, .050, .006), alu, 'z', 24); [bolt((.0405 * cos(a), .050 + .0405 * sin(a), .011), 'z', .0035, steel(), washer=False) for a in (.8, 2.35, 3.93, 5.5)]
    cyl(.074, .006, (0, .050, -.002), blk, 'z', 28, .002); w = cloth(color='#d8ccaa', dirt=.45, bump=1.); f = lathe([(0, -.0015), (.060, -.0015), (.078, -.004), (.0865, -.012), (.0885, -.020), (.0850, -.030), (.074, -.0355), (.050, -.0365), (0, -.036)], (0, .050, 0), w, 'z', 32); subsurf(f, 1); lumps(f, .011, .0035, 2)
    lathe([(.009, .030), (.0135, .034), (.0135, .040), (.0165, .044), (.0185, .060), (.0185, .092), (.0205, .100), (.0190, .108), (0, .110)], (-.012, .026, .062), blk, 'z', 14, rot=(0, -90, 0)); cyl(.010, .02, (-.043, .026, .062), alu, 'x', 12)
    boxy((.017, .044, .010), (0, -.080, .098), red, (2, 0, 0), .003); boxy((.026, .056, .006), (0, -.080, .0965), blk, r=.002)
    lathe([(.0115, 0), (.0115, -.012), (.0085, -.030), (0, -.030)], (0, -.146, .060), blk, 'y', 10); tube([(0, -.170, .060), (.004, -.196, .052), (.022, -.216, .020), (.044, -.212, -.008), (.058, -.190, -.030)], .0052, blk, 7, 3)
    with detail():
        dk = darksteel(wear=0, dirt=.8)
        for s in (-1, 1): [boxy((.004, .0035, .022), (s * .0366, -.074 - i * .0075, .060), dk, r=.001) for i in range(5)]
        boxy((.002, .040, .020), (.0369, .010, .060), steel(), r=.0006); text('POLISHER 70', .0062, (.0382, .010, .0635), dk, 'x', .0002); text('220 V  900 RPM', .0042, (.0382, .010, .0560), dk, 'x', .0002)
        for i in range(8): torus(.0187, .0007, (-.074 - i * .0045, .026, .062), blk, 'x', 16, 4)
    finish('polisher', tris=1400, tex=352, q=75)


@thing
def grinder():
    gr = paint(color='#355c4c', rough=.45, wear=.5, dirt=.55); alu, blk, st = castalu(wear=.5), rubber(), steel(dirt=.6)
    b = lathe([(0, .020), (.031, .020), (.0345, .017), (.0355, -.060), (.0340, -.070), (.0300, -.086), (.0285, -.104), (.0290, -.150), (.0300, -.160), (0, -.160)], (0, 0, 0), gr, 'y', 22); warp(b, lambda v: Vector((v.x * .98, v.y, v.z * 1.02)))
    lathe([(0, 0), (.0310, 0), (.0330, -.002), (.0330, -.010), (.0300, -.027), (.012, -.034), (.0095, -.040), (.0085, -.046), (0, -.046)], (0, -.158, 0), blk, 'y', 18)
    c = slab([(-.034, .0), (.034, .0), (.034, .044), (.026, .066), (.010, .076), (-.010, .076), (-.026, .066), (-.034, .044)], .056, (0, .014, .002), alu, 'z', .008, 3); [bolt((x, y, .030), 'z', .0034, st, washer=False) for x, y in ((-.025, .024), (.025, .024), (-.020, .070), (.020, .070))]
    cyl(.024, .016, (0, .060, -.030), alu, 'z', 20, .002); disc = surface('disc', '#5d4b3d', tex='concrete_wall_003', size=.05, contrast=1.2, rough=.95, bump=1., wear=.3, worn='#8a7460', worn_metal=0, dirt=.3)
    cyl(.074, .0055, (0, .060, -.0445), disc, 'z', 30, .0012); cyl(.0135, .006, (0, .060, -.0490), st, 'z', 6, .001); lathe([(.0365, -.0415), (.080, -.0405), (.0825, -.037), (.0825, -.053), (.0812, -.053), (.0812, -.038), (.0365, -.0400)], (0, .060, 0), darksteel(rust=.15), 'z', 20, arc=190, rot=(0, 0, 175)); cyl(.030, .010, (0, .060, -.036), darksteel(), 'z', 20, .002)
    cyl(.0085, .02, (.040, .042, 0), st, 'x', 10); lathe([(0, .046), (.016, .047), (.0175, .052), (.0145, .060), (.0165, .080), (.0165, .108), (.0190, .116), (.0170, .126), (0, .130)], (0, .042, 0), blk, 'x', 14)
    boxy((.016, .050, .009), (0, -.045, .0375), plastic(color='#c99a26'), (1.5, 0, 0), .003)
    with detail():
        dk = darksteel(wear=0, dirt=.8); cyl(.034, .0006, (0, .060, -.0476), paper(color='#9a3222'), 'z', 28, 0)
        for i in range(5):
            for s in (-1, 1): boxy((.004, .0035, .024), (s * .0338, -.045 - i * .007 + .0, 0), dk, r=.001)
        boxy((.002, .036, .019), (.0345, .0, .0), st, r=.0005); text('115 MM', .0075, (.0358, .0, .003), dk, 'x', .0002); text('11000 RPM', .0045, (.0358, 0, -.0045), dk, 'x', .0002)
        for i in range(7): torus(.0165, .0007, (.080 + i * .0045, .042, 0), blk, 'x', 16, 4)
    finish('grinder', tris=1450, tex=384, q=77)


@thing
def wirebrush():
    w = timber(color='#dba56a', own=0, contrast=.6, size=.25, grain='y', wear=.5, dirt=.5); e = [(-.0215, .118), (-.0170, .1205), (.0170, .1205), (.0215, .118), (.0230, .108), (.0230, -.012), (.0205, -.026), (.0140, -.040), (.0120, -.056), (.0140, -.085), (.0165, -.115), (.0160, -.138), (.0110, -.152), (0, -.156), (-.0110, -.152), (-.0160, -.138), (-.0165, -.115), (-.0140, -.085), (-.0120, -.056), (-.0140, -.040), (-.0205, -.026), (-.0230, -.012), (-.0230, .108)]
    a = slab(e, .021, (0, 0, .0125), w, 'z', .0045, 3); cut(a, cyl(.0045, .05, (0, -.136, .012), seg=10, r=0)); warp(a, lambda v: Vector((v.x, v.y, v.z + (.004 * sin(max(0, -v.y - .03) * 14)))))
    import random; random.seed(2); st = steel(color='#77756f', wear=0, dirt=.5, bump=.6); br = steel(color='#8a7a50', wear=0, dirt=.5, bump=.6)
    for i in range(4):
        for j in range(10): x, y = -.0162 + i * .0108, .108 - j * .0124; lean = random.uniform(-9, 9) + (12 if j == 0 else 0), random.uniform(-10, 10) + (i - 1.5) * 4; cyl(.0030, .032, (x, y, -.0125), br if (i + j * 3) % 7 == 0 else st, seg=5, r=0, top=.0021, rot=(-lean[0], lean[1], 0))
    with detail():
        for i in range(4):
            for j in range(10): cyl(.0009, .0008, (-.0162 + i * .0108, .108 - j * .0124, .0231), st, seg=6, r=0)
    finish('wirebrush', tris=1000, tex=320)


@thing
def snapper():
    # everything the game puts on it (number at the back, lamp in front, the photo in its slot) finds its place by the old drawing's numbers: g(x, y, z) of the game
    sh, face, rim, blk = plastic(color='#38322e', worn='#7a6a58', bump=.25), plastic(color='#c4b999', worn='#8d8268', dirt=.45), plastic(color='#8f8776', wear=.2), rubber(color='#1a1a1b', dust=.1); g = lambda x, y, z: G(x, y, z)
    out = [(.050, -.055), (.050, .001), (.044, .006), (.044, .013), (.049, .018), (.049, .052), (.045, .056), (.006, .056), (.001, .052), (-.002, .0305), (-.043, .0300), (-.048, .025), (-.048, -.050), (-.044, -.055)]
    slab([(-z, y) for z, y in out], .132, (0, 0, 0), sh, 'x', .0032, 3); boxy((.127, .006, .050), g(0, -.024, .0500), face, r=.0022); boxy((.127, .004, .0335), g(0, .0360, .0495), face, r=.0016)
    ora, red, silver, dark = plastic(color='#c08428', wear=0), plastic(color='#96381f', wear=0), steel(color='#c9cccb', rough=.3, dirt=.25, wear=0), plastic(color='#121316', rough=.2, wear=0)
    with detail():
        for x, w, m in ((-.0455, .010, ora), (-.0365, .006, red), (-.0305, .004, plastic(color='#5a3a26', wear=0))): boxy((w, .0008, .0496), g(x, -.024, .0532), m, r=0)
        text('MOMENT 10', .0050, g(.044, -.0445, .0533), sh, depth=.0002); cyl(.0036, .001, g(-.053, .037, .0514), dark, 'y', 14, 0)
        for x in (-.0655, .0655): [boxy((.0014, .0030, .034), g(x, -.026, -.034 + i * .0075), blk, r=.0006) for i in range(6)]
        for i in range(9): boxy((.0018, .0010, .017), g(-.0405 + i * .0066, .037, .0528), rim, r=.0004)
        for y in (-.034, -.040, -.046): boxy((.022, .0010, .0018), g(.044, y, -.0484), blk, r=0)
    lathe([(.0335, 0), (.0335, .004), (.0300, .006), (.0295, .013), (.0275, .0150), (.0255, .0152), (.0250, .0215), (.0240, .0228), (.0215, .0228), (.0205, .0190), (.0160, .0172), (.0145, .0172), (0, .0172)], g(.012, -.020, .0515), blk, rot=(90, 0, 0), seg=26); torus(.0318, .0016, g(.012, -.020, .0552), rim, 'y', 26, 5)
    ball(.0140, g(.012, -.020, .0672), chrome(color='#1d2a3a', rough=.05, metal=.6, wear=0, dirt=.1), (1, .32, 1), 18, 8); boxy((.0600, .003, .0205), g(-.0140, .037, .0510), silver, r=.0008); boxy((.026, .004, .0190), g(.0440, .037, .0505), dark, r=.0012)
    lathe([(.0098, 0), (.0098, .0025), (.0080, .0030), (.0076, .0052), (.0060, .0062), (0, .0064)], g(.053, -.030, .0528), plastic(color='#a82a1c', wear=.2), rot=(90, 0, 0), seg=16)
    boxy((.034, .012, .024), g(.036, .040, .000), blk, r=.004); boxy((.021, .002, .013), g(.036, .040, -.0066), dark, r=.0008)
    boxy((.112, .016, .0012), g(0, .0304, -.026), plastic(color='#6f6858', wear=0), r=.0004); boxy((.104, .0050, .0012), g(0, .0309, -.026), rubber(color='#0b0a0a', wear=0, dust=0), r=0)
    boxy((.082, .003, .036), g(-.016, -.026, -.0483), plastic(color='#2c2723', wear=0, bump=.25), r=.0012); boxy((.024, .002, .018), g(.046, -.018, -.0484), dark, r=.0006); boxy((.030, .004, .004), g(-.016, -.049, -.0490), blk, r=.001)
    for s in (-1, 1): tube([g(s * .0655, .010, -.016), g(s * .0705, .008, -.013), g(s * .0705, .003, -.011), g(s * .0655, .001, -.009)], .0013, steel(), 6, 2)
    finish('snapper', tris=1450, tex=432, q=78)


@thing
def filmpack():
    c = card(color='#cdc3a8', worn='#e9e0c8', dirt=.4); b = boxy((.108, .030, .098), (0, 0, 0), c, r=.0014, cut=3); warp(b, lambda v: Vector((v.x, v.y * (1 + .02 * (1 - (v.x / .054) ** 2) * (1 - (v.z / .049) ** 2)) if abs(v.z) < .03 and v.z < -.01 else v.y, v.z)))
    with detail():
        for z, h, m in ((-.030, .014, card(color='#bd842c')), (-.0195, .006, card(color='#94382a')), (-.0395, .003, card(color='#5a3a26'))): boxy((.1088, .0308, h), (0, 0, z), m, r=.0005)
        k = card(color='#4d4335'); boxy((.092, .0006, .0008), (0, .0, .0490), k, (90, 0, 0), r=0); boxy((.0006, .022, .0005), (-.046, 0, .0490), k, r=0); boxy((.0006, .022, .0005), (.046, 0, .0490), k, r=0); text('10 x 8.8 CM   KEEP COOL', .0058, (0, .0156, .020), k, '-y', .0002); text('LOAD IN SHADE', .0085, (0, .0156, .008), k, '-y', .0002)
    finish('filmpack', tris=250, tex=256)


def tin(w, d, z0, zs, z1, m, inner, r=.012):
    """a flat tin with a stamped lid: bottom, seam and top"""
    slab(rrect(w, d, r), zs - z0 + .002, (0, 0, (z0 + zs) / 2), m, 'z', .003, 3); slab(rrect(w - .003, d - .003, r), .004, (0, 0, zs), inner, 'z', .0006); slab(rrect(w + .0024, d + .0024, r + .001), .0032, (0, 0, zs + .0038), m, 'z', .0014, 2); slab(rrect(w, d, r), z1 - zs - .002, (0, 0, (z1 + zs) / 2 + .001), m, 'z', .0040, 4)
    for x in (-w * .28, w * .28): cyl(.0030, .020, (x, d / 2 + .0022, zs + .002), m, 'x', 8, .0006)
    boxy((.022, .003, .013), (0, -d / 2 - .0016, zs + .0005), m, r=.0012); cyl(.0022, .024, (0, -d / 2 - .0022, zs + .0065), m, 'x', 8, .0005)


@thing
def patchkit():
    tin(.140, .100, -.0225, .003, .0222, paint(color='#a8301f', wear=.55, dirt=.5, rust=.12), darksteel()); rb = rubber(dust=.3); a = cyl(.0185, .0022, (.0705, -.030, .0046), rb, 'z', 18, .0008); warp(a, lambda v: Vector((v.x, v.y, v.z - max(0, v.x - .072) ** 2 * 26)))
    with detail(): boxy((.128, .0006, .0008), (0, -.0503, -.014), darksteel(), r=0)
    finish('patchkit', tris=650, tex=256)


@thing
def fusetin():
    tin(.090, .065, -.0175, .0025, .0172, paint(color='#b8923a', wear=.6, dirt=.5, rust=.12), darksteel(), .009); br = brass(); cyl(.0040, .019, (.0480, -.020, .0050), china(color='#c9d2cd', dirt=.2), 'x', 10, .0005, rot=(0, 96, 12))
    for s in (-1, 1): cyl(.0046, .0060, (.0480 + s * .0108, -.020 + s * .0022, .0050 - s * .0011), br, seg=10, r=.0006, rot=(0, 96, 12))
    finish('fusetin', tris=650, tex=256)


@thing
def funnel():
    p = plastic(color='#b9601f', worn='#d98f52', dirt=.6, rough=.5, dirt_color='#1b120b'); lathe([(.0105, -.108), (.0125, -.110), (.0155, -.108), (.0205, -.022), (.0240, -.012), (.0880, .058), (.0900, .064), (.0905, .080), (.0935, .082), (.0935, .085), (.0880, .085), (.0868, .066), (.0845, .060), (.0210, -.010), (.0160, -.022), (.0120, -.080), (.0105, -.108)], (0, 0, 0), p, seg=28)
    for i in range(4): a = i * 90 + 45; slab([(.0165, -.075), (.0205, -.024), (.030, -.0085), (.040, .0025), (.0245, -.024), (.0185, -.075)], .0024, (0, 0, 0), p, r=.0006, rot=(90, 0, a))
    q = slab([(.090 + x, y) for x, y in [(0, -.014), (.022, -.0135), (.036, -.008), (.0415, 0), (.036, .008), (.022, .0135), (0, .014)]], .0032, (0, 0, .0832), p, 'z', .0010); cut(q, cyl(.0062, .02, (.1185, 0, .083), seg=12, r=0))
    finish('funnel', tris=850, tex=288, ao=.5)


def clip(col, met):
    """a clip for a battery, its mouth to +y"""
    l = []
    for s in (1, -1):
        l.append(slab([(-.020, s * .0110), (-.004, s * .0085), (.010, s * .0095), (.024, s * .0100), (.034, s * .0045), (.036, s * .0006), (.032, s * .0012), (.022, s * .0065), (.006, s * .0050), (-.020, s * .0075)][::s], .013, (0, 0, 0), met, 'x', .0006)); l.append(slab([(-.060, s * .0205), (-.050, s * .0205), (-.020, s * .0130), (-.002, s * .0110), (-.002, s * .0055), (-.022, s * .0070), (-.052, s * .0140), (-.060, s * .0145)][::s], .017, (0, 0, 0), col, 'x', .0018))
    l.append(cyl(.0055, .019, (0, 0, 0), met, 'x', 10, .0008)); return l


@thing
def jumpleads():
    red, blk, cu = rubber(color='#a32a20', worn='#c46a5c', dust=.25), rubber(color='#1f1f20', dust=.25), copper(color='#9a6238', wear_width=.0006)
    for s, m, z0, a0 in ((-1, red, -.024, .3), (1, blk, -.012, 1.9)):
        n = 42; T_ = 2.38 * TAU; f = lambda t: (lambda a, r: Vector((r * cos(a) + s * .006, r * .94 * sin(a) + s * .004, z0 + t * .034 + .003 * sin(a * 2.3))))(a0 + t * T_, .086 - .012 * sin(t * 9 + s) * sin(PI * t)); pts = [f(i / n) for i in range(n + 1)]; ends = []
        for t, d in ((0, -1), (1, 1)): p = f(t); v = (f(t + .004 * d) - p); v.z = 0; v.normalize(); q = p + v * .085 + Vector((0, 0, .016 if d < 0 else .008)) - Vector((p.x, p.y, 0)).normalized() * .024; ends.append((p + v * .024 + Vector((0, 0, .008)), q, v))
        tube([ends[0][1] - ends[0][2] * .050, ends[0][0]] + pts[1:-1] + [ends[1][0], ends[1][1] - ends[1][2] * .050], .0062, m, 6, 1)
        for _, q, v in ends: moved(clip(m, cu), q, (0, s * 14, math.degrees(math.atan2(-v.x, v.y))))
    finish('jumpleads', tris=1650, tex=288, q=75)


@thing
def towrope():
    n = 4; R = .106; core = cloth(color='#7d3f16', tex=None, dirt=.6, wear=0); st = [cloth(color='#b9601f', tex=None, dirt=.3, wear=0), cloth(color='#ad561b', tex=None, dirt=.3, wear=0), cloth(color='#c9b48c', tex=None, dirt=.3, wear=0)]; path = lambda t: (lambda a: Vector(((R - .006 * sin(a * .83 + 1)) * cos(a), (R - .006 * cos(a * .71)) * sin(a), -.052 + t * .108 + .003 * sin(a * 1.7))))(t * n * TAU)
    tube([path(i / 76) for i in range(77)], .0120, core, 7, 1)
    with detail():
        N_ = 1100
        for k in range(3):
            l = []
            for i in range(N_ + 1): t = i / N_; p = path(t); d = (path(min(1, t + .0005)) - path(max(0, t - .0005))).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u.cross(d); b = t * n * 17 * TAU + k * TAU / 3; l.append(p + (u * cos(b) + w * sin(b)) * .0066)
            tube(l, .0072, st[k], 6, 1, smooth=False)
    web = cloth(color='#33302d', dirt=.5, dust=.3, wear=0); slab(rrect(.042, .144, .016), .034, (.106, 0, .002), web, 'y', .0015, 2, holes=[rrect(.036, .138, .013)[::-1]]); boxy((.030, .038, .004), (.106, 0, .0755), steel(rust=.1), r=.0012)
    hk = steel(color='#8f8d88', rust=.2, dirt=.5)
    for s in (-1, 1):                                                                       # two forged hooks lie on top, tied into the ends of the rope
        l = [tube([(0, 0, 0), (0, -.018, 0), (.004, -.034, 0), (.020, -.044, 0), (.036, -.034, 0), (.036, -.016, 0), (.030, -.008, 0)], .0062, hk, 8, 3, radii=[.9, 1, 1.15, 1.2, 1.1, .9, .5]), torus(.0095, .0042, (0, .011, 0), hk, 'z', 12, 6), tube([(0, .012, .004), (0, .030, .004), (s * .004, .050, -.004), (s * .012, .070, -.014)], .0092, st[0], 6, 2), cyl(.0125, .016, (0, .036, .002), web, 'y', 10, .002)]; moved(l, (s * .040 - .016, -.086, .074), (6, 0, s * 14))
    finish('towrope', tris=1550, tex=304, nor=184, cage=.005, ao=.75, q=72)


@thing
def ducttape():
    si = surface('tape', '#a9aeb0', tex='rough_linen', size=.05, own=0, contrast=.5, rough=.38, metal=.35, bump=.35, wear=0, dirt=.35, scratch=.2); sd = surface('side', '#8b8c8a', rough=.6, metal=.1, wear=0, dirt=.55, scratch=0, bump=.1); core = card(color='#a57c4c', dirt=.4)
    lathe([(.0365, -.0238), (.0590, -.0242), (.0608, -.0236)], (0, 0, 0), sd, seg=32); lathe([(.0608, -.0236), (.0614, -.0220), (.0610, 0), (.0614, .0220), (.0608, .0236)], (0, 0, 0), si, seg=32); lathe([(.0608, .0236), (.0590, .0242), (.0365, .0238)], (0, 0, 0), sd, seg=32); lathe([(.0365, .0235), (.0365, .0250), (.0320, .0250), (.0315, .0240), (.0315, -.0240), (.0320, -.0250), (.0365, -.0250), (.0365, -.0235)], (0, 0, 0), core, seg=28)
    t = boxy((.052, .0010, .0462), (0, 0, 0), si, r=.0003, cut=7); warp(t, lambda v: (lambda k: Vector(((.0617 + .012 * k * k - v.y) * sin(.2 + v.x / .061), -(.0617 + .012 * k * k - v.y) * cos(.2 + v.x / .061), v.z + .0025 * k * k)))(max(0, (v.x + .008) / .034)))
    with detail():
        for z in (-.0241, .0241): [torus(r, .00022, (0, 0, z), core if i == 5 else sd, 'z', 40, 4) for i, r in enumerate((.0395, .0425, .045, .0475, .050, .0535, .0565))]
    finish('ducttape', tris=750, tex=256)


@thing
def rag():
    def checks(n, c, r, me, m):
        u = n.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], u.outputs[0]); f = lambda v, k: n.step(n.math('PINGPONG', n.mul(v, k), 1.), .46, .54); g = n.math('MULTIPLY', n.add(f(s.outputs[0], 14.), f(s.outputs[1], 12.)), .5); return n.mix(1., c, n.mix(g, lin('#ded3bd'), lin('#a5392e')), 'MULTIPLY'), r, me
    m = cloth(color='#f4f0e6', tex='rough_linen', size=.1, own=0, contrast=.5, dirt=.25, wear=0, coat=checks)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=54, y_subdivisions=48, size=1); o = bpy.context.active_object; o.data.uv_layers[0].name = 'UVMap'; put(o, m); from mathutils import noise as nz; solids = []
    for v in o.data.vertices: x, y = v.co.x, v.co.y; v.co = Vector((x * .255 + .016 * nz.noise((x * 3, y * 3, 5)), y * .225 + .016 * nz.noise((x * 3, y * 3, 9)), .060 + .075 * nz.noise((x * 3.1, y * 2.7, 1.4)) + .022 * nz.noise((x * 6, y * 5, 3))))
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); solids.append(bpy.context.active_object)
    for s in solids: s.modifiers.new('c', 'COLLISION'); s.collision.thickness_outer = .002; s.collision.cloth_friction = 12
    k = o.modifiers.new('k', 'CLOTH'); k.settings.quality = 8; k.settings.mass = .12; k.settings.tension_stiffness = 12; k.settings.bending_stiffness = 6.; k.settings.shrink_min = -.0; k.collision_settings.use_self_collision = True; k.collision_settings.self_distance_min = .002; k.collision_settings.distance_min = .002; k.point_cache.frame_end = 55; sc = bpy.context.scene; sc.frame_end = 55
    for i in range(1, 13): sc.frame_set(i)
    sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = .5; sm.iterations = 3; apply(o); [bpy.data.objects.remove(s) for s in solids]; P = np.array([v.co for v in o.data.vertices]); z = P.max(0) - P.min(0); print('   rag', z); seated(o, (0, 0, .009), (.215 / z[0], .185 / z[1], min(1.3, .060 / z[2]))); solid(o, .0016, 0)
    for p in o.data.polygons: p.use_smooth = True
    finish('rag', tris=760, tex=208, cage=.003, cull=False, q=74)


def carton():
    a = scan('cardboard_box_01', rot=(0, 0, 90)); seated(a, G(0, .004, 0), (.903, .945, 1.)); graft(a, lambda n, p, c, r, me, t: (shade(n, c, .82, .95), r, me, t)); return a


def sticker(a):
    """NOT YOURS"""
    pa, red = paper(color='#d9cfb4', dirt=.4), paper(color='#8f2f22', dirt=0)
    with detail():
        for w, h, m, d in ((.190, .115, red, .0006), (.183, .108, pa, .0022)): onto(a, boxy((w, .0002, h), (.085, 0, .055), m, r=0, cut=20), d)
        for s, k, z, m in (('NOT YOURS', .029, .071, red), ('DEPOT  0', .017, .045, red), ('keep dry   keep out', .010, .024, paper(color='#3a322a', dirt=0))): onto(a, text(s, k, (.085, 0, z), m, depth=0, bold=.0005), .0034)


@thing
def cardbox():
    a = carton(); sticker(a); finish('cardbox', tris=1000, tex=384, uv='new', cage=.006)


@thing
def cardboxOpen():
    a = carton(); sticker(a); bm = bmesh.new(); bm.from_mesh(a.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, .138), plane_no=(0, 0, 1), clear_outer=True); bm.to_mesh(a.data); bm.free(); without(a, face=lambda c, n: abs(c.x) < .206 and abs(c.y) < .158 and c.z > -.05); apply(solid(a, .005)); inside = card(color='#a8834f', dirt=.5)
    for x, y, r, w, d in ((0, -.176, (24, 0, 1), .440, .165), (0, .176, (-38, 0, -2), .440, .165), (-.226, 0, (0, -14, 1), .165, .335), (.226, 0, (0, 30, -2), .165, .335)):
        out = Vector((x, y, 0)).normalized(); o = boxy((w, d, .0045), out * .080, inside, r=.0010, cut=5); warp(o, lambda v: Vector((v.x, v.y, v.z - .35 * (max(0, v.dot(out) - .02)) ** 2 + .003 * sin(v.x * 21 + v.y * 17)))); moved([o], (x, y, .136), r)
        with detail(): b = boxy((.004 if w < d else w * .98, .004 if d < w else d * .98, .0010), out * .012 + Vector((0, 0, .0024)), card(color='#6d5230'), r=0); moved([b], (x, y, .136), r)
    finish('cardboxOpen', tris=1200, tex=384, uv='new', cage=.006)


@thing
def plank():
    w = timber(color='#e6c594', size=.5, own=0, contrast=.6, grain='x', wear=.5, worn='#b39a74', dirt=.5, bump=.7); a = boxy((1.1, .148, .030), (0, 0, 0), w, r=.0022, cut=6)
    for x, y, l, h in ((.55, .022, .16, .0045), (-.55, -.030, .11, .0035), (.55, -.048, .06, .003)): s = 1 if x > 0 else -1; cut(a, slab([(x + s * .01, y - h), (x + s * .01, y + h), (x - s * l, y + h * .4)][::s], .08, (0, 0, 0), w, 'z', 0))
    warp(a, lambda v: Vector((v.x, v.y + .0016 * sin(v.x * 13), v.z + .003 * sin(v.x * 3.1 + .6) + .0012 * sin(v.y * 40))))
    ir = darksteel(rust=.4, rough=.8, wear=0)
    for x in (-.5, .5):
        for y in (-.04, .04): z = .015 + .003 * sin(x * 3.1 + .6) + .0012 * sin(y * 40); cyl(.0062, .0030, (x, y, z + .0008), ir, 'z', 8, .0008, rot=(4, -5, 0))
    with detail():
        k = timber(color='#6a4a30', grain='x', wear=0)
        for x, y, r in ((-.21, .031, .010), (.13, -.036, .007), (.33, .045, .008)): cyl(r, .0008, (x, y, .0152 + .003 * sin(x * 3.1 + .6)), k, 'z', 20, 0)
    finish('plank', tris=420, tex=384)


run()
