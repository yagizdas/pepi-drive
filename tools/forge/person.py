"""Travellers, modelled in Blender on the free (CC0) human of MakeHuman. How to use it: the part "People" in tools/forge/README.md

FORGE_MH: the unpacked data folder of the MPFB add-on (3dobjs, targets, rigs). FORGE_WEAR: the folder with the unpacked asset packs (clothes, hair, eyes, skins).
A person is that body pushed about by its shape targets, dressed, its arms let down, then painted: the skin and cloth pictures only give the folds and the shade, colours, brush marks, dust and worn edges are made here, like on all things of this game.
Axes of the GAME: x left, y up, z forward, feet at 0, metres; the eyes of everybody are 1.56 m high (EYES in art/crowd.js)."""
import json, os, math, sys, time, gzip, glob, zlib, base64, tempfile
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
import bpy, bmesh
import forge as F
from forge import PI, TAU, sin, cos, lin, N, apply

MH = os.environ['FORGE_MH']; WEAR = os.environ['FORGE_WEAR']; OUT = os.environ.get('FORGE_OUT') or F.REPO + '/src/art/crowd'
EYES = 1.56; BONES = ['hips', 'chest', 'head', 'upperL', 'foreL', 'upperR', 'foreR', 'thighL', 'shinL', 'thighR', 'shinR', 'handL', 'handR', 'footL', 'footR']; I = {b: i for i, b in enumerate(BONES)}
g = lambda p: (p[0], -p[2], p[1]); clamp = lambda x, a=0., b=1.: min(b, max(a, x)); smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
_files = {os.path.basename(f)[:-6]: f for f in glob.glob(WEAR + '/**/*.mhclo', recursive=True)}


def obj(path):
    """points, uvs, faces [(points, uvs, group)]"""
    V, T, Fs = [], [], []; gr = ''
    for l in open(path, encoding='utf8', errors='replace'):
        a = l.split()
        if not a: continue
        if a[0] == 'v': V.append([float(x) for x in a[1:4]])
        elif a[0] == 'vt': T.append([float(x) for x in a[1:3]])
        elif a[0] == 'g': gr = a[1] if len(a) > 1 else ''
        elif a[0] == 'f': q = [x.split('/') for x in a[1:]]; Fs.append(([int(x[0]) - 1 for x in q], [int(x[1]) - 1 if len(x) > 1 and x[1] else 0 for x in q], gr))
    return np.array(V), np.array(T or [[0, 0]]), Fs
BASE = None; WEIGHTS = None
def base():
    global BASE, WEIGHTS
    if BASE is None:
        BASE = obj(MH + '/3dobjs/base.obj'); r = json.load(open(MH + '/rigs/standard/weights.game_engine.json'))['weights']; names = [k for k in r if k != 'Root']; W = np.zeros((len(BASE[0]), len(names)))
        for j, k in enumerate(names):
            for i, w in r[k]: W[i, j] = w
        s = W.sum(1); have = np.nonzero(s > .01)[0]; t = KDTree(len(have)); [t.insert(BASE[0][i], i) for i in have]; t.balance()
        for i in np.nonzero(s <= .01)[0]: W[i] = W[t.find(BASE[0][i])[1]]
        WEIGHTS = (names, W / W.sum(1, keepdims=True))
    return BASE
def target(name):
    p = f'{MH}/targets/{name}.target.gz'; a = [l.split() for l in gzip.open(p, 'rt') if l.strip() and not l.startswith('#')]; return np.array([int(x[0]) for x in a], int), np.array([[float(v) for v in x[1:4]] for x in a]).reshape(-1, 3)


