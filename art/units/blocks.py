"""Building kit: crisp bevelled blocks, turned shapes, arches and rock, all in game metres (x right, y up, z towards the viewer).
Every vertex carries a colour and a surface kind; the kinds are small tiling pictures that Blender and the game share."""
import os, sys, math, time, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'commanders'))
import numpy as np, bpy
from mathutils import Vector
from kit import wob, lin, smooth, ss, su, mesh_sdf
GRAIN, BRICK, ROCK, STONE, TILE, RIB, PAVE, WOOD, CONC, ROOF = range(1, 11)
PERIOD = [1, 3, 2, 7, 4, 1.6, 2, 3, 2, 6, 2.4]
rnd = np.random.default_rng(11); F32 = np.float32
parts = []; stack = [(np.eye(3), np.zeros(3))]

def rot(ry=0, rx=0, rz=0):
    c, s = math.cos(ry), math.sin(ry); Y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); c, s = math.cos(rx), math.sin(rx); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); c, s = math.cos(rz), math.sin(rz); return Y @ X @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
@contextlib.contextmanager
def at(x=0, y=0, z=0, ry=0, rx=0, rz=0):
    R, t = stack[-1]; stack.append((R @ rot(ry, rx, rz), t + R @ np.array([x, y, z], float))); yield; stack.pop()
def emit(V, N, I, col, kind=0, var=.05):
    V, N, I = np.asarray(V, float), np.asarray(N, float), np.asarray(I, int).reshape(-1, 3)
    a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; n = np.cross(b - a, c - a); keep = np.linalg.norm(n, axis=1) > 1e-9; I, n = I[keep], n[keep]
    turn = (n * N[I].sum(1)).sum(1) < 0; I[turn] = I[turn][:, ::-1]
    R, t = stack[-1]; col = lin(col) if isinstance(col, str) else np.asarray(col); C = np.broadcast_to(col, V.shape) * (1 + var * rnd.uniform(-1, 1)); parts.append((V @ R.T + t, N @ R.T, C.copy(), np.full(len(V), kind), I))

def box(w, h, d, col, x=0, y=0, z=0, k=0, ch=.05, top=(1, 1), ry=0, rx=0, cell=1.7, var=.05, off=(0, 0)):
    """bevelled block standing on y; top = scale of the upper end, off = shift of the upper end"""
    H = np.array([w, h, d], float) / 2; ch = 0 if min(w, h, d) < .13 else ch; ch = min(ch, H.min() * .6); S = [max(1, int(math.ceil(2 * a / cell))) for a in H]; V, N, I, ids = [], [], [], {}
    for a in range(3):
        u, v = [i for i in range(3) if i != a]
        for s in (-1, 1):
            gu, gv = np.meshgrid(np.linspace(-1, 1, S[u] + 1) * (H[u] - ch), np.linspace(-1, 1, S[v] + 1) * (H[v] - ch), indexing='ij'); p = np.zeros(gu.shape + (3,)); p[..., u], p[..., v], p[..., a] = gu, gv, s * H[a]; n = np.zeros(3); n[a] = s
            id_ = np.arange(gu.size).reshape(gu.shape) + sum(map(len, V)); ids[a, s] = id_; V.append(p.reshape(-1, 3)); N.append(np.tile(n, (gu.size, 1))); q = id_[:-1, :-1].ravel(), id_[1:, :-1].ravel(), id_[1:, 1:].ravel(), id_[:-1, 1:].ravel(); I += [np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]
    if ch:
     side = lambda a, s, b, t: ids[a, s][(-1 if t > 0 else 0), :] if b == min(i for i in range(3) if i != a) else ids[a, s][:, (-1 if t > 0 else 0)]
     for a, b in ((0, 1), (0, 2), (1, 2)):
        for s in (-1, 1):
            for t in (-1, 1): p, q = side(a, s, b, t), side(b, t, a, s); I += [np.stack([p[:-1], p[1:], q[1:]], 1), np.stack([p[:-1], q[1:], q[:-1]], 1)]
     end = lambda s: 0 if s < 0 else -1
     for s in (-1, 1):
        for t in (-1, 1):
            for r in (-1, 1): I.append(np.array([[ids[0, s][end(t), end(r)], ids[1, t][end(s), end(r)], ids[2, r][end(s), end(t)]]]))
    V, N = np.concatenate(V), np.concatenate(N); V[:, 1] += h / 2; f = V[:, 1] / h
    for i, e in ((0, 0), (2, 1)):
        m = N[:, i] != 0; N[m, 1] += (1 - top[e]) * H[i] / h - 0; V[:, i] = V[:, i] * (1 + (top[e] - 1) * f) + off[e] * f
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    with at(x, y, z, ry, rx): emit(V, N, np.concatenate(I), col, k, var)

