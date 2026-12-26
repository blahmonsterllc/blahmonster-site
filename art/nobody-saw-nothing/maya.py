"""Yucatan: the old city in the jungle one side of the road, a painted village and its goats the other. Same kit and rules as egypt.py."""
import random
from kit import *
from landmarks import LIT, low
from roswell import Lot, _solid
from roma import TAU
from egypt import slab, thin

L1, L2, L3, L4 = '#ddd5c0', '#cbc2aa', '#b5ac94', '#968e7a'
LIMES = (L1, L2, L3, '#d3cab3', '#c0b79f')
MOSS, FERN, JADE, RED, GOLD, NIGHT, TEAL, BONE = '#7f9a52', '#5f8646', '#3f9f7c', '#b84a34', '#e8b84a', '#2f2a2c', '#2f8f94', '#f0e8d2'


def spun(a, x, y):
    return math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y


def ramp(s, a, x, w, y0, z0, y1, z1, t, c):
    """A sloping slab from (y0, z0) up to (y1, z1), t thick, turned by a."""
    vs = [(*spun(a, x + q * w / 2, y), z) for y, z in ((y0, z0 - .4), (y1, z1 - .4), (y1, z1 + t), (y0, z0 + t)) for q in (-1, 1)]
    me = bpy.data.meshes.new('ramp')
    me.from_pydata(vs, [], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0), (0, 2, 4, 6), (1, 7, 5, 3)])
    s.flat.append(_solid(me, c))


def stairs(s, a, w, base, top, h, n, c=L1, rail=True, z0=0):
    """n steps from y = -base at the ground to y = -top at height h."""
    run = (base - top) / n
    for i in range(n):
        y = -base + run * (i + .5)
        s.block(*spun(a, 0, y + .55), z0 + i * h / n - .5, w, run + 1.1, h / n + .5, c if i % 2 else L2, 0, a)
    if rail:
        for q in (-1, 1):
            ramp(s, a, q * (w / 2 + .45), .9, -base - .1, z0, -top, z0 + h, .7, L3)


def serpent(s, a, x, y, z, k=1.0, c=JADE):
    """A stone snake's head, mouth open, very pleased with the turnout."""
    m, f = Matrix.Rotation(a, 4, 'Z'), lambda p: V((x, y, z)) + Matrix.Rotation(a, 3, 'Z') @ (V(p) * k)
    def put(o):
        o.data.transform(Matrix.Translation((x, y, z)) @ m @ Matrix.Scale(k, 4))
        s.round.append(o)
    put(low(blob([tube([(0, 1.2, 1.0), (0, .2, 1.25)], [.72, .8]), ball((0, -.2, 1.35), (.86, .9, .66)), ball((0, -1.1, 1.45), (.66, .85, .42)), tube([(0, -1.6, 1.62), (0, -1.95, 1.82)], [.4, .26])], mat(c), .1, 3), 420))
    put(low(blob([ball((0, -.5, .62), (.72, 1.0, .3)), ball((0, -1.2, .5), (.52, .7, .22))], mat(c), .1, 2), 180))
    put(ball((0, -.9, .92), (.5, .8, .26), mat('#8a2f2a'), seg=10))
    put(thin(tube([(0, -1.0, .9), (0, -1.9, .88), (0, -2.35, .62)], [.2, .17, .06], mat('#e0604a')), 40))
    for q in (-1, 1):
        put(ball((q * .56, -.5, 1.82), (.3, .3, .32), mat(BONE), seg=10))
        put(ball((q * .64, -.74, 1.86), (.14, .12, .17), mat(NIGHT), seg=8))
        put(thin(tube([(q * .3, -.62, 2.16), (q * .6, -.6, 2.22), (q * .84, -.36, 2.06)], .09, mat(GOLD)), 30))
        for i in range(3):
            put(lathe([(0, -.3), (.1, 0), (0, .02)], mat(BONE), (q * .42, -.75 - i * .36, 1.22), sub=0, seg=5))
    for i in range(7):  # feathers, for flying, which it has not got round to
        t = (i - 3) * .42
        put(ball((math.sin(t) * 1.0, .75, 1.35 + math.cos(t) * .95), (.2, .16, .52), mat((RED, GOLD, TEAL)[i % 3]), (0, t, 0), seg=8))


