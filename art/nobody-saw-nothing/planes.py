"""The Air Force. The fighter follows the one in Gordon Lafler's "Let's race him" cartoon.

Nose along -Y, Z up, in game units. Moving pieces come back separately with their pivots.
"""
from kit import *
from kit import _new

GREY, PALE, DARK, RED, BLUE, WHITE = '#aebdc4', '#ccd7da', '#3a474e', '#d8432c', '#2b5fa0', '#f4eedd'
OLIVE, MOSS, SAND = '#7d8a5c', '#66734a', '#d9c98f'


def loft(secs, m, seg=36, sub=6):
    """Skin over cross sections (y, centre z, half width, half height, squareness), eased between them."""
    def at(i, t):
        g = lambda k: secs[max(0, min(len(secs) - 1, k))]
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        return [.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)]
    rings = [at(i, k / sub) for i in range(len(secs) - 1) for k in range(sub)] + [list(secs[-1])]
    vs, fs = [], []
    for y, z, w, h, e in rings:
        for k in range(seg):
            a = k / seg * math.tau
            c, s = math.cos(a), math.sin(a)
            vs.append((math.copysign(abs(c) ** (2 / e), c) * max(w, .002), y, z + math.copysign(abs(s) ** (2 / e), s) * max(h, .002)))
    n = len(rings)
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    fs += [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]
    me = bpy.data.meshes.new('loft')
    me.from_pydata(vs, [], fs)
    o = _new(me, 'loft', m)
    outward(o)
    return o


def outward(o):
    import bmesh
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()


def slab(pts, thick, m, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.05, seg=3, flip=False):
    """A flat outline (x, y) with rounded edges: wings, fins, badges."""
    if flip:
        pts = [(-x, y) for x, y in pts]
    n = len(pts)
    vs = [(x, y, -thick / 2) for x, y in pts] + [(x, y, thick / 2) for x, y in pts]
    fs = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new('slab')
    me.from_pydata(vs, [], fs)
    o = _new(me, 'slab', m)
    outward(o)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method = min(bevel, thick * .48), seg, 'ANGLE'
    o.matrix_world = Matrix.LocRotScale(V(loc), Euler(rot), None)
    bpy.context.view_layer.update()
    return flat_shade(apply(o))


def flat_shade(o):
    """Big flat faces keep flat normals next to the rounded edge."""
    w = o.modifiers.new('w', 'WEIGHTED_NORMAL')
    w.keep_sharp = True
    return apply(o)


def star(r):
    return [(math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .42), -math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else .42)) for i in range(10)]


def badge(r, loc, rot=(0, 0, 0)):
    """Star in a roundel with bars, lying on +Z."""
    q = Matrix.LocRotScale(V(loc), Euler(rot), None)
    disc = [(math.sin(a) * r, math.cos(a) * r) for a in [i / 28 * math.tau for i in range(28)]]
    bar = lambda w, h: [(-w, -h), (w, -h), (w, h), (-w, h)]
    o = [slab(bar(r * 1.98, r * .4), .03, mat(BLUE), (0, 0, 0), bevel=0), slab(bar(r * 1.86, r * .28), .03, mat(WHITE), (0, 0, .008), bevel=0),
         slab(disc, .03, mat(BLUE), (0, 0, .016), bevel=0), slab(star(r * .9), .03, mat(WHITE), (0, 0, .024), bevel=0)]
    for p in o:
        p.data.transform(q)
    return o


def aviator(helmet=PALE, stripe=RED):
    """Big helmet, dark visor and oxygen mask; pivot is the neck at the origin."""
    skin_ = mat('#e8a27a')
    return [ball((0, 0, .3), (.33, .35, .34), mat(helmet)), ball((0, -.15, .3), (.265, .24, .17), mat(DARK)), ball((0, -.24, .13), (.15, .16, .12), mat('#5d6a52')),
            tube([(0, -.36, .1), (.08, -.4, -.05), (.2, -.2, -.2)], .045, mat('#4a5548')), tube([(0, .35 * -math.cos(a), .3 + .34 * math.sin(a)) for a in [.75 + k * .2 for k in range(12)]], .035, mat(stripe)),
            ball((-.32, 0, .27), (.07, .12, .12), mat(stripe), seg=18), ball((.32, 0, .27), (.07, .12, .12), mat(stripe), seg=18), ball((0, .04, -.16), (.36, .27, .2), mat('#6b7a4a')), ball((0, -.12, .03), (.15, .15, .14), skin_, seg=20)]


