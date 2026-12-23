"""Uniforms and headgear. Head items are parented to the head, body items stay put."""
from kit import *
smax = lambda a, b, k=.02: -su(-a, -b, k)

def cloth(name, c, rough=.85, bump=(55, .006), **k): return material(name, c, rough, sheen=.25, bump=bump, spec=.25, **k)
def body(sw=1.):
    def f(p):
        q = mirror(p); d = cap(q, (.3, -.36, -1.80), (1.48 * sw, -.42, -2.18), .27, .40)
        d = su(d, ell(q, (0, -.18, -2.95), (1.42 * sw, .78, 1.2)), .35); d = su(d, cap(q, (.2, -.42, -1.35), (1.0 * sw, -.42, -1.92), .2, .2), .25)
        return su(d, cap(q, (1.55 * sw, -.42, -2.3), (1.75 * sw, -.3, -3.6), .40, .36), .15)
    return f
def folds(f, k=1., s=0):
    def g(p):
        q = p * np.array([1.2, 1, .55], np.float32); return f(p) - k * (.045 * (1 - np.abs(wob(q, 2.6, s))) ** 2 + .012 * wob(p, 6, s + 1)) + .02 * k
    return g
LO, HI = (-1.85, -1.2, -3.1), (1.85, .95, -1.0)
def on(f, h, region, k=.02):
    """a piece of cloth or kit lying on surface f, h thick, cut to a region of the front view"""
    return lambda p: smax(np.maximum(f(p) - h, -f(p) - .05), region(p), k)
def rect(x, z, w, h, rot=0, y0=-.2):
    def r(p):
        a, b = p[:, 0] - x, p[:, 2] - z; c, s = np.cos(rot), np.sin(rot)
        return np.maximum(np.maximum(np.abs(a * c + b * s) - w, np.abs(-a * s + b * c) - h), y0 - p[:, 1])
    return r
def both(r): return lambda p: r(mirror(p))
def collar(r0=.52, z0=-1.95, z1=-1.2, flare=.1, t=.045, open=.3, gap=.02, dip=.16, zo=-1.75):
    def f(p):
        x, y, z = p.T; yc = -.18 + .097 * (z + .55); rho = np.sqrt(x ** 2 + ((y - yc) / 1.1) ** 2)
        d = np.abs(rho - (r0 + flare * (z - z0) + .012 * np.sin(5 * z + 3 * x))) - t
        d = smax(d, z - (z1 - dip * (y - yc)), t); d = np.maximum(d, z0 - z)
        return smax(d, np.where(y > yc, gap + open * np.maximum(z - zo, 0) - np.abs(x), -1), .03)
    return f
def line(f, pts, lift=.01):
    P = np.array(pts, np.float32); t = np.linspace(0, 1, 40); s = np.linspace(0, 1, len(P))
    q = front(f, np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])); q[:, 1] += lift; return q
def rank(f, x, z, marks, accent, rot=0):
    """invented marks: 'I' bar, 'o' dot, 'v' chevron on a plain dark tab"""
    n = len(marks); sculpt('tab', on(f, .055, rect(x, z, .07 + .075 * n, .13, rot), .02), (x - .6, -.3, z - .45), (x + .6, 1.0, z + .45), .011, cloth('tabcloth', '#1d1f20'))
    m = material('mark', accent, .35, coat=.4, emit=.35)
    for i, k in enumerate(marks):
        u = x + (i - (n - 1) / 2) * .14; g = lambda q: on(f, .085, q, .015); b = ((x - .6, -.3, z - .4), (x + .6, 1.0, z + .4), .009)
        if k == 'I': sculpt('mark', g(rect(u, z, .03, .075, rot)), *b, m)
        if k == 'o': sculpt('mark', g(lambda p: np.maximum(np.hypot(p[:, 0] - u, p[:, 2] - z) - .045, -.2 - p[:, 1])), *b, m)
        if k == 'v': sculpt('mark', g(lambda p: np.maximum(np.maximum(np.abs(p[:, 2] - z + .035 - np.abs(p[:, 0] - u) * .8) - .024, np.abs(p[:, 0] - u) - .062), -.2 - p[:, 1])), *b, m)
def jacket(f, mat, col=None, c=None):
    g = f if c is None else (lambda p: su(f(p), c(p), .05)); sculpt('jacket', g, LO, HI, .0155, mat, None, col); return g
