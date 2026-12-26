"""Roswell, New Mexico, the second town: adobe, neon, a retired-airliner yard and the hangar nobody talks about.

Same rules as landmarks.py: fronts face -Y, Z up, game units, standing on z = 0, and under the height
the saucer flies at unless the game lists it as something to steer round.
"""
import random
from kit import *
from landmarks import CREAM, LIT, SHADE, Set, low
from planes import loft, slab

MUD, MUD2, WOODY, TURQ = '#cf9a6a', '#dcae7e', '#6b4630', '#2f8f8c'
ROCK = ('#a5522f', '#c06a3e', '#d18a55', '#b45f38', '#dca36c', '#9c4c2c')


class Lot(Set):
    def neon(self, x, y, z, w, d, h, c, turn=0):
        o = self.block(x, y, z, w, d, h, c, 0, turn)
        o.data.materials.clear()
        o.data.materials.append(mat(c, glow=1.1))

    def bulb(self, p, r, c, seg=8):
        self.round.append(ball(p, r, mat(c, glow=1.1), seg=seg))

    def mud(self, x, y, z, w, d, h, c=MUD, r=.32, turn=0):
        """A hand-smoothed adobe block."""
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.data.transform(Matrix.LocRotScale(V((x, y, z + h / 2)), Euler((0, 0, turn)), None) @ Matrix.Diagonal((w, d, h, 1)))
        o.data.materials.append(mat(c))
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = min(r, w * .3, d * .3, h * .3), 3
        o = apply(o)
        for p in o.data.polygons:
            p.use_smooth = True
        self.round.append(o)

    def log(self, p, q, r=.14, c=WOODY):
        p, q = V(p), V(q)
        o = lathe([(0, 0), (r, 0), (r, 1), (0, 1)], mat(c), sub=0, seg=7)
        o.data.transform(Matrix.Translation(p) @ (q - p).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (q - p).length, 1)))
        self.flat.append(o)

    def sheet(self, prof, y0, y1, c, cap=True):
        """Run an (x, z) outline from y0 to y1."""
        n = len(prof)
        vs = [(x, y, z) for y in (y0, y1) for x, z in prof]
        fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + ([tuple(range(n))[::-1], tuple(range(n, 2 * n))] if cap else [])
        me = bpy.data.meshes.new('sheet')
        me.from_pydata(vs, [], fs)
        o = _solid(me, c)
        self.flat.append(o)
        return o


def _solid(me, c):
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    me.materials.append(mat(c))
    o = bpy.data.objects.new('solid', me)
    bpy.context.collection.objects.link(o)
    return o


def disc(s, at, tilt, r, c='#b9c4ca', dome='#8fe0f0', k=1.0, lights='#8dff9a'):
    """A little flying saucer."""
    m = Matrix.LocRotScale(V(at), Euler(tilt), None)
    top = lathe([(0, .2), (r * .42, .2), (r * .62, .13), (r * .93, .02), (r, -.04), (r * .93, -.12), (r * .55, -.27), (0, -.3)] if r < 2 else [(0, .9), (r * .4, .85), (r * .62, .6), (r * .93, .12), (r, -.05), (r * .93, -.3), (r * .55, -.85), (0, -1)], mat(c, rough=.3), sub=0, seg=32)
    top.data.transform(m)
    s.round.append(top)
    h = .2 if r < 2 else .8
    d = ball((0, 0, h), (r * .38, r * .38, r * .36), mat(dome, rough=.1), seg=20)
    d.data.transform(m)
    s.round.append(d)
    for i in range(10):
        a = i / 10 * math.tau
        s.bulb(m @ V((math.cos(a) * r * .8, math.sin(a) * r * .8, h * .55)), r * .055, lights)


