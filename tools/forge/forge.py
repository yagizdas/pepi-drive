"""Things for the game, modelled in Blender and baked down to one small mesh with one small picture.   How to use it: tools/forge/README.md

    blender -b --factory-startup --python tools/forge/make/<file>.py -- [name ...]        writes src/art/things/<name>.json
"""
import bpy, bmesh, os, sys, math, json, zlib, base64, tempfile, urllib.request, urllib.parse, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(HERE + '/../..'); OUT = os.environ.get('FORGE_OUT') or REPO + '/src/art/things'
CACHE = os.environ.get('FORGE_CACHE') or os.path.join(tempfile.gettempdir(), 'forge'); UA = {'User-Agent': 'asset-fetch/1.0'}
PI, TAU, sin, cos = math.pi, math.tau, math.sin, math.cos
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; QUICK = '-q' in ARGS; ARGS = [a for a in ARGS if a != '-q']      # -q: a rough bake to judge the shape by, five times as fast


class S: part = ''; detail = False; moves = {}; t0 = 0


def G(x, y, z):
    """a point of the game (y up, label side +z) in Blender (z up, label side -y)"""
    return Vector((x, -z, y))


def lin(c):
    """'#rrggbb' or (r, g, b) as seen on a screen -> linear"""
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c[:3])


# ------------------------------------------------------------------ files from Poly Haven (CC0)
def _get(url, to):
    if os.path.exists(to): return to
    os.makedirs(os.path.dirname(to), exist_ok=True)
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read(); t = to + '.%d.tmp' % os.getpid(); open(t, 'wb').write(b); os.replace(t, to); return to
        except Exception as e:
            if i == 3: raise
            time.sleep(1.5)


def _files(name): return json.load(open(_get('https://api.polyhaven.com/files/' + name, f'{CACHE}/files/{name}.json')))


def tex_files(name, res='1k'):
    j, o = _files(name), {}
    for k, l in (('col', ('Diffuse', 'diff', 'col_01', 'col_1')), ('rough', ('Rough',)), ('disp', ('Displacement',))):
        for n in l:
            if n in j: u = j[n][res]['jpg']['url']; o[k] = _get(u, f'{CACHE}/tex/{name}_{k}_{res}.jpg'); break
    return o


def model_dir(name, res='1k'):
    d = f'{CACHE}/m/{name}'
    if not os.path.exists(d + '/m.gltf'):
        g = _files(name)['gltf'][res]['gltf']
        for p, f in g['include'].items(): _get(f['url'], f'{d}/{p}')
        _get(g['url'], d + '/m.gltf')
    return d


# ------------------------------------------------------------------ node trees, written like sums
class N:
    def __init__(self, tree): self.t = tree; self.x = 0
    def new(self, kind, **k):
        n = self.t.nodes.new(kind); self.x += 30; n.location = (self.x, -self.x % 400)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, sock)
        elif isinstance(v, (tuple, list, Vector)) and sock.type == 'RGBA': sock.default_value = (*v[:3], 1)
        elif sock.type == 'RGBA': sock.default_value = (v, v, v, 1)
        else: sock.default_value = v
    def math(self, op, a, b=0., c=0., clamp=False):
        n = self.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): self.put(n.inputs[i], v)
        return n.outputs[0]
    def add(self, a, b): return self.math('ADD', a, b)
    def sub(self, a, b): return self.math('SUBTRACT', a, b)
    def mul(self, a, b): return self.math('MULTIPLY', a, b)
    def clamp(self, a): return self.math('ADD', a, 0., clamp=True)
    def step(self, a, lo, hi, x0=0., x1=1.):
        """smoothstep from lo to hi"""
        n = self.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, v in enumerate((a, lo, hi, x0, x1)): self.put(n.inputs[i], v)
        return n.outputs[0]
    def mix(self, f, a, b, how='MIX'):
        """colours"""
        n = self.new('ShaderNodeMix', data_type='RGBA', blend_type=how); self.put(n.inputs[0], f); self.put(n.inputs[6], a); self.put(n.inputs[7], b); return n.outputs[2]
    def lerp(self, f, a, b):
        """numbers"""
        n = self.new('ShaderNodeMix', data_type='FLOAT'); self.put(n.inputs[0], f); self.put(n.inputs[2], a); self.put(n.inputs[3], b); return n.outputs[0]
    def pos(self, scale=1., off=0., stretch=(1, 1, 1)):
        g = self.new('ShaderNodeNewGeometry').outputs['Position']; m = self.new('ShaderNodeMapping'); self.put(m.inputs[0], g); m.inputs['Location'].default_value = (off, off * 1.7, off * 2.3); m.inputs['Scale'].default_value = tuple(s * scale for s in stretch); return m.outputs[0]
    def noise(self, size, off=0., detail=5., rough=.6, stretch=(1, 1, 1)):
        """0..1 around .5; size: metres from one blot to the next"""
        n = self.new('ShaderNodeTexNoise'); self.put(n.inputs['Vector'], self.pos(1 / size, off, stretch)); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; return n.outputs['Fac']
    def voronoi(self, size, off=0., feature='F1'):
        n = self.new('ShaderNodeTexVoronoi', feature=feature); self.put(n.inputs['Vector'], self.pos(1 / size, off)); n.inputs['Scale'].default_value = 1.; return n.outputs['Distance']
    def ao(self, dist, inside=False, n=24):
        a = self.new('ShaderNodeAmbientOcclusion', samples=n, inside=inside, only_local=True); a.inputs['Distance'].default_value = dist; return a.outputs['AO']
    def up(self):
        s = self.new('ShaderNodeSeparateXYZ'); self.put(s.inputs[0], self.new('ShaderNodeNewGeometry').outputs['Normal']); return s.outputs[2]
    def lum(self, c): n = self.new('ShaderNodeRGBToBW'); self.put(n.inputs[0], c); return n.outputs[0]
    def image(self, path, vec, raw=False, box=True, wrap=True):
        im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'
        n = self.new('ShaderNodeTexImage', image=im, projection='BOX' if box else 'FLAT', extension='REPEAT' if wrap else 'CLIP')
        if box: n.projection_blend = .25
        self.put(n.inputs[0], vec); return n
    def seat(self, color, rough, metal=0., tint=0., normal=None):
        """ends the tree: these are the sockets the baker reads"""
        b = self.new('ShaderNodeBsdfPrincipled'); self.put(b.inputs['Base Color'], color); self.put(b.inputs['Roughness'], rough); self.put(b.inputs['Metallic'], metal)
        if normal is not None: self.put(b.inputs['Normal'], normal)
        o = self.new('ShaderNodeOutputMaterial', name='F_out'); self.t.links.new(b.outputs[0], o.inputs[0])
        for k, v in (('F_color', color), ('F_rough', rough), ('F_metal', metal), ('F_tint', tint)):
            r = self.new('NodeReroute', name=k); r.socket_idname = 'NodeSocketColor' if k == 'F_color' else 'NodeSocketFloat'
            if not isinstance(v, bpy.types.NodeSocket):
                q = self.new('ShaderNodeRGB' if k == 'F_color' else 'ShaderNodeValue')
                if k == 'F_color': q.outputs[0].default_value = (*(v if isinstance(v, (tuple, list)) else (v,) * 3)[:3], 1)
                else: q.outputs[0].default_value = v
                v = q.outputs[0]
            self.t.links.new(v, r.inputs[0])
        self.principled = b; return b