def zipper(f, z0=-1.75, z1=-3.0):
    sculpt('placket', on(f, .035, rect(0, -2.6, .075, .95)), (-.2, 0, -3.1), (.2, 1, -1.6), .011, cloth('placket', '#26282a'))
    tubes('zip', [(line(f, [(0, z0), (0, z1)], .045), np.full(40, .016))], [material('steel', '#9a9ea3', .3, metal=1)])
def straps(f, c, x=.72, w=.12, slope=.12):
    m = cloth('strap', c, .7, (90, .008)); r = lambda p: np.maximum(np.abs(np.abs(p[:, 0]) - x - slope * (p[:, 2] + 2.2)) - w, -1.1 - p[:, 1])
    sculpt('strap', on(f, .06, r), LO, HI, .0145, m); b = material('buckle', '#17181a', .35, spec=.6)
    for s in (1, -1): sculpt('buckle', on(f, .11, rect(s * (x - .03), -2.33, w + .04, .07)), (s * x - .4, -.2, -2.6), (s * x + .4, 1, -2.0), .012, b)

def headset(root, F, side=1, c='#232629', accent='#ffffff', mic=True, band=.10, cups=(1, -1), top=1.0):
    m = material('plastic', c, .42, spec=.5); a = material('accent', accent, .35, coat=.5, emit=.15); w = .80 * F['wide'] * F['skull']; T = F['tall']
    for s in cups:
        sculpt('cup', lambda p: su(ell(p, (s * (w + .10), -.10, -.08), (.12, .23, .29)), ell(p, (s * (w + .02), -.10, -.08), (.09, .25, .31)), .02), (s * w - .35, -.5, -.5), (s * w + .35, .3, .35), .012, m, root)
        sculpt('ring', lambda p: np.hypot(np.hypot((p[:, 1] + .10) / 1, (p[:, 2] + .08) / 1.27) - .15, (p[:, 0] - s * (w + .195))) - .020, (s * (w + .2) - .15, -.4, -.45), (s * (w + .2) + .15, .2, .25), .009, a, root)
    if band:
        q = np.linspace(.0 if len(cups) == 2 else .9, np.pi, 40) if side > 0 else np.linspace(0, np.pi, 40)
        pts = [np.stack([(w + .13) * np.cos(q), np.full(40, -.10 + o), .10 + (1.12 * T * top) * np.sin(q) ** .85], -1) for o in np.linspace(-band, band, 7)]
        tubes('band', [(u, np.full(40, .032)) for u in pts], [m], root)
    if mic:
        P = np.array([(side * (w + .12), .0, -.25), (side * (w + .06), .35, -.52), (side * .60, .74, -.70), (side * .36, .93, -.73)]); t = np.linspace(0, 1, 30); k = np.linspace(0, 1, 4)
        c3 = np.stack([np.convolve(np.pad(np.interp(t, k, P[:, i]), 3, 'edge'), np.ones(7) / 7, 'valid') for i in range(3)], -1)
        tubes('boom', [(c3, np.full(30, .017))], [m], root); sculpt('mic', lambda p: ell(p, P[3], (.085, .055, .055)), P[3] - .12, P[3] + .12, .009, material('foam', '#0e0f10', .95), root)

def cap_hat(root, F, c, piping):
    W, T = F['wide'] * F['skull'], F['tall']; m = cloth('cap', c)
    def crown(p):
        x, y, z = p.T; k = 1 + .05 * np.clip((z - .4) / .7, 0, 1); rho = (np.sqrt((x / (.84 * W * k)) ** 2 + ((y + .14) / (1.02 * k)) ** 2) - 1) * .88
        d = smax(rho, z - (1.20 * T + .10 * y), .10); d = np.maximum(d, .50 - .10 * (y + .14) - z); return d - .010 * wob(p, 5) - .006 * wob(p, 11)
    def brim(p):
        x, y, z = p.T; e = (np.sqrt((x / (.70 * W)) ** 2 + ((y - .60) / .74) ** 2) - 1) * .7; s = z - (.50 - .20 * (y - .80) - .42 * x ** 2)
        return np.maximum(smax(np.abs(s) - .028, e, .03), .55 - y)
    B = ((-1.05, -1.4, .15), (1.05, 1.45, 1.45), .013)
    sculpt('crown', crown, *B, m, root); sculpt('brim', brim, *B, m, root); sculpt('band', lambda p: np.maximum(crown(p) - .02, np.abs(p[:, 2] - .575 + .10 * (p[:, 1] + .14)) - .065), *B, cloth('capband', '#2e3126'), root)
    a = np.linspace(.15, np.pi - .15, 50); y = .60 + .745 * np.sin(a); x = .705 * W * np.cos(a)
    tubes('pipe', [(np.stack([x, y, .50 - .20 * (y - .8) - .42 * x ** 2], -1), np.full(50, .022))], [material('pipe', piping, .5, emit=.2)], root)
