"""England: London on one side of the road, the countryside and Stonehenge on the other. Same kit and rules as roma.py."""
import random
from kit import *
from landmarks import CREAM, LIT, SHADE, low
from roswell import Lot, _solid
from roma import Soup, bay, tiled, robe, TAU

GOLD, GOLD2, LEAD, SLATE, BRICK, STOCK = '#d9b26a', '#c49a52', '#6d8088', '#4f6070', '#a4503c', '#c9a66a'
PORT, PORT2, THATCH, BEAM, WHITE = '#e4ddcc', '#d2c9b4', '#c9a052', '#3e2c22', '#f4eedd'


def pinnacle(s, x, y, z, h=1.6, r=.22, c=GOLD):
    s.flat.append(lathe([(r, 0), (r, h * .4), (r * 1.35, h * .42), (r * 1.1, h * .5), (0, h)], mat(c), (x, y, z), (0, 0, math.pi / 4), sub=0, seg=4))


def wall_of_windows(s, w, off, turn, z0, floors, step, ww, wh, frame=CREAM, cx=0, cy=0, lit=.5, seed=1, arch=False, skip=()):
    """Rows of windows on one side of a box whose middle is (cx, cy)."""
    rnd = random.Random(seed)
    n = max(1, int(w / step))
    for f in range(floors):
        for i in range(n):
            if (i, f) in skip:
                continue
            a = (i - (n - 1) / 2) * w / n
            s.window(cx + a * math.cos(turn) + off * math.sin(turn), cy + a * math.sin(turn) - off * math.cos(turn), z0 + f * (wh + .9), ww, wh, turn, lit=rnd.random() < lit, arch=arch, frame=frame)


def parliament():
    """Long, golden and spiky. The clock tower is a separate piece."""
    s = Lot()
    s.block(0, 0, 0, 40, 9, .6, GOLD2, .05)
    s.block(0, 0, .6, 39, 8, 5.4, GOLD)
    s.block(0, 0, 3.1, 39.3, 8.3, .2, CREAM, 0)
    s.block(0, 0, 6.0, 39.6, 8.6, .35, CREAM, .04)
    tiled(s, 0, 0, 6.35, 38, 7, 1.5, c=LEAD, over=.1)
    for f in (-1, 1):
        for i in range(17):
            x = (i - 8) * 2.35
            s.block(x, f * 4.05, .6, .42, .42, 5.6, GOLD2, .02)
            pinnacle(s, x, f * 4.1, 6.3)
            if i < 16:
                for z in (1.0, 3.7):
                    s.window(x + 1.17, f * 4.02, z, 1.25, 1.75, 0 if f < 0 else math.pi, lit=(i * 5 + int(z) * 3 + f) % 7 < 3, frame='#ead0a0', arch=z > 2)
    for q in (-1, 1):
        wall_of_windows(s, 8, 19.52, q * math.pi / 2, 1.0, 2, 2.4, 1.2, 1.7, frame='#ead0a0', seed=q + 4)
    # the middle: a lantern spire over the lobby
    s.spin(0, 0, 6.2, [(2.7, 0), (2.7, 1.5), (3.0, 1.6), (2.6, 1.9), (1.2, 3.2), (.3, 3.5)], GOLD, 8)
    for i in range(8):
        a = (i + .5) / 8 * TAU
        pinnacle(s, math.sin(a) * 2.75, -math.cos(a) * 2.75, 7.7, 1.2, .15)
    # square tower at the far end
    s.block(-17, 0, 0, 6.6, 6.6, 9.2, GOLD)
    s.block(-17, 0, 9.2, 7, 7, .3, CREAM, .03)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.spin(-17 + a * 3.2, b * 3.2, 0, [(.62, 0), (.62, 9.6), (.75, 9.7), (.5, 10.0)], GOLD2, 8)
    for t in range(4):
        a = t * math.pi / 2
        for z in (4.4, 7.0):
            for k in (-1.2, 1.2):
                if t in (0, 1, 2, 3):
                    s.window(-17 + math.sin(a) * 3.32 + math.cos(a) * k, -math.cos(a) * 3.32 + math.sin(a) * k, z, 1.0, 1.6, a, lit=(t + z + k) % 3 < 1.2, frame='#ead0a0', arch=True)
    s.neon(0, -4.12, .6, 1.9, .12, 2.6, LIT)
    s.block(0, -4.7, 0, 4, 1.6, .3, SHADE, .03)
    s.gable(0, -4.4, 3.4, 3.6, 1.6, .5, CREAM)
    return s.done()


