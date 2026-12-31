"""The grounds of the world, src/tex/land-*.jpg: one picture for each kind of ground, three numbers packed into its colours (src/art/ground.js mixes them back):
   red = how light, green = how high, blue = which way its colour leans (from one end of the photograph's palette to the other). Prints the two ends for the table in ground.js.
   Photographs from polyhaven.com (CC0, docs/CREDITS.md); wind-blown sand and snow are worked out here.
   run with the python inside Blender: <blender>/python/bin/python.exe tools/forge/lands.py <folder with <name>.jpg, <name>_disp.jpg, <name>_ao.jpg, 1k> src/tex"""
import sys, os, numpy as np, OpenImageIO as O
D, OUT = sys.argv[1:3]; N = 768
def load(n): a = O.ImageBufAlgo.resize(O.ImageBuf(f'{D}/{n}.jpg'), filtername='lanczos3', roi=O.ROI(0, N, 0, N)).get_pixels(O.FLOAT); return a[..., :3] if a.shape[2] >= 3 else a[..., :1]
fq = np.fft.fftfreq(N)
def blur(a, s): g = np.exp(-2 * (np.pi * s) ** 2 * (fq[:, None] ** 2 + fq[None] ** 2)); return np.fft.ifft2(np.fft.fft2(a) * g).real
def even(a, s, k=.17, keep=0.): lo = blur(a, s); h = a - lo; r = h / (h.std() + 1e-6) + keep * (lo - lo.mean()) / (lo.std() + 1e-6); return np.clip(.5 + k * r / np.sqrt(1 + keep ** 2), 0, 1)      # the same brightness everywhere, or one sees the tile
def save(n, *c):
    s = O.ImageSpec(N, N, 3, O.UINT8); s.attribute('Compression', 'jpeg:%d' % Q.get(n, 64)); s.attribute('jpeg:subsampling', '4:2:0' if n in SOFT else '4:4:4'); f = f'{OUT}/land-{n}.jpg'; o = O.ImageOutput.create(f); o.open(f, s); o.write_image(np.stack(c, 2).astype(np.float32)); o.close(); return os.path.getsize(f)