def tiers(s, size, top, h, n, rnd, panels=True):
    for i in range(n):
        w, z, t = size + (top - size) * i / (n - 1), i * h / n, h / n
        slab(s, 0, 0, z, w, w, w - .5, w - .5, t * .86, LIMES[(i * 2) % 5])
        s.block(0, 0, z + t * .84, w - .1, w - .1, t * .16 + .02, L1, 0)
        for f in range(4):
            a, m = f * math.pi / 2, max(2, int(w / 3.4))
            for k in range(m):
                q = (k + .5) / m * w - w / 2
                if panels and abs(q) > 5:
                    s.bit(*spun(a, q, -w / 2 + .1), z + t * .2, w / m * .66, .16, t * .46, L4 if (k + i) % 2 else L3, a)
                if rnd.random() < .42:  # the jungle is taking it back, a tuft at a time
                    s.bit(*spun(a, q + rnd.uniform(-1, 1), -w / 2 + .02), z + t * rnd.uniform(.45, .7), rnd.uniform(.6, 1.9), .2, t * rnd.uniform(.3, .55), rnd.choice((MOSS, FERN)), a)


def shrine(s, z, w, d, h, doors=4, frieze=RED):
    s.block(0, 0, z, w, d, h * .62, L1, .06)
    s.block(0, 0, z + h * .62, w + .5, d + .5, h * .1, L3, 0)
    s.block(0, 0, z + h * .7, w + .1, d + .1, h * .22, frieze, 0)
    s.block(0, 0, z + h * .92, w + .6, d + .6, h * .1, L1, .05)
    for f in range(doors):
        a = f * math.pi / 2
        r = (d if f % 2 == 0 else w) / 2
        s.block(*spun(a, 0, -r - .02), z, 2.1, .16, h * .52, NIGHT, 0, a)
        s.neon(*spun(a, 0, -r - .1), z + .06, 1.5, .08, h * .44, LIT, a)
        s.block(*spun(a, 0, -r - .06), z + h * .52, 2.8, .3, .3, GOLD, 0, a)
        n = int((w if f % 2 == 0 else d) / 1.1)
        for i in range(n):
            q = (i - (n - 1) / 2) * 1.1
            s.bit(*spun(a, q, -r - .1), z + h * .74, .5, .12, h * .14, (GOLD, TEAL, BONE)[i % 3], a)


def castillo():
    """Ninety-one steps a side and one on top: a calendar you can fall down."""
    s, rnd = Lot(), random.Random(4)
    tiers(s, 40, 13.5, 18, 9, rnd)
    for f in range(4):
        a = f * math.pi / 2
        stairs(s, a, 6.4, 21.6, 6.4, 18, 24)
        for q in (-1, 1):
            x, y = spun(a, q * 3.65, -22.6)
            if f in (0, 1):
                serpent(s, a, x, y, 0, 1.05, (JADE, TEAL)[q > 0])
            else:
                s.block(x, y, 0, 1.3, 1.8, 1.4, L3, .1, a)
    shrine(s, 18, 9, 9, 5.4)
    for i in range(5):
        for f in range(4):
            s.bit(*spun(f * math.pi / 2, (i - 2) * 1.9, -4.7), 23.5, .7, .4, .9, L2, f * math.pi / 2)
    return s.done()


def steep():
    """The tall one. The priests had calves like tree trunks."""
    s, rnd = Lot(), random.Random(8)
    tiers(s, 21, 10.5, 22, 6, rnd, False)
    stairs(s, 0, 4.6, 12.6, 5, 22, 30)
    shrine(s, 22, 8.4, 6.6, 5, 1, TEAL)
    for i, (w, h) in enumerate(((7, 2.4), (6, 2.2), (4.8, 2))):  # the roof comb, with somebody looking out of it
        s.block(0, .8, 27 + sum((2.4, 2.2)[:i]), w, 1.6, h, (L1, L2, L1)[i], .08)
        for q in (-1, 1):
            s.bit(q * w * .36, -.1, 27.5 + i * 2.3, .8, .2, 1.2, (RED, GOLD, TEAL)[i])
    for q in (-1, 1):
        s.round.append(ball((q * .95, -.05, 30.5), (.62, .3, .62), mat(BONE), seg=12))
        s.round.append(ball((q * .95, -.28, 30.4), (.26, .16, .3), mat(NIGHT), seg=9))
        s.round.append(ball((q * 2.5, -.05, 29.6), (.4, .3, .7), mat(GOLD), seg=9))
    s.round.append(low(blob([ball((0, -.2, 29.7), (.42, .6, .62)), ball((0, -.5, 29.35), (.3, .4, .3))], mat(L3), .1, 2), 120))
    s.block(0, -.1, 28.1, 2.6, .3, .7, NIGHT, 0)
    for i in range(5):
        s.bit((i - 2) * .5, -.3, 28.42, .36, .16, .34, BONE)
    for f, x, z0, z1 in ((1, 3, 14, 4), (1, -4, 21, 9), (3, 2, 21, 7), (3, -5, 12, 2), (0, 7, 11, 2), (0, -6.4, 18, 6)):  # creepers hanging off the edges
        a, p = f * math.pi / 2, []
        for i in range(6):
            z = z0 + (z1 - z0) * i / 5
            p.append((*spun(a, x + math.sin(i * 1.7) * .7, -10.7 + 5.1 * z / 22), z))
        s.round.append(thin(tube(p, .2, mat(FERN)), 90))
        for q in p:
            s.round.append(ball(q, (.8, .8, .45), mat(MOSS), seg=6))
    return s.done()


