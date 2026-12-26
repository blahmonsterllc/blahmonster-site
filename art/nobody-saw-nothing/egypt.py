"""Egypt: pyramids and the Sphinx one side of the road, temples the other, a mud-brick town by the Nile. Same kit and rules as england.py."""
import random
from kit import *
from landmarks import LIT, low
from roswell import Lot, _solid
from roma import TAU

S1, S2, S3, S4 = '#e6c78f', '#d8b478', '#c79f63', '#b08850'
SANDS = (S1, S2, S3, '#dcbc84', '#d0a96c')
TURQ, RED, BLUE, GOLD, NIGHT = '#2f9a94', '#c8553d', '#2f62a8', '#e8b84a', '#3a2a26'


def thin(o, n):
    o.data.calc_loop_triangles()
    return low(o, n) if len(o.data.loop_triangles) > n else o


def slab(s, x, y, z, w0, d0, w1, d1, h, c, dy=0):
    """A block that leans in as it rises."""
    vs = [(x + a * w0 / 2, y + b * d0 / 2, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + a * w1 / 2, y + b * d1 / 2 + dy, z + h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me = bpy.data.meshes.new('slab')
    me.from_pydata(vs, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    s.flat.append(_solid(me, c))


def pyramid(size, h, courses, cap=0, seed=1, door=True):
    """Course on course, with the corners knocked about. cap is how much of the smooth casing is left at the top."""
    s, rnd = Lot(), random.Random(seed)
    for i in range(courses):
        t, z = i / courses, i * h / courses
        w = size * (1 - t)
        if t > 1 - cap:
            slab(s, 0, 0, z, w * 1.05, w * 1.05, .05, .05, h * 1.03 - z, '#f4e2b8')
            break
        s.block(0, 0, z, w, w, h / courses + .02, SANDS[(i * 7 + i // 3) % 5], 0)
        n = int(w / 1.7)
        for f in range(4):
            a = f * math.pi / 2
            for k in range(n):
                if rnd.random() < .3:  # blocks that slipped, blocks that stand proud
                    q = (k + .5) / n * w - w / 2
                    s.bit(math.sin(a) * w / 2 + math.cos(a) * q, -math.cos(a) * w / 2 + math.sin(a) * q, z, w / n * .94, rnd.uniform(.25, .7), h / courses * rnd.uniform(.7, 1), rnd.choice(SANDS), a)
    if door:
        for a in range(3):
            s.block(0, -size / 2 + .5 - a * .5, 0, 5.4 - a * .8, 1.6, 4.4 - a * .8, SANDS[a], .05)
        s.block(0, -size / 2 - 1.36, 0, 1.6, .2, 2.4, NIGHT, 0)
        for q in (-1, 1):
            s.flat.append(ball((q * 1.6, -size / 2 - 1.5, 1.9), (.16, .16, .26), mat(LIT, glow=1.1), seg=6))
        for q in range(26):
            a = rnd.uniform(0, TAU)
            r = size * .5 * rnd.uniform(1.12, 1.3)
            s.bit(math.cos(a) * r, math.sin(a) * r, -.1, rnd.uniform(.7, 1.6), rnd.uniform(.6, 1.2), rnd.uniform(.5, 1), rnd.choice(SANDS), a)
    return s.done()


def nemes(x, y, z, k):
    """The striped headcloth, and the shape its stripes are cut from."""
    f = lambda p: (x + p[0] * k, y + p[1] * k, z + p[2] * k)
    return [ball(f((0, .16, .16)), (.92 * k, .7 * k, .72 * k))] + [tube([f((q * .66, .1, .2)), f((q * .98, .02, -.35)), f((q * .92, -.16, -1.1))], [.4 * k, .4 * k, .3 * k]) for q in (-1, 1)] + [tube([f((0, .5, .1)), f((0, .75, -.9))], [.6 * k, .34 * k])]


def face(s, x, y, z, k, c, nose=True, dark=NIGHT):
    f = lambda p: (x + p[0] * k, y + p[1] * k, z + p[2] * k)
    s.round.append(low(blob([ball(f((0, -.06, 0)), (.6 * k, .62 * k, .74 * k)), ball(f((0, -.3, -.42)), (.36 * k, .34 * k, .3 * k))] + ([ball(f((0, -.68, -.06)), (.13 * k, .16 * k, .2 * k))] if nose else []), mat(c), .07 * k, 3), 300))
    for q in (-1, 1):
        s.round.append(ball(f((q * .25, -.6, .14)), (.15 * k, .08 * k, .075 * k), mat('#f7efdc'), seg=8))
        s.round.append(ball(f((q * .25, -.655, .13)), (.066 * k, .05 * k, .07 * k), mat(dark), seg=7))
        s.round.append(thin(tube([f((q * .08, -.65, .27)), f((q * .27, -.64, .32)), f((q * .48, -.5, .24))], .032 * k, mat(dark)), 24))
    s.round.append(thin(tube([f((q * .19, -.6 - .03 * (q == 0), -.39 + abs(q) * .06)) for q in (-1, 0, 1)], .035 * k, mat('#8a5a3c')), 24))


def colossus(s, x, y, z, k, c=S1, crown=True):
    """A seated king, hands on knees, about eight units tall when k is 1."""
    f = lambda p: (x + p[0] * k, y + p[1] * k, z + p[2] * k)
    m = mat(c)
    s.block(x, y + .9 * k, z, 3 * k, 2.6 * k, 3.3 * k, S2, .05)
    s.block(x, y + 1.9 * k, z + 3.3 * k, 2.4 * k, .6 * k, 2.6 * k, S2, .05)
    parts = [ball(f((0, .55, 4.1)), (.95 * k, .62 * k, 1.3 * k)), ball(f((0, .5, 5)), (1.35 * k, .52 * k, .46 * k)), ball(f((0, .3, 3.3)), (1.1 * k, .9 * k, .5 * k)), tube([f((0, .4, 5.1)), f((0, .3, 5.8))], .34 * k)]
    for q in (-1, 1):
        parts += [tube([f((q * .58, .3, 3.2)), f((q * .6, -1.05, 3.15))], .5 * k), tube([f((q * .6, -1.05, 3)), f((q * .6, -1.1, .4))], [.46 * k, .38 * k]), ball(f((q * .6, -1.45, .25)), (.4 * k, .75 * k, .27 * k)),
                  tube([f((q * 1.25, .5, 4.95)), f((q * 1.4, .4, 3.95)), f((q * .85, -.7, 3.7))], [.32 * k, .28 * k, .25 * k])]
    s.round.append(low(blob(parts, m, .13 * k, 3), 900))
    face(s, x, y + .3 * k, z + 6.35 * k, k, c)
    n = low(blob(nemes(x, y + .3 * k, z + 6.35 * k, k), mat(GOLD), .1 * k, 2), 420)
    s.round.append(n)
    s.round.append(thin(shell(n, .035 * k, mat(BLUE), [join([box(f((0, .4, 4.75 + i * .52)), (3.2 * k, 2.6 * k, .2 * k), bevel=0) for i in range(6)])]), 420))
    s.round.append(thin(tube([f((0, -.25, 5.72)), f((0, -.42, 4.9))], [.15 * k, .2 * k], mat(BLUE)), 60))
    s.block(x, y - 1.45 * k, z - .02, 3.4 * k, 1.9 * k, .12, S3, 0)
    if crown:
        s.spin(*f((0, .42, 7)), [(.62 * k, 0), (.7 * k, .5 * k), (.42 * k, 1.1 * k), (.22 * k, 1.35 * k), (0, 1.5 * k)], '#f7efdc', 14)


def sphinx():
    """Four and a half thousand years old and still nobody will tell it about the nose."""
    s = Lot()
    for i, (w, d, h) in enumerate(((10.4, 25, .9), (9.6, 24, .5))):
        s.block(0, 1.6, .9 * i, w, d, h, (S3, S2)[i], .1)
    z = 1.2
    body = [tube([(0, 12, z + 2.2), (0, 6, z + 2.7), (0, -1, z + 2.9), (0, -4, z + 3.3)], [2.2, 2.75, 2.7, 2.2]), ball((0, -3.6, z + 3.4), (2.3, 1.9, 3.1)), tube([(0, -3.8, z + 5), (0, -4, z + 7)], [1.6, 1.3])]
    for q in (-1, 1):
        body += [ball((q * 2.1, 9.6, z + 1.9), (1.7, 3.1, 2.1)), tube([(q * 2.6, 10, z + .7), (q * 2.8, 5, z + .7)], [.95, .8]), tube([(q * 2, -2.6, z + 1.3), (q * 2.05, -9.4, z + .85)], [1.2, 1]), ball((q * 2.05, -9.8, z + .8), (1.2, 1.2, .85))]
    b = low(blob(body, mat(S2), .24, 3), 2600)
    s.round.append(b)
    for i, c in enumerate((S1, S3, S1, S3)):  # worn in bands, the way it really is
        s.round.append(thin(shell(b, .035, mat(c), [box((0, 3.4, z + 1.55 + i * 1.02), (12, 19.5, .42), bevel=0)]), 420))
    s.round.append(tube([(2.4, 12.2, z + 1.4), (3.6, 11, z + .8), (3.7, 8, z + .6), (3.5, 6.6, z + .8)], [.35, .33, .3, .42], mat(S3)))
    s.round[-1] = thin(s.round[-1], 140)
    for q in (-1, 1):
        for k in (-1, 0, 1):
            s.round.append(thin(tube([(q * 2.05 + k * .55, -10.2, z + 1.35), (q * 2.05 + k * .6, -10.85, z + .4)], .07, mat(S4)), 24))
    k, y, h = 2.35, -4.4, z + 8.6
    face(s, 0, y, h, k, S1, nose=False)
    s.round.append(ball((0, y - 1.42, h - .15), (.3, .16, .42), mat(S4), seg=8))
    n = low(blob(nemes(0, y, h, k), mat(S1), .2, 2), 800)
    s.round.append(n)
    s.round.append(thin(shell(n, .06, mat('#6f8f9c'), [join([box((0, y, h - 2.9 + i * .84), (8, 6, .34), bevel=0) for i in range(6)])]), 800))
    s.round.append(thin(shell(n, .08, mat(GOLD), [box((0, y - 1, h + 1.05), (3.2, 2.2, .36), bevel=0)]), 120))
    s.block(0, -5.7, z, 1.5, .4, 3, S4, .05)
    s.block(0, -5.92, z + .2, 1.2, .06, 2.4, S1, 0)
    return s.done()


def glyphs(s, x, y, z, w, h, turn, rnd, sx=.62):
    """Rows of painted signs, readable by nobody, including the painter."""
    n, m = int(w / sx), int(h / .72)
    for i in range(n):
        for j in range(m):
            if rnd.random() < .22:
                continue
            q, c = (i - (n - 1) / 2) * w / n, rnd.choice((TURQ, RED, BLUE, S4, S4))
            a, b = rnd.choice(((.34, .12), (.12, .4), (.26, .26), (.36, .18), (.16, .16)))
            s.bit(x + math.cos(turn) * q + math.sin(turn) * .04, y + math.sin(turn) * q - math.cos(turn) * .04, z + j * .72 + rnd.uniform(0, .1), a, .08, b, c, turn)


def lotus(s, x, y, h, r, c=S1):
    """A papyrus column with its paint still on."""
    s.spin(x, y, 0, [(r * 1.25, 0), (r * 1.25, .3), (r * .86, .34), (r, 1.1), (r * .94, h - 1.5)], c, 12)
    s.spin(x, y, h - 1.5, [(r * .97, 0), (r * 1.02, .16), (r * 1.05, .2), (r * 1.75, 1.1), (r * 1.7, 1.2), (0, 1.2)], TURQ, 12)
    s.spin(x, y, h - 1.95, [(r * 1.02, 0), (r * 1.04, .4)], RED, 12)
    s.spin(x, y, h - 2.4, [(r * 1.02, 0), (r * 1.04, .4)], GOLD, 12)
    s.block(x, y, h - .3, r * 1.9, r * 1.9, .3, S2, 0)


def temple():
    """Two great towers with a gate between, two kings, a court full of columns."""
    s, rnd = Lot(), random.Random(5)
    for q in (-1, 1):
        slab(s, q * 8.6, -9, 0, 11.6, 4.6, 10.2, 3.2, 12, S1)
        s.block(q * 8.6, -9, 12, 10.5, 3.5, .3, RED, 0)
        slab(s, q * 8.6, -9, 12.3, 10.4, 3.4, 11.8, 4.8, .9, TURQ)
        s.block(q * 8.6, -9, 13.2, 11.8, 4.8, .3, S2, .04)
        for j in range(3):
            glyphs(s, q * 8.6, -11.3 + .058 * (1.6 + j * .8), 1.2 + j * .8, 9.4, .8, 0, rnd)
        wall = lambda z: -11.34 + .058 * z
        for i in range(3):  # tall painted figures, all walking the same way
            x, c = q * 8.6 + (i - 1) * 2.7, (RED, TURQ, BLUE)[i]
            for dx, z, w, h, k in ((0, 5, .9, 1.7, '#f4e6c4'), (0, 6.7, 1, 1.5, '#8a4a2c'), (-q * .85, 7.2, 1, .26, '#8a4a2c'), (q * .55, 5.9, .24, 1.4, '#8a4a2c'), (0, 8.2, .6, .7, '#8a4a2c'), (0, 8.8, .75, .8, c), (-.24, 3.8, .28, 1.2, '#8a4a2c'), (.34, 3.8, .28, 1.2, '#8a4a2c'), (0, 6.6, 1.05, .2, GOLD), (0, 7.9, 1.05, .24, GOLD), (-q * 1.4, 5.2, .1, 3.2, GOLD)):
                s.bit(x + dx, wall(z + h / 2), z, w, .1, h, k)
        for i in (-1, 1):  # flagpoles with long pennants
            x = q * 8.6 + i * 3.9
            s.log((x, -11.6, 0), (x, -10.7, 17), .16, '#8a5a3c')
            s.bit(x + .95, -10.75, 15.2, 1.8, .06, 1.2, RED if i > 0 else TURQ)
        colossus(s, q * 4.7, -13.6, .3, .92)
        s.block(q * 4.7, -13.4, 0, 3.4, 4.6, .32, S3, .05)
    s.block(0, -9, 7.6, 5.8, 3.4, 1.4, S1, .04)
    slab(s, 0, -9, 9, 5.8, 3.4, 6.6, 4.4, .8, TURQ)
    s.spin(0, -11.1, 8.3, [(0, 0)] and [(.5, -.1), (.5, .1), (0, .12)], GOLD, 14)
    s.round.append(ball((0, -11, 8.3), (.5, .22, .5), mat(GOLD), seg=14))
    for q in (-1, 1):
        s.round.append(ball((q * 1.35, -10.95, 8.35), (1, .12, .28), mat(BLUE), (0, q * .1, 0), seg=10))
        s.block(q * 2.7, -9, 0, 1.1, 3.6, 7.6, S2, .04)
    # the court
    for q in (-1, 1):
        s.block(q * 13.4, 3, 0, 1.2, 20.4, 5.2, S2, .04)
        s.block(q * 13.4, 3, 5.2, 1.6, 20.4, .4, TURQ, 0)
        glyphs(s, q * 14.02, 3, 1, 18, 3.2, q * math.pi / 2, rnd, .9)
        for i in range(5):
            lotus(s, q * 10.2, -4 + i * 3.7, 6, .62)
        s.block(q * 10.2, 3.4, 6, 1.7, 17.4, .8, S1, .03)
        s.block(q * 12, 3.4, 6.6, 3.8, 17.6, .3, S2, 0)
    s.block(0, 13, 0, 27.8, 1.4, 5.8, S2, .04)
    for q in (-1, 1):
        for i in range(2):
            lotus(s, q * (2.3 + i * 3.4), 8.6, 7.4, .72)
    s.block(0, 9.6, 7.4, 15, 4.6, .9, S1, .04)
    slab(s, 0, 9.6, 8.3, 15, 4.6, 15.8, 5.4, .7, TURQ)
    s.block(0, 12.1, 0, 4, .8, 5, NIGHT, 0)
    s.block(0, 9, 0, 3, 2, 1.1, GOLD, .08)
    s.neon(0, 11.66, .4, 3, .1, 4, LIT)
    return s.done()


def cliff():
    """Four kings cut out of a hillside, sixty feet high, and one door."""
    s, rnd = Lot(), random.Random(9)
    n = 26
    for k in range(7):
        t, vs = k / 7, []
        for q, g in ((0, 0), (1, .5)):
            for i in range(n):
                a = i / n * TAU
                m = (1 - .28 * (t + q * .07) ** 1.4) * (1 + .05 * math.sin(a * 3 + k) + .04 * math.sin(a * 7 + k * 2)) * (1 + rnd.uniform(-.015, .015))
                ex = abs(math.cos(a)) ** .55 * math.copysign(1, math.cos(a)), abs(math.sin(a)) ** .55 * math.copysign(1, math.sin(a))
                vs.append((ex[0] * 21 * m, max(-3.2 + t * 1.2, 6 + ex[1] * 12 * m) if ex[1] < 0 and abs(ex[0] * 21 * m) < 17 else 6 + ex[1] * 12 * m, k * 2.35 + q * 2.35))
        me = bpy.data.meshes.new('rock')
        me.from_pydata(vs, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
        s.flat.append(_solid(me, (S3, S2, '#cfa66a', S2, S3, S1, S2)[k]))
    slab(s, 0, -3.4, 0, 32, 2.6, 29.4, 1.5, 13.6, S1)
    s.block(0, -3.4, 13.6, 29.8, 2, .5, RED, 0)
    slab(s, 0, -3.4, 14.1, 29.6, 1.8, 31, 3, .9, S1)
    for i in range(16):  # baboons along the top, saying good morning
        s.round.append(ball(((i - 7.5) * 1.85, -3.9, 15.5), (.45, .5, .62), mat(S2), seg=8))
        s.round.append(ball(((i - 7.5) * 1.85, -4.1, 16.2), .3, mat(S1), seg=8))
    glyphs(s, 0, -4.24, 11.5, 27, .8, 0, rnd, .9)
    glyphs(s, 0, -4.2, 12.3, 27, .8, 0, rnd, .9)
    for x in (-11.4, -5.3, 5.3, 11.4):
        colossus(s, x, -6.6, .6, 1.34)
    s.block(0, -8, 0, 31, 5.4, .6, S3, .06)
    s.block(0, -4.9, .6, 3.4, 1, 6, S2, .05)
    s.block(0, -5.44, .6, 2.2, .1, 4.8, NIGHT, 0)
    s.neon(0, -5.5, .7, 1.5, .06, 4.2, LIT)
    s.round.append(ball((0, -5.4, 8.2), (.8, .5, 1.1), mat(GOLD), seg=12))
    s.round.append(ball((0, -5.6, 9.5), .62, mat(RED), seg=12))
    return s.done()


def ram():
    """One of a very long row."""
    s = Lot()
    s.block(0, .2, 0, 1.7, 4.4, 1, S2, .06)
    s.block(0, .2, 1, 1.5, 4.1, .16, S1, 0)
    s.round.append(low(blob([tube([(0, 1.7, 1.7), (0, -.7, 1.8)], [.6, .55]), ball((0, 1.5, 1.7), (.66, .7, .66)), ball((0, -.9, 2.1), (.52, .5, .75)), ball((0, -1.15, 2.75), (.36, .46, .38)), ball((0, -1.55, 2.62), (.24, .3, .24))] + [tube([(q * .42, -.8, 1.4), (q * .42, -1.9, 1.3)], .2) for q in (-1, 1)], mat(S1), .07, 3), 380))
    for q in (-1, 1):
        s.round.append(thin(tube([(q * .3, -1, 3.02), (q * .55, -.72, 2.95), (q * .62, -.7, 2.6), (q * .52, -1.05, 2.45), (q * .48, -1.25, 2.6)], [.14, .15, .14, .11, .05], mat(S4)), 70))
    return s.done()


def kiosk():
    """An open pavilion by the water: all columns and no particular purpose."""
    s, rnd = Lot(), random.Random(3)
    s.block(0, 0, 0, 13, 10, .7, S3, .06)
    s.block(0, 0, .7, 12, 9, .4, S2, .05)
    for x in (-5, -1.8, 1.8, 5):
        for y in (-3.6, 3.6):
            s.spin(x, y, 1.1, [(.75, 0), (.75, .3), (.55, .36), (.6, 5), (.62, 5.1), (1.0, 5.9), (.95, 6), (0, 6)], S1, 12)
            s.spin(x, y, 5.6, [(.62, 0), (.64, .3)], TURQ, 12)
    for y in (0,):
        for x in (-5, 5):
            s.spin(x, y, 1.1, [(.75, 0), (.75, .3), (.55, .36), (.6, 5), (1.0, 5.9), (0, 6)], S1, 12)
    for q in (-1, 1):
        s.block(0, q * 3.6, 7.1, 12, 1.4, 1, S1, .04)
        s.block(q * 5, 0, 7.1, 1.6, 6, 1, S1, .04)
        slab(s, 0, q * 3.6, 8.1, 12, 1.4, 12.8, 2, .6, TURQ)
        for x in (-3.4, 3.4):
            s.block(x, q * 3.6, 1.1, 2, .5, 2, S2, .03)
    glyphs(s, 0, -4.32, 7.3, 11, .8, 0, rnd)
    for i in range(4):
        s.block(0, -5 - (4 - i) * .25, i * .27, 4, (4 - i) * .5, .27, (S1, S3)[i % 2], 0)
    return s.done()


def mud(kind):
    """Whitewash, mud brick, blue shutters, and everything that matters up on the roof."""
    s, rnd = Lot(), random.Random(kind + 20)
    wall = ('#ecd9b0', '#d9a878', '#e3bd8a')[kind]
    trim = (BLUE, TURQ, '#a8482f')[kind]

    def cell(x, y, w, d, h, z=0):
        slab(s, x, y, z, w + .3, d + .3, w, d, h, wall)
        for a, l, o in ((0, w, d), (math.pi, w, d), (math.pi / 2, d, w), (-math.pi / 2, d, w)):
            s.bit(x + math.sin(a) * (o / 2 - .12), y - math.cos(a) * (o / 2 - .12), z + h, l, .26, .5, wall, a)
            for i in range(int(l / 1.1)):
                q = (i - (int(l / 1.1) - 1) / 2) * 1.1
                s.bit(x + math.sin(a) * (o / 2 + .16) + math.cos(a) * q, y - math.cos(a) * (o / 2 + .16) + math.sin(a) * q, z + h - .5, .16, .5, .16, '#7a5138', a)
    if kind == 0:
        cell(-1.6, 0, 6.6, 6.6, 3.4)
        cell(3.4, 1, 3.8, 4.8, 5.6)
        s.spin(-1.8, .4, 3.4, [(2.2, 0), (2.2, .5), (2.05, 1.2), (1.4, 1.95), (.5, 2.3), (0, 2.36)], '#f6ead0', 18)
    elif kind == 1:
        cell(0, 0, 9, 6.6, 3.4)
        cell(-2.2, .8, 4.4, 4.6, 2.8, 3.4)
        for x in (1.4, 3.4):
            s.round.append(low(blob([tube([(x, -1.4, 3.6), (x, 2.4, 3.6)], .92)], mat(wall), .12, 2), 160))
    else:
        cell(-2, 0, 5.4, 6.6, 6.2)
        cell(2.6, -.4, 4.4, 5.6, 3.4)
        for i in range(3):  # a pigeon loft, which is most of the family income
            for j in range(4):
                s.bit(-3.6 + j * 1.05, -3.42, 4.4 + i * .5, .3, .12, .26, NIGHT)
        s.spin(-3, 1.4, 6.2, [(1.1, 0), (1.05, 1), (.8, 2), (.4, 2.8), (0, 3)], '#f6ead0', 12)
    front, dx = -3.42, (-1.6, 1.2, 2.6)[kind]
    fy = (-3.44, -3.44, -3.34)[kind]
    s.block(dx, fy, 0, 1.7, .3, 2.7, '#f6ead0', .05)
    s.block(dx, fy - .16, 0, 1.2, .1, 2.3, trim, 0)
    s.round.append(ball((dx, fy - .1, 2.4), (.6, .14, .5), mat(trim), seg=10))
    for x, z in (((-3.8, 1.3), (.6, 1.3)), ((-3, 1.3), (3.6, 1.3)), ((-3.2, 1.3), (-1, 1.3)))[kind]:
        s.window(x, fy + .02, z, .8, 1.1, 0, lit=rnd.random() < .7, arch=True, frame=trim)
    for x, y, z, t in (((3.4, -1.46, 3.4, 0), (5.36, 1, 3.2, math.pi / 2), (-1.6, 3.4, 1.2, math.pi)), ((-2.2, -1.56, 4.1, 0), (4.6, 0, 1.2, math.pi / 2), (0, 3.4, 1.2, math.pi)), ((4.86, -.4, 1.2, math.pi / 2), (-2, 3.4, 3.6, math.pi), (-4.8, 0, 3.4, -math.pi / 2)))[kind]:
        s.window(x, y, z, .8, 1.2, t, lit=rnd.random() < .5, arch=True, frame=trim)
    x, y, z = ((3.4, 1, 6), (2.4, 1.6, 4.4), (2.6, .4, 3.9))[kind]  # a line of washing, a dish, a rug over the edge
    s.log((x - 1.6, y, z - .3), (x - 1.6, y, z + 1.5), .05, '#7a5138')
    s.log((x + 1.6, y, z - .3), (x + 1.6, y, z + 1.5), .05, '#7a5138')
    s.bit(x, y, z + 1.4, 3.2, .03, .03, '#f6ead0')
    for i, c in enumerate((RED, '#f6ead0', TURQ, GOLD)):
        s.bit(x - 1.1 + i * .72, y, z + .6, .55, .04, .8, c)
    s.bit((-3.4, 3.2, 3.4)[kind], fy + .1, (2.6, 2.4, 2.4)[kind], 1.3, .1, 1.5, RED)
    s.bit((-3.4, 3.2, 3.4)[kind], fy + .04, (2.9, 2.7, 2.7)[kind], .8, .1, .9, GOLD)
    for i in range(3):
        s.spin(dx + 1.4 + i * .5, fy - .5 - (i % 2) * .4, 0, [(.18, 0), (.32, .3), (.26, .6), (.13, .74), (.19, .86), (0, .86)], ('#b8623c', '#c97a4c', '#a8522f')[i], 9)
    return s.done()


def dovecote():
    """A pigeon tower. Four hundred tenants, all of them witnesses."""
    s = Lot()
    s.spin(0, 0, 0, [(2.4, 0), (2.3, .6), (1.9, 5), (1.5, 8), (.9, 9.8), (0, 10.4)], '#e3bd8a', 16)
    for j in range(7):
        for i in range(10):
            a, z = (i + j % 2 / 2) / 10 * TAU, 2.2 + j * .95
            r = 2.24 - (z - .6) * .11
            s.bit(math.sin(a) * r, -math.cos(a) * r, z, .28, .24, .3, NIGHT, a)
            if j % 2:
                s.log((math.sin(a) * (r - .2), -math.cos(a) * (r - .2), z - .2), (math.sin(a) * (r + .6), -math.cos(a) * (r + .6), z - .2), .05, '#7a5138') if i % 2 else None
    s.block(0, -2.24, 0, 1.1, .3, 1.8, '#7a5138', 0)
    return s.done()


ALL = dict(pyramid0=lambda: pyramid(44, 27, 20), pyramid1=lambda: pyramid(36, 24, 18, .3, 2), pyramid2=lambda: pyramid(13, 8.4, 9, 0, 3, False), sphinx=sphinx, temple=temple, cliff=cliff, ram=ram, kiosk=kiosk,
           mud0=lambda: mud(0), mud1=lambda: mud(1), mud2=lambda: mud(2), dovecote=dovecote)