def museum():
    """The UFO museum, in the old picture house: a stepped front, a lit marquee and a saucer stuck in the roof."""
    s, W, T = Lot(), '#ead9b6', '#cdb88e'
    s.block(0, 0, 0, 21, 13.4, .4, SHADE)
    s.block(0, .6, .4, 19.4, 11.4, 5.4, W)
    s.block(0, .6, 5.8, 20, 12, .35, CREAM, .05)
    s.block(0, .8, 6.0, 18.4, 10.4, .3, '#8d8274', 0)
    s.block(0, -4.9, 5.8, 13, 1.1, 1.3, W)
    s.block(0, -4.9, 7.1, 8.4, 1.1, .9, W)
    s.block(0, -4.9, 8.0, 3.2, 1.1, .5, TURQ)
    for q in (-1, 1):
        for i, (x, h) in enumerate(((6.3, 6.6), (4.05, 7.7), (1.45, 8.3))):
            s.block(q * x, -5.5, 3.9, .32, .3, h - 3.9, TURQ, 0)
            s.neon(q * (x - .3), -5.5, 4.4, .1, .14, h - 4.6, ('#6fe8ff', '#8dff9a', '#ff7ab8')[i])
        s.block(q * 7.9, -5.25, .4, 3.2, .3, 1, TURQ, .04)
        s.window(q * 7.9, -5.12, 1.7, 2.6, 2.3, lit=True, frame=TURQ)
        s.window(q * 4.4, -5.12, .9, 1.5, 2.3, lit=q > 0, frame='#c8402c')
        for i in range(3):
            s.window(q * 9.72, -2.6 + i * 3, 2, 1.2, 1.9, q * math.pi / 2, lit=i != 1, frame=T)
    s.block(0, -6.9, 3.5, 11.6, 3.6, 1.5, CREAM, .06)
    for z in (3.4, 4.95):
        s.block(0, -6.9, z, 12, 4, .2, '#c8402c', .04)
    s.neon(0, -6.9, 3.34, 11, 3.2, .06, LIT)
    for i in range(16):
        s.bulb((-5.7 + i * .76, -8.95, 3.5), .12, '#fff0b8', 6)
    s.block(0, -5.3, .4, 5, .3, 3, '#7a2f28', .04)
    for q in (-1, 1):
        s.neon(q * 1.75, -5.5, .5, 1.1, .1, 2.6, LIT)
    s.spin(0, -6.1, .4, [(0, 0), (.85, 0), (.85, 1.1), (0, 1.1)], TURQ, 16)
    o = lathe([(0, 0), (.78, 0), (.78, 1.1), (0, 1.1)], mat(LIT, glow=1.1), (0, -6.1, 1.5), sub=0, seg=16)
    s.round.append(o)
    s.spin(0, -6.1, 2.6, [(0, 0), (1, 0), (1, .16), (0, .3)], '#c8402c', 16)
    disc(s, (5.6, 1.6, 7.0), (.38, -.42, 0), 2.6)
    for a, l in ((.3, 1.1), (1.6, .9), (2.7, 1.2), (4.0, 1), (5.2, 1.1)):
        s.block(5.6 + math.cos(a) * 2.2, 1.6 + math.sin(a) * 2, 6.2, l, .5, .22, '#6d6358', 0, a)
    s.block(-5.5, 2.2, 6.2, 2.4, 1.8, 1, '#9aa8a8', .05)
    s.spin(-5.5, 2.2, 7.2, [(0, 0), (.6, 0), (.6, .1), (0, .1)], '#54636b', 14)
    return s.done()


def courthouse():
    s, W, G = Lot(), '#d9bb86', '#4fa08a'
    s.block(0, 0, 0, 24, 13, .7, SHADE, .06)

    def mass(x, y, w, d, h):
        s.block(x, y, .7, w, d, h, W)
        s.block(x, y, .7 + h * .5, w + .16, d + .16, .14, CREAM, 0)
        s.block(x, y, .7 + h, w + .5, d + .5, .3, CREAM, .05)
        s.block(x, y, 1 + h, w - .3, d - .3, .35, '#a08a70', 0)
    mass(0, .4, 11.6, 10, 5.2)
    for q in (-1, 1):
        mass(q * 8.4, .4, 5.4, 8.4, 4.4)
        for f in (0, 1):
            for i in range(3):
                s.window(q * 8.4 + (i - 1) * 1.6, -3.86, 1.2 + f * 2.2, .85, 1.45, lit=(i + f + q) % 3 != 0, arch=not f, frame=CREAM)
                s.window(q * 11.16, -2 + i * 2.3, 1.2 + f * 2.2, .85, 1.45, q * math.pi / 2, lit=(i + f) % 2 == 0, frame=CREAM)
    s.steps(0, -9.4, 0, 8.6, 5, .14, .62)
    for i in range(6):
        s.column((i - 2.5) * 1.5, -6.0, .7, 4.5, .27)
    s.block(0, -5.6, 5.2, 8.8, 1.9, .55, CREAM, .05)
    s.gable(0, -5.5, 5.75, 9.1, 1.5, 2)
    s.neon(0, -4.68, .7, 1.7, .12, 2.9, LIT)
    for i in (-2, -1, 1, 2):
        s.window(i * 1.5, -4.62, 1.2, .8, 1.7, lit=i != 1, arch=True)
    s.spin(0, .4, 6.2, [(0, 0), (3.5, 0), (3.5, .6), (3, .6), (3, 2.1), (3.3, 2.15), (3.3, 2.4), (0, 2.4)], W, 8)
    for i in range(8):
        a = (i + .5) / 8 * math.tau
        s.window(math.sin(a) * 2.8, .4 - math.cos(a) * 2.8, 7, .8, 1.05, a, lit=i % 3 != 1, frame=CREAM)
    D = [(3.1, 0), (3.0, .7), (2.6, 1.5), (1.9, 2.2), (.9, 2.65)]
    s.spin(0, .4, 8.6, [(0, 0)] + D + [(0, 2.7)], G, 32)
    for i in range(8):
        a = i / 8 * math.tau
        s.ribbon([(math.sin(a) * r, .4 - math.cos(a) * r, 8.6 + h) for r, h in D], .2, (math.sin(a), -math.cos(a), .3), '#79c4ac')
    s.spin(0, .4, 11.2, [(0, 0), (.7, 0), (.7, .15), (.42, .2), (.42, .9), (.6, .95), (.3, 1.4), (0, 1.8)], CREAM, 14)
    return s.done()


