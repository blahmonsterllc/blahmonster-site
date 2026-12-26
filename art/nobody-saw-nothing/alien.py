"""The pilot and his saucer, modelled from Gordon Lafler's cartoons.

Bony, bald and bare-chested: big cranium, long pointed chin, heavy slanted
eyes, worry lines on the brow, thin neck, collarbones, long thin fingers.
The saucer is a lens with a glowing band of oval portholes and a wide low dome.
"""
from kit import *

SKIN, INK, EYE = '#a9ab98', '#4d5a60', '#08080b'
CREASE, LIP = '#858772', '#6b4a42'  # no black lines on the aliens: marks are darker skin


def line(src, pts, r, c=CREASE, lift=.0):
    """A soft crease lying on the surface of src."""
    n = len(pts)
    rs = [r * (.45 + .9 * math.sin(math.pi * (i + .6) / (n + .2))) for i in range(n)]
    return tube(on(src, pts, lift), rs, skin(c))


def long_hand(at, aim, up, side, s=1.0, curl=.35):
    """Slender palm with three long fingers and a thumb."""
    a, u = V(aim).normalized(), V(up).normalized()
    across = a.cross(u).normalized()
    at = V(at)
    p = [ball(at + a * .055 * s, (.05 * s, .034 * s, .062 * s), None, a.to_track_quat('Z', 'Y').to_euler(), 20)]
    for i, ln in enumerate((.9, 1, .86)):
        o = (i - 1) * .037 * s
        b = at + a * .085 * s + across * o
        f = (a + across * (i - 1) * .17).normalized()
        k1, k2 = b + f * .085 * ln * s, b + f * .16 * ln * s - u * curl * .075 * s
        tip = b + f * .215 * ln * s - u * curl * .17 * s
        p.append(tube([b, k1, k2, tip], [.02 * s, .0185 * s, .0175 * s, .0155 * s]))
    b = at + a * .03 * s - across * side * .035 * s
    p.append(tube([b, b + a * .05 * s - across * side * .05 * s, b + a * .115 * s - across * side * .062 * s - u * .03 * s], [.02 * s, .0165 * s, .013 * s]))
    return blob(p, skin(SKIN), .0085, 3, 'hand')


JAW = lambda c: V((c.x, c.y, c.z - .05 * (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (1.665 - c.z) / .085))) * (1 if c.y < .02 else 0)))  # chin drops


def shut_mouth(head):
    """How far each point of the open grin moves to close it: everything folds up onto the smile line, teeth and tongue tuck in."""
    f = lambda x, z: front(head, x, z)
    old = {}

    def go(c, colour):
        line_ = 1.655 + 2.3 * c.x * c.x
        if c.z > line_ + .02 or abs(c.x) > .13:
            return c.copy()  # the dimples stay
        z = line_ + (c.z - line_) * (.16 if colour != LIP else .2)
        x = max(-.14, min(.14, c.x))
        d = c.y - f(x, c.z)
        return V((c.x, f(x, z) + (d if colour in (LIP, '#3a1219') else abs(d) * .2 + .006), z))
    return go


