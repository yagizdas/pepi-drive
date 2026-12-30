import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H_), H_]
import forge; _go = forge.run; forge.run = lambda: None                                  # gearboxes lends its pieces, its own things are not made
from gearboxes import *; forge.run = _go; from forge import *; forge.MAKE.clear(); apply = forge.apply
# Exhausts, dynamo, alternators. In the game's axes. Exhausts lie along z, the engine's end to +z, and hang on a rubber ring at (0, .085). Dynamos: pulley to +z.


def save(name, tris=1300, tex=384, sharp=44): finish(name, tris=tris, tex=tex, nor=232, mrt=176, sharp=sharp, cage=.0035, q=70)


def small(name, tris, tex=352): finish(name, tris=tris, tex=tex, nor=tex * 4 // 7, mrt=tex * 2 // 5, sharp=44, cage=.0035, q=64)


def heat(stops, k=.75, wob=.05):
    """colours that hot steel takes on. stops: [(z, '#colour'), ...], falling z; k: how strong"""
    def f(n, c, r, me, m):
        x = n.new('ShaderNodeSeparateXYZ'); n.put(x.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); z = n.add(n.mul(x.outputs[1], -1.), n.mul(n.sub(m['mid'], .5), wob)); h = lin(stops[0][1])
        for (a, _), (b, q) in zip(stops, stops[1:]): h = n.mix(n.step(z, b, a, 1., 0.), h, lin(q))
        return n.mix(k, c, n.mix(1., h, n.step(m['fine'], .3, .7, .7, 1.3), 'MULTIPLY')), r, me
    return f


TOP = '#8b877e'; HOT = [(.35, '#4a4a55'), (.27, '#53506b'), (.19, '#6b4f5a'), (.11, '#8d7046'), (.0, TOP)]
def pipesteel(name='pipe', stops=HOT, k=.7, **q): return lambda: steel(name=name, **{**dict(color='#8f8b82', rough=.42, metal=.75, dirt=.5, rust=.3, wear=.2, bump=.25, coat=heat(stops, k)), **q})
rusty = lambda color='#6a4a38', rust=.55, **q: (lambda: paint(name='rusty', **{**dict(color=color, rough=.7, metal=.25, rust=rust, dirt=.5, bump=.5, wear=.3, worn='#8b8278', blotch=.35), **q}))


def run_(P, r, mat, M, n=16, t=.0028, k=2, deep=.05, slash=0., open_=(1, 1), radii=None):
    """a pipe from +z to -z that one can look into at both ends. slash: how far back its top is cut at the far end"""
    o = pipe(P, r, mat, n, k, radii, (0, 0)); lo = P[-1][2]
    if slash:
        for v in apply(o).data.vertices: z = -v.co.y; q = max(0, min(1, 1 - (z - lo) / .10)); v.co.y -= slash * q * (v.co.z - P[-1][1] + r) / (2 * r)
    for e, s, a in ((0, 1, P[0]), (1, -1, P[-1])):
        if not open_[e]: continue
        R = r * (radii[-e] if radii else 1); d = deep + (slash if e else 0)
        w = lathe_open([(R, 0), (R - t * .5, .0008), (R - t, 0), (R - t, -d * .35)], a, s, mat, n); u = lathe_open([(R - t, -d * .35), (R - t, -d), (0, -d)], a, s, M.soot, n)
        if e and slash:
            for l in (w, u):
                for v in apply(l).data.vertices: z = -v.co.y; q = max(0, min(1, 1 - (z - lo) / .10)); v.co.y -= slash * q * (v.co.z - P[-1][1] + r) / (2 * r)
    return o


def lathe_open(prof, at, s, mat, n):
    """the inside of a pipe: its faces look inwards, towards the mouth"""
    bm = bmesh.new()
    V = [[bm.verts.new(G(at[0] + r * cos(i / n * TAU), at[1] + r * sin(i / n * TAU), at[2] + s * h)) for i in range(n)] if r else [bm.verts.new(G(at[0], at[1], at[2] + s * h))] for r, h in prof]
    for a, b in zip(V, V[1:]):
        for i in range(n):
            j = (i + 1) % n; q = (a[i], a[j], b[j], b[i]) if len(b) > 1 else (a[i], a[j], b[0]); bm.faces.new(q if s > 0 else q[::-1])
    me = bpy.data.meshes.new('in'); bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('in', me); put(o, mat)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=.9); return o


def seam(r, z, mat, x=0., y=0., n=14):
    """a weld round a pipe: painted on"""
    with detail(): [ball(.0032, G(x + r * cos(i / n / 2 * TAU), y + r * sin(i / n / 2 * TAU), z + .0006 * (-1) ** i), mat, (1.1, .8, 1.1), 8, 5) for i in range(n * 2)]


def hang(M, y0, z=0., w=.012):
    """wire loop on the pipe and the rubber ring it hangs from"""
    pipe([(-w, y0 - .004, z), (-w, .060, z), (-.007, .0705, z), (.007, .0705, z), (w, .060, z), (w, y0 - .004, z)], .0036, M.steel, 6, 2); lathe([(.0072, -.007), (.0168, -.007), (.0168, .007), (.0072, .007), (.0072, -.007)][::-1], G(0, .0845, z), M.rubber, 'y', 12)