def chacmool(s, x, y, z, k=1.0):
    """Lying back on his elbows, holding a dish, looking straight at you. Has been waiting for his order since 900 AD."""
    f = lambda p: (x + p[0] * k, y + p[1] * k, z + p[2] * k)
    s.block(x, y, z, 3.6 * k, 1.6 * k, .4 * k, L3, .05)
    s.round.append(low(blob([tube([f((1.1, 0, 1.0)), f((.2, 0, .85)), f((-.6, 0, .9))], [.5 * k, .42 * k, .4 * k])] + [tube([f((-.5, q * .3, .85)), f((-1.2, q * .34, 1.5)), f((-1.5, q * .34, .55))], [.26 * k, .25 * k, .2 * k]) for q in (-1, 1)] + [tube([f((1.2, q * .5, 1.2)), f((1.35, q * .62, .55)), f((.7, q * .5, .65))], [.2 * k, .19 * k, .16 * k]) for q in (-1, 1)] + [ball(f((1.4, -.1, 1.85)), (.44 * k, .44 * k, .46 * k))], mat(L1), .08 * k, 2), 700))
    for q in (-1, 1):
        s.round.append(ball(f((1.4 + q * .17, -.5, 1.92)), (.12 * k, .07 * k, .11 * k), mat(BONE), seg=8))
        s.round.append(ball(f((1.4 + q * .17, -.56, 1.91)), (.055 * k, .04 * k, .06 * k), mat(NIGHT), seg=6))
        s.block(*f((1.4 + q * .5, -.1, 1.6)), .16 * k, .5 * k, .5 * k, TEAL, .03)
    s.block(*f((1.4, -.1, 2.2)), 1.0 * k, .95 * k, .24 * k, TEAL, .04)
    s.spin(*f((0, 0, 1.15)), [(.2 * k, 0), (.55 * k, .22 * k), (.5 * k, .26 * k), (0, .14 * k)], RED, 14)


def warriors():
    """A platform, a hall with no roof, and a waiter."""
    s, rnd = Lot(), random.Random(6)
    for i in range(4):
        w = 25 - i * 2.2
        slab(s, 0, 2, i * 1.8, w, w * .8, w - .4, w * .8 - .4, 1.5, LIMES[i])
        s.block(0, 2, i * 1.8 + 1.48, w - .1, w * .8 - .1, .34, L1, 0)
        for f, q in ((0, w * .4 - 2), (1, w / 2), (3, w / 2)):
            a = f * math.pi / 2
            for k in range(8):
                g = (k - 3.5) * (w if f == 0 else w * .8) / 8
                if f or abs(g) > 3.4:
                    c = (0, 2) if f else (0, 0)
                    x, y = spun(a, g, -q + (.1 if f else .08))
                    s.bit(x + c[0], y + c[1] * (1 if f else 0), i * 1.8 + .4, 1.4, .18, .8, (RED, L4, TEAL, L4)[(k + i) % 4], a)
    stairs(s, 0, 5, 11.4, 5.6, 7.3, 11)
    for q in (-1, 1):
        serpent(s, 0, q * 3, -12, 0, .8, (JADE, TEAL)[q > 0])
        s.block(q * 1.9, -2.8, 7.3, 1, 1, 4.4, RED, .06)
        serpent(s, 0, q * 1.9, -3.2, 7, .55, GOLD)
        s.block(q * 8, 3.6, 7.3, 1, 11, 3.8, L2, .05)
        s.block(q * 5.3, -2, 7.3, 5.4, .9, 3.8, L2, .05)
        for y in (.6, 3.6, 6.6):
            s.block(q * 3.6, y, 7.3, 1, 1, 3.6, L1, .06)
            s.block(q * 3.6, y, 10.7, 1.3, 1.3, .3, L3, 0)
    s.block(0, 9, 7.3, 17, .9, 3.8, L2, .05)
    chacmool(s, 0, -4.7, 7.3, .95)
    return s.done()