_seed = [0]


def _mean(path):
    k = path + '.mean'
    if os.path.exists(k): return float(open(k).read())
    im = bpy.data.images.load(path, check_existing=True); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3] @ np.array([.2126, .7152, .0722]); m = float(a.mean()); open(k, 'w').write(str(m)); return m      # pixels of a picture are linear or not as its colour space says; close enough


def surface(name, color='#808080', tex=None, size=.35, own=0., contrast=1., rough=.55, metal=0., bump=.25, soft=.0012, wear=.35, worn='#8f8b84', worn_metal=1., worn_rough=.38, wear_width=.0025, dirt=.45, dirt_color='#1d1611', dirt_size=.05,
            rust=0., rust_color='#6b3517', dust=0., dust_color='#a88f66', blotch=.18, scratch=.25, tint=False, grain=None, coat=None):
    """A worn surface.
    color: what it is painted or made of. tex: a Poly Haven texture laid over it from all sides, `size` metres to a repeat; own 0..1: how much of the photo's own colour is kept (0: only its light and dark); grain 'x'|'y'|'z': turn the photo so that its grain runs along that axis
    soft: edges look rounded by this much. wear 0..1: worn through at the edges to `worn` (bare metal, or the lighter colour under plastic: then worn_metal=0). dirt 0..1: in the corners and hollows. rust 0..1: patches. dust 0..1: lies on top
    blotch: large faded patches. scratch: fine scratches. tint=True: the game may colour the painted part (a can in the colour of its liquid): make color a light grey then
    coat(n, color, rough, metal, m) -> (color, rough, metal): your own nodes on top, n is the tree (class N), m the masks"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); n = N(m.node_tree); _seed[0] += 1; off = _seed[0] * 3.17
    base = lin(color); h = None; r = rough
    big, mid, fine = n.noise(.16, off), n.noise(.035, off + 1), n.noise(.006, off + 2, 8., .7)
    if tex:
        f = tex_files(tex); st = {'x': (0, PI / 2, 0), 'z': (0, 0, 0), 'y': (PI / 2, 0, 0)}.get(grain); v = n.pos(1 / size, off)
        if grain and st != (0, 0, 0): mp = n.new('ShaderNodeMapping'); n.put(mp.inputs[0], v); mp.inputs['Rotation'].default_value = st; v = mp.outputs[0]
        im = n.image(f['col'], v); l = n.math('POWER', n.math('DIVIDE', n.lum(im.outputs[0]), max(.004, _mean(f['col']))), contrast); c = n.mix(own, n.mix(1., base, n.math('MINIMUM', l, 2.4), 'MULTIPLY'), im.outputs[0])
        if 'rough' in f: r = n.clamp(n.add(rough, n.mul(n.sub(n.image(f['rough'], v, True).outputs[0], .5), .5)))
        h = n.image(f['disp'], v, True).outputs[0] if 'disp' in f else l
    else: c = n.mix(1., base, 1., 'MULTIPLY')
    c = n.mix(blotch, c, n.mix(1., c, n.step(big, .3, .7, .45, 1.6), 'MULTIPLY')); c = n.mix(blotch * .6, c, n.mix(1., c, n.step(fine, .3, .7, .5, 1.5), 'MULTIPLY')); r = n.clamp(n.add(r, n.mul(n.sub(mid, .5), .35)))
    painted = 1.; met = metal; masks = {'big': big, 'mid': mid, 'fine': fine}
    if scratch:
        s1 = n.noise(.02, off + 5, 3., .5, (1, 14, 1)); s2 = n.noise(.02, off + 6, 3., .5, (14, 1.5, 3)); sc = n.mul(n.math('MAXIMUM', n.step(s1, .66, .70), n.step(s2, .67, .71)), n.step(mid, .45, .6)); masks['scratch'] = sc
        c = n.mix(n.mul(sc, scratch), c, n.mix(.5, c, lin(worn))); r = n.clamp(n.add(r, n.mul(sc, .2 * scratch)))
    edge = n.sub(1., n.ao(wear_width * 2.2, True)); cav = n.sub(1., n.ao(.018)); masks['edge'] = edge; masks['cavity'] = cav
    if wear:
        w = n.step(n.add(edge, n.add(n.mul(n.sub(mid, .5), .9), n.mul(n.sub(fine, .5), .5))), .62 - wear * .34, .72 - wear * .30); masks['worn'] = w
        c = n.mix(w, c, n.mix(.35, lin(worn), n.mix(1., lin(worn), n.step(fine, .3, .7, .5, 1.4), 'MULTIPLY'))); r = n.lerp(w, r, worn_rough); met = n.lerp(w, met, worn_metal); painted = n.sub(1., w)
    if rust:
        q = n.step(n.add(n.add(n.mul(n.noise(.07, off + 8, 8., .68), 1.), n.mul(cav, .25)), n.mul(edge, .30)), .80 - rust * .38, .88 - rust * .38); rc = n.mix(n.step(fine, .3, .7), lin(rust_color), n.mix(n.step(mid, .4, .6), tuple(v * .35 for v in lin(rust_color)), lin('#a5602c'))); masks['rust'] = q
        c = n.mix(q, c, rc); r = n.lerp(q, r, .92); met = n.lerp(q, met, 0.); painted = n.mul(painted, n.sub(1., q))
    if dirt:
        d = n.clamp(n.mul(n.add(n.step(n.add(n.mul(cav, 1.25), n.mul(n.sub(mid, .5), .7)), .22, .85), n.mul(n.step(n.noise(dirt_size * 2.4, off + 11, 7., .65), .52, .78), .55)), dirt)); masks['dirt'] = d
        c = n.mix(d, c, n.mix(.25, lin(dirt_color), c)); r = n.lerp(n.mul(d, .8), r, .88); met = n.lerp(d, met, 0.)
    if dust: u = n.mul(n.mul(n.step(n.up(), .25, .95), n.step(n.add(mid, n.mul(big, .5)), .5, .95)), dust); c = n.mix(u, c, lin(dust_color)); r = n.lerp(u, r, .95); met = n.lerp(u, met, 0.)
    if coat: c, r, met = coat(n, c, r, met, masks)
    nor = None
    if soft: b = n.new('ShaderNodeBevel', samples=8); b.inputs['Radius'].default_value = soft; nor = b.outputs[0]
    if bump:
        hh = n.mul(fine, .35) if h is None else n.add(h, n.mul(fine, .15))
        if 'worn' in masks: hh = n.sub(hh, n.mul(masks['worn'], .35))
        if 'rust' in masks: hh = n.add(hh, n.mul(n.mul(masks['rust'], fine), 1.2))
        p = n.new('ShaderNodeBump'); p.inputs['Strength'].default_value = min(1., bump); p.inputs['Distance'].default_value = .0016 * max(1., bump); n.put(p.inputs['Height'], hh)
        if nor is not None: n.put(p.inputs['Normal'], nor)
        nor = p.outputs[0]
    n.seat(c, r, met, painted if tint else 0., nor); return m


# the usual ones. Every argument of surface() can be given on top: castiron(rust=.4)
def _kind(d): return lambda name=None, **k: surface(name or 'm', **{**d, **k})
paint = _kind(dict(color='#a03a2c', rough=.42, bump=.15, wear=.4, dirt=.4, scratch=.35))                                           # sprayed steel
castalu = _kind(dict(color='#9a9790', tex='concrete_wall_003', size=.12, contrast=.35, rough=.55, metal=.75, bump=.5, wear=.35, worn='#c9c7c0', dirt=.6, scratch=.2))      # sand-cast aluminium
castiron = _kind(dict(color='#4a4643', tex='concrete_wall_003', size=.10, contrast=.5, rough=.7, metal=.45, bump=.7, wear=.35, worn='#85807a', dirt=.55, rust=.25))
steel = _kind(dict(color='#a3a3a0', rough=.34, metal=.95, bump=.1, wear=.3, worn='#cfcdc8', worn_rough=.25, dirt=.4, scratch=.5))
darksteel = _kind(dict(color='#33343a', rough=.42, metal=.8, bump=.1, wear=.5, worn='#8f8d88', dirt=.35, scratch=.4))               # blued, or burnt black
brass = _kind(dict(color='#a8813a', rough=.36, metal=.9, bump=.1, wear=.35, worn='#e0c070', worn_rough=.25, dirt=.6, dirt_color='#2b2413', scratch=.4))
copper = _kind(dict(color='#a4572f', rough=.38, metal=.9, bump=.1, wear=.3, worn='#e09a6a', dirt=.55, dirt_color='#20140e', scratch=.3))
chrome = _kind(dict(color='#c4c6c8', rough=.14, metal=1., bump=.03, wear=.15, worn='#8d8a80', dirt=.3, scratch=.3, blotch=.1))
plastic = _kind(dict(color='#2d2e30', rough=.45, bump=.12, wear=.3, worn='#8a8a86', worn_metal=0., worn_rough=.6, wear_width=.0015, dirt=.4, scratch=.35))
bakelite = _kind(dict(color='#1c1512', rough=.24, bump=.05, wear=.2, worn='#5a4636', worn_metal=0., wear_width=.0012, dirt=.35, scratch=.35, dust=.15))
rubber = _kind(dict(color='#1d1d1e', rough=.86, bump=.3, wear=.25, worn='#55534f', worn_metal=0., worn_rough=.9, dirt=.35, dirt_color='#4a3d2c', dust=.2, scratch=.1))
timber = _kind(dict(color='#8a5a34', tex='wood_table_001', size=.35, own=.35, rough=.6, bump=.4, wear=.4, worn='#c09a68', worn_metal=0., worn_rough=.7, dirt=.45, scratch=.25))      # give grain=
leather = _kind(dict(color='#5b3320', tex='brown_leather', size=.22, own=.25, rough=.55, bump=.6, wear=.45, worn='#a5764e', worn_metal=0., worn_rough=.75, dirt=.4, scratch=.3))
cloth = _kind(dict(color='#7d6b4f', tex='rough_linen', size=.12, own=.2, rough=.95, bump=.7, wear=.15, worn='#b5a88e', worn_metal=0., worn_rough=1., dirt=.45, scratch=0.))
card = _kind(dict(color='#a57f55', tex=None, rough=.9, bump=.15, wear=.4, worn='#d8c3a0', worn_metal=0., worn_rough=.95, dirt=.35, scratch=.1))
china = _kind(dict(color='#dcd8cc', rough=.14, bump=.03, wear=.12, worn='#8d7a62', worn_metal=0., worn_rough=.7, dirt=.3, scratch=.15, blotch=.08))
paper = _kind(dict(color='#d9cdb0', rough=.92, bump=.1, wear=.3, worn='#f0e8d6', worn_metal=0., worn_rough=.95, dirt=.35, scratch=0., blotch=.25))


def glass(name=None, color='#9fb4b4', opacity=.34, rough=.08):
    m = bpy.data.materials.new(name or 'glass'); m['only'] = 'glass'; m['c'] = color; m['o'] = opacity; m['r'] = rough; return m


def glow(name=None, color='#ffb060'):
    """a lamp: lit or not is up to the game (part 'glow')"""
    m = bpy.data.materials.new(name or 'glow'); m['only'] = 'glow'; m['c'] = color; return m


# ------------------------------------------------------------------ pieces. Metres. at: middle; rot: degrees about x, y, z. All of them return the object, so anything else in bpy can be done to it
def put(o, mat=None, part=None, detail=None):
    """takes in an object made by other means"""
    if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
    if mat is not None: o.data.materials.clear(); o.data.materials.append(mat)
    o['part'] = S.part if part is None else part; o['detail'] = S.detail if detail is None else detail; return o


def _obj(bm, mat, at, rot, smooth=40, name='o'):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if not getattr(bm, 'keep', 0) else None; bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); put(o, mat); o.location = at; o.rotation_euler = [math.radians(a) for a in rot]
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth)); return o


def bevel(o, w, seg=2, angle=30):
    if w: m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.harden_normals = False
    return o


def subsurf(o, n=2): m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; return o


def solid(o, t, offset=-1): m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = t; m.offset = offset; return o


def boxy(size, at=(0, 0, 0), mat=None, rot=(0, 0, 0), r=.002, seg=2, taper=1., cut=0):
    """a box with rounded edges. taper: how much smaller the top is. cut: that many more loops each way, for bending"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.)
    if cut: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cut, use_grid_fill=True)
    for v in bm.verts: k = taper if v.co.z > .49 else 1 + (taper - 1) * (v.co.z + .5); v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
    return bevel(_obj(bm, mat, at, rot), r, seg)