def turn(prof, col, x=0, y=0, z=0, n=14, k=0, round_=False, ry=0, rx=0, rz=0, var=.04):
    """shape turned on a lathe: prof = [(radius, height)]"""
    P = np.array(prof, float); a = np.arange(n + 1) / n * 2 * np.pi; c, s = np.cos(a), np.sin(a); V, N, I, o = [], [], [], 0
    T = np.gradient(P, axis=0) if round_ else None
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]
        for j in (i, i + 1):
            t = T[j] if round_ else d; m = np.array([t[1], -t[0]]) / (np.linalg.norm(t) + 1e-9); V.append(np.stack([P[j, 0] * c, np.full(n + 1, P[j, 1]), P[j, 0] * s], 1)); N.append(np.stack([m[0] * c, np.full(n + 1, m[1]), m[0] * s], 1))
        q = np.arange(n); I += [np.stack([q + o, q + 1 + o, q + n + 2 + o], 1), np.stack([q + o, q + n + 2 + o, q + n + 1 + o], 1)]; o += 2 * (n + 1)
    with at(x, y, z, ry, rx, rz): emit(np.concatenate(V), np.concatenate(N), np.concatenate(I), col, k, var)
def drum(r, h, col, x=0, y=0, z=0, n=14, c=.06, **o): turn([(0, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (0, h)], col, x, y, z, n, **o)
def ball(r, col, x, y, z, n=16, squash=1, **o): t = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1); turn(np.stack([r * np.cos(t), r * squash * np.sin(t)], 1), col, x, y, z, n, round_=True, **o)

def sweep(pts, prof, col, k=0, up=(0, 0, 1), closed=False, smoothed=True, var=.04):
    """a section (list of (a, b)) carried along a line; a = sideways, b = along `up`"""
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; U = np.array(up, float); A = np.cross(T, U); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9; B = np.cross(A, T); Q = np.array(prof, float); m = len(Q); V, N, I, o = [], [], [], 0
    for i in range(m):
        a, b = Q[i], Q[(i + 1) % m]; e = b - a; n = np.array([e[1], -e[0]]); n /= np.linalg.norm(n) + 1e-9; mid = (a + b) / 2 - Q.mean(0); n = n if n @ mid >= 0 else -n; na = nb = n
        if smoothed: na, nb = a - Q.mean(0), b - Q.mean(0)
        for q, nn in ((a, na), (b, nb)): V.append(P + A * q[0] + B * q[1]); v = A * nn[0] + B * nn[1]; N.append(v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9))
        r = np.arange(len(P) - 1); L = len(P); I += [np.stack([r + o, r + 1 + o, r + L + 1 + o], 1), np.stack([r + o, r + L + 1 + o, r + L + o], 1)]; o += 2 * L
    for e, s in ((0, -1), (-1, 1)): V.append(P[e] + np.outer(Q[:, 0], A[e]) + np.outer(Q[:, 1], B[e])); N.append(np.tile(T[e] * s, (m, 1))); I.append(np.array([[o, o + i, o + i + 1] for i in range(1, m - 1)])); o += m
    emit(np.concatenate(V), np.concatenate(N), np.concatenate(I), col, k, var)
