"""The old missile silo (src/art/silo.js puts the pieces up): stairs, guide rails, pipes and the blast door of the shaft, the collar, the two lids with hinges and rams, lamp masts, fence, guard post. Runs are one metre along x (or y) and get stretched: they have no ends unless it says so"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from site_ import *
import car as K

IRON, YEL, BARE, DARK, RUST, BLACK, GREY, TREAD_ = [(lambda a: lambda: M(*a))(a) for a in (('steel', '#ffffff', 'iron'), ('steel', '#ffffff', 'rail'), ('bare', '#d4d2cb'), ('steel', '#57554f'), ('steel', '#6d4630'), ('steel', '#2b2926'), ('steel', '#8a8980'), ('bare', '#a5a29b'))]      # made when a part asks for them
con = lambda k=1.: (lambda: M('concrete', '#%02x%02x%02x' % ((int(255 * k),) * 3), 'con'))
door_ = lambda k=1.: (lambda: M('steel', '#%02x%02x%02x' % ((int(255 * k),) * 3), 'door'))
AX = {'x': lambda x, y, z: (x, y, z), 'y': lambda x, y, z: (-y, x, z), 'z': lambda x, y, z: (-z, y, x)}      # where the length of a run goes

def quads(Q, mat):
    """flat faces [(corners, normal)], turned the right way round"""
    P, N, I = [], [], []
    for c, n in Q:
        c = [v3(p) for p in c]; n = unit(v3(n)); o = len(P); P += [tuple(p) for p in c]; N += [tuple(n)] * len(c); f = float(np.cross(c[1] - c[0], c[2] - c[0]).dot(n)) > 0
        for i in range(1, len(c) - 1): I += [o, o + i, o + i + 1] if f else [o, o + i + 1, o + i]
    K._raw(P, N, I, mat() if callable(mat) else mat)
def prof(sec, mat, a=-.5, b=.5, ax='x', at_=(0, 0, 0), close=False, ends=()):
    """a folded sheet or a rolled bar: section [(z, y), ...], out along the bottom, up the front, back over the top, down the back. Two triangles a side. ends: -1 and/or 1, closed there"""
    T = AX[ax]; Q = []; s = lambda p: tuple(v3(p) + v3(at_))
    for (z0, y0), (z1, y1) in zip(sec, sec[1:] + sec[:1] if close else sec[1:]): Q.append(([s(T(a, y0, z0)), s(T(b, y0, z0)), s(T(b, y1, z1)), s(T(a, y1, z1))], T(0, -(z1 - z0), y1 - y0)))
    for e in ends: Q.append(([s(T(a if e < 0 else b, y, z)) for z, y in sec], T(e, 0, 0)))
    quads(Q, mat)
def blk(x0, x1, y0, y1, z0, z1, mat, f='xXyYzZ'):
    """a box of which only the faces f are made (capital: the far side)"""
    c = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k]); A = dict(x=([c(0, 0, 0), c(0, 0, 1), c(0, 1, 1), c(0, 1, 0)], (-1, 0, 0)), X=([c(1, 0, 0), c(1, 0, 1), c(1, 1, 1), c(1, 1, 0)], (1, 0, 0)), y=([c(0, 0, 0), c(1, 0, 0), c(1, 0, 1), c(0, 0, 1)], (0, -1, 0)), Y=([c(0, 1, 0), c(1, 1, 0), c(1, 1, 1), c(0, 1, 1)], (0, 1, 0)), z=([c(0, 0, 0), c(1, 0, 0), c(1, 1, 0), c(0, 1, 0)], (0, 0, -1)), Z=([c(0, 0, 1), c(1, 0, 1), c(1, 1, 1), c(0, 1, 1)], (0, 0, 1)))
    quads([A[k] for k in f], mat)
def sect(a, b, side, sec, mat, ends=()):
    """a bar from a to b with the outline sec [(u, v), ...] against the clock seen from b: u towards `side`, v square to it. Two triangles a side"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(v3(side) - d * d.dot(v3(side))); t = np.cross(d, s); p = [s * u + t * v for u, v in sec]; Q = []
    for p0, p1 in zip(p, p[1:] + p[:1]): Q.append(([a + p0, b + p0, b + p1, a + p1], np.cross(p1 - p0, d)))
    for e in ends: Q.append(([(b if e > 0 else a) + q for q in p], d * e))
    quads(Q, mat)
