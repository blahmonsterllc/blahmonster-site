"""Washington, for the second town. The Capitol follows Gordon Lafler's "He's back?" cartoon.

Fronts face -Y, Z up, game units, standing on z = 0. Everything but the big dome stays under the
height the saucer flies at.
"""
import re
from kit import *
from kit import _new

STONE, CREAM, SHADE, ROOF, LIT, UNLIT = '#ece7da', '#f7f3e8', '#cfc9ba', '#8e9ba3', '#ffcf7d', '#2c4656'
BRICK, SLATE = '#a5503f', '#4f6070'


class Set:
    """A building in pieces: flat work and round work are packed as meshes; columns, windows and
    railings repeat so often that only their places are stored and the page builds them."""

    def __init__(self):
        self.flat, self.round, self.cols, self.wins, self.bits, self.ghost = [], [], [], [], [], []

    def block(self, x, y, z, w, d, h, c=STONE, bevel=.06, turn=0):
        """x, y centre; z the underside."""
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.data.transform(Matrix.LocRotScale(V((x, y, z + h / 2)), Euler((0, 0, turn)), None) @ Matrix.Diagonal((w, d, h, 1)))
        o.data.materials.append(mat(c))
        if bevel:
            b = o.modifiers.new('b', 'BEVEL')
            b.width, b.segments = min(bevel, w * .3, d * .3, h * .3), 1
            o = apply(o)
        self.flat.append(o)
        return o

    def bit(self, x, y, z, w, d, h, c=CREAM, turn=0):
        self.bits.append([round(v, 2) for v in (x, z + h / 2, -y, w, h, d)] + [c, round(turn, 3)])

    def spin(self, x, y, z, prof, c=STONE, seg=32, sub=0):
        self.round.append(lathe(prof, mat(c), (x, y, z), sub=sub, seg=seg))
        return self.round[-1]

    def column(self, x, y, z, h, r=.3, c=CREAM, seg=10):
        self.cols.append([round(v, 2) for v in (x, z, -y, h, r)])
        self.ghost.append(lathe([(0, 0), (r, 0), (r, h), (0, h)], mat(c), (x, y, z), sub=0, seg=6))

    def gable(self, x, y, z, w, h, d, c=STONE, turn=0, inner=SHADE):
        """A triangular pediment, with a sunk face."""
        def tri(w, h, d, dy, c, lift=0):
            vs = [(-w / 2, dy, lift), (w / 2, dy, lift), (0, dy, h + lift), (-w / 2, dy + d, lift), (w / 2, dy + d, lift), (0, dy + d, h + lift)]
            me = bpy.data.meshes.new('tri')
            me.from_pydata(vs, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
            o = _new(me, 'tri', mat(c))
            o.data.transform(Matrix.LocRotScale(V((x, y, z)), Euler((0, 0, turn)), None))
            self.flat.append(o)
        tri(w, h, d, -d / 2, c)
        if inner:
            tri(w * .72, h * .66, .06, -d / 2 - .05, inner, h * .1)

    def window(self, x, y, z, w=.8, h=1.5, turn=0, lit=True, arch=False, frame=CREAM):
        """z is the sill; faces -Y before turning."""
        self.wins.append([round(v, 2) for v in (x, z, -y, w, h)] + [round(turn, 3), int(lit), int(arch), frame])

    def steps(self, x, y, z, w, n, rise, run, c=CREAM):
        """Climb toward +Y; y is the front of the lowest step."""
        for i in range(n):
            self.block(x, y + (n - i) * run / 2 + i * run, z + i * rise, w - i * .02, (n - i) * run, rise, c if i % 2 else SHADE, 0)

    def rail(self, x0, x1, y, z, side=False, gap=.5, h=.55, c=CREAM):
        """Along x, or along y at x = y when side is set."""
        put = (lambda a, zz, w, d, hh: self.bit(y, a, zz, d, w, hh, c)) if side else (lambda a, zz, w, d, hh: self.bit(a, y, zz, w, d, hh, c))
        n = max(2, round((x1 - x0) / gap))
        put((x0 + x1) / 2, z + h, x1 - x0, .2, .12)
        put((x0 + x1) / 2, z, x1 - x0, .2, .1)
        for i in range(n + 1):
            put(x0 + (x1 - x0) * i / n, z + .1, .12, .12, h - .1)

    def ribbon(self, pts, w, out, c=CREAM):
        """A low-cost raised rib along pts, w wide; out is the side it stands out on."""
        side = V((0, 0, 1)).cross(V(out)).normalized() * w / 2
        vs = [V(p) + q for p in pts for q in (-side, V(out) * w * .7, side)]
        fs = [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(len(pts) - 1) for k in (0, 1)]
        me = bpy.data.meshes.new('rib')
        me.from_pydata(vs, [], fs)
        if me.polygons[0].normal.dot(V(out)) < 0:
            me.flip_normals()
        self.round.append(_new(me, 'rib', mat(c)))

    def done(self):
        m = mat(LIT, glow=1.1)
        m.name = LIT

        def tidy(l):
            by = {}
            for o in l:
                by.setdefault(re.sub(r'\.\d+$', '', o.data.materials[0].name), []).append(o)
            out = [join(v) if len(v) > 1 else v[0] for v in by.values()]
            for o in out:  # lamplit panes are their own layer, so lights-out can switch them off
                if o.data.materials[0].name.startswith(LIT):
                    o.data.materials.clear()
                    o.data.materials.append(m)
            return out
        return tidy(self.flat), tidy(self.round), self.ghost, dict(cols=self.cols, wins=self.wins, bits=self.bits)


def low(o, n):
    """Thin a sculpted piece to about n triangles."""
    o.data.calc_loop_triangles()
    m = o.data.materials[0]
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = min(1, n / len(o.data.loop_triangles))
    o = apply(o)
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def capitol():
    s = Set()
    s.block(0, 1, 0, 47, 17, 1.1, SHADE, .12)
    s.block(0, 1, 1.1, 46, 16, .3, CREAM, .05)
    Z = 1.4

    def mass(x, y, w, d, h):
        s.block(x, y, Z, w, d, h)
        s.block(x, y, Z + h * .47, w + .24, d + .24, .16, CREAM, 0)
        s.block(x, y, Z + h, w + .7, d + .7, .3, CREAM, .06)
        s.block(x, y, Z + h + .3, w + .2, d + .2, .5, STONE, .05)
        s.block(x, y, Z + h + .42, w - .8, d - .8, .45, ROOF, .05)
    mass(0, 1, 17, 13, 6)
    for q in (-1, 1):
        mass(q * 12, 1.4, 8, 9, 5.1)
        mass(q * 19.2, .8, 7.4, 13, 5.7)
        for i in range(5):  # links
            for f in (0, 1):
                s.window(q * (9.4 + i * 1.32), -3.14, Z + .55 + f * 2.45, .62, 1.35, lit=(i * 3 + f + q) % 4 != 0, arch=not f)
        s.steps(q * 19.2, -9.4, 0, 7, 5, .28, .5)
        for i in range(6):
            s.column(q * 19.2 + (i - 2.5) * 1.22, -6.7, Z, 5.4, .25)
        s.block(q * 19.2, -6.5, Z + 5.4, 7.6, 1.6, .55, CREAM, .05)
        s.gable(q * 19.2, -6.4, Z + 5.95, 7.9, 1.5, 1.9)
        for i in range(4):
            for f in (0, 1):
                s.window(q * 19.2 + (i - 1.5) * 1.6, -5.74, Z + .5 + f * 2.7, .7, 1.5, lit=(i + f * 2 + q) % 3 != 0)
        for i in range(6):
            for f in (0, 1):
                s.window(q * 22.94, -4.4 + i * 2.1, Z + .5 + f * 2.7, .7, 1.5, q * math.pi / 2, lit=(i + f) % 3 != 1)
    # middle: grand stairs, eight columns, pediment
    s.steps(0, -12.4, 0, 12.5, 8, .175, .62)
    for q in (-1, 1):
        s.block(q * 6.9, -9.2, 0, 1, 5.6, 1.5, STONE, .08)
        s.spin(q * 6.9, -11.2, 1.5, [(0, 0), (.3, 0), (.16, .3), (.42, .5), (.5, .8), (0, .86)], CREAM, 12)
    for i in range(8):
        s.column((i - 3.5) * 1.52, -7.2, Z, 5.7, .29)
    s.block(0, -6.9, Z + 5.7, 12.2, 2.2, .6, CREAM, .06)
    s.gable(0, -6.7, Z + 6.3, 12.8, 2.1, 2.7)
    s.block(0, -5.62, Z, 1.9, .2, 3.3, CREAM, .04)
    s.block(0, -5.76, Z, 1.3, .1, 2.9, LIT, 0)
    for i in (-3, -2, -1, 1, 2, 3):
        s.window(i * 1.62, -5.64, Z + .5, .72, 1.5, lit=i != 2)
    for i in range(-4, 5):
        s.window(i * 1.7, -5.64, Z + 3.5, .72, 1.4, lit=i % 3 != 0)
    # the dome
    z, y = Z + 6.6, 1
    s.spin(0, y, z, [(0, 0), (6.6, 0), (6.6, 1), (6.2, 1.2), (0, 1.2)], STONE, 8)
    s.spin(0, y, z + 1.2, [(0, 0), (5.7, 0), (5.7, .4), (4.5, .4), (4.5, 3.6), (0, 3.6)], STONE, 40)
    for i in range(20):
        a = i / 20 * math.tau
        s.column(math.sin(a) * 5.25, y - math.cos(a) * 5.25, z + 1.6, 3.1, .2, CREAM, 8)
        b = a + math.pi / 20
        s.window(math.sin(b) * 4.5, y - math.cos(b) * 4.5, z + 2, .52, 1.8, b, lit=i % 4 != 2)
    s.spin(0, y, z + 4.7, [(0, 0), (5.7, 0), (5.85, .22), (5.7, .4), (4.7, .45), (4.7, 1.1), (4.3, 1.2), (4.3, 2.4), (4.6, 2.5), (4.6, 2.75), (0, 2.75)], CREAM, 40)
    for i in range(16):
        a = i / 16 * math.tau
        s.window(math.sin(a) * 4.3, y - math.cos(a) * 4.3, z + 6.05, .5, .85, a, lit=i % 3 != 1)
    D = [(4.35, 0), (4.3, .7), (4.05, 1.7), (3.55, 2.8), (2.8, 3.8), (1.9, 4.6), (1.3, 5)]
    s.spin(0, y, z + 7.4, [(0, 0)] + D + [(0, 5)], '#e3e6e2', 40)
    for i in range(16):
        a = (i + .5) / 16 * math.tau
        s.ribbon([(math.sin(a) * r, y - math.cos(a) * r, z + 7.4 + h) for r, h in D], .24, (math.sin(a), -math.cos(a), .3))
        for r, h, k in ((4.2, 1.25, .2), (3.3, 3.2, .16)):
            b = i / 16 * math.tau
            s.round.append(ball((math.sin(b) * r, y - math.cos(b) * r, z + 7.4 + h), (k, k, k * 1.4), mat(UNLIT), seg=8))
    t = z + 12.3
    s.spin(0, y, t, [(0, 0), (1.55, 0), (1.55, .3), (.85, .35), (.85, 1.7), (1.1, 1.75), (1.1, 1.95), (.75, 2.3), (.3, 2.7), (.3, 2.9), (0, 2.9)], CREAM, 20)
    for i in range(8):
        a = i / 8 * math.tau
        s.block(math.sin(a) * .85, y - math.cos(a) * .85, t + .55, .34, .1, .9, LIT, 0, a)
        s.column(math.sin(a + .39) * 1.12, y - math.cos(a + .39) * 1.12, t + .3, 1.45, .09, CREAM, 6)
    s.round.append(low(blob([tube([(0, y, t + 2.85), (0, y, t + 3.5), (0, y, t + 4.05)], [.3, .2, .16]), ball((0, y, t + 4.3), .17), tube([(.12, y - .05, t + 3.95), (.3, y - .16, t + 3.6)], .07), tube([(-.12, y, t + 3.95), (-.32, y - .1, t + 3.5)], .07)], mat('#7f9a8c'), .05, 2), 500))
    return s.done()


def whitehouse():
    s = Set()
    W = '#fbf8ef'
    s.block(0, 0, 0, 28, 11, .5, SHADE, .06)
    s.block(0, 0, .5, 27, 10, 6, W, .06)
    s.block(0, 0, 3.4, 27.3, 10.3, .14, CREAM, 0)
    s.block(0, 0, 6.5, 28, 11, .3, CREAM, .06)
    s.block(0, 0, 6.8, 25.6, 8.6, .4, ROOF, .05)
    s.rail(-13.6, 13.6, -5.2, 6.8)
    s.rail(-13.6, 13.6, 5.2, 6.8)
    for q in (-1, 1):
        s.rail(-5.2, 5.2, q * 13.6, 6.8, True)
        s.block(q * 7.5, .4, 7.1, 1.2, 1.6, 1.2, W, .06)
        s.block(q * 7.5, .4, 8.3, 1.4, 1.8, .16, SHADE, 0)
        for i in range(4):
            x = q * (5.2 + i * 2.35)
            s.window(x, -5.04, 1.05, .95, 1.75, lit=(i + q) % 3 != 0, arch=True)
            s.window(x, -5.04, 4.1, .95, 1.55, lit=(i * 2 + q) % 3 != 1)
        for i in range(4):
            for f in (0, 1):
                s.window(q * 13.54, -3.3 + i * 2.2, 1.05 + f * 3.05, .9, 1.6, q * math.pi / 2, lit=(i + f) % 2 == 0)
    # the round south portico
    P = lambda a, r: (math.sin(a) * r, -5 - math.cos(a) * r * .86)
    disc = lambda z, r, h, c: s.round.append(lathe([(0, 0), (r, 0), (r, h), (0, h)], mat(c), (0, -5, z), warp=lambda v: V((v.x, v.y * .86, v.z)), sub=0, seg=40))
    disc(0, 4.9, .55, SHADE)
    disc(.55, 4.3, 5.95, W)
    disc(6.5, 5.1, .36, CREAM)
    disc(6.86, 4.7, .3, W)
    disc(3.5, 4.85, .16, CREAM)
    for i in range(8):
        a = (i - 3.5) * .42
        x, y = P(a, 4.62)
        s.column(x, y, .55, 5.95, .25, CREAM)
    for i in range(5):
        a = (i - 2) * .52
        x, y = P(a, 4.34)
        s.window(x, y, .95, .85, 1.95, a * .95, lit=i != 1, arch=True)
        s.window(x, y, 4.2, .85, 1.6, a * .95, lit=i != 3)
    for i in range(22):
        a, b = -1.5 + i * 3 / 21, 0
        x, y = P(a, 4.9)
        s.bit(x, y, 7.1, .12, .12, .5)
    s.round.append(low(tube([(*P(-1.5 + i * .15, 4.9), 7.62) for i in range(21)], .09, mat(CREAM)), 420))
    s.bit(0, -1, 7.1, .11, .11, 3.5, '#d9d9d2')
    # flag, mid-wave
    n, L, H = 13, 2.5, 1.5
    for k in range(7):
        c = '#c8402c' if k % 2 == 0 else CREAM
        vs = [(.05 + L * i / 12, -1 + .16 * math.sin(i * .75) * i / 6 + off, 10.5 - H * (k + e) / 7 - .02 * i) for off in (-.02, .02) for e in (0, 1) for i in range(n)]
        fs = [f for i in range(n - 1) for f in ((i, i + n, i + n + 1, i + 1), (2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i))]
        me = bpy.data.meshes.new('flag')
        me.from_pydata(vs, [], fs)
        s.round.append(_new(me, 'flag', mat(c)))
    s.block(.62, -1, 9.68, 1.05, .24, .84, '#2b5fa0', 0)
    # hedges and round bushes along the front
    for q in (-1, 1):
        s.block(q * 9.8, -6.7, 0, 7.8, 1, .8, '#3f7f45', .2)
        for i in range(4):
            s.round.append(ball((q * (6.6 + i * 2.1), -7.6, .5), (.72, .72, .66), mat('#549a52'), seg=14))
    return s.done()


def lincoln():
    s = Set()
    for i, (w, d) in enumerate(((27, 19.5), (25.4, 17.9), (23.8, 16.3))):
        s.block(0, 0, i * .45, w, d, .45, SHADE if i % 2 else CREAM, .05)
    s.steps(0, -14, 0, 11, 6, .225, .72)
    for q in (-1, 1):
        s.block(q * 6.3, -11, 0, 1.3, 3.6, 1.3, STONE, .07)
        s.spin(q * 6.3, -11.6, 1.3, [(0, 0), (.26, 0), (.18, .5), (.5, .8), (.56, 1.05), (0, 1.1)], CREAM, 12)
        s.round.append(ball((q * 6.3, -11.6, 2.45), (.34, .34, .3), mat(LIT, glow=1.1), seg=12))
    Z = 1.35
    s.block(0, 2.3, Z, 18.6, 9, 4.9, '#dcd6c6')  # chamber behind the statue
    s.block(-8.2, -3.2, Z, 2.2, 3, 4.9, '#dcd6c6')
    s.block(8.2, -3.2, Z, 2.2, 3, 4.9, '#dcd6c6')
    for i in range(12):
        x = -10.7 + i * 21.4 / 11
        s.column(x, 7, Z, 4.9, .4)
        if i not in (5, 6):
            s.column(x, -7, Z, 4.9, .4)
    for q in (-1, 1):
        for i in range(1, 7):
            s.column(q * 10.7, -7 + i * 2, Z, 4.9, .4)
    def slab(z, w, d, h, c, b):  # each roof course goes round a skylight, so he can be seen from the air
        hx, y0, y1 = 2.7, -6.7, -1.9
        for q in (-1, 1):
            s.block(q * (w / 2 + hx) / 2, 0, z, w / 2 - hx, d, h, c, b)
        s.block(0, (d / 2 + y1) / 2, z, 2 * hx, d / 2 - y1, h, c, 0)
        if -d / 2 < y0:
            s.block(0, (y0 - d / 2) / 2, z, 2 * hx, y0 + d / 2, h, c, 0)
    slab(Z + 4.9, 22.8, 15.4, .75, STONE, .07)
    slab(Z + 5.65, 23.4, 16, .25, CREAM, .05)
    slab(Z + 5.9, 18.4, 11.4, .85, STONE, .07)
    slab(Z + 6.75, 18.8, 11.8, .2, CREAM, .05)
    for i in range(18):  # wreaths
        s.round.append(ball((-10.4 + i * 1.224, -7.74, Z + 5.28), (.24, .06, .24), mat(CREAM), seg=10))
    # the big man in his chair, lamplit
    st, y = mat('#f4f0e4'), -3.7
    s.block(0, y + .4, Z, 3.6, 3.2, .7, STONE, .06)
    s.block(0, y + 1.2, Z + .7, 2.7, .6, 3.0, STONE, .08)
    for q in (-1, 1):
        s.block(q * 1.15, y + .2, Z + .7, .5, 2.2, 1.35, STONE, .1)
    s.round.append(low(blob([ball((0, y + .5, Z + 2.5), (.75, .5, .95)), ball((0, y + .4, Z + 1.7), (.8, .7, .5))] + [t for q in (-1, 1) for t in (tube([(q * .4, y + .3, Z + 1.75), (q * .45, y - .85, Z + 1.75), (q * .45, y - .85, Z + .85)], [.36, .32, .25]), ball((q * .45, y - 1.1, Z + .82), (.24, .42, .16)), tube([(q * .75, y + .5, Z + 3), (q * 1.1, y + .3, Z + 2.35), (q * 1.12, y - .7, Z + 2.2)], [.28, .24, .2]))]
                  + [ball((0, y + .2, Z + 3.85), (.42, .42, .52)), ball((0, y - .06, Z + 3.5), (.26, .22, .3)), ball((0, y - .24, Z + 3.8), (.09, .12, .16)), ball((0, y + .35, Z + 4.05), (.46, .42, .36))], st, .07, 3), 2600))
    s.block(0, y + 1.75, Z + .2, 4.4, .1, 4.4, LIT, 0)
    return s.done()


def jefferson():
    s = Set()
    for i, r in enumerate((10.4, 9.6, 8.8)):
        s.spin(0, 0, i * .4, [(0, 0), (r, 0), (r, .4), (0, .4)], SHADE if i % 2 else CREAM, 48)
    s.steps(0, -12.6, 0, 8.4, 6, .2, .62)
    Z = 1.2
    s.spin(0, 0, Z, [(0, 0), (5.1, 0), (5.1, 3.6), (0, 3.6)], '#dcd6c6', 32)
    s.block(0, -5, Z, 2.2, .5, 3, LIT, 0)
    for i in range(20):
        a = (i + .5) / 20 * math.tau
        s.column(math.sin(a) * 7.2, -math.cos(a) * 7.2, Z, 3.7, .32)
    for i in range(6):
        s.column((i - 2.5) * 1.45, -9.2, Z, 3.7, .3)
    s.block(0, -8, Z + 3.7, 8.9, 3.2, .55, STONE, .05)
    s.gable(0, -8, Z + 4.25, 9.3, 1.5, 3.6)
    s.spin(0, 0, Z + 3.7, [(0, 0), (7.7, 0), (7.7, .5), (7.9, .55), (7.9, .75), (6.3, .8), (6.3, 1.2), (5.9, 1.25), (5.9, 1.5), (5.5, 1.55), (4.9, 2.2), (3.7, 2.8), (2, 3.2), (0, 3.3)], CREAM, 48)
    s.round.append(ball((0, -5.6, Z + 1.5), (.42, .36, 1.1), mat('#6f6a55'), seg=14))
    s.round.append(ball((0, -5.6, Z + 2.8), (.28, .28, .34), mat('#6f6a55'), seg=14))
    return s.done()


def castle():
    s = Set()
    R, D, C = '#a4533f', '#87402f', '#c98f72'

    def bat(x, y, z, w, d):
        s.block(x, y, z, w + .3, d + .3, .24, C, 0)
        for i in range(max(2, round(w / .7))):
            for q in (-1, 1):
                s.bit(x - w / 2 + (i + .5) * w / max(2, round(w / .7)), y + q * d / 2, z + .24, .36, .3, .4, D)
    s.block(0, 0, 0, 24, 7.6, .5, SHADE, .05)
    s.block(0, 0, .5, 13, 6, 4.6, R)
    bat(0, 0, 5.1, 13, 6)
    for q in (-1, 1):
        s.block(q * 9, 0, .5, 5.4, 5, 3.4, R)
        bat(q * 9, 0, 3.9, 5.4, 5)
    for f in (-1, 1):
        for i in range(-4, 5):
            if i or f > 0:
                s.window(i * 1.42, f * 3.02, 1.1, .62, 2.6, 0 if f < 0 else math.pi, lit=i % 3 != 1, arch=True, frame=C)
        for q in (-1, 1):
            for i in (-1, 0, 1):
                s.window(q * 9 + i * 1.6, f * 2.52, 1.1, .6, 1.7, 0 if f < 0 else math.pi, lit=(i + q) % 2 == 0, arch=True, frame=C)

    def tower(x, y, r, h, tip, n=8):
        s.spin(x, y, .4, [(0, 0), (r, 0), (r, h), (r * 1.18, h + .15), (r * 1.18, h + .4), (0, h + .4)], R, n)
        s.spin(x, y, h + .8, [(0, 0), (r * 1.16, 0), (.05, tip), (0, tip)], SLATE, n)
        for k in range(4):
            a = k * math.pi / 2
            s.window(x + math.sin(a) * r * .96, y - math.cos(a) * r * .96, h - 1.3, .36, 1.1, a, lit=k != 1, frame=C)
    tower(-2.6, -3.1, 1.15, 6, 1.7)
    tower(2.6, -3.1, .95, 5.2, 1.6)
    tower(6.7, 2.6, 1.05, 5.4, 1.7)
    tower(-6.7, 2.6, .9, 4.9, 1.6)
    tower(-11.8, -2.1, .8, 3.8, 1.5)
    tower(11.8, -2.1, .8, 3.8, 1.5)
    s.block(0, -3.4, .4, 2.2, .7, 3.2, C, .06)
    s.block(0, -3.8, .4, 1.3, .1, 2.5, LIT, 0)
    s.gable(0, -3.45, 3.6, 2.6, 1, .8, C, inner=None)
    return s.done()


def court():
    s = Set()
    s.block(0, 0, 0, 27, 15, 1, SHADE, .08)
    for q in (-1, 1):
        s.block(q * 9, .6, 1, 7.4, 11, 4.4, STONE)
        s.block(q * 9, .6, 5.4, 8, 11.6, .3, CREAM, .05)
        s.block(q * 9, .6, 5.7, 6.8, 10.4, .3, ROOF, .05)
        for i in range(4):
            s.window(q * 9 + (i - 1.5) * 1.6, -4.94, 1.8, .8, 2.3, lit=(i + q) % 3 != 0, arch=True)
        for i in range(5):
            s.window(q * 12.74, -3.4 + i * 2, 1.8, .8, 2.3, q * math.pi / 2, lit=i % 2 == 0)
        s.block(q * 5.6, -9.4, 0, 1.6, 4.6, 1.5, STONE, .08)
        s.round.append(low(blob([ball((q * 5.6, -9.6, 2.1), (.5, .55, .55)), ball((q * 5.6, -9.6, 2.85), (.4, .38, .5)), ball((q * 5.6, -9.65, 3.5), .24), tube([(q * 5.6 - .3, -9.7, 3), (q * 5.6, -10.15, 2.7)], .12)], mat(CREAM), .07, 3), 500))
    s.block(0, 1, 1, 11, 13, 5.6, STONE)
    s.steps(0, -12, 0, 9.6, 7, .145, .72)
    for i in range(8):
        for y in (-6.4, -5.1):
            s.column((i - 3.5) * 1.42, y, 1, 5.3, .33)
    s.block(0, -5.2, 6.3, 11.8, 3.6, .6, CREAM, .05)
    s.gable(0, 1, 6.9, 12.2, 1.5, 16.4, STONE)
    s.block(0, -5.56, 1, 2, .1, 3.6, LIT, 0)
    for i in range(9):  # figures in the pediment
        x = (i - 4) * .82
        s.round.append(ball((x, -7.4, 7.2 + (.5 - abs(x) * .1)), (.2, .1, .36 - abs(x) * .05), mat(CREAM), seg=10))
    return s.done()


def king():
    """Dr. King, arms folded, standing out of the stone of hope."""
    s = Set()
    G, G2 = '#e6dfcf', '#cfc7b5'
    s.block(0, 0, 0, 9, 9, .16, SHADE, .04)
    for q in (-1, 1):  # the mountain it was cut from
        s.block(q * 2.8, 2.8, .1, 2.3, 2.6, 5.4 + q * .2, G, .3, q * .06)
        s.block(q * 2.95, 2.9, .1, 2.9, 3.1, 1.6, G2, .35, q * .12)
        s.block(q * 2.6, 3.1, 5.2, 1.7, 1.8, .7, G2, .3, .1)
    s.block(0, -1.2, .1, 2.6, 1.9, 5.0, G, .3)
    s.block(0, -1.1, .1, 3.0, 2.5, .8, G2, .3)
    st, dk, y = mat('#f1ebdc'), mat('#b3aa96'), -2.3
    rnd = lambda parts, m, vox, n: s.round.append(low(blob(parts, m, vox, 2), n))
    # jacket, then trousers that run down into the rock
    f = y - .4  # front of the coat
    rnd([box((0, y, 2.62), (1.22, .74, 2.3), bevel=.2), box((0, y, 3.35), (1.45, .72, .8), bevel=.25), tube([(-.62, y, 3.72), (.62, y, 3.72)], .26),
         tube([(-.82, y, 3.68), (-.98, y - .08, 3.15), (-.84, y - .4, 2.92)], [.25, .22, .18]), tube([(.82, y, 3.68), (.98, y - .08, 3.15), (.84, y - .4, 2.98)], [.25, .22, .18]),
         tube([(-.84, y - .4, 2.92), (0, y - .62, 2.96), (.46, y - .56, 3.02)], [.18, .16, .14]), tube([(.84, y - .4, 2.98), (.2, y - .5, 3.14), (-.42, y - .56, 3.16)], [.18, .15, .13])], st, .05, 2300)
    s.block(0, f - .0, 1.5, .035, .06, 1.3, '#b3aa96', 0)
    for q in (-1, 1):
        s.block(q * .34, f + .01, 1.95, .34, .06, .07, G2, 0)
    rnd([tube([(q * .3, y, 1.7), (q * .3, y, .85)], [.29, .27]) for q in (-1, 1)] + [ball((q * .32, y - .2, .9), (.22, .4, .13)) for q in (-1, 1)], mat(G2), .055, 600)
    # head, hair and moustache
    rnd([tube([(0, y, 3.8), (0, y - .02, 4.25)], .22), ball((0, y - .03, 4.62), (.35, .37, .44)), ball((0, y - .1, 4.38), (.27, .28, .22)), ball((0, y - .42, 4.58), (.09, .1, .12))] + [ball((q * .35, y, 4.58), (.06, .1, .12)) for q in (-1, 1)], st, .04, 900)
    rnd([ball((0, y + .08, 4.84), (.38, .38, .3)), ball((0, y - .02, 4.96), (.32, .33, .16))], dk, .05, 260)
    for q in (-1, 1):
        s.round.append(ball((q * .14, y - .345, 4.72), (.1, .05, .025), dk, rot=(0, q * .2, 0), seg=10))
        s.round.append(ball((q * .14, y - .355, 4.645), (.05, .03, .03), dk, seg=8))
        s.round.append(low(tube([(q * .1, y - .27, 4.0), (q * .24, y - .37, 3.72), (q * .06, y - .4, 3.3)], [.04, .055, .03], mat('#d6cebc')), 120))
    s.round.append(ball((0, y - .385, 4.475), (.13, .05, .03), dk, seg=12))
    s.round.append(low(tube([(0, y - .28, 3.95), (0, y - .35, 3.7), (0, y - .37, 3.3)], [.05, .045, .06], dk), 120))
    return s.done()


BRONZE = '#6f9181'


def iwo():
    """Six men and a flagpole."""
    s = Set()
    s.block(0, 0, 0, 8.6, 5.6, .3, '#6a737a', .05)
    s.block(0, 0, .3, 8, 5, 1.4, '#3b4248', .08)
    s.block(0, -2.52, 1, 6.4, .06, .16, '#e8c24a', 0)
    s.round.append(low(blob([ball((-2, 0, 1.7), (1.7, 1.5, .7)), ball((.4, .4, 1.8), (2, 1.6, .8)), ball((2.2, -.2, 1.7), (1.4, 1.3, .55)), ball((-.6, -.9, 1.7), (1.3, 1, .6)), ball((-3, .3, 1.7), (.7, .9, .7))], mat('#7d8272'), .12, 1), 700))
    b = mat(BRONZE, rough=.5)
    foot = V((-2.6, 0, 2.1))
    d = V((-1, 0, 1.35)).normalized()
    foot = V((-.6, 0, 2))
    for i, (x, y, z, l) in enumerate(((-.7, -.15, 2.1, .1), (.25, .3, 2.35, .35), (1.05, -.3, 2.35, .5), (1.9, .25, 2.3, .6), (2.75, -.1, 2.1, .7))):
        hip, ch = V((x, y, z + .75)), V((x - l * .9, y, z + 1.55))
        t = foot + d * (1.1 + i * .02) if i == 0 else foot + d * min(5.2, 1.6 + i * .55)
        hd = ch + V((-.12 - l * .15, 0, .5))
        s.round.append(low(blob([tube([hip, ch], [.3, .36]), ball(hd, (.24, .23, .27)), ball(hd + V((.02, 0, .1)), (.32, .3, .2)),
                                 tube([hip, hip + V((-.3 - l * .2, -.15, -.35)), V((x - .15, y - .18, z - .1))], [.22, .19, .15]), tube([hip, hip + V((.15 + l * .3, .15, -.4)), V((x + .35 + l * .5, y + .2, z - .1))], [.22, .19, .15])]
                                + [tube([ch + V((0, q * .28, .1)), (ch + t) / 2 + V((.1, q * .3, -.12)), V((t.x + q * .1, y * .3 + q * .1, min(t.z, ch.z + .95) + q * .12))], [.15, .13, .11]) for q in (-1, 1)], b, .055, 2), 750))
    s.round.append(tube([foot, foot + d * 8], .075, mat('#c9ced2')))
    tip, side = foot + d * 7.7, V((.8, 0, .6))
    n = 9
    for c, a0, a1, u0, u1, off in ((CREAM, 0, 1, 0, 1, 0), ('#c8402c', .0, .14, 0, 1, .03), ('#c8402c', .28, .42, 0, 1, .03), ('#c8402c', .57, .71, 0, 1, .03), ('#c8402c', .86, 1, 0, 1, .03), ('#2b5fa0', 0, .55, 0, .42, .05)):
        for q in (-1, 1):
            vs = []
            for i in range(n + 1):
                u = u0 + (u1 - u0) * i / n
                for a in (a0, a1):
                    vs.append(tip - d * a * 1.7 + V((1, 0, .12)) * u * 2.7 + V((0, math.sin(u * 7) * .16 * u - q * off, 0)))
            me = bpy.data.meshes.new('flag')
            me.from_pydata(vs, [], [((i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) if q > 0 else (i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1)) for i in range(n)])
            if me.polygons[0].normal.y * -q < 0:
                me.flip_normals()
            s.round.append(_new(me, 'flag', mat(c)))
    return s.done()


def horse():
    """A general nobody can name, on a horse everybody likes."""
    s = Set()
    s.block(0, 0, 0, 2.6, 4.4, .4, SHADE, .06)
    s.block(0, 0, .4, 2, 3.7, 1.5, STONE, .1)
    s.block(0, 0, 1.85, 2.3, 4, .2, CREAM, .05)
    b, z = mat(BRONZE, rough=.5), 2.05
    legs = [tube([(q * .26, 1.0, z + 1.5), (q * .3, 1.25, z + .8), (q * .28, 1.05, z + .05)], [.3, .16, .12]) for q in (-1, 1)]
    legs += [tube([(-.26, -.85, z + 1.5), (-.28, -.9, z + .8), (-.28, -.9, z + .05)], [.27, .15, .12]), tube([(.26, -.85, z + 1.5), (.28, -1.5, z + 1.35), (.28, -1.45, z + .75)], [.27, .15, .11])]
    s.round.append(low(blob(legs + [ball((0, .15, z + 1.75), (.55, 1.25, .58)), ball((0, .95, z + 1.8), (.55, .6, .6)), tube([(0, -.8, z + 1.9), (0, -1.25, z + 2.6), (0, -1.45, z + 3.15)], [.5, .34, .27]), tube([(0, -1.35, z + 3.2), (0, -2.05, z + 2.8)], [.28, .17]), ball((-.13, -1.25, z + 3.5), (.06, .07, .16)), ball((.13, -1.25, z + 3.5), (.06, .07, .16)),
                              tube([(0, -.65, z + 2.6), (0, -.98, z + 3.05), (0, -1.15, z + 3.45)], [.12, .16, .1]), tube([(0, 1.4, z + 2.1), (0, 1.85, z + 1.7), (0, 1.9, z + .8)], [.14, .2, .07])], b, .06, 2), 2600))
    y = .1
    s.round.append(low(blob([tube([(0, y, z + 2.2), (0, y - .02, z + 3.2)], [.36, .4]), ball((0, y - .05, z + 3.85), (.29, .3, .34)), ball((0, y - .36, z + 3.82), .08), ball((0, y - .34, z + 3.68), (.17, .07, .06)), ball((0, y - .05, z + 4.12), (.62, .4, .09)), ball((0, y - .05, z + 4.22), (.3, .24, .17)),
                             tube([(-.36, y, z + 3.15), (-.6, y - .3, z + 2.7), (-.2, y - .8, z + 2.6)], [.17, .14, .11]), tube([(.36, y, z + 3.15), (.75, y - .1, z + 3.3), (.85, y - .5, z + 3.8)], [.17, .14, .11])]
                            + [tube([(q * .25, y, z + 2.3), (q * .62, y - .45, z + 2.1), (q * .62, y - .3, z + 1.3), (q * .62, y - .5, z + 1.2)], [.24, .21, .15, .12]) for q in (-1, 1)], mat('#83a494', rough=.5), .055, 2), 1700))
    s.round.append(tube([(.85, y - .5, z + 3.75), (.95, y - 1.1, z + 5)], [.05, .015], mat('#c9d8cf')))
    return s.done()


ALL = dict(king=king, iwo=iwo, horse=horse, court=court, capitol=capitol, whitehouse=whitehouse, lincoln=lincoln, jefferson=jefferson, castle=castle)