Q, SOFT = {'leaves': 58, 'grass': 58, 'moss': 58, 'dirt': 60, 'rust': 60, 'dune': 74, 'snow': 74}, ()
total = 0
def photo(n, src, flat=60, keep=.25, k=.17, ao=.5, hk=.2, mend=0, lean=1, hf=25):
    global total
    a, h, o = load(src), load(src + '_disp')[..., 0], load(src + '_ao')[..., 0]
    if mend:                                                         # cracks of its own would come back every two metres: patched with another piece of the same photograph
        l = a.mean(2); m = np.clip(blur((l < l.mean() - mend).astype(float), 5) * 14, 0, 1)[..., None]; q = np.roll(a, (311, 233), (0, 1)); m2 = np.clip(blur((q.mean(2) < l.mean() - mend).astype(float), 5) * 14, 0, 1)[..., None]; a = a * (1 - m) + (q * (1 - m2) + a.mean((0, 1)) * m2) * m; h = h * (1 - m[..., 0]) + np.median(h) * m[..., 0]
    lin = a ** 2.2; L = lin @ np.array([.3, .59, .11]); mean = lin.mean((0, 1)); c = lin / (L[..., None] + .02); c = c - c.mean((0, 1)); _, _, v = np.linalg.svd(c.reshape(-1, 3)[::37], full_matrices=False); t = c @ v[0]; w = np.quantile(np.abs(t), .97); t = np.clip(t / w, -1, 1)
    lo, hi = [np.average((lin / (L[..., None] + .02)).reshape(-1, 3), axis=0, weights=np.clip(s * t, 0, 1).ravel() ** 2 + 1e-9) for s in (-1, 1)]; nm = lambda x: x / (x @ np.array([.3, .59, .11]))
    size = save(n, even(np.sqrt(np.clip(L, 0, 1)) + ao * .2 * (o - o.mean()), flat, k, keep), even(h, hf, hk, .12), .5 + .5 * t * lean); total += size
    print(n.ljust(8), size // 1024, 'KB  mean', '#%02x%02x%02x' % tuple(int(255 * x ** (1 / 2.2)) for x in mean), ' ends', np.round(nm(lo), 2).tolist(), np.round(nm(hi), 2).tolist())
def fbm(seed, s, beta, sx=1, sy=1):                                  # clouds that tile
    r = np.random.default_rng(seed); f = np.sqrt((fq[:, None] * sy) ** 2 + (fq[None] * sx) ** 2); f[0, 0] = 1; g = np.fft.fft2(r.standard_normal((N, N))) * f ** -beta * np.exp(-(f * s) ** 2); g[0, 0] = 0; a = np.fft.ifft2(g).real; return a / a.std()
def at(a, dx, dy): i, j = np.meshgrid(np.arange(N), np.arange(N)); x, y = (i + dx) % N, (j + dy) % N; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - x0, y - y0; x1, y1 = (x0 + 1) % N, (y0 + 1) % N; x0 %= N; y0 %= N; return (a[y0, x0] * (1 - u) + a[y0, x1] * u) * (1 - v) + (a[y1, x0] * (1 - u) + a[y1, x1] * u) * v
def dune():                                                          # ripples: noise that was blurred along its crests and fed back on itself until lines grow out of it, steep on one side
    global total
    f = np.hypot(fq[:, None], fq[None]); th = np.abs(fq[:, None]) / (f + 1e-9); band = np.exp(-((f * N - 17) / 3.4) ** 2) * th ** 10; a = fbm(5, 0, 0)
    for _ in range(30): a = np.fft.ifft2(np.fft.fft2(a) * band).real; a = np.tanh(a / a.std() * 1.6)
    a = np.fft.ifft2(np.fft.fft2(a) * np.exp(-(f * N / 60) ** 2)).real; a /= a.std(); a = at(a, fbm(8, 6, 2.2) * 5, a * 7 + fbm(9, 6, 2.2) * 5); fade = np.clip(.75 + fbm(3, 30, 2.2) * .35, .2, 1.2); g = fbm(4, .5, .1)
    h = a * fade; l = -(np.roll(h, -3, 0) - np.roll(h, 3, 0)); size = save('dune', np.clip(.5 + .07 * l / l.std() + .045 * g + .05 * fbm(6, 4, 1.4), 0, 1), np.clip(.5 + .15 * h + .012 * g, 0, 1), 0 * h + .5); total += size; print('dune', size // 1024, 'KB')
def snow():                                                          # crust: long low scales the wind has cut, soft between them, fine grains on top
    global total
    a = fbm(21, 3, 1.7, 1, 2.6); a = at(a, fbm(22, 10, 2) * 16, fbm(23, 10, 2) * 16); s = np.maximum(a, .25 * a); e = np.roll(s, 5, 1) - np.roll(s, -5, 1); lump = fbm(24, 5, 1.6); g = fbm(25, .4, .15); h = .7 * s / s.std() + .45 * lump; size = save('snow', np.clip(.52 + .05 * np.clip(e / e.std(), -2.5, 2.5) + .05 * h / h.std() + .035 * g, 0, 1), np.clip(.45 + .15 * h / h.std() + .02 * g, 0, 1), 0 * h + .5); total += size; print('snow', size // 1024, 'KB')
dune(); snow()
photo('dirt', 'brown_mud_dry'); photo('rust', 'red_dirt_mud_01', hf=12); photo('grass', 'withered_grass', keep=.4, hf=16); photo('moss', 'leafy_grass', keep=.45, hf=16); photo('leaves', 'forest_leaves_03', k=.2); photo('mud', 'brown_mud_02', 45, .2, lean=0, hf=30)
photo('cracked', 'mud_cracked_dry_03', 40, .15); photo('rock', 'rock_face_03', 90, .35, hf=60); photo('clinker', 'tiger_rock', 60, .3, lean=0, hf=35); photo('burnt', 'burned_ground_01', 60, .25, .19); photo('asphalt', 'asphalt_02', 40, .25, mend=.09, lean=0, hf=4)
print(total // 1024, 'KB together')