def stick(a, b, side, w, t, mat, ends=()): sect(a, b, side, [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], mat, ends)
def tub(a, b, r, mat, n=6, r1=None, ends=()):
    """a round bar from a to b with smooth sides, r1: its radius at b"""
    a, b = v3(a), v3(b); d = unit(b - a); s = unit(np.cross(d, v3((0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))); t = np.cross(d, s); r1 = r if r1 is None else r1; P, N, I = [], [], []
    for i in range(n + 1): k = s * cos(TAU * i / n) + t * sin(TAU * i / n); P += [tuple(a + k * r), tuple(b + k * r1)]; N += [tuple(unit(k + d * (r - r1) / max(1e-6, float(np.linalg.norm(b - a)))))] * 2
    for i in range(n): q = i * 2; I += [q, q + 3, q + 1, q, q + 2, q + 3]
    K._raw(P, N, I, mat() if callable(mat) else mat)
    for e in ends: c, q = (b, r1) if e > 0 else (a, r); quads([([c + (s * cos(TAU * i / n) + t * sin(TAU * i / n)) * q for i in range(n)], d * e)], mat)
def loop(R, r, at_, mat, n=14, m=5):
    """a ring that looks along z, n steps round and m sides"""
    P, N, I = [], [], []
    for i in range(n + 1):
        a = TAU * i / n
        for j in range(m + 1): q = TAU * j / m; k = (cos(a) * cos(q), sin(a) * cos(q), sin(q)); P.append((at_[0] + cos(a) * R + k[0] * r, at_[1] + sin(a) * R + k[1] * r, at_[2] + k[2] * r)); N.append(k)
    for i in range(n):
        for j in range(m): q = i * (m + 1) + j; I += [q, q + m + 1, q + m + 2, q, q + m + 2, q + 1]
    K._raw(P, N, I, mat() if callable(mat) else mat)


# ---------------------------------------------------------------- the stairs: one flight. x 0 the wall, 1.35 its free side; it starts at z 3.85, y 0 and ends at z -3.85, y -4. Gratings are painted ones with holes in them (silo.js)
L, N_ = 3.85, 16
line = lambda z, h=0.: -(L - z) * 4 / (2 * L) + h                        # height of the slope at z
@part
def flight():
    a, b = lambda x, h: (x, line(L, h), L), lambda x, h: (x, line(-L, h), -L); C = [(-.15, -.018), (.15, -.018), (.15, .052), (.125, .052), (.125, 0), (-.125, 0), (-.125, .052), (-.15, .052)]
    sect(a(1.30, -.06), b(1.30, -.06), (0, 1, 0), [(u, -v) for u, v in C][::-1], IRON, (-1, 1)); stick(a(.05, -.06), b(.05, -.06), (0, 1, 0), .30, .05, IRON, (-1, 1))
    for j in range(N_):
        y, z = -.25 * (j + .5) + .01, L - 2 * L * (j + .5) / N_; blk(.075, 1.28, y - .052, y, z - .222, z - .17, TREAD_, 'yYz')
@part
def handrail():                                                         # on the free side of a flight: x 0 the middle of it
    for h, r, n in ((1.05, .026, 7), (.56, .018, 5)): tub((0, line(L, h), L), (0, line(-L, h), -L), r, YEL, n, ends=(-1, 1) if r > .02 else ())
    for j in range(6): z = L - .06 - (2 * L - .12) * j / 5; stick((0, line(z, .05), z), (0, line(z, 1.03), z), (1, 0, 0), .042, .042, YEL)
@part
def landing():                                                          # its frame; 1.35 square, y 0 its foot, .14 high
    for ry in range(4):
        e = [(0, 1), (1, 0), (0, -1), (-1, 0)][ry]; t = (e[1], -e[0]); stick((e[0] * .645 - t[0] * .67, .065, e[1] * .645 - t[1] * .67), (e[0] * .645 + t[0] * .67, .065, e[1] * .645 + t[1] * .67), (0, 1, 0), .13, .05, IRON)
@part
def knees():                                                            # what carries a landing: two struts down to the walls at x -.675 and z .675
    for p, q in (((.55, 0, .56), (.55, -.62, .675)), ((-.56, 0, -.55), (-.675, -.62, -.55)), ((-.56, 0, .5), (-.675, -.9, .6))): stick(p, q, (1, 0, 0) if p[0] > 0 else (0, 0, 1), .07, .07, IRON)
    blk(.46, .64, -.74, -.50, .655, .675, DARK, 'xXyYz'); blk(-.675, -.655, -.74, -.50, -.64, -.46, DARK, 'XyYzZ')
@part
def railrun():                                                          # a railing along x: two rails, .8 high
    tub((-.5, .775, 0), (.5, .775, 0), .026, YEL, 7); tub((-.5, .40, 0), (.5, .40, 0), .018, YEL, 5)
@part
def railpost(): stick((0, 0, 0), (0, .77, 0), (1, 0, 0), .042, .042, YEL)

# ---------------------------------------------------------------- the shaft
@part
def lip():                                                              # the steel edge of the hole: z 0 the wall of the shaft, hole at +z, y 0 the ground
    prof([(0, -.46), (.02, -.46), (.02, .05), (.008, .062), (-.17, .062), (-.17, .03)], IRON)
@part
def collar():                                                           # the kerb round it, .4 wide and .36 high, shod with steel; +z looks away from the hole
    prof([(.2, -.02), (.2, .06)], con(.8)); prof([(-.2, .06), (-.2, -.02)], con(.8)); prof([(.2, .055), (.212, .055), (.212, .335), (.19, .362), (-.19, .362), (-.212, .335), (-.212, .055), (-.2, .055)], IRON)
@part
def collarend():                                                        # its end, looks along +x
    quads([([(0, -.02, -.2), (0, -.02, .2), (0, .2, .212), (0, .335, .212), (0, .362, .19), (0, .362, -.19), (0, .335, -.212), (0, .2, -.212)], (1, 0, 0))], IRON)
@part
def guide():                                                            # what the platform runs along: one metre up, the wheel runs on the side x 0
    prof([(-.11, 0), (.11, 0), (.11, .022), (.014, .022), (.014, .13), (.07, .13), (.07, .15), (-.07, .15), (-.07, .13), (-.014, .13), (-.014, .022), (-.11, .022)][::-1], IRON, 0, 1, 'y', close=True, at_=(0, 0, 0))
@part
def guidecap(): blk(-.17, .02, 0, .02, -.13, .13, DARK)
@part
def tie():                                                              # from the wall at x 0 to a guide at x 1
    stick((0, 0, 0), (1, 0, 0), (0, 1, 0), .11, .07, IRON); stick((.02, -.62, 0), (.93, -.05, 0), (0, 1, 0), .07, .05, IRON); blk(0, .02, -.74, .12, -.11, .11, DARK, 'XyY')
@part
def cage():                                                             # a lamp on an arm: its light at 0 0 0, the wall at x -.75
    stick((-.75, .20, 0), (0, .20, 0), (0, 1, 0), .045, .03, BLACK); blk(-.75, -.73, .06, .34, -.09, .09, BLACK, 'XyYzZ'); tub((0, .23, 0), (0, .10, 0), .05, BLACK, 7, .085, (-1,)); tub((0, .10, 0), (0, .07, 0), .12, BLACK, 8, .135, (-1, 1)); R3 = [(.008, 0), (-.005, .008), (-.005, -.008)]
    for i in range(4): a = TAU * (i + .5) / 4; p, q = (cos(a) * .115, .08, sin(a) * .115), (cos(a) * .11, -.10, sin(a) * .11); sect(p, q, (cos(a), 0, sin(a)), R3, BARE); sect(q, (0, -.17, 0), (0, 1, 0), R3, BARE)
@part
def risers():                                                           # three pipes up a wall, a metre of them: z 0 the wall
    for x, r, n, m in ((-.27, .105, 10, IRON), (.03, .07, 8, lambda: M('steel', '#ffffff', 'pipe')), (.24, .045, 6, BARE)): tub((x, 0, .04 + r), (x, 1, .04 + r), r, m, n)
@part
def clamp_():                                                           # what holds them
    blk(-.43, .36, -.04, .04, 0, .27, DARK, 'xXyYZ')
@part
def socket():                                                           # where they come out of the wall: a cast block, y 0 its middle
    b = con(.9); prof([(0, -.24), (.20, -.17), (.27, -.10), (.27, .10), (.20, .17), (0, .24)], b, -.5, .45, ends=(-1, 1))
@part
def flanges():                                                          # a joint of the three
    for x, r, n in ((-.27, .105, 10), (.03, .07, 8), (.24, .045, 6)): tub((x, -.03, .04 + r), (x, .03, .04 + r), r + .045, DARK, n, ends=(-1, 1))
@part
def tray():                                                             # a ladder for cables, two metres of it, what lies in it runs on
    for x in (-.22, .22): prof([(.03, x - .012), (.03, x + .012), (.10, x + .012), (.10, x - .012)][::-1], DARK, 0, 2, 'y')
    for j in range(3): blk(-.21, .21, .33 + .667 * j - .02, .33 + .667 * j + .02, .045, .065, BARE, 'yZ')
    for x, w, c in ((-.11, .10, '#1f1d1c'), (.0, .07, '#5a2c20'), (.11, .10, '#22302d')): prof([(.065, x + w / 2), (.065 + w * .8, x + w / 4), (.065 + w * .8, x - w / 4), (.065, x - w / 2)], lambda c=c: M('plastic', c), 0, 2, 'y')
@part
def duct():                                                             # a metre of square air duct with its joint
    prof([(0, -.34), (.42, -.34), (.42, .34), (0, .34)][::-1], lambda: M('sheet', '#ffffff', 'duct'), 0, 1, 'y'); prof([(0, -.38), (.46, -.38), (.46, .38), (0, .38)][::-1], DARK, .47, .53, 'y', ends=(-1, 1))
@part
def ductend():                                                          # its mouth: y 0 the edge, a slanting hood with slats below
    d = lambda: M('sheet', '#ffffff', 'duct'); blk(-.38, .38, -.9, 0, 0, .46, d, 'xXY'); blk(-.38, .38, -.9, -.78, .40, .46, d, 'yZz'); blk(-.38, .38, -.12, 0, .40, .46, d, 'yZ')
    for j in range(5): quads([([(-.37, -.16 - j * .13, .36), (.37, -.16 - j * .13, .36), (.37, -.25 - j * .13, .45), (-.37, -.25 - j * .13, .45)], n) for n in ((0, 1, 1), (0, -1, -1))], DARK)
    quads([([(-.38, -.9, .30), (.38, -.9, .30), (.38, 0, .30), (-.38, 0, .30)], (0, 0, 1))], BLACK)
@part
def portal():                                                           # the frame of the door at the bottom, 3.6 x 3.3, cast in one with the wall: z 0 the wall, y 0 the floor
    F_ = con(.86); W, H = 1.7, 3.2
    prof([(0, -W - .12), (.10, -W - .12), (.15, -W - .05), (.15, -W + .33), (.05, -W + .36)][::-1], F_, 0, H, 'y'); prof([(.05, W - .36), (.15, W - .33), (.15, W + .05), (.10, W + .12), (0, W + .12)][::-1], F_, 0, H, 'y'); prof([(.05, H - .36), (.15, H - .33), (.15, H + .05), (.10, H + .12), (0, H + .12)], F_, -W - .05, W + .05)
@part
def blast():                                                            # the door in it that is shut for ever
    W, H = 1.7, 3.2; w, h = W - .36, H - .36; quads([([(-w, 0, .05), (w, 0, .05), (w, h, .05), (-w, h, .05)], (0, 0, 1))], door_(.9))
    for y in (.16, .98, 1.80, 2.62): prof([(.05, y - .11), (.12, y - .11), (.12, y - .085), (.075, y - .085), (.075, y + .085), (.12, y + .085), (.12, y + .11), (.05, y + .11)], door_(), -w + .07, w - .07, ends=(-1, 1))
    for x in (-.45, .45): blk(x - .05, x + .05, .28, 2.52, .05, .10, door_(.95), 'xXZ')
    for y in (.56, 1.39, 2.22):
        for s in (-1, 1): blk(min(s * (w - .30), s * (w + .12)), max(s * (w - .30), s * (w + .12)), y - .055, y + .055, .05, .165, BLACK, 'xXyYZ')
    for y in (.45, 2.3): tub((-w - .04, y - .2, .17), (-w - .04, y + .2, .17), .065, DARK, 8, ends=(-1, 1))
    loop(.27, .022, (.0, 1.39, .215), YEL, 12, 4); tub((0, 1.39, .05), (0, 1.39, .24), .05, BLACK, 8, ends=(1,))
    for i in range(3): a = PI / 2 + TAU * i / 3; stick((0, 1.39, .215), (cos(a) * .27, 1.39 + sin(a) * .27, .215), (0, 0, 1), .022, .03, YEL)

# ---------------------------------------------------------------- the lids. Half of one: x 0 its middle, 5 its end, y 0 its foot, 5.6 high, .8 thick, +z looks at the hole. Its other half is mirrored
@part
def lid():
    T_, e = .4, .36
    quads([([(0, 0, T_), (5 - e, 0, T_), (5 - e, 5.6 - e, T_), (0, 5.6 - e, T_)], (0, 0, 1))], con(.62))       # its outer side is silo.js'
    prof([(-T_ + .01, 5.6 - e), (-T_ - .02, 5.6 - e), (-T_ - .02, 5.57), (-T_ + .03, 5.62), (T_ - .03, 5.62), (T_ + .02, 5.57), (T_ + .02, 5.6 - e), (T_ - .01, 5.6 - e)][::-1], IRON, 0, 5.0, ends=(1,))
    quads([([(5 - e, 0, z), (4.97, 0, z), (4.97, 5.6 - e, z), (5 - e, 5.6 - e, z)], (0, 0, z)) for z in (-T_ - .02, T_ + .02)] + [([(5.02, 0, -T_ + .03), (5.02, 0, T_ - .03), (5.02, 5.57, T_ - .03), (5.02, 5.57, -T_ + .03)], (1, 0, 0))] + [([(4.97, 0, s * (T_ + .02)), (5.02, 0, s * (T_ - .03)), (5.02, 5.57, s * (T_ - .03)), (4.97, 5.57, s * (T_ + .02))], (1, 0, s)) for s in (-1, 1)] + [([(5 - e, 0, s * (T_ - .01)), (5 - e, 0, s * (T_ + .02)), (5 - e, 5.6 - e, s * (T_ + .02)), (5 - e, 5.6 - e, s * (T_ - .01))], (-1, 0, 0)) for s in (-1, 1)], IRON)
    for x in (1.7, 4.3):                                                # straps of the hinges
        stick((x, .1, -T_ - .025), (x, 1.75, -T_ - .025), (1, 0, 0), .34, .05, DARK, (1,))
    blk(3.08, 3.72, 2.72, 3.48, -T_ - .05, -T_, DARK, 'xXyYz')             # and the lug for the ram
    for x in (3.26, 3.54): quads([([(x + s * .035, 2.84, -T_ - .05), (x + s * .035, 3.36, -T_ - .05), (x + s * .035, 3.20, -T_ - .30), (x + s * .035, 3.00, -T_ - .30)], (s, 0, 0)) for s in (-1, 1)] + [([(x - .035, 3.36, -T_ - .05), (x + .035, 3.36, -T_ - .05), (x + .035, 3.20, -T_ - .30), (x - .035, 3.20, -T_ - .30)], (0, 1, -1)), ([(x - .035, 2.84, -T_ - .05), (x + .035, 2.84, -T_ - .05), (x + .035, 3.0, -T_ - .30), (x - .035, 3.0, -T_ - .30)], (0, -1, -1)), ([(x - .035, 3.0, -T_ - .30), (x + .035, 3.0, -T_ - .30), (x + .035, 3.20, -T_ - .30), (x - .035, 3.20, -T_ - .30)], (0, 0, -1))], DARK)
@part
def plug():                                                             # the thick part of it that fits into the hole: x 0 .. 4.4, y 0 .. 4, z 0 .. .42
    c = .16; X, Y, Z = 4.4, 4.0, .42
    quads([([(0, 0, Z - c), (X, 0, Z - c), (X - c, c, Z), (0, c, Z)], (0, -1, 1)), ([(0, Y, Z - c), (X, Y, Z - c), (X - c, Y - c, Z), (0, Y - c, Z)], (0, 1, 1)), ([(X, 0, Z - c), (X, Y, Z - c), (X - c, Y - c, Z), (X - c, c, Z)], (1, 0, 1)), ([(0, 0, 0), (X, 0, 0), (X, 0, Z - c), (0, 0, Z - c)], (0, -1, 0)), ([(0, Y, 0), (X, Y, 0), (X, Y, Z - c), (0, Y, Z - c)], (0, 1, 0)), ([(X, 0, 0), (X, Y, 0), (X, Y, Z - c), (X, 0, Z - c)], (1, 0, 0))], IRON)
    for x in (1.48, 2.96): blk(x - .09, x + .09, c - .02, Y - c + .02, Z, Z + .05, IRON, 'xXyYZ')
    blk(0, .09, c - .02, Y - c + .02, Z, Z + .05, IRON, 'XyYZ'); blk(0, X - c + .02, 1.92, 2.08, Z, Z + .035, IRON, 'XyYZ')
@part
def hinge():                                                            # its axle lies along x; the lid stands at -z ... y 0 the ground
    prof([(-.24, 0), (.27, 0), (.21, .13), (-.24, .13)], con(.8), -.38, .38, ends=(-1, 1))
    for s in (-1, 1): prof([(-.2, .13), (.16, .13), (.10, .40), (.0, .46), (-.10, .40)], IRON, s * .28 - .05, s * .28 + .05, ends=(-1, 1))
    tub((-.22, .29, 0), (.22, .29, 0), .15, DARK, 8)
    for s in (-1, 1): tub((s * .33, .29, 0), (s * .39, .29, 0), .09, BARE, 6, ends=(s,))
@part
def axle(): tub((-.5, .29, 0), (.5, .29, 0), .075, BARE, 8)
@part
def ram():                                                              # from its pin at y 0 to the pin on the lid at y 2.64; its hose looks along -x
    stick((0, -.10, 0), (0, .2, 0), (1, 0, 0), .30, .2, DARK, (-1,)); tub((0, .14, 0), (0, 1.66, 0), .165, IRON, 11, ends=(-1,)); tub((0, 1.60, 0), (0, 1.80, 0), .195, DARK, 11, .17, (-1, 1)); tub((0, 1.80, 0), (0, 2.50, 0), .085, lambda: M('bare', '#ffffff'), 8); stick((0, 2.46, 0), (0, 2.74, 0), (1, 0, 0), .19, .18, DARK, (-1, 1)); tub((0, 2.64, -.20), (0, 2.64, .20), .05, BARE, 6, ends=(-1, 1))
    blk(-.22, -.15, .34, 1.58, -.03, .03, BLACK, 'xyYzZ')
@part
def ramfoot():                                                          # .7 square, .4 high, with the fork for its pin at y .58. It looks along z
    prof([(-.35, 0), (.35, 0), (.35, .30), (.30, .36), (-.30, .36), (-.35, .30)], con(.85), -.35, .35, ends=(-1, 1)); blk(-.27, .27, .36, .39, -.25, .25, DARK, 'xXYzZ')
    for s in (-1, 1): prof([(-.15, .39), (.15, .39), (.10, .66), (-.10, .66)], IRON, s * .20 - .035, s * .20 + .035, ends=(-1, 1))

# ---------------------------------------------------------------- what stands about
@part
def flood():                                                            # a mast with two dead lamps, 7.4 high; they look along +z
    prof([(-.42, -.5), (.42, -.5), (.42, .10), (.34, .18), (-.34, .18), (-.42, .10)], con(.85), -.42, .42, ends=(-1, 1)); blk(-.2, .2, .18, .205, -.2, .2, DARK, 'xXYzZ')
    tub((0, .2, 0), (0, 3.4, 0), .125, IRON, 8, .105); tub((0, 3.4, 0), (0, 3.52, 0), .13, DARK, 8, ends=(-1, 1)); tub((0, 3.52, 0), (0, 7.35, 0), .10, IRON, 8, .07, (1,))
    blk(-.72, .72, 6.86, 6.95, -.05, .05, IRON)
    for s in (-1, 1): stick((s * .62, 6.88, 0), (0, 6.35, 0), (0, 0, 1), .05, .05, IRON)
    for s in (-1, 1):                                                   # the lamps
        x = s * .46; Q = lambda dz, r, y: [(x - r, y - r * .8, dz), (x + r, y - r * .8, dz), (x + r, y + r * .8, dz), (x - r, y + r * .8, dz)]; tl = lambda p: (p[0], 7.2 + (p[1] - 7.2) * .88 - p[2] * .47, .02 + p[2] * .88 + (p[1] - 7.2) * .47)
        a, b = [tl(p) for p in Q(-.14, .12, 7.2)], [tl(p) for p in Q(.16, .24, 7.2)]; c = [tl(p) for p in Q(.13, .215, 7.2)]
        quads([([a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]], n) for i, n in enumerate(((0, -1, -.3), (1, 0, 0), (0, 1, .3), (-1, 0, 0)))] + [(a, (0, .47, -.88))], BLACK); quads([(c, (0, -.47, .88))], lambda: M('glass', '#c9d6cf')) ; quads([([(p[0], p[1] + .02, p[2] - .05) for p in c], (0, -.47, .88))], lambda: M('plain', '#5d5a50'))
        stick((x, 6.94, 0), (x, 7.06, 0), (1, 0, 0), .07, .04, DARK)