def missile():
    """Points along -Y, middle at the origin."""
    o = [loft([(-.95, 0, .01, .01, 2), (-.78, 0, .1, .1, 2), (-.55, 0, .135, .135, 2), (.8, 0, .135, .135, 2)], mat(WHITE), 20, 4), loft([(-.965, 0, .005, .005, 2), (-.8, 0, .1, .1, 2), (-.66, 0, .14, .14, 2)], mat(RED), 20, 4), tube([(0, .7, 0), (0, .86, 0)], .1, mat(DARK), caps=False), loft([(.42, 0, .145, .145, 2), (.52, 0, .145, .145, 2)], mat(RED), 20, 1)]
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        o += [slab([(0, .28), (.3, .62), (.3, .86), (0, .82)], .05, mat(DARK), rot=(0, a, 0), bevel=.02), slab([(0, -.42), (.24, -.2), (.24, -.1), (0, -.12)], .05, mat(DARK), rot=(0, a, 0), bevel=.02)]
    return o


def jet():
    g, p, d = mat(GREY), mat(PALE), mat(DARK)
    body = loft([(-2.65, .1, .3, .22, 2), (-2.1, .17, .44, .34, 2), (-1.3, .26, .6, .5, 2.1), (-.3, .28, .74, .58, 2.4), (.9, .26, .78, .6, 2.6), (2.0, .24, .72, .57, 2.3), (2.75, .24, .6, .54, 2)], g)
    nose = loft([(-4.35, -.14, .015, .015, 2), (-4.1, -.1, .075, .07, 2), (-3.4, .0, .2, .16, 2), (-2.6, .11, .315, .235, 2)], d)
    intake = loft([(-1.35, -.42, .42, .25, 3), (-1.1, -.43, .47, .3, 3), (.2, -.34, .55, .36, 2.8), (1.6, -.12, .45, .32, 2.4), (2.3, .1, .3, .25, 2)], p)
    mouth = loft([(-1.4, -.42, .34, .175, 3), (-1.2, -.42, .34, .18, 3)], mat('#14181a'), sub=1)
    o = [body, nose, intake, mouth]
    # spine running from the canopy into the tail
    o.append(loft([(-.45, .72, .3, .2, 2), (.4, .76, .33, .22, 2), (1.6, .74, .26, .24, 2), (2.6, .66, .16, .2, 2)], g, 24))
    for s in (-1, 1):
        f = s < 0
        # wing root blends forward along the body, then the cropped triangle of the drawing
        o.append(slab([(.45, -2.0), (.98, -.55), (.98, 1.7), (.45, 1.8)], .13, g, (0, 0, .16), bevel=.05, flip=f))
        o.append(slab([(.7, -.85), (3.0, .75), (3.0, 1.45), (.7, 1.62)], .15, g, (0, 0, .15), bevel=.06, flip=f))
        o.append(slab([(.95, 1.36), (2.72, 1.25), (2.72, 1.56), (.95, 1.75)], .13, p, (0, 0, .15), bevel=.05, flip=f))  # flaperon
        o.append(slab([(1.02, -.72), (2.86, .57), (2.86, .72), (1.02, -.5)], .165, p, (0, 0, .15), bevel=.05, flip=f))  # leading edge
        o.append(slab([(.5, 1.95), (1.78, 2.6), (1.78, 3.05), (.5, 2.95)], .12, g, (0, 0, .12), bevel=.05, flip=f))  # tailplane
        o.append(slab([(1.45, 2.43), (1.8, 2.61), (1.8, 3.06), (1.45, 3.03)], .135, mat(RED), (0, 0, .12), bevel=.05, flip=f))
        o.append(slab([(0, 0), (.62, .3), (.62, .62), (0, .72)], .09, d, (s * .36, 1.95, -.18), (0, math.pi / 2 + s * .35, 0), bevel=.035))  # ventral fin
        o.append(tube([(s * 3.04, .55, .15), (s * 3.04, 1.5, .15)], .06, d))  # rail for the tip missile
        # drop tank on a pylon
        o.append(loft([(-1.1, -.38, .01, .01, 2), (-.75, -.38, .18, .18, 2), (-.1, -.38, .27, .27, 2), (.7, -.38, .25, .25, 2), (1.5, -.38, .03, .03, 2)], p, 22))
        o[-1].data.transform(Matrix.Translation((s * 1.62, 0, 0)))
        o.append(slab([(-.12, -.3), (.12, .1), (.12, .75), (-.12, .75)], .09, d, (s * 1.62, 0, -.02), (0, math.pi / 2, 0), bevel=.03))
        o += badge(.3, (s * 1.92, .72, .215))
        o += badge(.2, (s * .775, 1.05, .32), (math.pi / 2, 0, s * math.pi / 2))
    # the tall swept tail, with the band
    fin = lambda pts, t, m: slab(pts, t, m, (0, 0, 0), (0, -math.pi / 2, 0), bevel=.05)
    o.append(fin([(.7, 1.15), (1.05, 1.62), (2.85, 2.72), (2.85, 3.3), (.7, 3.02)], .14, g))
    o.append(fin([(2.38, 2.41), (2.88, 2.72), (2.88, 3.33), (2.38, 3.25)], .165, mat(RED)))
    o.append(fin([(1.22, 1.72), (1.42, 1.84), (1.42, 3.12), (1.22, 3.09)], .16, d))
    o.append(tube([(0, 2.85, .82), (0, 3.2, .82)], [.12, .06], d))
    # nozzle: dark petals with a hot middle
    o.append(lathe([(.54, 0), (.6, .12), (.56, .42), (.46, .72), (.4, .72), (.42, .3), (0, .24)], d, (0, 2.62, .24), (-math.pi / 2, 0, 0), sub=1, seg=32))
    o.append(lathe([(.565, .2), (.605, .22), (.605, .32), (.565, .34)], mat('#7b878b'), (0, 2.62, .24), (-math.pi / 2, 0, 0), sub=0, seg=32))
    o.append(ball((0, 2.92, .24), (.36, .06, .36), mat('#ffb65a', glow=2), seg=20))
    # cockpit: dark tub, seat, sill, gun port, pitot, wing lights
    o += [ball((0, -1.42, .62), (.36, .84, .2), mat('#1d2529')), box((0, -.95, .92), (.4, .14, .56), mat('#7a3f2c'), (-.2, 0, 0), .05), box((0, -1.98, .82), (.4, .16, .2), d, (.5, 0, 0), .05)]
    o.append(tube([(math.sin(a) * .56, -1.4 + math.cos(a) * 1.09, .68 + .06 * math.cos(a)) for a in [k / 20 * math.tau for k in range(20)]], .055, d, close=True))
    o.append(tube([(0, -4.3, -.14), (0, -4.75, -.17)], .022, mat('#7b878b')))
    o += [ball((-3.0, .85, .24), .07, mat('#ff4a30', glow=2), seg=14), ball((3.0, .85, .24), .07, mat('#7dff8a', glow=2), seg=14)]
    glass = [ball((0, -1.4, .66), (.57, 1.12, .9), mat('#9fdcec'), seg=36)]
    return o, glass, [0, -1.32, .78, .76]