class Person:
    """p = Person('Rosa', sex=0, age=.3, muscle=.6, weight=.5, race=dict(caucasian=1), shape={'nose/nose-hump-incr': .6, ...}, skin='young_caucasian_female', tone='#c98f68')
    sex 0 woman .. 1 man. age 0 young .. 1 old. muscle, weight 0..1, .5 the average. shape: names under targets/ (l- and r- are both done when you write *-)
    then p.wear(...), p.hair(...), p.brows(...), pieces of your own in p.head-measures, and p.write(shirt='#...')"""
    def __init__(s, name, sex=1., age=.3, muscle=.5, weight=.5, race=None, shape=None, skin='young_caucasian_male', tone='#c98f68', head=1.24, hands=1.20, curl=26, eyes='brown', build=1., heft=1.6):
        s.name, s.parts, s.gone, s.tone = name, [], set(), tone; V, T, Fs = base(); v = V.copy(); race = race or {'caucasian': 1}
        def add(n, w):
            if abs(w) > .004: i, d = target(n); v[i] += d * w
        A = {'young': 1 - age, 'old': age}; X = {'female': 1 - sex, 'male': sex}; tri = lambda x, lo, mid, hi: {lo: max(0, 1 - 2 * x), mid: 1 - abs(2 * x - 1), hi: max(0, 2 * x - 1)}; MU = tri(muscle, 'minmuscle', 'averagemuscle', 'maxmuscle'); WE = tri(weight, 'minweight', 'averageweight', 'maxweight')
        for a, wa in A.items():
            for x, wx in X.items():
                for r, wr in race.items(): add(f'macrodetails/{r}-{x}-{a}', wa * wx * wr)
                for m, wm in MU.items():
                    for q, wq in WE.items(): add(f'macrodetails/universal-{x}-{a}-{m}-{q}', wa * wx * wm * wq * (heft if q != 'averageweight' or m != 'averagemuscle' else 1))
        for n, w in (shape or {}).items(): [add(n.replace('*-', k), w) for k in (('l-', 'r-') if '*-' in n else ('',))]
        s.body = v; s.age = age; s.sex = sex; s._pose(v, head, hands, curl, build); s.skin(skin); s.eyes(eyes)

    # ---- arms and legs straight down, a slightly bigger head and hands; everything worn goes through the same bend
    def _pose(s, v, head, hands, curl, build):
        gr = {}
        for f, _, n in BASE[2]:
            if n.startswith('joint-'): gr.setdefault(n[6:], set()).update(f)
        J = lambda n: v[list(gr[n])].mean(0); names, W = WEIGHTS; Mx = {}; eye = (J('l-eye') + J('r-eye')) / 2; low = v[[i for f, _, n in BASE[2] if n == 'body' for i in f]][:, 1].min(); k0 = EYES / ((eye[1] - low) * 1.)
        def rot(a, b):                                                  # turns direction a into b
            q = Vector(a).normalized().rotation_difference(Vector(b).normalized()); return np.array(q.to_matrix())
        E = np.eye(3); T_ = {}
        def bone(n, par, pivot, R=E, k=1.): pr, pt = T_[par] if par else (E, np.zeros(3)); L = (R @ E) * k; T_[n] = (pr @ L, pr @ (pivot - L @ pivot) + pt)      # x -> M x + t
        bone('pelvis', None, J('pelvis')); [bone(n, 'pelvis', J('pelvis')) for n in ('spine_01', 'spine_02', 'spine_03')]; bone('neck_01', 'pelvis', J('neck'), E, 1 + (head - 1) * .45); bone('head', 'pelvis', J('head'), E, head); T_['head'] = (T_['head'][0], T_['head'][1] + np.array([0, (T_['neck_01'][0] @ J('head') + T_['neck_01'][1] - J('head'))[1], 0]))
        for q, sd in (('l', 1), ('r', -1)):
            sh, el, ha = J(q + '-shoulder'), J(q + '-elbow'), J(q + '-hand'); bone('clavicle_' + q, 'pelvis', J(q + '-clavicle')); down = np.array([sd * .07, -1, .02]); R1 = rot(el - sh, down); bone('upperarm_' + q, 'pelvis', sh, R1); d2 = R1 @ (ha - el); R2 = np.linalg.inv(R1) @ rot(d2, np.array([sd * .02, -1, .10])) @ R1; bone('lowerarm_' + q, 'upperarm_' + q, el, R2); A2 = T_['lowerarm_' + q][0]; mid = J(q + '-finger-3-1'); R3 = np.linalg.inv(A2) @ rot(A2 @ (mid - ha), np.array([0, -1, .12])) @ A2; bone('hand_' + q, 'lowerarm_' + q, ha, R3, hands)
            across = J(q + '-finger-2-1') - J(q + '-finger-5-1')
            for fi, fn in enumerate(('thumb', 'index', 'middle', 'ring', 'pinky'), 1):
                pr = 'hand_' + q
                for b in (1, 2, 3):
                    p0, p1 = J(f'{q}-finger-{fi}-{b}'), J(f'{q}-finger-{fi}-{b + 1}'); ax = across if fi > 1 else np.cross(p1 - p0, across); ax = Vector(ax / np.linalg.norm(ax)); a = math.radians((curl * (.7 + .12 * fi) if fi > 1 else curl * .4)) * -sd; bone(f'{fn}_0{b}_{q}', pr, p0, np.array(Matrix.Rotation(a, 3, ax))); pr = f'{fn}_0{b}_{q}'
            hip, kn, an = J(q + '-upper-leg'), J(q + '-knee'), J(q + '-ankle'); R1 = rot(kn - hip, np.array([sd * .035, -1, 0])); bone('thigh_' + q, 'pelvis', hip, R1); R2 = np.linalg.inv(R1) @ rot(R1 @ (an - kn), np.array([sd * .01, -1, -.03])) @ R1; bone('calf_' + q, 'thigh_' + q, kn, R2); bone('foot_' + q, 'calf_' + q, an, np.linalg.inv(R1 @ R2)); bone('ball_' + q, 'foot_' + q, an)
        s.M = np.stack([T_[n][0] for n in names]); s.t = np.stack([T_[n][1] for n in names]); s.W = W; at = lambda n, p: T_[n][0] @ p + T_[n][1]
        e = at('head', eye); feet = min(s._bend(v, W)[[i for f, _, n in BASE[2] if n == 'body' for i in f]][:, 1]); s.k = EYES / (e[1] - feet); s.y0 = feet; fin = lambda p: (np.asarray(p) - [0, s.y0, 0]) * s.k; s.fin = fin; s.eye = fin(e)
        s.J = {'hips': fin(at('pelvis', (J('l-upper-leg') + J('r-upper-leg')) / 2)), 'head': fin(at('neck_01', J('neck') * .35 + J('head') * .65))}
        for q, k in (('l', 'L'), ('r', 'R')): s.J.update({'upper' + k: fin(at('upperarm_' + q, J(q + '-shoulder'))), 'fore' + k: fin(at('lowerarm_' + q, J(q + '-elbow'))), 'hand' + k: fin(at('hand_' + q, J(q + '-hand'))), 'thigh' + k: fin(at('thigh_' + q, J(q + '-upper-leg'))), 'shin' + k: fin(at('calf_' + q, J(q + '-knee'))), 'foot' + k: fin(at('foot_' + q, J(q + '-ankle')))})
        s.J['chest'] = s.J['hips'] + [0, .09, -.01]; m = np.zeros((len(names), len(BONES))); own = {'pelvis': 'hips', 'spine_01': 'hips+chest', 'spine_02': 'chest', 'spine_03': 'chest', 'neck_01': 'chest+head', 'head': 'head'}
        for i, n in enumerate(names):
            k = n[-1].upper(); o = own.get(n) or ('chest' if n.startswith('clav') else 'upper' + k if n.startswith('upperarm') else 'fore' + k if n.startswith('lowerarm') else 'thigh' + k if n.startswith('thigh') else 'shin' + k if n.startswith('calf') else 'foot' + k if n[:4] in ('foot', 'ball') else 'hand' + k)
            for b in o.split('+'): m[i, I[b]] = 1 / len(o.split('+'))
        s.toBones = m; s.pt = s.fin(s._bend(v, W)); h = s.pt[(W[:, names.index('head')] > .9) & (np.arange(len(v)) < 13380)]; top = h[h[:, 1] > s.eye[1] + .035]; s.H = dict(x=float(np.abs(top[:, 0]).max()), front=float(top[:, 2].max()), back=float(top[:, 2].min()), top=float(top[:, 1].max()), y=float(s.eye[1]), chin=float(h[h[:, 2] > s.eye[2] - .03][:, 1].min())); s.H['z'] = (s.H['front'] + s.H['back']) / 2; s.H['d'] = (s.H['front'] - s.H['back']) / 2
    def _bend(s, v, W): return np.einsum('ij,jkl,il->ik', W, s.M, v) + W @ s.t

    def _mesh(s, P, Fs, T, W, mat, tris, sharp=60):
        me = bpy.data.meshes.new('p'); me.from_pydata([g(p) for p in P], [], [f for f, _ in Fs]); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array([T[i] for _, t in Fs for i in t]).ravel()); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); [setattr(p, 'use_smooth', True) for p in me.polygons]
        for b, n in enumerate(BONES):
            q = o.vertex_groups.new(name=n)
            for i in np.nonzero(W[:, b] > .004)[0]: q.add([int(i)], float(W[i, b]), 'REPLACE')
        o['tris'] = tris; o['uv'] = 1; o['fine'] = 1.; s.parts.append(o); return o

    # ---- skin
    def skin(s, name, tris=(3000, 1900)):
        V, T, Fs = BASE; s.img = glob.glob(f'{WEAR}/**/skins/{name}/*diffuse*.png', recursive=True)[0]; s.skinFaces = [(f, t) for f, t, n in Fs if n == 'body']; s.skinTris = tris
    def eyes(s, col):
        P, W, T, Fs, D, d = s._fit('low-poly'); im = glob.glob(f'{WEAR}/**/eyes/materials/{col}_eye.png', recursive=True)[0]; m = s.mat(lambda n: (n.mix(1., n.image(im, n.uv(), box=False).outputs[0], (1.25, 1.18, 1.06), 'MULTIPLY'), .2, None)); o = s._mesh(P, Fs, T, W, m, 420); o['fine'] = 1.7; s.eyePts = P
    def _fit(s, name):
        """something worn, bent into the pose: points, weights, uvs, faces"""
        p = _files[name]; d = os.path.dirname(p); L = open(p, encoding='utf8', errors='replace').read().split('\n'); sc = [1, 1, 1]; refs = []; off = []; w = []; ofile = None; i = 0; dele = []; b = s.body; mode = ''
        for l in L:
            a = l.split()
            if not a or a[0].startswith('#'): continue
            if a[0] in ('x_scale', 'y_scale', 'z_scale'): c = 'xyz'.index(a[0][0]); sc[c] = abs(b[int(a[1])][c] - b[int(a[2])][c]) / float(a[3])
            elif a[0] == 'obj_file': ofile = a[1]
            elif a[0] == 'verts': mode = 'v'
            elif a[0] == 'delete_verts': mode = 'd'
            elif mode == 'd' and (a[0].isdigit()):
                j = 0
                while j < len(a):
                    if j + 2 < len(a) and a[j + 1] == '-': dele += range(int(a[j]), int(a[j + 2]) + 1); j += 3
                    else: dele.append(int(a[j])); j += 1
            elif mode == 'v' and a[0].isdigit():
                if len(a) == 1: refs.append([int(a[0])] * 3); w.append([1, 0, 0]); off.append([0, 0, 0])
                else: refs.append([int(x) for x in a[:3]]); w.append([float(x) for x in a[3:6]]); off.append([float(x) for x in a[6:9]] if len(a) > 8 else [0, 0, 0])
        refs, w, off = np.array(refs), np.array(w, float), np.array(off, float); P = np.einsum('ij,ijk->ik', w, b[refs]) + off * sc; cw = np.clip(w, 0, 1); cw /= cw.sum(1, keepdims=True); W = np.einsum('ij,ijk->ik', cw, s.W[refs]); _, T, Fs = obj(d + '/' + ofile); W /= W.sum(1, keepdims=True); return s.fin(s._bend(P, W)), W @ s.toBones, T, [(f, t) for f, t, _ in Fs], dele, d

    def wear(s, name, color, tris=1800, keep=.0, contrast=1., only=None, hide=True, puff=0., pattern=None, dust=.5, img=None, bone=None, fine=1., drop=None):
        """something from the packs. color: '#hex', or f(n, uv, P) -> socket. keep: how much of the picture's own colour stays. only / drop: f(points n x 3) -> bool, which part of it (then the skin below stays, unless hide='all'). puff: metres it stands off. pattern(n, colour) -> colour"""
        P, W, T, Fs, D, d = s._fit(name); im = img or next(iter(sorted(glob.glob(d + '/*iffuse*.png') + glob.glob(d + '/*.png'), key=lambda f: ('orm' in f or '_ao' in f, 'diff' not in f.lower())))); nm = next(iter(glob.glob(d + '/*orm*.png')), None)
        if only is not None or drop is not None:
            ok = only(P) if only else ~drop(P); Fs = [(f, t) for f, t in Fs if all(ok[i] for i in f)]
            if hide == 'all': s.gone.update(D)
        else:
            if hide: s.gone.update(D)
        if hide and only is not None: s.gone.update(i for i in D if only(s.pt[i:i + 1])[0])
        used = sorted({i for f, _ in Fs for i in f}); mp = {j: i for i, j in enumerate(used)}; Fs = [([mp[i] for i in f], t) for f, t in Fs]; P, W = P[used], W[used]
        if bone: W = np.zeros_like(W); W[:, I[bone]] = 1
        o = s._mesh(P, Fs, T, W, s.cloth(color, im, nm, keep, contrast, pattern, dust), tris); o['fine'] = fine
        if puff: q = o.modifiers.new('d', 'DISPLACE'); q.strength = puff; q.mid_level = 0; apply(o)
        return o
    def own(s, o, bone='chest', tris=400, fine=1.):
        """a piece modelled with forge.py (Blender axes, but in place on the body)"""
        apply(o); W = np.zeros((len(o.data.vertices), len(BONES)));
        for q in list(o.vertex_groups): o.vertex_groups.remove(q)
        if callable(bone): B = [bone(np.array([v.co.x, v.co.z, -v.co.y])) for v in o.data.vertices]
        else: B = [{bone: 1.}] * len(o.data.vertices)
        for n in BONES:
            q = o.vertex_groups.new(name=n)
            for i, b in enumerate(B):
                if b.get(n, 0) > .004: q.add([i], b[n], 'REPLACE')
        o['tris'] = tris; o['uv'] = 0; o['fine'] = fine; s.parts.append(o); return o
    def near(s, p, k=4):
        """weights of the body at a point, for own(bone=...)"""
        if not hasattr(s, 'kd'): s.kd = KDTree(13380); [s.kd.insert(s.pt[i], i) for i in range(13380)]; s.kd.balance()
        l = s.kd.find_n(Vector(p), k); w = sum((s.W[i] / (d + .004) for _, i, d in l), np.zeros(s.W.shape[1])); w = (w / w.sum()) @ s.toBones; return {b: float(w[i]) for i, b in enumerate(BONES)}

    # ---- paint. All of it ends in one picture, so these are plain node trees
    def mat(s, f, normal=None):
        m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes.clear(); n = N(m.node_tree); n.uv = lambda warp=0., size=.012: s._uv(n, warp, size); r = f(n); c, ro = r[0], r[1]; hh = r[2] if len(r) > 2 else None; nor = None
        if normal: x = n.new('ShaderNodeNormalMap'); x.uv_map = 'UVMap'; n.put(x.inputs[1], n.image(normal, n.uv(), True, box=False).outputs[0]); nor = x.outputs[0]
        if hh is not None:
            b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .003; n.put(b.inputs['Height'], hh); nor is not None and n.put(b.inputs['Normal'], nor); nor = b.outputs[0]
        # the last coat, the same on everything: strokes, light edges, dark hollows, a warm light from above
        big, mid = n.noise(.09, len(s.parts) * 1.7), n.noise(.018, 3.1, 4., .65, (1, 1, .45)); c = n.mix(.30, c, n.mix(1., c, n.step(big, .3, .7, .62, 1.38), 'MULTIPLY')); c = n.mix(.22, c, n.mix(1., c, n.step(mid, .35, .65, .55, 1.45), 'MULTIPLY')); e = n.sub(1., n.ao(.006, True, 12)); c = n.mix(n.mul(n.step(e, .10, .42), .30), c, n.mix(1., c, (1.7, 1.62, 1.5), 'MULTIPLY')); c = n.mix(1., c, n.step(n.up(), -1., .8, .80, 1.08), 'MULTIPLY'); n.seat(c, ro, 0., 0., nor); return m
    def _uv(s, n, warp, size):
        u = n.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; u = u.outputs[0]
        if warp: t = n.new('ShaderNodeTexNoise'); n.put(t.inputs['Vector'], n.pos(1 / size)); t.inputs['Scale'].default_value = 1.; t.inputs['Detail'].default_value = 2.; a = n.new('ShaderNodeVectorMath', operation='SUBTRACT'); n.put(a.inputs[0], t.outputs['Color']); a.inputs[1].default_value = (.5, .5, .5); b = n.new('ShaderNodeVectorMath', operation='SCALE'); n.put(b.inputs[0], a.outputs[0]); b.inputs[3].default_value = warp; c = n.new('ShaderNodeVectorMath', operation='ADD'); n.put(c.inputs[0], u); n.put(c.inputs[1], b.outputs[0]); u = c.outputs[0]
        return u
    def cloth(s, color, im=None, nm=None, keep=0., contrast=1., pattern=None, dust=.5, rough=.92):
        def f(n):
            uv = n.uv(.004); c = lin(color) if isinstance(color, str) else color(n, uv)
            if im: t = n.image(im, uv, box=False).outputs[0]; l = n.math('POWER', n.math('DIVIDE', n.lum(t), max(.01, F._mean(im) if False else _mean(im))), contrast); c = n.mix(keep, n.mix(1., c, n.math('MINIMUM', n.math('MAXIMUM', l, .25), 2.2), 'MULTIPLY'), t)
            if pattern: c = pattern(n, c)
            sp = n.new('ShaderNodeSeparateXYZ'); n.put(sp.inputs[0], n.new('ShaderNodeNewGeometry').outputs['Position']); z = sp.outputs[2]; q = n.mul(n.step(n.add(z, n.mul(n.sub(n.noise(.05, 7.), .5), .5)), .55, -.05), dust); c = n.mix(q, c, n.mix(.55, n.mix(1., n.mix(.5, c, (.5, .5, .5)), (.9, .62, .36), 'MULTIPLY'), lin('#a07c4e'))); stain = n.step(n.noise(.11, 9.4, 6., .7), .60, .74); c = n.mix(n.mul(stain, .22 + .2 * dust), c, n.mix(1., c, (.55, .45, .34), 'MULTIPLY')); return c, rough
        return s.mat(f, nm)
    def plain(s, color, rough=.8, dust=.2, bump=None):
        """for pieces of your own"""
        return s.mat(lambda n: (lambda c: (n.mix(n.mul(n.step(n.up(), .2, .95), dust), c, lin('#b2946a')), rough, bump(n) if bump else None))(lin(color) if isinstance(color, str) else color(n)))

    def cowl(s, mat, lift=.012, edge=None, tris=900, low=None):
        """something tight over the skull: scarf, cap, helmet lining. edge(angle) -> how far down it reaches, measured from the middle of the head (y); angle 0 = front, pi = back"""
        bm = bmesh.new(); R = []; nu, nv = 28, 9; edge = edge or (lambda a: .05 - .03 * cos(a) * -1)
        for j in range(nv + 1):
            r = []
            for i in range(nu):
                a = TAU * i / nu; e = edge(a if a < PI else TAU - a); lat0 = math.asin(clamp((max(e, -.085) - .035) / .11, -.95, .95)); lat = PI / 2 * .985 * (1 - j / nv) + lat0 * j / nv; d = (sin(a) * cos(lat), sin(lat), cos(a) * cos(lat)); p, n_ = s.ray(d); q = p + np.array(d) * (lift(a, j / nv) if callable(lift) else lift); r.append(bm.verts.new(g(q)))
            R.append(r)
        for a, b in zip(R, R[1:]):
            for i in range(nu): bm.faces.new([a[i], a[(i + 1) % nu], b[(i + 1) % nu], b[i]])
        bm.faces.new(R[0]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = F._obj(bm, mat, (0, 0, 0), (0, 0, 0), 70); F.solid(o, .004); s.rim = [np.array([v.co.x, v.co.z, -v.co.y]) for v in o.data.vertices][-nu - 0:] if False else None; return s.own(o, 'head', tris)

    def face(s, x, y, off=0.):
        """the point on the front of the face at x, y"""
        s.ray((0, 0, 1)); h = s.tree.ray_cast(Vector((x, y, 1.)), Vector((0, 0, -1)), 2.); return np.array(h[0]) + [0, 0, off] if h[0] else np.array([x, y, s.H['z']])
    def under(s, lo, hi):
        """no skin between these heights (legs and trunk, not the arms): trousers are on top of it and would let it through when a knee bends"""
        arm = (s.W[:13380] @ s.toBones)[:, [3, 4, 5, 6, 11, 12]].sum(1) > .3; y = s.pt[:13380, 1]; s.gone.update(np.nonzero(~arm & (y > lo) & (y < hi))[0].tolist())
    def finishSkin(s, **k):
        """the skin that still shows: head and trunk, and the arms"""
        arm = (s.W @ s.toBones)[:, [3, 4, 5, 6, 11, 12]].sum(1) > .5; L = s.skinFaces; s.ray((0, 0, 1))
        for part, tr in ((lambda f: not all(arm[i] for i in f), s.skinTris[0]), (lambda f: all(arm[i] for i in f), s.skinTris[1])): s._skinPart([q for q in L if part(q[0])], tr, **k)
    def _skinPart(s, Fall, tris, stubble=0., stub_color='#4a3a30', lips=None, blush=.5, dirt=.25, lid='#3a2620', freckles=0., brow='#2c1d14', scars=None):
        V, T, _ = BASE; Fs = [(f, t) for f, t in Fall if not all(i in s.gone for i in f)]
        if not Fs: return
        used = sorted({i for f, _ in Fs for i in f}); mp = {j: i for i, j in enumerate(used)}; P = s.pt[used]; 
        im = s.img; tone = s.tone
        def f(n):
            t = n.image(im, n.uv(.0022, .006), box=False).outputs[0]; r = n.mix(1., t, tuple(b / max(.02, a) for a, b in zip(_mean3(im), lin(tone))), 'MULTIPLY'); r = n.mix(.38, r, lin(tone)); A = lambda k: (lambda a: a.outputs['Fac'])(n.new('ShaderNodeAttribute', attribute_name=k)); r = n.mix(n.mul(A('blush'), blush), r, n.mix(1., r, (1.28, .66, .54), 'MULTIPLY')); r = n.mix(A('lid'), r, lin(lid))
            if lips: r = n.mix(n.mul(A('lips'), .75), r, lin(lips))
            if stubble: r = n.mix(n.mul(n.mul(A('beard'), n.step(n.noise(.0035, 2., 2.), .30, .62)), stubble), r, lin(stub_color))
            if freckles: r = n.mix(n.mul(n.mul(A('blush'), n.step(n.voronoi(.0065, 4.), .34, .22)), freckles), r, n.mix(1., r, (.62, .42, .30), 'MULTIPLY'))
            q = n.mul(n.step(n.noise(.045, 5.5, 6., .7), .52, .72), dirt); r = n.mix(q, r, n.mix(1., r, (.60, .46, .34), 'MULTIPLY')); return r, .55
        o = s._mesh(P, [([mp[i] for i in q], t) for q, t in Fs], T, (s.W @ s.toBones)[used], s.mat(f), tris); H, e = s.H, s.eye; X, Y, Z = P[:, 0], P[:, 1], P[:, 2]; head = (s.W @ s.toBones)[used][:, 2] > .7; face = head * smooth(-.02, .03, Z - H['z']); hy = H['y'] - H['chin']; blob = lambda x, y, r: np.exp(-(((np.abs(X) - x) ** 2 + (Y - y) ** 2) / r ** 2)) * face
        hd = s.pt[:13380][(s.W[:13380] @ s.toBones)[:, 2] > .95]; tip = hd[np.argmax(hd[:, 2])]; k = KDTree(len(s.eyePts)); [k.insert(p, i) for i, p in enumerate(s.eyePts)]; k.balance(); de = np.array([k.find(p)[2] if h else 1 for p, h in zip(P, head)]); ears = head * smooth(.75, 1., np.abs(X) / np.abs(hd[:, 0]).max()) * (np.abs(Z - H['z']) < .06); kn = np.maximum((s.W @ s.toBones)[used][:, 11], (s.W @ s.toBones)[used][:, 12]) * .35; my = tip[1] - (tip[1] - H['chin']) * .40
        at = {'blush': np.clip(blob(.045, tip[1] + .008, .026) + 1.1 * blob(0, tip[1] + .002, .016) + ears * .8 + kn, 0, 1), 'lid': np.clip(smooth(.0042, .0012, de) * (Z > e[2] - .02), 0, 1) * .75, 'lips': np.exp(-((X / .024) ** 4 + ((Y - my) / .0085) ** 4)) * face, 'beard': head * smooth(H['y'] - hy * .42, H['y'] - hy * .60, Y) * smooth(-.045, -.005, Z - H['z']) * smooth(H['chin'] - .05, H['chin'] - .015, Y)}
        s.lipY = my; s.tip = tip
        for n, a in at.items(): q = o.data.attributes.new(n, 'FLOAT', 'POINT'); q.data.foreach_set('value', a.astype(np.float32))
        o['fine'] = 1.55; o['skin'] = 1; s.skinObj = o; return o

    # ---- hair out of locks: each a flat pointed tube that starts on the head and follows a direction
    def ray(s, p, d=None):
        """the point of the head seen from its middle in the direction p"""
        from mathutils.bvhtree import BVHTree
        if not hasattr(s, 'tree'): Fh = [f for f, _ in s.skinFaces]; s.tree = BVHTree.FromPolygons([tuple(x) for x in s.pt[:13380]], Fh)
        c = Vector((0, s.H['y'] + .035, s.H['z'])); d = Vector(p).normalized(); h = s.tree.ray_cast(c + d * .4, -d, .5); return (np.array(h[0]), np.array(h[1])) if h[0] else (np.array(c + d * .1), np.array(d))
    def locks(s, roots, mat, tris=1500, seg=5, sides=5, bone='head'):
        """roots: [(start, [directions along it], length, width, thick)]: every lock is a tapered strand from start; directions are followed one after the other"""
        bm = bmesh.new()
        for p, dirs, L, w, th in roots:
            p = np.array(p, float); pts = [p]; n = seg
            for i in range(n): t = i / max(1, n - 1) * (len(dirs) - 1); a = int(min(t, len(dirs) - 2)) if len(dirs) > 1 else 0; d = np.array(dirs[a], float) * (1 - (t - a)) + np.array(dirs[min(a + 1, len(dirs) - 1)], float) * (t - a); p = p + d / (np.linalg.norm(d) + 1e-9) * L / n; pts.append(p)
            c = np.array([0, s.H['y'], s.H['z']]); rings = []
            for i, q in enumerate(pts):
                t = pts[min(i + 1, n)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-9; o = q - c; o -= t * o.dot(t); o /= np.linalg.norm(o) + 1e-9; b = np.cross(t, o); u = i / n; r = (.55 + .9 * u if u < .5 else 1.) * (1 - max(0, u - .55) / .45 * .92); rings.append([bm.verts.new(g(q + b * cos(a) * w / 2 * r + o * sin(a) * th / 2 * r)) for a in [TAU * k / sides for k in range(sides)]])
            for a, b in zip(rings, rings[1:]):
                for k in range(sides): bm.faces.new([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]])
            bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return s.own(F._obj(bm, mat, (0, 0, 0), (0, 0, 0), 70), bone, tris)
    def strands(s, color, light=1.5, dark=.45, rough=.7):
        """paint for hair"""
        return s.mat(lambda n: (lambda st: (n.mix(st, tuple(v * dark for v in lin(color)), n.mix(n.step(n.noise(.05, 1.), .4, .7), lin(color), tuple(min(1, v * light) for v in lin(color)))), rough, st))(n.step(n.noise(.0055, 6., 3., .6, (1, 1, .16)), .32, .66)))
    def brows(s, color, w=.030, h=.0085, up=.0, tilt=0., x=.032, y=None, thick=.006):
        """two thick painted eyebrows"""
        H = s.H; y = (y if y is not None else s.eye[1] + .021) + up; m = s.strands(color); L = []
        for sd in (1, -1):
            pts = []
            for i in range(7):
                t = i / 6; X = sd * (x - w / 2 + w * t); Y = y + tilt * (t - .5) * .02 + .005 * sin(PI * min(1, t * 1.15)); h_ = s.tree.ray_cast(Vector((X, Y, 1.)), Vector((0, 0, -1)), 2.) if hasattr(s, 'tree') else (s.ray((0, 0, 1)), s.tree.ray_cast(Vector((X, Y, 1.)), Vector((0, 0, -1)), 2.))[1]; pts.append((X, Y, h_[0].z + thick * .18))
            o = F.tube([g(p) for p in pts], 1., m, seg=6, res=2, radii=[.35, .9, 1.1, 1.1, .95, .7, .25]) if False else None; bm = bmesh.new(); R = []
            for i, p in enumerate(pts): q = (.45, 1, 1.1, 1.05, .9, .65, .2)[i]; R.append([bm.verts.new(g((p[0], p[1] + h / 2 * q * cos(a), p[2] + thick * q * sin(a) * .6))) for a in [TAU * k / 6 for k in range(6)]])
            for a, b in zip(R, R[1:]):
                for k in range(6): bm.faces.new([a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]])
            bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s.own(F._obj(bm, m, (0, 0, 0), (0, 0, 0), 80), 'head', 90, 1.4)

    # ---- one mesh, one picture
    def write(s, shirt, tex=768, nor=512, q=82):
        S0.append(('built', round(time.time() - S0[0], 1))); quick = F.QUICK; sc = bpy.context.scene; L = []; up = 1
        if quick: tex, nor = 512, 256
        for o in s.parts:
            apply(o); lo = o.copy(); lo.data = o.data.copy(); sc.collection.objects.link(lo); n = sum(len(p.vertices) - 2 for p in lo.data.polygons)
            if n > o['tris']: m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = o['tris'] / n; m.use_collapse_triangulate = True; apply(lo)
            me = lo.data; [setattr(p, 'use_smooth', True) for p in me.polygons]; me.set_sharp_from_angle(angle=math.radians(75)); a = me.uv_layers.get('UVMap')
            if a is None: a = me.uv_layers.new(name='UVMap')
            me.uv_layers.active = a; L.append((o, lo))
        def edit(l):
            for x in sc.collection.all_objects: x.select_set(False)
            for x in l: x.select_set(True)
            bpy.context.view_layer.objects.active = l[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        for o, lo in L:
            if not o['uv']: edit([lo]); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.); bpy.ops.object.mode_set(mode='OBJECT')
        edit([lo for _, lo in L]); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        for o, lo in L:
            u = lo.data.uv_layers['UVMap'].data; a = np.empty(len(u) * 2, np.float32); u.foreach_get('uv', a); u.foreach_set('uv', a * o['fine'])
        edit([lo for _, lo in L]); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=2.5 / tex, shape_method='CONCAVE' if not quick else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT')
        imgs = {k: bpy.data.images.new(k, z, z, alpha=False) for k, z in (('c', tex), ('n', nor))}; imgs['n'].colorspace_settings.name = 'Non-Color'; imgs['c'].generated_color = (.3, .25, .2, 1); imgs['n'].generated_color = (.5, .5, 1, 1); b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .012; b.max_ray_distance = .05; b.margin = 5; b.margin_type = 'EXTEND'; b.use_clear = False; sc.cycles.use_denoising = False
        for _, lo in L: lo.hide_render = True
        for o, lo in L:
            for x in sc.collection.all_objects: x.select_set(False)
            o.select_set(True); lo.select_set(True); lo.hide_render = False; bpy.context.view_layer.objects.active = lo; mats = [m for m in o.data.materials if m]
            tm = bpy.data.materials.new('t'); tm.use_nodes = True; im = tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active = im; lo.data.materials.clear(); lo.data.materials.append(tm)
            for k in ('c', 'n'):
                im.image = imgs[k]
                for m in mats:
                    n = N(m.node_tree); out = m.node_tree.nodes['F_out']
                    if k == 'c':
                        a = n.new('ShaderNodeAmbientOcclusion', samples=16); a.inputs['Distance'].default_value = .07; e = n.new('ShaderNodeEmission'); n.put(e.inputs[0], n.mix(1., m.node_tree.nodes['F_color'].outputs[0], n.lerp(.62, 1., n.math('POWER', a.outputs['AO'], 1.25)), 'MULTIPLY')); m.node_tree.links.new(e.outputs[0], out.inputs[0])
                    else: m.node_tree.links.new(n.t.nodes[[x.name for x in n.t.nodes if x.type == 'BSDF_PRINCIPLED'][0]].outputs[0], out.inputs[0])
                S0.append((k, o.name, round(time.time() - S0[0], 1))); sc.cycles.samples = (4 if quick else 24) if k == 'c' else (2 if quick else 10); bpy.ops.object.bake(type='EMIT' if k == 'c' else 'NORMAL', **({} if k == 'c' else {'normal_space': 'TANGENT'}))
            lo.hide_render = True
        pics = {}
        for k in imgs:
            f = os.path.join(tempfile.gettempdir(), f'person{os.getpid()}{k}.webp'); imgs[k].file_format = 'WEBP'; imgs[k].save(filepath=f, quality=q if k == 'c' else q + 4); pics[k] = base64.b64encode(open(f, 'rb').read()).decode(); os.remove(f)
        rows = []; idx = []; S_ = 1.
        for o, lo in L:
            wn = lo.modifiers.new('w', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 50; t = lo.modifiers.new('t', 'TRIANGULATE'); t.keep_custom_normals = True; apply(lo); me = lo.data; nl = len(me.loops); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); K = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', K); Q = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', Q); Q = Q.reshape(-1, 3); U = np.empty(nl * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', U); U = U.reshape(-1, 2); fl = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); names = {q_.index: I[q_.name] for q_ in lo.vertex_groups if q_.name in I}; B = np.zeros((len(P), 3), np.int32)
            for v in me.vertices:
                w = sorted(((x.weight, names[x.group]) for x in v.groups if x.group in names), reverse=True)[:2]; w = w or [(1, 1)]; a = w[0]; b_ = w[1] if len(w) > 1 else (0, a[1]); B[v.index] = (a[1], b_[1], round(255 * b_[0] / (a[0] + b_[0])))
            rows.append(np.concatenate([np.round(fl(P)[K] * 8000), np.round(fl(Q) * 127), np.round(np.clip(np.stack([U[:, 0], 1 - U[:, 1]], 1), 0, 1) * 4095), B[K]], 1).astype(np.int32))
        R = np.concatenate(rows); uq, inv = np.unique(R, axis=0, return_inverse=True); inv = inv.ravel(); first = np.full(len(uq), len(inv)); np.minimum.at(first, inv, np.arange(len(inv))); order = np.argsort(first, kind='stable'); rank = np.empty_like(order); rank[order] = np.arange(len(order)); uq = uq[order]; inv = rank[inv]; zz = lambda c: (lambda d: ((d << 1) ^ (d >> 31)))(np.diff(c, prepend=0).astype(np.int32)); two = lambda a: (a & 255).astype(np.uint8).tobytes() + (a >> 8 & 255).astype(np.uint8).tobytes(); top = np.maximum.accumulate(np.concatenate([[-1], inv[:-1]])) + 1
        raw = b''.join(two(zz(uq[:, i])) for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)) + two(top - inv); out = {'name': s.name, 'tone': s.tone, 'shirt': shirt, 'joint': {k: [round(float(x), 4) for x in v] for k, v in s.J.items()}, 'n': len(uq), 'i': len(inv), 'd': base64.b64encode(zlib.compress(raw, 9)[2:-4]).decode(), 'tex': pics}; os.makedirs(OUT, exist_ok=True); js = json.dumps(out, separators=(',', ':')); open(f'{OUT}/{s.name.lower()}.json', 'w', newline='').write(js); lst = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json')); open(f'{OUT}/index.js', 'w', newline='').write('// written by tools/forge/person.py. New people go to the end of ORDER in art/crowd.js: friends know each other by their place\n' + ''.join(f"import {n} from './{n}.json';\n" for n in lst) + 'export default { ' + ', '.join(lst) + ' };\n')
        if os.environ.get('FORGE_TIME'): print(S0)
        if os.environ.get('FORGE_KEEP'): bpy.ops.wm.save_as_mainfile(filepath=f'{F.CACHE}/{s.name}.blend')
        print(f'DONE {s.name}: {len(inv) // 3} triangles, {len(js) // 1024} KB (pictures {sum(map(len, pics.values())) // 1024}), {time.time() - S0[0]:.0f} s')


S0 = [0]; _m = {}
def _px(path):
    im = bpy.data.images.load(path, check_existing=True); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, im.channels)[::7]; a = a[a[:, 3] > .5] if im.channels == 4 and (a[:, 3] > .5).any() else a; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)[:, :3]
def _mean3(path):
    if path not in _m: _m[path] = _px(path).mean(0)
    return _m[path]
def _mean(path): return float(_mean3(path) @ np.array([.2126, .7152, .0722]))



PEOPLE = {}
def person(f): PEOPLE[f.__name__] = f; return f
def run():
    for n in F.ARGS or list(PEOPLE):
        if n not in PEOPLE: print('nobody here called', n); continue
        F.fresh(); _m.clear(); S0[:] = [time.time()]; PEOPLE[n]()
