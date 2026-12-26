"""Builds the flying set and packs it into the game page.

    python export.py ../../public/nobody-saw-nothing/index.html

Each mesh becomes quantised positions, normals, baked colours (with soft contact
shadows) and indices, base64 in one JSON line between the MODELS markers.
"""
import base64
import json
import re
import struct
import sys
from pathlib import Path
from kit import *  # loads bpy, which provides mathutils
from mathutils.bvhtree import BVHTree
import alien
import folk
import landmarks
import planes
import refits
import england, egypt, maya, hold
import roma
import roswell
from alien import INK, SKIN

K = 1.2  # saucer units to ship units
OUT, TRIS = {}, {}


def three(p):  # Blender is z-up facing -Y, three.js is y-up facing +Z
    return (p[0], p[2], -p[1])


def info(o):
    m = o.data.materials[0]
    return re.sub(r'\.\d+$', '', m.name), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value > 0


def slim(o, n):
    o.data.calc_loop_triangles()
    have = len(o.data.loop_triangles)
    if have > n:
        d = o.modifiers.new('d', 'DECIMATE')
        d.ratio = n / have
        m = list(o.data.materials)
        o = apply(o)
        o.data.materials.clear()
        o.data.materials.append(m[0])
    return o


def fib(n):
    g = math.pi * (3 - math.sqrt(5))
    return [V((math.cos(i * g) * math.sqrt(1 - z * z), math.sin(i * g) * math.sqrt(1 - z * z), z)) for i in range(n) for z in [1 - 2 * (i + .5) / n]]


RAYS = fib(48)


def pack(name, objs, budget, scale=1, pivot=(0, 0, 0), ao=.5, tint=None, people=False, shade=(), deep=1, reach=.45, morph=None):
    """budget is a triangle count shared between the objects by surface detail; shade objects only cast soft shadow."""
    pivot = V(pivot)
    for o in objs:
        o.data.calc_loop_triangles()
    tot = sum(len(o.data.loop_triangles) ** .5 for o in objs)
    objs = [slim(o, max(60, budget * len(o.data.loop_triangles) ** .5 / tot)) for o in objs]
    allv, allf = [], []
    for o in objs:
        b = len(allv)
        allv += [v.co.copy() for v in o.data.vertices]
        allf += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
    for o in shade:
        b = len(allv)
        allv += [v.co.copy() for v in o.data.vertices]
        allf += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
    tree = BVHTree.FromPolygons(allv, allf)
    moves = {k: [] for k in morph or {}}  # extra poses: where each point goes
    layers = {k: ([], [], [], []) for k in ('lit', 'glow', 'skin')}  # skin is stored white and tinted per person
    for o in objs:
        c, g = info(o)
        g = g and not people
        bare = people and c == folk.SKIN
        me = o.data
        me.calc_loop_triangles()
        P_, N, C, I = layers['skin' if bare else 'glow' if g else 'lit']
        base = len(P_)
        rgb = (1, 1, 1) if bare else lin(c)[:3]
        for v in me.vertices:
            n, k = v.normal, 1
            if ao and not g:
                rays = [r if r.dot(n) > 0 else -r for r in RAYS]
                hits = sum(1 for r in rays if tree.ray_cast(v.co + n * .006, r, reach)[0] is not None)
                k = (1 - ao * hits / len(rays)) ** deep
            P_.append(three((v.co - pivot) * scale))
            N.append(three(n))
            for q, f in (morph or {}).items():
                moves[q].append(three((f(v.co, c) - v.co) * scale))
            col = tint(v.co) if tint and g else rgb
            C.append([x * k for x in col])
        I += [base + i for t in me.loop_triangles for i in t.vertices]
    out = {}
    for k, (P_, N, C, I) in layers.items():
        if not I:
            continue
        m = max(abs(x) for p in P_ for x in p)
        assert len(P_) < 65536
        srgb = lambda x: 12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055
        data = (b''.join(struct.pack('<3h', *[round(x / m * 32767) for x in p]) for p in P_)
                + b''.join(struct.pack('<3b', *[max(-127, min(127, round(x * 127))) for x in p]) for p in N)
                + b''.join(struct.pack('<3B', *[max(0, min(255, round(srgb(max(0, x)) * 255))) for x in p]) for p in C)
                + struct.pack(f'<{len(I)}H', *I))
        out[k] = [len(P_), len(I), round(m, 5), base64.b64encode(data).decode()]
        TRIS[name + ':' + k] = len(I) // 3
    if morph:
        assert len(out) == 1
        out['morph'] = {}
        for q, d in moves.items():
            m = max(abs(x) for p in d for x in p)
            out['morph'][q] = [round(m, 5), base64.b64encode(struct.pack(f'<{len(d) * 3}h', *[round(x / m * 32767) for p in d for x in p])).decode()]
    assert name not in OUT, f'two models are called {name}'
    OUT[name] = out