def scout():
    g, m, d = mat(OLIVE), mat(MOSS), mat(DARK)
    o = [loft([(-2.62, .02, .36, .36, 2), (-2.4, .02, .5, .5, 2.1), (-1.7, .05, .6, .6, 2.3), (-.6, .1, .64, .68, 2.6), (.6, .12, .56, .58, 2.4), (1.9, .2, .3, .34, 2.1), (3.05, .3, .1, .14, 2)], g)]
    o.append(loft([(-2.66, .02, .4, .4, 2), (-2.58, .02, .52, .52, 2), (-2.2, .03, .585, .585, 2.1), (-2.08, .03, .58, .58, 2.1)], mat(SUN_), 32, 3))
    o += [ball((x, -2.62, .03), (.13, .06, .12), mat('#14181a'), seg=16) for x in (-.24, .24)]
    # high wing in one plank with rounded, bright tips
    w = [(-4.3, -.95), (-4.45, -.6), (-4.4, .2), (-4.1, .42), (4.1, .42), (4.4, .2), (4.45, -.6), (4.3, -.95), (3.9, -1.08), (-3.9, -1.08)]
    o.append(slab(w, .2, g, (0, 0, 1.12), bevel=.09))
    for s in (-1, 1):
        f = s < 0
        o.append(slab([(3.35, -1.09), (3.9, -1.1), (4.32, -.97), (4.47, -.6), (4.42, .21), (4.1, .44), (3.35, .44)], .215, mat(SUN_), (0, 0, 1.12), bevel=.09, flip=f))
        o.append(slab([(1.1, .1), (3.1, .1), (3.1, .5), (1.1, .5)], .17, m, (0, 0, 1.12), bevel=.07, flip=f))
        o += badge(.36, (s * 2.25, -.42, 1.22))
        o += [tube([(s * .52, -.5, -.18), (s * 2.3, -.45, 1.02)], .06, m), tube([(s * .52, .0, -.14), (s * 2.3, -.1, 1.02)], .05, m)]
        o.append(slab([(.1, 2.35), (1.5, 2.55), (1.62, 2.85), (1.5, 3.05), (.1, 3.15)], .12, g, (0, 0, .36), bevel=.05, flip=f))
        # fat tyres in spats
        o += [tube([(s * .4, -1.1, -.35), (s * .92, -1.2, -.95)], .07, m), tube([(s * .82, -1.2, -1.02), (s * 1.06, -1.2, -1.02)], .33, mat('#1d2529'), caps=False), ball((s * .94, -1.08, -.86), (.19, .5, .26), mat(SUN_), seg=24)]
        o.append(tube([(s * .81 if s > 0 else -.81, -1.2, -1.02), (s * 1.08, -1.2, -1.02)], .14, mat(PALE), caps=False))
        o.append(tube([(s * .45, -2.1, -.32), (s * .62, -1.75, -.5)], .07, d))
    fin = lambda pts, t, c: slab(pts, t, c, rot=(0, -math.pi / 2, 0), bevel=.05)
    o += [fin([(.3, 1.8), (.75, 2.25), (1.5, 2.6), (1.68, 2.85), (1.6, 3.2), (.2, 3.25)], .13, g), fin([(.2, 2.95), (1.62, 2.95), (1.6, 3.24), (.2, 3.3)], .15, mat(RED))]
    # cabin frame, seat, searchlight slung underneath
    o += [ball((0, -.75, .55), (.5, .8, .2), mat('#1d2529')), box((0, -.18, .78), (.5, .14, .5), mat('#7a3f2c'), (-.15, 0, 0), .05), box((0, .28, .85), (.95, .5, .5), g, (.3, 0, 0), .16)]
    o += [tube([(s * .5, -1.5, .55), (s * .44, -.95, 1.05)], .045, m) for s in (-1, 1)]
    o += [lathe([(0, 0), (.2, .02), (.3, .16), (.34, .36), (.3, .36), (0, .32)], d, (0, -.5, -.52), (math.pi, 0, 0), sub=1, seg=24), ball((0, -.5, -.86), (.28, .28, .06), mat('#fff3c4', glow=2), seg=20)]
    glass = [ball((0, -.85, .72), (.52, .82, .42), mat('#9fdcec'), seg=32)]
    return o, glass, [0, -.85, .5, .62]