def hangar():
    """Number 84. The doors never quite shut."""
    s, R = Lot(), '#8e9c98'
    arc = lambda k, z0=0: [(-11 * k, z0)] + [(-math.cos(a) * 11 * k, 2.4 + math.sin(a) * 5.4 * k) for a in [i / 18 * math.pi for i in range(19)]] + [(11 * k, z0)]
    s.sheet(arc(1), -11, 13, R)
    for i in range(9):
        s.sheet(arc(1.018), -11 + i * 2.93, -10.55 + i * 2.93, '#a9b6b1' if i % 2 else '#7b8985')
    s.sheet(arc(1.03), -11.5, -10.9, '#5d6a45')
    # inside: a bright bay between doors left open a crack
    s.neon(0, -11.52, .1, 3.4, .1, 5.2, '#c9ffd2')
    for q in (-1, 1):
        for i in range(2):
            x = q * (3.5 + i * 3.6)
            s.block(x, -11.7 - i * .12, .1, 3.5, .22, (5.5, 4.4)[i], '#6d7c62', .03)
            for k in range(4):
                s.block(x - 1.3 + k * .87, -11.86 - i * .12, .3, .12, .1, (5.1, 4)[i], '#56644c', 0)
        s.block(q * 5.3, -12.05, 1.5, 5, .1, .5, '#e8b93c', 0)
        for k in range(4):
            s.block(q * 5.3 - 1.9 + k * 1.25, -12.1, 1.5, .55, .1, .5, '#23292d', 0)
        s.spin(q * 6.5, 2, 7.0, [(0, 0), (.5, 0), (.5, .6), (.8, .65), (.8, .9), (0, 1.1)], '#6b787b', 12)
        for i in range(4):
            s.window(q * 11.1, -7 + i * 5, 1.5, 1.9, 1.2, q * math.pi / 2, lit=i == 1, frame='#5d6a45')
    s.block(0, -11.9, 5.7, 14, .4, .35, '#4b5840', 0)
    s.block(0, -11.62, 6.05, 5.2, .2, 1.3, '#4b5840', .04)
    s.block(12.4, 3, 0, 3, 7, 2.8, '#9c9f86', .06)
    s.block(12.5, 3, 2.8, 3.5, 7.4, .25, '#5d6a45', .04)
    return s.done()


def airliner():
    """Retired, sun-bleached, one engine short."""
    s, P, D = Lot(), mat('#e3e1d6', rough=.4), mat('#59656a')
    Z = 2.75
    s.round.append(loft([(-11.4, Z - .35, .05, .05, 2), (-11.1, Z - .3, .5, .45, 2), (-10.3, Z - .15, 1.0, .95, 2), (-9, Z, 1.38, 1.35, 2), (-7.6, Z + .03, 1.5, 1.5, 2), (5, Z + .03, 1.5, 1.5, 2), (8, Z + .4, 1.1, 1.1, 2), (10.4, Z + .85, .5, .55, 2), (11.6, Z + 1.05, .12, .18, 2)], P, 24))
    for c, z, h in (('#c8402c', .28, .26), ('#d9a13a', .0, .16)):
        for q in (-1, 1):
            s.block(q * 1.47, -1.6, Z + z - .1, .12, 14, h, c, 0)
    for q in (-1, 1):
        for i in range(17):
            if i != 6:
                s.bit(q * 1.45, -8 + i * .82, Z + .62, .16, .34, .42, '#2c4656')
        s.block(q * .42, -10.05, Z + .42, .7, .5, .46, '#22343d', .04, q * .4)
        f = q < 0
        s.flat.append(slab([(1.1, -3.4), (10.6, 2.4), (10.6, 3.5), (1.1, 1.2)], .3, P, (0, 0, Z - .7), (0, -.05 * q, 0), bevel=.08, flip=f))
        s.flat.append(slab([(.3, 8.4), (4.2, 10.6), (4.2, 11.5), (.3, 10.8)], .18, P, (0, 0, Z + 1.0), bevel=.05, flip=f))
        s.block(q * 4.1, -1.9, .5, .5, .5, 1.6, '#7b878b', 0)
        for w in (-.4, .4):
            s.round.append(ball((q * 2.6, .4 + w, .5), (.3, .5, .5), D, seg=14))
    x = -4.4
    for x, whole in ((-4.4, True), (4.4, False)):
        s.round.append(lathe([(.45, 0), (.72, .05), (.8, .5), (.74, 2.1), (.5, 2.8), (.3, 2.8), (.3, .5)] if whole else [(.3, .4), (.34, 1.8), (.2, 2.4), (0, 2.4), (0, .4)], mat('#c9cdc6' if whole else '#8a5a3c'), (x, -2.9, Z - 1.35), (-math.pi / 2, 0, 0), sub=0, seg=18))
    fin = slab([(.6, 6.6), (1.4, 7.6), (4.4, 10.2), (4.4, 11.7), (.6, 11.2)], .24, mat('#c8402c'), (0, 0, Z), (0, -math.pi / 2, 0), bevel=.05)
    s.flat.append(fin)
    s.flat.append(slab([(3.0, 9.0), (3.6, 9.55), (3.6, 11.58), (3.0, 11.45)], .28, mat('#d9a13a'), (0, 0, Z), (0, -math.pi / 2, 0), bevel=.03))
    s.block(0, -8.2, 0, .3, .3, 1.5, '#7b878b', 0)
    s.round.append(ball((0, -8.2, .4), (.2, .4, .4), D, seg=14))
    s.block(1.52, -7.4, Z - .8, .1, .95, 1.75, '#22343d', 0)
    return s.done()


