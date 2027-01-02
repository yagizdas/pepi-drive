"""The dead who walk beside the road: the same free human as the travellers (person.py), but meant to look real: a photographed skin, photographed cloth, nothing painted over it, twice the picture. Written to src/art/dead/<name>.json, read by src/art/dead.js.
node tools/forge/run.mjs tools/forge/make/dead.py dawdler -q     needs FORGE_MH and FORGE_WEAR like people.py, the skin sohh_female_zombie_skin (CC0) among them. What hides in the joints (the stumps) is drawn in src/art/dead.js"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import person as PP; PP.OUT = os.environ.get('FORGE_OUT') or PP.F.REPO + '/src/art/dead'
from person import *
from mathutils import noise as NO
import random

def rough(p, size, seed=0.): return NO.fractal(Vector((p[0] / size + seed, p[1] / size - seed, p[2] / size + 3.1 * seed)), 1., 2., 3)
def torn(size, seed, limit, *more):
    """which points of a garment are gone: holes by noise, and more(p) -> how much easier it tears there"""
    return lambda P: np.array([rough(p, size, seed) + sum(f(p) for f in more) > limit for p in P])
def place(n): q = n.new('ShaderNodeSeparateXYZ'); n.put(q.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); return q
def ball(n, x, y, z, r, soft=.3, wob=.6):
    """1 in the middle .. 0 at r, with a torn edge. Places in the axes of the game"""
    q = place(n); d = n.math('SQRT', n.add(n.add(n.math('POWER', n.sub(q.outputs[0], x), 2.), n.math('POWER', n.add(q.outputs[1], z), 2.)), n.math('POWER', n.sub(q.outputs[2], y), 2.))); return n.step(n.add(d, n.mul(n.sub(n.noise(r * .45, x * 9 + y, 6., .7), .5), r * wob * 2)), r * 1.1, r * soft)
def most(n, l):
    a = l[0]
    for b in l[1:]: a = n.math('MAXIMUM', a, b)
    return a

def mean_of(name): return PP._mean3(next(iter(sorted(glob.glob(f'{WEAR}/**/{name}/*iffuse*.png', recursive=True) + glob.glob(f'{MH}/**/{name}/*iffuse*.png', recursive=True)))))

def has(d): return {k: v for k, v in d.items() if os.path.exists(f"{MH}/targets/{k.replace('*-', 'l-')}.target.gz") or print('no target', k)}

class Dead(Person):
    def _uv(s, n, warp, size): return super()._uv(n, 0., size)                                      # the travellers are painted, he is photographed: no brush strokes
    def mat(s, f, normal=None):
        m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes.clear(); n = N(m.node_tree); n.uv = lambda warp=0., size=.012: s._uv(n, 0., size); r = f(n); hh = r[2] if len(r) > 2 else None; nor = None
        if normal: x = n.new('ShaderNodeNormalMap'); x.uv_map = 'UVMap'; n.put(x.inputs[1], n.image(normal, n.uv(), True, box=False).outputs[0]); nor = x.outputs[0]
        if hh is not None:
            b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = .004; n.put(b.inputs['Height'], hh); nor is not None and n.put(b.inputs['Normal'], nor); nor = b.outputs[0]
        n.seat(r[0], r[1], 0., 0., nor); return m
    def rag(s, name, tris, gone=None, only=None, tint=(1, 1, 1), sat=1., wet=(), flat=None, plain=0., **k):
        """wear() with the colours of its own photograph, filthy and bloody, with holes that are finer than the net of the garment. gone(P) -> which points are torn away; wet: blood [(x, y, z, r)]"""
        def paint(n, c):
            if flat: c = n.mix(.93, c, n.mix(1., lin(flat), n.step(n.noise(.004, 2., 4., .7), .3, .7, .8, 1.2), 'MULTIPLY'))          # the print on it is gone
            if plain: c = n.mix(plain, c, F_mean)
            h = n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; n.put(h.inputs['Color'], c); c = n.mix(1., h.outputs[0], tuple(tint), 'MULTIPLY'); dirt = n.step(n.noise(.07, 3.7, 8., .72), .42, .68); c = n.mix(n.mul(dirt, .62), c, n.mix(1., c, (.46, .36, .25), 'MULTIPLY')); mud = n.step(n.noise(.025, 8.1, 8., .75), .56, .70); c = n.mix(n.mul(mud, .45), c, lin('#3a2c1e'))
            if wet:
                a = most(n, [ball(n, *w, .25, .75) for w in wet]); run = n.step(n.noise(.016, 5.5, 4., .6, (1, 1, .10)), .50, .62); drip = most(n, [ball(n, w[0], w[1] - w[3] * .9, w[2], w[3] * 1.1, .2, .4) for w in wet]); a = n.math('MAXIMUM', a, n.mul(run, drip)); fresh = n.step(n.noise(.03, 1.2, 5.), .40, .62); c = n.mix(n.mul(a, .93), c, n.mix(1., n.mix(fresh, lin('#2a0705'), lin('#5c0d09')), n.mix(.5, (1, 1, 1), n.step(n.lum(c), 0., .25, .5, 1.3)), 'MULTIPLY'))
            return c
        F_mean = tuple(float(x) for x in mean_of(name)); o = s.wear(name, '#ffffff', tris, keep=1., only=only, hide=False, puff=.004, dust=.0, pattern=paint, **k)
        if gone is None: return o
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .008], cuts=2, use_grid_fill=True); F_ = list(b.faces); C = [f.calc_center_median() for f in F_]
        ok = gone(np.array([(c.x, c.z, -c.y) for c in C])); bmesh.ops.delete(b, geom=[f for f, x in zip(F_, ok) if x], context='FACES'); seen = set()
        for v in list(b.verts):                                                                     # no scraps that hang in the air
            if v in seen: continue
            part, todo = {v}, [v]
            while todo:
                for e in todo.pop().link_edges:
                    for w in e.verts:
                        if w not in part: part.add(w); todo.append(w)
            seen |= part
            if len(part) < 90: bmesh.ops.delete(b, geom=list(part), context='VERTS')
        b.verts.ensure_lookup_table(); [bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(3)]; b.to_mesh(o.data); b.free(); return o
    def rot(s, tint=(.80, .80, .66), own=.35, fine=1.9, nose=0.):
        """the skin: a photographed dead one. own: how much of the folds of his own age shows"""
        was, e, H, J = s.mat, s.eye, s.H, s.J; D = glob.glob(f'{WEAR}/**/sohh_female_zombie_skin', recursive=True)[0]; mouth_ = (0, e[1] - .078, H['front'] - .012)
        def mat(f, normal=None):
            def g_(n):
                uv = n.uv(); c = n.image(D + '/sohh_Zombie_Female_diffuse.png', uv, box=False).outputs[0]; c = n.mix(1., c, tuple(tint), 'MULTIPLY'); l = n.math('DIVIDE', n.lum(n.image(s.img, uv, box=False).outputs[0]), PP._mean(s.img)); l = n.math('MINIMUM', n.math('MAXIMUM', n.math('POWER', l, 1.5), .3), 1.5); c = n.mix(own, c, n.mix(1., c, l, 'MULTIPLY'))
                grey = n.step(n.noise(.09, 1.3, 6., .65), .44, .68); c = n.mix(n.mul(grey, .55), c, n.mix(1., c, (.62, .72, .56), 'MULTIPLY'))                                                                      # livid, in patches
                hsv = n.new('ShaderNodeSeparateColor', mode='HSV'); n.put(hsv.inputs[0], c); scalp = n.mul(n.step(hsv.outputs[1], .30, .48), n.step(place(n).outputs[2], e[1] + .030, e[1] + .060)); back = n.mul(n.step(place(n).outputs[1], -H['z'] - .02, -H['z'] + .01), n.step(place(n).outputs[2], H['chin'] - .03, H['chin'] + .01)); c = n.mix(n.mul(n.math('MAXIMUM', scalp, back), .85), c, n.mix(1., c, (.30, .30, .36), 'MULTIPLY'))      # the stubble is not yellow
                sock = most(n, [ball(n, k * abs(J['eyeL'][0]), e[1], J['eyeL'][2] + .004, .030, .35, .25) for k in (1, -1)]); c = n.mix(n.mul(sock, .78), c, n.mix(1., c, (.22, .13, .12), 'MULTIPLY'))
                m = ball(n, mouth_[0], mouth_[1] - .008, mouth_[2], .060, .30, .7); run = n.step(n.noise(.008, 5.5, 5., .6, (1, 1, .12)), .46, .58); chin = n.mul(run, ball(n, 0, mouth_[1] - .055, mouth_[2] - .02, .085, .3, .3)); c = n.mix(n.mul(n.math('MAXIMUM', m, chin), .88), c, n.mix(n.noise(.012, 2.), lin('#1d0403'), lin('#4f0b08')))
                if nose: c = n.mix(n.mul(ball(n, 0, e[1] - .046, H['front'] + .004, .026, .3, .5), nose), c, n.mix(1., c, (.42, .46, .44), 'MULTIPLY'))      # the photographed one has a red nose
                hands = n.step(n.add(place(n).outputs[2], n.mul(n.sub(n.noise(.035, 6., 7., .7), .5), .22)), J['handL'][1] + .05, J['handL'][1] - .07); hands = n.mul(hands, n.step(n.math('ABSOLUTE', place(n).outputs[0]), .13, .16)); c = n.mix(n.mul(hands, .80), c, n.mix(n.noise(.014, 3.), lin('#1f0706'), lin('#451210')))
                dirt = n.step(n.noise(.03, 12.1, 8., .75), .52, .70); c = n.mix(n.mul(dirt, .55), c, n.mix(1., c, (.40, .31, .22), 'MULTIPLY')); return c, .6, n.add(n.mul(n.lum(n.image(D + '/sohh_Zombie_Female_bump.png', uv, True, box=False).outputs[0]), .9), n.mul(l, .5))
            return was(g_, normal)
        s.mat = mat
        try: s.finishSkin(blush=0., dirt=0.)
        finally: s.mat = was
        s.skinObj['fine'] = fine
    def eyes(s, col):
        """gone blind"""
        P, W, T, Fs, D, d = s._fit('low-poly'); s.eyePts = P; m = s.mat(lambda n: (n.mix(n.step(n.noise(.0025, 1., 5.), .40, .66), lin('#cfc8a6'), lin('#8f7a4c')), .2, None)); o = s._mesh(P, Fs, T, W, m, 300); o['fine'] = 1.
        for k, q in (('eyeL', P[P[:, 0] > 0]), ('eyeR', P[P[:, 0] < 0])): s.J[k] = q.mean(0)
    def teeth(s, name='teeth_shape03'):
        P, W, T, Fs, D, d = s._fit(name); m = s.mat(lambda n: (n.mix(n.step(n.noise(.006, 3., 5.), .35, .62), lin('#857244'), lin('#2a160c')), .5, None)); o = s._mesh(P, Fs, T, W, m, 700); o['fine'] = 1.
    def mane(s, color, n, lat, skip, L, w, out=.16, seed=5, tris=3000, seg=5):
        """what is left of the hair: thin greasy strands. lat: from where to where up the head; skip: how much of the face stays free"""
        r = random.Random(seed); m = s.strands(color, 1.5, .35, .55); l = []
        for i in range(n):
            an = skip + i * 2.39996 % (TAU - 2 * skip); la = r.uniform(*lat); d = np.array([sin(an) * cos(la), sin(la), cos(an) * cos(la)]); p, _ = s.ray(d); q = np.array([sin(an), 0, cos(an)]); p = p + d * r.uniform(.001, .007); long = r.uniform(*L); mid = p - d * .095; at, D, sway = p, [], np.array([r.uniform(-.16, .16), 0, r.uniform(-.10, .12)])
            for k in range(seg):                                                                    # along the skull as long as there is skull below, then down
                o = (at - mid) / np.linalg.norm(at - mid); t = np.array([0, -1, 0]) + o * o[1]; t = t / (np.linalg.norm(t) + 1e-6) + o * .12 if o[1] > .05 else np.array([0, -1., 0]) + q * out * (1 - 2 * k / seg) + sway * k / seg; t = t + q * .5 if o[1] > .97 else t; D.append(t); at = at + t / np.linalg.norm(t) * long / seg
            l.append((p, D, long, r.uniform(*w), .0028))
        s.locks(l, m, tris, seg=seg, sides=3)
    def write(s, *a, **k): s.J['lip'] = np.array([0, s.lipY, s.tip[2]]); super().write(*a, **k)
GAUNT = {'cheek/*-cheek-volume-decr': 1.0, 'cheek/*-cheek-inner-decr': .9, 'cheek/*-cheek-bones-incr': .7, 'eyes/*-eye-bag-incr': .7, 'expression/units/caucasian/mouth-open': .60, 'expression/units/caucasian/mouth-retraction': .30, 'neck/neck-scale-horiz-decr': .35, 'head/head-fat-decr': .7}


@person
def dawdler():
    s = Dead('Dawdler', sex=1, age=.55, muscle=.34, weight=.16, heft=1.35, skin='old_caucasian_male', tone='#a09a7c', head=1.05, hands=1.07, curl=40, shape=GAUNT); s.ray((0, 0, 1)); J = s.J; sh, el, hip, kn = J['upperL'][1], J['foreL'][1], J['hips'][1], J['shinL'][1]
    top = lambda P: (P[:, 1] > hip + .075) | (abs(P[:, 0]) > .20); shirt = torn(.10, 3., .56, lambda p: .7 * max(0, el + .03 - p[1]) / .05 * (p[0] > .2), lambda p: .55 * max(0, el - .13 - p[1]) / .05 * (p[0] < -.2), lambda p: .45 * math.exp(-((p[0] - .05) ** 2 + (p[1] - hip - .20) ** 2) / .006) * (p[2] > 0), lambda p: .25 * (p[0] > .11 and p[1] > sh - .03))
    pants = torn(.08, 8., .62, lambda p: .9 * max(0, (kn - .16 if p[0] > 0 else kn - .30) - p[1]) / .06, lambda p: .42 * math.exp(-((p[1] - kn) ** 2) / .003) * (p[2] > .02) * (p[0] < 0))
    s.rag('male_casualsuit03', 2600, shirt, only=top, tint=(1.5, 1.35, 1.1), sat=.5, plain=.45, wet=[(.09, sh - .02, .09, .12), (.05, hip + .22, .12, .11), (0, sh + .03, .10, .09)]); s.rag('male_casualsuit03', 2000, pants, only=lambda P: ~top(P), tint=(.62, .60, .54), sat=.7, wet=[(-.10, kn + .03, .06, .07), (.09, hip - .08, .10, .09)])
    s.rag('shoes04', 520, None, only=lambda P: P[:, 0] < 0, tint=(.42, .36, .30), sat=.5); s.skinTris = (4200, 2300); s.teeth(); s.rot(own=.55); s.mane('#2a221a', 170, (-.15, .75), 1.05, (.03, .09), (.005, .010), tris=2600, seg=4); s.write('#8a7a66', 2048, 1024, 80)


@person
def waitress():
    s = Dead('Waitress', sex=0, age=.34, muscle=.30, weight=.20, heft=1.3, skin='middleage_caucasian_female', tone='#a3a186', head=1.05, hands=1.06, curl=38, shape=GAUNT); s.ray((0, 0, 1)); J = s.J; sh, el, hip, kn = J['upperL'][1], J['foreL'][1], J['hips'][1], J['shinL'][1]
    top = lambda P: P[:, 1] > hip + .045; low = lambda P: ~top(P); shirt = torn(.09, 5., .50, lambda p: .5 * math.exp(-((p[0] + .04) ** 2 + (p[1] - hip - .18) ** 2) / .005) * (p[2] > 0), lambda p: .35 * (p[0] < -.12 and p[1] > sh - .05)); shorts = torn(.07, 2., .62)
    s.rag('female_casualsuit01', 2200, shirt, only=top, flat='#46584f', sat=.9, wet=[(0, sh + .0, .10, .11), (-.04, hip + .20, .12, .11), (-.12, sh + .02, .04, .07)]); s.rag('female_casualsuit01', 1500, shorts, only=low, tint=(.62, .60, .55), sat=.7, wet=[(-.05, hip - .02, .12, .08)])
    s.rag('shoes02', 420, None, only=lambda P: P[:, 0] > 0, tint=(.5, .42, .38), sat=.5); s.skinTris = (4200, 2400); s.teeth(); s.rot(tint=(.84, .82, .70), own=.25); s.mane('#3a2a1c', 230, (-.05, 1.5), .70, (.16, .29), (.007, .014), out=.10, seed=9, tris=5200, seg=7); s.write('#46584f', 2048, 1024, 80)



@person
def heaver():
    """the heavy one: twice a man, arms down to the knees"""
    big = {'torso/torso-scale-horiz-incr': 1., 'torso/torso-vshape-incr': .9, 'torso/torso-scale-depth-incr': .7, 'armslegs/*-upperarm-scale-horiz-incr': 1., 'armslegs/*-upperarm-scale-depth-incr': .8, 'armslegs/*-lowerarm-scale-horiz-incr': 1., 'armslegs/*-lowerarm-scale-depth-incr': .8, 'armslegs/*-upperarm-scale-vert-incr': .8, 'armslegs/*-lowerarm-scale-vert-incr': .9, 'neck/neck-scale-horiz-incr': 1., 'neck/neck-scale-depth-incr': .8, 'stomach/stomach-tone-decr': .6}
    s = Dead('Heaver', sex=1, age=.42, muscle=1., weight=.86, heft=1.35, skin='old_caucasian_male', tone='#9c8f74', head=.84, hands=1.42, curl=36, shape={**{k: v for k, v in GAUNT.items() if 'neck' not in k and 'fat' not in k and 'volume' not in k}, **has(big)}); s.ray((0, 0, 1)); J = s.J; sh, el, hip, kn = J['upperL'][1], J['foreL'][1], J['hips'][1], J['shinL'][1]
    suit = torn(.11, 4., .56, lambda p: 1.2 * max(0, kn - .17 - p[1]) / .05, lambda p: .35 * math.exp(-((p[1] - kn) ** 2) / .004) * (p[2] > .02) * (p[0] > 0), lambda p: .30 * (p[1] > hip + .24) * (p[0] < 0))
    s.rag('male_worksuit01', 3400, suit, only=lambda P: abs(P[:, 0]) < .30, tint=(.47, .40, .32), sat=.55, wet=[(0, sh - .10, .16, .17), (.08, hip + .10, .16, .15), (-.12, kn + .08, .08, .12)]); s.rag('shoes04', 640, None, tint=(.34, .28, .22), sat=.4); s.skinTris = (4600, 1900); s.teeth(); s.rot(tint=(.86, .74, .58), own=.5, nose=.9); s.write('#5b5648', 2048, 1024, 80)


@person
def napper():
    """the fat one that lies in the sand and waits: a shirt that has become too small"""
    s = Dead('Napper', sex=1, age=.36, muscle=.25, weight=1., heft=1.75, skin='middleage_caucasian_male', tone='#a3a186', head=1.0, hands=1.08, curl=40, shape={**{k: v * .5 for k, v in GAUNT.items() if 'fat' not in k and 'neck' not in k}, **has({'stomach/stomach-pregnant-incr': .55, 'neck/neck-double-incr': .9})}); s.ray((0, 0, 1)); J = s.J; sh, el, hip, kn = J['upperL'][1], J['foreL'][1], J['hips'][1], J['shinL'][1]
    shirt = torn(.10, 6., .56, lambda p: 1.1 * max(0, hip + .24 - p[1]) / .04 * (p[2] > -.05)); pants = torn(.08, 3., .60, lambda p: 1.1 * max(0, kn - .10 - p[1]) / .05)
    s.rag('male_casualsuit04', 2200, shirt, only=lambda P: P[:, 1] > hip + .09, flat='#7d7768', sat=.9, wet=[(.05, sh - .02, .16, .16), (-.10, hip + .26, .20, .13)]); s.rag('male_casualsuit04', 1900, pants, only=lambda P: P[:, 1] <= hip + .09, tint=(.56, .52, .46), sat=.6, wet=[(.10, hip - .06, .12, .11)]); s.skinTris = (4600, 2000); s.teeth(); s.rot(tint=(.86, .80, .66), own=.35, nose=.9); s.mane('#4a3625', 260, (.05, .95), 1.1, (.03, .075), (.005, .009), tris=2600, seg=4, seed=8); s.write('#7d7768', 2048, 1024, 80)


run()
