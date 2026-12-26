"""Rome, the third town. Same rules as landmarks.py: fronts face -Y, Z up, standing on z = 0, and
low enough to fly over unless the game lists it as something to steer round.
"""
import random
from kit import *
from landmarks import CREAM, LIT, SHADE, low
from roswell import Lot, _solid

TRAV, TRAV2, TRAV3, DARK, TILE, TILE2 = '#dcc49a', '#cbb084', '#b89a6e', '#4a3a30', '#c4643c', '#a94f30'
MARBLE, WARM = '#f1ebdc', '#e9dcc0'
TAU = math.tau


class Soup:
    """Loose faces gathered by colour; each is turned to face the way it is told."""

    def __init__(self):
        self.by = {}

    def face(self, pts, c, n):
        pts = [V(p) for p in pts]
        k = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if k.length < 1e-7 and len(pts) > 3:
            k = (pts[2] - pts[0]).cross(pts[3] - pts[0])
        if k.dot(V(n)) < 0:
            pts = pts[::-1]
        self.by.setdefault(c, []).append(pts)

    def out(self, s):
        for c, fs in self.by.items():
            vs = [p for f in fs for p in f]
            idx, i = [], 0
            for f in fs:
                idx.append(tuple(range(i, i + len(f))))
                i += len(f)
            me = bpy.data.meshes.new('soup')
            me.from_pydata(vs, [], idx)
            me.materials.append(mat(c, glow=1.1) if c == LIT else mat(c))
            o = bpy.data.objects.new('soup', me)
            bpy.context.collection.objects.link(o)
            s.flat.append(o)


def bay(q, p0, p1, z, h, d, c, back=DARK, open_=.64, sill=0, spring=.5, trim=None):
    """One arch cut in a wall between two ground points; the wall faces the right of p0 -> p1."""
    a, b = V((*p0, z)), V((*p1, z))
    u = b - a
    w = u.length
    u = u / w
    n = V((u.y, -u.x, 0))
    r = w * open_ / 2
    sp = max(sill + .05, min(h * spring + sill * .4, h - r - .12))
    cx = w / 2
    at = lambda x, zz, back_=0: a + u * x + V((0, 0, zz)) - n * back_
    ang = [math.pi * (1 - i / 6) for i in range(7)]
    hole = [(cx - r, sill), (cx - r, sp)] + [(cx + math.cos(t) * r, sp + math.sin(t) * r) for t in ang[1:-1]] + [(cx + r, sp), (cx + r, sill)]

    def rim(x, zz):
        dx, dz = x - cx, zz - sp
        k = min((cx / abs(dx)) if abs(dx) > 1e-6 else 99, ((h - sp) / dz) if dz > 1e-6 else 99)
        return cx + dx * k, sp + dz * k
    edge = [(0, sill), (0, sp)] + [rim(*p) for p in hole[2:-2]] + [(w, sp), (w, sill)]
    for i in range(len(hole) - 1):
        e0, e1 = edge[i], edge[i + 1]
        poly = [hole[i], hole[i + 1], e1]
        if abs(e0[0] - e1[0]) > 1e-4 and abs(e0[1] - e1[1]) > 1e-4:  # round the corner of the wall
            poly.append((0 if e0[0] < cx else w, h))
        poly.append(e0)
        q.face([at(*p) for p in poly], c, n)
        m = ((hole[i][0] + hole[i + 1][0]) / 2, (hole[i][1] + hole[i + 1][1]) / 2)
        q.face([at(*hole[i]), at(*hole[i + 1]), at(*hole[i + 1], d), at(*hole[i], d)], TRAV3 if c != MARBLE else SHADE, u * (cx - m[0]) + V((0, 0, sp * .7 - m[1])))
        if trim:
            f = lambda p, k: (cx + (p[0] - cx) * k, sp + (p[1] - sp) * k if p[1] > sp else p[1])
            q.face([at(*f(hole[i], 1.0), -.05), at(*f(hole[i + 1], 1.0), -.05), at(*f(hole[i + 1], 1.2), -.05), at(*f(hole[i], 1.2), -.05)], trim, n)
    if sill:
        q.face([at(0, 0), at(w, 0), at(w, sill), at(0, sill)], c, n)
        q.face([at(cx - r, sill), at(cx + r, sill), at(cx + r, sill, d), at(cx - r, sill, d)], c, V((0, 0, 1)))
    if back:
        q.face([at(*p, d) for p in hole], back, n)


