"""The townspeople (design sheet, not in the game yet): farmer, grandma, sheriff, cow."""
import math
from kit import *

BLACK = '#0c0b10'


def hand(at, sk, aim, palm, thumb, size=1.0, curl=.5, spread=.12, tuck=.0):
    """Clay hand: thick slab of a palm, four fat blunt fingers and a proper thumb.

    aim is wrist to knuckles, palm is the way the palm faces, thumb is the side the thumb is on.
    curl runs from 0 (flat) to 1 (gripping); tuck pulls the thumb across the palm.
    """
    a = V(aim).normalized()
    n = V(palm)
    n = (n - a * n.dot(a)).normalized()
    x = a.cross(n)
    x = x if x.dot(V(thumb)) > 0 else -x
    at, k = V(at), size
    turn = Matrix((x, n, a)).transposed().to_euler()
    p = [box(at + a * .085 * k, (.185 * k, .082 * k, .15 * k), None, turn, .04 * k), tube([at - a * .05 * k, at + a * .04 * k], .058 * k),
         ball(at + a * .055 * k + x * .06 * k + n * .025 * k, (.045 * k, .036 * k, .06 * k), None, turn, 20)]
    for i, (ln, r) in enumerate(((.92, .0275), (1.04, .0285), (.98, .0275), (.78, .0245))):
        o = 1.5 - i
        d = (a + x * o * spread).normalized()
        c = at + a * (.15 - .006 * o * o) * k + x * o * .0525 * k
        pts, ang = [c], .12 + curl * .35
        for seg in (.062, .05, .042):  # each joint bends a little further toward the palm
            pts.append(pts[-1] + (d * math.cos(ang) + n * math.sin(ang)) * seg * ln * k)
            ang += curl * 1.15
        p.append(tube(pts, [r * k, r * 1.04 * k, r * k, r * .97 * k]))
    b = at + a * .045 * k + x * .07 * k + n * .012 * k
    p.append(tube([b, b + (x * (.055 - tuck * .05) + a * .045 + n * (.018 + tuck * .045)) * k, b + (x * (.075 - tuck * .12) + a * .115 + n * (.03 + tuck * .06)) * k], [.036 * k, .031 * k, .029 * k]))
    return blob(p, skin(sk), .0068, 3, 'hand')


def shoe(x, y, c, sole='#2a1c16', s=1.0, boot=0):
    up = [ball((x, y - .13 * s, .1 * s), (.125 * s, .19 * s, .1 * s)), ball((x, y + .03 * s, .12 * s), (.11 * s, .13 * s, .12 * s)), tube([(x, y + .04 * s, .12 * s), (x, y + .04 * s, .24 * s + boot)], .1 * s)]
    return [blob(up, mat(c, rough=.38, coat=.3), .013, 6, 'shoe'), blob([ball((x, y - .13 * s, .03 * s), (.135 * s, .2 * s, .032 * s)), ball((x, y + .05 * s, .03 * s), (.11 * s, .12 * s, .032 * s))], mat(sole, rough=.8), .011, 4, 'sole')]


def eye(head, x, z, r, lid, look=(0, 0), droop=.2, iris='#4a2c18', lower=None, sink=.45):
    """Eyeball set into the face with a real upper lid."""
    y = front(head, x, z) + r * sink
    out = [ball((x, y, z), r, mat('#fffdf6', rough=.12, coat=1))]
    lx, lz = look
    d = V((lx, -1, lz)).normalized()
    c = V((x, y, z))
    q = d.to_track_quat('Z', 'Y').to_euler()
    out.append(ball(c + d * r * .80, (r * .56, r * .56, r * .25), mat(iris, rough=.15, coat=1), q))
    out.append(ball(c + d * r * .92, (r * .33, r * .33, r * .145), mat(BLACK, rough=.08, coat=1), q))
    out.append(ball(c + d * r * .99 + V((-r * .2, -r * .04, r * .24)), r * .12, mat('#ffffff', glow=1.2)))
    for low, amt in ((False, droop), (True, lower)):
        if amt is None:
            continue
        cap = lathe([(1.0 * math.cos(t), math.sin(t)) for t in [i / 10 * math.pi / 2 for i in range(11)]], None, sub=1, seg=32)
        cap.data.transform(Matrix.LocRotScale(V((x, y, z)), Euler(((math.pi + .85 - amt if low else amt * 1.1 - .68), 0, 0)), V((r * 1.1,) * 3)))
        sm = cap.modifiers.new('t', 'SOLIDIFY')
        sm.thickness = r * .16
        cap = apply(cap)
        cap.data.materials.clear()
        cap.data.materials.append(skin(lid))
        for p in cap.data.polygons:
            p.use_smooth = True
        out.append(cap)
    return out