def diner():
    """The saucer diner: glass all round, neon rim."""
    s = Lot()
    s.spin(0, 0, 0, [(0, 0), (6.9, 0), (6.7, .35), (0, .35)], SHADE, 40)
    s.spin(0, 0, .35, [(0, 0), (6.1, 0), (6.2, 1), (0, 1)], '#c8402c', 40)
    s.spin(0, 0, 1.3, [(0, 0), (6.28, 0), (6.28, .16), (0, .16)], CREAM, 40)
    s.round.append(lathe([(0, 0), (5.9, 0), (6.1, 1.7), (0, 1.7)], mat(LIT, glow=1.1), (0, 0, 1.45), sub=0, seg=40))
    for i in range(24):
        a = i / 24 * math.tau
        s.bit(math.sin(a) * 6.06, -math.cos(a) * 6.06, 1.45, .14, .14, 1.7, '#dfe6e4', a)
    s.spin(0, 0, 3.1, [(0, 0), (6.2, 0), (8.7, .55), (9, .85), (8.7, 1.1), (5.6, 1.75), (3.6, 2.0), (0, 2.0)], '#b9c6cb', 48)
    s.spin(0, 0, 3.86, [(8.3, 0), (9.05, .0), (9.05, .2), (8.3, .2)], '#c8402c', 48)
    for i in range(24):
        a = i / 24 * math.tau
        s.bulb((math.sin(a) * 9.0, -math.cos(a) * 9.0, 3.72), .17, ('#8dff9a', '#ff7ab8', '#6fe8ff')[i % 3])
    for i in range(16):
        a = i / 16 * math.tau
        s.ribbon([(math.sin(a) * r, -math.cos(a) * r, 3.1 + h) for r, h in ((8.7, 1.1), (7.2, 1.42), (5.6, 1.75), (3.6, 2.0))], .16, (math.sin(a) * .2, -math.cos(a) * .2, 1), '#8d9ca3')
        b = a + math.pi / 16
        s.bulb((math.sin(b) * 6.9, -math.cos(b) * 6.9, 4.62), .2, '#ffe9a8' if i % 2 else '#ff7ab8')
    s.spin(0, 0, 4.78, [(5.2, 0), (5.7, -.06), (5.7, .12), (5.2, .16)], TURQ, 40)
    s.spin(0, 0, 5.0, [(0, 0), (3.5, 0), (3.5, .25), (3.2, .3), (0, .3)], '#c8402c', 32)
    s.round.append(lathe([(0, 0), (3.1, 0), (2.9, .9), (2.1, 1.75), (1.1, 2.2), (0, 2.3)], mat('#79cfc0', rough=.2), (0, 0, 5.25), sub=0, seg=28))
    for i in range(8):
        a = i / 8 * math.tau
        s.ribbon([(math.sin(a) * r, -math.cos(a) * r, 5.25 + h) for r, h in ((3.1, 0), (2.9, .9), (2.1, 1.75), (1.1, 2.2))], .14, (math.sin(a), -math.cos(a), .4), '#dfe6e4')
    s.log((0, 0, 7.4), (0, 0, 8.6), .07, '#dfe6e4')
    s.bulb((0, 0, 8.65), .2, '#ff5a3c')
    s.block(0, -6.6, 0, 3, 2.4, .35, SHADE, .05)
    s.block(0, -6.1, .35, 2.2, .9, 2.75, '#dfe6e4', .06)
    s.neon(0, -6.6, .5, 1.5, .1, 2.3, LIT)
    return s.done()


def _portal(s, x, y, w, d, h, c=MUD2):
    """A covered porch on log posts."""
    n = max(2, round(w / 2.4))
    s.block(x, y - d / 2, h, w, d, .26, '#8a5a3c', .04)
    s.log((x - w / 2 - .2, y - d + .15, h - .08), (x + w / 2 + .2, y - d + .15, h - .08), .16)
    for i in range(n + 1):
        px = x - w / 2 + .2 + (w - .4) * i / n
        s.log((px, y - d + .15, 0), (px, y - d + .15, h - .1), .15)
        s.block(px, y - d + .15, h - .46, .9, .26, .22, WOODY, .05)