def pillar():
    """One of a thousand. The rest are round here somewhere."""
    s = Lot()
    s.block(0, 0, 0, 1.6, 1.6, .3, L3, .04)
    for i in range(5):
        s.block(0, 0, .3 + i * .8, 1.14, 1.14, .78, LIMES[i], .05)
        for f in range(4):
            s.bit(*spun(f * math.pi / 2, (-.2, .16, 0)[i % 3], -.58), .45 + i * .8, (.34, .5, .24)[i % 3], .06, (.46, .24, .5)[i % 3], (RED, TEAL, L4, GOLD, L4)[(i + f) % 5], f * math.pi / 2)
    s.block(0, 0, 4.3, 1.5, 1.5, .36, L1, .04)
    s.bit(.4, -.66, 4, .5, .16, .55, MOSS)
    return s.done()


def ballcourt():
    """The great ball court. Hips only. The losing captain was asked to stay behind."""
    s, rnd = Lot(), random.Random(3)
    for q in (-1, 1):
        s.block(q * 10.4, 0, 0, 4.4, 38, 6.6, L2, .06)
        slab(s, q * 7.6, 0, 0, 2.4, 37, 1.4, 37, 1.6, L1)
        s.block(q * 10.4, 0, 6.6, 4.8, 38.4, .4, L1, 0)
        for i in range(12):  # carved players along the bench, mid-argument
            y = (i - 5.5) * 3
            s.bit(q * 8.12, y, 2.2, .18, 1.5, 2.2, (RED, L4, TEAL, L4)[i % 4])
            s.bit(q * 8.02, y, 2.6, .12, .5, 1.0, BONE)
            s.bit(q * 8.02, y, 3.6, .12, .7, .45, GOLD)
            if rnd.random() < .7:
                s.bit(q * 8.1, y + 1.3, 5.6, .24, rnd.uniform(.8, 1.8), 1.1, MOSS)
            s.bit(q * 12.62, y, 1.2, .14, 1.9, 3.8, L3 if i % 2 else L4)
        ring = tube([(q * 7.1 + math.cos(a) * 0, math.cos(a) * .92, 5 + math.sin(a) * .92) for a in [i / 14 * TAU for i in range(14)]], .27, mat(GOLD), close=True)
        s.round.append(thin(ring, 320))
        s.block(q * 7.8, 0, 4.75, 1.3, .5, .5, L3, 0)
        for y in (-1, 1):
            s.block(q * 10.4, y * 19.6, 0, 3, 1.4, 4.4, L3, .05)
            s.block(q * 10.4, y * 20.8, 0, 3, 1.2, 2.2, L2, .05)
    s.block(10.6, 2, 7, 3.8, 9, 3.4, L1, .06)
    s.block(10.6, 2, 10.4, 4.3, 9.5, .5, RED, 0)
    s.block(10.6, 2, 10.9, 4, 9.2, .7, L2, .05)
    for y in (-1.2, 5.2):
        s.block(8.64, y, 7, .14, 1.4, 2.6, NIGHT, 0)
    s.neon(8.6, 2, 7.1, .1, 1.5, 2.4, LIT)
    s.block(0, 25.5, 0, 14, 5, 1.4, L2, .06)
    s.block(0, 26.3, 1.4, 11, 3.2, 3.6, L1, .06)
    s.block(0, 26.3, 5, 11.5, 3.7, .6, RED, 0)
    s.block(0, 26.3, 5.6, 10, 3, 1.2, L2, .06)
    for x in (-3.4, 0, 3.4):
        s.block(x, 24.64, 1.4, 1.7, .14, 2.6, NIGHT, 0)
        s.neon(x, 24.56, 1.5, 1.2, .08, 2.2, LIT)
    s.steps(0, 22, 0, 6, 4, .35, .3, L1)
    return s.done()