def band(M, r, z, y=0., x=0., a=PI / 2):
    """a clamp with its ears and its bolt"""
    turn([(r - .001, -.010), (r + .0025, -.009), (r + .0025, .009), (r - .001, .010)][::-1], (x, y, z), (0, 0, 1), M.zinc, 18); c, s = cos(a), sin(a); R = r + .009; rot = (0, 0, -(90 - math.degrees(a)))
    for k in (1, -1): bx(.0035, .019, .017, x + c * R - s * k * .0058, y + s * R + c * k * .0058, z, M.zinc, rot, .0008)
    p = lambda k: (x + c * (R + .002) - s * k, y + s * (R + .002) + c * k, z); firm(pin(p(-.013), p(.015), .0032, M.steel, 6)); nut(p(.0076), (-s, c, 0), .0062, M.steel, n=6)


@thing
def exhaust():
    # what every car starts with: a silencer pressed from two halves, folded together at the sides
    M = Mats(body=rusty('#7b7368', .34, tex='concrete_wall_003', size=.14, contrast=.35, metal=.45, rough=.55), pip=pipesteel(k=.55, rust=.42), soot=lambda: surface('soot', '#0d0b0a', rough=.95, wear=0, dirt=0, scratch=0, bump=0, blotch=0), weld=lambda: castiron(rust=.3)); N = 22; zc = .042
    f = lambda w, h, z, p=2.7: sup(w, h, z, 0, p, N)
    loft([f(.050, .046, zc + .182, 2.1), f(.074, .064, zc + .172), f(.092, .080, zc + .156), f(.096, .084, zc + .13), f(.096, .084, zc + .075), f(.090, .078, zc + .068), f(.096, .084, zc + .060), f(.096, .084, zc - .060), f(.090, .078, zc - .068), f(.096, .084, zc - .075), f(.096, .084, zc - .13), f(.092, .080, zc - .156), f(.074, .064, zc - .172), f(.050, .046, zc - .182, 2.1)], M.body, (1, 1), 60)
    O = [(x, zc + z) for x, _, z in rr(.110, .366, .034, 0, 0, 0, 3)]; plate(O, .0045, (0, 0, 0), M.body, 'y', .0012)
    run_([(0, 0, .35), (0, 0, .29), (0, 0, .215)], .0235, M.pip, M, 14); run_([(0, 0, -.13), (.0, -.004, -.20), (.0, -.014, -.265), (0, -.012, -.31), (0, -.010, -.35)], .0215, M.pip, M, 14, slash=.012)
    band(M, .0245, .305); seam(.0242, .2265, M.weld); seam(.0225, -.1425, M.weld, y=-.001); hang(M, .038, 0); bx(.034, .003, .026, 0, .0415, 0, M.steel, r=.0008)
    with detail(): [turn([(r, 0), (0, .0004)], (x, -.0423, zc + z), (0, -1, 0), M.soot, 8) for r, x, z in ((.0035, .006, -.105), (.0022, .013, -.098), (.0028, -.012, .115))]
    save('exhaust', 1200)


SOOT = lambda: surface('soot', '#0d0b0a', rough=.95, wear=0, dirt=0, scratch=0, bump=0, blotch=0)


@thing
def exhaust_stack():
    # the chimney of the trucks: the car turns it so that +z is up. The gas comes in at the foot, -z
    M = Mats(pip=pipesteel(stops=[(.35, '#191614'), (.29, '#2b2622'), (.20, '#7d766c'), (-.20, '#8a8075'), (-.29, '#8d7046'), (-.35, '#5d4a60')], k=.8, rust=.38), shield=lambda: steel(name='shield', color='#96938b', rough=.34, metal=.85, dirt=.45, rust=.26, wear=.25, bump=.12), flap=rusty('#4a3f38', .16), soot=SOOT, weld=lambda: castiron(rust=.3)); r, R, z0, z1 = .0255, .0445, -.235, .195
    run_([(0, 0, .328), (0, 0, .10), (0, 0, -.35)], r, M.pip, M, 16, k=1)
    # heat shield: a tube of sheet with rolled ends and rows of holes, held off the pipe by a ring at each end
    turn([(r - .001, z0 + .010), (R - .004, z0 + .010), (R - .003, z0), (R + .0015, z0 - .001), (R + .0025, z0 + .003), (R, z0 + .007), (R, z1 - .007), (R + .0025, z1 - .003), (R + .0015, z1 + .001), (R - .003, z1), (R - .004, z1 - .010), (r - .001, z1 - .010)], (0, 0, 0), (0, 0, 1), M.shield, 24, 50)
    with detail():
        for j in range(16):
            for i in range(12): a = (i + j % 2 / 2) / 12 * TAU; c, q = cos(a), sin(a); turn([(.0062, -.001), (.0062, .0007), (0, .0007)], (q * R, c * R, z0 + .030 + j * .0247), (q, c, 0), M.dark, 12)
    for z in (z0 + .018, z1 - .018): turn([(R - .001, z - .006), (R + .0018, z - .0055), (R + .0018, z + .0055), (R - .001, z + .006)], (0, 0, 0), (0, 0, 1), M.zinc, 24); nut((R * -.707, R * -.707, z), (-.707, -.707, 0), .0055, M.steel, n=6)
    # clamp at the foot, bracket to the cab
    band(M, r + .001, -.300, 0, 0, -.6); seam(r + .0005, .2700, M.weld, n=12); bx(.030, .046, .005, 0, .063, -.020, M.flap, r=.0008); bx(.034, .005, .040, 0, .088, -.020, M.flap, r=.001); [nut((0, .0905, -.020 + k * .011), (0, 1, 0), .0055, M.steel, n=6) for k in (1, -1)]
    # rain flap, half open, with its counterweight
    t = math.radians(33); H = Vector((0, .0285, .3285)); u, n_ = Vector((0, -cos(t), sin(t))), Vector((0, sin(t), cos(t))); turn([(0, -.0012), (.0275, -.0012), (.0295, -.0035), (.0305, -.003), (.0285, .0014), (.010, .003), (0, .003)], tuple(H + u * .0290 + n_ * .003), tuple(n_), M.flap, 20, 40)
    pin((-.013, .0285, .3285), (.013, .0285, .3285), .0036, M.steel, 7); bx(.018, .006, .020, 0, .0275, .3185, M.flap, r=.001); w = pipe([tuple(H + u * .010 + n_ * .0055), tuple(H + n_ * .0045), tuple(H - u * .020)], .0034, M.flap, 6, 1); turn([(0, -.007), (.0075, -.007), (.0075, .007), (0, .007)], tuple(H - u * .022), (1, 0, 0), M.iron, 10)
    small('exhaust_stack', 1400)