def _vigas(s, x, y, z, w, n):
    for i in range(n):
        px = x - w / 2 + (i + .5) * w / n
        s.log((px, y + .3, z), (px, y - .55, z), .13)


def _vigas_back(s, x, y, z, w, n):
    for i in range(n):
        px = x - w / 2 + (i + .5) * w / n
        s.log((px, y - .3, z), (px, y + .55, z), .13)


def _chile(s, x, y, z):
    rnd = random.Random(4)
    for i in range(12):
        s.round.append(ball((x + rnd.uniform(-.1, .1), y - rnd.uniform(0, .08), z - i * .075), (.075, .07, .13), mat('#b8281e', rough=.35), (0, rnd.uniform(-.5, .5), 0), seg=6))


def adobe1():
    s = Lot()
    s.mud(-1.2, .4, -.3, 8.6, 7, 4.1)
    s.mud(4.1, -.2, -.3, 4.6, 5.6, 3.3, MUD2)
    s.mud(-2.6, 1.2, 3.3, 4.6, 4.6, 2.5, MUD2)
    s.block(-1.2, .4, 3.5, 7.7, 6.1, .34, '#a97a54', 0)
    s.block(4.1, -.2, 2.72, 3.7, 4.7, .32, '#a97a54', 0)
    s.block(-2.6, 1.2, 5.5, 3.7, 3.7, .32, '#b58460', 0)
    _vigas(s, -1.2, -3.1, 3.2, 7.4, 7)
    _vigas(s, 4.1, -3, 2.45, 3.6, 4)
    _vigas(s, -2.6, -1.1, 5.0, 3.6, 4)
    s.block(.6, -3.14, 0, 1.5, .16, 2.5, WOODY, .03)
    s.block(.6, -3.22, 0, 1.15, .12, 2.2, TURQ, .02)
    for x, l in ((-3.4, 1), (4.1, 1)):
        s.window(x, -3.06 if x < 0 else -2.96, 1.15, 1.15, 1.2, lit=bool(l), frame='#3f9aa0')
    s.window(-2.6, -1.06, 4.1, .9, .9, lit=False, frame='#3f9aa0')
    s.window(-5.46, .8, 1.2, 1, 1.1, -math.pi / 2, lit=True, frame='#3f9aa0')
    s.window(6.36, 0, 1.1, 1, 1.1, math.pi / 2, lit=False, frame='#3f9aa0')
    for q in (-1, 1):  # a ladder to the roof
        s.log((1.9 + q * .3, -3.7, 0), (1.9 + q * .3, -2.7, 4.6), .06, '#a97842')
    for i in range(7):
        s.log((1.55, -3.6 + i * .14, .5 + i * .6), (2.25, -3.6 + i * .14, .5 + i * .6), .045, '#a97842')
    s.mud(5, 1.4, 2.8, .9, .9, 1.7, MUD, .2)
    # the back, which is what you see from across the street
    PI = math.pi
    _vigas_back(s, -1.2, 3.9, 3.2, 7.4, 7)
    _vigas_back(s, 4.1, 2.6, 2.45, 3.6, 4)
    s.block(-1.4, 3.92, 0, 1.4, .16, 2.4, WOODY, .03)
    s.block(-1.4, 4.0, 0, 1.05, .12, 2.1, '#c8552c', .02)
    s.window(-3.7, 3.9, 1.1, 1.2, 1.2, PI, lit=True, frame='#3f9aa0')
    s.window(1.1, 3.9, 1.1, 1.2, 1.2, PI, lit=False, frame='#3f9aa0')
    s.window(4.2, 2.6, 1.05, 1.2, 1.15, PI, lit=True, frame='#3f9aa0')
    s.window(-2.6, 3.5, 4.1, 1, .95, PI, lit=True, frame='#3f9aa0')
    s.window(-.3, 1.2, 4.1, .9, .9, PI / 2, lit=False, frame='#3f9aa0')
    s.block(-1.4, 5.1, 0, 3.4, 2.2, .2, '#b5764c', .04)
    _chile(s, -.45, 4.05, 2.4)
    _chile(s, -.45, -3.2, 2.5)
    return s.done()