def colosseum():
    s, q = Lot(), Soup()
    A, B, N, T = 22, 17.5, 40, 2.9
    rnd = random.Random(5)
    E = lambda a, off=0: ((A - off) * math.cos(a), (B - off) * math.sin(a))
    far = lambda a: math.sin(a - .55)  # the side away from the camera stands taller
    for f, (z, h, col) in enumerate(((0, T, TRAV), (T + .25, T - .1, '#d5ba8d'), (2 * T + .4, T - .2, TRAV2))):
        for i in range(N):
            a0, a1 = i / N * TAU, (i + 1) / N * TAU
            am = (a0 + a1) / 2
            if far(am) <= (-9, -9, .02)[f]:
                continue
            p0, p1 = E(a0), E(a1)
            lit = LIT if (i * 7 + f * 3) % 5 < 2 else DARK
            bay(q, p0, p1, z, h, .9, col, back=lit if f == 0 or (f == 1 and far(am) < .1) else None, open_=.6, sill=.5 if f else 0, spring=.52, trim=CREAM if f == 0 else None)
            # band above, an engaged column on every pier
            for (zz, hh, o, c) in ((z + h, .25, .22, CREAM),):
                b0, b1 = E(a0, -o), E(a1, -o)
                n = V((math.cos(am), math.sin(am), 0))
                q.face([(*b0, zz), (*b1, zz), (*b1, zz + hh), (*b0, zz + hh)], c, n)
                q.face([(*b0, zz + hh), (*b1, zz + hh), (*E(a1, 1.6), zz + hh), (*E(a0, 1.6), zz + hh)], TRAV, (0, 0, 1))
                q.face([(*b0, zz), (*b1, zz), (*E(a1, .1), zz), (*E(a0, .1), zz)], TRAV3, (0, 0, -1))
            # the back of the wall
            if f == 0 or (f == 1 and far(am) < .1):
                q.face([(*E(a0, 1.6), z), (*E(a1, 1.6), z), (*E(a1, 1.6), z + h + .25), (*E(a0, 1.6), z + h + .25)], TRAV2, -V((math.cos(am), math.sin(am), 0)))
            else:  # the far wall is open to the night sky on both sides
                bay(q, E(a1, 1.6), E(a0, 1.6), z, h, .7, TRAV2, back=None, open_=.6, sill=.5, spring=.52)
            c = E(a0, -.06)
            s.flat.append(lathe([(.26, 0), (.2, .12), (.2, h - .2), (.3, h)], mat(CREAM if f == 0 else TRAV), (*c, z), sub=0, seg=6))
            prev, nxt = far(am - TAU / N) > (-9, -9, .02)[f], far(am + TAU / N) > (-9, -9, .02)[f]
            for ok, a in ((prev, a0), (nxt, a1)):  # a clean break where the wall stops
                if not ok:
                    t = V((-math.sin(a), math.cos(a), 0)) * (1 if a == a1 else -1)
                    q.face([(*E(a), z), (*E(a, 1.6), z), (*E(a, 1.6), z + h + .25), (*E(a), z + h + .25)], TRAV3, t)
    # the brick buttress and rubble where it fell away
    for a0, k, h in ((.55 + .06, 2, .9), (.55 + math.pi - .06, 2, .9)):
        for j in range(5):
            x, y = E(a0 + (j - 2) * .05, .8)
            s.block(x, y, (2 * T if k == 2 else T) + .3, rnd.uniform(1, 1.7), rnd.uniform(1, 1.6), rnd.uniform(.4, 1.6) * h, (TRAV, TRAV2, '#c79a68')[j % 3], .08, rnd.uniform(0, 1))
    # seats: rings of steps down to the sand, worn away in places
    R = 8
    for r in range(R):
        o0, o1, z0 = 1.6 + r * 1.12, 1.6 + (r + 1) * 1.12, 4.9 - r * .56
        for i in range(40):
            a0, a1 = i / 40 * TAU, (i + 1) / 40 * TAU
            am = (a0 + a1) / 2
            cut = far(am) < -.86 and r < 2
            zz = min(z0, 3.3) if cut else z0
            worn = rnd.random() < .16
            aisle = i % 5 == 0
            c = '#e8d6b0' if aisle else ('#b98f62' if worn else (TRAV, '#d2b88c')[r % 2])
            zz -= .22 if worn else 0
            q.face([(*E(a0, o0), zz), (*E(a1, o0), zz), (*E(a1, o1), zz), (*E(a0, o1), zz)], c, (0, 0, 1))
            q.face([(*E(a0, o1), zz), (*E(a1, o1), zz), (*E(a1, o1), max(0, zz - .9)), (*E(a0, o1), max(0, zz - .9))], TRAV3, -V((math.cos(am), math.sin(am), 0)))
    o = 1.6 + R * 1.12
    for i in range(40):  # the wall round the sand
        a0, a1 = i / 40 * TAU, (i + 1) / 40 * TAU
        n = -V((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0))
        q.face([(*E(a0, o), 0), (*E(a1, o), 0), (*E(a1, o), 1.3), (*E(a0, o), 1.3)], '#b5573c', n)
        q.face([(*E(a0, o), 1.3), (*E(a1, o), 1.3), (*E(a1, o - .4), 1.3), (*E(a0, o - .4), 1.3)], CREAM, (0, 0, 1))
        q.face([(*E(a0, o), .05), (*E(a1, o), .05), (0, 0, .05)], '#e3c68e' if i < 20 else '#c9a878', (0, 0, 1))
    # half the floor is gone and the tunnels under it show
    for k in range(-4, 5):
        L = math.sqrt(max(.1, 1 - (k * 1.15 / 6.4) ** 2))
        s.block(-6 * L * .98 + 2.6 * L * .5 - 1.2, k * 1.05, .05, 8.2 * L, .32, .55, ('#a9825a', '#bd9468')[k % 2], .03)
    for x in (-8.4, -5.6, -2.6):
        s.block(x, 0, .05, .32, 8, .5, '#b38a60', .03)
    s.block(.9, 0, .05, .25, 11, .35, '#8a5a3c', .03)
    for x, y, a in ((4, 3.4, .5), (7.6, -2.8, 2), (3.4, -4, 1.1)):  # weapon racks and a practice dummy
        s.block(x, y, .05, 1.8, .16, 1.1, '#7a5138', .03, a)
        for i in range(3):
            s.block(x + math.cos(a) * (i - 1) * .5, y + math.sin(a) * (i - 1) * .5, .2, .09, .22, 1.8, '#cfd6d8', .02, a)
    s.block(5.8, .8, .05, .2, .2, 2.0, '#7a5138', .03)
    s.block(5.8, .8, 1.3, 1.6, .18, .18, '#7a5138', .03, .4)
    s.round.append(ball((5.8, .8, 1.1), (.4, .34, .55), mat('#d9b35f'), seg=10))
    s.round.append(ball((5.8, .8, 2.1), .3, mat('#d9b35f'), seg=10))
    for i in range(10):
        a = i / 10 * TAU + .3
        s.bulb((*E(a, o - .2), 1.6), .2, '#ffb84a')
    q.out(s)
    return s.done()


def tiled(s, x, y, z, w, d, h, c=TILE, turn=0, over=.4, hip=True, chimney=0):
    """A clay-tile roof with raised ribs."""
    W, D = w + over * 2, d + over * 2
    long_x = W >= D
    r = (W - D) / 2 if long_x else (D - W) / 2
    R = [V((-r, 0, h)), V((r, 0, h))] if long_x else [V((0, -r, h)), V((0, r, h))]
    if not hip:
        R = [V((-W / 2, 0, h)), V((W / 2, 0, h))]
    m = Matrix.LocRotScale(V((x, y, z)), Euler((0, 0, turn)), None)
    C = [V((-W / 2, -D / 2, 0)), V((W / 2, -D / 2, 0)), V((W / 2, D / 2, 0)), V((-W / 2, D / 2, 0))]
    q = Soup()
    faces = [([C[0], C[1], R[1], R[0]], (0, -1, .5)), ([C[2], C[3], R[0], R[1]], (0, 1, .5)), ([C[1], C[2], R[1]], (1, 0, .5)), ([C[3], C[0], R[0]], (-1, 0, .5))] if long_x else [([C[1], C[2], R[1], R[0]], (1, 0, .5)), ([C[3], C[0], R[0], R[1]], (-1, 0, .5)), ([C[0], C[1], R[0]], (0, -1, .5)), ([C[2], C[3], R[1]], (0, 1, .5))]
    for f, n in faces:
        if not hip and n[0]:
            q.face([m @ p for p in f], WARM, m.to_3x3() @ V(n))
            continue
        q.face([m @ p for p in f], c, m.to_3x3() @ V(n))
        a, b = f[0], f[1]
        u = (b - a).normalized()
        top0, top1 = f[-1], f[2]
        L = (b - a).length
        nn = (b - a).cross(f[-1] - a).normalized()
        nn = nn if nn.z > 0 else -nn
        k = max(2, int(L / .62))
        for i in range(k):
            t = (i + .5) / k * L
            t0, t1 = (top0 - a).dot(u), (top1 - a).dot(u)
            g = t / t0 if t < t0 - 1e-6 else (L - t) / (L - t1) if t > t1 + 1e-6 else 1
            up = (top0 - a) - u * t0
            p, e = a + u * t, a + u * t + up * min(1, g)
            for side in (-1, 1):
                q.face([m @ (p + u * side * .14), m @ (e + u * side * .14), m @ (e + nn * .11), m @ (p + nn * .11)], TILE2 if c == TILE else c, m.to_3x3() @ (nn + u * side))
    q.face([m @ p for p in C], SHADE, (0, 0, -1))
    q.out(s)
    s.log(m @ R[0], m @ R[1], .15, TILE2 if c == TILE else SHADE)