ring = lambda r, n: [(r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n)) for i in range(n)]
rect = lambda w, h: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
def rod(p, q, r, col, n=6, k=0): d = np.array(q, float) - p; sweep([p, q], ring(r, n), col, k, up=(0, 0, 1) if abs(d[2]) < .9 * np.linalg.norm(d) else (0, 1, 0))
def pipe(pts, r, col, n=8, bend=.35):
    P = [np.array(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); s, e = b + u * bend, b + v * bend; out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, 5)]
    out.append(P[-1]); sweep(out, ring(r, n), col, up=(.13, .31, .94))

def arch(a, spring, rise, n=22):
    """outline of a Persian pointed arch, from the left foot to the right one"""
    x = -np.cos(np.linspace(0, np.pi, n)); u = np.abs(x); y = spring + rise * (.80 * np.sqrt(np.maximum(1 - u * u, 0)) + .20 * (1 - u)); return np.concatenate([[[-a, 0], [-a, spring / 2]], np.stack([a * x, y], 1), [[a, spring / 2], [a, 0]]])
def archwall(w, h, a, spring, rise, d, col, x, y, z, k=0, soffit=None, n=22, sk=0):
    """wall with an arched opening; z is its front"""
    A = arch(a, spring, rise, n); top = A[2:-2]; V, N, I = [], [], []
    rows = 4
    for zz, s in ((0, 1), (-d, -1)):
        o = sum(map(len, V)); g = np.stack([np.stack([top[:, 0], top[:, 1] + (h - top[:, 1]) * t, np.full(len(top), zz)], 1) for t in np.linspace(0, 1, rows + 1)]); V.append(g.reshape(-1, 3)); N.append(np.tile([0, 0, s], (g.size // 3, 1))); L = len(top)
        for r in range(rows): q = np.arange(L - 1) + r * L + o; I += [np.stack([q, q + 1, q + L + 1], 1), np.stack([q, q + L + 1, q + L], 1)]
    with at(x, y, z):
        emit(np.concatenate(V), np.concatenate(N), np.concatenate(I), col, k); t = np.gradient(A, axis=0); nn = np.stack([t[:, 1], -t[:, 0], 0 * t[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); L = len(A); ds = np.linspace(0, -d, max(2, int(d / 1.2) + 2)); q = np.concatenate([np.arange(L - 1) + r * L for r in range(len(ds) - 1)])
        emit(np.concatenate([np.c_[A, np.full(L, s)] for s in ds]), np.tile(nn, (len(ds), 1)), np.concatenate([np.stack([q, q + 1, q + L + 1], 1), np.stack([q, q + L + 1, q + L], 1)]), soffit or col, sk or k)
        if w / 2 > a + .03:
            for s in (-1, 1): box(w / 2 - a - .012, h, d - .004, col, s * (w / 2 + a + .012) / 2, 0, -d / 2, k, ch=.02, cell=1.4, var=0)
def sheet(f, nu, nv, col, k=0, var=0):
    """free surface f(u, v) -> point, facing +z"""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = f(u, v); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True); i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); emit(P.reshape(-1, 3), n.reshape(-1, 3), np.concatenate([np.stack([i, i + 1, i + nu + 1], 1), np.stack([i, i + nu + 1, i + nu], 1)]), col, k, var); return parts[-1]

# ---------- small things that every base has ----------
def bags(x0, z0, x1, z1, rows=3, y=0, col='#b39a6c'):
    L = math.hypot(x1 - x0, z1 - z0); a = -math.atan2(z1 - z0, x1 - x0); n = max(1, round(L / .72))
    with at(x0, y, z0, a):
        for r in range(rows):
            for i in range(n - r % 2): box(.76, .30, .46, col, (i + .5 + (r % 2) * .5) * L / n, r * .25, rnd.normal(0, .03), GRAIN, ch=.13, ry=rnd.normal(0, .06), var=.12)
def crate(s, x, y, z, ry=0, col='#6f6a42'):
    with at(x, y, z, ry):
        box(s * 1.5, s * .8, s, col, k=GRAIN, ch=.03, y=.06)
        for i in (-1, 1): box(.09, s * .8 + .06, s + .08, '#4b472c', i * s * .5, .04, 0); box(s * 1.55, .10, .10, '#54502f', 0, s * .72, i * s * .5)
def barrel(x, y, z, col): turn([(0, 0), (.30, 0), (.31, .05), (.29, .08), (.29, .32), (.31, .34), (.31, .38), (.29, .40), (.29, .66), (.31, .68), (.31, .72), (.29, .74), (.29, .94), (.31, .97), (.29, 1.0), (.27, .96), (0, .96)], col, x, y, z, 12, k=GRAIN, var=.12)
def aircon(x, y, z, ry=0):
    with at(x, y, z, ry):
        box(1.5, .95, 1.1, '#c9c5b6', y=.12, k=GRAIN)
        for i in range(6): box(1.2, .05, .06, '#8f8c80', 0, .28 + i * .12, .55, ch=.01)
        turn([(.44, 0), (.44, .10), (.38, .10), (.38, .02), (0, .02)], '#6a6b66', 0, 1.07, 0, 14); [box(.70, .02, .10, '#2c2d2b', 0, 1.10, 0, ry=i * 1.05, ch=.005) for i in range(3)]
        for i in (-1, 1): box(.12, .14, 1.1, '#4a4b48', i * .55, 0, 0)
def lamp(x, y, z, h=4.6, ry=0):
    with at(x, y, z, ry): drum(.16, .25, '#4a4d4a', n=8); rod((0, 0, 0), (0, h, 0), .055, '#4a4d4a'); rod((0, h - .05, 0), (0, h + .15, .8), .045, '#4a4d4a'); box(.42, .10, .30, '#3a3c3a', 0, h + .10, .9); box(.34, .03, .22, '#fff1c4', 0, h + .08, .9)
def ladder(x, y0, y1, z, ry=0):
    with at(x, 0, z, ry):
        for s in (-.22, .22): rod((s, y0, 0), (s, y1, 0), .035, '#6b6f6c')
        for i in range(int((y1 - y0) / .35)): rod((-.22, y0 + .2 + i * .35, 0), (.22, y0 + .2 + i * .35, 0), .025, '#6b6f6c', 5)
def rail(pts, h=.95, col='#8a8d86'):
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a) / 1.3))
        for i in range(n + 1): p = a + (b - a) * i / n; rod(p, p + [0, h, 0], .035, col, 5)
        for f in (1, .55): rod(a + [0, h * f, 0], b + [0, h * f, 0], .03, col, 5)
