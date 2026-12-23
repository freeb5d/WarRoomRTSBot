"""Sculpting kit: signed distance fields in numpy, meshed with marching cubes, shaded in Blender.
Head space: x = the sitter's left, y = forward, z = up, origin between the eyes, 1 unit is about 10 cm.
Blender space is the same turned 180 degrees about z, so faces look towards -Y (the camera)."""
import numpy as np, bpy
from skimage.measure import marching_cubes

rng = np.random.default_rng(7)

# ---------- distance fields: every function takes points (N,3) ----------
def ell(p, c, r):
    q = p - np.asarray(c, np.float32); r = np.asarray(r, np.float32)
    k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / r ** 2) ** 2).sum(-1)) + 1e-9
    return k0 * (k0 - 1) / k1
def cap(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    a = np.asarray(a, np.float32); v = np.asarray(b, np.float32) - a; q = p - a
    h = np.clip((q @ v) / (v @ v + 1e-9), 0, 1)
    return np.sqrt(((q - h[:, None] * v) ** 2).sum(-1)) - (ra + (rb - ra) * h)
def poly(p, pts, rs):
    d = cap(p, pts[0], pts[1], rs[0], rs[1])
    for i in range(1, len(pts) - 1): d = np.minimum(d, cap(p, pts[i], pts[i + 1], rs[i], rs[i + 1]))
    return d
def box(p, c, h, r=.02, rot=0):
    q = p - np.asarray(c, np.float32)
    if rot: q = np.stack([q[:, 0] * np.cos(rot) + q[:, 2] * np.sin(rot), q[:, 1], -q[:, 0] * np.sin(rot) + q[:, 2] * np.cos(rot)], -1)
    q = np.abs(q) - np.asarray(h, np.float32) + r
    return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r
def su(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)
def smooth(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mirror(p): q = p.copy(); q[:, 0] = np.abs(q[:, 0]); return q
def wob(p, f, s=0):
    """cheap smooth noise in about -1..1"""
    a, b, c = p[:, 0] * f, p[:, 1] * f, p[:, 2] * f
    return (np.sin(a * 1.7 + 2.1 * np.sin(b * 1.1 + s) + s) + np.sin(b * 1.9 + 1.7 * np.sin(c * 1.3 + s * 2)) + np.sin(c * 1.5 + 1.9 * np.sin(a * 1.2 + s * 3))) / 3
def grad(f, p, e=.004):
    g = np.stack([f(p + np.eye(3, dtype=np.float32)[i] * e) - f(p - np.eye(3, dtype=np.float32)[i] * e) for i in range(3)], -1)
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
def front(f, x, z, y0=1.4):
    """walk back from the front until the surface is hit"""
    p = np.stack([np.asarray(x, np.float32), np.full(len(x), y0, np.float32), np.asarray(z, np.float32)], -1)
    for _ in range(80): p[:, 1] -= np.clip(f(p), -.05, .2) * .7
    return p

# ---------- Blender helpers ----------
def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(h, str) else np.asarray(h)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def flip(v): v = np.asarray(v, np.float32).copy(); v[:, :2] *= -1; return v

def material(name, color=None, rough=.6, sss=0, metal=0, coat=0, sheen=0, bump=None, emit=0, vcol=False, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if color is not None: b.inputs['Base Color'].default_value = (*lin(color), 1)
    if vcol:
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
    b.inputs['Sheen Weight'].default_value = sheen
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1, .32, .18); b.inputs['Subsurface Scale'].default_value = .07
    if emit: b.inputs['Emission Color'].default_value = (*lin(color), 1); b.inputs['Emission Strength'].default_value = emit
    if bump:
        scale, dist = bump
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 3
        g = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g.outputs['Object'], t.inputs['Vector'])
        u = nt.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = dist; u.inputs['Strength'].default_value = 1
        nt.links.new(t.outputs[0], u.inputs['Height']); nt.links.new(u.outputs[0], b.inputs['Normal'])
    return m

def link(name, data, parent=None):
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o

def add_mesh(name, v, faces, mat, parent=None, col=None):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', flip(v).ravel())
    n = faces.shape[1]; me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel().astype(np.int32))
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, n, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool)); me.update(calc_edges=True)
    if col is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    me.materials.append(mat); return link(name, me, parent)