def robe(s, x, y, z, h, c=MARBLE, wings=False, turn=0, arm=1):
    """A statue, seen from far off: robe, head, a raised arm."""
    k = h / 2.2
    m = Matrix.LocRotScale(V((x, y, z)), Euler((0, 0, turn)), V((k, k, k)))
    b = [tube([(0, 0, 0), (0, .02, .7), (.03, 0, 1.3), (0, 0, 1.62)], [.36, .3, .27, .2]), ball((0, -.02, 1.98), (.17, .18, .22)), tube([(0, 0, 1.6), (0, 0, 1.9)], .1),
         tube([(.2, 0, 1.55), (.42, -.12, 1.5), (.46, -.25, 1.9 if arm else 1.2)], [.11, .1, .08]), tube([(-.2, 0, 1.55), (-.38, -.05, 1.25), (-.22, -.3, 1.15)], [.11, .1, .08])]
    if wings:
        for q in (-1, 1):
            b += [tube([(q * .08, .18, 1.3), (q * .36, .3, 1.75), (q * .56, .36, 2.5)], [.12, .2, .05]), tube([(q * .12, .2, 1.2), (q * .46, .32, 1.5), (q * .78, .38, 2.0)], [.1, .17, .05]), tube([(q * .1, .2, 1.1), (q * .4, .3, 1.15), (q * .72, .36, 1.4)], [.09, .13, .05])]
    o = low(blob(b, mat(c), .06, 3), 420)
    o.data.transform(m)
    s.round.append(o)


def pantheon():
    s, C = Lot(), '#d8c6a4'
    # the drum and the great shallow dome, with its hole
    s.spin(0, 3, 0, [(9.4, 0), (9.4, .5), (9.1, .55), (9.1, 2.4), (9.3, 2.45), (9.3, 2.7), (9.1, 2.75), (9.1, 4.5), (9.45, 4.6), (9.45, 4.95), (8.9, 5.0), (8.9, 5.5), (8.3, 5.55)], C, 48)
    D = [(8.3, 5.55), (8.3, 5.9), (7.8, 5.95), (7.8, 6.25), (7.3, 6.3), (7.3, 6.6), (6.7, 6.68), (5.2, 7.5), (3.4, 8.15), (1.7, 8.5), (1.35, 8.5), (1.35, 8.2)]
    s.spin(0, 3, 0, D, '#8d9a97', 48)
    s.round.append(lathe([(1.4, 0), (0, 0)], mat('#ffe9b0', glow=1.1), (0, 3, 8.24), sub=0, seg=20))
    for i in range(20):
        a = i / 20 * TAU
        s.ribbon([(math.sin(a) * r, 3 - math.cos(a) * r, z) for r, z in ((6.7, 6.68), (5.2, 7.5), (3.4, 8.15), (1.75, 8.5))], .16, (math.sin(a) * .4, -math.cos(a) * .4, 1), '#a9b5b0')
    for i in range(14):
        a = TAU * (i + .5) / 14
        if math.cos(a) < .72:
            s.window(math.sin(a) * 9.08, 3 - math.cos(a) * 9.08, 2.95, .9, 1.1, a, lit=i % 3 == 0, arch=True, frame=TRAV2)
    # the porch: sixteen columns under a pediment
    s.block(0, -8.4, 0, 16.4, 8, .5, SHADE, .05)
    s.steps(0, -13.2, 0, 16.4, 2, .24, .45)
    s.block(0, -4.7, .5, 15.2, 1.6, 5.4, C, .05)
    for i in range(8):
        s.column((i - 3.5) * 2.0, -11.5, .5, 5.0, .36)
    for i in (0, 2, 5, 7):
        for y in (-9.2, -7.0):
            s.column((i - 3.5) * 2.0, y, .5, 5.0, .34)
    s.block(0, -8.2, 5.5, 15.6, 7.6, .75, CREAM, .05)
    s.gable(0, -8.2, 6.25, 16.4, 2.35, 7.8, '#e2d3b2')
    for i in range(-4, 5):
        if i:
            s.bit(i * 1.5, -12.06, 5.7, .7, .1, .34, '#7a6244')
    s.neon(0, -5.55, .5, 2.4, .1, 3.9, LIT)
    for q in (-1, 1):
        s.block(q * 1.5, -5.6, .5, .3, .3, 4.1, '#6d7f5a', .02)
    return s.done()