SUN_ = '#e9b23c'


def spinner():
    """Three paddle blades and a cone; spins about Y."""
    o = [lathe([(0, .42), (.1, .36), (.2, .18), (.23, 0), (0, 0)], mat(RED), rot=(math.pi / 2, 0, 0), sub=1, seg=24)]
    for k in range(3):
        a = k * math.tau / 3
        o += [slab([(-.07, .12), (-.14, .7), (-.1, 1.22), (.1, 1.22), (.14, .7), (.07, .12)], .07, mat(DARK), rot=(math.pi / 2, a, 0), bevel=.03), slab([(-.115, 1.02), (-.1, 1.24), (.1, 1.24), (.115, 1.02)], .085, mat(SUN_), rot=(math.pi / 2, a, 0), bevel=.03)]
    return o


def heli():
    g, m, d = mat(OLIVE), mat(MOSS), mat(DARK)
    o = [loft([(-2.62, -.6, .2, .1, 2), (-2.42, -.6, .64, .27, 2.2), (-1.7, -.58, 1.04, .4, 2.5), (-.5, -.52, 1.1, .5, 2.6)], g), slab([(math.cos(a) * 1.02, math.sin(a) * .88) for a in [k / 30 * math.tau for k in range(30)]], .06, mat('#1d2529'), (0, -.53, .05), (math.pi / 2, 0, 0), bevel=0), loft([(-.5, 0, 1.08, .95, 2.5), (-.35, 0, 1.14, 1.0, 2.6), (0, 0, 1.18, 1.05, 2.7), (.9, .08, 1.08, .98, 2.5), (1.7, .28, .72, .66, 2.2), (2.4, .45, .36, .36, 2), (4.0, .6, .24, .26, 2), (5.3, .72, .15, .18, 2)], g)]
    o.append(loft([(-.75, 1.05, .3, .15, 2.2), (-.35, 1.18, .55, .32, 2.4), (.5, 1.2, .58, .34, 2.4), (1.4, 1.0, .32, .26, 2)], m, 28))  # engine hump
    o += [ball((x, -.66, 1.15), (.17, .08, .15), mat('#14181a'), seg=16) for x in (-.27, .27)]
    o.append(tube([(.35, 1.35, 1.12), (.5, 1.7, 1.2)], [.15, .17], d))
    fin = lambda pts, t, c: slab(pts, t, c, rot=(0, -math.pi / 2, 0), bevel=.05)
    o += [fin([(.5, 4.6), (1.95, 5.35), (2.1, 5.6), (2.0, 5.85), (.6, 5.55)], .15, g), fin([(1.5, 5.12), (1.98, 5.36), (2.12, 5.6), (2.02, 5.88), (1.5, 5.75)], .17, mat(RED))]
    for s in (-1, 1):
        o.append(slab([(.1, 3.75), (1.15, 3.9), (1.15, 4.3), (.1, 4.35)], .1, m, (0, 0, .58), bevel=.04, flip=s < 0))
        o += [tube([(s * 1.12, -1.75, -1.2), (s * 1.12, -1.45, -1.5), (s * 1.12, .2, -1.55), (s * 1.12, 1.25, -1.52)], .09, d)]
        o += [tube([(s * .7, y, -.75), (s * 1.0, y, -1.0), (s * 1.12, y, -1.5)], .065, d) for y in (-.75, .65)]
        o.append(box((s * 1.16, .28, .04), (.1, 1.02, 1.1), mat('#1d2529'), (0, 0, 0), .04))  # open side door
        o.append(tube([(s * 1.19, -.3, .66), (s * 1.19, .86, .66)], .045, m))
        o += [tube([(s * 1.2, .25, -.12), (s * 1.5, -.35, -.18)], .075, d), box((s * 1.2, .3, -.12), (.2, .4, .2), d, (0, 0, 0), .04)]  # door gun
        o += badge(.19, (s * .575, 1.98, .36), (math.pi / 2, 0, s * (math.pi / 2 + .47)))
        x = s * .5
        o += [box((x, -.78, .2), (.56, .15, .84), mat('#7a3f2c'), (-.12, 0, 0), .07), box((x, -1.08, -.2), (.56, .56, .14), mat('#7a3f2c'), (0, 0, 0), .06), box((x, -.76, .7), (.34, .13, .2), mat('#94523a'), (-.12, 0, 0), .06)]
        o += [tube([(x, -1.62, -.42), (x, -1.58, -.12), (x, -1.5, .1)], .035, d), ball((x, -1.49, .14), (.065, .065, .085), mat(RED), seg=14)]  # stick
        o += [tube([(x + s * .3, -1.0, -.3), (x + s * .3, -1.3, -.08)], .035, d), tube([(x + s * .3, -1.24, -.12), (x + s * .3, -1.36, -.04)], .055, mat(SUN_))]  # collective
        # dials facing each seat
        for k, c in ((-.3, '#8dffb0'), (-.1, '#ffd27a'), (.08, '#9fe8ff')):
            k *= s
            o += [ball((x + k, -1.83, .16), (.085, .05, .085), mat(PALE), (-.35, 0, 0), seg=18), ball((x + k, -1.79, .165), (.062, .045, .062), mat(c, glow=1.1), (-.35, 0, 0), seg=16)]
    o += badge(.3, (0, .55, 1.545))
    o.append(ball((0, -1.45, -.3), (.98, .95, .1), mat('#1d2529')))  # floor
    # instrument panel with a hood, centre console with levers and lit buttons, switches overhead
    o += [box((0, -1.94, .06), (1.24, .22, .46), d, (.2, 0, 0), .09), box((0, -1.91, .32), (1.3, .34, .07), mat('#1a2023'), (.16, 0, 0), .035), box((0, -1.42, -.1), (.26, .9, .3), d, (.12, 0, 0), .05)]
    for k in range(4):
        for q in (-1, 1):
            o.append(ball((q * .06, -1.72 + k * .13, .09 - k * .016), (.034, .034, .022), mat(('#ff5a3c', '#8dffb0', '#ffd27a', '#9fe8ff')[(k + (q > 0)) % 4], glow=1.1), seg=10))
    o += [t for q in (-1, 1) for t in (tube([(q * .06, -1.14, .02), (q * .06, -1.2, .2)], .02, mat(PALE)), ball((q * .06, -1.2, .22), .045, mat(RED if q < 0 else SUN_), seg=12))]
    # window frames that follow the bubble
    C, R = (0, -1.0, .02), (1.1, 1.58, 1.0)
    on_glass = lambda lon, lat: (C[0] + R[0] * math.sin(lon) * math.cos(lat), C[1] - R[1] * math.cos(lon) * math.cos(lat), C[2] + R[2] * math.sin(lat))
    # bars run from a ring at the nose back into the body, where a hoop closes the edge of the glass
    bar = lambda phi, t: (C[0] + R[0] * math.sin(phi) * math.sin(t), C[1] - R[1] * math.cos(t), C[2] + R[2] * math.cos(phi) * math.sin(t))
    BACK = 1.93
    o += [tube([bar(phi, .4 + (BACK - .4) * k / 16) for k in range(17)], .042, m) for phi in (-1.571, -.8, 0, .8, 1.571)]
    o += [tube([bar(k / 20 * math.tau, .4) for k in range(20)], .042, m, close=True), tube([bar(-1.571 + 3.142 * k / 20, 1.12) for k in range(21)], .042, m), tube([bar(-1.9 + 3.8 * k / 24, BACK - .06) for k in range(25)], .07, m)]
    # solid cap on the nose, where the bars meet
    vs = [(C[0] + (x - C[0]) * 1.03, C[1] + (y - C[1]) * 1.03, C[2] + (z - C[2]) * 1.03) for x, y, z in [bar(0, 0)] + [bar(k / 32 * math.tau, .41 * j / 5) for j in range(1, 6) for k in range(32)]]
    fs = [(0, 1 + k, 1 + (k + 1) % 32) for k in range(32)] + [(1 + j * 32 + k, 33 + j * 32 + k, 33 + j * 32 + (k + 1) % 32, 1 + j * 32 + (k + 1) % 32) for j in range(4) for k in range(32)] + [tuple(129 + k for k in range(32))]
    me = bpy.data.meshes.new('cap')
    me.from_pydata(vs, [], fs)
    o.append(_new(me, 'cap', g))
    outward(o[-1])
    # solid roof over the seats
    F, W_, N = 1.45, 14, 8
    vs = [V(bar(-.8 + 1.6 * i / W_, F + (BACK - F) * j / N)) for j in range(N + 1) for i in range(W_ + 1)]
    n = len(vs)
    vs = [V(C) + (v - V(C)) * k for k in (1.03, .985) for v in vs]
    at = lambda i, j: j * (W_ + 1) + i
    fs = [q for j in range(N) for i in range(W_) for q in ((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)), tuple(n + c for c in (at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j))))]
    rim = [at(i, 0) for i in range(W_)] + [at(W_, j) for j in range(N)] + [at(i, N) for i in range(W_, 0, -1)] + [at(0, j) for j in range(N, 0, -1)]
    fs += [(rim[k], rim[(k + 1) % len(rim)], n + rim[(k + 1) % len(rim)], n + rim[k]) for k in range(len(rim))]
    me = bpy.data.meshes.new('roof')
    me.from_pydata(vs, [], fs)
    o.append(_new(me, 'roof', g))
    outward(o[-1])
    o.append(tube([bar(-.8 + 1.6 * k / 12, F) for k in range(13)], .05, m))
    o += [tube([on_glass(q * (.4 + k * .09), .08 + k * .075) for k in range(5)], .024, d) for q in (-1, 1)]  # wipers
    o += [tube([(0, 0, 1.4), (0, 0, 1.98)], .12, d), lathe([(0, 0), (.34, 0), (.3, .14), (0, .2)], d, (0, 0, 1.5), sub=1, seg=20)]
    o += [lathe([(0, 0), (.24, .02), (.36, .2), (.4, .42), (.35, .42), (0, .36)], d, (0, -1.35, -.72), (math.pi + .35, 0, 0), sub=1, seg=24), ball((0, -1.5, -1.09), (.33, .33, .07), mat('#fff3c4', glow=2), (.35, 0, 0), seg=20), ball((0, .3, -1.05), .08, mat('#ff4a30', glow=2), seg=14)]
    glass = [ball(C, R, mat('#9fdcec'), seg=40)]
    return o, glass, [.5, -1.1, .02, .82]