def adobe2():
    s = Lot()
    s.mud(0, 1.4, -.3, 11, 5, 3.9, MUD2)
    s.mud(-4, -1.6, -.3, 3.8, 4.6, 4.8)
    s.block(0, 1.4, 3.3, 10.1, 4.1, .34, '#a97a54', 0)
    s.block(-4, -1.6, 4.2, 2.9, 3.7, .32, '#a97a54', 0)
    _vigas(s, -4, -3.9, 3.95, 2.8, 3)
    _portal(s, 1.7, -1.1, 7.2, 2.3, 2.6)
    _vigas(s, 1.8, -1.1, 3.2, 7, 6)
    s.block(1.2, -1.16, 0, 1.4, .16, 2.4, WOODY, .03)
    s.block(1.2, -1.24, 0, 1.05, .12, 2.1, '#c8552c', .02)
    s.window(3.7, -1.12, 1.05, 1.2, 1.15, lit=True, frame='#3f9aa0')
    s.window(-4, -3.92, 1.3, 1.1, 1.4, lit=True, arch=True, frame='#3f9aa0')
    s.window(5.52, 1.6, 1.1, 1, 1.1, math.pi / 2, lit=True, frame='#3f9aa0')
    s.window(-5.94, -1, 1.2, .9, 1.2, -math.pi / 2, lit=False, frame='#3f9aa0')
    s.mud(4.2, 2.4, 3.2, .9, .9, 1.6, MUD, .2)
    _chile(s, 2.5, -1.25, 2.35)
    s.mud(-6.4, -5, 0, .5, 3.4, 1.2, MUD, .18)
    _vigas_back(s, 0, 3.9, 3.0, 10, 8)
    s.block(-2.6, 3.92, 0, 1.4, .16, 2.3, WOODY, .03)
    s.block(-2.6, 4.0, 0, 1.05, .12, 2.0, TURQ, .02)
    for x, l in ((-4.6, False), (.2, True), (3.6, True)):
        s.window(x, 3.9, 1.05, 1.25, 1.15, math.pi, lit=l, frame='#3f9aa0')
    s.block(1.9, 5.0, 2.5, 5.6, 2.2, .16, '#8a5a3c', .03)
    for x in (-.7, 4.5):
        s.log((x, 5.9, 0), (x, 5.9, 2.5), .12)
    s.block(1.9, 4.6, .4, 2.2, .6, .12, WOODY, .03)
    for x in (1, 2.8):
        s.block(x, 4.6, 0, .14, .5, .42, WOODY, 0)
    s.spin(5.8, -3.8, 0, [(0, 0), (.3, 0), (.55, .5), (.5, .85), (.3, 1.05), (.36, 1.2), (0, 1.2)], '#b5654c', 12)
    return s.done()


def motel():
    """Two wings of doors round a car park, with the office on the end."""
    s = Lot()
    cols = ('#e0762c', TURQ, '#d9a13a', '#c8402c')

    def wing(x, y, n, turn):
        f = lambda a, b: (x + a * math.cos(turn) - b * math.sin(turn), y + a * math.sin(turn) + b * math.cos(turn))
        L = n * 3.5
        s.block(x, y, 0, L if not turn else 6.2, 6.2 if not turn else L, .25, SHADE, 0)
        s.block(*f(0, .5), .2, L - .2, 5, 3.0, '#f0e2c4', .06, turn)
        s.block(*f(0, .1), 3.2, L + .5, 6.4, .34, TURQ, .05, turn)
        s.block(*f(0, .1), 3.5, L - .1, 5.8, .14, '#c9bda4', 0, turn)
        s.neon(*f(0, -3.13), 3.28, L + .3, .08, .12, '#ff7ab8', turn)
        for i in range(n):
            a = (i - (n - 1) / 2) * 3.5
            s.block(*f(a - .8, -2.06), .25, 1.35, .12, 2.4, CREAM, 0, turn)
            s.block(*f(a - .8, -2.14), .25, 1.05, .12, 2.15, cols[i % 4], 0, turn)
            s.window(*f(a + .75, -2.02), 1, 1.3, 1.25, turn, lit=i % 3 != 1, frame=CREAM)
            s.log((*f(a - 1.75, -2.9), .2), (*f(a - 1.75, -2.9), 3.25), .08, CREAM)
            s.block(*f(a, .8), 3.6, 1.1, .8, .5, '#9aa8a8', 0, turn)
        s.log((*f(L / 2, -2.9), .2), (*f(L / 2, -2.9), 3.25), .08, CREAM)
    wing(0, 5, 6, 0)
    wing(-10.4, -5.2, 4, math.pi / 2)
    s.block(11.6, 2, 0, 5.4, 6.6, 4.2, '#e0762c', .06)
    s.block(11.6, 2, 4.2, 6.4, 7.6, .35, CREAM, .05, .0)
    s.neon(11.6, -1.36, .8, 3.8, .08, 2.4, LIT)
    for x in (-1.9, -.65, .65, 1.9):
        s.block(11.6 + x, -1.42, .8, .1, .08, 2.4, CREAM, 0)
    return s.done()