def tank_helmet(root, F, f, c, accent):
    m = material('leather', c, .5, bump=(30, .012), spec=.45); W = F['wide'] * F['skull']; T = F['tall']
    def edge(p): return np.interp(p[:, 1], [-1.1, -.4, .0, .12, .20, .34, .6, .9], [-.65, -.62, -.55, -.42, .15, .42, .52, .54]) * T - p[:, 2]
    base = lambda p: smax(f(p) - .10, edge(p), .05)
    B = ((-1.15, -1.35, -.9), (1.15, 1.1, 1.5), .0135); sculpt('helmet', base, *B, m, root)
    r = material('rib', tuple(np.clip(lin(c) * 1.5, 0, 1) ** (1 / 2.2)), .45, bump=(30, .012))
    a = np.linspace(.42, 2.75, 40)
    for x in (0, .25, -.25, .49, -.49):
        q = np.stack([np.full(40, x * W), -.15 + .9 * np.cos(a), .33 + .8 * np.sin(a)], -1).astype(np.float32)
        for _ in range(8): q += grad(f, q) * (.12 - f(q))[:, None]; q[:, 0] = x * W
        tubes('rib', [(q, .082 * np.minimum(1, np.minimum(np.linspace(.4, 9, 40), np.linspace(9, .4, 40))))], [r], root, 4)
    x = np.linspace(-.60, .60, 50); q = front(f, x * W, np.full(50, .60 * T)); q[:, 1] += .10; tubes('roll', [(q, np.full(50, .062))], [r], root, 4)
    headset(root, F, 1, '#1b1b1c', accent, True, 0)
    for s in (1, -1): tubes('chinstrap', [(np.stack([s * np.interp(t := np.linspace(0, 1, 20), [0, 1], [.80 * W, .42]), np.interp(t, [0, 1], [.02, .22]), np.interp(t, [0, 1], [-.35, -1.22])], -1), np.full(20, .035))], [m], root)
def glasses(root, F, c):
    m = material('frame', c, .25, coat=.6); a = np.linspace(0, 2 * np.pi, 60); st = []
    yy = lambda x: .835 - .55 * x ** 2
    for s in (1, -1):
        x = F['ex'] + .235 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6; z = -.02 + .168 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .7
        st.append((np.stack([s * x, yy(x), z], -1), np.where(z > .05, .023, .015)))
        t = np.linspace(0, 1, 12); st.append((np.stack([s * (.555 + .25 * t ** .5), .665 - .85 * t, .06 + .02 * t], -1), np.full(12, .020)))
    x = np.linspace(-.09, .09, 9); st.append((np.stack([x, .845 + 0 * x, .045 + .02 * np.cos(x * 15)], -1), np.full(9, .019))); tubes('glasses', st, [m], root, 3)
def goggles(root, F, f, c, accent):
    m = material('gog', c, .4); z0 = .74 * F['tall']; y0 = float(front(f, np.array([.0]), np.array([z0]))[0, 1])
    def shell(p):
        q = p.copy(); q[:, 1] += .42 * q[:, 0] ** 2 + .32 * (q[:, 2] - z0); return box(q, (0, y0 + .10, z0), (.50, .19, .22), .09)
    B = ((-.75, y0 - .4, z0 - .4), (.75, y0 + .55, z0 + .4), .011); sculpt('goggles', shell, *B, m, root)
    lens = material('lens', '#1a1206', .08, coat=1, spec=1)
    def lf(p):
        q = p.copy(); q[:, 1] += .42 * q[:, 0] ** 2 + .32 * (q[:, 2] - z0); return box(q, (0, y0 + .285, z0), (.41, .025, .145), .02)
    sculpt('lens', lf, *B, lens, root)
    for s in (1, -1): sculpt('trim', (lambda s: lambda p: box(np.stack([p[:, 0], p[:, 1] + .42 * p[:, 0] ** 2 + .32 * (p[:, 2] - z0), p[:, 2]], -1), (s * .455, y0 + .27, z0), (.028, .035, .12), .012))(s), *B, material('gtrim', accent, .4, emit=.5), root)
    sculpt('gstrap', lambda p: np.maximum(np.abs(f(p) - .10) - .02, np.maximum(np.abs(p[:, 2] - z0 + .10 * (.6 - p[:, 1])) - .075, p[:, 1] - .55)), (-1.1, -1.4, .2), (1.1, .8, 1.2), .012, cloth('gstrap', '#23251f'), root)