@thing
def exhaust_pair():
    # the sports car's: a flat box of bright sheet, two polished outlets side by side
    M = Mats(body=lambda: steel(name='inox', color='#a09f9a', rough=.27, dirt=.32, wear=.2, scratch=.55, bump=.05, rust=.05), pip=pipesteel(stops=[(.35, '#6d6055'), (.28, '#6a6070'), (.22, '#98805a'), (.15, '#a09c93')], k=.6, rust=.10), tip=lambda: chrome(name='tip', color='#bebfc0', dirt=.25, coat=heat([(-.20, '#ffffff'), (-.30, '#d8c8a8'), (-.345, '#8d86a0')], .5)), soot=SOOT, weld=lambda: steel(color='#8a857a')); N = 24; z0, z1 = -.135, .205; X = .0245
    f = lambda g, z: sup(.108 + g * 2, .066 + g * 2, z, 0, 3.4, N)
    loft([f(-.020, z1 + .012), f(-.006, z1 + .008), f(-.001, z1 + .006), f(.0025, z1 + .004), f(.0025, z1 - .004), f(0, z1 - .007), f(0, z0 + .007), f(.0025, z0 + .004), f(.0025, z0 - .004), f(-.001, z0 - .006), f(-.006, z0 - .008), f(-.020, z0 - .012)], M.body, (1, 1), 48)
    with detail():
        for k in (1, -1): [loft([rr(.012, .250, .0058, k * .0325, x, .035, 4), rr(.012, .250, .0058, k * .0342, x, .035, 4), rr(.007, .245, .0034, k * .0352, x, .035, 4)], M.body, (1, 1), 60) for x in (-.027, 0, .027)]
    run_([(0, 0, .35), (0, 0, .28), (0, 0, .208)], .0220, M.pip, M, 16, k=1); band(M, .0230, .318); seam(.0225, .2190, M.weld)
    for s in (1, -1):
        at = (s * X, 0, 0); turn([(.0185, -.140), (.0185, -.334), (.0205, -.341), (.0213, -.3455), (.0205, -.3495), (.0185, -.350), (.0165, -.346)], at, (0, 0, 1), M.tip, 18, 55); lathe_open([(.0165, -.004), (.0163, -.040)], (s * X, 0, -.35), -1, M.tip, 18); lathe_open([(.0163, -.040), (.0163, -.085), (0, -.085)], (s * X, 0, -.35), -1, M.soot, 18); seam(.0190, z0 - .0135, M.weld, s * X, n=11)
    bx(.018, .010, .012, 0, 0, -.255, M.steel, r=.001); bx(.034, .003, .040, 0, .0345, 0, M.steel, r=.0008); hang(M, .036, 0)
    save('exhaust_pair', 1400)