def brow(head, side, x0, x1, z0, z1, r, c, arch=.03):
    pts = on(head, [(side * x0, z0), (side * (x0 + x1) / 2, (z0 + z1) / 2 + arch), (side * x1, z1)], r * .4)
    return tube(pts, [r, r * 1.05, r * .55], mat(c, rough=.9))


def sleeve(sh, el, wr, r, c, cuff=None):
    o = [blob([tube([sh, el, wr], [r * 1.18, r, r * .92])], cloth(c), .015, 4, 'sleeve')]
    if cuff:
        d = (V(wr) - V(el)).normalized()
        o.append(tube([V(wr) - d * .03, V(wr) + d * .035], r * 1.12, cloth(cuff)))
    return o


# ------------------------------------------------------------------ people
def farmer():
    sk, shirt, den = '#e8a27a', '#c8402f', '#3f67a0'
    head = blob([ball((0, .02, 2.02), (.27, .27, .27)), ball((0, -.02, 1.83), (.235, .23, .23)), ball((0, -.09, 1.68), (.15, .13, .11)), ball((-.15, -.13, 1.84), .1), ball((.15, -.13, 1.84), .1), ball((-.285, .03, 1.9), (.05, .07, .095)), ball((.285, .03, 1.9), (.05, .07, .095)), tube([(0, -.2, 1.95), (0, -.33, 1.87)], [.05, .092]), tube([(0, .02, 1.7), (0, .05, 1.42)], .1)], skin(sk), .014, 6, 'head')
    o = [head, ball((0, -.34, 1.865), (.098, .09, .088), skin('#de8262'))]
    for s in (-1, 1):
        o += eye(head, s * .108, 1.985, .078, sk, (s * -.12, .5), .1, '#4c7a8c', .15)
        o.append(brow(head, s, .04, .2, 2.115, 2.11, .025, '#d9d2c0', .03))
        o.append(blob([tube([(0, -.3, 1.775), (s * .1, -.27, 1.76), (s * .2, -.18, 1.69)], [.05, .058, .024])], mat('#e6dfcd', rough=.95), .011, 3, 'moustache'))
        o.append(blob([ball((s * .245, .06, 2.0), (.05, .13, .09)), ball((s * .2, .17, 1.92), .1)], mat('#d9d2c0', rough=.95), .014, 4))
    o.append(tube(on(head, [(-.05, 1.69), (0, 1.683), (.05, 1.69)], -.01), .015, mat('#6e2a22')))
    brim = lambda v: V((v.x, v.y, v.z + (.42 * v.x * v.x - .16 * v.y * v.y + .012 * math.sin(math.atan2(v.y, v.x) * 5)) * min(1, max(0, (v.xy.length - .24) * 5))))
    straw = mat('#e3b655', rough=.9, bump=.6)
    o += [lathe([(0, .3), (.13, .3), (.2, .255), (.235, .14), (.262, .015), (.36, -.005), (.52, .0), (.525, .02), (.36, .018), (.25, .035)], straw, (0, .03, 2.13), (-.13, 0, 0), brim), lathe([(.258, .03), (.272, .05), (.262, .1), (.246, .11)], mat('#a8342a', rough=.8), (0, .03, 2.13), (-.13, 0, 0), sub=1)]
    torso = blob([ball((0, .04, 1.33), (.27, .18, .16)), ball((0, .02, 1.08), (.235, .2, .24)), ball((0, .02, .84), (.225, .19, .14))], cloth(shirt), .016, 9, 'torso')
    o.append(torso)
    pants = blob([ball((0, .02, .84), (.258, .222, .19))] + [tube([(s * .11, .03, .8), (s * .135, .02, .45), (s * .145, .03, .17)], [.135, .112, .115]) for s in (-1, 1)], cloth(den), .016, 7, 'pants')
    o += [pants, shell(torso, .024, cloth(den), [box((0, -.3, 1.07), (.29, .55, .42), bevel=.04)]), shell(torso, .036, cloth('#34578a'), [box((0, -.3, 1.17), (.15, .55, .12), bevel=.02)])]
    for s in (-1, 1):
        p = on(torso, [(s * .125, 1.25), (s * .15, 1.36)], .02) + [(s * .16, .02, 1.505), (s * .13, .2, 1.36), (s * .06, .235, 1.0)]
        o += [tube(p, .026, cloth(den)), ball(V((s * .125, front(torso, s * .125, 1.245) - .042, 1.245)), (.03, .014, .03), mat('#e8c24a', rough=.25, metal=.7)), tube([(s * .145, .03, .16), (s * .145, .03, .215)], .13, cloth('#6d90c4'))]
        o += shoe(s * .15, .02, '#6b4128', s=1.12)
    # arms thrown up in shock
    for s, el, wr in ((-1, (-.5, -.02, 1.28), (-.55, -.1, 1.6)), (1, (.5, -.02, 1.26), (.53, -.12, 1.57))):
        o += sleeve((s * .27, .04, 1.37), el, V(el).lerp(V(wr), .35), .083, shirt, '#a8342a')
        o.append(blob([tube([V(el).lerp(V(wr), .3), wr], [.062, .055])], skin(sk), .012, 3))
        o.append(hand(wr, sk, (s * .12, 0, 1), (0, -1, .1), (-s, 0, 0), 1.2, .5, .16))
    o.append(tube([(-.09, -.1, 1.48), (0, -.15, 1.445), (.09, -.1, 1.48)], .032, cloth('#a8342a')))
    return o