def scarf(c, r=.60, z=-1.52, thick=.13, turns=3):
    m = cloth('scarf', c, .95, (45, .012)); f = None
    def g(p):
        x, y, zz = p.T; a = np.arctan2(x, y + .25); d = 9
        for i in range(turns):
            h = z - i * .125 + .05 * np.sin(a * 2 + i * 2.1) - .16 * np.cos(a) - .03 * i; R = r + .035 * i + .02 * np.sin(3 * a + i)
            rho = np.hypot(x, (y + .25) / 1.05) - R; e = np.hypot(rho, (zz - h) * .85) - thick * (.85 + .15 * np.sin(5 * a + i * 1.7)); d = su(d, e, .02) if i else e
        return d + .012 * np.sin(18 * (zz + .25 * a) + 4 * np.sin(2 * a))
    sculpt('scarf', g, (-1.05, -1.3, -2.3), (1.05, .95, -1.1), .0125, m)
def camo(cols, s=0):
    C = np.array([lin(c) for c in cols])
    def f(v):
        out = np.tile(C[0], (len(v), 1))
        for i, c in enumerate(C[1:]): m = smooth(.12, .16, wob(v * np.array([1, 1, 1.5], np.float32), 4.2 + i * 1.6, s + i * 3) - .1 * i); out = out * (1 - m[:, None]) + c * m[:, None]
        return out
    return f

def patch(name, f, x, z, w, h, mat, lift):
    """a rectangle of cloth sewn onto surface f; picture right is the viewer's right"""
    nx, nz = 36, 24; u, v = [a.ravel() for a in np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz))]
    q = front(f, x + (.5 - u) * w, z + (v - .5) * h); Y = q[:, 1].reshape(nz, nx)
    for _ in range(6): P_ = np.pad(Y, 1, 'edge'); Y = np.maximum(Y, (P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:]) / 4)
    q[:, 1] = Y.ravel() + lift; a = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
    o = add_mesh(name, q, np.stack([a, a + 1, a + nx + 1, a + nx], -1), mat); uv = o.data.uv_layers.new(); k = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', k)
    uv.data.foreach_set('uv', np.stack([u[k], v[k]], -1).astype(np.float32).ravel()); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .02; m.offset = 0
def picture(name, path):
    m = cloth(name, '#ffffff', .8, (120, .004)); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); return m
def honours(f, cc, x=.72, z=-2.50):
    """the country's flag over the heart, medal ribbons on the other side"""
    import os
    from PIL import Image, ImageDraw
    patch('flagback', f, -x, z, .70, .49, cloth('flagback', '#15171a'), .02); patch('flag', f, -x, z, .64, .43, picture('flag', os.path.abspath(f'flags/{cc}.png')), .045)
    im = Image.new('RGB', (330, 130), '#15171a'); d = ImageDraw.Draw(im)
    for i, cols in enumerate((('#a5322c', '#e8e4da', '#335a9c'), ('#c79a3c', '#2f6b3c', '#c79a3c'), ('#335a9c', '#c79a3c', '#a5322c'), ('#5b2a6e', '#e8e4da', '#5b2a6e'), ('#22252a', '#b5382f', '#22252a'), ('#2f6b3c', '#e8e4da', '#2f6b3c'))):
        a, b = 6 + i % 3 * 108, 6 + i // 3 * 62
        for k, c in enumerate(cols): d.rectangle([a + k * 34, b, a + k * 34 + 33, b + 55], fill=c)
    p = os.path.abspath(f'ribbons-{cc}.png'); im.save(p); patch('ribbons', f, x, z + .06, .56, .22, picture('ribbons', p), .035)