@thing
def exhaustStraight():
    M = Mats(pip=pipesteel(stops=[(.33, '#51566e'), (.24, '#6a4a63'), (.15, '#94703f'), (.02, '#8d8777'), (-.24, '#7d776e'), (-.34, '#1d1a18')], k=.75, rust=.36), fl=rusty('#5e4a3e', .4), soot=lambda: surface('soot', '#0d0b0a', rough=.95, wear=0, dirt=0, scratch=0, bump=0, blotch=0), weld=lambda: castiron(rust=.25)); r = .0325
    run_([(0, 0, .35), (.002, .001, .22), (-.004, -.002, .07), (.003, .002, -.10), (0, 0, -.24), (0, 0, -.35)], r, M.pip, M, 18, slash=.055)
    O = [(cos(a) * r * (1.40 + .32 * cos(a * 3 + .5)), sin(a) * r * (1.40 + .32 * cos(a * 3 + .5))) for a in [i / 30 * TAU for i in range(30)]]; plate(O, .010, (0, 0, .3440), M.fl, 'z', .0015, [[((r - .0005) * cos(i / 18 * TAU), (r - .0005) * sin(i / 18 * TAU)) for i in range(18)]])
    for i in range(3): a = (i * TAU - .5) / 3; c = (r * 1.45 * cos(a), r * 1.45 * sin(a)); nut((*c, .3388), (0, 0, -1), .0082, M.steel, n=6); nut((*c, .3492), (0, 0, 1), .0070, M.steel, n=6, stud=.005)
    seam(r + .001, .3360, M.weld, n=18); seam(r + .001, -.112, M.weld, .003, .002, 18); turn([(r, -.045), (r + .0022, -.043), (r + .0022, .043), (r, .045)][::-1], (-.0015, -.001, .10), (0, 0, 1), M.pip, 18); band(M, r + .002, .118, -.001, -.002); hang(M, .030, 0)
    save('exhaustStraight', 1200)


@thing
def exhaustQuiet():
    M = Mats(body=rusty('#4d423b', .50, tex='concrete_wall_003', size=.14, contrast=.3), pip=rusty('#5a4a40', .45), patch=lambda: steel(color='#827c72', rust=.3, dirt=.5, rough=.5), soot=lambda: surface('soot', '#0d0b0a', rough=.95, wear=0, dirt=0, scratch=0, bump=0, blotch=0), weld=lambda: castiron(rust=.2)); R = .068; N = 26; z0, z1 = -.231, .245
    def dent(v): x, y, z = v.x, v.z, -v.y; q = max(0, 1 - math.hypot(x - .05, y - .034, (z - .05) * .6) / .062); return v * 1 if not q else Vector((x * (1 - .17 * q * q * (3 - 2 * q)), v.y, y * (1 - .17 * q * q * (3 - 2 * q))))
    b = turn([(0, z0 - .014), (.036, z0 - .012), (.056, z0 - .004), (.0615, z0 - .0035), (.066, z0 - .008), (.0705, z0 - .006), (.0715, z0 + .002), (.0705, z0 + .009), (R, z0 + .012), *[(R, z) for z in (-.12, -.05, -.01, .03, .07, .11, .17)], (R, z1 - .012), (.0705, z1 - .009), (.0715, z1 - .002), (.0705, z1 + .006), (.066, z1 + .008), (.0615, z1 + .0035), (.056, z1 + .004), (.036, z1 + .012), (0, z1 + .014)], (0, 0, 0), (0, 0, 1), M.body, N, 50); warp(b, dent)
    for z in (-.098, .121):                                                              # two straps, each with a rubber block
        turn([(R - .001, z - .011), (R + .003, z - .010), (R + .003, z + .010), (R - .001, z + .011)], (0, 0, 0), (0, 0, 1), M.zinc, N)
        for s in (1, -1): bx(.004, .022, .020, s * .0065, R + .012, z, M.zinc, r=.001)
        firm(pin((-.018, R + .014, z), (.018, R + .014, z), .0036, M.steel, 6)); nut((.0085, R + .014, z), (1, 0, 0), .0072, M.steel, n=6); bx(.036, .014, .024, 0, R + .028, z, M.rubber, r=.003)
    # seam with spot welds, a patch, holes
    a = 3.75; w = bx(.012, .0025, .44, 0, R + .0008, .007, M.body, r=.0008); apply(w).data.transform(Matrix.Rotation(a, 4, 'Y'))
    P = [[(sin(q) * (R + g), cos(q) * (R + g), z) for q in [-1.35 + .9 * i / 6 for i in range(7)]] for g, z in ((-.002, -.132), (.0032, -.130), (.0032, -.028), (-.002, -.026))]; loft([[*l, *[(x * .96, y * .96, z) for x, y, z in l[::-1]]] for l in P], M.patch, (1, 1), 30)
    with detail():
        E = [(-1.35 + .9 * i / 12, z) for i in range(13) for z in (-.131, -.027)] + [(q, -.131 + .104 * i / 14) for i in range(15) for q in (-1.35, -.45)]; [ball(.0036, G(sin(q) * (R + .0018), cos(q) * (R + .0018), z), M.weld, (1, 1, 1), 8, 5) for q, z in E]
        [turn([(r, .0012), (0, .0014)], (sin(q) * R * .985, cos(q) * R * .985, z), (sin(q), cos(q), 0), M.soot, 9) for r, q, z in ((.007, 1.95, .150), (.0045, 2.12, .163), (.003, 1.82, .168), (.0055, 2.2, .137), (.0035, 1.7, -.18))]
        [ball(.003, G(sin(a) * (R + .0018), cos(a) * (R + .0018), z0 + .03 + i * .0345), M.weld, (1, 1, 1), 8, 5) for i in range(13)]
    run_([(0, 0, .35), (0, 0, .31), (0, 0, .252)], .0245, M.pip, M, 14); plate([(x, y) for x, y, _ in sup(.078, .078, 0, 0, 3.2, 20)], .010, (0, 0, .3435), M.pip, 'z', .0015, [[(.0242 * cos(i / 14 * TAU), .0242 * sin(i / 14 * TAU)) for i in range(14)]]); studs(.0365, 4, .3385, -1, .0066, M.steel, .785)
    run_([(0, -.012, -.235), (0, -.013, -.265), (0, -.022, -.305), (0, -.036, -.35)], .0235, M.pip, M, 14); seam(.0245, .2615, M.weld); seam(.0245, -.2485, M.weld, y=-.012); turn([(.0062, -.004), (.0062, .004), (.004, .011), (0, .011)], (0, -R, -.170), (0, -1, 0), M.body, 8)
    save('exhaustQuiet', 1250)