def mesh_sdf(f, lo, hi, vox):
    ax = [np.arange(lo[i], hi[i] + vox, vox, dtype=np.float32) for i in range(3)]
    yz = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1).reshape(-1, 2)
    vol = np.empty([len(a) for a in ax], np.float32)
    for i in range(0, len(ax[0]), 12):
        xs = ax[0][i:i + 12]
        p = np.concatenate([np.repeat(xs, len(yz))[:, None], np.tile(yz, (len(xs), 1))], 1)
        vol[i:i + 12] = f(p).reshape(len(xs), len(ax[1]), len(ax[2]))
    v, fc, _, _ = marching_cubes(vol, 0, spacing=(vox,) * 3)
    return (v + np.asarray(lo)).astype(np.float32), fc[:, ::-1]

def sculpt(name, f, lo, hi, vox, mat, parent=None, color=None):
    v, fc = mesh_sdf(f, lo, hi, vox)
    return add_mesh(name, v, fc, mat, parent, color(v) if color else None)

def tubes(name, strands, mats, parent=None, res=2):
    """strands: list of (points (n,3), radii (n,)), shared out at random over the materials"""
    pick = rng.integers(0, len(mats), len(strands))
    for k, m in enumerate(mats):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = res; cu.use_fill_caps = True
        for (pts, rad), g in zip(strands, pick):
            if g != k: continue
            s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
            s.points.foreach_set('co', np.c_[flip(pts), np.ones(len(pts))].ravel()); s.points.foreach_set('radius', np.asarray(rad, np.float32))
            s.use_smooth = True
        cu.materials.append(m); link(name, cu, parent)

def comb(f, roots, direction, n, step, lift, radius, jitter=.15, clump=0):
    """grow strands from roots, keeping them at height lift(t) above field f, following direction(p)"""
    P = [roots.astype(np.float32)]; p = P[0]; off = rng.normal(0, jitter, roots.shape); L = rng.uniform(.75, 1.15, (len(roots), 1))
    hv = rng.uniform(.55, 1.2, len(roots))
    for i in range(1, n):
        g = grad(f, p); d = direction(p) + off * (.5 + i / n)
        d = d - (d * g).sum(1, keepdims=True) * g; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        p = p + d * step * L
        for _ in range(2): p = p + grad(f, p) * (lift(i / (n - 1)) * hv - f(p))[:, None]
        p = p.astype(np.float32); P.append(p)
    P = np.stack(P, 1); t = np.linspace(0, 1, n); r = radius * (np.minimum(1, .5 + 2 * t) * (1 - t ** 3) + .06)
    return [(q, r * s) for q, s in zip(P, rng.uniform(.7, 1.3, len(P)))]

