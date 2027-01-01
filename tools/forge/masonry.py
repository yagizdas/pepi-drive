"""The picture behind the walls of buildings, src/tex/masonry.jpg: three grey surfaces packed into the colours of one picture (src/art/fabric.js). Two metres square, worked out here, no photograph.
   red = brickwork: how high it stands (joints low), green = how dark each brick was burnt, blue = plaster: trowel marks, sand, hair cracks
   run with the python inside Blender: <blender>/python/bin/python.exe tools/forge/masonry.py src/tex"""
import sys, numpy as np, OpenImageIO as O
OUT = sys.argv[1]; N = 768; ROWS, COLS = 26, 8; rnd = np.random.default_rng(11)
def blur(a, sy, sx=None): sx = sy if sx is None else sx; h, w = a.shape; g = np.exp(-2 * np.pi ** 2 * ((sy * np.fft.fftfreq(h)[:, None]) ** 2 + (sx * np.fft.fftfreq(w)[None]) ** 2)); return np.fft.ifft2(np.fft.fft2(a) * g).real      # wraps round, so it tiles
def noise(sy, sx=None): a = blur(rnd.standard_normal((N, N)), sy, sx); return a / a.std()
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
y, x = np.mgrid[0:N, 0:N] + .5; wob = noise(9) * .9 + noise(3) * .35; wob2 = noise(11) * .9 + noise(3) * .35          # no edge of a brick is straight
v = ((y + wob) / N * ROWS) % ROWS; r = np.floor(v).astype(int) % ROWS; u = ((x + wob2) / N * COLS + (r % 2) * .5) % COLS; c = np.floor(u).astype(int) % COLS
H, W = N / ROWS, N / COLS; ey = np.minimum(v % 1, 1 - v % 1) * H; ex = np.minimum(u % 1, 1 - u % 1) * W; e = np.minimum(ex, ey); lean = rnd.uniform(-1, 1, (ROWS, COLS, 3))
face = .74 + noise(1.1) * .035 + noise(5) * .04 + lean[r, c, 0] * .07; pits = np.clip(noise(1.8) - 1.9, 0, 1) * .35; joint = .22 + noise(1.3) * .05; high = joint + (face - pits - joint) * smooth(1.2, 3.6, e + noise(2.2) * .55)
tone = np.clip(.5 + lean[r, c, 1] * .26 + noise(6) * .05 + noise(1.2) * .03, 0, 1) * smooth(1., 3., e) + .80 * (1 - smooth(1., 3., e))
trowel = noise(2.0, 22) * .30 + noise(26, 3.0) * .14 + noise(1.0) * .36 + noise(40) * .40; crack = np.abs(noise(46) + noise(14) * .22 + noise(4) * .05); thin = smooth(.022, .006, crack) * smooth(.2, 1., noise(60)); plaster = .55 + trowel * .11 - thin * .34
a = np.clip(np.stack([high, tone, plaster], 2), 0, 1).astype(np.float32); s = O.ImageSpec(N, N, 3, O.UINT8); s.attribute('CompressionQuality', 82); s.attribute('jpeg:subsampling', '4:4:4'); o = O.ImageOutput.create(f'{OUT}/masonry.jpg'); o.open(f'{OUT}/masonry.jpg', s); o.write_image(a.copy()); o.close(); print('masonry.jpg', a.reshape(-1, 3).mean(0), a.reshape(-1, 3).std(0))