@thing
def exhaustTwin():
    M = Mats(body=lambda: steel(name='inox', color='#a5a39c', rough=.26, dirt=.35, wear=.2, scratch=.6, bump=.05), pip=pipesteel(stops=[(.35, '#6b5a4a'), (.27, '#5d5570'), (.20, '#95754a'), (.12, '#a09c93')], k=.7, rust=.12), tip=pipesteel('tip', [(-.20, '#aaa8a3'), (-.26, '#a88f5e'), (-.31, '#75557a'), (-.345, '#46587c')], .6, rust=0, metal=1., rough=.18, dirt=.2, bump=.03, scratch=.4), soot=lambda: surface('soot', '#0d0b0a', rough=.95, wear=0, dirt=0, scratch=0, bump=0, blotch=0), weld=lambda: steel(color='#8a857a')); N = 28; z0, z1 = -.098, .175
    f = lambda g, z: sup(.138 + g * 2, .092 + g * 2, z, 0, 2.15, N)
    loft([f(-.022, z1 + .012), f(-.008, z1 + .010), f(-.0045, z1 + .004), f(-.001, z1 + .007), f(.0025, z1 + .004), f(.0025, z1 - .005), f(0, z1 - .009), f(0, z1 - .070), f(.0028, z1 - .074), f(.0028, z1 - .080), f(0, z1 - .084), f(0, z0 + .084), f(.0028, z0 + .080), f(.0028, z0 + .074), f(0, z0 + .070), f(0, z0 + .009), f(.0025, z0 + .005), f(.0025, z0 - .004), f(-.001, z0 - .007), f(-.0045, z0 - .004), f(-.008, z0 - .010), f(-.022, z0 - .012)], M.body, (1, 1), 48)
    run_([(0, 0, .35), (0, 0, .28), (0, 0, .178)], .0225, M.pip, M, 16); band(M, .0235, .318); seam(.023, .1895, M.weld)
    for s in (1, -1):
        pipe([(s * .037, 0, z0 - .008), (s * .0375, -.001, -.14), (s * .0405, -.004, -.185)], .0162, M.pip, 14, 2, None, (0, 0)); seam(.0166, z0 - .0135, M.weld, s * .037, n=11)
        T = [(.0165, -.150), (.0205, -.157), (.0235, -.170), (.0238, -.335), (.0262, -.342), (.0268, -.3465), (.0258, -.350), (.0232, -.3495), (.0212, -.343)]; at = (s * .0405, -.004, 0); turn(T, at, (0, 0, 1), M.tip, 20, 50); lathe_open([(.0212, -.007), (.0210, -.035)], (at[0], at[1], -.35), -1, M.tip, 20); lathe_open([(.0210, -.035), (.0210, -.075), (0, -.075)], (at[0], at[1], -.35), -1, M.soot, 20)
    bx(.040, .013, .010, 0, -.004, -.215, M.steel, r=.0015); bx(.034, .003, .046, 0, .0465, .02, M.steel, r=.0008); hang(M, .046, .02); bx(.044, .0016, .024, 0, -.0465, .04, M.steel, r=.0004)
    with detail(): word('SPORT', .017, (0, .0462, .085), (1, 0, 0), (0, 0, -1), M.weld, .0008, .0006)
    save('exhaustTwin', 1400)


