"""The people of Dull Creek, plus the cow.

Every person is one sculpted figure: shirt, shoulders and sleeves are melted into a
single surface, and so are hips and legs, forearms and hands, head and neck.
figure(name) poses a whole person for a picture; figure(name, game=True) returns the
same person with arms and legs apart so the game can swing them.
"""
import math
from kit import *

BLACK, SKIN = '#0c0b10', '#e8a27a'  # SKIN is swapped for the person's own tone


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
    palm_ = loft([(z * k, rx * k, ry * k, 0) for z, rx, ry in ((-.09, .05, .05), (-.04, .0505, .049), (.01, .055, .046), (.055, .071, .043), (.1, .087, .041), (.14, .092, .039), (.168, .08, .031))])
    palm_.data.transform(Matrix.LocRotScale(at, turn, None))
    p = [palm_, ball(at + a * .088 * k + x * .05 * k + n * .02 * k, (.04 * k, .032 * k, .05 * k), None, turn, 20)]
    for i, (ln, r) in enumerate(((.94, .0285), (1.06, .0295), (1.0, .0285), (.8, .026))):
        o = 1.5 - i
        d = (a + x * o * spread).normalized()
        c = at + a * (.15 - .006 * o * o) * k + x * o * .0525 * k
        pts, ang = [c], .12 + curl * .35
        for seg in (.062, .05, .042):  # each joint bends a little further toward the palm
            pts.append(pts[-1] + (d * math.cos(ang) + n * math.sin(ang)) * seg * ln * k)
            ang += curl * 1.15
        p.append(tube(pts, [r * k, r * 1.04 * k, r * k, r * .97 * k]))
    b = at + a * .078 * k + x * .062 * k + n * .012 * k
    p.append(tube([b, b + (x * (.055 - tuck * .05) + a * .032 + n * (.018 + tuck * .045)) * k, b + (x * (.078 - tuck * .12) + a * .095 + n * (.03 + tuck * .06)) * k], [.034 * k, .031 * k, .029 * k]))
    return blob(p, skin(sk), .0068, 3, 'hand')


def shoe(x, y, c, sole='#2a1c16', s=1.0, boot=0):
    up = [ball((x, y - .13 * s, .1 * s), (.125 * s, .185 * s, .1 * s)), ball((x, y + .03 * s, .12 * s), (.11 * s, .13 * s, .12 * s)), tube([(x, y + .04 * s, .12 * s), (x, y + .04 * s, .24 * s + boot)], .1 * s)]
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


# ------------------------------------------------------------------ bodies
STRAW = lambda: mat('#e3b655', rough=.9, bump=.6)


def fuse(parts, c, voxel=.0145, smooth=16, m=None):
    return blob(parts, m or cloth(c), voxel, smooth)


def loft(rings, seg=40):
    """Smooth closed form through (z, half width, half depth, y centre) rings, top to bottom or back."""
    rings = [tuple(q) + (0,) * (4 - len(q)) for q in rings]
    out = []
    for i in range(len(rings) - 1):
        p0, p1, p2, p3 = rings[max(0, i - 1)], rings[i], rings[i + 1], rings[min(len(rings) - 1, i + 2)]
        for t in [k / 6 for k in range(6)]:
            out.append([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)])
    out.append(rings[-1])
    vs = [(math.cos(a) * rx, cy + math.sin(a) * ry, z) for z, rx, ry, cy in out for a in [k / seg * math.tau for k in range(seg)]]
    fs = [(q * seg + k, q * seg + (k + 1) % seg, (q + 1) * seg + (k + 1) % seg, (q + 1) * seg + k) for q in range(len(out) - 1) for k in range(seg)]
    fs += [tuple(reversed(range(seg))), tuple(range((len(out) - 1) * seg, len(out) * seg))]
    me = bpy.data.meshes.new('loft')
    me.from_pydata(vs, [], fs)
    return _obj(me)


def _obj(me):
    o = bpy.data.objects.new('loft', me)
    bpy.context.collection.objects.link(o)
    return o


def torso_parts(w, b, dress=False):
    top = [(.88, .23 * w, .2 + .05 * b, .02 - .02 * b), (1.02, .236 * w, .2 + .09 * b, .02 - .05 * b), (1.16, .24 * w, .195 + .08 * b, .03 - .05 * b), (1.3, .25 * w, .18 + .02 * b, .04), (1.41, .21 * w, .14, .045), (1.47, .12 * w, .1, .045)]
    low = [(.36, .315 * w, .285, .03), (.42, .318 * w, .285, .03), (.58, .285 * w, .255, .03), (.74, .252 * w, .222, .025)] if dress else [(.77, .2 * w, .17, .02)]
    p = [loft(low + top)]
    for s in (-1, 1):  # neck slopes into the shoulder, shoulder rolls into the arm
        p += [tube([(s * .05, .045, 1.46), (s * .16 * w, .045, 1.43), (s * .27 * w, .04, 1.355)], [.075, .092, .1]), ball((s * .2 * w, .035, 1.29), (.12, .13, .13))]
    return p


def arm_parts(sh, el, wr, r, short=0, aim=(0, 0, -1), cuff=.7):
    """(sleeve pieces, bare pieces). The sleeve is roomy and ends in a rolled lip; the wrist goes up inside it."""
    sh, el, wr = V(sh), V(el), V(wr)
    cut = el.lerp(wr, cuff) if not short else sh.lerp(el, .72)
    way = (wr - el).normalized() if not short else (el - sh).normalized()
    pts = [sh, sh.lerp(el, .55), el, el.lerp(cut, .55), cut] if not short else [sh, sh.lerp(el, .4), cut]
    n = len(pts)
    slv = [tube(pts, [r * 1.14, r * 1.05, r * 1.0, r * .98, r * 1.0][:n], caps=False)]
    q = way.to_track_quat('Z', 'Y')
    slv.append(ball(sh, r * 1.14, seg=20))
    slv.append(tube([cut + q @ V((math.cos(a) * r * .86, math.sin(a) * r * .86, 0)) for a in [i / 10 * math.tau for i in range(10)]], r * .24, close=True))
    bend = wr + V(aim) * .055  # the wrist curves on into the hand
    inner = [el, el.lerp(wr, .55), wr, bend] if not short else [sh.lerp(el, .5), el, el.lerp(wr, .55), wr, bend]
    return slv, [tube(inner, [r * .74, r * .72, .058, .056] if not short else [r * .84, r * .86, r * .78, .058, .056])]


def leg_parts(s, w, r=.115):
    x = .115 * w ** .6
    return [tube([(s * x, .03, .84), (s * (x + .018), .02, .5), (s * (x + .022), .03, .19)], [r * 1.18, r * 1.0, r * 1.02])]


# ------------------------------------------------------------------ heads
def head(st):
    """Head, face, hair and hat at farmer size."""
    j, n, sk = st.get('jaw', 1), st.get('nose', .075), SKIN
    fat = st.get('fat', 0)
    p = [ball((0, .02, 2.02), (.265, .265, .26)), ball((0, -.01, 1.84), (.24 * j + .02 * fat, .235, .22)), ball((0, -.08, 1.69), (.165 * j + .04 * fat, .14 + .03 * fat, .11)),
         ball((-.13, -.13, 1.83), .115), ball((.13, -.13, 1.83), .115), tube([(0, -.2, 1.955), (0, -.255, 1.91), (0, -.27, 1.865)], [.042, n * .8, n]),
         tube([(0, .03, 1.72), (0, .045, 1.56), (0, .045, 1.4)], [.1 + .05 * fat, .098 + .05 * fat, .13 + .04 * fat])]
    p += [ball((s * .268, .035, 1.89), (.04, .062, .085)) for s in (-1, 1)]
    h = blob(p, skin(sk), .0125, 8, 'head')
    o = [h]
    droop, look = st.get('droop', .15), st.get('look', (0, .25))
    for s in (-1, 1):
        o += eye(h, s * .106, 1.985, st.get('eye', .077), sk, (s * -.1 + look[0], look[1]), droop, st.get('iris', '#4c7a8c'), .15)
        bz = st.get('brow', (2.1, 2.105))
        o.append(brow(h, s, .035, .19, bz[0], bz[1], st.get('browr', .02), st.get('hair', '#5a3a24'), .022))
    m, lip = st.get('mouth', 'smile'), mat('#8c3f36', rough=.6)
    if m == 'smile':
        o.append(tube(on(h, [(-.085, 1.735), (-.04, 1.712), (0, 1.706), (.04, 1.712), (.085, 1.735)]), [.007, .013, .015, .013, .007], lip))
    elif m == 'frown':
        o.append(tube(on(h, [(-.07, 1.695), (0, 1.715), (.07, 1.695)]), [.008, .015, .008], lip))
    else:  # a little round gasp
        o += [ball((0, front(h, 0, 1.71) + .012, 1.71), (.042, .022, .034), mat('#4a1a1c', rough=.6), seg=20), tube([(math.cos(a) * .044, front(h, math.cos(a) * .044, 1.71 + math.sin(a) * .036) - .003, 1.71 + math.sin(a) * .036) for a in [i / 12 * math.tau for i in range(12)]], .011, lip, close=True)]
    return h, o + st['top'](h)


def moustache(c, w=.2, drop=.09, r=.05):
    return blob([tube([(0, -.27, 1.79), (s * w * .5, -.262, 1.782), (s * w, -.185, 1.785 - drop)], [r * .95, r * 1.12, r * .42]) for s in (-1, 1)], mat(c, rough=.9), .0105, 4)


def beard(h, c, long=.1):
    p = [ball((x, front(h, x, 1.72) + .035, z), r) for x, z, r in ((-.17, 1.76, .075), (.17, 1.76, .075), (-.11, 1.67, .095), (.11, 1.67, .095), (0, 1.64 - long * .3, .11), (0, 1.62 - long, .075))]
    p += [tube([(s * .245, .0, 1.96), (s * .24, -.05, 1.84), (s * .17, -.17, 1.74)], [.035, .055, .07]) for s in (-1, 1)]
    return blob(p, mat(c, rough=.9), .013, 7)


def hair_cap(c, front_z=2.12, back=1.86):
    p = [ball((0, .055, 2.075), (.283, .262, .235)), ball((0, .15, back + .06), (.235, .16, .16))]
    o = blob(p, mat(c, rough=.75), .0135, 5)
    return o


def straw(h):
    brim = lambda v: V((v.x, v.y, v.z + (.42 * v.x * v.x - .16 * v.y * v.y + .012 * math.sin(math.atan2(v.y, v.x) * 5)) * min(1, max(0, (v.xy.length - .24) * 5))))
    hair = [blob([ball((s * .235, .07, 1.99), (.05, .13, .1)), ball((s * .17, .17, 1.9), .1)], mat('#d9d2c0', rough=.95), .0135, 5) for s in (-1, 1)]
    return hair + [moustache('#e6dfcd'), lathe([(0, .3), (.13, .3), (.2, .255), (.235, .14), (.262, .015), (.36, -.005), (.52, .0), (.525, .02), (.36, .018), (.25, .035)], STRAW(), (0, .03, 2.13), (-.13, 0, 0), brim), lathe([(.258, .03), (.272, .05), (.262, .1), (.246, .11)], mat('#a8342a', rough=.8), (0, .03, 2.13), (-.13, 0, 0), sub=1)]


def stetson(h):
    curl = lambda v: V((v.x, v.y, v.z + (.95 * v.x * v.x - .22 * v.y * v.y) * min(1, max(0, (v.xy.length - .24) * 4)) - (.055 * math.exp(-(v.x / .06) ** 2) if v.z > .2 else 0)))
    side = [blob([tube([(s * .255, .03, 2.05), (s * .262, .0, 1.93), (s * .25, -.03, 1.83)], [.04, .038, .022]), ball((s * .2, .15, 1.95), .1)], mat('#2a1a12', rough=.9), .0125, 4) for s in (-1, 1)]
    return side + [moustache('#2a1a12', .21, .15, .054), lathe([(0, .3), (.12, .315), (.19, .285), (.225, .15), (.262, .01), (.36, -.005), (.47, 0), (.475, .022), (.36, .02), (.25, .03)], mat('#7a5232', rough=.9, bump=.2), (0, .03, 2.12), (-.06, 0, 0), curl), lathe([(.258, .025), (.274, .04), (.262, .095), (.246, .1)], mat('#2a1a12', rough=.4), (0, .03, 2.12), (-.06, 0, 0), sub=1), star((0, -.254, 2.18), .05, -.15)]


def granny(h):
    silver, red = mat('#e9e6ef', rough=.7, coat=.2), mat('#b8362c', rough=.2, coat=1)
    curls = [ball((math.cos(a) * .25, .045 + math.sin(a) * .225, 2.06 + .05 * math.sin(a * 3)), .108) for a in [math.radians(d) for d in range(-15, 200, 24)]]
    curls += [ball((x, -.165, 2.2), .085) for x in (-.17, 0, .17)] + [ball((x, -.08, 2.27), .1) for x in (-.1, .1)] + [ball((0, .07, 2.19), (.265, .245, .15)), ball((0, .22, 1.92), (.2, .1, .14)), ball((0, .06, 2.38), (.14, .14, .12))]
    o = [blob(curls, silver, .0135, 6), tube([(-.24, .1, 2.5), (.24, 0, 2.3)], .014, mat('#e8c24a', rough=.3, metal=.6)), ball((-.245, .1, 2.503), .032, mat('#e8503a', coat=1, rough=.2))]
    for s in (-1, 1):
        y = front(h, s * .115, 1.98) - .068
        o += [tube([(s * .112 + math.cos(a) * .102, y + .02 * math.cos(a) * s, 1.975 + math.sin(a) * .098) for a in [i / 10 * math.tau for i in range(10)]], .0115, red, close=True), tube([(s * .21, y + .03, 1.985), (s * .265, -.05, 1.98), (s * .285, .04, 1.96)], .009, red), ball((s * .278, .02, 1.79), .024, mat('#fff7ea', rough=.15, coat=1))]
    y = front(h, 0, 1.96) - .05
    return o + [tube([(-.016, y, 1.99), (0, y - .012, 1.997), (.016, y, 1.99)], .0105, red)]


