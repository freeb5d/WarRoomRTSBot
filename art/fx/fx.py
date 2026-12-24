"""Fire, smoke and dust, simulated and rendered from the game's camera: one sheet of frames per effect.
python fx.py <out> <name>. The sheet holds colour (already multiplied by its cover) on top and cover below, so it needs no alpha channel."""
import bpy, os, sys, math, time, numpy as np
from PIL import Image
out, name = sys.argv[-2:]; os.makedirs(out, exist_ok=True); T0 = time.time()
# size: width of the domain; rows x cols frames of px; every: simulation steps between pictures; first: first picture
FX = dict(
  blast=dict(size=10, tall=1, res=128, grid=8, px=192, span=4.2, dark=(.085, .074, .066), dust=(.36, .28, .20), dens=11, view=.92),
  burst=dict(size=9, tall=1, res=120, grid=7, px=160, span=2.6, dark=(.17, .13, .09), dust=(.40, .32, .23), dens=10, view=.8),
  collapse=dict(size=14, tall=.55, res=150, grid=8, px=192, span=6.5, dark=(.30, .27, .23), dust=(.52, .46, .38), dens=6, view=1),
  mushroom=dict(size=12, tall=1.25, res=120, grid=8, px=192, span=7, dark=(.15, .12, .10), dust=(.42, .34, .25), dens=8, view=1.2),
  fire=dict(size=5.5, tall=1.25, res=112, grid=6, px=176, span=2.4, dark=(.06, .055, .05), dust=(.3, .25, .2), dens=5, view=1.1, loop=True),
  puff=dict(size=6, tall=1.3, res=88, grid=6, px=128, first=4, every=1.8, heat=0, dark=(.62, .62, .62), dens=7, view=1.0))[name]
