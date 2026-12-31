"""The two pictures behind the insides of the cars, src/tex/hide.jpg and rug.jpg: three grey surfaces packed into the colours of one picture (KIND.leather, carpet, cloth, cord, wood in src/look.js).
   hide: red = grain of leather, green = where it is worn and cracked, blue = walnut.   rug: red = carpet, green = herringbone wool, blue = corduroy.   All from polyhaven.com (CC0)
   run with the python inside Blender: <blender>/python/bin/python.exe tools/forge/fabrics.py <folder with the 2k jpgs> src/tex"""
import sys, numpy as np, OpenImageIO as O
D, OUT = sys.argv[1:3]; N = 1024
def grey(n): b = O.ImageBuf(f'{D}/{n}_2k.jpg'); a = O.ImageBufAlgo.resize(b, filtername='lanczos3', roi=O.ROI(0, N, 0, N)).get_pixels(O.FLOAT); return a[..., :3].mean(2) if a.shape[2] >= 3 else a[..., 0]
def blur(a, s): f = np.fft.fftfreq(N); g = np.exp(-2 * (np.pi * s) ** 2 * (f[:, None] ** 2 + f[None] ** 2)); return np.fft.ifft2(np.fft.fft2(a) * g).real
def even(a, s, k=.17, keep=0.): lo = blur(a, s); h = a - lo; r = h / (h.std() + 1e-6) + keep * (lo - lo.mean()) / (lo.std() + 1e-6); return np.clip(.5 + k * r / np.sqrt(1 + keep ** 2), 0, 1)      # the same brightness everywhere, or one sees the tile
def save(n, *c):
    s = O.ImageSpec(N, N, 3, O.UINT8); s.attribute('CompressionQuality', 86); s.attribute('jpeg:subsampling', '4:4:4'); o = O.ImageOutput.create(f'{OUT}/{n}.jpg'); o.open(f'{OUT}/{n}.jpg', s); o.write_image(np.stack(c, 2).astype(np.float32)); o.close()
save('hide', even(1 - grey('brown_leather_Rough'), 10, .19), even(grey('leather_red_03_Rough'), 90, .17, .7), even(grey('natural_walnut_veneer_Diffuse'), 80, .20, .3))
save('rug', even(grey('dirty_carpet_AO') * .6 + grey('dirty_carpet_Displacement') * .4, 24, .18), even(grey('poly_wool_herringbone_AO'), 24, .19), even(grey('ribbed_corduroy_AO'), 24, .19))