def nightcap(h):
    c = cloth('#7fa8dd')
    return [hair_cap('#c98f4e'), blob([ball((0, .04, 2.17), (.272, .262, .17)), tube([(0, .05, 2.27), (.06, .1, 2.45), (.2, .18, 2.48), (.32, .24, 2.33)], [.2, .14, .085, .045])], c, .0145, 8), blob([tube([(math.cos(a) * .272, .035 + math.sin(a) * .265, 2.15 + math.sin(a) * .03) for a in [i / 16 * math.tau for i in range(16)]], .05, None, close=True)], cloth('#f4f0e6'), .013, 3), blob([ball((.33, .245, 2.26), .075)], cloth('#f4f0e6'), .013, 2)]


def beanie(h):
    return [hair_cap('#7a3f22'), blob([ball((0, .035, 2.17), (.28, .27, .2))], cloth('#c8403a'), .0145, 6), blob([tube([(math.cos(a) * .272, .03 + math.sin(a) * .265, 2.15 + math.sin(a) * .03) for a in [i / 16 * math.tau for i in range(16)]], .05, None, close=True)], cloth('#fff3d6'), .013, 3), blob([ball((math.cos(i * 2.4) * .04, .04 + math.sin(i * 2.4) * .04, 2.41 + (i % 3) * .02), .055) for i in range(7)], cloth('#fff3d6'), .012, 2)]


def ponytail(h):
    c = '#6b3f26'
    return [hair_cap(c), blob([tube([(.0, .2, 2.3), (.05, .32, 2.42), (.16, .42, 2.3), (.2, .4, 2.05)], [.06, .09, .09, .025]), ball((.1, -.1, 2.2), (.17, .16, .08))], mat(c, rough=.7), .013, 4), tube([(0, .19, 2.29), (.02, .25, 2.35)], .072, mat('#ff5c8a', rough=.6), caps=False), blob([tube([(math.cos(a) * .272, .03 + math.sin(a) * .268, 2.125 + math.sin(a) * .02) for a in [i / 16 * math.tau for i in range(16)]], .032, None, close=True)], cloth('#7ff0e0'), .011, 3)]


def toque(h):
    puffs = [ball((math.cos(a) * .15, .03 + math.sin(a) * .15, 2.52), .15) for a in [i / 7 * math.tau for i in range(7)]] + [ball((0, .03, 2.58), .18)]
    return [hair_cap('#2b2320'), moustache('#2b2320', .16, -.02, .036), lathe([(.24, 0), (.272, .0), (.262, .2), (.245, .3), (0, .3)], cloth('#ffffff'), (0, .03, 2.12), (-.06, 0, 0), sub=1), blob(puffs, cloth('#ffffff'), .016, 5)]


def woodsman(h):
    c = '#a3522a'
    return [hair_cap(c), beard(h, c, .1), moustache(c, .16, .05, .046), blob([ball((0, .035, 2.18), (.28, .27, .19))], cloth('#2f4858'), .0145, 6), blob([tube([(math.cos(a) * .274, .03 + math.sin(a) * .266, 2.15 + math.sin(a) * .03) for a in [i / 16 * math.tau for i in range(16)]], .056, None, close=True)], cloth('#3d6076'), .013, 3)]


def souwester(h):
    flop = lambda v: V((v.x, v.y * (1.25 if v.y > 0 else 1), v.z - (.5 * v.xy.length ** 2 - .05) * (1 if v.y > 0 else .35) * (v.xy.length > .25)))
    return [beard(h, '#e4e8e6', .06), moustache('#e4e8e6', .17, .05, .046), lathe([(0, .25), (.13, .24), (.225, .16), (.27, .02), (.36, -.03), (.46, -.05), (.465, -.03), (.36, .0), (.26, .05)], mat('#f2bd2c', rough=.35, coat=.4), (0, .04, 2.13), (-.1, 0, 0), flop)]


def quiff(h):
    c = '#eceae4'
    return [hair_cap(c), blob([tube([(.2, -.12, 2.2), (.05, -.24, 2.3), (-.14, -.2, 2.3), (-.27, -.02, 2.18)], [.06, .1, .11, .06]), ball((0, -.04, 2.27), (.24, .2, .1))] + [ball((s * .262, .02, 1.97), (.035, .07, .1)) for s in (-1, 1)], mat(c, rough=.7, coat=.2), .013, 5)]


def shades(h, c='#14181c', z=1.985):
    y = front(h, 0, z) - .05
    o = [blob([ball((s * .112, y + .035, z - .005), (.1, .045, .074)) for s in (-1, 1)] + [tube([(-.05, y + .01, z + .025), (.05, y + .01, z + .025)], .018)], mat(c, rough=.08, coat=1), .0095, 3)]
    return o + [tube([(s * .2, y + .06, z + .015), (s * .272, -.04, z + .01), (s * .285, .05, z - .01)], .013, mat(c, rough=.2)) for s in (-1, 1)]


def spook(h):
    wire = [(.285, .02, 1.88), (.3, .05, 1.82), (.27, .07, 1.76), (.29, .08, 1.7), (.24, .1, 1.62), (.17, .1, 1.54)]
    return [hair_cap('#1f1a18'), blob([ball((0, -.1, 2.25), (.2, .13, .07))], mat('#1f1a18', rough=.6), .013, 4)] + shades(h) + [tube(wire, .011, mat('#f4f0e6', rough=.4)), ball((.283, .0, 1.89), .03, mat('#f4f0e6', rough=.4), seg=14)]


def ballcap(h):
    red = cloth('#2b6fb0')
    peak = lambda v: V((v.x, v.y, v.z - .5 * v.x * v.x))
    brim = lathe([(0, .012), (.2, .012), (.215, 0), (.2, -.012), (0, -.012)], cloth('#f4f0e6'), sub=1)
    for v in brim.data.vertices:
        v.co = peak(V((v.co.x * 1.12, v.co.y * 1.1 - .28, v.co.z + 2.14 + .12 * (v.co.y + .2))))
    return [hair_cap('#8a5a34'), blob([ball((0, .03, 2.17), (.282, .272, .2))], red, .0145, 6), brim, ball((0, .03, 2.37), .025, cloth('#f4f0e6'), seg=14), star((0, -.245, 2.23), .06, -.35)]


def tin_hat(h):
    g, net = mat('#6d7c45', rough=.7, coat=.1), mat('#4f5c33')
    dome = lathe([(0, .33), (.16, .315), (.29, .23), (.345, .08), (.355, -.02), (.39, -.06), (.385, -.085), (.33, -.06), (.31, .05), (0, .2)], g, (0, .02, 2.1), (.1, 0, 0), sub=1, seg=40)
    o = [hair_cap('#3a2a20'), dome, tube([(.352 * math.cos(a), .02 + .352 * math.sin(a), 2.135 - .035 * math.sin(a)) for a in [i / 28 * math.tau for i in range(28)]], .02, net, close=True), star((0, -.325, 2.24), .085, -.4)]
    return o + [tube([(s * .3, -.04, 2.06), (s * .285, -.1, 1.86), (s * .14, -.2, 1.665), (0, -.235, 1.63)], .014, net) for s in (-1, 1)]


def webbing(t, st):
    dk, sand = cloth('#4f5c33'), cloth('#b9a874')
    o = [tube(on(t, [(s * .15, 1.52), (s * .16, 1.4), (s * .14, 1.2), (s * .13, 1.0)], .01), .026, dk) for s in (-1, 1)]
    for s in (-1, 1):
        for x, z in ((.15, 1.3), (.2, .93)):
            o.append(box((s * x, front(t, s * x, z) - .03, z), (.11, .07, .12), sand, bevel=.02))
            o.append(box((s * x, front(t, s * x, z) - .045, z + .035), (.115, .06, .04), dk, bevel=.012))
    return o + belt(t, st) + [star((0, front(t, 0, 1.36) - .02, 1.36), .04)]


def foil(h):
    """A home-made tin-foil hat, for keeping the voices out."""
    f = mat('#cfdbe0', rough=.22, metal=.35)
    crumple = lambda v: V((v.x * (1 + .05 * math.sin(v.z * 31 + math.atan2(v.y, v.x) * 5)), v.y * (1 + .05 * math.cos(v.z * 27 + math.atan2(v.y, v.x) * 4)), v.z + .016 * math.sin(math.atan2(v.y, v.x) * 7)))
    cone = lathe([(0, .5), (.035, .47), (.1, .33), (.19, .17), (.275, .03), (.35, -.035), (.345, -.055), (.262, .0), (.2, .08)], f, (0, .03, 2.13), (-.1, .1, 0), crumple, sub=1, seg=26)
    return [hair_cap('#c8742e'), blob([ball((s * .2, .12, 1.94), .1) for s in (-1, 1)] + [ball((0, .2, 1.9), .14)], mat('#c8742e', rough=.8), .0135, 4), cone, ball((.05, .08, 2.63), .045, f, seg=14)]


def boffin(h):
    """Bald on top, wild at the sides, round glasses."""
    w, wire = mat('#eceae4', rough=.9), mat('#2b2f36', rough=.3)
    tufts = [ball((s * (.27 + .045 * (i % 2)), .02 + .06 * i, 1.98 + .075 * ((i * 2) % 3)), .085) for s in (-1, 1) for i in range(4)] + [ball((x, .27, 2.02), .1) for x in (-.13, 0, .13)]
    o = [blob(tufts, w, .013, 3), moustache('#eceae4', .15, .03, .04)]
    y = front(h, .115, 1.98) - .068
    for s in (-1, 1):
        o += [tube([(s * .112 + math.cos(a) * .104, y + .02 * math.cos(a) * s, 1.975 + math.sin(a) * .1) for a in [i / 10 * math.tau for i in range(10)]], .0125, wire, close=True), tube([(s * .21, y + .03, 1.985), (s * .265, -.05, 1.98), (s * .285, .04, 1.96)], .01, wire)]
    return o + [tube([(-.016, y, 1.99), (0, y - .012, 1.997), (.016, y, 1.99)], .011, wire)]


def plume(h):
    """A gladiator's helmet: bronze, cheek plates, a red brush along the top."""
    b, rim, red = mat('#d9a648', rough=.28, metal=.45), mat('#a87428', rough=.35, metal=.4), mat('#d8382c', rough=.85)
    dome = lathe([(0, .3), (.13, .29), (.24, .22), (.3, .09), (.308, -.03), (.33, -.05), (.32, -.075), (.28, -.05), (.27, .06), (0, .2)], b, (0, .03, 2.1), (.06, 0, 0), sub=1, seg=36)
    o = [hair_cap('#3a2416'), dome, tube([(math.cos(a) * .32, .03 + math.sin(a) * .32, 2.043 - .02 * math.sin(a)) for a in [i / 26 * math.tau for i in range(26)]], .022, rim, close=True)]
    for s in (-1, 1):
        o.append(blob([tube([(s * .292, -.03, 2.05), (s * .286, -.06, 1.92), (s * .235, -.13, 1.78)], [.05, .062, .036])], b, .012, 4))
        o.append(ball((s * .31, .0, 2.09), .04, rim, seg=14))
    arc = [(0, .03 - .3 * math.sin(a), 2.1 + .33 * math.cos(a)) for a in [-1.75 + i * .27 for i in range(11)]]
    o.append(blob([tube([(x, y + (y - .03) * .28, z + (z - 2.1) * .28) for x, y, z in arc], [.05, .07, .08, .085, .09, .09, .088, .08, .07, .06, .04])], red, .014, 3))
    return o + [tube(arc, .032, rim)]


def cuirass(t, st):
    """A bronze chest plate, a red cloak, a skirt of leather straps."""
    b, dk, lea = mat('#d9a648', rough=.3, metal=.4), mat('#a87428', rough=.35, metal=.4), mat('#7a4526', rough=.6)
    o = [shell(t, .03, b, [box((0, 0, 1.22), (1.1, 1.2, .56), bevel=.05)])]
    for s in (-1, 1):
        o.append(tube(on(t, [(s * .03, 1.33), (s * .1, 1.29), (s * .17, 1.33)], .034), .014, dk))
        o.append(tube(on(t, [(s * .045, 1.18), (s * .1, 1.17)], .034), .011, dk))
        o.append(tube(on(t, [(s * .045, 1.09), (s * .1, 1.08)], .034), .011, dk))
        o.append(ball((s * .17, front(t, s * .17, 1.43) - .03, 1.43), .038, dk, seg=14))
    o.append(tube(on(t, [(0, 1.3), (0, 1.18), (0, 1.02)], .033), .009, dk))
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * .36
        rx, ry = .25 * st.get('w', 1), .235
        o.append(box((math.cos(a) * rx, .02 + math.sin(a) * ry, .78), (.085, .03, .24), lea, rot=(0, 0, a + math.pi / 2), bevel=.012))
        o.append(ball((math.cos(a) * (rx + .02), .02 + math.sin(a) * (ry + .02), .71), .017, b, seg=10))
    o.append(blob([tube([(x, .24 + .03 * math.cos(x * 22), 1.5), (x * 1.15, .31 + .03 * math.cos(x * 22), 1.1), (x * 1.35, .36 + .035 * math.cos(x * 22), .52)], [.05, .06, .062]) for x in [-.2 + i * .066 for i in range(7)]], cloth('#c8342a'), .017, 5))
    return o + belt(t, st)


def horns(h):
    """The opera is nearly over."""
    gold, st, iv = '#f0c04a', mat('#cfd8dc', rough=.25, metal=.4), mat('#f7ecd2', rough=.4, coat=.4)
    hair = mat(gold, rough=.7)
    o = [hair_cap(gold), lathe([(0, .28), (.13, .27), (.23, .2), (.285, .08), (.3, 0), (.29, -.02), (.26, 0), (0, .18)], st, (0, .04, 2.13), (-.08, 0, 0), sub=1, seg=32),
         tube([(math.cos(a) * .3, .04 + math.sin(a) * .3, 2.135 + .02 * math.sin(a)) for a in [i / 24 * math.tau for i in range(24)]], .024, mat('#e8c24a', rough=.25, metal=.6), close=True), ball((0, .04, 2.42), .04, mat('#e8c24a', rough=.25, metal=.6), seg=14)]
    for s in (-1, 1):
        o.append(tube([(s * .24, .04, 2.24), (s * .37, .04, 2.27), (s * .45, .02, 2.39), (s * .43, 0, 2.54)], [.066, .056, .038, .01], iv))
        o.append(ball((s * .25, .04, 2.24), .072, mat('#e8c24a', rough=.25, metal=.6), seg=16))
        # plaits down to the waist
        o.append(blob([ball((s * (.25 + .012 * i) + .02 * (-1) ** i, -.06 - .028 * i, 1.93 - .085 * i), .062 - .002 * i) for i in range(8)], hair, .013, 3))
        o.append(ball((s * .345, -.29, 1.25), .042, mat('#d8382c', rough=.5), seg=12))
    return o