QUICK = os.path.exists('art/fx/QUICK'); own = 'span' in FX  # own = thrown lobes of smoke (lobes.py); the others are fluid simulations
if QUICK: FX['grid'] = 4
FX.setdefault('first', 0); FX.setdefault('every', 0); FX.setdefault('heat', 1)
N = FX['grid'] ** 2; loop = FX.get('loop'); last = math.ceil(FX['first'] + (N * (2 if loop and not own else 1)) * FX['every']) + 1
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, last; sc.render.fps = 25
S = FX['size']; H = S * FX['tall']
if not own:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, H / 2)); dom = bpy.context.object; dom.scale = (S, S, H); bpy.ops.object.transform_apply(location=False)
    m = dom.modifiers.new('f', 'FLUID'); m.fluid_type = 'DOMAIN'; d = m.domain_settings
    def put(o, k, v):
        try: setattr(o, k, v)
        except Exception as e: print('SKIP', k, e, flush=True)
    for k, v in dict(domain_type='GAS', resolution_max=FX['res'], use_adaptive_domain=False, use_noise=True, noise_scale=2, noise_strength=1.6, noise_pos_scale=2.2, vorticity=.35, alpha=.6, beta=1.4, burning_rate=.55, flame_smoke=2.2, flame_vorticity=.6, flame_max_temp=3.2, flame_ignition=1.4, use_dissolve_smoke=True, use_dissolve_smoke_log=True, dissolve_speed=55, time_scale=1.0, cfl_condition=4, use_adaptive_timesteps=True, timesteps_max=4, timesteps_min=1, use_collision_border_bottom=True, use_collision_border_front=False, use_collision_border_back=False, use_collision_border_left=False, use_collision_border_right=False, use_collision_border_top=False, cache_directory=os.path.abspath('cache'), cache_type='ALL', cache_frame_start=1, cache_frame_end=last, cache_data_format='OPENVDB', openvdb_cache_compress_type='BLOSC').items(): put(d, k, v)
    rnd = np.random.default_rng(7)
    def flow(kind, r, at, v=(0, 0, 0), frames=(1, 4), normal=0, temp=1, fuel=1, dens=1, flat=1, tex=.6):
        """one source; v is thrown speed in metres a frame, normal the speed out of its surface"""
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=at); o = bpy.context.object; o.scale.z = flat; o.hide_render = True
        for q in o.data.vertices: q.co *= 1 + tex * .5 * (rnd.random() - .5)
        f = o.modifiers.new('f', 'FLUID'); f.fluid_type = 'FLOW'; s = f.flow_settings
        for k, x in dict(flow_type=kind, flow_behavior='INFLOW', density=dens, fuel_amount=fuel, temperature=temp, surface_distance=1.2, volume_density=1, use_initial_velocity=True, velocity_normal=normal, velocity_coord=v, subframes=2).items(): put(s, k, x)
        for fr, on in ((0, False), (frames[0], True), (frames[1], False)):
            s.use_inflow = on; s.keyframe_insert('use_inflow', frame=fr)
        if o.animation_data:
            try: [setattr(p, 'interpolation', 'CONSTANT') for c in o.animation_data.action.fcurves for p in c.keyframe_points]
            except Exception as e: print('SKIP', e)
        return o
    ring = lambda n, r, z, j=.25: [(math.cos(a) * r * (1 + rnd.normal(0, j)), math.sin(a) * r * (1 + rnd.normal(0, j)), z) for a in np.arange(n) * 2 * math.pi / n + rnd.random()]
    if name == 'blast':
        flow('BOTH', .75, (0, 0, .7), normal=2.4, fuel=2.2, temp=2, dens=1, frames=(1, 4))
        for p in ring(7, .8, .6): flow('BOTH', .28 + rnd.random() * .22, p, (p[0] * 3.2, p[1] * 3.2, 2.2 + rnd.random() * 3), (1, 4 + rnd.integers(3)), fuel=1.8, temp=2)
        flow('SMOKE', 1.3, (0, 0, .15), normal=1.5, temp=0, dens=.6, flat=.2, frames=(2, 5))
    if name == 'burst':
        d.alpha, d.beta = .0, .15; d.gravity = (0, 0, -9.8)
        for p in ring(9, .35, .25, .4): flow('SMOKE', .2 + rnd.random() * .14, p, (p[0] * 5, p[1] * 5, 5 + rnd.random() * 5), (1, 3 + rnd.integers(3)), temp=-.6, dens=1.6)
        flow('SMOKE', .5, (0, 0, .4), (0, 0, 7), (1, 4), temp=-.3, dens=1.5); flow('SMOKE', 1.0, (0, 0, .15), normal=2.2, temp=-.2, dens=1, flat=.25, frames=(1, 4))
    if name == 'collapse':
        d.beta = .5
        for r, z, n in ((1.4, 1.6, 6), (2.5, .5, 13), (.7, 3, 4)):
            for p in ring(n, r, z, .15): flow('SMOKE', .5 + rnd.random() * .35, p, (p[0] * 1.5, p[1] * 1.5, .2 + rnd.random() * .8), (1 + rnd.integers(6), 12 + rnd.integers(14)), temp=.12, dens=1.1)
    if name == 'mushroom':
        d.beta = 2.1; d.vorticity = .2; flow('BOTH', 1.5, (0, 0, 1.5), normal=1.6, fuel=2.6, temp=3.2, dens=1.4, frames=(1, 9))
        for p in ring(12, 2.1, .3): flow('SMOKE', .5, p, (p[0] * 1.2, p[1] * 1.2, .3), (2, 16), temp=.1, dens=1)
        flow('SMOKE', .8, (0, 0, .6), (0, 0, 2.5), (6, 60), temp=2.2, dens=1)
    if name == 'fire':
        d.dissolve_speed = 70; d.burning_rate = .7
        flow('BOTH', .62, (0, 0, .25), (0, 0, .8), (1, 999), fuel=1.5, temp=1.7, dens=.5, flat=.35)
        for p in ring(4, .6, .2): flow('BOTH', .3, p, (0, 0, .7), (1, 999), fuel=1.3, temp=1.6, dens=.5, flat=.5)
    if name == 'puff':
        d.dissolve_speed = 48; d.beta = .7; flow('SMOKE', .75, (0, 0, 1.6), (.3, 0, .9), (1, 5), normal=.9, temp=.6, dens=1.1)
        for p in ring(5, .55, 1.5): flow('SMOKE', .35, p, (p[0] * 1.4, p[1] * 1.4, .8), (1, 5), temp=.7, dens=1.1)
    bpy.context.view_layer.objects.active = dom; [o.select_set(o == dom) for o in bpy.data.objects]
    print('GAME bake to', last, bpy.ops.fluid.bake_all(), round(time.time() - T0), flush=True); print('GAME cache', sum(len(f) for _, _, f in os.walk('cache')), flush=True)
else:
    sys.path.insert(0, 'art/fx'); import lobes, openvdb
    dom = bpy.data.objects.new('v', bpy.data.volumes.new('v')); sc.collection.objects.link(dom); dom.location = (-S / 2, -S / 2, 0); h = S / FX['res']; os.makedirs('vdb', exist_ok=True)
    def show(i):
        t = FX['span'] * (i / N if name == 'fire' else ((i + .6) / N) ** 1.6); G = lobes.field(name, t, S, H, FX['res']); grids = []  # early pictures lie closer together
        for k, x in G.items(): g = openvdb.FloatGrid(); g.copyFromArray(x, tolerance=1e-4); g.transform = openvdb.createLinearTransform(voxelSize=h); g.name = k; g.gridClass = openvdb.GridClass.FOG_VOLUME; grids.append(g)
        f = os.path.abspath(f'vdb/{i}.vdb'); openvdb.write(f, grids=grids); dom.data.filepath = f; dom.data.grids.load()
