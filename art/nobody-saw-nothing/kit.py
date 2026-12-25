"""Sculpting helpers for the Nobody Saw Nothing cast (Blender 5, run with the bpy module).

Characters face -Y, Z is up, and one unit is roughly a metre.
"""
import math
import bpy
from mathutils import Euler, Matrix, Vector

V = Vector
MATS = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def lin(h):
    h = h.lstrip('#')
    return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


def mat(color, rough=.55, sss=0, metal=0, coat=0, glow=0, bump=0, alpha=1, glass=False):
    key = (color, rough, sss, metal, coat, glow, bump, alpha, glass)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(color)
    m.use_nodes = True
    m.diffuse_color = lin(color)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.12, .05, .03)
        b.inputs['Subsurface Scale'].default_value = .5
    if glow:
        b.inputs['Emission Color'].default_value = lin(color)
        b.inputs['Emission Strength'].default_value = glow
    if glass:
        b.inputs['Alpha'].default_value = alpha
        b.inputs['Coat Weight'].default_value = 1
    if bump:  # fine cloth weave
        t = m.node_tree
        n, k = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeBump')
        n.inputs['Scale'].default_value = 90
        n.inputs['Detail'].default_value = 3
        k.inputs['Strength'].default_value = bump
        k.inputs['Distance'].default_value = .01
        t.links.new(n.outputs[0], k.inputs['Height'])
        t.links.new(k.outputs[0], b.inputs['Normal'])
    MATS[key] = m
    return m


def cloth(c):
    return mat(c, rough=.85, bump=.25)


def skin(c):
    return mat(c, rough=.48, sss=.25)


# ---- basic pieces; every helper returns a mesh object ----
def _new(me, name, m):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if m:
        me.materials.clear()
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return o


def ball(loc, scale, m=None, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    o = bpy.context.object
    s = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    o.data.transform(Matrix.LocRotScale(V(loc), Euler(rot), V(s)))
    if m:
        o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def apply(o):
    """Bake modifiers and transforms into the mesh."""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.transform(o.matrix_world)
    mats = [s.material for s in o.material_slots]
    n = _new(me, o.name, mats[0] if mats else None)
    bpy.data.objects.remove(o, do_unlink=True)
    return n


def tube(pts, r, m=None, close=False, caps=True):
    """Smooth tapering tube through points; r is one radius or one per point."""
    rs = [r] * len(pts) if isinstance(r, (int, float)) else r
    cu = bpy.data.curves.new('tube', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 1
    cu.bevel_resolution = 7
    cu.resolution_u = 14
    s = cu.splines.new('BEZIER')
    s.bezier_points.add(len(pts) - 1)
    for b, p, q in zip(s.bezier_points, pts, rs):
        b.co, b.radius, b.handle_left_type, b.handle_right_type = p, q, 'AUTO', 'AUTO'
    s.use_cyclic_u = close
    cu.use_fill_caps = True
    o = bpy.data.objects.new('tube', cu)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    o = apply(o)
    if m:
        o.data.materials.append(m)
    if caps and not close:
        o = join([o, ball(pts[0], rs[0], m, seg=20), ball(pts[-1], rs[-1], m, seg=20)])
    return o


def join(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return bpy.context.object


def blob(parts, m, voxel=.02, smooth=8, name='blob'):
    """Melt overlapping pieces into one sculpted skin."""
    o = join(parts)
    r = o.modifiers.new('r', 'REMESH')
    r.mode, r.voxel_size = 'VOXEL', voxel
    if smooth:
        s = o.modifiers.new('s', 'SMOOTH')
        s.factor, s.iterations = .6, smooth
    o = apply(o)
    o.data.materials.clear()
    o.data.materials.append(m)
    o.name = name
    return o


def box(loc, size, m=None, rot=(0, 0, 0), bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*size, 1)))
    if m:
        o.data.materials.append(m)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = min(bevel, min(size) * .49), 5
    o.matrix_world = Matrix.LocRotScale(V(loc), Euler(rot), None)
    bpy.context.view_layer.update()
    return apply(o)


def lathe(profile, m=None, loc=(0, 0, 0), rot=(0, 0, 0), warp=None, sub=2, seg=48):
    """Spin an (r, z) profile. warp(v) may bend vertices, e.g. to curl a hat brim."""
    vs, fs, n = [], [], len(profile)
    for i in range(seg):
        a = i / seg * math.tau
        vs += [(math.cos(a) * r, math.sin(a) * r, z) for r, z in profile]
    for i in range(seg):
        for j in range(n - 1):
            a, b = i * n + j, (i + 1) % seg * n + j
            fs.append((a, b, b + 1, a + 1))
    # faces must point outward or the game will not draw them: go by which way round the profile runs
    if sum(profile[j - 1][0] * profile[j][1] - profile[j][0] * profile[j - 1][1] for j in range(n)) < 0:
        fs = [f[::-1] for f in fs]
    me = bpy.data.meshes.new('lathe')
    me.from_pydata(vs, [], fs)
    o = _new(me, 'lathe', m)
    w = o.modifiers.new('w', 'WELD')
    w.merge_threshold = .0005
    if sub:
        s = o.modifiers.new('s', 'SUBSURF')
        s.levels = s.render_levels = sub
    o = apply(o)
    if warp:
        for v in o.data.vertices:
            v.co = warp(v.co)
    o.data.transform(Matrix.LocRotScale(V(loc), Euler(rot), None))
    return o


def shell(src, grow, m, cutters, thick=0):
    """Clothing: a puffed-up copy of a body kept only inside the cutter shapes."""
    me = src.data.copy()
    o = _new(me, 'shell', m)
    d = o.modifiers.new('d', 'DISPLACE')
    d.strength, d.mid_level = grow, 0
    for c in cutters:
        b = o.modifiers.new('b', 'BOOLEAN')
        b.object, b.operation, b.solver = c, 'INTERSECT', 'EXACT'
    o = apply(o)
    o.data.materials.clear()
    o.data.materials.append(m)
    for c in cutters:
        bpy.data.objects.remove(c, do_unlink=True)
    return o


def front(o, x, z, y=-3):
    """Depth of the surface seen from the front at (x, z)."""
    ok, p, n, _ = o.ray_cast(V((x, y, z)), V((0, 1, 0)))
    return p.y if ok else 0


def on(o, pts, lift=0):
    return [(x, front(o, x, z) - lift, z) for x, z in pts]


def group(name, objs, loc=(0, 0, 0), turn=0, scale=1):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location, e.rotation_euler, e.scale = loc, (0, 0, turn), (scale,) * 3
    return e