def breastplate(t, st):
    st_, gold = mat('#cfd8dc', rough=.28, metal=.35), mat('#e8c24a', rough=.25, metal=.6)
    o = [shell(t, .026, st_, [box((0, 0, 1.26), (1.1, 1.2, .44), bevel=.05)])]
    o.append(star((0, front(t, 0, 1.3) - .036, 1.3), .1, -.12))
    o.append(tube(on(t, [(x, 1.05) for x in (-.2, -.1, 0, .1, .2)], .032), .016, gold))
    return o


def kepi(h):
    """A peaked cap with a red band and a silver flame."""
    navy, red = cloth('#1c2540'), mat('#c8342a', rough=.6)
    peak = lathe([(0, .01), (.2, .012), (.214, 0), (.2, -.012), (0, -.01)], mat('#11151f', rough=.2, coat=.8), sub=1)
    for v in peak.data.vertices:
        v.co = V((v.co.x * 1.05, v.co.y * .78 - .2, v.co.z + 2.1 + .3 * (v.co.y + .1) - .5 * v.co.x ** 2))
    return [hair_cap('#1f1a18'), moustache('#1f1a18', .17, -.03, .04), lathe([(.272, 0), (.28, .02), (.276, .1), (.29, .13), (.35, .2), (.345, .235), (.28, .26), (0, .25)], navy, (0, .03, 2.1), (.07, 0, 0), sub=1, seg=36),
            lathe([(.276, 0), (.288, .01), (.286, .055), (.274, .065)], red, (0, .03, 2.115), (.07, 0, 0), sub=1, seg=36), peak,
            blob([ball((0, -.3, 2.27), (.035, .02, .035)), tube([(0, -.3, 2.29), (.015, -.305, 2.33), (0, -.31, 2.37)], [.03, .022, .008]), tube([(.01, -.3, 2.29), (.045, -.3, 2.33)], [.018, .006]), tube([(-.01, -.3, 2.29), (-.045, -.3, 2.33)], [.018, .006])], mat('#e8edf0', rough=.2, metal=.6), .009, 2)]


def sash(t, st):
    """White cross-belt, silver buttons, red stripes down the trousers."""
    white, sil, red = mat('#f7f5ee', rough=.4, coat=.3), mat('#dfe6ea', rough=.2, metal=.6), cloth('#c8342a')
    o = [tube(on(t, [(-.17, 1.47), (-.1, 1.34), (0, 1.2), (.1, 1.06), (.19, .94)], .012), .034, white)]
    o += [ball((0, front(t, 0, z) - .008, z), (.02, .012, .02), sil, seg=12) for z in (1.38, 1.1, .98)]
    for s in (-1, 1):
        o.append(blob([tube([(s * .15, .02, 1.545), (s * .09, -.1, 1.52), (s * .025, front(t, .02, 1.43) - .01, 1.45)], [.036, .038, .022])], red, .011, 3))
        o.append(lathe([(0, .02), (.075, .015), (.08, 0), (0, 0)], sil, (s * .24 * st.get('w', 1), .02, 1.462), (0, s * .42, 0), sub=1, seg=16))
    return o + belt(t, st)


def bearskin(h):
    """A tall black fur hat, and no change of expression whatsoever."""
    f = mat('#1d2026', rough=.95)
    fur = blob([ball((0, .04, 2.18), (.3, .29, .18)), ball((0, .05, 2.42), (.31, .29, .26)), ball((0, .05, 2.62), (.26, .25, .2))] + [ball((math.cos(i * 2.4) * .28, .05 + math.sin(i * 2.4) * .26, 2.14 + i * .026), .06) for i in range(20)], f, .017, 2)
    return [hair_cap('#3a2a20'), fur] + [tube([(s * .29, -.02, 2.1), (s * .27, -.1, 1.9), (s * .17, -.24, 1.74), (0, -.275, 1.7)], .016, mat('#d9a648', rough=.3, metal=.5)) for s in (-1, 1)] + [ball((.33, .05, 2.4), (.04, .06, .15), mat('#d8382c', rough=.9), seg=12)]


def tunic(t, st):
    """Scarlet, brass buttons in pairs, a white belt."""
    white, brass, navy = mat('#f7f5ee', rough=.4, coat=.3), mat('#e8c24a', rough=.2, metal=.7), cloth('#1f2947')
    o = [ball((k, front(t, k, z) - .01, z), (.024, .014, .024), brass, seg=12) for z in (1.4, 1.34, 1.2, 1.14, 1.0) for k in (0,)]
    o.append(tube(on(t, [(0, 1.46 - i * .08) for i in range(7)], .004), .012, white))
    for s in (-1, 1):
        o.append(blob([tube([(s * .15, .02, 1.545), (s * .09, -.1, 1.52), (s * .025, front(t, .02, 1.43) - .01, 1.45)], [.036, .038, .022])], navy, .011, 3))
        o.append(ball((s * .27, .02, 1.48), (.075, .08, .03), navy, seg=16))
    b = belt(t, st)
    b[0].data.materials.clear()
    b[0].data.materials.append(white)
    return o + b


def bobby_hat(h):
    navy, sil = cloth('#1c2540'), mat('#dfe6ea', rough=.2, metal=.6)
    dome = lathe([(0, .46), (.05, .455), (.15, .41), (.23, .3), (.268, .14), (.28, .02), (.33, -.03), (.345, -.05), (.32, -.062), (.26, -.03)], navy, (0, .03, 2.12), (.05, 0, 0), sub=1, seg=36)
    return [hair_cap('#8a5a34'), moustache('#8a5a34', .15, -.02, .036), dome, ball((0, .03, 2.6), .045, sil, seg=14), star((0, -.255, 2.28), .085, -.25), tube([(math.cos(a) * .283, .03 + math.sin(a) * .283, 2.155 - .013 * math.sin(a)) for a in [i / 24 * math.tau for i in range(24)]], .017, mat('#11151f', rough=.3), close=True)] + [tube([(s * .28, -.04, 2.08), (s * .265, -.1, 1.9), (s * .15, -.235, 1.7), (0, -.27, 1.665)], .013, mat('#11151f')) for s in (-1, 1)]


def bobby_coat(t, st):
    sil = mat('#dfe6ea', rough=.2, metal=.6)
    o = [ball((0, front(t, 0, z) - .008, z), (.022, .013, .022), sil, seg=12) for z in (1.4, 1.27, 1.14, 1.01)]
    o += [blob([tube([(s * .15, .02, 1.545), (s * .09, -.1, 1.52), (s * .025, front(t, .02, 1.43) - .01, 1.45)], [.038, .042, .024])], cloth('#1c2540'), .011, 3) for s in (-1, 1)]
    o.append(tube(on(t, [(0, 1.27), (.06, 1.22), (.12, 1.22), (.17, 1.28)], .014), .009, sil))
    return o + belt(t, st)


def mohawk(h):
    """Glue, patience and a bus pass."""
    pink = mat('#ff3f8e', rough=.7)
    o = [hair_cap('#5a3a34')]
    for i in range(8):
        a = -1.05 + i * .33
        y, z = .04 - math.sin(-a) * -.27, 2.09 + math.cos(a) * .24
        d = V((0, math.sin(a) * .9, math.cos(a))).normalized()
        p = V((0, .04 + math.sin(a) * .25, 2.08 + math.cos(a) * .23))
        o.append(tube([p, p + d * .16, p + d * (.36 - .02 * i)], [.066, .046, .006], pink))
    return o + [tube([(.285, .0, 1.86), (.31, -.02, 1.83), (.3, 0, 1.8), (.28, .01, 1.83)], .01, mat('#dfe6ea', rough=.2, metal=.7), close=True)]


def studs(t, st):
    lea, sil = mat('#23262e', rough=.4, coat=.4), mat('#dfe6ea', rough=.2, metal=.7)
    o = [shell(t, .022, lea, [box((s * .26, -.1, 1.24), (.34, 1.2, .72), bevel=.04)]) for s in (-1, 1)] + [shell(t, .022, lea, [box((0, .4, 1.24), (.9, .7, .72), bevel=.04)])]
    for s in (-1, 1):
        o += [ball((s * .13, front(t, s * .13, z) - .03, z), .017, sil, seg=8) for z in (1.42, 1.33, 1.24, 1.15, 1.06, .97)]
    return o + [tube(on(t, [(-.06, 1.3), (.0, 1.24), (.06, 1.3), (0, 1.36)], .012), .012, mat('#e8402c'), close=True)] + belt(t, st)


def druid(h):
    """A hood, a wreath, a great deal of beard."""
    leaf = mat('#5a8f4a', rough=.8)
    wreath = [ball((math.cos(a) * .285, .03 + math.sin(a) * .275, 2.17), (.06, .035, .05), leaf, rot=(0, .6 * (-1) ** i, a), seg=10) for i, a in enumerate([i / 18 * math.tau for i in range(18)])]
    return [hair_cap('#e6e3da'), blob([ball((s * .22, .1, 1.92), (.09, .13, .17)) for s in (-1, 1)] + [ball((0, .2, 1.86), (.2, .1, .2))], mat('#e6e3da', rough=.9), .0135, 4), beard(h, '#e6e3da', .3), moustache('#f0ede4', .17, .06, .046)] + wreath


def sickle(t, st):
    rope, gold = cloth('#c9a24a'), mat('#e8c24a', rough=.2, metal=.7)
    b = belt(t, st)[:1]
    b[0].data.materials.clear()
    b[0].data.materials.append(rope)
    return b + [tube([(.12, front(t, .12, .85) - .035, .88), (.13, front(t, .12, .7) - .05, .62)], .02, rope), tube([(-.16 + math.cos(a) * .08, front(t, -.16, .74) - .05, .74 + math.sin(a) * .08) for a in [.2 + i * .5 for i in range(9)]], [.006, .014, .018, .02, .02, .02, .018, .016, .014], gold)] + [blob([tube([(s * .14, .0, 1.55), (s * .1, -.12, 1.5), (0, front(t, 0, 1.38) - .01, 1.37)], [.05, .055, .03])], cloth('#e4ddcc'), .012, 4) for s in (-1, 1)]


def helmet(h):
    o = [blob([ball((0, .04, 2.05), (.32, .32, .3)), ball((0, .1, 1.92), (.3, .26, .22))], mat('#e8f0ea', rough=.25, coat=.8), .0165, 6)]
    cut = box((0, -.42, 1.86), (.44, .62, .42), bevel=.1)
    b = o[0].modifiers.new('b', 'BOOLEAN')
    b.object, b.operation, b.solver = cut, 'DIFFERENCE', 'EXACT'
    o[0] = apply(o[0])
    bpy.data.objects.remove(cut, do_unlink=True)
    return o + [blob([tube([(s * .1, -.26, 2.12), (s * .0, -.285, 2.12), (-s * .1, -.26, 2.12)], .055) for s in (-1, 1)] + [ball((s * .1, -.255, 2.12), .06) for s in (-1, 1)], mat('#18303a', rough=.1, coat=1), .012, 3), tube([(0, .04 + .31 * math.sin(a), 2.05 + .31 * math.cos(a)) for a in (-.75, -.35, .1, .6, 1.1)], .04, mat('#e0432c', rough=.3))]


# ------------------------------------------------------------------ clothes
def bib(t, st):
    c = st['pants']
    o = [shell(t, .024, cloth(c), [box((0, -.3, 1.05), (.29, .55, .42), bevel=.04)]), shell(t, .034, cloth('#34578a'), [box((0, -.3, 1.12), (.15, .55, .12), bevel=.02)])]
    for s in (-1, 1):
        p = on(t, [(s * .125, 1.23), (s * .145, 1.36)], .02) + [(s * .15, .02, 1.53), (s * .13, .19, 1.4), (s * .06, .225, 1.0)]
        o += [tube(p, .025, cloth(c)), ball((s * .125, front(t, s * .125, 1.235) - .04, 1.235), (.03, .014, .03), mat('#e8c24a', rough=.25, metal=.7), seg=16)]
    return o


def badge(t, st):
    dark = cloth('#a9874c')
    o = [star((.17, front(t, .17, 1.3) - .012, 1.3), .07, -.1), shell(t, .012, dark, [box((-.17, -.3, 1.27), (.15, .8, .12), bevel=.02)]), shell(t, .011, dark, [box((0, -.3, 1.17), (.05, .8, .5), bevel=.001)])]
    o.append(blob([tube([(0, front(t, 0, 1.4) - .01, 1.43), (0, front(t, 0, 1.28) - .012, 1.28), (0, front(t, 0, 1.14) - .014, 1.12)], [.022, .034, .045])], cloth('#2a1a12'), .0105, 3))
    o += [blob([tube([(s * .15, .03, 1.545), (s * .09, -.1, 1.52), (s * .02, front(t, 0, 1.42) - .01, 1.44)], [.04, .042, .024])], dark, .011, 4) for s in (-1, 1)]
    return o + belt(t, st)


def belt(t, st):
    w, b = st.get('w', 1), st.get('b', 0)
    rx, ry = .232 * w + .02, .205 + .05 * b + .018
    o = lathe([(.93, -.035), (1.0, -.035), (1.012, 0), (1.0, .035), (.93, .035)], mat('#2a1a12', rough=.35, coat=.5), sub=1)
    for v in o.data.vertices:
        v.co = V((v.co.x * rx, v.co.y * ry + .02, v.co.z + .885))
    return [o, box((0, .02 - ry - .012, .885), (.11, .035, .09), mat('#e8c24a', rough=.2, metal=.85), bevel=.015)]


def frock(t, st):
    o = []
    for d in range(198, 343, 16):  # pearls rest on top of the cardigan
        a = math.radians(d)
        _, p, n, _ = t.closest_point_on_mesh(V((math.cos(a) * .15, .01 + math.sin(a) * .2, 1.5 - .075 * abs(math.sin(a)))))
        o.append(ball(p + n * .042, .025, mat('#fff7ea', rough=.12, coat=1), seg=14))
    return o


def buttons(t, st):
    return [ball((0, front(t, 0, z) - .006, z), (.022, .011, .022), mat('#4a78a8', rough=.4), seg=14) for z in (.75, .95, 1.12, 1.28)] + [blob([tube([(s * .11, .0, 1.53), (s * .08, -.1, 1.49), (0, front(t, 0, 1.42) - .004, 1.42)], [.032, .036, .022])], cloth('#f4f0e6'), .011, 3) for s in (-1, 1)]


