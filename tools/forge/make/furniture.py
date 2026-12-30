import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# Furniture and chests. The game's axes: front +z (Blender -y). Chests keep their inside: cull=False, a shut lid would hide it


# ------------------------------------------------------------------ what several of them need
def tub(size, at, wall, out, inn, open='z', r=.01, seg=2, ri=.004):
    """a box with a real inside. open 'z': no top, '-y': no front"""
    a = boxy(size, at, out, r=r, seg=seg); w = wall if isinstance(wall, tuple) else (wall,) * 3; s = [size[i] - 2 * w[i] for i in range(3)]; c = list(at); i = 2 if open == 'z' else 1; k = 1 if open == 'z' else -1; s[i] += w[i] + .02; c[i] += k * (w[i] + .02) / 2
    return cut(a, boxy(s, c, inn, r=ri, seg=1))


def stretch(o, k, move=(0, 0, 0)):
    for v in apply(o).data.vertices: v.co = Vector(a * b + c for a, b, c in zip(v.co, k, move))
    return o


def drop(o, f):
    """takes faces out: f(middle, normal)"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[p for p in bm.faces if f(p.calc_center_median(), p.normal)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o


def rehue(o, hue, near, to, sat=1., val=1.):
    """whatever has this hue in a scan (0..1) gets another one"""
    for m in o.data.materials:
        t = m.node_tree; n = N(t); R = t.nodes['F_color']; C = R.inputs[0].links[0].from_socket; q = n.new('ShaderNodeSeparateColor', mode='HSV'); n.put(q.inputs[0], C); f = n.math('ABSOLUTE', n.sub(q.outputs[0], hue)); k = n.mul(n.step(f, near, near * 1.5, 1., 0.), n.step(q.outputs[1], .12, .25))
        h = n.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = .5 + to - hue; h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; n.put(h.inputs['Color'], C); t.links.new(n.mix(k, C, h.outputs[0]), R.inputs[0])
    return o


def pull(p, w, at, mat, rad=.004):
    """a bent bar handle, w wide, standing out to the front"""
    x, y, z = at; return tube([(x - w / 2, y, z), (x - w / 2 + .004, y - p * .8, z), (x - w / 2 + .02, y - p, z), (x + w / 2 - .02, y - p, z), (x + w / 2 - .004, y - p * .8, z), (x + w / 2, y, z)], rad, mat, 8, 3)


def bend(pts, r, closed=False, n=3):
    """straight pieces with round corners, for tube(..., smooth=False)"""
    P = [Vector(p) for p in pts]; o = []
    for i, p in enumerate(P):
        if not closed and i in (0, len(P) - 1): o.append(p); continue
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p; k = min(r, a.length * .48, b.length * .48); a, b = p + a.normalized() * k, p + b.normalized() * k; o += [a.lerp(p, u).lerp(p.lerp(b, u), u) for u in (j / n for j in range(n + 1))]
    return o


INK = lambda c='#221a16': paint(color=c, wear=0, dirt=0, rust=0, scratch=0, blotch=0, rough=.8, metal=0.)       # for print: thin things are all edge and would be worn away


def painted_out(o, boxes):
    """covers print in the picture of a scan. boxes: (u0, v0, u1, v1, colour), v from the top"""
    for m in o.data.materials:
        t = m.node_tree; n = N(t); u = n.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], u.outputs[0]); R = t.nodes['F_color']; C = R.inputs[0].links[0].from_socket
        for a, b, c, d, col in boxes: k = n.mul(n.mul(n.math('GREATER_THAN', s.outputs[0], a), n.math('LESS_THAN', s.outputs[0], c)), n.mul(n.math('GREATER_THAN', s.outputs[1], 1 - d), n.math('LESS_THAN', s.outputs[1], 1 - b))); C = n.mix(k, C, lin(col))
        t.links.new(C, R.inputs[0])
    return o


# ------------------------------------------------------------------ chests
@thing
def crate():
    random.seed(4); W = [timber('w%d' % i, grain='x', color=c, tex='rough_wood', own=.3, contrast=.8, wear=.3, dirt=.45, worn='#d2ad78') for i, c in enumerate(('#b98a56', '#c79a66', '#a88152'))]; E = [timber('e%d' % i, grain='y', color=c, tex='rough_wood', own=.3, contrast=.8, wear=.3, dirt=.45, worn='#d2ad78') for i, c in enumerate(('#b98a56', '#c79a66'))]; U = timber('up', grain='z', color='#8d6840', tex='rough_wood', own=.3, contrast=.8, wear=.45, dirt=.5, worn='#c79f6b')
    nail = darksteel(rust=.5); ink = INK(); j = lambda k: random.uniform(-k, k)
    for i in range(4): boxy((.668 + j(.004), .117, .018), (0, -.183 + i * .122, -.236), W[i % 3], (0, 0, j(.3)), .002, 1)
    for s in (-1, 1):
        for i in range(3): z = -.163 + i * .151; boxy((.70 + j(.006), .019, .143), (j(.002), s * (.2405 + j(.001)), z), W[(i + (s > 0)) % 3], (0, j(.35), 0), .0025, 1); boxy((.019, .458, .143), (s * (.3385 + j(.001)), 0, z), E[i % 2], (j(.4), 0, 0), .0025, 1)
        for x in (-1, 1): boxy((.062, .022, .474), (x * .312, s * .261, -.010), U, (0, j(.4), 0), .003, 1); boxy((.030, .030, .455), (x * .312, s * .215, -.005), U, r=.002, seg=1)
        boxy((.022, .30, .038), (s * .359, 0, .055), E[0], r=.006, seg=2)
        with detail():
            for x in (-1, 1):
                for i in range(3):
                    for d in (-.035, .035): ball(.0042, (x * .312 + j(.012), s * .2722, -.163 + i * .151 + d), nail, (1, .4, 1), 8, 5)
            for y in (-.12, .12): ball(.005, (s * .3702, y, .055), nail, (.4, 1, 1), 8, 5)
    with detail():
        text('THIS SIDE', .078, (0, -.2502, .137), ink, depth=.002, bold=.0022); text('UP-ISH', .115, (0, -.2502, -.014), ink, depth=.002, bold=.0035); text('handle somehow', .044, (0, -.2502, -.163), ink, depth=.002, bold=.0012)
        for x in (-.215, .215): slab([(-.020, -.05), (.020, -.05), (.020, .005), (.040, .005), (0, .05), (-.040, .005), (-.020, .005)], .0028, (x, -.2502, -.035), ink, r=0)
    with part('lid', 'lid', hinge=G(0, .235, -.25)):
        for i in range(4): boxy((.718 + j(.006), .126, .019), (j(.002), .195 - i * .131, .2475 + j(.0008)), W[(i * 2) % 3], (0, 0, j(.35)), .003, 1)
        for x in (-1, 1): boxy((.072, .515, .019), (x * .25, .003, .265), E[1], (0, 0, j(.5)), .003, 1)
        with detail():
            for x in (-1, 1):
                for i in range(4):
                    for d in (-.03, .03): ball(.0044, (x * .25 + j(.014), .195 - i * .131 + d, .2748), nail, (1, 1, .4), 8, 5)
    finish('crate', tris=1750, tex=416, q=72, cull=False, ao=.7)


@thing
def toolchest():
    c = scan('metal_tool_chest', keep='_chest$|handle|lock', drop='hinge', at=None); L = scan('metal_tool_chest', keep='_lid$', drop='hinge', at=None); tray = paint(color='#45423f', wear=0, dirt=.4, rust=.1, rough=.7)
    # the lid of the scan stands open: turned shut round its own hinge. The tray in the chest goes, the inside is as deep as the game's
    f = lambda v: Vector(((v.x + .027), (v.y - .129) * 1.09 + .17, v.z * .94 - .180)); drop(c, lambda p, n: abs(p.x + .027) < .322 and -.150 < p.y < .122 and .02 < p.z < .3405); warp(c, f)
    boxy((.632, .294, .004), (0, .012, -.163), tray, r=0)
    for x in (-1, 1): boxy((.003, .294, .300), (x * .316, .012, -.013), tray, r=0)
    for y in (-.135, .159): boxy((.632, .003, .300), (0, y, -.013), tray, r=0)
    with part('lid', 'lid', hinge=G(0, .145, -.17)): L['part'] = 'lid'; warp(L, lambda v: Vector((v.x + .027, -(v.z - .345) * 1.09 + .17, (v.y - .129) * .86 + .1455)))
    finish('toolchest', tris=1900, tex=416, q=72, cull=False, ao=.7)


def case(name, nr, col):
    pre = 'vintage_suitcase_0%d_' % nr; xm = .4575 * (1 if nr == 1 else -1); sz = .61 / .694
    def go(z0, k): return lambda v: Vector((-(v.x - xm) * sz, -(v.z * .772 - .21), (-v.y - .0065) * k + .006))
    A = scan('vintage_suitcase', keep=pre + '(bottom|clasp)', at=None); warp(A, go(0, .757)); H = scan('vintage_suitcase', keep=pre + 'handle', at=None)
    warp(H, lambda v: Vector((v.x, .018 - (v.z - .546), .548 + (v.y - .014) * 1.0))); warp(H, lambda v: go(0, .757)(v) + Vector((0, 0, -.030)))      # the grip stands out to the front
    with part('lid', 'lid', hinge=G(0, .006, -.21)): B = scan('vintage_suitcase', keep=pre + 'top', at=None, part='lid'); warp(B, go(0, .70))
    [rehue(o, .22, .075, *col) for o in (A, H, B)]; finish(name, tris=1500, tex=384, q=72, cull=False, ao=.55)


@thing
def suitcase(): case('suitcase', 2, (.088, 1.15, 2.7))


@thing
def suitcase_green(): case('suitcase_green', 1, (.24, .85, 1.7))


@thing
def strongbox():
    g = paint(color='#3c4a43', rough=.5, wear=.45, dirt=.5, rust=.22, metal=.2, worn='#8d8b86', bump=.4, tex='concrete_wall_003', size=.10, contrast=.3); inn = paint('in', color='#6f6a5c', rough=.7, wear=.15, dirt=.5, rust=.15); br = brass(dirt=.4); st = steel(rust=.1); gold = paint('gold', color='#b8923f', wear=.35, worn='#55604f', metal=.4, dirt=.25)
    tub((.42, .402, .42), (0, 0, 0), (.032, .032, .032), g, inn, '-y', .014, 3, .006)
    for x in (-1, 1):
        for y in (-1, 1): lathe([(.0, -.012), (.022, -.012), (.024, -.006), (.018, .010), (.018, .02), (0, .02)], (x * .165, y * .15, -.219), darksteel(rust=.3), 'z', 12)
    with detail():
        for s in (-1, 1): slab([(-.16, -.165), (.16, -.165), (.16, .165), (-.16, .165)], .0016, (s * .2102, 0, 0), gold, 'x', 0, holes=[[(-.157, -.162), (.157, -.162), (.157, .162), (-.157, .162)]])
        for z in (-.12, .12): cyl(.011, .005, (.186, -.185, z), st, 'x', 12, 0)
    with part('lid', 'lid', hinge=G(-.205, 0, .2)):
        boxy((.412, .034, .412), (0, -.2115, 0), g, r=.007, seg=2); boxy((.332, .012, .332), (0, -.2325, 0), g, r=.005, seg=2); boxy((.340, .016, .340), (0, -.187, 0), inn, r=.004, seg=1)       # the step that goes into the frame
        for z in (-.13, .13): cyl(.0125, .080, (-.204, -.222, z), st, 'z', 12, .002); cyl(.008, .100, (-.204, -.222, z), br, 'z', 8, .002)
        # the wheel, the dial
        c = (.065, -.262, -.035); cyl(.020, .034, (c[0], -.250, c[2]), br, 'y', 16, .003); torus(.046, .0068, c, br, 'y', 24, 7); ball(.013, (c[0], -.268, c[2]), br, (1, .7, 1), 12, 7)
        for i in range(3): a = i / 3 * TAU + .5; cyl(.0055, .044, (c[0] + .025 * cos(a), c[1], c[2] + .025 * sin(a)), br, rot=(0, 90 - math.degrees(a), 0), seg=8, r=0)
        d = (.098, -.2385, .095); lathe([(.036, 0), (.036, .006), (.030, .012), (.016, .013), (.014, .024), (0, .024)], (d[0], -.238, d[2]), darksteel(wear=.3), 'y', 24, rot=(90, 0, 0))
        for i in range(3): cyl(.008, .024, (.198, -.199, -.12 + i * .12), st, 'x', 10, .001)
        plate = boxy((.196, .003, .098), (-.050, -.2395, .105), br, r=.001, seg=1)
        with detail():
            text('NOT A SAFE', .030, (-.050, -.2412, .116), INK(), depth=.0012, bold=.0008); text('go away', .030, (-.050, -.2412, .082), INK(), depth=.0012, bold=.0004)
            slab([(-.156, -.156), (.156, -.156), (.156, .156), (-.156, .156)], .0016, (0, -.2386, 0), gold, 'y', 0, holes=[[(-.1525, -.1525), (.1525, -.1525), (.1525, .1525), (-.1525, .1525)]])
            for i in range(20): a = i / 20 * TAU; boxy((.0012, .0014, .006 if i % 5 else .010), (d[0] + .032 * cos(a), -.2480, d[2] + .032 * sin(a)), paper(wear=0), (0, 90 - math.degrees(a), 0), 0)
            for x in (-.142, .042):
                for z in (.066, .144): ball(.003, (x, -.241, z), br, (1, .5, 1), 8, 5)
    finish('strongbox', tris=1800, tex=416, q=72, cull=False, ao=.7)


@thing
def locker():
    p = dict(color='#4d6d74', rough=.55, wear=.3, dirt=.6, rust=.52, worn='#8a8478', blotch=.22); c = paint(**p); inn = paint('in', **{**p, 'color': '#43616a', 'rust': .3, 'wear': 0}); dk = paint('slot', color='#141a1c', wear=0, dirt=0); st = steel(rust=.12)
    tub((.50, .435, 1.70), (0, .0025, 0), (.010, .010, .012), c, inn, '-y', .004, 1, .002)
    for x in (-1, 1): boxy((.024, .003, 1.68), (x * .230, -.2145, 0), c, r=0)
    for z in (-1, 1): boxy((.45, .003, .030), (0, -.2145, z * .827), c, r=0)
    boxy((.476, .400, .012), (0, .008, .50), inn, r=.002, seg=1); tube([(-.235, .02, .44), (.235, .02, .44)], .009, st, 8, 1, smooth=False)
    for x in (-.12, .12): tube([(x, .205, .40), (x, .175, .395), (x, .160, .375), (x, .150, .385), (x, .150, .40)], .004, st, 6, 2)
    for x in (-1, 1):
        for y in (-1, 1): boxy((.045, .045, .085), (x * .218, y * .186, -.888), darksteel(rust=.4), r=.003, seg=1, taper=1.)
    with part('lid', 'lid', hinge=G(-.24, 0, .22)):
        d = boxy((.474, .018, 1.655), (0, -.2305, 0), c, r=.005, seg=2, cut=7)
        def dent(v): k = math.exp(-((v.x - .09) ** 2 / .004 + (v.z + .33) ** 2 / .016)) * .013 + math.exp(-((v.x + .12) ** 2 / .003 + (v.z + .12) ** 2 / .006)) * .006; v.y += k; return v
        warp(d, dent)
        for z0 in (.545, -.735):
            for i in range(6):
                z = z0 + i * .036; boxy((.27, .012, .015), (0, -.2405, z + .006), c, (28, 0, 0), .003, 1)
                with detail(): boxy((.262, .002, .007), (0, -.2402, z - .0055), dk, r=0)
        for z in (-.6, 0, .6): cyl(.007, .07, (-.240, -.238, z), c, 'z', 8, .001)
        boxy((.052, .005, .165), (.185, -.2415, .02), st, r=.002, seg=1); pull_ = tube([(.185, -.243, .075), (.185, -.262, .065), (.185, -.264, .02), (.185, -.262, -.025), (.185, -.243, -.035)], .0058, st, 8, 3)
        cyl(.011, .010, (.185, -.246, -.050), brass(), 'y', 12, .001); boxy((.092, .004, .036), (0, -.2412, .40), st, r=.001, seg=1)
        with detail(): text('14', .034, (0, -.2434, .3995), INK(), depth=.001, bold=.001); text('NO', .085, (-.02, -.2405, .330), INK('#d9d2b8'), rot=(90, 2, 0), depth=.0011, bold=.002); text('OWNER', .085, (-.02, -.2405, .240), INK('#d9d2b8'), rot=(90, 2, 0), depth=.0011, bold=.002)
    finish('locker', tris=1700, tex=416, q=72, cull=False, ao=.7)


@thing
def fridge():
    en = dict(color='#d6d1ba', rough=.3, wear=.25, dirt=.4, rust=.26, worn='#8f8b84', bump=.06, blotch=.12, scratch=.2); e = paint(**en); inn = plastic('in', color='#dfe2dc', rough=.35, wear=0, dirt=.3, scratch=.1); ch = chrome(rust=.06); ft = plastic('foot', color='#2a2a2a'); gas = rubber(color='#3a3835', wear=0)
    tub((.62, .57, 1.42), (0, .015, 0), (.045, .045, .05), e, inn, '-y', .042, 2, .012); boxy((.52, .03, .055), (0, -.225, -.728), darksteel(rust=.3), r=.004, seg=1)
    for x in (-1, 1): cyl(.022, .045, (x * .24, .2, -.728), ft, 'z', 10, .002)
    boxy((.46, .34, .145), (0, .05, .575), castalu(tex=None, dirt=.3, wear=.1), r=.012, seg=1); boxy((.44, .012, .125), (0, -.126, .575), inn, r=.006, seg=1); boxy((.09, .012, .014), (0, -.136, .545), ch, r=.004, seg=1)
    for z in (-.25, .12):
        for y in (-.17, .235): cyl(.005, .53, (0, y, z), ch, 'x', 5, 0)
        for i in range(9): cyl(.0028, .405, (-.23 + i * .0575, .032, z + .004), ch, 'y', 4, 0)
    boxy((.52, .30, .012), (0, .06, -.50), inn, r=.004, seg=1); boxy((.50, .016, .15), (0, -.09, -.575), plastic('bin', color='#a9c4bd', wear=0), r=.006, seg=1)
    with part('lid', 'lid', hinge=G(-.31, 0, .28)):
        d = boxy((.62, .058, 1.40), (0, -.302, 0), e, r=.026, seg=2, cut=3); warp(d, lambda v: Vector((v.x, v.y - (.014 * max(0, 1 - (v.x / .31) ** 2) * max(0, 1 - (v.z / .70) ** 4) if v.y < -.31 else 0), v.z)))
        boxy((.545, .012, 1.30), (0, -.270, 0), gas, r=.004, seg=1); boxy((.50, .02, 1.25), (0, -.262, 0), inn, r=.008, seg=1)
        for z in (-.42, -.05, .28): boxy((.46, .055, .012), (0, -.228, z), inn, r=.004, seg=1); boxy((.46, .008, .055), (0, -.203, z + .028), inn, r=.003, seg=1)
        for z in (-.60, .60): boxy((.045, .03, .075), (-.292, -.300, z), ch, r=.008, seg=1)
        boxy((.565, .010, .014), (0, -.3405, .300), ch, r=.004, seg=1)
        # the latch: a plate and a lever one pulls
        boxy((.058, .014, .20), (.238, -.334, .075), ch, r=.006, seg=1); tube([(.238, -.335, .15), (.238, -.358, .14), (.236, -.362, .05), (.234, -.358, -.05), (.234, -.352, -.075)], .0105, ch, 8, 4, radii=[1.1, 1.1, 1., .9, .7]); cyl(.017, .022, (.238, -.342, .145), ch, 'y', 14, .003)
        boxy((.150, .0016, .155), (.055, -.3452, .01), paper(color='#ece2b8', wear=0), (0, -7, 0), 0, cut=0); boxy((.125, .0016, .092), (-.12, -.3440, -.12), paper(color='#e9e4d6', wear=0), (0, 6, 0), 0)
        for x, z, c in ((.062, .075, '#c03a2a'), (-.115, -.085, '#2f6fb4')): ball(.013, (x, -.3472, z), plastic(color=c, wear=.1), (1, .55, 1), 10, 6)
        with detail():
            text('COLDISH', .066, (-.10, -.3405, .47), INK('#8c2a22'), depth=.003, bold=.0022)
            for i, s in enumerate(('eat me', 'first')): text(s, .054, (.057 - i * .006, -.3465, .020 - i * .050), INK('#23305e'), rot=(90, -7, 0), depth=.001, bold=.0014)
            boxy((.108, .002, .048), (-.1185, -.3452, -.1015), INK('#7fb0c8'), (0, 6, 0), 0); boxy((.108, .002, .030), (-.1225, -.3452, -.1405), INK('#c98f4c'), (0, 6, 0), 0); cyl(.010, .002, (-.092, -.3460, -.100), INK('#f2d25a'), 'y', 14, 0); boxy((.026, .002, .012), (-.140, -.3460, -.130), INK('#a8322a'), (0, 6, 0), 0)
    finish('fridge', tris=2300, tex=448, q=72, cull=False, ao=.7, cage=.004)


@thing
def coolbox():
    bl = paint(color='#2f74a4', rough=.42, wear=.35, dirt=.4, rust=.2, worn='#a9a7a0'); wh = plastic('white', color='#dedace', rough=.45, wear=.15, worn='#f2eee4', dirt=.4, scratch=.3); inn = plastic('in', color='#dfe2dc', rough=.4, wear=0, dirt=.3); st = chrome(rust=.12); red = INK('#efe9d8')
    tub((.565, .352, .325), (0, .0, -.0035), (.032, .032, .035), bl, inn, 'z', .030, 3, .02); boxy((.572, .359, .030), (0, 0, -.160), wh, r=.012, seg=2); cut(boxy((.570, .357, .012), (0, 0, .152), wh, r=.005, seg=1), boxy((.503, .290, .05), (0, -.0035, .152), inn, r=0))
    for s in (-1, 1):
        boxy((.010, .150, .050), (s * .286, 0, .070), st, r=.003, seg=1); tube([(s * .288, -.060, .078), (s * .299, -.062, .070), (s * .301, -.05, .030), (s * .301, .05, .030), (s * .299, .062, .070), (s * .288, .060, .078)], .0055, st, 8, 3)
        [boxy((.05, .05, .012), (s * .22, y * .12, -.179), rubber(), r=.003, seg=1) for y in (-1, 1)]
    cyl(.016, .014, (.21, -.183, -.115), wh, 'y', 12, .002); cyl(.011, .012, (.21, -.192, -.115), st, 'y', 8, .001); boxy((.050, .008, .055), (0, -.178, .115), st, r=.003, seg=1)
    with detail():
        text('BRRR BOX', .078, (0, -.1762, .032), red, depth=.0014, bold=.0028); text('was cold once', .050, (-.03, -.1762, -.048), red, depth=.0014, bold=.0016); boxy((.40, .0022, .006), (0, -.1762, -.012), red, r=0)
    with part('lid', 'lid', hinge=G(0, .165, -.175)):
        L = boxy((.580, .370, .058), (0, 0, .194), wh, r=.020, seg=3); boxy((.505, .295, .020), (0, .001, .159), inn, r=.008, seg=1)
        boxy((.46, .25, .006), (0, 0, .2245), wh, r=.0055, seg=2); boxy((.044, .010, .075), (0, -.190, .165), st, r=.004, seg=2); boxy((.052, .014, .014), (0, -.194, .134), st, r=.004, seg=1)
        with detail():
            for x in (-.16, -.08, 0, .08, .16): boxy((.006, .20, .0024), (x, 0, .2275), wh, r=.001)
    finish('coolbox', tris=1500, tex=384, q=72, cull=False, ao=.7)


# ------------------------------------------------------------------ to sit on, to look at
@thing
def tv():
    a = scan('Television_01', at=None, bright=1.25)
    painted_out(a, [(.368, .690, .468, .722, '#a9a7a0'), (.497, .725, .530, .830, '#2a2826')]); f = lambda v: Vector((v.x * .8667, (v.y - .023) * .80 - .009, v.z * .875 - .200))
    warp(a, f)
    st = chrome(rust=.1); ball(.03, (0, .05, .203), bakelite(), (1.5, 1, .75), 14, 8)
    for s in (-1, 1): tube([(s * .02, .05, .215), (s * .09, .05, .325)], .0042, st, 6, 1, smooth=False); tube([(s * .09, .05, .325), (s * .158, .05, .434)], .0030, st, 5, 1, smooth=False); ball(.0062, (s * .160, .05, .4365), st, seg=6, rings=4)
    finish('tv', tris=1300, tex=416, q=72, uv='new')


@thing
def stool():
    a = scan('painted_wooden_stool', at=(0, 0, 0)); stretch(a, (.94, .90, .838), (0, 0, .0015)); finish('stool', tris=700, tex=320, q=72)


@thing
def stool_round():
    a = scan('wooden_stool_01', at=(0, 0, 0)); stretch(a, (.845, .815, 1.11), (0, 0, .0015)); finish('stool_round', tris=1300, tex=320, q=72)


@thing
def stool_red():
    vi = leather('vinyl', color='#a32a22', own=.05, size=.10, rough=.38, bump=.25, wear=.2, worn='#d0a08c', dirt=.35); ch = chrome(rust=.16, dirt=.4); tape = plastic('tape', color='#8f9293', rough=.5, wear=0)
    lathe([(0, .240), (.05, .2425), (.10, .2430), (.140, .238), (.158, .226), (.163, .212), (.158, .200), (.152, .196)], (0, 0, 0), vi, 'z', 32, 60); torus(.1595, .0045, (0, 0, .226), vi, 'z', 32, 6)
    lathe([(.150, .204), (.1625, .202), (.1645, .197), (.1625, .192), (.1645, .187), (.1625, .182), (.1625, .176), (.150, .174), (0, .174)], (0, 0, 0), ch, 'z', 32)
    for i in range(4): a = PI / 4 + i * PI / 2; c, s = cos(a), sin(a); tube([(c * .11, s * .11, .178), (c * .135, s * .135, .10), (c * .172, s * .172, -.2)], .0115, ch, 8, 3); cyl(.0155, .030, (c * .1735, s * .1735, -.2265), rubber(), 'z', 10, .003)
    torus(.151, .0075, (0, 0, -.055), ch, 'z', 32, 6)
    with detail(): boxy((.11, .036, .003), (.045, -.045, .2425), tape, (0, 0, 28), 0); cyl(.010, .003, (0, 0, .2425), vi, 'z', 14, .001)
    finish('stool_red', tris=1300, tex=320, q=72)


@thing
def cafetable():
    al = steel(color='#b4b4ae', rust=.06, dirt=.5); ir = castiron(color='#3b4440', rust=.25, metal=.2, wear=.4); red, cream = lin('#93190f'), lin('#d9c9a2')
    def checks(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); f = lambda v: n.math('FLOOR', n.add(n.mul(v, 15.4), 40.)); odd = n.math('MODULO', n.add(f(s.outputs[0]), f(s.outputs[1])), 2.); q = n.mix(1., n.mix(odd, red, cream), n.mix(.5, 1., c), 'MULTIPLY')
        d = n.math('ABSOLUTE', n.sub(n.math('SQRT', n.add(n.math('POWER', n.sub(s.outputs[0], .11), 2.), n.math('POWER', n.add(s.outputs[1], .09), 2.))), .040)); return n.mix(n.mul(n.step(d, .0015, .004, 1., 0.), .5), q, lin('#3d2414')), r, m      # a ring left by a cup
    top = plastic('top', color='#e8e8e8', rough=.3, wear=.12, worn='#7d6a50', dirt=.3, scratch=.35, coat=checks); wd = timber(color='#6d4a2c')
    lathe([(0, .3285), (.325, .3285), (.330, .327), (.330, .318)], (0, 0, 0), top, 'z', 40); lathe([(.326, .3275), (.334, .3285), (.338, .325), (.3365, .320), (.3385, .315), (.3365, .310), (.3385, .305), (.3365, .300), (.337, .296), (.330, .292), (.324, .294)], (0, 0, 0), al, 'z', 40); lathe([(.327, .296), (.05, .294), (0, .294)], (0, 0, 0), wd, 'z', 24)
    for a in (45, 135): boxy((.42, .040, .012), (0, 0, .287), ir, (0, 0, a), .003, 1)
    lathe([(0, .285), (.062, .285), (.062, .277), (.040, .268), (.030, .245), (.027, .20), (.027, .02), (.034, .010), (.036, 0), (.034, -.010), (.028, -.02), (.028, -.15), (.034, -.17), (.044, -.185), (.048, -.21), (.044, -.245), (.030, -.255), (0, -.255)], (0, 0, 0), ir, 'z', 18)
    f = tube([(.030, 0, -.205), (.085, 0, -.222), (.145, 0, -.268), (.198, 0, -.298)], .0155, ir, 8, 4, radii=[1.25, 1.1, .95, .8]); ring(f, 4); g = cyl(.021, .020, (.200, 0, -.307), ir, 'z', 12, .004); ring(g, 4)
    finish('cafetable', tris=1800, tex=384, q=72)


@thing
def parasol():
    C = [cloth('c0', color='#a8281a', own=.05, wear=0, dirt=.35, dust=.15, size=.10), cloth('c1', color='#e4d6b6', own=.05, wear=0, dirt=.4, dust=.1, size=.10)]; w = timber(color='#8a5c36', grain='z', wear=.35); br = brass(dirt=.4); st = darksteel(rust=.3, wear=.1); n, na, nr = 8, 4, 5
    def at(i, j, k, up=0.):
        a = (i + j / na) / n * TAU; h = j / na; sag = 4 * h * (1 - h); t = k / nr; R = .895 * t * (1 - (1 - cos(PI / n)) * 1.0 * sag) ; return Vector((R * cos(a), R * sin(a), .975 - .335 * t ** 1.12 - .030 * sag * t + up))
    for s in (1, 0):                                                                     # outside, and the inside 2 mm below
        for i in range(n):
            bm = bmesh.new(); g = [[bm.verts.new(at(i, j, k, 0 if s else -.0025)) for j in range(na + 1)] for k in range(1, nr + 1)]; e = g[-1]; g.append([bm.verts.new(v.co + Vector((v.co.x * .012, v.co.y * .012, -.050 - .022 * abs(sin(j / na * TAU))))) for j, v in enumerate(e)])
            tip = bm.verts.new((0, 0, .985 if s else .9775)); F = [bm.faces.new((tip, g[0][j], g[0][j + 1])) for j in range(na)] + [bm.faces.new((g[k][j], g[k + 1][j], g[k + 1][j + 1], g[k][j + 1])) for k in range(nr) for j in range(na)]
            bm.normal_update()
            if not s: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o = put(bpy.data.objects.new('p', me), C[i % 2])
            for p in me.polygons: p.use_smooth = True
    for i in range(n): a = i / n * TAU; c, d = cos(a), sin(a); tube([(c * .03, d * .03, .945), (c * .46, d * .46, .795), (c * .885, d * .885, .634)], .0045, w, 4, 1, smooth=False); tube([(c * .034, d * .034, .560), (c * .46, d * .46, .790)], .0045, w, 4, 1, smooth=False)
    lathe([(.0, -.05), (.0265, -.05), (.0265, -.90), (.018, -.915), (.010, -.948), (0, -.95)], (0, 0, 0), w, 'z', 10); lathe([(0, .985), (.0215, .985), (.0215, -.02), (0, -.02)], (0, 0, 0), w, 'z', 10); lathe([(.020, .035), (.0285, .033), (.0285, -.075), (.024, -.078)], (0, 0, 0), br, 'z', 14); lathe([(.021, .59), (.036, .585), (.040, .56), (.036, .535), (.021, .53)], (0, 0, 0), w, 'z', 12); lathe([(.0, .975), (.040, .980), (.034, .992), (.018, .998), (.026, 1.015), (.024, 1.032), (.010, 1.040), (0, 1.040)], (0, 0, 0), w, 'z', 12); lathe([(.0275, -.80), (.029, -.805), (.029, -.905), (.020, -.917)], (0, 0, 0), st, 'z', 10)
    finish('parasol', tris=1900, tex=384, q=72)


@thing
def lawnchair():
    al = steel(color='#b9b9b4', rough=.36, dirt=.35, rust=.03, wear=.1); W = [plastic('w%d' % i, color=c, rough=.62, wear=0, dirt=.3, scratch=.1, tex='rough_linen', size=.05, contrast=.6, bump=.4) for i, c in enumerate(('#2c7f70', '#ded4ba'))]; pad = plastic('pad', color='#d8cdb0', wear=.2, worn='#f0e8d4', dirt=.4)
    S = lambda s: Vector((0, -.225 + .450 * s, -.078 - .020 * sin(PI * s))); K = lambda s: Vector((0, .232 + .086 * s, -.045 + .465 * s + 0.)); nrm = {S: Vector((0, .03, 1)).normalized(), K: Vector((0, -.98, .18)).normalized()}
    def ribbon(pts, side, wd, mat, nn):
        """one strap: front and back"""
        for q in (1, -1):
            bm = bmesh.new(); l = [(bm.verts.new(p + side * wd / 2 + nn[i] * .0008 * q), bm.verts.new(p - side * wd / 2 + nn[i] * .0008 * q)) for i, p in enumerate(pts)]; F = [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(l, l[1:])]; bm.normal_update()
            if F[1].normal.dot(nn[1]) * q < 0: bmesh.ops.reverse_faces(bm, faces=F)
            me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); put(bpy.data.objects.new('r', me), mat)
            for p in me.polygons: p.use_smooth = True
    X = [-.18, -.09, 0, .09, .18]; amp = .0032
    for B, m in ((S, 5), (K, 5)):
        N_ = nrm[B]
        for i in range(m):                                                              # across, over and under the long ones
            s = (i + .5) / m; ribbon([B(s) + Vector((x, 0, 0)) + N_ * (amp * (1 if (i + j) % 2 else -1) if 0 < j < 6 else 0) for j, x in enumerate([-.250] + X + [.250])], (B(s + .05) - B(s - .05)).normalized(), .060, W[i % 2], [N_] * 7)
    for j, x in enumerate(X):
        for B, m in ((S, 5), (K, 5)): N_ = nrm[B]; ribbon([B(s) + Vector((x, 0, 0)) + N_ * k for s, k in [(0, 0)] + [((i + .5) / m, amp * (-1 if (i + j + 1) % 2 else 1)) for i in range(m)] + [(1, 0)]], Vector((1, 0, 0)), .056, W[(j + 1) % 2], [N_] * 7)
    tube(bend([(-.252, -.232, -.078), (-.252, .222, -.080), (-.252, .322, .4405), (.252, .322, .4405), (.252, .222, -.080), (.252, -.232, -.078)], .05, True), .0112, al, 6, smooth=False, closed=True)
    cyl(.0095, .50, (0, .232, -.062), al, 'x', 6, 0)
    for s in (-1, 1):
        tube(bend([(s * .276, -.262, -.375), (s * .276, -.240, .120), (s * .276, .225, .120), (s * .276, .285, -.375)], .055, n=4), .0112, al, 6, smooth=False)
        boxy((.042, .30, .020), (s * .274, -.015, .1335), pad, r=.008, seg=2)
        for y, z in ((-.236, -.078), (.262, .064)): cyl(.0065, .034, (s * .266, y if z < 0 else .262, z), al, 'x', 8, .001)
    for y in (-.262, .285): tube(bend([(-.276, y, -.370), (-.276, y, -.396), (.276, y, -.396), (.276, y, -.370)], .02), .0112, al, 6, smooth=False)
    finish('lawnchair', tris=2100, tex=384, q=72, uv='new')


def pillow(size, at, mat, puff=.02, rot=(0, 0, 0), r=.04, cutn=3, seg=2):
    """a stuffed cushion: its faces swell"""
    o = boxy(size, (0, 0, 0), mat, r=r, seg=seg, cut=cutn); h = [v / 2 for v in size]
    def f(v):
        q = [v[i] / h[i] for i in range(3)]; b = [max(0, 1 - q[i] ** 2) for i in range(3)]; return Vector([v[i] + puff * q[i] ** 3 * b[(i + 1) % 3] * b[(i + 2) % 3] for i in range(3)])
    warp(o, f); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]; return apply(o)


@thing
def armchair():
    gold = lin('#a45a4a')
    def leaves(n, c, r, m, k):
        s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); u, v = n.add(s.outputs[0], s.outputs[1]), s.outputs[2]; w = lambda a, b: n.math('SINE', n.mul(n.add(n.mul(u, a), n.mul(v, b)), 1.))
        q = n.mul(n.mul(w(52., 0.), w(0., 52.)), 1.); d = n.mul(w(104., 60.), .16); return n.mix(n.mul(n.step(n.add(q, d), .50, .62), .45), n.mix(n.mul(n.step(n.math('ABSOLUTE', n.mul(w(26., 26.), w(26., -26.))), .02, .07, 1., 0.), .22), c, gold), gold), r, m
    kw = dict(size=.10, wear=.12, worn='#a8584a', dirt=.4, dust=.04, blotch=.1, bump=.5); f = cloth('f', color='#7a2220', own=.02, coat=leaves, **kw); p = cloth('p', color='#822825', own=.02, **kw); pip = cloth('pip', color='#8d6a34', wear=0, dirt=.35); w = timber(color='#5a3820', wear=.4); st = steel(rust=.3); stuff = INK('#c9b48c')
    pillow((.60, .66, .25), (0, -.005, -.225), f, .008, r=.02, cutn=2, seg=1); pillow((.520, .60, .155), (0, -.055, -.015), p, .022, r=.035)
    # the back leans, its top is a wing with rounded corners
    a = slab([(-.335, -.30), (.335, -.30), (.350, .02), (.352, .19), (.330, .255), (.27, .292), (.15, .310), (0, .316), (-.15, .310), (-.27, .292), (-.330, .255), (-.352, .19), (-.350, .02)], .17, (0, 0, 0), f, 'y', .045, 3); a.rotation_euler = (math.radians(90 - 8), 0, 0); a.location = (0, .315, .155); pillow((.50, .13, .46), (0, .222, .225), p, .024, (-9, 0, 0), .04)
    for s in (-1, 1):
        o = [(-.060, -.335), (.062, -.335), (.060, -.04), (.064, .03), (.084, .07), (.088, .115), (.070, .157), (.030, .180), (-.020, .180), (-.060, .160), (-.078, .120), (-.074, .075), (-.056, .04), (-.055, -.04)]; o = [(x * s, z) for x, z in o][::s]
        slab(o, .665, (s * .336, -.018, 0), f, 'y', .018, 2); tube([(s * .336 + x * .86, -.352, z * .985 + (.004 if z < 0 else -.004)) for x, z in o[(1 if s > 0 else 0):] + o[:(1 if s > 0 else 0)]], .006, pip, 5, 1, smooth=False, closed=True)
        for y in (-.275, .27): lathe([(.018, -.405), (.024, -.400), (.028, -.375), (.022, -.360), (.034, -.345), (.034, -.325)], (s * .325, y, 0), w, 'z', 10)
    tube([(-.262, -.352, -.088), (0, -.354, -.088), (.262, -.352, -.088)], .0055, pip, 5, 1)
    # one spring has had enough
    tube([(.125 + .024 * cos(i * .785) * (1 - i * .006), -.215 + .024 * sin(i * .785), .058 + i * .0042) for i in range(26)], .0032, st, 4, 1, smooth=False)
    with detail():
        for x, z in ((-.13, .12), (.13, .12), (-.13, .32), (.13, .32), (0, .22)): ball(.013, (x, .222 - .087 + (z - .225) * .158, z), pip, (1, .35, 1), 12, 6)
        o = cyl(.046, .010, (.125, -.215, .0790), stuff, 'z', 11, 0); warp(o, lambda v: Vector((.125 + (v.x - .125) * (1 + .35 * sin(v.y * 160)), v.y * 1.0, v.z)))
    finish('armchair', tris=2000, tex=416, q=70, cage=.006)


@thing
def toilet():
    ch = china(color='#dfddd2', dirt=.35, rust=.05, rust_color='#7a5230'); st = chrome(rust=.12); w = timber(color='#b9854c', own=.08, contrast=.6, wear=.3, rough=.4, dirt=.3, grain='x'); wat = INK('#6f9aa0')
    def loft(rg, mat, n=26):
        bm = bmesh.new(); L = []
        for z, cy, rx, ry in rg: L.append([bm.verts.new((rx * sin(i / n * TAU), cy - ry * cos(i / n * TAU) * (1.0 if cos(i / n * TAU) > 0 else .92), z)) for i in range(n)])
        for a, b in zip(L, L[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        bm.faces.new(L[-1]); bm.faces.new(L[0][::-1]); import forge; return forge._obj(bm, mat, (0, 0, 0), (0, 0, 0), 50)
    loft([(-.380, .0, .120, .215), (-.352, .0, .118, .212), (-.335, .0, .106, .196), (-.25, .005, .094, .180), (-.18, .0, .104, .186), (-.11, -.025, .140, .212), (-.05, -.050, .170, .235), (-.005, -.060, .183, .243), (.012, -.060, .186, .244), (.020, -.060, .180, .238), (.020, -.062, .146, .204), (.004, -.062, .140, .197), (-.03, -.055, .128, .178), (-.075, -.045, .102, .140), (-.110, -.035, .070, .095), (-.135, -.02, .045, .055)], ch)
    boxy((.155, .18, .385), (0, .258, -.180), ch, r=.036, seg=3, taper=1.34, cut=2)
    cyl(.1, .004, (0, -.045, -.073), wat, 'z', 24, 0).scale = (1.0, 1.38, 1); boxy((.415, .165, .325), (0, .245, .185), ch, r=.028, seg=3, taper=1.0); c = boxy((.445, .196, .036), (0, .243, .363), ch, r=.013, seg=3); cyl(.026, .010, (.0, .243, .385), st, 'z', 18, .002); cyl(.018, .012, (.0, .243, .392), st, 'z', 16, .003)
    # the seat is a ring, the lid leans on the cistern
    n = 28; bm = bmesh.new(); L = []
    for i in range(n):
        t = i / n * TAU; c_, s_ = cos(t), sin(t); q = lambda k, z: bm.verts.new(((.163 + k) * s_, -.062 - (.220 + k) * c_ * (1 if c_ > 0 else .92), z)); L.append([q(.028, .028), q(.031, .036), q(.022, .046), q(0, .050), q(-.022, .046), q(-.030, .036), q(-.026, .027)])
    for i in range(n): a, b = L[i], L[(i + 1) % n]; [bm.faces.new((a[j], a[(j + 1) % 7], b[(j + 1) % 7], b[j])) for j in range(7)]
    import forge; forge._obj(bm, w, (0, 0, 0), (0, 0, 0), 60)
    o = [(.187 * sin(i / 26 * TAU), .205 * -cos(i / 26 * TAU) * (1 if cos(i / 26 * TAU) < 0 else .95)) for i in range(26)]; d = slab(o, .020, (0, 0, 0), w, 'y', .006, 2); d.rotation_euler = (math.radians(90 - 6), 0, 0); d.location = (0, .137, .243)
    for x in (-.075, .075): cyl(.011, .042, (x, .148, .040), st, 'x', 12, .003); cyl(.014, .012, (x, .150, .026), st, 'z', 12, .002)
    for s in (-1, 1): ball(.014, (s * .108, -.03, -.345), ch, (1, 1, .8), 10, 6)
    finish('toilet', tris=1900, tex=384, q=72, cage=.004)


@thing
def floorlamp():
    br = brass(dirt=.55, wear=.3); sh = cloth('sh', color='#c79a52', wear=0, dirt=.4, size=.08, dust=.1); inn = paper(color='#e0cf9f', wear=0, dirt=.25); trim = cloth('trim', color='#7a3527', wear=0, dirt=.3); st = chrome(); bulb = china(color='#efe9da', wear=0, dirt=.1); fl = INK('#4a3a22')
    lathe([(0, -.700), (.146, -.700), (.150, -.692), (.149, -.682), (.138, -.674), (.122, -.671), (.114, -.660), (.088, -.650), (.050, -.640), (.030, -.622), (.020, -.600), (.0155, -.575), (.0155, -.560), (.019, -.552), (.019, -.545), (.0125, -.535), (.0115, -.30), (.0165, -.290), (.0175, -.278), (.0165, -.266), (.0120, -.256), (.0115, .20), (.0165, .212), (.0185, .228), (.0140, .244), (.0110, .252), (.0110, .44), (.020, .452), (.024, .475), (.021, .515), (0, .520)], (0, 0, 0), br, 'z', 20)
    ball(.040, (0, 0, .578), bulb, (1, 1, 1.25), 14, 9)
    prof = [(.190, .482), (.168, .56), (.140, .64), (.112, .716)]; lathe(prof, (0, 0, 0), sh, 'z', 32, 50); lathe([(r - .003, z) for r, z in prof][::-1], (0, 0, 0), inn, 'z', 32, 50); torus(.189, .0055, (0, 0, .484), trim, 'z', 32, 6); torus(.1115, .0045, (0, 0, .7145), trim, 'z', 24, 6)
    for a in range(3): t = a / 3 * TAU + .4; tube([(0, 0, .660), (.120 * cos(t), .120 * sin(t), .690)], .0028, br, 4, 1, smooth=False)
    tube([(0, 0, .52), (0, 0, .660)], .004, br, 5, 1, smooth=False); tube([(.018, 0, .475), (.050, 0, .468), (.056, 0, .440), (.055, 0, .335)], .0026, st, 5, 2); ball(.0095, (.055, 0, .328), br, (1, 1, 1.3), 10, 6)
    with detail():
        n = 128; bm = bmesh.new(); R = [[bm.verts.new(((r + (.0022 if i % 4 in (0, 1) else .0002)) * cos(i / n * TAU), (r + (.0022 if i % 4 in (0, 1) else .0002)) * sin(i / n * TAU), z)) for i in range(n)] for r, z in prof]
        for a, b in zip(R, R[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        import forge; forge._obj(bm, sh, (0, 0, 0), (0, 0, 0), 20)
    finish('floorlamp', tris=1700, tex=384, q=72, cage=.004)


@thing
def fan():
    c = paint(color='#5b9486', rough=.35, wear=.35, dirt=.4, rust=.12, worn='#a9a59b'); st = chrome(wear=0, dirt=.25); br = brass(wear=0, dirt=.35); dk = bakelite(); Y = .05
    lathe([(0, -.2145), (.106, -.2145), (.112, -.208), (.111, -.200), (.098, -.190), (.070, -.180), (.040, -.168), (.024, -.152), (.019, -.130), (.0175, -.075), (.020, -.055), (.018, -.040), (0, -.036)], (0, .012, 0), c, 'z', 26); cyl(.0135, .014, (.058, -.034, -.178), dk, 'z', 12, .003, rot=(18, 14, 0)); boxy((.005, .016, .010), (.0585, -.0365, -.1685), INK('#e6dcc2'), (18, 14, 0), .001, 1)
    lathe([(0, .110), (.014, .1085), (.034, .100), (.050, .080), (.054, .055), (.052, .030), (.044, .010), (.030, .002), (0, .0)], (0, 0, Y), c, 'y', 22, rot=(-90, 0, 0)); boxy((.030, .040, .036), (0, .040, Y - .062), c, r=.008, seg=2); cyl(.011, .050, (0, .040, Y - .070), st, 'x', 10, .002); cyl(.0095, .022, (.030, .040, Y - .070), dk, 'x', 8, .002); cyl(.006, .060, (0, -.015, Y), st, 'y', 8, 0)
    r_ = lambda R, y, rad: torus(R, rad, (0, y, Y), st, 'y', 22, 3)
    r_(.1505, -.040, .0026); r_(.105, -.080, .0017); r_(.060, -.088, .0017); r_(.105, .006, .0017); cyl(.026, .006, (0, -.092, Y), c, 'y', 16, .002)
    for i in range(15): a = i / 15 * TAU; k, s = cos(a), sin(a); tube([(k * .024, -.091, Y + s * .024), (k * .078, -.086, Y + s * .078), (k * .130, -.069, Y + s * .130), (k * .150, -.040, Y + s * .150)], .0017, st, 4, 1, smooth=False)
    for i in range(9): a = i / 9 * TAU + .1; k, s = cos(a), sin(a); tube([(k * .046, .010, Y + s * .046), (k * .120, .003, Y + s * .120), (k * .150, -.040, Y + s * .150)], .0017, st, 4, 1, smooth=False)
    with part('blades', 'spin', hinge=G(0, .05, .04)):
        cyl(.019, .030, (0, -.042, Y), br, 'y', 14, .005)
        for i in range(3):
            a = i / 3 * TAU; bm = bmesh.new(); g = []
            for u in range(6):
                R = .014 + .116 * u / 5; wd = (.016, .032, .047, .054, .050, .026)[u]; g.append([])
                for v in range(5): q = (v / 4 - .5) * 2; x, z = R - .012 * q * q * (u / 5), wd * q + .012 * u / 5; g[-1].append(bm.verts.new((x, -.042 + .30 * z + .003 * (1 - q * q), z)))
            [bm.faces.new((g[u][v], g[u + 1][v], g[u + 1][v + 1], g[u][v + 1])) for u in range(5) for v in range(4)]
            import forge; o = forge._obj(bm, br, (0, 0, 0), (0, 0, 0), 60); solid(o, .0016, 0); apply(o); o.data.transform(Matrix.Translation((0, 0, Y)) @ Matrix.Rotation(a, 4, 'Y'))
    finish('fan', tris=1900, tex=288, q=70)


run()