def fresh():
    reset()


def hull():
    s = alien.saucer()
    top, low, band, rim, tub = s[:5]
    tub.data.flip_normals()  # the cockpit is seen from inside
    ports = s[8:8 + 2 * alien.PORTS]

    def warm(p):
        t = math.cos(math.atan2(p.y, p.x) * alien.PORTS) * .5 + .5
        a, b = lin('#8d9490'), lin('#fff1c4')
        return [a[i] + (b[i] - a[i]) * min(1, t * 1.5) for i in range(3)]
    pack('hull', [top, low, rim, tub] + s[5:8], 9000, K, ao=.55)
    pack('band', [band], 3000, K, tint=warm)
    for i in range(3):
        pack(f'port{i}', [ports[j * 2] for j in range(i, alien.PORTS, 3)], 1000, K)
    pack('portrim', [ports[j * 2 + 1] for j in range(alien.PORTS)], 2400, K, ao=0)


def crew():
    h, e, grin = alien.pilot_head('grin')
    h2, e2, flat = alien.pilot_head('flat')
    piv, sc = (0, .04, 1.6), 1.38
    jaw = lambda c, _: alien.JAW(c)
    pack('grin', grin, 1800, sc, piv, ao=.3, morph=dict(shut=alien.shut_mouth(h[0]), jaw=jaw))  # first: it follows the face
    pack('head', h, 6500, sc, piv, ao=.5, morph=dict(jaw=jaw))
    pack('eyes', e[::3], 2400, sc, (0, .04, 1.885), ao=0)
    pack('flat', flat, 300, sc, piv, ao=0)
    fresh()
    SHADE = mat('#808080')
    cushion = [box((0, -.03, .75), (.74, .62, .1), SHADE, (0, 0, 0), .01), box((0, .24, 1.3), (.74, .08, 1.1), SHADE, (-.16, 0, 0), .01)]
    pack('torso', alien.pilot_torso() + alien.pilot_legs(), 3600, sc, piv, ao=.42, shade=cushion)
    fresh()
    for s, n in ((-1, 'handL'), (1, 'handR')):
        pack(n, [alien.long_hand((0, 0, 0), (0, -1, -.1), (0, 0, 1), -s, 1.6, .55)], 1400, 1, ao=.55)
    for s, n in ((-1, 'gripL'), (1, 'gripR')):
        pack(n, [alien.grip_hand(s)], 1700, 1, ao=.5)
    pack('stick', alien.stick(), 1400, 1, ao=.4)
    fresh()
    pale, rib = mat('#33424c', rough=.35), mat('#8a4a30')  # dark frame, so arms and armrests never blend
    # the whole chair: ribbed back, padded seat, armrests and a pedestal
    # the back stops at the shoulders and rolls away behind, so the big round skull has nothing to sink into
    fr = [(-.37, .3, .72), (-.42, .35, .95), (-.46, .43, 1.2), (-.4, .54, 1.4), (-.2, .6, 1.47), (.2, .6, 1.47), (.4, .54, 1.4), (.46, .43, 1.2), (.42, .35, .95), (.37, .3, .72)]
    o = [tube(fr, .052, pale)]
    for k in range(7):
        z = .8 + k * .1
        w = .4 if z < 1.35 else .34
        yy = .32 + (z - .95) * .18 + max(0, z - 1.1) ** 2 * 1.5
        o.append(tube([(w * q / 6, yy + .04 * (1 - (q / 6) ** 2), z) for q in range(-6, 7)], .054, rib))
    for k in range(5):
        o.append(tube([(.06 * q, .24 - k * .125, .75 + .015 * (q / 6) ** 2) for q in range(-6, 7)], [.05] + [.062] * 11 + [.05], rib))
    o.append(tube([(-.38, .3, .72), (-.4, -.28, .72), (-.3, -.37, .72), (.3, -.37, .72), (.4, -.28, .72), (.38, .3, .72)], .052, pale))
    for s in (-1, 1):
        o += [tube([(s * .42, .36, 1.06), (s * .45, .1, 1.08), (s * .45, -.2, 1.07)], [.045, .062, .055], pale), tube([(s * .45, -.14, 1.05), (s * .41, -.2, .74)], .032, pale)]
    o += [tube([(0, 0, .74), (0, 0, .5)], .1, pale)]
    for q in o:  # snug: the back of the chair meets the pilot's back
        q.data.transform(Matrix(((.88, 0, 0, 0), (0, .72, 0, -.039), (0, 0, 1, 0), (0, 0, 0, 1))))
    sitter = alien.pilot_torso()[:1] + alien.pilot_legs() + [ball((0, .02, 1.98), (.33, .33, .36), pale)]
    pack('seat', o, 9000, sc, piv, ao=.95, shade=sitter, deep=2.4)


