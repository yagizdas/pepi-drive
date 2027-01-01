import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# The little road computer everybody wears on the left arm (src/art/wristbox.js): a digital watch of about 1983 with a resin strap. The strap itself is made in the game, to the measure of each arm; its buckle and its loop are pieces of their own here
# In the game x runs along the arm, y is up on the screen, z comes out of the arm; 0 lies on the skin. The game lays one picture with face, print and screen at z = .0108, .0396 x .0320 wide, middle at y = .0005


def octa(w, h, c): x, y = w / 2, h / 2; return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]


def rim(w, h, r, n=4): x, y = w / 2 - r, h / 2 - r; return [(sx * x + r * cos(a), sy * y + r * sin(a)) for sx, sy, a0 in ((1, -1, -PI / 2), (1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI)) for a in [a0 + PI / 2 * i / n for i in range(n + 1)]]


@thing
def wristbox():
    fine = dict(soft=.0003, wear_width=.0005, dirt_size=.007)
    resin = plastic(name='resin', color='#2b2e2c', rough=.52, wear=.42, worn='#777a72', dirt=.5, scratch=.45, **fine); ring = plastic(name='ring', color='#1d1f1e', rough=.40, wear=.40, worn='#6d6f68', dirt=.45, scratch=.5, **fine)
    bright = steel(name='bright', color='#b4b2aa', rough=.30, wear=.3, dirt=.55, **fine); dark = darksteel(name='dark', color='#3a3b3d', wear=.5, dirt=.4, **fine)
    face = plastic(name='face', color='#15181a', rough=.34, wear=0, dirt=.25, scratch=.3, **fine); gum = rubber(name='gum', color='#171716', soft=.0003, dirt_size=.007)
    rust_ = paint(name='orange', color='#c8622c', wear=0, dirt=.1, scratch=.15, soft=.0002, dirt_size=.007)
    V = lambda x, y, z: (x, -z, y); W, H = .0510, .0470
    # the case: three steps, each with its own corner. Underneath a soft foot
    slab(octa(W - .004, H - .004, .0050), .0022, V(0, 0, .0016), gum, r=.0005)
    slab(octa(W, H, .0062), .0052, V(0, 0, .0050), resin, r=.0009, seg=3)
    top = slab(octa(W - .0030, H - .0030, .0054), .0064, V(0, 0, .0087), ring, r=.0011, seg=3)
    cut(top, slab(rim(.0398, .0322, .0030), .0060, V(0, .0005, .0133), ring, r=0))                       # the window lies deep
    mid = slab(rim(.0404, .0328, .0030), .0016, V(0, .0005, .0098), face, r=0)
    with detail():
        for i in range(7): boxy((.0010, .0010, .0011), V(-W / 2 + .0001, -.0045 + i * .0015, .0050), gum, r=.0002, seg=1)
    # screws: four in the corners of the ring, sunk, each turned another way
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        x, y = sx * .02045, sy * .01775
        cyl(.00170, .0008, V(x, y, .01175), dark, 'y', 14, .0002); cyl(.00135, .0010, V(x, y, .01195), bright, 'y', 12, .0003)
        with detail(): boxy((.0024, .0006, .0004), V(x, y, .01238), gum, rot=(0, 23 + i * 61, 0), r=0)
    # three keys on the lower step, the middle one orange
    for x, m in ((-.0112, gum), (0, rust_), (.0112, gum)): boxy((.0074, .0026, .0022), V(x, -.01935, .01155), m, r=.0007, seg=2)
    # two pushers on the right, one on the left, between guards, as on any watch
    for sx, y in ((1, .0105), (1, -.0105), (-1, -.0105)):
        cyl(.00165, .0032, V(sx * (W / 2 + .0006), y, .0054), bright, 'x', 12, .0004)
        for d in (-1, 1): boxy((.0024, .0040, .0013), V(sx * (W / 2 + .0002), y + d * .0031, .0052), resin, r=.0005)
    with detail():                                                     # the buzzer's holes
        for i in range(3): cyl(.00045, .0008, V(-.0035 + i * .0035, H / 2 - .0029, .01195), gum, 'y', 8, 0)
    # the strap comes out of the middle of both long sides: two horns with a pin between them
    for sy in (-1, 1):
        for sx in (-1, 1): boxy((.0042, .0058, .0090), V(sx * .0135, sy * (H / 2 + .0008), .0038), resin, r=.0011, seg=3)
        cyl(.0008, .0300, V(0, sy * (H / 2 + .0018), .0020), bright, 'x', 10, .0002)
    # x across the strap, y along it, z away from the arm; 0 is the inner side of the strap
    with part('buckle', 'off', hinge=V(0, -.060, 0)):
        slab(rim(.0226, .0140, .0028), .0017, V(0, -.060, .0030), bright, r=.0005, seg=2, holes=[rim(.0178, .0088, .0012, 3)]); boxy((.0019, .0013, .0128), V(0, -.0596, .0037), bright, r=.0004); cyl(.0012, .0190, V(0, -.0544, .0031), dark, 'x', 10, .0002)
    with part('loop', 'off', hinge=V(0, -.085, 0)): boxy((.0220, .0042, .0050), V(0, -.085, .0012), resin, r=.0011, seg=3)
    finish('wristbox', tris=1500, tex=448, q=84, ao=.7, ao_dist=.010, cage=.0008, sharp=32, most=1.5)


run()