def caracol():
    """The observatory. They saw you coming, and wrote down the date."""
    s, rnd = Lot(), random.Random(12)
    slab(s, 0, 0, 0, 21, 19, 20, 18, 2.6, L2)
    s.block(0, 0, 2.6, 20.2, 18.2, .3, L1, 0)
    s.spin(0, 0, 2.9, [(7.4, 0), (7.1, 1.6), (7.3, 1.7), (7.3, 2), (0, 2)], L3, 28)
    s.spin(0, 0, 4.9, [(5.3, 0), (5.3, 4.2), (5.8, 4.4), (5.8, 5), (5.2, 5.2), (5.2, 6), (0, 6)], L1, 28)
    s.spin(0, 0, 9.4, [(5.86, 0), (5.86, .4)], RED, 28)
    s.spin(0, 0, 10.9, [(4.2, 0), (4.1, 1.4), (3.3, 2.7), (1.8, 3.5), (0, 3.8)], L2, 22)
    s.spin(0, 0, 11.3, [(4.24, 0), (4.22, .3)], TEAL, 22)
    s.block(0, -3.3, 11.2, 1.5, 2.4, 2.6, NIGHT, 0)
    s.round.append(thin(tube([(0, -1.6, 12.4), (0, -5.4, 14.2)], [.62, .5], mat(GOLD)), 90))
    s.round.append(thin(tube([(0, -5.2, 14.1), (0, -6.3, 14.6)], [.7, .74], mat(RED)), 60))
    s.round.append(ball((0, -6.32, 14.62), (.6, .2, .6), mat('#9fe0f0'), (-.44, 0, 0), seg=12))
    for i in range(16):
        a = i / 16 * TAU
        x, y = math.sin(a), -math.cos(a)
        s.bit(x * 7.24, y * 7.24, 3.2, 1.7, .2, .9, (RED, L4, TEAL, L4)[i % 4], a)
        if i % 4 == 0:
            s.block(x * 5.3, y * 5.3, 4.9, 1.6, .4, 3, NIGHT, 0, a)
            s.neon(x * 5.46, y * 5.46, 5, 1.1, .2, 2.5, LIT, a)
            s.block(x * 5.5, y * 5.5, 8, 2.3, .4, .5, GOLD, 0, a)
        elif rnd.random() < .7:
            s.bit(x * 5.36, y * 5.36, rnd.uniform(5, 7.4), 1.2, .3, rnd.uniform(.8, 1.7), MOSS, a)
    stairs(s, 0, 6, 12.4, 9.2, 2.9, 5)
    for q in (-1, 1):
        serpent(s, 0, q * 3.5, -12.8, 0, .6)
    return s.done()


def skull(s, x, y, z, k=1.0, a=0, c=BONE):
    f = lambda p: (x + spun(a, p[0] * k, p[1] * k)[0], y + spun(a, p[0] * k, p[1] * k)[1], z + p[2] * k)
    s.round.append(ball(f((0, 0, .72)), (.52 * k, .5 * k, .46 * k), mat(c), seg=9))
    s.block(*f((0, -.2, .1)), .62 * k, .5 * k, .36 * k, c, .06, a)
    for q in (-1, 1):
        s.round.append(ball(f((q * .2, -.42, .7)), (.15 * k, .13 * k, .17 * k), mat(NIGHT), (0, 0, a), seg=7))
        s.bit(*f((q * .09, -.46, .14)), .05 * k, .04, .26 * k, NIGHT, a)
    s.bit(*f((0, -.49, .44)), .1 * k, .05, .14 * k, NIGHT, a)


def skulls():
    """The skull platform. Everyone on it is smiling, which is more than you can say for the tourists."""
    s = Lot()
    slab(s, 0, 0, 0, 17, 7, 16.6, 6.6, .7, L3)
    s.block(0, 0, .7, 15.6, 5.8, 2.7, L2, .05)
    s.block(0, 0, 3.4, 16.4, 6.6, .4, L1, 0)
    for i in range(10):
        for j in range(2):
            skull(s, (i - 4.5) * 1.5, -3.04, .85 + j * 1.24, 1.02)
    for q in (-1, 1):
        for i in range(3):
            skull(s, q * 7.95, (i - 1) * 1.7, 1.45, 1.1, q * math.pi / 2)
    for i in range(3):
        skull(s, (i - 1) * 4, 0, 3.8, 1.9 if i == 1 else 1.4, 0, (BONE, GOLD, BONE)[i])
    return s.done()