def trevi():
    """The big fountain, stuck on the front of a palace."""
    s, P = Lot(), '#efe3c8'
    s.block(0, 3, 0, 23, 6, 7.6, '#e3cfa6')
    s.block(0, 3, 7.6, 23.8, 6.8, .4, CREAM, .05)
    tiled(s, 0, 3, 8.0, 23, 6, 1.1)
    for q in (-1, 1):
        for i in range(2):
            x = q * (6.2 + i * 3.2)
            for z in (2.6, 5.2):
                s.window(x, -.06, z, 1.15, 1.6, lit=(i + (z > 3) + (q > 0)) % 2 == 0, arch=z < 3, frame=CREAM)
            s.block(q * (4.7 + i * 3.2), -.16, 1.8, .46, .3, 5.7, CREAM, .03)
        s.block(q * 11.1, -.16, 1.8, .46, .3, 5.7, CREAM, .03)
        for i in range(2):
            s.window(q * 11.56, 1.6 + i * 2.6, 5, 1, 1.5, q * math.pi / 2, lit=i > 0, frame=CREAM)
    for i in range(6):
        s.window(-9 + i * 3.6, 6.06, 4.8, 1.1, 1.6, math.pi, lit=i % 3 == 1, frame=CREAM)
        s.window(-9 + i * 3.6, 6.06, 1.6, 1.1, 1.6, math.pi, lit=i % 3 == 0, frame=CREAM)
    # the triumphal middle: four columns, a deep niche, the sea god
    s.block(0, -.4, 1.4, 9.4, 1.2, 6.2, P)
    s.round.append(ball((0, -.95, 5.3), (1.55, .5, 1.5), mat('#c7b58f'), seg=24))
    s.block(0, -.98, 2.2, 3.1, .3, 3.1, '#c7b58f', .02)
    for x in (-3.9, -2.1, 2.1, 3.9):
        s.column(x, -1.45, 1.8, 4.6, .32)
    s.block(0, -1.0, 6.4, 9.8, 1.7, .5, CREAM, .05)
    s.block(0, -.7, 6.9, 9, 1.2, 1.7, P, .05)
    s.block(0, -1.34, 7.2, 5, .1, 1, '#d9c9a4', 0)
    s.block(0, -.7, 8.6, 9.6, 1.5, .25, CREAM, .04)
    for x in (-4, -2, 2, 4):
        robe(s, x, -1.1, 8.0 if abs(x) > 9 else 6.9, 1.6)
    s.round.append(ball((0, -.9, 9.1), (1.0, .4, .8), mat(P), seg=16))
    robe(s, 0, -1.75, 2.0, 3.2)
    robe(s, -3, -1.1, 2.6, 2.0, turn=.2)
    robe(s, 3, -1.1, 2.6, 2.0, turn=-.2)
    # tumbling rocks, two sea horses, water
    rnd = random.Random(3)
    for i in range(46):
        x = rnd.uniform(-9.6, 9.6)
        y = -1.4 - rnd.random() * (2.8 - abs(x) * .12)
        k = rnd.uniform(.5, 1.1)
        s.round.append(ball((x, y, .5 + max(0, 1.3 + (y + 1.2) * .5) * rnd.uniform(.5, 1)), (k, k * .8, k * .7), mat((P, '#dccfae', '#cdbd98')[i % 3]), (rnd.random(), 0, rnd.random() * 3), 8))
    for q in (-1, 1):
        o = low(blob([tube([(0, 0, 0), (0, -.5, .6), (0, -.6, 1.3), (0, -1.0, 1.7), (0, -1.5, 1.5)], [.5, .48, .3, .24, .15]), tube([(.2, -.5, .5), (.3, -1.1, .7), (.3, -1.3, .3)], .1), tube([(-.2, -.5, .5), (-.3, -1.2, 1.0), (-.3, -1.5, .7)], .1),
                      tube([(0, 0, .2), (0, .8, .2), (.5, 1.3, .7)], [.4, .25, .1]), tube([(.2, -.2, 1.0), (.7, .3, 1.6), (.9, .7, 1.2)], [.1, .2, .06]), tube([(-.2, -.2, 1.0), (-.7, .3, 1.6), (-.9, .7, 1.2)], [.1, .2, .06])], mat(MARBLE), .07, 3), 900)
        o.data.transform(Matrix.LocRotScale(V((q * 3.6, -3.4, .7)), Euler((0, 0, q * .5)), V((1.15, 1.15, 1.15))))
        s.round.append(o)
    pool = [(-10, -2), (-10, -6.4), (-8.6, -8.6), (-4, -9.8), (4, -9.8), (8.6, -8.6), (10, -6.4), (10, -2)]
    for z0, z1, k, c in ((0, .75, 1.06, CREAM), (.0, .55, 1.0, None)):
        n = len(pool)
        if c:
            for i in range(n - 1):
                a, b = V((*pool[i], 0)), V((*pool[i + 1], 0))
                m, u = (a + b) / 2, b - a
                s.block(m.x, m.y, 0, u.length + .5, .6, .8, CREAM, .06, math.atan2(u.y, u.x))
                s.block(m.x * 1.08, m.y * 1.08 + .1, 0, u.length + .9, .9, .3, SHADE, .04, math.atan2(u.y, u.x))
    me = bpy.data.meshes.new('pool')
    me.from_pydata([(x, y, .55) for x, y in pool], [], [tuple(range(len(pool)))])
    s.flat.append(_solid(me, '#4cc3dc'))
    if s.flat[-1].data.polygons[0].normal.z < 0:
        s.flat[-1].data.flip_normals()
    for x, w, z in ((0, 3.2, 1.9), (-2.6, 1.4, 1.3), (2.6, 1.4, 1.3), (-6, 1.2, 1.1), (6, 1.2, 1.1)):  # falls
        s.sheet([(x - w / 2, 0), (x - w / 2 + .1, .3), (x + w / 2 - .1, .3), (x + w / 2, 0)], -3.4, -3.2, '#bff0f7')
        for k in range(3):
            s.block(x, -2.8 - k * .5, .5, w * (1 - k * .06), .55, max(.12, z * (1 - k * .32)), ('#d8f7fb', '#a9e6f1', '#8fdcec')[k], .06)
    return s.done()


def vittoriano():
    """The wedding cake."""
    s, W = Lot(), '#f2ede2'
    s.block(0, 0, 0, 34, 15, 2.6, W)
    s.block(0, -1, 2.6, 30, 12, .3, CREAM, .04)
    s.steps(0, -13.4, 0, 11, 9, .29, .68)
    for q in (-1, 1):
        s.block(q * 7.2, -10.5, 0, 3, 6.4, 2.6, W)
        s.block(q * 7.2, -10.5, 2.6, 3.3, 6.7, .2, CREAM, .03)
        robe(s, q * 7.2, -12, 2.8, 2.6, '#c9a35a', wings=True)
        s.block(q * 13, -8.4, 0, 8, 2, 1.8, '#e3dccb')
        for i in range(4):
            s.window(q * (9.7 + i * 2), -7.52, .7, .9, 1.3, lit=(i + (q > 0)) % 2 == 0, arch=True)
    s.block(0, 2, 2.9, 32, 8, 1.1, W)
    s.block(0, 4.6, 4.0, 30, 2.4, 3.9, '#d8d0bf')
    for i in range(16):
        x = (i - 7.5) * 1.62
        y = 1.9 + 1.0 * (1 - (x / 12.2) ** 2)
        s.column(x, y - .4, 4.0, 3.5, .34)
        if i < 15:
            s.window(x + .81, 3.4, 4.6, .7, 1.8, lit=i % 3 == 1)
    s.block(0, 3, 7.5, 27.6, 5, .5, CREAM, .05)
    s.block(0, 3.2, 8.0, 26.6, 3.8, .45, W, .04)
    for q in (-1, 1):  # the end temples, each with its chariot
        s.block(q * 14.4, 2.4, 4.0, 4.8, 6, 3.5, W)
        for i in (-1, 1):
            s.column(q * 14.4 + i * 1.6, -1.1, 4.0, 3.5, .36)
        s.window(q * 14.4, -.68, 4.4, 1.4, 2.2, lit=True)
        s.block(q * 14.4, 1.9, 7.5, 5.4, 7.2, .5, CREAM, .05)
        s.gable(q * 14.4, -1.4, 8.0, 5.2, 1.1, .7)
        B = '#6b6a4e'
        for h in (-.8, -.27, .27, .8):
            o = low(blob([tube([(0, .7, .8), (0, -.4, .85), (0, -.8, 1.4), (0, -1.15, 1.35)], [.28, .27, .16, .12]), tube([(0, -.4, .7), (0, -.7, .3)], .08), tube([(0, .7, .7), (0, .8, 0)], .08), tube([(0, -.3, .7), (0, -.4, 0)], .08)], mat(B), .07, 2), 160)
            o.data.transform(Matrix.Translation((q * 14.4 + h * 1.4, -.1, 8.0)))
            s.round.append(o)
        robe(s, q * 14.4, 1.6, 8.0, 1.9, B, wings=True)
    # the king on his horse, and the flame
    s.block(0, -4, 2.9, 3.4, 4.6, 1.9, W)
    s.block(0, -4, 4.8, 3.8, 5, .2, CREAM, .03)
    B = '#77754f'
    o = low(blob([tube([(0, 1.2, 1.5), (0, -.6, 1.55), (0, -1.2, 2.3), (0, -1.75, 2.35)], [.5, .48, .28, .18]), tube([(.28, -.6, 1.3), (.28, -.9, .8), (.28, -1.2, .9)], .12), tube([(-.28, -.6, 1.3), (-.28, -.6, 0)], .12), tube([(.28, 1.1, 1.3), (.28, 1.2, 0)], .13), tube([(-.28, 1.1, 1.3), (-.28, 1.4, 0)], .13), tube([(0, 1.6, 1.6), (0, 2, .8)], .1),
                  tube([(0, .2, 1.9), (0, .1, 3.0)], [.32, .3]), ball((0, .05, 3.35), .22), tube([(.3, .1, 2.8), (.5, -.4, 2.5)], .1), tube([(-.3, .1, 2.8), (-.4, -.4, 2.4)], .1)], mat(B), .08, 3), 900)
    o.data.transform(Matrix.Translation((0, -4, 5.0)))
    s.round.append(o)
    s.neon(0, -6.4, 3.0, 1.2, .2, 1.4, LIT)
    return s.done()