def pack(t, st):
    o = [blob([box((0, .34, 1.2), (.4, .24, .52), bevel=.09), box((0, .47, 1.1), (.28, .12, .24), bevel=.05)], cloth('#3f8f8c'), .0165, 6), tube([(-.25, .35, 1.54), (.25, .35, 1.54)], .095, cloth('#ffd65c'))]
    o += [tube([(x, .35 + math.cos(a) * .098, 1.54 + math.sin(a) * .098) for a in [i / 10 * math.tau for i in range(10)]], .012, mat('#7a3f22'), close=True) for x in (-.13, .13)]
    return o + [tube(on(t, [(s * .15, 1.1), (s * .165, 1.3)], .012) + [(s * .16, .02, 1.535), (s * .15, .2, 1.42)], .026, cloth('#2f6f6c')) for s in (-1, 1)]


def stripe(t, st):
    return [shell(t, .01, cloth('#7ff0e0'), [box((0, 0, 1.17), (1, 1, .07), bevel=.001)])]


def apron(t, st):
    return [shell(t, .022, cloth('#ece6d6'), [box((0, -.3, .98), (.36, .62, .62), bevel=.05)]), blob([tube([(math.cos(a) * .125, .04 + math.sin(a) * .13, 1.5 - .03 * (math.sin(a) < 0)) for a in [i / 12 * math.tau for i in range(12)]], .04, None, close=True), ball((0, -.13, 1.45), .045), tube([(0, -.13, 1.45), (.05, front(t, .05, 1.34) - .02, 1.33)], [.035, .02])], cloth('#e0432c'), .0115, 4)]


def braces(t, st):
    return [tube(on(t, [(s * .13, .93), (s * .135, 1.15), (s * .145, 1.33)], .01) + [(s * .15, .02, 1.533), (s * .13, .19, 1.4), (s * .08, .215, 1.0)], .021, cloth('#3a2418')) for s in (-1, 1)] + [ball((0, front(t, 0, z) - .005, z), (.016, .009, .016), mat('#fff3d6'), seg=12) for z in (1.0, 1.13, 1.26)] + belt(t, st)


def slicker(t, st):
    return [tube(on(t, [(0, .5 + i * .09) for i in range(11)], .003), .011, mat('#c9901c'))] + [ball((.05, front(t, .05, z) - .006, z), (.024, .012, .024), mat('#5a3a1c', rough=.3), seg=14) for z in (.78, .98, 1.16, 1.32)] + [blob([tube([(s * .13, .02, 1.54), (s * .09, -.1, 1.5), (0, front(t, 0, 1.42) - .004, 1.42)], [.036, .04, .024])], mat('#e0a820', rough=.4), .011, 3) for s in (-1, 1)]


def flightsuit(t, st):
    o = [tube(on(t, [(s * .13, .93), (s * .13, 1.15), (s * .14, 1.33)], .01) + [(s * .14, .02, 1.533), (s * .1, .2, 1.36)], .024, cloth('#e8c24a')) for s in (-1, 1)]
    return o + [tube(on(t, [(-.13, 1.18), (0, 1.17), (.13, 1.18)], .012), .024, cloth('#e8c24a'))] + belt(t, st)


def alien_tee(t, st):
    """I WANT TO GO WITH THEM, in picture form."""
    y = front(t, 0, 1.2)
    o = [ball((0, y - .004, 1.225), (.115, .022, .115), mat('#8fdc4a', rough=.7), seg=22), ball((0, front(t, 0, 1.1) - .004, 1.115), (.062, .022, .07), mat('#8fdc4a', rough=.7), seg=18)]
    o += [ball((s * .052, y - .022, 1.2), (.04, .014, .056), mat('#14181c', rough=.3), (0, s * -.5, 0), 16) for s in (-1, 1)]
    return o + [tube([(math.cos(a) * .13, .035 + math.sin(a) * .14, 1.5 - .03 * (math.sin(a) < 0)) for a in [i / 12 * math.tau for i in range(12)]], .02, cloth('#8fdc4a'), close=True)]


def labcoat(t, st):
    white, blue = cloth('#fbfaf4'), cloth('#8fb4cc')
    o = [shell(t, .013, blue, [box((0, -.3, 1.36), (.2, .6, .2), rot=(0, math.pi / 4, 0), bevel=.01), box((0, -.3, 1.44), (.17, .6, .16), bevel=.02)])]
    o.append(blob([tube([(0, front(t, 0, 1.42) - .02, 1.44), (0, front(t, 0, 1.36) - .018, 1.37), (0, front(t, 0, 1.26) - .02, 1.26)], [.034, .024, .032])], mat('#c8402c', rough=.5), .0105, 3))
    for s in (-1, 1):
        o.append(blob([tube(on(t, [(s * .15, 1.44), (s * .13, 1.36), (s * .075, 1.26), (s * .012, 1.14)], .006), [.03, .044, .038, .014])], cloth('#dcdcd4'), .011, 3))
        o.append(shell(t, .015, cloth('#dcdcd4'), [box((s * .15, -.3, .9), (.13, .8, .13), bevel=.01)]))
    o += [ball((0, front(t, 0, z) - .006, z), (.02, .011, .02), mat('#5a6a72', rough=.3), seg=12) for z in (1.04, .9, .76, .62)]
    y = front(t, .15, 1.28)
    return o + [box((.15, y - .012, 1.25), (.1, .03, .1), cloth('#dcdcd4'), bevel=.01)] + [tube([(.12 + i * .03, y - .03, 1.27), (.12 + i * .03, y - .03, 1.34)], .011, mat(c)) for i, c in enumerate(('#c8402c', '#2b5fa0', '#2f8f4a'))] + [tube(on(t, [(0, 1.06 - i * .1) for i in range(6)], .004), .006, mat('#b9b9b0'))]


def suit(tie, lapel, pin=None):
    def wear(t, st):
        white, tc = cloth('#fbf8f0'), mat(tie, rough=.4, coat=.2)
        o = [shell(t, .013, white, [box((0, -.3, 1.36), (.2, .6, .2), rot=(0, math.pi / 4, 0), bevel=.01), box((0, -.3, 1.44), (.17, .6, .16), bevel=.02)])]
        o += [blob([tube([(s * .14, .01, 1.545), (s * .1, -.1, 1.515), (s * .03, front(t, .02, 1.44) - .012, 1.455)], [.034, .038, .02])], white, .011, 3) for s in (-1, 1)]
        o.append(ball((0, -.045, 1.465), (.105, .105, .07), white, seg=20))
        o.append(blob([tube([(0, front(t, 0, 1.42) - .02, 1.44), (0, front(t, 0, 1.36) - .018, 1.37), (0, front(t, 0, 1.24) - .02, 1.24)], [.036, .026, .036])], tc, .0105, 3))
        for s in (-1, 1):  # lapels, pocket flaps
            o.append(blob([tube(on(t, [(s * .15, 1.44), (s * .125, 1.36), (s * .07, 1.26), (s * .012, 1.16)], .006), [.03, .042, .036, .014])], cloth(lapel), .011, 3))
            o.append(shell(t, .014, cloth(lapel), [box((s * .15, -.3, 1.0), (.11, .8, .05), bevel=.008)]))
        o += [ball((0, front(t, 0, z) - .006, z), (.02, .011, .02), mat('#e8c24a' if pin else '#14181c', rough=.3), seg=14) for z in (1.1, .99)]
        if pin:
            o.append(ball((-.135, front(t, -.135, 1.39) - .035, 1.385), .02, mat(pin, rough=.3), seg=12))
        return o
    return wear


def snapper(t, st):
    """Loud shirt, camera on a strap, bum bag."""
    y = front(t, 0, 1.12)
    o = [tube(on(t, [(s * .05, 1.16), (s * .11, 1.3), (s * .14, 1.42)], .012) + [(s * .15, .03, 1.54), (s * .08, .16, 1.5)], .017, mat('#2b2320')) for s in (-1, 1)]
    o += [box((0, y - .06, 1.12), (.22, .1, .15), mat('#2b2f36', rough=.4), bevel=.02), box((0, y - .062, 1.165), (.226, .1, .035), mat('#c9ced2', rough=.3), bevel=.01), box((.02, y - .06, 1.21), (.08, .07, .05), mat('#2b2f36', rough=.4), bevel=.015),
          tube([(0, y - .1, 1.105), (0, y - .185, 1.105)], .056, mat('#14181c', rough=.3)), ball((0, y - .185, 1.105), (.044, .02, .044), mat('#7fc4e0', rough=.05, coat=1), seg=18), ball((.08, y - .115, 1.165), .018, mat('#ffd65c'), seg=10)]
    for x, z in ((-.17, 1.32), (.18, 1.26), (-.2, 1.08), (.2, .98), (-.09, .98), (.09, 1.38), (-.12, 1.2)):  # flowers
        q = V((x, front(t, x, z) - .004, z))
        o += [ball(q + V((math.cos(a) * .024, 0, math.sin(a) * .024)), (.018, .007, .018), mat('#fff3d6'), seg=8) for a in [i / 5 * math.tau for i in range(5)]] + [ball(q, (.013, .012, .013), mat('#ffb52e'), seg=8)]
    return o + belt(t, st)


def pith(h):
    """A sun helmet, a moustache, and a doctorate in something dusty."""
    c, band = cloth('#e6d3a6'), cloth('#a8623c')
    return [hair_cap('#8a5a34'), moustache('#8a5a34', .17, -.02, .036), lathe([(0, .38), (.1, .37), (.22, .29), (.285, .14), (.3, .02), (.44, -.04), (.455, -.06), (.43, -.075), (.3, -.045), (.26, -.03)], c, (0, .03, 2.12), (.06, 0, 0), sub=1, seg=36), tube([(math.cos(a) * .3, .03 + math.sin(a) * .3, 2.165 - .018 * math.sin(a)) for a in [i / 24 * math.tau for i in range(24)]], .026, band, close=True), ball((0, .05, 2.5), .035, band, seg=12)]


def digger(t, st):
    """Pockets, a neckerchief, a brush for very old dirt."""
    c, red = cloth('#c9ae78'), cloth('#c8402f')
    o = [shell(t, .02, c, [box((s * .13, -.3, z), (.15, .5, .14), bevel=.02) for s in (-1, 1) for z in (1.33, 1.05)])] + [ball((s * .13, front(t, s * .13, z) - .025, z), .014, mat('#7a5138'), seg=8) for s in (-1, 1) for z in (1.36, 1.08)]
    o += [blob([tube([(s * .15, .02, 1.55), (s * .09, -.12, 1.52), (0, front(t, 0, 1.42) - .015, 1.43)], [.04, .045, .03]) for s in (-1, 1)] + [ball((0, front(t, 0, 1.36) - .02, 1.36), (.05, .025, .07))], red, .012, 3)]
    return o + belt(t, st)


def turban(h):
    c = cloth('#f7f1e2')
    o = [blob([ball((0, .04, 2.2), (.27, .28, .17))] + [tube([(math.cos(a) * .275, .03 + math.sin(a) * .28, z + math.sin(a + p) * .045) for a in [i / 16 * math.tau for i in range(16)]], .07, close=True) for z, p in ((2.14, 0), (2.2, 2.1), (2.25, 4.2))], c, .0135, 4)]
    return [hair_cap('#2a1a12')] + o + [ball((0, -.26, 2.24), (.04, .02, .05), mat('#2f9a94', rough=.2, coat=1), seg=12), moustache('#2a1a12', .19, .0, .034), beard(h, '#2a1a12', .04)]


def robe(t, st):
    """A long striped robe, a scarf over one shoulder."""
    o = [shell(t, .008, cloth('#f3e2b8'), [join([box((x, 0, .8), (.035, 1.4, 1.6), bevel=0) for x in (-.26, -.156, -.052, .052, .156, .26)])])]
    o.append(blob([tube(on(t, [(.17, 1.5), (.14, 1.38), (.13, 1.2), (.14, 1.0), (.15, .84)], .02), [.05, .06, .062, .06, .05])], cloth('#c8553d'), .012, 3))
    b = belt(t, st)[:1]
    b[0].data.materials.clear()
    b[0].data.materials.append(cloth('#c8553d'))
    return o + b


def wraps(h):
    """Bandages, applied in a hurry about 1300 BC."""
    m, d = cloth('#f4ecd4'), cloth('#a8966a')
    o = [shell(x, .012, m, [join([box((0, .1, z), (.9, .9, .085), rot=(r, .1 * (-1) ** i, 0), bevel=0) for i, (z, r) in enumerate(((2.3, .1), (2.2, -.12), (2.1, .06), (1.86, -.1), (1.72, .08), (1.6, -.08)))])]) for x in (h,)]
    o.append(blob([ball((0, .06, 2.12), (.265, .25, .235))], m, .013, 3))
    for i, (z, r) in enumerate(((2.3, .12), (2.21, -.1), (2.13, .08))):
        k = math.sqrt(max(.01, 1 - ((z - 2.12) / .235) ** 2))
        o.append(tube([(math.cos(a) * .27 * k, .06 + math.sin(a) * .255 * k, z + math.sin(a + i) * r * .3) for a in [j / 18 * math.tau for j in range(18)]], .014, d, close=True))
    return o + [blob([tube([(.2, .2, 1.95), (.34, .3, 1.8), (.36, .34, 1.58), (.44, .36, 1.42)], [.03, .034, .034, .012])], m, .011, 2)]


def bandage(t, st):
    d = cloth('#a8966a')
    o = [shell(t, .007, d, [join([box((0, 0, .72 + i * .125), (1.4, 1.2, .026), rot=(0, .16 * (-1) ** i, 0), bevel=0) for i in range(7)])])]
    return o + [blob([tube([(-.2, front(t, -.2, .95) - .01, .95), (-.24, -.3, .8), (-.2, -.36, .62), (-.25, -.36, .46)], [.03, .032, .03, .012])], cloth('#efe6cc'), .011, 2), ball((0, front(t, 0, 1.36) - .02, 1.36), (.07, .025, .06), mat('#2f9a94', rough=.15, coat=1), seg=14), tube([(math.cos(a) * .085, front(t, 0, 1.36) - .015, 1.36 + math.sin(a) * .075) for a in [j / 14 * math.tau for j in range(14)]], .014, mat('#e8c24a', rough=.2, metal=.7), close=True)]


