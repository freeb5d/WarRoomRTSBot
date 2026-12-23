"""Portraits of six fictional generals on the free MakeHuman base (assets CC0), dressed and lit here.
usage: human.py <army> <out> [samples]    expects MPFB installed, its data in place and flags/<cc>.png"""
import sys, os, math, time, traceback
def leave(*e): e and traceback.print_exception(*e); sys.stdout.flush(); sys.stderr.flush(); os._exit(bool(e))  # bpy hangs on a normal exit with MPFB
sys.excepthook = leave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Vector, Matrix
from kit import *
import gear, backdrop
army, out = sys.argv[1:3]; samples = int(sys.argv[3]) if len(sys.argv) > 3 else 96
os.makedirs(out, exist_ok=True); T0 = time.time()
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene

both = lambda n, v: [(f'l-{n}', v), (f'r-{n}', v)]
P = {
 'iran': dict(race=(.12, .80, .08), g=1, age=.66, w=.52, skin='middleage_caucasian_male', tint=(.80, .66, .54), eyes='brown', brow='eyebrow009', hair='short04', hcol='#17120f', grey=.12,
   t=[('nose-hump-incr', .45), ('nose-scale-vert-incr', .25), ('nose-point-down', .2), ('head-oval', .4), ('chin-width-incr', .15)] + both('cheek-bones-incr', .3), beard=('#1d1714', .15, 1.0), yaw=-22, cc='ir',
   suit='male_casualsuit01', cloth='#6d6a48'),
 'usa': dict(race=(.02, .16, .82), g=0, age=.56, w=.48, skin='middleage_african_female', tint=(1, .95, .9), eyes='brown', brow='eyebrow006', hair='ponytail01', hcol='#1a1310', grey=.05,
   t=[('head-oval', .4), ('mouth-angles-up', .15)] + both('cheek-bones-incr', .4), yaw=20, cc='us', suit='male_elegantsuit01', cloth='#2c4668', shirt='#dfe4ea'),
 'china': dict(race=(1, 0, 0), g=1, age=.66, w=.58, skin='middleage_asian_male', tint=(.96, .88, .80), eyes='brown', brow='eyebrow012', hair='short04', hcol='#12100f', grey=.08,
   t=[('head-square', .25), ('chin-width-incr', .2)], yaw=-16, cc='cn', suit='male_elegantsuit01', cloth='#4c5a3c', shirt='#c9c8a4', cap='#46543a'),
 'russia': dict(race=(.06, .94, 0), g=1, age=.78, w=.62, skin='old_caucasian_male', tint=(1, .93, .88), eyes='grey', brow='eyebrow012', hair='short04', hcol='#b9b5ae', grey=.5,
   t=[('head-rectangular', .4), ('chin-width-incr', .4), ('nose-width2-incr', .3), ('mouth-upperlip-height-decr', .3)], yaw=22, cc='ru', suit='male_elegantsuit01', cloth='#33453b', shirt='#cfd3bd', cap='#2f4037'),
 'israel': dict(race=(.04, .88, .08), g=0, age=.55, w=.48, skin='middleage_caucasian_female', tint=(.88, .77, .66), eyes='brownlight', brow='eyebrow010', hair='long01', hcol='#3a2418', grey=0,
   t=[('head-oval', .4), ('nose-scale-vert-incr', .2)] + both('cheek-bones-incr', .3), yaw=-20, cc='il', suit='male_casualsuit01', cloth='#7a7a50'),
 'ukraine': dict(race=(.04, .96, 0), g=0, age=.44, w=.45, skin='young_caucasian_female', tint=(1, .96, .93), eyes='blue', brow='eyebrow010', hair='braid01', hcol='#b98a4e', grey=0,
   t=[('head-oval', .4), ('nose-point-up', .15)] + both('cheek-bones-incr', .4), yaw=18, cc='ua', suit='male_casualsuit05', cloth='#66704a', camo=1),
}[army]