def _axis(axis): return {'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}[axis]


def round_(n, r, low=8):
    """how many sides something round of radius r gets: at least the n asked for, and so many that its flats stay within .35 mm of the circle. Fewer than `low` was meant to have corners (nuts, wires)"""
    return n if n < low or S.detail or r <= 0 else max(n, min(40, 2 * math.ceil(PI / math.acos(1 - min(.5, .00035 / r)) / 2)))


def cyl(rad, h, at=(0, 0, 0), mat=None, axis='z', seg=24, r=.0015, top=None, bseg=2, rot=None):
    """top: radius at the far end (+axis) if it is another one"""
    seg = round_(seg, max(rad, top or 0)); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad if top is None else max(top, 1e-5), depth=h); return bevel(_obj(bm, mat, at, rot or _axis(axis)), r, bseg)


def lathe(pts, at=(0, 0, 0), mat=None, axis='z', seg=28, smooth=35, rot=None, arc=360):
    """pts: [(radius, height), ...] from one end to the other"""
    bm = bmesh.new(); full = arc >= 360; seg = round_(seg, max(r for r, _ in pts)) if full else seg; k = seg if full else seg + 1; ring = []
    for r, z in pts: ring.append([bm.verts.new((0, 0, z))] if r < 1e-6 else [bm.verts.new((r * cos(i / seg * math.radians(arc)), r * sin(i / seg * math.radians(arc)), z)) for i in range(k)])
    for a, b in zip(ring, ring[1:]):
        for i in range(seg if full or 1 else seg):
            j = (i + 1) % k if full else i + 1
            if not full and i >= seg: break
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; u = []
            for v in q:
                if v not in u: u.append(v)
            if len(u) > 2: bm.faces.new(u)
    return _obj(bm, mat, at, rot or _axis(axis), smooth)