def desk():
    """One curved console with everything built in. Its top matches topAt() in the game, where the live buttons and sticks sit."""
    steel, dark, pale, chrome = mat('#64757c'), mat('#2c393f', rough=.6), mat('#d9d4bf'), mat('#c4ced0', rough=.2, metal=.6)
    top = lambda r: .5 - (r - 1.42) * .42
    prof = [(1.0, -.3), (1.0, top(1.04) - .05), (1.05, top(1.05)), (1.84, top(1.84)), (1.9, top(1.9) - .04), (1.9, -.3)]
    n, end = 56, 1.5
    vs = [(math.sin(a) * r, -math.cos(a) * r, z) for a in [(k / n * 2 - 1) * end for k in range(n + 1)] for r, z in prof]
    m = len(prof)
    fs = [(k * m + q, k * m + q + 1, k * m + m + q + 1, k * m + m + q) for k in range(n) for q in range(m - 1)] + [tuple(range(m))[::-1], tuple(n * m + q for q in range(m))]
    me = bpy.data.meshes.new('console')
    me.from_pydata(vs, [], fs)
    me.materials.append(steel)
    body = bpy.data.objects.new('console', me)
    bpy.context.collection.objects.link(body)
    ok, _, nn, _ = body.ray_cast(V((0, -1.4, 3)), V((0, 0, -1)))
    if ok and nn.z < 0:
        me.flip_normals()
    o = [body]

    def put(a, r, objs, h=0):
        t = Matrix.LocRotScale(V((math.sin(a) * r, -math.cos(a) * r, top(r) + h)), Euler((.4, 0, a)), None)
        for q in objs:
            q.data.transform(t)
            o.append(q)
    plate = lambda w, d, c: box((0, 0, .005), (w, d, .035), c, (0, 0, 0), .012)
    ring = lambda r, w, c: tube([(math.cos(q) * r, math.sin(q) * r, .02) for q in [k / 20 * math.tau for k in range(20)]], w, c, close=True)
    for s in (-1, 1):
        put(s * .36, 1.2, [ball((0, 0, 0), (.22, .22, .03), dark, seg=24), ring(.225, .022, chrome)])  # stick wells
        put(s * .98, 1.36, [plate(.3, .5, dark)] + [box((q * .125, y, .026), (.03, .012, .01), pale, (0, 0, 0), .002) for q in (-1, 1) for y in (-.18, -.09, 0, .09, .18)])  # throttle quadrants
        put(s * .7, 1.44, [ring(.158, .02, chrome)])
        if s > 0:
            put(1.26, 1.58, [ring(.122, .016, chrome)])
        for a, k in ((.66, 1.12), (.82, 1.13)):  # gauges
            put(s * a, k, [ball((0, 0, .01), (.088, .088, .022), pale, seg=22), ring(.09, .016, dark), box((.012, .02, .034), (.012, .075, .01), mat('#e0432c'), (0, 0, -.6 * s), .002)])
        put(s * .45, 1.7, [plate(.34, .13, dark)] + [q for x in (-.12, -.04, .04, .12) for q in (tube([(x, 0, .02), (x, .025 * (1 if round(x * 100) % 8 else -1), .085)], [.012, .017], chrome),)])  # toggles
        put(s * 1.4, 1.28, [plate(.2, .46, dark)] + [box((x, y, .03), (.018, .3, .008), pale, (0, 0, 0), .002) for x, y in ((-.05, 0), (.05, 0))] + [box((-.05, .07, .045), (.07, .045, .035), mat('#e0432c'), (0, 0, 0), .008), box((.05, -.06, .045), (.07, .045, .035), mat('#ffcf5a'), (0, 0, 0), .008)])  # faders
        for k in range(3):
            put(s * (1.05 + k * .06), 1.8, [ball((0, 0, .012), (.032, .032, .024), mat(('#6fdcff', '#dcff7a', '#ffc873')[k]), seg=12)])
    for k in range(-6, 7):  # seams and rivets
        if abs(k) > 1:
            for r in (1.09, 1.82):
                put(k * .23, r, [ball((0, 0, .004), .016, chrome, seg=8)])
    arc = lambda r, z, w, c: tube([(math.sin(a) * r, -math.cos(a) * r, z) for a in [k / 16 * 2.96 - 1.48 for k in range(17)]], w, c)
    o.append(arc(1.02, top(1.02) + .0, .05, mat('#7a3f2c', rough=.45)))
    cowl = [(math.sin(a) * 1.93, -math.cos(a) * 1.93, .3 + .1 * math.cos(a)) for a in [k / 12 * 2.9 - 1.45 for k in range(13)]]
    o.append(tube(cowl, [.07] + [.12] * 11 + [.07], mat('#7a3f2c', rough=.45)))
    pack('desk', o, 9500, 1, ao=.45)