def heli_crew():
    """The two pilots from the neck down, strapped in with their hands on the sticks."""
    suit, glove, web = mat('#5d7a45'), mat('#4a3a2c'), mat('#d9c98f')
    o = []
    for x in (-.5, .5):
        o.append(ball((x, -1.0, -.1), (.28, .18, .28), suit))
        for q in (-1, 1):
            hand = (x + q * .055, -1.46, .06) if q * x < 0 else (x + q * .27, -1.31, -.04)
            o += [tube([(x + q * .2, -1.0, .03), (x + q * .33, -1.12, -.13), ((x + q * .28 + hand[0]) / 2, -1.27, -.09), hand], [.1, .092, .08, .07], suit), ball(hand, (.08, .09, .08), glove, seg=16)]
            o += [tube([(x + q * .12, -1.0, -.12), (x + q * .14, -1.42, -.08), (x + q * .13, -1.62, -.34)], [.12, .105, .08], suit), ball((x + q * .13, -1.68, -.36), (.075, .13, .07), glove, seg=16)]
            o.append(tube([(x + q * .13, -1.12, .11), (x + q * .1, -1.185, -.06), (x + q * .04, -1.17, -.24)], .028, web))
    return o


def rotor():
    o = [ball((0, 0, 0), (.3, .3, .13), mat(DARK), seg=20)]
    for a in (0, math.pi):
        o += [slab([(.15, -.09), (.8, -.2), (4.6, -.2), (4.6, .2), (.8, .2), (.15, .09)], .08, mat(DARK), rot=(0, 0, a), bevel=.03), slab([(4.0, -.21), (4.65, -.21), (4.65, .21), (4.0, .21)], .095, mat(SUN_), rot=(0, 0, a), bevel=.03)]
    return o