def pilot_head(mood='grin'):
    """Returns (skull and marks, eyes, mouth)."""
    S = skin(SKIN)
    head = blob([
        ball((0, .05, 2.13), (.345, .37, .33)), ball((0, .0, 1.96), (.305, .31, .27)),       # cranium
        ball((0, -.085, 1.76), (.205, .195, .2)), ball((0, -.12, 1.62), (.14, .13, .145)),      # tapering muzzle
        ball((0, -.145, 1.525), (.088, .08, .07)),                                           # pointed chin
        ball((-.13, -.15, 1.72), (.1, .09, .1)), ball((.13, -.15, 1.72), (.1, .09, .1)), ball((0, -.04, 1.83), (.255, .24, .17)),  # cheekbones
        tube([(-.24, -.2, 2.04), (-.16, -.255, 2.085), (-.07, -.28, 2.075)], [.02, .03, .022]), tube([(.24, -.2, 2.04), (.16, -.255, 2.085), (.07, -.28, 2.075)], [.02, .03, .022]),  # raised, open brow
        tube([(0, -.29, 1.9), (0, -.292, 1.78)], [.022, .03])] + [ball((s * .172, -.2, 1.9), (.158, .088, .134), None, (.12, s * -.5, s * .56)) for s in (-1, 1)], S, .0125, 6, 'head')  # the last two are lids: part of the face, with the eye set into them
    o, eyes, mouth = [head], [], []
    for s in (-1, 1):
        x, z = s * .166, 1.9
        y = front(head, x, z) + .03
        rot = (.12, s * -.5, s * .56)
        eyes += [ball((s * .174, -.222, z), (.15, .086, .124), mat(EYE, rough=.05, coat=1), rot)]
        eyes += [ball((x - .04, y - .07, z + .05), (.036, .012, .03), mat('#ffffff', glow=1.6), (0, -.3, 0), 16), ball((x + .045, y - .062, z - .045), (.016, .008, .013), mat('#dfeaf0', glow=.8), seg=12)]
        o.append(line(head, [(s * .1, 1.755), (s * .16, 1.75), (s * .215, 1.775)], .005))          # bag under the eye
        o.append(ball((s * .0265, front(head, s * .0265, 1.765) - .001, 1.765), (.0085, .008, .013), skin('#5f6052'), (0, s * .4, 0), 14))
        o.append(ball((s * .318, .045, 1.9), (.012, .02, .026), skin('#5f6052'), seg=14))           # ear hole
    for i, (x, h) in enumerate(((-.05, .04), (0, .052), (.05, .04))):
        o.append(line(head, [(x * .8, 2.15), (x * .95, 2.15 + h * .55), (x * 1.15, 2.15 + h)], .0062))  # worry lines
    if mood == 'grin':
        shape = [(-.122, 1.692), (-.06, 1.668), (0, 1.661), (.06, 1.668), (.122, 1.692), (.09, 1.62), (0, 1.578), (-.09, 1.62)]
        cx, cz = 0, 1.64
        y = front(head, cx, cz)
        ring = [(a, front(head, a, b) - .004, b) for a, b in shape]
        vs = [(a, d + .004, b) for a, d, b in ring] + [(cx, y + .006, cz)]
        # smooth the outline before filling it
        dense = []
        for i in range(8):
            p0, p1, p2, p3 = [V(ring[(i + k) % 8]) for k in (-1, 0, 1, 2)]
            for t in [j / 6 for j in range(6)]:
                dense.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        dense = [V((p.x, front(head, p.x, p.z) - .003, p.z)) for p in dense]
        me = bpy.data.meshes.new('mouth')
        n = len(dense)
        rings = [[(cx + (p.x - cx) * k, cz + (p.z - cz) * k) for p in dense] for k in (1, .8, .6, .4, .2)]
        vs = [(px, front(head, px, pz) - .005, pz) for ring_ in rings for px, pz in ring_] + [(cx, y - .005, cz)]  # follows the face, so no skin pokes through
        me.from_pydata(vs, [], [(q * n + (i + 1) % n, q * n + i, (q + 1) * n + i, (q + 1) * n + (i + 1) % n) for q in range(4) for i in range(n)] + [(4 * n + (i + 1) % n, 4 * n + i, 5 * n) for i in range(n)])
        m = bpy.data.objects.new('mouth', me)
        bpy.context.collection.objects.link(m)
        me.materials.append(mat('#3a1219', rough=.6))
        mouth += [m, tube([tuple(p) for p in dense[::3]], .0085, mat(LIP, rough=.7), close=True)]
        mouth.append(ball((0, front(head, 0, 1.605) - .008, 1.605), (.05, .012, .02), mat('#c4606a', rough=.4)))
        teeth = [(x, 1.652 + x * x * 1.9) for x in (-.07, -.035, 0, .035, .07)]
        mouth.append(tube(on(head, teeth, .004), [.009, .0125, .013, .0125, .009], mat('#fbf7ea', rough=.25)))  # one soft row, no fangs
        mouth += [line(head, [(-.142, 1.712), (-.134, 1.692), (-.118, 1.688)], .006), line(head, [(.142, 1.712), (.134, 1.692), (.118, 1.688)], .006)]
    else:
        mouth.append(line(head, [(-.075, 1.662), (-.035, 1.642), (0, 1.638), (.035, 1.642), (.075, 1.662)], .009, LIP))
        mouth.append(line(head, [(-.022, 1.602), (0, 1.597), (.022, 1.602)], .005))
    return o, eyes, mouth