# ---------- smoke that takes light, fire that gives it ----------
mat = bpy.data.materials.new('v'); mat.use_nodes = True; t = mat.node_tree; t.nodes.clear(); L = t.links.new; nd = t.nodes.new
o = nd('ShaderNodeOutputMaterial'); pv = nd('ShaderNodeVolumePrincipled'); L(pv.outputs[0], o.inputs['Volume']); pv.inputs['Density Attribute'].default_value = ''; pv.inputs['Color'].default_value = (*FX['dark'], 1); pv.inputs['Anisotropy'].default_value = .25
def attr(n): a = nd('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Fac']
def math_(op, a, b):
    q = nd('ShaderNodeMath'); q.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: L(v, q.inputs[i])
    return q.outputs[0]
den = math_('MULTIPLY', attr('density'), FX['dens'])
if own: q = nd('ShaderNodeValToRGB'); L(attr('dust'), q.inputs[0]); q.color_ramp.elements[0].color = (*FX['dark'], 1); q.color_ramp.elements[1].color = (*FX['dust'], 1); L(q.outputs[0], pv.inputs['Color'])
if FX['heat']:
    fl = attr('flame'); den = math_('ADD', den, math_('MULTIPLY', fl, 3.0)); ramp = nd('ShaderNodeValToRGB'); L(fl, ramp.inputs[0]); e = ramp.color_ramp.elements
    e[0].position, e[0].color = .03, (0, 0, 0, 1); e[1].position, e[1].color = 1, (1, .72, .32, 1)
    for p, c in ((.18, (.55, .055, .006, 1)), (.42, (1, .20, .022, 1)), (.7, (1, .44, .09, 1))): e.new(p).color = c
    L(ramp.outputs[0], pv.inputs['Emission Color']); L(math_('MULTIPLY', math_('POWER', fl, 1.3), 34 if name != 'fire' else 5.5), pv.inputs['Emission Strength'])
L(den, pv.inputs['Density']); dom.data.materials.clear(); dom.data.materials.append(mat)
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = 24 if QUICK else 40; c.use_denoising = True; c.volume_bounces = 3; c.max_bounces = 6; c.volume_step_rate = 1.5; c.volume_max_steps = 256; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .76, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 5.5; sun.data.color = (1, .87, .68); sun.data.angle = .03
from mathutils import Vector
sun.rotation_euler = Vector((60, 40, -110)).to_track_quat('-Z', 'Y').to_euler()  # the game's sun: from the left, a little behind the camera
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; W = S * FX['view']; cam.data.ortho_scale = W; cam.data.clip_end = 500
p = math.radians(38); up = Vector((0, math.sin(p), math.cos(p))); eye = Vector((0, -math.cos(p), math.sin(p))) * 60; cam.location = eye + up * W * .32; cam.rotation_euler = (-eye).to_track_quat('-Z', 'Y').to_euler()  # the blast stands 18% above the lower edge
r = sc.render; r.resolution_x = r.resolution_y = FX['px']; r.film_transparent = True; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '32'; r.use_persistent_data = False
P = []
for i in range(N):
    show(i) if own else sc.frame_set(int(round(FX['first'] + i * FX['every']))); r.filepath = os.path.abspath(f'f{i}.exr'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); q = np.array(im.pixels[:], np.float32).reshape(FX['px'], FX['px'], 4)[::-1]; bpy.data.images.remove(im); os.remove(r.filepath); P.append(q)
    if i % 8 == 0: print('GAME', i, round(time.time() - T0), 'cover', round(float(q[..., 3].mean()), 3), 'light', round(float(q[..., :3].max()), 2), flush=True)
P = np.stack(P); np.savez_compressed(f'{out}/{name}.npz', p=P.astype(np.float16))
if loop and not own: k = (np.arange(N) / N)[:, None, None, None]; P = P[:N] * k + P[N:] * (1 - k)  # the end runs into the beginning
a = np.clip(P[..., 3:], 0, 1); c = np.maximum(P[..., :3], 0) / np.maximum(a, .02)
if not loop: a = a * np.clip((N - 1 - np.arange(N)) / (N * .22), 0, 1)[:, None, None, None]
e = np.clip(np.minimum(np.arange(FX['px']), np.arange(FX['px'])[::-1]) / 9, 0, 1); a = a * (e[:, None] * e[None])[None, ..., None]  # nothing is cut off at the border
c = c * 1.15; c = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1); c = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
g = FX['grid']; sheet = lambda x: x.reshape(g, g, FX['px'], FX['px'], 3).transpose(0, 2, 1, 3, 4).reshape(g * FX['px'], -1, 3); col, cov = sheet(c * a), sheet(np.repeat(a, 3, 3))
Image.fromarray(np.uint8(np.concatenate([col, cov]) * 255 + .5)).save(f'{out}/{name}.webp', quality=86, method=6)
ground = np.array([.62, .55, .42]); Image.fromarray(np.uint8(np.clip(col + ground * (1 - cov), 0, 1) * 255)).save(f'{out}/{name}-look.jpg', quality=90); print('GAME done', name, os.path.getsize(f'{out}/{name}.webp') // 1024, 'KB', round(time.time() - T0), flush=True)
sys.stdout.flush(); os._exit(0)