def tail_rotor():  # spins about X
    return [ball((0, 0, 0), (.1, .12, .12), mat(RED), seg=16)] + [slab([(-.09, .08), (-.09, .72), (.09, .72), (.09, .08)], .05, mat(PALE), rot=(a, math.pi / 2, 0), bevel=.02) for a in (0, math.pi)]


# ------------------------------------------------------------------ on the ground
OLIVE, MOSS, SAND = '#7b8a4e', '#5f6e3c', '#c9b684'


def treads(w, l, r=.52):
    """Two rounded track units with road wheels."""
    o = []
    for q in (-1, 1):
        ring = [(q * w, y, z) for y, z in [(-l, .62), (-l * .8, .2), (0, .12), (l * .8, .2), (l, .62), (l * .82, 1.02), (0, 1.06), (-l * .82, 1.02)]]
        for side in (-.22, 0, .22):
            o.append(tube([(x + side, y, z) for x, y, z in ring], .16, mat(DARK), close=True))
        for i in range(14):  # grousers
            a = i / 13
            y = -l * .9 + a * l * 1.8
            for z in (.05, 1.17):
                o.append(box((q * w, y * (.94 if z > 1 else .86), z), (.74, .12, .1), mat('#1c2426'), bevel=0))
        for i in range(5):
            y = (i - 2) * l * .39
            o.append(lathe([(0, 0), (.36, 0), (.36, .3), (.2, .36), (0, .36)], mat(MOSS), (q * (w + .02) - (0 if q > 0 else 0), y, .55), (0, q * math.pi / 2, 0), sub=0, seg=18))
            o.append(ball((q * (w + .4), y, .55), (.07, .12, .12), mat(SAND), seg=10))
        o.append(box((q * w, 0, 1.24), (.95, l * 2.05, .12), mat(OLIVE), bevel=.05))
        o.append(box((q * (w + .44), 0, 1.06), (.07, l * 1.7, .34), mat(OLIVE), bevel=.03))
    return o