info = HS._create_default_human_info_dict(); a, c, f = P['race']
info['phenotype'].update(gender=P['g'], age=P['age'], muscle=.6, weight=P['w'], height=.55, proportions=.65, cupsize=.35, race=dict(asian=a, caucasian=c, african=f))
info.update(rig='game_engine', eyes='high-poly/high-poly.mhclo', eyebrows=f"{P['brow']}/{P['brow']}.mhclo", eyelashes='eyelashes01/eyelashes01.mhclo', hair=f"{P['hair']}/{P['hair']}.mhclo",
            clothes=[f"{P['suit']}/{P['suit']}.mhclo"], targets=[dict(target=n, value=v) for n, v in P['t']], skin_mhmat=f"{P['skin']}/{P['skin']}.mhmat", skin_material_type='MAKESKIN')
s = HS.get_default_deserialization_settings(); s.update(subdiv_levels=1, load_clothes=True); print('SETTINGS', s)
body = HS.deserialize_from_dict(info, s)
parts = {o.name: o for o in bpy.data.objects}; print('OBJECTS', [(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else 0, [m.name for m in o.data.materials] if o.type == 'MESH' else []) for o in parts.values()])
find = lambda *k: next((o for n, o in parts.items() if o.type == 'MESH' and any(q in n.lower() for q in k)), None)
rig = next(o for o in parts.values() if o.type == 'ARMATURE'); print('BONES', [b.name for b in rig.data.bones][:60])
eyes_o, hair_o, suit_o = find('high-poly', 'high_poly'), find(P['hair'].lower()), find(P['suit'].lower())

# ---- pose: arms down, head turned
up = lambda: bpy.context.view_layer.update()
def turn(bone, axis, deg):
    b = rig.pose.bones[bone]; up(); m = b.matrix.copy(); r = Matrix.Rotation(math.radians(deg), 4, axis); t = m.to_translation()
    b.matrix = Matrix.Translation(t) @ r @ Matrix.Translation(-t) @ m; up()
turn('upperarm_l', 'Y', 38); turn('upperarm_r', 'Y', -38)
turn('spine_03', 'Z', P['yaw'] * .45); turn('neck_01', 'Z', P['yaw'] * .25); turn('head', 'Z', P['yaw'] * .30)