def castel():
    """The round fortress by the river."""
    s, W = Lot(), '#c9a06c'
    for (r, z, h, n, c) in ((10.4, 0, 1.2, 40, '#b48a58'), (9.6, 1.2, 4.3, 40, W)):
        s.spin(0, 0, z, [(r + .15, 0), (r, .2), (r, h)], c, n)
    s.spin(0, 0, 5.5, [(9.6, 0), (10.2, .35), (10.2, .9), (9.6, .9), (9.6, .5), (0, .5)], '#d8b886', 40)
    for i in range(30):
        a = i / 30 * TAU
        s.bit(math.sin(a) * 9.95, -math.cos(a) * 9.95, 6.4, .95, .5, .6, '#d8b886', a)
        s.bit(math.sin(a + .1) * 9.95, -math.cos(a + .1) * 9.95, 5.15, .4, .7, .5, '#a87d4e', a + .1)
    for i in range(16):
        a = i / 16 * TAU
        s.window(math.sin(a) * 9.58, -math.cos(a) * 9.58, 3.2, .6, 1.0, a, lit=i % 3 != 1, frame='#e2c89c')
    s.block(0, .4, 6.0, 8.4, 7, 2.2, '#dcb98a')
    s.block(0, .4, 8.2, 9, 7.6, .25, CREAM, .04)
    for q in (-1, 1):
        for i in range(3):
            s.window((i - 1) * 2.4, .4 - q * 3.54, 6.5, .9, 1.2, 0 if q > 0 else math.pi, lit=i != 1, frame=CREAM)
            s.window(q * 4.24, .4 + (i - 1) * 2, 6.5, .9, 1.2, q * math.pi / 2, lit=i == 1, frame=CREAM)
    s.block(0, .4, 8.45, 3, 3, .8, CREAM, .05)
    robe(s, 0, .4, 9.2, 3.0, '#8f9a6c', wings=True)
    for q in (-1, 1):  # corner towers and the wall between
        for f in (-1, 1):
            s.spin(q * 11, f * 11, 0, [(2.3, 0), (2.1, .3), (2.1, 3.4), (2.45, 3.7), (2.45, 4.3), (0, 4.3)], '#b98f5c', 14)
            s.spin(q * 11, f * 11, 4.3, [(2.5, 0), (0, 1.5)], TILE, 14)
        s.block(q * 11, 0, 0, 1.3, 19, 2.7, '#c0965f', .05)
        s.block(q * 11, 0, 2.7, 1.6, 19, .2, CREAM, .03)
        s.block(q * 6.4, 11, 0, 6, 1.3, 2.7, '#c0965f', .05)
        s.block(q * 6.4, -11, 0, 6, 1.3, 2.7, '#c0965f', .05)
    for f in (-1, 1):
        s.neon(0, f * 9.66, .1, 1.9, .14, 2.5, LIT)
        s.block(0, f * 9.6, 2.6, 2.6, .5, .4, CREAM, .04)
    return s.done()


def basilica():
    s, W = Lot(), '#ece0c4'
    s.block(0, 1, 0, 27, 15, .4, SHADE, .05)
    s.steps(0, -8.25, 0, 21, 3, .14, .6)
    s.block(0, 1.4, .4, 25, 12.6, 6, W)
    s.block(0, -4.6, .4, 26, 2.4, 6.3, '#f0e6cd')
    for i in range(8):
        s.column((-10.6, -8.2, -5.2, -2.1, 2.1, 5.2, 8.2, 10.6)[i], -6.1, .4, 5.0, .42)
    s.block(0, -5.4, 5.4, 26.6, 2.6, .55, CREAM, .05)
    s.gable(0, -5.5, 5.95, 9.4, 1.6, 2.2)
    s.block(0, -4.4, 5.95, 26, 1.8, 1.0, W, .05)
    for i in range(9):
        x = (i - 4) * 3
        robe(s, x, -4.7, 6.95 if abs(x) > 4 else 7.0, 1.45)
        if i % 2 == 0 and i != 4:
            s.window(x, -5.86, 3.5, 1.0, 1.3, lit=i % 4 == 0)
        s.window(x if i != 4 else 0, -5.86, .9 if i != 4 else .6, 1.2, 1.9 if i != 4 else 3.4, lit=i in (2, 4, 6), arch=True)
    for q in (-1, 1):
        for i in range(4):
            s.window(q * 12.56, -1.6 + i * 2.6, 3.4, .95, 1.6, q * math.pi / 2, lit=i % 2 == 0, arch=True)
        s.spin(q * 7.6, 2, 6.4, [(1.9, 0), (1.9, 1), (2.05, 1.05), (1.8, 1.7), (1.1, 2.3), (0, 2.55)], '#8fa3a3', 18)
    s.block(0, 2.2, 6.4, 23, 10.4, .12, '#b9866a', 0)
    # the dome
    s.spin(0, 2.4, 6.3, [(5.2, 0), (5.2, .7), (4.6, .75), (4.6, 3.1), (4.95, 3.2), (4.95, 3.6), (4.5, 3.65)], W, 32)
    for i in range(16):
        a = i / 16 * TAU
        s.column(math.sin(a) * 4.8, 2.4 - math.cos(a) * 4.8, 7.0, 2.4, .2)
        s.window(math.sin(a + .196) * 4.56, 2.4 - math.cos(a + .196) * 4.56, 7.5, .75, 1.4, a + .196, lit=i % 3 != 1, frame=CREAM)
    D = [(4.5, 0), (4.35, 1.2), (3.9, 2.5), (3.1, 3.7), (2.0, 4.6), (1.1, 5.0)]
    s.spin(0, 2.4, 9.95, D, '#8fa9ad', 32)
    for i in range(16):
        a = i / 16 * TAU
        s.ribbon([(math.sin(a) * r, 2.4 - math.cos(a) * r, 9.95 + z) for r, z in D], .26, (math.sin(a), -math.cos(a), .3), CREAM)
    s.spin(0, 2.4, 14.9, [(1.3, 0), (1.3, .25), (.85, .3), (.85, 1.6), (1.1, 1.7), (.7, 2.2), (.12, 2.9), (0, 3)], CREAM, 14)
    s.round.append(ball((0, 2.4, 18.2), .36, mat('#e8c24a', rough=.3), seg=12))
    s.block(0, 2.4, 18.4, .14, .14, 1.3, '#e8c24a', 0)
    s.block(0, 2.4, 19.1, .8, .14, .14, '#e8c24a', 0)
    for i in range(8):
        s.bulb((math.sin(i / 8 * TAU) * 1.0, 2.4 - math.cos(i / 8 * TAU) * 1.0, 15.9), .16, '#ffe9b0')
    return s.done()


