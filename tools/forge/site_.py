"""Pieces of buildings, modelled in Blender: walls' trims, posts, sheets, doors, windows.   How to use it: the part "Buildings" in tools/forge/README.md

    node tools/forge/run.mjs tools/forge/make/site_<set>.py          writes src/art/moulds/<set>.json with all its parts

The shapes are those of car.py (box, cyl, tube, sweep, plate, sheet, mesh, lathe ...), in the axes of the GAME: x right, y up, z towards whoever looks at the front. Metres. A piece has no picture: its corners carry
colour and shade, the game adds the surface (src/art/fabric.js).
"""
import json, os, tempfile
if not os.environ.get('FORGE_CARS'): _f = os.path.join(tempfile.mkdtemp(), 'none.json'); open(_f, 'w').write('{"cars":{},"look":{}}'); os.environ['FORGE_CARS'] = _f
import car as K
from car import *
SURF = ('plain', 'plaster', 'brick', 'block', 'concrete', 'sheet', 'steel', 'bare', 'wood', 'tile', 'plastic')
for s_ in SURF + ('glass', 'glow'): USUAL[s_] = '-'
K.OUT = os.environ.get('FORGE_OUT') or K.F.REPO + '/src/art/moulds'; SETS = {}
_raw0 = K._raw
def _raw(P, N, I, mat, UV=None): _raw0(P, N, I, mat)                    # nothing here has a place on a picture
K._raw = _raw
K.clash = lambda id: None                                              # only cars have seats and doors that run into each other


def M(surf, color='#ffffff', tint=None):
    """a surface: one of SURF, or glass | glow. tint: a name the game gives a colour to ('band', 'door' ...); then `color` is only its shade, white = as it is"""
    assert surf in SURF + ('glass', 'glow'), surf; return K.M(surf, color, tint)


def part(f): SETS.setdefault('_', []).append(f); return f               # @part over a function without arguments: a part called like it
def piece(name): return at(part=name, name='-')                         # with piece('post'): ...      the same by hand, in a loop


def ribs(w, h, pitch=.2, deep=.035, top=.45, slope=.12, mat=None, at_=(0, 0, 0), flat=False, back=False):
    """a corrugated sheet, w wide and h high (flat: h deep, lying), its ribs stand out by `deep`. Exact normals, six triangles a rib and side: never build it out of boxes"""
    n = max(1, round(w / pitch)); p = w / n; prof = []
    for i in range(n): x0 = -w / 2 + i * p; prof += [(x0, 0), (x0 + p * (.5 - top / 2 - slope), 0), (x0 + p * (.5 - top / 2), deep), (x0 + p * (.5 + top / 2), deep), (x0 + p * (.5 + top / 2 + slope), 0)]
    prof.append((w / 2, 0)); P, N, I = [], [], []
    for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
        if x1 - x0 < 1e-6: continue
        l = math.hypot(x1 - x0, z1 - z0); nx, nz = -(z1 - z0) / l, (x1 - x0) / l; o = len(P)
        for x, z in ((x0, z0), (x1, z1)):
            for k in (0, 1): P.append((at_[0] + x, at_[1] + (z if flat else k * h), at_[2] + ((.5 - k) * h if flat else z))); N.append((nx, nz, 0) if flat else (nx, 0, nz))
        I += [o, o + 2, o + 3, o, o + 3, o + 1]
        if back: P += P[o:o + 4]; N += [tuple(-v for v in q) for q in N[o:o + 4]]; I += [o + 4, o + 7, o + 6, o + 4, o + 5, o + 7]
    _raw(P, N, I, mat)


def bar(size, at_, mat, rot=(0, 0, 0), r=.004): return box(size, at_, mat, rot, r=r)      # edges broken by r: what makes a beam look like steel (44 triangles)
def brick(size, at_, mat, rot=(0, 0, 0)): return box(size, at_, mat, rot, r=0)             # sharp edges, 12 triangles: for what nobody comes near
def angle(l, a, t, at_, mat, rot=(0, 0, 0)): return channel(l, [(0, 0), (a, 0), (a, t), (t, t), (t, a), (0, a)], at_, mat, rot)
def channel(l, sec, at_, mat, rot=(0, 0, 0)):
    """any rolled section [(x, y), ...] (against the clock), l long along z, its middle at at_"""
    n = len(sec); V = [(x, y, s * l / 2) for s in (-1, 1) for x, y in sec]; fs = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))]
    from mathutils import Euler, Matrix
    E = Euler([math.radians(a) for a in rot]).to_matrix(); W = [E @ Vector(v) + Vector(at_) for v in V]; return mesh([tuple(v) for v in W], fs, mat, 30)
def hbeam(l, w, h, tf, tw, at_, mat, rot=(0, 0, 0)): return channel(l, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + tf), (tw / 2, -h / 2 + tf), (tw / 2, h / 2 - tf), (w / 2, h / 2 - tf), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, h / 2 - tf), (-tw / 2, h / 2 - tf), (-tw / 2, -h / 2 + tf), (-w / 2, -h / 2 + tf)], at_, mat, rot)


def index():
    l = sorted(f[:-5] for f in os.listdir(K.OUT) if f.endswith('.json')); s = '// written by tools/forge/site.py: one file per set of pieces\n' + ''.join(f"import {n} from './{n}.json';\n" for n in l) + 'export default { ' + ', '.join(l) + ' };\n'; t = f'{K.OUT}/index.js.{os.getpid()}'; open(t, 'w', newline='').write(s); os.replace(t, f'{K.OUT}/index.js')
K.index = index


def run(set_):
    """at the end of the file: run('hall'). All parts are made and written together (they take seconds)"""
    F.fresh(); MATS.clear(); BYK.clear(); BINS.clear(); K.ANCHOR['radio'] = None; T0[0] = time.time()
    for f in SETS.get('_', []):
        with at(part=f.__name__, name='-'): f()
    for k, l in BINS.items():                                            # a file keeps the step from corner to corner in 16 bits
        P = np.concatenate([[[0, 0, 0]]] + [x[0] for x in l]); assert (P.max(0) - P.min(0)).max() < 9.8, f'{k[0]} is longer than 9.8 m: make it shorter and stretch or repeat it in the game'
    K.ANCHOR.clear(); K.ANCHOR['radio'] = 0; write(set_)
    if os.environ.get('CLASH'): fights()