def slab(pts, depth, at=(0, 0, 0), mat=None, axis='y', r=.0015, seg=2, holes=(), rot=None):
    """an outline [(x, z), ...] seen from the front, `depth` thick, the middle at `at`. axis 'y': faces the front; 'x': faces the side (points are then (y, z)); 'z': lies flat (points (x, y)). holes: more outlines"""
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2 - (r or 0); cu.bevel_depth = r or 0; cu.bevel_resolution = max(0, seg - 1); cu.offset = -(r or 0)
    for l in (pts, *holes): s = cu.splines.new('POLY'); s.points.add(len(l) - 1); s.use_cyclic_u = True; [setattr(p, 'co', (*q, 0, 1)) for p, q in zip(s.points, l)]
    o = bpy.data.objects.new('slab', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bpy.data.meshes.remove(me); return _obj(bm, mat, at, rot or {'y': (90, 0, 0), 'x': (90, 0, 90), 'z': (0, 0, 0)}[axis])


def tube(pts, rad, mat=None, seg=10, res=6, closed=False, smooth=True, radii=None, at=(0, 0, 0)):
    """a bent rod or hose through the points. smooth=False: straight pieces. radii: factor of the radius at each point"""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; seg = round_(seg, rad * max(radii or [1]), 5); res = max(res, 5) if smooth and res > 1 and len(pts) < 9 and not S.detail else res; cu.bevel_resolution = max(0, (seg - 3) // 2); cu.use_fill_caps = True; cu.resolution_u = res
    s = cu.splines.new('BEZIER' if smooth else 'POLY'); P = s.bezier_points if smooth else s.points; P.add(len(pts) - 1); s.use_cyclic_u = closed
    for i, (p, q) in enumerate(zip(P, pts)):
        p.co = Vector(q) if smooth else (*q, 1); p.radius = radii[i] if radii else 1
        if smooth: p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bpy.data.meshes.remove(me); return _obj(bm, mat, at, (0, 0, 0), 50)


def ball(rad, at=(0, 0, 0), mat=None, scale=(1, 1, 1), seg=24, rings=14, rot=(0, 0, 0)):
    k = round_(seg, rad * max(scale)); rings = max(rings, round(rings * k / seg)); seg = k
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=rad)
    for v in bm.verts: v.co = Vector(a * b for a, b in zip(v.co, scale))
    return _obj(bm, mat, at, rot, 60)


def torus(R, r, at=(0, 0, 0), mat=None, axis='z', seg=28, n=8, rot=None): n = round_(n, r, 6); return lathe([(R + r * cos(-i / n * TAU), r * sin(-i / n * TAU)) for i in range(n + 1)], at, mat, axis, seg, 60, rot)


def bolt(at, axis='z', rad=.006, mat=None, h=None, washer=True):
    """a hexagon head, sticking out along the axis ('-x' the other way)"""
    neg = axis.startswith('-'); a = axis[-1]; v = Vector({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[a]) * (-1 if neg else 1); h = h or rad * 1.1; at = Vector(at); l = []
    if washer: l.append(cyl(rad * 1.35, h * .28, at + v * h * .14, mat, a, 12, 0))
    l.append(cyl(rad, h, at + v * h * .6, mat, a, 6, rad * .1, bseg=1)); return l


def text(s, size, at, mat=None, axis='y', depth=.0006, rot=None, font=None, bold=0., align='CENTER'):
    """raised or printed letters. They never cost a triangle: always a detail, only seen in the baked picture"""
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = align; cu.align_y = 'CENTER'; cu.offset = bold; cu.resolution_u = 3
    if font: cu.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new('x', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('x', me); o.location = at; o.rotation_euler = [math.radians(a) for a in (rot or {'y': (90, 0, 0), '-y': (90, 0, 180), 'x': (90, 0, 90), '-x': (90, 0, -90), 'z': (0, 0, 0), '-z': (180, 0, 0)}[axis])]; return put(o, mat, detail=True)


def cut(a, *bs, how='DIFFERENCE', keep=False):
    """a without b (how='UNION' | 'INTERSECT'). The cutters go away; the cut faces take the cutter's material if it has one"""
    apply(a)
    for b in bs:
        apply(b); m = a.modifiers.new('x', 'BOOLEAN'); m.operation = how; m.object = b; m.solver = 'EXACT'; m.material_mode = 'TRANSFER' if b.data.materials else 'INDEX'; apply(a)
        if not keep: bpy.data.objects.remove(b)
    for p in a.data.polygons: p.use_smooth = True
    a.data.set_sharp_from_angle(angle=math.radians(35)); return a


def apply(o):
    """turns modifiers and transforms into plain geometry"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); old = o.data; o.data = me
    if old.users == 0 and isinstance(old, bpy.types.Mesh): bpy.data.meshes.remove(old)
    me.transform(o.matrix_basis); neg = o.matrix_basis.determinant() < 0; o.matrix_basis = Matrix()
    if neg: me.flip_normals()
    return o


def copy(o, at=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), about=(0, 0, 0)):
    """the same again, moved, turned and scaled (-1: mirrored) about a point"""
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); A = Matrix.Translation(about); q.matrix_basis = Matrix.Translation(at) @ A @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1)) @ A.inverted() @ o.matrix_basis; return q


def ring(o, n, axis='z', about=(0, 0, 0), arc=360):
    """n of them in a circle, o is the first"""
    return [o] + [copy(o, rot=tuple(arc / n * i if a == axis else 0 for a in 'xyz'), about=about) for i in range(1, n)]


def warp(o, f):
    """f(Vector) -> Vector for every corner: dents, bends, drapes. Needs corners to bend: boxy(cut=8) or subsurf"""
    apply(o)
    for v in o.data.vertices: v.co = f(v.co.copy())
    o.data.update(); return o


def lumps(o, size=.03, depth=.002, seed=0):
    """uneven, like things made by hand or grown"""
    from mathutils import noise as nz
    apply(o); ns = [v.normal.copy() for v in o.data.vertices]
    for v, k in zip(o.data.vertices, ns): v.co += k * depth * nz.fractal(v.co / size + Vector((seed * 7.1, seed * 3.3, seed)), 1., 2., 3)
    o.data.update(); return o


class part:
    """with part('door', 'door', hinge=(x, y, z)): ...   a piece the game moves by itself. hinge in Blender's axes; how: door | lid | spin | off | anything the game asks for. The game finds it as a child called by that name, its origin at the hinge"""
    def __init__(s, name, how='off', hinge=(0, 0, 0)): s.n = name; S.moves[name] = {'how': how, 'at': Vector(hinge)}
    def __enter__(s): s.old = S.part; S.part = s.n
    def __exit__(s, *a): S.part = s.old


class detail:
    """with detail(): ...   small things that are only baked into the picture (screws, seams, print) and cost no triangles. They must lie close (3 mm) to a real surface"""
    def __enter__(s): s.old = S.detail; S.detail = True
    def __exit__(s, *a): S.detail = s.old


def scan(name, keep=None, drop=None, rot=(0, 0, 0), k=1., fit=None, at=(0, 0, 0), sat=1., bright=1., tint=None, dirt=0., only=None, part=None):
    """a model from Poly Haven. keep/drop: a pattern for the names of its nodes. rot: degrees, then k: scale, or fit=('x'|'y'|'z', metres). Its middle comes to `at` (at=None: left where it is).
    sat, bright: its colours. tint: True or a function of the tree -> mask, what the game may colour. dirt: more of it. Returns the joined object"""
    import re
    had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=model_dir(name) + '/m.gltf'); new = [o for o in bpy.data.objects if o not in had]; bpy.context.view_layer.update(); l = []
    for o in new:
        if o.type != 'MESH' or keep and not re.search(keep, o.name) or drop and re.search(drop, o.name): continue
        q = bpy.data.objects.new(o.name, o.data.copy()); q.data.transform(o.matrix_world); l.append(q)
    print('  nodes of', name + ':', ', '.join(o.name for o in new if o.type == 'MESH'))
    for o in new: bpy.data.objects.remove(o)
    a = l[0]; bpy.context.scene.collection.objects.link(a)
    if len(l) > 1:
        for q in l[1:]: bpy.context.scene.collection.objects.link(q)
        with bpy.context.temp_override(active_object=a, selected_editable_objects=l, selected_objects=l): bpy.ops.object.join()
    bm = bmesh.new(); bm.from_mesh(a.data); big = max(max(v.co) for v in bm.verts) - min(min(v.co) for v in bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=big * 2e-5); bm.to_mesh(a.data); bm.free(); a.data.free_normals_split() if hasattr(a.data, 'free_normals_split') else None
    if a.data.attributes.get('custom_normal'): a.data.attributes.remove(a.data.attributes['custom_normal'])
    M = Euler([math.radians(v) for v in rot]).to_matrix().to_4x4(); a.data.transform(M); P = np.array([v.co for v in a.data.vertices]); lo, hi = P.min(0), P.max(0)
    if fit: i = 'xyz'.index(fit[0]); k = fit[1] / (hi[i] - lo[i])
    if at is not None: a.data.transform(Matrix.Translation(Vector(at)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector((lo + hi) / 2)))
    elif k != 1: a.data.transform(Matrix.Scale(k, 4))
    a['uvkeep'] = len(set(p.material_index for p in a.data.polygons)) == 1
    for m in a.data.materials: _adopt(m, sat, bright, tint, dirt)
    put(a, part=part); return a


def _adopt(m, sat, bright, tint, dirt):
    if m is None or 'F_out' in m.node_tree.nodes: return
    n = N(m.node_tree); b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    v = {k: (b.inputs[k].links[0].from_socket if b.inputs[k].links else (tuple(b.inputs[k].default_value)[:3] if k == 'Base Color' else b.inputs[k].default_value)) for k in ('Base Color', 'Roughness', 'Metallic')}; nor = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None; c, r, me = v['Base Color'], v['Roughness'], v['Metallic']
    if b.inputs['Transmission Weight'].default_value > .5 or (b.inputs['Alpha'].default_value < .6 and not b.inputs['Alpha'].links): m['only'] = 'glass'; m['c'] = '#aebcbc'; m['o'] = .34; m['r'] = .08; return
    if sat != 1 or bright != 1: h = n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = bright; n.put(h.inputs['Color'], c); c = h.outputs[0]
    if dirt: d = n.mul(n.clamp(n.add(n.mul(n.sub(1., n.ao(.02)), 1.2), n.mul(n.step(n.noise(.08, 4.), .5, .75), .6))), dirt); c = n.mix(d, c, lin('#1d1611')); r = n.lerp(d, r, .9)
    for o in [x for x in m.node_tree.nodes if x.type == 'OUTPUT_MATERIAL']: m.node_tree.nodes.remove(o)
    n.seat(c, r, me, tint(n) if callable(tint) else 1. if tint else 0., nor)


# ------------------------------------------------------------------ from all that to one small mesh with one picture
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); S.part = ''; S.detail = False; S.moves = {}; S.t0 = time.time(); _seed[0] = 0; s = bpy.context.scene; s.render.engine = 'CYCLES'
    bpy.ops.preferences.addon_enable(module='cycles') if 'cycles' not in bpy.context.preferences.addons else None; p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = t; p.get_devices()
        except TypeError: continue
        if any(d.type == t for d in p.devices):
            for d in p.devices: d.use = d.type == t
            s.cycles.device = 'GPU'; break


def _join(l, name):
    l = [apply(o) for o in l]
    for o in l:
        a = o.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', [o['pi']] * len(o.data.polygons))
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        else: o.data.uv_layers[0].name = 'UVMap'
    a = l[0]
    if len(l) > 1:
        with bpy.context.temp_override(active_object=a, selected_editable_objects=l, selected_objects=l): bpy.ops.object.join()
    a.name = name; return a


def _hidden(o, rays=40):
    """faces nobody can ever see (inside other pieces) are taken out. Moving pieces are looked at one by one"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.normal_update(); bm.faces.ensure_lookup_table(); lay = bm.faces.layers.int['part']      # triangles: the middle of a bent quad lies under its own surface and would count as hidden
    mats = [bool(m and m.get('only')) for m in me.materials]
    solid_ = [f for f in bm.faces if not mats[f.material_index]]; vs = [v.co.copy() for v in bm.verts]; bm.verts.index_update(); tree = BVHTree.FromPolygons(vs, [[v.index for v in f.verts] for f in solid_]); g = (math.sqrt(5) - 1) / 2; dirs = [Vector((math.sqrt(1 - z * z) * cos(TAU * i * g), math.sqrt(1 - z * z) * sin(TAU * i * g), z)) for i in range(rays * 2) for z in [1 - (2 * i + 1) / (rays * 2)]]; gone = []
    moving = {i for i, k in enumerate(S.names) if k}
    for f in solid_:
        if f[lay] in moving: continue
        c = f.calc_center_median(); n = f.normal; seen = False; pts = [c] + ([c.lerp(v.co, .8) for v in f.verts] if f.calc_area() > 4e-6 else [])
        for p in pts:
            for d in dirs:
                if d.dot(n) > .02 and tree.ray_cast(p + n * 2e-5, d)[0] is None: seen = True; break
            if seen: break
        if not seen: gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free(); return len(gone)


def _count(me): return sum(len(p.vertices) - 2 for p in me.polygons)


def _tree(me): return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def _points(me, n=5000):
    """n points spread evenly over a mesh"""
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); A = P.reshape(-1, 3)[t.reshape(-1, 3)]; w = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); r = np.random.default_rng(1); i = r.choice(len(w), n, p=w / w.sum()); u = r.random((n, 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]; B = A[i]; return B[:, 0] + (B[:, 1] - B[:, 0]) * u[:, :1] + (B[:, 2] - B[:, 0]) * u[:, 1:]


def _stray(a, b):
    """how far two meshes are apart, in metres, both ways: what 3 % of the surface goes beyond, or a third of what 0.4 % does (a torn edge, a lost pin)"""
    ta, tb = _tree(a), _tree(b); return max(max(float(np.quantile(d, .97)), float(np.quantile(d, .996)) / 3) for d in (np.array([(t.find_nearest(Vector(p))[3] or 0.) for p in _points(m)]) for t, m in ((tb, a), (ta, b))))


def _thin(lo, tris, n0, keep_uv, most):
    """thins lo out to `tris`, or to as many more as it takes (up to `most` times) until nobody sees the difference: 0.12 % of its size, at least .3 mm (hand to eye), at most .9 mm"""
    s = max(lo.dimensions); tol = min(.0009, max(.0003, s * .0012)); full = lo.data.copy(); full.validate(); log = []; best = None
    for k in (1, 1.35, 1.8, 2.4, 3.2, 4.4):
        if k > most: break
        n = min(n0, tris * k); lo.data = full.copy(); bpy.context.view_layer.objects.active = lo
        if n < n0: m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = n / n0; m.use_collapse_triangulate = True; m.delimit = set() if keep_uv is False else {'UV'}; apply(lo)
        e = _stray(full, lo.data); log.append(f'{int(n)}:{e * 1000:.2f}')
        if e <= tol or n >= n0: break
    print(f'TRY {"" if e <= tol else "(not enough) "}{log[-1].split(":")[0]} of {n0}, asked {tris}, {s:.2f} m, may stray {tol * 1000:.2f} mm: ' + ' '.join(log))


def finish(name, tris=1500, tex=384, nor=None, mrt=None, q=80, ao=.6, ao_dist=.09, cage=.003, uv=None, sharp=38, cull=True, smooth=None, margin=3, keep=False, most=4.4):
    """bakes and writes src/art/things/<name>.json. tris: how many triangles (all pieces together); up to `most` times as many where the thinned-out one would be seen to differ. tex, nor, mrt: width of the pictures (colour; bumps, 2/3 of it; tint+roughness+metal, 1/2 of it)
    uv: None = keep the one of a scan, else unfold anew; 'new' = always unfold. cage: how far from the small mesh the detailed one is looked for. ao: how dark the hollows get"""
    nor = nor or max(128, tex * 2 // 3); mrt = mrt or max(96, tex // 2); sc = bpy.context.scene; bpy.context.view_layer.update(); obs = [o for o in sc.collection.all_objects if o.type == 'MESH' and 'part' in o]; assert obs, 'nothing was made'
    S.names = [''] + list(S.moves)
    for o in obs: o['pi'] = S.names.index(o['part'])
    real = [o for o in obs if not o['detail']]; det = [o for o in obs if o['detail']]; keep_uv = uv != 'new' and len(real) == 1 and bool(real[0].get('uvkeep')); hi = None
    big = sum(_count(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data) for o in real)
    if det or big > tris: hs = [copy(o) for o in real]; [h.__setitem__('pi', o['pi']) for h, o in zip(hs, real)]; hi = _join(hs + det, 'hi')
    lo = _join(real, 'lo'); gone = _hidden(lo) if cull else 0; n0 = _count(lo.data)
    if n0 > tris: print('  ' + name, end=' '); _thin(lo, tris, n0, keep_uv, most)
    if os.environ.get('FORGE_TRY'): return
    me = lo.data
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(sharp)); w = lo.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; t = lo.modifiers.new('t', 'TRIANGULATE'); t.keep_custom_normals = True; apply(lo); me = lo.data
    # the picture's own map
    for o in sc.collection.all_objects: o.select_set(False)
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    if keep_uv:
        u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u)
        if u.min() < -.01 or u.max() > 1.01: keep_uv = False
    if not keep_uv:
        a = me.uv_layers.new(name='bake'); a.active = True; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0., area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin / tex, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    uvn = 'UVMap' if keep_uv else 'bake'; me.uv_layers[uvn].active = True
    # bake
    src = hi or lo; mats = {m for m in [*src.data.materials, *lo.data.materials] if m and not m.get('only')}; up = 1 if QUICK else 2; imgs = {}
    for k, size in (('c', tex), ('m', mrt), ('n', nor)):
        im = bpy.data.images.new(k, size * up, size * up, alpha=False, float_buffer=False); im.colorspace_settings.name = 'sRGB' if k == 'c' else 'Non-Color'; imgs[k] = im
    only = {m for m in [*src.data.materials, *lo.data.materials] if m and m.get('only')}
    for m in only: m.use_nodes = True
    for m in {*lo.data.materials, *mats, *only}:
        if m: m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = 'F_target'; m.node_tree.nodes.active = t; uvs = m.node_tree.nodes.new('ShaderNodeUVMap')
    for m in mats:                                                                       # pictures of a scan are read by its own map, not by the new one
        t = m.node_tree
        for x in [x for x in t.nodes if x.type == 'TEX_IMAGE' and x.name != 'F_target' and not x.inputs[0].links]: u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; t.links.new(u.outputs[0], x.inputs[0])
        for x in [x for x in t.nodes if x.type == 'NORMAL_MAP']: x.uv_map = 'UVMap'
    sc.cycles.use_denoising = False; sc.render.bake.use_selected_to_active = bool(hi); sc.render.bake.cage_extrusion = cage; sc.render.bake.max_ray_distance = cage * 4; sc.render.bake.margin = margin * up * 2; sc.render.bake.margin_type = 'EXTEND'; sc.render.bake.use_clear = True
    if hi: hi.select_set(True)
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    for k in ('c', 'm', 'n'):
        for m in {*lo.data.materials, *mats, *only}:
            if m: m.node_tree.nodes['F_target'].image = imgs[k]
        if k != 'n':
            for m in mats:
                n = N(m.node_tree); R = {a: m.node_tree.nodes['F_' + a].outputs[0] for a in ('color', 'rough', 'metal', 'tint')}; e = n.new('ShaderNodeEmission', name='F_e' + k)
                if k == 'c': n.put(e.inputs[0], n.mix(1., R['color'], n.lerp(ao, 1., n.math('POWER', n.ao(ao_dist, n=32), 1.3)), 'MULTIPLY'))
                else: x = n.new('ShaderNodeCombineColor'); [n.put(x.inputs[i], R[a]) for i, a in enumerate(('tint', 'rough', 'metal'))]; n.put(e.inputs[0], x.outputs[0])
                m.node_tree.links.new(e.outputs[0], m.node_tree.nodes['F_out'].inputs[0])
            sc.cycles.samples = (48 if k == 'c' else 16) // (6 if QUICK else 1); bpy.ops.object.bake(type='EMIT')
        else:
            for m in mats: b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED' and x.outputs[0]); m.node_tree.links.new(b.outputs[0], m.node_tree.nodes['F_out'].inputs[0])
            sc.cycles.samples = 4 if QUICK else 24; bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    pics = {}
    for k, size, qq in (('c', tex, q), ('m', mrt, q - 6), ('n', nor, q + 2)):
        im = imgs[k]; a = np.empty(size * up * size * up * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, up, size, up, 4).mean((1, 3)); b = bpy.data.images.new(k + '2', size, size, alpha=False); b.colorspace_settings.name = 'sRGB' if k == 'c' else 'Non-Color'; b.pixels.foreach_set(a.ravel()); b.update(); f = os.path.join(tempfile.gettempdir(), f'forge{os.getpid()}{k}.webp'); b.filepath_raw = f; b.file_format = 'WEBP'; b.save(filepath=f, quality=qq); pics[k] = open(f, 'rb').read(); os.remove(f)
        if k == 'c': mean = '#' + ''.join('%02x' % int(min(255, max(0, v * 255))) for v in a.reshape(-1, 4)[a.reshape(-1, 4)[:, :3].sum(1) > .02][:, :3].mean(0))
    # write
    nl = len(me.loops); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); L = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', L); Q = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', Q); Q = Q.reshape(-1, 3); U = np.empty(nl * 2, np.float32); me.uv_layers[uvn].data.foreach_get('uv', U); U = np.clip(U.reshape(-1, 2), 0, 1); F = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', F); MI = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', MI)
    flip = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); P, Q = flip(P), flip(Q); used = P[L]; lo_, hi_ = used.min(0), used.max(0); scale = float(max(np.abs(lo_).max(), np.abs(hi_).max(), .01)) * 1.02 / 8000; kinds = [m.get('only') or '' if m else '' for m in me.materials] or ['']; out = {'box': [[round(float(v), 4) for v in lo_], [round(float(v), 4) for v in hi_]], 'q': scale, 'mean': mean, 'tex': {k: base64.b64encode(v).decode() for k, v in pics.items()}, 'parts': []}; nt = 0
    for pi, pn in enumerate(S.names):
        at = np.array(flip(np.array([list(S.moves[pn]['at'])], np.float32))[0]) if pn else np.zeros(3, np.float32)
        for mi in range(len(kinds)):
            if kinds[mi] == '' and '' in kinds[:mi]: continue
            sel = (F == pi) & (np.array([kinds[i] == '' for i in MI]) if kinds[mi] == '' else MI == mi); fs = np.nonzero(sel)[0]
            if not len(fs): continue
            li = (fs[:, None] * 3 + np.arange(3)).ravel(); rows = np.concatenate([np.round((P[L[li]] - at) / scale), np.round(Q[li] * 63), np.round(np.stack([U[li, 0], 1 - U[li, 1]], 1) * 4095)], 1).astype(np.int32); uq, inv = np.unique(rows, axis=0, return_inverse=True); inv = inv.ravel(); assert len(uq) < 65536
            first = np.full(len(uq), len(inv)); np.minimum.at(first, inv, np.arange(len(inv))); order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); uq = uq[order]; inv = rank[inv]      # neighbours stay neighbours: packs better
            wide = lambda c: (lambda d: ((d << 1) ^ (d >> 31)).astype(np.uint16))(np.diff(c, prepend=0).astype(np.int32)); planes = lambda c: (c & 255).astype(np.uint8).tobytes() + (c >> 8).astype(np.uint8).tobytes(); top = np.maximum.accumulate(np.concatenate([[-1], inv[:-1]])) + 1; raw = b''.join(planes(wide(uq[:, k])) for k in (0, 1, 2, 6, 7)) + b''.join(wide(uq[:, k]).astype(np.uint8).tobytes() for k in (3, 4, 5)) + planes((top - inv).astype(np.uint16)); z = zlib.compressobj(9, zlib.DEFLATED, -15); d = z.compress(raw) + z.flush(); p = {'n': len(uq), 'i': len(inv), 'd': base64.b64encode(d).decode()}; nt += len(fs)
            if pn: p['part'] = pn
            if kinds[mi]: m = me.materials[mi]; p['only'] = kinds[mi]; p['c'] = m['c']; p.update({k: m[k] for k in ('o', 'r') if k in m})
            out['parts'].append(p)
    if S.moves: out['moves'] = {k: {'how': v['how'], 'at': [round(float(x), 4) for x in G_(v['at'])]} for k, v in S.moves.items()}
    os.makedirs(OUT, exist_ok=True); s = json.dumps(out, separators=(',', ':')); t = f'{OUT}/{name}.{os.getpid()}.tmp'; fh = open(t, 'w', newline=''); fh.write(s); fh.close(); os.replace(t, f'{OUT}/{name}.json'); index()
    if keep: bpy.ops.wm.save_as_mainfile(filepath=f'{CACHE}/{name}.blend')
    sz = hi_ - lo_; print(f'DONE{" (rough)" if QUICK else ""} {name}: {nt} triangles ({big} before, {gone} hidden faces out), {tex}/{nor}/{mrt} px, {len(s) // 1024} KB (pictures {sum(map(len, pics.values())) // 1024}), {sz[0]:.3f} x {sz[1]:.3f} x {sz[2]:.3f} m (w h d), {time.time() - S.t0:.1f} s'); return out


def G_(v): return (v[0], v[2], -v[1])


def index():
    l = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json')); s = '// written by tools/forge: one file per thing\n' + ''.join(f"import t{i} from './{n}.json';\n" for i, n in enumerate(l)) + 'export default { ' + ', '.join(f"'{n}': t{i}" for i, n in enumerate(l)) + ' };\n'; t = f'{OUT}/index.js.{os.getpid()}'; open(t, 'w', newline='').write(s)
    for _ in range(20):
        try: os.replace(t, f'{OUT}/index.js'); return
        except PermissionError: time.sleep(.1)


MAKE = {}


def thing(f):
    """@thing over a function: its name is the name of the thing"""
    MAKE[f.__name__.rstrip('_')] = f; return f


def run():
    """last line of every file in make/: makes all of them, or those named after --"""
    want = ARGS or list(MAKE)
    for n in want:
        if n not in MAKE: print('no such thing here:', n); continue
        fresh(); MAKE[n]()