def calendar():
    """The end of the world, by date. Currently running late."""
    s, R = Lot(), 4.2
    s.block(0, .3, 0, 7.4, 2.8, 1, L3, .08)
    s.block(0, .5, 1, 5, 1.6, .5, L2, .06)
    z0 = 5.4
    for r0, y, c in ((R, .0, L1), (3.5, -.1, L3), (3.2, -.16, L1), (2.4, -.22, TEAL), (2.1, -.28, L1), (1.25, -.36, GOLD)):
        o = lathe([(0, .3), (r0, .3), (r0, -.3), (0, -.3)], mat(c), sub=0, seg=32)
        o.data.transform(Matrix.Translation((0, y + .3, z0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        s.flat.append(o)
    for n, r, y, w, h, cs in ((20, 2.8, -.47, .55, .3, (RED, NIGHT, TEAL, NIGHT)), (24, 3.84, -.32, .42, .3, (RED, GOLD, TEAL)), (8, 1.66, -.6, .4, .62, (RED, GOLD))):
        for i in range(n):
            a = i / n * TAU
            o = box((0, 0, 0), (w, .16, h), mat(cs[i % len(cs)]), bevel=0)
            o.data.transform(Matrix.Translation((math.sin(a) * r, y, z0 + math.cos(a) * r)) @ Matrix.Rotation(a, 4, 'Y'))
            s.flat.append(o)
    for q in (-1, 1):
        s.round.append(ball((q * .44, -.66, z0 + .24), (.3, .16, .3), mat(BONE), seg=12))
        s.round.append(ball((q * .44 + .05, -.8, z0 + .2), (.13, .08, .15), mat(NIGHT), seg=8))
        s.round.append(thin(tube([(q * .16, -.72, z0 + .5), (q * .5, -.72, z0 + .66), (q * .82, -.68, z0 + .48)], .08, mat(RED)), 30))
    s.round.append(ball((0, -.72, z0 - .04), (.17, .24, .3), mat(L3), seg=9))
    s.round.append(ball((0, -.68, z0 - .62), (.46, .12, .24), mat(NIGHT), seg=10))
    s.round.append(ball((0, -.78, z0 - .76), (.2, .14, .3), mat('#e0604a'), seg=9))
    return s.done()


def stela():
    """A king, eight feet of paperwork above his head."""
    s, rnd = Lot(), random.Random(21)
    s.block(0, 0, 0, 2.6, 1.8, .5, L3, .06)
    s.block(0, 0, .5, 1.9, .9, 5, L2, .16)
    for j in range(3):
        for i in range(3):
            s.bit((i - 1) * .52, -.48, 3.9 + j * .5, .4, .1, .38, rnd.choice((RED, L4, TEAL, L4, GOLD)))
    s.block(0, -.4, .8, 1.1, .3, 1.5, RED, .05)
    s.round.append(ball((0, -.5, 2.75), (.42, .3, .5), mat(L1), seg=12))
    s.block(0, -.45, 3.1, 1.3, .36, .34, JADE, .05)
    for i in range(5):
        t = (i - 2) * .4
        s.round.append(ball((math.sin(t) * .62, -.42, 3.2 + math.cos(t) * .4), (.12, .08, .34), mat((GOLD, TEAL, RED)[i % 3]), (0, t, 0), seg=7))
    for q in (-1, 1):
        s.round.append(ball((q * .16, -.78, 2.82), (.09, .05, .08), mat(NIGHT), seg=7))
        s.round.append(ball((q * .44, -.5, 2.6), .14, mat(JADE), seg=8))
    s.round.append(ball((0, -.8, 2.64), (.08, .12, .15), mat(L2), seg=7))
    s.bit(.6, -.42, 5, .7, .3, .56, MOSS)
    return s.done()


def casa(kind):
    """Somebody found the paint shop's bin of leftovers and never looked back."""
    s, rnd = Lot(), random.Random(kind + 40)
    wall, trim, door = (('#f0b43c', '#fff4de', '#2f7d84'), ('#e8748c', '#fff4de', '#3f5f9a'), ('#4fa8b8', '#fff4de', '#c8502f'))[kind]
    w, d, h = ((9.6, 7, 4.4), (8.6, 7, 6.6), (9.6, 7, 4.4))[kind]
    s.block(0, 0, 0, w + .3, d + .3, .7, ('#c8762c', '#b84a68', '#2f7484')[kind], 0)
    s.block(0, 0, .3, w, d, h - .3, wall, .04)
    s.block(0, 0, h, w + .5, d + .5, .3, trim, 0)
    s.block(0, 0, h + .3, w + .1, d + .1, .7, wall, 0)
    s.block(0, 0, h + 1, w + .3, d + .3, .16, trim, 0)
    y = -d / 2
    if kind == 0:  # a curly front with a bell nobody has the rope for
        for i, (q, t) in enumerate(((5, .7), (3.6, .7), (2, .8))):
            s.block(0, y + .4, h + 1.1 + i * .7, q, .7, t, wall if i < 2 else trim, .05)
        s.block(0, y - .02, h + 1.5, 1, .1, 1, NIGHT, .05)
        s.spin(0, y - .1, h + 1.6, [(.34, 0), (.26, .16), (.2, .5), (0, .62)], GOLD, 10)
    if kind == 1:  # upstairs, with a balcony and an opinion
        s.block(0, y - .8, 3.4, 6.4, 1.7, .22, trim, 0)
        s.rail(-3.1, 3.1, y - 1.55, 3.62, gap=.5, h=.9, c='#3a3a42')
        for q in (-1, 1):
            s.rail(y - 1.5, y, q * 3.1, 3.62, True, gap=.5, h=.9, c='#3a3a42')
            s.block(q * 2, y - .06, 3.62, 1.2, .16, 2.3, door, 0)
            s.window(q * 2, y - .14, 4, .7, 1.6, 0, lit=q > 0, frame=trim)
        for i in range(7):
            s.round.append(ball((-2.7 + i * .9, y - 1.6, 4.62), (.42, .3, .32), mat(('#d8408c', FERN)[i % 2]), seg=7))
    if kind == 2:  # a tiled porch on posts
        for i in range(5):
            ramp(s, 0, (i - 2) * 1.95, 1.9, y - 2.3, 2.75, y, 3.75, .16, ('#c8603c', '#b8502f')[i % 2])
        for q in (-1, -.34, .34, 1):
            s.block(q * 4.6, y - 2.1, 0, .3, .3, 2.7, '#8a5a3c', 0)
        s.block(0, y - 2.1, 2.5, 9.8, .3, .3, '#8a5a3c', 0)
        s.block(0, y - 1.2, 0, 9.8, 2.6, .16, '#c98a5c', 0)
    dx = (0, 0, -1.4)[kind]
    s.block(dx, y - .08, 0, 2.1, .3, 3.05, trim, .04)
    s.block(dx, y - .2, 0, 1.5, .12, 2.7, door, 0)
    s.bit(dx, y - .28, .3, .06, .04, 2.2, trim)
    s.round.append(ball((dx + .5, y - .3, 1.3), .09, mat(GOLD), seg=8))
    for x in ((-3.2, 3.2), (-3, 3), (1.6, 3.7))[kind]:
        s.block(x, y - .06, .95, 1.6, .2, 2.05, trim, .03)
        s.window(x, y - .14, 1.2, 1, 1.5, 0, lit=rnd.random() < .75, frame=trim)
        for i in range(4):
            s.bit(x - .39 + i * .26, y - .34, 1.05, .05, .05, 1.8, '#3a3a42')
        s.bit(x, y - .34, 1.95, 1.1, .05, .06, '#3a3a42')
        s.bit(x, y - .4, .8, 1.4, .4, .3, '#b8623c')
        s.bit(x, y - .4, 1.1, 1.2, .36, .22, ('#d8408c', '#f0b43c', '#e0503c')[kind])
    for a, x, yy in ((math.pi / 2, w / 2, 0), (-math.pi / 2, -w / 2, 0), (math.pi, 2.4, d / 2), (math.pi, -2.4, d / 2)):
        s.block(x, yy, 1.05, 1.5, .2, 1.8, trim, .03, a)
        s.window(x + math.sin(a) * .1, yy - math.cos(a) * .1, 1.3, .95, 1.3, a, lit=rnd.random() < .5, frame=trim)
    s.spin(w * .3, 1.6, h + .3, [(.8, 0), (.85, .1), (.85, 1.3), (.75, 1.6), (.24, 1.75), (.24, 1.95), (0, 1.95)], '#23262b', 12)
    return s.done()


def iglesia():
    """The yellow church. Two bells, one of them flat."""
    s, Y, W = Lot(), '#f0b43c', '#fff4de'
    s.block(0, 0, 0, 13, 20, .5, L2, .05)
    s.block(0, 1, .5, 9.6, 17, 7.6, Y, .05)
    s.block(0, 1, 8.1, 10.1, 17.4, .4, W, 0)
    s.sheet([(math.cos(a) * 4.7, 8.5 + math.sin(a) * 2.2) for a in [i / 10 * math.pi for i in range(11)]], -6.6, 9.2, '#d9973c')
    y = -7.6
    s.block(0, y, .5, 6.4, 1.2, 9, Y, .05)
    for i, (w, h) in enumerate(((6.8, .4), (5, 1.1), (3.4, 1), (1.8, .9))):
        s.block(0, y, 9.5 + (0, .4, 1.5, 2.5)[i], w, 1.2, h, W if i in (0, 3) else Y, .05)
    s.block(0, y, 13.4, .22, .22, 1.8, W, 0)
    s.block(0, y, 14.3, 1, .22, .22, W, 0)
    s.block(0, y - .62, .5, 3.4, .2, 4.6, W, .04)
    s.block(0, y - .74, .5, 2.5, .14, 3.9, '#7a4a2c', 0)
    s.round.append(ball((0, y - .7, 4.4), (1.25, .16, 1), mat('#7a4a2c'), seg=14))
    s.bit(0, y - .84, .6, .08, .05, 4.2, '#3a2a20')
    s.round.append(ball((0, y - .56, 7.3), (1.05, .2, 1.05), mat(W), seg=18))
    s.round.append(ball((0, y - .66, 7.3), (.8, .2, .8), mat(LIT, glow=1.1), seg=14))
    for q in (-1, 1):
        x = q * 4.9
        s.block(x, y + .2, .5, 3.4, 3.4, 9.6, Y, .05)
        for z in (3.6, 6.9, 10.1):
            s.block(x, y + .2, z, 3.8, 3.8, .3, W, 0)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            s.block(x + a * 1.25, y + .2 + b * 1.25, 10.4, .7, .7, 2.6, Y, .04)
        s.block(x, y + .2, 13, 3.6, 3.6, .35, W, 0)
        s.spin(x, y + .2, 13.35, [(1.6, 0), (1.5, .7), (1, 1.4), (.3, 1.8), (.24, 2.1), (0, 2.5)], '#d9973c', 14)
        s.spin(x, y + .2, 10.9, [(.8, 0), (.62, .3), (.5, 1.1), (.2, 1.4), (0, 1.5)], '#b8863c', 14)
        for z in (1.6, 4.6, 7.6):
            s.window(x, y - 1.54, z, .8, 1.5, 0, lit=z > 4, arch=True, frame=W)
        for i in range(4):
            yy = -3.4 + i * 3.6
            s.window(q * 4.84, yy, 3, 1, 2.6, q * math.pi / 2, lit=i % 2 == 0, arch=True, frame=W)
            s.block(q * 5.1, yy + 1.8, .5, .8, .9, 6, Y, .04)
    s.steps(0, -11.6, 0, 6, 3, .17, .5, L1)
    return s.done()


def palapa():
    """Round ends, palm thatch, a hammock. Nobody has ever improved on it."""
    s, rnd = Lot(), random.Random(2)
    n = 26
    for i in range(n):
        a = i / n * TAU
        x, y = math.copysign(abs(math.cos(a)) ** .7, math.cos(a)) * 3.7, math.copysign(abs(math.sin(a)) ** .7, math.sin(a)) * 2.3
        if y < 0 and abs(x) < .9:
            continue
        s.log((x, y, 0), (x, y, 2.6), .3, ('#f0e6cc', '#e6dabc')[i % 2])
    s.block(0, 0, 0, 7.6, 4.8, .12, '#c9a878', 0)
    s.block(0, .3, .1, 1.7, 3.6, 2.4, NIGHT, 0)
    s.neon(0, -1.7, .2, 1.4, .1, 2.0, LIT)
    for z, w, d, h, c in ((2.2, 1, 1, 1.5, '#a8844c'), (3.2, .74, .62, 1.3, '#b8945a'), (4.1, .5, .3, 1.2, '#a8844c')):  # three shaggy layers of thatch
        me, k, vs = bpy.data.meshes.new('thatch'), 30, []
        for ring, (f, zz) in enumerate(((1, z), (.97, z + .22), (.56, z + h))):
            for i in range(k):
                a = i / k * TAU
                j = (.94 + .1 * (i % 2)) if ring == 0 else 1
                top = (.62 if ring == 2 else 1)
                vs.append((math.cos(a) * 4.9 * w * f * j, math.sin(a) * 3.5 * d * f * j * top, zz - (.24 * (i % 2) if ring == 0 else 0)))
        me.from_pydata(vs, [], [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for r in (0, 1) for i in range(k)] + [tuple(range(2 * k, 3 * k))])
        s.flat.append(_solid(me, c))
    s.log((-1.5, 0, 5.2), (1.5, 0, 5.2), .3, '#8f6f3c')
    for q in (-1, 1):
        s.log((q * 1.2, -.5, 4.9), (q * 1.9, .5, 5.7), .08, '#7a5138')
    return s.done()


ALL = dict(castillo=castillo, steep=steep, warriors=warriors, pillar=pillar, ballcourt=ballcourt, caracol=caracol, skulls=skulls, calendar=calendar, stela=stela, casa0=lambda: casa(0), casa1=lambda: casa(1), casa2=lambda: casa(2), iglesia=iglesia, palapa=palapa)
