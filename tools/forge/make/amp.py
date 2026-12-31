import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from forge import *
# The outdoor amplifier: a stage box on a car. Front +z in the game (Blender -y). Its cone is a piece of its own ('cone'), the lamp a 'glow'

W, H, D = .46, .42, .30                                                # the wooden box, covered in black vinyl


@thing
def ampbox():
    hide = leather(name='hide', color='#26231f', size=.16, rough=.62, wear=.32, worn='#6a5842'); blk = plastic(name='blk', color='#171614', rough=.5, wear=.2, dirt=.4); paper = plastic(name='paper', color='#8a7c69', rough=.9, dirt=.3, wear=.05, scratch=0); cap = plastic(name='cap', color='#3a3531', rough=.6, dirt=.3, wear=.1, scratch=0); gum = rubber(color='#191817')
    al = steel(name='al', color='#a9a7a0', rough=.38, wear=.3, dirt=.4); cr = chrome(wear=.12, dirt=.3); horn = paint(name='horn', color='#b9a274', rough=.45, wear=.35, dirt=.45); red = plastic(name='red', color='#a72a1c', rough=.4, wear=.15); w = paint(name='ink', color='#d8cfb8', wear=0, dirt=.1)
    f = -D / 2                                                         # the front plane
    # the box: a frame round a sunk front board
    t = .022
    for s in (-1, 1): boxy((t, D, H), (s * (W / 2 - t / 2), 0, 0), hide, r=.008, seg=3); boxy((W - .004, D - .002, t), (0, 0, s * (H / 2 - t / 2)), hide, r=.008, seg=3)
    boxy((W - .01, .014, H - .01), (0, D / 2 - .014, 0), hide, r=.004)
    cx, cz, R = -.062, -.012, .140; cut(boxy((W - .03, .014, H - .03), (0, f + .042, 0), blk, r=.002), cyl(R - .003, .06, (cx, f + .042, cz), blk, 'y', 48, r=0))
    # the big speaker: frame, rubber edge, cone, dust cap
    lathe([(R + .012, .0), (R + .012, .007), (R + .004, .010), (R - .006, .008), (R - .010, .0)], (cx, f + .036, cz), al, 'y', 48, rot=(90, 0, 0))
    for i in range(8): a = i / 8 * TAU + .2; bolt((cx + (R + .004) * cos(a), f + .0275, cz + (R + .004) * sin(a)), 'y', .004, cr)
    with part('cone', 'off', hinge=(cx, f + .035, cz)):
        lathe([(R - .004, .0), (R - .010, .006), (R - .018, .006), (R - .024, .0)], (cx, f + .034, cz), gum, 'y', 48, rot=(90, 0, 0))
        lathe([(R - .022, .001), (R * .62, -.019), (R * .30, -.035), (.030, -.037), (.030, -.040), (R * .30, -.038), (R * .62, -.022), (R - .022, -.002), (R - .022, .001)], (cx, f + .034, cz), paper, 'y', 48, rot=(90, 0, 0))
        lathe([(.036, -.036), (.034, -.026), (.024, -.018), (.010, -.0145), (0, -.014)], (cx, f + .034, cz), cap, 'y', 28, rot=(90, 0, 0))
    # behind the cone it is dark, not hollow
    cyl(R - .004, .004, (cx, f + .072, cz), blk, 'y', 40)
    # the horn for the high notes: a flared mouth beside it
    hx = .158; slab([(-.040, -.150), (.040, -.150), (.040, .120), (-.040, .120)], .010, (hx, f + .032, 0), horn, 'y', .004, 2, holes=())
    for i in range(6): k = 1 - i / 6; boxy((.066 * k + .006, .003, .236 * (.55 + .45 * k)), (hx, f + .0262 + .0006 * i, -.015), horn if i % 2 == 0 else blk, r=.001, seg=1)
    for z in (-.142, .112):
        for x in (-.032, .032): bolt((hx + x, f + .026, z), 'y', .0035, cr)
    # steel bars in front, on two uprights
    for i in range(11): z = -.172 + i * .0318; tube([(-W / 2 + .020, f + .012, z), (W / 2 - .020, f + .012, z)], .0024, al, seg=6, res=1)
    for x in (-W / 2 + .034, .098, W / 2 - .034): boxy((.008, .004, H - .046), (x, f + .0165, 0), al, r=.001)
    # name plate
    boxy((.150, .005, .036), (-.062, f + .0062, -.166), red, r=.0015)
    text('PEPI', .030, (-.062, f + .0028, -.1768), w, 'y', depth=.0022, bold=.0012)
    # corners of pressed steel, rubber feet
    for x in (-1, 1):
        for z in (-1, 1):
            for y in (-1, 1):
                p = (x * (W / 2 - .014), y * (D / 2 - .014), z * (H / 2 - .014)); boxy((.036, .036, .036), p, cr, r=.009, seg=3)
        for y in (-1, 1): cyl(.016, .014, (x * (W / 2 - .062), y * (D / 2 - .055), -H / 2 - .005), gum, 'z', 16, r=.003, top=.013)
    # the strip with the knobs, on top at the front
    boxy((.300, .060, .008), (-.040, f + .058, H / 2 + .003), al, r=.0015)
    for i in range(5):
        x = -.158 + i * .048; cyl(.0125, .016, (x, f + .058, H / 2 + .014), blk, 'z', 20, r=.002, top=.0108); boxy((.0022, .010, .0014), (x, f + .052, H / 2 + .0222), w, r=.0003, seg=1)
        with detail():
            for j in range(9): a = -2.3 + j * .575; boxy((.001, .0035, .0005), (x + .0175 * sin(a), f + .058 - .0175 * cos(a), H / 2 + .0072), blk, rot=(0, 0, a * 57.3), r=.0001, seg=1)
    cyl(.0085, .006, (.084, f + .058, H / 2 + .009), cr, 'z', 18, r=.0015); ball(.0062, (.084, f + .058, H / 2 + .012), glow(color='#ff5a2a'), seg=14, rings=8); ball(.0056, (.084, f + .058, H / 2 + .0115), red, seg=12, rings=8)
    # a carrying handle: leather over steel, on two brackets
    for s in (-1, 1): boxy((.030, .026, .010), (s * .092, .040, H / 2 + .004), cr, r=.003); bolt((s * .098, .040, H / 2 + .009), 'z', .004, al)
    tube([(-.090, .040, H / 2 + .006), (-.080, .040, H / 2 + .026), (-.045, .040, H / 2 + .034), (.045, .040, H / 2 + .034), (.080, .040, H / 2 + .026), (.090, .040, H / 2 + .006)], .009, hide, seg=10, res=5)
    # the back: sockets, a grid for the heat, a coil of cable
    boxy((.160, .006, .090), (.090, D / 2 - .004, -.110), al, r=.0015)
    for i in range(3): cyl(.0085, .010, (.044 + i * .046, D / 2 + .001, -.092), blk, 'y', 16, r=.0015)
    for i in range(7): boxy((.190, .006, .006), (-.080, D / 2 - .005, .060 + i * .014), blk, r=.001, seg=1)
    for i in range(3): torus(.048 + i * .0045, .0036, (-.110, D / 2 + .002 + i * .0045, -.100), gum, 'y', 30, 7)
    boxy((.012, .022, .112), (-.110, D / 2 + .008, -.100), red, r=.002)
    finish('ampbox', tris=2200, tex=480, q=80, ao_dist=.07, cage=.004)


run()