@thing
def exhaustStubs():
    M = Mats(pip=pipesteel(stops=[(.35, '#7d6a52'), (.26, '#8f6d45'), (.19, '#65506a'), (.10, '#4a5672'), (.02, '#5d5068'), (-.10, '#8a6a44'), (-.22, '#6f665c'), (-.30, '#1c1917')], k=.8, rust=.22), fl=rusty('#5a4a40', .35), soot=lambda: surface('soot', '#0d0b0a', rough=.95, wear=0, dirt=0, scratch=0, bump=0, blotch=0), weld=lambda: castiron(rust=.15, color='#6d675f')); zf = .035; N = 24
    run_([(0, 0, .35), (0, 0, .30), (0, 0, .235)], .030, M.pip, M, 16, open_=(1, 0)); band(M, .031, .318); seam(.0308, .2330, M.weld, n=16)
    q = lambda t: t * t * (3 - 2 * t); loft([sup(.060 + (.142 - .060) * q(i / 6), .060 + (.086 - .060) * q(i / 6), .236 - (.236 - zf) * i / 6, 0, 2 + 1.6 * q(i / 6), N) for i in range(7)], M.pip, (0, 1), 60)
    O = [(x, y) for x, y, _ in sec(.156, .112, .020, 0)]
    for z, m in ((zf + .0005, M.fl), (zf - .0115, M.fl)): plate(O, .0092, (0, 0, z), m, 'z', .0012)
    bx(.150, .105, .004, 0, 0, zf - .0055, M.copper, r=0)
    for x, y in ((-.066, .044), (.066, .044), (-.066, -.044), (.066, -.044), (0, -.048)): nut((x, y, zf - .016), (0, 0, -1), .0072, M.steel, n=6, stud=.004); nut((x, y, zf + .005), (0, 0, 1), .0066, M.steel, n=6)
    for (x, y), L in zip(((-1, .36), (-.36, -.3), (.36, .36), (1, -.3)), (.92, .80, .86, .96)):
        X, Y = x * .046, y * .062; run_([(X, Y, zf - .012), (X * 1.02, Y, zf - .06), (X * 1.2, Y * 1.12 - .002, zf - .15), (X * 1.42, Y * 1.3 - .006, -.35 * L)], .0225, M.pip, M, 13, slash=.016, open_=(0, 1), k=2); seam(.0232, zf - .0178, M.weld, X, Y, 12)
    bx(.074, .006, .018, 0, .001, zf - .16, M.fl, (0, 0, 3), .001); hang(M, .053, zf + .002, .011)
    save('exhaustStubs', 1400)


# The dynamos are built corner by corner, nothing is thinned out: what does not need an outline of its own is painted on.
def feet(M, mat, y, z, w=.020, t=.012, hole=.0048, up=False):
    s = 1 if up else -1; plate([(-w, 0), (w, 0), (w * .42, s * .021), (0, s * .0245), (-w * .42, s * .021)][::1 if up else -1], t, (0, y, z), mat, 'z', 0, [[(hole * cos(i / 6 * TAU), s * .014 + hole * sin(i / 6 * TAU)) for i in range(6)]])


def vee(r, M, z=0., two=0, n=18):
    """a pulley with one groove or two"""
    P = [(.012, z - .0095), (r, z - .0095), (r, z - .0082), (r - .0105, z)] + ([(r, z + .0085), (r - .0105, z + .017)] if two else []); e = z + (.0255 if two else .0085); P += [(r, e), (r - .0012, e + .001), (r * .66, e - .003), (r * .40, e - .0015), (r * .36, e + .004), (0, e + .004)]
    turn(P, (0, 0, 0), (0, 0, 1), M.wheel, n, 32); nut((0, 0, e + .004), (0, 0, 1), r * .22, M.steel, .007, n=6)


def fan(r0, r1, z, n, mat, h=.009, lean_=26, m=20):
    """a disc of sheet with blades folded up from it, on its front"""
    turn([(.012, z - .0008), (r1, z - .0008), (r1, z + .0008), (.012, z + .0008)], (0, 0, 0), (0, 0, 1), mat, m)
    for i in range(n): a = i / n * TAU; q = (r0 + r1) / 2 - .001; bx(.0016, r1 - r0 - .004, h, sin(a) * q, cos(a) * q, z + h / 2, mat, (0, 0, -math.degrees(a) + lean_), 0)