def service_cap(root, F, c, A):
    """a peaked officer's cap sized to the skull"""
    cl = cloth('capcloth', c); band = cloth('capband', A, .7); black = material('visor', '#0c0d0e', .15, coat=1); gold = material('gold', '#c79a3c', .3, metal=1)
    cy = -.15; rx = .76 * F['skull'] * F['wide'] + .075; ry = 1.0; z0 = .60 * F['tall']
    rho = lambda p, k=1.: (np.sqrt((p[:, 0] / (rx * k)) ** 2 + ((p[:, 1] - cy) / (ry * k)) ** 2) - 1) * rx
    sculpt('capband', lambda p: np.maximum(rho(p), np.abs(p[:, 2] - z0 - .15) - .16), (-1.2, -1.5, .3), (1.2, 1.2, 1.1), .013, band, root)
    def crown(p):
        h = np.clip((p[:, 2] - z0 - .28) / .34, 0, 1); lift = .13 * np.clip((p[:, 1] - cy) / ry, -1, 1)
        return smax(np.maximum(rho(p, 1 + .20 * h ** 1.3), z0 + .27 - p[:, 2]), p[:, 2] - z0 - .56 - lift + .12 * rho(p), .08)
    sculpt('capcrown', crown, (-1.5, -1.7, .7), (1.5, 1.5, 1.75), .015, cl, root)
    def visor(p):
        x, y, z = p[:, 0], p[:, 1] - cy, p[:, 2]; e = (np.sqrt((x / (rx * .90)) ** 2 + ((y - ry * .55) / (ry * .78)) ** 2) - 1) * .8; s = z - (z0 + .02 - .55 * (y - ry * .86) - .28 * x ** 2)
        return np.maximum(smax(np.abs(s) - .02, e, .02), -rho(p) - .03)
    sculpt('visor', visor, (-1.2, .1, -.2), (1.2, 1.6, 1.0), .012, black, root)
    q = np.linspace(-1.2, 1.2, 60); tubes('cord', [(np.stack([(rx + .03) * np.sin(q), cy + (ry + .03) * np.cos(q), np.full(60, z0 + .02 + k)], -1), np.full(60, .02)) for k in (0, .035)], [gold], root)
    b = np.array([0, cy + ry + .015, z0 + .19]); sculpt('badge', lambda p: ell(p, b, (.12, .04, .14)) - .012 * np.cos(9 * np.arctan2(p[:, 0], p[:, 2] - b[2])), b - .25, b + .25, .009, gold, root)
def chafiyeh(j):
    """the black and white checked scarf: wound round the neck, both ends down the chest"""
    m = cloth('chafiyeh', None, .95, (45, .010), vcol=True)
    def wound(p):
        x, y, z = p.T; a = np.arctan2(x, y + .22); d = None
        for i in range(3):
            h = -1.50 - .13 * i + .05 * np.sin(2 * a + i * 2.3) - .16 * np.cos(a); R = .56 + .05 * i + .02 * np.sin(3 * a + i * 2)
            e = np.hypot(np.hypot(x, (y + .22) / 1.05) - R, (z - h) * .85) - .135 * (.85 + .15 * np.sin(5 * a + i * 1.8)); d = e if d is None else su(d, e, .02)
        return d + .012 * np.sin(17 * (z + .24 * a) + 3 * np.sin(2 * a))
    def end(p):
        s = np.sign(p[:, 0]); x = np.abs(p[:, 0]); z = p[:, 2]; c = np.interp(-z, [1.6, 3.1], [.20, .34]); w = np.interp(-z, [1.6, 3.1], [.15, .24])
        h = .085 + .028 * np.sin(22 * (x - c) + 1.5 * np.sin(3 * z) + s); return smax(np.maximum(j(p) - h, -j(p) - .05), np.maximum(np.maximum(np.abs(x - c) - w, np.where(s > 0, -2.95, -3.2) - z), np.maximum(z + 1.68, -.1 - p[:, 1])), .03)
    def col(net):
        def f(v):
            x, y, z = v.T; u = (np.arctan2(x, y + .22) * .62 if net else x) * 10; w = z * 10; e = lambda q: np.abs((q % 1) - .5)
            k = np.maximum(smooth(.30, .36, e(u + w)), smooth(.30, .36, e(u - w)))[:, None]; return lin('#e9e5da') * (1 - k) + lin('#15161a') * k
        return f
    sculpt('chafiyeh', wound, (-1.0, -1.15, -2.2), (1.0, .85, -1.1), .0105, m, None, col(True)); sculpt('ends', end, (-.75, -.2, -3.1), (.75, 1.0, -1.6), .0105, m, None, col(False))