def mast(x, y, z, h, w=.9, col='#b9bbb2'):
    """lattice mast, red and white"""
    n = max(3, round(h / 1.0)); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; W = lambda t: w / 2 * (1 - .72 * t)
    for i in range(n):
        a, b = i / n, (i + 1) / n; K = '#b03a2a' if (i // 2) % 2 else col
        for j in range(4):
            p, q = c[j], c[(j + 1) % 4]; f = lambda e, t: (x + e[0] * W(t), y + h * t, z + e[1] * W(t)); rod(f(p, a), f(p, b), .045, K, 5); rod(f(p, a), f(q, b), .025, K, 4); rod(f(p, b), f(q, b), .025, K, 4)
    rod((x, y + h, z), (x, y + h + 2.2, z), .03, '#d8d8d0', 5); ball(.11, '#ff4a35', x, y + h + 2.25, z, 8)
    for t, a in ((.80, .3), (.62, 2.2), (.90, 3.9)): r = W(t) + .25; turn([(0, 0), (.30, .04), (.38, .16), (.34, .18), (0, .10)], '#e4e2d8', x + math.sin(a) * r, y + h * t, z + math.cos(a) * r, 12, ry=a, rx=math.pi / 2)
def dish(r, x, y, z, ry=0, tilt=.8):
    with at(x, y, z, ry):
        turn([(.42 * r, 0), (.16 * r, .55 * r), (.14 * r, .9 * r)], '#5d625f', n=10)
        with at(0, .95 * r, 0, 0, tilt):
            t = np.linspace(0, 1, 7); turn(np.concatenate([np.stack([r * t, .30 * r * t * t], 1), [[r * 1.02, .33 * r]], np.stack([r * t, .30 * r * t * t + .07 * r], 1)[::-1]]), '#dcd8c9', n=24, k=0)
            for i in range(3): a = i * 2.1; rod((r * .8 * math.cos(a), .2 * r, r * .8 * math.sin(a)), (0, .85 * r, 0), .03, '#6b6f6c', 5)
            drum(.10 * r, .22 * r, '#4b4f4d', y=.76 * r, n=8, c=.01)

def rock(f, lo, hi, vox, tris, color, kind=ROCK):
    """boulder from a distance field f(p), p in game metres; thinned out by Blender"""
    v, fc = mesh_sdf(f, lo, hi, vox); me = bpy.data.meshes.new('r'); me.from_pydata(v.tolist(), [], fc.tolist()); o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / len(fc); m.use_collapse_triangulate = True; bpy.context.view_layer.update()
    lo_ = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.array([q.co[:] for q in lo_.vertices]); I = np.array([p.vertices[:] for p in lo_.polygons]); bpy.data.objects.remove(o); e = .12
    g = np.stack([f((V + d).astype(F32)) - f((V - d).astype(F32)) for d in np.eye(3) * e], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; emit(V, g, I, '#ffffff', kind, 0); p = parts[-1]; p[2][:] = color(V.astype(F32), g)

# ---------- surface pictures ----------
def patterns(path, n=256):
    from PIL import Image
    r = np.random.default_rng(5); yy, xx = np.mgrid[0:n, 0:n] / n; yy = 1 - yy
    def noise(beta, lo=1): f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * f ** -beta * (f >= lo)).real; return a / a.std()
    g = noise(1.0, 3); fine = noise(.3, 8); out = [np.ones((n, n, 3)), None] ; C = lambda h: lin(h)
    out[1] = (1 + .055 * g + .035 * fine)[..., None] * np.ones(3)
    def blocks(rows, cols, gap, tone, mortar, edge):
        ry = yy * rows; i = np.floor(ry).astype(int); cx = xx * cols + (i % 2) * .5; j = np.floor(cx).astype(int) % cols; fy, fx = ry % 1, cx % 1; wx, wy = n / cols, n / rows; ex, ey = np.minimum(fx, 1 - fx) * wx, np.minimum(fy, 1 - fy) * wy; wob_ = .6 * noise(1.2, 4); e = np.minimum(ex, ey) + wob_; T = 1 + tone * r.uniform(-1, 1, (rows, cols)); hue = r.uniform(-1, 1, (rows, cols)); a = T[i % rows, j]
        a = a + edge * ((1 - fy) * wy + wob_ < gap + 2.2) - edge * 1.1 * (fy * wy + wob_ < gap + 2.2); a = a * (1 + .05 * g + .06 * fine); m = np.clip((gap + .7 - e) / 1.2, 0, 1)[..., None]; c = np.stack([a * (1 + .05 * hue[i % rows, j]), a, a * (1 - .06 * hue[i % rows, j])], -1); return c * (1 - m) + np.array(mortar) * (1 + .06 * fine)[..., None] * m
    out.append(blocks(8, 4, 1.7, .20, (.98, 1.05, 1.12), .13))
    ridge = 1 - np.abs(noise(1.7, 2)); out.append(np.clip(1.02 + .16 * noise(1.5, 2) + .06 * fine - .55 * np.clip(ridge - .93, 0, 1) * 9, .35, 1.6)[..., None] * np.ones(3))
    out.append(blocks(4, 2, 1.3, .07, (.60, .56, .50), .10))
    s = 2; u, v = (xx * s) % 1 - .5, (yy * s) % 1 - .5; q = np.minimum(np.maximum(abs(u), abs(v)), (abs(u) + abs(v)) * .7071); u2, v2 = (xx * s + .5) % 1 - .5, (yy * s + .5) % 1 - .5; q2 = np.minimum(np.maximum(abs(u2), abs(v2)), (abs(u2) + abs(v2)) * .7071)
    t = np.tile(C('#1b4b9b'), (n, n, 1)); soft = lambda d, w=.010: np.clip(d / w, 0, 1)[..., None]
    def lay(d, col): nonlocal t; m = soft(d); t = t * (1 - m) + C(col) * m
    lay(.355 - q, '#e6dcc0'); lay(.325 - q, '#17a2a4'); lay(.215 - q, '#e6dcc0'); lay(.190 - q, '#1b3f86'); lay(.090 - np.hypot(u, v), '#e9b43c'); lay(.150 - q2, '#e6dcc0'); lay(.120 - q2, '#c9772c')
    gl = np.minimum(np.abs(u), np.abs(v)) < .006; t = t * (1 + .10 * noise(.8, 3))[..., None] * np.where(gl, .72, 1)[..., None]; out.append(t * 1.25)
    w = (xx * 8) % 1; a = 1 + .22 * np.sin(w * 2 * np.pi) - .30 * (w < .10); st = np.repeat(noise(.9, 3)[:1], n, 0); out.append(np.clip(a * (1 + .05 * st + .05 * g), .4, 1.7)[..., None] * np.array([1, .985, .96]))
    b = blocks(3, 3, 1.2, .06, (.66, .62, .55), .05); out.append(b)
    # planks, cast concrete with the marks of its boards, roof tiles
    j = np.floor(xx * 9).astype(int) % 9; e = np.abs((xx * 9) % 1 - .5); st = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-(np.fft.fftfreq(n)[:, None] * n / 5) ** 2)).real; st /= st.std(); out.append((np.clip((1 + .20 * r.uniform(-1, 1, 9)[j] + .10 * st + .04 * fine), .4, 1.8) * np.where(e > .455, .45, 1))[..., None] * np.ones(3))
    a = 1 + .075 * noise(1.5, 1) + .035 * fine; ln = np.minimum(np.abs((xx * 2) % 1 - .5), np.abs((yy * 4 + .5) % 1 - .5) / 2); a = a * np.where(ln < .006, .66, 1); hx, hy = (xx * 4) % 1 - .5, (yy * 8) % 1 - .5; a = a * np.where(np.hypot(hx / 2, hy / 4 * 1) < .02, .6, 1); drip = noise(1.0, 3)[:1]; a = a * (1 - .07 * np.clip(np.repeat(drip, n, 0), 0, 2) * (yy * 4 % 1)); out.append(np.clip(a, .4, 1.7)[..., None] * np.ones(3))
    u = (xx * 8) % 1; v = (yy * 6) % 1; T = 1 + .12 * r.uniform(-1, 1, (6, 8)); a = T[np.floor(yy * 6).astype(int) % 6, np.floor(xx * 8).astype(int) % 8] * (.62 + .55 * np.sin(u * np.pi)) * np.where(v < .10, .60, 1) * (1 + .06 * (v - .5)) + .04 * fine; out.append(np.clip(a, .3, 1.7)[..., None] * np.ones(3))
    im = np.concatenate([np.clip(np.sqrt(np.clip(o, 0, 2) / 2), 0, 1) for o in out]); Image.fromarray(np.round(im * 255).astype(np.uint8)).save(path, quality=92, method=6); Image.fromarray(np.round(im * 255).astype(np.uint8)).save('patterns.png')