def windows(M, n, r, z, t, front, w, h, a0=0.):
    """slots one sees the copper through, painted on a sloping face. t: how much the face leans outwards, in degrees"""
    with detail():
        for i in range(n):
            a = a0 + i / n * TAU; c = (sin(a) * r, cos(a) * r, z)
            for k, (m, g) in enumerate(((M.dark, 1), (M.deep, .7))): o = bx(w * g, h * (g + k * .14), .0030 + k * .0006, 0, 0, 0, m, r=.0012); apply(o); o.data.transform(Matrix.Translation(G(*c)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(math.radians(-t if front else t), 4, 'X'))


def shell(M, R, z0, z1, n=20, flat=.032):
    """a cast half: a rim at z0, sloping in to a flat face at z1"""
    k = 1 if z1 > z0 else -1; turn([(0, z1), (flat, z1), (flat + .004, z1 - k * .002), (R - .001, z0 + k * .016), (R + .003, z0 + k * .012), (R + .003, z0), (R - .003, z0 - k * .001)][::-k], (0, 0, 0), (0, 0, 1), M.alu, n, 42)


def sheets(M, R, a, b, n=20):
    """the pack of thin sheets between the halves"""
    turn([(R, a), (R, b)], (0, 0, 0), (0, 0, 1), M.lamel, n)
    with detail():
        for i in range(int((b - a - .003) / .0034)): z = a + .002 + i * .0034; turn([(R - .001, z), (R + .0013, z + .0003), (R + .0013, z + .0014), (R - .001, z + .0017)], (0, 0, 0), (0, 0, 1), M.lamel, 40)


def screwhead(at, d, r, mat):
    with detail(): turn([(r * 1.35, 0), (r * 1.35, .0006), (r, .0006), (r, .0026), (0, .0026)], at, d, mat, 6, 25)


MA = dict(lamel=lambda: steel(name='lamel', color='#5d5750', rough=.5, metal=.65, rust=.07, dirt=.5), coil=lambda: copper(name='coil', color='#9a4f2a', dirt=.35, rough=.45), deep=lambda: copper(name='deep', color='#5c2f1a', rough=.6, metal=.3, wear=0, dirt=.5), wheel=lambda: paint(name='wheel', color='#2a2a2b', rough=.45, wear=.35, worn='#8f8b84', dirt=.5, rust=0), tin=lambda: steel(name='tin', color='#8d866c', rough=.45, dirt=.5, rust=0, metal=.75))


@thing
def dynamo():
    M = Mats(**MA, body=lambda: paint(name='black', color='#2b2d2f', rough=.42, wear=.45, worn='#8b8780', dirt=.55, rust=.10, bump=.12)); R = .048
    turn([(.0485, -.050), (.0485, -.058), (.044, -.068), (.0195, -.077), (.0165, -.092), (0, -.092)], (0, 0, 0), (0, 0, 1), M.alu, 20, 40); turn([(.0485, .044), (.0485, .054), (.043, .062), (.023, .066), (.020, .073), (0, .073)], (0, 0, 0), (0, 0, 1), M.alu, 20, 40); turn([(R - .0004, -.051), (R - .0004, .045)], (0, 0, 0), (0, 0, 1), M.body, 20)
    # brass band over the brushes with its clamp, pole screws, slots in the lids, name plate
    bx(.006, .016, .014, .0355, .0365, -.0345, M.brass, (0, 0, -45), 0); firm(pin((.027, .050, -.0345), (.050, .027, -.0345), .0026, M.steel, 5))
    with detail():
        turn([(R - .002, -.047), (R + .0016, -.0465), (R + .0016, -.0225), (R - .002, -.022)], (0, 0, 0), (0, 0, 1), M.brass, 40)
        for a in (1.45, -1.75, 3.2): turn([(.0105, -.002), (.0105, .0012), (.0085, .0022), (0, .0022)], (sin(a) * R, cos(a) * R, .010), (sin(a), cos(a), 0), M.steel, 16)
        for i in range(4): a = i / 4 * TAU + .4; bx(.020, .009, .003, sin(a) * .0335, cos(a) * .0335, .0640, M.dark, (0, 0, -math.degrees(a)), .001); bx(.018, .009, .006, sin(a) * .032, cos(a) * .032, -.0720, M.dark, (0, 0, -math.degrees(a)), .001)
        bx(.0012, .020, .034, -R - .0002, -.004, .010, M.brass, r=.0002); word('12 V', .010, (-R - .0010, .001, .010), (0, 0, 1), (0, 1, 0), M.dark, .0004); word('22 A', .007, (-R - .0010, -.009, .010), (0, 0, 1), (0, 1, 0), M.dark, .0003)
    for i in range(2): a = 1.0 + i * PI; c = (sin(a) * .0385, cos(a) * .0385); nut((*c, .0600), (0, 0, 1), .0046, M.steel, n=6); screwhead((*c, -.0692), (0, 0, -1), .0046, M.steel)
    # terminal block with two wires, oiler, feet with their long bolt, ear for the belt's strap
    bx(.034, .012, .028, -.0300, .0435, -.031, M.bake, (0, 0, 34), 0)
    for q, m in ((-.0085, M.red), (.0085, M.rubber)): x, y = -.0325 + q * .82, .0505 + q * .56; turn([(.0042, 0), (.0042, .005), (0, .007)], (x, y, -.031), (-.56, .83, 0), M.brass, 6); pipe([(x - .001, y + .002, -.031), (x - .006, y + .011, -.044), (x + .000, y + .006, -.070), (-.022 + q, .030 + q * .4, -.092)], .0029, m, 5, 2)
    turn([(.0045, -.002), (.0045, .006), (.0065, .008), (.0060, .016), (0, .018)], (0, R - .002, .0505), (0, 1, 0), M.brass, 8)
    for z in (.0495, -.0535): feet(M, M.alu, -.0445, z, .018, .011)
    firm(pin((0, -.0585, -.066), (0, -.0585, .062), .0043, M.steel, 6)); nut((0, -.0585, .0555), (0, 0, 1), .0078, M.steel, n=6); nut((0, -.0585, -.0595), (0, 0, -1), .0078, M.steel, n=6); plate([(.006, .040), (.032, .032), (.037, .056), (.030, .070), (.020, .070), (.013, .060)], .0085, (0, 0, .0495), M.alu, 'z', 0, [[(.0245 + .0042 * cos(i / 6 * TAU), .059 + .0042 * sin(i / 6 * TAU)) for i in range(6)]])
    spin('pulley', (0, 0, .082), lambda: (vee(.036, M, .002), fan(.026, .0425, -.0105, 7, M.tin, .0028, 20, 18))); small('dynamo', 1500)


@thing
def alternator():
    M = Mats(**MA); R = .068; sheets(M, R, -.022, .008); shell(M, R, .008, .058); shell(M, R, -.022, -.066, flat=.036)
    windows(M, 10, .0520, .0410, 43, 1, .0145, .031); windows(M, 10, .0535, -.0515, 40, 0, .0145, .028, .31)
    # three long bolts, ears above and below, bearing cap, plug with its wires
    for i in range(3): a = i / 3 * TAU + .75; x, y = sin(a) * (R + .003), cos(a) * (R + .003); firm(pin((x, y, -.030), (x, y, .021), .0036, M.steel, 5, open=True)); nut((x, y, .0200), (0, 0, 1), .0062, M.steel, n=6)
    feet(M, M.alu, -.0655, .0135, .024, .013, .0056); feet(M, M.alu, -.0655, -.028, .024, .012, .0056); feet(M, M.alu, .0655, .0135, .019, .012, .0050, True)
    turn([(.024, -.064), (.023, -.074), (0, -.076)], (0, 0, 0), (0, 0, 1), M.alu, 16); bx(.036, .026, .015, .006, .0365, -.0665, M.bake, r=0); turn([(.0068, 0), (.0068, .004), (.0036, .004), (.0036, .013)], (-.034, -.022, -.0625), (0, 0, -1), M.brass, 6)
    pipe([(-.034, -.022, -.0735), (-.041, -.030, -.082), (-.056, -.044, -.072), (-.064, -.058, -.046)], .0048, M.red, 6, 2); pipe([(.010, .040, -.071), (.016, .054, -.081), (.034, .062, -.070), (.050, .062, -.046)], .0034, M.rubber, 5, 2)
    spin('pulley', (0, 0, .085), lambda: (vee(.034, M, .002), fan(.032, .057, -.0225, 10, M.tin, .0095))); small('alternator', 1500)


@thing
def alternatorTruck():
    M = Mats(**{**MA, 'coil': lambda: copper(name='coil', color='#a0522b', dirt=.35, rough=.45)}, alu=lambda: castalu(color='#8e8b84', dirt=.75, wear=.35)); R = .0745; sheets(M, R, -.019, .022, 18); shell(M, R, -.019, -.067, 18, .040); windows(M, 12, .0580, -.0510, 42, 0, .0150, .028)
    # an open cage in front: copper windings behind nine bars
    turn([(R - .012, .018), (R - .0095, .028), (R - .014, .038), (R - .026, .041), (.032, .030)][::-1], (0, 0, 0), (0, 0, 1), M.coil, 16, 60); turn([(.034, .022), (.032, .0605)], (0, 0, 0), (0, 0, 1), M.dark, 12)
    with detail(): [pipe([(sin(a) * (R - .0098), cos(a) * (R - .0098), .026), (sin(a + .05) * (R - .0120), cos(a + .05) * (R - .0120), .036), (sin(a + .12) * (R - .024), cos(a + .12) * (R - .024), .0412), (sin(a + .16) * (R - .036), cos(a + .16) * (R - .036), .0345)], .0021, M.coil, 5, 2) for a in [i / 32 * TAU for i in range(32)]]
    turn([(R + .001, .021), (R + .0035, .022), (R + .0035, .029), (R - .007, .032), (R - .010, .022)], (0, 0, 0), (0, 0, 1), M.alu, 18, 45)
    for i in range(8): a = (i + .5) / 8 * TAU; c, q = cos(a), sin(a); pipe([(q * (R - .003), c * (R - .003), .027), (q * (R - .0055), c * (R - .0055), .044), (q * (R - .018), c * (R - .018), .0545), (q * .036, c * .036, .0580)], .0064, M.alu, 4, 1, None, (0, 0), up=(q + c, c - q, 0))
    turn([(.034, .046), (.0415, .048), (.0415, .059), (.030, .065), (0, .066)], (0, 0, 0), (0, 0, 1), M.alu, 16, 45)
    # regulator, the thick lead, feet, ear, long bolts
    bx(.066, .036, .018, 0, .034, -.071, M.alu, r=0); bx(.032, .018, .014, -.012, -.028, -.071, M.bake, r=0)
    with detail(): [bx(.0035, .030, .0045, -.0275 + i * .0092, .034, -.0803, M.dark, r=.0006) for i in range(7)]
    turn([(.0085, 0), (.0085, .006), (.0044, .006), (.0044, .020)], (.034, -.022, -.062), (0, 0, -1), M.copper, 7); pipe([(.034, -.022, -.079), (.044, -.027, -.0885), (.060, -.044, -.078), (.068, -.062, -.046)], .0056, M.red, 5, 2); pipe([(-.012, -.034, -.076), (-.020, -.048, -.0885), (-.042, -.060, -.074), (-.054, -.064, -.050)], .0034, M.rubber, 5, 2)
    feet(M, M.alu, -.0665, 0, .025, .040, .0056)
    feet(M, M.alu, .0665, .024, .021, .013, .0052, True)
    for i in range(3): a = i / 3 * TAU + .52; x, y = sin(a) * (R + .0035), cos(a) * (R + .0035); firm(pin((x, y, -.026), (x, y, .031), .0036, M.steel, 5, open=True)); nut((x, y, .029), (0, 0, 1), .0064, M.steel, n=6)
    spin('pulley', (0, 0, .073), lambda: (vee(.038, M, -.0065, 1, 14), fan(.036, .052, -.0205, 8, M.tin, .0065, 26, 16))); small('alternatorTruck', 1700, 312)


run()
