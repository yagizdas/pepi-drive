"""The two pictures behind rocks, trees, cacti and poles, src/tex/stone.jpg and grain.jpg: three grey surfaces packed into the colours of one picture (src/art/cladding.js).
   stone: red = weathered boulder, green = sandstone in layers, blue = how high the boulder stands out.   grain: red = bark, green = boards that stood in the weather for years, blue = the skin of a cactus (worked out here, no photograph)
   Bark, boards, boulder and sandstone are from polyhaven.com (CC0): bark_brown_02, weathered_plank_siding (2k), rock_boulder_dry, cliff_side (1k)
   run with the python inside Blender: <blender>/python/bin/python.exe tools/forge/wilds.py <folder with the jpgs> src/tex"""
import sys, numpy as np, OpenImageIO as O
D, OUT = sys.argv[1:3]; N = 1024; SIDE = 768; rnd = np.random.default_rng(4)
def grey(n, size=N): b = O.ImageBuf(f'{D}/{n}.jpg'); a = O.ImageBufAlgo.resize(b, filtername='lanczos3', roi=O.ROI(0, size, 0, size)).get_pixels(O.FLOAT); return a[..., :3].mean(2) if a.shape[2] >= 3 else a[..., 0]
def blur(a, sy, sx=None): sx = sy if sx is None else sx; h, w = a.shape; g = np.exp(-2 * np.pi ** 2 * ((sy * np.fft.fftfreq(h)[:, None]) ** 2 + (sx * np.fft.fftfreq(w)[None]) ** 2)); return np.fft.ifft2(np.fft.fft2(a) * g).real      # wraps round, so what tiled goes on tiling
def even(a, s, k=.17, keep=0.): lo = blur(a, s); h = a - lo; r = h / (h.std() + 1e-6) + keep * (lo - lo.mean()) / (lo.std() + 1e-6); return np.clip(.5 + k * r / np.sqrt(1 + keep ** 2), 0, 1)      # the same brightness everywhere, or one sees the tile
def noise(sy, sx=None): a = blur(rnd.standard_normal((N, N)), sy, sx); return a / a.std()
def save(n, *c):
    b = O.ImageBuf(O.ImageSpec(N, N, 3, O.FLOAT)); b.set_pixels(O.ROI(0, N, 0, N), np.stack(c, 2).astype(np.float32).copy()); a = np.clip(O.ImageBufAlgo.resize(b, filtername='lanczos3', roi=O.ROI(0, SIDE, 0, SIDE)).get_pixels(O.FLOAT), 0, 1)
    s = O.ImageSpec(SIDE, SIDE, 3, O.UINT8); s.attribute('CompressionQuality', 84); s.attribute('jpeg:subsampling', '4:4:4'); o = O.ImageOutput.create(f'{OUT}/{n}.jpg'); o.open(f'{OUT}/{n}.jpg', s); o.write_image(a.astype(np.float32).copy()); o.close()
# boards: the inside of each of the 13 laid edge to edge, soft joints; short dark lines across the grain (where two boards meet) go, long cracks along it come
def boards():
    a = grey('wood2_Diffuse', 2048); H = 104; F = 24; S = H - F; top = [93, 236, 384, 530, 678, 824, 972, 1118, 1263, 1417, 1547, 1697, 1849]; out = np.zeros((S * 13, 2048)); w = np.minimum(1, np.minimum(np.arange(H) + .5, H - .5 - np.arange(H)) / F)[:, None]
    for i, y in enumerate(top): s = a[y + 14:y + 14 + H]; s = s / s.mean(); s = np.median(np.stack([np.roll(s, d, 1) for d in range(-9, 10, 3)]), 0) * .6 + s * .4 * (np.abs(s - np.roll(s, 9, 1)) < .3) + np.median(np.stack([np.roll(s, d, 1) for d in range(-9, 10, 3)]), 0) * .4 * (np.abs(s - np.roll(s, 9, 1)) >= .3); np.add.at(out, (np.arange(H) + i * S) % out.shape[0], s * w)
    b = O.ImageBuf(O.ImageSpec(2048, out.shape[0], 1, O.FLOAT)); b.set_pixels(O.ROI(0, 2048, 0, out.shape[0]), out[..., None].astype(np.float32).copy()); g = O.ImageBufAlgo.resize(b, roi=O.ROI(0, N, 0, N)).get_pixels(O.FLOAT)[..., 0]
    g = even(g, 20, .16, .45); c = noise(1.1, 60); m = noise(30, 60); g = g - np.clip((c - 1.55) * .8, 0, 1) * np.clip(m * .6 + .5, 0, 1) * .55 + noise(.8, 18) * .035; return np.clip(g, 0, 1).T
def cactus(): return np.clip(.5 + noise(1.2) * .035 + noise(5, 2.5) * .05 + noise(24, 7) * .07 - np.clip(noise(3) - 2.1, 0, 1) * .45 + np.clip(noise(7, 4) - 1.9, 0, 1) * .30, 0, 1)      # wax with pores, scars gone to cork
bark = even(grey('bark_brown_02_Diffuse') * .55 + grey('bark_brown_02_AO') * .45, 26, .20, .25); rock = even(grey('rock_boulder_dry_Diffuse'), 60, .17, .5); cliff = even(grey('cliff_side_Diffuse') * .5 + grey('cliff_side_AO') * .5, 60, .18, .45); high = even(grey('rock_boulder_dry_Displacement') * .6 + blur(grey('rock_boulder_dry_AO'), 1.) * .4, 40, .18, .5)
save('stone', rock, cliff, high); save('grain', bark, boards(), cactus())