# ---------- finishing: dust, shadows in the corners, the game file, a scene for the pictures ----------
def finish(out, name, dust='#b1976a', rays=48, reach=3.2, rise=2.2):
    ground = dust is not None; dust = dust or '#8a8270'
    V, N, C, K, I = [], [], [], [], []; o = 0; parts.sort(key=lambda q: -np.linalg.norm(np.ptp(q[0], axis=0)))  # small pieces last: the game leaves them out from afar
    for v, n, c, k, i in parts: V.append(v); N.append(n); C.append(c); K.append(k); I.append(i + o); o += len(v)
    V, N, C, K, I = map(np.concatenate, (V, N, C, K, I)); from mathutils.bvhtree import BVHTree; g = len(V); low = 0 if ground else -50; W = np.concatenate([V, [[-60, low, -60], [60, low, -60], [60, low, 60], [-60, low, 60]]]); tree = BVHTree.FromPolygons(W.tolist(), I.tolist() + [[g, g + 1, g + 2], [g, g + 2, g + 3]]); D = rnd.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); ao = np.ones(g)
    _, first, inv = np.unique(np.round(np.c_[V, N], 2), axis=0, return_index=True, return_inverse=True); val = np.empty(len(first))
    for j, k in enumerate(first):
        n = N[k]; dd = D * np.sign(D @ n)[:, None]; cs = dd @ n; p = Vector(V[k] + n * .05); hit = 0.
        for d, c in zip(dd.tolist(), cs.tolist()):
            r = tree.ray_cast(p, d, reach)
            if r[0] is not None: hit += c * (1 - r[3] / reach)
        val[j] = 1 - hit / cs.sum()
    ao = val[inv.ravel()]; P = V.astype(F32); m = np.clip(.55 * smooth(rise, 0, V[:, 1] + .5 * wob(P, .6)) + .35 * np.clip(N[:, 1], 0, 1) * smooth(.0, .8, wob(P, .5, 3) + .4), 0, .7)[:, None] * ((K != TILE) & (K != 0))[:, None] * (1 if ground else .25)
    C = np.clip(C * (1 + .05 * wob(P, .35, 7))[:, None] * (1 - m) + np.where(K[:, None] > 10, lin('#e6d6b4'), lin(dust)) * m, 0, 1); C = np.clip(C * (.34 + .72 * ao)[:, None], 0, 1)
    def seen(t): # a face with buried corners may still show its middle
        for w in [(i + .15, j + .15, 9.15 - i - j) for i in range(10) for j in range(10 - i)]:
            w = np.array(w) / sum(w); n = N[t].sum(0); n /= np.linalg.norm(n); p = Vector(w @ V[t] + n * .03)
            if any(tree.ray_cast(p, d, reach)[0] is None for d in (D * np.sign(D @ n)[:, None])[:24].tolist()): return True
        return False
    keep = ao[I].max(1) > .03; keep[~keep] = [seen(t) for t in I[~keep]]; I = I[keep]; used, I = np.unique(I, return_inverse=True); I = I.reshape(-1, 3); V, N, C, K = V[used], N[used], C[used], K[used]; g = len(V)   # nobody sees what is buried
    assert g < 65536, g; lo, s = V.min(0), np.ptp(V, axis=0)
    with open(f'{out}/{name}.bin', 'wb') as fh:
        fh.write(np.array([g | 1 << 31, len(I)], np.uint32).tobytes()); fh.write(np.r_[lo, s].astype(F32).tobytes()); fh.write(np.round((V - lo) / s * 65535).astype(np.uint16).tobytes()); fh.write(I.astype(np.uint16).tobytes()); fh.write(np.round(N * 127).astype(np.int8).tobytes()); fh.write(np.round(C ** (1 / 2.2) * 255).astype(np.uint8).tobytes()); fh.write(K.astype(np.uint8).tobytes())
    w = V[V[:, 1] < 3]; print('GAME', g, 'vertices', len(I), 'triangles', 'low part', np.abs(w).max(0).round(2), 'top', V[:, 1].max().round(1), flush=True)
    me = bpy.data.meshes.new(name); me.from_pydata(np.c_[V[:, 0], -V[:, 2], V[:, 1]].tolist(), [], I.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.polygons.foreach_set('material_index', K[I[:, 0]].astype(np.int32)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(g)].astype(F32).ravel())
    ax = np.abs(N[I].sum(1)).argmax(1); idx = np.empty(len(I) * 3, np.int32); me.loops.foreach_get('vertex_index', idx); L = V[idx]; ax = np.repeat(ax, 3); per = np.array(PERIOD)[K[idx]]; U = np.where(ax == 0, L[:, 2], L[:, 0]) / per; W2 = np.where(ax == 1, L[:, 2], L[:, 1]) / per; uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', np.c_[U, W2].astype(F32).ravel())
    me.normals_split_custom_set_from_vertices(np.c_[N[:, 0], -N[:, 2], N[:, 1]].tolist()); from PIL import Image; sheet_ = Image.open('patterns.png')
    for k in range(len(PERIOD)):
        if f'k{k}' in bpy.data.materials: me.materials.append(bpy.data.materials[f'k{k}']); continue
        p = os.path.abspath(f'pat{k}.png'); sheet_.crop((0, 256 * k, 256, 256 * k + 256)).save(p); M = bpy.data.materials.new(f'k{k}'); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .25 if k == TILE else .5 if k == RIB else .88; b.inputs['Specular IOR Level'].default_value = .5 if k in (TILE, RIB) else .25
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; nt.links.new(t.outputs[0], q.inputs[0]); nt.links.new(t.outputs[0], q.inputs[1]); c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Col'; z = nt.nodes.new('ShaderNodeVectorMath'); z.operation = 'MULTIPLY'; nt.links.new(q.outputs[0], z.inputs[0]); nt.links.new(c.outputs[0], z.inputs[1]); y = nt.nodes.new('ShaderNodeVectorMath'); y.operation = 'SCALE'; y.inputs['Scale'].default_value = 2; nt.links.new(z.outputs[0], y.inputs[0]); nt.links.new((y if k else c).outputs[0], b.inputs['Base Color'])
        if k in (BRICK, ROCK, STONE, RIB, PAVE, WOOD, CONC, ROOF): u = nt.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = .05 if k != ROCK else .25; u.inputs['Strength'].default_value = .7; nt.links.new(t.outputs[0], u.inputs['Height']); nt.links.new(u.outputs[0], b.inputs['Normal'])
        me.materials.append(M)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def studio():
    S = bpy.context.scene; w = bpy.data.worlds.new('w'); w.use_nodes = True; S.world = w; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.44, .55, .70, 1); b.inputs[1].default_value = .8
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.4; l.angle = .02; l.color = (1, .87, .70); o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = (math.radians(50), 0, math.radians(-38))
    n = 200; g = np.linspace(-110, 110, n); x, y = [a.ravel() for a in np.meshgrid(g, g)]; p = np.stack([x, 0 * x, y], 1).astype(F32); z = -.12 + .5 * wob(p, .08) * smooth(16, 30, np.hypot(x, y)); j = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); me = bpy.data.meshes.new('land'); me.from_pydata(np.c_[x, y, z].tolist(), [], np.stack([j, j + 1, j + n + 1, j + n], 1).tolist()); m = bpy.data.materials.new('land'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin('#b8965f'), 1); b.inputs['Roughness'].default_value = 1; t = m.node_tree.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.4; t.inputs['Detail'].default_value = 8; c = m.node_tree.nodes.new('ShaderNodeTexCoord'); m.node_tree.links.new(c.outputs['Object'], t.inputs['Vector']); u = m.node_tree.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = .25; m.node_tree.links.new(t.outputs[0], u.inputs['Height']); m.node_tree.links.new(u.outputs[0], b.inputs['Normal']); me.materials.append(m); S.collection.objects.link(bpy.data.objects.new('land', me))
def shot(path, eye, look, lens, w, h, samples=48):
    S = bpy.context.scene; B = lambda p: Vector((p[0], -p[2], p[1])); c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 500; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); o.location = B(eye); o.rotation_euler = (B(look) - B(eye)).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.render.resolution_x, S.render.resolution_y = w, h; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.filepath = os.path.abspath(path); t = time.time(); bpy.ops.render.render(write_still=True); print('STEP', os.path.basename(path), round(time.time() - t, 1), flush=True)
