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
import refits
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


def pack(name, objs, budget, scale=1, pivot=(0, 0, 0), ink=.02, inkmin=.1, ao=.5, tint=None, inks=None):
    """budget is a triangle count shared between the objects by surface detail."""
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
    tree = BVHTree.FromPolygons(allv, allf)
    layers = {'lit': ([], [], [], []), 'glow': ([], [], [], [])}
    for o in objs:
        c, g = info(o)
        me = o.data
        me.calc_loop_triangles()
        P_, N, C, I = layers['glow' if g else 'lit']
        base = len(P_)
        rgb = lin(c)[:3]
        for v in me.vertices:
            n, k = v.normal, 1
            if ao and not g:
                rays = [r if r.dot(n) > 0 else -r for r in RAYS]
                hits = sum(1 for r in rays if tree.ray_cast(v.co + n * .006, r, .45)[0] is not None)
                k = 1 - ao * hits / len(rays)
            P_.append(three((v.co - pivot) * scale))
            N.append(three(n))
            col = tint(v.co) if tint and g else rgb
            C.append([x * k for x in col])
        I += [base + i for t in me.loop_triangles for i in t.vertices]
        dim = sorted(o.dimensions) if o.dimensions.length else [0]
        size = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
        if ink and not g and c != INK and min(size) >= inkmin and (inks is None or o in inks or o.name.split('.')[0] in inks):
            base = len(P_)
            for v in me.vertices:
                P_.append(three((v.co - pivot) * scale + v.normal * ink))
                N.append(three(-v.normal))
                C.append(lin(INK)[:3])
            I += [base + i for t in me.loop_triangles for i in reversed(t.vertices)]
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
    OUT[name] = out


def fresh():
    reset()


def hull():
    s = alien.saucer()
    keep = s[:5] + s[5:8] + s[8:8 + 2 * alien.PORTS]  # shell, pen lines, portholes
    top, low, band, rim, tub = s[:5]
    ports = s[8:8 + 2 * alien.PORTS]

    def warm(p):
        t = math.cos(math.atan2(p.y, p.x) * alien.PORTS) * .5 + .5
        a, b = lin('#8d9490'), lin('#fff1c4')
        return [a[i] + (b[i] - a[i]) * min(1, t * 1.5) for i in range(3)]
    pack('hull', [top, low, rim, tub] + s[5:8], 9000, K, ink=.05, inkmin=.1, ao=.55, inks=[])
    pack('band', [band], 3000, K, ink=0, tint=warm)
    for i in range(3):
        pack(f'port{i}', [ports[j * 2] for j in range(i, alien.PORTS, 3)], 1000, K, ink=0)
    pack('portrim', [ports[j * 2 + 1] for j in range(alien.PORTS)], 2400, K, ink=0, ao=0)


def outline():  # silhouette pen line for the whole disc
    p = [(0, -1.0), (1.2, -.82), (2.5, -.34), (2.9, -.2), (3.02, 0), (2.9, .2), (2.55, .42), (1.94, .7), (1.94, .84), (1.8, .9), (1.68, .84)]
    o = lathe(p, mat(INK), sub=1, seg=64)
    for v in o.data.vertices:
        pass
    n = [v.normal.copy() for v in o.data.vertices]
    for v, q in zip(o.data.vertices, n):
        r = V((v.co.x, v.co.y, 0)).normalized()
        out = q if q.dot(V((v.co.x, v.co.y, v.co.z * 2))) > 0 else -q
        v.co += out * .045
    o.data.calc_loop_triangles()
    # make every face point inward
    for f in o.data.polygons:
        c = f.center
        if f.normal.dot(V((c.x, c.y, c.z * 3 - .6))) > 0:
            f.flip()
    pack('outline', [o], 4000, K, ink=0, ao=0)


def crew():
    h, e, grin = alien.pilot_head('grin')
    h2, e2, flat = alien.pilot_head('flat')
    piv, sc = (0, .04, 1.6), 1.38
    pack('head', h, 6500, sc, piv, .026, .3, .45)
    pack('eyes', e, 1500, sc, (0, .04, 1.885), 0, ao=0)
    pack('grin', grin, 1800, sc, piv, 0, ao=.3)
    pack('flat', flat, 300, sc, piv, 0, ao=0)
    fresh()
    pack('torso', alien.pilot_torso() + alien.pilot_legs(), 3000, sc, piv, .022, .1, .5)
    fresh()
    for s, n in ((-1, 'handL'), (1, 'handR')):
        pack(n, [alien.long_hand((0, 0, 0), (0, -1, -.1), (0, 0, 1), s, 1.6, .55)], 1000, 1, ink=.017, inkmin=.05, ao=.4)
    bone = tube([(0, 0, 0), (0, -.3, 0), (0, -.72, 0), (0, -1, 0)], [.062, .07, .056, .048], skin(SKIN))
    pack('bone', [bone], 260, 1, ink=.018, inkmin=.05, ao=0)
    fresh()
    pale, rib = mat('#b9b39c'), mat('#8a4a30')
    fr = [(-.35, .34, .95), (-.4, .42, 1.3), (-.34, .5, 1.72), (0, .53, 1.88), (.34, .5, 1.72), (.4, .42, 1.3), (.35, .34, .95)]
    o = [tube(fr, .052, pale)]
    for k in range(9):
        z = .98 + k * .1
        w = .345 if z < 1.6 else .345 - (z - 1.6) * .62
        yy = .32 + (z - .95) * .18
        o.append(tube([(-w, yy, z), (0, yy + .04, z), (w, yy, z)], .054, rib))
    pack('seat', o, 2600, sc, piv, .024, .08, .5, inks=[o[0]])


def desk():
    """Instrument desk; matches topAt() in the game, where the live buttons sit."""
    o = []
    for i in range(-3, 4):
        a = i * .36
        p, r = V((math.sin(a) * 1.5, -math.cos(a) * 1.5 + .02, .22)), Euler((.38, 0, a))
        o += [box(p, (.6, .62, .5), mat('#3d4a4f'), r, .05), box(p + r.to_matrix() @ V((0, 0, .255)), (.5, .52, .05), mat('#6d7c80' if i % 2 else '#5b6a6f'), r, .02)]
        for x in (-.21, .21):
            for y in (-.22, .22):
                o.append(ball(p + r.to_matrix() @ V((x, y, .285)), .017, mat(INK), seg=8))
    cowl = [(math.sin(a) * 1.92, -math.cos(a) * 1.92, .3 + .1 * math.cos(a)) for a in [k / 12 * 2.7 - 1.35 for k in range(13)]]
    o.append(tube(cowl, [.07] + [.13] * 11 + [.07], mat('#a39d88')))
    pack('desk', o, 5200, 1, ink=.024, inkmin=.3, ao=.5)


def parts():
    for n in ('beam', 'pull', 'cell', 'guns', 'armour', 'jets', 'hush', 'dish'):
        fresh()
        pack('r_' + n, getattr(refits, n)(), 1500, 1.15, ink=.024, inkmin=.08, ao=.5)


if __name__ == '__main__':
    for f in (hull, outline, crew, desk, parts):
        fresh()
        f()
    page = Path(sys.argv[1])
    s = page.read_text()
    line = '/*MODELS*/const MODELS = ' + json.dumps(OUT, separators=(',', ':')) + ';/*END*/'
    assert '/*MODELS*/' in s
    s = re.sub(r'/\*MODELS\*/.*?/\*END\*/', lambda _: line, s, flags=re.S)
    page.write_text(s)
    print(TRIS, sum(TRIS.values()), len(line) // 1024, 'KB')