def beret(h):
    navy = cloth('#1c2230')
    return [hair_cap('#1f1a18'), moustache('#1f1a18', .15, -.01, .032), blob([ball((.03, .04, 2.24), (.31, .3, .1), rot=(0, .16, 0)), ball((0, .04, 2.16), (.275, .275, .08))], navy, .013, 4), star((-.12, -.27, 2.24), .06, -.2)]


def whites(t, st):
    """Summer uniform. It was clean this morning."""
    gold = mat('#e8c24a', rough=.2, metal=.7)
    o = [ball((0, front(t, 0, z) - .008, z), (.02, .012, .02), gold, seg=10) for z in (1.4, 1.26, 1.12, .99)] + [ball((s * .27, .02, 1.49), (.075, .08, .026), cloth('#1c2230'), seg=16) for s in (-1, 1)]
    o.append(blob([tube(on(t, [(-.2, 1.44), (-.08, 1.22), (.06, 1.02), (.2, .88)], .012), .022)], cloth('#1c2230'), .011, 2))
    return o + belt(t, st)


def sombrero(h):
    """Wide enough to shelter the trumpet section."""
    black, gold = mat('#23262f', rough=.75, bump=.1), mat('#f0c04a', rough=.28, metal=.5)
    curl = lambda v: V((v.x, v.y, v.z + .42 * max(0, v.xy.length - .34) ** 1.35))
    o = [hair_cap('#1a1512'), moustache('#1a1512', .22, .0, .055)]
    o += [blob([tube([(s * .255, .03, 2.05), (s * .262, 0, 1.93), (s * .25, -.03, 1.84)], [.04, .036, .02])], mat('#1a1512', rough=.8), .0125, 3) for s in (-1, 1)]
    o.append(lathe([(0, .46), (.07, .45), (.13, .39), (.19, .22), (.262, .02), (.36, -.01), (.52, .0), (.66, .02), (.67, .045), (.64, .05), (.5, .03), (.25, .03)], black, (0, .05, 2.13), (-.1, 0, 0), curl, seg=40))
    o.append(lathe([(.655, .02), (.685, .03), (.685, .055), (.65, .056)], gold, (0, .05, 2.13), (-.1, 0, 0), curl, sub=1, seg=40))
    o.append(lathe([(.252, .04), (.272, .055), (.258, .1), (.235, .11)], gold, (0, .05, 2.13), (-.1, 0, 0), sub=1, seg=30))
    for i in range(11):
        a = i / 11 * math.tau
        p = curl(V((math.cos(a) * .52, math.sin(a) * .52, .035)))
        o.append(ball(Matrix.Rotation(-.1, 3, 'X') @ p + V((0, .05, 2.13)), (.036, .036, .014), gold, seg=8))
    return o


def charro(t, st):
    """Short jacket, silver down the seams, a bow tie the size of a bat."""
    gold, red, white = mat('#f0c04a', rough=.28, metal=.5), mat('#d8323c', rough=.5), cloth('#fbf8f0')
    o = [shell(t, .012, white, [box((0, -.3, 1.2), (.17, .7, .56), bevel=.02)])]
    y = front(t, 0, 1.42) - .035
    o.append(blob([tube([(0, y, 1.42), (s * .1, y + .005, 1.45), (s * .165, y + .035, 1.42)], [.026, .05, .056]) for s in (-1, 1)] + [ball((0, y - .012, 1.42), .034)], red, .0105, 3))
    for s in (-1, 1):
        o.append(tube(on(t, [(s * .1, 1.46), (s * .1, 1.32), (s * .1, 1.16), (s * .13, 1.0), (s * .2, .96)], .01), .014, gold))
        o += [ball((s * .155, front(t, s * .155, z) - .012, z), (.024, .014, .024), gold, seg=9) for z in (1.34, 1.23, 1.12)]
        o.append(ball((s * .255 * st.get('w', 1), .02, 1.475), (.08, .085, .026), gold, seg=14))
    return o + belt(t, st)


def lucha(h):
    """Has never been seen without it. His mother calls him by it."""
    gold, white = mat('#ffc83c', rough=.3, coat=.6), mat('#fff6e0', rough=.3, coat=.4)
    o = []
    for s in (-1, 1):  # flames round the eyes
        y = lambda x, z: front(h, x, z) - .008
        ring = [(s * .108 + math.cos(a) * .108, 1.985 + math.sin(a) * .1) for a in [i / 18 * math.tau for i in range(18)]]
        o.append(tube([(x, y(x, z) + .012, z) for x, z in ring], .022, gold, close=True))
        for a, l in ((.5, .12), (1.15, .13), (-.1, .1)):
            p, q = (s * .108 + s * math.cos(a) * .11, 1.985 + math.sin(a) * .1), (s * .108 + s * math.cos(a) * (.11 + l), 1.985 + math.sin(a) * (.1 + l))
            q = (max(-.25, min(.25, q[0])), min(2.23, q[1]))
            o.append(tube([(p[0], y(*p), p[1]), ((p[0] + q[0]) / 2, y((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) - .004, (p[1] + q[1]) / 2), (q[0], y(*q), q[1])], [.03, .022, .006], gold))
    o.append(star((0, front(h, 0, 2.17) - .012, 2.17), .062, -.55))
    mz = [(math.cos(a) * .115, 1.752 + math.sin(a) * .062) for a in [i / 18 * math.tau for i in range(18)]]
    o.append(tube([(x, front(h, x, z) - .004, z) for x, z in mz], .021, white, close=True))
    o.append(tube([(0, .02 + math.sin(a) * .27, 2.02 + math.cos(a) * .27) for a in [i * .24 for i in range(9)]], .022, white))
    for i in range(4):  # laced up the back
        z = 1.8 + i * .085
        o.append(tube([(-.05, .27 + .02 * (i % 2), z), (.05, .275, z + .05)], .012, white))
    return o


def ringside(t, st):
    """A cape, a belt he won in 1987, and not much else."""
    gold, cape = mat('#ffc83c', rough=.25, metal=.4), cloth('#e8344a')
    o = []
    for s in (-1, 1):
        o.append(tube(on(t, [(s * .05, 1.3), (s * .11, 1.265), (s * .18, 1.3)], .0), .011, mat('#a8693f', rough=.7)))
        o.append(ball((s * .12, front(t, s * .12, 1.31) - .002, 1.31), (.02, .008, .016), mat('#8a5236'), seg=8))
    o += [tube(on(t, [(x, z), (x * 1.1, z - .001)], .0), .008, mat('#a8693f')) for x, z in ((-.06, 1.16), (.06, 1.16), (-.06, 1.08), (.06, 1.08))]
    w = st.get('w', 1)
    vs, n, m = [], 11, 8  # the cape hangs from the shoulders and flares
    for j in range(m + 1):
        k = j / m
        for i in range(n):
            u = (i / (n - 1) - .5) * 2
            vs.append((u * (.24 * w + .13 * k), .19 + .1 * math.cos(u * 1.2) * (.3 + k) + .03 * math.sin(u * 9) * k - .16 * abs(u) ** 3 * (1 - k), 1.5 - .98 * k))
    me = bpy.data.meshes.new('cape')
    me.from_pydata(vs, [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m) for i in range(n - 1)])
    c = bpy.data.objects.new('cape', me)
    bpy.context.collection.objects.link(c)
    me.materials.append(cape)
    sm = c.modifiers.new('t', 'SOLIDIFY')
    sm.thickness = .022
    c = apply(c)
    for p in c.data.polygons:
        p.use_smooth = True
    o.append(c)
    o.append(tube([(-.23 * w, .16, 1.49), (-.17, -.05, 1.52), (0, front(t, 0, 1.44) - .02, 1.43), (.17, -.05, 1.52), (.23 * w, .16, 1.49)], .024, gold))
    o += belt(t, st)[:1]
    o.append(ball((0, .02 - .205 - .05 * st.get('b', 0) - .04, .895), (.13, .03, .09), gold, seg=20))
    o.append(star((0, .02 - .205 - .05 * st.get('b', 0) - .07, .895), .06))
    return o


def plaits(h):
    """Two plaits, two ribbons, no nonsense."""
    c = '#d9d6da'
    o = [hair_cap(c), blob([ball((s * .1, -.13, 2.215), (.15, .11, .06)) for s in (-1, 1)], mat(c, rough=.7), .013, 4)]
    for s in (-1, 1):
        o.append(blob([ball((s * (.25 + .012 * i) + .018 * (-1) ** i, -.05 - .03 * i, 1.94 - .08 * i), .058 - .0025 * i) for i in range(7)], mat(c, rough=.7), .0125, 3))
        o.append(blob([tube([(s * .33, -.235, 1.44), (s * .33 + q * .05, -.255, 1.475), (s * .33 + q * .075, -.25, 1.43)], [.018, .03, .02]) for q in (-1, 1)], mat('#e8408c', rough=.5), .0105, 3))
        o.append(tube([(s * .275, .02, 1.82), (s * .3, 0, 1.78), (s * .29, .02, 1.745), (s * .268, .03, 1.78)], .012, mat('#f0c04a', rough=.2, metal=.6), close=True))
    for i, k in enumerate((-.2, -.1, 0, .1, .2)):
        o.append(ball((k, -.1 + abs(k) * .5 - .02, 2.31 - abs(k) * .25), (.062, .05, .055), mat(('#e8408c', '#ffb52e', '#e0503c', '#ffb52e', '#e8408c')[i], rough=.6), seg=10))
    return o


def huipil(t, st):
    """White cotton, forty flowers, each one a grandchild."""
    o, cs = [], ('#e8408c', '#ffb52e', '#e0503c', '#3f8fd0')
    for i in range(9):  # an embroidered yoke
        a = -math.pi / 2 + (i - 4) * .3
        x, z = math.cos(a) * .19, 1.4 - .075 * math.cos((i - 4) * .33)
        y = front(t, x, z) - .008
        o += [ball((x + math.cos(b) * .021, y, z + math.sin(b) * .021), (.016, .009, .016), mat(cs[i % 4]), seg=6) for b in [k / 5 * math.tau for k in range(5)]] + [ball((x, y - .004, z), (.012, .01, .012), mat('#fff3a0'), seg=6)]
    o.append(shell(t, .009, cloth('#e8408c'), [box((0, 0, .5), (1.4, 1.4, .055), bevel=0), box((0, 0, .68), (1.4, 1.4, .03), bevel=0)]))
    o.append(shell(t, .009, cloth('#2f8f94'), [box((0, 0, .59), (1.4, 1.4, .06), bevel=0)]))
    o.append(blob([tube([(-.27, .1, 1.3), (-.2, .16, 1.49), (0, .19, 1.535), (.2, .16, 1.49), (.27, .1, 1.3)], [.055, .06, .06, .06, .055])] + [tube(on(t, [(s * .25, 1.38), (s * .2, 1.2), (s * .17, 1.02), (s * .17, .86)], .02), [.05, .05, .046, .034]) for s in (-1, 1)], cloth('#2f8f94'), .012, 4))
    return o


def patrol_cap(h):
    """Mirrored, at midnight. Has a whistle and a cousin in the mayor's office."""
    navy, dark = cloth('#24406e'), mat('#14181c', rough=.08, coat=1)
    o = [hair_cap('#1a1512'), moustache('#1a1512', .16, .06, .052)]
    o.append(lathe([(.272, 0), (.284, .02), (.282, .09), (.3, .12), (.335, .17), (.325, .21), (.24, .245), (0, .25)], navy, (0, .03, 2.13), (.05, 0, 0), sub=1, seg=36))
    peak = lathe([(0, .01), (.2, .012), (.214, 0), (.2, -.012), (0, -.01)], mat('#11151f', rough=.2, coat=.8), sub=1)
    for v in peak.data.vertices:
        v.co = V((v.co.x * 1.05, v.co.y * .78 - .2, v.co.z + 2.13 + .3 * (v.co.y + .1) - .5 * v.co.x ** 2))
    return o + [peak, star((0, -.285, 2.27), .055, -.1)]


def polo(t, st):
    """Light blue, short sleeves, a whistle on a string."""
    gold, navy = mat('#e8c24a', rough=.2, metal=.7), cloth('#24406e')
    o = [star((.13, front(t, .13, 1.32) - .02, 1.32), .05), box((-.13, front(t, -.13, 1.33) - .008, 1.33), (.12, .016, .035), mat('#14181c'), bevel=.004)]
    o += [ball((0, front(t, 0, z) - .006, z), (.016, .01, .016), mat('#f3efe4'), seg=8) for z in (1.4, 1.27, 1.14, 1.01)]
    o += [ball((s * .27, .02, 1.49), (.075, .08, .026), navy, seg=14) for s in (-1, 1)]
    o.append(blob([tube([(s * .15, .02, 1.545), (s * .09, -.1, 1.52), (s * .025, front(t, .02, 1.43) - .01, 1.45)], [.034, .036, .02]) for s in (-1, 1)], navy, .011, 3))
    o.append(tube(on(t, [(-.1, 1.44), (-.07, 1.3), (-.04, 1.19)], .012), .009, mat('#e0503c')))
    o.append(ball((-.04, front(t, -.04, 1.17) - .03, 1.165), (.034, .026, .026), gold, seg=10))
    return o + belt(t, st)