def curl(strands, amp, turns, grow=.35):
    """wind each strand into a helix"""
    out = []
    for P, r in strands:
        n = len(P) * 6; t = np.linspace(0, 1, n); q = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], -1)
        tan = np.gradient(q, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-6
        a = np.cross(tan, [.3, .5, .8]); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-6; b = np.cross(tan, a)
        ph = rng.uniform(0, 6.3) + rng.choice([-1, 1]) * t * turns * 2 * np.pi * rng.uniform(.8, 1.2); k = amp * np.minimum(1, t / grow + .15)
        out.append((q + a * (np.cos(ph) * k)[:, None] + b * (np.sin(ph) * k)[:, None], np.interp(t, np.linspace(0, 1, len(r)), r)))
    return out

# ---------- the head ----------
BASE = dict(skull=1., wide=1., tall=1., jw=.5, jz=0., chin=.12, chinz=0., chiny=0., cheek=1., fat=0., brow=1., nw=1., nl=0., np=0., hump=0.,
            nr=1., eye=1., ex=.32, tilt=.02, open=1., low=1., lu=1., ll=1., mw=1., mc=0., fold=.3, bags=.2, neck=.42, hood=0., ear=1.,
            skin='#d9a27e', lip='#b5665a', iris='#5a4632', stubble=0., hair='#2a211c')
EC = lambda F: np.array([F['ex'], .475, 0.], np.float32)
ER = .19

def lids(F, u):
    """upper and lower eyelid edge height for u measured from the eye centre, + is outward"""
    w = .178 * F['eye']; s = np.clip(u / w, -1, 1)
    a = 1 - np.abs(s) ** 2.3; shut = .4 * np.maximum(np.abs(u) - w, 0)  # an almond that really closes at both corners
    top = .092 * F['open'] * F['eye'] * a * (1 - .18 * s) + F['tilt'] * s - shut
    bot = -.066 * F['low'] * F['eye'] * a * (1 + .18 * s) + F['tilt'] * s + shut
    return top, bot

def ymouth(x): return .53 + .285 * np.sqrt(np.maximum(1 - (np.asarray(x) / .43) ** 2, .05))

def head_field(F, ears=True):
    e = EC(F); mz = -.63 + F['chinz'] * .3; nz = F['nl']
    def f(p0):
        p = mirror(p0 / np.array([F['wide'], 1, F['tall']], np.float32)); a, y, z = p.T
        d = ell(p, (0, -.15, .33), (.76 * F['skull'], .93, .82))
        d = su(d, ell(p, (0, .08, -.2), (.60, .66, .74)), .22)
        d = su(d, ell(p, (0, .30, -.70), (.44, .42, .36)), .18)
        d = su(d, ell(p, (.27, .16, -.44), (.33, .44, .40)), .16)
        cz = -1.0 + F['chinz']; cy = .55 + F['chiny']
        d = su(d, cap(p, (F['jw'], -.02, -.60 + F['jz']), (F['chin'], cy, cz + .02), .15, .14), .26)
        d = su(d, ell(p, (0, cy + .05, cz), (.13 + F['chin'], .17, .15)), .12)
        d = su(d, ell(p, (.40, .37, -.23), (.23, .21 * F['cheek'], .17)), .2)
        if F['fat'] > 0: d = su(d, ell(p, (.33 + .03 * F['fat'], .27, -.62), (.20 + .06 * F['fat'], .32, .28)), .16)
        if F['fat'] < 0: d = ss(d, ell(p, (.60, .42, -.52), (.16, .34, .26)), .22 * -F['fat'] + .01)
        d = su(d, poly(p, [(0, .70, .19), (.26, .665, .235), (.50, .47, .19)], [  .07 * F['brow'], .095 * F['brow'], .07]), .13)
        d = ss(d, ell(p, (F['ex'] + .0, .84, -.01), (.20, .22, .125)), .12)
        # nose
        ty = .95 + F['np']; tz = -.31 + nz
        d = su(d, poly(p, [(0, .70, .12), (0, .775 + F['hump'], -.06 + nz * .3), (0, ty - .075, tz + .02)], [.05 * F['nr'], .058 * F['nr'], .085 * F['nr']]), .10)
        d = su(d, ell(p, (0, ty - .05, tz), (.088 * F['nr'], .085, .078)), .05)
        d = su(d, ell(p, (.118 * F['nw'], .83, -.365 + nz), (.066, .105, .070)), .045)
        d = su(d, ell(p, (0, .87, -.405 + nz), (.05, .11, .04)), .05)
        # eyelids: a ball in the socket, opened by an almond
        er = ER + .036
        d = su(d, np.sqrt(((p - e) ** 2).sum(1)) - er, .055)
        u = a - e[0]; top, bot = lids(F, u)
        crease = np.maximum(np.abs(z - top - .052 - F['hood'] * .02) - .004, np.abs(u) - .15)
        crease = np.maximum(crease, er + .002 - np.sqrt(((p - e) ** 2).sum(1)))
        d = np.where(y > .5, ss(d, crease, .028 * (1 - .6 * F['hood'])), d)
        if F['bags'] > 0:
            d = ss(d, poly(p, [(e[0] - .16, .70, -.09), (e[0] - .02, .72, -.155), (e[0] + .15, .63, -.12)], [.012, .02, .008]) - .01, .05 * F['bags'] + .001)
        # mouth
        mw = .27 * F['mw']; xs = np.array([0, .05, .12, mw]); zc = np.array([0, .004, 0, .0]) + F['mc'] * (xs / mw) ** 2 * .06
        d = su(d, ell(p, (0, .53, mz), (.40, .27, .27)), .16)
        ym = ymouth(xs)
        up = [(xs[i], ym[i] + (-.004, -.002, -.018, -.045)[i], mz + zc[i] + (.036, .044, .032, .004)[i]) for i in range(4)]
        lo = [(xs[i], ym[i] + (-.012, -.012, -.022, -.05)[i], mz + zc[i] - (.052, .050, .040, .008)[i]) for i in range(4)]
        d = su(d, poly(p, up, [.044 * F['lu'], .047 * F['lu'], .036 * F['lu'], .014]), .03)
        d = su(d, poly(p, lo, [.056 * F['ll'], .055 * F['ll'], .042 * F['ll'], .014]), .03)
        d = ss(d, poly(p, [(xs[i], ym[i] + (.05, .05, .034, -.005)[i], mz + zc[i]) for i in range(4)], [.010, .010, .010, .016]), .028)
        d = ss(d, ell(p, (0, .885, mz + .135), (.018, .04, .05)), .05)
        d = ss(d, ell(p, (0, .87, mz - .165), (.15, .05, .035)), .09)
        if F['fold'] > 0:
            d = ss(d, poly(p, [(.185 * F['nw'], .80, -.34 + nz), (.27, .76, -.48), (mw + .075, .69, mz - .02)], [.016, .02, .006]), .07 * F['fold'] + .001)
        # almond opening last so that lid edges stay crisp
        d = np.where(y > e[1], ss(d, np.maximum(np.maximum(z - top, bot - z), np.sqrt(((p - e) ** 2).sum(1)) - er - .08), .014), d)
        d = np.maximum(d, -(np.sqrt(((p - e) ** 2).sum(1)) - ER + .012))
        d = ss(d, ell(p, (.054 * F['nw'], .87, -.428 + nz), (.030, .046, .026)), .02)
        # neck
        nk = cap(p, (0, -.18, -.55), (0, -.36, -2.4), F['neck'], F['neck'] * 1.12)
        nk = su(nk, cap(p, (.42, -.25, -.45), (.10, .10, -1.95), .07, .09), .12)
        if F['neck'] > .4: nk = su(nk, ell(p, (0, .16, -1.42), (.07, .09, .11)), .14)
        d = su(d, nk, .12)
        # ear
        if not ears: return d
        q = p - np.array([.765 * F['skull'], -.16, -.09], np.float32); q /= F['ear']
        c, s = np.cos(.22), np.sin(.22); q = np.stack([q[:, 0] - .28 * np.maximum(-q[:, 1], -.1), q[:, 1] * c - q[:, 2] * s, q[:, 1] * s + q[:, 2] * c], -1)
        er_ = ell(q, (0, 0, .02), (.045, .15, .25)); er_ = su(er_, ell(q, (0, .04, -.21), (.045, .08, .09)), .05)
        t = np.linspace(-.6, 4.0, 11); rim = [(.035, .135 * np.cos(k + .2), .03 + .225 * np.sin(k + .2)) for k in t]
        er_ = su(er_, poly(q, rim, [.02] + [.03] * 9 + [.02]), .03)
        er_ = ss(er_, ell(q, (.06, .035, -.02), (.05, .07, .11)), .04)
        er_ = su(er_, ell(q, (.03, .115, -.05), (.035, .035, .05)), .03)
        d = su(d, er_ * F['ear'], .05)
        return d
    return f

def skin_color(F, v, seed=0):
    p = mirror(v / np.array([F['wide'], 1, F['tall']], np.float32)); a, y, z = p.T
    base = lin(F['skin']); c = np.tile(base, (len(p), 1))
    def tint(mask, col, k): c[:] = c * (1 - (mask * k)[:, None]) + lin(col) * (mask * k)[:, None]
    blob = lambda c0, r: np.clip(1 - ((p - np.array(c0)) ** 2 / np.array(r) ** 2).sum(1), 0, 1)
    red = tuple(np.clip(lin(F['skin']) * np.array([1.0, .62, .55]), 0, 1) ** (1 / 2.2))
    dark = tuple(np.clip(lin(F['skin']) * np.array([.55, .42, .42]), 0, 1) ** (1 / 2.2))
    tint(blob((.42, .5, -.3), (.34, .5, .24)), red, .28); tint(blob((0, 1, -.33 + F['nl']), (.17, .3, .16)), red, .35)
    tint(blob((.78, -.1, -.05), (.14, .4, .4)), red, .5); tint(blob((0, .75, -1.0 + F['chinz']), (.2, .3, .15)), red, .25)
    tint(blob((F['ex'], .7, -.01), (.24, .4, .15)), dark, .35 + .3 * F['bags'])
    c *= (1 + .05 * wob(p, 7, seed) + .03 * wob(p, 19, seed))[:, None]
    tint(smooth(-.01, .04, scalp(F, v, F.get('line', HAIRLINE)) + .015 * wob(p, 25)) * (z > -.75) * (1 - (a > .735 * F['skull']) * (z < .24) * (y > -.42) * (y < .12)), F['hair'], .92 * F.get('scalp', 1))
    # shadow of a shaved beard
    if F['stubble']:
        zb = np.interp(y, [-.2, .1, .35, .6, .8], [-.2, -.35, -.5, -.52, -.46]); m = smooth(0, .12, zb - z) * smooth(-1.45, -1.15, z) * smooth(-.2, -.05, y)
        tint(m * (.8 + .2 * wob(p, 60)), F['hair'], F['stubble'])
    mz = -.63 + F['chinz'] * .3; mw = .27 * F['mw']; s = np.clip(a / mw, 0, 1.2); zz = z - mz - F['mc'] * s ** 2 * .06
    top = (.080 + .012 * np.exp(-((a - .05) / .035) ** 2) - .008 * np.exp(-(a / .02) ** 2)) * F['lu'] ** .5 * np.maximum(1 - s ** 2.4, 0)
    bot = -.112 * F['ll'] ** .5 * np.maximum(1 - s ** 2.6, 0)
    m = smooth(-.012, .010, np.minimum(top - zz, zz - bot)) * (y > .5) * (a < mw)
    tint(m, F['lip'], .85); tint(np.exp(-(zz / .012) ** 2) * (y > .5) * (a < mw * 1.03), '#3a1714', .7)
    return np.clip(c, 0, 1)

def eyes(F, parent, look=(0, 0)):
    n = 96; th = np.linspace(0, np.pi, n); ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    T, Q = np.meshgrid(th, ph, indexing='ij'); ang = T.ravel(); Q = Q.ravel()
    ri = .080 / ER * F['eye'] ** .5; s = np.sin(ang); rr = s * (ang < np.pi / 2) + 9 * (ang >= np.pi / 2)
    bulge = 1 + .045 * smooth(ri * 1.1, ri * .5, rr)
    loc = np.stack([s * np.cos(Q), np.cos(ang), s * np.sin(Q)], -1) * ER * bulge[:, None]
    iris = lin(F['iris']); c = np.tile(lin('#e9e2da'), (len(loc), 1)); c = c * (1 - .25 * smooth(ri, 1, np.minimum(rr, 1)))[:, None]
    t = rr / ri; ray = 1 + .22 * np.sin(Q * 23 + 2 * np.sin(Q * 7)) * smooth(.4, .7, t)
    ic = (iris * .75 + iris.mean() * .25)[None] * (np.interp(t, [.4, .6, .85, 1], [1.7, 1.45, .9, .25]) * ray)[:, None] * (1.25 - .55 * np.sin(Q))[:, None]
    c = np.where((t < 1)[:, None], ic, c); c = np.where((t < .42)[:, None], .003, c)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n), indexing='ij'); a = i * n + j; b = i * n + (j + 1) % n
    fc = np.stack([a, b, b + n, a + n], -1).reshape(-1, 4)
    m = bpy.data.materials.get('eye') or material('eye', rough=.25, coat=1, vcol=True)
    for sx in (1, -1):
        yaw, pit = look; R = np.array([[np.cos(yaw), np.sin(yaw), 0], [-np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, np.cos(pit), -np.sin(pit)], [0, np.sin(pit), np.cos(pit)]])
        ctr = EC(F) * np.array([sx * F['wide'], 1, F['tall']])
        add_mesh('eye', loc @ R.T + ctr, fc, m, parent, c)
        # wet corner and lash line
        w = .178 * F['eye']; u = np.linspace(-w * .93, w * .98, 24); top, bot = lids(F, u); R1 = ER + .034
        def arc(h, dy): return np.stack([sx * (F['ex'] + u) * F['wide'], .475 + np.sqrt(np.maximum(R1 ** 2 - u ** 2 - h ** 2, 0)) + dy, h * F['tall']], -1)
        prof = np.interp(np.linspace(0, 1, 24), [0, .25, .8, 1], [.004, .011, .016, .005]) * F.get('lash', 1)
        lm = bpy.data.materials.get('lash') or material('lash', '#120c0a', .6)
        tubes('lash', [(arc(top - .002, .004), prof)], [lm], parent)
        tubes('lash', [(arc(bot, -.004), prof * .3)], [lm], parent)

