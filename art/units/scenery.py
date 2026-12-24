"""Everything that stands on the maps: oil wells, trees, rocks, houses, and the pictures of the ground.
python art/units/scenery.py out group"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); out_, group = sys.argv[1], sys.argv[2]; sys.argv = [sys.argv[0], out_, 'iran']
exec(open(os.path.join(HERE, 'bases.py'), encoding='utf8').read().split('\ntypes =')[0])
FRAME = '#5b4a38'; two = (-1, 1); GL, DK = '#2d5a80', '#1f1c1a'
IRON, RUST, ORANGE = '#4d575b', '#8f4a2c', '#c4602a'
def R0(seed): blocks.rnd = globals()['rnd'] = np.random.default_rng(seed)

# ---------- plants ----------
def leaves(c, r, n, cols, size=.55, squash=.8, core=True):
    """a clump: a dark heart and many leaves that lie on it"""
    c = np.array(c, float)
    if core: ball(r * .86, shade(cols[0], .55), *c, 8, squash, k=0)
    d = rnd.normal(size=(n, 3)); d[:, 1] = np.abs(d[:, 1]) * 1.1 - .35; d /= np.linalg.norm(d, axis=1, keepdims=True)
    for q in d:
        p = c + q * r * [1, squash, 1] * rnd.uniform(.86, 1.12); nn = q + rnd.normal(0, .35, 3) + [0, .35, 0]; nn /= np.linalg.norm(nn); a = np.cross(nn, rnd.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(nn, a); s = 1.5 * size * rnd.uniform(.75, 1.25)
        V = [p - a * s, p + b * s * .8, p + a * s, p - b * s * .8]; N = np.tile(q * .7 + nn * .3, (4, 1)); emit(V, N / np.linalg.norm(N, axis=1, keepdims=True), [[0, 1, 2], [0, 2, 3]], shade(cols[rnd.integers(len(cols))], rnd.uniform(.8, 1.2)), 0, .06)
def trunk(pts, r0, r1, col, n=7, k=WOOD):
    P = [np.array(p, float) for p in pts]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        f = lambda t: r0 + (r1 - r0) * t; u = (b - a) / np.linalg.norm(b - a); s = np.cross(u, [.3, .1, 1]); s /= np.linalg.norm(s); w = np.cross(u, s); t = np.arange(n + 1) / n * 2 * pi; D_ = np.outer(np.cos(t), s) + np.outer(np.sin(t), w); q = np.arange(n); m = len(P) - 1
        emit(np.r_[a + D_ * f(i / m), b + D_ * f((i + 1) / m)], np.r_[D_, D_], np.r_[np.c_[q, q + 1, q + n + 2], np.c_[q, q + n + 2, q + n + 1]], col, k)
def broad(cols, bark, tall, blobs, n, size):
    trunk([(0, -.4, 0), (.08, 1.1 * tall, .05), (0, 2.6 * tall, 0), (.1, 3.8 * tall, 0)], .34, .14, bark)
    for a in (.4, 2.5, 4.5): trunk([(0, 1.9 * tall, 0), (math.cos(a) * 1.1, 3 * tall, math.sin(a) * 1.1)], .13, .06, bark, 5)
    for x, y, z, r in blobs: leaves((x, y * tall, z), r, n, cols, size)
def oak(): broad(['#4c7030', '#5f8538', '#6f9440', '#41622a'], '#6a5540', 1, [(0, 3.9, 0, 1.75), (1.25, 3.2, .5, 1.25), (-1.1, 3.3, .7, 1.25), (-.3, 3.2, -1.25, 1.2), (.3, 5, .1, 1.1)], 46, .52)
def birch():
    broad(['#8c9c3c', '#a5ab48', '#768a36', '#b6b04e'], '#d6d2c4', 1.15, [(0, 3.9, 0, 1.4), (.8, 3.1, .4, 1), (-.75, 3.2, .4, 1), (0, 4.9, -.1, .95), (0, 3, -.9, .9)], 40, .42)
    for i in range(6): bx(.2, .05, .04, '#3a3630', rnd.uniform(-.1, .1), .5 + i * .4, .3 - i * .012, k=0, ch=0)
def acacia():
    trunk([(0, -.4, 0), (.15, 1, .1), (.1, 1.9, 0)], .3, .2, '#75593c')
    for x, z, y in ((1.2, .3, 3.5), (-1.2, .5, 3.7), (.1, -1.1, 4), (.2, 1.1, 3.6)): trunk([(.1, 1.8, 0), (x * .5, 2.7, z * .5), (x, y, z)], .15, .05, '#75593c', 5)
    for x, y, z, r in ((1.2, 3.8, .3, 1.45), (-1.25, 4, .5, 1.4), (.1, 4.3, -1.1, 1.35), (.2, 3.9, 1.2, 1.2)): leaves((x, y, z), r, 46, ['#7f8a40', '#6b7834', '#929b50', '#5e6c30'], .42, .34)
def needles(cols, layers, jag):
    trunk([(0, -.4, 0), (0, 2, 0), (0, 6.6, 0)], .3, .05, '#58432f', 6)
    for i in range(layers):
        t = i / (layers - 1); y = 1.5 + 5.3 * t; r = 2.25 * (1 - t) ** .85 + .32; m = max(6, round(12 - 5 * t)); turn([(r * .72, y - .25), (.05, y + 1.05)], shade(cols[0], .5), n=8, k=0)
        for j in range(m):
            a = (j + .5 * (i % 2) + rnd.uniform(-.2, .2)) * 2 * pi / m; q = r * rnd.uniform(.85, 1.15); u = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-u[2], 0, u[0]]) * q * jag; up = np.array([0, 1., 0]); c = shade(cols[rnd.integers(len(cols))], rnd.uniform(.8, 1.2)); e = y - .42 * q * rnd.uniform(.8, 1.2)
            A_, B_, C_, D_ = u * .06 + up * (y + .8), u * q * .6 + s + up * (e + .3), u * q + up * e, u * q * .6 - s + up * (e + .3); M_ = u * q * .6 + up * (e + .5); n0 = u * .6 + up; V = [A_, B_, M_, C_, D_]; N = np.array([n0, n0 + s / q * 2, n0, n0, n0 - s / q * 2]); emit(V, N / np.linalg.norm(N, axis=1, keepdims=True), [[0, 1, 2], [1, 3, 2], [2, 3, 4], [0, 2, 4]], c, 0, .08)
def pine(): needles(['#2f5434', '#3d6a40', '#28482e', '#4a7646'], 9, .30)
def fir(): needles(['#35564a', '#446a59', '#2c483f', '#4f7763'], 9, .26)
def palm():
    P = [np.array([.05 * i * i * .5, -.3 + i * .82, 0]) for i in range(9)]
    for i, (a, b) in enumerate(zip(P, P[1:])): turn([(.27 - i * .012, 0), (.33 - i * .014, .5), (.24 - i * .012, .84)], ('#8d7049', '#7d6140')[i % 2], *a, 8, k=WOOD, rz=-math.atan2(b[0] - a[0], b[1] - a[1]))
    top = P[-1] + [0, .1, 0]; ball(.34, '#7a6238', *top, 8, k=0)
    for i in range(13):
        a = i * 2.4; lift = 1.15 - i * .09; L = rnd.uniform(3, 3.6); u = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-u[2], 0, u[0]]); t = np.linspace(0, 1, 8); C_ = top + u * (L * (t - .12 * t * t))[:, None] + np.array([0, 1, 0]) * (lift * 1.5 * t - 2.0 * t * t)[:, None]; col = shade(('#5f8234', '#4f7230', '#6e9040', '#55782f')[i % 4], rnd.uniform(.85, 1.15)); w = .10 * (1 - t * .8)
        V = np.r_[C_ - s * w[:, None], C_ + s * w[:, None]]; q = np.arange(7); emit(V, np.tile([0, 1., 0], (16, 1)), np.r_[np.c_[q, q + 1, q + 9], np.c_[q, q + 9, q + 8]], shade(col, 1.15), 0)
        for j in range(11):
            f = .12 + .085 * j; p = np.array([np.interp(f, t, C_[:, e]) for e in range(3)]); l = 1.05 * math.sin(pi * min(1, .25 + f * .72)) ** .8
            for z in two: tip = p + s * z * l + u * l * .55 - np.array([0, .34 * l, 0]); n = np.array([0, 1, 0]) + s * z * .5; emit([p - u * .11, p + u * .15, tip], np.tile(n / np.linalg.norm(n), (3, 1)), [[0, 1, 2]], shade(col, rnd.uniform(.85, 1.15)), 0, .05)
    for i in range(9): a = i * .7; ball(.12, '#a2602a', top[0] + math.cos(a) * .4, top[1] - .35 - (i % 3) * .14, math.sin(a) * .4, 5, k=0)
def cactus():
    def arm(pts, r):
        n = 14; P = [np.array(p, float) for p in pts]; prof = [(r * (1 + .2 * (-1) ** i) * math.cos(i * 2 * pi / n), r * (1 + .2 * (-1) ** i) * math.sin(i * 2 * pi / n)) for i in range(n)]; sweep(P, prof, '#5f8042', 0, up=(.1, .2, 1)); ball(r * 1.02, '#6d8f4c', *P[-1], 8, .8, k=0)
    arm([(0, -.3, 0), (0, 1.8, 0), (0, 3.6, 0)], .36); arm([(.2, 1.4, 0), (.8, 1.5, 0), (1, 1.9, 0), (1, 2.9, 0)], .21); arm([(-.2, 1.9, 0), (-.65, 2, 0), (-.82, 2.3, .05), (-.82, 3.1, .05)], .19)
    for i in range(5): ball(.09, '#c9577a', math.cos(i * 1.3) * .2, 3.85, math.sin(i * 1.3) * .2, 5, k=0)
def snag():
    b = '#7a6a5a'; trunk([(0, -.4, 0), (.1, 1.2, .05), (0, 2.4, .1), (.2, 3.7, 0)], .3, .05, b, 7)
    for h, a, l in ((1.7, .3, 1.5), (2.1, 2.5, 1.4), (2.5, 4.4, 1.2), (3, 1.4, .9), (3.1, 3.6, .8)):
        p = np.array([.03, h, .06]); u = np.array([math.cos(a), .75, math.sin(a)]); q = p + u * l * .6; trunk([p, q, q + u * l * .45 + [0, .25, 0]], .1, .025, b, 5); v = np.array([math.cos(a + .9), .5, math.sin(a + .9)]); trunk([q, q + v * l * .5], .05, .015, b, 4)
def bush():
    for x, z, r in ((0, 0, .72), (.65, .3, .5), (-.4, .5, .46)): leaves((x, r * .55, z), r, 26, ['#c9c9c9', '#e8e8e8', '#a8a8a8'], .3, .8)
def tuft():
    for i in range(20):
        a = i * 2.4; r = .05 + .34 * (i / 20) ** .6; p = np.array([math.cos(a) * r, -.05, math.sin(a) * r]); l = rnd.uniform(.6, 1.15); u = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-u[2], 0, u[0]]) * .04; n = u * .4 + [0, .9, 0]; m = p + u * l * .22 + [0, l * .62, 0]
        emit([p - s, p + s, m + s * .7, m - s * .7, p + u * l * .62 + [0, l * .85, 0]], np.tile(n, (5, 1)), [[0, 1, 2], [0, 2, 3], [3, 2, 4]], shade('#dddddd', rnd.uniform(.7, 1.15)), 0, .05)
def reeds():
    for i in range(12):
        a = i * 2.4; r = .75 * math.sqrt(i / 12); x, z = math.cos(a) * r, math.sin(a) * r; h = rnd.uniform(1.4, 2.2); rod((x, -.4, z), (x * 1.15, h, z * 1.15), .025, shade('#8a9448', rnd.uniform(.8, 1.2)), 4)
        if i % 2: rod((x * 1.15, h - .1, z * 1.15), (x * 1.18, h + .32, z * 1.18), .065, '#6b4527', 5)
def crop(cols, h, lean, n):
    for x in np.linspace(-3.1, 3.1, 7):
        for z in np.linspace(-3.3, 3.3, n):
            for j in range(3): a = rnd.uniform(0, 6.3); u = np.array([math.cos(a), 0, math.sin(a)]) * lean; p = np.array([x + rnd.normal(0, .1), 0, z + rnd.normal(0, .1)]); s = np.array([-u[2], 0, u[0]]) / lean * .2; t = p + u + [0, h * rnd.uniform(.8, 1.15), 0]; emit([p - s * .6, p + s * .6, t + s, t - s], np.tile(np.array([0, .95, .3]), (4, 1)), [[0, 1, 2], [0, 2, 3]], shade(cols[rnd.integers(len(cols))], rnd.uniform(.85, 1.15)), 0, .05)
def wheat(): crop(['#dcb455', '#cca043', '#e6c56c'], .95, .25, 15)
def greens(): crop(['#5f8f3c', '#4d7c34', '#78a548'], .5, .42, 11)

# ---------- rock: pale, the map gives it its colour ----------
import bmesh
def chunk(c, r, n, col, ry=0, flat_=1.0, seed=0, k=ROCK):
    """an angular piece of rock: the hull of points on a squashed ball, every face flat"""
    r_ = np.random.default_rng(seed); q = r_.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); q = np.sign(q) * np.abs(q) ** flat_ * r_.uniform(.86, 1.08, (n, 1)) * np.array(r); a = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]]); q = q @ a.T + np.array(c)
    bm = bmesh.new(); [bm.verts.new(v) for v in q]; bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.triangulate(bm, faces=bm.faces); mid = np.array(c, float)
    for f in bm.faces:
        V = np.array([v.co[:] for v in f.verts]); N = np.cross(V[1] - V[0], V[2] - V[0]); l = np.linalg.norm(N)
        if l < 1e-6: continue
        N = N / l; N = N if N @ (V.mean(0) - mid) > 0 else -N; emit(V, np.tile(N, (3, 1)), [[0, 1, 2]], shade(col, r_.uniform(.9, 1.08)), k)
    bm.free()
PALE = '#c4c4c4'
def boulder():
    chunk((0, .7, 0), (2.3, 1.75, 2.0), 30, PALE, .3, .72, 4); chunk((2.2, .35, .9), (1.2, .95, 1.1), 20, shade(PALE, .93), 1, .75, 7); chunk((-1.7, .2, 1.7), (.95, .7, .85), 18, shade(PALE, 1.05), 2, .75, 9); chunk((.9, 1.75, -.5), (1.2, .8, 1.1), 18, shade(PALE, .97), .6, .75, 12)
    for i in range(6): a = i * 1.1; chunk((math.cos(a) * 2.8, .05, math.sin(a) * 2.3), (.3, .22, .26), 9, PALE, a, .8, 40 + i)
def stone(): chunk((0, .16, 0), (.7, .5, .6), 16, PALE, .4, .75, 5); chunk((.9, .06, .3), (.36, .28, .32), 10, shade(PALE, .93), 1, .8, 8)
def crag(): # 6 m of wall in beds; the game sets the height
    r_ = np.random.default_rng(31)
    for x in (-2.5, -1.25, 0, 1.25, 2.5):
        y, top, z = -.6, r_.uniform(4.9, 6.5), r_.uniform(-.45, .45); i = 0
        while y < top - .3:
            h = min(r_.uniform(.9, 1.9), top - y + .2); out = .75 * (1 - y / 7) + r_.uniform(-.18, .18) + (.22 if i % 2 else 0); chunk((x + r_.uniform(-.15, .15), y + h / 2, z + out - .8), (r_.uniform(.85, 1.15), h * .60, 1.35), 20, shade(PALE, r_.uniform(.8, 1.05) * (.9 if i % 2 else 1)), r_.uniform(-.35, .35), .45, int(r_.integers(9999))); y += h * .92; i += 1
    for i in range(7): chunk((r_.uniform(-3, 3), .05, r_.uniform(1.1, 2.2)), (r_.uniform(.25, .65), r_.uniform(.2, .45), r_.uniform(.25, .55)), 11, PALE, i, .75, 70 + i)
def floe():
    for x, z, r, s in ((0, 0, 2.1, 3), (2.7, .9, 1, 6)): a = np.linspace(0, 2 * pi, 12)[:-1]; q = r * (1 + .16 * np.sin(a * 3 + s) + .1 * np.sin(a * 5 + s)); poly([(x + d * math.cos(b), z + d * math.sin(b)) for d, b in zip(q, a)], .28, '#dfeaf1', 0) if False else turn([(r, -.2), (r * 1.02, .05), (r * .9, .2), (r * .5, .24), (0, .25)], '#dce9f0', x, 0, z, 9, k=GRAIN)

# ---------- oil ----------
def girder(a, b, w, c):
    a, b = np.array(a, float), np.array(b, float); u = b - a; up = (0, 0, 1) if abs(u[2]) < .8 * np.linalg.norm(u) else (0, 1, 0); sweep([a, b], rect(w, w), c, GRAIN, up=up, smoothed=False)
def valves(x, z):
    c = '#a33a2a'; drum(.42, .5, IRON, x, .3, z, 12); drum(.2, 1.7, '#5e6a6e', x, .5, z, 10); [drum(.33, .1, c, x, y, z, 12) for y in (.85, 1.2, 1.62)]
    for s in two: rod((x, 1.42, z), (x, 1.42, z + s * .85), .12, '#5e6a6e', 8); drum(.2, .1, c, x, 1.42, z + s * .55, 10, rx=pi / 2); turn([(.2, 0), (.27, .04), (.2, .08)], c, x, 1.75, z + s * .72, 12); rod((x, 1.42, z + s * .72), (x, 1.8, z + s * .72), .035, IRON, 5)
def pumpjack(): # +x is the motor, -x the well; the beam turns on a pin at 5 m
    bx(9, .5, 3.6, '#a39c8c', 0, -.15, 0, k=CONC, ch=.06, cell=2); [bx(8, .3, .28, IRON, .2, .35, s * .85, ch=.02) for s in two]; [bx(.25, .22, 1.9, IRON, x, .4, 0) for x in (-2.6, -.6, 1.2, 3.8)]
    for s in two: girder((-.9, .6, s * 1.15), (.15, 4.85, s * .3), .22, ORANGE); girder((1.25, .6, s * 1.15), (.25, 4.85, s * .3), .22, ORANGE); [girder((-.9 + 1.05 * t, .6 + 4.25 * t, s * (1.15 - .85 * t)), (1.25 - 1. * t, .6 + 4.25 * t, s * (1.15 - .85 * t)), .11, IRON) for t in (.3, .62)]
    for t in (.3, .62): [girder((x + d * t, .6 + 4.25 * t, -(1.15 - .85 * t)), (x + d * t, .6 + 4.25 * t, 1.15 - .85 * t), .1, IRON) for x, d in ((-.9, 1.05), (1.25, -1.))]
    ladder(-.95, .6, 4.4, .62) if False else None; bx(.9, .16, .9, IRON, .2, 4.72, 0)
    [rod((-.95 + i * .072, .8 + i * .29, .92 - i * .058), (-.95 + i * .072, .8 + i * .29, 1.32 - i * .058), .025, '#c9a227', 4) for i in range(13)]
    bx(1.5, 1.1, 1.0, '#5c6f6a', 2.7, .62, 0, ch=.08); rod((2.7, 2.15, -1.05), (2.7, 2.15, 1.05), .15, IRON, 10); bx(1.0, 1.2, .8, '#5c6f6a', 2.7, 1.3, 0, ch=.1)
    bx(1.0, .85, .95, '#3f6b78', 4.0, .62, 0, ch=.08); [bx(1.02, .04, .97, '#2f4f59', 4.0, .75 + i * .16, 0, ch=0) for i in range(4)]; drum(.36, .5, '#c9a227', 4.0, 1.0, .75, 14, rx=-pi / 2); bx(1.7, .85, .16, '#c9a227', 3.4, 1.3, .98, ch=.05); bx(.12, .5, .12, IRON, 4.3, 1.45, -.2); rod((4.3, 1.9, -.2), (4.3, 2.3, -.2), .07, '#23211f', 7)
    valves(-3.9, 0); pipe([(-3.9, 1.42, .85), (-3.9, 1.42, 1.35), (-3.9, .3, 1.35), (-1, .3, 1.45), (4.4, .3, 1.45)], .1, '#8f8a7c', 8, .2)
    bx(.8, 1.3, .4, '#8b928d', 4.1, .35, -1.35); bx(.3, .2, .03, '#e2a52f', 4.1, 1.2, -1.14, ch=0); drums_(3, '#3f6b78', 1.4, .35, -1.45); rail_([(-4.4, .35, -1.7), (-2.9, .35, -1.7)], h=1.05); rail_([(-4.4, .35, -1.7), (-4.4, .35, 1.7)], h=1.05); stain(1.1, -3.6, .37, .3, '#1c1814')
def pumpbeam():
    c = ORANGE; bx(6.4, .16, .55, c, -.35, .28, 0); bx(6.4, .16, .55, c, -.35, -.38, 0); bx(6.4, .56, .14, shade(c, .85), -.35, -.25, 0); [bx(.07, .5, .5, shade(c, .8), x, -.24, 0, ch=0) for x in np.linspace(-3.2, 2.6, 8)]; rod((0, -.05, -.55), (0, -.05, .55), .17, IRON, 10)
    a = np.linspace(-.62, .5, 9); P_ = [(-3.0 - 1.15 * math.cos(t) + .05, -.1 + 2.1 * math.sin(t) - .2) for t in a]
    for s in two: # the horse head: two curved cheeks
        with at(0, 0, s * .3): poly_z([(-3.3, .5), (-3.3, -.5)][::-1] + P_, .1, shade(c, .92), GRAIN)
    for p, q in zip(P_, P_[1:]): girder((p[0], p[1], 0), (q[0], q[1], 0), .5, shade(c, .75))
    [rod((2.6, -.1, s * .3), (2.6, -.1, s * .95), .11, IRON, 8) for s in two]; bx(.7, .7, .7, c, 2.6, -.4, 0, ch=.06); stain(.01, 0, 9, 0, c) if False else None
def pumpcrank(): # turns round its middle, the pin is 1 m out along +x
    for s in two:
        with at(0, 0, s * 1.02): bx(2.6, .5, .16, IRON, -.35, -.25, 0, ch=.04); sweep([(0, 0, -.13), (0, 0, .13)], [(-.6 - 1.0 * math.cos(t), 1.0 * math.sin(t)) for t in np.linspace(-1.35, 1.35, 9)], RUST, GRAIN, up=(0, 1, 0), smoothed=False); drum(.13, .3, '#c9ccc4', .95, 0, -.15, 10, rx=pi / 2)
def pumprod(): # hangs from the horse head, moves up and down
    [rod((0, 0, s * .16), (0, -2.0, s * .16), .035, '#23211f', 4) for s in two]; bx(.3, .16, .6, IRON, 0, -2.15, 0); rod((0, -4.2, 0), (0, -2.1, 0), .06, '#d5d8d2', 7)
def derrick():
    bx(7, .5, 7, '#a39c8c', 0, -.15, 0, k=CONC, ch=.06, cell=2); c, d = '#5f6d73', '#77868c'; H_ = 13; W_ = lambda t: 2.15 * (1 - .72 * t); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; L = 7; f = lambda e, t: (e[0] * W_(t), 2 + (H_ - 2) * t, e[1] * W_(t))
    for e in q: girder((e[0] * 2.15, .3, e[1] * 2.15), (e[0] * 2.15, 2.1, e[1] * 2.15), .34, ORANGE)
    bx(5.2, .24, 5.2, '#6b7276', 0, 1.9, 0, k=RIB, ch=.03); [bx(5.3, .3, .16, ORANGE, 0, 1.75, s * 2.6) for s in two]; [bx(.16, .3, 5.3, ORANGE, s * 2.6, 1.75, 0) for s in two]
    for e in range(L):
        a, b = e / L, (e + 1) / L; col = '#d8d4c8' if e in (4, 6) else '#b5452e' if e in (3, 5) else c
        for j in range(4):
            u, v = q[j], q[(j + 1) % 4]; girder(f(u, a), f(u, b), .17, col); rod(f(u, b), f(v, b), .05, d, 5)
            if j or e: rod(f(u, a), f(v, b), .04, d, 4); rod(f(v, a), f(u, b), .04, d, 4)
    bx(1.7, .14, 1.7, '#6b7276', 0, H_, 0); rail_([(-.8, H_ + .1, -.8), (.8, H_ + .1, -.8), (.8, H_ + .1, .8), (-.8, H_ + .1, .8), (-.8, H_ + .1, -.8)], h=.7); [drum(.36, .12, RUST, s * .3, H_ + .4, 0, 12, rz=pi / 2) for s in two]
    w = 1.25; bx(2.9, .1, 2.9, '#6b7276', 0, 8.6, 0) if False else None; [rod((s * .12, 2.2, 0), (s * .12, H_, 0), .03, '#23211f', 4) for s in two]; bx(.55, .9, .5, '#c9a227', 0, 7.2, 0, ch=.08); rod((0, 6.2, 0), (0, 7.2, 0), .09, IRON, 7); drum(.3, .8, ORANGE, 0, 5.5, 0, 12); rod((0, .3, 0), (0, 5.6, 0), .13, '#8a8f8c', 8); [rod((x, 2.1, -1.3), (x * .7, 9.4, -.75), .06, '#8a8f8c', 6) for x in np.linspace(-.8, .8, 7)]
    drum(.8, .3, IRON, 0, 2.14, 0, 16); bx(1.5, 1.2, 1.1, '#5c6f6a', 1.5, 2.14, 1.3, ch=.07); drum(.42, 1.5, RUST, .75, 2.75, .2, 14, rz=-pi / 2); bx(1.4, 1.9, 1.3, '#d5cfbd', -1.7, 2.14, 1.6, k=RIB); Q(.8, .7, GL, -1.7, 3.3, 2.26); bx(1.6, .12, 1.5, ORANGE, -1.7, 4.04, 1.6)
    ladder(2.3, .3, 12.6, 0, 0) if False else [rod((2.18 - 1.5 * t, 2 + 11 * t, -.22), (2.18 - 1.5 * t, 2 + 11 * t, .22), .025, '#c9a227', 4) for t in np.linspace(.02, .98, 30)]; [rod((2.2, 2, s * .22), (.68, 13, s * .22), .035, '#c9a227', 5) for s in two]
    for i in range(6): bx(1.1, .08, .3, '#6b7276', .2, .4 + i * .28, 4.0 - i * .27, ch=0)
    pipe([(-2.9, .8, -2.6), (-2.9, .8, 0), (-2.9, .8, 2.9), (-.8, .8, 3.1)], .15, '#b5452e', 8, .3); [rod((x, .35, 3.1 - i * .2), (x + 2.6, .35, 3.1 - i * .2), .075, '#7b7f7c', 6) for x in (-3,) for i in range(0)]; drums_(5, '#3f6b78', 2.3, .35, -3.1); crates_(-2.4, .35, -3); stain(1.2, .9, .37, 2.9, '#1c1814')
    rail_([(-2.5, 2.14, 2.5), (-.6, 2.14, 2.5)], h=1); rail_([(1, 2.14, 2.5), (2.5, 2.14, 2.5), (2.5, 2.14, .5)], h=1); rail_([(-2.5, 2.14, 2.5), (-2.5, 2.14, -2.5), (2.5, 2.14, -2.5)], h=1)
def tank():
    c = '#cfc7b2'; drum(4.45, .45, '#a39c8c', 0, -.1, 0, 28, k=CONC); [turn([(3.9, y), (3.9, y + 1.12)], shade(c, 1 - .03 * (i % 2)), n=28, k=GRAIN, round_=False) for i, y in enumerate((.35, 1.5, 2.65, 3.8))]; [turn([(3.9, y), (3.96, y + .03), (3.9, y + .06)], shade(c, .75), n=28) for y in (1.46, 2.61, 3.76)]
    turn([(3.925, 3.0), (3.925, 3.55)], '#b2552c', n=28); turn([(3.95, 4.85), (4.05, 4.9), (4.05, 5.0), (3.8, 5.05), (.5, 5.6), (0, 5.65)], shade(c, .92), n=28, k=GRAIN); drum(.4, .4, IRON, 0, 5.6, 0, 12); drum(.3, .3, '#b5452e', 1.6, 5.35, .6, 12)
    n = 26; T_ = [(.1 + i * .062) for i in range(n)]; [bx(.62, .05, .34, '#6b7276', math.sin(a) * 4.3, .45 + i * .175, math.cos(a) * 4.3, ry=a + pi / 2, ch=0) for i, a in enumerate(T_)]
    for r in (4.6,): sweep([(math.sin(a) * r, 1.3 + i * .175, math.cos(a) * r) for i, a in enumerate(T_)], ring(.035, 5), '#c9a227'); [rod((math.sin(a) * r, .5 + i * .175, math.cos(a) * r), (math.sin(a) * r, 1.3 + i * .175, math.cos(a) * r), .025, '#c9a227', 4) for i, a in enumerate(T_) if i % 3 == 0]
    a = np.linspace(0, 2 * pi, 25); sweep([(math.sin(t) * 3.8, 5.85, math.cos(t) * 3.8) for t in a], ring(.035, 5), '#c9a227'); [rod((math.sin(t) * 3.8, 5.0, math.cos(t) * 3.8), (math.sin(t) * 3.8, 5.85, math.cos(t) * 3.8), .025, '#c9a227', 4) for t in a[:-1:2]]
    pipe([(3.8, .8, 1), (4.7, .8, 1), (4.7, .1, 1), (6.2, .1, 1)], .2, '#8f8a7c', 9, .25); turn([(.26, 0), (.33, .04), (.26, .08)], '#a33a2a', 4.35, 1.2, 1, 12); [bx(.02, .9, 1.2, '#b5452e', 0, 1.6, 3.93, ry=pi / 2, ch=0) for _ in (0,)]
def pipeline():
    for z in (0,): turn([(.42, 0), (.42, 7.8)], '#a89c86', -3.9, 1.05, z, 14, k=GRAIN, rz=-pi / 2); [drum(.56, .16, '#b2552c', x, 1.05, z, 14, rz=-pi / 2) for x in (-3.98, -3.8, 0, .18, 3.8)]
    for x in (-2.4, 2.4): bx(.5, .55, 1.4, '#a39c8c', x, -.1, 0, k=CONC); bx(.2, .3, 1.0, IRON, x, .42, 0); turn([(.47, -.08), (.47, .08)], IRON, x, 1.05, 0, 14, rz=-pi / 2)
    turn([(.3, 0), (.38, .05), (.3, .1)], '#a33a2a', .09, 1.95, 0, 14); rod((.09, 1.4, 0), (.09, 2, 0), .05, IRON, 6)

# ---------- houses ----------
def roofkerb(w, d, y, c, h=.5): [bx(w, h, .28, c, 0, y, s * (d / 2 - .14), ch=.05, cell=2) for s in two]; [bx(.28, h, d - .56, c, s * (w / 2 - .14), y, 0, ch=.05, cell=2) for s in two]
def openings(w, d, y, nx, nz, s=(.9, 1.1), g=GL, skip=()):
    for i in range(nx): [Q(*s, g, ((i + .5) / nx - .5) * w, y, a * d / 2, 'z' if a > 0 else '-z') for a in two if (a, i) not in skip]
    for i in range(nz): [Q(*s, g, a * w / 2, y, ((i + .5) / nz - .5) * d, 'x' if a > 0 else '-x') for a in two]
def gable(w, h, d, c, y, k=ROOF, x=0, z=0, ry=0, wall='#d9ceb6', wk=GRAIN):
    with at(x, y, z, ry):
        L = math.hypot(w / 2, h); a = math.atan2(h, w / 2)
        for s in two:
            with at(s * w / 4, h / 2, 0, 0, 0, -s * a): box(L + .1, .14, d, c, 0, -.02, 0, k, ch=.03, cell=2.5)
        bx(.3, .14, d + .04, shade(c, .8), 0, h - .02, 0)
        for s in two:
            with at(0, 0, s * (d / 2 - .45)): poly_z([(-w / 2 + .45, 0), (w / 2 - .45, 0), (0, h - .1)], .12, wall, wk)
def base(w, d, c='#8f8472'): bx(w, 1.4, d, c, 0, -1.15, 0, k=STONE, ch=.06, cell=2.5)
def adobe():
    base(8.4, 7.4); B(8, 3.7, 7, '#cdb184'); roofkerb(8, 7, 3.7, '#d9bc8c'); openings(8, 7, 2.2, 3, 2, (.85, 1.05), skip=((1, 2),)); Q(1.15, 2.2, DK, 1.6, 1.2, 3.5)
    with at(-1.7, 3.7, -1.2): B(3.7, 2.2, 3.5, '#cdb184'); roofkerb(3.7, 3.5, 2.2, '#d9bc8c', .3); Q(.8, .9, GL, .2, 1.2, 1.75); Q(.7, .9, GL, 1.85, 1.2, 0, 'x')
    [rod((x, 3.25, 3.3), (x, 3.25, 4.0), .09, '#6d5035', 7) for x in np.linspace(-3.3, 3.3, 8)]; bx(2.7, .08, 1.7, '#a8503a', 1.5, 2.75, 4.2, k=RIB, rx=.22); [rod((1.5 + s * 1.2, 0, 4.9), (1.5 + s * 1.2, 2.6, 4.9), .06, '#6d5035', 6) for s in two]
    drum(.6, 1.2, '#8f9a9c', 2.5, 3.8, -1.8, 14); [rod((2.5 + a * .4, 3.7, -1.8 + b * .4), (2.5 + a * .4, 3.9, -1.8 + b * .4), .04, IRON, 5) for a in two for b in two]; ac_(.8, 3.72, 1.6, None, .7); ladder(3.3, 0, 4.4, 3.75); drums_(2, '#7a5a38', -3.4, 0, 4.1); crates_(-1.6, 0, 4.2, s=.6)
    rod((1.2, 4.8, -2.8), (3.6, 4.7, 2.8), .02, '#3a3630', 4); [bx(.7, .6, .03, c, 1.3 + i * .55, 4.14, -2.5 + i * 1.25, ry=1.17, k=0, ch=0) for i, c in enumerate(('#d8d2c4', '#4f7a83', '#b2552c', '#d8d2c4'))]
def villa():
    base(11.5, 9.5); B(11, 3.8, 9, '#cdb184'); roofkerb(11, 9, 3.8, '#c9a878'); openings(11, 9, 2.2, 4, 3, (.95, 1.35), skip=((1, 1), (1, 2)))
    with at(-1.6, 3.8, -1): B(7, 3.1, 6, '#cdb184'); roofkerb(7, 6, 3.1, '#c9a878', .4); openings(7, 6, 1.7, 3, 2, (.85, 1.2)); drum(2.05, .5, '#d9bc8c', 0, 3.1, 0, 20); turn([(1.95 * math.cos(t), .5 + 2.0 * math.sin(t)) for t in np.linspace(0, pi / 2, 8)], '#3f8f90', 0, 3.1, 0, 20, k=GRAIN, round_=True); rod((0, 5.5, 0), (0, 6.3, 0), .05, GOLD, 6); ball(.14, GOLD, 0, 6.35, 0, 8)
    Q(1.7, 2.6, DK, 0, 1.4, 4.5); [turn([(.3, 0), (.3, .15), (.2, .25), (.17, 2.7), (.28, 2.9), (.28, 3.05)], '#eedbb8', x, 0, 5.6, 12) for x in (-2.2, -.9, .9, 2.2)]; bx(5.4, .3, 1.9, '#c9a878', 0, 3.05, 5.3, ch=.05); bx(5.6, .12, 2.4, '#b8a888', 0, -.02, 5.6, k=PAVE)
    ac_(4.2, 3.8, -2.6); bx(3, .08, 2.6, '#a8503a', 3.7, 5.7, 2.2, k=RIB, rx=.08); [rod((3.7 + a * 1.4, 3.8, 2.2 + b * 1.2), (3.7 + a * 1.4, 5.7, 2.2 + b * 1.2), .05, '#6d5035', 6) for a in two for b in two]; crates_(3.2, 3.85, 2.2, s=.55)
def ruin():
    c, d = '#b79a74', '#a88b67'; bx(9.6, .35, 7.6, '#8d7a62', 0, -.12, 0, k=PAVE, cell=2.5)
    def wall(L, hs, x, z, ry):
        n = len(hs); w = L / n
        with at(x, 0, z, ry): [bx(w + .01, h, .55, c if i % 2 else shade(c, .95), (i + .5) * w - L / 2, 0, 0, k=BRICK, ch=.03, cell=1.4) for i, h in enumerate(hs) if h]
    wall(9.2, [3.4, 5, 5.3, 4.8, 3.6, 3.2, 1.2, 1.6, 2.8, 3.5, 3.3, 2.7], 0, -3.4, 0); wall(6.6, [3.1, 2.8, 1, 1.2, 2.4, 1.6, .7, .4], -4.3, 0, -pi / 2); wall(6.6, [3.2, 3, 2.9, 1, .8, 1.2, .5, .3], 4.3, 0, -pi / 2); wall(3.2, [1.6, 1.2, .6, .4], -2.9, 3.4, 0)
    with at(2, 1.0, 1, .4, .1, .35): bx(3, .28, 3.4, '#93806a', k=CONC, ch=.03); [rod((-1.5, .14, z), (-2.0, .3, z), .025, RUST, 4) for z in np.linspace(-1.4, 1.4, 7)]
    for i in range(70): s = rnd.uniform(.15, .6); r = rnd.normal(0, 1, 2); bx(s, s * .6, s * .8, shade((c, d, '#93806a')[i % 3], rnd.uniform(.8, 1.1)), np.clip(-1.2 + r[0] * 1.7, -4, 4), rnd.uniform(0, .3), np.clip(.4 + r[1] * 1.4, -3, 3.4), k=(BRICK, STONE, CONC)[i % 3], ry=rnd.uniform(0, 3), rx=rnd.uniform(-.4, .4), ch=.03)
    [girder(a, b, .17, '#5f422c') for a, b in (((1.2, .1, 2.2), (2.6, 3.2, .6)), ((-3.6, 2.6, -3), (-1, .3, .6)), ((-1.8, 4.6, -3.2), (-1.4, .4, 1.6)))]
def tower():
    q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; f = lambda e, y: (e[0] * (1.6 - y * .055), y, e[1] * (1.6 - y * .055)); c = '#7d786c'
    for j in range(4):
        u, v = q[j], q[(j + 1) % 4]; bx(.7, .5, .7, '#a39c8c', u[0] * 1.6, -.15, u[1] * 1.6, k=CONC); girder(f(u, .2), f(u, 6.9), .2, c)
        for y in (2.4, 4.6, 6.7): girder(f(u, y), f(v, y), .11, c)
        for a, b in ((.3, 2.4), (2.4, 4.6), (4.6, 6.7)): rod(f(u, a), f(v, b), .035, c, 4); rod(f(v, a), f(u, b), .035, c, 4)
    drum(2.3, .12, '#6b6f6c', 0, 6.8, 0, 18); t = np.linspace(0, 2 * pi, 17); rail_([(math.sin(a) * 2.25, 6.9, math.cos(a) * 2.25) for a in t], h=.8); turn([(1.9, 6.9), (1.9, 9.7)], '#a7826a', n=20, k=WOOD); [turn([(1.92, y), (1.97, y + .05), (1.92, y + .1)], RUST, n=20) for y in (7.3, 8.2, 9.2)]; turn([(2.1, 9.65), (1.2, 10.35), (0, 10.85)], '#8a5f4b', n=20, k=RIB); ball(.14, IRON, 0, 10.9, 0, 8); rod((0, .1, 0), (0, 6.9, 0), .13, '#5d5a52', 8); ladder(1.5, .1, 9.4, 1.62)
def farmhouse():
    base(9.4, 7.4); B(9, 3.4, 7, '#cdb184' if False else '#e3d8c0'); openings(9, 7, 1.9, 3, 2, (.95, 1.15), skip=((1, 1),)); Q(1.2, 2.2, DK, 0, 1.2, 3.5); gable(7.9, 3, 9.8, '#a4503a', 3.35, ry=pi / 2, wall='#d5c8ae'); bx(1, 3, 1, '#9a6a52', 2.6, 4.2, -1.2, k=BRICK); bx(1.2, .18, 1.2, '#8a8478', 2.6, 7.2, -1.2); [Q(.8, .8, GL, s * 4.45, 4.3, 0, 'x' if s > 0 else '-x') for s in two]
    bx(3.4, .12, 1.8, '#8f4433', 0, 2.75, 4.2, k=ROOF, rx=.2); [bx(.15, 2.6, .15, '#e3d8c0', s * 1.5, 0, 4.9) for s in two]; bx(3.6, .2, 1.8, '#9a8a70', 0, -.02, 4.3, k=WOOD); drum(.45, .9, '#7a5a38', 3.8, 0, 3.95, 12, k=WOOD); [bx(1.1, .3, .35, '#7a5a38', x, .9, 3.75) for x in (-3, 3)]; [ball(.16, ('#c9577a', '#d8a02f', '#d8d2c4')[i % 3], -3.4 + i * .2, 1.25, 3.8, 5, k=0) for i in range(5)]
def barn():
    base(9.4, 13.4); box(9, 4.2, 13, '#96402f', 0, 0, 0, WOOD, ch=.04); [bx(.22, 4.25, .22, '#e0d3b8', x, 0, s * 6.5) for x in (-4.5, 4.5) for s in two]; gable(10, 3.6, 13.8, '#7b7a77', 4.1, k=RIB, wall='#8a3a2b', wk=WOOD)
    for s in two:
        with at(0, 0, s * 6.5, 0 if s > 0 else pi): bx(3.6, 3.5, .14, '#7d3426', 0, 0, .06, k=WOOD); [bx(.18, 3.5, .1, '#e0d3b8', x, 0, .16) for x in (-1.8, 0, 1.8)]; [bx(3.7, .18, .1, '#e0d3b8', 0, y, .16) for y in (0, 3.4)]; [girder((a * 1.7, .1, .2), (a * .1, 3.4, .2), .13, '#e0d3b8') for a in two]
    Q(1.2, 1.1, GL, 0, 5.3, 6.5); [Q(1.1, .95, GL, s * 4.5, 2.5, z, 'x' if s > 0 else '-x') for s in two for z in (-4, 0, 4)]; [turn([(.85, 0), (.85, 1.2)], '#cfa94a', 5.5, .85, z, 12, k=WOOD, rz=-pi / 2) for z in (-3, -1.2)]; crates_(-5.3, 0, 2, s=.6)
    for z in (-3.5, 3.5): vent_(0, 7.5, z, .5, .3)
def silo():
    drum(1.95, .4, '#a39c8c', 0, -.15, 0, 20, k=CONC); turn([(1.7, .2), (1.7, 8)], '#c3c8c8', n=22, k=RIB); [turn([(1.7, y), (1.77, y + .06), (1.7, y + .12)], '#8c9191', n=22) for y in (1.4, 2.9, 4.4, 5.9, 7.4)]; turn([(1.78, 7.95), (1.5, 8.7), (.8, 9.35), (0, 9.6)], '#9aa5a9', n=22, k=GRAIN, round_=True); ladder(0, .2, 8.2, 1.85); drum(.25, .4, IRON, 0, 9.5, 0, 10); pipe([(1.2, 8.9, 0), (2.3, 9, 0), (2.3, .3, 0)], .13, '#8c9191', 8)
def windmill():
    turn([(3.05, -.4), (3.0, .9), (2.85, 1)], '#8f8472', n=20, k=STONE); turn([(2.8, 1), (1.95, 8)], '#ded3bd', n=20, k=GRAIN); turn([(2.3, 7.9), (2.25, 8.15), (1.4, 9.5), (0, 10.3)], '#8a4a38', n=20, k=WOOD); a = np.linspace(0, 2 * pi, 17); bx(1.3, 2.4, .5, '#5d4630', 0, .1, 2.65, k=WOOD); [Q(.8, 1, GL, 0, y, z) for y, z in ((4.4, 2.35), (6.6, 2.1))]
    rod((0, 7.9, 0), (0, 7.9, 3.4), .2, '#4d3b2a', 8); ball(.34, '#4d3b2a', 0, 7.9, 3.35, 10)
    for i in range(4):
        with at(0, 7.9, 3.2, 0, 0, i * pi / 2 + .4): bx(.2, 5.6, .16, '#4d3b2a', k=WOOD); [bx(1.35, .06, .07, '#6d5035', .62, 1 + j * .55, 0, ch=0) for j in range(9)]; bx(.07, 4.5, .07, '#6d5035', 1.28, .95, 0, ch=0); bx(1.15, 4.3, .03, '#f0e6d0', .64, 1.05, .05, ch=0)
def chapel():
    base(6.6, 12.4); box(6, 4.2, 9, '#d9cfb9', 0, 0, -1.5, STONE); gable(6.9, 3.3, 9.6, '#59626b', 4.1, k=ROOF, z=-1.5, wall='#d9cfb9', wk=STONE); box(3.5, 8, 3.3, '#e2d8c3', 0, 0, 4.2, STONE); [bx(3.75, .22, 3.55, '#c9bfa8', 0, y, 4.2) for y in (4.6, 7.9)]; turn([(2.6, 8.1), (.9, 10.6), (0, 12.6)], '#59626b', 0, 0, 4.2, 4, k=ROOF, ry=pi / 4); rod((0, 12.4, 4.2), (0, 13.6, 4.2), .06, GOLD, 6); bx(.6, .1, .1, GOLD, 0, 13.1, 4.2)
    Q(1.4, 2.4, DK, 0, 1.3, 5.85); [Q(.9, 1.3, DK, 0, 6.5, 4.2 + s * 1.65, 'z' if s > 0 else '-z') for s in two]; [Q(.8, 1.9, GL, s * 3, 2.4, z, 'x' if s > 0 else '-x') for s in two for z in (-4, -1.5, 1)]; [box(.5, 3.4, .5, '#c9bfa8', s * 3.2, 0, z, STONE, top=(.5, 1)) for s in two for z in (-5.3, -2.75, -.25)]
def hay():
    for x, z, ry in ((0, 0, 0), (.5, 2.2, .5)):
        with at(x, .85, z, ry): turn([(0, -.75), (.7, -.76), (.85, -.68), (.87, 0), (.85, .68), (.7, .76), (0, .75)], '#d0a848', n=16, k=WOOD, rz=pi / 2); [turn([(.88, u), (.88, u + .05)], '#8f7434', n=16, rz=pi / 2) for u in (-.35, .3)]
        for i in range(14): a = rnd.uniform(0, 6.3); q = rnd.uniform(.9, 1.3); rod((x + math.cos(a) * q, .03, z + math.sin(a) * q), (x + math.cos(a + .3) * q, .08, z + math.sin(a + .3) * q), .02, '#d8b85a', 4)
def fence():
    for x in (-3, -1, 1, 3): bx(.18, 1.5, .18, shade('#77603f', rnd.uniform(.85, 1.1)), x, -.15, 0, k=WOOD, ry=rnd.normal(0, .1), rx=rnd.normal(0, .04))
    for y in (.35, .75, 1.1): girder((-3.2, y + rnd.normal(0, .03), .12), (3.2, y + rnd.normal(0, .03), .12), .12, shade('#8b7049', rnd.uniform(.9, 1.1)))
def warehouse():
    base(17.4, 10.4); box(17, 5, 10, '#7f9199', 0, 0, 0, RIB, ch=.04); [bx(.3, 5, 10.1, '#5c6a71', x, 0, 0) for x in (-8.4, -2.8, 2.8, 8.4)]
    for x in (-5.6, 0, 5.6): gable(5.7, 1.9, 10.3, '#66757c', 5, k=RIB, x=x, wall='#7f9199', wk=RIB); Q(2.9, 3.3, DK, x, 1.7, 5); bx(3.3, .14, 1.2, '#b2552c', x, 3.7, 5.5, k=RIB, rx=.12); Q(2.4, .9, GL, x, 3.9, -5, '-z'); vent_(x, 6.7, -1.5, .5, .4); Q(1, .6, GL, x, 5.6, 4.7)
    [Q(6, .9, GL, s * 8.5, 3.9, 0, 'x' if s > 0 else '-x') for s in two]; crates_(-2.8, 0, 5.8, s=.7); drums_(3, '#3f6b78', 2.4, 0, 5.6)
def plant():
    base(19.4, 13.4); box(12, 9, 11, '#9a6450', -3, 0, -.6, BRICK); bx(12.6, .5, 11.6, '#7b5243', -3, 9, -.6, k=CONC); box(6.6, 5.4, 9, '#87959b', 6, 0, 0, RIB); bx(7, .3, 9.4, '#66757c', 6, 5.4, 0)
    for i in range(4): x = -7.4 + i * 2.9; [Q(1.5, 4.6, '#b99a55', x, 5, z, f) for z, f in ((4.9, 'z'), (-6.1, '-z'))]
    for i in range(5): [bx(.5, 9, .35, '#7b5243', -8.8 + i * 2.95, 0, z, k=BRICK) for z in (5, -6.2)]
    for x in (-6.4, -2): turn([(1.35, 9.4), (1.3, 10), (.95, 19), (1.05, 19.1), (1.05, 19.4), (.8, 19.4), (.75, 18.6)], '#9a6552', x, 0, -2.6, 16, k=BRICK); [turn([(r, y), (r - .06, y + 1.1)], c, x, 0, -2.6, 16) for y, r, c in ((16, 1.1, '#a83f2e'), (17.4, 1.05, '#d8d2c6'))]; ladder(x, 9.5, 18.6, -1.45)
    drum(1.5, 4.6, '#a9b2b3', 6, 5.6, -2, 18); turn([(1.55, 10.2), (.8, 10.8), (0, 11)], '#8f9a9c', 6, 0, -2, 18); pipe([(6, 8, -.5), (6, 8, 2.4), (3.4, 8, 2.4), (2.4, 8, 2.4)], .4, RUST, 10, .6); Q(3, 3, DK, 6, 1.6, 4.5); [Q(1.6, 1, GL, 9.3, 3.4, z, 'x') for z in (-2.6, 0, 2.6)]; ac_(7.6, 5.7, 2.6); vent_(-.5, 9.5, 1.5, 1, .6); vent_(-5.5, 9.5, 2.5, 1, .6); drums_(3, '#3f6b78', 3.6, 0, 5)
def flats():
    base(16.4, 8.4); B(16, 14, 8, '#7d7668'); bx(16.5, .5, 8.5, '#8d877a', 0, 14, 0, k=CONC); roofkerb(16.4, 8.4, 14.5, '#8d877a', .5); B(3.2, 2.2, 3, '#7d7668', 3, 14.5, 0); ac_(-3, 14.5, 1.5); ac_(-5.5, 14.5, -1.5); mast_(-6.8, 14.5, 2.4, 3.5, arms=1)
    for f in range(5):
        for i in range(6):
            x = -6.6 + i * 2.64
            for s in two:
                if f == 0 and i == 3 and s > 0: continue
                Q(1.35, 1.35, '#b99a55' if rnd.random() < .28 else GL, x, 1.95 + f * 2.65, s * 4, 'z' if s > 0 else '-z')
            if f and i in (1, 4): bx(2.3, .14, 1.1, '#8d877a', x, .75 + f * 2.65, 4.5); bx(2.3, .8, .08, ('#7c8f94', '#a06a4c', '#8d9a78')[(f + i) % 3], x, .85 + f * 2.65, 5.02, k=RIB)
            elif rnd.random() < .3 and f: bx(.7, .5, .4, '#c9c5b6', x + .3, .6 + f * 2.65, 4.2)
    Q(1.7, 2.3, DK, 1.3, 1.25, 4); bx(2.8, .14, 1.6, '#8d877a', 1.3, 2.75, 4.7)
def cooling():
    P_ = [(7, .9), (6.1, 3.4), (5.2, 7), (4.75, 11), (4.9, 14), (5.3, 16.5)]; t = np.linspace(0, 5, 21); q = np.stack([np.interp(t, range(6), [p[e] for p in P_]) for e in (0, 1)], 1); drum(7.5, .5, '#77787a', 0, -.15, 0, 32, k=CONC)
    for y, h in ((0, 0),): turn(q, '#b2b0a8', n=32, k=CONC, round_=True)
    turn([(5.3, 16.5), (4.85, 16.5), (4.4, 12.5), (0, 12.4)], '#5a5f62', n=32, k=0); [turn([(np.interp(y, q[:, 1], q[:, 0]) + .03, y), (np.interp(y + 1, q[:, 1], q[:, 0]) + .03, y + 1)], c, n=32) for y, c in ((13.6, '#a4503a'), (15.4, '#a4503a'))]
    for i in range(24): a = i * 2 * pi / 24; girder((math.cos(a) * 7.2, 0, math.sin(a) * 7.2), (math.cos(a + .13) * 6.95, 1.1, math.sin(a + .13) * 6.95), .2, '#8d8d88')
    turn([(6.5, .3), (6.5, 1.0)], '#2b2f31', n=32); pipe([(7, .7, 0), (8.2, .7, 0), (8.2, .1, 0)], .4, '#77868c', 10, .3)
def containers():
    for c, x, y, z, r in (('#a64b34', 0, 0, -1.5, 0), ('#3f6f86', 0, 0, 1.4, .04), ('#c08a35', .4, 2.62, -.4, -.05)): container_(c, x, y, z, pi / 2 + r, 6.6)
    crates_(-2.6, 2.65, 1.3, s=.5); drums_(2, '#5b5148', 3.9, 0, 1)
def lamppost(): drum(.28, .35, '#8d877a', 0, -.1, 0, 10, k=CONC); turn([(.13, .2), (.08, 5.3)], '#4b5257', n=8); pipe([(0, 5.2, 0), (0, 5.6, .2), (0, 5.65, 1.6)], .055, '#4b5257', 6, .2); bx(.42, .14, .8, '#3a3f42', 0, 5.52, 1.6, ch=.04); bx(.32, .05, .62, '#ffe2a0', 0, 5.48, 1.6, k=0, ch=0)
def wreck():
    c = '#7d4e36'
    for s in two:
        for z in (-1.3, 1.3): turn([(.14, -.14), (.36, -.14), (.42, -.06), (.42, .08), (.36, .14), (.14, .14)], '#2b2826', s * .92, .38, z, 12, rz=pi / 2, rx=.1 * s)
    box(1.95, .5, 4.3, c, 0, .4, 0, ROCK, ch=.1); box(1.85, .3, 1.3, shade(c, 1.1), 0, .88, 1.45, GRAIN, ch=.08, top=(.92, .9), rx=-.08); box(1.8, .28, .9, shade(c, .9), 0, .88, -1.65, GRAIN, ch=.08); bx(1.6, .3, 1.7, '#1d1a18', 0, .8, -.25, k=0)
    [rod((s * .82, .9, .78), (s * .68, 1.55, .25), .05, c, 5) for s in two]; [rod((s * .82, .9, -1.2), (s * .68, 1.52, -.85), .05, c, 5) for s in two]; box(1.45, .08, 1.2, shade(c, .8), 0, 1.5, -.3, GRAIN, ch=.03, rx=.05); [bx(.55, .55, .5, '#3a332d', s * .4, .85, -.4, ch=.08) for s in two]
    with at(1.05, .55, .3, -.7): bx(.06, .6, .95, shade(c, 1.15), 0, 0, -.4)
    [bx(.3, .04, .4, shade(c, .8), *p, ry=p[0]) for p in ((1.7, .02, 1.6), (-1.6, .02, -1.2), (.6, .02, 2.8))]
def depot():
    bx(9.6, .5, 12, '#aba696', 0, -.25, -1.2, k=PAVE, ch=.06, cell=2.4); [bx(9.2, .03, .22, '#d8a02f', 0, .25, s * 4.4, ch=0) for s in two]; [bx(.22, .03, 8.8, '#d8a02f', s * 4.5, .25, 0, ch=0) for s in two]; [barrier_(x, -6.6, 0) for x in (-3.2, 0, 3.2)]; [lamp_(s * 4.5, -6.4, 5, pi / 2 + s * pi / 2) for s in two]; drums_(5, '#3f6b78', 2.6, .25, -5.8); tyres_(-3.9, .25, -5.5, 3); stain(.8, 1.4, .27, 3.2, '#3a352c')

# ---------- the pictures of the ground, 512 x 512, lit by the game's own sun ----------
def grounds(path, n=512):
    r = np.random.default_rng(9); fx = np.fft.fftfreq(n)[None] * n; fz = np.fft.fftfreq(n)[:, None] * n; F_ = np.hypot(fx, fz); F_[0, 0] = 1
    def noise(b, lo=1, hi=999, stretch=None): w = np.where((F_ >= lo) & (F_ <= hi), F_ ** -b, 0) * (stretch if stretch is not None else 1); a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * w).real; return a / a.std()
    z, x = np.mgrid[0:n, 0:n] / n                              # row = z (south), column = x (east)
    def cells(m, jitter=1):                                    # distance to the nearest and second nearest of m*m points
        p = (np.stack(np.meshgrid(np.arange(m), np.arange(m), indexing='ij'), -1) + .5 + jitter * r.uniform(-.5, .5, (m, m, 2))) / m; k = r.uniform(size=(m, m)); D1 = np.full((n, n), 9.); D2 = D1.copy(); I1 = np.zeros((n, n)); ci, cj = np.floor(z * m).astype(int), np.floor(x * m).astype(int)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): i, j = (ci + a) % m, (cj + b) % m; q = p[i, j]; dz = z - q[..., 0]; dx = x - q[..., 1]; dz -= np.round(dz); dx -= np.round(dx); d = np.hypot(dx, dz) * m; near = d < D1; D2 = np.where(near, D1, np.minimum(D2, d)); I1 = np.where(near, k[i, j], I1); D1 = np.where(near, d, D1)
        return D1, D2, I1
    L_ = np.array([-60, 110, 40.]) / np.linalg.norm([-60, 110, 40])
    def lit(h, px): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * px; gz = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * px; return np.clip((-gx * L_[0] + L_[1] - gz * L_[2]) / np.sqrt(1 + gx * gx + gz * gz) / L_[1], .25, 1.6)
    def pebbles(m, share, size):
        d, _, k = cells(m); on = k < share; e = np.clip(1 - (d / (size * (.5 + k / share * .5))) ** 2, 0, 1) * on; return np.sqrt(e), k
    tone = lambda a, warm=0: np.stack([a * (1 + warm), a, a * (1 - warm)], -1); out = []; fine, soft = noise(.4, 20), noise(1.6, 2, 40)
    # sand: ripples that bend, small stones
    w = x * 0 + z * 22 + .45 * x * 22 // 1 * 0 + 9 * 0; ph = 2 * pi * (18 * z + 7 * x) + 1.7 * noise(2.2, 1, 9); rip = (.5 + .5 * np.sin(ph)) ** 1.6 * smooth(-.6, .9, noise(1.8, 1, 5)); p1, k1 = pebbles(46, .07, .36); p2, _ = pebbles(20, .05, .24); h = 5.5 * rip + .3 * fine + 3 * soft + 2.2 * p1 + 4 * p2; a = lit(h, .42) * (1 + .05 * soft + .035 * fine); out.append(tone(a, .01) * (1 - .22 * (p1 > 0) * (k1 < .05) - .12 * (p2 > 0))[..., None])
    # earth: dried mud, gravel
    d1, d2, k = cells(17); cr = np.clip((d2 - d1) / .09 + .15 * fine, 0, 1); m_ = smooth(-.3, .8, noise(1.8, 1, 6)); p1, k1 = pebbles(60, .30, .5); p2, _ = pebbles(24, .14, .36); h = 2.2 * cr * m_ + .5 * fine + 1.2 * soft + 2 * p1 + 4.5 * p2; a = lit(h, .42) * (1 - .38 * (1 - cr) * m_) * (1 + .07 * (k - .5) * m_ + .06 * soft + .05 * fine); out.append(tone(a, .015) * (1 + .20 * (p1 > 0) * (k1 / .3 - .4) + .10 * (p2 > 0))[..., None])
    # grass: thousands of blades
    G = np.zeros((n, n)); T_ = np.ones((n, n)); N_ = 26000; X, Z, A_, LN, H0 = r.uniform(0, n, N_), r.uniform(0, n, N_), r.normal(-1.2, .8, N_), r.uniform(6, 15, N_), r.uniform(.4, 1, N_); C0 = r.uniform(.72, 1.35, N_); o = np.argsort(H0)
    for t in np.linspace(0, 1, 16): i = (Z + np.sin(A_) * LN * t).astype(int) % n; j = (X + np.cos(A_) * LN * t).astype(int) % n; v = H0 * (.35 + .65 * t); q = v[o] >= G[i[o], j[o]]; G[i[o][q], j[o][q]] = v[o][q]; T_[i[o][q], j[o][q]] = (C0 * (.72 + .5 * t))[o][q]
    cl = noise(1.5, 2, 20); a = (.72 + .28 * np.clip(G * 1.5, 0, 1)) * (.45 + .55 * T_) * (1 + .10 * cl); a /= a.mean(); y_ = smooth(.3, 2.4, cl); out.append(np.stack([a * (1 + .12 * y_), a, a * (1 - .08 * y_)], -1))
    # snow: drifts, crust, a little glitter
    dr = noise(2.1, 1, 24); ph = 2 * pi * (6 * z + 9 * x) + 2.4 * noise(2.2, 1, 7); ws = (.5 + .5 * np.sin(ph)) ** 2.5 * smooth(0, 1.4, noise(1.8, 1, 5)); a = lit(16 * dr + 5 * ws + .10 * fine, .30) * (1 + .012 * fine); g = (r.random((n, n)) > .9985) * .35; b = np.clip(1 - a, 0, .5); out.append(np.stack([a - .10 * b + g, a + g, a + .28 * b + g], -1))
    # rock: beds and cracks, x along the wall, z up
    be = noise(1.5, 1, 120, np.exp(-(fx / 5) ** 2)); ve = noise(1.4, 2, 90, np.exp(-(fz / 5) ** 2)); ru = noise(1.25, 4); f_ = np.abs(ve + .5 * ru); cr = np.clip(f_ / .16, 0, 1); led = np.round(be * 2.2 + .25 * ru) / 2.2; h = 9 * led + 3.4 * ru + 3.5 * cr + 2 * ve; h = np.fft.ifft2(np.fft.fft2(h) * np.exp(-(F_ / 170) ** 2)).real; a = lit(h, .20) * (.74 + .26 * cr) * (1 + .11 * be); out.append(tone(a / a.mean(), .01))
    # asphalt: chippings, cracks, tar, patches
    d1, d2, k = cells(5); wa = .03 * noise(1.4, 4, 60); cr = np.clip((d2 - d1 + wa * .5) / .016, 0, 1); some = smooth(-.1, .7, noise(1.8, 1, 4)); p1, k1 = pebbles(110, .8, .55); a = lit(1.1 * p1 + .5 * fine, .42) * (1 + .10 * noise(1.7, 1, 12) + .06 * fine) * (1 - .5 * (1 - cr) * some) * (1 + .16 * (k1 - .4)); out.append(tone(a / a.mean(), 0))
    # leaves: a cluster seen from close by; black = a hole the game cuts out
    LV = np.zeros((n, n)); m = 330; X, Z, A_, SZ, SH = r.uniform(0, n, m), r.uniform(0, n, m), r.uniform(0, 2 * pi, m), r.uniform(20, 31, m), np.sort(r.uniform(.42, 1, m)); yy, xx = np.mgrid[-34:35, -34:35]
    for cx, cz, an, sz, sh in zip(X, Z, A_, SZ, SH): u = (xx * math.cos(an) + yy * math.sin(an)) / sz; v = (yy * math.cos(an) - xx * math.sin(an)) / sz; on = np.abs(v) < .46 * np.clip(1 - u * u, 0, 1) ** .8; q = sh * (.86 + .55 * v * np.sign(math.cos(an) + .01) + .10 * np.cos((u - np.abs(v)) * 22)) * np.where(np.abs(v) < .035, 1.18, 1); i, j = np.nonzero(on); LV[(i + int(cz)) % n, (j + int(cx)) % n] = np.clip(q[i, j], .3, 1)
    print('STEP leaves cover', round((LV > 0).mean(), 2), flush=True)
    im = np.concatenate([np.clip(np.sqrt(np.clip(o / o.mean(), 0, 2) / 2), 0, 1) for o in out] + [np.repeat(LV[..., None], 3, 2)]); im = Image.fromarray(np.round(im * 255).astype(np.uint8)); im.save(path, quality=80, method=6)
    s = Image.new('RGB', (2048, 1024)); [s.paste(im.crop((0, 512 * i, 512, 512 * i + 512)), (512 * (i % 4), 512 * (i // 4))) for i in range(7)]; s.save(f'{out_}/grounds.jpg', quality=88); print('STEP ground', os.path.getsize(path) // 1024, 'kB', flush=True)

SETS = dict(oil=['pumpjack', 'derrick', 'tank', 'pipe', 'containers', 'wreck', 'depot', 'tower'], green=['oak', 'birch', 'acacia', 'pine', 'fir', 'palm', 'cactus', 'snag', 'bush', 'tuft', 'reeds', 'wheat', 'greens'], rock=['boulder', 'stone', 'crag', 'floe', 'hay', 'fence', 'lamp'], house=['adobe', 'villa', 'ruin', 'farmhouse', 'barn', 'silo', 'windmill', 'chapel'], city=['warehouse', 'plant', 'flats', 'cooling'])
MAKE = dict(pipe=pipeline, lamp=lamppost); DUSTY = '#94866c'; studio(); patterns(f'{out_}/patterns.webp'); shots = []
if group == 'rock': grounds(f'{out_}/ground.webp')
for t in SETS[group]:
    t0 = time.time(); parts.clear(); R0(len(t) * 7 + 3); MAKE.get(t, globals().get(t))(); plant_ = group == 'green'; o = [finish(out_, f'land-{t}', None if plant_ else DUSTY, 24)]
    if t == 'pumpjack':
        for n, f, p in (('beam', pumpbeam, (.2, 5.1, 0)), ('crank', pumpcrank, (2.7, 2.15, 0)), ('rod', pumprod, (-3.95, 5, 0))): parts.clear(); f(); g = finish(out_, f'land-pump{n}', None, 24); g.location = (p[0], -p[2], p[1]); o.append(g)
    V = np.concatenate([[(o[0].matrix_world @ Vector(c))[:] for c in o[0].bound_box]]); S_ = max(2.2, np.ptp(V, axis=0).max()); y = np.ptp(V[:, 2]) * .45
    shot(f'{out_}/{t}.png', (S_ * .8, y + S_ * 1.15, S_ * 1.35), (0, y, 0), 40, 700, 560, 20); shots.append(f'{out_}/{t}.png'); [bpy.data.objects.remove(q) for q in o]; print('STEP', t, round(time.time() - t0), flush=True)
im = [Image.open(s).convert('RGB') for s in shots]; W_ = Image.new('RGB', (2100, 560 * ((len(im) + 2) // 3))); [W_.paste(q, (700 * (j % 3), 560 * (j // 3))) for j, q in enumerate(im)]; W_.save(f'{out_}/sheet-{group}.jpg', quality=86)
sys.stdout.flush(); os._exit(0)