@part
def signpost():                                                         # an H of .28, a metre of it
    prof([(-.14, -.14), (.14, -.14), (.14, -.118), (.012, -.118), (.012, .118), (.14, .118), (.14, .14), (-.14, .14), (-.14, .118), (-.012, .118), (-.012, -.118), (-.14, -.118)][::-1], IRON, 0, 1, 'y', close=True)
@part
def signfoot(): prof([(-.45, -.5), (.45, -.5), (.45, .06), (.36, .16), (-.36, .16), (-.45, .06)], con(.85), -.45, .45, ends=(-1, 1)); blk(-.24, .24, .16, .185, -.24, .24, DARK, 'xXYzZ')
@part
def signbox():                                                          # the name of the place: 3.2 x 1.2 x .3, looks both ways
    for s in (-1, 1): quads([([(-1.54, .06, s * .125), (1.54, .06, s * .125), (1.54, 1.14, s * .125), (-1.54, 1.14, s * .125)], (0, 0, s))], BLACK)
    f = lambda a, b, ax, at_, e=(): prof([(-.15, -.03), (.15, -.03), (.15, .03), (-.15, .03)], YEL, a, b, ax, at_=at_, close=True, ends=e)
    f(-1.6, 1.6, 'x', (0, .03, 0), (-1, 1)); f(-1.6, 1.6, 'x', (0, 1.17, 0), (-1, 1)); f(.06, 1.14, 'y', (-1.57, 0, 0)); f(.06, 1.14, 'y', (1.57, 0, 0))
    blk(-.17, .17, -.10, 0, -.16, .16, IRON, 'xXyzZ')