def airstream():
    s, A = Lot(), mat('#c6d0d4', rough=.25)
    s.round.append(loft([(-3.3, 1.75, .3, .35, 2.4), (-3.1, 1.75, .85, .8, 2.6), (-2.5, 1.75, 1.22, 1.15, 3), (-1.6, 1.75, 1.3, 1.25, 3.2), (2, 1.75, 1.3, 1.25, 3.2), (2.8, 1.75, 1.18, 1.12, 3), (3.25, 1.75, .8, .8, 2.6), (3.4, 1.75, .3, .35, 2.4)], A, 24))
    for y in (-2.3, -.8, .8, 2.3):
        s.block(0, y, 1.72, 2.66, .05, .06, '#8d9aa0', 0)
    s.block(1.3, .6, .75, .08, .8, 1.75, '#aab6bb', 0)
    for y, l in ((-1.2, 1), (2.0, 1)):
        s.neon(1.28, y, 1.65, .1, 1.0, .62, LIT)
        s.neon(-1.28, y, 1.65, .1, 1.0, .62, LIT)
    for q in (-1, 1):
        s.round.append(ball((q * 1.1, .2, .42), (.16, .42, .42), mat('#22282b'), seg=14))
    s.block(0, 3.7, .5, .2, 1.4, .14, '#59656a', 0)
    for i in range(5):
        s.block(2.2, -1.1 + i * .55, 2.5, 1.9, .54, .07, '#e0762c' if i % 2 else CREAM, 0)
    for y in (-1.3, 1.3):
        s.log((3.1, y, 0), (3.1, y, 2.5), .04, '#dfe6e4')
    s.spin(-.4, -1.4, 2.95, [(0, 0), (.3, 0), (.3, .22), (0, .28)], '#8d9aa0', 10)
    return s.done()


def _strata(s, x, y, r, h, seed, n=22, squash=.75, z=-.5):
    """A stack of worn rock shelves."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, math.tau) for _ in range(4)]
    wob = lambda a, k: 1 + .16 * math.sin(a * 2 + ph[0]) + .1 * math.sin(a * 3 + ph[1]) + .06 * math.sin(a * 7 + ph[2] + k * .4)
    k, zz = 0, z
    while zz < h:
        t = (zz - z) / (h - z)
        step = min(h - zz, h * rnd.uniform(.08, .19))
        rr = r * (1.25 - .9 * min(t * 2.2, .42)) * (1 - .06 * t) * (.94 if k % 2 else 1.03)
        top = rr * .97
        vs = []
        for q, rad in ((0, rr), (1, top)):
            for i in range(n):
                a = i / n * math.tau
                m = rad * wob(a, k) * (1 + rnd.uniform(-.025, .025))
                vs.append((x + math.cos(a) * m, y + math.sin(a) * m * squash, zz + q * step))
        me = bpy.data.meshes.new('rock')
        me.from_pydata(vs, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
        s.flat.append(_solid(me, ROCK[k % 6]))
        zz += step
        k += 1


def mesa1():
    s = Lot()
    _strata(s, 0, 0, 15, 15, 3, 30)
    _strata(s, 20, 3, 5, 10, 8, 16)
    _strata(s, -19, 5, 7, 7, 5, 18)
    return s.done()


def mesa2():
    s = Lot()
    _strata(s, 0, 0, 7, 21, 11, 20, .9)
    _strata(s, 12, 4, 4.4, 15, 14, 16, .9)
    _strata(s, -13, 3, 8, 6, 17, 20)
    return s.done()


def hoodoo():
    s = Lot()
    _strata(s, 0, 0, 2.6, 2.2, 21, 14, .9)
    _strata(s, 0, 0, 1.0, 5.2, 23, 10, .95)
    _strata(s, .1, 0, 1.9, 7.2, 27, 12, .9, 5.1)
    _strata(s, 3.4, 1.4, 1.6, 1.4, 31, 10)
    return s.done()


def arch():
    """A natural window in the sandstone."""
    s, prev = Lot(), None
    rnd = random.Random(9)
    for i in range(17):
        t = i / 16
        a = t * math.pi
        w = 2.5 - 1.2 * math.sin(a) + rnd.uniform(-.2, .2)
        x, z = -math.cos(a) * 5.4, -.4 + math.sin(a) ** .8 * 5.6
        o = s.block(x, rnd.uniform(-.15, .15), z - w * .1, 1.7 + w * .25, w, 1.5, ROCK[(int(z * 1.4)) % 6], .25, rnd.uniform(-.25, .25))
    _strata(s, -6.6, 0, 3, 2.4, 41, 14)
    _strata(s, 6.8, .4, 2.6, 1.7, 43, 14)
    return s.done()


def wreck():
    """Somebody's cousin parked badly: one edge dug in, the other in the air, lid off."""
    s = Lot()
    m = Matrix.LocRotScale(V((0, 0, 1.75)), Euler((.1, .5, .15)), None)

    def put(o, tris=0):
        if tris:
            o = low(o, tris)
        o.data.transform(m)
        s.round.append(o)
    hull, dark, trim = mat('#aeb9bd', rough=.3), mat('#222c30'), mat('#7d8a90', rough=.35)
    put(lathe([(1.7, .75), (2.7, .66), (4.9, .2), (5.35, 0), (4.9, -.28), (3.2, -.8), (0, -1.0)], hull, sub=0, seg=48))
    put(lathe([(3.5, .56), (3.62, .6), (3.74, .5)], trim, sub=0, seg=48))
    put(lathe([(5.2, .1), (5.5, .07), (5.5, -.07), (5.2, -.1)], trim, sub=0, seg=48))
    put(lathe([(1.6, .7), (2.0, .72), (2.0, .95), (1.6, 1.0), (1.6, .7)], mat('#dfe6e4', rough=.3), sub=0, seg=36))
    put(lathe([(0, .56), (1.72, .56), (1.72, .3), (0, .3)][::-1], dark, sub=0, seg=28))
    for q in (-1, 1):  # two empty chairs and a dead console
        put(box((q * .55, .35, .75), (.7, .6, .3), mat('#7a3f2c'), bevel=.1), 120)
        put(box((q * .55, .72, 1.2), (.7, .2, .9), mat('#7a3f2c'), bevel=.1), 120)
        put(ball((q * .45, -.75, 1.02), .11, mat(('#ffd65c', '#ff5a3c')[q > 0], glow=1.1), seg=8))
    put(box((0, -.85, .8), (2, .5, .4), trim, (.3, 0, 0), .08), 120)
    for i in range(7):  # the frame that held the glass
        a = i / 7 * math.tau + .2
        k = (1.25, .5, .9, 1.35, .35, .75, 1.1)[i]
        put(tube([(math.cos(a) * 1.8 * math.cos(b), math.sin(a) * 1.8 * math.cos(b), .95 + math.sin(b) * 1.6) for b in [k * j / 4 for j in range(5)]], .07, trim), 90)
    lid = ball((-6.6, -1.4, .25), (1.7, 1.7, 1.2), mat('#8fe0f0', rough=.1), (.5, -.35, 0), 24)  # and the glass
    s.round.append(lid)
    for i in range(12):
        a = i / 12 * math.tau
        p = (math.cos(a) * 4.3, math.sin(a) * 4.3, .42)
        put(ball(p, .24, mat('#8dff9a', glow=1.1) if i % 4 == 0 else dark, seg=8))
    for a, r, l in ((-.6, 2.9, 1.6), (2.4, 3.0, 1.3)):  # panels torn off, wires out
        put(box((math.cos(a) * r, math.sin(a) * r, .62), (l, 1, .1), dark, (0, .16 * math.cos(a), a), .02), 60)
        for k, c in enumerate(('#c8402c', '#ffd65c', '#3f8fc8')):
            x, y = math.cos(a) * r + (k - 1) * .25, math.sin(a) * r
            put(tube([(x, y, .6), (x + .1, y - .3, 1.0), (x + .3, y - .55, .75 + k * .1)], .045, mat(c)), 60)
    rnd = random.Random(2)
    for i in range(34):  # earth thrown up round the edge that dug in
        a = rnd.uniform(-1.45, 1.45)
        r = 4.7 + rnd.uniform(-.3, 1.2)
        k = 1.25 - .5 * abs(a)
        s.round.append(ball((math.cos(a) * r, math.sin(a) * r, .1), (rnd.uniform(.6, 1.1) * k, rnd.uniform(.5, .9) * k, rnd.uniform(.5, .95) * k), mat(('#9a6238', '#7d4c2c', '#b07544')[i % 3]), seg=8))
    return s.done()