def tie(j, shirt, c):
    """shirt front and tie in the opening of a jacket"""
    v = lambda p: np.maximum(np.maximum(np.abs(p[:, 0]) - .30 - .34 * (p[:, 2] + 2.35), -2.95 - p[:, 2]), -.1 - p[:, 1])
    s = on(j, .022, v); sculpt('shirt', s, LO, HI, .013, cloth('shirt', shirt, .8)); sculpt('shirtcollar', collar(.47, z0=-1.95, z1=-1.36, flare=.10, open=.55, zo=-1.78, dip=.2), (-.9, -1.1, -2.0), (.9, .8, -1.1), .012, cloth('shirtcollar', shirt, .8))
    sculpt('tie', on(j, .06, lambda p: np.maximum(np.maximum(np.abs(p[:, 0]) - np.interp(-p[:, 2], [1.8, 1.95, 2.0, 3.0], [.10, .065, .06, .15]), p[:, 2] + 1.80), -p[:, 1])), (-.3, -.1, -3.1), (.3, 1.0, -1.6), .011, cloth('tie', c, .6))
    r = lambda p: np.maximum(np.maximum(np.abs(np.abs(p[:, 0]) - .42 - .36 * (p[:, 2] + 2.35)) - .13, -2.8 - p[:, 2]), np.maximum(p[:, 2] + 1.85, -.1 - p[:, 1]))
    return r

# ---------- one outfit per army ----------
def iran(F, f, root, A):
    j = jacket(folds(body(1.04)), cloth('jacket', '#66683f'), None, collar(.62, z1=-1.42, open=.75, flare=.22)); zipper(j, -1.9)
    chafiyeh(j); honours(j, 'ir', 1.0, -2.55)
def usa(F, f, root, A):
    j = jacket(folds(body(.93)), cloth('jacket', '#4b5a56'), None, collar(.50, z1=-1.32, open=.7, flare=.3, zo=-1.9)); zipper(j, -2.0)
    sculpt('lining', collar(.45, z1=-1.42, open=.4, flare=.1, zo=-1.8), (-.9, -1.2, -2.0), (.9, .8, -1.1), .013, cloth('lining', '#2b5c9c'))
    honours(j, 'us'); headset(root, F, -1, '#2a2e33', A, True, .07, top=.97)
def dress(F, root, A, cc, c, shirt, w):
    j = jacket(folds(body(w), .7), cloth('jacket', c)); r = tie(j, shirt, '#1d2420'); sculpt('lapel', on(j, .07, r), LO, HI, .013, cloth('lapel', c))
    b = material('brass', '#c79a3c', .3, metal=1)
    for z in (-2.72, -2.98): c0 = front(j, np.array([.06]), np.array([z]))[0]; sculpt('button', lambda p: ell(p, c0, (.05, .035, .05)), c0 - .08, c0 + .08, .008, b)
    honours(j, cc, .84, -2.52); service_cap(root, F, c, A)
def china(F, f, root, A): dress(F, root, '#a52a22', 'cn', '#4a5638', '#cfcaa6', 1.04)
def russia(F, f, root, A): dress(F, root, '#8f2f2f', 'ru', '#36453b', '#c9cdb8', 1.08)
def israel(F, f, root, A):
    j = jacket(folds(body(.93)), cloth('jacket', '#6f7048'), None, collar(.49, z1=-1.30, open=.6, flare=.18)); zipper(j, -1.9)
    honours(j, 'il'); headset(root, F, 1, '#2a2d2a', A, True, .07, top=1.10)
def ukraine(F, f, root, A):
    cam = camo(['#5f6b45', '#3c4a30', '#8a8259', '#26301f']); m = cloth('camo', None, vcol=True)
    j = jacket(folds(body(.92)), m, cam, collar(.50, z1=-1.34, open=.6, flare=.2)); zipper(j, -1.9)
    honours(j, 'ua', .74); goggles(root, F, f, '#2b2e2b', A)
OUTFIT = dict(iran=iran, usa=usa, china=china, russia=russia, israel=israel, ukraine=ukraine)
