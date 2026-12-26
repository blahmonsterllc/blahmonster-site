"""The inside of the saucer behind the console: lockers, drawers, the hatch people come up through, and everything the crew has kept.
Same frame as desk() in export.py: z = 0 near the middle of the console, the floor at -.52, -Y is the front, angles run round from the front."""
from kit import *

FLOOR = -.52
STEEL, DARK, CREAM, RUST, TEAL, SUN = '#5d7078', '#2a363c', '#e2dac0', '#a8553a', '#3f8f8c', '#f2c04a'


def sector(a0, a1, r0, r1, z0, z1, m, cut=.03):
    """A curved block with its edges taken off."""
    n = max(3, round(abs(a1 - a0) / .07))
    prof = [(r0, z0), (r0, z1 - cut), (r0 + cut, z1), (r1 - cut, z1), (r1, z1 - cut), (r1, z0)]
    k, vs = len(prof), []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        vs += [(math.sin(a) * r, -math.cos(a) * r, z) for r, z in prof]
    fs = [(i * k + q, i * k + q + 1, i * k + k + q + 1, i * k + k + q) for i in range(n) for q in range(k - 1)] + [tuple(range(k))[::-1], tuple(n * k + q for q in range(k))]
    me = bpy.data.meshes.new('sector')
    me.from_pydata(vs, [], fs)
    me.validate()
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.holes_fill(b, edges=b.edges[:], sides=0)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    b.to_mesh(me)
    b.free()
    me.materials.append(m)
    o = bpy.data.objects.new('sector', me)
    bpy.context.collection.objects.link(o)
    return o


def at(a, r, z, objs, turn=0, k=1):
    """Set things down at an angle and radius. Their +Y side looks at the crew."""
    t = Matrix.LocRotScale(V((math.sin(a) * r, -math.cos(a) * r, z)), Euler((0, 0, a + turn)), V((k, k, k)))
    for q in objs:
        q.data.transform(t)
    return objs


def drawer(w, h, c, tag=None, wide=.4):
    c, chrome = mat(c, rough=.45), mat('#c9d2d2', rough=.25, metal=.6)
    o = [box((0, .012, 0), (w, .05, h), c, bevel=.014), tube([(-w * wide / 2, .035, h * .12), (-w * wide / 2, .075, h * .12), (w * wide / 2, .075, h * .12), (w * wide / 2, .035, h * .12)], .013, chrome)]
    return o + ([box((0, .04, -h * .24), (w * .34, .01, h * .16), mat(tag), bevel=.003)] if tag else [])


def lid(w, d, c, latch=True):
    o = [box((0, 0, .008), (w, d, .035), mat(c, rough=.5), bevel=.014)]
    return o + ([box((0, d * .36, .034), (w * .22, .05, .022), mat('#c9d2d2', rough=.25, metal=.6), bevel=.006)] + [ball((s * w * .42, y * d * .38, .028), .012, mat(DARK), seg=8) for s in (-1, 1) for y in (-1, 1)] if latch else [])


def jar(h, goo, cap=STEEL):
    """A tube of something bright, in a steel frame."""
    return [lathe([(0, .05), (.095, .05), (.095, h - .04), (0, h - .04)], mat(goo, glow=1), seg=18, sub=0), lathe([(0, 0), (.12, 0), (.12, .045), (.1, .065), (0, .065)], mat(cap, rough=.35, metal=.5), seg=18, sub=0), lathe([(0, h + .02), (.07, h + .02), (.115, h - .01), (.115, h - .055), (0, h - .055)], mat(cap, rough=.35, metal=.5), seg=18, sub=0)] + [tube([(math.cos(q) * .108, math.sin(q) * .108, .04), (math.cos(q) * .108, math.sin(q) * .108, h - .04)], .01, mat('#c9d2d2', metal=.5)) for q in (.5, 2.6, 4.7)] + [ball((math.cos(i * 2.2) * .09, math.sin(i * 2.2) * .09, .1 + (i * .37 % 1) * (h - .2)), .016, mat('#ffffff', glow=1), seg=8) for i in range(6)]


