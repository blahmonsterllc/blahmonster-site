"""Portraits for the menus: python faces.py path/to/index.html"""
import base64
import json
import re
import sys
import tempfile
from pathlib import Path
from kit import *
import alien
import folk


def light(loc, tgt, size, e, c):
    d = bpy.data.lights.new('a', 'AREA')
    d.size, d.energy, d.color = size, e, lin(c)[:3]
    o = bpy.data.objects.new('a', d)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()


def shoot(path, z, width, px=220):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    b = w.node_tree.nodes['Background'].inputs
    b[0].default_value, b[1].default_value = lin('#6f8fae'), .6
    sc.world = w
    light((-2.6, -4, 4.2), (0, 0, z), 2, 330, '#ffe6c6')
    light((3.6, -3, 2.4), (0, 0, z), 3, 90, '#9fc4ff')
    light((1.8, 3.4, 3.8), (0, 0, z), 2, 420, '#b8ffb0')
    c = bpy.data.cameras.new('c')
    c.type, c.ortho_scale = 'ORTHO', width
    o = bpy.data.objects.new('c', c)
    sc.collection.objects.link(o)
    o.location = (-.9, -6, z + .55)
    o.rotation_euler = (V((0, 0, z)) - V(o.location)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = o
    r = sc.render
    r.engine, r.film_transparent, r.resolution_x, r.resolution_y = 'CYCLES', True, px, px
    sc.cycles.samples, sc.cycles.use_denoising = 28, True
    sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', -.1
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.quality = 'WEBP', 'RGBA', 84
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for n in list(folk.FOLK) + ['alien']:
            reset()
            if n == 'alien':
                alien.pilot('grin')
                shoot(Path(tmp) / f'{n}.webp', 1.83, 1.35)
            else:
                folk.SKIN = folk.FOLK[n]['tone']
                folk.figure(n)
                shoot(Path(tmp) / f'{n}.webp', 1.98, 1.5)
            out[n] = base64.b64encode((Path(tmp) / f'{n}.webp').read_bytes()).decode()
    page = Path(sys.argv[1])
    s = page.read_text()
    assert '/*FACES*/' in s
    s = re.sub(r'/\*FACES\*/.*?/\*END FACES\*/', lambda _: '/*FACES*/const FACES = ' + json.dumps(out, separators=(',', ':')) + ';/*END FACES*/', s, flags=re.S)
    page.write_text(s)
    print({k: len(v) // 1024 for k, v in out.items()}, 'KB')