def store(only=()):
    fresh()
    pack('hold', hold.hold(), 15000, 1, ao=.5)
    for n, t in (('base', 700), ('hips', 1300), ('top', 2400)):
        fresh()
        pack('hula_' + n, getattr(hold, 'hula_' + n)(), t, 1, ao=.35, reach=.06)
    for n, f in hold.KEEPS.items():
        fresh()
        pack('keep_' + n, f(), 420, 1, ao=.4)


def parts():
    for n in ('beam', 'pull', 'cell', 'guns', 'armour', 'jets', 'hush', 'dish'):
        fresh()
        pack('r_' + n, getattr(refits, n)(), 1500, 1.15, ao=.5)


def air_force():
    for n, tris in (('jet', 6200), ('scout', 5200), ('heli', 8600)):
        fresh()
        o, glass, seat = getattr(planes, n)()
        pack(n, o, tris, 1, ao=.5)
        OUT[n]['seat'] = [round(c, 3) for c in three(seat[:3])] + seat[3:]
        pack(n + '_glass', glass, 700, 1, ao=0)
    for n, tris in (('missile', 900), ('spinner', 700), ('rotor', 500), ('tail_rotor', 260), ('aviator', 1500), ('heli_crew', 2200)):
        fresh()
        pack(n, getattr(planes, n)(), tris, 1, ao=.45)


def army():
    for n, tris in (('tank', 4200), ('tank_gun', 2400), ('launcher', 3200), ('rack', 1900)):
        fresh()
        pack(n, getattr(planes, n)(), tris, 1, ao=.55, reach=.8)


def washington():
    for n, f in landmarks.ALL.items():
        fresh()
        flat, rnd, ghost, lists = f()
        pack(n, flat, 10 ** 6, ao=.4, shade=rnd + ghost, reach=1.6)
        pack(n + '_r', rnd, 10 ** 6, ao=.4, shade=flat, reach=1.2) if rnd else None
        OUT[n].update(lists)


def new_mexico(what=None):
    for n, f in (what or roswell.ALL).items():
        fresh()
        flat, rnd, ghost, lists = f()
        pack(n, flat, 10 ** 6, ao=.4, shade=rnd + ghost, reach=1.6)
        pack(n + '_r', rnd, 10 ** 6, ao=.4, shade=flat, reach=1.2) if rnd else None
        OUT[n].update(lists)


def rome():
    new_mexico(roma.ALL)


def albion(only=()):
    new_mexico({k: v for k, v in england.ALL.items() if not only or k in only})


def nile(only=()):
    new_mexico({k: v for k, v in egypt.ALL.items() if not only or k in only})


def yucatan(only=()):
    new_mexico({k: v for k, v in maya.ALL.items() if not only or k in only})


def animals(only=('sheep', 'goat', 'dog', 'camel', 'horse', 'donkey')):
    for n in only:
        fresh()
        pack(n, getattr(folk, n)(), 2600, 1.62, (0, .15, 0), ao=.5, people=True)


def people():
    budget = dict(body=4600, armL=900, armR=900, leg=620)
    for n, st in folk.FOLK.items():
        fresh()
        k = 1.66 * st.get('size', 1)
        joints = {}
        for part, (objs, piv) in folk.figure(n, game=True).items():
            pack(f'{n}_{part}', objs, budget[part], k, piv, ao=.55, people=True)
            joints[part] = [round(c * k, 3) for c in three(piv)]
        OUT[n + '_body']['joints'], OUT[n + '_body']['tone'] = joints, st['tone']
    fresh()
    pack('cow', folk.cow(), 3000, 1.62, (0, .15, 0), ao=.5, people=True)


if __name__ == '__main__':
    for f in (hull, crew, desk, store, parts, air_force, army, washington, new_mexico, rome, albion, nile, yucatan, animals, people):
        fresh()
        f()
    page = Path(sys.argv[1])
    s = page.read_text()
    line = '/*MODELS*/const MODELS = ' + json.dumps(OUT, separators=(',', ':')) + ';/*END*/'
    assert '/*MODELS*/' in s
    s = re.sub(r'/\*MODELS\*/.*?/\*END\*/', lambda _: line, s, flags=re.S)
    page.write_text(s)
    print(TRIS, sum(TRIS.values()), len(line) // 1024, 'KB')