def duck():
    y = mat('#ffd23f', rough=.35)
    return [blob([ball((0, 0, .07), (.1, .12, .07)), ball((0, .1, .11), (.04, .06, .04), rot=(.6, 0, 0)), ball((0, -.055, .165), .062)], y, .009, 3), ball((0, -.12, .16), (.032, .035, .013), mat('#f08a2a'), seg=12)] + [ball((s * .032, -.105, .185), .011, mat('#1f1a1e'), seg=8) for s in (-1, 1)]


def gnome():
    return [lathe([(0, 0), (.085, 0), (.095, .06), (.06, .17), (0, .18)], mat('#3f7fb8'), seg=16, sub=1), ball((0, -.015, .2), .058, mat('#eab088'), seg=14), blob([ball((0, -.05, .165), (.055, .035, .05)), ball((0, -.055, .12), (.03, .025, .05))], mat('#f7f1e2'), .009, 2), lathe([(0, .4), (.022, .34), (.068, .225), (.0, .215)], mat('#d8382c'), seg=16, sub=1), ball((0, -.075, .2), .016, mat('#e08a6a'), seg=8)]


def cone():
    o = [box((0, 0, .015), (.24, .24, .03), mat('#f0682a'), bevel=.008)]
    for z0, z1, c in ((.03, .13, '#f0682a'), (.13, .2, '#fbf4e6'), (.2, .33, '#f0682a')):
        r = lambda z: .095 - z * .23
        o.append(lathe([(0, z0), (r(z0), z0), (r(z1), z1), (0, z1)], mat(c), seg=16, sub=0))
    return o


def crate(w, d, h):
    m = mat('#b98a4e', rough=.8)
    o = [box((0, 0, .015), (w, d, .03), mat('#6b4a2c'), bevel=.004)]
    for z in (.05, .13, .21):
        if z < h:
            o += [box((0, s * d / 2, z), (w, .022, .062), m, bevel=.005) for s in (-1, 1)] + [box((s * w / 2, 0, z), (.022, d, .062), m, bevel=.005) for s in (-1, 1)]
    return o + [box((s * w / 2, t * d / 2, h / 2), (.04, .04, h), mat('#8a6236'), bevel=.005) for s in (-1, 1) for t in (-1, 1)]