@part
def fencepost():                                                        # cast, 2.3 high, its head bends outwards (-z)
    for a, b, w0, w1 in (((0, -.4, 0), (0, 1.95, 0), .15, .11), ((0, 1.95, 0), (0, 2.28, -.30), .11, .08)):
        a, b = v3(a), v3(b); d = unit(b - a); u = np.cross(d, v3((1, 0, 0))); c = lambda p, w: [p + v3((x * w / 2, 0, 0)) + u * (y * w / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; A, B = c(a, w0), c(b, w1)
        quads([([A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]], A[i] + A[(i + 1) % 4] - 2 * a) for i in range(4)] + [(B, d)], con(.95))
@part
def wire(): sect((-.5, 0, 0), (.5, 0, 0), (0, 1, 0), [(.009, 0), (-.005, .009), (-.005, -.009)], BARE)
@part
def gang():                                                             # the gangway: z -1.3 .. 1.3, 1.7 wide, y 0 its top; the grating is silo.js'
    for s in (-1, 1): stick((s * .82, -.065, -1.3), (s * .82, -.065, 1.3), (0, 1, 0), .13, .06, IRON, (-1, 1)); blk(s * .82 - .03, s * .82 + .03, 0, .07, -1.28, 1.28, YEL, 'xXYzZ')
    for z in (-1.27, 0, 1.27): blk(-.79, .79, -.12, -.01, z - .03, z + .03, IRON, 'yzZ' if abs(z) < 1 else 'yYzZ')
    for s in (-1, 1): stick((s * .7, -.11, -.3), (s * .7, -.95, .78), (1, 0, 0), .07, .07, IRON)
@part
def step(): prof([(-.35, 0), (.35, 0), (.35, .10), (.32, .13), (-.32, .13), (-.35, .10)], IRON, -.85, .85, ends=(-1, 1))

# ---------------------------------------------------------------- the guard post: 5.2 x 4, its roof at y 0
@part
def hutroof():
    w, d, o = 2.85, 2.25, .0; c = con(.95)
    def band(l):
        for (a, ya), (b, yb) in zip(l, l[1:]): quads([([(-(w + a), ya, s * (d + a)), (w + a, ya, s * (d + a)), (w + b, yb, s * (d + b)), (-(w + b), yb, s * (d + b))], (0, a - b, s * (yb - ya))) for s in (-1, 1)] + [([(s * (w + a), ya, -(d + a)), (s * (w + a), ya, d + a), (s * (w + b), yb, d + b), (s * (w + b), yb, -(d + b))], (s * (yb - ya), a - b, 0)) for s in (-1, 1)], c)
    band([(-.27, 0), (.0, 0), (.0, .30), (-.10, .50), (-.42, .50), (-.42, .32)]); quads([([(-w + .42, .32, -d + .42), (w - .42, .32, -d + .42), (w - .42, .32, d - .42), (-w + .42, .32, d - .42)], (0, 1, 0))], con(.6))
@part
def hutfoot():                                                          # a battered foot along a wall, a metre of it
    prof([(.10, -.3), (.10, .34), (.0, .46)], con(.78))
@part
def hood():                                                             # over a slit: 1 wide, y 0 the top of the slit, z 0 the wall
    prof([(0, .03), (.26, .03), (.26, .11), (0, .20)], con(.9), ends=(-1, 1))
@part
def slit():                                                             # the bars in a slit: 1 wide and 1 high
    for x in (-.25, 0, .25): stick((x, 0, 0), (x, 1, 0), (1, 0, 0), .022, .03, DARK)
    stick((-.5, .5, 0), (.5, .5, 0), (0, 1, 0), .04, .025, DARK)
@part
def quoin():                                                            # a corner of it: x 0 and z 0 its faces, a metre
    quads([([(-.34, 0, .05), (0, 0, .05), (0, 1, .05), (-.34, 1, .05)], (0, 0, 1)), ([(0, 0, .05), (.05, 0, 0), (.05, 1, 0), (0, 1, .05)], (1, 0, 1)), ([(.05, 0, 0), (.05, 0, -.34), (.05, 1, -.34), (.05, 1, 0)], (1, 0, 0))], con(.84)); quads([([(-.34, 0, 0), (-.34, 0, .05), (-.34, 1, .05), (-.34, 1, 0)], (-1, 0, 0)), ([(0, 0, -.34), (.05, 0, -.34), (.05, 1, -.34), (0, 1, -.34)], (0, 0, -1))], con(.2))      # dark: the lamp of the room shines on what looks inwards
run('silo')