FOLK = dict(
    farmer=dict(shirt='#c8402f', pants='#3f67a0', top=straw, wear=bib, hair='#d9d2c0', browr=.024, brow=(2.115, 2.105), nose=.092, mouth='gasp', look=(0, .5), pose='panic', tone='#e8a27a'),
    sheriff=dict(shirt='#c9a566', pants='#5a3a26', shoe='#3a2418', top=stetson, wear=badge, w=1.28, b=1, fat=1, jaw=1.12, nose=.082, eye=.07, droop=.45, look=(0, 0), iris='#3a2416', hair='#2a1a12', brow=(2.045, 2.095), browr=.03, mouth='frown', pose='belt', tone='#a86f4c'),
    grandma=dict(shirt='#e88aa0', dress='#7d5bb0', shoe='#6a4a86', top=granny, wear=frock, w=.98, nose=.052, eye=.072, hair='#d6d0dc', browr=.012, brow=(2.125, 2.11), iris='#5a8a5c', pose='bag', size=.86, big=1.16, tone='#f0b897'),
    sleepwalker=dict(shirt='#cfe0f5', dress='#cfe0f5', shoe='#7fa8dd', top=nightcap, wear=buttons, droop=.62, look=(0, 0), hair='#b57a3c', pose='zombie', tone='#f0b897'),
    camper=dict(shirt='#ee8a30', pants='#55704a', top=beanie, wear=pack, hair='#7a3f22', short=1, pose='wave', tone='#e8a27a'),
    jogger=dict(shirt='#ff5c8a', pants='#3a3566', shoe='#f4f0e6', top=ponytail, wear=stripe, w=.88, nose=.052, eye=.08, hair='#6b3f26', browr=.013, short=1, pose='run', tone='#8a5638'),
    cook=dict(shirt='#fbf7ee', pants='#5a6a80', shoe='#2b2320', top=toque, wear=apron, w=1.16, b=.7, fat=.7, nose=.088, hair='#2b2320', pose='relax', tone='#c98a62'),
    lumberjack=dict(shirt='#b5322b', pants='#4a5668', top=woodsman, wear=braces, w=1.22, b=.3, nose=.086, hair='#a3522a', browr=.028, brow=(2.08, 2.1), mouth='frown', pose='belt', tone='#e8a27a'),
    fisherman=dict(shirt='#f2bd2c', dress='#f2bd2c', shoe='#2f4a3c', boot=.1, short_hem=1, slick=1, top=souwester, wear=slicker, w=1.05, nose=.092, hair='#d9dedb', browr=.026, pose='relax', tone='#d98f68'),
    senator=dict(iris='#5e3822', shirt='#2c3f66', pants='#2c3f66', shoe='#2b1d16', top=quiff, wear=suit('#d63a2c', '#364c78', '#d63a2c'), w=1.2, b=.9, fat=.8, jaw=1.08, nose=.088, hair='#eceae4', browr=.026, brow=(2.1, 2.115), droop=.3, pose='wave', tone='#eaa585'),
    agent=dict(iris='#5e3822', shirt='#262a30', pants='#262a30', shoe='#14181c', top=spook, wear=suit('#14181c', '#343a42'), w=1.14, jaw=1.12, nose=.074, hair='#1f1a18', browr=.024, brow=(2.105, 2.1), look=(0, 0), mouth='frown', pose='belt', tone='#a86f4c'),
    tourist=dict(iris='#5e3822', shirt='#f0763c', pants='#d8c79a', shoe='#f4f0e6', top=ballcap, wear=snapper, w=1.1, b=.8, fat=.5, nose=.08, eye=.082, hair='#8a5a34', short=1, mouth='gasp', look=(0, .4), pose='panic', tone='#f0b897'),
    soldier=dict(iris='#5e3822', shirt='#7b8a4e', pants='#6d7a45', shoe='#2b2320', top=tin_hat, wear=webbing, w=1.1, jaw=1.06, nose=.076, hair='#3a2a20', browr=.022, look=(0, .15), mouth='frown', pose='belt', tone='#d99b74'),
    believer=dict(iris='#5e3822', shirt='#5b3f8c', pants='#4a5668', shoe='#f4f0e6', top=foil, wear=alien_tee, w=1.1, b=.7, fat=.4, nose=.078, eye=.086, hair='#c8742e', short=1, mouth='gasp', look=(0, .6), pose='wave', tone='#f0b897'),
    scientist=dict(iris='#5e3822', shirt='#f6f5ee', dress='#f6f5ee', shoe='#3a2a20', top=boffin, wear=labcoat, cuff=.93, hose='#4a4238', w=.98, nose=.084, eye=.074, hair='#eceae4', browr=.024, brow=(2.12, 2.13), look=(0, .3), pose='relax', tone='#a86f4c'),
    gladiator=dict(iris='#5e3822', shirt='#b5322b', pants='#c98a62', shoe='#7a4526', top=plume, wear=cuirass, w=1.2, b=.4, jaw=1.12, nose=.09, hair='#3a2416', browr=.028, short=1, mouth='frown', pose='belt', tone='#c98a62'),
    diva=dict(iris='#3f7a8c', shirt='#f6efe2', dress='#e9dcf5', shoe='#e8c24a', top=horns, wear=breastplate, w=1.24, b=1, fat=.9, nose=.058, eye=.084, hair='#d9a838', browr=.014, mouth='gasp', look=(0, .5), pose='wave', tone='#f0b897'),
    carabiniere=dict(iris='#3a2416', shirt='#1f2947', pants='#1f2947', shoe='#14181c', top=kepi, wear=sash, w=1.08, jaw=1.06, nose=.084, hair='#1f1a18', browr=.026, look=(0, 0), mouth='frown', pose='belt', tone='#d99b74'),
    guard=dict(iris='#3a2416', shirt='#d8302a', pants='#1c2230', shoe='#14181c', top=bearskin, wear=tunic, w=1.04, jaw=1.06, nose=.08, hair='#3a2a20', browr=.022, look=(0, 0), mouth='frown', pose='relax', tone='#f0b897'),
    bobby=dict(iris='#5e3822', shirt='#1f2947', pants='#1f2947', shoe='#14181c', top=bobby_hat, wear=bobby_coat, w=1.12, b=.4, jaw=1.08, nose=.088, hair='#8a5a34', browr=.026, look=(0, 0), mouth='frown', pose='belt', tone='#eaa585'),
    punk=dict(iris='#3f7a8c', shirt='#e9e4d6', pants='#b5322b', shoe='#1b1e24', top=mohawk, wear=studs, w=.94, nose=.07, eye=.084, hair='#5a3a34', browr=.02, short=1, mouth='frown', pose='wave', tone='#f0b897'),
    druid=dict(iris='#5a8a5c', shirt='#f3efe4', dress='#f3efe4', shoe='#7a5138', top=druid, wear=sickle, w=1.06, b=.4, nose=.09, eye=.074, hair='#e6e3da', browr=.03, brow=(2.11, 2.12), look=(0, .5), pose='zombie', tone='#e8a27a'),
    digger=dict(iris='#5e3822', shirt='#d9c08a', pants='#b89a62', shoe='#7a4a2c', top=pith, wear=digger, w=1.02, b=.3, nose=.09, eye=.082, hair='#8a5a34', browr=.022, short=1, mouth='gasp', look=(0, .5), pose='wave', tone='#eaa585'),
    merchant=dict(iris='#3a2416', shirt='#3f8f9c', dress='#3f8f9c', shoe='#8a5a34', top=turban, wear=robe, w=1.1, b=.6, fat=.5, nose=.092, eye=.078, hair='#2a1a12', browr=.026, look=(0, .3), pose='wave', tone='#b87a50'),
    mummy=dict(iris='#5a8a5c', shirt='#efe6cc', pants='#efe6cc', shoe='#e0d4b0', top=wraps, wear=bandage, w=.98, nose=.05, eye=.092, hair='#efe6cc', browr=.012, droop=.45, mouth='frown', look=(0, .3), pose='zombie', tone='#c4b083'),
    tourpol=dict(iris='#3a2416', shirt='#f4f3ea', pants='#f4f3ea', shoe='#1b1e24', top=beret, wear=whites, w=1.12, b=.5, jaw=1.08, nose=.086, hair='#1f1a18', browr=.026, look=(0, 0), mouth='frown', pose='belt', tone='#a86f4c'),
    mariachi=dict(iris='#3a2416', shirt='#23262f', pants='#23262f', shoe='#3a2418', top=sombrero, wear=charro, w=1.14, b=.7, fat=.5, jaw=1.05, nose=.09, eye=.08, hair='#1a1512', browr=.028, look=(0, .3), pose='wave', tone='#c98a62'),
    luchador=dict(iris='#5e3822', shirt='#c98a62', pants='#12a5a0', shoe='#ffc83c', boot=.1, top=lucha, wear=ringside, w=1.3, b=.8, fat=.4, jaw=1.12, nose=.05, eye=.078, hair='#ffc83c', browr=.001, mouth='frown', look=(0, .1), pose='belt', tone='#12a5a0'),
    abuela=dict(iris='#3a2416', shirt='#fdf8ec', dress='#fdf8ec', shoe='#a8542c', top=plaits, wear=huipil, w=1.06, b=.5, fat=.4, nose=.07, eye=.072, hair='#b8b4ba', browr=.015, brow=(2.115, 2.11), droop=.3, look=(0, .3), pose='relax', size=.86, big=1.14, tone='#b87a50'),
    policia=dict(iris='#3a2416', shirt='#9cc4e0', pants='#24406e', shoe='#14181c', top=patrol_cap, wear=polo, w=1.2, b=1, fat=.8, jaw=1.08, nose=.09, eye=.074, droop=.4, hair='#1a1512', browr=.03, brow=(2.08, 2.1), short=1, look=(0, 0), mouth='frown', pose='belt', tone='#b87a50'),
    pilot=dict(shirt='#5d7a45', pants='#5d7a45', shoe='#2b2320', top=helmet, wear=flightsuit, mouth='gasp', pose='panic', tone='#e8a27a'),
)


def purse(at, k=1.0):
    """Handbag hanging from its handle; at is the middle of the handle's top bar."""
    x, y, z = at
    q = lambda dx, dy, dz: (x + dx * k, y + dy * k, z + dz * k)
    return [blob([box(q(0, 0, -.27), (.42 * k, .13 * k, .2 * k), bevel=.055 * k), ball(q(0, 0, -.32), (.225 * k, .09 * k, .1 * k))], mat('#2f7f7a', rough=.35, coat=.5), .013, 6, 'bag'),
            tube([q(-.17, 0, -.19), q(-.205, 0, -.07), q(-.17, 0, -.005), q(0, 0, 0), q(.17, 0, -.005), q(.205, 0, -.07), q(.17, 0, -.19)], .019 * k, mat('#1f5a57', rough=.3)),
            tube([q(-.2, 0, -.175), q(0, 0, -.165), q(.2, 0, -.175)], .02 * k, mat('#e8c24a', rough=.2, metal=.8)), ball(q(0, -.03, -.165), .03 * k, mat('#e8c24a', rough=.2, metal=.8), seg=16)]


def arms(st, s, game):
    """Shoulder, elbow, wrist and the hand settings for each pose."""
    w, r = st.get('w', 1), .083 * st.get('w', 1) ** .35
    sh = (s * .27 * w, .04, 1.355)
    X = s * .27 * w
    down = dict(aim=(s * .04, -.08, -1), palm=(-s, .15, 0), thumb=(0, -1, 0), curl=.42)
    p = 'relax' if game else st['pose']
    if game and s > 0 and st['pose'] == 'bag':
        down['curl'] = .95
    if p == 'panic':
        return sh, (X + s * .235, -.02, 1.24), (X + s * .27, -.11, 1.55), r, dict(aim=(s * .12, 0, 1), palm=(0, -1, .1), thumb=(-s, 0, 0), curl=.45, spread=.16)
    if p == 'belt':  # knuckles on the hips, thumbs hooked over the belt
        return sh, (X + s * .27, .1, 1.1), (X + s * .075, -.075, .955), r, dict(aim=(-s * .42, -.42, -.8), palm=(-s * .75, .65, .05), thumb=(-s * .5, -.1, .85), curl=.62, spread=.05, tuck=.1)
    if p == 'bag':  # overhand grip on the handle, thumbs wrapped round on her side
        return sh, (X + s * .13, -.0, 1.08), (s * .118, -.27, 1.04), r, dict(aim=(-s * .06, -1, -.12), palm=(0, -.12, -1), thumb=(-s, 0, 0), curl=1.0, spread=.0, tuck=.9)
    if p == 'zombie':
        return sh, (X + s * .02, -.26, 1.33), (X - s * .03, -.52, 1.36), r, dict(aim=(0, -1, -.35), palm=(0, .35, -1), thumb=(-s, 0, 0), curl=.35, spread=.12)
    if p == 'wave' and s < 0:
        return sh, (X + s * .22, -.02, 1.26), (X + s * .27, -.08, 1.56), r, dict(aim=(s * .15, 0, 1), palm=(0, -1, .1), thumb=(-s, 0, 0), curl=.15, spread=.2)
    if p == 'run':
        return sh, (X + s * .08, .14 if s > 0 else -.1, 1.12), (X + s * .02, -.13 if s > 0 else -.32, 1.12 if s > 0 else 1.25), r, dict(aim=(-s * .1, -1, .35 if s > 0 else .8), palm=(-s, 0, 0), thumb=(0, 0, 1) if s > 0 else (0, 1, .4), curl=.95, spread=.02, tuck=.8)
    if game:
        return sh, (X + s * .05, .035, 1.12), (X + s * .075, -.0, .915), r, down
    return sh, (X + s * .075, .05, 1.11), (X + s * .1, -.02, .885), r, down


def figure(name, game=False):
    """Whole posed person, or {body, armL, armR, leg} with each limb's pivot at its joint."""
    st = FOLK[name]
    w, b, dress = st.get('w', 1), st.get('b', 0), st.get('dress')
    vinyl = mat(st['shirt'], rough=.35, coat=.4) if st.get('slick') else None
    h, o = head(st)
    k = st.get('big', 1.0) * (1.3 if game else 1.06)
    for q in o:  # oversized heads, more so in the game where people are seen from far off
        q.data.transform(Matrix.Translation((0, .04, 1.52)) @ Matrix.Scale(k, 4) @ Matrix.Translation((0, -.04, -1.52)))
    sl, limbs = [], {}
    for s in (-1, 1):
        sh, el, wr, r, hd = arms(st, s, game)
        d = V(hd['aim']).normalized()
        a, bare = arm_parts(sh, el, wr, r, st.get('short', 0), d, st.get('cuff', .7))
        hnd = hand(V(wr) + d * .03, SKIN, size=1.13 if name != 'grandma' else .94, **hd)
        sk = blob(bare + [hnd], skin(SKIN), .0072 if not game else .0105, 13 if not game else 6, 'arm')
        if game:
            limbs['armL' if s < 0 else 'armR'] = ([fuse(a, st['shirt'], .014, 7, vinyl), sk], sh)
            if name == 'grandma' and s > 0:
                limbs['armR'][0].extend(purse((wr[0] + .03, wr[1] - .03, wr[2] - .19), .74))
        else:
            sl += a
            o.append(sk)
    if dress:
        if dress == st['shirt']:
            t = fuse(torso_parts(w, b, True) + sl, dress, m=vinyl)
            o.append(t)
        else:  # open cardigan over the dress
            t = fuse(torso_parts(w, b, True), dress)
            coat = shell(t, .024, cloth(st['shirt']), [join([box((s * .33, 0, 1.2), (.5, 1.2, .78), rot=(0, s * .1, 0), bevel=.03) for s in (-1, 1)])])
            o += [t, blob([coat] + sl, cloth(st['shirt']), .0145, 9)]
    else:
        t = fuse(torso_parts(w, b) + sl, st['shirt'])
        o.append(t)
        hips = [loft([(.7, .2 * w, .17, .02), (.78, .23 * w, .2 + .03 * b, .02), (.87, .237 * w, .21 + .05 * b, .02), (.94, .225 * w, .198 + .05 * b, .015)])]
        o.append(fuse(hips + ([] if game else leg_parts(-1, w) + leg_parts(1, w)), st['pants'], .0155, 9))
    o += st['wear'](t, st)
    if name == 'grandma' and not game:
        o += purse((0, -.455, .965))
    x = .115 * w ** .6
    for s in (-1, 1):
        sx = x + .022
        if game and s > 0:
            break
        if dress:
            low = [tube([(s * .115, .03, .5), (s * .12, .03, .14)], .064, mat(st['hose'], rough=.8) if 'hose' in st else skin(SKIN) if name != 'fisherman' else mat(st['shoe'], rough=.4))]
            sx = .12
        elif game:
            low = [fuse(leg_parts(s, w), st['pants'], .0155, 5)]
        else:
            low = []
        low += shoe(s * sx, .02, st.get('shoe', '#6b4128'), s=1.08 if not dress else .95, boot=st.get('boot', 0))
        if game:
            limbs['leg'] = (low, (s * sx, .03, .84 if not dress else .5))
        else:
            o += low
    if game:
        return dict(body=(o, (0, 0, 0)), **limbs)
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