def stop():
    pts = [(math.cos(math.pi / 8 + i * math.pi / 4), math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    red, white = mat('#d8382c'), mat('#fbf4e6')
    def disc(r, y, m):
        o = lathe([(0, 0), (r, 0), (r, .014), (0, .014)], m, seg=8, sub=0)
        o.data.transform(Matrix.Translation((0, y, .5)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
        return o
    return [disc(.155, 0, white), disc(.138, .006, red), box((0, .022, .5), (.17, .006, .035), white, bevel=.002), tube([(0, -.012, 0), (0, -.012, .6)], .014, mat('#a9b4b4', metal=.5))]


def plant():
    o = [lathe([(0, 0), (.07, 0), (.1, .13), (.112, .13), (.112, .16), (.09, .16), (0, .14)], mat('#c8623a', rough=.7), seg=18, sub=0)]
    for i in range(7):
        a, l = i * 2.4, .16 + (i % 3) * .05
        o.append(blob([tube([(0, 0, .13), (math.cos(a) * l * .5, math.sin(a) * l * .5, .3 + i % 2 * .06), (math.cos(a) * l, math.sin(a) * l, .27 + i % 2 * .07)], [.012, .034, .01])], mat(('#5fae4a', '#7cc45a')[i % 2]), .01, 2))
    return o + [ball((math.cos(a) * .035, math.sin(a) * .035 - .02, .43), (.026, .026, .014), mat('#ff9fc0'), seg=10) for a in [i / 6 * math.tau for i in range(6)]] + [ball((0, -.02, .44), .02, mat(SUN), seg=10), tube([(0, 0, .13), (0, -.02, .43)], .009, mat('#5fae4a'))]


def bottle():
    """In case of fire. Also in case of campers."""
    return [lathe([(0, 0), (.075, 0), (.08, .02), (.08, .27), (.05, .33), (.025, .35), (0, .35)], mat('#d8382c', rough=.3), seg=18, sub=1), box((0, .078, .16), (.08, .012, .09), mat(CREAM), bevel=.004), box((0, .02, .375), (.035, .1, .03), mat(DARK), bevel=.006), tube([(0, -.02, .36), (.08, -.02, .34), (.105, 0, .22), (.095, .01, .1)], .014, mat(DARK))]


def toolbox():
    r = mat('#d8382c', rough=.35)
    return [box((0, 0, .075), (.36, .17, .15), r, bevel=.014), box((0, 0, .165), (.37, .18, .04), mat('#b42a20', rough=.35), bevel=.012), tube([(-.1, 0, .18), (-.09, 0, .24), (.09, 0, .24), (.1, 0, .18)], .014, mat('#c9d2d2', metal=.6))] + [box((s * .1, .09, .15), (.04, .015, .05), mat('#c9d2d2', metal=.6), bevel=.004) for s in (-1, 1)]


def snacks():
    """Pizza boxes. The good kind of evidence."""
    return [box((.012 * (i % 2), 0, .02 + i * .042), (.3, .3, .036), mat(('#f1e4c4', '#e4d3aa')[i % 2]), (0, 0, .12 * (i % 3 - 1)), .005) for i in range(4)] + [ball((0, 0, .168), (.085, .085, .006), mat('#d8382c'), seg=18), lathe([(0, 0), (.042, 0), (.052, .13), (.046, .13), (.04, .02), (0, .02)], mat('#6fdcff'), (.1, .1, .165), seg=14, sub=0), tube([(.1, .1, .19), (.115, .1, .36)], .007, mat('#ff7ab8'))]


def lava():
    """Foot and cap of the lava lamp. The glass and the wax are drawn by the game, so the wax can move."""
    m = mat('#c9d2d6', rough=.25)
    return [lathe([(0, 0), (.088, 0), (.092, .01), (.066, .075), (.046, .1), (.066, .135), (.07, .146), (0, .146)], m, seg=28, sub=0), lathe([(0, .5), (.03, .5), (.036, .49), (.05, .412), (.05, .404), (0, .404)][::-1], m, seg=28, sub=0)]


def radio():
    return [box((0, 0, .1), (.3, .12, .2), mat('#e8862f', rough=.4), bevel=.025), ball((-.07, .062, .1), (.055, .012, .055), mat(DARK), seg=16), box((.07, .062, .135), (.1, .012, .05), mat('#ffe9a8', glow=1), bevel=.004)] + [ball((.04 + i * .06, .064, .06), .018, mat(CREAM), seg=10) for i in range(2)] + [tube([(.1, 0, .2), (.2, -.02, .46)], .007, mat('#c9d2d2', metal=.6))]


def hatch():
    """The way in for visitors: a round door with a green light under it."""
    o = [lathe([(0, 0), (.33, 0), (.33, .035), (.27, .045), (0, .045)], mat(DARK), seg=28, sub=0), tube([(math.cos(q) * .262, math.sin(q) * .262, .05) for q in [k / 28 * math.tau for k in range(28)]], .022, mat('#b8ff5a', glow=1), close=True)]
    for i in range(12):  # hazard stripes round the lip
        q = i / 12 * math.tau
        if i % 2 == 0:
            o.append(box((math.cos(q) * .302, math.sin(q) * .302, .036), (.05, .085, .022), mat(SUN), (0, 0, q), .004))
    for s in (-1, 1):  # two halves of the door, a hand's width open
        half = lathe([(0, .05), (.225, .05), (.225, .068), (0, .075)], mat('#8fa0a4', rough=.35, metal=.4), seg=28, sub=0)
        cut = box((-s * .5 + s * .014, 0, .06), (1, 1, 1), bevel=0)
        b = half.modifiers.new('cut', 'BOOLEAN')
        b.object, b.operation, b.solver = cut, 'DIFFERENCE', 'EXACT'
        half = apply(half)
        bpy.data.objects.remove(cut)
        o += [half, tube([(s * .08, -.06, .07), (s * .08, -.06, .1), (s * .08, .06, .1), (s * .08, .06, .07)], .011, mat('#c9d2d2', metal=.6))]
    return o


def hold():
    PI = math.pi
    steel, dark, pale, chrome, rust = mat(STEEL, rough=.45), mat(DARK, rough=.6), mat(CREAM, rough=.5), mat('#c9d2d2', rough=.25, metal=.6), mat(RUST, rough=.5)
    o = []
    glowline = lambda a0, a1, r, z, c: tube([(math.sin(a) * r, -math.cos(a) * r, z) for a in [a0 + (a1 - a0) * i / 10 for i in range(11)]], .013, mat(c, glow=1))
    # deck plates with a tread, and a runner between the seats and the hatch
    for i in range(5):
        for j in range(5):
            x, y = (i - 2) * .44, -.5 + j * .36
            if math.hypot(x, y) < 1.15:
                o.append(box((x, y, FLOOR + .035), (.42, .34, .03), mat(('#46565d', '#3d4c53')[(i + j) % 2], rough=.7), bevel=.008))
    # ---- under the console: a plinth, drawers, vents and wiring on the side the crew sees
    o.append(sector(-1.5, 1.5, 1.04, 1.86, FLOOR, -.26, dark))
    for s in (-1, 1):
        for i, a in enumerate((.42, .75, 1.08, 1.37)):
            if i == 1:  # a grille with cables running out of it
                o += at(s * a, 1.0, .1, [box((0, .01, 0), (.28, .03, .56), dark, bevel=.01)] + [box((0, .03, -.21 + k * .085), (.22, .014, .03), chrome, bevel=.004) for k in range(6)])
            elif i == 3:
                o += at(s * a, 1.0, .1, [box((0, .012, 0), (.2, .05, .56), mat(TEAL, rough=.45), bevel=.014), box((0, .04, .12), (.12, .012, .14), mat('#8dffd0', glow=1), bevel=.004)] + [ball((q * .045, .042, -.04), .02, mat(c, glow=1), seg=10) for q, c in ((-1, '#ff5a3c'), (0, '#ffcf5a'), (1, '#a9ff6a'))] + [tube([(-.05, .04, -.16), (-.05, .08, -.16), (.05, .08, -.16), (.05, .04, -.16)], .012, chrome)])
            else:
                o += at(s * a, 1.0, .27, drawer(.27, .2, (CREAM, RUST)[(i // 2 + (s > 0)) % 2], SUN if i else TEAL)) + at(s * a, 1.0, -.03, drawer(.27, .32, (RUST, CREAM)[(i // 2 + (s > 0)) % 2], CREAM))
        for k, c in enumerate(('#d8382c', SUN, '#3f7fb8')):  # cables that sag from the grille to the floor
            a0, a1 = s * (.68 + k * .06), s * (.62 + k * .14)
            o.append(tube([(math.sin(a0) * .99, -math.cos(a0) * .99, -.14), (math.sin(a0) * .9, -math.cos(a0) * .9, -.3 - k * .02), (math.sin(a1) * .9, -math.cos(a1) * .9, FLOOR + .07), (math.sin(a1) * 1.03, -math.cos(a1) * 1.03, FLOOR + .06)], .02, mat(c, rough=.6)))
    # ---- tall lockers on both sides, behind the ends of the console
    for s in (-1, 1):
        o += [sector(s * 1.6, s * 2.42, 1.48, 1.96, FLOOR, .5, steel), sector(s * 1.58, s * 2.44, 1.44, 1.98, .5, .555, rust, .02), sector(s * 1.6, s * 2.42, 1.47, 1.96, FLOOR, -.4, dark)]
        o.append(glowline(s * 1.63, s * 2.4, 1.455, .485, '#ffe0a0'))
        for i, a in enumerate((1.735, 2.01, 2.285)):
            if (i + (s > 0)) % 3 == 1:  # one round-windowed door among the drawers, with a light behind the glass
                o += at(s * a, 1.48, .05, [box((0, .01, 0), (.36, .05, .8), pale, bevel=.02), ball((0, .034, .17), (.115, .014, .115), mat('#6fdcff', glow=1), seg=20), tube([(math.cos(q) * .122, .042, .17 + math.sin(q) * .122) for q in [k / 18 * math.tau for k in range(18)]], .018, chrome, close=True), tube([(.12, .035, -.14), (.12, .08, -.14), (.12, .08, -.26), (.12, .035, -.26)], .014, chrome)])
            else:
                for j, (z, h) in enumerate(((.33, .22), (.075, .25), (-.215, .29))):
                    o += at(s * a, 1.48, z, drawer(.36, h, (CREAM, TEAL, RUST, STEEL)[(i + j * 2 + (s > 0)) % 4], (SUN, CREAM, '#6fdcff')[(i + j) % 3]))
    # ---- the low storage deck along the back, with the hatch in the middle
    for s in (-1, 1):
        o += [sector(s * 2.46, s * 2.86, 1.14, 1.96, FLOOR, .2, steel), sector(s * 2.45, s * 2.87, 1.11, 1.97, .2, .245, rust, .018), glowline(s * 2.48, s * 2.85, 1.12, .185, '#ffe0a0')]
        o += at(s * 2.66, 1.14, .055, drawer(.4, .2, CREAM if s > 0 else TEAL, SUN)) + at(s * 2.66, 1.14, -.2, drawer(.4, .25, TEAL if s > 0 else CREAM, '#6fdcff'))
        o += [tube([(math.sin(a) * 1.9, -math.cos(a) * 1.9, .33) for a in [s * (2.5 + k * .06) for k in range(6)]], .02, chrome)]
    o += [sector(PI - .27, PI + .27, 1.14, 1.96, FLOOR, .09, dark), sector(PI - .275, PI + .275, 1.11, 1.97, .09, .125, steel, .015)]
    o += at(PI, 1.14, -.2, [box((q * .13, .012, 0), (.2, .04, .34), pale, bevel=.012) for q in (-1, 1)] + [box((q * .13, .036, .02 + k * .06), (.14, .012, .022), dark, bevel=.003) for q in (-1, 1) for k in (-1, 0, 1)])
    o += at(PI, 1.475, .12, hatch())
    # ---- what is in it
    o += at(2.58, 1.28, .245, toolbox(), 0, .8) + at(2.55, 1.66, .245, jar(.5, '#8cff6a')) + at(2.68, 1.62, .245, jar(.38, '#ff8ad0')) + at(2.81, 1.66, .245, jar(.44, '#6fdcff')) + at(2.8, 1.33, .245, duck(), 2.6, .95)
    o += at(-2.64, 1.62, .245, crate(.46, .36, .24)) + at(-2.7, 1.6, .28, cone(), .3, 1) + at(-2.55, 1.6, .3, gnome(), PI - .5, 1.1) + at(-2.62, 1.75, .22, stop(), .15, 1) + at(-2.56, 1.29, .245, snacks(), .1, .78) + at(-2.8, 1.3, .245, [ball((0, 0, .075), .075, mat('#fbf4e6', rough=.4), seg=18), tube([(math.cos(q) * .062, .042 * math.cos(q * 2), .075 + math.sin(q) * .062) for q in [k / 14 * math.tau for k in range(14)]], .006, mat('#d8382c'), close=True)])
    o += at(1.72, 1.84, .555, bottle()) + at(2.33, 1.8, .555, plant(), 0, 1.05)  # the dancer stands between them, see hula_*
    o += at(-1.76, 1.84, .555, radio(), 0, 1) + at(-2.03, 1.78, .555, lava(), 0, 1.15) + at(-2.3, 1.84, .555, [box((-.12 + k * .055, 0, .11 + (k % 3) * .012), (.044, .14, .22 + (k % 3) * .024), mat(('#d8382c', '#3f8f8c', '#f2c04a', '#3f7fb8', '#e2dac0')[k % 5]), (0, .22 if k == 5 else 0, 0), .006) for k in range(6)])
    return o


# ---- the dashboard dancer, in three pieces so her hips and shoulders can move against each other
def hula_base():
    return [lathe([(0, 0), (.105, 0), (.112, .012), (.104, .032), (0, .036)], mat('#6b4226', rough=.4), seg=24, sub=0), tube([(math.cos(q) * .09, math.sin(q) * .09, .036) for q in [k / 18 * math.tau for k in range(18)]], .008, mat(SUN), close=True)] + [ball((s * .03, .012, .044), (.021, .034, .013), mat('#c98a5e'), seg=12) for s in (-1, 1)] + [tube([(s * .03, 0, .045), (s * .032, 0, .1), (s * .034, 0, .16)], [.013, .018, .022], mat('#c98a5e')) for s in (-1, 1)]


def hula_hips():
    """Pivot at the waist-high end of the legs."""
    straw, dark = mat('#e6c35c', rough=.9), mat('#b98f34', rough=.9)
    o = [ball((0, 0, .055), (.056, .044, .042), mat('#c98a5e'), seg=16)]
    for i in range(22):
        a = i / 22 * math.tau
        o.append(tube([(math.cos(a) * .05, math.sin(a) * .042, .062), (math.cos(a) * .074, math.sin(a) * .064, .0), (math.cos(a) * (.09 + i % 3 * .006), math.sin(a) * (.08 + i % 3 * .006), -.075 - i % 2 * .012)], [.011, .014, .005], (straw, dark)[i % 3 == 0]))
    return o + [ball((math.cos(a) * .056, math.sin(a) * .047, .066), .0135, mat(('#ff5a8a', '#fff6dc', '#ffb02e')[i % 3]), seg=8) for i, a in enumerate([k / 13 * math.tau for k in range(13)])]


def hula_top():
    tan, hair, pink, white = mat('#c98a5e'), mat('#2a1a16', rough=.35), mat('#ff5a8a'), mat('#fff6dc')
    o = [blob([ball((0, 0, .0), (.042, .032, .03)), ball((0, 0, .05), (.04, .031, .04)), ball((0, 0, .09), (.05, .032, .03)), tube([(0, 0, .1), (0, .002, .15)], .016)], tan, .007, 3), blob([ball((0, .004, .075), (.049, .037, .024))], mat('#2f9a94'), .007, 2)]
    # one arm up, one out to the side, both telling the same story
    o += [tube([(-.045, 0, .098), (-.1, .012, .1), (-.135, .03, .15)], [.014, .0125, .011], tan), ball((-.14, .034, .165), (.014, .009, .022), tan, (0, -.3, 0), 10), tube([(.045, 0, .098), (.1, .012, .085), (.155, .03, .1)], [.014, .0125, .011], tan), ball((.172, .034, .106), (.022, .009, .012), tan, (0, -.3, 0), 10)]
    o += [blob([ball((0, 0, .2), (.062, .058, .062)), ball((0, .012, .18), (.052, .048, .042))], tan, .007, 3), blob([ball((0, -.018, .212), (.069, .058, .064)), tube([(0, -.05, .22), (0, -.066, .12), (0, -.056, .02)], [.05, .046, .018]), ball((.045, .005, .24), (.03, .035, .025)), ball((-.045, .005, .24), (.03, .035, .025))], hair, .008, 3)]
    for s in (-1, 1):
        o += [ball((s * .023, .056, .198), (.0105, .007, .014), mat('#1f1512'), seg=10), ball((s * .0255, .062, .203), .0035, mat('#ffffff'), seg=6), ball((s * .036, .05, .18), (.01, .006, .007), mat('#e8806a'), seg=8)]
    o.append(tube([(-.016, .057, .174), (0, .061, .168), (.016, .057, .174)], .0042, mat('#8a2f2a')))
    ringo = lambda r, d, z, n, y=0, dz=0: [ball((math.cos(a) * r, y + math.sin(a) * d, z + math.sin(a) * dz), .0145, (pink, white, mat('#ffb02e'))[i % 3], seg=8) for i, a in enumerate([k / n * math.tau for k in range(n)])]
    return o + ringo(.047, .042, .112, 12, .004, -.022) + ringo(.064, .056, .243, 13, 0, .0) + [ball((.066 + math.cos(a) * .016, .03, .222 + math.sin(a) * .016), (.012, .008, .012), pink, seg=8) for a in [k / 5 * math.tau for k in range(5)]] + [ball((.066, .038, .222), .008, mat(SUN), seg=8)]


# ---- one keepsake for every town the crew has been through
def keep_cow():
    """A cowbell from the first town."""
    b = lathe([(0, .2), (.05, .2), (.065, .17), (.1, .01), (.092, .01), (.05, .15), (0, .15)], mat('#d9a83c', rough=.3, metal=.6), seg=4, sub=0)
    b.data.transform(Matrix.Rotation(math.pi / 4, 4, 'Z'))
    return [b, tube([(-.03, 0, .2), (-.025, 0, .25), (.025, 0, .25), (.03, 0, .2)], .012, mat('#a8553a')), ball((0, 0, .03), .028, mat('#6b4a2c'), seg=10)]


def keep_ros():
    """A lucky horseshoe on a stand."""
    return [box((0, 0, .015), (.18, .1, .03), mat('#6b4226'), bevel=.008), tube([(math.sin(a) * .085, 0, .135 - math.cos(a) * .1) for a in [-2.45 + i * .35 for i in range(15)]], [.018] + [.026] * 13 + [.018], mat('#b9c4c8', rough=.3, metal=.6))] + [ball((math.sin(a) * .085, .025, .135 - math.cos(a) * .1), .009, mat('#2a363c'), seg=8) for a in (-1.9, -1.2, -.5, .5, 1.2, 1.9)]


def keep_rom():
    m = mat('#efe6d2', rough=.6)
    return [box((0, 0, .015), (.16, .16, .03), m, bevel=.005), lathe([(0, .03), (.065, .03), (.065, .05), (.05, .06), (.044, .2), (.06, .215), (.06, .23), (0, .23)], m, seg=16, sub=0), box((0, 0, .24), (.14, .14, .028), m, bevel=.005)] + [tube([(math.cos(q) * .048, math.sin(q) * .048, .065), (math.cos(q) * .043, math.sin(q) * .043, .2)], .008, mat('#d6cab0')) for q in [i / 9 * math.tau for i in range(9)]]


def keep_eng():
    c = mat('#fbf4e6', rough=.25)
    return [blob([lathe([(0, .01), (.055, .01), (.095, .08), (.07, .145), (0, .15)], None, seg=20), tube([(.08, 0, .06), (.13, 0, .09), (.15, 0, .15)], [.026, .018, .014])], c, .008, 2), tube([(-.08, 0, .12), (-.14, 0, .12), (-.145, 0, .06), (-.085, 0, .045)], .013, c), ball((0, 0, .15), (.055, .055, .018), mat('#3f7fb8'), seg=16), ball((0, 0, .175), .017, mat('#d8382c'), seg=10)] + [ball((math.sin(q) * .09, math.cos(q) * .09, .085), (.02, .02, .02), mat('#ff7a9a'), seg=8) for q in (-.6, 0, .6)]


def keep_egy():
    o = lathe([(0, .21), (.15, .0), (0, 0)], mat('#e8c27a', rough=.7), seg=4, sub=0)
    t = lathe([(0, .214), (.047, .148), (0, .148)], mat('#f2c84b', rough=.2, metal=.7), seg=4, sub=0)
    for q in (o, t):
        q.data.transform(Matrix.Rotation(math.pi / 4, 4, 'Z'))
    return [o, t] + [box((0, math.sin(.62) * 0 + .106 * (1 - z / .21) + .002, z), (.2 * (1 - z / .21), .006, .006), mat('#b98a4e'), bevel=.001) for z in (.04, .08, .12)]


def keep_may():
    w = mat('#fbf4e6', rough=.4)
    return [blob([ball((0, 0, .13), (.085, .09, .085)), ball((0, .035, .055), (.055, .055, .05))], w, .009, 3)] + [ball((s * .034, .078, .12), (.024, .018, .028), mat('#2a1c30'), seg=12) for s in (-1, 1)] + [ball((s * .034 + math.cos(q) * .03, .075, .12 + math.sin(q) * .034), .008, mat(('#ff7ab8', '#3f8f8c')[i % 2]), seg=6) for s in (-1, 1) for i, q in enumerate([k / 7 * math.tau for k in range(7)])] + [ball((0, .09, .175), (.02, .01, .02), mat('#ff7ab8'), seg=10), ball((0, .096, .175), .008, mat('#f2c04a'), seg=8), box((0, .088, .05), (.05, .01, .018), mat('#2a1c30'), bevel=.002)]


KEEPS = dict(creek=keep_cow, ros=keep_ros, rom=keep_rom, eng=keep_eng, egy=keep_egy, may=keep_may)
