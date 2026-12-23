import sys, time, os
import bpy
army, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
s = bpy.context.scene
bpy.data.objects.remove(bpy.data.objects['Cube'])
bpy.ops.mesh.primitive_uv_sphere_add()
s.render.engine = 'CYCLES'; s.cycles.samples = 32; s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 640, 800
s.render.filepath = os.path.abspath(f'{out}/{army}.png')
t = time.time(); bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS', round(time.time() - t, 1))