# ---- bring the head into kit units: 1 = 10 cm, origin between the eyes
def bounds(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(e.matrix_world); return v @ M[:3, :3].T + M[:3, 3]
def scale_materials(k):
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Scale'].default_value *= k
E = bounds(eyes_o); mid = (E.min(0) + E.max(0)) / 2; hub = bpy.data.objects.new('hub', None); S.collection.objects.link(hub)
for o in parts.values():
    if o.parent is None: o.parent = hub
unit = 10.0 if np.ptp(E, 0)[0] < .5 else 1.0  # MPFB works in metres (scale .1)
hub.scale = (unit,) * 3; hub.location = tuple(-mid * unit); up()
BB = bounds(body); print('EYES', mid, 'SPAN', np.ptp(E, 0), 'BODY', BB.min(0), BB.max(0))

# ---- materials
def principled(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def recolour(o, fn):
    for m in o.data.materials:
        b = principled(m); i = b.inputs['Base Color']; nt = m.node_tree
        src = i.links[0].from_socket if i.links else None
        fn(m, nt, b, src)
def mult(nt, src, col, base):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1; n.inputs[7].default_value = (*col, 1)
    nt.links.new(src, n.inputs[6]) if src else setattr(n.inputs[6], 'default_value', base); return n.outputs[2]
def skin(m, nt, b, src):
    nt.links.new(mult(nt, src, P['tint'], b.inputs['Base Color'].default_value), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .47; b.inputs['Specular IOR Level'].default_value = .42; b.inputs['Metallic'].default_value = 0
    b.inputs['Subsurface Weight'].default_value = .16; b.inputs['Subsurface Radius'].default_value = (1, .3, .16); b.inputs['Subsurface Scale'].default_value = .06
    co = nt.nodes.new('ShaderNodeTexCoord'); prev = None
    for sc, st in ((26, .10), (70, .10)): # pores and fine creases
        t = nt.nodes.new('ShaderNodeTexVoronoi' if sc > 50 else 'ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc * (10 if unit > 1 else 1); nt.links.new(co.outputs['Object'], t.inputs['Vector'])
        u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = st; u.inputs['Distance'].default_value = .01; nt.links.new(t.outputs[0], u.inputs['Height'])
        if prev: nt.links.new(prev, u.inputs['Normal'])
        prev = u.outputs[0]
    nt.links.new(prev, b.inputs['Normal'])
recolour(body, skin)
def grey_ramp(nt, src, lo, hi, a, b):
    g = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(src, g.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = lo; r.color_ramp.elements[1].position = hi
    r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].color = (*b, 1); nt.links.new(g.outputs[0], r.inputs[0]); return r.outputs[0]
def hairy(m, nt, b, src):
    k = lin(P['hcol']); nt.links.new(grey_ramp(nt, src, .0, .35, tuple(k * .35), tuple(np.clip(k * 1.9 + .01, 0, 1))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .18
recolour(hair_o, hairy)
from bl_ext.user_default.mpfb.services.locationservice import LocationService as LS
iris = bpy.data.images.load(os.path.join(LS.get_user_data(), 'eyes', 'materials', P['eyes'] + '_eye.png'))
for m in eyes_o.data.materials:
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE': print('IRIS', n.image and n.image.name, '->', iris.name); n.image = iris
def clothy(m, nt, b, src):
    k = lin(P['cloth']); dress = 'elegant' in P['suit']
    if dress: # the dark suit takes the army's colour, the bright shirt stays bright
        r = grey_ramp(nt, src, .02, .16, tuple(k * .55), tuple(k * 1.5)); w = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(src, w.inputs[0]); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .3; nt.links.new(w.outputs[0], q.inputs[0])
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (*lin(P['shirt']), 1); nt.links.new(q.outputs[0], x.inputs[0]); nt.links.new(r, x.inputs[6]); r = x.outputs[2]
    else: r = grey_ramp(nt, src, .02, .35, tuple(k * .45), tuple(k * 1.45))
    if P.get('camo'):
        co = nt.nodes.new('ShaderNodeTexCoord')
        for sc, col, p0, seed in ((1.5, '#3c4a30', .52, 0), (2.1, '#8a8259', .58, 9), (2.6, '#26301f', .60, 20)):
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc * unit; t.inputs['Detail'].default_value = 3; v = nt.nodes.new('ShaderNodeVectorMath'); v.inputs[1].default_value = (seed, seed, seed); nt.links.new(co.outputs['Object'], v.inputs[0]); nt.links.new(v.outputs[0], t.inputs['Vector'])
            q = nt.nodes.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = p0; nt.links.new(t.outputs[0], q.inputs[0]); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (*lin(col), 1); nt.links.new(q.outputs[0], x.inputs[0]); nt.links.new(r, x.inputs[6]); r = x.outputs[2]
    nt.links.new(r, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Metallic'].default_value = 0; b.inputs['Sheen Weight'].default_value = .2
recolour(suit_o, clothy)

# ---- things worn on the surface
def ray(x, z, y0=-6):
    dg = bpy.context.evaluated_depsgraph_get(); hit, p, n, *_ = S.ray_cast(dg, Vector((x, y0, z)), Vector((0, 1, 0))); return (np.array(p), np.array(n)) if hit else None
def patch(name, x, z, w, h, mat, lift=.025, nx=14, nz=10):
    """a rectangle of cloth or metal laid over whatever is in front at (x, z)"""
    V, U = [], []; last = np.array([x, 0, z])
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / nz; q = ray(x + (u - .5) * w, z + (v - .5) * h)
            if q: last = q[0]
            V.append((x + (u - .5) * w, last[1] - lift, z + (v - .5) * h)); U.append((u, v))
    V = np.array(V); Y = V[:, 1].reshape(nz + 1, nx + 1)
    for _ in range(3): Y[1:-1, 1:-1] = np.minimum(Y[1:-1, 1:-1], (Y[:-2, 1:-1] + Y[2:, 1:-1] + Y[1:-1, :-2] + Y[1:-1, 2:]) / 4)
    V[:, 1] = Y.ravel(); F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); uv = me.uv_layers.new()
    for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); o = link(name, me); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = lift * 1.2; m.offset = 0; return o
def picture(name, path, rough=.8):
    m = material(name, '#ffffff', rough, sheen=.15); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(path)); m.node_tree.links.new(t.outputs[0], principled(m).inputs['Base Color']); return m
accent = dict(iran='#3f9b4f', usa='#3f78c9', china='#d23b30', russia='#8b5fbf', israel='#2fb3c4', ukraine='#e8b820')[army]
gold = material('gold', '#c79a3c', .3, metal=1); dark = material('tab', '#1b1e1c', .85)
side = 1 if P['yaw'] < 0 else -1 # the chest side turned to the camera
at = 1.02 if army == 'iran' else .62  # clear of the scarf
fx, fz = side * at, -2.62
patch('flagback', fx, fz, .80, .54, dark, .03); patch('flag', fx, fz, .74, .48, picture('flag', f"flags/{P['cc']}.png"), .05)
rib = [('#a33', '#eee', '#335a9c'), ('#c79a3c', '#2f6b3c', '#c79a3c'), ('#335a9c', '#c79a3c', '#a33'), ('#5b2a6e', '#eee', '#5b2a6e'), ('#222', '#c33', '#222'), ('#2f6b3c', '#eee', '#2f6b3c')]
six = lambda h: h if len(h) == 7 else '#' + ''.join(q * 2 for q in h[1:])
for i, cols in enumerate(rib):
    for j, col in enumerate(cols): patch('ribbon', -side * at + (i % 3 - 1) * .27 + (j - 1) * .085, -2.55 - (i // 3) * .12, .085, .10, material('r', six(col), .8), .03, 2, 2)
def star(x, z, r):
    a = np.arange(10) * math.pi / 5 + math.pi / 2; q = ray(x, z)
    if not q: return
    v = [(x, q[0][1] - .075, z)] + [(x + math.cos(k) * (r if i % 2 == 0 else r * .42), q[0][1] - .035, z + math.sin(k) * (r if i % 2 == 0 else r * .42)) for i, k in enumerate(a)]
    me = bpy.data.meshes.new('star'); me.from_pydata(v, [], [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)]); me.materials.append(gold); link('star', me)

# ---- beard: short hairs grown on the jaw
if P.get('beard'):
    col, L, dens = P['beard']; e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); M = np.array(body.matrix_world)
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; N = np.cross(B - A, C - A); ar = np.linalg.norm(N, axis=1); N /= ar[:, None] + 1e-9
    yaw = math.radians(P['yaw']); R = np.array([[math.cos(yaw), math.sin(yaw), 0], [-math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]) # into the head's own frame
    ctr = ((A + B + C) / 3) @ R.T; near = (ctr[:, 2] > -1.7) & (ctr[:, 2] < .1) & (np.abs(ctr[:, 0]) < .95); idx = np.where(near)[0]; pick = rng.choice(idx, int(90000 * dens), p=ar[idx] / ar[idx].sum()); r1, r2 = rng.random((2, len(pick))); fl = r1 + r2 > 1; r1[fl], r2[fl] = 1 - r1[fl], 1 - r2[fl]
    p = A[pick] + (B - A)[pick] * r1[:, None] + (C - A)[pick] * r2[:, None]; n = N[pick]; h = p @ R.T; x, y, z = np.abs(h[:, 0]), h[:, 1], h[:, 2]
    top = np.interp(x, [0, .22, .34, .50, .66, .8], [-.86, -.84, -.70, -.55, -.32, .0]); keep = (z < top + rng.normal(0, .03, len(z))) & (z > -1.42 + .35 * x) & (y < .55)
    mouth = (x < .27) & (z > -.86) & (z < -.60); must = (x < .40) & (z > -.60 - .9 * np.maximum(x - .22, 0)) & (z < -.45 - .35 * x) & (rng.random(len(z)) < .8); keep = (keep & ~mouth) | (must & (y < .1))
    p, n, x, z = p[keep], n[keep], x[keep], z[keep]; print('BEARD', len(p), 'of', len(pick)); K = 6; d = n * .45 + np.array([0, -.12, -1.]) + rng.normal(0, .22, n.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); ln = L * rng.uniform(.4, 1, len(p)) * np.interp(z, [-1.2, -.6, 0], [1., .6, .3])
    pts = np.stack([p + n * .012 * k ** .5 + d * (ln * k / (K - 1))[:, None] for k in range(K)], 1).astype(np.float32)
    cu = bpy.data.hair_curves.new('beard'); cu.add_curves([K] * len(p)); cu.attributes['position'].data.foreach_set('vector', pts.ravel()); ra = cu.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(.0065, .0015, K), len(p)).astype(np.float32))
    cu.materials.append(material('beard', col, .45)); link('beard', cu)

def chafiyeh():
    """the black and white checked scarf"""
    m = material('chaf', '#ffffff', .95, sheen=.3); nt = m.node_tree; co = nt.nodes.new('ShaderNodeAttribute'); co.attribute_name = 'Col'; nt.links.new(co.outputs[0], principled(m).inputs['Base Color'])
    base = -1.62
    def g(p):
        x, y, z = p.T; a = np.arctan2(x, y + .55); d = None
        for i in range(3):
            R = .80 + .055 * i + .025 * np.sin(3 * a + i * 2); hh = base - .14 * i + .05 * np.sin(2 * a + i * 2.4) - .20 * np.cos(a); q = np.hypot(np.hypot(x, (y + .55) / .95) - R, (z - hh) * .9) - .15 * (.85 + .15 * np.sin(5 * a + i * 1.9)); d = q if d is None else su(d, q, .025)
        for s, l in ((1, -3.4), (-1, -3.2)): # the two ends hang down the chest
            yy = np.interp(-z, [1.6, 2.2, 3.4], [.45, .62, .72]); w = np.interp(-z, [1.7, 3.4], [.16, .30]); q = np.maximum(np.maximum(np.abs(y - yy - .03 * np.sin(14 * x + 2 * z)) - .05, np.abs(x - s * np.interp(-z, [1.7, 3.4], [.22, .34])) - w), np.maximum(l - z, z + 1.7)); d = su(d, q, .06)
        return d + .012 * np.sin(16 * (z + .22 * a) + 3 * np.sin(2 * a))
    def col(v):
        x, y, z = v.T; a = np.arctan2(x, y + .55) * .85; hang = z < -1.95; u = np.where(hang, x, a) * 11; w = z * 11
        net = (np.abs(((u + w) % 1) - .5) > .34) | (np.abs(((u - w) % 1) - .5) > .34); return np.where(net[:, None], lin('#17181a'), lin('#e9e6dc'))
    sculpt('chafiyeh', g, (-1.35, -1.75, -3.5), (1.35, .95, -1.2), .0125, m, None, col)
def service_cap(c):
    """a peaked officer's cap sized to this head"""
    H = bounds(body); yaw = math.radians(P['yaw']); R = np.array([[math.cos(yaw), math.sin(yaw), 0], [-math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]); H = H[H[:, 2] > .55] @ R.T
    cx, cy = (H.min(0) + H.max(0))[:2] / 2; rx, ry = np.ptp(H, 0)[:2] / 2 + .09; topz = H[:, 2].max(); print('CAP', cx, cy, rx, ry, topz); root = bpy.data.objects.new('cap', None); S.collection.objects.link(root); root.rotation_euler = (math.radians(4), 0, yaw)
    # kit space looks along +y, the head frame along -y
    Cx, Cy = -cx, -cy; cl = material('capcloth', c, .85, sheen=.3, bump=(60, .004)); band = material('capband', accent, .7, sheen=.2); black = material('visor', '#0c0d0e', .15, coat=1)
    rho = lambda p, k=1.: (np.sqrt(((p[:, 0] - Cx) / (rx * k)) ** 2 + ((p[:, 1] - Cy) / (ry * k)) ** 2) - 1) * rx
    z0 = .62
    sculpt('capb', lambda p: np.maximum(rho(p), np.abs(p[:, 2] - z0 - .16) - .17), (-1.3, -1.6, .3), (1.3, 1.4, 1.2), .014, band, root)
    def crown(p):
        h = np.clip((p[:, 2] - z0 - .3) / .42, 0, 1); lift = .16 * np.clip((p[:, 1] - Cy) / ry, -1, 1); return gear.smax(np.maximum(rho(p, 1 + .22 * h ** 1.2), z0 + .28 - p[:, 2]), p[:, 2] - z0 - .56 - lift + .10 * rho(p), .07)
    sculpt('capc', crown, (-1.7, -1.8, .7), (1.7, 1.8, 1.9), .016, cl, root)
    def visor(p):
        x, y, z = p[:, 0] - Cx, p[:, 1] - Cy, p[:, 2]; e = (np.sqrt((x / (rx * .92)) ** 2 + ((y - ry * .55) / (ry * .86)) ** 2) - 1) * .8; s = z - (z0 + .03 - .62 * (y - ry * .86) - .30 * x ** 2); return np.maximum(gear.smax(np.abs(s) - .02, e, .02), .0 - rho(p) - .03)
    sculpt('capv', visor, (-1.3, 0, -.2), (1.3, 1.9, 1.0), .012, black, root)
    q = np.linspace(-1.25, 1.25, 60); tubes('capcord', [(np.stack([Cx + (rx + .03) * np.sin(q), Cy + (ry + .03) * np.cos(q), np.full(60, z0 + .02 + .02 * k)], -1), np.full(60, .022)) for k in (0, 1.6)], [gold], root)
    badge = sculpt('badge', lambda p: ell(p, (Cx, Cy + ry + .02, z0 + .19), (.13, .05, .15)), (Cx - .25, Cy + ry - .2, z0), (Cx + .25, Cy + ry + .2, z0 + .4), .01, gold, root)
if army == 'iran': chafiyeh()
if P.get('cap'): service_cap(P['cap'])
if 'elegant' in P['suit']:
    for s_ in (1, -1): [star(s_ * x, -1.98, .07) for x in (1.28, 1.44, 1.60)]
print('BUILD_SECONDS', round(time.time() - T0, 1))

# ---- backdrop, light, camera
png = os.path.abspath(f'{out}/bg.png'); getattr(backdrop, army)().save(png)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 8, -.5), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (5.6, 7.0, 1)
m = bpy.data.materials.new('bg'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(png); e = n.nodes.new('ShaderNodeEmission'); u = n.nodes.new('ShaderNodeOutputMaterial'); e.inputs[1].default_value = .7
n.links.new(t.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], u.inputs[0]); o.data.materials.append(m); o.visible_diffuse = o.visible_glossy = False
def aim(o, loc, to): o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def light(loc, to, size, power, color=(1, 1, 1)): l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = color; aim(link('l', l), loc, to)
w = bpy.data.worlds.new('w'); w.use_nodes = True; S.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (.07, .075, .085, 1)
a = lin(accent); rim = tuple(.35 + .65 * a / a.max()); sx = -1 if P['yaw'] < 0 else 1
light((sx * 3.6, -5, 3.2), (0, 0, -.2), 1.8, 560, (1, .94, .86)); light((-sx * 3.5, -5.5, 0), (0, 0, -.3), 4, 120, (.85, .92, 1)); light((-sx * 3.4, 2.6, 1.8), (0, 0, -.4), 1.4, 520, rim); light((sx * 3.6, 3.2, 1.2), (0, 0, -.6), 1.4, 260, rim)
c = bpy.data.cameras.new('c'); c.lens = 86; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; k = link('c', c); aim(k, (0, -16, -.4), (0, 0, -.82)); S.camera = k
S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.render.resolution_x, S.render.resolution_y = 640, 800
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.filepath = os.path.abspath(f'{out}/{army}.png'); T0 = time.time(); bpy.ops.render.render(write_still=True); print('RENDER_SECONDS', round(time.time() - T0, 1))
leave()
