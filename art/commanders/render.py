import sys, time, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from kit import *
from people import PEOPLE

army, out = sys.argv[1:3]; mode = sys.argv[3] if len(sys.argv) > 3 else 'bare'
os.makedirs(out, exist_ok=True); T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; P = PEOPLE[army]; F = {**BASE, **P['face']}
def empty(name, parent=None): return link(name, None, parent)
def light(loc, target, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = color; o = link('l', l); o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(loc, target, lens):
    from mathutils import Vector
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; o = link('c', c); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.camera = o
def render(w, h, name, samples):
    S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'
    S.render.resolution_x, S.render.resolution_y = w, h; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
    S.render.filepath = os.path.abspath(f'{out}/{name}.png'); t = time.time(); bpy.ops.render.render(write_still=True)
    print('RENDER_SECONDS', name, round(time.time() - t, 1))
def world(c, s=1):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; S.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (*c, 1); w.node_tree.nodes['Background'].inputs[1].default_value = s

field = head_field(F); root = empty('head')
skin = material('skin', vcol=True, rough=.48, sss=.25, bump=(38, .006), spec=.4)
sculpt('head', field, (-1.05, -1.25, -2.3), (1.05, 1.25, 1.3), .0105 if mode != 'final' else .009, skin, root, lambda v: skin_color(F, v))
eyes(F, root, P.get('look', (0, 0)))
P['groom'](F, head_field(F, False), root)
print('SCULPT_SECONDS', round(time.time() - T0, 1))

if mode == 'bare':
    kids = list(root.children)
    for i, (x, yaw) in enumerate([(-2.5, 0), (0, .45), (2.6, 1.45)]):
        e = empty('v'); e.location = (x, 0, 0); e.rotation_euler = (0, 0, yaw)
        for k in kids: link('k', k.data, e)
    for k in kids: k.hide_render = True
    world((.05, .055, .065)); light((-4, -5, 4), (0, 0, 0), 3, 700, (1, .95, .88)); light((6, -4, 1), (0, 0, 0), 5, 160, (.8, .9, 1)); light((2, 5, 4), (0, 0, 0), 3, 900)
    camera((0, -14, -.1), (0, 0, -.25), 105); render(1380, 580, army, 40)