def greeter():
    """The big fibreglass fellow every shop owner wants out front."""
    s, G = Lot(), mat('#7ec850', rough=.35)
    s.block(0, 0, 0, 3.6, 3, .5, SHADE, .06)
    body = [ball((0, 0, 5.75), (1.28, 1.12, 1.15)), ball((0, -.1, 4.95), (.82, .78, .72)), tube([(0, 0, 4.5), (0, 0, 3.7)], [.34, .4]),
            ball((0, 0, 3.0), (.78, .6, .95)), ball((0, 0, 2.2), (.7, .58, .6))]
    for q in (-1, 1):
        body += [tube([(q * .38, 0, 2.1), (q * .46, 0, 1.3), (q * .44, .02, .7)], [.36, .28, .26]), ball((q * .48, -.25, .66), (.34, .6, .22)),
                 tube([(q * .6, 0, 3.55), (q * 1.35, -.2, 3.3), (q * 1.5, -.75, 3.9)], [.27, .22, .2]), ball((q * 1.5, -.82, 4.1), (.28, .22, .3))]
    s.round.append(low(blob(body, G, .07, 5), 2600))
    for q in (-1, 1):
        s.round.append(ball((q * .56, -.88, 5.55), (.42, .22, .6), mat('#14181a', rough=.05), (.15, q * .35, q * -.25), seg=18))
        s.round.append(ball((q * .5 - .1, -1.1, 5.82), (.12, .05, .13), mat('#ffffff', glow=1), seg=8))
    s.round.append(tube([(-.3, -.86, 4.75), (0, -.93, 4.62), (.3, -.86, 4.75)], .05, mat('#3a5f22')))
    s.block(0, -1.0, 3.95, 4.6, .16, .1, '#8a5a3c', 0)
    s.block(0, -1.0, 2.55, 4.4, .14, 1.45, CREAM, 0)
    return s.done()


ALL = dict(ros_museum=museum, ros_court=courthouse, hangar=hangar, airliner=airliner, saucer_diner=diner, adobe1=adobe1, adobe2=adobe2, motel=motel, airstream=airstream, mesa1=mesa1, mesa2=mesa2, hoodoo=hoodoo, arch=arch, wreck=wreck, greeter=greeter)