def tank():
    g, m, d = mat(OLIVE), mat(MOSS), mat(DARK)
    o = treads(1.3, 2.5)
    o.append(blob([box((0, .1, 1.05), (2.0, 4.7, .85), bevel=.1), box((0, -2.1, .98), (1.9, .9, .6), rot=(.5, 0, 0), bevel=.1), box((0, .3, 1.42), (2.5, 3.6, .34), bevel=.1)], g, .05, 3))
    for q in (-1, 1):
        o += [ball((q * .98, -2.5, 1.36), (.15, .1, .15), mat('#ffe6a0', glow=1.4), seg=14), tube([(q * .98, -2.4, 1.36), (q * .98, -2.2, 1.34)], .17, d)]
        o.append(box((q * 1.32, 1.7, 1.42), (.6, 1.1, .3), m, bevel=.05))
        o.append(tube([(q * .6, 2.55, 1.2), (q * .6, 2.85, 1.35)], .12, d))
    for i in range(6):
        o.append(box((0, 1.4 + i * .16, 1.62), (1.2, .07, .07), d, bevel=.015))
    o.append(box((0, -1.55, 1.62), (.7, .4, .1), m, bevel=.03))
    o += [box((-.3 + i * .3, -2.62, 1.0), (.24, .1, .34), d, rot=(.5, 0, 0), bevel=.03) for i in range(3)]
    return o


