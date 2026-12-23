"""Straight-down lobby picture of a baked map, Cycles CPU.  python render.py <folder> <out.webp>"""
import json, math, os, sys
import bpy, numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image

src, out = sys.argv[1:3]
m = json.load(open(f'{src}/map.json'))
size, snowy = m['size'], m['snowy']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mesh(name, weld=False):
    a = np.fromfile(f'{src}/{name}.f32', np.float32).reshape(-1, 6)
    if not len(a): return None
    pos = np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)  # x east, y north, z up
    idx = np.arange(len(a))
    if weld:
        _, first, idx = np.unique(np.round(pos, 3), axis=0, return_index=True, return_inverse=True)
        pos, idx = pos[first], idx.reshape(-1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(pos.tolist(), [], idx.reshape(-1, 3).tolist())
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    c.data.foreach_set('color', np.concatenate([a[:, 3:], np.ones((len(a), 1), np.float32)], 1).ravel())
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    if weld:
        me.shade_smooth()
        s = ob.modifiers.new('soft', 'SUBSURF'); s.levels = s.render_levels = 2; s.boundary_smooth = 'PRESERVE_CORNERS'
    return ob

def material(ob, rough, grain, bump, scale, spec=.2):
    if not ob: return
    mat = bpy.data.materials.new(ob.name); mat.use_nodes = True; n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    col = n.new('ShaderNodeVertexColor'); col.layer_name = 'Col'
    geo = n.new('ShaderNodeNewGeometry')
    tex = n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = scale; tex.inputs['Detail'].default_value = 9; tex.inputs['Roughness'].default_value = .65
    l.new(geo.outputs['Position'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = .3; ramp.inputs['From Max'].default_value = .7; ramp.inputs['To Min'].default_value = 1 - grain; ramp.inputs['To Max'].default_value = 1 + grain
    l.new(tex.outputs['Fac'], ramp.inputs['Value'])
    mul = n.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    l.new(col.outputs['Color'], mul.inputs[0]); l.new(ramp.outputs['Result'], mul.inputs['Scale']); l.new(mul.outputs['Vector'], b.inputs['Base Color'])
    if bump:
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 1
        l.new(tex.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    ob.data.materials.append(mat)

material(mesh('terrain', True), .95, .16, .55, .35)
material(mesh('props'), .8, .06, 0, .6)
material(mesh('water'), .12, .05, .12, .5, .6)

sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.6 if not snowy else 3.6; sun.angle = math.radians(1.6); sun.color = (1, .8, .56) if not snowy else (1, .86, .7)
so = bpy.data.objects.new('sun', sun); so.rotation_euler = Vector((-1, 1, .95)).to_track_quat('Z', 'Y').to_euler(); scene.collection.objects.link(so)  # from the north-west
w = bpy.data.worlds.new('sky'); scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .66, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55

cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = size; cam.clip_end = 1000
co = bpy.data.objects.new('cam', cam); co.location = (0, 0, 300); scene.collection.objects.link(co); scene.camera = co
r = scene.render; r.resolution_x = r.resolution_y = 2048; r.engine = 'CYCLES'; r.image_settings.file_format = 'PNG'; r.filepath = os.path.abspath(f'{src}/render.png')
c = scene.cycles; c.device = 'CPU'; c.samples = 96; c.use_denoising = True; c.max_bounces = 5; c.use_adaptive_sampling = True
scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'; scene.view_settings.exposure = .35 if not snowy else 0

# framing: the lobby puts start markers at x/size+.5, z/size+.5
bpy.context.view_layer.update()
for x, z in m['starts']:
    v = world_to_camera_view(scene, co, Vector((x, -z, 0)))
    assert abs(v.x - (x / size + .5)) < 1e-3 and abs(1 - v.y - (z / size + .5)) < 1e-3, (x, z, v)
print('framing ok')
bpy.ops.render.render(write_still=True)
im = Image.open(r.filepath).convert('RGB').resize((1024, 1024), Image.LANCZOS)
for q in range(92, 30, -4):
    im.save(out, quality=q, method=6)
    if os.path.getsize(out) <= 250_000: break
print(out, 'quality', q, os.path.getsize(out))