def big_ben():
    s = Lot()
    s.block(0, 0, 0, 5, 5, .8, GOLD2, .05)
    s.block(0, 0, .8, 4.2, 4.2, 14.4, GOLD)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.block(a * 2.0, b * 2.0, .8, .62, .62, 15, GOLD2, .03)
    for z in (4.2, 7.8, 11.4, 15.0):
        s.block(0, 0, z, 4.7, 4.7, .22, CREAM, 0)
    for t in range(4):
        a = t * math.pi / 2
        for f, z in enumerate((1.6, 4.8, 8.4, 12.0)):
            for k in (-.95, 0, .95):
                s.window(math.sin(a) * 2.12 + math.cos(a) * k, -math.cos(a) * 2.12 + math.sin(a) * k, z, .5, 2.1, a, lit=(t + f + int(k)) % 4 == 0, frame='#ead0a0')
    s.block(0, 0, 15.2, 5.2, 5.2, 4.4, GOLD)
    s.block(0, 0, 19.6, 5.7, 5.7, .4, CREAM, .04)
    for t in range(4):  # four faces, all telling ten past abduction
        m = Matrix.Rotation(t * math.pi / 2, 4, 'Z')
        ring = lathe([(2.06, 0), (2.06, .2), (1.8, .24), (1.8, .1)], mat('#c9a23a', rough=.4), (0, 0, 0), sub=0, seg=28)
        disc = lathe([(1.82, .16), (0, .16)], mat('#fff3cf', glow=1.1), (0, 0, 0), sub=0, seg=28)
        for o in (ring, disc):
            o.data.transform(m @ Matrix.Translation((0, -2.58, 17.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
            s.round.append(o)
        for ang, L, w in ((1.05, 1.0, .2), (2.62, 1.5, .13)):
            o = box((0, L / 2 - .15, 0), (w, L, .07), mat('#23292d'), bevel=0)
            o.data.transform(m @ Matrix.Translation((0, -2.79, 17.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(-ang, 4, 'Z'))
            s.flat.append(o)
        for i in range(12):
            o = box((0, 1.6, 0), (.1, .24, .05), mat('#23292d'), bevel=0)
            o.data.transform(m @ Matrix.Translation((0, -2.77, 17.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(i / 12 * TAU, 4, 'Z'))
            s.flat.append(o)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pinnacle(s, a * 2.6, b * 2.6, 19.9, 2.0, .3, GOLD2)
    q = math.pi / 4
    s.flat.append(lathe([(3.7, 0), (2.5, 2.3), (2.5, 2.5)], mat(SLATE), (0, 0, 20.0), (0, 0, q), sub=0, seg=4))
    s.block(0, 0, 22.4, 3.3, 3.3, 1.3, GOLD)
    for t in range(4):
        a = t * math.pi / 2
        s.neon(math.sin(a) * 1.66, -math.cos(a) * 1.66, 22.6, 2.3 if t % 2 == 0 else .06, .06 if t % 2 == 0 else 2.3, .9, '#ffcf7d')
    s.flat.append(lathe([(2.7, 0), (1.1, 2.4), (0, 5.4)], mat(SLATE), (0, 0, 23.7), (0, 0, q), sub=0, seg=4))
    s.round.append(ball((0, 0, 29.1), .24, mat('#e8c24a'), seg=8))
    return s.done()


def bridge_tower():
    """One of the two towers of the bridge; the road goes through its middle."""
    s, q = Lot(), Soup()
    S, S2 = '#d2c6ac', '#b8ab90'
    for x in (-6.4, 6.4):
        s.block(x, 0, 0, 3.6, 7, 1.6, S2, .08)
        s.block(x, 0, 1.6, 2.8, 5, 5.6, S)
    for f in (-1, 1):  # the arch over the road
        p = ((-5.2, f * -2.3), (5.2, f * -2.3))
        bay(q, *(p if f > 0 else p[::-1]), 0, 9.4, 4.6 if f > 0 else .01, S, back=None, open_=.99, spring=.3, trim=None)
    q.out(s)
    s.block(0, 0, 9.4, 15.8, 5.2, 7.2, S)
    for z in (9.3, 13.0, 16.5):
        s.block(0, 0, z, 16.2, 5.6, .3, CREAM, .03)
    for x in (-6.4, 6.4):
        s.block(x, 0, 7.2, 2.8, 5, 2.2, S)
    for f in (0, math.pi):
        for i in range(5):
            for z in (10.0, 13.7):
                s.window((i - 2) * 2.5, -2.62 if f == 0 else 2.62, z, 1.1, 2, f, lit=(i + int(z) + (f > 0)) % 2 == 0, arch=True, frame=CREAM)
        for x in (-6.4, 6.4):
            for z in (3.0, 5.6):
                s.window(x, -2.52 if f == 0 else 2.52, z, .8, 1.4, f, lit=z > 4, frame=CREAM)
    for x in (-1, 1):
        for z in (10.0, 13.7):
            for k in (-1.1, 1.1):
                s.window(x * 7.92, k, z, 1, 2, x * math.pi / 2, lit=(z + k) % 2 < 1, arch=True, frame=CREAM)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.spin(a * 7.6, b * 2.4, 0, [(.95, 0), (.95, 17.4), (1.15, 17.6), (1.15, 18.1)], S2, 8)
        s.spin(a * 7.6, b * 2.4, 18.1, [(1.1, 0), (0, 3.2)], SLATE, 8)
        s.round.append(ball((a * 7.6, b * 2.4, 21.4), .2, mat('#e8c24a'), seg=8))
    tiled(s, 0, 0, 16.8, 13.2, 4.2, 4.0, c=SLATE, over=.2)
    return s.done()


ROCK = ('#a3a7a1', '#8f9591', '#7f8683', '#b1b3aa', '#969a8f', '#878d84')
MOSS, IVY = '#76805f', ('#476b3c', '#557a45', '#3b5c36')


def masonry(s, p0, p1, top, rnd, t=1.2, z0=0, course=.82, holes=(), long=1.6):
    """A wall laid stone by stone from p0 to p1. top(u) is how much of it is left standing; holes are (u, half width, sill, head)."""
    a, b = V(p0), V(p1)
    L, turn = (b - a).length, math.atan2(b.y - a.y, b.x - a.x)
    n = max(1, round(L / long))
    for k in range(40):
        z = z0 + k * course
        drawn = False
        for i in range(n + k % 2):
            u0, u1 = max(0, (i - (k % 2) / 2) / n), min(1, (i + 1 - (k % 2) / 2) / n)
            u = (u0 + u1) / 2
            if z + course * .6 > top(u) or any(abs(u - h) * L < w and lo < z + course / 2 < hi for h, w, lo, hi in holes):
                continue
            drawn = True
            c = a.lerp(b, u)
            s.bit(c.x, c.y, z, (u1 - u0) * L - .03, t + rnd.uniform(-.09, .09), course - .02, MOSS if z + course * 1.7 > top(u) and rnd.random() < .28 else rnd.choice(ROCK), turn)
        if not drawn and k > 3:
            break


def turret(s, x, y, r, top, rnd, z0=0, n=11, course=.9, t=.75, holes=()):
    """A round tower, also stone by stone. top(angle) lets the weather in."""
    for k in range(40):
        z, drawn = z0 + k * course, False
        for i in range(n):
            a = (i + (k % 2) / 2) / n * TAU
            if z + course * .6 > top(a) or any(abs((a - h + math.pi) % TAU - math.pi) < w and lo < z + course / 2 < hi for h, w, lo, hi in holes):
                continue
            drawn = True
            s.bit(x + math.sin(a) * r, y - math.cos(a) * r, z, TAU * (r + t / 2) / n * .985, t + rnd.uniform(-.06, .06), course - .02, MOSS if z + course * 1.7 > top(a) and rnd.random() < .28 else rnd.choice(ROCK), a)
        if not drawn and k > 3:
            break


def ivy(s, x, y, z, w, h, turn, rnd, n=16):
    """Ivy hanging on a wall that faces the way turn points."""
    o = [ball((x + math.cos(turn) * q * w + math.sin(turn) * .1, y + math.sin(turn) * q * w - math.cos(turn) * .1, z + h * k), (rnd.uniform(.35, .62), rnd.uniform(.35, .62), rnd.uniform(.3, .55)), seg=8) for q, k in ((rnd.uniform(-.5, .5) * (1 - .5 * k), k) for k in (rnd.random() for _ in range(n)))]
    s.round.append(low(blob(o, mat(rnd.choice(IVY)), .16, 1), 260))


def rubble(s, x, y, spread, n, rnd):
    for _ in range(n):
        a, q = rnd.uniform(0, TAU), rnd.uniform(.2, 1) * spread
        s.bit(x + math.cos(a) * q, y + math.sin(a) * q, -.1, rnd.uniform(.5, 1.3), rnd.uniform(.5, 1), rnd.uniform(.3, .75), rnd.choice(ROCK), rnd.uniform(0, 3))


def castle():
    """The Tower: an old grey keep with a round tower at each corner, inside a wall, watched by ravens."""
    s, W, W2 = Lot(), '#a4a8a3', '#858c89'
    rnd = random.Random(12)
    s.block(0, 0, 0, 12.4, 11, .7, W2)
    s.block(0, 0, .7, 11.4, 10, 6.6, W)
    for t, w, off in ((0, 11.4, 5.0), (math.pi / 2, 10, 5.7), (math.pi, 11.4, 5.0), (-math.pi / 2, 10, 5.7)):  # odd stones standing proud of the wall
        for _ in range(34):
            a = rnd.uniform(-.5, .5) * (w - 4.4)
            s.bit(math.sin(t) * off + math.cos(t) * a, -math.cos(t) * off + math.sin(t) * a, rnd.randrange(9) * .72 + .8, rnd.uniform(.6, 1.2), .1, .5, rnd.choice(ROCK), t)
        wall_of_windows(s, w - 2.6, off + .02, t, 1.5, 2, 2.3, .8, 1.6, frame='#b9bcb3', seed=int(t * 9) + 3, arch=True)
    for i in range(12):
        for f in (-1, 1):
            if i % 2 == 0:
                s.bit((i - 5.5) * .98, f * 4.8, 7.3, .7, .5, .7, rnd.choice(ROCK))
                s.bit(f * 5.5, (i - 5.5) * .85, 7.3, .5, .6, .7, rnd.choice(ROCK))
    s.block(0, 0, 7.2, 10.6, 9.2, .12, LEAD, 0)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x, y, h = a * 5.6, b * 4.9, 10.4 if (a, b) == (-1, 1) else 8.8
        s.spin(x, y, 0, [(1.85, 0), (1.62, .7), (1.6, h - .9), (1.92, h - .4), (1.92, h), (1.5, h), (1.5, h - .3), (0, h - .3)], W, 12)
        for i in range(9):
            s.bit(x + math.sin(i / 9 * TAU) * 1.72, y - math.cos(i / 9 * TAU) * 1.72, h, .62, .42, .6, rnd.choice(ROCK), i / 9 * TAU)
        for _ in range(16):
            q = rnd.uniform(0, TAU)
            s.bit(x + math.sin(q) * 1.6, y - math.cos(q) * 1.6, rnd.uniform(.9, h - 1.8), .7, .12, .45, rnd.choice(ROCK), q)
        for z in (3.4, 6.2):
            s.bit(x + a * .72 * 1.62, y + b * .72 * 1.62 * (1 if b > 0 else 1), z, .2, .3, 1.1, '#1d2529', math.atan2(a, -b))
    # the outer wall, a gatehouse in the front
    for p, q in (((-14.5, -11.5), (-3.2, -11.5)), ((3.2, -11.5), (14.5, -11.5)), ((-14.5, 11.5), (14.5, 11.5)), ((-14.5, -11.5), (-14.5, 11.5)), ((14.5, -11.5), (14.5, 11.5))):
        L = (V(q) - V(p)).length
        masonry(s, p, q, lambda u: 3.1 + .8 * (int(u * L / .95) % 2), rnd, 1.1, 0, .78, long=1.9)
    for x, y in ((-14.5, -11.5), (14.5, -11.5), (14.5, 11.5), (-14.5, 11.5), (-3.2, -11.5), (3.2, -11.5)):
        s.spin(x, y, 0, [(1.9, 0), (1.75, .4), (1.75, 4), (2.0, 4.1), (2.0, 4.8), (1.6, 4.8), (1.6, 4.4), (0, 4.4)], W2, 12)
        for i in range(8):
            s.bit(x + math.cos(i / 8 * TAU) * 1.8, y + math.sin(i / 8 * TAU) * 1.8, 4.8, .5, .5, .5, rnd.choice(ROCK), i / 8 * TAU)
        for _ in range(9):
            q = rnd.uniform(0, TAU)
            s.bit(x + math.sin(q) * 1.76, y - math.cos(q) * 1.76, rnd.uniform(.5, 3.4), .7, .12, .45, rnd.choice(ROCK), q)
    s.block(0, -11.5, 2.9, 5, 1.4, 1.5, W2)
    s.block(0, -8, 0, 4.4, 5.6, .1, '#9a9a8e', 0)
    ivy(s, 9, -12, .2, 3.4, 3, 0, rnd)
    ivy(s, -10, -12, .2, 2.2, 2.4, 0, rnd, 11)
    ivy(s, 15.1, 3, .2, 4, 2.8, math.pi / 2, rnd)
    ivy(s, 5.75, 1.6, .4, 3, 5.4, math.pi / 2, rnd, 20)
    for x, y, z in ((-4, -7.6, 0), (5, -8.4, 0), (8.4, -11.5, 3.95), (0, -11.5, 4.4)):
        s.round.append(ball((x, y, z + .35), (.18, .34, .2), mat('#1b2026'), seg=8))
        s.round.append(ball((x, y - .3, z + .55), .14, mat('#1b2026'), seg=7))
    return s.done()


def ruin():
    """A castle that lost an argument with a cannon about four hundred years ago."""
    s, rnd = Lot(), random.Random(31)
    jag = lambda u, k: math.sin(u * 17 + k) * .7 + math.sin(u * 41 + k * 2) * .45
    turret(s, -10, 7, 2.7, lambda a: 10.6 + math.sin(a * 2 + 1) * 1.1 - 4.6 * max(0, math.cos(a - .9)) ** 3, rnd, holes=((.8, .2, 3, 5), (-.6, .2, 5.6, 7.6)))
    turret(s, 10, 7, 2.5, lambda a: 6 + 2.4 * math.sin(a + 2.4) + jag(a, 1) * .6, rnd, holes=((.2, .22, 2.4, 4.4),))
    turret(s, -10, -7, 2.5, lambda a: 3.6 + 2 * math.sin(a - .6) + jag(a, 2) * .5, rnd)
    turret(s, 10, -7, 2.4, lambda a: 2 + 1.1 * math.sin(a + 1), rnd)
    masonry(s, (-7.6, 7), (7.8, 7), lambda u: 6.6 - 3.8 * math.exp(-((u - .62) / .13) ** 2) + jag(u, 0) * .5, rnd, holes=((.2, .8, 2.4, 5), (.42, .8, 2.4, 5), (.86, .75, 2.4, 4.6)))
    masonry(s, (-10, -4.6), (-10, 4.6), lambda u: 2.6 + 3.2 * u + jag(u, 3) * .6, rnd, holes=((.62, .65, 1.6, 3.6),))
    masonry(s, (10, -4.8), (10, 4.8), lambda u: 1.2 + 3.6 * u * u + jag(u, 4) * .4, rnd)
    masonry(s, (-7.6, -7), (-2.6, -7), lambda u: 3.4 + jag(u, 5) * .5, rnd)
    masonry(s, (2.8, -7), (7.6, -7), lambda u: 2.6 - 1.6 * u + jag(u, 6) * .5, rnd)
    for q in (-1, 1):  # the gate still stands, which is more than its door does
        masonry(s, (q * 2.1 - .75, -7), (q * 2.1 + .75, -7), lambda u: 4.4, rnd, 1.7, long=.8)
    for i in range(9):
        a = (i + .5) / 9 * math.pi
        s.round.append(box((-math.cos(a) * 2.1, -7, 4.1 + math.sin(a) * 1.9), (.95, 1.6, .78), mat(rnd.choice(ROCK)), (0, a - math.pi / 2, 0), .05))
    # what is left of the great hall
    masonry(s, (-5, -.6), (-5, 4.4), lambda u: 1.4 + 2 * u, rnd, .9)
    masonry(s, (3.6, .4), (3.6, 4.6), lambda u: .9 + 1.2 * u + jag(u, 8) * .3, rnd, .9)
    for x, y, h in ((-2.6, .4, 2.6), (.2, .4, 1.3), (-2.6, 3.4, 3.4), (.2, 3.4, .8)):
        s.spin(x, y, 0, [(.55, 0), (.55, .3), (.38, .42), (.36, h), (0, h + .12)], ROCK[3], 10)
    for x, y, r, n in ((4.6, -4.4, 2.6, 14), (2.4, 9.2, 2.2, 10), (7.6, -9.6, 1.8, 7), (-6.6, -9.2, 1.5, 6), (11.8, 1.2, 1.4, 6)):
        rubble(s, x, y, r, n, rnd)
    ivy(s, -10.8, 4.2, .1, 2.6, 6.4, .5, rnd, 26)
    ivy(s, -4.6, 6.3, .1, 2.6, 4.8, 0, rnd, 18)
    ivy(s, 8.9, 4.7, .1, 2.2, 3.6, -.4, rnd, 14)
    ivy(s, -6.4, -7.7, .1, 2.2, 2.8, 0, rnd, 12)
    ivy(s, 10.7, 2.6, .1, 3, 2.6, math.pi / 2, rnd, 12)
    return s.done()


def stronghold():
    """The one on the hill, which nobody has managed to knock down."""
    s, rnd = Lot(), random.Random(8)
    for x, y in ((-9, -8), (9, -8), (9, 8), (-9, 8)):
        h = 9 + (y > 0) * 2
        turret(s, x, y, 2.3, lambda a: h + .9 * (int(a / TAU * 11 + .25) % 2), rnd, holes=((0, .16, 4, 6), (1.2, .16, 6, 8)))
        s.spin(x, y, h - .6, [(2, 0), (0, .05)], LEAD, 10)
    for p, q in (((-7, -8), (7, -8)), ((-7, 8), (7, 8)), ((-9, -6), (-9, 6)), ((9, -6), (9, 6))):
        masonry(s, p, q, lambda u: 6 + .9 * (int(u * 9) % 2), rnd, 1.3, long=1.8, holes=((.5, 1.5, -1, 3.4),) if p[1] == q[1] == -8 else ())
    masonry(s, (-3.6, 1), (3.6, 1), lambda u: 11.4 + .9 * (int(u * 6) % 2), rnd, .9, long=1.8)
    masonry(s, (-3.6, 6), (3.6, 6), lambda u: 11.4 + .9 * (int(u * 6) % 2), rnd, .9, long=1.8)
    for q in (-1, 1):
        masonry(s, (q * 3.6, 1.4), (q * 3.6, 5.6), lambda u: 11.4 + .9 * (int(u * 4) % 2), rnd, .9, long=1.8)
    s.block(0, 3.5, 10.6, 6.6, 4.6, .2, LEAD, 0)
    wall_of_windows(s, 6, .48, 0, 5.4, 2, 2.4, .8, 1.5, frame='#b9bcb3', cy=1, lit=.8, seed=5, arch=True)
    s.log((0, 3.5, 11), (0, 3.5, 16), .09, '#4a5358')
    s.bit(1.2, 3.5, 14.5, 2.2, .08, 1.3, '#c8402f')
    s.block(0, -8, 0, 2.8, 1.5, 3.2, '#3e2c22', .02)
    ivy(s, -5, -8.7, .2, 3, 4.6, 0, rnd, 18)
    ivy(s, 9.8, 0, .2, 4, 4, math.pi / 2, rnd, 18)
    return s.done()


def palace():
    s, W = Lot(), PORT
    s.block(0, 0, 0, 34, 10, .9, PORT2)
    s.block(0, 0, .9, 33, 9.2, 6.1, W)
    s.block(0, 0, 3.0, 33.3, 9.5, .18, CREAM, 0)
    s.block(0, 0, 7.0, 34, 10.2, .4, CREAM, .04)
    s.block(0, 0, 7.4, 32, 8, .5, PORT2)
    s.block(0, .3, 7.9, 28, 5.6, .16, LEAD, 0)
    for x, w in ((0, 8.4), (-14, 5), (14, 5)):
        s.block(x, -4.9, 0, w, 1.4, 7, W)
        for i in range(4 if w > 6 else 2):
            s.column(x + (i - (1.5 if w > 6 else .5)) * (w - 1.4) / (3 if w > 6 else 1), -5.75, 3.1, 3.8, .3)
        s.block(x, -5.3, 7.0, w + .6, 1.9, .4, CREAM, .03)
        s.gable(x, -5.2, 7.4, w + .6, 1.4 if w > 6 else 1.0, 1.8, W)
    skip = set()
    for f, t in ((0, 0), (1, math.pi)):
        n = 15
        for i in range(n):
            x = (i - 7) * 2.15
            off = 4.62 if t else (5.62 if abs(x) < 4 or 11.6 < abs(x) < 16.4 else 4.62)
            for z, h in ((1.1, 1.4), (3.5, 2.2)):
                if t == 0 and abs(x) < 1 and z < 2:
                    continue
                s.window(x, -off if t == 0 else off, z, 1.0, h, t, lit=(i * 5 + int(z)) % 7 < 3, frame=CREAM)
    for q in (-1, 1):
        wall_of_windows(s, 8.6, 16.52, q * math.pi / 2, 1.1, 2, 2.2, 1.0, 1.7, frame=CREAM, seed=q + 7)
    s.neon(0, -5.66, .2, 2.0, .1, 2.6, LIT)
    s.block(0, -6.6, 3.0, 5, 1.9, .2, CREAM, .03)  # the balcony for waving from
    s.rail(-2.4, 2.4, -7.45, 3.2)
    return s.done()


def stonehenge():
    s = Lot()
    rnd = random.Random(4)
    G = ('#9aa39c', '#8a948f', '#a8aea2', '#7f8a86')

    def stone(x, y, w, d, h, turn, lean=0, z=0):
        o = low(blob([box((0, 0, h / 2), (w, d, h), bevel=.22), ball((rnd.uniform(-.2, .2) * w, 0, h * .85), (w * .42, d * .5, h * .16)), ball((rnd.uniform(-.3, .3) * w, 0, h * .3), (w * .5, d * .56, h * .22))], mat(G[rnd.randrange(4)]), .13, 2), 170)
        for v in o.data.vertices:
            v.co += V((math.sin(v.co.z * 2.1 + x), math.cos(v.co.z * 1.7 + y), 0)) * .07
        o.data.transform(Matrix.LocRotScale(V((x, y, z)), Euler((lean, 0, turn)), None))
        s.round.append(o)
    n = 18
    standing = [i for i in range(n) if i not in (3, 4, 9, 13)]
    for i in standing:
        a = i / n * TAU
        stone(math.sin(a) * 8.4, -math.cos(a) * 8.4, 1.75, 1.0, 4.3, a, rnd.uniform(-.03, .03))
        if (i + 1) % n in standing and i not in (6, 15):
            b = (i + .5) / n * TAU
            stone(math.sin(b) * 8.35, -math.cos(b) * 8.35, 3.05, 1.15, .95, b, 0, 4.25)
    for i, a in enumerate((-2.3, -1.2, 0, 1.2, 2.3)):  # five great gateways inside
        a += math.pi
        c = V((math.sin(a) * 4.6, -math.cos(a) * 4.6))
        t = V((math.cos(a), math.sin(a)))
        for q in (-1, 1):
            p = c + t * q * 1.05
            stone(p.x, p.y, 1.4, 1.05, 5.2 + (i == 2) * .9, a, .03 * q)
        if i != 1:
            stone(c.x, c.y, 3.8, 1.2, 1.05, a, 0, 5.15 + (i == 2) * .9)
        else:
            stone(c.x * .55, c.y * .55, 3.4, 1.2, .9, a + .6, 0, 0)
    for i in range(13):
        a = i / 13 * TAU + .2
        stone(math.sin(a) * 6.5, -math.cos(a) * 6.5, .7, .55, rnd.uniform(1.2, 2.0), a)
    for x, y, a in ((9.6, -4.4, .4), (-3.6, -9.8, 1.1), (3.6, 9.4, 2.0), (0, .6, .2)):
        stone(x, y, 3.0, 1.2, .8, a)
    stone(2.4, -14.6, 1.6, 1.2, 3.6, .3, .2)
    return s.done()


def timbered(s, w, d, h, z=0, turns=(0, 1, 2, 3), y=0):
    """Black beams over white plaster, on every side."""
    for t in turns:
        a = t * math.pi / 2
        L, off = (w, d / 2) if t % 2 == 0 else (d, w / 2)
        put = lambda k, zz, ww, hh: s.bit(k * math.cos(a) + (off + .03) * math.sin(a), y + k * math.sin(a) - (off + .03) * math.cos(a), zz, ww, .1, hh, BEAM, a)
        put(0, z, L, .22)
        put(0, z + h - .22, L, .22)
        n = max(2, round(L / 1.9))
        for i in range(n + 1):
            put((i / n - .5) * (L - .2), z, .2, h)


def pub():
    s = Lot()
    s.block(0, 0, 0, 11, 7.6, .5, SHADE, .04)
    s.block(0, 0, .5, 10.6, 7.2, 3.0, WHITE)
    s.block(0, 0, 3.5, 11.6, 8.2, 2.8, '#efe4cc')
    timbered(s, 11.6, 8.2, 2.8, 3.5)
    timbered(s, 10.6, 7.2, 3.0, .5)
    tiled(s, 0, 0, 6.3, 11.6, 8.2, 2.2, c='#a8583c', over=.4)
    for q in (-1, 1):
        s.block(q * 4.1, .8, 6.6, 1.1, 1.1, 2.6, BRICK, .04)
        s.round.append(lathe([(.24, 0), (.18, .6)], mat('#c96a4a'), (q * 4.1, .8, 9.2), sub=0, seg=8))
    for t, w, off, o2 in ((0, 10.6, 3.62, 4.12), (math.pi / 2, 7.2, 5.32, 5.82), (math.pi, 10.6, 3.62, 4.12), (-math.pi / 2, 7.2, 5.32, 5.82)):
        n = 4 if w > 8 else 2
        for i in range(n):
            a = (i - (n - 1) / 2) * w / n
            for z, o_, ww in ((1.2, off, 1.5), (4.1, o2, 1.2)):
                if t in (0, math.pi) and i == 1 and z < 2:
                    continue
                s.window(a * math.cos(t) + o_ * math.sin(t), a * math.sin(t) - o_ * math.cos(t), z, ww, 1.4, t, lit=z < 2 or i % 2 == 0, frame='#2f4a3c')
    for f in (-1, 1):
        s.block(-1.33, f * 3.7, .5, 1.4, .2, 2.4, '#2f5d4a', .03)
        s.block(-1.33, f * 4.2, 3.0, 2.2, 1.0, .14, '#2f5d4a', .02)
        for i in range(5):  # hanging baskets
            s.round.append(ball((-4.6 + i * 2.3, f * 4.5, 2.7), (.42, .36, .32), mat(('#e85a98', '#e8402c', '#ffd84a')[i % 3]), seg=7))
    return s.done()


def cottage(kind):
    """Thatch down to the ears, roses round the door."""
    s = Lot()
    w, d, h, c = ((9.6, 6.4, 3.0, WHITE), (8, 6.2, 3.1, '#f2d9a8'))[kind]
    s.block(0, 0, 0, w + .1, d + .1, .5, '#a8a294', .05)
    s.block(0, 0, .5, w, d, h - .5, c)
    timbered(s, w, d, h - .5, .5) if kind else None
    W, D, H = w + 1.3, d + 1.7, 3.3
    prof = [(-D / 2, 0), (-D / 2 - .05, .5), (-D * .3, 1.75), (-D * .12, H - .22), (0, H), (D * .12, H - .22), (D * .3, 1.75), (D / 2 + .05, .5), (D / 2, 0)]
    vs, fs, n = [], [], len(prof)
    for k, (x, pull) in enumerate(((-W / 2, .82), (-W / 2 + .55, 1), (0, 1.02), (W / 2 - .55, 1), (W / 2, .82))):
        vs += [(x, y * pull, h - .35 + z * (pull if z > 1 else 1)) for y, z in prof]
    for k in range(4):
        fs += [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for i in range(n - 1)] + [(k * n, (k + 1) * n, (k + 1) * n + n - 1, k * n + n - 1)]
    fs += [tuple(range(n))[::-1], tuple(range(4 * n, 5 * n))]
    me = bpy.data.meshes.new('thatch')
    me.from_pydata(vs, [], fs)
    s.flat.append(_solid(me, THATCH))
    for i in range(int(W / .9)):  # combed lines, a scalloped ridge
        x = -W / 2 + .9 + i * (W - 1.4) / int(W / .9)
        for f in (-1, 1):
            s.ribbon([(x, f * D / 2 * 1.02, h + .16), (x, f * D * .305, h + 1.44), (x, f * D * .125, h + H - .54)], .12, (0, f, .8), '#ac8238')
        s.block(x, 0, h - .35 + H - .28, .62, 1.7, .3, '#b88c40', .08)
    s.block(w * .32, 0, h + 1.2, 1.1, 1.1, 3.0, BRICK, .04)
    s.round.append(lathe([(.24, 0), (.18, .55)], mat('#c96a4a'), (w * .32, 0, h + 4.2), sub=0, seg=8))
    for t in range(4):
        a = t * math.pi / 2
        L, off = (w, d / 2) if t % 2 == 0 else (d, w / 2)
        k = 3 if t % 2 == 0 else 2
        for i in range(k):
            u = (i - (k - 1) / 2) * L / k
            x, y = u * math.cos(a) + (off + .02) * math.sin(a), u * math.sin(a) - (off + .02) * math.cos(a)
            if t % 2 == 0 and i == 1:
                s.block(x, y, .1, 1.3, .2, 2.2, ('#3f6f8c', '#b8402c')[kind], .03)
                for j in range(9):
                    b = math.pi * j / 8
                    s.round.append(ball((x + math.cos(b) * .95, y - .16 * math.cos(a), .9 + math.sin(b) * 1.65), (.26, .2, .26), mat(('#5a8f4a', '#e85a98', '#5a8f4a', '#ff9fc8')[j % 4]), seg=6))
                s.block(x, y - .8 * math.cos(a), 0, 1.7, 1.2, .14, SHADE, .02)
            else:
                s.window(x, y, 1.1, 1.15, 1.15, a, lit=(i + t) % 2 == 0, frame=WHITE if kind else '#7d8f86')
                s.bit(x + .3 * math.sin(a), y - .3 * math.cos(a), .78, 1.3, .4, .25, '#7a5138', a)
                for j in range(3):
                    v = (j - 1) * .4
                    s.round.append(ball((x + v * math.cos(a) + .3 * math.sin(a), y + v * math.sin(a) - .3 * math.cos(a), 1.12), (.22, .22, .18), mat(('#e8402c', '#ffd84a', '#b79cf0')[(j + t) % 3]), seg=6))
    return s.done()


def townhouse(kind):
    """Three tall narrow houses joined together."""
    s = Lot()
    rnd = random.Random(kind)
    for i in range(3):
        x = (i - 1) * 4.2
        c, h = ((('#f1ead8', 7.0), ('#e3d3ea', 7.0), ('#d3e4ea', 7.0)), ((BRICK, 6.8), ('#b8674c', 6.8), (BRICK, 6.8)), ((STOCK, 7.2), ('#b8935a', 7.2), (STOCK, 7.2)))[kind][i]
        s.block(x, 0, 0, 4.16, 7.4, .6, SHADE if kind else '#f7f3e8', .03)
        s.block(x, 0, .6, 4.16, 7.4, h - .6, c)
        s.block(x, 0, h, 4.3, 7.8, .35, CREAM, .03)
        for f, a in ((-1, 0), (1, math.pi)):
            for z, hh in ((3.4, 1.7), (5.6, 1.1)):
                for k in (-1, 1):
                    s.window(x + k * .98, f * 3.72, z, .95, hh, a, lit=rnd.random() < .5, frame=CREAM)
            s.block(x + f * .95, f * 3.78, .5, 1.2, .16, 2.3, ('#1f3a5c', '#b8402c', '#2f6a4a', '#23292d', '#e8b93c')[(i + kind + (f > 0)) % 5], .02)
            s.neon(x + f * .95, f * 3.8, 2.86, 1.1, .1, .3, '#ffcf7d')
            s.block(x + f * .95, f * 4.2, 0, 1.7, 1.0, .5, CREAM, .03)
            if kind == 0:
                for k in (-.7, .7):
                    s.column(x + f * .95 + k, f * 4.4, .5, 2.6, .12)
                s.block(x + f * .95, f * 4.2, 3.0, 1.9, 1.0, .2, CREAM, .02)
                s.window(x - f * .95, f * 3.72, 1.1, 1.1, 1.6, a, lit=rnd.random() < .6, frame=CREAM)
            else:  # a bay window
                s.block(x - f * .95, f * 4.0, .3, 1.7, .9, 2.7, c, .03)
                s.block(x - f * .95, f * 4.0, 3.0, 1.9, 1.1, .2, CREAM, .02)
                s.window(x - f * .95, f * 4.46, 1.0, 1.3, 1.6, a, lit=rnd.random() < .6, frame=CREAM)
        for q in ((-1,) if i == 0 else (1,) if i == 2 else ()):
            for z in (1.2, 4.2):
                s.window(x + q * 2.1, 0, z, 1, 1.6, q * math.pi / 2, lit=z < 2, frame=CREAM)
        tiled(s, x, 0, h + .35, 4.0, 7.2, 1.5, c=SLATE, over=0)
        s.block(x + 1.75, 1.2, h, .8, 1.7, 2.7, BRICK if kind != 1 else '#8c4434', .03)
        for k in range(3):
            s.round.append(lathe([(.17, 0), (.14, .5)], mat('#c96a4a'), (x + 1.75, .7 + k * .5, h + 2.7), sub=0, seg=6))
    return s.done()


def church():
    s, F, F2 = Lot(), '#b5b3a6', '#9b9a8d'
    s.block(0, 1.6, 0, 7, 13, 4.4, F)
    tiled(s, 0, 1.6, 4.4, 13, 7, 2.8, c='#7a7468', turn=math.pi / 2, hip=False, over=.3)
    s.gable(0, 8.2, 4.4, 7, 2.7, .3, F)
    s.block(0, -6.6, 0, 4.6, 4.6, 8.6, F)
    for z in (3.0, 6.0, 8.5):
        s.block(0, -6.6, z, 4.9, 4.9, .22, '#d5d1c2', 0)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.block(a * 2.3, -6.6 + b * 2.3, 0, .9, .9, 7, F2, .05)
        pinnacle(s, a * 2.1, -6.6 + b * 2.1, 8.7, 1.7, .3, F2)
    for i in range(3):
        for f in (-1, 1):
            s.bit((i - 1) * 1.3, -6.6 + f * 2.2, 8.7, .7, .3, .5, F)
            s.bit(f * 2.2, -6.6 + (i - 1) * 1.3, 8.7, .3, .7, .5, F)
    for t in range(4):
        a = t * math.pi / 2
        s.window(math.sin(a) * 2.32, -6.6 - math.cos(a) * 2.32, 6.4, 1.2, 1.7, a, lit=True, arch=True, frame='#d5d1c2') if t != 2 else None
    s.neon(0, -8.95, .1, 1.5, .1, 2.3, LIT)
    s.gable(0, -9.0, 2.5, 2.4, 1.0, .4, '#d5d1c2')
    for q in (-1, 1):
        for i in range(4):
            s.window(q * 3.52, -2.4 + i * 2.9, 1.2, 1.1, 2.2, q * math.pi / 2, lit=(i + (q > 0)) % 2 == 0, arch=True, frame='#d5d1c2')
            s.block(q * 3.7, -3.8 + i * 2.9, 0, .8, .5, 3.4, F2, .05)
    s.window(0, 8.14, 1.3, 2.4, 2.6, math.pi, lit=True, arch=True, frame='#d5d1c2')
    for i, (x, y) in enumerate(((6, -5), (7.4, -2.6), (5.8, 0), (7.6, 2.4), (6.2, 5), (-6, -4), (-7.4, 0), (-6, 3.6))):
        s.round.append(low(blob([box((0, 0, .45), (.8, .22, .9), bevel=.08), ball((0, 0, .9), (.4, .12, .26))], mat(('#a7aaa0', '#8f958c')[i % 2]), .06, 2), 60))
        s.round[-1].data.transform(Matrix.LocRotScale(V((x, y, 0)), Euler((.08 * (-1) ** i, .1 * (-1) ** (i // 2), .1 * i)), None))
    return s.done()


def globe():
    """A round wooden theatre with no roof in the middle."""
    s, N = Lot(), 16
    A = lambda i, r: (math.sin(i / N * TAU) * r, -math.cos(i / N * TAU) * r)
    q = Soup()
    for i in range(N):
        p0, p1, o0, o1 = A(i, 8), A(i + 1, 8), A(i, 4.6), A(i + 1, 4.6)
        n = V((math.sin((i + .5) / N * TAU), -math.cos((i + .5) / N * TAU), 0))
        q.face([(*p0, 0), (*p1, 0), (*p1, 6), (*p0, 6)], WHITE, n)
        for f in range(3):
            q.face([(*o0, f * 2), (*o1, f * 2), (*o1, f * 2 + .7), (*o0, f * 2 + .7)], '#8a5a3c', -n)
            i0, i1 = A(i, 5.6), A(i + 1, 5.6)
            q.face([(*i0, f * 2 + .7), (*i1, f * 2 + .7), (*i1, f * 2 + 2), (*i0, f * 2 + 2)], '#3e2c22', -n)
            q.face([(*o0, f * 2 + .7), (*o1, f * 2 + .7), (*i1, f * 2 + .7), (*i0, f * 2 + .7)], '#a9744c', (0, 0, 1))
        h0, h1, r0, r1 = A(i, 8.5), A(i + 1, 8.5), A(i, 6.2), A(i + 1, 6.2)
        e0, e1 = A(i, 4.3), A(i + 1, 4.3)
        q.face([(*h0, 5.7), (*h1, 5.7), (*r1, 7.6), (*r0, 7.6)], (THATCH, '#bd9348')[i % 2], n + V((0, 0, 1)))
        q.face([(*e0, 6), (*e1, 6), (*r1, 7.6), (*r0, 7.6)], '#ac8238', V((0, 0, 1)) - n)
        q.face([(*h0, 5.7), (*h1, 5.7), (*p1, 5.9), (*p0, 5.9)], '#8a6a34', (0, 0, -1))
        a = (i + .5) / N * TAU
        c = V((math.sin(a), -math.cos(a))) * 8 * math.cos(math.pi / N)
        for z in (0, 2.0, 4.0, 5.6):
            s.bit(c.x * 1.005, c.y * 1.005, z, 3.1, .12, .22, BEAM, a)
        b = i / N * TAU
        s.block(math.sin(b) * 8, -math.cos(b) * 8, 0, .3, .3, 5.9, BEAM, 0, b)
        s.window(c.x * 1.01, c.y * 1.01, 2.6 if i % 2 else 4.35, .8, .95, a, lit=i % 3 == 0, frame=BEAM)
    q.out(s)
    s.spin(0, 0, 0, [(4.6, .1), (0, .1)], '#c9a878', 24)
    s.block(0, 3.2, 0, 5.4, 3.4, 1.2, '#8a5a3c', .03)
    s.block(0, 3.4, 4.2, 5.8, 3.6, .3, '#24305c', .03)
    s.gable(0, 3.4, 4.5, 5.8, 1.5, 3.6, THATCH)
    for x in (-2.2, 2.2):
        s.column(x, 1.9, 1.2, 3.0, .24, '#b8402c')
    s.neon(0, -8.02, .1, 1.6, .2, 2.4, LIT)
    return s.done()


def gherkin():
    s = Lot()
    N, M = 18, 22
    q = Soup()
    prof = lambda t: 5.2 * (.82 + .36 * math.sin(min(1, t * 1.25 + .12) * math.pi * .62)) * (1 - max(0, t - .45) ** 2.1 * 3.05)
    for j in range(M):
        z0, z1 = j / M * 26, (j + 1) / M * 26
        r0, r1 = max(.02, prof(j / M)), max(.02, prof((j + 1) / M))
        for i in range(N):
            a0, a1 = (i + j * .5) / N * TAU, (i + 1 + j * .5) / N * TAU
            b = (i + .5 + j * .5) / N * TAU
            n = V((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), .3))
            k = (i + j) % 6
            c = '#24485c' if k < 2 else (LIT if (i * 7 + j * 5) % 11 == 0 else '#5f93a6')
            q.face([(math.cos(a0) * r0, math.sin(a0) * r0, z0), (math.cos(a1) * r0, math.sin(a1) * r0, z0), (math.cos(b) * r1, math.sin(b) * r1, z1)], c, n)
            b1 = b + TAU / N
            q.face([(math.cos(a1) * r0, math.sin(a1) * r0, z0), (math.cos(b1) * r1, math.sin(b1) * r1, z1), (math.cos(b) * r1, math.sin(b) * r1, z1)], c, n)
    q.out(s)
    s.spin(0, 0, 0, [(5.9, 0), (5.9, .5), (4.6, .5)], SHADE, 28)
    return s.done()


def lion():
    s, B = Lot(), '#6b6a4e'
    s.block(0, 0, 0, 2.2, 4.4, 1.6, '#b9b4a4')
    s.block(0, 0, 1.6, 2.4, 4.6, .15, CREAM, .02)
    o = low(blob([tube([(0, 1.5, .55), (0, .2, .7), (0, -.7, .95)], [.62, .58, .6]), ball((0, -1.05, 1.5), (.62, .5, .68)), ball((0, -1.42, 1.55), (.36, .36, .4)), ball((0, -1.72, 1.42), (.22, .2, .18)), tube([(.42, -.8, .4), (.42, -1.9, .22)], .22), tube([(-.42, -.8, .4), (-.42, -1.9, .22)], .22), ball((.55, 1.1, .45), (.34, .6, .42)), ball((-.55, 1.1, .45), (.34, .6, .42)), tube([(0, 1.9, .4), (.7, 1.9, .25), (.9, 1.0, .2)], .1)], mat(B), .07, 3), 900)
    o.data.transform(Matrix.Translation((0, .1, 1.7)))
    s.round.append(o)
    return s.done()


def bus():
    """A double-decker, fronting -Y."""
    s, R = Lot(), '#c8281e'
    s.block(0, 0, .45, 2.5, 7.6, 1.9, R, .16)
    s.block(0, 0, 2.3, 2.5, 7.6, 1.95, R, .18)
    s.block(0, 0, 2.28, 2.56, 7.66, .14, WHITE, 0)
    s.block(0, 0, 4.2, 2.3, 7.3, .12, '#e4ddcc', .04)
    for q in (-1, 1):
        for i in range(5):
            y = -2.7 + i * 1.35
            s.neon(q * 1.26, y, 3.0, .05, 1.1, .8, '#ffdf9a') if (i + q) % 3 else s.block(q * 1.26, y, 3.0, .05, 1.1, .8, '#2c4656', 0)
            s.neon(q * 1.26, y, 1.3, .05, 1.1, .8, '#ffdf9a') if i % 2 else s.block(q * 1.26, y, 1.3, .05, 1.1, .8, '#2c4656', 0)
        s.block(q * 1.27, .2, 2.45, .05, 4.6, .42, '#f2c53d', 0)
        for y in (-2.4, 2.4):
            o = lathe([(0, -.18), (.48, -.18), (.48, .18), (0, .18)], mat('#1d2528'), (q * 1.12, y, .48), (0, math.pi / 2, 0), sub=0, seg=14)
            s.flat.append(o)
    for f in (-1, 1):
        s.block(0, f * 3.82, 3.0, 2.1, .06, .85, '#2c4656', 0)
        s.block(0, f * 3.82, 1.3, 2.1, .06, .85, '#2c4656', 0)
        s.neon(0, f * 3.83, 2.46, 1.5, .06, .36, '#ffe9b0')
        for q in (-1, 1):
            s.neon(q * .9, f * 3.83, .75, .3, .06, .26, '#fff3cf' if f < 0 else '#ff4a22')
    return s.done()


ALL = dict(parliament=parliament, big_ben=big_ben, bridge_tower=bridge_tower, castle_white=castle, ruin=ruin, stronghold=stronghold, palace=palace, stonehenge=stonehenge, pub=pub, cottage0=lambda: cottage(0), cottage1=lambda: cottage(1),
           townhouse0=lambda: townhouse(0), townhouse1=lambda: townhouse(1), townhouse2=lambda: townhouse(2), church=church, globe=globe, gherkin=gherkin, lion=lion, bus=bus)