def pilot_torso():
    S, o = skin(SKIN), []
    parts = [tube([(0, .04, 1.72), (0, .055, 1.5), (0, .04, 1.36)], [.07, .052, .066]),
             ball((0, .035, 1.22), (.15, .078, .15)), ball((0, .02, 1.12), (.125, .078, .11)), ball((0, .03, 1.0), (.118, .085, .15)), ball((0, .04, .86), (.13, .085, .085))]
    for s in (-1, 1):
        parts += [tube([(s * .03, .05, 1.42), (s * .11, .045, 1.372), (s * .195, .03, 1.32)], [.05, .052, .044]),  # neck slopes into the shoulder
                  tube([(s * .06, .03, 1.27), (s * .13, .03, 1.29), (s * .19, .03, 1.31)], [.085, .066, .046])]  # chest reaches the arm
    torso = blob(parts, S, .0105, 14, 'torso')
    o.append(torso)
    for z, w in ((1.12, .09), (1.07, .08)):
        for s in (-1, 1):
            o.append(line(torso, [(s * .03, z + .012), (s * w * .65, z + .004), (s * w, z - .016)], .0045))
    o.append(ball((0, front(torso, 0, .95) - .001, .95), (.007, .005, .012), skin('#5f6052'), seg=12))
    return o


def pilot_legs():
    S = skin(SKIN)
    return [blob([tube([(s * .07, .03, .86), (s * .13, -.2, .875), (s * .148, -.38, .85), (s * .152, -.455, .76), (s * .15, -.46, .6), (s * .15, -.45, .42)], [.066, .056, .048, .047, .041, .034]), ball((s * .15, -.44, .4), (.042, .05, .04), seg=20), tube([(s * .15, -.44, .395), (s * .157, -.53, .385), (s * .162, -.585, .38)], [.038, .046, .044])] + [tube([(s * .16 + q * .034, -.58, .378), (s * .16 + q * .045, -.655, .374)], [.028, .025]) for q in (-1, 0, 1)], S, .012, 4, 'leg') for s in (-1, 1)]


def pilot(mood='grin', seated=True, hands=None):
    S = skin(SKIN)
    o, body = sum(pilot_head(mood), []), pilot_torso()
    o += body[1:]
    skinned = [body[0]]
    grips = hands or {-1: ((-.27, -.13, 1.04), (-.23, -.47, 1.0), (.12, -1, .12), (0, .1, 1)), 1: ((.27, -.13, 1.04), (.25, -.46, 1.02), (-.12, -1, .12), (0, .1, 1))}
    for s in (-1, 1):
        el, wr, aim, up = grips[s]
        sh = V((s * .2, .028, 1.31))
        arm = [tube([sh, sh.lerp(V(el), .5), el], [.044, .034, .029]), ball(el, .032, seg=20), tube([el, V(el).lerp(V(wr), .4), wr], [.027, .031, .021])]
        skinned += arm
        o.append(long_hand(wr, aim, up, s, 1.12))
        hip = (s * .075, .03, .85)
        kn, an = ((s * .15, -.36, .9), (s * .15, -.42, .52)) if seated else ((s * .115, -.02, .48), (s * .11, .03, .1))
        o.append(blob([tube([hip, V(hip).lerp(V(kn), .5), kn], [.056, .046, .036]), ball(kn, .044, seg=20), tube([kn, V(kn).lerp(V(an), .4), an], [.037, .039, .024]),
                       tube([an, V(an) + V((s * .012, -.1, -.055)), V(an) + V((s * .02, -.2, -.075))], [.034, .036, .03])] + [ball(V(an) + V((s * .02 + (k - 1) * .03, -.22, -.08)), (.017, .035, .016), seg=14) for k in range(3)], S, .0105, 4, 'leg'))
    return o + [blob(skinned, S, .0095, 5, 'torso')]