def brows(F, f, parent, mats, thick=1., arch=.05, inner=0., drop=0., n=130, out=.0):
    st = []
    for sx in (1, -1):
        t = np.sort(rng.uniform(0, 1, n)); v = rng.uniform(-1, 1, n)
        x = .115 + t * (.40 + out); z = .165 + inner * (1 - t) ** 2 + arch * np.sin(np.pi * np.minimum(t * .85 + .1, 1)) - drop * t ** 2 + v * .032 * thick * (1 - .75 * t ** 2)
        L = .085 * (1 - .3 * t); up = np.interp(t, [0, .2, .6, 1], [1.2, .6, .05, -.45]) - v * .35
        pts = []
        for k in np.linspace(0, 1, 5):
            q = front(f, sx * (x + L * k * np.cos(up)) * F['wide'], (z + L * k * np.sin(up)) * F['tall']); q[:, 1] += .004 + .016 * np.sin(k * 2.4) * thick; pts.append(q)
        P = np.stack(pts, 1); r = .0105 * thick ** .5 * np.array([.7, 1, .9, .6, .1])
        st += [(q, r) for q in P]
    tubes('brow', st, mats, parent, 1)

HAIRLINE = ([-1.1, -.5, -.3, -.18, -.02, .06, .16, .24, .34, .5, .7, .9], [-.62, -.5, -.36, .10, .12, -.18, -.12, .22, .46, .62, .70, .74])
def scalp(F, p, line=HAIRLINE, shift=0.):
    """>0 where hair grows"""
    q = p / np.array([F['wide'] * F['skull'], 1, F['tall']], np.float32)
    return q[:, 2] - np.interp(q[:, 1], *line) - shift
def roots(F, f, n, line=HAIRLINE, shift=0., inset=0.):
    p = rng.normal(0, 1, (n * 5, 3)); p[:, 2] += .25; p = (p / np.linalg.norm(p, axis=1, keepdims=True) * 1.25 + np.array([0, -.1, .1])).astype(np.float32)
    for _ in range(30): p -= grad(f, p) * np.clip(f(p), -.1, .1)[:, None]
    ok = (scalp(F, p, line, shift) + rng.normal(0, .015, len(p)) > inset) & (np.abs(f(p)) < .02) & (p[:, 2] > -.75)
    return p[ok][:n]
def shades(hexc, rough=.42, k=(.7, .9, 1.1, 1.4), name='hair'):
    return [material(f'{name}{i}', tuple(np.clip(lin(hexc) * s, 0, 1) ** (1 / 2.2)), rough, spec=.4) for i, s in enumerate(k)]