def spanish_steps():
    """A church, and a great many stairs to sit on. Nobody has ever been allowed to eat there."""
    s, W = Lot(), '#efd9b0'
    s.block(0, 9, 0, 21, 8, 3.4, '#d9b98c')
    s.block(0, 11, 3.4, 11, 6, 4.0, W)
    tiled(s, 0, 11.6, 7.4, 11, 5.4, 1.0)
    s.block(0, 7.8, 3.4, 11.6, .8, 4.4, '#f3e2bd')
    s.block(0, 7.7, 7.8, 12, 1.1, .3, CREAM, .04)
    for q in (-1, 1):
        s.block(q * 4.3, 8.3, 8.0, 2.4, 2.4, 1.3, W)
        s.window(q * 4.3, 7.08, 8.1, .8, .95, lit=True, arch=True)
        s.spin(q * 4.3, 8.3, 9.3, [(1.45, 0), (1.45, .15), (1.1, .5), (.5, 1.0), (.12, 1.5), (0, 1.6)], '#7f9a94', 14)
        s.window(q * 4.3, 7.36, 4.4, .9, 1.7, lit=q > 0)
        s.block(q * 2.4, 7.3, 3.4, .5, .3, 4.2, CREAM, .03)
    s.neon(0, 7.36, 3.4, 1.7, .1, 2.6, LIT)
    s.gable(0, 7.3, 6.0, 3.2, .8, .4)
    # the obelisk between the landings
    s.block(0, 4.4, 3.4, 1.6, 1.6, 1.1, CREAM)
    s.flat.append(lathe([(.52, 0), (.3, 4.6), (0, 5.2)], mat('#c98d63'), (0, 4.4, 4.5), (0, 0, math.pi / 4), sub=0, seg=4))
    # three flights that swell and narrow
    n, z, y = 0, 0, -13.5
    for flight, (w0, w1, k) in enumerate(((17, 12.5, 8), (12.5, 15.5, 7), (15.5, 19, 7))):
        for i in range(k):
            w = w0 + (w1 - w0) * i / k
            s.block(0, (y + 6) / 2, z, w, 6 - y, .155, CREAM if n % 2 else '#dccaa4', 0)
            z += .155
            y += .62
            n += 1
        if flight < 2:
            s.block(0, y + .9, z - .05, w1 + .6, 1.8, .06, '#cdb68c', 0)
            y += 1.5
    for q in (-1, 1):
        for a, b, z0 in ((-13.4, -8.6, .5), (-7.4, -3, 1.6), (-2, 3, 2.6)):
            x = q * (8.7 if a < -10 else 7.9 if a < -5 else 9.3)
            s.block(x, (a + b) / 2, 0, .8, b - a, z0 + .9, '#e8d3a6', .05)
            s.block(x, (a + b) / 2, z0 + .9, 1.05, b - a + .2, .16, CREAM, .03)
        rnd = random.Random(q + 5)
        for i in range(9):  # azaleas in pots down the sides
            yy = -12.6 + i * 1.75
            x = q * (7.2 - (.6 if 2 < i < 6 else 0) + (.8 if i > 6 else 0))
            zz = max(.2, min(3.4, (yy + 13.5) * .195)) + .15
            s.round.append(ball((x, yy, zz + .35), (.5, .5, .42), mat(('#ff7ab0', '#ff9fc8', '#e85a98')[i % 3]), seg=8))
        for f in (0, 1):
            s.block(q * 8.4, 9.4, 3.4, 3.6, 5, 3.0, ('#e2a467', '#dc8f5c')[q > 0])
            tiled(s, q * 8.4, 9.4, 6.4, 3.6, 5, .9)
            break
        for i in range(2):
            s.window(q * (7.7 + i * 1.5), 6.86, 4.2, .8, 1.3, lit=(i + (q > 0)) % 2 == 0)
            s.window(q * 10.26, 8.4 + i * 2, 4.2, .8, 1.3, q * math.pi / 2, lit=i == 0)
    s.window(0, 14.06, 4.2, 1.2, 1.8, math.pi, lit=True, arch=True)
    for x in (-7.5, -3.5, 3.5, 7.5):
        s.window(x, 13.06, 1, 1, 1.5, math.pi, lit=x < 0, arch=True)
    return s.done()


def triumph():
    """A triumphal arch with three ways through."""
    s, q = Lot(), Soup()
    C = '#e2d0aa'
    xs = (-5.4, -2.1, 2.1, 5.4)
    for f in (-1, 1):
        for i in range(3):
            p0, p1 = (xs[i], f * -1.7), (xs[i + 1], f * -1.7)
            if f < 0:
                p0, p1 = p1, p0
            bay(q, p0, p1, 0, 5.2, 3.4, C, back=None, open_=.62 if i == 1 else .52, spring=.6 if i == 1 else .42, trim=CREAM)
        for x in xs:
            s.column(x * .97, f * -2.05, .9, 4.1, .27)
            s.block(x * .97, f * -2.0, 0, .9, .8, .9, CREAM, .04)
            robe(s, x * .97, f * -1.95, 5.6, 1.5)
        for i in (0, 2):
            for k in (-.75, .75):
                s.spin((xs[i] + xs[i + 1]) / 2 + k, f * -1.72, 4.1, [(0, 0), (.5, 0), (.5, .02)], '#c7b083', 12)
        s.block(0, f * -1.78, 6.1, 4.4, .12, 1.1, '#cdb88c', 0)
        for r in range(3):
            s.block(0, f * -1.86, 6.3 + r * .28, 3.6 - r * .3, .05, .12, '#8d7650', 0)
    for x in (-5.4, 5.4):
        s.block(x - math.copysign(.02, x), 0, 0, .06, 3.4, 5.2, C, 0)
    q.out(s)
    s.block(0, 0, 5.2, 11.4, 4.2, .4, CREAM, .05)
    s.block(0, 0, 5.6, 10.6, 3.3, 1.9, C)
    s.block(0, 0, 7.5, 11, 3.7, .3, CREAM, .05)
    return s.done()


COLS = ('#e8a45c', '#d9774a', '#efc988', '#e39b7a', '#f0dcae', '#cf8a52')