def band_mat():
    """Light spilling along the rim: bright at each porthole, grey between."""
    m = mat('#fff3cc', rough=.35, glow=1)
    t = m.node_tree
    b = t.nodes['Principled BSDF']
    g, sx, at, mu, si, mr = [t.nodes.new('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'Math', 'Math', 'Math', 'MapRange')]
    at.operation, mu.operation, si.operation = 'ARCTAN2', 'MULTIPLY', 'COSINE'
    mu.inputs[1].default_value = PORTS
    t.links.new(g.outputs['Object'], sx.inputs[0])
    t.links.new(sx.outputs['Y'], at.inputs[0])
    t.links.new(sx.outputs['X'], at.inputs[1])
    t.links.new(at.outputs[0], mu.inputs[0])
    t.links.new(mu.outputs[0], si.inputs[0])
    t.links.new(si.outputs[0], mr.inputs['Value'])
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -.9, .7
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .12, 1.15
    t.links.new(mr.outputs[0], b.inputs['Emission Strength'])
    return m


PORTS = 15


def saucer():
    hullm = mat('#8c979a', rough=.42, metal=.35, coat=.25)
    pale, floor = mat('#d9dcd2', rough=.5, coat=.2), mat('#2b3136', rough=.8)
    top = lathe([(2.9, .19), (2.88, .2), (2.55, .42), (2.15, .62), (1.8, .75)], hullm, seg=96)
    low = lathe([(0, -1.0), (.5, -.97), (1.2, -.82), (1.95, -.55), (2.5, -.34), (2.88, -.2), (2.9, -.19)], hullm, seg=96)
    band = lathe([(2.9, -.2), (2.97, -.17), (3.02, 0), (2.97, .17), (2.9, .2)], band_mat(), seg=96)
    band.name = 'band'
    rim = lathe([(1.66, .7), (1.7, .84), (1.8, .885), (1.9, .84), (1.93, .74), (1.86, .68)], mat('#aeb6b2', rough=.5, coat=.2), seg=96)
    tub = lathe([(0, -.12), (1.3, -.1), (1.55, .1), (1.72, .74)], floor, seg=72)
    o = [top, low, band, rim, tub]
    trim = mat('#5f6e74', rough=.4, metal=.5)
    for r, z, w in ((2.915, .2, .02), (2.915, -.2, .02), (1.94, .715, .018)):
        o.append(tube([(math.cos(a) * r, math.sin(a) * r, z) for a in [i / 48 * math.tau for i in range(48)]], w, trim, close=True))
    for i in range(PORTS):
        a = i / PORTS * math.tau
        c, rot = V((math.cos(a) * 3.0, math.sin(a) * 3.0, 0)), (math.pi / 2, 0, a + math.pi / 2)
        g = ball((0, 0, 0), (.165, .105, .06), mat('#fffbe6', rough=.1, coat=1, glow=3.2), seg=28)
        ring = tube([(math.cos(q) * .172, math.sin(q) * .112, .012) for q in [k / 16 * math.tau for k in range(16)]], .02, trim, close=True)
        for p in (g, ring):
            p.data.transform(Matrix.LocRotScale(c, Euler(rot), None))
            o.append(p)
    # padded dash curving around the front of the cockpit
    pad = [(math.sin(a) * 1.42, -math.cos(a) * 1.42, .66 + .2 * math.cos(a * 1.35)) for a in [k / 10 * 1.9 - .95 for k in range(11)]]
    o.append(tube(pad, [.09] + [.17] * 9 + [.09], mat('#a9aea6', rough=.7)))
    cols = ('#ffcf5a', '#ff5a3c', '#a9ff6a', '#7fdcff')
    for i in range(-3, 4):  # angled instrument panels facing the pilot
        a = i * .25
        p, r = V((math.sin(a) * 1.17, -math.cos(a) * 1.17, .66)), Euler((-1.0 + math.pi / 2 - .1, 0, a))
        o.append(box(p, (.285, .34, .1), mat('#59656a', rough=.6), r, .025))
        n = r.to_matrix()
        if i % 2 == 0:
            o.append(box(p + n @ V((0, .06, .055)), (.2, .14, .02), mat('#7dffcf' if i else '#ffe08a', glow=1, rough=.15), r, .012))
            pts = [(k - 1, -.1) for k in range(3)]
        else:
            pts = [(k - 1, j) for k in range(3) for j in (-.1, -.01, .08)]
        for j, (x, y) in enumerate(pts):
            o.append(ball(p + n @ V((x * .078, y, .055)), (.03, .023, .02), mat(cols[(i + j) % 4], rough=.15, coat=1, glow=1.1), r, 14))
    # ribbed high-back seat with a pale frame
    seat = V((0, .4, 0))
    frame = [(-.33, .4, .2), (-.35, .47, .7), (-.29, .55, 1.16), (0, .58, 1.32), (.29, .55, 1.16), (.35, .47, .7), (.33, .4, .2)]
    o.append(tube(frame, .055, pale))
    for k in range(9):
        z = .28 + k * .108
        w = .3 if z < .95 else .3 - (z - .95) * .28
        o.append(tube([(-w, .42 + (z - .2) * .14, z), (0, .47 + (z - .2) * .14, z), (w, .42 + (z - .2) * .14, z)], .057, mat('#7c5140', rough=.55, coat=.2)))
    o.append(blob([box((0, .12, .14), (.66, .66, .2), bevel=.08)], mat('#7c5140', rough=.55, coat=.2), .02, 4, 'cushion'))
    glass = lathe([(1.8, .84), (1.79, .98), (1.66, 1.33), (1.38, 1.68), (.95, 1.95), (.45, 2.09), (0, 2.12)], mat('#e8fbff', rough=.02, alpha=.07, glass=True), seg=96)
    glass.name = 'glass'
    return o + [glass]


def grip_hand(s):
    """A closed fist round an upright stick at the origin; the wrist trails back and out."""
    p = [ball((s * .1, .045, 0), (.06, .1, .135), seg=24), ball((s * .07, .11, -.01), (.07, .075, .1), seg=24),
         tube([(s * .08, .1, -.01), (s * .078, .17, .0), (s * .074, .24, .01)], [.075, .054, .034])]  # a short stub: the arm swallows it
    for z, w in ((.092, 1.0), (.0, 1.04), (-.09, .96)):
        path = [(s * .125, .02, z), (s * .115, -.075, z), (s * .03, -.128 * w, z), (-s * .075, -.1 * w, z), (-s * .108, -.02, z), (-s * .07, .045, z)]
        p.append(tube(path, [.043, .044, .043, .041, .039, .034]))
    # a short thumb: out of the web of the hand, one knuckle, pad resting on the button
    p += [ball((s * .066, .08, .06), (.06, .064, .075), seg=24), ball((s * .056, .066, .115), (.05, .052, .055), seg=24), tube([(s * .06, .075, .09), (s * .048, .058, .168), (s * .026, .026, .212), (-s * .004, -.022, .216)], [.054, .048, .043, .037])]
    return blob(p, skin(SKIN), .011, 3, 'grip')


def stick():
    """Flight stick, grip at the origin, boot .42 below."""
    dark, pale = mat('#39464c', rough=.5), mat('#b9b39c', rough=.5)
    return [tube([(0, 0, -.42), (0, 0, -.16)], .036, pale), tube([(0, 0, -.17), (0, 0, 0), (0, 0, .15)], [.066, .056, .066], dark),
            ball((0, 0, .17), (.072, .072, .04), mat('#e0432c', rough=.2, coat=1), seg=18), lathe([(0, -.3), (.07, -.3), (.1, -.35), (.17, -.39), (.2, -.45), (0, -.45)], dark, sub=1, seg=24)]
