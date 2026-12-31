import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from car import *
import car as CAR
from mathutils import Matrix


# ------------------------------------------------------------------ small things the Shiv, the Foreman, the Weevil and the trailers share
class instead:
    """with instead(dashboard=f): ...      a function of car.py is replaced for as long as the block lasts: cabin() then draws this car's own dashboard"""
    def __init__(s, **k): s.k = k
    def __enter__(s): s.old = {n: getattr(CAR, n) for n in s.k}; [setattr(CAR, n, f) for n, f in s.k.items()]
    def __exit__(s, *a): [setattr(CAR, n, f) for n, f in s.old.items()]


def box(size, at_, mat, rot=(0, 0, 0), r=.004, seg=1, taper=1.):
    """as in car.py, but one normal to a corner: the narrow edge shades over into the flat, at a quarter of the points"""
    if r <= 0 or max(size) < .012: return CAR.box(size, at_, mat, rot, 0, seg, taper)
    o = F.boxy((size[0], size[2], size[1]), mat=mat, r=min(r, min(size) * .45), seg=seg, taper=taper); o['sharp'] = 100; return take(turn(o, at_, rot))
def loft(secs, mat, closed=False, caps=True, sharp=40):
    """sections with the same number of points, each a closed loop, joined by a skin"""
    m = len(secs[0]); n = len(secs); V = [p for q in secs for p in q]; fs = [[i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j] for i in range(n if closed else n - 1) for j in range(m)]
    if caps and not closed: fs += [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    bm = bmesh.new(); vs = [bm.verts.new(g(v)) for v in V]
    for f in fs:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return take(F._obj(bm, mat, (0, 0, 0), (0, 0, 0), sharp))


def letters(txt, at_, size, mat, rot=(0, 0, 0), deep=.0016, shear=0., space=1., fat=.0008):
    """raised letters, to be read from the front (z) before they are turned"""
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = txt; cu.size = size; cu.extrude = deep; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = fat; cu.resolution_u = 1; cu.shear = shear; cu.space_character = space; o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o = bpy.data.objects.new('x', me); F.put(o, mat); o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return take(turn(o, at_, rot))


def stitch(path, mat, gap=.026, long=.015, thick=.0014, out=(0, 1, 0)):
    """a sewn seam: short threads along a line, lying on the stuff"""
    P = [v3(p) for p in path]; L = [0.]
    for p, q in zip(P, P[1:]): L.append(L[-1] + float(np.linalg.norm(q - p)))
    A = lambda l: v3([np.interp(l, L, [p[i] for p in P]) for i in range(3)]); n = max(1, int(L[-1] / gap)); V = []; I = []; N = []
    for i in range(n):
        a, b = A((i + .5) / n * L[-1] - long / 2), A((i + .5) / n * L[-1] + long / 2); t = unit(b - a); o = v3(out(a) if callable(out) else out); o = unit(o - t * o.dot(t)); q = np.cross(t, o) * thick * .7; k = len(V); V += [a - q, a + q, (a + b) / 2 + o * thick - q, (a + b) / 2 + o * thick + q, b - q, b + q]; N += [unit(o - t * .6)] * 2 + [o] * 2 + [unit(o + t * .6)] * 2
        for f in ((0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)): I.append([k + j for j in f] if np.cross(V[k + f[1]] - V[k + f[0]], V[k + f[2]] - V[k + f[0]]).dot(o) > 0 else [k + j for j in f[::-1]])
    CAR._raw(np.array(V), np.array(N), I, mat)


def cushion(prof, W, put, m, mm=None, pleats=0, bolster=.05, rise=0., across=(), **k):
    """loaf() of car.py with half the triangles: the same shape, but its seams only cut through the middle, and the cheeks get corners only where they bend"""
    with instead(sheet=lambda *a, **k_: None): f, qb = CAR.loaf(prof, W, put, m, mm, pleats, bolster, rise, across=across, **k)
    c = v3(put(0, sum(p[1] for p in prof) / len(prof), sum(p[0] for p in prof) / len(prof))); out = lambda p: v3(p) - c; D = span(0, 1, 160); P = [v3(f((1 + qb) / 2, v)) for v in D]; rows = [0]; i = 1
    while i < len(D) - 1:                                               # as far as the line stays within 1.3 mm and turns less than 24 degrees
        a, b = rows[-1], i + 1; ch = unit(P[b] - P[a]); far = max(float(np.linalg.norm((P[j] - P[a]) - ch * ch.dot(P[j] - P[a]))) for j in range(a + 1, b)); bend = float(unit(P[a + 1] - P[a]).dot(unit(P[b] - P[b - 1])))
        if far > .0013 or bend < cos(math.radians(24)): rows.append(i)
        i += 1
    vb = [D[i] for i in rows] + [1.]; sm = sorted({q for s_ in across for q in (s_ - .012, s_, s_ + .012)} | {(a + b) / 2 for a, b in zip(sorted(across), sorted(across)[1:]) if b - a > .036}); vm = sorted([v for v in vb if all(abs(v - q) > .011 for q in sm)] + sm); lo, hi = min(across, default=2) - .03, max(across, default=-1) + .03
    um = sorted({clamp(qb * (2 * (i + q) / pleats - 1), -qb, qb) for i in range(pleats) for q in (0, .11, .5, .89, 1)}) if pleats else [-qb, -qb * .92, -qb * .46, 0, qb * .46, qb * .92, qb]; um = [q for i, q in enumerate(um) if not i or q - um[i - 1] > 1e-6]; e = .9998 if pleats else 1.0002; um[0] = -qb * e; um[-1] = qb * e; ub = [lerp(qb, 1, t) for t in (0, .12, .32, .60, .82, .93, 1)]
    for us, vs, mat in ((um, vm, mm or m), (ub, vb, m), ([-q for q in ub[::-1]], vb, m)): L = [(q - us[0]) / (us[-1] - us[0]) for q in us]; sheet(lambda u, v, us=us, L=L: f(float(np.interp(u, L, us)), v), L, vs, out, mat, hem=False)
    if math.dist(prof[0], prof[-1]) > .004: A_ = [(q + 1) / 2 for q in sorted({*um, *ub, *[-q for q in ub]})]; sheet(lambda u, v: v3(f(2 * u - 1, 1)) * (1 - v) + v3(f(2 * u - 1, 0)) * v, A_, 1, out, m, hem=False)
    return f, qb, vb, out
def beside(f, q, v0, v1, vb, mat, out, **k):
    """a row of threads on a cushion(), flat on the leather at q"""
    S_ = [v for v in vb if v0 <= v <= v1]; P = [v3(f(q, v)) for v in S_]; nrm = lambda q, v: unit(np.cross(v3(f(q + .004, v)) - v3(f(q - .004, v)), v3(f(q, v + .004)) - v3(f(q, v - .004)))); w = math.copysign(1, sum(float(nrm(0, v).dot(out(v3(f(0, v))))) for v in S_)); N = [nrm(q, v) * w for v in S_]; sew(P, mat, out=lambda a: N[min(range(len(P)), key=lambda i: float(np.linalg.norm(P[i] - a)))], **k)
def piping(f, q, v0, v1, vb, out, mat, rad=.0042):
    """the cord in the seam of a cushion(): only the half that looks out, with the corners of the cushion"""
    sweep([v3(f(q, v)) for v in [v0, *[v for v in vb if v0 + .012 < v < v1 - .012], v1]], [(-rad * .6, -rad), (rad * .55, -rad * .75), (rad, 0), (rad * .55, rad * .75), (-rad * .6, rad)], mat, out=lambda i, p: out(p), sharp=100, caps=False)
def sew(path, mat, gap=.030, long=.018, out=(0, 1, 0), wide=.0012, up=.0018):
    """the threads of stitch() as flat strips: two triangles each"""
    P = [v3(p) for p in path]; L = [0.]
    for p, q in zip(P, P[1:]): L.append(L[-1] + float(np.linalg.norm(q - p)))
    A = lambda l: v3([np.interp(l, L, [p[i] for p in P]) for i in range(3)]); n = max(1, int(L[-1] / gap)); V = []; I = []; N = []
    for i in range(n):
        a, b = A((i + .5) / n * L[-1] - long / 2), A((i + .5) / n * L[-1] + long / 2); t = unit(b - a); o = v3(out(a) if callable(out) else out); o = unit(o - t * o.dot(t)); q = np.cross(o, t) * wide; e = o * (up + max(0., float((A((i + .5) / n * L[-1]) - (a + b) / 2).dot(o)))); k = len(V); V += [a - q + e, a + q + e, b + q + e, b - q + e]; N += [o] * 4; I += [[k, k + 2, k + 1], [k, k + 3, k + 2]]
        if np.cross(V[k + 2] - V[k], V[k + 1] - V[k]).dot(o) < 0: I[-2:] = [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    CAR._raw(np.array(V), np.array(N), I, mat)


def screw(p, axis='z', rad=.006, mat=None):
    """a round head with its slot"""
    mat = mat or M('metal', STEEL); s = -1 if axis[0] == '-' else 1; a = axis[-1]; e = {'x': (s, 0, 0), 'y': (0, s, 0), 'z': (0, 0, s)}[a]; rot = {'x': (0, 0, -90 * s), 'y': (0, 0, 0) if s > 0 else (180, 0, 0), 'z': (90 * s, 0, 0)}[a]
    lathe([(.0001, rad * .55), (rad * .6, rad * .5), (rad, rad * .12), (rad, 0)], p, mat, rot=rot, seg=9); q = v3(p) + v3(e) * rad * .52; box(tuple(rad * (.25 if abs(e[i]) else (1.5 if i == (1 if a != 'y' else 0) else .3)) for i in range(3)), q, M('matte', '#141210'), r=0)


def cover(s, which, L, cr=None, us=(), vs=(), liner='#6d6470', pads=True, col=None, step=.14, rib=.055):
    """a flat lid with pressed shapes: cr(x, z) is added to its height, us and vs are lines (x and z) the shapes need. Below it the pressed frame, sound proofing between the ribs, hinges, a catch, the notch for the stay"""
    S0 = s.S[which]; a, b = L['z0'] + .005, L['z1'] - .005; W = lambda z: s.hx(z) - .006; cr = cr or (lambda x, z: 0.); wm = W((a + b) / 2)
    def f(u, v): z = lerp(a, b, v); x = (1 - 2 * u) * W(z); return [x, s.top(x, z) + .002 + cr(x, z), z]
    thin = lambda l, keep: sorted({*[q for q in l if all(abs(q - k) > .004 for k in keep)], *keep})
    U = thin([(q + 1) / 2 for q in (-1, -.985, -.93, -.8, -.62, -.42, -.2, 0, .2, .42, .62, .8, .93, .985, 1)], [clamp((1 - x / wm) / 2) for x in us]); n = max(4, math.ceil((b - a) / step)); Vv = thin([0, .015, .06, *span(0, 1, n), .94, .985, 1], [clamp((z - a) / (b - a)) for z in vs])
    with at(which):
        sheet(f, U, Vv, (0, 1, 0), M('paint', col or '#ffffff', which), r=.0035, deep=.016, back=M('matte', liner)); P = lambda q, w, d=.030: (lambda x, z: (x, s.top(x, z) - d + min(0, cr(x, z)), z))(q * W(lerp(a, b, w)), lerp(a, b, w)); rr = [(-.0150, -rib / 2), (.006, -rib / 2), (.010, -rib * .30), (.010, rib * .30), (.006, rib / 2), (-.0150, rib / 2)]; I = M('matte', shade(liner, .90)); low_ = [(p + .003, q) for p, q in rr]; low2 = [(p + .006, q) for p, q in rr]; hw_ = .03 if S0['hinge']['at'][2] < 0 else .97
        for w, k_ in ((.05, 10), (.95, 27)): sweep([P(q, w) for q in span(-.92, .92, k_)], rr, I, out=(0, -1, 0))
        with half():
            sweep([P(.90, w, .0335) for w in span(.05, .95, 8)], rr, I, out=(0, -1, 0)); sweep([P(lerp(.12, .78, t), lerp(.10, .90, t), .030) for t in span(0, 1, 14)], low_, I, out=(0, -1, 0)); sweep([P(lerp(.10, .84, t), lerp(.90, .52, t), .030) for t in span(0, 1, 10)], low2, I, out=(0, -1, 0))
            if pads: [sheet(lambda u, v: (lambda q, w: P(q, w, .023 + .006 * sin(u * PI) * sin(v * PI)))(lerp(lerp(A[0][0], A[1][0], v), lerp(A[0][1], A[1][1], v), u), lerp(A[2][0], A[2][1], v)), 6, 4, (0, -1, 0), M('cloth', '#2f2b2a'), r=.004, deep=.006) for A in (((.36, .84), (.80, .84), (.10, .44)), ((.02, .12), (.02, .60), (.18, .80)))]
            p = P(.72, hw_, .040); box((.044, .018, .10), p, M('part', '#5c5148'), r=.004); cyl(.010, .056, (p[0], p[1] - .004, p[2] - .044 * (1 if hw_ < .5 else -1)), M('metal', STEEL), 'x', seg=10)
            for k in (-.012, .012): bolt((p[0] + k, p[1] - .010, p[2] + .02), M('metal', '#8b867c'), .006)
        p = P(0, 1 - hw_, .042); box((.062, .030, .026), p, M('metal', STEEL), r=.004); tube([(p[0] - .014, p[1] - .012, p[2]), (p[0] - .014, p[1] - .040, p[2]), (p[0] + .014, p[1] - .040, p[2]), (p[0] + .014, p[1] - .012, p[2])], .004, M('metal', STEEL), seg=6, res=2); lathe([(.010, 0), (.012, .003), (.006, .004)], P(.52, .5, .0165), M('rubber', RUBBER), rot=(180, 0, 0), seg=10)
    return f


def door2(s, slot, inner, card, handle, frame_mat=None, step=.14):
    """a left door like that of car.py, but its lining is drawn by card(z0, z1, inner): inner(z, y, o) = how far out the lining is, o metres nearer to the driver"""
    d = next(q for q in s.doors[slot[-1]] if q['slot'] == slot); z0, z1 = d['z0'] + .005, d['z1'] - .005; y1 = d['top'] - .012; zF = lambda y: min(z1 - .010, s.zA(y) - .078); zE = lambda y: max(z0 + .010, s.zR(y) + .08)
    with at(slot):
        flank(s, slot, z0, z1, back=None, deep=.034, step=step); card(z0, z1, inner); handle(z0, z1); FR = frame_mat or PAINT(name='frame')
        for y in (s.sill + .13, s.belt - .13):                           # hinges
            box((.030, .062, .034), (s.hw(z1, y) - .040, y, z1 + .004), M('part', '#5c5148'), r=.004); cyl(.008, .075, (s.hw(z1, y) - .036, y, z1 + .018), M('metal', '#7f786c'), seg=8); [screw((s.hw(z1, y) - .024, y + k, z1 + .006), 'x', .006) for k in (-.018, .018)]
        X = lambda z, y: s.up(z, y) - .014; yb = lambda z: s.ft(z) - .025; pts = [(X(zF(y), y), y, zF(y)) for y in span(yb(z1), y1 - .035, 4)]; za, ze = zF(y1), zE(y1); pts += [(X(za - .012, y1 - .010), y1 - .010, za - .012), (X(za - .045, y1), y1, za - .045), (X((za + ze) / 2, y1 + .003), y1 + .003, (za + ze) / 2), (X(ze + .045, y1), y1, ze + .045), (X(ze + .012, y1 - .010), y1 - .010, ze + .012)] + [(X(zE(y), y), y, zE(y)) for y in span(y1 - .035, yb(z0), 4)]
        sweep(pts, round_rect(.026, .034, .009, 2), FR); mid_ = v3([0, (s.belt + y1) / 2, (za + ze) / 2]); inw = [p + unit(v3([0, *(mid_ - v3(p))[1:]])) * .0165 for p in map(v3, pts)]; sweep(inw, round_rect(.0155, .012, .003, 1), M('rubber', RUBBER))
        for o in (.006, -.034): sweep([(s.hw(z, s.belt) - .040 + o, s.ft(z) + .003, z) for z in span(z0 + .02, z1 - .02, 4)], round_rect(.008, .012, .003, 1), M('rubber', RUBBER))      # the slot the glass goes into


def lining(s, liner='#2f2b33'):
    """the inner side of the roof over the doors, which roofpanel() leaves open"""
    with half(): skin(lambda u, v: v3(s.roof(lerp(1, .966, v), lerp(.005, .995, u))) - v3([.007, .001 + .012 * v, 0]), 12, [0, .02, .06, .15, .3, .5, .75, 1], (-1, -.6, 0), M('matte', shade(liner, .9)))
    with half(): za = s.zA(s.yg + .012); zz = s.zR(s.yg) + .02; sweep([(s.up(z, s.yg) - .024 - o, s.yg + .010 - d, z) for z, o, d in ((za + .012, 0, .008), (za - .030, 0, .004), (za - .10, .002, 0), (lerp(za, zz, .5), .002, 0), (zz, .002, 0))], round_rect(.044, .038, .012, 2), PAINT())      # the rail over the doors, from post to post


def vent(x, y, z, w, h, n=4, tilt=20, dark='#17151a'):
    """an outlet in a dashboard, z: the face it sits on. Blades, stops, a small wheel beside them"""
    DK = M('plastic', dark); box((w + .014, h + .014, .010), (x, y, z), DK, r=.004, seg=2); box((w, h, .003), (x, y, z - .0045), M('matte', '#060506'), r=0); [box((w, .0028, .010), (x, y + (i - (n - 1) / 2) * h / n, z - .009), M('plastic', '#443e4a'), (tilt, 0, 0), r=0) for i in range(n)]
    [box((.0028, h, .006), (x + k * w / 3, y, z - .007), M('plastic', '#38323e'), r=0) for k in (-1, 0, 1)]; box((.012, .009, .010), (x, y, z - .015), M('plastic', '#cfc6b4'), r=.002); lathe([(.006, 0), (.006, .008), (.001, .009)], (x + w / 2 + .001, y, z - .002), DK, '-z', seg=10)


# ------------------------------------------------------------------ the inside of the Shiv: ivory hide with aubergine piping
IVORY, NIGHT, THREAD = '#d9cfbd', '#27232c', '#7a4f9c'
def shiv_dash(s, *_, **__):
    """a flat shelf with a knife edge, a tower in the middle that runs down to the gear stick, an ivory roll for the knees and a rail to hold on to"""
    c = s.c; X0, a, b, W, (Y0, Z0, st, ct) = cluster(c); TOP, IV, DK = M('leather', NIGHT), M('leather', IVORY), M('plastic', '#17151a'); CH, TH = M('metal', CHROME), M('plastic', THREAD); H = min(s.up(.62, s.belt), s.up(.62, .72)) - .038; w = .165
    def hollow(p): x, y, z = p; d = (y - Y0) * st - (z - Z0) * ct + .016; k = (1 - smooth(a + .010, a + .040, abs(x - X0))) * smooth(Y0 - (b + .05) * ct, Y0 - (b + .01) * ct, y); return (x, y - st * max(0, d) * k, z + ct * max(0, d) * k)
    def across(P, x0, x1, xs, m, out=(0, .5, -.7), r=.003, deep=.010, hole=None, hol=True, fine=()):
        n = len(P) - 1; ys, zs = [p[1] for p in P], [p[0] for p in P]; T = lambda y: float(np.interp(-y, [-q for q in ys], range(n + 1))) / n; vs = sorted({*[i / n for i in range(n + 1)], *fine}); h = None; us = sorted({0., 1., *[(x - x0) / (x1 - x0) for x in xs if x0 < x < x1]})
        if hole: h = ((hole[0] - x0) / (x1 - x0), (hole[1] - x0) / (x1 - x0), T(hole[3]), T(hole[2])); us = sorted({*[u for u in us if min(abs(u - q) for q in h[:2]) > .01], *h[:2]}); vs = sorted({*[v for v in vs if min(abs(v - q) for q in h[2:]) > .01], *h[2:]})
        f = lambda u, v: (hollow if hol else tuple)((lerp(x0, x1, u), float(np.interp(v * n, range(n + 1), ys)), float(np.interp(v * n, range(n + 1), zs)))); sheet(f, us, vs, out, m, r=r, deep=deep, hole=h); return lambda x, y, o=0.: v3([x, y, float(np.interp(-y, [-q for q in ys], zs)) - o])
    XS = [*span(-H, H, 22), *[X0 + k * (a + o) for k in (1, -1) for o in (.0, .010, .020, .030, .040)]]
    across([(.846, .640), (.80, .666), (.74, .690), (.66, .7015), (.60, .7025), (.572, .699), (.558, .690), (.552, .676), (.558, .663), (.574, .655)], -H, H, XS, TOP, (0, 1, -.4), r=.004)
    for z, y in ((.600, .7027), (.5555, .686)): sew([(x, y, z) for x in (-H + .02, X0 - a - .040)], TH, out=(0, 1, -.5))
    # on the passenger's side: a hollow lined with hide, the rail before it, and the roll with the glove box
    for x0, x1 in ((-H, -w), (w, H)):
        across([(.578, .657), (.600, .650), (.604, .640), (.604, .594), (.600, .588)], x0, x1, XS, M('leather', '#3a3344'), (0, 0, -1))
        dr = x0 > 0; roll = [(.604, .589), (.572, .584), (.556, .572), (.550, .554), (.551, .532), (.560, .512), (.580, .499), (.64, .493)] if not dr else [(.640, .584), (.606, .580), (.590, .566), (.584, .548), (.586, .528), (.596, .510), (.616, .499), (.67, .493)]; R_ = across(roll, x0, x1, span(-H, H, 14), IV, (0, 0, -1), hol=False, fine=[(i + .5) / 7 for i in range(7)]); skin(lambda u, v: [lerp(x0, x1, u), .486, lerp(.63, .85, v)], 2, 1, (0, -1, 0), M('matte', '#1d1a20'))
        sew([R_(x, .5755, .0012) for x in span(x0 + .012, x1 - .012, 4)], TH, out=(0, .4, -1)); sew([R_(x, .515, .0012) for x in span(x0 + .012, x1 - .012, 4)], TH, out=(0, -.4, -1))
        if not dr:
            for x in (-.30, -.66): sweep([R_(x, y, .0008) for y in (.572, .563, .554, .543, .532, .522, .514)], round_rect(.003, .0035, .001, 1), M('matte', '#171419'), out=(0, 0, -1))
            lathe([(.001, .010), (.010, .009), (.013, .004), (.014, 0)], R_(-.34, .545), CH, '-z', seg=16); box((.0025, .010, .002), R_(-.34, .545, .0105), DK, r=0); letters('Shiv', R_(-.575, .542, .002), .034, CH, (0, 180, 0), .0016, shear=.35)
            tube([(-.215, .620, .606), (-.222, .621, .575), (-.250, .622, .560), (-.43, .623, .556), (-.61, .622, .560), (-.638, .621, .575), (-.645, .620, .606)], .0095, CH, seg=10, res=3); tube([(-.275, .6222, .5575), (-.43, .623, .5548), (-.585, .6222, .5575)], .0148, IV, seg=12, res=6); sew([(x, .6225, .5455) for x in span(-.28, -.58, 4)], TH, out=(0, 0, -1))
            for x in (-.215, -.645): lathe([(.018, 0), (.017, .004), (.010, .006)], (x, .620, .6035), CH, '-z', seg=16)
    vent(-H + .066, .622, .600, .070, .044); vent(H - .058, .622, .600, .058, .044)
    # the tower
    tow = [(.590, .660), (.552, .655), (.541, .646), (.540, .632), (.540, .575), (.540, .520), (.538, .504), (.528, .490), (.500, .463), (.484, .450), (.478, .436), (.478, .240)]; ry = .605; across(tow, -w, w, [-.150, 0, .150, .06, -.06], M('leather', '#322c39'), (0, .4, -1), r=.006, deep=.016, hol=False, hole=(-.0985, .0985, ry - .0345, ry + .0345)); radio_slot(0, ry, .539, bezel=M('plastic', '#0f0e11'))
    with half(): n = len(tow); mesh([(w - .001, y, z) for z, y in tow] + [(w - .001, y, .66 if y > .47 else .80) for z, y in tow], [[n + i, n + i + 1, i + 1, i] for i in range(n - 1)], M('leather', '#2b2631'), 25); sew([(w - .012, y, z - .0012) for z, y in tow[2:7]], TH, out=(0, 0, -1)); sew([(w - .012, y + .001, z - .001) for z, y in tow[7:10]], TH, out=(0, 1, -1))
    for k in (1, -1): vent(k * .073, .545, .538, .116, .032, 3)
    for i in range(5):                                                   # rockers on the slope, each with its colour and its small lamp
        p = v3([(i - 2) * .054, .4765, .514]); box((.044, .034, .010), p, DK, (-46, 0, 0), r=.003, seg=2); box((.034, .024, .012), p + v3([0, .004, -.004]), M('plastic', ('#d9cfbd', '#d9cfbd', '#c23a2a', '#d9cfbd', '#3a3344')[i]), (-46 + (9 if i % 2 else -9), 0, 0), r=.003, seg=2); ball(.0028, p + v3([.012, .0140, .0065]), M('plastic', ('#5fa04a', '#c98a34', '#c23a2a', '#c98a34', '#5fa04a')[i]), seg=6)
    binnacle(s, '#2b2631', kind='leather', lip=.030); sew([W((a + .008) * t, b + .0055, -.012) for t in span(-.80, .80, 12)], TH, out=(0, 1, 0))


def shiv_seat(s):
    """hide in rolls across, high cheeks, the head rest grows out of the back; a hard shell behind"""
    slot = 'seatL'; w, h, d = s.S[slot]['size']; x0, _, z0 = s.S[slot]['at']; fl = s.floor + .010; V, V2, IR, ST = M('leather', IVORY), M('leather', '#cbbfa9'), M('part', IRON), M('metal', STEEL); PP = M('plastic', THREAD); SH = M('plastic', '#221f27')
    def rotp(p, c, a): a = math.radians(a); return (c[0] + p[0], c[1] + p[1] * cos(a) - p[2] * sin(a), c[2] + p[1] * sin(a) + p[2] * cos(a))
    c0 = (x0, fl + .092, z0 + .045); on1 = lambda x, y, z: rotp((x, y, z), c0, -6); c1 = (x0, fl + .115, z0 - .175); on2 = lambda x, y, z: rotp((x, y, z), c1, -15)
    with at(slot):
        f1, q1, r1, o1 = cushion([(-.27, -.050), (-.28, .0), (-.262, .034), (-.20, .036), (-.05, .030), (.08, .034), (.18, .048), (.235, .044), (.262, .018), (.266, -.015), (.250, -.052), (.22, -.066)], w * .98, on1, V, V2, 0, w * .19, .046, across=(.36, .43, .50, .57, .64, .71), q0=.24, q1=.90, groove=.010)
        f2, q2, r2, o2 = cushion([(.018, -.01), (.050, .03), (.064, .10), (.060, .20), (.050, .32), (.044, .41), (.040, .455), (.044, .49), (.046, .525), (.036, .560), (.010, .578), (-.016, .566), (-.026, .53), (-.030, .45), (-.034, .30), (-.036, .12), (-.030, .0), (-.01, -.018)], w * .96, lambda x, y, z: on2(x * (1 - .30 * smooth(.38, .50, y)), y, z - .006 * smooth(.40, .52, y)), V, V2, 0, w * .19, .050, across=(.085, .125, .165, .205, .245, .285, .325, .44), q0=.05, q1=.42, groove=.010)
        for f_, q_, a_, b_, r_, o_ in ((f1, q1, .22, .92, r1, o1), (f2, q2, .045, .455, r2, o2)):
            for k in (1, -1): piping(f_, k * q_, a_, b_, r_, o_, PP); beside(f_, k * lerp(q_, 1, .12), a_, b_, r_, PP, o_, up=.0014, wide=.0005)
        # shell, rails, lever, and the hinge covers
        sheet(lambda u, v: on2((u - .5) * w * (.90 - .30 * smooth(.66, .92, v)), lerp(-.03, .545, v), -.050 - .010 * (1 - abs(2 * u - 1) ** 4) * sin(v * PI) + .012 * abs(2 * u - 1) ** 6), [0, .02, .1, .3, .5, .7, .9, .98, 1], [0, .03, .2, .5, .66, .74, .82, .92, .98, 1], (0, 0, -1), SH, r=.008, deep=.012); [sheet(lambda u, v, i=i: on2((u - .5) * w * .56, .16 + i * .10 + v * .055, -.0605 - .010 * sin(v * PI)), 4, 3, (0, 0, -1), M('plastic', '#312c38'), r=.003, deep=.008) for i in range(3)]
        sweep([on1(k * w * .475, -.034, z) for k, z in ((1, -.26), (1, .20), (.96, .249), (-.96, .249), (-1, .20), (-1, -.26))], round_rect(.018, .050, .006, 2), SH, out=lambda i, p: (p[0] - x0, 0, 0) if i in (0, 5) else (p[0] - x0, 0, p[2] - z0))
        for k in (1, -1):
            box((.030, .014, .56), (x0 + k * w * .34, fl + .006, z0), IR, r=.003); box((.020, .014, .44), (x0 + k * w * .34, fl + .0185, z0 + .01), ST, r=.002); [box((.024, .040, .050), (x0 + k * w * .34, fl + .030, z0 + z), IR, r=.004) for z in (-.16, .19)]; [bolt((x0 + k * w * .34, fl + .013, z0 + z), ST, .007) for z in (-.26, .26)]
            m_ = (v3(on1(k * w * .475, -.01, -.235)) + v3(on2(k * w * .475, .05, -.01))) / 2; pad((.024, .13, .11), m_, SH, (-16, 0, 0), r=.45, n=2); lathe([(.001, .010), (.024, .008), (.028, 0)], m_ + v3([k * .011, 0, 0]), M('plastic', '#37313f'), rot=(0, 0, -90 * k), seg=12)
        box((w * .70, .014, .020), (x0, fl + .036, z0 + .19), IR, r=.003); box((w * .70, .014, .020), (x0, fl + .036, z0 - .16), IR, r=.003); tube([(x0 - .06, fl + .036, z0 + .20), (x0 - .06, fl + .030, z0 + .285), (x0 + .06, fl + .030, z0 + .285), (x0 + .06, fl + .036, z0 + .20)], .006, ST, seg=6, res=2)
        p = v3([x0 - w / 2 + .035, fl + .06, z0 - .13]); BK = M('plastic', '#1c1a19'); rod(p, p + v3([-.004, .115, .02]), .0065, BK, 7); box((.020, .060, .036), p + v3([-.004, .140, .026]), BK, (10, 0, 0), r=.006, seg=2); box((.012, .006, .022), p + v3([-.004, .1705, .032]), M('plastic', '#a8302a'), (10, 0, 0), r=.001)


@car
def shiv():
    """a doorstop on wheels, about 1984: one folded sheet, crests over the front wheels, blades along the doors into the air intakes, slats over the engine between two flying buttresses, a wing on stalks, ivory hide inside"""
    low = .2; ND = curve([(0, .06), (.18, .12), (.42, .158), (.60, .164), (.82, .160), (.93, .128), (.982, .062), (1, 0)]); TD = curve([(0, .10), (.2, .140), (.35, .128), (.62, .108), (.90, .088), (.972, .046), (1, 0)])
    box_ = dict(plan=[[-1.83, .885], [-1.2, .94], [-.3, .92], [.8, .9], [1.35, .885], [1.83, .848]], topF=[[.82, .668], [1.30, .622], [1.83, .530]], nose=[[ND(v), v] for v in (1, .982, .93, .82, .6, .42, .18, 0)], tail=[[TD(v), v] for v in (1, .972, .9, .62, .35, .2, 0)], np=15, nm=3.2)
    s = Form('shiv', corner=.060, round=.45, flare=0, roll=3.2, drop=.035, gutter=.108, roofE=.50, roofP=5, roofQ=2.4, roofR=.0, bowR=.012, bowF=.035, bowG=.045, arch=.045, **box_); s.trim, s.trim2 = NIGHT, IVORY
    s.swage = [(lambda z: min(.676, s.tF(z) - .050 if z > .82 else 1.), .010, .075), (.345, 0, .02), (.625, 0, .02)]      # the fold along the shoulder; the other two only ask for lines where the intake has its edges
    c = s.c; H = s.H; d = s.doors['L'][0]; fa, ra = s.arches; BLK = M('matte', '#1b191d'); PL = M('plastic', '#211e25'); CH, ST = M('metal', CHROME), M('metal', STEEL); COAL = M('matte', '#0b0a0c')
    # the crest over the front wheel: the wing rises there, and comes down again to the lid. A soft hump in the middle hides the radiator
    B = lambda z: .092 * max(0., cos(clamp(abs(z - fa[0]) / .47) * PI / 2)) ** 1.1; ys0, top0 = s.ys, s.top; s.ys = lambda z: ys0(z) + B(z); hump = lambda x, z: .060 * smooth(1.15, 1.70, z) * (1 - smooth(.33, .47, abs(x)))
    def edge(z, a): x, y = Form.edge(s, z, a); return x, y - B(z) * smooth(.30, 1., a)
    def top(x, z):
        h = s.hx(z)
        if abs(x) <= h: return top0(x, z) + hump(x, z)
        w = max(s.xt(z) - h, .01); a = clamp((abs(x) - h) / w); return max(ys0(z), top0(x, z) - B(z) * smooth(.75, 0., a) * .9)
    s.edge, s.top = edge, top
    wide = lambda z, y, a: .062 * max(0., 1 - max(0., math.hypot(z - a[0], max(0, y - a[1])) - a[2]) / .11) ** 1.5 * (1 if math.hypot(z - a[0], max(0, y - a[1])) > a[2] - .02 else 0)      # the wings swell over the fat tyres
    # the air intake: a hollow that starts in the door and gets deeper all the way to its wall before the rear wheel
    ZI = -.735; deepAt = lambda z: .082 * smooth(.42, -.58, z) * smooth(ZI - .010, ZI + .010, z); inlet = lambda z, y: deepAt(z) * smooth(.339, .3515, y) * smooth(.631, .6185, y)
    s.more = lambda z, y: max(wide(z, y, fa), wide(z, y, ra)) - inlet(z, y); full = lambda z, y: s.hw(z, y) + inlet(z, y); cols0 = s.cols
    def cols(z0, z1, step=.13): l = cols0(z0, z1, step); k = [z for z in (ZI - .011, ZI + .011) if z0 < z < z1]; return sorted([z for z in l if all(abs(z - q) > .018 for q in k)] + k)
    s.cols = cols

    ends(s, nose=False, tail=False); roofpanel(s, liner='#38323d', gutter=False); lining(s, '#38323d'); underside(s); screen(s, 'windscreen', belly=.006, chrome=False); wipers(s, 1, col='#26242a')
    # ---- front and rear panel, both with a deep trough from side to side that holds lamps and slats
    def endpanel(name, D, dir, ze, y0, y1, qe, depth, split):
        def raw(q, y, t=None): x0 = q * s.xt(ze); t = s.top(x0, ze) if t is None else t; return [q * s.hw(ze, min(y, s.ys(ze))), y, ze + dir * D(clamp((y - low) / (t - low))) * (1 - abs(q) ** 15) ** (1 / 3.2)]
        pk = lambda q, y: depth * smooth(qe, qe - .012, abs(q)) * smooth(y0, y0 + .008, y) * smooth(y1, y1 - .008, y)
        def f(u, v):
            q = (u * 2 - 1) * dir; t = s.top(q * s.xt(ze), ze); m = min(split, t - .004); y = lerp(low, m, v / .8) if v <= .8 else lerp(m, t, (v - .8) / .2); p = raw(q, y, t); p[2] -= dir * pk(q, y); return p
        U = sorted({(q * k + 1) / 2 for k in (1, -1) for q in (0, .15, .3, .45, .6, .72, .82, .89, qe - .013, qe + .001, *[e for e in (.945, .97, .985, .995) if e > qe + .006], 1)}); Y = [low, low + .02, low + .06, y0 - .04, y0 - .001, y0 + .009, (y0 + y1) / 2, y1 - .009, y1 + .001]; Vs = sorted({(y - low) / (split - low) * .8 for y in Y if y < split} | {.8, .85, .9, .95, .98, 1.})
        sheet(f, U, Vs, (0, .3, dir), M('paint', lambda p, n: '#121014' if pk(p[0] / s.hw(ze, min(p[1], s.ys(ze))), p[1]) > depth * .5 else '#ffffff', name), back=M('matte', PRIMER), deep=.016)
        sheet(lambda u, v: [(u * 2 - 1) * s.hw(ze, low) * .965, lerp(s.clear + .05, low + .012, v), ze + dir * (.018 * (1 - (u * 2 - 1) ** 4) - .025 - .03 * (1 - v))], [(q + 1) / 2 for q in (-.995, -.93, -.68, -.2, .2, .68, .93, .995)], 2, (0, 0, dir), M('matte', '#2b2725'), deep=.02)
        return lambda x, y, o=0.: v3(raw(clamp(x / s.hw(ze, min(y, s.ys(ze))), -1, 1), y)) + v3([0, 0, dir * o])
    N = endpanel('nose', ND, 1, s.zf, .386, .514, .957, .055, .517); T = endpanel('tail', TD, -1, s.zr, .478, .742, .945, .060, .752)
    with half():
        for ze, e in ((s.zf, 1), (s.zr, -1)): box((.045, .050, .150), (.50, low + .004, ze + e * .045), M('part', IRON), r=.004)      # brackets of the aprons
        for z in (s.zw - .27, s.zw - .43): pad((.026, .016, .040), (s.up(z, s.yg) - .030, s.yg - .012, z), M('plastic', '#17151a'), r=.4)      # the strap one holds on to, under the rail of the roof
        tube([(s.up(z, s.yg) - .032 - .016 * a, s.yg - .016 - .030 * a, z) for z, a in ((s.zw - .27, 0), (s.zw - .30, 1), (s.zw - .40, 1), (s.zw - .43, 0))], .0085, M('leather', IVORY), seg=8, res=3)
    # the grille: a net far back, five blades before it, posts, the badge on a shield
    G0 = lambda x, y, o=0.: N(x, y, -.050 + o)
    for i in range(-15, 16): x = i * .0365; sweep([G0(x, .393, .004), G0(x, .507, .004)], [(-.0012, -.0012), (.0012, 0), (-.0012, .0012)], M('metal', '#5d5a60'), out=(0, 0, 1), caps=False)
    for i in range(5): y = .4085 + i * .0206; sweep([N(x, y, -.014) for x in span(-.572, .572, 14)], [(-.016, -.0015), (.004, -.0052), (.0095, -.0040), (.0115, 0), (.0095, .0036), (.004, .0040), (-.016, .0025)], PL, out=(0, -.12, 1), sharp=50)
    for x in (-.42, -.21, .21, .42): sweep([N(x, y, -.030) for y in (.390, .45, .510)], round_rect(.040, .008, .003, 1), PL, out=(0, 0, 1))
    sheet(lambda u, v: N((u - .5) * (.080 - .030 * (1 - v) ** 2), lerp(.400, .500, v), .004 + .006 * sin(u * PI)), 6, 6, (0, 0, 1), CH, r=.004, deep=.020); sheet(lambda u, v: N((u - .5) * (.062 - .024 * (1 - v) ** 2), lerp(.410, .491, v), .0070 + .006 * sin(u * PI)), 6, 6, (0, 0, 1), M('plastic', '#4a2a66'), r=.002, deep=.004); plate([(-.020, .026), (.020, .026), (.006, .0), (.004, -.034), (-.004, -.034), (-.008, .008)], .004, N(0, .452, .0145), CH, (-6, 0, 0), r=.001)
    letters('Shiv', N(-.315, .4495, .003), .062, CH, (-4, 0, 0), .003, shear=.35)
    def over(x, z):                                                      # how high the sheet of the wing really is at x
        if x <= s.hx(z): return s.top(x, z)
        a, b = 0., 1.
        for _ in range(12): m = (a + b) / 2; a, b = (m, b) if s.edge(z, m)[0] > x else (a, m)
        return s.edge(z, a)[1]
    def blades(z0, z1, name, n):                                         # along the side, over the intake: they carry on from the door into the quarter panel
        for y in (.392, .4385, .485, .5315, .578):
            def sec(z): o, i = full(z, y) + .003, s.hw(z, y) - .004; h = .0035 + .0075 * deepAt(z) / .082; return [(i, y - h, z), (o - .012, y - h, z), (o - .003, y - h * .55, z), (o, y + h * .05, z), (o - .004, y + h * .7, z), (o - .014, y + h, z), (i, y + h * 1.1, z)]
            loft([sec(z) for z in span(z0, z1, n)], PAINT(name=name), sharp=50)
    strip = lambda z0, z1, n: sweep([(full(z, .255) + .001, .255, z) for z in span(z0, z1, n)], [(-.006, -.017), (.005, -.014), (.009, -.004), (.009, .006), (.004, .015), (-.006, .017)], PL, sharp=45)      # black rubber low on the side
    with half():
        flank(s, 'fenderL', d['z1'], s.zf, step=.165); flank(s, 'quarterL', s.zr, d['z0'], step=.165); rocker(s, ra[0] + ra[2] - .03, fa[0] - fa[2] + .03); pillarA(s, w=.044, d=.070)
        for a, xi in ((fa, .60), (ra, .60)):                            # wheel houses that stay under the lids
            az, ay, r = a; Y = lambda x, t: min(ay + sin(t) * r, over(x, az + cos(t) * r) - .026); xo = lambda t: s.hw(az + cos(t) * r, ay + sin(t) * r) - .010; base = max(0, s.clear - .02); Q = lambda u, v: (lambda x: [x, max(base, Y(x, u * PI)), az + cos(u * PI) * r])(lerp(xi, xo(u * PI), v))
            skin(Q, 16, 4, lambda p: (0, ay - p[1], az - p[2]), M('matte', '#2a2628')); skin(lambda u, v: (lambda p: [p[0], p[1] + .005, p[2]])(Q(u, v)), 16, 4, lambda p: (0, p[1] - ay, p[2] - az), M('matte', PRIMER))
            for e, m in ((1, '#2a2628'), (-1, PRIMER)): skin(lambda u, v, e=e: [xi - .002 * (1 - e), lerp(base, max(base, Y(xi, u * PI)), v), az + cos(u * PI) * r], 16, 1, (e, 0, 0), M('matte', m))
            t0 = math.asin(clamp((s.sill - ay) / r, -1, 1)); sweep([(s.hw(az + cos(t) * r, ay + sin(t) * r) - .002, ay + sin(t) * r, az + cos(t) * r) for t in span(t0, PI - t0, 24)], [(.012 * x, .013 * y) for x, y in ((-.7, -.9), (.5, -.9), (.9, -.4), (.9, .3), (.4, .8), (-.7, 1.))], PAINT(), sharp=60)
        jamb(s, d['z0'] - .03, w=.05); jamb(s, d['z1'] + .032, w=.05); post(s, lambda y: s.zR(y) - .004, lambda y: max(d['z0'] - .004, s.zR(y) + .085), s.ft(d['z0']) - .03, s.yg + .004, mat=PL)
        blades(ZI + .012, d['z0'] - .010, 'quarterL', 5); strip(d['z1'] + .006, fa[0] - fa[2] - .012, 2); strip(ra[0] + ra[2] + .012, d['z0'] - .006, 3)
        skin(lambda u, v: (lambda z, y: [s.hw(z, y) + .005, y, z])(lerp(ZI + .013, -.50, u), lerp(.354, .616, v)), 10, 4, (1, 0, 0), COAL)
        for i in range(9): z = ZI + .024 + i * .0245; sweep([(s.hw(z, y) + .008, y, z) for y in (.354, .485, .616)], [(-.006, -.002), (.004, -.0015), (.004, .0015), (-.006, .002)], M('plastic', '#38333d'))
        # flying buttress: from the edge of the roof down to the tail, with three gills in it
        yt = lambda z: lerp(s.ft(z) + .012, s.yg + .012, smooth(-1.70, -.50, z) ** .85); z0, z1 = -1.62, -.505; xo = lambda z, y: s.up(z, max(y, s.belt)) - .0075; xi = lambda z: min(.728, xo(z, yt(z)) - .030) if z < -.68 else lerp(.728, xo(z, yt(z)) - .032, smooth(-.68, -.56, z)); us = span(0, 1, 12)
        sheet(lambda u, v: (lambda z: (lambda y: [xo(z, y), y, z])(lerp(ys0(z) - .004, yt(z), v)))(lerp(z1, z0, u)), us, [0, .3, .7, 1], (1, .1, 0), PAINT(), r=.006, deep=.010); skin(lambda u, v: (lambda z: [xi(z), lerp(s.ft(z) - .01, yt(z) - .001, v), z])(lerp(z1, z0, u)), us, 2, (-1, 0, 0), PAINT()); sheet(lambda u, v: (lambda z: [lerp(xo(z, yt(z)) - .001, xi(z) - .001, v), yt(z) + .0015, z])(lerp(z1, z0, u)), us, 1, (0, 1, 0), PAINT(), r=.004, deep=.008)
        FS = lambda z, v, o=0.: (lambda y: (xo(z, y) + o, y, z))(lerp(ys0(z) + .030, yt(z) - .030, v))
        for i in range(3): zz = -.655 - i * .052; loft([[FS(zz - a - .018 * v, v, o) for a, o in ((0, -.002), (0, .009), (.030, .0025), (.030, -.002))] for v in (0, .5, 1)], PL)
        for i in range(6):                                               # louvres over the front wheel, each a small scoop that looks backwards
            zz = 1.115 + i * .062; on_ = lambda z, a, o: (lambda p: [p[0] + o * .3, p[1] + o, z])(s.edge(z, a)); skin(lambda u, v: on_(zz - .004 + .018 * u, lerp(.86, .28, v), .0034), 1, 8, (0, 1, 0), COAL); sheet(lambda u, v: on_(zz + .046 * u, lerp(.90, .24, v), .0030 + .017 * (1 - u) ** 1.2 * (1 - abs(2 * v - 1) ** 6)), [0, .3, .7, 1], [0, .08, .3, .7, .92, 1], (.1, 1, 0), PAINT(), r=.0025, deep=.004)
        for z0_, z1_, y0_, y1_, col in ((1.665, 1.790, .420, .478, '#d08a30'), (-1.70, -1.80, .610, .690, '#8a2a20')):      # lamps on the corners: amber in front, red behind, ribbed, each in its frame
            P_ = lambda u, v, o: (lambda z, y: (s.hw(z, y) + o, y, z))(lerp(z0_, z1_, u), lerp(y0_, y1_, v)); sheet(lambda u, v: P_(u, v, .005 + .0016 * abs(sin(v * 6 * PI))), 2, 12, (1, 0, 0), M('plastic', col), r=.003, deep=.010); sweep([P_(u, v, .002) for u, v in ((0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1))], round_rect(.010, .007, .002, 1), PL, closed=True)
        # a black skirt with a step in it, plugs for the jack, flaps behind the wheels
        sweep([(s.hw(z, s.sill) + .004, s.sill + .010, z) for z in span(ra[0] + ra[2] + .02, fa[0] - fa[2] - .02, 8)], [(-.02, -.045), (.020, -.050), (.032, -.040), (.030, -.026), (.014, -.010), (.010, .016), (-.02, .024)], PL, sharp=40)
        for z in (-.62, .60): lathe([(.001, .005), (.013, .005), (.015, 0)], (s.hw(z, s.sill) + .0345, s.sill - .024, z), M('rubber', RUBBER), 'x', seg=12)
        for a in (fa, ra): zz = a[0] - a[2] - .012; sheet(lambda u, v: [lerp(.725, s.hw(zz, .24) - .004, u), lerp(.105, .245, v), zz - .018 * (1 - v)], 2, 3, (0, 0, -1), M('rubber', RUBBER), r=.002, deep=.006, back=M('rubber', RUBBER)); xe = s.hw(zz, .238) - .002; box((xe - .72, .024, .012), ((xe + .72) / 2, .238, zz + .002), ST, r=.002)
        # the sockets the lamps sit in, with their plug
        x, y, z = s.S['lampL']['at']; sweep([(x + a, y + b, z - .030) for a, b in round_rect(.200, .099, .014, 3)], [(-.003, -.070), (.004, -.070), (.004, .036), (.0015, .042), (-.003, .042)], PL, out=lambda i, p: (p[0] - x, p[1] - y, 0), closed=True, sharp=50); skin(lambda u, v: [x + (u - .5) * .194, y + (v - .5) * .094, z - .0665], 1, 1, (0, 0, 1), COAL); cyl(.016, .016, (x, y, z - .060), M('plastic', '#c9c0ae'), 'z', seg=10)
        # the stalks of the wing
        loft([[(.744 + a, y, z_ + b) for a, b in ((-.007, -.070 * k), (.007, -.070 * k), (.010, 0), (.006, .060 * k), (-.006, .060 * k), (-.010, 0))] for y, z_, k in ((.775, -1.742, 1.05), (.80, -1.752, .95), (.88, -1.835, .74), (.962, -1.915, .80), (.985, -1.930, .84))], PL, sharp=50); pad((.050, .016, .17), (.744, .808, -1.752), PL, r=.4, n=3)
    AF = [(.092, .001), (.085, .010), (.055, .0165), (.0, .0165), (-.050, .010), (-.090, .002), (-.092, -.002), (-.050, -.002), (.0, -.004), (.055, -.008), (.085, -.0065)]; Wg = lambda q: (.838 * q, .990 + .016 * (1 - q * q), -1.936 + .010 * q * q); loft([[(Wg(q)[0], Wg(q)[1] + b + a * -.10, Wg(q)[2] + a) for a, b in AF] for q in span(-1, 1, 12)], PAINT(), sharp=60)
    sweep([v3(Wg(q)) + v3([0, .0175, -.088]) for q in span(-1, 1, 12)], round_rect(.018, .006, .002, 1), PL, out=(0, 1, 0))
    for k in (1, -1): loft([[(k * (.838 + o), y + .985, z - 1.936) for y, z in ((-.045, .060), (.0, .108), (.030, .098), (.048, -.040), (.050, -.100), (.012, -.112), (-.034, -.060))] for o in (0, .011)], PL, sharp=50); [screw((k * .849, .985, -1.936 + z), 'x' if k > 0 else '-x', .006) for z in (-.05, .05)]
    P = lambda u, v, o: (lambda q: (Wg(q)[0], Wg(q)[1] + lerp(-.0035, .0095, v) + .008, Wg(q)[2] - .0935 - o))(lerp(-.17, .17, u)); sheet(lambda u, v: P(u, v, .004), 4, 1, (0, 0, -1), M('plastic', '#7c211b'), r=.002, deep=.008); skin(lambda u, v: P(lerp(.02, .98, u), v, .0055), 4, 1, (0, 0, -1), M('glow', '#ff7a5a', 'glow:stop'))      # a third brake lamp on its edge
    # the engine wall and the small upright rear window over it
    yw = .875; wall = lambda q, y, o=0.: [q * (s.up(s.zd, max(y, s.belt)) - .006), y, s.zR(y) - .010 * (1 - q * q) - o]; sheet(lambda u, v: wall(.996 - 1.992 * u, lerp(.765, yw + .006, v)), 6, 2, (0, 0, -1), PAINT(), deep=.02, back=M('plastic', s.trim)); lo_, hi, dr = edges(s, 'rearwindow'); screen(s, 'rearwindow', lambda q: v3(wall(q * .90, yw + .010, -.006)), lambda q: v3(hi(q * .96)), dr, belly=.0, chrome=False)
    # ---- the tail: three blocks of lamps a side in the trough, black slats before them, the name in the middle
    for k in (1, -1):
        for j, (x0, x1) in enumerate(((.625, .790), (.462, .612), (.335, .449))):
            Tz = lambda u, v, o: T(k * lerp(x0, x1, u), lerp(.502, .718, v), -.050 + o); sweep([Tz(u, v, .014) for u, v in ((0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5))], [(-.018, -.004), (.006, -.004), (.008, 0), (.006, .004), (-.018, .004)], M('metal', '#8f8b90'), out=(0, 0, -1), closed=True, sharp=50)
            for y0, y1, col, glow, name in (((0, 1, '#8c231c', '#ff3b26', 'glow:tail'),), ((0, 1, '#9c2a20', '#ff7a5a', 'glow:stop'),), ((0, .47, '#d9d5cc', None, None), (.53, 1, '#c8802c', None, None)))[j]:
                f_ = lambda u, v, o: Tz(lerp(.05, .95, u), lerp(y0 + .03, y1 - .03, v), .014 + o + .0035 * abs(sin(v * 4 * PI)) ** .7 + .004 * sin(u * PI)); sheet(lambda u, v: f_(u, v, 0), 2, 8, (0, 0, -1), M('plastic', col), r=.002, deep=.012)
                if glow: skin(lambda u, v: f_(lerp(.03, .97, u), lerp(.03, .97, v), .0040), 2, 4, (0, 0, -1), M('glow', glow, name))
            if j == 0: lathe([(.001, .003), (.018, .003), (.020, 0)], Tz(.5, .5, .018), M('plastic', '#b03a2a'), '-z', seg=16)      # a round reflector in the outer one
    for i in range(6): y = .4985 + i * .0425; sweep([T(x, y, -.010) for x in span(-.795, .795, 16)], [(-.020, -.004), (.004, -.0062), (.0105, -.0040), (.012, 0), (.0105, .0045), (.004, .0055), (-.020, .003)], PL, out=(0, .10, -1), sharp=50)
    for x in (-.80, -.618, -.4555, -.322, .322, .4555, .618, .80): sweep([T(x, y, -.030) for y in (.484, .61, .736)], round_rect(.050, .007, .002, 1), PL, out=(0, 0, -1))
    letters('SHIV', T(0, .612, .003), .115, CH, (3, 180, 0), .0055, space=1.35, fat=.0016); [box((.012, .012, .030), T(x, y, -.006), PL, r=.002) for x in (-.165, -.055, .055, .150) for y in (.590, .634)]
    number_plate(s, 'SHIV 84', y=.424, w=.27); box((.15, .072, .040), T(0, .4415, .008), M('part', IRON), r=.004); lathe([(.001, .006), (.010, .005), (.013, 0)], T(.16, .770, .001), CH, '-z', seg=14)      # and the lock of the engine lid
    # the boot in front: carpet, a jack under its strap
    skin(lambda u, v: [(1 - 2 * u) * .585, .225, lerp(.90, 1.74, v)], 2, 3, (0, 1, 0), M('cloth', '#322d34')); skin(lambda u, v: [(1 - 2 * u) * .585, .2215, lerp(.90, 1.74, v)], 2, 2, (0, -1, 0), M('part', '#2b272b'))
    pad((.10, .055, .30), (-.42, .252, 1.16), M('metal', '#8a3a2a'), (0, 8, 0), r=.2); rod((-.42, .285, 1.04), (-.42, .285, 1.28), .010, ST, 8); sweep([(-.52, .226, 1.16), (-.475, .280, 1.16), (-.42, .297, 1.16), (-.365, .280, 1.16), (-.32, .226, 1.16)], round_rect(.003, .026, .001, 1), M('cloth', '#1c1a1f'), out=(0, 1, 0))
    # two smoked panels in the roof, their rubber and their catches
    with half():
        RF = lambda a, b, o: (lambda p: (p[0], p[1] + o, p[2]))(s.roof(a, b)); sheet(lambda u, v: RF(lerp(.13, .885, u), lerp(.16, .86, v), .0055), [0, .03, .3, .6, .85, .97, 1], [0, .04, .3, .6, .96, 1], (0, 1, 0), M('metal', '#17151b'), r=.006, deep=.009); sweep([RF(a, b, .0090) for a, b in [(.13, .16), (.35, .16), (.6, .16), (.885, .16), (.885, .4), (.885, .62), (.885, .86), (.6, .86), (.35, .86), (.13, .86), (.13, .62), (.13, .4)]], round_rect(.008, .012, .003, 2), M('rubber', RUBBER), out=(0, 1, 0), closed=True)
        for b in (.24, .78): box((.030, .006, .018), RF(.20, b, .0078), ST, r=.002)

    # ---- the inside
    with instead(dashboard=shiv_dash, tube=lambda *a, **k: None): cabin(s, carpet='#3a3142', dashY=.70, tunnel=False, mat=False, shelf=False)
    zr, zf, fl = s.zd - .03, s.zc + .045, s.floor; C, HD, IV, TH = M('carpet', '#3a3142'), M('leather', NIGHT), M('leather', IVORY), M('plastic', THREAD)
    sweep([(0, fl - .02, z) for z in (zr + .02, zf - .10)], [(0, -.136), (.08, -.130), (.115, -.105), (.130, -.06), (.130, .06), (.115, .105), (.08, .130), (0, .136)], C, out=(0, 1, 0), sharp=60)
    for k in (1, -1):                                                    # carpets with a sewn edge, a rubber heel pad in the driver's
        z0, z1, x0, x1 = .180, .625, .165, .60; sheet(lambda u, v: [k * lerp(x0, x1, u), fl + .0145 + .003 * sin(u * PI) * sin(v * PI), lerp(z0, z1, v)], [0, .05, .5, .95, 1], [0, .04, .5, .96, 1], (0, 1, 0), M('carpet', '#54465f'), r=.004, deep=.007); tube([(k * lerp(x0, x1, a), fl + .016, lerp(z0, z1, b)) for a, b in ((.03, .025), (.97, .025), (.97, .975), (.03, .975))], .0045, TH, seg=6, res=1, smooth_=False, closed=True)
        if k > 0: sheet(lambda u, v: [lerp(.28, .50, u), fl + .0195 + .0025 * (abs((v * 7) % 1 - .5) < .25), lerp(.36, .55, v)], 1, [i / 28 for i in range(29)], (0, 1, 0), M('rubber', RUBBER), r=.002, deep=.004)
    with half():                                                         # the plate one steps over, with the name; the belt from its reel over the post to the floor
        sheet(lambda u, v: (lambda z: [s.hw(z, s.sill) - .018 - .062 * u, s.sill + .010 + .002 * (.2 < v < .8), z])(lerp(d['z0'] + .06, d['z1'] - .06, v)), 2, [0, .03, .19, .21, .5, .79, .81, .97, 1], (0, 1, 0), M('metal', '#b5afa4'), r=.002, deep=.010); BK = M('plastic', '#1c1a1f')
        sweep([(.735, .905, -.462), (.765, .74, -.478), (.755, .52, -.488), (.740, .33, -.478), (.720, .232, -.455)], round_rect(.0025, .044, .001, 1), M('cloth', '#1c1a1f'), out=(1, 0, 0)); box((.024, .058, .034), (.752, .900, -.462), BK, (0, 0, 10), r=.006, seg=2); box((.050, .050, .050), (.722, .240, -.458), BK, r=.010, seg=2); box((.007, .042, .030), (.7535, .60, -.4865), ST, r=.002)
    for x in (.856, -.856): letters('SHIV', (x, s.sill + .0128, .15), .034, M('metal', '#4a454e'), (-90, 90 if x > 0 else -90, 0), .0007, space=1.4)
    # the footwell: cards on its sides, a drilled rest for the left foot, a ribbed plate for the passenger's, a duct for warm air, the loom of wires tied up under the dashboard, a fuse box
    LG = M('metal', '#8f8b90'); KX = lambda z, y: s.hw(z, y) - .068
    with half(): sheet(lambda u, v: (lambda z, y: [KX(z, y) - .003 - .004 * abs(sin(v * 4 * PI)) ** .5 * smooth(0, .1, u) * smooth(1, .9, u), y, z])(lerp(.715, .850, u), lerp(fl + .02, .470, v)), [0, .05, .12, .5, .88, .95, 1], [(i + q) / 4 for i in range(4) for q in (0, .15, .5, .85)] + [1], (-1, 0, 0), HD, r=.004, deep=.030); [screw((KX(z, y) - .0045, y, z), '-x', .005) for z in (.735, .832) for y in (fl + .045, .452)]
    FR_ = lambda x, v, o=0.: (x, fl + (.035 + .085 * v) * 1.278 + .024 + o * .55, .700 + .085 * v - o * .8); sheet(lambda u, v: FR_(lerp(.605, .735, u), v), 2, 2, (0, .6, -1), LG, r=.003, deep=.008); [box((.012, .014, .02), FR_(x, v, -.012), M('part', IRON), r=.002) for x in (.62, .72) for v in (.1, .9)]
    for i in range(3):
        for j in range(4): lathe([(.0001, .0008), (.008, .0008), (.0095, .002), (.011, 0)], FR_(.636 + i * .034, .17 + j * .22, .001), M('plastic', '#141217'), rot=(-56, 0, 0), seg=10)
    PF = lambda x, v, o=0.: (x, fl + (.030 + .115 * v) * 1.278 + .013 + o * .6, .695 + .115 * v - o * .8); sheet(lambda u, v: PF(-lerp(.24, .66, u), v, .0045 * (abs((v * 6) % 1 - .5) < .22)), [0, .03, .5, .97, 1], sorted({0, 1, *[(i + q) / 6 for i in range(6) for q in (.26, .30, .70, .74)]}), (0, .6, -1), M('rubber', RUBBER), r=.003, deep=.014)
    tube([(.17, .470, .700), (.20, .455, .690), (.26, .440, .690), (.30, .415, .700)], .024, M('plastic', '#1d1a21'), seg=8, res=3); tube([(-.17, .470, .700), (-.20, .455, .690), (-.26, .440, .690), (-.30, .415, .700)], .024, M('plastic', '#1d1a21'), seg=8, res=3)
    LM = [(x, .479 - .006 * abs(sin(x * 17)), .735) for x in span(.185, .765, 18)]; tube(LM, .0095, M('rubber', '#191719'), seg=6, res=1); [ring(.0105, .0026, LM[i], M('plastic', '#d9d2c4'), 'x', seg=8, n=4) for i in (2, 6, 10, 14, 17)]; box((.030, .012, .014), (.45, .487, .735), M('metal', STEEL), r=.002)
    for i, col in enumerate(('#a8372a', '#c9a23a', '#2f4a6b', '#3f6b3a')): tube([(.700 + i * .008, .478, .735), (.705 + i * .008, .455, .742), (.690 + i * .012, .432, .748)], .0025, M('plastic', col), seg=4, res=2)
    box((.075, .055, .026), (.705, .415, .752), M('plastic', '#1a181c'), r=.005, seg=2); box((.066, .046, .008), (.705, .415, .737), M('plastic', '#8f8878'), r=.003); box((.012, .030, .05), (.705, .415, .785), M('part', IRON), r=.002)
    # behind the seats: hide sewn in lozenges, a pocket of net, two loudspeakers
    QN = lambda x, y: .0135 * (abs(sin((x + y) / .105 * PI)) * abs(sin((x - y) / .105 * PI))) ** .45; sheet(lambda u, v: (lambda x, y: [x, y, zr + .018 + QN(x, y)])((1 - 2 * u) * .70, lerp(.245, .745, v)), 34, 14, (0, 0, 1), HD, r=.006, deep=.010)
    for k in (1, -1):
        x, y, z = k * .30, .660, zr + .030; lathe([(.072, 0), (.073, .008), (.066, .012), (.060, .007)], (x, y, z), M('plastic', '#1a181d'), 'z', seg=26, smooth_=50); lathe([(.061, .006), (.030, .011), (.001, .012)], (x, y, z), M('cloth', '#141216'), 'z', seg=20); [ring(r_, .0014, (x, y, z + .0125 - 1. * r_ * r_), ST, 'z', seg=20, n=4) for r_ in (.020, .040)]; [box((.0025, .118, .003), (x, y, z + .011), ST, (0, 0, a), r=0) for a in (0, 60, 120)]
    sheet(lambda u, v: [(1 - 2 * u) * .115, lerp(.43, .59, v), zr + .040 + .022 * sin(v * PI) ** .5 * sin(u * PI) ** .3], 6, 5, (0, 0, 1), M('cloth', '#5a4a6b'), r=.004, deep=.030); tube([(-.118, .592, zr + .040), (0, .588, zr + .052), (.118, .592, zr + .040)], .005, TH, seg=6, res=3)
    sheet(lambda u, v: [(1 - 2 * u) * .80, .752 + .004 * sin(v * PI), lerp(zr - .02, zr + .088, v)], 4, 4, (0, 1, 0), HD, r=.006, deep=.024, back=M('matte', NIGHT)); sew([(x, .7545, zr + .074) for x in (-.78, .78)], TH)      # a narrow shelf over it
    # the box between the seats: a lid to lean on, stitched, a tray before it; the handbrake beside it
    hw_ = .078; loft([[(sx * hw_, y, z) for sx, y in ((1, .29), (1, .366), (.86, .372), (-.86, .372), (-1, .366), (-1, .29))] for z in (-.535, -.028)], HD); pad((.158, .042, .33), (0, .392, -.330), IV, r=.32, n=3, puff=.005); [sew([(k * .058, .4165, z) for z in span(-.46, -.20, 3)], TH) for k in (1, -1)]; box((.030, .010, .016), (0, .388, -.160), CH, r=.003)
    sheet(lambda u, v: [(1 - 2 * u) * .056, .379 - .006 * (abs(2 * u - 1) < .9) * (abs(2 * v - 1) < .9), lerp(-.140, -.045, v)], [0, .04, .08, .5, .92, .96, 1], [0, .04, .08, .5, .92, .96, 1], (0, 1, 0), M('plastic', '#141217'), r=.002, deep=.009)
    rod((.106, .300, -.32), (.106, .395, -.075), .0085, CH, 10); tube([(.106, .377, -.130), (.106, .401, -.055), (.106, .413, -.018)], .0135, HD, seg=8, res=2); ball(.0085, (.106, .4165, -.009), CH, seg=8); pad((.046, .040, .12), (.106, .312, -.29), HD, (12, 0, 0), r=.5)

    # ---- the doors
    inner = lambda z, y, o=.056: full(z, min(y, s.belt)) - o - .010 * smooth(s.belt - .02, s.sill + .1, y) - .078 * smooth(.45, -.45, z) * smooth(s.belt - .040, s.belt - .13, y)
    def card(z0, z1, inn):
        Z = lambda u: lerp(z0, z1, u); lo = lambda z: max(s.sill, s.under(z) + .012) + .012; ZS = [(z - z0) / (z1 - z0) for z in s.cols(z0, z1, .12)]
        sheet(lambda u, v: (lambda z: (lambda y: [inn(z, y), y, z * .985 + (z0 + z1) / 2 * .015])(lerp(lo(z), s.belt - .028, v)))(Z(u)), ZS, [0, .02, .10, .2, .3, .38, .5, .62, .72, .78, .83, .86, .89, .92, .945, .97, 1], (-1, 0, 0), HD, r=.006, deep=.018)
        # a field of rolled hide that follows a rising line, the arm rest above it
        yl = lambda t: lerp(.300, .345, t); yh = lambda t: lerp(.500, .455, t); nf = 15; za, ze = z0 + .05, z1 - .10
        sheet(lambda u, v: (lambda z, y: [inn(z, y, .058 + .009 * abs(sin(u * nf * PI)) ** .5 * (1 - abs(2 * v - 1) ** 7)), y, z])(lerp(za, ze, u), lerp(yl(u), yh(u), v)), sorted({clamp((i + q) / nf) for i in range(nf + 1) for q in (0, .08, .25, .5, .75, .92)}), [0, .06, .2, .5, .8, .94, 1], (-1, 0, 0), IV, r=.003, deep=.008)
        tube([(inn(z, y, .0625), y, z) for z, y in [(lerp(za, ze, u), (yl if v == 0 else yh)(u)) for v, l in ((0, span(0, 1, 6)), (1, span(1, 0, 6))) for u in l]], .0038, TH, seg=6, res=1, closed=True)
        AR = lambda t: .070 * (1 - abs(2 * t - 1) ** 6) ** .4; ya = lambda t: lerp(.565, .528, smooth(0, .8, t)); az = lambda u: lerp(z0 + .06, z1 - .22, u); sheet(lambda u, v: [inn(az(u), ya(u), .058) - AR(u) * sin(v * PI) ** .5, ya(u) + .030 * cos(v * PI) - .012 * smooth(.55, .75, u) * smooth(.95, .8, u) * (v < .4), az(u)], [0, .02, .06, .15, .35, .55, .65, .75, .85, .94, .98, 1], [0, .05, .14, .3, .5, .7, .86, .95, 1], (-1, 0, 0), IV, hem=False); sew([(inn(az(u), ya(u), .058) - AR(u) * .55, ya(u) + .0262, az(u)) for u in span(.08, .52, 6)], TH, up=.0035, wide=.0006)
        sheet(lambda u, v: (lambda z, y: [inn(z, y, .0625), y, z])(lerp(z0 + .03, z1 - .02, u), lerp(.612, .690, v)), ZS, 7, (-1, 0, 0), M('leather', '#3a3344'), r=.004, deep=.010); [sew([(inn(z, y, .0638), y, z) for z in span(z0 + .045, z1 - .035, 6)], TH, out=(-1, 0, 0)) for y in (.620, .683)]
        sweep([(s.hw(z, s.belt) - .044, s.belt - .030, z) for z in span(z0 + .004, z1 - .004, 6)], round_rect(.060, .022, .009, 3), HD)      # the ledge under the window
        zk = z0 + .13; xk = inn(zk, .652, .060); pad((.012, .044, .118), (xk - .001, .652, zk + .04), M('plastic', '#17151a'), r=.35, n=2); tube([(xk - .006, .652, zk), (xk - .024, .653, zk + .02), (xk - .026, .652, zk + .075), (xk - .020, .651, zk + .086)], .0062, CH, seg=8, res=3); box((.006, .012, .016), (xk - .009, .636, zk + .080), M('plastic', '#b03a2a'), r=.002)
        x, y, z = inn(.47, .245, .058), .270, .455; lathe([(.066, 0), (.067, .008), (.060, .012), (.055, .007)], (x + .003, y, z), M('plastic', '#17151a'), rot=(0, 0, 90), seg=26, smooth_=50); lathe([(.056, .006), (.028, .010), (.001, .011)], (x + .003, y, z), M('cloth', '#141216'), rot=(0, 0, 90), seg=20); [box((.003, .108, .0025), (x - .008, y, z), ST, (a, 0, 0), r=0) for a in (0, 45, 90, 135)]
        sheet(lambda u, v: (lambda z, y: [inn(z, y, .060) - .024 * sin(v * PI / 2) ** .7, y, z])(lerp(z0 + .08, .33, u), lerp(.222, .292, v)), 6, 4, (-1, 0, 0), M('leather', '#1f1c23'), r=.004, deep=.016)
        sheet(lambda u, v: (lambda z: (lambda y: [inn(z, y, .0605), y, z])(lo(z) + .002 + .024 * v))(lerp(z0 + .015, z1 - .015, u)), ZS, 2, (-1, 0, 0), C, r=.002, deep=.005)
    def handle(z0, z1):                                                  # a flap in a dish, a lock; and the blades of the intake
        zh, y = z0 + .105, .655; P_ = lambda u, v, o: (lambda z, y_: [s.hw(z, y_) + o, y_, z])(lerp(zh - .078, zh + .078, u), lerp(y - .020, y + .020, v)); sheet(lambda u, v: P_(u, v, .0035), 3, 2, (1, 0, 0), M('plastic', '#141217'), r=.003, deep=.006); sheet(lambda u, v: (lambda p: [p[0] + .006 + .008 * v, p[1], p[2]])(P_(lerp(.05, .74, u), lerp(.20, .88, v), 0)), 3, 2, (1, .2, 0), PL, r=.003, deep=.008); lathe([(.001, .006), (.0085, .0055), (.0105, 0)], P_(.89, .5, .003), CH, 'x', seg=14); box((.002, .008, .0022), P_(.89, .5, .0095), COAL, r=0)
        blades(z0 + .003, .385, 'doorL', 9); strip(z0 + .006, z1 - .006, 6); box((.022, .062, .012), (s.hw(z0, .60) - .034, .610, z0 - .002), ST, r=.003)
    door2(s, 'doorL', inner, card, handle, frame_mat=PL)

    # ---- the lids. In front: two creases that run together, a sunk outlet for the air of the radiator with slats over it
    zO0, zO1 = 1.335, 1.500; sink = lambda x, z: -.030 * smooth(.272, .260, abs(x)) * smooth(zO0 - .001, zO0 + .010, z) * smooth(zO1 + .055, zO1 - .035, z); ridge = lambda x, z: (lambda e: .010 * math.exp(-(e / .020) ** 2) - .004 * smooth(0, .03, e) * smooth(.12, .04, e))(lerp(.60, .455, (z - .94) / .88) - abs(x))
    cover(s, 'trunk', s.F, lambda x, z: sink(x, z) + ridge(x, z), [k * q for k in (1, -1) for q in (.2615, .271, .455, .480, .505, .530, .555, .580, .605)], (zO0, zO0 + .011, zO1 - .035, zO1 + .01, zO1 + .055), col=lambda p, n: '#26222a' if abs(p[0]) < .2652 and zO0 + .006 < p[2] < zO1 + .02 else '#ffffff')
    with at('trunk'):
        TP = lambda x, z, o: (x, s.top(x, z) + .002 + o, z)
        for i in range(5): z = zO0 + .022 + i * .0315; sweep([TP(x, z, -.004) for x in span(-.262, .262, 6)], [(-.013, -.006), (-.004, -.013), (.0025, -.013), (-.005, .010), (-.013, .013)], PL, out=(0, 1, 0), sharp=30)
        with half(): lathe([(.001, .005), (.007, .004), (.009, 0)], TP(.52, 1.775, .0005), ST, seg=10); tube([TP(.53, 1.775, .004), TP(.56, 1.782, .005), TP(.585, 1.775, .002)], .0022, ST, seg=5, res=2)      # pins that hold it down
    # behind: rails, and between them slats like those of a blind
    cover(s, 'hood', s.B); zs = [-.775 - i * .1155 for i in range(8)]; ww = lambda z: s.hx(z) - .115; up_ = lambda x, z, o: (x, s.top(x, z) + o, z)
    with at('hood'):
        for z in zs: sheet(lambda u, v: (lambda x, zz: up_(x, zz, .010 + .036 * v ** .8))((2 * u - 1) * (ww(z) - .004), z - .092 * v), [0, .015, .2, .5, .8, .985, 1], [0, .4, 1], (0, 1, .3), PL, r=.004, deep=.008, back=BLK)
        skin(lambda u, v: (lambda z: up_((2 * u - 1) * (ww(z) - .006), z, .0035))(lerp(zs[0] - .01, zs[-1] - .10, v)), 6, 8, (0, 1, 0), COAL)
        with half(): sweep([up_(ww(z) + .006, z, .020) for z in (zs[0] + .035, zs[0] + .01, *zs[1:], zs[-1] - .085, zs[-1] - .112)], [(-.0195, -.013), (.016, -.012), (.027, -.006), (.029, .0), (.027, .006), (.016, .012), (-.0195, .013)], PAINT(name='hood'), out=(0, 1, 0), sharp=50); [screw(up_(ww(z) + .006, z - .05, .0485), 'y', .0055) for z in zs[::2]]
        for z in (zs[0] + .030, zs[-1] - .108): sweep([up_(q * ww(z), z, .012) for q in span(-1, 1, 8)], [(-.0115, -.010), (.012, -.009), (.018, 0), (.012, .009), (-.0115, .010)], PAINT(name='hood'), out=(0, 1, 0), sharp=50)

    # ---- bumpers in the colour of the car, a strip of rubber, a black apron with ducts, fog lamps and a lip below. They run round the corners and close against the body
    PB = PAINT(name='frame')
    def round_(slot, W, r, L, bow):
        """the line a bumper follows, seen from above: P(q, a, y), q -1..1 from end to end, a: outwards; QX(x): the q of a place on its straight part"""
        x0, y0, z0 = s.S[slot]['at']; dd = 1 if z0 > 0 else -1; A, C = W - r, r * PI / 2; T_ = A + C + L; zb = lambda x: -bow * (x / A) ** 2
        def P(q, a, y):
            l = abs(q) * T_; k = 1 if q >= 0 else -1
            if l < A: x, z, nx, nz = l, zb(l), 0., 1.
            elif l < A + C: e = (l - A) / r; x, z, nx, nz = A + r * sin(e), -bow - r * (1 - cos(e)), sin(e), cos(e)
            else: x, z, nx, nz = W, -bow - r - (l - A - C), 1., 0.
            return [k * (x + nx * a), y0 + y, z0 + dd * (z + nz * a)]
        qs = sorted({k * q for k in (1, -1) for q in (0, .25 * A / T_, .5 * A / T_, .75 * A / T_, *[(A + C * e) / T_ for e in span(0, 1, 7)], (A + C + L * .5) / T_, 1)}); return P, qs, lambda x: x / T_, dd
    def shell_(P, qs, dd, sec, m, r=.003, deep=.010, back=None): n = len(sec) - 1; sheet(lambda u, v: P(2 * u - 1, float(np.interp(v * n, range(n + 1), [a for a, _ in sec])), float(np.interp(v * n, range(n + 1), [b for _, b in sec]))), [(q + 1) / 2 for q in qs], [i / n for i in range(n + 1)], lambda p: v3([p[0] * .6, .2, dd]), m, r=r, deep=deep, back=back)
    RB = [(-.010, -.0115), (.004, -.0115), (.010, -.006), (.010, .006), (.004, .0115), (-.010, .0115)]; BI = M('part', '#4b4038')
    P, qs, QX, dd = round_('bumperF', .850, .13, .150, .030); x, y0, z = s.S['bumperF']['at']
    with at('bumperF'):
        shell_(P, qs, 1, [(-.055, .078), (-.01, .081), (.028, .074), (.046, .060), (.053, .042), (.051, .030), (.040, .027), (.040, .001), (.051, -.002), (.050, -.020), (.034, -.038), (-.045, -.044)], PB, back=BI)
        sweep([P(q * .998, .046, .014) for q in qs], RB, M('rubber', RUBBER), out=lambda i, p: v3(P(qs[i], 1, 0)) - v3(P(qs[i], 0, 0)), sharp=50)
        LO = [(.012, -.040), (.030, -.050), (.038, -.062), (.044, -.100), (.050, -.112), (.066, -.120), (.070, -.126), (.060, -.131), (-.05, -.126)]; n = len(LO) - 1; YY = lambda v: float(np.interp(v * n, range(n + 1), [b for _, b in LO])); OO = lambda v: float(np.interp(v * n, range(n + 1), [a for a, _ in LO]))
        hx_ = lambda x_: max(smooth(.302, .294, abs(x_)), smooth(.425, .433, abs(x_)) * smooth(.675, .667, abs(x_))); hole_ = lambda x_, v: hx_(x_) * smooth(2.0, 2.2, v * n) * smooth(3.0, 2.8, v * n); ql = sorted({*[q for q in qs if all(abs(abs(q) - QX(a)) > .012 for a in (.293, .303, .424, .434, .666, .676))], *[k * QX(a) for k in (1, -1) for a in (.293, .303, .424, .434, .666, .676)]})
        sheet(lambda u, v: (lambda q: P(q, OO(v) - .050 * hole_(P(q, 0, 0)[0], v), YY(v)))((2 * u - 1) * .97), [(q + 1) / 2 for q in ql], sorted({*[i / n for i in range(n + 1)], 2.21 / n, 2.79 / n}), lambda p: (p[0] * .6, -.1, 1), M('plastic', lambda p, n_: '#0b0a0c' if hx_(p[0]) > .5 and -.095 < p[1] - y0 < -.067 else '#211e25'), r=.003, deep=.010)
        for i in range(2): sweep([P(QX(x_), .022, -.073 - i * .013) for x_ in span(-.303, .303, 6)], round_rect(.060, .004, .0015, 1), M('plastic', '#3b3641'), out=(0, 0, 1))
        for k in (1, -1): sheet(lambda u, v: P(QX(k * .55 + (u - .5) * .205), .034 + .004 * sin(v * PI) + .0012 * abs(sin(u * 8 * PI)), -.081 + (v - .5) * .026), 16, 3, (0, 0, 1), M('plastic', '#e0b23a'), r=.002, deep=.045)      # fog lamps, yellow, behind a ribbed glass
        with half(): box((.05, .05, .10), (.50, y0 + .004, z - .020), M('part', IRON), r=.004); box((.09, .09, .010), (.50, y0 + .004, z - .078), M('part', IRON), r=.003); [bolt((.50 + a, y0 + .024, z - .072), ST, .007, 'z') for a in (-.034, .034)]
    P, qs, QX, dd = round_('bumperB', .858, .12, .130, .020); x, y0, z = s.S['bumperB']['at']
    with at('bumperB'):
        shell_(P, qs, -1, [(-.055, .070), (-.02, .074), (.018, .068), (.036, .054), (.042, .036), (.040, .024), (.030, .021), (.030, -.005), (.040, -.008), (.038, -.026), (.022, -.044), (-.045, -.050)], PB, back=BI)
        sweep([P(q * .998, .036, .008) for q in qs], RB, M('rubber', RUBBER), out=lambda i, p: v3(P(qs[i], 1, 0)) - v3(P(qs[i], 0, 0)), sharp=50)
        sheet(lambda u, v: (lambda q: P(q, .004 - .055 * v, -.046 - .054 * v * (1 - .55 * smooth(.62, 1, abs(q)))))((1 - 2 * u) * .97), [(1 - q) / 2 for q in qs[::-1]], 2, lambda p: (p[0] * .5, -.3, -1), PL, r=.003, deep=.010, back=PL)
        for x_ in (-.455, -.235, -.10, .10, .235, .345, .455): plate([(-.075, .034), (.052, .030), (.050, -.026), (.020, -.066), (-.075, -.050)], .008, (x_, y0 - .062, z + .012), M('plastic', '#17151a'), (0, 90, 0), r=.002)
        with half(): box((.05, .05, .10), (.50, y0 + .004, z + .028), M('part', IRON), r=.004); box((.09, .09, .010), (.50, y0 + .004, z + .078), M('part', IRON), r=.003); lathe([(.001, .005), (.020, .005), (.023, 0)], P(-QX(.66), .000, -.062), M('plastic', '#8a2a20'), '-z', seg=16)

    # ---- lamp: two square eyes with deep mirrors, a pressed glass before both, a frame with four screws
    x, y, z = s.S['lampL']['at']
    with at('lampL'):
        pad((.186, .084, .060), (x, y, z - .030), M('plastic', '#22202a'), r=.18, n=3); cyl(.024, .030, (x, y, z - .066), M('plastic', '#17151a'), 'z', seg=12)
        for k in (1, -1):
            xm = x + k * .0445; g_ = [0, .1, .25, .4, .5, .6, .75, .9, 1]; skin(lambda u, v: (lambda a, b: [xm + a * .0405, y + b * .034, z + .040 - .044 * (1 - max(abs(a), abs(b)) ** 2.4) * (1 - .25 * (a * a + b * b) / 2)])(2 * u - 1, 2 * v - 1), g_, g_, (0, 0, 1), M('chrome', '#f2efe6')); cyl(.0075, .022, (xm, y, z + .008), ST, 'z', seg=10); ball(.0075, (xm, y, z + .022), M('matte', '#efe6c8'), seg=8)
            sweep([(xm + a, y + b, z + .0395) for a, b in round_rect(.0815, .068, .006, 2)], round_rect(.004, .006, .001, 1), CH, out=lambda i, p, xm=xm: (p[0] - xm, p[1] - y, 0), closed=True, sharp=60)
        back_ = lambda u: -.010 * smooth(.35, 1, u) ** 2      # the outer end follows the round corner of the car
        G_ = lambda sx, sy, o, b: (lambda u, v: [x + (u - .5) * sx, y + (v - .5) * sy, z + o + back_(u) + b * (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4)]); skin(G_(.172, .064, .0475, .002), 4, 4, (0, 0, 1), M('glow', '#fff1c9', 'glow')); skin(G_(.182, .074, .0500, .006), 8, 5, (0, 0, 1), M('glass', '#c2d8d4', 'lens')); e = G_(.182, .074, .0508, .006)
        for i in range(-8, 9): sweep([e(i / 17 + .5, v) for v in (.04, .5, .96)], [(-.0008, -.0009), (.0010, 0), (-.0008, .0009)], M('glass', '#e6efec', 'lens'), out=(0, 0, 1), caps=False)
        sweep([(x + a, y + b, z + .046 + back_(a / .19 + .5)) for a, b in round_rect(.188, .080, .010, 3)], [(-.005, -.010), (.006, -.010), (.008, .003), (.003, .010), (-.005, .008)], M('plastic', '#17151a'), out=lambda i, p: (p[0] - x, p[1] - y, 0), closed=True, sharp=60)
    # mirror: a flag of dull plastic with a painted cap
    x, y, z = s.S['mirror']['at']; mirror(s, 'flat', col='#211e25')
    with at('mirror'): sheet(lambda u, v: (lambda a, b: [x + .015 + a * .086, y + b * .046, z + .0315 + .014 * (1 - abs(a) ** 3.5) * (1 - abs(b) ** 3.5)])(2 * u - 1, 2 * v - 1), [0, .06, .25, .5, .75, .94, 1], [0, .1, .5, .9, 1], (0, 0, 1), PAINT(name='frame'), r=.004, deep=.020)
    shiv_seat(s)


if __name__ == '__main__': run()