def grandma():
    sk, dress, card = '#f0b897', '#7d5bb0', '#e88aa0'
    head = blob([ball((0, .02, 1.42), (.28, .26, .26)), ball((0, -.03, 1.29), (.27, .24, .19)), ball((-.16, -.13, 1.29), .115), ball((.16, -.13, 1.29), .115), ball((0, -.1, 1.17), (.13, .11, .08)), tube([(0, -.22, 1.37), (0, -.285, 1.335)], [.032, .056]), ball((-.275, .04, 1.37), (.045, .06, .075)), ball((.275, .04, 1.37), (.045, .06, .075)), tube([(0, .02, 1.2), (0, .03, 1.0)], .09)], skin(sk), .013, 6, 'head')
    o = [head]
    silver = mat('#e9e6ef', rough=.7, coat=.2)
    curls = [ball((math.cos(a) * .25, .03 + math.sin(a) * .235, 1.5 + .05 * math.sin(a * 3)), .105) for a in [math.radians(d) for d in range(-20, 205, 25)]]
    curls += [ball((x, -.17, 1.635), .085) for x in (-.17, 0, .17)] + [ball((x, -.09, 1.7), .1) for x in (-.1, .1)] + [ball((0, .06, 1.62), (.27, .25, .15)), ball((0, .22, 1.35), (.2, .1, .14))]
    o += [blob(curls, silver, .013, 3, 'hair'), blob([ball((0, .05, 1.83), (.14, .14, .12)), ball((.05, .0, 1.87), .07), ball((-.05, .02, 1.88), .07)], silver, .013, 3, 'bun'), tube([(-.24, .1, 1.95), (.24, 0, 1.75)], .014, mat('#e8c24a', rough=.3, metal=.6)), ball((-.245, .1, 1.953), .032, mat('#e8503a', coat=1, rough=.2))]
    for s in (-1, 1):
        o += eye(head, s * .115, 1.42, .072, sk, (s * -.1, .35), .18, '#5a8a5c', .2)
        o.append(brow(head, s, .06, .18, 1.565, 1.55, .013, '#d6d0dc', .02))
        y = front(head, s * .12, 1.41) - .065
        o.append(tube([(s * .12 + math.cos(a) * .108, y + .02 * math.cos(a) * s, 1.405 + math.sin(a) * .098) for a in [i / 10 * math.tau for i in range(10)]], .0115, mat('#b8362c', rough=.2, coat=1), close=True))
        o += [tube([(s * .225, y + .03, 1.42), (s * .275, -.05, 1.41), (s * .29, .04, 1.4)], .009, mat('#b8362c', rough=.2)), ball((s * .19, front(head, s * .19, 1.29) + .012, 1.29), (.055, .02, .042), skin('#f08d86')), ball((s * .28, .02, 1.285), .024, mat('#fff7ea', rough=.15, coat=1))]
    y = front(head, 0, 1.335) - .1
    o += [tube([(-.018, y + .06, 1.425), (0, y + .045, 1.432), (.018, y + .06, 1.425)], .0105, mat('#b8362c', rough=.2)), tube(on(head, [(-.065, 1.215), (0, 1.195), (.065, 1.215)], 0), [.008, .016, .008], mat('#c23b4a', rough=.35))]
    body = blob([ball((0, .03, .92), (.25, .19, .16)), ball((0, -.03, .8), (.255, .22, .14)), ball((0, .03, .62), (.29, .26, .22)), ball((0, .03, .42), (.335, .3, .14))], cloth(dress), .016, 10, 'body')
    o += [body, shell(body, .026, cloth(card), [join([box((s * .3, 0, .85), (.46, .9, .5), rot=(0, s * .12, 0), bevel=.03) for s in (-1, 1)])])]
    flower = [(-.17, .5), (.02, .42), (.18, .52), (-.06, .56), (.1, .37), (-.22, .38), (.27, .4), (0, .66)]
    for x, z in flower:
        yy = front(body, x, z)
        o += [ball((x + math.cos(a) * .022, yy - .002, z + math.sin(a) * .022), (.016, .007, .016), mat('#ffe9f0'), seg=12) for a in [i / 5 * math.tau for i in range(5)]] + [ball((x, yy - .006, z), (.012, .006, .012), mat('#ffcb3d'), seg=12)]
    o.append(tube([(math.cos(a) * .325, .03 + math.sin(a) * .292, .315 + .012 * math.sin(a * 14)) for a in [i / 56 * math.tau for i in range(56)]], .017, cloth('#f3ecf7'), close=True))
    o += [ball((math.cos(a) * .13, -.035 + math.sin(a) * .15, 1.055 - .02 * abs(math.cos(a)) - .03), .024, mat('#fff7ea', rough=.12, coat=1), seg=16) for a in [math.radians(d) for d in range(185, 356, 17)]]
    for s in (-1, 1):
        o += [tube([(s * .11, .03, .32), (s * .115, .03, .14)], .062, mat('#d9a98c', rough=.6))] + shoe(s * .12, .02, '#6a4a86', s=.88)
        o.append(tube([(s * .115, .035, .17), (s * .115, .035, .2)], .078, cloth('#f3ecf7')))
    # clutching her handbag
    for s, el, wr in ((-1, (-.37, -.06, .74), (-.17, -.3, .68)), (1, (.37, -.06, .74), (.15, -.31, .7))):
        o += sleeve((s * .23, .03, .95), el, wr, .075, card, '#d5748c')
        o.append(hand(V(wr) + V((s * .035, -.09, .075)), sk, (-s * .62, -.22, -.6), (-s * .1, 1, -.2), (-s, 0, .7), .92, .45, .05, .1))
    o += [blob([box((0, -.42, .52), (.32, .13, .2), bevel=.05), ball((0, -.42, .46), (.17, .085, .09))], mat('#2f7f7a', rough=.35, coat=.5), .013, 5, 'bag'), tube([(-.12, -.42, .6), (-.09, -.41, .74), (.09, -.41, .74), (.12, -.42, .6)], .014, mat('#1f5a57', rough=.3)), ball((0, -.495, .6), .026, mat('#e8c24a', rough=.2, metal=.8))]
    return o