# ------------------------------------------------------------------ the other animals: they stand on the cow's skeleton
def _legs(c, hoof, r=.09, top=.8, x=.2, paw=False):
    o = [blob([tube([(s * x, y, top), (s * x * 1.05, y, .42), (s * x * 1.06, y, .12)], [r * 1.5, r, r * .95])], skin(c), .013, 4) for s in (-1, 1) for y in (-.27, .62)]
    for s in (-1, 1):
        for y in (-.27, .62):
            o.append(blob([ball((s * x * 1.06, y - .06, .07), (r * 1.25, r * 1.6, .07))] if paw else [tube([(s * x * 1.06, y, .15), (s * x * 1.06, y - .015, .06)], [r * 1.05, r * 1.25])], mat(hoof, rough=.5), .012, 3))
    return o


def sheep():
    wool, dark, pink = '#f7f1e2', '#4a4048', '#d99a96'
    W = mat(wool, rough=.95)
    puffs = [ball((0, .2, 1.0), (.42, .62, .4))]
    for i in range(46):  # curls, spread evenly over the back and sides
        t = (i + .5) / 46
        a, z = i * 2.4, 1 - 1.72 * t
        k = math.sqrt(max(0, 1 - z * z))
        puffs.append(ball((math.cos(a) * k * .44, .2 + math.sin(a) * k * .62, 1.0 + z * .4), .15))
    body = blob(puffs, W, .019, 2, 'wool')
    head = blob([ball((0, -.74, 1.5), (.2, .22, .23)), ball((0, -.92, 1.36), (.15, .2, .15)), tube([(0, -.4, 1.15), (0, -.66, 1.4)], [.19, .17])], skin(dark), .015, 6)
    o = [body, head] + _legs(dark, '#2a2428', .075, .75)
    o.append(blob([ball((math.cos(i * 2.4) * .13, -.62 + math.sin(i * 2.4) * .12, 1.66 + (i % 3) * .03), .1) for i in range(9)] + [ball((0, -.62, 1.62), (.19, .17, .1))], W, .015, 2))
    for s in (-1, 1):
        o += eye(head, s * .105, 1.53, .068, dark, (s * .25, .05), .22, '#3a2416', None)
        o += [blob([ball((s * .31, -.64, 1.5), (.16, .05, .07), rot=(0, s * .35, s * .2))], skin(dark), .012, 3), ball((s * .32, -.675, 1.495), (.1, .03, .04), skin(pink), (0, s * .35, s * .2)), ball((s * .05, front(head, s * .05, 1.38) + .006, 1.38), (.018, .012, .024), mat('#1f1a1e'))]
    o += [tube(on(head, [(-.08, 1.285), (0, 1.27), (.08, 1.29)], 0), .009, mat('#1f1a1e')), blob([ball((0, .93, 1.02), (.1, .1, .12)), ball((0, .98, .92), .085)], W, .015, 2)]
    return o


def goat():
    coat, brown, pink, horn = '#f1e9da', '#9a6a44', '#d99a96', '#8a7a68'
    body = blob([ball((0, .22, 1.0), (.31, .54, .32)), ball((0, -.16, 1.02), (.29, .32, .33)), ball((0, .56, 1.04), (.28, .26, .3)), tube([(0, -.36, 1.12), (0, -.6, 1.4)], [.21, .165])] + [ball((s * .2, y, .8), (.12, .15, .2)) for s in (-1, 1) for y in (-.27, .62)], skin(coat), .018, 6, 'goat')
    head = blob([ball((0, -.72, 1.54), (.18, .2, .2)), ball((0, -.93, 1.4), (.13, .2, .13)), ball((0, -1.06, 1.36), (.115, .1, .105))], skin(coat), .014, 6)
    o = [body, head] + _legs('#6b4a34', '#2f2622', .072, .72)
    o += [shell(src, .006, skin(brown), [blob([ball(c, r), ball(V(c) + V((0, r * .6, r * .3)), r * .7)], skin(brown), .02, 4)]) for c, r, src in (((0, .5, 1.2), .36, body), ((0, -.3, 1.0), .22, body), ((.13, -.76, 1.6), .17, head))]
    for s in (-1, 1):
        o += eye(head, s * .1, 1.56, .066, brown if s > 0 else coat, (s * .35, .1), .2, '#c98a2c', None)
        o.append(tube([(s * .08, -.64, 1.7), (s * .1, -.55, 1.88), (s * .14, -.38, 1.97), (s * .19, -.22, 1.92), (s * .22, -.15, 1.82)], [.058, .054, .044, .03, .012], mat(horn, rough=.7)))
        o += [blob([ball((s * .27, -.66, 1.53), (.15, .045, .065), rot=(0, s * .5, s * .1))], skin(brown), .012, 3), ball((s * .045, front(head, s * .045, 1.4) + .006, 1.4), (.016, .012, .02), mat('#8a5550'))]
    o += [tube(on(head, [(-.08, 1.325), (0, 1.31), (.08, 1.33)], 0), .009, mat('#8a5550')), blob([tube([(0, -1.0, 1.29), (0, -1.03, 1.16), (.01, -1.0, 1.03)], [.06, .045, .012])], mat(coat, rough=.95), .012, 2), blob([tube([(0, .8, 1.2), (0, .93, 1.32), (0, .96, 1.42)], [.06, .055, .02])], skin(brown), .012, 3), tube([(math.cos(a) * .215, -.49 + math.sin(a) * .185, 1.27 + math.sin(a) * -.13) for a in [i / 12 * math.tau for i in range(12)]], .026, mat('#2f7d6a', rough=.6), close=True), ball((0, -.71, 1.12), (.05, .05, .055), mat('#f2c84b', rough=.2, metal=.8))]
    return o


def dog():
    """A Roman street dog. Answers to several names, all of them food."""
    tan, dark, cream = '#d9a05c', '#5a3a28', '#f7ead2'
    body = blob([ball((0, .2, .98), (.25, .52, .25)), ball((0, -.18, 1.0), (.27, .32, .31)), ball((0, .56, 1.0), (.23, .24, .25)), tube([(0, -.36, 1.12), (0, -.6, 1.4)], [.2, .17])] + [ball((s * .17, y, .84), (.11, .15, .19)) for s in (-1, 1) for y in (-.27, .62)], skin(tan), .017, 7, 'dog')
    head = blob([ball((0, -.7, 1.55), (.25, .24, .23)), ball((0, -.94, 1.45), (.14, .2, .12))], skin(tan), .015, 6)
    muz = blob([ball((0, -.98, 1.435), (.145, .19, .115)), ball((.055, -1.05, 1.42), .085), ball((-.055, -1.05, 1.42), .085)], skin(cream), .013, 5)
    o = [body, head, muz] + _legs(tan, cream, .08, .8, .18, True)
    o += [shell(body, .006, skin(dark), [blob([ball((0, .3, 1.26), (.24, .4, .16)), ball((.1, .05, 1.2), .13)], skin(dark), .02, 4)]), shell(body, .005, skin(cream), [ball((0, -.46, .95), (.15, .2, .26))]), shell(head, .006, skin(dark), [ball((-.13, -.86, 1.63), .15)])]
    for s in (-1, 1):
        o += eye(head, s * .115, 1.6, .076, dark if s < 0 else tan, (s * .2, .1), .12, '#5e3822', None)
        o.append(blob([tube([(s * .2, -.64, 1.72), (s * .32, -.66, 1.66), (s * .35, -.7, 1.48), (s * .33, -.72, 1.38)], [.07, .08, .075, .05])], skin(dark), .013, 3))
    o += [ball((0, -1.17, 1.49), (.06, .045, .045), mat('#1f1a1e', rough=.15, coat=1)), tube(on(muz, [(-.1, 1.385), (0, 1.365), (.1, 1.385)], 0), .01, mat('#5a2f2a')), blob([tube([(.03, -1.08, 1.365), (.035, -1.14, 1.31), (.035, -1.15, 1.23)], [.042, .046, .034])], mat('#f0788a', rough=.35), .01, 3)]
    o += [blob([tube([(0, .78, 1.1), (0, .95, 1.28), (.02, 1.0, 1.5), (.04, .93, 1.64)], [.06, .055, .05, .025])], skin(tan), .012, 3), blob([ball((.04, .93, 1.64), (.045, .045, .06))], skin(cream), .011, 2)]
    red = mat('#d8382c', rough=.8)
    o += [tube([(math.cos(a) * .222, -.49 + math.sin(a) * .2, 1.27 + math.sin(a) * -.14) for a in [i / 12 * math.tau for i in range(12)]], .036, red, close=True), blob([ball((0, -.66, 1.08), (.13, .045, .1)), ball((0, -.65, .99), (.06, .035, .08))], red, .012, 2)]
    return o


def horse():
    """Seen the thing in the sky in 1947. Has been waiting for someone to ask."""
    coat, dark, white, mane = '#a8623a', '#4a2c22', '#fbf1dd', '#f0d9a2'
    # round barrel, strong neck that climbs forward, thighs that melt into the body, long clean legs
    legs = [tube([(s * .155, y + (0 if y > 0 else 0), 1.04), (s * .205, y + (.05 if y > 0 else -.01), .74), (s * .205, y, .47), (s * .207, y + (.025 if y > 0 else 0), .3), (s * .207, y - .01, .1)], [.17, .1, .068, .052, .06]) for s in (-1, 1) for y in (-.27, .62)]
    body = blob([ball((0, .2, 1.08), (.31, .56, .3)), ball((0, -.2, 1.08), (.29, .33, .34)), ball((0, .58, 1.12), (.3, .28, .31)), tube([(0, -.34, 1.16), (0, -.56, 1.4), (0, -.74, 1.68)], [.27, .205, .155])] + legs, skin(coat), .0165, 6, 'horse')
    head = blob([ball((0, -.8, 1.78), (.185, .2, .2)), ball((0, -.94, 1.66), (.15, .19, .17)), ball((0, -1.1, 1.53), (.13, .17, .14)), ball((0, -1.2, 1.46), (.15, .13, .125))], skin(coat), .013, 6)
    muz = shell(head, .006, skin('#6e4636'), [ball((0, -1.27, 1.42), (.2, .165, .17))])
    o = [body, head, muz, shell(head, .008, skin(white), [blob([ball((0, -.96, 1.86), (.075, .09, .12)), ball((0, -1.08, 1.7), (.045, .12, .14)), ball((0, -1.22, 1.6), (.06, .09, .1))], skin(white), .015, 3)])]
    for c, r in (((.32, .62, 1.24), .25), ((-.3, .1, .98), .27), ((.28, -.24, .96), .2)):  # pinto patches
        o.append(shell(body, .006, skin(white), [blob([ball(c, r), ball(V(c) + V((0, r * .7, r * .3)), r * .65), ball(V(c) + V((0, -r * .5, -r * .45)), r * .6)], skin(white), .02, 4)]))
    for s in (-1, 1):
        for y in (-.27, .62):
            if (s > 0) != (y > 0):
                o.append(shell(body, .006, skin(white), [box((s * .207, y, .2), (.3, .3, .27), bevel=.03)]))
            o.append(blob([lathe([(0, .17), (.058, .17), (.07, .13), (.098, .02), (.092, 0), (0, 0)], None, (s * .207, y - .025, 0))], mat(dark, rough=.4), .009, 2))
        o += eye(head, s * .125, 1.8, .075, coat, (s * .35, .05), .2, '#4a2c18', None)
        o += [blob([tube([(s * .1, -.7, 1.94), (s * .125, -.7, 2.05), (s * .115, -.72, 2.15)], [.055, .058, .018])], skin(coat), .011, 3), ball((s * .118, -.752, 2.035), (.028, .018, .062), skin('#e0a890'), (0, s * .1, 0), seg=14)]
        o.append(ball((s * .075, front(head, s * .075, 1.49) + .004, 1.49), (.026, .018, .034), mat('#2f1c18'), (0, s * .5, 0)))
    # a big square smile
    lip = front(head, 0, 1.4)
    o += [blob([ball((0, lip + .075, 1.355), (.115, .085, .035))], skin('#6e4636'), .01, 2), box((0, lip + .045, 1.4), (.175, .09, .06), mat('#4a2430'), bevel=.014)] + [box((x, lip + .004 + x * x * 3.2, 1.402), (.044, .036, .056), mat('#fff6dc'), (0, 0, x * 5), .006) for x in (-.069, -.023, .023, .069)]
    # mane down the neck in overlapping locks, a forelock, a long tail
    M = mat(mane, rough=.9)
    crest = [(-.74, 1.93), (-.64, 1.86), (-.56, 1.76), (-.48, 1.66), (-.4, 1.56), (-.32, 1.47)]
    o.append(blob([ball((0, y + .02, z - .02), (.065, .1, .1)) for y, z in crest] + [tube([(.02, y + .02, z), (.13, y, z - .06), (.19 + i * .008, y - .02, z - .24)], [.06, .062, .02]) for i, (y, z) in enumerate(crest)] + [tube([(0, -.74, 2.0), (.015, -.93, 1.99), (.03, -1.0, 1.87)], [.07, .055, .018]), tube([(0, -.74, 2.0), (-.04, -.91, 1.98), (-.06, -.97, 1.88)], [.06, .045, .015])], M, .013, 2))
    o.append(blob([tube([(0, .8, 1.27), (0, .95, 1.24), (.01, 1.03, 1.0), (.0, 1.02, .66), (.02, .98, .46)], [.05, .075, .1, .085, .015]), tube([(0, .92, 1.2), (.06, 1.02, .9), (.07, 1.02, .56)], [.05, .06, .015])], M, .014, 2))
    # striped blanket, Western saddle, halter
    red, teal, cream = cloth('#c8402f'), cloth('#2f9a94'), cloth('#f6e3b8')
    for g, c, w, z0 in ((.022, red, .66, .98), (.028, cream, .52, .98), (.034, teal, .4, .98), (.04, red, .1, .98)):
        o.append(shell(body, g, c, [box((0, .16, z0 + .4), (1.2, w, .8), bevel=0)]))
    hide = mat('#6b3d22', rough=.45)
    o += [shell(body, .062, hide, [ball((0, .15, 1.36), (.4, .235, .22))]), blob([ball((0, .33, 1.47), (.2, .06, .095)), ball((0, .16, 1.42), (.13, .2, .05)), ball((0, -.02, 1.45), (.13, .06, .07)), tube([(0, -.04, 1.47), (0, -.07, 1.57)], [.035, .028]), ball((0, -.075, 1.585), (.052, .052, .024))], hide, .012, 3)]
    for s in (-1, 1):
        o += [tube([(s * .335, .12, 1.18), (s * .385, .1, .9)], .022, hide), tube([(s * .385 + 0, .1 + math.cos(a) * .055, .83 + math.sin(a) * .07) for a in [i / 10 * math.tau for i in range(10)]], .017, mat('#d9dde0', rough=.25, metal=.8), close=True)]
    strap = mat('#2f7d8a', rough=.6)
    o += [shell(head, .016, strap, [box((0, -1.08, 1.56), (.6, .5, .05), rot=(.75, 0, 0), bevel=0)]), shell(head, .016, strap, [box((0, -.76, 1.7), (.6, .045, .8), rot=(.2, 0, 0), bevel=0)])]
    return o