def tank_gun():
    """The turret, turning about its own ring; barrel along -Y."""
    g, m, d = mat(OLIVE), mat(MOSS), mat(DARK)
    o = [blob([ball((0, .15, .42), (1.12, 1.35, .46)), box((0, .75, .42), (1.5, 1.1, .5), bevel=.12), ball((0, -.75, .45), (.6, .5, .33))], g, .05, 3),
         tube([(0, -.8, .5), (0, -1.7, .56), (0, -3.6, .7)], [.19, .15, .125], m), tube([(0, -3.5, .69), (0, -4.0, .73)], .2, d), tube([(0, -1.7, .56), (0, -2.1, .59)], .2, m), tube([(0, -3.98, .728), (0, -4.03, .732)], .1, mat('#0c1012'))]
    o += [lathe([(0, 0), (.42, 0), (.44, .1), (.3, .2), (0, .22)], m, (-.38, .35, .82), sub=0, seg=22), lathe([(0, 0), (.36, 0), (.38, .08), (0, .14)], m, (.45, .4, .82), sub=0, seg=22)]
    o += [box((.45, .1, 1.02), (.1, .3, .12), d, bevel=.02), tube([(.45, -.05, 1.08), (.45, -.85, 1.12)], .045, d), tube([(.75, 1.1, .7), (.85, 1.3, 2.6)], [.03, .012], d), ball((.85, 1.3, 2.62), .05, mat(RED), seg=8)]
    o += badge(.3, (1.09, .3, .5), (math.pi / 2, 0, math.pi / 2)) + badge(.3, (-1.09, .3, .5), (math.pi / 2, 0, -math.pi / 2))
    o += [box((0, 1.5, .42), (1.5, .3, .34), mat(SAND), bevel=.09)]
    return o


def launcher():
    """Flat truck for the missile rack."""
    g, m, d = mat(OLIVE), mat(MOSS), mat(DARK)
    o = [box((0, .5, 1.0), (2.2, 5.6, .35), m, bevel=.06), blob([box((0, -2.45, 1.65), (2.2, 1.5, 1.5), bevel=.15), box((0, -3.1, 1.2), (2.1, .9, .75), bevel=.15)], g, .06, 3),
         box((0, -3.18, 2.0), (1.8, .08, .6), mat('#8fc0cc', rough=.1), rot=(-.12, 0, 0), bevel=.03), box((0, -3.6, .85), (2.3, .25, .3), d, bevel=.05), lathe([(0, 0), (1.05, 0), (1.05, .25), (.8, .35), (0, .35)], d, (0, 1.2, 1.18), sub=0, seg=28)]
    for q in (-1, 1):
        o += [box((q * 1.12, -2.35, 2.0), (.06, .8, .55), mat('#8fc0cc', rough=.1), bevel=.02), ball((q * .75, -3.58, 1.2), (.15, .08, .15), mat('#ffe6a0', glow=1.4), seg=12)]
        for y in (-2.5, .4, 1.6, 2.8):
            o += [lathe([(0, 0), (.55, 0), (.58, .1), (.58, .3), (.5, .38), (.2, .32), (0, .36)], d, (q * .82, y, .58), (0, q * math.pi / 2, 0), sub=0, seg=22), ball((q * 1.17, y, .58), (.05, .2, .2), mat(SAND), seg=12)]
        o.append(box((q * 1.0, 1.6, 1.22), (.5, 3.4, .1), g, bevel=.04))
    return o


def rack():
    """Six tubes tipped at the sky, turning about the truck's ring; they face -Y."""
    g, m, d = mat(OLIVE), mat(MOSS), mat(DARK)
    up = Matrix.Translation((0, 0, .65)) @ Matrix.Rotation(-.62, 4, 'X')
    o = [box((0, .2, 0), (2.1, 3.4, 1.25), g, bevel=.1), box((0, -1.35, 0), (2.2, .2, 1.35), m, bevel=.05), box((0, 1.6, 0), (2.2, .2, 1.35), m, bevel=.05)]
    for x in (-.68, 0, .68):
        for z in (-.3, .3):
            o += [lathe([(.27, 0), (.27, .1), (.2, .1), (.2, -.12), (0, -.12)], d, (x, -1.42, z), (math.pi / 2, 0, 0), sub=0, seg=18), ball((x, -1.42, z), (.15, .2, .15), mat(RED), seg=12)]
    for b in o:
        b.data.transform(up)
    return o + [box((q * .8, .3, .4), (.18, .7, .9), d, bevel=.04) for q in (-1, 1)]