def sheriff():
    sk, tan, brown = '#a86f4c', '#c9a566', '#5a3a26'
    head = blob([ball((0, .03, 2.0), (.255, .255, .24)), ball((0, -.01, 1.83), (.275, .25, .2)), ball((0, -.06, 1.7), (.235, .19, .12)), ball((0, -.13, 1.655), (.11, .09, .07)), ball((-.275, .04, 1.9), (.045, .07, .09)), ball((.275, .04, 1.9), (.045, .07, .09)), tube([(0, -.22, 1.95), (0, -.295, 1.875)], [.05, .078]), tube([(0, .04, 1.72), (0, .06, 1.42)], .155)], skin(sk), .014, 6, 'head')
    o = [head]
    for s in (-1, 1):
        o += eye(head, s * .108, 1.965, .068, sk, (s * -.05, -.05), .52, '#3a2416', .32)
        o.append(brow(head, s, .025, .205, 2.035, 2.085, .032, '#2a1a12', .012))
        o.append(blob([tube([(0, -.275, 1.79), (s * .1, -.27, 1.785), (s * .19, -.2, 1.715), (s * .205, -.165, 1.64)], [.045, .055, .042, .018])], mat('#2a1a12', rough=.85), .011, 3, 'moustache'))
        o.append(tube([(s * .262, .02, 2.02), (s * .275, -.01, 1.9), (s * .262, -.03, 1.8)], [.03, .034, .024], mat('#2a1a12', rough=.9)))
    o.append(tube(on(head, [(-.05, 1.695), (.02, 1.7), (.07, 1.688)], -.006), .013, mat('#5c2a20')))
    curl = lambda v: V((v.x, v.y, v.z + (.95 * v.x * v.x - .22 * v.y * v.y) * min(1, max(0, (v.xy.length - .24) * 4)) - (.055 * math.exp(-(v.x / .06) ** 2) if v.z > .2 else 0)))
    felt = mat('#7a5232', rough=.9, bump=.2)
    o += [lathe([(0, .3), (.12, .315), (.19, .285), (.225, .15), (.255, .01), (.36, -.005), (.47, 0), (.475, .022), (.36, .02), (.245, .03)], felt, (0, .03, 2.12), (-.06, 0, 0), curl), lathe([(.252, .025), (.268, .04), (.256, .095), (.24, .1)], mat('#2a1a12', rough=.4), (0, .03, 2.12), (-.06, 0, 0), sub=1), star((0, -.248, 2.18), .05, -.15)]
    torso = blob([ball((0, .05, 1.36), (.37, .22, .19)), ball((0, -.05, 1.1), (.36, .31, .27)), ball((0, .02, .9), (.31, .25, .14))], cloth(tan), .017, 9, 'torso')
    pants = blob([ball((0, .03, .84), (.318, .262, .15))] + [tube([(s * .14, .03, .78), (s * .19, .02, .45), (s * .19, .03, .2)], [.155, .12, .115]) for s in (-1, 1)], cloth(brown), .016, 7, 'pants')
    o += [torso, pants, lathe([(.28, .855), (.335, .855), (.338, .935), (.28, .935)], mat('#2a1a12', rough=.35, coat=.5), (0, .015, 0), (0, 0, 0), lambda v: V((v.x, v.y * .86, v.z)), 1), box((0, -.285, .895), (.13, .05, .1), mat('#e8c24a', rough=.2, metal=.85), bevel=.02)]
    o += [star((.17, front(torso, .17, 1.33) - .012, 1.33), .075, -.1), shell(torso, .014, cloth('#a9874c'), [box((0, -.3, 1.17), (.055, .8, .5), bevel=.001)])]
    for z in (1.0, 1.12, 1.24, 1.36):
        o.append(ball((0, front(torso, 0, z) - .016, z), (.018, .01, .018), mat('#fff3d6', rough=.3), seg=16))
    yy = front(torso, -.17, 1.3)
    o += [shell(torso, .016, cloth('#a9874c'), [box((-.17, -.3, 1.29), (.16, .8, .13), bevel=.02)]), tube([(-.1, -.13, 1.535), (-.03, -.2, 1.47), (0, -.215, 1.45)], .035, cloth('#a9874c')), tube([(.1, -.13, 1.535), (.03, -.2, 1.47), (0, -.215, 1.45)], .035, cloth('#a9874c')), blob([tube([(0, -.225, 1.45), (0, front(torso, 0, 1.3) - .02, 1.3), (0, front(torso, 0, 1.14) - .025, 1.12)], [.022, .034, .045])], cloth('#2a1a12'), .01, 2)]
    for s in (-1, 1):
        o += shoe(s * .2, .02, '#3a2418', s=1.2, boot=.06)
        el, wr = (s * .62, .08, 1.1), (s * .39, -.13, .92)  # thumbs hooked in the belt
        o += sleeve((s * .35, .05, 1.41), el, V(el).lerp(V(wr), .45), .105, tan, '#a9874c')
        o += [blob([tube([V(el).lerp(V(wr), .35), wr], [.072, .062])], skin(sk), .012, 3), hand(V(wr) + V((0, -.03, .02)), sk, (-s * .5, -.3, -.75), (-s * .15, 1, -.25), (-s, 0, .6), 1.15, .3, .08)]
        o.append(tube([(s * .25, .02, 1.56), (s * .4, .05, 1.5)], .03, cloth('#a9874c')))
    o += [blob([box((-.36, -.02, .78), (.1, .15, .2), bevel=.03)], mat('#2a1a12', rough=.35, coat=.5), .013, 4), box((.35, -.04, .86), (.07, .1, .13), mat('#22262c', rough=.4), bevel=.015), tube([(.35, -.04, .92), (.35, -.02, 1.0)], .01, mat('#22262c'))]
    return o