def palazzo(kind):
    """Old apartment houses: shutters, balconies, washing. Every side is a front."""
    s = Lot()
    w, d, h, c, c2 = ((9, 7.6, 7.2, COLS[0], '#4f7a5c'), (12, 7.4, 6.2, COLS[3], '#5a6f58'), (8, 8.6, 7.6, COLS[2], '#7a4a34'), (10.4, 7.6, 6.8, COLS[1], '#3f6f66'))[kind]
    s.block(0, 0, 0, w + .2, d + .2, .9, '#c9b48c', .05)
    s.block(0, 0, .9, w, d, h - .9, c)
    s.block(0, 0, h * .44, w + .16, d + .16, .16, CREAM, 0)
    s.block(0, 0, h - .3, w + .6, d + .6, .3, CREAM, .05)
    if kind == 2:  # a roof terrace with lemon trees
        s.block(0, 0, h, w - .3, d - .3, .12, '#c8764e', 0)
        for q in (-1, 1):
            s.block(q * (w / 2 - .1), 0, h, .3, d + .1, .6, c, .03)
            s.block(0, q * (d / 2 - .1), h, w + .1, .3, .6, c, .03)
        for x, y in ((-2.6, 2.6), (2.6, 2.4), (2.7, -2.5)):
            s.spin(x, y, h + .1, [(0, 0), (.3, 0), (.42, .55), (0, .55)], TILE, 10)
            s.round.append(ball((x, y, h + 1.1), .55, mat('#4f8a48'), seg=8))
            for i in range(4):
                s.round.append(ball((x + math.cos(i * 1.7) * .5, y + math.sin(i * 1.7) * .5, h + 1.0 + .2 * (i % 3)), .11, mat('#ffd84a'), seg=6))
        s.block(-2.2, -2, h + .1, 1.7, 1, .7, CREAM, .05)
        for i in range(5):
            s.log((-3.4 + i * .75, -3.4, h + 2.0), (-3.4 + i * .75, -.6, h + 2.0), .05)
        for x, y in ((-3.4, -3.3), (-.4, -3.3), (-3.4, -.7), (-.4, -.7)):
            s.log((x, y, h), (x, y, h + 2), .06)
    else:
        tiled(s, 0, 0, h, w, d, 1.25 if kind != 1 else 1.05, c=TILE)
        s.block(w * .24, d * .16, h + .5, .9, .7, 1.3, c, .04)
        s.block(w * .24, d * .16, h + 1.8, 1.1, .9, .14, TILE2, .02)
    rnd = random.Random(kind + 3)
    for f, (span, off, turn) in enumerate(((w, d / 2, 0), (d, w / 2, math.pi / 2), (w, d / 2, math.pi), (d, w / 2, -math.pi / 2))):
        n = max(2, int(span / 2.5))
        put = lambda a, b=0: (a * math.cos(turn) + (off + b) * math.sin(turn), a * math.sin(turn) - (off + b) * math.cos(turn))
        door_ = n // 2
        for i in range(n):
            a = (i - (n - 1) / 2) * span / n
            up = h * .44 + .75
            lit = rnd.random() < .5
            s.window(*put(a, .02), up, .95, 1.55, turn, lit=lit, frame=CREAM)
            for q in (-1, 1):
                s.bit(*put(a + q * .86, .1), up - .05, .52, .09, 1.65, c2, turn)
            if (i + f + kind) % 3 == 0:  # balcony with geraniums
                s.bit(*put(a, .5), up - .3, 1.9, .9, .12, CREAM, turn)
                s.bit(*put(a, .92), up + .35, 1.9, .06, .07, '#2b2f33', turn)
                for k in range(5):
                    s.bit(*put(a - .85 + k * .425, .92), up - .2, .05, .05, .58, '#2b2f33', turn)
                for k in range(3):
                    s.round.append(ball((*put(a - .55 + k * .55, .84), up + .1), (.26, .2, .2), mat(('#e8402c', '#ff7a9c', '#e8402c')[k]), seg=6))
            if i == door_:
                x, y = put(a, .03)
                s.block(x, y, 0, *((1.5, .2) if not f % 2 else (.2, 1.5)), 2.35, CREAM, .03)
                x, y = put(a, .1)
                s.block(x, y, 0, *((1.1, .16) if not f % 2 else (.16, 1.1)), 2.1, c2, .02)
            elif f in (0, 1) and kind in (1, 3):  # shop windows under an awning
                x, y = put(a, .06)
                s.neon(x, y, .75, *((1.7, .1) if not f % 2 else (.1, 1.7)), 1.45, LIT)
                for k in range(4):
                    s.bit(*put(a - .75 + k * .5, .5), 2.3 - .02, .5, 1.1, .09, ('#c8402c', CREAM)[k % 2] if kind == 1 else ('#2f7d4a', CREAM)[k % 2], turn)
            else:
                s.window(*put(a, .02), 1.0, .9, 1.25, turn, lit=not lit, frame=CREAM)
    if kind in (0, 3):  # ivy up one corner
        for i in range(16):
            s.round.append(ball((w / 2 - rnd.uniform(-.1, .1 + 1.5 * (i % 3 == 0)), -d / 2 - .05, .3 + i * .34), (rnd.uniform(.35, .6), .22, rnd.uniform(.3, .5)), mat(('#5a8f4a', '#4c7d42')[i % 2]), seg=6))
    return s.done()