def donkey():
    """Carries everything. Complains about all of it."""
    fur, dark, pale = '#9a8b84', '#4a3c3a', '#f3e9d6'
    legs = [tube([(s * .16, y, 1.0), (s * .2, y + (.03 if y > 0 else 0), .72), (s * .202, y, .46), (s * .204, y + (.02 if y > 0 else 0), .3), (s * .204, y - .01, .1)], [.16, .098, .07, .056, .062]) for s in (-1, 1) for y in (-.27, .62)]
    body = blob([ball((0, .2, 1.02), (.34, .56, .34)), ball((0, -.2, 1.04), (.3, .32, .33)), ball((0, .58, 1.05), (.29, .26, .29)), tube([(0, -.34, 1.14), (0, -.55, 1.34), (0, -.7, 1.54)], [.25, .19, .16])] + legs, skin(fur), .0165, 6, 'donkey')
    head = blob([ball((0, -.77, 1.62), (.2, .21, .21)), ball((0, -.94, 1.5), (.165, .19, .165)), ball((0, -1.1, 1.38), (.165, .16, .15))], skin(fur), .013, 6)
    o = [body, head, shell(head, .008, skin(pale), [blob([ball((0, -1.18, 1.34), (.22, .15, .17))], skin(pale), .015, 3)]), shell(body, .005, skin(pale), [ball((0, .18, .68), (.24, .5, .14))])]
    o.append(shell(body, .006, skin(dark), [box((0, .2, 1.4), (.05, 1.3, .3), bevel=.02), box((0, -.16, 1.2), (.9, .05, .5), bevel=.02)]))  # the cross every donkey wears
    for s in (-1, 1):
        for y in (-.27, .62):
            o.append(blob([lathe([(0, .16), (.056, .16), (.068, .12), (.088, .02), (.082, 0), (0, 0)], None, (s * .204, y - .022, 0))], mat(dark, rough=.4), .009, 2))
        o.append(shell(head, .01, skin(pale), [ball((s * .14, -.9, 1.655), (.11, .11, .105))]))
        o += eye(head, s * .118, 1.655, .078, fur, (s * .2, .02), .42, '#4a2c18', None)
        # ears with opinions of their own
        q = 1 if s > 0 else .72
        o += [blob([tube([(s * .12, -.68, 1.7), (s * .28, -.63, 1.84), (s * (.37 + (1 - q) * .35), -.62, 1.88 + .19 * q), (s * (.41 + (1 - q) * .8), -.63, 1.86 + .38 * q)], [.06, .086, .08, .022])], skin(fur), .012, 3), blob([tube([(s * .225, -.7, 1.81), (s * .285, -.705, 1.86), (s * (.37 + (1 - q) * .35), -.69, 1.89 + .18 * q)], [.02, .045, .03])], skin('#e0a890'), .009, 2)]
        o.append(ball((s * .07, front(head, s * .07, 1.42) + .002, 1.42), (.024, .018, .03), mat('#4a3030'), (0, s * .4, 0)))
    lip = front(head, 0, 1.3)
    o += [box((0, lip + .03, 1.3), (.15, .07, .05), mat('#4a2430'), bevel=.012)] + [box((s * .026, lip + .0, 1.303), (.047, .036, .06), mat('#fff6dc'), (0, 0, s * .1), .006) for s in (-1, 1)]
    M = mat(dark, rough=.9)
    crest = [(-.62, 1.79), (-.55, 1.69), (-.48, 1.59), (-.4, 1.5), (-.32, 1.42)]
    o.append(blob([ball((0, y, z), (.045, .075, .1)) for y, z in crest], M, .013, 2))
    o += [blob([tube([(0, .8, 1.14), (.02, .92, 1.0), (.03, .94, .74)], [.045, .03, .026])], skin(fur), .011, 2), blob([ball((.03, .94, .66), (.055, .055, .11))], M, .012, 2)]
    # a serape with bobbles, a basket of flowers on each side, a straw hat with room for the ears
    pink, gold, teal, cream = cloth('#e0457f'), cloth('#f2c04a'), cloth('#2f9a94'), cloth('#fbf0d8')
    for g, c, w in ((.022, pink, .74), (.028, gold, .58), (.034, teal, .44), (.04, cream, .27), (.046, pink, .15)):
        o.append(shell(body, g, c, [box((0, .19, 1.33), (1.2, w, .8), bevel=0)]))
    for s in (-1, 1):
        o += [ball((s * .355, -.13 + i * .128, .93), .03, (gold, teal, pink)[i % 3], seg=10) for i in range(6)]
        o.append(lathe([(0, .0), (.1, .0), (.15, .22), (.165, .22), (.165, .25), (.13, .25), (0, .19)], mat('#c9964e', rough=.8), (s * .46, .19, .84), seg=16, sub=0))
        o += [tube([(s * .46 + math.cos(q) * r, .19 + math.sin(q) * r, z) for q in [k / 12 * math.tau for k in range(12)]], .012, mat('#a8743c', rough=.8), close=True) for r, z in ((.118, .9), (.14, .98))]
        o += [ball((s * .46 + math.cos(k * 1.26) * .085, .19 + math.sin(k * 1.26) * .085, 1.1 + (k % 2) * .03), (.055, .055, .042), mat(('#ff7ab8', '#ffb02e', '#fbf4e6', '#ff6a3c', '#c77dff')[k]), seg=12) for k in range(5)] + [ball((s * .46, .19, 1.14), .055, mat('#ffb02e'), seg=12)]
        o.append(tube([(s * .4, .19, 1.08), (s * .28, .19, 1.38), (0, .19, 1.46)], .017, mat('#6b3d22')))
    straw = mat('#ecc877', rough=.8)
    hat = [lathe([(0, .17), (.07, .165), (.1, .12), (.115, .02), (.26, -.01), (.275, .012), (.26, .022), (.12, .04), (0, .04)], straw, seg=26, sub=1), lathe([(.112, .03), (.121, .03), (.115, .075), (.106, .075)], mat('#e0457f'), seg=22, sub=0)]
    for h in hat:
        h.data.transform(Matrix.LocRotScale(V((0, -.83, 1.835)), Euler((.2, 0, 0)), V((.66, .8, .95))))
    return o + hat


def camel():
    """Has seen dynasties come and go. Was not impressed by any of them."""
    fur, dark, cream = '#d9a45c', '#a8743c', '#efd6a4'
    # deep chest, tucked belly, a neck that dips before it climbs, thighs that melt into the body
    legs = [tube([(s * .2, y + (.03 if y > 0 else 0), .98), (s * .212, y + (.05 if y > 0 else -.02), .7), (s * .21, y, .47), (s * .212, y + (.03 if y > 0 else 0), .28), (s * .212, y, .1)], [.15, .092, .07, .05, .058]) for s in (-1, 1) for y in (-.27, .62)]
    body = blob([ball((0, .2, 1.07), (.31, .56, .28)), ball((0, -.22, 1.04), (.28, .33, .34)), ball((0, .58, 1.06), (.26, .24, .27)), ball((0, .2, 1.36), (.2, .3, .26)), ball((0, .22, 1.53), (.125, .16, .17)), tube([(0, -.36, 1.06), (0, -.66, .9), (0, -.92, 1.02), (0, -1.0, 1.36), (0, -.96, 1.7)], [.23, .175, .15, .125, .12])] + legs, skin(fur), .0165, 6, 'camel')
    head = blob([ball((0, -1.0, 1.8), (.16, .2, .15)), ball((0, -1.2, 1.75), (.12, .2, .105)), ball((0, -1.35, 1.715), (.13, .1, .098)), ball((0, -1.02, 1.7), (.12, .17, .1))], skin(fur), .013, 6)
    o = [body, head]
    for s in (-1, 1):
        for y in (-.27, .62):
            # a worn patch on each knee and wide, soft, two-toed feet
            o.append(ball((s * .211, y - .028, .468), (.06, .055, .078), skin(dark), seg=16))
            o.append(blob([ball((s * .212 + q * .044, y - .055, .052), (.058, .105, .052)) for q in (-1, 1)] + [ball((s * .212, y + .01, .07), (.07, .07, .06))], skin(dark), .012, 2))
            o += [ball((s * .212 + q * .044, y - .15, .05), (.027, .018, .02), mat('#4a3020'), seg=10) for q in (-1, 1)]
    # a shaggy bib down the front of the neck
    o.append(blob([ball((math.sin(i * 2.6) * .05, y, z), (.075, .06, .1), rot=(-.3, 0, math.sin(i * 1.7) * .3)) for i, (y, z) in enumerate([(-1.09, 1.52), (-1.12, 1.4), (-1.125, 1.27), (-1.1, 1.14), (-1.07, 1.02), (-1.0, .9), (-.9, .82)])] + [ball((s * .06, y, z), (.055, .055, .1)) for s in (-1, 1) for y, z in ((-1.08, 1.3), (-1.03, 1.0), (-.88, .8))], skin(dark), .013, 2))
    o += [blob([ball((math.sin(i * 2.4) * .07, .22 + math.cos(i * 2.4) * .1, 1.67 + (i % 3) * .02), (.055, .06, .06), rot=(0, math.sin(i * 2.4) * .8, 0)) for i in range(8)], skin(dark), .013, 2), blob([ball((math.sin(i * 2.4) * .05, -.93 + math.cos(i * 2.4) * .06, 1.95 + (i % 2) * .02), .055) for i in range(6)], skin(dark), .013, 2)]
    for s in (-1, 1):
        o += eye(head, s * .1, 1.86, .066, fur, (s * .3, .05), .5, '#4a2c18', None)
        o += [blob([ball((s * .17, -.9, 1.92), (.045, .04, .09), rot=(0, s * .5, 0))], skin(fur), .011, 2), ball((s * .05, front(head, s * .05, 1.76) + .008, 1.76), (.022, .014, .014), mat('#5a3a26')), tube([(s * .16, -1.1, 1.89), (s * .2, -1.16, 1.89)], .012, mat('#3a2416'))]
    o += [blob([ball((s * .045, -1.4, 1.71), (.06, .045, .036)) for s in (-1, 1)] + [ball((0, -1.375, 1.6), (.085, .05, .03))], skin(cream), .011, 2), box((0, -1.4, 1.652), (.17, .05, .075), mat('#4a2430'), bevel=.012)]
    # big flat square teeth, a gap in the middle, none of them recently brushed
    o += [box((s * (.0245 + i * .044), -1.428 + i * .008, 1.655 + (i % 2) * .004), (.04, .034, .068), mat('#f2e3b4'), (0, 0, s * i * .2), .005) for s in (-1, 1) for i in (0, 1)]
    # a saddle cloth from the good end of the market
    red, gold, teal = cloth('#c8402f'), cloth('#f2c84b'), cloth('#2f9a94')
    for g, c, (w, z0) in ((.022, red, (.62, 1.0)), (.03, gold, (.5, 1.08)), (.037, teal, (.38, 1.16))):
        o.append(shell(body, g, c, [box((0, .2, z0 + .4), (1.2, w, .8), bevel=0)]))
    o += [ball((s * .335, -.08 + i * .14, .975), (.022, .022, .05), gold, seg=8) for s in (-1, 1) for i in range(5)] + [ball((s * .335, -.08 + i * .14, 1.02), .02, teal, seg=8) for s in (-1, 1) for i in range(5)]
    o += [tube([(math.cos(a) * .15, -1.17 + math.sin(a) * .03, 1.75 + math.sin(a) * .135) for a in [i / 14 * math.tau for i in range(14)]], .016, red, close=True), tube([(math.cos(a) * .165, -.93 + math.sin(a) * .185, 1.2 + math.sin(a) * .03) for a in [i / 14 * math.tau for i in range(14)]], .026, red, close=True)] + [ball((x, -1.17 + abs(x) * .3, 1.12), (.028, .028, .05), c, seg=8) for x, c in ((-.09, gold), (0, teal), (.09, gold))]
    return o + [blob([tube([(0, .78, 1.2), (0, .87, 1.0), (.01, .88, .82)], [.045, .032, .03])], skin(fur), .011, 2), blob([ball((.01, .88, .78), (.05, .05, .09))], skin(dark), .011, 2)]