def star(at, r, tilt=0):
    vs = [(math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .5), 0, math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .5)) for i in range(10)]
    n = len(vs)
    me = bpy.data.meshes.new('star')
    me.from_pydata([(x, -.012, z) for x, _, z in vs] + [(x, .02, z) for x, _, z in vs] + [(0, -.028, 0)], [], [(i, (i + 1) % n, 2 * n) for i in range(n)] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    g = mat('#f2c84b', rough=.22, metal=.85)
    parts = [bpy.data.objects.new('star', me)]
    bpy.context.collection.objects.link(parts[0])
    me.materials.append(g)
    parts += [ball((x, 0, z), r * .13, g, seg=12) for i, (x, _, z) in enumerate(vs) if i % 2 == 0]
    o = join(parts)
    o.data.transform(Matrix.LocRotScale(V(at), Euler((tilt, 0, 0)), None))
    return o


# ------------------------------------------------------------------ cow
def cow():
    hide, pink, dark = '#fbf4e6', '#f2a5a0', '#2b2430'
    body = blob([ball((0, .25, .98), (.4, .56, .39)), ball((0, -.2, 1.02), (.36, .36, .37)), ball((0, .62, 1.05), (.33, .27, .33)), tube([(0, -.4, 1.12), (0, -.62, 1.33)], [.25, .2])] + [tube([(x, y, .85), (x * 1.04, y, .45), (x * 1.04, y, .13)], [.16, .108, .115]) for x in (-.22, .22) for y in (-.27, .62)], skin(hide), .02, 9, 'body')
    head = blob([ball((0, -.72, 1.52), (.25, .24, .25)), ball((0, -.86, 1.36), (.21, .22, .19))], skin(hide), .016, 7, 'cowhead')
    muz = blob([ball((0, -1.0, 1.27), (.235, .17, .155)), ball((-.11, -1.08, 1.3), .095), ball((.11, -1.08, 1.3), .095)], skin(pink), .014, 6, 'muzzle')
    o = [body, head, muz]
    for c, r, src in (((.36, -.05, 1.15), .27, body), ((-.36, .32, 1.05), .31, body), ((.3, .66, 1.1), .24, body), ((-.12, .2, 1.4), .24, body), ((-.3, -.3, .92), .17, body), ((.17, -.88, 1.6), .185, head)):
        o.append(shell(src, .006, skin(dark), [blob([ball(c, r), ball(V(c) + V((0, r * .6, r * .35)), r * .6), ball(V(c) + V((0, -r * .5, -r * .4)), r * .55)], skin(dark), .02, 4)]))
    for s in (-1, 1):
        o += eye(head, s * .125, 1.555, .078, dark if s > 0 else hide, (s * .3, .1), .28, '#3a2416', None)
        o += [ball((s * .085, front(muz, s * .085, 1.32) + .008, 1.32), (.026, .016, .036), mat('#a85560', rough=.7), (0, s * .4, 0)), blob([ball((s * .36, -.66, 1.57), (.16, .045, .082), rot=(0, s * -.25, s * .3))], skin(dark), .012, 3), ball((s * .37, -.69, 1.565), (.11, .03, .05), skin(pink), (0, s * -.25, s * .3)), blob([tube([(s * .12, -.68, 1.74), (s * .2, -.69, 1.83), (s * .18, -.72, 1.93)], [.05, .042, .018])], mat('#e6d3a4', rough=.4), .01, 2)]
        for y in (-.27, .62):
            o.append(blob([tube([(s * .23, y, .16), (s * .23, y - .01, .07)], [.12, .135]), ball((s * .23, y - .06, .07), (.12, .1, .065))], mat('#453238', rough=.4), .013, 3, 'hoof'))
    o += [tube(on(muz, [(-.12, 1.2), (0, 1.175), (.13, 1.215)], 0), .011, mat('#a85560')), blob([ball((0, -.66, 1.77), (.12, .1, .075)), ball((.05, -.76, 1.75), .06), ball((-.04, -.78, 1.735), .055)], mat(dark, rough=.9), .012, 3), blob([ball((0, .42, .62), (.2, .2, .15))] + [tube([(x, y, .54), (x, y, .43)], [.036, .028]) for x in (-.08, .08) for y in (.34, .5)], skin(pink), .013, 4, 'udder')]
    o += [blob([tube([(0, .85, 1.2), (.05, 1.0, 1.05), (.1, 1.0, .75)], [.035, .026, .02])], skin(hide), .011, 2), blob([ball((.1, 1.0, .68), (.05, .05, .1))], mat(dark, rough=.9), .011, 2), tube([(math.cos(a) * .235, -.55 + math.sin(a) * .2, 1.215 + math.sin(a) * -.13) for a in [i / 12 * math.tau for i in range(12)]], .028, mat('#c8402f', rough=.5), close=True), blob([lathe([(0, .11), (.045, .1), (.065, .02), (.085, -.02), (.0, -.02)], None, (0, -.77, 1.0))], mat('#f2c84b', rough=.2, metal=.85), .009, 2)]
    # chewing on a daisy
    o += [tube([(.12, -1.13, 1.215), (.25, -1.2, 1.2), (.33, -1.22, 1.25)], .009, mat('#5f9a3f'))] + [ball((.34 + math.cos(a) * .035, -1.23, 1.27 + math.sin(a) * .035), (.022, .01, .022), mat('#ffffff'), seg=12) for a in [i / 7 * math.tau for i in range(7)]] + [ball((.34, -1.24, 1.27), .018, mat('#ffcb3d'), seg=12)]
    return o