def forum():
    """What is left of the middle of the ancient world."""
    s = Lot()
    rnd = random.Random(8)
    s.block(0, 0, 0, 32, 18, .14, '#cdb990', .03)
    for i in range(60):  # paving, half of it grown over
        s.block(rnd.uniform(-15, 15), rnd.uniform(-8.4, 8.4), .12, rnd.uniform(1, 2.2), rnd.uniform(.8, 1.5), .06 + rnd.random() * .06, ('#d9c8a2', '#c2ad82', '#e4d6b4')[i % 3], .02, rnd.uniform(-.1, .1))
    # Saturn's temple: eight columns still holding up a beam
    s.block(-7.5, 2.4, .1, 13, 7.4, 1.4, '#bfa273')
    s.block(-7.5, 2.4, 1.5, 13.4, 7.8, .2, CREAM, .04)
    for i in range(6):
        s.column(-12.8 + i * 2.12, -.6, 1.7, 5.0, .42)
    for x in (-12.8, -2.2):
        s.column(x, 2, 1.7, 5.0, .42)
    s.block(-7.5, -.6, 6.7, 11.8, 1.0, .95, '#e0cfa8', .05)
    s.block(-7.5, -.6, 7.65, 12.4, 1.3, .25, CREAM, .04)
    for x in (-12.8, -2.2):
        s.block(x, 1.0, 6.7, 1.0, 3.4, .95, '#e0cfa8', .05)
    s.block(-11, -.6, 7.9, 3.2, .8, .6, '#d0bd92', .05, .03)
    # three columns that stand together, and the rows that do not
    for x in (4, 6, 8):
        s.column(x, 5, .8, 6.2, .44)
    s.block(6, 5, .1, 6, 2.2, .7, '#c7ae80')
    s.block(6, 5, 7.0, 5.2, 1.1, .8, '#e0cfa8', .05)
    for i in range(8):
        h = (.8, 2.4, 1.2, 3.4, .6, 1.8, 2.8, .9)[i]
        s.column(-1 + i * 2.1, -5.8, .15, h, .4)
        s.block(-1 + i * 2.1, -5.8, .1, 1.1, 1.1, .2, SHADE, .02)
    for x, y, l, a in ((0, -1.4, 3.6, .5), (3.6, -2.4, 2.4, 1.9), (11, .4, 3.2, 2.7), (12.6, -3.2, 1.8, .2)):
        d = V((math.cos(a), math.sin(a), 0)) * l / 2
        s.log(V((x, y, .55)) - d, V((x, y, .55)) + d, .44, '#e6dbc0')
    for i in range(22):
        s.block(rnd.uniform(-14, 15), rnd.uniform(-8.6, 8), .12, rnd.uniform(.5, 1.3), rnd.uniform(.5, 1.1), rnd.uniform(.3, .9), ('#d9c49a', '#c9ae7e', '#eadfc6')[i % 3], .06, rnd.random() * 3)
    # a round temple, a third of it there
    s.spin(12, 4.4, .1, [(3.3, 0), (3.3, .5), (2.9, .5), (2.9, .9), (0, .9)], '#d3bf95', 24)
    for i in range(5):
        a = 1.4 + i * .5
        s.column(12 + math.cos(a) * 2.4, 4.4 + math.sin(a) * 2.4, 1.0, 4.2, .28)
        if i < 4:
            b = a + .25
            s.block(12 + math.cos(b) * 2.4, 4.4 + math.sin(b) * 2.4, 5.2, 1.5, .8, .6, '#e0cfa8', .04, b + math.pi / 2)
    robe(s, -13.4, -5, .1, 2.6)
    robe(s, 15, -7, .1, 2.2)
    for i in range(14):
        x, y = rnd.uniform(-15, 15), rnd.uniform(-8.6, 8.6)
        s.round.append(ball((x, y, .2), (rnd.uniform(.3, .7), rnd.uniform(.3, .7), .3), mat(('#6f9a50', '#84a85c')[i % 2]), seg=6))
    return s.done()


def aqueduct():
    """Four bays, two storeys; the game lines up as many as it needs."""
    s, q = Lot(), Soup()
    L = 24
    for z, h, n, c, d in ((0, 5, 4, TRAV2, 1.5), (5.3, 2.5, 8, TRAV, 1.2)):
        for i in range(n):
            x0, x1 = -L / 2 + i * L / n, -L / 2 + (i + 1) * L / n
            bay(q, (x0, -d), (x1, -d), z, h, d * 2, c, back=None, open_=.72, spring=.5)
            bay(q, (x1, d), (x0, d), z, h, .01, c, back=None, open_=.72, spring=.5)
        s.block(0, 0, z + h, L, d * 2 + .5, .3, CREAM if z else '#e2cfa8', .03)
    s.block(0, 0, 8.1, L, 1.9, .5, TRAV2, .04)
    s.block(0, 0, 8.6, L, 1.1, .06, '#5fc4dc', 0)
    q.out(s)
    rnd = random.Random(12)
    for i in range(9):
        s.round.append(ball((rnd.uniform(-11, 11), -1.6, rnd.uniform(4.6, 5.6)), (rnd.uniform(.3, .8), .3, rnd.uniform(.3, .7)), mat('#6f9a50'), seg=6))
    return s.done()


def navona():
    """Four river gods and a borrowed obelisk."""
    s = Lot()
    for r, z, c in ((6.2, 0, SHADE), (5.6, .25, CREAM)):
        s.spin(0, 0, z, [(r, 0), (r, .35), (r - .5, .35), (r - .5, .1)] if z else [(r, 0), (r, .28), (0, .28)], c, 36)
    s.round.append(lathe([(5.15, 0), (0, 0)], mat('#4cc3dc'), (0, 0, .5), sub=0, seg=36))
    rnd = random.Random(6)
    for i in range(18):
        a = i / 18 * TAU
        r = 1.5 + rnd.random() * .7
        s.round.append(ball((math.cos(a) * r, math.sin(a) * r, .6 + rnd.random() * 1.0), (rnd.uniform(.5, .9), rnd.uniform(.5, .9), rnd.uniform(.5, .8)), mat(('#d9caa6', '#c8b68e', '#e6dabc')[i % 3]), (0, 0, a), 8))
    s.block(0, 0, 1.6, 2, 2, 1.0, MARBLE)
    s.block(0, 0, 2.6, 2.3, 2.3, .2, CREAM, .03)
    s.flat.append(lathe([(.72, 0), (.4, 5.4), (0, 6.1)], mat('#c98d63'), (0, 0, 2.8), (0, 0, math.pi / 4), sub=0, seg=4))
    for i in range(4):
        a = i * math.pi / 2 + .78
        m = Matrix.LocRotScale(V((math.cos(a) * 2.2, math.sin(a) * 2.2, 1.0)), Euler((0, 0, a + math.pi / 2)), V((1.1, 1.1, 1.1)))
        o = low(blob([tube([(0, .2, .2), (0, .25, .9), (0, .1, 1.3)], [.34, .36, .24]), ball((0, .02, 1.72), (.2, .21, .24)), ball((0, -.14, 1.58), (.14, .1, .2)), tube([(.18, .1, .2), (.3, -.7, .4), (.3, -.9, -.4)], [.2, .17, .11]), tube([(-.18, .1, .2), (-.4, -.8, .2), (-.5, -1.3, -.1)], [.2, .17, .11]), tube([(.3, .15, 1.25), (.8, -.1, 1.4), (1.0, -.4, 1.9)], [.13, .11, .08]), tube([(-.3, .15, 1.25), (-.7, .2, .8), (-.6, -.1, .3)], [.13, .11, .08])], mat(MARBLE), .06, 3), 700)
        o.data.transform(m)
        s.round.append(o)
        b = a + .78
        for k in range(3):
            s.round.append(ball((math.cos(b) * (2.2 + k * .5), math.sin(b) * (2.2 + k * .5), 1.0 - k * .16), (.34, .34, .4 - k * .06), mat(('#d8f7fb', '#a9e6f1')[k % 2]), seg=8))
    return s.done()


def bridge_angel():
    s = Lot()
    s.block(0, 0, 0, 1.1, 1.1, 1.8, WARM)
    s.block(0, 0, 1.8, 1.4, 1.4, .18, CREAM, .03)
    robe(s, 0, 0, 1.95, 2.3, wings=True)
    return s.done()


ALL = dict(colosseum=colosseum, pantheon=pantheon, trevi=trevi, vittoriano=vittoriano, castel=castel, basilica=basilica, spanish_steps=spanish_steps, triumph=triumph,
           palazzo0=lambda: palazzo(0), palazzo1=lambda: palazzo(1), palazzo2=lambda: palazzo(2), palazzo3=lambda: palazzo(3), forum=forum, aqueduct=aqueduct, navona=navona, bridge_angel=bridge_angel)
